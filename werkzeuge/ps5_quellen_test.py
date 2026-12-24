#!/usr/bin/env python3
"""Test «🎮 An PS5» aus dem Browser und dem Pi-Fenster (MoveEye Teil 639zzzzzzzzxq, Besitzer 20.12.2026) – an der gebauten Datei, im Prozess.

Attrappe der PS5-Brücke: ein UDP-Empfänger auf 127.0.0.1; die Simulator-Antwort mit dem Feld «ps5» kommt über SIM_REPLY_HOOKS (10/s).
Der echte Web-Server (WebStream, Flask) läuft in einem Faden; Playwright öffnet die Live-Seite.

  1. Selbsttest des Teils.
  2. Rechte: /api/ps5in nur mit «head» (Administrator, Familie) – Kind / «view» / App-Schlüssel 403, ohne Anmeldung 401.
  3. Handy 390 px (Touch): Controller-Ansicht, Knopf «🎮 An PS5» sichtbar mit ×, an -> virtueller Controller, ✕ / R2 / Stick -> Pakete
     (Format, Bitfeld, steigende Nummer, Schlüssel nie im Browser), Kopf still, Web-Joystick (/api/stick dieses Browsers) = linker Stick,
     /api/move dieses Browsers abgelehnt, Ansicht zu -> «🎮 PS5 ×», × = aus.
  4. Handy-Gamepad (Gamepad-Attrappe): PS + Options 1 s = an, Kombi nie im Paket, Tasten + Sticks + L2 analog, nochmals 1 s = aus.
  5. PC-Browser Tastatur: WASD / Pfeile / K / Z, Pfeile bewegen den Kopf nicht; Verzögerung Taste -> UDP gemessen.
  6. Nur eine Quelle: zweiter Browser löst ab (Hinweis im ersten), Controller am Pi löst ab, Browser löst den Pi ab (Meldung).
  7. Abbruch: Seite zu mit gedrückter Taste -> nach ~500 ms Ruhe-Paket (alles los), nach der Frist aus.
  8. Pi-Fenster (Ersatz-tkinter): Schalter «⌨ Tastatur an die PS5», Tasten -> Pakete, Wiederholung (Loslassen + Drücken) ohne Lücke, aus.

  python3 werkzeuge/ps5_quellen_test.py [--datei webcam_bewegung_X_Y_Z.py] [--ohne-browser]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
KEY = "5ec2e7ab5ec2e7ab"
PW = "Ps5-" + base64.b16encode(os.urandom(5)).decode().lower()


def ok(cond, what):
    print(("  ok     " if cond else "  FEHLER ") + what, flush=True)
    if not cond:
        FEHLER.append(what)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def warte(cond, s=3.0):
    t0 = time.time()
    while time.time() - t0 < s:
        if cond():
            return True
        time.sleep(0.03)
    return cond()


class Bruecke:
    """the stand-in of the PS5 bridge: collects the UDP packets"""
    def __init__(self):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind(("127.0.0.1", 0))
        self.s.settimeout(0.05)
        self.port = self.s.getsockname()[1]
        self.pk = []
        self.run = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self.run:
            try:
                d = self.s.recv(1024)
            except (socket.timeout, OSError):
                continue
            try:
                self.pk.append((time.time(), json.loads(d)))
            except ValueError:
                pass

    def seit(self, t):
        return [p for (tt, p) in list(self.pk) if tt >= t]

    def warte_auf(self, pred, t0=None, s=3.0):
        t0 = time.time() if t0 is None else t0
        end = time.time() + s
        while time.time() < end:
            for tt, p in list(self.pk):
                if tt >= t0 and pred(p):
                    return p, tt
            time.sleep(0.003)
        return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    src = open(os.path.join(HIER, "lupe_test.py"), encoding="utf-8").read()
    exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})      # the window part with stand-in widgets
    home = tempfile.mkdtemp(prefix="mw_ps5q_")
    os.environ["MOTIONWATCH_HOME"] = home
    br = Bruecke()
    srv = None
    try:
        ns = {"__name__": "mw_ps5q_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, PS5, SRC, SIMd = ns["CFG"], ns["PS5PAD"], ns["PS5SRC"], ns["SIM"]
        logs = []
        base_log = ns["log_event"]
        ns["log_event"] = lambda kind, txt, *x, **k: (logs.append(str(txt)), base_log(kind, txt, *x, **k))[1]
        ns["save_settings"] = lambda *x, **k: None
        ns["save_settings_flush"] = lambda *x, **k: None
        ns["servo_blocked"] = lambda: ""
        ns["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))
        rum = []
        ns["padpi_rumble"] = lambda kind: rum.append(kind) or True

        print("1) Selbsttest des Teils", flush=True)
        for fn in ("ps5src_selftest", "ps5pad_selftest"):
            try:
                r = ns[fn]()
            except Exception as e:
                r = "FEHLER %s: %s" % (type(e).__name__, e)
            ok(r == "ok", "%s: %s" % (fn, r))

        # the simulator with the PS5 bridge (answers 10/s)
        CFG.update(sim_on=True, sim_url="http://127.0.0.1:8765", armed=False, lang="de", https_extra=False, pan=40.0, tilt=50.0,
                   setup_done=True, dev_phase_done=True, desktop_notice=False,
                   tours_auto=False)                       # the tour of a first visit (516, #g2-ov) lies over everything - not the matter of this test
        alive = {"run": True, "ps5": {"an": True, "bereit": True, "port": br.port, "k": KEY, "fenster": True, "fps": 9.8}}

        def sim_alive():
            while alive["run"]:
                SIMd.update(ok=True, t=time.time())
                for h in ns["SIM_REPLY_HOOKS"]:
                    try:
                        h({"ps5": alive["ps5"]} if alive["ps5"] else {})
                    except Exception:
                        pass
                time.sleep(0.1)
        threading.Thread(target=sim_alive, daemon=True).start()
        time.sleep(0.3)

        print("2) Rechte /api/ps5in", flush=True)
        ns["GAMESRV"]["port"] = 1
        assert ns["web_pw_set"](PW)[0]
        for nm, role in (("Anna", "family"), ("Kim", "kid"), ("Vio", "view")):
            okk, err = ns["users_action"]({"action": "add", "name": nm, "password": nm.lower() + "-pass-1", "role": role})
            assert okk, err
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        app = ws.app
        c = app.test_client(use_cookies=False)
        HA, HF, HK, HV = basic("admin", PW), basic("Anna", "anna-pass-1"), basic("Kim", "kim-pass-1"), basic("Vio", "vio-pass-1")
        CID1, CID2 = "1111222233334444", "aaaabbbbccccdddd"
        g = c.get("/api/ps5in?c=" + CID1 + "&lang=de", headers=HA)
        j = g.get_json() or {}
        ok(g.status_code == 200 and j.get("avail") is True and j.get("on") is False and KEY not in g.get_data(as_text=True), "GET Administrator: verfügbar, aus, kein Schlüssel")
        ok(c.get("/api/ps5in?c=" + CID1, headers=HF).status_code == 200, "GET Familie (Recht «head»): 200")
        for H, nm in ((HK, "Kind"), (HV, "«view» (Gast-artig)")):
            ok(c.post("/api/ps5in", json={"a": "on", "c": CID1}, headers=H).status_code == 403 and c.get("/api/ps5in", headers=H).status_code == 403
               and SRC["src"] == "", "%s: 403, nichts an" % nm)
        ok(c.post("/api/ps5in", json={"a": "on", "c": CID1}).status_code == 401, "ohne Anmeldung: 401")
        ok(not ns["role_allows"]("custom", "/api/ps5in", "POST", {}, {"live", "light"}) and ns["role_allows"]("custom", "/api/ps5in", "POST", {}, {"head"}),
           "eigene Rechte: nur mit «head»")
        ok("/api/ps5in" in ns["APPKEY_DENY_PATHS"], "App-Schlüssel: gesperrt")
        # Familie switches on, the head stays, the joystick of this browser = left stick
        r = c.post("/api/ps5in", json={"a": "on", "c": CID1, "lang": "de"}, headers=HF)
        ok(r.status_code == 200 and (r.get_json() or {}).get("mine") is True and SRC["src"] == "web", "Familie: an")
        p0 = (CFG["pan"], CFG["tilt"])
        t0 = time.time()
        ck = {"Cookie": "mw_ps5c=" + CID1}
        r = c.post("/api/stick", json={"x": 0.0, "y": 1.0, "speed": 40}, headers=dict(HF, **ck))
        p, _t = br.warte_auf(lambda q: q["ly"] == -1.0, t0)
        ok(p is not None and (CFG["pan"], CFG["tilt"]) == p0, "Web-Joystick dieses Browsers: linker Stick hoch (ly −1), Kopf still")
        r = c.post("/api/move", json={"dir": "left", "lang": "de"}, headers=dict(HF, **ck))
        ok((r.get_json() or {}).get("ok") is False and "still" in ((r.get_json() or {}).get("error") or "") and (CFG["pan"], CFG["tilt"]) == p0,
           "/api/move dieses Browsers: abgelehnt mit Hinweis")
        r = c.post("/api/ps5in", json={"a": "in", "c": CID2, "f": {"b": 1}}, headers=HF)
        ok(r.status_code == 409, "Eingabe einer anderen Kennung: 409")
        r = c.post("/api/ps5in", json={"a": "off", "c": CID1}, headers=HF)
        ok(SRC["src"] == "" and (r.get_json() or {}).get("on") is False, "aus")
        CFG["pan"] = 40.0
        r = c.post("/api/stick", json={"x": 1.0, "y": 0.0, "speed": 40}, headers=dict(HF, **ck))
        ok((r.get_json() or {}).get("ps5") is None, "aus: /api/stick wieder normal")

        # 6) only one source (API level): Pi <-> browser <-> window
        print("6) Nur eine Quelle (Server)", flush=True)
        ok(c.post("/api/ps5in", json={"a": "on", "c": CID1}, headers=HA).status_code == 200, "Browser 1 an")
        ok(c.post("/api/ps5in", json={"a": "on", "c": CID2}, headers=HF).status_code == 200 and SRC["cid"] == CID2, "Browser 2 an -> gilt")
        n1 = (c.get("/api/ps5in?c=" + CID1 + "&lang=de", headers=HA).get_json() or {})
        ok(n1.get("mine") is False and n1.get("note") == "PS5: ein Handy / Browser hat übernommen", "Browser 1: Hinweis «… hat übernommen»")
        r = c.post("/api/ps5in", json={"a": "in", "c": CID1, "f": {"b": 1}}, headers=HA)
        ok(r.status_code == 409, "Browser 1 sendet nicht mehr (409)")
        rum.clear()
        ns["ps5pad_set"](True, rumble=False)                   # the controller at the Pi: PS + Options (the hook list of 639zzzzzzzzxp)
        n2 = (c.get("/api/ps5in?c=" + CID2 + "&lang=fr", headers=HF).get_json() or {})
        ok(SRC["src"] == "" and n2.get("src") == "pi" and n2.get("note") == "PS5 : la manette du Pi a pris le relais", "Controller am Pi löst ab (Hinweis fr)")
        ok(c.post("/api/ps5in", json={"a": "on", "c": CID2}, headers=HF).status_code == 200 and PS5["on"] is False
           and ns["padpi_state"]("de")["msg"] == "PS5: ein Handy / Browser hat übernommen" and rum == ["ps5_long"],
           "Browser löst den Pi ab (Pi: Meldung + 1 × lang)")
        ok(ns["padpi_state"]("de")["ps5"]["line"] == "Durchreichen an PS5: von einem Handy / Browser", "Karte «Game-Controller»: Zeile «von einem Handy / Browser»")
        c.post("/api/ps5in", json={"a": "off", "c": CID2}, headers=HF)

        # the real server for the browser
        from werkzeug.serving import make_server
        srv = make_server("127.0.0.1", 0, app, threaded=True)
        port = srv.server_port
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % port

        if a.ohne_browser:
            print("  (ohne Browser – 3, 4, 5, 7 übersprungen)")
        else:
            browser_teile(ns, br, base, CFG, SRC, PS5)

        print("8) Pi-Fenster (Ersatz-tkinter)", flush=True)
        tkm = sys.modules["tkinter"]
        made = tkm.Button.__mro__[1].made
        n0 = len(made)
        root = tkm.Tk()
        binds, afters = {}, []
        root.bind_all = lambda seq, fn=None, add=None: binds.setdefault(seq, []).append(fn)
        root.after = lambda ms, fn=None, *x: (afters.append(fn), "id%d" % len(afters))[1]
        root.after_cancel = lambda i: afters.__setitem__(int(i[2:]) - 1, None)
        appw = type("A", (), {})()
        appw.root = root
        ok(ns["_ps5src_tk_rows"] in ns["PADPI_TK_HOOKS"], "Fenster: Eintrag in PADPI_TK_HOOKS (Karte «Game-Controller»)")
        ns["_padpi_tk_panel"](appw, tkm.Frame())
        cb = [w for w in made[n0:] if "Tastatur an die PS5" in str(w.k.get("text", ""))]
        ok(len(cb) == 1, "Fenster: Schalter «⌨ Tastatur an die PS5» in der Karte")
        ok("<KeyPress>" in binds and "<KeyRelease>" in binds, "Fenster: Tasten gebunden (bind_all, add)")
        if cb:
            var, cmd = cb[0].k["variable"], cb[0].k["command"]
            var.set(True); cmd()
            ok(SRC["src"] == "tk", "Fenster: an")
            ev = lambda ks: type("E", (), {"keysym": ks})()
            t0 = time.time()
            r_ = binds["<KeyPress>"][-1](ev("w")); binds["<KeyPress>"][-1](ev("Right")); binds["<KeyPress>"][-1](ev("space"))
            p, _t = br.warte_auf(lambda q: q["ly"] == -1.0 and q["rx"] == 1.0 and q["b"] == 1, t0)
            ok(p is not None and r_ == "break", "Fenster: W + → + Leertaste -> ly −1, rx 1, ✕")
            binds["<KeyRelease>"][-1](ev("w"))                   # X11 repeat: release + press at once
            binds["<KeyPress>"][-1](ev("w"))
            for f in [f for f in afters if f]:
                f()
            ok("w" in ns["PS5SRC_TK"]["down"], "Fenster: Wiederholung (Loslassen + sofort Drücken) lässt nicht los")
            binds["<KeyRelease>"][-1](ev("w"))
            for f in [f for f in afters if f]:
                f()
            afters.clear()
            ok("w" not in ns["PS5SRC_TK"]["down"], "Fenster: echtes Loslassen nach 40 ms")
            ok(ns["ps5src_view"]("", "de")["src"] == "tk" and KEY not in json.dumps(ns["ps5src_view"]("", "de")), "Fenster: Zustand ohne Schlüssel")
            var.set(False); cmd()
            ok(SRC["src"] == "", "Fenster: aus")
        ok(not any(KEY in x for x in logs), "Schlüssel nie im Protokoll")
        ok(CFG["armed"] is False, "Schutz nie berührt")
        alive["run"] = False
    finally:
        br.run = False
        if srv is not None:
            srv.shutdown()
        shutil.rmtree(home, ignore_errors=True)
    print("FEHLER: %d" % len(FEHLER) if FEHLER else "Alles ok")
    return 1 if FEHLER else 0


GP_INIT = """(() => { window.__gp = null;
  const mk = () => { const g = window.__gp; if (!g) return [];
    return [{id: g.id, index: 0, connected: true, mapping: 'standard', timestamp: performance.now(),
             axes: g.axes.slice(), buttons: g.b.map(v => ({pressed: v > 0.5, touched: v > 0, value: v})), vibrationActuator: null}]; };
  Object.defineProperty(navigator, 'getGamepads', {value: mk, configurable: true});
  window.__gpSet = (k, v) => { if (!window.__gp) window.__gp = {id: 'Test DualSense (STANDARD GAMEPAD)', axes: [0, 0, 0, 0], b: new Array(18).fill(0)};
    if (typeof k === 'number') window.__gp.b[k] = v; else window.__gp.axes[+k.slice(1)] = v; };
})();"""


def browser_teile(ns, br, base, CFG, SRC, PS5):
    from playwright.sync_api import sync_playwright
    ns["PS5SRC_GONE"] = 3.0                                   # the test waits 3 s instead of 10 s for «off»
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        cred = {"username": "admin", "password": PW}

        print("3) Handy 390 px: Knopf, virtueller Controller, Ansicht zu", flush=True)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2, http_credentials=cred)
        ctx.add_init_script("try{localStorage.setItem('mw-pad', JSON.stringify({ask:false, help:true}))}catch(e){}")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/", wait_until="domcontentloaded")
        pg.wait_for_function("() => typeof window.pvOpen === 'function' && !!window.mwPs5", timeout=20000)
        pg.evaluate("() => window.pvOpen(true)")
        btn = pg.locator('#pv-bar button.pvb[data-id="ps5"]')
        # the bar is drawn anew when the state arrives (538 paintBar): look and measure in ONE step, else the button is just being replaced
        try:
            bb = pg.wait_for_function("""() => { const b = document.querySelector('#pv-bar button.pvb[data-id="ps5"]'), r = b && b.getBoundingClientRect();
                return r && r.width && r.height && getComputedStyle(b).visibility === 'visible' ? {x: r.x, y: r.y, width: r.width, height: r.height} : null; }""", timeout=6000).json_value()
        except Exception:
            bb = None
        ok(bb is not None and bb["x"] >= 0 and bb["x"] + bb["width"] <= 390 and bb["y"] + bb["height"] <= 844, "390 px: Knopf «🎮 An PS5» sichtbar (%s)" % bb)
        ok(btn.count() == 1 and "An PS5" in btn.inner_text(), "Beschriftung «An PS5»")
        xb = pg.locator("#pv-x").bounding_box()
        ok(xb is not None and xb["width"] >= 40 and xb["x"] + xb["width"] <= 390, "Controller-Ansicht: × sichtbar")
        p0 = (CFG["pan"], CFG["tilt"])
        if btn.count():
            btn.click()
        ok(warte(lambda: SRC["src"] == "web", 3.0), "Knopf -> an")
        pg.wait_for_timeout(1200)
        ok(pg.evaluate("() => !document.getElementById('p5v').hidden"), "virtueller Controller sichtbar (kein Gamepad)")
        vis = pg.evaluate("""() => [...document.querySelectorAll('#p5v .p5b, #p5v .p5s')].map(e => { const r = e.getBoundingClientRect();
            return [e.getAttribute('aria-label'), r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight]; })""")
        ok(len(vis) == 16 and all(v for _n, v in vis), "390 px: alle 14 Knöpfe + 2 Sticks im Bild (%s)" % [n for n, v in vis if not v])
        ov = pg.evaluate("""() => { const L = [...document.querySelectorAll('#p5v .p5b, #p5v .p5s')].map(e => e.getBoundingClientRect()); let n = 0;
            for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], c = L[j];
              if (a.left < c.right - 2 && c.left < a.right - 2 && a.top < c.bottom - 2 && c.top < a.bottom - 2) n++; } return n; }""")
        ok(ov == 0, "390 px: Knöpfe überdecken sich nicht (%d)" % ov)
        ok(pg.evaluate("() => !document.cookie.includes('5ec2e7ab') && !JSON.stringify(window.mwPs5).includes('5ec2e7ab')"), "Schlüssel nie im Browser")

        def hold(sel, on):
            pg.evaluate("""([s, on]) => { const e = document.querySelector(s), r = e.getBoundingClientRect();
                e.dispatchEvent(new PointerEvent(on ? 'pointerdown' : 'pointerup', {bubbles: true, pointerId: 7, isPrimary: true, pointerType: 'touch',
                  clientX: r.left + r.width / 2, clientY: r.top + r.height / 2})); }""", [sel, on])
        t0 = time.time()
        hold('#p5v .p5b[data-v="0"]', True)
        p, _t = br.warte_auf(lambda q: q["b"] == 1, t0)
        ok(p is not None and set(p) == {"v", "k", "n", "lx", "ly", "rx", "ry", "l2", "r2", "b"} and p["k"] == KEY, "Touch ✕ -> b = 1, Paket-Format")
        hold('#p5v .p5b[data-v="r2"]', True)
        p, _t = br.warte_auf(lambda q: q["r2"] == 1.0 and q["b"] == 1, t0)
        ok(p is not None, "Touch R2 -> r2 = 1")
        hold('#p5v .p5b[data-v="0"]', False); hold('#p5v .p5b[data-v="r2"]', False)
        t1 = time.time()
        p, _t = br.warte_auf(lambda q: q["b"] == 0 and q["r2"] == 0.0, t1)
        ok(p is not None, "Touch los -> 0")
        t2 = time.time()
        pg.evaluate("""() => { const e = document.querySelector('#p5v .p5s.r'), r = e.getBoundingClientRect();
            e.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, pointerId: 9, pointerType: 'touch', clientX: r.right - 2, clientY: r.top + r.height / 2})); }""")
        p, _t = br.warte_auf(lambda q: q["rx"] > 0.9 and abs(q["ry"]) < 0.1, t2)
        ok(p is not None, "Touch rechter Stick rechts -> rx ≈ 1 (%s)" % (p and p["rx"]))
        pg.evaluate("""() => { const e = document.querySelector('#p5v .p5s.r');
            e.dispatchEvent(new PointerEvent('pointerup', {bubbles: true, pointerId: 9, pointerType: 'touch'})); }""")
        pk = br.seit(t0)
        ok(len(pk) >= 3 and all(pk[i]["n"] < pk[i + 1]["n"] for i in range(len(pk) - 1)), "Nummer steigt (%d Pakete)" % len(pk))
        ok((CFG["pan"], CFG["tilt"]) == p0, "Kopf still")
        # the controller view closed: the chip «🎮 PS5 ×» on the live page, × = off
        pg.evaluate("() => window.pvOpen(false)")
        pg.wait_for_timeout(1300)
        cb = pg.locator("#p5chip").bounding_box() if pg.locator("#p5chip").is_visible() else None
        ok(cb is not None and cb["x"] >= 0 and cb["x"] + cb["width"] <= 390, "Ansicht zu: «🎮 PS5 ×» sichtbar")
        pg.evaluate("() => ['g2-ov', 'g2-spot', 'g2-bub', 'g2w', 'gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); })")   # the guide (586)
        pg.locator("#p5chip button").click(timeout=5000)
        aus = warte(lambda: SRC["src"] == "", 3.0)
        try:                                              # the browser learns «off» with its next answer - wait for it (CI 20.12.2026)
            pg.wait_for_function("() => !window.mwPs5.on", timeout=4000)
        except Exception:
            pass
        ok(aus and pg.evaluate("() => !window.mwPs5.on"), "× -> aus")
        ok(not errs, "keine JS-Fehler (%s)" % errs[:2])
        ctx.close()

        print("4) Handy-Gamepad (Attrappe)", flush=True)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, http_credentials=cred)
        ctx.add_init_script("try{localStorage.setItem('mw-pad', JSON.stringify({ask:false, help:true}))}catch(e){}")
        ctx.add_init_script(GP_INIT)
        pg = ctx.new_page()
        pg.goto(base + "/", wait_until="domcontentloaded")
        pg.wait_for_function("() => typeof window.pvOpen === 'function' && !!window.mwPs5", timeout=20000)
        pg.evaluate("() => { window.__gpSet(0, 0); window.pvOpen(true); }")
        pg.wait_for_timeout(1500)                              # the state (bridge ready) is there
        t0 = time.time()
        pg.evaluate("() => { window.__gpSet(9, 1); window.__gpSet(16, 1); }")
        ok(warte(lambda: SRC["src"] == "web", 3.0), "PS + Options 1 s -> an")
        ok(time.time() - t0 >= 0.95, "erst nach 1 s (%.2f s)" % (time.time() - t0))
        pg.evaluate("() => { window.__gpSet(9, 0); window.__gpSet(16, 0); }")
        pg.wait_for_timeout(300)
        ok(pg.evaluate("() => document.getElementById('p5v').hidden"), "mit Gamepad: kein virtueller Controller")
        t1 = time.time()
        pg.evaluate("() => { window.__gpSet(3, 1); window.__gpSet(15, 1); window.__gpSet(6, 0.5); window.__gpSet('a0', -1); window.__gpSet('a3', 0.75); window.__gpSet(10, 1); }")
        p, _t = br.warte_auf(lambda q: q["b"] == (1 << 3) | (1 << 15) | (1 << 6), t1)
        ok(p is not None and p["lx"] == -1.0 and p["ry"] == 0.75 and p["l2"] == 0.5, "Gamepad: △ → L3, Sticks, L2 analog (%s)" % p)
        pg.evaluate("() => { [3, 15, 6, 10].forEach(i => window.__gpSet(i, 0)); window.__gpSet('a0', 0); window.__gpSet('a3', 0); }")
        pg.wait_for_timeout(200)
        t2 = time.time()
        pg.evaluate("() => window.__gpSet(16, 1)")
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.__gpSet(16, 0)")
        p, _t = br.warte_auf(lambda q: (q["b"] >> 10) & 1, t2)
        ok(p is not None, "PS allein (gehalten) geht hinaus")
        ok(not any(((q["b"] >> 9) & 1) and ((q["b"] >> 10) & 1) for q in br.seit(t0)), "Kombi PS + Options nie im Paket")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { window.__gpSet(9, 1); window.__gpSet(16, 1); }")
        ok(warte(lambda: SRC["src"] == "", 3.0), "nochmals 1 s -> aus")
        pg.evaluate("() => { window.__gpSet(9, 0); window.__gpSet(16, 0); }")
        ok((CFG["pan"], CFG["tilt"]) == p0, "Kopf still (auch mit Gamepad in der Controller-Ansicht)")
        ctx.close()

        print("5) PC-Browser: Tastatur, Verzögerung", flush=True)
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, http_credentials=cred)
        ctx.add_init_script("try{localStorage.setItem('mw-pad', JSON.stringify({ask:false, help:true}))}catch(e){}")
        pg = ctx.new_page()
        pg.goto(base + "/", wait_until="domcontentloaded")
        pg.wait_for_function("() => typeof window.pvOpen === 'function' && !!window.mwPs5", timeout=20000)
        pg.evaluate("() => window.pvOpen(true)")
        pg.wait_for_timeout(1500)
        pg.locator('#pv-bar button.pvb[data-id="ps5"]').click()
        ok(warte(lambda: SRC["src"] == "web", 3.0), "PC: an")
        pg.wait_for_timeout(300)
        lat = []
        for k_, pred in (("w", lambda q: q["ly"] == -1.0), ("k", lambda q: q["b"] & 1), ("ArrowRight", lambda q: q["rx"] == 1.0), ("z", lambda q: q["l2"] == 1.0)):
            drei = []                                          # the middle one of three: one stumble of a busy computer is not the delay
            for _i in range(3):
                t0 = time.time()
                pg.keyboard.down(k_)
                p, tt = br.warte_auf(pred, t0, 2.0)
                drei.append((tt - t0) * 1000 if tt else 9999)
                pg.keyboard.up(k_)
                br.warte_auf(lambda q: q["ly"] == 0 and q["b"] == 0 and q["rx"] == 0 and q["l2"] == 0, time.time(), 1.0)
            lat.append(sorted(drei)[1] if max(drei) < 2000 else 9999)     # a lost key still counts
        ok(all(x < 150 for x in lat), "Tastatur W / K / → / Z -> richtige Felder; Verzögerung Taste -> UDP %s ms" % [round(x) for x in lat])
        print("  Verzögerung Browser -> UDP (lokal, Playwright eingerechnet): min %.0f ms, max %.0f ms" % (min(lat), max(lat)), flush=True)
        pan0 = CFG["pan"]
        pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(300)
        ok(CFG["pan"] == pan0, "Pfeiltasten bewegen den Kopf nicht (gehen an die PS5)")
        # rate: holding a key = sign of life 10/s from the browser, 20/s to the bridge
        t0 = time.time(); pg.wait_for_timeout(1000); n_ = len(br.seit(t0))
        ok(14 <= n_ <= 40, "Lebenszeichen ~20 Pakete/s an die Brücke (%d)" % n_)

        print("7) Abbruch: Seite zu mit gedrückter Taste", flush=True)
        pg.keyboard.down("d")
        p, _t = br.warte_auf(lambda q: q["lx"] == 1.0, time.time() - 0.2)
        ok(p is not None, "D gedrückt -> lx 1")
        t_close = time.time()
        ctx.close()
        p, tt = br.warte_auf(lambda q: q["lx"] == 0.0 and q["b"] == 0, t_close, 2.0)
        ok(p is not None and 0.35 <= tt - t_close <= 0.8, "Ruhe-Paket nach %.0f ms (soll ~500)" % (((tt or t_close + 9) - t_close) * 1000))
        ok(warte(lambda: SRC["src"] == "", 5.0), "nach der Frist ohne Eingabe -> aus")
        ok((CFG["pan"], CFG["tilt"]) == p0, "Kopf die ganze Zeit still")
        b.close()


if __name__ == "__main__":
    sys.exit(main())
