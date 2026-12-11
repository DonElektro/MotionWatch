#!/usr/bin/env python3
"""Textpaare gleich (Phase 2, P8d, 11.12.2026): die Auswahl-Paare der Text-Einstellungen (enum) über die Listen
TEXT_CHOICE_HOOKS / TEXT_CHOICE_FILTERS (Teil 030) statt über 17 Hüllen um `text_choice_pairs`.

Zwei Teile:
  1. Aufbau (immer): in quelle/ gibt es `def text_choice_pairs` nur noch in Teil 030 (auch nicht in `…_PY`-Literalen),
     keine Zuweisung `… = text_choice_pairs` (eine neue Hülle), kein `# wraps: text_choice_pairs` und kein
     `globals()["text_choice_pairs"] = …`; in der neusten gebauten Datei ist jeder Eintrag in TEXT_CHOICE_HOOKS eine Funktion
     fn(key) und jeder in TEXT_CHOICE_FILTERS eine Funktion fn(key, pairs).
  2. Vergleich vorher / nachher (Byte für Byte): die ältere Datei (vorher, noch mit Hüllen) und die neuste (nachher) werden
     je in einem eigenen Prozess geladen (mit ihrer Zusatz-ZIP, also auch mit den Hüllen in `…_PY`-Literalen; dazu je eine
     Kopie ohne ZIP). In vielen Zuständen – Werkseinstellungen, jeder Schlüssel, den die Auswahl liest, mit vielen Werten,
     «aktueller Wert nicht in der Liste» für alle enum-Schlüssel, Geräte vorhanden / nicht (Geekworm X1206, Zusatzkameras,
     Wegpunkte, Zonen, Tierart-Modelle, Klatschschalter, Lade-LED), Benutzer mit Rollen, gemischt nach Zufall mit festem
     Startwert – und in jeder Sprache de / en / fr / it / rm wird für JEDEN Schlüssel aus TEXT_SPECS (dazu ein paar
     unbekannte) `text_choice_pairs(key)` gerufen (Ergebnis oder Ausnahme) und `web_texts(lang)` (das Web-Schema mit
     choices / labels). Verglichen werden die Ergebnisse, die Protokollzeilen und jeder andere globale Wert, den der Aufruf
     ändert. Ab Werk gegen webcam_bewegung_4_74_0.py (letzte Fassung mit den Hüllen), solange die neuste Nummer höchstens
     VERGLEICH_BIS ist (danach darf sich eine Auswahl mit Absicht ändern – dann nur Teil 1, mit Hinweis).

  python3 werkzeuge/textpaare_gleich_test.py                       # Teil 1 + Vergleich ab Werk
  python3 werkzeuge/textpaare_gleich_test.py --vorher ALT.py [--nachher NEU.py] [--zufall 150]
  python3 werkzeuge/textpaare_gleich_test.py --lauf DATEI.py --proben p.json --aus x.json   # (intern: ein Prozess pro Datei)

Startet nichts (kein Fenster, keine Kamera, kein Server); Datenordner unter /tmp."""
import ast, contextlib, copy, glob, hashlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENZ = "webcam_bewegung_4_74_0.py"       # die letzte veröffentlichte Fassung mit den Hüllen um text_choice_pairs
VERGLEICH_BIS = (4, 75, 0)                   # neuere Nummern dürfen Auswahlen mit Absicht ändern: dann nur Teil 1
SPRACHEN = ("de", "en", "fr", "it", "rm")
UHR = 1797000000.0
GROSS_JS = 60000                             # globale Werte über so vielen Zeichen (Tabellen, Bilder) werden nicht verfolgt
WERTE = [True, False, None, 0, 1, -1, 5, 13, 99, "", "0", "1", "2", "3", "4", "5", "6", "7", "8", "12", "13", "16", "17", "20",
         "22", "23", "24", "27", "99", "x", "auto", "off", "on", "none", "dark", "alarm", "light_motion", "x12", "e", "ina", "status",
         "dim", "important", "high", "low", "usb:0", "Tor", "ä€😀", "x" * 200, [], {}, ["usb:1", "rtsp://k/1"], {"a": 1}]
