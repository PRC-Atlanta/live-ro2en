# App contract

Read this before starting any session in `docs/APP_PLAN.md` §2. The machine-readable copy
is [`src/live/ui/contract.json`](../src/live/ui/contract.json), and `tests/test_contract.py`
checks the backend against it in both directions: anything built must match it, and
anything served must be listed in it. If your PR changes `contract.json`, say so in the PR
description and tell S11, the integrator.

Each item in `contract.json` has `built: true` (it exists today) or `built: false` plus an
`owner` (the session that adds it). A session that builds an item flips it to `true` in the
same PR.

## Processes

```
Mac shell (S8, Swift)  ──spawns──▶  orchestrator: app.py (.venv-mt / site/mt)
                                      │  HTTP + /ws on 127.0.0.1:<port>  ◀── WKWebView /ui/
                                      └─spawns──▶ engine.py (.venv-nemo / site/nemo)
                                                  stdin: JSON commands, stdout: JSON events
```

## Orchestrator code layout (after Phase 0)

| Module | What lives there | Owner |
|---|---|---|
| `live/app.py` | `Live` (the data: `__init__`), `build_app`, `main`, re-exports for tests | S11 |
| `live/lifecycle.py` | `start`, `stop`, `load_translator`, `_start_engine`, `_reader`, `_on_engine_error`, `_warn`, `set_mode`; `set_profile` | S1; `set_profile` S4 |
| `live/pipeline.py` | `_on_clause`, `_flush`, `_submit`, `_work_loop`, `_catch_up`, `_drain`, `_handle`, `_handle_locked`, logging; `is_echo`, `pack_parts`, `merge_clauses` | S4 |
| `live/output.py` | `clear`; hide, retract and fix-last go here | S2 |
| `live/state.py` | `state()`, `alerts()`, `_broadcast()`, `register_state(fn)` | shared: add fields only through `register_state` |
| `live/security.py` | `allowed_hosts`, `request_allowed`, the same-origin middleware | S11 |
| `live/paths.py` | every data, log, cache and engine path | S3/S6/S7 (append only) |
| `live/routes/system.py` | `/` (redirects to `/ui/`), `/api/state`, `/ws`, start/stop, preload/shutdown/health | S1 |
| `live/routes/output.py` | clear, mode, profile, pause, blank, retract, correct, ProPresenter tests | S2 |
| `live/routes/settings.py` | settings, keywords, spellings, terms | S3 |
| `live/routes/setup.py` | devices, model setup and download | S6 |
| `live/routes/session.py` | preflight, rate, export, diagnostics, rehearsal | S9 |

`Live` is a set of mixins (`LifecycleMixin`, `PipelineMixin`, `OutputMixin`, `StateMixin`),
so each session edits its own file. A mixin sets up its own attributes in a
`_mixin_init(self)` method, which `Live.__init__` calls for every mixin that defines one. To
add a `/ws` field, call `self.register_state(lambda: {"paused": self.paused})` there. Don't
add the field to `state.py` or `app.py`.

The operator UI is served at `/ui/` with `Cache-Control: no-cache`, so an update never runs
against a cached copy. `/` redirects there. The old `control.html` page and `/legacy` are gone;
what it showed (outcome counts, alerts, warnings, delays) is in Settings → Advanced.

## `/ws` and `GET /api/state`

On connect, `/ws` sends one state object. It sends another on every change, and at least once
a second. See `contract.json` → `state` for every field and its type.

Every field in `contract.json` → `state` is built. `audio.engine` is false when no speech
engine runs, so a missing level means "not listening", not "no sound".

ProPresenter can be switched off (`propresenter.enabled: false`, Settings → ProPresenter):
`pp.enabled` is then false, nothing is sent or checked, and the Live screen's sound meter glows
red with a strip saying so. ProPresenter problems (`pp_unreachable`, `pp_message_missing`)
show in that same strip, not in the banner. Turning it off clears the big screen first.

