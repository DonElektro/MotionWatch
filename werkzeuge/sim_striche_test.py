#!/usr/bin/env python3
"""Keine «draw_line» im Simulator. Nachgewiesen (25.12.2026): in der laufenden App fehlten auf dem Simulator-PC (Intel HD 4600, Mesa)
die Striche der runden Knöpfe und des Kompasses, mit draw_polyline sind sie da. Auf einem leeren Bildschirm zeichnet draw_line dort
normal - woran es in der App liegt, ist noch nicht nachgewiesen. Statt dessen, Punkt für Punkt gleich (Breite ab 1):

    draw_polyline(PackedVector2Array([a, b]), farbe, breite, glatt)

  python3 werkzeuge/sim_striche_test.py              # alle Skripte von simulator3d/ (Kommentare zählen nicht)
  python3 werkzeuge/sim_striche_test.py --ordner X   # die Skripte eines anderen Ordners, z. B. eines alten Stands
"""
import argparse
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = re.compile(r'"""|\'\'\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|#[^\n]*')
VERBOTEN = re.compile(r"\b(draw_line)\s*\(")


def funde(quelle):
    """[(Zeile, Name)] – ohne Kommentare und Texte in Anführungszeichen"""
    leer = TEXT.sub(lambda m: m.group(0) if m.group(0) in ('"""', "'''") else " " * len(m.group(0)), quelle)
    return [(leer.count("\n", 0, m.start()) + 1, m.group(1)) for m in VERBOTEN.finditer(leer)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ordner", default=os.path.join(REPO, "simulator3d"))
    a = p.parse_args()
    # der Prüfer selbst: findet den Aufruf, nicht den Kommentar, den Text oder draw_polyline
    assert funde('x\n\tc.draw_line(a, b, col, 2.0)  # y\n') == [(2, "draw_line")]
    assert not funde('# draw_line(a)\nvar t := "draw_line(a)"\ndraw_polyline(PackedVector2Array([a, b]), c, 2.0)\n')
    dateien = sorted(glob.glob(os.path.join(a.ordner, "**", "*.gd"), recursive=True))
    if len(dateien) < 50:
        print("FEHLER: nur %d Skripte in %s gefunden" % (len(dateien), a.ordner))
        return 1
    n = 0
    for f in dateien:
        with open(f, encoding="utf-8") as h:
            for zeile, name in funde(h.read()):
                n += 1
                print("FEHLER: %s:%d %s( – kann auf dem Simulator-PC in der App fehlen, draw_polyline(PackedVector2Array([a, b]), …) nehmen"
                      % (os.path.relpath(f, a.ordner), zeile, name))
    print("%d Skripte, %d × draw_line" % (len(dateien), n))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
