#!/usr/bin/env python3
"""Test «Roboter-Labor im Browser» (Besitzer 28.11.2026): das Paket roboter-web.zip (Vorlage «Roboter-Labor Web»,
werkzeuge/sim_web_paket.py packen-labor) auf einem nachgebauten Webspace mit EINEM Login (HTTP Basic über alles, wie beim Host
des Besitzers) in Chromium (Playwright, WebGL 2 über SwiftShader).

Aufbau wie auf dem Webspace (MoveEye Teil 639zzzh): /moveeye/index.html (Startseite mit der Kachel → Roboter/),
/moveeye/Roboter/ = die Dateien aus roboter-web.zip. Geprüft:
  1. Login genau einmal: nur die allererste Anfrage bekommt 401; danach schickt der Browser das Login selbst mit (gleicher
     geschützter Bereich) - kein zweites Login für die Labor-Seite
  2. die Startseite → Klick auf «Roboter-Labor» → das Labor ist direkt offen («Roboter-Labor: geöffnet», ohne MoveEye-Welt)
  3. keine Anfrage ausserhalb von /moveeye/Roboter/ (nach der Startseite): kein /demo/simtun, nichts von Sim/
  4. keine JS-Fehler (pageerror, console.error)
  5. Ladegrösse (Bytes aus Roboter/), Zeit bis offen; Bildschirmfotos PC und Handy (390 × 844, Pixeldichte 2)

  python3 werkzeuge/roboter_web_browser_test.py --paket roboter-web.zip [--bilder ORDNER]   # Ende: «Roboter-Web-Test OK»
Den Export macht: cd simulator3d && godot --headless --path . --export-release "Roboter-Labor Web" /pfad/index.html
"""
import argparse
import base64
import http.server
import os
import secrets
import sys
import tempfile
import threading
import time
import zipfile

FEHLER = []
START = """<!doctype html><html><head><meta charset="utf-8"><title>MoveEye</title></head><body>
<a class="tile t-r" id="rob" href="Roboter/">🤖 Roboter-Labor</a></body></html>"""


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


def lauf(port, user, pw, w, h, dpr, mobil, bild, log, start_ueber_kachel=True):
    from playwright.sync_api import sync_playwright
    name = "Handy %d × %d" % (w, h) if mobil else "PC %d × %d" % (w, h)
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
                if "/Roboter/" in r.url and r.status == 200:
                    groesse[r.url.split("?")[0]] = int(r.header_value("content-length") or 0)
            except Exception:
                pass
        pg.on("response", fertig)
        base = "http://127.0.0.1:%d/moveeye/" % port
        if start_ueber_kachel:
            pg.goto(base + "index.html")
            t0 = time.time()
            pg.click("#rob")
        else:
            t0 = time.time()
            pg.goto(base + "Roboter/")
        offen = None
        while time.time() - t0 < 240:
            if any("Roboter-Labor: geöffnet" in x for x in lines):
                offen = time.time() - t0
                break
            pg.wait_for_timeout(500)
        ok(offen is not None, "%s: Labor direkt offen (%s)" % (name, "%.1f s" % offen if offen else "nicht offen"))
        pg.wait_for_timeout(6000)                       # ein paar Bilder zeichnen
        if bild:
            os.makedirs(bild, exist_ok=True)
            f = os.path.join(bild, "labor_%s.png" % ("handy" if mobil else "pc"))
            pg.screenshot(path=f)
            print("  Bild:", f)
        b.close()
    n401 = [x for x in log if not x[1]]
    ok(len(n401) <= 1 and (not n401 or n401[0][0].startswith("/moveeye/index.html") or not start_ueber_kachel),
       "%s: höchstens eine Login-Abfrage (401: %s)" % (name, [x[0] for x in n401][:5]))
    fremd = [x[0] for x in log if not x[0].startswith(("/moveeye/Roboter/", "/moveeye/index.html", "/favicon"))]
    ok(not fremd, "%s: nur Dateien aus Roboter/ (sonst: %s)" % (name, fremd[:5]))
    ok(not [e for e in errs if "favicon" not in e], "%s: keine JS-Fehler %s" % (name, errs[:3]))
    tot = sum(groesse.values())
    print("  Ladegrösse Roboter/: %.1f MB (%d Dateien)" % (tot / 1e6, len(groesse)))
    return tot


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--paket", required=True)
    a.add_argument("--bilder", default="")
    o = a.parse_args()
    root = tempfile.mkdtemp(prefix="roboter_web_test_")
    d = os.path.join(root, "moveeye", "Roboter")
    os.makedirs(d)
    with zipfile.ZipFile(o.paket) as z:
        z.extractall(d)
    with open(os.path.join(root, "moveeye", "index.html"), "w", encoding="utf-8") as f:
        f.write(START)
    user, pw = "elektro", secrets.token_hex(8)                 # nur für diesen Lauf, nirgends gespeichert
    s, log = server(root, base64.b64encode(("%s:%s" % (user, pw)).encode()).decode())
    try:
        lauf(s.server_port, user, pw, 1440, 860, 1, False, o.bilder, log)
        lauf(s.server_port, user, pw, 390, 844, 2, True, o.bilder, log)
    finally:
        s.shutdown()
        import shutil
        shutil.rmtree(root, ignore_errors=True)
    if FEHLER:
        print("Roboter-Web-Test: %d FEHLER" % len(FEHLER))
        return 1
    print("Roboter-Web-Test OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
