#@ MoveEye – Teil 639zzzzx: Unterseiten als Fenster über der Seite (Besitzer 15.11.2026) – Von unten / Mitte / Von der Seite oder «Ganze Seite» wie bisher (Einstellungen → Darstellung → Unterseiten, pro Gerät, ab Werk «Mitte»); gilt für Einstellungen, Schutz, Verlauf und Mehr, Live bleibt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, programm
#@ Einstieg: _pf_uf() (PAGE_FILTERS), _if_fx_keep() (INFO_FILTERS, 620: die Gästeseite behält im Rahmen ihren <header>), uf_tx(), uf_help();
#@   18.12.2026: Karte «Unterseiten» (#fx-card) gleich nach MWBAU «seite» zurück in #settings (vor den Zeilen von 639zzzg)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/claude_vollbild_zurueck_test.py, werkzeuge/claude_vorschau_test.py, werkzeuge/fenster_test.py, werkzeuge/ki_test.py,, werkzeuge/seiten_tempo_test.py
#@    werkzeuge/schliessen_alle_test.py, werkzeuge/sicherheit_karte_test.py, werkzeuge/gaesteseite_v2_test.py, _uf_selftest
#@ Entscheide: Unterseiten als Fenster, Stil wählbar (Besitzer 15.11.2026); ab Werk «Ganze Seite» (09.12.2026);
#@    eine Hülle für jedes Untermenü (09.12.2026); in Einstellungen, Schutz, Verlauf, Mehr eine Seite unter den Reitern, .fx-seite (moveeye-9, 31.12.2026); Gästeseite im Rahmen mit Titelbild (13.12.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (15.11.2026):
#   - 09.12.2026 (Besitzer, «alle Untermenüs wie Radio»): EINE Hülle für jedes Untermenü - Symbol + Titel oben links, rundes ✕
#     oben rechts; «Ganze Seite» = der ganze Bildschirm über den Leisten (wie das Radio), sonst der gewählte Stil. Bereiche in einer
#     Seite: MWFX.level (Ebene des offenen Fensters, ✕ = ein Schritt zurück), Inhalte auf Abruf: MWFX.panel; Prüfung:
#     werkzeuge/untermenues_wie_radio_test.py.
#   - Stil wählbar: «Von unten» (Blatt mit Griff, oben bleibt die Seite sichtbar), «Mitte» (Fenster, ringsum die Seite), «Von der
#     Seite» (von rechts, links ein Streifen der Seite) und «Ganze Seite» (wie bisher). Ab Werk «Mitte», ab 4.66.0 «Ganze Seite» (Besitzer 09.12.2026; eine eigene Wahl bleibt). Pro Gerät (mw-sheet,
#     WEB_UI_LOCAL): auf dem Handy passt anderes als am PC.
#   - Überall: Einstellungen (+ Kameras), Schutz, Verlauf und Mehr. Live bleibt unverändert (auch seine Zeilen), Simulator-Seite
#     ebenso (der 3D-Simulator bekommt die Wahl später).
#   - Schliessen: ✕, Tipp auf den Hintergrund, Esc, Zurück (Verlauf des Browsers). Wischen nur am Griff / an der Titelzeile:
#     nach unten (Von unten, Mitte), nach rechts (Von der Seite).
# Zwei Arten Unterseiten:
#   1. Teil 639zzzg (Einstellungen, Schutz, Verlauf): die Karte wandert schon heute nach #ms-page – hier wird #ms-page selbst zum
#      Fenster (MWFX.show / MWFX.hide), #s=… und Zurück bleiben, ein tabOpen ersetzt den Inhalt des offenen Fensters.
#   2. Mehr (eigene Seiten wie /radio, /morse, /karte): ein Rahmen (iframe) mit ?fenster=1 im Fenster; Kopf, Reiter und «‹ Mehr»
#      der Seite im Rahmen sind ausgeblendet. Adresse #f=/radio, Zurück schliesst. Links, die die Seite verlassen, öffnen in der
#      Hauptseite (auch ein tabOpen / location.href der Seite im Rahmen). /radio direkt aufgerufen = ganze Seite wie bisher.
#      Radio (639zzzzd, mwRadioHost): der Spieler läuft in der Hauptseite (mwRadioP), der Rahmen mit /radio zeigt ihn nur an.
#      📻 im Kopf und jeder Link auf /radio öffnet auf jeder Seite das Radio-Fenster (bei «Ganze Seite»: über den ganzen
#      Bildschirm). Spielt das Radio (mwRadioP.S.on), lädt die Hauptseite nicht neu: jeder andere Link öffnet seine Seite als
#      Rahmen über den ganzen Bildschirm mit eigenem Kopf (#p=…, Zurück schliesst). Spielt im Rahmen sonst noch Ton (<audio> /
#      <video>), bleibt er beim Schliessen unsichtbar stehen und kommt beim nächsten Öffnen derselben Seite unverändert zurück.
# Fokus bleibt im Fenster (Tab), danach zurück auf die Zeile; die Seite dahinter scrollt nicht mit; ohne Bewegung bei
# «Bewegung reduzieren» des Systems. Pi-Fenster (Tk): nicht betroffen (eigene Ansicht).
# ----------------------------------------------------------------------------
WEB_UI_LOCAL.add("mw-sheet")                                   # per device: a phone may want «From below», the PC «Middle»