The captions display (`ui/display.html`, `display.py`): a captions-only page, opened from the
toolbar in its own window (the Mac app's `DisplayWindowController`). `display` in the state
carries its settings (`size`, `lines`, `colors`) and, with `display.network: true`, the `url`
of a second, view-only server (`display.port`, 8766) for other devices on the local network.
That server answers only `GET /` (the page) and `WS /ws` (`{screen, paused, held, running,
display}`); it has no controls.

Live Remote (`remote/`, a Swift toolbar for the ProPresenter Mac; server side `remote.py`): with
`display.remote: true` the same server runs, page or not, and also answers `/remote/*`: `GET
state`, `POST pause|hold|song {on}`, `POST blank`, `POST retract`, `GET|POST terms`, `WS ws`.
Its full view (`/remote/app/`, `remote.app_view`) serves the Live screen itself (`ui/`, shown
without the toolbar strip) with its `/ws` feed and only the Live screen's calls (`APP_CALLS`;
`PUT settings` only for the gain and `propresenter.enabled`); the PIN comes as the `live_pin`
cookie and the page's own Origin is allowed.
Every request needs the PIN in `X-Live-Pin` (`remote.pin` in the state, `POST /api/remote/pin`
for a new one, kept in `<user dir>/remote_pin`). A request with an `Origin` header or a foreign
`Host` gets 403; wrong PINs lock out that address for a minute (10) or everyone but the last
good remote for an hour (50). The server is advertised over Bonjour as `_liveroen._tcp`.

`phase`: `needs_setup → loading → ready → starting → listening | captioning → stopping →
stopped/ready … → unloading`, plus `error`.

## Endpoints

All of these are under `/api/`. POST bodies are JSON objects, and they may be empty. Built
actions return the new state. Every endpoint is built; one that is planned in future returns **501**:

```json
{"error": "not_implemented", "endpoint": "POST /api/pause", "owner": "S2"}
```

The full list, with request fields, is in `contract.json` → `endpoints`. Requests that change
anything must come from the page's own origin, and the Host header must be one of ours
(`security.py`). Anything else gets a 403.

The screen controls, side by side: `POST /api/pause {on}` (Hide, H) toggles; `POST /api/blank` (the
Live screen's **Clear** button and Esc; also in Live Remote's `APP_CALLS`) is a one-shot wipe of the
caption box, its Remove-last/Fix-last history and every screen (ProPresenter, the stage display, the
captions display and its network page), logged as `blank`, and captions carry on with the next
phrase (during a song the screen keeps the song symbol); `POST /api/clear` is the same wipe without
the log record (older callers). `POST /api/correct {text, based_on?, based_on_seq?}`: `based_on_seq`
is the `seq` of the state line the operator started from (each `lines[]` entry carries the caption's
number in the caption box, or null); unless the caption box's last caption is still that one (a
newer caption came in, also one not in `lines` yet, or Remove last took it away) it answers **409
`{"error": "stale"}`** and changes nothing. Without a number, `based_on` (the translation the
operator started from) must still be the newest translation. The fixed text replaces the last
caption where it is: on screen it shows at once; still waiting to come up, it waits in its place. `POST /api/mode`
answers 400 unless `mode` is `auto`, `ro-en` or `en-ro`.

Start (a service or a rehearsal) begins clean: the caption box and the screen are cleared (with Hold
on the held screen stays; during a song the symbol stays), the history and delays reset, the
translators forget their context and the engine-restart budget is full again. A profile switch
that restarts the engine is not a new service: none of that is wiped. Stop leaves the last caption up. `app.py --autostart` starts captions once the web
server answers; `--resumed` (the Mac app relaunched the app mid-service) adds the warning
"restarted after a problem: captions resumed", which the Live screen shows once, or, when that Start
failed, "restarted after a problem: captions did not start again, press Start". Until the autostart's
Start has run, `phase` is `starting` (the Mac app counts the service as live meanwhile).

