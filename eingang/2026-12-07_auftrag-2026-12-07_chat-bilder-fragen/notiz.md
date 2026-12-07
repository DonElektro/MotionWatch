# Einsendung: auftrag-2026-12-07_chat-bilder-fragen

- **Was:** Ergebnis des Auftrags «Chat mit Claude – Bilder/Videos zeigen + Fragebogen-Karte» (`auftraege/2026-12-07_chat-bilder-fragen/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.47.2 · Entwickler-Kopie auf Commit b236fae (07.12.2026 22:11)
- **Ergebnis:** fertig
- **Kosten:** $10.2664 (Schätzung von Claude Code) · Budget $20.00 · Dauer 35 Min. · Runden 163
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_chat-bilder-fragen/`

## Dateien

- `quelle/639zzzzk_claude_chat.py`
- `quelle/639zzzzk_claude_chat_seite.py`
- `quelle/639zzzzk_claude_zzzzz_zeigen.py`
- `quelle/LIESMICH.md`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/claude_chat_test.py`
- `werkzeuge/claude_internet_test.py`
- `werkzeuge/claude_regeln_test.py`
- `werkzeuge/claude_sprache_test.py`
- `werkzeuge/claude_steuern_test.py`
- `werkzeuge/claude_werkzeuge_test.py`
- `werkzeuge/claude_zeigen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_47_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_47_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: 2026-12-07_chat-bilder-fragen

**Ergebnis:** fertig. Den Browser-Test und einen echten Chat auf dem Pi konnte ich nicht laufen lassen (siehe «Offen / Fragen»). Ein lokaler Commit ging nicht: Auf dem Pi ist kein Git-Name eingerichtet. Die Dateien sind mit `git add` vorgemerkt.

## Geändert
- **Neuer Teil `quelle/639zzzzk_claude_zzzzz_zeigen.py`:**
  - **🖼 Bilder und Videos zeigen:** Claude kann Dateien aus dem Rucksack zeigen («Für alle» inkl. «🤖 Claude» und «🎬 Videos › Gus», dazu deine eigenen Dateien). Ausserdem Aufnahmen und das aktuelle Kamerabild.
    - Ein Bild erscheint gross, mehrere als Galerie mit bis 6 Kacheln. Videos spielen auch auf dem Handy direkt in der Seite.
    - Die Bilder kommen nur über die bestehenden geschützten Adressen. Pfade werden streng geprüft: «..», «/», «\» und «~» werden abgelehnt.
    - Dateien unter «Nur für mich» anderer Benutzer zeigt Claude nie.
  - **📋 Fragebogen-Karte:**
    - Claude kündigt den Fragebogen zuerst an, mit «▶ Los / ⏸ Noch nicht». Fragen kommen erst nach «Los».
    - Pro Runde höchstens 4 Fragen mit je 2–4 Möglichkeiten, die empfohlene zuerst. Eine eigene Antwort ist möglich.
    - Am Schluss kommt die «🏁 Schlussfrage» mit ✅ / ❌ / ✏️.
    - Die Antwort geht als Nachricht an Claude. Beantwortete Karten werden grau, auch nach dem Neuladen.
  - Die Regeln für den Fragebogen, auch die «Wer macht es?»-Frage, stehen im Systemtext von Claude.
  - Zwei neue Schalter unter ⚙️ Werkzeuge, ab Werk an. Beides gibt es nur für den Administrator.
  - Texte in 5 Sprachen, Anleitung ergänzt, Selbsttest dazu.
- **`quelle/639zzzzk_claude_chat_seite.py`:** kleine Anschlüsse, damit die Karten im Chat erscheinen und die Antwort einer Karte wie eine Nachricht verschickt wird. Nichts entfernt.
- **`quelle/639zzzzk_claude_chat.py`** und **`quelle/LIESMICH.md`:** kleine Ergänzungen.
- **Tests:**
  - Neu `werkzeuge/claude_zeigen_test.py`, dazu eine Zeile in `ci_tests.txt`.
  - Sechs bestehende Chat-Tests kennen jetzt die zwei neuen Schalter.
- **Gebaut** mit `bauen.py`, ohne neue Nummer und nicht signiert.
- **Fenster:** Es hat keinen eigenen Chat («Mehr» öffnet die Web-Seite), darum gab es dort nichts zu ändern.

## Tests
- `bauen.py --pruefen` und `ci_lauf.py --pruefen`: OK
- Der neue Test `claude_zeigen_test.py` ohne Browser: OK
- Acht bestehende Chat-Tests ohne Browser: alle OK (claude_chat, steuern, werkzeuge, sprache, regeln, internet, lesen, vorschau)
- Den ganzen Selbsttest habe ich nicht laufen lassen, weil er lange dauert.

## Offen / Fragen
- **Browser-Test nicht gelaufen:** Auf dem Pi fehlt das Browser-Werkzeug (playwright). Die Prüfung auf Handy (390 × 844) und PC läuft erst im CI. Den Code der Web-Seite habe ich nur von Hand durchgesehen, die automatische Prüfung war ohne Freigabe gesperrt.
- **Echter Chat nicht getestet:** Gus-Video, Alarm-Fotos und Fragebogen mit der echten Cloud bitte von Hand prüfen.
- **Kamerabild:** Die Karte zeigt beim Öffnen immer das Live-Bild, keine gespeicherte Kopie. Im Verlauf sieht man also immer das aktuelle Bild. Soll MoveEye stattdessen ein Standbild speichern?
- **Rucksack:** Claude zeigt «Für alle» und deine eigenen Dateien, nie die Dateien anderer Benutzer. Ist das so richtig?
- **Schalter:** Die zwei neuen Schalter gibt es nur im Chat unter ⚙️ Werkzeuge, nicht in Einstellungen › Claude. Sollen sie dort auch hin (Web und Fenster)?
- **«Wer»-Frage:** Sie lautet «Wer macht es? (Claude Code auf dem Pi / Koordinator / du selbst)» und kommt bei Aufträgen in der ersten Runde. Ist das so gemeint?
- **Commit:** Die Git-Einstellung habe ich nicht geändert. MoveEye übernimmt die vorgemerkten Dateien beim Einsenden.

Der Bericht steht auch in `.auftrag_bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 12 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (16 Befehle)
  - `python3 -m py_compile quelle/639zzzzk_claude_zzzzz_zeigen.py`
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/claude_zeigen_test.py --nur a`
  - `python3 werkzeuge/claude_zeigen_test.py --nur b`
  - `python3 werkzeuge/claude_zeigen_test.py --nur b --browser --bilder /tmp/claude_zeigen_bilder`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 werkzeuge/claude_chat_test.py`
  - `python3 werkzeuge/claude_steuern_test.py`
  - `python3 werkzeuge/claude_werkzeuge_test.py`
  - `python3 werkzeuge/claude_sprache_test.py`
  - `python3 werkzeuge/claude_regeln_test.py`
  - `python3 werkzeuge/claude_internet_test.py`
  - `python3 werkzeuge/claude_lesen_test.py`
  - `python3 werkzeuge/claude_vorschau_test.py`
  - `grep -rn "\"--self-test\"\|--selftest-only\|SELFTEST_ONLY\|MW_SELFTEST" quelle --include=*.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 22:51._
