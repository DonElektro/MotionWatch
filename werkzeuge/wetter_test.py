#!/usr/bin/env python3
"""Test «🌦 Wetter» (Teil 639zzzzzzzzzzw, Besitzer 13.12.2026) – ohne echtes Internet.

  python3 werkzeuge/wetter_test.py [--datei webcam_bewegung_X_Y_Z.py]

Lädt das gebaute Programm (mit Zusatzdatei) als Modul, setzt einen Wegwerf-Ordner und einen falschen Kartendienst auf 127.0.0.1
(RainViewer-Liste + Radar-Kacheln, NASA-GIBS-Kacheln, EUMETView-WMS, Open-Meteo) und prüft:
  1. eine Runde holt Grundkarte, 3 Radarbilder (zusammengesetzt aus Kacheln, Ausschnitt 512 px um den Ort), Satellit, Wind (5 × 5),
     Temperatur (5 × 5, gleiche Abfrage wie der Wind, 4.98.0), Vorhersage; Vorschaubilder; die zweite Runde holt nichts doppelt;
  1b. Satellit (4.98.0): neuestes Bild laut GetCapabilities mit TIME holen, unter seiner Bildzeit speichern, gleiche Zeit nicht
     doppelt, neue Zeit = neues Bild; alter Dienst ohne Zeiten: gleiches Bild auch nach Neustart nicht nochmals;
  2. Warnungen: Regen kommt näher (aus den Radarbildern, 60 -> 30 -> 12 km), Gewitter (Wettercode der Vorhersage) -> Push mit
     «WETTERWARNUNG»; Sperrzeit: kein zweites Mal; Test-Warnung;
  3. offline: Fehler gemerkt, die gespeicherten Bilder bleiben, die Seite zeigt sie weiter;
  4. Aufräumen: älter als «Tage» und über der MB-Grenze weg, fremde leere Fenster weg;
  5. Web: /api/wetter (Zuschauer sieht, ändert nichts; Administrator stellt um), /wetter/bild (nur gültige Namen), /wetter (Seite,
     deutsche Texte, JavaScript gültig mit node --check, falls node da ist), Mehr › Unterwegs nach Claude, Fenster-Knopf.
"""
import argparse, glob, http.server, importlib.util, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FAIL = []
LAT, LON = 47.05, 8.31


