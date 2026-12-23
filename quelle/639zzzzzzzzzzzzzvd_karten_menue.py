#@ MoveEye – Teil 639zzzzzzzzzzzzzvd: Bedienung der Kartenseite (/karte, Schweiz und Bergtal): ein Ebenen-Knopf oben links auf der Karte (Karte als
#@   Kacheln, «Höhe zeigen als», 2D / 3D) statt der einzelnen Umschalter, «📌 Setzen» unter der Karte und im Vollbild als Knopf. Wird von
#@   werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: karte, web
#@ Einstieg: _pf_kbm() (in PAGE_FILTERS), KBM_CSS, KBM_HTML, KBM_JS (window.KBM: open, close, paint)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/karte_menue_test.py, werkzeuge/karten_test.py, werkzeuge/karte_3d_test.py, werkzeuge/bergkarte_test.py, werkzeuge/orte_test.py, kbm_selftest
#@ Entscheide: EIN Ebenen-Knopf statt der Umschalter auf der Karte, «Setzen» unter der Karte (Besitzer 23.12.2026 10:21 und 10:26, Skizze freigegeben)
# ----------------------------------------------------------------------------
# Das Menü hat keine eigene Karte und merkt sich nichts selbst, es ruft nur die Teile auf:
#   * Karte: K.setPref("std" | "topo" | "hoehe" | "swt"), K.cur() (639zzq). «Höhe» nur, wenn K.hoeheDa() da ist und ja sagt; dazu
#     K.hoeheArt() / K.setHoeheArt("linien" | "flaeche"). Diese drei gehören zum Teil der Höhenansicht; fehlen sie, fehlt die Kachel.
#   * 2D / 3D: K3.set() auf der Schweizer Karte (639zzzzzz), BK.set3d() im Bergtal (639zzzzzt).
#   * Das Ereignis «kq-ansicht» am document heisst: die Ansicht hat gewechselt, das Menü führt sich nach.
# Das Bergtal hat nur eine Karte: die Kacheln (Topo, Höhe) erscheinen dort erst mit der Höhenansicht.
# «Setzen» ist kein Bereich der Seite (data-mwb-skip): «Alles aufklappen» und «Meine Ansicht» (639o) lassen es zu.
# Schliessen: Tipp auf die Karte oder Esc. Über der Karte liegt dann eine durchsichtige Fläche, darum kommt der Tipp nie bei der Karte
#   an (nichts wird gesetzt, keine Route verändert); die Knöpfe rechts bleiben bedienbar. Esc wird vor allen anderen genommen.
# ----------------------------------------------------------------------------
KBM_CSS = r"""<style id="kbm-css">
#kq-map{--kt:0px;--kl:0px;--kr:0px;--kb:0px}
#kq-map.kq-fs{--kt:env(safe-area-inset-top,0px);--kl:env(safe-area-inset-left,0px);--kr:env(safe-area-inset-right,0px);--kb:env(safe-area-inset-bottom,0px)}
.ui .kbm-b{all:unset;box-sizing:border-box;cursor:pointer;position:absolute;z-index:3;left:calc(10px + var(--kl));top:calc(10px + var(--kt));width:46px;height:46px;border-radius:12px;background:var(--u-s);color:var(--txt);
 border:var(--u-bw) solid var(--line);box-shadow:0 1px 5px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;font-size:20px;-webkit-tap-highlight-color:transparent}
.ui .kbm-b[hidden]{display:none}.ui .kbm-b[aria-expanded=true]{color:var(--acc)}
.ui #kbm-setz{top:calc(66px + var(--kt))}
#kbm-scrim{position:absolute;inset:0;z-index:1;touch-action:none}#kbm-scrim[hidden]{display:none}
#kbm{position:absolute;z-index:7;left:calc(10px + var(--kl));top:calc(64px + var(--kt));width:264px;max-width:calc(100% - 78px - var(--kl) - var(--kr));max-height:calc(100% - 74px - var(--kt) - var(--kb));box-sizing:border-box;
 overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;background:var(--u-s);color:var(--txt);border:var(--u-bw) solid var(--line);border-radius:14px;padding:12px;box-shadow:0 6px 24px rgba(0,0,0,.45)}
#kbm[hidden]{display:none}
.ui #kbm .u-sub{margin:12px 4px 0}.ui #kbm .u-sub:first-child{margin-top:0}.ui #kbm .u-sub+*{margin-top:6px}
.ui #kbm .u-seg button{min-height:40px}
.ui #kbm .u-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.ui #kbm .u-pic{border:2px solid transparent;border-radius:10px;background:var(--u-ic);text-align:center}.ui #kbm .u-pic[aria-pressed=true]{border-color:var(--acc)}
.ui #kbm .u-pic>.u-p{height:38px}.ui #kbm .u-pic>b{padding:6px 2px;font-size:14px}
html.sxnight #kbm .u-p{filter:grayscale(1) brightness(.38)}html.sxnight .ui #kbm .u-pic[aria-pressed=true]{border-color:var(--txt)!important}
@media(max-height:500px) and (min-width:560px){#kbm{left:calc(66px + var(--kl));top:calc(10px + var(--kt));width:420px;max-width:calc(100% - 134px - var(--kl) - var(--kr));max-height:calc(100% - 20px - var(--kt) - var(--kb))}
 .ui #kbm .u-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
/* the buttons on the right in the same look and size (MapLibre: 29 px, always white) */
.ui #kq-map .maplibregl-ctrl-group{background:var(--u-s);border:var(--u-bw) solid var(--line);border-radius:12px;box-shadow:0 1px 5px rgba(0,0,0,.35);overflow:hidden}
.ui #kq-map .maplibregl-ctrl-group button{width:46px;height:46px;min-height:0;background:none;color:var(--txt);border-radius:0;font-size:21px;line-height:46px}
.ui #kq-map .maplibregl-ctrl-group button+button{border-top:1px solid var(--line)}
body:not(.light) #kq-map .maplibregl-ctrl-group .maplibregl-ctrl-icon,html.sxnight #kq-map .maplibregl-ctrl-group .maplibregl-ctrl-icon{filter:invert(1)}html.sxnight #kq-map .maplibregl-ctrl-group .maplibregl-ctrl-icon{opacity:.4}
/* «📌 Setzen»: the symbols, in the fold under the map or (full screen) at the bottom of the map */
#eo-bar{display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:8px}
.ui #eo-bar .u-tile{min-height:64px;padding:8px 4px 6px;align-items:center;justify-content:center;gap:4px;border:0;border-radius:10px;background:var(--u-ic);text-align:center}
.ui #eo-bar .u-tile[aria-pressed=true]{background:var(--u-sel)}
#kq-map>#eo-bar{position:absolute;z-index:6;left:calc(10px + var(--kl));right:calc(10px + var(--kr));bottom:calc(24px + var(--kb));max-width:640px;margin:0 auto;padding:10px;border-radius:14px;background:var(--u-s);border:var(--u-bw) solid var(--line);box-shadow:0 6px 24px rgba(0,0,0,.45)}
#kq-map:not(.kbm-setz)>#eo-bar,#kq-map:has(#eo-card)>#eo-bar{display:none}
</style>"""
KBM_BTN = """<div id="kbm-scrim" hidden></div><button type="button" class="kbm-b" id="kbm-b" aria-expanded="false" aria-controls="kbm" hidden><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 22 12 12 22 2 12Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 7.2 16.8 12 12 16.8 7.2 12Z" fill="currentColor"/></svg></button><button type="button" class="kbm-b" id="kbm-setz" aria-expanded="false" aria-controls="eo-bar" hidden>📌</button><div id="kbm" role="group" hidden></div>"""
KBM_SETZ = """<div class="u-bl" id="kq-setz" data-mwb-skip hidden><details class="u-fold"><summary class="u-row u-go"><span class="u-ic">📌</span><span class="u-t"></span></summary><div class="u-in" id="kq-setz-in"></div></details></div>
    """
