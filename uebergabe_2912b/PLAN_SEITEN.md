# Bauplan sim-63 «Menüs als Seiten» (Helfer m0, 29.12.2026)
Grundlage: Abzug /home/claude/s63lesen, Commit 0234b09c (wip-sim-gamen, vor Paket 4 von sim-62). Zeilennummern gelten für diesen Commit.
Am Projekt nichts geändert. Bilder: `/home/claude/arbeit/m0/bilder/`. Messungen: `bild.log`, `messen.log`, `sprache.log`, Skripte daneben.

## Kurz
- **Einfachste Lösung:** eine neue Datei `seiten.gd`. Sie hängt den Inhalt einer Karte (oder eines Teils) beim Öffnen in eine eigene Seite um und beim Zurück an denselben Platz. Kein Menü wird neu gebaut.
- Weil alle Direktsprünge über `UI.set_open` und `UI.set_sub_open` laufen, landen sie ohne Umbau jedes Knopfs auf der richtigen Seite.
- **Probe gemacht** (nur im Testlauf): sechs Karten umgehängt, Stil gewechselt, zurück, gesucht, Handy. Ohne Skriptfehler, Inhalt danach am alten Platz (Bilder 10, 11, 13).
- **Vier Überraschungen:** das Bedienfeld ist heute in allen Sprachen deutsch (A4), der Bedienermodus versteckt «Feineinstellungen» (F), 21 Teile enthalten nur eine zweite Klappe (A3), und mit offenen Karten wird die Leiste auch breiter (A2).

## A. Was heute da ist
### A1. Bilder (Stil «Liste», Szene Camping-Platz)
| Bild | zeigt |
|---|---|
| 01_pc_zu | PC 1600×900, alles zu: Schnellzugriff füllt die obere Hälfte, darunter sind nur 5 bis 6 Hauptmenüs sichtbar |
| 02_pc_offen_oben | PC 1600×900, alles offen: Leiste breiter |
| 03_pc_Szene / Wetter / Besuch (_1440) | je eine offene Karte, Rest darunter |
| 04_pc_nur_gruppen_experte (_1440) | «Nur Gruppen», Experte |
| 05 bis 07_handy | Handy 390×844: Start, Blatt «Mehr», «Alle Einstellungen» |
| 08_handy_wetter, 09_handy_offen_besuch | Karte Wetter; alles offen: links abgeschnitten |
| 10_probe_pc_Wetter / Besuch | Probe: so passt die Karte als Seite, ohne Feinschliff |
| 11_probe_kacheln_Wetter | Probe im Stil «Kacheln» |
| 12_pc_suche_wind | Suche «wind» heute |
| 13_probe_handy_Wetter | Probe am Handy |

Die Bilder _1440 sind 1440×860: der Simulator stellt das Fenster beim Start um, erst der zweite Lauf hat es zurückgesetzt. Das Handy ist ein kleines Fenster am PC, kein echtes Gerät. Handy quer, Browser, Kiosk und TV sind nicht geprüft.

### A2. Länge der Leiste in Punkten (sichtbar: PC 736, Handy 680)
| | alles zu | Nur Gruppen | alles offen | Bildschirme |
|---|---|---|---|---|
| PC, Einfach | 1203 | 5135 | **22 209** | 30 |
| PC, Experte | 1253 | 5272 | **24 068** | 33 |
| Handy, Einfach | 1203 | 5135 | 22 320 | 33 |
| Handy, Experte | 1253 | 5272 | 24 118 | 35 |
| Bergtal, Einfach (ohne Bild gemessen) | 1203 | 5344 | 23 634 | |

- Sobald «Testen» offen ist, wächst die Leiste von 427 auf 542 Punkte und verdeckt mehr Welt; am Handy ist sie links abgeschnitten. Grund: lange Teil-Namen ohne Umbruch. Kurze Namen beheben es.
- Höhe einer Karte allein, Teile zu: Wetter 493, Besuch 434, Szene 508 (Bergtal 654), Testen 286, System 260, Mehr 695. **Als Seite passt fast alles ohne Rollen.**
- Mit allen Teilen: Besuch 5510, Kamerabild 3409, Testen 2602 (Experte), System 2506, Szene 2253, Mover 2112, Wetter 1457.

