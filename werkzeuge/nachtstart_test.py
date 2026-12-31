#!/usr/bin/env python3
"""Test «Heute Nacht bewachen» mit Feuer und Nachtwetter (MoveEye Teil 639zzzzzzzzzzzzzzx, Besitzer 25.12.2026, 11:13 / 11:50, Codewort).

  A) im eigenen Prozess (gebaute Datei geladen, erfundene Wärmebilder und Vorhersagen, ohne Hardware, ohne Netz):
     - Der Schutz startet immer und sofort: normal, ohne Wärmebild, mit Fehler in Feuer oder Wetter, ohne Internet.
     - Feuer: «aus» nur nach einer Messung in diesem Lauf, «Glut noch …», Person im Bild (neuer Versuch, letzte gute Messung mit
       Uhrzeit), Kopf bleibt stehen unter 45 s Countdown / bei Schutz aktiv / Referenz-Scan / Transport, ist rechtzeitig zurück.
     - Wetter: trocken, Regen, Frost, Böen ab 50 km/h, ohne Internet, nichts gespeichert, Lücken in den Daten, aus (nie eingeschaltet).
     - Texte in fünf Sprachen, Hinweis zur Glut unter der Asche immer dabei, Pi-Fenster (Ersatz-tkinter).
  C) (mit A) Schutz aktiv, echte Kamera-Schleife und Servo-Planer, Kamera- und Wärmebild drehen mit dem Kopf: «Nochmals prüfen» fährt
     hin und zurück, kein Fehlalarm (Gegenprobe ohne glut_own_warm löst aus), Alarm hält den Kopf an, danach geht er nach Hause.
     Die eigene Fahrt gibt auch keinen Voralarm (glut_turning), wer in dieser Zeit durchs Bild läuft aber schon.
  B) --browser: MoveEye (Demo) mit erfundenem Thermal-90, Handy 390 px und iPad: der Knopf wird WIRKLICH angetippt und das Ergebnis muss
     sichtbar sein (mit 5.37.0 und älter rot: die Liste lag in der versteckten Karte #pr-card), Sonderfälle, «×» und «Fertig».

  python3 werkzeuge/nachtstart_test.py [--datei X.py] [--browser] [--nur-browser] [--nur-scharf] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(bed, text):
    print(("  ok     " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


# ---- B) the browser ------------------------------------------------------------------------------------------------------------
WRAP = r'''
import json, os, sys, time
D = sys.argv[1]
src = open(D, encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
patch = """
import numpy as _np
class _NsFake:                                        # the test: a Thermal-90 with made-up pictures (°C) from a file
    size = (80, 62)
    def read(self):
        time.sleep(0.07)
        try:
            sc = json.load(open(os.environ["MW_NS_SCENE"]))
        except Exception:
            sc = {}
        f = _np.full((62, 80), 13.0, _np.float32) + _np.random.normal(0, 0.15, (62, 80)).astype(_np.float32)
        f[30:35, 38:45] = sc.get("fire", 15)
        return True, f
    def release(self):
        pass
_ns_os = open_source
def open_source(spec, thermal=False):
    if thermal and spec == "senxor":
        return _NsFake(), spec, "Thermal-90 (Test)", ""
    return _ns_os(spec, thermal)
def _ns_sc():
    try:
        return json.load(open(os.environ["MW_NS_SCENE"]))
    except Exception:
        return {}
_NS_P = [0]
class _NsState(dict):                                 # the demo picture reports short false persons: here only the test decides
    def __getitem__(self, k):
        return _NS_P[0] if k == "persons" else dict.__getitem__(self, k)
    def get(self, k, d=None):
        return _NS_P[0] if k == "persons" else dict.get(self, k, d)
STATE = _NsState(STATE)
def _ns_halten():                                     # people in the picture and the internet as the test wants them
    while True:
        sc = _ns_sc(); _NS_P[0] = int(sc.get("persons", 0))
        STATE["net"] = dict(STATE.get("net") or {}, online=bool(sc.get("online", True)))
        time.sleep(0.02)
threading.Thread(target=_ns_halten, daemon=True).start()
if "ns_reply" in globals():
    health_check = lambda *a, **k: {"ok": 1, "warn": 0, "bad": 0, "items": _ns_sc().get("miss", [])}
