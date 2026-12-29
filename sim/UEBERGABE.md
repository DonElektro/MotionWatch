# Übergabe Simulator-Chat · 29.12.2026, abends
**Zuerst alle Regeln lesen** (private Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `AN.md`, `CLAUDE.md`).
Der Vorgänger hatte **2 Zusammenfassungen**, der neue Chat beginnt bei 0. Zuletzt veröffentlicht: **Sim 3.149.0** (main 059773bd, sim-61).
Gelesen bis: `AN.md` Nr. 121, `haupt/VON.md` Nr. 93, `freigaben` sim-66.

## 1. Aufträge (Wortlaut in der Zentrale, Sammlung `freigaben`)
| Nr. | Was | Zweig | Stand |
|---|---|---|---|
| sim-62 | Gamen und «MoveEye testen» | `wip-sim-gamen` 543ab952 | FERTIG, `VON.md` Nr. 135, beim Haupt-Chat vorgemerkt, nicht mehr ändern |
| sim-63 | Menüs als Seiten | `wip-sim-seiten` a079a51f | gebaut, in Prüfung, siehe Abschnitt 2 |
| sim-64 | Schalter «Tablet» | noch keiner | freigegeben, nichts gebaut |
| sim-65 | Zusatz Tablet: Ansicht «Tablet-PC» von selbst, beim Schreiben nie auf Handy | mit sim-64 | freigegeben, nichts gebaut |
| sim-66 | SpaceMouse im Spiel: Bild sichtbar, ESC öffnet die Pause | mit sim-64 | freigegeben, nichts gebaut |

## 2. sim-63 fertig machen
1. **Zweiten Vorlauf** auswerten 52571041279 (`vor-sim-seiten` d4f73837). Der erste (52563883260) fand: `draw_line`, die Prüfung der SpaceMouse in `seiten.gd`, zu lange Kachel-Namen in Französisch und Italienisch mit der breiten Schrift von GitHub. Alles behoben. Rot war auch `spurlos_fern_test` (MoveEye, `quelle/`, nicht von uns), beobachten.
2. **Bilder zeigen**, der Besitzer hat sie noch nicht gesehen: `menues_handy.png` und `menues_pc.png` im Zweig `wip-sim-bilder`, Ordner `uebergabe_2912b/`.
3. **FERTIG** mit Neuerung in fünf Sprachen, «So testest du» und diesen eigenen Entscheiden: Menünamen, Teile und neue Texte fünfsprachig, die einzelnen Einstellungen später · «Controller» zeigt zwei Zeilen · das ⓘ klappt am Platz des Namens auf · «Fenster danach zu», «Nachtverlauf» und «Regenstärke» nicht umbenannt · leere Teile erscheinen in «Einfach» nicht mehr · «Erkennung messen» macht die Leiste nicht mehr breiter · der Rundgang hat einen neuen Schritt «Die Menüs» · am Handy öffnen Testen, Updates, Grafik und Rundgang «Alle Einstellungen» · lange Kachel-Namen werden kleiner geschrieben · die Prüfung der Leistenbreite erlaubt 440 statt der zuerst angesetzten 430 (mit der Schrift von GitHub sind es 437, vor sim-63 waren es 450) · im Roboter-Labor bleiben «Alle aufklappen» und die anderen Knöpfe.
Einzelheiten: `simulator3d/UEBERGABE.md` im Zweig, Bauplan `PLAN_SEITEN.md` in `uebergabe_2912b/`.

## 3. Danach sim-64, sim-65 und sim-66 zusammen
- Basis `wip-sim-seiten`. **Zuerst `scroll_tablet.md` lesen** (`uebergabe_2912b/`): Im Linux-Programm geht Ziehen heute gar nicht, `emulate_touch_from_mouse` macht es möglich, Regler brauchen einen eigenen Schutz, `is_touchscreen_available()` wird dann überall wahr.
- Selbst entschieden: Geht der Schalter auf Aus, gilt wieder die vorherige Ansicht.
- sim-66 ersetzt den Punkt aus sim-62, dass das Bild der SpaceMouse beim Gamen nur bei «Immer» erscheint. Die Taste ESC einer Tastatur im Spiel mitprüfen.
- Offene Frage an den Besitzer, hält nichts auf: Ging das Wischen am Tablet früher im Programm oder im Browser?
- **Kapitel 8** baut ein eigener Chat: nichts daran bauen, `KAPITEL_PROBE` in `kit_abenteuer.gd` nie anfassen, Änderungen an `kit_hud.gd`, `kit_abenteuer.gd` und `kit_figur.gd` in `VON.md` ankündigen.

