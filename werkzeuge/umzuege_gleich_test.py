#!/usr/bin/env python3
"""Umzüge gleich (Phase 2, P8c, 11.12.2026): die Umzüge alter Einstellungen über die Liste CFG_MIGRATIONS statt über
9 Hüllen um `_settings_migrations` (Teil 040).

Zwei Teile:
  1. Aufbau (immer): in quelle/ gibt es `def _settings_migrations` nur noch in Teil 040 (auch nicht in `…_PY`-Literalen),
     keine Zuweisung `… = _settings_migrations` (eine neue Hülle) und kein `# wraps: _settings_migrations`; in der neusten
     gebauten Datei ist jeder Eintrag in CFG_MIGRATIONS eine Funktion fn(cfg_in).
  2. Vergleich vorher / nachher (Byte für Byte): viele alte Einstellungsdateien (leer, keine Datei, kaputt mit / ohne
     Sicherung, kein dict, sehr alte Schlüssel aus der Geschichte – auch die Werkseinstellungen der Brücke 3.0.2 –,
     jeder Schlüssel, den ein Umzug liest, mit vielen Werten, gemischt nach Zufall mit festem Startwert, Benutzer / Rollen,
     Relais, Wegpunkte, Zeitpläne, Zonen) laufen durch `load_settings()` der älteren Datei (vorher, noch mit Hüllen) und
     der neusten (nachher), jede in eigenem Prozess. Verglichen werden: die gespeicherten Einstellungen (settings_data, ohne
     Uhrzeit), der Zustand «settings_…», jede Protokollzeile in Reihenfolge, wie oft gespeichert wurde, eine Ausnahme und
     jeder andere globale Wert, den das Laden ändert. Ab Werk gegen webcam_bewegung_4_73_0.py (letzte Fassung mit den
     Hüllen), solange die neuste Nummer höchstens VERGLEICH_BIS ist (danach dürfen Umzüge mit Absicht dazukommen – dann nur
     Teil 1, mit Hinweis).

  python3 werkzeuge/umzuege_gleich_test.py                        # Teil 1 + Vergleich ab Werk
  python3 werkzeuge/umzuege_gleich_test.py --vorher ALT.py [--nachher NEU.py] [--zufall 400]
  python3 werkzeuge/umzuege_gleich_test.py --lauf DATEI.py --proben p.json --aus x.json    # (intern: ein Prozess pro Datei)

Startet nichts (kein Fenster, keine Kamera, kein Server); Einstellungen in einem eigenen Ordner unter /tmp."""
import ast, contextlib, copy, glob, hashlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENZ = "webcam_bewegung_4_73_0.py"       # die letzte veröffentlichte Fassung mit den Hüllen um _settings_migrations
BRUECKE = "webcam_bewegung_3_0_2.py"         # Werkseinstellungen einer alten Fassung als «alte Datei»
VERGLEICH_BIS = (4, 74, 0)
UHR = 1797000000.0                           # feste Uhr während load_settings (time.time)
GROSS_JS = 60000                             # globale Werte über so vielen Zeichen (Tabellen, Bilder) werden nicht verfolgt
WERTE_PRO_SCHLUESSEL = 10                    # «einzeln»: so viele Werte pro Schlüssel (fest ausgewählt, immer True / False / None / "")                   # neuere Nummern dürfen Umzüge mit Absicht ändern: dann nur Teil 1
WERTE = [True, False, None, 0, 1, -1, 0.1, 0.01, 1.0, 1.15, 5, 60, 600, 1e9, "", "on", "off", "auto", "dev", "dark", "0x40", "0x41",
         "0x42", "0x44", "6", "13", "16", "22", "60", "pin_arm_only", "x" * 300, "ä€😀", [], {}, ["x"], [1, 2], {"a": 1}, float("nan")]


def _ver(path):
    m = re.search(r"webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$", path)
    return tuple(int(x) for x in m.groups()) if m else (0, 0, 0)


def neuste():
    fs = [f for f in glob.glob(os.path.join(ROOT, "webcam_bewegung_*_*_*.py")) if re.search(r"_\d+_\d+_\d+\.py$", f)]
    return max(fs, key=_ver) if fs else None


