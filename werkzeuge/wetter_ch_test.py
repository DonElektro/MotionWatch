#!/usr/bin/env python3
"""Test «⛅ Wetter» – Schweizer Karte als Grundkarte (Teil 639zzzzzzzzzzw, MoveEye 5.3.0; Besitzer 18.12.2026 22:34: «Liegt der Ausschnitt
in der Schweiz, zeigt die Wetterseite die Schweizer Karte (Topo, Relief, Seen, Orte) direkt im Browser. Radar, Satellit, Temperatur und
Wind kommen als durchsichtige Schicht darüber. Ausserhalb der Schweiz bleibt NASA.»). Ohne Internet: eine kleine Offline-Karte wird hier
erzeugt (Raster aus «Seen» an bekannten Koordinaten, Web-Paket wie karten_test.py aus dem Cache), die Wetterbilder liegen als Dateien im
Wegwerf-Ordner – auf dem Radarbild ist um jeden «See» ein Rahmen gezeichnet (Deckungsgleichheit auch fürs Auge, --bilder).

  python3 werkzeuge/wetter_ch_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: wx_in_ch (Grenze des Kartenpakets, Liechtenstein dabei, Nachbarn nicht), wx_ch / wx_state «ch» (mit Paket + Mitte in
   der Schweiz = ja; ohne Paket = nein; Mitte ausserhalb = nein), Fenster-Angaben x0 / y0 / z für die Seite; wx_cycle: fehlt die
   NASA-Grundkarte (kein Internet), holt MoveEye in der Schweiz trotzdem Radar (ausserhalb wie bisher nicht); Anleitung 5 Sprachen.
B) Browser (Playwright, WebGL, Handy 390 × 844 und iPad 820 × 1180, direkt und in der Hülle aus Mehr): mit Paket in der Schweiz liegt die
   MapLibre-Karte unter dem Radar, NASA-Bild versteckt, Quellenangabe «OpenStreetMap» sichtbar; DECKUNGSGLEICH: für Ort und Ecken der
   «Seen» stimmt der Punkt der Karte (map.project) mit dem Pixel des Radarbilds überein (≤ 1,5 px) – ohne Zoom, nach Doppeltipp 2,5×,
   nach Verschieben mit einem Finger, nach zwei Fingern; 🛰 Satellit leicht durchsichtig über der Karte, 🌡 / 💨 über der Karte;
   «⤢ zurück» = wieder deckungsgleich ganz; keine JS-Fehler. Ohne Paket (karte.ok weg) und ausserhalb der Schweiz (Mailand):
   keine Schweizer Karte, NASA-Grundkarte wie bisher, Satellit undurchsichtig.
"""
import argparse, base64, glob, hashlib, json, math, os, re, shutil, sys, tempfile, threading, time, zipfile, gzip

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
FAIL = []
SEON = (47.3475, 8.1602)
MAILAND = (45.464, 9.19)
PW = "Wetter-CH-" + base64.b16encode(os.urandom(4)).decode().lower()
ARGS = ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--enable-webgl", "--no-proxy-server"]
TOL = 1.5                                                   # px: map and radar picture lie on top of each other


