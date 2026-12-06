# Auftrag: CI schneller – Auswahl nach Thema, kleinere Gruppen, Godot-Pakete

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 15.00
- **Dateien:** `werkzeuge/ci_tests.txt`, `werkzeuge/ci_lauf.py`, `werkzeuge/ci_auswahl.py`, `werkzeuge/ci_dauer.json`,
  `.github/workflows/ci.yml`, `werkzeuge/hp_helfer.py`, CLAUDE.md (Abschnitt «CI in Gruppen»). NICHT: `quelle/`, Simulator-Skripte,
  andere Workflows.

## Start (zuerst!)

1. `python3 werkzeuge/einsendung_holen.py --zweig real-ci-thema werkzeuge/ci_tests.txt werkzeuge/ci_lauf.py werkzeuge/ci_dauer.json`
   – Zwischenstand eines Helfers (ci_tests.txt mit Spalte «Themen» und neuen Gruppen basis/basis-2, kern…kern-5, rechte/rechte-2,
   live/live-2, daten…daten-3; ci_lauf.py filtert nach `CI_THEMEN` / `--themen`; ci_dauer.json = Sekunden je Test).
   Vergleichen: `git diff origin/main -- werkzeuge/ci_tests.txt werkzeuge/ci_lauf.py`.
2. Bericht früh anlegen (`auftraege/2026-12-06_ci-thema/bericht.md`) und laufend nachführen.

## Was (Entscheide des Besitzers 06.12.2026)

Ziel: ein CI-Lauf auf einem Arbeitszweig ~15–25 Min. statt ~50.
1. **Auswahl nach Thema** in `ci_auswahl.py`: Zuordnung Datei → Thema. `quelle/` nach Nummer/Name (Kern-Teile wie 010/020/410/450/
   500/550/640 = alles; `_uebersetzungen_` = web; `_fenster` = fenster …), `simulator3d/scripts|szenen` = simulator,
   `simulator3d/inhalte/gehaeuse/` und `hardware/` = **nur** gehaeuse, `games/` = spiele usw. **Eine Datei ohne sichere Zuordnung → alles.**
   Gebaute Datei, `moveeye_daten_*.zip`, `LANDKARTE.md` lösen allein nichts aus (sie ändern sich bei jeder quelle-Änderung mit).
   Immer laufen: Grundprüfungen (Bau, Selbsttest, Update, Versionen) und basis/basis-2.
   **Immer ALLES:** main, Nachtlauf, `integration`, der Release-Zweig `real-integrator-mw`, Änderungen an CI-Dateien, «[voll]».
   Übersprungenes mit «übersprungen, weil …» in der Zusammenfassung.
2. **Godot-Tests bündeln:** heute 77 eigene Jobs → die Grenze von ~20 gleichzeitigen Jobs (öffentliches Repo) staut alles (roboter_test
   startete erst nach Minute 29). Kurze Tests zu Paketen von ~10 Min. (ca. 20 Jobs), die langen zuerst; Zuordnung `roboter*`/`kit_*`/
   `frei_erkunden`/`person_tempo` = sim-bewegung, `werkstatt_*` = gehaeuse. Bei leerer Liste den Job überspringen. `sim-live` nur
   bei Thema simulator.
3. **ci.yml:** `moveeye` als Matrix basis/basis-2, Ausgabe `themen` der Auswahl an die Web-Jobs (`CI_THEMEN`), neue Gruppen in der
   Matrix, `ffmpeg` in allen Web-Gruppen ausser spiele laden (Tests dürfen frei zwischen Gruppen wandern). Job «Ergebnis» bleibt
   der eine Haken.
4. `hp_helfer.py` (GRUPPEN_HP / WEB und Selbsttest) und CLAUDE.md «CI in Gruppen» nachziehen.
5. `python3 werkzeuge/ci_auswahl.py --selbsttest` erweitern: Thema-Zuordnung, unklar → alles, main/integration/real-integrator-mw →
   alles, Gehäuse-JSON → keine Bewegungstests, gebaute Datei allein → nichts extra. `--simulieren 20` / `--integration 10` rechnen
   mit ci_dauer.json und der 20-Job-Grenze die Wanduhr vorher/nachher.

Fallen: `ci_auswahl.py` importiert `ci_lauf` und prüft `"kern-2" in WEB`; Teilnamen wie `fenster_test.py` treffen auch
`morse_fenster_test.py` → immer mit `werkzeuge/` davor suchen.

## Wie testen

`python3 werkzeuge/ci_lauf.py --pruefen`, `python3 werkzeuge/ci_auswahl.py --selbsttest`, `--simulieren 20`, `--integration 10`;
YAML prüfen (`python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/ci.yml'))"`). Der echte Lauf passiert danach
auf GitHub (Koordinator).

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_ci-thema` · Kosten $5.8676 · 06.12.2026 20:57
