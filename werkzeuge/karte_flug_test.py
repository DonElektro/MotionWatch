#!/usr/bin/env python3
"""MoveEye: Test «Tour abspielen» auf /karte (Teil 639zzzzzzi, Uhrzeiten in 639zzx; Besitzer 23.12.2026).

  python3 werkzeuge/karte_flug_test.py [--web karte-web-2.zip] [--bilder ORDNER] [--datei X.py]

Erfundene Touren auf den Test-Karten (Hügel von karten_test.py, Tal von bergkarte_test.py), Browser 390 × 844:
  * GPX mit Uhrzeiten, Pause, GPS-Ausreisser und Zittern: Weg, Tempo und Farbskala stimmen; ohne Uhrzeiten rot, ohne Tempo und Skala
  * Kamera: nie im Berg, dreht ohne Sprung; Knöpfe verschwinden nach 3 s, Antippen holt sie zurück; Spulen, Tempo, Vollbild, «Bewegung reduzieren»
  * Orte beim Vorbeiflug, Schutzgebiete ausgeblendet; × stellt alles wieder her; ausserhalb: «keine 3D-Höhendaten»
  * keine JS-Fehler, keine Anfrage nach aussen
"""
import argparse
import base64
import json
import math
import os
import random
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


def gpx(la0, lo0, r=700, zeit=True, stoerung=True, form=2.4):
    """an invented round tour: 1.2 m/s, the second half 2.0 m/s, a rest of 10 minutes, one GPS error of 600 m, trembling of 1.5 m"""
    z = random.Random(5)
    kx, ky = 111195 * math.cos(math.radians(la0)), 111195
    f = lambda a: (la0 + r * math.sin(a) * (1 + 0.25 * math.cos(3 * a)) / ky, lo0 + form * r * math.cos(a) * (1 + 0.2 * math.sin(2 * a)) / kx / 1.6)
    C = [f(2 * math.pi * i / 4000) for i in range(4001)]
    D = [0.0]
    for a, b in zip(C, C[1:]):
        D.append(D[-1] + math.hypot((a[0] - b[0]) * ky, (a[1] - b[1]) * kx))
    out, s, t, i, pause = [], 0.0, 0, 0, False
    g = lambda m: z.gauss(0, m) if stoerung else 0.0
    while s < D[-1]:
        while D[i + 1] < s:
            i += 1
        p = C[i]
        out.append((p[0] + g(1.5) / ky, p[1] + g(1.5) / kx, t))
        if stoerung and len(out) == 60:
            out.append((p[0] + 600 / ky, p[1], t + 1))
        if not pause and s > D[-1] * 0.25:
            pause = True
            for _ in range(120):
                t += 5; out.append((p[0] + g(2.5) / ky, p[1] + g(2.5) / kx, t))
        s += (1.2 if s < D[-1] / 2 else 2.0) * 4; t += 4
    ts = lambda q: "<time>2026-07-01T%02d:%02d:%02dZ</time>" % (8 + q // 3600, q // 60 % 60, q % 60) if zeit else ""
    return ("<gpx><metadata><name>Erfunden</name></metadata><trk><trkseg>" + "".join('<trkpt lat="%.6f" lon="%.6f">%s</trkpt>' % (a, b, ts(q)) for a, b, q in out)
            + "</trkseg></trk></gpx>").encode(), D[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei")
    ap.add_argument("--web")
    ap.add_argument("--bilder")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or KA.neueste_datei())
    print(f"Karte Flug · {os.path.basename(datei)}", flush=True)
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    tmp = tempfile.mkdtemp(prefix="mw_kflug_")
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
            auf = "() => { const k = document.getElementById('kf'); return k && !k.classList.contains('laden'); }"
            lage_ = "() => { const c = KQMAP.getCenter(); return [c.lng, c.lat, KQMAP.getZoom(), KQMAP.getPitch(), KQMAP.getBearing(), KQMAP.getMaxPitch(), !!KQMAP.getTerrain(), KQMAP.getStyle().layers.length, KQMAP.dragPan.isEnabled(), KQMAP.getPixelRatio()].map(v => typeof v === 'number' ? +v.toFixed(4) : v); }"

            def warte(js, sek=30):
                """auf einen Zustand der Seite warten -> True / False (statt nach fester Zeit einmal nachzuschauen). evaluate bekommt immer
                eine Antwort; wait_for_function gibt auf, ohne gefragt zu haben, wenn ein Bild länger dauert als die Zeitgrenze"""
                ende, n = time.time() + sek, 0
                while True:
                    if pg.evaluate(js):
                        return True
                    n += 1
                    if n >= 4 and time.time() > ende:
                        return False
                    pg.wait_for_timeout(250)

            def tippe(sel, fertig, mal=4):
                """Knopf auf der Flug-Ansicht antippen, bis «fertig» gilt. Nach jedem Sprung (KF.zu) lädt und malt die 3D-Karte neu, auf dem
                Prüfrechner (Software-3D) Sekunden pro Bild. pg.click wartet in mehreren Schritten auf die Seite (ruhig, hinrollen, Treffer)
                und lief so in die Zeitgrenze (CI 51558376878; der Knopf war da, der Flug angehalten). Darum ein echter Tipp auf die Stelle
                des Knopfs, dann auf die Wirkung warten. Wäre er verdeckt oder weg, bliebe die Wirkung aus = rot. Nochmals getippt wird
                nur, solange sich nichts getan hat (sind die Knöpfe im Flug ausgeblendet, holt sie der erste Tipp zurück)."""
                for i in range(mal):
                    b = pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
                    if b:
                        pg.touchscreen.tap(*b)
                    if warte(fertig, 10 if i < mal - 1 else 30):
                        return True
                    print(f"  Hinweis: {sel}: Tipp {i + 1} ohne Wirkung", flush=True)
                return False
            bm = req("/api/karte/berg")[1]
            for welt in ("ch", "berg"):
                pg.goto(base + "/karte?welt=" + welt)
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && window.BK && BK.mode === '%s'" % welt, timeout=90000)
                mitte = (KA.SEON[0] - 0.004, KA.SEON[1] + 0.009) if welt == "ch" else pg.evaluate("() => { const b = BK.meta.bounds; return [(b[1] + b[3]) / 2, (b[0] + b[2]) / 2]; }")
                g_, m_ = gpx(mitte[0], mitte[1], r=700 if welt == "ch" else 500)
                j = req("/api/touren/import?name=probe.gpx", g_)[1]
                tid = (j.get("tour") or {}).get("id") or ""
                F = req("/api/touren?flug=1&id=" + tid)[1].get("flug") or {}
                v = F.get("v") or [0]
                n = len(v)
                h1, h2 = sorted(v[n // 10:n * 4 // 10])[n * 3 // 20], sorted(v[n * 6 // 10:n * 9 // 10])[n * 3 // 20]
                ok(abs(F["m"] - m_) < 0.03 * m_, f"{welt}: Weg {F['m']} m statt {m_:.0f} m (Pause, Ausreisser und Zittern heraus)")
                ok(abs(h1 - 4.32) < 0.45 and abs(h2 - 7.2) < 0.6 and max(v) < 11 and min(v) > 2, f"{welt}: Tempo {h1} / {h2} km/h, höchstens {max(v)}, mindestens {min(v)}")
                ok(F["sk"][0] <= 4 and 7 <= F["sk"][1] <= 10 and all(isinstance(q, int) for q in F["sk"]), f"{welt}: Farbskala {F['sk']}")
                pg.goto(base + f"/karte?welt={welt}&tour={tid}")
                pg.wait_for_selector("#kf-los", timeout=90000)
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded()", timeout=90000); pg.wait_for_timeout(1500)
                wc = "() => KQMAP.getStyle().layers.filter(l => /^(wc-|kt-[cl]$)/.test(l.id) && (l.layout || {}).visibility !== 'none').map(l => l.id).join()"
                vor, wv = pg.evaluate(lage_), pg.evaluate(wc)
                pg.click("#kf-los"); pg.wait_for_function(auf, timeout=150000)
                ok(pg.evaluate("() => KF.st.laeuft && !!KQMAP.getLayer('kf-linie') && !!KQMAP.getTerrain() && KQMAP.getPitch() > 10"), f"{welt}: der Flug läuft in 3D")
                ok(pg.evaluate(wc) == "", f"{welt}: Schutzgebiete und die alte Linie sind ausgeblendet (vorher {wv[:40]})")
                if welt == "ch":
                    pg.wait_for_function("() => document.getElementById('kf').classList.contains('leer')", timeout=30000)
                    pg.wait_for_timeout(500)
                    ok(pg.evaluate("() => ['kf-x', 'kf-f', 'kf-p', 'kf-s'].every(i => getComputedStyle(document.getElementById(i)).pointerEvents === 'none') && ['kf-i', 'kf-k', 'kf-h'].every(i => getComputedStyle(document.getElementById(i)).opacity === '1')"), "nach 3 s sind nur die Knöpfe weg")
                    # mitschreiben statt nachschauen: bei langsamen Bildern sind die 3 s vorbei, bevor der Test wieder fragen kann
                    pg.evaluate("""() => { const k = document.getElementById('kf'); window.kfDa = false; new MutationObserver((_m, o) => { if (k.classList.contains('leer')) return;
                        o.disconnect(); window.kfDa = ['kf-x', 'kf-f', 'kf-p', 'kf-s'].every(i => getComputedStyle(document.getElementById(i)).pointerEvents !== 'none'); }).observe(k, {attributes: true, attributeFilter: ['class']}); }""")
                    pg.touchscreen.tap(195, 300)
                    ok(warte("() => window.kfDa"), "Antippen holt die Knöpfe zurück")
                pg.evaluate("() => KF.zu(0.5)")
                tx = pg.inner_text("#kf-i").split("\n")
                ok(tx[0].endswith("km/h") and "," in tx[0] and tx[1].endswith(" m") and " von " in tx[2] and tx[2].endswith("km"), f"{welt}: Tempo, Höhe, Kilometer: {tx}")
                K = pg.evaluate("""() => { const S = KF.st, B = S.B, o = {berg: 1e9, dreh: 0, steil: [90, 0]}; for (let i = 0; i <= B.n; i++) { const h = S.H(B.cla[i], B.clo[i]); if (h != null) o.berg = Math.min(o.berg, B.cal[i] - h * KQMAP.getTerrain().exaggeration);
                    if (i) o.dreh = Math.max(o.dreh, Math.abs(B.W[i] - B.W[i - 1]) * 4 * 180 / Math.PI); o.steil = [Math.min(o.steil[0], B.E[i]), Math.max(o.steil[1], B.E[i])]; } o.sek = S.sek; o.plan = S.plan.map(q => q.o[0]); return o; }""")
                ok(K["berg"] > 60 and K["dreh"] < 45 and K["steil"][1] < 76 and 60 <= K["sek"] <= 180, f"{welt}: Kamera über dem Gelände ({K['berg']:.0f} m), dreht höchstens {K['dreh']:.0f}°/s, {K['sek']} s")
                if a.bilder:
                    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(a.bilder, f"flug_{welt}.png"))
                bx = pg.locator("#kf-h").bounding_box()
                pg.touchscreen.tap(bx["x"] + 10 + (bx["width"] - 20) * 0.25, bx["y"] + 30); pg.wait_for_timeout(300)
                ok(abs(pg.evaluate("() => KF.st.u") - 0.25) < 0.02, f"{welt}: Antippen im Höhenprofil springt dorthin")
                if welt == "ch":
                    ok(K["plan"] and pg.evaluate("() => { const q = KF.st.plan[0]; KF.zu((q.u0 + q.u1) / 2); const e = document.getElementById('kf-o'); return e.classList.contains('an') && e.innerText.startsWith(q.o[0]); }"), f"Orte beim Vorbeiflug: {K['plan']}")
                    ok(tippe("#kf-s", "() => document.getElementById('kf-s').innerText !== '1×'") and pg.inner_text("#kf-s") == "2×", "Tempo des Flugs: 1× → 2×")
                    tippe("#kf-f", "() => document.getElementById('kq-map').classList.contains('kq-fs')")
                    ok(warte("() => document.getElementById('kq-map').classList.contains('kq-fs') && document.getElementById('kf-f').dataset.n === 'aus' && document.getElementById('kf-h').getBoundingClientRect().bottom <= innerHeight"), "Vollbild während des Flugs")
                tippe("#kf-x", "() => !document.getElementById('kf')"); pg.wait_for_timeout(2500)
                for _i in range(40):                       # die Karte stellt sich über mehrere Bilder zurück
                    nach = pg.evaluate(lage_)
                    if nach == vor and pg.evaluate(wc) == wv:
                        break
                    pg.wait_for_timeout(500)
                ok(nach == vor and pg.evaluate(wc) == wv and pg.evaluate("() => !document.getElementById('kf') && !document.getElementById('kq-map').classList.contains('kf-an') && !document.getElementById('kq-map').classList.contains('kq-fs')"), f"{welt}: nach × ist die Karte wie vorher" + ("" if nach == vor else f" ({vor} / {nach})"))
            pg.goto(base + "/karte?welt=ch&touren=1"); pg.wait_for_selector("#kt:not([hidden])", timeout=90000); pg.wait_for_timeout(2500)
            y_ = pg.locator("#kt h2").bounding_box()["y"]
            ok(0 < y_ < 700, f"/karte?touren=1 landet beim Kasten «Touren» (y = {y_:.0f})")
            o_, _m = gpx(*KA.SEON, zeit=False, stoerung=False)
            t2_ = req("/api/touren/import?name=ohne.gpx", o_)[1]["tour"]["id"]
            pg.emulate_media(reduced_motion="reduce")
            pg.goto(base + f"/karte?welt=ch&tour={t2_}"); pg.wait_for_selector("#kf-los", timeout=90000); pg.wait_for_function("() => window.KQMAP && KQMAP.loaded()", timeout=90000)
            pg.click("#kf-los"); pg.wait_for_function(auf, timeout=150000)
            ok(pg.evaluate("() => !KF.st.v && getComputedStyle(document.getElementById('kf-k')).display === 'none' && !document.getElementById('kf-i').innerText.includes('km/h')"), "ohne Uhrzeiten: kein Tempo, keine Farbskala")
            ok(pg.evaluate("() => !KF.st.laeuft && KF.st.u === 0"), "«Bewegung reduzieren»: der Flug wartet auf «Abspielen»")
            pg.keyboard.press("Escape"); ok(pg.evaluate("() => !document.getElementById('kf')"), "Esc schliesst")
            w_, _m = gpx(52.0, 13.0, zeit=False, stoerung=False)
            t3_ = req("/api/touren/import?name=weit.gpx", w_)[1]["tour"]["id"]
            pg.goto(base + f"/karte?welt=ch&tour={t3_}"); pg.wait_for_selector("#kf-los", timeout=90000); pg.wait_for_function("() => window.KQMAP && KQMAP.loaded()", timeout=90000)
            pg.click("#kf-los"); pg.wait_for_function("() => /⚠/.test(document.getElementById('kf-w').innerText)", timeout=60000)
            ok("keine 3D-Höhendaten" in pg.inner_text("#kf-w"), "ausserhalb: «" + pg.inner_text("#kf-w").strip() + "»")
            pg.click("#kf-x"); pg.wait_for_timeout(500); ok(pg.evaluate("() => !document.getElementById('kf') && KQMAP.dragPan.isEnabled()"), "× auch dort")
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