### A3. Aufbau
- 17 Karten (12 Gruppen, dazu Verbindung, Kameras, PS5-Brücke, Tasten, Mehr; am Kiosk auch «Simulator-PC»), 101 Teile und Unterteile, 483 Einstellungen.
- «Testen» steht nicht dort, wo es in GROUPS steht, sondern vor «Szene»: die Karte ist von Hand gebaut. So lassen.
- **21 Teile enthalten nur eine einzige Klappe** (20 mal «Feineinstellungen», einmal «Servo-Typ»), z. B. Menschen einzeln, Wildtiere, Fahrzeuge, Wärmebild. Man tippt zweimal, bevor man etwas sieht.
- «Einfach» und «Experte» unterscheiden sich im Bedienfeld kaum: «Einfach» klappt das Übrige nur zu.
- **Die langen Erklärungen gibt es schon.** `UI.short()` (ui_style.gd Z. 442) kürzt 194 der 483 Namen und legt den ganzen Text in den Tooltip. Am Touch-Gerät und mit dem Controller sieht ihn niemand. Genau das wird das ⓘ.
- Seit 02.12. startet die Leiste immer ganz zugeklappt.

### A4. Sprachen
Menüs und Einstellungen im Bedienfeld gehen heute **nicht** durch T.t. Auf Französisch umgestellt blieb alles deutsch (`sprache.log`: Titel und acht Zeilen verglichen; laut Code hilft auch ein Neustart nicht). Von den 483 Kurztexten haben 297 schon eine Übersetzung in texte.json, 186 nicht. Siehe Frage 3.

## B. Jede Gruppe: Namen, Wichtiges, Mehr
**Regeln**
1. Gruppennamen bleiben alle (gleich wie MoveEye, Test ui_gemeinsam). Kurz werden nur Teile. Der interne `title` und das an MoveEye gesendete `sub` bleiben lang, nur die **Anzeige** ändert sich.
2. Bis 7 Zeilen braucht ein Menü kein «Mehr» (die 7 ist auch die Faustregel in MoveEye, `menue_faustregel_test.py`). Darüber: Wichtiges zuerst, Rest unter «Mehr <Name>». Die Reihenfolge innerhalb beider Listen bleibt.
3. Das ⓘ zeigt den **heutigen langen Text**. Bei den Teilen ist er meist schon in fünf Sprachen da.
4. «Feineinstellungen» heisst neu «Mehr <Name>». Ist sie der einzige Inhalt eines Teils, steht ihr Inhalt gleich offen auf der Seite (21 Tipps weniger).

Kürzel: **W** = gleich sichtbar, **M** = unter «Mehr», = heisst Name bleibt, ⓘ = langer Text dahinter.

