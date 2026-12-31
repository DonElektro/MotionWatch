#!/usr/bin/env python3
"""Test «zwei Simulator-Linien mit eigenem Code» (Besitzer 22.12.2026, Teile 180 / 639zzzzzzzzzzzzzh) gegen ein LAUFENDES MoveEye.

Startet MoveEye (--headless, eigener Einstellungs-Ordner) und zwei nachgebaute Simulatoren (Sockets, gleiches Protokoll wie
simulator3d/scripts/tunnel.gd: «MWTUN1 <Code> <Start-Prozess>», «GO <Port>»), je von einer eigenen Adresse (127.0.0.2 / 127.0.0.3):
  1. eigener Code je Linie, nie gleich; falscher Code und Unsinn (auch nicht-ASCII) abgelehnt, der Empfang läuft weiter
  2. der erste Simulator wird genommen, der zweite nur «bereit»; Name «Computername» + Linie überall
  3. gleicher Code zweimal: der andere Computer wird abgelehnt («NO BUSY»), der benutzte bleibt; gleicher PC: das neuere Fenster gilt
  4. Umschalten unter Last (Bildströme, Befehle): nach jedem Wechsel bekommt der alte keinen Befehl und keine Bild-Anfrage mehr, die
     Bilder kommen vom neuen; nie zwei gleichzeitig
  5. Ausfall: nur gemeldet, kein Wechsel; kommt er zurück, läuft er weiter
  6. Neustart von MoveEye merkt sich die Wahl, auch wenn der andere zuerst da ist
  7. Codes tauschen; neuer Code trennt nur diese Linie; Tunnel aus trennt beide
  8. Codes nur für den Administrator und nie im Protokoll
  8b. (--browser) Hauptseite, Pop-up «Simulator wählen», Seite Verbindung auf Handy und iPad: Name + Linie, Codes, Antippen wechselt, Streifen
  9. Start mit Einstellungen von vor den Linien (nur «tunnel_code», Tunnel in Gebrauch): läuft unverändert auf Linie 1

  python3 werkzeuge/sim_linien_test.py [--datei webcam_bewegung_X_Y_Z.py] [--port 5327] [--wechsel 24] [--browser] [--bilder ORDNER]
Ende: «Sim-Linien-Test OK» (Exit 0) oder die Fehler (Exit 1).
"""
import argparse
import base64
import glob
import json
import os
import re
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

import cv2
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = "Linien-" + base64.b16encode(os.urandom(5)).decode().lower()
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


