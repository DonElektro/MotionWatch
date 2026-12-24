# MoveEye (früher Motion Watch) – Hinweise für Claude

**Interne Regeln und Notizen des Besitzers: zuerst die private Seite claude.ai/artifact/WiCPgjkniA3TEhxwVwhHUU mit dem Artifact-Tool lesen (action read).**

Raspberry-Pi-5-Gerät zur Wildtier- und Personenwarnung beim Camping (Schwenk-/Neigekopf, KI-Erkennung, Wärmebild,
Push-Nachrichten). Einrichtung: `docs/Einrichtung_Raspberry_Pi.md`, Gehäuse: `hardware/gehaeuse/LIESMICH.md`.
Diese Datei ist die Kurzfassung; die Einzelheiten stehen in `docs/regeln/` (gleich verbindlich, bei Widerspruch gilt diese Datei).

## Die wichtigsten Regeln

**Sicherheit**
1. Keine Passwörter, privaten ntfy-Themen, Schlüssel oder Zugangsdaten in Dateien, Commits oder geteilte Pakete.
2. Der Signierschlüssel (`MotionWatch_Signierschluessel.txt`) liegt nur beim Besitzer: nie ins Repository, nie ausgeben,
   nur als **Pfad** an `release.py` geben. Signieren nur lokal, nie im CI.

**Veröffentlichen und CI**
3. Veröffentlichen **nur über `python3 werkzeuge/release.py`** (alle drei Spuren; vorher `--probe`). Es hält beim ersten Rot hart an.
   Nie Befehle mit «;» an einen Push hängen. Veröffentlichte Dateien nie neu bauen – Änderungen brauchen eine neue Nummer.
4. **Nie ohne grünes CI genau des gemeldeten Commits veröffentlichen:** mit **MoveEye** (auch zusammen mit einer anderen Spur) nur
   nach **vollem** CI; reine **Sim-, Gehäuse-, Werkzeug- (`--spur keine`) und Text-Releases** genügt grünes CI **nach Thema**
   (betroffene Gruppen + Grundprüfungen; `release.py` prüft die Art). Auf main danach nur Grundprüfungen + Signatur, ALLES jede
   Nacht (Besitzer 13.12.2026). **Je Spur eine Version unterwegs**, veröffentlicht
   wird nacheinander, nie beide im selben Lauf; die nächste darf vorbereitet werden (Besitzer 23./24.12.2026).
5. **Volles CI nur für MoveEye und erst, wenn der Vorgänger derselben Spur veröffentlicht ist:** ein Zweig, dessen Nummer von einem anderen Release
   abhängt, testet bis dahin nur nach Thema (ohne «[voll]»); nach dem Merge von `origin/main` dann das volle CI. Sim / Gehäuse /
   Werkzeuge / Texte: kein «[voll]» nötig. **Höchstens 2 volle CI-Läufe gleichzeitig** (GitHub rechnet nur ~20 Jobs parallel).
   **Bündeln** (Besitzer 15.12.2026): Kleine MoveEye-Änderungen werden gesammelt und gemeinsam mit EINEM vollen CI veröffentlicht,
   statt jede einzeln. Ausnahme: Der Besitzer sagt ausdrücklich, dass er es schnell braucht («schnell») → eigenes Release sofort.
   **Betroffene Tests zuerst** (Besitzer 23.12.2026): vor jedem vollen CI `git push origin HEAD:vor-<name>` (Workflow «Vorlauf»: nur die
   Tests, die `werkzeuge/betroffen.py` nennt), Rotes beheben, erst dann einmal «[voll]». Der Vorlauf ersetzt das volle CI nie.
   **Zweite grosse Prüfung** (Besitzer 23.12.2026, 13:16; für Versionen nach 5.25.0): «Hat eine MoveEye-Version ihre grosse Prüfung
   bestanden und ist seither nur der schon veröffentlichte Simulator dazugekommen, genügen vor dem Veröffentlichen alle
   Grundprüfungen und alle Tests, in denen MoveEye und Simulator zusammenarbeiten; in jedem anderen Fall läuft nochmals alles.»
   (`ci_auswahl.py` erkennt es selbst, Art «kurz»; `release.py` prüft es nach.)

**Nichts verlieren**
6. **Nichts entfernen ohne Nachfrage:** Funktionen, Schalter, Menüpunkte, Dateien oder Inhalte nur nach ausdrücklicher Zustimmung
   des Besitzers entfernen.
7. **Bau-Infos:** Ändern sich Hardware oder Software so, dass die Bau-Infos betroffen sind (`hardware/gehaeuse`, Teile-, Einkaufs-,
   Verkabelungsplan, Pinout / Stromlaufplan, Montage, Inbetriebnahme), jedes Mal fragen, ob sie nachgezogen werden sollen – nie
   automatisch (Prüfung: `werkzeuge/bau_pruefen.py`).

