#@ MoveEye – Teil 639zzzzk_claude_x_vorschau: «Chatten mit Claude» – Vorschau der Dateien im Chat (erzeugt, gelesen, angehängt) und eine grosse Ansicht mit «‹ Zurück» und «⬇ Herunterladen» statt des Download-Links, der im Fenster ein schwarzes Bild ohne Zurück zeigte. Nur Administrator, nur Dateien im Ordner «🤖 Claude» und eigene Anhänge, nie HTML / Skript aus einer Datei. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_x_vorschau_routes() (ROUTE_HOOKS: /api/claude/file, /api/claude/raw, /api/claude/att), ccp_kind(), ccp_file(),
#@    ccp_info()
#@ Überschreibt: cc_conv_view (639zzzzk_claude_chat)
#@ Startet: –
#@ Tests: werkzeuge/claude_vorschau_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest,
#@    ccp_selftest
#@ Entscheide: Dateien von Claude in einer Ansicht über dem Chat öffnen, Vorschau direkt im Chat (Besitzer 03.12.2026)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (03.12.2026, echter Test):
#  1. «Öffnen ›» bei einer Datei von Claude (z. B. baum.jpg) zeigte im Fenster von «Mehr» ein schwarzes Bild ohne Zurück: der Link
#     /tausch/dl/<id> (Download, «attachment») verliess den Rahmen (Teil 639zzzzx öffnet solche Links in der Hauptseite). Jetzt
#     öffnet die Seite /claude selbst eine Ansicht über dem Chat (‹ Zurück, Esc, Zurück des Browsers) mit «⬇ Herunterladen».
#  2. Vorschau direkt im Chat: Bilder (jpg / png / gif / webp, SVG nur als <img>), PDF (erste Seite als Bild aus dem Rucksack,
#     sonst Karte; «PDF öffnen» in einem neuen Reiter), Text / Markdown (gekürzt, Markdown wie die Antworten: nur Elemente und
#     Text), CSV (kleine Tabelle), JSON (formatiert, gekürzt), Ton / Video (Spieler), sonst eine Karte mit Grösse und Download.
#  Adressen (nur Administrator wie der ganze Chat, CC_PATHS; nie mit App-Schlüssel, nicht im Bedienermodus):
#   GET /api/claude/file?id=<fid>     Angaben + Vorschau (Text höchstens CCP_TEXT_MAX Bytes) einer Datei in «🤖 Claude»
#   GET /api/claude/raw?id=<fid>      die Datei selbst, nur Bild / SVG / PDF / Ton / Video, mit festem Content-Type nach der Endung,
#                                     nosniff, inline; Bild / SVG / Ton / Video mit «CSP: sandbox; default-src 'none'» (wie /tausch)
#   GET /api/claude/att?cid&mi&k      ein eigener Anhang einer Nachricht: Bild = Bytes (sonst das kleine Vorschaubild), Text = JSON
#  Andere Ordner des Rucksacks, «Meine Dateien», Symlinks und Dateien ausserhalb von <Rucksack>/f gibt es hier nicht (ccf_bin).
# Test: werkzeuge/claude_vorschau_test.py (thinking-Verlauf mit Ersatz-Cloud, Ansicht mit Zurück, Vorschau-Typen, kein Skript).
# ----------------------------------------------------------------------------
CLAUDE_VORSCHAU_PY = r'''import base64 as _ccpb64
CCP_TEXT_MAX = 64 * 1024                        # text sent for a preview (bytes); the card shows less
CCP_IMG_INLINE = 8 * 1024 * 1024                # a picture without a small preview is shown itself only up to this size
CCP_IMG_EXT = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "gif": "image/gif", "webp": "image/webp"}
CCP_SVG_EXT = {"svg": "image/svg+xml"}
CCP_MD_EXT = {"md", "markdown"}
CCP_CSV_EXT = {"csv": ",", "tsv": "\t"}
CCP_JSON_EXT = {"json", "geojson"}
CCP_PATHS = ("/api/claude/file", "/api/claude/raw", "/api/claude/att")
CC_PATHS = tuple(CC_PATHS) + CCP_PATHS
APPKEY_DENY_PATHS.update(CCP_PATHS)
_CCP_FID = re.compile(r"^[0-9a-f]{6,40}$")


def ccp_kind(name):
    """(preview kind, mime for /api/claude/raw or "") by the extension only - never by the content or what the browser says"""
    e = tausch_ext(name)
    if e in CCP_IMG_EXT:
        return "image", CCP_IMG_EXT[e]
    if e in CCP_SVG_EXT:
        return "svg", CCP_SVG_EXT[e]
    if e == "pdf":
        return "pdf", "application/pdf"
    mime, kind, risky = tausch_type(name)
    if kind in ("audio", "video") and not risky:
        return kind, mime
    if e in CCP_MD_EXT:
        return "md", ""
    if e in CCP_CSV_EXT:
        return "csv", ""
    if e in CCP_JSON_EXT:
        return "json", ""
    if e in CCF_TEXT_EXT:
        return "text", ""                        # also .html / .xml: shown as plain text, never rendered
    return "file", ""


def ccp_file(fid):
    """(meta, path) of a file in «🤖 Claude» or (None, None): other folders, «my files», links, outside the backpack - nothing"""
    if not _CCP_FID.match(str(fid or "")) or not ccf_on():
        return None, None
    root = _tz_load()
    if root is None:
        return None, None
    with TZ["lock"]:
        m = (TZ["files"] or {}).get(fid)
        m = dict(m) if m is not None else None
    if m is None or m.get("area") != "all" or not ccf_is_mine(m.get("folder")):
        return None, None
    p = ccf_bin(root, m)
    return (m, p) if p else (None, None)


def ccp_info(fid):
    """the card of a file: name, size, kind, the preview (text only up to CCP_TEXT_MAX), the addresses"""
    m, p = ccp_file(fid)
    if m is None:
        return None
    kind, mime = ccp_kind(m["name"])
    sub = m.get("folder", "")[len(CCF_ROOT):].replace(CCF_SEP, "/").strip("/")
    out = {"id": m["id"], "name": m["name"], "path": (sub + "/" if sub else "") + m["name"], "size": int(m.get("size") or 0), "kind": kind,
           "t": int(m.get("ed_t") or m.get("t") or 0), "dl": "/tausch/dl/" + m["id"], "thumb": m.get("thumb"),
           "small": "/tausch/thumb/%s.jpg" % m["id"] if m.get("thumb") else "", "big": "/tausch/prev/%s.jpg" % m["id"] if m.get("thumb") else ""}
    if mime:
        out["raw"] = "/api/claude/raw?id=" + m["id"]
    if kind == "image" and not m.get("thumb") and out["size"] > CCP_IMG_INLINE:
        out["raw_big"] = True                    # too big to show without a small preview: only the card
    if kind in ("text", "md", "csv", "json"):
        try:
            with open(p, "rb") as f:
                raw = f.read(CCP_TEXT_MAX + 1)
        except OSError:
            raw = b""
        out["cut"] = len(raw) > CCP_TEXT_MAX or out["size"] > CCP_TEXT_MAX
        out["text"] = raw[:CCP_TEXT_MAX].decode("utf-8", "replace").replace("\x00", "")
        if kind == "csv":
            out["sep"] = CCP_CSV_EXT.get(tausch_ext(m["name"]), ",")
    return out


def _ccp_headers(r, sandbox=True):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Cache-Control"] = "private, no-cache"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["X-Frame-Options"] = "SAMEORIGIN"
    if sandbox:
        r.headers["Content-Security-Policy"] = "sandbox; default-src 'none'; img-src 'self' data:; media-src 'self'; style-src 'unsafe-inline'"
    return r


def ccp_att(cid, mi, k):
    """(kind, name, data) of an attachment of the user in this conversation: picture = bytes (or the small preview), text = str"""
    c = cc_load(cid)
    try:
        mi, k = int(mi), int(k)
    except (TypeError, ValueError):
        return None
    if c is None or not 0 <= mi < len(c["msgs"]) or c["msgs"][mi].get("role") != "user":
        return None
    fl = c["msgs"][mi].get("files") or []
    if not 0 <= k < len(fl):
        return None
    f = fl[k]
    if f.get("kind") == "image":
        typ = f.get("type") if f.get("type") in CC_IMG_TYPES else "image/jpeg"
        try:
            if f.get("data"):
                return "image", f.get("name") or "bild", (typ, _ccpb64.b64decode(f["data"]))
            if f.get("thumb"):
                return "image", f.get("name") or "bild", ("image/jpeg", _ccpb64.b64decode(f["thumb"]))
        except (ValueError, TypeError):
            return None
        return None
    if f.get("kind") == "text":
        return "text", f.get("name") or "text.txt", str(f.get("text") or "")
    return None


_cc_conv_view_ccp = cc_conv_view


# wraps: cc_conv_view (639zzzzk_claude_chat)
def cc_conv_view(c):                                           # + 639zzzzk_claude_x_vorschau: the beginning of text attachments, «big picture there»
    v = _cc_conv_view_ccp(c)
    for m, x in zip(c["msgs"], v["msgs"]):
        for f, y in zip(m.get("files") or [], x.get("files") or []):
            if f.get("kind") == "text":
                y["head"] = str(f.get("text") or "")[:1500]
            elif f.get("kind") == "image":
                y["full"] = bool(f.get("data"))
    return v


def _639zzzzk_claude_x_vorschau_routes(app, reply, body):      # + 639zzzzk_claude_x_vorschau: /api/claude/file, /raw, /att
    from flask import Response, request, g, send_file

    def no(L):
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        return None

    def lang_():
        return norm_lang(request.args.get("lang") or CFG.get("lang"))

    @app.route("/api/claude/file")
    def ccp_api_file():
        L = lang_()
        x = no(L)
        if x is not None:
            return x
        info = ccp_info(str(request.args.get("id") or ""))
        if info is None:
            return reply({"ok": False, "error": tr("The file is no longer in «🤖 Claude».", L)}, 404)
        return reply({"ok": True, "file": info})

    @app.route("/api/claude/raw")
    def ccp_api_raw():
        L = lang_()
        x = no(L)
        if x is not None:
            return x
        m, p = ccp_file(str(request.args.get("id") or ""))
        kind, mime = ccp_kind(m["name"]) if m else ("", "")
        if not mime:
            return reply({"ok": False, "error": tr("The file is no longer in «🤖 Claude».", L)}, 404)
        r = send_file(p, mimetype=mime, as_attachment=False, conditional=True, max_age=0)
        return _ccp_headers(r, sandbox=kind != "pdf")             # PDF: the viewer of the browser does not work in a sandbox

    @app.route("/api/claude/att")
    def ccp_api_att():
        L = lang_()
        x = no(L)
        if x is not None:
            return x
        a = ccp_att(str(request.args.get("cid") or ""), request.args.get("mi"), request.args.get("k"))
        if a is None:
            return reply({"ok": False, "error": tr("The file is no longer in «🤖 Claude».", L)}, 404)
        if a[0] == "image":
            return _ccp_headers(Response(a[2][1], mimetype=a[2][0]))
        return reply({"ok": True, "name": a[1], "text": a[2][:CCP_TEXT_MAX], "cut": len(a[2]) > CCP_TEXT_MAX})


ROUTE_HOOKS.append(_639zzzzk_claude_x_vorschau_routes)    # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CCP_TX = {
    "‹ Back": ("‹ Zurück", "‹ Retour", "‹ Indietro", "‹ Enavos"),
    "⬇ Download": ("⬇ Herunterladen", "⬇ Télécharger", "⬇ Scarica", "⬇ Telechargiar"),
    "Open the PDF": ("PDF öffnen", "Ouvrir le PDF", "Apri il PDF", "Avrir il PDF"),
    "Show it big": ("Gross anzeigen", "Afficher en grand", "Mostra in grande", "Mussar grond"),
    "Shortened – the whole file: download.": ("Gekürzt – die ganze Datei: herunterladen.", "Raccourci – le fichier entier : télécharger.",
                                              "Abbreviato – il file intero: scaricare.", "Scursanì – l’entira datoteca: telechargiar."),
    "No preview for this file type.": ("Keine Vorschau für diese Datei-Art.", "Pas d’aperçu pour ce type de fichier.", "Nessuna anteprima per questo tipo di file.",
                                       "Nagina prevista per quest tip da datoteca."),
    "The file is no longer in «🤖 Claude».": ("Die Datei ist nicht mehr in «🤖 Claude».", "Le fichier n’est plus dans «🤖 Claude».",
                                              "Il file non è più in «🤖 Claude».", "La datoteca n’è betg pli en «🤖 Claude»."),
    "The first page is being prepared …": ("Die erste Seite wird vorbereitet …", "La première page est en préparation …", "La prima pagina è in preparazione …",
                                           "L’emprima pagina vegn preparada …"),
    "rows": ("Zeilen", "lignes", "righe", "lingias"),
    "Preview": ("Vorschau", "Aperçu", "Anteprima", "Prevista"),
}
hx_register(CCP_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCP_TX})

_HELP_CCP = {
    "de": '<li><b>Vorschau im Chat:</b> Bilder, PDF (erste Seite), Text, Markdown, CSV, JSON, Ton und Video aus «🤖 Claude» und deine Anhänge erscheinen direkt im Chat. Antippen öffnet die grosse Ansicht mit «‹ Zurück» und «⬇ Herunterladen». Aus Dateien wird nie HTML oder ein Skript ausgeführt.</li>',
    "en": '<li><b>Preview in the chat:</b> pictures, PDF (first page), text, Markdown, CSV, JSON, sound and video from «🤖 Claude» and your attachments appear right in the chat. A tap opens the big view with «‹ Back» and «⬇ Download». HTML or scripts from files are never run.</li>',
    "fr": '<li>Aperçu dans la discussion : images, PDF (première page), texte, Markdown, CSV, JSON, son et vidéo. Toucher ouvre la grande vue avec «‹ Retour» et «⬇ Télécharger». Jamais de HTML ni de script exécuté.</li>',
    "it": '<li>Anteprima nella chat: immagini, PDF (prima pagina), testo, Markdown, CSV, JSON, audio e video. Toccando si apre la vista grande con «‹ Indietro» e «⬇ Scarica». Mai HTML o script eseguiti.</li>',
    "rm": '<li>Prevista en il chat: maletgs, PDF (emprima pagina), text, Markdown, CSV, JSON, tun e video. Smatgar avra la vista gronda cun «‹ Enavos» e «⬇ Telechargiar». Mai HTML u scripts exequids.</li>',
}


def _help_ccp(doc, lang):
    i = doc.find('<section id="claude-werkzeuge"')
    if i < 0 or not _HELP_CCP.get(lang) or _HELP_CCP[lang] in doc:
        return doc
    j = doc.find("</ul></section>", i)
    return doc[:j] + _HELP_CCP[lang] + doc[j:] if j > 0 else doc


_hp_en_ccp = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccp > 0:
    HELP_PAGE = _help_ccp(HELP_PAGE[:_hp_en_ccp], "de") + _help_ccp(HELP_PAGE[_hp_en_ccp:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccp(HELP_X[_L], _L)


def ccp_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCP_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CCP_TX.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, "GET", {}) for p in CCP_PATHS), "only the administrator: " + r
    assert all(p in APPKEY_DENY_PATHS for p in CCP_PATHS)
    assert ccp_kind("a.JPG") == ("image", "image/jpeg") and ccp_kind("x.svg")[0] == "svg" and ccp_kind("s.html") == ("text", "")
    assert ccp_kind("p.pdf")[0] == "pdf" and ccp_kind("t.csv")[0] == "csv" and ccp_kind("k.exe") == ("file", "") and ccp_kind("h.htm")[1] == ""
    assert ccp_file("../../etc") == (None, None) and ccp_file("") == (None, None)
    assert "cc-view" in CLAUDE_CHAT_PAGE and "Vorschau im Chat" in HELP_PAGE
    return "only the administrator, only «🤖 Claude», types by extension (HTML only as text), texts"


SELFTEST_EXTRA.append(("Chat with Claude: preview and big view of files (639zzzzk_claude_x_vorschau)", ccp_selftest))
'''
zd_exec(CLAUDE_VORSCHAU_PY, '639zzzzk_claude_x_vorschau.py')
