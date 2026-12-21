// Live screen (docs/APP_PLAN.md §1.3 "Live", controls §1.4), matching docs/ui_mockup/live.html:
// sound meter, Heard / On screen / Both text display, health pills, problem banner, and the
// control deck: Hide captions above Input gain and Quality above Speaker on the left, the big
// Start/Stop dial with its Delay arc, then Music above Translator and Summaries above Live Voice on the
// right (the outer columns sit out at the edges). Every small knob is the same size. The (i) next to
// Live Voice shows the address listeners open.
import { S } from "../i18n/strings.en.js";
import { frame } from "../components/frame.js";
import { mountMeter } from "../components/meter.js";
import { knob } from "../components/knob.js";
import { gainKnob } from "../components/gainknob.js";
import { intentFor, callFor, spaceGate, isLive } from "../components/keys.js";
import { dialFor, delayOf, pillsFor, bannerFor, heardLines, ppStrip } from "../components/status.js";
import { send, messageFor, routeFor } from "../components/actions.js";
import { toast } from "../components/toast.js";
import { ask } from "../components/dialog.js";
import { get, REMOTE } from "../core/api.js";
import { call as settingsCall } from "./setup/kit.js";

const VIEWS = ["heard", "screen", "both"];
const HOLD_MS = 600;
const setHTML = (node, html) => { if (node._html !== html) { node._html = html; node.innerHTML = html; } };
let resumedSeen = false;                               // "restarted after a problem": said once per page
const RESUMED = "restarted after a problem";            // lifecycle.RESUMED_WARNING (the Mac app relaunched it)
const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

const DECK = `
  <div class="mirror" data-mirror>
    <div class="mtabs">
      <div class="mtablist" role="tablist" aria-label="What to show">
        ${VIEWS.map(v => `<button class="mtab" role="tab" data-view="${v}">${S.tabs[v]}</button>`).join("")}
      </div>
      <span class="sub tabhint">${S.tabs.hint} <span class="hidtag">${S.tabs.hiddenTag}</span></span>
      <button type="button" class="clearbtn" data-clear title="${S.clearTitle}">${S.clearBtn} <kbd>${S.clearKey}</kbd></button>
    </div>
    <div class="views" data-views>
      <div class="view v-heard" role="tabpanel">
        <div class="vhead sub" data-heardhead></div>
        <div class="heard" data-heard></div>
      </div>
      <div class="view v-screen" role="tabpanel">
        <div class="vhead sub"><span data-screenhead></span> <span class="hidtag">${S.screenHiddenTag}</span></div>
        <div class="screen" data-screen aria-live="polite"></div>
      </div>
    </div>
    <details class="earlier"><summary class="sub">${S.history}</summary><ol data-history></ol></details>
  </div>

  <div class="ledrow">
    <div class="pills">
      <span class="pill" data-pill="sound"><i></i><span></span></span>
      <span class="pill" data-pill="pp"><i></i><span></span></span>
      <span class="pill" data-pill="pace"><i></i><span></span></span>
      <span class="pill" data-pill="voice" hidden><i></i><span></span></span>
      <span class="pill" data-pill="engine" hidden><i></i><span></span></span>
    </div>
  </div>

  <div class="banner" data-banner role="alert"><p></p><button class="bbtn"></button></div>

  <div class="deck">
    <div class="ctlrow left">
      <div class="ctlstack">
        <div class="ctl hidectl">
          <button class="hidebtn" data-hide aria-pressed="false" aria-label="${S.hide}" title="${S.hideTitle}">
            <svg viewBox="0 0 32 32" aria-hidden="true">
              <path d="M9 22H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h20a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3"/>
              <path class="tri" d="M16 19l6 7H10z"/>
              <path class="slash" d="M5 4l22 22"/>
            </svg>
          </button>
          <div class="label">${S.hide}</div>
          <div class="sub">${S.hideKey}</div>
        </div>
        <div class="ctl" data-k-gain></div>
      </div>
      <div class="ctlstack">
        <div class="ctl" data-k-prof></div>
        <div class="ctl" data-k-mode></div>
      </div>
    </div>
    <div class="ctl center">
      <div class="bigwrap">
        <svg viewBox="0 0 260 230" aria-hidden="true">
          <path d="M 176 13 A 112 112 0 0 1 176 207" fill="none" stroke="#0e2a33" stroke-width="10"/>
          <path data-arc d="M 176 13 A 112 112 0 0 1 176 207" fill="none" stroke="var(--lime)" stroke-width="6"
                pathLength="100" stroke-dasharray="0 100" class="arc"/>
          <circle data-arcdot r="5" fill="var(--cyan-hi)" cx="176" cy="13" class="arcdot"/>
        </svg>
        <div class="arc-lbl"><div class="label">${S.delay}</div><div class="v" data-delay>–</div></div>
        <div class="arc-ticks" style="top:4px;right:94px">0 s</div>
        <div class="arc-ticks" style="top:204px;right:94px">10 s</div>
        <button class="big" data-big aria-describedby="lt-bighint">
          <span class="ring"></span><span class="hold"></span><span class="tri"></span>
          <span class="face"><strong data-bigtxt></strong><small data-bigsub></small></span>
        </button>
      </div>
      <div class="sub" id="lt-bighint" data-bighint></div>
    </div>
    <div class="ctlrow right">
      <div class="ctlstack">
        <div class="ctl" data-k-music title="${S.music.title}"></div>
        <div class="ctl" data-k-engine title="${S.engine.title}"></div>
      </div>
      <div class="ctlstack">
        <div class="ctl" data-k-summ title="${S.summaries.title}"></div>
        <div class="ctl" data-k-voice title="${S.voice.title}"></div>
      </div>
    </div>
  </div>
  <div class="sr" data-announce aria-live="polite"></div>`;

