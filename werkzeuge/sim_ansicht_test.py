#!/usr/bin/env python3
"""Test «Sim-Ansicht der Live-Seite, einfach und gross» (Teil 639zt; Besitzer 30.12.2026, Nr. moveeye-7, Teil A).

Ein laufendes MoveEye mit einem nachgebauten Simulator (HTTP), im Browser an Handy (hoch, quer), kleinem Handy und iPad:
  1. mit Simulator öffnet immer die Sim-Ansicht, auch wenn sich das Gerät früher «klassisch» gemerkt hat; «Klassisch» unter «Mehr»
     gilt nur, bis die Seite neu geladen wird
  2. hoch: das Bild ohne Streifen (object-fit cover), Kamera klein in der Ecke, antippen tauscht und zurück; der Finger trifft
     trotz beschnittenem Bild die richtige Stelle
  3. quer (nach dem Drehen, ohne neu zu laden): das Bild über den ganzen Schirm, Sticks und Knöpfe darüber, nichts überdeckt sich
  4. Stick für den Kopf immer, für den Mover nur, wenn er an ist; Loslassen = stehen
  5. genau vier kleine und drei breite Knöpfe, unter «Mehr» keiner davon doppelt, die Sirene ist dort
  6. «Einstellen»: alle elf Dinge da, jede Änderung kommt beim Simulator an
  7. eine Zeile oben (SIMULATION, Name, Schutz), kein zweiter Streifen; nirgends eine Anfrage, die den Schutz schaltet
  8. ohne Simulator bleibt die gewohnte Live-Seite

  python3 werkzeuge/sim_ansicht_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = "Sicht-" + base64.b16encode(os.urandom(5)).decode().lower()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
FEHLER = []


def ok(cond, was):
    print(("  ok    " if cond else "  FEHLER ") + was, flush=True)
    if not cond:
        FEHLER.append(was)
    return cond


def bis(fn, s=15.0, takt=0.1):
    t0 = time.time()
    while time.time() - t0 < s:
        try:
            r = fn()
        except Exception:
            r = None
        if r:
            return r
        time.sleep(takt)
    return None


def neueste():
    fs = [f for f in glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")) if not f.endswith("_3_0_2.py")]
    return max(fs, key=lambda p: tuple(int(x) for x in os.path.basename(p)[16:-3].split("_")))


def port_frei():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    return p


# ---- der nachgebaute Simulator: dieselben Regler (id, Art, Grenzen) wie MoveEye Sim 3.154 -------------------------------
WERTE = {"scene": "camping", "hour": 12.0, "weather": "clear", "ambient": 14.0, "wind": 8, "jahr_tag": 100, "visit_preset": "", "auto": True,
         "mover_on": False, "mast_h": 1.6}
DRUCK, EREIGNISSE = [], []
RUNDE = {"an": False}


def regler():
    o = lambda *a: [list(x) for x in a]
    return [
        {"id": "scene", "type": "select", "label": "Szene", "group": "Szene", "options": o(("camping", "Camping-Platz"), ("bergtal", "Bergtal"))},
        {"id": "hour", "type": "slider", "label": "Uhrzeit", "group": "Szene", "min": 0, "max": 23.75, "step": 0.25},
        {"id": "jahr_tag", "type": "slider", "label": "Jahreszeit", "group": "Szene", "min": 1, "max": 365, "step": 1},
        {"id": "weather", "type": "select", "label": "Wetter", "group": "Wetter", "options": o(("clear", "klar"), ("cloudy", "bewölkt"), ("rain", "Regen"), ("fog", "Nebel"), ("snow", "Schnee"))},
        {"id": "ambient", "type": "slider", "label": "Temperatur", "group": "Wetter", "min": -15, "max": 40, "step": 0.5},
        {"id": "wind", "type": "slider", "label": "Wind", "group": "Wetter", "min": 0, "max": 120, "step": 1},
        {"id": "visit_preset", "type": "select", "label": "Vorlage", "group": "Besuch", "options": o(("", "– Vorlage wählen –"), ("calm", "Ruhige Nacht"))},
        {"id": "auto", "type": "toggle", "label": "Besuch von selbst", "group": "Besuch"},
        {"id": "clear", "type": "button", "label": "Alle Besucher weg", "group": "Besuch"},
        {"id": "spawn_person", "type": "button", "label": "Person", "group": "Besuch"},
        {"id": "mover_on", "type": "toggle", "label": "Mover", "group": "Mover"},
        {"id": "mast_h", "type": "slider", "label": "Höhe der Kamera", "group": "Mover", "min": 0.4, "max": 4, "step": 0.05}]


def bild(w, h, bgr):
    a = np.zeros((h, w, 3), np.uint8); a[:] = bgr
    cv2.rectangle(a, (w // 2 - 20, h // 2 - 20), (w // 2 + 20, h // 2 + 20), (255, 255, 255), -1)
    return cv2.imencode(".jpg", a)[1].tobytes()


JPG_SIM, JPG_KAM = bild(960, 540, (60, 140, 60)), bild(640, 360, (150, 60, 60))


class Sim(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _aus(self, d, typ="application/json", kopf=()):
        b = d if isinstance(d, bytes) else json.dumps(d).encode()
        self.send_response(200); self.send_header("Content-Type", typ); self.send_header("Content-Length", str(len(b)))
        for k, v in kopf:
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        w = self.path.split("?")[0]
        try:
            if w == "/info":
                return self._aus({"v": 1, "name": "MoveEye Sim 3.154.0", "version": "3.154.0", "host": "LAPTOP", "sensors": [], "view": {"input": True},
                                  "cameras": [{"id": 0, "name": "Kopf", "w": 640, "h": 360, "fps": 10, "fov_h": 66.0, "fov_v": 41.0}]})
            if w == "/view.jpg":
                return self._aus(JPG_SIM, "image/jpeg")
            if w == "/control":
                return self._aus(self._regler())
            if w == "/thermal.bin":
                return self._aus(np.full((62, 80), 12.0, "<f4").tobytes(), "application/octet-stream", (("X-Width", "80"), ("X-Height", "62")))
            if w.endswith(".mjpg"):
                self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=f"); self.end_headers()
                while True:
                    self.wfile.write(b"--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(JPG_KAM) + JPG_KAM + b"\r\n"); time.sleep(0.1)
            self.send_error(404)
        except OSError:
            pass

    @staticmethod
    def _regler():
        return {"ok": True, "v": 1, "name": "MoveEye Sim", "status": "Test", "scenario": WERTE["scene"], "scenarios": [],
                "controls": [dict(c, value=WERTE.get(c["id"])) for c in regler()]}

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        try:
            if self.path.startswith("/state"):
                r = {"dark": False, "ambient_c": 15.0, "events_last": 0}
                if WERTE["mover_on"]:
                    r["mover"] = {"on": True, "l": 0, "r": 0}
                return self._aus(r)
            if self.path.startswith("/control"):
                a = d.get("action")
                if a == "set":
                    WERTE[d["id"]] = d["value"]
                elif a == "press":
                    DRUCK.append(d["id"])
                elif a == "localplay":
                    if d.get("do") == "stop":
                        RUNDE["an"] = False
                    return self._aus({"ok": True, "active": RUNDE["an"]})
                elif a == "game" or a == "game_info":
                    return self._aus({"ok": True, "open": RUNDE["an"], "round": "play", "left": 95, "players": [{"n": "Ich (PC)", "r": "runner", "susp": 50, "k": 0, "i": 0}]})
                elif a in ("view_in", "input"):
                    EREIGNISSE.extend(d.get("ev") or [])
                return self._aus(self._regler() if a in (None, "get", "set") else {"ok": True})
            if "view" in self.path or "input" in self.path:
                EREIGNISSE.extend(d.get("ev") or [])
            return self._aus({"ok": True})
        except OSError:
            pass


LAGE = """()=>{const o={};['#sv-top','#sv-stage','#sv-img','#sv-pip','#sv-stick','#sv-btns','#sv-mst','#sv-wide'].forEach(s=>{const e=document.querySelector(s),r=e.getBoundingClientRect();
  o[s.slice(1)]=r.width?[r.left,r.top,r.right,r.bottom]:null});o.fit=getComputedStyle(document.querySelector('#sv-img')).objectFit;o.breit=document.documentElement.scrollWidth;return o}"""


def ueber(a, b):
    return a and b and min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1


def lage_ok(pg, wo, w, h, quer, mover):
    L = pg.evaluate(LAGE)
    ok(L["fit"] == "cover" and L["sv-img"] == L["sv-stage"], f"{wo}: Bild ohne Streifen, füllt seine Fläche")
    if quer:
        ok(L["sv-stage"] == [0, 0, w, h], f"{wo}: Bild über den ganzen Schirm {L['sv-stage']}")
    else:
        ok(L["sv-stage"][2] - L["sv-stage"][0] == w and L["sv-stage"][3] - L["sv-stage"][1] > w * 0.8, f"{wo}: Bild über die ganze Breite und gross {L['sv-stage']}")
    ok(bool(L["sv-mst"]) == mover, f"{wo}: Mover-Stick {'da' if mover else 'weg'}")
    T = [k for k in ("sv-top", "sv-pip", "sv-stick", "sv-btns", "sv-mst", "sv-wide") if L[k]]
    uu = [(a, b) for i, a in enumerate(T) for b in T[i + 1:] if ueber(L[a], L[b])]
    ok(not uu, f"{wo}: nichts überdeckt sich {uu}")
    raus = [k for k in T if L[k][0] < -0.5 or L[k][1] < -0.5 or L[k][2] > w + 0.5 or L[k][3] > h + 0.5]
    ok(not raus and L["breit"] <= w, f"{wo}: alles auf dem Schirm {raus}")


def stick(pg, sel):
    b = pg.locator(sel).bounding_box(); x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y - 45); pg.wait_for_timeout(450); pg.mouse.up(); pg.wait_for_timeout(400)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); ap.add_argument("--bilder"); a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    from playwright.sync_api import sync_playwright
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Sim); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = port_frei(); tmp = tempfile.mkdtemp(prefix="mw_sicht_"); cfg = os.path.join(tmp, "cfg"); os.makedirs(cfg)
    json.dump({"cfg": {"source": "sim:0", "thermal_source": "sim:thermal", "sim_on": True, "sim_url": "http://127.0.0.1:%d" % srv.server_port, "sim_auto": False,
                       "sim_autostart": False, "sim_autostart_v2": True, "sim_autoupd": False, "update_url": "", "lang": "de", "setup_done": True, "https_extra": False,
                       "news_popup": False, "tours_auto": False, "ai_enabled": False, "armed": False}}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    log = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PW],
                         stdout=log, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % port
    try:
        if not bis(lambda: OP.open(base + "/manifest.webmanifest", timeout=2).status == 200, 180, 0.5):
            print(open(os.path.join(tmp, "log.txt")).read()[-3000:]); sys.exit("MoveEye antwortet nicht")
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            ablauf(br, base, a.bilder)
            br.close()
    finally:
        p.send_signal(signal.SIGTERM)
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
    print("FEHLER: %d" % len(FEHLER) if FEHLER else "alles gut")
    return 1 if FEHLER else 0


def ablauf(br, base, bilder):
    js, posts = [], []

    def seite(w, h):
        c = br.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, http_credentials={"username": "admin", "password": PW})
        c.add_init_script("if(!sessionStorage.getItem('einmal')){sessionStorage.setItem('einmal','1');localStorage.setItem('mw-simv','klassisch')}")
        pg = c.new_page(); pg.on("pageerror", lambda e: js.append(str(e)[:200]))
        pg.on("request", lambda r: posts.append((r.url[len(base):], json.loads(r.post_data or "{}") if (r.post_data or "").startswith("{") else {})) if r.method == "POST" else None)
        pg.goto(base + "/", wait_until="domcontentloaded")
        return pg

    def warte(pg):
        pg.wait_for_selector("#sv:not([hidden])", timeout=60000); pg.wait_for_function("document.querySelector('#sv-img').naturalWidth>0", timeout=30000)
        pg.wait_for_timeout(1300)

    def foto(pg, n):
        if bilder:
            os.makedirs(bilder, exist_ok=True); pg.screenshot(path=os.path.join(bilder, n + ".png"))

    print("1/2 Handy hoch")
    pg = seite(390, 844); warte(pg)
    ok(True, "öffnet mit der Sim-Ansicht, obwohl das Gerät «klassisch» gemerkt hatte")
    lage_ok(pg, "hoch", 390, 844, False, False); foto(pg, "hoch")
    ok(pg.evaluate("[document.querySelectorAll('#sv-btns button').length,document.querySelectorAll('#sv-wide button').length]") == [4, 3], "vier kleine und drei breite Knöpfe")
    ok(pg.evaluate("[...document.querySelectorAll('#sv-btns button')].map(b=>b.id.slice(5)).join()") == "track,white,ir,rec", "Folgen, Licht, IR-Licht, Aufnahme")
    t = pg.inner_text("#sv-top"); ok("SIMULATION" in t and "LAPTOP ·" in t and "🛡" in t and not pg.is_visible(".mwsimbar"), f"eine Zeile oben: {t!r}")
    b = pg.locator("#sv-top").bounding_box(); ok(b["height"] <= 44, "die Zeile bleibt einzeilig")
    # der Finger: Mitte = Mitte; linker Rand = der sichtbare Rand des beschnittenen Bilds, nicht 0
    r = pg.locator("#sv-img").bounding_box(); EREIGNISSE.clear(); posts.clear()
    pg.touchscreen.tap(2, r["y"] + r["height"] / 2); pg.wait_for_timeout(500)
    x = [e["x"] for u, d in posts if u == "/api/sim" and d.get("action") == "view_in" for e in d["ev"] if e.get("t") == "down"]
    soll = (r["height"] * 16 / 9 - r["width"]) / 2 / (r["height"] * 16 / 9)
    ok(bool(x) and abs(x[0] - soll) < 0.02, f"Finger am linken Rand trifft {x[:1]} (soll {soll:.3f})")
    # 31.12.2026: genau dann tippen, wenn gerade kein ganzes Bild da ist (naturalWidth 0) - früher zählte dann der abgeschnittene Rand nicht
    posts.clear(); lw = pg.evaluate("""async y => { const v = document.querySelector('#sv-img'), alt = v.src;
        // die Seite holt selbst laufend das nächste Bild: kommt es dazwischen, gibt es für unseres nie ein «error» - dann nochmals, höchstens 40-mal
        const einmal = () => new Promise(r => { const f = e => { v.removeEventListener('error', f); v.removeEventListener('load', f); r(e.type === 'error'); };
          v.addEventListener('error', f); v.addEventListener('load', f); v.src = '/gibt-es-nicht-' + Date.now() + '.jpg'; });
        let da = false; for (let n = 0; n < 40 && !da; n++) da = await einmal() && !v.naturalWidth;
        if (!da) return -1; const w = v.naturalWidth;
        const o = {pointerId: 77, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, clientX: 2, clientY: y};
        v.dispatchEvent(new PointerEvent('pointerdown', o)); v.dispatchEvent(new PointerEvent('pointerup', o)); v.src = alt; return w; }""", r["y"] + r["height"] / 2); pg.wait_for_timeout(700)
    x = [e["x"] for u, d in posts if u == "/api/sim" and d.get("action") == "view_in" for e in d["ev"] if e.get("t") == "down"]
    ok(lw == 0 and bool(x) and abs(x[0] - soll) < 0.02, f"auch ohne fertiges Bild (Breite {lw}): trifft {x[:1]} (soll {soll:.3f})"); pg.wait_for_timeout(800)
    pg.click("#sv-pip"); pg.wait_for_timeout(700)
    q = pg.evaluate("()=>{const f=s=>document.querySelector(s).getBoundingClientRect().width;return [f('#sv-pip'),f('#sv-img')]}")
    ok(q[0] == 390 and 80 < q[1] < 200, f"antippen tauscht: Kamera gross, Simulator klein {q}"); foto(pg, "tausch")
    posts.clear(); pg.click("#sv-img"); pg.wait_for_timeout(500)
    q = pg.evaluate("()=>{const f=s=>document.querySelector(s).getBoundingClientRect().width;return [f('#sv-pip'),f('#sv-img')]}")
    ok(q[1] == 390 and q[0] < 200, f"nochmals antippen tauscht zurück {q}")
    ok(not [1 for u, d in posts if d.get("action") == "view_in"], "dieses Antippen klickt nicht in den Simulator")

    print("6 Einstellen")
    pg.click("#sv-set-b"); pg.wait_for_selector("#sv-set select[data-id=scene]", timeout=15000)
    ids = pg.evaluate("[...document.querySelectorAll('#sv-set [data-id]')].map(e=>e.dataset.id.split(':')[0])")
    ok({"scene", "hour", "weather", "ambient", "wind", "jahr_tag", "visit_preset", "visit", "auto", "clear", "mover_on", "mast_h"} == set(ids) and pg.locator("#sv-all").count() == 1, f"alles da {sorted(set(ids))}")
    foto(pg, "einstellen")
    B = pg.evaluate("[document.querySelector('#sv-set').scrollWidth-document.querySelector('#sv-set').clientWidth,[...document.querySelectorAll('#sv-set .sv-ch')].filter(e=>e.scrollWidth>e.clientWidth+1).length]")
    ok(B == [0, 0], f"nichts ragt seitlich hinaus {B}")

    def zieh(i, v):
        pg.evaluate("([i,v])=>{const e=document.querySelector('#sv-set input[data-id='+i+']');e.value=v;e.dispatchEvent(new Event('input'))}", [i, v])
        ok(bis(lambda: WERTE[i] == v, 6), f"{i} = {v}")
    for i, v in (("hour", 19.5), ("ambient", 5), ("wind", 40), ("mast_h", 2.2)):
        zieh(i, v)
    for sel, i, v in (("weather:rain", "weather", "rain"), ("jahr_tag:196", "jahr_tag", 196), ("auto", "auto", False)):
        pg.click(f"#sv-set [data-id='{sel}']"); ok(bis(lambda: WERTE[i] == v, 6), f"{i} = {v}"); pg.wait_for_timeout(1500)
    for i, v in (("visit_preset", "calm"), ("scene", "bergtal")):
        pg.select_option(f"#sv-set select[data-id={i}]", v); ok(bis(lambda: WERTE[i] == v, 6), f"{i} = {v}"); pg.wait_for_timeout(1500)
    for sel, i in (("visit:person", "spawn_person"), ("clear", "clear")):
        pg.click(f"#sv-set [data-id='{sel}']"); ok(bis(lambda: i in DRUCK, 6), f"{i} gedrückt"); pg.wait_for_timeout(1500)
    pg.click("#sv-set [data-id='mover_on:1']"); ok(bis(lambda: WERTE["mover_on"] is True, 6), "Mover ein")
    pg.click("#sv-set .sv-sh button")

    print("4 Sticks")
    pg.wait_for_selector("#sv-mst:not([hidden])", timeout=20000); lage_ok(pg, "hoch mit Mover", 390, 844, False, True); foto(pg, "hoch_mover")
    for sel, weg, vor in (("#sv-stick", "/api/stick", lambda d: d["y"] > 0.9), ("#sv-mst", "/api/mover", lambda d: d["v"] > 0.9)):
        posts.clear(); stick(pg, sel); P = [d for u, d in posts if u == weg]
        ok(len(P) >= 3 and any(vor(d) for d in P) and not any(P[-1].get(k) for k in "xyvw"), f"{sel}: fährt und steht nach dem Loslassen still")

    print("3 drehen, ohne neu zu laden")
    pg.set_viewport_size({"width": 844, "height": 390}); pg.wait_for_timeout(500); lage_ok(pg, "quer", 844, 390, True, True); foto(pg, "quer")
    pg.set_viewport_size({"width": 667, "height": 320}); pg.wait_for_timeout(500); lage_ok(pg, "quer klein", 667, 320, True, True)
    pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(500)

    print("5 Mehr, 1 Klassisch")
    pg.click("#sv-more-b"); pg.wait_for_selector("#sv-klass"); foto(pg, "mehr")
    m = pg.inner_text("#sv-more"); ok("Sirene" in m and pg.locator("#sv-b-siren").count() == 1, "die Sirene liegt unter «Mehr»")
    ok(not [k for k in ("Folgen", "IR-Licht", "Aufnahme", "Aufnehmen") if k in m.split("\n")], "keiner der vier Knöpfe doppelt")
    R = "()=>[...document.querySelectorAll('#sv-ord .lvqs-row')].map(x=>x.dataset.id)"; G = "()=>[...document.querySelectorAll('#sv-mgrid .svb')].map(x=>x.lastElementChild.textContent)"
    vor = pg.evaluate(G); ok("Reihenfolge der Tasten" in pg.inner_text("#sv-ordb"), "Knopf «Reihenfolge der Tasten»"); pg.click("#sv-ordb"); pg.wait_for_selector("#sv-ord"); r = pg.evaluate(R); foto(pg, "mehr_ordnen")
    ok(len(r) > 8 and not {"track", "white", "ir", "rec"} & set(r), f"Reihenfolge: Liste der kleinen Tasten, ohne die vier grossen ({r})")
    pg.click("#sv-ord .lvqs-row:nth-child(3) button:nth-of-type(1)"); pg.wait_for_timeout(300); r2 = pg.evaluate(R)
    ok(r2 == [r[0], r[2], r[1]] + r[3:], f"▲ schiebt eine Taste genau einen Platz nach vorne ({r2[:4]})")
    print("  Knopf:", pg.inner_text("#sv-ordb")); pg.click("#sv-ordb"); pg.wait_for_selector("#sv-mgrid"); nach = pg.evaluate(G)
    ok(len(nach) == len(vor) and nach != vor and sorted(nach) == sorted(vor), "danach stehen alle Tasten da, in der neuen Reihenfolge")
    pg.click("#sv-klass"); pg.wait_for_timeout(1300)
    ok(not pg.is_visible("#sv") and pg.locator("#sv-back").count() == 1 and pg.is_visible(".mwsimbar"), "«Klassisch» zeigt die gewohnte Live-Seite, mit Streifen und Weg zurück")
    pg.reload(wait_until="domcontentloaded"); warte(pg); ok(True, "nach dem Neuladen wieder die Sim-Ansicht")
    pg.context.close()

    print("iPad")
    for n, w, h in (("ipad_hoch", 820, 1180), ("ipad_quer", 1180, 820), ("klein", 360, 640)):
        pg = seite(w, h); warte(pg); pg.wait_for_selector("#sv-mst:not([hidden])", timeout=20000); lage_ok(pg, n, w, h, w > h, True); foto(pg, n); pg.context.close()

    print("im Spiel: hoch, quer")
    RUNDE["an"] = True; pg = seite(390, 844); warte(pg); pg.wait_for_selector("#sv-gctl:not([hidden])", timeout=20000)
    for n, w, h in (("spiel_hoch", 390, 844), ("spiel_quer", 844, 390), ("spiel_quer_klein", 667, 320)):
        pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(900)
        L = pg.evaluate("()=>{const o={};['sv-top','sv-gtop','sv-gl','sv-gr','sv-gb'].forEach(i=>{const r=document.getElementById(i).getBoundingClientRect();o[i]=[r.left,r.top,r.right,r.bottom]});return o}")
        T = list(L); ok(not [(a, b) for i, a in enumerate(T) for b in T[i + 1:] if ueber(L[a], L[b])] and all(v[0] >= 0 and v[2] <= w and v[3] <= h and v[2] > v[0] for v in L.values()), f"{n}: Spielknöpfe auf dem Schirm, nichts überdeckt sich")
        ok(not pg.is_visible("#sv-wide") and not pg.is_visible("#sv-ctl"), f"{n}: nur die Spielknöpfe"); foto(pg, n)
    pg.click("#sv-quit"); ok(bis(lambda: pg.wait_for_timeout(300) or pg.is_visible("#sv-wide"), 10), "Beenden: wieder alle Knöpfe"); pg.context.close()

    print("7/8 Schutz, ohne Simulator")
    ok(not [u for u, d in posts if u.startswith(("/api/arm", "/api/protect"))], "nichts hat den Schutz geschaltet")
    pg = seite(390, 844); warte(pg)
    pg.request.post(base + "/api/sim", data={"on": False}, headers={"Content-Type": "application/json"})
    ok(bis(lambda: pg.wait_for_timeout(500) or not pg.is_visible("#sv"), 30), "ohne Simulator: die gewohnte Live-Seite")
    ok(pg.locator("#sv-back:visible").count() == 0, "dort kein Knopf zur Sim-Ansicht")
    pg.context.close(); ok(not js, f"keine Fehler im Browser {js[:3]}")


if __name__ == "__main__":
    sys.exit(main())
