#@ MoveEye – Teil 639we: Unterlagen in der Werkstatt «Bauen» (/build, 639w): Verkabeln oben zwei Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, zoomen / verschieben, × in der gemeinsamen Hülle MWFX), darunter der Hinweis «Offen» (offene Punkte der Verkabelung, 5 Sprachen); Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt Speicherkarte» (Dokument lesbar, ×). Daten aus 639ve. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: gehaeuse, programm
#@ Einstieg: wu_bild() (/build/unterlagen/<id>.jpg), _639we_routes() (in ROUTE_HOOKS), WU_JS (window.wuOpen / WU_API), wu_selftest;
#@   Programmtext in der ZIP (WU_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_unterlagen_test.py, werkzeuge/werkstatt_unterlagen_test.gd, wu_selftest
#@ Entscheide: «Zwei Knöpfe oben im Reiter «Verkabeln»»; «MoveEye und Simulator» (gleiches Aussehen); dazu verknüpft «Pin-Belegung +
#@   Stromlaufplan (Verkabeln)», «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi (Software)», «SSD statt Speicherkarte
#@   (Wartung)» (Besitzer, Fragebogen 13.12.2026 12:07–12:12)
# ----------------------------------------------------------------------------
# Auftrag «real-werkstatt-unterlagen» (Besitzer 13.12.2026). Schon vorhandene Unterlagen, die noch nicht in der Werkstatt verknüpft
# waren, kommen in die passenden Reiter von «Bauen» – dasselbe im Simulator (simulator3d/scripts/werkstatt_unterlagen.gd).
#   * Daten: Teil 639ve (WU_DATEN {meta, doks}, WU_BILDER), erzeugt von werkzeuge/werkstatt_unterlagen.py aus
#     hardware/gehaeuse/Dokumente/Verkabelung/ (die zwei JPG, LIESMICH «OFFEN»), bau.json (verkabelung … «unklar») und
#     docs/Einrichtung_Raspberry_Pi.md / docs/SSD_am_Pi5.md. Ändert sich eine Quelle, bettet bauen.py beim nächsten Bau alles neu
#     ein (bauen.py unterlagen_einbetten, wie ui_gemeinsam_einbetten); bauen.py --pruefen ist rot, wenn 639ve nicht passt.
#   * Muster wie die anderen Werkstatt-Daten (639vb: [sha256, Grösse, Daten] als Literal auf oberster Ebene, ausgeliefert über eine
#     Route unter /build/): /build/unterlagen/<id>.jpg liefert die JPG-Bytes (Cache mit der SHA-256 in der Adresse).
#   * Seite: GEH_PAGE wird beim Laden ergänzt (wie 639wc / 639wd): Knöpfe in den Reitern Verkabeln / Software / Wartung, der Kasten
#     «Offen» unter den Knöpfen in Verkabeln, die Ansicht #wu-view am Ende von <main>. Öffnen = MWFX.level(#wu-view, …): steht die
#     Seite im Fenster von «Mehr», wird es eine Ebene dieses Fensters (× = zurück zu Bauen), sonst wird #wu-view selbst das Fenster
#     (Symbol + Titel oben links, rundes × oben rechts; Stil nach «Unterseiten»). Keine eigene Hülle.
#   * Bild: ab Werk so breit wie das Fenster (oben), ziehen = verschieben, zwei Finger / Rad = zoomen, Doppeltipp = 2,5× bzw. zurück,
#     Knöpfe − / + / Einpassen. Dokument: HTML aus Markdown (werkzeuge/werkstatt_unterlagen.py, alles escaped); die Dokumente gibt es
#     nur auf Deutsch – in den anderen Sprachen steht ein Hinweis darüber.
#   * «Einrichtung Raspberry Pi» steht im Reiter Software (Wahl des Besitzers «(Software)»; dort stehen schon die Schritte zum
#     Aufsetzen des Pi), «SSD statt Speicherkarte» in Wartung.
#   * Offline-Datei (werkzeuge/werkstatt_html.py, file://): kein Pi und keine Hülle – die Knöpfe sind dort ausgeblendet, der Kasten
#     «Offen» bleibt. Desktop-Fenster: «Bauen» öffnet dieselbe Webseite (639w) – nichts Eigenes nötig.
# Hier (nach 639wd) weil GEH_PAGE, GEH_KEYS (639w / 639wc) und die Daten 639ve vorher kommen.
# ----------------------------------------------------------------------------