## `problem.code`

The UI shows one message and one action for each code. S5a's strings file must have every code
listed here.

| Code | Comes from |
|---|---|
| `no_sound` | engine `audio` event, `fault: digital_silence` |
| `device_lost` | engine `audio` `fault: no_frames`, or `error where: audio input` |
| `mic_denied` | engine `audio` `fault: mic_denied` (S1) |
| `mic_ask` | an audio fault while the microphone permission is still `undetermined`: macOS's question is open (S1) |
| `recognition_behind` | engine `backlog ok: false` |
| `captions_behind` | `behind_s` over `lag_warn_s`, or over `lag_warn_sentences_s` with `live.translate_sentences`; never in Quickest |
| `translator_stuck` | one clause's translator call has run over 20 s (`pipeline.TR_STUCK_S`) while captions run: a hung local model call; ranked above `recognition_behind`/`captions_behind`. Action `restart_captions` = `POST /api/restart_captions` (a new process resumes the captions) |
| `engine_stopped` | the engine exited without `eof` |
| `english_unavailable` | engine `mode` event / multilingual `warn` |
| `voice_stopped` | Live Voice is on and its process is not running: it died 3 times in 2 minutes, could not start, or its model is not downloaded (`voicelink.py`) |
| `voice_failing` | Live Voice runs but keeps failing (its play clock, dropped messages; `voicelink.py`): restarted if it does not recover |
| `voice_behind` | the voice is more than 10 s behind the speaker during a service (`voice.state: behind`) |
| `pp_unreachable` | ProPresenter connection failed (S2 health ping); ranked below every other code (the strip shows it) |
| `pp_message_missing` | the configured ProPresenter message does not exist (S2); ranked like `pp_unreachable` |
| `disk_full` | preflight (S9) |
| `models_missing` | setup (S6) |

## Engine protocol (stdin/stdout, one JSON object per line)

**Events, built today:**

