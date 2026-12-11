#!/usr/bin/env python3
"""Rollen gleich (Phase 2, P8e, 11.12.2026): die Rechte der Benutzer mit Rolle über die Liste ROLE_HOOKS (Teil 040) statt
über 11 Hüllen um `role_allows` – Sicherheit: kein Recht darf dazukommen oder wegfallen.

Drei Teile:
  1. Aufbau (immer): in quelle/ gibt es `def role_allows` nur noch in Teil 040 (auch nicht in `…_PY`-Literalen), keine
     Zuweisung `… = role_allows` (eine neue Hülle), kein `# wraps: role_allows`, kein `globals()["role_allows"] = …`; jeder
     Eintrag `ROLE_HOOKS.append(…)` steht auf oberster Ebene. Einträge, die etwas VERBIETEN und ohne ZIP gelten müssen, stehen
     ausserhalb der Literale (Liste OHNE_ZIP unten: die Teile, deren Hülle schon vorher ausserhalb stand). In der neusten
     gebauten Datei ist jeder Eintrag eine Funktion fn(role, path, method, d, perms=None).
  2. Vergleich vorher / nachher (Byte für Byte): die ältere Datei (vorher, mit Hüllen; ab Werk 4.75.0) und die neuste (nachher)
     werden je in einem eigenen Prozess geladen, mit ihrer Zusatz-ZIP und je als Kopie ohne ZIP.
     a) `role_allows` direkt: alle Rollen (Werk, alte, unbekannte, leer, None) × alle Adressen aus dem Code (jede Adresse in
        quelle/ und in den `…_PY`-Literalen, jede Flask-Regel, dazu Abwandlungen «/x», «x», «/», unbekannte) × GET / HEAD /
        POST / DELETE × Inhalte d (leer, None, kein dict, jede Aktion / jeder Modus / Schlüssel, die die Regeln lesen) × eigene
        Rechte (None, keine, einzelne, alle, kaputt) in mehreren Zuständen (Werk, Kinder dürfen Geschichten / nichts, Schlüssel
        fehlen in CFG, Einstellungen gesetzt). Ergebnis jedes Aufrufs (auch Ausnahme mit Typ und Text) und das Protokoll.
     b) der ganze Weg einer Anfrage durch die Wächter der Webseite (Flask `preprocess_request`, ohne die Seite selbst): ohne
        Anmeldung, falsches Passwort, Administrator, jeder Benutzer (Kind / Freund / Familie / Ansicht / eigene Rechte /
        abgelaufen), App-Schlüssel (voll / Kurzbefehl), Gast-Link – in den Zuständen Werk, gesperrt (Bedienermodus), Schutz an
        mit PIN, Gäste an, «Anmelden nur verschlüsselt», Entwickler-Bereich an. Verglichen: Antwort (Status, Kopf, Inhalt) oder
        «durch», Rolle / Benutzer, Protokoll.
     Bis zur Nummer VERGLEICH_BIS (danach dürfen sich Rechte mit Absicht ändern – dann nur Teil 1 und 3, mit Hinweis).
  3. Gegenprobe (in der neusten Datei, eigener Prozess): wird ein Eintrag aus ROLE_HOOKS entfernt, die Reihenfolge umgekehrt
     oder ein Prüf-Eintrag an die falsche Stelle gesetzt, muss der Vergleich rot werden – sonst prüft er nichts.

  python3 werkzeuge/rollen_gleich_test.py                       # alles ab Werk
  python3 werkzeuge/rollen_gleich_test.py --vorher ALT.py [--nachher NEU.py]
  python3 werkzeuge/rollen_gleich_test.py --lauf DATEI.py --proben p.json --aus x.json [--gegen weg|umkehren|probe-innen|probe-aussen]

Startet nichts (kein Fenster, keine Kamera, kein Server); Datenordner unter /tmp. Passwörter hier sind erfunden (nur Test)."""
import ast, contextlib, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENZ = "webcam_bewegung_4_75_0.py"       # die letzte veröffentlichte Fassung mit den Hüllen um role_allows
VERGLEICH_BIS = (4, 76, 0)                   # neuere Nummern dürfen Rechte mit Absicht ändern: dann nur Teil 1 + 3
UHR = 1797000000.0
# Teile, deren Hülle (Verbot «nur der Administrator») schon vor P8e ausserhalb der …_PY-Literale stand: ihr Eintrag muss es
# bleiben, sonst fehlte das Verbot ohne Zusatz-ZIP (Teil 1 prüft es)
OHNE_ZIP = ("639zzzzzzzp_pdf_einrichten", "639zzzzzzzt_entwickler_kopie", "639zzzzzzzt_pi_claude", "639zzzzzzzt_tailscale_zert",
            "639zzzzzzzu_testversion", "639zzzzzzzzv_videos_holen", "639zzzzzzzzzzr_ruhemodus")