class Sim:
    """ein nachgebauter Simulator: hält Leitungen zu MoveEye bereit und beantwortet Anfragen (ein Bild in einer Farbe)"""
    ZAHL = 0

    def __init__(self, host, ip, bgr, start=None):
        Sim.ZAHL += 1
        self.host, self.ip = host, ip
        self.pid = 1000 + Sim.ZAHL
        self.inst = f"{start or int(time.time()) + Sim.ZAHL}-{self.pid}"
        img = np.zeros((360, 640, 3), np.uint8); img[:] = bgr
        self.jpg = cv2.imencode(".jpg", img)[1].tobytes()
        self.code = ""; self.an = False; self.antwort = []; self.anfragen = []; self.socks = set(); self.lock = threading.Lock()
        self.bereit = 0; self.zu = 0.0

    def ein(self, code):
        self.aus(); self.code = code; self.an = True; self.lauf = object(); self.antwort = []
        for _ in range(8):
            threading.Thread(target=self._leitung, args=(self.lauf,), daemon=True).start()

    def aus(self):
        self.an = False; self.lauf = None
        with self.lock:
            zz = list(self.socks)
        for z in zz:
            try:
                z.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def _leitung(self, lauf):
        while self.lauf is lauf:
            s = None
            try:
                s = socket.create_connection(("127.0.0.1", 8766), timeout=5, source_address=(self.ip, 0))
                with self.lock:
                    self.socks.add(s)
                s.sendall(f"MWTUN1 {self.code} {self.inst}\n".encode())
                a = self._zeile(s); self.antwort.append(a)
                if a != "OK":
                    time.sleep(0.4); continue
                self.bereit += 1
                s.settimeout(45)
                try:
                    go = self._zeile(s)
                finally:
                    self.bereit -= 1
                if go.startswith("GO "):
                    # wie tunnel.gd: sofort eine neue bereite Leitung, während diese läuft
                    threading.Thread(target=self._http, args=(s, int(go[3:])), daemon=True).start(); s = None
            except OSError:
                time.sleep(0.2)
            finally:
                if s is not None:
                    self._weg(s)

    def _weg(self, s):
        with self.lock:
            self.socks.discard(s)
        s.close()

    @staticmethod
    def _zeile(s):
        b = b""
        while not b.endswith(b"\n"):
            c = s.recv(1)
            if not c:
                raise OSError("zu")
            b += c
        return b.decode().strip()

    def _http(self, s, port):
        try:
            b = b""
            while b"\r\n\r\n" not in b:
                d = s.recv(65536)
                if not d:
                    return
                b += d
            kopf, _, rest = b.partition(b"\r\n\r\n")
            weg = kopf.split(b" ")[1].decode()
            m = re.search(rb"(?i)content-length: *(\d+)", kopf)
            while m and len(rest) < int(m.group(1)):
                d = s.recv(65536)
                if not d:
                    return
                rest += d
            eintrag = {"t": time.time(), "weg": weg.split("?")[0], "ende": 0.0, "d": rest if weg.startswith("/state") else b""}
            self.anfragen.append(eintrag)
            typ, out, code = "application/json", b"{}", 200
            if port != 8765:
                code = 404
            elif weg.startswith("/info"):
                out = json.dumps({"v": 1, "name": "MoveEye Sim 3.121.0", "version": "3.121.0", "host": self.host, "sensors": [],
                                  "cameras": [{"id": 0, "name": "Kopf", "w": 640, "h": 360, "fps": 10, "fov_h": 66.0, "fov_v": 41.0}]}).encode()
            elif weg.startswith("/state"):
                out = json.dumps({"pid": self.pid, "dark": False, "ambient_c": 15.0, "pc_cpu": 12.0, "events_last": 0}).encode()
            elif ".mjpg" in weg:
                s.sendall(b"HTTP/1.0 200 OK\r\nContent-Type: multipart/x-mixed-replace; boundary=mwsimframe\r\n\r\n")
                while True:
                    s.sendall(b"--mwsimframe\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(self.jpg) + self.jpg + b"\r\n")
                    eintrag["ende"] = time.time(); time.sleep(0.1)
            elif weg.startswith("/view.jpg"):
                typ, out = "image/jpeg", self.jpg
            else:
                code = 404
            s.sendall(f"HTTP/1.0 {code} OK\r\nContent-Type: {typ}\r\nContent-Length: {len(out)}\r\n\r\n".encode() + out)
        except OSError:
            pass
        finally:
            self._weg(s)

    def zahl(self, weg, seit=0.0):
        return sum(1 for a in self.anfragen if a["weg"].startswith(weg) and a["t"] > seit)

    def benutzt_nach(self, t):
        """alles ausser der reinen Frage «wer bist du?» (/info), das nach t noch begann oder lief"""
        return [a for a in list(self.anfragen) if a["weg"] != "/info" and (a["t"] > t or a["ende"] > t)]


class MoveEye:
    def __init__(self, datei, port, cfg=None):
        self.datei, self.port = datei, port
        self.tmp = tempfile.mkdtemp(prefix="mw_linien_"); self.cfg = os.path.join(self.tmp, "mw"); os.makedirs(self.cfg)
        self.base = f"http://127.0.0.1:{port}"; self.p = None
        st = {"source": "auto", "sim_on": False, "sim_auto": True, "sim_autostart": False, "sim_autostart_v2": True, "sim_autoupd": False,
              "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "arm_delay": 0.0, "armed": False,
              "tunnel_on": True, "ai_enabled": False}
        st.update(cfg or {})
        json.dump({"cfg": st}, open(self.einst_datei(), "w"))

    def einst_datei(self):
        return os.path.join(self.cfg, "motionwatch_settings.json")

    def einst(self):
        return json.load(open(self.einst_datei()))["cfg"]

    def start(self):
        self.logf = open(os.path.join(self.tmp, "log.txt"), "a")
        self.p = subprocess.Popen([sys.executable, self.datei, "--headless", "--port", str(self.port), "--bind", "127.0.0.1", "--config", self.cfg,
                                   "--web-password", PW], stdout=self.logf, stderr=subprocess.STDOUT, cwd=self.tmp)

        def da():
            if self.p.poll() is not None:
                print(self.log()[-3000:]); sys.exit("MoveEye hat sich beendet")
            return OP.open(self.base + "/manifest.webmanifest", timeout=2).status == 200
        if not bis(da, 180, 0.5):
            sys.exit("MoveEye antwortet nicht")
        bis(lambda: self.tun()["listen"] == "ok", 20)

    def stop(self):
        if self.p:
            self.p.send_signal(signal.SIGTERM)
            try:
                self.p.wait(20)
            except subprocess.TimeoutExpired:
                self.p.kill(); self.p.wait(5)
            self.p = None; self.logf.close()

    def log(self):
        return "".join(open(x, errors="replace").read() for x in [os.path.join(self.tmp, "log.txt")]
                       + glob.glob(os.path.join(self.cfg, "**", "*.log"), recursive=True) if os.path.isfile(x))

    def req(self, pfad, daten=None, roh=False, wer=("Don", PW)):
        h = {"Authorization": "Basic " + base64.b64encode(("%s:%s" % wer).encode()).decode()}
        b = None
        if daten is not None:
            b = json.dumps(daten).encode(); h["Content-Type"] = "application/json"
        try:
            with OP.open(urllib.request.Request(self.base + pfad, data=b, headers=h), timeout=20) as a:
                d = a.read(3_000_000)
        except urllib.error.HTTPError as e:
            d = e.read(100_000)
            if roh:
                return b""
        return d if roh else json.loads(d or b"{}")

    def tun(self):
        return self.req("/api/tunnel")["tunnel"]

    def titel(self):
        return self.req("/api/sim").get("title") or {}

    def linie(self, n):
        return self.tun()["lines"][n - 1]

    def nimm(self, n):
        r = self.req("/api/sim", {"action": "use", "ip": "127.0.0.1", "port": 18765, "line": n, "lang": "de"})
        return time.time(), r


def farbe(jpg):
    img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) if jpg else None
    if img is None:
        return "?"
    m = img[60:-60, 60:-60].reshape(-1, 3).mean(axis=0)
    return "rot" if m[2] > 120 and m[0] < 100 else "blau" if m[0] > 120 and m[2] < 100 else "?"


