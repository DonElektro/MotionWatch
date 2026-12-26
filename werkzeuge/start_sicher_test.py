#!/usr/bin/env python3
"""Test «Start nach Stromausfall» (Teile 010, 040, 390, 578, 120, 140) – das echte Programm mit eigenem Ordner, eigenem Port und einem
eigenen Push-Empfänger auf 127.0.0.1, ohne Netz:

  sicher  Zwei kurze Läufe -> sicherer Start: die schweren Teile sind aus, gespeichert bleiben die eigenen Werte (auch wenn etwas anderes
          speichert), von Hand Geschaltetes gilt; Meldung aufs Handy, Hinweis bleibt über den nächsten Start bis «Verstanden»; danach alles
          wie vorher. Dazu «MoveEye war aus von … bis …» mit den richtigen Zeiten, nach einem sauberen Ende keine solche Meldung.
  uhr     Die Uhr stimmt nach dem Start noch nicht: keine Meldung mit erfundener Zeit, sie kommt, sobald die Uhr stimmt; stimmte sie schon
          im letzten Lauf nicht: «Dauer unbekannt».
  nurlese Einstellungs-Ordner nur lesbar: eigene Einstellungen mit Passwort und Push, roter Punkt, Meldung; wieder beschreibbar: gespeichert
  voll    dasselbe mit einer vollen Karte (jedes Schreiben scheitert)
  ordner  ohne Programmstart: neuer Start ohne Einstellungen in einem nicht beschreibbaren Ordner = Programm-Ordner wie bisher;
          Einstellungsdatei nicht lesbar = Sicherungskopie; Modus / Simulator während des sicheren Starts behalten die eigenen Werte

  python3 werkzeuge/start_sicher_test.py [--datei X.py] [--nur sicher,uhr,nurlese,voll,ordner]
Die langen Wartezeiten des Programms (ab 30 s) laufen zehnmal schneller, sonst ist nichts verändert."""
import argparse
import base64
import email.header
import glob
import hashlib
import http.server
import json
import os
import re
import resource
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Start-" + os.urandom(5).hex()
FEHLER = []
NAME = "motionwatch_settings.json"
START = ("import runpy, sys, time\n_s = time.sleep\ntime.sleep = lambda s: _s(s if s < 30 else s / 10.0)\n"
         "sys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')\n")
EIGEN = {"ai_enabled": True, "nightvision_auto": True, "patrol": True, "track_person": True, "timelapse_on": True, "light_ir": "auto",
         "thermal_on": True, "thermal_alarm": True, "nightvision": False, "light_white": "off"}


def ok(cond, text):
    print(("  ok     " if cond else "  FEHLER ") + text, flush=True)
    if not cond:
        FEHLER.append(text)
    return cond


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


class Empfaenger(http.server.BaseHTTPRequestHandler):
    def _take(self):
        n = int(self.headers.get("Content-Length") or 0)
        b = self.rfile.read(n) if n else b""
        t = str(email.header.make_header(email.header.decode_header(self.headers.get("Title") or "")))
        txt = self.headers.get("Message") or b[:600].decode("utf-8", "replace")
        self.server.got.append((time.time(), t + " | " + str(email.header.make_header(email.header.decode_header(txt)))))
        self.send_response(200); self.end_headers(); self.wfile.write(b'{"id":"x"}')
    do_POST = do_PUT = _take

    def log_message(self, *a):
        pass