UF_CSS = r"""<style id="fx-css">
/* 639zzzzx: sub-pages as a window over the page (bottom sheet / middle / side panel) */
html.fx-lock,html.fx-lock>body{overflow:hidden!important;overscroll-behavior:none}
#fx-dim{position:fixed;inset:0;z-index:236;background:rgba(0,0,0,.45);animation:fx-fade .2s ease-out;-webkit-tap-highlight-color:transparent}
#fx-dim.fx-out{animation:fx-fade-out .2s ease-in forwards}
.fx-win{position:fixed!important;z-index:237;display:block!important;margin:0!important;box-sizing:border-box;overflow:auto;overscroll-behavior:contain;
  -webkit-overflow-scrolling:touch;background:var(--bg,#0a0e14);color:var(--txt);border:1px solid var(--line);box-shadow:0 12px 48px rgba(0,0,0,.5);
  padding:0 14px calc(14px + env(safe-area-inset-bottom,0px));outline:none}
.fx-win.fx-bottom{left:max(0px,calc(50% - 380px));right:max(0px,calc(50% - 380px));bottom:0;top:max(64px,calc(env(safe-area-inset-top,0px) + 56px),11vh);
  border-radius:20px 20px 0 0;border-bottom:0;animation:fx-up .26s cubic-bezier(.2,.8,.2,1)}
.fx-win.fx-mid{left:max(14px,calc(50% - 380px));right:max(14px,calc(50% - 380px));top:max(72px,calc(env(safe-area-inset-top,0px) + 56px),10vh);
  bottom:max(40px,calc(env(safe-area-inset-bottom,0px) + 24px),7vh);border-radius:22px;padding-bottom:14px;animation:fx-pop .22s ease-out}
.fx-win.fx-side{top:0;bottom:0;right:0;left:max(60px,calc(100% - 560px));border-radius:20px 0 0 20px;border-right:0;animation:fx-left .26s cubic-bezier(.2,.8,.2,1)}
.fx-win.fx-bottom.fx-out{animation:fx-down-out .2s ease-in forwards}.fx-win.fx-mid.fx-out{animation:fx-pop-out .18s ease-in forwards}
.fx-win.fx-side.fx-out{animation:fx-right-out .2s ease-in forwards}
.fx-win.fx-full{inset:0;border:0;border-radius:0;box-shadow:none;animation:fx-fade .15s ease-out}.fx-win.fx-full.fx-out{animation:fx-fade-out .15s ease-in forwards}
.fx-win.fx-full>.fx-bar,.fx-win.fx-full>#ms-bar{padding-top:max(8px,env(safe-area-inset-top,0px))}.fx-win.fx-drag{animation:none!important;transition:none!important}
.fx-win.fx-back{transition:transform .2s ease-out}
/* 31.12.2026 (moveeye-9, part A): on Schutz, Verlauf, Einstellungen and Mehr a sub-menu is a PAGE at the place of the page: the tabs stay on top,
   «‹ Back» and a large title, nothing dimmed. --fx-kopf = lower edge of the header, --fx-pad = the left edge of the page's content */
.fx-win.fx-seite{top:var(--fx-kopf,0px);left:0;right:0;bottom:0;z-index:29;border:0;border-radius:0;box-shadow:none;padding-left:var(--fx-pad,14px);padding-right:var(--fx-pad,14px);animation:fx-fade .15s ease-out}
.fx-win.fx-seite.fx-out{animation:fx-fade-out .12s ease-in forwards}
body.fx-sp>header{position:sticky!important;top:0!important}html.fx-lock>body.fx-sp{overflow:visible!important}body.fx-sp>main{visibility:hidden}body.fx-sp>main :is(.fx-seite,[data-fx-up]){visibility:visible}
:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf){display:grid;grid-template-columns:auto minmax(0,1fr) auto auto;align-items:center;column-gap:10px;row-gap:5px;
  border-bottom:0;cursor:default;touch-action:auto;user-select:auto;-webkit-user-select:auto;min-height:0}
.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar{margin:0 calc(-1*var(--fx-pad,14px)) 8px;padding:4px var(--fx-pad,14px) 8px}.sg-kopf{margin:0;padding:0 0 10px;background:none}
.fx-win.fx-seite .fx-grab{display:none!important}.fx-win.fx-seite .fx-x:not(#_){background:none!important;color:var(--acc)!important;border-radius:0!important}
:is(.fx-win.fx-seite .fx-x,.sg-kopf .sg-z):focus-visible{outline-offset:1px!important;outline-width:2px}
:is(.fx-win.fx-seite .fx-x,.sg-kopf .sg-z){grid-column:1/-1;grid-row:1;justify-self:start;order:0;width:auto;height:auto;min-width:44px;min-height:44px!important;padding:0 12px 0 0!important;margin:0;
  border:0!important;border-radius:0!important;background:none!important;color:var(--acc)!important;font-size:17px;font-weight:500;line-height:1.2;box-shadow:none;cursor:pointer;text-align:left}
:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>.fx-ic{grid-row:2;grid-column:1;order:0}
.fx-win.fx-seite>:is(.fx-bar,#ms-bar)>.fx-ic:is(:empty,.fx-lvh)+b,.sg-kopf>.fx-ic:empty+b{grid-column:1/3}
:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>b{grid-row:2;grid-column:2;order:0;font-size:26px;font-weight:700;line-height:1.15;letter-spacing:-.02em;white-space:normal;overflow:visible;overflow-wrap:break-word;hyphens:auto}
.fx-win.fx-seite>#ms-bar>.ms-bst{grid-row:2;grid-column:3;order:0;max-width:34vw;margin:0}
:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>.sg-i{grid-row:2;grid-column:4}
.fx-win.fx-seite.fx-fr{padding:0}.fx-win.fx-seite.fx-fr>.fx-bar{margin:0}
@media(max-width:1200px),(max-height:600px){body:is(.fx-sp,.sg-auf)>header>:not(nav.nav){display:none!important}body:is(.fx-sp,.sg-auf)>header{padding-top:max(4px,env(safe-area-inset-top,0px))!important;padding-bottom:4px!important}}
@media(max-height:500px){.fx-win.fx-seite>#ms-bar{position:static}:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf){grid-template-columns:auto auto minmax(0,1fr) auto auto}
  :is(.fx-win.fx-seite .fx-x,.sg-kopf .sg-z){grid-column:1}:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>.fx-ic{grid-row:1;grid-column:2}
  :is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>b{grid-row:1;grid-column:3!important;font-size:20px}.fx-win.fx-seite>#ms-bar>.ms-bst{grid-row:1;grid-column:4}:is(.fx-win.fx-seite>.fx-bar,.fx-win.fx-seite>#ms-bar,.sg-kopf)>.sg-i{grid-row:1;grid-column:5}}
@keyframes fx-fade{from{opacity:0}}@keyframes fx-fade-out{to{opacity:0}}
@keyframes fx-up{from{transform:translateY(100%)}}@keyframes fx-down-out{to{transform:translateY(100%)}}
@keyframes fx-pop{from{opacity:0;transform:scale(.96)}}@keyframes fx-pop-out{to{opacity:0;transform:translateY(24px) scale(.97)}}
@keyframes fx-left{from{transform:translateX(100%)}}@keyframes fx-right-out{to{transform:translateX(100%)}}
@media(prefers-reduced-motion:reduce){#fx-dim,.fx-win,.fx-win.fx-out,#fx-dim.fx-out{animation:none!important;transition:none!important}}
/* the title row: grip (from below), title, ✕ - sticky on top; dragging here closes */
.fx-win>.fx-bar,.fx-win>#ms-bar{position:sticky;top:0;z-index:3;display:flex;align-items:center;gap:10px;margin:0 -14px 12px;padding:8px 8px 8px 16px;
  min-height:56px;box-sizing:border-box;background:inherit;border-bottom:1px solid var(--line);touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}
.fx-win.fx-bottom>.fx-bar,.fx-win.fx-bottom>#ms-bar{padding-top:20px}
.fx-win.fx-side>.fx-bar,.fx-win.fx-side>#ms-bar{padding-top:max(8px,env(safe-area-inset-top,0px))}
.fx-win .fx-grab{display:none}.fx-win.fx-bottom .fx-grab{display:block;position:absolute;top:7px;left:50%;width:42px;height:5px;margin-left:-21px;border-radius:3px;background:var(--mut);opacity:.55}
.fx-win>.fx-bar>.fx-ic,.fx-win>#ms-bar>.fx-ic{order:1;flex:none;display:flex;align-items:center;justify-content:center;min-width:24px;font-style:normal;font-size:21px;line-height:1}
.fx-win .fx-ic svg{width:22px;height:22px}.fx-win .fx-ic:empty,.fx-ic:empty{display:none}.fx-lvh{display:none!important}
.fx-win>.fx-bar>b,.fx-win>#ms-bar>b{order:2;flex:1;min-width:0;font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fx-win .fx-x{order:3;flex:none;width:44px;height:44px;min-width:44px;min-height:44px!important;padding:0!important;margin:0 0 0 auto;border-radius:50%;
  border:0;background:rgba(127,140,160,.18);color:var(--txt);font-size:18px;line-height:44px;box-shadow:none;cursor:pointer}
.fx-win .fx-x:hover{background:rgba(127,140,160,.3)}
/* a page in the window (Mehr): the frame fills it, the page inside scrolls */
.fx-win.fx-fr{display:flex!important;flex-direction:column;overflow:hidden;padding:0}.fx-win.fx-fr>.fx-bar{margin:0;flex:none}
.fx-win.fx-fr>iframe{flex:1;width:100%;min-height:0;border:0;display:block;background:var(--bg,#0a0e14);opacity:0;transition:opacity .12s}
.fx-win.fx-fr.fx-ok>iframe{opacity:1}
.fx-park{position:fixed!important;left:-200vw!important;top:0!important;width:320px!important;height:200px!important;visibility:hidden!important;pointer-events:none!important}
/* the choice in Einstellungen → Darstellung → Unterseiten */
#fx-card h3{margin:0 0 .3rem}.fx-pick{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:.5rem 0}
.fx-pick button{display:flex;align-items:center;gap:10px;min-height:52px;padding:6px 12px;border-radius:12px;border:1px solid var(--line);background:var(--field);
  color:var(--txt);font:inherit;font-size:15px;font-weight:600;text-align:left;box-shadow:none;cursor:pointer}
.fx-pick button svg{width:22px;height:30px;flex:none}.fx-pick button[aria-checked="true"]{background:var(--acc);border-color:var(--acc);color:#fff}
</style>"""