ROLLEN = ["admin", "kid", "friend", "family", "view", "custom", "operate", "guest", "", "Admin", "root", None]
METHODEN_OHNE_D = ("GET", "HEAD")
METHODEN_MIT_D = ("POST", "DELETE")
RECHTE = ("live", "rec", "arm", "light", "siren", "games", "talk", "head", "settings")
PERMS_CUSTOM = [None, [], ["live"], ["settings"], ["games", "talk"], ["siren"], ["arm", "head"], list(RECHTE), ["admin", "x"], 5]
PERMS_ANDERE = [None, [], ["settings", "talk"]]
D_KLEIN = [{}, None, "x", {"action": "stop"}, {"mode": "frag", "where": "pi"}, {"key": "lang"}]
UNBEKANNT = ["/gibt/es/nicht", "/api/gibtsnicht", "", "x", "/API/STATE", "/api/state/", "//api/state", "/api/ki", "/api/claude",
             "/api/servox", "/api/ki/askx", "/api/piclaude/x", "/api/rest/", "/api/devcopyx"]


def _ver(path):
    m = re.search(r"webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$", path)
    return tuple(int(x) for x in m.groups()) if m else (0, 0, 0)


def neuste():
    fs = [f for f in glob.glob(os.path.join(ROOT, "webcam_bewegung_*_*_*.py")) if re.search(r"_\d+_\d+_\d+\.py$", f)]
    return max(fs, key=_ver) if fs else None


# ---------------------------------------------------------------- Teil 1: Aufbau aus quelle/
def _literale(tree):
    """[(name, text, erste Zeile)] der …_PY-Literale auf oberster Ebene"""
    out = []
    for nd in tree.body:
        if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name) \
                and nd.targets[0].id.endswith("_PY") and isinstance(nd.value, ast.Constant) and isinstance(nd.value.value, str):
            out.append((nd.targets[0].id, nd.value.value, nd.lineno))
    return out


