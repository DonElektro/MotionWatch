#!/usr/bin/env python3
"""Test Blinksprache der beiden LEDs (MoveEye Teil 163a, 599c, 639zi, 639zzzzzzzl) – erfundene Uhr, erfundene Akku-Werte, erfundener PCA9685.

  Teil A (ohne Browser, die geladene Datei):
    1. Selbsttests blink_selftest / led_selftest / charge_led_selftest (Muster, Prioritäten, Nacht, Lade-LED, Antippen, Kanäle).
    2. Zeitachse einer Nacht (60 s in 10-ms-Schritten): Status-LED mit Aufnahme + kein Internet + Gäste, dann Folgen, dann Update,
       dann Alarm; nie mehr als 3 Blitze pro Sekunde, Alarm / Störung immer oben.
    3. Lade-LED (RGB): Akkubetrieb 72 % -> lädt -> voll -> Netz ohne Akku -> fast leer -> zu heiss, jeweils die richtige Farbe
       und das Muster; der Akku-Chip antwortet 30 s nicht -> rot / blau.
    4. Antippen: Taste «Alarm quittieren» ohne Alarm (ab Werk), mit Alarm quittiert sie nur; eigene Taste; Klatschen; QR-Karte;
       ohne RGB-Lade-LED zeigt die Status-LED; während einer Wanderung die Tour-Marke.
    5. Kanäle: Servos 0 / 1, Licht 2 / 3, Weitwinkel-IR 4, Status-LED 5-7, Lade-LED 8-10 – Konflikte gemeldet, Licht-Auswahl ohne 8-10.
  Teil B (--browser): MoveEye (Demo, eigener Datenordner) – Einstellungen → Bedienung & Anzeigen → «Status-LED» und «Lade-LED» (Unterabschnitte «Name ▸» aufgeklappt),
    Handy 390 px und PC 1280 px, keine JS-Fehler, keine waagrechte Bildlaufleiste, Knöpfe «Akkustand zeigen» / «Lade-LED testen»,
    5 Sprachen; Bilder nach --bilder.
  Teil C (Pi-Fenster mit Tkinter-Ersatz, nur Rauchtest): Abschnitt «Lade-LED» baut, Knöpfe da.

  python3 werkzeuge/led_blinksprache_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "blink-Test-7"


def ok(bed, text):
    print(("  ok      " if bed else "  FEHLER  ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def neueste_datei():
    d = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in os.path.basename(p)[16:-3].split("_")])
    return d[-1]


def laden(datei, name):
    ns = {"__name__": name, "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["save_settings"] = lambda *a, **k: None
    return ns


def rate(fn, t0, t1, dt=0.005):
    edges, prev, t = [], False, t0
    while t < t1:
        lit = fn(t)
        if lit and not prev:
            edges.append(t)
        prev, t = lit, t + dt
    best, j = 0, 0
    for i in range(len(edges)):
        while edges[i] - edges[j] >= 1.0:
            j += 1
        best = max(best, i - j + 1)
    return best


def teil_a_intern(datei, tmp):
    os.environ["MOTIONWATCH_HOME"] = tmp
    ns = laden(datei, "mw_blink_test")
    C, S, LED, CLED = ns["CFG"], ns["STATE"], ns["LED"], ns["CLED"]
    C.update(lang="de")
    for fn in ("blink_selftest", "led_selftest", "charge_led_selftest"):
        try:
            r = ns[fn]()
            ok(True, f"Selbsttest {fn}: {r}")
        except Exception as e:
            import traceback
            ok(False, f"Selbsttest {fn}: {type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}")
    # 2. a night on the status LED (fake clock)
    C.update(ns["LED_DEFAULTS"]); C.update(led_heartbeat=True, led_hb_min=1, led_night="dim")
    LED.update(alarm=False, fault_until=0.0, fault_t0=-1e9, flash_until=0.0, test_t0=-1e9, hb_next=None, hb_t=-1e9, ev={}, sig_t0={}, tap=None)
    F = ns["led_frame"]
    plan = [(0, 15, {"rec": True, "net": True, "guests": True}), (15, 30, {"follow": True, "rec": True}), (30, 45, {"update": True, "rec": True}),
            (45, 60, {"rec": True})]
    seen = {}
    lit_t = []
    for i in range(6000):
        t = 1000.0 + i * 0.01
        sig = next(s for a, b, s in plan if a <= i * 0.01 < b)
        if abs(i * 0.01 - 50.0) < 1e-6:
            LED.update(alarm=True, alarm_t=t)
        if abs(i * 0.01 - 40.0) < 1e-6:
            LED.update(fault_t0=t, fault_until=t + 2.1)
        if i == 1:
            LED["hb_next"] = 1020.0                          # a Blinki blink during «follow»
        f = F(t, "watch", False, False, sig)
        seen.setdefault(f["layer"], set()).add(f["col"])
        lit_t.append((t, f["col"] != "off" and f["br"] > 0.02, f["col"]))
        if 40.0 <= i * 0.01 < 42.0:
            assert f["layer"] == "fault", (i, f)
        if i * 0.01 >= 50.0:
            assert f["layer"] == "alarm", (i, f)
    ok({"rec", "net", "guests", "follow", "update", "fault", "alarm", "heartbeat"} <= set(seen), "Zeitachse: alle Ebenen gezeigt %s" % sorted(seen))
    ok(seen["guests"] == {"turquoise"} and seen["follow"] == {"orange"} and seen["update"] == {"violet"} and "yellow" in seen["net"] and "red" in seen["rec"],
       "Zeitachse: Farben türkis / orange / violett / gelb / rot")
    # flashes of one colour (a change of colour is no flash): the hints and the alarm
    def edges_max(c):
        on = [x[1] and x[2] == c for x in lit_t]
        ed = [i for i in range(1, len(on)) if on[i] and not on[i - 1]]
        best, j = 0, 0
        for k in range(len(ed)):
            while ed[k] - ed[j] >= 100:
                j += 1
            best = max(best, k - j + 1)
        return best
    r = max(edges_max(c) for c in ("red", "yellow", "turquoise", "orange", "violet", "green"))
    ok(r <= 3, f"Zeitachse: höchstens 3 Blitze pro Sekunde je Farbe ({r})")
    # 3. the RGB charge LED through its tick (STATE values, fake clock)
    C.update(ns["CLED_DEF"]); C.update(cled_on=True, ups_on=True, ups_shutdown_pct=8, cled_night="normal")
    CLED.update(mode="off", mode_t0=0.0, chip_seen=False, chip_lost=False, last_b=None, test_t0=-1e9, tap=None)
    ups = lambda **kw: dict({"on": True, "src": "ups", "model": "x12", "pct": 72, "on_battery": True, "charging": False, "full": False}, **kw)
    steps = [("Akkubetrieb 72 %", ups(), None, None, "level", "green"), ("lädt 45 %", ups(pct=45, on_battery=False, charging=True), None, None, "charging", "yellow"),
             ("Solar lädt", ups(pct=45, on_battery=False, charging=True), None, 4.0, "solar", "turquoise"),
             ("voll am Netz", ups(pct=100, on_battery=False, full=True), None, None, "full", "green"),
             ("fast leer 9 %", ups(pct=9), None, None, "shutdown", "red"), ("zu heiss", ups(pct=50), 55.0, None, "fault", "red")]
    t = 2000.0
    for name, b, env, sol, mode, col in steps:
        S["battery"] = b; S["env"] = {"t": env} if env is not None else None
        S["solar"] = {"ok": True, "w": sol} if sol is not None else {"on": False}
        fr = ns["cled_tick"](t)
        ok(S["cled"]["mode"] == mode and fr["col"] == col, f"Lade-LED {name}: {mode} {col} ({S['cled']['mode']} {fr['col']})")
        t += 100.0
    S["env"] = None; S["solar"] = {"on": False}
    S["battery"] = {"on": False}
    ns["cled_tick"](t); ns["cled_tick"](t + 31.0)
    ok(S["cled"]["mode"] == "fault" and S["cled"]["why"] == "chip", "Lade-LED: Akku-Chip antwortet 30 s nicht -> Fehler (%s)" % S["cled"]["mode"])
    CLED.update(chip_seen=False, chip_lost=False)
    ns["cled_tick"](t + 40.0)
    ok(S["cled"]["mode"] == "mains" and S["cled"]["col"] == "blue", "Lade-LED: Netz ohne Akku blau (%s)" % S["cled"]["mode"])
    # 4. «show the battery level»: the button «Acknowledge alarm» (factory), the tour mark has priority during a hike
    S["battery"] = ups(pct=64); LED.update(alarm=False, tap=None); CLED.update(tap=None, hw="none")
    C.update(btn_allow_ack=True, btn_allow_siren=True, cled_tap_ack=True)
    ok(ns["LED_DEFAULTS"]["cled_tap_ack"] is True and ns["LED_DEFAULTS"]["cled_tap_gpio"] == "", "ab Werk: «Alarm quittieren» zeigt den Akku, eigene Taste aus")
    ns["led_button_event"]("ack", "short", "GPIO 26")
    ok(LED.get("tap") and LED["tap"]["n"] == 4 and LED["tap"]["col"] == "green", "Taste ohne Alarm: Status-LED 4 Blitze grün (%s)" % LED.get("tap"))
    LED.update(tap=None, alarm=True, alarm_t=0.0)
    ns["led_button_event"]("ack", "short", "GPIO 26")
    ok(not LED.get("tap") and not LED["alarm"], "Taste mit Alarm: nur quittiert, kein Akkustand")
    keep_wd = ns["WD_HOOK"]["on"]; ns["WD_HOOK"]["on"] = True
    ns["wandern_marke"] = lambda *a, **k: (True, "", 1)
    ns["led_button_event"]("ack", "short", "GPIO 26")
    ok(not LED.get("tap"), "während einer Wanderung: Tour-Marke statt Akkustand")
    ns["WD_HOOK"]["on"] = keep_wd
    CLED["hw"] = "pca"; C["cled_on"] = True
    ns["led_button_event"]("ack", "short", "GPIO 26")
    ok(CLED.get("tap") and not LED.get("tap"), "mit RGB-Lade-LED: die Lade-LED blitzt")
    ok("protect" not in str([p for p in LED["presses"] if p.get("what", "").find("🔋") >= 0]), "«Schutz» zeigt nie den Akku")
    txt = ns["cled_inputs_text"]("de")
    ok(txt.startswith("Akkustand zeigen auf: Taste «Alarm quittieren» (ohne Alarm)") and "QR-Karte" in txt, "Menü-Zeile: " + txt)
    # 5. channels
    C.update(pca_pan_ch=0, pca_tilt_ch=1, light_white_out="pca:2", light_ir_out="pca:3", light_ir_wide=True, led_on=True, cled_on=True,
             led_ch_r=5, led_ch_g=6, led_ch_b=7, cled_ch_r=8, cled_ch_g=9, cled_ch_b=10)
    ok(ns["cled_channel_conflict"]() is None and ns["led_channel_conflict"]() is None, "Kanäle 0-10 ohne Konflikt")
    C["cled_ch_b"] = 7
    ok(ns["cled_channel_conflict"]() == 7 and ns["led_channel_conflict"]() == 7, "Lade-LED auf Kanal 7 der Status-LED: Konflikt gemeldet")
    C["cled_ch_b"] = 10
    ok(not [x for x in ns["light_out_pairs"]("ir") if x[0] in ("pca:8", "pca:9", "pca:10", "pca:5")], "Licht-Auswahl ohne die LED-Kanäle")
    # 6. languages of the new menu lines
    for L, w in (("fr", "LED de charge RVB"), ("it", "LED di carica RGB"), ("rm", "LED da chargiar RGB"), ("de", "RGB-Lade-LED")):
        ok(ns["tr"]("RGB charge LED (PCA9685 channels 8 / 9 / 10)", L).startswith(w), f"{L}: «{w}»")


def frei_port():
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0))
        return sk.getsockname()[1]


def teil_b(datei, tmp, bilder):
    print("B) Einstellungen im Browser (Handy 390 px, PC)", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "news_popup": False,
          "theme": "dark", "detection_on": False, "track_person": False, "track_motion": False, "patrol": False, "ui_simple": False,
          "cled_on": True, "btn_on": True}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    port = frei_port()
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PW], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % port
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    auth = {"Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()}

    def api(path, data=None):
        r = urllib.request.Request(base + path, data=json.dumps(data).encode() if data is not None else None,
                                   headers=dict(auth, **{"Content-Type": "application/json"}))
        with op.open(r, timeout=60) as x:
            return json.loads(x.read())
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        time.sleep(2)
        j = api("/api/cled?lang=de")
        ok(j.get("ok") and j["label"].startswith("RGB-Lade-LED") and j["inputs"].startswith("Akkustand zeigen auf"), "API /api/cled: " + j.get("label", ""))
        j = api("/api/cled", {"action": "show", "lang": "de"})
        ok(j.get("ok"), "API: Akkustand zeigen")
        j = api("/api/cled", {"action": "test", "lang": "de"})
        ok(j.get("ok") and j["cled"].get("layer") in ("test", "dark", "level", "mains", "off"), "API: Lade-LED testen (%s)" % j["cled"].get("layer"))
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for tag, vp, mob in (("pc", {"width": 1280, "height": 900}, False), ("handy", {"width": 390, "height": 844}, True)):
                ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                     http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                pg = ctx.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                for sec, box, bild in (("Charge LED", "#cledpanel", "lade_led"), ("Status LED", "#ledpanel", "status_led")):
                    pg.goto(base + "/settings?open=" + urllib.parse.quote("sec:" + sec), wait_until="domcontentloaded")
                    pg.wait_for_timeout(2500)
                    pg.evaluate("() => { ['g2-ov', 'g2-spot', 'g2-bub', 'gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }")
                    try:
                        pg.wait_for_function("""s => { const v = document.querySelector('[data-view="sec:' + s + '"]');
                            if (v) for (let e = v; e; e = e.parentElement) if (e.tagName === 'DETAILS' && !e.open) e.open = true;
                            const b = document.querySelector('%s'); return !!(b && b.getClientRects().length); }""" % box,
                                             arg=sec, timeout=45000, polling=700)
                        pg.wait_for_function("b => { const e = document.querySelector(b + ' .cledtxt, ' + b + ' .ledtxt'); return !!(e && e.textContent.length > 3); }",
                                             arg=box, timeout=30000, polling=300)
                        pg.wait_for_timeout(800)
                        txt = pg.locator(box).inner_text()
                        if sec == "Charge LED":
                            ok("RGB-Lade-LED" in txt and "Akkustand zeigen" in txt and "Lade-LED testen" in txt, f"{tag}: Lade-LED-Karte «{txt.splitlines()[0]}»")
                            pg.locator(box + " .cledshow").click()
                            pg.wait_for_timeout(300)
                        else:
                            ok("LED" in txt and "LED testen" in txt, f"{tag}: Status-LED-Karte")
                        v = pg.locator('[data-view="sec:%s"]' % sec)
                        v.scroll_into_view_if_needed()
                        pg.wait_for_timeout(400)
                        for k in range(3):                       # the sheet scrolled to its start, then one and two screens down
                            pg.evaluate("""([s, k]) => { const v = document.querySelector('[data-view="sec:' + s + '"]');
                                for (let e = v; e; e = e.parentElement) if (e.scrollHeight > e.clientHeight + 4 && getComputedStyle(e).overflowY !== 'visible') {
                                  e.scrollTop = k * e.clientHeight * 0.85; break; } }""", [sec, k])
                            pg.wait_for_timeout(300)
                            pg.screenshot(path=os.path.join(bilder, f"{bild}_{tag}_{k + 1}.png"))
                        # Menü-Umbau 06.12.2026 (Entscheid D): lange Karten in Unterabschnitte «Name ▸» geteilt (Farben, Signale, Kanäle) - wie
                        # ein Tippen aufklappen, dann müssen die Zeilen sichtbar dastehen (inner_text liest nur Sichtbares)
                        # moveeye-9: jeder Unterabschnitt ist eine eigene Seite – antippen, lesen, was dort sichtbar steht, «‹ Zurück»
                        v.screenshot(path=os.path.join(bilder, f"{bild}_{tag}.png"))
                        sub = '[data-view="sec:%s"] details.msub' % sec
                        nsub, body = pg.locator(sub).count(), v.inner_text()
                        for n in range(nsub):
                            sm = pg.locator(sub).nth(n).locator(":scope > summary")
                            sm.scroll_into_view_if_needed(); sm.click(); pg.wait_for_timeout(400)
                            pg.screenshot(path=os.path.join(bilder, f"{bild}_{tag}_u{n + 1}.png"))
                            body += "\n" + v.inner_text()
                            pg.click("#ms-back"); pg.wait_for_timeout(400)
                        ok(pg.locator(sub).count() == nsub and pg.locator(sub).first.locator(":scope > summary").is_visible(), f"{tag}: {sec}: «‹ Zurück» führt wieder zur Karte")
                        ok(nsub >= 2, f"{tag}: {sec} in Unterabschnitten «Name ▸» ({nsub})")
                        if sec == "Status LED":
                            ok("«Ich sehe dich»" in body and "Update läuft" in body and "Farbe «Gäste erwartet»" in body, f"{tag}: neue Zeilen der Status-LED")
                            ok(pg.evaluate("""() => [...document.querySelectorAll('select')].some(s => [...s.options].some(o => o.value === 'important'))"""),
                               f"{tag}: Nachts «nur Wichtiges» wählbar")
                        else:
                            ok("Akkustand zeigen auf: eigene Taste (GPIO)" in body and "Akkustand zeigen auf: Klatschen" in body and "Grün über (%)" in body,
                               f"{tag}: Zeilen der Lade-LED")
                    except Exception as ex:
                        ok(False, f"{tag}: Abschnitt {sec} fehlt ({str(ex)[:200]})")
                if mob:
                    wsc = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(wsc <= 392, "keine waagrechte Bildlaufleiste bei 390 px (%d)" % wsc)
                    for L, word in (("fr", "LED de charge RVB"), ("it", "LED di carica RGB"), ("rm", "LED da chargiar RGB"), ("en", "RGB charge LED")):
                        pg.evaluate("async l => { try { localStorage.setItem('mw-lang', l); } catch (e) {} await fetch('/api/ui', {method: 'POST', "
                                    "headers: {'Content-Type': 'application/json'}, body: JSON.stringify({set: {'mw-lang': l}})}); }", L)
                        pg.goto(base + "/settings?open=" + urllib.parse.quote("sec:Charge LED"), wait_until="domcontentloaded")
                        try:
                            pg.wait_for_function("w => document.body.textContent.includes(w)", arg=word, timeout=30000)
                            ok(True, "%s: «%s»" % (L, word))
                        except Exception:
                            ok(False, "%s: «%s» fehlt" % (L, word))
                    pg.evaluate("async () => { try { localStorage.setItem('mw-lang', 'de'); } catch (e) {} await fetch('/api/ui', {method: 'POST', "
                                "headers: {'Content-Type': 'application/json'}, body: JSON.stringify({set: {'mw-lang': 'de'}})}); }")
                ok(not errs, "%s: keine JS-Fehler %s" % (tag, errs[:3]))
                ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()


TK_TEXTE = []


def tk_ersatz():
    import types

    class W:
        def __init__(self, *a, **k):
            if "text" in k:
                TK_TEXTE.append(str(k["text"]))
            self._d = {}

        def __getattr__(self, n):
            if n.startswith("__"):
                raise AttributeError(n)
            w = W()
            self.__dict__[n] = w
            return w

        def __getitem__(self, k):
            return self._d.get(k, W())

        def __setitem__(self, k, v):
            self._d[k] = v

        def __call__(self, *a, **k):
            if "text" in k:
                TK_TEXTE.append(str(k["text"]))
            return W()

        def __iter__(self):
            return iter(())

        def __bool__(self):
            return True

    def mod(name):
        m = types.ModuleType(name)
        m.__getattr__ = lambda n: W
        return m
    for n in ("tkinter", "tkinter.ttk", "tkinter.messagebox", "tkinter.simpledialog", "tkinter.font", "tkinter.filedialog", "PIL", "PIL.Image", "PIL.ImageTk"):
        sys.modules[n] = mod(n)
    for a, b in (("tkinter", "ttk"), ("tkinter", "messagebox"), ("tkinter", "simpledialog"), ("PIL", "Image"), ("PIL", "ImageTk")):
        setattr(sys.modules[a], b, sys.modules[a + "." + b])
    return W


def teil_c_intern(datei, tmp):
    W = tk_ersatz()
    os.environ["MOTIONWATCH_HOME"] = tmp
    ns = laden(datei, "mw_blink_tk")
    ns["CFG"].update(lang="de", cled_on=True)
    app = W()
    ns["_cled_tk_panel"](app, W())
    ok("🔋 Akkustand zeigen" in TK_TEXTE and "💡 Lade-LED testen" in TK_TEXTE, "Fenster: Knöpfe «Akkustand zeigen» / «Lade-LED testen»")
    ok(any(t.startswith("RGB-Lade-LED") for t in TK_TEXTE) and any(t.startswith("Akkustand zeigen auf") for t in TK_TEXTE), "Fenster: Zustand und Eingänge")
    ok(any("Charge LED" in g[2] and g[2].index("Charge LED") == g[2].index("Status LED") + 1 for g in ns["TK_GROUPS"] if g[0] == "lightsound"),
       "Fenster: «Lade-LED» gleich nach «Status-LED & Tasten» in Licht & Ton")


def unterlauf(flag, datei, tmp, titel):
    print(titel, flush=True)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--datei", datei, flag, tmp], capture_output=True, text=True, timeout=900)
    out = r.stdout + r.stderr
    for line in out.splitlines():
        if line.startswith("  "):
            print(line)
    ok(r.returncode == 0 and "  ok" in out, titel + " lief durch" + ("" if r.returncode == 0 else ":\n" + out[-2500:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default="/tmp/led_blinksprache_bilder")
    ap.add_argument("--intern-a", default="")
    ap.add_argument("--intern-c", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    if a.intern_a or a.intern_c:
        try:
            (teil_a_intern if a.intern_a else teil_c_intern)(datei, a.intern_a or a.intern_c)
        except Exception as e:
            import traceback
            ok(False, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-2000:]}")
        sys.exit(1 if FEHLER else 0)
    with tempfile.TemporaryDirectory(prefix="mw_blink_") as tmp:
        for d in ("a", "b", "c"):
            os.makedirs(os.path.join(tmp, d))
        unterlauf("--intern-a", datei, os.path.join(tmp, "a"), "A) Blinksprache, Lade-LED, Antippen, Kanäle (erfundene Uhr)")
        unterlauf("--intern-c", datei, os.path.join(tmp, "c"), "C) Pi-Fenster (Tkinter-Ersatz, nur Rauchtest)")
        if a.browser:
            teil_b(datei, os.path.join(tmp, "b"), a.bilder)
    print("\n" + ("FEHLER: %d" % len(FEHLER) if FEHLER else "alles ok"))
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