def gruss(zeile, ip="127.0.0.9"):
    s = socket.create_connection(("127.0.0.1", 8766), timeout=5, source_address=(ip, 0))
    try:
        s.settimeout(12); s.sendall(zeile); return s.recv(20)
    except OSError:
        return b""
    finally:
        s.close()


def port_frei(p):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("0.0.0.0", p)); return True
    except OSError:
        return False
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--port", type=int, default=5327); ap.add_argument("--wechsel", type=int, default=24)
    ap.add_argument("--browser", action="store_true"); ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if not bis(lambda: port_frei(8766) and port_frei(18765), 240, 2):       # feste Ports: ein anderer Test läuft
        sys.exit("Port 8766 / 18765 ist besetzt")
    M = MoveEye(datei, a.port)
    A, B = Sim("LAPTOP", "127.0.0.2", (0, 0, 230)), Sim("HP", "127.0.0.3", (230, 0, 0))
    try:
        ablauf(M, A, B, a.wechsel)
        if a.browser:
            browser(M, A, B, a.bilder)
    finally:
        A.aus(); B.aus(); M.stop()
    if not FEHLER:
        shutil.rmtree(M.tmp, ignore_errors=True)
        altbestand(datei, a.port, A)
    print("Sim-Linien-Test OK" if not FEHLER else "FEHLER:\n  " + "\n  ".join(FEHLER), flush=True)
    sys.exit(1 if FEHLER else 0)