# ---------------------------------------------------------------- Teil 1: Aufbau aus quelle/
def aufbau_pruefen():
    fehler = []
    for f in sorted(glob.glob(os.path.join(ROOT, "quelle", "*.py"))):
        name = os.path.basename(f)
        for i, line in enumerate(open(f, encoding="utf-8").read().split("\n"), 1):
            if re.match(r"\s*def _settings_migrations\(", line) and not name.startswith("040_"):
                fehler.append("%s:%d: neue Hülle um _settings_migrations – bitte CFG_MIGRATIONS.append(fn) (Teil 040)" % (name, i))
            if re.match(r"\s*[\w.\[\]\"']+\s*=\s*_settings_migrations\s*(#.*)?$", line):
                fehler.append("%s:%d: «… = _settings_migrations» (Hülle) – bitte CFG_MIGRATIONS.append(fn)" % (name, i))
            if re.match(r"\s*#\s*wraps:\s*_settings_migrations\b", line):
                fehler.append("%s:%d: «# wraps: _settings_migrations» – bitte CFG_MIGRATIONS.append(fn)" % (name, i))
            if re.search(r"globals\(\)\s*\[\s*[\"']_settings_migrations[\"']\s*\]\s*=", line):
                fehler.append("%s:%d: _settings_migrations wird ersetzt – bitte CFG_MIGRATIONS.append(fn)" % (name, i))
    return fehler


# ---------------------------------------------------------------- Proben (im Elternprozess, für beide Dateien gleich)
def umzugs_schluessel():
    """jeder Text, der in einer Umzugs-Funktion vorkommt und wie ein Schlüssel aussieht (…_migrate, …_mig, die Hüllen / Einträge,
    apply_settings, load_settings) - aus quelle/ (auch aus den …_PY-Literalen)"""
    keys = set()

    def sammle(tree):
        for nd in ast.walk(tree):
            if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                    re.search(r"migrat|_mig$|^_um_|^_cm_|^apply_settings$|^load_settings$|^relay1_|^ansicht_", nd.name)):
                for x in ast.walk(nd):
                    if isinstance(x, ast.Constant) and isinstance(x.value, str) and re.match(r"^[a-z][a-z0-9_]{1,40}$", x.value):
                        keys.add(x.value)
            if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name) \
                    and nd.targets[0].id.endswith("_PY") and isinstance(nd.value, ast.Constant) and isinstance(nd.value.value, str):
                try:
                    sammle(ast.parse(nd.value.value))
                except SyntaxError:
                    pass
    for f in sorted(glob.glob(os.path.join(ROOT, "quelle", "*.py"))):
        try:
            sammle(ast.parse(open(f, encoding="utf-8").read()))
        except SyntaxError:
            pass
    return sorted(keys)


def bruecke_cfg():
    """die Werkseinstellungen der Brücke 3.0.2 (eine sehr alte Fassung) - eigener Prozess; None wenn sie fehlt"""
    p = os.path.join(ROOT, BRUECKE)
    if not os.path.exists(p):
        return None
    fd, aus = tempfile.mkstemp(suffix=".json", prefix="mw_umzug_alt_")
    os.close(fd)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--alt", p, "--aus", aus], cwd=ROOT, capture_output=True, text=True,
                       timeout=600, env=dict(os.environ, PYTHONHASHSEED="0"))
    try:
        d = json.load(open(aus)) if r.returncode == 0 else None
    finally:
        os.remove(aus)
    if d is None:
        print("  Hinweis: Werkseinstellungen von %s nicht lesbar (%s)" % (BRUECKE, (r.stderr or r.stdout)[-300:].strip()))
    return d


def alt_dump(path, aus):
    H = tempfile.mkdtemp(prefix="mw_umzug_alt_")
    os.environ["MOTIONWATCH_HOME"] = H
    ns = {"__name__": "mw_umzug_alt", "__file__": os.path.abspath(path)}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
        d = ns["settings_data"]()
    d.pop("saved", None)
    json.dump(d, open(aus, "w"), default=lambda o: None)
    shutil.rmtree(H, ignore_errors=True)