**Bearbeiten**
8. **Bearbeitet wird nur in `quelle/`** (rund 400 Teile), nie in der gebauten Datei `webcam_bewegung_X_Y_Z.py`. Jede Änderung =
   neue Version: `python3 werkzeuge/bauen.py --neue-version "Was neu ist" --stufe fehler|funktion|gross` (oder `--version X.Y.Z`).
   Wo was steht: `LANDKARTE.md`, `quelle/THEMEN.md`; Kopf eines Teils (`#@`-Zeilen) nachziehen.
9. **Listen statt Hüllen:** neue Routen, Seiten-Filter, Einstellungs-Umzüge, Rollen, Text-Auswahl und Tier-Haken eintragen
   (`ROUTE_HOOKS`, `PAGE_FILTERS`, `CFG_MIGRATIONS`, `ROLE_HOOKS` / `ROLE_NEXT`, `TEXT_CHOICE_HOOKS` / `…FILTERS`, `ANIMAL_HOOKS`),
   keine bestehende Funktion umhüllen. Code aus der Zusatz-ZIP umhüllt nie Schutz / Alarm.
10. **Sprachen und Oberflächen:** jeder neue Text in **de / fr / it / rm / en** (`hx_register`); Webseite **und** Desktop-Fenster
    anpassen; Anleitung ergänzen; gleiches Aussehen und gleiche Menüstruktur in MoveEye und Simulator (Abweichungen melden);
    jede Seite / Vorschau braucht einen sichtbaren «×» (Vollbild-Browser ohne Zurück-Taste); Untermenüs nur in der gemeinsamen
    Hülle (`window.MWFX`).

**Arbeitsweise** (Besitzer 13.12.2026)
11. **Einfach zuerst, Probleme sofort:** Vorschläge beginnen mit «Einfachste Lösung: …» + Aufwand, dann «Mögliche Probleme: …».
    Nichts Kompliziertes, wenn es einfach geht. Merkst du ein mögliches Problem (auch mitten in der Arbeit), sofort melden – mit
    Vorschlag. Nie still abweichen: wird etwas einfacher oder komplizierter als gewünscht, vorher melden und begründen.
12. **«Fertig» heisst umgesetzt und durchgeklickt:** kontrolliert wird immer, nur das Neue / Geänderte – ein Skript klickt in einem
    Durchgang durch (`python3 werkzeuge/durchklicken.py --seiten /a,/b`; Handy + iPad, direkt und in der MoveEye-Hülle, meldet nur
    Funde, Grenzwerte in `werkzeuge/durchklicken_grenzen.json`; Vorlagen von aussen: `--html DATEI`), wenige Minuten. Die Bilder prüfen Helfer und Integrator;
    der Besitzer sieht sie nicht und hört nur von Problemen.

**Sprache:** Deutsch (Schweiz, «ss» statt «ß»), kurz und verständlich.

## Name

**MoveEye** (ab 2.96.0; Logo E6a-4: Sichtfeld, Auge unten, gehende Person in Erkennungs-Ecken). In allen sichtbaren Texten «MoveEye»;
interne Namen bleiben (Dateien `webcam_bewegung_*.py`, Ordner `~/.config/motionwatch/`, Repository, `"app": "Motion Watch"` in
Protokollen wie versions.json und der Geräte-Suche, Basic-Realm ab 2.98.19 «MoveEye»). Der Bereich `/tausch` heisst am Bildschirm
«Digitaler Rucksack».

## Wo die Einzelheiten stehen

| Thema | Datei |
|---|---|
| Software: `quelle/`, Köpfe, Sprachen, Web / Fenster, Einstellungen, Untermenüs, Schliessen-Knopf, Prüfstand | `docs/regeln/Software.md` |
| Versionierung: drei Spuren (MoveEye · Sim · Gehäuse), Zählen, Verträglichkeit, Simulator-Anhang, Zusatzdatei (ZIP), Brücke, Grösse | `docs/regeln/Versionierung.md` |
| Release-Ablauf: `release.py`, Veröffentlichtes nie neu bauen, CI an den Commit binden, je Spur, Projektschalter | `docs/regeln/Release.md` |
| Testen, CI in Gruppen / nach Thema, schnellere Releases, Release in zwei Stufen, HP-Testweg | `docs/regeln/Testen_CI.md` |
| Eingang (Einsendungen), Aufträge an den Pi-Claude | `docs/regeln/Eingang_Auftraege.md` |
| Regeln für Claude Code auf dem Pi | `CLAUDE_PI.md` (bei Regeländerungen hier dort mitziehen) |

