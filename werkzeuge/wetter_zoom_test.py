#!/usr/bin/env python3
"""Test «⛅ Wetter» – Zoomen (Teil 639zzzzzzzzzzw, MoveEye 5.1.0; Besitzer 16.12.2026: «auf der Wetterkarte möchte ich zoomen können»,
«Ja, bei allen Karten», Variante B: zwei Finger + Doppeltipp, «⤢ zurück», schärfer nachladen nur beim Hineinzoomen, Zoom bleibt beim
Abspielen). Ohne echtes Internet: Open-Meteo ist ein falscher Dienst auf 127.0.0.1, die Karten liegen als Dateien im Wegwerf-Ordner.

  python3 werkzeuge/wetter_zoom_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER]

A) ohne Browser: wx_detail_area (auf 1/32 gerastert, ganzes Fenster / Unsinn = None), wx_detail (6 × 6 Punkte im Ausschnitt, alle
   Stunden in EINER Abfrage, gleiche Anfrage = Zwischenspeicher ohne neue Abfrage, aus = Fehler, Grenze pro Stunde), Texte 5 Sprachen,
   Anleitung «Zoomen» in 5 Sprachen.
B) Browser (Playwright, Handy 390 × 844 mit Touch, iPad 820 × 1180, direkt und in der Hülle aus Mehr): Regenradar – beim Laden keine
   Detail-Abfrage; Doppeltipp = 2,5× (Bild vergrössert, «⤢ zurück» sichtbar, «nur vergrössert», keine Abfrage); «⤢ zurück» = alles;
   zwei Finger auseinander = grösser, die Seite selbst zoomt nicht; ein Finger verschiebt; ▶ spielt mit Zoom weiter; 🌡 gezoomt = EINE
   Abfrage mit 36 Punkten im sichtbaren Ausschnitt, «schärfere Daten geladen»; 💨 gleicher Ausschnitt = keine neue Abfrage; wenig
   gezoomt (< 1,8×) = keine Abfrage; keine JS-Fehler.
"""
import argparse, base64, glob, http.server, json, os, re, shutil, socketserver, sys, tempfile, threading, time, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FAIL = []
LAT, LON = 47.05, 8.31
PW = "Zoom-" + base64.b16encode(os.urandom(4)).decode().lower()


