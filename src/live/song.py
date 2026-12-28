"""Songs: don't caption garbled lyrics (translation idea 18).

Sung lyrics are recognised badly and the translator turns them into confident nonsense
("îmbete" -> "drunk", "spre rai străneie" -> "to a strange heaven"). The operator's Song key
holds the captions (output.py); this module is the automatic detection (`live.song_detect`,
the Music knob).

By sound (SongDetector.hear): the engine's sound listener (sound.py) scores every 3 s of audio
for speech, singing and music. A phrase is judged by the audio it was spoken over: sung when
singing scores high and above speech. Song mode starts with a clearly sung phrase (or two in a
row that are less clear) and ends at the first phrase without singing (clearly spoken, or two
in a row where speech is above singing), or when no singing was heard for a while (`tick`).
Music alone never starts it: a prayer over the piano is captioned. (2026-12-23, 14 recorded services:
singing scores 0.4-0.8 in songs, under 0.1 in most speech, 0.3-0.4 in a fervent prayer, where
speech scores higher still.)

By words and level, only while no sound scores come (the listener is not running), from what
every phrase already carries:

  loud     the input level (phrase level minus the gain in use, so the gain knob and the
           automatic gain do not move it) well above the recent speech: singers and the band
           on the pulpit microphone (2026-10-24: +8..+15 dB over the speakers around them)
  slow     few words per second: sung syllables are long (songs 0.3-2.0 words/s, speech 2-4)
  steady   a low crest (peak over the speech level): held notes and the band, not the bursts and
           gaps of speech (songs ~4.5 dB, speech ~16, a loud close-mic preacher ~12)
  repeat   a line said already a little earlier: a chorus ("va fi o dimineață")

A phrase is then song-like when it is steady and slow and either loud or a repeated line.
Song mode starts when `need` of the last `window` phrases were song-like and ends at the first
phrase that is clearly speech (quiet or quick) or two that are not song-like. Very short
phrases (< min_s) are no evidence either way."""
from __future__ import annotations

import collections
import re
import statistics

from textnorm import fold_diacritics


SUNG = 0.42            # singing at least this, and above speech: a sung phrase
CLEAR, LEAD = 0.55, 0.2     # singing at least this and this far above speech: starts song mode alone
GONE = 0.25            # singing under this: not a sung phrase...
BAND = 0.45            # ...unless the band plays this loud and nobody clearly speaks
SPOKEN = 0.5           # speech at least this: someone speaks
MARGIN = 0.1           # speech above singing by this much, twice in a row: spoken over the music
IDLE_S = 20.0          # no singing for this long: the song is over, even if nobody speaks
STALE_S = 12.0         # no sound scores this close to a phrase: judge by its words and level


def _line(text: str) -> str:
    return " ".join(fold_diacritics(w) for w in re.findall(r"[^\W\d_]+", text.lower()))


