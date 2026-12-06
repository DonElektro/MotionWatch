# Bericht: 2026-12-06_ruhemodus-einfach

## Geändert
- Nichts. Der Auftrag wurde wie vorgeschrieben vor Beginn abgebrochen.

## Tests
- `python3 werkzeuge/einsendung_holen.py 2026-12-06_menue-web-1` → Exit 1: «Keine Einsendung für «2026-12-06_menue-web-1» gefunden.»
- `… 2026-12-06_menue-web-2` nicht mehr ausgeführt (baut auf menue-web-1 auf).
- Sonst keine Tests (keine Änderungen).

## Offen / Fragen
- Der Auftrag hängt von «2026-12-06_menue-web-2» ab (und dieser von «menue-web-1»). Es gibt noch keine Einsendung für menue-web-1.
  Nach der Regel «Exit 1 → aufhören, nur berichten» habe ich nichts gebaut.
- Bitte den Auftrag erneut starten, sobald die Einsendungen von menue-web-1 und menue-web-2 vorliegen.
