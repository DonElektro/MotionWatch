# Einsendung: auftrag-2026-12-06_funktionsliste-homepage

- **Was:** Ergebnis des Auftrags «Funktionsliste der Besucherseite /info/ erneuern (473 Funktionen, aufklappbar, 5 Sprachen)» (`auftraege/2026-12-06_funktionsliste-homepage/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.0 · Entwickler-Kopie auf Commit f177fb8 (06.12.2026 21:34)
- **Ergebnis:** fertig
- **Kosten:** $7.2062 (Schätzung von Claude Code) · Budget $15.00 · Dauer 34 Min. · Runden 99
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_funktionsliste-homepage/`

## Dateien

- `.arbeit_fl/bau.py`
- `.arbeit_fl/bericht_entwurf.md`
- `.arbeit_fl/entwurf_a.html`
- `.arbeit_fl/funktionen.md`
- `.arbeit_fl/neu.py`
- `.arbeit_fl/neue_seite.html`
- `.arbeit_fl/pruef.py`
- `.arbeit_fl/rm1.py`
- `.arbeit_fl/rm2.py`
- `.arbeit_fl/rm3.py`
- `.arbeit_fl/rm4.py`
- `.arbeit_fl/seite.html`
- `.arbeit_fl/seite_kurz.html`
- `.arbeit_fl/test_neue_seite.html`
- `.arbeit_fl/zurueck.html`
- `quelle/620_daten_produktseite.py`
- `werkzeuge/produktbilder_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_0.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_0.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Die neue Liste steckt in der Besucherseite, aber im Browser konnte ich sie nicht testen. Rätoromanisch steht zudem nur in den Daten: Die Seite hat heute keinen RM-Knopf, man kann es also nicht wählen.

## Geändert
- **`quelle/620_daten_produktseite.py`** (Seite ausgepackt, geändert, mit `werkzeuge/info_seite_packen.py` wieder gepackt, Kommentar am Kopf nachgeführt). Geändert habe ich nur das Fenster «Alle Funktionen» und seine Zahlen. Ein Zeilenvergleich zeigt, dass der Rest der Seite gleich geblieben ist.
  - **473 Funktionen in 18 aufklappbaren Gruppen.** Jede Gruppe hat einen Zähler und zeigt, wie viele neu sind.
  - Eine Zeile pro Funktion: «**Name** Erklärung». Die 32 neuen tragen die Marke «neu».
  - Oben steht gross «473 Funktionen, die heute schon laufen · davon 32 neu».
  - Dazu ein Knopf «Alle aufklappen / zuklappen».
  - Die Suche öffnet die Gruppen mit Treffern und stellt danach den eigenen Zustand wieder her. Sprung-Links öffnen die Gruppe. «Als Text kopieren» markiert «(neu)».
  - Aussehen wie die heutige Seite (ihre Farben, Schriften, hell/dunkel). Tippflächen mindestens 44 px. Bei «Weniger Bewegung» gibt es keine Übergänge.
  - **Sprachen:**
    - Die 441 alten Zeilen in de/en/fr/it habe ich unverändert übernommen.
    - Die 32 neuen gibt es in allen 5 Sprachen.
    - Rätoromanisch habe ich für alle 473 Zeilen, die Gruppen und die Texte neu übersetzt.
  - **Internet ehrlich genannt** bei den Claude-Funktionen, bei «Blinki steuert MoveEye» und bei «Videos». Nichts Internes steht in der Liste.
- **`werkzeuge/produktbilder_test.py`** prüft jetzt auch die Liste:
  - über /info/: Zahlen, Sprachen, nichts Internes, Internet genannt;
  - mit `--browser`: auf- und zuklappen, Suche, Sprachwechsel it/en/de;
  - neu ohne MoveEye: `--nur-liste`.
- `bauen.py` lief ohne neue Nummer und hat `webcam_bewegung_4_44_0.py`, `moveeye_daten_4_44_0.zip` und `LANDKARTE.md` neu geschrieben.

## Tests
- `produktbilder_test.py --nur-liste` und der volle Test mit einer Test-MoveEye (Temp-Datenordner, /info/ über HTTP): **ALLES OK**.
  - **18 Gruppen, Summe 473, davon 32 neu.**
  - Pro Gruppe: 40 / 25 / 22 / 33 / 23 / 19 / 10 / 24 / 30 / 16 / 18 / 17 / 15 / 31 / 26 / 41 / 24 / 59.
- `bauen.py --pruefen`, `ci_lauf.py --pruefen` und `info_seite_packen.py --pruefen`: ok.
- Der Selbsttest hat 2 Fehler:
  - «versions.json signatures»: ist zu erwarten, weil 4.44.0 neu gebaut und nicht signiert ist.
  - «Start page: own pictures (639zzzzf)»: Dieser Test prüft die Startseite index.html, nicht /info/, und braucht die Besucherseite nicht. Ich vermute, dass es an diesem Pi liegt, habe es aber nicht gegen den alten Stand geprüft.
- **Nicht getestet: die Seite im Browser.** Playwright und node fehlen auf dem Pi, und Chromium durfte ich hier nicht starten. Das JavaScript habe ich nur von Hand durchgesehen. Die Browser-Prüfungen laufen erst im CI mit (Gruppe kern-2).

## Offen / Fragen
- **Rätoromanisch:** Für einen RM-Knopf müsste der Rest der Seite geändert werden, und der soll laut Auftrag bleiben, wie er ist. Soll die ganze Seite Rätoromanisch bekommen, als eigener Auftrag?
- **Rätoromanisch gegenlesen.** Unsicher bin ich u. a. bei «engul» (Diebstahl), «Avis» (Mitteilungen), «Identificaziun» (Erkennung), «Satg da dies» (Rucksack), «Vehichel a rodas da chadaina» (Raupenfahrzeug), «Guardian da la burnida» (Glut-Wächter), «Champ da battasendas» (Pfadilager) und «chauna» (Hündin).
- Bei «Ein Gesicht, das spricht» steht kein «mit Internet». Soll es dort auch hin?
- Den im Auftrag genannten Zweig `origin/einsendung/…besucherseite-entwuerfe` gibt es hier nicht. Die Liste habe ich aus dem lokalen Zweig `auftrag-2026-12-06_besucherseite-entwuerfe-20261206-211232` genommen (Commit 8664d0d).
- **Nicht committet:** Auf dem Pi ist keine Git-Identität eingestellt, und `-c user.name` war nicht erlaubt. Die fünf Dateien oben sind nur gestaged.
- Der Hilfsordner `.arbeit_fl/` (ausgepackte Seite, Bauskript, rm-Übersetzungen) ist ungetrackt und gehört nicht zur Einsendung. Löschen durfte ich ihn nicht.
- Die Seite ist um etwa 64 KB gewachsen. Die Hauptdatei hat jetzt 3.77 MiB, 240 KiB unter der Warnschwelle.

Den gleichen Bericht habe ich in `.auftrag_bericht.md` geschrieben.

## Automatisch erfasst (MoveEye)

- **Geändert:** 17 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (8 Befehle)
  - `python3 werkzeuge/produktbilder_test.py --nur-liste`
  - `python3 -m py_compile werkzeuge/produktbilder_test.py && python3 werkzeuge/bauen.py 2>&1 | tail -5`
  - `python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -8; git status --short`
  - `python3 werkzeuge/ci_lauf.py --pruefen 2>&1 | tail -8`
  - `cat > .auftrag_bericht.md <<'EOF' # Bericht: Funktionsliste der Besucherseite /info/ erneuern ## Geändert - 'quelle/620_daten_produktseite.py' (INFO_HTML_GZ, mit werkzeuge/info_seite_packen.py gepackt`
  - `timeout 900 python3 werkzeuge/produktbilder_test.py 2>&1 | tail -45`
  - `timeout 590 python3 webcam_bewegung_4_44_0.py --self-test .arbeit_fl 2>&1 | tail -15`
  - `timeout 590 python3 webcam_bewegung_4_44_0.py --self-test . 2>&1 | grep -v "^✓" | tail -15`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 22:15._

## Übernahme (07.12.2026, Helfer)

**Übernommen** auf Zweig real-einsendungen-fl (für MoveEye 4.47.0, nach Freigabe): quelle/620_daten_produktseite.py und werkzeuge/produktbilder_test.py (main hatte beide seit der Basis f177fb8 nicht geändert), .arbeit_fl/ nicht. produktbilder_test.py --browser lokal ALLES OK. Die neu gepackte Seite lässt die Zusatzdatei um +2.84 MB wachsen: Vorschlag Ausnahme «4.47.0» (3.5 MB) in werkzeuge/ablage_test.py – Entscheid Besitzer/Koordinator; greift erst mit der Nummer 4.47.0 (vorher bleibt «Ablage» rot).
