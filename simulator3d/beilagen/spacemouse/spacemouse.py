#!/usr/bin/env python3
"""SpaceMouse-Hilfsprogramm (Beilage des Simulators, Freigabe Nr. sim-39; Windows: spacemouse.exe, Linux: spacemouse.x86_64).

Liest eine 3Dconnexion SpaceMouse Pro (USB 046d:c62b) direkt über USB-HID und meldet dem Simulator die sechs Achsen und die
Tasten. Der Simulator startet und beendet es selbst (scripts/spacemouse.gd), nur wenn dort eine Funktion eingeschaltet ist.

  spacemouse.exe --port <UDP-Port des Simulators> --schluessel <16 hex>

Schnittstelle (nur 127.0.0.1, UDP, je Paket ein JSON-Objekt):
  -> Simulator, bei jeder Änderung (höchstens 125/s), sonst alle 100 ms:
     {"v":1, "k":Schlüssel, "n":laufende Nummer, "z":"ok"|"kein_geraet"|"kein_zugriff"|"fehler",
      "a":[x,y,z,rx,ry,rz], "mn":[6 kleinste], "mx":[6 grösste], "b":Tasten-Bitfeld (32), "bg":alle je gedrückten Tasten,
      "id":"046d:c62b", "fw":Fassung des Geräts, "treiber":true|false|null, "arten":{"1":n,"2":n,"3":n}, "rep":n, "sys":"Windows 11",
      "fassung":"1.0.0", "fehler":""}
  <- Simulator: {"k":Schlüssel, "op":"da"} jede Sekunde, {"k":…, "op":"ende"} beendet.
  Ohne Lebenszeichen des Simulators (WEG_S) oder wenn sein Port zu ist (ZU_S) endet das Programm von selbst.

Format der Meldungen (Quellen, nicht am echten Gerät geprüft):
  * Bericht 1 = Schieben X, Y, Z, Bericht 2 = Drehen Rx, Ry, Rz, je 16 Bit mit Vorzeichen, kleinstes Byte zuerst, Bericht 3 =
    Tasten als Bitfeld: pyspacemouse 2.2.0 (MIT) devices.toml, Eintrag «SpaceMousePro» 0x46D / 0xC62B.
  * Bereich -350 … 350 und Aufteilung auf Bericht 1 / 2: Bericht über den Descriptor des SpaceNavigator (046d:c626),
    www.cs.cornell.edu/~curran/articles/space_navigator_quirk.
  * Bericht 1 mit 12 Byte (Schieben und Drehen zusammen) schicken laut derselben devices.toml die kabellosen Modelle; wird
    hier nur mitgelesen, falls eine Fassung der Pro das auch tut (Annahme).
Achsen roh: x + = rechts, y + = zu dir, z + = runter; Drehen nach der Rechte-Hand-Regel um dieselben Achsen (aus den Vorzeichen
derselben Tabelle abgeleitet). Umgerechnet wird erst im Simulator.

Windows: Paket «hidapi» (feste Fassung, requirements_windows.txt). Linux: direkt /dev/hidraw*, kein Zusatzpaket (Recht:
70-moveeye-spacemouse.rules). Es schreibt nichts ans Gerät und in keine Datei; der Schlüssel erscheint nie in einer Ausgabe.
"""

import argparse
import json
import os
import platform
import select
import socket
import stat
import struct
import subprocess
import sys
import threading
import time

VERSION = "1.0.0"
VID, PID = 0x046D, 0xC62B
TAKT_S = 0.008                     # höchstens 125 Pakete pro Sekunde
RUHE_S = 0.1                       # Lebenszeichen ohne Änderung
WEG_S = 30.0                       # so lange darf der Simulator schweigen (eine Szene laden dauert)
ZU_S = 3.0                         # so lange darf sein Port zu sein
SUCHE_S = 0.7                      # Pause zwischen zwei Versuchen, das Gerät zu öffnen
TREIBER_S = 5.0
WURZEL = os.environ.get("MWSIM_SPACEMOUSE_WURZEL", "")     # Tests: Ersatz-Wurzel für /sys, /dev und /proc (nur Linux)


def ausgabe(t):
    try:
        print(t, flush=True)
    except (OSError, ValueError, AttributeError):            # ohne Konsole
        pass


