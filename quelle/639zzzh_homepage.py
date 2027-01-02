#@ MoveEye – Teil 639zzzh: «🌐 Homepage» (Einstellungen › System & Updates › Entwickler, nur der Admin, ab 19.12.2026 – vorher Mehr → Homepage): die öffentlichen Seiten des Besitzers auf seinen Webspace hochladen – Startseite, Handy-Funkgerät (Funk/), Simulator im Browser (Sim/, Release-Asset sim-web.zip, signiert) und die Test-Seite; nur Geändertes, im Hintergrund, nie während eines Alarms; danach jede öffentliche Adresse prüfen (Status, Grösse, Typ, Umleitungen, Content-Security-Policy). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: _639zzzh_homepage_routes() (ROUTE_HOOKS: /api/homepage (POST), /homepage), hp_quiet(), hp_action(),
#@    hp_index_html(), HpErr
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/homepage_test.py, werkzeuge/hp_auswahl_test.py, werkzeuge/spiele_web_test.py, werkzeuge/hp_nur_text_test.py, werkzeuge/mikrofon_info_test.py, werkzeuge/roboter_web_browser_test.py,
#@    homepage_selftest, mic_info_selftest
#@ Entscheide: MoveEye lädt die öffentlichen Seiten selbst auf den Webspace (Besitzer 14.11.2026); Startseite noch nicht,
#@    Simulator und Funk ja (15.11.2026); Roboter-Labor als eigene Seite (Besitzer 28.11.2026);
#@    Spiele auf der Homepage selbst, kein Link zum Raspberry Pi (Besitzer 22.12.2026);
#@    Startseite mit der Auswahl «Gamen» / «MoveEye testen», Funkgerät ohne Kachel (Besitzer 02.01.2027, Nr. moveeye-17)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (14.11.2026): MoveEye lädt seine öffentlichen Seiten selbst auf seinen Webspace, damit er es nicht
# von Hand machen muss. Schnittstelle des Webspace (Bildschirmfoto des Besitzers), Grundadresse ab Werk https://kevlaschef.com:
#   * Hochladen: POST <Grund>/api/moveeye/upload?path=<Pfad>, «Authorization: Bearer <Schlüssel>» und «X-KV: 1», Inhalt = die
#     Bytes der Datei. Höchstens 100 MB pro Datei, 500 MB zusammen. Öffentlich: <Grund>/moveeye/<Pfad>.
#   * Liste: GET <Grund>/api/moveeye/files (Authorization). Löschen: DELETE …/files?path=<Pfad> (Authorization, X-KV: 1).
#   * Beobachtet: der Server macht aus jedem Punkt im Dateinamen ausser dem letzten «_» («index.audio.worklet.js» →
#     «index_audio_worklet.js»). Darum hat jede Datei, die MoveEye hochlädt, genau einen Punkt (sim-web.zip ist schon so
#     gebaut: werkzeuge/sim_web_paket.py); Ordner unterscheiden Gross / Klein – die Ordner des Besitzers heissen «Funk», «Sim».
# Inhalt (hp_items): index.html (Startseite, 5 Sprachen), Funk/ = die 6 Dateien der PWA (dieselben Bytes wie funk/ im
# Repository, werkzeuge/funk_pwa.py), Sim/ = die 8 Dateien aus dem Release-Asset «sim-web.zip» (nur mit der signierten Prüfsumme
# aus versions.json «sim.anhang.web», Teil 300 / 390 – genau wie die anderen Sim-Pakete), Sim/test.html (Test-Seite).
# Sicherheit:
#   * Schlüssel (hp_key) wie die anderen Geheimnisse in den Einstellungen (Datei nur für MoveEye lesbar), nur der Admin setzt,
#     ersetzt oder löscht ihn, nie wieder angezeigt; nie in Protokoll, Zustand (/api/state, /api/homepage), Push, Schema
#     (kein TEXTS-Eintrag) und nicht für «Einstellungen»-Benutzer, App-Schlüssel oder den Bedienermodus. Gesetzt nur über die
#     sichere Seite. Fehlertexte des Servers werden gekürzt und ohne den Schlüssel gezeigt.
#   * Der Schlüssel geht nur an die eingestellte https-Adresse; Umleitungen werden beim Hochladen NIE befolgt (http.client statt
#     urllib: urllib schickt die Kopfzeile Authorization nach einer Umleitung mit). Eine neue Grundadresse löscht den Schlüssel
#     (er gehört zu genau diesem Webspace).
#   * Gelöscht werden nur Dateien, die MoveEye selbst hochgeladen hat und die es nicht mehr gibt (eigene Liste), sonst nichts.
# Ablauf: ein Faden mit tiefer Priorität, «3/15 · 41 MB», wartet bei einem Alarm (rotes Blinken, Person, Aufnahme, Licht nach
# Alarm, GPS-Diebstahl) und bricht eine laufende Datei dann ab (später neu), bis zu 3 Versuche bei Netzfehlern / 5xx; falscher
# Schlüssel (401/403), voller Platz (507 / 413 mit «quota») und zu grosse Dateien als klare Meldung. «nach jedem Update
# automatisch» (ab Werk an): alle 15 Min. vergleicht hp_auto_tick den Inhalt mit dem zuletzt veröffentlichten (hp_content_id) –
# nur wenn sich etwas geändert hat (neue MoveEye mit neuer Funk-Seite, neuer signierter Browser-Simulator), wird hochgeladen.
# Prüfung (hp_check): jede öffentliche Adresse ohne Schlüssel abrufen, Umleitungen selbst verfolgen (höchstens 5, andere
# Herkunft wird gemeldet), Status, Grösse, Content-Type, Inhalt (kleine Dateien: SHA-256), X-Content-Type-Options, Cross-Origin-*
# und die Content-Security-Policy: «connect-src blockiert fetch()» (das «Load failed» am iPhone), «script-src ohne
# 'wasm-unsafe-eval'», «ohne 'unsafe-inline'» (Startskript von Godot).
# Tests: werkzeuge/homepage_test.py (falscher Webspace auf localhost mit derselben Schnittstelle).
# Auftrag des Besitzers (15.11.2026): «Startseite noch nicht auf der Homepage, aber den Simulator und den Funk» – Schalter
# hp_start_on («Startseite mit hochladen», ab Werk aus, auch für bestehende Geräte): aus = index.html wird weder hochgeladen
# noch gelöscht (bleibt in der eigenen Liste, wie sie ist) und die Prüfung überspringt die Startseite; an = wie bisher.
# Folgeauftrag (4.3.x): «frei wählen, was von den drei Dingen öffentlich ist» – drei Schalter untereinander: Startseite
# (hp_start_on, ab Werk aus), 📻 Funkgerät Funk/ (hp_funk_on, ab Werk an), 🎮 Simulator Sim/ + Test-Seite (hp_sim_on, ab Werk an).
# Für jeden Teil dieselbe Regel: aus = nicht hochgeladen, NIE gelöscht, eigene Liste unverändert, Prüfung zeigt «nicht
# hochgeladen (aus)»; hp_content_id enthält alle drei (Einschalten = automatischer Upload); alle aus = nichts zu veröffentlichen.
# Folgeauftrag (Host neu): die Seiten sind unter einer eigenen Adresse erreichbar (z. B. https://moveeye.kevlaschef.com/), vom
# Host mit Passwort geschützt (HTTP Basic). hp_public («Öffentliche Adresse», ab Werk leer = <hp_base>/moveeye/, nur https,
# nur der Admin; gehört nicht zum Upload: ändern lässt den Schlüssel stehen) gilt für «Homepage öffnen» und die Prüfung;
# hochgeladen wird weiter über hp_base. 401 mit WWW-Authenticate = «🔒 geschützt (Passwort)», kein Fehler. Ein Seiten-Passwort
# kennt und speichert MoveEye nie (kein Feld, keine Adresse mit Benutzer / Passwort).
# Auftrag des Besitzers (22.11.2026, «Startseite passt nicht auf den Laptop»):
#   * Die erste Ansicht der Startseite (Titel mit Auge, Satz, Kapitelzeile und alle Kacheln) passt ohne Scrollen auf Laptops
#     ab 650 px Höhe, aufs iPad und aufs Handy: Titelbild und Kacheln stehen in einem Block von genau einer Bildschirmhöhe
#     (.first), das Bild nimmt nur den Platz, der übrig bleibt; Schriften mit clamp() nach Breite UND Höhe (HP_TILES_CSS).
#   * «Die Karte des Grossvaters»: statt eines Links «▶ Ganzes Spiel» (Sim/?grossvater=1) und je ein Knopf pro Kapitel
#     (Sim/?grossvater=1&kapitel=N, Name des Parameters wie im Simulator, web.gd). Welche Kapitel: HP_GV_KAPITEL – pro Kapitel
#     die erste Sim-Nummer, die es im Browser hat; gezeigt wird nur, was der veröffentlichte Browser-Simulator (signiert,
#     SIM3D_WEB) schon kann. Kapitel 4 = eine Zeile dort.
#   * Neue Kachel «ℹ️ Besucherseite» → Info/ und ein vierter Teil mit Schalter «Besucherseite (Info/)» (hp_info_on, ab Werk an):
#     die Seite, die /info/ zeigt (ab 19.12.2026 dieselbe: v2, v1 nur mit dem Schalter; ohne Geräteteile, ohne Kontaktadresse) als
#     Info/index.html. Auf dem Webspace gibt es kein MoveEye dahinter: der Knopf «✕» (data-mw-exit) ist versteckt, «Senden»
#     heisst «Text kopieren» und legt die Anfrage in die Zwischenablage (HP_INFO_WEB_JS).
# Entscheid des Besitzers (23.11.2026): seine eigenen Bilder der Produktseite (639zzzze, alle Bildplätze) kommen auch auf den
#   Webspace – Schalter «Eigene Bilder auf dem Webspace zeigen» (hp_info_own, ab Werk an). Hochgeladen werden nur diese Bilder
#   (schon beim Speichern verkleinert, ohne EXIF / GPS) als Info/bild/<platz>.webp und die Seite zeigt sie (window.PB mit
#   Markierung / Text); sonst nichts vom Gerät (keine Aufnahmen, keine Kontaktadresse, kein Senden). Ändert sich ein Bild,
#   ändern sich Seite und Datei – die bestehende Erkennung (hp_content_id) lädt neu, gelöschte Bilder werden entfernt.
# Entscheid des Besitzers (22.12.2026, 23:07–23:14): «ich möchte trotzdem die Spiele alle auf dieser Webseite haben jedenfalls
#   diejenigen die möglich sind … nur die Spiele die wirklich auch auf dem Web laufen» – fünfter Teil «Spiele (Spiele/)»: Spieleseite
#   mit vier Gruppen, jedes Spiel in Spiele/<id>/, kein Link zum Raspberry Pi. Paket games/MoveEye_Spiele_Web_GS1_NN.zip aus der
#   Spielesammlung (werkzeuge/spiele_web_paket.py), geholt wie die Sammlung (320), nur mit der Prüfsumme HP_SPIELE_PKG unten.
#   Schalter hp_spiele_on: -1 (ab Werk) = an, wenn die Startseite an ist; 0 / 1 = von Hand. Die Kachel «🎲 Spielecke» zeigt auf
#   Spiele/, sobald der Teil ganz hochgeladen ist (sp_ok), sonst fehlt sie. Reihenfolge beim Hochladen: alles andere, die Spiele,
#   die Startseite zuletzt. Lehnt der Webspace eine Spiel-Datei ab, laufen die anderen Teile weiter (Hinweis, keine Kachel).
# ----------------------------------------------------------------------------
_HP_CFG = {"hp_key": "", "hp_base": "https://kevlaschef.com", "hp_auto": True, "hp_start_on": False, "hp_funk_on": True,
           "hp_sim_on": True, "hp_public": "", "hp_info_on": True, "hp_info_own": True, "hp_spiele_on": -1}   # -1 = on when the start page is on
for _k, _v in _HP_CFG.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(_HP_CFG)
APPKEY_DENY_KEYS.update(_HP_CFG)
LOCK_DENY_KEYS.update(_HP_CFG)
APPKEY_DENY_PATHS.update({"/api/homepage", "/homepage"})
LOCK_DENY_PATHS.add("/api/homepage")

# the games of the homepage (werkzeuge/spiele_web_paket.py writes this line)
HP_SPIELE_PKG = {"file": "games/MoveEye_Spiele_Web_GS1_31.zip", "size": 8313958, "sha256": "ae8965bac2aa1ee091ccf15393b34e20549b8f5c2763a1d3dc43d04d3314ef68"}

# Programmtext in der ZIP (Hauptdatei kleiner, 22.11.2026; Muster 639zzzzk / 639zzzzm): ab «HP_PY» steht der Teil in EINEM
# Literal HP_PY - bauen.py legt es in die Zusatz-ZIP (über ZD_SHA256 mit signiert), zd_exec führt es hier aus (Zeilennummern wie
# in dieser Datei). Keine Start-, Schutz-, Alarm-, Update- oder Reparatur-Funktion: ohne ZIP fehlt der Teil einfach. Was ohne
# ZIP gelten muss (Einstellungen, Sperrlisten, Rückfall-Funktionen für andere Teile), steht oben ausserhalb des Literals.

HP = {"lock": threading.Lock(), "busy": "", "prog": {}, "cancel": False, "err": "", "msg": "", "run": False, "wait": False}


def hp_quiet():
    """False while an alarm is going on (red blinking, a person, a recording, the light after an alarm, GPS theft)"""
    try:
        if LED.get("alarm") or STATE.get("persons") or STATE.get("recording") or GPSMOD.get("alarm_t"):
            return False
        return not (LIGHTS.get("alarm_t") and time.time() - LIGHTS["alarm_t"] < 300)
    except Exception:
        return True



