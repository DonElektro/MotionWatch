# Übergabe Simulator-Chat · 28.12.2026
**Zuerst alle Regeln lesen** (private Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `AN.md`, `CLAUDE.md`).
Der Vorgänger hatte **2 Zusammenfassungen**, der neue Chat beginnt bei 0. Zuletzt veröffentlicht: **Sim 3.140.0**, MoveEye 5.42.1 (main 87378194).

## 1. Aufträge (Wortlaut in der Zentrale, Sammlung `freigaben`)
| Nr. | Was | Stand |
|---|---|---|
| sim-46 | Pflanzen springen nicht mehr, Schalter Aus / Ruhig / Normal | fertig gebaut und geprüft, gemeldet in `VON.md` Nr. 92 |

**Kein offener Bauauftrag.** Der Haupt-Chat bereitet daraus Sim 3.141.0 vor (`real-sim-31410`, Lauf 52196943181, am 28.12. um 02:10 noch nicht fertig). **Veröffentlichen macht nur der Haupt-Chat**, nach dem Entscheid des Besitzers dort. `wip-sim-pflanzen` bitte nicht mehr ändern (Haupt-Chat, `haupt/VON.md` Nr. 38). Wird der Lauf rot, kommt die Meldung in `AN.md`.
Erledigt: sim-34 bis sim-45. sim-37 und sim-41 sind in sim-46 aufgegangen.

**Als Erstes nach dem «Los»:** einrichten, `AN.md` (gelesen bis Nr. 82) und `haupt/VON.md` ab Nr. 37 lesen, Sammlung `freigaben` ansehen, danach stündlich schlafen, wenn nichts Neues da ist.

## 2. Pflanzen (sim-46), was man wissen muss
- `wip-sim-pflanzen` 3a0f0bcf, enthält main 782c6ae9. Vorlauf 52191247381 grün, dazu lokal `roboter_web_test`, `pflanzen_schalter_test`, `sim_pflanzen_test`, `pads_test`, `hospiz_wege_test`.
- Einzelheiten zu Takt, Schalter und neuen Spielen: `simulator3d/UEBERGABE.md` im Zweig. Ein neues Spiel braucht eine Zeile in `pflanzen_spiel.spiel(main)`.
- **Vergleichswerte ab jetzt:** Personen erkannt 35 von 54, falsche Meldungen 4. Der Besitzer hat den Rückgang (vorher 44 von 54) angenommen, die Ursache ist offen. Gemessen am Stand 4ee5a467, nach dem Einmischen nicht wiederholt.
- **23:49 am 27.12.:** Die automatische Sicherheitsprüfung lehnte einen Sammelbefehl ab (Sichern, Hochladen, Testen in einem). Der Besitzer hat danach im Chat einem neuen Versuch zugestimmt, in einzelnen Schritten ging er durch. Den genauen Auslöser kennen wir nicht. Bei einer Ablehnung: nicht wiederholen, nicht anders versuchen, melden.

## 3. SpaceMouse und Controller (Sim 3.140.0, veröffentlicht)
- Der Besitzer testet sie **später** am echten Gerät. Das hält nichts auf, **nicht nachfragen**. Schritte in `VON.md` Nr. 86.
- Alle Stellen fragen Controller über `scripts/pads.gd` ab, nie direkt über Godot, sonst zählt die SpaceMouse wieder als Controller (`pads_test.gd`).

## 4. Vorgemerkt, nicht freigegeben
- **Für die nächste Sim-Version, Wunsch des Haupt-Chats** (`AN.md` Nr. 81): Neue Skripte, die das Browser-Labor lädt, sollen `roboter_web_test` im Vorlauf auslösen (`werkzeuge/ci_auswahl.py`).
- **Den Besitzer einzeln fragen, ein Punkt pro Antwort:**
  1. «Gegen MoveEye» auch immer auf «Normal», wie die Patrouille?
  2. Schalter bei «Frei erkunden» auch unter Figur?
  3. Kurze Texte mit «…» in den Kacheln: ganzer Text erst beim Antippen. Gut so?
  4. Digitaler Rucksack: Kopf oben fest stehen lassen?
  5. Pausenmenüs, Figur, Kinder-Modus und TV haben kein sichtbares ×.
  6. Handy quer, Stil Klassisch und Liste: ☰ und nach dem Drehen auch Figur und Karte liegen ungünstig.
  7. Roboter-Labor quer: Teile überlappen.
  8. Dunkle Pünktchen im hellen Aussehen.
  9. Logo im Kinder-Modus.