def ok(c, what):
    print(("  ok  " if c else "  FEHLER  ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    return max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("3_0_2.py")), key=key)


def laden(datei):
    spec = importlib.util.spec_from_file_location("moveeye_wetter", datei)
    m = importlib.util.module_from_spec(spec)
    sys.modules["moveeye_wetter"] = m
    alt = os.getcwd()
    try:
        os.chdir(os.path.dirname(datei))
        spec.loader.exec_module(m)
    finally:
        os.chdir(alt)
    return m


class Dienst:
    """the fake map services; rain blob east of the place, distance per radar frame (px in the world at zoom 7)"""
    def __init__(self, m):
        import cv2, numpy as np
        self.cv2, self.np, self.m = cv2, np, m
        self.wx, self.wy = m.wx_world(LAT, LON)
        self.now = int(time.time())
        self.frames = [(self.now - 3000, "a1"), (self.now - 1800, "a2"), (self.now - 600, "a3")]
        kmpx = 40075.016 * __import__("math").cos(__import__("math").radians(LAT)) / (256 * 128)
        self.dist = {"a1": 60 / kmpx, "a2": 30 / kmpx, "a3": 12 / kmpx}
        self.hits = []
        self.sat_times = None                          # None = no GetCapabilities (old server); else the list of picture times
        self.sat_asked = []
        dienst = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, code, ct, data):
                self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(data)))
                self.end_headers(); self.wfile.write(data)

            def do_GET(self):
                u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); dienst.hits.append(u.path)
                try:
                    code, ct, data = dienst.antwort(u.path, q)
                except Exception as e:
                    code, ct, data = 500, "text/plain", str(e).encode()
                self.send(code, ct, data)

        self.srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H); self.srv.daemon_threads = True
        self.base = "http://127.0.0.1:%d" % self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def png(self, im):
        return self.cv2.imencode(".png", im)[1].tobytes()

    def jpg(self, im):
        return self.cv2.imencode(".jpg", im)[1].tobytes()

    def antwort(self, p, q):
        np, cv2 = self.np, self.cv2
        if p == "/rv/weather-maps.json":
            return 200, "application/json", json.dumps({"version": "2.0", "host": self.base, "radar": {"past": [
                {"time": t, "path": "/v2/radar/" + k} for t, k in self.frames]}}).encode()
        m = re.match(r"^/v2/radar/(\w+)/256/7/(\d+)/(\d+)/2/1_0\.png$", p)
        if m:
            k, tx, ty = m.group(1), int(m.group(2)), int(m.group(3))
            im = np.zeros((256, 256, 4), np.uint8)
            bx, by = self.wx + self.dist[k] + 25, self.wy                   # blob of radius 25 px: its near edge at the distance
            cv2.circle(im, (int(bx - tx * 256), int(by - ty * 256)), 25, (255, 160, 60, 255), -1)
            if not im[:, :, 3].any():
                return 404, "text/plain", b"empty"
            return 200, "image/png", self.png(im)
        if p.startswith("/gibs/base/"):
            return 200, "image/jpeg", self.jpg(np.full((256, 256, 3), (90, 60, 30), np.uint8))
        if p.startswith("/gibs/lines/"):
            im = np.zeros((256, 256, 4), np.uint8); cv2.line(im, (0, 128), (255, 128), (255, 255, 255, 255), 2)
            return 200, "image/png", self.png(im)
        if p == "/mtg_fd/rgb_geocolour/ows":
            if self.sat_times is None or q.get("request") != "GetCapabilities":
                return 404, "text/plain", b"no"
            dim = ",".join(self.sat_times)
            return 200, "text/xml", ('<?xml version="1.0"?><WMS_Capabilities><Capability><Layer><Name>rgb_geocolour</Name>'
                                     '<Dimension name="time" default="%s" units="ISO8601">%s</Dimension></Layer></Capability>'
                                     '</WMS_Capabilities>' % (self.sat_times[-1], dim)).encode()
        if p == "/wms":
            if q.get("crs") != "EPSG:3857" or q.get("width") != "512" or len(q.get("bbox", "").split(",")) != 4:
                return 200, "application/vnd.ogc.se_xml", b"<ServiceException>bad request</ServiceException>"
            self.sat_asked.append(q.get("time"))
            # like EUMETView: without TIME always the same (default) picture; with TIME the picture of that time
            g = 200 if not q.get("time") else 40 + (sum(map(ord, q["time"])) * 37) % 200
            return 200, "image/jpeg", self.jpg(np.full((512, 512, 3), (g, g, g), np.uint8))
        if p == "/om":
            if "current" in q:
                n = len(q["latitude"].split(","))
                return 200, "application/json", json.dumps([{"current": {"wind_speed_10m": 10 + i, "wind_direction_10m": 270, "temperature_2m": -2.0 + i}}
                                                            for i in range(n)]).encode()
            import datetime as dt
            now = dt.datetime.now().replace(minute=0, second=0, microsecond=0)
            off = int(round((dt.datetime.now() - dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)).total_seconds() / 60.0)) * 60
            ts = [(now + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(48)]
            code = [1] * 48; code[2] = 95
            return 200, "application/json", json.dumps({"utc_offset_seconds": off, "timezone_abbreviation": "CET",
                "hourly": {"time": ts, "temperature_2m": [10.0] * 48, "precipitation": [0.5] * 48, "precipitation_probability": [50] * 48,
                           "wind_gusts_10m": [30] * 48, "weather_code": code, "cape": [100] * 48},
                "daily": {"time": [now.strftime("%Y-%m-%d")], "weather_code": [95], "temperature_2m_max": [12], "temperature_2m_min": [5],
                          "precipitation_sum": [3.2], "wind_gusts_10m_max": [40]}}).encode()
        return 404, "text/plain", b"?"


class Notifier:
    def __init__(self):
        self.sent = []

    def info(self, text, link="", title="", **k):
        self.sent.append((title, text)); return True

    def configured(self):
        return True


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="wetter_test_")
    os.environ["HOME"] = tmp
    try:
        print("Wetter-Test mit", os.path.basename(datei))
        m = laden(datei)
        m.WX["started"] = True                       # never the real background thread
        m.DATA_DIR = os.path.join(tmp, "data"); os.makedirs(m.DATA_DIR)
        m.save_settings = lambda *a_, **k_: None
        m.CFG["latitude"], m.CFG["longitude"] = LAT, LON
        m.CFG["gpsmod_on"] = False; m.CFG["gps_phone"] = False; m.CFG["notify_on"] = True
        m.CFG["wx_cfg"] = {}
        m.WX_PAUSE = 0; m.WX["test"] = True
        d = Dienst(m)
        m.WX_URL.update(rv=d.base + "/rv/weather-maps.json", sat=d.base + "/wms", om=d.base + "/om",
                        base=d.base + "/gibs/base/{z}/{y}/{x}.jpeg", lines=d.base + "/gibs/lines/{z}/{y}/{x}.png")
        nt = Notifier()
        m.WATCH_REF["w"] = type("W", (), {"notifier": nt})()

        print("0. ab Werk aus (Besitzer 13.12.2026)")
        m.wx_cycle()
        ok(m.WX["state"] == "off" and not d.hits and not m.WX["warns"], "ab Werk: nichts geholt, keine Warnung")
        c0 = m.wx_cfg()
        ok(not c0["on"] and not (c0["thunder"] or c0["rain"] or c0["frost"]), "Karten und neue Warnungen ab Werk aus")
        code, ans = m.wx_do({"action": "set", "key": "on", "value": True})
        ok(code == 400 and ans["error"] == "confirm" and not m.wx_cfg()["on"], "Einschalten ohne Hinweis-OK abgelehnt")
        code, ans = m.wx_do({"action": "set", "key": "on", "value": True, "confirm": True})
        ok(code == 200 and m.wx_cfg()["on"], "Einschalten mit OK")
        import types
        tkm = types.ModuleType("tkinter"); mb = types.ModuleType("tkinter.messagebox"); asked = []
        mb.askokcancel = lambda title, text, parent=None: (asked.append(text), False)[1]; tkm.messagebox = mb
        sys.modules.setdefault("tkinter", tkm); sys.modules["tkinter.messagebox"] = mb
        try:
            import tkinter as _tk; _tk.messagebox = mb
        except Exception:
            pass
        opened = []; app = type("A", (), {"_open_page": lambda self, p: opened.append(p)})()
        m.CFG["wx_cfg"] = {}
        m.wx_tk_open(app)
        ok(asked and "1 km" in asked[0] and "privaten" in asked[0] and not m.wx_cfg()["on"] and opened == ["/wetter"], "Pi-Fenster: Hinweis, Abbrechen = bleibt aus, Seite öffnet")
        mb.askokcancel = lambda title, text, parent=None: True
        m.wx_tk_open(app)
        ok(m.wx_cfg()["on"], "Pi-Fenster: OK = eingeschaltet")
        m.CFG["wx_cfg"] = {"on": True, "thunder": True, "rain": True, "frost": True}

        print("1. eine Runde")
        t0 = time.time(); m.wx_cycle(); dt_ = time.time() - t0
        win = m.WX["win"]; root = os.path.join(m.DATA_DIR, "wetterkarten", win["key"])
        ok(not m.WX["err"], "keine Fehler: %s" % m.WX["err"])
        ok(os.path.isfile(os.path.join(root, "basis.jpg")) and os.path.isfile(os.path.join(root, "linien.png")), "Grundkarte + Grenzen")
        ok(m.wx_frames(win["key"], "radar") == [t for t, _k in d.frames], "3 Radarbilder mit ihren Zeiten")
        ok(len(m.wx_frames(win["key"], "sat")) == 1 and len(m.wx_frames(win["key"], "wind")) == 1, "Satellit und Wind gespeichert")
        tf = m.wx_frames(win["key"], "temp")
        ok(tf == m.wx_frames(win["key"], "wind"), "Temperatur-Karte stündlich mit dem Wind (keine eigene Abfrage): %s" % tf)
        tj = json.load(open(os.path.join(root, "temp", "%d.json" % tf[0])))
        ok(tj["n"] == 8 and len(tj["c"]) == 64 and tj["c"][0] == -2.0 and tj["c"][63] == 61.0, "Temperatur 8 × 8 in °C (19.12.2026: feiner, vorher 5 × 5)")
        ok(sum(1 for h in d.hits if h == "/om") == 2, "Open-Meteo: weiter nur 2 Abfragen pro Stunde (Vorhersage + Punkte)")
        ok(len(os.listdir(os.path.join(root, "mini-radar"))) == 3 and len(os.listdir(os.path.join(root, "mini-sat"))) == 1, "Vorschaubilder")
        im = d.cv2.imread(os.path.join(root, "radar", "%d.png" % d.frames[-1][0]), d.cv2.IMREAD_UNCHANGED)
        ok(im is not None and im.shape == (512, 512, 4), "Radarbild 512 × 512 mit Alpha")
        ok(abs(m.wx_rain_dist(win, im) - 12) < 1.5, "Abstand zum Regen ~12 km: %s" % m.wx_rain_dist(win, im))
        th = d.cv2.imread(os.path.join(root, "mini-radar", "%d.jpg" % d.frames[-1][0]))
        ok(th is not None and th.shape[:2] == (128, 128), "Vorschaubild 128 px")
        w = json.load(open(os.path.join(root, "wind", os.listdir(os.path.join(root, "wind"))[0])))
        ok(w["n"] == 8 and len(w["s"]) == 64 and w["d"][0] == 270, "Wind 8 × 8")
        ok(os.path.isfile(os.path.join(m.DATA_DIR, "wetterkarten", "vorhersage.json")), "Vorhersage gespeichert")
        ok(dt_ < 30, "schnell genug (%.1f s)" % dt_)

        print("2. Warnungen")
        kinds = [x["kind"] for x in m.WX["warns"]]
        ok("rain" in kinds and "thunder" in kinds, "Regen kommt näher + Gewitter: %s" % kinds)
        ok(len(nt.sent) == 2 and all("WETTERWARNUNG" in t_ for t_, _x in nt.sent), "zwei Push mit «WETTERWARNUNG»: %s" % nt.sent)
        ok(any(re.search(r"Regen kommt näher: 1[0-3] km", x) for _t, x in nt.sent) and any("Gewitter" in x for _t, x in nt.sent), "Texte auf Deutsch mit km")
        n = len(d.hits)
        m.wx_cycle()
        ok(len(nt.sent) == 2, "Sperrzeit: nicht nochmals")
        ok(len(d.hits) == n, "zweite Runde: nichts geholt (Intervalle)")
        code, ans = m.wx_do({"action": "test"})
        ok(code == 200 and ans["sent"] and "[Test]" in nt.sent[-1][0], "Test-Warnung")

        print("2b. Satellit (Besitzer 15.12.2026: «immer das gleiche Satellitenbild»)")
        sat0 = m.wx_frames(win["key"], "sat")
        m.WX["due"] = {}; m.WX["sat_md5"] = ""                  # like after a restart of MoveEye
        m.wx_sat(win, m.wx_cfg())
        ok(m.wx_frames(win["key"], "sat") == sat0, "alter Dienst ohne Zeiten: dasselbe Bild auch nach Neustart nicht nochmals gespeichert")
        iso = lambda e: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(e))
        t1 = int(time.time()) // 600 * 600 - 1200
        # the picture of the old service above lies under the quarter hour of now (now // 900 * 900): between :10-:14 and :40-:44
        # that is exactly t1 + 600, which then counts as «already stored» - the test was red then (CI 16.12.2026 02:10 UTC).
        # Bildzeiten so wählen, dass sie keine schon gespeicherte treffen (unabhängig von der Uhrzeit des Laufs).
        while {t1, t1 + 600, t1 + 1200} & set(sat0):
            t1 -= 600
        d.sat_times = [iso(t1 - 1200), iso(t1 - 600), iso(t1)]
        d.sat_asked.clear()
        ok(m.wx_sat(win, m.wx_cfg()) == 1 and d.sat_asked == [iso(t1)], "neuestes Bild mit TIME geholt: %s" % d.sat_asked)
        ok(t1 in m.wx_frames(win["key"], "sat") and os.path.isfile(os.path.join(root, "mini-sat", "%d.jpg" % t1)), "unter seiner Bildzeit gespeichert (+ Vorschau)")
        ok(m.wx_sat(win, m.wx_cfg()) == 0 and d.sat_asked == [iso(t1)], "gleiche Bildzeit: nichts nochmals geholt")
        d.sat_times.append(iso(t1 + 600))
        ok(m.wx_sat(win, m.wx_cfg()) == 1 and d.sat_asked[-1] == iso(t1 + 600), "neue Bildzeit: neues Bild")
        F = m.wx_frames(win["key"], "sat")
        a_ = open(os.path.join(root, "sat", "%d.jpg" % t1), "rb").read(); b_ = open(os.path.join(root, "sat", "%d.jpg" % (t1 + 600)), "rb").read()
        ok(len(F) == len(sat0) + 2 and a_ != b_, "verschiedene Zeiten = verschiedene Bilder")
        d.sat_times = ["%s/%s/PT10M" % (iso(t1 - 86400), iso(t1 + 1200))]
        ok(m.wx_sat_newest(m.wx_cfg()) == (t1 + 1200, iso(t1 + 1200)), "Zeitraum «Start/Ende/PT10M»: Ende = neuestes")
        d.sat_times = [iso(t1 + 1200), iso(int(time.time()) + 86400)]
        ok(m.wx_sat_newest(m.wx_cfg()) is None, "Zeit in der Zukunft wird nicht genommen (dann wie ein alter Dienst)")
        st = m.wx_state("view")
        ok(st["frames"]["sat"] == F and t1 in F and t1 + 600 in F and F == sorted(F), "Liste der Seite aktualisiert (sortiert, mit den neuen Zeiten)")
        d.sat_times = None

        print("3. offline")
        m.WX_URL.update(rv="http://127.0.0.1:9/x", sat="http://127.0.0.1:9/x", om="http://127.0.0.1:9/x")
        m.WX["due"] = {}
        m.wx_cycle()
        ok({"radar", "sat", "hourly"} <= set(m.WX["err"]), "Fehler gemerkt: %s" % sorted(m.WX["err"]))
        st = m.wx_state("view")
        ok(len(st["frames"]["radar"]) == 3 and st["fc"] and st["err"] and "cfg" not in st, "Zuschauer: Bilder und Vorhersage bleiben, keine Einstellungen")
        ok(m.WX["due"]["radar"] - time.time() > 200, "nächster Versuch erst in 5 Min.")

        print("4. Aufräumen")
        old = int(time.time()) - 9 * 86400
        open(os.path.join(root, "radar", "%d.png" % old), "wb").write(b"x")
        other = os.path.join(m.DATA_DIR, "wetterkarten", "7_100_100"); os.makedirs(os.path.join(other, "radar"))
        open(os.path.join(other, "basis.jpg"), "wb").write(b"x")
        m.wx_tidy(m.wx_cfg())
        ok(not os.path.exists(os.path.join(root, "radar", "%d.png" % old)) and len(m.wx_frames(win["key"], "radar")) == 3, "älter als 7 Tage weg, Rest bleibt")
        ok(not os.path.exists(other), "leeres fremdes Fenster weg")

        print("5. Web")
        from flask import Flask, g, request, jsonify
        app = Flask("t")

        @app.before_request
        def _r():
            g.role = request.headers.get("X-Rolle", "admin")

        m._639zzzzzzzzzzw_routes(app, lambda o, c_=200: (jsonify(o), c_), lambda: request.get_json(silent=True) or {})
        cl = app.test_client()
        j = cl.get("/api/wetter", headers={"X-Rolle": "view"}).get_json()
        ok(j["ok"] and not j["admin"] and "cfg" not in j, "GET als Zuschauer")
        ok(cl.post("/api/wetter", json={"action": "set", "key": "rain", "value": False}, headers={"X-Rolle": "view"}).status_code == 403, "Zuschauer darf nicht umstellen")
        ok("Standort (ca. 1 km)" in cl.get("/wetter").get_data(as_text=True), "Hinweistext auf der Seite (deutsch)")
        r = cl.post("/api/wetter", json={"action": "set", "key": "rain_km", "value": 500})
        ok(r.status_code == 200 and m.wx_cfg()["rain_km"] == 60, "Administrator stellt um (mit Grenze)")
        ok(cl.post("/api/wetter", json={"action": "set", "key": "sat_layer", "value": "x; rm"}).status_code == 400, "Satelliten-Ebene geprüft")
        ok(cl.post("/api/wetter", json={"action": "set", "key": "storm_wind", "value": 70}).status_code == 200 and m.CFG["storm_wind"] == 70, "Sturmwarnung (280) über die Seite")
        f = m.wx_frames(win["key"], "sat")[0]
        ok(cl.get("/wetter/bild/%s/sat/%d.jpg" % (win["key"], f)).status_code == 200, "Bild ausliefern")
        ok(cl.get("/wetter/bild/%s/basis/basis.jpg" % win["key"]).status_code == 200, "Grundkarte ausliefern")
        ok(all(cl.get(u).status_code == 404 for u in ("/wetter/bild/../x/sat/1.jpg", "/wetter/bild/%s/sat/..%%2Fvorhersage.json" % win["key"],
                                                        "/wetter/bild/%s/wind/%d.json" % (win["key"], f), "/wetter/bild/7_1_1/sat/1765650000.jpg")), "falsche Namen: 404")
        tf = m.wx_frames(win["key"], "temp")[0]
        j = cl.get("/api/wetter?temp=%d" % tf, headers={"X-Rolle": "view"}).get_json()
        ok(j.get("temp") and len(j["temp"]["c"]) == 64 and "temp" in j["frames"], "/api/wetter?temp= liefert die Temperatur-Karte")
        html = cl.get("/wetter").get_data(as_text=True)
        tabs = re.findall(r'data-k="(\w+)" role="tab"', html)
        ok(tabs == ["radar", "temp", "sat", "wind", "fc"], "Reiter: Regenradar · Temperatur · Satellit · Wind · Vorhersage: %s" % tabs)
        ok('id="wx-fc7"' in html and 'id="wx-hours"' in html and "Temperatur am Standort" in html, "Tagesansicht + Temperatur-Texte auf der Seite")
        ok("Regenradar" in html and "/*WXDE*/" not in html and "/*COMMON*/" not in html, "Seite mit deutschen Texten")
        ok("rainviewer.com" in html and "EUMETSAT" in html and "open-meteo.com" in html and "NASA GIBS" in html, "Quellen sichtbar")
        if shutil.which("node"):
            js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
            p = os.path.join(tmp, "s.js"); open(p, "w").write(js)
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            ok(r.returncode == 0, "JavaScript gültig " + r.stderr[:300])
        mg = m.more_grouped(m.MORE_PAGE)
        ok(mg.find('href="/karte"') < mg.find('href="/wetter"') < mg.find('href="/claude"') < mg.find('class="mg mg-play"'), "Mehr › Unterwegs: Wetter zwischen Karte und Claude (Besitzer 20.12.2026)")
        ok(("⛅", "Weather", m.wx_tk_open) in m.TK_MORE_PAGES, "Fenster: Knopf unter Mehr")
        for L in ("fr", "it", "rm"):
            ok(m.TRX[L].get("Rain radar") and m.TRX[L].get("Temperature at the place") and 'id="wetter"' in m.HELP_X.get(L, "")
               and "🌡" in m.HELP_X[L], "Texte + Anleitung " + L)
        c = dict(m.wx_cfg(), mb=0)
        m.wx_tidy(c)
        ok(not m.wx_frames(win["key"], "radar") and os.path.isfile(os.path.join(root, "basis.jpg")), "über der MB-Grenze: Bilder weg, Grundkarte bleibt")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("FEHLER: %d" % len(FAIL) if FAIL else "Alles gut.")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
