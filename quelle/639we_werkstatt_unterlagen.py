#@ MoveEye – Teil 639we: Unterlagen in der Werkstatt «Bauen» (/build, 639w): Verkabeln oben zwei Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, zoomen / verschieben, × in der gemeinsamen Hülle MWFX), darunter der Hinweis «Offen» (offene Punkte der Verkabelung, 5 Sprachen); Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt Speicherkarte» (Dokument lesbar, ×); Drucken «🔧 Spezialteile (provisorisch)» (Taster-Führung + Stopfen, Kopf + Seitendeckel SG90, Dreh-Servo-Adapter, K1–K4: STL laden, Platte «Zusatzteile», «entfällt mit der Gehäuse-Beta»). Daten aus 639ve und GEH_BAU «nachruesten». Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: gehaeuse, programm
#@ Einstieg: wu_bild() (/build/unterlagen/<id>.jpg), wu_datei() (/build/nachruesten/<name>.stl), _639we_routes() (in ROUTE_HOOKS),
#@   WU_JS (window.wuOpen / WU_API, #wu-nr), wu_selftest;
#@   Programmtext in der ZIP (WU_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_knoepfe_test.py, werkzeuge/werkstatt_unterlagen_test.py, werkzeuge/werkstatt_unterlagen_test.gd, werkzeuge/werkstatt_klappen_test.py, wu_selftest
#@ Entscheide: «Zwei Knöpfe oben im Reiter «Verkabeln»»; «MoveEye und Simulator» (gleiches Aussehen); dazu verknüpft «Pin-Belegung +
#@   Stromlaufplan (Verkabeln)», «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi (Software)», «SSD statt Speicherkarte
#@   (Wartung)» (Besitzer, Fragebogen 13.12.2026 12:07–12:12); Taster-Teile: «Ich will dieses Teil auch in der Werkstatt verfügbar
#@   haben», «Drucken: als «Nachrüsten (provisorisch)»», «MoveEye und Simulator» (Besitzer 13.12.2026 12:59–13:04); Name ««Spezialteile
#@   (provisorisch)»», Anleitungen «Ja, in fr / it / rm / en» (Besitzer 13.12.2026 14:46–15:12)
#@   Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; Baustein wkFold in 639wa)
#@   5.1.0 (Besitzer 16.12.2026, iPhone: «in der Werkstatt zwei Knöpfe nicht funktionieren»): Knöpfe über einen Klick-Zuhörer statt
#@   onclick, zuerst gebunden (Fehler in «Offen» / «Spezialteile» nehmen ihnen die Funktion nie mehr), lehnt die Hülle ab: eigenes Fenster
#@   mit × (solo), Bild lädt nicht: Hinweis + nochmals versuchen; Grund in WU_API.state().fehler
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
#   * «Spezialteile (provisorisch)» (bis 4.85 «Nachrüsten», Besitzer 13.12.2026; ab 4.86.0 / Gehäuse 6.3.6 mit Kopf + Seitendeckel SG90,
#     Dreh-Servo-Adapter 2,5 mm, K1–K4 aus dem v6-ZIP, Platte «Zusatzteile»; grosse STL von GitHub mit Grösse + SHA-256, wu_datei): eigener Abschnitt #wu-nr am Ende von Drucken (sichtbar mit v6
#     und 5.4: Klasse g6 + nr6), Daten aus bau.json «nachruesten» (GEH_BAU, 5 Sprachen): Hinweis «wird später fest ins Gehäuse
#     übernommen», je Teil Name, Masse, Material, Druck und «⬇ STL laden» (/build/nachruesten/<name>.stl aus WU_DATEIEN, 639ve –
#     der Pi braucht kein Repository), «Dazu braucht es», «Einbau» Schritt für Schritt, Vorschau und Skizze (gleiche Ansicht wie
#     Pin-Belegung). Keine Geometrie des Gehäuses: kommt später fest hinein (hardware/gehaeuse/Dokumente/Gehaeuse_Nachtraege.md).
#   * Offline-Datei (werkzeuge/werkstatt_html.py, file://): kein Pi und keine Hülle – die Knöpfe sind dort ausgeblendet, der Kasten
#     «Offen» bleibt. Desktop-Fenster: «Bauen» öffnet dieselbe Webseite (639w) – nichts Eigenes nötig.
# Hier (nach 639wd) weil GEH_PAGE, GEH_KEYS (639w / 639wc) und die Daten 639ve vorher kommen.
# ----------------------------------------------------------------------------

