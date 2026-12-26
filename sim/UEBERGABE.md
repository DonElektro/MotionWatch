# Übergabe Simulator-Chat · 27.12.2026
**ENTWURF, der Film ist noch nicht fertig. Erst gültig, wenn in `VON.md` «ÜBERGABE BEREIT» steht.**
**Zuerst alle Regeln lesen** (private Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `AN.md`, `CLAUDE.md`).
Der Vorgänger hatte **2 Zusammenfassungen**, der neue Chat beginnt bei 0. Zuletzt veröffentlicht: **Sim 3.138.0** (main 548cf730).

## 1. Aufträge, Reihenfolge fest (Wortlaut in der Zentrale, Sammlung `freigaben`)
| Nr. | Was | Stand |
|---|---|---|
| sim-37 | Pflanzen im Spiel ruhiger, `AUFTRAG_pflanzen.md` | Korrektur gebaut, Film: siehe 2 |
| sim-40 | Simulator startet hell, `AUFTRAG_hell.md` | nicht begonnen. Start, sobald der Film fertig ist, mit den Pflanzen bündeln |
| sim-39 (ändert sim-36) | SpaceMouse, `AUFTRAG_spacemouse.md` | nicht begonnen. Nach dem hellen Start, **eigener Zweig**, am Schluss Testversion für Windows, dann anhalten |

Alle drei nur bauen und testen, **Veröffentlichen nicht freigegeben**. Achtung: sim-38 ist etwas anderes (Sim 3.138.0, erledigt). Erledigt: sim-34, sim-35, sim-38.

## 2. Pflanzen (sim-37): Zweig `wip-sim-pflanzen`
(folgt mit dem Schlussbericht des Helfers)

## 3. Den Besitzer einzeln fragen, ein Punkt pro Antwort, nichts davon ist freigegeben
1. Kurze Texte mit «…» in den Kacheln: ganzer Text erst beim Antippen. Gut so?
2. Digitaler Rucksack: Kopf oben fest stehen lassen?
3. Pausenmenüs, Figur, Kinder-Modus und TV haben kein sichtbares ×.
4. Handy quer, Stil Klassisch und Liste: ☰ und nach dem Drehen auch Figur und Karte liegen ungünstig.
5. Roboter-Labor quer: Teile überlappen.
6. Dunkle Pünktchen im hellen Aussehen.
7. Logo im Kinder-Modus.

Ihm schon gesagt (27.12.): Bei breiter Schrift stehen die Abzeichen im Entdeckungsbuch zu zweit statt zu dritt, einige Titel sind kleiner. **Noch nicht gesagt:** Bedienfeld im Labor wird bei 360 px verkleinert (alt) · beim Zeigen der Kacheln-Bilder nicht erwähnt: gewähltes Feld mit blauem Rahmen (Szene, Tageszeit), Reiter als runde Knöpfe, Fundbuch ohne Papierfarbe, Prüfstand mit − und +, neutrale Kacheln im Kinder-Modus.
Die älteren offenen Punkte (Bergtal wirkt dunkel, «Menü» über «Hund steuern», Hospiz, Griff in Kapitel 7) sind weiter nicht entschieden. Nichts bauen ohne Freigabe, auch wenn der helle Start den ersten vielleicht löst.

## 4. Ungeprüft
- Echtes iPhone und iPad für alles seit 3.135.0, auch für die Kacheln.
- Schriften von Windows, Mac und Browser. Hier läuft Inter, GitHub sehr wahrscheinlich DejaVu (breiter).
- Rumantsch aller neuen Texte.
- `hospiz_wege_test` war zweimal erst im zweiten Versuch grün, nicht untersucht.

## 5. Lehren
- **Neue Skripte, die `roboter_labor.gd` lädt,** gehören in `export_presets.cfg` («Roboter-Labor Web»). `roboter_web_test` vor jedem FERTIG selbst laufen lassen: bei den Kacheln fehlten sieben Dateien.
- Oberflächen-Tests auch mit DejaVu laufen lassen (`lauf_dejavu.sh`). Rollbalken, die auf und zu gehen, können den Simulator endlos anhalten.
- Grenze je Godot-Test auf GitHub: 900 s, darum lange Tests aufteilen, Kopfzeile `## CI: --fixed-fps 60`.
- Test-Ergebnis nie am Text «EXIT 0» ablesen: Rückgabewert, OK-Zeilen und Skriptfehler zählen (`lauf_b.sh`).
- Aufträge an Helfer mit dem genauen Wortlaut der Freigabe. «Behoben» erst melden, wenn die Belege selbst geprüft sind.
- Reihenfolge bei Termin und Wecken hält `termin.sh` ein, Uhrzeiten nur aus `date`.
- Höchstens zwei Godot gleichzeitig (`godot2.sh`), eigenes HOME je Lauf, jeder Worktree braucht einmal den Import.
- Dauer: Kacheln Teil B vom Beginn bis ganz grün rund 11 Std. (26.12.).
- Weiter gültig: nie `push -f`, Termine nur mit `send_later`, vor dem Push `landkarte.py` und `sim_texte.py --pruefen`, am HP übersetzt der erste Start die Shader und kann 20 s und mehr stehen.

## 6. Zweige
- **Weiterführen:** `wip-sim-pflanzen` (Pflanzen und heller Start).
- **Bilder und Werkzeuge:** `wip-sim-bilder` (öffentlich).
- **Erledigt, schon in 3.138.0:** `wip-sim-naechste` e3a6865e, `wip-sim-kacheln`, `-k1`, `-k2`, `-k3`, `wip-sim-kaestchen`, `wip-sim-fehler`, `vor-sim-naechste`. Löschen kann nur der Besitzer.
- Laufende Prüfungen auf GitHub: keine von uns. HP nicht belegt.
