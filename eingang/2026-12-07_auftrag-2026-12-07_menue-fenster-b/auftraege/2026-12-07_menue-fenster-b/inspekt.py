#!/usr/bin/env python3
"""Hilfsskript des Auftrags menue-fenster-b: lädt das gebaute Programm und zeigt Gruppen / Seiten (nur lesen)."""
import glob
import importlib.util
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def laden():
    datei = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                   key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    spec = importlib.util.spec_from_file_location("moveeye_insp", datei)
    m = importlib.util.module_from_spec(spec)
    sys.modules["moveeye_insp"] = m
    alt = os.getcwd()
    os.chdir(os.path.dirname(datei))
    try:
        spec.loader.exec_module(m)
    finally:
        os.chdir(alt)
    return m


m = laden()
was = sys.argv[1] if len(sys.argv) > 1 else "pages"
if was == "pages":
    for pg, gs in m.MS_PAGES.items():
        print("==", pg)
        for g, its in gs:
            print("  ", g, [it[0] for it in its])
elif was == "tk":
    for g in m.TK_GROUPS:
        print(g)
    print("TAB", m.TK_GROUP_TAB)
    print("MERGE", m.TK_MENU_MERGE)
    print("INSIDE", m.TK_INSIDE)
    listed = {x for g in m.TK_GROUPS + m.TK_SIM_GROUPS for x in g[2] if x}
    print("NOT LISTED", [s for s in m.SECTIONS if s not in listed])
elif was == "eval":
    print(eval(sys.argv[2], vars(m)))