| Gruppe | Zeile heute (Reihenfolge heute) | kurz | Ort | ⓘ |
|---|---|---|---|---|
| **Szene** | Szene · Wie viel los ist | = | W | Tipp «Wie viel los ist» |
| | Fenster nach dem Laden schliessen | Fenster danach zu | M | ganzer Satz |
| | Jahreszeit | = | W | Tipp |
| | Ort in dieser Welt / Standort … (nur in ihrer Szene) | Ort / Standort | W | ja |
| | Mein Zuhause bauen | = | W | Klammer |
| | Uhrzeit | = | W | |
| | Bergtal (nur im Bergtal) | = | W | |
| | Ort von der Karte | Ort auf der Karte | M | Beispiele im Eingabefeld |
| | Foto des Platzes | Platz-Foto | M | ja |
| | Zeit | = | M | |
| | Licht & Nacht | = | M | |
| | Feineinstellungen (3) | offen am Ende von «Mehr Szene» | M | |
| **Wetter** | Wetter · Wind · Echtes Wetter vom Ort · Temperatur | = | W | «alle 10 Minuten, braucht Internet» |
| | Wetterverlauf über die Nacht | Nachtverlauf | M | ja |
| | Regenstärke (gilt auch für Schnee) | Regenstärke | W | «gilt auch für Schnee» |
| | Teil «Mehr Wetter» | **Wolken, Nebel, Schnee** (sonst zweimal «Mehr Wetter») | M | |
| | Natur und Wind | = | M | |
| | Überraschungsnacht · Sichtweite im Nebel | = | M | ja |
| **Besuch** | Vorlagen | = | W | |
| | Besucher hinsetzen | Hinsetzen | M | der Satz darunter |
| | Menschen einzeln | Einzelne Menschen | W | |
| | Gruppen und Alltag | Gruppen | M | langer Name |
| | Mit Hund oder Pferd | Hund und Pferd | M | |
| | Schwierige Fälle (Tarnung, Diebe) | Tarnung und Diebe | M | langer Name |
| | Wildtiere | = | W | |
| | Haus- und Nutztiere | Haustiere | M | langer Name |
| | Vögel und Kleintiere | Vögel, Kleintiere | M | |
| | Fahrzeuge | = | M | |
| | Abläufe | = | W | «Dieb, Einbruch, Paket …» |
| | Von selbst | = | W | «Besuch, der von allein kommt» |
| | Verhalten | = | M | |
| **Kamerabild** | Blickrichtung | = | W | ja |
| | Weitwinkel-Kamera | Weitwinkel | W | |
| | Wärmebild | = | W | |
| | Kopf (Servos) | Kopf | W | «Servos» |
| | Wie echt | = | W | |
| | Schwierige Bedingungen | Erschwerte Sicht | W | langer Name |
| | Feineinstellungen (12) | Mehr Kamerabild | M | |
| **Mover** | Höhe der Kamera · Folge mir · Patrouille · Controller | = | W | |
| | darin: SpaceMouse | = | im Controller | |
| | Feineinstellungen (8) | Mehr Mover | M | |
| **Licht & Ton** (5) | Status-LED & Tasten | LED und Tasten | W | Satz zu den Regeln |
| | Lautsprecher · Mikrofon · Spiel-Ton | = | W | |
| | darin: Stimme (Piper) | Stimme | im Lautsprecher | «Piper» |
| | Umgebungsgeräusche | Umgebung | W | langer Name |
| **Zusatzgeräte** (6) | Wohnwagentür offen · Strom · Netz | = | W | |
| | Bewegungsmelder (PIR) | Bewegungsmelder | W | «PIR» |
| | Zusatz-Bildschirm (SmallTV) | SmallTV | W | langer Name |
| | Feineinstellungen (3: Gas, PIR Zelt, Velo-Sensor) | Mehr Zusatzgeräte | M | |
| **Spiel** (4) | Assistent öffnen · Start · Stopp · Entdecken | = | W | Satz darunter |
| **Wildtier** (3) | Gewehr · Schuss aus der Kopfkamera · Punkte auf 0 | = | W | «unblutig, nur Tiere» |
| **Testen** | MoveEye auf diesem PC starten | = | W | der lange Satz darunter |
| | Erkennung messen (Testlauf, Prüfstand, blinde Flecken) | Erkennung | W | langer Name |
| | Aufnahme: Besuch aufnehmen und genau gleich abspielen | Aufnahme | W | langer Name |
| | Geräusche (…) · Störungen (…), nur Experte | Geräusche · Störungen | W | langer Name |
| | Einbruch-Abläufe (…) | Einbruch | W | langer Name |
| | Diebstahlschutz prüfen (…), nur Experte | Diebstahlschutz | W | langer Name |
| | Trainingsbilder für eine eigene KI | Trainingsbilder | W | «für eine eigene KI» |
| **System** (7), Entwickler (1, bleibt) | Grafik · Updates · Sicherung · Kinder-Modus | = | W | |
| | Karte und Livebild | Karte, Livebild | W | |
| | Start mit dem PC | Autostart | W | langer Name |
| | Gerät & Hilfe | = (im MoveEye-Link genannt) | W | |
| | Grafik › Feineinstellungen (12) | Mehr Grafik | in Grafik | |

**Ausserhalb von GROUPS** (Reihenfolge oben in der Leiste: Verbindung, Kameras, Testen, Szene … System, PS5-Brücke, Tasten, Mehr)
| Karte | Inhalt | Vorschlag |
|---|---|---|
| Verbindung | Senden, Zustand, Tunnel | Tunnel (…) → «Tunnel», Erklärung ins ⓘ; Zustand bleibt sichtbar |
| Kameras | 3 Bilder | Seite wie sie ist |
| PS5-Brücke, Tasten, Simulator-PC | 6 Zeilen; Text und Knopf; 4 Knöpfe | Seite wie sie ist |
| Mehr | 11 Zeilen (Anleitung, Rundgang …) | Seite wie sie ist, kein zweites «Mehr» darin |

