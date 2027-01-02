#!/usr/bin/env python3
"""Bilder der Startseite der Homepage (Besitzer 02.01.2027, Nr. moveeye-17): legt die sieben WebP eines Ordners als Text in
quelle/639zzzh_bilder.py (HP_BILDER) - bauen.py verschiebt sie in die Zusatz-ZIP, MoveEye lädt sie als eigene Dateien unter
Startbilder/hp-<name>-<Prüfsumme>.webp auf den Webspace (Teil 639zzzh).

  python3 werkzeuge/homepage_bilder.py ORDNER      # welt_gamen, welt_testen, kachel_grossvater, kachel_spiele, kachel_moveeye,
                                                   # kachel_sim, kachel_labor, je .webp (Aufnahmen aus dem Simulator und MoveEye,
                                                   # nie Fotos); EXIF / XMP wird abgelehnt
"""
import base64
import io
import os
import sys

ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "quelle", "639zzzh_bilder.py")
NAMEN = {"welt-gamen": 70, "welt-testen": 70, "kachel-grossvater": 35, "kachel-spiele": 35, "kachel-moveeye": 35, "kachel-sim": 35, "kachel-labor": 35}   # höchstens KB
KOPF = '''#@ MoveEye – Teil 639zzzh_bilder: Daten: die Bilder der Startseite der Homepage (Auswahl «Gamen» / «MoveEye testen» und Kacheln), Aufnahmen aus dem Simulator und MoveEye, erzeugt von werkzeuge/homepage_bilder.py. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: HP_BILDER
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/hp_auswahl_test.py, homepage_selftest
#@ Entscheide: Startseite mit Auswahl und aktuellen Bildern (Besitzer 02.01.2027, Nr. moveeye-17)
# name: (width, height, WebP as base64) - read by hp_bild() (639zzzh_homepage); in the data zip, without it the tiles show colours
HP_BILDER = {
'''


def main():
    from PIL import Image
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    t = KOPF
    for n, kb in NAMEN.items():
        with open(os.path.join(sys.argv[1], n.replace("-", "_") + ".webp"), "rb") as f:
            b = f.read()
        im = Image.open(io.BytesIO(b))
        if im.format != "WEBP" or len(b) > kb * 1024 or im.getexif() or b"XMP " in b:
            sys.exit("FEHLER: %s: kein WebP, grösser als %d KB oder mit EXIF / XMP (%d KB)" % (n, kb, len(b) // 1024))
        t += '    "%s": (%d, %d, "%s"),\n' % (n, im.size[0], im.size[1], base64.b64encode(b).decode("ascii"))
        print("%-18s %4d × %-4d %3d KB" % (n, im.size[0], im.size[1], len(b) // 1024))
    with open(ZIEL, "w", encoding="utf-8") as f:
        f.write(t + "}\n")


if __name__ == "__main__":
    main()
