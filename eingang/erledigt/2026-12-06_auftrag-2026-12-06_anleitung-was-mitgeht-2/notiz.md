# Einsendung: auftrag-2026-12-06_anleitung-was-mitgeht

- **Was:** Ergebnis des Auftrags «Anleitung «Was mitgeht» im Claude-Chat nachführen» (`auftraege/2026-12-06_anleitung-was-mitgeht/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.0 · Entwickler-Kopie auf Commit c19350d (06.12.2026 22:23)
- **Ergebnis:** fertig
- **Kosten:** $0.6759 (Schätzung von Claude Code) · Budget $1.00 · Dauer 7 Min. · Runden 25
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_anleitung-was-mitgeht/`

## Dateien

- `quelle/639zzzzk_claude_chat.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_0.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_0.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Ich habe den Abschnitt «Was mitgeht» im Claude-Chat in allen 5 Sprachen nachgeführt und gebaut. Committen konnte ich nicht; die Änderungen liegen gestaged im Arbeitsordner.

## Geändert
- `quelle/639zzzzk_claude_chat.py`, Tabelle `_HELP_CC` (Anleitung, Abschnitt «🤖 Chatten mit Claude»):
  - **de / en:** «Was mitgeht» / «What is sent» neu geschrieben. Dazu kommt ein neuer Punkt «Was Claude tun kann» / «What Claude can do».
  - **fr / it / rm:** Im 2. Punkt habe ich den alten Satz («nur was du schreibst … keine Werkzeuge … Claude kann nichts schalten») durch denselben Inhalt in kurzer Form ersetzt. Die Angaben zu den Anhängen sind geblieben.
  - **Was an die Cloud geht:** Nachrichten, 📏 Regeln, 🧠 Erinnerungen und Anhänge. Dateien aus «🤖 Claude» nur, wenn Claude sie liest. Das Kamerabild nur, wenn man ausdrücklich danach fragt. Bilder aus Aufnahmen nur mit eingeschaltetem Schalter (ab Werk aus). Websuche, Webseiten und Code nur mit ihren Schaltern.
  - **Was Claude tun kann:** die Werkzeuge unter «⚙️ Werkzeuge» (Outils / Strumenti / Utensils), darunter MoveEye steuern mit der Rechteliste von Blinki und «So sei es». Nie: Aufnahmen löschen, Zugänge und Passwörter. Alles läuft über den eigenen API-Schlüssel, Verweis auf «💰 Cloud-Kosten».
- Mit `werkzeuge/bauen.py` neu gebaut, ohne neue Nummer: `webcam_bewegung_4_44_0.py`, `moveeye_daten_4_44_0.zip`, `LANDKARTE.md`.

## Tests
- `py_compile` der geänderten Datei: ok
- `python3 werkzeuge/bauen.py` und `--pruefen`: ok (3.77 MiB, noch 240 KiB bis zur Warnung)
- `python3 werkzeuge/ci_lauf.py --pruefen`: Testliste OK
- **Nicht getestet:**
  - Die Anleitung habe ich nicht im Browser angeschaut.
  - Den Selbsttest habe ich nicht laufen lassen.
  - Den neuen Text in der gebauten Datei und im ZIP suchen (grep/unzip) wurde in dieser Sitzung nicht erlaubt. `--pruefen` bestätigt aber, dass die gebaute Datei zu `quelle/` passt.

## Offen / Fragen
- **Nicht committet:** In der Kopie ist keine git-Identität eingestellt. Einen Commit mit einmaliger Identität (`git -c user.name=…`) hat die Sitzung nicht erlaubt. Die Änderungen sind gestaged (`git add`) und liegen im Arbeitsordner.
- **Sprach-Chat noch veraltet:** `quelle/639zzzzk_claude_sprache.py` (ca. Zeile 700) sagt in der Anleitung zum Sprach-Chat noch «keine Werkzeuge, keine Daten von MoveEye». Laut der Anleitung zu den Werkzeugen gelten diese aber auch per Sprache. Ich habe das nicht geändert, weil der Auftrag «sonst nichts ändern» sagt. Soll das ein eigener Auftrag werden?
- **Weitere alte Stellen (nicht sichtbar):** Auch der Kommentar oben in `639zzzzk_claude_chat.py` (Zeile 8) und die Beschreibung des Selbsttests (ca. Zeile 1032) sagen noch «keine Werkzeuge». Beides erscheint nicht in der Anleitung; ich habe es nicht geändert.

## Automatisch erfasst (MoveEye)

- **Geändert:** 1 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (2 Befehle)
  - `python3 -m py_compile quelle/639zzzzk_claude_chat.py && python3 werkzeuge/bauen.py 2>&1 | tail -5 && python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -5`
  - `timeout 550 python3 werkzeuge/ci_lauf.py --pruefen 2>&1 | tail -8; git status --short`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 22:39._

## Übernahme (07.12.2026, Helfer)

**Übernommen** für MoveEye 4.47.0 (Zweig real-einsendungen): Fassung «-2» (Basis c19350d, 3-Wege eingearbeitet) – Anleitung «Was mitgeht» / «Was Claude tun kann» in de/en/fr/it/rm. Die erste Fassung (ohne -2, Basis 4.42.0) ist inhaltlich gleich und nicht separat übernommen. Offen: Sprach-Chat-Anleitung (639zzzzk_claude_sprache) noch alt.