# Programmtext in der ZIP (Muster 639wc / 639wd): ab Zeile 38 steht der Teil in EINEM Literal WU_PY - bauen.py legt es in die
# Zusatz-ZIP (über ZD_SHA256 mit signiert), zd_exec führt es hier aus (Zeilennummern wie in dieser Datei). Keine Start-, Schutz-,
# Alarm-, Update- oder Reparatur-Funktion: ohne ZIP fehlen die Knöpfe einfach (wie die ganze Seite «Bauen»).
WU_PY = r'''
# the texts (only the page «Bauen» uses them: in the literal too)
_HX_WU = {
    "Pin assignment (Pi 5)": ("Pin-Belegung (Pi 5)", "Brochage (Pi 5)", "Piedinatura (Pi 5)", "Occupaziun dals pins (Pi 5)"),
    "Circuit diagram": ("Stromlaufplan", "Schéma électrique", "Schema elettrico", "Schema electric"),
    "Setting up the Raspberry Pi": ("Einrichtung Raspberry Pi", "Installation du Raspberry Pi", "Configurazione del Raspberry Pi",
                                    "Installaziun dal Raspberry Pi"),
    "SSD instead of memory card": ("SSD statt Speicherkarte", "SSD au lieu de la carte mémoire", "SSD invece della scheda di memoria",
                                   "SSD empè da la carta da memoria"),
    "Still open": ("Offen", "En suspens", "In sospeso", "Anc avert"),
    "Not yet clarified – check before soldering:": ("Noch nicht geklärt – vor dem Löten prüfen:", "Pas encore clarifié – à vérifier avant de souder :",
                                                    "Non ancora chiarito – verificare prima di saldare:", "Anc betg sclerì – controllar avant che lotar:"),
    "This document is only available in German.": ("Dieses Dokument gibt es nur auf Deutsch.", "Ce document n'existe qu'en allemand.",
                                                   "Questo documento è disponibile solo in tedesco.", "Quest document è mo disponibel per tudestg."),
    "Drag = move · two fingers / wheel = zoom · double tap = zoom": (
        "Ziehen = verschieben · zwei Finger / Rad = zoomen · Doppeltipp = Zoom", "Glisser = déplacer · deux doigts / molette = zoom · double tap = zoom",
        "Trascina = sposta · due dita / rotella = zoom · doppio tocco = zoom", "Trair = spustar · dus dets / rodella = zoom · tip dubel = zoom"),
    "Zoom in": ("Vergrössern", "Agrandir", "Ingrandisci", "Engrondir"),
    "Zoom out": ("Verkleinern", "Réduire", "Riduci", "Empitschnir"),
    "Fit": ("Einpassen", "Ajuster", "Adatta", "Adattar"),
}
hx_register(_HX_WU)
GEH_KEYS = sorted(set(GEH_KEYS) | set(_HX_WU))           # German texts of the page (I18N.de, 639w geh_page)

WU_CSS = (".wu-bar{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 10px}.wu-bar button{min-height:40px}"
          "html.wu-off .wu-bar{display:none}"
          ".wu-offen{border-left:4px solid #b8860b;background:color-mix(in srgb,#b8860b 10%,var(--panel));border-radius:8px;padding:8px 10px;margin:0 0 10px}"
          ".wu-offen b{display:block;margin-bottom:2px}.wu-offen ul{margin:6px 0 0;padding-left:18px}.wu-offen li{margin:3px 0;font-size:13px}"
          ".wu-offen li small{display:block;color:var(--mut);font-size:12px}"
          "#wu-view{padding-bottom:10px}#wu-view[hidden]{display:none}"
          "#wu-zoom{position:relative;overflow:hidden;touch-action:none;height:calc(100dvh - 170px);min-height:260px;border-radius:12px;"
          "background:#fff;border:1px solid var(--line);cursor:grab;user-select:none;-webkit-user-select:none}"
          "#wu-zoom.drag{cursor:grabbing}#wu-img{position:absolute;left:0;top:0;width:100%;height:auto;transform-origin:0 0;max-width:none;"
          "pointer-events:none;-webkit-user-drag:none}"
          "#wu-ctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 0}#wu-ctl button{min-width:44px;min-height:40px}"
          "#wu-ctl .mut{font-size:12px;flex:1 1 200px}"
          "#wu-doc{font-size:14px;line-height:1.5;overflow-wrap:anywhere}#wu-doc h2{font-size:18px;margin:4px 0 10px}#wu-doc h3{font-size:15px;margin:16px 0 6px}"
          "#wu-doc pre.cmd{white-space:pre;overflow-x:auto}#wu-doc code{font-size:12px;background:color-mix(in srgb,var(--line) 60%,transparent);"
          "border-radius:4px;padding:0 3px}#wu-doc pre code{background:none}#wu-doc ol,#wu-doc ul{padding-left:22px}#wu-doc li{margin:3px 0}"
          "#wu-doc table.gb{margin:6px 0}#wu-note{border-left:4px solid var(--acc);padding:4px 10px;margin:0 0 10px;font-size:13px}\n")


def _wu_knopf(i):
    """one button in a tab of «Bauen» (symbol + text of 639ve)"""
    m = WU_DATEN["meta"]["bilder"].get(i) or WU_DATEN["meta"]["doks"].get(i)
    en = m["titel"]["en"]
    return ('<button type="button" id="wu-b-%s" data-wu="%s" onclick="wuOpen(\'%s\')">%s <span data-i18n="%s">%s</span></button>'
            % (i, i, i, m["ic"], en, en))


def _wu_bar(reiter):
    ids = [k for k, v in list(WU_DATEN["meta"]["bilder"].items()) + list(WU_DATEN["meta"]["doks"].items()) if v["reiter"] == reiter]
    return '<div class="wu-bar noprint" id="wu-bar-%s">%s</div>' % (reiter, "".join(_wu_knopf(i) for i in ids)) if ids else ""


WU_OFFEN_HTML = ('<div class="wu-offen" id="wu-offen"><b>⚠ <span data-i18n="Still open">Still open</span></b>'
                 '<div class="mut" data-i18n="Not yet clarified – check before soldering:">Not yet clarified – check before soldering:</div>'
                 '<ul id="wu-offen-l"></ul></div>')
WU_VIEW_HTML = ('<div id="wu-view" hidden><div id="wu-note" class="mut" hidden data-i18n="This document is only available in German.">This document is only '
                'available in German.</div><div id="wu-zoom" hidden><img id="wu-img" alt="" draggable="false"></div>'
                '<div id="wu-ctl" class="noprint" hidden><button type="button" class="sec" id="wu-zo" onclick="WU_API.zoom(1/1.4)" title="Zoom out" aria-label="Zoom out">−</button>'
                '<button type="button" class="sec" id="wu-zi" onclick="WU_API.zoom(1.4)" title="Zoom in" aria-label="Zoom in">+</button>'
                '<button type="button" class="sec" id="wu-fit" onclick="WU_API.fit()" data-i18n="Fit">Fit</button>'
                '<span class="mut" data-i18n="Drag = move · two fingers / wheel = zoom · double tap = zoom">Drag = move · two fingers / wheel = zoom · '
                'double tap = zoom</span></div><article id="wu-doc" hidden></article></div>\n')

# the operation (classic script at the end; it knows t, gx, gL of the page script 639w)
WU_JS = r"""
(function () {
const WU = /*WUDATA*/null; if (!WU) return;
const $ = id => document.getElementById(id);
const tt = k => (typeof t === "function" ? t(k) : k);
const X = v => (typeof gx === "function" ? gx(v) : (v && (v.de || v.en)) || "");
const lang = () => (typeof gL === "function" ? gL() : "de");
const view = $("wu-view"), zb = $("wu-zoom"), img = $("wu-img"), doc = $("wu-doc"), ctl = $("wu-ctl"), note = $("wu-note");
if (!view || !zb) return;
if (window.MW_OFFLINE) document.documentElement.classList.add("wu-off");      // offline file: no Pi, no shell - no buttons
// the box «Offen» in Verkabeln: the open points (texts of bau.json «unklar», 5 languages)
(function () { const ul = $("wu-offen-l"); if (!ul) return; ul.textContent = "";
  (WU.offen || []).forEach(o => { const li = document.createElement("li"); li.dataset.id = o.id; li.append(X(o.text));
    const s = document.createElement("small"); s.textContent = X(o.pins); li.appendChild(s); ul.appendChild(li); }); })();
let lvl = null, cur = "", Z = {s: 1, x: 0, y: 0, min: 1}, P = new Map(), pin = null, tap = {t: 0, x: 0, y: 0}, moved = 0;
const meta = id => (WU.bilder || {})[id] || (WU.doks || {})[id] || null;
function ratio() { const b = (WU.bilder || {})[cur]; return b && b.w ? b.h / b.w : (img.naturalWidth ? img.naturalHeight / img.naturalWidth : 1); }
function clamp() {
  const cw = zb.clientWidth, ch = zb.clientHeight, iw = cw * Z.s, ih = iw * ratio();
  Z.x = iw <= cw ? (cw - iw) / 2 : Math.min(0, Math.max(cw - iw, Z.x));
  Z.y = ih <= ch ? (ch - ih) / 2 : Math.min(0, Math.max(ch - ih, Z.y));
}
function paint() { clamp(); img.style.transform = "translate(" + Z.x + "px," + Z.y + "px) scale(" + Z.s + ")"; }
function minS() { const cw = zb.clientWidth || 1, ch = zb.clientHeight || 1; return Math.min(1, ch / (cw * ratio())); }
function zoomAt(f, px, py) {
  Z.min = minS(); const s2 = Math.min(8, Math.max(Z.min, Z.s * f)), k = s2 / Z.s;
  Z.x = px - (px - Z.x) * k; Z.y = py - (py - Z.y) * k; Z.s = s2; paint();
}
function start() { Z.min = minS(); Z.s = 1; Z.x = 0; Z.y = 0; paint(); }        // as wide as the window, from the top
function fit() { Z.min = minS(); Z.s = Z.min; Z.x = 0; Z.y = 0; paint(); }       // the whole picture
const pos = e => { const r = zb.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
zb.addEventListener("pointerdown", e => { try { zb.setPointerCapture(e.pointerId); } catch (_) {} P.set(e.pointerId, pos(e)); moved = 0; pin = null; zb.classList.add("drag"); });
zb.addEventListener("pointermove", e => {
  if (!P.has(e.pointerId)) return; const p = pos(e), o = P.get(e.pointerId);
  if (P.size === 1) { Z.x += p[0] - o[0]; Z.y += p[1] - o[1]; moved += Math.abs(p[0] - o[0]) + Math.abs(p[1] - o[1]); P.set(e.pointerId, p); paint(); return; }
  P.set(e.pointerId, p); const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  if (pin && pin.d > 0) { zoomAt(d / pin.d, m[0], m[1]); Z.x += m[0] - pin.m[0]; Z.y += m[1] - pin.m[1]; paint(); }
  pin = {d, m}; moved += 99;
});
const up = e => { if (!P.has(e.pointerId)) return; const p = P.get(e.pointerId); P.delete(e.pointerId); if (P.size < 2) pin = null;
  if (!P.size) zb.classList.remove("drag");
  if (e.type === "pointerup" && !P.size && moved < 12) {                  // double tap: 2.5× at the finger, or back
    const now = Date.now();
    if (now - tap.t < 350 && Math.abs(p[0] - tap.x) < 30 && Math.abs(p[1] - tap.y) < 30) { tap.t = 0; if (Z.s > 1.6) start(); else zoomAt(2.5 / Z.s, p[0], p[1]); }
    else tap = {t: now, x: p[0], y: p[1]};
  } };
["pointerup", "pointercancel", "lostpointercapture"].forEach(n => zb.addEventListener(n, up));
zb.addEventListener("wheel", e => { e.preventDefault(); const p = pos(e); zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, p[0], p[1]); }, {passive: false});
img.addEventListener("load", () => { if (cur) start(); });
addEventListener("resize", () => { if (cur && !zb.hidden) paint(); });
function open(id) {
  const m = meta(id);
  if (!m || window.MW_OFFLINE || !window.MWFX || !MWFX.level) return false;
  if (cur) close();
  const bild = !!(WU.bilder || {})[id];
  cur = id; view.hidden = false; view.dataset.wu = id;
  zb.hidden = !bild; ctl.hidden = !bild; doc.hidden = bild; note.hidden = bild || lang() === "de";
  if (bild) { img.alt = X(m.titel); const u = "/build/unterlagen/" + id + ".jpg?v=" + String(m.sha256 || "").slice(0, 12);
    if (img.getAttribute("src") !== u) img.src = u; else start(); }
  else doc.innerHTML = (WU.html || {})[id] || "";                        // HTML from werkstatt_unterlagen.py (escaped Markdown)
  const hide = [...document.querySelectorAll("main > *")].filter(e => e !== view);
  lvl = MWFX.level(view, {ic: m.ic, title: X(m.titel), back: () => close(), hide});
  if (!lvl) { view.hidden = true; cur = ""; return false; }
  try { if (!lvl.body) window.scrollTo(0, 0); else view.scrollTop = 0; } catch (_) {}
  if (bild) requestAnimationFrame(() => { if (cur === id && img.complete && img.naturalWidth) start(); });
  return true;
}
function close() {
  if (!cur) return; cur = ""; const l = lvl; lvl = null; view.hidden = true; delete view.dataset.wu;
  if (l) { try { l.close(); } catch (_) {} }
}
window.wuOpen = open;
window.WU_API = {open, close, fit, zoom: f => zoomAt(f, zb.clientWidth / 2, zb.clientHeight / 2), offen: () => (WU.offen || []).map(o => o.id),
  state: () => ({cur, s: Z.s, x: Z.x, y: Z.y, min: Z.min, loaded: !!(img.complete && img.naturalWidth), nat: [img.naturalWidth, img.naturalHeight],
                 shell: !!lvl, doc: cur && !doc.hidden ? doc.textContent.length : 0})};
})();
"""


def _wu_data():
    """the data of the page script: titles, symbols, sizes, open points (WU_DATEN meta) and the documents (WU_DATEN doks, HTML)"""
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return J({"bilder": WU_DATEN["meta"]["bilder"], "doks": WU_DATEN["meta"]["doks"], "offen": WU_DATEN["meta"]["offen"], "html": WU_DATEN["doks"]})


if "#wu-view" not in GEH_PAGE:
    for _a, _b in (('<h2 data-i18n="Wiring">Wiring</h2>', _wu_bar("verkabeln") + WU_OFFEN_HTML),
                   ('<h2 data-i18n="Software">Software</h2>', _wu_bar("software")),
                   ('<h2 data-i18n="What wears out and when to check">What wears out and when to check</h2>', _wu_bar("wartung"))):
        if _a in GEH_PAGE:
            GEH_PAGE = GEH_PAGE.replace(_a, _a + _b, 1)
    GEH_PAGE = GEH_PAGE.replace("</style></head>", WU_CSS + "</style></head>", 1)
    GEH_PAGE = GEH_PAGE.replace("</main>", WU_VIEW_HTML + "</main>", 1)
    GEH_PAGE = GEH_PAGE.replace("</body></html>", "<script>" + WU_JS.replace("/*WUDATA*/null", _wu_data(), 1) + "</script>\n</body></html>", 1)


def wu_bild(i):
    """the bytes of a picture of 639ve (None = unknown id or no data zip)"""
    import base64
    e = WU_BILDER.get(i) if isinstance(WU_BILDER, dict) else None
    if not e or len(e) < 3 or not e[2]:
        return None
    b = base64.b64decode(e[2])
    return b if len(b) == e[1] else None


def _639we_routes(app, reply, body):                      # + 639we: the pictures of «Bauen» → Verkabeln
    from flask import Response

    @app.route("/build/unterlagen/<name>.jpg")
    def wu_bild_(name):
        b_ = wu_bild(name) if re.fullmatch(r"[a-z0-9_]{1,20}", name or "") else None
        return Response(b_, mimetype="image/jpeg", headers={"Cache-Control": "private, max-age=86400"}) if b_ else Response("no", 404)


ROUTE_HOOKS.append(_639we_routes)                         # Phase 2 (P8a): the web routes of this part, in part order (550)


# the manual (HELP_PAGE 540 + HELP_X): one sentence in the chapter «Bauen» (639w), all 5 languages
_HELP_WU = {
    "de": "<b>Unterlagen:</b> in Verkabeln oben «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, mit zwei Fingern zoomen, "
          "ziehen = verschieben, × schliesst), darunter «Offen» mit den noch ungeklärten Punkten; in Software «📘 Einrichtung Raspberry Pi», "
          "in Wartung «💾 SSD statt Speicherkarte».",
    "en": "<b>Documents:</b> in Wiring at the top «📌 Pin assignment (Pi 5)» and «⚡ Circuit diagram» (large picture, zoom with two fingers, "
          "drag = move, × closes), below «Still open» with the points not yet clarified; in Software «📘 Setting up the Raspberry Pi», "
          "in Maintenance «💾 SSD instead of memory card» (documents in German).",
    "fr": "<b>Documents :</b> dans Câblage en haut «📌 Brochage (Pi 5)» et «⚡ Schéma électrique» (grande image, zoom à deux doigts, "
          "glisser = déplacer, × ferme), dessous «En suspens» avec les points pas encore clarifiés ; dans Logiciel «📘 Installation du "
          "Raspberry Pi», dans Entretien «💾 SSD au lieu de la carte mémoire» (documents en allemand).",
    "it": "<b>Documenti:</b> in Cablaggio in alto «📌 Piedinatura (Pi 5)» e «⚡ Schema elettrico» (immagine grande, zoom con due dita, "
          "trascina = sposta, × chiude), sotto «In sospeso» con i punti non ancora chiariti; in Software «📘 Configurazione del Raspberry Pi», "
          "in Manutenzione «💾 SSD invece della scheda di memoria» (documenti in tedesco).",
    "rm": "<b>Documents:</b> en Cablar survart «📌 Occupaziun dals pins (Pi 5)» e «⚡ Schema electric» (maletg grond, zoom cun dus dets, "
          "trair = spustar, × serra), sutvart «Anc avert» cun ils puncts anc betg sclerids; en Software «📘 Installaziun dal Raspberry Pi», "
          "en Mantegniment «💾 SSD empè da la carta da memoria» (documents per tudestg).",
}


def _help_wu(doc, lang):
    i = doc.find('<section id="case"')
    if i < 0 or 'id="case-wu"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="case-wu">' + _HELP_WU[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_wu = HELP_PAGE.find('<div lang="en">')
if _hp_en_wu > 0:
    HELP_PAGE = _help_wu(HELP_PAGE[:_hp_en_wu], "de") + _help_wu(HELP_PAGE[_hp_en_wu:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wu(HELP_X[_L], _L)


def wu_selftest():
    import hashlib
    for i, e in WU_BILDER.items():
        b = wu_bild(i)
        assert b and b[:3] == b"\xff\xd8\xff" and hashlib.sha256(b).hexdigest() == e[0] == WU_DATEN["meta"]["bilder"][i]["sha256"], ("picture", i)
    assert {"pinout", "strom"} <= set(WU_BILDER) and {"einrichtung", "ssd"} <= set(WU_DATEN["doks"]), "documents of 639ve"
    assert all(WU_DATEN["doks"][k] and "<script" not in WU_DATEN["doks"][k].lower() for k in WU_DATEN["doks"]), "documents: HTML without scripts"
    assert WU_DATEN["meta"]["offen"] and all(all(o["text"].get(L_) for L_ in ("de", "en", "fr", "it", "rm")) for o in WU_DATEN["meta"]["offen"]), "open points: 5 languages"
    for k_ in _HX_WU:
        assert DE.get(k_) and all(TRX[L_].get(k_) for L_ in ("fr", "it", "rm")), k_
    html = geh_page()
    for x in ('id="wu-b-pinout"', 'id="wu-b-strom"', 'id="wu-b-einrichtung"', 'id="wu-b-ssd"', 'id="wu-offen"', 'id="wu-view"', "MWFX.level(view"):
        assert x in html, x
    assert html.index('id="wu-b-pinout"') < html.index('id="wu-offen"') < html.index('id="plan"'), "Verkabeln: buttons on top, then «Offen»"
    assert html.index('id="p-software"') < html.index('id="wu-b-einrichtung"') < html.index('id="p-inbetrieb"'), "Software: Einrichtung"
    assert html.index('id="p-wartung"') < html.index('id="wu-b-ssd"'), "Wartung: SSD"
    assert "/*WUDATA*/" not in html, "placeholder"
    assert 'id="case-wu"' in HELP_PAGE and all('id="case-wu"' in HELP_X.get(L_, 'id="case-wu"') for L_ in ("fr", "it", "rm")), "manual"
    src = os.path.dirname(os.path.abspath(__file__))
    if os.path.isfile(os.path.join(src, "werkzeuge", "werkstatt_unterlagen.py")):   # in the repository: 639ve = the sources (warning only)
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(src, "werkzeuge", "werkstatt_unterlagen.py"), "--pruefen"], capture_output=True, text=True, cwd=src)
        if r.returncode != 0:
            return "WARNING – Build documents: 639ve does not fit the sources – werkzeuge/werkstatt_unterlagen.py (comes with the next MoveEye release)"
    return "Build: documents (%d pictures, %d documents, %d open points of the wiring)" % (len(WU_BILDER), len(WU_DATEN["doks"]), len(WU_DATEN["meta"]["offen"]))


SELFTEST_EXTRA.append(("Build: documents (pin assignment, circuit diagram, setup, SSD)", wu_selftest))
'''
zd_exec(WU_PY and "\n" * 36 + WU_PY, "639we_werkstatt_unterlagen.py")   # the first line of WU_PY = line 38: the line numbers are those of this file