IMMER = ("CFG", "WAYPOINTS", "ZONES", "UPS_X12", "TEXT_SPECS", "TEXTS")   # immer zurücksetzen, auch wenn gross
UNBEKANNT = ["gibt_es_nicht", "", "kopf_unbekannt", "tts_voice_xx"]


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
            if re.match(r"\s*def text_choice_pairs\(", line) and not name.startswith("030_"):
                fehler.append("%s:%d: neue Hülle um text_choice_pairs – bitte TEXT_CHOICE_HOOKS.append(fn) (Teil 030)" % (name, i))
            if re.match(r"\s*[\w.\[\]\"']+\s*=\s*text_choice_pairs\s*(#.*)?$", line):
                fehler.append("%s:%d: «… = text_choice_pairs» (Hülle) – bitte TEXT_CHOICE_HOOKS.append(fn)" % (name, i))
            if re.match(r"\s*#\s*wraps:\s*text_choice_pairs\b", line):
                fehler.append("%s:%d: «# wraps: text_choice_pairs» – bitte TEXT_CHOICE_HOOKS.append(fn)" % (name, i))
            if re.search(r"globals\(\)\s*\[\s*[\"']text_choice_pairs[\"']\s*\]\s*=", line):
                fehler.append("%s:%d: text_choice_pairs wird ersetzt – bitte TEXT_CHOICE_HOOKS.append(fn)" % (name, i))
    return fehler


# ---------------------------------------------------------------- Proben (im Elternprozess, für beide Dateien gleich)
def gelesene_schluessel():
    """jeder Text, der in text_choice_pairs, den Einträgen (_tcp_…, _tcf_…) oder den Funktionen, die sie rufen (zwei Stufen),
    vorkommt und wie ein Schlüssel aussieht - aus quelle/ (auch aus den …_PY-Literalen); im Kind bleiben nur Schlüssel von CFG"""
    fns = {}

    def sammle(tree):
        for nd in ast.walk(tree):
            if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fns.setdefault(nd.name, []).append(nd)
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
    stufe = {n for n in fns if n in ("text_choice_pairs", "_text_choice_pairs_030") or n.startswith(("_tcp_", "_tcf_"))}
    alle = set(stufe)
    for _ in range(2):
        neu = set()
        for n in stufe:
            for fd in fns.get(n, []):
                for x in ast.walk(fd):
                    if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in fns and x.func.id not in alle:
                        neu.add(x.func.id)
        alle |= neu
        stufe = neu
    keys = set()
    for n in alle:
        for fd in fns[n]:
            for x in ast.walk(fd):
                if isinstance(x, ast.Constant) and isinstance(x.value, str) and re.match(r"^[a-z][a-z0-9_]{1,40}$", x.value):
                    keys.add(x.value)
    return sorted(keys)