def proben(n_zufall):
    """[(name, art, inhalt)] - art: «json» (Datei mit diesem Inhalt), «roh» (Text), «keine» (keine Datei),
    «kaputt+sicherung» (kaputte Datei, Inhalt als Sicherung)"""
    rng = random.Random(20261211)
    keys = umzugs_schluessel()
    P = [("keine-datei", "keine", None), ("leer", "roh", ""), ("leeres-objekt", "json", {}), ("cfg-leer", "json", {"cfg": {}}),
         ("cfg-liste", "json", {"cfg": []}), ("liste", "json", []), ("zahl", "json", 5), ("null", "json", None), ("text", "roh", "kaputt{"),
         ("kaputt-ohne-sicherung", "roh", "{\"cfg\": {"), ("kaputt+sicherung", "kaputt+sicherung", {"cfg": {"tts_speed": 1.0}}),
         ("nur-wegpunkte-alt", "json", {"cfg": {}, "waypoints": [10, 20.5, True, "x", [1, 2], [1, 2, "Tor"], [1, 2, "Tor", 0], [None]]}),
         ("relais-1.2.2", "json", {"cfg": {"relay_on_person": False, "relay_hold": 30}}),
         ("relais-1.2.2-an", "json", {"cfg": {"relay_on_person": True, "relay_hold": "x"}}),
         ("relais-werk", "json", {"cfg": {"setup_done": True}, "relays": [{"name": "Relay 1", "gpio": 22, "mode": "auto", "on": "person", "hold": 5.0}]}),
         ("relais-kaputt", "json", {"cfg": {}, "relays": [None, {"gpio": "x"}, 5]}),
         ("zeitplaene-zonen", "json", {"cfg": {}, "schedules": [{"name": "N", "enabled": True, "days": [0, 1], "start": "22:00", "end": "06:00",
                                                               "actions": {"armed": True}}, None, {}], "zones": [{"id": "z", "points": [[0, 0], [1, 0], [1, 1]]}, 5]}),
         ("benutzer", "json", {"cfg": {"users": [{"name": "kind", "role": "kid", "pw": "x"}, {"name": "f", "role": "family"}, {"name": "v", "role": "view"},
                                                 {"name": "c", "role": "custom", "allow": ["live"]}, None, "x", {"role": "admin"}],
                                       "ui_ansicht": {"kind": {"live": {"o": ["a"]}}, "x": 5}, "ui_ansicht_mig": False, "ui_start_groups": True}}),
         ]
    # jeder Schlüssel eines Umzugs einzeln mit jedem Wert (und: der Schlüssel fehlt, alles andere ist da)
    for k in keys:
        idx = [0, 1, 2, 14] + sorted(rng.sample(range(len(WERTE)), WERTE_PRO_SCHLUESSEL))
        for i in sorted(set(idx)):
            P.append(("einzeln-%s-%d" % (k, i), "json", {"cfg": {k: WERTE[i]}}))
    # alles auf einmal mit den «alten» Werten
    alt = {"btn_pin_rule": "pin_arm_only", "protect_pin": "1234", "update_fast": True, "update_install": True, "solar_on": False,
           "solar_addr": "0x41", "pca_address": "0x41", "solar_shunt": 0.1, "tts_speed": 1.0, "zf_hourly": True, "light_ir_auto": "dark",
           "relay_on_person": True}
    P.append(("alles-alt", "json", {"cfg": dict(alt)}))
    P.append(("alles-alt-ohne-merker", "json", {"cfg": dict(alt, names_v=0, setup_done=False)}))
    br = bruecke_cfg()
    if br:
        P.append(("bruecke-3.0.2-werk", "json", br))
        c = dict(br.get("cfg") or {})
        P.append(("bruecke-3.0.2-alt", "json", dict(br, cfg=dict(c, **alt))))
        for k in sorted(c)[:: max(1, len(c) // 40)]:
            P.append(("bruecke-ohne-%s" % k, "json", dict(br, cfg={x: y for x, y in c.items() if x != k})))
    # gemischt nach Zufall (fester Startwert)
    pool = keys + (sorted((br or {}).get("cfg") or {}) if br else [])
    for i in range(n_zufall):
        n = rng.choice((1, 2, 3, 5, 8, 13, 30))
        cfg = {}
        for k in rng.sample(pool, min(n, len(pool))):
            cfg[k] = rng.choice(WERTE + [((br or {}).get("cfg") or {}).get(k)])
        d = {"cfg": cfg}
        if rng.random() < 0.3:
            d["relays"] = rng.choice(([], [{"name": "R", "gpio": 22, "mode": "auto", "on": "person", "hold": 5.0}], None, "x"))
        if rng.random() < 0.2:
            d["waypoints"] = rng.choice(([10, 20], [[1, 2]], "x", [None]))
        P.append(("zufall-%d" % i, "json", d))
    P.append(("am-schluss-nochmals-leer", "json", {"cfg": {}}))        # Rücksetzen zwischen den Proben vollständig?
    P.append(("am-schluss-nochmals-alles-alt", "json", {"cfg": dict(alt)}))
    return P


# ---------------------------------------------------------------- ein Prozess: eine Datei laden, alle Proben laden
def _js(o):
    try:
        return json.dumps(o, sort_keys=True, ensure_ascii=False, default=lambda x: sorted(map(repr, x)) if isinstance(x, (set, frozenset))
                          else "<%s>" % type(x).__name__)
    except (TypeError, ValueError):                       # Schlüssel als Tupel …: dann der Text (ohne Speicher-Adressen)
        return re.sub(r" at 0x[0-9a-f]+", "", repr(o))


def lauf(path, proben_datei, aus):
    H = tempfile.mkdtemp(prefix="mw_umzug_")
    os.environ["MOTIONWATCH_HOME"] = H
    ns = {"__name__": "mw_umzug", "__file__": os.path.abspath(path)}
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
    t_laden = time.time() - t0
    LOG, SAVES = [], []
    ns["log_event"] = lambda kind, text, *a, **k: LOG.append([kind, str(text)])
    ns["save_settings"] = lambda *a, **k: SAVES.append("save")
    ns["save_settings_now"] = lambda *a, **k: SAVES.append("now")
    P = json.load(open(proben_datei))
    # alle globalen dict / list / set mit Namen in Grossbuchstaben: Stand vorher, zum Zurücksetzen und um Änderungen zu sehen
    namen = sorted(k for k, v in ns.items() if re.match(r"^_?[A-Z][A-Z0-9_]*$", k) and isinstance(v, (dict, list, set)))
    start, start_js = {}, {}
    for k in namen:
        try:
            j = _js(ns[k])
            if len(j) > GROSS_JS:                  # Tabellen, Bilder, Übersetzungen: ändert kein Umzug - nicht jedes Mal vergleichen
                continue
            start[k] = copy.deepcopy(ns[k]); start_js[k] = j
        except Exception:
            pass                                   # Sperren, Threads …: nicht kopierbar - zählt nicht mit
    namen = sorted(start)
    SF, DD = ns["SETTINGS_FILE"], ns["DATA_DIR"]
    BACKUP = os.path.join(DD, "motionwatch_settings.backup.json")

    def zurueck(geaendert):
        for k in geaendert:
            v, n = ns[k], copy.deepcopy(start[k])
            if isinstance(v, dict):
                v.clear(); v.update(n)
            elif isinstance(v, list):
                v[:] = n
            else:
                v.clear(); v.update(n)
        for f in glob.glob(os.path.join(DD, "motionwatch_settings*")):
            os.remove(f)

    def norm(s):
        s = s.replace(H, "<HOME>")
        return re.sub(r"\.bad-\d{8}-\d{6}", ".bad-<ZEIT>", s)

    R = {}
    zurueck([])
    for name, art, inhalt in P:
        if art == "json":
            open(SF, "w").write(json.dumps(inhalt))
        elif art == "roh":
            open(SF, "w").write(inhalt)
        elif art == "kaputt+sicherung":
            open(SF, "w").write("{kaputt"); open(BACKUP, "w").write(json.dumps(inhalt))
        del LOG[:], SAVES[:]
        fehler = None
        out = io.StringIO()
        # Uhr und Zufall fest (Modus seit …, neue Zonen-Kennung): sonst wäre schon dieselbe Datei zweimal verschieden
        import uuid
        t_echt, u_echt = time.time, uuid.uuid4
        rz = random.Random(name)
        time.time = lambda: UHR
        uuid.uuid4 = lambda: uuid.UUID(int=rz.getrandbits(128), version=4)
        random.seed(name)
        try:
            with contextlib.redirect_stdout(out):
                ns["load_settings"]()
        except Exception as e:
            fehler = "%s: %s" % (e.__class__.__name__, str(e)[:300])
        finally:
            time.time, uuid.uuid4 = t_echt, u_echt
        sd = ns["settings_data"](); sd.pop("saved", None)
        jetzt = {k: _js(ns[k]) for k in namen}
        geaendert = {k: j for k, j in jetzt.items() if j != start_js[k]}
        andere = {k: j for k, j in geaendert.items() if k not in ("CFG", "STATE", "WAYPOINTS", "RELAYS", "SCHEDULES", "ZONES", "SCHED")}
        st = {k: v for k, v in ns["STATE"].items() if k.startswith("settings_")}
        erg = norm(_js({"daten": sd, "state": st, "log": LOG, "saves": SAVES, "fehler": fehler, "andere": andere,
                        "print": out.getvalue()}))
        R[name] = hashlib.sha256(erg.encode("utf-8", "surrogatepass")).hexdigest()
        if os.environ.get("MW_UMZUG_ROH"):                # Fehlersuche: jedes Ergebnis als Datei
            os.makedirs(os.environ["MW_UMZUG_ROH"], exist_ok=True)
            open(os.path.join(os.environ["MW_UMZUG_ROH"], re.sub(r"[^\w.-]", "_", name)[:80] + ".json"), "w").write(erg)
        zurueck(geaendert)
    liste = ns.get("CFG_MIGRATIONS")
    json.dump({"datei": os.path.basename(path), "R": R, "laden_s": t_laden, "namen": len(namen),
               "eintraege": None if liste is None else len(liste),
               "eintraege_ok": liste is None or all(callable(f) and f.__code__.co_argcount == 1 for f in liste)}, open(aus, "w"))
    shutil.rmtree(H, ignore_errors=True)


def kind_start(path, proben_datei):
    fd, aus = tempfile.mkstemp(suffix=".json", prefix="mw_umzug_")
    os.close(fd)
    cmd = [sys.executable, os.path.abspath(__file__), "--lauf", path, "--proben", proben_datei, "--aus", aus]
    p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=dict(os.environ, PYTHONHASHSEED="0"))
    return p, path, aus, time.time()


def kind_ende(k):
    p, path, aus, t = k
    out, err = p.communicate(timeout=1800)
    if p.returncode != 0:
        print(out[-3000:], err[-3000:])
        raise SystemExit("FEHLER: %s liess sich nicht laden" % os.path.basename(path))
    d = json.load(open(aus))
    os.remove(aus)
    d["zeit_s"] = time.time() - t
    return d


def main(argv):
    if "--lauf" in argv:
        lauf(argv[argv.index("--lauf") + 1], argv[argv.index("--proben") + 1], argv[argv.index("--aus") + 1])
        return 0
    if "--alt" in argv:
        alt_dump(argv[argv.index("--alt") + 1], argv[argv.index("--aus") + 1])
        return 0
    rot = []
    f = aufbau_pruefen()
    print("Aufbau: _settings_migrations nur in Teil 040, keine Hülle:", "OK" if not f else "ROT")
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
            hinweis = "Vergleich übersprungen: %s ist neuer als %s (Umzüge dürfen sich mit Absicht ändern)" % (
                os.path.basename(neu), ".".join(map(str, VERGLEICH_BIS)))
        elif os.path.abspath(neu) == os.path.abspath(ref):
            hinweis = "Vergleich übersprungen: die neuste Datei ist die Referenz selbst"
        else:
            alt = ref
    n_zufall = int(argv[argv.index("--zufall") + 1]) if "--zufall" in argv else 400
    P = proben(n_zufall) if alt else [("leer", "json", {"cfg": {}}), ("keine-datei", "keine", None)]
    fd, pd = tempfile.mkstemp(suffix=".json", prefix="mw_umzug_proben_")
    os.close(fd)
    json.dump(P, open(pd, "w"))
    try:
        kn = kind_start(neu, pd)                            # beide Dateien gleichzeitig (je ein Prozess)
        ka = kind_start(alt, pd) if alt else None
        N = kind_ende(kn)
        print("nachher %s: %d Proben, %s Einträge in CFG_MIGRATIONS, %d globale Werte beobachtet, %.0f s" % (
            N["datei"], len(N["R"]), N["eintraege"], N["namen"], N["zeit_s"]))
        if N["eintraege"] is None:
            rot.append("CFG_MIGRATIONS fehlt in %s" % N["datei"])
        elif not N["eintraege_ok"]:
            rot.append("ein Eintrag in CFG_MIGRATIONS ist keine Funktion fn(cfg_in)")
        if alt:
            A = kind_ende(ka)
            print("vorher  %s: %d Proben, %.0f s" % (A["datei"], len(A["R"]), A["zeit_s"]))
            anders = [k for k, _a, _i in P if A["R"].get(k) != N["R"].get(k)]
            r = N["R"]
            if r.get("cfg-leer") != r.get("am-schluss-nochmals-leer") or r.get("alles-alt") != r.get("am-schluss-nochmals-alles-alt"):
                rot.append("Rücksetzen zwischen den Proben unvollständig (gleiche Probe am Anfang / Schluss verschieden)")
            print("Vergleich: %d Proben, %d gleich, %d anders" % (len(P), len(P) - len(anders), len(anders)))
            for k in anders[:15]:
                print("  ANDERS:", k)
            if anders:
                rot.append("%d Proben nicht Byte für Byte gleich" % len(anders))
        elif hinweis:
            print(hinweis)
    finally:
        os.remove(pd)
    print("ROT: " + "; ".join(rot) if rot else "OK")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
