#!/usr/bin/env python3
"""Test «📸 Panorama / 360°-Foto» (Teil 639zzzzzzzzzzzzzf) – ohne Kamera und ohne Servos: MW_PANO_TEST=1 gibt dem Kopf eine
künstliche 360°-Welt, in die die «Kamera» schaut (die Bilder entstehen aus den Kopf-Winkeln).
A) im eigenen Prozess: Selbsttest des Teils (Schrittplanung 180° / 280° / 360°, 360° aus den Winkeln, GPano-XMP, Nadir Variante 4,
   Spherical-V1 im MP4, Alarm, Rechte), dazu: Ausrichtung bei ungenauem Servo, Laufzeit / RAM Schnell / Hoch
B) über HTTP: Rechte (Gast / Kind 403, Admin), Start Breit Schnell -> Rucksack (Ordner «📸 Panorama») + Verlauf (Art pano, Filter),
   360° Schnell -> GPano lesbar, Abbruch bei Alarm (Kopf frei), Abbrechen von Hand, Zeitraffer-Bildart (5-Min.-Grenze) + 360°-Video
   mit Spherical-Metadaten (wenn ffmpeg da), Rucksack-Filter; mit --browser: Handy 390 px – Knopf 📸 neben 📷, Fenster mit «×»,
   Fortschritt, Ergebnis, «⛶ Vollbild» (360° und Panorama), Verlauf-Filter + Vollbild, Rucksack ⛶, keine JS-Fehler.

    python3 werkzeuge/panorama_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser] [--nur a,b]
"""
import argparse
import glob
import json
import os
import re
import resource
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


