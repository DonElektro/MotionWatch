#@ MoveEye – Teil 639wa: Werkstatt «Bauen» (/build, 639w) mit einklappbaren Bereichen – gemeinsamer Baustein wkFold / wkBind (Titel mit Anzahl, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», übersteht das Neuzeichnen durch gRender; beim Drucken / PDF alles offen). Benutzt von 639w (Verkabeln: Tabelle der Verbindungen), 639wd (Hinweis-Kasten oben, Drucken, Montage), 639we (Spezialteile) und 639wf (Platte zusammenstellen).
#@ Thema: gehaeuse, programm
#@ Einstieg: WK_JS (window.wkFold, window.wkBind, window.wkTitle; im Kopf der Seite, vor allen anderen Skripten), WK_CSS
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_klappen_test.py, werkzeuge/werkstatt_klappen_test.gd
#@ Entscheide: «Kannst du gewisse Bereiche ein klappbar machen» (Besitzer 14.12.2026 21:47); Drucken «Drucker passt» (22:00), Verkabeln,
#@   Montage, Einkauf «Ja» (22:01–22:02), oberer Hinweis-Kasten (22:03), leeres Feld in Übersicht (22:06); Plan mit Codewort 22:07
#@   (MoveEye und Sim gleich, beim Drucken / PDF alles offen, der Browser merkt sich auf / zu)
# ----------------------------------------------------------------------------
# Auftrag «real-werkstatt-klappen» (Besitzer 14.12.2026): lange Reiter der Werkstatt kürzer – Bereiche einklappen, nichts entfernen.
#   * wkFold(id, titel, offen) -> <details class="wk"> mit <summary> (Titel, Anzahl in Klammern); der Inhalt kommt vom Aufrufer.
#     wkBind(details, id, offen) bindet ein schon vorhandenes <details> (z. B. aus statischem HTML). wkTitle(details, titel) ändert den
#     Titel. Ab Werk gilt «offen» des Aufrufers; einmal angetippt merkt sich der Browser den Zustand pro id (localStorage «mwbau-zu»,
#     {id: true|false}, try/catch). Weil jede Liste beim Neuzeichnen (gRender) wieder wkFold ruft, bleibt der Zustand erhalten.
#   * Drucken / PDF: vor dem Drucken öffnet «beforeprint» alle zugeklappten Bereiche, «afterprint» schliesst sie wieder (der gemerkte
#     Zustand bleibt); dazu öffnet @media print den Inhalt auch ohne die Ereignisse (::details-content).
#   * Gleich im Simulator: simulator3d/scripts/werkstatt_klappen.gd (UI.sub_fold, gemerkt in user://werkstatt_klappen.json).
# Hier (nach 639w, vor 639wb–639wf): GEH_PAGE steht schon, die späteren Teile rufen wkFold beim Zeichnen.
# ----------------------------------------------------------------------------
_HX_WK = {
    "Connections": ("Verbindungen", "Connexions", "Connessioni", "Colliaziuns"),
}
hx_register(_HX_WK)
GEH_KEYS = sorted(set(GEH_KEYS) | set(_HX_WK))

WK_CSS = ("details.wk{margin:6px 0;border-top:1px solid var(--line)}details.wk>summary{cursor:pointer;font-weight:600;padding:9px 0;min-height:24px;"
          "list-style:none;display:flex;gap:8px;align-items:baseline}details.wk>summary::-webkit-details-marker{display:none}"
          "details.wk>summary::before{content:'▸';color:var(--mut);flex:0 0 auto;width:12px}details.wk[open]>summary::before{content:'▾'}"
          "details.wk>summary>h2,details.wk>summary>h3{margin:0;display:inline}details.wk.wkh{border-top:0;margin:0}"
          "ol.gs li.c6 .tx>b::after{content:' ▸';color:var(--mut);font-weight:400}ol.gs li.c6.cur .tx>b::after{content:' ▾'}"
          "@media screen{ol.gs li.c6:not(.cur) .tx>small{display:none}}"
          "@media print{details.wk>summary::before,ol.gs li.c6 .tx>b::after{content:''}}\n")
WK_CSS_PRINT = "@media print{details.wk::details-content{content-visibility:visible;display:contents}}\n"   # own rule: older browsers drop only this one

WK_JS = r"""
(function () {
const K = "mwbau-zu";
let M = {};
try { M = JSON.parse(localStorage.getItem(K) || "{}") || {}; } catch (e) { M = {}; }
const save = () => { try { localStorage.setItem(K, JSON.stringify(M)); } catch (e) {} };
function wkBind(d, id, offen) {
  d.classList.add("wk"); d.dataset.wk = id;
  d.open = Object.prototype.hasOwnProperty.call(M, id) ? !!M[id] : !!offen;
  if (!d.dataset.wkon) { d.dataset.wkon = "1";
    d.addEventListener("toggle", () => { if (d.dataset.wkpr) return; M[d.dataset.wk] = d.open; save(); }); }
  return d;
}
function wkTitle(d, titel) {
  let s = d.querySelector(":scope>summary");
  if (!s) { s = document.createElement("summary"); d.insertBefore(s, d.firstChild); }
  s.textContent = titel; return d;
}
function wkFold(id, titel, offen) {
  const d = document.createElement("details"); d.id = "wk-" + id;
  wkTitle(d, titel); return wkBind(d, id, offen);
}
window.wkFold = wkFold; window.wkBind = wkBind; window.wkTitle = wkTitle;
window.wkState = () => Object.assign({}, M);
// Drucken / PDF: everything open, afterwards back as before (the remembered state stays)
window.addEventListener("beforeprint", () => document.querySelectorAll("details.wk:not([open])").forEach(d => { d.dataset.wkpr = "1"; d.open = true; }));
window.addEventListener("afterprint", () => document.querySelectorAll("details.wk[data-wkpr]").forEach(d => { d.open = false; setTimeout(() => { delete d.dataset.wkpr; }, 0); }));
})();
"""

if "/*WKFOLD*/" not in GEH_PAGE:
    GEH_PAGE = GEH_PAGE.replace("</style></head>", WK_CSS + WK_CSS_PRINT + "</style></head>", 1)
    GEH_PAGE = GEH_PAGE.replace('<script type="importmap">', "<script>/*WKFOLD*/" + WK_JS + "</script>\n" + '<script type="importmap">', 1)