KBM_JS = r"""<script>
// 639zzzzzzzzzzzzzvd: the one button for the layers of the map (Switzerland and Bergtal), «📌 Set» in full screen
(function () {
  const $ = s => document.querySelector(s), box = $("#kq-map"), B = $("#kbm-b"), P = $("#kbm"), S = $("#kbm-scrim"), Z = $("#kbm-setz");
  if (!box || !B || !P) return;
  // texts here (the page lies in the ZIP): layers, map, height, show height as, lines, areas, view, set
  const TX = {de: ["Ebenen", "Karte", "Höhe", "Höhe zeigen als", "Linien", "Fläche", "Ansicht", "Setzen"],
    fr: ["Couches", "Carte", "Altitude", "Afficher l’altitude en", "Lignes", "Surfaces", "Vue", "Placer"],
    it: ["Livelli", "Mappa", "Quota", "Mostrare la quota come", "Linee", "Superfici", "Vista", "Posa"],
    rm: ["Nivels", "Charta", "Autezza", "Mussar l’autezza sco", "Lingias", "Surfatschas", "Vista", "Metter"],
    en: ["Layers", "Map", "Height", "Show height as", "Lines", "Areas", "View", "Set"]};
  const T = i => { let l = "de"; try { l = LANG || "de"; } catch (e) {} return (TX[l] || TX.en)[i]; };
  const K = window.KQ || {}, berg = () => !!(window.BK && BK.mode === "berg");
  const hoehe = () => { try { return typeof K.hoeheDa === "function" && !!K.hoeheDa(); } catch (e) { return false; } };
  // the maps that are there: [value for K.setPref, name, picture dark, picture light]
  const RI = (at, a, b) => "repeating-radial-gradient(circle at " + at + "," + a + " 0 6px," + b + " 6px 7px)";
  const maps = () => { const b = berg(), t = k => window.kqT ? kqT(k) : k, L = [];
    if (!b) L.push(["std", t("Standard"), "#3a4145", "#e6e3da"]);
    if (b || K.topo) L.push(["topo", t("Topo"), RI("40% 110%", "#2f3634", "#96764f"), RI("40% 110%", "#eceadf", "#b98a55")]);
    if (hoehe()) { const g = "linear-gradient(90deg,#34c759,#ffd60a,#ff9500,#ff453a,#af82ff)"; L.push(["hoehe", T(2), g, g]); }
    if (!b && K.sw) { const g = RI("60% 120%", "#d9dccf", "#a0683a"); L.push(["swt", "swisstopo", g, g]); }
    return L; };
  const cur = () => hoehe() && K.pref() === "hoehe" ? "hoehe" : berg() ? "topo" : K.cur();
  // 2D / 3D of the map that is there: [is it 3D, switch it]
  const view = () => berg() ? (window.BK.set3d ? [!!BK.d3, v => BK.set3d(v)] : null) : (window.K3 && !K3.host ? [!!K3.d3, v => K3.set(v)] : null);
  const el = (tag, cls, tx) => { const e = document.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const names = () => { B.title = T(0); B.setAttribute("aria-label", T(0)); Z.title = T(7); Z.setAttribute("aria-label", T(7)); P.setAttribute("aria-label", T(0)); };
  function seg(label, items, val, fn, id) {
    const w = el("div"); w.id = id; P.append(el("div", "u-sub", label), w); const set = UI.seg(w, items, val, fn, label);
    [...w.children].forEach((b, i) => { b.id = id + "-" + items[i][0]; }); return set; }
  let sig = "", setA = null, setV = null;
  const key = () => [berg(), LANG, maps().map(x => x[0]), cur() === "hoehe", !!view()].join("|");
  function build() {
    sig = key(); P.textContent = ""; setA = setV = null; names();
    const M = maps(), dark = !document.body.classList.contains("light");
    if (M.length > 1) { const g = el("div", "u-grid"); g.id = "kbm-maps"; g.setAttribute("role", "group"); g.setAttribute("aria-label", T(1)); P.append(el("div", "u-sub", T(1)), g);
      M.forEach(([v, n, d, l]) => { const b = UI.pic({t: n, color: dark ? d : l, pressed: v === cur(), on: () => { if (v !== cur()) K.setPref(v); paint(); }}); b.dataset.v = v; g.append(b); }); }
    if (cur() === "hoehe" && K.setHoeheArt) setA = seg(T(3), [["linien", T(4)], ["flaeche", T(5)]], K.hoeheArt(), v => { K.setHoeheArt(v); paint(); }, "kbm-art");
    const V = view(); if (V) { setV = seg(T(6), [["2d", "2D"], ["3d", "3D"]], V[0] ? "3d" : "2d", v => { view()[1](v === "3d"); if (v === "3d" && !view()[0]) close(); paint(); }, "kbm-view");   // no heights: the note of 639zzzzzz shows instead
      if (window.K3 && K3.T) { $("#kbm-view-2d").title = K3.T("2D – map from above"); $("#kbm-view-3d").title = K3.T("3D – two fingers turn and tilt the map"); } }
  }
  // the menu follows the map (own tap, another part, another language)
  function paint() {
    if (P.hidden) return;
    if (sig !== key()) { const a = document.activeElement, v = a && P.contains(a) ? (a.id ? "#" + a.id : a.dataset.v ? "#kbm-maps [data-v=" + a.dataset.v + "]" : "") : "", y = P.scrollTop;
      build(); P.scrollTop = y; const f = v && $(v); if (f) f.focus({preventScroll: true}); return; }
    P.querySelectorAll("#kbm-maps button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v === cur())));
    if (setA) setA(K.hoeheArt()); if (setV) setV(view()[0] ? "3d" : "2d");
  }
  function open() { strip(false); build(); P.hidden = S.hidden = false; B.setAttribute("aria-expanded", "true"); }
  function close() { P.hidden = S.hidden = true; B.setAttribute("aria-expanded", "false"); }
  B.onclick = e => { e.stopPropagation(); if (P.hidden) open(); else close(); };
  // a tap or a drag on the map only closes: the sheet over the map takes it, the map (setting, routes) never gets it
  let at = null;
  S.addEventListener("pointerdown", e => { at = [e.clientX, e.clientY]; });
  S.addEventListener("pointerup", e => { if (at && e.pointerType !== "mouse" && Math.hypot(e.clientX - at[0], e.clientY - at[1]) > 10) close(); at = null; });
  S.addEventListener("click", e => { e.stopPropagation(); close(); });
  S.addEventListener("wheel", e => { e.preventDefault(); close(); }, {passive: false});
  P.addEventListener("click", e => e.stopPropagation());
  addEventListener("keydown", e => { if (e.key !== "Escape" || (P.hidden && !box.classList.contains("kbm-setz"))) return;
    e.preventDefault(); e.stopImmediatePropagation(); const b = P.hidden ? Z : B; close(); strip(false); b.focus({preventScroll: true}); }, true);
  document.addEventListener("kq-ansicht", paint);
  // «📌 Set»: under the map; in full screen the symbols move onto the map and a button opens them
  const bar = () => $("#eo-bar"), fs = () => box.classList.contains("kq-fs");
  function strip(v) { v = !!v && fs() && !!bar(); box.classList.toggle("kbm-setz", v); Z.setAttribute("aria-expanded", String(v)); }
  Z.onclick = e => { e.stopPropagation(); close(); strip(!box.classList.contains("kbm-setz")); };
  let was = null;
  function move() { const f = fs(), b = bar(); Z.hidden = !(f && b); if (b) { const to = f ? box : $("#kq-setz-in"); if (b.parentNode !== to) to.appendChild(b); }
    if (was !== f) { was = f; strip(false); } }
  new MutationObserver(move).observe(box, {attributes: true, attributeFilter: ["class"]});
  window.KBM = {open, close, paint, strip, move};
  names(); B.hidden = false;
})();
</script>"""