def ok(c, what):
    print(("  ok  " if c else "  FEHLER  ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    return max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("3_0_2.py")), key=key)


class OM:
    """a fake Open-Meteo: answers the detail request (hourly, many places) and counts it"""
    def __init__(self):
        self.hits = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                me.hits.append(q)
                lats = q.get("latitude", [""])[0].split(","); lons = q.get("longitude", [""])[0].split(",")
                t0 = time.mktime(time.strptime(q["start_hour"][0], "%Y-%m-%dT%H:%M")) - time.timezone if "start_hour" in q else 0
                t1 = time.mktime(time.strptime(q["end_hour"][0], "%Y-%m-%dT%H:%M")) - time.timezone if "end_hour" in q else 0
                hrs = [time.strftime("%Y-%m-%dT%H:%M", time.gmtime(t)) for t in range(int(t0), int(t1) + 1, 3600)]
                out = [{"latitude": float(a), "longitude": float(b), "hourly": {"time": hrs, "temperature_2m": [10.0 + i % 7 for _ in hrs],
                        "wind_speed_10m": [20.0 + i for _ in hrs], "wind_direction_10m": [270.0 for _ in hrs]}} for i, (a, b) in enumerate(zip(lats, lons))]
                b_ = json.dumps(out if len(out) > 1 else out[0]).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b_)))
                self.end_headers(); self.wfile.write(b_)

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
        self.srv = S(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d/om" % self.srv.server_port


def daten(ns, root, win):
    """the pictures and values of 6 hours (radar / satellite every hour here, enough for the time line)"""
    import cv2, numpy as np
    d = os.path.join(root, win["key"])
    os.makedirs(d, exist_ok=True)
    base = np.zeros((512, 512, 3), np.uint8); base[:] = (60, 90, 40)
    for i in range(0, 512, 32):
        cv2.line(base, (i, 0), (i, 511), (200, 200, 200), 1); cv2.line(base, (0, i), (511, i), (200, 200, 200), 1)
    cv2.imwrite(os.path.join(d, "basis.jpg"), base)
    now = int(time.time() // 3600 * 3600)
    T = [now - 3600 * k for k in range(5, -1, -1)]
    for k in ("radar", "sat", "mini-radar", "mini-sat", "wind", "temp"):
        os.makedirs(os.path.join(d, k), exist_ok=True)
    for j, t in enumerate(T):
        r = np.zeros((512, 512, 4), np.uint8); cv2.circle(r, (200 + 30 * j, 256), 60, (255, 120, 40, 220), -1)
        cv2.imwrite(os.path.join(d, "radar", "%d.png" % t), r)
        s = np.full((512, 512, 3), 90, np.uint8); cv2.circle(s, (300, 200 + 20 * j), 90, (240, 240, 240), -1)
        cv2.imwrite(os.path.join(d, "sat", "%d.jpg" % t), s)
        for k, im in (("mini-radar", r[:, :, :3]), ("mini-sat", s)):
            cv2.imwrite(os.path.join(d, k, "%d.jpg" % t), cv2.resize(im, (128, 128)))
        with open(os.path.join(d, "wind", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "s": [15.0 + i for i in range(25)], "d": [250.0] * 25}, f)
        with open(os.path.join(d, "temp", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "c": [float(i % 9) for i in range(25)]}, f)
    return T


WEG = "() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"


def pinch(cdp, cx, cy, d0, d1, steps=8):
    pts = lambda d: [{"x": cx - d / 2, "y": cy, "id": 1}, {"x": cx + d / 2, "y": cy, "id": 2}]
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pts(d0)})
    for i in range(1, steps + 1):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": pts(d0 + (d1 - d0) * i / steps)})
        time.sleep(0.02)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def drag1(cdp, x0, y0, x1, y1, steps=8):
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0, "id": 1}]})
    for i in range(1, steps + 1):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / steps, "y": y0 + (y1 - y0) * i / steps, "id": 1}]})
        time.sleep(0.02)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def browser(ns, base, om, a):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                         ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2))):
            for huelle in (False, True):
                tag = name + (" · Hülle" if huelle else " · direkt")
                ns["WX_DETAIL"]["cache"].clear()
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
                pg.wait_for_timeout(400)
                cdp = ctx.new_cdp_session(pg)
                n0 = len(om.hits)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(st["s"] == 1 and st["k"] == "radar" and fw.locator("#wx-zr").is_hidden(), tag + ": Regenradar ohne Zoom, «⤢» versteckt")
                ok(fw.locator("#wx-zh").is_visible() and "zwei Finger" in fw.inner_text("#wx-zh"), tag + ": Hinweis «Zoomen: zwei Finger oder Doppeltipp»")
                el = fw.locator("#wx-map").bounding_box()
                if huelle:                                       # the frame box: page coordinates of the map
                    fb = pg.locator(".fx-win iframe").bounding_box(); el = dict(el, x=el["x"], y=el["y"])
                cx, cy = el["x"] + el["width"] / 2, el["y"] + el["height"] / 2
                pg.touchscreen.tap(cx, cy); pg.wait_for_timeout(120); pg.touchscreen.tap(cx, cy); pg.wait_for_timeout(500)
                st = fw.evaluate("() => WX_ZOOM.state()")
                tr_ = fw.evaluate("() => document.getElementById('wx-zl').style.transform")
                ok(abs(st["s"] - 2.5) < 0.05 and "scale(2.5)" in tr_, tag + ": Doppeltipp = 2,5× (%.2f, %s)" % (st["s"], tr_[:60]))
                ok(fw.locator("#wx-zr").is_visible() and fw.inner_text("#wx-zr").strip() == "⤢ zurück", tag + ": Knopf «⤢ zurück» sichtbar")
                pg.wait_for_timeout(900)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok("nur vergrössert" in st["note"] and len(om.hits) == n0, tag + ": Regenradar «nur vergrössert», keine Abfrage (%s)" % st["note"])
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "%s_%s_radar_zoom.jpg" % (name, "huelle" if huelle else "direkt")), type="jpeg", quality=70)
                fw.click("#wx-zr"); pg.wait_for_timeout(300)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(st["s"] == 1 and fw.locator("#wx-zr").is_hidden(), tag + ": «⤢ zurück» zeigt wieder alles")
                pinch(cdp, cx, cy, 60, 220); pg.wait_for_timeout(400)
                st = fw.evaluate("() => WX_ZOOM.state()")
                vs = pg.evaluate("() => window.visualViewport ? visualViewport.scale : 1")
                ok(st["s"] > 2.0 and abs(vs - 1) < 0.01, tag + ": zwei Finger auseinander = %.2f×, die Seite selbst zoomt nicht (%.2f)" % (st["s"], vs))
                x0 = st["x"]
                drag1(cdp, cx, cy, cx + 60, cy + 10); pg.wait_for_timeout(300)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(abs(st["x"] - x0) > 20, tag + ": ein Finger verschiebt (%.0f → %.0f)" % (x0, st["x"]))
                s_play, i0 = st["s"], st["idx"]
                fw.evaluate("() => { const r = document.querySelector('#wx-rng button[data-r=\"86400\"]'); r.click(); }")
                fw.evaluate("() => WX_ZOOM.zoomAt(2.5 / WX_ZOOM.state().s)")
                s_play = fw.evaluate("() => WX_ZOOM.state().s")
                fw.evaluate("() => document.getElementById('wx-sl').value = 0")
                fw.evaluate("() => { document.getElementById('wx-sl').dispatchEvent(new Event('input')); document.getElementById('wx-play').click(); }")
                pg.wait_for_timeout(1300)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(st["play"] and abs(st["s"] - s_play) < 1e-6 and st["idx"] > 0, tag + ": ▶ spielt mit Zoom (%.2f×, Bild %d)" % (st["s"], st["idx"]))
                fw.evaluate("() => document.getElementById('wx-play').click()")
                n1 = len(om.hits)
                fw.click("#wx-tabs button[data-k=temp]")
                fw.wait_for_function("() => WX_ZOOM.state().det > 0", timeout=15000)
                pg.wait_for_timeout(300)
                st = fw.evaluate("() => WX_ZOOM.state()")
                q = om.hits[-1] if len(om.hits) > n1 else {}
                pts = len((q.get("latitude") or [""])[0].split(",")) if q else 0
                ok(len(om.hits) == n1 + 1 and pts == 36 and "start_hour" in q and "end_hour" in q,
                   tag + ": 🌡 gezoomt = EINE Abfrage, 36 Punkte, alle Stunden (%d Abfragen, %d Punkte)" % (len(om.hits) - n1, pts))
                ok("schärfere Daten geladen" in st["note"] and abs(st["s"] - s_play) < 1e-6, tag + ": «schärfere Daten geladen», Zoom bleibt beim Reiterwechsel (%s)" % st["note"])
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "%s_%s_temp_zoom.jpg" % (name, "huelle" if huelle else "direkt")), type="jpeg", quality=70)
                fw.click("#wx-tabs button[data-k=wind]"); pg.wait_for_timeout(1200)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(len(om.hits) == n1 + 1 and "schärfere Daten geladen" in st["note"], tag + ": 💨 gleicher Ausschnitt = keine neue Abfrage, auch schärfer")
                fw.evaluate("() => { WX_ZOOM.reset(); WX_ZOOM.zoomAt(1.4); }"); pg.wait_for_timeout(1200)
                st = fw.evaluate("() => WX_ZOOM.state()")
                ok(len(om.hits) == n1 + 1 and "nur vergrössert" in st["note"], tag + ": wenig gezoomt (1,4×) = keine Abfrage")
                fw.evaluate("() => WX_ZOOM.reset()"); pg.wait_for_timeout(800)
                ok(len(om.hits) == n1 + 1 and fw.evaluate("() => WX_ZOOM.state().s") == 1, tag + ": ohne Zoom keine Abfrage")
                if huelle:
                    ok(pg.locator(".fx-win .fx-x").is_visible(), tag + ": × der Hülle sichtbar")
                ok(not fe, tag + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); ap.add_argument("--bilder", default=""); ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="wetter_zoom_")
    os.environ["MOTIONWATCH_HOME"] = tmp
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    try:
        print("Wetter-Zoom-Test mit", os.path.basename(datei), flush=True)
        ns = {"__name__": "wetter_zoom", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = tmp; ns["log_event"] = lambda *x, **k: None; ns["save_settings"] = lambda *x, **k: None
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", setup_done=True, latitude=LAT, longitude=LON, gpsmod_on=False, gps_phone=False)
        ns["WX"]["started"] = True
        om = OM(); ns["WX_URL"]["om"] = om.url
        print("A) ohne Browser")
        da = ns["wx_detail_area"]
        ok(da("0.3,0.3,0.6,0.6") == (0.28125, 0.28125, 0.625, 0.625) and da("0,0,1,1") is None and da("x") is None and da("0,0,0,0") is None,
           "wx_detail_area: auf 1/32 gerastert, ganzes Fenster / Unsinn = None")
        CFG["wx_cfg"] = {}
        try:
            ns["wx_detail"]((0.25, 0.25, 0.5, 0.5), time.time() - 7200, time.time()); off = False
        except ValueError:
            off = True
        ok(off and not om.hits, "ausgeschaltet: keine Abfrage")
        CFG["wx_cfg"] = {"on": True}
        win = ns["wx_window"]((LAT, LON)); ns["WX"]["win"] = win
        T = daten(ns, ns["wx_dir"](), win)
        d = ns["wx_detail"]((0.25, 0.25, 0.5, 0.5), T[0], T[-1])
        q = om.hits[-1]
        la = [float(x) for x in q["latitude"][0].split(",")]; lo = [float(x) for x in q["longitude"][0].split(",")]
        a0 = ns["wx_latlon"](win["x0"] + 0.25 * 512, win["y0"] + 0.25 * 512); a1 = ns["wx_latlon"](win["x0"] + 0.5 * 512, win["y0"] + 0.5 * 512)
        ok(d["n"] == 6 and len(d["h"]) == 6 and len(d["h"][0]["c"]) == 36 and len(la) == 36 and all(a1[0] < x < a0[0] for x in la) and all(a0[1] < x < a1[1] for x in lo),
           "wx_detail: 6 × 6 Punkte im Ausschnitt, 6 Stunden in EINER Abfrage")
        ok(d["h"][0]["t"] == T[0] and d["h"][-1]["t"] == T[-1], "Stunden = die Zeiten der Karten")
        n = len(om.hits); ns["wx_detail"]((0.25, 0.25, 0.5, 0.5), T[0], T[-1])
        ok(len(om.hits) == n, "gleiche Anfrage: aus dem Zwischenspeicher")
        calls = ns["WX_DETAIL"]["calls"]; keep = list(calls); calls.clear(); calls.extend([time.time()] * ns["WX_DETAIL_MAX"])
        try:
            ns["wx_detail"]((0.5, 0.5, 0.75, 0.75), T[0], T[-1]); lim = False
        except ValueError:
            lim = True
        calls.clear(); calls.extend(keep)
        ok(lim, "Grenze: höchstens %d Abfragen pro Stunde" % ns["WX_DETAIL_MAX"])
        for k in ("Zoom back", "only enlarged", "sharper data loaded", "Zoom: two fingers or double tap"):
            ok(ns["DE"].get(k) and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text 5 Sprachen: " + k)
        ok("<b>Zoomen:</b>" in ns["HELP_PAGE"] and "<b>Zoom:</b>" in ns["HELP_PAGE"] and all("⤢" in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung «Zoomen» in 5 Sprachen")
        if not a.ohne_browser:
            print("B) Browser")
            assert ns["web_pw_set"](PW)[0]
            ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
            c = ws.app.test_client()
            hd = {"Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()}
            r = c.get("/api/wetter?detail=1&a=0,0,1,1&von=%d&bis=%d" % (T[0], T[-1]), headers=hd)
            ok(r.status_code == 400, "/api/wetter?detail=1 ganzes Fenster = 400 (nichts zu schärfen)")
            n = len(om.hits)
            r = c.get("/api/wetter?detail=1&a=0.3,0.3,0.6,0.6&von=%d&bis=%d" % (T[0], T[-1]), headers=hd)
            j = r.get_json()
            ok(r.status_code == 200 and j["ok"] and j["n"] == 6 and j["a"] == [0.28125, 0.28125, 0.625, 0.625] and len(om.hits) == n + 1
               and "max-age" in r.headers.get("Cache-Control", ""), "/api/wetter?detail=1: Ausschnitt gerastert, eine Abfrage, Zwischenspeicher-Kopf")
            from werkzeug.serving import make_server
            httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            try:
                browser(ns, "http://127.0.0.1:%d" % httpd.server_port, om, a)
            finally:
                httpd.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(FAIL) if FAIL else "Alles gut.")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