UF_JS = r"""<script>
(function () {
  if (window.MWFX) return;
  let T = null; try { if (window !== window.top && window.top.MWFX && window.top.location.origin === location.origin) T = window.top; } catch (e) {}
  const PLAYER = /^\/(radio|vorlesen)$/;                      // pages whose player lives in the main page: 📻 radio, 📖 read aloud (639zzzzv)
  // inside a frame of the main page: «📻» / a link to /radio opens the radio window of the main page (its player keeps playing there)
  if (T) document.addEventListener("click", e => {
    const a = !e.defaultPrevented && !e.button && e.target.closest && e.target.closest("a[href]"); if (!a || (a.target && a.target !== "_self")) return;
    let u; try { u = new URL(a.href, location.href); } catch (_) { return; }
    if (u.origin === location.origin && PLAYER.test(u.pathname) && location.pathname !== u.pathname) { e.preventDefault(); T.MWFX.radio(a, u.pathname + u.search); }
  });
  // a sub-page in a window opens nothing of its own; its own sub-menus (MWFX.level) become a level of the window around it
  if (T && /[?&]fenster=1/.test(location.search)) { const fe = window.frameElement;
    window.MWFX = {frame: true, on: () => false, head: () => {}, panel: () => null,
                   level: (el, o) => { try { return T.MWFX.level(el, o, fe); } catch (e) { return null; } }}; return; }
  const TX = /*FXTX*/{};
  const B = document.body, D = document.documentElement;
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || D.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  const lsg = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } };
  const lss = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  // 09.12.2026 (owner: «alle Untermenüs wie Radio»): ONE shell for every sub-menu - the title row with symbol + title top left and the
  // round ✕ top right; the style follows «Unterseiten» (Ganze Seite = the whole screen, over the tabs, like the radio).
  const PICT = /^\s*((?:\p{Extended_Pictographic}|\p{Regional_Indicator})(?:\uFE0F|\u20E3|\u200D\p{Extended_Pictographic}\uFE0F?)*)\s*/u;
  const splitIc = s => { s = String(s || "").replace(/\s*›\s*$/, "").trim(); const m = PICT.exec(s); return m ? [m[1], s.slice(m[0].length).trim()] : ["", s]; };
  function head(bar, ic, title) {                             // the symbol (text or a copy of an <svg>) and the title of a title row
    if (!bar) return; let i = bar.querySelector(":scope > .fx-ic");
    if (!i) { i = E("i", "fx-ic"); i.setAttribute("aria-hidden", "true"); const b = bar.querySelector(":scope > b"); if (b) b.before(i); else bar.prepend(i); }
    if (ic != null) { i.textContent = ""; if (typeof ic === "string") i.textContent = ic; else if (ic.cloneNode) i.appendChild(ic.cloneNode(true)); }
    if (title != null) { const b = bar.querySelector(":scope > b"); if (b && b.textContent !== title) b.textContent = title; }
  }
  const MODES = ["full", "bottom", "mid", "side"], NAMES = {full: "Full page", bottom: "From below", mid: "Middle", side: "From the side"};
  const mode = () => { const v = lsg("mw-sheet", "full"); return MODES.includes(v) ? v : "full"; };   // 4.66.0 (owner 09.12.2026): «Ganze Seite» by default; an own choice stays
  // where: the tabs Schutz, Verlauf, Einstellungen, Mehr (Live and the simulator page stay as they are)
  const navHrefs = () => [...document.querySelectorAll("header nav.nav a[href], header nav.subnav a[href]")].map(a => new URL(a.href, location.href).pathname);
  const topTab = () => { const a = document.querySelector("header nav.nav a.on"); return a ? new URL(a.href, location.href).pathname : ""; };
  const here = () => ["/protect", "/recordings", "/settings", "/more", "/sim", "/lastnight"].includes(topTab());
  const on = () => here();                                     // 09.12.2026: also «Ganze Seite» opens the shell (the whole screen)
  const still = () => { try { return matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; } };
  let dim = null, cur = null;                                  // cur = {win, o, ret, done, timer}
  // the style: the chosen one; «Full page» (only the radio while it plays, a page while the radio plays) = the whole screen
  function variant(w) { w.classList.remove("fx-bottom", "fx-mid", "fx-side", "fx-full", "fx-seite"); w.classList.add("fx-" + (w.dataset.fxForce || (w.dataset.fxSeite ? "seite" : mode()))); }
  // 31.12.2026 (moveeye-9, part A «Menüs als Seiten»): on these tabs a sub-menu is a page at the same place, never a window. The choice «Unterseiten» stays
  // for the windows elsewhere (Live, Sim)
  const SEITEN = ["/protect", "/recordings", "/lastnight", "/settings", "/more"], alsSeite = () => SEITEN.includes(topTab());
  const HEAD = document.querySelector("header");
  function masse() {                                           // the place of the page: below the header, its text at the edge of the page's content
    if (!cur || !cur.seite) return; const w = cur.win, h = HEAD && HEAD.parentNode === B && getComputedStyle(HEAD).display !== "none" ? HEAD.offsetHeight : 0, v = h + "px";
    if (w.style.getPropertyValue("--fx-kopf") !== v) w.style.setProperty("--fx-kopf", v);
    if (w.classList.contains("fx-fr")) return;                 // (a page in a frame: prep() knows its edge)
    const a = [...document.querySelectorAll("#ms-list,main>:is(.ap-lt,section,div,details)")].find(x => x !== w && !x.contains(w) && x.getClientRects().length && x.offsetWidth > 200), r = a && a.getBoundingClientRect();
    if (r) w.style.setProperty("--fx-pad", Math.max(12, Math.round(r.left)) + "px"); }
  if (HEAD && window.ResizeObserver) new ResizeObserver(masse).observe(HEAD, {box: "border-box"});   // (its padding changes too)
  addEventListener("resize", masse);
  const radioOn = () => { try { const P = window.mwRadioP, R = window.mwReadP; return !!((P && P.S && P.S.on) || (R && R.S && R.S.on)); } catch (e) { return false; } };   // radio or read aloud (639zzzzv)
  const FOC = 'a[href],button:not([disabled]),input:not([disabled]):not([type=hidden]),select:not([disabled]),textarea:not([disabled]),iframe,[tabindex]:not([tabindex="-1"]),summary';
  // ---- dialogs opened from a window lie above it (Web-Passwort #pwd-ov, «Neuer Benutzer», menus, pickers, toasts …): every overlay
  // of the page that appears while a window is open (a child of <body> or an overlay anywhere, fixed / absolute, visible, not there
  // when the window opened) gets 1000 + its z-index (inline, !important) - back when the window closes. One rule for all parts.
  const OVSEL = '[id$="-ov"],[class*="-ov"],[id$="-pop"],.pop,[role=dialog],[role=alertdialog],[role=menu],[role=listbox],[aria-modal=true],.mwt-ov,.g2m,.modal,dialog,#toast,.toast,'
    + '#viewer,#big,.tz-lb,.tz-drop,.pl-lb,.prt-wiz,#rs-ed,#langmenu,.sndpop,#lv-menu,#kw-menu,#v3-menu,.mwg-shot,#pv,.pvw.fs';   // (fixed layers of other parts)
  const DLG = '[id$="-ov"],[class*="-ov"],[role=dialog],[role=alertdialog],[aria-modal=true],.mwt-ov,.g2m,.modal,dialog,#gw';
  let base = new Set(), up = [], mo = null, raf = 0;
  const seen = el => { if (!el.getClientRects().length) return false; const cs = getComputedStyle(el);
    return (cs.position === "fixed" || cs.position === "absolute") && cs.display !== "none" && cs.visibility !== "hidden"; };
  const cands = () => new Set([...B.children, ...document.querySelectorAll(OVSEL)]);
  const mine = el => el === dim || el.closest(".fx-win,.fx-park,#fx-dim") || /^(SCRIPT|STYLE|LINK|TEMPLATE)$/.test(el.tagName);
  function lift() {
    raf = 0; if (!cur) return;
    cands().forEach(el => { if (el.dataset.fxUp != null || base.has(el) || mine(el) || !seen(el)) return;
      const z = parseInt(getComputedStyle(el).zIndex, 10) || 0; el.dataset.fxUp = el.style.getPropertyValue("z-index") || "-";
      el.style.setProperty("z-index", String(1000 + Math.max(0, z)), "important"); up.push(el); });
  }
  function watch() {
    base = new Set([...cands()].filter(el => !mine(el) && seen(el))); up = [];
    mo = new MutationObserver(() => lift());                   // (at once: a dialog is on top before anyone can tap it)
    mo.observe(B, {childList: true, subtree: true, attributes: true, attributeFilter: ["style", "class", "hidden", "open"]});
  }
  function unwatch() {
    if (mo) mo.disconnect(); mo = null; if (raf) cancelAnimationFrame(raf); raf = 0;
    up.forEach(el => { const v = el.dataset.fxUp; delete el.dataset.fxUp; if (v === "-") el.style.removeProperty("z-index"); else el.style.setProperty("z-index", v); });
    up = []; base = new Set();
  }
  const dialog = () => !!document.querySelector(".mwt-ov,.g2m,#gw:not([hidden])") || up.some(el => el.isConnected && el.matches(DLG) && seen(el));
  const overlay = t => !!(t && t.closest && t.closest("[data-fx-up]," + OVSEL + ",#g2-bub,#g2-pop,#g2-ov") && !t.closest(".fx-win"));
  function keys(e) {
    if (!cur) return;
    if (dialog() || overlay(e.target)) return;                // Esc / Tab belong to the dialog on top
    if (e.key === "Escape") { e.preventDefault(); back1(); return; }
    if (e.key !== "Tab" || cur.seite) return;                 // (a page holds no focus: the tabs above it are part of it)
    const f = [...cur.win.querySelectorAll(FOC)].filter(x => x.getClientRects().length && !x.closest("[hidden],#ms-hide"));
    if (!f.length) { e.preventDefault(); cur.win.focus(); return; }
    const a = document.activeElement, first = f[0], last = f[f.length - 1];
    if (!cur.win.contains(a)) { e.preventDefault(); first.focus(); }
    else if (e.shiftKey && (a === first || a === cur.win)) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && a === last) { e.preventDefault(); first.focus(); }
  }
  function focusIn(e) { if (cur && !cur.seite && !cur.win.contains(e.target) && !overlay(e.target) && !dialog()) { try { (cur.x || cur.win).focus({preventScroll: true}); } catch (_) {} } }
  // drag the grip / the title row: down (from below, middle) or right (from the side) - far or fast enough = close
  function drag(w, bar) {
    if (bar.dataset.fxDrag) return; bar.dataset.fxDrag = "1"; let s = null;
    bar.addEventListener("pointerdown", e => {
      if (!cur || cur.win !== w || cur.seite || e.button || e.target.closest("button,a,input,select,textarea")) return;
      s = {x: e.clientX, y: e.clientY, t: Date.now(), d: 0, id: e.pointerId}; try { bar.setPointerCapture(e.pointerId); } catch (_) {}
      // a text selection that reaches the title row (e.g. after dragging in the content) would turn this into a native drag of the
      // text (dragstart -> pointercancel): the window would only spring back. Clear it; the title row is never dragged as text.
      try { const sel = window.getSelection(); if (sel && !sel.isCollapsed) sel.removeAllRanges(); } catch (_) {}
    });
    bar.addEventListener("dragstart", e => { if (!e.target.closest || !e.target.closest("a,input,textarea")) e.preventDefault(); });
    bar.addEventListener("pointermove", e => {
      if (!s || e.pointerId !== s.id) return; const side = w.classList.contains("fx-side");
      const d = Math.max(0, side ? e.clientX - s.x : e.clientY - s.y); if (!s.d && d < 4) return;
      s.d = d; w.classList.add("fx-drag"); w.classList.remove("fx-back"); w.style.transform = side ? "translateX(" + d + "px)" : "translateY(" + d + "px)";
    });
    const end = e => { if (!s || (e && e.pointerId !== s.id)) return; const d = s.d, v = d / Math.max(1, Date.now() - s.t); s = null; w.classList.remove("fx-drag");
      if (d > 90 || (d > 30 && v > 0.6)) { if (cur && cur.win === w) back1(); return; }
      w.classList.add("fx-back"); w.style.transform = ""; setTimeout(() => w.classList.remove("fx-back"), 250); };
    bar.addEventListener("pointerup", end); bar.addEventListener("pointercancel", end); bar.addEventListener("lostpointercapture", () => end());
  }
  // o = {bar, x (close button), close(), ret (focus after)}
  function show(w, o) {
    if (cur && cur.win === w) { clearTimeout(cur.timer); if (cur.done) { cur.done = null; w.classList.remove("fx-out"); if (dim) dim.classList.remove("fx-out"); } cur.o = o; return; }
    if (cur) finish(true);
    if (!dim) { dim = E("div"); dim.id = "fx-dim"; dim.addEventListener("click", () => { if (cur) back1(); }); }
    const S = !o.solo && !w.dataset.fxForce && alsSeite(); if (S) w.dataset.fxSeite = "1"; else delete w.dataset.fxSeite;
    dim.classList.remove("fx-out"); if (!o.solo && !S) B.appendChild(dim); else dim.remove();   // (a whole page over it: no dim)
    w.classList.remove("fx-out", "fx-drag", "fx-back", "fx-park"); w.style.transform = ""; w.classList.add("fx-win"); variant(w);
    if (S) { w.setAttribute("role", "region"); w.removeAttribute("aria-modal"); } else { w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true"); } w.tabIndex = -1;
    const bar = o.bar; if (bar) { if (!bar.querySelector(".fx-grab")) bar.prepend(E("i", "fx-grab")); drag(w, bar);
      const t = bar.querySelector("b"); if (t) { if (!t.id) t.id = "fx-t-" + (w.id || "w"); w.setAttribute("aria-labelledby", t.id); } }
    const x = o.x; if (x) { if (x.dataset.fxTxt == null) x.dataset.fxTxt = x.textContent; x.textContent = S ? "‹ " + tr("Back") : "✕"; x.classList.add("fx-x"); x.title = tr(S ? "Back" : "Close"); x.setAttribute("aria-label", x.title);
      if (!x.dataset.fxLv) { x.dataset.fxLv = "1";                // ✕ with a level open: one step back (where you came from)
        x.addEventListener("click", e => { if (cur && cur.x === x && cur.lv.length) { e.preventDefault(); e.stopImmediatePropagation(); back1(); } }, true); } }
    cur = {win: w, o, x, ret: o.ret || document.activeElement, done: null, timer: 0, lv: [], base: null, seite: S};
    if (S) { try { if (window.MWKS) MWKS.show(); } catch (e) {} cur.y = [scrollY]; B.classList.add("fx-sp"); masse(); w.scrollTop = 0; }
    D.classList.add("fx-lock"); B.classList.add("fx-open");
    document.addEventListener("keydown", keys, true); document.addEventListener("focusin", focusIn); watch();
    setTimeout(() => { try { (x || w).focus({preventScroll: true}); } catch (_) {} }, 30);
  }
  function finish(quick) {
    if (!cur) return; const c = cur; cur = null; clearTimeout(c.timer);
    c.lv.forEach(L => lvHide(L.o.hide, false)); c.lv = [];
    document.removeEventListener("keydown", keys, true); document.removeEventListener("focusin", focusIn); unwatch();
    const w = c.win; w.classList.remove("fx-win", "fx-out", "fx-bottom", "fx-mid", "fx-side", "fx-full", "fx-seite", "fx-drag", "fx-back"); w.style.transform = "";
    delete w.dataset.fxSeite; if (c.seite) { B.classList.remove("fx-sp"); w.style.removeProperty("--fx-kopf"); w.style.removeProperty("--fx-pad"); }
    w.removeAttribute("role"); w.removeAttribute("aria-modal"); w.removeAttribute("aria-labelledby");
    if (c.x) { c.x.textContent = c.x.dataset.fxTxt || c.x.textContent; delete c.x.dataset.fxTxt; c.x.classList.remove("fx-x"); c.x.removeAttribute("aria-label"); c.x.removeAttribute("title"); }
    if (dim) { dim.classList.remove("fx-out"); dim.remove(); }
    D.classList.remove("fx-lock"); B.classList.remove("fx-open");
    if (c.y && Math.abs(scrollY - c.y[0]) > 1) scrollTo({top: c.y[0], behavior: "instant"});   // (the header was lower meanwhile: the list stands where it stood)
    if (c.done) { const d = c.done; c.done = null; d(); }
    if (c.o.end) { try { c.o.end(); } catch (e) {} }
    if (!quick && c.ret && c.ret.isConnected) { try { c.ret.focus({preventScroll: true}); } catch (_) {} }
  }
  // close with the animation; done() runs at the end (the part goes back to its place)
  function hide(w, done) {
    if (!cur || cur.win !== w) { if (done) done(); return; }
    cur.done = done || null;
    if (still() || !w.getClientRects().length) { finish(); return; }
    w.classList.add("fx-out"); if (dim) dim.classList.add("fx-out"); cur.timer = setTimeout(() => finish(), 210);
  }
  // ---- 1b. levels and own windows: MWFX.level(el, {ic, title, back, hide}) - THE way for a sub-menu inside a page -----------
  // * the part sits in an open window (also a page in the frame of a window): a level - the title row shows its symbol + title,
  //   ✕ / Esc / dragging go one step back (o.back(): the page shows its list again and calls close()); o.hide: the page's own
  //   «‹ Zurück» (hidden while the level is open)
  // * otherwise the part itself becomes a window (like #ms-page) with its own title row; close() when the page leaves it
  // MWFX.panel({ic, title}) -> {body, close}: a new window for content built on demand (About, Feedback …); null = none (old dialog)
  const lvHide = (L, on_) => (L || []).forEach(el => { if (el && el.classList) el.classList.toggle("fx-lvh", on_); });
  function lvPaint(c) { const t = c.lv.length ? c.lv[c.lv.length - 1] : c.base; if (t && c.o.bar) head(c.o.bar, t.ic, t.title); }
  function push(c, o) {
    if (!c.lv.length) { const bar = c.o.bar, i = bar && bar.querySelector(":scope > .fx-ic"), b = bar && bar.querySelector(":scope > b");
      c.base = {ic: i ? (i.firstElementChild && !i.textContent.trim() ? i.firstElementChild.cloneNode(true) : i.textContent) : "", title: b ? b.textContent : ""}; }
    const L = {o, ic: o.ic || "", title: o.title || ""}; c.lv.push(L); lvHide(o.hide, true); lvPaint(c);
    return {close: () => { const k = c.lv.indexOf(L); if (k < 0) return; c.lv.splice(k, 1); lvHide(o.hide, false); if (cur === c) lvPaint(c); },
            retitle: (ic, t) => { if (ic != null) L.ic = ic; if (t != null) L.title = t; if (cur === c) lvPaint(c); }, level: L};
  }
  function back1() {                                          // ✕ / Esc / dim / drag: the top level back, else the window closes
    if (!cur) return; const c = cur;
    if (!c.lv.length) { c.o.close(); return; }
    const L = c.lv[c.lv.length - 1]; try { L.o.back(); } catch (e) {}
    const k = c.lv.indexOf(L); if (k >= 0) { c.lv.splice(k, 1); lvHide(L.o.hide, false); if (cur === c) lvPaint(c); }
  }
  function wrap(el, o) {
    const bar = E("div", "fx-bar"), x = E("button", "sec"); x.type = "button"; bar.append(E("b"), x); el.prepend(bar); head(bar, o.ic || "", o.title || "");
    lvHide(o.hide, true); let open = true;
    const done = () => { bar.remove(); lvHide(o.hide, false); if (o.drop) el.remove(); };
    const back = () => { if (open) { try { o.back(); } catch (e) {} } };
    x.onclick = back;
    show(el, {bar, x, ret: o.ret, close: back, end: () => { if (open) { open = false; done(); back(); } else done(); }});
    return {close: () => { if (!open) return; open = false; hide(el, done); }, retitle: (ic, t) => head(bar, ic, t), body: el};
  }
  function level(el, o, fe) {
    if (!el || !o) return null; if (typeof o.back !== "function") o.back = () => {};
    const h = fe || el; if (cur && cur.win !== el && cur.win.contains(h)) return push(cur, o);
    return fe ? null : wrap(el, o);
  }
  function panel(o) {
    if (cur) return null; o = o || {};
    const w = E("div", "fx-panel"), body = E("div", "fx-body"); w.appendChild(body); B.appendChild(w);
    let h = null; h = wrap(w, {ic: o.ic, title: o.title, ret: o.ret, drop: true, back: () => { if (h) h.close(); if (o.back) o.back(); }});
    return {body, close: () => h.close(), retitle: h.retitle};
  }
  // ---- 2. a page of «Mehr» in the window: a frame -------------------------------------------------------------------------
  const FRAME_CSS = ".fx-lvh{display:none!important}header:not([data-fx-keep]),#mwbar,.mwb-grip,#g2-ov,#g2-spot,#g2-bub,#ra-frame,.fx-hide,a[class*='-back'][href='/more']{display:none!important}body{padding-top:0!important}main{margin-top:0!important;padding-top:10px!important}";
  const SKIP = /^\/(tv|k|g|p|x|na|l|game|spiele|api|static)\//;
  let fr = null, parked = null;                               // fr = {win, f, path, url, title}
  const clean = s => String(s || "").replace(/[^\p{L}\p{N}]+/gu, " ").trim().toLowerCase();
  function eligible(a) {
    if (!a || !a.href || (a.target && a.target !== "_self") || a.hasAttribute("download") || a.closest(".fx-win")) return null;
    let u; try { u = new URL(a.href, location.href); } catch (e) { return null; }
    if (u.origin !== location.origin || u.pathname === location.pathname || navHrefs().includes(u.pathname) || SKIP.test(u.pathname + "/")) return null;
    return u;
  }
  function frameHref(u, kind) { const v = new URL(u.href); if (kind !== "page") v.searchParams.set("fenster", "1"); v.hash = ""; return v.pathname + v.search; }
  function prep(w, f, n) {                                    // inside the frame: no header / tabs / «‹ Mehr», the same title once
    let d; try { d = f.contentDocument; } catch (e) { return false; }
    const path = n.paths[n.paths.length - 1];
    if (!d || !d.documentElement || (f.contentWindow.location.href || "").startsWith("about:")) return false;
    if (d.documentElement.classList.contains("mw-fenster")) return true;
    d.documentElement.classList.add("mw-fenster");
    const s = d.createElement("style"); s.textContent = FRAME_CSS; (d.head || d.documentElement).appendChild(s);
    const tidy = () => {
      if (cur && cur.win === w && cur.seite) { const m = d.querySelector("main"), r = m && m.getBoundingClientRect();     // the title begins where the text of the page begins
        if (r && r.width) w.style.setProperty("--fx-pad", Math.max(12, Math.min(innerWidth / 3, Math.round(r.left + parseFloat(d.defaultView.getComputedStyle(m).paddingLeft || 0)))) + "px"); }
      const nav = new Set(navHrefs().concat(n.paths));
      d.querySelectorAll("main a[href]").forEach(a => { try { if (/^\s*‹/.test(a.textContent) && nav.has(new URL(a.href, d.baseURI).pathname)) a.classList.add("fx-hide"); } catch (e) {} });
      // the title row: symbol + title (a level opened by a link without a symbol takes the one of the page's heading)
      const c = cur && cur.win === w ? cur : null, L = c && c.lv.length ? c.lv[c.lv.length - 1] : null, top = L && L.o.page ? L : null;
      const h = d.querySelector("main h1, main h2"), hs = h ? splitIc(h.textContent) : ["", ""];
      if (top) { if (L.o.auto && hs[0]) { top.o.auto = false; top.ic = top.o.ic = hs[0]; lvPaint(c); } }
      else if (!L && !n.ic) { n.ic = hs[0] || "📄"; head(n.bar, n.ic, null); }
      const want = top ? top.title : n.title;
      if (h && clean(h.textContent) && (clean(h.textContent) === clean(want) || clean(hs[1]) === clean(want))) h.classList.add("fx-hide");
      // 5.25.0: the sub-pages of the parts (…zva, h2.u-h) have their title once, in the title row; opened without a row the window only knows the path: take the page's own title
      if (h && h.matches("main.ui>.u-h, #pl-ov .u-h") && hs[1]) {
        if (!top && !L && (n.auto || n.title === path.slice(1))) { n.auto = true; n.title = hs[1]; if (c && c.base) c.base.title = hs[1]; head(n.bar, null, hs[1]); }
        h.classList.add("fx-hide"); }
      w.classList.add("fx-ok");
    };
    if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", tidy); else tidy();
    setTimeout(() => { try { if (f.contentDocument === d) tidy(); } catch (e) {} w.classList.add("fx-ok"); }, 1500);      // again: the page's title is translated by then
    d.addEventListener("keydown", e => { if (e.key === "Escape" && cur && cur.win === w) { e.preventDefault(); back1(); } });
    d.addEventListener("click", e => {                         // a link that leaves the page: in the main page (the opener itself = close)
      if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const a = e.target.closest && e.target.closest("a[href]"); if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download")) return;
      let u; try { u = new URL(a.href, d.baseURI); } catch (_) { return; }
      if (u.origin === location.origin && u.pathname === path) return;
      if (/^(javascript|mailto|tel|sms):/i.test(u.protocol)) return;
      e.preventDefault();
      if (u.origin === location.origin && PLAYER.test(u.pathname)) { radio(null, u.pathname + u.search); return; }
      // 09.12.2026: a further page of the sub-menu (not a tab): a level in the same window - ✕ goes back to the page before
      if (u.origin === location.origin && cur && cur.win === w && fr === n && !navHrefs().includes(u.pathname) && !SKIP.test(u.pathname + "/")) { deeper(n, u, a); return; }
      leave(u);
    });
    return true;
  }
  function leave(u) {
    if (u.origin === location.origin && u.pathname === location.pathname && !u.search) { closeFrame(); return; }
    if (fr) { const w = fr.win; finish(true); w.remove(); fr = null; }
    if (radioOn() && u.origin === location.origin) { openFrame(u, "", null, true, "page"); return; }   // no reload while the radio plays here
    location.href = u.href;
  }
  function linkTitle(a) {                                      // [symbol, title] of a row / link (its <i>, .ri, <svg> or a leading emoji)
    const b = a.querySelector("b"), u = !b && a.querySelector(".u-t"), un = u && u.firstChild;      // .u-t = the parts of the sub-pages (…zva): «title<small>…»
    const raw = (b ? (b.firstChild && b.firstChild.nodeType === 3 && b.querySelector("small") ? b.firstChild.data : b.textContent) : un ? un.textContent : a.textContent).trim().split("\n")[0].trim();
    let [ic, t] = splitIc(raw);
    if (!ic) ic = splitIc(a.textContent)[0];
    if (!ic) { const ie = a.querySelector(":scope > .u-ic, :scope > .u-e, :scope > .u-p, :scope > i, :scope > .ri, :scope > svg, :scope > .ic, :scope > span > i, .ri, i, svg");
      if (ie) { const sv = ie.matches("svg") ? ie : ie.querySelector("svg"); ic = sv || splitIc(ie.textContent)[0] || ie.textContent.trim().slice(0, 4); } }
    return [ic, (t || raw).slice(0, 60)];
  }
  function deeper(n, u, a) {
    const f = n.f; let prev = ""; try { prev = f.contentWindow.location.pathname + f.contentWindow.location.search + f.contentWindow.location.hash; } catch (e) { prev = n.url; }
    const [ic, t] = linkTitle(a); n.paths.push(u.pathname); let gone = false;
    const go = h => { try { f.contentWindow.location.replace(h); } catch (e) { f.src = h; } };
    const hd = push(cur, {ic: ic || "📄", auto: !ic, title: t, page: true, back: () => { if (gone) return; gone = true; hd.close(); n.paths.pop(); go(prev); }});
    const v = new URL(u.href); v.searchParams.set("fenster", "1"); go(v.pathname + v.search + v.hash);
  }
  function playing(f) {                                       // (the radio itself plays in the main page: mwRadioHost, 639zzzzd)
    try { return [...f.contentDocument.querySelectorAll("audio,video")].some(m => !m.paused); } catch (e) { return false; }
  }
  // kind: "sub" (a page of «Mehr»), "radio" (📻 / a link to /radio, on every page), "page" (any other page while the radio plays:
  // the whole screen with its own header - the main page does not reload, so the radio plays on)
  function openFrame(u, title, ret, push_, kind, ic) {
    kind = kind || "sub"; const key = kind === "page" || kind === "radio" ? u.pathname + u.search : u.pathname;
    if (fr && fr.key === key) return;
    if (fr) { const o = fr; fr = null; finish(true); park(o); }
    let n = null;
    if (parked && parked.key === key) { n = parked; parked = null; n.win.classList.remove("fx-park"); n.win.id = "fx-frame"; }
    else {
      const w = E("div", "fx-fr"); w.id = "fx-frame"; const bar = E("div", "fx-bar"), t = E("b"), x = E("button", "sec");
      x.type = "button"; bar.append(t, x); const f = E("iframe"); f.title = title; f.setAttribute("allow", "autoplay; fullscreen; geolocation; clipboard-write");
      f.src = frameHref(u, kind); if (kind === "page") { w.classList.add("fx-page"); w.append(f); } else w.append(bar, f); B.appendChild(w);
      n = {win: w, f, bar, t, x, path: kind === "page" ? key : u.pathname, key, url: u.href, title, first: true, kind, ic: ic || ""}; n.paths = [n.path];
      f.addEventListener("load", () => {
        let p = null; try { p = f.contentWindow.location; } catch (e) {}
        if (n.kind === "page") { w.classList.add("fx-ok"); if (p && fr === n) { try { history.replaceState(history.state, "", "#p=" + encodeURIComponent(p.pathname + p.search)); } catch (e) {} } return; }
        if (p && n.first) { n.first = false; prep(w, f, n); return; }
        if (!p || !n.paths.includes(p.pathname) || !/[?&]fenster=1/.test(p.search)) { if (fr === n) leave(new URL(p ? p.href : location.href)); return; }
        prep(w, f, n);
      });
      if (kind !== "page") { const poll = setInterval(() => { if (!w.isConnected || prep(w, f, n)) clearInterval(poll); }, 25);
        setTimeout(() => clearInterval(poll), 15000); }
    }
    if (ic) n.ic = ic; head(n.bar, n.ic || "", title); n.title = title; n.x.onclick = () => closeFrame(); fr = n;
    if (kind === "page") n.win.dataset.fxForce = "full"; else delete n.win.dataset.fxForce;   // (the style: «Unterseiten»)
    show(n.win, kind === "page" ? {close: () => closeFrame(), ret, solo: true} : {bar: n.bar, x: n.x, ret, close: () => closeFrame()});
    if (push_) { const h = u.pathname + u.search; try { history.pushState({fx: h, k: kind}, "", (kind === "page" ? "#p=" : "#f=") + encodeURIComponent(h)); } catch (e) {} }
    n.h0 = history.length;
  }
  function park(n) {                                          // still playing: keep the page alive, out of sight
    if (playing(n.f)) { if (parked && parked !== n) parked.win.remove(); n.win.classList.add("fx-park"); n.win.id = "fx-parked"; parked = n; }
    else n.win.remove();
  }
  function closeFrame(fromHistory) {
    if (!fr) return;
    // (a page in the frame may still have added steps to the history, e.g. location.hash: back over them too)
    if (!fromHistory && history.state && history.state.fx) { const k = Math.max(1, history.length - (fr.h0 || history.length) + 1); if (k > 1) history.go(-k); else history.back(); return; }
    const n = fr; fr = null;
    hide(n.win, () => park(n));
    if (/^#[fp]=/.test(location.hash)) { try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {} }
  }
  function rowTitle(a) { const [ic, t] = linkTitle(a); return {text: a.dataset.fxTitle ? tr(a.dataset.fxTitle) : t, ic}; }
  const ptitle = h => /^\/vorlesen/.test(h) ? ["📖", tr("Read aloud")] : ["📻", "Radio"];
  function radio(a, h) { h = h || "/radio"; const p = ptitle(h); openFrame(new URL(h, location.href), p[1], a || document.activeElement, true, "radio", p[0]); }
  // the rows that open a sub-menu (Mehr and its pages: Übersicht, Spielen, Werkzeuge, Rucksack …) and links one level deeper
  const ROWS = "main a.mi[href], main a.tli[href], main a.tz-row[href], main a.tz-card[href], main a:is(.u-go,.u-tile,.u-pic)[href]";
  const arrowRow = a => !!a.closest("main") && /\S\s*›\s*$/.test(a.textContent);   // «… ›» = opens a sub-menu (e.g. 🎲 Spielecke on Spielen)
  const deeperLink = (a, u) => !!a.closest("main") && u.pathname.startsWith(location.pathname.replace(/\/+$/, "") + "/");
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest && e.target.closest("a[href]"); if (!a || a.closest(".fx-win") || (a.target && a.target !== "_self") || a.hasAttribute("download")) return;
    let u; try { u = new URL(a.href, location.href); } catch (_) { return; }
    if (u.origin !== location.origin || /^(javascript|mailto|tel|sms):/i.test(u.protocol)) return;
    // 📻 in the header / any link to the radio: its window (also on Live - a window over it, the page itself stays)
    if (PLAYER.test(u.pathname) && location.pathname !== u.pathname) { e.preventDefault(); radio(a, u.pathname + u.search); return; }
    if (on() && eligible(a) && ((topTab() === "/more" && (a.matches(ROWS) || arrowRow(a))) || deeperLink(a, u))) { e.preventDefault(); const t = rowTitle(a); openFrame(u, t.text, a, true, "sub", t.ic); return; }
    // the radio plays in this page: no reload - the other page opens over it (whole screen, with its own header)
    if (radioOn() && (u.pathname !== location.pathname || u.search !== location.search) && !SKIP.test(u.pathname + "/")) { e.preventDefault(); openFrame(u, "", a, true, "page"); }
  });
  window.addEventListener("popstate", e => {
    const s = e.state && e.state.fx, k = (e.state && e.state.k) || "sub";
    if (s) { const u = new URL(s, location.href); const a = [...document.querySelectorAll(ROWS)].find(x => eligible(x) && eligible(x).pathname === u.pathname);
      const t = k === "radio" ? ptitle(u.pathname) : (a ? [rowTitle(a).ic, rowTitle(a).text] : ["", u.pathname.slice(1)]);
      if (k !== "sub" || on()) openFrame(u, t[1], a, false, k, t[0]); return; }
    if (fr) closeFrame(true);
  });
  function deep() {                                           // /more#f=/radio: the window over «Mehr»
    if (location.hash.startsWith("#p=")) { try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {} return; }   // (the radio stopped with the reload)
    const m = location.hash.match(/^#f=(.+)$/); if (!m) return;
    let u; try { u = new URL(decodeURIComponent(m[1]), location.href); } catch (e) { return; }
    const a = [...document.querySelectorAll(ROWS)].find(x => eligible(x) && eligible(x).pathname === u.pathname);
    if (!PLAYER.test(u.pathname) && (!a || !on())) return;
    try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
    if (PLAYER.test(u.pathname)) radio(a, u.pathname + u.search); else { const t = rowTitle(a); openFrame(u, t.text, a, true, "sub", t.ic);
      // 4.66.0: right after loading the row may still be in English (the page translates a moment later): the title follows once
      setTimeout(() => { try { const t2 = rowTitle(a), bar = cur && cur.win.querySelector(":scope > .fx-bar");
        if (bar && t2.text && t2.text !== t.text && !(cur.lv && cur.lv.length)) head(bar, null, t2.text); } catch (e) {} }, 900); }
  }
  // ---- 3. the choice: Einstellungen → Darstellung → «Unterseiten» (the card for the row of 639zzzg) -------------
  const ICON = {full: '<rect x="4.5" y="3.5" width="13" height="23" rx="1.5"/>', bottom: '<rect x="4.5" y="11" width="13" height="15.5" rx="2"/>',
                mid: '<rect x="5" y="8" width="12" height="14" rx="2"/>', side: '<rect x="9" y="3.5" width="8.5" height="23" rx="2"/>'};
  let card = null;
  function paintCard() {
    if (!card) return; const st = (el, v) => { if (el.textContent !== v) el.textContent = v; };
    st(card.querySelector("h3"), tr("Sub-pages")); st(card.querySelector("p"), tr("fx-note"));
    card.querySelectorAll(".fx-pick button").forEach(b => { const k = b.dataset.v, sel = k === mode() ? "true" : "false";
      if (b.getAttribute("aria-checked") !== sel) { b.setAttribute("aria-checked", sel); b.tabIndex = sel === "true" ? 0 : -1; } st(b.lastChild, tr(NAMES[k])); });
  }
  function set(v) {
    if (!MODES.includes(v)) return; lss("mw-sheet", v); paintCard();
    if (cur && !cur.win.dataset.fxForce) variant(cur.win);   // the open window shows the new style at once
  }
  function placeCard() {
    const S = document.getElementById("settings"); if (!S || topTab() !== "/settings") return;
    if (card) { if (!card.isConnected) S.appendChild(card); return; }   // (the settings page builds its groups anew: the card comes back)
    card = E("section", "card"); card.id = "fx-card"; const g = E("div", "fx-pick"); g.setAttribute("role", "radiogroup");
    MODES.forEach(k => { const b = E("button"); b.type = "button"; b.dataset.v = k; b.setAttribute("role", "radio");
      b.innerHTML = '<svg viewBox="0 0 22 30" aria-hidden="true"><rect x="2" y="1" width="18" height="28" rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/>'
        + '<g fill="currentColor">' + ICON[k] + '</g></svg><span></span>'; b.onclick = () => set(k); g.appendChild(b); });
    g.addEventListener("keydown", e => { const i = MODES.indexOf(mode()), d = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key]; if (!d) return;
      e.preventDefault(); const v = MODES[(i + d + MODES.length) % MODES.length]; set(v); g.querySelector('[data-v="' + v + '"]').focus(); });
    card.append(E("h3"), g, E("p", "mut")); S.appendChild(card); paintCard();
  }
  window.MWFX = {on, zurueck: () => tr("Back"), mode, set, label: () => tr(NAMES[mode()]), show, hide, finish, open: () => !!cur, frame: false, radio, head, level, panel, splitIc,
                 levels: () => (cur ? cur.lv.length : 0), back: () => back1(),
                 openFrame: (href, title) => { const u = new URL(href, location.href), a = [...document.querySelectorAll(ROWS)].find(x => eligible(x) && eligible(x).pathname === u.pathname), t = a ? rowTitle(a) : {};
                   openFrame(u, title || t.text || u.pathname.slice(1), document.activeElement, true, "sub", title ? "" : t.ic); }};
  placeCard(); setTimeout(deep, 0);
  setInterval(() => { placeCard(); paintCard(); }, 1500);      // late #settings, another language
  // 18.12.2026 (Seiten-Tempo): the settings tab is built («seite» of 639zzzzzzzzzzz, it fills #settings anew and takes the card out) -
  // put the card back at once, before the rows of 639zzzg paint (capture on window = before the listeners on document), so the row
  // «Unterseiten» is there when the page shows (before it came up to 1.5 s later)
  addEventListener("mwbau", e => { if (e.detail === "seite") { placeCard(); paintCard(); } }, true);
})();
</script>"""

