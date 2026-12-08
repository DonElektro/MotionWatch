# Auftrag: Roboter-/Chat-Stimme flüssiger (Piper)

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 08.12.2026 (Wer = Pi)
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 120
- **Pausiert:** nein
- **Nach:** 2026-12-08_roboter-gesicht
- **Dateien:** quelle/639zzb_piper_stimme.py, Vorlesen im Chat / Roboter (639zzzzk_claude_*), 510 (Abspielen im Browser), werkzeuge/piper_test.py

## Was

Zuerst `python3 werkzeuge/einsendung_holen.py 2026-12-08_roboter-gesicht`.

Heute entsteht zwischen den Sätzen eine Pause: jeder Satz wird erst berechnet, wenn der vorige fertig gesprochen ist. Neu:
1. **Vorausrechnen:** Während Satz n spielt, sind Satz n+1 (und n+2) schon berechnet (Warteschlange, Zwischenspeicher wie bisher); im Browser lückenlos hintereinander abspielen (Web Audio, vorab dekodieren).
2. **Früher anfangen:** Sprechen beginnt mit dem ersten fertigen Satz, während Claude noch schreibt (Antwort-Strom satzweise an Piper; Satzgrenzen . ! ? : ; und lange Kommas sinnvoll).
3. **Tempo ab Werk 1,15** (bestehende Tempo-Einstellung; eigene Wahl des Besitzers bleibt erhalten).
4. Stopp/Abbrechen leert die Warteschlange sofort; der Equalizer-Mund folgt dem echten Ton.
5. Messen und im Bericht nennen: Pause zwischen Sätzen vorher/nachher (ms), Zeit bis zum ersten Ton.
Nichts entfernen. Texte 5 Sprachen falls neu. Keine Versionsnummer, nicht signieren. Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs.

## Wie testen

- Auf diesem Pi: langer Chat-Text vorlesen lassen (Chat und Roboter), Pausen messen.
- `python3 werkzeuge/piper_test.py`, `python3 werkzeuge/bauen.py --pruefen`; Test für Warteschlange/Abbruch; Zeile in werkzeuge/ci_tests.txt.
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise».

## Ergebnis (MoveEye)

- nicht fertig: Die längste Pause (248 ms) ist die erste: Nach dem sehr kurzen ersten Satz ist der zweite noch nicht fertig geschrieben und gerechnet. · Einsendung `einsendung/2026-12-08_auftrag-2026-12-08_roboter-stimme` · Kosten $6.9294 · 08.12.2026 21:16
