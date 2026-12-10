#@ MoveEye – Teil 341: Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück-Taste): eine Datei, die direkt im Browser geöffnet wird (Bild, SVG, PDF, Text, Ton, Video, Bildstrom), kommt in einer kleinen Ansicht «‹ Zurück · Name · ⬇»; Fehlerseiten bekommen «‹ Zurück»; Startseite der Gruppe ohne Geschichte. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, programm
#@ Einstieg: way_home(), way_back_kind(), way_back_view()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/schliessen_alle_test.py
#@ Entscheide: Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück-Taste)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (05.12.2026): er nutzt am Handy einen Vollbild-Browser OHNE Zurück-Taste. Eine SVG-Vorschau liess sich
# nicht mehr schliessen. Regel: jede Seite, jedes Fenster und jede Ansicht braucht einen sichtbaren «×» oder «‹ Zurück».
#  - Nur wenn der Browser die Adresse als SEITE öffnet (Kopfzeile «Sec-Fetch-Dest: document»): <img>, <video>, fetch() und
#    <iframe> bekommen wie bisher die Datei selbst. Die Ansicht lädt dieselbe Adresse noch einmal - als <img> / <video> / <iframe>
#    / fetch, also wieder roh. SVG nur als <img> (Skripte im Bild laufen dort nie), Text nur als textContent.
#  - «⬇» = dieselbe Adresse mit «_roh=1» und download; ein Download («attachment») bleibt ein Download (keine Ansicht).
#  - «‹ Zurück»: zurück, wenn es eine Geschichte gibt, sonst die Startseite der Gruppe (way_home: Gast /g/<token>, Spielecke
#    /p/<key>/, Rucksack /tausch, Aufnahmen /recordings, Karte /karte …; angemeldet sonst «/»).
#  - Fehler (404 / 403 / 500 …, nicht 401 = Anmelden) als Seite: Text-Fehler in derselben Ansicht, HTML-Fehler bekommen den
#    «✕ Zurück» von Teil 340 (page_exit_inject).
# Haken: Teil 550 page_exit (läuft nach den Haken der späteren Teile, vor gzip). Test: werkzeuge/schliessen_alle_test.py (dazu schliessen_test.py).
# ----------------------------------------------------------------------------
import urllib.parse
WB_GROUPS = (("/tausch/pack", "/tausch/packlisten"), ("/tausch", "/tausch"), ("/rec/", "/recordings"), ("/timelapse/", "/recordings"),
             ("/karte", "/karte"), ("/wandern", "/wandern"), ("/touren", "/karte"), ("/diary", "/diary"), ("/build", "/build"),
             ("/bau3d/", "/build"), ("/hilfe/", "/help"), ("/refscan", "/refscan"), ("/place", "/place"), ("/api/claude/", "/claude"),
             ("/api/log/", "/log"), ("/api/messages/", "/messages"), ("/api/nacht/", "/nacht"), ("/info", "/info"),
             ("/almanach", "/almanach"), ("/spiele", "/spiele"), ("/nt/", "/nt/"), ("/vorlesen", "/vorlesen"), ("/qr/", "/qr"))
WB_GUEST = ("/g/", "/p/", "/x/", "/k/", "/tv/", "/game/", "/l/", "/na/")
WB_TEXT = ("application/json", "application/javascript", "application/xml", "application/manifest+json", "application/geo+json")


def way_home(path):
    """the start page of the group a page belongs to - where «‹ Zurück» goes when there is no history ("" = none for a guest)"""
    p = path or "/"
    m = re.match(r"^/(g|p|tv|game)/([^/]+)", p)
    if m:
        return "/%s/%s" % (m.group(1), m.group(2)) + ("/" if m.group(1) != "g" else "")
    if p.startswith(WB_GUEST):
        return ""
    for a, h in WB_GROUPS:
        if p.startswith(a):
            return h
    return "/"