UF_TX_JS = r"""{
"Close": [
"Close",
"Schliessen",
"Fermer",
"Chiudi",
"Serrar"
],
"Back": [
"Back",
"Zurück",
"Retour",
"Indietro",
"Enavos"
],
"Connection": [
"Connection",
"Verbindung",
"Connexion",
"Connessione",
"Connexiun"
],
"Sub-pages": [
"Sub-pages",
"Unterseiten",
"Sous-pages",
"Sottopagine",
"Sutpaginas"
],
"Full page": [
"Full page",
"Ganze Seite",
"Page entière",
"Pagina intera",
"Pagina entira"
],
"From below": [
"From below",
"Von unten",
"Par le bas",
"Dal basso",
"Da sut"
],
"Middle": [
"Middle",
"Mitte",
"Au milieu",
"Al centro",
"Amez"
],
"From the side": [
"From the side",
"Von der Seite",
"Par le côté",
"Dal lato",
"Da la vart"
],
"Read aloud": [
"Read aloud",
"Vorlesen",
"Lecture à voix haute",
"Lettura ad alta voce",
"Leger ad auta vusch"
],
"fx-note": [
"Settings, Protection, History and More open their menus as pages. This choice is for the other windows, e.g. the radio over Live and the tab Simulator: over the page or on the whole screen. Close: ✕, tap beside the window, Esc or back; or drag the title row down (from the side: to the right).",
"Einstellungen, Schutz, Verlauf und Mehr öffnen ihre Menüs als Seiten. Diese Wahl gilt für die übrigen Fenster, z. B. das Radio über Live und den Reiter Simulator: über der Seite oder auf dem ganzen Bildschirm. Schliessen: ✕, neben das Fenster tippen, Esc oder Zurück; oder die Titelzeile nach unten ziehen (von der Seite: nach rechts).",
"Réglages, Protection, Historique et Plus ouvrent leurs menus comme des pages. Ce choix vaut pour les autres fenêtres, p. ex. la radio par-dessus Direct et l’onglet Simulateur : par-dessus la page ou sur tout l’écran. Fermer : ✕, toucher à côté de la fenêtre, Échap ou retour ; ou tirer la ligne de titre vers le bas (par le côté : vers la droite).",
"Impostazioni, Protezione, Cronologia e Altro aprono i loro menu come pagine. Questa scelta vale per le altre finestre, p. es. la radio sopra Live e la scheda Simulatore: sopra la pagina o a tutto schermo. Chiudere: ✕, toccare accanto alla finestra, Esc o indietro; oppure trascinare la riga del titolo in basso (dal lato: a destra).",
"Parameters, Protecziun, Cronologia e Dapli avran lur menus sco paginas. Questa tscherna vala per las autras fanestras, p.ex. il radio sur Live ed il register Simulatur: sur la pagina u sin l’entir visur. Serrar: ✕, tutgar sper la fanestra, Esc u enavos; u trair la lingia dal titel engiu (da la vart: a dretga)."
]
}"""   # key: [en, de, fr, it, rm] (one JSON literal: werkzeuge/bauen.py puts it into the data zip)
try:
    UF_TX = {k: tuple(v) for k, v in json.loads(UF_TX_JS).items()}
