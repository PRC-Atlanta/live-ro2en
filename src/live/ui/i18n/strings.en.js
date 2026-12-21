// Every word the Live and Help screens show. Plain language for volunteers: no technical terms
// from the rename table in docs/APP_PLAN.md §1.3 (tests/test_ui_live.py greps for them).
// One message and one action for each contract.json problem_code (the test fails on a missing one).

export const S = {
  app: { mark: ["LIVE", "TRANSLATE"], brand: "RO ⇄ EN", offline: "Offline · on this Mac", online: "AI translation · online",
         onlineCatchup: "AI summaries · online" },

  toolbar: {
    rehearsal: "Rehearsal", rehearsalHint: "Run a rehearsal with a recorded sermon",
    rehearsalStopHint: "Stop the rehearsal",
    names: "Names & words", settings: "Settings", help: "?", helpHint: "Help",
    navLabel: "Screens", live: "Live", liveHint: "The Live screen", setupHint: "Sound input and ProPresenter (Settings)",
    setupName: (device, pp) => `${device || "No sound input"} → ${pp === "off" ? "this Mac only" : pp ? "ProPresenter" : "ProPresenter (not connected)"}`,
    display: "Captions display", displayHint: "A captions-only window for a second screen or projector",
    monitor: "Monitor", monitorHint: "Every segment: what was heard, what was translated and what Live Voice said",
  },

  // big dial face per phase: [big text, small text]; "{pct}" and "{t}" are filled in
  dial: {
    needs_setup: ["SETUP", "Finish setup first"],
    loading: ["{pct}%", "Getting ready"],
    ready: ["START", "Ready"],
    stopped: ["START", "Ready"],
    starting: ["…", "Starting"],
    listening: ["{t}", "Listening"],
    captioning: ["{t}", "Captioning"],
    hidden: ["{t}", "Captions hidden"],
    stopping: ["…", "Stopping"],
    unloading: ["…", "Freeing memory"],
    error: ["!", "Problem"],
    offline: ["…", "Connecting to the app"],
  },
  dialLabel: "Captions",
  dialHint: { idle: "Space or click to start", live: "Hold, or press Space twice, to stop", setup: "Click to open Setup" },
  holdToStop: "Hold the button, or press Space twice, to stop",
  delay: "Delay",
  delayTitle: (last, median) => `Last phrase ${fmtS(last)} · typical ${fmtS(median)}`,

  // state line under the deck, e.g. "Captioning · Romanian → English · Best quality"
  phaseWord: {
    needs_setup: "Setup needed", loading: "Getting ready", ready: "Ready", stopped: "Ready", starting: "Starting",
    listening: "Listening", captioning: "Captioning", stopping: "Stopping", unloading: "Freeing memory", error: "Problem",
    offline: "Connecting",
  },
  hiddenWord: "Captions hidden",

  mode: {
    knob: { auto: "Auto", "ro-en": "RO→EN", "en-ro": "EN→RO" },
    face: { auto: "AUTO", "ro-en": "RO", "en-ro": "EN" },
    long: { auto: "Auto-detect", "ro-en": "Romanian speaker → English captions", "en-ro": "English speaker → Romanian captions" },
    line: { auto: "Auto-detect", "ro-en": "Romanian → English", "en-ro": "English → Romanian" },
    label: "Speaker", keys: "1 · 2 · 3",
  },
  quality: {
    knob: { fast: "Quick", quality: "Best" },
    face: { fast: "Quick", quality: "Best" },
    long: { fast: "Quickest", quality: "Best quality" },
    label: "Quality", keys: "Q",
  },
  // the Translator knob: who translates the captions (Live Voice's summaries have their own knob)
  engine: {
    knob: { local: "Local", ai: "AI" },
    face: { local: "Local", ai: "AI" },
    long: { local: "Local models", ai: "AI (Claude Haiku)" },
    label: "Translator", keys: "A",
    title: "Local: this Mac's own models translate, nothing leaves it. AI: Claude Haiku translates over the internet; the local models take over by themselves when it does not answer.",
    noKey: "AI needs an Anthropic API key. Add one in Settings → AI.",
  },
  // the Summaries knob: what Live Voice does when it falls more than 10 s behind the speaker
  summaries: {
    knob: { off: "Off", local: "Local", ai: "AI" },
    face: { off: "Off", local: "Local", ai: "AI" },
    long: { off: "off", local: "by this Mac", ai: "by AI (Claude Haiku)" },
    label: "Summaries", keys: "S",
    title: "What Live Voice does when it falls more than 10 s behind. Off: it speeds up, then skips ahead. Local: this Mac writes a short summary of what it missed. AI: Claude Haiku writes it (this Mac does when the AI does not answer). Never over Scripture.",
    voiceOff: "Summaries are for Live Voice: turn Live Voice on first.",
    fallback: "AI is not answering: this Mac writes the summaries",
    set: m => `Summaries ${m}`,
  },
  // the Music knob: live.song_detect
  music: {
    knob: { off: "Off", on: "Auto" },
    face: { off: "Off", on: "Auto" },
    label: "Music", keys: "M",
    title: "Auto: when singing is heard, captions pause by themselves (the same as Song) and come back when the talking starts again. Off: only the Song key pauses them.",
    on: "Music detection on: songs pause the captions by themselves", off: "Music detection off",
  },
  // the Live Voice knob: the voice on phones, on or off (the same switch as Settings → Live Voice)
  voice: {
    knob: { off: "Off", on: "On" },
    face: { off: "Off", on: "On" },
    label: "Live Voice", keys: "L",
    title: "Live Voice: the spoken translation on listeners' phones, in English when Romanian is spoken and in Romanian when English is. The same switch as Settings → Live Voice.",
    on: "Live Voice on", off: "Live Voice off",
    // the (i) next to the knob: the address listeners open
    info: "Listener address", infoHead: "Listen on your phone",
    step1: "1. Join the church Wi-Fi", step2: "2. Scan the code or open",
    noUrl: "Turn Live Voice on to get the address.", noLan: "This Mac is not on a network: phones cannot reach it.",
    listening: (n, ro, en) => `${n} listening · RO ${ro} · EN ${en}`,
    copy: "Copy", copied: "Address copied",
  },
  lang: { ro: "Romanian", en: "English" },

  // the Monitor screen: one row per segment
  monitor: {
    heard: "Transcribed", translated: "Translated", voiced: "Live Voice said",
    empty: "Nothing yet. Rows appear here as the speaker is captioned.",
    notShown: "not shown", notVoiced: "–", summary: "summary",
    // which translator made the row's translation: ai, local, or local_fallback (AI chosen, the local
    // model answered because the API did not in time)
    engine: { ai: "AI", local: "Local", local_fallback: "Local · fallback" },
    engineTitle: "Which translator made this translation",
    clear: "Clear", cleared: "Monitor cleared",
    count: n => `${n} segment${n === 1 ? "" : "s"}`,
    follow: "Follow newest",
    // the strip above the rows, and the Numbers drawer (they used to be in Settings → Advanced)
    delay: (last, typical, first) => `Last phrase ${fmtS(last)} · typical ${fmtS(typical)} · first words within 6 s: ${first == null ? "–" : `${Math.round(first)}%`}`,
    numbers: "Numbers", outcomesTitle: "Phrases by outcome", alertsTitle: "Alerts and warnings", usageTitle: "Translated by",
    none: "None", nothingYet: "Nothing yet", other: "Other", models: (a, b) => `Models: ${a || "?"} · ${b || "?"}`,
    usage: { ai: "AI", local: "Local", local_fallback: "Local while AI did not answer" },
    usageValue: v => (v ? `${v.phrases} captions · ${Math.round((v.s || 0) / 60)} min` : "–"),
    // phrase outcome codes (app.py counts) in plain words; the code stays in the row's tooltip
    outcomes: {
      ok: "Shown", caught_up: "Merged to catch up", passthrough: "Shown unchanged", mt_truncated: "Translation cut short",
      empty_stt: "Nothing heard", empty_mt: "No translation came back", mt_echo: "Came back untranslated",
      stt_error: "Listening error", error: "Error", late: "Too late to show", pp_error: "ProPresenter error",
      paused: "Heard while hidden", held: "Collected while held",
      mt_loop: "Dropped: translation repeated itself", mt_overlong: "Dropped: translation far too long",
      low_confidence: "Skipped: speech not recognised clearly", gate_cut: "Garbled words left out",
      song: "Sung (Song on): not captioned", overlap_trimmed: "Repeated words left out",
      overlap_repeat: "Skipped: repeated the phrase before",
    },
  },

  hide: "Hide captions", hideKey: "H", hideTitle: "Blank ProPresenter and the stage display. Recognition and the log carry on. H again to show.",
  tabs: { heard: "Heard", screen: "On screen", both: "Both", hint: "V to switch", hiddenTag: "· captions hidden" },
  heardHead: lang => `Heard · ${lang}`,
  screenHead: lang => `On the big screen · ${lang}`,
  screenHiddenTag: "· hidden",
  nothingYet: { heard: "Waiting for the speaker…", screen: "Nothing on the big screen" },
  notShown: "not shown",
  history: "Earlier phrases",
  historyEmpty: "No phrases yet.",

  pills: {
    sound: { ok: "Sound OK", none: "No sound", unknown: "Sound" },
    pp: { ok: "ProPresenter connected", down: "ProPresenter not connected", missing: "ProPresenter message not found",
          unknown: "ProPresenter", off: "ProPresenter off" },
    pace: { unknown: "Pace", ok: "Keeping up", slow: "A bit slow", behind: "Falling behind", behindBy: s => `About ${Math.round(s)} s behind` },
    // Live Voice (shown only while it is on) and the engine that is translating right now
    voice: {
      starting: "Voice starting", stopped: "Voice stopped",
      ready: n => `Voice ready · ${n}`, speaking: n => `Voice · ${n}`,
      behind: (s, n) => `Voice ${Math.round(s)} s behind · ${n}`,
      listeners: (ro, en, both) => (both ? `${ro} RO · ${en} EN` : `${ro} listening`),
    },
    engine: {
      local: "Local models", ai: "AI translating", catchup: "Local · AI summaries", fallback: "AI not answering: Local", no_key: "AI has no key: Local",
      fallbackFor: s => `AI not answering (${Math.round(s)} s): Local`,
    },
  },

  // the strip under the sound meter (the panel glows red while one shows)
  ppStrip: {
    off: { title: "PROPRESENTER OFF", msg: "captions are not going to the big screen", action: { id: "pp_on", label: "Turn on" } },
    down: { title: "PROPRESENTER NOT CONNECTED", msg: "captions are not reaching the big screen", action: { id: "reconnect", label: "Try again" } },
    missing: { title: "PROPRESENTER MESSAGE NOT FOUND", msg: "check the message name in Settings", action: { id: "settings", label: "Open Settings" } },
  },

  meter: {
    sound: device => `Sound · ${device || "no input chosen"}`,
    speech: "Speech", clip: "Clip",
    gain: "Input gain", gainKeys: "Drag · double-click = 0", gainDb: db => `${db > 0 ? "+" : ""}${db} dB`,
    auto: "Auto gain", autoTitle: "Auto gain: levels each speaker. Turning the knob switches it off.",
    good: "GOOD", quiet: "TOO QUIET", loud: "TOO LOUD", last30: "LAST 30 S",
    verdict: {
      idle: ["", ""],
      good: ["Level good", ""],
      quiet: ["Too quiet", "Turn up the Input gain knob, or the mixer send for this input."],
      loud: ["Very loud", "Lower the mixer send a little."],
      clip: ["Clipping", "Too loud: lower the gain on the mixer send."],
      none: ["No sound", "Check the cable and that the mixer send is up."],
      music: ["Sound, no talking", "Music or noise only. Fine between speakers."],
    },
  },

  // problem banner: one message and one action per problem.code
  problems: {
    no_sound: { msg: "No sound is coming in. Check the cable and that the mixer send is up.",
                action: { id: "help", label: "What to check" } },
    device_lost: { msg: "The sound input went away. Plug it back in: it reconnects by itself.",
                   action: { id: "settings", label: "Choose another input" } },
    mic_denied: { msg: "This Mac isn't letting the app hear the sound input. Open System Settings → Privacy & Security → Microphone and turn on Live RO2EN.",
                  action: { id: "help", label: "Show me how" } },
    mic_ask: { msg: "macOS is asking whether Live RO2EN may use the microphone. Choose Allow in that question (it may be behind this window).",
               action: { id: "help", label: "Show me how" } },
    recognition_behind: { msg: "The translator is falling behind the speaker. It is catching up, and nothing is lost.",
                          action: { id: "quickest", label: "Switch to Quickest" } },
    captions_behind: { msg: "Captions are running behind the speaker. They are catching up, and nothing is lost.",
                       action: { id: "quickest", label: "Switch to Quickest" } },
    engine_stopped: { msg: "The translator stopped unexpectedly. Press Start again to carry on.",
                      action: { id: "start", label: "Start again" } },
    english_unavailable: { msg: "English speakers can't be recognised right now. Romanian captions still work.",
                           action: { id: "lock_ro", label: "Romanian speaker only" } },
    pp_unreachable: { msg: "Can't reach ProPresenter. Captions show here but not on the big screen. Is Network turned on in ProPresenter?",
                      action: { id: "reconnect", label: "Try again" } },
    pp_message_missing: { msg: "ProPresenter is connected, but the caption message isn't there. Check the message name in Settings.",
                          action: { id: "settings", label: "Open Settings" } },
    disk_full: { msg: "This Mac is almost out of space. Free at least 1 GB so the transcript can be saved.",
                 action: { id: "help", label: "What to do" } },
    voice_stopped: { msg: "Live Voice has stopped: phones hear nothing. Captions are not affected. Turn Live Voice off and on again in Settings.",
                     action: { id: "settings", label: "Open Settings" } },
    voice_behind: { msg: "Live Voice is more than 10 seconds behind the speaker. It speaks faster and shortens what it says until it has caught up.",
                    action: { id: "help", label: "What this means" } },
    voice_failing: { msg: "Live Voice keeps failing: phones may hear nothing or miss sentences. Captions are not affected. It is restarted if it does not recover.",
                     action: { id: "help", label: "What this means" } },
    translator_stuck: { msg: "The translator has stopped responding. Captions are paused. Restart captions to reload it (about a minute).",
                        action: { id: "restart_captions", label: "Restart captions" } },
    models_missing: { msg: "Some translation files are missing. Open Setup to download them.",
                      action: { id: "setup", label: "Open Setup" } },
  },
  problemFallback: { msg: "Something needs attention.", action: { id: "help", label: "What to do" } },
  behindBy: s => ` About ${Math.round(s)} s behind right now.`,

  // what happens after a button or key
  toast: {
    onCaptionsMac: "Open that on the captions Mac.",
    notBuilt: "That control isn't ready in this version yet.",
    failed: "That didn't work. Try again, or open Help.",
    offline: "Lost contact with the app. Trying again…",
    hidden: "Captions hidden", shown: "Captions showing again",
    blanked: "Big screen blanked until the next phrase",
    removed: "Last caption removed", fixed: "Last caption replaced",
    termsSaved: n => (n ? `${n} name${n === 1 ? "" : "s"} for today` : "Today's names cleared"),
    reconnecting: "Reconnecting to ProPresenter…",
    restarting: "Restarting captions… back in about a minute",
    pressAgain: "Press Space again to stop",
    started: "Captioning", stopped: "Stopped",
    mode: m => `Speaker: ${m}`, quality: q => `Quality: ${q}`, engine: e => `Translator: ${e}`,
    nothingToFix: "There is no caption to fix yet.",
    nothingToRemove: "There is no caption to remove.",
    ppOn: "Captions go to ProPresenter again",
    rehearsal: "Rehearsal started", rehearsalStopped: "Rehearsal stopped", diagnostics: "Saved a diagnostics file to the Desktop",
    savedAt: path => `Saved a diagnostics file in ${path}`,
  },

  fix: { title: "Fix last caption", hint: "Type what the big screen should say instead.", ok: "Replace", cancel: "Cancel" },
  terms: {
    title: "Today's names & words",
    hint: "One per line. Write a name as it should appear (Ionuț Pop), or Romanian = English (Romani = Romans).",
    save: "Also keep them for next time", ok: "Use today", cancel: "Cancel",
  },

  // keyboard shortcuts, shown in Help and used by the Live screen (components/keys.js)
  shortcuts: [
    ["Space", "Start captions · press twice (or hold) to stop"],
    ["H", "Hide or show captions (also the panic button)"],
    ["Esc", "Blank the big screen now"],
    ["1 / 2 / 3", "Speaker: Auto-detect / Romanian / English"],
    ["Q", "Quality: Quickest or Best"],
    ["A", "Translator: AI or Local"],
    ["L", "Live Voice: on or off"],
    ["S", "Live Voice summaries: Off / Local / AI"],
    ["M", "Music: pause captions during songs (Off / Auto)"],
    ["Backspace", "Remove the last caption"],
    ["E", "Fix the last caption"],
    ["T", "Today's names & words"],
    ["R", "Reconnect to ProPresenter"],
    ["V", "Switch Heard / On screen / Both"],
  ],

  help: {
    title: "Help",
    symptomsTitle: "Something's wrong",
    // a plain string starts a group; [what you see, what to try first]
    symptoms: [
      "Big screen",
      ["Nothing on the big screen", [
        "Look at the ProPresenter light at the bottom right. If it is red, press R (or Try again).",
        "Is “Hide captions” on? Press H to show them again.",
        "In ProPresenter, check that Network is turned on and the caption message is on the screen."]],
      ["Something private is about to be said", [
        "Press H. The big screen goes blank at once and stays blank until you press H again."]],
      "Sound",
      ["The sound meter doesn't move", [
        "Check the cable from the mixer to this Mac.",
        "Make sure the mixer send for this input is up.",
        "Pick the right sound input in Settings → General."]],
      ["“Too quiet” or “Clipping”", [
        "Too quiet: raise the mixer send until speech sits in the green GOOD band.",
        "Clipping: lower the gain until the red Clip light stays off."]],
      "Captions",
      ["Captions are late", [
        "Captions catch up by themselves; nothing is lost.",
        "If it keeps happening, turn the Quality knob to Quickest (press Q)."]],
      ["The Translator knob is amber", [
        "AI is chosen, but the internet or the AI service is not answering, so this Mac is translating by itself. Captions keep coming.",
        "It goes back to AI by itself. To stop trying, press A for Local."]],
      ["The Translator knob will not turn to AI", [
        "AI needs an Anthropic API key. Add it in Settings → AI."]],
      ["Wrong language", [
        "Turn the Speaker knob: press 2 for a Romanian speaker, 3 for an English speaker, 1 for Auto-detect."]],
      ["A name is spelled wrong", [
        "Press T and type the name the way it should look. It is used straight away.",
        "To keep it for every Sunday, tick “Also keep them for next time”."]],
      ["A caption is wrong", [
        "Press Backspace to remove it, or E to type the right words."]],
      "Live Voice",
      ["People can't hear the voice on their phones", [
        "Look at the VOICE light at the top. Red: open Settings → Live Voice. Captions are not affected.",
        "The phone must be on the church Wi-Fi, the same network as this Mac.",
        "Ask them to scan the QR code in Settings → Live Voice again and tap “Ascultă în română”."]],
      ["The voice is late", [
        "It catches up by itself: it speaks a little faster, then gives a short summary of what it missed.",
        "Bible verses are always read in full."]],
    ],
    rehearsalTitle: "Practise before the service",
    rehearsalText: "Plays a recorded sermon so you can watch captions appear, without the microphone.",
    rehearsalBtn: "Run a rehearsal",
    diagTitle: "Send a problem report",
    diagText: "Saves a file to the Desktop (no passwords) to send to whoever looks after this app.",
    diagBtn: "Copy diagnostics",
    ppTitle: "Setting up ProPresenter",
    ppSteps: [
      "In ProPresenter, open Settings → Network and turn on Enable Network. Note the port number.",
      "Open the Messages panel and make a message called Live Translation whose text is one text token named Text.",
      "Show the message on the main screen (and on the stage display if you want it there).",
      "In this app, open Settings → Screens → Connection, enter the port and the message name, then press Test connection.",
      "Press Send test caption and check it appears on the big screen.",
    ],
    shortcutsTitle: "Keyboard shortcuts",
    back: "Back to Live",
  },

  // review 2026-11-18: the Clear button (the same action as Esc), Fix last refused, restart, closed feed
  clearBtn: "Clear", clearKey: "Esc",
  clearTitle: "Wipe the captions now: the big screen, the stage display and the captions display. Remove last can't bring them back. New captions start with the next phrase.",
  fixStale: "A newer caption came in, so nothing was changed.",
  fixChanged: "The last caption changed while you typed (a newer one came in, or it was removed), so nothing was changed.",
  resumed: "Restarted after a problem — captions resumed",
  resumedFailed: "Restarted after a problem — captions did not start again: press Start",
  connClosed: "This window lost its connection for good (the PIN changed, or Live Remote was turned off). Close it and open it again.",
};

export function fmtS(s) { return s == null ? "–" : `${Number(s).toFixed(1)} s`; }

// "12:04" (or "1:02:09")
export function clock(sec) {
  const s = Math.max(0, Math.floor(sec || 0)), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${ss}` : `${m}:${ss}`;
}