def teil_a(datei):
    print("A) im eigenen Prozess", flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_pano_home_")
    ns = {"__name__": "mw_pano_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["log_event"] = lambda *a, **k: None
    r = ns["pnr_selftest"]()
    ok(r.startswith("plan"), "Selbsttest pnr_selftest: " + r)
    # Pi-Fenster: derselbe Knopf neben «Foto», in den Lieblingen gleich danach (ohne Bildschirm: die Liste der Schnellschalter)
    App = ns["App"]

    class _F:
        watch = None
    f = _F()
    for n in ("_set", "_sim_toggle", "_games_toggle", "_relay_quick", "_recal", "_v3_next", "_tk_head", "_tkv_more"):
        setattr(f, n, lambda *a, **k: True)
    q = App._qs_list(f)
    ids = [x["id"] for x in q]
    ok("pano" in ids and ids.index("pano") == ids.index("photo") + 1, "Fenster: Schnellschalter «◠ Panorama» direkt nach «Foto»")
    fv = ns["tkv_qs_state"](q)[2]
    ok(fv.index("pano") == fv.index("photo") + 1, "Fenster: in der Lieblingsreihe neben «Foto» (%s)" % fv)
    ok(any(t[1] == "pano_badge_place" for t in ns["TOGGLES"]) and ns["CFG"]["pano_badge_place"] is False,
       "Schalter «Ort im Abzeichen» (Web + Fenster aus derselben Liste), ab Werk aus")
    np, cv2 = ns["np"], ns["cv2"]
    world = ns["_pnr_test_world"]()
    g360 = dict(hf=66.0, vf=41.0, hp=180.0, ht=90.0, pan=180.0, tilt=60.0, wrap=True)
    g180 = dict(g360, hp=90.0, pan=90.0, wrap=False)
    rng = np.random.default_rng(3)
    p = ns["pnr_plan"]("sphere", "fast", 50.0, g360)
    base = [{"img": ns["pnr_render_view"](world, a, e, 66, 41, (640, 360)), "az": a, "el": e, "hf": 66.0, "vf": 41.0, "wrap": True}
            for _p, _t, a, e in p["pos"]]
    shots = [dict(s, az=s["az"] + rng.uniform(-2, 2), el=s["el"] + rng.uniform(-1.5, 1.5)) for s in base]
    before = np.std([s["az"] - b["az"] for s, b in zip(shots, base)])
    ns["pnr_project"](shots, "equi", "fast", "sphere")
    after = np.std([s["az"] - b["az"] for s, b in zip(shots, base)])
    ok(after < before * 0.7, "ungenauer Servo (±2°): Ausrichtung aus den Überlappungen verbessert (%.2f° -> %.2f°)" % (before, after))
    # Laufzeit / RAM (dieser Rechner; der Pi 5 ist etwa 3-4 x langsamer)
    for kind, q, g, sz in (("wide", "fast", g180, (1280, 720)), ("sphere", "fast", g180, (1280, 720)), ("wide", "high", g180, (2150, 1210)),
                           ("sphere", "high", g360, (1470, 827))):
        pl = ns["pnr_plan"](kind, q, 50.0, g)
        sh = [{"img": ns["pnr_render_view"](world, a, e, 66, 41, sz), "az": a, "el": e, "hf": 66.0, "vf": 41.0, "wrap": g["wrap"]}
              for _p, _t, a, e in pl["pos"]]
        t0 = time.time(); r0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        res = None
        if kind == "wide" and q == "high":
            res = ns["pnr_stitch_cv"]([s["img"] for s in sh], pl["cover_a"] / (41 * 0.9))
        if res is None:
            res, cov, _g = ns["pnr_project"](sh, "equi" if kind == "sphere" else "cyl", q, kind)
            if kind == "sphere":
                res = ns["pnr_nadir"](res, cov, date_txt="19.12.2026", place="")
        dt = time.time() - t0
        print("   %s %s: %d Bilder, %d x %d, Zusammensetzen %.1f s, max. RSS %d MB, Fahrplan ~%d s"
              % (kind, q, pl["n"], res.shape[1], res.shape[0], dt, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, pl["eta"]))
        ok(res.shape[1] <= ns["PNR_Q"][q]["sphw" if kind == "sphere" else "maxw"], "%s %s: Grösse begrenzt (%d px)" % (kind, q, res.shape[1]))
        del sh, res


def teil_b(datei, tmp, browser):
    print("B) über HTTP" + (" + Browser 390 px" if browser else ""), flush=True)
    os.environ["MW_PANO_TEST"] = "1"
    p, base, op = K.start_mw(datei, tmp, "pcfg", {"timelapse_on": False}, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c1, _ = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast"}, "gast", "gast-pw-123")
        c2, _ = api("/api/pano", None, "kind", "kind-pw-123")
        ok(c1 == 403 and c2 == 403, "Gast / Kind: kein Panorama (%d, %d) – wie der Foto-Knopf" % (c1, c2))

        def warten(seq, t=120):
            s = {}
            for _i in range(t * 4):
                _c, s = api("/api/pano")
                if not s.get("busy") and s.get("seq", 0) >= seq:
                    return s
                time.sleep(0.25)
            return s
        c, r = api("/api/pano")
        ok(c == 200 and r.get("head") and r.get("plans", {}).get("wide_fast"), "Stand + Pläne %s" % str(r.get("plans"))[:120])
        c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast"})
        ok(c == 200 and r.get("busy"), "Breit / Schnell gestartet")
        s = warten(r.get("seq", 1))
        res = s.get("result") or {}
        ok(s.get("msg") == "done" and res.get("where") == "rucksack" and res.get("rec", "").startswith("pano_"),
           "Breit fertig: Rucksack + Verlauf (%s)" % str(res)[:200])
        c, lst = api("/api/recordings?kind=pano")
        ok(c == 200 and any(it.get("pano") == "wide" for it in lst.get("items", [])), "Verlauf: Filter «📸 Panorama» findet es")
        c, l2 = api("/api/recordings?kind=p360")
        ok(c == 200 and not l2.get("items"), "Verlauf: Filter «🌐 360°» leer")
        c, tz = api("/api/tausch?area=all&folder=" + "%F0%9F%93%B8%20Panorama")
        ok(c == 200 and any(f.get("pano") == "wide" for f in tz.get("files", [])), "Rucksack: Ordner «📸 Panorama», Art wide")
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "fast"})
        s = warten(r.get("seq", 2))
        res = s.get("result") or {}
        ok(s.get("msg") == "done" and res.get("kind") == "sphere" and res.get("w") == 2 * res.get("h"), "360° fertig, 2:1 (%s)" % str(res)[:160])
        rp = os.path.join(tmp, "pcfg_home")
        jpgs = [f for f in glob.glob(os.path.join(tmp, "**", "p360_*.jpg"), recursive=True)]
        if jpgs:
            data = open(jpgs[0], "rb").read()
            ok(b"GPano:ProjectionType=\"equirectangular\"" in data and b"http://ns.adobe.com/xap/1.0/" in data[:4000], "360°-JPEG mit GPano-XMP")
        else:
            ok(False, "360°-Datei im Verlauf nicht gefunden (%s)" % rp)
        # Abbruch bei Alarm
        api("/api/pano/test", {"slow": 0.15})
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "high"})
        time.sleep(0.6)
        api("/api/pano/test", {"alarm": True})
        s = warten(r.get("seq", 3), 60)
        api("/api/pano/test", {"alarm": False})
        ok(s.get("msg") == "alarm", "Alarm bricht die Fahrt ab (%s)" % s.get("msg"))
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "high"})
        time.sleep(0.4)
        api("/api/pano", {"action": "cancel"})
        s = warten(r.get("seq", 4), 60)
        ok(s.get("msg") == "stopped", "Abbrechen von Hand (%s)" % s.get("msg"))
        api("/api/pano/test", {"slow": 0})
        # Zeitraffer: Bildart 360°, 5-Min.-Grenze, Video mit Spherical-Metadaten
        c, r = api("/api/text", {"key": "timelapse_kind", "value": "sphere"})
        ok(c == 200 and r.get("ok"), "Zeitraffer-Bildart «🌐 360°» einstellbar")
        c, r = api("/api/pano/test", {"tl_plan": 1})
        ok(r.get("tl_gap_min") == 5.0, "Zeitraffer-Abstand mindestens 5 Min. (eingestellt 1 Min.: %s)" % r.get("tl_gap_min"))
        c, r = api("/api/pano/test", {"tl_shots": 2})
        ok(r.get("ok") and r.get("n", 0) >= 2, "Zeitraffer: 2 Panoramas in den Zeitraffer-Ordner (%s)" % r)
        if shutil.which("ffmpeg"):
            c, r = api("/api/pano/test", {"tl_render": 1})
            ok(r.get("ok") and r.get("spherical"), "360°-Zeitraffer-Video mit Spherical-Metadaten (%s)" % r)
            c, lst = api("/api/recordings?kind=p360")
            ok(any(it.get("kind") == "video" for it in lst.get("items", [])), "Verlauf: 360°-Video unter «🌐 360°»")
        else:
            print("   (ohne ffmpeg: Zeitraffer-Video übersprungen)")
        api("/api/text", {"key": "timelapse_kind", "value": "photo"})
        if browser:
            browser_test(base, tmp)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        os.environ.pop("MW_PANO_TEST", None)


