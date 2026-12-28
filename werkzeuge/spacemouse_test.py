#!/usr/bin/env python3
"""Test des SpaceMouse-Hilfsprogramms (simulator3d/beilagen/spacemouse/spacemouse.py) mit nachgeahmtem Gerät, nur 127.0.0.1:
  A  Berichte: alle sechs Achsen mit Vorzeichen, Tasten-Bitfeld, 12-Byte-Bericht, kurze / unbekannte Berichte nur gezählt.
  B  echtes Programm (Linux-Weg) mit Ersatz-Wurzel für /sys, /dev, /proc: kein Gerät, anderes Gerät ignoriert, einstecken, alle
     Achsen, Tasten, abziehen = alles auf 0, wieder einstecken, kein Zugriff, Treiber läuft und nichts kommt, falscher Schlüssel
     wirkungslos, «ende» -> Code 0, Simulator weg -> endet selbst, Schlüssel in keiner Ausgabe.
  C  Windows-Weg mit nachgeahmtem Paket «hid»: richtige Schnittstelle gewählt, Fassung, Lesefehler = abgezogen, nicht zu öffnen.
  D  Regel (genau ein Gerät, nur uaccess), feste Fassungen mit Prüfsumme, Pakete für Windows und Linux mit / ohne Beilage.
--binaer PFAD: Teil B gegen das gebaute Linux-Programm. --kurz PFAD: nur starten, «kein_geraet», beenden (Windows-Bau)."""

import importlib.util
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(R, "simulator3d", "beilagen", "spacemouse")
K = "0123456789abcdef"
fehler = []


def ok(was, gut, mehr=""):
    print(("  ok " if gut else "  FEHLER ") + was + ("" if gut else " " + str(mehr)))
    if not gut:
        fehler.append(was)


