# Übergabe MoveEye-Chat · 30.12.2026, 10:36
**Zuerst alle Regeln lesen** (`Kurzregeln.md`, `Teil_MoveEye.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). **1 Zusammenfassung.** Gelesen: AN 8, haupt/VON 104, freigaben moveeye-2.

## Offen
- **moveeye-1** (Menüs, Variante A) ist als **5.45.0 veröffentlicht**, main 99b4d1d8, samt freigegebener Abweichung (haupt-121): «Lautsprecher» und «Cloud & Modell» bleiben auch ausgeschaltet ganz sichtbar. Nur ab main weiterbauen.
- **Kein Auftrag offen.** Pi-Fenster und Simulator bekommen die Menüs «später», nicht freigegeben.
- Hinweise des Haupt-Chats (AN 7), ohne Auftrag nicht beginnen: `betroffen.py` nennt `rucksack_test` nicht · `nachtstart_test` einmal rot, Wiederholung grün.

## Laufendes
Nichts. Schlussprüfung auf main beim Haupt-Chat. Helfer: keine.

## Ungeprüft
Echtes iPhone und iPad, echter Pi mit Hardware, Rumantsch. `neu_in_test` lokal einmal rot, einmal grün.

## Aufgefallen
Ab Werk viele gelbe Zeilen (z. B. Relais, Sturmwarnung). Kacheln: Fenster Status-LED mit zwei Symbolen, schon in 5.44.0.

## Lehren
- Zustände nur aus `MS_ZUSTAND` (`ST` in 639zzzg, Werte aus `ms_zst()`). Vor dem Kürzen prüfen, ob etwas ohne den Schalter wirkt, und **Abweichungen vorher fragen** (mein Fehler).
- CSS mit `html.mw-apple` nur in `639zzzzzzzzzzzzzv_stil_apple.py`, sonst verliert `/sim/vorfuehrung` den Stil.
- Breitere Zeilen am Handy auf Französisch prüfen (`rucksack_test`), der Vorlauf zeigte es nicht.
- Tests müssen das Fach zuerst öffnen (`.ms-aus[aria-expanded=false]`). Kein stilles `except: pass`.
- Lange Tests im Hintergrund, nicht im Zug warten. `piper_test` nur auf GitHub.
- Probe-Bau und Test-Start: `moveeye/skripte/` (Pfade und Probe-Nummer anpassen).
- Die Erinnerung «👁️ MoveEye · …» fehlt noch, bitte anlegen.

## Zweige
`wip-moveeye-menues`, `vor-moveeye-menues`: überflüssig, löschen darf nur der Haupt-Chat.