def aufbau_pruefen():
    fehler, eintraege = [], {}
    for f in sorted(glob.glob(os.path.join(ROOT, "quelle", "*.py"))):
        name = os.path.basename(f)
        text = open(f, encoding="utf-8").read()
        for i, line in enumerate(text.split("\n"), 1):
            if re.match(r"\s*def role_allows\(", line) and not name.startswith("040_"):
                fehler.append("%s:%d: neue Hülle um role_allows – bitte ROLE_HOOKS.append(fn) (Teil 040)" % (name, i))
            if re.match(r"\s*[\w.\[\]\"']+\s*=\s*role_allows\s*(#.*)?$", line):
                fehler.append("%s:%d: «… = role_allows» (Hülle) – bitte ROLE_HOOKS.append(fn)" % (name, i))
            if re.match(r"\s*#\s*wraps:\s*role_allows\b", line):
                fehler.append("%s:%d: «# wraps: role_allows» – bitte ROLE_HOOKS.append(fn)" % (name, i))
            if re.search(r"globals\(\)\s*\[\s*[\"']role_allows[\"']\s*\]\s*=", line) or re.search(r"setattr\([^)]*[\"']role_allows[\"']", line):
                fehler.append("%s:%d: role_allows wird ersetzt – bitte ROLE_HOOKS.append(fn)" % (name, i))
            if re.search(r"ROLE_HOOKS\s*(\[[^\]]*\]\s*=|\.(insert|extend|remove|pop|clear|sort|reverse)\b|\s*=(?!=)|\s*\+=)", line) \
                    and not (name.startswith("040_") and re.match(r"ROLE_HOOKS = \[\]\s*$", line)):
                fehler.append("%s:%d: ROLE_HOOKS nur mit .append(fn) auf oberster Ebene ändern" % (name, i))
        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            fehler.append("%s: %s" % (name, e))
            continue
        teil = name[:-3]

        top = [nd for nd in tree.body if isinstance(nd, ast.Expr) and isinstance(nd.value, ast.Call)
               and isinstance(nd.value.func, ast.Attribute) and nd.value.func.attr == "append"
               and isinstance(nd.value.func.value, ast.Name) and nd.value.func.value.id == "ROLE_HOOKS"]
        alle = [nd for nd in ast.walk(tree) if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute) and nd.func.attr == "append"
                and isinstance(nd.func.value, ast.Name) and nd.func.value.id == "ROLE_HOOKS"]
        if len(alle) != len(top):
            fehler.append("%s: ROLE_HOOKS.append(…) nicht auf oberster Ebene (in einer Funktion / Bedingung)" % name)
        for _ in top:
            eintraege.setdefault(teil, []).append("haupt")
        for lname, ltext, lno in _literale(tree):
            if re.search(r"^\s*def role_allows\(|^\s*[\w.]+\s*=\s*role_allows\s*$|#\s*wraps:\s*role_allows\b", ltext, re.M):
                fehler.append("%s: Hülle um role_allows im Literal %s – bitte ROLE_HOOKS.append(fn)" % (name, lname))
            try:
                lt = ast.parse(ltext)
            except SyntaxError:
                continue
            ltop = [nd for nd in lt.body if isinstance(nd, ast.Expr) and isinstance(nd.value, ast.Call)
                    and isinstance(nd.value.func, ast.Attribute) and nd.value.func.attr == "append"
                    and isinstance(nd.value.func.value, ast.Name) and nd.value.func.value.id == "ROLE_HOOKS"]
            lalle = [nd for nd in ast.walk(lt) if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute) and nd.func.attr == "append"
                     and isinstance(nd.func.value, ast.Name) and nd.func.value.id == "ROLE_HOOKS"]
            if len(lalle) != len(ltop):
                fehler.append("%s: ROLE_HOOKS.append(…) im Literal %s nicht auf oberster Ebene" % (name, lname))
            for _ in ltop:
                eintraege.setdefault(teil, []).append("literal")
    for t in OHNE_ZIP:
        if "haupt" not in eintraege.get(t, []):
            fehler.append("%s: der Eintrag in ROLE_HOOKS (Verbot, muss ohne ZIP gelten) steht nicht mehr ausserhalb der …_PY-Literale" % t)
    return fehler, eintraege


# ---------------------------------------------------------------- Proben (im Elternprozess, für beide Dateien gleich)
def adressen():
    """jede Adresse aus quelle/ (auch aus den …_PY-Literalen) mit Abwandlungen"""
    S = set()

    def walk(t):
        for n in ast.walk(t):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                v = n.value
                if re.match(r"^/[A-Za-z0-9_./<>:\-]{0,80}$", v) and not v.startswith("//"):
                    S.add(v)
                elif len(v) > 200 and "def " in v:
                    try:
                        walk(ast.parse(v))
                    except SyntaxError:
                        pass
    for f in sorted(glob.glob(os.path.join(ROOT, "quelle", "*.py"))):
        try:
            walk(ast.parse(open(f, encoding="utf-8").read()))
        except SyntaxError:
            pass
    return sorted(S)


def d_gross():
    """Inhalte d für die Adressen, deren Regel d liest: jede Aktion / jeder Modus / Schlüssel aus den Regeln"""
    akt = ["subscribe", "unsubscribe", "key", None, "test", "siren", "stop", "center", "patrol", "level", "play", "volume", "timer",
           "list", "add", "pin", "escalate", "presence", "start", "get", "set", "", "x", 5, "estop"]
    keys = ["lang", "record", "web_port", "users", "notify_url", "thermal_on", "nightvision", "show_mask", "track_person", "track_motion",
            "blinki_cloud_key", "devcopy_dir", "testv_port", "video_gh_token", "lock_pin", "tunnel_on", "gibts_nicht", "", None, 5]
    modi = ["frag", "fehler", "geschichte", "natur", "quiz", "steuern", "plaudern", "", None, "x"]
    D = [{}, None, "x", [], 5, {"op": "estop"}, {"op": "move"}, {"where": "pi"}, {"where": "browser"}, {"on": True},
         {"action": "level", "level": "watch"}, {"mode": "frag", "where": "pi"}]
    D += [{"action": a} for a in akt] + [{"key": k} for k in keys] + [{"mode": m} for m in modi]
    D += [{"key": k, "action": "test"} for k in ("record", "users")] + [{"key": ["a"]}, {"key": {"a": 1}}]
    return D