**Einzelne Einstellungen:** 181 Kurztexte sind länger als 28 Zeichen, davon 15 in «Einfach». In sim-63 nur diese 15 von Hand kürzen (Liste: `python3 /home/claude/arbeit/m0/zahlen.py`, letzte Zeile). Der Rest bricht wie heute auf zwei Zeilen um und liegt fast ganz unter «Mehr».
**Zeile «links Name, rechts Wert»:** Schalter und Schieber sind schon so. Auswahlfelder stehen heute unter ihrem Namen, neu in derselben Zeile, wenn beides Platz hat.

## C. Einfachste Umsetzung
### C1. Die eine Stelle: `scripts/seiten.gd` (`main.seiten`)
```
func anmelden(b)          # aus _fold_setup für jede Karte in fold_bodies und jeden Teil in sub_bodies; merkt Karte, Eltern-Kette, Schlüssel
func auf(b)               # Inhalt b als Seite; offene Vorfahren sind kein neuer Sprung (Karte nach Teil geöffnet: Teil bleibt)
func zurueck() -> bool    # eine Ebene höher; false = schon auf der Übersicht
func heim()               # ganz zurück, alles am alten Platz
func pfad() -> Array      # z. B. ["Wetter", "Mehr Wetter", "Natur und Wind"]
func rollfeld() -> ScrollContainer   # das gerade sichtbare Rollfeld (Übersicht oder Seite)
var flach := false        # true = alte Klappen am Platz (Suche, Messen in Tests)
```
- Zweites Rollfeld neben dem heutigen (main_menues.gd nach Z. 103): Kopf «‹ Zurück», Titel gross mit ⓘ, darunter die Karte mit dem umgehängten Inhalt. Die Übersicht behält so ihren Rollstand.
- **ui_style.gd, nur vier Stellen:** `hdr.pressed` in fold_card (Z. 714) und sub_fold (Z. 864), dazu `set_open` (Z. 1050) und `set_sub_open` (Z. 875). Hat der Inhalt das Meta «seite» und ist `flach` aus, ruft die Stelle die Seite; sonst wie heute. Nicht angemeldete Klappen (Roboter-Labor, Werkstatt, Entwickler-Fenster, Rückmeldung) bleiben unberührt.
- Der Kopf einer Zeile bleibt der heutige Knopf, der Pfeil zeigt immer ›.
- `zurueck()` und `heim()` laufen vor allem, was am Aufbau rechnet: `set_stil`, `show_panel(false)`, Kinder-Modus, Rundgang, Sprachwechsel. Danach geht dieselbe Seite wieder auf (Pfad merken).

### C2. «Wichtig» und «Mehr»: `scripts/seiten_inhalt.gd`
- Drei Tabellen: `WICHTIG` (Gruppe → ids und Teile aus B), `NAMEN` (langer Teil-Name → kurzer), `KURZ` (id → kurzer Name). Dazu `ordnen(main)`, **ein** Aufruf in main_menues.gd nach `_fine_flatten` (Z. 573).
- `ordnen` legt je Gruppe über 7 Zeilen einen neuen Teil «Mehr <Name>» an und schiebt den Rest in heutiger Reihenfolge hinein. Gruppen mit wenig Zeilen brauchen das nicht: dort heisst nur die vorhandene Klappe «Mehr <Name>».
- **Die Klappe «Feineinstellungen» bleibt als Knoten bestehen** und wird nur offen angezeigt. Der Bedienermodus blendet sie aus (abgleich.gd ab Z. 631). Lägen die Teile darin, wären sie für Gäste weg.
- Schlüssel für fold_mem vor dem Umhängen festhalten (`_fold_key` liest heute den Eltern-Knoten).
- `_apply_simple` (Z. 1328): Sichtbarkeit auch für die Kette darüber zählen (heute eine Ebene «outer»), und Feineinstellungen beim Wechsel zu «Experte» nicht mehr öffnen (Z. 1354), sonst springt die Leiste auf eine Seite.
- ⓘ: kleiner Knopf in Zeilen mit Tooltip-Text; Tipp klappt den Text **unter der Zeile** auf (kein Fenster, geht mit Finger, Maus, Controller). Bei Knöpfen nebeneinander ist kein Platz: dort sammelt das ⓘ neben dem Seitentitel die Erklärungen.