def modul():
    sp = importlib.util.spec_from_file_location("spacemouse_beilage", os.path.join(B, "spacemouse.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


class Sim:
    """der Simulator: ein UDP-Port, das jeweils letzte Paket"""

    def __init__(self, cmd, env=None):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind(("127.0.0.1", 0))
        self.s.settimeout(0.05)
        self.von = None
        self.n = 0
        self.p = subprocess.Popen(cmd + ["--port", str(self.s.getsockname()[1]), "--schluessel", K], env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def warte(self, bed, s=6.0):
        bis = time.monotonic() + s
        d = {}
        while time.monotonic() < bis:
            try:
                r, self.von = self.s.recvfrom(4096)
            except (socket.timeout, ConnectionError):
                continue
            d = json.loads(r)
            if d["k"] != K or d["n"] <= self.n:
                ok("Schlüssel und steigende Nummer", False, d)
            self.n = d["n"]
            if bed(d):
                return d
        return None if not d else {"_nicht": True, **d}

    def sende(self, op, k=K):
        self.s.sendto(json.dumps({"k": k, "op": op}).encode(), self.von)

    def raus(self):
        try:
            return self.p.communicate(timeout=10)[0].decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            self.p.kill()
            return self.p.communicate()[0].decode("utf-8", "replace") + " HÄNGT"


def gut(d):
    return bool(d) and "_nicht" not in d


class Attrappe:
    """nachgeahmtes Gerät in einer Ersatz-Wurzel: sysfs-Eintrag und ein Paket-Socket statt /dev/hidrawN"""

    def __init__(self, w):
        self.w = w
        for o in ("sys/class/hidraw", "dev", "proc/77"):
            os.makedirs(os.path.join(w, o), exist_ok=True)
        self.proc("bash")
        self.srv = self.c = None

    def proc(self, name):
        with open(os.path.join(self.w, "proc/77/comm"), "w") as f:
            f.write(name + "\n")

    def eintrag(self, n, hid_id):
        o = os.path.join(self.w, "sys/class/hidraw", n)
        os.makedirs(o + "/usb/if/hid", exist_ok=True)
        os.symlink("usb/if/hid", o + "/device")
        with open(o + "/device/uevent", "w") as f:
            f.write("DRIVER=hid-generic\nHID_ID=%s\n" % hid_id)
        with open(o + "/usb/bcdDevice", "w") as f:
            f.write("0437\n")

    def einstecken(self, n="hidraw3"):
        self.srv = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.srv.bind(os.path.join(self.w, "dev", n))
        self.srv.listen(1)
        self.srv.settimeout(8)
        self.eintrag(n, "0003:0000046D:0000C62B")
        self.c = self.srv.accept()[0]

    def abziehen(self, n="hidraw3"):
        shutil.rmtree(os.path.join(self.w, "sys/class/hidraw", n))
        os.unlink(os.path.join(self.w, "dev", n))
        self.c.close()
        self.srv.close()

    def bericht(self, nr, d):
        self.c.send(bytes([nr]) + d)


def teil_a(m):
    print("A Berichte")
    z = m.Zustand()
    z.setze("ok")
    z.bericht(b"\x01" + struct.pack("<3h", 350, -350, 7))
    z.bericht(b"\x02" + struct.pack("<3h", -1, 200, -200))
    p = z.paket(K, 1)
    ok("Bericht 1 = Schieben, Bericht 2 = Drehen, mit Vorzeichen", p["a"] == [350, -350, 7, -1, 200, -200], p["a"])
    z.bericht(b"\x03" + bytes([1, 0x10, 0, 0]))
    z.bericht(b"\x03" + bytes([2, 0, 0, 0]))
    p = z.paket(K, 2)
    ok("Tasten: jetzt FIT, gedrückt waren MENU, FIT, 1", p["b"] == 2 and p["bg"] == 1 | 2 | 1 << 12, p)
    z.bericht(b"\x01" + struct.pack("<6h", 1, 2, 3, 4, 5, 6))
    p = z.paket(K, 3)
    ok("12-Byte-Bericht: alle sechs Achsen", p["a"] == [1, 2, 3, 4, 5, 6], p["a"])
    ok("kleinster / grösster Wert", p["mn"] == [0, -350, 0, -1, 0, -200] and p["mx"] == [350, 2, 7, 4, 200, 6], p)
    ok("kurz / unbekannt: nur gezählt", not z.bericht(b"\x01\x02") and not z.bericht(b"\x17\x50") and not z.bericht(b"")
       and z.paket(K, 4)["arten"] == {"1": 3, "2": 1, "3": 2, "23": 1} and z.a == [1, 2, 3, 4, 5, 6], z.arten)
    ok("Treiber-Namen", all(m.treiber_name(x) for x in ("3DxService.exe", "3dxsrv", "spacenavd\n")) and not m.treiber_name("explorer.exe"))
    ok("kein Rechnername im System-Feld", socket.gethostname().lower() not in p["sys"].lower() or len(socket.gethostname()) < 3)


def teil_b(cmd):
    print("B echtes Programm mit nachgeahmtem Gerät")
    w = tempfile.mkdtemp(prefix="sm_")
    env = dict(os.environ, MWSIM_SPACEMOUSE_WURZEL=w)
    g = Attrappe(w)
    g.eintrag("hidraw0", "0003:0000046D:0000C52B")
    s = Sim(cmd, env)
    d = s.warte(lambda d: d["z"] == "kein_geraet" and d["treiber"] is False, 20)
    ok("kein Gerät (ein anderes desselben Herstellers zählt nicht), Treiber: nein", gut(d), d)
    g.einstecken()
    d = s.warte(lambda d: d["z"] == "ok")
    ok("eingesteckt: erkannt, Kennung und Fassung", gut(d) and d["id"] == "046d:c62b" and d["fw"] == "0437", d)
    for i in range(6):
        for v in (350, -350):
            a = [0] * 6
            a[i] = v
            g.bericht(1, struct.pack("<3h", *a[:3]))
            g.bericht(2, struct.pack("<3h", *a[3:]))
            d = s.warte(lambda d, a=a: d["a"] == a, 3)
            ok("Achse %d = %d" % (i, v), gut(d), d)
    g.bericht(3, bytes([1, 0, 0, 0]))
    ok("MENU", gut(s.warte(lambda d: d["b"] == 1, 3)))
    g.bericht(1, struct.pack("<3h", 300, 0, 0))
    s.warte(lambda d: d["a"][0] == 300, 3)
    s.sende("ende", "f" * 16)
    g.abziehen()
    d = s.warte(lambda d: d["z"] == "kein_geraet", 3)
    ok("abgezogen, während die Kappe gedrückt ist: alles auf 0 (falscher Schlüssel beendet nichts)", gut(d) and d["a"] == [0] * 6 and d["b"] == 0, d)
    g.proc("3dxsrv")
    g.einstecken()
    d = s.warte(lambda d: d["z"] == "ok" and d["treiber"] is True, 9)
    ok("wieder eingesteckt; Treiber läuft, nichts kommt: 0 Berichte", gut(d) and d["rep"] == 0 and d["a"] == [0] * 6, d)
    g.bericht(1, struct.pack("<3h", 0, -120, 0))
    ok("nach dem Einstecken geht es weiter", gut(s.warte(lambda d: d["a"][1] == -120, 3)))
    g.abziehen()
    g.eintrag("hidraw4", "0003:0000046D:0000C62B")
    os.symlink("hidraw4", os.path.join(w, "dev", "hidraw4"))              # lässt sich nie öffnen (auch nicht als root)
    d = s.warte(lambda d: d["z"] == "kein_zugriff", 4)
    ok("da, aber nicht zu öffnen: «kein_zugriff» mit Grund", gut(d) and d["fehler"] != "", d)
    s.sende("ende")
    raus = s.raus()
    ok("«ende»: beendet mit Code 0", s.p.returncode == 0, (s.p.returncode, raus))
    ok("Schlüssel in keiner Ausgabe", K not in raus, raus)
    s = Sim(cmd, env)
    s.warte(lambda d: True, 20)
    t = time.monotonic()
    s.s.close()
    s.raus()
    ok("Simulator weg: endet von selbst (%.1f s)" % (time.monotonic() - t), s.p.returncode == 0 and time.monotonic() - t < 9)
    shutil.rmtree(w)


def teil_c(m):
    print("C Windows-Weg mit nachgeahmtem Paket")

    class Hid:
        da, offen_ok, geoeffnet, lese = True, True, None, []

        def enumerate(self, v, p):
            L = [{"path": b"tastatur", "usage_page": 1, "usage": 6, "release_number": 0x437},
                 {"path": b"achsen", "usage_page": 1, "usage": 8, "release_number": 0x437}]
            return L if self.da and (v, p) == (0x046D, 0xC62B) else []

        def device(self):
            h = self

            class D:
                def open_path(self, p):
                    if not h.offen_ok:
                        raise OSError("open failed")
                    h.geoeffnet = p

                def read(self, n, ms):
                    if h.lese:
                        return h.lese.pop(0)
                    if not h.da:
                        raise OSError("read error")
                    time.sleep(ms / 1000.0)
                    return []

                def close(self):
                    pass
            return D()

    h = Hid()
    z = m.Zustand()
    ende = threading.Event()
    t = threading.Thread(target=m.lesen_schleife, args=(z, lambda: m.windows_suchen(h), ende), daemon=True)

    def bis(b):
        e = time.monotonic() + 4
        while time.monotonic() < e and not b():
            time.sleep(0.02)
        return b()
    h.lese = [list(b"\x01" + struct.pack("<3h", 100, 0, -350))]
    t.start()
    ok("Achsen-Schnittstelle geöffnet, Liste von hidapi gelesen", bis(lambda: z.a[:3] == [100, 0, -350]) and h.geoeffnet == b"achsen" and z.fw == "4.37", (z.a, z.fw))
    h.da = False
    ok("Lesefehler = abgezogen, alles auf 0", bis(lambda: z.z == "kein_geraet") and z.a == [0] * 6)
    h.offen_ok, h.da = False, True
    ok("nicht zu öffnen = kein_zugriff", bis(lambda: z.z == "kein_zugriff"))
    ende.set()
    t.join(3)


REGEL = ['KERNEL=="hidraw*", SUBSYSTEM=="hidraw", ATTRS{idVendor}=="046d", ATTRS{idProduct}=="c62b", TAG+="uaccess"',
         'SUBSYSTEM=="input", ATTRS{idVendor}=="046d", ATTRS{idProduct}=="c62b", ENV{LIBINPUT_IGNORE_DEVICE}="1"']


def teil_d():
    print("D Regel, Fassungen, Pakete")
    with open(os.path.join(B, "70-moveeye-spacemouse.rules"), encoding="utf-8") as f:
        z = [x for x in f.read().splitlines() if x and not x.startswith("#")]
    ok("Regel: Leserecht und kein Mauszeiger, beides nur für dieses Gerät", z == REGEL, z)
    with open(os.path.join(R, "simulator3d", "scripts", "spacemouse_einrichten.gd"), encoding="utf-8") as f:
        gd = f.read()
    ok("gleiche Regel im Simulator", re.findall(r"^\t'(.+)'[,\]]", gd.split("const REGEL := [", 1)[1].split("const WARTEN_S", 1)[0], re.M) == REGEL)
    with open(os.path.join(R, "werkzeuge", "test_runner", "hp_update.sh"), encoding="utf-8") as f:
        ok("gleiche Regel im HP-Update", "SM_REGEL_ZEILEN='" + "\n".join(REGEL) + "'" in f.read())
    for n in ("windows", "linux"):
        with open(os.path.join(B, "requirements_%s.txt" % n), encoding="utf-8") as f:
            L = [x for x in f.read().splitlines() if x and not x.startswith("#")]
        ok("requirements_%s: alles mit fester Fassung und Prüfsumme" % n, L and all(re.fullmatch(r"[\w.-]+==[\w.]+ --hash=sha256:[0-9a-f]{64}", x) for x in L), L)
    w = tempfile.mkdtemp(prefix="smp_")
    try:
        exe = os.path.join(w, "MoveEyeSim3D.exe")
        elf = b"\x7fELF\x02\x01\x01" + b"\0" * 9 + b"\x02\0\x3e\0" + b"\0" * 44
        for p, i in ((exe, b"MZ" + b"\0" * 60), (os.path.join(w, "sm.exe"), b"MZ" + b"\1" * 60), (os.path.join(w, "sim.x86_64"), elf), (os.path.join(w, "sm"), elf)):
            with open(p, "wb") as f:
                f.write(i)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PS5_BRUECKE", "SPACEMOUSE"))}

        def pack(skript, quelle, **e):
            zi = os.path.join(w, "p.zip")
            if os.path.exists(zi):
                os.unlink(zi)
            r = subprocess.run(["bash", os.path.join(R, "werkzeuge", skript), quelle, zi], env=dict(env, **e), capture_output=True, text=True)
            if r.returncode:
                return None
            with zipfile.ZipFile(zi) as f:
                return {i.filename: i.external_attr >> 16 & 0o777 for i in f.infolist()}
        P = "MoveEyeSim3D/"
        n = pack("windows_paket.sh", exe, SPACEMOUSE_EXE=os.path.join(w, "sm.exe"))
        ok("Windows-Paket mit Beilage", n and {P + "spacemouse/spacemouse.exe", P + "spacemouse/LIESMICH.md", P + "spacemouse/LIZENZ_hidapi.txt"} <= set(n), n)
        n = pack("windows_paket.sh", exe)
        ok("Windows-Paket ohne: wie bisher", n and not any("spacemouse" in x for x in n), n)
        ok("falsche Datei: kein Paket", pack("windows_paket.sh", exe, SPACEMOUSE_EXE=os.path.join(w, "sm")) is None)
        n = pack("linux_paket.sh", os.path.join(w, "sim.x86_64"), SPACEMOUSE_LINUX=os.path.join(w, "sm"))
        ok("Linux-Paket mit Beilage, ausführbar", n and n.get(P + "spacemouse.x86_64") == 0o755 and P + "70-moveeye-spacemouse.rules" in n and P + "spacemouse_LIESMICH.md" in n, n)
        n = pack("linux_paket.sh", os.path.join(w, "sim.x86_64"))
        ok("Linux-Paket ohne: wie bisher", n and not any("spacemouse" in x for x in n), n)
        ok("falsche Datei: kein Linux-Paket", pack("linux_paket.sh", os.path.join(w, "sim.x86_64"), SPACEMOUSE_LINUX=os.path.join(w, "sm.exe")) is None)
    finally:
        shutil.rmtree(w)


def kurz(pfad):
    s = Sim([pfad])
    d = s.warte(lambda d: d["treiber"] is not None, 60)
    ok("startet und meldet (ohne Gerät: kein_geraet)", gut(d) and d["z"] == "kein_geraet", d)
    s.sende("ende")
    raus = s.raus()
    ok("beendet mit Code 0", s.p.returncode == 0, (s.p.returncode, raus))


def main():
    a = sys.argv[1:]
    if a[:1] == ["--kurz"]:
        kurz(a[1])
    elif a[:1] == ["--binaer"]:
        teil_b([os.path.abspath(a[1])])
    else:
        m = modul()
        teil_a(m)
        teil_b([sys.executable, os.path.join(B, "spacemouse.py")])
        teil_c(m)
        teil_d()
    print("SpaceMouse-Test: %s" % ("OK" if not fehler else "FEHLER: " + "; ".join(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