def proben():
    return {"adressen": adressen() + UNBEKANNT, "d_gross": d_gross(),
            "zustaende_a": [("werk", {}), ("kinder-geschichten", {"kid_modes": ["geschichte", "frag"]}),
                            ("kinder-nichts", {"kid_modes": []}), ("cfg-schluessel-weg", {"cfg_weg": ["record", "lang", "thermal_on"]}),
                            ("einstellungen", {"cfg": {"lock_on": True, "guest_on": True, "armed": True, "protect_pin": "1234",
                                                       "dev_mode": True, "login_https_only": True, "role_default": "family"}})],
            "zustaende_b": [("werk", {}), ("gesperrt", {"lock_on": True}), ("schutz-pin", {"armed": True, "protect_pin": "1234"}),
                            ("gaeste", {"guest_on": True}), ("nur-verschluesselt", {"login_https_only": True}),
                            ("entwickler", {"dev_mode": True, "dev_on": True})]}


# ---------------------------------------------------------------- ein Prozess: eine Datei laden, alles rechnen
def _kurz(r):
    if r is True:
        return "T"
    if r is False:
        return "F"
    if r is None:
        return "N"
    return "R" + re.sub(r" at 0x[0-9a-f]+", "", repr(r))[:200]


def _gegen(ns, art):
    """Gegenprobe: die Liste mit Absicht verändern (muss rot werden)"""
    H = ns["ROLE_HOOKS"]
    if art == "weg":                                        # ein Verbot (nur der Administrator) fehlt
        H[:] = [f for f in H if "pi_claude" not in f.__name__]
    elif art == "umkehren":
        H.reverse()
    elif art in ("probe-innen", "probe-aussen"):
        pass                                                # siehe _probe_eintrag


def _probe_eintrag(ns, wo):
    """ein Prüf-Eintrag «/api/piclaude für alle erlaubt»: ganz aussen (= wie eine Hülle, die zuletzt kam) oder ganz innen
    (vor allen anderen Einträgen eingetragen). In der älteren Datei als äusserste Hülle - Ergebnis muss gleich sein wie
    «aussen» in der neuen und anders als «innen»."""
    def probe(role, path, method, d, perms=None):
        return True if path == "/api/piclaude" else ns["ROLE_NEXT"]
    if "ROLE_HOOKS" in ns and "ROLE_NEXT" in ns:
        if wo == "aussen":
            ns["ROLE_HOOKS"].append(probe)
        else:
            ns["ROLE_HOOKS"].insert(0, probe)
    else:                                                   # die ältere Datei mit Hüllen
        alt = ns["role_allows"]

        def role_allows(role, path, method, d, perms=None):
            if path == "/api/piclaude":
                return True
            return alt(role, path, method, d, perms)
        ns["role_allows"] = role_allows