### C3. Suche
`_search` bleibt in der Bedienung gleich: solange etwas im Feld steht, `heim()` und `flach = true`, die Treffer erscheinen am Platz in der Übersicht. Feld leer: zurück zu Seiten. Zwei kleine Verbesserungen gehören dazu: Teile **ohne** Treffer ausblenden (heute bleiben sie stehen, Bild 12) und alle Ebenen darüber öffnen. Kurze **und** lange Namen durchsuchen.

### C4. Bedienung
| Gerät | Verhalten |
|---|---|
| Controller | A öffnet, **B geht eine Seite zurück**, auf der Übersicht schliesst B wie heute (padmap.gd `_menu_tick`, vor Z. 841). Fokus nach dem Öffnen auf die erste Zeile, nach Zurück auf die Zeile, von der man kam |
| SpaceMouse | läuft über denselben gedachten Controller |
| Touch, Handy | Zurück-Geste und Esc: zuerst eine Seite zurück, dann die Leiste zu (handy.gd `_back` Z. 720, `_input` Z. 707). «‹ Zurück» liegt unter dem Suchfeld, das ✕ oben links stört nicht (Probe: Kopf bei 144, ✕ bis 52) |
| Tastatur | Esc geht nur zurück, wenn der Fokus in der Leiste ist: Esc beendet sonst Erkunden, Hinstellen und TV. Bild ↑ / ↓ nimmt `rollfeld()` (tasten.gd Z. 110) |
| Maus | Fokus nur setzen, wenn mit Controller oder Tab geöffnet, sonst drehen die Pfeiltasten die Ansicht nicht mehr |

### C5. Pakete
Basis: fertiger Stand von sim-62 (ändert main.gd, main_menues.gd, handy.gd, padmap.gd). Paket 1 legt zuerst das Gerüst an (seiten.gd und seiten_inhalt.gd mit leeren Funktionen, alle Aufrufe), ein Commit; danach gleichzeitig.
| Paket | ändert | neu |
|---|---|---|
| **1 Rahmen** | ui_style.gd (4 Stellen), main_menues.gd (`_fold_*`, `_search`, `_apply_simple`, `_apply_kids`), main.gd (var, `open_testen`, `show_panel`, `set_stil`, `_test_scroll*`), padmap.gd, tasten.gd, handy.gd `_back` | seiten.gd, werkzeuge/seiten_test.gd |
| **2 Inhalt** | main_einstellungen.gd `_ui_control` (Zeile, ⓘ) | seiten_inhalt.gd, werkzeuge/seiten_inhalt_test.gd |
| **3 Umfeld** | bedienleiste.gd, quick.gd, tour.gd, mehr.gd, news.gd, main_steuerung.gd (`ui_scroll`, `ui_width`), kacheln.gd, Lies mich.txt (Z. 363), bestehende Tests | Bilder PC und Handy in drei Stilen |

texte.json und UEBERGABE.md ändert nur, wer zusammenführt; jedes Paket liefert seine Texte in 5 Sprachen als Datei. Zusammenführen: 1, 2, 3.

### C6. Tests
**Anpassen (Verhalten ändert sich nach Auftrag):**
- `sim_drei_wuensche_test` (Z. 72 bis 79: Zustand «close», «Meine Ansicht»; hängt an Frage 2)
- `sim_einst_karten_test` (offene Karte: Rahmen, Linie, ▾; im Modus `flach` weiter prüfen, dazu die Seite)
- `sim_stil_test`, `sim_kacheln_k1` bis `k3` (öffnen über `_fold_all("open")` und set_open; mit `flach` weiter gültig, dazu eine offene Seite je Stil)
- `tasten_test` (Z. 125: öffnet alle Karten, damit das Menü lang wird)
- `spacemouse_test` (Z. 1020: drückt die Köpfe von aussen nach innen), `ruhig_start_test` (Z. 243), beide nur falls nötig

