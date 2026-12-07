# Einsendung: auftrag-2026-12-07_roboter-bilder-fragen

- **Was:** Ergebnis des Auftrags «Roboter-Gespräch – Bilder zeigen + Fragen per Stimme» (`auftraege/2026-12-07_roboter-bilder-fragen/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.47.2 · Entwickler-Kopie auf Commit eb1c52a (07.12.2026 22:50)
- **Ergebnis:** fertig
- **Kosten:** $5.6901 (Schätzung von Claude Code) · Budget $15.00 · Dauer 28 Min. · Runden 78
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_roboter-bilder-fragen/`

## Dateien

- `quelle/639zzzzk_claude_chat.py`
- `quelle/639zzzzk_claude_chat_seite.py`
- `quelle/639zzzzk_claude_zzzzz_zeigen.py`
- `quelle/639zzzzk_claude_zzzzzz_roboter.py`
- `quelle/LIESMICH.md`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/claude_chat_test.py`
- `werkzeuge/claude_internet_test.py`
- `werkzeuge/claude_regeln_test.py`
- `werkzeuge/claude_roboter_test.py`
- `werkzeuge/claude_sprache_test.py`
- `werkzeuge/claude_steuern_test.py`
- `werkzeuge/claude_werkzeuge_test.py`
- `werkzeuge/claude_zeigen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_47_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_47_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: 2026-12-07_roboter-bilder-fragen

**Ergebnis:** teilweise. Alles ist gebaut und die automatischen Tests laufen durch. Mit dem echten Roboter, Mikrofon und Spracherkennung auf dem Pi habe ich aber nicht getestet, weil im Auftrag niemand helfen konnte.

## Geändert
- **Vorgänger** `2026-12-07_chat-bilder-fragen` übernommen (Exit 0).
- **Neuer Teil `quelle/639zzzzk_claude_zzzzzz_roboter.py`.** Gilt nur im Gesicht-Modus der Seite /claude und nur für den Administrator.
  - **Bilder und Videos:** Sie erscheinen unter dem Roboter, auf breitem Bildschirm (ab 980 px) daneben. Bild antippen zeigt es gross, Videos haben ▶, ✕ schliesst.
  - **Claude sagt kurz, was es zeigt:** Claude sieht die Bilder nicht. Er nennt nur Name, Ordner, Datum und Art und erfindet nichts.
  - **Fragebogen vorlesen:** Nach seinem kurzen Satz liest der Roboter die Karte vor (Ankündigung, Fragen mit «Eins: … Zwei: …», Schlussfrage). Das geht am Handy und auf dem MoveEye-Lautsprecher, die Karte erscheint gleichzeitig.
  - **Antwort per Stimme oder Antippen:** Erkannt werden zum Beispiel «Los», «noch nicht», «die erste», «zwei», «die letzte», «alle», «eins und drei», der Text einer Möglichkeit und «OK» / «nicht OK» / «ergänzen …». Ein eigener Satz gilt als eigene Antwort.
    - Mehrere Fragen beantwortet man der Reihe nach mit «dann» oder Komma: «die erste, dann zwei».
    - Das klappt in allen 5 Sprachen.
  - **Unklare Antwort:** MoveEye fragt selbst kurz nach, ohne Cloud und ohne Kosten.
  - Texte in 5 Sprachen, Anleitung und Selbsttest sind ergänzt.
- **`639zzzzk_claude_zzzzz_zeigen.py`:** Dieselbe Karte bleibt im Chat und beim Roboter gleich (beantwortet = grau). Antippen im Gesicht-Modus hält die nächste Antwort kurz. Nichts entfernt.
- **Weitere Dateien:** Platzhalter `/*CCROBO*/` in der Chat-Seite, Zeile in `quelle/LIESMICH.md`, neuer Test `werkzeuge/claude_roboter_test.py` mit Zeile in `ci_tests.txt`, `LANDKARTE.md` neu gebaut.
- **Fenster (Tkinter):** nichts geändert, es hat keinen eigenen Chat.
- **Nicht committet:** Git hat auf dem Pi keinen Autor eingetragen, und ich habe keinen erfunden. Die Änderungen sind mit `git add` vorgemerkt und liegen im Arbeitsordner. Die gebaute Datei und ZIP (4_47_2) sind mit `bauen.py` neu gebaut. Keine neue Versionsnummer, nichts signiert.

## Tests
- `bauen.py --pruefen`, `py_compile` und `ci_lauf.py --pruefen`: ok.
- `claude_roboter_test.py` mit Ersatz-Cloud: ok.
  - Teil A prüft das Erkennen der gesprochenen Antworten in 5 Sprachen.
  - Teil B prüft mit der gebauten Datei einen ganzen Fragebogen per Stimme, von «Los» bis «nicht OK», inklusive Nachfragen und Vorlese-Text. Dazu kommt `node --check` des Seiten-Skripts.
- `claude_zeigen_test.py --nur a` (Test des Vorgängers): ok.
- **Nicht getestet:**
  - der echte Roboter mit einem Bild, einem Video und einem Fragebogen per Stimme und per Antippen;
  - wie gut die echte Spracherkennung «eins», «zwei» usw. versteht;
  - die Browser-Tests mit Bildern (zu schwer für den Pi, sie laufen im CI).

## Offen / Fragen
1. **Bitte mit dem echten Roboter prüfen:** 🙂 → «zeig mir das Video von Gus» → «plane mit mir die Ferien mit einem Fragebogen» → 🎙 «los» … «OK». Dazu einmal antippen statt sprechen.
2. **Echte Bildbeschreibung?** Dafür müsste MoveEye das Bild an die Cloud schicken. Das kostet und betrifft den Datenschutz. Wenn gewünscht, mit eigenem Schalter, ab Werk aus. Nicht gebaut.
3. **Sprach-Sitzung am Gerät (QR-Karte):** Dort werden Karten nicht vorgelesen und nicht per Stimme beantwortet. Soll das auch dort gehen?
4. **🎙 im normalen Chat ohne Gesicht:** Gesprochene Karten-Antworten werden dort nicht erkannt, alles bleibt wie vorher. Soll das auch dort gehen?
5. **Mehrere Fragen:** Statt einer Antwort mit «dann» könnte der Roboter Frage für Frage einzeln fragen. Das ist bequemer, aber grösser. Gewünscht?

## Automatisch erfasst (MoveEye)

- **Geändert:** 14 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (7 Befehle)
  - `python3 -m py_compile quelle/639zzzzk_claude_zzzzzz_roboter.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/claude_roboter_test.py --nur a`
  - `python3 werkzeuge/claude_roboter_test.py --nur b`
  - `python3 werkzeuge/claude_zeigen_test.py --nur a`
  - `python3 werkzeuge/ci_lauf.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 23:20._