def lauf(path, proben_datei, aus, gegen=""):
    H = tempfile.mkdtemp(prefix="mw_rollen_")
    os.environ["MOTIONWATCH_HOME"] = H
    ns = {"__name__": "mw_rollen", "__file__": os.path.abspath(path)}
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
    t_laden = time.time() - t0
    LOG = []
    ns["log_event"] = lambda kind, text, *a, **k: LOG.append([kind, str(text)])
    P = json.load(open(proben_datei))
    if gegen in ("weg", "umkehren"):
        _gegen(ns, gegen)
    elif gegen in ("probe-innen", "probe-aussen"):
        _probe_eintrag(ns, gegen.split("-")[1])
    CFG = ns["CFG"]
    cfg0 = json.loads(json.dumps(CFG, default=str))
    kid0 = set(ns.get("BLINKI_KID_MODES") or ())
    # Flask-Regeln dazu (mit Platzhaltern «x»)
    try:
        ns["GAMESRV"]["port"] = 1
        CFG["https_extra"] = False
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        with contextlib.redirect_stdout(io.StringIO()):
            ws.start()
        app = ws.app
        regeln = sorted({re.sub(r"<[^>]+>", "x", r.rule) for r in app.url_map.iter_rules()})
    except Exception as e:                                  # gleich in beiden Dateien, sonst rot
        app, regeln = None, ["FEHLER %s: %s" % (e.__class__.__name__, str(e)[:200])]
    base = sorted(set(P["adressen"]) | set(r for r in regeln if r.startswith("/")))
    pfade = []
    for p in base:
        pfade.append(p)
        if p and p != "/":
            pfade += [p + "/x", p + "x"] + ([p + "a.js"] if p.endswith("/") else [p + "/"])
    pfade = sorted(set(pfade))
    D_G = P["d_gross"]
    d_pfade = {"/api/set", "/api/text", "/api/audio", "/api/radio", "/api/protect", "/api/action", "/api/servo", "/api/webpush",
               "/api/ki/quiz", "/api/tunnel"} | set(ns.get("BLINKI_USER_POST") or ())
    R, ROH = {}, {}
    ausnahmen = [0]
    ra = ns["role_allows"]

    def ruf(*a):
        try:
            return _kurz(ns["role_allows"](*a))
        except Exception as e:
            ausnahmen[0] += 1
            return "E%s:%s" % (e.__class__.__name__, str(e)[:120])

    t_echt = time.time
    # ---------------- a) role_allows direkt
    n_a = 0
    for zname, z in P["zustaende_a"]:
        CFG.clear(); CFG.update(json.loads(json.dumps(cfg0)))
        if "BLINKI_KID_MODES" in ns:
            ns["BLINKI_KID_MODES"].clear(); ns["BLINKI_KID_MODES"].update(kid0 if "kid_modes" not in z else z["kid_modes"])
        for k in z.get("cfg_weg", []):
            CFG.pop(k, None)
        CFG.update(z.get("cfg", {}))
        del LOG[:]
        time.time = lambda: UHR
        try:
            for rolle in ROLLEN:
                teile = []
                for perms in (PERMS_CUSTOM if rolle == "custom" else PERMS_ANDERE):
                    for p in pfade:
                        for m in METHODEN_OHNE_D:
                            teile.append(ruf(rolle, p, m, {}, perms))
                        teile.append(ruf(rolle, p, "GET", None, perms))
                        for m in METHODEN_MIT_D:
                            for d in (D_G if p in d_pfade else D_KLEIN):
                                teile.append(ruf(rolle, p, m, d, perms))
                n_a += len(teile)
                s = "\n".join(teile)
                R["a|%s|%s" % (zname, rolle)] = hashlib.sha256(s.encode("utf-8", "surrogatepass")).hexdigest()
                if os.environ.get("MW_ROLLEN_ROH"):
                    ROH["a|%s|%s" % (zname, rolle)] = teile
        finally:
            time.time = t_echt
        R["a|%s|log" % zname] = hashlib.sha256(json.dumps(LOG, ensure_ascii=False).replace(H, "<HOME>").encode()).hexdigest()
    CFG.clear(); CFG.update(json.loads(json.dumps(cfg0)))
    if "BLINKI_KID_MODES" in ns:
        ns["BLINKI_KID_MODES"].clear(); ns["BLINKI_KID_MODES"].update(kid0)
    # ---------------- b) der ganze Weg durch die Wächter der Webseite
    n_b = 0
    if app is not None:
        import base64
        from flask import g

        def h_(pw):                                        # schnell (wenig Runden), gleich in beiden Dateien
            salt = b"0123456789abcdef"
            return "pbkdf2$1000$%s$%s" % (salt.hex(), hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 1000).hex())
        ids = [("ohne", None, "10.0.0.1"), ("falsch", ("x", "falsch"), "10.0.0.2"), ("admin", ("x", "adminpw"), "10.0.0.3")]
        users = [{"name": "kind", "role": "kid"}, {"name": "freund", "role": "friend"}, {"name": "fam", "role": "family"},
                 {"name": "sicht", "role": "view"}, {"name": "eigen", "role": "custom", "perms": ["live", "settings", "games"]},
                 {"name": "leer", "role": "custom", "perms": []}, {"name": "alt", "role": "family", "until": "2020-01-01"},
                 {"name": "bedien", "role": "operate"}]
        for i, u in enumerate(users):
            ids.append((u["name"], (u["name"], "pw-" + u["name"]), "10.0.1.%d" % i))
        kpfade = sorted({p for p in base if p.startswith("/api/")} | {"/", "/help", "/quick", "/more", "/settings", "/cams", "/party",
                                                                     "/blinki", "/claude", "/recordings", "/protect", "/g/x", "/k/x",
                                                                     "/i18n/fr.js", "/sw.js", "/servo"})
        D_B = [{}, {"action": "stop", "mode": "frag", "key": "lang"}, {"action": "test", "key": "record", "op": "estop"}]
        for zname, z in P["zustaende_b"]:
            CFG.clear(); CFG.update(json.loads(json.dumps(cfg0)))
            CFG["web_pw_hash"] = h_("adminpw")
            CFG["users"] = [dict(u, hash=h_("pw-" + u["name"])) for u in users]
            CFG["users"] = ns["users_clean"](CFG["users"]) if "users_clean" in ns else CFG["users"]
            for k, v in z.items():
                if k in CFG or k in ("dev_mode", "dev_on"):
                    CFG[k] = v
            schl = []
            if "appkey_create" in ns:
                with contextlib.redirect_stdout(io.StringIO()):
                    ok1, _e1, k1 = ns["appkey_create"]("Haus", "test")
                    ok2, _e2, k2 = ns["appkey_create"]("Kurz", "test", ns.get("SHORTCUT_SCOPE", "shortcut"))
                schl = [("schluessel", k1, "10.0.2.1"), ("kurzbefehl", k2, "10.0.2.2"), ("schluessel-falsch", "mwk_falsch", "10.0.2.3")]
            del LOG[:]
            time.time = lambda: UHR
            teile = []
            try:
                for idn, auth, ip in ids + [(a, ("key", k), ip) for a, k, ip in schl]:
                    for p in kpfade:
                        for m, d in [("GET", None)] + [("POST", x) for x in D_B]:
                            hd = {}
                            if auth and auth[0] == "key":
                                hd["Authorization"] = "Bearer " + str(auth[1])
                            elif auth:
                                hd["Authorization"] = "Basic " + base64.b64encode(("%s:%s" % auth).encode()).decode()
                            try:
                                with app.test_request_context(p, method=m, json=d, headers=hd, environ_base={"REMOTE_ADDR": ip}):
                                    r = app.preprocess_request()
                                    wer = "%s|%s" % (getattr(g, "user", "-"), getattr(g, "role", "-"))
                                    if r is None:
                                        out = "durch"
                                    else:
                                        rr = app.make_response(r)
                                        out = "%d %s %s" % (rr.status_code, sorted((k, v) for k, v in rr.headers.items() if k != "Content-Length"),
                                                            rr.get_data()[:400])
                            except Exception as e:
                                wer, out = "-", "E%s:%s" % (e.__class__.__name__, str(e)[:120])
                            wer = re.sub(r"🔑 .*?\|", "🔑|", wer)
                            teile.append("%s %s %s %s -> %s %s" % (idn, m, p, json.dumps(d), wer, out))
            finally:
                time.time = t_echt
            n_b += len(teile)
            s = "\n".join(teile) + "\n" + json.dumps(LOG, ensure_ascii=False)
            s = re.sub(r"mwk_[A-Za-z0-9_\-]+", "mwk_…", s).replace(H, "<HOME>")
            R["b|%s" % zname] = hashlib.sha256(s.encode("utf-8", "surrogatepass")).hexdigest()
            if os.environ.get("MW_ROLLEN_ROH"):
                ROH["b|%s" % zname] = s.split("\n")
    if os.environ.get("MW_ROLLEN_ROH"):
        json.dump(ROH, open(os.path.join(os.environ["MW_ROLLEN_ROH"], os.path.basename(path) + (gegen or "") + ".json"), "w"))
    hooks = ns.get("ROLE_HOOKS")
    json.dump({"datei": os.path.basename(path), "R": R, "laden_s": t_laden, "pfade": len(pfade), "regeln": len(regeln),
               "n_a": n_a, "n_b": n_b, "ausnahmen": ausnahmen[0],
               "zip": "/api/ki/ask" in str(ns.get("BLINKI_USER_POST", "")),      # aus einem …_PY-Literal (BLINKI_WEB_PY)
               "hooks": None if hooks is None else [getattr(f, "__name__", "?") for f in hooks],
               "hooks_ok": hooks is None or all(callable(f) and f.__code__.co_argcount == 5 for f in hooks)}, open(aus, "w"))
    shutil.rmtree(H, ignore_errors=True)