# Programmtext in der ZIP (Muster 639wc / 639wd): ab Zeile 45 steht der Teil in EINEM Literal WU_PY - bauen.py legt es in die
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
    "Download STL": ("STL laden", "Télécharger le STL", "Scarica STL", "Chargiar STL"),
    "Dimensions": ("Masse", "Dimensions", "Dimensioni", "Dimensiuns"),
    "Also needed": ("Dazu braucht es", "Il faut aussi", "Serve anche", "Ultra da quai dovri"),
    "Fitting": ("Einbau", "Montage", "Montaggio", "Muntadi"),
    "Download 3MF": ("3MF laden", "Télécharger le 3MF", "Scarica 3MF", "Chargiar 3MF"),
    "The picture could not be loaded – tap to try again.": ("Das Bild konnte nicht geladen werden – antippen, um es nochmals zu versuchen.",
        "L'image n'a pas pu être chargée – toucher pour réessayer.", "Impossibile caricare l'immagine – tocca per riprovare.",
        "Il maletg n'ha betg pudì vegnir chargià – tutgar per empruvar anc ina giada."),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "This file comes from GitHub the first time – no connection?": ("Diese Datei kommt beim ersten Mal von GitHub – keine Verbindung?",
        "Ce fichier vient de GitHub la première fois – pas de connexion ?", "Questo file arriva da GitHub la prima volta – nessuna connessione?",
        "Questa datoteca vegn l'emprima giada da GitHub – nagina colliaziun?"),
}
hx_register(_HX_WU)
GEH_KEYS = sorted(set(GEH_KEYS) | set(_HX_WU))           # German texts of the page (I18N.de, 639w geh_page)

WU_CSS = (".wu-bar{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 10px;position:relative;z-index:2}"
          ".wu-bar button{min-height:40px;touch-action:manipulation;cursor:pointer;position:relative}"
          "#wu-view.wu-solo{position:fixed;inset:0;z-index:400;overflow:auto;background:var(--bg,#0a0e14);padding:0 12px 12px;box-sizing:border-box}"
          "#wu-solo-bar{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:10px;min-height:56px;margin:0 -12px 10px;padding:"
          "env(safe-area-inset-top,0px) 12px 0;background:inherit;border-bottom:1px solid var(--line)}#wu-solo-bar b{flex:1;font-size:17px}"
          "#wu-solo-x{width:44px;height:44px;border-radius:50%;font-size:22px;line-height:1;padding:0}"
          "#wu-err{margin:8px 0;padding:10px;border-radius:8px;border-left:4px solid #c0392b;cursor:pointer}#wu-err[hidden]{display:none}"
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
          "#wu-doc table.gb{margin:6px 0}#wu-note{border-left:4px solid var(--acc);padding:4px 10px;margin:0 0 10px;font-size:13px}"
          "#p-drucken>.g6.nr6{display:block}.nr6[hidden]{display:none!important}#wu-nr{border-left:4px solid #b8860b}"
          "#wu-nr .nrh{border-left:0;background:color-mix(in srgb,#b8860b 10%,var(--panel));border-radius:8px;padding:8px 10px;margin:6px 0 10px;font-size:13px}"
          "#wu-nr .nrg{margin:12px 0 4px;font-weight:700;font-size:14px}#wu-nr .nrb{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-start;margin:8px 0}"
          "#wu-nr .nrb img{width:min(260px,100%);border-radius:10px;border:1px solid var(--line);background:#fff;cursor:zoom-in}"
          "#wu-nr ol,#wu-nr ul{padding-left:20px;margin:4px 0}#wu-nr li{margin:3px 0;font-size:13px}#wu-nr a.big{display:inline-block;padding:7px 12px;"
          "border-radius:10px;background:var(--acc);color:#fff;text-decoration:none;font-weight:600;white-space:nowrap}"
          "#wu-nr .nrd2{display:none;margin-top:4px}@media (max-width:640px){#wu-nr .nrd{display:none}#wu-nr .nrd2{display:block}}"
          "#wu-nr .nre{font-size:12px;color:#b8860b;margin-top:3px}#wu-nr .nrp{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin:0 0 10px;"
          "display:flex;flex-direction:column;gap:6px;align-items:flex-start}\n")