class Geraet:
    """one MoveEye: its own folder, port and push receiver"""
    def __init__(self, datei, name):
        self.tmp = tempfile.mkdtemp(prefix="mw_start_%s_" % name)
        self.prog = os.path.join(self.tmp, "prog"); self.daten = os.path.join(self.tmp, "home", ".config", "motionwatch"); bin_ = os.path.join(self.tmp, "bin")
        for d in (self.prog, self.daten, bin_):               # the settings folder as on the Pi
            os.makedirs(d)
        os.chmod(self.tmp, 0o755)
        z = os.path.join(os.path.dirname(datei), os.path.basename(datei).replace("webcam_bewegung_", "moveeye_daten_").replace(".py", ".zip"))
        for f in (datei, z):
            if os.path.isfile(f):
                shutil.copy(f, self.prog)
        self.datei = os.path.join(self.prog, os.path.basename(datei))
        self.uhr = os.path.join(self.tmp, "uhr"); self.uhr_ok(True)
        # timedatectl of this test: is the clock right? The other system programs do nothing.
        with open(os.path.join(bin_, "timedatectl"), "w") as f:
            f.write("#!/bin/sh\ncase \"$*\" in *NTPSynchronized*) cat '%s';; *) echo Europe/Zurich;; esac\n" % self.uhr)
        for n in ("systemctl", "nmcli", "sudo", "loginctl"):
            with open(os.path.join(bin_, n), "w") as f:
                f.write("#!/bin/sh\nexit 1\n")
        for n in os.listdir(bin_):
            os.chmod(os.path.join(bin_, n), 0o755)
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Empfaenger); self.srv.got = []
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); self.port = s.getsockname()[1]
        self.base = "http://127.0.0.1:%d" % self.port
        self.env = {k: v for k, v in os.environ.items() if k.lower() not in ("notify_socket", "sudo_user", "all_proxy")}
        self.env.update(HOME=os.path.join(self.tmp, "home"), PATH=bin_ + os.pathsep + os.environ.get("PATH", ""), PYTHONUNBUFFERED="1",
                        TMPDIR=self.tmp, http_proxy="http://127.0.0.1:9", https_proxy="http://127.0.0.1:9", HTTPS_PROXY="http://127.0.0.1:9",
                        HTTP_PROXY="http://127.0.0.1:9", no_proxy="127.0.0.1", NO_PROXY="127.0.0.1")
        self.env.pop("MOTIONWATCH_HOME", None); self.env.pop("XDG_CONFIG_HOME", None)
        self.p, self.log = None, []

    def uhr_ok(self, ja):
        with open(self.uhr, "w") as f:
            f.write("yes\n" if ja else "no\n")

    def einstellungen(self, **mehr):
        salz = os.urandom(16)
        h = hashlib.pbkdf2_hmac("sha256", PASSWORT.encode(), salz, 200000)
        c = {"source": "sim:0", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": True,
             "sim_autoupd": False, "update_url": "", "update_mode": "off", "lang": "de", "desktop_notice": False, "setup_done": True,
             "dev_phase_done": True, "https_extra": False, "tours_auto": False, "web_pw_hash": "pbkdf2$200000$%s$%s" % (salz.hex(), h.hex()),
             "notify_type": "ntfy", "notify_on": True, "notify_url": "http://127.0.0.1:%d/starttest" % self.srv.server_address[1],
             "armed": False, "relay1_off_done": True, "time_from_browser": False}
        c.update(EIGEN); c.update(mehr)
        self.schreib(NAME, {"cfg": c, "saved": "2026-12-01T12:00:00"})

    def schreib(self, name, d):
        with open(os.path.join(self.daten, name), "w") as f:
            json.dump(d, f)

    def lies(self, name=NAME):
        with open(os.path.join(self.daten, name)) as f:
            return json.load(f)

    def start(self, voll=False, nobody=False):
        self.srv.got.clear(); self.log = []

        def vorher():
            if voll:                                       # like a full card: files can be opened, every write fails
                resource.setrlimit(resource.RLIMIT_FSIZE, (0, resource.getrlimit(resource.RLIMIT_FSIZE)[1]))
        kw = {"user": 65534, "group": 65534, "extra_groups": []} if nobody else {}
        self.t0 = time.time()
        self.p = subprocess.Popen([sys.executable, "-c", START, self.datei, "--headless", "--port", str(self.port), "--bind", "127.0.0.1",
                                   "--config", self.daten], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.tmp, env=self.env,
                                  text=True, errors="replace", preexec_fn=vorher, **kw)
        threading.Thread(target=lambda p=self.p, l=self.log: [l.append(x) for x in p.stdout], daemon=True).start()
        while time.time() - self.t0 < 180:
            if self.p.poll() is not None:
                break
            try:                                           # the very first answer: never open without the password
                self.web("/api/state", pw=False); self.erste = 200; return True
            except urllib.error.HTTPError as e:
                self.erste = e.code; return True
            except OSError:
                time.sleep(0.5)
        print("".join(self.log)[-3000:])
        raise RuntimeError("MoveEye startet nicht")

    def web(self, pfad, d=None, pw=True):
        h = {"Content-Type": "application/json"}
        if pw:
            h["Authorization"] = "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode()
        r = urllib.request.Request(self.base + pfad, data=None if d is None else json.dumps(d).encode(), headers=h)
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=20) as f:
            return f.read()

    def json(self, pfad, d=None):
        try:
            return json.loads(self.web(pfad, d) or b"{}")
        except urllib.error.HTTPError as e:
            return {"ok": False, "http": e.code}

    def code(self, pfad, pw):
        try:
            self.web(pfad, pw=pw); return 200
        except urllib.error.HTTPError as e:
            return e.code

    def punkt(self, i):
        return next((x for x in self.json("/api/health?lang=de").get("items") or [] if x["id"] == i), None)

    def jetzt(self):
        """the values that count now (the switches of the settings page)"""
        out = {}

        def geh(x):
            if isinstance(x, dict):
                if "key" in x and "value" in x:
                    out[x["key"]] = x["value"]
                for v in x.values():
                    geh(v)
            elif isinstance(x, list):
                for v in x:
                    geh(v)
        geh(self.json("/api/schema?lang=de&simple=0"))
        return out

    def push(self, wort, s):
        ende = time.time() + s
        while True:
            for _t, x in list(self.srv.got):
                if re.search(wort, x):
                    return x
            if time.time() > ende:
                return ""
            time.sleep(0.3)

    def zahl(self):
        """how many messages about this start arrived"""
        return sum(1 for _t, x in list(self.srv.got) if re.search("Sicherer Start|Letzter Lauf|Wieder da|Einstellungs-Ordner", x))

    def ende(self, sig=signal.SIGTERM):
        if self.p and self.p.poll() is None:
            self.p.send_signal(sig)
            try:
                self.p.wait(40)
            except subprocess.TimeoutExpired:
                self.p.kill(); self.p.wait()
        t = "".join(self.log)
        if "Traceback (most recent call last)" in t:
            i = t.index("Traceback (most recent call last)"); print(t[max(0, i - 400):i + 2500])
        return "Traceback (most recent call last)" not in t

    def weg(self):
        self.ende(signal.SIGKILL); self.srv.shutdown()
        os.chmod(self.daten, 0o755); shutil.rmtree(self.tmp, ignore_errors=True)