def kind_start(path, proben_datei, gegen=""):
    fd, aus = tempfile.mkstemp(suffix=".json", prefix="mw_rollen_")
    os.close(fd)
    cmd = [sys.executable, os.path.abspath(__file__), "--lauf", path, "--proben", proben_datei, "--aus", aus] + (["--gegen", gegen] if gegen else [])
    p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=dict(os.environ, PYTHONHASHSEED="0"))
    return p, path, aus, time.time()


def kind_ende(k):
    p, path, aus, t = k
    out, err = p.communicate(timeout=1800)
    if p.returncode != 0:
        print(out[-3000:], err[-3000:])
        raise SystemExit("FEHLER: %s liess sich nicht laden / rechnen" % os.path.basename(path))
    d = json.load(open(aus))
    os.remove(aus)
    d["zeit_s"] = time.time() - t
    return d


def ohne_zip(path, tmp):
    """eine Kopie der Programmdatei allein (ohne Zusatz-ZIP) - die Einträge / Hüllen in …_PY-Literalen fehlen dann"""
    d = os.path.join(tmp, os.path.basename(path)[:-3] + "_ohne_zip")
    os.makedirs(d)
    shutil.copy(path, d)
    return os.path.join(d, os.path.basename(path))


def vergleich(A, N, nur_gemeinsame=False):
    ks = set(A["R"]) & set(N["R"]) if nur_gemeinsame else set(A["R"]) | set(N["R"])
    return sorted(k for k in ks if A["R"].get(k) != N["R"].get(k))