**Müssen unverändert grün bleiben:** `ui_gemeinsam`, `neu_sim`, `hp_kiosk`, `ps5_bruecke`, `roboter_menue`, `werkstatt_klappen`, `jahreszeit`, `laden`, `ton_ausgang`, `tunnel_anzeige`, `ein_fenster`, `gamen_start`, `spiel_pause`, `pads`, `pad_ps5`, `fenster_dock`, `sim_fenster_handy`, `start_hell`, `sim_texte.py --pruefen`.

**Neu (mit der alten Fassung rot):**
- `seiten_test`: jede Karte und jeder Teil einmal auf und zurück, danach gleiche Eltern und Reihenfolge; nie zwei Seiten offen; alle Sprünge aus D; Stilwechsel, H, Kinder-Modus und Szenenwechsel bei offener Seite; B, Esc, Zurück-Geste; Leiste nie breiter als 430.
- `seiten_inhalt_test`: **alle 483 ids** erreichbar, höchstens 7 Zeilen plus «Mehr» je Gruppe (Experte: 8 in «Testen»), Reihenfolge wie heute, an MoveEye gesendete Namen unverändert, Bedienermodus zeigt dieselben Teile wie vorher, jeder kurze Name in 5 Sprachen.

## D. Direktsprünge in Untermenüs
| Von | Weg | Ziel | nötig |
|---|---|---|---|
| Kachel «Testen» (quick.gd Z. 138), Handy Mehr › Testen (handy.gd Z. 1057) | main.gd `open_testen` Z. 2565 | Testen › Erkennung | Rollen auf die Karte weglassen |
| Kachel und Handy «Trainingsbilder» (quick Z. 148, handy Z. 1058) | `open_train` Z. 2579 | Testen › Trainingsbilder | öffnet zuerst Erkennung: letzter Aufruf gewinnt |
| Entwickler «Störungen testen» | `_open_stoer` Z. 2586 | Testen › Störungen | gleich |
| Mehr › Updates | mehr.gd `open_updates` Z. 363 | System › Updates | `_open_sys_part` sucht mit `is_ancestor_of`: vorher `heim()` |
| Mehr › Hell / Dunkel / Rotlicht | `open_grafik` Z. 368 | System › Grafik | gleich |
| ☰ › Alles unter «Mehr»; /control mehr card | `show_card` Z. 342 | Karte Mehr | nichts |
| «Neu in dieser Version» | news.gd `goto_setting` Z. 290, `_open_item` Z. 317 | z. B. pad_inv_y → Mover › Controller; news_popup, update_mode → System › Updates; foto_tex → System › Grafik › Mehr Grafik | öffnet Teil, dann Vorfahr: die Regel in `auf()` hält den Teil |
| dasselbe | `goto_menu` Z. 331 | System/Sicherung, System/Gerät & Hilfe | vergleicht mit dem langen `title`: darum bleibt er |
| Rundgang | tour.gd `_card` Z. 100, `_quick_part` Z. 107 | zeigt auf Kacheln, Verbindung, Mehr | `heim()` beim Start |
| /control `ui_scroll` (nur Tests) | main_steuerung.gd Z. 90 | Karte mit allen Teilen | im Modus `flach` |
| Kachel «Bewachte Sachen», Gegenstände, Assistent, Spielen, Karte | eigene Fenster | | nicht betroffen |

Text-Hinweise wie «System → Grafik» bleiben richtig, weil die Gruppennamen bleiben. **Anzupassen:** «Wetter → Überraschungsnacht» (jetzt unter «Mehr Wetter»).

