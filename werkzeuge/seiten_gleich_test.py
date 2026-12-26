#!/usr/bin/env python3
"""Seiten gleich (Phase 2, P8b, 11.12.2026): render_page über die Liste PAGE_FILTERS statt über ~40 Hüllen.

Zwei Teile:
  1. Aufbau (immer): in quelle/ gibt es `def render_page` nur noch in Teil 510 (auch nicht in `…_PY`-Literalen), keine
     Zuweisung `… = render_page` (eine neue Hülle); jeder Eintrag in PAGE_FILTERS ist eine Funktion fn(html, active, page).
     Alle Seiten-Vorlagen × alle Varianten lassen sich ohne Fehler bauen, zweimal hintereinander gleich.
  2. Vergleich vorher / nachher (Byte für Byte): dieselben Seiten × Varianten mit einer älteren gebauten Datei (vorher, noch
     mit Hüllen) und der neusten (nachher). Ab Werk gegen webcam_bewegung_4_70_1.py, solange die neuste Nummer höchstens
     VERGLEICH_BIS ist (danach ändern neue Versionen Seiten mit Absicht – dann nur Teil 1, mit Hinweis).

  python3 werkzeuge/seiten_gleich_test.py                       # Teil 1 + Vergleich ab Werk
  python3 werkzeuge/seiten_gleich_test.py --vorher ALT.py [--nachher NEU.py] [--schnell | --gross]
      --schnell: nur Administrator / Deutsch (alle Vorlagen × alle «active»); --gross: jede Variante mit allen Vorlagen ×
      live / more / settings / guest / eigenes «active» (rund 11'700 Aufrufe, ~10 Min. pro Datei)
  python3 werkzeuge/seiten_gleich_test.py --lauf DATEI.py --aus x.json    # (intern: ein Prozess pro Datei)

Gemessen wird auch die Zeit pro render_page (Mittel über alle Aufrufe; Zwischenspeicher gehört nicht dazu).
Startet nichts (kein Fenster, keine Kamera, kein Server); Einstellungen in einem eigenen Ordner unter /tmp."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENZ = "webcam_bewegung_4_70_1.py"       # die letzte veröffentlichte Fassung mit den Hüllen
VERGLEICH_BIS = (4, 73, 0)                   # neuere Nummern dürfen Seiten mit Absicht ändern: dann nur Teil 1

ACTIVES = ("live", "more", "settings", "protect", "rec", "fav", "party", "guest", "info", "help", "sim", "tools", "tl",
           "diary", "zones", "cams", "log", "dev", "msgs", "place", "play", "servo", "nacht", "ln", "")
SYNTH = {   # kleine Seiten wie in den Selbsttests der Teile (Kopf, ohne Kopf, ohne <head> …)
    "S_NAV": "<html><head></head><body><header><h1>MoveEye</h1><!--NAV--></header><main></main></body></html>",
    "S_HDR": "<html><head></head><body><header><h1>MoveEye</h1></header></body></html>",
    "S_LEER": "<html><head></head><body></body></html>",
    "S_MAIN": "<html><head></head><body><main>x</main></body></html>",
    "S_OHNE_HEAD": "<body><p>x</p></body>",
    "S_NUR_TEXT": "x",
    "S_MARKEN": "<html><head></head><body><header><h1>MoveEye</h1><!--NAV--></header><main><!--UNT-->/*UNT*/ kqBg( "
                "<script>/*QRKDE*//*MORSEDE*//*RADIODE*//*PBDE*//*SBDE*//*BLINKIDE*//*MWVOICE*//*BKSDE*//*CCHATDE*//*CCFACE*/"
                "/*CCKDE*//*CKDE*//*CCZEIGEN*//*CCROBO*//*CCRUCKSACK*//*VLDE*/{}/*VLPLAYER*//*MOREDE*/</script>"
                '<div id="hp-pbild"></div><div id="hp-sbild"></div><div id="settings"></div><div id="statcard"></div><div id="m-about"></div>'
                '<a class="mi" href="/tools">T</a></main></body></html>',
}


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
        txt = open(f, encoding="utf-8").read()
        for i, line in enumerate(txt.split("\n"), 1):
            if re.match(r"\s*def render_page\(", line) and not name.startswith("510_"):
                fehler.append("%s:%d: neue Hülle um render_page – bitte PAGE_FILTERS.append(fn) (Teil 510)" % (name, i))
            if re.match(r"\s*\w+\s*=\s*render_page\s*(#.*)?$", line):
                fehler.append("%s:%d: «… = render_page» (Hülle) – bitte PAGE_FILTERS.append(fn)" % (name, i))
            if re.match(r"\s*#\s*wraps:\s*render_page\b", line):
                fehler.append("%s:%d: «# wraps: render_page» – bitte PAGE_FILTERS.append(fn)" % (name, i))
    return fehler


# ---------------------------------------------------------------- ein Prozess: eine Datei laden, alle Seiten bauen
def lauf(path, aus, schnell=False, gross=False):
    H = tempfile.mkdtemp(prefix="mw_seiten_")
    os.environ["MOTIONWATCH_HOME"] = H
    ns = {"__name__": "mw_seiten", "__file__": os.path.abspath(path)}
    t0 = time.time()
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
    t_laden = time.time() - t0
    ns["log_event"] = lambda *a, **k: None
    import copy
    from flask import Flask, g
    CFG = ns["CFG"]
    base = copy.deepcopy(CFG)
    host = ns.get("HOST")
    host0 = copy.deepcopy(host) if isinstance(host, dict) else None
    demo0 = dict(ns["DEMO"])
    pages = {}
    for k, v in list(ns.items()):
        if isinstance(v, str) and re.match(r"^[A-Z][A-Z0-9_]*$", k) and not k.endswith("_PY") and len(v) > 200 and ("<head>" in v or "<!--NAV-->" in v) and "<body" in v:
            pages[k] = v
    pages.update(SYNTH)
    # das «active», mit dem eine Vorlage in den Routen gebaut wird (aus dem Programmtext) - für die Varianten
    src = open(path, encoding="utf-8").read()
    eigen = {}
    for m in re.finditer(r"render_page\(\s*([A-Z][A-Z0-9_]*)\s*,\s*[\"'](\w*)[\"']", src):
        eigen.setdefault(m.group(1), set()).add(m.group(2))
    ver = ns["APP_VERSION"]
    VER_ERSATZ = [(ver, "<VER>"), (ver.replace(".", "_"), "<VER_>")]
    roh = os.environ.get("MW_SEITEN_ROH")         # Fehlersuche: jede gebaute Seite als Datei in diesen Ordner
    if roh:
        os.makedirs(roh, exist_ok=True)
    app = Flask("mw_seiten")
    R, T = {}, []

    def setze(v):
        CFG.clear(); CFG.update(copy.deepcopy(base))
        CFG.update(v.get("cfg", {}))
        ns["DEMO"].clear(); ns["DEMO"].update(demo0); ns["DEMO"].update(v.get("demo", {}))
        if host0 is not None:
            host.clear(); host.update(copy.deepcopy(host0)); host.update(v.get("host", {}))

    def bau(key, page, active):
        t = time.perf_counter()
        try:
            out = ns["render_page"](page, active)
            norm = out
            for a_, b_ in VER_ERSATZ:                     # die eigene Nummer steht in jeder Seite (?v=…, Kopf, Dateiname)
                norm = norm.replace(a_, b_)
            res = hashlib.sha256(norm.encode("utf-8", "surrogatepass")).hexdigest()
            if roh:
                with open(os.path.join(roh, hashlib.sha1(key.encode()).hexdigest()[:16] + ".html"), "w", encoding="utf-8", errors="surrogatepass") as fh:
                    fh.write(key + "\n" + norm)
        except Exception as e:
            out, res = None, "FEHLER " + e.__class__.__name__ + ": " + str(e)[:200]
        T.append(time.perf_counter() - t)
        R[key] = res
        return out

    def variante(name, v, liste):
        setze(v)
        ctx = None
        if v.get("req", True):
            ctx = app.test_request_context(v.get("path", "/"))
            ctx.push()
            g.role = v.get("role", "admin")
            if v.get("appkey"):
                g.appkey = v["appkey"]
        try:
            for pn, act in liste:
                bau("%s|%s|%s" % (name, pn, act), pages[pn], act)
        finally:
            if ctx:
                ctx.pop()

    alle = [(pn, a) for pn in sorted(pages) for a in ACTIVES]
    if gross:                    # jede Vorlage mit ihrem eigenen «active» und live / more / settings / guest
        kurz = [(pn, a) for pn in sorted(pages) for a in sorted(eigen.get(pn, set()) | {"live", "more", "settings", "guest"})]
    else:                        # jede Vorlage mit ihrem eigenen «active» (sonst live), dazu die Seiten mit eigenen Filtern
        kurz = sorted({(pn, a) for pn in pages for a in (eigen.get(pn) or {"live"})}
                      | {("MORE_PAGE", "more"), ("WEB_PAGE", "settings"), ("WEB_PAGE", "protect"), ("WEB_PAGE", "fav"), ("WEB_PAGE", "party"),
                         ("WEB_PAGE", "rec"), ("WEB_PAGE", "guest"), ("WEB_PAGE", "info")}
                      | {("S_MARKEN", a) for a in ("live", "more", "settings", "protect", "rec", "guest")})
        kurz = [x for x in kurz if x[0] in pages]
    cloud = {"blinki_cloud_key": "k" * 24, "blinki_cloud_url": "https://cloud.example.org/v1"}
    V = [("admin-de", {"cfg": {"lang": "de"}}, alle)]
    if not schnell:
        V += [("admin-de-2", {"cfg": {"lang": "de"}}, kurz)]                       # zweimal hintereinander gleich?
        V += [("admin-" + L, {"cfg": {"lang": L}}, kurz) for L in ("en", "fr", "it", "rm")]
        V += [("rolle-" + r, {"cfg": {"lang": "de"}, "role": r}, kurz) for r in ("kid", "friend", "family", "view", "custom")]
        V += [("appkey", {"role": "admin", "appkey": "x"}, kurz),
              ("gesperrt", {"cfg": {"lock_on": True}}, kurz),
              ("entwickler", {"cfg": {"dev_area": True}}, kurz),
              ("entwickler-gesperrt", {"cfg": {"dev_area": True, "lock_on": True}}, kurz),
              ("cloud", {"cfg": dict(cloud)}, kurz),
              ("cloud-fuehrer-aus", {"cfg": dict(cloud, fuehrer_on=False)}, kurz),
              ("cloud-kind", {"cfg": dict(cloud), "role": "kid"}, kurz),
              ("host", {"host": {"on": True}}, kurz),
              ("ohne-wortmarke", {"cfg": {"header_wordmark": False, "app_icon_anim": False}}, kurz),
              ("demo", {"demo": {"on": True}}, kurz),
              ("ohne-anfrage", {"req": False}, kurz),
              ("ohne-anfrage-en", {"req": False, "cfg": {"lang": "en"}}, kurz)]
        for p in sorted(ns.get("MZ_OLD_PAGES", {}) or {}):
            V.append(("pfad" + p.replace("/", "_"), {"path": p}, [(pn, a) for pn in sorted(pages) for a in ("more", "live")] if gross else
                      [(pn, a) for pn, a in (("MORE_PAGE", "more"), ("WEB_PAGE", "live"), ("WEB_PAGE", "settings"), ("S_MARKEN", "more"),
                                             ("S_MARKEN", "settings"), ("S_NAV", "live")) if pn in pages]))
    for name, v, liste in V:
        variante(name, v, liste)
    # zweimal gleich (Zufall / Uhrzeit in einer Seite würde den Vergleich wertlos machen)
    unruhig = sorted(k[len("admin-de-2|"):] for k in R if k.startswith("admin-de-2|") and R[k] != R.get("admin-de|" + k[len("admin-de-2|"):]))
    setze({})
    json.dump({"datei": os.path.basename(path), "R": R, "n": len(T), "zeit_ms": 1000 * sum(T) / max(1, len(T)),
               "zeit_ms_median": 1000 * sorted(T)[len(T) // 2] if T else 0, "laden_s": t_laden, "seiten": len(pages),
               "varianten": len(V), "unruhig": unruhig, "filter": len(ns.get("PAGE_FILTERS") or []),
               "filter_ok": all(callable(f) and f.__code__.co_argcount >= 3 for f in (ns.get("PAGE_FILTERS") or []))},
              open(aus, "w"), ensure_ascii=False)
    shutil.rmtree(H, ignore_errors=True)


def kind(path, schnell, gross=False):
    fd, aus = tempfile.mkstemp(suffix=".json", prefix="mw_seiten_")
    os.close(fd)
    cmd = [sys.executable, os.path.abspath(__file__), "--lauf", path, "--aus", aus] + (["--schnell"] if schnell else []) + (["--gross"] if gross else [])
    env = dict(os.environ, PYTHONHASHSEED="0")    # Mengen (set) in den Seiten: gleiche Reihenfolge in beiden Prozessen
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=1800, env=env)
    if p.returncode != 0:
        print(p.stdout[-3000:], p.stderr[-3000:])
        raise SystemExit("FEHLER: %s liess sich nicht laden / bauen" % os.path.basename(path))
    d = json.load(open(aus))
    os.remove(aus)
    return d


def main(argv):
    if "--lauf" in argv:
        lauf(argv[argv.index("--lauf") + 1], argv[argv.index("--aus") + 1], "--schnell" in argv, "--gross" in argv)
        return 0
    schnell, gross = "--schnell" in argv, "--gross" in argv
    rot = []
    f = aufbau_pruefen()
    print("Aufbau: render_page nur in Teil 510, keine Hülle:", "OK" if not f else "ROT")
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
            hinweis = "Vergleich übersprungen: %s ist neuer als %s (Seiten dürfen sich mit Absicht ändern)" % (
                os.path.basename(neu), ".".join(map(str, VERGLEICH_BIS)))
        elif os.path.abspath(neu) == os.path.abspath(ref):
            hinweis = "Vergleich übersprungen: die neuste Datei ist die Referenz selbst"
        else:
            alt = ref
    N = kind(neu, schnell, gross)
    print("nachher %s: %d Seiten, %d Varianten, %d Aufrufe, %d Filter in PAGE_FILTERS, %.2f ms pro render_page (Median %.2f)" % (
        N["datei"], N["seiten"], N["varianten"], N["n"], N["filter"], N["zeit_ms"], N["zeit_ms_median"]))
    fehl = sorted(k for k, v in N["R"].items() if v.startswith("FEHLER"))
    for k in fehl[:10]:
        print("  FEHLER beim Bauen:", k, N["R"][k])
    if fehl:
        rot.append("%d Aufrufe mit Fehler" % len(fehl))
    if N["unruhig"]:
        rot.append("nicht zweimal gleich: " + ", ".join(N["unruhig"][:5]))
        print("  nicht zweimal gleich:", N["unruhig"][:10])
    if N["filter"] and not N["filter_ok"]:
        rot.append("ein Eintrag in PAGE_FILTERS ist keine Funktion fn(html, active, page)")
    if alt:
        A = kind(alt, schnell, gross)
        print("vorher  %s: %d Seiten, %d Aufrufe, %.2f ms pro render_page (Median %.2f)" % (
            A["datei"], A["seiten"], A["n"], A["zeit_ms"], A["zeit_ms_median"]))
        nur_a = sorted(set(A["R"]) - set(N["R"]))
        nur_n = sorted(set(N["R"]) - set(A["R"]))
        gemeinsam = sorted(set(A["R"]) & set(N["R"]))
        anders = [k for k in gemeinsam if A["R"][k] != N["R"][k]]
        print("Vergleich: %d Aufrufe gemeinsam (%d Seiten), %d gleich, %d anders; nur vorher %d, nur nachher %d" % (
            len(gemeinsam), len({k.split("|")[1] for k in gemeinsam}), len(gemeinsam) - len(anders), len(anders), len(nur_a), len(nur_n)))
        for k in anders[:15]:
            print("  ANDERS:", k)
        for k in (nur_a + nur_n)[:10]:
            print("  nur in einer Datei (neue / fehlende Vorlage):", k)
        if anders:
            rot.append("%d Seiten-Aufrufe nicht Byte für Byte gleich" % len(anders))
        print("Zeit pro render_page: vorher %.2f ms, nachher %.2f ms (%+.0f %%)" % (
            A["zeit_ms"], N["zeit_ms"], 100.0 * (N["zeit_ms"] - A["zeit_ms"]) / max(1e-9, A["zeit_ms"])))
    elif hinweis:
        print(hinweis)
    print("ROT: " + "; ".join(rot) if rot else "OK")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