def warte(f, s):
    ende = time.time() + s
    while not f() and time.time() < ende:
        time.sleep(0.5)
    return bool(f())


def hm(t):
    return time.strftime("%H:%M", time.localtime(t))


def t_sicher(datei):
    g = Geraet(datei, "sicher")
    try:
        g.einstellungen()
        aus = time.time() - 1500
        g.schreib("run_state.json", {"start": aus - 60, "up": 60, "clean": False, "streak": 1, "ver": "5.0.0", "t": aus, "clock": True})
        g.start()
        von, bis = hm(aus), {hm(g.t0), hm(g.t0 + 60)}
        j = g.jetzt()
        ok(all(j.get(k) is False for k in ("ai_enabled", "nightvision_auto", "patrol", "timelapse_on")), "sicherer Start: KI, Nachtsicht, Patrouille, Zeitraffer sind in diesem Lauf aus")
        p = g.punkt("lastrun")
        ok(bool(p) and p["level"] == "bad" and "sicherer Start" in p["text"] and p.get("action") == "safe_ok", "Selbstdiagnose: rot «sicherer Start» mit Knopf (%s)" % (p or {}).get("text"))
        x = g.push("Sicherer Start", 60)
        ok("Nur dieser Lauf ohne KI" in x, "Meldung «Sicherer Start» kommt an und nennt, was aus ist (%s)" % x)
        x = g.push("Wieder da", 30)
        m = re.search(r"aus von (\d\d:\d\d) bis (\d\d:\d\d) \((\d+) Min\.", x)
        ok(bool(m) and m.group(1) == von and m.group(2) in bis and m.group(3) in ("25", "26"), "Meldung «war aus von … bis …» mit den richtigen Zeiten (%s; erwartet ab %s)" % (x, von))
        # something else is saved, and one of the switches is changed by hand twice (on, off): that choice counts
        g.json("/api/set", {"key": "timelapse_on", "value": True}); g.json("/api/set", {"key": "timelapse_on", "value": False})
        r = g.json("/api/set", {"key": "notify_cooldown", "value": 80})
        ok(warte(lambda: g.lies()["cfg"].get("notify_cooldown") == 80, 40), "eine andere Einstellung ist gespeichert (%s)" % r)
        c = g.lies()["cfg"]
        falsch = {k: c.get(k) for k in EIGEN if k != "timelapse_on" and c.get(k) != EIGEN[k]}
        ok(not falsch, "gespeichert sind die eigenen Werte, nicht die des sicheren Starts (anders: %s)" % falsch)
        ok(c.get("timelapse_on") is False, "von Hand Geschaltetes gilt (Zeitraffer aus)")
        g.json("/api/arm", {"action": "arm_now"})
        ok(not g.push("Problem.*Letzter Lauf", 90) and g.zahl() == 2, "Schutz danach ein: nichts doppelt, zusammen zwei Meldungen (%d)" % g.zahl())
        ok(g.ende(), "kein Absturz im Protokoll")

        g.start()                                          # a normal start after a clean end
        j = g.jetzt()
        # not «ai_enabled»: without a model on this computer the AI switches itself off (180); its saved value was checked above
        falsch = {k: j.get(k) for k in ("nightvision_auto", "patrol", "thermal_on") if j.get(k) is not True}
        ok(not falsch and j.get("timelapse_on") is False, "nächster normaler Start: alles wie vorher, die eigene Wahl bleibt (aus: %s)" % falsch)
        p = g.punkt("lastrun")
        ok(bool(p) and p.get("action") == "safe_ok" and "sicherer Start" in p["text"], "der Hinweis steht noch da, bis er bestätigt ist")
        ok(g.code("/api/health/ack", False) in (401, 405), "bestätigen nur mit Anmeldung")
        ok(g.json("/api/health/ack", {}).get("ok") is True and g.punkt("lastrun") is None, "«Verstanden»: der Hinweis ist weg")
        ok(not g.push(r"Wieder da|Sicherer Start", 25), "nach sauberem Ausschalten keine Meldung «war aus»")
        ok(g.ende() and g.lies()["cfg"].get("safe_note") is False, "Bestätigung gespeichert, kein Absturz")

        g.einstellungen(armed=True)                        # the same with the protection on
        g.schreib("run_state.json", {"start": aus - 60, "up": 60, "clean": False, "streak": 1, "t": aus, "clock": True})
        g.start()
        x = g.push("Problem.*Letzter Lauf", 110)
        ok("sicherer Start" in x, "Schutz an: der Wächter meldet den sicheren Start (%s)" % x)
        time.sleep(15)
        ok(g.zahl() == 2 and not g.push("INFO.*Sicherer Start", 0) and bool(g.push("Wieder da", 0)), "auch mit Schutz zusammen zwei Meldungen (%d)" % g.zahl())
        ok(g.ende(), "kein Absturz im Protokoll")
    finally:
        g.weg()