except ValueError:
    UF_TX = {}
for _k, _v in UF_TX.items():                                   # the same texts for tr() on the server side (the check of 395: fr / it / rm)
    if len(_v) == 5:
        DE.setdefault(_k, _v[1])
        for _i, _L in enumerate(("fr", "it", "rm")):
            TRX[_L].setdefault(_k, _v[_i + 2])


def uf_tx():
    return {L: {k: v[i] for k, v in UF_TX.items()} for i, L in enumerate(("en", "de", "fr", "it", "rm"))}


# the manual: one paragraph in «Tipps & Tricks» (HELP_PAGE de / en of 540, HELP_X fr / it / rm of 600) - one JSON literal (data zip)
UF_HELP_JS = r"""{
"de": "<p><b>🪟 Unterseiten und Fenster:</b> In Einstellungen, Schutz, Verlauf und Mehr öffnet jedes Untermenü als Seite an derselben Stelle: oben «‹ Zurück» (ein Schritt zurück), darunter Symbol und Titel, die Reiter bleiben sichtbar. Fenster gibt es noch an anderen Orten, z. B. das Radio über Live und am Reiter Simulator. Wie sie aufgehen, wählst du in Einstellungen → Darstellung → Unterseiten: Von unten, Mitte, Von der Seite oder Ganze Seite (ab Werk). Jedes Gerät merkt sich das selbst. Ein Fenster schliessen: ✕, neben das Fenster tippen, Esc oder Zurück; oder die Titelzeile nach unten ziehen (Von der Seite: nach rechts). Ein Radio spielt weiter, wenn du seine Seite oder sein Fenster schliesst.</p>",
"en": "<p><b>🪟 Sub-pages and windows:</b> in Settings, Protection, History and More every sub-menu opens as a page in the same place: «‹ Back» on top (one step back), below it symbol and title, the tabs stay visible. Windows are still used elsewhere, e.g. the radio over Live and on the tab Simulator. Choose how they open in Settings → Display → Sub-pages: From below, Middle, From the side or Full page (default). Every device remembers it by itself. Close a window: ✕, tap beside it, Esc or back; or drag the title row down (From the side: to the right). A radio keeps playing when you close its page or window.</p>",
"fr": "<p><b>🪟 Sous-pages et fenêtres :</b> dans Réglages, Protection, Historique et Plus, chaque sous-menu s’ouvre comme une page au même endroit : « ‹ Retour » en haut (un pas en arrière), dessous symbole et titre, les onglets restent visibles. Il y a encore des fenêtres ailleurs, p. ex. la radio par-dessus Direct et sous l’onglet Simulateur. Choisis comment elles s’ouvrent dans Réglages → Affichage → Sous-pages : Par le bas, Au milieu, Par le côté ou Page entière (par défaut). Chaque appareil s’en souvient. Fermer une fenêtre : ✕, toucher à côté, Échap ou retour ; ou tirer la ligne de titre vers le bas (Par le côté : vers la droite). Une radio continue de jouer quand tu fermes sa page ou sa fenêtre.</p>",
"it": "<p><b>🪟 Sottopagine e finestre:</b> in Impostazioni, Protezione, Cronologia e Altro ogni sottomenu si apre come pagina nello stesso posto: in alto «‹ Indietro» (un passo indietro), sotto simbolo e titolo, le schede restano visibili. Le finestre ci sono ancora altrove, p. es. la radio sopra Live e nella scheda Simulatore. Scegli come si aprono in Impostazioni → Visualizzazione → Sottopagine: Dal basso, Al centro, Dal lato o Pagina intera (predefinito). Ogni dispositivo se lo ricorda. Chiudere una finestra: ✕, toccare accanto, Esc o indietro; oppure trascinare la riga del titolo in basso (Dal lato: a destra). Una radio continua a suonare quando chiudi la sua pagina o finestra.</p>",
"rm": "<p><b>🪟 Sutpaginas e fanestras:</b> en Parameters, Protecziun, Cronologia e Dapli s’avra mintga sutmenu sco pagina al medem lieu: sura «‹ Enavos» (in pass enavos), sutvart simbol e titel, ils registers restan visibels. Fanestras datti anc en auters lieus, p.ex. il radio sur Live ed en il register Simulatur. Tscherna co ch’ellas s’avran en Parameters → Preschentaziun → Sutpaginas: Da sut, Amez, Da la vart u Pagina entira (da fabrica). Mintga apparat sa regorda da quai. Serrar ina fanestra: ✕, tutgar sper ella, Esc u enavos; u trair la lingia dal titel engiu (Da la vart: a dretga). In radio suna vinavant, sche ti serras sia pagina u fanestra.</p>"
}"""
try:
    UF_HELP = json.loads(UF_HELP_JS)
