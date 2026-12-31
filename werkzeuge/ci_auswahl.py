#!/usr/bin/env python3
"""CI-Auswahl: welche Teile des CI für einen Stand laufen müssen - und der Torwächter am Schluss.

  python3 werkzeuge/ci_auswahl.py --auswahl               # im CI (Job «Auswahl»): schreibt die Ausgaben für ci.yml
  python3 werkzeuge/ci_auswahl.py --ergebnis              # im CI (Job «Ergebnis»): Tabelle, rot wenn etwas fehlt
  python3 werkzeuge/ci_auswahl.py --gd-pakete            # im CI (Job «Simulator · Pakete»): Godot-Tests in Pakete (CI_THEMEN)
  python3 werkzeuge/ci_auswahl.py --dateien a b c         # lokal: was liefe bei genau diesen geänderten Dateien?
  python3 werkzeuge/ci_auswahl.py --simulieren 20 [REF]   # lokal: die letzten 20 Commits (Standard origin/main), je ein Push
                                                          #   auf einen Arbeitszweig - Wanduhr vorher / nachher (geschätzt)
  python3 werkzeuge/ci_auswahl.py --integration 10        # lokal: die letzten 10 Stände von main, als wären sie auf integration
                                                          #   geprüft worden - Wanduhr vorher / nachher (geschätzt)
  python3 werkzeuge/ci_auswahl.py --selbsttest            # die Regeln an festen Beispielen
  Auf GitHub von Hand (Run workflow, nicht auf main): Feld «probe» = Dateien -> der Lauf tut so, als wären nur sie geändert.

Auswahl nach THEMA (Besitzer 06.12.2026, «CI-Lauf auf einem Arbeitszweig 15-25 Min. statt ~50»): jede geänderte Datei gehört
zu Themen (THEMA_QUELLE für quelle/, THEMA_PFAD für alles andere, die Tests selbst über ihre Zeile in ci_tests.txt bzw.
THEMA_GD); es laufen nur die Tests, deren Themen (Spalte 4 von ci_tests.txt) betroffen sind - dazu IMMER die Grundprüfungen
(Gruppen basis / basis-2, sim_texte). Grundsatz bleibt: im Zweifel laufen lassen.

  main (Nachtlauf, von Hand, Push eines ungeprüften Stands) -> immer ALLES, nichts wird übersprungen (der Torwächter prüft das)
  main, Push nach einer Veröffentlichung (Besitzer 13.12.2026: «Nach Veröffentlichung auf main nur Grundprüfungen + Signatur»):
    · Signier-Commit von release.py (genau ein Elternteil, die Dateiliste des Commits enthält NUR versions.json /
      simulator3d/version.json, nur geändert) UND sein Inhalts-Commit hat ein grünes CI -> Grundprüfungen + Job «Signatur»
      (Selbsttest MIT Signaturen); dasselbe Erkennen wie release.py / release_pruefen.py (SIGNIER_DATEIEN)
    · derselbe Commit war schon grün (Push oder von Hand, anderer Zweig; z. B. der Inhalt von Sim / Gehäuse / Werkzeugen, den
      release.py vor dem Signieren nach main schiebt) -> nur die Grundprüfungen
    Alles andere auf main -> ALLES. Die Nacht prüft weiter jede Nacht ALLES.
  integration, real-integrator-mw -> immer ALLES (Release-Zweige)
  von Hand mit «alles» (Haken)    -> alles (von Hand ohne Haken = nach diesen Regeln)
  «[voll]» in der Commit-Nachricht-> alles (jeder Zweig) - ausser bei einem reinen Simulator-Stand (Besitzer 23.12.2026): nur neue
                                     Simulator-Dateien, nichts von MoveEye / Gehäuse -> nach Thema, mit lautem Hinweis; wer es
                                     trotzdem ganz will: von Hand mit «alles» (ci_status.sh <zweig> --start --voll)
  zweites volles CI einer MoveEye-Version, nur der veröffentlichte Simulator ist dazugekommen -> Art «kurz» (ci_kurz.py; Schalter dort)
  Änderung an den CI-Dateien      -> alles
  eine Datei ohne sichere Zuordnung zu einem Thema -> alles
  Kern-Teile von quelle/ (KERN_QUELLE, z. B. 010 020 410 450 500 550 640 - von vielen Teilen gebraucht) -> alles
  gebaute Datei, moveeye_daten_*.zip, LANDKARTE.md, quelle/THEMEN.md, Ergebnisse / Notizen -> allein nichts (ändern sich bei jeder quelle-Änderung mit)
  derselbe Commit läuft schon auf main -> nur die Grundprüfungen (der Lauf auf main prüft alles)

Daraus: Web-Gruppen (nur die mit mindestens einem Test der Themen; in der Gruppe überspringt ci_lauf.py die anderen Tests mit
«übersprungen, weil …»), Spiele-Gruppen (Thema spiele), Godot-Tests in Paketen von ~10 Min. (THEMA_GD: Bewegung, Gehäuse,
sonst Simulator; die langen zuerst), «Simulator · läuft» (Thema simulator), HP-Update (hp), USB-Installer (usb), Pi-Dienst
(pidienst). Verglichen wird der ganze Zweig mit main (nicht nur der letzte Push). Kann der Vergleich nicht gemacht werden
(GitHub antwortet nicht, über 250 Dateien), läuft alles.
"""
import argparse
import fnmatch
import glob
import json
import math
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ci_lauf  # noqa: E402  (groups and test list - one source for both)

SPIELE = ["spiele-1", "spiele-2", "spiele-3"]
NICHT_WEB = ci_lauf.IMMER + SPIELE + ["simlive", "pidienst", "hand"]
WEB = [g for g in ci_lauf.GRUPPEN if g not in NICHT_WEB]     # groups of werkzeuge/ci_tests.txt with a browser, one job each
EINHEITEN = ["web", "spiele", "sim", "simlive", "hp", "usb", "pidienst"]   # what can be skipped (the basic checks never)
NAME = {"web": "Web-Gruppen (%s)" % ", ".join(WEB), "spiele": "Spiele-Tests (%s)" % ", ".join(SPIELE),
        "sim": "Simulator · Godot-Tests (in Paketen)", "simlive": "Simulator · läuft (SmallTV, Hospiz live)", "hp": "HP-Update",
        "usb": "USB-Installer", "pidienst": "Pi-Dienst (echtes systemd, Bookworm-Pakete)"}
IMMER_ALLES_ZWEIGE = ["refs/heads/main", "refs/heads/integration", "refs/heads/real-integrator-mw"]
# what signing writes (bauen.py --signieren / --nur-signieren, versionen.py --anhang-json) - the same list as release.py
# SIGNIER_DATEIEN and release_pruefen.py SIGNIER_DATEIEN (the self-test checks that they agree)
SIGNIER_DATEIEN = ("versions.json", "simulator3d/version.json")
# kinds of a run (output «art» of the job «Auswahl», line «Art: **…**» in its summary - release.py reads it):
#   voll = everything · thema = by theme (+ basic checks) · signier = signing commit on main (basic checks + signature)
#   geprueft = same commit already green elsewhere (basic checks) · doppelt = same commit runs on main (basic checks)
#   probe = by hand «as if only these files had changed» (never counts for a release)
#   vorlauf = only the tests betroffen.py names, push on vor-* (own workflow «Vorlauf» = vorlauf.yml: never counts for a release)
#   kurz = second big check of a MoveEye version when only the published simulator came in since the green full run (ci_kurz.py)
ARTEN = ("voll", "thema", "signier", "geprueft", "doppelt", "probe", "vorlauf", "kurz")
MAIN_KURZ = ("signier", "geprueft")                         # reduced runs on main after a release

# ---- path classes (fnmatch, «*» also crosses «/») -----------------------------------------------------------------------
CI_DATEIEN = [".github/workflows/ci.yml", "werkzeuge/ci_*"]
# alone they trigger nothing (the built file, its data and the map change with every change in quelle/)
NICHTS = ["webcam_bewegung_*.py", "moveeye_daten_*.zip", "LANDKARTE.md", "quelle/THEMEN.md", "pruefstand/VERLAUF.md", "pruefstand/ergebnisse/*",
          "feedback/*", "eingang/*", "auftraege/*", "CLAUDE_PI.md", "ki_training/*", "README.md",
          ".github/workflows/*"]                             # other workflows (ci.yml is caught before)
# Pi-Dienst (MoveEye unter echtem systemd wie auf dem Pi): parts for start, settings file, autostart / service, self-healing
# restarts, update, power, web server, run guard -> theme «pidienst» too
PIDIENST_QUELLE = r"(010|012|040|140|145|380|390|397|400|420|550|578|640)_"

# ---- themes of quelle/ (Besitzer 06.12.2026) ---------------------------------------------------------------------------
# KERN = everything: used by very many parts (LANDKARTE «genutzt von» >= ~20) or the frame of the program
KERN_QUELLE = r"(010|012|020|030|040|050|060|070|072|090|110|120|130|135|141|180|250|285|290|300|340|390|410|415|420|450|500|510|550|552|570|578|639i|640)_"
# a part = its name words (after the number); every known word adds its themes; no known word = everything.
# Every part of quelle/ also has the theme «programm» (Rauchtest, deutsche Lücken).
THEMA_WORT = {
    "web": "uebersetzungen anleitung ergaenzungen guide guide2 menu struktur mehr stil favoriten erststart neuigkeiten deutsch "
           "luecken klar bedienleiste ui abgleich angleichen angl schalter meine design logo schriftzug hauptseite werkzeugseite "
           "animation hilfe neu links info web seite seiten symbole app makeover fehler sprache trailer",
    "fenster": "fenster reiter tk",
    "erkennung": "erkennung kamera kameras kamerawahl live live2 zonen waermebild glutwaechter weit weitwinkel ki personen "
                 "tierarten modell nebel daemmerung entfernung gehtest verfolgung parcours groessen fehlperson feste kriechende "
                 "lupe untersuchen bestimmen bildkopf objekte zeitfenster platz platzein blickwinkel referenz scan panorama "
                 "gesichter verpixeln ruhebild wache waechter fehlalarm nacht videoquellen ansicht ansichten drehen doppelt "
                 "sauber zoom assistent falearn training kisicher person entdecken zielen abschrecken sichtungen markier",
    "hardware": "akku sparen servo servos planer diagnose teach punkte licht led rgb lade netz netzautomatik netzcheck wlan "
                "zweites hotspot bevorzugen x1206 transportmodus i2c adressen relais wetter tracker apple home mikrofon schlaf "
                "wecken ausschalten statusbox status hardware sensoren sms solar gps sturm controller pad2 padmap padview "
                "bluetooth klatschen uhr tv mqtt usb geraete",
    "push": "push pushes meldungen nachrichten alarm",
    "medien": "aufnahme aufnahmen 8gb zeitraffer taeglich radio audio ton mehrton stimme piper vorlesen wecker videos holen "
              "lautsprecher zeitleiste verlauf wochenbericht pdf bericht speicherkarte",
    "wandern": "wandern gopro hero8 ble highlights zusatzkameras",
    "rechte": "benutzer users zugang rechte pin ueberall schutz qr codes sicher sicher3 anmelden verschluesselt schluessel "
              "dateimanager passwort markier",
    "funk": "morse funk stego",
    "karte": "karte karten offline touren orte ort eigene osm wildcamp bergtal ch",
    "rucksack": "rucksack digitaler almanach plus packlisten datentausch io",
    "homepage": "homepage produktbilder startbilder produktseite host labor feedback hp selbst",
    "blinki": "blinki claude chat namen wissen plaudern steuern cloud kosten modelle regeln gesicht fuehrer internet vorschau "
              "kihilfe einrichten sprache",
    "pi-claude": "entwickler kopie dev testversion pi",
    "gehaeuse": "gehaeuse bau3d v6 beta druck lage einzelteil fertig kaufen varianten sw werkstatt unterlagen",
    "update": "updates nachladen zusatzdaten werkseinstellungen stand autostart selbstheilung start",
    "simulator": "sim simulator simulator3d simwerte simzentrale simsperre simstopp simdopp simkompakt nopisim smalltv smalltv2 "
                 "wechsel schnittstelle linse rechnet drei intern ei horror nachspielen uebungen echt stoerungen tagebuch link "
                 "python trailer",
    "spiele": "spiel spiel2 spielA spielB spiele spielecke spieltest spielbereich game fotaq iostest fertigspiele schach gipfeltreffen spurlos ordnen "
              "online vergleich",
}
WORT_THEMEN = {}
for _th, _w in THEMA_WORT.items():
    for _x in _w.split():
        WORT_THEMEN.setdefault(_x, set()).add(_th)
# exceptions by part name (number prefix + first word is enough): themes instead of the word rule
THEMA_TEIL = {
    "000_kopf_aenderungen": {"programm"},                    # head + list of changes: text only, changes with every release
}