## Kurz: Versionen und Release

- Drei Spuren mit eigener Nummer, Berichte immer mit Vorsilben: «MoveEye 4.78.2 · Sim 3.97.1 · Gehäuse 6.3.2»
  (`python3 werkzeuge/versionen.py --spuren`). Neue Funktion = zweite Zahl +1, Fehlerkorrektur = dritte Zahl +1. Keine Nummer wird je kleiner.
- Pro Hauptversion X.Y nur die neueste Datei, höchstens 10 Hauptversionen; die Brücke `webcam_bewegung_3_0_2.py` bleibt für immer.
  Programmdatei und `moveeye_daten_X_Y_Z.zip` gehören immer zusammen ins Repository.
- Release: `release.py --zweig real-x --commit <gemeldeter Commit> --schluessel <Datei>` (Gehäuse ohne Schlüssel, nur Werkzeuge
  `--spur keine`). Lokales `main` vorher gleich `origin/main`.

## Kurz: Testen

- Vor jeder Auslieferung: `python3 webcam_bewegung_X_Y_Z.py --self-test .`, `python3 werkzeuge/bauen.py --pruefen`.
- Schwere Tests laufen auf GitHub («CI»): pushen und mit `werkzeuge/ci_status.sh <commit> --warten --fehler` warten statt lokal
  rechnen. Neuer Test = eine Zeile in `werkzeuge/ci_tests.txt`. Bildtests (Playwright, Live-Läufe) nur bei sichtbaren Änderungen.
- Bei jedem «St» und vor jedem Release: neue Einsendungen in `eingang/` und `einsendung/…`-Zweige unter «Wartet auf dich» melden.

## Hardware

Pi 5, Camera Module 3 NoIR, Waveshare Thermal-90 (SPI0, I2C 0x40, GPIO 7/23/24, Treiber pysenxor – noch nicht mit echtem Modul getestet),
2 × MG90S an PCA9685 (I2C 0x41; Kanal 0 Pan, 1 Tilt; 2/3 Licht weiss / IR über MOSFET, nur ein/aus; 4 IR breit; 5–7 Status-LED;
8–10 Lade-LED RGB), USB-Mikrofon, USB-Soundkarte + PAM8403 + Lautsprecher oder Bluetooth.
Akku: Geekworm X1206 V2.0 (4 × 21700, MAX17043 I2C 0x36; **GPIO 6 und 16 gehören der Platine**, MoveEye liest sie nur); weiter
erkannt: Waveshare UPS HAT (E) (0x2D), ältere UPS HAT mit INA219 (0x42); optional INA219 Solar (0x44).
GPIO (BCM): Taste «Schutz» 12, «Alarm quittieren» 26, Lade-LED 13, Relais 22, PIR 5, DS18B20 4, Zusatztasten ab 4.79.0 ab Werk
25 / 20 / 21 / 19. Zentrale Liste der belegten Pins (ab 4.79.0): `gpio_belegt()`; Übersicht: `hardware/gehaeuse/Dokumente/Verkabelung/MoveEye_Pinout_Pi5.jpg`
und `…/MoveEye_Stromlaufplan.jpg` (`…/LIESMICH.md`).
Gehäuse: `hardware/gehaeuse/` (v6 Standard). Push über ntfy (App «NTFY me», Server ntfy-me.com). Fernzugriff über Tailscale.

## Simulator

- **MoveEye Sim** (3D, Godot) im Ordner `simulator3d/`. Der alte Python-Simulator ist ab 3.27.0 entfernt; in `simulator/` bleibt
  die Schnittstelle für eigene Simulatoren (`motionwatch_sim_interface.py`, `Simulator_Schnittstelle.md`, `EIGENEN_SIMULATOR_ANBINDEN.md`).
- **Daten aus dem Simulator:** nur bildbezogene, kartenunabhängige Daten für die Erkennung sammeln (Bilder mit Rahmen, Reaktionszeit
  nach Abstand/Haltung/Licht). Kartengebundenes (Schleichwege) immer mit Szene speichern und nur dort abspielen.

## Rückmeldungen aus den Testläufen

- Testlauf-Berichte (ZIP aus MoveEye) liegen in `feedback/` oder kommen als Anhang.
- Vor Arbeiten an der Erkennung: neue Berichte in `feedback/` lesen (JSON und Bilder), daraus Verbesserungen ableiten, danach nach
  `feedback/erledigt/` verschieben. Siehe `feedback/README.md`. Prüfstand vor und nach Änderungen an der Erkennung (`docs/regeln/Software.md`).
