#!/usr/bin/env python3
"""Test «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): das Paket grossvater-web.zip (Vorlage «Grossvater Web»,
werkzeuge/sim_web_paket.py packen-grossvater) auf einem nachgebauten Webspace mit EINEM Login (HTTP Basic über alles, wie beim
Host des Besitzers) in Chromium (Playwright, WebGL 2 über SwiftShader). Aufbau wie roboter_web_browser_test.py:
/moveeye/index.html (Startseite mit der Spiel-Kachel → Grossvater/ und Grossvater/?kapitel=N), /moveeye/Grossvater/ = die
Dateien aus grossvater-web.zip. Geprüft:
  1. Login genau einmal (nur die allererste Anfrage bekommt 401)
  2. Startseite → «▶ Ganzes Spiel» → der Kapitelwähler (bzw. die Heldenwahl) ist offen; jedes Kapitel direkt über
     Grossvater/?kapitel=N&name=Nina (ohne Heldenkarte): «Grossvater: Kapitel N läuft» in der Konsole
  3. keine Anfrage ausserhalb von /moveeye/Grossvater/ (kein /demo/simtun, nichts von Sim/)
  4. keine JS-Fehler (pageerror, console.error), kein «SCRIPT ERROR» / «Cannot open file» von Godot
  5. Ladegrösse (Bytes aus Grossvater/), Zeit bis offen; Bildschirmfotos PC und Handy (390 × 844, Pixeldichte 2)

  python3 werkzeuge/grossvater_web_browser_test.py --paket grossvater-web.zip [--bilder ORDNER] [--kapitel 1,2,3,4]
Ende: «Grossvater-Web-Test OK». Den Export macht:
  cd simulator3d && godot --headless --path . --export-release "Grossvater Web" /pfad/index.html
"""
import argparse
import base64
import http.server
import os
import re
import secrets
import sys
import tempfile
import threading
import time
import zipfile

FEHLER = []
START = """<!doctype html><html><head><meta charset="utf-8"><title>MoveEye</title></head><body>
<div class="tile t-g"><a class="chip go" id="gv" href="Grossvater/">▶ Ganzes Spiel</a>
<a class="chip" id="k1" href="Grossvater/?kapitel=1">1</a></div></body></html>"""
# Meldungen der Engine 4.3 (console.error), die auch der Simulator im Browser (Sim/, sim-web.zip) genau so schreibt (die ersten
# beiden geprüft 29.11.2026, vor dem ersten Skript): keine JS-Fehler des Spiels
BEKANNT = ("OS::get_process_id() is not available on the Web platform", "at: get_process_id (platform/web/os_web.cpp",
           "unsupported syscall: __syscall_prlimit64",
           # mini.gd (Welt des Simulators, unverändert, auch in Sim/): «Bildschirm anlassen» kennt der Browser nicht
           "Keeping screen on not supported by this display server", "at: screen_set_keep_on (servers/display_server.cpp")
GODOT_FEHLER = ("SCRIPT ERROR", "Cannot open file", "Failed loading resource", "Parse Error", "Invalid call", "Resource file not found")


def ok(bed, was):
    print(("  ok: " if bed else "  FEHLER: ") + was)
    if not bed:
        FEHLER.append(was)


def server(root, token):
    log = []

    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=root, **k)

        def log_message(self, *a):
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def _auth(self):
            good = self.headers.get("Authorization", "") == "Basic " + token
            log.append((self.path, good))
            if not good:
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="MoveEye-Test"')
                self.send_header("Content-Length", "0")
                self.end_headers()
            return good

        def do_GET(self):
            if self._auth():
                super().do_GET()

        def do_HEAD(self):
            if self._auth():
                super().do_HEAD()

    H.extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{".wasm": "application/wasm", ".js": "text/javascript"})
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, log