def way_back_kind(mimetype, status, cd):
    """what the view shows: img / video / audio / pdf / text / error - or "" (no view: page, download, unknown type)"""
    mt = (mimetype or "").lower()
    if (cd or "").lower().startswith("attachment") or mt == "text/html":
        return ""
    if status >= 400:
        return "error" if status != 401 else ""
    if status not in (200, 206):
        return ""
    if mt.startswith("image/") or mt == "multipart/x-mixed-replace":
        return "img"
    if mt.startswith("video/"):
        return "video"
    if mt.startswith("audio/"):
        return "audio"
    if mt == "application/pdf":
        return "pdf"
    if mt.startswith("text/") or mt in WB_TEXT or mt.endswith("+json"):
        return "text"
    return ""


def way_back_view(path, url, mimetype, status, cd="", msg=""):
    """the HTML of the view for a file / an error opened as a page, or None. url = the address with its query (same origin)"""
    kind = way_back_kind(mimetype, status, cd)
    if not kind or "__FV__" not in FILE_VIEW_HTML:
        return None
    name = ""
    m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)", cd or "")
    if m:
        name = urllib.parse.unquote(m.group(1))
    if not name:
        name = urllib.parse.unquote(path.rstrip("/").rsplit("/", 1)[-1] or "MoveEye")
    raw = url + ("&" if "?" in url else "?") + "_roh=1"
    fv = {"kind": kind, "url": url, "dl": "" if kind == "error" or mimetype == "multipart/x-mixed-replace" else raw,
          "name": name[:120], "home": way_home(path), "status": status, "msg": (msg or "")[:400], "lang": norm_lang(CFG.get("lang"))}
    return FILE_VIEW_HTML.replace("__FV__", json.dumps(fv, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--"))


FILE_VIEW_HTML = r"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#0b0f14">
<title>MoveEye</title>
<style>
html,body{margin:0;height:100%;background:#0b0f14;color:#e8eef5;font:15px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}
#fv-bar{position:fixed;top:0;left:0;right:0;z-index:10;display:flex;align-items:center;gap:8px;padding:8px 10px;
  padding-top:calc(8px + env(safe-area-inset-top,0px));background:rgba(17,24,34,.96);border-bottom:1px solid #1f2b3a}
#fv-bar a{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 14px;border-radius:12px;
  background:#1c2836;color:#fff;text-decoration:none;font-weight:600;white-space:nowrap;border:1px solid #2c3b4d}
#fv-name{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600;text-align:center}
#fv-bd{position:absolute;left:0;right:0;bottom:0;top:calc(58px + env(safe-area-inset-top,0px));display:flex;flex-direction:column;
  align-items:center;justify-content:center;overflow:auto;padding:8px;box-sizing:border-box;gap:10px}
#fv-bd img,#fv-bd video{max-width:100%;max-height:100%;object-fit:contain;background:#000}
#fv-bd img.svg{background:#fff}
#fv-bd iframe{border:0;width:100%;flex:1;min-height:60vh;background:#fff;border-radius:6px}
#fv-bd pre{align-self:stretch;margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.45 ui-monospace,Menlo,Consolas,monospace;
  background:#111822;border:1px solid #1f2b3a;border-radius:10px;padding:12px;flex:1}
#fv-bd .fv-err{text-align:center;max-width:420px}#fv-bd .fv-err b{display:block;font-size:44px;margin-bottom:6px}
#fv-bd .mut{color:#8b9bb0;font-size:13px;text-align:center}
</style></head><body>
<div id="fv-bar"><a id="fv-back" href="/" data-mw-exit>‹ Zurück</a><span id="fv-name"></span><a id="fv-dl" hidden>⬇</a></div>
<div id="fv-bd"></div>
<script>(function () {
var F = __FV__, d = document;
var TX = {
  de: {back: "‹ Zurück", dl: "Herunterladen", pdf: "Wird das PDF hier nicht angezeigt: ⬇ herunterladen.", nolo: "Die Datei liess sich nicht laden.",
       cut: "Nur der Anfang – die ganze Datei: ⬇", e404: "Nicht gefunden", e403: "Kein Zugriff", e: "Fehler", close: "Diesen Tab schliessen oder die App wegwischen."},
  en: {back: "‹ Back", dl: "Download", pdf: "If the PDF does not show here: ⬇ download it.", nolo: "The file could not be loaded.",
       cut: "Only the start – the whole file: ⬇", e404: "Not found", e403: "No access", e: "Error", close: "Close this tab or swipe the app away."},
  fr: {back: "‹ Retour", dl: "Télécharger", pdf: "Si le PDF ne s'affiche pas ici : ⬇ le télécharger.", nolo: "Le fichier n'a pas pu être chargé.",
       cut: "Seulement le début – le fichier entier : ⬇", e404: "Introuvable", e403: "Pas d'accès", e: "Erreur", close: "Fermez cet onglet ou balayez l'app."},
  it: {back: "‹ Indietro", dl: "Scarica", pdf: "Se il PDF non si vede qui: ⬇ scaricalo.", nolo: "Non è stato possibile caricare il file.",
       cut: "Solo l'inizio – il file intero: ⬇", e404: "Non trovato", e403: "Nessun accesso", e: "Errore", close: "Chiudi questa scheda o scorri via l'app."},
  rm: {back: "‹ Enavos", dl: "Telechargiar", pdf: "Sch'il PDF na vegn betg mussà qua: ⬇ al telechargiar.", nolo: "La datoteca n'ha betg pudì vegnir chargiada.",
       cut: "Mo il cumenzament – l'entira datoteca: ⬇", e404: "Betg chattà", e403: "Nagin access", e: "Errur", close: "Serra quest tab u stritgai davent l'app."}};
var L = F.lang; try { L = localStorage.getItem("mw-lang") || L; } catch (e) {}
var T = TX[L] || TX.de; d.documentElement.lang = TX[L] ? L : "de";
function E(t, c, s) { var e = d.createElement(t); if (c) e.className = c; if (s != null) e.textContent = s; return e; }
var back = d.getElementById("fv-back"), dl = d.getElementById("fv-dl"), bd = d.getElementById("fv-bd");
back.textContent = T.back; back.href = F.home || "#"; d.getElementById("fv-name").textContent = F.name; d.title = F.name + " – MoveEye";
if (F.dl) { dl.href = F.dl; dl.setAttribute("download", F.name); dl.title = T.dl; dl.setAttribute("aria-label", T.dl); dl.hidden = false; }
back.addEventListener("click", function (ev) {
  ev.preventDefault();
  var left = false; addEventListener("pagehide", function () { left = true; });
  function rest() {
    if (left) return;
    if (F.home && location.pathname !== F.home) { location.href = F.home; return; }
    try { window.close(); } catch (e) {}
    setTimeout(function () { if (!left) { var t = E("div", "mut", T.close); bd.insertBefore(t, bd.firstChild); } }, 300);
  }
  if (history.length > 1) { history.back(); setTimeout(rest, 700); } else rest();
});
addEventListener("keydown", function (e) { if (e.key === "Escape") back.click(); });
if (F.kind === "img") { var im = E("img", /\.svg$/i.test(F.name) ? "svg" : ""); im.alt = F.name; im.src = F.url;
  im.onerror = function () { im.replaceWith(E("div", "mut", T.nolo)); }; bd.appendChild(im); }
else if (F.kind === "video" || F.kind === "audio") { var v = E(F.kind); v.controls = true; v.preload = "metadata"; v.setAttribute("playsinline", ""); v.src = F.url; bd.appendChild(v); }
else if (F.kind === "pdf") { var fr = E("iframe"); fr.src = F.url; fr.title = F.name; bd.appendChild(fr); bd.appendChild(E("div", "mut", T.pdf)); }
else if (F.kind === "text") { var pre = E("pre"); bd.appendChild(pre);
  fetch(F.url, {credentials: "same-origin"}).then(function (r) { return r.text(); }).then(function (s) {
    var cut = s.length > 1048576; s = s.slice(0, 1048576);
    if (/json/.test(F.name) || /^\s*[\[{]/.test(s)) { try { s = JSON.stringify(JSON.parse(s), null, 2); } catch (e) {} }
    pre.textContent = s; if (cut) bd.appendChild(E("div", "mut", T.cut)); }).catch(function () { pre.textContent = T.nolo; }); }
else { var w = E("div", "fv-err"); w.append(E("b", "", "⚠"), E("h2", "", F.status + " · " + (F.status === 404 ? T.e404 : F.status === 403 ? T.e403 : T.e)));
  if (F.msg) w.appendChild(E("div", "mut", F.msg)); bd.appendChild(w); }
})();</script>
</body></html>
"""