def t_uhr(datei):
    g = Geraet(datei, "uhr")
    try:
        g.einstellungen(**{k: False for k in EIGEN if isinstance(EIGEN[k], bool)})
        aus = time.time() - 4000
        g.uhr_ok(False)
        g.schreib("run_state.json", {"start": aus - 9000, "up": 9000, "clean": False, "streak": 0, "t": aus, "clock": True})
        g.start()
        ok(not g.push("Wieder da", 30), "Uhr stimmt noch nicht: noch keine Meldung")
        g.uhr_ok(True)
        x = g.push("Wieder da", 60)
        ok("aus von %s bis " % hm(aus) in x and "unbekannt" not in x, "sobald die Uhr stimmt: Meldung mit Zeiten (%s)" % x)
        ok(warte(lambda: g.lies("run_state.json").get("clock") is True, 40), "der Lauf merkt sich, dass die Uhr stimmt")
        g.ende(signal.SIGKILL)                              # power off while the clock was not right
        d = g.lies("run_state.json"); d.update(clock=False); g.schreib("run_state.json", d)
        g.start()
        x = g.push("Wieder da", 60)
        ok("Dauer unbekannt" in x and not re.search(r"\d\d:\d\d", x), "Uhr stimmte im letzten Lauf nicht: «Dauer unbekannt» (%s)" % x)
        ok(g.ende(), "kein Absturz im Protokoll")
    finally:
        g.weg()


