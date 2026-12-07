# Einsendung: auftrag-2026-12-06_anleitung-was-mitgeht

- **Was:** Ergebnis des Auftrags «Anleitung «Was mitgeht» im Claude-Chat nachführen» (`auftraege/2026-12-06_anleitung-was-mitgeht/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.42.0 · Entwickler-Kopie auf Commit b496664 (06.12.2026 14:28)
- **Ergebnis:** fertig
- **Kosten:** $0.4534 (Schätzung von Claude Code) · Budget $1.00 · Dauer 6 Min. · Runden 16
- **Getestet:** siehe Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_anleitung-was-mitgeht/`

## Dateien

- `quelle/639zzzzk_claude_chat.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_42_0.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_42_0.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Der Abschnitt «Was mitgeht» im Claude-Chat beschreibt jetzt in allen 5 Sprachen den heutigen Stand. Bau, Prüfung und CI-Prüfung laufen ohne Fehler.

**Geändert**
Alles in `quelle/639zzzzk_claude_chat.py`, in der Tabelle `_HELP_CC` (Abschnitt «Chatten mit Claude» der Anleitung). Die gebaute Datei habe ich nur über `werkzeuge/bauen.py` neu erzeugt, ohne neue Nummer (bleibt 4.42.0).
- **de / en:** Den alten Punkt «Was mitgeht» / «What is sent» («keine Werkzeuge, Claude kann nichts schalten») habe ich ersetzt. Er sagt jetzt:
  - Was mitgeht: Nachrichten, Regeln 📏, Erinnerungen 🧠, 📎 Anhänge (Grenzen wie bisher).
  - Dateien aus «🤖 Claude» nur, wenn Claude sie liest; das Kamerabild nur auf ausdrückliche Frage.
  - Bilder aus Aufnahmen nur mit ihrem Schalter (ab Werk aus); Websuche, Webseiten und Code-Ausführung nur mit ihren Schaltern.
  - Dazu kommt ein neuer Punkt «Was Claude tun kann» / «What Claude can do»: die Werkzeuge unter ⚙️ Werkzeuge (Ordner, Code, Internet, Kamera, Aufnahmen, ⏰ Erinnerungen, Radio, MoveEye steuern mit der Rechte-Liste von Blinki und «So sei es»). Er sagt auch, was nie geht (Aufnahmen löschen, Zugänge und Passwörter), und zu den Kosten: alles über den eigenen API-Schlüssel, siehe 💰 Cloud-Kosten.
- **fr / it / rm:** Im zweiten Punkt habe ich den Satz «aucun outil / nessuno strumento / nagins utensils …» durch den gleichen Inhalt ersetzt. Dazu kommt ein neuer Punkt ⚙️ Outils / Strumenti / Utensils. Für die Kosten habe ich die Namen aus der Oberfläche übernommen («Coûts du cloud», «Costi del cloud», «Custs dal cloud»).
- Sonst nichts geändert.

**Tests**
- `python3 -m py_compile quelle/639zzzzk_claude_chat.py`: ok
- `python3 werkzeuge/bauen.py`: ok, LANDKARTE.md neu geschrieben
- `python3 werkzeuge/bauen.py --pruefen`: ok (383 Teile, LANDKARTE aktuell, Hauptdatei 3.73 MiB)
- `python3 werkzeuge/ci_lauf.py --pruefen`: Testliste OK
- Nicht gemacht: Selbsttest und Ansicht der Anleitung im Browser oder Fenster.

**Offen / Fragen**
- Mein erster Versuch, alle 5 Sprachen in einem Schritt mit einem Python-Skript zu ändern, wurde blockiert (braucht eine Freigabe, und headless kann niemand freigeben). Ich habe die Änderungen deshalb einzeln mit dem Edit-Werkzeug gemacht. Das Ergebnis ist dasselbe.
- An anderen Stellen steht weiter der alte Stand. Ich habe sie nicht geändert, weil der Auftrag «sonst nichts ändern» sagt:
  - Anleitung zum Sprach-Chat in `quelle/639zzzzk_claude_sprache.py` (Zeilen ~700/712): «keine Werkzeuge, keine Daten von MoveEye».
  - Text auf der Chat-Seite in `quelle/639zzzzk_claude_chat.py` Z. 775: «Claude kann in MoveEye nichts schalten.»
  - Kopfkommentar Z. 8 und Selbsttest-Text Z. 1032 in derselben Datei: «no tools».
  - Soll ich die in einem eigenen Auftrag nachführen?
- Die Rätoromanisch-Texte (und zum Teil Italienisch und Französisch) habe ich selbst geschrieben. Jemand, der Rumantsch Grischun kann, sollte sie gegenlesen.
- In fr/it/rm steht die Formel als «So sei es», wie im übrigen Werkzeug-Abschnitt. Die Formel in der jeweiligen Sprache («Ainsi soit-il» usw.) wäre auch möglich.

Zum Einsenden gehören `quelle/639zzzzk_claude_chat.py`, die neu gebaute `webcam_bewegung_4_42_0.py`, `moveeye_daten_4_42_0.zip` und `LANDKARTE.md`.

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 14:35._

## Übernahme (07.12.2026, Helfer)

**Ersetzt** durch «anleitung-was-mitgeht-2» (gleicher Inhalt, neuere Basis), dort übernommen.