- `ready {stt, multi, source}`
- `partial {text}`
- `sound {t0, t1, speech, singing, music}`: what 3 s of input sound like (0-1 each), every 1.5 s while live
  (macOS's sound classifier in a child process, `sound.py`); the song detector judges each phrase by it.
- `quiet {t, since}`: silence after the last chunk (all speech before it sent), every 0.5 s up to
  3 s; `t` and `since` (the last voiced frame) on the engine's clock. The app's sentence buffer
  (`live.translate_sentences`) sends a sentence that ended there without waiting for the next chunk
- `clause {id, ro, multi, t_start, t_speech, t_end, t_emit, stt_s, audio_s, final}` (`multi` = Parakeet's
  transcript: language detection and the English text; `final` = the chunk ended at a pause, false
  after a forced cut in mid-speech). Optional: `ro_wait: true` (no Romanian text because the
  Romanian recogniser keeps this chunk's words for the next one: they lie past the cut; the app
  must not take Parakeet's text for it), `seam: [stub, word]` (text stitching only: the last
  chunk's last word was the cut-off start of this chunk's first)
- `eof`
- `warn {msg}`
- `error {where: transcribe|audio input|engine, msg}`
- `mode {mode, msg}`
- `backlog {ok, s, msg}`
- `audio {ok, fault: no_frames|digital_silence|null, msg}`

Audio faults always go on `audio`. There is no separate `audio_error` event.

- `loading {label, pct}`
- `level {rms_db, peak_db, speech}`, sent at 5–20 Hz. It drives the sound meter, and the UI
  computes the verdict.
- `listen {on}`: the answer to the listen command; listen off comes after the run's last clause.
- `input {device}`: the input device opened, on every open, reopen and device switch.

**Commands** (all built): `mode {mode}`, `stop`, `listen {on}` (leave or re-enter hold mode),
`cfg {cfg}` (pause settings with no restart), `device {device}` (switch input while holding),
`keywords {words, ro}` (`ro`: today's names as Romanian speech has them, boosted in the Romanian
beam search; `words`, the English side, has no consumer in the engine).

## Environment variables

| Variable | Meaning | Default (dev) |
|---|---|---|
| `LIVE_HOME` | user data root (settings, session logs) | the repo |
| `LIVE_LOG_DIR` | `engine.log`, `app_errors.log`, `services/` | `<LIVE_HOME>/logs` |
| `LIVE_CACHE_DIR` | caches | `<LIVE_HOME>/.cache` |
| `LIVE_ENGINE_PYTHON` | interpreter for `engine.py` | `<repo>/<stt_venv>/bin/python` |
| `LIVE_ENGINE_PYTHONPATH` | `PYTHONPATH` for the engine (embedded runtime site dirs) | inherited |
| `LIVE_VOICE_PYTHON` | interpreter for Live Voice's process (`src/voice/voice.py`) | `<repo>/.venv-voice/bin/python` |
| `LIVE_VOICE_PYTHONPATH` | `PYTHONPATH` for that process (`site/voice:site/common`) | inherited |
| `LIVE_ALLOW_NETWORK` | `1` only for setup and download children | unset = offline |
| `HF_HOME` | model cache | the user's HF cache; the app sets `<LIVE_HOME>/hf` |
| `PYTHONDONTWRITEBYTECODE`, `PYTHONNOUSERSITE` | the app sets both to `1`: nothing is written into the signed bundle | unset |
| `NUMBA_CACHE_DIR` | numba's cache (librosa); the app sets `~/Library/Caches/<app>/numba` | numba's default |

Resolve every path through `live/paths.py`, never `ROOT / ...`. In dev, with `LIVE_HOME` unset,
paths resolve to exactly where they were before.

## Orchestrator flags

`--config --file --autostart --exit-on-eof --headless --pp-port --mode --profile --port
--settings --hold --resumed`, all built. `--port` overrides `live.web_port`; the shell passes a free port.
`--hold` preloads and waits for Start. `--autostart` starts once the web server answers (also with
`live.autostart` off); `--resumed` (the Mac app's relaunch after a mid-service crash or hang passes
`--autostart --resumed`) only adds the "restarted after a problem" warning. `tests/test_contract.py` checks the flags both ways.

## Bundle layout (S7/S8/S10)

```
Live RO2EN.app/Contents/
  MacOS/Live RO2EN                     Swift shell
  Resources/runtime/bin/python3.12     python-build-standalone
  Resources/site/{common,nemo,mt}/     packages (uv pip install --target)
  Resources/app/src/…                  src/live + the src/*.py it imports, defaults.yaml, glossary.csv,
                                       keywords_en.txt, terms.txt, requirements/models.lock.txt
  Resources/app/models/                vad/silero_vad.onnx
                                       (signed; under app/ because paths.resource() resolves there)
  Resources/app/data/samples/          the rehearsal recording
  Frameworks/Sparkle.framework         not yet (docs/release.md)
~/Library/Application Support/Live RO2EN/   LIVE_HOME: settings.yaml, hf/ (HF_HOME)
~/Library/Logs/Live RO2EN/                  LIVE_LOG_DIR
~/Library/Caches/Live RO2EN/                LIVE_CACHE_DIR
```

The shell starts the orchestrator like this:
```
runtime/bin/python3.12 -s -B app/src/live/app.py --port <free>
```
with `PYTHONPATH=site/common:site/mt`, plus `LIVE_ENGINE_PYTHON=runtime/bin/python3.12` and
`LIVE_ENGINE_PYTHONPATH=site/common:site/nemo`, and for Live Voice `LIVE_VOICE_PYTHON=runtime/bin/python3.12`
and `LIVE_VOICE_PYTHONPATH=site/voice:site/common` (voice first: its own pins win).
