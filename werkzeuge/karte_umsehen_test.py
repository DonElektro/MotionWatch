#!/usr/bin/env python3
"""MoveEye: Test «Umsehen» auf der 3D-Karte (Teil 639zzzzzzj; Besitzer 23.12.2026).

  python3 werkzeuge/karte_umsehen_test.py [--web karte-web-2.zip] [--bilder ORDNER] [--datei X.py] [--teil 1/2] [--bremse 6]

Test-Karte Schweiz (Hügel von karten_test.py), Browser 390 × 844 und quer, Sensoren mit nachgestellten Werten:
  * Blickrichtung aus alpha / beta / gamma: hochkant, flach, quer; mit Nord (Android), mit Kompass (iPhone), ohne Nord
  * Sonne und Mond gegen bekannte Werte; Tagesbahn, Pfeil am Rand, «Ausrichten» speichert, «Abbrechen» stellt zurück
  * Knopf nur in 3D; Standort (auch ohne), Höhen-Regler, Zoom, Namen, Vollbild; Sensor und Standort aus im Hintergrund
  * ohne Erlaubnis / Sensor / https / Höhendaten: klare Meldung, «Ausrichten» öffnet nicht, keine falsche Höhe; quer auch ohne Vollbild
    (Höhen-Regler bedienbar, «Ausrichten» neben dem Ring, 5 Sprachen), Hochformat wie freigegeben
  * langsames Gerät (2 Bilder pro Sekunde): der Blick und die Höhe sind nach einer Sekunde am Ziel
  * × stellt die Karte wieder her; keine JS-Fehler, keine Anfrage nach aussen, der Standort geht nie an den Server
Teil 1 = Sensoren, Himmel, Höhe, Meldungen; Teil 2 = quer (3 Grössen × 5 Sprachen); ohne --teil beide. --bremse: Browser N-mal langsamer.
Gewartet wird auf den Zustand (bis zu einer Minute), nicht auf feste Zeiten: GitHub zeichnet die Karte nur etwa einmal pro Sekunde.
"""
import argparse
import base64
import json
import math
import os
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
import bergkarte_test as BG                              # noqa: E402  (Web-Paket)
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
    ap.add_argument("--teil", choices=("1/2", "2/2"))
    ap.add_argument("--bremse", type=float, default=1)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or KA.neueste_datei())
    print(f"Karte Umsehen · {os.path.basename(datei)}", flush=True)
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    tmp = tempfile.mkdtemp(prefix="mw_kumseh_")
    p = None
    try:
        web = BG.web_zip(a.web, tmp)
        P, rel, pins, _tiles = KA.dateien_bauen(tmp, web)
        srv = Srv()
        for f in pins.values():
            srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(rel, f["name"]), "rb").read()
        t2 = os.path.join(tmp, "run")
        os.makedirs(t2)
        d2 = KA.gepatcht(datei, t2, pins, srv.url)
        with socket.socket() as sk:
            sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
        PW = "Voll-" + os.urandom(4).hex()
        p, _cfg = KA.starte(d2, t2, port, PW)
        base = f"http://127.0.0.1:{port}"
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def req(path, d=None):
            hd = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode(), "Content-Type": "application/octet-stream" if isinstance(d, bytes) else "application/json", "Origin": base}
            r = urllib.request.Request(base + path, data=d if isinstance(d, bytes) else json.dumps(d).encode() if d is not None else None, headers=hd)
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
        for api in ("/api/karte",):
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
            pg = ctx.new_page(); pg.set_default_timeout(90000)
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" and "dem dimension" in m.text else None)
            if a.bremse > 1:
                ctx.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": a.bremse})
            LA, LO = KA.SEON

            def bis(js, arg=None, t=60):                    # wait for a state; the check after it says what is missing
                try:
                    pg.wait_for_function(js, arg=arg, timeout=t * 1000)
                except Exception:
                    print(f"    (nach {t} s nicht erreicht: {js[:90]})", flush=True)
            am_ziel = "([y, p]) => { const S = KU.st, d = ((S.yaw * 57.29578 - y + 180) % 360 + 360) % 360 - 180; return Math.abs(d) < 0.4 && Math.abs(S.pit * 57.29578 - p) < 0.4; }"
            hoehe_da = "() => KU.st.h === KU.st.ht"
            anfragen = []
            pg.on("request", lambda r: anfragen.append(r.url + " " + (r.post_data or "")))
            ori = lambda al, be, ga=0, art="nord": pg.evaluate("""([a, b, c, art]) => { clearInterval(window.OI); OI = setInterval(() => { const e = art === 'nord' ? new DeviceOrientationEvent('deviceorientationabsolute', {alpha: a, beta: b, gamma: c, absolute: true})
                : art === 'ohne' ? new DeviceOrientationEvent('deviceorientation', {alpha: a, beta: b, gamma: c}) : Object.assign(new Event('deviceorientation'), {alpha: a, beta: b, gamma: c, webkitCompassHeading: art}); dispatchEvent(e); }, 30); }""", [al, be, ga, art])
            stand = "() => { const S = KU.st; return S && [S.gyro, ((S.yaw * 57.29578) % 360 + 360) % 360, S.pit * 57.29578, S.h, S.la, S.lo, S.fov]; }"
            offen = "() => window.KU && KU.st && !document.getElementById('ku').classList.contains('laden')"
            lage_ = "() => { const c = KQMAP.getCenter(); return [c.lng, c.lat, KQMAP.getZoom(), KQMAP.getPitch(), KQMAP.getBearing(), KQMAP.getMaxPitch(), KQMAP.getVerticalFieldOfView(), KQMAP.getPixelRatio(), JSON.stringify(KQMAP.getTerrain()), KQMAP.dragPan.isEnabled(), KQMAP.getStyle().layers.filter(l => (l.layout || {}).visibility !== 'none').length].map(v => typeof v === 'number' ? +v.toFixed(4) : v); }"
            grad = lambda x, y: abs((x - y + 180) % 360 - 180)
            ctx.grant_permissions(["geolocation", "accelerometer", "gyroscope", "magnetometer"], origin=base)
            ctx.set_geolocation({"latitude": LA, "longitude": LO, "accuracy": 8})
            if a.teil != "2/2":
                pg.goto(base + f"/karte?welt=ch&lat={LA + 0.01}&lon={LO + 0.01}&z=13")
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && document.getElementById('ku-b')", timeout=90000)
                B_ = pg.evaluate("() => [[0, 90, 0, 0], [90, 90, 0, 0], [0, 45, 0, 0], [30, 5, 0, 0], [0, 135, 0, 0], [0, 0, -90, 90], [0, 0, 90, -90]].map(a => KU.blick(...a).map(v => Math.round(v * 57.29578)))")
                ok(B_[0] == [0, 0] and B_[1] == [-90, 0] and B_[2] == [0, -45] and B_[3] == [-30, -85] and B_[4] == [0, 45], f"Blick aus dem Sensor, hochkant: {B_[:5]}")
                ok(all(b[1] == 0 for b in B_[5:]) and B_[5][0] == 90 and B_[6][0] == -90, f"Blick aus dem Sensor, quer: {B_[5:]}")
                H_ = pg.evaluate("() => ['2026-12-23T11:10:00Z', '2026-06-21T11:20:00Z', '2026-12-23T19:00:00Z'].map(t => { const z = +new Date(t), a = KU.sonne(z, 46.665, 8.045), b = KU.mond(z, 46.665, 8.045); return [a.az, a.al, b.az, b.al, b.hell]; })")
                ok(grad(H_[0][0], 175.89) < 0.1 and abs(H_[0][1] - 19.85) < 0.1 and grad(H_[1][0], 174.40) < 0.3 and abs(H_[1][1] - 66.70) < 0.1, f"Sonne: {H_[0][0]:.2f}° / {H_[0][1]:.2f}°, im Sommer {H_[1][1]:.2f}° hoch")
                ok(grad(H_[2][2], 88.6) < 0.3 and abs(H_[2][3] - 37.4) < 0.3 and H_[2][4] > 0.98, f"Mond: {H_[2][2]:.1f}° / {H_[2][3]:.1f}°, voll")
                ok(pg.evaluate("() => document.getElementById('ku-b').hidden"), "2D: kein Knopf «Umsehen»")
                pg.evaluate("() => K3.set(true)"); pg.wait_for_function("() => !document.getElementById('ku-b').hidden && !!KQMAP.getTerrain() && KQMAP.getPitch() > 59.9 && Math.abs(KQMAP.getBearing() + 20) < 0.1 && !KQMAP.isMoving()", timeout=30000); pg.wait_for_timeout(1500)   # 3D tilts only when the relief is there (639zzzzzz: 0.5 to 6 s later): «vorher» is the tilted map, not one that is still flat
                ok(pg.inner_text("#ku-b") == "Umsehen" and pg.locator("#ku-b").bounding_box()["height"] >= 44, "3D: Knopf «Umsehen»")
                N_ = pg.evaluate("() => KU.liste()")
                ok({"Seon", "Zürich", "Matterhorn"} <= {n[0] for n in N_} and not {"Zürichsee", "Bahnhofstrasse"} & {n[0] for n in N_}, f"Liste der Namen für die ganze Karte ({len(N_)})")
                pg.evaluate("([a, b]) => { KU.liste = async () => [['Probehorn', 'g', a + 0.03, b, 900, 700], ['Hinterstock', 'g', a - 0.2, b, 460, 700], ['Probedorf', 'd', a + 0.02, b + 0.001, 0, 600]]; KU.jetzt = () => +new Date('2026-12-23T11:10:00Z'); }", [LA, LO])
                vor = pg.evaluate(lage_); ori(0, 88)
                pg.click("#ku-b"); pg.wait_for_function(offen, timeout=120000)
                bis(am_ziel, [3.3, -2]); bis("() => document.getElementById('ku-n').innerText.includes('Probehorn')"); S = pg.evaluate(stand)
                ok(S[0] and grad(S[1], 3.3) < 1 and abs(S[2] + 2) < 1 and S[3] == 120, f"Handy steuert: Nord (mit Missweisung) {S[1]:.1f}°, Neigung {S[2]:.1f}°, 120 m")
                ok(abs(S[4] - LA) < 1e-5 and abs(S[5] - LO) < 1e-5, "steht am eigenen Standort, nicht in der Kartenmitte")
                t_ = pg.inner_text("#ku-n")
                ok("Probehorn" in t_ and "900 m · 3,3 km" in t_ and "Hinterstock" not in t_, "Gipfel mit Höhe und Entfernung, hinter dem Rücken keiner")
                ok("m ü. M." in pg.inner_text("#ku-i") and "120 m über Boden" in pg.inner_text("#ku-i"), pg.inner_text("#ku-i").replace("\n", " / "))
                ok("Sonne" in pg.inner_text("#ku-p"), "Pfeil am Rand: " + pg.inner_text("#ku-p"))
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "umsehen_nord.png"))
                ori(90, 60); bis(am_ziel, [273.3, -30]); S = pg.evaluate(stand)
                ok(grad(S[1], 273.3) < 1 and abs(S[2] + 30) < 1, f"nach Westen und 30° hinunter ({S[1]:.1f}° / {S[2]:.1f}°)")
                z = pg.evaluate("""async () => { const S = KU.st, r0 = window.requestAnimationFrame; let q = null; window.requestAnimationFrame = f => /bild\\(S/.test(String(f)) ? (q = f, 0) : r0.call(window, f);
                    while (!q) await new Promise(r => setTimeout(r, 20)); const y = S.yaw, p = S.pit, ht = S.ht; S.yaw = y + 1; S.pit = p + 0.3; S.ht = 1000; const t = S.t; q(t + 500); q(t + 1000);
                    const e = [Math.abs(S.yaw - y) * 57.29578, Math.abs(S.pit - p) * 57.29578, S.h]; S.ht = ht; window.requestAnimationFrame = r0; r0.call(window, q); return e; }""")
                ok(z[0] < 0.2 and z[1] < 0.2 and z[2] == 1000, f"langsames Gerät, 2 Bilder pro Sekunde: nach 1 s am Ziel (Rest {z[0]:.2f}° / {z[1]:.2f}°, Höhe {z[2]:.0f} von 1000 m)"); bis(hoehe_da)
                r_ = pg.locator("#ku-r").bounding_box(); pg.touchscreen.tap(r_["x"] + 34, r_["y"] + 27); bis("() => KU.st.ht === 1000 && KU.st.h === 1000 && document.getElementById('ku-i').innerText.includes('1000 m')")
                ok(pg.evaluate(stand)[3] == 1000 and "1000 m" in pg.inner_text("#ku-i"), "Regler ganz oben: 1000 m")
                pg.touchscreen.tap(r_["x"] + 34, r_["y"] + r_["height"] - 27); bis("() => KU.st.ht === 2 && KU.st.h === 2")
                ok(pg.evaluate(stand)[3] == 2, "Regler ganz unten: 2 m")
                pg.evaluate("() => KU.jetzt = () => +new Date('2026-12-23T11:10:00Z')"); ori(190, 110); bis(am_ziel, [173.3, 20])
                pg.click("#ku-a"); pg.wait_for_timeout(500)
                ok("Nicht direkt in die Sonne schauen" in pg.inner_text("#ku-z"), "«Ausrichten» mit Hinweis")
                m_ = pg.locator("#kq-map").bounding_box(); y_ = m_["y"] + m_["height"] * 0.4
                ziehen = lambda d: (pg.mouse.move(150, y_), pg.mouse.down(), pg.mouse.move(150 + d, y_, steps=4), pg.mouse.up(), pg.wait_for_timeout(1200))
                f0 = pg.evaluate("() => KU.st.fin"); ziehen(60); f1 = pg.evaluate("() => KU.st.fin")
                pg.click("#ku-z button:nth-of-type(2)"); f2 = pg.evaluate("() => KU.st.fin"); ok(abs(f1 - f0) > 0.05 and f2 == f0, f"«Abbrechen» stellt die Richtung zurück ({f0:.3f} / {f1:.3f} / {f2:.3f})")
                pg.wait_for_timeout(400); pg.click("#ku-a"); ziehen(60); pg.click("#ku-j"); pg.wait_for_timeout(300)
                ok(abs(float(pg.evaluate("() => localStorage.getItem('mw-um-nord')")) - f1) < 0.02 and "gespeichert" in pg.inner_text("#ku-w"), "«Stimmt» speichert die Richtung")
                pg.evaluate("() => { localStorage.setItem('mw-um-nord', '0'); KU.st.fin = 0; }")
                pg.evaluate("() => { window.EN = 0; const r = navigator.geolocation.clearWatch.bind(navigator.geolocation); navigator.geolocation.clearWatch = i => { EN++; r(i); }; Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); }")
                ok(pg.evaluate("() => !KU.st.hoer && KU.st.wid == null && EN === 1"), "im Hintergrund: Sensor und Standort aus")
                pg.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"); pg.wait_for_timeout(800)
                ok(pg.evaluate("() => !!KU.st.hoer && KU.st.wid != null && !!KU.st.roh"), "zurück: beide wieder an")
                pg.click("#ku-g"); pg.wait_for_timeout(200); ok(pg.evaluate(stand)[0] is False and pg.inner_text("#ku-g").endswith("aus"), "«Handy bewegen» aus")
                ori(50, 60, 0, 90); pg.click("#ku-g"); bis(am_ziel, [93.3, -30]); S = pg.evaluate(stand)
                ok(grad(S[1], 93.3) < 1.5 and abs(S[2] + 30) < 1, f"iPhone-Kompass 90° → {S[1]:.1f}°")
                pg.click("#ku-g"); pg.evaluate("() => KU.schau(200, -10, 120)"); ori(77, 80, 0, "ohne"); pg.click("#ku-g"); bis("() => KU.st.gyro && !!KU.st.roh"); pg.wait_for_timeout(2500); S = pg.evaluate(stand)
                ok(S[0] and grad(S[1], 200) < 2, f"ohne Nord: bleibt, wo der Blick war ({S[1]:.1f}°)")
                pg.click("#ku-x"); pg.wait_for_timeout(1500); nach = pg.evaluate(lage_)
                ok(nach == vor and pg.evaluate("() => !document.getElementById('ku') && !KU.st && !document.getElementById('kq-map').classList.contains('ku-an')"), "nach × ist die Karte wie vorher" + ("" if nach == vor else f" ({vor} / {nach})"))
                z_ = [u for u in anfragen if ("%.3f" % LA) in u or ("%.3f" % LO) in u]
                ok(not [u for u in z_ if "/karte?" not in u], f"der Standort geht nicht an den Server {z_[:2]}")
                ctx.clear_permissions(); ctx.grant_permissions(["accelerometer", "gyroscope", "magnetometer"], origin=base)
                pg.set_viewport_size({"width": 844, "height": 390}); pg.evaluate("() => clearInterval(window.OI)"); pg.evaluate("() => document.getElementById('kq-full').click()"); pg.wait_for_timeout(1200)
                pg.click("#ku-b"); pg.wait_for_function(offen, timeout=120000); pg.wait_for_timeout(700)
                ok("Mitte der Karte" in pg.inner_text("#ku-w"), "ohne Standort: Hinweis und Kartenmitte")
                pg.wait_for_timeout(3000); ok(pg.evaluate(stand)[0] is False and "Bewegungssensor" in pg.inner_text("#ku-w"), "ohne Sensor: Hinweis, der Finger steuert")
                y0 = pg.evaluate(stand); pg.mouse.move(300, 200); pg.mouse.down(); pg.mouse.move(240, 230, steps=4); pg.mouse.up(); pg.wait_for_timeout(500); y1 = pg.evaluate(stand)
                ok(grad(y1[1], y0[1]) > 3 and y1[2] > y0[2] + 2, "Finger dreht und neigt")
                U_ = pg.evaluate("() => { const R = i => document.getElementById(i).getBoundingClientRect(), L = ['ku-x', 'ku-k', 'ku-i', 'ku-g', 'ku-a', 'ku-r'].map(R); return L.every(r => r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight) && L.every((r, i) => L.every((q, j) => i >= j || r.right <= q.left + 1 || q.right <= r.left + 1 || r.bottom <= q.top + 1 || q.bottom <= r.top + 1)); }")
                ok(U_, "quer im Vollbild: alles im Bild, nichts übereinander")
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "umsehen_quer.png"))
                pg.keyboard.press("Escape"); pg.wait_for_timeout(800); ok(pg.evaluate("() => !KU.st"), "Esc schliesst")
            pg.set_viewport_size({"width": 390, "height": 844}); pg.goto(base + "/manifest.webmanifest"); pg.evaluate("() => localStorage.removeItem('mw-kq-3d')"); pg.goto(base + "/karte?welt=ch&umsehen=1")
            pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && document.getElementById('ku-b') && !document.getElementById('ku-b').hidden", timeout=90000)
            y_ = pg.locator("#ku-b").bounding_box()["y"]; ok(0 < y_ < 800, f"/karte?welt=ch&umsehen=1: 3D an, Knopf im Bild (y = {y_:.0f})")
            # 5.29.0: Meldungen ohne Erlaubnis / https / Höhendaten, «Ausrichten» nur mit Sensor, quer ohne Vollbild
            def auf():
                pg.click("#ku-b"); pg.wait_for_function(offen, timeout=120000); pg.wait_for_timeout(500)

            def zu():
                pg.click("#ku-x"); pg.wait_for_timeout(900)
            teil = """() => { const r = i => { const e = document.getElementById(i); if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }, S = KU.st, B = r('ku');
                return {ziel: S.box.classList.contains('ziel'), w: S.w.innerText, t: ['ku-x', 'ku-k', 'ku-i', 'ku-g', 'ku-a', 'ku-r'].map(r), z: r('ku-z'), box: B, m: [B[0] + S.W / 2, B[1] + S.H / 2], weg: S.r.clientHeight - 52, kl: S.box.className, um: [...S.box.querySelectorAll('#ku-z button')].map(b => b.scrollWidth - b.clientWidth)}; }"""
            frei = lambda L: all(x[2] <= y[0] + 1 or y[2] <= x[0] + 1 or x[3] <= y[1] + 1 or y[3] <= x[1] + 1 for i, x in enumerate(L) for y in L[i + 1:])
            ctx.grant_permissions(["geolocation", "accelerometer", "gyroscope", "magnetometer"], origin=base)
            pg.evaluate("() => { clearInterval(window.OI); localStorage.setItem('mw-um-nord', '0.1234'); KU.jetzt = () => +new Date('2026-12-23T11:10:00Z'); DeviceOrientationEvent.requestPermission = async () => 'denied'; }")
            pg.evaluate("([a, b]) => { KU.liste = async () => [['Probehorn', 'g', a - 0.03, b - 0.02, 900, 700], ['Probedorf', 'd', a - 0.02, b + 0.001, 0, 600]]; }", [LA, LO])
            if a.teil != "2/2":
                auf(); u = pg.evaluate(teil)
                ok("nicht erlaubt" in u["w"] and "neu öffnen" in u["w"] and "«Erlauben»" in u["w"], "ohne Erlaubnis: die Meldung sagt, was zu tun ist")
                # side by side - only where the font of the computer leaves no room (GitHub: 161 + 186 of 364), the height stands one line higher
                platz = lambda v: v["t"][2][2] - v["t"][2][0] + v["t"][3][2] - v["t"][3][0] <= v["box"][2] - v["box"][0] - 26
                hoch = lambda v: v["kl"] == ("" if platz(v) else "eng") and abs(v["box"][3] - v["t"][2][3] - (26 if platz(v) else 78)) < 1 and abs(v["box"][3] - v["t"][3][3] - 26) < 1
                ok(hoch(u) and abs(u["t"][5][1] - u["box"][1] - 100) < 1 and abs(u["box"][3] - u["t"][4][3] - 78) < 1 and frei(u["t"]), f"Hochformat unverändert (Regler, Knöpfe übereinander; {u['kl']!r}, Kasten {[round(q) for q in u['box']]}, {[[round(q) for q in t] for t in u['t']]})")
                pg.evaluate("""() => { document.head.insertAdjacentHTML('beforeend', '<style id="schmal">#ku .k,#ku .k b,#ku button{letter-spacing:-1px!important}</style>'); KU.st.gross(); }"""); v = pg.evaluate(teil)
                ok(v["kl"] == "" and platz(v) and hoch(v) and frei(v["t"]), "Hochformat mit schmaler Schrift: Höhe und «Handy bewegen» nebeneinander wie freigegeben"); pg.evaluate("() => { document.getElementById('schmal').remove(); KU.st.gross(); }")
                # a wider system font, the longest height, every language: the height never lies under «Handy bewegen» (GitHub 23.12.2026)
                eng = []
                for sp in ("fr", "it", "rm", "en", "de"):
                    pg.evaluate("""l => { LANG = l; if (!document.getElementById('breit')) document.head.insertAdjacentHTML('beforeend', '<style id="breit">#ku .k,#ku .k b,#ku button{font-family:"DejaVu Sans",Verdana,sans-serif!important}</style>'); KU.st.gb.textContent = ''; }""", sp)
                    pg.click("#ku-g", force=True); bis("() => /[a-z]/.test(KU.st.gb.textContent)", t=20); pg.evaluate("() => KU.schau(200, -10, 1000)"); pg.wait_for_timeout(300); v = pg.evaluate(teil)
                    if not (frei(v["t"]) and v["t"][2][3] - v["t"][2][1] < 70):
                        eng.append((sp, [[round(q) for q in t] for t in v["t"][2:4]]))
                ok(not eng, f"Hochformat mit breiter Schrift, 1000 m, 5 Sprachen: nichts übereinander {eng or ''}"); pg.evaluate("() => { document.getElementById('breit').remove(); KU.st.gross(); }")
                pg.wait_for_timeout(5200); pg.click("#ku-a"); pg.wait_for_timeout(500); u = pg.evaluate(teil)
                ok(not u["ziel"] and "nicht erlaubt" in u["w"] and pg.evaluate("() => localStorage.getItem('mw-um-nord')") == "0.1234", "«Ausrichten» ohne Erlaubnis: nur die Meldung, nichts gespeichert")
                zu(); pg.evaluate("() => { delete DeviceOrientationEvent.requestPermission; }")
                auf(); pg.wait_for_timeout(3000); pg.click("#ku-a"); pg.wait_for_timeout(600); a0 = pg.evaluate(teil)["ziel"]; pg.wait_for_timeout(2600); u = pg.evaluate(teil)
                ok(not a0 and not u["ziel"] and "Kein Bewegungssensor" in u["w"], "«Ausrichten» ohne Sensor: nur die Meldung"); zu()
                pg.evaluate("() => Object.defineProperty(window, 'isSecureContext', {value: false, configurable: true})")
                auf(); w_ = pg.evaluate(teil)["w"]; pg.wait_for_timeout(5200); pg.click("#ku-a"); pg.wait_for_timeout(400); u = pg.evaluate(teil)
                ok("verschlüsselten Zugang" in u["w"] and not u["ziel"], f"ohne https: Meldung, «Ausrichten» öffnet nicht ({w_[:40]})"); zu()
                pg.evaluate("() => Object.defineProperty(window, 'isSecureContext', {value: true, configurable: true})")
                pg.evaluate("() => { window.HA = [KQ.hoeheAt, KQ.hoeheFeld]; KQ.hoeheAt = async () => null; KQ.hoeheFeld = async () => () => null; }"); auf(); i_ = pg.inner_text("#ku-i")
                ok(i_.startswith("– m ü. M.") and "120 m über Boden" in i_ and not pg.evaluate("() => KU.st.nah.length"), "ohne Höhendaten keine falsche Höhe: " + i_.replace("\n", " / ")); zu()
                pg.evaluate("() => { [KQ.hoeheAt, KQ.hoeheFeld] = HA; localStorage.setItem('mw-um-nord', '0'); }")
            if a.teil != "1/2":
                pg.evaluate("() => { delete DeviceOrientationEvent.requestPermission; localStorage.setItem('mw-um-nord', '0'); }")
                for sp in ("de", "fr", "it", "rm", "en"):
                    pg.evaluate("(l) => { LANG = l; }", sp); ori(190, 109); steht = False
                    for w_, h_, voll in ((844, 390, False), (667, 375, False), (844, 390, True)):
                        pg.set_viewport_size({"width": w_, "height": h_}); wo_ = f"quer {w_} × {h_}" + (" Vollbild" if voll else "")
                        if voll:
                            pg.evaluate("() => document.getElementById('kq-full').click()"); bis("() => document.getElementById('kq-map').classList.contains('kq-fs')")
                        pg.wait_for_timeout(900)
                        if not steht:
                            auf(); steht = True
                        bis("() => { const S = KU.st, v = S.map.getCanvas(); return S.gyro && !!S.roh && S.W === v.clientWidth && S.H === v.clientHeight && S.box.classList.contains('quer') && Math.abs(S.box.clientWidth - S.W) < 2; }")
                        u = pg.evaluate(teil)
                        ok(u["weg"] >= (90 if not voll else 100) and frei(u["t"]) and all(t[0] >= u["box"][0] and t[1] >= u["box"][1] and t[2] <= u["box"][2] and t[3] <= u["box"][3] for t in u["t"]), f"{wo_} {sp}: Regler {u['weg']:.0f} Punkte Weg, nichts übereinander")
                        ok("eng" not in u["kl"].split() and abs(u["box"][3] - u["t"][2][3] - 26) < 1, f"{wo_} {sp}: die Höhe steht unten neben den Knöpfen")
                        if sp == "de":
                            r_ = u["t"][5]; W = []
                            for y in (r_[1] + 27, r_[3] - 27):
                                v_ = pg.evaluate("() => KU.st.ht"); pg.mouse.click(r_[0] + 34, y); bis("v => KU.st.ht !== v && KU.st.h === KU.st.ht", v_); W.append(pg.evaluate(stand)[3])     # (the view glides there)
                            ok(W == [1000, 2], f"{wo_}: Regler oben / unten = {W}")
                            pg.evaluate("() => KU.schau(170, 8, 120)")
                            if a.bilder:
                                pg.wait_for_timeout(900); pg.screenshot(path=os.path.join(a.bilder, f"umsehen_regler_{w_}{'_voll' if voll else ''}.png"))
                            pg.click("#ku-g"); bis("() => KU.st.gyro && !!KU.st.roh")
                        pg.click("#ku-a"); bis("() => KU.st.box.classList.contains('ziel')", t=20); u = pg.evaluate(teil); z, m = u["z"], u["m"]
                        ok(u["ziel"] and z and z[2] <= m[0] - 28 and z[1] >= u["t"][1][3] and z[3] <= u["box"][3] and max(u["um"]) <= 0, f"{wo_} {sp}: «Ausrichten» neben dem Ring, Ziellinie frei ({[round(q) for q in z or []]}, Mitte {[round(q) for q in m]})")
                        if a.bilder and sp in ("de", "fr"):
                            pg.screenshot(path=os.path.join(a.bilder, f"umsehen_ausrichten_{w_}{'_voll' if voll else ''}_{sp}.png"))
                        pg.click("#ku-z button:nth-of-type(2)")
                        if sp == "de" or voll:                  # German: opened anew in each size; the others stay open while the size changes
                            zu(); steht = False
                    pg.evaluate("() => document.getElementById('kq-full').click()"); bis("() => !document.getElementById('kq-map').classList.contains('kq-fs')")
            pg.evaluate("() => { LANG = 'de'; clearInterval(window.OI); }")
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