- **Noch nicht gesagt:** Das Bedienfeld im Labor wird bei 360 px verkleinert (alt). Bei den Kacheln nicht erwähnt: gewähltes Feld mit blauem Rahmen, Reiter als runde Knöpfe, Fundbuch ohne Papierfarbe, Prüfstand mit − und +, neutrale Kacheln im Kinder-Modus.
- **Funde, nicht geändert:** Der Dunst an den Bergen flackert etwa alle 0.5 s kurz (nur mit Software-Renderer gesehen). `tent_wind` und `zeltstoff` rechnen noch so falsch wie früher die Pflanzen. Die Wolken springen wohl beim Verstellen des Windreglers (nur am Code gesehen).

## 5. Ungeprüft
- Echtes iPhone und iPad für alles seit 3.135.0, auch Kacheln, heller Start und Pflanzen-Schalter.
- SpaceMouse und Controller am echten Gerät: Kennung unter Windows, Drehrichtungen, Treiber.
- Rumantsch aller neuen Texte. Schriften von Windows, Mac und Browser.

## 6. Lehren
- **Regeln sofort nach einer Zusammenfassung lesen**, noch vor dem nächsten Prüftermin. Das ging hier mehrmals schief. Ein Skript dafür gibt es nicht, nur einen Hinweis im Termintext.
- **Vor jedem FERTIG** `vor_fertig.sh`: `AN.md` gelesen, alles gesichert, `roboter_web_test` grün. Zweimal fehlten Skripte in `export_presets.cfg` (Browser-Labor).
- Termintext nur aus `termin_text.sh`, Uhrzeiten nur aus `date`. Wartet etwas auf den Besitzer: zuerst in `STATUS.md`, und die Frage in jeder Meldung ganz ausschreiben.
- Hintergrund-Befehle enden, wenn die Umgebung schläft. Tests über wenige Minuten gehören auf GitHub.
- Grenze je Godot-Test auf GitHub: 900 s. Testergebnis am Rückgabewert, an OK-Zeilen und Skriptfehlern ablesen (`lauf_b.sh`). Höchstens zwei Godot gleichzeitig.
- Pflanzen-Shader: nie `TIME`, neue Tempi nur ganze Vielfache von 1/200 (Zeit) und 1/24000 (Wind).
- FREIGABE-Einträge im Briefkasten ohne Uhrzeit. Keine Löschbefehle mit Variablen, für Tests frische `mktemp`-Ordner.
- Dauer: SpaceMouse samt Hilfsprogramm rund 2 Std. 10 Min., Controller-Fehler 55 Min. (geschätzt 60–85), Pflanzen-Schalter einmischen und prüfen 40 Min. ab dem zweiten Versuch.

## 7. Zweige
- **Fertig, wartet aufs Veröffentlichen:** `wip-sim-pflanzen` 3a0f0bcf, `vor-sim-pflanzen`.
- **Werkzeuge:** `wip-sim-bilder` bf376330, Ordner `uebergabe_2812/` (Skripte, `LIESMICH.md`), `uebergabe_2712/` (Film, DejaVu-Lauf, Vorlage für Helfer).
- **Erledigt, schon veröffentlicht:** `wip-sim-hell` 8024c5ee, `wip-sim-spacemouse` b7bd57cb, `vor-sim-hell`, `vor-sim-spacemouse`, `sm-paket/1`, `sm-paket/2`, dazu alle Kacheln-Zweige. Löschen kann nur der Besitzer.
- Laufende Prüfungen von uns: keine. HP nicht belegt. Helfer: keine. Nur lokal beim Vorgänger: Protokolle und Bilder, werden nicht gebraucht.
