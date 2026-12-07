#!/usr/bin/env python3
"""Hilfsskript des Auftrags: Selbsttest laufen lassen und nur die roten Zeilen (✗) und die Schlusszeile zeigen."""
import glob
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
datei = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
p = subprocess.run([sys.executable, datei, "--self-test", "."], cwd=REPO, capture_output=True, text=True)
lines = p.stdout.splitlines()
print("%d Zeilen ✓, %d Zeilen ✗" % (sum(1 for x in lines if x.startswith("✓")), sum(1 for x in lines if x.startswith("✗"))))
for x in lines:
    if x.startswith("✗") or "Self-test" in x:
        print(x)
sys.exit(p.returncode)
