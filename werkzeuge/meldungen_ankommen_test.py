#!/usr/bin/env python3
"""Test «Meldungen kommen auch bei schwachem Netz an» (MoveEye Teile 060, 100, 140) – ohne Internet, ohne Hardware.

  Die gebaute Datei wird geladen, die Meldungen gehen über die echten Wege an einen eigenen Empfänger auf 127.0.0.1:
    A  Alarm mit Bild: langsames Netz / Bild abgelehnt -> der Text allein kommt sofort, genau EIN lauter Alarm, das Bild danach
       still (ntfy, Telegram); gutes Netz = wie immer eine Nachricht mit Bild; eigener Webhook = nie eine zweite Nachricht
    B  Postausgang: Alarm mit Bild wartet -> später EINE Nachricht mit Bild («verspätet, von …»); ist das Netz dann zu langsam
       für das Bild, ein Text und das Bild still
    C  «Strom weg», «Strom wieder da», «Akku fast leer», «fährt herunter»: 3 Versuche, Postausgang, Uhrzeit dabei; das Ausschalten wartet nicht darauf
    D  Wächter bei laufendem Schutz: KI lädt nicht, Uhr falsch (mit Ruhezeit / Zeitplan), Wärmebild gestört (mit Wärme-Bestätigung)
    E  Kein Platz auf der Karte: die letzten 20 Alarme warten im Arbeitsspeicher und kommen je einmal an

  python3 werkzeuge/meldungen_ankommen_test.py [--datei X.py] [--nur A,D]
"""
import argparse
import base64
import errno
import glob
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import types
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER, GUT = [], []
JPG = b"\xff\xd8" + os.urandom(400_000) + b"\xff\xd9"


def ok(cond, was):
    print(("  ok    " if cond else "  FEHLER ") + was, flush=True)
    (GUT if cond else FEHLER).append(was)
    return bool(cond)


def dec(v):
    m = re.fullmatch(r"=\?UTF-8\?B\?([A-Za-z0-9+/=]+)\?=", str(v or ""))
    return base64.b64decode(m.group(1)).decode() if m else str(v or "")


def warte(f, s):
    t0 = time.time()
    while not f() and time.time() - t0 < s:
        time.sleep(0.02)
    return bool(f())