def t_ordner_zu(datei, voll):
    g = Geraet(datei, "voll" if voll else "nurlese")
    try:
        g.einstellungen(notify_cooldown=65, https_extra=True, armed=True)
        g.schreib("run_state.json", {"start": time.time() - 4000, "up": 60, "clean": False, "streak": 1})
        vorher = open(os.path.join(g.daten, NAME)).read()
        nobody = os.geteuid() == 0 and not voll               # root may write everywhere
        if nobody:
            for w, _d, fs in os.walk(g.tmp):
                for f in [w] + [os.path.join(w, x) for x in fs]:
                    os.chown(f, 65534, 65534)
        if not voll:
            for f in os.listdir(g.daten):
                os.chmod(os.path.join(g.daten, f), 0o444)
            os.chmod(g.daten, 0o555)
        g.start(voll=voll, nobody=nobody)
        ok(g.erste == 401 and g.code("/api/state", False) == 401 and g.code("/api/state", True) == 200, "das eigene Passwort gilt ab der ersten Antwort (ohne Anmeldung 401, mit 200)")
        ok(g.jetzt().get("notify_cooldown") == 65, "die eigenen Einstellungen sind geladen")
        s = g.json("/api/state").get("state") or {}
        ok(s.get("armed") is True or s.get("arm_state") == "armed", "der Schutz ist an, wie vor dem Start (%s)" % s.get("arm_state"))
        ok(not os.path.exists(os.path.join(g.prog, NAME)), "keine neue Einstellungsdatei im Programm-Ordner")
        p = g.punkt("datadir")
        ok(bool(p) and p["level"] == "bad", "Selbstdiagnose: roter Punkt «Einstellungs-Ordner» (%s)" % (p or {}).get("text"))
        x = g.push("Problem.*Einstellungs-Ordner", 110); time.sleep(12)
        ok(bool(x) and g.zahl() == 1, "genau eine Meldung aufs Handy (%s)" % x)
        ok(g.jetzt().get("nightvision_auto") is True and not g.push(r"Wieder da|Sicherer Start", 8), "kein sicherer Start und keine erfundene Zeit aus einer alten Notiz")
        if not voll:                                       # «voll» here also means the memory: no certificate at all
            ok((g.punkt("https") or {}).get("level") == "ok", "sichere Seite (https) geht auch ohne beschreibbaren Ordner")
        g.json("/api/arm", {"action": "arm_now"}); g.json("/api/set", {"key": "notify_cooldown", "value": 55})
        ok(g.json("/api/outbox").get("http") != 500 and g.code("/", True) == 200 and g.p.poll() is None, "Schalten und Seite gehen weiter")
        time.sleep(20)
        ok(open(os.path.join(g.daten, NAME)).read() == vorher, "die Einstellungsdatei ist unversehrt")
        if voll:
            resource.prlimit(g.p.pid, resource.RLIMIT_FSIZE, (resource.RLIM_INFINITY, resource.prlimit(g.p.pid, resource.RLIMIT_FSIZE)[1]))
        else:
            os.chmod(g.daten, 0o755)
        ok(warte(lambda: g.punkt("datadir") is None, 60), "wieder Platz: der rote Punkt ist weg")
        ok(not [f for f in os.listdir(g.daten) if f.endswith(".pem")], "kein halbes Zertifikat zurückgeblieben")
        ok(warte(lambda: g.lies()["cfg"].get("notify_cooldown") == 55, 40), "und die Änderung ist gespeichert")
        ok(g.ende(), "kein Absturz im Protokoll")
    finally:
        g.weg()


