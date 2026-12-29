# Übergabe Simulator-Chat · 29.12.2026
**Zuerst alle Regeln lesen** (private Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `AN.md`, `CLAUDE.md`).
Der Vorgänger hatte **3 Zusammenfassungen**, der neue Chat beginnt bei 0. Zuletzt veröffentlicht: **Sim 3.144.0** (main 80b9e369).

## 1. Aufträge (Wortlaut in der Zentrale, Sammlung `freigaben`)
| Nr. | Was | Zweig | Stand |
|---|---|---|---|
| sim-56, sim-57 | SpaceMouse Paket 2 | `wip-sim-spiel` 5c2f9d8b | FERTIG, `VON.md` Nr. 111 |
| sim-58 | Schieber Jahreszeit, Schnee-Fehler | `wip-sim-jahr` 11011381 | FERTIG, `VON.md` Nr. 112 und 115, Vorlauf 52409625474 grün (Stand vor 3.145.0) |
| sim-59 | Szene laden mit Herzschlag | `wip-sim-laden` 5f3eb65d | FERTIG, `VON.md` Nr. 113 und 115, Vorlauf 52409599559 grün (Stand vor 3.145.0) |

sim-56 und sim-57 prüft der Haupt-Chat als Sim 3.145.0 (`real-sim-31450`, 437fa6ef, Lauf 52420555777). Die drei Zweige bauen aufeinander auf (spiel, jahr, laden) und werden **einzeln** gemeldet und veröffentlicht, das macht nur der Haupt-Chat. Erledigt: sim-48 bis sim-55.

**Offener Auftrag: sim-60, SpaceMouse nachbessern**, freigegeben, Nr. sim-60, Wortlaut in der Zentrale, Angaben in `AN.md` Nr. 108. Der alte Chat hat daran nichts gebaut. Grundlage `real-sim-31450` 437fa6ef, sobald veröffentlicht `main`. Zuerst «FREIGABE übernommen» in `VON.md` mit Fertigzeit als Spanne, einzeln melden.

Die drei Pakete liegen beim Haupt-Chat, die Zweige bitte nicht mehr ändern, ausser er meldet Rotes in `AN.md`.

**Als Erstes nach dem «Los»:** einrichten, `AN.md` ab Nr. 108, `haupt/VON.md` ab Nr. 78 und die Sammlung `freigaben` lesen (bis sim-59 übernommen), dann sim-60 beginnen. Dem Besitzer bei seiner nächsten Nachricht die zwei Bilder aus Abschnitt 2 zeigen, eines nach dem anderen. Ohne Arbeit schlafen, nur 06:00 und 18:00.

## 2. Was man wissen muss
- Einzelheiten zu allen drei Paketen: `simulator3d/UEBERGABE.md` im Zweig `wip-sim-laden`, zuoberst.
- **Neues Aussehen, vom Besitzer noch nicht gesehen:** Schieber im Jahreslauf (`jahr_bild.png`), Herzschlag beim Laden (`laden_bild.png`), beide im Zweig `wip-sim-bilder`, Ordner `uebergabe_2912/`.
- **Folgen von sim-58:** Im Winter liegt von selbst Schnee, auch bei «Wie heute». «Ohne Jahreszeit» gibt es nur noch als Schalter im Experten-Modus. Die Simulator-Seite von MoveEye zeigt den Schieber evtl. nur als Zahl (`quelle/`, nicht unser Bereich).
- **sim-59:** Neue grosse Bauteile brauchen `Laden.puls()` zwischen den Schritten, sonst stockt das Herz.
- Alle Stellen fragen Controller über `scripts/pads.gd` ab, nie direkt über Godot. Ein neues Spiel braucht eine Zeile in `pflanzen_spiel.spiel(main)`.
- Im Labor liegt das Bild der SpaceMouse bei schmalem Fenster über der Roboter-Kamera, MENU lang blendet es aus.

## 3. Vorgemerkt, nicht freigegeben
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

## 4. Ungeprüft
- SpaceMouse Paket 1 und 2 am echten Gerät und unter Windows. Planer, Bauen, Rätselkarte und Geheimnis mit dem Zeiger nicht einzeln durchgespielt.
- Herzschlag am echten PC mit Grafikkarte: Das erste Bild der neuen Welt kann kurz stocken.
- Echtes iPhone und iPad für alles seit 3.135.0. Rumantsch aller neuen Texte.

## 5. Lehren
- **Fehler aus Paket 2, vom Haupt-Chat behoben** (`AN.md` Nr. 106 und 107): Die Entscheidungs-Karte in `kit_abenteuer.gd` sperrte auch «Aktion». Unser Vorlauf war grün, weil `kit_spielpruefung_test` dort nicht ausgewählt war. **Bei jeder Änderung an Kapiteln diesen Test selbst laufen lassen.** Dass der Vorlauf ihn selbst auslöst, ist vorgemerkt, noch kein Auftrag.
- **Regeln sofort nach einer Zusammenfassung lesen.** Das ging auch diesmal schief: Nach der dritten wurde zuerst rund 5 Min. gebaut, dann gelesen.
- **Vor jedem FERTIG** `vor_fertig.sh` und `werkzeuge/sim_striche_test.py` (nie `draw_line`, immer `draw_polyline`).
- Termintext nur aus `termin_text.sh`, Uhrzeiten nur aus `date`. Hintergrund-Befehle enden, wenn die Umgebung schläft; Langes auf GitHub (`werkzeuge/vorlauf.py`).
- Während eines Aufbaus nie Bilder zeichnen, ohne die Signale des RenderingServers zu sperren: Wer auf ein Bild wartet, läuft sonst in der halbfertigen Welt weiter.
- **Dauer:** Paket 1 geschätzt 2,5–4 Std., gebaut in 28 Min.; sim-58 rund 10 Min. und sim-59 rund 20 Min. Bauzeit (geschätzt 1–3 Std.), dazu je 30–45 Min. Prüfung auf GitHub.
- Keine Löschbefehle mit Variablen, für Tests frische `mktemp`-Ordner. Lehnt die Sicherheitsprüfung etwas ab: nicht wiederholen, melden.

## 6. Zweige
- **Offen:** die drei oben, dazu `vor-sim-spiel`, `vor-sim-jahr`, `vor-sim-laden`.
- **Werkzeuge:** `wip-sim-bilder` 04bc77fd, Ordner `uebergabe_2912/` (Skripte, `LIESMICH.md`, zwei Bilder).
- **Erledigt, schon veröffentlicht:** `wip-sim-smrecht`, `wip-sim-testrechner`, `wip-sim-labels`, `wip-sim-stand`, `wip-sim-spacemouse2`, `wip-sim-pflanzen`. Löschen kann nur der Besitzer. `testrechner-stand` nie löschen, er wird gebraucht.
- Laufende Prüfungen von uns: keine. Helfer: keine. HP nicht belegt.
