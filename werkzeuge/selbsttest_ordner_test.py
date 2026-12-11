#!/usr/bin/env python3
"""Test «Selbsttest mit eigenem Datenordner» (4.71.0, Phase 2 P5, Teile 010 / 390): `--self-test` schreibt nie in die
echten Einstellungen (~/.config/motionwatch) und startet die Lade-Threads der späteren Teile nicht (SELFTEST_MODE, 010).

Startet die gebaute Datei mit HOME auf einem leeren Ordner (ohne MOTIONWATCH_HOME / XDG_CONFIG_HOME) und eigenem TMPDIR:
  1. `--self-test` endet mit 0, die Zeile «Self-test: own data folder, no load threads» ist ✓
  2. danach liegt im HOME keine Datei (keine motionwatch_settings.json, kein Protokoll)
  3. der eigene Temp-Ordner des Selbsttests ist wieder weg
  4. ein schon vorhandener ~/.config/motionwatch/motionwatch_settings.json bleibt Byte für Byte gleich
  5. `--make-manifest` in einen leeren Ordner schreibt nichts ins HOME

  python3 werkzeuge/selbsttest_ordner_test.py [--datei X.py]
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
erg = []


def ok(b, t):
    erg.append((bool(b), t))
    print(("  ok   " if b else "  FEHLER  ") + t, flush=True)


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    fs = [p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("_3_0_2.py")]
    return max(fs, key=key)


def umgebung(home, tmp):
    env = {k: v for k, v in os.environ.items() if k not in ("MOTIONWATCH_HOME", "XDG_CONFIG_HOME", "SUDO_USER")}
    env.update(HOME=home, TMPDIR=tmp, MW_SELFTEST_NO_SIG="1")
    return env


def dateien(d):
    return sorted(os.path.relpath(os.path.join(r, f), d) for r, _, fs in os.walk(d) for f in fs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    print("Datei:", os.path.basename(datei), flush=True)
    basis = tempfile.mkdtemp(prefix="mw_stordner_")
    try:
        home, tmp = os.path.join(basis, "home"), os.path.join(basis, "tmp")
        os.makedirs(home); os.makedirs(tmp)
        r = subprocess.run([sys.executable, datei, "--self-test"], cwd=basis, env=umgebung(home, tmp),
                           capture_output=True, text=True, timeout=1500)
        aus = r.stdout + r.stderr
        ok(r.returncode == 0, "Selbsttest Exit 0 (ist %s)%s" % (r.returncode, "" if r.returncode == 0 else ": " + aus[-600:]))
        z = [l for l in aus.splitlines() if "Self-test: own data folder" in l]
        ok(z and z[0].startswith("✓") and "no load threads" in z[0], "Zeile «own data folder, no load threads»: %s" % (z[:1] or ["fehlt"])[0][:160])
        ok(dateien(home) == [], "nichts im HOME geschrieben: %s" % (dateien(home)[:8] or "leer"))
        rest = [p for p in os.listdir(tmp) if p.startswith("moveeye-selftest-")]
        ok(not rest, "eigener Temp-Ordner wieder weg: %s" % (rest or "ja"))

        # 4. vorhandene echte Einstellungen bleiben gleich
        home2 = os.path.join(basis, "home2"); cfgd = os.path.join(home2, ".config", "motionwatch")
        os.makedirs(cfgd)
        echt = b'{"cfg": {"lang": "it", "note": "echte Einstellungen"}, "saved": "2026-12-11T10:00:00"}'
        with open(os.path.join(cfgd, "motionwatch_settings.json"), "wb") as f:
            f.write(echt)
        r2 = subprocess.run([sys.executable, datei, "--self-test"], cwd=basis, env=umgebung(home2, tmp),
                            capture_output=True, text=True, timeout=1500)
        ok(r2.returncode == 0, "Selbsttest mit vorhandenen Einstellungen Exit 0 (ist %s)" % r2.returncode)
        with open(os.path.join(cfgd, "motionwatch_settings.json"), "rb") as f:
            ok(f.read() == echt, "vorhandene Einstellungen Byte für Byte gleich")
        ok(dateien(home2) == [".config/motionwatch/motionwatch_settings.json"], "keine weiteren Dateien im HOME: %s" % dateien(home2)[:8])

        # 5. --make-manifest
        home3, ordner = os.path.join(basis, "home3"), os.path.join(basis, "man")
        os.makedirs(home3); os.makedirs(ordner)
        shutil.copy(datei, ordner)
        zd = re.sub(r"webcam_bewegung_(\d+_\d+_\d+)\.py$", r"moveeye_daten_\1.zip", datei)
        if os.path.exists(zd):
            shutil.copy(zd, ordner)
        r3 = subprocess.run([sys.executable, datei, "--make-manifest", ordner], cwd=basis, env=umgebung(home3, tmp),
                            capture_output=True, text=True, timeout=600)
        ok(r3.returncode == 0 and os.path.exists(os.path.join(ordner, "versions.json")),
           "--make-manifest Exit 0, versions.json geschrieben (ist %s)%s" % (r3.returncode, "" if r3.returncode == 0 else ": " + (r3.stdout + r3.stderr)[-400:]))
        ok(dateien(home3) == [], "--make-manifest: nichts im HOME geschrieben: %s" % (dateien(home3)[:8] or "leer"))
    finally:
        shutil.rmtree(basis, ignore_errors=True)
    bad = [t for b, t in erg if not b]
    print("\n%d/%d ok" % (len(erg) - len(bad), len(erg)), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