def _wu_knopf(i):
    """one button in a tab of «Bauen» (symbol + text of 639ve)"""
    m = WU_DATEN["meta"]["bilder"].get(i) or WU_DATEN["meta"]["doks"].get(i)
    en = m["titel"]["en"]
    return ('<button type="button" id="wu-b-%s" data-wu="%s">%s <span data-i18n="%s">%s</span></button>'
            % (i, i, m["ic"], en, en))


def _wu_bar(reiter):
    ids = [k for k, v in list(WU_DATEN["meta"]["bilder"].items()) + list(WU_DATEN["meta"]["doks"].items()) if v["reiter"] == reiter]
    return '<div class="wu-bar noprint" id="wu-bar-%s">%s</div>' % (reiter, "".join(_wu_knopf(i) for i in ids)) if ids else ""


WU_OFFEN_HTML = ('<div class="wu-offen" id="wu-offen"><b>⚠ <span data-i18n="Still open">Still open</span></b>'
                 '<div class="mut" data-i18n="Not yet clarified – check before soldering:">Not yet clarified – check before soldering:</div>'
                 '<ul id="wu-offen-l"></ul></div>')
WU_VIEW_HTML = ('<div id="wu-view" hidden><div id="wu-note" class="mut" hidden data-i18n="This document is only available in German.">This document is only '
                'available in German.</div><div id="wu-err" hidden role="button" data-i18n="The picture could not be loaded – tap to try again.">The picture could not be loaded – tap to try again.</div><div id="wu-zoom" hidden><img id="wu-img" alt="" draggable="false"></div>'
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
// 5.1.0 (Besitzer 16.12.2026: «zwei Knöpfe nicht funktionieren», iPhone): the buttons are bound FIRST and the boxes below are built in
// try - an error there (data, browser) can never leave the buttons without function again; why the last open failed: WU_API.state().fehler
let FEHLER = "";
const wuErr = (w, e) => { FEHLER = w + ": " + (e && e.message || e); try { console.error("639we " + FEHLER); } catch (_) {} };
document.addEventListener("click", e => {                                     // every button with data-wu (Verkabeln, Software, Wartung, Spezialteile)
  const b = e.target && e.target.closest && e.target.closest("button[data-wu]"); if (!b || b.disabled) return;
  e.preventDefault(); open(b.dataset.wu);
});
// the box «Offen» in Verkabeln: the open points (texts of bau.json «unklar», 5 languages)
try { (function () { const ul = $("wu-offen-l"); if (!ul) return; ul.textContent = "";
  (WU.offen || []).forEach(o => { const li = document.createElement("li"); li.dataset.id = o.id; li.append(X(o.text));
    const s = document.createElement("small"); s.textContent = X(o.pins); li.appendChild(s); ul.appendChild(li); }); })(); } catch (e) { wuErr("offen", e); }
// «Spezialteile (provisorisch)» in Drucken (bau.json «nachruesten», GB of 639w; bis 4.85 «Nachrüsten»)
try { (function () { const box = $("wu-nr"), N = (typeof GB !== "undefined" && GB && GB.nachruesten) || null; if (!box || !N) return;
  const E = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  box.textContent = ""; box.hidden = false;
  box.appendChild(E("h2", "", X(N.titel))); box.appendChild(E("div", "nrh", "⚠ " + X(N.hinweis)));
  const PL = N.platte || null, PF = PL && (WU.dateien || {})[PL.datei];
  if (PL && PF && !window.MW_OFFLINE) {                                  // the plate «Zusatzteile» (X2D) with all special parts
    const pb = E("div", "nrp"); pb.append(E("b", "", "🖨 " + X(PL.titel)), E("div", "mut", X(PL.text)));
    const a = E("a", "big", "⬇ " + tt("Download 3MF")); a.href = "/build/nachruesten/" + PL.datei; a.setAttribute("download", PL.datei); a.id = "wu-nr-platte"; pb.appendChild(a);
    box.appendChild(pb); }
  // real-werkstatt-klappen (Besitzer 14.12.2026 22:00): heading, ⚠ hint and plate stay open; each group folded on its own (wkFold, 639wa)
  (N.gruppen || []).forEach((g, gi) => {
    const fo = window.wkFold ? wkFold("wu-nr-" + (g.id || gi), X(g.titel) + " (" + (g.teile || []).length + ")", false) : null;
    if (fo) { fo.classList.add("nrf"); box.appendChild(fo); } else box.appendChild(E("div", "nrg", X(g.titel)));
    const bx = fo || box;
    bx.appendChild(E("div", "mut", X(g.text)));
    const bb = E("div", "nrb noprint");
    (g.bilder || []).forEach((b, i) => { if (!(WU.bilder || {})[b.id]) return;
      if (i === 0) { const im = E("img"); im.src = "/build/unterlagen/" + b.id + ".jpg?v=" + String(WU.bilder[b.id].sha256).slice(0, 12); im.alt = X(b.titel);
        im.loading = "lazy"; im.id = "wu-nr-img-" + b.id; im.onclick = () => open(b.id); if (!window.MW_OFFLINE) bb.appendChild(im); }
      const k = E("button", "sec", (b.ic || "") + " " + X(b.titel)); k.type = "button"; k.id = "wu-b-" + b.id; k.dataset.wu = b.id;
      if (!window.MW_OFFLINE) bb.appendChild(k); });
    if (bb.childNodes.length) bx.appendChild(bb);
    const tb = E("table", "gb"), hr = E("tr"); [tt("Part"), tt("Material"), tt("Printing"), ""].forEach((h, i) => hr.appendChild(E("th", i === 2 ? "nrd" : "", h))); tb.appendChild(hr);
    (g.teile || []).forEach(p => { const tr = E("tr"), c1 = E("td"); c1.append(E("b", "", X(p.name)), E("div", "mut", X(p.masse) + " · " + (p.stueck || 1) + " ×"), E("div", "mut nrd2", X(p.druck)));
      if (N.entfaellt) c1.appendChild(E("div", "nre", "⏳ " + X(N.entfaellt)));
      const c4 = E("td", "r"), v6 = p.quelle === "v6", f = v6 || (WU.dateien || {})[p.datei];
      if (f && !window.MW_OFFLINE) { const a = E("a", "big", "⬇ " + tt("Download STL")); a.href = v6 ? "/build/v6beta/datei/" + p.datei : "/build/nachruesten/" + p.datei;
        a.setAttribute("download", p.datei.split("/").pop()); a.dataset.datei = p.datei; c4.appendChild(a); }
      tr.append(c1, E("td", "q", X(p.material)), E("td", "n nrd", X(p.druck)), c4); tb.appendChild(tr); });
    bx.appendChild(tb);
    if ((g.material || []).length) { bx.appendChild(E("div", "nrg", tt("Also needed"))); const ul = E("ul"); g.material.forEach(m => ul.appendChild(E("li", "", X(m)))); bx.appendChild(ul); }
    if ((g.schritte || []).length) { bx.appendChild(E("div", "nrg", tt("Fitting"))); const ol = E("ol"); g.schritte.forEach(s => ol.appendChild(E("li", "", X(s)))); bx.appendChild(ol); }
  }); })(); } catch (e) { wuErr("spezialteile", e); }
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
const err = $("wu-err");
img.addEventListener("load", () => { if (err) err.hidden = true; if (cur) start(); });
img.addEventListener("error", () => { if (!cur || !err) return; FEHLER = "bild: " + cur; err.hidden = false; });   // never an empty white box without a word
if (err) err.addEventListener("click", () => { if (!cur) return; err.hidden = true; const u = img.getAttribute("src") || ""; img.src = u.replace(/&r=\d+$/, "") + "&r=" + Date.now(); });
addEventListener("resize", () => { if (cur && !zb.hidden) paint(); });
function open(id) {
  const m = meta(id);
  if (!m || window.MW_OFFLINE) return false;
  if (cur) close();
  const bild = !!(WU.bilder || {})[id];
  cur = id; view.hidden = false; view.dataset.wu = id;
  const H = (WU.html || {})[id] || {};                                    // documents: de + translations (fr / it / rm / en, 4.86.0)
  zb.hidden = !bild; ctl.hidden = !bild; doc.hidden = bild; note.hidden = bild || lang() === "de" || !!H[lang()];
  if (bild) { img.alt = X(m.titel); const u = "/build/unterlagen/" + id + ".jpg?v=" + String(m.sha256 || "").slice(0, 12);
    if (img.getAttribute("src") !== u) img.src = u; else start(); }
  else doc.innerHTML = H[lang()] || H.de || "";                          // HTML from werkstatt_unterlagen.py (escaped Markdown)
  if (err) err.hidden = true;
  const hide = [...document.querySelectorAll("main > *")].filter(e => e !== view);
  try { lvl = window.MWFX && MWFX.level ? MWFX.level(view, {ic: m.ic, title: X(m.titel), back: () => close(), hide}) : null; } catch (e) { lvl = null; wuErr("huelle", e); }
  if (!lvl) lvl = solo(m);                                                // 5.1.0: the shell refused - an own window with ×, never «nothing happens»
  try { if (lvl.solo || lvl.body) view.scrollTop = 0; else window.scrollTo(0, 0); } catch (_) {}
  if (bild) requestAnimationFrame(() => { if (cur === id && img.complete && img.naturalWidth) start(); });
  return true;
}
function solo(m) {                                                        // the fallback: #wu-view itself on top, title row + round ×
  if (!window.MWFX || !MWFX.level) FEHLER = FEHLER || "huelle: keine";
  let bar = $("wu-solo-bar");
  if (!bar) { bar = document.createElement("div"); bar.id = "wu-solo-bar";
    const i = document.createElement("i"), b = document.createElement("b"), x = document.createElement("button");
    i.setAttribute("aria-hidden", "true"); x.type = "button"; x.id = "wu-solo-x"; x.className = "sec"; x.textContent = "×";
    x.setAttribute("aria-label", tt("Close")); x.title = tt("Close"); x.addEventListener("click", () => close());
    bar.append(i, b, x); view.prepend(bar); }
  bar.hidden = false; bar.children[0].textContent = m.ic || ""; bar.children[1].textContent = X(m.titel);
  view.classList.add("wu-solo"); document.documentElement.style.overflow = "hidden";
  return {solo: true, close: () => { bar.hidden = true; view.classList.remove("wu-solo"); document.documentElement.style.overflow = ""; }};
}
addEventListener("keydown", e => { if (e.key === "Escape" && lvl && lvl.solo) close(); });
function close() {
  if (!cur) return; cur = ""; const l = lvl; lvl = null; view.hidden = true; delete view.dataset.wu; if (err) err.hidden = true;
  if (l) { try { l.close(); } catch (_) {} }
}
window.wuOpen = open;
window.WU_API = {open, close, fit, zoom: f => zoomAt(f, zb.clientWidth / 2, zb.clientHeight / 2), offen: () => (WU.offen || []).map(o => o.id), dateien: () => Object.keys(WU.dateien || {}),
  state: () => ({cur, s: Z.s, x: Z.x, y: Z.y, min: Z.min, loaded: !!(img.complete && img.naturalWidth), nat: [img.naturalWidth, img.naturalHeight],
                 shell: !!lvl && !lvl.solo, solo: !!(lvl && lvl.solo), fehler: FEHLER, doc: cur && !doc.hidden ? doc.textContent.length : 0})};
})();
"""


def _wu_data():
    """the data of the page script: titles, symbols, sizes, open points (WU_DATEN meta) and the documents (WU_DATEN doks, HTML)"""
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return J({"bilder": WU_DATEN["meta"]["bilder"], "doks": WU_DATEN["meta"]["doks"], "offen": WU_DATEN["meta"]["offen"], "html": WU_DATEN["doks"],
              "dateien": WU_DATEN["meta"].get("dateien", {})})


if "#wu-view" not in GEH_PAGE:
    for _a, _b in (('<h2 data-i18n="Wiring">Wiring</h2>', _wu_bar("verkabeln") + WU_OFFEN_HTML),
                   ('<h2 data-i18n="Software">Software</h2>', _wu_bar("software")),
                   ('<h2 data-i18n="What wears out and when to check">What wears out and when to check</h2>', _wu_bar("wartung")),
                   ('<div class="gc trs" id="g-trans" hidden></div>', '<div class="gc g6 nr6" id="wu-nr" hidden></div>')):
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


WU_RAW = {"url": "https://raw.githubusercontent.com/DonElektro/MotionWatch/main/"}   # tests: a local server (the pins stay)
_WU_DL_LOCK = threading.Lock()


def wu_datei(name, timeout=60):
    """the bytes of a file of «Spezialteile» (STL, plate 3MF) or None: small ones are in 639ve (WU_DATEIEN), big ones (Kopf SG90 …)
    come like the print files: the repository, else the cache, else once from GitHub – only with exactly the size + SHA-256 of 639ve
    (inside the signed data); another file is thrown away (4.86.0, Besitzer: «STL im Repository, Abruf wie Druckdateien»)"""
    import base64
    import hashlib
    e = WU_DATEIEN.get(name) if isinstance(WU_DATEIEN, dict) else None
    if e and len(e) >= 3 and e[2]:
        b = base64.b64decode(e[2])
        return b if len(b) == e[1] else None
    m = ((WU_DATEN.get("meta") or {}).get("dateien") or {}).get(name) if isinstance(WU_DATEN, dict) else None
    if not m or not m.get("abruf"):
        return None
    ok = lambda b_: b_ is not None and len(b_) == m["groesse"] and hashlib.sha256(b_).hexdigest() == m["sha256"]
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), *m["quelle"].split("/"))
    for p_ in (here, os.path.join(geh_cache_dir(), "spezialteile", name)):
        try:
            with open(p_, "rb") as f_:
                b_ = f_.read()
            if ok(b_):
                return b_
        except OSError:
            pass
    from urllib.parse import quote
    with _WU_DL_LOCK:
        try:
            with urllib.request.urlopen(_upd_request(WU_RAW["url"] + quote(m["quelle"])), timeout=timeout) as r:
                b_ = r.read(m["groesse"] + 1)
        except Exception as ex:
            log_event("sys", "Spezialteile: %s not fetched (%s)" % (name, ex))
            return None
        if not ok(b_):
            log_event("sys", "Spezialteile: %s from GitHub does not fit the pin – thrown away" % name)
            return None
        cp = os.path.join(geh_cache_dir(), "spezialteile", name)
        try:
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            with open(cp + ".part", "wb") as f_:
                f_.write(b_)
            os.replace(cp + ".part", cp)
        except OSError:
            pass
        return b_


def _639we_routes(app, reply, body):                      # + 639we: the pictures of «Bauen» → Verkabeln, the STL of «Nachrüsten»
    from flask import Response

    @app.route("/build/nachruesten/<name>")
    def wu_datei_(name):
        if not re.fullmatch(r"[A-Za-z0-9_]{1,60}\.(stl|3mf)", name or ""):
            return Response("no", 404)
        b_ = wu_datei(name)
        if b_ is None:
            known = name in (((WU_DATEN.get("meta") or {}).get("dateien")) or {})
            return Response(tr("This file comes from GitHub the first time – no connection?") if known else "no", 503 if known else 404, mimetype="text/plain")
        fn = name if name.startswith("MoveEye_") else "MoveEye_Spezialteile_" + name
        return Response(b_, mimetype="model/stl" if name.endswith(".stl") else "model/3mf",
                        headers={"Content-Disposition": 'attachment; filename="%s"' % fn, "Cache-Control": "private, max-age=86400"})

    @app.route("/build/unterlagen/<name>.jpg")
    def wu_bild_(name):
        b_ = wu_bild(name) if re.fullmatch(r"[a-z0-9_]{1,20}", name or "") else None
        return Response(b_, mimetype="image/jpeg", headers={"Cache-Control": "private, max-age=86400"}) if b_ else Response("no", 404)


ROUTE_HOOKS.append(_639we_routes)                         # Phase 2 (P8a): the web routes of this part, in part order (550)


# the manual (HELP_PAGE 540 + HELP_X): one sentence in the chapter «Bauen» (639w), all 5 languages
_HELP_WU = {
    "de": "<b>Unterlagen:</b> in Verkabeln oben «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, mit zwei Fingern zoomen, "
          "ziehen = verschieben, × schliesst), darunter «Offen» mit den noch ungeklärten Punkten; in Software «📘 Einrichtung Raspberry Pi», "
          "in Wartung «💾 SSD statt Speicherkarte». In Drucken «🔧 Spezialteile (provisorisch)»: Taster-Führung + Stopfen, Kopf + "
          "Seitendeckel SG90, Dreh-Servo-Adapter 2,5 mm, Klebehalter K1–K4 (STL laden, Druckplatte «Zusatzteile»; entfallen mit der Gehäuse-Beta), "
          "darunter «🧩 Platte zusammenstellen»: Teile anhaken, Menge, «Auf Platte verteilen» = 3MF für den Bambu X2D, «An DruckStudio senden», "
          "wenn DruckStudio auf diesem Rechner läuft. Die Anleitungen «Einrichtung Raspberry Pi» und «SSD» gibt es in allen 5 Sprachen.",
    "en": "<b>Documents:</b> in Wiring at the top «📌 Pin assignment (Pi 5)» and «⚡ Circuit diagram» (large picture, zoom with two fingers, "
          "drag = move, × closes), below «Still open» with the points not yet clarified; in Software «📘 Setting up the Raspberry Pi», "
          "in Maintenance «💾 SSD instead of memory card» In Printing «🔧 Special parts (provisional)»: button guide + plug, head + side cover "
          "SG90, rotary servo adapter 2.5 mm, glue-in holders K1–K4 (download STL, print plate «Extra parts»; dropped with the case beta), below "
          "«🧩 Put together a print plate»: tick parts, quantity, «Spread on plate» = 3MF for the Bambu X2D, «Send to DruckStudio» when DruckStudio "
          "runs on this computer.",
    "fr": "<b>Documents :</b> dans Câblage en haut «📌 Brochage (Pi 5)» et «⚡ Schéma électrique» (grande image, zoom à deux doigts, "
          "glisser = déplacer, × ferme), dessous «En suspens» avec les points pas encore clarifiés ; dans Logiciel «📘 Installation du "
          "Raspberry Pi», dans Entretien «💾 SSD au lieu de la carte mémoire» Dans Impression «🔧 Pièces spéciales (provisoires)» : guide de bouton + bouchon, "
          "tête + couvercle latéral SG90, adaptateur servo 2,5 mm, supports à coller K1–K4 (télécharger le STL, plateau «Pièces supplémentaires» ; "
          "disparaissent avec la bêta du boîtier), dessous «🧩 Composer un plateau» : cocher les pièces, quantité, «Répartir sur le plateau» = 3MF "
          "pour la Bambu X2D, «Envoyer à DruckStudio» si DruckStudio tourne sur cet ordinateur.",
    "it": "<b>Documenti:</b> in Cablaggio in alto «📌 Piedinatura (Pi 5)» e «⚡ Schema elettrico» (immagine grande, zoom con due dita, "
          "trascina = sposta, × chiude), sotto «In sospeso» con i punti non ancora chiariti; in Software «📘 Configurazione del Raspberry Pi», "
          "in Manutenzione «💾 SSD invece della scheda di memoria» In Stampa «🔧 Pezzi speciali (provvisori)»: guida del pulsante + tappo, testa + "
          "coperchio laterale SG90, adattatore servo 2,5 mm, supporti da incollare K1–K4 (scarica STL, piatto «Pezzi aggiuntivi»; spariscono con la "
          "beta della custodia), sotto «🧩 Comporre un piatto»: spuntare i pezzi, quantità, «Distribuire sul piatto» = 3MF per la Bambu X2D, "
          "«Invia a DruckStudio» se DruckStudio gira su questo computer.",
    "rm": "<b>Documents:</b> en Cablar survart «📌 Occupaziun dals pins (Pi 5)» e «⚡ Schema electric» (maletg grond, zoom cun dus dets, "
          "trair = spustar, × serra), sutvart «Anc avert» cun ils puncts anc betg sclerids; en Software «📘 Installaziun dal Raspberry Pi», "
          "en Mantegniment «💾 SSD empè da la carta da memoria» En Stampar «🔧 Parts spezialas (provisoricas)»: guida dal buttun + zaffer, chau + "
          "cuvercle lateral SG90, adapter servo 2,5 mm, tegniders da tschollar K1–K4 (chargiar STL, platta «Parts supplementaras»; crodan davent cun "
          "la beta da la chascha), sutvart «🧩 Cumponer ina platta»: marcar las parts, quantitad, «Distribuir sin la platta» = 3MF per la Bambu X2D, "
          "«Trametter a DruckStudio», sche DruckStudio gira sin quest computer.",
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
    assert all(set(d_) >= {"de", "en", "fr", "it", "rm"} and all(h_ and "<script" not in h_.lower() for h_ in d_.values())
               for d_ in WU_DATEN["doks"].values()), "documents: 5 languages, HTML without scripts"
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
    N = GEH_BAU.get("nachruesten") or {}
    assert N and 'id="wu-nr"' in html and html.index('id="p-drucken"') < html.index('id="wu-nr"') < html.index('id="p-montage"'), "Drucken: «Nachrüsten»"
    for g_ in N.get("gruppen", []):
        for p_ in g_.get("teile", []):
            if p_.get("quelle") == "v6":                    # K1–K4: the files of the v6 ZIP
                assert p_["datei"] in geh6_namen(), ("v6 file", p_["datei"])
                continue
            if (WU_DATEN["meta"]["dateien"].get(p_["datei"]) or {}).get("abruf"):   # big ones: fetched; only the pin here
                assert re.fullmatch(r"[0-9a-f]{64}", WU_DATEN["meta"]["dateien"][p_["datei"]]["sha256"]), ("pin", p_["datei"])
                continue
            b_ = wu_datei(p_["datei"])
            assert b_ and hashlib.sha256(b_).hexdigest() == WU_DATEN["meta"]["dateien"][p_["datei"]]["sha256"], ("STL", p_["datei"])
            assert all(str(p_.get(k_) if isinstance(p_.get(k_), str) else (p_.get(k_) or {}).get(L_, "")).strip()
                       for k_ in ("name", "masse", "material", "druck") for L_ in ("de", "en", "fr", "it", "rm")), ("5 languages", p_["id"])   # (a plain text = the same in every language, e.g. «PETG»)
        assert all(b_["id"] in WU_BILDER for b_ in g_.get("bilder", [])), "pictures of «Nachrüsten»"
    assert 'id="case-wu"' in HELP_PAGE and all('id="case-wu"' in HELP_X.get(L_, 'id="case-wu"') for L_ in ("fr", "it", "rm")), "manual"
    src = os.path.dirname(os.path.abspath(__file__))
    if os.path.isfile(os.path.join(src, "werkzeuge", "werkstatt_unterlagen.py")):   # in the repository: 639ve = the sources (warning only)
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(src, "werkzeuge", "werkstatt_unterlagen.py"), "--pruefen"], capture_output=True, text=True, cwd=src)
        if r.returncode != 0:
            return "WARNING – Build documents: 639ve does not fit the sources – werkzeuge/werkstatt_unterlagen.py (comes with the next MoveEye release)"
    return "Build: documents (%d pictures, %d documents, %d open points of the wiring, %d STL to retrofit)" % (len(WU_BILDER), len(WU_DATEN["doks"]), len(WU_DATEN["meta"]["offen"]), len(WU_DATEIEN))


SELFTEST_EXTRA.append(("Build: documents (pin assignment, circuit diagram, setup, SSD, retrofit)", wu_selftest))
'''
zd_exec(WU_PY and "\n" * 43 + WU_PY, "639we_werkstatt_unterlagen.py")   # the first line of WU_PY = line 45: the line numbers are those of this file
