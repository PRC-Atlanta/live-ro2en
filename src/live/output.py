"""What is on the ProPresenter screen, and the operator's say over it: blank, hide/show
(pause), hold, song, remove last (retract), fix last (correct), box size (layout), and the
ProPresenter health monitor, tests and reconnect. Mixed into live.app.Live (owned by S2).

The pipeline puts each translation on screen through `_show(translation)`, which honours
Hide and Hold. Every caps/ProPresenter change goes through `_out_lock`, so an operator
action never interleaves with a caption being sent."""
from __future__ import annotations

import collections
import json
import threading
import time

TEST_CAPTION = "Test caption from Live RO2EN\nIf you can read this, captions will work."
OFF_DETAIL = "ProPresenter is turned off in Settings: captions stay in this app and the captions display."
LAYOUT_LIMITS = {"lines": (1, 6), "chars": (10, 120)}
SONG_SNOOZE_S = 180.0                  # the operator ended a detected song: no new one this long


class StaleCorrection(Exception):
    """Fix last caption: the last caption is no longer the one the operator was fixing."""


class OutputMixin:
    def _mixin_init(self):
        self.paused = False                    # Hide: nothing reaches ProPresenter
        self.held = False                      # Hold: the screen keeps the current caption
        self.song_on = False                   # Song: lyrics are not captioned; the screen shows ♪
        self.song_auto = False                 # ...started by the song detector (it may end it)
        self._song_snooze = 0.0
        self._corrections: collections.Counter = collections.Counter()   # per service log
        self._out_lock = threading.RLock()
        self._pp_thread: threading.Thread | None = None
        self._pp_stop = threading.Event()
        self._test_timer: threading.Timer | None = None
        self._pace_timer: threading.Timer | None = None   # see _pace
        self._pace_due = 0.0
        self._screen_due = False               # a new service's blank screen waits to be sent (_new_run_screen)
        self.register_state(self._output_state)

    def _output_state(self) -> dict:
        pp = self.pp
        st = pp.status() if hasattr(pp, "status") else {
            "connected": getattr(pp, "last_error", None) is None, "since": None,
            "last_ms": getattr(pp, "last_ms", None), "error_code": None, "enabled": True}
        return {"paused": self.paused, "held": self.held, "song": self.song_on, "song_auto": self.song_auto,
                "song_detect": bool(self.lc.get("song_detect", False)), "pp": st,
                "caption_view": self.lc.get("caption_view") if self.lc.get("caption_view") in ("heard", "screen", "both")
                else "screen",
                "corrections_n": self._corrections[str(self.log_path)]}

    # --- the pipeline's way onto the screen ------------------------------------------------
    def _show(self, translation: str, close: str = "", audio_s: float | None = None,
              spoken_ago: float | None = None, parts: list[str] | None = None,
              fresh: bool = False) -> tuple[str, bool | None, str]:
        """Add a translation to the captions and send them, unless hidden or held.
        Returns (screen text, sent ok or None when nothing was sent, outcome) where outcome
        is "ok", "paused" (Hide is on: not sent; not added either, so Show starts clean, unless
        `display.show_hidden` keeps the captions display going), "song" (Song came on
        while it was translated: not added) or "held".
        `close` ends the previous caption first; with its speaking time `audio_s` the rest
        of a long translation is revealed by the pace timer (RollingCaptions.add); `spoken_ago`
        (seconds since its speech ended) lets the caption box's lag guard see how far behind it is;
        `parts`: a long sentence cut at its commas, each part from a new line; `fresh`: a new whole
        sentence, on a line of its own (RollingCaptions.add)."""
        with self._out_lock:
            if self.paused:
                if not self._show_hidden():
                    return "", None, "paused"
                shown = self.caps.add(translation, close, audio_s=audio_s, spoken_ago=spoken_ago,
                                      parts=parts, fresh=fresh)   # the display only
                self._pace()
                return shown, None, "paused"
            if self.song_on:
                return "", None, "song"
            screen = self.caps.add(translation, close, audio_s=audio_s, spoken_ago=spoken_ago, parts=parts,
                                   fresh=fresh)
            # in the caption box, if not on screen yet: flowing pages hold words that do not fill a page
            # (captions.flow) — it is shown all the same (a late verse or a redo may replace it)
            shown = screen or getattr(self.caps, "waiting_text", lambda: "")()
            self._pace()
            self._log_screen()
            if self.held:
                return shown, None, "held"
            return shown, self.pp.show(screen), "ok"

    def _log_screen(self):
        """A `screen` event each time the caption box changes: the lines on it and which are new,
        in <log>.screen.ndjson beside the service log, so it shows when each sentence or clause
        went up (scripts/screen_timeline.py)."""
        lines = list(getattr(self.caps, "lines", []) or [])
        prev = getattr(self, "_screen_logged", None)
        if lines == prev:
            return
        self._screen_logged = lines
        old = prev or []
        new = [ln for ln in lines if ln not in old]
        log = getattr(self, "log_path", None)
        if not log:
            return
        rec = {"event": "screen", "lines": lines, "new": new, "t": round(time.time(), 3),
               "waiting": len(getattr(self.caps, "queue", []) or [])}
        try:                                  # beside the service log, not in it: <log>.screen.ndjson
            with open(str(log)[:-len(".jsonl")] + ".screen.ndjson" if str(log).endswith(".jsonl")
                      else str(log) + ".screen.ndjson", "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def _pace(self):
        """One timer for everything the captions bring up later: pending words of the last
        translation (captions reveal) and lines waiting for the one above to have been read
        (captions read_wps, or min_line_s). A timer set for later than the new due time is replaced."""
        with self._out_lock:
            due = self.caps.next_due() if hasattr(self.caps, "next_due") else None
            t = self._pace_timer
            if due is None:
                return
            if t is not None and t.is_alive():
                if due >= self._pace_due - 0.01:
                    return
                t.cancel()                     # a tick that already started does no harm
            self._pace_due = due
            self._pace_timer = threading.Timer(max(0.05, due - self.caps.clock()), self._pace_tick)
            self._pace_timer.daemon = True
            self._pace_timer.start()

    def _pace_tick(self):
        with self._out_lock:
            if self._pace_timer is threading.current_thread():
                self._pace_timer = None
            if self.caps.advance() and not (self.paused or self.held or self.song_on):
                self.pp.show(self.caps.text)
                self._log_screen()
        self._broadcast()
        self._pace()

    def _push(self) -> bool:
        """Send what the captions hold now (an empty box hides the message); during a song
        the song symbol."""
        text = "" if self.paused else self._song_symbol() if self.song_on else self.caps.text
        return self.pp.show(text) if text else self.pp.clear()

    # --- operator controls -----------------------------------------------------------------
    def clear(self):
        """Blank now: one-shot; captions continue with the next phrase. During a song the
        screen keeps (gets back) the song symbol: Clear wipes captions, not the song."""
        self._last_out = None                   # a late verse must not redo across this
        with self._out_lock:
            self.caps.clear()
            sym = self._song_symbol() if self.song_on and not self.paused else ""
            self.pp.show(sym) if sym else self.pp.clear()
        self._broadcast()

    def _new_run_screen(self):
        """A new service starts with an empty caption box (no undo into the last service) and a
        blank screen: ProPresenter, the stage display, the captions display and its network page
        (they show the caption box). During a song the symbol stays; with Hold on the held
        screen stays (the box is still emptied: Release shows the new service's captions).
        Runs under _control, so nothing is sent here (a ProPresenter that does not answer would
        hold up Start and Stop): ProPresenter is told what it should show, and
        _send_wanted_screen() sends it once _control is released (else the health check does)."""
        self._last_out = None                   # a late verse must not redo across this
        with self._out_lock:
            self.caps.clear()
            if not (self.song_on or self.held):
                self.pp._want = ""             # a plain assignment: never waits for a request in flight
                self._screen_due = True

    def _send_wanted_screen(self):
        """After Start released _control: send what _new_run_screen() asked for, unless a
        caption came since (show() of the same text sends nothing)."""
        if not getattr(self, "_screen_due", False):
            return
        self._screen_due = False
        with self._out_lock:
            want = getattr(self.pp, "_want", None)
            if want is not None:
                self.pp.show(want)

    def blank(self):
        self.clear()
        self._log_event({"event": "blank"})
        self._voice_op("blank")

    def _voice_op(self, what: str, *a):
        """Live Voice follows the operator (speech.py, voicelink.py; plan §2.4). Never raises."""
        try:
            if what in ("hide", "show", "blank", "song") and hasattr(self, "_speech_discard"):
                self._speech_discard(what)
            elif what == "retract" and hasattr(self, "_speech_retract"):
                self._speech_retract()
            elif what == "correct" and hasattr(self, "_speech_correct"):
                self._speech_correct(*a)
            if hasattr(self, "_voice_state_now"):
                self._voice_state_now(blank=what == "blank")
        except Exception:                               # noqa: BLE001
            if hasattr(self, "_state_failed"):
                self._state_failed(self._voice_op)

    def pause(self, on: bool = True):
        """Hide (on) / Show (off). Hide blanks ProPresenter and the stage display; recognition,
        translation and the log carry on, and with `display.show_hidden` so does the captions
        display. Show starts clean: nothing from the hidden time is dumped, and the
        translator's context is reset."""
        self._last_out = None                   # a late verse must not redo across this
        on = bool(on)
        with self._out_lock:
            if on == self.paused:
                return
            self.paused = on
            if not (on and self._show_hidden()):
                self.caps.clear()
            self.pp.clear()
        if not on:
            self._reset_translator_context()
        self._log_event({"event": "pause", "on": on})
        self._voice_op("hide" if on else "show")
        self._broadcast()

    def _show_hidden(self) -> bool:
        """`display.show_hidden`: Hide is for ProPresenter only; the captions display goes on."""
        return bool((self.cfg.get("display") or {}).get("show_hidden", False))

    def _reset_translator_context(self):
        tr = self.tr
        if tr is None:
            return
        if hasattr(tr, "reset_context"):
            tr.reset_context()
        elif hasattr(tr, "context"):
            tr.context = []

    def hold(self, on: bool = True):
        """Hold (on): the screen keeps the current caption while new ones are only collected.
        Release (off): the screen jumps to the current captions, words still waiting to be
        revealed included."""
        on = bool(on)
        with self._out_lock:
            if on == self.held:
                return
            self.held = on
            if not on:
                if hasattr(self.caps, "flush"):
                    self.caps.flush()
                self._push()
        self._log_event({"event": "hold", "on": on})
        self._voice_op("hold")
        self._broadcast()

    def _song_symbol(self) -> str:
        return str(self.lc.get("song_symbol", "♪") or "")

    def song(self, on: bool = True, auto: bool = False):
        """Song (on): the lyrics are not captioned (each phrase is logged as `song`), the
        captions are cleared and the big screen shows the song symbol (♪, or nothing).
        Released (off): captions start clean with the next phrase, the translator's context
        reset. `auto`: the song detector's doing; the operator ending a detected song keeps
        the detector quiet for SONG_SNOOZE_S, and the operator pressing Song during a
        detected one makes it theirs (only they end it)."""
        self._last_out = None                   # a late verse must not redo across this
        on = bool(on)
        with self._out_lock:
            if on == self.song_on:
                if on and not auto:
                    self.song_auto = False
                return
            if not on and self.song_auto and not auto:
                self._song_snooze = time.time() + SONG_SNOOZE_S
                if getattr(self, "_song_det", None) is not None:
                    self._song_det.reset()
            self.song_on, self.song_auto = on, on and auto
            self.caps.clear()
            self._push()                       # the symbol, or the cleared box (also over Hold)
        if not on:
            self._reset_translator_context()
        self._log_event({"event": "song", "on": on, "auto": auto})
        self._voice_op("song")
        self._broadcast()

    def retract(self) -> bool:
        """Remove last caption: the screen shows the lines from before it."""
        self._last_out = None                   # a late verse must not redo across this
        with self._out_lock:
            before = self.caps.text
            text = self.caps.retract()
            if text is None:
                return False
            if not (self.paused or self.held):
                self._push()
            self._voice_op("retract")           # inside the screen's lock: no caption can come in between
        self._note_correction({"event": "correction", "kind": "retract", "removed": before, "screen": text})
        return True

    def correct(self, text: str, based_on: str | None = None, based_on_seq: int | None = None) -> bool:
        """Fix last caption: the operator's text replaces the last caption (on screen, or in its
        place among the waiting lines: RollingCaptions.replace_last).
        `based_on_seq`: the number of the caption the operator was fixing (`seq` of the line the
        Fix dialog started from). Unless the caption box's last caption is still that one,
        nothing is changed (StaleCorrection): a newer caption came in (also one shown but not
        in the lines yet) or that caption was removed (Remove last) while they typed.
        `based_on` (older pages, or a line without a number): the translation the operator was
        fixing; it must still be the newest translation."""
        text = " ".join(str(text).split())
        if not text:
            return False
        with self._out_lock:
            if based_on_seq is not None:
                if self.caps.last_seq != based_on_seq:
                    raise StaleCorrection("the last caption changed, so nothing was changed")
            elif based_on is not None:
                with self.lock:
                    last = next((h.get("translation") for h in reversed(self.history) if h.get("translation")), None)
                if last is not None and " ".join(str(last).split()) != " ".join(str(based_on).split()):
                    raise StaleCorrection("a newer caption came in, so nothing was changed")
            self._last_out = None               # a late verse must not redo across this
            before = self.caps.text
            shown = self.caps.replace_last(text)
            if shown is None:
                return False
            if not (self.paused or self.held):
                self._push()
            self._voice_op("correct", text)     # inside the screen's lock, as Remove last
        with self.lock:
            # the line of the caption fixed: by its number, else (no numbers) the newest line
            i = next((i for i in range(len(self.history) - 1, -1, -1)
                      if based_on_seq is not None and self.history[i].get("caption_seq") == based_on_seq),
                     len(self.history) - 1)
            if self.history:
                self.history = self.history[:i] + [{**self.history[i], "translation": text, "corrected": True}] \
                    + self.history[i + 1:]
        self._note_correction({"event": "correction", "kind": "correct", "text": text,
                               "replaced": before, "screen": shown})
        return True

    def _note_correction(self, rec: dict):
        with self.lock:
            self._corrections[str(self.log_path)] += 1
        self._log_event(rec)
        self._broadcast()

    def layout(self, lines: int | None = None, chars: int | None = None):
        """Caption box size at runtime (not saved: settings own the saved size)."""
        for name, v in (("lines", lines), ("chars", chars)):
            lo, hi = LAYOUT_LIMITS[name]
            if v is not None and not (isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi):
                raise ValueError(f"{name} must be a whole number from {lo} to {hi}")
        with self._out_lock:
            before = self.caps.text
            self.caps.resize(lines, chars)
            if self.caps.text != before and not (self.paused or self.held):
                self._push()
        self._log_event({"event": "layout", "lines": self.caps.max_lines, "chars": self.caps.max_chars})
        self._broadcast()

    def _set_pp_enabled(self, on: bool):
        """Settings → Send captions to ProPresenter. Off: the big screen is cleared first (the
        last caption must not stay up), then nothing is sent or checked. On: the current
        captions go up at once."""
        import propresenter
        with self._out_lock:
            if on == bool(self.pp.status().get("enabled", True)):
                return
            if not on:
                try:
                    self.pp.clear()
                except Exception:              # noqa: BLE001 - unreachable: nothing to clear
                    pass
            self.pp = propresenter.make({**self.cfg["propresenter"], "enabled": on})
            if on and not (self.paused or self.held):
                self._push()
        if on:
            self.start_pp_monitor()
        self._log_event({"event": "pp_enabled", "on": on})
        self._broadcast()

    # --- ProPresenter health, tests, reconnect ---------------------------------------------
    def start_pp_monitor(self):
        """Ping ProPresenter every `propresenter.health_every_s` (default 5 s; 0 = off),
        retrying on the backoff schedule while it is unreachable, and re-send the caption
        after an outage or a manual clear. Idempotent."""
        every = float((self.cfg.get("propresenter") or {}).get("health_every_s", 5))
        if every <= 0 or (self._pp_thread and self._pp_thread.is_alive()):
            return
        self._pp_stop.clear()
        self._pp_thread = threading.Thread(target=self._pp_monitor, args=(every,), daemon=True,
                                           name="pp-health")
        self._pp_thread.start()

    def stop_pp_monitor(self):
        self._pp_stop.set()

    def _pp_monitor(self, every: float):
        while not self._pp_stop.wait(0.25):
            try:
                self._pp_tick(every)
            except Exception:                  # noqa: BLE001 - the monitor must never die
                pass

    def _pp_tick(self, every: float = 5.0):
        pp = self.pp
        if not hasattr(pp, "health") or not pp.health_due(every):
            return
        before = (pp.status(), pp.resends)
        pp.health()                            # its resend takes pp's own lock: never overtakes a caption
        if (pp.status(), pp.resends) != before:
            self._log_event({"event": "pp_health", **pp.status(), "resends": pp.resends})
            self._broadcast()

    def pp_test(self) -> dict:
        """Settings/preflight check: reachable, the message exists, the message list."""
        pp = self.pp
        if not hasattr(pp, "health"):
            return {"ok": False, "detail": OFF_DETAIL if pp.status().get("enabled") is False else "no ProPresenter adapter",
                    "messages": [], "message_found": False, "pp": self._output_state()["pp"]}
        with self._out_lock:
            st = pp.health(resend=False)
            msgs = (pp.list_messages() if st["connected"] else None)
        found = msgs is not None and pp.message_id in msgs
        if not st["connected"]:
            detail = f"ProPresenter is not answering at {pp.base} ({pp.last_error})"
        elif st["error_code"] == "auth":
            detail = "ProPresenter refused the connection (check its network settings)"
        elif st["error_code"] == "message_missing" or (msgs is not None and not found):
            detail = f'ProPresenter has no message called "{pp.message_id}"'
        else:
            detail = "ok"
        ok = st["connected"] and st["error_code"] is None and (msgs is None or found)
        self._broadcast()
        return {"ok": bool(ok), "detail": detail, "messages": msgs or [], "message_found": found, "pp": pp.status()}

    def pp_test_caption(self, restore_after_s: float = 4.0) -> dict:
        """Show a test caption, then put back what was there."""
        with self._out_lock:
            if getattr(self.pp, "_want", None) != TEST_CAPTION:
                self._before_test = getattr(self.pp, "_want", None)   # Hold puts this back
            ok = self.pp.show(TEST_CAPTION)
            if not ok and hasattr(self.pp, "unwant"):
                # not sent (unreachable, backing off): the health check must not put the test
                # caption up minutes later, over the service; it wants what it wanted before
                self.pp.unwant(TEST_CAPTION, self._before_test)
        if self._test_timer:
            self._test_timer.cancel()
        if ok:
            self._test_timer = threading.Timer(restore_after_s, self._restore_after_test)
            self._test_timer.daemon = True
            self._test_timer.start()
        self._log_event({"event": "pp_test_caption", "ok": ok})
        self._broadcast()
        off = self.pp.status().get("enabled") is False
        return {"ok": bool(ok), "detail": "ok" if ok else OFF_DETAIL if off else (self.pp.last_error or "not sent"),
                "pp": self._output_state()["pp"]}

    def _restore_after_test(self):
        with self._out_lock:
            if getattr(self.pp, "_want", TEST_CAPTION) == TEST_CAPTION:   # nothing newer shown since
                before = getattr(self, "_before_test", None)
                if self.held and not self.paused:    # Hold: the screen goes back to what it held
                    self.pp.show(before) if before else self.pp.clear()
                else:
                    self._push()
        self._broadcast()

    def reconnect(self):
        """Operator pressed Reconnect: check now, forget the backoff, re-send the caption."""
        pp = self.pp
        if hasattr(pp, "reconnect"):
            with self._out_lock:
                pp.reconnect()
            self._log_event({"event": "pp_reconnect", **pp.status()})
        self._broadcast()