def _pf_kbm(out, active, page):
    """+ 639zzzzzzzzzzzzzvd: the button for the layers and «📌 Setzen» on the page of the map"""
    if page is not globals().get("KQ_PAGE") or 'id="kbm-b"' in out:
        return out
    a, b = '<div id="kq-at"></div>', '<div class="kq-info" id="kq-info">'
    if out.count(a) != 1 or out.count(b) != 1:
        return out
    out = out.replace(a, a + KBM_BTN, 1).replace(b, KBM_SETZ + b, 1).replace("</head>", KBM_CSS + "</head>", 1)
    i = out.rfind("</body>")
    return out[:i] + KBM_JS + out[i:]


PAGE_FILTERS.append(_pf_kbm)


def kbm_selftest():
    p = kq_page()
    for n in ("kbm-css", "kbm-b", "kbm-scrim", "kbm-setz", "kq-setz", "kq-setz-in"):
        assert p.count('id="%s"' % n) == 1, "639zzzzzzzzzzzzzvd: " + n
    assert p.index('id="kq-map"') < p.index('id="kbm-b"') < p.index('id="kq-setz"') < p.index('id="kq-info"')
    assert not any(x in p for x in ("paintSwitch", "\"kq-sw ", "\"kq-sw\"")), "639zzzzzzzzzzzzzvd: an old switch is still on the map"
    assert "innerHTML" not in KBM_JS and "ß" not in KBM_JS
    tx = {m[0]: m[1].count('", "') for m in re.findall(r"(de|fr|it|rm|en): \[([^\]]*)\]", KBM_JS)}
    assert set(tx) == {"de", "fr", "it", "rm", "en"} and len(set(tx.values())) == 1, tx
    assert not re.search(r"K\.(hoeheDa|hoeheArt|setHoeheArt|pref|setPref) = ", KBM_JS)      # these belong to the part of the height map
    return "one button for the layers, «Setzen» under the map"


SELFTEST_EXTRA.append(("Buttons of the map page (639zzzzzzzzzzzzzvd)", kbm_selftest))
