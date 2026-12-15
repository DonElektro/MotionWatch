#!/usr/bin/env python3
"""Test Karte «📨 Pi-Aufträge» auf der Entwickler-Seite (Teil 639zzzzzzzzzzy, Besitzer 15.12.2026 20:33) – ohne Netz.

  python3 werkzeuge/pi_auftraege_karte_test.py [--datei webcam_bewegung_X_Y_Z.py]

Lädt das gebaute Programm als Modul, legt eine pi_auftraege.json an und prüft:
  1. Zahlen: wartend (neu / wartet / Guthaben / Budget), läuft (mit Minuten, Kosten «am Schluss» oder aus früheren Läufen),
     «wartet auf mehr Zeit», die letzten 5 erledigten (neueste zuerst) mit Kosten und Zeit der Einsendung;
  2. /api/piauftraege: Administrator ja, Zuschauer / Familie nein; nichts ins Netz (urlopen gesperrt);
  3. Web: die Entwickler-Seite enthält die Karte (paKarte) mit Link zur Entwickler-Kopie; Fenster-Text in 5 Sprachen.
"""
import argparse, glob, importlib.util, json, os, re, shutil, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FAIL = []


def ok(c, what):
    print(("  ok  " if c else "  FEHLER  ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    return max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("3_0_2.py")), key=key)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="pak_test_")
    os.environ["HOME"] = tmp
    try:
        print("Pi-Aufträge-Karte mit", os.path.basename(datei))
        spec = importlib.util.spec_from_file_location("moveeye_pak", datei)
        m = importlib.util.module_from_spec(spec); sys.modules["moveeye_pak"] = m
        alt = os.getcwd(); os.chdir(os.path.dirname(datei))
        try:
            spec.loader.exec_module(m)
        finally:
            os.chdir(alt)
        m.DATA_DIR = os.path.join(tmp, "data"); os.makedirs(m.DATA_DIR)
        import urllib.request
        net = []
        urllib.request.urlopen = lambda *a_, **k_: net.append(a_) or (_ for _ in ()).throw(OSError("kein Netz im Test"))
        now = time.time()
        tasks = {"neu": {"state": "new", "title": "Neu"}, "w": {"state": "waiting", "title": "W"}, "g": {"state": "credit"},
                 "lauf": {"state": "running", "title": "Lauf", "t_run": int(now - 1500)},
                 "lauf2": {"state": "running", "title": "Lauf 2", "t_run": int(now - 120), "cost": 0.75},
                 "zeit": {"state": "time", "title": "Zeit", "cost": 2.0}, "ab": {"state": "declined", "title": "Ab"}}
        for i in range(7):
            tasks["e%d" % i] = {"state": "done", "title": "Erledigt %d" % i, "cost": 1.0 + i / 10, "t_end": int(now - 3600 * (i + 1)), "ref": "einsendung/e%d" % i}
        json.dump({"tasks": tasks}, open(os.path.join(m.DATA_DIR, "pi_auftraege.json"), "w"))

        print("1. Zahlen")
        k = m.pa_karte(now)
        ok(k["wait"] == 3, "wartend 3 (neu, wartet, Guthaben): %s" % k["wait"])
        run = {r["title"]: r for r in k["run"]}
        ok(set(run) == {"Lauf", "Lauf 2"} and run["Lauf"]["min"] == 25 and run["Lauf"]["cost"] is None and run["Lauf 2"]["cost"] == 0.75, "läuft: Minuten, Kosten")
        ok([r["title"] for r in k["time"]] == ["Zeit"], "wartet auf mehr Zeit")
        ok([r["title"] for r in k["done"]] == ["Erledigt %d" % i for i in range(5)] and abs(k["done"][0]["cost"] - 1.0) < 1e-9 and k["done"][0]["t"] > 0,
           "letzte 5 erledigte, neueste zuerst, mit Kosten und Zeit")
        tx = m.pa_karte_text("de")
        ok("Pi-Aufträge" in tx and "Wartend: 3" in tx and "Läuft: 2" in tx and "Kosten am Schluss" in tx and tx.count("Einsendung geschickt") == 5, "Fenster-Text deutsch")
        for L, w in (("fr", "Tâches du Pi"), ("it", "Incarichi del Pi"), ("rm", "Incumbensas dal Pi"), ("en", "Pi tasks")):
            ok(w in m.pa_karte_text(L), "Fenster-Text " + L)
        # 4.99.0: the window part lives in the zip (pa_tk, Hauptdatei 150 KiB Luft); 639c only calls it
        src = open(datei, encoding="utf-8").read()
        ok(callable(getattr(m, "pa_tk", None)) and 'pa_tk(sbody,self._open_page)' in src.replace(" ", "") and "PAK_PY = _zd(" in src,
           "Fenster: pa_tk aus der Zusatz-ZIP, 639c ruft es auf")

        print("2. API und Rechte")
        from flask import Flask, g, request, jsonify
        app = Flask("t")

        @app.before_request
        def _r():
            g.role = request.headers.get("X-Rolle", "admin")

        m._639zzzzzzzzzzy_routes(app, lambda o, c_=200: (jsonify(o), c_), lambda: request.get_json(silent=True) or {})
        cl = app.test_client()
        j = cl.get("/api/piauftraege").get_json()
        ok(j["ok"] and j["wait"] == 3 and len(j["done"]) == 5 and j["link"].startswith("/settings#"), "Administrator sieht die Karte")
        ok(cl.get("/api/piauftraege", headers={"X-Rolle": "view"}).status_code == 403, "Zuschauer: nein")
        ok(not m.role_allows("family", "/api/piauftraege", "GET", {}) and m.role_allows("admin", "/api/piauftraege", "GET", {}), "Rollen")
        ok(not net, "keine Abfrage ins Netz")

        print("3. Seite")
        js = m.PA_KARTE_JS
        ok("paKarte" in js and "/settings#sec:Developer%20copy" in js and "Pi-Aufträge" in js, "Karte mit Link und deutschen Texten")
        page = m.render_page(m.WEB_PAGE, "settings") if hasattr(m, "render_page") else ""
        ok("paKarte(" in page and "async function paKarte" in page, "Entwickler-Seite ruft die Karte auf")
        if shutil.which("node"):
            import subprocess
            p = os.path.join(tmp, "k.js"); open(p, "w").write(js)
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            ok(r.returncode == 0, "JavaScript gültig " + r.stderr[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(FAIL) if FAIL else "Alles gut.")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
