#@ MoveEye – Teil 639wa: Werkstatt «Bauen» (/build, 639w) mit einklappbaren Bereichen – gemeinsamer Baustein wkFold / wkBind (Titel mit Anzahl, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», übersteht das Neuzeichnen durch gRender; beim Drucken / PDF alles offen). Benutzt von 639w (Verkabeln: Tabelle der Verbindungen), 639wd (Hinweis-Kasten oben, Einkauf, Drucken, Montage), 639we (Spezialteile) und 639wf (Platte zusammenstellen).
#@ Thema: gehaeuse, programm
#@ Einstieg: WK_JS (window.wkFold, window.wkBind, window.wkTitle; im Kopf der Seite, vor allen anderen Skripten), WK_CSS;
#@   Programmtext in der ZIP (WK_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_klappen_test.py, werkzeuge/werkstatt_klappen_test.gd, werkzeuge/lange_seiten_klappen_test.py
#@ Entscheide: «Kannst du gewisse Bereiche ein klappbar machen» (Besitzer 14.12.2026 21:47); Drucken «Drucker passt» (22:00), Verkabeln,
#@   Montage «Ja» (22:01–22:02), Einkauf: Gruppen der Liste je einzeln, Gesamt sichtbar (22:40 «Ja»), oberer Hinweis-Kasten (22:03), leeres Feld in Übersicht (22:06); Plan mit Codewort 22:07
#@   (MoveEye und Sim gleich, beim Drucken / PDF alles offen, der Browser merkt sich auf / zu)
# ----------------------------------------------------------------------------
# Auftrag «real-werkstatt-klappen» (Besitzer 14.12.2026): lange Reiter der Werkstatt kürzer – Bereiche einklappen, nichts entfernen.
#   * wkFold(id, titel, offen) -> <details class="wk"> mit <summary> (Titel, Anzahl in Klammern, ▸ / ▾ rechts wie die Karten im Simulator); der Inhalt kommt vom Aufrufer.
#     wkBind(details, id, offen) bindet ein schon vorhandenes <details> (z. B. aus statischem HTML). wkTitle(details, titel) ändert den
#     Titel. Ab Werk gilt «offen» des Aufrufers; einmal angetippt merkt sich der Browser den Zustand pro id (localStorage «mwbau-zu»,
#     {id: true|false}, try/catch) – sofort beim Antippen des Titels (click auf <summary>), nicht erst beim späteren «toggle».
#     Weil jede Liste beim Neuzeichnen (gRender) wieder wkFold ruft, bleibt der Zustand erhalten. «Meine Ansicht» der Bedienleiste
#     (639o / 639r, auf dem Pi pro Benutzer) merkt sich dieselben Klappen (ids wk-…); was sie beim Laden öffnet / schliesst, übernimmt
#     «mwbau-zu» über das toggle-Ereignis (nur solange das Element auf der Seite ist) – so widersprechen sich die beiden nie.
#   * Drucken / PDF: vor dem Drucken öffnet «beforeprint» alle zugeklappten Bereiche, «afterprint» schliesst sie wieder (der gemerkte
#     Zustand bleibt); dazu öffnet @media print den Inhalt auch ohne die Ereignisse (::details-content).
#   * Gleich im Simulator: simulator3d/scripts/werkstatt_klappen.gd (UI.sub_fold, gemerkt in user://werkstatt_klappen.json).
# Hier (nach 639w, vor 639wb–639wf): GEH_PAGE steht schon, die späteren Teile rufen wkFold beim Zeichnen.
# ----------------------------------------------------------------------------
# Programmtext in der ZIP (Muster 639we / 639wf): der Teil steht in EINEM Literal WK_PY – bauen.py legt es in die Zusatz-ZIP (über
# ZD_SHA256 mit signiert), zd_exec führt es hier aus (Zeilennummern wie in dieser Datei). Ohne ZIP fehlt die Seite «Bauen» ohnehin.
WK_PY = r'''
_HX_WK = {
    "Connections": ("Verbindungen", "Connexions", "Connessioni", "Colliaziuns"),
}
hx_register(_HX_WK)
GEH_KEYS = sorted(set(GEH_KEYS) | set(_HX_WK))

WK_CSS = ("details.wk{margin:6px 0;border-top:1px solid var(--line)}details.wk>summary{cursor:pointer;font-weight:600;padding:9px 0;min-height:24px;"
          "list-style:none;display:flex;gap:8px;align-items:baseline}details.wk>summary::-webkit-details-marker{display:none}"
          "details.wk>summary::after{content:'▸';color:var(--mut);flex:0 0 auto;margin-left:auto;padding:0 4px}details.wk[open]>summary::after{content:'▾'}"
          "details.wk>summary>h2,details.wk>summary>h3{margin:0;display:inline}details.wk.wkh{border-top:0;margin:0}"
          "ol.gs li.c6 .tx>b::after{content:' ▸';color:var(--mut);font-weight:400}ol.gs li.c6.cur .tx>b::after{content:' ▾'}"
          "@media screen{ol.gs li.c6:not(.cur) .tx>small{display:none}}"
          "@media print{details.wk>summary::after,ol.gs li.c6 .tx>b::after{content:''}}\n")
WK_CSS_PRINT = "@media print{details.wk::details-content{content-visibility:visible;display:contents}}\n"   # own rule: older browsers drop only this one

WK_JS = r"""
(function () {
const K = "mwbau-zu";
let M = {};
try { M = JSON.parse(localStorage.getItem(K) || "{}") || {}; } catch (e) { M = {}; }
const save = () => { try { localStorage.setItem(K, JSON.stringify(M)); } catch (e) {} };
function wkBind(d, id, offen) {
  d.classList.add("wk"); d.dataset.wk = id;
  d.open = d.dataset.wkseite ? false : Object.prototype.hasOwnProperty.call(M, id) ? !!M[id] : !!offen;   // data-wkseite (31.12.2026): opens as a page, nothing to remember
  // remembered at once on the tap of the title (click on <summary>, also Enter / Space): the «toggle» event comes later, and the
  // list may be drawn anew (gRender) before it - so it would read the old state
  const s = d.querySelector(":scope>summary");
  if (s && !s.dataset.wkon) { s.dataset.wkon = "1"; s.addEventListener("click", () => { if (d.dataset.wkseite) return; M[d.dataset.wk] = !d.open; save(); }); }
  // «Meine Ansicht» (639o / 639r, on the Pi per user) may open / close it too: keep in step (only while it is on the page, not for printing)
  // data-wkq (639wl, 4.96.0): only the tap on the title counts - a search or a jump that opens it (help, settings) is not remembered
  if (!d.dataset.wkon) { d.dataset.wkon = "1";
    d.addEventListener("toggle", () => { if (!d.isConnected || d.dataset.wkpr || d.dataset.wkq || d.dataset.wkseite) return; if (M[d.dataset.wk] !== d.open) { M[d.dataset.wk] = d.open; save(); } }); }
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
window.wkErst = (id, v) => { if (!Object.prototype.hasOwnProperty.call(M, id)) { M[id] = !!v; save(); } };      // the first state of a fold becomes its own memory
// Drucken / PDF: everything open, afterwards back as before (the remembered state stays)
window.addEventListener("beforeprint", () => document.querySelectorAll("details.wk:not([open])").forEach(d => { d.dataset.wkpr = "1"; d.open = true; }));
window.addEventListener("afterprint", () => document.querySelectorAll("details.wk[data-wkpr]").forEach(d => { d.open = false; delete d.dataset.wkpr; }));
})();
"""

if "/*WKFOLD*/" not in GEH_PAGE:
    GEH_PAGE = GEH_PAGE.replace("</style></head>", WK_CSS + WK_CSS_PRINT + "</style></head>", 1)
    GEH_PAGE = GEH_PAGE.replace('<script type="importmap">', "<script>/*WKFOLD*/" + WK_JS + "</script>\n" + '<script type="importmap">', 1)

# the manual (HELP_PAGE 540 + HELP_X): one sentence in the chapter «Bauen» (639w), all 5 languages
_HELP_WKL = {
    "de": "<b>Einklappen:</b> lange Bereiche (z. B. in Einkauf die Gruppen der Liste, in Drucken die Einzeldateien, die Spezialteile und «Platte zusammenstellen», in Verkabeln "
          "die Verbindungen, oben der Hinweis «Vor dem Druck nachmessen») sind zugeklappt – Titel mit ▸ antippen klappt auf, die Zahl in "
          "Klammern sagt, wie viel drin ist. In Montage zeigt jeder Schritt nur den Titel; Antippen klappt ihn auf und zeigt seine Teile im 3D. "
          "Der Browser merkt sich, was offen ist; beim Drucken / PDF ist alles offen.",
    "en": "<b>Folding:</b> long sections (e.g. in Shopping the groups of the list, in Printing the single files, the special parts and «Put together a print plate», in Wiring "
          "the connections, at the top the hint «Measure before printing») are folded – tap the title with ▸ to open it, the number in brackets "
          "tells how much is inside. In Assembly each step shows only its title; tapping opens it and shows its parts in 3D. The browser "
          "remembers what is open; when printing / PDF everything is open.",
    "fr": "<b>Replier :</b> les longues sections (p. ex. dans Achats les groupes de la liste, dans Impression les fichiers seuls, les pièces spéciales et «Composer un plateau», dans "
          "Câblage les connexions, en haut l'indication «Mesurer avant d'imprimer») sont repliées – toucher le titre avec ▸ pour l'ouvrir, le "
          "nombre entre parenthèses indique le contenu. Dans Montage, chaque étape ne montre que son titre ; la toucher l'ouvre et montre ses "
          "pièces en 3D. Le navigateur se souvient de ce qui est ouvert ; à l'impression / en PDF, tout est ouvert.",
    "it": "<b>Comprimere:</b> le sezioni lunghe (p. es. in Acquisti i gruppi della lista, in Stampa i singoli file, i pezzi speciali e «Comporre un piatto», in Cablaggio le "
          "connessioni, in alto l'avviso «Misurare prima di stampare») sono chiuse – toccare il titolo con ▸ per aprirle, il numero tra parentesi "
          "dice quanto contengono. In Montaggio ogni passo mostra solo il titolo; toccandolo si apre e mostra i suoi pezzi in 3D. Il browser "
          "ricorda cosa è aperto; in stampa / PDF è tutto aperto.",
    "rm": "<b>Plegar:</b> secziuns lungas (p. ex. en Cumpras las gruppas da la glista, en Stampar las singulas datotecas, las parts spezialas e «Cumponer ina platta», en Cablar las "
          "colliaziuns, survart l'indicaziun «Mesirar avant che stampar») èn plegadas – tutgar il titel cun ▸ l'avra, il dumber en parantesas "
          "di quant ch'è en. En Muntascha mussa mintga pass mo il titel; tutgar l'avra e mussa sias parts en 3D. Il navigatur sa regorda tge "
          "ch'è avert; cun stampar / PDF è tut avert.",
}


def _help_wkl(doc, lang):
    i = doc.find('<section id="case"')
    if i < 0 or 'id="case-wk"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="case-wk">' + _HELP_WKL[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_wkl = HELP_PAGE.find('<div lang="en">')
if _hp_en_wkl > 0:
    HELP_PAGE = _help_wkl(HELP_PAGE[:_hp_en_wkl], "de") + _help_wkl(HELP_PAGE[_hp_en_wkl:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wkl(HELP_X[_L], _L)
'''
zd_exec(WK_PY and "\n" * 27 + WK_PY, "639wa_werkstatt_klappen.py")   # the first line of WK_PY = line 28: the line numbers are those of this file