# ---- themes of everything else (fnmatch, first match wins) ---------------------------------------------------------------
THEMA_PFAD = [
    ("quelle/LIESMICH.md", set()),                           # list of the parts (landkarte_test in basis)
    ("CLAUDE.md", set()),                                    # read by bauen.py / Grundprüfungen only
    ("werkzeuge/stand.py", set()),                           # only measures times, own self-test in basis
    ("werkzeuge/betroffen.py", set()),                       # only chooses tests, own self-test in basis
    ("docs/regeln/*", set()),                                # the details of CLAUDE.md (text only)
    ("games/*", {"spiele"}),
    ("werkzeuge/fotaq*", {"spiele"}), ("werkzeuge/fertigspiele*", {"spiele"}), ("werkzeuge/spiel_einbauen.py", {"spiele"}),
    ("werkzeuge/usb_installer/*", {"usb"}),
    ("werkzeuge/pi_dienst_test.py", {"pidienst"}), ("werkzeuge/pakete_bookworm.txt", {"pidienst"}),
    ("hp", {"hp"}), ("werkzeuge/test_runner/*", {"hp"}), ("werkzeuge/linux_paket.sh", {"hp", "simulator"}), ("werkzeuge/erkennungstest/*", {"hp"}),
    ("simulator3d/beilagen_linux/*", {"hp", "simulator"}),
    ("werkzeuge/windows_paket.sh", {"simulator"}), ("simulator3d/beilagen/ps5_bruecke/*", {"simulator"}), ("simulator3d/beilagen/spacemouse/*", {"simulator"}),   # PS5-Brücke (Sim 3.109.0)
    ("simulator3d/inhalte/gehaeuse/*", {"gehaeuse"}),         # Gehäuse-JSON: only the workshop tests, never the movement tests
    ("hardware/*", {"gehaeuse"}),
    ("werkzeuge/werkstatt*", {"gehaeuse"}), ("werkzeuge/gehaeuse*", {"gehaeuse"}), ("werkzeuge/bausatz*", {"gehaeuse"}),
    ("simulator3d/scripts/*", {"simulator", "sim-bewegung"}),
    ("simulator3d/*.tscn", {"simulator", "sim-bewegung"}),     # the scenes
    ("simulator3d/project.godot", {"simulator", "sim-bewegung"}),
    ("simulator3d/modelle/*", {"simulator", "sim-bewegung"}),  # models of the robot / figures (movement tests use them)
    ("simulator3d/pakete/*", {"simulator", "update"}), ("simulator3d/version.json", {"simulator", "update"}),
    ("simulator3d/*", {"simulator"}),                         # sounds, textures, shaders, texts, contents …
    ("werkzeuge/karten/*", {"karte"}), ("werkzeuge/osm_pakete/*", {"karte"}), ("werkzeuge/markier_karte/*", {"rechte", "erkennung"}),
    ("druckstudio/*", {"druckstudio"}),                      # DruckStudio (eigenständig, nicht MoveEye): nur sein Test in basis-2
    ("funk/*", {"funk"}),
    ("flipper/*", {"funk"}), ("werkzeuge/flipper_*", {"funk"}),   # Flipper-App MoveEye (Fernbedienung über Bluetooth)
    ("docs/*.md", {"rucksack"}),                              # rucksack_test reads README / Anleitung / docs/*.md
    ("Anleitung.html", {"web", "rucksack"}),
]
# Godot tests (werkzeuge/<name>.gd, «parse» = main scene loads): theme by name, first match wins, otherwise «simulator»
THEMA_GD = [
    ("gamen_geschichten*", {"sim-bewegung", "simulator"}),    # Maggie, Hospiz, Spiel am PC (Nr. sim-62)
    ("roboter*", {"sim-bewegung"}), ("expedition*", {"sim-bewegung"}), ("kit_*", {"sim-bewegung"}), ("frei_erkunden*", {"sim-bewegung"}),
    ("person_tempo*", {"sim-bewegung"}),
    ("gamen_erkunden*", {"sim-bewegung", "simulator"}),       # Frei erkunden und die Kapitel (Nr. sim-62)
    ("werkstatt_*", {"gehaeuse", "simulator"}),               # workshop scenes: Gehäuse files AND the simulator scripts
]


def passt(pfad, muster):
    return any(fnmatch.fnmatchcase(pfad, m) for m in muster)


def themen_quelle(pfad):
    """themes of a part of quelle/ (set) or None = everything"""
    name = os.path.basename(pfad)
    if not name.endswith(".py"):
        return None
    name = name[:-3]
    if re.match(KERN_QUELLE, name):
        return None
    if name in THEMA_TEIL:
        return set(THEMA_TEIL[name])
    th = set()
    for w in name.split("_")[1:]:
        th |= WORT_THEMEN.get(w, set())
    if not th:
        return None                                          # no known word: no safe assignment
    th.add("programm")
    if re.match(PIDIENST_QUELLE, name):
        th.add("pidienst")
    return th


_TESTS = None


def tests_liste():
    global _TESTS
    if _TESTS is None:
        _TESTS = ci_lauf.lesen()
    return _TESTS


def themen_test(pfad):
    """themes of the lines of ci_tests.txt that run this file (None = it is in no line). Always with «werkzeuge/» in front:
    «fenster_test.py» must not hit «morse_fenster_test.py»."""
    th, da = set(), False
    for t in tests_liste():
        if re.search(r"(?<![\w/])%s(?![\w.])" % re.escape(pfad), t["befehl"]):
            da = True
            th |= set(t["themen"]) - {"basis"}
    return th if da else None


def thema_gd(name):
    for m, th in THEMA_GD:
        if fnmatch.fnmatchcase(name, m):
            return set(th)
    return {"simulator"}


def themen_datei(pfad):
    """themes of one changed file: set (maybe empty = nothing extra) or None = no safe assignment -> everything"""
    if passt(pfad, NICHTS):
        return set()
    if pfad.startswith("quelle/") and pfad.count("/") == 1 and pfad.endswith(".py"):
        return themen_quelle(pfad)
    for m, th in THEMA_PFAD:
        if fnmatch.fnmatchcase(pfad, m):
            return set(th)
    m = re.fullmatch(r"werkzeuge/(\w+_test)\.gd", pfad)
    if m:
        return thema_gd(m.group(1))
    if re.fullmatch(r"werkzeuge/\w+_test\.py", pfad):          # a test: the themes of its line(s) - other tools (bauen.py …)
        return themen_test(pfad)                             # can change everything: only via THEMA_PFAD, else everything
    return None


def gd_tests():
    """names of the Godot tests (werkzeuge/*_test.gd) and «parse»"""
    return ["parse"] + sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HIER, "*_test.gd")))


# ---- the old rules (before 06.12.2026) - only for the comparison «vorher» in --simulieren / --integration ----------------
USB = ["werkzeuge/usb_installer/*"]
SPIELE_REIN = ["games/*", "werkzeuge/spiele_test.py", "werkzeuge/spiele_ordnen_test.py", "werkzeuge/spiel_einbauen.py",
               "werkzeuge/schach_fern_test.py", "werkzeuge/gipfeltreffen_fern_test.py", "werkzeuge/spurlos_fern_test.py", "werkzeuge/fertigspiele*", ".github/workflows/fertigspiele.yml",
               ".github/workflows/fotaq.yml", "werkzeuge/fotaq*"]
PIDIENST_REIN = ["werkzeuge/pi_dienst_test.py", "werkzeuge/pakete_bookworm.txt"]
SPIELE_QUELLE = [r"quelle/(32\d|33\d|34[0-3])[a-z]*_", r"quelle/639zz[ghnor]_", r"quelle/[^/]*(spiele|fertigspiele|fotaq|schach|gipfeltreffen|spurlos|wasnun)[^/]*$"]
NICHTS_ALT = ["pruefstand/VERLAUF.md", "pruefstand/ergebnisse/*", "feedback/*", "eingang/*", "auftraege/*", "CLAUDE_PI.md",
              "ki_training/*", "README.md", ".github/workflows/*"]


def klasse(pfad):
    if passt(pfad, CI_DATEIEN):
        return "ci"
    if passt(pfad, SPIELE_REIN):
        return "spiele_rein"
    if passt(pfad, PIDIENST_REIN):
        return "pidienst_rein"
    if any(re.match(m, pfad) for m in SPIELE_QUELLE):
        return "spiele_quelle"
    if passt(pfad, USB):
        return "usb"
    if passt(pfad, NICHTS_ALT):
        return "nichts"
    return "sonst"


def entscheiden_alt(ref, dateien):
    """the rules before 06.12.2026 (units web / spiele / sim / hp / usb / pidienst; sim = Godot + Simulator läuft) - for the
    comparison only. main = everything; integration was compared with main like a work branch."""
    if ref == "refs/heads/main" or dateien is None:
        return {e: True for e in EINHEITEN}
    kl = {klasse(d) for d in dateien}
    if "ci" in kl:
        return {e: True for e in EINHEITEN}
    sonst = "sonst" in kl or "spiele_quelle" in kl
    pid = "pidienst_rein" in kl or any(re.match("quelle/" + PIDIENST_QUELLE, d) for d in dateien)
    return {"web": sonst, "sim": sonst, "simlive": sonst, "hp": sonst, "spiele": "spiele_rein" in kl or "spiele_quelle" in kl,
            "usb": "usb" in kl, "pidienst": pid}


VOLL = "[voll]"                                              # in the commit message: everything, on any branch


NUR = None                                                   # pre-run (art «vorlauf»): only these lines of ci_tests.txt


def gruppe_tests(gruppe, themen):
    """tests of a group of ci_tests.txt that run with these themes (None = all); in a pre-run exactly the lines in NUR"""
    if NUR is not None:
        return [t for t in tests_liste() if t["gruppe"] == gruppe and t["zeile"] in NUR]
    return [t for t in tests_liste() if t["gruppe"] == gruppe and (themen is None or set(t["themen"]) & themen)]


def alles_ergebnis(kurz):
    e = einheiten(None, kurz, {})
    e["art"] = "voll"
    return e


def main_kurz_ergebnis(art, grund):
    """main after a release (MAIN_KURZ): only the basic checks (+ job «Signatur» for a signing commit)"""
    g = "%s – auf main nach einer Veröffentlichung nur die Grundprüfungen%s (Besitzer 13.12.2026); ALLES prüft der Nachtlauf" \
        % (grund, " + Signatur" if art == "signier" else "")
    e = einheiten(set(), {"signier": "Signier-Commit (main)", "geprueft": "schon grün geprüfter Commit (main)"}[art],
                  {x: g for x in EINHEITEN})
    e["grund"] = {x: g for x in EINHEITEN}
    e["art"] = art
    return e


def einheiten(themen, kurz, grund_basis):
    """themes (None = all) -> the full decision {"themen", "laeuft", "grund", "kurz", "gruppen", "weg_gruppen", "pakete"}"""
    gruppen = [g for g in WEB + SPIELE if gruppe_tests(g, themen)]
    weg = [g for g in WEB + SPIELE if g not in gruppen]
    pakete = gd_pakete(themen)
    t = themen
    laeuft = {"web": any(g in WEB for g in gruppen), "spiele": any(g in SPIELE for g in gruppen), "sim": bool(pakete),
              "simlive": t is None or "simulator" in t, "hp": t is None or "hp" in t, "usb": t is None or "usb" in t,
              "pidienst": t is None or "pidienst" in t}
    th = "keine" if not themen else ", ".join(sorted(themen))
    nach = " – läuft im Nachtlauf, auf integration und auf main (ausser nach einer Veröffentlichung) immer; ganz: «%s» in der " \
        "Commit-Nachricht" % VOLL
    fest = {"web": "kein Web-Test eines der betroffenen Themen hat (%s)" % th,
            "spiele": "Thema «spiele» nicht betroffen (games/, Spiele-Teile in quelle/, Spiele-Tests)",
            "sim": "kein Godot-Test eines der betroffenen Themen hat (%s)" % th,
            "simlive": "Thema «simulator» nicht betroffen",
            "hp": "Thema «hp» nicht betroffen (hp, werkzeuge/test_runner/, simulator3d/beilagen_linux/ …)",
            "usb": "werkzeuge/usb_installer/ nicht geändert",
            "pidienst": "weder Start, Update, Web-Server noch Dienst geändert (quelle/%s, werkzeuge/pi_dienst_test.py)"
                        % " ".join(PIDIENST_QUELLE.strip("()_").split("|"))}
    grund = {e: grund_basis.get(e, fest[e]) + nach for e in EINHEITEN if not laeuft[e]}
    return {"themen": themen, "laeuft": laeuft, "grund": grund, "kurz": kurz, "gruppen": gruppen, "weg_gruppen": weg, "pakete": pakete,
            "art": "thema"}


def entscheidung_nur(zeilen, gd, art, kurz, grund, hp=False, usb=False):
    """a decision with exactly these tests: zeilen = lines of ci_tests.txt, gd = Godot tests (pre-run «vorlauf», second check «kurz»)"""
    zeilen = set(zeilen)
    da = {t["gruppe"] for t in tests_liste() if t["zeile"] in zeilen}
    gruppen = [g for g in WEB + SPIELE if g in da]
    laeuft = {"web": any(g in WEB for g in gruppen), "spiele": any(g in SPIELE for g in gruppen), "sim": bool(gd),
              "simlive": "simlive" in da, "hp": hp, "usb": usb, "pidienst": "pidienst" in da}
    return {"themen": set(), "laeuft": laeuft, "grund": {e: grund for e in EINHEITEN if not laeuft[e]}, "kurz": kurz, "gruppen": gruppen,
            "weg_gruppen": [], "pakete": gd_pakete(None, gd) if gd else [], "art": art, "nur": sorted(zeilen),
            "basis": bool(da & set(ci_lauf.IMMER))}


