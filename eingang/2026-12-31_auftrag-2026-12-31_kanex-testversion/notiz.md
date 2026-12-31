# Einsendung: auftrag-2026-12-31_kanex-testversion

- **Was:** Ergebnis des Auftrags «Entwickler-Kopie auf die Testversion mit Controller-Steuerung stellen» (`auftraege/2026-12-31_kanex-testversion/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 5.49.0 · Entwickler-Kopie auf Commit a974fc48 (31.12.2026 22:28)
- **Ergebnis:** fertig
- **Kosten:** $0.1196 (Schätzung von Claude Code) · Budget $6.00 · Dauer 1 Min. · Runden 10
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-31_kanex-testversion/`

## Dateien

- `auftraege/2026-12-31_kanex-testversion/bericht.md`

## Bericht von Claude Code

Ergebnis: fertig

Die Entwickler-Kopie steht jetzt auf der Testversion 5.50.0.

**Geändert**
- Am Programm habe ich nichts geändert.
- `kopie_umstellen.py` habe ich einmal ausgeführt. Vorher habe ich es durchgelesen: Es hört auf, wenn es eigene Änderungen gibt oder wenn auf GitHub nicht die erwartete Fassung liegt, und es startet nichts.
- Die letzte Zeile der Ausgabe lautet: «FERTIG: die Entwickler-Kopie steht auf der Testversion 5.50.0 (acb698d7f8)»
- Diese Zeile steht unverändert in `auftraege/2026-12-31_kanex-testversion/bericht.md`. Der Bericht ist lokal committet, auf dem Auftragszweig.

**Tests**
- Laut Auftrag ist kein Test nötig. Das Skript hat selbst geprüft, dass die Version 5.50.0 ist.
- Browser-Tests waren nicht nötig.

**Offen / Fragen**
- Das Skript stellt die Haupt-Entwickler-Kopie um, nicht diesen Auftragsordner. Sie steht jetzt auf dem Stand `acb698d7f8` aus dem Zweig `vor-kanex-4`, aber nicht auf einem Zweig (detached HEAD), also nicht mehr auf main. Wer dort committet, landet auf keinem Zweig.
- Zurück auf main geht mit `python3 auftraege/2026-12-31_kanex-testversion/kopie_umstellen.py --zurueck`.
- Die Testversion habe ich nicht gestartet, das macht der Besitzer am Pi.

## Automatisch erfasst (MoveEye)

- **Geändert:** 1 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 31.12.2026 23:03._
