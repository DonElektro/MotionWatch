#!/usr/bin/env python3
"""Test «⛅ Wetter» – Vorhersage auf der Karte (Teil 639zzzzzzzzzzw; Besitzer 19.12.2026: «auch einen Vorhersage Bereich», Skizze A:
ein Schieber durch die Zeit – links Verlauf (blau), weisser Strich = jetzt, rechts Vorhersage (orange), Abzeichen «Vorhersage» oben rechts
nur in der Zukunft, Zeit unten links, Knöpfe 2 Std. / 24 Std. / 3 Tage nach vorne). Ohne echtes Internet: Open-Meteo ist ein falscher
Dienst auf 127.0.0.1, die Karten liegen als Dateien im Wegwerf-Ordner.

  python3 werkzeuge/wetter_vorhersage_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser] [--bilder ORDNER]

A) ohne Browser: Selbsttest wx_selftest; die stündliche 5 × 5-Abfrage holt die Zukunft mit (KEINE zusätzliche Abfrage; Regen, Temperatur,
   Wind, Wolkendecke, nur Stunden nach jetzt, höchstens 3 Tage) -> zukunft.json; Wind / Temperatur von jetzt wie bisher; /api/wetter
   zeigt die Stunden («fut»), ?zukunft=1 die Werte (aus = nichts); offline: die letzte Vorhersage bleibt, Fehler gemerkt; Seite:
   Knöpfe «Verlauf» + «Vorhersage» (2 Std. / 24 Std. / 3 Tage), Abzeichen, Zeitleiste, deutsche Texte, JavaScript gültig; Texte und
   Anleitung in 5 Sprachen.
B) Browser (nur mit --browser, Playwright; Handy 390 × 844, direkt und in der Hülle aus Mehr): Zeitleiste = Verlauf + jetzt + Zukunft
   (Schieber-Länge, Start auf «jetzt», Balken blau / orange + weisser Strich); Abzeichen «Vorhersage» nur in der Zukunft, Hinweis «gröber
   als das Radar», Zeit unten links; Knöpfe 2 Std. / 24 Std. / 3 Tage = 2 / 24 / 72 Zukunftsbilder; Satellit = «Wolkendecke»; Temperatur;
   ▶ läuft vom Verlauf in die Vorhersage; offline-Hinweis bei alter Vorhersage; × der Hülle; keine JS-Fehler.
"""
import argparse, base64, glob, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FAIL = []
LAT, LON = 47.05, 8.31
PW = "Vorh-" + base64.b16encode(os.urandom(4)).decode().lower()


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
    """a fake Open-Meteo: the forecast of the place (one point) and the 25 points (current + hourly in UTC, from 2 h ago, 80 h)"""
    def __init__(self):
        self.hits = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                me.hits.append(q)
                lats = q.get("latitude", [""])[0].split(",")
                if "minutely_15" in q:                      # 19.12.2026: the fine rain of the first hours (every 15 min)
                    m0 = int(time.time()) // 900 * 900
                    ms = [time.strftime("%Y-%m-%dT%H:%M", time.gmtime(m0 + 900 * k)) for k in range(30)]
                    out = [{"minutely_15": {"time": ms, "precipitation": [0.5 if i % 3 == 0 else 0.0 for _ in ms]}} for i in range(len(lats))]
                    out = out if len(out) > 1 else out[0]
                elif "current" not in q:
                    out = {"utc_offset_seconds": 0, "hourly": {"time": []}, "daily": {}}
                else:
                    h0 = int(time.time()) // 3600 * 3600 - 7200
                    hrs = [time.strftime("%Y-%m-%dT%H:%M", time.gmtime(h0 + 3600 * k)) for k in range(80)]
                    out = [{"current": {"wind_speed_10m": 10 + i, "wind_direction_10m": 270, "temperature_2m": 1.0 + i},
                            "hourly": {"time": hrs, "temperature_2m": [5.0 + i for _ in hrs], "precipitation": [0.0 if i % 2 else 2.5 for _ in hrs],
                                       "wind_speed_10m": [20.0 + i for _ in hrs], "wind_direction_10m": [250.0 for _ in hrs],
                                       "cloud_cover": [90 if i < 12 else 10 for _ in hrs]}} for i in range(len(lats))]
                    out = out if len(out) > 1 else out[0]
                b_ = json.dumps(out).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b_)))
                self.end_headers(); self.wfile.write(b_)

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
        self.srv = S(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d/om" % self.srv.server_port


def bilder_verlauf(root, win):
    """6 hourly radar / satellite pictures + wind / temperature (the history) and the ground map"""
    import cv2, numpy as np
    d = os.path.join(root, win["key"])
    for k in ("radar", "sat", "mini-radar", "mini-sat", "wind", "temp"):
        os.makedirs(os.path.join(d, k), exist_ok=True)
    base = np.zeros((512, 512, 3), np.uint8); base[:] = (60, 90, 40)
    cv2.imwrite(os.path.join(d, "basis.jpg"), base)
    now = int(time.time() // 3600 * 3600)
    T = [now - 3600 * k for k in range(5, -1, -1)]
    for j, t in enumerate(T):
        r = np.zeros((512, 512, 4), np.uint8); cv2.circle(r, (200 + 30 * j, 256), 60, (255, 120, 40, 220), -1)
        cv2.imwrite(os.path.join(d, "radar", "%d.png" % t), r)
        s = np.full((512, 512, 3), 90, np.uint8); cv2.imwrite(os.path.join(d, "sat", "%d.jpg" % t), s)
        for k, im in (("mini-radar", r[:, :, :3]), ("mini-sat", s)):
            cv2.imwrite(os.path.join(d, k, "%d.jpg" % t), cv2.resize(im, (128, 128)))
        with open(os.path.join(d, "wind", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "s": [15.0] * 25, "d": [250.0] * 25}, f)
        with open(os.path.join(d, "temp", "%d.json" % t), "w") as f:
            json.dump({"t": t, "n": 5, "c": [float(i % 9) for i in range(25)]}, f)
    return T


def zukunft(ns, win, got):
    """zukunft.json: hours after now (up to 72), rain in the left half, clouds on top"""
    now = int(time.time()); h0 = now // 3600 * 3600
    h = [{"t": h0 + 3600 * k, "c": [3.0 + i % 5 for i in range(25)], "s": [25.0] * 25, "d": [200.0] * 25,
          "p": [3.0 if i % 5 < 2 else 0.0 for i in range(25)], "k": [80 if i < 10 else 20 for i in range(25)]} for k in range(1, 73)]
    with open(os.path.join(ns["wx_dir"](), win["key"], "zukunft.json"), "w") as f:
        json.dump({"got": got, "n": 5, "h": h}, f)
    ns["WX"]["fut"] = None


WEG = "() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"


def browser(ns, base, a, win):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        kw = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        for huelle in (False, True):
            tag = "handy" + (" · Hülle" if huelle else " · direkt")
            zukunft(ns, win, int(time.time())); ns["WX"]["err"].pop("hourly", None)
            ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
            ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
            pg = ctx.new_page(); fe = []
            pg.on("pageerror", lambda e: fe.append(str(e)[:300]))

            def oeffnen():
                if huelle:
                    pg.goto(base + "/more", wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.MWFX && document.querySelector('a[href=\"/wetter\"]')", timeout=30000)
                    pg.wait_for_timeout(600); pg.evaluate(WEG)
                    pg.evaluate("() => { const a = document.querySelector('main a[href=\"/wetter\"]'); a.scrollIntoView({block: 'center'}); }")
                    pg.click("main a[href=\"/wetter\"]")
                    pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.WX_ZOOM; } catch (e) { return false; } }", timeout=60000)
                    fw_ = [f for f in pg.frames if "/wetter" in f.url][0]
                else:
                    pg.goto(base + "/wetter", wait_until="domcontentloaded")
                    fw_ = pg.main_frame
                fw_.wait_for_function("() => window.WX_ZOOM && WX_ZOOM.state().futn > 0 && document.getElementById('wx-img').complete && !document.getElementById('wx-img').hidden", timeout=30000)
                fw_.evaluate("() => document.getElementById('wx-map').scrollIntoView({block: 'center'})")
                pg.wait_for_timeout(300)
                return fw_
            fw = oeffnen()
            S = lambda: fw.evaluate("() => WX_ZOOM.state()")
            gehe = lambda i: fw.evaluate("i => { const s = document.getElementById('wx-sl'); s.value = i; s.dispatchEvent(new Event('input')); }", i)
            st = S()
            ok(st["k"] == "radar" and st["np"] == 3 and st["nf"] == 2 and st["fr"] == 7200,
               tag + ": Zeitleiste = 2 Std. zurück (3 Radarbilder) + 2 Std. voraus (%s / %s)" % (st["np"], st["nf"]))
            mx = int(fw.evaluate("() => document.getElementById('wx-sl').max"))
            ok(mx == st["np"] + st["nf"] - 1 and st["idx"] == st["np"] - 1 and not st["fut"], tag + ": Schieber bis in die Zukunft, Start auf «jetzt» (%d / %d)" % (st["idx"], mx))
            ok(fw.locator("#wx-fcb").is_hidden() and fw.inner_text("#wx-fh").strip() == "", tag + ": jetzt = kein Abzeichen, kein Hinweis")
            bg = fw.evaluate("() => getComputedStyle(document.getElementById('wx-tlb')).backgroundImage")
            ln = fw.evaluate("() => { const l = document.getElementById('wx-tln').getBoundingClientRect(), b = document.getElementById('wx-tlb').getBoundingClientRect(); return [(l.left + l.width / 2 - b.left) / b.width, getComputedStyle(document.getElementById('wx-tln')).backgroundColor]; }")
            ok("rgb(61, 155, 255)" in bg and "rgb(255, 140, 26)" in bg, tag + ": Balken links blau, rechts orange")
            p_ = (st["np"] - 1) / mx
            ok(abs(ln[0] - p_) < 0.04 and ln[1] == "rgb(255, 255, 255)", tag + ": weisser Strich bei «jetzt» (%.3f ≈ %.3f)" % (ln[0], p_))
            gehe(mx); pg.wait_for_timeout(300); st = S()
            ok(st["fut"] and fw.locator("#wx-fcb").is_visible() and fw.inner_text("#wx-fcb").strip() == "Vorhersage", tag + ": Zukunft = Abzeichen «Vorhersage»")
            bb, mb = fw.locator("#wx-fcb").bounding_box(), fw.locator("#wx-map").bounding_box()
            ok(bb["x"] + bb["width"] > mb["x"] + mb["width"] - 20 and bb["y"] < mb["y"] + 20, tag + ": Abzeichen oben rechts auf der Karte")
            ok("gröber als das Radar" in fw.inner_text("#wx-fh"), tag + ": Hinweis «Vorhersage aus dem Wettermodell – gröber als das Radar»")
            cap = fw.inner_text("#wx-cap")
            cb = fw.locator("#wx-cap").bounding_box()
            ok(re.search(r"\d\d:\d\d", cap) and "Regen am Standort" in cap and cb["x"] < mb["x"] + 20 and cb["y"] > mb["y"] + mb["height"] / 2,
               tag + ": Zeit unten links (%s)" % cap)
            ok(fw.locator("#wx-cv").is_visible() and fw.locator("#wx-img").is_hidden(), tag + ": Regen der Vorhersage als Farbschicht")
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, "handy_%s_radar_zukunft.jpg" % ("huelle" if huelle else "direkt")), type="jpeg", quality=70)
            gehe(0); pg.wait_for_timeout(200)
            ok(not S()["fut"] and fw.locator("#wx-fcb").is_hidden(), tag + ": Vergangenheit = kein Abzeichen")
            for f_, p_, n_ in ((7200, 3, 2), (259200, 6, 72), (86400, 6, 24)):      # 23.12.2026: one choice for both sides
                b_ = "#wx-rng button[data-f=\"%d\"]" % f_
                fw.click(b_); pg.wait_for_timeout(200); st = S()
                ok(st["nf"] == n_ and st["np"] == p_ and st["idx"] == p_ - 1 and fw.get_attribute(b_, "aria-pressed") == "true", tag + ": Knopf %s = %d Bilder zurück, %d voraus" % (fw.inner_text(b_), st["np"], st["nf"]))
            ok([fw.inner_text("#wx-rng button[data-f=\"%d\"]" % f_).strip() for f_ in (7200, 86400, 259200)] == ["2 Std.", "24 Std.", "Tage"] and fw.locator("#wx-frng").count() == 0
               and fw.inner_text("#wx-tl0") == "jetzt" and "24 Std." in fw.inner_text("#wx-tle"), tag + ": eine Zeitwahl «2 Std. / 24 Std. / Tage», darunter «jetzt» und das Ende (%s)" % fw.inner_text("#wx-tle"))
            fw.click("#wx-play"); pg.wait_for_timeout(250); st0 = S()
            ok(st0["play"] and st0["idx"] < 5, tag + ": ▶ beginnt im Verlauf (Bild %d)" % st0["idx"])
            try:
                fw.wait_for_function("() => WX_ZOOM.state().fut", timeout=20000); vor = True
            except Exception:
                vor = False
            ok(vor and fw.locator("#wx-fcb").is_visible(), tag + ": ▶ läuft über «jetzt» in die Vorhersage")
            fw.evaluate("() => { if (WX_ZOOM.state().play) document.getElementById('wx-play').click(); }")
            fw.click("#wx-tabs button[data-k=sat]"); pg.wait_for_timeout(300)
            gehe(int(fw.evaluate("() => document.getElementById('wx-sl').max"))); pg.wait_for_timeout(300)
            ok("Wolkendecke" in fw.inner_text("#wx-fh") and "Wolkendecke" in fw.inner_text("#wx-cap") and fw.locator("#wx-fcb").is_visible(),
               tag + ": Satellit in der Zukunft = «Wolkendecke» aus dem Modell (%s)" % fw.inner_text("#wx-cap"))
            fw.click("#wx-tabs button[data-k=temp]"); pg.wait_for_timeout(500)
            gehe(int(fw.evaluate("() => document.getElementById('wx-sl').max"))); pg.wait_for_timeout(300)
            ok("Temperatur am Standort" in fw.inner_text("#wx-cap") and S()["fut"], tag + ": Temperatur der Zukunft (%s)" % fw.inner_text("#wx-cap"))
            fw.click("#wx-tabs button[data-k=wind]"); pg.wait_for_timeout(500)
            gehe(int(fw.evaluate("() => document.getElementById('wx-sl').max"))); pg.wait_for_timeout(300)
            ok("Wind am Standort" in fw.inner_text("#wx-cap") and S()["fut"], tag + ": Wind der Zukunft (%s)" % fw.inner_text("#wx-cap"))
            if huelle:
                ok(pg.locator(".fx-win .fx-x").is_visible(), tag + ": × der Hülle sichtbar")
            # offline: the last saved forecast (5 h old) with the hint
            zukunft(ns, win, int(time.time()) - 5 * 3600); ns["WX"]["err"]["hourly"] = "offline"
            fw = oeffnen()
            gehe(int(fw.evaluate("() => document.getElementById('wx-sl').max"))); pg.wait_for_timeout(300)
            ok("offline" in fw.inner_text("#wx-fh") and fw.locator("#wx-fcb").is_visible(), tag + ": offline = letzte Vorhersage mit Hinweis «offline» (%s)" % fw.inner_text("#wx-fh")[:80])
            ns["WX"]["err"].pop("hourly", None)
            ok(not fe, tag + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); ap.add_argument("--bilder", default=""); ap.add_argument("--browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="wetter_vorh_")
    os.environ["MOTIONWATCH_HOME"] = tmp
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    try:
        print("Wetter-Vorhersage-Test mit", os.path.basename(datei), flush=True)
        rest = 3600 - time.time() % 3600                         # the hours of the forecast count from the full hour: never run across it
        if rest < 180:                                           # (25.12.2026, 13:00:15 on GitHub: loaded before one o'clock, read after it = «+23 Std.»)
            print("   gleich volle Stunde: %d s warten" % (rest + 2), flush=True); time.sleep(rest + 2)
        ns = {"__name__": "wetter_vorhersage", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = tmp; ns["log_event"] = lambda *x, **k: None; ns["save_settings"] = lambda *x, **k: None
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", setup_done=True, latitude=LAT, longitude=LON, gpsmod_on=False, gps_phone=False)
        ns["WX"]["started"] = True
        om = OM()
        dead = "http://127.0.0.1:9/x"
        ns["WX_URL"].update(om=om.url, rv=dead, sat=dead, base=dead, lines=dead)
        print("A) ohne Browser")
        try:
            r = ns["wx_selftest"](); st_ok = True
        except Exception as e:
            r, st_ok = repr(e)[:200], False
        ok(st_ok, "Selbsttest wx_selftest: %s" % r)
        CFG["wx_cfg"] = {"on": True}
        win = ns["wx_window"]((LAT, LON)); ns["WX"]["win"] = win
        root = os.path.join(ns["wx_dir"](), win["key"])
        t0 = time.time()
        ns["wx_hourly"](win, (LAT, LON))
        ok(len(om.hits) == 3, "3 Abfragen pro Stunde (Vorhersage am Ort + 64 Punkte + 144 Punkte fein): %d" % len(om.hits))
        q = om.hits[1]
        ok("current" in q and set(q.get("hourly", [""])[0].split(",")) >= {"temperature_2m", "precipitation", "wind_speed_10m", "wind_direction_10m", "cloud_cover"}
           and int(q.get("forecast_hours", ["0"])[0]) >= 72 and len(q["latitude"][0].split(",")) == 64,
           "Zukunft in DERSELBEN 8 × 8-Abfrage wie der Wind (Regen, Temperatur, Wind, Wolkendecke, 3 Tage)")
        ok(len(ns["wx_frames"](win["key"], "wind")) == 1 and len(ns["wx_frames"](win["key"], "temp")) == 1, "Wind und Temperatur von jetzt wie bisher")
        fu = json.load(open(os.path.join(root, "zukunft.json")))
        H = fu["h"]
        Q = (fu.get("q") or {}).get("h") or []
        ok(fu.get("q", {}).get("n") == 12 and 20 <= len(Q) <= 24 and all(h["t"] % 900 == 0 and len(h["p"]) == 144 for h in Q) and Q[0]["p"][0] == 2.0 and Q[0]["p"][1] == 0.0,
           "fein: die ersten 6 Std. alle 15 Min., 12 × 12 Punkte, mm/h (%d Schritte)" % len(Q))
        ok(len(om.hits[2].get("latitude", [""])[0].split(",")) == 144 and om.hits[2].get("forecast_minutely_15", ["0"])[0] == "26", "feine Abfrage: 144 Punkte, 6 Std.")
        ok(fu["n"] == 8 and H and all(h["t"] > t0 - 1 and h["t"] <= t0 + 72 * 3600 + 1 for h in H) and 70 <= len(H) <= 72,
           "zukunft.json: nur Stunden nach jetzt, höchstens 3 Tage (%d Stunden)" % len(H))
        ok(all(len(H[0][k]) == 64 for k in "cspdk") and H[0]["p"][0] == 2.5 and H[0]["p"][1] == 0.0 and H[0]["k"][0] == 90 and H[0]["c"][63] == 68.0,
           "Werte je Stunde: Regen, Temperatur, Wind, Richtung, Wolkendecke (64 Punkte)")
        st = ns["wx_state"]("view")
        ok(st["fut"] and st["fut"]["t"] == [h["t"] for h in H] and st["fut"]["got"] >= int(t0) - 1, "/api/wetter: die Stunden der Vorhersage («fut»)")
        from flask import Flask, g, request, jsonify
        app = Flask("t")

        @app.before_request
        def _r():
            g.role = request.headers.get("X-Rolle", "admin")

        ns["_639zzzzzzzzzzw_routes"](app, lambda o, c_=200: (jsonify(o), c_), lambda: request.get_json(silent=True) or {})
        cl = app.test_client()
        j = cl.get("/api/wetter?zukunft=1", headers={"X-Rolle": "view"}).get_json()
        ok(j["ok"] and len(j["h"]) == len(H) and j["n"] == 8 and j["h"][0]["k"][0] == 90, "/api/wetter?zukunft=1: alle Werte (auch für Zuschauer)")
        CFG["wx_cfg"] = {}
        j = cl.get("/api/wetter?zukunft=1").get_json()
        ok(not j["ok"], "ausgeschaltet: keine Vorhersage")
        CFG["wx_cfg"] = {"on": True}
        print("   offline")
        mt = os.path.getmtime(os.path.join(root, "zukunft.json"))
        ns["WX_URL"]["om"] = dead
        try:
            ns["wx_hourly"](win, (LAT, LON)); fehler = False
        except Exception:
            fehler = True
        ns["WX"]["err"]["hourly"] = "offline"
        st = ns["wx_state"]("view")
        ok(fehler and os.path.getmtime(os.path.join(root, "zukunft.json")) == mt and st["fut"] and st["fut"]["t"] and st["err"].get("hourly"),
           "offline: die letzte gespeicherte Vorhersage bleibt, Fehler gemerkt")
        ns["WX"]["err"].pop("hourly", None); ns["WX_URL"]["om"] = om.url
        print("   Seite")
        html = cl.get("/wetter").get_data(as_text=True)
        ok(all('data-r="%s" data-f="%d"' % rf_ in html for rf_ in (("7200", 7200), ("86400", 86400), ("0", 259200))), "eine Zeitwahl: 2 Std. / 24 Std. / Tage (7 zurück, 3 voraus)")
        ok('id="wx-fcb" data-i18n="Forecast" hidden' in html and 'id="wx-tlb"' in html and 'id="wx-tln"' in html and 'id="wx-fh"' in html,
           "Abzeichen (versteckt bis Zukunft), Balken mit Strich, Hinweis")
        for s_ in ("Vorhersage aus dem Wettermodell – gröber als das Radar", "Wolkendecke aus dem Wettermodell", "\"Days\": \"Tage\"", "\"Looking back\": \"Verlauf\"",
                   "\"Looking ahead\": \"Vorhersage\"", "offline – die letzte gespeicherte Vorhersage"):
            ok(s_ in html, "deutscher Text auf der Seite: " + s_)
        if shutil.which("node"):
            js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
            p = os.path.join(tmp, "s.js"); open(p, "w").write(js)
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            ok(r.returncode == 0, "JavaScript gültig " + r.stderr[:300])
        for k in ("Days", "Looking back", "Looking ahead", "Forecast from the weather model - coarser than the radar",
                  "Cloud cover from the weather model - not a satellite picture", "Forecast from the weather model", "Cloud cover", "Rain at the place",
                  "offline - the last saved forecast from"):
            ok(ns["DE"].get(k) and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text 5 Sprachen: " + k)
        ok("<b>Vorhersage auf der Karte:</b>" in ns["HELP_PAGE"] and "<b>Forecast on the map:</b>" in ns["HELP_PAGE"]
           and all("Open-Meteo, " in ns["HELP_X"].get(L, "") and "8 × 8" in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")), "Anleitung in 5 Sprachen")
        if a.browser:
            try:
                import playwright  # noqa: F401
                pw_ok = True
            except ImportError:
                pw_ok = False
            if not pw_ok:
                print("B) Browser: nicht verfügbar (kein Playwright)")
            else:
                print("B) Browser")
                bilder_verlauf(ns["wx_dir"](), win)
                assert ns["web_pw_set"](PW)[0]
                ws = ns["WebStream"](None); ws._serve = lambda app_, ctx: None; ws.start()
                from werkzeug.serving import make_server
                httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
                threading.Thread(target=httpd.serve_forever, daemon=True).start()
                try:
                    browser(ns, "http://127.0.0.1:%d" % httpd.server_port, a, win)
                finally:
                    httpd.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(FAIL) if FAIL else "Alles gut.")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
