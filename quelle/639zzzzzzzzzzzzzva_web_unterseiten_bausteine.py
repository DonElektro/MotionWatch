#@ MoveEye – Teil 639zzzzzzzzzzzzzva: gemeinsame Bausteine der Unterseiten im neuen Aufbau (Besitzer 23.12.2026): Block, Zeile, Kachel,
#@   Bild-Kachel, Segment, Hauptknopf, Schalter, Suche, Fortschritt, Schritte, grosse Zahl, Unter-Ebene. Gleicher Aufbau in Klassisch und
#@   Apple (639zzzzzzzzzzzzzv), nur die Farben sind anders. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: UI_PAGES (Namen der Vorlagen eintragen, dann kommt alles über _pf_ui() (PAGE_FILTERS) dazu), ui_look() für Seiten ohne
#@   render_page, UI_CSS (Klassen «u-…» unter <main class="ui">), UI_JS (window.UI: row, tile, pic, seg, sw, search, prog, steps, num, open)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/ui_bausteine_test.py, ui_selftest
#@ Entscheide: Aufbau der 36 Unterseiten nach den gezeigten Skizzen, Klassisch bekommt denselben Aufbau in den alten Farben, keine
#@   Funktion fällt weg (Besitzer 23.12.2026 00:20, Codewort)
# ----------------------------------------------------------------------------
# So benutzt eine Seite die Bausteine:
#   * UI_PAGES.append("RADIO_PAGE") im Teil der Seite oder danach; <main class="ui"> in der Vorlage.
#   * Im HTML die Klassen direkt (siehe UI_CSS) oder im Skript window.UI (nur textContent, nie innerHTML: fremder Text bleibt Text).
#   * Eine Zeile mit «›», die einen Bereich öffnet: <button class="u-row u-go" data-u-open="id"> und <section id="id" hidden> als
#     direktes Kind von <main>. Der Bereich wird eine Ebene der Hülle (MWFX.level, 639zzzzx: Symbol + Titel oben links, × = ein
#     Schritt zurück). Ohne Hülle geht er an Ort und Stelle auf, mit eigener Zeile «‹ Titel» zurück.
#   * Eigene Texte haben die Bausteine keine: alle Wörter (auch Platzhalter und aria-label) kommen von der Seite in den fünf Sprachen.
# Warum «:is(#ui,.ui)»: der Wert eines :is() ist der höchste darin (die Kennung). So gelten die Bausteine auch neben den allgemeinen
#   Regeln für Knöpfe und Felder von «Apple» (html.mw-apple :is(button,.btn) …), ohne !important.
# Nacht-Ansicht rot (html.sxnight): nur Werte aus den gemeinsamen Farben, darum bleibt dort alles rot.
# ----------------------------------------------------------------------------
UI_PAGES = ["TAUSCH_PAGE", "CLAUDE_CHAT_PAGE", "BLINKI_PAGE", "BKS_PAGE", "CK_PAGE", "RADIO_PAGE", "VL_PAGE", "SB_UI_PAGE", "WX_PAGE", "FM_PAGE", "PLACE_PAGE", "NACHT_PAGE", "WANDERN_PAGE", "WH_PAGE", "KQ_PAGE", "TRESOR_PAGE"]                                          # template names (looked up at call time, like ST_PAGES)

