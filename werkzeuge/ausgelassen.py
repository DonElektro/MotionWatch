#!/usr/bin/env python3
"""Ausgelassene Teile laut melden (Besitzer 24.12.2026, 22:35): ein Test, der einen Teil überspringt, weil hier etwas fehlt (tkinter,
Browser, Xvfb …), sagt das als LETZTE Zeile – nicht bloss irgendwo vor dem «OK».

    import ausgelassen
    ausgelassen.melden("Pi-Fenster", "tkinter fehlt")     # am Schluss: «AUSGELASSEN: Pi-Fenster (tkinter fehlt) …»

Ändert nie am Ergebnis (grün / rot, Exit-Code). Endet ein Test mit os._exit, vorher ausgelassen.schluss() aufrufen.
gross_start.py sucht die Kennzeile im Protokoll des Vorlaufs. Test: gross_start_test.py."""
import atexit

KENNWORT = "AUSGELASSEN: "
TEILE = []


def melden(teil, grund):
    if (teil, grund) not in TEILE:
        TEILE.append((teil, grund))


def schluss():
    while TEILE:
        print(KENNWORT + "%s (%s) – dieser Teil ist hier NICHT geprüft" % TEILE.pop(0), flush=True)


atexit.register(schluss)
