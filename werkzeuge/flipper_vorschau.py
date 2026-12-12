#!/usr/bin/env python3
"""Vorschau der Flipper-App MoveEye als PNG (128 × 64 px, ×4 vergrössert, Flipper-Orange).

Zeichnet die echten Zeichenfunktionen aus flipper/moveeye_app/me_ui.c – nicht nachgebaut, sondern mit gcc für den PC
übersetzt: die Leinwand (werkzeuge/flipper_host/canvas_u8g2.c) ruft u8g2 mit den Flipper-Schriften genau wie
applications/services/gui/canvas.c der Firmware. Dafür braucht es lib/u8g2 der Firmware 1.5.1:

  python3 werkzeuge/flipper_vorschau.py                       # holt die Firmware (nur lib/u8g2) nach /tmp, wenn nötig
  python3 werkzeuge/flipper_vorschau.py --firmware PFAD       # vorhandener Checkout von flipperdevices/flipperzero-firmware
  python3 werkzeuge/flipper_vorschau.py --alle                # alle Bildschirme, nicht nur die zwei Hauptseiten

Schreibt flipper/vorschau/*.png. Exit 1, wenn ein Text hinausragt oder ein Zeichen fehlt (nur ASCII in den Schriften).
"""
import argparse
import glob
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
APP = os.path.join(REPO, "flipper", "moveeye_app")
HOST = os.path.join(HIER, "flipper_host")
ZIEL = os.path.join(REPO, "flipper", "vorschau")
FW_TAG = "1.5.1"
FW_URL = "https://github.com/flipperdevices/flipperzero-firmware"

HAUPT = {"1_startseite", "2_mehr"}            # die zwei Seiten, die der Besitzer sehen will
HINTERGRUND = (255, 130, 0)                     # Flipper-Display (Orange)
PIXEL = (0, 0, 0)
MASS = 4


def png(pfad, puffer, mass=MASS):
    """1024 Byte (8 Seiten × 128, Bit 0 = oben) -> PNG, ohne Pillow."""
    breite, hoehe = 128 * mass, 64 * mass
    zeilen = bytearray()
    for y in range(64):
        zeile = bytearray([0])
        for x in range(128):
            an = puffer[(y // 8) * 128 + x] >> (y % 8) & 1
            zeile += bytes(PIXEL if an else HINTERGRUND) * mass
        for _ in range(mass):
            zeilen += zeile

    def stueck(art, daten):
        s = art + daten
        return struct.pack(">I", len(daten)) + s + struct.pack(">I", zlib.crc32(s) & 0xFFFFFFFF)

    roh = b"\x89PNG\r\n\x1a\n" + stueck(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe, 8, 2, 0, 0, 0))
    roh += stueck(b"IDAT", zlib.compress(bytes(zeilen), 9)) + stueck(b"IEND", b"")
    with open(pfad, "wb") as f:
        f.write(roh)


def firmware_holen(ordner):
    """Nur lib/u8g2 der Firmware (sparse, flach)."""
    if os.path.isfile(os.path.join(ordner, "lib", "u8g2", "u8g2.h")):
        return ordner
    os.makedirs(ordner, exist_ok=True)
    befehle = [
        ["git", "init", "-q", ordner],
        ["git", "-C", ordner, "remote", "add", "origin", FW_URL],
        ["git", "-C", ordner, "sparse-checkout", "set", "lib/u8g2"],
        ["git", "-C", ordner, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", "tag", FW_TAG],
        ["git", "-C", ordner, "checkout", "-q", FW_TAG],
    ]
    for b in befehle:
        subprocess.run(b, check=True, env=dict(os.environ, GIT_LFS_SKIP_SMUDGE="1"))
    return ordner


def uebersetzen(u8g2, programm, mit_u8g2=True):
    quellen = [os.path.join(HOST, "szenen.c"), os.path.join(APP, "me_ui.c"), os.path.join(APP, "me_proto.c")]
    if mit_u8g2:
        quellen.append(os.path.join(HOST, "canvas_u8g2.c"))
        quellen += [p for p in sorted(glob.glob(os.path.join(u8g2, "*.c"))) if not p.endswith("u8g2_glue.c")]
        schalter = ["-std=gnu11", "-O1", "-w", "-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections",
                    "-I" + u8g2]
    else:
        quellen.append(os.path.join(HOST, "canvas_stub.c"))
        schalter = ["-std=c11", "-O2", "-Wall", "-Wextra", "-Werror"]
    befehl = [os.environ.get("CC", "gcc")] + schalter + ["-I" + HOST, "-I" + APP, "-o", programm] + quellen
    subprocess.run(befehl, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--firmware", help="Checkout der Firmware (mit lib/u8g2)")
    ap.add_argument("--alle", action="store_true", help="alle Bildschirme schreiben")
    ap.add_argument("--ziel", default=ZIEL)
    a = ap.parse_args()

    fw = a.firmware or os.path.join(tempfile.gettempdir(), "flipper-fw-" + FW_TAG)
    if not a.firmware:
        firmware_holen(fw)
    u8g2 = os.path.join(fw, "lib", "u8g2")
    if not os.path.isfile(os.path.join(u8g2, "u8g2.h")):
        sys.exit("lib/u8g2 fehlt in " + fw)

    with tempfile.TemporaryDirectory() as tmp:
        prog = os.path.join(tmp, "szenen")
        uebersetzen(u8g2, prog)
        r = subprocess.run([prog, tmp])
        os.makedirs(a.ziel, exist_ok=True)
        n = 0
        for b in sorted(glob.glob(os.path.join(tmp, "*.bin"))):
            name = os.path.splitext(os.path.basename(b))[0]
            if not a.alle and name not in HAUPT:
                continue
            with open(b, "rb") as f:
                png(os.path.join(a.ziel, name + ".png"), f.read())
            n += 1
        print("%d Vorschau(en) in %s" % (n, os.path.relpath(a.ziel, REPO)))
        return r.returncode


if __name__ == "__main__":
    sys.exit(main())