def ok(c, what):
    print(("  ok  " if c else "  FEHLER  ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    return max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("3_0_2.py")), key=key)


def seen(ns, win):
    """the «lakes» of the test map: boxes (lat0, lon0, lat1, lon1) on a grid over the window, one at the place"""
    la_top, lo_l = ns["wx_latlon"](win["x0"], win["y0"])
    la_bot, lo_r = ns["wx_latlon"](win["x0"] + 512, win["y0"] + 512)
    out = []
    for i in range(1, 8):
        for k in range(1, 8):
            la = la_bot + (la_top - la_bot) * k / 8.0; lo = lo_l + (lo_r - lo_l) * i / 8.0
            out.append((la - 0.04, lo - 0.06, la + 0.04, lo + 0.06))
    out.append((SEON[0] - 0.03, SEON[1] - 0.045, SEON[0] + 0.03, SEON[1] + 0.045))
    return out, (lo_l, la_bot, lo_r, la_top)


def karte_bauen(KT, boxes, bbox, path):
    """PMTiles z0-10 over the window: land everywhere, the boxes as water (axis-parallel in Web Mercator: clipping = clamping)"""
    tiles = {}
    lo0, la0, lo1, la1 = bbox
    for z in range(0, 11):
        _, xa, ya = KT._tile_of(la1, lo0, z)
        _, xb, yb = KT._tile_of(la0, lo1, z)
        for tx in range(xa, xb + 1):
            for ty in range(ya, yb + 1):
                cl = lambda p: (max(-128, min(4224, p[0])), max(-128, min(4224, p[1])))
                L = {"earth": [(3, [[(-64, -64), (4160, -64), (4160, 4160), (-64, 4160), (-64, -64)]], {"kind": "earth"})], "water": []}
                for (a0, b0, a1, b1) in boxes:
                    p0, p1 = KT._px(a1, b0, z, tx, ty), KT._px(a0, b1, z, tx, ty)
                    if p1[0] < -128 or p1[1] < -128 or p0[0] > 4224 or p0[1] > 4224:
                        continue
                    q0, q1 = cl(p0), cl(p1)
                    if q1[0] - q0[0] < 1 or q1[1] - q0[1] < 1:
                        continue
                    L["water"].append((3, [[q0, (q1[0], q0[1]), q1, (q0[0], q1[1]), q0]], {"kind": "lake"}))
                tiles[(z, tx, ty)] = KT.mvt(L)
    KT.pmtiles_schreiben(path, tiles, bounds=bbox, center=(SEON[1], SEON[0], 8))


def paket(ns, KT, tmp, boxes, bbox):
    """the offline map installed like after a download (karte.ok with the checksums), KQ_FILES of this process pinned to it"""
    P, rel, pins, _t = KT.dateien_bauen(tmp, None)
    tiles = os.path.join(rel, pins["tiles"]["name"])
    karte_bauen(KT, boxes, bbox, tiles)
    pins["tiles"].update(size=os.path.getsize(tiles), sha256=P.sha256(tiles))
    for r_ in ns["KQ_FILES"]:
        ns["KQ_FILES"][r_] = {k: pins[r_][k] for k in ("name", "size", "sha256", "unpacked")}
    kd = ns["kq_dir"](); os.makedirs(os.path.join(kd, "web"), exist_ok=True)
    with zipfile.ZipFile(os.path.join(rel, pins["web"]["name"])) as z:
        z.extractall(os.path.join(kd, "web"))
    with gzip.open(os.path.join(rel, pins["orte"]["name"])) as g_, open(os.path.join(kd, "orte.sqlite"), "wb") as o_:
        shutil.copyfileobj(g_, o_)
    for r_ in ("tiles", "topo", "relief"):
        shutil.copyfile(os.path.join(rel, pins[r_]["name"]), os.path.join(kd, ns["KQ_DISK"][r_]))
    ok_f = os.path.join(kd, "karte.ok")
    with open(ok_f, "w") as f:
        json.dump({"tag": ns["KQ_TAG"], "sha256": {r_: f_["sha256"] for r_, f_ in pins.items()}}, f)
    ns["KQ_RT"]["ok_t"] = 0.0
    return ok_f


def wetterbilder(ns, win, boxes):
    """radar: a red frame around every lake (transparent elsewhere); satellite grey; NASA ground map green with a grid; wind, temperature"""
    import cv2, numpy as np
    d = os.path.join(ns["wx_dir"](), win["key"])
    for k in ("radar", "sat", "mini-radar", "mini-sat", "wind", "temp"):
        os.makedirs(os.path.join(d, k), exist_ok=True)
    base = np.zeros((512, 512, 3), np.uint8); base[:] = (40, 110, 40)
    for i in range(0, 512, 64):
        cv2.line(base, (i, 0), (i, 511), (200, 200, 200), 1); cv2.line(base, (0, i), (511, i), (200, 200, 200), 1)
    cv2.imwrite(os.path.join(d, "basis.jpg"), base)
    r = np.zeros((512, 512, 4), np.uint8)
    S = 8                                                    # sub-pixel drawing (cv2 shift): the frame lies exactly on the box edge
    for (a0, b0, a1, b1) in boxes:
        x0, y0 = ns["wx_world"](a1, b0); x1, y1 = ns["wx_world"](a0, b1)
        cv2.rectangle(r, (int(round((x0 - win["x0"]) * S)), int(round((y0 - win["y0"]) * S))), (int(round((x1 - win["x0"]) * S)), int(round((y1 - win["y0"]) * S))),
                      (30, 30, 240, 255), 1, cv2.LINE_AA, 3)
    now = int(time.time() // 3600 * 3600)
    T = [now - 3600 * k for k in range(3, -1, -1)]
    for t in T:
        cv2.imwrite(os.path.join(d, "radar", "%d.png" % t), r)
        s = np.full((512, 512, 3), 120, np.uint8); cv2.circle(s, (256, 256), 120, (250, 250, 250), -1)
        cv2.imwrite(os.path.join(d, "sat", "%d.jpg" % t), s)
        for k, im in (("mini-radar", r[:, :, :3]), ("mini-sat", s)):
            cv2.imwrite(os.path.join(d, k, "%d.jpg" % t), cv2.resize(im, (128, 128)))
        with open(os.path.join(d, "wind", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "s": [15.0 + i for i in range(25)], "d": [250.0] * 25}, f)
        with open(os.path.join(d, "temp", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "c": [float(i % 9) for i in range(25)]}, f)
    return T


def teil_a(ns, ok_f):
    print("A) ohne Browser")
    inch = ns["wx_in_ch"]
    ok(inch(46.948, 7.447) and inch(46.204, 6.143) and inch(47.14, 9.52) and inch(46.0, 8.95) and inch(46.63, 10.45),
       "wx_in_ch: Bern, Genf, Vaduz, Lugano, Müstair = drin")
    ok(not any(inch(*p) for p in ((45.9, 6.13), MAILAND, (47.75, 7.34), (47.50, 9.75), (48.14, 11.58), (0, 0), (-46.9, 7.4))),
       "wx_in_ch: Annecy, Mailand, Mülhausen, Bregenz, München, Unsinn = draussen")
    win = ns["wx_window"](SEON); ns["WX"]["win"] = win
    ok(ns["wx_ch"](win), "mit Paket, Mitte in der Schweiz (Seon): Schweizer Karte")
    st = ns["wx_state"]()
    ok(st.get("ch") is True and st["win"]["x0"] == win["x0"] and st["win"]["y0"] == win["y0"] and st["win"]["z"] == 7,
       "/api/wetter: «ch» und x0 / y0 / z des Fensters für die Seite")
    wm = ns["wx_window"](MAILAND)
    ok(not ns["wx_ch"](wm), "Mitte ausserhalb (Mailand): NASA")
    os.rename(ok_f, ok_f + ".weg"); ns["KQ_RT"]["ok_t"] = 0.0
    ok(not ns["wx_ch"](win) and ns["wx_state"]().get("ch") is False, "ohne Paket (karte.ok weg): NASA")
    os.rename(ok_f + ".weg", ok_f); ns["KQ_RT"]["ok_t"] = 0.0
    # wx_cycle: the NASA ground map fails (no internet) - in Switzerland the radar comes anyway, outside not (as before)
    keep = {k: ns[k] for k in ("wx_base", "wx_radar", "wx_sat", "wx_hourly", "wx_tidy", "gps_now")}
    calls = []

    def nobase(_w):
        raise OSError("offline")
    try:
        ns.update(wx_base=nobase, wx_radar=lambda w: calls.append(w["key"]) or 0, wx_sat=lambda w, c: 0, wx_hourly=lambda w, g: 0, wx_tidy=lambda c, n: 0)
        for place, want in ((SEON, 1), (MAILAND, 0)):
            calls.clear(); ns["WX"]["due"] = {}; ns["WX"]["win"] = None
            ns["gps_now"] = lambda p=place: p
            w2 = ns["wx_window"](place)
            if os.path.isfile(os.path.join(ns["wx_dir"](), w2["key"], "basis.jpg")):
                os.remove(os.path.join(ns["wx_dir"](), w2["key"], "basis.jpg"))
            ns["wx_cycle"](time.time())
            ok(len(calls) == want, "wx_cycle ohne NASA-Grundkarte %s: Radar %s" % ("in der Schweiz" if want else "ausserhalb", "geholt" if want else "wie bisher nicht"))
    finally:
        ns.update(keep); ns["WX"]["due"] = {}; ns["WX"]["err"].clear()
    ok("<b>Schweizer Karte:</b>" in ns["HELP_PAGE"] and "<b>Swiss map:</b>" in ns["HELP_PAGE"]
       and all(m in ns["HELP_X"].get(L, "") for L, m in (("fr", "Carte suisse"), ("it", "Mappa svizzera"), ("rm", "Charta svizra"))),
       "Anleitung «Schweizer Karte» in 5 Sprachen")


# the map point (MapLibre) and the radar pixel of the same place, in px of the map box - and how far apart they are
DECKUNG = """(P) => { const m = document.getElementById('wx-map'), b = m.__kq, st = WX_ZOOM.state(), W = m.clientWidth, H = m.clientHeight;
  if (!b || !b.m || b.w.hidden) return null;
  const n = 256 * Math.pow(2, P.z), wx = (la, lo) => { const r = la * Math.PI / 180; return [(lo + 180) / 360 * n, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n]; };
  let worst = 0, cnt = 0;
  for (const [la, lo] of P.pts) { const q = b.m.project([lo, la]), [X, Y] = wx(la, lo);
    const rx = (X - P.x0) / 512 * W * st.s + st.x, ry = (Y - P.y0) / 512 * H * st.s + st.y;
    if (rx < 0 || ry < 0 || rx > W || ry > H) continue; cnt++; worst = Math.max(worst, Math.hypot(q.x - rx, q.y - ry)); }
  return {worst, cnt, s: st.s}; }"""


def browser(ns, base, a, boxes, Tm):
    from playwright.sync_api import sync_playwright
    from wetter_zoom_test import pinch, drag1, WEG
    win = ns["wx_window"](SEON)
    pts = [SEON] + [p for b in boxes for p in ((b[0], b[1]), (b[2], b[3]))]
    P = {"z": 7, "x0": win["x0"], "y0": win["y0"], "pts": pts}
    ok_f = os.path.join(ns["kq_dir"](), "karte.ok")
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=ARGS)

        def seite(kw, huelle):
            ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
            ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
            pg = ctx.new_page(); fe = []
            pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
            pg.on("console", lambda m_: fe.append("console: " + m_.text[:200]) if m_.type == "error" and "favicon" not in m_.text else None)
            if huelle:
                pg.goto(base + "/more", wait_until="domcontentloaded")
                pg.wait_for_function("() => window.MWFX && document.querySelector('a[href=\"/wetter\"]')", timeout=30000)
                pg.wait_for_timeout(600); pg.evaluate(WEG)
                pg.evaluate("() => { const a = document.querySelector('main a[href=\"/wetter\"]'); a.scrollIntoView({block: 'center'}); }")
                pg.click("main a[href=\"/wetter\"]")
                pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.WX_ZOOM; } catch (e) { return false; } }", timeout=60000)
                fw = [f for f in pg.frames if "/wetter" in f.url][0]
            else:
                pg.goto(base + "/wetter", wait_until="domcontentloaded")
                fw = pg.main_frame
            fw.wait_for_function("() => window.WX_ZOOM && document.getElementById('wx-img').complete && !document.getElementById('wx-img').hidden", timeout=30000)
            fw.evaluate("() => document.getElementById('wx-map').scrollIntoView({block: 'center'})")
            return ctx, pg, fw, fe

        def bild(pg, n):
            if a.bilder:
                pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(a.bilder, n + ".jpg"), type="jpeg", quality=80)
        for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                         ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2))):
            for huelle in (False, True):
                tag = name + (" · Hülle" if huelle else " · direkt"); fn = name + ("_huelle" if huelle else "_direkt")
                ctx, pg, fw, fe = seite(kw, huelle)
                try:
                    fw.wait_for_function("() => { const b = document.getElementById('wx-map').__kq; return b && b.m && b.m.loaded() && b.m.areTilesLoaded(); }", timeout=40000)
                    has = True
                except Exception:
                    has = False
                ok(has and fw.evaluate("() => WX_ZOOM.state().ch") and fw.locator("#wx-base").is_hidden()
                   and fw.evaluate("() => !!document.querySelector('#wx-map .kq-bg canvas.maplibregl-canvas')"),
                   tag + ": in der Schweiz mit Paket – Schweizer Karte (MapLibre) unter dem Radar, NASA-Bild versteckt")
                at = fw.locator("#wx-kqat")
                ok(at.is_visible() and "OpenStreetMap" in at.inner_text(), tag + ": Quellenangabe unter der Karte («%s»)" % (at.inner_text()[:60] if at.count() else ""))
                d = fw.evaluate(DECKUNG, P)
                ok(d and d["cnt"] >= 20 and d["worst"] <= TOL, tag + ": Radar deckungsgleich mit der Karte ohne Zoom (%s)" % d)
                bild(pg, fn + "_1_radar")
                el = fw.locator("#wx-map").bounding_box(); cx, cy = el["x"] + el["width"] / 2, el["y"] + el["height"] / 2
                # the place's lake in the middle of the finger: double tap on it
                pg.touchscreen.tap(cx, cy); pg.wait_for_timeout(120); pg.touchscreen.tap(cx, cy); pg.wait_for_timeout(800)
                d = fw.evaluate(DECKUNG, P)
                ok(d and abs(d["s"] - 2.5) < 0.05 and d["cnt"] >= 4 and d["worst"] <= TOL, tag + ": deckungsgleich nach Doppeltipp 2,5× (%s)" % d)
                cdp = ctx.new_cdp_session(pg)
                drag1(cdp, cx, cy, cx - 70, cy + 40); pg.wait_for_timeout(700)
                d = fw.evaluate(DECKUNG, P)
                ok(d and d["cnt"] >= 4 and d["worst"] <= TOL, tag + ": deckungsgleich nach Verschieben (%s)" % d)
                pinch(cdp, cx, cy, 60, 200); pg.wait_for_timeout(900)
                d = fw.evaluate(DECKUNG, P)
                ok(d and d["s"] > 3 and d["cnt"] >= 1 and d["worst"] <= TOL, tag + ": deckungsgleich nach zwei Fingern (%s)" % d)
                fw.wait_for_function("() => document.getElementById('wx-map').__kq.m.areTilesLoaded()", timeout=20000)
                bild(pg, fn + "_2_radar_zoom")
                fw.click("#wx-tabs button[data-k=sat]"); pg.wait_for_timeout(600)
                op = fw.evaluate("() => getComputedStyle(document.getElementById('wx-img')).opacity")
                ok(fw.evaluate("() => WX_ZOOM.state().ch") and 0.5 < float(op) < 0.9 and fw.locator("#wx-base").is_hidden(),
                   tag + ": 🛰 Satellit leicht durchsichtig über der Karte (opacity %s)" % op)
                d = fw.evaluate(DECKUNG, P)
                ok(d and d["worst"] <= TOL, tag + ": 🛰 Karte bleibt am Ort (%s)" % d)
                bild(pg, fn + "_3_sat_zoom")
                fw.click("#wx-tabs button[data-k=temp]"); pg.wait_for_timeout(900)
                ok(fw.evaluate("() => WX_ZOOM.state().ch") and fw.locator("#wx-cv").is_visible(), tag + ": 🌡 Temperatur über der Karte")
                fw.click("#wx-tabs button[data-k=wind]"); pg.wait_for_timeout(900)
                ok(fw.evaluate("() => WX_ZOOM.state().ch") and fw.locator("#wx-cv").is_visible(), tag + ": 💨 Wind über der Karte")
                bild(pg, fn + "_4_wind_zoom")
                fw.click("#wx-tabs button[data-k=radar]"); fw.click("#wx-zr"); pg.wait_for_timeout(700)
                d = fw.evaluate(DECKUNG, P)
                ok(d and d["s"] == 1 and d["cnt"] >= 20 and d["worst"] <= TOL, tag + ": «⤢ zurück» – wieder ganz und deckungsgleich (%s)" % d)
                fw.click("#wx-tabs button[data-k=fc]"); pg.wait_for_timeout(300)
                ok(fw.locator("#wx-kqat").is_hidden(), tag + ": 📈 Vorhersage ohne Karte und Quellenangabe")
                if huelle:
                    ok(pg.locator(".fx-win .fx-x").is_visible(), tag + ": × der Hülle sichtbar")
                ok(not fe, tag + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
        # without the package / outside Switzerland: exactly as before (NASA)
        kw = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        for case in ("ohne Paket", "ausserhalb (Mailand)"):
            if case == "ohne Paket":
                os.rename(ok_f, ok_f + ".weg")
            else:
                os.rename(ok_f + ".weg", ok_f); ns["CFG"].update(latitude=MAILAND[0], longitude=MAILAND[1])
                wm = ns["wx_window"](MAILAND); ns["WX"]["win"] = wm; wetterbilder(ns, wm, [])
            ns["KQ_RT"]["ok_t"] = 0.0
            ctx, pg, fw, fe = seite(kw, False)
            fw.wait_for_function("() => document.getElementById('wx-base').complete && !document.getElementById('wx-base').hidden", timeout=20000)
            pg.wait_for_timeout(500)
            ok(not fw.evaluate("() => WX_ZOOM.state().ch") and fw.locator("#wx-kqat").is_hidden()
               and not fw.evaluate("() => { const b = document.getElementById('wx-map').__kq; return !!(b && !b.w.hidden); }"),
               "handy · %s: keine Schweizer Karte, NASA-Grundkarte sichtbar" % case)
            fw.click("#wx-tabs button[data-k=sat]"); pg.wait_for_timeout(500)
            ok(float(fw.evaluate("() => getComputedStyle(document.getElementById('wx-img')).opacity")) == 1.0 and fw.locator("#wx-base").is_hidden(),
               "handy · %s: 🛰 Satellit wie bisher (undurchsichtig, ohne Grundkarte)" % case)
            fw.click("#wx-tabs button[data-k=radar]"); bild(pg, "handy_" + ("ohne_paket" if case == "ohne Paket" else "mailand"))
            ok(not fe, "handy · %s: keine JS-Fehler" % case + ("" if not fe else " – " + " | ".join(fe[:3])))
            ctx.close()
        ns["CFG"].update(latitude=SEON[0], longitude=SEON[1]); ns["WX"]["win"] = win
        br.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); ap.add_argument("--bilder", default=""); ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="wetter_ch_")
    os.environ["MOTIONWATCH_HOME"] = tmp
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    try:
        print("Wetter-Schweizer-Karte-Test mit", os.path.basename(datei), flush=True)
        import karten_test as KT
        ns = {"__name__": "wetter_ch", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = tmp; ns["log_event"] = lambda *x, **k: None; ns["save_settings"] = lambda *x, **k: None
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", setup_done=True, latitude=SEON[0], longitude=SEON[1], gpsmod_on=False, gps_phone=False,
                   map_online=False, theme="light")
        CFG["wx_cfg"] = {"on": True}
        ns["WX"]["started"] = True
        from wetter_zoom_test import OM
        ns["WX_URL"]["om"] = OM().url                                   # sharper points when zoomed: a fake Open-Meteo, never the internet
        win = ns["wx_window"](SEON); ns["WX"]["win"] = win
        boxes, bbox = seen(ns, win)
        ok_f = paket(ns, KT, tmp, boxes, bbox)
        ok(ns["kq_on"](), "Offline-Karte (Test) eingerichtet")
        Tm = wetterbilder(ns, win, boxes)
        teil_a(ns, ok_f)
        ns["WX"]["win"] = win; Tm = wetterbilder(ns, win, boxes)          # (A removed the ground map of the window)
        if not a.ohne_browser:
            print("B) Browser")
            assert ns["web_pw_set"](PW)[0]
            ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
            from werkzeug.serving import make_server
            httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            try:
                browser(ns, "http://127.0.0.1:%d" % httpd.server_port, a, boxes, Tm)
            finally:
                httpd.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(FAIL) if FAIL else "Alles gut.")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