def proben(n_zufall):
    """[(name, zustand)] - zustand: {"cfg": {…}, "alle_enum": Wert oder fehlt, "x12": bool, "wp": [...], "zonen": [...],
    "modelle": [...]}"""
    rng = random.Random(20261211)
    keys = gelesene_schluessel()
    P = [("werk", {}),
         ("x1206-gesehen", {"x12": True}),
         ("x1206-gewaehlt", {"cfg": {"ups_model": "x12"}}),
         ("geraete-alle", {"x12": True, "cfg": {"extra_cams": ["usb:1", "rtsp://kamera/1"], "kopf_ov": "usb:1", "charge_led_on": True,
                                                  "charge_led_gpio": "13", "wind_gpio": "5", "clap_2": "none", "clap_3": "light", "clap_4": "none",
                                                  "blinki_clap": True, "cled_tap_clap": "3", "species_model": "fremd.onnx"},
                           "wp": [[10, 5, "Tor"], [20, 0, "Zelt"], [0, 0]], "modelle": ["dachs.onnx", "fuchs.onnx"],
                           "zonen": [{"name": "Velo", "mode": "alarm"}, {"name": "Ruhe", "mode": "ignore"}, {"name": "Velo", "mode": "watch"},
                                     {"name": "", "mode": "alarm"}, {"name": "Linie", "mode": "line"}]}),
         ("geraete-keine", {"x12": False, "cfg": {"extra_cams": [], "kopf_ov": "", "charge_led_on": False, "charge_led_gpio": "",
                                                    "wind_gpio": "", "species_model": ""}, "wp": [], "zonen": [], "modelle": []}),
         ("rollen", {"cfg": {"users": [{"name": "kind", "role": "kid"}, {"name": "f", "role": "family"}, {"name": "v", "role": "view"},
                                       {"name": "c", "role": "custom", "allow": ["live"]}], "role_default": "family"}}),
         ]
    # «der aktuelle Wert steht nicht in der Liste» für alle enum-Schlüssel auf einmal (im Kind gesetzt)
    for w in ("", "13", "16", "99", "x", "radio:pilatus", "old", None):
        P.append(("alle-enum-%r" % (w,), {"alle_enum": w}))
    # jeder gelesene Schlüssel einzeln mit mehreren Werten
    for k in keys:
        for i in sorted({0, 1, 2, 9} | set(rng.sample(range(len(WERTE)), 6))):
            P.append(("einzeln-%s-%d" % (k, i), {"cfg": {k: WERTE[i]}}))
    # gemischt nach Zufall (fester Startwert), auch mit Geräten
    for i in range(n_zufall):
        cfg = {k: rng.choice(WERTE) for k in rng.sample(keys, min(rng.choice((2, 4, 8, 16, 30)), len(keys)))}
        z = {"cfg": cfg, "x12": rng.random() < 0.3}
        if rng.random() < 0.3:
            z["wp"] = rng.choice(([], [[1, 2, "A"]], [[1, 2, "A"], [3, 4, "B"], [5, 6]]))
        if rng.random() < 0.3:
            z["zonen"] = rng.choice(([], [{"name": "Z", "mode": "alarm"}], [{"name": "P", "mode": "privacy"}, {"name": "Q"}]))
        if rng.random() < 0.2:
            z["modelle"] = rng.choice(([], ["a.onnx"], ["a.onnx", "b.onnx", "kaputt.txt"]))
        if rng.random() < 0.2:
            z["alle_enum"] = rng.choice(("", "13", "x"))
        P.append(("zufall-%d" % i, z))
    P.append(("am-schluss-nochmals-werk", {}))           # Rücksetzen zwischen den Proben vollständig?
    return P


# ---------------------------------------------------------------- ein Prozess: eine Datei laden, alle Proben rechnen
def _js(o):
    try:
        return json.dumps(o, sort_keys=True, ensure_ascii=False, default=lambda x: sorted(map(repr, x)) if isinstance(x, (set, frozenset))
                          else "<%s>" % type(x).__name__)
    except (TypeError, ValueError):
        return re.sub(r" at 0x[0-9a-f]+", "", repr(o))


