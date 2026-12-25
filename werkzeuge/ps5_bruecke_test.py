#!/usr/bin/env python3
"""Test der PS5-Brücke (simulator3d/beilagen/ps5_bruecke/ps5_bruecke.py, Vertrag docs/PS5_Bruecke_Schnittstelle.md).

Kein Windows nötig, nur 127.0.0.1, kein Netz nach aussen:
  A  Brücke im Prozess mit Attrappen-Fenster (1600 x 900, rot) und Attrappen-Pad:
     /status, /frame.jpg (JPEG, 1280 x 720, Seitenverhältnis), /stream.mjpg (2 Bilder), POST /einstellungen (gut / schlecht),
     fremder Host / Origin -> 403; UDP: falscher Schlüssel, alte Nummer, kaputte / zu grosse Pakete ignoriert; Bitfeld und
     Achsen am Attrappen-Pad (ly oben = -1 -> DS4 0 = oben); 500-ms-Ruhe; /ende gibt das Pad frei.
  B  echtes Skript als eigener Prozess (Linux = kein Fenster, kein ViGEmBus): graues Testbild, "pad":"kein_vigem",
     falscher Schlüssel auf der Kommandozeile wird nicht ausgegeben, /ende beendet mit Code 0, belegter Port:
     eine zweite Brücke bittet die alte um /ende und übernimmt.
  C  Packen: werkzeuge/windows_paket.sh legt mit PS5_BRUECKE_EXE die .exe + LIESMICH ins Windows-Paket, ohne nicht.
Linux-Fassung (Sim 3.110.0, nur Attrappen bzw. Xvfb, nie ein echtes /dev/uinput):
  D  Pad über uinput mit Attrappen-Gerät: Name / Kennung (054c:09cc), Tasten- und Achsenbits, Bereiche; Bitfeld 0..11 ->
     BTN_SOUTH … BTN_MODE, Touchpad; ly -1 (oben) -> ABS_Y 0, +1 -> 255; L2 / R2; Steuerkreuz -> HAT0; Ruhe; Freigabe;
     ohne /dev/uinput bzw. ohne Rechte -> "kein_uinput", Brücke läuft weiter; ganzer Weg UDP -> uinput.
  E  Bild: Wayland ohne Portal -> Testbild + Fehlertext (im Prozess und als eigener Prozess), Protokoll des
     Wayland-Hilfsprozesses mit einer Attrappe (Bild, Token-Datei 0600, fps); xdotool-Weg mit Attrappe; X11 echt auf
     Xvfb (wenn Xvfb + python-xlib + mss da sind): chiaki-Fenster vor einem Terminal mit «chiaki» im Titel, minimiert.
  F  Packen: werkzeuge/linux_paket.sh legt mit PS5_BRUECKE_LINUX ps5_bruecke.x86_64 (755) + LIESMICH + udev-Regel oben
     in den Ordner, ohne nicht; versionen.paket_inhalt prüft sie.
  --binaer PFAD: nur die Prozess-Prüfungen gegen die gebaute Linux-Brücke (Workflow «PS5-Brücke», Job linux).
"""

import importlib.util
import io
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile

import ausgelassen
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HIER)
SKRIPT = os.path.join(R, "simulator3d", "beilagen", "ps5_bruecke", "ps5_bruecke.py")
SCHLUESSEL = "0123456789abcdef"            # Wegwerf-Schlüssel nur für diesen Test

spec = importlib.util.spec_from_file_location("ps5_bruecke", SKRIPT)
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)

FEHLER = []
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # nie über einen Proxy


