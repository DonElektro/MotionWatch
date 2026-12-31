# Einsendung: auftrag-2026-12-31_bilder-messen

- **Was:** Ergebnis des Auftrags «Messen, wie viele Bilder vom Simulator am Pi ankommen» (`auftraege/2026-12-31_bilder-messen/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 5.47.0 · Entwickler-Kopie auf Commit f7d8e12e (31.12.2026 10:09)
- **Ergebnis:** fertig
- **Kosten:** $0.1300 (Schätzung von Claude Code) · Budget $2.00 · Dauer 1 Min. · Runden 7
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-31_bilder-messen/`

## Dateien

- (keine Änderungen)

## Bericht von Claude Code

Ergebnis: fertig

# Bericht 2026-12-31_bilder-messen

Ich habe die Messung einmal laufen lassen. Sie lief ohne Fehler durch, die Messwerte stehen unten.

## Geändert
- Keine Dateien geändert, nur den Bericht `.auftrag_bericht.md` angelegt. Nichts committet, weil es keine Änderung gibt.

## Tests
- `pi_bild_messen.py` einmal laufen lassen. Die drei Zeilen mit den Messwerten unverändert:

```
 960 px: 5 Abrufe/s, 4.3 verschiedene Bilder/s, 56 kB je Bild, Mitte 213 ms, 95 % 349 ms
1280 px: 2 Abrufe/s, 1.8 verschiedene Bilder/s, 124 kB je Bild, Mitte 589 ms, 95 % 622 ms
1920 px: 1 Abrufe/s, 1.1 verschiedene Bilder/s, 221 kB je Bild, Mitte 875 ms, 95 % 1007 ms
```

- Browser-Tests: nicht nötig, weil sich keine Datei geändert hat.

## Offen / Fragen
- **Kürzer als erwartet:** Das Skript misst jede Bildgrösse 10 s lang, die Messung dauert also total rund 30 s statt «rund 1 Minute» wie im Auftrag.
- **Wenige Bilder:** Jeder Abruf wartet auf den vorherigen. Schon bei 960 px kommen nur etwa 4 verschiedene Bilder pro Sekunde an, bei 1920 px etwa 1. Je grösser das Bild, desto länger dauert ein Abruf. Ob die Leitung oder das Umwandeln der Bilder im Simulator bremst, zeigt diese Messung nicht.

## Automatisch erfasst (MoveEye)

- **Geändert:** 0 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 31.12.2026 12:01._