except ValueError:
    UF_HELP = {}


def uf_help(doc, lang):
    """the paragraph right under the heading of «Tipps & Tricks» (once; a manual without the section stays as it is)"""
    p = UF_HELP.get(lang)
    if not p or not isinstance(doc, str) or p[:40] in doc:
        return doc
    i = doc.find('<section id="tips"')
    j = doc.find("</h2>", i) if i >= 0 else -1
    return doc[:j + 5] + p + doc[j + 5:] if j >= 0 else doc


try:                                                           # (without the data zip the pages are short stand-ins - nothing to do)
    _hp_en_uf = HELP_PAGE.find('<div lang="en">')
    if _hp_en_uf > 0:
        HELP_PAGE = uf_help(HELP_PAGE[:_hp_en_uf], "de") + uf_help(HELP_PAGE[_hp_en_uf:], "en")
    for _L in ("fr", "it", "rm"):
        if HELP_X.get(_L):
            HELP_X[_L] = uf_help(HELP_X[_L], _L)
except Exception as _e:
    print(f"639zzzzx help: {_e}")


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_uf(out, active, page):
    """+ 639zzzzx: sub-pages as a window on every page with tabs (the script decides: Schutz, Verlauf, Einstellungen, Mehr)"""
    if '<nav class="nav">' not in out or "</body>" not in out or "</head>" not in out:
        return out
    out = out.replace("</head>", UF_CSS + "</head>", 1)
    i = out.rfind("</body>")
    js = UF_JS.replace("/*FXTX*/{}", json.dumps(uf_tx(), ensure_ascii=False).replace("</", "<\\/"), 1)
    return out[:i] + js + out[i:]


