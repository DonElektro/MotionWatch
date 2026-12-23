#@ MoveEye – Teil 639zzzzw_hp_selbst: «🔄 Homepage (Host)» – die MoveEye beim Host hält die Homepage selbst aktuell (stündlich versions.json, nur signierte Pakete direkt in den Homepage-Ordner, ohne Pi und ohne Upload-Schlüssel). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: _639zzzzw_hp_selbst_routes() (ROUTE_HOOKS: /api/hp_selbst (POST), /hp-selbst), _pf_hs() (PAGE_FILTERS), hs_dir_raw(), hs_dir_env(),
#@    hs_dir(), HsErr
#@ Überschreibt: _host_path_ok (639zzzzw_host_demo)
#@ Startet: –
#@ Tests: werkzeuge/demo_start_test.py, werkzeuge/host_demo_test.py, werkzeuge/hp_ordner_test.py, werkzeuge/hp_selbst_test.py,
#@    werkzeuge/web_moveeye_test.py, hp_selbst_selftest
#@ Entscheide: Homepage hält sich ohne Pi aktuell (Besitzer 29.11.2026); gelöscht wird nur die eigene ältere Datei in Pakete/ (29.11.2026);
#@    Ordner ohne MW_HP_ORDNER suchen (02.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (29.11.2026): die Homepage soll sich ohne Raspberry Pi aktuell halten. Bisher lädt die MoveEye auf dem
# Pi die Dateien über die Upload-Schnittstelle des Webspace hoch (639zzzh, mit Schlüssel). Neu macht die MoveEye, die schon
# beim Host läuft (Host-Modus 639zzzzw, gestartet von demo_start.py, aktualisiert sich signiert selbst), die Arbeit selbst:
#   * Stündlich versions.json (raw.githubusercontent.com, If-None-Match: meist nur «304 nicht geändert»); geladen wird nur,
#     was eine neue Nummer / neue Prüfsumme hat.
#   * Geschrieben wird lokal in den Homepage-Ordner (Umgebungsvariable MW_HP_ORDNER beim Host, absolut; kein Feld auf der
#     Seite: im Host-Modus ist jeder Besucher Administrator, ein Pfad über das Web wäre ein Schreibzugang irgendwohin):
#       Pakete/  MoveEye (webcam_bewegung_X_Y_Z.py + moveeye_daten_X_Y_Z.zip), Simulator Windows / Linux / Pi
#                (sim.anhang + die eingefrorenen Felder sim.win / sim.linux, das neuere gültige gewinnt wie in Teil 300),
#                Kartenpakete Trinkwasser / Draussen (Pins OP_FILES der neusten geprüften MoveEye-Datei, sonst die eigenen),
#                dazu stand.json (was liegt da, Nummer, SHA-256) und eine Kopie der signierten versions.json
#       Sim/ Roboter/ Grossvater/  die Web-Pakete sim-web.zip / roboter-web.zip / grossvater-web.zip ausgepackt, dieselben
#                Dateien wie der Weg über den Pi (hp_sim_check von 639zzzh)
#   * Regeln wie Teil 300 / 397 / hp_update.sh: nur gültig signierte Einträge (Ed25519 «MotionWatch|ver|file|sha256»,
#     sim_manifest_verify), die Adresse muss genau stimmen (MoveEye: <Quelle>/<Datei>; Anhang: …/sim-<Nummer>/<Name>; Pi:
#     dasselbe; Karten: OP_BASE + Tag + Name), Grösse höchstens die signierte, SHA-256 genau die signierte; nie eine ältere
#     Nummer als die schon geschriebene; was nicht stimmt, wird nie benutzt (die alte Datei bleibt). Erst eine versteckte
#     Teil-Datei «.name.hs-part» im selben Ordner, dann os.replace (atomar), dann der Eintrag in stand.json.
#   * Beide Wege dürfen schreiben: der Pi (639zzzh) lädt weiter hoch, wenn er etwas Neues hat (das ist dann die neuste
#     signierte Version). Schreibt er etwas anderes über Sim/ / Roboter/ / Grossvater/ als hier zuletzt geschrieben (eine
#     ältere Version), stellt die nächste Prüfung die neuste signierte wieder her (höchstens einmal in 24 h pro Paket); gleiche
#     Bytes zählen nicht als Änderung. Die neuere gültige Version gewinnt. Nichts vom Weg über den Pi wird entfernt.
#   * Schreibrechte: vor jeder Arbeit eine Probe in jedem Ordner (Datei mit O_EXCL anlegen, umbenennen, löschen) – die
#     Ordner, die die Upload-Schnittstelle angelegt hat, können einem anderen Benutzer gehören. Fehlt ein Recht: nichts wird
#     geschrieben, klare Meldung auf der Seite (welcher Ordner, welcher Fehler) und eine Zeile im Protokoll, kein Absturz.
#   * Platz: nie mehr als 500 MB im Homepage-Ordner (die Grenze des Webspace, HP_MAX_TOTAL) und mindestens 150 MB frei; voll =
#     melden, nichts schreiben und eine Push-Nachricht an den Besitzer über den bestehenden Weg der Host-MoveEye (feedback_send,
#     Teil 370 - die einzige Nachricht, die der Host hinaus darf; kein neues Thema), höchstens 1 in 24 h. Gelöscht wird nur
#     die eigene ältere MoveEye-Datei in Pakete/, nach dem Schreiben der neuen (Schalter hs_old_del, ab Werk an).
#   * Host-Sperren (639zzzzw) bleiben: nur der Faden «hp-selbst» darf zu GitHub (HOST_DL_THREADS) und nur er darf im
#     Homepage-Ordner schreiben (_host_path_ok umhüllt, Faden + Ordner); kein Schlüssel, kein Passwort, nichts gesendet.
#   * Seite /hp-selbst (Mehr → «🔄 Homepage (Host)», nur Administrator): zuletzt geprüft / zuletzt aktualisiert / Fehler,
#     Ordner und Schreibrechte, jedes Paket mit Nummer und Zustand, Knopf «Jetzt prüfen» (höchstens einmal pro Minute).
# Warum in der ZIP (zd_exec): der Teil aktualisiert die Homepage, nicht MoveEye selbst (kein Start, Schutz, Alarm, Update oder
#   Reparatur des Geräts), und er läuft nur im Host-Modus – den gibt es ohne ZIP gar nicht (640 lehnt --host-modus ab). Die
#   ZIP ist über ZD_SHA256 der signierten Hauptdatei mit signiert. Ausserhalb des Literals nur die Sperrlisten.
# Test: werkzeuge/hp_selbst_test.py (lokale Server: gute Signatur, falsche SHA, alte Nummer, falsche Adresse, fehlende
#   Schreibrechte, Pi-Weg dazwischen, Host-Sperren).
# ----------------------------------------------------------------------------
# Entscheid des Besitzers (29.11.2026): gelöscht wird nur die eigene ältere MoveEye-Datei in Pakete/ (von hier geschrieben),
# Schalter «hs_old_del» ab Werk AN (nur Administrator; Seite /hp-selbst); es bleibt immer die neuste Fassung jedes Pakets.
# Auftrag des Besitzers (02.12.2026, «MW_HP_ORDNER nicht setzen müssen»): ohne Umgebungsvariable sucht MoveEye den
# Homepage-Ordner selbst (hs_resolve / hs_scan): Programmordner und seine Eltern bis 3 Ebenen hoch, darin zuerst die typischen
# Webspace-Ordner (public_html, www, htdocs, httpdocs, web) und deren direkte Unterordner, dann alles bis Tiefe 3; keine
# Systemordner, keine versteckten Ordner, Symlinks werden nicht verfolgt, höchstens HS_SCAN_MAX Ordner / HS_SCAN_SEC Sekunden.
# Treffer = index.html der MoveEye-Startseite (Markierung von hp_index_html / 639zzzzf: «MoveEye</h1>», Kacheln «class="tile t-»
# mit «data-t="btn.») UND mindestens zwei von Pakete/, Sim/, Roboter/, Grossvater/. Entscheid des Besitzers (02.12.2026, «ohne
# Klick»): auch ohne Startseite ein Treffer, wenn Sim/index.html die Seite des Browser-Simulators ist («<title>MoveEye Sim 3D</title>»
# = config/name von simulator3d/project.godot, und der Teile-Lader «/*mw-teile*/» von werkzeuge/sim_web_paket.py; Labor und
# Grossvater haben eigene Titel) und dazu mindestens einer von Pakete/, Roboter/, Grossvater/ da ist. Genau ein Treffer + Schreibprobe (legt
# nichts an) = automatisch genommen («Ordner automatisch gefunden», Protokoll + Seite). Keiner / mehrere = nichts geschrieben,
# die Kandidaten (auch ohne Startseite) stehen auf der Seite, der Admin übernimmt einen per Knopf (hs_dir_pick, Einstellungen
# in DATA_DIR, nie im Repository). Vorrang: Umgebungsvariable > gespeicherte Wahl > Suche. Die Wahl gilt nur, solange der Ordner
# noch wie ein Homepage-Ordner aussieht und im Suchbereich liegt (ein Pfad aus /api/settings allein öffnet nichts).
_HS_CFG = {"hs_old_del": True, "hs_dir_pick": ""}
for _k, _v in _HS_CFG.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(_HS_CFG)
APPKEY_DENY_KEYS.update(_HS_CFG)
LOCK_DENY_KEYS.update(_HS_CFG)
APPKEY_DENY_PATHS.update({"/api/hp_selbst", "/hp-selbst"})
LOCK_DENY_PATHS.add("/api/hp_selbst")

