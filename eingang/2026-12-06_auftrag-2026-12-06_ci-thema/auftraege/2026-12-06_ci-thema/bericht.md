# Bericht Auftrag 2026-12-06_ci-thema

## Geändert
- **Zwischenstand des Helfers** (Zweig real-ci-thema) übernommen und unverändert weiterverwendet: `werkzeuge/ci_tests.txt`
  (Spalte «Themen», Gruppen basis/basis-2, kern…kern-5, rechte/rechte-2, live/live-2, daten…daten-3), `werkzeuge/ci_lauf.py`
  (`--themen` / `CI_THEMEN`), `werkzeuge/ci_dauer.json`. In ci_tests.txt nur den Kopf (Namen der Tabellen) und den Jobnamen
  «Simulator · Testliste» → «Simulator · Pakete» nachgeführt.
- **`werkzeuge/ci_auswahl.py`** – Auswahl nach Thema:
  - quelle/: `KERN_QUELLE` = alles (010 012 020 030 040 050 060 070 072 090 110 120 130 135 141 180 250 285 290 300 340 390 410 415
    420 450 500 510 550 552 570 578 639i 640 – Rahmen oder in LANDKARTE von ≥ ~20 Teilen gebraucht); sonst die Wörter im Namen
    (`THEMA_WORT`, z. B. `uebersetzungen` = web, `fenster` = fenster, `morse` = funk); kein bekanntes Wort = alles; jeder Teil
    dazu «programm»; Start/Update/Server-Teile dazu «pidienst»; `000_kopf_aenderungen` = nur «programm».
  - andere Pfade (`THEMA_PFAD`): simulator3d/scripts, *.tscn, project.godot, modelle = simulator + sim-bewegung; übriges
    simulator3d = simulator; `simulator3d/inhalte/gehaeuse/` und `hardware/` = nur gehaeuse; games/ = spiele; usb_installer = usb;
    hp, test_runner, beilagen_linux = hp; docs/*.md = rucksack; ein geänderter `werkzeuge/*_test.py` = Themen seiner Zeile
    (gesucht mit `werkzeuge/` davor, Falle fenster_test/morse_fenster_test abgedeckt); andere Werkzeuge (bauen.py …) = alles.
  - Gebaute Datei, `moveeye_daten_*.zip`, `LANDKARTE.md`, Prüfstand-Ergebnisse usw. lösen allein nichts aus; `CLAUDE.md` auch nicht.
  - Immer ALLES: main (+ Nachtlauf), integration, real-integrator-mw, CI-Dateien, «[voll]», von Hand mit Haken, unbekannter
    Vergleich, jede Datei ohne sichere Zuordnung. «Derselbe Commit läuft schon auf main» = nur Grundprüfungen (wie bisher).
  - Einheiten neu: web, spiele, sim (Godot-Pakete), **simlive** (eigene Einheit, nur Thema simulator), hp, usb, pidienst.
    Zusammenfassung mit «übersprungen, weil …» je Einheit, je Web-Gruppe und je Godot-Test.
  - `--gd-pakete`: Godot-Tests der Themen (`THEMA_GD`: roboter*/kit_*/frei_erkunden/person_tempo = sim-bewegung,
    werkstatt_* = gehaeuse + simulator, sonst simulator) in Pakete von ~10 Min., die langen zuerst (alles: 78 Tests → 17 Pakete,
    längstes = roboter_test allein ~11:40).
  - `--simulieren N` / `--integration N`: Wanduhr vorher/nachher mit ci_dauer.json und 20-Job-Grenze (+0.5 Min. Runner-Start je Job).
  - Selbsttest stark erweitert (Thema-Zuordnung, unklar → alles, main/integration/real-integrator-mw → alles, Gehäuse-JSON →
    nur werkstatt_*-Tests, gebaute Datei allein → nichts, Pakete vollständig, ci.yml-Matrix-Listen, hp_helfer-Gruppen).
- **`.github/workflows/ci.yml`**: moveeye = Matrix basis/basis-2; Auswahl gibt `themen` (→ `CI_THEMEN` der Web-Jobs) und
  `simlive` aus; Ersatzliste der Web-Matrix mit allen neuen Gruppen; ffmpeg in jeder Web-Gruppe ausser spiele-*; Karten-Cache
  für alle daten*; «Simulator · Pakete» (früher «Testliste») rechnet die Pakete; «Simulator · <Paket>» führt die Tests eines
  Pakets nacheinander aus (bis 3 Versuche je Test im Zeitbudget 43/45 Min., roter Test stoppt die anderen nicht, Tabelle in
  der Zusammenfassung), wird bei leerer Liste übersprungen; sim-live nur bei `simlive`. «Ergebnis» bleibt der eine Haken.