"""
src = src[:i] + patch + src[i:]
sys.argv = [D] + sys.argv[2:]
exec(compile(src, D, "exec"), {"__name__": "__main__", "__file__": D})
'''
PW = "nachtstart-test-pw-1"
SPOT = {"pan": 60.0, "tilt": 50.0, "box": [0.45, 0.45, 0.15, 0.15], "max": 300.0, "t": 1.0, "by": "Test"}


class MoveEye:
    """one MoveEye (demo) with its own data folder; cfg: the settings, scene: the thermal picture"""
    def __init__(self, datei, tmp, name, cfg, scene=None, vorhersage=None):
        self.home = os.path.join(tmp, name); os.makedirs(self.home)
        self.scene = os.path.join(tmp, name + "_scene.json"); self.bild(scene or {})
        st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
              "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "news_popup": False,
              "detection_on": False, "track_person": False, "track_motion": False, "patrol": False}
        if vorhersage:
            os.makedirs(os.path.join(self.home, "wetterkarten")); json.dump(vorhersage, open(os.path.join(self.home, "wetterkarten", "vorhersage.json"), "w"))
        json.dump({"cfg": dict(st, **cfg)}, open(os.path.join(self.home, "motionwatch_settings.json"), "w"))
        wrap = os.path.join(tmp, name + "_wrap.py"); open(wrap, "w").write(WRAP)
        with socket.socket() as sk:
            sk.bind(("127.0.0.1", 0)); self.port = sk.getsockname()[1]
        self.base = "http://127.0.0.1:%d" % self.port
        self.logf = os.path.join(tmp, name + "_log.txt")
        self.p = subprocess.Popen([sys.executable, wrap, datei, "--headless", "--demo", "--port", str(self.port), "--bind", "127.0.0.1", "--config", self.home,
                                   "--web-password", PW], stdout=open(self.logf, "w"), stderr=subprocess.STDOUT, cwd=tmp, env=dict(os.environ, MW_NS_SCENE=self.scene))
        self.op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _i in range(240):
            if self.p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(self.logf, errors="replace").read()[-3000:])
            try:
                self.op.open(self.base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        time.sleep(3)

    def bild(self, sc):
        with open(self.scene + ".neu", "w") as f:
            json.dump(sc, f)
        os.replace(self.scene + ".neu", self.scene)

    def api(self, path, data=None):
        r = urllib.request.Request(self.base + path, data=json.dumps(data).encode() if data is not None else None,
                                   headers={"Content-Type": "application/json", "Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()})
        try:
            with self.op.open(r, timeout=90) as x:
                return json.loads(x.read())
        except urllib.error.HTTPError as e:
            return json.loads(e.read())

    def stop(self):
        self.p.terminate()
        try:
            self.p.wait(20)
        except subprocess.TimeoutExpired:
            self.p.kill()


GERAETE = {"handy": ({"width": 390, "height": 844}, 2), "ipad": ({"width": 820, "height": 1180}, 1)}


def seite(br, mw, geraet="handy", hell=True, stil="kacheln", lang="de"):
    vp, dpr = GERAETE[geraet]
    mw.api("/api/ui", {"set": {"mw-lang": lang, "mw-stil": stil, "mw-theme": "light" if hell else "dark"}})   # shared by all devices: it wins over the page's own
    ctx = br.new_context(viewport=vp, device_scale_factor=dpr, is_mobile=True, has_touch=True, locale="de-CH", color_scheme="light" if hell else "dark",
                         http_credentials={"username": "admin", "password": PW})
    ctx.add_init_script("try { localStorage.setItem('mw-stil', '%s'); localStorage.setItem('mw-theme', '%s'); localStorage.setItem('mw-lang', '%s'); } catch (e) {}"
                        % (stil, "light" if hell else "dark", lang))
    pg = ctx.new_page(); pg.fehler = []
    pg.on("pageerror", lambda e: pg.fehler.append(str(e)))
    pg.goto(mw.base + "/protect", wait_until="domcontentloaded")
    pg.wait_for_selector("#sk-top #pr-night", timeout=60000)
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }")
    return pg


TITEL = {"de": "Feuer ist aus", "fr": "Le feu est éteint", "it": "Il fuoco è spento", "rm": "Il fieu è stizzà", "en": "The fire is out"}


def antippen(pg):
    """the real way: a finger on the button «Heute Nacht bewachen»"""
    b = pg.locator("#pr-night"); b.scroll_into_view_if_needed(); b.tap()


SICHTBAR = """() => { const s = (x) => { if (!x || !x.getClientRects().length) return false; const c = getComputedStyle(x), r = x.getBoundingClientRect();
  return !(c.visibility === 'hidden' || +c.opacity === 0 || r.right <= 0 || r.bottom <= 0 || r.width < 20); };
  return [...document.querySelectorAll('#night-res, #ns-body')].filter(s).map(x => x.innerText).join('\\n'); }"""


def warte_k(pg, wo, k, was, s=40):
    try:
        pg.wait_for_function("([q, k]) => { const x = document.querySelector(q); return x && x.dataset.k === k; }", arg=[wo, k], timeout=s * 1000)
    except Exception:
        pass
    x = pg.evaluate("q => { const x = document.querySelector(q); return x ? [x.dataset.k, x.innerText.replace(/\\n+/g, ' / ')] : ['?', '']; }", wo)
    ok(x[0] == k, "%s: %s" % (was, x[1]))
    return x[1]


def vorhersage(regen_in=None, tmin=8, boen=22, got=None):
    """a stored forecast (Open-Meteo form) for 48 hours; regen_in: rain from that hour on. The coldest / windiest hour is the next one (i = 1):
    from 4 to 7 o'clock the night has only 1-3 hours left, before that the test was red then (26.12.2026)"""
    t0 = int(time.time() // 3600) * 3600
    T = [t0 + 3600 * i for i in range(48)]
    return {"got": int(got or time.time() - 600), "utc_offset_seconds": 0, "hourly": {
        "time": [time.strftime("%Y-%m-%dT%H:%M", time.gmtime(t)) for t in T], "temperature_2m": [tmin + (i + 2) % 3 for i in range(48)],
        "precipitation": [1.2 if regen_in is not None and i > regen_in else 0.0 for i in range(48)], "wind_gusts_10m": [boen - (i + 3) % 4 for i in range(48)],
        "weather_code": [61 if regen_in is not None and i > regen_in else 2 for i in range(48)]}}


def teil_b(datei, tmp, bilder):
    print("B) Seite Schutz: der Knopf wird wirklich angetippt", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cfg = {"theme": "light", "arm_delay": 60, "report_hour": 7, "thermal_source": "senxor", "glut_spot": dict(SPOT), "wx_cfg": {"on": True}}
    mw = MoveEye(datei, tmp, "b1", cfg, {"fire": 31}, vorhersage())
    bild = lambda pg, n: pg.screenshot(path=os.path.join(bilder, n))
    zu = lambda pg: pg.evaluate("() => !document.querySelector('#ns-body')")
    aus = lambda: mw.api("/api/arm", {"action": "disarm"})
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            pg = seite(br, mw)
            antippen(pg)
            pg.wait_for_function("() => { const b = document.querySelector('#pr-night'); return b && !b.disabled; }", timeout=60000)
            pg.wait_for_timeout(700)
            tx = pg.evaluate(SICHTBAR)
            ok("Erkennung" in tx and "Schutz startet in" in tx, "nach dem Antippen ist das Ergebnis sichtbar (%s)" % tx.replace("\n", " / ")[:120])
            ok(mw.api("/api/state")["state"].get("arm_state") in ("arming", "armed"), "der Schutz ist eingeschaltet")
            if not pg.evaluate("() => !!window.mwNachtstart"):
                print("   (alte Fassung: %s)" % pg.evaluate("() => { const x = document.querySelector('#night-res'), c = document.querySelector('#pr-card'); return 'Text da: ' + x.textContent.length + ' Zeichen, #pr-card display ' + getComputedStyle(c).display; }"))
                return
            warte_k(pg, "#ns-fire", "out", "Feuer gemessen")
            t = warte_k(pg, "#ns-wx", "dry", "Wetter trocken")
            ok("8 °C" in t and "22 km/h" in t, "Wetter mit Tiefstwert und Böen")
            ok(pg.locator(".ns-hin").inner_text() == "Gemessen wird nur die Oberfläche. Glut unter der Asche kann fehlen.", "Hinweis zur Glut unter der Asche")
            ok(pg.evaluate("() => document.documentElement.scrollWidth") <= 390, "keine waagrechte Bildlaufleiste")
            bild(pg, "handy_hell.png")
            pg.locator("#ns-all > summary").tap()
            ok(pg.locator("#ns-all li").first.is_visible() and pg.locator("#ns-all li").count() >= 6, "«Alles eingeschaltet» klappt auf")
            pg.locator("#ns-done").tap(); pg.wait_for_timeout(600)
            ok(zu(pg), "«Fertig» schliesst")
            aus()
            mw.bild({"fire": 180}); antippen(pg)
            warte_k(pg, "#ns-fire", "glow", "Feuer noch heiss"); bild(pg, "feuer_heiss.png")
            ok(pg.locator("#ns-again").is_visible(), "Knopf «Nochmals prüfen» da")
            pg.locator(".fx-win .fx-x").tap(); pg.wait_for_timeout(600)
            ok(zu(pg), "«×» schliesst")
            aus()
            mw.bild({"fire": 31, "persons": 1, "online": False, "miss": [{"id": "batt", "icon": "🔋", "title": "Akku", "text": "28 %", "tip": "Netzteil anschliessen", "level": "warn"}]})
            antippen(pg)
            t = warte_k(pg, "#ns-fire", "person", "Person im Bild")
            ok("Zuletzt" in t and "180 °C" in t and pg.locator("#ns-again").is_visible(), "letzte Messung mit Uhrzeit und «Nochmals prüfen»")
            t = warte_k(pg, "#ns-wx", "old", "ohne Internet"); ok("kein Internet" in t, "sagt «kein Internet»")
            ok("Akku 28 %" in pg.locator("#ns-miss").inner_text(), "«Fehlt noch» ist sichtbar"); bild(pg, "sonderfaelle.png")
            mw.bild({"fire": 31}); warte_k(pg, "#ns-fire", "out", "geht aus dem Bild: es wird von selbst neu geprüft")
            ok(not pg.fehler, "keine Fehler auf der Seite %s" % pg.fehler[:2]); pg.context.close(); aus()
            for g, hell, stil, lang in (("handy", False, "kacheln", "de"), ("ipad", True, "kacheln", "de"), ("handy", True, "classic", "fr"), ("handy", False, "classic", "it"), ("handy", True, "apple", "rm"),
                                        ("ipad", False, "apple", "en")):
                pg = seite(br, mw, g, hell, stil, lang); antippen(pg)
                n = "%s_%s_%s_%s" % (g, "hell" if hell else "dunkel", stil, lang)
                t = warte_k(pg, "#ns-fire", "out", n)
                ok(t.startswith(TITEL[lang]), n + ": in der gewählten Sprache")
                ok(not pg.fehler and pg.evaluate("() => { const b = document.querySelector('#ns-body'); return b.scrollWidth <= b.clientWidth + 1 && [...b.querySelectorAll('button')].every(x => x.getBoundingClientRect().height >= 44); }"),
                   n + ": passt in die Breite, Tippflächen ab 44 px")
                bild(pg, n + ".png"); pg.context.close(); aus()
            # the countdown ends in the open window; the weather is off: the row opens the weather page, nothing is switched on
            mw.api("/api/set", {"key": "arm_delay", "value": 4}); mw.api("/api/wetter", {"action": "set", "key": "on", "value": False}); mw.bild({"fire": 31})
            pg = seite(br, mw); antippen(pg)
            t = warte_k(pg, "#ns-fire", "not", "kurzer Countdown"); ok("Zuletzt" in t, "letzte Messung mit Uhrzeit")
            pg.wait_for_function("() => /Schutz ist aktiv/.test(document.querySelector('.ns-hero').innerText)", timeout=20000); ok(True, "am Ende des Countdowns: «Schutz ist aktiv»")
            pg.wait_for_timeout(1500); ok("Wache bis 07:00" in pg.locator(".ns-hero").inner_text() and mw.api("/api/state")["state"].get("arm_state") == "armed", "und er ist es wirklich")
            warte_k(pg, "#ns-wx", "off", "Wetter aus"); bild(pg, "wetter_aus.png")
            pg.locator("#ns-wx a").tap(); pg.wait_for_timeout(4000)
            ok(zu(pg) and ("/wetter" in pg.url or any("/wetter" in f.url for f in pg.frames)), "Tipp auf «Wetter ist aus» öffnet die Wetter-Seite")
            bild(pg, "wetter_seite.png"); ok(not pg.fehler, "keine Fehler auf der Seite %s" % pg.fehler[:2])
            ok(not (mw.api("/api/wetter").get("cfg") or {}).get("on"), "das Wetter bleibt aus")
            br.close()
    finally:
        mw.stop()


# ---- C) armed: the real chain (camera loop, servo planner, thermal alarm) with a picture that turns with the head ----------------------
SCHARF = r"""
_rng = _np.random.default_rng(5)
_PANO = cv2.resize(_rng.integers(40, 215, (45, 240, 3)).astype(_np.uint8), (3840, 540), interpolation=cv2.INTER_CUBIC)
_NS_L = [0]
class _NsCam:
    def __init__(self): self.fps = 15.0
    def set_fps(self, f): self.fps = float(f or 15.0)
    def read(self):
        time.sleep(1.0 / max(1.0, self.fps)); x = int(float(servo_pos()[0]) / 100.0 * (3840 - 960))
        im = _PANO[:, x:x + 960].copy()
        w = _ns_sc().get("laeufer") or 0; q = servo_pos()[0]          # somebody walks through the picture: 1 = from the turn on, 2 = once the head is back at the place it left (ort)
        _NS_L[0] = 0 if not w else max(_NS_L[0], 1 if q > 25 else 0, 2 if _NS_L[0] and abs(q - float(_ns_sc().get("ort", 20.0))) < 0.05 else 0)
        if w and _NS_L[0] >= w: u = int(time.time() * 160) % 800; im[250:450, u:u + 90] = (235, 235, 235) if (u // 40) % 2 else (20, 20, 20)
        return True, _np.clip(im + _np.random.normal(0, 2, im.shape), 0, 255).astype(_np.uint8)
    def release(self): pass
class _NsTh(_NsFake):                                  # a thermal picture that turns too: the embers sit at pan 60 %
    def read(self):
        time.sleep(0.07); f = _np.full((62, 80), 13.0, _np.float32) + _np.random.normal(0, 0.15, (62, 80)).astype(_np.float32)
        x = 41 + int((60.0 - float(servo_pos()[0])) * 2.0)
        if -4 < x < 84: f[26:38, max(0, x - 7):max(0, x + 8)] = _ns_sc().get("fire", 15)
        return True, f
def open_source(spec, thermal=False):
    if thermal: return _NsTh(), spec, "Thermal-90 (Test)", ""
    return _NsCam(), "demo", "Demo", ""
_ns_spur = open(os.environ["MW_NS_SCENE"] + ".spur", "a", buffering=1)
def _ns_schreib(k, *a): _ns_spur.write(json.dumps([round(time.time(), 3), k] + list(a), default=str) + chr(10))
_ns_pa, _ns_sa = push_alert, siren_alarm
def push_alert(kind, *a, **k): _ns_schreib("push", kind); return _ns_pa(kind, *a, **k)
def siren_alarm(kind): _ns_schreib("sirene", kind); return _ns_sa(kind)
if _ns_sc().get("ohne"): glut_own_warm = lambda b: b
def _ns_folge():
    while True:
        sc = _ns_sc()
        if sc.get("alarm_bei") and servo_pos()[0] > sc["alarm_bei"]: KOPF["tamper"] = True
        elif sc.get("alarm_bei") is None: KOPF["tamper"] = False
        _ns_schreib("pos", round(float(servo_pos()[0]), 2), is_armed(), int(STATE.get("warm") or 0), [x for x in STATE.get("present") or [] if x in ("person", "prealarm", "warm")])
        time.sleep(0.02)
threading.Thread(target=_ns_folge, daemon=True).start()
"""


def teil_c(datei, tmp):
    print("C) Schutz aktiv: «Nochmals prüfen» mit echter Kamera-Schleife und Servo-Planer", flush=True)
    global WRAP
    alt = WRAP; WRAP = WRAP.replace('threading.Thread(target=_ns_halten, daemon=True).start()', 'threading.Thread(target=_ns_halten, daemon=True).start()' + SCHARF.replace("\\", "\\\\"))
    cfg = {"arm_delay": 0, "thermal_source": "senxor", "thermal_alarm": True, "glut_spot": dict(SPOT), "pan": 20.0, "tilt": 50.0, "detection_on": True, "kopf_home_point": "",
           "track_person": True, "siren_on": "all", "kopf_park": False, "refscan_on_arm": False, "lens_check": False}
    try:
        for name, ohne in (("mit", False), ("ohne", True)):
            mw = MoveEye(datei, tmp, "c_" + name, cfg, {"fire": 180, "ohne": ohne})
            lies = lambda t0: [z for z in (json.loads(x) for x in open(mw.scene + ".spur") if x.endswith("\n")) if z[0] >= t0]

            def pruefen():
                t0 = time.time(); j = mw.api("/api/nachtstart", {"lang": "de"})
                while mw.api("/api/nachtstart?lang=de")["busy"] and time.time() - t0 < 60:
                    time.sleep(0.2)
                time.sleep(7); return j, mw.api("/api/nachtstart?lang=de")["fire"], lies(t0)
            try:
                mw.api("/api/arm", {"action": "arm"}); time.sleep(25)
                j, fire, z = pruefen()
                pos = [x for x in z if x[1] == "pos"]; weg = [x[0] for x in pos if abs(x[2] - 20.0) > 1.0]; warm = max(x[4] for x in pos); alarm = sorted({x[1] + ":" + x[2] for x in z if x[1] in ("push", "sirene")})
                dauer = weg[-1] - weg[0] if weg else 0.0
                if ohne:
                    ok(any("warm" in a for a in alarm), "Gegenprobe ohne den Schutz vor der eigenen Fahrt: die Glut löst Wärme-Alarm aus (%s, warme Flecken %d)" % (alarm, warm)); continue
                ok(all(x[3] for x in pos) and j["done"] and "kurz zum Feuer" in j["msg"], "der Schutz ist und bleibt an, Hinweis: %s" % j["msg"])
                ok(fire["title"] == "Glut noch 180 °C" and max(x[2] for x in pos) >= 59, "Kopf fährt hin und misst (%s)" % fire["title"])
                ok(abs(pos[-1][2] - 20.0) < 0.5, "Kopf steht wieder am alten Platz (%.1f %%)" % pos[-1][2])
                ok(not alarm and not any(x[4] or "person" in x[5] for x in pos), "kein Fehlalarm durch die eigene Fahrt und die Glut %s" % alarm)
                # 30.12.2026: once the siren went off (pre-alarm) - it needs 0.5 s of «movement», short ones came in nearly every run. So: none at all, three times.
                vor = lambda P: sum("prealarm" in x[5] for x in P)
                n = [vor(pos)] + [vor([x for x in pruefen()[2] if x[1] == "pos"]) for _ in range(2)]
                ok(not any(n), "die eigene Fahrt ist im Kamerabild keine Bewegung, auch nicht kurz (3 Fahrten, Bilder mit «Bewegung»: %s)" % n)
                print("   gemessen: Kamera %.1f s weg (Fahrt 20 → 60 %% und zurück)" % dauer); ok(0.5 < dauer < 36, "kürzer als 36 s")
                mw.bild({"fire": 180, "alarm_bei": 35}); t0 = time.time(); j = mw.api("/api/nachtstart", {"lang": "de"}); time.sleep(3)
                m = max(x[2] for x in lies(t0) if x[1] == "pos")
                ok(35 <= m < 55, "Alarm während der Fahrt: der Kopf hält an (%.1f %%)" % m)
                j = mw.api("/api/nachtstart", {"lang": "de"}); ok(not j["done"] and "Alarm geht vor" in j["msg"], "Alarm: der Knopf startet nicht (%s)" % j["msg"])
                mw.bild({"fire": 180, "alarm_bei": None}); time.sleep(45)
                ok(abs(lies(time.time() - 1)[-1][2] - 20.0) < 1.0, "nach dem Alarm geht der Kopf nach Hause (%.1f %%)" % lies(time.time() - 1)[-1][2])
                mw.bild({"fire": 14}); j, fire, z = pruefen(); ok(fire["title"] == "Feuer ist aus", "danach geht es wieder (%s)" % fire["title"])
                mw.bild({"fire": 14, "persons": 1}); time.sleep(0.5); t0 = time.time(); j = mw.api("/api/nachtstart", {"lang": "de"}); time.sleep(3)
                ok(not j["done"] and max(x[2] for x in lies(t0) if x[1] == "pos") < 21, "jemand im Bild: der Kopf bleibt (%s)" % j["msg"])
                # the counter-check: a real movement during the check still alarms - somebody walks from the turn on (1) / only once the head is home (2)
                for wo, ort, was, ruhe in ((1, 60.0, "am Feuer", 6), (2, 20.0, "zurück am alten Platz", 36)):
                    mw.bild({"fire": 14}); t0 = time.time()
                    while time.time() - t0 < 80 and (time.time() - t0 < ruhe or abs(lies(time.time() - 1)[-1][2] - 20.0) > 0.1):   # (the head turned to the walker; after a person the button waits 30 s)
                        time.sleep(0.5)
                    stand = lies(time.time() - 1)[-1][2]; ok(abs(stand - 20.0) <= 0.1, "vor der Gegenprobe steht der Kopf zu Hause (%.2f %%, nach %.0f s)" % (stand, time.time() - t0))
                    ort = stand if wo == 2 else ort                # the place it really left (31.12.2026: not a fixed 20 %)
                    mw.bild({"fire": 14, "laeufer": wo, "ort": stand}); j, fire, z = pruefen(); P = [x for x in z if x[1] == "pos"]
                    weg = [x[0] for x in P if x[2] > 25]; da = [x[0] for x in P if abs(x[2] - ort) < 0.05 and weg and x[0] > weg[0]]; al = [x[0] for x in z if x[1] == "sirene" and x[2] == "prealarm"]
                    ok(j["done"] and da and al and 0 < al[0] - da[0] < 4.0, "Gegenprobe: jemand läuft durchs Bild, der Kopf steht %s -> Voralarm mit Sirene nach %s s%s" % (was, round(al[0] - da[0], 1) if al and da else "?", "" if j["done"] and da and al else
                       " · es fehlt: " + ", ".join(t for b, t in ((j["done"], "Start (%s)" % j["msg"]), (weg, "Fahrt zum Feuer"), (da, "Kopf auf %.2f, zuletzt %.2f" % (ort, P[-1][2])), (al, "Sirene")) if not b)))
            finally:
                mw.stop()
    finally:
        WRAP = alt


# ---- A) the logic in its own process ----------------------------------------------------------------------------------------------
TEIL_A = r"""
import json, os, sys, threading, time, types
import numpy as np
from datetime import datetime
D = sys.argv[1]
g = {"__name__": "mw_ns_test", "__file__": D}
exec(compile(open(D, encoding="utf-8").read(), D, "exec"), g)
C, S, G, NS, ARM, K = g["CFG"], g["STATE"], g["GLUT"], g["NS"], g["ARM"], g["KOPF"]
out = {}
SC = {"fire": 31.0, "none": False}
class TH: frame = None; t = 0.0
th = TH()
def feed():
    while True:
        if not SC["none"]:
            f = np.full((62, 80), 13.0, np.float32)
            if abs(float(g["servo_pos"]()[0]) - 60.0) <= 2: f[30:35, 38:45] = SC["fire"]
            th.frame = f; th.t = time.time()
        time.sleep(0.05)
threading.Thread(target=feed, daemon=True).start()
g["THERMAL"] = th
g["save_settings"] = g["save_settings_flush"] = lambda *a, **k: None
g["SRV"]["pos"] = None; g["SRV"]["started"] = False
netz = []
g["wx_get"] = lambda *a, **k: netz.append(a) or (_ for _ in ()).throw(OSError("no net"))
SPOT = {"pan": 60.0, "tilt": 50.0, "box": [0.45, 0.45, 0.15, 0.15], "max": 300.0, "t": 1.0}
def frisch(**k):
    NS["run"] += 1; time.sleep(0.05)
    NS.update(phase="", why="", t0=0.0)
    C.update(armed=False, thermal_source="senxor", glut_spot=dict(SPOT), pan=20.0, tilt=50.0, arm_delay=60, lang="de", report_hour=7, mode="", kopf_transport=False,
             servo_estop=False, wx_cfg={}, weather_on=False, storm_on=False, glut_watch=False)
    S.update(persons=0, tracking=False, net={"online": True}); g["REFSCAN"]["busy"] = ""; K["glance"] = ""; SC.update(fire=31.0, none=False)
    G.update(good=None, last=None); C.update(k); moves.clear()
moves = []; _goto = g["servo_goto"]
def goto(p, t, who="", **k):
    moves.append((round(p, 1), round(time.time() - ARM["at"], 1))); return _goto(p, t, who, **k)
g["servo_goto"] = goto
def nacht(warte=20):
    t0 = time.time(); r = g["ns_reply"](g["night_guard"]("de"), "de"); dt = time.time() - t0
    armed = bool(C["armed"]) and ARM["at"] - time.time() > float(C["arm_delay"]) - 8
    while NS["phase"] and time.time() - t0 < warte: time.sleep(0.05)
    s = g["ns_state"]("de")
    return dict(armed=armed, dt=round(dt, 2), ok=r.get("ok"), done=len(r.get("done") or []), fire=s["fire"], wx=s["wx"], hero=s["hero"], hint=s["tx"]["hint"], moves=list(moves), pan=C["pan"])
frisch(); out["normal"] = nacht()
frisch(); SC["fire"] = 180.0; out["glut"] = nacht()
frisch(thermal_source=""); out["kein_bild"] = nacht()
frisch(); SC["none"] = True; th.frame = None; out["sensor_tot"] = nacht(30)
frisch(glut_spot={}); out["keine_stelle"] = nacht()
frisch(arm_delay=30); G["good"] = {"kind": "out", "max": 34.0, "over": False, "t": time.time() - 1400}; out["kurz"] = nacht()
frisch(arm_delay=0); out["ohne_countdown"] = nacht()
frisch(); g["REFSCAN"]["busy"] = "scan"; out["scan"] = nacht()
frisch(kopf_transport=True); out["transport"] = nacht()
# someone in the picture: tries again, then the last measurement; leaves the picture: measured
frisch(arm_delay=51); S["persons"] = 1; G["good"] = {"kind": "out", "max": 34.0, "over": False, "t": time.time() - 1400}; out["person"] = nacht()
while ARM["at"] - time.time() >= 45: time.sleep(0.1)
out["person_nochmals"] = [g["ns_again"]("de"), list(moves)]
frisch(); S["persons"] = 1; threading.Timer(3.0, lambda: S.update(persons=0)).start(); out["person_weg"] = nacht()
# the head comes back even when somebody appears while it is away
frisch(); _gf = g["glut_frames"]
g["glut_frames"] = lambda *a, **k: (S.update(persons=1), _gf(*a, **k))[1]
threading.Timer(6.0, lambda: S.update(persons=0)).start()
t0 = time.time(); r = g["ns_reply"](g["night_guard"]("de"), "de")
while not moves or C["pan"] != 20.0:
    time.sleep(0.05)
    if time.time() - t0 > 15: break
out["person_unterwegs"] = [C["pan"], (G["good"] or {}).get("kind"), g["ns_state"]("de")["fire"]["title"]]; g["glut_frames"] = _gf
# somebody for a moment only, the last chance of the countdown: says «Jemand ist im Bild» with the button, not a dead row
frisch(arm_delay=47); _gc = g["glut_check"]; g["glut_check"] = lambda *a, **k: {"kind": "err", "err": "An alarm comes first - try again in a moment."}
out["person_kurz"] = nacht(); g["glut_check"] = _gc
# «Nochmals prüfen» by hand: below 45 s and while the protection is on; every other lock stays
def hand(armed_s=None, **k):
    frisch(**k); SC["fire"] = 30.0; C["armed"] = True; ARM["at"] = time.time() + (armed_s if armed_s is not None else -60)
    return None
def druck():
    t0 = time.time(); a = g["ns_again"]("de")
    while NS["phase"] and time.time() - t0 < 60: time.sleep(0.05)
    return [a, g["ns_state"]("de")["fire"], len(moves), C["pan"], round(time.time() - t0, 1)]
hand(20); out["hand_kurz"] = druck()
hand(); out["hand_aktiv"] = druck()
hand(); S["persons"] = 1; out["hand_person"] = druck()
hand(); g["REFSCAN"]["busy"] = "scan"; out["hand_scan"] = druck()
hand(kopf_transport=True); out["hand_transport"] = druck()
hand(servo_estop=True); out["hand_notaus"] = druck()
hand(); K["alarm"] = {"t": 0, "why": "x"}; out["hand_alarm"] = druck(); K["alarm"] = None
hand(); g["WATCH_REF"]["w"] = types.SimpleNamespace(last_person_time=time.time() - 5); out["hand_alarm_eben"] = druck(); g["WATCH_REF"]["w"] = None
hand(); g["PROTECT"]["esc_t"] = time.time() + 20; out["hand_eskalation"] = druck(); g["PROTECT"]["esc_t"] = 0.0
hand(); _gf = g["glut_frames"]; g["glut_frames"] = lambda *a, **k: 1 / 0; out["hand_fehler"] = druck(); g["glut_frames"] = _gf
hand(); SC["none"] = True; th.frame = None; out["hand_sensor"] = druck()
# an alarm while the pictures are taken: stops at once, remembers the way home
hand(kopf_on=True); K["back"] = None; g["glut_frames"] = lambda *a, **k: (K.update(alarm={"t": 0, "why": "x"}), _gf(*a, **k))[1]; out["hand_alarm_dabei"] = druck() + [K.get("back"), G["own_until"]]; g["glut_frames"] = _gf; K.update(alarm=None, back=None)
# a reference scan takes the head: home when it is over
hand(); g["glut_frames"] = lambda *a, **k: (g["REFSCAN"].update(busy="compare"), _gf(*a, **k))[1]; a = druck(); m1 = C["pan"]; g["glut_frames"] = _gf; g["REFSCAN"]["busy"] = ""; time.sleep(1); out["hand_scan_dabei"] = [m1, C["pan"]]
# the longest case: the head never arrives, the return neither
hand(); g["servo_goto"] = lambda p, t, who="", stop=None, timeout=60.0, wait=True, **k: (moves.append((p, 0)), [time.sleep(0.05) for _ in iter(lambda: time.time() < T1[0] and not (stop and stop()), False)], False)[2]
T1 = [0]; _g2 = g["servo_goto"]; g["servo_goto"] = lambda p, t, who="", **k: (T1.__setitem__(0, time.time() + k.get("timeout", 60)), _g2(p, t, who, **k))[1]
out["hand_laengste"] = druck(); g["servo_goto"] = goto
frisch(); SC["fire"] = 180.0; nacht(); SC["fire"] = 30.0; a = g["ns_again"]("de")
while NS["phase"]: time.sleep(0.05)
out["nochmals"] = [a, g["ns_state"]("de")["fire"]]
# faults in fire and weather
frisch(); alt = {k: g[k] for k in ("ns_block", "ns_weather", "ns_fire", "glut_check", "ns_begin")}
def boom(*a, **k): raise RuntimeError("test")
for k in alt:
    frisch(); g[k] = boom; out["fehler_" + k] = nacht(); g[k] = alt[k]
# weather
import calendar
T0 = int(time.time() // 3600) * 3600
def fc(got=None, regen=None, t=8, b=22, n=48, code=2, luecke=None):
    H = [T0 + 3600 * i for i in range(n)]
    P = [1.0 if regen is not None and i > regen else 0.0 for i in range(n)]
    if luecke is not None: P[luecke] = None
    return {"got": got or time.time() - 300, "utc_offset_seconds": 0, "hourly": {"time": [time.strftime("%Y-%m-%dT%H:%M", time.gmtime(x)) for x in H], "temperature_2m": [t + i % 3 for i in range(n)],
            "precipitation": P, "weather_code": [code if regen is not None and i > regen else 2 for i in range(n)], "wind_gusts_10m": [b - i % 2 for i in range(n)]}}
def wetter(f, online=True, on=True, L="de"):
    g["WX"]["fc"] = f; C["wx_cfg"] = {"on": on}; S["net"] = {"online": online}; return g["ns_weather"](L)
frisch(report_hour=(datetime.now().hour + 9) % 24)
out["wx"] = {"trocken": wetter(fc()), "regen": wetter(fc(regen=3, code=61)), "schnee": wetter(fc(regen=3, t=-4, code=73)), "frost": wetter(fc(t=-3)), "boen49": wetter(fc(b=49)), "boen50": wetter(fc(b=50)),
             "offline": wetter(fc(got=time.time() - 7200), False), "offline_regen": wetter(fc(regen=3, code=61), False), "leer_offline": wetter({}, False), "leer": wetter({}), "alt": wetter(fc(got=time.time() - 5 * 3600)),
             "zu_kurz": wetter(fc(n=5)), "luecke": wetter(fc(luecke=4)), "aus": wetter(fc(), on=False)}
out["regen_um"] = datetime.fromtimestamp(T0 + 3 * 3600).strftime("%H:%M")
frisch(); a = json.dumps([C["wx_cfg"], C["weather_on"], C["storm_on"]]); r = nacht(); out["wx_bleibt_aus"] = [json.dumps([C["wx_cfg"], C["weather_on"], C["storm_on"]]) == a, r["wx"], netz]
# the day overview as the second source
C.update(weather_on=True, report_hour=(datetime.now().hour + 9) % 24); lok = [T0 + 3600 * i for i in range(40)]
g["weather_store"]({"daily": {"time": sorted({time.strftime("%Y-%m-%d", time.localtime(x)) for x in lok})}, "hourly": {"time": [time.strftime("%Y-%m-%dT%H:%M", time.localtime(x)) for x in lok],
    "temperature_2m": [7] * 40, "precipitation": [0] * 40, "relative_humidity_2m": [50] * 40, "weather_code": [1] * 40, "wind_gusts_10m": [15] * 40}})
out["wx_tage"] = g["ns_weather"]("de")
g["simval_live"] = lambda: True; g["sim_forecast"] = lambda: {"weather": "rain", "tmin": 5, "tmax": 9, "gust_kmh": 30}
out["wx_sim"] = g["ns_weather"]("de"); g["simval_live"] = lambda: False
out["sprachen"] = {}; NS.update(phase="", why="servo"); C.update(armed=True, kopf_transport=True); ARM["at"] = time.time() + 20
for L in ("de", "fr", "it", "rm", "en"):
    x = wetter(fc(regen=3, code=61), L=L); s = g["ns_state"](L); out["sprachen"][L] = [x["title"], s["fire"]["title"], s["hero"]["title"], s["tx"]["hint"], g["ns_again"](L)[1]]
# the Pi window with a stand-in tkinter
src = open(sys.argv[2], encoding="utf-8").read(); import re
ns = {"types": types}; exec(re.search(r"def fake_tk\(\):.*?\n    return m\n", src, re.S).group(0), ns)
m = ns["fake_tk"](); B = m.Toplevel.__mro__[1]; w = []
for n in ("geometry", "tag_configure", "delete", "lift", "yview_moveto", "pack_forget"): setattr(B, n, lambda self, *a, **k: None)
B.yview = lambda self, *a: (0.0, 1.0); B.insert = lambda self, p, t, *a: w.append(t); m.Text = type("Text", (B,), {}); sys.modules["tkinter"] = m
frisch(); r = g["night_guard"]("de"); r["missing"] = [{"title": "Akku", "text": "28 %", "tip": "Netzteil anschliessen"}]
out["fenster"] = [g["ns_tk_open"](types.SimpleNamespace(root=None), r), "".join(w), [x.k.get("text") for x in m.made if x.k.get("text")], bool(C["armed"])]
sys.modules["tkinter"] = None; out["fenster_ohne_tk"] = g["ns_tk_open"](types.SimpleNamespace(root=None), r)
print("ERG " + json.dumps(out, ensure_ascii=False, default=str)); sys.stdout.flush(); os._exit(0)
"""


def teil_a(datei, tmp):
    print("A) Feuer, Wetter und Schutz im eigenen Prozess", flush=True)
    home = os.path.join(tmp, "a"); os.makedirs(home)
    r = subprocess.run([sys.executable, "-c", TEIL_A, datei, os.path.join(HIER, "folge_mir_test.py")], capture_output=True, text=True, timeout=600, env=dict(os.environ, MOTIONWATCH_HOME=home), cwd=tmp)
    e = next((json.loads(z[4:]) for z in r.stdout.splitlines() if z.startswith("ERG ")), None)
    if e is None:
        print((r.stdout + r.stderr)[-3000:]); ok(False, "Teil A lief nicht durch"); return
    HINT = "Gemessen wird nur die Oberfläche. Glut unter der Asche kann fehlen."
    for k, x in e.items():
        if isinstance(x, dict) and "armed" in x:
            ok(x["armed"] and x["ok"] and x["done"] >= 6 and x["dt"] < 4, "%s: der Schutz ist sofort eingeschaltet (%.1f s)" % (k, x["dt"]))
            ok(x["hint"] == HINT and x["pan"] == 20.0, "%s: Hinweis zur Glut da, Kopf steht am Ende am alten Platz" % k)
    f = lambda k: (e[k]["fire"]["title"], e[k]["fire"]["sub"], e[k]["fire"]["mark"])
    ok(f("normal")[0] == "Feuer ist aus" and f("normal")[1].startswith("höchstens 31 °C, gemessen ") and f("normal")[2] == "ok", "aus: %s" % (f("normal"),))
    ok(f("glut") == ("Glut noch 180 °C", "Mehr Wasser, umrühren", "warn") and e["glut"]["fire"]["again"], "heiss: %s" % (f("glut"),))
    ok(f("kein_bild") == ("Kein Wärmebild", "Bitte selbst nachsehen", "none") and not e["kein_bild"]["moves"], "ohne Wärmebild: %s" % (f("kein_bild"),))
    ok(f("sensor_tot") == ("Kein Wärmebild", "Bitte selbst nachsehen", "none"), "Sensor liefert nichts: %s" % (f("sensor_tot"),))
    ok(f("keine_stelle") == ("Keine Feuerstelle gemerkt", "Merken, solange das Feuer brennt", "none"), "nicht gemerkt: %s" % (f("keine_stelle"),))
    ok(f("kurz")[0] == "Feuer nicht geprüft" and f("kurz")[1].startswith("Zuletzt ") and f("kurz")[1].endswith("höchstens 34 °C") and f("kurz")[2] == "none", "Countdown 30 s: %s" % (f("kurz"),))
    for k in ("kurz", "ohne_countdown", "scan", "transport", "person"):
        ok(not e[k]["moves"] and e[k]["fire"]["title"] != "Feuer ist aus" and e[k]["fire"]["mark"] != "ok", "%s: der Kopf bleibt stehen, nie «aus» (%s)" % (k, e[k]["fire"]["title"]))
    ok(f("person")[0] == "Jemand ist im Bild" and "höchstens 34 °C" in f("person")[1] and e["person"]["fire"]["again"], "Person: %s" % (f("person"),))
    ok(e["person_nochmals"][0][0] is False and not e["person_nochmals"][1], "Person, nochmals kurz vor dem Ende: Kopf bleibt (%s)" % e["person_nochmals"][0][1])
    ok(f("person_kurz")[0] == "Jemand ist im Bild" and e["person_kurz"]["fire"]["again"], "Person nur kurz im Bild, Zeit um: Grund und Knopf")
    ok(f("person_weg")[0] == "Feuer ist aus", "Person geht weg: von selbst gemessen")
    u = e["person_unterwegs"]; ok(u[0] == 20.0 and u[1] is None and u[2] != "Feuer ist aus", "Person kommt während der Messung: Kopf zurück, Messung zählt nicht (%s)" % u)
    for k in ("hand_kurz", "hand_aktiv"):
        h = e[k]; ok(h[0][0] and h[1]["title"] == "Feuer ist aus" and h[2] == 2 and h[3] == 20.0, "%s: von Hand fährt der Kopf hin und zurück (%s, %.1f s)" % (k, h[1]["title"], h[4]))
    ok(e["hand_aktiv"][0][1] == "Die Kamera schaut kurz zum Feuer, dann zurück.", "Hinweis: die Kamera schaut kurz weg")
    for k, m in (("person", "Jemand ist im Bild"), ("scan", "Referenz-Scan"), ("transport", "fährt jetzt nicht"), ("notaus", "fährt jetzt nicht"), ("alarm", "Alarm geht vor"), ("alarm_eben", "Alarm geht vor"), ("eskalation", "Alarm geht vor")):
        h = e["hand_" + k]; ok(h[0][0] is False and m in h[0][1] and h[2] == 0, "von Hand gesperrt, %s: %s" % (k, h[0][1]))
    for k in ("fehler", "sensor"):
        h = e["hand_" + k]; ok(h[3] == 20.0 and h[1]["title"] != "Feuer ist aus", "von Hand, %s: Kopf zurück, nie «aus» (%s)" % (k, h[1]["title"]))
    h = e["hand_alarm_dabei"]; ok(h[2] == 1 and h[1]["title"] != "Feuer ist aus" and h[4] < 4 and h[5]["pos"][0] == 20.0 and h[6] == 0, "Alarm beim Messen: sofort Schluss, Heimweg gemerkt, Wärme-Alarm zählt wieder (%s)" % h[5])
    ok(e["hand_scan_dabei"] == [60.0, 20.0], "Referenz-Scan übernimmt: danach geht der Kopf nach Hause")
    print("   längster Fall im Code: %.1f s (davon 1 s vor der Fahrt)" % e["hand_laengste"][4]); ok(e["hand_laengste"][4] <= 37.5, "nie länger als rund 36 s weg")
    ok(e["nochmals"][0][0] is True and e["nochmals"][1]["title"] == "Feuer ist aus", "nochmals im Countdown: neu gemessen")
    ok(all(e["fehler_" + k]["fire"]["title"] != "Feuer ist aus" for k in ("ns_block", "ns_fire", "glut_check", "ns_begin")), "bei einem Fehler nie «Feuer ist aus»")
    ok(all(m[1] < -8 for k in ("normal", "glut", "person_weg") for m in e[k]["moves"]) and len(e["normal"]["moves"]) == 2, "Kopf rechtzeitig vor dem Ende zurück")
    w = e["wx"]; z = lambda k: (w[k]["title"], w[k]["sub"], w[k]["mark"])
    ok(z("trocken") == ("Nacht wird trocken", "tiefste 8 °C, Böen bis 22 km/h", "ok"), "trocken: %s" % (z("trocken"),))
    ok(z("regen")[0] == "Regen ab " + e["regen_um"] and z("regen")[2] == "warn", "Regen: %s" % (z("regen"),))
    ok(z("schnee")[0] == "Schnee ab " + e["regen_um"] and "−4 °C" in z("schnee")[1], "Schnee: %s" % (z("schnee"),))
    ok(z("frost")[0] == "Frost in der Nacht" and z("frost")[2] == "warn", "Frost: %s" % (z("frost"),))
    ok(z("boen49")[2] == "ok" and z("boen50")[0] == "Starke Böen" and z("boen50")[2] == "warn", "Böen: 49 keine Warnung, 50 Warnung")
    ok(z("offline")[0].startswith("Wetter von ") and z("offline")[1] == "trocken, tiefste 8 °C · kein Internet" and z("offline")[2] == "none", "ohne Internet: %s" % (z("offline"),))
    ok(z("offline_regen")[2] == "warn" and "Regen ab" in z("offline_regen")[1], "ohne Internet mit Regen: %s" % (z("offline_regen"),))
    ok(z("leer_offline") == ("Kein Wetter gespeichert", "kein Internet", "none") and z("leer")[1] == "noch nicht geladen", "nichts gespeichert")
    ok(z("alt")[0].startswith("Wetter von ") and z("alt")[2] == "none", "alte Vorhersage: kein grünes Zeichen")
    ok(z("zu_kurz")[0] == z("luecke")[0] == "Kein Wetter gespeichert", "fehlende Stunden: nie «trocken»")
    ok(w["aus"]["title"] == "Wetter ist aus" and w["aus"]["go"] == "/wetter", "Wetter aus: %s" % w["aus"]["sub"])
    ok(e["wx_bleibt_aus"][0] and e["wx_bleibt_aus"][1]["k"] == "off" and not e["wx_bleibt_aus"][2], "der Nachtstart schaltet das Wetter nie ein und ruft nichts ab")
    ok(e["wx_tage"]["title"] == "Nacht wird trocken" and "7 °C" in e["wx_tage"]["sub"], "zweite Quelle Tagesübersicht"); ok(e["wx_sim"]["title"] == "Regen in der Nacht", "Simulator geht vor")
    for i in range(5):
        ok(len({v[i] for v in e["sprachen"].values()}) == 5, "fünf Sprachen: %s" % " · ".join(v[i] for v in e["sprachen"].values())[:150])
    a = e["fenster"]; ok(a[0] and a[3] and all(x in a[1] for x in ("Schutz startet in", "🔥", "Akku 28 %", HINT, "Alles eingeschaltet")) and "×" in a[2] and "Fertig" in a[2], "Pi-Fenster: gleicher Inhalt, «×», «Fertig»")
    ok(e["fenster_ohne_tk"] is False, "Pi-Fenster geht nicht auf: das alte Meldefenster kommt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=neueste())
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur-scharf", action="store_true", help="nur Teil C")
    ap.add_argument("--nur-browser", action="store_true")
    ap.add_argument("--bilder", default="/tmp/nachtstart")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="nachtstart_")
    try:
        if a.nur_scharf:
            teil_c(os.path.abspath(a.datei), tmp)
        elif not a.nur_browser:
            teil_a(os.path.abspath(a.datei), tmp)
            teil_c(os.path.abspath(a.datei), tmp)
        if a.browser or a.nur_browser:
            teil_b(os.path.abspath(a.datei), tmp, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("ROT: %d Fehler" % len(FEHLER) if FEHLER else "GRÜN", flush=True)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
