// The plugin-style frame every screen shares (docs/ui_mockup/live.html, APP_PLAN §1.3: Setup,
// Settings and Help use the same frame): a black toolbar strip of bevelled buttons, the
// teal panel with a glowing edge, and the LIVE|TRANSLATE footer. It is the app's only header and
// navigation (index.html has none). The button for the screen on show has aria-current="page".
// frame(el, {onRehearsal, onNames}) -> {panel, setSetupName(text), update(state)}.
import { S } from "../i18n/strings.en.js";
import { send, messageFor } from "./actions.js";
import { toast } from "./toast.js";
import { REMOTE } from "../core/api.js";

// Loads styles/live.css once; resolves when it has applied (so nothing flashes unstyled).
let loaded = null;
export function ensureStyles() {
  if (loaded) return loaded;
  const l = document.createElement("link");
  l.rel = "stylesheet"; l.href = new URL("../styles/live.css", import.meta.url).href; l.dataset.liveCss = "";
  loaded = new Promise(res => { l.onload = l.onerror = res; });
  document.head.append(l);
  return loaded;
}

// toolbar button -> the screen it opens (the wide setup button opens Settings)
const GOES = { live: "live", setup: "settings/general", names: "settings/names", monitor: "monitor", settings: "settings", help: "help" };

export function frame(el, opts = {}) {
  const here = (location.hash.slice(1).split("/")[0] || "live");
  el.innerHTML = `
    <div class="unit" style="visibility:hidden">
      <nav class="tbar" aria-label="${S.toolbar.navLabel}">
        <div class="tlogo" aria-hidden="true">LT</div>
        <button class="tb" data-tb="live" title="${S.toolbar.liveHint}">${S.toolbar.live}</button>
        <button class="tb" data-tb="rehearsal" title="${S.toolbar.rehearsalHint}">${S.toolbar.rehearsal}</button>
        <button class="tb wide" data-tb="setup" title="${S.toolbar.setupHint}"></button>
        <button class="tb tdisp" data-tb="display" title="${S.toolbar.displayHint}" aria-label="${S.toolbar.display}"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span>${S.toolbar.display}</span></button>
        <button class="tb" data-tb="monitor" title="${S.toolbar.monitorHint}">${S.toolbar.monitor}</button>
        <button class="tb" data-tb="names">${S.toolbar.names}</button>
        <button class="tb" data-tb="settings">${S.toolbar.settings}</button>
        <button class="tb" data-tb="help" title="${S.toolbar.helpHint}" aria-label="${S.toolbar.helpHint}">${S.toolbar.help}</button>
      </nav>
      <div class="panel"><div class="panel-body"></div>
        <div class="foot">
          <div class="mark">${S.app.mark[0]}<span></span>${S.app.mark[1]}</div>
          <div class="brand"><b>${S.app.brand}</b><span data-where>${S.app.offline}</span></div>
        </div>
      </div>
    </div>`;
  const unit = el.querySelector(".unit");
  ensureStyles().then(() => { unit.style.visibility = ""; });
  const tb = n => el.querySelector(`[data-tb="${n}"]`);
  const go = name => () => { location.hash = `#${name}`; };
  // a toggle: pressed again while the recording plays, it stops the rehearsal
  let rehearsing = false;
  const setRehearsing = on => {
    rehearsing = !!on;
    tb("rehearsal").classList.toggle("on", rehearsing);
    tb("rehearsal").setAttribute("aria-pressed", String(rehearsing));
    tb("rehearsal").title = rehearsing ? S.toolbar.rehearsalStopHint : S.toolbar.rehearsalHint;
  };
  tb("rehearsal").onclick = opts.onRehearsal || (async () => {
    const stopping = rehearsing;
    const res = await send(stopping ? "stop" : "rehearsal", {});   // no sample: the first recording in samples/
    if (res.ok) setRehearsing(stopping ? false : res.data?.rehearsal ?? true);
    toast(messageFor(res) || (stopping ? S.toast.rehearsalStopped : S.toast.rehearsal), res.ok ? "ok" : "info");
  });
  setRehearsing(false);
  // its own window (the Mac app opens a separate captions window; a browser a new one)
  tb("display").onclick = () => window.open(new URL("display.html", location.href).href, "lt-captions");
  for (const [n, screen] of Object.entries(GOES)) if (!tb(n).onclick) tb(n).onclick = go(screen);
  if (opts.onNames) tb("names").onclick = opts.onNames;
  if (REMOTE) {             // Live Remote shows the Live screen only: other screens and windows stay on the captions Mac
    const there = () => toast(S.toast.onCaptionsMac, "info");
    for (const n of ["setup", "display", "monitor", "settings", "help"]) tb(n).onclick = there;
    if (!opts.onNames) tb("names").onclick = there;
  }
  // only the Live button stands for Live; Settings and Help for themselves
  for (const n of ["live", "monitor", "settings", "help"]) if (here === n) tb(n).setAttribute("aria-current", "page");
  const api = {
    panel: el.querySelector(".panel-body"),
    setSetupName(t) { if (tb("setup").textContent !== t) tb("setup").textContent = t; },
    // the part of the toolbar that follows the state: the setup name
    update(s) {
      s ||= {};
      if (rehearsing !== !!s.rehearsal) setRehearsing(s.rehearsal);
      api.setSetupName(S.toolbar.setupName(s.audio?.device,
        s.pp?.enabled === false ? "off" : !(s.pp ? !s.pp.connected : s.pp_error)));
      // the footer says "offline" only while it is true: with AI chosen, speech goes to the API as text
      const where = el.querySelector("[data-where]");
      const text = s.ai?.selected === "ai" ? S.app.online : s.ai?.summaries?.selected === "ai" ? S.app.onlineCatchup : S.app.offline;
      if (where && where.textContent !== text) where.textContent = text;
    },
  };
  return api;
}