def sim_werkzeug(pfad, dateien):
    """a tool of the simulator (werkzeuge/koepfe_paket.py …): no other file in werkzeuge/ names it, except files of the same change"""
    if not re.fullmatch(r"werkzeuge/[\w.-]+", pfad) or passt(pfad, CI_DATEIEN):
        return False
    name = os.path.basename(pfad)
    r = re.compile(r"(?<![\w-])(?:%s|%s)(?![\w-])" % (re.escape(name), re.escape(name.rsplit(".", 1)[0])))
    for n in os.listdir(HIER):
        p = os.path.join(HIER, n)
        if "werkzeuge/" + n in dateien or not os.path.isfile(p) or n.endswith((".json", ".zip", ".png")):
            continue
        with open(p, encoding="utf-8", errors="replace") as f:
            if r.search(f.read()):
                return False
    return True


def reiner_sim_stand(dateien):
    """only the simulator changed against main (Regel 5: by theme is enough): its scripts / scenes / data, nothing of MoveEye, its
    built files or the case, and no CI file"""
    if not dateien or not any(d.startswith("simulator3d/") for d in dateien):
        return False
    return not any((d.startswith(("quelle/", "hardware/", "games/")) and d != "quelle/THEMEN.md") or passt(d, CI_DATEIEN) or "/" not in d and
                   d not in ("LANDKARTE.md", "versions.json", "CLAUDE.md", "README.md") for d in dateien)


def entscheiden(ref, ereignis="push", alles=False, dateien=None, doppelt="", nachricht="", main_art="", main_grund=""):
    """-> {"themen": set|None, "laeuft": {einheit: bool}, "grund": {einheit: text}, "kurz": text, "gruppen": [..], "pakete": [..],
    "art": one of ARTEN}. dateien None = unknown (then everything runs); doppelt = address of the run of the same commit on main;
    nachricht = commit message of the tested commit («[voll]» = everything); main_art = «signier» / «geprueft» (found by
    main_pruefen() from the file list of the commit and the green CI of the content) - only for a push on main"""
    if ref == "refs/heads/main":
        # («[voll]» in the message does not count here: the very same content was already tested - fully, if «[voll]» was there)
        if ereignis == "push" and main_art in MAIN_KURZ:
            return main_kurz_ergebnis(main_art, main_grund or main_art)
        return alles_ergebnis("main: alles" + (" (Nachtlauf)" if ereignis == "schedule" else
                                               " (von Hand)" if ereignis == "workflow_dispatch" else ""))
    if ereignis == "workflow_dispatch" and alles:
        return alles_ergebnis("von Hand mit «alles»")
    sim_rein = ref not in IMMER_ALLES_ZWEIGE and reiner_sim_stand(dateien)
    voll_hinweis = ""
    if VOLL in (nachricht or "").lower():
        if sim_rein and not doppelt:
            voll_hinweis = "«%s» wirkt hier nicht: reiner Simulator-Stand, die Prüfung nach Thema genügt (Regel 5). Trotzdem alles: " \
                "werkzeuge/ci_status.sh <zweig> --start --voll" % VOLL
        else:
            return alles_ergebnis("«%s» in der Commit-Nachricht: alles" % VOLL)
    if doppelt:
        g = "derselbe Commit läuft vollständig auf main (%s)" % doppelt
        e = einheiten(set(), "gleicher Commit wie main", {x: g for x in EINHEITEN})
        e["grund"] = {x: g for x in EINHEITEN}
        e["art"] = "doppelt"
        return e
    if ref in IMMER_ALLES_ZWEIGE:
        return alles_ergebnis("%s: immer alles (Release-Zweig)" % ref.replace("refs/heads/", ""))
    if dateien is None:
        return alles_ergebnis("Vergleich mit main nicht möglich: alles")
    ci = [d for d in dateien if passt(d, CI_DATEIEN)]
    if ci:
        return alles_ergebnis("CI-Dateien geändert (%s): alles" % ", ".join(ci[:3]))
    themen, unklar, nichts = set(), [], []
    for d in dateien:
        th = themen_datei(d)
        if sim_rein and (th is None and sim_werkzeug(d, dateien) or d == "versions.json"):
            th = {"simulator", "update"} if d == "versions.json" else {"simulator"}
        if th is None:
            unklar.append(d)
        elif not th:
            nichts.append(d)
        themen |= th or set()
    n = len(dateien)
    if unklar:
        return alles_ergebnis("%d Dateien gegenüber main, ohne sichere Zuordnung zu einem Thema: %s%s – alles"
                              % (n, ", ".join(unklar[:3]), " …" if len(unklar) > 3 else ""))
    if not dateien:
        gb = "keine Datei gegenüber main geändert"
    elif not themen:
        gb = "nur Dateien ohne eigenes Thema geändert (%s%s)" % (", ".join(nichts[:3]), " …" if len(nichts) > 3 else "")
    else:
        gb = None
    kurz = ("%d Dateien gegenüber main, Themen: %s" % (n, ", ".join(sorted(themen)) or "keine")) if dateien else "keine Änderung gegenüber main"
    e = einheiten(themen, kurz, {x: gb for x in EINHEITEN} if gb else {})
    e["hinweis"] = voll_hinweis
    return e