def lauf(path, proben_datei, aus):
    H = tempfile.mkdtemp(prefix="mw_textpaare_")
    os.environ["MOTIONWATCH_HOME"] = H
    ns = {"__name__": "mw_textpaare", "__file__": os.path.abspath(path)}
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
    t_laden = time.time() - t0
    LOG = []
    ns["log_event"] = lambda kind, text, *a, **k: LOG.append([kind, str(text)])
    P = json.load(open(proben_datei))
    namen = sorted(k for k, v in ns.items() if re.match(r"^_?[A-Z][A-Z0-9_]*$", k) and isinstance(v, (dict, list, set)))
    start, start_js = {}, {}
    for k in namen:
        try:
            j = _js(ns[k])
            if len(j) > GROSS_JS and k not in IMMER:
                continue
            start[k] = copy.deepcopy(ns[k]); start_js[k] = j
        except Exception:
            pass
    namen = sorted(start)
    CFG, SPECS = ns["CFG"], ns["TEXT_SPECS"]
    alle_keys = sorted(SPECS) + UNBEKANNT
    enum_keys = sorted(k for k, (kind, _e) in SPECS.items() if kind == "enum")
    try:
        sdir = ns["species_dir"]()
    except Exception:
        sdir = None

    def zurueck(geaendert):
        for k in geaendert:
            v, n = ns[k], copy.deepcopy(start[k])
            if isinstance(v, dict):
                v.clear(); v.update(n)
            elif isinstance(v, list):
                v[:] = n
            else:
                v.clear(); v.update(n)
        if sdir and os.path.isdir(sdir):
            for f in os.listdir(sdir):
                os.remove(os.path.join(sdir, f))

    R, ROH = {}, {}
    ausnahmen = 0
    for name, z in P:
        zurueck([])
        if "alle_enum" in z:
            for k in enum_keys:
                CFG[k] = z["alle_enum"]
        for k, v in (z.get("cfg") or {}).items():
            if k in CFG or k in ("users", "role_default"):
                CFG[k] = v
        if "x12" in z and "UPS_X12" in ns:
            ns["UPS_X12"]["seen"] = bool(z["x12"]); ns["UPS_X12"]["probed"] = True
        if "wp" in z and "WAYPOINTS" in ns:
            ns["WAYPOINTS"][:] = z["wp"]
        if "zonen" in z and "ZONES" in ns:
            ns["ZONES"][:] = z["zonen"]
        if z.get("modelle") and sdir:
            os.makedirs(sdir, exist_ok=True)
            for m in z["modelle"]:
                open(os.path.join(sdir, m), "w").write("x")
        t_echt = time.time
        time.time = lambda: UHR
        random.seed(name)
        out = io.StringIO()
        erg = {}
        del LOG[:]
        try:
            with contextlib.redirect_stdout(out):
                for L in SPRACHEN:
                    CFG["lang"] = L
                    for k in alle_keys:
                        try:
                            erg["%s|%s" % (L, k)] = ["ok", ns["text_choice_pairs"](k)]
                        except Exception as e:
                            ausnahmen += 1
                            erg["%s|%s" % (L, k)] = ["fehler", "%s: %s" % (e.__class__.__name__, str(e)[:300])]
                    try:
                        erg["%s|web_texts" % L] = ["ok", ns["web_texts"](L)]
                    except Exception as e:
                        erg["%s|web_texts" % L] = ["fehler", "%s: %s" % (e.__class__.__name__, str(e)[:300])]
        finally:
            time.time = t_echt
        jetzt = {k: _js(ns[k]) for k in namen}
        geaendert = {k: j for k, j in jetzt.items() if j != start_js[k]}
        andere = {k: j for k, j in geaendert.items() if k not in ("CFG", "WAYPOINTS", "ZONES", "UPS_X12")}
        s = _js({"erg": erg, "log": LOG, "andere": andere, "print": out.getvalue()}).replace(H, "<HOME>")
        R[name] = hashlib.sha256(s.encode("utf-8", "surrogatepass")).hexdigest()
        if os.environ.get("MW_TEXTPAARE_ROH"):           # Fehlersuche: jedes Ergebnis als Datei
            os.makedirs(os.environ["MW_TEXTPAARE_ROH"], exist_ok=True)
            open(os.path.join(os.environ["MW_TEXTPAARE_ROH"], re.sub(r"[^\w.-]", "_", name)[:80] + ".json"), "w").write(s)
        zurueck(set(geaendert) | (set(IMMER) & set(start)))
    hooks, filt = ns.get("TEXT_CHOICE_HOOKS"), ns.get("TEXT_CHOICE_FILTERS")
    json.dump({"datei": os.path.basename(path), "R": R, "laden_s": t_laden, "namen": len(namen), "schluessel": len(alle_keys),
               "enum": len(enum_keys), "ausnahmen": ausnahmen,
               "zip": "charge_led_gpio" in SPECS,               # ein Schlüssel aus einem …_PY-Literal (X1206_PY, 639zzzzu)
               "hooks": None if hooks is None else len(hooks), "filter": None if filt is None else len(filt),
               "hooks_ok": hooks is None or all(callable(f) and f.__code__.co_argcount == 1 for f in hooks),
               "filter_ok": filt is None or all(callable(f) and f.__code__.co_argcount == 2 for f in filt)}, open(aus, "w"))
    shutil.rmtree(H, ignore_errors=True)


def kind_start(path, proben_datei):
    fd, aus = tempfile.mkstemp(suffix=".json", prefix="mw_textpaare_")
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


def ohne_zip(path, tmp):
    """eine Kopie der Programmdatei allein (ohne Zusatz-ZIP) - die Hüllen / Einträge in …_PY-Literalen fehlen dann"""
    d = os.path.join(tmp, os.path.basename(path)[:-3])
    os.makedirs(d)
    shutil.copy(path, d)
    return os.path.join(d, os.path.basename(path))