PAGE_FILTERS.append(_pf_uf)


# 4.85.1 (Besitzer 13.12.2026: «da war am Anfang noch ein Bild, wo ich drauf tippen konnte. Wo ist das?»): im Rahmen blendet
# FRAME_CSS den MoveEye-Kopf (<header>) aus - die Gästeseite /info/ hat aber keinen MoveEye-Kopf, ihr <header> ist Inhalt
# (v2: das Titelbild «Hier wacht MoveEye.» mit Tipp in die Nacht; v1: die eigene Leiste mit den Sprachen). Sie bekommt
# data-fx-keep und bleibt im Rahmen ganz (INFO_FILTERS, Teil 620; Liste statt Hülle).
def _if_fx_keep(h, ver):
    """INFO_FILTERS (620): the <header> of the guest page is content, not the MoveEye head - keep it in the window (639zzzzx)"""
    return re.sub(r"<header(?![^>]*\bdata-fx-keep)(?=[\s>])", "<header data-fx-keep", h)


INFO_FILTERS.append(_if_fx_keep)


def _uf_selftest():
    p = render_page("<html><head></head><body><header><h1>MoveEye</h1><!--NAV--></header><main></main></body></html>", "settings")
    assert p.count('id="fx-css"') == 1 and p.count("window.MWFX = {on") == 1 and "/*FXTX*/" not in p, "639zzzzx: window script missing / twice"
    assert "fx-css" not in render_page("<html><head></head><body><main></main></body></html>", "guest"), "639zzzzx: on a page without tabs"
    assert "mw-sheet" in WEB_UI_LOCAL, "639zzzzx: the style is per device"
    assert "header:not([data-fx-keep])" in UF_JS and _if_fx_keep in INFO_FILTERS, "639zzzzx: the guest page keeps its <header>"
    assert _if_fx_keep('<header class="hero"><h1>x</h1></header><header>', 2) == '<header data-fx-keep class="hero"><h1>x</h1></header><header data-fx-keep>', "639zzzzx: data-fx-keep"
    assert _if_fx_keep("<header data-fx-keep>", 1) == "<header data-fx-keep>", "639zzzzx: data-fx-keep twice"
    for _v in (1, 2):
        _h = info_html(_v)
        if "<header" in _h:
            assert _h.count("<header") == _h.count("<header data-fx-keep"), "639zzzzx: guest page v%d without data-fx-keep" % _v
    for k, v in UF_TX.items():
        assert len(v) == 5 and all(v), "639zzzzx: text " + k
    for L in ("de", "en", "fr", "it", "rm"):
        assert "🪟" in UF_HELP.get(L, ""), "639zzzzx: manual " + L
    if '<section id="tips"' in HELP_PAGE:
        assert HELP_PAGE.count("🪟 Unterseiten und Fenster") == 1 and HELP_PAGE.count("🪟 Sub-pages and windows") == 1, "639zzzzx: manual de / en"
    for k in ('lsg("mw-sheet", "full")', '"/protect", "/recordings", "/settings", "/more"', "history.pushState({fx:", "T.MWFX.radio(a, ", "radioOn()", "window.mwReadP", "prefers-reduced-motion",
              'card.id = "fx-card"', 'setAttribute("aria-modal", "true")'):
        assert k in UF_JS or k in UF_CSS, "639zzzzx: " + k


SELFTEST_EXTRA.append(("Sub-pages as a window (639zzzzx)", _uf_selftest))