export function render(el, store) {
  let s = store.get() || {};
  const unbind = [];
  const f = frame(el, { onNames: () => run("terms") });
  f.panel.innerHTML = `<div class="meterwrap" data-meterwrap><div data-meterbox></div>
    <div class="ppstrip" data-ppstrip role="status" hidden><i></i><span class="t"><strong></strong> · <span></span></span><button type="button"></button></div>
  </div>${DECK}`;
  const q = sel => f.panel.querySelector(sel);
  const meter = mountMeter(q("[data-meterbox]"));

  // input gain knob: saved as live.input_gain_db; the engine applies it from the next frame.
  // A hand turn switches the automatic gain off (saved with the value), so the knob never
  // fights the engine; switching Auto off keeps the gain it reached (no jump).
  let gainTimer = null, gainAuto = !!(s.audio && s.audio.gain_auto), gainNow = 0, autoT = 0;   // autoT: our last switch
  const saveGain = async v => {
    clearTimeout(gainTimer); gainTimer = null;
    const values = { "live.input_gain_db": v };
    if (gainAuto) { values["live.input_gain_auto"] = false; gainAuto = false; gain.setAuto(false); autoT = Date.now(); }
    const r = await settingsCall("PUT", "settings", { values });
    if (!r.ok) toast(S.toast.failed, "warn");
  };
  const gain = gainKnob(q("[data-k-gain]"), {
    label: S.meter.gain, keys: S.meter.gainKeys, min: -12, max: 30, fmt: S.meter.gainDb,
    onChange: v => { clearTimeout(gainTimer); gainTimer = setTimeout(() => saveGain(v), 150); },   // the meter follows while turning
    onCommit: saveGain,
    auto: { label: S.meter.auto, title: S.meter.autoTitle, onToggle: async on => {
      gainAuto = on; gain.setAuto(on); autoT = Date.now();
      const values = { "live.input_gain_auto": on };
      if (!on) values["live.input_gain_db"] = Math.round(gainNow);
      const r = await settingsCall("PUT", "settings", { values });
      if (!r.ok) toast(S.toast.failed, "warn");
    } },
  });
  gain.setAuto(gainAuto);

  // the captions tab is the app's setting (live.caption_view), so the app's window and Live Remote show
  // the same one; an older app without it: this window's own choice, as before
  let view = "screen", viewWant = null;
  try { view = localStorage.getItem("lt.view") || "screen"; } catch { /* private mode */ }
  if (!VIEWS.includes(view)) view = "screen";
  const viewNow = () => {
    if (viewWant !== null && viewWant === s.caption_view) viewWant = null;    // the setting has landed
    return viewWant ?? (VIEWS.includes(s.caption_view) ? s.caption_view : view);
  };
  const setView = async v => {
    try { localStorage.setItem("lt.view", v); } catch { /* ignore */ }
    view = v;
    if (s.caption_view === undefined) return paint();   // an older app: this window only
    viewWant = v; paint();
    const r = await settingsCall("PUT", "settings", { values: { "live.caption_view": v } });
    if (!r.ok) { viewWant = null; paint(); }
  };
  f.panel.querySelectorAll(".mtab").forEach(t => { t.onclick = () => setView(t.dataset.view); });

  const setMode = knob(q("[data-k-mode]"), {
    id: "mode", label: S.mode.label, keys: S.mode.keys, face: S.mode.face,
    positions: [
      { value: "ro-en", label: S.mode.knob["ro-en"], at: "left:-14px;top:66px", angle: 50 },
      { value: "auto", label: S.mode.knob.auto, at: "left:50%;top:-12px;transform:translateX(-50%)", angle: 180 },
      { value: "en-ro", label: S.mode.knob["en-ro"], at: "right:-14px;top:66px", angle: -50 },
    ],
    onPick: m => run({ auto: "mode_auto", "ro-en": "mode_ro", "en-ro": "mode_en" }[m]),
  });
  const setProf = knob(q("[data-k-prof]"), {
    id: "prof", label: S.quality.label, keys: S.quality.keys, face: S.quality.face,
    positions: [
      { value: "fast", label: S.quality.knob.fast, at: "left:-4px;top:66px", angle: 50 },
      { value: "quality", label: S.quality.knob.quality, at: "right:-4px;top:66px", angle: -50 },
    ],
    onPick: p => { if (p !== s.profile) run("quality"); },
  });
  // AI / Local: who translates the captions. Without a key the knob stays on Local and says why.
  const setEngine = knob(q("[data-k-engine]"), {
    id: "engine", label: S.engine.label, keys: S.engine.keys, face: S.engine.face,
    positions: [
      { value: "local", label: S.engine.knob.local, at: "left:-4px;top:66px", angle: 50 },
      { value: "ai", label: S.engine.knob.ai, at: "right:-4px;top:66px", angle: -50 },
    ],
    onPick: e => { if (e !== (s.ai?.selected || "local")) run({ ai: "engine_ai", local: "engine_local" }[e]); },
  });
  // Music: Song on and off by itself when singing is heard (live.song_detect)
  const musicOn = () => !!s.song_detect;
  const setMusic = knob(q("[data-k-music]"), {
    id: "music", label: S.music.label, keys: S.music.keys, face: S.music.face,
    positions: [
      { value: "off", label: S.music.knob.off, at: "left:-4px;top:66px", angle: 50 },
      { value: "on", label: S.music.knob.on, at: "right:-8px;top:66px", angle: -50 },
    ],
    onPick: v => { if ((v === "on") !== (musicWant ?? musicOn())) run("music"); },
  });
  let musicWant = null;
  // Summaries: what Live Voice does when it falls behind (voice.summaries). AI needs a key, like the Translator.
  const summSel = () => s.ai?.summaries?.selected || "local";
  const setSumm = knob(q("[data-k-summ]"), {
    id: "summ", label: S.summaries.label, keys: S.summaries.keys, face: S.summaries.face,
    positions: [
      { value: "off", label: S.summaries.knob.off, at: "left:-4px;top:66px", angle: 50 },
      { value: "local", label: S.summaries.knob.local, at: "left:50%;top:-12px;transform:translateX(-50%)", angle: 180 },
      { value: "ai", label: S.summaries.knob.ai, at: "right:-4px;top:66px", angle: -50 },
    ],
    onPick: (v, stepped) => {
      if (v === summSel()) return;
      // a click on the knob itself steps on; with no key it steps past AI to Off, as the S key does
      if (v === "ai" && stepped && s.ai && !s.ai.available) v = "off";
      run("summaries_" + v);
    },
  });
  // Live Voice on / off: the same setting as the switch in Settings → Live Voice
  const voiceOn = () => !!(s.voice && s.voice.enabled);
  const setVoice = knob(q("[data-k-voice]"), {
    id: "voice", label: S.voice.label, keys: S.voice.keys, face: S.voice.face,
    positions: [
      { value: "off", label: S.voice.knob.off, at: "left:-4px;top:66px", angle: 50 },
      { value: "on", label: S.voice.knob.on, at: "right:-4px;top:66px", angle: -50 },
    ],
    onPick: v => { if ((v === "on") !== voiceOn()) run("voice"); },
  });
  let voiceWant = null;                                  // what we asked for, until the state agrees

  // the (i) next to Live Voice: the address listeners open, its QR code (drawn by the Mac app) and who listens
  // (added after knob() has filled the slot: it replaces whatever was in it)
  const vk0 = q("[data-k-voice]");
  vk0.querySelector(".label").insertAdjacentHTML("beforeend",
    ` <button class="vinfo" type="button" data-vinfo aria-label="${S.voice.info}" aria-expanded="false" aria-controls="lt-vpop">i</button>`);
  vk0.insertAdjacentHTML("beforeend", `<div class="vpop" id="lt-vpop" data-vpop role="region" aria-live="polite" aria-label="${S.voice.infoHead}" hidden>
      <div class="vqr" data-vqr aria-hidden="true"></div>
      <div class="vtxt"><div class="vh">${S.voice.infoHead}</div>
        <div class="vstep">${S.voice.step1}</div><div class="vstep">${S.voice.step2}</div>
        <div class="vurl" data-vurl></div><div class="vmeta" data-vmeta></div></div>
    </div>`);
  const vpop = q("[data-vpop]");
  const vinfo = q("[data-vinfo]");
  const showPop = open => { vpop.hidden = !open; vinfo.setAttribute("aria-expanded", String(open)); };
  vinfo.addEventListener("click", e => { e.stopPropagation(); showPop(vpop.hidden); });
  const closePop = e => { if (!vpop.hidden && !vpop.contains(e.target) && e.target !== vinfo) showPop(false); };
  const escPop = e => {
    if (e.key !== "Escape" || vpop.hidden) return;
    if (e.target.closest?.("dialog")) { showPop(false); return; }   // a dialog on top takes its own Esc
    e.stopImmediatePropagation(); showPop(false); vinfo.focus();
  };
  addEventListener("click", closePop);
  addEventListener("keydown", escPop, true);           // Esc closes the card first (Esc is also Clear)
  unbind.push(() => { removeEventListener("click", closePop); removeEventListener("keydown", escPop, true); });
  let qrFor = null;
  function paintPop(v) {
    q("[data-vurl]").textContent = v.url || (v.enabled ? S.voice.noLan : S.voice.noUrl);
    q("[data-vurl]").classList.toggle("none", !v.url);
    const ro = v.listeners?.ro ?? 0, en = v.listeners?.en ?? 0;
    q("[data-vmeta]").textContent = v.enabled ? S.voice.listening(ro + en, ro, en) : "";
    const box = q("[data-vqr]");
    box.hidden = !v.url;
    if (v.url === qrFor) return;
    qrFor = v.url || null;
    box.replaceChildren();
    const bridge = window.webkit?.messageHandlers?.qrCode;   // the Mac app draws the code (CoreImage), as in Settings
    if (v.url && bridge) bridge.postMessage({ text: v.url }).then(src => {
      if (typeof src === "string" && src.startsWith("data:image/png") && qrFor === v.url) {
        const img = new Image(104, 104); img.src = src; img.alt = ""; box.replaceChildren(img);
      } else if (qrFor === v.url) qrFor = null;                      // ask again at the next paint
    }, () => { if (qrFor === v.url) qrFor = null; });
  }

  // ---- actions ----------------------------------------------------------------------------
  const say = t => { q("[data-announce]").textContent = t; };
  const DONE = {
    pause: b => (b.on ? S.toast.hidden : S.toast.shown), blank: () => S.toast.blanked,
    retract: () => S.toast.removed, correct: () => S.toast.fixed, reconnect: () => S.toast.reconnecting,
    restart_captions: () => S.toast.restarting,
    start: () => S.toast.started, stop: () => S.toast.stopped,
    mode: b => S.toast.mode(S.mode.long[b.mode]), profile: b => S.toast.quality(S.quality.long[b.profile] || b.profile),
    engine: b => S.toast.engine(S.engine.long[b.engine] || b.engine),
    summaries: b => S.summaries.set(S.summaries.long[b.summaries] || b.summaries),
    terms: b => S.toast.termsSaved(b.lines.length),
  };
  async function post(call) {
    const [action, body] = call;
    const res = await send(action, body);
    if (res.ok && res.data && typeof res.data === "object" && "running" in res.data) store.set({ ...store.get(), ...res.data });
    const stale = res.data?.error === "stale";            // Fix last: a newer caption came in meanwhile
    const msg = stale ? (S.fixChanged || S.fixStale) : messageFor(res, action) || DONE[action]?.(body);
    const calm = res.notBuilt || stale || res.data?.error === "nothing_to_change";
    toast(msg, res.ok ? "ok" : calm ? "info" : "warn");
    if (res.ok && msg) say(msg);
    return res;
  }
  async function run(intent) {
    // no key on this Mac: the Translator knob is disabled, and says why (nothing is sent)
    if ((intent === "engine_ai" || (intent === "engine" && (s.ai?.selected || "local") === "local"))
        && s.ai && !s.ai.available) {
      toast(S.engine.noKey, "info", 4000); say(S.engine.noKey); return;
    }
    if (intent === "summaries" && summSel() === "local" && s.ai && !s.ai.available) intent = "summaries_off";  // S skips AI
    if (intent === "summaries_ai" && s.ai && !s.ai.available) {
      toast(S.engine.noKey, "info", 4000); say(S.engine.noKey); return;
    }
    if (intent === "music") {                            // the Music knob (M)
      const on = !(musicWant ?? musicOn());
      musicWant = on; setMusic(on ? "on" : "off");
      const r = await settingsCall("PUT", "settings", { values: { "live.song_detect": on } });
      if (!r.ok) { musicWant = null; paint(); }
      toast(r.ok ? (on ? S.music.on : S.music.off) : S.toast.failed, r.ok ? "ok" : "warn");
      if (r.ok) say(on ? S.music.on : S.music.off);
      return;
    }
    if (intent === "view") return setView(VIEWS[(VIEWS.indexOf(viewNow()) + 1) % VIEWS.length]);
    if (intent === "voice") {                            // the Live Voice knob (L)
      const on = !(voiceWant ?? voiceOn());
      voiceWant = on; setVoice(on ? "on" : "off");
      const r = await settingsCall("PUT", "settings", { values: { "voice.enabled": on } });
      if (!r.ok) { voiceWant = null; paint(); }
      toast(r.ok ? (on ? S.voice.on : S.voice.off) : S.toast.failed, r.ok ? "ok" : "warn");
      if (r.ok) say(on ? S.voice.on : S.voice.off);
      return;
    }
    if (intent === "pp_on") {                            // the strip's "Turn on": Settings → ProPresenter on
      const r = await settingsCall("PUT", "settings", { values: { "propresenter.enabled": true } });
      toast(r.ok ? S.toast.ppOn : S.toast.failed, r.ok ? "ok" : "warn");
      return;
    }
    if (intent === "fix") {
      // the caption box's last caption (after Remove last, the one before it, still on screen);
      // an older app (no last_seq) or a caption not in the lines yet: the newest line
      const lines = [...(s.lines || [])].reverse();
      const last = (Number.isInteger(s.last_seq) && lines.find(l => l.dst && l.seq === s.last_seq))
        || lines.find(l => l.dst);
      if (!last) return toast(S.toast.nothingToFix, "info");
      const r = await ask({ title: S.fix.title, hint: S.fix.hint, value: last.dst, ok: S.fix.ok, cancel: S.fix.cancel });
      // based_on(_seq): the caption the operator was fixing (its number in the caption box); the app
      // changes nothing if the last caption is another one by now (a newer one, or this one removed)
      if (r && r.text.trim()) {
        const [a, b] = callFor("correct", s, { text: r.text.trim() });
        post([a, { ...b, based_on: last.dst, ...(Number.isInteger(last.seq) ? { based_on_seq: last.seq } : {}) }]);
      }
      return;
    }
    if (intent === "terms") {
      // the list replaces today's list, so start from what is already there
      let now = [];
      try { now = (await get("terms")).lines || []; } catch { /* no answer: start empty */ }
      const r = await ask({ title: S.terms.title, hint: S.terms.hint, value: now.join("\n"), multiline: true,
                            check: S.terms.save, ok: S.terms.ok, cancel: S.terms.cancel });
      if (!r) return;                                    // cancelled: today's list stays as it was
      const lines = r.text.split("\n").map(x => x.trim()).filter(Boolean);
      if (lines.length || now.length) post(callFor("terms", s, { lines, save: r.checked }));
      return;
    }
    const call = callFor(intent, s);
    if (call) return post(call);
    const route = routeFor(intent);
    if (route) {                                         // Live Remote shows the Live screen only
      if (REMOTE) toast(S.toast.onCaptionsMac, "info"); else location.hash = route;
      return;
    }
    return post([intent, {}]);                           // a backend-named action we don't know yet
  }

  // ---- Start / Stop: Space (twice, or held) and the dial (click to start, hold to stop) ----
  const gate = spaceGate(500);
  let spaceTimer = 0;
  const big = q("[data-big]");
  const holdStart = () => { big.classList.add("holding"); };
  const holdEnd = () => { big.classList.remove("holding"); };
  function pressStart() {
    const g = gate(s);
    if (g === "start") run("start");
    else if (g === "stop") { holdEnd(); run("stop"); }
    else if (g === "armed") { toast(S.toast.pressAgain, "info", 1200); say(S.toast.pressAgain); }
    else if (s.phase === "needs_setup") location.hash = "#setup";
  }
  let dialTimer = 0, dialHeld = false;
  big.addEventListener("pointerdown", e => {
    if (e.button !== 0 || !isLive(s)) return;
    dialHeld = false; holdStart();
    dialTimer = setTimeout(() => { dialHeld = true; holdEnd(); run("stop"); }, HOLD_MS);
  });
  const cancelDial = () => { clearTimeout(dialTimer); holdEnd(); };
  big.addEventListener("pointerup", cancelDial);
  big.addEventListener("pointerleave", cancelDial);
  big.addEventListener("click", e => {
    if (dialHeld) { dialHeld = false; return; }
    if (e.detail === 0) return pressStart();             // Enter on the focused dial acts like Space
    if (isLive(s)) { toast(S.holdToStop, "info", 1800); return; }
    if (s.phase === "needs_setup") { location.hash = "#setup"; return; }
    if (!s.offline && ["ready", "stopped", "error"].includes(s.phase ?? "ready")) run("start");
  });

  const onKey = e => {
    if (e.target.closest?.("input, textarea, select, dialog, [contenteditable]")) return;
    const intent = intentFor(e);
    if (!intent) return;
    e.preventDefault();
    if (intent === "toggle") {
      if (e.repeat) return;
      const wasLive = isLive(s);
      pressStart();
      if (wasLive) {                                     // holding Space for 0.6 s also stops
        holdStart();
        spaceTimer = setTimeout(() => { if (isLive(s)) { holdEnd(); run("stop"); } }, HOLD_MS);
      }
      return;
    }
    if (e.repeat) return;
    run(intent);
  };
  const onKeyUp = e => { if (e.key === " ") { clearTimeout(spaceTimer); holdEnd(); } };
  addEventListener("keydown", onKey);
  addEventListener("keyup", onKeyUp);
  unbind.push(() => { removeEventListener("keydown", onKey); removeEventListener("keyup", onKeyUp); });

  q("[data-hide]").onclick = () => run("pause");
  q("[data-clear]").onclick = () => run("blank");       // Clear: the same one-shot wipe as Esc
  q("[data-banner] .bbtn").onclick = () => { const b = bannerFor(s); if (b) run(b.action.id); };
  q("[data-ppstrip] button").onclick = () => { const p = ppStrip(s); if (p) run(p.action.id); };

  // ---- paint ------------------------------------------------------------------------------
  let lastPhase = null;
  let liveSince = null;                                  // until the backend sends elapsed_s
  function paint() {
    if (isLive(s)) liveSince ??= Date.now(); else liveSince = null;
    const d = dialFor(s.elapsed_s == null && liveSince ? { ...s, elapsed_s: (Date.now() - liveSince) / 1000 } : s);
    big.dataset.ring = d.ring;
    q("[data-bigtxt]").textContent = d.big;
    q("[data-bigsub]").textContent = d.small;
    big.setAttribute("aria-label", `${d.small}${d.live ? "" : `. ${d.hint}`}`);
    q("[data-bighint]").textContent = d.hint;
    if (d.phase !== lastPhase) { if (lastPhase !== null) say(S.phaseWord[d.phase] || d.phase); lastPhase = d.phase; }

    setMode(s.mode || "auto");
    setProf(s.profile || "fast");
    setEngine(s.ai?.selected || "local");
    const ek = q("[data-k-engine]");
    ek.dataset.state = s.ai?.state || "local";           // fallback / no_key: amber ring
    ek.classList.toggle("nokey", !!s.ai && !s.ai.available);
    ek.title = s.ai && !s.ai.available ? S.engine.noKey : S.engine.title;
    ek.setAttribute("aria-disabled", String(!!s.ai && !s.ai.available && (s.ai.selected || "local") === "local"));
    if (voiceWant !== null && voiceWant === voiceOn()) voiceWant = null;   // the setting has landed
    const vOn = voiceWant ?? voiceOn();
    setVoice(vOn ? "on" : "off");
    const vk = q("[data-k-voice]");
    vk.dataset.state = !vOn ? "off" : s.voice?.enabled && s.voice?.model === false ? "missing" : s.voice?.state || "starting";
    paintPop(s.voice || {});

    if (musicWant !== null && musicWant === musicOn()) musicWant = null;
    setMusic((musicWant ?? musicOn()) ? "on" : "off");
    q("[data-k-music]").dataset.state = (musicWant ?? musicOn()) ? (s.song && s.song_auto ? "song" : "on") : "off";

    const sm = s.ai?.summaries || { selected: "local", state: "local" };
    setSumm(sm.selected);
    const sk = q("[data-k-summ]");
    sk.dataset.state = !vOn ? "idle" : sm.selected === "ai" && sm.state !== "ai" ? "fallback" : sm.selected;
    sk.classList.toggle("nokey", !!s.ai && !s.ai.available);
    sk.title = !vOn ? `${S.summaries.title}\n${S.summaries.voiceOff}`
      : sk.dataset.state === "fallback" ? (s.ai && !s.ai.available ? S.engine.noKey : S.summaries.fallback) : S.summaries.title;

    const hidden = !!s.paused;
    const hb = q("[data-hide]");
    hb.classList.toggle("on", hidden); hb.setAttribute("aria-pressed", hidden);
    q("[data-mirror]").classList.toggle("hidden", hidden && !s.display?.show_hidden);   // show_hidden: Hide is ProPresenter's only

    // the speaker's language and the captions' language
    const srcLang = s.mode === "en-ro" ? "en" : s.mode === "ro-en" ? "ro" : s.lang || "ro";
    const dstLang = srcLang === "en" ? "ro" : "en";
    q("[data-heardhead]").textContent = S.heardHead(S.lang[srcLang]);
    q("[data-screenhead]").textContent = S.screenHead(S.lang[dstLang]);
    const hv = heardLines(s, viewNow() === "heard" ? 4 : 2);
    setHTML(q("[data-heard]"), hv.length
      ? hv.map((t, i) => `<div class="${i < hv.length - 1 ? "old" : ""}">${esc(t)}</div>`).join("")
      : `<div class="empty">${S.nothingYet.heard}</div>`);
    const scr = q("[data-screen]");
    const screenText = s.screen || "";
    if (scr.dataset.text !== screenText) {
      scr.dataset.text = screenText;
      const txt = document.createElement("div");           // inner block: the compact layout keeps its last lines
      txt.textContent = screenText || S.nothingYet.screen;
      scr.replaceChildren(txt);
      scr.classList.toggle("empty", !screenText);
    }
    const shown = viewNow();
    q("[data-views]").dataset.view = shown;
    f.panel.querySelectorAll(".mtab").forEach(t => t.setAttribute("aria-selected", t.dataset.view === shown));
    const hist = (s.lines || []).slice(-10).reverse();
    setHTML(q("[data-history]"), hist.length
      ? hist.map(l => `<li><span class="src">${esc(l.src)}</span><span class="dst${l.dst ? "" : " none"}">${l.dst ? esc(l.dst) : S.notShown}</span></li>`).join("")
      : `<li class="empty">${S.historyEmpty}</li>`);

    // delay arc: 0–10 s, amber over 6 s
    const dl = delayOf(s), pct = dl == null ? 0 : Math.min(100, dl * 10);
    const arc = q("[data-arc]");
    arc.setAttribute("stroke-dasharray", `${pct} 100`);
    arc.setAttribute("stroke", dl > 6 ? "var(--amber)" : "var(--lime)");
    const a = (-60 + pct * 1.2) * Math.PI / 180;
    q("[data-arcdot]").setAttribute("cx", 120 + 112 * Math.cos(a));
    q("[data-arcdot]").setAttribute("cy", 110 + 112 * Math.sin(a));
    const dv = q("[data-delay]");
    dv.textContent = dl == null ? "–" : `${dl.toFixed(1)} s`;
    dv.title = S.delayTitle(s.latency_last, s.latency_median);

    const pills = pillsFor(s, meter.key());
    for (const [k, pill] of Object.entries(pills)) {
      const p = q(`[data-pill="${k}"]`);
      p.hidden = !pill;                                  // Live Voice off: no VOICE light at all
      if (!pill) continue;
      const [cls, txt] = pill;
      p.className = `pill ${cls}`;
      p.dataset.state = cls || "ok";
      if (p.lastChild.textContent !== txt) p.lastChild.textContent = txt;
    }

    const ps = ppStrip(s), strip = q("[data-ppstrip]");
    q("[data-meterwrap]").classList.toggle("pp-alert", !!ps);
    strip.hidden = !ps;
    if (ps) {
      strip.dataset.code = ps.code;
      strip.querySelector("strong").textContent = ps.title;
      strip.querySelector(".t > span").textContent = ps.msg;
      strip.querySelector("button").textContent = ps.action.label;
    }

    const b = bannerFor(s), bn = q("[data-banner]");
    bn.classList.toggle("show", !!b);
    if (b) {
      bn.dataset.severity = b.severity; bn.dataset.code = b.code;
      if (bn.firstChild.textContent !== b.msg) bn.firstChild.textContent = b.msg;
      bn.lastChild.textContent = b.action.label;
    } else { delete bn.dataset.code; }

    const resumedW = !resumedSeen && (s.warnings || []).find(w => String(w).startsWith(RESUMED));
    if (resumedW) {
      resumedSeen = true;                                // the app was restarted mid-service: live again, or
      // (lifecycle.RESUMED_FAILED_WARNING) Start failed and the operator must press it
      const t = String(resumedW).includes("press Start") ? (S.resumedFailed || S.resumed) : S.resumed;
      toast(t, "info", 10000); say(t);
    }

    f.update(s);
  }

  unbind.push(store.subscribe(next => {
    s = next || {};
    if (s.audio) meter.update(s.audio);
    if (s.audio && typeof s.audio.gain_db === "number" && !gainTimer) { gainNow = s.audio.gain_db; gain.set(s.audio.gain_db); }
    // the switch follows the saved setting, but not a state sent before our own switch landed
    if (s.audio && typeof s.audio.gain_auto === "boolean" && !gainTimer && s.audio.gain_auto !== gainAuto
        && Date.now() - autoT > 2000) {
      gainAuto = s.audio.gain_auto; gain.setAuto(gainAuto);
    }
    paint();
  }));
  // the elapsed clock and the pills follow the meter between state updates
  const t = setInterval(paint, 500);
  unbind.push(() => clearInterval(t), () => meter.destroy());
  return () => unbind.forEach(fn => fn());
}