def main(argv):
    if "--lauf" in argv:
        lauf(argv[argv.index("--lauf") + 1], argv[argv.index("--proben") + 1], argv[argv.index("--aus") + 1])
        return 0
    rot = []
    f = aufbau_pruefen()
    print("Aufbau: text_choice_pairs nur in Teil 030, keine Hülle:", "OK" if not f else "ROT")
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
            hinweis = "Vergleich übersprungen: %s ist neuer als %s (Auswahlen dürfen sich mit Absicht ändern)" % (
                os.path.basename(neu), ".".join(map(str, VERGLEICH_BIS)))
        elif os.path.abspath(neu) == os.path.abspath(ref):
            hinweis = "Vergleich übersprungen: die neuste Datei ist die Referenz selbst"
        else:
            alt = ref
    n_zufall = int(argv[argv.index("--zufall") + 1]) if "--zufall" in argv else 150
    P = proben(n_zufall) if alt else [("werk", {})]
    tmp = tempfile.mkdtemp(prefix="mw_textpaare_proben_")
    pd = os.path.join(tmp, "proben.json")
    json.dump(P, open(pd, "w"))
    try:
        laeufe = [("mit ZIP", neu, alt)]
        if alt:
            P_klein = [p for p in P if not p[0].startswith(("zufall-", "einzeln-"))] + [p for p in P if p[0].startswith("zufall-")][:20]
            pk = os.path.join(tmp, "proben_klein.json")
            json.dump(P_klein, open(pk, "w"))
            laeufe.append(("ohne ZIP", ohne_zip(neu, tmp), ohne_zip(alt, tmp)))
        for art, n_, a_ in laeufe:
            pf = pd if art == "mit ZIP" else pk
            Pn = P if art == "mit ZIP" else P_klein
            kn = kind_start(n_, pf)                         # beide Dateien gleichzeitig (je ein Prozess)
            ka = kind_start(a_, pf) if a_ else None
            N = kind_ende(kn)
            print("[%s] nachher %s: %d Zustände × %d Sprachen × %d Schlüssel (%d enum) + web_texts, %s Einträge in TEXT_CHOICE_HOOKS, "
                  "%s in TEXT_CHOICE_FILTERS, %d Ausnahmen, %d globale Werte beobachtet, %.0f s" % (
                      art, N["datei"], len(N["R"]), len(SPRACHEN), N["schluessel"], N["enum"], N["hooks"], N["filter"], N["ausnahmen"],
                      N["namen"], N["zeit_s"]))
            if N["hooks"] is None or N["filter"] is None:
                rot.append("TEXT_CHOICE_HOOKS / TEXT_CHOICE_FILTERS fehlt in %s" % N["datei"])
            elif not (N["hooks_ok"] and N["filter_ok"]):
                rot.append("ein Eintrag in TEXT_CHOICE_HOOKS ist keine Funktion fn(key) oder in TEXT_CHOICE_FILTERS keine fn(key, pairs)")
            if art == "mit ZIP" and not N["zip"]:
                rot.append("%s: Zusatz-ZIP nicht geladen (…_PY-Literale fehlen) – zuerst python3 werkzeuge/bauen.py" % N["datei"])
            if art == "ohne ZIP" and N["zip"]:
                rot.append("%s: «ohne ZIP» hat doch Teile aus der ZIP geladen" % N["datei"])
            if a_:
                A = kind_ende(ka)
                print("[%s] vorher  %s: %d Zustände, %d Ausnahmen, %.0f s" % (art, A["datei"], len(A["R"]), A["ausnahmen"], A["zeit_s"]))
                if art == "mit ZIP" and not A["zip"]:
                    rot.append("%s: Zusatz-ZIP nicht geladen" % A["datei"])
                anders = [k for k, _z in Pn if A["R"].get(k) != N["R"].get(k)]
                r = N["R"]
                if r.get("werk") != r.get("am-schluss-nochmals-werk"):
                    rot.append("[%s] Rücksetzen zwischen den Proben unvollständig (Werk am Anfang / Schluss verschieden)" % art)
                print("[%s] Vergleich: %d Zustände, %d gleich, %d anders" % (art, len(Pn), len(Pn) - len(anders), len(anders)))
                for k in anders[:15]:
                    print("  ANDERS:", k)
                if anders:
                    rot.append("[%s] %d Zustände nicht Byte für Byte gleich" % (art, len(anders)))
        if hinweis:
            print(hinweis)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("ROT: " + "; ".join(rot) if rot else "OK")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
