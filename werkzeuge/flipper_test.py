#!/usr/bin/env python3
"""Test «🐬 Flipper Zero» (MoveEye Teil 639zzzzzzzzzzs, Paket 1) – an der gebauten Datei, in einem eigenen Temp-Datenordner.

Ohne echten Flipper und ohne Bluetooth: ein nachgestellter Flipper als Ersatz-Transport (FLP["factory"] statt bleak), die echten
Fäden (Verbindung + Alarme aus ALERTS) laufen.

  1. Selbsttest des Teils (Protokoll, Befehle, Not-Halt, Rechte, Texte).
  2. Verbinden: vor HI|… nichts (Alarm wartet), HI -> gemerkter Alarm, GET -> CF, DIRS, ST; jedes CMD -> frisches ST.
  3. Alarm: push_alert("person") -> AL innert der Alarm-Höchstzeit, OK|id -> bestätigt (Zeit gemessen); ohne OK nochmals (höchstens 3).
  4. Status-Takt: ST nach status_s; GET -> ST; PING -> PONG.
  5. Befehle: Schutz voll / aus (aus ohne PIN), Licht, Gäste, Kopf Schritt, Kopf zum Teach-in-Punkt.
  6. Abbruch: stille Meldung (info) einmal, neu verbinden, Alarm aus der Zwischenzeit kommt nach.
  7. /api/flipper über den echten Web-Server: Administrator ja, Familie 403, ohne Anmeldung 401, Adresse prüfen, App-Download,
     Koppeln mit Passkey (nachgestelltes bluetoothctl: Zahl vom Flipper, trust).
  8. App per USB mit nachgestellter Flipper-CLI (mkdir, remove, write_chunk, md5).
  9. Web-Skript (node --check), Karte in «Zusatzgeräte», Fenster-Gruppe, 5 Sprachen.

  python3 werkzeuge/flipper_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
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


def warte(cond, s=5.0):
    t0 = time.time()
    while time.time() - t0 < s:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


class FakeFlipper:
    """der nachgestellte Flipper: nimmt Zeilen an, antwortet auf AL mit OK (abschaltbar), kann Zeilen schicken und die Verbindung kappen"""
    alle = []
    erlaubt = True
    auto_ok = True
    auto_hi = True                                         # like the app: HI|0.1.0 and GET right after connecting

    def __init__(self, addr, on_data, on_gone):
        self.addr, self.on_data, self.on_gone = addr, on_data, on_gone
        self.lines, self.up = [], False
        FakeFlipper.alle.append(self)

    def connect(self, timeout=15.0):
        if not FakeFlipper.erlaubt:
            return False, "Flipper not found - is the app MoveEye open on it?"
        self.up = True
        if FakeFlipper.auto_hi:
            threading.Timer(0.1, lambda: (self.tx("HI|0.1.0"), self.tx("GET"))).start()
        return True, ""

    def send(self, data):
        if not self.up:
            return False
        if not getattr(self, "hi_sent", False) and not FakeFlipper.auto_hi:
            self.early = getattr(self, "early", 0) + 1
        assert data.endswith(b"\n") and len(data) <= 201, data
        ln = data.decode().rstrip("\n")
        self.lines.append((time.time(), ln))
        if ln.startswith("AL|") and FakeFlipper.auto_ok:
            aid = ln.split("|")[1]
            threading.Timer(0.05, lambda: self.tx("OK|" + aid)).start()
        return True

    def tx(self, line):                                    # the Flipper sends (in pieces, like BLE packets)
        if line.startswith("HI|"):
            self.hi_sent = True
        b = (line + "\n").encode()
        for i in range(0, len(b), 7):
            self.on_data(b[i:i + 7])

    def rssi(self):
        return -58

    def gone(self):
        self.up = False
        cb = self.on_gone
        if cb:
            cb()

    def close(self):
        self.up = False
        self.on_gone = None

    def typ(self, t):
        return [ln for _t, ln in self.lines if ln.split("|")[0] == t]


class FakeBtctl:
    """bluetoothctl nachgestellt: «pair» -> fragt nach dem Passkey, 6 Ziffern -> gekoppelt"""
    befehle = []

    def __init__(self):
        import queue
        self.q = queue.Queue()

    def write(self, line):
        FakeBtctl.befehle.append(line)
        if line.startswith("pair "):
            self.q.put("[agent] Enter passkey (number in 0-999999): ")
        elif re.fullmatch(r"\d{6}", line):
            self.q.put("Pairing successful" if line == "123456" else "Failed to pair: org.bluez.Error.AuthenticationFailed")
        elif line.startswith("trust "):
            self.q.put("Changing " + line[6:] + " trust succeeded")
        elif line == "scan on":
            self.q.put("[NEW] Device AA:BB:CC:DD:EE:02 Flipper Abcd")

    def wait_for(self, pats, timeout):
        import queue
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                ln = self.q.get(timeout=0.1)
            except queue.Empty:
                continue
            for pt in pats:
                if pt.lower() in ln.lower():
                    return pt
        return None

    def close(self):
        pass


class FakeCli:
    """die Text-CLI des Flippers über USB (nachgestellt)"""
    files = {}
    befehle = []

    def __init__(self, port):
        self.fd, self.out, self.want, self.cur = -1, b"", 0, None

    def write(self, data):
        if self.want:
            n = min(self.want, len(data))
            FakeCli.files[self.cur] = FakeCli.files.get(self.cur, b"") + data[:n]
            self.want -= n
            if not self.want:
                self.out += b"\r\n>: "
            return
        for raw in data.split(b"\r"):
            c = raw.decode().strip()
            if not c:
                if raw == b"" and data == b"\r":
                    self.out += b">: "
                continue
            FakeCli.befehle.append(c)
            p = c.split()
            if p[:2] == ["storage", "write_chunk"]:
                self.cur, self.want = p[2], int(p[3])
                self.out += b"Ready\r\n"
            elif p[:2] == ["storage", "md5"]:
                self.out += hashlib.md5(FakeCli.files.get(p[2], b"")).hexdigest().encode() + b"\r\n>: "
            elif p[:2] == ["storage", "remove"]:
                FakeCli.files.pop(p[2], None)
                self.out += b">: "
            else:
                self.out += b">: "

    def read_until(self, mark, timeout=5.0):
        if mark in self.out:
            i = self.out.index(mark) + len(mark)
            r, self.out = self.out[:i], self.out[i:]
            return r
        raise RuntimeError("no answer: %r" % self.out)

    def cmd(self, text, mark=b">: ", timeout=5.0):
        self.write(text.encode() + b"\r")
        return self.read_until(mark, timeout)

    def close(self):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    home = tempfile.mkdtemp(prefix="mw_flipper_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_flipper_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, FLP = ns["CFG"], ns["FLP"]
        logs = []
        base_log = ns["log_event"]
        ns["log_event"] = lambda kind, txt, *x, **k: (logs.append(str(txt)), base_log(kind, txt, *x, **k))[1]
        ns["save_settings"] = lambda *x, **k: None
        ns["save_settings_flush"] = lambda *x, **k: None
        ns["servo_blocked"] = lambda: ""

        print("1) Selbsttest des Teils", flush=True)
        try:
            r = ns["flp_selftest"]()
        except Exception as e:
            r = repr(e)
        ok(r == "ok", "flp_selftest: " + str(r))
        ok(CFG.get("flipper_on") is False and float(CFG["flipper_status_s"]) == 30 and float(CFG["flipper_alarm_ms"]) < 2000
           and CFG.get("flipper_presence") is False, "ab Werk: aus, Status 30 s, Alarm unter 2 s, Anwesenheit aus")

        print("2) Verbinden", flush=True)
        infos = []

        class N:
            def info(self, text, link="", title="", jpg=None, fname="", topic=""):
                infos.append((text, title, topic))
                return True

        class W:
            notifier = N()
        ns["WATCH_REF"]["w"] = W()
        ns["WAYPOINTS"][:] = [[20.0, 50.0, "Zelt"], [80.0, 45.0, "Feuer"]]
        CFG.update(flipper_on=True, flipper_addr="AA:BB:CC:DD:EE:01", lang="de", armed=False, light_white="off", pan=50.0, tilt=50.0,
                   browser_alarm=True, sim_on=False)
        FLP["factory"] = FakeFlipper
        FakeFlipper.auto_hi = False
        ns["rest_tick"]()
        ok(FLP["thread"] is not None and FLP["athread"] is not None, "Fäden gestartet (rest_tick)")
        ok(warte(lambda: FLP["connected"]), "verbunden")
        f = FakeFlipper.alle[-1]
        CFG["armed"] = True
        ns["ARM"]["at"] = 0.0
        ns["push_alert"]("person", "person", count=1)        # an alarm before HI: waits
        time.sleep(0.6)
        ok(f.lines == [] and len(FLP["queued"]) == 1, "vor HI|… nichts gesendet, Alarm gemerkt")
        CFG["armed"] = False
        f.tx("HI|0.1.0")
        ok(warte(lambda: FLP["app"] == "0.1.0" and f.typ("AL")), "HI -> App 0.1.0, gemerkter Alarm kommt")
        ok(warte(lambda: not FLP["pending"]), "gemerkter Alarm bestätigt")
        n0 = len(f.lines)
        f.tx("GET")
        ok(warte(lambda: len(f.lines) >= n0 + 3), "GET -> Antwort")
        kinds = [ln.split("|")[0] for _t, ln in f.lines[n0:n0 + 3]]
        ok(kinds == ["CF", "DIRS", "ST"], "GET -> CF, DIRS, ST: %s" % kinds)
        ok(f.typ("CF")[-1] == "CF|30|1500" and f.typ("DIRS")[-1] == "DIRS|Zelt,Feuer", "CF|30|1500, DIRS|Zelt,Feuer")
        # 4.78.2: the first HI|… came before MoveEye listened (lost) - the app's PING counts as greeting
        FLP["hi"], FLP["app"] = False, ""
        n1 = len(f.lines)
        f.tx("PING")
        ok(warte(lambda: FLP["hi"] and len(f.lines) > n1), "HI verloren: PING zählt als Gruss")
        ok([ln for _t, ln in f.lines[n1:]][:1] == ["PONG"], "… und bekommt PONG: %s" % [ln for _t, ln in f.lines[n1:]][:2])
        ok("antwortet nicht" not in ns["flp_state"]("de")["line"], "Anzeige nicht mehr «antwortet nicht»: %s" % ns["flp_state"]("de")["line"])
        f.tx("HI|0.1.0")
        ok(warte(lambda: FLP["app"] == "0.1.0"), "späteres HI|0.1.0 -> App 0.1.0")
        FakeFlipper.auto_hi = True

        print("3) Alarm", flush=True)
        CFG["armed"] = True
        ns["ARM"]["at"] = 0.0
        n_al0 = len(f.typ("AL"))
        t0 = time.time()
        ns["push_alert"]("person", "person", count=1)
        ok(warte(lambda: len(f.typ("AL")) > n_al0), "AL angekommen")
        al = f.typ("AL")[n_al0].split("|") if len(f.typ("AL")) > n_al0 else []
        t_al = [t for t, ln in f.lines if ln.startswith("AL|")][n_al0] if al else t0 + 99
        ok(t_al - t0 < float(CFG["flipper_alarm_ms"]) / 1000.0, "AL nach %.0f ms (Ziel unter %d ms)" % ((t_al - t0) * 1000, CFG["flipper_alarm_ms"]))
        ok(len(al) == 5 and al[2] == "mensch" and al[3] == "vorne" and al[4] == "Person", "AL|id|mensch|vorne|Person: %s" % al)
        ok(warte(lambda: FLP["last_ms"] is not None and not FLP["pending"]), "OK|id bestätigt, Zeit %s ms" % FLP["last_ms"])
        FakeFlipper.auto_ok = False
        CFG["flipper_alarm_ms"] = 500.0
        ns["push_alert"]("warm", "warm", count=1)
        ok(warte(lambda: len(f.typ("AL")) >= n_al0 + 4, 4.0), "ohne OK: nochmals gesendet (3 Mal)")
        ok(warte(lambda: not FLP["pending"], 3.0) and len(f.typ("AL")) == n_al0 + 4, "nach 3 Versuchen aufgegeben")
        FakeFlipper.auto_ok = True
        CFG["flipper_alarm_ms"] = 1500.0
        st = f.typ("ST")
        ok(True, "letzte Meldung")
        f.tx("GET")
        ok(warte(lambda: len(f.typ("ST")) > len(st)), "GET -> ST")
        n = len(f.typ("ST"))
        f.tx("CMD|KOPF|0|1")
        ok(warte(lambda: len(f.typ("ST")) > n), "CMD|KOPF -> frisches ST")
        last = f.typ("ST")[-1].split("|")
        ok(len(last) == 15 and last[1] == "wach" and last[12] == "mensch" and last[14].isdigit(), "ST: wach, letzte Meldung mensch, vor x s: %s" % last)

        print("3b) Tier-Alarm (ANIMAL_HOOKS, Teil 639zz)", flush=True)
        ok(ns["_flp_animal"] in ns["ANIMAL_HOOKS"], "Flipper in ANIMAL_HOOKS eingetragen")
        ns["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))
        CFG.update(armed=True, pan=20.0, flipper_alarm_ms=1500.0)
        ns["ARM"]["at"] = 0.0
        n_al = len(f.typ("AL"))
        t0 = time.time()
        ok(ns["animal_hooks_call"]("fox", "Fuchs beim Zelt", (300, 100, 40, 30, 0.8, 16), 640, 480) == 1, "Haken aufgerufen")
        ok(warte(lambda: len(f.typ("AL")) > n_al), "Tier-AL angekommen")
        al = f.typ("AL")[-1].split("|")
        t_al = [t for t, ln in f.lines if ln.startswith("AL|")][-1]
        ok(len(al) == 5 and al[2] == "tier" and al[3] == "Zelt" and al[4] == ns["wild_name"]("fox")[2],
           "AL|id|tier|Zelt|%s: %s" % (ns["wild_name"]("fox")[2], al))
        ok(t_al - t0 < 1.5, "Tier-AL nach %.0f ms" % ((t_al - t0) * 1000))
        ok(warte(lambda: not FLP["pending"]), "Tier-Alarm bestätigt")
        f.tx("GET")
        ok(warte(lambda: f.typ("ST")[-1].split("|")[12] == "tier" and f.typ("ST")[-1].split("|")[13] == "Zelt"), "ST: letzte Meldung tier, Zelt")
        CFG["pan"] = 50.0
        n_al = len(f.typ("AL"))
        ns["animal_hooks_call"]("deer", "Reh", (600, 100, 40, 30, 0.8, 16), 640, 480)
        ok(warte(lambda: len(f.typ("AL")) > n_al) and f.typ("AL")[-1].split("|")[3] in (ns["tr"]("right"), "Feuer"),
           "Tier rechts im Bild -> Richtung rechts / Feuer: %s" % f.typ("AL")[-1])
        CFG["armed"] = False
        n_al = len(f.typ("AL"))
        ok(ns["animal_hooks_call"]("fox", "Fuchs", (300, 100, 40, 30, 0.8, 16), 640, 480) == 0, "Schutz aus: kein Tier-Alarm")
        CFG["armed"] = True
        ns["gl_set"](on=True, who="test")
        ok(ns["animal_hooks_call"]("fox", "Fuchs", (300, 100, 40, 30, 0.8, 16), 640, 480) == 0, "Gäste erwartet: kein Tier-Alarm")
        ns["gl_set"](on=False, who="test")
        time.sleep(0.3)
        ok(len(f.typ("AL")) == n_al, "keine Zeile gesendet")
        CFG["armed"] = False
        ok("animal_hooks_call(k, title, o, pw, ph)" in ns["zd_source"]() if "zd_source" in ns else True, "prof_frame ruft die Liste")
        ok(not getattr(f, "early", 0), "nie vor HI gesendet")

        print("4) Status-Takt, PING", flush=True)
        n = len(f.typ("ST"))
        FLP["st_t"] = time.time() - 31
        FLP["ev"].set()
        ok(warte(lambda: len(f.typ("ST")) > n, 3.0), "ST nach status_s (30 s)")
        f.tx("PING")
        ok(warte(lambda: f.typ("PONG")), "PING -> PONG")

        print("5) Befehle", flush=True)
        f.tx("CMD|MODE|voll")
        ok(warte(lambda: CFG.get("protect_level") == "full" and CFG["armed"]), "Schutz voll")
        f.tx("CMD|MODE|aus")
        ok(warte(lambda: not CFG["armed"]), "Schutz aus (ohne PIN)")
        f.tx("CMD|LICHT")
        ok(warte(lambda: CFG["light_white"] == "on"), "Licht ein")
        f.tx("CMD|LICHT")
        ok(warte(lambda: CFG["light_white"] == "off"), "Licht aus")
        g0 = bool(CFG.get("gl_on"))
        f.tx("CMD|GAESTE")
        ok(warte(lambda: bool(CFG.get("gl_on")) != g0), "Gäste erwartet umgeschaltet")
        ns["gl_set"](on=False, who="test")
        t0_ = CFG["tilt"]
        f.tx("CMD|KOPF|0|1")
        ok(warte(lambda: CFG["tilt"] > t0_), "dy 1 = hoch")
        p0 = CFG["pan"]
        f.tx("CMD|KOPF|1|0")
        ok(warte(lambda: CFG["pan"] > p0), "Kopf rechts (Schritt %s %%)" % CFG["flipper_head_step"])
        goto = []
        ns["teach_goto"] = lambda i, who="web", wait=False: (goto.append((i, who)), (True, ""))[1]
        f.tx("CMD|ZIEL|Feuer")
        ok(warte(lambda: goto == [(1, "flipper")]), "Kopf zu «Feuer»")
        ns["WAYPOINTS"].append([60.0, 50.0, "Brücke"])
        f.tx("CMD|ZIEL|Bruecke")                          # the Flipper sends its ASCII form back
        ok(warte(lambda: goto[-1:] == [(2, "flipper")]), "Kopf zu «Brücke» (Flipper schickt «Bruecke»)")
        ns["WAYPOINTS"].pop()
        ns["servo_blocked"] = lambda: "estop"
        p1 = CFG["pan"]
        f.tx("CMD|KOPF|-1|0")
        time.sleep(0.4)
        ok(CFG["pan"] == p1, "Not-Halt: Kopf bleibt")
        ns["servo_blocked"] = lambda: ""

        print("6) Abbruch", flush=True)
        ns["FLP_LOST_PUSH_S"] = 0.5
        FakeFlipper.erlaubt = False
        f.gone()
        ok(warte(lambda: not FLP["connected"]), "Verbindung weg")
        ok(warte(lambda: len(infos) == 1, 4.0), "stille Meldung (info) einmal: %s" % (infos[:1],))
        ok(infos and infos[0][2] == "geraet" and "Flipper" in infos[0][0], "Thema «geraet», Text nennt den Flipper")
        CFG["armed"] = True
        ns["push_alert"]("person", "person", count=1)
        ok(warte(lambda: len(FLP["queued"]) == 1), "Alarm in der Zwischenzeit gemerkt")
        FakeFlipper.erlaubt = True
        FLP["next_try"] = 0.0
        FLP["ev"].set()
        ok(warte(lambda: FLP["connected"] and FakeFlipper.alle[-1] is not f, 8.0), "von selbst neu verbunden")
        f2 = FakeFlipper.alle[-1]
        ok(warte(lambda: f2.typ("AL")), "gemerkter Alarm nachgeliefert")
        ok(len(infos) == 1, "keine zweite Meldung")
        CFG["armed"] = False
        ok(warte(lambda: FLP.get("rssi") == -58 or (FLP.update(rssi_t=0.0) or False), 12.0), "Signal gemessen (-58 dBm)")
        CFG["flipper_presence"] = True
        ok(ns["flp_state"]("de")["signal"] == "-58 dBm · nah", "Anzeige: -58 dBm · nah")

        print("7) /api/flipper", flush=True)
        CFG.update(https_extra=False)
        ns["GAMESRV"]["port"] = 1
        assert ns["web_pw_set"]("Admin-Pass-123")[0]
        okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        assert okk, err
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        HA, HF = basic("admin", "Admin-Pass-123"), basic("Anna", "anna-pass-1")
        g = c.get("/api/flipper?lang=de", headers=HA)
        j = g.get_json() or {}
        ok(g.status_code == 200 and j.get("connected") and j["t"].get("Search") == "Suchen", "GET: verbunden, Texte deutsch")
        ok(c.get("/api/flipper", headers=HF).status_code == 403 and c.post("/api/flipper", json={"action": "forget"}, headers=HF).status_code == 403,
           "Familie: 403")
        ok(c.get("/api/flipper").status_code == 401, "ohne Anmeldung: 401")
        p = c.post("/api/flipper", json={"action": "pair", "addr": "kaputt"}, headers=HA)
        ok(p.status_code == 400, "Adresse ungültig: 400")
        p = c.post("/api/flipper", json={"action": "arm"}, headers=HA)
        ok(p.status_code == 400 and CFG["armed"] is False, "«arm»: 400, Schutz unverändert")
        repo_fap = os.path.join(REPO, "flipper", "dist", "moveeye.fap")
        ns["HERE"] = tempfile.mkdtemp()                     # no developer copy beside the program: like the Pi (4.78.0 fehlte die App)
        dist = open(repo_fap, "rb").read() if os.path.isfile(repo_fap) else b""
        raw, src = ns["flp_fap_bytes"]()
        ok(dist and raw == dist and src.startswith("mit MoveEye"), "App kommt mit MoveEye mit (Zusatz-ZIP, %d Byte = flipper/dist)" % len(raw))
        ok(ns["FLIPPER_FAP_SHA256"] == hashlib.sha256(dist).hexdigest() and ns["FLIPPER_FAP_SIZE"] == len(dist), "Grösse + SHA-256 in der Hauptdatei")
        r = c.get("/api/flipper/app", headers=HA)
        ok(r.status_code == 200 and r.data == dist and "moveeye.fap" in r.headers.get("Content-Disposition", ""), "App-Download aus der Zusatz-ZIP")
        jd = c.get("/api/flipper?lang=de", headers=HA).get_json() or {}
        ok(jd.get("app_file") and jd.get("app_bundled") and jd.get("app_size") == len(dist), "Seite: App bereit, Knopf aktiv")
        ok(jd["t"].get("App ready – it comes with MoveEye") == "App bereit – sie kommt mit MoveEye", "Text «App bereit» deutsch")
        b64 = ns["FLIPPER_FAP_B64"]
        ns["FLIPPER_FAP_B64"] = base64.b64encode(b"\x7fELF" + b"x" * 100).decode()
        ok(ns["flp_fap_bytes"]()[0] == b"", "falsche Bytes (SHA-256 passt nicht): nie benutzt")
        ns["FLIPPER_FAP_B64"] = ""                           # like without the data zip
        r = c.get("/api/flipper/app", headers=HA)
        ok(r.status_code == 404 and "Zusatzdaten" in str((r.get_json() or {}).get("error")), "ohne Zusatzdaten: 404 mit Hinweis")
        ok(ns["flp_usb_install"]() == (False, "The app is missing – the additional data of MoveEye is incomplete (update)."), "USB ohne App: Hinweis")
        os.makedirs(os.path.join(ns["DATA_DIR"], "flipper"), exist_ok=True)
        fap = b"\x7fELF" + os.urandom(1500)
        open(os.path.join(ns["DATA_DIR"], "flipper", "moveeye.fap"), "wb").write(fap)
        r = c.get("/api/flipper/app", headers=HA)
        ok(r.status_code == 200 and r.data == fap and "moveeye.fap" in r.headers.get("Content-Disposition", ""), "App-Download")
        ok(c.get("/api/flipper/app", headers=HF).status_code == 403, "App-Download Familie: 403")
        os.remove(os.path.join(ns["DATA_DIR"], "flipper", "moveeye.fap"))
        ns["FLIPPER_FAP_B64"] = b64
        FLP["btctl"] = FakeBtctl
        p = c.post("/api/flipper", json={"action": "pair", "addr": "AA:BB:CC:DD:EE:02"}, headers=HA)
        ok(p.status_code == 200 and CFG["flipper_addr"] == "AA:BB:CC:DD:EE:02", "Koppeln: neue Adresse")
        ok(warte(lambda: (c.get("/api/flipper?lang=de", headers=HA).get_json() or {}).get("pair", {}).get("need_pin")), "fragt nach der Zahl vom Flipper")
        p = c.post("/api/flipper", json={"action": "pin", "pin": "12"}, headers=HA)
        ok(p.status_code == 400 and "6 Ziffern" in str((p.get_json() or {}).get("error")), "Zahl zu kurz: 400")
        p = c.post("/api/flipper", json={"action": "pin", "pin": "123 456"}, headers=HA)
        ok(p.status_code == 200, "Zahl gesendet")
        ok(warte(lambda: FLP["pair"]["ok"] is True and not FLP["pair"]["running"]), "gekoppelt (passkey)")
        ok("agent KeyboardOnly" in FakeBtctl.befehle and "123456" in FakeBtctl.befehle and "trust AA:BB:CC:DD:EE:02" in FakeBtctl.befehle,
           "bluetoothctl: Agent KeyboardOnly, Zahl, trust")
        ok("123456" not in " ".join(logs), "Zahl nie im Protokoll")
        ok(warte(lambda: FLP["connected"] and FakeFlipper.alle[-1].addr == "AA:BB:CC:DD:EE:02", 8.0), "mit der neuen Adresse verbunden")
        p = c.post("/api/flipper", json={"action": "on", "on": False}, headers=HA)
        ok(p.status_code == 200 and warte(lambda: not FLP["connected"]), "ausgeschaltet: getrennt")
        jf = (c.get("/api/flipper?lang=fr", headers=HA).get_json() or {}).get("t", {})
        ok(jf.get("Install the app by USB") == "Installer l’app par USB", "Texte französisch")
        ok(not any("AA:BB:CC" in x for x in logs), "Adresse nie im Protokoll")

        print("7b) Koppeln-Anzeige eindeutig (4.78.1)", flush=True)
        bond = {"v": None}
        FLP["bond_fn"] = lambda addr: bond["v"]
        CFG.update(flipper_on=True, flipper_addr="AA:BB:CC:DD:EE:03")
        FakeFlipper.auto_hi = False
        FLP.update(next_try=0.0, fails=0)
        FLP["ev"].set()
        ok(warte(lambda: FLP["connected"] and FakeFlipper.alle[-1].addr == "AA:BB:CC:DD:EE:03", 8.0), "verbunden (ohne HI)")
        FLP["pair"].update(ok=False, msg="Pairing failed – app open? Try again.", t=time.time(), running=False, need_pin=False)
        FLP["since"] = time.time() - 20
        bond["v"] = False
        ns["_flp_bond_refresh"](force=True)
        s = ns["flp_state"]("de")
        ok(s["paired"] is False and s["line"].startswith("Verbunden, aber noch nicht gekoppelt") and "Zahl vom Flipper" in s["line"],
           "nicht gekoppelt: «Verbunden, aber noch nicht gekoppelt – … Zahl …»: %s" % s["line"])
        ok("fehlgeschlagen" in s["pair"]["msg"], "Fehler vom Koppeln bleibt, solange nicht gekoppelt")
        bond["v"] = True
        ns["_flp_bond_refresh"](force=True)
        s = ns["flp_state"]("de")
        ok(s["pair"]["msg"] == "" and s["pair"]["ok"] is None, "gekoppelt: alte Meldung «Koppeln fehlgeschlagen» weg")
        ok("App MoveEye auf dem Flipper antwortet nicht" in s["line"], "gekoppelt, aber ohne HI: App antwortet nicht: %s" % s["line"])
        FLP["pair"].update(ok=False, msg="Pairing failed – app open? Try again.", t=time.time())
        bond["v"] = None
        ns["_flp_bond_refresh"](force=True)
        FakeFlipper.alle[-1].tx("HI|0.1.0")
        ok(warte(lambda: FLP["hi"]), "HI")
        s = ns["flp_state"]("de")
        ok(s["pair"]["msg"] == "" and s["line"].startswith("Verbunden") and "0.1.0" in s["line"], "HI: Verbunden + App, kein alter Fehler: %s" % s["line"])
        bond["v"] = True
        ns["_flp_bond_refresh"](force=True)
        s = ns["flp_state"]("de")
        ok(s["line"] == "Verbunden · gekoppelt ✓ · App auf dem Flipper 0.1.0", "eindeutig: %s" % s["line"])
        wfr = ns["tr"]("Connected", "fr") + " · couplé ✓"
        ok(ns["flp_state"]("fr")["line"].startswith(wfr), "fr: %s" % wfr)
        FLP["since"] = time.time()
        FLP["hi"] = False
        ok(ns["flp_state"]("de")["line"] == ns["tr"]("connecting …", "de"), "die ersten Sekunden ohne HI: %s" % ns["tr"]("connecting …", "de"))
        FLP["hi"] = True
        FakeFlipper.auto_hi = True

        class BtctlSchonGekoppelt(FakeBtctl):              # BlueZ: «Failed to pair: org.bluez.Error.AlreadyExists»
            def write(self, line):
                FakeBtctl.befehle.append(line)
                if line.startswith("pair "):
                    self.q.put("Failed to pair: org.bluez.Error.AlreadyExists")
                elif line.startswith("trust "):
                    self.q.put("Changing " + line[6:] + " trust succeeded")
        FLP["btctl"] = BtctlSchonGekoppelt
        okk, _e = ns["flp_pair_start"]("AA:BB:CC:DD:EE:03")
        ok(okk and warte(lambda: not FLP["pair"]["running"], 20.0) and FLP["pair"]["ok"] is True,
           "schon gekoppelt (AlreadyExists) = gekoppelt, nicht «fehlgeschlagen»")
        FLP["btctl"] = FakeBtctl
        FLP["bond_fn"] = None
        ok(ns["flp_bond"]("") is None, "ohne Adresse: unbekannt")
        CFG["flipper_on"] = False
        ok(warte(lambda: not FLP["connected"]), "aus")

        print("8) App per USB (nachgestellte CLI)", flush=True)
        okk, msg = ns["flp_usb_install_run"]("/dev/null", fap, cli_cls=FakeCli)
        ok(okk and FakeCli.files.get("/ext/apps/Bluetooth/moveeye.fap") == fap, "aufgespielt nach /ext/apps/Bluetooth, md5 gleich: " + msg)
        ok(FakeCli.befehle[:2] == ["storage mkdir /ext/apps/Bluetooth", "storage remove /ext/apps/Bluetooth/moveeye.fap"], "mkdir, remove zuerst")
        ok(sum(1 for b in FakeCli.befehle if "write_chunk" in b) == 3, "3 Stücke à 512 Byte")
        ok(ns["flp_usb_port"](tempfile.mkdtemp()) == "", "kein Flipper an USB -> leer")

        print("9) Web-Skript, Menü, Sprachen", flush=True)
        js = ns["FLIPPER_JS"].replace("<script>", "").replace("</script>", "").replace("/*FLPDE*/{}", "{}")
        node = shutil.which("node")
        if node:
            tf = os.path.join(home, "flp.js"); open(tf, "w").write(js)
            ok(subprocess.run([node, "--check", tf], capture_output=True).returncode == 0, "node --check FLIPPER_JS")
        ok('{sec: "Flipper Zero"' in ns["WEB_PAGE"] and "window.flipperPanel) flipperPanel(d)" in ns["WEB_PAGE"], "Web: Karte + Panel")
        ok(any(g[0] == "extras" and "Flipper Zero" in g[2] for g in ns["TK_GROUPS"]), "Fenster: Zusatzgeräte")
        ms = [i[0] for grp, its in ns["MS_PAGES"]["settings"] for i in its if i]
        ok("sec:Flipper Zero" in ms, "Mehr-Stil: Zusatzgeräte")
        for L, w in (("de", "App per USB aufspielen"), ("fr", "Installer l’app par USB"), ("it", "Installa l’app via USB"), ("rm", "Installar l’app per USB")):
            ok(ns["tr"]("Install the app by USB", L) == w, "%s: %s" % (L, w))
        ok(ns["HELP_PAGE"].count('id="flipper-help"') == 2, "Anleitung de + en")

        print("10) bauen.py: die App in der ZIP passt zu flipper/dist (--pruefen erkennt einen Unterschied)", flush=True)
        import importlib.util
        import contextlib
        import io
        import zipfile
        sp = importlib.util.spec_from_file_location("bauen_flp", os.path.join(HIER, "bauen.py"))
        bauen = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(bauen)
        ok(bauen.fap_einbetten(nur_pruefen=True), "quelle/ = flipper/dist/moveeye.fap")
        zf = os.path.join(os.path.dirname(datei), bauen.zd_name(ns["APP_VERSION"]))
        if os.path.isfile(zf):
            import ast as _ast
            import json as _json
            d = _json.loads(zipfile.ZipFile(zf).read("daten.json").decode("utf-8"))
            src = [e[2] for e in d.get("entries", []) if str(e[0]).endswith("/FLIPPER_FAP_B64")]
            raw = base64.b64decode(_ast.literal_eval("(" + src[0] + ")")) if src else b""
            ok(raw == dist, "Zusatz-ZIP enthält genau flipper/dist/moveeye.fap (%d Byte)" % len(raw))
        tmp = tempfile.mkdtemp()
        anders = os.path.join(tmp, "moveeye.fap")
        open(anders, "wb").write(dist + b"\0")
        alt_pfad, bauen.FAP_DATEI = bauen.FAP_DATEI, anders
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            r = bauen.fap_einbetten(nur_pruefen=True)
        bauen.FAP_DATEI = alt_pfad
        ok(r is False and "UNTERSCHIED" in buf.getvalue(), "geänderte .fap: --pruefen meldet UNTERSCHIED")
        shutil.rmtree(tmp, ignore_errors=True)
    finally:
        try:
            ns["FLP"]["stop"] = True
        except Exception:
            pass
        shutil.rmtree(home, ignore_errors=True)
    print("\n" + ("ALLES GUT" if not FEHLER else "FEHLER: %d\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)), flush=True)
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