# ---- GitHub ------------------------------------------------------------------------------------------------------------
def api(pfad):
    req = urllib.request.Request("https://api.github.com/repos/%s/%s" % (os.environ["GITHUB_REPOSITORY"], pfad),
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "moveeye-ci"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def api_mehrmals(pfad, mal=3):
    import time
    for i in range(mal):
        try:
            return api(pfad)
        except Exception as e:
            print("GitHub antwortet nicht (%s): %s" % (pfad.split("?")[0], str(e)[:120]))
            time.sleep(3 * (i + 1))
    return None


def geaendert_github(sha):
    """(files changed between main and this commit, True when the commit is already in main) - (None, False) = unknown"""
    d = api_mehrmals("compare/main...%s?per_page=1" % sha)
    if not isinstance(d, dict) or "files" not in d:
        return None, False
    if d.get("status") in ("identical", "behind"):
        return [], True
    files = d.get("files") or []
    if len(files) >= 250:                                    # the answer is cut at 300 files: do not trust a long list
        return None, False
    out = []
    for f in files:
        out.append(f["filename"])
        if f.get("previous_filename"):
            out.append(f["previous_filename"])
    return out, False


def lauf_auf_main(sha):
    """address of a CI run of exactly this commit on main that is running or green ("" = none)"""
    d = api_mehrmals("actions/workflows/ci.yml/runs?branch=main&head_sha=%s&per_page=20" % sha, mal=2)
    for r in (d or {}).get("workflow_runs", []):
        if str(r.get("id")) != os.environ.get("GITHUB_RUN_ID") and r.get("head_sha") == sha and \
                (r.get("status") != "completed" or r.get("conclusion") == "success"):
            return r.get("html_url") or ""
    return ""


def ist_signier_commit(commit):
    """commit = answer of GET repos/…/commits/<sha> -> sha of the content commit (its only parent) when this is a signing commit of
    release.py, else "". Decided by the FILE LIST of the commit (not by its message): exactly one parent, at least one file, every
    file in SIGNIER_DATEIEN and only «modified» (nothing added, removed, renamed). A list GitHub may have cut (>= 300) never counts."""
    if not isinstance(commit, dict):
        return ""
    eltern = commit.get("parents") or []
    files = commit.get("files")
    if len(eltern) != 1 or not isinstance(files, list) or not files or len(files) >= 300:
        return ""
    for f in files:
        if not isinstance(f, dict) or f.get("filename") not in SIGNIER_DATEIEN or f.get("status") != "modified" \
                or f.get("previous_filename"):
            return ""
    return str((eltern[0] or {}).get("sha") or "")


def gruener_lauf(runs, sha, ohne_id=""):
    """runs = workflow_runs of ci.yml -> the address of a finished green run of exactly this commit ("" = none). Counts: event push
    or workflow_dispatch (a run by hand «nach den Regeln» / «alles»), not this run itself."""
    for r in runs or []:
        if r.get("head_sha") == sha and r.get("status") == "completed" and r.get("conclusion") == "success" \
                and r.get("event") in ("push", "workflow_dispatch") and str(r.get("id")) != str(ohne_id):
            return r.get("html_url") or "#%s" % r.get("id")
    return ""


def main_pruefen(sha):
    """push on main: («signier» | «geprueft» | "", reason). "" = not shown to be tested -> everything. Never fails: trouble
    with GitHub = everything."""
    eigen = os.environ.get("GITHUB_RUN_ID", "")
    c = api_mehrmals("commits/%s" % sha, mal=2)
    inhalt = ist_signier_commit(c)
    if inhalt:
        d = api_mehrmals("actions/workflows/ci.yml/runs?head_sha=%s&status=success&per_page=30" % inhalt, mal=2)
        url = gruener_lauf((d or {}).get("workflow_runs"), inhalt, eigen)
        if url:
            return "signier", "Signier-Commit (nur %s geändert) auf dem Inhalts-Commit %s, dessen CI grün war (%s)" % (
                " / ".join(f["filename"] for f in c["files"]), inhalt[:10], url)
        print("Signier-Commit, aber kein grünes CI des Inhalts-Commits %s gefunden - alles" % inhalt[:10])
        return "", ""
    d = api_mehrmals("actions/workflows/ci.yml/runs?head_sha=%s&status=success&per_page=30" % sha, mal=2)
    url = gruener_lauf((d or {}).get("workflow_runs"), sha, eigen)
    if url:
        return "geprueft", "derselbe Commit war schon grün (%s)" % url
    return "", ""


def themen_text(themen):
    """for CI_THEMEN / --themen of ci_lauf.py: «alle» or a comma list («keine» = no theme)"""
    return "alle" if themen is None else (",".join(sorted(themen)) or "keine")


def ausgeben(e):
    global NUR
    NUR = set(e["nur"]) if e.get("nur") is not None else None
    try:
        return _ausgeben(e)
    finally:
        NUR = None


def _ausgeben(e):
    l = e["laeuft"]
    gruppen = e["gruppen"]
    # (web groups longest first: GitHub starts the jobs of a matrix in this order)
    gruppen = sorted(gruppen, key=lambda g: -gruppe_minuten(g, e["themen"]))
    bund = web_jobs(gruppen, e["themen"])
    aus = {"web": "true" if gruppen else "false", "gruppen": json.dumps(gruppen or ["keine"]), "themen": themen_text(e["themen"]),
           "web_jobs": json.dumps(bund or ["keine"], ensure_ascii=False),
           "sim": str(l["sim"]).lower(), "pakete": json.dumps(e["pakete"], separators=(",", ":")),
           "simlive": str(l["simlive"]).lower(), "hp": str(l["hp"]).lower(), "usb": str(l["usb"]).lower(),
           "pidienst": str(l["pidienst"]).lower(), "laeuft": json.dumps(l), "grund": json.dumps(e["grund"], ensure_ascii=False),
           "nur": ",".join(str(z) for z in e.get("nur") or []), "gd_nur": " ".join(p["tests"] for p in e["pakete"]) if e.get("nur") is not None else "",
           "basis": str(bool(e.get("basis", True))).lower(),
           "art": e.get("art", "thema"), "signatur": str(e.get("art") == "signier").lower(),
           "export": str(e.get("art") not in MAIN_KURZ).lower()}      # (export: ci.yml decides where; never on a reduced main run)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            for k, v in aus.items():
                f.write("%s=%s\n" % (k, v))
    zeilen = ["| Teil | läuft | |", "|---|---|---|",
              "| Grundprüfungen (basis, basis-2: Bau, Selbsttest, Update, Versionen; Simulator-Texte) | ✅ ja | immer |"]
    if e.get("art") == "vorlauf":
        zeilen[-1] = "| Grundprüfungen | %s | nur die betroffenen: %d Tests |" % (
            "✅ ja" if e.get("basis") else "⏭️ keine", sum(len(gruppe_tests(g, None)) for g in ci_lauf.IMMER))
    if e.get("art") == "signier":
        zeilen.append("| Signatur (Selbsttest MIT Signaturen, Signier-Commit auf main) | ✅ ja | nur Signier-Commit |")
    for x in EINHEITEN:
        mehr = ""
        if x in ("web", "spiele") and l[x]:
            gx = [g for g in gruppen if (g in SPIELE) == (x == "spiele")]
            wx = [g for g in e["weg_gruppen"] if (g in SPIELE) == (x == "spiele")]
            mehr = "Gruppen: %s" % ", ".join(gx) + ("; übersprungen, weil keiner ihrer Tests ein betroffenes Thema hat: %s"
                                                    % ", ".join(wx) if wx else "")
            mehr += "; in %d Jobs (je %d Spuren): %s" % (len([j for j in bund if (j.split(",")[0] in SPIELE) == (x == "spiele")]), WEB_SPUREN,
                                                       " · ".join(j for j in bund if (j.split(",")[0] in SPIELE) == (x == "spiele")))
        if x == "sim" and l[x]:
            n = sum(len(p["tests"].split()) for p in e["pakete"])
            mehr = "%d von %d Godot-Tests in %d Paketen" % (n, len(gd_tests()), len(e["pakete"])) + \
                ("" if n == len(gd_tests()) else "; die anderen übersprungen, weil ihr Thema nicht betroffen ist")
        zeilen.append("| %s | %s | %s |" % (NAME[x], "✅ ja" if l[x] else "⏭️ übersprungen",
                                            mehr if l[x] else "übersprungen, weil " + e["grund"].get(x, "?")))
    text = "## CI-Auswahl: %s\n\nThemen: **%s**\n\nArt: **%s**\n\n%s\n" % (e["kurz"], themen_text(e["themen"]), e.get("art", "thema"),
                                                                      "\n".join(zeilen))
    w_neu = schaetzen(e)[0]
    w_alt = schaetzen_alt(entscheiden_alt("refs/heads/real-x", None))[0] if NUR is None else 0.0
    text += "\nGeschätzte Wanduhr (ci_dauer.json, höchstens %d Jobs gleichzeitig): %.0f Min. (alles wie vor dem 06.12.2026: %.0f Min.)\n" \
        % (SLOTS, w_neu, w_alt)
    if e.get("hinweis"):
        text = "> ⚠️ %s\n\n" % e["hinweis"] + text
        if os.environ.get("GITHUB_ACTIONS"):
            print("::warning title=CI-Auswahl::" + e["hinweis"])
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(text + "\n")
    for x in EINHEITEN:
        if not l[x] and os.environ.get("GITHUB_ACTIONS"):
            print("::notice title=Übersprungen: %s::übersprungen, weil %s" % (NAME[x], e["grund"].get(x, "?")))
    return aus


def auswahl():
    """job «Auswahl». Never fails on its own trouble: when something cannot be found out, everything runs."""
    ref, ereignis, sha = os.environ.get("GITHUB_REF", ""), os.environ.get("GITHUB_EVENT_NAME", "push"), os.environ.get("GITHUB_SHA", "")
    alles = os.environ.get("CI_ALLES", "false").lower() == "true"
    nachricht = os.environ.get("CI_NACHRICHT", "")
    dateien, doppelt = None, ""
    if os.environ.get("CI_VORLAUF", "").lower() == "true":
        return vorlauf(sha)
    probe = [x for x in re.split(r"[\s,]+", os.environ.get("CI_PROBE", "")) if x]
    if probe and ereignis == "workflow_dispatch" and ref != "refs/heads/main":
        # by hand, never on main: «as if only these files had changed» - to see / measure what a change would run
        e = entscheiden(ref, ereignis, False, probe)
        e["kurz"] = "PROBE (von Hand, als wären nur diese Dateien geändert): " + e["kurz"]
        e["art"] = "probe"
        ausgeben(e)
        return 0
    main_art, main_grund = "", ""
    if ref == "refs/heads/main" and ereignis == "push" and sha:
        try:
            main_art, main_grund = main_pruefen(sha)
        except Exception as e:                               # never fail: everything
            print("Auswahl main: %s - es läuft alles" % str(e)[:200])
            main_art, main_grund = "", ""
    try:
        if ref != "refs/heads/main" and not nachricht and sha:  # by hand / schedule: no head_commit in the event -> ask GitHub
            d = api_mehrmals("commits/%s" % sha, mal=2)
            nachricht = str(((d or {}).get("commit") or {}).get("message") or "")
        if ref != "refs/heads/main" and not (ereignis == "workflow_dispatch" and alles):
            dateien, in_main = geaendert_github(sha)
            if in_main:
                doppelt = lauf_auf_main(sha)
                if not doppelt:
                    dateien = None                           # in main, but no run there to lean on: everything
                elif VOLL in nachricht.lower():
                    doppelt = ""                             # «[voll]» wins, as before
    except Exception as e:
        print("Auswahl: %s - es läuft alles" % str(e)[:200])
        dateien, doppelt = None, ""
    e = entscheiden(ref, ereignis, alles, dateien, doppelt, nachricht, main_art, main_grund)
    if e["art"] == "voll" and ereignis == "push" and ref.startswith("refs/heads/real-") and ref not in IMMER_ALLES_ZWEIGE:
        try:
            import ci_kurz
            geht, grund = zweite_kurz(ref, sha)
            print("Zweite grosse Prüfung: %s – %s" % ("kurz möglich" if geht else "alles", grund))
            if geht and ci_kurz.AN:
                zeilen, gd = ci_kurz.gemeinsame_tests()
                e = entscheidung_nur(zeilen, gd, "kurz", "zweite grosse Prüfung kurz: " + grund,
                                     "die grosse Prüfung dieser MoveEye war grün, seither nur der veröffentlichte Simulator neu")
            elif geht:
                e["hinweis"] = "Zweite grosse Prüfung: kurz wäre möglich (%s), die Regel ist noch nicht freigegeben (ci_kurz.py AN) – es läuft alles" % grund
        except Exception as x:                               # in doubt everything
            print("Zweite grosse Prüfung: %s - es läuft alles" % str(x)[:200])
    ausgeben(e)
    return 0


def protokoll(job_id):
    """log of a job as text (GitHub answers with a redirect to a storage that must not get our token)"""
    class Halt(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    req = urllib.request.Request("https://api.github.com/repos/%s/actions/jobs/%s/logs" % (os.environ["GITHUB_REPOSITORY"], job_id),
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "moveeye-ci"})
    try:
        with urllib.request.build_opener(Halt).open(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as x:
        if x.code not in (301, 302, 307) or not x.headers.get("Location"):
            raise
        with urllib.request.urlopen(x.headers["Location"], timeout=60) as r:
            return r.read().decode("utf-8", "replace")


def zweite_kurz(ref, sha):
    """(True, reason) when this commit needs only the short second check: a green FULL run of an earlier commit of this branch and
    since then only the published simulator (conditions in ci_kurz.py). Everything unclear = False."""
    import ci_kurz
    import release
    d = api_mehrmals("actions/workflows/ci.yml/runs?branch=%s&status=success&per_page=20" % ref.replace("refs/heads/", ""), mal=2)
    grund = "kein grünes volles CI auf diesem Zweig"
    for r in (d or {}).get("workflow_runs", []):
        g = str(r.get("head_sha") or "")
        if r.get("event") not in ("push", "workflow_dispatch") or r.get("conclusion") != "success" or g == sha:
            continue
        jobs = (api_mehrmals("actions/runs/%s/jobs?per_page=100" % r["id"], mal=2) or {}).get("jobs", [])
        aw = [j for j in jobs if str(j.get("name", "")).startswith("Auswahl")]
        if not aw or release.art_aus_log(protokoll(aw[0]["id"])) != "voll":
            continue
        gh, _x = vergleich(g, sha)
        am, _x = vergleich("main", sha)
        texte = [datei_text("versions.json", c) for c in (g, sha)]
        geht, grund = ci_kurz.kurz_moeglich(gh, am, *texte)
        return geht, "%s (grosse Prüfung %s, Lauf #%s)" % (grund, g[:10], r["id"])      # only the newest green full run counts
    return False, grund


def vergleich(a, b):
    """files changed a..b when a is contained in b, else (None, …) - also None when GitHub may have cut the list"""
    d = api_mehrmals("compare/%s...%s?per_page=1" % (a, b), mal=2)
    if not isinstance(d, dict) or d.get("status") not in ("ahead", "identical") or len(d.get("files") or []) >= 250:
        return None, None
    return [x for f in d.get("files") or [] for x in (f["filename"], f.get("previous_filename")) if x], d


def datei_text(pfad, ref):
    import base64
    d = api_mehrmals("contents/%s?ref=%s" % (pfad, ref), mal=2) or {}
    try:
        return base64.b64decode(d["content"]).decode("utf-8")
    except (KeyError, ValueError):
        return None


def vorlauf(sha):
    """push on vor-* (workflow «Vorlauf», Besitzer 23.12.2026 «Neue Reihenfolge»): exactly the tests that betroffen.py names for
    the branch against main. Fails loudly when that cannot be found out - a pre-run that tests something else helps nobody."""
    import betroffen
    d = api_mehrmals("compare/main...%s?per_page=1" % sha)
    basis = ((d or {}).get("merge_base_commit") or {}).get("sha") or ""
    if not re.fullmatch(r"[0-9a-f]{40}", basis):
        print("::error title=Vorlauf::Vergleich mit main nicht möglich")
        return 1
    if subprocess.run(["git", "-C", REPO, "fetch", "-q", "--no-tags", "--depth=1", "--filter=blob:none", "origin", basis]).returncode != 0:
        print("::error title=Vorlauf::Basis %s nicht geholt" % basis[:10])
        return 1
    dateien, _mb = betroffen.aenderung(basis)
    import vorlauf as vl                                     # quelle/ changed without a trial build: red at once (Besitzer 25.12.2026, 01:51)
    r = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", "HEAD"], capture_output=True, text=True)
    rot = vl.wache(dateien, betroffen.lesen("quelle/010_grundlagen.py"), r.stdout.split("\n"))
    if rot:
        ausgeben(entscheidung_nur([], [], "vorlauf", "Vorlauf angehalten: keine Probe-Version", "keine Probe-Version dabei"))   # no other job
        print("::error title=Vorlauf ohne Probe-Version::" + rot)
        return 1
    tests = betroffen.inventar()
    gr, hinweise = betroffen.betroffene(dateien, tests)
    betroffen.zeigen(gr, hinweise, tests)
    ausgeben(betroffen.entscheidung(gr, tests, "Vorlauf: %d von %d Tests betroffen, %d Dateien gegenüber main (%s)"
                                    % (len(gr), len(tests), len(dateien), basis[:10]), list(dateien)))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\nZählt nicht für eine Veröffentlichung.\n\n" + "".join("- %s\n" % h for h in hinweise) +
                    "\n| Test | warum |\n|---|---|\n" + "".join("| %s | %s |\n" % (k.replace("|", "/")[:110], " · ".join(v[:4]).replace("|", "/").replace("<", "&lt;"))
                                                                for k, v in gr.items()))
    return 0


# ---- gate ------------------------------------------------------------------------------------------------------------------
JOB_EINHEIT = {"moveeye": "", "vor-basis": "vor-basis", "sim-texte": "", "signatur": "signatur", "web": "web+spiele", "sim-liste": "sim", "sim": "sim",
               "sim-live": "simlive", "hp-update": "hp", "usb-installer": "usb", "pi-dienst": "pidienst", "export": "export"}


def ergebnis(mit_zeiten=True):
    """job «Ergebnis» (the one check a release waits for): red when a job is red, when a job was skipped that the
    selection wanted, and on main when anything at all was skipped."""
    needs = json.loads(os.environ.get("NEEDS") or "{}")
    ref, ereignis = os.environ.get("GITHUB_REF", ""), os.environ.get("GITHUB_EVENT_NAME", "push")
    aw = needs.get("auswahl", {})
    try:
        laeuft = json.loads((aw.get("outputs") or {}).get("laeuft") or "")
        grund = json.loads((aw.get("outputs") or {}).get("grund") or "{}")
    except ValueError:
        laeuft, grund = {e: True for e in EINHEITEN}, {}     # no selection = everything had to run
    main = ref == "refs/heads/main"
    art = (aw.get("outputs") or {}).get("art") or ""
    kurz_main = main and art in MAIN_KURZ                    # main after a release: basic checks (+ signature) are enough
    export_soll = (main and not kurz_main) or ref == "refs/heads/integration" or \
        (ereignis == "workflow_dispatch" and os.environ.get("CI_EXPORT", "true") != "false") or "[export]" in os.environ.get("CI_NACHRICHT", "")
    fehler, zeilen = [], []
    if aw.get("result") != "success":
        fehler.append("Job «Auswahl» ist %s" % aw.get("result"))
    for job, einheit in JOB_EINHEIT.items():
        res = (needs.get(job) or {}).get("result", "fehlt")
        if einheit == "":
            soll = not (art == "vorlauf" and job == "moveeye")   # (a pre-run has «vor-basis» instead of the whole basic checks)
        elif einheit == "vor-basis":
            soll = art == "vorlauf" and (aw.get("outputs") or {}).get("basis") != "false"
        elif einheit == "web+spiele":
            soll = laeuft.get("web") or laeuft.get("spiele")
        elif einheit == "export":
            soll = export_soll
        elif einheit == "signatur":
            soll = art == "signier"
        else:
            soll = bool(laeuft.get(einheit))
        if res == "success":
            text = "✅ grün"
        elif res == "skipped" and not soll:
            g = ("nur im vollen Lauf auf main / integration / von Hand / «[export]»" if einheit == "export" else
                 "nur beim Signier-Commit auf main" if einheit == "signatur" else
                 "nur im Vorlauf (vor-*)" if einheit == "vor-basis" else
                 "Vorlauf: nur die betroffenen Tests" if einheit == "" else
                 grund.get("web" if einheit == "web+spiele" else einheit, "nicht gewählt"))
            text = "⏭️ übersprungen, weil " + g
        else:
            text = "❌ %s" % {"failure": "rot", "cancelled": "abgebrochen", "skipped": "übersprungen, obwohl er laufen musste", "fehlt": "fehlt"}.get(res, res)
            fehler.append("Job «%s»: %s" % (job, text[2:]))
        zeilen.append("| %s | %s |" % (job, text))
    teil = [NAME[e] for e in EINHEITEN if not laeuft.get(e)]
    try:
        gelaufen = json.loads((aw.get("outputs") or {}).get("gruppen") or "null")
    except ValueError:
        gelaufen = None
    if isinstance(gelaufen, list) and (laeuft.get("web") or laeuft.get("spiele")):
        weg = [g for g in WEB + SPIELE if g not in gelaufen]
        if weg:
            zeilen.append("| web: Gruppen %s | ⏭️ übersprungen, weil keiner ihrer Tests ein betroffenes Thema hat (Themen: %s) |"
                          % (", ".join(weg), (aw.get("outputs") or {}).get("themen") or "?"))
    if main and teil and not kurz_main:
        fehler.append("auf main darf nichts übersprungen sein (ausser nach einer Veröffentlichung: Signier-Commit / schon grün "
                      "geprüfter Commit), übersprungen: " + ", ".join(teil))
    if main and not kurz_main and any((needs.get(j) or {}).get("result") != "success" for j in JOB_EINHEIT if j not in ("signatur", "vor-basis")):
        if not fehler:
            fehler.append("auf main müssen alle Jobs grün sein")
    if kurz_main:
        zeilen.append("| (main nach einer Veröffentlichung) | Art «%s»: nur Grundprüfungen%s – ALLES prüft der Nachtlauf |"
                      % (art, " + Signatur" if art == "signier" else ""))
    kopf = "## CI-Ergebnis: %s" % ("❌ ROT" if fehler else "✅ grün" + (" – mit übersprungenen Teilen (%s)" % ", ".join(teil) if teil else " – alles gelaufen"))
    text = kopf + "\n\n| Job | Ergebnis |\n|---|---|\n" + "\n".join(zeilen) + "\n"
    if fehler:
        text += "\n" + "\n".join("- ❌ " + f for f in fehler) + "\n"
    text += zeiten() if mit_zeiten else ""
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(text + "\n")
    for f in fehler:
        print("::error title=CI-Ergebnis::" + f)
    return 1 if fehler else 0


def ergebnis_selbsttest():
    """ergebnis() with made-up NEEDS (no network: zeiten() is switched off) -> list of errors"""
    import contextlib
    import io
    fehler = []
    jobs_kurz = {"moveeye": "success", "sim-texte": "success", "signatur": "skipped"}

    def lauf(ref, art, res, laeuft_alle=False, ereignis="push"):
        l = {x: laeuft_alle for x in EINHEITEN}
        needs = {"auswahl": {"result": "success", "outputs": {"laeuft": json.dumps(l), "grund": "{}", "art": art, "gruppen": "[]"}}}
        for j in JOB_EINHEIT:
            needs[j] = {"result": res.get(j, "skipped")}
        alt = {k: os.environ.get(k) for k in ("NEEDS", "GITHUB_REF", "GITHUB_EVENT_NAME", "GITHUB_STEP_SUMMARY", "GITHUB_RUN_ID", "CI_EXPORT", "CI_NACHRICHT")}
        os.environ.update({"NEEDS": json.dumps(needs), "GITHUB_REF": ref, "GITHUB_EVENT_NAME": ereignis})
        for k in ("GITHUB_STEP_SUMMARY", "GITHUB_RUN_ID", "CI_EXPORT", "CI_NACHRICHT"):
            os.environ.pop(k, None)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return ergebnis(mit_zeiten=False)
        finally:
            for k, v in alt.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    M = "refs/heads/main"
    if lauf(M, "signier", dict(jobs_kurz, signatur="success")) != 0:
        fehler.append("Ergebnis: Signier-Commit auf main mit grüner Signatur ist nicht grün")
    if lauf(M, "signier", jobs_kurz) == 0:
        fehler.append("Ergebnis: Signier-Commit ohne Job «Signatur» ist grün")
    if lauf(M, "geprueft", jobs_kurz) != 0:
        fehler.append("Ergebnis: schon geprüfter Commit auf main ist nicht grün")
    if lauf(M, "thema", jobs_kurz) == 0 or lauf(M, "", jobs_kurz) == 0:
        fehler.append("Ergebnis: übersprungene Teile auf main ohne Veröffentlichung sind grün")
    voll = {j: "success" for j in JOB_EINHEIT if j not in ("signatur", "vor-basis")}
    if lauf(M, "voll", dict(voll, signatur="skipped"), True) != 0 or lauf(M, "voll", dict(voll, export="skipped"), True) == 0:
        fehler.append("Ergebnis: voller Lauf auf main falsch beurteilt")
    if lauf(M, "geprueft", dict(jobs_kurz, moveeye="failure")) == 0:
        fehler.append("Ergebnis: rote Grundprüfung auf main ist grün")
    V = "refs/heads/vor-x"
    if lauf(V, "vorlauf", {"vor-basis": "success", "sim-texte": "success"}) != 0:
        fehler.append("Ergebnis: Vorlauf mit grünen betroffenen Tests ist nicht grün")
    if lauf(V, "vorlauf", {"vor-basis": "failure", "sim-texte": "success"}) == 0 or lauf(V, "vorlauf", {"sim-texte": "success"}) == 0:
        fehler.append("Ergebnis: Vorlauf mit roten / fehlenden Grundprüfungen ist grün")
    if lauf("refs/heads/real-x", "kurz", {"sim-texte": "success"}) == 0 or lauf(M, "kurz", jobs_kurz) == 0:
        fehler.append("Ergebnis: «kurz» ohne Grundprüfungen oder auf main ist grün")
    if lauf("refs/heads/real-x", "thema", {"sim-texte": "success"}) == 0:
        fehler.append("Ergebnis: Arbeitszweig ohne Grundprüfungen ist grün")
    return fehler


def zeiten():
    """table «job · waited · ran» of this run (best effort - no table when GitHub does not answer)"""
    import datetime
    try:
        jobs, seite = [], 1
        while seite <= 3:
            d = api("actions/runs/%s/jobs?per_page=100&page=%d" % (os.environ["GITHUB_RUN_ID"], seite))
            jobs += d.get("jobs", [])
            if len(d.get("jobs", [])) < 100:
                break
            seite += 1
        p = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        rows, summe, ende = [], 0.0, None
        for j in jobs:
            if not (j.get("started_at") and j.get("completed_at")) or j.get("conclusion") == "skipped":
                continue
            lauf = (p(j["completed_at"]) - p(j["started_at"])).total_seconds()
            warte = max(0.0, (p(j["started_at"]) - p(j["created_at"])).total_seconds())
            summe += lauf
            ende = max(ende, p(j["completed_at"])) if ende else p(j["completed_at"])
            rows.append((lauf, "| %s | %d:%02d | %d:%02d | %s |" % (j["name"], warte // 60, warte % 60, lauf // 60, lauf % 60, j.get("conclusion"))))
        if not rows:
            return ""
        start = min(p(j["created_at"]) for j in jobs)
        wand = (ende - start).total_seconds()
        rows.sort(key=lambda r: -r[0])
        return ("\n### Zeiten\n\nBis hierher %d:%02d (Wanduhr), Summe der Jobs %d:%02d.\n\n| Job | gewartet | gelaufen | |\n|---|---:|---:|---|\n" %
                (wand // 60, wand % 60, summe // 60, summe % 60)) + "\n".join(r[1] for r in rows) + "\n"
    except Exception as e:
        return "\n(Zeiten: GitHub antwortet nicht – %s)\n" % str(e)[:100]


# ---- local ------------------------------------------------------------------------------------------------------------------
def zeigen(e):
    l = e["laeuft"]
    return " ".join(("+" if l[x] else "-") + x for x in EINHEITEN)


# ---- durations, Godot packages, wall clock ------------------------------------------------------------------------------
# werkzeuge/ci_dauer.json: seconds per test measured on GitHub ("web": command of ci_tests.txt -> s, "gd": Godot test -> s of the
# whole job incl. Godot import). Only for estimates and the order / packing - a missing test gets a standard value.
SLOTS = 20                    # GitHub: ~20 jobs at the same time for a public repository - the others wait
GD_ZIEL_S = 600               # Godot package: ~10 min of tests per lane (or the longest test, if longer)
GD_SPUREN = 5                 # lanes per Godot package (18.12.2026: the tests mostly wait - 4 lanes = CPU ~25 %)
GD_JOB_S = 25                 # part of a measured «gd» time that is the job itself (start, cache, import) - once per package
GD_STANDARD_S = 120
WEB_STANDARD_S = 120
WEB_SPUREN = 2                # lanes per web job (ci.yml CI_SPUREN; 18.12.2026: 4 cores, nacheinander ~70 % frei; with 3 lanes the
                              # CPU was full and 5 timing tests went red - with 2 lanes ~50 % stays free)
WEB_SPUR_FAKTOR = 1.3         # a test in a lane takes ~30 % longer than alone (2 lanes, median, measured 18.12.2026)
WEB_JOB_ZIEL_S = 780          # a bundled web job: ~13 min of tests (lanes + ALLEIN), about as long as the longest Godot package
# setup of a job (checkout, pip, Chromium, ffmpeg, Godot) in minutes - measured 13.12.2026 in 3 full runs (web 1.15, basis 1.05;
# before: web 3.0, basis 1.5 - from the time before the caches)
RUEST_MIN = {"basis": 1.1, "web": 1.2, "gd": 1.0, "simlive": 2.5}
JOB_START_MIN = 0.5           # a runner is given to a job (not in the measured job times) - every job, also in a package
JOB_MIN = {"auswahl": 0.7, "sim-liste": 0.4, "sim-texte": 0.5, "hp": 5.0, "usb": 3.5, "pidienst": 8.0, "export": 15.0}
WEB_ALT = ["kern", "kern-2", "rechte", "live", "daten"]   # the web groups before 06.12.2026 (for the comparison)
_DAUER = None


def dauer_daten():
    global _DAUER
    if _DAUER is None:
        try:
            with open(os.path.join(HIER, "ci_dauer.json"), encoding="utf-8") as f:
                d = json.load(f)
            _DAUER = {"web": dict(d.get("web") or {}), "web_spur": dict(d.get("web_spur") or {}), "gd": dict(d.get("gd") or {})}
        except (OSError, ValueError):
            _DAUER = {"web": {}, "web_spur": {}, "gd": {}}
    return _DAUER


def test_sekunden(t):
    return float(dauer_daten()["web"].get(t["befehl"], WEB_STANDARD_S))


def gruppe_minuten(gruppe, themen):
    """estimated minutes of a web / basis job with these themes"""
    tests = gruppe_tests(gruppe, None if gruppe in ci_lauf.IMMER else themen)
    return RUEST_MIN["basis" if gruppe in ci_lauf.IMMER else "web"] + sum(test_sekunden(t) for t in tests) / 60.0


def test_sekunden_spur(t):
    """seconds of a test when it runs in one of WEB_SPUREN lanes: measured in 2 lanes («web_spur», 18.12.2026), else measured
    alone («web») x WEB_SPUR_FAKTOR (the cores are shared: ~1.3x, the map / workshop tests with WebGL up to ~2x)"""
    d = dauer_daten()
    if t["befehl"] in d["web_spur"]:
        return float(d["web_spur"][t["befehl"]])
    return test_sekunden(t) * WEB_SPUR_FAKTOR


def spuren_s(sek, n=None):
    """longest lane (s) when these test seconds run in n lanes (LPT, like ci_lauf.py)"""
    n = n or WEB_SPUREN
    last = [0.0] * max(1, n)
    for x in sorted(sek, reverse=True):
        i = min(range(len(last)), key=lambda j: last[j])
        last[i] += x
    return max(last) if sek else 0.0


def web_jobs(gruppen, themen):
    """18.12.2026 (Besitzer: «volles CI schneller, ohne weniger zu prüfen»): the web groups bundled into jobs («kern,kern-2») -
    each job runs its tests in WEB_SPUREN lanes (ci_lauf.py --spuren) for about WEB_JOB_ZIEL_S (or its longest group). Fewer jobs
    = everything (with the Godot packages) fits into GitHub's ~20 slots at once. A group is never split (themes, Karten-Cache);
    the Spiele groups only among themselves (no ffmpeg there). Longest job first (GitHub starts a matrix in this order)."""
    # cost of a group: its lane tests (seconds in a lane) + its ALLEIN tests (seconds alone, after the lanes, ci_lauf.ALLEIN)
    kosten = {g: [test_sekunden_spur(t) for t in gruppe_tests(g, themen) if not ci_lauf.allein(t)] for g in gruppen}
    solo = {g: sum(test_sekunden(t) for t in gruppe_tests(g, themen) if ci_lauf.allein(t)) for g in gruppen}

    def job_s(b, plus=None):
        return spuren_s(sum((kosten[x] for x in b), []) + (kosten[plus] if plus else [])) + sum(solo[x] for x in b + ([plus] if plus else []))
    jobs = []
    for spiele in (False, True):
        gs = sorted([g for g in gruppen if (g in SPIELE) == spiele], key=lambda g: (-job_s([g]), gruppen.index(g)))
        if not gs:
            continue
        ziel = max([WEB_JOB_ZIEL_S] + [job_s([g]) for g in gs])
        for k in range(1, len(gs) + 1):                       # the fewest jobs whose longest job stays within «ziel»
            teil = [[] for _ in range(k)]
            for g in gs:                                       # longest group first into the job that stays shortest
                b = min(teil, key=lambda b: (job_s(b, g), len(b)))
                b.append(g)
            if max(job_s(b) for b in teil) <= ziel:
                break
        jobs += [b for b in teil if b]
    jobs.sort(key=lambda b: -job_s(b))
    return [",".join(sorted(b, key=lambda g: ci_lauf.GRUPPEN.index(g))) for b in jobs]


def web_job_minuten(job, themen):
    """estimated minutes of a bundled web job (lanes)"""
    tests = [t for g in job.split(",") for t in gruppe_tests(g, themen)]
    return RUEST_MIN["web"] + (spuren_s([test_sekunden_spur(t) for t in tests if not ci_lauf.allein(t)]) +
                               sum(test_sekunden(t) for t in tests if ci_lauf.allein(t))) / 60.0


def gd_netto(name):
    return max(10.0, float(dauer_daten()["gd"].get(name, GD_STANDARD_S)) - GD_JOB_S)


def gd_pakete(themen, nur=None):
    """Godot tests of these themes (None = all; nur = exactly these names, for the pre-run) in packages, the long ones first:
    [{"id": "p01", "name": "…", "tests": "a_test b_test", "spuren": "a_test|b_test", "s": seconds}] - [] = no Godot test to run.
    18.12.2026 (Besitzer: «volles CI schneller, ohne weniger zu prüfen»): the Godot tests mostly wait (CPU ~10 %), so a package has
    GD_SPUREN lanes that run at the same time (werkzeuge/ci_godot.py, each lane in its own network + /tmp, ci_spur.sh); a package
    takes about max(GD_ZIEL_S, longest test) - «s» is its longest lane."""
    tests = [t for t in gd_tests() if (t in nur if nur is not None else themen is None or thema_gd(t) & themen)]
    if not tests:
        return []
    tests.sort(key=lambda t: (-gd_netto(t), t))
    ziel = max(GD_ZIEL_S, gd_netto(tests[0]))
    k = max(1, min(len(tests), int(math.ceil(sum(gd_netto(t) for t in tests) / (ziel * GD_SPUREN)))))
    n = min(len(tests), k * GD_SPUREN)                       # lanes in all
    spuren = [[] for _ in range(n)]
    last = [0.0] * n
    for t in tests:                                          # longest first into the emptiest lane (LPT)
        i = min(range(n), key=lambda j: (last[j], j))
        spuren[i].append(t)
        last[i] += gd_netto(t)
    # lanes -> packages: the longest lane of each package as even as possible (lane i to package i mod k, longest first)
    reihe = sorted(range(n), key=lambda j: -last[j])
    pakete = [[] for _ in range(k)]
    for m, j in enumerate(reihe):
        runde, r = divmod(m, k)
        pakete[r if runde % 2 == 0 else k - 1 - r].append(j)
    pakete = [p for p in pakete if p]
    pakete.sort(key=lambda p: -max(last[j] for j in p))
    out = []
    for nr, p in enumerate(pakete, 1):
        alle = [t for j in p for t in spuren[j]]
        alle.sort(key=lambda t: (-gd_netto(t), t))
        name = "%s%s" % (alle[0].replace("_test", ""), " +%d" % (len(alle) - 1) if len(alle) > 1 else "")
        out.append({"id": "p%02d" % nr, "name": "%02d · %s" % (nr, name), "tests": " ".join(alle),
                    "spuren": "|".join(" ".join(spuren[j]) for j in p), "s": int(round(max(last[j] for j in p)))})
    return out


def gd_pakete_ausgeben(text):
    """job «Simulator · Pakete»: output «pakete» (JSON for the matrix of «Simulator · <Paket>») and a table. Empty / «alle»
    themes (also when the selection broke) = every Godot test."""
    themen = ci_lauf.themen_lesen(text)
    nur = os.environ.get("CI_GD_NUR", "").split()             # pre-run: exactly these tests
    pk = gd_pakete(themen, nur or None)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("pakete=%s\n" % json.dumps(pk, separators=(",", ":")))
    n = sum(len(p["tests"].split()) for p in pk)
    alle = len(gd_tests())
    text = "### Godot-Tests: %d von %d in %d Paketen (Themen: %s)\n\n" % (n, alle, len(pk), themen_text(themen))
    if n < alle:
        text += "Übersprungen, weil ihr Thema nicht betroffen ist: %s\n\n" % ", ".join(
            x for x in gd_tests() if x not in " ".join(p["tests"] for p in pk).split())
    text += "| Paket | geschätzt | Tests |\n|---|---:|---|\n" + "\n".join(
        "| %s | %d:%02d | %s |" % (p["id"], p["s"] // 60, p["s"] % 60, p["spuren"].replace(" ", ", ").replace("|", " ‖ ")) for p in pk) + "\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(text + "\n")
    return 0


def wanduhr(jobs, slots=SLOTS, start_min=JOB_START_MIN):
    """jobs [(ready minute, minutes)] in the order GitHub queues them -> minute the last one ends (at most «slots» at once)"""
    frei = [0.0] * slots
    ende = 0.0
    for bereit, dauer in sorted(jobs, key=lambda j: j[0]):   # stable: same ready time keeps the order
        i = min(range(slots), key=lambda s: frei[s])
        start = max(bereit, frei[i])
        frei[i] = start + dauer + start_min
        ende = max(ende, frei[i])
    return ende


def jobs_neu(e, export=False):
    """[(ready, minutes)] of the new structure for a decision"""
    l, th = e["laeuft"], e["themen"]
    a = JOB_MIN["auswahl"]
    jobs = [(0.0, gruppe_minuten(g, th)) for g in ci_lauf.IMMER] + [(0.0, JOB_MIN["sim-texte"])]
    jobs += [(a, web_job_minuten(j, th)) for j in web_jobs(e["gruppen"], th)]
    jobs += [(a, JOB_MIN["usb"])] * (1 if l["usb"] else 0) + [(a, JOB_MIN[x]) for x in ("pidienst", "hp") if l[x]]
    if l["sim"]:
        jobs += [(a, JOB_MIN["sim-liste"])]
        jobs += [(a + JOB_MIN["sim-liste"], RUEST_MIN["gd"] + p["s"] / 60.0) for p in e["pakete"]]
    if l["simlive"]:
        jobs += [(a, RUEST_MIN["simlive"] + sum(test_sekunden(t) for t in gruppe_tests("simlive", None)) / 60.0)]
    if export:
        jobs += [(0.0, JOB_MIN["export"])] * 3
    return jobs


def jobs_alt(l, export=False):
    """[(ready, minutes)] of the structure before 06.12.2026 (one job per Godot test) for the old units"""
    a = JOB_MIN["auswahl"]
    # the same tests (same measured seconds) in the old groups: basis = basis + basis-2 in one job, the web tests in 5 jobs
    basis = RUEST_MIN["basis"] + sum(test_sekunden(t) for g in ci_lauf.IMMER for t in gruppe_tests(g, None)) / 60.0
    web = sum(test_sekunden(t) for g in WEB for t in gruppe_tests(g, None)) / 60.0
    jobs = [(0.0, basis), (0.0, JOB_MIN["sim-texte"])]
    jobs += [(a, RUEST_MIN["web"] + web / len(WEB_ALT))] * (len(WEB_ALT) if l["web"] else 0)
    jobs += [(a, gruppe_minuten(g, None)) for g in (SPIELE if l["spiele"] else [])]
    jobs += [(a, JOB_MIN["usb"])] * (5 if l["usb"] else 0) + [(a, JOB_MIN[x]) for x in ("pidienst", "hp") if l[x]]
    if l["sim"]:
        jobs += [(a, JOB_MIN["sim-liste"])]
        jobs += [(a + JOB_MIN["sim-liste"], float(dauer_daten()["gd"].get(t, GD_STANDARD_S)) / 60.0) for t in gd_tests()]
        jobs += [(a, RUEST_MIN["simlive"] + sum(test_sekunden(t) for t in gruppe_tests("simlive", None)) / 60.0)]
    if export:
        jobs += [(0.0, JOB_MIN["export"])] * 3
    return jobs


def schaetzen(e, export=False):
    """(wall clock minutes, sum of job minutes) of a decision in the new structure"""
    global NUR
    alt, NUR = NUR, set(e["nur"]) if e.get("nur") is not None else None
    try:
        j = jobs_neu(e, export)
    finally:
        NUR = alt
    return wanduhr(j) + 0.5, sum(x[1] for x in j)            # + «Ergebnis»


def schaetzen_alt(l, export=False):
    j = jobs_alt(l, export)
    return wanduhr(j) + 0.5, sum(x[1] for x in j)


def geaendert_lokal(h):
    d = subprocess.run(["git", "diff", "--name-only", h + "^1", h], capture_output=True, text=True)
    return [x for x in d.stdout.splitlines() if x] if d.returncode == 0 else None


def kurz_themen(e):
    return "alle" if e["themen"] is None else (",".join(sorted(e["themen"])) or "-")


def simulieren(n, ref):
    """the last n commits of ref, each as if it had been pushed alone to a work branch (changes against its first parent):
    what runs, and the wall clock before (old rules, one job per Godot test) / after (themes, packages) - estimated"""
    r = subprocess.run(["git", "log", "--first-parent", "-%d" % n, "--format=%h %s", ref], capture_output=True, text=True, check=True)
    zahl = {x: 0 for x in EINHEITEN}
    sv = sn = 0.0
    k = 0
    print("%-9s %-50s %6s %6s  %s" % ("Commit", "läuft (+) / übersprungen (-)", "vorher", "nachher", "Themen · Titel"))
    for ln in r.stdout.splitlines():
        h, titel = ln.split(" ", 1)
        dateien = geaendert_lokal(h)
        e = entscheiden("refs/heads/real-x", "push", False, dateien)
        wv, wn = schaetzen_alt(entscheiden_alt("refs/heads/real-x", dateien))[0], schaetzen(e)[0]
        sv += wv; sn += wn; k += 1
        for x in EINHEITEN:
            zahl[x] += 1 if e["laeuft"][x] else 0
        print("%-9s %-50s %6.0f %6.0f  %s · %s" % (h, zeigen(e), wv, wn, kurz_themen(e)[:40], titel[:40]))
    if k:
        print("\nvon %d Commits liefen: %s (Grundprüfungen: immer; auf main / integration: immer alles)"
              % (k, ", ".join("%s %d" % (x, zahl[x]) for x in EINHEITEN)))
        print("Wanduhr im Mittel (geschätzt, ci_dauer.json, höchstens %d Jobs gleichzeitig): vorher %.0f Min., nachher %.0f Min."
              % (SLOTS, sv / k, sn / k))
        alles = entscheiden("refs/heads/main")
        print("alles: vorher %.0f Min., nachher %.0f Min. (Summe der Jobs vorher %.0f, nachher %.0f Min.)"
              % (schaetzen_alt(entscheiden_alt("refs/heads/main", None))[0], schaetzen(alles)[0],
                 schaetzen_alt(entscheiden_alt("refs/heads/main", None))[1], schaetzen(alles)[1]))
    return 0


def integration_simulieren(n, ref="origin/main"):
    """the last n states of main (first parent), each as if integration had been tested against the main before it:
    before = old rules (integration compared with main, one job per Godot test), after = integration always everything
    (themes do not apply there) in the new structure - both with the export. Estimated."""
    r = subprocess.run(["git", "log", "--first-parent", "-%d" % n, "--format=%h %s", ref], capture_output=True, text=True, check=True)
    sv = sn = sa = 0.0
    k = 0
    print("%-9s %6s %6s %9s  %s" % ("Commit", "vorher", "nachher", "Arbeitsz.", "Themen · Titel"))
    for ln in r.stdout.splitlines():
        h, titel = ln.split(" ", 1)
        dateien = geaendert_lokal(h)
        m = subprocess.run(["git", "log", "-1", "--format=%B", h], capture_output=True, text=True).stdout
        e = entscheiden("refs/heads/integration", "push", False, dateien, "", m)
        alt = entscheiden_alt("refs/heads/integration", dateien)
        if VOLL in m.lower():
            alt = {x: True for x in EINHEITEN}
        wv, wn = schaetzen_alt(alt, True)[0], schaetzen(e, True)[0]
        ea = entscheiden("refs/heads/real-x", "push", False, dateien)
        wa = schaetzen(ea)[0]
        sv += wv; sn += wn; sa += wa; k += 1
        print("%-9s %6.0f %6.0f %9.0f  %s · %s" % (h, wv, wn, wa, kurz_themen(ea)[:40], titel[:45]))
    if k:
        print("\nWanduhr im Mittel (geschätzt, höchstens %d Jobs gleichzeitig, mit Export): vorher %.0f Min., nachher %.0f Min. "
              "(integration jetzt immer alles); dieselbe Änderung auf einem Arbeitszweig nach Thema: %.0f Min."
              % (SLOTS, sv / k, sn / k, sa / k))
    return 0


CHECKOUT_DATEIEN = ["ci.yml", "sim_pi.yml", "ps5_bruecke.yml", "spacemouse.yml"]      # workflows that count for a release (vorlauf.yml calls ci.yml)


def checkout_fehler(text):
    """every checkout of a workflow = three steps: the first with a time limit and «continue-on-error»; only after a failure: kill the
    old git (on Linux it outlives the time limit and writes into the second try, seen 25.12.2026) and the second checkout, with a limit, WITHOUT «continue-on-error» (else a real error would be green) and with the same «with:» -> list of errors"""
    schritte = [re.sub(r"(?m)^\s*#.*\n?", "", x) for x in re.split(r"(?m)^      - ", text)[1:]]
    schritte = [re.split(r"\n {0,5}\S", x)[0] for x in schritte]             # the last step of a job ends at the next job
    mit = lambda x: x.split("        with:\n", 1)[1].rstrip() if "        with:\n" in x else ""
    hat = lambda x, zeile: re.search(r"(?m)^(?:        )?%s\s*$" % zeile, x) is not None
    f, i = [], 0
    while i < len(schritte):
        a = schritte[i]
        i += 1
        if "uses: actions/checkout@" not in a:
            continue
        ende = schritte[i] if i < len(schritte) else ""
        if "pkill -9 '^git'" in ende and hat(ende, r"if: steps\.quelltext\.outcome == 'failure'"):
            i += 1
        else:
            f.append("altes git wird vor dem zweiten Checkout nicht beendet")
        b = schritte[i] if i < len(schritte) else ""
        if not (hat(a, "id: quelltext") and hat(a, r"timeout-minutes: \d+") and hat(a, "continue-on-error: true")):
            f.append("Checkout ohne Zeitgrenze (id: quelltext, timeout-minutes, continue-on-error): %s" % a.split("\n")[0])
        elif not ("uses: actions/checkout@" in b and hat(b, r"if: steps\.quelltext\.outcome == 'failure'") and hat(b, r"timeout-minutes: \d+")):
            f.append("Checkout ohne Wiederholung gleich danach")
        elif "continue-on-error" in b:
            f.append("zweiter Checkout mit continue-on-error (ein echter Fehler wäre grün)")
        elif mit(a) != mit(b):
            f.append("zweiter Checkout holt etwas anderes als der erste («with:» ungleich)")
        if "uses: actions/checkout@" in b:
            i += 1
    return f


def selbsttest():
    f = []

    def t(was, e, **soll):
        ist = e["laeuft"]
        if any(ist[k] != v for k, v in soll.items()):
            f.append("%s: %s statt %s" % (was, ist, soll))
    alle = {k: True for k in EINHEITEN}
    keins = {k: False for k in EINHEITEN}
    R = "refs/heads/real-x"
    I = "refs/heads/integration"
    E = lambda *d: entscheiden(R, "push", False, list(d))
    # always everything: main, nightly run, integration, the release branch, by hand with the tick, [voll], CI files, unknown
    t("main", entscheiden("refs/heads/main", "push", False, ["README.md"]), **alle)
    t("main ohne Liste", entscheiden("refs/heads/main", "push", False, None), **alle)
    t("main trotz doppelt", entscheiden("refs/heads/main", "push", False, [], "https://x"), **alle)
    t("Nachtlauf main", entscheiden("refs/heads/main", "schedule", False, None), **alle)
    t("Nachtlauf main ohne Änderung", entscheiden("refs/heads/main", "schedule", False, []), **alle)
    t("integration Text", entscheiden(I, "push", False, ["quelle/560_uebersetzungen_de.py"]), **alle)
    t("integration README", entscheiden(I, "push", False, ["README.md"]), **alle)
    t("integration von Hand ohne Haken", entscheiden(I, "workflow_dispatch", False, ["README.md"]), **alle)
    t("real-integrator-mw", entscheiden("refs/heads/real-integrator-mw", "push", False, ["games/a/b.js"]), **alle)
    t("real-integrator-mw leer", entscheiden("refs/heads/real-integrator-mw", "push", False, []), **alle)
    t("von Hand alles", entscheiden(R, "workflow_dispatch", True, ["README.md"]), **alle)
    t("von Hand ohne alles", entscheiden(R, "workflow_dispatch", False, ["README.md"]), **keins)
    t("unbekannt", entscheiden(R, "push", False, None), **alle)
    t("[voll]", entscheiden(R, "push", False, ["README.md"], "", "Merge x [voll]"), **alle)
    t("[VOLL] gross", entscheiden(R, "push", False, ["README.md"], "", "Release [VOLL]"), **alle)
    t("voll ohne Klammern", entscheiden(R, "push", False, ["README.md"], "", "voll geprüft"), **keins)
    # pure simulator state (Besitzer 23.12.2026): «[voll]» does not start everything, but says so; anything of MoveEye = everything
    S = ["simulator3d/scripts/main.gd", "simulator3d/scripts/kit_figur.gd", "werkzeuge/kit_figur_test.gd", "LANDKARTE.md", "docs/Sim.md"]
    V = lambda d, r=R: entscheiden(r, "push", False, d, "", "Sim 9.9.9 [voll]")
    e = V(S)
    if e["art"] != "thema" or "wirkt hier nicht" not in e.get("hinweis", "") or not e["laeuft"]["sim"] or e["laeuft"]["pidienst"]:
        f.append("reiner Simulator-Stand mit [voll]: %s / %s" % (e["art"], e.get("hinweis")))
    if E(*S).get("hinweis") or E(*S)["art"] != "thema":
        f.append("reiner Simulator-Stand ohne [voll]: Hinweis oder nicht Thema")
    for x in ("quelle/639zzz_morse.py", "webcam_bewegung_5_25_0.py", "moveeye_daten_5_25_0.zip", "hardware/gehaeuse/bau.json", "vorstufe.json",
              "werkzeuge/ci_tests.txt", ".github/workflows/ci.yml", "games/x.js"):
        if V(S + [x])["art"] != "voll":
            f.append("[voll] mit %s nicht voll" % x)
    if V(S + ["werkzeuge/bauen.py"])["art"] != "voll" or V(S, I)["art"] != "voll" or V(None)["art"] != "voll" or V(["docs/x.md"])["art"] != "voll":
        f.append("[voll]: bauen.py / integration / unbekannt / nur Text nicht voll")
    if entscheiden(R, "workflow_dispatch", True, S)["art"] != "voll":
        f.append("reiner Simulator-Stand von Hand mit «alles» nicht voll")
    if V(S + ["werkzeuge/%s.py" % "_".join(("probe", "figur", "bauer")), "versions.json"])["art"] != "thema" or sim_werkzeug("werkzeuge/bauen.py", []):
        f.append("Werkzeug des Simulators falsch zugeordnet")
    # second check «kurz»: whole basic checks, simlive, only the common tests; the switch belongs to the owner's OK
    import ci_kurz
    kz, kgd = ci_kurz.gemeinsame_tests()
    e = entscheidung_nur(kz, kgd, "kurz", "x", "y")
    if not e["basis"] or not e["laeuft"]["simlive"] or e["laeuft"]["spiele"] or not e["laeuft"]["sim"] or \
            sorted(" ".join(p["tests"] for p in e["pakete"]).split()) != sorted(kgd):
        f.append("Art «kurz»: %s" % e["laeuft"])
    t("CI", E(".github/workflows/ci.yml"), **alle)
    t("CI-Liste", E("werkzeuge/ci_tests.txt"), **alle)
    t("CI-Dauer", E("werkzeuge/ci_dauer.json", "games/a"), **alle)
    t("unklar: Werkzeug ohne Test", E("werkzeuge/bauen.py"), **alle)
    t("unklar: versions.json", E("versions.json"), **alle)
    t("unklar: Prüfstand-Programm", E("pruefstand/pruefstand.py"), **alle)
    t("unklar + klar", E("quelle/639zzz_morse.py", "requirements.txt"), **alle)
    t("unklar: Teil ohne bekanntes Wort", E("quelle/639m_vorfuehrung.py"), **alle)
    for q in ("quelle/010_grundlagen.py", "quelle/020_einstellungen.py", "quelle/410_motionwatch_kern.py", "quelle/450_web_gemeinsam.py",
              "quelle/500_web_seitenbau.py", "quelle/550_web_server.py", "quelle/640_start.py", "quelle/290_simulator_verbindung.py"):
        t("Kern " + q, E(q), **alle)
    # nothing extra (only the basic checks)
    t("Prüfstand-Ergebnis", E("pruefstand/VERLAUF.md", "pruefstand/ergebnisse/a.json"), **keins)
    t("anderer Workflow", E(".github/workflows/pruefstand.yml"), **keins)
    t("leer", E(), **keins)
    t("doppelt", entscheiden(I, "push", False, [], "https://x"), **keins)
    t("gebaute Datei allein", E("webcam_bewegung_4_44_0.py", "moveeye_daten_4_44_0.zip", "LANDKARTE.md"), **keins)
    t("Basis-Test allein", E("werkzeuge/sigterm_test.py"), **keins)
    t("CLAUDE.md", E("CLAUDE.md"), **keins)
    # main after a release (Besitzer 13.12.2026): signing commit / already green commit = basic checks only; else everything
    M = "refs/heads/main"
    for art in MAIN_KURZ:
        e = entscheiden(M, "push", False, None, "", "[voll] Sim 9.9.9", art, "Test")
        t("main " + art, e, **keins)
        if e["art"] != art or not all("Nachtlauf" in v for v in e["grund"].values()):
            f.append("main %s: Art %s / Grund %s" % (art, e["art"], e["grund"]))
        t("main %s im Nachtlauf" % art, entscheiden(M, "schedule", False, None, "", "", art), **alle)
        t("main %s von Hand" % art, entscheiden(M, "workflow_dispatch", False, None, "", "", art), **alle)
        t("main %s nicht auf main" % art, entscheiden(R, "push", False, None, "", "", art), **alle)
    t("main unbekannte Art", entscheiden(M, "push", False, None, "", "", "voll"), **alle)
    if entscheiden(M)["art"] != "voll" or E("quelle/560_uebersetzungen_de.py")["art"] != "thema" or \
            entscheiden(I, "push", False, [], "https://x")["art"] != "doppelt":
        f.append("Art: main / Thema / doppelt falsch")
    # signing commit = by the FILE LIST of the commit (exactly one parent, only SIGNIER_DATEIEN, only modified)
    P1 = [{"sha": "a" * 40}]
    sig = lambda *n, **k: {"parents": k.get("eltern", P1), "files": [dict({"filename": x, "status": "modified"}, **k.get("extra", {}))
                                                                       for x in n]}
    if ist_signier_commit(sig("versions.json")) != "a" * 40 or ist_signier_commit(sig("versions.json", "simulator3d/version.json")) != "a" * 40:
        f.append("Signier-Commit nicht erkannt")
    for was, c in (("andere Datei", sig("versions.json", "quelle/010_grundlagen.py")), ("keine Datei", sig()),
                   ("zwei Eltern", sig("versions.json", eltern=P1 * 2)), ("ohne Eltern", sig("versions.json", eltern=[])),
                   ("neu angelegt", sig("versions.json", extra={"status": "added"})),
                   ("umbenannt", sig("versions.json", extra={"status": "renamed", "previous_filename": "x.json"})),
                   ("Liste abgeschnitten", sig(*(["versions.json"] * 300))), ("keine Antwort", None), ("ohne Liste", {"parents": P1})):
        if ist_signier_commit(c):
            f.append("Signier-Commit falsch erkannt: " + was)
    ok_run = {"id": 5, "head_sha": "b" * 40, "status": "completed", "conclusion": "success", "event": "push", "html_url": "u"}
    if gruener_lauf([ok_run], "b" * 40) != "u" or gruener_lauf([ok_run], "c" * 40) or gruener_lauf([ok_run], "b" * 40, 5) or \
            gruener_lauf([dict(ok_run, conclusion="failure")], "b" * 40) or gruener_lauf([dict(ok_run, status="in_progress")], "b" * 40) \
            or gruener_lauf([dict(ok_run, event="schedule")], "b" * 40) or not gruener_lauf([dict(ok_run, event="workflow_dispatch")], "b" * 40):
        f.append("gruener_lauf falsch")
    try:                                                     # one list of signing files for release.py, release_pruefen.py and here
        import release
        import release_pruefen
        if set(SIGNIER_DATEIEN) != set().union(*release.SIGNIER_DATEIEN.values()) or set(SIGNIER_DATEIEN) != set(release_pruefen.SIGNIER_DATEIEN):
            f.append("SIGNIER_DATEIEN: ci_auswahl / release.py / release_pruefen.py nicht gleich")
    except ImportError:
        pass
    # the gate: on main a reduced run is green only for «signier» / «geprueft» (and the job «Signatur» must be green for «signier»)
    f += ergebnis_selbsttest()
    # themes
    e = E("quelle/560_uebersetzungen_de.py", "webcam_bewegung_4_44_0.py", "moveeye_daten_4_44_0.zip", "LANDKARTE.md")
    t("Text in einem Teil", e, web=True, spiele=False, sim=False, simlive=False, hp=False, usb=False, pidienst=False)
    if e["themen"] != {"web", "programm"}:
        f.append("Text in einem Teil: Themen %s statt web, programm" % e["themen"])
    if "kern" not in e["gruppen"] or "daten" in e["gruppen"]:
        f.append("Text in einem Teil: Gruppen %s (kern ja, daten nein)" % e["gruppen"])
    e = E("quelle/639zzz_morse.py")
    if e["themen"] != {"funk", "programm"} or "rechte-2" not in e["gruppen"] or "live" in e["gruppen"]:
        f.append("Morse: Themen %s, Gruppen %s" % (e["themen"], e["gruppen"]))
    e = E("quelle/581_fenster_ansicht.py")
    if not {"fenster", "programm"} <= (e["themen"] or set()):
        f.append("Fenster-Teil: Themen %s" % e["themen"])
    t("Spiel", E("games/wasnun/spiel.js", "games/MoveEye_Spiele_GS1_27.zip"), web=False, spiele=True, sim=False, hp=False, usb=False, pidienst=False)
    for q in ("quelle/320_spielecke.py", "quelle/343_spiel_vergleich_online.py", "quelle/639zzn_fertigspiele.py",
              "quelle/639zzo_spiele_ordnen.py", "quelle/639zzr_schach_fern.py", "quelle/639zzra_gipfeltreffen_fern.py", "quelle/639zzrb_spurlos_fern.py", "quelle/639zzg_fotaq.py"):
        t(q, E(q), spiele=True, sim=False, usb=False)
    for q in ("werkzeuge/spiele_test.py", "werkzeuge/spiel_einbauen.py", "werkzeuge/schach_fern_test.py", "werkzeuge/gipfeltreffen_fern_test.py", "werkzeuge/spurlos_fern_test.py", "werkzeuge/fertigspiele/paket.py",
              "werkzeuge/fertigspiele_test.py", "games/schach/kachel.json"):
        t(q, E(q), web=False, spiele=True, sim=False)
    for q in ("quelle/140_autostart.py", "quelle/397_zusatzdaten_nachladen.py", "quelle/145_selbstheilung.py", "quelle/380_updates.py"):
        t(q, E(q), pidienst=True, spiele=False, usb=False)
    for q in ("werkzeuge/pi_dienst_test.py", "werkzeuge/pakete_bookworm.txt"):
        t(q, E(q), web=False, sim=False, simlive=False, hp=False, spiele=False, usb=False, pidienst=True)
    t("Spiel ohne Pi-Dienst", E("games/wasnun/spiel.js"), pidienst=False)
    t("USB", E("werkzeuge/usb_installer/pruefen.sh"), web=False, usb=True, sim=False, hp=False, spiele=False)
    t("HP", E("werkzeuge/test_runner/dauer.py"), hp=True, web=False, sim=False, usb=False)
    t("Morse-Fenster-Test", E("werkzeuge/morse_fenster_test.py"), web=True, sim=False, spiele=False)
    e = E("werkzeuge/fenster_test.py")                        # trap: must not take the themes of morse_fenster_test.py
    if "funk" in (e["themen"] or set()) or "kern-2" not in e["gruppen"]:
        f.append("fenster_test.py: Themen %s, Gruppen %s (ohne funk, mit kern-2)" % (e["themen"], e["gruppen"]))
    # simulator: scripts -> movement tests; sounds -> no movement tests; Gehäuse -> only the workshop
    bew = {p for p in gd_tests() if thema_gd(p) & {"sim-bewegung"}}
    if not {"roboter_test", "kit_k5_test", "frei_erkunden_test", "person_tempo_test"} <= bew or "werkstatt_v6_test" in bew:
        f.append("THEMA_GD Bewegung: %s" % sorted(bew)[:8])
    e = E("simulator3d/scripts/main.gd")
    t("Simulator-Skript", e, sim=True, simlive=True, web=True, spiele=False, usb=False, pidienst=False)
    if "roboter_test" not in " ".join(p["tests"] for p in e["pakete"]).split():
        f.append("Simulator-Skript ohne roboter_test")
    e = E("simulator3d/klang/regen.ogg")
    t("Simulator-Klang", e, sim=True, simlive=True, pidienst=False)
    gd = " ".join(p["tests"] for p in e["pakete"]).split()
    if any(thema_gd(x) == {"sim-bewegung"} for x in gd) or "parse" not in gd:
        f.append("Simulator-Klang: Bewegungstests oder kein parse: %s" % gd[:6])
    for q in ("hardware/gehaeuse/bau.json", "simulator3d/inhalte/gehaeuse/v6.json"):
        e = E(q)
        gd = " ".join(p["tests"] for p in e["pakete"]).split()
        t("Gehäuse " + q, e, simlive=False, spiele=False, hp=False)
        if e["themen"] != {"gehaeuse"} or any("sim-bewegung" in thema_gd(x) for x in gd) or not gd or \
                not all(x.startswith("werkstatt_") for x in gd):
            f.append("Gehäuse %s: Themen %s, Godot %s (nur werkstatt_*, keine Bewegung)" % (q, e["themen"], gd))
        if "daten-3" not in e["gruppen"] or "kern" in e["gruppen"]:
            f.append("Gehäuse %s: Gruppen %s" % (q, e["gruppen"]))
    t("Doku", E("docs/Sensoren.md"), web=True, sim=False, spiele=False)
    # DruckStudio (eigenständig, nicht MoveEye): nur Thema «druckstudio» -> nur die Grundprüfungen (sein Test steht in basis-2)
    e = E("druckstudio/ds/drucker.py", "druckstudio/tests/druckstudio_test.py", "druckstudio/LIESMICH.md",
          ".github/workflows/druckstudio.yml")
    t("DruckStudio", e, **keins)
    if e["themen"] != {"druckstudio"} or e["gruppen"] or e["pakete"]:
        f.append("DruckStudio: Themen %s, Gruppen %s, Godot %s (nur Thema druckstudio, nichts sonst)" % (e["themen"], e["gruppen"], e["pakete"]))
    if not any("druckstudio/tests/druckstudio_test.py" in x["befehl"] for x in tests_liste() if x["gruppe"] in ci_lauf.IMMER):
        f.append("DruckStudio: Test fehlt in den Grundprüfungen (basis / basis-2)")
    # every part of quelle/ has a decision; the parts that many others use must be «alles» (hint only: LANDKARTE changes)
    for p in sorted(glob.glob(os.path.join(REPO, "quelle", "*.py"))):
        th = themen_quelle(p)
        if th is not None and "programm" not in th:
            f.append("%s: ohne Thema «programm»" % os.path.basename(p))
    # Godot packages: every test exactly once, the long ones first, about 20 jobs for everything
    pk = gd_pakete(None)
    alle_gd = " ".join(p["tests"] for p in pk).split()
    if sorted(alle_gd) != sorted(gd_tests()) or not (1 <= len(pk) <= 24) or pk[0]["s"] < pk[-1]["s"] or \
            any(sorted(p["tests"].split()) != sorted(p["spuren"].replace("|", " ").split()) for p in pk):
        f.append("Godot-Pakete: %d Pakete, %d/%d Tests" % (len(pk), len(alle_gd), len(gd_tests())))
    if gd_pakete(set()) != [] or gd_pakete({"spiele"}) != []:
        f.append("Godot-Pakete ohne Thema nicht leer")
    # web jobs (18.12.2026): every selected group in exactly one job, Spiele only among themselves, ~9 jobs for everything
    for gs, th in ((WEB + SPIELE, None), (["kern", "rechte-2", "spiele-1"], {"funk", "programm"}), (["daten-3"], {"gehaeuse"})):
        wj = web_jobs(gs, th)
        flach = [g for j in wj for g in j.split(",")]
        if sorted(flach) != sorted(gs) or any(len({g in SPIELE for g in j.split(",")}) > 1 for j in wj) or \
                any(j.split(",")[0] in SPIELE and not j.startswith("spiele") for j in wj):
            f.append("Web-Jobs %s: %s" % (gs, wj))
    if not (6 <= len(web_jobs(WEB + SPIELE, None)) <= 15):
        f.append("Web-Jobs für alles: %d (erwartet 6-15)" % len(web_jobs(WEB + SPIELE, None)))
    if spuren_s([5, 4, 3, 3], 2) != 8 or spuren_s([], 3) != 0:
        f.append("spuren_s falsch")
    if wanduhr([(0, 10)] * 21, 20, 0) != 20 or wanduhr([(0, 5), (1, 3)], 20, 0) != 5 or wanduhr([(0, 5)], 20, 0.5) != 5.5:
        f.append("Wanduhr falsch")
    # reasons: every skipped unit says why, with «[voll]» and the nightly run
    g = E("quelle/560_uebersetzungen_de.py")["grund"]
    if not all("übersprungen" not in v and "[voll]" in v and "Nachtlauf" in v for v in g.values()) or \
            set(g) != {"spiele", "sim", "simlive", "hp", "usb", "pidienst"}:
        f.append("Grund ohne «[voll]» / Nachtlauf: %s" % g)
    if "kern-2" not in WEB or "basis-2" in WEB or len(set(WEB + SPIELE)) != len(WEB + SPIELE):
        f.append("Gruppen: %s" % WEB)
    da = {x["gruppe"] for x in tests_liste()}
    if set(WEB + SPIELE) - da:
        f.append("Gruppen ohne Test in ci_tests.txt: %s" % sorted(set(WEB + SPIELE) - da))
    try:                                                     # the HP test way knows the same groups
        import hp_helfer
        if set(hp_helfer.GRUPPEN_HP) != set(ci_lauf.GRUPPEN) - {"simlive", "pidienst", "hand"}:
            f.append("hp_helfer.GRUPPEN_HP passt nicht zu ci_lauf.GRUPPEN: %s" % hp_helfer.GRUPPEN_HP)
    except ImportError:
        pass
    # every theme of THEMA_WORT / THEMA_PFAD / THEMA_GD is a theme of ci_lauf.py
    benutzt = set(THEMA_WORT) | {x for _m, th in THEMA_PFAD + THEMA_GD for x in th} | {"programm", "pidienst"}
    if benutzt - set(ci_lauf.THEMEN):
        f.append("Themen ohne Eintrag in ci_lauf.THEMEN: %s" % sorted(benutzt - set(ci_lauf.THEMEN)))
    # ci.yml (when it is there): the fallback list of the web matrix = all web groups
    yml = os.path.join(REPO, ".github", "workflows", "ci.yml")
    if os.path.isfile(yml):
        text = open(yml, encoding="utf-8").read()
        m = re.search(r"needs\.auswahl\.outputs\.web_jobs \|\| '(\[.*?\])'", text)
        if not m or json.loads(m.group(1)) != WEB + SPIELE:
            f.append("ci.yml: Ersatzliste der Web-Gruppen ist nicht %s" % json.dumps(WEB + SPIELE))
        m = re.search(r"gruppe: (\[.*?\])\s*# basis", text)
        if not m or json.loads(m.group(1)) != ci_lauf.IMMER:
            f.append("ci.yml: Matrix «moveeye» ist nicht %s" % json.dumps(ci_lauf.IMMER))
    for name in CHECKOUT_DATEIEN:                            # a hanging checkout is stopped and repeated once (25.12.2026)
        yml = os.path.join(REPO, ".github", "workflows", name)
        if os.path.isfile(yml):
            f += ["%s: %s" % (name, x) for x in checkout_fehler(open(yml, encoding="utf-8").read())]
    gut = ("    steps:\n      - name: Quelltext holen\n        id: quelltext\n        uses: actions/checkout@v4\n        timeout-minutes: 6\n"
           "        continue-on-error: true\n        with:\n          ref: x\n      - name: beenden\n"
           "        if: steps.quelltext.outcome == 'failure'\n        run: pkill -9 '^git' || true\n      - name: nochmals\n"
           "        if: steps.quelltext.outcome == 'failure'\n        uses: actions/checkout@v4\n        timeout-minutes: 10\n"
           "        with:\n          ref: x\n      - run: true\n")
    if checkout_fehler(gut):
        f.append("checkout_fehler: guter Fall ist rot: %s" % checkout_fehler(gut))
    for was, schlecht in (("ohne Wiederholung", gut.split("      - name: nochmals")[0]),
                          ("altes git läuft weiter", gut.replace("pkill -9 '^git' || ", "")),
                          ("nackt", "    steps:\n      - uses: actions/checkout@v4\n"),
                          ("anderer Stand", gut[::-1].replace("x :fer", "y :fer", 1)[::-1]),
                          ("zweites Mal verschluckt", gut.replace("minutes: 10\n", "minutes: 10\n        continue-on-error: true\n")),
                          ("ohne Grenze", gut.replace("        timeout-minutes: 6\n", ""))):
        if schlecht == gut or not checkout_fehler(schlecht):
            f.append("checkout_fehler übersieht: " + was)
    for x in f:
        print("FEHLER: " + x)
    print("ci_auswahl Selbsttest: %s" % ("OK" if not f else "%d Fehler" % len(f)))
    return 1 if f else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auswahl", action="store_true")
    ap.add_argument("--ergebnis", action="store_true")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--dateien", nargs="*", default=None)
    ap.add_argument("--simulieren", type=int, default=0)
    ap.add_argument("--integration", type=int, default=0)
    ap.add_argument("--gd-pakete", action="store_true")
    ap.add_argument("--themen", default=None, help="für --gd-pakete (Standard: Umgebung CI_THEMEN; leer / «alle» = alles)")
    ap.add_argument("ref", nargs="?", default="origin/main")
    a = ap.parse_args()
    if a.auswahl:
        return auswahl()
    if a.gd_pakete:
        return gd_pakete_ausgeben(a.themen if a.themen is not None else os.environ.get("CI_THEMEN", ""))
    if a.ergebnis:
        return ergebnis()
    if a.selbsttest:
        return selbsttest()
    if a.simulieren:
        return simulieren(a.simulieren, a.ref)
    if a.integration:
        return integration_simulieren(a.integration, a.ref)
    if a.dateien is not None:
        ausgeben(entscheiden("refs/heads/real-x", "push", False, a.dateien))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
