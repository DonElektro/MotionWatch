# Bericht – Auftrag 2026-12-06_menue-web-2

**Stand: abgebrochen – Teil 1 nicht fertig.**

## Geändert
- Nichts am Programm geändert. Nur dieser Bericht ist neu.

## Tests
- `python3 werkzeuge/einsendung_holen.py 2026-12-06_menue-web-1` → «Keine Einsendung für «2026-12-06_menue-web-1» gefunden.»
  Rückgabewert ungleich 0. Laut Auftrag heisst das: sofort aufhören.
- Es gibt keinen Zweig `einsendung/…menue-web-1`. Lokal liegen nur die Arbeitszweige
  `auftrag-2026-12-06_menue-web-1-20261206-214308` und `…-223127` (nicht eingesendet).
- Keine weiteren Tests gemacht, weil nichts geändert wurde.

## Offen / Fragen
- Teil 1 (2026-12-06_menue-web-1) zuerst fertig machen und einsenden. Danach Teil 2 neu starten.
- Bei Teil 1 gibt es zwei Läufe (21:43 und 22:31). Hat einer davon zwar Ergebnisse, wurde aber nicht eingesendet
  (z. B. Abbruch wegen Budget oder Zeitlimit)? Das bitte beim Koordinator prüfen.
- Hinweis: Zwei Shell-Befehle wurden ohne Rückfrage-Möglichkeit blockiert (Befehle mit `$?`, die den genauen
  Rückgabewert anzeigen sollten). Deshalb steht nur fest, dass der Wert ungleich 0 war, nicht ob er genau 1 war.
