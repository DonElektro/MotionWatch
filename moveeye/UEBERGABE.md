# Übergabe MoveEye-Chat · 30.12.2026, 02:13
**Zuerst alle Regeln lesen** (Seite «Regeln»: `Kurzregeln.md`, `Teil_MoveEye.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). Dieser Chat: **1 Zusammenfassung**. Gelesen: `moveeye/AN.md` bis 6, `haupt/VON.md` bis 101, `freigaben` bis moveeye-2.

## Offen
- **moveeye-1** (Menüs der Webseite, Variante A): FERTIG, `VON.md` 5, `wip-moveeye-menues` 3a6e71cd, **nicht mehr ändern**. Der Haupt-Chat baut daraus 5.45.0 (`real-5450`). Die erste grosse Prüfung war rot (`rucksack_test`, «Sac à dos numérique» am Handy abgeschnitten, der neue Punkt nahm dem Namen Platz). Der Haupt-Chat hat es in 639zzzg behoben (926ab3a7), neue Prüfung läuft. **Weiterbauen darum ab main nach der Veröffentlichung, nicht ab 3a6e71cd.** Aussehen bestätigt (moveeye-2).
- **Abweichung vom Plan, wartet auf den Besitzer** (fragt der Haupt-Chat): «Lautsprecher» und «Cloud & Modell» bleiben auch ausgeschaltet ganz sichtbar. Grund: Stimmen im Browser und der Claude-Chat arbeiten ohne diesen Schalter. Will er es genau nach Plan: beide in der Liste `HS` (Hauptschalter) in `quelle/639zzzg_mehr_stil.py` wieder eintragen. Dann wird `piper_test` rot, weil der Lautsprecher-Bereich gekürzt ist; Test und `menue_aus_test` gehören mit angepasst.
- Sonst ist nichts freigegeben. Pi-Fenster und Simulator bekommen die Menüs «später», ohne Freigabe.

## Ungeprüft
Volles CI, echtes iPhone und iPad, echter Pi mit Hardware (Zustände nur in der Demo), Wortwahl Rumantsch. `neu_in_test` war lokal einmal rot («/api/news scheitert einmal») und einmal grün.

## Aufgefallen, nicht freigegeben
- Ab Werk viele gelbe Zeilen (Relais, Sturmwarnung, Game-Controller, SmallTV, Status-LED).
- Stil Kacheln: Fenster Status-LED zeigt zwei Symbole, schon in 5.44.0.

## Lehren
- Ein Zustand kommt nur aus `window.MS_ZUSTAND` (Tabelle `ST` in 639zzzg, Werte dazu aus `ms_zst()` in `/api/state`); `530` fragt dort nach. Neue Zeile mit Schalter: `ST` und, wenn kürzbar, `HS` ergänzen.
- Vor dem Kürzen prüfen, ob im Fenster etwas auch ohne den Hauptschalter wirkt.
- **CSS mit `html.mw-apple` nur in `639zzzzzzzzzzzzzv_stil_apple.py`**, sonst verliert `/sim/vorfuehrung` den Stil (warum genau, nicht untersucht).
- Tests, die eine Zeile in den Einstellungen antippen, müssen zuerst das Fach öffnen (`.ms-aus[aria-expanded=false]`).
- Alles, was eine Zeile breiter macht, am Handy auf Französisch prüfen (`rucksack_test`); der Vorlauf hatte diesen Fehler nicht gezeigt.
- Kein stilles `except: pass`, sonst werden die Grundprüfungen rot. Pfeil des Fachs ist «▸», «›» zählt als Untermenü.
- Probe-Bau: `quelle` und `werkzeuge` in einen Wegwerf-Ordner kopieren und dort `bauen.py --neue-version "Probe" --version 5.45.0` (rund 2 Min.). Der Ordner braucht auch `simulator3d/ui_gemeinsam.json`.
- Bilder und lange Tests im Hintergrund. `piper_test` geht nur auf GitHub (Netz).

## Eigene Regelfehler (RTFM)
1. Die Abweichung bei «Lautsprecher» und «Cloud & Modell» gebaut und erst danach gemeldet, statt vorher zu fragen (1.6, 9.11). Darum wartet 5.45.0 auf den Besitzer.
2. Mehrmals über 5 Min. im Zug auf Bau und Tests gewartet (1.2).
3. Einmal eine STAND-Zeit 2 Min. geschätzt statt nachgesehen (4.3).
4. Einmal `STATUS.md` ohne «[skip ci]» gepusht und dort 🟢 eingetragen, obwohl Ungeprüftes blieb; korrigiert.

## Zweige und Einrichtung
Offen: `wip-moveeye-menues`, `vor-moveeye-menues` (nur Vorlauf), beide erst nach der Veröffentlichung überflüssig. Helfer: keine. Nichts liegt nur lokal, was der neue Chat braucht.
Die Erinnerung «👁️ MoveEye · …» gibt es noch nicht (Anlegen gescheitert), bitte neu anlegen. Das Wecken des Haupt-Chats lehnte die Sicherheitsprüfung einmal ab: nicht umgehen, melden.