# ---- Berichte des Geräts --------------------------------------------------------------------------------------------------
class Zustand:
    """Achsen, Tasten und Zähler; alle Zugriffe unter schloss"""

    def __init__(self):
        self.schloss = threading.Lock()
        self.neu = threading.Event()
        self.z = "kein_geraet"
        self.fehler = ""
        self.fw = ""
        self.treiber = None
        self.a = [0] * 6
        self.b = 0
        self.leeren()

    def leeren(self):
        self.mn = [0] * 6
        self.mx = [0] * 6
        self.bg = 0
        self.arten = {}
        self.rep = 0

    def setze(self, z, fehler="", fw=None):
        with self.schloss:
            if z != "ok":                                  # nie läuft etwas weiter, wenn das Gerät weg ist
                self.a = [0] * 6
                self.b = 0
            elif self.z != "ok":
                self.leeren()                              # neu eingesteckt: von vorn zählen
            self.z, self.fehler = z, str(fehler)[:120]
            if fw is not None:
                self.fw = fw
        self.neu.set()

    def bericht(self, roh):
        """ein Bericht mit der Nummer im ersten Byte; False = nicht verstanden (nur gezählt)"""
        if not roh:
            return False
        nr, d = roh[0], bytes(roh[1:])
        with self.schloss:
            self.rep += 1
            k = str(nr)
            if k in self.arten or len(self.arten) < 16:
                self.arten[k] = self.arten.get(k, 0) + 1
            if nr == 1 and len(d) >= 12:
                self._achsen(0, struct.unpack("<6h", d[:12]))
            elif nr in (1, 2) and len(d) >= 6:
                self._achsen(0 if nr == 1 else 3, struct.unpack("<3h", d[:6]))
            elif nr == 3 and d:
                self.b = int.from_bytes(d[:4], "little")
                self.bg |= self.b
            else:
                return False
        self.neu.set()
        return True

    def _achsen(self, ab, werte):
        for i, w in enumerate(werte):
            self.a[ab + i] = w
            self.mn[ab + i] = min(self.mn[ab + i], w)
            self.mx[ab + i] = max(self.mx[ab + i], w)

    def paket(self, k, n):
        with self.schloss:
            return {"v": 1, "k": k, "n": n, "z": self.z, "a": list(self.a), "mn": list(self.mn), "mx": list(self.mx), "b": self.b,
                    "bg": self.bg, "id": "%04x:%04x" % (VID, PID), "fw": self.fw, "treiber": self.treiber, "arten": dict(self.arten),
                    "rep": self.rep, "sys": SYSTEM, "fassung": VERSION, "fehler": self.fehler}


def _system():
    """nur Name und Fassung des Betriebssystems, nie der Name des Rechners"""
    return ("%s %s" % (platform.system(), platform.release())).strip()[:60]


SYSTEM = _system()


# ---- Geräte: suchen() -> None | (öffnen, Fassung) ----------------------------------------------------------------------------
class WindowsGeraet:
    def __init__(self, info, hid):
        self.d = hid.device()
        self.d.open_path(info["path"])

    def lesen(self, ms):
        return self.d.read(64, ms)                         # [] = nichts gekommen; OSError / ValueError = abgezogen

    def zu(self):
        self.d.close()


def windows_suchen(hid):
    L = hid.enumerate(VID, PID)
    if not L:
        return None
    L.sort(key=lambda i: (i.get("usage_page"), i.get("usage")) != (1, 8))      # 1 / 8 = Multi-axis Controller zuerst
    r = int(L[0].get("release_number") or 0)
    return (lambda: WindowsGeraet(L[0], hid)), "%x.%02x" % (r >> 8, r & 0xFF)


class LinuxGeraet:
    def __init__(self, pfad):
        self.s = None
        if WURZEL and stat.S_ISSOCK(os.stat(pfad).st_mode):          # nur Tests: das nachgeahmte Gerät
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            self.s.connect(pfad)
            self.fd = self.s.fileno()
        else:
            self.fd = os.open(pfad, os.O_RDONLY | os.O_NONBLOCK)

    def lesen(self, ms):
        if not select.select([self.fd], [], [], ms / 1000.0)[0]:
            return b""
        r = os.read(self.fd, 64)
        if not r:
            raise OSError("abgezogen")
        return r

    def zu(self):
        if self.s is not None:
            self.s.close()
        else:
            os.close(self.fd)


