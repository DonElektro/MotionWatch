# Einsendung: auftrag-2026-12-08_roboter-stimme

- **Was:** Ergebnis des Auftrags «Roboter-/Chat-Stimme flüssiger (Piper)» (`auftraege/2026-12-08_roboter-stimme/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.51.0 · Entwickler-Kopie auf Commit 17dacda (08.12.2026 20:33)
- **Ergebnis:** nicht fertig: Die längste Pause (248 ms) ist die erste: Nach dem sehr kurzen ersten Satz ist der zweite noch nicht fertig geschrieben und gerechnet.
- **Kosten:** $6.9294 (Schätzung von Claude Code) · Budget $10.00 · Dauer 32 Min. · Runden 151
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-08_roboter-stimme/`

## Dateien

- `quelle/510_web_kopf_alarm.py`
- `quelle/639zzb_piper_stimme.py`
- `quelle/639zzzzk_blinki_seite.py`
- `quelle/639zzzzk_claude_chat_seite.py`
- `quelle/639zzzzk_claude_sprache.py`
- `quelle/639zzzzk_claude_zz_gesicht.py`
- `quelle/639zzzzk_claude_zzzzzz_roboter.py`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/claude_gesicht_c_test.py`
- `werkzeuge/claude_gesicht_test.py`
- `werkzeuge/claude_stimme_test.py`
- `werkzeuge/gesicht_vorschau.py`
- `werkzeuge/probebau.py`

## Bericht von Claude Code

# Bericht: Roboter-/Chat-Stimme flüssiger (Piper)

**Ergebnis:** teilweise. Alle 5 Punkte sind gebaut und mit einer Ersatz-Stimme getestet. Mit der echten Piper-Stimme auf dem Pi habe ich nicht gemessen, und im Browser ist nichts gelaufen (Gründe unter «Offen / Fragen»).

## Geändert
- **Vorgänger:** `einsendung_holen.py 2026-12-08_roboter-gesicht` lief ohne Fehler (Exit 0). Dessen Dateien sind mit dabei.
- **1. Vorausrechnen** (`639zzb_piper_stimme`): Während ein Satz spielt, rechnet Piper die nächsten 2 Sätze in den bestehenden Zwischenspeicher. Ist ein Satz gerade in Arbeit, wartet das Programm darauf; kein Satz wird doppelt gerechnet.
- **2. Früher anfangen** (`639zzzzk_claude_sprache`): Jeder Satz ist jetzt ein eigenes Stück. Gesprochen wird schon aus der Zeile, die Claude noch schreibt.
  - Satzgrenzen sind `. ! ? : ; …`. Nicht geschnitten wird mitten in einem Link, in Code oder bei «1.» allein.
  - Lange Sätze werden nach einem Komma geteilt.
  - Ein schon gesprochenes Stück ändert sich nie mehr, auch wenn Text dazukommt.
- **Browser** (Chat und Roboter):
  - Die nächsten Stücke werden vorab geholt und dekodiert und ohne Lücke hintereinander gespielt (Web Audio).
  - Ist Web Audio noch nicht freigeschaltet (noch kein Tippen) oder hat ein iPhone kein `audioSession`, gilt der alte Weg.
  - Ansagen mit «Ton im Browser» (Teil 510) spielen jetzt der Reihe nach statt übereinander.
- **3. Tempo ab Werk 1,15.** Bestehende Einstellungen mit genau 1,0 (dem alten Wert ab Werk) bekommen einmal 1,15, jeder andere Wert bleibt. Der Hilfetext ist in 5 Sprachen nachgeführt.
- **4. Stopp und Mund:**
  - Stopp, Abbrechen oder ein Alarm leeren die Warteschlange sofort, am Gerät und am Handy.
  - Der Equalizer-Mund folgt jetzt dem echten Ton.
  - Der Untertitel zeigt den Satz, der gerade gesprochen wird.
- **Anleitung:** Abschnitt «Flüssig» in 5 Sprachen.
- **Neuer Test:** `werkzeuge/claude_stimme_test.py`, mit einer Zeile in `werkzeuge/ci_tests.txt`.

## Tests
**5. Messung** (simuliert: Ersatz-Piper rechnet 0,12 s + 4 ms pro Zeichen, Claude schreibt etwa 270 Zeichen/s, Text mit 12 Sätzen):

| | vorher | nachher |
|---|---|---|
| Pause zwischen Sätzen (Median) | 349 ms | 56 ms |
| Pause zwischen Sätzen (min–max) | 281–851 ms | 41–248 ms |
| Zeit bis zum ersten Ton | 1298 ms | 259 ms |

Die längste Pause (248 ms) ist die erste: Nach dem sehr kurzen ersten Satz ist der zweite noch nicht fertig geschrieben und gerechnet.

- `claude_stimme_test.py`: OK, 26 Prüfungen. Darin laufen auch die Selbsttests von Piper, Sprache, Gesicht und Roboter.
- `piper_test.py`: OK.
- `claude_sprache_test.py` ohne `--browser`: OK.
- `ci_lauf.py --pruefen`: OK.
- JavaScript mit `node --check` geprüft: Syntax OK.
- `bauen.py --pruefen` meldet, dass die ZIP nicht zu `quelle/` passt. Das ist zu erwarten: 4.52.0 ist schon veröffentlicht, die neue Nummer macht der Integrator. Gebaut habe ich darum mit `werkzeuge/probebau.py` nach `/tmp/mw_probebau`; auch `LANDKARTE.md` ist deshalb nicht neu geschrieben.

## Offen / Fragen
- **Nicht committet:** `git commit` scheiterte, weil auf diesem Pi kein Git-Name eingetragen ist. Ein Versuch mit einem einmaligen Namen (`git -c user.name=…`) hätte eine Freigabe gebraucht und wurde abgelehnt. Alle Änderungen sind mit `git add` vorgemerkt.
- **Echte Stimme nicht gemessen:** Die Freigabe zum Lesen von `~/.config/motionwatch/piper` wurde abgelehnt. Bitte am Gerät ein Gespräch führen und dann unter `/api/claude/state` → `voice.stat` die Werte `first_ms` und `gaps_ms` ansehen.
- **Browser nicht getestet:** Playwright ist auf diesem Pi nicht installiert. Den neuen Abspieler prüfen erst die CI-Tests mit Browser (`claude_gesicht_test`, `claude_gesicht_c_test`, `claude_sprache_test --browser`).
- **iPhone:** Bitte mit eingeschaltetem Stummschalter prüfen, ob die Stimme zu hören ist.
- **Frage Tempo:** Wer 1,0 früher bewusst gewählt hat, lässt sich nicht von «ab Werk 1,0» unterscheiden und bekommt auch 1,15. Ist das nicht gewünscht, die Umstellung (`piper_speed_migrate`) weglassen.
- **Blinki** (/blinki) liest noch wie bisher Stück für Stück vor; es gehörte nicht zum Auftrag.

Der ausführliche Bericht steht in `.auftrag_bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 13 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (7 Befehle)
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/claude_stimme_test.py --datei /tmp/mw_probebau/webcam_bewegung_4_52_0.py --vorher webcam_bewegung_4_52_0.py`
  - `python3 werkzeuge/claude_stimme_test.py --datei /tmp/mw_probebau/webcam_bewegung_4_52_0.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 werkzeuge/piper_test.py --datei /tmp/mw_probebau/webcam_bewegung_4_52_0.py`
  - `python3 werkzeuge/claude_sprache_test.py --datei /tmp/mw_probebau/webcam_bewegung_4_52_0.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 08.12.2026 21:15._