def ablauf(M, A, B, wechsel):
    M.start()
    print("1. Codes")
    L = M.tun()["lines"]; c1, c2 = L[0]["code"], L[1]["code"]; codes = {c1, c2}
    ok(re.fullmatch(r"\d{6}", c1) and re.fullmatch(r"\d{6}", c2) and c1 != c2 and M.tun()["code"] == c1, "zwei verschiedene Codes, der alte Platz zeigt Linie 1")
    falsch = next("%06d" % x for x in range(1000000) if "%06d" % x not in codes)
    ok(gruss(f"MWTUN1 {falsch} 1-1\n".encode()) == b"NO\n", "falscher Code: NO")
    ok(gruss("MWTUN1 ÄÖÜ€ 1-1\n".encode()) == b"NO\n" and gruss(b"\xff\xfe\x00\n") == b"NO\n", "Unsinn (nicht-ASCII): NO")
    lahm = [socket.create_connection(("127.0.0.1", 8766), timeout=5) for _ in range(5)]      # sagen nichts
    t0 = time.time()
    ok(gruss(f"MWTUN1 {falsch}\n".encode()) == b"NO\n" and time.time() - t0 < 3, "stumme Verbindungen halten die anderen nicht auf")
    for z in lahm:
        z.close()
    ok(M.titel() == {"host": "", "line": 0}, "noch nichts gewählt")

    print("2. der erste wird genommen, der zweite ist bereit")
    B.ein(c2)
    ok(bis(lambda: M.titel() == {"host": "HP", "line": 2}), f"der erste (HP, Linie 2) wird von selbst genommen ({M.titel()})")
    M.req("/api/sim", {"on": True, "confirm": True})
    ok(bis(lambda: M.req("/api/sim")["ok"] and B.zahl("/state") > 5, 20), "Simulation an: HP wird gesteuert")
    A.ein(c1)
    ok(bis(lambda: M.linie(1)["host"] == "LAPTOP" and M.linie(1)["state"] == "ready"), f"LAPTOP auf Linie 1: bereit ({M.linie(1)['state']})")
    time.sleep(11)                                   # ein ganzer 10-s-Takt (helper_tick)
    ok(M.titel() == {"host": "HP", "line": 2} and not A.benutzt_nach(0), "kein Wechsel; Linie 1 bekam nur die Frage «wer bist du?»")
    r = M.req("/api/sim")["pick"]["rows"]
    ok([(x["host"], x["line"], x["cur"], x["state"]) for x in r] == [("HP", 2, True, "run"), ("LAPTOP", 1, False, "tunnel")], f"Pop-up: zwei Zeilen ({r})")
    ok(M.req("/api/state")["state"]["sim"]["title"] == {"host": "HP", "line": 2}, "Hauptseite (/api/state): Name und Linie")

    print("3. gleicher Code zweimal")
    C = Sim("FREMD", "127.0.0.4", (0, 200, 0))
    C.ein(c2); bis(lambda: C.antwort, 5); time.sleep(1)
    T = M.tun()
    ok(C.antwort and set(C.antwort) == {"NO BUSY"}, f"anderer Computer, gleicher Code: abgelehnt ({set(C.antwort)})")
    ok(T["dupe"] and T["dupe_kind"] == "busy" and T["dupe_line"] == 2 and M.titel()["host"] == "HP", "gemeldet, HP bleibt")
    C.aus()
    alt = Sim("HP", B.ip, (0, 200, 0), start=1000)
    alt.ein(c2); bis(lambda: alt.antwort, 5); ok(set(alt.antwort) == {"NO OLD"}, f"gleicher PC, älteres Fenster: NO OLD ({set(alt.antwort)})"); alt.aus()
    neu = Sim("HP", B.ip, (230, 0, 0), start=int(time.time()) + 5000)
    n0 = len(B.antwort); t0 = time.time(); neu.ein(c2)
    ok(bis(lambda: neu.zahl("/state") > 3) and bis(lambda: "NO OLD" in B.antwort[n0:]), "gleicher PC, neueres Fenster gilt, das alte wird abgelehnt")
    ok(M.linie(1)["active"] and not A.benutzt_nach(t0), "die andere Linie ist davon nicht betroffen")
    neu.aus(); ok(bis(lambda: B.zahl("/state", time.time() - 1) > 0, 20), "neueres Fenster zu: das ältere darf wieder")

    print("4. Umschalten unter Last")
    halt = threading.Event(); last = {"n": 0, "fehl": 0}

    def strom():
        while not halt.is_set():
            try:
                h = {"Authorization": "Basic " + base64.b64encode(f"Don:{PW}".encode()).decode()}
                with OP.open(urllib.request.Request(M.base + "/sim/view.mjpg", headers=h), timeout=8) as r:
                    while not halt.is_set() and r.read1(65536):
                        last["n"] += 1
            except Exception:
                time.sleep(0.05)

    def bilder():
        while not halt.is_set():
            try:
                M.req("/sim/view.jpg", roh=True); last["n"] += 1
            except Exception:
                last["fehl"] += 1
    tt = [threading.Thread(target=f, daemon=True) for f in (strom, strom, bilder, bilder)]
    for t in tt:
        t.start()
    S = {1: (A, "rot"), 2: (B, "blau")}; n = 2; spaet = []; falsche = []; langsam = 0.0
    for i in range(wechsel):
        n = 3 - n
        t_, r = M.nimm(n)
        if r.get("ok") is False:
            FEHLER.append(f"Wechsel {i}: {r}")
        neu_, soll = S[n]; alt_, _f = S[3 - n]
        f = farbe(M.req("/sim/view.jpg", roh=True))
        if f not in (soll, "?"):
            falsche.append((i, f, soll))
        if not bis(lambda: neu_.zahl("/state", t_) > 0, 12, 0.02):
            FEHLER.append(f"Wechsel {i}: der neue wird nicht gesteuert")
        langsam = max(langsam, time.time() - t_)
        time.sleep([0.0, 0.3, 1.2][i % 3])
        spaet += [(i, a["weg"], round(max(a["t"], a["ende"]) - t_, 2)) for a in alt_.benutzt_nach(t_ + 0.25)]
    halt.set()
    ok(not spaet, f"{wechsel} Wechsel: der alte bekam nach dem Wechsel nichts mehr ({spaet[:4]})")
    ok(not falsche, f"nie ein Bild vom falschen Simulator ({falsche[:4]})")
    ok(last["n"] > 50, f"Last lief ({last}), längster Wechsel bis zum ersten Befehl {langsam:.1f} s")
    st = sorted([(x["t"], k) for k in (1, 2) for x in S[k][0].anfragen if x["weg"] == "/state"])
    ok(sum(1 for i in range(1, len(st)) if st[i][1] != st[i - 1][1]) <= wechsel + 6, "Befehle: nie abwechselnd an beide")
    M.nimm(1)
    ok(bis(lambda: farbe(M.req("/snapshot.jpg", roh=True)) == "rot", 40, 0.5), "Kopfkamera-Bild von Linie 1 (rot)")
    M.nimm(2)
    ok(bis(lambda: farbe(M.req("/snapshot.jpg", roh=True)) == "blau", 40, 0.5), "Kopfkamera-Bild von Linie 2 (blau)")
    ok(M.req("/api/sim", {"action": "use", "ip": "127.0.0.1", "port": 18765, "line": 7}).get("ok") is not False and M.titel()["line"] == 2, "unbekannte Linie: ändert nichts")

    print("5. Ausfall")
    A.anfragen.clear(); B.aus()
    ok(bis(lambda: (M.tun()["gone"] or {}).get("host") == "HP", 60, 1), "HP weg: gemeldet")
    g = M.tun()["gone"] or {}
    ok(g.get("ready") == [{"host": "LAPTOP", "line": 1}], f"der andere wird genannt ({g})")
    ok(M.titel() == {"host": "HP", "line": 2} and not A.benutzt_nach(0), "kein Wechsel, der Name bleibt")
    ok(M.req("/api/sim", {"action": "use", "ip": "127.0.0.1", "port": 18765, "line": 2, "lang": "de"}).get("ok") is False, "nicht verbundene Linie antippen: abgelehnt")
    t0 = time.time(); B.ein(c2)
    ok(bis(lambda: B.zahl("/state", t0) > 2, 25) and bis(lambda: M.tun()["gone"] is None, 15), "HP zurück: läuft weiter")

    print("6. Neustart")
    M.nimm(1); bis(lambda: A.zahl("/state", time.time() - 1) > 0)
    M.req("/api/sim", {"on": True}); time.sleep(1); M.stop(); A.aus(); time.sleep(0.5); B.anfragen.clear()
    E = M.einst(); ok(E["tunnel_line"] == 1 and E["tunnel_code"] == c1 and E["tunnel_code2"] == c2, "Wahl und Codes gespeichert")
    M.start()
    ok(bis(lambda: M.linie(2)["active"], 30), "nach dem Neustart: zuerst ist nur HP da")
    time.sleep(12)
    ok(M.titel() == {"host": "LAPTOP", "line": 1} and not B.benutzt_nach(0), f"MoveEye bleibt bei der Wahl ({M.titel()}), HP bekommt nichts")
    t0 = time.time(); A.ein(c1); ok(bis(lambda: A.zahl("/state", t0) > 2, 25), "LAPTOP kommt: wird benutzt")

    print("7. Codes tauschen, neuer Code, Tunnel aus")
    A.ein(c2); B.ein(c1)                               # beide gleichzeitig: im ersten Moment ist die andere Linie noch besetzt
    ok(bis(lambda: M.linie(1)["host"] == "HP" and M.linie(2)["host"] == "LAPTOP", 90, 0.5), f"getauscht ({[(x['line'], x['host']) for x in M.tun()['lines']]})")
    ok(bis(lambda: M.titel() == {"host": "HP", "line": 1} and B.zahl("/state", time.time() - 1) > 0, 20), "Linie 1 bleibt benutzt, die Anzeige nennt jetzt HP")
    t0 = time.time(); time.sleep(3); ok(not A.benutzt_nach(t0), "LAPTOP (Linie 2) bekommt nichts")
    j = M.req("/api/tunnel", {"new_code": 2})["tunnel"]["lines"]; codes.add(j[1]["code"])
    ok(j[1]["code"] not in (c1, c2) and j[0]["code"] == c1, "neuer Code nur für Linie 2")
    ok(bis(lambda: not M.linie(2)["active"], 5) and bis(lambda: "NO" in A.antwort, 5) and M.linie(1)["active"], "der alte Code von Linie 2 gilt sofort nicht mehr, Linie 1 läuft weiter")
    A.ein(j[1]["code"]); ok(bis(lambda: M.linie(2)["active"], 10), "mit dem neuen Code wieder da")
    M.req("/api/tunnel", {"on": False}); ok(bis(lambda: not any(x["active"] for x in M.tun()["lines"]), 5), "Tunnel aus: beide getrennt")
    M.req("/api/tunnel", {"on": True}); ok(bis(lambda: all(x["active"] for x in M.tun()["lines"]), 20), "Tunnel ein: beide wieder da")

    print("8. Codes geheim")
    ok(all(c not in json.dumps(M.req("/api/sim")) for c in codes), "/api/sim ohne Codes")
    u = M.req("/api/users", {"action": "add", "name": "Kim", "role": "family", "password": "kim-pass-1"})
    k = M.req("/api/tunnel", wer=("Kim", "kim-pass-1")); s = M.req("/api/state", wer=("Kim", "kim-pass-1"))
    if ok(bool(k.get("tunnel")) and bool(s.get("state")), f"Benutzer ohne Verwaltung angelegt ({str(u)[:80]})"):
        ok(not any(c in json.dumps([k, s]) for c in codes) and len(k["tunnel"]["lines"]) == 2, "andere Benutzer sehen die Linien, aber keinen Code")
    lg = M.log()
    ok("line 2" in lg and not any(c in lg for c in codes), "Protokoll: Verbindungen ja, Codes nie")
    ok("Traceback" not in lg, "keine Python-Fehler im Protokoll" + (lg[lg.find("Traceback"):][:900] if "Traceback" in lg else ""))