HP_PY = r'''

HP_MAX_FILE = 100 * 1024 * 1024
HP_MAX_TOTAL = 500 * 1024 * 1024
HP_TRIES = 3
HP_RETRY = [5.0, 30.0]                                     # s between the tries (tests: shorter)
HP_TICK = 900.0                                            # s: the automatic comparison
HP_TEST_HTTP = False                                       # tests only: http://127.0.0.1 instead of https
HP_SIM_NAMES = ("index.html", "index.js", "index.wasm", "index.pck", "index_audio_worklet.js", "index.png", "index_icon.png",
                "index_apple-touch-icon.png")
_HP_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,60}\.[a-z0-9]{1,12}$")

_HP_TYPES = {"html": ("text/html",), "js": ("text/javascript", "application/javascript", "application/x-javascript"),
             "css": ("text/css",), "svg": ("image/svg+xml",),
             "wasm": ("application/wasm",), "png": ("image/png",), "webp": ("image/webp",), "webmanifest": ("application/manifest+json", "application/json")}


class HpErr(Exception):
    def __init__(self, kind, detail=""):
        Exception.__init__(self, kind)
        self.kind, self.detail = kind, str(detail)


def _hp_file():
    return os.path.join(DATA_DIR, "homepage.json")


def hp_state():
    try:
        with open(_hp_file(), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except (OSError, ValueError) as _qe:
        log_quiet("homepage.state_load", _qe, gone_ok=True)
    return {}


def hp_save(st):
    try:
        tmp = _hp_file() + ".neu"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f)
        os.replace(tmp, _hp_file())
    except OSError as _qe:
        log_quiet("homepage.state_save", _qe)


def _hp_clean(t):
    """a text from outside: short, one line, never the key"""
    t = re.sub(r"\s+", " ", str(t or ""))[:160]
    k = str(CFG.get("hp_key") or "")
    return t.replace(k, "•••") if len(k) >= 4 else t


def hp_base_ok(u):
    u = str(u or "").strip().rstrip("/")
    if re.fullmatch(r"https://[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}\.)+[A-Za-z]{2,63}(?::\d{1,5})?", u):
        return u
    if HP_TEST_HTTP and re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}", u):
        return u
    return ""


def hp_public_ok(u):
    """the public address of the pages: https, a host, an optional path, never a user / password -> normalized with "/" or "" """
    u = str(u or "").strip()
    m = re.fullmatch(r"(https://[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}\.)+[A-Za-z]{2,63}(?::\d{1,5})?)(/[A-Za-z0-9._~/-]{0,200})?", u)
    if not m and HP_TEST_HTTP:
        m = re.fullmatch(r"(http://127\.0\.0\.1:\d{1,5})(/[A-Za-z0-9._~/-]{0,200})?", u)
    if not m or "//" in (m.group(2) or "") or "/../" in (m.group(2) or "") + "/":
        return ""
    return m.group(1) + ((m.group(2) or "/").rstrip("/") + "/")


def hp_public_url():
    """where the pages are public: hp_public, else <hp_base>/moveeye/ ("" without a valid address)"""
    pub = hp_public_ok(CFG.get("hp_public"))
    if pub:
        return pub
    base = hp_base_ok(CFG.get("hp_base"))
    return base + "/moveeye/" if base else ""


def _hp_conn(url, timeout=60):
    """(connection, path?query) - only https (tests: http to 127.0.0.1)"""
    import http.client
    from urllib.parse import urlsplit
    s = urlsplit(url)
    if s.scheme == "https":
        import ssl
        c = http.client.HTTPSConnection(s.hostname, s.port or 443, timeout=timeout, context=ssl.create_default_context())
    elif s.scheme == "http" and HP_TEST_HTTP and s.hostname == "127.0.0.1":
        c = http.client.HTTPConnection(s.hostname, s.port or 80, timeout=timeout)
    else:
        raise HpErr("url", url[:80])
    return c, (s.path or "/") + ("?" + s.query if s.query else "")


def _hp_api(method, path, data=None):
    """one call of the web space API with the key; never follows a redirect -> (status, body ≤ 1 MB)"""
    base, key = hp_base_ok(CFG.get("hp_base")), str(CFG.get("hp_key") or "")
    if not base:
        raise HpErr("url")
    if not key:
        raise HpErr("nokey")
    try:
        c, p = _hp_conn(base + path, 30)
        h = {"Authorization": "Bearer " + key, "User-Agent": "MoveEye/" + APP_VERSION}
        if method != "GET":
            h["X-KV"] = "1"
        c.request(method, p, body=data, headers=h)
        r = c.getresponse()
        b = r.read(1 << 20)
        c.close()
    except HpErr:
        raise
    except Exception as e:
        raise HpErr("net", e.__class__.__name__)
    _hp_status(r.status, b)
    return r.status, b


def _hp_status(code, b=b""):
    if 300 <= code < 400:
        raise HpErr("redirect", code)
    if code in (401, 403):
        raise HpErr("key", code)
    t = b.decode("utf-8", "replace").lower() if isinstance(b, bytes) else ""
    if code == 507 or (code in (413, 400, 409) and re.search(r"quota|space|full|speicher|voll", t)):
        raise HpErr("quota", code)
    if code == 413:
        raise HpErr("large", code)
    if code >= 500:
        raise HpErr("http5", code)
    if code >= 400:
        raise HpErr("http", f"{code} {_hp_clean(t)[:60]}")


def _hp_norm(p):
    p = str(p or "").lstrip("/")
    return p[8:] if p.startswith("moveeye/") else p


def hp_list():
    """the files on the web space -> ({path: {"size": n|None, "sha": hex|None}}, used bytes)"""
    _c, b = _hp_api("GET", "/api/moveeye/files")
    try:
        d = json.loads(b.decode("utf-8"))
    except ValueError:
        raise HpErr("http", "list: no JSON")
    rows = d if isinstance(d, list) else next((d[k] for k in ("files", "items", "list") if isinstance(d.get(k), list)), []) if isinstance(d, dict) else []
    out = {}
    for e in rows[:5000]:
        e = {"path": e} if isinstance(e, str) else e
        if not isinstance(e, dict):
            continue
        p = _hp_norm(e.get("path") or e.get("name") or e.get("key"))
        sz, sh = e.get("size"), str(e.get("sha256") or e.get("sha") or e.get("hash") or "").lower()
        if p:
            out[p] = {"size": sz if isinstance(sz, int) else None, "sha": sh if re.fullmatch(r"[0-9a-f]{64}", sh) else None}
    used = d.get("used") if isinstance(d, dict) and isinstance(d.get("used"), int) else sum(v["size"] or 0 for v in out.values())
    return out, used


# ---- the content -------------------------------------------------------------------------------------------------------------
def hp_funk_files():
    """the 7 files of the PWA «Handy-Funkgerät» - the same bytes as funk/ in the repository (werkzeuge/funk_pwa.py);
    4.0.0: + stego.js (the page loads it for «🔏 Bild», 639zzzzc STEGO_JS)"""
    import base64
    import hashlib
    html = funk_page("pwa").encode("utf-8")
    js = STEGO_JS.encode("utf-8")
    ver = hashlib.sha256(html + js).hexdigest()[:12]
    man = {"name": "Handy-Funkgerät", "short_name": "Funk", "description": "Morse und das eigene Protokoll mit zwei Tönen über ein Handfunkgerät (MoveEye)",
           "lang": "de", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#000000", "theme_color": "#000000",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
    out = {"index.html": html, "manifest.webmanifest": (json.dumps(man, ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
           "sw.js": HP_FUNK_SW_JS.replace("@VER@", ver).encode("utf-8"), "stego.js": js}
    try:
        out.update({k: base64.b64decode(v) for k, v in json.loads(HP_FUNK_PNG).items()})
    except (ValueError, TypeError):
        pass                                               # without the data zip: no symbols (the page itself still works)
    return out


def _hp_item(path, data):
    import hashlib
    import io
    return {"path": path, "size": len(data), "sha": hashlib.sha256(data).hexdigest(), "get": lambda d=data: io.BytesIO(d)}


HP_START = "index.html"                                    # the start page: only with the switch hp_start_on
HP_PARTS = ("start", "funk", "sim", "info", "spiele")       # the parts, each with its switch hp_<part>_on (22.11.2026: + info, 22.12.2026: + spiele)
_HP_PART_DIR = {"start": "", "funk": "Funk/", "sim": "Sim/", "info": "Info/", "spiele": "Spiele/"}   # the address of each part (below /moveeye/)
HP_BILD_DIR = "Startbilder/"                                # the pictures of the start page (02.01.2027; 639zzzzf: + the owner's own photos)
HP_BILD_NAMEN = ("welt-gamen", "welt-testen", "kachel-grossvater", "kachel-spiele", "kachel-moveeye", "kachel-sim", "kachel-labor")   # 639zzzh_bilder
HP_KACHEL_BILD = {"g": "kachel-grossvater", "p": "kachel-spiele", "m": "kachel-moveeye", "s": "kachel-sim", "r": "kachel-labor"}
HP_INFO = "Info/index.html"                                 # the visitor page (product page of /info/, 620)
_HP_INFO_CACHE = {}


def hp_info_ver():
    """19.12.2026 (owner): the homepage has the same page as /info/ - version 2, version 1 only with the switch in Entwickler"""
    return info_ver("x") if "info_ver" in globals() else 1


def hp_info_own():
    """the own pictures of the product page (of the version /info/ shows) for the web space: {slot: bytes} (empty when switched off or none)"""
    if not CFG.get("hp_info_own") or "pbild_meta" not in globals():
        return {}
    out, v = {}, hp_info_ver()
    for k in pbild_meta(v):
        try:
            with open(os.path.join(pbild_dir(v), k + ".webp"), "rb") as f:
                out[k] = f.read()
        except OSError:
            pass
    return out


def hp_info_page():
    """the product page for the web space: the page /info/ shows (620: info_html(web=True) - version 2, version 1 only with the
    switch), same filters (languages of v2), without the device parts (INFO_WEB_SKIP) - no own pictures under /info/bild…, no
    contact address, no sender to /info/ask; HP_INFO_WEB_JS hides «✕» and turns «Send» into «Copy the text» -> bytes or b"" """
    ver = hp_info_ver()
    src = globals().get("INFO2_HTML_GZ") if ver == 2 else INFO_HTML_GZ
    if not src:
        return b""
    own = hp_info_own()
    key = (id(src), ver, json.dumps({k: pbild_meta(ver).get(k) for k in sorted(own)}, sort_keys=True) if own else "",
           len(INFO_FILTERS) if "INFO_FILTERS" in globals() else 0)
    if _HP_INFO_CACHE.get("id") != key:                      # built once per program run / change of version or own pictures
        try:
            h = info_html(ver, web=True)
        except Exception:
            return b""
        if own:                                              # 23.11.2026: the owner's own pictures, next to the page (Info/bild/)
            h = pbild_apply(h, "bild/", ver)
        inj = '<style>[data-mw-exit]{display:none!important}</style>'
        h = h.replace("</head>", inj + "</head>", 1)
        h = h.replace("</body>", "<script>" + HP_INFO_WEB_JS + "</script></body>", 1) if "</body>" in h else h + "<script>" + HP_INFO_WEB_JS + "</script>"
        _HP_INFO_CACHE.update(id=key, page=h.encode("utf-8"))
    return _HP_INFO_CACHE["page"]


def hp_part_on(part):
    v = CFG.get("hp_" + part + "_on")
    if part == "spiele" and v not in (0, 1):               # not chosen by hand: together with the start page
        v = CFG.get("hp_start_on")
    return bool(v)


def hp_start_on():
    return hp_part_on("start")


def hp_part(p):
    """the part a path on the web space belongs to: "start", "funk", "sim", "info" or None"""
    return "start" if p == HP_START or p.startswith(HP_BILD_DIR) else "funk" if p.startswith("Funk/") else "sim" if p.startswith(("Sim/", HP_ROBOTER_DIR, HP_GV_DIR)) \
        else "info" if p.startswith("Info/") else "spiele" if p.startswith(HP_SPIELE_DIR) else None


def hp_any_on():
    return any(hp_part_on(x) for x in HP_PARTS)


def hp_fixed_items():
    out = [_hp_item(HP_START, hp_index_html().encode("utf-8"))] + hp_bild_items() if hp_part_on("start") else []
    if hp_part_on("funk"):
        out += [_hp_item("Funk/" + n, b) for n, b in sorted(hp_funk_files().items())]
    out += [_hp_item("Sim/test.html", HP_TEST_HTML.encode("utf-8"))] if hp_part_on("sim") else []
    info = hp_info_page() if hp_part_on("info") else b""
    if not info:
        return out
    return out + [_hp_item(HP_INFO, info)] + [_hp_item("Info/bild/%s.webp" % k, b) for k, b in sorted(hp_info_own().items())]


def hp_sim_check(p):
    """the browser simulator package -> (names, "" or the english reason); same rules as werkzeuge/sim_web_paket.py"""
    import zipfile
    try:
        with zipfile.ZipFile(p) as z:
            inf = z.infolist()
            names = [i.filename for i in inf]
            if len(inf) > 16 or any(not _HP_NAME_RE.match(i.filename) or i.file_size > HP_MAX_FILE for i in inf):
                return [], "a name or a size is not allowed"
            if sum(i.file_size for i in inf) > 400 * 1024 * 1024 or not set(HP_SIM_NAMES[:5]) <= set(names):
                return [], "files missing or too large"
            if b"`${loadPath}_audio_worklet.js`" not in z.read("index.js"):
                return [], "index.js does not load index_audio_worklet.js"
            return names, ""
    except Exception as e:
        return [], "no valid zip (%s)" % e.__class__.__name__


def hp_sim_items(fetch=True):
    """the files of Sim/ from the signed «sim-web.zip» -> (items, None or a note (english key, detail))"""
    sim_manifest_load()
    if not (SIM3D_WEB["size"] and SIM3D_WEB["sha256"]):
        return [], ("The browser simulator is not released yet – Sim/ only gets the test page.", "")
    return _hp_pkg_items(SIM3D_WEB, SIM3D_WEB_DL, "Sim/", "simsha", fetch)


# Besitzer 28.11.2026: the robot lab as a page of its own - the small web export «Roboter-Labor Web» (roboter-web.zip, signed
# as «sim.anhang.roboter», Teil 300) in the folder Roboter/, same rules as Sim/ and part of the switch «Simulator» (hp_sim_on).
# It lies in the same protected area as the start page (the host's Basic Auth over /moveeye/ - ONE login), loads only files of
# its own folder (no /demo/simtun, nothing of Sim/), so the owner can later make just this folder public at the host. The tile
# «🤖 Roboter-Labor» points to Roboter/ as soon as the package is released, before to Sim/?roboter=1 as until now.
HP_ROBOTER_DIR = "Roboter/"


def hp_roboter_web():
    """the robot lab of its own (roboter-web.zip) is released (signed) - Roboter/ gets it and the tile points there"""
    sim_manifest_load()
    return bool(SIM3D_ROBOTER["size"] and SIM3D_ROBOTER["sha256"])


def hp_robo_items(fetch=True):
    """the files of Roboter/ from the signed «roboter-web.zip» -> (items, None or a note); nothing before it is released"""
    if not hp_roboter_web():
        return [], None
    return _hp_pkg_items(SIM3D_ROBOTER, SIM3D_ROBOTER_DL, HP_ROBOTER_DIR, "robosha", fetch)


# Besitzer 29.11.2026: the game «Die Karte des Grossvaters» as a page of its own - the web export «Grossvater Web»
# (grossvater-web.zip, signed as «sim.anhang.grossvater», Teil 300) in the folder Grossvater/, the same way as Roboter/: same
# rules as Sim/, part of the switch «Simulator», in the same protected area (ONE login), only files of its own folder. The game
# tile (▶ Ganzes Spiel + the chapter chips) points to Grossvater/ (Grossvater/?kapitel=N) as soon as the package is released,
# before to Sim/?grossvater=1 as until now. The game state stays in the browser (the same project as Sim/: the same storage).
HP_GV_DIR = "Grossvater/"


def hp_grossvater_web():
    """the game of its own (grossvater-web.zip) is released (signed) - Grossvater/ gets it and the tile points there"""
    sim_manifest_load()
    return bool(SIM3D_GROSSVATER["size"] and SIM3D_GROSSVATER["sha256"])


def hp_gv_items(fetch=True):
    """the files of Grossvater/ from the signed «grossvater-web.zip» -> (items, None or a note); nothing before it is released"""
    if not hp_grossvater_web():
        return [], None
    return _hp_pkg_items(SIM3D_GROSSVATER, SIM3D_GROSSVATER_DL, HP_GV_DIR, "gvsha", fetch)


def _hp_pkg_items(pk, dl, prefix, ckey, fetch):
    """the files of a signed browser package (sim-web.zip / roboter-web.zip) below prefix -> (items, None or a note)"""
    import hashlib
    import zipfile
    if not sim3d_ready(pk) and fetch:
        HP["busy"] = "fetching the browser simulator"
        sim3d_fetch(pk, dl)
        while dl["running"] and not HP["cancel"]:
            time.sleep(0.5)
    if not sim3d_ready(pk):
        return [], ("Browser simulator: download failed", _hp_clean(dl.get("msg"))) if fetch else None
    p = sim3d_path(pk)
    st = hp_state()
    c = st.get(ckey) if isinstance(st.get(ckey), dict) else {}
    tag = [pk["sha256"], os.path.getsize(p), int(os.path.getmtime(p))]
    if c.get("tag") != tag:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        if h.hexdigest() != pk["sha256"]:
            return [], ("Browser simulator: package is wrong", "checksum")
        names, why = hp_sim_check(p)
        if why:
            return [], ("Browser simulator: package is wrong", why)
        files = {}
        with zipfile.ZipFile(p) as z:
            for n in names:
                h = hashlib.sha256()
                with z.open(n) as f:
                    for b in iter(lambda: f.read(1 << 20), b""):
                        h.update(b)
                files[n] = [z.getinfo(n).file_size, h.hexdigest()]
        c = {"tag": tag, "files": files}
        st[ckey] = c
        hp_save(st)

    def opener(n):
        z = zipfile.ZipFile(p)
        f = z.open(n)
        f.close_zip = z
        return f
    return [{"path": prefix + n, "size": v[0], "sha": v[1], "get": lambda n=n: opener(n)} for n, v in sorted(c["files"].items())], None


# ---- the games (22.12.2026): Spiele/ from HP_SPIELE_PKG["file"] ---------------------------------------------------------------
HP_SPIELE_DIR = "Spiele/"
HP_SPIELE_BASE = ""                                          # tests only: another address than the one of the updates
_HP_SPIELE_RE = re.compile(r"^(?:[A-Za-z0-9_-]{1,40}/){0,4}[A-Za-z0-9_-]{1,60}\.[a-z0-9]{1,12}$")
_HP_TL = threading.local()


def hp_spiele_tile():
    """the tile «🎲 Spielecke» of the start page: only when the part is on and lies completely on the web space"""
    v = getattr(_HP_TL, "tile", None)                       # set by hp_publish / hp_content_id for their own thread
    return hp_part_on("spiele") and bool(hp_state().get("sp_ok") if v is None else v)


def _hp_spiele_zip(fetch=True):
    """the package with exactly the checksum of this program (kept in the data folder) -> (path or "", english reason)"""
    import hashlib
    p, pk = os.path.join(DATA_DIR, "spiele_web.zip"), HP_SPIELE_PKG

    def good(q):
        h = hashlib.sha256()
        try:
            with open(q, "rb") as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
        except OSError:
            return False
        return bool(pk["sha256"]) and h.hexdigest() == pk["sha256"]
    if good(p):
        return p, ""
    if not fetch:
        return "", ""
    HP["busy"] = "fetching the games"
    src = str(CFG.get("update_url") or "").strip()
    base = HP_SPIELE_BASE or (src.rsplit("/", 1)[0] + "/" if src.startswith("https://") else SIM3D_BASE)
    tmp, n = p + ".neu", 0
    try:
        with urllib.request.urlopen(_upd_request(base + pk["file"]), timeout=60) as r, open(tmp, "wb") as f:
            for b in iter(lambda: r.read(1 << 16), b""):
                n += len(b)
                if HP["cancel"]:
                    raise HpErr("cancel")
                if n > pk["size"]:
                    break
                f.write(b)
        if n != pk["size"] or not good(tmp):
            return "", "checksum"
        os.replace(tmp, p)
        return p, ""
    except HpErr:
        raise
    except Exception as e:
        return "", e.__class__.__name__
    finally:
        try:
            os.remove(tmp)
        except OSError as e:                                # normal: moved to its place above
            log_quiet("homepage.games_tmp", e, gone_ok=True)


def hp_spiele_items(fetch=True):
    """the files of Spiele/ -> (items, None or a note (english key, detail))"""
    import hashlib
    import zipfile
    p, why = _hp_spiele_zip(fetch)
    if not p:
        return [], ("Games: download failed", why) if fetch else None
    st = hp_state()
    c = st.get("spsha") if isinstance(st.get("spsha"), dict) else {}
    if c.get("tag") != HP_SPIELE_PKG["sha256"]:
        try:
            with zipfile.ZipFile(p) as z:
                inf = [i for i in z.infolist() if not i.is_dir()]
                if len(inf) > 1000 or sum(i.file_size for i in inf) > 100 * 1024 * 1024 or any(not _HP_SPIELE_RE.match(i.filename) for i in inf):
                    return [], ("Games: package is wrong", "name / size")
                c = {"tag": HP_SPIELE_PKG["sha256"], "files": {i.filename: [i.file_size, hashlib.sha256(z.read(i)).hexdigest()] for i in inf}}
        except Exception as e:
            return [], ("Games: package is wrong", e.__class__.__name__)
        st["spsha"] = c
        hp_save(st)

    def opener(n):
        import io
        with zipfile.ZipFile(p) as z:
            return io.BytesIO(z.read(n))
    return [{"path": HP_SPIELE_DIR + n, "size": v[0], "sha": v[1], "get": lambda n=n: opener(n)} for n, v in sorted(c["files"].items())], None


def hp_content_id():
    """what would be published (without fetching anything): changes with a new Funk page, a new signed browser simulator,
    another address, the switches start / funk / sim / info (turning one on uploads that part)"""
    import hashlib
    sim_manifest_load()
    old, _HP_TL.tile = getattr(_HP_TL, "tile", None), True  # the start page as it is AFTER the upload (with the tile of the games)
    try:
        t = "|".join(it["path"] + ":" + it["sha"] for it in hp_fixed_items())
    finally:
        _HP_TL.tile = old
    t += "|sim:" + (str(SIM3D_WEB.get("sha256") or "") if hp_part_on("sim") else "")
    if hp_part_on("sim") and SIM3D_ROBOTER.get("sha256"):  # the robot lab of its own (Roboter/, 28.11.2026)
        t += "|rob:" + str(SIM3D_ROBOTER["sha256"])
    if hp_part_on("sim") and SIM3D_GROSSVATER.get("sha256"):   # the game of its own (Grossvater/, 29.11.2026)
        t += "|gv:" + str(SIM3D_GROSSVATER["sha256"])
    if hp_part_on("spiele"):                                # the games (Spiele/, 22.12.2026)
        t += "|sp:" + HP_SPIELE_PKG["sha256"]
    t += "|on:" + "".join("1" if hp_part_on(x) else "0" for x in HP_PARTS)
    return hashlib.sha256((t + "|" + str(CFG.get("hp_base"))).encode("utf-8")).hexdigest()


# ---- the job (one thread, low priority) ------------------------------------------------------------------------------------------










def _hp_wait_quiet():
    while not hp_quiet():
        HP["wait"] = True
        if HP["cancel"]:
            raise HpErr("cancel")
        time.sleep(2)
    HP["wait"] = False


def _hp_upload_once(it):
    base, key = hp_base_ok(CFG.get("hp_base")), str(CFG.get("hp_key") or "")
    from urllib.parse import quote
    c, p = _hp_conn(base + "/api/moveeye/upload?path=" + quote(it["path"], safe="/"), 120)
    f = it["get"]()
    sent = 0
    try:
        c.putrequest("POST", p)
        for k, v in (("Authorization", "Bearer " + key), ("X-KV", "1"), ("Content-Type", "application/octet-stream"),
                     ("Content-Length", str(it["size"])), ("User-Agent", "MoveEye/" + APP_VERSION)):
            c.putheader(k, v)
        c.endheaders()
        for b in iter(lambda: f.read(256 * 1024), b""):
            if HP["cancel"]:
                raise HpErr("cancel")
            if not hp_quiet():
                raise HpErr("alarm")
            c.send(b)
            sent += len(b)
            HP["prog"]["bytes"] = HP["prog"].get("base", 0) + sent
        r = c.getresponse()
        body = r.read(65536)
    except HpErr:
        raise
    except Exception as e:
        raise HpErr("net", e.__class__.__name__)
    finally:
        try:
            f.close(); getattr(f, "close_zip", None) and f.close_zip.close()
        except Exception:
            pass
        c.close()
    _hp_status(r.status, body)
    try:
        got = _hp_norm(json.loads(body.decode("utf-8")).get("path"))
    except Exception:
        got = ""
    return got if got and got != it["path"] else ""


def _hp_put(it):
    n = 0
    while True:
        _hp_wait_quiet()
        try:
            return _hp_upload_once(it)
        except HpErr as e:
            if e.kind == "alarm":
                continue                                    # not counted: the file again after the alarm
            n += 1
            if e.kind not in ("net", "http5") or n >= HP_TRIES:
                raise
            HP["msg"] = "retry"
            time.sleep(HP_RETRY[min(n - 1, len(HP_RETRY) - 1)])


def _hp_ours(p):
    return p == "index.html" or p.startswith((HP_BILD_DIR, "Funk/", "Sim/", "Info/", HP_ROBOTER_DIR, HP_GV_DIR, HP_SPIELE_DIR))


def hp_publish(auto=False):
    try:
        return _hp_publish(auto)
    finally:
        _HP_TL.tile = None


def _hp_publish(auto):
    cid = hp_content_id()
    HP.update(busy="comparing", prog={}, msg="")
    sp, note_s = hp_spiele_items(True) if hp_part_on("spiele") else ([], None)   # first: the start page shows the tile only with the games
    _HP_TL.tile = True if sp else None                      # no package now: the tile stays when an older one is complete there
    HP["busy"] = "comparing"
    st = hp_state()
    items = hp_fixed_items()
    sim, note = hp_sim_items(True) if hp_part_on("sim") else ([], None)
    items += sim
    rob, note_r = hp_robo_items(True) if hp_part_on("sim") else ([], None)
    items += rob
    gv, note_g = hp_gv_items(True) if hp_part_on("sim") else ([], None)
    items += gv
    items = [it for it in items if it["path"] != HP_START] + sp + [it for it in items if it["path"] == HP_START]   # the start page last
    note = note or note_r or note_g or note_s
    st = hp_state()                                         # with the lists of the packages just read (simsha, spsha …)
    if HP["cancel"]:
        raise HpErr("cancel")
    remote, used = hp_list()
    up = st.get("up") if isinstance(st.get("up"), dict) else {}
    plan = []
    for it in items:
        r, m = remote.get(it["path"]), up.get(it["path"])
        same = r is not None and r["size"] in (None, it["size"]) and (r["sha"] == it["sha"] if r["sha"] else m == [it["size"], it["sha"]])
        if not same:
            plan.append(it)
    for it in plan:
        if it["size"] > HP_MAX_FILE:
            raise HpErr("large", it["path"])
    if used - sum((remote.get(it["path"]) or {}).get("size") or 0 for it in plan) + sum(it["size"] for it in plan) > HP_MAX_TOTAL:
        raise HpErr("quota")
    tot = sum(it["size"] for it in plan)
    HP.update(busy="uploading", prog={"i": 0, "n": len(plan), "bytes": 0, "total": tot, "base": 0})
    ren, bad_sp = [], False
    for i, it in enumerate(plan):
        HP["prog"].update(i=i + 1, file=it["path"], base=sum(x["size"] for x in plan[:i]))
        if bad_sp and it["path"].startswith((HP_SPIELE_DIR, HP_START)):
            continue
        try:
            got = _hp_put(it)
        except HpErr as e:                                  # one file of the games refused (e.g. its type): the other parts go on
            if e.kind != "http" or not it["path"].startswith(HP_SPIELE_DIR):
                raise
            bad_sp, _HP_TL.tile, note = True, False, ("Games: the web space refused a file", it["path"] + " " + e.detail)
            st.pop("sp_ok", None)
            continue
        if got:
            ren.append(it["path"] + " → " + got)
        up[it["path"]] = [it["size"], it["sha"]]
        st["up"] = up
        hp_save(st)
    if bad_sp and hp_part_on("start"):                      # the start page without the tile of the games
        it = next(x for x in hp_fixed_items() if x["path"] == HP_START)
        items = [x for x in items if x["path"] != HP_START] + [it]
        if up.get(HP_START) != [it["size"], it["sha"]]:
            _hp_put(it)
            up[HP_START] = [it["size"], it["sha"]]
    paths = {it["path"] for it in items}
    # a part whose switch is off: never deleted, its entries in the own list stay as they are
    gone = [p for p in list(up) if p not in paths and _hp_ours(p) and hp_part_on(hp_part(p))
            and (sp and not bad_sp or not p.startswith(HP_SPIELE_DIR))]   # package of the games not there: the files on the web space stay
    for p in gone:
        from urllib.parse import quote
        if p in remote:
            _hp_api("DELETE", "/api/moveeye/files?path=" + quote(p, safe="/"))
        up.pop(p, None)
    st.update(up=up, done_id=cid, fail=None, last={"t": int(time.time()), "up": len(plan), "same": len(items) - len(plan), "gone": len(gone),
                                                   "bytes": tot, "note": note, "ren": ren[:5], "auto": bool(auto)})
    if sp and not bad_sp:
        st["sp_ok"] = HP_SPIELE_PKG["sha256"]
    if bad_sp or note_s:                                    # the games are missing: automatically again after 6 h
        st.update(done_id=None, fail={"id": cid, "t": int(time.time())})
    hp_save(st)
    HP["planned"] = {it["path"] for it in plan}
    log_event("sys", f"Homepage: {len(plan)} files uploaded, {len(items) - len(plan)} unchanged, {len(gone)} deleted" + (" (automatic)" if auto else ""))
    return items


def _hp_job(kind, auto):
    try:
        try:
            os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), 19)     # this thread only (Linux)
        except (AttributeError, OSError):
            pass
        items = hp_publish(auto) if kind == "publish" else None
        HP["busy"] = "checking"
        hp_check(items)
    except HpErr as e:
        HP["err"] = e.kind if e.kind != "cancel" else ""
        HP["msg"] = "cancel" if e.kind == "cancel" else _hp_clean(e.detail)
        if e.kind != "cancel":
            log_event("sys", "Homepage: " + {"key": "upload key wrong", "quota": "web space full", "large": "file too large"}.get(
                e.kind, "stopped") + f" ({e.kind} {_hp_clean(e.detail)})"[:120])
            if kind == "publish":
                st = hp_state()
                st["fail"] = {"id": hp_content_id(), "t": int(time.time())}
                hp_save(st)
    except Exception as e:
        HP.update(err="error", msg=e.__class__.__name__)
        log_event("sys", "Homepage: error " + e.__class__.__name__)
    finally:
        HP.update(busy="", wait=False, prog={})


def hp_start(kind, auto=False):
    with HP["lock"]:
        if HP["busy"]:
            return False
        HP.update(busy="starting", cancel=False, err="", msg="")
    threading.Thread(target=_hp_job, args=(kind, auto), daemon=True, name="homepage").start()
    return True


def hp_auto_tick(now=None):
    """«nach jedem Update automatisch»: only when the content changed since the last publish (and not right after a failure)"""
    now = now or time.time()
    if not (CFG.get("hp_auto") and CFG.get("hp_key") and hp_base_ok(CFG.get("hp_base")) and hp_any_on()) or HP["busy"] or not hp_quiet():
        return False
    st = hp_state()
    if now - float(st.get("t_man") or 0) > 6 * 3600:
        try:
            src = CFG["update_url"].strip()
            sim_manifest_refresh(src.rsplit("/", 1)[0] + "/" if src.startswith("https://") else SIM3D_BASE, 6 * 3600)
        except Exception:
            pass
        st["t_man"] = int(now)
        hp_save(st)
    cid = hp_content_id()
    f = st.get("fail") or {}
    if cid == st.get("done_id") or (f.get("id") == cid and now - float(f.get("t") or 0) < 6 * 3600):
        return False
    return hp_start("publish", auto=True)


def _hp_worker():
    time.sleep(180)
    while True:
        try:
            hp_auto_tick()
        except Exception as e:
            log_event("sys", "Homepage: automatic comparison: " + e.__class__.__name__)
        time.sleep(HP_TICK)


# ---- the check of the public addresses ----------------------------------------------------------------------------------------
def _hp_src_ok(lst, origin):
    origin = origin.lower()
    host = origin.split("//", 1)[-1]
    return any(x in ("*", "'self'", "https:", origin, origin + "/", host) for x in lst) and lst != ["'none'"]


def hp_csp(h, origin):
    """problems of a Content-Security-Policy for this page: [(english key, detail)]"""
    out = []
    for pol in str(h or "").split(","):
        d = {}
        for part in pol.split(";"):
            t = part.strip().split()
            if t:
                d.setdefault(t[0].lower(), [x.lower() for x in t[1:]])
        c = d.get("connect-src", d.get("default-src"))
        if c is not None and not _hp_src_ok(c, origin):
            out.append(("connect-src blocks fetch() – the page cannot load its files («Load failed»)", " ".join(c) or "'none'"))
        s = d.get("script-src", d.get("default-src"))
        if s is not None:
            if not _hp_src_ok(s, origin):
                out.append(("script-src blocks the scripts of this address", " ".join(s) or "'none'"))
            if "'wasm-unsafe-eval'" not in s and "'unsafe-eval'" not in s:
                out.append(("script-src without 'wasm-unsafe-eval' – WebAssembly does not start", " ".join(s)))
            if "'unsafe-inline'" not in s and not any(x.startswith(("'nonce-", "'sha")) for x in s):
                out.append(("script-src without 'unsafe-inline' – the start script of the page is blocked", ""))
        if "sandbox" in d:
            out.append(("CSP sandbox – the page runs restricted", " ".join(d["sandbox"])))
    return out


def hp_probe(url, want=None, origin=""):
    """one public address: follows redirects itself (at most 5) -> a row for the page"""
    import hashlib
    row = {"url": url, "chain": [], "probs": []}
    try:
        for _ in range(6):
            c, p = _hp_conn(url, 30)
            c.request("GET", p, headers={"User-Agent": "MoveEye/" + APP_VERSION, "Cache-Control": "no-cache"})
            r = c.getresponse()
            if r.status in (301, 302, 303, 307, 308) and r.getheader("Location"):
                from urllib.parse import urljoin
                url = urljoin(url, r.getheader("Location"))
                row["chain"].append(f"{r.status} → {_hp_clean(url)[:120]}")
                c.close()
                continue
            break
        else:
            raise HpErr("loop")
        H = {k: _hp_clean(r.getheader(k) or "")[:300] for k in ("Content-Type", "Content-Length", "Content-Security-Policy", "WWW-Authenticate",
                                                                 "X-Content-Type-Options", "Cross-Origin-Embedder-Policy",
                                                                 "Cross-Origin-Opener-Policy", "Cross-Origin-Resource-Policy")}
        exp = want.get("size") if want else None
        small = want is None or (exp is not None and exp <= 2 * 1024 * 1024)
        cl = H["Content-Length"] if H["Content-Length"].isdigit() else ""
        h, n, head = hashlib.sha256(), 0, b""
        lim = (3 << 20) + (exp or 0) if small else (exp or 300 << 20) + (1 << 20)
        while n < lim:
            b = r.read(1 << 16)
            if not b:
                break
            if len(head) < 16:
                head += b[:16]
            h.update(b); n += len(b)
            if not small and cl:
                break                                       # a large file: its length from the header, the start for the check
        c.close()
        size = int(cl) if (not small and cl) else n
        row.update(status=r.status, size=size, type=H["Content-Type"], headers={k: v for k, v in H.items() if v})
    except HpErr:
        row.update(status=0, size=0, type="", headers={}); row["probs"].append(("too many redirects", ""))
        return row
    except Exception as e:
        row.update(status=0, size=0, type="", headers={}); row["probs"].append(("no connection", e.__class__.__name__))
        return row
    P = row["probs"]
    fin = re.match(r"^[a-z]+://[^/]+", url)
    if row["chain"] and fin and fin.group(0) != origin:
        P.append(("redirected to another address – fetch() and WebAssembly often fail there", fin.group(0)))
    if r.status == 401 and H["WWW-Authenticate"]:          # protected by the host (password): fine, the content is not checkable
        row["locked"] = True
        return row
    if r.status != 200:
        P.append(("answer {code} instead of 200", str(r.status)))
        return row
    ext = want["path"].rsplit(".", 1)[-1] if want else "html"
    ok_t = _HP_TYPES.get(ext)
    ct = row["type"].split(";")[0].strip().lower()
    if ok_t and ct not in ok_t:
        P.append(("type {t} – expected {e}", f"{ct or '?'}|{ok_t[0]}"))
        if ext == "js" and H["X-Content-Type-Options"].lower() == "nosniff":
            P.append(("wrong type and nosniff – the browser refuses the script", ""))
    if want and want.get("size") is not None and row["size"] != want["size"]:
        P.append(("size {a} instead of {b}", f"{row['size']}|{want['size']}"))
    elif want and small and want.get("sha") and h.hexdigest() != want["sha"]:
        P.append(("content differs from the file of MoveEye", ""))
    if ext == "wasm" and head[:4] != b"\0asm" and not re.search(r"(^|/)index_pck\d{1,2}\.wasm$", want["path"] if want else ""):   # pack parts (sim_web_paket.py): .wasm only for the type
        P.append(("not a WebAssembly file", ""))
    if H["Content-Security-Policy"] and (ext == "html" or ct == "text/html"):
        P += hp_csp(H["Content-Security-Policy"], origin)
    return row


def hp_check(items=None):
    pub = hp_public_url()                                   # hp_public or <hp_base>/moveeye/ - never with a password
    if not pub:
        raise HpErr("url")
    origin = re.match(r"^[a-z]+://[^/]+", pub).group(0)
    if items is None:
        items = hp_fixed_items() + ((hp_sim_items(False)[0] or [{"path": "Sim/" + n, "size": None, "sha": None} for n in HP_SIM_NAMES])
                                    if hp_part_on("sim") else [])
        if hp_part_on("sim") and hp_roboter_web():      # Roboter/ (28.11.2026): only once it is released
            items += hp_robo_items(False)[0] or [{"path": HP_ROBOTER_DIR + n, "size": None, "sha": None} for n in HP_SIM_NAMES]
        if hp_part_on("sim") and hp_grossvater_web():   # Grossvater/ (29.11.2026): only once it is released
            items += hp_gv_items(False)[0] or [{"path": HP_GV_DIR + n, "size": None, "sha": None} for n in HP_SIM_NAMES]
        if hp_part_on("spiele") and hp_state().get("sp_ok"):
            items += hp_spiele_items(False)[0]
    else:                                                   # right after the upload: of the games only the new files and the pages
        items = [it for it in items if not it["path"].startswith(HP_SPIELE_DIR) or it["path"].endswith(".html") or it["path"] in HP.get("planned", ())]
    from urllib.parse import quote
    rows = []
    for x in HP_PARTS:                                      # a part that is switched off is not checked (its address and files)
        if not hp_part_on(x):
            rows.append({"path": _HP_PART_DIR[x] or "/", "off": x, "url": "", "chain": [], "probs": [], "status": 0, "size": 0, "type": "",
                         "headers": {}})
    items = [it for it in items if hp_part(it["path"]) is None or hp_part_on(hp_part(it["path"]))]
    probe = [{"path": _HP_PART_DIR[x]} for x in HP_PARTS if hp_part_on(x)] + list(items)
    n_sp, b_sp, bad_sp = 0, 0, 0                            # the games: about 330 files -> one row, and one per problem (at most 12)
    for i, it in enumerate(probe):
        HP["prog"] = {"i": i + 1, "n": len(probe), "file": it["path"] or "/"}
        if HP["cancel"]:
            raise HpErr("cancel")
        want = {"path": it["path"], "size": it.get("size"), "sha": it.get("sha")} if it["path"] and not it["path"].endswith("/") else None
        row = hp_probe(pub + quote(it["path"], safe="/"), want, origin)
        row["path"] = it["path"] or "/"
        if it["path"].startswith(HP_SPIELE_DIR):            # the games run in a sandbox too (games/web/web.js) and without WebAssembly
            row["probs"] = [x for x in row["probs"] if not x[0].startswith(("CSP sandbox", "script-src without 'wasm", "connect-src blocks"))]
            if it["path"] != HP_SPIELE_DIR and not row["probs"]:
                n_sp, b_sp = n_sp + 1, b_sp + row["size"]
                continue
            bad_sp += bool(row["probs"])
            if bad_sp > 12:
                continue
        rows.append(row)
    if n_sp:
        rows.append({"path": "%s… (%d)" % (HP_SPIELE_DIR, n_sp), "url": "", "chain": [], "probs": [], "status": 200, "size": b_sp, "type": "html, js, …", "headers": {}})
    st = hp_state()
    st["check"] = {"t": int(time.time()), "rows": rows}
    for r in rows:                                          # changed on the web space: the next publish uploads it again
        if any(k.startswith(("size {a}", "content differs", "answer {code}")) for k, _ in r["probs"]):
            (st.get("up") or {}).pop(r["path"], None)
    hp_save(st)
    bad = sum(1 for r in rows if r["probs"])
    log_event("sys", f"Homepage: {len(rows)} public addresses checked, {bad} with problems")
    return rows


# ---- state for the page (never the key) ---------------------------------------------------------------------------------------
def hp_status():
    """for the page (raw english keys, the page translates and formats them: HP_FMT_JS) - never the key"""
    st, p, pk = hp_state(), HP["prog"], SIM3D_WEB
    return {"ok": True, "key_set": bool(CFG.get("hp_key")), "base": CFG.get("hp_base") or "", "auto": bool(CFG.get("hp_auto")),
            "start_on": hp_part_on("start"), "funk_on": hp_part_on("funk"), "sim_on": hp_part_on("sim"), "info_on": hp_part_on("info"), "spiele_on": hp_part_on("spiele"),
            "info_own": bool(CFG.get("hp_info_own")), "busy": HP["busy"], "wait": HP["wait"], "prog": {k: p.get(k) for k in ("i", "n", "bytes", "total", "file")} if p.get("n") else None,
            "err": [HP["err"], HP["msg"]] if HP["err"] else None, "cancelled": HP["msg"] == "cancel", "last": st.get("last"),
            "check": st.get("check"), "public": hp_public_url(), "public_set": hp_public_ok(CFG.get("hp_public")),
            "sim": {"ver": pk["version"] if pk["size"] else "", "ready": bool(pk["size"]) and sim3d_ready(pk)}}


def hp_action(d, lang=None):
    """POST /api/homepage -> (ok, english error)"""
    a = str(d.get("action") or "")
    if a == "key":
        k = str(d.get("key") or "").strip()
        if not re.fullmatch(r"[\x21-\x7e]{8,512}", k):
            return False, "The key: 8 to 512 signs, no spaces."
        CFG["hp_key"] = k
        st = hp_state(); st.pop("fail", None); hp_save(st)
        save_settings()
        log_event("sys", "Homepage: upload key set")
        return True, ""
    if a == "key_del":
        CFG["hp_key"] = ""
        save_settings()
        log_event("sys", "Homepage: upload key deleted")
        return True, ""
    if a == "base":
        b = hp_base_ok(d.get("base"))
        if not b:
            return False, "Only https addresses."
        if b != CFG.get("hp_base"):
            CFG.update(hp_base=b, hp_key="")                # the key belongs to exactly this web space
            st = hp_state(); st.pop("up", None); st.pop("check", None); hp_save(st)
            save_settings()
            log_event("sys", "Homepage: address changed, upload key deleted")
        return True, ""
    if a == "public":                                       # not part of the upload: the key stays
        v = str(d.get("public") or "").strip()
        pub = hp_public_ok(v) if v else ""
        if v and not pub:
            return False, "Only https addresses, without user name or password."
        if pub != (CFG.get("hp_public") or ""):
            CFG["hp_public"] = pub
            st = hp_state(); st.pop("check", None); hp_save(st)
            save_settings()
            log_event("sys", "Homepage: public address " + ("set" if pub else "cleared"))
        return True, ""
    if a == "auto":
        CFG["hp_auto"] = bool(d.get("on"))
        save_settings()
        return True, ""
    if a == "info_own":                                     # 23.11.2026: own pictures on the web space
        CFG["hp_info_own"] = bool(d.get("on"))
        save_settings()
        log_event("sys", "Homepage: own pictures on the visitor page " + ("on" if CFG["hp_info_own"] else "off"))
        return True, ""
    if a in ("start_on", "funk_on", "sim_on", "info_on", "spiele_on"):
        CFG["hp_" + a] = bool(d.get("on")) if a != "spiele_on" else int(bool(d.get("on")))
        save_settings()
        log_event("sys", "Homepage: " + {"start_on": "start page", "funk_on": "phone radio", "sim_on": "simulator", "info_on": "visitor page", "spiele_on": "games"}[a] + (
            " on" if CFG["hp_" + a] else " off"))
        return True, ""
    if a in ("publish", "check"):
        if a == "publish" and not CFG.get("hp_key"):
            return False, "No upload key set."
        if a == "publish" and not hp_any_on():
            return False, "Nothing chosen – switch on at least one part."
        return (True, "") if hp_start(a) else (False, "busy - try again")
    if a == "cancel":
        HP["cancel"] = True
        return True, ""
    return False, "unknown action"


def _639zzzh_homepage_routes(app, reply, body):            # + 639zzzh: /homepage and /api/homepage (only the administrator)
    from flask import Response, request, g

    @app.route("/api/homepage", methods=["GET", "POST"])
    def api_homepage():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if not qrk_admin_ok(g):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            if d.get("key") and seclogin_plain(request):
                url = seclogin_url(request).split("/api/")[0] + "/"
                return reply({"ok": False, "error": tr("For your safety a password can only be set over the secure page", L) + ": " + url}, 403)
            ok, err = hp_action(d, L)
            if not ok:
                return reply(dict(hp_status(), ok=False, error=tr(err, L)), 400)
        return reply(hp_status())

    @app.route("/homepage")
    def homepage_page():
        if not qrk_admin_ok(g):
            return reply({"ok": False, "error": tr("Only for the administrator", norm_lang(request.args.get("lang")))}, 403)
        return Response(render_page(HP_PAGE, "more").replace("/*HPFMT*/", HP_FMT_JS, 1).replace("/*HPDE*/", "Object.assign(I18N.de, " + json.dumps(
            _HP_DE, ensure_ascii=False).replace("</", "<\\/") + ");", 1), mimetype="text/html", headers={"Cache-Control": "no-store"})

    if not HP["run"]:
        HP["run"] = True
        threading.Thread(target=_hp_worker, daemon=True, name="homepage-auto").start()


ROUTE_HOOKS.append(_639zzzh_homepage_routes)              # Phase 2 (P8a): the web routes of this part, in part order (550)


# 19.12.2026 (owner, task homepage-entwickler): no entry under «Mehr» any more (web and window) - the way in is the card «🌐 Homepage»
# in Einstellungen › System & Updates › Entwickler (MZ_CARDS group «dev», 639zzzzzzzzz; window 639zzzzzzzzzz), with «Upload key, publish ›».


# ---- texts (English key: Deutsch, français, italiano, rumantsch) -------------------------------------------------------------------
HP_TEXTS = {
    "Homepage (host)": ("Homepage beim Host", "Homepage chez l’hébergeur", "Homepage presso l’host", "Homepage tar il host"),
    "Addresses": ("Adressen", "Adresses", "Indirizzi", "Adressas"),
    "set": ("gesetzt", "définie", "impostata", "definida"),
    "missing": ("fehlt", "manque", "manca", "manca"),
    "Homepage": ("Homepage", "Page d’accueil", "Homepage", "Pagina d’entrada"),
    "Put the public pages on your web space": ("Öffentliche Seiten auf deinen Webspace laden", "Mettre les pages publiques sur ton espace web",
                                               "Caricare le pagine pubbliche sul tuo spazio web", "Chargiar las paginas publicas sin tes spazi web"),
    "browser": ("Browser", "navigateur", "browser", "browser"),
    "MoveEye uploads your public pages to your web space: start page, phone radio (Funk/), simulator in the browser (Sim/) and the test page.":
        ("MoveEye lädt deine öffentlichen Seiten auf deinen Webspace: Startseite, Handy-Funkgerät (Funk/), Simulator im Browser (Sim/) und die Test-Seite.",
         "MoveEye charge tes pages publiques sur ton espace web : page d’accueil, radio du téléphone (Funk/), simulateur dans le navigateur (Sim/) et la page de test.",
         "MoveEye carica le tue pagine pubbliche sul tuo spazio web: pagina iniziale, radio del telefono (Funk/), simulatore nel browser (Sim/) e la pagina di test.",
         "MoveEye chargia tias paginas publicas sin tes spazi web: pagina d’entrada, radio dal telefonin (Funk/), simulatur en il browser (Sim/) e la pagina da test."),
    "Publish on the homepage": ("Auf Homepage veröffentlichen", "Publier sur la page d’accueil", "Pubblicare sulla homepage", "Publitgar sin la pagina d’entrada"),
    "Check the addresses": ("Adressen prüfen", "Vérifier les adresses", "Verificare gli indirizzi", "Controllar las adressas"),
    "Cancel": ("Abbrechen", "Annuler", "Annullare", "Interrumper"),
    "automatically after every update": ("nach jedem Update automatisch", "automatiquement après chaque mise à jour", "automaticamente dopo ogni aggiornamento",
                                         "automaticamain suenter mintga actualisaziun"),
    "Only changed files are uploaded, in the background and never during an alarm.":
        ("Hochgeladen wird nur, was sich geändert hat – im Hintergrund und nie während eines Alarms.",
         "Seuls les fichiers modifiés sont envoyés, en arrière-plan et jamais pendant une alarme.",
         "Vengono caricati solo i file modificati, in background e mai durante un allarme.",
         "Chargià vegn mo quai ch’è midà – en il fund e mai durant in alarm."),
    "Access": ("Zugang", "Accès", "Accesso", "Access"),
    "Address of the web space": ("Adresse des Webspace", "Adresse de l’espace web", "Indirizzo dello spazio web", "Adressa dal spazi web"),
    "Save the address": ("Adresse speichern", "Enregistrer l’adresse", "Salvare l’indirizzo", "Memorisar l’adressa"),
    "A new address deletes the upload key.": ("Eine neue Adresse löscht den Upload-Schlüssel.", "Une nouvelle adresse supprime la clé d’envoi.",
                                              "Un nuovo indirizzo cancella la chiave di caricamento.", "Ina nova adressa stizza la clav da chargiar."),
    "Upload key": ("Upload-Schlüssel", "Clé d’envoi", "Chiave di caricamento", "Clav da chargiar"),
    "Upload key is set (never shown again).": ("Upload-Schlüssel ist gesetzt (wird nie mehr angezeigt).", "La clé d’envoi est définie (plus jamais affichée).",
                                               "La chiave di caricamento è impostata (non viene più mostrata).", "La clav da chargiar è definida (na vegn mai pli mussada)."),
    "No upload key set.": ("Kein Upload-Schlüssel gesetzt.", "Aucune clé d’envoi définie.", "Nessuna chiave di caricamento impostata.", "Nagina clav da chargiar definida."),
    "Set the key": ("Schlüssel setzen", "Définir la clé", "Impostare la chiave", "Definir la clav"),
    "Replace the key": ("Schlüssel ersetzen", "Remplacer la clé", "Sostituire la chiave", "Remplazzar la clav"),
    "Delete the key": ("Schlüssel löschen", "Supprimer la clé", "Cancellare la chiave", "Stizzar la clav"),
    "Delete the upload key?": ("Upload-Schlüssel löschen?", "Supprimer la clé d’envoi ?", "Cancellare la chiave di caricamento?", "Stizzar la clav da chargiar?"),
    "Result of the check": ("Ergebnis der Prüfung", "Résultat de la vérification", "Risultato della verifica", "Resultat da la controlla"),
    "Open the homepage": ("Homepage öffnen", "Ouvrir la page d’accueil", "Aprire la homepage", "Avrir la pagina d’entrada"),
    "Browser simulator": ("Simulator im Browser", "Simulateur dans le navigateur", "Simulatore nel browser", "Simulatur en il browser"),
    "not released yet": ("noch nicht veröffentlicht", "pas encore publié", "non ancora pubblicato", "anc betg publitgà"),
    "ready": ("bereit", "prêt", "pronto", "pront"),
    "comparing": ("vergleicht", "compare", "confronta", "cumpareglia"),
    "uploading": ("lädt hoch", "envoi", "carica", "chargia"),
    "checking": ("prüft", "vérifie", "verifica", "controllescha"),
    "starting": ("startet", "démarre", "avvia", "cumenza"),
    "fetching the browser simulator": ("holt den Simulator für den Browser", "télécharge le simulateur pour le navigateur", "scarica il simulatore per il browser",
                                       "chargia giu il simulatur per il browser"),
    "waiting – alarm": ("wartet – Alarm", "en attente – alarme", "in attesa – allarme", "spetga – alarm"),
    "Cancelled.": ("Abgebrochen.", "Annulé.", "Annullato.", "Interrut."),
    "Done: {up} uploaded, {same} unchanged, {gone} deleted.": ("Fertig: {up} hochgeladen, {same} unverändert, {gone} gelöscht.",
                                                               "Terminé : {up} envoyés, {same} inchangés, {gone} supprimés.",
                                                               "Fatto: {up} caricati, {same} invariati, {gone} cancellati.",
                                                               "Fatg: {up} chargiads, {same} betg midads, {gone} stizzads."),
    "The browser simulator is not released yet – Sim/ only gets the test page.":
        ("Der Simulator für den Browser ist noch nicht veröffentlicht – Sim/ bekommt nur die Test-Seite.",
         "Le simulateur pour le navigateur n’est pas encore publié – Sim/ ne reçoit que la page de test.",
         "Il simulatore per il browser non è ancora pubblicato – Sim/ riceve solo la pagina di test.",
         "Il simulatur per il browser n’è anc betg publitgà – Sim/ survegn mo la pagina da test."),
    "Browser simulator: download failed": ("Simulator für den Browser: Laden fehlgeschlagen", "Simulateur pour le navigateur : échec du téléchargement",
                                           "Simulatore per il browser: download non riuscito", "Simulatur per il browser: chargiar n’è betg reussì"),
    "Browser simulator: package is wrong": ("Simulator für den Browser: Paket stimmt nicht", "Simulateur pour le navigateur : paquet incorrect",
                                            "Simulatore per il browser: pacchetto errato", "Simulatur per il browser: il pachet è fauss"),
    "Wrong upload key (the server answered {d}) – set it again.": ("Upload-Schlüssel falsch (Antwort {d}) – bitte neu setzen.",
                                                                   "Clé d’envoi incorrecte (réponse {d}) – la définir à nouveau.",
                                                                   "Chiave di caricamento errata (risposta {d}) – impostarla di nuovo.",
                                                                   "Clav da chargiar faussa (resposta {d}) – la definir da nov."),
    "The web space is full (500 MB) – delete old files there.": ("Der Webspace ist voll (500 MB) – dort alte Dateien löschen.",
                                                                 "L’espace web est plein (500 Mo) – y supprimer d’anciens fichiers.",
                                                                 "Lo spazio web è pieno (500 MB) – cancellare lì i vecchi file.",
                                                                 "Il spazi web è plain (500 MB) – stizzar là vegls datotecas."),
    "File too large for the web space (at most 100 MB): {d}": ("Datei zu gross für den Webspace (höchstens 100 MB): {d}",
                                                               "Fichier trop grand pour l’espace web (100 Mo au plus) : {d}",
                                                               "File troppo grande per lo spazio web (al massimo 100 MB): {d}",
                                                               "Datoteca memia gronda per il spazi web (maximalmain 100 MB): {d}"),
    "The server answered {d}.": ("Der Server antwortete {d}.", "Le serveur a répondu {d}.", "Il server ha risposto {d}.", "Il server ha respundì {d}."),
    "No connection to the web space.": ("Keine Verbindung zum Webspace.", "Pas de connexion à l’espace web.", "Nessuna connessione allo spazio web.",
                                        "Nagina colliaziun cun il spazi web."),
    "Address not valid.": ("Adresse ungültig.", "Adresse non valable.", "Indirizzo non valido.", "Adressa nunvalaivla."),
    "Only https addresses.": ("Nur https-Adressen.", "Seulement des adresses https.", "Solo indirizzi https.", "Mo adressas https."),
    "Only https addresses, without user name or password.": ("Nur https-Adressen, ohne Benutzername oder Passwort.",
                                                             "Seulement des adresses https, sans nom d’utilisateur ni mot de passe.",
                                                             "Solo indirizzi https, senza nome utente né password.",
                                                             "Mo adressas https, senza num d’utilisader u pled-clav."),
    "Public address (optional)": ("Öffentliche Adresse (freiwillig)", "Adresse publique (facultative)", "Indirizzo pubblico (facoltativo)",
                                  "Adressa publica (facultativa)"),
    "Save the public address": ("Öffentliche Adresse speichern", "Enregistrer l’adresse publique", "Salvare l’indirizzo pubblico", "Memorisar l’adressa publica"),
    "Empty = {d}. For «Open the homepage» and the check; uploading always goes to the web space address.":
        ("Leer = {d}. Für «Homepage öffnen» und die Prüfung; hochgeladen wird immer über die Adresse des Webspace.",
         "Vide = {d}. Pour «Ouvrir la page d’accueil» et la vérification ; l’envoi passe toujours par l’adresse de l’espace web.",
         "Vuoto = {d}. Per «Aprire la homepage» e la verifica; il caricamento passa sempre dall’indirizzo dello spazio web.",
         "Vid = {d}. Per «Avrir la pagina d’entrada» e la controlla; chargià vegn adina sur l’adressa dal spazi web."),
    "A password for the pages is set at your host – MoveEye does not know it and never stores it.":
        ("Ein Passwort für die Seiten setzt du beim Host – MoveEye kennt es nicht und speichert es nie.",
         "Un mot de passe pour les pages se définit chez ton hébergeur – MoveEye ne le connaît pas et ne l’enregistre jamais.",
         "Una password per le pagine si imposta presso il tuo host – MoveEye non la conosce e non la salva mai.",
         "In pled-clav per las paginas defineschas tar il host – MoveEye na l’enconuscha betg e na la memorisescha mai."),
    "🔒 protected (password)": ("🔒 geschützt (Passwort)", "🔒 protégé (mot de passe)", "🔒 protetto (password)", "🔒 protegì (pled-clav)"),
    "Everything behind a password – content cannot be checked": ("Alles hinter Passwort – Inhalt nicht prüfbar",
                                                                 "Tout est derrière un mot de passe – contenu non vérifiable",
                                                                 "Tutto dietro password – contenuto non verificabile",
                                                                 "Tut davos in pled-clav – cuntegn betg controllabel"),
    "The key: 8 to 512 signs, no spaces.": ("Der Schlüssel: 8 bis 512 Zeichen, ohne Leerzeichen.", "La clé : 8 à 512 caractères, sans espaces.",
                                            "La chiave: da 8 a 512 caratteri, senza spazi.", "La clav: 8 fin 512 caracters, senza spazis."),
    "The server redirected the upload – stopped (the key is never sent to another address).":
        ("Der Server hat das Hochladen umgeleitet – gestoppt (der Schlüssel geht nie an eine andere Adresse).",
         "Le serveur a redirigé l’envoi – arrêté (la clé n’est jamais envoyée à une autre adresse).",
         "Il server ha reindirizzato il caricamento – fermato (la chiave non va mai a un altro indirizzo).",
         "Il server ha devià il chargiar – fermà (la clav na va mai ad ina autra adressa)."),
    "Error: {d}": ("Fehler: {d}", "Erreur : {d}", "Errore: {d}", "Errur: {d}"),
    "busy - try again": ("beschäftigt – später nochmals", "occupé – réessayer", "occupato – riprovare", "occupà – empruvar pli tard"),
    "all addresses ok": ("alle Adressen in Ordnung", "toutes les adresses sont en ordre", "tutti gli indirizzi sono in ordine", "tut las adressas èn en urden"),
    "{n} addresses with problems": ("{n} Adressen mit Problemen", "{n} adresses avec des problèmes", "{n} indirizzi con problemi", "{n} adressas cun problems"),
    "answer {code} instead of 200": ("Antwort {code} statt 200", "réponse {code} au lieu de 200", "risposta {code} invece di 200", "resposta {code} empè da 200"),
    "redirected to another address – fetch() and WebAssembly often fail there": (
        "umgeleitet auf eine andere Adresse – fetch() und WebAssembly scheitern dort oft",
        "redirigé vers une autre adresse – fetch() et WebAssembly y échouent souvent",
        "reindirizzato a un altro indirizzo – fetch() e WebAssembly lì falliscono spesso",
        "deviò sin in’autra adressa – fetch() e WebAssembly fallan là savens"),
    "type {t} – expected {e}": ("Typ {t} – erwartet {e}", "type {t} – attendu {e}", "tipo {t} – atteso {e}", "tip {t} – spetgà {e}"),
    "wrong type and nosniff – the browser refuses the script": ("falscher Typ und nosniff – der Browser weist das Skript ab",
                                                                "mauvais type et nosniff – le navigateur refuse le script",
                                                                "tipo errato e nosniff – il browser rifiuta lo script",
                                                                "tip fauss e nosniff – il browser refusa il script"),
    "size {a} instead of {b}": ("Grösse {a} statt {b}", "taille {a} au lieu de {b}", "dimensione {a} invece di {b}", "grondezza {a} empè da {b}"),
    "content differs from the file of MoveEye": ("Inhalt anders als die Datei von MoveEye", "contenu différent du fichier de MoveEye",
                                                 "contenuto diverso dal file di MoveEye", "cuntegn auter che la datoteca da MoveEye"),
    "not a WebAssembly file": ("keine WebAssembly-Datei", "pas un fichier WebAssembly", "non è un file WebAssembly", "nagina datoteca WebAssembly"),
    "no connection": ("keine Verbindung", "pas de connexion", "nessuna connessione", "nagina colliaziun"),
    "too many redirects": ("zu viele Umleitungen", "trop de redirections", "troppi reindirizzamenti", "memia bleras deviaziuns"),
    "connect-src blocks fetch() – the page cannot load its files («Load failed»)": (
        "connect-src sperrt fetch() – die Seite kann ihre Dateien nicht laden («Load failed»)",
        "connect-src bloque fetch() – la page ne peut pas charger ses fichiers («Load failed»)",
        "connect-src blocca fetch() – la pagina non può caricare i suoi file («Load failed»)",
        "connect-src bloccha fetch() – la pagina na po betg chargiar sias datotecas («Load failed»)"),
    "script-src blocks the scripts of this address": ("script-src sperrt die Skripte dieser Adresse", "script-src bloque les scripts de cette adresse",
                                                      "script-src blocca gli script di questo indirizzo", "script-src bloccha ils scripts da questa adressa"),
    "script-src without 'wasm-unsafe-eval' – WebAssembly does not start": (
        "script-src ohne 'wasm-unsafe-eval' – WebAssembly startet nicht", "script-src sans 'wasm-unsafe-eval' – WebAssembly ne démarre pas",
        "script-src senza 'wasm-unsafe-eval' – WebAssembly non parte", "script-src senza 'wasm-unsafe-eval' – WebAssembly na cumenza betg"),
    "script-src without 'unsafe-inline' – the start script of the page is blocked": (
        "script-src ohne 'unsafe-inline' – das Startskript der Seite ist gesperrt", "script-src sans 'unsafe-inline' – le script de démarrage de la page est bloqué",
        "script-src senza 'unsafe-inline' – lo script di avvio della pagina è bloccato", "script-src senza 'unsafe-inline' – il script da start da la pagina è bloccà"),
    "CSP sandbox – the page runs restricted": ("CSP sandbox – die Seite läuft eingeschränkt", "CSP sandbox – la page est restreinte",
                                               "CSP sandbox – la pagina è limitata", "CSP sandbox – la pagina è restrenschida"),
    "Headers": ("Kopfzeilen", "En-têtes", "Intestazioni", "Lingias da chau"),
    "last": ("zuletzt", "dernière fois", "ultima volta", "l’ultima giada"),
    "automatic": ("automatisch", "automatique", "automatico", "automatic"),
    "Public on the homepage": ("Öffentlich auf der Homepage", "Public sur la page d’accueil", "Pubblico sulla homepage", "Public sin la pagina d’entrada"),
    "Start page": ("Startseite", "Page d’accueil", "Pagina iniziale", "Pagina d’entrada"),
    "📻 Phone radio (Funk/)": ("📻 Funkgerät (Funk/)", "📻 Radio du téléphone (Funk/)", "📻 Radio del telefono (Funk/)", "📻 Radio dal telefonin (Funk/)"),
    "🎮 Simulator (Sim/ + test page)": ("🎮 Simulator (Sim/ + Test-Seite)", "🎮 Simulateur (Sim/ + page de test)", "🎮 Simulatore (Sim/ + pagina di test)",
                                       "🎮 Simulatur (Sim/ + pagina da test)"),
    "Off: this part is not uploaded – and never deleted on the web space.":
        ("Aus: dieser Teil wird nicht hochgeladen – und auf dem Webspace nie gelöscht.",
         "Désactivé : cette partie n’est pas envoyée – et jamais supprimée sur l’espace web.",
         "Spento: questa parte non viene caricata – e mai cancellata sullo spazio web.",
         "Deactivà: questa part na vegn betg chargiada – e mai stizzada sin il spazi web."),
    "MoveEye uploads to your web space: {list}.": ("MoveEye lädt auf deinen Webspace: {list}.", "MoveEye envoie sur ton espace web : {list}.",
                                                   "MoveEye carica sul tuo spazio web: {list}.", "MoveEye chargia sin tes spazi web: {list}."),
    "start page": ("Startseite", "page d’accueil", "pagina iniziale", "pagina d’entrada"),
    "phone radio (Funk/)": ("Handy-Funkgerät (Funk/)", "radio du téléphone (Funk/)", "radio del telefono (Funk/)", "radio dal telefonin (Funk/)"),
    "simulator in the browser with the test page (Sim/)": ("Simulator im Browser mit Test-Seite (Sim/)", "simulateur dans le navigateur avec la page de test (Sim/)",
                                                           "simulatore nel browser con la pagina di test (Sim/)", "simulatur en il browser cun la pagina da test (Sim/)"),
    " and ": (" und ", " et ", " e ", " e "),
    "Nothing chosen – switch on at least one part.": ("Nichts gewählt – mindestens einen Teil einschalten.", "Rien de choisi – activer au moins une partie.",
                                                      "Niente di scelto – attivare almeno una parte.", "Nagut tschernì – activar almain ina part."),
    "Start page: not uploaded (off)": ("Startseite: nicht hochgeladen (aus)", "Page d’accueil : pas envoyée (désactivé)",
                                       "Pagina iniziale: non caricata (spento)", "Pagina d’entrada: betg chargiada (deactivà)"),
    "Phone radio (Funk/): not uploaded (off)": ("Funkgerät (Funk/): nicht hochgeladen (aus)", "Radio du téléphone (Funk/) : pas envoyée (désactivé)",
                                                "Radio del telefono (Funk/): non caricata (spento)", "Radio dal telefonin (Funk/): betg chargiada (deactivà)"),
    "Simulator (Sim/ + test page): not uploaded (off)": ("Simulator (Sim/ + Test-Seite): nicht hochgeladen (aus)",
                                                         "Simulateur (Sim/ + page de test) : pas envoyé (désactivé)",
                                                         "Simulatore (Sim/ + pagina di test): non caricato (spento)",
                                                         "Simulatur (Sim/ + pagina da test): betg chargià (deactivà)"),
    "ℹ️ Visitor page (Info/)": ("ℹ️ Besucherseite (Info/)", "ℹ️ Page visiteurs (Info/)", "ℹ️ Pagina visitatori (Info/)", "ℹ️ Pagina per visitaders (Info/)"),
    "Show my own pictures on the web space": ("Eigene Bilder auf dem Webspace zeigen", "Montrer mes propres images sur l’espace web",
                                              "Mostrare le mie immagini sullo spazio web", "Mussar mes atgens maletgs sin il spazi web"),
    "visitor page (Info/)": ("Besucherseite (Info/)", "page visiteurs (Info/)", "pagina visitatori (Info/)", "pagina per visitaders (Info/)"),
    "Visitor page (Info/): not uploaded (off)": ("Besucherseite (Info/): nicht hochgeladen (aus)", "Page visiteurs (Info/) : pas envoyée (désactivé)",
                                                 "Pagina visitatori (Info/): non caricata (spento)", "Pagina per visitaders (Info/): betg chargiada (deactivà)"),
    "🎲 Games (Spiele/)": ("🎲 Spiele (Spiele/)", "🎲 Jeux (Spiele/)", "🎲 Giochi (Spiele/)", "🎲 Gieus (Spiele/)"),
    "games (Spiele/)": ("Spiele (Spiele/)", "jeux (Spiele/)", "giochi (Spiele/)", "gieus (Spiele/)"),
    "Games (Spiele/): not uploaded (off)": ("Spiele (Spiele/): nicht hochgeladen (aus)", "Jeux (Spiele/) : pas envoyés (désactivé)",
                                            "Giochi (Spiele/): non caricati (spento)", "Gieus (Spiele/): betg chargiads (deactivà)"),
    "fetching the games": ("holt die Spiele", "télécharge les jeux", "scarica i giochi", "chargia giu ils gieus"),
    "Games: download failed": ("Spiele: Laden fehlgeschlagen", "Jeux : échec du téléchargement", "Giochi: download non riuscito", "Gieus: chargiar n’è betg reussì"),
    "Games: package is wrong": ("Spiele: Paket stimmt nicht", "Jeux : paquet incorrect", "Giochi: pacchetto errato", "Gieus: il pachet è fauss"),
    "Games: the web space refused a file": ("Spiele: der Webspace hat eine Datei abgelehnt", "Jeux : l’espace web a refusé un fichier",
                                            "Giochi: lo spazio web ha rifiutato un file", "Gieus: il spazi web ha refusà ina datoteca"),
}
for _k, _v in HP_TEXTS.items():                            # (the table is in the data zip: without it the page is not there either)
    DE.setdefault(_k, _v[0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_k, _v[_i + 1])
_HP_DE = {_k: DE.get(_k, _v[0]) for _k, _v in HP_TEXTS.items()}

HP_FUNK_SW_JS = ("// Service Worker der Seite «Handy-Funkgerät» (erzeugt von werkzeuge/funk_pwa.py): alles aus dem Speicher, damit die Seite\n"
                 "// nach dem ersten Laden ohne Internet geht. Eine neue Seite = ein neuer Name des Speichers (die alte wird gelöscht).\n"
                 "const C = 'funk-@VER@';\n"
                 "const TEILE = [\"./\", \"index.html\", \"manifest.webmanifest\", \"icon-192.png\", \"icon-512.png\", \"apple-touch-icon.png\", \"stego.js\"];\n"
                 "self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(TEILE)).then(() => self.skipWaiting())); });\n"
                 "self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k))))\n"
                 "  .then(() => self.clients.claim())); });\n"
                 "self.addEventListener('fetch', e => {\n"
                 "  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== self.location.origin) return;\n"
                 "  e.respondWith(caches.match(r, {ignoreSearch: true}).then(h => h || fetch(r).catch(() => r.mode === 'navigate' ? caches.match('index.html') : Response.error())));\n"
                 "});\n")

# the three symbols of the PWA (funk/*.png of the repository, werkzeuge/funk_pwa.py) as base64 - in the data zip
HP_FUNK_PNG = r"""{"apple-touch-icon.png": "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", "icon-192.png": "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", "icon-512.png": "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"}"""

# the animated MoveEye symbol next to the title «MoveEye» - since 22.11.2026 (Besitzer) THE shared symbol of part 144
# (MW_SYMBOL_HTML / MW_SYMBOL_CSS: the red person walks in the corners, fan and pupil follow, blinks twice in 23 s;
# prefers-reduced-motion: still). Inline, no files. Without the zip no symbol (the page then shows only the title).
HP_EYE_SVG = ('<span class="mweye" aria-hidden="true">' + MW_SYMBOL_HTML.replace("__I__", "hp") + '</span>') if 'class="mws-p"' in MW_SYMBOL_HTML else ""
HP_EYE_CSS = (".mweye{display:inline-block;height:1.15em;width:1.03em;vertical-align:-.16em;margin-right:.22em;line-height:0;color:currentColor}"
              ".mweye svg{display:block;width:100%;height:100%;overflow:visible}") + MW_SYMBOL_CSS


# the start page of the web space (template of the owner, 5 languages from the browser language)
# 4.19.1 (Besitzer 22.11.2026): ONE list of the links of the start page - the simple page here AND every variant of the start
# page with pictures (639zzzzf) build their buttons from it (before, the variant A had only Funk/ and Sim/). Order and texts
# (de, en, fr, it, rm) as in 4.17.0. Title (data-t «btn.k») and line below («btn.ks»).
# 22.11.2026: + «ℹ️ Besucherseite» (Info/, the part «info»); the tile of the game («g») gets the chips of HP_GV_KAPITEL.
# 22.11.2026 (Besitzer 21:25): + «🤖 Roboter-Labor» (Sim/?roboter=1, the parameter of simulator3d/scripts/web.gd roboter_args):
# only when the released browser simulator has it (HP_ROBOTER_SIM), otherwise the page has the 5 tiles as before.
# 22.12.2026 (Besitzer): + «🎲 Spielecke»; am selben Tag 23:14: → Spiele/ (die Spiele liegen auf der Homepage selbst, nie ein Link
# zum Raspberry Pi) und nur, wenn der Teil «Spiele» hochgeladen ist (hp_spiele_tile).
HP_LINKS = (
    ("demo/", "m", ("📷 MoveEye", "📷 MoveEye", "📷 MoveEye", "📷 MoveEye", "📷 MoveEye"),
     ("Das echte MoveEye, live mit Simulator-Kamera", "The real MoveEye, live with the simulator camera",
      "Le vrai MoveEye, en direct avec la caméra du simulateur", "Il vero MoveEye, dal vivo con la telecamera del simulatore",
      "Il vair MoveEye, live cun la camera dal simulatur")),
    ("Sim/?grossvater=1", "g", ("🗺️ Die Karte des Grossvaters", "🗺️ Grandfather’s map", "🗺️ La carte du grand-père", "🗺️ La mappa del nonno",
                                "🗺️ La charta dal tat"),
     ("Abenteuer im Browser", "Adventure in the browser", "Aventure dans le navigateur", "Avventura nel browser", "Aventura en il browser")),
    ("Spiele/", "p", ("🎲 Spielecke", "🎲 Game corner", "🎲 Coin jeux", "🎲 Angolo giochi", "🎲 Chantun da gieus"),
     ("Spiele im Browser, allein oder zu zweit", "Games in the browser, alone or for two", "Jeux dans le navigateur, seul ou à deux",
      "Giochi nel browser, da soli o in due", "Gieus en il browser, sulet u en dus")),
    ("Funk/", "f", ("📡 Handy-Funkgerät", "📡 Phone radio", "📡 Radio du téléphone", "📡 Radio del telefono", "📡 Radio dal telefonin"),
     ("Morse und eigenes Protokoll, geht auch offline", "Morse and own protocol, works offline too",
      "Morse et protocole propre, fonctionne aussi hors ligne", "Morse e protocollo proprio, funziona anche offline",
      "Morse ed agen protocol, funcziuna er offline")),
    ("Sim/", "s", ("🎮 Simulator (Demo)", "🎮 Simulator (demo)", "🎮 Simulateur (démo)", "🎮 Simulatore (demo)", "🎮 Simulatur (demo)"),
     ("Im Browser, ca. 80 MB", "In the browser, about 80 MB", "Dans le navigateur, env. 80 Mo", "Nel browser, ca. 80 MB", "En il browser, ca. 80 MB")),
    ("Sim/?roboter=1", "r", ("🤖 Roboter-Labor", "🤖 Robot lab", "🤖 Labo du robot", "🤖 Laboratorio robot", "🤖 Labor dal robot"),
     ("Roboter mit Physik ausprobieren (am PC)", "Try out robots with physics (on a PC)", "Essayer des robots avec physique (sur PC)",
      "Provare robot con fisica (al PC)", "Empruvar robots cun fisica (al PC)")),
    ("Info/", "i", ("ℹ️ Besucherseite", "ℹ️ Visitor page", "ℹ️ Page visiteurs", "ℹ️ Pagina visitatori", "ℹ️ Pagina per visitaders"),
     ("Was MoveEye kann", "What MoveEye can do", "Ce que MoveEye sait faire", "Cosa sa fare MoveEye", "Tge che MoveEye sa")),
)
# Nr. moveeye-17 (Besitzer 02.01.2027, Bild 1 «Umschalten»): at the top the choice between two worlds like in the simulator
# (simulator3d/scripts/gamen_start.gd, same words), below only the tiles of the chosen world, the visitor page always last.
# #gamen / #testen in the address choose directly, otherwise the last choice (localStorage), otherwise «Gamen». Without
# JavaScript both groups are there. The phone radio has no tile any more - Funk/ and its switch hp_funk_on stay as they are, its
# line in HP_LINKS and its symbol stay too (HP_NO_TILE).
# «ca. 80 MB»: sim-web.zip of Sim 3.159.0 has 147 MB and holds index.pck twice (whole and in parts) - the page loads it once.
HP_WELTEN = (("gamen", ("g", "p")), ("testen", ("m", "s", "r")))
HP_NO_TILE = ("f",)
HP_WAHL_TX = {                                               # (de, en, fr, it, rm)
    "btn.wl": ("Was möchtest du machen?", "What would you like to do?", "Que veux-tu faire ?", "Cosa vuoi fare?", "Tge vuls ti far?"),
    "btn.wgamen": ("🎮 Gamen", "🎮 Play", "🎮 Jouer", "🎮 Gioca", "🎮 Giugar"),
    "btn.wtesten": ("📷 MoveEye testen", "📷 Test MoveEye", "📷 Tester MoveEye", "📷 Prova MoveEye", "📷 Testar MoveEye"),
}
# «Die Karte des Grossvaters»: the chapters with a button of their own (Sim/?grossvater=1&kapitel=N - the name of the parameter as
# in the simulator, simulator3d/scripts/web.gd) and per chapter the first simulator number that has it in the browser WITH the
# parameter «kapitel». A chip only appears when the released browser simulator (signed, SIM3D_WEB) is at least that number;
# before, the tile only has «▶ Ganzes Spiel». A new chapter = one more line here.
HP_GV_KAPITEL = (                                            # 4.21.0: «kapitel» comes with sim-grossvater-k4 = Sim 3.78.0
    (1, "3.78.0"),
    (2, "3.78.0"),
    (3, "3.78.0"),
    (4, "3.78.0"),
    (5, "3.85.0"),                                          # 4.29.0: Kapitel 5 «Das Versprechen» + Finale = Sim 3.85.0 (sim-k5)
    (6, "3.87.0"),                                          # 4.31.0: Kapitel 6 «Das versteckte Tal» = Sim 3.87.0 (sim-k6-spiel)
    (7, "3.127.0"),                                         # 5.25.0: Kapitel 7 «Das Tal der drei Steine» = Sim 3.127.0 (real-sim-3127)
    (8, "3.153.0"),                                         # 5.46.0: Kapitel 8 «Das Tal der Hirten» = Sim 3.153.0 (real-sim-31530)
)
HP_ROBOTER_SIM = "3.80.0"                                   # the first Sim whose browser version knows ?roboter=1 (Roboter-Labor)
HP_GV_TX = {                                                 # the chips of the game tile: (de, en, fr, it, rm)
    "gv.all": ("▶ Ganzes Spiel", "▶ Whole game", "▶ Jeu complet", "▶ Gioco completo", "▶ Gieu cumplet"),
    "gv.kap": ("Kapitel", "Chapter", "Chapitre", "Capitolo", "Chapitel"),
}
_HP_LANGS = ("de", "en", "fr", "it", "rm")
# Fragebogen des Besitzers (28.11.2026): jede Kachel bekommt ein Symbol als kleine Bewegungs-Skizze (Strich-Zeichnung, Inline-SVG,
# einfarbig mit currentColor, keine Emojis) - pro Kachel-Buchstabe von HP_LINKS ein Eintrag (eine neue Kachel = eine Zeile hier,
# der Selbsttest verlangt es). Schalter auf der Seite «Text» / «Symbol + Text» / «Nur Symbol», gemerkt im Browser.
# «Text» = wie bisher (mit Emoji), «Symbol + Text» = Symbol statt Emoji, «Nur Symbol» = Titel als Tooltip und aria-label.
# Besitzer 30.11.2026: auf der Homepage nur noch «Text» - ab Werk «Text», der Schalter ist ausgeblendet (hidden) und erscheint
# nur in der Vorschau des Admins (MoveEye /startbilder/vorschau). Neuer Speicher-Schlüssel «mw.hp.ansicht.2»: eine früher unter
# «mw.hp.ansicht» gemerkte Wahl gilt nicht mehr, alle sehen nach dem Update «Text». Symbole und Schalter bleiben im Code.
HP_SYM = {
    # MoveEye live: der Schwenkkopf mit Kamera, darüber der Schwenk-Bogen
    "m": '<path d="M9 17h19a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3v-6a3 3 0 0 1 3-3z"/><path d="M31 20l7-3v15l-7-3"/>'
         '<path d="M18 29v7M11 39h14"/><path d="M10 10q12-7 24 0"/><path d="M30 6.5l4 3.5-4.8 1.6"/><circle cx="12" cy="23" r="1.6" class="f"/>',
    # Die Karte des Grossvaters: gefaltete Karte, gestrichelter Weg zum Kreuz
    "g": '<path d="M5 12l12-5 14 5 12-5v29l-12 5-14-5-12 5z"/><path d="M17 7v29M31 12v29" class="d"/>'
         '<path d="M9 33q5-10 12-6t13-12" stroke-dasharray="2.6 3.4"/><path d="M33 11l6 6M39 11l-6 6"/>',
    # Spielecke: ein Würfel, der gerade gerollt ist (Bewegungsstriche)
    "p": '<rect x="17" y="13" width="24" height="24" rx="5" transform="rotate(12 29 25)"/><circle cx="23" cy="18" r="2.1" class="f"/><circle cx="29" cy="25" r="2.1" class="f"/>'
         '<circle cx="35" cy="32" r="2.1" class="f"/><path d="M4 18h8M2 26h8M6 34h7" class="d"/>',
    # Handy-Funkgerät: Gerät mit Antenne, Wellen gehen hinaus
    "f": '<rect x="13" y="17" width="13" height="25" rx="3"/><path d="M17 17V5"/><path d="M17 23h5M17 27h5"/><circle cx="19.5" cy="35" r="2"/>'
         '<path d="M31 14q4 5 0 10"/><path d="M36 10q7 9 0 18"/><path d="M41 6q10 13 0 26"/>',
    # Simulator: eine gehende Figur im Sichtfeld der Kamera
    "s": '<circle cx="6" cy="24" r="2.2" class="f"/><path d="M8 23L44 8M8 25l36 15" class="d"/><path d="M44 8q5 16 0 32" class="d"/>'
         '<circle cx="30" cy="15" r="2.7"/><path d="M29.5 18.5l-2 8.5-4 7M27.5 27l3.5 4.5 1 4.5M29 21l-4.5 3M29 21l4 3.5"/>'
         '<path d="M16 20h4M14 25h5M16 30h4"/>',
    # Roboter-Labor: kleiner Segment-Roboter mit drei Gliedern, Beine im Schritt
    "r": '<rect x="2" y="17" width="12" height="11" rx="3"/><rect x="17" y="14" width="12" height="12" rx="3"/><rect x="32" y="10" width="14" height="15" rx="4"/>'
         '<path d="M14 22.5h3M29 20h3"/><path d="M39 10V5"/><circle cx="39" cy="4" r="1.8" class="f"/><circle cx="41" cy="17" r="2.2" class="f"/>'
         '<path d="M5 28l-2 7M11 28l2 7M20 26l-2.5 9M26 26l2.5 9M35 25l-2.5 10M43 25l2.5 10"/><path d="M2 42h44" class="d"/><path d="M3 11q5-4 10 0M18 8q5-4 10 0" class="d"/>',
    # Besucherseite: ein Besucher winkt (Bewegungsstriche an der Hand)
    "i": '<circle cx="15" cy="9" r="4"/><path d="M15 14v15M15 29l-6 14M15 29l6 14M15 19l-7 8M15 19l9-9"/>'
         '<path d="M28 5q2.5 4 0 8"/><path d="M33 2q5 7 0 14"/><path d="M29 25h15M29 31h15M29 37h10" class="d"/>',
}
HP_SYM_SVG = '<svg class="sym" viewBox="0 0 48 48" aria-hidden="true" focusable="false">%s</svg>'
HP_VIEW_TX = {                                               # the switch «Ansicht»: (de, en, fr, it, rm)
    "btn.v": ("Ansicht", "View", "Affichage", "Vista", "Vista"),
    "btn.vt": ("Text", "Text", "Texte", "Testo", "Text"),
    "btn.vst": ("Symbol + Text", "Symbol + text", "Symbole + texte", "Simbolo + testo", "Simbol + text"),
    "btn.vs": ("Nur Symbol", "Symbol only", "Symbole seul", "Solo simbolo", "Mo simbol"),
}
HP_WAHL_JS = r"""(function(){var K="mw.hp.welt",M=document.currentScript&&document.currentScript.closest("main");if(!M)return;
var B=[].slice.call(M.querySelectorAll(".wahl button")),N=B.map(function(b){return b.getAttribute("data-w")});
function hs(){var h=location.hash.slice(1).toLowerCase();return N.indexOf(h)<0?null:h}
function rd(){try{return localStorage.getItem(K)}catch(e){return null}}
function wr(v){try{localStorage.setItem(K,v)}catch(e){}}
function set(w){if(N.indexOf(w)<0)w=N[0];M.classList.add("js");N.forEach(function(n,i){var on=n===w;M.classList.toggle("w-"+n,on);
B[i].setAttribute("aria-selected",on?"true":"false");B[i].tabIndex=on?0:-1})}
function pick(i){M.classList.add("an");set(N[i]);wr(N[i]);if(hs())try{history.replaceState(null,"","#"+N[i])}catch(e){}}
B.forEach(function(b,i){b.addEventListener("click",function(){pick(i)});
b.addEventListener("keydown",function(e){var k={ArrowLeft:0,ArrowRight:1,Home:0,End:1}[e.key];if(k===undefined)return;e.preventDefault();pick(k);B[k].focus()})});
addEventListener("hashchange",function(){var h=hs();if(h)set(h)});set(hs()||rd())})();"""
# the switch, last item of <main> (so every variant of 639zzzzf has it, also where a test swaps <main>): the script waits for
# DOMContentLoaded - the language script of the page has translated the texts by then; without localStorage: «Text»
# (30.11.2026: default «Text», new key; the switch is hidden except in the admin's preview /startbilder/vorschau)
HP_TEST_LINK = "demo/testen"                                 # 24.12.2026 (Besitzer): «Testen» - simulator and MoveEye in one window (639zzzzw_host_testen)
HP_TEST_TX = {"btn.test": ('▶ Testen: Simulator und MoveEye in einem Fenster', '▶ Test: simulator and MoveEye in one window', '▶ Tester : simulateur et MoveEye dans une fenêtre', '▶ Prova: simulatore e MoveEye in una finestra', '▶ Empruvar: simulatur e MoveEye en ina fanestra')}
HP_VIEW_JS = r"""(function(){var K="mw.hp.ansicht.2",M=document.currentScript&&document.currentScript.closest("main");if(!M)return;
function rd(){try{return localStorage.getItem(K)}catch(e){return null}}
function wr(v){try{localStorage.setItem(K,v)}catch(e){}}
function em(s){var i=s.indexOf(" ");return i>0&&!/[A-Za-zÀ-ɏ0-9]/.test(s.slice(0,i))?s.slice(i+1):s}
function set(v){if(v!=="st"&&v!=="s")v="t";M.classList.remove("v-t","v-st","v-s");M.classList.add("v-"+v);
M.querySelectorAll(".tile .tt").forEach(function(e){if(e.getAttribute("data-o")==null)e.setAttribute("data-o",e.textContent);
var o=e.getAttribute("data-o"),n=em(o),t=e.closest(".tile");e.textContent=v==="t"?o:n;
if(v==="s"){t.setAttribute("title",n);if(t.tagName==="A")t.setAttribute("aria-label",n);else e.removeAttribute("aria-hidden")}
else{t.removeAttribute("title");t.removeAttribute("aria-label")}});
M.querySelectorAll(".vsw button").forEach(function(b){b.setAttribute("aria-pressed",b.getAttribute("data-v")===v?"true":"false")})}
function go(){if(/\/startbilder\/vorschau/.test(location.pathname))M.querySelectorAll(".vsw").forEach(function(e){e.hidden=false});set(rd());M.querySelectorAll(".vsw button").forEach(function(b){b.addEventListener("click",function(){var v=b.getAttribute("data-v");wr(v);set(v)})})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();"""


def hp_view_html(i=0):
    """the switch «Ansicht: Text / Symbol + Text / Nur Symbol» (in language i of _HP_LANGS) and its script"""
    import html as _h
    e = lambda x: _h.escape(x, quote=True)
    b = "".join('<button type="button" data-v="%s" data-t="btn.v%s" aria-pressed="%s">%s</button>' % (v, v, "true" if v == "t" else "false", e(HP_VIEW_TX["btn.v" + v][i]))
                for v in ("t", "st", "s"))
    return ('<div class="vsw" role="group" aria-labelledby="vsw-l" hidden><span id="vsw-l" data-t="btn.v">%s</span>%s</div><script>%s</script>'
            % (e(HP_VIEW_TX["btn.v"][i]), b, HP_VIEW_JS))


def _hp_web_vkey(ver=None):
    """the number of the released browser simulator (ver, default SIM3D_WEB) as a key, None without one"""
    if ver is None:
        try:
            sim_manifest_load()
            ver = SIM3D_WEB["version"] if SIM3D_WEB.get("size") else ""
        except Exception:
            ver = ""
    return sim_vkey(ver) if ver else None


def hp_gv_kapitel(ver=None):
    """the chapters of HP_GV_KAPITEL the released browser simulator already has (ver: its number, default SIM3D_WEB - or the
    game of its own, SIM3D_GROSSVATER, once it is released: Grossvater/?kapitel=N, 29.11.2026)"""
    if ver is None:
        try:
            if hp_grossvater_web():
                ver = SIM3D_GROSSVATER["version"]
        except Exception:
            ver = None
    v = _hp_web_vkey(ver)
    return [n for n, ab in HP_GV_KAPITEL if v and v >= sim_vkey(ab)]


def hp_roboter(ver=None):
    """the tile «🤖 Roboter-Labor»: the released browser simulator knows ?roboter=1 (at least HP_ROBOTER_SIM)"""
    v = _hp_web_vkey(ver)
    return bool(v and v >= sim_vkey(HP_ROBOTER_SIM))


def hp_tiles_tx():
    """every text of the tiles: data-t key -> (de, en, fr, it, rm)"""
    d = {}
    for _h, k, t, s in HP_LINKS:
        if k not in HP_NO_TILE:
            d["btn." + k], d["btn.%ss" % k] = t, s
    d.update(HP_WAHL_TX)
    d.update(HP_GV_TX)
    d.update(HP_VIEW_TX)                                     # 28.11.2026: the switch «Ansicht»
    d.update(HP_TEST_TX)
    return d


def hp_bild(k):
    """a picture of the start page that comes with MoveEye (639zzzh_bilder): (width, height, WebP bytes) or None"""
    import base64
    try:
        w, h, b = HP_BILDER[k]
        b = base64.b64decode(b)
        return (w, h, b) if b[:4] == b"RIFF" else None
    except (KeyError, NameError, TypeError, ValueError):
        return None


def hp_bild_pfad(k):
    """its address on the web space: Startbilder/hp-<name>-<checksum>.webp (part «start»); "" without the picture"""
    import hashlib
    b = hp_bild(k)
    return "%shp-%s-%s.webp" % (HP_BILD_DIR, k, hashlib.sha256(b[2]).hexdigest()[:10]) if b else ""


def hp_bild_items():
    return [_hp_item(hp_bild_pfad(k), hp_bild(k)[2]) for k in HP_BILD_NAMEN if hp_bild(k)]


def _hp_img(k, url, attr='loading="lazy"'):
    """<img> of a picture (decorative: the text stands next to it), "" without it - then the colours of the box stay"""
    import html as _h
    b, u = hp_bild(k), url(k)
    return '<img src="%s" width="%d" height="%d" alt="" %s decoding="async" draggable="false">' % (_h.escape(u, quote=True), b[0], b[1], attr) if b and u else ""


def hp_links_html(L="de", kap=None, rob=None, rob_eigen=None, gv_eigen=None, spiele=None, bild=None):
    """the choice «Gamen» / «MoveEye testen» and the tiles of the start page (HP_LINKS, HP_WELTEN) in one language, texts with
    data-t (the script of the page translates them);
    the game «g»: no link of its own but «▶ Ganzes Spiel» and one chip per chapter (kap, default hp_gv_kapitel());
    the robot lab «r» only with rob (default hp_roboter()); rob_eigen (default hp_roboter_web()): the tile opens the lab of
    its own in Roboter/ (28.11.2026) - straight into the lab, without loading the whole simulator first; gv_eigen (default
    hp_grossvater_web()): «▶ Ganzes Spiel» and the chapters open the game of its own in Grossvater/ (29.11.2026);
    spiele (default hp_spiele_tile()): the tile of the games (Spiele/, 22.12.2026);
    bild(name): the address of a picture (default hp_bild_pfad; the preview of MoveEye has its own)"""
    import html as _h
    i = _HP_LANGS.index(L) if L in _HP_LANGS else 0
    kap = hp_gv_kapitel() if kap is None else kap
    rob_eigen = hp_roboter_web() if rob_eigen is None else rob_eigen
    rob = (hp_roboter() or rob_eigen) if rob is None else rob
    gv_eigen = hp_grossvater_web() if gv_eigen is None else gv_eigen
    bild = bild or hp_bild_pfad
    e = lambda x: _h.escape(x, quote=True)
    out = {}
    for href, k, t, s in HP_LINKS:
        if k in HP_NO_TILE or k == "r" and not rob or k == "p" and not (hp_spiele_tile() if spiele is None else spiele):
            continue
        if k == "r" and rob_eigen:
            href = HP_ROBOTER_DIR
        head = '<span class="tt" id="t-%s" data-t="btn.%s">%s</span><small data-t="btn.%ss">%s</small>' % (k, k, e(t[i]), k, e(s[i]))
        # 28.11.2026: the symbol (a motion sketch) before the texts; 02.01.2027: the picture (view «Text»)
        head = HP_SYM_SVG % HP_SYM.get(k, "") + ('<span class="bild b-%s">%s</span>' % (k, _hp_img(HP_KACHEL_BILD[k], bild)) if k in HP_KACHEL_BILD else "") \
            + '<span class="txt">%s</span>' % head
        if k != "g":
            out[k] = '<a class="tile t-%s" href="%s">%s</a>' % (k, e(href), head)
            continue
        kap_href = (HP_GV_DIR + "?kapitel=%d") if gv_eigen else (href + "&kapitel=%d")
        if gv_eigen:
            href = HP_GV_DIR
        chips = '<a class="chip go" href="%s" data-t="gv.all">%s</a>' % (e(href), e(HP_GV_TX["gv.all"][i]))
        if kap:
            kw = e(HP_GV_TX["gv.kap"][i])
            chips += "".join('<a class="chip" href="%s"><span class="kw" data-t="gv.kap">%s</span><b>%d</b></a>' % (e(kap_href % n), kw, n) for n in kap)
        out[k] = '<div class="tile t-g">%s<div class="chips" role="group" aria-labelledby="t-g">%s</div></div>' % (head, chips)
    test = '<a class="testb" href="%s" data-t="btn.test">%s</a>' % (HP_TEST_LINK, e(HP_TEST_TX["btn.test"][i]))
    wahl = "".join('<button type="button" role="tab" class="h h-%s" id="wt-%s" data-w="%s" aria-controls="wp-%s" aria-selected="%s"><span class="hb">%s</span>'
                   '<span class="s" data-t="btn.w%s">%s</span></button>'
                   % (w, w, w, w, "false" if n else "true", _hp_img("welt-" + w, bild, 'fetchpriority="high"'), w, e(HP_WAHL_TX["btn.w" + w][i]))
                   for n, (w, _ks) in enumerate(HP_WELTEN))
    grp = ""
    for w, ks in HP_WELTEN:
        x = [out[k] for k in ks if k in out]
        grp += '<div class="grp g-%s k%d" role="tabpanel" id="wp-%s" aria-labelledby="wt-%s">%s</div>' % (w, len(x), w, w, (test if w == "testen" else "") + "".join(x))
    return ('<main class="tiles n%d v-t"><span class="vh" id="wahl-l" data-t="btn.wl">%s</span><div class="wahl" role="tablist" aria-labelledby="wahl-l">%s</div>'
            % (len(out), e(HP_WAHL_TX["btn.wl"][i]), wahl)) + grp + out["i"] + "<script>" + HP_WAHL_JS + "</script>" + hp_view_html(i) + '</main>'


# the choice and the tiles (simple page and every variant of 639zzzzf): one screen high together with the strip at the top
# (.first, --vh: svh where the browser has it - the visible height on phones with the address bar). The choice (.wahl) takes what
# is left, at most 37.5 % of the height: nothing to scroll on an iPhone with the bars of Safari (390 x 664, 375 x 553) and on a PC
# from 650 px height. Phone: tiles as rows with a small picture; from 700 x 560 px: cards side by side with a large picture.
# The number chips of the chapters: always ONE line on narrow tiles (they shrink), below 300 px «Ganzes Spiel» above them.
# Views «Symbol + Text» / «Nur Symbol» (only in the admin's preview): the sketch instead of the picture.
HP_TILES_CSS = r""":root{--vh:1vh}@supports (height:1svh){:root{--vh:1svh}}
.first{display:flex;flex-direction:column;min-height:100vh;min-height:100svh;box-sizing:border-box}
.kopf{position:relative;flex:none;overflow:hidden;height:calc(56px + env(safe-area-inset-top));box-sizing:border-box;background:#0b0d10;color:#fff;
 padding:env(safe-area-inset-top) max(16px,calc((100vw - 1100px)/2 + 2px)) 0;display:flex;align-items:center;gap:2px 18px}
.kopf>img,.kopf>svg{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:cover}
.kopf::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,10,13,.78),rgba(8,10,13,.25))}
.kopf h1,.kopf p{position:relative;z-index:2;margin:0;text-shadow:0 1px 8px rgba(0,0,0,.6)}.kopf h1{font-size:26px;line-height:1.15;font-weight:700;white-space:nowrap}
.tiles{display:flex;flex-direction:column;flex:1 1 auto;gap:8px;width:100%;max-width:1128px;margin:0 auto;box-sizing:border-box;padding:10px 14px calc(12px + env(safe-area-inset-bottom))}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.wahl{position:relative;flex:1 1 104px;min-height:104px;max-height:calc(37.5*var(--vh));border-radius:16px;overflow:hidden;background:#fff}
.wahl .h{all:unset;box-sizing:border-box;position:absolute;top:0;bottom:0;width:50%;cursor:pointer;-webkit-tap-highlight-color:transparent}
.h-gamen{left:0}.wahl .h-testen{left:50%}
.hb{position:absolute;top:-1px;bottom:-1px}.hb img{display:block;width:100%;height:100%;object-fit:cover;user-select:none}
.h-gamen .hb{left:0;width:108%;clip-path:polygon(0 0,100% 0,85% 100%,0 100%);background:linear-gradient(#8a5a3a,#3a2a26)}.h-gamen img{object-position:18% 50%}
.h-testen .hb{right:0;width:107%;clip-path:polygon(15% 0,100% 0,100% 100%,0 100%);background:linear-gradient(#26395c,#12242a)}.h-testen img{object-position:27% 50%}
.js.w-gamen .h-testen .hb,.js.w-testen .h-gamen .hb{filter:brightness(.72) saturate(.8)}
.h .s{position:absolute;z-index:3;bottom:12px;min-height:44px;box-sizing:border-box;display:flex;align-items:center;padding:4px 14px;border-radius:14px;
 font-weight:700;font-size:16px;line-height:1.2;color:#fff;border:2px solid;white-space:nowrap}
.h-gamen .s{left:10%;background:rgba(240,122,31,.95);border-color:#fff}.h-testen .s{right:10%;background:rgba(11,32,54,.9);border-color:#63c7ff}
.js.w-gamen .h-testen .s,.js.w-testen .h-gamen .s{opacity:.82}.wahl .h:hover .s{opacity:1}
.wahl .h:focus-visible .s{box-shadow:0 0 0 3px #111418,0 0 0 6px #e8a54b;opacity:1}.tiles:not(.js) .h{pointer-events:none}
.grp{display:flex;flex-direction:column;gap:8px;flex:none}.js.w-gamen .g-testen,.js.w-testen .g-gamen{display:none}
.testb{display:flex;align-items:center;justify-content:center;min-height:44px;padding:4px 10px;box-sizing:border-box;border-radius:14px;background:#e8a54b;color:#15181c;
 font-weight:600;font-size:15px;line-height:1.2;text-align:center;text-decoration:none}.testb:hover{background:#f0b765}
.tile{position:relative;display:flex;align-items:center;gap:8px 11px;min-width:0;padding:8px;border-radius:14px;background:var(--card,#1d2229);color:var(--fg,#e8eaed);
 text-decoration:none;border:1px solid var(--line,#2c333c);overflow-wrap:anywhere;box-sizing:border-box;font-size:16px;line-height:1.25}
a.tile:hover,a.tile:focus-visible{border-color:#4a5563;outline:none}.tiles a:focus-visible{box-shadow:0 0 0 3px #e8a54b;outline:none}
.bild{flex:none;width:84px;height:60px;border-radius:9px;overflow:hidden;background:linear-gradient(150deg,#46607f,#1c2733)}.b-g,.b-p{background:linear-gradient(150deg,#c98b5a,#3a2a26)}
.bild img{display:block;width:100%;height:100%;object-fit:cover}.b-g img{object-position:50% 66%}.b-p img,.b-m img{object-position:50% 30%}.b-r img{object-position:50% 8%}
.txt{flex:1;min-width:0}.tile .tt{display:block;font-weight:600}.tile small{display:block;color:var(--mut,#9aa3ad);margin-top:2px;font-size:13px}
.t-g{flex-wrap:wrap;container:gv/inline-size}.t-g .txt{flex:1 1 0}
.chips{display:flex;align-items:center;gap:6px;width:100%}
.chip{display:inline-flex;align-items:center;justify-content:center;gap:.3em;min-height:34px;padding:0 12px;border-radius:999px;border:1px solid #3a434e;background:#262c35;
 color:var(--fg,#e8eaed);text-decoration:none;font-size:14px;white-space:nowrap;box-sizing:border-box}
.chip b{font-weight:600}.chip:hover{border-color:#5a6573}.chip.go{flex:none;background:#e8a54b;border-color:#e8a54b;color:#15181c;font-weight:600}.chip.go:hover{background:#f0b765}
.v-t .chip.go::after{content:"";position:absolute;inset:0 0 50px}
.chip .kw{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.chip:not(.go){flex:1 1 0;min-width:0;max-width:40px;padding:0 2px}
@container gv (max-width:430px){.chips{gap:4px}}
@container gv (max-width:300px){.chips{flex-wrap:wrap}.chip.go{flex:1 1 100%}.chip:not(.go){max-width:none}.v-t .chip.go::after{bottom:88px}}
.t-i{justify-content:center;flex:none;min-height:44px;padding:4px 10px;background:transparent;font-size:15px;text-align:center}
.t-i .txt{flex:0 1 auto}.t-i .tt,.t-i small{display:inline;font-size:inherit;font-weight:400;color:#c9ced4}.t-i small::before{content:" · "}
.sym{flex:none;width:2.35em;height:2.35em;fill:none;stroke:var(--sym,#f3c37a);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;overflow:visible}
.sym .f{fill:var(--sym,#f3c37a);stroke:none}.sym .d{stroke-width:1.8;opacity:.6}.v-t .sym,.v-st .bild,.v-s .bild{display:none}
.v-s .tt,.v-s small{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.v-s .txt{position:absolute}.v-s .tile{justify-content:center}.v-s .t-g{flex-wrap:nowrap}.v-s .t-g .chips{width:auto;flex:0 1 420px}
@media (max-width:379px){.h .s{font-size:clamp(13.5px,4.1vw,16px);padding:4px 10px}.h-gamen .s{left:6%}.h-testen .s{right:6%}}
@media (max-height:600px) and (max-width:699px){.kopf{height:calc(48px + env(safe-area-inset-top))}.tiles{gap:6px;padding-top:8px;padding-bottom:calc(8px + env(safe-area-inset-bottom))}
 .grp{gap:6px}.tile{padding:6px}.t-i{padding:2px 10px}.bild{width:76px;height:52px}}
@media (min-width:700px){.grp{display:grid;grid-template-columns:1fr;gap:12px}.grp.k2{grid-template-columns:1fr 1fr}.g-gamen.k2{grid-template-columns:3fr 2fr}
 .grp.k3{grid-template-columns:repeat(3,1fr)}.grp>.testb{grid-column:1/-1}}
@media (min-width:700px) and (min-height:560px){.kopf{height:calc(76px + env(safe-area-inset-top))}.wahl{min-height:150px}
 .h .s{font-size:clamp(17px,2vw,24px);min-height:50px;bottom:16px;padding:4px 18px}.h-gamen img{object-position:40% 52%}.h-testen img{object-position:30% 55%}
 .v-t .grp>.tile{flex-direction:column;align-items:stretch;gap:0;padding:0;overflow:hidden;font-size:18px}.v-t .grp .bild{width:100%;height:clamp(120px,calc(26*var(--vh)),300px);border-radius:0}
 .v-t .grp .txt{flex:none;padding:10px 14px 12px}.v-t .tile small{font-size:14px}.v-t .t-i small{font-size:inherit}.v-t .t-g .chips{padding:0 14px 12px;box-sizing:border-box}}
@keyframes wahl-an{from{opacity:0;transform:translateY(6px)}}
@media (prefers-reduced-motion:no-preference){.hb{transition:filter .25s ease}.h .s{transition:opacity .25s ease}.an .grp{animation:wahl-an .25s ease}}
.vsw{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:4px;font-size:12.5px;color:var(--mut,#9aa3ad)}
.vsw[hidden]{display:none}.vsw span{margin-right:4px}
.vsw button{font:inherit;min-height:28px;padding:0 10px;border-radius:999px;border:1px solid var(--line,#2c333c);background:transparent;color:var(--mut,#9aa3ad);cursor:pointer}
.vsw button[aria-pressed=true]{border-color:#e8a54b;color:#e8a54b}.vsw button:focus-visible{outline:none;box-shadow:0 0 0 3px #e8a54b}
"""
HP_JS_LANG = r"""(function(){var T=/*T*/,l=(navigator.language||"de").slice(0,2).toLowerCase(),t=T[l];if(!t)return;document.documentElement.lang=l;
document.querySelectorAll("[data-t]").forEach(function(e){var v=t[e.getAttribute("data-t")];if(v)e.textContent=v;});})();"""


def hp_index_html(kap=None, rob=None, gv_eigen=None, spiele=None, bild=None):
    """the simple start page (without own pictures): the strip with the title and the animated eye, the choice and the tiles, 5 languages"""
    tx = hp_tiles_tx()
    T = {L: {k: v[i] for k, v in tx.items()} for i, L in enumerate(_HP_LANGS) if L != "de"}
    drawn = globals().get("SB_DRAWN", "").replace(' role="img" aria-label="{alt}" data-a="alt.drawn"', ' aria-hidden="true"')   # the drawing of 639zzzzf
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>MoveEye</title><meta name="color-scheme" content="dark"><meta name="theme-color" content="#111418">'
            '<style>body{margin:0;font:17px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#111418;color:#e8eaed}\n'
            + HP_TILES_CSS + HP_EYE_CSS + '</style></head><body><div class="first"><header class="kopf">' + drawn + '<h1>' + HP_EYE_SVG + 'MoveEye</h1></header>\n'
            + hp_links_html("de", kap, rob, None, gv_eigen, spiele, bild)
            + '\n</div><script>' + HP_JS_LANG.replace("/*T*/", json.dumps(T, ensure_ascii=False, sort_keys=True).replace("</", "<\\/"), 1)
            + '</script></body></html>\n')



# the test page in Sim/ (template of the owner): fetch of every file; a blocked address shows the directive of the CSP
HP_TEST_HTML = r"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sim-Test</title><style>body{margin:0;padding:16px;font:15px system-ui,sans-serif;background:#111418;color:#e8eaed}
button{font:inherit;padding:14px 18px;border-radius:12px;border:0;background:#e8a54b;color:#111;margin:8px 0}
pre{white-space:pre-wrap;word-break:break-all;background:#1d2229;padding:12px;border-radius:10px;font-size:13px}</style></head><body>
<h2>Sim-Test</h2><p>Liegt im Ordner «Sim». Tippe auf «Prüfen» und mach danach ein Bildschirmfoto.</p>
<button id="b">Prüfen</button><pre id="o">–</pre>
<script>
const files=["index.html","index.js","index_audio_worklet.js","index.wasm","index.pck"];
const o=document.getElementById('o');const log=t=>{o.textContent+=t+"\n";};
document.addEventListener('securitypolicyviolation',e=>log("CSP sperrt: "+e.violatedDirective+" → "+(e.blockedURI||"?")+" (Regel: "+(e.originalPolicy||"").slice(0,200)+")"));
document.getElementById('b').onclick=async()=>{o.textContent="Seite: "+location.href+"\n";
 log("WebAssembly: "+(typeof WebAssembly)+" · WebGL2: "+(!!document.createElement('canvas').getContext('webgl2')));
 try{await WebAssembly.compile(new Uint8Array([0,97,115,109,1,0,0,0]));log("WebAssembly.compile: ok");}catch(e){log("WebAssembly.compile: FEHLER "+e.name+" – "+e.message);}
 for(const f of files){const t0=performance.now();
  try{const r=await fetch(f,{cache:"no-store"});
   let n=0;const rd=r.body&&r.body.getReader?r.body.getReader():null;
   if(rd){for(;;){const {done,value}=await rd.read();if(done)break;n+=value.length;}}else{n=(await r.arrayBuffer()).byteLength;}
   log(f+": "+r.status+" · "+(n/1048576).toFixed(1)+" MB · Typ "+(r.headers.get('content-type')||'?')+(r.redirected?" · umgeleitet nach "+r.url:"")+" · "+((performance.now()-t0)/1000).toFixed(1)+" s");
  }catch(e){log(f+": FEHLER "+e.name+" – "+e.message);}
 }
 log("fertig");};
</script></body></html>
"""

# the visitor page on the web space (hp_info_page): there is no MoveEye behind it - «✕» is hidden (CSS), «Send» becomes «Copy the
# text» and puts the request on the clipboard (capture: before the sender of the page itself), with a hint above the button
HP_INFO_WEB_JS = r"""(function () {
  var T = {de: {go: "📋 Text kopieren", hint: "Von dieser Webseite aus wird nichts gesendet: «Text kopieren» legt deine Anfrage in die Zwischenablage. Schick sie auf dem Weg, über den du diese Seite bekommen hast.",
                ok: "✓ Kopiert – füge den Text in eine E-Mail oder Nachricht ein.", no: "Kopieren ging nicht – markiere den Text und kopiere ihn von Hand.", empty: "Bitte zuerst eine Nachricht schreiben."},
           en: {go: "📋 Copy the text", hint: "Nothing is sent from this web page: «Copy the text» puts your request on the clipboard. Send it the way you received this page.",
                ok: "✓ Copied – paste the text into an e-mail or a message.", no: "Copying failed – select the text and copy it by hand.", empty: "Please write a message first."},
           fr: {go: "📋 Copier le texte", hint: "Rien n’est envoyé depuis cette page web : «Copier le texte» met ta demande dans le presse-papiers. Envoie-la par le même chemin que cette page.",
                ok: "✓ Copié – colle le texte dans un e-mail ou un message.", no: "La copie n’a pas marché – sélectionne le texte et copie-le à la main.", empty: "Écris d’abord un message."},
           it: {go: "📋 Copia il testo", hint: "Da questa pagina web non viene inviato nulla: «Copia il testo» mette la tua richiesta negli appunti. Mandala per la stessa via da cui hai ricevuto questa pagina.",
                ok: "✓ Copiato – incolla il testo in un’e-mail o in un messaggio.", no: "Copia non riuscita – seleziona il testo e copialo a mano.", empty: "Scrivi prima un messaggio."},
           rm: {go: "📋 Copiar il text", hint: "Da questa pagina d’internet na vegn nagut tramess: «Copiar il text» metta tia dumonda en l’archiv provisoric. Tramet ella sin la via, sin la quala ti has survegnì questa pagina.",
                ok: "✓ Copià – fa entrar il text en in e-mail u en ina messadi.", no: "Copiar n’ha betg funcziunà – marca il text e copia el a maun.", empty: "Scriva l’emprim ina messadi."}};
  var L = function () { return T[document.documentElement.lang] || T.de; };
  var f = document.getElementById("ask"), note = document.getElementById("note"), msg = document.getElementById("f-msg");
  if (!f || !msg) return;
  var btn = f.querySelector("button[type=submit]"), hint = document.createElement("p");
  hint.className = "hint"; hint.id = "web-hint";
  if (btn) { btn.removeAttribute("data-i"); btn.parentNode.insertBefore(hint, btn); }
  var fix = function () { if (btn) btn.textContent = L().go; hint.textContent = L().hint; };
  fix(); document.addEventListener("mw-lang", function () { setTimeout(fix, 0); });
  document.querySelectorAll(".langs button[data-lang]").forEach(function (b) { b.addEventListener("click", function () { setTimeout(fix, 0); }); });
  document.addEventListener("submit", function (ev) {
    if (ev.target !== f) return;
    ev.preventDefault(); ev.stopPropagation();
    var m = msg.value.trim(); if (!m) { if (note) note.textContent = L().empty; msg.focus(); return; }
    var q = function (id) { return document.getElementById(id); }, tp = q("f-topic"), pk = q("f-pack"), pr = q("f-pack-row"), nm = q("f-name");
    var text = (tp && tp.selectedOptions[0] ? tp.selectedOptions[0].textContent : "") + (pk && pr && !pr.hidden && pk.selectedOptions[0] ? " · " + pk.selectedOptions[0].textContent : "")
      + (nm && nm.value.trim() ? " · " + nm.value.trim() : "") + "\n\n" + m;
    var bad = function () { if (note) note.textContent = L().no; msg.select(); };
    try { navigator.clipboard.writeText(text).then(function () { if (note) note.textContent = L().ok; }, bad); } catch (e) { bad(); }
  }, true);
})();"""

# the formatting of the state for the page (also run by werkzeuge/homepage_test.py in node)
HP_FMT_JS = r"""
const hpMB = n => ((n || 0) / 1048576).toFixed(1) + " MB";
const HP_ERR = {key: "Wrong upload key (the server answered {d}) – set it again.", quota: "The web space is full (500 MB) – delete old files there.",
  large: "File too large for the web space (at most 100 MB): {d}", http5: "The server answered {d}.", http: "The server answered {d}.",
  net: "No connection to the web space.", nokey: "No upload key set.", url: "Address not valid.",
  redirect: "The server redirected the upload – stopped (the key is never sent to another address)."};
function hpProg(p) { return p ? p.i + "/" + p.n + (p.bytes != null ? " · " + hpMB(p.bytes) : "") + (p.file ? " · " + p.file : "") : ""; }
function hpProb(k, d, t) { d = String(d || ""); let [a, b] = d.split("|"); b = b || "";
  if (k.indexOf("{a}") >= 0) { a = hpMB(+a); b = hpMB(+b); }
  if (k.indexOf("{") < 0) return t(k) + (d ? ": " + d : "");
  return t(k).replace("{code}", a).replace("{t}", a).replace("{e}", b).replace("{a}", a).replace("{b}", b); }
const HP_OFF = {start: "Start page: not uploaded (off)", funk: "Phone radio (Funk/): not uploaded (off)", sim: "Simulator (Sim/ + test page): not uploaded (off)",
  info: "Visitor page (Info/): not uploaded (off)", spiele: "Games (Spiele/): not uploaded (off)"};
const HP_PART_NAME = {start: "start page", funk: "phone radio (Funk/)", sim: "simulator in the browser with the test page (Sim/)", info: "visitor page (Info/)", spiele: "games (Spiele/)"};
function hpIntro(j, t) { const p = ["start", "funk", "sim", "info", "spiele"].filter(x => j[x + "_on"]).map(x => t(HP_PART_NAME[x]));
  if (!p.length) return t("Nothing chosen – switch on at least one part.");
  return t("MoveEye uploads to your web space: {list}.").replace("{list}", p.length > 1 ? p.slice(0, -1).join(", ") + t(" and ") + p[p.length - 1] : p[0]); }
function hpRow(r, t) { if (r.off) return {line: t(HP_OFF[r.off] || HP_OFF.start), probs: [], chain: [], headers: {}, off: true};
  if (r.locked) return {line: r.path + ": " + t("🔒 protected (password)") + " ✓", probs: (r.probs || []).map(p => hpProb(p[0], p[1], t)),
    chain: r.chain || [], headers: r.headers || {}, locked: true};
  return {line: r.path + ": " + (r.status || "–") + " · " + hpMB(r.size) + " · " + (r.type || "?"),
  probs: (r.probs || []).map(p => hpProb(p[0], p[1], t)), chain: r.chain || [], headers: r.headers || {}}; }
function hpErr(e, t) { return e ? t(HP_ERR[e[0]] || "Error: {d}").replace("{d}", e[1] || "") : ""; }
function hpNote(n, t) { return n && n[0] ? t(n[0]) + (n[1] ? " – " + n[1] : "") : ""; }
function hpLast(l, t) { return t("Done: {up} uploaded, {same} unchanged, {gone} deleted.").replace("{up}", l.up || 0).replace("{same}", l.same || 0)
  .replace("{gone}", l.gone || 0) + " · " + hpMB(l.bytes); }
function hpSum(rows, t) { const n = rows.filter(r => r.probs.length).length; if (n) return t("{n} addresses with problems").replace("{n}", n);
  const on = rows.filter(r => !r.off); return on.length && on.every(r => r.locked) ? t("Everything behind a password – content cannot be checked") : t("all addresses ok"); }
"""

HP_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Homepage</title>
<style>
/*BASECSS*/
/* the look comes from the shared parts (639zzzzzzzzzzzzzva, class «ui») */
.hp-back{display:inline-flex;align-items:center;color:var(--acc);text-decoration:none;font-weight:600;min-height:40px}
.hp-hint{font-size:13px;line-height:1.4;color:var(--mut);overflow-wrap:anywhere}.hp-hint:empty{display:none}.hp-bad{color:var(--red)}.hp-ok{color:var(--grn)}.hp-in{padding:4px 12px 12px}
#hp-st{overflow-wrap:anywhere;line-height:1.4}
.hp-res{list-style:none;margin:0;padding:0}.hp-res>li{padding:9px 0;font-size:14px;overflow-wrap:anywhere}.hp-res>li+li{border-top:.5px solid var(--line)}
.hp-res b{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;font-weight:500}.hp-res>li.bad>b{color:var(--red)}
.hp-res ul{margin:4px 0 0 18px;padding:0;color:var(--red)}.hp-res details{font-size:12px;color:var(--mut)}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <a class="hp-back" href="/more" id="hp-back">‹ More</a>
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">🌐</span><span id="hp-title">Homepage</span></h2>
  <div class="u-bl u-pad"><div id="hp-st">…</div>
    <button type="button" class="u-btn" id="hp-go"></button><button type="button" class="u-btn u-red" id="hp-stop" hidden></button></div>
  <div class="hp-hint hp-bad u-sub" id="hp-err2" role="status"></div>
  <div class="u-bl">
    <details class="u-fold" id="hp-parts" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">📤</span><span class="u-t" id="hp-parts-t"></span><span class="u-v" id="hp-parts-v"></span></summary><div>
        <label class="u-row"><span class="u-t" id="hp-start-l"></span><input type="checkbox" class="sw" role="switch" id="hp-start"></label>
        <label class="u-row"><span class="u-t" id="hp-funk-l"></span><input type="checkbox" class="sw" role="switch" id="hp-funk"></label>
        <label class="u-row"><span class="u-t" id="hp-sim-l"></span><input type="checkbox" class="sw" role="switch" id="hp-sim-on"></label>
        <label class="u-row"><span class="u-t" id="hp-info-l"></span><input type="checkbox" class="sw" role="switch" id="hp-info-on"></label>
        <label class="u-row"><span class="u-t" id="hp-info-own-l"></span><input type="checkbox" class="sw" role="switch" id="hp-info-own"></label>
        <label class="u-row" id="hp-spiele-r" hidden><span class="u-t" id="hp-spiele-l"></span><input type="checkbox" class="sw" role="switch" id="hp-spiele-on"></label>
        <div class="hp-hint hp-in" id="hp-start-h"></div></div></details>
    <label class="u-row"><span class="u-ic" aria-hidden="true">🔄</span><span class="u-t"><span id="hp-auto-l"></span><small id="hp-auto-h"></small></span><input type="checkbox" class="sw" role="switch" id="hp-auto"></label>
  </div>
  <div class="u-warn" id="hp-none" hidden></div>
  <div class="u-bl" id="hp-links"><!--HPLINKS--><a class="u-row u-go" href="/sim/trailer"><span class="u-ic" aria-hidden="true">🎬</span><span class="u-t">Trailer</span></a><a class="u-row u-go" href="/hp-selbst"><span class="u-ic" aria-hidden="true">🔁</span><span class="u-t" id="hp-self"></span></a></div>
  <div class="u-bl">
    <button type="button" class="u-row u-go" id="hp-chk"><span class="u-ic" aria-hidden="true">🔍</span><span class="u-t" id="hp-chk-t"></span></button>
    <details class="u-fold" id="hp-res-c" data-mwb-skip hidden><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">📋</span><span class="u-t"><span id="hp-res-t"></span><small id="hp-res-s"></small></span></summary><div class="u-in"><ul class="hp-res" id="hp-res"></ul></div></details>
    <a class="u-row u-go" id="hp-open" href="#" target="_blank" rel="noopener noreferrer"><span class="u-ic" aria-hidden="true">🌍</span><span class="u-t" id="hp-open-t"></span></a>
  </div>
  <p class="u-sub" id="hp-acc-t"></p>
  <div class="u-bl">
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🔑</span><span class="u-t" id="hp-key-t"></span><span class="u-v" id="hp-key-v"></span></summary><div class="u-in">
      <div class="hp-hint" id="hp-key-st"></div>
      <label class="u-f"><span id="hp-key-l"></span><input type="password" id="hp-key" maxlength="512" autocomplete="new-password" autocapitalize="off" spellcheck="false"></label>
      <button type="button" class="u-btn" id="hp-key-b"></button><button type="button" class="u-btn u-2" id="hp-key-d"></button></div></details>
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🔗</span><span class="u-t" id="hp-adr-t"></span></summary><div class="u-in">
      <label class="u-f"><span id="hp-base-l"></span><input type="url" id="hp-base" autocomplete="off" spellcheck="false" maxlength="200"></label>
      <div class="hp-hint" id="hp-base-h" style="margin-top:6px"></div><button type="button" class="u-btn u-2" id="hp-base-b"></button>
      <label class="u-f" style="margin-top:18px"><span id="hp-pub-l"></span><input type="url" id="hp-pub" autocomplete="off" spellcheck="false" maxlength="220" placeholder="https://moveeye.kevlaschef.com/"></label>
      <div class="hp-hint" id="hp-pub-h" style="margin-top:6px"></div><button type="button" class="u-btn u-2" id="hp-pub-b"></button>
      <div class="hp-hint" id="hp-pw-h" style="margin-top:12px"></div></div></details>
  </div>
  <p class="u-sub" id="hp-sim"></p>
  <p class="u-sub" id="hp-intro"></p>
</main>
<script>
/*COMMON*/
/*HPDE*/
/*HPFMT*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $ = id => document.getElementById(id);
  const E = UI.el;
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  let J = null, TM = 0;
  const api = async (b) => { try { const r = await fetch("/api/homepage?lang=" + L(), b ? {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(Object.assign({lang: L()}, b))} : {cache: "no-store"}); return await r.json(); } catch (e) { return null; } };
  document.title = "MoveEye – " + t("Homepage");
  $("hp-back").textContent = "‹ " + t("More"); $("hp-title").textContent = t("Homepage"); $("hp-self").textContent = t("Homepage (host)"); $("hp-key-t").textContent = t("Upload key"); $("hp-adr-t").textContent = t("Addresses");
  $("hp-go").textContent = t("Publish on the homepage"); $("hp-chk-t").textContent = t("Check the addresses"); $("hp-stop").textContent = t("Cancel");
  $("hp-auto-l").textContent = t("automatically after every update");
  $("hp-auto-h").textContent = t("Only changed files are uploaded, in the background and never during an alarm.");
  $("hp-parts-t").textContent = t("Public on the homepage"); $("hp-start-l").textContent = t("Start page");
  $("hp-funk-l").textContent = t("📻 Phone radio (Funk/)"); $("hp-sim-l").textContent = t("🎮 Simulator (Sim/ + test page)");
  $("hp-info-l").textContent = t("ℹ️ Visitor page (Info/)"); $("hp-info-own-l").textContent = t("Show my own pictures on the web space");
  $("hp-spiele-l").textContent = t("🎲 Games (Spiele/)");                     // the switch of 5.24.0: the row shows when the status knows it (spiele_on)
  $("hp-start-h").textContent = t("Off: this part is not uploaded – and never deleted on the web space.");
  $("hp-none").textContent = t("Nothing chosen – switch on at least one part.");
  $("hp-acc-t").textContent = t("Access"); $("hp-base-l").textContent = t("Address of the web space"); $("hp-base-b").textContent = t("Save the address");
  $("hp-base-h").textContent = t("A new address deletes the upload key.");
  $("hp-pub-l").textContent = t("Public address (optional)"); $("hp-pub-b").textContent = t("Save the public address");
  $("hp-pw-h").textContent = "🔒 " + t("A password for the pages is set at your host – MoveEye does not know it and never stores it."); $("hp-key-l").textContent = t("Upload key");
  $("hp-key-d").textContent = t("Delete the key"); $("hp-res-t").textContent = t("Result of the check"); $("hp-open-t").textContent = t("Open the homepage");
  function paint(j) {
    if (!j) return; J = j;
    const st = $("hp-st"); st.textContent = "";
    if (j.error) st.appendChild(E("div", "hp-bad", j.error));
    if (j.busy) { st.appendChild(E("div", "", "⏳ " + t(j.busy) + (j.wait ? " · " + t("waiting – alarm") : ""))); if (j.prog) st.appendChild(E("div", "hp-hint", hpProg(j.prog)));
      if (j.prog && j.prog.total) { const b = E("div"); UI.prog(b, 100 * j.prog.bytes / j.prog.total, t(j.busy)); st.appendChild(b); } }
    else if (j.err) st.appendChild(E("div", "hp-bad", "⚠ " + hpErr(j.err, t)));
    else if (j.cancelled) st.appendChild(E("div", "", t("Cancelled.")));
    const l = j.last;
    if (l && !j.busy) { st.appendChild(E("div", "hp-ok", "✓ " + hpLast(l, t) + (l.auto ? " (" + t("automatic") + ")" : "")));
      if (l.t) st.appendChild(E("div", "hp-hint", t("last") + ": " + new Date(l.t * 1000).toLocaleString()));
      if (l.note) st.appendChild(E("div", "hp-hint", hpNote(l.note, t))); (l.ren || []).forEach(x => st.appendChild(E("div", "hp-bad", x))); }
    if (!st.childNodes.length) st.textContent = j.key_set ? "–" : t("No upload key set.");
    const parts = ["start_on", "funk_on", "sim_on", "info_on", "spiele_on"].filter(k => j[k] !== undefined), non = parts.filter(k => j[k]).length, any = non > 0; $("hp-parts-v").textContent = non + " / " + parts.length;
    $("hp-intro").textContent = hpIntro(j, t); $("hp-none").hidden = any;
    $("hp-go").disabled = !!j.busy || !j.key_set || !any; $("hp-chk").disabled = !!j.busy; $("hp-stop").hidden = !j.busy;
    $("hp-auto").checked = !!j.auto; $("hp-start").checked = !!j.start_on;
    $("hp-funk").checked = !!j.funk_on; $("hp-sim-on").checked = !!j.sim_on; $("hp-info-on").checked = !!j.info_on;
    $("hp-info-own").checked = !!j.info_own; $("hp-info-own").disabled = !j.info_on; $("hp-spiele-r").hidden = j.spiele_on === undefined; $("hp-spiele-on").checked = !!j.spiele_on;
    if (document.activeElement !== $("hp-base")) $("hp-base").value = j.base || "";
    $("hp-key-v").textContent = j.key_set ? t("set") : t("missing"); $("hp-key-st").textContent = j.key_set ? "🔑 " + t("Upload key is set (never shown again).") : t("No upload key set.");
    $("hp-key-b").textContent = j.key_set ? t("Replace the key") : t("Set the key"); $("hp-key-d").hidden = !j.key_set;
    $("hp-sim").textContent = "🎮 " + t("Browser simulator") + ": " + (j.sim && j.sim.ver ? j.sim.ver + (j.sim.ready ? " · " + t("ready") : "") : t("not released yet"));
    $("hp-open").href = j.public || "#";
    if (document.activeElement !== $("hp-pub")) $("hp-pub").value = j.public_set || "";
    $("hp-pub-h").textContent = t("Empty = {d}. For «Open the homepage» and the check; uploading always goes to the web space address.")
      .replace("{d}", (j.base || "") + "/moveeye/");
    const c = j.check; $("hp-res-c").hidden = !c;
    if (c) { const rows = (c.rows || []).map(r => hpRow(r, t)); $("hp-res-s").textContent = (c.t ? new Date(c.t * 1000).toLocaleString() + " · " : "") + hpSum(rows, t);
      const ul = $("hp-res"); ul.textContent = "";
      rows.forEach(r => { const li = E("li", r.probs.length ? "bad" : ""); li.appendChild(E("b", "", (r.off ? "– " : r.probs.length ? "✗ " : r.locked ? "" : "✓ ") + r.line));
        if (r.chain.length) li.appendChild(E("div", "hp-hint", r.chain.join(" · ")));
        if (r.probs.length) { const u = E("ul"); r.probs.forEach(p => u.appendChild(E("li", "", p))); li.appendChild(u); }
        const hk = Object.keys(r.headers); if (hk.length) { const d = E("details"), s = E("summary", "", t("Headers")); d.appendChild(s);
          hk.forEach(k => d.appendChild(E("div", "", k + ": " + r.headers[k]))); li.appendChild(d); }
        ul.appendChild(li); }); }
    clearTimeout(TM); TM = setTimeout(async () => paint(await api()), j.busy ? 1500 : 15000);
  }
  const act = async (b, btn) => { if (btn) btn.disabled = true; $("hp-err2").textContent = ""; const j = await api(b);
    if (j && j.ok === false && j.error) $("hp-err2").textContent = j.error; if (j && j.key_set !== undefined) paint(j); if (btn) btn.disabled = false; return j; };
  $("hp-go").onclick = () => act({action: "publish"}, $("hp-go")); $("hp-chk").onclick = () => act({action: "check"}, $("hp-chk"));
  $("hp-stop").onclick = () => act({action: "cancel"}); $("hp-auto").onchange = () => act({action: "auto", on: $("hp-auto").checked});
  $("hp-start").onchange = () => act({action: "start_on", on: $("hp-start").checked});
  $("hp-funk").onchange = () => act({action: "funk_on", on: $("hp-funk").checked});
  $("hp-sim-on").onchange = () => act({action: "sim_on", on: $("hp-sim-on").checked});
  $("hp-info-on").onchange = () => act({action: "info_on", on: $("hp-info-on").checked});
  $("hp-spiele-on").onchange = () => act({action: "spiele_on", on: $("hp-spiele-on").checked});
  $("hp-info-own").onchange = () => act({action: "info_own", on: $("hp-info-own").checked});
  $("hp-base-b").onclick = () => act({action: "base", base: $("hp-base").value.trim()}, $("hp-base-b"));
  $("hp-pub-b").onclick = () => act({action: "public", public: $("hp-pub").value.trim()}, $("hp-pub-b"));
  $("hp-key-b").onclick = async () => { const k = $("hp-key").value.trim(); if (!k) { $("hp-key").focus(); return; }   // empty: to the field (no click into the void)
    const j = await act({action: "key", key: k}, $("hp-key-b"));
    if (j && j.ok !== false) $("hp-key").value = ""; };
  $("hp-key-d").onclick = () => { if (confirm(t("Delete the upload key?"))) act({action: "key_del"}); };
  paint(await api());
})();
</script></body></html>
"""

# ---- the manual: one point in the section «Morse-Modus» (the phone radio lives there) --------------------------------------------
HP_HELP_HTML = r"""
de|<li><b>🌐 Homepage</b> (Einstellungen › System &amp; Updates › Entwickler – nur mit eingeschaltetem Entwicklerbereich –, nur der Administrator): lädt deine öffentlichen Seiten auf deinen Webspace – Startseite, Handy-Funkgerät (<code>Funk/</code>), Simulator im Browser (<code>Sim/</code>, nur das signierte Paket «sim-web.zip») und <code>Sim/test.html</code>, das Roboter-Labor als eigene Seite (<code>Roboter/</code>, nur das signierte Paket «roboter-web.zip»; die Kachel öffnet es direkt), das Spiel «Die Karte des Grossvaters» als eigene Seite (<code>Grossvater/</code>, nur das signierte Paket «grossvater-web.zip»; «▶ Ganzes Spiel» und die Kapitel öffnen es direkt, der Spielstand bleibt im Browser), Besucherseite (<code>Info/</code>, die Produktseite ohne Senden: «Text kopieren»), Spiele (<code>Spiele/</code>: die Spiele, die ganz im Browser laufen; ab Werk an, wenn die Startseite an ist; die Kachel «Spielecke» erscheint, sobald sie hochgeladen sind). Adresse ab Werk <code>https://kevlaschef.com</code> (nur https), dazu der Upload-Schlüssel: setzen, ersetzen oder löschen, er wird nie mehr angezeigt und steht nie im Protokoll; eine neue Adresse löscht ihn. Freiwillig eine eigene «Öffentliche Adresse» (z. B. <code>https://moveeye.kevlaschef.com/</code>, nur https) für «Homepage öffnen» und die Prüfung – hochgeladen wird weiter über die Adresse des Webspace, der Schlüssel bleibt. Schützt der Host die Seiten mit einem Passwort, zeigt die Prüfung «🔒 geschützt (Passwort)»; das Passwort setzt du beim Host, MoveEye kennt und speichert es nie. Hochgeladen wird nur, was sich geändert hat, im Hintergrund, nie während eines Alarms; «nach jedem Update automatisch» ist ab Werk an. Drei Schalter wählen, was öffentlich ist: «Startseite» (ab Werk aus), «📻 Funkgerät» (<code>Funk/</code>) und «🎮 Simulator» (<code>Sim/</code> + Test-Seite), beide ab Werk an. Ein ausgeschalteter Teil wird nicht hochgeladen, was davon schon auf dem Webspace liegt, bleibt unberührt (nie gelöscht); sind alle drei aus, gibt es nichts zu veröffentlichen. Danach prüft MoveEye jede öffentliche Adresse (Status, Grösse, Typ, Umleitungen, Content-Security-Policy) – z. B. «connect-src sperrt fetch()» erklärt «Load failed» am iPhone. Die Startseite beginnt mit der Auswahl <b>🎮 Gamen</b> (Karte des Grossvaters, Spielecke) oder <b>📷 MoveEye testen</b> (MoveEye, Simulator, Roboter-Labor), zuunterst die Besucherseite; der Browser merkt sich die Wahl, <code>#gamen</code> und <code>#testen</code> hinter der Adresse wählen direkt. Das Funkgerät hat dort keine Kachel, seine Adresse <code>Funk/</code> gilt weiter. <b>▶ Testen</b> auf der Startseite öffnet Simulator und MoveEye in einem Fenster (Geteilt, Handy im Bild oder Klein); testet schon jemand, kannst du warten.</li>
en|<li><b>🌐 Homepage</b> (Settings › System &amp; updates › Developer – only with the developer area on –, administrator only): puts your public pages on your web space – start page, phone radio (<code>Funk/</code>), simulator in the browser (<code>Sim/</code>, only the signed package «sim-web.zip») and <code>Sim/test.html</code>, the robot lab as a page of its own (<code>Roboter/</code>, only the signed package «roboter-web.zip»; the tile opens it directly), the game «Grandfather’s map» as a page of its own (<code>Grossvater/</code>, only the signed package «grossvater-web.zip»; «▶ Whole game» and the chapters open it directly, the game state stays in the browser), visitor page (<code>Info/</code>, the product page without sending: «Copy the text»), games (<code>Spiele/</code>: the games that run entirely in the browser; on by default when the start page is on; the tile «Game corner» appears as soon as they are uploaded). Address by default <code>https://kevlaschef.com</code> (https only), plus the upload key: set, replace or delete it; it is never shown again and never in the log; a new address deletes it. Optionally an own «Public address» (e.g. <code>https://moveeye.kevlaschef.com/</code>, https only) for «Open the homepage» and the check – uploading still goes to the web space address, the key stays. If the host protects the pages with a password, the check shows «🔒 protected (password)»; you set the password at the host, MoveEye never knows or stores it. Only changed files are uploaded, in the background, never during an alarm; «automatically after every update» is on by default. Three switches choose what is public: «Start page» (off by default), «📻 Phone radio» (<code>Funk/</code>) and «🎮 Simulator» (<code>Sim/</code> + test page), both on by default. A part that is off is not uploaded; what of it is already on the web space stays untouched (never deleted); with all three off there is nothing to publish. Then MoveEye checks every public address (status, size, type, redirects, Content-Security-Policy) – e.g. «connect-src blocks fetch()» explains «Load failed» on the iPhone. The start page begins with the choice <b>🎮 Play</b> (Grandfather’s map, game corner) or <b>📷 Test MoveEye</b> (MoveEye, simulator, robot lab), the visitor page is at the bottom; the browser remembers the choice, <code>#gamen</code> and <code>#testen</code> after the address choose directly. The phone radio has no tile there, its address <code>Funk/</code> still works. <b>▶ Test</b> on the start page opens the simulator and MoveEye in one window (split, phone in picture or small); if somebody is already testing you can wait.</li>
fr|<li><b>🌐 Page d’accueil</b> (Réglages › Système et mises à jour › Développeur – seulement avec l’espace développeur activé –, administrateur seulement) : met tes pages publiques sur ton espace web – page d’accueil, radio du téléphone (<code>Funk/</code>), simulateur dans le navigateur (<code>Sim/</code>, seulement le paquet signé «sim-web.zip») et <code>Sim/test.html</code>, le labo du robot comme page à part (<code>Roboter/</code>, seulement le paquet signé «roboter-web.zip» ; la tuile l’ouvre directement), le jeu «La carte du grand-père» comme page à part (<code>Grossvater/</code>, seulement le paquet signé «grossvater-web.zip» ; «▶ Jeu complet» et les chapitres l’ouvrent directement, la partie reste dans le navigateur), page visiteurs (<code>Info/</code>, la page produit sans envoi : «Copier le texte»), jeux (<code>Spiele/</code> : les jeux qui tournent entièrement dans le navigateur ; activés par défaut avec la page d’accueil ; la tuile «Coin jeux» apparaît dès qu’ils sont envoyés). Adresse par défaut <code>https://kevlaschef.com</code> (https seulement) et la clé d’envoi : jamais réaffichée, jamais dans le journal ; une nouvelle adresse la supprime. En option une «Adresse publique» propre (p. ex. <code>https://moveeye.kevlaschef.com/</code>, https seulement) pour «Ouvrir la page d’accueil» et la vérification – l’envoi passe toujours par l’adresse de l’espace web, la clé reste. Si l’hébergeur protège les pages par un mot de passe, la vérification affiche «🔒 protégé (mot de passe)» ; tu le définis chez l’hébergeur, MoveEye ne le connaît ni ne l’enregistre jamais. Seuls les fichiers modifiés sont envoyés, jamais pendant une alarme. Trois interrupteurs choisissent ce qui est public : «Page d’accueil» (désactivée par défaut), «📻 Radio du téléphone» (<code>Funk/</code>) et «🎮 Simulateur» (<code>Sim/</code> + page de test), activés par défaut. Une partie désactivée n’est pas envoyée ; ce qui est déjà sur l’espace web reste intact (jamais supprimé) ; tout désactivé = rien à publier. Ensuite MoveEye vérifie chaque adresse publique (statut, taille, type, redirections, Content-Security-Policy). La page d’accueil commence par le choix <b>🎮 Jouer</b> (carte du grand-père, coin jeux) ou <b>📷 Tester MoveEye</b> (MoveEye, simulateur, labo du robot), la page visiteurs est tout en bas ; le navigateur retient le choix, <code>#gamen</code> et <code>#testen</code> après l’adresse choisissent directement. La radio du téléphone n’y a pas de tuile, son adresse <code>Funk/</code> reste valable. <b>▶ Tester</b> sur la page d’accueil ouvre le simulateur et MoveEye dans une seule fenêtre (partagé, téléphone ou petit) ; si quelqu’un teste déjà, tu peux attendre.</li>
it|<li><b>🌐 Homepage</b> (Impostazioni › Sistema e aggiornamenti › Sviluppatore – solo con l’area sviluppatore attiva –, solo l’amministratore): carica le tue pagine pubbliche sul tuo spazio web – pagina iniziale, radio del telefono (<code>Funk/</code>), simulatore nel browser (<code>Sim/</code>, solo il pacchetto firmato «sim-web.zip») e <code>Sim/test.html</code>, il laboratorio robot come pagina propria (<code>Roboter/</code>, solo il pacchetto firmato «roboter-web.zip»; il riquadro lo apre direttamente), il gioco «La mappa del nonno» come pagina propria (<code>Grossvater/</code>, solo il pacchetto firmato «grossvater-web.zip»; «▶ Gioco completo» e i capitoli lo aprono direttamente, la partita resta nel browser), pagina visitatori (<code>Info/</code>, la pagina del prodotto senza invio: «Copia il testo»), giochi (<code>Spiele/</code>: i giochi che girano interamente nel browser; attivi di fabbrica con la pagina iniziale; il riquadro «Angolo giochi» appare appena sono caricati). Indirizzo di fabbrica <code>https://kevlaschef.com</code> (solo https) e la chiave di caricamento: mai più mostrata, mai nel registro; un nuovo indirizzo la cancella. Facoltativo un proprio «Indirizzo pubblico» (p. es. <code>https://moveeye.kevlaschef.com/</code>, solo https) per «Aprire la homepage» e la verifica – il caricamento passa sempre dall’indirizzo dello spazio web, la chiave resta. Se l’host protegge le pagine con una password, la verifica mostra «🔒 protetto (password)»; la imposti presso l’host, MoveEye non la conosce né la salva mai. Vengono caricati solo i file modificati, mai durante un allarme. Tre interruttori scelgono cosa è pubblico: «Pagina iniziale» (spenta di fabbrica), «📻 Radio del telefono» (<code>Funk/</code>) e «🎮 Simulatore» (<code>Sim/</code> + pagina di test), accesi di fabbrica. Una parte spenta non viene caricata; ciò che è già sullo spazio web resta intatto (mai cancellato); tutti spenti = niente da pubblicare. Poi MoveEye verifica ogni indirizzo pubblico (stato, dimensione, tipo, reindirizzamenti, Content-Security-Policy). La pagina iniziale comincia con la scelta <b>🎮 Gioca</b> (mappa del nonno, angolo giochi) o <b>📷 Prova MoveEye</b> (MoveEye, simulatore, laboratorio robot), in fondo c’è la pagina visitatori; il browser ricorda la scelta, <code>#gamen</code> e <code>#testen</code> dopo l’indirizzo scelgono direttamente. La radio del telefono non ha un riquadro lì, il suo indirizzo <code>Funk/</code> resta valido. <b>▶ Prova</b> nella pagina iniziale apre simulatore e MoveEye in una sola finestra (diviso, telefono o piccolo); se qualcuno sta già provando, puoi aspettare.</li>
rm|<li><b>🌐 Pagina d’entrada</b> (Parameters › Sistem ed actualisaziuns › Sviluppader – mo cun il sectur da sviluppader activà –, mo l’administratur): chargia tias paginas publicas sin tes spazi web – pagina d’entrada, radio dal telefonin (<code>Funk/</code>), simulatur en il browser (<code>Sim/</code>, mo il pachet signà «sim-web.zip») e <code>Sim/test.html</code>, il labor dal robot sco atgna pagina (<code>Roboter/</code>, mo il pachet signà «roboter-web.zip»; la plattina al avra directamain), il gieu «La charta dal tat» sco atgna pagina (<code>Grossvater/</code>, mo il pachet signà «grossvater-web.zip»; «▶ Gieu cumplet» ed ils chapitels al avran directamain, il stadi dal gieu resta en il browser), pagina per visitaders (<code>Info/</code>, la pagina dal product senza trametter: «Copiar il text»), gieus (<code>Spiele/</code>: ils gieus che curran cumplettamain en il browser; activà da fabrica cun la pagina d’entrada; la plattina «Chantun da gieus» cumpara uschespert ch’els èn chargiads). Adressa da fabrica <code>https://kevlaschef.com</code> (mo https) e la clav da chargiar: mai pli mussada, mai en il protocol; ina nova adressa la stizza. Facultativ in’atgna «Adressa publica» (p. ex. <code>https://moveeye.kevlaschef.com/</code>, mo https) per «Avrir la pagina d’entrada» e la controlla – chargià vegn vinavant sur l’adressa dal spazi web, la clav resta. Sch’il host protegia las paginas cun in pled-clav, mussa la controlla «🔒 protegì (pled-clav)»; il pled-clav defineschas tar il host, MoveEye n’al enconuscha e memorisescha mai. Chargià vegn mo quai ch’è midà, mai durant in alarm. Trais interruptuders tschernan tge ch’è public: «Pagina d’entrada» (deactivada da fabrica), «📻 Radio dal telefonin» (<code>Funk/</code>) e «🎮 Simulatur» (<code>Sim/</code> + pagina da test), activads da fabrica. Ina part deactivada na vegn betg chargiada; quai ch’è gia sin il spazi web resta intact (mai stizzà); tut deactivà = nagut da publitgar. Suenter controllescha MoveEye mintga adressa publica (status, grondezza, tip, deviaziuns, Content-Security-Policy). La pagina d’entrada cumenza cun la tscherna <b>🎮 Giugar</b> (charta dal tat, chantun da gieus) u <b>📷 Testar MoveEye</b> (MoveEye, simulatur, labor dal robot), giudim è la pagina per visitaders; il browser sa regorda da la tscherna, <code>#gamen</code> e <code>#testen</code> suenter l’adressa tschernan directamain. Il radio dal telefonin n’ha là nagina plattina, sia adressa <code>Funk/</code> vala vinavant. <b>▶ Empruvar</b> sin la pagina d’entrada avra simulatur e MoveEye en ina fanestra (dividì, telefonin u pitschen); sch’insatgi emprova gia, pos ti spetgar.</li>
"""


def _help_hp(doc, lang):
    try:
        li = dict(x.split("|", 1) for x in HP_HELP_HTML.strip().split("\n") if "|" in x).get(lang)
    except ValueError:
        li = None
    i = doc.find('<section id="morse"')
    j = doc.find("</ul></section>", i)
    return doc if not li or i < 0 or j < 0 or "🌐 " in doc[i:j] else doc[:j] + li + doc[j:]


_hp_en_hp = HELP_PAGE.find('<div lang="en">')
if _hp_en_hp > 0:
    HELP_PAGE = _help_hp(HELP_PAGE[:_hp_en_hp], "de") + _help_hp(HELP_PAGE[_hp_en_hp:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_hp(HELP_X[_L], _L)


# ---- self-test (only for --self-test) ----------------------------------------------------------------------------------------------
def homepage_selftest():
    for k, v in HP_TEXTS.items():
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "639zzzh: text " + k
    assert "hp_key" in USER_SETTINGS_DENY and "hp_key" in APPKEY_DENY_KEYS and "/api/homepage" in APPKEY_DENY_PATHS
    assert not any(t[1] == "hp_key" for t in TEXTS), "the key is no schema text (never in /api/state)"
    assert hp_base_ok("https://kevlaschef.com") and not hp_base_ok("http://kevlaschef.com") and not hp_base_ok("https://a.b/x?y")
    o = "https://kevlaschef.com"
    assert any("connect-src" in k for k, _ in hp_csp("default-src 'self'; connect-src 'none'", o))
    assert any("wasm-unsafe-eval" in k for k, _ in hp_csp("script-src 'self' 'unsafe-inline'", o))
    assert not hp_csp("default-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'", o)
    f = hp_funk_files()
    assert set(f) == {"index.html", "manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "stego.js"}, sorted(f)
    assert b'"stego.js"' in f["sw.js"] and b'<script src="stego.js"></script>' in f["index.html"] and b"MWStego" in f["stego.js"]
    assert all(_HP_NAME_RE.match(n) for n in f) and all(_HP_NAME_RE.match(n) for n in HP_SIM_NAMES)
    ix = hp_index_html([1, 2, 3], True, False, True)              # (29.11.2026: the game tile as before Grossvater/ is released)
    assert 'href="Funk/"' not in ix and hp_part("Funk/index.html") == "funk" and "Sim/" in ix and "index_audio_worklet.js" in HP_TEST_HTML
    assert 'href="demo/"' in ix and 'href="Sim/?grossvater=1"' in ix, "4.17.0: links to MoveEye and the game"
    hr = [HP_ROBOTER_DIR if k == "r" and hp_roboter_web() else h for _w, ks in HP_WELTEN for k in ks for h, x, _t, _s in HP_LINKS if x == k] + ["Info/"]
    assert [ix.index('href="%s"' % h) for h in hr] == sorted(ix.index('href="%s"' % h) for h in hr), "order of HP_WELTEN, the visitor page last"
    assert {k for _w, ks in HP_WELTEN for k in ks} | set(HP_NO_TILE) | {"i"} == {x[1] for x in HP_LINKS}, "every link belongs to a world, or has no tile on purpose"
    assert ix.index('id="wp-gamen"') < ix.index('class="tile t-g"') < ix.index('class="tile t-p"') < ix.index('id="wp-testen"') < ix.index('class="testb"') \
        < ix.index('class="tile t-m"') and ix.count('role="tab"') == ix.count('role="tabpanel"') == 2, "02.01.2027: the choice and its groups"
    assert all(len(v) == 5 and all(v) and all(x in ix for x in v) for v in HP_WAHL_TX.values()), "the choice: 5 languages"
    bl = hp_bild_items()
    assert len(bl) == 7 and all(x["path"] in ix and _HP_NAME_RE.match(x["path"][len(HP_BILD_DIR):]) and hp_part(x["path"]) == "start" and _hp_ours(x["path"])
                                and x["get"]().read(4) == b"RIFF" for x in bl) and sum(x["size"] for x in bl) < 400000, "pictures of the start page"
    assert hp_links_html("de", [], True, bild=lambda k: "").count("<img") == 0, "without pictures: the tiles still work"
    assert ix.count('class="testb" href="demo/testen"') == 1 and all(x in ix for x in HP_TEST_TX["btn.test"]), "24.12.2026: the button «Testen», 5 languages"
    assert [x[0] for x in HP_LINKS] == ["demo/", "Sim/?grossvater=1", "Spiele/", "Funk/", "Sim/", "Sim/?roboter=1", "Info/"] and all(len(x[2]) == len(x[3]) == 5 and all(x[2]) and all(x[3]) for x in HP_LINKS)
    assert all((s in ix) == (x[1] not in HP_NO_TILE) for x in HP_LINKS for s in x[2] + x[3]), "4.19.1: every text of a tile (5 languages) on the simple page"
    assert 'class="mweye"' in ix and "mws-b" in ix and "prefers-reduced-motion" in ix, "4.19.1: animated eye, still without motion"
    assert 'class="mws-p"' in ix and LOGO_RED in ix and "mws-w 7s" in ix and "mws-s .7s" in ix and "rotate(12deg)" in ix and ix.count('id="mwsg') == 1, \
        "22.11.2026: the shared symbol (144) with the walking red person"
    assert all('href="Sim/?grossvater=1&amp;kapitel=%d"' % n in ix for n in (1, 2, 3)) and "kapitel=4" not in ix, "22.11.2026: chapter chips"
    assert "kapitel=" not in hp_index_html([]) and "gv.all" in hp_index_html([]), "without chapters: only «Ganzes Spiel»"
    ix5 = hp_index_html([], False, False, True)
    assert ix.count('class="tile t-') == 6 and 'class="tiles n6 v-t"' in ix and ix5.count('class="tile t-') == 5 and "roboter=1" not in ix5 \
        and 'class="tiles n5 v-t"' in ix5, "22.11.2026: «🤖 Roboter-Labor» only with a Sim that knows ?roboter=1"
    assert not hp_roboter("3.79.0") and hp_roboter(HP_ROBOTER_SIM) and hp_roboter("3.95.0") and not hp_roboter(""), "HP_ROBOTER_SIM"
    lr, ls = hp_links_html("de", [], True, True), hp_links_html("de", [], True, False)
    assert 'href="Roboter/"' in lr and "roboter=1" not in lr and 'href="Sim/?roboter=1"' in ls and 'href="Roboter/"' not in ls, \
        "28.11.2026: the tile opens the lab of its own (Roboter/) once roboter-web.zip is released, before Sim/?roboter=1"
    assert hp_part("Roboter/index.html") == "sim" and _hp_ours("Roboter/index_pck1.wasm") and hp_part("Roboterx/a.b") is None, "Roboter/"
    lg, lo = hp_links_html("de", [1, 2, 3, 4], True, False, True), hp_links_html("de", [1, 2, 3, 4], True, False, False)
    assert 'href="Grossvater/" data-t="gv.all"' in lg and all('href="Grossvater/?kapitel=%d"' % n in lg for n in (1, 2, 3, 4)) \
        and "grossvater=1" not in lg and 'href="Sim/?grossvater=1&amp;kapitel=4"' in lo and "Grossvater/" not in lo, \
        "29.11.2026: the game tile opens the game of its own (Grossvater/) once grossvater-web.zip is released"
    assert hp_part("Grossvater/index.html") == "sim" and _hp_ours("Grossvater/index_pck1.wasm") and hp_part("Grossvaterx/a.b") is None
    assert SIM3D_GROSSVATER["stem"] == "grossvater-web" and SIM3D_ANHANG["grossvater"] == ("simulator3d/anhang/grossvater-web.zip", "grossvater-web.zip")
    assert SIM3D_ROBOTER["stem"] == "roboter-web" and SIM3D_ANHANG["roboter"] == ("simulator3d/anhang/roboter-web.zip", "roboter-web.zip")
    assert hp_gv_kapitel("3.77.0") == [] and hp_gv_kapitel("3.78.0") == [1, 2, 3, 4] and hp_gv_kapitel("3.84.0") == [1, 2, 3, 4] \
        and hp_gv_kapitel("3.85.0") == [1, 2, 3, 4, 5] and hp_gv_kapitel("3.86.0") == [1, 2, 3, 4, 5] \
        and hp_gv_kapitel("3.87.0") == hp_gv_kapitel("3.126.0") == [1, 2, 3, 4, 5, 6] \
        and hp_gv_kapitel("3.127.0") == hp_gv_kapitel("3.152.0") == [1, 2, 3, 4, 5, 6, 7] \
        and hp_gv_kapitel("3.153.0") == [n for n, _v in HP_GV_KAPITEL] == [1, 2, 3, 4, 5, 6, 7, 8] and hp_gv_kapitel("") == []
    assert all(len(v) == 5 and all(v) for v in HP_GV_TX.values()), "chips: 5 languages"
    assert all(HP_SYM.get(x[1]) for x in HP_LINKS) and ix.count('<svg class="sym"') == 6 and ix5.count('<svg class="sym"') == 5 \
        and not any(ord(c) > 0x2000 for v in HP_SYM.values() for c in v), "28.11.2026: every tile has its symbol (SVG sketch, no emoji)"
    assert all(len(v) == 5 and all(v) for v in HP_VIEW_TX.values()) and all(k in hp_tiles_tx() for k in HP_VIEW_TX), "switch «Ansicht»: 5 languages"
    assert ix.count('class="vsw"') == 1 and ix.index('class="vsw"') < ix.index("</main>") and all('data-v="%s"' % v in ix for v in ("t", "st", "s")) \
        and "try{localStorage" in ix and ix.count("mw.hp.ansicht") == 1, "28.11.2026: switch inside <main>, localStorage only in try"
    assert 'class="vsw" role="group" aria-labelledby="vsw-l" hidden>' in ix and 'v-t">' in ix and 'data-v="t" data-t="btn.vt" aria-pressed="true"' in ix \
        and '"mw.hp.ansicht.2"' in ix and 'v="t"' in HP_VIEW_JS, "30.11.2026 (Besitzer): homepage only «Text», switch hidden, new key"
    assert DEFAULTS.get("hp_info_on") is True and "hp_info_on" in USER_SETTINGS_DENY and hp_part("Info/index.html") == "info" and _hp_ours("Info/index.html")
    pg = hp_info_page().decode("utf-8")
    assert not INFO_HTML_GZ or ("[data-mw-exit]{display:none!important}" in pg and "/info/ask" not in pg and "/info/bild" not in pg
                                 and "Text kopieren" in pg and "__MAIL__" not in pg and ("window.PB=" not in pg) == (not hp_info_own())), "visitor page for the web space"
    if "info_ver" in globals() and globals().get("INFO2_HTML_GZ"):  # 19.12.2026 (owner): the homepage has the page of /info/ (v2; v1 only with the switch)
        assert hp_info_ver() == info_ver("x") and ("window.MW2TX=" in pg) == (info_ver("x") == 2) and "/info/?v=" not in pg \
            and 'id="gv' not in pg and 'id="ask"' in pg, "19.12.2026: homepage = the same guest page as /info/"
    assert DEFAULTS.get("hp_start_on") is False and "hp_start_on" in USER_SETTINGS_DENY, "start page: off by default, admin only"
    assert DEFAULTS.get("hp_funk_on") is True and DEFAULTS.get("hp_sim_on") is True and "hp_sim_on" in USER_SETTINGS_DENY, "funk / sim: on by default"
    assert hp_public_ok("https://moveeye.kevlaschef.com") == "https://moveeye.kevlaschef.com/" and not hp_public_ok("http://moveeye.kevlaschef.com/")
    assert not hp_public_ok("https://user:pw@moveeye.kevlaschef.com/") and not hp_public_ok("https://a.ch/x?pw=1")
    assert [hp_part(x) for x in ("index.html", "Funk/sw.js", "Sim/test.html", "sim/x.js")] == ["start", "funk", "sim", None]
    ixo = hp_index_html([1, 2, 3], True, False, False)      # 22.12.2026 (owner): the games lie on the homepage, never a link to the Raspberry Pi
    assert '<a class="tile t-p" href="Spiele/">' in ix and "demo/party" not in ix + ixo and "t-p\"" not in ixo and 'class="tiles n5 v-t"' in ixo
    k1 = {k: CFG.get(k) for k in ("hp_spiele_on", "hp_start_on")}
    try:
        for sw, st_on, want in ((-1, False, False), (-1, True, True), (0, True, False), (1, False, True)):
            CFG.update(hp_spiele_on=sw, hp_start_on=st_on)
            assert hp_part_on("spiele") is want, "games: by default together with the start page"
    finally:
        CFG.update(k1)
    assert DEFAULTS.get("hp_spiele_on") == -1 and "hp_spiele_on" in USER_SETTINGS_DENY and hp_part("Spiele/schach/index.html") == "spiele" and _hp_ours("Spiele/web.js")
    assert re.fullmatch(r"[0-9a-f]{64}", HP_SPIELE_PKG["sha256"]) and HP_SPIELE_PKG["size"] < 40 * 1024 * 1024
    assert _HP_SPIELE_RE.match("schach/lib/chess.js") and not _HP_SPIELE_RE.match("a/b.min.js") and not _HP_SPIELE_RE.match("../a.js")
    k0 = CFG.get("hp_key")
    try:
        CFG["hp_key"] = "SelbsttestSchluessel123"
        assert "SelbsttestSchluessel123" not in json.dumps(hp_status()) and "•••" in _hp_clean("x SelbsttestSchluessel123")
    finally:
        CFG["hp_key"] = k0
    return True


SELFTEST_EXTRA.append(("Homepage: web space upload, check of the public addresses, texts (639zzzh)", homepage_selftest))
'''
zd_exec(HP_PY and "\n" * 101 + HP_PY, "639zzzh_homepage.py")   # line 102 of HP_PY = line 102: the line numbers are those of this file
