# Auftrag: Roboter-Gespräch – Bilder zeigen + Fragen per Stimme

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 07.12.2026 (Wer = Pi)
- **Budget USD:** 15.00
- **Zeitlimit Min.:** 180
- **Pausiert:** nein
- **Nach:** 2026-12-07_chat-bilder-fragen
- **Dateien:** Gespräch mit dem Avatar (Roboter) im Web, Werkzeuge «zeigen» / «fragen» aus dem Auftrag davor

## Was

Zuerst `python3 werkzeuge/einsendung_holen.py 2026-12-07_chat-bilder-fragen` (Ergebnis des vorigen Auftrags übernehmen).

Im Gespräch mit dem Roboter (Avatar, Stimme) gelten dieselben Werkzeuge wie im Chat:
- **Bilder / Videos:** erscheinen neben bzw. unter dem Roboter (antippen = gross, Video mit Abspielknopf); der Roboter beschreibt kurz, was zu sehen ist.
- **Fragebogen:** der Roboter liest Ankündigung, Frage und Möglichkeiten vor; die Karte erscheint gleichzeitig. Antwort **per Stimme** («die erste», «zwei», «Los», «noch nicht», «OK», «nicht OK», eigener Satz) **oder Antippen**. Bei Mehrfachauswahl: «eins und drei». Unklare Antwort → kurz nachfragen.
- Nur Admin. Texte in 5 Sprachen, Anleitung ergänzen. Nichts entfernen, keine Versionsnummer, nicht signieren.
- Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs.

## Wie testen

- Mit dem echten Roboter auf diesem Pi (Besitzer hilft auf Rückfrage): ein Bild, ein Video, ein Fragebogen per Stimme und per Antippen.
- `python3 werkzeuge/bauen.py --pruefen`; Test für das Erkennen der gesprochenen Antworten (Zahlen/Wörter in 5 Sprachen); Zeile in werkzeuge/ci_tests.txt.
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise».

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_roboter-bilder-fragen` · Kosten $5.6901 · 07.12.2026 23:20