def browser_test(base, tmp):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw_:
        br = pw_.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH",
                             has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\"]');"
                            "localStorage.setItem('mw-lv-knoepfe','1')}catch(e){}")
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        pg.wait_for_selector("#qs-pano", state="attached", timeout=15000)
        pos = pg.evaluate("() => { const b = [...document.querySelectorAll('#qsw > button')].map(x => x.id); return [b.indexOf('qs-photo'), b.indexOf('qs-pano')]; }")
        ok(pos[0] >= 0 and pos[1] == pos[0] + 1, "Knopf 📸 direkt neben 📷 (%s)" % pos)
        vis = pg.evaluate("() => { const b = document.getElementById('qs-pano'); const r = b.getBoundingClientRect(); return r.width > 0 && getComputedStyle(b).display !== 'none'; }")
        ok(vis, "📸 sichtbar in der Lieblingsreihe")
        sw = pg.evaluate("() => document.documentElement.scrollWidth")
        ok(sw <= 391, "Live: kein seitliches Scrollen (%d)" % sw)
        pg.screenshot(path=os.path.join(tmp, "p1_live.png"))
        pg.click("#qs-pano"); pg.wait_for_selector("#pnr-go", timeout=10000)
        xs = pg.evaluate("() => [...document.querySelectorAll('.fx-bar button, .pnr-x')].filter(b => b.getBoundingClientRect().width > 0).length")
        ok(xs >= 1, "Panorama-Fenster mit sichtbarem «×»")
        pg.screenshot(path=os.path.join(tmp, "p2_wahl.png"))
        pg.click("#pnr-go")
        pg.wait_for_selector(".pnr-bar", timeout=8000)
        pg.screenshot(path=os.path.join(tmp, "p3_fortschritt.png"))
        pg.wait_for_selector("#pnr-full", timeout=90000)
        pg.screenshot(path=os.path.join(tmp, "p4_fertig.png"))
        pg.click("#pnr-full"); pg.wait_for_selector("#pnv canvas", timeout=8000); pg.wait_for_timeout(1500)
        cv = pg.locator("#pnv canvas").bounding_box()
        pg.mouse.move(cv["x"] + 200, cv["y"] + 400); pg.mouse.down(); pg.mouse.move(cv["x"] + 80, cv["y"] + 380, steps=6); pg.mouse.up()
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(tmp, "p5_vollbild_breit.png"))
        ok(pg.is_visible("#pnv-x"), "Vollbild: «×» sichtbar")
        pg.click("#pnv-x"); pg.wait_for_timeout(300)
        ok(pg.locator("#pnv").count() == 0, "Vollbild: × schliesst")
        # Verlauf › Aufnahmen: Filter 360° + Vollbild als Kugel
        pg.goto(base + "/recordings?kind=p360", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        n = pg.evaluate("() => document.querySelectorAll('#f-kind button[data-kind=\"p360\"].sel').length")
        ok(n == 1, "Verlauf: Filter «🌐 360°» gewählt")
        it = pg.locator("#grid .card, #grid > *").first
        if it.count():
            it.click(); pg.wait_for_selector("#m-pano", timeout=8000)
            pg.click("#m-pano"); pg.wait_for_selector("#pnv canvas", timeout=8000); pg.wait_for_timeout(2000)
            cv = pg.locator("#pnv canvas").bounding_box()
            pg.mouse.move(cv["x"] + 200, cv["y"] + 400); pg.mouse.down(); pg.mouse.move(cv["x"] + 120, cv["y"] + 300, steps=6); pg.mouse.up()
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(tmp, "p6_vollbild_360.png"))
            px = pg.evaluate("() => { const c = document.querySelector('#pnv canvas'); return [c.width, c.height]; }")
            ok(px[0] > 0, "360°-Kugel-Ansicht gezeichnet (%s)" % px)
            pg.click("#pnv-x")
        else:
            ok(False, "Verlauf: keine Karte für 360°")
        # Rucksack: Filter + ⛶
        pg.goto(base + "/tausch?ordner=" + "%F0%9F%93%B8%20Panorama#dateien", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        pg.evaluate("() => { const k = document.getElementById('tz-kind'); k.value = 'p360'; k.dispatchEvent(new Event('change')); k.dispatchEvent(new Event('input')); }")
        pg.wait_for_timeout(2000)
        pg.screenshot(path=os.path.join(tmp, "p7_rucksack_filter.png"))
        n = pg.evaluate("() => { const t = document.querySelector('#tz-grid .tz-it:not(.tz-dir) .th'); if (t) t.click(); return document.querySelectorAll('#tz-grid .tz-it:not(.tz-dir)').length; }")
        if n:
            pg.wait_for_selector("#tz-pano", timeout=8000)
            ok(True, "Rucksack: Filter «🌐 360°» + «⛶ Vollbild» in der Vorschau")
            pg.screenshot(path=os.path.join(tmp, "p8_rucksack_vorschau.png"))
        else:
            ok(False, "Rucksack: Filter «🌐 360°» findet nichts")
        ok(not errs, "keine JS-Fehler %s" % errs[:3])
        br.close()
    print("   Bilder: %s/p*.png" % tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Panorama · %s" % os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_pano_")
    try:
        if "a" in a.nur:
            teil_a(datei)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser)
    finally:
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
            for f in glob.glob(os.path.join(tmp, "p*.png")):
                shutil.copy(f, a.bilder)
        shutil.rmtree(tmp, ignore_errors=True)
    if FEHLER:
        print("Panorama: %d FEHLER" % len(FEHLER)); sys.exit(1)
    print("Panorama: OK")


if __name__ == "__main__":
    main()
