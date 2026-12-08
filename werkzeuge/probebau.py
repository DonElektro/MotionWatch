#!/usr/bin/env python3
"""Probe-Bau für Helfer (Pi-Aufträge): setzt quelle/ wie werkzeuge/bauen.py zusammen, schreibt aber NUR in einen eigenen Ordner
(Standard: <tmp>/mw_probebau) – nie ins Repository, nie eine veröffentlichte Datei. So lassen sich Änderungen in quelle/ lokal
testen, ohne eine neue Nummer zu vergeben (das macht der Integrator beim Release).

  python3 werkzeuge/probebau.py [--ordner ORDNER]
  danach z. B.: python3 werkzeuge/claude_gesicht_test.py --datei ORDNER/webcam_bewegung_X_Y_Z.py
"""
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bauen  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ordner", default=os.path.join(tempfile.gettempdir(), "mw_probebau"))
    a = ap.parse_args()
    ziel = os.path.abspath(a.ordner)
    if os.path.commonpath([ziel, bauen.REPO]) == bauen.REPO:
        print("ABBRUCH: der Probe-Bau gehört nicht ins Repository (%s)" % ziel)
        return 1
    if not bauen.doppelte_melden():
        return 1
    os.makedirs(ziel, exist_ok=True)
    v = bauen.version()
    text, ents, _v, zeilen = bauen.zusammensetzen_klein("")
    if ents:
        zb = bauen.zd_bytes(v, ents, zeilen)
        with open(os.path.join(ziel, os.path.basename(bauen.zd_pfad(v))), "wb") as fh:
            fh.write(zb)
        text = bauen.zusammensetzen_klein(hashlib.sha256(zb).hexdigest())[0]
    f = os.path.join(ziel, os.path.basename(bauen.dateiname(v)))
    with open(f, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    r = subprocess.run([sys.executable, "-m", "py_compile", f], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        return 1
    print("Probe-Bau: %s (%d Zeilen, %.2f MiB)" % (f, text.count("\n"), len(text.encode()) / 1048576))
    return 0


if __name__ == "__main__":
    sys.exit(main())
