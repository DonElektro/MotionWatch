# Auftrag: Schliessen-Knopf auf jeder Seite fertig machen

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 3.00
- **Dateien:** quelle/341_schliessen_ansicht.py, quelle/340_*.py, quelle/550_*.py, quelle/523_*.py (Viewer), Seiten /qr/print und /servo, werkzeuge/schliessen_alle_test.py, werkzeuge/ci_tests.txt, quelle/LIESMICH.md, CLAUDE.md

## Was

Regel des Besitzers: Er nutzt am Handy einen Vollbild-Browser ohne Zurück-Taste. **Jede Seite, jedes Fenster/Overlay und jede
Vorschau braucht einen sichtbaren × oder «‹ Zurück».**

Ein Zwischenstand liegt auf dem Zweig `mw-schliessen` (Commit 59ef9051, Basis 4.39.1). Zuerst holen und auf deinen Arbeitsstand bringen:
`git fetch --depth=60 origin mw-schliessen` und `git merge FETCH_HEAD` (Konflikte: gebaute Dateien `webcam_bewegung_*.py`,
`moveeye_daten_*.zip`, `versions.json` immer vom aktuellen Stand nehmen, nie die alten; in `quelle/` beide Seiten vereinen).
Was dort schon fertig ist und was fehlt, steht unten. Bitte die offenen Punkte erledigen:

1. **/qr/print** («Schliessen») und **/servo** («◀ Zurück») tun in einem neuen Reiter ohne Geschichte nichts → Rückfall auf die
   Startseite der Gruppe wie bei `PAGE_EXIT` / `way_home()` (Teil 341).
2. **Overlay `#viewer` (/timeline, Teil 523):** der ✕ wird erst beim Öffnen gebaut → festen, sichtbaren ✕ im Viewer einbauen.
3. **/app-icon/anim.svg** direkt geöffnet (ohne Geschichte): «Zurück» blieb stehen → prüfen und reparieren.
4. **Test `werkzeuge/schliessen_alle_test.py`** (nur den Code anpassen, am Pi nicht ausführen, falls kein Playwright da ist):
   - Blätter-Knöpfe «‹ previous day» (/diary) und «◀ previous» (/timeline) nicht als «Zurück» werten.
   - Rucksack-Vorschau: zuerst den Bereich «Für alle» wählen bzw. auf die Liste warten.
   - Adressen, die laut HTTP-Teil «download» oder 202 liefern (z. B. /build/v6beta.zip, /sim/*.zip), im Browser-Teil überspringen.
   - Danach in `ci_tests.txt` von «hand» nach «kern-2» verschieben (Limit ~10).
5. **CLAUDE.md** (Abschnitt Software → Web) eine kurze Regel: «Jede Seite / Ansicht / Overlay braucht sichtbaren × oder ‹ Zurück;
   Dateien als Seite → Teil 341; Test schliessen_alle_test.py; neues Vollbild-Overlay in OVERLAYS eintragen».
6. **quelle/LIESMICH.md**: Zeile für Teil 341.

Nicht anfassen: `werkzeuge/schliessen_test.py` (bestehender Test, bleibt wie er ist). Keine Nummer erhöhen, nicht signieren.
Texte immer in de/fr/it/rm/en.

## Wie testen

- `python3 werkzeuge/bauen.py` und danach `python3 werkzeuge/bauen.py --pruefen`
- `python3 werkzeuge/ci_lauf.py --pruefen`
- `python3 -m py_compile werkzeuge/schliessen_alle_test.py`
- Wenn Playwright am Pi vorhanden ist: `python3 werkzeuge/schliessen_alle_test.py` (dauert ~6 Min.); sonst weglassen und im
  Bericht sagen. Den vollen Test macht danach GitHub.
- Im Bericht: was erledigt ist, was offen blieb, welche Tests liefen.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_schliessen-knopf-2` · Kosten $2.1213 · 06.12.2026 22:46
