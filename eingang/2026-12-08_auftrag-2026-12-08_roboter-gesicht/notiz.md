# Einsendung: auftrag-2026-12-08_roboter-gesicht

- **Was:** Ergebnis des Auftrags «Roboter-Gespräch – neues Gesicht, Gefühle, Anordnung C (Sprechblase)» (`auftraege/2026-12-08_roboter-gesicht/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.51.0 · Entwickler-Kopie auf Commit 25753de (08.12.2026 20:04)
- **Ergebnis:** fertig
- **Kosten:** $8.3574 (Schätzung von Claude Code) · Budget $20.00 · Dauer 28 Min. · Runden 167
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-08_roboter-gesicht/`

## Dateien

- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_1280x800.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_1280x800_ohne.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_390x844.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_390x844_ohne.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_844x390.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/anordnung_844x390_ohne.png`
- `auftraege/2026-12-08_roboter-gesicht/berichte/gesichter.png`
- `quelle/639zzzzk_claude_zz_gesicht.py`
- `quelle/639zzzzk_claude_zzzzzz_roboter.py`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/claude_gesicht_c_test.py`
- `werkzeuge/claude_gesicht_test.py`
- `werkzeuge/gesicht_vorschau.py`
- `werkzeuge/probebau.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: Auftrag 2026-12-08_roboter-gesicht

**Ergebnis:** fertig. Der Code und die Tests sind geschrieben. Die beiden Browser-Tests und der Test im echten Roboter-Gespräch liefen aber noch nicht, weil Playwright auf dem Pi fehlt und das laufende MoveEye die Änderung noch nicht hat.

## Geändert
- **Gesicht v3** (`quelle/639zzzzk_claude_zz_gesicht.py`):
  - Aussehen nach der Vorlage: dunkler Rahmen, Bildschirm mit blauem Rand, Antennen-Lampe (orange, beim Sprechen grün), Seitenlichter (beim Sprechen hell).
  - Augen mit Pupille und Glanzpunkt, Ober- und Unterlid mit heller Lidlinie, bewegliche Brauen.
  - Mund als weiche Linie, «O» bei überrascht, beim Sprechen 6 Equalizer-Balken.
  - **Keine Wangen.** Auch Grübchen, Zähne und Zunge der alten Zeichnung sind weg.
  - **19 Gefühle in einer Tabelle:** alle bisherigen und die neuen. Die Vorlage-Werte sind übernommen, die Werte der übrigen Gefühle habe ich selbst gesetzt.
  - Weiche Übergänge (etwa 0.4 s), Blinzeln alle 2,5–6 s (ab und zu doppelt), kleine Blickbewegungen, beim Zuhören öfter. Bei «weniger Bewegung» (prefers-reduced-motion) ruhiger.
  - Claude wählt das Gefühl weiter über die versteckte Markierung `[face:…]`, die nie angezeigt oder vorgelesen wird. Die Anweisung an Claude nennt jetzt alle 19 Gefühle mit Beispielen, deutsche Namen gehen auch.
  - Texte in 5 Sprachen, Anleitung und Selbsttest des Teils angepasst.
- **Anordnung C** (`quelle/639zzzzk_claude_zzzzzz_roboter.py`, nur CSS):
  - Handy hoch: Kopf klein (etwa 30 %) links oben, Untertitel als Sprechblase daneben, Inhalt darunter in voller Breite.
  - Handy quer und PC: Kopf links, Inhalt rechts.
  - Weicher Wechsel. Die Eingabezeile ist unverändert, die Anleitung in 5 Sprachen angepasst.
- **Tests und Werkzeuge:**
  - `claude_gesicht_test.py` an v3 angepasst.
  - Neu `claude_gesicht_c_test.py` (Anordnung C, mit Zeile in `ci_tests.txt`).
  - Neu `gesicht_vorschau.py`: Vorschau mit Chromium headless, ohne MoveEye und ohne Playwright.
  - Neu `probebau.py`: baut `quelle/` in einen Temp-Ordner. Ich habe es geschrieben, weil `bauen.py` die signierte 4.52.0 nicht überschreiben darf.
  - `LANDKARTE.md` neu erzeugt.
- **Bildschirmfotos** in `auftraege/2026-12-08_roboter-gesicht/berichte/`: `gesichter.png` (alle 19 Gefühle und «spricht») und `anordnung_*.png` (mit und ohne Bild, in 3 Grössen).

## Tests
- `node --check` für das JavaScript: ok.
- Probe-Bau mit den Selbsttests der zwei Teile (`ccg_selftest`, `ccr_selftest`): ok.
- `gesicht_vorschau.py`: **OK**. 19 Gefühle, alle verschieden. Equalizer beim Sprechen. Anordnung C stimmt in 390 × 844, 844 × 390 und 1280 × 800. Kein Überlauf, keine JS-Fehler.
- `ci_lauf.py --pruefen`: OK.
- `bauen.py --pruefen`: rot, das ist erwartet. `quelle/` ist jetzt neuer als die signierte 4.52.0; grün wird es erst, wenn der Integrator mit neuer Nummer baut.
- **Nicht gelaufen:**
  - Die zwei Browser-Tests mit Playwright. Im CI testen sie erst etwas, wenn der Integrator mit neuer Nummer gebaut hat; vorher prüft das CI noch die alte Datei.
  - Der ganze Selbsttest.
  - Der Test im echten Gespräch auf dem Pi.

## Offen / Fragen
- **Verhalten geändert:** Ohne Markierung ist der Roboter jetzt «ruhig» statt «fröhlich». Eine fehlgeschlagene Antwort zeigt «traurig» statt «besorgt»; bei Alarm bleibt es «besorgt» mit roter Lampe. So recht?
- **Lampenfarbe:** Im Leerlauf ist die Lampe orange, aber einige Gefühle behalten ihre bisherige Farbe (z. B. rosa bei verliebt, türkis bei nachdenklich). Soll sie nur noch orange sein?
- **Sprechblase:** Sie hat eine spitze Ecke zum Kopf hin statt eines richtigen Zipfels, weil der Untertitel blättern kann und ein Zipfel abgeschnitten würde.
- **Handy quer:** Bei 390 px Höhe liegt 🎙 knapp über der Eingabezeile; man kann blättern. Soll der Kopf dort kleiner sein?
- **Nicht committet:** Auf dem Pi ist kein git-Name eingestellt, und ich habe die git-Einstellung nicht geändert. Alle Dateien sind mit `git add` bereitgestellt.
- **Integrator:** Bitte mit neuer Nummer bauen und danach `claude_gesicht_test.py` und `claude_gesicht_c_test.py` im CI anschauen.

## Automatisch erfasst (MoveEye)

- **Geändert:** 14 Dateien mitgeschickt, 1 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (4 Befehle)
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/bauen.py`
  - `python3 -m py_compile werkzeuge/claude_gesicht_c_test.py werkzeuge/claude_gesicht_test.py werkzeuge/gesicht_vorschau.py werkzeuge/probebau.py`
  - `python3 werkzeuge/ci_lauf.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 08.12.2026 20:42._