def _text(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            return f.read(4096)
    except OSError:
        return ""


def linux_suchen():
    ordner = WURZEL + "/sys/class/hidraw"
    try:
        namen = sorted(os.listdir(ordner))
    except OSError:
        return None
    for n in namen:
        for z in _text("%s/%s/device/uevent" % (ordner, n)).splitlines():
            t = z.partition("=")[2].split(":")
            try:
                passt = z.startswith("HID_ID=") and len(t) == 3 and (int(t[1], 16), int(t[2], 16)) == (VID, PID)
            except ValueError:
                passt = False
            if passt:
                bcd = _text("%s/%s/device/../../bcdDevice" % (ordner, n)).strip()[:8]
                return (lambda: LinuxGeraet("%s/dev/%s" % (WURZEL, n))), bcd
    return None


def suchen_fuer_system():
    if os.name == "nt":
        import hid                                          # Paket «hidapi»
        return lambda: windows_suchen(hid)
    return linux_suchen


def lesen_schleife(zu, suchen, ende):
    while not ende.is_set():
        g = None
        try:
            fund = suchen()
            if fund is None:
                zu.setze("kein_geraet", fw="")
            else:
                try:
                    g = fund[0]()
                except (OSError, ValueError) as e:             # da, aber nicht zu öffnen (Recht fehlt, von einem anderen Programm belegt)
                    zu.setze("kein_zugriff", getattr(e, "strerror", None) or type(e).__name__, fund[1])
            if g is not None:
                zu.setze("ok", fw=fund[1])
                while not ende.is_set():
                    r = g.lesen(100)
                    if r:
                        zu.bericht(r)
        except (OSError, ValueError):
            zu.setze("kein_geraet", fw="")                      # während des Lesens abgezogen
        except Exception as e:                                  # noqa: BLE001 - nie still stehen bleiben
            zu.setze("fehler", type(e).__name__)
        finally:
            if g is not None:
                try:
                    g.zu()
                except Exception:                                # noqa: BLE001
                    pass
        ende.wait(SUCHE_S)


# ---- läuft der Treiber des Herstellers? ---------------------------------------------------------------------------------------
def treiber_name(n):
    """3DxService.exe und andere Teile von 3DxWare beginnen mit «3dx»; unter Linux dazu der freie Treiber spacenavd"""
    n = n.strip().lower()
    return n.startswith("3dx") or n == "spacenavd"


def prozesse():
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, timeout=20, stdin=subprocess.DEVNULL,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode != 0:
            raise OSError("tasklist")
        return [z.split('","')[0].strip('"') for z in r.stdout.decode("ascii", "replace").splitlines()]
    return [_text("%s/proc/%s/comm" % (WURZEL, p)) for p in os.listdir(WURZEL + "/proc") if p.isdigit()]


def treiber_schleife(zu, ende, liste=prozesse):
    while not ende.is_set():
        try:
            t = any(treiber_name(n) for n in liste())
        except Exception:                                        # noqa: BLE001
            t = None                                             # unbekannt
        with zu.schloss:
            zu.treiber = t
        ende.wait(TREIBER_S)


# ---- zum Simulator ------------------------------------------------------------------------------------------------------------
def senden_schleife(zu, s, k, ende, jetzt=time.monotonic):
    n = 0
    gehoert = jetzt()
    zu_seit = None
    while not ende.is_set():
        zu.neu.wait(RUHE_S)
        zu.neu.clear()
        n += 1
        port_zu = False
        try:
            s.send(json.dumps(zu.paket(k, n), separators=(",", ":")).encode())
        except OSError:
            port_zu = True
        while True:
            try:
                d = json.loads(s.recv(512).decode("utf-8"))
            except BlockingIOError:
                break
            except OSError:                                      # der Port des Simulators ist zu
                port_zu = True
                break
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("k") == k:
                gehoert = jetzt()
                zu_seit = None
                if d.get("op") == "ende":
                    ende.set()
        t = jetzt()
        if port_zu and zu_seit is None:
            zu_seit = t
        if t - gehoert > WEG_S or (zu_seit is not None and t - zu_seit > ZU_S):
            ausgabe("SpaceMouse: der Simulator ist weg")
            ende.set()
        ende.wait(TAKT_S)


def _hex16(s):
    if len(s) != 16 or any(c not in "0123456789abcdef" for c in s):
        raise argparse.ArgumentTypeError("16 Hex-Zeichen erwartet")      # den Schlüssel nie ausgeben
    return s


def main(argv=None, suchen=None, liste=prozesse):
    """suchen / liste: Attrappen für Tests"""
    ap = argparse.ArgumentParser(prog="spacemouse", description="SpaceMouse Pro -> MoveEye Simulator")
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--schluessel", type=_hex16, required=True)
    ap.add_argument("--version", action="version", version="SpaceMouse-Hilfsprogramm " + VERSION)
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if not 1024 <= a.port <= 65535:
        ap.error("--port: 1024 bis 65535")
    zu = Zustand()
    ende = threading.Event()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    s.connect(("127.0.0.1", a.port))
    s.setblocking(False)
    ausgabe("SpaceMouse-Hilfsprogramm %s" % VERSION)
    T = [threading.Thread(target=lesen_schleife, args=(zu, suchen or suchen_fuer_system(), ende), daemon=True),
         threading.Thread(target=treiber_schleife, args=(zu, ende, liste), daemon=True)]
    for t in T:
        t.start()
    try:
        senden_schleife(zu, s, a.schluessel, ende)
    except KeyboardInterrupt:
        pass
    ende.set()
    T[0].join(1.0)
    s.close()
    ausgabe("SpaceMouse-Hilfsprogramm beendet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