def browser(M, A, B, bilder):
    print("8b. Browser")
    from playwright.sync_api import sync_playwright
    M.nimm(1); bis(lambda: M.req("/api/sim")["ok"], 15)
    c1, c2 = (x["code"] for x in M.tun()["lines"])
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--no-proxy-server"])
        for name, w, h in (("handy", 390, 844), ("ipad", 1024, 768)):
            js = []
            ctx = br.new_context(viewport={"width": w, "height": h}, http_credentials={"username": "Don", "password": PW}, device_scale_factor=1)
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\"]')}catch(e){}"
                                "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                                "s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt{display:none!important}';document.head.appendChild(s);});")
            pg = ctx.new_page(); pg.on("pageerror", lambda e: js.append(str(e))); pg.on("dialog", lambda d: d.accept())

            def bild(n):
                if bilder:
                    os.makedirs(bilder, exist_ok=True); pg.screenshot(path=os.path.join(bilder, f"{name}_{n}.png"))
            breit = lambda: pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 1
            M.nimm(1)
            pg.goto(M.base + "/", wait_until="domcontentloaded")
            chip = lambda: pg.evaluate("(document.getElementById('b-sim')||{}).textContent || ''")
            ok(bis(lambda: "· Linie 1" in chip() and "⚠" not in chip(), 20), f"{name} Hauptseite: {chip()!r}")
            # die eine Zeile oben: in der Sim-Ansicht (639zt, moveeye-7) steht dort Name + Linie, Probleme als rotes ⚠; sonst der Streifen (138)
            oben = lambda: pg.evaluate("""() => { const da = e => e && e.offsetParent !== null && e.getBoundingClientRect().height > 8, q = s => document.querySelector(s), sv = q('#sv');
              if (sv && !sv.hidden) return [q('#sv-sim').innerText, q('#sv-top .sv-nm').textContent + (q('#sv-prob').dataset.go === 'sim' && !q('#sv-prob').hidden ? ' ⚠' : '')];
              const e = q('.mwsimbar .mwsimn'); return da(e) ? [q('.mwsimbar').innerText, e.textContent] : ['', '']; }""")
            streif = lambda: oben()[1]
            ok(bis(lambda: "· Linie 1" in streif() and "⚠" not in streif(), 20) and "SIMULATION" in oben()[0],
               f"{name} Streifen oben, sichtbar: {streif()!r}")
            ok(breit(), f"{name} Hauptseite nicht zu breit"); bild("haupt")
            pg.goto(M.base + "/sim#wahl", wait_until="domcontentloaded")
            zeilen = lambda: pg.evaluate("[...document.querySelectorAll('.sp-row')].map(r => r.innerText.replace(/\\s+/g, ' '))")
            z = bis(lambda: len(zeilen()) == 2 and all(c in " ".join(zeilen()) for c in (c1, c2)) and zeilen(), 20) or zeilen()
            ok(len(z) == 2 and "Linie 1" in z[0] and "in Gebrauch" in z[0] and "Linie 2" in z[1] and "bereit" in z[1], f"{name} Pop-up: {z}")
            bild("popup"); t0 = time.time()
            pg.click(".sp-row:not(.cur)")
            ok(bis(lambda: M.titel()["line"] == 2, 10) and bis(lambda: A.zahl("/state", t0) + B.zahl("/state", t0) > 0), f"{name} Antippen: Linie 2")
            pg.wait_for_timeout(900)
            ok(not pg.query_selector(".sp-row"), f"{name} Pop-up zu nach dem Antippen")
            pg.evaluate("mwSimPick.all()"); pg.wait_for_timeout(800)
            pg.evaluate("(d => { for (let e = document.getElementById('tun-box'); e; e = e.parentElement) if (e.tagName === 'DETAILS') e.open = true; })()")
            tx = lambda: pg.evaluate("document.getElementById('tun-box').innerText")
            ok(bis(lambda: "Linie 1" in tx() and "Linie 2" in tx() and c1 in tx() and c2 in tx(), 12), f"{name} Verbindung: beide Linien mit Code")
            fd = pg.evaluate("document.getElementById('s-found').innerText")
            ok("· Linie 1" in fd and "· Linie 2" in fd, f"{name} Liste der Simulatoren: {fd[:160]!r}")
            pg.evaluate("document.getElementById('tun-box').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(400)
            ok(breit(), f"{name} Seite Sim nicht zu breit"); bild("verbindung")
            weg = B if M.linie(2)["host"] == B.host else A; code = weg.code; weg.aus()
            bis(lambda: M.tun()["gone"], 60, 1)
            pg.goto(M.base + "/", wait_until="domcontentloaded")
            st = bis(lambda: pg.evaluate("(document.getElementById('mw-dupe')||{}).textContent"), 30) or ""
            ok("antwortet nicht" in st and "Bereit:" in st and "Linie 1" in st, f"{name} Streifen: {st!r}")
            ok(bis(lambda: "⚠" in chip() and "⚠" in streif(), 20), f"{name} Hauptseite mit ⚠: {chip()!r}"); bild("ausfall")
            weg.ein(code); bis(lambda: M.linie(2)["active"] and not M.tun()["gone"], 30, 0.5)
            ok(not js, f"{name}: keine JavaScript-Fehler {js[:2]}")
            ctx.close()
        br.close()


def altbestand(datei, port, A):
    print("9. Einrichtung von vor den Linien")
    M = MoveEye(datei, port, {"tunnel_code": "135790", "sim_url": "http://127.0.0.1:18765", "tunnel_prev_url": "http://192.0.2.7:8765", "sim_on": False})
    B = Sim("HP", "127.0.0.3", (230, 0, 0))
    try:
        M.start(); T = M.tun()
        ok(T["code"] == "135790" and T["lines"][0]["code"] == "135790" and T["lines"][1]["code"] not in ("", "135790"), "Linie 1 hat den bisherigen Code")
        B.ein(T["lines"][1]["code"]); bis(lambda: M.linie(2)["host"] == "HP"); time.sleep(1)
        ok(M.titel()["line"] == 1, "ein Simulator auf Linie 2 nimmt nichts weg")
        A.ein("135790"); ok(bis(lambda: M.titel() == {"host": "LAPTOP", "line": 1}), "der bisherige Simulator läuft weiter")
    finally:
        A.aus(); B.aus(); M.stop(); shutil.rmtree(M.tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