def lauf(port, user, pw, w, h, dpr, mobil, bild, log, adresse, warte, tag):
    """adresse: None = über die Kachel «▶ Ganzes Spiel» der Startseite, sonst Grossvater/<adresse>; warte: die Zeile in der Konsole"""
    from playwright.sync_api import sync_playwright
    name = "%s %d × %d · %s" % ("Handy" if mobil else "PC", w, h, tag)
    print(name)
    del log[:]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobil, has_touch=mobil,
                            http_credentials={"username": user, "password": pw})
        pg = ctx.new_page()
        errs, lines, groesse = [], [], {}
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: (lines.append(m.text), errs.append(m.text) if m.type == "error" else None))

        def fertig(r):
            try:
                if "/Grossvater/" in r.url and r.status == 200:
                    groesse[r.url.split("?")[0]] = int(r.header_value("content-length") or 0)
            except Exception:
                pass
        pg.on("response", fertig)
        base = "http://127.0.0.1:%d/moveeye/" % port
        if adresse is None:
            pg.goto(base + "index.html")
            t0 = time.time()
            pg.click("#gv")
        else:
            t0 = time.time()
            pg.goto(base + "Grossvater/" + adresse)
        offen = None
        while time.time() - t0 < 420:
            if any(re.search(warte, x) for x in lines):
                offen = time.time() - t0
                break
            pg.wait_for_timeout(500)
        ok(offen is not None, "%s: «%s» (%s)" % (name, warte, "%.1f s" % offen if offen else "nicht erreicht"))
        pg.wait_for_timeout(8000)                       # ein paar Bilder zeichnen
        if bild:
            os.makedirs(bild, exist_ok=True)
            f = os.path.join(bild, "grossvater_%s_%s.png" % ("handy" if mobil else "pc", tag))
            pg.screenshot(path=f)
            print("  Bild:", f)
        b.close()
    n401 = [x for x in log if not x[1]]
    ok(len(n401) <= 1, "%s: höchstens eine Login-Abfrage (401: %s)" % (name, [x[0] for x in n401][:5]))
    fremd = [x[0] for x in log if not x[0].startswith(("/moveeye/Grossvater/", "/moveeye/index.html", "/favicon"))]
    ok(not fremd, "%s: nur Dateien aus Grossvater/ (sonst: %s)" % (name, fremd[:5]))
    rest = [e for e in errs if "favicon" not in e and not any(x in e for x in BEKANNT)]
    ok(not rest, "%s: keine JS-Fehler %s" % (name, rest[:4]))
    gf = [x for x in lines if any(g in x for g in GODOT_FEHLER)]
    ok(not gf, "%s: keine Fehler von Godot %s" % (name, gf[:3]))
    tot = sum(groesse.values())
    print("  Ladegrösse Grossvater/: %.1f MB (%d Dateien)" % (tot / 1e6, len(groesse)))
    return tot


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--paket", required=True)
    a.add_argument("--bilder", default="")
    a.add_argument("--kapitel", default="1,2,3,4")
    a.add_argument("--ohne-handy", action="store_true")
    o = a.parse_args()
    root = tempfile.mkdtemp(prefix="grossvater_web_test_")
    d = os.path.join(root, "moveeye", "Grossvater")
    os.makedirs(d)
    with zipfile.ZipFile(o.paket) as z:
        z.extractall(d)
    with open(os.path.join(root, "moveeye", "index.html"), "w", encoding="utf-8") as f:
        f.write(START)
    user, pw = "elektro", secrets.token_hex(8)                 # nur für diesen Lauf, nirgends gespeichert
    s, log = server(root, base64.b64encode(("%s:%s" % (user, pw)).encode()).decode())
    try:
        tot = lauf(s.server_port, user, pw, 1440, 860, 1, False, o.bilder, log, None, "Grossvater: (Kapitelwähler|Heldenwahl) offen", "start")
        for n in [int(x) for x in o.kapitel.split(",") if x.strip()]:
            lauf(s.server_port, user, pw, 1440, 860, 1, False, o.bilder, log, "?kapitel=%d&name=Nina" % n,
                 "Grossvater: Kapitel %d läuft" % n, "k%d" % n)
        if not o.ohne_handy:
            lauf(s.server_port, user, pw, 390, 844, 2, True, o.bilder, log, "?kapitel=1&name=Nina", "Grossvater: Kapitel 1 läuft", "k1")
        print("Ladegrösse (ein Start): %.1f MB" % (tot / 1e6))
    finally:
        s.shutdown()
        import shutil
        shutil.rmtree(root, ignore_errors=True)
    if FEHLER:
        print("Grossvater-Web-Test: %d FEHLER" % len(FEHLER))
        return 1
    print("Grossvater-Web-Test OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