def ok(bed, text):
    print(("  ok    " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def freier_port(art=socket.SOCK_STREAM):
    s = socket.socket(socket.AF_INET, art)
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def http(port, pfad, daten=None, kopf=None, timeout=5):
    rq = urllib.request.Request("http://127.0.0.1:%d%s" % (port, pfad), data=daten, headers=kopf or {},
                                method="POST" if daten is not None else "GET")
    try:
        with OPENER.open(rq, timeout=timeout) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def warten(bed, s=3.0):
    ende = time.monotonic() + s
    while time.monotonic() < ende:
        if bed():
            return True
        time.sleep(0.02)
    return bed()


class AttrappenQuelle(pb.Quelle):
    fenster = True

    def bild(self):
        return Image.new("RGB", (1600, 900), (200, 30, 30)), ""


class AttrappenPad(pb.Pad):
    status = "ok"

    def __init__(self):
        self.berichte = []
        self.frei = False

    def senden(self, bericht):
        self.berichte.append((time.monotonic(), dict(bericht)))

    def freigeben(self):
        self.frei = True
        self.status = "aus"


def teil_a():
    print("A  Brücke mit Attrappen (im Prozess)")
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    pad = AttrappenPad()
    bereit = threading.Event()
    erg = {}
    argv = ["--port-bild", str(pbild), "--port-steuer", str(psteuer), "--schluessel", SCHLUESSEL,
            "--breite", "1280", "--hoehe", "720", "--fps", "10", "--fenster", "chiaki"]
    t = threading.Thread(target=lambda: erg.setdefault("code", pb.main(argv, quelle=AttrappenQuelle(), pad=pad, bereit=bereit)),
                         daemon=True)
    t.start()
    ok(bereit.wait(5), "Brücke bereit")
    time.sleep(0.6)

    # /status
    c, _, d = http(pbild, "/status")
    s = json.loads(d)
    ok(c == 200 and s.get("v") == 1 and s.get("ok") is True and s.get("fenster") is True, "/status v=1, ok, fenster=true")
    ok(s.get("bild") == [1280, 720], "/status bild [1280, 720]")
    ok(isinstance(s.get("fps"), (int, float)) and 5 <= s["fps"] <= 13, "/status fps ~10 (%s)" % s.get("fps"))
    ok(s.get("steuer", {}).get("pad") == "ok" and s["steuer"].get("pakete") == 0 and s["steuer"].get("letztes_ms") == -1
       and s.get("fehler") == "", "/status steuer: pad ok, 0 Pakete, letztes_ms -1, fehler leer")
    ok(SCHLUESSEL not in d.decode(), "/status ohne Schlüssel")

    # /frame.jpg
    c, h, d = http(pbild, "/frame.jpg")
    img = Image.open(io.BytesIO(d))
    ok(c == 200 and h.get("Content-Type") == "image/jpeg" and d[:2] == b"\xff\xd8" and img.format == "JPEG",
       "/frame.jpg ist ein JPEG")
    ok(img.size == (1280, 720), "/frame.jpg 1280 x 720 (%s)" % (img.size,))
    px = img.convert("RGB").getpixel((640, 360))
    ok(px[0] > 170 and px[1] < 70 and px[2] < 70, "/frame.jpg zeigt das (rote) Fenster, nicht das Testbild (%s)" % (px,))

    # /stream.mjpg: 2 Bilder
    sk = socket.create_connection(("127.0.0.1", pbild), timeout=5)
    sk.sendall(b"GET /stream.mjpg HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
    puffer, ende = b"", time.monotonic() + 5
    while puffer.count(b"\xff\xd9") < 2 and time.monotonic() < ende:
        try:
            st = sk.recv(65536)
        except socket.timeout:
            break
        if not st:
            break
        puffer += st
    sk.close()
    kopf = puffer.split(b"\r\n\r\n", 1)[0].decode("latin-1")
    ok("multipart/x-mixed-replace" in kopf and "boundary=ps5bild" in kopf, "/stream.mjpg multipart/x-mixed-replace")
    teile = [p for p in puffer.split(b"--ps5bild\r\n")[1:]]
    jpgs = []
    for p in teile:
        k, _, rest = p.partition(b"\r\n\r\n")
        n = int([z for z in k.split(b"\r\n") if z.lower().startswith(b"content-length")][0].split(b":")[1]) if b"Content-Length" in k else 0
        if n and len(rest) >= n:
            jpgs.append(rest[:n])
    ok(len(jpgs) >= 2 and all(Image.open(io.BytesIO(j)).size == (1280, 720) for j in jpgs[:2]), "/stream.mjpg liefert 2 Bilder")

    # POST /einstellungen
    c, _, d = http(pbild, "/einstellungen", json.dumps({"breite": 640, "hoehe": 360, "fps": 5}).encode(),
                   {"Content-Type": "application/json"})
    ok(c == 200 and json.loads(d).get("ok") is True, "POST /einstellungen 640 x 360, 5 fps")
    ok(warten(lambda: Image.open(io.BytesIO(http(pbild, "/frame.jpg")[2])).size == (640, 360)), "neues Bild 640 x 360 ohne Neustart")
    ok(json.loads(http(pbild, "/status")[2]).get("bild") == [640, 360], "/status bild [640, 360]")
    for schlecht in ({"breite": 10}, {"fps": 0}, {"hoehe": "x"}, {"fps": 2.5}, [1, 2]):
        c, _, d = http(pbild, "/einstellungen", json.dumps(schlecht).encode(), {"Content-Type": "application/json"})
        ok(c == 400 and json.loads(d).get("ok") is False, "POST /einstellungen %s -> 400" % json.dumps(schlecht))
    c, _, _ = http(pbild, "/einstellungen", b"kein json", {"Content-Type": "application/json"})
    ok(c == 400, "POST /einstellungen kein JSON -> 400")
    ok(json.loads(http(pbild, "/status")[2]).get("bild") == [640, 360], "schlechte Einstellungen ändern nichts")
    http(pbild, "/einstellungen", json.dumps({"breite": 1280, "hoehe": 720, "fps": 10}).encode())

    # fremde Aufrufe
    ok(http(pbild, "/status", kopf={"Host": "boese.example:%d" % pbild})[0] == 403, "fremder Host (DNS-Rebinding) -> 403")
    ok(http(pbild, "/ende", b"", {"Origin": "https://boese.example"})[0] == 403, "POST mit Origin (Browser) -> 403, Brücke läuft weiter")
    ok(http(pbild, "/gibtsnicht")[0] == 404, "unbekannte Adresse -> 404")

    # UDP
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def senden(d, roh=None):
        u.sendto(roh if roh is not None else json.dumps(d).encode(), ("127.0.0.1", psteuer))

    def paket(n, k=SCHLUESSEL, **w):
        p = {"v": 1, "k": k, "n": n, "lx": 0, "ly": 0, "rx": 0, "ry": 0, "l2": 0, "r2": 0, "b": 0}
        p.update(w)
        return p

    def pakete():
        return json.loads(http(pbild, "/status")[2])["steuer"]["pakete"]

    vorher = len(pad.berichte)
    senden(paket(5, k="fedcba9876543210", b=1))
    senden(None, roh=b"\xff\xfe kaputt")
    senden(None, roh=json.dumps(paket(6, b=1, x="y" * 600)).encode())       # >= 512 Byte
    senden(paket(7, v=2, b=1))
    senden(paket(True, b=1))
    senden(None, roh=b'{"v":1,"k":"%s","n":8,"lx":NaN}' % SCHLUESSEL.encode())
    time.sleep(0.3)
    ok(pakete() == 0 and len(pad.berichte) == vorher, "falscher Schlüssel, kaputt, zu gross, v=2, n=true, NaN: ignoriert")

    # gültig: ly oben = -1, alle Tasten nacheinander prüfen
    senden(paket(10, lx=1.0, ly=-1.0, rx=-1.0, ry=1.0, l2=1.0, r2=0.5, b=1 | 1 << 10 | 1 << 12 | 1 << 15))
    ok(warten(lambda: pakete() == 1), "gültiges Paket gezählt")
    r = pad.berichte[-1][1]
    ok(r["lx"] == 255 and r["ly"] == 0 and r["rx"] == 0 and r["ry"] == 255, "Achsen: lx 1 -> 255, ly -1 (oben) -> 0 (DS4 oben), rx -1 -> 0, ry 1 -> 255")
    ok(r["l2"] == 255 and r["r2"] == 128 and r["tasten"] & (1 << 10) and r["tasten"] & (1 << 11), "L2 / R2 analog 255 / 128 + digital")
    ok(r["tasten"] & (1 << 5) and r["spezial"] == 1 and r["dpad"] == 1, "✕ -> CROSS, PS -> Spezial, ↑+→ -> Nordost")
    senden(paket(9, b=2))                                                     # alte Nummer
    senden(paket(10, b=2))                                                    # gleiche Nummer
    time.sleep(0.2)
    ok(pakete() == 1 and pad.berichte[-1][1]["tasten"] & (1 << 5), "alte und gleiche Nummer ignoriert")

    erwartet = {0: (1 << 5, 0), 1: (1 << 6, 0), 2: (1 << 4, 0), 3: (1 << 7, 0), 4: (1 << 8, 0), 5: (1 << 9, 0), 6: (1 << 14, 0),
                7: (1 << 15, 0), 8: (1 << 12, 0), 9: (1 << 13, 0), 10: (0, 1), 11: (0, 2)}
    n = 100
    falsch = []
    for bit, (tasten, spezial) in erwartet.items():
        n += 1
        zahl = len(pad.berichte)
        senden(paket(n, b=1 << bit))
        warten(lambda: len(pad.berichte) > zahl, 2)
        r = pad.berichte[-1][1]
        if r["tasten"] != tasten or r["spezial"] != spezial or r["dpad"] != 8:
            falsch.append(bit)
    ok(not falsch, "Bitfeld 0..11 -> DS4-Tasten (✕○□△ L1 R1 L3 R3 Share Options PS Touchpad) %s" % (falsch or ""))
    for bits, richtung in ((1 << 12, 0), (1 << 13, 4), (1 << 14, 6), (1 << 15, 2), (1 << 13 | 1 << 14, 5), (1 << 12 | 1 << 13, 8)):
        n += 1
        senden(paket(n, b=bits))
        warten(lambda: pad.berichte[-1][1]["dpad"] == richtung, 1)
        if pad.berichte[-1][1]["dpad"] != richtung:
            falsch.append("dpad %x" % bits)
    ok(not falsch, "Steuerkreuz ↑ N, ↓ S, ← W, → O, ↓← SW, ↑↓ los")
    n += 1
    senden(paket(n, lx=0, ly=0, rx=0.5, ry=-0.5))
    warten(lambda: pad.berichte[-1][1]["rx"] == 192, 1)
    r = pad.berichte[-1][1]
    ok(r["lx"] == 128 and r["ly"] == 128 and r["rx"] == 192 and r["ry"] == 64 and r["tasten"] == 0, "Mitte 128, rx 0.5 -> 192, ry -0.5 -> 64")
    n += 1
    senden(paket(n, lx=7, ly=-9, l2=3))
    warten(lambda: pad.berichte[-1][1]["lx"] == 255, 1)
    ok(pad.berichte[-1][1]["lx"] == 255 and pad.berichte[-1][1]["ly"] == 0 and pad.berichte[-1][1]["l2"] == 255, "Werte ausserhalb begrenzt")

    # 500-ms-Ruhe
    n += 1
    senden(paket(n, lx=1, b=1))
    warten(lambda: pad.berichte[-1][1]["lx"] == 255 and pad.berichte[-1][1]["tasten"] == 1 << 5, 1)
    t0 = time.monotonic()
    ok(warten(lambda: pad.berichte[-1][1] == pb.ds4_bericht(pb.RUHE), 2), "nach 500 ms ohne Paket: Ruhe")
    dt = pad.berichte[-1][0] - t0
    ok(0.4 <= dt <= 0.8, "Ruhe nach ~500 ms (%.0f ms)" % (dt * 1000))
    r = pad.berichte[-1][1]
    ok(r["lx"] == r["ly"] == r["rx"] == r["ry"] == 128 and r["tasten"] == 0 and r["spezial"] == 0 and r["dpad"] == 8 and r["l2"] == 0,
       "Ruhe: Sticks Mitte, nichts gedrückt")
    zahl = len(pad.berichte)
    time.sleep(0.7)
    ok(len(pad.berichte) == zahl, "Ruhe nur einmal gesendet")
    st = json.loads(http(pbild, "/status")[2])["steuer"]
    ok(st["letztes_ms"] >= 500, "/status letztes_ms zählt (%s)" % st["letztes_ms"])
    # Lebenszeichen 20/s hält den Zustand
    for i in range(12):
        n += 1
        senden(paket(n, b=1))
        time.sleep(0.05)
    ok(pad.berichte[-1][1]["tasten"] == 1 << 5, "Lebenszeichen 20/s: keine Ruhe dazwischen")
    u.close()

    # /ende
    c, _, d = http(pbild, "/ende", b"")
    t.join(5)
    ok(c == 200 and not t.is_alive() and erg.get("code") == 0, "POST /ende beendet sauber (Code 0)")
    ok(pad.frei and pad.berichte[-1][1] == pb.ds4_bericht(pb.RUHE), "Pad vor dem Ende auf Ruhe und freigegeben")
    try:
        socket.create_connection(("127.0.0.1", pbild), timeout=1).close()
        zu = False
    except OSError:
        zu = True
    ok(zu, "Port nach /ende zu")


PROGRAMM = [sys.executable, "-I", SKRIPT]          # --binaer: die gebaute Brücke


def prozess_env(**w):
    """Umgebung für die Brücke als Prozess: nie ein echter Bildschirm, nie ein echtes /dev/uinput (auch nicht auf dem HP)."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PS5_BRUECKE_UINPUT="/gibtsnicht/uinput", XDG_SESSION_TYPE="x11")
    for k in ("DISPLAY", "WAYLAND_DISPLAY"):
        env.pop(k, None)
    env.update(w)
    return env


def starten(pbild, psteuer, extra=(), env=None):
    return subprocess.Popen([*PROGRAMM, "--port-bild", str(pbild), "--port-steuer", str(psteuer),
                             "--schluessel", SCHLUESSEL, "--breite", "320", "--hoehe", "180", "--fps", "5", *extra],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env or prozess_env())


def teil_b():
    print("B  echtes Skript als Prozess (Linux: kein Bildschirm, kein /dev/uinput)")
    p = subprocess.run([*PROGRAMM, "--schluessel", "geheim-falsch-123"], capture_output=True, text=True, timeout=20, env=prozess_env())
    ok(p.returncode == 2 and "geheim-falsch-123" not in p.stdout + p.stderr, "falscher Schlüssel: Abbruch, Wert nicht ausgegeben")
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    pr = starten(pbild, psteuer)
    ok(warten(lambda: http(pbild, "/status", timeout=1)[0] == 200 if _offen(pbild) else False, 10), "Prozess antwortet")
    s = json.loads(http(pbild, "/status")[2])
    linux = sys.platform.startswith("linux")
    ok(s["fenster"] is False and s["steuer"]["pad"] == ("kein_uinput" if linux else "kein_vigem"),
       "fenster false, pad %s (%s)" % ("kein_uinput" if linux else "kein_vigem", s["steuer"]["pad"]))
    if linux:
        ok("DISPLAY" in s.get("fehler", ""), "fehler nennt den fehlenden Bildschirm (%s)" % s.get("fehler"))
    img = Image.open(io.BytesIO(http(pbild, "/frame.jpg")[2])).convert("RGB")
    ecke = img.getpixel((5, 5))
    hell = sum(1 for x in range(img.width) for y in range(0, img.height, 3) if min(img.getpixel((x, y))) > 220)
    ok(img.size == (320, 180) and all(120 <= v <= 136 for v in ecke) and hell > 50, "graues Testbild mit (weissem) Text")
    # zweite Brücke auf denselben Ports: bittet die alte um /ende
    pr2 = starten(pbild, psteuer)
    try:
        pr.wait(8)
    except subprocess.TimeoutExpired:
        pass
    ok(pr.poll() == 0, "übrig gebliebene Brücke wird von der neuen beendet (Code 0)")
    ok(warten(lambda: _offen(pbild) and http(pbild, "/status", timeout=1)[0] == 200, 8) and pr2.poll() is None, "neue Brücke übernimmt die Ports")
    http(pbild, "/ende", b"")
    try:
        pr2.wait(8)
    except subprocess.TimeoutExpired:
        pr2.kill()
    aus = pr.stdout.read().decode("utf-8", "replace") + pr2.stdout.read().decode("utf-8", "replace")
    ok(pr2.returncode == 0 and "beendet" in aus, "POST /ende: Prozess endet mit Code 0")
    ok(SCHLUESSEL not in aus, "Schlüssel nie in der Ausgabe")


def _offen(port):
    try:
        socket.create_connection(("127.0.0.1", port), timeout=0.3).close()
        return True
    except OSError:
        return False


def teil_c():
    print("C  Windows-Paket mit / ohne ps5_bruecke.exe (windows_paket.sh)")
    if not shutil.which("zip") or not shutil.which("bash"):
        print("  (zip / bash fehlt - übersprungen)")
        return
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "MoveEyeSim3D.exe")
        open(exe, "wb").write(b"MZ" + b"\0" * 64)
        bexe = os.path.join(tmp, "ps5_bruecke.exe")
        open(bexe, "wb").write(b"MZ" + b"\1" * 64)
        for mit in (True, False):
            env = dict(os.environ)
            env.pop("PS5_BRUECKE_EXE", None)
            if mit:
                env["PS5_BRUECKE_EXE"] = bexe
            z = os.path.join(tmp, "p%d.zip" % mit)
            p = subprocess.run(["bash", os.path.join(HIER, "windows_paket.sh"), exe, z], capture_output=True, text=True, env=env, timeout=120)
            if p.returncode != 0 and "menschen" in (p.stdout + p.stderr).lower():
                print("  (Menschen-Paket fehlt hier - übersprungen)")
                return
            ok(p.returncode == 0, "windows_paket.sh %s ps5_bruecke.exe läuft" % ("mit" if mit else "ohne"))
            if p.returncode:
                print(p.stdout[-800:], p.stderr[-800:])
                continue
            n = zipfile.ZipFile(z).namelist()
            hat = "MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe" in n and "MoveEyeSim3D/ps5_bruecke/LIESMICH.md" in n
            ok(hat == mit, ("mit: ps5_bruecke/ps5_bruecke.exe + LIESMICH.md im Paket" if mit else "ohne: kein ps5_bruecke/ im Paket"))
            if mit:
                ok(zipfile.ZipFile(z).read("MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe") == open(bexe, "rb").read(), "die .exe unverändert")
        env = dict(os.environ, PS5_BRUECKE_EXE=os.path.join(tmp, "fehlt.exe"))
        p = subprocess.run(["bash", os.path.join(HIER, "windows_paket.sh"), exe, os.path.join(tmp, "x.zip")], capture_output=True, text=True,
                           env=env, timeout=60)
        ok(p.returncode != 0, "PS5_BRUECKE_EXE gesetzt, Datei fehlt -> Abbruch (lieber kein Paket als ein falsches)")


# ------------------------------------------------------------------------------------------------ Linux (D, E, F)
# Erwartung unabhängig vom Skript aufgeschrieben (linux/input-event-codes.h, Belegung wie hid-sony für den DS4):
# Vertrag-Bit -> evdev-Code
LX_TASTE = {0: 0x130, 1: 0x131, 2: 0x134, 3: 0x133, 4: 0x136, 5: 0x137, 6: 0x13d, 7: 0x13e, 8: 0x13a, 9: 0x13b, 10: 0x13c,
            11: 0x2c0}
LX_ALLE_TASTEN = set(LX_TASTE.values()) | {0x138, 0x139}             # + L2 / R2 digital
LX_ACHSEN = {0: (0, 255), 1: (0, 255), 2: (0, 255), 3: (0, 255), 4: (0, 255), 5: (0, 255), 0x10: (-1, 1), 0x11: (-1, 1)}


class AttrappenUinput:
    """Statt /dev/uinput: merkt sich ioctl / write / close."""

    def __init__(self, fehler_bei=None):
        self.ioctls, self.writes, self.zu, self.fehler_bei = [], [], False, fehler_bei

    def ioctl(self, nr, arg=0):
        if nr == self.fehler_bei:
            raise OSError(25, "Attrappe: ioctl geht nicht")
        self.ioctls.append((nr, arg))

    def write(self, d):
        self.writes.append(bytes(d))

    def close(self):
        self.zu = True


def ereignisse(daten):
    """input_event-Folge -> Liste (Typ, Code, Wert)."""
    e = struct.Struct("@llHHi")
    return [e.unpack_from(daten, i)[2:] for i in range(0, len(daten), e.size)]


def zustand(ev):
    """letzte Werte je (Typ, Code); prüft, dass am Schluss genau ein SYN_REPORT steht."""
    assert ev and ev[-1] == (0, 0, 0), ev[-3:]
    return {(t, c): v for t, c, v in ev[:-1]}


def teil_d():
    print("D  Linux: Pad über uinput (Attrappen-Gerät)")
    g = AttrappenUinput()
    pad = pb.UinputPad(geraet=g)
    ok(pad.status == "ok", "UinputPad: status ok")
    ev_bits = {a for n, a in g.ioctls if n == 0x40045564}
    key_bits = {a for n, a in g.ioctls if n == 0x40045565}
    abs_bits = {a for n, a in g.ioctls if n == 0x40045567}
    ok(ev_bits == {0, 1, 3}, "Ereignisarten EV_SYN, EV_KEY, EV_ABS (%s)" % sorted(ev_bits))
    ok(key_bits == LX_ALLE_TASTEN, "Tasten: ✕○□△ L1 R1 L2 R2 Share Options PS L3 R3 Touchpad (%s)" % sorted(map(hex, key_bits ^ LX_ALLE_TASTEN)))
    ok(abs_bits == set(LX_ACHSEN), "Achsen X Y Z RX RY RZ HAT0X HAT0Y")
    ok(g.ioctls[-1] == (0x5501, 0) and len(g.writes) == 1, "UI_DEV_CREATE zuletzt, nach dem Gerätebeschrieb")
    d = g.writes[0]
    ok(len(d) == 1116, "uinput_user_dev 1116 Byte (%d)" % len(d))
    name = d[:80].rstrip(b"\0").decode()
    bus, ven, prod, ver, ff = struct.unpack_from("=HHHHi", d, 80)
    ok(name == "Sony Interactive Entertainment Wireless Controller", "Name wie der echte Controller (%s)" % name)
    ok((bus, ven, prod, ver, ff) == (0x03, 0x054c, 0x09cc, 0x8111, 0), "USB 054c:09cc Version 8111 (DualShock 4, SDL: PS4 Controller)")
    amax = struct.unpack_from("=64i", d, 92)
    amin = struct.unpack_from("=64i", d, 92 + 256)
    ok(all((amin[c], amax[c]) == b for c, b in LX_ACHSEN.items()), "Bereiche: Sticks / Trigger 0..255, Steuerkreuz -1..1")

    def schick(z):
        n = len(g.writes)
        pad.senden(pb.ds4_bericht(z))
        ok_ = len(g.writes) == n + 1
        return zustand(ereignisse(g.writes[-1])) if ok_ else {}

    falsch = []
    for bit, code in LX_TASTE.items():
        st = schick({"b": 1 << bit})
        gedrueckt = {c for (t, c), v in st.items() if t == 1 and v}
        if gedrueckt != {code}:
            falsch.append("%d:%s" % (bit, sorted(map(hex, gedrueckt))))
    ok(not falsch, "Bitfeld 0..11 -> je genau eine Taste (BTN_SOUTH … BTN_MODE, Touchpad) %s" % (falsch or ""))
    st = schick({"lx": 1.0, "ly": -1.0, "rx": -1.0, "ry": 1.0, "l2": 1.0, "r2": 0.5, "b": 0})
    ok(st[(3, 0)] == 255 and st[(3, 1)] == 0 and st[(3, 3)] == 0 and st[(3, 4)] == 255,
       "Sticks roh wie DualSense: lx 1 -> 255, ly -1 (oben) -> ABS_Y 0, rx -1 -> 0, ry +1 (unten) -> 255")
    ok(st[(3, 2)] == 255 and st[(3, 5)] == 128 and st[(1, 0x138)] == 1 and st[(1, 0x139)] == 1, "L2 / R2: ABS_Z 255, ABS_RZ 128 + BTN_TL2 / BTN_TR2")
    st = schick({"ly": 0.5})
    ok(st[(3, 1)] == 192 and st[(3, 0)] == 128, "ly +0.5 -> 192 (unten), Mitte 128")
    for bits, hx, hy in ((1 << 12, 0, -1), (1 << 13, 0, 1), (1 << 14, -1, 0), (1 << 15, 1, 0), (1 << 12 | 1 << 15, 1, -1),
                         (1 << 12 | 1 << 13, 0, 0)):
        st = schick({"b": bits})
        if (st[(3, 0x10)], st[(3, 0x11)]) != (hx, hy):
            falsch.append("dpad %x" % bits)
    ok(not falsch, "Steuerkreuz -> HAT0X / HAT0Y (↑ = -1, ↑→, ↑↓ = Mitte)")
    st = schick(pb.RUHE)
    ok(all(v == 0 for (t, c), v in st.items() if t == 1) and st[(3, 0)] == st[(3, 1)] == st[(3, 3)] == st[(3, 4)] == 128
       and st[(3, 2)] == st[(3, 5)] == 0, "Ruhe: nichts gedrückt, Sticks 128, Trigger 0")
    schick({"b": 1, "lx": 1})
    pad.freigeben()
    st = zustand(ereignisse(g.writes[-1]))
    ok(st[(1, 0x130)] == 0 and st[(3, 0)] == 128 and g.ioctls[-1] == (0x5502, 0) and g.zu and pad.status == "aus",
       "freigeben: erst Ruhe, dann UI_DEV_DESTROY, Datei zu, status aus")
    pad.senden(pb.ds4_bericht(pb.RUHE))
    ok(True, "senden nach freigeben: still")

    g2 = AttrappenUinput(fehler_bei=0x5501)
    try:
        pb.UinputPad(geraet=g2)
        geworfen = False
    except OSError:
        geworfen = True
    ok(geworfen and g2.zu, "UI_DEV_CREATE geht nicht: Fehler, Datei wieder zu")
    alt = os.environ.get("PS5_BRUECKE_UINPUT")
    try:
        os.environ["PS5_BRUECKE_UINPUT"] = "/gibtsnicht/uinput"
        p1 = pb.linux_pad_oeffnen()
        with tempfile.NamedTemporaryFile() as tf:
            os.environ["PS5_BRUECKE_UINPUT"] = tf.name                   # gewöhnliche Datei: ioctl geht nicht (ENOTTY)
            p2 = pb.linux_pad_oeffnen()
    finally:
        if alt is None:
            os.environ.pop("PS5_BRUECKE_UINPUT", None)
        else:
            os.environ["PS5_BRUECKE_UINPUT"] = alt
    ok(p1.status == "kein_uinput" and p2.status == "kein_uinput", "ohne /dev/uinput bzw. ohne passendes Gerät: kein_uinput")
    p1.senden(pb.ds4_bericht(pb.RUHE))
    p1.freigeben()
    ok(p1.status == "kein_uinput", "KeinUinput: senden / freigeben still, bleibt kein_uinput")

    # ganzer Weg: UDP -> Bruecke -> uinput-Attrappe
    g3 = AttrappenUinput()
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    bereit, erg = threading.Event(), {}
    argv = ["--port-bild", str(pbild), "--port-steuer", str(psteuer), "--schluessel", SCHLUESSEL, "--fps", "5"]
    t = threading.Thread(target=lambda: erg.setdefault("code", pb.main(argv, quelle=AttrappenQuelle(), pad=pb.UinputPad(geraet=g3),
                                                                        bereit=bereit)), daemon=True)
    t.start()
    ok(bereit.wait(5), "Brücke mit uinput-Attrappe bereit")
    ok(json.loads(http(pbild, "/status")[2])["steuer"]["pad"] == "ok", "/status pad ok")
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    u.sendto(json.dumps({"v": 1, "k": SCHLUESSEL, "n": 1, "lx": 0, "ly": -1, "rx": 0, "ry": 0, "l2": 0, "r2": 0,
                         "b": 1 | 1 << 10}).encode(), ("127.0.0.1", psteuer))
    ok(warten(lambda: zustand(ereignisse(g3.writes[-1])).get((1, 0x130)) == 1), "UDP ✕ + PS -> BTN_SOUTH")
    st = zustand(ereignisse(g3.writes[-1]))
    ok(st[(1, 0x13c)] == 1 and st[(3, 1)] == 0, "PS -> BTN_MODE, ly -1 -> ABS_Y 0")
    ok(warten(lambda: zustand(ereignisse(g3.writes[-1])).get((1, 0x130)) == 0, 2), "nach 500 ms ohne Paket: Ruhe am uinput-Gerät")
    u.close()
    http(pbild, "/ende", b"")
    t.join(5)
    ok(erg.get("code") == 0 and g3.ioctls[-1] == (0x5502, 0) and g3.zu, "/ende: UI_DEV_DESTROY, Datei zu")


def _testbild_grau(img):
    img = img.convert("RGB")
    ecke = img.getpixel((5, 5))
    hell = sum(1 for x in range(0, img.width, 2) for y in range(0, img.height, 3) if min(img.getpixel((x, y))) > 220)
    return all(120 <= v <= 136 for v in ecke) and hell > 20


ATTRAPPE_HELFER = r"""
import struct, sys
def m(t):
    b = t.encode(); sys.stdout.buffer.write(b"M" + struct.pack(">I", len(b)) + b); sys.stdout.buffer.flush()
token = sys.stdin.readline().strip()
m("token:neu-" + (token or "leer"))
m("ok")
w, h = 64, 36
sys.stdout.buffer.write(b"F" + struct.pack(">II", w, h) + bytes([20, 200, 30, 0]) * (w * h)); sys.stdout.buffer.flush()
for z in sys.stdin:
    if z.startswith("fps "):
        m("fehler:stream")
        break
"""


def teil_e():
    print("E  Linux: Bild (Wayland ohne Portal, Hilfsprozess-Attrappe, xdotool-Attrappe, X11 auf Xvfb)")
    alt = {k: os.environ.get(k) for k in ("PS5_BRUECKE_PYTHON", "DBUS_SESSION_BUS_ADDRESS", "XDG_CONFIG_HOME")}
    tmp = tempfile.mkdtemp()
    try:
        os.environ["PS5_BRUECKE_PYTHON"] = sys.executable
        os.environ["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=/gibtsnicht/bus"     # kein Portal erreichbar
        os.environ["XDG_CONFIG_HOME"] = tmp
        q = pb.linux_quelle("chiaki", {"XDG_SESSION_TYPE": "wayland", "WAYLAND_DISPLAY": "wayland-9"})
        ok(isinstance(q, pb.WaylandQuelle) and q.x11 is None, "Wayland ohne DISPLAY: Bildschirmfreigabe (ohne XWayland)")
        pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
        bereit, erg = threading.Event(), {}
        argv = ["--port-bild", str(pbild), "--port-steuer", str(psteuer), "--schluessel", SCHLUESSEL, "--breite", "320",
                "--hoehe", "180", "--fps", "5"]
        t = threading.Thread(target=lambda: erg.setdefault("code", pb.main(argv, quelle=q, pad=AttrappenPad(), bereit=bereit)), daemon=True)
        t.start()
        ok(bereit.wait(5), "Brücke (Wayland) bereit")
        ok(warten(lambda: "Wayland" in json.loads(http(pbild, "/status")[2]).get("fehler", ""), 15),
           "Wayland ohne Portal: /status fehler (%s)" % json.loads(http(pbild, "/status")[2]).get("fehler"))
        s_ = json.loads(http(pbild, "/status")[2])
        ok(s_["fenster"] is False and s_["ok"] is True, "Wayland ohne Portal: fenster false, Brücke läuft")
        time.sleep(0.5)
        img = Image.open(io.BytesIO(http(pbild, "/frame.jpg")[2]))
        ok(img.size == (320, 180) and _testbild_grau(img), "Wayland ohne Portal: graues Testbild mit Text")
        http(pbild, "/ende", b"")
        t.join(5)
        ok(erg.get("code") == 0, "Wayland: /ende sauber (Hilfsprozess beendet)")
        ok(not os.path.exists(os.path.join(tmp, "motionwatch")), "ohne Freigabe keine Token-Datei")

        os.environ["PS5_BRUECKE_PYTHON"] = "/gibtsnicht/python3"
        q = pb.PortalQuelle(5)
        img, hinweis = q.bild()
        ok(img is None and hinweis == pb.TEXT_WAYLAND and "python3" in q.fehler, "ohne python3: Testbild + Fehlertext (%s)" % q.fehler)

        # Protokoll des Hilfsprozesses mit einer Attrappe
        os.environ["PS5_BRUECKE_PYTHON"] = sys.executable
        os.makedirs(os.path.join(tmp, "motionwatch"), exist_ok=True)
        open(os.path.join(tmp, "motionwatch", "ps5_bruecke_freigabe.token"), "w").write("alt123")
        q = pb.PortalQuelle(5, code=ATTRAPPE_HELFER)
        q.bild()
        ok(warten(lambda: q.bild()[0] is not None, 5), "Hilfsprozess-Attrappe: Bild kommt an")
        img, hinweis = q.bild()
        ok(img.size == (64, 36) and img.getpixel((3, 3)) == (30, 200, 20) and hinweis == "" and q.fenster and q.fehler == "",
           "BGRx -> RGB richtig, fenster true, kein Fehler")
        tf = os.path.join(tmp, "motionwatch", "ps5_bruecke_freigabe.token")
        ok(warten(lambda: open(tf).read() == "neu-alt123", 3) and (os.stat(tf).st_mode & 0o777) == 0o600,
           "Token: altes an den Hilfsprozess, neues gespeichert (nur für den Benutzer lesbar)")
        q.fps_setzen(7)
        ok(warten(lambda: q.fehler == pb.WAYLAND_FEHLER["stream"], 3), "fps an den Hilfsprozess; dessen Abbruch -> Fehlertext")
        ok(q.bild()[1] == pb.TEXT_WAYLAND, "nach dem Abbruch: Testbild")
        q.schliessen()

        # xdotool-Weg mit Attrappe
        def lauf(argv, timeout=3.0):
            if argv[:2] == ["xdotool", "search"]:
                return {"--class": "11\n", "--classname": "", "--name": "22\n"}[argv[3]]
            if argv[:2] == ["xdotool", "getwindowgeometry"]:
                return {"11": "WINDOW=11\nX=5\nY=6\nWIDTH=640\nHEIGHT=360\n", "22": "X=0\nY=0\nWIDTH=900\nHEIGHT=700\n"}[argv[3]]
            return ""

        class Region:
            def grab(self, x, y, bw, bh):
                Region.r = (x, y, bw, bh)
                return Image.new("RGB", (bw, bh), (1, 2, 3))
        xq = pb.XdotoolQuelle("chi.aki", lauf=lauf)
        xq.region = Region()
        img, _ = xq.bild()
        ok(xq.fenster and Region.r == (5, 6, 640, 360), "xdotool: Klasse vor (grösserem) Titel-Treffer, Rechteck des Fensters")
    finally:
        for k, v in alt.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(tmp, ignore_errors=True)

    # als eigener Prozess: Wayland ohne Portal
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    pr = starten(pbild, psteuer, env=prozess_env(XDG_SESSION_TYPE="wayland", WAYLAND_DISPLAY="wayland-9",
                                                 DBUS_SESSION_BUS_ADDRESS="unix:path=/gibtsnicht/bus",
                                                 XDG_CONFIG_HOME=tempfile.gettempdir()))
    try:
        ok(warten(lambda: _offen(pbild) and "Wayland" in json.loads(http(pbild, "/status", timeout=1)[2]).get("fehler", ""), 15),
           "Prozess unter Wayland ohne Portal: läuft, fehler nennt Wayland")
        img = Image.open(io.BytesIO(http(pbild, "/frame.jpg")[2]))
        ok(_testbild_grau(img), "Prozess unter Wayland ohne Portal: Testbild")
    finally:
        if _offen(pbild):
            http(pbild, "/ende", b"")
        try:
            ok(pr.wait(8) == 0, "Prozess (Wayland) endet mit Code 0")
        except subprocess.TimeoutExpired:
            pr.kill()
            ok(False, "Prozess (Wayland) endet mit Code 0")
    x11_xvfb()


class Xvfb:
    def __init__(self):
        self.p, self.nr = None, None

    def __enter__(self):
        for nr in range(91, 120):
            if os.path.exists("/tmp/.X11-unix/X%d" % nr) or os.path.exists("/tmp/.X%d-lock" % nr):
                continue
            self.p = subprocess.Popen(["Xvfb", ":%d" % nr, "-screen", "0", "1280x800x24", "-nolisten", "tcp"],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if warten(lambda: os.path.exists("/tmp/.X11-unix/X%d" % nr) or self.p.poll() is not None, 5) and self.p.poll() is None:
                self.nr = nr
                return self
        raise OSError("Xvfb startet nicht")

    def __exit__(self, *a):
        if self.p is not None:
            self.p.send_signal(signal.SIGTERM)
            try:
                self.p.wait(5)
            except subprocess.TimeoutExpired:
                self.p.kill()


def _fenster(d, klasse, titel, xy, wh, farbe):
    from Xlib import X
    scr = d.screen()
    w = scr.root.create_window(xy[0], xy[1], wh[0], wh[1], 0, scr.root_depth, X.InputOutput, X.CopyFromParent,
                               background_pixel=farbe)
    w.set_wm_class(klasse, klasse)
    w.set_wm_name(titel)
    w.map()
    d.sync()
    return w


def x11_xvfb(binaer=False):
    if importlib.util.find_spec("Xlib") is None or importlib.util.find_spec("mss") is None:
        print("  (python-xlib / mss fehlt - X11-Prüfung übersprungen)")
        ausgelassen.melden("X11-Prüfung", "python-xlib oder mss fehlt")
        return
    if not shutil.which("Xvfb"):
        print("  (Xvfb fehlt - X11-Prüfung übersprungen)")
        ausgelassen.melden("X11-Prüfung", "Xvfb fehlt")
        return
    from Xlib import display as xdisplay
    with Xvfb() as xv:
        anz = ":%d" % xv.nr
        d = xdisplay.Display(anz)
        blau = _fenster(d, "xterm", "Terminal - chiaki-ng starten", (0, 0), (900, 700), 0x0000FF)
        rot = _fenster(d, "chiaki-ng", "chiaki-ng | Stream", (100, 50), (640, 360), 0xFF0000)
        time.sleep(0.3)
        if not binaer:
            q = pb.linux_quelle("chiaki", {"DISPLAY": anz, "XDG_SESSION_TYPE": "x11"})
            ok(isinstance(q, pb.X11Quelle), "X11: python-xlib-Quelle")
            img, h = q.bild()
            px = img.getpixel((320, 180)) if img is not None else None
            ok(img is not None and img.size == (640, 360) and px[0] > 200 and px[1] < 40 and px[2] < 40 and q.fenster,
               "X11: chiaki-Fenster (Klasse) vor dem grösseren Terminal mit «chiaki» im Titel, Bild rot (%s, %s)" % (px, h))
            rot.unmap()
            d.sync()
            time.sleep(0.2)
            img, h = q.bild()
            ok(img is None and h == pb.TEXT_MINIMIERT, "X11: unsichtbares (minimiertes) Fenster -> Hinweis (%s)" % h)
            rot.destroy()
            d.sync()
            q.gesucht = 0.0
            img, h = q.bild()
            ok(img is not None and img.getpixel((10, 10))[2] > 200, "X11: Fenster weg -> nächster Treffer (Titel)")
            q.schliessen()
            rot = _fenster(d, "chiaki-ng", "chiaki-ng | Stream", (100, 50), (640, 360), 0xFF0000)
            time.sleep(0.3)
        # Brücke als Prozess auf diesem Bildschirm (Skript oder gebaute Fassung)
        pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
        pr = starten(pbild, psteuer, env=prozess_env(DISPLAY=anz))
        try:
            ok(warten(lambda: _offen(pbild) and json.loads(http(pbild, "/status", timeout=1)[2]).get("fenster") is True, 15),
               "Prozess auf X11: chiaki-Fenster gefunden")
            time.sleep(0.6)
            img = Image.open(io.BytesIO(http(pbild, "/frame.jpg")[2])).convert("RGB")
            px = img.getpixel((160, 90))
            ok(px[0] > 180 and px[1] < 60 and px[2] < 60, "Prozess auf X11: /frame.jpg zeigt das Fenster (%s)" % (px,))
            s_ = json.loads(http(pbild, "/status")[2])
            ok(s_["steuer"]["pad"] == "kein_uinput" and s_["fehler"] == "", "Prozess auf X11: pad kein_uinput, kein Fehler")
        finally:
            if _offen(pbild):
                http(pbild, "/ende", b"")
            try:
                ok(pr.wait(8) == 0, "Prozess (X11) endet mit Code 0")
            except subprocess.TimeoutExpired:
                pr.kill()
                ok(False, "Prozess (X11) endet mit Code 0")
        blau.destroy()
        d.close()


def teil_f():
    print("F  Linux-Paket mit / ohne ps5_bruecke.x86_64 (linux_paket.sh)")
    if not shutil.which("zip") or not shutil.which("bash"):
        print("  (zip / bash fehlt - übersprungen)")
        return
    sys.path.insert(0, HIER)
    import versionen
    v = None
    try:
        lies = open(os.path.join(R, "simulator3d", "Lies mich.txt"), encoding="utf-8").read()
        import re
        m = re.search(r"NEU IN (\d+\.\d+\.\d+)\n", lies)
        v = m.group(1) if m else None
    except OSError:
        pass
    with tempfile.TemporaryDirectory() as tmp:
        sim = os.path.join(tmp, "MoveEyeSim3D.x86_64")
        elf = b"\x7fELF\x02\x01\x01" + b"\0" * 11 + b"\x3e\x00" + b"\0" * 60
        open(sim, "wb").write(elf)
        br = os.path.join(tmp, "ps5_bruecke")
        open(br, "wb").write(elf + b"bruecke")
        for mit in (True, False):
            env = dict(os.environ)
            env.pop("PS5_BRUECKE_LINUX", None)
            if mit:
                env["PS5_BRUECKE_LINUX"] = br
            z = os.path.join(tmp, "l%d.zip" % mit)
            p = subprocess.run(["bash", os.path.join(HIER, "linux_paket.sh"), sim, z], capture_output=True, text=True, env=env, timeout=120)
            if p.returncode != 0 and "menschen" in (p.stdout + p.stderr).lower():
                print("  (Menschen-Paket fehlt hier - übersprungen)")
                return
            ok(p.returncode == 0, "linux_paket.sh %s ps5_bruecke läuft" % ("mit" if mit else "ohne"))
            if p.returncode:
                print(p.stdout[-800:], p.stderr[-800:])
                continue
            zf = zipfile.ZipFile(z)
            n = zf.namelist()
            teile = ("MoveEyeSim3D/ps5_bruecke.x86_64", "MoveEyeSim3D/ps5_bruecke_LIESMICH.md", "MoveEyeSim3D/60-moveeye-ps5-bruecke.rules")
            hat = all(x in n for x in teile)
            ok(hat == mit and (mit or not any("ps5" in x for x in n)),
               "mit: ps5_bruecke.x86_64 + LIESMICH + udev-Regel oben im Ordner" if mit else "ohne: keine PS5-Brücke im Paket")
            if mit:
                mode = (zf.getinfo(teile[0]).external_attr >> 16) & 0o777
                ok(zf.read(teile[0]) == open(br, "rb").read() and mode == 0o755, "Brücke unverändert, ausführbar (755)")
                ok(b'TAG+="uaccess"' in zf.read(teile[2]), "udev-Regel mit uaccess")
                if v:
                    f = versionen.paket_inhalt(z, "linux", v)
                    ok(not any("ps5" in x for x in f), "versionen.paket_inhalt: Brücke ok (%s)" % f)
        env = dict(os.environ, PS5_BRUECKE_LINUX=os.path.join(tmp, "fehlt"))
        p = subprocess.run(["bash", os.path.join(HIER, "linux_paket.sh"), sim, os.path.join(tmp, "x.zip")], capture_output=True,
                           text=True, env=env, timeout=60)
        ok(p.returncode != 0, "PS5_BRUECKE_LINUX gesetzt, Datei fehlt -> Abbruch")
        bexe = os.path.join(tmp, "b.exe")
        open(bexe, "wb").write(b"MZ" + b"\0" * 64)
        env = dict(os.environ, PS5_BRUECKE_LINUX=bexe)
        p = subprocess.run(["bash", os.path.join(HIER, "linux_paket.sh"), sim, os.path.join(tmp, "y.zip")], capture_output=True,
                           text=True, env=env, timeout=60)
        ok(p.returncode != 0, "PS5_BRUECKE_LINUX ist keine Linux-Datei -> Abbruch")


def binaer(pfad):
    """Kurzprüfung der gebauten Linux-Brücke (Workflow «PS5-Brücke», Job linux)."""
    global PROGRAMM
    PROGRAMM = [os.path.abspath(pfad)]
    v = subprocess.run([*PROGRAMM, "--version"], capture_output=True, text=True, timeout=60)
    ok(v.returncode == 0 and "PS5-Br" in v.stdout and pb.VERSION in v.stdout, "--version: %s" % v.stdout.strip())
    teil_b()
    x11_xvfb(binaer=True)
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    py = shutil.which("python3", path="/usr/bin:/bin") or sys.executable
    pr = starten(pbild, psteuer, env=prozess_env(XDG_SESSION_TYPE="wayland", WAYLAND_DISPLAY="wayland-9", PS5_BRUECKE_PYTHON=py,
                                                 DBUS_SESSION_BUS_ADDRESS="unix:path=/gibtsnicht/bus",
                                                 XDG_CONFIG_HOME=tempfile.gettempdir()))
    try:
        ok(warten(lambda: _offen(pbild) and "Wayland" in json.loads(http(pbild, "/status", timeout=1)[2]).get("fehler", ""), 20),
           "gebaute Brücke unter Wayland ohne Portal: Fehlertext, Hilfsprozess mit dem python3 des Systems")
    finally:
        if _offen(pbild):
            http(pbild, "/ende", b"")
        try:
            ok(pr.wait(8) == 0, "gebaute Brücke (Wayland) endet mit Code 0")
        except subprocess.TimeoutExpired:
            pr.kill()


def main():
    t0 = time.monotonic()
    if len(sys.argv) == 3 and sys.argv[1] == "--binaer":
        binaer(sys.argv[2])
    else:
        teil_a()
        teil_b()
        teil_c()
        if sys.platform.startswith("linux"):
            teil_d()
            teil_e()
            teil_f()
    print("PS5-Brücke: %s (%.1f s)" % ("alles gut" if not FEHLER else "%d FEHLER" % len(FEHLER), time.monotonic() - t0))
    for f in FEHLER:
        print("  - " + f)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