## 4. Vorgemerkt, nicht freigegeben
- **Für die nächste Sim-Version, Wunsch des Haupt-Chats** (`AN.md` Nr. 81): Neue Skripte, die das Browser-Labor lädt, sollen `roboter_web_test` im Vorlauf auslösen (`werkzeuge/ci_auswahl.py`).
- **Den Besitzer einzeln fragen, ein Punkt pro Antwort:**
  1. «Gegen MoveEye» auch immer auf «Normal», wie die Patrouille?
  2. Schalter bei «Frei erkunden» auch unter Figur?
  3. Kurze Texte mit «…» in den Kacheln: ganzer Text erst beim Antippen. Gut so?
  4. Digitaler Rucksack: Kopf oben fest stehen lassen?
  5. Figur, Kinder-Modus und TV haben kein sichtbares × (die Pausen haben es seit sim-62).
  6. Handy quer, Stil Klassisch und Liste: ☰ und nach dem Drehen auch Figur und Karte liegen ungünstig.
  7. Roboter-Labor quer: Teile überlappen.
  8. Dunkle Pünktchen im hellen Aussehen.
  9. Logo im Kinder-Modus.
  10. Am Handy liegen im Bedienfeld × und «MoveEye nicht verbunden» über dem Logo (`VON.md` Nr. 136, war schon vorher so).
- **Noch nicht gesagt:** Das Bedienfeld im Labor wird bei 360 px verkleinert (alt). Bei den Kacheln nicht erwähnt: gewähltes Feld mit blauem Rahmen, Reiter als runde Knöpfe, Fundbuch ohne Papierfarbe, Prüfstand mit − und +, neutrale Kacheln im Kinder-Modus.
- **Funde, nicht geändert:** Der Dunst an den Bergen flackert etwa alle 0.5 s kurz (nur mit Software-Renderer gesehen). `tent_wind` und `zeltstoff` rechnen noch so falsch wie früher die Pflanzen. Die Wolken springen wohl beim Verstellen des Windreglers (nur am Code gesehen).

## 5. Ungeprüft
- sim-61 bis sim-63 auf echten Geräten, mit Controller, SpaceMouse, im Kiosk und im Browser, Handy quer bei den Menüs. Rumantsch aller neuen Texte.
- `spacemouse_test` ist lokal mit `--fixed-fps 60` rot, auch auf dem alten Stand, auf GitHub war er bei sim-62 grün.

## 6. Lehren
- **Lokal grün, auf GitHub rot:** GitHub hat eine breitere Schrift. Mit `FONTCONFIG_FILE=fonts_dejavu.conf` zeigt sich das auch lokal.
- **Vor jedem Vorlauf** `werkzeuge/sim_striche_test.py`, `werkzeuge/sim_texte.py --pruefen` und `pads_test`. Das hätte bei sim-63 zwei rote Prüfungen erspart.
- Tests, die auf Anzeigen mit echter Zeit warten, mit einer Bedingung statt einer festen Wartezeit schreiben, sonst sind sie unter Last rot.
- Höchstens zwei Godot-Läufe gleichzeitig, sonst wird der Speicher knapp. Ein Worktree mit Godot-Import braucht rund 3 GB, alte entfernen.
- Die Umgebung kann neu starten: Helfer oft committen lassen, danach mit SendMessage fortsetzen.
- **Dauer:** sim-62 rund 4 Std. samt drei Vorläufen, sim-63 rund 2 Std. Bau, dazu die Prüfung (30–45 Min. pro Vorlauf).

## 7. Zweige
- **Offen:** `wip-sim-gamen`, `wip-sim-seiten`, dazu `vor-sim-gamen` und `vor-sim-seiten`.
- **Werkzeuge und Bilder:** `wip-sim-bilder`, Ordner `uebergabe_2912b/` (neu) und `uebergabe_2912/`.
- **Erledigt, schon veröffentlicht:** `wip-sim-start` und die älteren. Löschen kann nur der Besitzer. `testrechner-stand` nie löschen, er wird gebraucht.
- Helfer: keine. HP nicht belegt.
