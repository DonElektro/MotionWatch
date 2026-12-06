# Einsendung: auftrag-2026-12-06_ci-thema

- **Was:** Ergebnis des Auftrags «CI schneller – Auswahl nach Thema, kleinere Gruppen, Godot-Pakete» (`auftraege/2026-12-06_ci-thema/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.43.1 · Entwickler-Kopie auf Commit 19009e6 (06.12.2026 20:40)
- **Ergebnis:** fertig
- **Kosten:** $5.8676 (Schätzung von Claude Code) · Budget $15.00 · Dauer 17 Min. · Runden 123
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_ci-thema/`

## Dateien

- `.github/workflows/ci.yml`
- `CLAUDE.md`
- `auftraege/2026-12-06_ci-thema/bericht.md`
- `werkzeuge/ci_auswahl.py`
- `werkzeuge/ci_dauer.json`
- `werkzeuge/ci_lauf.py`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/hp_helfer.py`

## Bericht von Claude Code

# Bericht Auftrag 2026-12-06_ci-thema

Die Auswahl nach Thema, die Godot-Pakete und die neue `ci.yml` sind fertig und lokal geprüft. Die Schätzung sagt für einen Arbeitszweig etwa **28 → 18 Min.** voraus. Nicht getestet ist der echte Lauf auf GitHub; den macht der Koordinator.

**Wichtig: nichts ist committet.** Auf dem Pi fehlt eine Git-Identität, und ein Commit mit einer einmaligen Identität (`-c`) wurde ohne Freigabe gesperrt. Alle Änderungen liegen gestaged auf dem Zweig `arbeit/ci-thema` (nicht main) und müssen so eingesendet werden.

## Geändert
- **Zwischenstand des Helfers** (`real-ci-thema`) übernommen: `ci_tests.txt`, `ci_lauf.py` und `ci_dauer.json`. In `ci_tests.txt` habe ich nur den Kopf und den alten Jobnamen nachgeführt.
- **`werkzeuge/ci_auswahl.py`**:
  - **Thema je Datei:**
    - `quelle/`: Kern-Teile (`KERN_QUELLE`) lösen alles aus. Die übrigen Teile bekommen ihr Thema über die Wörter im Namen (`THEMA_WORT`); kennt die Tabelle kein Wort im Namen, läuft alles.
    - Andere Pfade stehen in `THEMA_PFAD`; Gehäuse-Dateien lösen nur gehaeuse aus.
    - Ein geänderter Test bekommt die Themen seiner Zeile in `ci_tests.txt`. Gesucht wird mit `werkzeuge/` davor, damit `fenster_test.py` nicht `morse_fenster_test.py` trifft.
  - **Allein lösen nichts aus:** gebaute Datei, `moveeye_daten_*.zip` und `LANDKARTE.md`.
  - **Immer alles:** main (auch Nachtlauf), integration, `real-integrator-mw`, CI-Dateien, «[voll]» und jede Datei ohne sichere Zuordnung.
  - **Godot-Pakete:** `--gd-pakete` legt alle 78 Tests in 17 Pakete von ~10 Min., die langen zuerst.
  - **Schätzung:** `--simulieren` und `--integration` rechnen die Wanduhr vorher/nachher mit der 20-Job-Grenze.
  - **Selbsttest** stark erweitert.
- **`ci.yml`:**
  - `moveeye` läuft als Matrix basis/basis-2.
  - Die Web-Jobs bekommen die Themen der Auswahl als `CI_THEMEN`; die Matrix kennt alle neuen Gruppen.
  - ffmpeg gibt es in allen Web-Gruppen ausser spiele.
  - Godot-Tests laufen in Paketen; bei leerer Liste wird der Job übersprungen.
  - `sim-live` läuft nur beim Thema simulator.
  - «Ergebnis» bleibt der eine Haken.
- **`hp_helfer.py`:** alle neuen Gruppen, `--themen` in `hp_test.txt` erlaubt, Standardplan mit basis-2 und den Themen der Auswahl, Selbsttest erweitert.
- **CLAUDE.md:** «CI in Gruppen» neu geschrieben. Zusätzlich habe ich im Abschnitt «Schnellere Releases» den Punkt zu integration angepasst, weil er sonst dem neuen Abschnitt widersprochen hätte.

## Tests
- `ci_lauf.py --pruefen`, `ci_auswahl.py --selbsttest`, `hp_helfer.py --selbsttest` und `py_compile` laufen fehlerfrei durch. Die YAML lädt, und `bash -n` meldet keinen Fehler in den Shell-Blöcken.
- **Paket-Job mit Ersatz-Godot:** ein roter Test bleibt rot, die anderen Tests laufen weiter, die Tabelle stimmt.
- **Überspringen:** `ci_lauf.py --gruppe daten --themen funk` überspringt alle 5 Tests mit «übersprungen, weil …» und endet mit Exit 0.
- **Job «Ergebnis»** mit nachgestellten Job-Ergebnissen: eine Morse-Änderung ist grün mit Begründungen; fehlt der Web-Job, ist er rot.
- **Wanduhr (geschätzt):**
  - `--simulieren 20`: Arbeitszweig im Mittel 28 → 18 Min.
  - `--integration 10`: 27 → 30 Min., weil integration jetzt immer alles rechnet. Dieselben Änderungen auf einem Arbeitszweig: ~16 Min.
- **Nicht getestet:** der echte GitHub-Lauf, Godot selbst und die Web-Tests selbst.

## Offen / Fragen
- **Schätzung vs. Messung:** Das Modell schätzt den bisherigen vollen Lauf auf ~31 Min., gemessen waren ~50. Die Zahlen taugen zum Vergleichen, nicht als Zusage.
- **570_fenster, 340_spiele_seiten und 578_sicher** habe ich zu den Kern-Teilen genommen (alles), weil viele andere Teile sie brauchen (570 von 85). Ist das so gewollt?
- **`simulator3d/modelle/`** löst auch die Bewegungstests aus, weil Roboter und Figuren die Modelle brauchen. Klang, Texturen und Shader lösen nur simulator aus. Ist das so recht?
- **`werkstatt_*.gd`** haben die Themen gehaeuse **und** simulator, sonst liefen sie bei Skript-Änderungen nicht. Passt das?
- **Gleicher Commit wie auf main:** Dann laufen auch auf integration und `real-integrator-mw` nur die Grundprüfungen, wie bisher. Soll integration auch dann alles rechnen?
- **Ohne Thema, also alles:** `versions.json`, `requirements.txt`, `pruefstand/*.py`, `werkzeuge/three/`, `docs/icons`.
- **Grenze der Wort-Tabelle:** Sie ist eine Heuristik. Ein Teil mit einem bekannten und einem fachfremden Wort kann zu wenig auslösen. main und der Nachtlauf prüfen danach immer alles.
- **`werkzeuge/werkstatt_solo_test.py`** nennt im Kopfkommentar noch den alten Jobnamen «Simulator · Testliste». Die Datei gehört nicht zu meinem Auftrag, darum habe ich sie nicht geändert.

Der Bericht steht auch in `.auftrag_bericht.md` und `auftraege/2026-12-06_ci-thema/bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 8 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (7 Befehle)
  - `python3 werkzeuge/ci_lauf.py --pruefen; python3 -c " import sys,json,collections; sys.path.insert(0,'werkzeuge'); import ci_lauf d=json.load(open('werkzeuge/ci_dauer.json')) print(type(d), list(d)[:5]`
  - `python3 -m py_compile werkzeuge/ci_auswahl.py && python3 werkzeuge/ci_auswahl.py --selbsttest`
  - `python3 -c "import yaml,sys; d=yaml.safe_load(open('.github/workflows/ci.yml')); print(list(d['jobs']))" && python3 werkzeuge/ci_auswahl.py --selbsttest && python3 werkzeuge/ci_lauf.py --pruefen | hea`
  - `python3 werkzeuge/ci_lauf.py --gruppe daten --themen funk; echo "Exit $?"`
  - `python3 werkzeuge/ci_lauf.py --gruppe daten --themen funk`
  - `sed -i 's/Job «Simulator · Testliste»/Job «Simulator · Pakete»/g' werkzeuge/ci_tests.txt && sed -i 's/(like ci.yml «Simulator · <test>»)/(like ci.yml «Simulator · <Paket>»)/' werkzeuge/hp_helfer.py &&`
  - `grep -n "THEMA_QUELLE\|THEMA_WORT" werkzeuge/ci_tests.txt; python3 werkzeuge/ci_lauf.py --pruefen | head -1; python3 werkzeuge/ci_auswahl.py --selbsttest; python3 werkzeuge/hp_helfer.py --selbsttest; `

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 20:57._
