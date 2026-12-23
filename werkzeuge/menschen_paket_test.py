#!/usr/bin/env python3
"""Test: das Menschen-Paket liegt in den Simulator-Paketen Windows und Linux (Besitzer 30.11.2026).

windows_paket.sh und linux_paket.sh werden mit einem Ersatz-Programm (ein paar Bytes) aufgerufen; geprüft wird:
  * MoveEyeSim3D/figuren/menschen_v1.zip liegt in beiden ZIP, Bytes gleich wie simulator3d/pakete/menschen_v1.zip,
    Grösse und SHA-256 wie MPACK_SIZE / MPACK_SHA in simulator3d/scripts/figur_mensch.gd (dort sucht der Simulator)
  * figur_mensch.gd sucht wirklich in <Programmordner>/figuren/
  * das Pi-Paket bleibt ohne (linux_paket.sh --pi)
  * menschen_ins_paket.sh bricht ab, wenn die Prüfsumme nicht stimmt (Kopie des Repositorys mit falscher MPACK_SHA)
Ohne Netz, ohne Godot. Braucht zip.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HIER)
FEHLER = []
KOEPFE = (("PAKET_FEIN", "koepfe_v1.zip"), ("PAKET_EINFACH", "koepfe_leicht_v1.zip"))


def ok(b, text):
    print(("  ok   " if b else "  FEHLER ") + text, flush=True)
    if not b:
        FEHLER.append(text)


def main():
    if not shutil.which("zip"):
        print("zip fehlt – übersprungen")
        return 0
    g = open(os.path.join(R, "simulator3d/scripts/figur_mensch.gd"), encoding="utf-8").read()
    size = int(re.search(r'^const MPACK_SIZE := (\d+)', g, re.M).group(1))
    sha = re.search(r'^const MPACK_SHA := "([0-9a-f]{64})"', g, re.M).group(1)
    q = open(os.path.join(R, "simulator3d/pakete/menschen_v1.zip"), "rb").read()
    ok(len(q) == size and hashlib.sha256(q).hexdigest() == sha, "Paket im Repository = MPACK_SIZE / MPACK_SHA (%d Bytes)" % size)
    ok('exe_dir.path_join("figuren").path_join(MPACK)' in g, "figur_mensch.gd sucht in <Programmordner>/figuren/")
    tmp = tempfile.mkdtemp(prefix="mw_menschen_")
    try:
        exe = os.path.join(tmp, "MoveEyeSim3D.exe")
        open(exe, "wb").write(b"MZ-ersatz")
        lx = os.path.join(tmp, "MoveEyeSim3D.x86_64")
        open(lx, "wb").write(b"\x7fELF-ersatz")
        for name, cmd, zp in (("Windows", ["bash", os.path.join(HIER, "windows_paket.sh"), exe, os.path.join(tmp, "win.zip")], "win.zip"),
                              ("Linux", ["bash", os.path.join(HIER, "linux_paket.sh"), lx, os.path.join(tmp, "linux.zip")], "linux.zip")):
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            ok(r.returncode == 0, "%s: packen geht (%s)" % (name, (r.stdout + r.stderr).strip().splitlines()[-1:] if r.returncode else "Exit 0"))
            if r.returncode:
                continue
            with zipfile.ZipFile(os.path.join(tmp, zp)) as z:
                n = z.namelist()
                for kn, kf in KOEPFE:                              # Spielfigur, fein und einfach (figur_kopf.gd PAKETE)
                    ke = "MoveEyeSim3D/figuren/" + kf
                    kq = open(os.path.join(R, "simulator3d/pakete", kf), "rb").read()
                    kg = open(os.path.join(R, "simulator3d/scripts/figur_kopf.gd"), encoding="utf-8").read()
                    ok(ke in n and z.read(ke) == kq and '%s := ["%s", %d, "%s"]' % (kn, kf, len(kq), hashlib.sha256(kq).hexdigest()) in kg, "%s: %s liegt im ZIP, Grösse und Prüfsumme wie figur_kopf.gd" % (name, kf))
                e = "MoveEyeSim3D/figuren/menschen_v1.zip"
                ok(e in n, "%s: %s liegt im ZIP" % (name, e))
                if e in n:
                    d = z.read(e)
                    ok(len(d) == size and hashlib.sha256(d).hexdigest() == sha and d == q,
                       "%s: Grösse und SHA-256 stimmen (%d Bytes, %s…)" % (name, len(d), hashlib.sha256(d).hexdigest()[:12]))
                ok(any(x.endswith("Lies mich.txt") for x in n), "%s: sonst wie bisher («Lies mich.txt» dabei)" % name)
        # Pi package: without
        pi = os.path.join(tmp, "MoveEyeSim3D.arm64")
        open(pi, "wb").write(bytes.fromhex("7f454c46020101") + b"\x00" * 9 + bytes.fromhex("0200b700") + b"\x00" * 40)
        r = subprocess.run(["bash", os.path.join(HIER, "linux_paket.sh"), "--pi", pi, os.path.join(tmp, "pi.zip")], capture_output=True, text=True, timeout=300)
        if r.returncode == 0:
            with zipfile.ZipFile(os.path.join(tmp, "pi.zip")) as z:
                ok(not any("figuren/" in x for x in z.namelist()), "Pi-Paket: ohne Menschen-Paket (wie bisher)")
        else:
            ok(False, "Pi-Paket: packen geht (%s)" % (r.stdout + r.stderr).strip()[-200:])
        # wrong checksum -> abort (a copy of the needed files with another MPACK_SHA)
        k = os.path.join(tmp, "kopie")
        os.makedirs(os.path.join(k, "werkzeuge")); os.makedirs(os.path.join(k, "simulator3d/scripts")); os.makedirs(os.path.join(k, "simulator3d/pakete"))
        shutil.copy(os.path.join(HIER, "menschen_ins_paket.sh"), os.path.join(k, "werkzeuge"))
        shutil.copy(os.path.join(R, "simulator3d/pakete/menschen_v1.zip"), os.path.join(k, "simulator3d/pakete"))
        open(os.path.join(k, "simulator3d/scripts/figur_mensch.gd"), "w", encoding="utf-8").write(g.replace(sha, "0" * 64))
        ziel = os.path.join(tmp, "ziel"); os.makedirs(ziel)
        r = subprocess.run(["bash", os.path.join(k, "werkzeuge/menschen_ins_paket.sh"), ziel], capture_output=True, text=True, timeout=60)
        ok(r.returncode != 0 and not os.path.exists(os.path.join(ziel, "figuren", "menschen_v1.zip")) and "Prüfsumme" in r.stdout + r.stderr,
           "falsche Prüfsumme: Packen bricht ab, nichts gelegt")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Menschen-Paket-Test: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