- **`werkzeuge/hp_helfer.py`**: GRUPPEN_HP / WEB mit allen neuen Gruppen, `--themen` in hp_test.txt erlaubt (nur a-z , -),
  Standardplan läuft basis + basis-2 und gibt die Themen der Auswahl weiter; Selbsttest erweitert.
- **CLAUDE.md**: «CI in Gruppen» neu geschrieben; im Abschnitt «Schnellere Releases» den Punkt «integration» angepasst
  (jetzt wieder immer alles – sonst hätte er dem neuen Abschnitt widersprochen).

## Tests
- `python3 werkzeuge/ci_lauf.py --pruefen`: OK (150 Tests, 18 Gruppen, 4 von Hand).
- `python3 werkzeuge/ci_auswahl.py --selbsttest`: OK. `python3 werkzeuge/hp_helfer.py --selbsttest`: OK. py_compile OK.
- YAML lädt; `bash -n` für jeden run-Block ohne `${{ }}` OK.
- Paket-Schleife des Jobs «Simulator · <Paket>» lokal mit Ersatz-Godot: parse + grüner + roter Test → rot bleibt rot, die
  anderen laufen, Tabelle stimmt.
- `ci_lauf.py --gruppe daten --themen funk`: alle 5 Tests «übersprungen, weil …», Exit 0.
- Torwächter «Ergebnis» mit nachgestellten needs: Morse-Änderung grün mit Gründen; fehlender Web-Job → rot.
- `--simulieren 20` (origin/main): Arbeitszweig im Mittel **vorher ~28 Min. → nachher ~18 Min.** (geschätzt); «alles»
  31 → 28 Min. `--integration 10`: vorher ~27, nachher ~30 Min. (integration jetzt immer alles); dieselben Änderungen auf
  einem Arbeitszweig ~16 Min.
- NICHT getestet: ein echter Lauf auf GitHub (macht der Koordinator), Godot selbst, die Web-Tests selbst.

## Offen / Fragen
- **Nicht lokal committet:** `git commit` scheiterte (keine Git-Identität auf dem Pi; eine einmalige Identität mit `-c` war
  ohne Freigabe gesperrt). Alles liegt im Arbeitsbaum auf Zweig `arbeit/ci-thema` (teils gestaged) – bitte so einsenden.
- **Schätzung vs. Messung:** das Modell schätzt «alles vorher» auf ~31 Min., gemessen waren ~50. Die Wartezeiten von GitHub sind
  grösser als im Modell; die Zahlen taugen zum Vergleichen, nicht als Zusage. Der erste echte Lauf zeigt es.
- **570_fenster** ist nach Vorgabe ein «_fenster»-Teil, aber von 85 Teilen gebraucht (App) → ich habe ihn zu den Kern-Teilen
  (alles) genommen. Ebenso 340_spiele_seiten und 578_sicher (≥ 20 Nutzer). Passt das?
- **Modelle (`simulator3d/modelle/`)** lösen auch die Bewegungstests aus (Roboter/Figuren) – vorsichtiger als «nur scripts/Szenen».
  Klang, Texturen, Shader usw. = nur simulator. OK so?
- **werkstatt_*.gd** haben Thema gehaeuse UND simulator (sonst liefen sie bei Skript-Änderungen nicht). OK?
- **«derselbe Commit läuft schon auf main»** bleibt auch auf integration / real-integrator-mw = nur Grundprüfungen (der
  Lauf auf main prüft alles). Falls integration auch dann alles rechnen soll: in `entscheiden()` die Reihenfolge tauschen.
- **versions.json, requirements.txt, pruefstand/*.py, werkzeuge/three/, docs/icons** haben kein Thema → alles (im Zweifel).
- Die Wort-Tabelle ist eine Heuristik: ein neuer Teil mit nur unbekannten Wörtern läuft «alles» (sicher), einer mit einem
  bekannten und einem fachfremden Wort kann zu wenig auslösen – main und Nachtlauf prüfen danach immer alles.
- `werkzeuge/werkstatt_solo_test.py` (Kopfkommentar) nennt noch den Job «Simulator · Testliste» – nicht in meiner Dateiliste,
  darum nicht geändert.
- Der Job «Simulator · Pakete» braucht für die Pakete `ci_lauf.py` und `ci_tests.txt` (sparse checkout werkzeuge – vorhanden).