def t_ordner(datei):
    tmp = tempfile.mkdtemp(prefix="mw_start_ordner_")
    os.environ["MOTIONWATCH_HOME"] = os.path.join(tmp, "home")
    ns = {"__name__": "mw_start_test", "__file__": os.path.join(tmp, "prog", os.path.basename(datei))}
    os.makedirs(os.path.join(tmp, "prog"))
    z = os.path.join(os.path.dirname(datei), os.path.basename(datei).replace("webcam_bewegung_", "moveeye_daten_").replace(".py", ".zip"))
    if os.path.isfile(z):
        shutil.copy(z, os.path.join(tmp, "prog"))
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, RG = ns["CFG"], ns["RUNGUARD"]
    try:
        auf = open

        def zu(p, mode="r", *a, **k):                        # writing into «zu» fails, whoever runs the test
            if str(p).startswith(os.path.join(tmp, "zu")) and any(x in mode for x in "wax+"):
                raise OSError(30, "Read-only file system", str(p))
            return auf(p, mode, *a, **k)
        d = os.path.join(tmp, "zu"); os.makedirs(d)
        ns["open"] = zu
        ok(ns["set_data_dir"](d) == os.path.join(tmp, "prog"), "neuer Start ohne Einstellungen, Ordner nicht beschreibbar: Programm-Ordner wie bisher")
        with auf(os.path.join(d, NAME), "w") as f:
            json.dump({"cfg": {"notify_cooldown": 44}}, f)
        ok(ns["set_data_dir"](d) == d, "mit Einstellungen: der Ordner bleibt")

        e = os.path.join(tmp, "lesefehler"); os.makedirs(e)
        for n, v in ((NAME, 11), ("motionwatch_settings.backup.json", 43)):
            with auf(os.path.join(e, n), "w") as f:
                json.dump({"cfg": {"notify_cooldown": v}}, f)
        ns["set_data_dir"](e)

        def kaputt(p, mode="r", *a, **k):
            if str(p) == os.path.join(e, NAME) and mode == "r":
                raise OSError(5, "Input/output error", str(p))
            return auf(p, mode, *a, **k)
        ns["open"] = kaputt
        ns["load_settings"]()
        ok(CFG["notify_cooldown"] == 43, "Einstellungsdatei nicht lesbar: die Sicherungskopie gilt")
        ns["open"] = auf

        # a safe start, then a mode, the simulation and an import in the same run
        ns["set_data_dir"](os.path.join(tmp, "home")); CFG.update(EIGEN); CFG.update(notify_on=False, mode="", mode_prev={})
        ns["load_settings"]()
        with auf(os.path.join(ns["DATA_DIR"], "run_state.json"), "w") as f:
            json.dump({"start": time.time() - 90, "up": 30, "clean": False, "streak": 1}, f)
        ns["run_guard_start"]()
        cfg = lambda: ns["settings_data"]()["cfg"]
        anders = lambda c: {k: c.get(k) for k in EIGEN if c.get(k) != EIGEN[k]}
        ok(CFG["ai_enabled"] is False and not anders(cfg()), "sicherer Start: gespeichert werden die eigenen Werte (%s)" % anders(cfg()))
        # the window: «Verstanden» stands under the hint and confirms it (the text field is a stand-in, no tkinter needed)
        txt, tasten = [], {}

        class Feld:
            def insert(self, _wo, t, _tags=()):
                txt.append(t)

            def tag_bind(self, tag, ev, fn):
                tasten[(tag, ev)] = fn

            def yview(self):
                return (0.0, 1.0)

            def __getattr__(self, _n):
                return lambda *a, **k: True
        CFG["lang"] = "de"
        fenster = type("Fenster", (), {"h_text": Feld(), "_h_sig": None, "root": None, "_update_health": lambda self: None})()
        ns["_fx_tk_update_health"](fenster)
        ok("\n✓ Verstanden" in txt and CFG["safe_note"] is True, "Pi-Fenster: «✓ Verstanden» unter dem Hinweis")
        tasten[("safe_ok", "<Button-1>")](None)
        ok(CFG["safe_note"] is False, "Pi-Fenster: Antippen bestätigt den Hinweis")
        CFG["mode_prev"] = dict({k: CFG[k] for k in EIGEN}, _seq=time.time())      # what a mode switched on now keeps to give back
        ok(not anders(cfg()["mode_prev"]), "ein jetzt gewählter Modus gibt später die eigenen Werte zurück")
        CFG["mode_prev"] = {}
        ns["simprof_on"](); CFG["ai_enabled"] = True; ns["simprof_off"]()
        ok(CFG["ai_enabled"] is False and not anders(cfg()), "Simulator an und aus: weiter geschont, die eigenen Werte bleiben")
        ns["import_settings"]({"cfg": {"ai_enabled": False, "patrol": False}})
        ok(cfg()["ai_enabled"] is False and cfg()["patrol"] is False, "eingelesene Einstellungen gelten")
    finally:
        os.environ.pop("MOTIONWATCH_HOME", None); shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Start nach Stromausfall")
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="ordner,sicher,uhr,nurlese,voll")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):      # nothing of this test goes out
        os.environ[k] = "http://127.0.0.1:9"
    for n in a.nur.split(","):
        print("== %s (%s)" % (n, os.path.basename(datei)), flush=True)
        t0 = time.time()
        try:
            {"ordner": t_ordner, "sicher": t_sicher, "uhr": t_uhr, "nurlese": lambda d: t_ordner_zu(d, False), "voll": lambda d: t_ordner_zu(d, True)}[n](datei)
        except Exception as e:                               # an old version without the new functions: red, the other parts still run
            ok(False, "%s: %s: %s" % (n, type(e).__name__, e))
        print("   %.0f s" % (time.time() - t0), flush=True)
    print("Start-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)), flush=True)
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
