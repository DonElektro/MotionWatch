# Übergabe MoveEye-Chat · 30.12.2026, 06:45
**Zuerst alle Regeln lesen** (`Kurzregeln.md`, `Teil_MoveEye.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). **1 Zusammenfassung.** Gelesen: AN 6, haupt/VON 103, freigaben moveeye-2.

## Offen
- **moveeye-1** (Menüs, Variante A): FERTIG, `VON.md` 5. Der Haupt-Chat veröffentlicht als 5.45.0 (`real-5450`, 926ab3a7, dort schon korrigiert). **Weiterbauen nur ab main danach**, nicht ab `wip-moveeye-menues` 3a6e71cd.
- **Abweichung, wartet auf den Besitzer** (fragt der Haupt-Chat): «Lautsprecher» und «Cloud & Modell» bleiben auch ausgeschaltet ganz sichtbar, sie wirken ohne den Schalter. Genau nach Plan ginge es so: beide in der Liste `HS` in 639zzzg eintragen, `piper_test` und `menue_aus_test` anpassen.
- Sonst nichts freigegeben (Pi-Fenster und Simulator «später»).

## Laufendes
Grosse Prüfung 52687272740. Helfer: keine.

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
- Die Erinnerung «👁️ MoveEye · …» fehlt noch, bitte anlegen.

## Zweige
`wip-moveeye-menues`, `vor-moveeye-menues`: nach der Veröffentlichung überflüssig.