HS_PY = r'''HS_ENV = "MW_HP_ORDNER"                                  # the homepage folder on the host (absolute path; only from the environment)
HS_QUELLE = SIM3D_BASE                                     # versions.json and the files in the repository (tests: a local server)
HS_TICK = 3600.0                                           # s: one look at versions.json per hour
HS_FIRST = 240.0                                           # s after the start (the host starts MoveEye - let it settle)
HS_GAP = 60.0                                              # s: «Check now» at most once a minute (on the host every visitor is admin)
HS_FREE_MIN = 150 * 1024 * 1024                            # so much stays free on the disk of the homepage
HS_TOTAL_MAX = 500 * 1024 * 1024                           # the whole homepage folder (the limit of the web space, HP_MAX_TOTAL)
HS_REPAIR = 24 * 3600                                      # s: a package changed by another way is restored at most once a day
HS_TEST_HTTP = False                                       # tests only: http://127.0.0.1 instead of https
HS_THREAD = "hp-selbst"
HS_SUBS = ("Pakete", "Sim", "Roboter", "Grossvater")
HS_SLOTS = ("trinkwasser", "draussen", "mw", "roboter", "pi", "linux", "win", "web", "grossvater")   # small ones first
HS_SIM_DIR = {"web": "Sim", "roboter": "Roboter", "grossvater": "Grossvater"}                       # unpacked (like 639zzzh)
HS_SIM_FILE = {"win": "MotionWatch3D_Simulator.zip", "linux": "MoveEyeSim3D_Linux.zip", "pi": "MoveEyeSim3D_Pi.zip"}
HS_LABEL = {"mw": "MoveEye (program + data file)", "win": "Simulator for Windows", "linux": "Simulator for Linux",
            "pi": "Simulator for the Raspberry Pi", "web": "Simulator in the browser (Sim/)", "roboter": "Robot lab (Roboter/)",
            "grossvater": "Grandfather’s map (Grossvater/)", "trinkwasser": "Map package «Drinking water»",
            "draussen": "Map package «Outdoors»"}
_HS_OSM_RE = re.compile(r"^(trinkwasser|draussen)-ch-(\d{1,4})\.zip$")
_HS_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,60}\.[a-z0-9]{1,12}$")
HS = {"lock": threading.Lock(), "busy": "", "prog": {}, "wake": threading.Event(), "force": False, "run": False,
      "t_manual": 0.0, "next": 0.0, "root": "", "src": "", "probe": ""}


class HsErr(Exception):
    def __init__(self, kind, detail=""):
        super().__init__(kind)
        self.kind, self.detail = kind, str(detail or "")[:160]


if "HOST_DL_THREADS" in globals():                        # 639zzzzw: on the host only this thread may reach GitHub (signed files)
    HOST_DL_THREADS = tuple(HOST_DL_THREADS) + (HS_THREAD,)


def hs_dir_raw():
    return str(os.environ.get(HS_ENV) or "").strip()


def hs_dir_env():
    """the folder of the environment variable (real path) or "" - only an absolute path, only an existing folder"""
    p = hs_dir_raw()
    if not p or not os.path.isabs(p):
        return ""
    p = os.path.realpath(p)
    return p if os.path.isdir(p) else ""


def hs_dir():
    """the homepage folder (real path) or "": the environment variable first, else what hs_resolve found (chosen / automatic)"""
    if hs_dir_raw():
        return hs_dir_env()
    return HS.get("root") or ""


# ---- finding the folder by itself (02.12.2026) ----------------------------------------------------------------------------------------
HS_SCAN_FROM = ""                                          # tests only: search from here instead of the program folder (HERE)
HS_SCAN_UP = 3                                             # the program folder and its parents up to 3 levels
HS_SCAN_DEPTH = 3                                          # below each of them at most 3 levels
HS_SCAN_MAX = 4000                                         # folders looked at, at most
HS_SCAN_SEC = 3.0                                          # s, at most
HS_WEB_NAMES = ("public_html", "www", "htdocs", "httpdocs", "web")
HS_SCAN_SKIP_ABS = ("/proc", "/sys", "/dev", "/run", "/boot", "/etc", "/usr", "/bin", "/sbin", "/lib", "/lib32", "/lib64", "/libx32",
                    "/snap", "/tmp", "/mnt", "/media", "/lost+found", "/var/lib", "/var/cache", "/var/log", "/var/tmp", "/var/spool",
                    "/var/run", "/var/lock", "/var/mail", "/var/backups")
HS_SCAN_SKIP_NAMES = ("node_modules", "__pycache__", "site-packages", "demo_daten", "recordings", "venv")
HS_MARKS = ("MoveEye</h1>", 'class="tile t-', 'data-t="btn.')   # the start page of the homepage (hp_index_html, 639zzzzf)
HS_SIM_MARKS = ("<title>MoveEye Sim 3D</title>", "/*mw-teile*/")   # Sim/index.html of the browser simulator (sim_web_paket.py)


def _hs_short(p):
    """a folder for the page / the log: the home folder as «~» (never more than 120 characters)"""
    p = str(p or "")
    h = os.path.expanduser("~").rstrip(os.sep)
    if h and h != "~" and (p == h or p.startswith(h + os.sep)):
        p = "~" + p[len(h):]
    return p if len(p) <= 120 else "…" + p[-119:]


def _hs_cid(p):
    import hashlib
    return hashlib.sha256(os.fsencode(p)).hexdigest()[:12]


def hs_scan_roots():
    base = os.path.realpath(HS_SCAN_FROM or HERE)
    out = [base]
    for _i in range(HS_SCAN_UP):
        up = os.path.dirname(out[-1])
        if up == out[-1]:
            break
        out.append(up)
    return out


def _hs_skip(p, base):
    """a system folder (unless the search starts inside it), a hidden folder or one that is never a homepage"""
    nm = os.path.basename(p)
    if nm.startswith(".") or nm in HS_SCAN_SKIP_NAMES or os.path.realpath(p) == os.path.realpath(DATA_DIR):
        return True
    return p in HS_SCAN_SKIP_ABS and not (base == p or base.startswith(p + os.sep))


def _hs_subs(p):
    """which of Pakete/ Sim/ Roboter/ Grossvater/ are real folders (no symlinks) in p"""
    out = []
    for s in HS_SUBS:
        try:
            if os.path.isdir(os.path.join(p, s)) and not os.path.islink(os.path.join(p, s)):
                out.append(s)
        except OSError:
            pass
    return out


def _hs_marked(p, sub="", marks=None):
    """index.html in p (or in p/sub) is the start page of the homepage / the browser simulator (a real file, not a symlink)"""
    f = os.path.join(p, sub, "index.html") if sub else os.path.join(p, "index.html")
    marks = marks or HS_MARKS
    try:
        if os.path.islink(f) or not os.path.isfile(f):
            return False
        with open(f, "rb") as fh:
            t = fh.read(800 * 1024).decode("utf-8", "replace")
    except OSError:
        return False
    return all(m in t for m in marks)


def _hs_why(p, subs=None):
    """why p is a hit: "start" (the start page + two of the four), "sim" (Sim/ with the browser simulator + one more) or "" """
    subs = _hs_subs(p) if subs is None else subs
    if len(subs) >= 2 and _hs_marked(p):
        return "start"
    if "Sim" in subs and len(subs) >= 2 and _hs_marked(p, "Sim", HS_SIM_MARKS):
        return "sim"
    return ""


def _hs_in_area(p):
    """p is at most HS_SCAN_DEPTH levels below one of the search roots and not a system folder"""
    base = hs_scan_roots()[0]
    for r in hs_scan_roots():
        rel = os.path.relpath(p, r)
        if rel == "." or rel.startswith(".."):
            continue
        parts = rel.split(os.sep)
        if len(parts) <= HS_SCAN_DEPTH and not any(_hs_skip(os.path.join(r, *parts[:i + 1]), base) for i in range(len(parts))):
            return True
    return False


def _hs_pick_ok(p):
    """a chosen folder still counts: absolute, its own real path, a folder in the search area with at least two of the four"""
    p = str(p or "")
    return bool(p) and os.path.isabs(p) and os.path.realpath(p) == p and os.path.isdir(p) and _hs_in_area(p) and len(_hs_subs(p)) >= 2


def hs_scan():
    """look for the homepage folder -> {"t", "hits": [paths], "cands": [{"p", "id", "show", "hit", "subs"}], "full"}"""
    t0 = time.time()
    roots = hs_scan_roots()
    base = roots[0]
    seen, cands, n, full = set(), [], 0, False

    def look(p):
        nonlocal n
        if p in seen:
            return
        seen.add(p)
        n += 1
        subs = _hs_subs(p)
        if len(subs) >= 2:
            why = _hs_why(p, subs)
            cands.append({"p": p, "id": _hs_cid(p), "show": _hs_short(p), "hit": bool(why), "why": why, "subs": subs})

    def kids(p):
        try:
            with os.scandir(p) as it:
                return sorted(e.path for e in it if e.is_dir(follow_symlinks=False) and not _hs_skip(e.path, base))
        except OSError:
            return []

    for r in roots:                                        # first the usual names of a web space and their folders
        for w in HS_WEB_NAMES:
            d = os.path.join(r, w)
            if os.path.isdir(d) and not os.path.islink(d) and not _hs_skip(d, base):
                look(d)
                for k in kids(d):
                    look(k)
    for r in roots:                                        # then everything up to the depth (breadth first)
        level = [r]
        for depth in range(HS_SCAN_DEPTH + 1):
            nxt = []
            for p in level:
                if n >= HS_SCAN_MAX or time.time() - t0 > HS_SCAN_SEC:
                    full = True
                    break
                look(p)
                if depth < HS_SCAN_DEPTH and os.path.basename(p) not in HS_SUBS:
                    nxt.extend(kids(p))
            level = nxt
            if full or not level:
                break
        if full:
            break
    cands.sort(key=lambda c: (not c["hit"], c["p"]))
    return {"t": int(time.time()), "hits": [c["p"] for c in cands if c["hit"]], "cands": cands[:12], "full": full,
            "ms": int((time.time() - t0) * 1000)}


def hs_resolve(st, scan=True):
    """which folder: the environment variable > the choice of the administrator > the search (one hit + write check).
    Sets HS["root"] / HS["src"]; the search and the automatic folder stay in st (hp_selbst.json). -> (root, src)"""
    if hs_dir_raw():
        HS.update(root="", src="env")
        return hs_dir_env(), "env"
    pick = str(CFG.get("hs_dir_pick") or "")
    st["pick_bad"] = bool(pick) and not _hs_pick_ok(pick)
    if pick and not st["pick_bad"]:
        HS.update(root=pick, src="pick")
        return pick, "pick"
    auto = str(st.get("auto_dir") or "")
    if auto and _hs_pick_ok(auto) and _hs_why(auto):
        HS.update(root=auto, src="auto")
        return auto, "auto"
    HS.update(root="", src="")
    if auto and scan:
        st["auto_dir"] = ""
        log_event("sys", "Homepage (host): the folder found automatically is no longer valid - searching again")
    if not scan:
        return "", ""
    sc = hs_scan()
    st["scan"] = sc
    st["auto_bad"] = None
    if len(sc["hits"]) == 1:
        p = sc["hits"][0]
        HS["probe"] = p                                     # the write check may write here (host lock, _host_path_ok)
        try:
            probs = hs_write_check(p, mk=False)
        finally:
            HS["probe"] = ""
        if probs:
            st["auto_bad"] = [_hs_short(p), ", ".join("%s %s" % (a, b) for a, b in probs)[:160]]
        else:
            st["auto_dir"] = p
            HS.update(root=p, src="auto")
            log_event("sys", "Homepage (host): folder found automatically: " + _hs_short(p))
            return p, "auto"
    return "", ""


def hs_on():
    return bool(globals().get("HOST", {}).get("on"))


def _hs_in(p, root):
    try:
        ap = os.path.realpath(os.path.abspath(os.fsdecode(p)))
    except (TypeError, ValueError):
        return False
    return bool(root) and (ap == root or ap.startswith(root + os.sep))


if "_host_path_ok" in globals():
    _host_path_ok_hs = _host_path_ok

    # wraps: _host_path_ok (639zzzzw) - the thread «hp-selbst» may also write in the homepage folder, nobody else
    def _host_path_ok(p):
        if _host_path_ok_hs(p):
            return True
        return threading.current_thread().name == HS_THREAD and (_hs_in(p, hs_dir()) or _hs_in(p, HS.get("probe") or ""))


def _hs_file():
    return os.path.join(DATA_DIR, "hp_selbst.json")


def hs_state():
    try:
        with open(_hs_file(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def hs_save(st):
    try:
        tmp = _hs_file() + ".part"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f)
        os.replace(tmp, _hs_file())
    except (OSError, TypeError, ValueError) as _qe:
        log_quiet("homepage.host_save", _qe)


def _hs_url_ok(u):
    u = str(u or "")
    return u.startswith("https://") or (HS_TEST_HTTP and u.startswith("http://127.0.0.1:"))


def _hs_final_ok(u):
    """where a download may end up after redirects: GitHub only (tests: 127.0.0.1)"""
    from urllib.parse import urlparse
    try:
        pu = urlparse(u)
    except ValueError:
        return False
    if HS_TEST_HTTP and pu.scheme == "http" and pu.hostname == "127.0.0.1":
        return True
    gh = tuple(globals().get("HOST_GH") or ()) + tuple(_GH_HOSTS) + ("release-assets.githubusercontent.com",)
    return pu.scheme == "https" and (pu.hostname or "").lower() in gh


def _hs_req(url, extra=None):
    h = {"User-Agent": "MoveEye-Homepage/" + APP_VERSION, "Cache-Control": "no-cache"}
    h.update(extra or {})
    return urllib.request.Request(url, headers=h)          # never a key (not _upd_request: no GitHub token either)


def _hs_get(url, dest, size, sha):
    """download url into dest (a part file) - at most size bytes, exactly this sha256; else HsErr and no file"""
    import hashlib
    if not _hs_url_ok(url):
        raise HsErr("address wrong", url[:80])
    h = hashlib.sha256()
    got = 0
    try:
        with urllib.request.urlopen(_hs_req(url), timeout=60) as r, open(dest, "xb") as f:
            if not _hs_final_ok(r.geturl()):
                raise HsErr("address wrong", "redirect")
            while True:
                b = r.read(1 << 16)
                if not b:
                    break
                got += len(b)
                if got > size:
                    raise HsErr("checksum wrong", "too large")
                f.write(b)
                h.update(b)
                HS["prog"]["got"] = HS["prog"].get("base", 0) + got
    except HsErr:
        _hs_rm(dest)
        raise
    except Exception as e:
        _hs_rm(dest)
        raise HsErr("download failed", getattr(e, "code", None) or e.__class__.__name__)
    if h.hexdigest() != str(sha).lower():
        _hs_rm(dest)
        raise HsErr("checksum wrong", "sha256")
    return got


def _hs_rm(p):
    try:
        os.remove(p)
    except OSError:
        pass


def _hs_sha_file(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---- the write check ---------------------------------------------------------------------------------------------------------------
def hs_write_check(root, mk=True):
    """try to write in the homepage folder and in each of its folders (create with O_EXCL, rename, delete) -> [(folder, reason)];
    mk=False (a folder found by the search, not chosen yet): creates no folder, only the ones that are there are tried"""
    import errno as _er
    probs = []
    for sub in ("",) + HS_SUBS:
        d = os.path.join(root, sub) if sub else root
        p = os.path.join(d, ".moveeye-schreibprobe-%d.tmp" % os.getpid())
        q = os.path.join(d, ".moveeye-schreibprobe.tmp")
        try:
            if sub and not os.path.isdir(d):
                if not mk:
                    continue
                os.mkdir(d)
            with open(p, "xb") as f:
                f.write(b"MoveEye")
            os.replace(p, q)
            os.remove(q)
        except OSError as e:
            probs.append([(sub or ".") + "/", _er.errorcode.get(e.errno or 0, e.__class__.__name__)])
            _hs_rm(p)
            _hs_rm(q)
    return probs


def _hs_used(root):
    n = 0
    for i, (dp, _dn, fn) in enumerate(os.walk(root)):
        if i > 5000:
            break
        for x in fn:
            try:
                n += os.path.getsize(os.path.join(dp, x))
            except OSError:
                pass
    return n


def _hs_space(root, need, freed=0):
    if shutil.disk_usage(root).free - need < HS_FREE_MIN:
        raise HsErr("not enough free space", "%d MB" % (need // 1048576))
    if _hs_used(root) - freed + need > HS_TOTAL_MAX:
        raise HsErr("the web space is full (500 MB)", "%d MB" % (need // 1048576))


# ---- the list -------------------------------------------------------------------------------------------------------------------------
def hs_list(st, force):
    """versions.json -> (data, raw bytes, fresh). If-None-Match: «304» -> the copy of the last list (checked again like new)"""
    import urllib.error
    url = HS_QUELLE + "versions.json"
    extra = {} if force or not st.get("etag") else {"If-None-Match": str(st["etag"])}
    raw, fresh = b"", True
    try:
        with urllib.request.urlopen(_hs_req(url + ("?t=%d" % int(time.time()) if force else ""), extra), timeout=20) as r:
            raw = r.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                raise HsErr("versions.json not reachable: {d}", "too large")
            st["etag"] = str(r.headers.get("ETag") or "")[:200]
    except urllib.error.HTTPError as e:
        if e.code != 304:
            raise HsErr("versions.json not reachable: {d}", "HTTP %s" % e.code)
        fresh = False
    except HsErr:
        raise
    except Exception as e:
        raise HsErr("versions.json not reachable: {d}", e.__class__.__name__)
    cp = os.path.join(DATA_DIR, "hp_selbst_versions.json")
    if not fresh:
        try:
            with open(cp, "rb") as f:
                raw = f.read(1024 * 1024)
        except OSError:
            st["etag"] = ""
            raise HsErr("versions.json not reachable: {d}", "no copy")
    try:
        data = json.loads(raw.decode("utf-8"))
        assert isinstance(data, dict)
    except Exception:
        st["etag"] = ""
        raise HsErr("versions.json not reachable: {d}", "not valid")
    if fresh:
        try:
            with open(cp + ".part", "wb") as f:
                f.write(raw)
            os.replace(cp + ".part", cp)
        except OSError:
            pass
    return data, raw, fresh


def _hs_mw_entries(data):
    """the correctly signed MoveEye entries (not the bridge) whose address is exactly <source>/<file> -> newest first"""
    out = []
    for e in (data.get("versions") or [])[:300]:
        if not isinstance(e, dict) or e.get("bridge"):
            continue
        v, fn, sha = str(e.get("version") or ""), str(e.get("file") or ""), str(e.get("sha256") or "").lower()
        if not (VER_RE.match(v) and VFILE_RE.match(fn) and fn == "webcam_bewegung_%s.py" % v.replace(".", "_")):
            continue
        if str(e.get("url") or "") not in ("", HS_QUELLE + fn) or not re.fullmatch(r"[0-9a-f]{64}", sha):
            continue
        if sig_ok(v, fn, sha, e.get("sig")):
            out.append(dict(e, version=v, file=fn, sha256=sha))
    return sorted(out, key=lambda x: _vkey(x["version"]), reverse=True)


def hs_candidates(data):
    """slot -> what the signed list offers: {"ver", "url", "size", "sha256", "name", ...}; slots without a valid entry are left out"""
    out = {}
    mw = _hs_mw_entries(data)
    raw = [str(e.get("version") or "") for e in (data.get("versions") or [])[:300] if isinstance(e, dict) and not e.get("bridge")]
    top = max((v for v in raw if VER_RE.match(v)), key=_vkey, default="")
    if top and (not mw or _vkey(top) > _vkey(mw[0]["version"])):
        out["mw"] = {"refused": top}                       # a newer entry whose signature or address is wrong: never used
    if mw and "mw" not in out:
        e = mw[0]
        out["mw"] = {"ver": e["version"], "name": e["file"], "url": HS_QUELLE + e["file"], "sha256": e["sha256"],
                     "size": min(int(e.get("size") or UPD_MAX_BYTES), UPD_MAX_BYTES), "entry": e}
    blk = data.get("sim") if isinstance(data.get("sim"), dict) else {}
    ok = sim_manifest_verify(blk)
    ah = ok.get("anhang") or {}
    for key in ("win", "linux", "pi", "web", "roboter", "grossvater"):
        e = dict(ok[key], url=ok[key].get("url") or HS_QUELLE + ok[key]["file"]) if ok.get(key) else None
        if key == "pi" and e and e["url"] != SIM3D_ANHANG_BASE + "sim-%s/MoveEyeSim3D_Pi.zip" % e["ver"]:
            e = None                                       # the Pi package: only the Release asset of exactly its number
        a = ah.get(key)
        if a and (not e or sim_vkey(a["ver"]) > sim_vkey(e["ver"])):
            e = a                                          # the newer one wins, the repository one at a tie (like 300)
        cand = [x.get("ver") for x in (blk.get(key), (blk.get("anhang") or {}).get(key) if isinstance(blk.get("anhang"), dict) else None)
                if isinstance(x, dict) and sim_vkey(x.get("ver"))]
        top = max(cand, key=sim_vkey, default="")
        if top and (not e or sim_vkey(top) > sim_vkey(e["ver"])):
            out[key] = {"refused": str(top)[:20]}          # a newer entry whose signature or address is wrong: never used
        elif e and sim_vkey(e["ver"]):
            out[key] = {"ver": e["ver"], "url": e["url"], "size": e["size"], "sha256": e["sha256"],
                        "name": HS_SIM_FILE.get(key) or SIM3D_ANHANG[key][1]}
    return out


def _hs_osm_pins(text):
    """OP_TAGS / OP_FILES of a checked MoveEye program file (the pins stay in the signed main file, 639zzzzzwt) or None"""
    import ast
    try:
        mt = re.search(r"^OP_TAGS = (\{[^\n]{0,400}\})$", text, re.M)
        mf = re.search(r"^OP_FILES = (\{\n.{0,4000}?\n\})$", text, re.M | re.S)
        if not (mt and mf):
            return None
        return ast.literal_eval(mt.group(1)), ast.literal_eval(mf.group(1))
    except (ValueError, SyntaxError, MemoryError):
        return None


def hs_osm_candidates(root, st):
    """the map packages: pins of the newest MoveEye written here (checked again), else the pins of this program"""
    tags, files = dict(globals().get("OP_TAGS") or {}), dict(globals().get("OP_FILES") or {})
    rec = (st.get("slots") or {}).get("mw") or {}
    for rel, v in (rec.get("files") or {}).items():
        if rel.endswith(".py"):
            try:
                p = os.path.join(root, rel)
                if os.path.getsize(p) == v[0] and _hs_sha_file(p) == v[1]:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        pins = _hs_osm_pins(f.read(UPD_MAX_BYTES))
                    if pins and _vkey(rec.get("ver")) >= _vkey(APP_VERSION):
                        tags, files = pins
            except (OSError, IndexError, TypeError):
                pass
    out = {}
    base = str((globals().get("OP_BASE") or {}).get("url") or "")
    for pk in ("trinkwasser", "draussen"):
        f, tag = files.get(pk) if isinstance(files.get(pk), dict) else {}, str(tags.get(pk) or "")
        name, sha = str(f.get("name") or ""), str(f.get("sha256") or "").lower()
        try:
            size = int(f.get("size") or 0)
        except (TypeError, ValueError):
            size = 0
        m = _HS_OSM_RE.match(name)
        if not (m and m.group(1) == pk and re.fullmatch(r"[a-z]{1,20}-\d{1,3}", tag) and 0 < size <= 40 * 1000 * 1000
                and re.fullmatch(r"[0-9a-f]{64}", sha) and base):
            continue
        out[pk] = {"ver": m.group(2), "name": name, "url": base + tag + "/" + name, "size": size, "sha256": sha}
    return out


def _hs_vk(slot, v):
    return (int(v),) if slot in ("trinkwasser", "draussen") and str(v).isdigit() else sim_vkey(v) if slot not in ("mw",) else _vkey(v)


# ---- writing a package ---------------------------------------------------------------------------------------------------------------
def _hs_drift(root, rec):
    """True when a file written here is gone or has other bytes now (the Pi or someone else wrote it); same bytes = no drift"""
    ch = False
    for rel, v in list((rec.get("files") or {}).items()):
        p = os.path.join(root, rel)
        try:
            s = os.stat(p)
        except OSError:
            return True
        if s.st_size != v[0]:
            return True
        if len(v) > 2 and v[2] == s.st_mtime_ns:
            continue
        if _hs_sha_file(p) != v[1]:
            return True
        rec["files"][rel] = [v[0], v[1], s.st_mtime_ns]; ch = True
    return False


def _hs_put_file(root, sub, c):
    """one package file into <root>/<sub>/ -> {rel: [size, sha, mtime]}"""
    d = os.path.join(root, sub)
    final = os.path.join(d, c["name"])
    old = os.path.getsize(final) if os.path.isfile(final) else 0
    _hs_space(root, c["size"], old)
    tmp = os.path.join(d, "." + c["name"] + ".hs-part")
    _hs_rm(tmp)
    n = _hs_get(c["url"], tmp, c["size"], c["sha256"])
    if c.get("exact", True) and n != c["size"]:
        _hs_rm(tmp)
        raise HsErr("checksum wrong", "size")
    os.replace(tmp, final)
    return {sub + "/" + c["name"]: [n, c["sha256"], os.stat(final).st_mtime_ns]}


def _hs_put_mw(root, c, rec):
    """MoveEye: the program file (signed sha256) and its data zip (ZD_SHA256 in that file + the own signature of «data»)"""
    d = os.path.join(root, "Pakete")
    e = c["entry"]
    tmp = os.path.join(d, "." + c["name"] + ".hs-part")
    _hs_rm(tmp)
    _hs_space(root, c["size"])
    n = _hs_get(c["url"], tmp, c["size"], c["sha256"])
    tmpz = ""
    try:
        with open(tmp, encoding="utf-8", errors="replace") as f:
            text = f.read(UPD_MAX_BYTES + 1)
        if file_version(text) != c["ver"]:
            raise HsErr("not a valid package", "version in the file")
        zf = re.search(r'^ZD_FILE = "([^"]*)"', text, re.M)
        zs = re.search(r'^ZD_SHA256 = "([0-9a-f]{64}|)"', text, re.M)
        zf, zs = (zf.group(1) if zf else ""), (zs.group(1) if zs else "")
        files = {}
        if zf:
            dz = e.get("data") if isinstance(e.get("data"), dict) else {}
            want = "moveeye_daten_" + c["name"][len("webcam_bewegung_"):-3] + ".zip"
            dsha = str(dz.get("sha256") or "").lower()
            if zf != want or dz.get("file") != zf or (zs and dsha != zs) or not sig_ok(c["ver"], zf, dsha, dz.get("sig")):
                raise HsErr("signature wrong", zf[:40])
            if str(dz.get("url") or "") not in ("", HS_QUELLE + zf):
                raise HsErr("address wrong", zf[:40])
            zsize = min(int(dz.get("size") or ZD_MAX_BYTES), ZD_MAX_BYTES)
            _hs_space(root, n + zsize)
            tmpz = os.path.join(d, "." + zf + ".hs-part")
            _hs_rm(tmpz)
            zn = _hs_get(HS_QUELLE + zf, tmpz, zsize, dsha)
            os.replace(tmpz, os.path.join(d, zf))
            files["Pakete/" + zf] = [zn, dsha, os.stat(os.path.join(d, zf)).st_mtime_ns]
        os.replace(tmp, os.path.join(d, c["name"]))         # the program last: it names the zip next to it
        files["Pakete/" + c["name"]] = [n, c["sha256"], os.stat(os.path.join(d, c["name"])).st_mtime_ns]
    finally:
        _hs_rm(tmp)
        if tmpz:
            _hs_rm(tmpz)
    own = [r for r in list(rec.get("own") or []) + list(rec.get("files") or {}) if r not in files
           and re.match(r"^Pakete/(webcam_bewegung|moveeye_daten)_\d{1,3}_\d{1,3}_\d{1,3}\.(py|zip)$", r)]
    rec["own_next"] = sorted(set(own))
    if CFG.get("hs_old_del"):                                # switch (off by default): only own older MoveEye files written here
        for rel in rec["own_next"]:
            _hs_rm(os.path.join(root, rel))
        rec["own_next"] = []
    return files


def _hs_put_web(root, slot, c):
    """a browser package (sim-web.zip / roboter-web.zip / grossvater-web.zip) unpacked into Sim/ / Roboter/ / Grossvater/"""
    import hashlib
    import zipfile
    sub = HS_SIM_DIR[slot]
    d = os.path.join(root, sub)
    _hs_space(root, c["size"] * 2)
    tmpz = os.path.join(d, ".%s.hs-part" % c["name"])
    _hs_rm(tmpz)
    _hs_get(c["url"], tmpz, c["size"], c["sha256"])
    parts, files = [], {}
    try:
        names, why = hp_sim_check(tmpz) if "hp_sim_check" in globals() else ([], "hp_sim_check missing")
        if why or not names:
            raise HsErr("not a valid package", why)
        with zipfile.ZipFile(tmpz) as z:
            for nm in names:
                if not _HS_NAME_RE.match(nm):
                    raise HsErr("not a valid package", nm[:40])
                part = os.path.join(d, "." + nm + ".hs-part")
                _hs_rm(part)
                parts.append((part, os.path.join(d, nm), nm))
                h = hashlib.sha256()
                with z.open(nm) as src, open(part, "xb") as f:
                    for b in iter(lambda: src.read(1 << 20), b""):
                        f.write(b)
                        h.update(b)
                files[nm] = [z.getinfo(nm).file_size, h.hexdigest()]
        for part, final, nm in parts:                        # all files are complete and checked: now one rename each
            os.replace(part, final)
            files[nm].append(os.stat(final).st_mtime_ns)
    except zipfile.BadZipFile:
        raise HsErr("not a valid package", "zip")
    finally:
        _hs_rm(tmpz)
        for part, _f, _n in parts:
            _hs_rm(part)
    return {sub + "/" + nm: v for nm, v in files.items()}


def _hs_slot(root, slot, c, st, now):
    """one package: up to date, written, or refused -> note (english key, detail); never an older number"""
    slots = st.setdefault("slots", {})
    rec = slots.get(slot) if isinstance(slots.get(slot), dict) else {}
    if not c:
        return None if rec.get("ver") else ["not in the list yet", ""]
    if c.get("refused"):
        return ["a newer entry has a wrong signature or address – not used", c["refused"]]
    if rec.get("ver") and _hs_vk(slot, c["ver"]) < _hs_vk(slot, rec["ver"]):
        return ["older than the version on the homepage – not used", c["ver"]]
    same = rec.get("ver") == c["ver"] and rec.get("sha256") == c["sha256"]
    if same:
        if not _hs_drift(root, rec):
            slots[slot] = rec
            return ["up to date", ""]
        if now - float(rec.get("repair_t") or 0) < HS_REPAIR:
            return ["changed by another way – restored again at the earliest in 24 hours", ""]
    HS["prog"] = {"slot": slot, "got": 0, "total": c["size"], "base": 0}
    if slot == "mw":
        files = _hs_put_mw(root, c, rec)
    elif slot in HS_SIM_DIR:
        files = _hs_put_web(root, slot, c)
    else:
        files = _hs_put_file(root, "Pakete", c)
    new = {"ver": c["ver"], "sha256": c["sha256"], "files": files, "t": int(now)}
    if slot == "mw":
        new["own"] = rec.pop("own_next", [])                 # own older MoveEye files still in Pakete/ (kept unless the switch)
    if same:
        new["repair_t"] = int(now)
    slots[slot] = new
    st["t_update"] = int(now)
    log_event("sys", "Homepage (host): %s %s written%s" % (slot, c["ver"], " (restored)" if same else ""))
    return ["restored – it had been changed by another way", c["ver"]] if same else ["updated", c["ver"]]


HS_PUSH_GAP = 24 * 3600                                    # s: at most one push «web space full» per day
HS_FULL = ("the web space is full (500 MB)", "not enough free space")


def hs_push_full(st, notes, now):
    """the web space is full: one message to the owner over the existing way of the host MoveEye (feedback_send, 370) - at most
    one in 24 h; never a path, a key or a password in it. -> True when sent"""
    full = [k for k, n in notes.items() if n and n[0] in HS_FULL]
    if not full or now - float(st.get("push_t") or 0) < HS_PUSH_GAP or "feedback_send" not in globals():
        return False
    text = ("Homepage (Host): der Webspace ist voll - nichts geschrieben. Betroffen: " + ", ".join(full) +
            ". Bitte Platz schaffen (alte Dateien auf dem Webspace löschen); MoveEye versucht es stündlich wieder.")
    try:
        ok_, _err = feedback_send("other", text, "", False, 0, "Homepage-Host")
    except Exception:
        ok_ = False
    if ok_:
        st["push_t"] = int(now)
        log_event("sys", "Homepage (host): web space full - message sent to the owner")
    return bool(ok_)


def _hs_stand(root, st, raw):
    """Pakete/stand.json (what is here: number, size, SHA-256 - nothing else) and Pakete/versions.json (the signed list)"""
    items = []
    for slot in HS_SLOTS:
        rec = (st.get("slots") or {}).get(slot) or {}
        if rec.get("ver"):
            items.append({"slot": slot, "ver": rec["ver"], "files": {k: {"size": v[0], "sha256": v[1]} for k, v in sorted(rec["files"].items())}})
    body = json.dumps({"app": "MoveEye", "written_by": "MoveEye " + APP_VERSION + " (host)", "items": items}, indent=1).encode()
    for name, data in (("stand.json", body), ("versions.json", raw)):
        if not data:
            continue
        p = os.path.join(root, "Pakete", name)
        try:
            with open(p, "rb") as f:
                if f.read(len(data) + 1) == data:
                    continue
        except OSError:
            pass
        tmp = os.path.join(root, "Pakete", "." + name + ".hs-part")
        _hs_rm(tmp)
        with open(tmp, "xb") as f:
            f.write(data)
        os.replace(tmp, p)


def hs_run(force=False, now=None):
    """one check: folder, write rights, list, every package. Never raises; the result stays in hp_selbst.json"""
    now = now or time.time()
    st = hs_state()
    st["t_check"] = int(now)
    st["err"] = None
    st["probs"] = []
    try:
        raw_dir = hs_dir_raw()
        root, src = hs_resolve(st, scan=True)              # 02.12.2026: without the variable MoveEye looks for the folder itself
        if src == "env" and not root:
            raise HsErr("Homepage folder not found: {d}", os.path.basename(raw_dir.rstrip("/")) or raw_dir[:40])
        if not root:
            raise HsErr("no_dir", HS_ENV)
        HS["busy"] = "checking"
        probs = hs_write_check(root)
        if probs:
            st["probs"] = probs
            raise HsErr("No write permission in the homepage folder – nothing was changed: {d}",
                        ", ".join("%s %s" % (a, b) for a, b in probs)[:160])
        data, raw, fresh = hs_list(st, force)
        cands = hs_candidates(data)
        if not cands:
            raise HsErr("versions.json has no valid signed entry.", "")
        notes, bad = {}, 0
        order = [x for x in HS_SLOTS if x not in ("trinkwasser", "draussen")]
        for slot in order + ["trinkwasser", "draussen"]:
            if slot == "trinkwasser":                         # the map packages after MoveEye: the pins of its newest file
                cands.update(hs_osm_candidates(root, st))
            c = cands.get(slot)
            HS["busy"] = "fetching" if c else "checking"
            try:
                notes[slot] = _hs_slot(root, slot, c, st, now)
            except HsErr as e:
                notes[slot] = [e.kind, e.detail]
            except OSError as e:
                notes[slot] = ["could not write", e.__class__.__name__]
            hs_save(dict(st, notes=notes))
        for slot, n in notes.items():
            if n and n[0] not in ("up to date", "updated", "restored – it had been changed by another way", "not in the list yet"):
                bad += 1
        st["notes"] = notes
        try:
            _hs_stand(root, st, raw if fresh else b"")
        except OSError as e:
            notes["mw"] = notes.get("mw") or ["could not write", e.__class__.__name__]
        if bad:
            st["err"] = ["{n} packages with problems – see below.", str(bad)]
        hs_push_full(st, notes, now)
    except HsErr as e:
        st["err"] = [e.kind, e.detail]
        if st.get("err_last") != st["err"]:
            log_event("sys", ("Homepage (host): " + e.kind.replace("{d}", e.detail).replace("{e}", HS_ENV))[:200])
    except Exception as e:
        st["err"] = ["Error: {d}", e.__class__.__name__]
        log_event("sys", "Homepage (host): error " + e.__class__.__name__)
    finally:
        HS.update(busy="", prog={})
        st["err_last"] = st.get("err")
        hs_save(st)
    return st


def _hs_worker():
    try:
        os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), 19)     # this thread only (Linux)
    except (AttributeError, OSError):
        pass
    try:                                                    # 02.12.2026: look for the folder right at the start (cheap, no writing)
        with HS["lock"]:
            st = hs_state()
            hs_resolve(st, scan=True)
            hs_save(st)
    except Exception as e:
        log_event("sys", "Homepage (host): search " + e.__class__.__name__)
    wait = HS_FIRST
    while True:
        HS["next"] = time.time() + wait
        HS["wake"].wait(wait)
        HS["wake"].clear()
        force, HS["force"] = HS["force"], False
        try:
            with HS["lock"]:
                hs_run(force)
        except Exception as e:
            HS["busy"] = ""
            try:
                log_event("sys", "Homepage (host): " + e.__class__.__name__)
            except Exception:
                pass
        wait = HS_TICK


def hs_start_worker():
    if HS["run"] or not hs_on():
        return False
    HS["run"] = True
    threading.Thread(target=_hs_worker, daemon=True, name=HS_THREAD).start()
    return True


def hs_status():
    """for the page: raw english keys, the page translates them; only the name of the folder, never its whole path"""
    st = hs_state()
    raw = hs_dir_raw()
    if not raw and not HS.get("src"):
        try:
            hs_resolve(st, scan=False)                     # a choice / the automatic folder (no search here)
        except Exception:
            pass
    src = "env" if raw else (HS.get("src") or "")
    root = hs_dir()
    sc = st.get("scan") if isinstance(st.get("scan"), dict) and not src else {}
    cands = [{k: c.get(k) for k in ("id", "show", "hit", "why", "subs")} for c in (sc.get("cands") or []) if isinstance(c, dict)][:12]
    rows = []
    notes = st.get("notes") or {}
    for slot in HS_SLOTS:
        rec = (st.get("slots") or {}).get(slot) or {}
        rows.append({"k": slot, "label": HS_LABEL[slot], "ver": rec.get("ver") or "", "t": rec.get("t") or 0, "note": notes.get(slot)})
    return {"ok": True, "host": hs_on(), "env": HS_ENV, "dir_set": bool(raw or root), "dir_ok": bool(root),
            "dir_name": os.path.basename(raw.rstrip("/")) if raw else os.path.basename(root), "busy": HS["busy"],
            "src": src, "dir_show": _hs_short(root) if src in ("pick", "auto") else "", "cands": cands,
            "scan_t": int(sc.get("t") or 0), "scan_full": bool(sc.get("full")), "pick_bad": bool(st.get("pick_bad")) and not raw,
            "auto_bad": st.get("auto_bad") if not src else None,
            "prog": {k: HS["prog"].get(k) for k in ("slot", "got", "total")} if HS["prog"] else None,
            "t_check": st.get("t_check") or 0, "t_update": st.get("t_update") or 0, "err": st.get("err"),
            "probs": st.get("probs") or [], "rows": rows, "next": int(HS["next"]) if HS["run"] else 0,
            "old_del": bool(CFG.get("hs_old_del")), "old_n": len(((st.get("slots") or {}).get("mw") or {}).get("own") or [])}


def hs_action(d, now=None):
    """POST /api/hp_selbst -> (ok, english error)"""
    now = now or time.time()
    if str(d.get("action") or "") == "old_del":
        CFG["hs_old_del"] = bool(d.get("on"))
        save_settings()
        log_event("sys", "Homepage (host): delete own older MoveEye files " + ("on" if CFG["hs_old_del"] else "off"))
        return True, ""
    if str(d.get("action") or "") in ("pick", "unpick"):
        return hs_pick(d)
    if str(d.get("action") or "") != "check":
        return False, "unknown action"
    if not hs_on():
        return False, "Only on the web host (host mode)."
    if HS["busy"]:
        return False, "Busy – try again shortly."
    if now - HS["t_manual"] < HS_GAP:
        return False, "Please wait a minute."
    HS["t_manual"] = now
    HS["force"] = True
    HS["wake"].set()
    return True, ""


def hs_pick(d):
    """the administrator takes one of the folders the search found (only by its id, never a path from the web) or undoes it"""
    if str(d.get("action")) == "unpick":
        CFG["hs_dir_pick"] = ""
        save_settings()
        HS.update(root="", src="")
        log_event("sys", "Homepage (host): choice of the folder undone - searching again")
    else:
        if hs_dir_raw():
            return False, "The environment variable MW_HP_ORDNER decides – no choice here."
        st = hs_state()
        sc = st.get("scan") if isinstance(st.get("scan"), dict) else {}
        p = next((str(c.get("p") or "") for c in sc.get("cands") or [] if isinstance(c, dict) and c.get("id") == str(d.get("id") or "")), "")
        if not p or not _hs_pick_ok(p):
            return False, "This folder is not in the list (any more) – check again."
        CFG["hs_dir_pick"] = p
        save_settings()
        HS.update(root=p, src="pick")
        log_event("sys", "Homepage (host): folder chosen by the administrator: " + _hs_short(p))
    if hs_on() and not HS["busy"]:
        HS["force"] = True
        HS["wake"].set()
    return True, ""


def _639zzzzw_hp_selbst_routes(app, reply, body):          # + 639zzzzw_hp_selbst: /hp-selbst and /api/hp_selbst (administrator)
    from flask import Response, request, g

    @app.route("/api/hp_selbst", methods=["GET", "POST"])
    def api_hp_selbst():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if not qrk_admin_ok(g):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            ok, err = hs_action(d)
            if not ok:
                return reply(dict(hs_status(), ok=False, error=tr(err, L)), 400)
        return reply(hs_status())

    @app.route("/hp-selbst")
    def hp_selbst_page():
        if not qrk_admin_ok(g):
            return reply({"ok": False, "error": tr("Only for the administrator", norm_lang(request.args.get("lang")))}, 403)
        return Response(render_page(HS_PAGE, "more").replace("/*HSDE*/", "Object.assign(I18N.de, " + json.dumps(
            _HS_DE, ensure_ascii=False).replace("</", "<\\/") + ");", 1), mimetype="text/html", headers={"Cache-Control": "no-store"})

    hs_start_worker()


ROUTE_HOOKS.append(_639zzzzw_hp_selbst_routes)            # Phase 2 (P8a): the web routes of this part, in part order (550)


HS_MORE_ITEM = ('<a class="mi" href="/hp-selbst" id="m-hp-selbst"><i>🔄</i><span><b data-i18n="Homepage (host)">Homepage (host)</b>'
                '<small data-i18n="Keeps the homepage up to date by itself">Keeps the homepage up to date by itself</small></span>'
                '<span class="ar">›</span></a>\n  ')


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_hs(out, active, page):                              # + 639zzzzw_hp_selbst: the item under «Mehr» (administrator, host mode)
    if active == "more" and hs_on() and 'href="/hp-selbst"' not in out and '<a class="mi" href="/tools">' in out:
        try:
            from flask import g as _g
            admin = qrk_admin_ok(_g)
        except Exception:
            admin = False
        if admin:
            i = out.find('<a class="mi" href="/tools">')
            de_ = "Object.assign(I18N.de, " + json.dumps({k: _HS_DE[k] for k in ("Homepage (host)", "Keeps the homepage up to date by itself")},
                                                         ensure_ascii=False) + ");"
            out = out[:i] + HS_MORE_ITEM + out[i:]
            out = out.replace("/*MOREDE*/", de_ + "/*MOREDE*/", 1) if "/*MOREDE*/" in out else out.replace("</body>", "<script>" + de_ + "</script></body>", 1)
    return out


PAGE_FILTERS.append(_pf_hs)


# ---- texts (English key: Deutsch, français, italiano, rumantsch) -------------------------------------------------------------------
HS_TEXTS = {
    "Homepage (host)": ("Homepage (Host)", "Page d’accueil (hébergeur)", "Homepage (host)", "Pagina d’entrada (host)"),
    "Keeps the homepage up to date by itself": ("Hält die Homepage selbst aktuell", "Tient la page d’accueil à jour toute seule",
                                                "Mantiene aggiornata la homepage da sola", "Tegna la pagina d’entrada actuala sezza"),
    "Packages": ("Pakete", "Paquets", "Pacchetti", "Pachets"),
    "Every hour MoveEye on the host looks at the signed list versions.json and writes new packages straight into the homepage folder – only with the right signature and checksum. The way over the Pi stays: the newer valid version wins.": (
        "Jede Stunde schaut MoveEye beim Host in die signierte Liste versions.json und schreibt neue Pakete direkt in den Homepage-Ordner – nur mit richtiger Signatur und Prüfsumme. Der Weg über den Pi bleibt: die neuere gültige Version gewinnt.",
        "Chaque heure, MoveEye sur l’hébergeur consulte la liste signée versions.json et écrit les nouveaux paquets directement dans le dossier de la page d’accueil – seulement avec la bonne signature et la bonne somme de contrôle. Le chemin par le Pi reste : la version valide la plus récente gagne.",
        "Ogni ora MoveEye sull’host guarda la lista firmata versions.json e scrive i nuovi pacchetti direttamente nella cartella della homepage – solo con la firma e la somma di controllo giuste. La via tramite il Pi resta: vince la versione valida più recente.",
        "Mintga ura guarda MoveEye sin il host en la glista signada versions.json e scriva novs pachets directamain en l’ordinatur da la pagina d’entrada – mo cun la dretga signatura e la dretga summa da controlla. La via sur il Pi resta: la versiun valida pli nova gudogna."),
    "Check now": ("Jetzt prüfen", "Vérifier maintenant", "Controlla ora", "Controllar ussa"),
    "Last checked": ("Zuletzt geprüft", "Dernière vérification", "Ultimo controllo", "L’ultima controlla"),
    "Last updated": ("Zuletzt aktualisiert", "Dernière mise à jour", "Ultimo aggiornamento", "L’ultima actualisaziun"),
    "Next check": ("Nächste Prüfung", "Prochaine vérification", "Prossimo controllo", "Proxima controlla"),
    "Error": ("Fehler", "Erreur", "Errore", "Errur"),
    "none": ("keiner", "aucune", "nessuno", "nagin"),
    "never": ("nie", "jamais", "mai", "mai"),
    "Homepage folder": ("Homepage-Ordner", "Dossier de la page d’accueil", "Cartella della homepage", "Ordinatur da la pagina d’entrada"),
    "writable": ("beschreibbar", "accessible en écriture", "scrivibile", "scrivibel"),
    "Only on the web host (host mode).": ("Nur beim Webhost (Host-Modus).", "Seulement sur l’hébergeur web (mode hébergeur).",
                                          "Solo sull’host web (modalità host).", "Mo sin il host web (modus host)."),
    "The homepage folder is not set – on the host: environment variable {e} = the folder of the homepage.": (
        "Der Homepage-Ordner ist nicht eingestellt – beim Host: Umgebungsvariable {e} = der Ordner der Homepage.",
        "Le dossier de la page d’accueil n’est pas défini – sur l’hébergeur : variable d’environnement {e} = le dossier de la page d’accueil.",
        "La cartella della homepage non è impostata – sull’host: variabile d’ambiente {e} = la cartella della homepage.",
        "L’ordinatur da la pagina d’entrada n’è betg definì – sin il host: variabla d’ambient {e} = l’ordinatur da la pagina d’entrada."),
    "Homepage folder not found: {d}": ("Homepage-Ordner nicht gefunden: {d}", "Dossier de la page d’accueil introuvable : {d}",
                                       "Cartella della homepage non trovata: {d}", "Ordinatur da la pagina d’entrada betg chattà: {d}"),
    "No write permission in the homepage folder – nothing was changed: {d}": (
        "Keine Schreibrechte im Homepage-Ordner – nichts wurde geändert: {d}",
        "Pas de droit d’écriture dans le dossier de la page d’accueil – rien n’a été modifié : {d}",
        "Nessun diritto di scrittura nella cartella della homepage – non è stato cambiato nulla: {d}",
        "Nagins dretgs da scriver en l’ordinatur da la pagina d’entrada – nagut n’è vegnì midà: {d}"),
    "versions.json not reachable: {d}": ("versions.json nicht erreichbar: {d}", "versions.json injoignable : {d}",
                                         "versions.json non raggiungibile: {d}", "versions.json betg cuntanschibel: {d}"),
    "versions.json has no valid signed entry.": ("versions.json hat keinen gültig signierten Eintrag.", "versions.json n’a aucune entrée signée valide.",
                                                 "versions.json non ha nessuna voce firmata valida.", "versions.json n’ha nagina endataziun signada valida."),
    "{n} packages with problems – see below.": ("{n} Pakete mit Problemen – siehe unten.", "{n} paquets avec des problèmes – voir ci-dessous.",
                                                "{n} pacchetti con problemi – vedi sotto.", "{n} pachets cun problems – guarda sutvart."),
    "Error: {d}": ("Fehler: {d}", "Erreur : {d}", "Errore: {d}", "Errur: {d}"),
    "Please wait a minute.": ("Bitte eine Minute warten.", "Merci d’attendre une minute.", "Attendi un minuto, per favore.", "Spetga per plaschair ina minuta."),
    "Busy – try again shortly.": ("Beschäftigt – gleich nochmals versuchen.", "Occupé – réessaie dans un instant.",
                                  "Occupato – riprova tra poco.", "Occupà – emprova puspè en curt."),
    "The check starts now.": ("Die Prüfung beginnt jetzt.", "La vérification commence maintenant.", "Il controllo inizia ora.", "La controlla cumenza ussa."),
    "checking": ("prüft", "vérifie", "controlla", "controllescha"),
    "fetching": ("lädt", "télécharge", "scarica", "chargia"),
    "up to date": ("aktuell", "à jour", "aggiornato", "actual"),
    "updated": ("aktualisiert", "mis à jour", "appena aggiornato", "actualisà"),
    "restored – it had been changed by another way": ("wiederhergestellt – war auf anderem Weg geändert", "restauré – il avait été modifié par un autre chemin",
                                                      "ripristinato – era stato cambiato per un’altra via", "restaurà – era vegnì midà sin in’autra via"),
    "changed by another way – restored again at the earliest in 24 hours": (
        "auf anderem Weg geändert – frühestens in 24 Stunden wiederhergestellt", "modifié par un autre chemin – restauré au plus tôt dans 24 heures",
        "cambiato per un’altra via – ripristinato al più presto fra 24 ore", "midà sin in’autra via – restaurà il pli baud en 24 uras"),
    "older than the version on the homepage – not used": ("älter als die Version auf der Homepage – nicht benutzt",
                                                          "plus ancien que la version sur la page d’accueil – pas utilisé",
                                                          "più vecchio della versione sulla homepage – non usato",
                                                          "pli vegl che la versiun sin la pagina d’entrada – betg duvrà"),
    "a newer entry has a wrong signature or address – not used": (
        "ein neuerer Eintrag hat eine falsche Signatur oder Adresse – nicht benutzt",
        "une entrée plus récente a une signature ou une adresse fausse – pas utilisée",
        "una voce più recente ha una firma o un indirizzo errati – non usata",
        "ina endataziun pli nova ha ina signatura u ina adressa fallida – betg duvrada"),
    "Delete my own older MoveEye files in Pakete/": ("Eigene ältere MoveEye-Dateien in Pakete/ löschen",
                                                     "Supprimer mes propres anciens fichiers MoveEye dans Pakete/",
                                                     "Cancellare i miei vecchi file MoveEye in Pakete/",
                                                     "Stizzar mias atgnas datotecas MoveEye pli veglias en Pakete/"),
    "On (default): only older MoveEye files that MoveEye wrote there itself, after the new one is written – the newest always stays. Off: nothing is deleted in Pakete/.": (
        "An (ab Werk): nur ältere MoveEye-Dateien, die MoveEye dort selbst geschrieben hat, nachdem die neue geschrieben ist – die neuste bleibt immer. Aus: In Pakete/ wird nichts gelöscht.",
        "Activé (par défaut) : seulement les anciens fichiers MoveEye que MoveEye y a écrits lui-même, après l’écriture du nouveau – le plus récent reste toujours. Désactivé : rien n’est supprimé dans Pakete/.",
        "Acceso (di fabbrica): solo i vecchi file MoveEye che MoveEye vi ha scritto da sé, dopo aver scritto il nuovo – il più recente resta sempre. Spento: in Pakete/ non si cancella nulla.",
        "Activà (da fabrica): mo datotecas MoveEye pli veglias che MoveEye ha scrit sez là, suenter che la nova è scritta – la pli nova resta adina. Deactivà: en Pakete/ na vegn nagut stizzà."),
    "Several homepage folders found – nothing was written. Please choose one below.": (
        "Mehrere Homepage-Ordner gefunden – nichts geschrieben. Bitte unten einen wählen.",
        "Plusieurs dossiers de page d’accueil trouvés – rien n’a été écrit. Choisis-en un ci-dessous.",
        "Trovate più cartelle della homepage – non è stato scritto nulla. Scegline una qui sotto.",
        "Chattà plirs ordinaturs da la pagina d’entrada – nagut n’è vegnì scrit. Tscherna per plaschair in qua sutvart."),
    "No folder clearly recognised as the homepage – nothing was written. If one below is right: choose it.": (
        "Kein Ordner eindeutig als Homepage erkannt – nichts geschrieben. Ist einer unten der richtige: wählen.",
        "Aucun dossier clairement reconnu comme page d’accueil – rien n’a été écrit. Si l’un ci-dessous est le bon : choisis-le.",
        "Nessuna cartella riconosciuta con certezza come homepage – non è stato scritto nulla. Se una qui sotto è giusta: sceglila.",
        "Nagin ordinatur n’è vegnì renconuschì cleramain sco pagina d’entrada – nagut n’è vegnì scrit. Sch’in qua sutvart è il dretg: tscherna el."),
    "No homepage folder found – nothing was written. On the host: environment variable {e} = the folder of the homepage.": (
        "Kein Homepage-Ordner gefunden – nichts geschrieben. Beim Host: Umgebungsvariable {e} = der Ordner der Homepage.",
        "Aucun dossier de page d’accueil trouvé – rien n’a été écrit. Sur l’hébergeur : variable d’environnement {e} = le dossier de la page d’accueil.",
        "Nessuna cartella della homepage trovata – non è stato scritto nulla. Sull’host: variabile d’ambiente {e} = la cartella della homepage.",
        "Nagin ordinatur da la pagina d’entrada chattà – nagut n’è vegnì scrit. Sin il host: variabla d’ambient {e} = l’ordinatur da la pagina d’entrada."),
    "Folder found automatically: {d}": ("Ordner automatisch gefunden: {d}", "Dossier trouvé automatiquement : {d}",
                                        "Cartella trovata automaticamente: {d}", "Ordinatur chattà automaticamain: {d}"),
    "Folder chosen by the administrator: {d}": ("Ordner vom Administrator gewählt: {d}", "Dossier choisi par l’administrateur : {d}",
                                                "Cartella scelta dall’amministratore: {d}", "Ordinatur tschernì da l’administratur: {d}"),
    "Folder from the environment variable {e}: {d}": ("Ordner aus der Umgebungsvariable {e}: {d}", "Dossier de la variable d’environnement {e} : {d}",
                                                      "Cartella dalla variabile d’ambiente {e}: {d}", "Ordinatur da la variabla d’ambient {e}: {d}"),
    "with the MoveEye start page": ("mit MoveEye-Startseite", "avec la page d’accueil MoveEye", "con la pagina iniziale MoveEye",
                                    "cun la pagina d’entrada MoveEye"),
    "with the browser simulator (Sim/)": ("mit Simulator im Browser (Sim/)", "avec le simulateur dans le navigateur (Sim/)",
                                          "con il simulatore nel browser (Sim/)", "cun il simulatur en il browser (Sim/)"),
    "without the MoveEye start page or simulator": ("ohne MoveEye-Startseite und ohne Simulator", "sans page d’accueil MoveEye ni simulateur",
                                                    "senza pagina iniziale MoveEye né simulatore", "senza pagina d’entrada MoveEye e senza simulatur"),
    "The chosen folder is no longer valid – searching again.": ("Der gewählte Ordner gilt nicht mehr – es wird wieder gesucht.",
                                                                "Le dossier choisi n’est plus valable – nouvelle recherche.",
                                                                "La cartella scelta non è più valida – si cerca di nuovo.",
                                                                "L’ordinatur tschernì na vala betg pli – i vegn tschertgà danovamain."),
    "Found, but not writable – not used: {d}": ("Gefunden, aber nicht beschreibbar – nicht benutzt: {d}",
                                                "Trouvé, mais pas accessible en écriture – pas utilisé : {d}",
                                                "Trovata, ma non scrivibile – non usata: {d}", "Chattà, ma betg scrivibel – betg duvrà: {d}"),
    "Use this folder": ("Diesen Ordner nehmen", "Prendre ce dossier", "Usa questa cartella", "Prender quest ordinatur"),
    "Possible homepage folders": ("Mögliche Homepage-Ordner", "Dossiers possibles de la page d’accueil", "Possibili cartelle della homepage",
                                  "Ordinaturs pussaivels da la pagina d’entrada"),
    "MoveEye looks near its program folder for a folder with the MoveEye start page (index.html) or the browser simulator (Sim/index.html) and at least two of Pakete/, Sim/, Roboter/, Grossvater/. Exactly one = taken by itself; otherwise choose here. The choice stays in the settings.": (
        "MoveEye sucht nahe beim Programmordner einen Ordner mit der MoveEye-Startseite (index.html) oder dem Simulator im Browser (Sim/index.html) und mindestens zwei von Pakete/, Sim/, Roboter/, Grossvater/. Genau einer = von selbst genommen; sonst hier wählen. Die Wahl bleibt in den Einstellungen.",
        "MoveEye cherche près de son dossier de programme un dossier avec la page d’accueil MoveEye (index.html) ou le simulateur dans le navigateur (Sim/index.html) et au moins deux de Pakete/, Sim/, Roboter/, Grossvater/. Exactement un = pris tout seul ; sinon choisis ici. Le choix reste dans les réglages.",
        "MoveEye cerca vicino alla cartella del programma una cartella con la pagina iniziale MoveEye (index.html) o il simulatore nel browser (Sim/index.html) e almeno due tra Pakete/, Sim/, Roboter/, Grossvater/. Esattamente una = presa da sé; altrimenti scegli qui. La scelta resta nelle impostazioni.",
        "MoveEye tschertga datiers da l’ordinatur dal program in ordinatur cun la pagina d’entrada MoveEye (index.html) u il simulatur en il browser (Sim/index.html) ed almain dus da Pakete/, Sim/, Roboter/, Grossvater/. Exactamain in = prendì sez; uschiglio tscherna qua. La tscherna resta en las configuraziuns."),
    "Undo the choice – search again": ("Wahl aufheben – wieder suchen", "Annuler le choix – chercher à nouveau", "Annulla la scelta – cerca di nuovo",
                                       "Annullar la tscherna – tschertgar danovamain"),
    "The environment variable MW_HP_ORDNER decides – no choice here.": (
        "Die Umgebungsvariable MW_HP_ORDNER entscheidet – hier keine Wahl.", "La variable d’environnement MW_HP_ORDNER décide – pas de choix ici.",
        "Decide la variabile d’ambiente MW_HP_ORDNER – qui nessuna scelta.", "La variabla d’ambient MW_HP_ORDNER decida – qua nagina tscherna."),
    "This folder is not in the list (any more) – check again.": ("Dieser Ordner ist nicht (mehr) in der Liste – nochmals prüfen.",
                                                                 "Ce dossier n’est pas (plus) dans la liste – vérifie à nouveau.",
                                                                 "Questa cartella non è (più) nella lista – controlla di nuovo.",
                                                                 "Quest ordinatur n’è betg (pli) en la glista – controllar anc ina giada."),
    "not in the list yet": ("noch nicht in der Liste", "pas encore dans la liste", "non ancora nella lista", "anc betg en la glista"),
    "not enough free space": ("zu wenig freier Platz – nicht benutzt", "pas assez d’espace libre – pas utilisé", "spazio libero insufficiente – non usato",
                              "memma pauc spazi liber – betg duvrà"),
    "the web space is full (500 MB)": ("der Webspace ist voll (500 MB) – nicht benutzt", "l’espace web est plein (500 Mo) – pas utilisé",
                                       "lo spazio web è pieno (500 MB) – non usato", "il spazi web è plain (500 MB) – betg duvrà"),
    "download failed": ("Laden fehlgeschlagen – später nochmals", "échec du téléchargement – réessai plus tard", "download non riuscito – riprova più tardi",
                        "chargiar n’è betg reussì – pli tard anc ina giada"),
    "checksum wrong": ("Prüfsumme falsch – abgelehnt, nicht benutzt", "somme de contrôle fausse – refusé, pas utilisé",
                       "somma di controllo errata – rifiutato, non usato", "summa da controlla fallida – refusà, betg duvrà"),
    "signature wrong": ("Signatur falsch – abgelehnt, nicht benutzt", "signature fausse – refusé, pas utilisé", "firma errata – rifiutato, non usato",
                        "signatura fallida – refusà, betg duvrà"),
    "address wrong": ("Adresse falsch – abgelehnt, nicht benutzt", "adresse fausse – refusé, pas utilisé", "indirizzo errato – rifiutato, non usato",
                      "adressa fallida – refusà, betg duvrà"),
    "not a valid package": ("kein gültiges Paket – abgelehnt, nicht benutzt", "pas un paquet valide – refusé, pas utilisé",
                            "non è un pacchetto valido – rifiutato, non usato", "nagin pachet valid – refusà, betg duvrà"),
    "could not write": ("konnte nicht schreiben", "impossible d’écrire", "impossibile scrivere", "betg pudì scriver"),
    "MoveEye (program + data file)": ("MoveEye (Programm + Zusatzdatei)", "MoveEye (programme + fichier de données)", "MoveEye (programma + file di dati)",
                                      "MoveEye (program + datoteca supplementara)"),
    "Simulator for Windows": ("Simulator für Windows", "Simulateur pour Windows", "Simulatore per Windows", "Simulatur per Windows"),
    "Simulator for Linux": ("Simulator für Linux", "Simulateur pour Linux", "Simulatore per Linux", "Simulatur per Linux"),
    "Simulator for the Raspberry Pi": ("Simulator für den Raspberry Pi", "Simulateur pour le Raspberry Pi", "Simulatore per il Raspberry Pi",
                                       "Simulatur per il Raspberry Pi"),
    "Simulator in the browser (Sim/)": ("Simulator im Browser (Sim/)", "Simulateur dans le navigateur (Sim/)", "Simulatore nel browser (Sim/)",
                                        "Simulatur en il browser (Sim/)"),
    "Robot lab (Roboter/)": ("Roboter-Labor (Roboter/)", "Labo robot (Roboter/)", "Laboratorio robot (Roboter/)", "Labor da robots (Roboter/)"),
    "Grandfather’s map (Grossvater/)": ("Die Karte des Grossvaters (Grossvater/)", "La carte du grand-père (Grossvater/)", "La mappa del nonno (Grossvater/)",
                                        "La charta dal tat (Grossvater/)"),
    "Map package «Drinking water»": ("Kartenpaket «Trinkwasser»", "Paquet de carte «Eau potable»", "Pacchetto mappa «Acqua potabile»",
                                     "Pachet da charta «Aua da baiver»"),
    "Map package «Outdoors»": ("Kartenpaket «Draussen»", "Paquet de carte «Plein air»", "Pacchetto mappa «All’aperto»", "Pachet da charta «Ordaifer»"),
}
hx_register(HS_TEXTS)
_HS_DE = {_k: DE.get(_k, _v[0]) for _k, _v in HS_TEXTS.items()}

# the formatting for the page (also run by werkzeuge/hp_selbst_test.py in node)
HS_FMT_JS = r"""
const HS_OK = ["up to date", "updated", "restored – it had been changed by another way", "not in the list yet"];
function hsTime(s, t) { return s ? new Date(s * 1000).toLocaleString() : t("never"); }
function hsErr(j, t) { const e = j.err; if (!e) return "";
  if (e[0] === "no_dir" && (j.cands || []).filter(c => c.hit).length > 1) return t("Several homepage folders found – nothing was written. Please choose one below.");
  if (e[0] === "no_dir" && (j.cands || []).length) return t("No folder clearly recognised as the homepage – nothing was written. If one below is right: choose it.");
  if (e[0] === "no_dir") return t("No homepage folder found – nothing was written. On the host: environment variable {e} = the folder of the homepage.").replace("{e}", j.env || "");
  return t(e[0]).replace("{d}", e[1] || "").replace("{n}", e[1] || "").replace("{e}", j.env || ""); }
function hsRow(r, t) { const n = r.note || ["", ""]; const bad = !!n[0] && HS_OK.indexOf(n[0]) < 0;
  return {line: t(r.label) + ": " + (r.ver || "–"), note: n[0] ? t(n[0]) + (n[1] ? " (" + n[1] + ")" : "") : "", bad: bad}; }
function hsSrc(j, t) { if (j.src === "auto") return t("Folder found automatically: {d}").replace("{d}", j.dir_show || "");
  if (j.src === "pick") return t("Folder chosen by the administrator: {d}").replace("{d}", j.dir_show || "");
  if (j.src === "env") return t("Folder from the environment variable {e}: {d}").replace("{e}", j.env || "").replace("{d}", j.dir_name || "–");
  return ""; }
function hsCand(c, t) { return {line: c.show + " · " + t(c.hit ? (c.why === "sim" ? "with the browser simulator (Sim/)" : "with the MoveEye start page") :
    "without the MoveEye start page or simulator"),
  subs: (c.subs || []).map(x => x + "/").join(" ")}; }
function hsProg(p) { return p && p.total ? p.slot + " · " + Math.round(100 * (p.got || 0) / p.total) + " %" : ""; }
"""

HS_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Homepage (host)</title>
<style>
/*BASECSS*/
.hs-back{display:inline-flex;align-items:center;color:var(--acc);text-decoration:none;font-weight:600;min-height:40px}
.hs-hint{font-size:13px;line-height:1.4;color:var(--mut);overflow-wrap:anywhere}.hs-hint:empty{display:none}.hs-bad{color:var(--red)}.hs-ok{color:var(--grn)}
#hs-st{display:flex;flex-direction:column;gap:4px;overflow-wrap:anywhere}
.hs-res{list-style:none;margin:0;padding:0}.hs-res>li{padding:9px 0;font-size:14px;overflow-wrap:anywhere}.hs-res>li+li{border-top:.5px solid var(--line)}.hs-res b{font-weight:500}.hs-res>li.bad>b{color:var(--red)}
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
  <a class="hs-back" href="/more" id="hs-back">‹ More</a>
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">🔄</span><span id="hs-title">Homepage (host)</span></h2>
  <div class="u-bl u-pad"><div id="hs-st">…</div><button type="button" class="u-btn" id="hs-go"></button><div class="hs-hint" id="hs-msg" style="margin-top:8px" role="status"></div></div>
  <div class="u-bl">
    <details class="u-fold" id="hs-dir-c" data-mwb-skip hidden><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">📁</span><span class="u-t" id="hs-dir-t"></span><span class="u-v" id="hs-dir-v"></span></summary><div class="u-in"><div class="hs-hint" id="hs-dir-h"></div>
      <ul class="hs-res" id="hs-cands"></ul><button type="button" class="u-btn u-2" id="hs-unpick" hidden></button></div></details>
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">📦</span><span class="u-t" id="hs-pk-t"></span><span class="u-v" id="hs-pk-v"></span></summary><div class="u-in"><ul class="hs-res" id="hs-res"></ul></div></details>
    <label class="u-row"><span class="u-ic" aria-hidden="true">🧹</span><span class="u-t"><span id="hs-old-l"></span><small id="hs-old-h"></small></span><input type="checkbox" class="sw" role="switch" id="hs-old"></label>
  </div>
  <p class="u-sub" id="hs-intro"></p>
</main>
<script>
/*COMMON*/
/*HSDE*/
/*HSFMT*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $ = id => document.getElementById(id);
  const E = UI.el;
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  let TM = 0;
  const api = async (b) => { try { const r = await fetch("/api/hp_selbst?lang=" + L(), b ? {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(Object.assign({lang: L()}, b))} : {cache: "no-store"}); return await r.json(); } catch (e) { return null; } };
  document.title = "MoveEye – " + t("Homepage (host)");
  $("hs-back").textContent = "‹ " + t("More"); $("hs-title").textContent = t("Homepage (host)");
  $("hs-intro").textContent = t("Every hour MoveEye on the host looks at the signed list versions.json and writes new packages straight into the homepage folder – only with the right signature and checksum. The way over the Pi stays: the newer valid version wins.");
  $("hs-old-l").textContent = t("Delete my own older MoveEye files in Pakete/");
  $("hs-old-h").textContent = t("On (default): only older MoveEye files that MoveEye wrote there itself, after the new one is written – the newest always stays. Off: nothing is deleted in Pakete/.");
  $("hs-old").onchange = async () => { const j = await api({action: "old_del", on: $("hs-old").checked}); if (j && j.rows) paint(j); };
  $("hs-go").textContent = t("Check now"); $("hs-pk-t").textContent = t("Packages");
  $("hs-dir-t").textContent = t("Possible homepage folders");
  $("hs-dir-h").textContent = t("MoveEye looks near its program folder for a folder with the MoveEye start page (index.html) or the browser simulator (Sim/index.html) and at least two of Pakete/, Sim/, Roboter/, Grossvater/. Exactly one = taken by itself; otherwise choose here. The choice stays in the settings.");
  $("hs-unpick").textContent = t("Undo the choice – search again");
  $("hs-unpick").onclick = async () => { const r = await api({action: "unpick"}); paint(r && r.rows ? r : await api()); };
  function paint(j) {
    if (!j) return;
    const st = $("hs-st"); st.textContent = "";
    if (!j.host) st.appendChild(E("div", "hs-bad", t("Only on the web host (host mode).")));
    st.appendChild(E("div", "", t("Last checked") + ": " + hsTime(j.t_check, t)));
    st.appendChild(E("div", "", t("Last updated") + ": " + hsTime(j.t_update, t)));
    if (j.next) st.appendChild(E("div", "hs-hint", t("Next check") + ": " + hsTime(j.next, t)));
    const er = hsErr(j, t); $("hs-dir-v").textContent = (j.cands || []).length || ""; $("hs-pk-v").textContent = (j.rows || []).length || "";
    st.appendChild(E("div", er ? "hs-bad" : "hs-ok", t("Error") + ": " + (er ? "⚠ " + er : t("none"))));
    st.appendChild(E("div", j.dir_ok && !(j.probs || []).length ? "hs-hint" : "hs-bad", t("Homepage folder") + ": " + (j.dir_show || j.dir_name || "–") +
      (j.dir_ok && !(j.probs || []).length && j.t_check ? " · " + t("writable") + " ✓" : "")));
    const sr = hsSrc(j, t); if (sr) st.appendChild(E("div", "hs-ok", sr));
    if (j.pick_bad) st.appendChild(E("div", "hs-bad", t("The chosen folder is no longer valid – searching again.")));
    if (j.auto_bad) st.appendChild(E("div", "hs-bad", t("Found, but not writable – not used: {d}").replace("{d}", j.auto_bad.join(" · "))));
    const cl = $("hs-cands"); cl.textContent = ""; const cs = j.cands || [];
    $("hs-dir-c").hidden = !cs.length && j.src !== "pick"; $("hs-unpick").hidden = j.src !== "pick";
    cs.forEach(c => { const x = hsCand(c, t), li = E("li", ""); li.appendChild(E("b", "", x.line)); li.appendChild(E("div", "hs-hint", x.subs));
      const b = E("button", "u-btn u-2", t("Use this folder")); b.type = "button";
      b.onclick = async () => { b.disabled = true; const r = await api({action: "pick", id: c.id}); $("hs-msg").textContent = r && r.ok === false ? (r.error || "") : t("The check starts now.");
        paint(r && r.rows ? r : await api()); };
      li.appendChild(b); cl.appendChild(li); });
    if (j.busy) st.appendChild(E("div", "", "⏳ " + t(j.busy) + (j.prog ? " · " + hsProg(j.prog) : "")));
    const ul = $("hs-res"); ul.textContent = "";
    (j.rows || []).forEach(r => { const x = hsRow(r, t), li = E("li", x.bad ? "bad" : "");
      li.appendChild(E("b", "", x.line)); if (x.note) li.appendChild(E("div", x.bad ? "hs-bad" : "hs-hint", x.note)); ul.appendChild(li); });
    $("hs-go").disabled = !!j.busy || !j.host; $("hs-old").checked = !!j.old_del;
    clearTimeout(TM); TM = setTimeout(async () => paint(await api()), j.busy ? 1500 : 15000);
  }
  $("hs-go").onclick = async () => { $("hs-go").disabled = true; $("hs-msg").textContent = ""; const j = await api({action: "check"});
    $("hs-msg").textContent = j && j.ok === false ? (j.error || "") : t("The check starts now.");
    paint(j && j.rows ? j : await api()); setTimeout(async () => paint(await api()), 1500); };
  paint(await api());
})();
</script></body></html>
""".replace("/*HSFMT*/", HS_FMT_JS, 1)

# ---- the manual: one point in the section «Morse-Modus», next to «🌐 Homepage» (639zzzh) -------------------------------------------
HS_HELP_HTML = r"""
de|<li><b>🔄 Homepage (Host)</b> (Mehr → Homepage (Host), nur der Administrator, nur bei der MoveEye beim Webhost): hält die Homepage ohne Pi aktuell – jede Stunde ein Blick in die signierte <code>versions.json</code>, neue Pakete (MoveEye, Simulator Windows / Linux / Pi, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code>, Kartenpakete Trinkwasser / Draussen) kommen direkt in den Homepage-Ordner (den findet MoveEye selbst: nahe beim Programmordner ein Ordner mit der MoveEye-Startseite oder dem Simulator im Browser (<code>Sim/</code>) und mindestens zwei von <code>Pakete/</code>, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code> – genau einer wird von selbst genommen, «Ordner automatisch gefunden»; keiner oder mehrere: nichts wird geschrieben, die Seite zeigt die Kandidaten zum Wählen, die Wahl bleibt in den Einstellungen; Vorrang hat die Umgebungsvariable <code>MW_HP_ORDNER</code> beim Host, dann die Wahl), nur mit richtiger Signatur, Prüfsumme und Adresse, nie eine ältere Nummer. Fehlen Schreibrechte, wird nichts geändert und die Seite sagt, welcher Ordner. Der Weg über den Pi (🌐 Homepage) bleibt: die neuere gültige Version gewinnt. «Jetzt prüfen» höchstens einmal pro Minute.</li>
en|<li><b>🔄 Homepage (host)</b> (More → Homepage (host), administrator only, only on the MoveEye at the web host): keeps the homepage up to date without a Pi – every hour a look at the signed <code>versions.json</code>, new packages (MoveEye, simulator Windows / Linux / Pi, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code>, map packages Drinking water / Outdoors) go straight into the homepage folder (MoveEye finds it by itself: near its program folder a folder with the MoveEye start page or the browser simulator (<code>Sim/</code>) and at least two of <code>Pakete/</code>, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code> – exactly one is taken by itself, «Folder found automatically»; none or several: nothing is written, the page shows the candidates to choose from, the choice stays in the settings; the environment variable <code>MW_HP_ORDNER</code> at the host comes first, then the choice), only with the right signature, checksum and address, never an older number. Without write permission nothing is changed and the page says which folder. The way over the Pi (🌐 Homepage) stays: the newer valid version wins. «Check now» at most once a minute.</li>
fr|<li><b>🔄 Page d’accueil (hébergeur)</b> (Plus → Page d’accueil (hébergeur), administrateur seulement, seulement sur le MoveEye de l’hébergeur web) : tient la page d’accueil à jour sans Pi – chaque heure un coup d’œil à la liste signée <code>versions.json</code>, les nouveaux paquets (MoveEye, simulateur Windows / Linux / Pi, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code>, paquets de carte Eau potable / Plein air) vont directement dans le dossier de la page d’accueil (MoveEye le trouve tout seul : près de son dossier de programme un dossier avec la page d’accueil MoveEye ou le simulateur dans le navigateur (<code>Sim/</code>) et au moins deux de <code>Pakete/</code>, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code> – exactement un est pris tout seul, «Dossier trouvé automatiquement» ; aucun ou plusieurs : rien n’est écrit, la page montre les candidats à choisir, le choix reste dans les réglages ; la variable d’environnement <code>MW_HP_ORDNER</code> chez l’hébergeur passe en premier, puis le choix), seulement avec la bonne signature, la bonne somme de contrôle et la bonne adresse, jamais un numéro plus ancien. Sans droit d’écriture rien n’est modifié et la page dit quel dossier. Le chemin par le Pi (🌐 Page d’accueil) reste : la version valide la plus récente gagne. «Vérifier maintenant» au plus une fois par minute.</li>
it|<li><b>🔄 Homepage (host)</b> (Altro → Homepage (host), solo l’amministratore, solo sul MoveEye dell’host web): mantiene aggiornata la homepage senza Pi – ogni ora uno sguardo alla lista firmata <code>versions.json</code>, i nuovi pacchetti (MoveEye, simulatore Windows / Linux / Pi, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code>, pacchetti mappa Acqua potabile / All’aperto) vanno direttamente nella cartella della homepage (MoveEye la trova da sé: vicino alla cartella del programma una cartella con la pagina iniziale MoveEye o il simulatore nel browser (<code>Sim/</code>) e almeno due tra <code>Pakete/</code>, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code> – esattamente una viene presa da sé, «Cartella trovata automaticamente»; nessuna o più: non si scrive nulla, la pagina mostra i candidati da scegliere, la scelta resta nelle impostazioni; ha la precedenza la variabile d’ambiente <code>MW_HP_ORDNER</code> sull’host, poi la scelta), solo con la firma, la somma di controllo e l’indirizzo giusti, mai un numero più vecchio. Senza diritto di scrittura non si cambia nulla e la pagina dice quale cartella. La via tramite il Pi (🌐 Homepage) resta: vince la versione valida più recente. «Controlla ora» al massimo una volta al minuto.</li>
rm|<li><b>🔄 Pagina d’entrada (host)</b> (Dapli → Pagina d’entrada (host), mo l’administratur, mo sin il MoveEye dal host web): tegna la pagina d’entrada actuala senza Pi – mintga ura in sguard en la glista signada <code>versions.json</code>, novs pachets (MoveEye, simulatur Windows / Linux / Pi, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code>, pachets da charta Aua da baiver / Ordaifer) van directamain en l’ordinatur da la pagina d’entrada (MoveEye al chatta sez: datiers da l’ordinatur dal program in ordinatur cun la pagina d’entrada MoveEye u il simulatur en il browser (<code>Sim/</code>) ed almain dus da <code>Pakete/</code>, <code>Sim/</code>, <code>Roboter/</code>, <code>Grossvater/</code> – exactamain in vegn prendì sez, «Ordinatur chattà automaticamain»; nagin u plirs: nagut na vegn scrit, la pagina mussa ils candidats per tscherner, la tscherna resta en las configuraziuns; la precedenza ha la variabla d’ambient <code>MW_HP_ORDNER</code> sin il host, lura la tscherna), mo cun la dretga signatura, summa da controlla ed adressa, mai in numer pli vegl. Senza dretgs da scriver na vegn nagut midà e la pagina di tge ordinatur. La via sur il Pi (🌐 Pagina d’entrada) resta: la versiun valida pli nova gudogna. «Controllar ussa» il pli savens ina giada per minuta.</li>
"""


def _help_hs(doc, lang):
    try:
        li = dict(x.split("|", 1) for x in HS_HELP_HTML.strip().split("\n") if "|" in x).get(lang)
    except ValueError:
        li = None
    i = doc.find('<section id="morse"')
    j = doc.find("</ul></section>", i)
    return doc if not li or i < 0 or j < 0 or "🔄 " in doc[i:j] else doc[:j] + li + doc[j:]


_hs_en = HELP_PAGE.find('<div lang="en">')
if _hs_en > 0:
    HELP_PAGE = _help_hs(HELP_PAGE[:_hs_en], "de") + _help_hs(HELP_PAGE[_hs_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_hs(HELP_X[_L], _L)


# ---- self-test (only for --self-test) ----------------------------------------------------------------------------------------------
def hp_selbst_selftest():
    for k in HS_TEXTS:
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "639zzzzw_hp_selbst: text " + k
    assert all(v in HS_TEXTS for v in HS_LABEL.values()), "every package label has its texts"
    assert DEFAULTS.get("hs_old_del") is True and "hs_old_del" in USER_SETTINGS_DENY, "deleting own older files: on by default, admin only"
    assert "/api/hp_selbst" in APPKEY_DENY_PATHS and "/api/hp_selbst" in LOCK_DENY_PATHS
    assert not any(host_path_in("/api/hp_selbst", (x,)) for x in tuple(DEMO_BLOCK) + tuple(globals().get("HOST_BLOCK") or ())), \
        "the route is not in a host / demo block (the guard would refuse the button)"
    assert HS_THREAD in tuple(globals().get("HOST_DL_THREADS") or (HS_THREAD,)), "on the host the thread may reach GitHub"
    assert not _hs_url_ok("http://example.org/x") and _hs_url_ok("https://github.com/x") and not _hs_final_ok("https://evil.example/x")
    assert _hs_final_ok("https://release-assets.githubusercontent.com/a") and _hs_final_ok("https://raw.githubusercontent.com/a")
    assert _hs_vk("trinkwasser", "2") > _hs_vk("trinkwasser", "1") and _hs_vk("web", "3.84.0") > _hs_vk("web", "3.9.0")
    assert _hs_osm_pins('OP_TAGS = {"trinkwasser": "trinkwasser-1"}\nOP_FILES = {\n\t"trinkwasser": {"name": "trinkwasser-ch-1.zip"},\n}\n') == (
        {"trinkwasser": "trinkwasser-1"}, {"trinkwasser": {"name": "trinkwasser-ch-1.zip"}})
    assert hs_candidates({"versions": [{"version": "9.9.9", "file": "webcam_bewegung_9_9_9.py", "sha256": "0" * 64, "sig": "00"}]}) == \
        {"mw": {"refused": "9.9.9"}}, "an unsigned entry is never a candidate (only reported)"
    assert "/*HSDE*/" in HS_PAGE and "hsRow" in HS_PAGE and "/*HSFMT*/" not in HS_PAGE
    assert "hs_dir_pick" in USER_SETTINGS_DENY and "hs_dir_pick" in APPKEY_DENY_KEYS and DEFAULTS.get("hs_dir_pick") == "", "the choice: admin only"
    if "hp_index_html" in globals():
        assert all(m in hp_index_html([], False, False) for m in HS_MARKS), "the start page of the homepage carries the marks of the search"
    assert not _hs_pick_ok("relative/x") and not _hs_pick_ok("/proc") and "/proc" in HS_SCAN_SKIP_ABS
    assert HS_SIM_MARKS[0] == "<title>MoveEye Sim 3D</title>", "the title of the browser simulator (config/name of the Godot project)"
    return True


SELFTEST_EXTRA.append(("Homepage (host): signed packages straight into the homepage folder, write check, texts (639zzzzw_hp_selbst)", hp_selbst_selftest))
'''
zd_exec(HS_PY and "\n" * 65 + HS_PY, "639zzzzw_hp_selbst.py")   # line 1 of HS_PY = line 66 of this file
