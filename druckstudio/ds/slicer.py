"""Slicen mit dem Kommandozeilen-Programm von Bambu Studio.

Optionen nach der offiziellen Wiki «Command-Line-Usage» (github.com/bambulab/BambuStudio/wiki/Command-Line-Usage, gelesen
13.12.2026): --slice <0 = alle Platten | Nummer>, --export-3mf <Datei>, --outputdir <Ordner>, --arrange <0|1>, --orient,
--load-settings "machine.json;process.json", --load-filaments "a.json;b.json", --uptodate, --debug <0..5>. Einstellungen im
3MF haben die niedrigste Priorität - darum reicht eine vom Besitzer gespeicherte Projekt-Vorlage (X2D), die alle Drucker-,
Prozess- und Filament-Einstellungen (inkl. Düsen- und Filament-Zuordnung) enthält.

Prüfung am Pi (Dezember 2026): mit blossen Systemprofilen gab es für den Doppeldüsen-Drucker Fehler (Filament-/Düsen-Zuordnung, ungültige
T-Befehle). Darum: Vorlage + Modell (Strategie «einsetzen»: das Modell wird in Python in die Vorlage gesetzt) und danach
jeder G-Code geprüft (modell3mf.gcode_pruefen). Das gleichzeitige Laden «vorlage.3mf modell.stl» ist als Strategie
«zusammen» wählbar - im Bambu-Forum wird berichtet, dass es abstürzen kann (forum.bambulab.com, «Add STL/STEP file to a
3MF from the command line?»).
"""
import json
import os
import shlex
import subprocess
import sys
import time


class SlicerFehler(Exception):
    pass


def befehl(exe, eingaben, ausgabe, ordner, anordnen=True, zusatz=""):
    """Befehlszeile (Liste). Ein Pfad auf .py wird mit Python gestartet (nur für Tests mit nachgestelltem Bambu Studio)."""
    if not exe:
        raise SlicerFehler("Pfad zu Bambu Studio fehlt (Einstellungen)")
    vorne = [sys.executable, exe] if exe.lower().endswith(".py") else [exe]
    b = vorne + ["--debug", "2"]
    if anordnen:
        b += ["--arrange", "1"]
    b += ["--slice", "0", "--outputdir", ordner, "--export-3mf", ausgabe]
    if zusatz.strip():
        b += shlex.split(zusatz, posix=not sys.platform.startswith("win"))
    return b + list(eingaben)


def slicen(exe, eingaben, ausgabe, ordner, anordnen=True, zusatz="", zeitlimit=900, log=None):
    """startet Bambu Studio; -> (ausgabe-Datei, Text der Konsole gekürzt). Fehler -> SlicerFehler mit verständlichem Text."""
    if exe and not exe.lower().endswith(".py") and not os.path.isfile(exe):
        raise SlicerFehler("Bambu Studio nicht gefunden: %s" % exe)
    b = befehl(exe, eingaben, ausgabe, ordner, anordnen, zusatz)
    if log:
        log.info("Slicen: %s", " ".join(b))
    kw = {}
    if sys.platform.startswith("win"):
        kw["creationflags"] = 0x08000000                     # CREATE_NO_WINDOW: kein schwarzes Fenster
    t0 = time.time()
    try:
        p = subprocess.run(b, cwd=ordner, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=zeitlimit, **kw)
    except subprocess.TimeoutExpired:
        raise SlicerFehler("Bambu Studio hat nach %d s nicht fertig geslict (Zeitlimit in den Einstellungen)" % zeitlimit)
    except OSError as e:
        raise SlicerFehler("Bambu Studio liess sich nicht starten: %s" % e)
    text = p.stdout.decode("utf-8", "replace")[-6000:]
    res = _resultat(ordner)
    if log:
        log.info("Slicen fertig: Code %s in %.0f s, result.json %s", p.returncode, time.time() - t0, res or "-")
    if res and int(res.get("return_code", 0) or 0) != 0:
        raise SlicerFehler("Bambu Studio meldet Fehler %s: %s" % (res.get("return_code"), res.get("error_string") or "-"))
    if p.returncode != 0:
        raise SlicerFehler("Bambu Studio endete mit Code %s. Letzte Zeilen:\n%s" % (p.returncode, _letzte(text)))
    if not os.path.isfile(ausgabe) or os.path.getsize(ausgabe) < 100:
        raise SlicerFehler("Bambu Studio hat keine Datei erzeugt. Letzte Zeilen:\n%s" % _letzte(text))
    return ausgabe, text


def _resultat(ordner):
    """Bambu Studio schreibt nach dem Slicen «result.json» (return_code, error_string) in den Ausgabe-Ordner"""
    p = os.path.join(ordner, "result.json")
    if os.path.isfile(p):
        try:
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None
    return None


def _letzte(text, n=12):
    return "\n".join(text.strip().splitlines()[-n:])
