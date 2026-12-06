# Einsendung: auftrag-2026-12-06_nach-sperre-fix

- **Was:** Ergebnis des Auftrags «Fehler «Nach:»-Sperre und falsches «fertig» beheben» (`auftraege/2026-12-06_nach-sperre-fix/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.0 · Entwickler-Kopie auf Commit e2b2428 (06.12.2026 23:14)
- **Ergebnis:** fertig
- **Kosten:** $0.0713 (Schätzung von Claude Code) · Budget $8.00 · Dauer 1 Min. · Runden 4
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_nach-sperre-fix/`

## Dateien

- `auftraege/2026-12-06_nach-sperre-fix/bericht.md`

## Bericht von Claude Code

# Bericht: 2026-12-06_nach-sperre-fix

**Ergebnis:** nicht fertig: Der erste Schritt (`einsendung_holen.py`) konnte nicht laufen. Ich habe deshalb aufgehört.

## Geändert
- Am Programm nichts, auch nicht an `quelle/` oder `werkzeuge/`.
- Neu ist nur der Bericht: `.auftrag_bericht.md` und eine Kopie in `auftraege/2026-12-06_nach-sperre-fix/bericht.md`.

## Tests
- Keine.

## Offen / Fragen
- **Blockiert:** Der vorgeschriebene erste Schritt `python3 werkzeuge/einsendung_holen.py 2026-12-06_mehr-zeit` wurde nicht ausgeführt. Er hätte eine Freigabe gebraucht, und headless kann niemand freigeben. Ich brauchte ihn, um zu prüfen, ob der Vorgänger «2026-12-06_mehr-zeit» fertig ist, und um seine Änderungen in den Arbeitsordner zu holen.
- **Warum gestoppt:** Laut Auftrag darf ich ohne diesen Schritt nicht weiterarbeiten (wie bei Exit 1). Hätte ich trotzdem gebaut, wäre es auf einem falschen Stand gewesen. Das ist genau der Fehler, den dieser Auftrag beheben soll.
- **Bitte:** Im Auftragslauf erlauben, dass `python3 werkzeuge/…` ohne Freigabe laufen darf. Danach den Auftrag über «↻ Nochmal starten» neu starten.
- **Hinweis zu Punkt 2 des Auftrags:** Dieser Lauf ist selbst so ein Fall. Er endet ohne Änderung am Programm und hat aufgehört. Er muss also als «nicht fertig» eingesandt werden, nicht als «fertig».

## Automatisch erfasst (MoveEye)

- **Geändert:** 1 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 23:19._