class Empfaenger:
    """small HTTP server; only messages that arrived completely count. plan: one word per picture message
    («slow» 8 KB/s, «413»), empty = accept. all: the same for every message («hang» no answer, «500»)"""
    def __init__(self, port=0, tls=None):
        self.tls = tls
        self.got, self.plan, self.all, self.n = [], [], "", 0
        self.s = socket.socket()
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
        self.s.bind(("127.0.0.1", port)); self.s.listen(50)
        self.port = self.s.getsockname()[1]
        threading.Thread(target=self.lauf, daemon=True).start()

    def zu(self):
        try:
            self.s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.s.close()

    def lauf(self):
        while True:
            try:
                c, _a = self.s.accept()
            except OSError:
                return
            threading.Thread(target=self.eine, args=(c,), daemon=True).start()

    def eine(self, c):
        try:
            if self.tls:
                c = self.tls.wrap_socket(c, server_side=True)
            self.n += 1
            buf = b""
            while b"\r\n\r\n" not in buf:
                d = c.recv(2048)
                if not d:
                    return
                buf += d
            kopf, body = buf.split(b"\r\n\r\n", 1)
            z = kopf.decode("latin-1").split("\r\n")
            h = {k.strip().lower(): v.strip() for k, v in (x.split(":", 1) for x in z[1:])}
            n = int(h.get("content-length") or 0)
            wie = self.all or (self.plan.pop(0) if n > 50_000 and self.plan else "")
            if wie == "413":
                c.sendall(b"HTTP/1.1 413 Too Large\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                while len(body) < n and (d := c.recv(65536)):
                    body += d
                return
            while len(body) < n:
                d = c.recv(4096 if wie == "slow" else 65536)
                if not d:
                    return
                body += d
                if wie == "slow":
                    time.sleep(0.05 if len(body) > 300_000 else 0.25)
            if wie == "hang":
                time.sleep(60)
                return
            if wie == "500":
                self.got.append({"pfad": z[0], "h": h, "body": body, "t": time.time(), "nein": True})
                c.sendall(b"HTTP/1.1 500 no\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                return
            self.got.append({"pfad": z[0], "h": h, "body": body, "t": time.time()})
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}")
        except OSError:
            pass
        finally:
            c.close()


def ist_bild(x):
    return len(x["body"]) > 50_000


def ist_still(x):
    return x["h"].get("priority") in ("low", "min", "1", "2") or b'name="disable_notification"\r\n\r\ntrue' in x["body"]


def text_von(x):
    return dec(x["h"].get("title")) + " | " + (dec(x["h"].get("message")) if ist_bild(x) else x["body"].decode("utf-8", "replace"))


class Lauf:
    def __init__(self, datei):
        self.home = tempfile.mkdtemp(prefix="mw_meld_")
        os.environ["MOTIONWATCH_HOME"] = self.home
        ns = self.ns = {"__name__": "mw_meldungen_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        self.logs = []
        ns["log_event"] = lambda kind, msg, *x, **k: self.logs.append(str(msg))
        ns["save_settings"] = lambda *a, **k: None
        ns["_ntp_synced"] = lambda: False
        # waiting times of the program 50 x faster (the limits of the network stay real)
        self.zeit = types.SimpleNamespace(**{k: getattr(time, k) for k in dir(time) if not k.startswith("__")})
        self.zeit.sleep = lambda s: time.sleep(max(0.01, s / 50.0))
        ns["time"] = self.zeit
        self.C, self.S = ns["CFG"], ns["STATE"]
        self.C.update(lang="de", notify_on=True, main_push_on=True, notify_type="ntfy", push_pics="with", push_home_pics=False, sim_on=False,
                      quiet_on=False, webpush_on=False, sms_on=False, email_on=False, pushover_on=False, users=[], public_url="", push_pause={},
                      ntfy_topics_on=False, msg_icons=True, push_clip=False, ups_push=True, tamper_power=False, ups_shutdown_pct=8,
                      weekrep_on=False)                      # the weekly report (Sunday from 18:00) would count as a second message
        self.S["net"] = {"online": True}
        self.n = ns["Notifier"]()
        ns["WATCH_REF"]["w"] = types.SimpleNamespace(notifier=self.n, netmon=types.SimpleNamespace(recheck=False), frame_out=None, writer=None)
        self.box = ns["_outbox_dir"]()

    def an(self, e, art="ntfy"):
        self.C.update(notify_type=art, notify_url="http%s://127.0.0.1:%d/probe" % ("s" if e.tls else "", e.port), telegram_token="1:x", telegram_chat="1")
        self.ns["TELEGRAM_API"] = "http://127.0.0.1:%d" % e.port

    def tls(self):
        """a certificate of its own for 127.0.0.1, trusted only in this test"""
        k, z = os.path.join(self.home, "t.key"), os.path.join(self.home, "t.crt")
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", k, "-out", z, "-days", "2", "-subj", "/CN=127.0.0.1",
                        "-addext", "subjectAltName=IP:127.0.0.1"], check=True, capture_output=True)
        os.environ["SSL_CERT_FILE"] = z
        urllib.request._opener = None                       # it remembers the old certificates
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        c.load_cert_chain(z, k)
        return c

    def alarm(self, jpg=JPG, warten=False):
        p = {"event": "person", "persons": 1, "time": "2026-12-26T02:14:00", "snapshot": None, "rain": False, "wind": "", "source": "x", "link": ""}
        th = threading.Thread(target=self.n._dispatch, args=(p, jpg, "a.jpg"), daemon=True)
        th.t0 = time.time()
        th.start()
        if warten:
            th.join(60)
        return th

    def karte(self):
        return sorted(os.listdir(self.box)) if os.path.isdir(self.box) else []

    def ausgang_an(self):
        if not getattr(self, "aus", None):
            self.aus = threading.Thread(target=self.ns["outbox_loop"], daemon=True)
            self.aus.start()

    # ---------------------------------------------------------------------------------------------------------------------
    def a(self):
        print("A  Alarm mit Bild")
        e = Empfaenger(); self.an(e)
        self.alarm(warten=True)
        ok(len(e.got) == 1 and ist_bild(e.got[0]) and e.got[0]["h"].get("priority") == "high", "gutes Netz: eine Nachricht, laut, mit Bild")
        for art, tls in (("ntfy", None), ("ntfy", self.tls()), ("telegram", None)):      # reads slowly, but all the time (every single step is quick)
            e = Empfaenger(tls=tls); self.an(e, art); e.plan = ["slow"] * (4 if art == "ntfy" else 1)
            th = self.alarm()
            art += " (https)" if tls else ""
            warte(lambda: e.got, 40)
            t = e.got[0]["t"] - th.t0 if e.got else 99
            ok(e.got and not ist_bild(e.got[0]) and t < 10, "%s, das Bild tröpfelt: der Text ist nach %.1f s da (höchstens 10)" % (art, t))
            th.join(60); time.sleep(6)                          # what still waited in the computer must not arrive any more
            laut = [x for x in e.got if not ist_still(x)]
            ok(len(laut) == 1, "%s: genau ein lauter Alarm (%d)" % (art, len(laut)))
            bild = [x for x in e.got if ist_bild(x)]
            ok(len(bild) == 1 and ist_still(bild[0]) and len(e.got) == 2, "%s: das Bild kommt danach still (%d Nachrichten)" % (art, len(e.got)))
            if art == "ntfy (https)":
                art = "ntfy"
            if art == "ntfy" and bild:
                ok("Bild zum Alarm" in text_von(bild[0]) and "02:14" in text_von(bild[0]) and not bild[0]["h"].get("actions"), "Bild mit Uhrzeit, ohne Knöpfe (%s)" % text_von(bild[0]))
        e = Empfaenger(); self.an(e); e.plan = ["413", "413", "413"]
        th = self.alarm(warten=True)
        t = e.got[0]["t"] - th.t0 if e.got else 99
        ok(len(e.got) == 1 and not ist_bild(e.got[0]) and t < 3, "Bild abgelehnt: Text sofort, nur einmal (%.1f s, %d Nachrichten)" % (t, len(e.got)))
        self.C["push_pics"] = "text"; e = Empfaenger(); self.an(e)
        self.alarm(warten=True)
        ok(len(e.got) == 1 and not ist_bild(e.got[0]), "«nur Text»: eine Nachricht, kein Bild danach")
        self.C["push_pics"] = "with"
        e = Empfaenger(); self.an(e, "webhook"); e.all = "500"
        threading.Timer(0.05, lambda: setattr(e, "all", "")).start()
        self.alarm(warten=True); time.sleep(0.3)
        gut = [x for x in e.got if not x.get("nein")]
        ok(len(gut) == 1 and json.loads(gut[0]["body"])["event"] == "person", "eigener Webhook: genau eine Nachricht (%d)" % len(gut))

    def b(self):
        print("B  Postausgang")
        for langsam in (False, True):
            self.b1(langsam)

    def b1(self, langsam):
        shutil.rmtree(self.box, ignore_errors=True)
        e = Empfaenger(); self.an(e); e.zu()
        self.alarm(warten=True)
        ok(len(self.karte()) == 2, "ohne Netz: Alarm und Bild liegen auf der Karte (%s)" % len(self.karte()))
        e = Empfaenger(e.port)
        if langsam:
            e.plan = ["slow"]
        self.ausgang_an()
        warte(lambda: len(e.got) >= (2 if langsam else 1), 25); time.sleep(3)
        if not langsam:
            ok(len(e.got) == 1 and ist_bild(e.got[0]) and not ist_still(e.got[0]) and "verspätet, von 02:14" in text_von(e.got[0]),
               "später, gutes Netz: genau eine Nachricht, mit Bild und Uhrzeit (%d)" % len(e.got))
            ok(not self.karte() and self.ns["outbox_count"]() == 0, "nichts bleibt liegen")
            return
        laut = [x for x in e.got if not ist_still(x)]
        ok(len(laut) == 1 and not ist_bild(laut[0]) and "verspätet, von 02:14" in text_von(laut[0]), "später, langsames Netz: ein Text mit Uhrzeit (%s)" % [text_von(x)[:70] for x in laut])
        ok(len(e.got) == 2 and ist_bild(e.got[1]) and ist_still(e.got[1]), "danach das Bild, still (%d Nachrichten)" % len(e.got))
        ok(not self.karte() and self.ns["outbox_count"]() == 0, "nichts bleibt liegen")

    def akku(self):
        bm = self.ns["BatteryMonitor"].__new__(self.ns["BatteryMonitor"])
        bm._on_batt = False
        self.C["batt_warned"] = False
        return bm

    def c(self):
        print("C  Strom und Akku")
        ns = self.ns
        ns["RUNGUARD"]["t0"] = time.time() - 9999
        ns["is_armed"] = lambda: False
        for was, pct, wort in (("Strom weg", 60, "Stromausfall"), ("Strom wieder da", 61, "Strom wieder da"), ("Akku fast leer", 12, "Akku 12 %")):
            e = Empfaenger(); self.an(e); e.all = "500"
            bm = self.akku()
            if pct < 20:
                bm._on_batt = True
            if was == "Strom wieder da":
                bm._on_batt = True
            bm.ups_events(7.0, pct, 1.0, was != "Strom wieder da", True)
            ok(warte(lambda: len(e.got) >= 3, 5), "%s: 3 Versuche (%d)" % (was, len(e.got)))
            ok(warte(lambda: any(f.endswith(".json") for f in self.karte()), 3), "%s: wartet im Postausgang" % was)
            time.sleep(0.3); e.all = ""
            self.ausgang_an()
            gut = lambda: [x for x in e.got if not x.get("nein")]
            warte(gut, 10); time.sleep(2.5)
            ok(len(gut()) == 1 and wort in text_von(gut()[0]) and re.search(r"verspätet, von \d\d:\d\d$", text_von(gut()[0])),
               "%s: kommt später genau einmal, mit Uhrzeit (%s)" % (was, [text_von(x) for x in gut()]))
            ok(gut() and gut()[0]["h"].get("priority") == "default", "%s: im Ton weiter eine Info" % was)
        e = Empfaenger(); self.an(e); e.all = "hang"
        aus = []
        ns["power_action"] = lambda a, **k: (aus.append(time.time()), (True, ""))[1]
        bm = self.akku(); bm._on_batt = True; self.C["batt_warned"] = True
        t0 = time.time()
        for _ in range(3):
            bm.ups_events(6.0, 5, 0.1, True, True)
        ok(len(aus) == 1 and aus[0] - t0 < 0.5, "fährt herunter: das Ausschalten wartet nicht auf das Senden (%.2f s)" % (aus[0] - t0 if aus else 99))
        ok(warte(lambda: any(f.endswith(".json") for f in self.karte()), 1.5), "fährt herunter: liegt schon auf der Karte, während noch gesendet wird")
        ok(ns["outbox_count"]() == 0, "… und der Postausgang sendet sie nicht gleichzeitig")
        e2 = Empfaenger(); self.an(e2)                         # good network: goes out once, nothing stays
        warte(lambda: e2.got, 40); time.sleep(2.5)
        ok(len(e2.got) == 1 and "Akku leer" in text_von(e2.got[0]) and not self.karte(), "fährt herunter: genau einmal, Karte leer (%s)" % [text_von(x) for x in e2.got])
        lang = []
        for L in ("de", "fr", "it", "rm", "en"):
            self.C["lang"] = L
            for k_, kw in (("Power cut – running on the battery ({pct} %)", {"pct": 100}), ("Power back – battery {pct} %", {"pct": 100}), ("Battery empty – the Pi shuts down cleanly", {}),
                           ("Battery almost empty: about {pct} % ({hours:.1f} h) left – please charge or swap", {"pct": 20, "hours": 12.5})):
                x = ns["push_short"]({"event": "info", "text": ns["trf"](k_, **kw), "info_title": "", "time": "2026-12-26T03:33:00", "late": True})["text"]
                if not x.endswith("03:33"):
                    lang.append((L, x))
        self.C["lang"] = "de"
        ok(not lang, "Uhrzeit nie abgeschnitten, 5 Sprachen (%s)" % lang)

    def d(self):
        print("D  Wächter")
        ns, C, S = self.ns, self.C, self.S
        self.an(Empfaenger())

        class Ende(BaseException):
            pass

        def lauf(schritte, vor):
            """the real guard_watch_loop, one round = 30 s; vor(i) sets the state of round i -> [(round, title)]"""
            uhr, rund, weg = [1_800_000_000.0], [-1], []
            alt, ich = ns["time"], threading.current_thread()
            z = ns["time"] = types.SimpleNamespace(**vars(self.zeit))
            z.time = lambda: uhr[0]

            def schlaf(s):
                if threading.current_thread() is not ich:        # helpers of the program: real time
                    return time.sleep(s)
                uhr[0] += s
                if s in (30, 90):
                    rund[0] += 1
                    if rund[0] >= schritte:
                        raise Ende()
                    S["fps"] = 10; ns["HEART"]["t"] = uhr[0]
                    vor(rund[0])
            z.sleep = schlaf
            w = types.SimpleNamespace(notifier=types.SimpleNamespace(
                alert=lambda title, text, frame=None, **k: weg.append((rund[0], title + " | " + text)),
                info=lambda text, **k: weg.append((rund[0], "ok " + text))))
            w0, ns["WATCH_REF"]["w"] = ns["WATCH_REF"]["w"], w
            ns["GUARD_WATCH"].update(bad={}, last_push={})
            if "told" in ns["GUARD_WATCH"]:
                ns["GUARD_WATCH"]["told"] = set()
            try:
                ns["guard_watch_loop"]()
            except Ende:
                pass
            finally:
                ns["time"] = alt; ns["WATCH_REF"]["w"] = w0
            return weg

        def grund(**k):
            C.update(quiet_on=False, alarm_heat_fusion=False, thermal_source="", record=False)
            S.update(ai_status="ready", thermal="off", time_status="ok", notify_status="", supply={}, battery={}, disk={}, cpu_temp=40)
            ns["SCHEDULES"][:] = []; ns["AI_MODEL"].update(busy=False, msg="")
        ns["is_armed"] = lambda: True
        hat = lambda r, wort: [x for x in r if wort in x[1]]
        grund()
        ok(not lauf(10, lambda i: None), "alles gut: keine Meldung")
        for st in ("load error", "no model files"):
            r = lauf(10, lambda i: S.update(ai_status=st))
            ok(len(hat(r, "KI")) == 1, "KI lädt nicht (%s): eine Meldung (%s)" % (st, [x[1][:70] for x in r]))
        ns["AI_MODEL"]["busy"] = True
        ok(not lauf(10, lambda i: S.update(ai_status="no model files")), "KI lädt gerade herunter: kein Fehler")
        grund()
        for st in ("waiting for movement (profile)", "PC · 40 ms", "off", "demo"):
            ok(not lauf(6, lambda i: S.update(ai_status=st)), "KI «%s»: keine Meldung" % st)
        grund(); S["time_status"] = "could not set the clock: x"
        ok(not lauf(6, lambda i: None), "Uhr falsch, ohne Ruhezeit und Zeitplan: keine Meldung")
        C["quiet_on"] = True
        ok(len(hat(lauf(6, lambda i: None), "Uhr")) == 1, "Uhr falsch mit Ruhezeit: eine Meldung")
        C["quiet_on"] = False; ns["SCHEDULES"][:] = [{"enabled": True}]
        ok(len(hat(lauf(6, lambda i: None), "Uhr")) == 1, "Uhr falsch mit Zeitplan: eine Meldung")
        ns["_ntp_synced"] = lambda: True
        ok(not lauf(6, lambda i: None), "Uhr inzwischen vom Internet gestellt: keine Meldung")
        ns["_ntp_synced"] = lambda: False
        grund(); C["thermal_source"] = "senxor"
        stoer = lambda i: S.update(thermal="connecting…" if i % 3 == 2 else "no picture: MI48")
        ok(not lauf(10, stoer), "Wärmebild gestört ohne Wärme-Bestätigung: keine Meldung")
        C["alarm_heat_fusion"] = True
        r = lauf(12, stoer)
        ok(len(hat(r, "Wärme")) == 1 and len(r) == 1, "Wärmebild gestört mit Wärme-Bestätigung: eine Meldung, auch wenn es dauernd neu verbindet (%s)" % [x[1][:80] for x in r])
        ok(not lauf(10, lambda i: S.update(thermal="connected")), "Wärmebild da: keine Meldung")
        r = lauf(6 * 120 + 40, lambda i: S.update(thermal="connected" if i % 10 > 6 else "no picture: MI48"))
        a_ = [x[0] for x in r if not x[1].startswith("ok ")]
        ok(len(a_) == 2 and (a_[1] - a_[0]) * 30 >= 6 * 3600, "wackelt das Wärmebild: frühestens nach 6 Stunden wieder (Runden %s)" % a_)
        ns["is_armed"] = lambda: False
        ok(not lauf(10, stoer), "Schutz aus: keine Meldung")
        grund()

    def e(self):
        print("E  Kein Platz auf der Karte")
        ns = self.ns
        voll = [True]

        def auf(p, mode="r", *a, **k):
            if voll[0] and "outbox" in str(p) and "w" in mode:
                raise OSError(errno.ENOSPC, "No space left on device")
            return open(p, mode, *a, **k)
        ns["open"] = auf
        e = Empfaenger(); self.an(e); e.zu()
        for i in range(22):
            ns["outbox_add"]({"event": "tamper", "persons": 0, "time": "2026-12-26T04:%02d:00" % i, "text": "Probe %02d" % i, "info_title": "{name}: x",
                              "link": ""}, JPG, "a.jpg")
            time.sleep(0.003)
        ok(ns["outbox_count"]() == 20 and not self.karte(), "die letzten 20 warten im Arbeitsspeicher (%d)" % ns["outbox_count"]())
        e = Empfaenger(e.port)
        self.ausgang_an()
        warte(lambda: len(e.got) >= 20, 15); time.sleep(3)
        nr = [int(m.group(1)) for m in (re.search(r"Probe (\d\d)", text_von(x)) for x in e.got) if m]
        ok(nr == list(range(2, 22)), "alle 20 kommen an, der Reihe nach, je einmal (%s)" % nr)
        ok(ns["outbox_count"]() == 0, "danach wartet nichts mehr")
        voll[0] = False; ns.pop("open")


def nur_hier():
    """nothing leaves this computer"""
    conn = socket.socket.connect

    def connect(self, addr):
        if self.family in (socket.AF_INET, socket.AF_INET6) and not str(addr[0]).startswith(("127.", "::1", "localhost")):
            raise ConnectionRefusedError("Test: kein Internet")
        return conn(self, addr)
    socket.socket.connect = connect
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
        os.environ.pop(k, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="A,B,C,D,E")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                              key=lambda f: [int(x) for x in re.findall(r"\d+", os.path.basename(f))])[-1])
    print("Meldungen-Test ·", os.path.basename(datei), flush=True)
    nur_hier()
    sys.argv[1:] = []                                        # the program reads its own arguments (health_check)
    la = Lauf(datei)
    for t in a.nur.split(","):
        try:
            getattr(la, t.strip().lower())()
        except Exception:
            traceback.print_exc()
            ok(False, "Teil %s abgebrochen" % t)
    print("\n%d gut, %d Fehler" % (len(GUT), len(FEHLER)))
    for f in FEHLER:
        print("  - " + f)
    shutil.rmtree(la.home, ignore_errors=True)
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
