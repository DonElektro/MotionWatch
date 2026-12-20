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
"""

import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile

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


def starten(pbild, psteuer, extra=()):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.Popen([sys.executable, "-I", SKRIPT, "--port-bild", str(pbild), "--port-steuer", str(psteuer),
                             "--schluessel", SCHLUESSEL, "--breite", "320", "--hoehe", "180", "--fps", "5", *extra],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)


def teil_b():
    print("B  echtes Skript als Prozess (Linux: kein Fenster, kein ViGEmBus)")
    p = subprocess.run([sys.executable, "-I", SKRIPT, "--schluessel", "geheim-falsch-123"], capture_output=True, text=True, timeout=20)
    ok(p.returncode == 2 and "geheim-falsch-123" not in p.stdout + p.stderr, "falscher Schlüssel: Abbruch, Wert nicht ausgegeben")
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    pr = starten(pbild, psteuer)
    ok(warten(lambda: http(pbild, "/status", timeout=1)[0] == 200 if _offen(pbild) else False, 10), "Prozess antwortet")
    s = json.loads(http(pbild, "/status")[2])
    ok(s["fenster"] is False and s["steuer"]["pad"] == "kein_vigem", "fenster false, pad kein_vigem")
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


def main():
    t0 = time.monotonic()
    teil_a()
    teil_b()
    teil_c()
    print("PS5-Brücke: %s (%.1f s)" % ("alles gut" if not FEHLER else "%d FEHLER" % len(FEHLER), time.monotonic() - t0))
    for f in FEHLER:
        print("  - " + f)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
