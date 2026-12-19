#!/usr/bin/env python3
"""Test «💻 Terminal» (Teil 639zzzzzzzzzzzzze) – ohne Kamera, ohne Cloud:
A) im eigenen Prozess: Selbsttest des Teils (Arten lesen / frei / Rückfrage / nie, sudo fragt nie, Zeitlimit)
B) über HTTP: nur der Administrator (Gast / Kind 403), Befehl ausführen und Ausgabe lesen, nur einer aufs Mal, Stopp,
   sudo-Passwort landet nirgends (Protokoll, Einstellungen), «Freie Hand» an / aus, Seite /terminal und Werkzeuge-Eintrag;
   mit --browser: Handy 390 px – Befehl einfügen, ▶, Ausgabe da, keine JS-Fehler, «×» / Kopf da.

    python3 werkzeuge/terminal_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ki_test as K  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = K.FEHLER
ok = K.ok
GEHEIM = "Sudo-Geheim-4711"


def teil_a(datei):
    print("A) Selbsttest des Teils", flush=True)
    r = subprocess.run([sys.executable, datei, "--self-test", REPO], capture_output=True, text=True, timeout=900)
    zeile = next((ln for ln in r.stdout.splitlines() if "Terminal for the owner and Claude" in ln), "")
    ok(zeile.startswith("✓"), "Selbsttest Terminal: %s" % (zeile or r.stdout[-400:])[:200])


def teil_b(datei, tmp, browser):
    print("B) über HTTP" + (" + Browser 390 px" if browser else ""), flush=True)
    p, base, op = K.start_mw(datei, tmp, "tcfg", {}, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c1, _ = api("/api/terminal", {"action": "run", "cmd": "echo x"}, "gast", "gast-pw-123")
        c2, _ = api("/api/terminal", None, "kind", "kind-pw-123")
        ok(c1 == 403 and c2 == 403, "Gast / Kind: gesperrt (%d, %d)" % (c1, c2))
        c, r = api("/api/terminal")
        ok(c == 200 and r.get("ok") and r.get("free") == 0, "Stand: nur lesen ab Werk %s" % r)
        c, r = api("/api/terminal", {"action": "run", "cmd": "echo mw-$((6*7)); echo zwei", "pw": GEHEIM})
        ok(c == 200 and r.get("job"), "Befehl gestartet %s" % r)
        jid = r.get("job")
        out = {}
        for _i in range(60):
            _c, s = api("/api/terminal?job=%s" % jid)
            out = s.get("job") or {}
            if out.get("done"):
                break
            time.sleep(0.3)
        ok(out.get("done") and "mw-42" in out.get("out", "") and "zwei" in out.get("out", "") and out.get("rc") == 0,
           "Ausgabe gelesen, Ergebnis-Code 0 (%s)" % str(out)[:160])
        c, r = api("/api/terminal", {"action": "run", "cmd": "sleep 30"})
        jid2 = r.get("job")
        c3, r3 = api("/api/terminal", {"action": "run", "cmd": "echo zu-frueh"})
        ok(c3 == 400 and "läuft" in str(r3.get("error")), "nur ein Befehl aufs Mal (%s)" % r3)
        api("/api/terminal", {"action": "stop", "job": jid2})
        stop = {}
        for _i in range(40):
            _c, s = api("/api/terminal?job=%s" % jid2)
            stop = s.get("job") or {}
            if stop.get("done"):
                break
            time.sleep(0.3)
        ok(stop.get("done") and stop.get("why") == "stopped", "Stopp beendet den Befehl (%s)" % str(stop)[:120])
        c, r = api("/api/terminal", {"action": "free", "on": True})
        ok(r.get("free", 0) > 25 * 60, "«Freie Hand» 30 Min. an (%s s)" % r.get("free"))
        c, r = api("/api/terminal", {"action": "free", "on": False})
        ok(r.get("free") == 0, "«Freie Hand» wieder aus")
        time.sleep(1.5)
        cfgdir = os.path.join(tmp, "tcfg")
        alles = ""
        for root, _d, files in os.walk(cfgdir):
            for f in files:
                try:
                    alles += open(os.path.join(root, f), errors="replace").read()
                except OSError:
                    pass
        alles += open(os.path.join(tmp, "tcfg.log"), errors="replace").read()
        ok(GEHEIM not in alles, "sudo-Passwort weder in Einstellungen, Protokoll noch Ausgabe gespeichert")
        ok("Terminal (admin): echo mw-" in alles or "Terminal (" in alles, "Befehl steht im Protokoll")
        import urllib.request
        import base64
        h = {"Authorization": "Basic " + base64.b64encode(("admin:" + K.PW).encode()).decode()}
        html = op.open(urllib.request.Request(base + "/terminal", headers=h), timeout=30).read().decode()
        tools = op.open(urllib.request.Request(base + "/tools", headers=h), timeout=30).read().decode()
        ok('id="tm-cmd"' in html and "Terminal" in html, "Seite /terminal")
        ok('data-k="term"' in tools and tools.find('data-k="term"') > tools.find("Remote care and diagnosis"), "Werkzeuge › Fernwartung & Diagnose: Terminal")
        if browser:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw_:
                br = pw_.chromium.launch(args=["--no-proxy-server"])
                ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(base + "/terminal", wait_until="domcontentloaded"); pg.wait_for_timeout(1500); K.weg(pg)
                pg.fill("#tm-cmd", "echo vom-handy\nuname -s")
                pg.click("#tm-run")
                try:
                    pg.wait_for_function("() => /vom-handy[\\s\\S]*Linux[\\s\\S]*\\[/.test(document.getElementById('tm-out').textContent)", timeout=20000)
                except Exception:
                    print("   Ausgabe:", pg.inner_text("#tm-out")[:400], "| Fehler:", errs[:3], "| Sperre:", pg.inner_text("#tm-block"))
                    raise
                ok(True, "Handy: eingefügter Befehl (2 Zeilen) läuft, Ausgabe sichtbar")
                pg.click("#tm-free"); pg.wait_for_timeout(1200)
                ok("bis" in pg.inner_text("#tm-free-st"), "Handy: «Freie Hand» zeigt die Endzeit (%s)" % pg.inner_text("#tm-free-st"))
                pg.click("#tm-free"); pg.wait_for_timeout(800)
                sw = pg.evaluate("() => document.documentElement.scrollWidth")
                ok(sw <= 391, "Handy: kein seitliches Scrollen (%d)" % sw)
                ok(not errs, "Handy: keine JS-Fehler %s" % errs[:2])
                br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Terminal · %s" % os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_term_")
    try:
        if "a" in a.nur:
            teil_a(datei)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FEHLER:
        print("Terminal: %d FEHLER" % len(FEHLER)); sys.exit(1)
    print("Terminal: OK")


if __name__ == "__main__":
    main()
