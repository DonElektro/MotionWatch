# Auftrag: Schliessen-Knopf – Teil 2 (Rest) (3. Anlauf)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 5.00
- **Dateien:** wie im ersten Auftrag (auftraege/2026-12-06_schliessen-knopf/auftrag.md) – bitte zuerst lesen

## Was

Der erste Auftrag ist teilweise erledigt (Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_schliessen-knopf`: /qr/print,
/karten/print, /karten/markier, fester ✕ im Viewer, Regel in CLAUDE.md). Er konnte den Zwischenstand nicht holen. Jetzt geht `git fetch`.

1. Beide holen und vereinen: `git fetch --depth=60 origin mw-schliessen` → `git merge FETCH_HEAD`, dann die Dateien aus der
   Einsendung übernehmen (`git fetch --depth=5 origin einsendung/2026-12-06_auftrag-2026-12-06_schliessen-knopf`; die geänderten
   Dateien liegen dort unter `eingang/2026-12-06_auftrag-2026-12-06_schliessen-knopf/` – in die echten Pfade übernehmen und mit dem
   Stand von mw-schliessen vereinen). Gebaute Dateien (`webcam_bewegung_*.py`, `moveeye_daten_*.zip`, `versions.json`) immer vom
   aktuellen main-Stand nehmen.
2. Dann die offenen Punkte aus dem ersten Auftrag erledigen: /servo «◀ Zurück» (falls es ihn nach dem Merge gibt), /app-icon/anim.svg
   ohne Geschichte, Test `werkzeuge/schliessen_alle_test.py` anpassen (Blätter-Knöpfe, Rucksack-Vorschau, Downloads überspringen)
   und in `ci_tests.txt` von «hand» nach «kern-2», Zeile für Teil 341 in `quelle/LIESMICH.md`.

## Wie testen

- `python3 werkzeuge/bauen.py` und `--pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- `python3 werkzeuge/schliessen_alle_test.py`, wenn Playwright vorhanden ist (sonst im Bericht sagen)

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_schliessen-knopf-teil2-3` · Kosten $0.3929 · 06.12.2026 16:53
