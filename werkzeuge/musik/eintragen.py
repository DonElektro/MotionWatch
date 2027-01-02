#!/usr/bin/env python3
"""Grösse und Prüfsumme der Wanderstücke (simulator3d/pakete/musik/wahl_*.ogg) in scripts/musik_wahl.gd eintragen, nach jedem Bau.
    python3 werkzeuge/musik/eintragen.py [--pruefen]"""
import hashlib
import pathlib
import re
import sys

W = pathlib.Path(__file__).resolve().parents[2] / "simulator3d"
gd = W / "scripts" / "musik_wahl.gd"
alt = neu = gd.read_text(encoding="utf-8")
for p in sorted((W / "pakete" / "musik").glob("wahl_*.ogg")):
    b = p.read_bytes()
    neu, n = re.subn(r'("%s": \["[^"]+"), \d+, "[0-9a-f]*"\]' % p.stem, r'\1, %d, "%s"]' % (len(b), hashlib.sha256(b).hexdigest()), neu)
    if n != 1:
        sys.exit("kein Eintrag für " + p.name)
if "--pruefen" in sys.argv:
    sys.exit(0 if alt == neu else "Prüfsummen passen nicht: python3 werkzeuge/musik/eintragen.py")
gd.write_text(neu, encoding="utf-8")
print("eingetragen" if alt != neu else "unverändert")
