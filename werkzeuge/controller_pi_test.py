#!/usr/bin/env python3
"""Test «🎮 Game-Controller direkt am Pi» (MoveEye Teil 639zzzzzzzzx) – an der gebauten Datei, in einem eigenen Temp-Datenordner.

Ohne echten Controller: ein nachgestelltes evdev-Gerät (FIFO statt /dev/input/eventN, dieselben struct-input_event-Bytes, ein
nachgemachter /sys-Ordner mit Akku), der echte Lese-Faden (padpi_start) liest es.

  1. Selbsttest des Teils (Belegung, nie Schutz, Vorrang, Not-Halt, Texte, Anleitung).
  2. Lese-Faden mit dem nachgestellten Gerät: verbunden + Akku, ✕ = Licht, □ = Foto, R2 = Video, △ = Folgen, L2 = Patrouille,
     L3 = Mitte, Stick = Kopf (Vorrang: MANUAL), Lichtleiste ohne Rechte -> Hinweis; alle Tasten bei Schutz an / aus -> Schutz unverändert;
     Transportmodus / Not-Halt (servo_blocked) -> der Kopf bleibt; Gerät weg -> nicht verbunden.
  3. Belegung frei: Foto auf ✕, alte Aktion verliert die Taste, Zurück auf Standard.
  4. /api/padpi über den echten Web-Server: GET, POST map / reset / speed / on, ungültig 400, «arm» 400, Familie 403, ohne Anmeldung 401.
  5. Koppeln mit nachgemachtem bluetoothctl: gefunden, gekoppelt, vertraut, verbunden; die Adresse nie im Protokoll / in der Antwort;
     Entkoppeln entfernt ihn.
  6. Web-Skript (node --check), Karte in «Bedienung & Anzeigen», Fenster-Teil, 5 Sprachen.
  7. «🎮 An PS5 durchreichen» (Teil 639zzzzzzzzxp): Selbsttest; mit dem echten Lese-Faden PS + Options 1 s halten -> an (UDP-Pakete
     an einen lokalen Empfänger auf 127.0.0.1: Format, Bitfeld, steigende Nummer, ~20/s, Stick sofort, Kopf still, Kombi nie im
     Paket, Nummer ab Zeit in ms), nochmals -> aus; ohne «ps5» bleibt es aus; Simulator weg -> aus; Schlüssel nie in /api/padpi oder im Protokoll.

  python3 werkzeuge/controller_pi_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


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
        time.sleep(0.05)
    return cond()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    home = tempfile.mkdtemp(prefix="mw_padpi_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_padpi_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, PADPI = ns["CFG"], ns["PADPI"]
        logs = []
        base_log = ns["log_event"]
        ns["log_event"] = lambda kind, txt, *x, **k: (logs.append(str(txt)), base_log(kind, txt, *x, **k))[1]
        ns["save_settings"] = lambda *x, **k: None
        ns["save_settings_flush"] = lambda *x, **k: None

        print("1) Selbsttest des Teils", flush=True)
        try:
            r = ns["padpi_selftest"]()
        except Exception as e:
            r = "FEHLER %s: %s" % (type(e).__name__, e)
        ok(r == "ok", "padpi_selftest: " + str(r))
        try:
            r = ns["ps5pad_selftest"]()
        except Exception as e:
            r = "FEHLER %s: %s" % (type(e).__name__, e)
        ok(r == "ok", "ps5pad_selftest: " + str(r))

        print("2) Lese-Faden mit nachgestelltem Gerät", flush=True)
        if not hasattr(os, "openpty") or ns.get("_pfc") is None:
            print("  (kein Linux – übersprungen)")
        else:
            import tty
            wfd, sfd = os.openpty()                            # master = «the controller», slave = /dev/input/eventN
            tty.setraw(sfd)
            fifo = os.ttyname(sfd)
            sysd = os.path.join(home, "input99")
            bat = os.path.join(sysd, "device", "power_supply", "ps-controller-battery-test")
            os.makedirs(bat)
            open(os.path.join(bat, "capacity"), "w").write("77\n")
            open(os.path.join(bat, "status"), "w").write("Discharging\n")
            ns["padpi_find"] = lambda base="": (fifo, "DualSense Wireless Controller", sysd)
            photos, recs = [], []
            ns["quick_photo"] = lambda fr: (photos.append(1), "photo_test.jpg")[1]
            ns["quick_rec"] = lambda: (recs.append(1), len(recs) % 2 == 1)[1]
            ns["servo_blocked"] = lambda: ""
            ns["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))

            class W:
                frame_out = None
            ns["WATCH_REF"]["w"] = W()
            CFG.update(armed=False, sim_on=False, light_white="off", light_ir="auto", patrol=False, track_person=False, track_motion=False,
                       pan=30.0, tilt=50.0, padpi_on=True, padpi_map="", padpi_led=True, padpi_rumble=True)
            ns["rest_tick"]()                                  # the second tick starts the reader
            ok(PADPI["thread"] is not None, "rest_tick startet den Lese-Faden")
            ok(warte(lambda: PADPI["fd"] is not None), "Gerät geöffnet")
            ev = lambda t, c, v: struct.pack(ns["PADPI_EV_FMT"], 0, 0, t, c, v)
            K, A = ns["EV_KEY"], ns["EV_ABS"]

            def press(code):
                os.write(wfd, ev(K, code, 1) + ev(0, 0, 0) + ev(K, code, 0) + ev(0, 0, 0))
                time.sleep(0.15)
            st = ns["padpi_state"]("de")
            ok(st["connected"] and "77 %" in st["line"] and "Verbunden" in st["line"], "verbunden + Akku: " + st["line"])
            ok(warte(lambda: any("Lichtleiste" in n for n in ns["padpi_state"]("de")["notes"])), "Lichtleiste ohne Rechte -> Hinweis")
            ok(any("Game controller connected" in x for x in logs), "Protokoll: verbunden")
            ok(ns["KXP"]["kind"] == "ps" and st["kanex"]["active"] is False and st["kanex"]["other"] is False, "PS5-Controller: die bisherige Belegung gilt (639zzzzzzzzxu)")
            press(0x130); ok(warte(lambda: CFG["light_white"] == "on"), "✕ -> Licht weiss an")
            press(0x130); ok(warte(lambda: CFG["light_white"] == "off"), "✕ -> Licht weiss aus")
            press(0x131); ok(warte(lambda: CFG["light_ir"] == "on"), "◯ -> Infrarot an")
            press(0x131); ok(warte(lambda: CFG["light_ir"] == "auto"), "◯ -> Infrarot zurück auf «auto»")
            press(0x134); ok(warte(lambda: len(photos) == 1), "□ -> Foto")
            press(0x139); ok(warte(lambda: len(recs) == 1), "R2 -> Video Start")
            press(0x139); ok(warte(lambda: len(recs) == 2), "R2 -> Video Stopp")
            press(0x133); ok(warte(lambda: CFG["track_person"] and CFG["track_motion"]), "△ -> Folgen an")
            press(0x138); ok(warte(lambda: CFG["patrol"] is True), "L2 -> Patrouille an")
            press(0x138); ok(warte(lambda: CFG["patrol"] is False), "L2 -> Patrouille aus")
            press(0x13d); ok(warte(lambda: CFG["pan"] == 50.0 and CFG["tilt"] == 50.0), "L3 -> Kopf zur Mitte")
            ns["MANUAL"]["until"] = 0.0
            os.write(wfd, ev(A, ns["ABS_X"], 0) + ev(0, 0, 0))
            ok(warte(lambda: CFG["pan"] < 49.0) and ns["manual_active"](), "Stick links -> Kopf dreht, Automatik pausiert (Vorrang)")
            os.write(wfd, ev(A, ns["ABS_X"], 128) + ev(0, 0, 0))
            ok(warte(lambda: PADPI["stick_on"] is False), "Stick los -> Kopf hält")
            os.write(wfd, ev(A, ns["ABS_HAT0X"], 1) + ev(0, 0, 0))
            p0 = CFG["pan"]
            ok(warte(lambda: CFG["pan"] > p0 + 5), "✚ → gehalten -> Kopf in Schritten weiter")
            os.write(wfd, ev(A, ns["ABS_HAT0X"], 0) + ev(0, 0, 0)); time.sleep(0.3)
            # never the protection: every button, protection off and on
            for armed in (False, True):
                CFG["armed"] = armed
                for code in list(ns["PADPI_KEYS"]):
                    os.write(wfd, ev(K, code, 1) + ev(0, 0, 0) + ev(K, code, 0) + ev(0, 0, 0))
                time.sleep(0.6)
                ok(CFG["armed"] is armed, "alle Tasten bei Schutz %s -> Schutz unverändert" % ("an" if armed else "aus"))
            CFG["armed"] = False
            # limits: transport mode / emergency stop
            ns["servo_blocked"] = lambda: "transport"
            p1, t1 = CFG["pan"], CFG["tilt"]
            os.write(wfd, ev(A, ns["ABS_X"], 255) + ev(0, 0, 0)); time.sleep(0.5)
            press(0x13d)
            ok((CFG["pan"], CFG["tilt"]) == (p1, t1), "Transportmodus: Stick und L3 bewegen den Kopf nicht")
            os.write(wfd, ev(A, ns["ABS_X"], 128) + ev(0, 0, 0)); time.sleep(0.3)
            ns["servo_blocked"] = lambda: ""
            CFG["pan"] = 60.0; CFG["pan"] = min(100.0, CFG["pan"])
            os.write(wfd, ev(A, ns["ABS_X"], 255) + ev(0, 0, 0))
            time.sleep(1.2)
            os.write(wfd, ev(A, ns["ABS_X"], 128) + ev(0, 0, 0)); time.sleep(0.3)
            ok(0.0 <= CFG["pan"] <= 100.0, "Grenzen: pan bleibt 0..100 (%.1f)" % CFG["pan"])
            # 7a) PS5: the real reader, PS + Options held 1 s
            import socket
            PS5 = ns["PS5PAD"]
            rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); rx.bind(("127.0.0.1", 0)); rx.settimeout(0.3)
            KEY = "feedc0de12345678"
            SIMd = ns["SIM"]
            CFG.update(sim_on=True, sim_url="http://127.0.0.1:8765")
            alive = {"run": True}

            def sim_alive():                                    # stands in for SimLink.tick: good answers 10 x per second
                while alive["run"]:
                    SIMd.update(ok=True, t=time.time())
                    if alive.get("ps5"):
                        for h in ns["SIM_REPLY_HOOKS"]:
                            h({"ps5": alive["ps5"]})
                    time.sleep(0.1)
            import threading
            threading.Thread(target=sim_alive, daemon=True).start()

            def combo():
                os.write(wfd, ev(K, 0x13c, 1) + ev(K, 0x13b, 1) + ev(0, 0, 0)); time.sleep(1.3)
                os.write(wfd, ev(K, 0x13c, 0) + ev(K, 0x13b, 0) + ev(0, 0, 0)); time.sleep(0.2)

            def drain():                                        # what is waiting now (never blocks: packets come 20/s)
                out = []
                rx.setblocking(False)
                try:
                    while True:
                        out.append(json.loads(rx.recv(600)))
                except (BlockingIOError, socket.timeout):
                    pass
                finally:
                    rx.settimeout(0.3)
                return out
            alive["ps5"] = None
            for h in ns["SIM_REPLY_HOOKS"]:
                h({})
            combo()
            ok(PS5["on"] is False and ns["padpi_state"]("de")["ps5"]["state"] == "na", "ohne «ps5»: Kombi lässt es aus, «nicht verfügbar»")
            ok(any("PS5 bridge off" in x for x in logs) and ns["padpi_state"]("de")["msg"] == "PS5-Brücke aus", "Meldung «PS5-Brücke aus»")
            alive["ps5"] = {"an": True, "bereit": True, "port": rx.getsockname()[1], "k": KEY, "fenster": True, "fps": 9.8}
            time.sleep(0.3)
            CFG.update(light_white="off")
            p0 = (CFG["pan"], CFG["tilt"])
            t_on = int(time.time() * 1000)
            combo()
            ok(PS5["on"] is True, "PS + Options 1 s -> an")
            first = drain()
            ok(bool(first) and t_on <= first[0]["n"] <= t_on + 5000, "Nummer beginnt bei der Zeit in ms (%s / %s)" % (first and first[0]["n"], t_on))
            t0 = time.time(); time.sleep(1.0); pk = drain(); dt = time.time() - t0
            ok(12 <= len(pk) / dt <= 40, "ohne Änderung ~20 Pakete/s (%.1f/s)" % (len(pk) / dt))
            ok(all(p.get("v") == 1 and p.get("k") == KEY and set(p) == {"v", "k", "n", "lx", "ly", "rx", "ry", "l2", "r2", "b"} for p in pk),
               "Paket-Format (v, k, n, Sticks, L2/R2, b)")
            ok(all(pk[i]["n"] < pk[i + 1]["n"] for i in range(len(pk) - 1)), "laufende Nummer steigt")
            ok(all(p["b"] == 0 for p in pk), "Kombi geht nicht hinaus (b = 0)")
            st5 = ns["padpi_state"]("de")["ps5"]
            ok(st5["state"] == "on" and "Pakete/s" in st5["line"] and st5["pps"] > 10, "Anzeige: " + st5["line"])
            t1 = time.time()
            os.write(wfd, ev(A, ns["ABS_RX"], 0) + ev(K, 0x133, 1) + ev(A, ns["ABS_HAT0X"], 1) + ev(A, 0x02, 255) + ev(0, 0, 0))
            got = None
            while time.time() - t1 < 1.0 and got is None:
                try:
                    q = json.loads(rx.recv(600))
                    if q["rx"] < -0.9:
                        got = q, time.time() - t1
                except socket.timeout:
                    break
            ok(got is not None and got[1] < 0.1, "Änderung kommt sofort (%.0f ms)" % ((got[1] if got else 9) * 1000))
            ok(got is not None and got[0]["b"] == (1 << 3) | (1 << 15) and got[0]["l2"] == 1.0,
               "Bitfeld △ + → und L2 analog: %s" % (got and got[0]))
            os.write(wfd, ev(K, 0x130, 1) + ev(K, 0x13d, 1) + ev(A, ns["ABS_X"], 0) + ev(0, 0, 0)); time.sleep(0.5)
            ok(CFG["light_white"] == "off" and (CFG["pan"], CFG["tilt"]) == p0 and not CFG["track_person"] is None, "an: keine MoveEye-Aktion, Kopf still")
            os.write(wfd, ev(K, 0x130, 0) + ev(K, 0x13d, 0) + ev(K, 0x133, 0) + ev(A, ns["ABS_X"], 128) + ev(A, ns["ABS_RX"], 128) +
                     ev(A, ns["ABS_HAT0X"], 0) + ev(A, 0x02, 0) + ev(0, 0, 0))
            t2 = time.time(); drain()
            for i in range(60):                                 # stick wiggles fast: at most 125/s
                os.write(wfd, ev(A, ns["ABS_RY"], 60 + (i % 2) * 120) + ev(0, 0, 0)); time.sleep(0.003)
            burst = drain(); dtb = time.time() - t2
            ok(len(burst) / dtb <= 130, "höchstens 125 Pakete/s (%.0f/s)" % (len(burst) / dtb))
            os.write(wfd, ev(A, ns["ABS_RY"], 128) + ev(0, 0, 0))
            ok(KEY not in json.dumps(ns["padpi_state"]("de")) and not any(KEY in x for x in logs), "Schlüssel nie im Zustand / Protokoll")
            combo()
            ok(PS5["on"] is False, "nochmals 1 s -> aus")
            drain()
            os.write(wfd, ev(K, 0x130, 1) + ev(0, 0, 0) + ev(K, 0x130, 0) + ev(0, 0, 0))
            ok(warte(lambda: CFG["light_white"] == "on"), "aus: ✕ ist wieder Licht")
            n_alt = PS5["n"]
            combo(); ok(PS5["on"] is True, "wieder an")
            again = drain()
            ok(bool(again) and again[0]["n"] > n_alt and again[0]["n"] >= int(time.time() * 1000) - 3000,
               "wieder an: Nummer neu ab Zeit in ms, grösser als vorher")
            alive["run"] = False; SIMd["ok"] = False
            ok(warte(lambda: PS5["on"] is False, 2.0), "Simulator weg -> selbst aus")
            CFG["sim_on"] = False
            rx.close()
            os.close(sfd)
            os.close(wfd)                                      # the controller is gone: the reader gets EIO
            ok(warte(lambda: PADPI["fd"] is None, 4.0), "Gerät weg -> nicht verbunden")
            ok(any("Game controller disconnected" in x for x in logs), "Protokoll: getrennt")
            ns["padpi_find"] = lambda base="": None             # the reader looks every 3 s - no controller any more
            CFG["padpi_on"] = False

        print("3) Belegung frei", flush=True)
        CFG["padpi_map"] = ""
        ok(ns["padpi_set_map"]("photo", "a") == (True, ""), "Foto auf ✕")
        m = ns["padpi_map"]()
        ok(m["photo"] == "a" and m["light"] == "", "Licht verliert ✕")
        ok(ns["padpi_action_of"]("a") == "photo" and ns["padpi_action_of"]("x") == "", "✕ = Foto, □ = nichts")
        ok(ns["padpi_set_map"]("stick", "right")[0] and ns["padpi_map"]()["stick"] == "right", "Kopf auf rechten Stick")
        ok(ns["padpi_set_map"]("patrol", "ps")[0] and ns["padpi_map"]()["patrol"] == "ps", "Patrouille auf PS")
        ok(ns["padpi_reset_map"]()[0] and ns["padpi_map"]() == ns["PADPI_DEFAULT_MAP"], "Zurück auf Standard")

        print("4) /api/padpi", flush=True)
        CFG.update(armed=False, lang="de", https_extra=False)
        ns["GAMESRV"]["port"] = 1
        assert ns["web_pw_set"]("Admin-Pass-123")[0]
        okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        assert okk, err
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        HA, HF = basic("admin", "Admin-Pass-123"), basic("Anna", "anna-pass-1")
        g = c.get("/api/padpi?lang=de", headers=HA)
        j = g.get_json() or {}
        ok(g.status_code == 200 and j.get("map") == ns["PADPI_DEFAULT_MAP"] and j.get("standard"), "GET: Standard-Belegung")
        ok(j.get("t", {}).get("Pair controller") == "Controller koppeln" and "PS + Create" in j["t"].get("pad-guide", ""), "Texte deutsch")
        p = c.post("/api/padpi", json={"action": "map", "act": "video", "btn": "r1"}, headers=HA)
        ok(p.status_code == 200 and (p.get_json() or {}).get("map", {}).get("video") == "r1", "POST map: Video auf R1")
        p = c.post("/api/padpi", json={"action": "map", "act": "arm", "btn": "start"}, headers=HA)
        ok(p.status_code == 400, "POST map «arm»: 400")
        p = c.post("/api/padpi", json={"action": "arm"}, headers=HA)
        ok(p.status_code == 400 and CFG["armed"] is False, "POST «arm»: 400, Schutz bleibt aus")
        p = c.post("/api/padpi", json={"action": "speed", "speed": "fast"}, headers=HA)
        ok(p.status_code == 200 and CFG["padpi_speed"] == 70.0, "Tempo schnell")
        p = c.post("/api/padpi", json={"action": "speed", "speed": "warp"}, headers=HA)
        ok(p.status_code == 400, "Tempo ungültig: 400")
        p = c.post("/api/padpi", json={"action": "rumble", "on": False}, headers=HA)
        ok(p.status_code == 200 and CFG["padpi_rumble"] is False, "Vibration aus")
        p = c.post("/api/padpi", json={"action": "reset"}, headers=HA)
        ok(p.status_code == 200 and (p.get_json() or {}).get("standard"), "Zurück auf Standard")
        ok(c.get("/api/padpi", headers=HF).status_code == 403 and c.post("/api/padpi", json={"action": "reset"}, headers=HF).status_code == 403,
           "Familie: 403")
        ok(c.get("/api/padpi").status_code == 401, "ohne Anmeldung: 401")
        jf = (c.get("/api/padpi?lang=fr", headers=HA).get_json() or {}).get("t", {})
        CFG.update(sim_on=True); ns["SIM"].update(ok=True, t=time.time())
        for h in ns["SIM_REPLY_HOOKS"]:
            h({"ps5": {"an": True, "bereit": True, "port": 8771, "k": "0badc0de0badc0de"}})
        g5 = c.get("/api/padpi?lang=de", headers=HA)
        j5 = g5.get_json() or {}
        ok("0badc0de0badc0de" not in g5.get_data(as_text=True) and (j5.get("ps5") or {}).get("state") == "off",
           "PS5: Zustand «aus» in /api/padpi, Schlüssel nicht in der Antwort")
        ok("1 s" in (j5.get("ps5") or {}).get("help", ""), "PS5: Hilfe zur Kombi")
        for h in ns["SIM_REPLY_HOOKS"]:
            h({})
        ok(((c.get("/api/padpi?lang=it", headers=HA).get_json() or {}).get("ps5") or {}).get("line") == "Inoltro alla PS5: non disponibile",
           "PS5: ohne «ps5» nicht verfügbar (it)")
        CFG.update(sim_on=False)
        ok(jf.get("Pair controller") == "Coupler la manette", "Texte französisch")

        print("5) Koppeln (nachgemachtes bluetoothctl)", flush=True)
        MAC = "AA:BB:CC:11:22:33"
        dev = {"mac": MAC, "name": "DualSense Wireless Controller", "paired": False, "connected": False, "trusted": False, "audio": False}
        calls = []

        def fake_btctl(*args, timeout=15):
            calls.append(args)
            if "pair" in args:
                dev["paired"] = True
            if args and args[0] == "connect":
                dev["connected"] = True
            if args and args[0] == "remove":
                dev.update(paired=False, connected=False)
            return 0, "", ""
        ns["_btctl"] = fake_btctl
        ns["bt_available"] = lambda: True
        ns["bt_scan"] = lambda s=12: (True, "")
        ns["bt_list"] = lambda: [dict(dev), {"mac": "11:22:33:44:55:66", "name": "Lautsprecher", "paired": True, "connected": False}]
        ns["bt_info"] = lambda mac: dict(dev)
        p = c.post("/api/padpi", json={"action": "pair"}, headers=HA)
        ok(p.status_code == 200, "POST pair")
        ok(warte(lambda: not PADPI["pairing"], 10.0), "Koppeln fertig")
        j = c.get("/api/padpi?lang=de", headers=HA).get_json() or {}
        ok(j.get("msg") == "Controller gekoppelt und verbunden" and not j.get("msg_err"), "Meldung: " + str(j.get("msg")))
        ok(any("trust" in x for x in calls) and dev["paired"] and dev["connected"], "gekoppelt, vertraut, verbunden")
        ok(not any("11:22:33:44:55:66" in x for x in calls), "der Lautsprecher bleibt unberührt")
        ok(MAC not in json.dumps(j) and not any(MAC in x for x in logs), "Adresse nie in Antwort oder Protokoll")
        p = c.post("/api/padpi", json={"action": "unpair"}, headers=HA)
        ok(p.status_code == 200 and ("remove", MAC) in calls and not dev["paired"], "Entkoppeln entfernt ihn")
        ok(MAC not in p.get_data(as_text=True), "Adresse nicht in der Antwort")
        dev.update(name="Lautsprecher 2")
        p = c.post("/api/padpi", json={"action": "unpair"}, headers=HA)
        ok("Kein gekoppelter Controller" in ((p.get_json() or {}).get("msg") or ""), "kein Controller: Meldung")

        print("6) Web, Fenster, Sprachen", flush=True)
        wp = ns["WEB_PAGE"]
        ok("window.padPiPanel) padPiPanel(d)" in wp and '{sec: "Game controller"' in wp, "Einstellungen: Karte «Game-Controller»")
        rows = [it[0] for grp, items in (ns.get("MS_PAGES") or {}).get("settings", []) for it in items if it]
        ok("sec:Game controller" in rows, "Mehr-Stil: Zeile in den Einstellungen")
        ug = [g for g in ns["UI_GEMEINSAM"]["einstellungen"] if g["id"] == "display"]
        ok(ug and "sec:Game controller" in ug[0]["cards"], "ui_gemeinsam.json: «Bedienung & Anzeigen» (Fenster)")
        js = ns["PADPI_JS"].split("<script>", 1)[1].rsplit("</script>", 1)[0]
        node = shutil.which("node")
        if node:
            f = os.path.join(home, "p.js")
            open(f, "w", encoding="utf-8").write(js)
            r = subprocess.run([node, "--check", f], capture_output=True, text=True)
            ok(r.returncode == 0, "node --check: " + r.stderr[-300:])
        else:
            print("  (node fehlt – JS-Prüfung übersprungen)")
        ok(callable(ns.get("_padpi_tk_panel")) and callable(ns.get("_padpi_tk_build_section")), "Fenster: Teil vorhanden")
        ok(ns["PADPI_SECTION"] in ns["SECTIONS"] and ns["PADPI_SECTION"] in ns["SECTIONS_OWN_CONTENT"], "Abschnitt im Fenster / Web")
        for L, w in (("de", "Controller koppeln"), ("fr", "Coupler la manette"), ("it", "Accoppiare il controller"), ("rm", "Colliar il controller")):
            ok(ns["tr"]("Pair controller", L) == w, "Text %s: %s" % (L, w))
        ok(ns["HELP_PAGE"].count('id="padpi-help"') == 2 and all('id="padpi-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung de / en / fr / it / rm")
        ok(ns["HELP_PAGE"].count('id="kxp-help"') == 2 and all('id="kxp-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung «andere Controller» de / en / fr / it / rm")
        ok("nur ein Gerät" in ns["HELP_PAGE"] and "only" in ns["HELP_PAGE"], "Anleitung: DualSense merkt sich nur ein Gerät")
        ok(ns["HELP_PAGE"].count('id="ps5pad-help"') == 2 and all('id="ps5pad-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung PS5 de / en / fr / it / rm")
        for L, w in (("de", "PS5-Brücke aus"), ("fr", "Pont PS5 désactivé"), ("it", "Ponte PS5 spento"), ("rm", "Punt PS5 deactivà"),
                     ("en", "PS5 bridge off")):
            ok(ns["tr"]("PS5 bridge off", L) == w, "PS5-Text %s: %s" % (L, w))
        ok(".pp-ps5" in ns["PADPI_JS"] and "pp-ps5-line" in ns["PADPI_JS"], "Web: Zeile «Durchreichen an PS5»")
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("FEHLER: %d" % len(FEHLER) if FEHLER else "Alles ok")
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