UI_CSS = r"""<style id="ui-css">
/* 639zzzzzzzzzzzzzva: the parts of the sub-pages; --u-…: Classic = the usual colours, Apple = its values */
:is(#ui,.ui){--u-s:var(--panel);--u-ic:var(--btn2);--u-ch:var(--mut);--u-fill:var(--btn2);--u-sel:var(--acc);--u-bar:var(--line);--u-on:#fff;--u-bw:1px;font-size:16px;letter-spacing:-.01em;line-height:1.3}
html.mw-apple:not(.sxnight) :is(#ui,.ui){--u-ic:var(--ap-ic);--u-ch:var(--ap-chev);--u-fill:var(--ap-fill);--u-bar:var(--ap-sw);--u-bw:0px}
html.sxnight :is(#ui,.ui){--u-on:var(--bg)}html.sxnight :is(#ui,.ui) [aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--txt)!important}
html.sxnight :is(#ui,.ui) .u-btn:not(.u-2){box-shadow:inset 0 0 0 1px var(--mut)}
main:is(#ui,.ui){padding:12px;max-width:760px;margin:0 auto}
:is(#ui,.ui) :where(.u-row,.u-tile,.u-pic,.u-seg button,.u-btn,.u-round,.u-lnk){all:unset;box-sizing:border-box;cursor:pointer;-webkit-tap-highlight-color:transparent}
:is(#ui,.ui) :is(button,a,summary,input):focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
:is(#ui,.ui) :is(button,a):disabled{opacity:.45;cursor:default}
/* title of a page without a window */
:is(#ui,.ui) .u-h{display:flex;align-items:center;gap:12px;font-weight:500;font-size:19px;margin:6px 0 0}
/* symbol on a calm square */
:is(#ui,.ui) .u-ic{width:30px;height:30px;flex:none;border-radius:7px;background:var(--u-ic);display:flex;align-items:center;justify-content:center;font-size:17px;line-height:1;overflow:hidden}
/* block and rows */
:is(#ui,.ui) .u-bl{background:var(--u-s);border:var(--u-bw) solid var(--line);border-radius:12px;overflow:hidden;margin-top:16px}
:is(#ui,.ui) .u-pad{padding:14px}:is(#ui,.ui) .u-mid{text-align:center}
:is(#ui,.ui) .u-row{display:flex;align-items:center;gap:12px;width:100%;min-height:50px;padding:6px 12px;position:relative;font-size:16px;font-weight:400;line-height:1.25;color:var(--txt);text-align:left;text-decoration:none}
:is(#ui,.ui) :is(.u-row:not([hidden])~.u-row,.u-fold+.u-row)::before{content:"";position:absolute;top:0;right:0;left:12px;border-top:.5px solid var(--line);pointer-events:none}
:is(#ui,.ui) :is(.u-row:not([hidden])~.u-row,.u-fold+.u-row):has(>.u-ic)::before{left:54px}
:is(#ui,.ui) .u-t{min-width:0;overflow-wrap:anywhere}:is(#ui,.ui) .u-t small{display:block;color:var(--mut);font-size:13px;font-weight:400;letter-spacing:0}
:is(#ui,.ui) .u-v{margin-left:auto;color:var(--mut);font-size:15px;text-align:right;flex:none;max-width:55%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
:is(#ui,.ui) .u-go::after{content:"›";margin-left:auto;color:var(--u-ch);font-size:22px;font-weight:500;line-height:1;flex:none}
:is(#ui,.ui) .u-go:has(>.u-v:not(:empty))::after{margin-left:-4px}
:is(#ui,.ui) :is(button,a,label).u-row:active{background:color-mix(in srgb,var(--mut) 18%,transparent)}
:is(#ui,.ui) .u-act{color:var(--acc)}:is(#ui,.ui) .u-bad{color:var(--red)}
:is(#ui,.ui) .u-row>input.sw{margin-left:auto}
/* a fold in a block: <details class="u-fold"><summary class="u-row u-go">…</summary><div class="u-in">…</div></details> */
:is(#ui,.ui) summary.u-row{list-style:none}:is(#ui,.ui) summary.u-row::-webkit-details-marker{display:none}
:is(#ui,.ui) summary.u-go::after{transition:transform .2s}:is(#ui,.ui) details[open]>summary.u-go::after{transform:rotate(90deg);color:var(--acc)}
:is(#ui,.ui) :is(.u-fold,.u-row:not([hidden]))+.u-fold{border-top:.5px solid var(--line)}:is(#ui,.ui) .u-in{padding:2px 12px 14px}
/* small heading over a block, quiet text, hint */
:is(#ui,.ui) .u-sub{font-size:13px;line-height:1.3;color:var(--mut);font-weight:400;margin:18px 12px 0}:is(#ui,.ui) .u-sub+*{margin-top:8px}
:is(#ui,.ui) .u-mut{color:var(--mut);font-size:13px;line-height:1.4}:is(#ui,.ui) .u-big{font-size:19px;font-weight:500}
:is(#ui,.ui) .u-warn{background:color-mix(in srgb,var(--yel) 16%,var(--u-s));color:var(--yel);border-radius:12px;padding:11px 12px;font-size:14px;line-height:1.35;margin-top:14px}
:is(#ui,.ui) .u-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--mut);margin-right:6px}:is(#ui,.ui) .u-dot.ok{background:var(--grn)}:is(#ui,.ui) .u-dot.bad{background:var(--red)}
/* tiles */
:is(#ui,.ui) .u-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:14px}
:is(#ui,.ui) .u-tile{background:var(--u-s);border:var(--u-bw) solid var(--line);border-radius:14px;padding:12px;min-height:78px;display:flex;flex-direction:column;justify-content:space-between;gap:8px;font-size:15px;line-height:1.25;font-weight:400;color:var(--txt);text-align:left;text-decoration:none;min-width:0;overflow-wrap:anywhere}
:is(#ui,.ui) .u-tile>.u-e{font-size:22px;line-height:1.1}:is(#ui,.ui) .u-tile b{font-weight:500}:is(#ui,.ui) .u-tile small{display:block;color:var(--mut);font-size:13px;font-weight:400}
:is(#ui,.ui) .u-tile{position:relative}:is(#ui,.ui) .u-ar{position:absolute;top:13px;right:12px;color:var(--u-ch);font-size:20px;line-height:1}
:is(#ui,.ui) .u-tile[aria-pressed=true]{background:var(--acc);color:var(--u-on);border-color:var(--acc);font-weight:500;box-shadow:0 0 14px 1px color-mix(in srgb,var(--acc) 50%,transparent)}
:is(#ui,.ui) .u-tile[aria-pressed=true] small{color:inherit}:is(#ui,.ui) .u-tile>.u-n{font-size:27px;font-weight:500;line-height:1.1;font-variant-numeric:tabular-nums}
/* a tile with a picture on top, the name below (games, stories, pictures) */
:is(#ui,.ui) .u-pic{background:var(--u-s);border:var(--u-bw) solid var(--line);border-radius:14px;overflow:hidden;display:block;color:var(--txt);text-decoration:none;min-width:0}
:is(#ui,.ui) .u-pic>:is(img,.u-p){display:flex;width:100%;height:84px;object-fit:cover;align-items:center;justify-content:center;font-size:36px;background:var(--u-ic)}
:is(#ui,.ui) .u-pic.u-wide{margin-top:14px}:is(#ui,.ui) .u-pic.u-wide>:is(img,.u-p){height:120px;font-size:52px}
:is(#ui,.ui) .u-pic>b{display:block;padding:9px 11px;font-size:15px;font-weight:500;line-height:1.25;overflow-wrap:anywhere}:is(#ui,.ui) .u-pic>b small{display:block;color:var(--mut);font-size:13px;font-weight:400}
/* one of few */
:is(#ui,.ui) .u-seg{display:flex;background:var(--u-fill);border-radius:10px;padding:3px;margin-top:14px}
:is(#ui,.ui) .u-seg button{flex:1 1 0;min-width:0;min-height:38px;padding:4px 5px;border-radius:8px;font-size:14px;font-weight:400;line-height:1.15;color:var(--txt);display:flex;align-items:center;justify-content:center;text-align:center;position:relative;overflow-wrap:anywhere}
:is(#ui,.ui) .u-seg button::after{content:"";position:absolute;inset:-3px 0}
:is(#ui,.ui) .u-seg button[aria-pressed=true]{background:var(--u-sel);color:var(--u-on);font-weight:500}
/* the main button, the quiet one, the red one; two next to each other in .u-two; the round one (play) */
:is(#ui,.ui) .u-btn{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:50px;padding:8px 14px;border-radius:12px;background:var(--acc);color:var(--u-on);font-size:16px;font-weight:500;line-height:1.2;text-align:center;text-decoration:none;margin-top:14px}
:is(#ui,.ui) .u-btn.u-2{background:var(--u-ic);color:var(--acc)}:is(#ui,.ui) .u-btn.u-red{background:var(--red)}:is(#ui,.ui) .u-btn+.u-btn{margin-top:10px}
:is(#ui,.ui) .u-two{display:flex;gap:10px;margin-top:14px}:is(#ui,.ui) .u-two>.u-btn{margin:0;flex:1 1 0;min-width:0}
:is(#ui,.ui) .u-round{width:72px;height:72px;border-radius:50%;background:var(--acc);color:var(--u-on);display:flex;align-items:center;justify-content:center;font-size:30px;line-height:1;margin:14px auto 0}
:is(#ui,.ui) .u-lnk{color:var(--acc);font-size:15px;min-height:44px;display:inline-flex;align-items:center}
/* fields and search */
:is(#ui,.ui) .u-f{display:block;font-size:13px;color:var(--mut);margin-top:10px}
:is(#ui,.ui) :where(.u-f>:is(input:not([type=checkbox]):not([type=radio]):not([type=range]),select,textarea),.u-se>input){display:block;width:100%;min-height:44px;box-sizing:border-box;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit;font-size:16px;margin-top:5px}
html.mw-apple:not(.sxnight) :is(#ui,.ui) :where(.u-f>:is(input:not([type=checkbox]):not([type=radio]):not([type=range]),select,textarea),.u-se>input){background-color:var(--ap-fill);border:0}
:is(#ui,.ui) .u-se{display:block;position:relative;margin-top:14px}:is(#ui,.ui) .u-se::before{content:"🔍";position:absolute;left:12px;top:0;line-height:44px;font-size:14px;opacity:.65;pointer-events:none}
:is(#ui,.ui) .u-se>input{margin:0;padding-left:38px;border-radius:12px;appearance:none;-webkit-appearance:none}
/* progress, steps, round tick */
:is(#ui,.ui) .u-prog{height:5px;border-radius:3px;background:var(--u-bar);margin-top:9px;overflow:hidden}:is(#ui,.ui) .u-prog>i{display:block;height:100%;width:0;border-radius:3px;background:var(--acc);transition:width .2s}
:is(#ui,.ui) .u-steps{display:flex;gap:6px;margin:16px 0 0;padding:0;list-style:none}:is(#ui,.ui) .u-steps>li{flex:1 1 0;min-width:0;text-align:center;font-size:13px;line-height:1.25;color:var(--mut)}
:is(#ui,.ui) .u-steps>li::before{content:"";display:block;height:5px;border-radius:3px;margin-bottom:7px;background:var(--u-bar)}:is(#ui,.ui) .u-steps>li.on{color:var(--txt)}:is(#ui,.ui) .u-steps>li.on::before{background:var(--acc)}
:is(#ui,.ui) .u-tick{width:26px;height:26px;flex:none;border-radius:50%;border:2px solid var(--mut);display:flex;align-items:center;justify-content:center;font-size:15px;line-height:1;color:transparent}
:is(#ui,.ui) [aria-checked=true]>.u-tick{background:var(--acc);border-color:var(--acc);color:var(--u-on)}:is(#ui,.ui) [aria-checked=true]>.u-t{color:var(--mut)}
/* a level without the shell: its own row «‹ title» */
:is(#ui,.ui) .u-back{color:var(--acc);font-size:17px;min-height:44px;display:flex;align-items:center;gap:6px}
:is(#ui,.ui) .u-off{display:none!important}
@media(min-width:700px){:is(#ui,.ui) .u-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(prefers-reduced-motion:reduce){:is(#ui,.ui) *{transition:none!important}}
</style>"""