def main(argv):
    if "--lauf" in argv:
        lauf(argv[argv.index("--lauf") + 1], argv[argv.index("--proben") + 1], argv[argv.index("--aus") + 1],
             argv[argv.index("--gegen") + 1] if "--gegen" in argv else "")
        return 0
    rot = []
    f, eintraege = aufbau_pruefen()
    print("Aufbau: role_allows nur in Teil 040, keine Hülle, Verbote ohne ZIP ausserhalb der Literale:", "OK" if not f else "ROT")
    print("  Einträge in ROLE_HOOKS (quelle/): %d, davon im …_PY-Literal %d" % (
        sum(len(v) for v in eintraege.values()), sum(v.count("literal") for v in eintraege.values())))
    for x in f:
        print("  " + x)
    rot += f
    neu = argv[argv.index("--nachher") + 1] if "--nachher" in argv else neuste()
    if not neu:
        print("keine gebaute Datei – zuerst python3 werkzeuge/bauen.py")
        return 1
    alt = argv[argv.index("--vorher") + 1] if "--vorher" in argv else None
    hinweis = ""
    if alt is None:
        ref = os.path.join(ROOT, REFERENZ)
        if not os.path.exists(ref):
            hinweis = "Vergleich übersprungen: %s nicht mehr im Repository" % REFERENZ
        elif _ver(neu) > VERGLEICH_BIS:
            hinweis = "Vergleich übersprungen: %s ist neuer als %s (Rechte dürfen sich mit Absicht ändern)" % (
                os.path.basename(neu), ".".join(map(str, VERGLEICH_BIS)))
        elif os.path.abspath(neu) == os.path.abspath(ref):
            hinweis = "Vergleich übersprungen: die neuste Datei ist die Referenz selbst"
        else:
            alt = ref
    tmp = tempfile.mkdtemp(prefix="mw_rollen_proben_")
    pd = os.path.join(tmp, "proben.json")
    json.dump(proben(), open(pd, "w"))
    try:
        laeufe = [("mit ZIP", neu, alt)] + ([("ohne ZIP", ohne_zip(neu, tmp), ohne_zip(alt, tmp))] if alt else [])
        ergebnisse = {}
        for art, n_, a_ in laeufe:
            kn = kind_start(n_, pd)                             # beide Dateien gleichzeitig (je ein Prozess)
            ka = kind_start(a_, pd) if a_ else None
            N = kind_ende(kn)
            ergebnisse[art] = N
            print("[%s] nachher %s: a) %d Aufrufe von role_allows (%d Adressen × %d Rollen × Methoden × Inhalte × Rechte × %d Zustände), "
                  "b) %d Anfragen durch die Wächter, %d Ausnahmen, %s Einträge in ROLE_HOOKS, %.0f s" % (
                      art, N["datei"], N["n_a"], N["pfade"], len(ROLLEN), len(proben()["zustaende_a"]), N["n_b"], N["ausnahmen"],
                      None if N["hooks"] is None else len(N["hooks"]), N["zeit_s"]))
            if N["hooks"] is None:
                rot.append("ROLE_HOOKS fehlt in %s" % N["datei"])
            elif not N["hooks_ok"]:
                rot.append("ein Eintrag in ROLE_HOOKS ist keine Funktion fn(role, path, method, d, perms)")
            if art == "mit ZIP" and not N["zip"]:
                rot.append("%s: Zusatz-ZIP nicht geladen (…_PY-Literale fehlen) – zuerst python3 werkzeuge/bauen.py" % N["datei"])
            if art == "ohne ZIP" and N["zip"]:
                rot.append("%s: «ohne ZIP» hat doch Teile aus der ZIP geladen" % N["datei"])
            if N["n_b"] == 0:
                rot.append("[%s] Teil b (Wächter der Webseite) lief nicht" % art)
            if a_:
                A = kind_ende(ka)
                print("[%s] vorher  %s: a) %d Aufrufe, b) %d Anfragen, %d Ausnahmen, %.0f s" % (art, A["datei"], A["n_a"], A["n_b"], A["ausnahmen"], A["zeit_s"]))
                if art == "mit ZIP" and not A["zip"]:
                    rot.append("%s: Zusatz-ZIP nicht geladen" % A["datei"])
                anders = vergleich(A, N)
                print("[%s] Vergleich: %d Gruppen, %d gleich, %d anders" % (art, len(N["R"]), len(N["R"]) - len(anders), len(anders)))
                for k in anders[:15]:
                    print("  ANDERS:", k)
                if anders or A["n_a"] != N["n_a"] or A["n_b"] != N["n_b"]:
                    rot.append("[%s] %d Gruppen nicht Byte für Byte gleich" % (art, len(anders)))
                if art == "mit ZIP":
                    ergebnisse["vorher"] = A
        # ---------------- Gegenprobe: muss rot werden
        if "vorher" in ergebnisse:
            N, A = ergebnisse["mit ZIP"], ergebnisse["vorher"]
            P_g = proben()                                      # leichter: nur Werk (a und b)
            P_g["zustaende_a"], P_g["zustaende_b"] = P_g["zustaende_a"][:1], P_g["zustaende_b"][:1]
            pg = os.path.join(tmp, "proben_gegen.json")
            json.dump(P_g, open(pg, "w"))
            ks = [kind_start(neu, pg, g_) for g_ in ("weg", "umkehren", "probe-innen", "probe-aussen")]
            ka = kind_start(alt, pg, "probe-aussen")
            G = [kind_ende(k) for k in ks]
            GA = kind_ende(ka)
            for name, g_, ref, soll in (("Eintrag 639zzzzzzzt_pi_claude weg", G[0], N, "anders"),
                                        ("Reihenfolge umgekehrt", G[1], N, "egal"),
                                        ("Prüf-Eintrag ganz innen statt aussen", G[2], GA, "anders"),
                                        ("Prüf-Eintrag ganz aussen (wie Hülle in der alten Datei)", G[3], GA, "gleich")):
                an = vergleich(ref, g_, nur_gemeinsame=True)
                if soll == "egal":
                    # die heutigen Einträge betreffen getrennte Adressen: umgekehrt bleibt das Ergebnis gleich - gemeldet, nicht rot
                    print("Gegenprobe %s: %d Gruppen anders (die heutigen Einträge überschneiden sich nicht; die Reihenfolge prüft "
                          "der Prüf-Eintrag innen / aussen)" % (name, len(an)))
                    continue
                gut = bool(an) if soll == "anders" else not an
                print("Gegenprobe %s: %d Gruppen anders – %s" % (name, len(an), "OK" if gut else "ROT"))
                if not gut:
                    rot.append("Gegenprobe «%s» erwartet %s, war %s" % (name, soll, "gleich" if not an else "anders"))
        if hinweis:
            print(hinweis)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("ROT: " + "; ".join(rot) if rot else "OK")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
