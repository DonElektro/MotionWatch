#!/usr/bin/env python3
"""Test «Einstellungen › Kameras zeigt alle Kameras» (Besitzer 02.01.2027, Codewort, Nr. moveeye-20, Teil 639zzi / 520).

Ein laufendes MoveEye (Demo: jede Quelle liefert das Demo-Bild) mit einer USB- und einer Netzwerk-Kamera, ohne Weitwinkel und Wärmebild:
  1. Hauptkamera, Weitwinkel und Wärmebild stehen da, die zwei fehlenden grau «nicht angeschlossen»; USB und Netzwerk erscheinen von selbst
  2. Die neuen Karten zeigen ein Bild, etwa 1 pro Sekunde, sie haben keine Knöpfe und ändern keine Einstellung
  3. Eine neu eingesteckte Kamera erscheint, eine ausgesteckte verschwindet, ohne neu zu laden
  4. Simulator-Betrieb: die echte USB-Kamera steht auch da und liefert ein Bild; danach geht die Hauptkamera wieder
  5. Das Passwort der Netzwerk-Kamera kommt nie in den Browser

  python3 werkzeuge/kameras_seite_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse, base64, glob, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = "Kam-" + base64.b16encode(os.urandom(5)).decode().lower()
GEHEIM = "Netz" + base64.b16encode(os.urandom(5)).decode().lower()
fehler = []


def ok(b, t):
    print(("  ok    " if b else "  FEHLER ") + t, flush=True)
    if not b:
        fehler.append(t)


KARTEN = """() => [...document.querySelectorAll('#grid > .tile, #grid2 > .tile')].map(b => { const i = b.querySelector('img'), o = b.querySelector('.ov');
  return {k: b.dataset.k || b.dataset.id, neu: !!b.dataset.k, weg: b.classList.contains('kv-weg'), titel: b.querySelector('.th2 b').textContent, text: o && !o.hidden ? o.textContent : '',
    bild: i.naturalWidth, n: i.mwKeep ? i.mwKeep.frames : 0, knopf: b.querySelectorAll('button,input').length, y: b.getBoundingClientRect().top}; })"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                                         key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_kams_"); cfg = os.path.join(tmp, "mw"); os.makedirs(cfg); v4l = os.path.join(tmp, "v4l.txt"); open(v4l, "w").write("4:Gartenkamera")
    st = {"source": "demo", "extra_cams": [], "kopf_ov": "", "thermal_source": "", "ip_sources": [{"id": "c0ffee42", "name": "Einfahrt", "url": "rtsp://admin:%s@192.0.2.7:554/s" % GEHEIM}],
          "ipcam_wipe_515_done": True, "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    log = open(os.path.join(tmp, "log.txt"), "w"); base = "http://127.0.0.1:%d" % port
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PW],
                         stdout=log, stderr=subprocess.STDOUT, cwd=tmp, env=dict(os.environ, MW_TEST_V4L="@" + v4l))
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for name, w, h in (("Handy", 390, 844), ("PC", 1280, 800)):
                print(name); pg = br.new_context(viewport={"width": w, "height": h}, http_credentials={"username": "admin", "password": PW}).new_page()
                js, posts = [], []; pg.on("pageerror", lambda e: js.append(str(e)[:300])); pg.on("request", lambda r: posts.append(r.url) if r.method == "POST" else None)
                pg.add_init_script("try { localStorage.setItem('mw-lang', 'de'); } catch (e) {}")
                lauf(pg, base, name, posts, v4l, a.bilder); ok(not js, "keine Fehler im Browser %s" % js[:3]); pg.context.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        log.close(); tx = open(os.path.join(tmp, "log.txt"), errors="replace").read(); ok(GEHEIM not in tx, "kein Passwort im Protokoll")
        if "Traceback (most recent call last)" in tx:
            print(tx[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Kameras-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def lauf(pg, base, name, posts, v4l, bilder):
    def bis(fn, s=20):
        t = time.time() + s
        while time.time() < t:
            r = fn()
            if r:
                return r
            pg.wait_for_timeout(300)
        return fn()
    K = lambda: {x["k"]: x for x in pg.evaluate(KARTEN)}
    foto = lambda n: bilder and (os.makedirs(bilder, exist_ok=True), pg.screenshot(path=os.path.join(bilder, "kameras_%s_%s.png" % (name, n)), full_page=True))
    zeig = lambda k: pg.evaluate("k => { const e = document.querySelector(`#grid2 .tile[data-k='${k}']`); if (e) e.scrollIntoView({block: 'center'}); return !!e; }", k)      # Bilder kommen nur, solange die Karte zu sehen ist
    pg.goto(base + "/cams", wait_until="domcontentloaded")
    bis(lambda: zeig("url:c0ffee42") and K().get("url:c0ffee42", {}).get("bild", 0) > 2)
    bis(lambda: zeig("usb:4") and K().get("usb:4", {}).get("bild", 0) > 2 and K().get("url:c0ffee42", {}).get("bild", 0) > 2)
    k = K(); ok([*k][1:] == ["wide", "thermal", "usb:4", "url:c0ffee42"] and len(k) == 5, "Hauptkamera, Weitwinkel, Wärmebild, USB, Netzwerk (%s)" % [*k])
    for x, t in (("wide", "Weitwinkel"), ("thermal", "Wärmebild")):
        ok(k[x]["weg"] and "nicht angeschlossen" in k[x]["text"] and t in k[x]["titel"], "%s fehlt: grau, «%s»" % (t, k[x]["text"][:40]))
    ok(not k["usb:4"]["text"] and k["usb:4"]["bild"] > 300 and not k["usb:4"]["weg"] and "Gartenkamera" in k["usb:4"]["titel"] and "Einfahrt" in k["url:c0ffee42"]["titel"], "USB und Netzwerk mit Bild und Namen")
    ok(all(not x["knopf"] for x in k.values() if x["neu"]), "nur zum Ansehen: keine Knöpfe auf den neuen Karten")
    n0 = k["usb:4"]["n"]; posts.clear(); pg.wait_for_timeout(6000); n1 = K()["usb:4"]["n"] - n0; ok(3 <= n1 <= 7, "etwa 1 Bild pro Sekunde (%d in 6 s)" % n1)
    pg.click("#grid2 .tile[data-k='usb:4'] .vw"); pg.click("#grid2 .tile[data-k='wide'] .vw"); ok(not [u for u in posts if re.search("/api/(set|source|cams|sim|camturn|campause|thermal)", u)], "nichts gestellt %s" % posts[:3])
    ok(GEHEIM not in pg.content() + pg.evaluate("() => fetch('/api/cams').then(r => r.text())"), "Passwort der Netzwerk-Kamera nie im Browser"); foto("echt")
    open(v4l, "w").write("4:Gartenkamera,6:Neue Kamera"); ok(bis(lambda: zeig("usb:6") and K().get("usb:6", {}).get("bild", 0) > 2, 30), "neu eingesteckt: erscheint von selbst, mit Bild")
    open(v4l, "w").write("4:Gartenkamera"); ok(bis(lambda: "usb:6" not in K(), 30), "ausgesteckt: verschwindet von selbst")
    sim = lambda an: pg.request.post(base + "/api/sim", data=json.dumps({"on": an, "confirm": True}), headers={"Content-Type": "application/json"}).json()
    r = sim(True); ok(r.get("ok"), "Simulator-Betrieb ein %s" % (r.get("error") or ""))
    ok(bis(lambda: "usb:4" in K() and {"thermal"} <= set(K()), 30), "im Simulator-Betrieb: die echte USB-Kamera steht auch da (%s)" % [*K()])
    zeig("usb:4"); n0 = K()["usb:4"]["n"]; ok(bis(lambda: zeig("usb:4") and K()["usb:4"]["bild"] > 300 and K()["usb:4"]["n"] > n0 + 1, 25), "… mit laufendem Bild"); foto("sim")
    ok(sim(False).get("ok"), "Simulator-Betrieb aus")
    ok(bis(lambda: pg.evaluate("() => fetch('/api/cams').then(r => r.json()).then(j => j.cams[0].status)") == "connected", 30), "danach ist die Hauptkamera wieder verbunden")


if __name__ == "__main__":
    sys.exit(main())
