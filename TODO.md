# TODO

## Package as a Mac app (requirement, 2026-10-23)

Goal: a church volunteer installs one app from a DMG, opens it, picks the audio input, and
captions appear in ProPresenter. No Terminal, no Homebrew, no developer tools.
Plan and status: [docs/APP_PLAN.md](docs/APP_PLAN.md).

### Done (Phases 0–1, S11, reviewed three times)
- [x] Orchestrator split into mixins with a checked contract (`src/live/ui/contract.json`).
- [x] Data in `~/Library/{Application Support,Logs,Caches}/Live RO2EN` when packaged.
- [x] Operator UI (Live, Setup wizard, Settings, After, Help) served at `/ui/`; `control.html` retired.
- [x] First-run model download with checksums, resume, one-at-a-time lock (network only there).
- [x] Swift shell owning the two processes; embedded relocatable Python runtime and Mach-O audit.
- [x] Volunteer README sections and the Sunday quick card (`docs/sunday_quick_card.pdf`).

### Left
- [x] **S10 release pipeline:** `make dist` builds the runtime, assembles and signs the app,
      makes the DMG and verifies it (passes ad hoc; 1.8 GB app, ~700 MB DMG). The macOS 14
      runtime build works: every pinned package has a macOS 14 wheel.
- [x] Signed + notarized build: `LiveRO2EN-0.1.0.dmg` from `main` b443797, Developer ID
      (ANDREI GERMAN, 6RHHE8NEYA), notarized and stapled, VERIFY PASS (2026-10-29).
- [ ] Live Remote signed + notarized: `remote/build.sh` with SIGN_IDENTITY, then notarize and staple.
- [x] Sparkle auto-update (2.10.1) in both apps: key in the keychain (account live-ro2en), `make appcast`, feeds on the newest GitHub release (docs/release.md "Updates").
- [x] The church Hugging Face repo for the NLLB build: `PRC-Media/nllb-200-distilled-1.3B-ct2-int8` (2026-10-23).
- [ ] Clean-install test on a fresh user account (`docs/clean_install_test.md`), a usability test
      with a volunteer, and the dress rehearsal at church (sets the meter's GOOD band).
- [x] Release workflow runs on GitHub (macos-14): ad-hoc DMG artifact, VERIFY PASS (2026-10-23).
- [x] Running app checked: every screen against the real backend, the hang restart (20 s, then
      SIGKILL, back in 1 s) and a clean quit. The window itself was not seen (no screen access).
- [ ] The microphone in real use (macOS's question, then the mixer feed).

### Later (optional)
- [ ] Swift-native live path: Parakeet (CoreML builds exist), Gemma via MLX-Swift, Jackrabbit
      converted to CoreML, VAD in CoreML/ONNX. Smaller, sturdier app; big effort, worth it only
      once models and settings stabilise.

## Live Voice and the AI / Local knob (branch `live-voice`, 2026-11-10)

Plan, measurements and every decision: [docs/live_voice_plan.md](docs/live_voice_plan.md) (§15 for AI).

- [x] M0–M7 built: model pin, sentence step, voice process and stream, corrections, pacing and
      summaries, UI in both apps, bench gates, `site/voice` in the runtime.
- [x] AI / Local knob (Claude Haiku 5.5, local hot spare, per-phrase fallback, key in the Keychain).
- [ ] **Listen** to the M6 recordings in full, summaries included (paths in the plan §9).
- [ ] **M0 on the Mac Studio**: RTF alone and under a Quality replay (all numbers so far are from the dev Mac).
- [ ] **Copy Supertonic 3 to the church Hugging Face repo** (`PRC-Media`): the lock pins `Supertone/supertonic-3`
      for now; `scripts/publish_models.py`, then change the lock line.
- [ ] **R1, R2, R3** (plan §10, checklists there): the church, the Studio, real phones.
- [ ] **Evening 2026-11-08 bench for AI**: `scripts/ai_regression.py` on the Mac that has the
      recording and its 39 marked errors (neither is on the dev Mac).
- [ ] Developer ID signing and notarization of the DMG with `site/voice` (needs the certificate).
- [ ] Decide the default for a new install after R2 (now Local; DECISIONS 2026-11-10).
- [x] **Always voice both directions** (user, 2026-12-20): `voice.en.enabled` is gone (DECISIONS 2026-12-20).
  - [x] **Language-switch buffer** (`voice.switch_chunks: 2`, `voice.switch_words: 8`): a short aside is
        spoken in place and does not cut the sentence; two phrases or 8 words switch the voice.
  - [ ] **Measure it on the eulogy replay** (9 switches) and on a Romanian sermon with English quotes:
        the overlap at each switch and whether any aside was cut, then settle the two numbers.
- [x] **Live screen controls** (2026-12-20): Music knob (M, `live.song_detect`), Summaries knob (S, Off / Local /
      AI, `voice.summaries`), Translator Local / AI only (AI Catchup dropped; settings v2 migrates it), the
      outer columns at the edges, an (i) next to Live Voice with the listener address and QR code.
  - [ ] Check in the Mac app itself: the QR code in the (i) card (the app draws it; a browser shows only the address) and the knobs on Live Remote
        (Music and Summaries are hidden there, like Live Voice).

## Accuracy / data
- [ ] Learn from corrections immediately: suggested spelling rules, term-list and glossary
      entries from verified corrections, approved with one click in the correction tool.
- [ ] Trial fine-tune at about 1 h of Google-free corrected audio (now 33 min), with a held-out sermon.
- [ ] Rehearsal on the church Mac with the soundboard feed and the real ProPresenter.