UI_JS = r"""<script id="ui-js">
(function () {
  "use strict"; if (window.UI) return;
  const el = (tag, cls, tx) => { const e = document.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const ic = (s, cls) => { const e = el("span", cls || "u-ic", s); e.setAttribute("aria-hidden", "true"); return e; };
  const txt = (o, tag) => { const e = el(tag || "span", "u-t", o.t); if (o.sub) e.append(el("small", "", o.sub)); return e; };
  const base = (o, cls) => {                                  // a link, a button or (without a tap) a plain box
    const e = el(o.href ? "a" : o.on || o.open ? "button" : "div", cls); if (e.tagName === "BUTTON") e.type = "button";
    if (o.href) e.href = o.href; if (o.id) e.id = o.id; if (o.on) e.addEventListener("click", o.on); if (o.open) e.dataset.uOpen = o.open;
    if (o.pressed != null) e.setAttribute("aria-pressed", String(!!o.pressed)); return e; };
  // {ic, t, sub, v, href | on | open, id, cls}: «›» comes by itself for href / open, or with go: true
  function row(o) {
    const e = base(o, "u-row" + (o.go || (o.go == null && (o.href || o.open)) ? " u-go" : "") + (o.cls ? " " + o.cls : ""));
    if (o.ic) e.append(ic(o.ic)); e.append(txt(o)); if (o.v != null) e.append(el("span", "u-v", o.v)); return e; }
  // {ic, t, sub, on | href | open, pressed, sq: symbol on the square, go: quiet › top right}; num: a large number instead of the symbol ({n, t, color})
  function tile(o) { const e = base(o, "u-tile" + (o.cls ? " " + o.cls : "")); if (o.ic) e.append(ic(o.ic, o.sq ? "u-ic" : "u-e")); e.append(txt(o)); if (o.go) e.append(ic("›", "u-ar")); return e; }
  function num(o) { const e = el("div", "u-tile"), n = el("span", "u-n", o.n); if (o.color) n.style.color = "var(--" + o.color + ")"; e.append(n, el("span", "u-mut", o.t)); return e; }
  // {img | ic, color, t, sub, wide}
  function pic(o) { const e = base(o, "u-pic" + (o.wide ? " u-wide" : "")); let p;
    if (o.img) { p = el("img"); p.alt = ""; p.loading = "lazy"; p.src = o.img; } else p = ic(o.ic || "", "u-p");
    if (o.color) p.style.background = o.color; const b = el("b", "", o.t); if (o.sub) b.append(el("small", "", o.sub)); e.append(p, b); return e; }
  // fills box with the choices [[value, text], …]; fn(value) after a tap; returns set(value) (without calling fn)
  function seg(box, items, val, fn, label) {
    box.classList.add("u-seg"); box.setAttribute("role", "group"); if (label) box.setAttribute("aria-label", label); box.textContent = "";
    const B = items.map(([v, t]) => { const b = el("button", "", t); b.type = "button"; b.addEventListener("click", () => { if (v !== val) { set(v); if (fn) fn(v); } }); box.append(b); return [v, b]; });
    function set(v) { val = v; B.forEach(([x, b]) => b.setAttribute("aria-pressed", String(x === v))); } set(val); return set; }
  // {ic, t, sub, checked, fn(checked, input), id}: a row with a switch
  function sw(o) { const e = el("label", "u-row"), i = el("input", "sw"); i.type = "checkbox"; i.setAttribute("role", "switch"); i.checked = !!o.checked; if (o.id) i.id = o.id;
    if (o.fn) i.addEventListener("change", () => o.fn(i.checked, i)); if (o.ic) e.append(ic(o.ic)); e.append(txt(o), i); return e; }
  // {t, sub, v, checked, fn(checked)}: a row with a round tick (packing list)
  function tick(o) { const e = el("button", "u-row"); e.type = "button"; e.setAttribute("role", "checkbox"); e.setAttribute("aria-checked", String(!!o.checked)); e.append(ic("✓", "u-tick"), txt(o));
    if (o.v != null) e.append(el("span", "u-v", o.v));
    e.addEventListener("click", () => { const n = e.getAttribute("aria-checked") !== "true"; e.setAttribute("aria-checked", String(n)); if (o.fn) o.fn(n, e); }); return e; }
  function search(o) { const e = el("label", "u-se"), i = el("input"); i.type = "search"; i.placeholder = o.ph || ""; i.setAttribute("aria-label", o.ph || ""); i.autocomplete = "off"; i.enterKeyHint = "search"; if (o.id) i.id = o.id;
    if (o.fn) i.addEventListener("input", () => o.fn(i.value.trim())); e.append(i); return e; }
  function prog(box, pct, label) { pct = Math.max(0, Math.min(100, +pct || 0)); box.classList.add("u-prog"); let i = box.querySelector("i"); if (!i) { i = el("i"); box.append(i); } i.style.width = pct + "%";
    box.setAttribute("role", "progressbar"); box.setAttribute("aria-valuemin", "0"); box.setAttribute("aria-valuemax", "100"); box.setAttribute("aria-valuenow", String(Math.round(pct))); if (label) box.setAttribute("aria-label", label); }
  function steps(box, names, n) { box.classList.add("u-steps"); box.textContent = ""; names.forEach((t, i) => { const l = el("li", i <= n ? "on" : "", t); if (i === n) l.setAttribute("aria-current", "step"); box.append(l); }); }

  // ---- a level: a section of the page (child of <main>) opens over it, × = one step back ----
  const OPEN = new Map();
  function open(sec, o) {
    if (typeof sec === "string") sec = document.getElementById(sec); if (!sec || OPEN.has(sec)) return null; o = o || {};
    const main = sec.closest("main") || sec.parentNode, sibs = [...main.children].filter(x => x !== sec && !x.hidden && !x.matches(".u-off,.fx-lvh")), y = scrollY, from = document.activeElement;
    let h = null, done = false, bar = null;
    const close = () => { if (done) return; done = true; OPEN.delete(sec); sec.hidden = true; if (bar) { bar.remove(); sibs.forEach(x => x.classList.remove("u-off")); }
      try { if (h) h.close(); } catch (e) {} if (o.back) try { o.back(); } catch (e) {} requestAnimationFrame(() => { scrollTo(0, y); if (from && from.isConnected) from.focus({preventScroll: true}); }); };
    sec.hidden = false; OPEN.set(sec, close);
    const inWin = window.MWFX && (MWFX.frame || sec.parentNode.closest(".fx-win"));      // on a page of its own the section itself becomes the window: hide nothing
    try { h = window.MWFX && MWFX.level ? MWFX.level(sec, {ic: o.ic || "", title: o.title || "", back: close, hide: inWin ? sibs : []}) : null; } catch (e) { h = null; }
    if (!h && !done) { bar = el("button", "u-lnk u-back", "‹ " + (o.title || "")); bar.type = "button"; bar.onclick = close; sec.prepend(bar); sibs.forEach(x => x.classList.add("u-off")); }
    if (inWin || bar) scrollTo(0, 0);
    if (o.shown) try { o.shown(sec); } catch (e) {} sec.dispatchEvent(new Event("u-open")); return {close}; }
  document.addEventListener("click", e => { const b = e.target.closest && e.target.closest("[data-u-open]"); if (!b || !b.closest("#ui,.ui")) return;
    const i = b.querySelector(".u-ic,.u-e"), x = b.querySelector(".u-t"), t = x && x.firstChild; e.preventDefault();
    open(b.dataset.uOpen, {ic: i ? i.textContent : "", title: ((t && t.nodeType === 3 ? t.data : x && x.textContent) || b.textContent).trim()}); });
  window.UI = {el, ic, row, tile, num, pic, seg, sw, tick, search, prog, steps, open, close: s => { const f = OPEN.get(typeof s === "string" ? document.getElementById(s) : s); if (f) f(); }};
  // the style changed on another tab / in the page around the frame
  addEventListener("storage", e => { if (e.key === "mw-stil") { const c = document.documentElement.classList; c.toggle("mw-apple", e.newValue === "apple" || e.newValue === "kacheln"); c.toggle("mw-kacheln", e.newValue === "kacheln"); } });
})();
</script>"""