## E. Knöpfe und gemerkter Stand
| Heute | mit Seiten | Empfehlung |
|---|---|---|
| Alle aufklappen | widerspricht den Seiten | weg (vom Besitzer bestätigt); intern für Tests behalten. Der Text in ui_gemeinsam.json bleibt, MoveEye braucht ihn |
| Alle zuklappen | wäre «zurück zur Übersicht», das macht schon «‹ Zurück» | **Frage 2** |
| Nur Gruppen | sinnlos: es ist nie mehr als ein Menü offen | **Frage 2** |
| Meine Ansicht | sinnlos: öffnete mehrere Karten auf einmal | **Frage 2** |
| fold_mem (gespeichert) | wird nicht mehr gebraucht | weiter lesen und speichern, nicht löschen: eine ältere Version liest es |
| Start | immer zu | immer auf der Übersicht, wie heute |
| Leiste zu und wieder auf (H) | Karten blieben offen | dieselbe Seite wieder zeigen |
| Einfach / Experte | mit MoveEye abgeglichen | bleibt. Experte zeigt wie heute zusätzliche Teile |
| Roboter-Labor: eigene Knöpfe «Alle zuklappen · Nur Gruppen · Alle aufklappen» | eigenes Fenster mit Reitern | in sim-63 unverändert, dem Besitzer melden |

## F. Risiken
| Risiko | Vorschlag |
|---|---|
| Umgehängter Inhalt kommt nicht an den alten Platz (Stilwechsel baut um) | immer zuerst `heim()`; Test vergleicht Eltern und Reihenfolge |
| **Bedienermodus** blendet «Feineinstellungen» aus: Teile darin wären für Gäste weg | «Mehr» ist ein eigener Teil, nicht dieselbe Klappe (C2); Test |
| **Kamerabilder:** bei H schweben sie heute dort weiter, wo die Karte war. Liegt die Übersicht verdeckt, gilt die Karte als unsichtbar, die Bilder blieben weg | `show_panel(false)`: zuerst `heim()`, danach Seite wieder öffnen |
| «Mehr» kommt oft vor (Karte «Mehr», «Mehr Wetter») | immer mit Namen, nie nur «Mehr» |
| Drei Ebenen tief (Wetter › Mehr Wetter › Natur und Wind) | Regel 4 in B spart die vierte |
| Stil «Kacheln»: Seite Wetter 909 statt 487 hoch | rollt, ist dort üblich |
| Im Fenster «Klassisch» zeichnet die offene Karte einen eigenen Rahmen um den Inhalt | auf der Seite ausschalten; nicht ausprobiert |
| ⓘ verdoppelt die Schritte mit dem Controller | ⓘ nur mit → erreichbar, nicht in der Reihe nach unten |

## Fragen an den Besitzer
1. **Was geschieht mit dem Schnellzugriff (12 Kacheln) oben?** Er braucht rund 420 Punkte, darum sieht man beim Start nur 5 bis 6 Hauptmenüs.
   A: eigene erste Zeile «Schnellzugriff ›» mit eigener Seite, dann passen fast alle Hauptmenüs auf einen Blick. B: bleibt oben wie heute.
   **Empfehlung: A.** So steht es im Plan («nur die Hauptmenüs»). Nachteil: ein Tipp mehr bis zu den Kacheln.
2. **«Alle zuklappen», «Nur Gruppen» und «Meine Ansicht» haben mit Seiten keinen Sinn mehr. Dürfen sie im Simulator weg?**
   A: alle drei weg, «Darstellung» behält nur die Symbole. B: statt der drei ein Eintrag «Letzte Seite wieder öffnen».
   **Empfehlung: A.** In MoveEye bleiben sie.
3. **Das Bedienfeld ist heute in jeder Sprache deutsch. Wie viel gleich mit übersetzen?**
   A: Menünamen, Teile, «Zurück», «Mehr» und neue Kurznamen in fünf Sprachen; die einzelnen Einstellungen später als eigener Auftrag. B: alles jetzt, das sind zusätzlich rund 190 Texte in vier Sprachen, dazu die langen Erklärungen.
   **Empfehlung: A.** Dann ist die Seite in anderen Sprachen vorübergehend gemischt.

## Antworten des Besitzers (29.12.2026, 15:10, Fragerunde, Schlussfrage OK)
1. Schnellzugriff: eigene erste Zeile «Schnellzugriff ›» mit eigener Seite (A).
2. «Alle zuklappen», «Nur Gruppen», «Meine Ansicht»: alle drei weg im Simulator (A), in MoveEye und im Roboter-Labor bleiben sie. «Alle aufklappen» fällt ebenfalls weg.
3. Sprachen (vom Chat entschieden): A, Menünamen, Teile, «Zurück», «Mehr», Kurznamen und neue Texte in fünf Sprachen; die einzelnen Einstellungen später.
