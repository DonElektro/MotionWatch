#!/usr/bin/env python3
"""Hilfsskript (Auftrag 2026-12-07_menue-web-2-b): Texte, die alte Orte der Einstellungen nennen, auf die neuen Gruppen
(Menü-Umbau Web, Besitzer 06.12.2026) nachziehen - in allen 5 Sprachen, in ALLEN Teilen gleich (englischer Text = Schlüssel:
Schlüssel, Verwendung und Übersetzung ändern sich zusammen). Ausgenommen: Änderungsliste (Geschichte), bewusst alte Schlüssel.

  python3 auftraege/2026-12-07_menue-web-2-b/orte_nachziehen.py [--schreiben]
"""
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUSNAHMEN = {"000_kopf_aenderungen.py",          # Geschichte
             "639zzzb_klar.py",                  # alter Schlüssel «… Settings › System» bleibt neben dem neuen (Teil 1)
             "639p_ui_gemeinsam.py",             # Notiz zu 3.88 (Geschichte)
             "639v_daten_gehaeuse.py"}           # aus den Gehäuse-Daten gebaut (Quelle simulator3d/inhalte/gehaeuse, eigener Test)
P = r" *[›→] *"
REGELN = [
    # System -> System & Updates
    (r"(Settings" + P + r")System\b(?! *(?:&|and\b))", r"\1System & updates"),
    (r"(Einstellungen" + P + r")System\b(?! *&)", r"\1System & Updates"),
    (r"(Réglages" + P + r")Système\b(?! *et\b)", r"\1Système et mises à jour"),
    (r"(Impostazioni" + P + r")Sistema\b(?! *e\b)", r"\1Sistema e aggiornamenti"),
    (r"(Parameters" + P + r")Sistem\b(?! *ed\b)", r"\1Sistem ed actualisaziuns"),
    # Kameras & Kopf -> Kamera & Kopf
    (r"(Settings" + P + r")Cameras & head\b", r"\1Camera & head"),
    (r"(Einstellungen" + P + r")Kameras & Kopf\b", r"\1Kamera & Kopf"),
    (r"(Réglages" + P + r")Caméras et tête\b", r"\1Caméra et tête"),
    (r"(Impostazioni" + P + r")Telecamere e testa\b", r"\1Camera e testa"),
    (r"(Parameters" + P + r")Cameras e chau\b", r"\1Camera e chau"),
    # Stromversorgung -> Gerät & Akku
    (r"(Settings" + P + r")Power supply\b", r"\1Device & battery"),
    (r"(Einstellungen" + P + r")Stromversorgung\b", r"\1Gerät & Akku"),
    (r"(Réglages" + P + r")Alimentation\b", r"\1Appareil et batterie"),
    (r"(Impostazioni" + P + r")Alimentazione\b", r"\1Dispositivo e batteria"),
    (r"(Parameters" + P + r")Alimentaziun\b", r"\1Apparat ed accu"),
]


def main():
    schreiben = "--schreiben" in sys.argv
    total = 0
    for f in sorted(glob.glob(os.path.join(REPO, "quelle", "*.py"))):
        if os.path.basename(f) in AUSNAHMEN:
            continue
        with open(f, encoding="utf-8") as h:
            alt = h.read()
        neu, n = alt, 0
        for a, b in REGELN:
            neu, k = re.subn(a, b, neu)
            n += k
        if not n:
            continue
        # Warnung: ein neuer Text, den es vorher schon gab (doppelter Schlüssel in einer Tabelle?)
        for m in set(re.findall(r'"([^"\n]*(?:System & updates|Camera & head|Device & battery)[^"\n]*)"', neu)):
            if alt.count('"%s"' % m) and neu.count('"%s"' % m) > alt.count('"%s"' % m):
                print("  WARNUNG doppelt? %s: %s" % (os.path.basename(f), m[:90]))
        total += n
        print("%4d  %s" % (n, os.path.basename(f)))
        if schreiben:
            with open(f, "w", encoding="utf-8") as h:
                h.write(neu)
    print("zusammen %d Stellen%s" % (total, " geschrieben" if schreiben else " (nur angezeigt, --schreiben schreibt)"))


if __name__ == "__main__":
    main()