def ui_look(html):
    """the parts and the style «Apple» (values and class of 639zzzzzzzzzzzzzv) into a finished page; twice = once"""
    if not isinstance(html, str) or "</head>" not in html or 'id="ui-css"' in html:
        return html
    head = UI_CSS + UI_JS
    if 'id="st-css"' not in html:
        head = ST_HEAD_JS + ST_CSS + head
    return html.replace("</head>", head + "</head>", 1)


# PAGE_FILTERS (P8b): no wrapper around render_page
def _pf_ui(out, active, page):
    """+ 639zzzzzzzzzzzzzva: the sub-pages of UI_PAGES get the shared parts"""
    return ui_look(out) if any(page is globals().get(n) for n in UI_PAGES) else out


PAGE_FILTERS.append(_pf_ui)


def ui_selftest():
    """only pages of the list; no rule reaches a page without <main class="ui">; no words of its own; night view without fixed colours"""
    p = "<html><head></head><body><main class='ui'></main></body></html>"
    q = ui_look(p)
    assert q.count('id="ui-css"') == 1 and q.count('id="st-css"') == 1 and ui_look(q) == q, "639zzzzzzzzzzzzzva: parts missing / twice"
    assert q.index("mw-stil") < q.index("</head>") and _pf_ui(p, "more", p) == p, "639zzzzzzzzzzzzzva: only listed pages"
    css = re.sub(r"/\*.*?\*/", "", UI_CSS.split("\n", 1)[1].rsplit("</style>", 1)[0], flags=re.S)
    css = re.sub(r"@media\([^{]*\)\{", "", css)
    for sel in re.findall(r"([^{}]+)\{", css):
        assert ":is(#ui,.ui)" in sel, "639zzzzzzzzzzzzzva: a rule outside of .ui: " + sel.strip()[:80]
    assert set(re.findall(r"#[0-9a-fA-F]{3,6}\b", css)) <= {"#fff"}, "639zzzzzzzzzzzzzva: colours only through the shared values"
    for n in UI_PAGES:
        assert isinstance(globals().get(n), str), "639zzzzzzzzzzzzzva: no such page: " + str(n)
    return "%d pages use the shared parts" % len(UI_PAGES)


SELFTEST_EXTRA.append(("Parts of the sub-pages (639zzzzzzzzzzzzzva)", ui_selftest))
