#!/usr/bin/env python3
"""MoveEye: Test der Ansicht «Höhe» auf /karte (Teil 639zzzzzzh, Haken in 639zzzzzt und 639zzzzzw; Besitzer 23.12.2026).

  python3 werkzeuge/karte_hoehe_test.py [--web karte-web-2.zip] [--bilder ORDNER] [--datei X.py]

Schweiz (Test-Dateien von karten_test.py: Hügel 450–600 m) und Bergtal (erfundenes Tal von bergkarte_test.py), Browser 390 × 844:
  * setPref("hoehe") / setHoeheArt("linien" | "flaeche"): Ebenen und Farben, Ereignis «kq-ansicht», gemerkt, zurück auf Topo
  * Skala: vier Zahlen, passt sich dem Ausschnitt an; Höhe beim Antippen; Schutzgebiete grau und danach wieder farbig
  * hell / dunkel im Betrieb, 3D; fehlende Relief-Kachel mit «?f=1» = 0 m; kleine Karten anderer Seiten ohne «Höhe»
  * keine JS-Fehler, keine Anfrage nach aussen
"""
import argparse
import base64
import json
import os
import re
import shutil
import socket
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import karten_test as KA                                 # noqa: E402  (Test-Karte Schweiz)
import bergkarte_test as BG                              # noqa: E402  (erfundenes Tal)
FEHLER = []


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei")
    ap.add_argument("--web")
    ap.add_argument("--bilder")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or KA.neueste_datei())
    print(f"Karte Höhe · {os.path.basename(datei)}", flush=True)
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    tmp = tempfile.mkdtemp(prefix="mw_khoehe_")
    p = None
    try:
        web = BG.web_zip(a.web, tmp)
        P, rel, pins, _tiles = KA.dateien_bauen(tmp, web)
        exp = BG.erfundenes_tal(os.path.join(tmp, "exp"))
        _zp, data, unp = BG.paket_bauen(exp, web, os.path.join(tmp, "out"))
        srv = Srv()
        for f in pins.values():
            srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(rel, f["name"]), "rb").read()
        srv.files["/%s/%s" % (BG.BP.TAG, BG.BP.NAME)] = data
        t1, t2 = os.path.join(tmp, "p1"), os.path.join(tmp, "run")
        os.makedirs(t1); os.makedirs(t2)
        d2 = BG.gepatcht(KA.gepatcht(datei, t1, pins, srv.url), t2, data, unp, srv.url)
        shutil.rmtree(t1, ignore_errors=True)
        with socket.socket() as sk:
            sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
        PW = "Voll-" + os.urandom(4).hex()
        p, _cfg = KA.starte(d2, t2, port, PW)
        base = f"http://127.0.0.1:{port}"
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def req(path, d=None):
            hd = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode(), "Content-Type": "application/json", "Origin": base}
            r = urllib.request.Request(base + path, data=json.dumps(d).encode() if d is not None else None, headers=hd)
            try:
                with op.open(r, timeout=120) as x:
                    return x.status, json.loads(x.read() or b"{}")
            except urllib.error.HTTPError as e:
                return e.code, {}
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(t2, "log.txt")).read()[-3000:])
            try:
                if req("/api/karte")[0] == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        for api in ("/api/karte", "/api/karte/berg"):
            req(api, {"action": "install"})
            for _i in range(240):
                if req(api)[1].get("on"):
                    break
                time.sleep(0.5)
            ok(req(api)[1].get("on"), f"{api}: Test-Karte über HTTP geladen und installiert")
        time.sleep(2.5)
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KA.ARGS)
            aussen, errs = [], []
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, http_credentials={"username": "admin", "password": PW})
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark');localStorage.setItem('mw-sheet','page')}catch(e){}")
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:")) else (aussen.append(r.request.url[:120]), r.abort()))
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" and "dem dimension" in m.text else None)
            for welt, hk, rng, src in (("ch", "topo_hk", (400, 700), "relief"), ("berg", "bk-hk", (100, 4600), "dem")):
                pg.goto(base + ("/karte?welt=ch&lat=%s&lon=%s&z=13" % KA.SEON if welt == "ch" else "/karte?welt=berg"))
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && window.BK && BK.mode === '%s'" % welt, timeout=90000)
                farbe = "() => JSON.stringify(KQMAP.getPaintProperty('%s', 'line-color'))" % hk
                pg.evaluate("() => { try { localStorage.removeItem('mw-kq-hoehe'); } catch (e) {} KQ.setPref('topo'); window.N = 0; document.addEventListener('kq-ansicht', () => N++); }")
                pg.wait_for_timeout(1500)
                vor = pg.evaluate(farbe)
                ok(pg.evaluate("() => KQ.hoeheDa() && KQ.pref() !== 'hoehe' && KQ.hoeheArt() === 'linien' && !document.querySelector('#kq-skala:not([hidden])')"), f"{welt}: Ansicht möglich, ab Werk «linien», ohne «Höhe» keine Skala")
                pg.evaluate("() => KQ.setPref('hoehe')")
                pg.wait_for_function("() => KQMAP.getLayer('kq-hoehe') && KQ.hoeheBereich().join() !== '400,3000'", timeout=60000)
                pg.wait_for_function("() => KQMAP.loaded() && KQMAP.areTilesLoaded()", timeout=60000)
                B1 = pg.evaluate("() => KQ.hoeheBereich()")
                z = pg.locator("#kq-skala span").all_inner_texts()
                ok(rng[0] <= B1[0] < B1[1] <= rng[1] and len(z) == 4 and z[0] == str(B1[0]) and z[3] == f"{B1[1]} m", f"{welt}: Skala passt sich an: {z}")
                ok('"ele"' in pg.evaluate(farbe) and "#34c759" in pg.evaluate(farbe) and "#af82ff" in pg.evaluate(farbe) and pg.evaluate("() => N") == 1, f"{welt}: Linien in den Farben der Höhe, ein Ereignis «kq-ansicht»")
                box = pg.locator("#kq-map").bounding_box()
                pg.touchscreen.tap(box["x"] + 190, box["y"] + 190); pg.wait_for_timeout(1200)
                t = pg.inner_text("#kq-hoehe")
                ok(re.match(r"\d{3,4} m", t) and rng[0] - 1 <= int(t.split()[0]) <= rng[1], f"{welt}: Antippen zeigt die Höhe ({t})")
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, f"hoehe_{welt}_linien.png"))
                pg.evaluate("() => KQ.setHoeheArt('flaeche')"); pg.wait_for_timeout(800)
                ok(pg.evaluate("() => KQ.hoeheArt() === 'flaeche' && KQMAP.getPaintProperty('kq-hoehe', 'color-relief-opacity') > 0.5 && localStorage.getItem('mw-kq-hoehe') === 'flaeche' && N === 2") and '"ele"' not in pg.evaluate(farbe), f"{welt}: «Fläche»: Gelände gefärbt, Linien dunkel, gemerkt")
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, f"hoehe_{welt}_flaeche.png"))
                if welt == "berg":
                    ok(pg.evaluate("() => KQMAP.getPaintProperty('wc-wrz-l', 'line-color')") == "#e1e1e6", "berg: Schutzgebiete grau")
                pg.evaluate("() => document.body.classList.add('light')"); pg.wait_for_timeout(2500)
                ok(pg.evaluate("() => !!KQMAP.getLayer('kq-hoehe') && KQMAP.getPaintProperty('kq-hoehe', 'color-relief-opacity') === 0.62"), f"{welt}: hell im Betrieb: «Höhe» bleibt")
                pg.evaluate("() => document.body.classList.remove('light')"); pg.wait_for_timeout(2500)
                pg.evaluate("() => { if (BK.mode !== 'berg') K3.set(true); else if (BK.set3d) BK.set3d(true); else document.getElementById('bk-3d').click(); }")
                pg.wait_for_function("() => KQMAP.getTerrain() && KQMAP.getTerrain().source === '%s' && KQMAP.getPitch() > 30" % src, timeout=60000)
                ok(pg.evaluate("() => !!KQMAP.getLayer('kq-hoehe')"), f"{welt}: 3D mit «Höhe»")
                pg.evaluate("() => { if (BK.mode !== 'berg') K3.set(false); else if (BK.set3d) BK.set3d(false); else document.getElementById('bk-2d').click(); }"); pg.wait_for_timeout(1500)
                pg.evaluate("() => KQ.setPref('topo')")
                pg.wait_for_function("() => !KQMAP.getLayer('kq-hoehe') && KQMAP.getLayer('%s')" % hk, timeout=30000); pg.wait_for_timeout(500)
                ok(pg.evaluate(farbe) == vor and pg.locator("#kq-skala").is_hidden(), f"{welt}: zurück auf Topo: Linien wie vorher, Skala weg")
                if welt == "berg":
                    ok(pg.evaluate("() => KQMAP.getPaintProperty('wc-wrz-l', 'line-color')") == "#D55E00", "berg: Schutzgebiete wieder farbig")
            r = pg.evaluate("() => { const L = KQ.layers.relief, u = '/karte/t/' + L.key + '/relief/8/1/1.webp'; return Promise.all([fetch(u + '?f=1'), fetch(u)]).then(a => a.map(x => [x.status, x.headers.get('content-type')])); }")
            ok(r[0] == [200, "image/png"] and r[1][0] == 204, f"fehlende Relief-Kachel: mit ?f=1 eine flache Kachel, sonst leer ({r})")
            sk = pg.evaluate("() => [[355, 440], [850, 1850], [200, 215], [193, 4634], [1500, 1502]].map(a => { const s = KQ.hoeheSkala(...a); return s.lo <= a[0] && s.hi >= a[1] && s.hi - s.lo >= 45 && (s.hi - s.lo) % 3 === 0; })")
            ok(all(sk), "Skala: umfasst die Höhen, mindestens 45 m, durch drei teilbar")
            ok(not errs, "keine JS-Fehler" + (f" ({errs[:3]})" if errs else ""))
            ok(not aussen, "keine Anfrage nach aussen" + (f" ({aussen[:3]})" if aussen else ""))
            br.close()
    finally:
        if p:
            p.terminate()
            try:
                p.wait(20)
            except Exception:
                p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    FEHLER.extend(BG.FEHLER + KA.FEHLER)
    print("\n%s: %d Fehler" % ("OK" if not FEHLER else "FEHLER", len(FEHLER)), flush=True)
    for f in FEHLER:
        print("  ✗", f)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