class SongDetector:
    def __init__(self, loud_db: float = 6.0, max_wps: float = 1.8, max_crest_db: float = 8.0, window: int = 4, need: int = 3,
                 min_s: float = 1.5, repeat_s: float = 240.0, base_n: int = 60, base_min: int = 8):
        self.loud_db, self.max_wps, self.window, self.need = loud_db, max_wps, window, need
        self.max_crest_db = max_crest_db
        self.min_s, self.repeat_s, self.base_min = min_s, repeat_s, base_min
        self.base: collections.deque = collections.deque(maxlen=base_n)   # input levels of speech
        self.recent: collections.deque = collections.deque(maxlen=window)  # song-like? (evidence only)
        self.lines: collections.deque = collections.deque(maxlen=80)      # (t, line)
        self.on = False
        self._off_run = 0
        self.sounds: collections.deque = collections.deque(maxlen=120)    # the last 3 min of sound scores
        self._run = 0                          # phrases in a row that speak for the other state
        self._sung_t = 0.0                                                # singing was last heard

    def hear(self, t0: float, t1: float, speech: float, singing: float, music: float = 0.0):
        """One window of sound scores from the engine (reader thread)."""
        self.sounds.append((t0, t1, speech, singing, music))
        if singing >= SUNG and singing > speech:
            self._sung_t = t1

    def tick(self, now: float) -> bool:
        """True when a song that is on ended without a spoken phrase (silence, or only music)."""
        if self.on and self.sounds and now - self.sounds[-1][1] < STALE_S and now - self._sung_t > IDLE_S:
            self.reset()
            return True
        return False

    def sound_of(self, t_start: float, t_end: float) -> dict | None:
        """The scores over a phrase: each window weighs as much as it shares with the phrase
        (a window mostly outside it, e.g. in the song just before, counts little)."""
        rows = list(self.sounds)
        w = [(max(0.0, min(t_end, r[1]) - max(t_start, r[0])) ** 2, r) for r in rows]
        tot = sum(x for x, _ in w)
        if not tot:                                    # a very short or just finished phrase: the nearest window
            near = min(rows, key=lambda r: abs((r[0] + r[1]) / 2 - (t_start + t_end) / 2), default=None)
            if near is None or abs(near[1] - t_end) > STALE_S:
                return None
            w, tot = [(1.0, near)], 1.0
        return {k: round(sum(x * r[i] for x, r in w) / tot, 2) for i, k in ((2, "speech"), (3, "singing"), (4, "music"))}

    def _by_sound(self, s: dict) -> bool:
        was = self.on
        sp, si, mu = s["speech"], s["singing"], s["music"]
        if self.on:
            if si < GONE and not (mu >= BAND and sp < SPOKEN):
                self.on = False
            else:
                self._run = self._run + 1 if sp >= SPOKEN and sp > si + MARGIN else 0
                self.on = self._run < 2
        else:
            self._run = self._run + 1 if si >= SUNG and si > sp else 0
            self.on = self._run >= 2 or (si >= CLEAR and si >= sp + LEAD)
        if self.on != was:
            self._run = 0
        return self.on

    def reset(self):
        self.recent.clear()
        self.on, self._off_run, self._run = False, 0, 0

    def update(self, text: str, t_start: float, t_end: float, level: dict | None,
               gain_db: float | None) -> tuple[bool, dict]:
        """Feed one phrase; returns (song mode now, the features for the log)."""
        dur = max(0.0, t_end - t_start)
        words = len(re.findall(r"[^\W_]+", text or ""))
        speech_db, peak_db = (level or {}).get("speech_db"), (level or {}).get("peak_db")
        inp = None if speech_db is None else speech_db - float(gain_db or 0)
        line = _line(text or "")
        repeat = len(line.split()) >= 3 and any(l == line and t_start - t <= self.repeat_s
                                               for t, l in self.lines)
        if line:
            self.lines.append((t_start, line))
        base = statistics.median(self.base) if len(self.base) >= self.base_min else None
        f = {"wps": round(words / dur, 2) if dur else None,
             "over_db": None if inp is None or base is None else round(inp - base, 1),
             "crest_db": None if inp is None or peak_db is None else round(peak_db - speech_db, 1), "repeat": repeat}
        snd = self.sound_of(t_start, t_end)
        if snd is not None:
            f["sound"] = snd
            if not self._by_sound(snd) and inp is not None and dur >= self.min_s:
                self.base.append(inp)                  # the speech level, should the sound scores stop
            return self.on, f
        if dur < self.min_s or inp is None:
            f["like"] = None
            return self.on, f
        loud = f["over_db"] is not None and f["over_db"] >= self.loud_db
        slow = f["wps"] <= self.max_wps
        steady = f["crest_db"] is not None and f["crest_db"] <= self.max_crest_db
        like = steady and slow and (loud or repeat)
        f["like"] = like
        self.recent.append(like)
        if not like and not self.on:
            self.base.append(inp)                      # the speech level, from speech only
        if self.on:
            clear_speech = (f["over_db"] is not None and f["over_db"] < self.loud_db / 2) or f["wps"] > 2 * self.max_wps \
                or (f["crest_db"] is not None and f["crest_db"] > self.max_crest_db + 4)
            self._off_run = 0 if like else self._off_run + 1
            if clear_speech or self._off_run >= 2:
                self.on, self._off_run = False, 0
                self.recent.clear()
        elif sum(bool(x) for x in self.recent) >= self.need:
            self.on, self._off_run = True, 0
        return self.on, f
