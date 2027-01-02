# Übergabe: Motion Watch 3D-Simulator

Stand: 31.12.2026 · Version **3.159.0** · MoveEye **5.47.0** · Gehäuse **6.3.7** (Drei Spuren ab 03.11.2026: Simulator und MoveEye mit eigenen Nummern, Verträglichkeit über `MW_MIN` in `scripts/abgleich.gd` / `SIM_MIN` in MoveEye Teil 545; 3.0.0 bis 3.55.2 eine gemeinsame Nummer; vorher Simulator 3D-4.85 / MoveEye 2.98.116)

Diese Datei ist der Startpunkt für einen neuen Chat, der den 3D-Simulator weiter ausbaut.

## NEU 3.159.0 (real-sim-31590, 01.01.2027; Nr. haeuser-3, haeuser-8): Bäume statt Kugeln, Vorsorge beim Bauen der Häuser
- Ferienpark, Bergdorf, Hofladen, Pfadilager, Festival: Tannen, Laub- und Obstbäume, Herbst bunt, Winter kahl. Einbau nur `bib_objekte.gd` (vier Stellen). Die Kugeln bleiben im Wärmebild, als Schatten, in Testläufen und auf dem Pi, `MW_PARKBAEUME=alt` zeigt sie.
- Rechenzeit (Software-Grafik): meist -8 bis +4 %, mitten im Wald des Ferienparks normal +27 % (Besitzer: so lassen). **Offen:** echte Geräte.
- `faden_sperre.gd`: Häuser im Hintergrund baut nur noch ein Faden auf einmal (Vorsorge gegen einen möglichen Absturz, Nachweis mit `faden_absturz.gd`).

## Linux: Symbol auf dem Desktop und im Startmenü (Nr. sim-88)
- `desktop_symbol.gd` (`main.desktop_symbol`): fragt beim ersten Start einmal über dem Startbild, «Ja» startet `installieren.sh` aus dem Simulator-Ordner. Später: System › Gerät & Hilfe (`symbol_anlegen`, nur wo es geht). Die Antwort steht in `symbol_frage` (ja / nein), × und Esc zählen als Nein.
- Nie: Kiosk, Simulator-PC des Projekts, `--no-update`, alle Starts ohne Startbild (`gamen.gd OHNE`), Kinder-Modus, mitten im Spiel, `moveeye-sim.desktop` schon da.
- `kleines_fenster.gd`: gemeinsames kleines Fenster, auch für `spacemouse_einrichten.gd`. Test: `desktop_symbol_test`. **Offen:** echtes Linux Mint, echter Pi.

## Live-Bild ohne Stau, SpaceMouse im Browser ist kein Stick (Nr. sim-87)
- `net.gd _stream_tick()`: ein neues Bild geht erst weg, wenn das letzte fort ist, dann gleich das neuste. Dass `c["out"]` leer ist, genügt nicht: Linux nimmt bei langsamer Verbindung mehrere MB an, darum `_unterwegs()` (`/proc/net/tcp6`, `tcp`; erlaubt ist ein halbes Bild). Auf Windows zählt nur `c["out"]`.
- Gemessen mit 110 kB/s (1,8 Bilder/s) über echtes TCP, nach 20 s: vorher 14 bis 17 s alt, nachher 1 bis 2 s, gleich viele Bilder. Schnelle Verbindung unverändert.
- SpaceMouse: im Browser der Seite «Simulator» meldet sie sich als Controller, ihre Ruhewerte kamen als Stick und drehten den Kopf laufend. `explore.gd remote_pad()` nimmt sie nicht mehr an (`Pads.heisst_spacemouse`). Direkt angeschlossen dreht sie den Kopf nur mit ALT.
- Test: `live_bild_test`, `spacemouse_test` (`SM_NUR=ruhe`). **Offen:** echte Geräte, Windows.

## Kein Gras unter Dingen mit Boden, Versionsnummer auf dem Startbild (Nr. sim-86)
- `boden_frei.gd` (`main.boden_frei`): Gras und Blumen werden gestreut wie immer, danach verschwinden die, die im Boden eines Zelts, Wohnwagens, Hauses oder Autos stehen. Flächen = Hindernis-Kästen ab 1,65 m; `main.set_obstacle_boden(true / false)` sagt es fürs letzte Hindernis ausdrücklich (Hochsitz: nein).
- **Wer neue Dinge oder neues Gras baut:** vor `gras_frei()` am Ende von `main._build_scene()`, Gras in die Gruppe «meadow». Gras, das beim Herumgehen entsteht: `main.boden_frei.neu(vis)`. Später hingestellt: danach `main.gras_frei()`.
- Camp beim Erkunden (`erkunden_camp.gd _gras`): eingepackt wächst es wieder. Startbild: `gamen_start.gd`, Knoten «version».
- Test: `gras_frei_test` (ohne Bildschirm nur die Flächen, mit xvfb die Halme selbst).

## NEU 3.158.0 (real-sim-31580, 31.12.2026; Nr. sim-83, sim-84, haeuser-9): Finger-Tasten mit dem Schalter «Tablet», zweiter Finger, Schnee
- **Eine Frage für alle:** `UI.finger()` (`ui_style.gd`) = Touchscreen, den Godot kennt, oder Schalter «Tablet» und zuletzt kein Controller / keine SpaceMouse (`UI.pad_vorn`, gesetzt in `tablet.gd _wer_lenkt`, ein Tipp nimmt es zurück). Nie mehr direkt `DisplayServer.is_touchscreen_available()` fragen (nur `fenster.gd` und `web_demo.gd` tun es noch, mit Absicht).
- `finger_tasten.gd`: Stick und runde Knöpfe für Spiele, die keine hatten: Maggie (`maggie_story.gd`), Schleicher / Wächter (`localplay.gd`), Roboter-Labor (`roboter_labor.gd _finger_tick`). `Zug` nimmt Finger oder linke Maus, je nachdem, was zuerst kommt.
- Grossvater, Erkunden, Hospiz: die vorhandenen Tasten. Neu dort: Wischen mit der Maus (`kit_hud.gd _swipe_input`, `explore.gd finger_umsehen`), zweiter Finger auf Knopf und grünem Stick.
- **Umweg, falls das Tablet nur einen Finger meldet:** Stick loslassen und innert 0,6 s «Springen» = der Sprung geht nach vorn (`_nachlauf`, `nachlauf`).
- **Sprung mit einem Finger beim Erkunden (Nr. sim-85):** `rover_pad.gd nachlauf()` gibt die Richtung sofort an die Figur (`person.cmd`), vorher sprang sie nach kurzer Pause auf der Stelle. **Offen:** echtes Tablet.
- **Zweiter Finger überall (Nr. sim-84, wip-sim-finger2):** Beim Grossvater drückt ein zweiter Finger die runden Knöpfe auch auf iPad und Handy (`kit_hud.gd _zweiter`, fragt `UI.finger()` statt `UI.tablet`). Kurze Tipps zählen genau einmal. **Offen:** echtes iPad und Handy.
- Aus = nichts davon. Test: `finger_tasten_test` (`FINGER_NUR=…`, Bilder `FINGER_BILD=<ordner>`). **Offen:** echtes Tablet.

## NEU 3.157.0 (real-sim-31570, 31.12.2026; Nr. sim-74): Maschinen und Geräte
- `maschinen.gd`: 16 selbst gebaute Geräte (Balkenmäher, Heureihe, Transporter, Bandrechen, Milchkannen, Weidezaun-Gerät, Spaltbock, Motorsäge, Rückewagen, Leiterwagen, Auffahrkeile,
  Kanister, Roller, Schneefräse, Schneeschaufeln, Schlitten) mit dem Baukasten `haeuser_netz.gd`, je ein feines und ein einfaches Netz. Nur Kulisse.
- `maschinen_orte.gd`: wo sie stehen (`ORTE`, je Ort wenige), passend zur Jahreszeit («heu», «schnee», «trocken»), mit Hindernis und Zwilling im Wärmebild. Prüfläufe von MoveEye (Flora «alt»): nichts davon.
  Aufruf am Schluss von `bergtal.gd`, `ferienpark.gd`, `kompakt.gd`, `scenes.gd`. Test: `maschinen_test`, Bilder: `werkzeuge/maschinen_bilder.gd`, `werkzeuge/maschinen_orte_bilder.gd`.

## NEU, noch ohne Nummer (wip-sim-dreibein, 31.12.2026; Nr. sim-72): MoveEye steht auf einem Dreibein
- `dreibein.gd`: drei Beine mit Klemmen und Gummifüssen, Säule zum Ausziehen; `setze(hoch)` macht zuerst die Beine länger (Nabe bis 1,45 m), dann die Säule. Hängt im `rig`,
  darum dreht nur noch der Kopf. Gerät 2 (`device.gd`) hat ein eigenes, auf dem Mover steht eine runde Stange (`mast_pole`, jetzt auch im `rig`). Beides wählt `main.stange(ab)`.
- Ebene 256 / 512 wie das Gehäuse: Die eigene Kopfkamera sieht es nicht, alle anderen schon. Test: `dreibein_test`, Bilder: `werkzeuge/dreibein_bilder.gd`.

## NEU, noch ohne Nummer (wip-sim-besucher, 31.12.2026; Nr. sim-77): Besucher mit den neuen Figuren
- `besucher_schoen.gd`: `menschen.gd before_build` holt dort Gesicht, Haare, Bart, Hut, Brille und Kleider und legt sie als «figur» und «stil» in `Actor.npc_look`. Ort, Wetter und Jahreszeit entscheiden wie bisher.
- Immer der leichte Satz (`stufe` «einfach», 55 000 bis 78 000 Dreiecke statt 180 000 bis 255 000). Höchstens 10 gleichzeitig, auf leichten Geräten 4 und nur ab 32 Bildern pro Sekunde, der Rest wie früher.
- Wie früher bleiben: Testläufe, Prüfstand, Spielrunden (`menschen.gd real()`), Polizei, Kurier, Velofahrer und alles ohne Pakete. Test `besucher_schoen_test`, Gruppenbild `werkzeuge/besucher_bilder.gd`.

## NEU 3.156.0 (real-sim-31560, 31.12.2026; Nr. sim-78): Musik wählen, mit Radio Pilatus
- Licht & Ton › Spiel-Ton › «Musik» (`st_wahl`): `musik_wahl.gd`, ein Kind von `klang.gd`, gefragt in `klang.gd musik_wahl()`. Gespeichert in `user://spielton.json` («wahl»).
- Stücke `pakete/musik/wahl_*.ogg` (nicht im Programm, erst beim Wählen von main geladen, Prüfsumme). Neu bauen: Workflow «Sim-Pakete» mit `auftrag=musik-ganz`, Dateien vom Zweig `auftrag-musik-ganz` holen,
  dann `python3 werkzeuge/musik/eintragen.py`. **Erst nach dem Veröffentlichen auf main ladbar.**
- Radio nur im Browser: `RADIO_JS` legt `window.mwSimRadio` an (Adresse aus radio-browser.info, Reserve wie `radio/index.html`). Es schweigt, wenn MoveEye schon Radio spielt, und in `klang.gd still()`.
- Test `musik_wahl_test` (Radio nachgestellt, nie das echte Internet).

## NEU, noch ohne Nummer (wip-sim-controller, 31.12.2026; Nr. sim-71): «Controller anlernen»
- `pad_lernen.gd` + `pad_lernen_fenster.gd` (Mover › Controller): fragt 16 Tasten und 4 Stick-Richtungen ab, gemerkt pro Kennung in `main.pad_gelernt`. Danach steht in `pads.gd geraete()` statt des
  echten ein gedachter Controller (Gerät 70 + Nummer, `ersatz`, zurück mit `echt()`), gleicher Weg wie bei der SpaceMouse. Kein Spiel muss etwas davon wissen.
- Fehlende Tasten mit gehaltenem Menu (`ERSATZ`): Y / B / A / X = Kreuz, L1 = L3 (rennen), R1 = R3 (Ansicht), L2 = Select. Menu kurz wirkt dann beim Loslassen. Kanex (0ec2:1140): beenden erst nach 3 s
  (`pads.gd menu_lang`). Testfenster `padtest.gd` in der Mitte, zeigt alle Tasten. Test: `pad_lernen_test`, Bilder: `werkzeuge/pad_lernen_bilder.gd`. Nicht am echten Kanex geprüft.

## NEU, noch ohne Nummer (wip-sim-rand, 31.12.2026; Nr. sim-81): Ende der Welt und steile Wände beim freien Erkunden
- `erkunden_rand.gd`: echter Rand (Bergtal 1006 m, Ferienpark 312 m ab Mitte, sonst 178 m), Nebel und Wind auf den letzten 45 m, umkehren mit Bellen. Wegweiser in `tore_von()`:
  Taste «Weiterreisen» oder bis ans Ende der Strasse gehen, Auswahl als Seite «reisen» im Rucksack-Fenster, `reisen(szene)` blendet über. Der Mover behält seine 180 m.
- `erkunden_hang.gd`: bis 35 Grad normal, bis 42 Grad mit den Händen, darüber rutschen (`steigung()` misst das Gelände, eine Stufe zählt nicht). Nur über `kit_figur.gd grenze` und `steil`,
  darum bleiben die Geschichten gleich. Gesichert sind Wanderwege, Tourenwege und Klettersteige (`STEIGE`, Tritte und Seil in `bergtal.gd _steige()`): dort geht es überall hinauf.
- Schalter «Überall hochlaufen» (`main.ex_ueberall`, Entwickler, ab Werk aus). Tests: `erkunden_rand_test`, `erkunden_hang_test`, `erkunden_touren_test`.
- **Nach jeder Änderung am Gelände oder an Zielen:** `werkzeuge/erkunden_hang_karte.gd` nennt Ziele, die niemand mehr erreicht (im Bergtal heute keines von 148), und malt `/tmp/hang_<szene>.png`.

## NEU, noch ohne Nummer (wip-sim-gruppen, 31.12.2026; Nr. sim-76): SpaceMouse mit klaren Gruppen
- Tasten 1 bis 4 nach Gruppen (`spacemouse_belegung.gd STANDARD`, `3_lang` neu), als Figur `spacemouse_spiel.gd rolle()`, `rolle_taste()`. Eigene Belegungen in `sm_tasten` bleiben.
- Laufen und lenken gleichzeitig: `spacemouse_spiel.gd lenken()`, bei hohem Tempo weitere Kurve, Regler `main.sm_lenken`. Neigung bis 10 Grad: `actor.gd kurve_neigung()`, auch mit dem Controller.
- `spacemouse_anzeige.gd`: Symbole oben, was die Kappe bewegt. `spacemouse_bild.gd`: Gruppenfarben, kompakt (`klein()`), alles mit `main.sm_bild_alles`; MENU lang = `bild_weiter()`.
- Hinweise in Spielen: `pads.gd maus_vorn` (zuletzt SpaceMouse), `spacemouse_spiel.gd hilfe()`. Test: `spacemouse_test` (`SM_NUR=figur`, Bilder: `SM_BILDER=<Ordner> SM_NUR=spiel`).

## NEU, noch ohne Nummer (wip-sim-menue2, 30.12.2026; Nr. sim-69): Labor-Menü als Seiten

## NEU 3.155.0 (real-sim-31550, 31.12.2026; Nr. sim-69): Labor-Menü als Seiten
- `roboter_menue.gd` legt fest, was wo liegt. Startseite (Kennung «fahren»): Modell, Gangart / Lenkung / Hilfe-Stufe ▾, Tempo, Stopp, Neu, Power, Auto-Power, darunter Haltung, Bauen, Welt, Messen. Jede Gruppe ist eine eigene Seite, Seltenes unter
  «Mehr». Erklärungen und Tasten stehen hinter ⓘ (`_erklaeren` sammelt lange graue Texte ein), die Suche hinter der Lupe. Unten links nur «Ansicht».
- **Neues Modell oder neue Gruppe:** wie bisher `lab.gruppe(id, Titel, Hauptseite)` füllen. Wer in `roboter_menue.gd` nicht vorkommt, bekommt von selbst eine Zeile auf seiner Hauptseite. Ein leeres Blatt bekommt keine.
- Kennungen in `lab._w`, `/control «tab»` (auch die ganz alten Namen und jede Gruppe) und `UI.set_open(gruppe, true)` gelten weiter. Die Zeile einer Gruppe ist ihre Meta «card», «nie» daran = ausgeblendet.
- Steuerleiste ab Werk zu (`roboter_steuerung.gd leiste`); wer sie schon gespeichert offen hatte, behält sie offen.
- Test: `roboter_menue_test` klickt alle 12 Modelle in vier Bildgrössen durch und vergleicht mit `werkzeuge/testdaten/roboter_menue_vorher.json` (Bestand des alten Menüs). Kommt etwas weg, gehört es mit Grund in `WEG`, `ERSATZ` oder `EINMAL`.
- Nebenbei: Der Schriftzug «Roboter-Labor» in der Höhle stand spiegelverkehrt (`hoehle_labor.gd _halle`), jetzt lesbar von der Halle aus.

## NEU 3.155.0 (real-sim-31550, 31.12.2026; Nr. sim-75): Bild für MoveEye ohne Bedienfeld
- `padview.gd overlay_rects()` zählte die Farbstimmung (`farbstimmung.gd`, Ebene −50, Fläche über das ganze Fenster) als Fenster, darum kam mit `dock=1` das ganze Fenster samt Bedienfeld ins Bild. Nur ausserhalb von Lite.
  Ebenen unter −20 zählen nicht mehr. Im Bild für MoveEye fehlt dafür die Farbstimmung. Test: `padview_bild_test`.
- **Nr. sim-79:** Nur mit `dock=1` **und** `clean=1` in derselben Anfrage (neue Live-Seite, `padview.gd rein()`) fehlen neu auch Leiste unten samt Menüs, kleine Karte, «Gerät (LED und Tasten)» (`padview.gd chrome()`) und Hinweis-Kästchen (Meta `nur_fenster` am Kästchen: `toolbar.gd`,
  `entdecken.gd`, `mehr.gd`, `spacemouse.gd`). Ein Tipp dorthin im Bild drückt nichts (`main_kamera.gd _hidden_chrome`). Karten, Fragen und geöffnete Fenster bleiben. Neue Kästchen brauchen die Meta.
  Mit `dock=1` allein (Seite «Simulator», kompakte Karte) bleibt alles davon im Bild wie bisher.

## NEU, noch ohne Nummer (wip-sim-bild12, 31.12.2026; Nr. sim-75, Punkt 12): flüssigeres Bild für MoveEye
- `/view.jpg?fps=` (1 bis 25) bestimmt, wie oft gezeichnet wird, solange gefragt wird (`main_kamera.gd view_fps_now()`; zwei Seiten: die schnellere zählt), ohne `fps` wie bisher. `/info` nennt in `view.fps` die Grenze: 25, Lite 4.
- Verkleinern und Packen laufen im `WorkerThreadPool` (`_pack_run`), im Hauptfaden bleiben Auslesen, Zusammensetzen und Ausschnitt. Über 10 Bildern pro Sekunde JPEG statt WebP (WebP braucht rund siebenmal so lang). Test: `view_fps_test`.

## NEU, noch ohne Nummer (wip-sim-start2, 30.12.2026; Nr. sim-70): Startbildschirm «Zwei Welten»

## NEU 3.155.0 (real-sim-31550, 31.12.2026; Nr. sim-70): Startbildschirm «Zwei Welten»
- `gamen_start.gd` und `shaders/startbild.gdshader`: zwei schräg geteilte Hälften, jede ist ganz ein Knopf (`_has_point`), die mit dem Fokus ist grösser und heller. Kommt bei jedem Start (`gamen.gd beginnen()`),
  die letzte Wahl ist vorgewählt. Ohne Startbild wie bisher: Browser und `OHNE`-Optionen. Pfeile und Steuerkreuz fängt `_input` ab, sonst nimmt sie die Kamera.
- Bilder: `texturen/start_abenteuer.webp`, `start_technik.webp`, aufgenommen im Bergtal mit `werkzeuge/startbild_bilder.gd`, fertig gemacht mit `startbild_bilder_fertig.py`. Neue Aufnahme: `AUGE`, `ZIEL`, `MITTE` in `gamen_start.gd` nachführen.
  Fehlen die Bilder (Fassung ohne `texturen/`), bleiben Farbverläufe. In Lite steht alles still.
- **Merke:** Eine eigene Kamera braucht `cull_mask` von `view_cam`, sonst sieht sie die Körper fürs Wärmebild (grüner Himmel). Test: `gamen_start_test`.

## NEU 3.155.0 (real-sim-31550, 31.12.2026; Nr. sim-68): Roboter-Labor 2 mit Auto-Power
- **Auto-Power** (Nr. sim-68, `roboter_autopower.gd`, vom Labor je Schritt mit `auto.tick`): Fahrbefehl hinein, Fahrbefehl hinaus. Ohne Hindernis unverändert. Was ein Roboter kann, steht in `koennen()` seiner Bewegung (Kopf der Datei);
  Körpermasse und Grenzen je Variante in `KOERPER`. Bahnen: `roboter_gelaende.gd autopower()`, südlich z = −12, so gross wie der Roboter. Gelände-Test, Rund rollen, Ring, Abläufe und Gangart «KI» werden nie umgesteuert. Test: `roboter_autopower_test`.
- **8-Segmenter** (`roboter_segment_koennen.gd`, `bew.segk`): Am Querhang spürt der Ring die Neigung 30 cm voraus, dreht talwärts oder klappt auf und geht weiter (wirkt von selbst, erst ab 2.5° Querneigung). Graben und Mauer: Der Körper
  folgt einer Linie über das Hindernis, die Füsse stossen ihn. Gemeldete Grenzen mit Reserve: Mauer 30 cm, Graben 40 cm mit Power. Test: `roboter_segment_koennen_test`.
- **Quad und Mover** (`roboter_fahrzeug_sprung.gd`): Turbo 1.5 s, danach 2 s Nachladen. Sprung nur mit den Federbeinen. T / J, Controller B / X, SpaceMouse SHIFT / CTRL kurz. Test: `roboter_fahrzeug_koennen_test`.
- **Sechsbeiner** (`roboter_sechs_klettern.gd`, `bew.kletter`): klettert im Power-Mode an Felsstufen Tritt für Tritt, 1 bis 2 Füsse in der Luft, nur mit den Antrieben. Sicher ist ein Absatz von 13 cm, Felsen bis 35° nur als «versucht»
  (rund jeder 20. Lauf bleibt an der Oberkante stecken, dann neu ansetzen). Glatte Schrägen geht er mit dem schnelleren Gang, die Reibung 0.9 endet bei 42°. Bahn «Steiler Fels» (`roboter_gelaende.gd _fels`). Auto-Power sieht viele kleine Stufen übereinander als einen Fels (`hindernis.stufig`): kein Weg führt darüber, der Sechsbeiner klettert ihn vom Fuss an, alle anderen gehen herum oder bleiben stehen. Test: `roboter_sechs_klettern_test`.
- **Robi:** Auto-Power führt ihn aussen herum, ein Können hat er nicht (`KOERPER` «robi»). Gemessen bei 1 ×.
- **Vierbeiner Pro am Graben** (`roboter_pro_klettern.gd`): Er setzt keinen Fuss mehr hinein, solange ein anderer Tritt geht (`_naechster`). Unten war das Bein fast gestreckt, beim Herausheben drückte das Knie auf die Kante und er kippte, oder er blieb stecken (auch in 3.154.0). Steht doch ein Hinterfuss unten, kommen die Vorderfüsse zu ihm zurück (`_fest`). Gemessen: 14 von 14 gestörten Fahrten ohne Sturz, Block 24 cm 8 von 8.
- **Vierbeiner Pro an der Treppe** (`roboter_pro_bewegung.gd`): Beim Schritt setzt er den Fuss neben die Stufenkante (`_neben_kante`), und hängt der Fuss vorne an einer Stufe, geht er darüber, statt dort
  zu stehen (`HAENGT`). Vorher kippte er in 2 bis 4 von 100 Fahrten (auch in 3.154.0), jetzt in 1 von 277.
- **Merke:** Neue Hindernis-Bahnen und Können immer zusammen mit `roboter_autopower_test` prüfen: Wer neu etwas kann, bleibt dort nicht mehr stehen. `spacemouse_test` nur in Echtzeit, ohne `--fixed-fps`.
- **Offen:** echte Geräte, Browser, Bildrate, Höhle (keine neuen Knöpfe). Kippt der Boden direkt unter dem Ring weg, fällt er weiterhin oft. Auf flachem Boden verlieren Räder manchmal für einen Schritt den Kontakt (schon vorher so).

## NEU 3.154.0 (real-sim-31540, 30.12.2026; Nr. robi-1): Robi, der Zweibeiner
- **Modell «robi»** im Roboter-Labor und in der Höhle: 1,8 m, 88 kg, 26 Antriebe. Eigene Dateien `roboter_robi_*.gd`, jede mit Kopf: `_modell` (Körper, Antriebe, Bein-Rechnung),
  `_form` (nur Bild), `_bewegung` (Gleichgewicht über den Fangpunkt, Gang, Gelände, Ausfallschritt), `_aufstehen`, `_antrieb` (Zwischenschicht zum Labor, wie jede andere «bew»),
  `_seiten` (Bedienfeld, Tasten, Controller), `_labor`, `_anzeige`, `_masse` (Stellvertreter für 2 × / 4 ×). Das Standbein gibt Momente, das Schwungbein fährt Winkel.
- **Keine Kraft von aussen** hält oder hebt ihn, nur die Stoss-Knöpfe werfen ihn. Gegenproben dazu stehen in den Tests.
- **Merke:** Rechnungen fragen immer `m` (Stellvertreter), Strahlen über `m.strahl()`, Schwerkraft über `m.schwere()`. Ändern sich Masse oder Form stark, Haltungen fürs Aufstehen neu suchen:
  `werkzeuge/roboter_robi_suchlauf.gd`. Neue `roboter_robi_*.gd` gehören in `export_presets.cfg`, sonst fehlt er im Browser.
- Tests: `roboter_robi_test`, `roboter_robi_aufstehen_test`, `roboter_robi_labor_test`, `roboter_robi_hoehle_test`; Bilder: `roboter_robi_bilder.gd`.
- **Offen:** echte SpaceMouse und Controller, Browser, Bildrate, Aufstehen bei 4 ×, Rumantsch nicht gegengelesen. An Kanten von Stufe und Rampe steht er nicht immer auf.

## NEU 3.154.0, zweiter Teil (real-sim-31540, 30.12.2026; Nr. sim-67): Roboter-Labor mit Grösse 1 × / 2 × / 4 ×, Power-Mode, Sprung
- **Grösse = Froude-Ähnlichkeit** (`roboter_modell.gd`: `set_groesse`, `g`, `_vergroessern`): Länge × g, Masse × g³, Moment × g⁴, Trägheit × g⁵, Zeit × √g. Die Steuerungen (Gang, Ring, Gang-KI, Arm, Klettern) rechnen weiter in den
  Massen des kleinen Roboters, über den Stellvertreter `roboter_masse.gd`; ihre Zeit läuft mit `dt * model.zeit()`. Bei 1 × gibt es ihn nicht. Fahrzeuge rechnen intern um (`roboter_fahrzeug_modell.gd`).
- **Power-Mode** (`set_power`): `POWER_MOMENT`, `POWER_TEMPO`, `POWER_FLOTT`, die Gelenke leuchten (`POWER_FARBE`, `_gelenke_sammeln`, bei den Segment-Robotern malt `roboter_anzeige.gd _paint_load`). Beim Öffnen immer aus.
- **Neues Modell mit Grösse und Power-Mode:** Modell von `roboter_modell.gd` ableiten, alles bei 1 × bauen, vor den Gelenken `_vergroessern()`, am Schluss `_gelenke_sammeln([Farben der Gelenke])`. Moment und Tempo der Antriebe nur über
  `antrieb_moment()` / `antrieb_tempo()`, Strahlen über `strahl()`. Die Bewegung fragt nur `m` (nie das Modell direkt), nimmt `flott` für Tempo und bekommt ihre Zeit schon umgerechnet. Den Rest macht `roboter_labor.gd groesse_setzen()`.
- **Vierbeiner Pro springt** (`roboter_pro_sprung.gd`): duck → stoss → luft → feder → auf, nur mit den Antrieben, keine unsichtbare Kraft. Werte gesucht, der schlechteste von 6 leicht gestörten Sprüngen zählt.
- **8-Segmenter:** Ring mit weit gestellten Füssen (`c_weit`, `c_gier` lenkt, `_ring_fang` fängt ihn), steht vom Rücken auf (`_umdrehen`), Raupengang: die Welle läuft mit den Beinen.
- **Höhle** (`hoehle_roboter.gd im_gang`): Regler «Tempo» gilt auch im Felsgang, in der Halle 1 ×. Zu gross für den Gang (`passt_in_gang`) → startet auf dem Vorplatz.
- **SpaceMouse im Labor** (`spacemouse.gd _stick_labor`): Kappe fährt ohne Taste, ALT = umschauen.
- Test: `roboter_kraft_test`. **Offen:** echte SpaceMouse, Grafik auf dem Laptop, 3er und 2er stehen vom Rücken nicht auf.

## NEU 3.153.0 (real-sim-31530, 30.12.2026; Nr. k8-1, k8-2): Kapitel 8 «Das Tal der Hirten»
- **Unterlagen:** `docs/kapitel8/`. Weg rund 1,8 km (geplant 1,5), 10 Stationen, 2 Gabelungen, 7 Nischen. Dateien `kit_k8*.gd`, Aufbau wie Kapitel 7.
- **Im Menü:** `kit_abenteuer.gd KAPITEL_FERTIG` und `kit_stand.gd KAPITEL` enthalten 8, `KAPITEL_PROBE` ist wieder leer. Wer Kapitel 7 fertig hat, spielt mit 8 weiter.
- **Vom Bau-Chat gewählt:** Titel, Inhalt der Nischen, Verhalten bei einem Sturz. Maggie rutscht nicht mit, sie geht oben herum.
- **Merke:** kein `draw_line` in der App, `sim_striche_test.py` zeigt immer nur den ersten Fund.
- **Test:** `kit_k8_test`, `kit_k8_szenen_test`, dazu `kit_kette_test` und `kit_stand_test` mit Kapitel 8.
- **Offen:** echtes Handy, Browser, Controller und Tempo (rund 2,2 Mio. Dreiecke, am Handy 0,45 Mio.); Stimmen nicht angehört; Italienisch und Rumantsch nicht gegengelesen; vom Besitzer nicht durchgespielt;
  Homepage-Kachel (MoveEye, `quelle/639zzzh_homepage.py HP_GV_KAPITEL`) braucht für den Knopf «Kapitel 8» die Zeile `(8, "3.153.0")` in einem MoveEye-Release.

## NEU 3.152.0 (real-sim-31520, 29.12.2026; Nr. sim-64, sim-65, sim-66): Schalter «Tablet», SpaceMouse in den Geschichten
- `tablet.gd` (`main.tablet`, gemerkt als `main.tablet_an`, für alle Bauteile `UI.tablet`): `content_scale_factor` 1.5 (kleine Fenster weniger, im Browser rechnet `web_demo._rescale()` damit), Zeilen in Listen
  mindestens 60 hoch, Balken 28 dick. Aus = genau zurück: `set_stil()` ruft zuerst `tablet.zurueck()`, am Schluss `tablet.zeilen()`.
- **Wischen ohne `emulate_touch_from_mouse`:** `_input` hält den Druck über einer Liste zurück; nach 12 Punkten entscheidet die Richtung (rollen oder an das Feld darunter weitergeben), 0.5 s ruhig = drücken.
  Neue Listen brauchen nichts. Nicht dabei: lange Auswahllisten (PopupMenu, eigenes Fenster in Godot), dort geht der breite Balken.
- `handy.gd wanted()`: mit dem Schalter nie Handy, `mode` bleibt. Beim Schreiben (und 2 s danach) wechselt «Automatisch» nicht auf Handy.
- SpaceMouse: Ebenen in der Gruppe `spiel_bleibt` blenden `kit_abenteuer._layers_aus()` und `maggie_spiel._ruhe_an()` nicht aus. Das Bild liegt dort unter den Anzeigen. ESC: `spacemouse_spiel._pause_frei()`.
- Tests: `tablet_test`, `spacemouse_test` (`SM_NUR=geschichten` nur dieser Teil, `SM_FOTO=<ordner>` Bilder). **Offen:** echtes Tablet, Browser.

## NEU 3.151.0 (real-sim-31510, 29.12.2026; Nr. sim-63): Menüs als Seiten
- `seiten.gd` (`main.seiten`): Karten und Teile des Bedienfelds öffnen über `UI.set_open` / `UI.set_sub_open` von selbst als Seite, der Inhalt wird umgehängt und kommt genau zurück. Nicht angemeldete
  Klappen (Roboter-Labor, Werkstatt) klappen wie bisher. «Alle auf- / zuklappen», «Nur Gruppen», «Meine Ansicht» sind im Bedienfeld weg (Besitzer 29.12.2026), `_fold_all` bleibt für Tests.
- **Merke:** Wer umbaut oder `is_ancestor_of` braucht, ruft zuerst `seiten.heim()`; `merken()` / `wieder()` zeigen danach dieselbe Seite. Rollfeld immer über `seiten.rollfeld()`.
- `seiten.flach = true` = alte Klappen am Platz (Suche, Tests); `_fold_all("open" / "groups" / "mine")` schaltet es ein, `"close"` wieder aus.
- Metas am Inhalt: `anzeige` = sichtbarer Name, `immer_offen` = keine eigene Seite, `auf_seite` = liegt gerade auf einer Seite.
- `seiten_inhalt.gd`: `WICHTIG` (was gleich sichtbar ist), `NAMEN`, `SATZ`, `KURZ`; `erklaerung(label)` legt einen Satz hinter das ⓘ. **Neue Einstellung in Szene, Wetter oder Besuch: ohne Eintrag in `WICHTIG`
  landet sie unter «Mehr …».** `title` und `fold_key` nie kürzen (gespeicherter Stand, Sprünge).
- «Schnellzugriff» ist die Karte `main.quick_body`. Sprünge ins Bedienfeld nur über `main.mehr.bedienfeld()` (am Handy mit ✕). Rundgang: der fünfte Eintrag eines Schritts = offene Karte.
  Tests: /control `ui_scroll` mit `{"seite": "Karte/Teil"}`.
- Tests: `seiten_test`, `seiten_inhalt_test`, `seiten_umfeld_test`. In Tests `root.size` erst nach dem Start setzen und `handy.set_mode("tablet")`, sonst läuft der Handy-Modus.
- **Offen:** echte Geräte (Handy, Controller, SpaceMouse, Kiosk, TV), Browser, Handy quer; Rumantsch nicht gegengelesen; die einzelnen Einstellungen sind noch nicht übersetzt. Am Handy liegen in «Liste» und
  «Klassisch» das ✕ und «MoveEye nicht verbunden» über dem Logo (nur gemeldet, nicht freigegeben).

## NEU 3.150.0 (real-sim-31500, 29.12.2026; Nr. sim-62): Knopf «Gamen»
- **`gamen.gd` entscheidet allein**, ob der Rahmen des Simulators weg ist: `Gamen.weg(main)`, einzelne Fenster `fenster_weg(main, id)`. Neue Teile fragen dort und verstecken nie selbst. Wechsel nur über
  `gamen.waehlen()` (darin die Rechenaufgabe im Kinder-Modus). `main.show_panel(true)` wirkt beim Gamen nicht.
- `start_wahl`: "" = noch nie gewählt (Startbild), «gamen», «testen»; danach geht es direkt in die letzte Wahl, auch nach einem Update. Startoptionen ohne Startbild: Liste `OHNE`; im Kiosk zählt `--stream` nicht.
- Beim Gamen ist immer etwas offen: ohne Spiel kommt nach 0,6 s «Spielen». **Neues Spiel mit eigenem Ausgang: in `gamen.spiel()` eintragen.** «Beenden» führt überall zu «Spielen», dessen × zum Startbild.
- **Eine Pause:** `spiel_pause.gd bauen(main, angaben)`, B ruft zuerst `Pause.zurueck_in(karte)`. Punkte je Spiel: `kit_pause.gd` (Kapitel, neue bekommen sie von selbst), `erkunden_pause.gd`, `_pause_extras()` und
  `pause_anzeigen()` in Maggie, Hospiz und Spiel am PC. Optionen: `spiel_optionen.gd`, neue Zeile = `schalter()`, `wahl()` oder `regler()` mit bestehender id, nichts wird doppelt gespeichert.
- Karte: `spiel_karte.gd lage(main, art)`: Ort und Ziel oder `{"grund"}`. Geheimes nie zeichnen.
- Anzeigen: die Regel Automatisch / Immer / Aus steht nur in `spiel_anzeigen.gd an()`, einmal je Bild fragen. Beim Erkunden entscheidet `erkunden_pause.gd leiste(was)`, Anzeigen fragen `person.leisten_aus("…")`.
  Den Stick nie mit «stick» ausblenden, sonst ruhen auch W A S D; nur das Bild: «stick_bild».
- **Merke:** Beim Erkunden braucht eine Ebene die Gruppe `ruhe_bleibt`, sonst blendet `erkunden_ruhe.gd` sie aus. `_abschnitt_btn` ist ohne Angebot null. Der Mover rechnet mit der echten Uhr: Tests warten auf die Strecke.
- Tests: `gamen_start_test`, `spiel_pause_test`, `gamen_erkunden_test`, `gamen_geschichten_test`. Ändert sich die Pause im Hospiz, `hospiz_browser_stand.json` neu aufnehmen (`hospiz_wege_test … --stand=DATEI`).
- **Offen:** echte Geräte (Handy, Controller, SpaceMouse, Kiosk), Browser; Rumantsch nicht gegengelesen.

## NEU 3.149.0 (real-sim-31490, 29.12.2026; Nr. sim-61): «Liste» und «Ruhig» ab Werk
- Stil ab Werk «Liste» (`ui_stil` «apple»); «Kacheln» und «Klassisch» wählbar. Wechsel ohne Neustart: die fette Schrift der Titel folgt neu mit (`ui_style.gd font_neu()`).
- Schalter «Wie viel los ist» (`besuch_stufe`) direkt unter der Szene, am Handy im Blatt «Szene». `scripts/besuch_stufe.gd`: Ruhig 0.6 × / 4 / wenig, Normal 1.0 × / 12 / normal
  (= bis 3.146.0), Belebt 1.5 × / 18 / belebt. Die Stufe wird aus den drei Werten abgelesen, nicht gespeichert; passt keine: «eigene Werte».
- **Merke:** `visit_rate`, `max_visitors` und die Menge «frei» nur über `Stufe.tempo()` / `hoechstens()` / `menge()` lesen, die Anzahl über `da()`. So rechnen Messungen,
  Geschichten, Spiele, der Zeitraffer und alles mit «Besuch von selbst» aus mit den alten Werten. Neue Gruppen: Platzbedarf in `PLATZ` eintragen.
- Einmalige Umstellung in `_load_settings()`, wer «Besuch von selbst» aus hatte, behält das (Merker `ruhig_start_werk`, wie `pad_inv_y_werk`); die Statisten zieht `statisten.gd _ready()` nach. Test `werkzeuge/ruhig_start_test.gd`.
- **Offen:** auf echten Geräten und im Browser ungeprüft; Rumantsch nicht gegengelesen.

## NEU 3.149.0, Teil 2 (29.12.2026; Nr. sim-61): Ton hörbar
- **Browser:** alles war stumm, seit `klang.gd` eigene Busse anlegt. `AudioServer.add_bus()` meldet der Web-Seite in Godot 4.3 den Platz -1, die Busse speisen sich dann im Kreis und
  nichts erreicht den Lautsprecher. **Merke:** neue Busse nur mit `AudioServer.bus_count += 1`.
- **PC, normale Szene und «Frei erkunden»:** nur etwa -61 dBFS. `mikrofon.gd pc_db()` hebt Leises an (jetzt -40, Regen -34). Der Regler «Lautstärke am PC» und seine Werte bleiben.
- **Kiosk:** `kiosk_sitzung.sh ton_dienst()` startet vor dem Simulator einen fehlenden Ton-Dienst; Ausgänge, stumm und Lautstärke stehen in `~/.moveeye_kiosk/sitzung.log`.
- `scripts/ton_ausgang.gd`: Zeile «Kein Ton-Ausgang gefunden» unter Licht & Ton → Lautsprecher. Tests `ton_ausgang_test.gd`, `kiosk_ton_test.py`.
- **Offen:** auf welchem Gerät der Ton fehlte, ist nicht bekannt; an echten Geräten ungeprüft; Rumantsch nicht gegengelesen.

## NEU 3.148.0 (real-sim-31480, 29.12.2026; Nr. sim-60): SpaceMouse nachbessern
- MENU wechselt zwischen «Ansicht» und «Fahren» (bisher «Kopf und Rover», intern weiter `modus` «kopf»): gleich wie CTRL gehalten, also schieben = fahren, drehen = der Mover dreht.
  Den Kopf bewegt nur noch ALT. SHIFT draussen sagt «Zum Fahren CTRL halten.», die Ansicht bewegt sich dabei wie bisher.
- Menü SpaceMouse: die Schalter `sm_ansicht_an`, `sm_kopf_an` und neu `sm_bild_an` zuoberst, nicht mehr «Experte» (`SIMPLE_MORE`).
- **Flackern als Figur:** `erkunden_ruhe.gd` (ruhiger Bildschirm) blendete das Bild der Maus alle 0,25 s für ein Bild aus, `spacemouse.gd` gleich wieder ein. Neu stehen Bild, Hinweis und
  Zeiger in der Gruppe `ruhe_bleibt`. Merke: Was sich in jedem Bild selbst zeigt und als Figur da sein soll, gehört in diese Gruppe. Test `_flackern()` (alt: 13 von 88 Bildern weg, neu: 0).
- **Offen:** am echten Gerät ungeprüft; Rumantsch nicht gegengelesen.

## NEU 3.147.0 (real-sim-31470, 29.12.2026; Nr. sim-59): «… wird geladen» mit Herzschlag, das Fenster schliesst danach
- `scripts/laden.gd` (`main.laden`): `platz_laden()` zeigt die Anzeige, baut wie bisher in einem Stück und nimmt sie weg, sobald drei Bilder der neuen Welt da sind. `set_scene()` allein
  (Geschichten, Spiele, Trailer, Tests) bleibt ohne Anzeige und liefert weiter eine fertige Szene.
- Der Herzschlag läuft, weil oft gerufene Stellen `Laden.puls()` / `Laden.oft()` aufrufen (höchstens alle 40 ms ein Bild, nur 2D). **Neue grosse Bauteile:** zwischen den Teilen
  `Laden.puls()` einfügen, sonst stockt das Herz dort. Signale des RenderingServers sind solange gesperrt: niemand, der auf ein Bild wartet, läuft mitten im Aufbau weiter.
- Haken `laden_zu` («Fenster nach dem Laden schliessen», von Haus aus an) unter der Szene; gilt nur für eine Wahl im Fenster am PC (`am_pc_gewaehlt`). Test `werkzeuge/laden_test.gd`.

## NEU 3.146.0 (real-sim-31460, 29.12.2026; Nr. sim-58): Schieber «Jahreszeit», Schnee-Fehler
- Regler `jahr_tag` direkt unter der Szene (1 bis 365, Taste «Wie heute»), `main.set_jahrestag()`, `season_day` gilt nur, solange `season` noch sein Monat ist (`tag_gilt()`), so
  behalten Geschichten, Spiele, Trailer und Datensatz ihren Monat. Die alten ids `season`, `jz_mode`, `jahreszeit` sind Alias. «Ohne Jahreszeit» = Schalter `seasons_on`.
- Farben: `colors.gd farben()` blendet von Monat zu Monat. Schnee: `jahreszeiten.gd snow_k()` (Dezember bis Mitte März, bei jeder Temperatur; Testlauf und Prüfstand wie früher).
- Schnee-Fehler: `_wechsel_tick()` nimmt beim Umstellen alten Schnee weg (`wetter.snow_cm`) und baut das Bergtal neu auf, sobald man loslässt. Der Schieber stellt `bt_season` auf «auto».
- **Folge:** Im Winter liegt ab jetzt auch ohne Zutun Schnee («Wie heute» im Dezember bis März). Test `werkzeuge/jahreszeit_test.gd`.

## NEU 3.145.0 (real-sim-31450, 29.12.2026; Nr. sim-56 und sim-57): SpaceMouse Paket 2, Belegung «Spiel»
- `scripts/spacemouse_spiel.gd`: ein gedachter Controller (Gerät 90, `Pads.gedacht`), nur solange ein Spiel, eine Geschichte, ein Menü oder ein grosses Fenster offen ist und erst
  nach der ersten Eingabe. Das rohe Joypad der SpaceMouse bleibt ausgeschlossen (sim-45). Als Figur gehen und schauen läuft direkt (`gehen()`, `_umschauen()`), weil der Controller dort andere Sticks hat.
- Zeiger für alles, wo man eine Stelle antippt: `ZEIGER_FENSTER`, `zeiger_noetig()`. Neues solches Fenster = eine Kennung aus `ein_fenster.gd` dort eintragen.
- Auch der normale Controller kann neu: Schloss in Kapitel 3, Entscheidungen in den Kapiteln, Schutzding bei Maggie (X).
- **Offen:** am echten Gerät ungeprüft; Rätselkarte, Planer und «Bauen» mit dem Zeiger nicht einzeln durchgespielt; Rumantsch nicht gegengelesen.

## NEU 3.144.0 (real-sim-31440, 28.12.2026; Nr. sim-55): SpaceMouse komplett, Paket 1 (Tasten, Bild der Maus, eigene Belegung)
- `scripts/spacemouse_belegung.gd`: drei Belegungen (ansicht, laufroboter, fahrzeug), `STANDARD`, `FUNKTIONEN` (Liste im Fenster), `tun()` / `halten()`. Eigenes in `main.sm_tasten`, nur Abweichungen.
- `scripts/spacemouse.gd`: kurz / lang / halten (`_tasten`, `_gehalten`), `stick()` = was die Kappe gerade bewegt. ALT = Kopf und Stange (Labor: Blick und Arm), CTRL = Fahren, SHIFT = Körper.
  **Geändert gegenüber sim-39:** Im Labor steuert die SpaceMouse jetzt Roboter, aber nur, solange CTRL oder SHIFT (oder ALT für den Blick) gehalten wird. Unterbruch über 0,5 s = losgelassen, danach zählt eine Taste erst neu gedrückt.
- `scripts/spacemouse_bild.gd` (nach dem echten Gerät gezeichnet, Punkte in `UMRISS` / `FORM`) und `scripts/spacemouse_fenster.gd` («Eigene Belegung»).
- Anschluss: `roboter_steuerung.gd _spacemouse()`, `roboter_pro_arm.gd hoeher()`, `rover_pad.gd`. Der Schalter heisst neu «Kopf, Rover und Roboter steuern».
- **Offen:** am echten Gerät ungeprüft; Rumantsch nicht gegengelesen; Paket 2 (Belegung «Spiel», Nr. sim-56).

## NEU 3.143.0 (real-sim-31430, 28.12.2026; Nr. sim-51): drei Testrechner, Schalter «Tests erlaubt»
- Karte «Simulator-PC» (`scripts/hp_kiosk.gd`): Knopf «Tests erlaubt: Ein / Aus», nur wenn der PC den Schalter hat (`hp_knoepfe.sh info` → `tests`; `hp_knoepfe.sh tests ein|aus`).
- Der Schalter selbst: `werkzeuge/test_runner/tests_schalter.sh`, Dienst `moveeye-tests`, kommt mit HP_FASSUNG 13. Alles Weitere: `werkzeuge/test_runner/ANLEITUNG.md`.
- **Labels** (Nr. sim-52): Die Abläufe verlangen nur noch `moveeye-…`, nicht mehr `self-hosted`. GitHub hatte es am alten HP beim Ändern der Labels entfernt.
- **Ungeprüft:** der Schalter am echten Simulator-PC, Linux Mint, Tablet; Rumantsch nicht gegengelesen.

## NEU 3.142.0 (real-sim-31420, 28.12.2026; Nr. sim-48): SpaceMouse unter Linux ohne Terminal
- `scripts/spacemouse_einrichten.gd`: fehlt das Leserecht, fragt der Simulator einmal je Start «SpaceMouse einrichten?» (nie mitten in einem Spiel), dazu ein Knopf in
  Mover › Controller › SpaceMouse. Erst nach dem Klick startet `pkexec` mit einem festen Befehl (`befehl()`). Einzige Stelle mit Systemrechten.
- Die Regel hat neu **zwei Zeilen** (Leserecht und `LIBINPUT_IGNORE_DEVICE`: kein Mauszeiger mehr). Sie steht an drei Orten gleich: dort `REGEL`, in der Beilage
  `70-moveeye-spacemouse.rules` und in `hp_update.sh` `SM_REGEL_ZEILEN` (HP_FASSUNG 12). `spacemouse_test.py` vergleicht sie.
- Der Simulator-PC (HP): Sein altes Skript lehnt die neue Regel beim ersten Lauf einmal ab («unerwarteter Inhalt» im Protokoll), danach spielt Fassung 12 sie ein.
- **Test des Besitzers** am Linux-PC mit der Testversion 4e2457e3 am 28.12.2026: geht. **Offen:** der Übergang am Simulator-PC (nur aus dem Code gelesen), Wayland; Rumantsch nicht gegengelesen.

## NEU 3.141.0 (real-sim-31410, 28.12.2026; Nr. sim-46, vorher sim-37 / sim-41): Pflanzen springen nicht mehr bei Wind, Schalter «Pflanzen im Spiel»
- **Ursache:** alle Pflanzen-Shader rechneten `TIME * (x + wind / 60)`: neuer Wind → die Phase sprang um TIME × Änderung (nach 20 Min. bei
  jeder Böe), dazu ein Sprung beim Überlauf von TIME nach 3600 s. Gemessen mit `werkzeuge/sim_pflanzen_test.gd` (mit Bild).
- **Jetzt:** ein gemeinsamer, aufsummierter Takt: `wind_fx.gd _takt()` → `global uniform` pflanzen_takt / _wind / _weg (project.godot
  [shader_globals]) → `shaders/pflanzen_wind.gdshaderinc`. In Pflanzen-Shadern **nie TIME**, sondern `x * pf_t() + k * pf_w()`; neue Tempi
  müssen ganze Vielfache von 1 / 200 (Zeit) bzw. 1 / 24000 (Wind) sein, sonst springt es, wenn der Takt von vorn beginnt (der Test prüft es).
- «wind» am Material heisst nur noch: 0 = steht still, sonst bewegt. Stärke kommt für alle weich aus `wind_fx.gd` (`TRAEGE`).
- **Schalter «Pflanzen im Spiel»** (`pflanzen_spiel.gd`, `main.pflanzen_spiel`, ab Werk Normal): Aus 0 / 0 / 0 · Ruhig 0.2 / 0.25 / 0 · Normal 1 / 1 / 1
  (`wind_fx.staerke`, `tempo`, `flattern`, wechseln weich). In jedem Pausenmenü (`padmap.pause_schluss`, `kit_hud.gd`) und bei System → Grafik.
- `pflanzen_spiel.spiel(main)` = die gemeinsame Abfrage «wird gespielt»: **ein neues Spiel braucht dort eine Zeile**. Ohne Spiel und bei der Patrouille mit
  echter Erkennung gilt immer Normal. Test `werkzeuge/pflanzen_schalter_test.gd`.
- Kein Pausenmenü haben «Frei erkunden», die frühere Tour, die Ferienpark-Aufgaben und «Entkomme der Kamera»: dort nur System → Grafik.
- Zelte, Tücher, Fahnen, Wasser, Wetter: unverändert (tent_wind und zeltstoff rechnen weiter mit TIME × Wind).
- **Vergleichswerte ab jetzt** (Fehlalarm-Vergleich mit echter Erkennung, 3 Läufe je Fassung, HP): Personen erkannt **35 von 54** (vorher 44 von 54; Tag mit
  Wind 18 von 35, Nacht 17 von 19), falsche Personen-Meldungen 4 (vorher 9). Ursache des Unterschieds offen. Der Besitzer hat es so angenommen (sim-46):
  Spätere Fassungen werden mit diesen Werten verglichen, nicht mit den alten.

## NEU 3.140.0 (real-sim-31400, 27.12.2026): SpaceMouse Pro, SpaceMouse nie als Controller

- **Freigabe:** Besitzer, Nr. sim-39, sim-44 und sim-45. Stand `wip-sim-spacemouse` b7bd57cb, Vorlauf 52090915798 grün.
- **Inhalt:** SpaceMouse Pro für Ansicht oder Kopf und Rover (`scripts/spacemouse.gd`, Hilfsprogramm `beilagen/spacemouse/`), ab Werk aus. Alle Stellen fragen Controller über `scripts/pads.gd` ab, die SpaceMouse steht nie darin (Test `pads_test.gd`).
- **Offen:** alles am echten Gerät (Kennung unter Windows, Drehrichtungen, Treiber), Rumantsch nicht gegengelesen.

## NEU 3.139.0 (real-sim-31390, 27.12.2026): Simulator startet hell

- **Freigabe:** Besitzer, Nr. sim-40 und sim-43. Stand `wip-sim-hell` 8024c5ee, Vorlauf 52083862086 grün (33 Simulator-Tests).
- **Inhalt:** 12:00 Uhr beim Start, bei jedem neuen Platz (auch «Mein Zuhause bauen» und eigene 3D-Datei) und bei «Frei erkunden»; danach gilt die eingestellte Zeit. «Echte Uhrzeit», Geschichten und Nacht-Runden unverändert.
- **Offen:** echtes iPhone und iPad, Rumantsch nicht gegengelesen. «Pflanzen im Spiel» (sim-37, sim-41) ist nicht dabei.

## NEU 3.138.0 (real-sim-31380, 26.12.2026): Stil «Kacheln» für alle Menüs, fünf Korrekturen

- **Freigabe:** Besitzer, Nr. sim-34 (Teil A und fünf Fehler) und sim-35 (Teil B), Aussehen am 26.12.2026 bestätigt. Stand `wip-sim-naechste` e3a6865e, Vorlauf 51990702352 grün.
- **Inhalt:** Stil «Kacheln» neben «Klassisch» (ab Werk) und «Liste», je Gerät; Camp-Leiste am Handy in zwei Reihen; Fund-Meldung wartet; Entdeckungsbuch am Handy; Entdeckung mit dem Murmeltier; gezeichnete Symbole statt leerer Kästchen. Einzelheiten in den Abschnitten darunter.
- **Offen:** echtes Handy und iPad, Rumantsch nicht gegengelesen.

## NEU (Nr. sim-35, Teil B, Block 3): «Kacheln» in Vorlagen, Gegenständen, Karte, Aufstellen, Prüfstand, Assistent, Entdeckungsbuch, Spielständen

- `kacheln_teile.gd`: Bausteine (`kachel`, `wahl`, `eintrag`, `zeile`, `reiter`, `kopf`, `haupt`) und der Umbau der sechs Fenster, die immer da sind. `kacheln.gd bedienfeld()`
  ruft `aus()` / `an()`; jedes Fenster hat `stil_neu()`. `umzug()` / `dazu()` / `horch()` stehen in einem Buch, `zurueck()` macht es rückwärts genau rückgängig.
- `kachel_bild.gd` = Kachel mit Bild oben, `gamewiz_kacheln.gd` = Seiten des Assistenten (gleiche Punkte, gleiche `op`). Bilder in «Hell»: `bild()` dreht sie vor.
- Texte: höchstens zwei Zeilen, `kuerzen()` schneidet am Satzzeichen («…»); der ganze Text beim Antippen (Orte, Bausätze, Entdeckungen), unter der Auswahl (Assistent), als Tipp.
- Am Handy füllen die Fenster den freien Platz (`einpassen()`), nichts wird mehr als Ganzes verkleinert. Test `werkzeuge/sim_kacheln_k2_test.gd` (auch Bilder: `--bilder`).

## NEU (Nr. sim-34, Teil A): dritter Stil «Kacheln» wie MoveEye; «Apple» heisst sichtbar «Liste»

- `ui_stil` = classic (ab Werk) | apple («Liste») | kacheln. Bei «Kacheln» sind `UI.apple` UND `UI.kacheln` wahr (baut auf «Liste» auf). Werte `KA` / `KA_HELL` in
  `ui_style.gd` = die Werte `--k-…` von MoveEye (Teil 639zzzzzzzzzzzzzv). «Hell»: farbschema.gd dreht die Helligkeit des Bildes um, darum gibt `ka()` die
  vorgedrehte Farbe (`vor()`); beim Wechsel Hell / Dunkel ruft mehr.gd darum `main.set_stil()` nochmals auf.
- `kacheln.gd`: `feld(box, art)` beim Bauen (tut in den anderen Stilen nichts), `an()` / `aus()` setzen Felder ins Gitter (`kachel_gitter.gd`) und genau zurück
  (`merk()` / `zurueck()`), `masse()` = 44 px, `bloecke()` = Karten als Blöcke. `kachel_feld.gd`: schalter | zeile | kachel | kurz.
- Umgebaut: Bedienfeld mit allen Karten, «Mehr» (Karte und Blatt am Handy), «Spielen». Der Rest hat Farben, Rundungen und Knöpfe von «Kacheln», Aufbau wie «Liste».
- Unterzeilen höchstens zwei Zeilen: kurze Texte `KURZ` (mehr.gd, handy.gd), der ganze Text ist der Tipp des Felds.
- Umschalten schneller: `fill_theme()`, `to_apple()`, `to_classic()` melden ihre Änderung nur noch einmal. Test `werkzeuge/sim_stil_test.gd`.

### Teil B, Block 1 und 2 (Nr. sim-35): Blätter am Handy, Fenster aus «Mehr», kleine Menüs, Neuigkeiten

- `kachel_fenster.gd` (neu): `knopf()` = ein Feld als Knopf, `einzeln()` / `reihe()` = Platz im Gitter, `karte()`, `titel()`, `text()`, `fuss()` (tun in den anderen
  Stilen nichts Neues), `rahmen()` = Fenster mit rollendem Inhalt (der Knoten hält Breite, Höhe und Ort, auch nach dem Drehen; nichts wird verkleinert), `menue()` = ☰, ?, Sprache.
- Umgebaut: Szene, Tageszeit, Besuch, Schutz, Karte / Gerät / Kamera gross (`handy.gd`), Anleitung, Selbstdiagnose, Hilfe zu einem Fehler, Protokoll, Über (`mehr.gd`, …),
  Rückmeldung (`feedback.gd`: wird umgehängt und zurückgenommen, der Text bleibt), ☰ / Sprache (`kopf.gd`), Neuigkeiten (`news.gd`).
- Beim Umschalten baut `handy.stil_neu()` → `mehr.stil_neu()` alles Offene neu. Karte und Kamerabilder behalten in «Hell» ihre Farben (Gruppe «kachel_bild»).
- Rollbalken: `UI.KA_LUFT` = 8 px Luft vor dem Balken, im Theme, gilt überall. Test `werkzeuge/sim_kacheln_k1_test.gd`.

## NEU 3.137.1 (real-sim-klein, 25.12.2026): Korrekturen – Knöpfe quer, Zelt «Camp», feine Striche

- **Freigabe:** Besitzer (25.12.2026, 19:46): alle drei Korrekturen zusammen, nur bei ganz grüner Prüfung und nach MoveEye 5.37.0; Stand `wip-sim-klein` 359a715c. Reine Fehlerkorrektur, darum dritte Zahl: kein Eintrag in `inhalte/neu_punkte.json` (nur X.Y.0), das Fenster «Neu in dieser Version» zeigt den Text aus «Lies mich».
- **Handy quer, «Frei erkunden»:** die runden Knöpfe stehen in zwei Spalten, der Rucksack-Knopf ist ganz sichtbar (`erkunden_touch.gd`, `erkunden_hinweise.gd`, `erkunden_hund.gd`).
- **Knopf «Camp»:** das Zelt ist ein gezeichnetes Linien-Symbol statt eines Emojis (`erkunden_camp.gd`).
- **Feine Striche** in Symbolen, Karten und Kompass fehlten auf dem HP: überall `draw_polyline` statt `draw_line`; die Ursache ist offen.
- **Tests:** `frei_erkunden_quer_test.gd`, `camp_knopf_test.gd`, `sim_striche_test.py`; `neu_sim_test.gd` prüft neu auch eine Version X.Y.1.
- **Offen:** echtes Handy und iPad.

## NEU 3.137.0 (real-sim-hospiz, 25.12.2026): «Das Hospiz» selbst begehen, Stick zum Gehen am Handy

- **Freigabe:** Besitzer, Nachtplan Paket 3 «Hospiz» (25.12.2026, 01:59, eigene Version, nur bei ganz grüner Prüfung) und Stick am Handy (25.12.2026, 09:51); Stand `wip-gp-paket3` dab15994. Neuerungen wie seit 3.131.0 nur in `inhalte/neu_punkte.json`, `ui_gemeinsam.json` und MoveEye sind unverändert.
- **Das Hospiz** (Bergtal, nicht im Browser-Simulator): zu Fuss der Spur nach zur Hütte, Wandkasten mit vier Zahlenrädern, im Hospiz durch Halle und Gaststube zum leeren Haken (`hospiz_wege.gd`, `horror_raetsel.gd`, `horror_spiel.gd`, `bergtal_horror.gd`).
- **Drei kurze Filmszenen:** Ankunft, Hüttentür (zweite Nacht), letzter Morgen; überspringbar, aus bei «Bewegung reduzieren» (`hospiz_filme.gd`).
- **Stick zum Gehen am Handy** bei «Frei erkunden», das Kreuz für den Kopf kommt danach zurück (`geh_stick.gd`, `erkunden_touch.gd`, `handy.gd`).
- **Tests:** `hospiz_wege_test.gd`, `hospiz_filme_test.gd`, `hospiz_spiel_test.gd`, `frei_erkunden_stick_test.gd`.
- **Offen:** echtes Handy und iPad, echter Controller, Grafik «Hoch»; Rumantsch der neuen Texte zum Korrekturlesen.

## NEU 3.136.0 (real-sim-entdecken, 25.12.2026): Entdecken – Tagestouren, Fundbuch, Ausblicke, Ankunft

- **Freigabe:** Besitzer, Nachtplan Paket 2 «Entdecken» (Stand `wip-gp-paket2` cb9496c9), Veröffentlichung nur bei ganz grüner Prüfung. Neuerungen wie seit 3.131.0 nur in `inhalte/neu_punkte.json`, `ui_gemeinsam.json` und MoveEye sind unverändert.
- **Tagestouren** (Bergtal, frei erkunden): vier Touren im Rucksack, ein gelber Pfeil im Kompass führt, je zwei bis drei Funde (`erkunden_touren.gd`, `erkunden_sachen.gd`; Wege rechnet `werkzeuge/erkunden_touren_wege.gd`).
- **Ankunft:** beim ersten Besuch eines Ortes dreht die Kamera kurz zu ihm und zeigt den Namen, abschaltbar unter «Figur» → «Unterwegs» (`erkunden_ankunft.gd`).
- **Die Karte des Grossvaters:** Fundbuch im Pausenmenü mit neun neuen freiwilligen Funden in Kapitel 3 bis 5, Taste B führt zurück ins Pausenmenü (`kit_fundbuch.gd`, `kit_stand.gd`); Ausblicke an acht Stellen (`kit_ausblicke.gd`, `kit_regie.gd`).
- **Tests:** `erkunden_touren_test.gd`, `kit_fundbuch_test.gd`, `kit_ausblicke_test.gd`.
- **Nicht enthalten:** die drei Hospiz-Filmszenen und der Stick zum Gehen am Handy, beide kommen mit Paket 3.
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen.

## NEU 3.135.0 (real-sim-klettern, 25.12.2026): Klettern im Sprung, Brücke unter Druck, Hinweise beim freien Erkunden

- **Freigabe:** Besitzer, Paket 1 «Klettern» (Stand `wip-gp-paket1` 2a21123a), Veröffentlichung am 25.12.2026, 01:59 nur bei ganz grüner Prüfung. Neuerungen wie seit 3.131.0 nur in `inhalte/neu_punkte.json`, `ui_gemeinsam.json` und MoveEye sind unverändert.
- **Klettern:** Mit der Springtaste greift die Figur in «Die Karte des Grossvaters» eine Kante und zieht sich hoch, auch aus der Luft, nur an den vorgesehenen Kanten (`kit_figur.gd`, `kit_parcours.gd`).
- **Kapitel 2:** Die Bretter der Hängebrücke brechen beim Rennen hinter der Figur weg, wer trödelt, hängt am nächsten Brett und zieht sich hoch; im Kindermodus halten sie wie bisher (`kit_bruecke.gd`). **Kapitel 4:** Stufen erst mit eingehängtem Seil (`kit_k4.gd`).
- **Frei erkunden:** antippbare Hinweise «Hochklettern» / «Abseilen» (`erkunden_hinweise.gd`), die Meldung bei einem Fund ist auch auf dem ruhigen Bildschirm zu sehen. **Handy:** Die Anzeige «Aus» liegt nicht mehr über der Leiste (`abgleich.gd`).
- **Tests:** `kit_klettern_test.gd`, `erkunden_hinweise_test.gd`, `sim_schutzanzeige_test.gd`, `figur_ik_test.gd`.
- **Bekannte Grenze:** Bei gleichmässig nur 3 Bildern pro Sekunde greift die Figur die Kante aus der grössten Distanz nicht immer (15 von 24), ab 5 Bildern pro Sekunde 24 von 24.
- **Ungeprüft:** echte Geräte (Handy, iPad), echter Controller, Grafik-Modus «Hoch» (Forward+).
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen.

## NEU 3.134.0 (real-sim-3134, 25.12.2026): Landschaft im Stil von Kapitel 7, Foto im Fotomodus

- **Freigabe:** Besitzer, Landschaft (Stand `wip-land-bergtal` 6e2477a8) und am 25.12.2026, 00:44 das Foto im Fotomodus. Neuerungen wie seit 3.131.0 nur in `inhalte/neu_punkte.json`, `ui_gemeinsam.json` und MoveEye sind unverändert.
- **Landschaft:** Kapitel 1 bis 6 von «Die Karte des Grossvaters» mit Wiesen, Felsen, Bächen und wärmerem Licht wie Kapitel 7; Bergtal, Maggie und die Umgebung des Hospizes mit satterem Grün und mehr Blumen je nach Jahreszeit. Gilt ab der Bildqualität «mittel», nicht in «Lite» und nicht im Browser. Das Bild für die Kameras von MoveEye im Bergtal bleibt gleich. Einzelheiten: `docs/UEBERGABE_landschaft_k1_k3.md`, `docs/landschaft/PLAN_BERGTAL.md`, `docs/landschaft/WUENSCHE_STIL.md`.
- **Fotomodus (P) bei «Frei erkunden»:** das gespeicherte Foto übernimmt im Bergtal Licht, Farben, Pflanzen und Dunst des Fensters, ohne Hilfsmarken (`erkunden_extras.gd foto()`). Das Panorama der Aussichtspunkte bleibt absichtlich wie bisher: Es zeigt, was MoveEye sieht.
- **Tests:** `bergtal_stil_test.gd`, `kit_land_test.gd`, `k6_welt_test.gd`, `tal_optik_test.gd`; Bilder mit `bergtal_stil_hp.py`, `land_bilder_hp.py`, `schlucht_bilder_hp.py`.
- **Ungeprüft:** altes iPad (nur Besitzer), Grafik-Modus «Hoch» (Forward+), Kapitel 3 am Bach in Qualität «hoch».
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen. Vorlage der Neuerungen: `docs/landschaft/neu_punkte_vorlage.json` (übernommen).

## NEU 3.133.0 (wip-sim-3133, 24.12.2026): Vierbeiner Pro klettert, wackelige Tests stabil, kleine Fehler

- **Freigabe:** Besitzer, Entscheid zu Schritt 2 am 24.12.2026, 02:58. Neuerungen wie bei 3.132.0 nur in `inhalte/neu_punkte.json`, `ui_gemeinsam.json` und MoveEye sind unverändert.
- **Kleine Fehler** (`wip-wackel-godot`, 843c49c6): 2er-Roboter richtet sich quer auf (`roboter_bewegung.gd AUFRICHTEN_2`), Hund und geworfener Ball rechnen bei wenigen Bildern in Schritten von höchstens 0,05 s (`hund_gang.gd _schritt()`, `erkunden_hund.gd`), Maggie bleibt im Murmeltier-Film stehen (Feld `"bleib"`), Lade-Hinweis der Figur blinkt nicht (Gruppe `ruhe_bleibt`), CPU-Anzeige wird im Haupt-Faden gesetzt (`mini.gd`).
- **Tests:** Godot-Tests warten auf Zustand oder Zeit im Spiel statt auf die Uhr.
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen.

### Roboter-Labor «Vierbeiner Pro», Schritt 2 (`wip-vierbeiner-pro2`, 4c9b7e72): Klettern, Knie automatisch, Höhle

- **Klettern** (`roboter_pro_klettern.gd`): kein Takt, Tritt für Tritt. `_tritte()` sucht flache Flächen, `_haltung()` Höhe und Neigung des Körpers aus der Reichweite der Beine, `_beine_frei()` prüft die Kante. Er hebt ein Bein erst, wenn der echte Schwerpunkt im Dreieck der anderen Füsse liegt. Sicher bis 24 cm (15 von 16 Anläufen), 28 cm gelingt in rund 4 von 5, sonst bleibt er meist stehen. `STUFE_MAX` nicht einfach erhöhen, zuerst Reihen messen.
- **Automatisch** klettert ab `KLETTER_AB` (8,5 cm). `_vorschau()` sieht 72 cm voraus; vor einer Mauer (`mauer`) hält er an und nennt den Grund (`hinweis()`).
- **Knie automatisch** (`knie_auto`, Schalter in «Gangart»): hinauf vom Hindernis weg, hinunter zu ihm hin.
- **Höhle:** Knöpfe Arm, Licht, Umdrehen (`PRO_TASTEN`, `pro_aktion`). Im Tal schiebt der Regler «Tempo draussen» nicht, solange er klettert, umdreht oder aufsteht (`rechnet_echt()`).
- **Neu hinstellen:** immer zuerst `bew.aufgestellt()`, sonst glaubt er noch, er liege auf dem Rücken.
- **Nicht gebaut:** seitlich zwischen Wänden hochstemmen. Gerechnet 6,5 bis 8,4 N·m je Motor ohne Beingewicht (Spitze 9), im Versuch rutschte er ab. Entscheid des Besitzers 24.12.2026, 02:58: weglassen.
- **Offen:** Lastanzeige der anderen Laufroboter (gleicher Rechenfehler). Entscheid des Besitzers 24.12.2026, 02:58: später.

## NEU 3.132.0 (real-sim-3132, 24.12.2026): alle Stimmen, Vierbeiner Pro, Aufstell-Planer, Dämmerung im Prüfstand, Trailer

- **Freigabe:** Besitzer 23.12.2026, 21:01 (Planer, Prüfstand, Trailer) und 21:18 (Vierbeiner Pro).
- **Planer, Dämmerung, Trailer:** Rückgabe `docs/sim_3132/RUECKGABE.md`. `DAEMMERUNG_AB` in `testrun.gd` nennt 3.132.0 und muss zur Nummer des Releases passen.
- **Stimmen:** Freigabe 21:01 und 22:21, `wip-stimmen-alle` (643972da), Einzelheiten `docs/stimmen/LIESMICH.md`. Bis 3.131.0 fehlten bei Kapitel 6 und 7 die `.ogg.import`, die Sätze waren in den Paketen stumm: **vor dem Signieren im Pi- und Web-Paket nachsehen, dass sie drin sind.** Neuer oder geänderter Satz in den Kapiteln = neue Aufnahme, sonst ist `kit_stimmen_test.gd` rot.
- **Grossvater-Karte:** ohne «Neu beginnen» (Besitzer 24.12.2026, 00:30), `neu()` bleibt für MoveEye und `/control`. Ist der neue Modus ausgeschaltet, bleibt der Knopf, weil «Ganzes Spiel» dort fehlt.
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen; ein ganzer Prüfstand-Lauf mit MoveEye; der Trailer am Bild.

### Roboter-Labor «Vierbeiner Pro», Schritt 1 (`wip-vierbeiner-pro`, c5c68d67)

- **Freigabe:** Besitzer 23.12.2026, 21:18. Eigenes Modell `kp` in der Liste «Modell» und in der Höhle; der Vierbeiner `k4` ist unverändert (Test zahlengleich).
- **Dateien:** `roboter_pro_modell.gd` (Masse in Metern, 27 Antriebe, Motorwerte, echte Momente `_momente()`), `roboter_pro_bewegung.gd` (Bein-Rechnung, Füsse, Gangarten, Umfallen, Umdrehen, Knie), `roboter_pro_arm.gd`, `roboter_pro_seiten.gd` (Aufbau, Bedienfeld, Tasten). `roboter_labor.gd` und `roboter_steuerung.gd` rufen nur an (`pro()`, `_pro()`).
- **Stand-Regel:** Standbeine werden für die GEWÜNSCHTE Lage des Körpers gerechnet, das schwingende Bein für die wirkliche. Mit der wirklichen Lage für alle bleibt jede Neigung stehen und er kippt.
- **Wiegen** (`_wiegen_bei`): der Körper pendelt so, dass die Last samt Schwung über den stehenden Füssen bleibt.
- **Momente:** Godot meldet die Kontaktkräfte eines ruhig stehenden Fusses als 0 und beim Aufsetzen viel zu gross. `_momente()` rechnet darum mit der Impuls-Änderung aller Teile. Die anderen Laufroboter zeigen weiter die alte Schätzung.
- **Test:** `werkzeuge/roboter_pro_test.gd` (`-- --nur Gang,Arm`, `--spur` = Verlauf).
- **Schritt 2:** seit 3.133.0, siehe oben.

## NEU 3.131.0 (real-sim-3131, 23.12.2026): Pausenmenüs, Fenster schliessen, Spiel-Assistent am Handy

- **Freigabe:** Besitzer 23.12.2026, 18:15. Quelle `wip-sim-3131` (Rückgabe mit allen Punkten und Tests: `docs/sim_3131/RUECKGABE.md`).
- **Neuerungen nur im Simulator:** `inhalte/neu_punkte.json` («sim», gleicher Aufbau wie in `ui_gemeinsam.json`) wird in `news.gd` dazugenommen. Damit braucht ein reines Sim-Release für seine Einträge kein MoveEye-Release mehr; `ui_gemeinsam.json` bleibt unverändert. Neuerungen ohne Ziel stehen unter «klein» (jede Zeile unter «punkte» braucht einen Link).
- **Offen:** Rumantsch der neuen Texte zum Korrekturlesen; echter Controller, echtes Handy.

## NEU 3.130.0 (real-sim-3130, 23.12.2026): «Neu in dieser Version» mit Links, ein grosses Fenster, Stick überall gleich

- **Freigabe:** Besitzer 23.12.2026, 15:24 und 15:27 (Fenster «Neu …»), 16:22 (ein Fenster, Stick), 16:51 (Stick hoch = Blick hoch, «Y umkehren» ab Werk aus). Quellen `wip-sim-3130-neu` und `wip-sim-3130-fenster` (Rückgabe `docs/sim_fenster_stick/RUECKGABE.md`).
- **Fenster «Neu in dieser Version»** (`news.gd`): Texte und Ziele in `ui_gemeinsam.json` «neu_punkte» → «sim». **Jede neue X.Y.0 braucht dort ihre Neuerungen mit Ziel und Texten in 5 Sprachen oder «keine» mit Grund**, sonst ist `werkzeuge/neu_sim_test.gd` rot. Die Datei steckt auch in MoveEye (`quelle/639p`): eine Änderung braucht ein MoveEye-Release, darum die Einträge vorher dort mitgeben. X.Y.1 ohne Eintrag zeigt den Text aus `neu_data.gd`.
- Gemerkt in `news_seen` (erledigt bis) und `news_ticks` («Version:id,…»). `startansicht()` sagt, wann das Fenster kommen darf; `close(false)` = «Später», `weichen()` = macht Platz und kommt wieder, `erledigt()` = OK. `neu_ziele` liest der Simulator nicht mehr (nur noch ältere Simulatoren). /control «news»: `show | tap (id) | ok | close`.
- **Ein grosses Fenster** (`ein_fenster.gd`): neues grosses Fenster = eine Zeile in `_gross()`. Test `ein_fenster_test.gd`.
- **Stick:** eine Stelle für die Richtung, `padmap.blick_y`; «Y umkehren» (`pad_inv_y`) gilt überall, einmaliger Umzug auf aus.
- **Offen:** echter Controller, echtes Handy.

## NEU 3.129.0 (real-sim-3129, 23.12.2026): kleine Verbesserungen zur Spielfigur, Leiter in Kapitel 2

- **Freigabe:** Besitzer 23.12.2026, 12:32 (Fragebogen 12:31).
- **Reiter «Gesicht»** (`erkunden_gestalten.gd KLAPP`, `_klapp_kopf()`): «Regler» (Nase, Kinn, Wangen, Augen) und «Farben» (Haut, Augen) zu, der Rest offen. Gilt auch am PC. Beim Öffnen rollt die Seite dorthin. Handy 390 × 844, Inhalt zu sichtbarem Teil: vorher 3,8, zu 2,4, Farben offen 3,3, Regler offen 3,5.
- **Hinweis, solange beide Köpfe-Pakete fehlen** (`figur_kopf.gd fehlt()`, Reiter Person bis Kleider): «werden noch geladen» mit Prozent oder «fehlen noch»; das Fenster schaut alle 0,5 s nach. `test_ohne` = Tests ohne Pakete.
- **Startfenster** (`kit_abenteuer.gd _start_karte()`): Satz zur eigenen Figur nur, wenn jemand eine gestaltet hat (`kit_aussehen.gd eigene()`).
- **Enkel** (`kit_aussehen.gd held()`): kein Bart, Haarfarbe Grau wird Braun, nur in der Darstellung. Andere Rollen unverändert.
- **Leiter Kapitel 2:** `"bis_wand": "fallwand"` (`kit_parcours.gd`): Höhe = Oberkante dieser Wand. `kit_figur_test.gd` prüft jetzt zehn Zeitpunkte statt eines Bildes.

## NEU 3.128.0 (real-sim-3128, 23.12.2026): neue Spielfigur (Teile 1-7), «Frei erkunden» und Geschichte

- **Freigabe:** Besitzer 23.12.2026, Teile 1-6 um 06:28, Teil 7 (Geschichte) um 08:16. Quelle `wip-spielfigur`, Commits `807a31f` und `5266ffe`; Einzelheiten `docs/spielfigur/RUECKGABE.md`.
- **Dateien:** `scripts/figur_kopf.gd` (Gesicht, Haare, Hut, Bart, Brille, Kleider, Schuhe, Rucksack), `shaders/kopf_*.gdshader`, Auswahl `erkunden_figur.gd`, Fenster `erkunden_gestalten.gd`, Geschichte `kit_aussehen.gd`. Skelett und Bewegungen bleiben `figur_mensch.gd` / `menschen_v1.zip`.
- **Wer neu aussieht:** nur die eigene Figur (`look["figur"]`) und Lia, Toni, Grossvater / Vater (`npc_look["figur"]`, `kit_aussehen.gd PERSON`). Alle anderen Menschen bleiben wie bisher.
- **Rolle und eigene Figur** (`kit_aussehen.gd held()`): Die Rolle bestimmt immer Geschlecht, Alter und Grösse. Gibt es eine gestaltete Figur (`eigene()`, irgendetwas anders als ab Werk, ohne «Darstellung»), kommen Gesicht, Farben, Statur, Kleider, Hut, Bart von ihr; passt das Geschlecht nicht zur Rolle, kommen Frisur (und kein Bart) von der Rolle. Ohne eigene Figur: die feste Person der Rolle aus `kit_figur.gd LOOKS` (Fix 3.124.0, nichts ist Zufall). Test `kit_rollen_test.gd`.
- **Pakete:** `pakete/koepfe_v1.zip` (fein, 47.8 MB) und `koepfe_leicht_v1.zip` (einfach, 17.9 MB), Grösse und SHA-256 in `figur_kopf.gd PAKETE`. `werkzeuge/koepfe_ins_paket.sh` legt beide nach `figuren/` in die Pakete Windows und Linux (bricht bei falscher Prüfsumme ab, Test `menschen_paket_test.py`). Der Workflow «Sim-Pakete» ruft `windows_paket.sh` / `linux_paket.sh` auf und braucht keine Änderung. Das Pi-Paket enthält sie nicht.
- **Fehlen sie** (Browser, Pi, HP-Update): `holen()` lädt einmal pro Start die passende Fassung von main; bis dahin, ohne Netz oder bei falscher Prüfsumme bleibt die bisherige Figur (Menschen-Paket). Liegt nur die andere Fassung vor, gilt so lange diese.
- **Nach Neubau der Pakete:** neuer Dateiname (v2), `koepfe_ins_paket.sh --eintragen`. `koepfe_v1.zip` / `koepfe_leicht_v1.zip` nach der Veröffentlichung nie ändern.
- **Speicher** (Lite, ohne Grafikkarte, Spitze; Texturen und Netze liegen dort im normalen Speicher): Kapitel 7 mit Lia 2057 MB in 3.127.0, einfach +154 MB, fein +397 MB. «Frei erkunden» nach 30 gestalteten Figuren einfach +199 MB, fein +390 MB; danach wächst es nicht mehr (`_netz()` behält höchstens 160 Netze). Ursache: Bilder der feinen Fassung (entpackt rund 69 MB, einfach 22 MB), die ganz geladenen Teile-Dateien (alle Haare, Hüte, Kleider) und fertige Netze mit Mimik-Formen. Handy, Browser und Lite nehmen von selbst die einfache.
- **Maggies Knurren** kommt wie das Bellen (3.127.0) von ihr selbst (`maggie_hund.gd knurren()`), vorher Talhöhe 0. Test `kit_bellen_test.gd`.
- **«Hängst du fest?»:** freiwilliges Feld `"fest_s"` je Schritt (`kit_abenteuer.gd stecken_s()`, 90 bis 180 s), ohne Feld weiter 90 s. Gesetzt: Kapitel 6 dickste Arve 150, Skizze 120; Kapitel 7 Gabelung unten / oben 150, Ringstein 180, Efeu 120, Maggies Bellen folgen 180. Test `kit_weg_test.gd`.
- **Leiter in Kapitel 2** (älterer Fehler, 1,9 m Sprung oben): behoben in 3.129.0.

## NEU 3.127.0 (real-sim-3127, 23.12.2026): Kapitel 7 «Das Tal der drei Steine», Maggies Bellen

### Kapitel 7 (aus wip-kapitel7, vom Besitzer am 23.12.2026 06:28 freigegeben)

- **Unterlagen:** `docs/kapitel7/` (Entscheide, Bauplan, Ablauf-Plan, Karte, Rückgabe mit bekannten Schwächen). Weg 1676 m vom Spalt bis zum Rastplatz, 8 Stationen, 2 Gabelungen, 6 Nischen, 4 Abzeichen. Kapitel 8 (Norden bis zur Höhle) ist nicht gebaut.
- **Dateien:** `kit_k7.gd` (Spiel), `kit_k7_daten.gd` (Szenen, Texte), `kit_k7_gelaende.gd` / `_welt.gd` / `_kulissen.gd` / `_orte.gd` und `k7_boden.gd` (Tal), `kit_k7_lia.gd` (Begleiterin), `_stufe.gd` (Räuberleiter), `_ring.gd` (Rätsel), `_bellen.gd` (Klangringe), `shaders/k7_fels.gdshader`. `shaders/bach.gdshader` hat neu den Wert `tiefe_farbe` (Standard = wie bisher).
- **Im Menü:** `kit_abenteuer.gd KAPITEL_FERTIG` und `kit_stand.gd KAPITEL` enthalten 7; `KAPITEL_PROBE` ist leer und bleibt für das nächste Kapitel im Bau (nur Entwickler-Aufruf, kein Menü, kein Spielstand).
- **Spielstand:** Wer das damals letzte Kapitel fertig hatte, hat kein «lauf»; `kit_stand.gd _sauber()` zeigt dann auf das nächste neue Kapitel. Das Abzeichen «Beide Geschichten geschafft» gilt mit den Kapiteln 1 bis 6 (`KARTE_BIS`, `karte_geschafft()`), neue Kapitel nehmen es niemandem weg; die Karte zeigt 100 % erst mit allen Kapiteln.
- **Test:** `kit_k7_test.gd` (fester Takt `--fixed-fps 30`, spielt das ganze Tal), dazu `kit_kette_test.gd`, `kit_stand_test.gd`, `kit_rollen_test.gd` mit Kapitel 7. Bilder: `kit_k7_bilder.gd`, `kit_k7_spielbilder.gd`.
- **Offen:** Homepage-Kachel (MoveEye, `quelle/639zzzh_homepage.py HP_GV_KAPITEL`) braucht für den Knopf «Kapitel 7» die Zeile `(7, "3.127.0")` in einem MoveEye-Release.

### Maggies Bellen

- `maggie_hund.gd bellen(p, n, wer)`: Der Ton kommt von der Figur selbst (`wer`, sonst Maggie), 0,25 m über den Pfoten. Vorher nahm er Talhöhe 0 (`ppos()`), also 70 bis 745 m unter ihr; zwei Stellen in Kapitel 6 gaben zudem Weltkoordinaten. Die eingestellte Lautstärke ist gleich (−2 dB, wie beim «Frei erkunden»), zu hören ist das Bellen in Kapitel 1 bis 6 damit deutlich besser als bisher.
- «Frei erkunden» bellt über `erkunden_hund.gd _bellen()` (eigener Weg, unverändert). Test `kit_bellen_test.gd`.
- Knurren (`knurren()`): gleich gelöst in 3.128.0.

## NEU 3.126.0 (real-sim-3126, 23.12.2026): Quad / Mover Steuerung und Aussehen

### Steuerung (Besitzer 20:04 «Lenkung + Trigger»)

- **Ursache:** im Profil lag «lenken» nur auf dem rechten Stick; der linke Stick links / rechts war «seitwärts» und wirkte nur bei der Allradlenkung (R1 / L1).
- **Jetzt:** eigene Belegung der Fahrzeuge (`roboter_steuerung.gd`: `AKTIONEN_FZ`, `standard_fz()`, `fahrzeug_belegung()`, Datei `user://fahrzeug_steuerung.json`), die Laufroboter behalten ihre. Linker Stick / A D lenkt bei «wie ein Auto» und Panzerlenkung (`lenken()`), bei Allradlenkung seitwärts; rechter Stick / Q E dreht immer. R2 Gas, L2 Bremse, nach dem Stillstand rückwärts, beide stufenlos. Steuerkreuz hoch / runter = Tempo-Stufe je Druck (0,5 m/s, Wanderwagen 0,1). Shift / Ctrl (halten) bleiben auf der Tastatur.
- **Alte eigene Profile** werden beim ersten Mal übernommen (`fz_aus_alt()`): eigene Änderungen bleiben, der Rest wird neuer Standard; liegt etwas Eigenes schon auf einem neuen Knopf, bleibt die neue Aktion leer.
- **Bremse:** `bew.bremse` (0 … 1) → `m.brems_anteil` = Anteil des Bremsmoments. «Wie ein Auto»: die Vorderräder folgen dem Stick auch im Stand und beim Bremsen und stellen sich beim Loslassen gerade (vorher blieben sie stehen).
- **Name der Lenkart** (und die Tempo-Stufe) steht kurz gross am Bildschirm (`schild()`), auch ohne untere Leiste.
- **Höhle / Bergtal:** Stick lenkt bei jeder Lenkart, R2 / L2 wie im Labor. Solange ein Fahrzeug fährt, lösen R2 / L2 dort sonst nichts aus (`erkunden_tasten.gd trigger_fahren`: kein Werfen, kein Feldstecher, kein Kopf von MoveEye). Das Steuerkreuz bleibt dort bei Lampe / Nacht / Rucksack / Ort, eine Tempo-Stufe gibt es dort nicht; R1 / L1 wechseln dort die Lenkart nicht (Auswahl vor dem Losfahren).
- **Alter Fehler behoben (seit dem Ausblenden des Sticks, 21.12.2026):** am PC lenkte in der Höhle **keine** Taste und kein Stick den Roboter (auch Laufroboter): mit dem ausgeblendeten grünen Stick schrieb `rover_pad.gd` den Befehl der Figur nicht mehr. `hoehle_labor.gd _befehl()` fragt jetzt direkt.
- Test: `werkzeuge/roboter_fahrzeug_steuerung_test.gd`; dazu Controller-Prüfungen in `roboter_fahrzeug_hoehle_test.gd`.

### Aussehen (Stil «Expedition», Vorlage Skizze 2)

- **Datei:** `scripts/roboter_fahrzeug_form.gd` (neu, im Export «labor»), nur Bild. Masse der Skizze in `FORM`, gemeinsame Zahlen in `masse()`. Test `roboter_fahrzeug_aussehen_test.gd` (Physik = 3.124.0 mit festen Sollwerten, nichts ragt durch ein Rad, Kopf-Kamera frei, Grenzwerte), Bilder `roboter_fahrzeug_aussehen_bilder.gd` («seite» im Massstab der Skizze).
- **Netze:** was sich zusammen bewegt, ist ein Netz mit zwei Materialien und Farben in den Punkten (Lite: ein Material).
- **Platz der Räder:** bei der Allradlenkung schlagen alle Räder bis 90° ein. Darum ist die Karosserie neben den Rädern schmal (Kollision unverändert der alte Kasten), Schwingen und Wippen enden innen vor dem Schwenkkreis, und ein **Bügel** führt über den Reifen zum Lenkzapfen (nicht in der Skizze; der Mast ist mit 50 cm länger als dort gezeichnet – der Besitzer hat beides gesehen, es bleibt so, 23.12.2026 01:18). Kotflügel hängen am Radträger (federn und lenken mit).
- **Grenzwerte:** bei sehr schmaler Spur oder sehr grossen Rädern (`masse()["platz"]` = false) reicht der Platz nur für gerade Räder; bei kurzem Radstand mit grossen Rädern überlappen sich die Räder des Movers schon selbst (wie vorher).

- **Offen:** echter Controller und echte Grafikkarte nicht geprüft. Rechenzeit je Bild (ein Durchgang ohne Grafikkarte, belasteter Rechner): Quad 405 → 510 ms, Mover 428 → 546 ms; vereinfacht Quad 531 → 454 ms, Mover 392 → 474 ms – «vereinfacht nicht langsamer» ist damit nicht belegt.

## NEU 3.125.0 (real-sim-3125, 23.12.2026): ferne Laubbäume im Sommer grün, im Winter kahl

- Ursache: `werkzeuge/baum_impostor.gd` setzte keine Jahreszeit und lief im Dezember; 8 Ferne-Bilder hatten 0 % Blätter (Ahorn, Birke, Buche, Eiche, Esche, Hasel, Lärche, Obst). Jetzt immer Monat 7 (jetzt 84 bis 96 % Blätter), Abbruch bei falscher Jahreszeit; `--kahl` (auch in `baum_impostor.py`) bäckt die Winterbilder.
- Zwei Bildpaare je Art (`IMP_KAHL` in `scripts/baeume.gd`): `texturen/baum_imp_<art>[_n].webp` (Sommer) und `baum_imp_<art>_kahl[_n].webp` (die bisherigen kahlen, gleiche Rahmen `IMP`). Nur das Sommerbild zu nehmen ging nicht: Dessen Rinde hinter den Blättern gab im Winter verklumpte Zweige.
- `shaders/baum_fern.gdshader` wechselt pro Bildpunkt mit `bare` (Rauschen); `_imp_bilder()` (aus `sync_group`) lädt nur, was `bare` braucht: 0 = Sommer, 1 = kahl, dazwischen beide.
- Lite: keine Ferne-Bilder für diese Arten, unverändert (Browser ab Werk Lite; wer dort «Normal» wählt, bekommt sie). Test `baeume_gfx_test.gd` (Blattanteil, Winterbilder, was wann geladen ist).
- Offen: Mitten im Laubfall und beim Austrieb wirken die Blätter fern wie Flecken (Rauschmuster wie bisher); Bildrate in dieser Zeit auf echter Grafikkarte nicht gemessen (doppelt so viele Bild-Zugriffe), «Normal» im Browser nicht angesehen.

## NEU 3.124.0 (wip-gfx-camping2, 22.12.2026): Grafik «Campingplatz» Paket 1 + 2

Wohnwagen, Firstzelt, Velo, Kleinteile, Boden, kurzes Gras, Berge in der Szene «camping»; Wohnwagen, Velo, Fahne, Wäsche und Wohnwagen der Nachbarn in allen Szenen. Worauf andere Arbeiten achten müssen (Gras-Shader, Netze, `flat_nodes`): `docs/UEBERGABE_campingplatz_grafik.md`. Test `camping_schoen_test.gd`, `camping_schoen_welten_test.gd`, Bilder `camping_bilder.gd`, `camping_welten_bilder.gd`.

Dazu (wip-rollen-aussehen): die eigene Spielfigur in der Karte des Grossvaters hat je Rolle eine feste Person (`kit_figur.gd`, `actor.gd`, `figur_paket.gd`); Test `werkzeuge/kit_rollen_test.gd`.

## NEU 3.123.0 (wip-spiel-kamera, 22.12.2026): Folgekamera der Spielfigur ruhiger (Paket C)

- `scripts/kit_regie.gd` `_folge_xform`: Die Kamera ist eine Kugel am Arm, alles ist eine Armlänge (`_fegen`: Boden, Felsbrocken, Hindernisse, Decken); nichts wird nachträglich verschoben. `_umgebung` sammelt einmal pro Bild, was in Reichweite ist.
- Kürzer: 12 m/s, nur wenn sie sonst in etwas steckt sofort (`_steckt`); länger: nach 0,35 s langsam. Im Raum (DECKEN) lehnt der Arm zur Seite (`_raum_schub`) und ist flach genug für 3,4 m; ganz nah weiterer Bildwinkel (62 → 74°). Geht die Figur auf die Kamera zu (aus der Hütte), dreht sie im Raum rechtzeitig, immer auf derselben Seite. Hand (rechter Stick / Maus / Wischen) hat 1 s Vorrang.
- Maggie: Blickpunkt höchstens 2,8 m vor ihr, Übergang Figur ⇄ Maggie 1,1 s statt 0,6 s.
- Test `werkzeuge/spiel_kamera_test.gd` (Grenzwerte je Stelle; `--messen=DATEI.json` schreibt nur Zahlen). Vorher → nachher: Hüttentür Sprung 3,98 → 0,81 m, Drehung 77 → 9°; Kristallkluft 4,36 → 0,81 m, 88 → 9°; Kammer unter 1,4 m 21 → 0 %; offene Strecke unverändert (Verzug höchstens 0,97 m).
- Noch eng: Figur steht im Türrahmen und die Kamera wird quer gestellt; hinterste Ecke der Riegelwand (36,7 / −3) von Hand; Vorhang Kapitel 6 (rundum: Sicht verdeckt vorher 9, jetzt 54 von 360 Bildern); Gang und Seite 1 in Kapitel 6 (Kamera öfter unter 1,4 m, dafür selten hinter der Wand).

## NEU 3.122.0 (22.12.2026): CPU-Anzeige

Text `cpu_text_von()` in `main.gd`; im Fenster in der Titelzeile (`_titel_setzen` / `_titel_neu`), im Vollbild `cpu_pill` unter dem Logo (`main_menues.gd`). Kein Fenster / Reiter «cpu» mehr. Test: `cpu_titel_test.gd`.

## NEU 3.122.0 (wip-wanderwagen, 22.12.2026): Wanderwagen im Roboter-Labor, Schritt 1

- **Was:** drittes Fahrzeug in der Modell-Liste (auch in der Höhle): Gepäckwagen mit 2 Rädern, den eine gehende Figur an der Deichsel zieht. Er hilft bergauf nach Hilfe-Stufe (aus / 30 / 60 / 80 / 95 %), bremst bergab immer selbst (90 %) und lädt; voller Akku → Scheibenbremsen; Loslassen / Sturz = Motoren aus, sanft bis Halt; Feststellbremse. Mitfahren, Zugbügel, Zelt, Licht und Mast: Schritt 2 unten.
- **Dateien:** `roboter_fahrzeug_wagen.gd` (erbt von `…_modell.gd`: Form, Massen, Figur, Deichsel, Regler, Energie, Kippen, Bild), `…_wagen_bewegung.gd` (Befehl → Figur; «Gangart» = Hilfe-Stufe), `…_wagen_seiten.gd` (Bedienfeld, «Anleitung: Wanderwagen»), `…_wanderer.gd` (Figur, nur Bild). Alle vier im Export «labor». Test `werkzeuge/roboter_wagen_test.gd`.
- **Physik:** Deichsel starr am Wagen, Kugelgelenk an der Figur; Kraft = Feder + Dämpfer in 3 Richtungen, implizit (`_deichsel_step`). Regler (`_antrieb_step`) kennt weder Masse noch Boden: nötige Kraft = gemessener Zug + eigene Radkraft (0,15 s gefiltert), schneller Teil aus Neigung × gewogenem Gewicht. Räder, Federung und Haft-Anker vom Quad, aber mit vorgegebenem Moment (`tab["moment_regler"]`: `tc` Motor, `scheibe` / `scheibe_v` Scheibenbremse).
- **Energie:** Radleistung + Wicklung (`VERLUST` 20 % der Leistung am vollen Moment) + Leerlauf 0,25 N·m je Motor, Regler 95 %, Akku 97 % je Richtung, Elektronik 6 W. Annahmen, nicht gemessen.
- **Loslassen:** ein Wagen mit einer Achse kippt dabei vornüber; der Bug setzt auf zwei weichen Gummi-Kufen auf (`_puffer_step`, 6 cm, Zusatz des Erbauers), die Deichsel stösst am Boden an. Gebremst wird mit 1 m/s², beim Aufsetzen gibt es einen kurzen Ruck.
- **Haft-Dämpfung:** `haft_masse` (Basis 1,0) – bei hohem Schwerpunkt gibt der Wagen am Berührpunkt durch Wanken nach; mit der vollen Masse gerechnet wankte er im Stand von selbst und wanderte 5 mm/s.
- **Vereinfacht:** die Figur ist eine geführte Bewegung (zieht höchstens 300 N, fällt nicht um), Gepäck fest verzurrt.
- **Tabelle je Art** (`ARTEN` in `roboter_fahrzeug_modell.gd`) ersetzt die Abfragen `art == "mover"`; Schritt 2 der Anleitung «Neues Fahrzeug hinzufügen» unten heisst jetzt: eine Zeile in `ARTEN`; weicht das Fahrzeug stark ab, eine eigene Klasse wie `roboter_fahrzeug_wagen.gd`.
- **/control «roboter»:** `variante: "wagen"`, `lenkung` = h0 … h4, `loslassen`, `ankuppeln`, `feststellbremse` / `deckel` {on}, `zaehler`.

### Schritt 2 (Nr. robi-4, 31.12.2026): Mitfahren, Zugbügel, Zelt, Licht, Mast

- **Dateien:** `…_wagen_fahren.gd` (Umbau, Antrieb, Kurvenbremse, Fahrer), `…_klapprad.gd` (drittes Rad), `…_buegel.gd` (Figur am Zugbügel); `…_aufbau.gd` (Hülle: `setze(name, wert)`, `grund()`) mit `…_zelt.gd`, `…_licht.gd`, `…_mast.gd`. Die Köpfe sagen, was gerechnet wird. An der Deichsel ist `fahrt == null` und alles rechnet Zahl für Zahl wie in Schritt 1.
- **Physik:** nichts hält ihn aufrecht ausser Rädern und Stützen. Mitfahren: Kurvenbremse mit Reserve zur Kippgrenze, der Fahrer lehnt sich, zu steil = er bleibt stehen (`zu_steil`), bevor das Klapprad abhebt.
- **Wahl und Speichern:** `WAHL_W` in `p` (modus, v_fahrt, gangart, v_gehen / v_joggen / v_skates, licht, camping, mast, mastbild), gesetzt über `set_param()`; das Labor speichert `p` wie bisher. `einrichten()` (nur das Bedienfeld ruft es) stellt alles vor dem ersten Bau wieder her, das Zelt ist immer eingepackt. Höhle und Bergtal beginnen immer an der Deichsel.
- **Bedienfeld:** Zeilen «Fahrart» (oben) und «Zelt, Licht und Mast» (unter Auto-Power), `_platz()` in `…_wagen_seiten.gd`. Lehnt der Wagen ab, steht der Grund dort (`_grundzeile`), daneben je nach Grund ein Knopf (`HILFEN`: Gepäck auf 35 kg, Feststellbremse anziehen, Zelt abbauen, Wieder ankuppeln). Neuer Grund mit Knopf = eine Zeile in `HILFEN`.
- **Tests:** `roboter_wagen_fahren_test`, `roboter_wagen_aufbau_test` (ohne Bedienfeld), `roboter_wagen_labor_test` (alles über die Knöpfe, speichern, Modellwechsel). Bilder: `roboter_wagen_labor_bilder.gd`, `…_fahren_bilder.gd`, `…_aufbau_bilder.gd`.
- **Labor, Tasten:** `roboter_steuerung.gd` `AKTIONEN_W`, `standard_wagen()` (M / L / X, Controller X / B / Back), nur bei `_wagen()`; Steuerkreuz und R1 / L1 gelten je Fahrart (`…_wagen_seiten.gd` `tempo_stufe()`, `gang_wechseln()`). `/control` «set» {id, value} = `befehl()`.
- **Höhle und Bergtal:** Feld «Wanderwagen» oben links (`hoehle_labor.gd` `_wagen_feld()`), Aktionen in `hoehle_roboter.gd` `wagen_aktion()`, `/control` «wagen» {id, value}. Beginnt immer an der Deichsel. Mitfahren und Zugbügel draussen höchstens `WAGEN_TAL_KMH` (eine Konstante). Test `roboter_wagen_hoehle_test` (`--bruecke`, `--hang`: nur Berichte).
- **Grenzen im Tal:** Die Brücken tragen keinen Roboter (Boden = Höhenkarte, `decks` gelten nur für Figuren): über dem Tüfelsschlund stürzt er rund 20 m ab. Gleich vor der Höhle fällt der Boden mit 30° (1,6 m), dann mit 22° und 7° quer: mitfahrend kippte er dort (nach vorne geneigt trägt fast nur das Klapprad, das seitlich keinen Halt gibt). Der Hangschutz hält darum oben an, hinaus geht es an der Deichsel.
- **Hangschutz** (`…_wagen_hangschutz.gd`, Mitfahren und Zugbügel): tastet den Boden voraus ab, rechnet je Stelle die Kipp-Reserve (samt Federn und Lehnen) und gibt `v_max` und `halt` («quer», «runter», «hinauf») an, sonst keine Kraft. Dazu die Scheibe am Klapprad (`rad.bremse`) mit ABS vorne und hinten. Gegenproben: `fahrt.hangschutz`, `fahrt.vorne_bremse` = false. Messen: `roboter_wagen_hoehle_test --hang --saat 7` und `--ausgang`. Gemessen 31.12.2026, je 40 Fahrten geradeaus: Saat 7 vorher 11 gekippt / 1023 m, jetzt 0 / 869 m; Saat 11 jetzt 0 / 947 m; Höhlenausgang mitfahrend 10 von 10 angehalten, keiner gekippt.
- **Falle:** `fahrt` hält `buegel`, darum kennt `buegel` seine `fahrt` nur schwach (`weakref`); sonst werden beide nie frei.

## NEU 3.121.0 (real-sim-grafik, 22.12.2026): Grafik Schritt 3 «Boden» + Schritt 4 «Streuobjekte» im Bergtal

- Nur mit Foto-Texturen, ab Qualität «mittel», nie Lite / Web / «einfach» (`bergtal_texturen.gd relief_on()`, `boden_streu.gd on()`).
  Browser / ANGLE haben nur 16 Textur-Plätze (`plaetze_knapp()`): dort auch bei «Normal» von Hand kein Relief; `texturen/boden_*`
  ist aus den Vorlagen «Web» und «Grossvater Web» ausgeschlossen.
- Boden: `shaders/boden_relief.gdshaderinc` (CC0-Materialien von ambientCG, Farbe + Normale + Höhe) in `bergtal_boden.gdshader`:
  Fels und Erde von drei Seiten (keine Streifen an Böschungen), Geröll und Fels in zwei Massstäben, Wiesenflecken, Waldboden.
  Die acht Texturen gibt es nur in der Shader-Variante «#define RELIEF» (`bergtal_texturen.gd _variante()`); ohne sie hat der
  Shader gleich viele Textur-Plätze wie vorher. `bergtal.gd chunk_mesh`: UV = steilste Normale je Eckpunkt.
- Streuobjekte: `scripts/boden_streu.gd` (Felsformen für «boulder» / «karst» über `bib_berg.gd many()`, Geröll, Totholz als
  MultiMesh, Listen je Jahreszeit), `scripts/boden_nah.gd` (Nahfeld um die Kamera und den Lagerplatz, 12-m-Felder: Grasbüschel
  aus Halm-Karten, Blumen, kleine Steine; Winter: keines). Shader `fels_objekt`, `totholz`, `blumen_streu`, `halme_nah`.
- Werkzeuge: `boden_texturen.py`, `boden_halme.py`, `boden_bilder.gd` + `boden_ansichten.json` (Bilder, `--nur`, `--qual`),
  Test `boden_streu_test.gd`. Quellen: `CREDITS.md`, `LIZENZEN.md`, `texturen/QUELLEN.txt`.
- Lagerplatz: 4 m um das Zelt (bzw. die Fläche eines Platzes) ohne Büschel, danach allmählich (`boden_nah.gd _platz_rand()`).
- Leistung (Software-Bild, Bergtal, Bach / See / Mittag, gegen 62d5e35): Lite +4 … 5 %, «einfach» -5 … +2 %, «mittel» +40 … 100 %
  (Relief, Büschel, Bäume; «Automatisch leichter» geht dann von selbst auf «einfach»). Auf echter Grafikkarte noch nicht gemessen.
  Beim Messen `main.auto_perf = false`, sonst wechselt die Stufe mitten im Lauf.
- Später: Waldboden, Totholz-Dichte, Leistung «mittel» auf echter Grafikkarte, Halme an steilen Wiesen, Boden am Abend bläulich (nach dem Wechsel auf «einfach» gesehen).

## NEU 3.121.0 (real-sim-grafik, 22.12.2026): Grafik «Bäume nah / fern»

- `scripts/baeume.gd` (Kopf lesen): Foto-Zweige `texturen/baum_<art>.webp`, Foto-Rinde `texturen/baum_rinde.webp` (4 Lagen, `rinde_tex`), kein Kugel-Kern (alte Kronen-Teile nur Schatten, kleiner: `shaders/baum_schatten.gdshader`), Wind pro Ast (`baum_wind.gdshaderinc`), Ferne = 3D-Bild (`texturen/baum_imp_<art>[_n].webp`, `const IMP`, `shaders/baum_fern.gdshader`), Übergang über `FADE` 8 m (das Bild steht ganz da, der nahe Baum davor dünnt gerastert aus). Bergtal: alle Bäume mit Ästen als gemeinsame Netze (`_netz`, Zweige gefaltet: `FALTE`, Normal jeder zweite), Winter = Schnee oben auf den Zweigen. Licht: Schatten in der Krone dämpft nur das direkte Licht (`light()` in `baum_karten` / `baum_fern`).
- Lite (Besitzer 22.12.2026): im Bergtal Fichte / Lärche / Arve als einfaches 3D-Bild statt Kegel (`lite_bilder`, `LITE_WEIT`), keine Äste; Pi-Paket ohne `texturen/` = Kegel wie bisher. Web-Pakete: alle Baum-Texturen (Besitzer: «Längeres erstes laden»); `werkzeuge/sim_web_paket.py baeume alle|lite` stellt die Vorlagen um (ab Werk «alle»).
- Schalter zum Vergleichen: `MW_BAEUME=alt`, `MW_BAEUME_LITE=0`, `MW_BAEUME_FALTEN=0`.
- Werkzeuge: `baum_fototexturen.py` (Zweigbilder, trägt `FOTO_REF` ein), `baum_rinde.py`, `baum_impostor.gd` + `baum_impostor.py` (3D-Bilder backen / packen, trägt `IMP` ein; nach jeder Änderung an Zweigen / Kronen neu backen, in Stücken), `baum_studio.gd` (Bäume auf leerer Fläche, 30 s), `baeume_bilder.gd` (Ansichten im Bergtal). Test `werkzeuge/baeume_gfx_test.gd`.
- Später: ganz nah noch kartenhaft, Abend dunkel, Szenen-Nadelbäume (Lärche) licht, Laub fern heller als nah, heller Fleck am Arven-Stamm, Wind nur in Standbildern geprüft.

## NEU 3.121.0 (real-sim-grafik, 22.12.2026): Grafik Wasser, Himmel, Stufe «Ultra»

- `scripts/grafik_natur.gd` (main.natur; `stufe()`: 0 = Lite / Qualität «einfach» = alles wie bisher, 1 = Normal, 2 = Hoch, 3 = Ultra;
  `sky_tick()` am Schluss von `main._update_sky`). Alles Rauschen entsteht im Programm (keine Dateien, keine Lizenz).
- Himmel (`shaders/sky.gdshader`, `atmo`, `wolken_q`; 0 = alter Weg): Morgen- / Abendrot, Gegendämmerung, blaue Stunde ab Normal.
  Wolken: Normal = EINE Schicht (`wolken_flach`, 5 Textur-Zugriffe, billiger als die alten gerechneten Wolken), Hoch / Ultra =
  Lichtweg durch die Wolkenschicht (`wolken`, 28 … 72 Schritte). Regen / Schnee / Nebel: in allen Stufen die alte geschlossene Decke.
- Dunst über dem Tal (`shaders/taldunst.gdshader`, liest das Tiefenbild, ganze Bildfläche, HELPER_LAYER): ab Normal
  (`dunst_ab`, gemessen +1 … 3 %); Ultra dazu ein FogVolume. NICHT unter Forward+ mit MSAA 2× (= Hoch): das Tiefenbild kam dort im
  Test mit Software-Vulkan falsch (untere Bildhälfte ganz im Nebel; ohne MSAA und mit 4× richtig) – Schalter `dunst_msaa2`, am PC
  mit echter Grafikkarte prüfen. Unter Vulkan ist w nach INV_PROJECTION negativ: nie mit max() kappen.
- Wasser (Bergtal, ab Normal): `shaders/bach.gdshader` (Band mit UV längs / quer, UV2 = Ufer / Gefälle; Strömung bachab, Schaum
  über Stufen, Grund im Flachen), `shaders/wasserfall.gdshader` + `fall_band()` + `gischt()`, `shaders/bergsee.gdshader`
  (`wellen_k` > 0: Wellen, Spiegel aus dem Ufer-Profil + Himmel der Umgebung; Hoch / Ultra: SSR von Godot). KEINE Bild- / Tiefen-
  Textur in See und Bach (in OpenGL teuer und war schwarz). Für die Kameras von MoveEye stehen See und Bach still
  (`CAMERA_VISIBLE_LAYERS` & `helfer_ebene`): keine künstliche Bewegung im Bild.
- «Ultra» (`scripts/grafik_ultra.gd`, Menü «Grafik-Modus» nach «Hoch», `--grafik ultra`): Hoch + SDFGI voll (6 Kaskaden),
  Schatten 8192 bis 400 m, Volumen-Nebel 160 × 128 bis 400 m, SSAO / SSIL Ultra, SSR 128, Sichtweite × 1,6, MSAA 4×. Ohne Vulkan /
  in Lite: wie Hoch zurück auf Normal (gleicher Schutz, `FWD_STUFEN`).
- Runde 2 / 3 (22.12.2026): Bachgrund stufenlos aus drei Rausch-Lagen (ein Schwellwert auf EINEM Rauschen gab zweifarbige «Kacheln»),
  Textur `wellen_fein`; See: Land-Bild `_horizon2` (bergtal_landschaft.gd, 256 × 48: Farbe des Landes nach Richtung und Höhenwinkel),
  im Spiegel steiler gelesen (`elq`), sonst steht vom Ufer aus nur der dunkle Waldstreifen im Wasser; Wolken in Normal nur aus der
  glatten Wolkenkarte (das 3D-Rauschen 64³ gab vergrössert ein Stoffmuster); Taldunst: Schwaden-Rauschen am Ort statt nur nach
  Blickrichtung (gab senkrechte Streifen); Hoch / Ultra: Belichtungs-Automatik in der Dämmerung begrenzt
  (`grafik_hoch.belichtung_daemmerung`, Tag / Nacht unverändert). `env.fog_aerial_perspective` wird NICHT mehr verstellt
  (gälte auch für die Kameras von MoveEye).
- Später: schärferer See-Spiegel in Normal, Dunst in Hoch (MSAA 2×) an echter Grafikkarte prüfen, Ultra nach Runde 2 neu ansehen.
- Bilder: `werkzeuge/gfx_himmel_bilder.gd` (Stellen, `--perf`, `--natur-stufe`, `kamera` = Stillstand-Probe). Test: `werkzeuge/grafik_natur_test.gd`.

## NEU 3.120.0 (real-sim-spiel, 22.12.2026): Spielprüfung «Karte des Grossvaters» / «Maggie» – Pakete A + B
- Quelle: Spielprüfung 22.12.2026 (Test-Spieler ohne Bild). Paket C (Kamera) ist der Zweig wip-spiel-kamera (kit_regie.gd) – hier nicht angefasst.
- **A1 Baumstamm Kapitel 2:** `kit_figur.gd _balance_ab()` – Absteigen höchstens 0,6 m hinter dem Stammende, aber nie auf etwas
  Höheres (der Punkt lag 0,1 m IN der Fallwand → Figur oben auf der Wand, Schritt nie abgehakt). Gilt für alle Stämme / Bretter.
  Der Stamm selbst ist NICHT gekürzt. Zwischenziel am Stamm-Anfang (`ueber`).
- **A2 Kapitel 5 «Setz dich zu Lia»:** `kit_k5.gd _sitzen_tick` – «Aktion» neben Lia setzt hin (Touch hat keinen Sitzen-Knopf);
  `prompt()` «Hinsetzen». Zieltext mit `{sitz_taste}` (kit_abenteuer `tx()`): Touch «Aktion», Tastatur «Aktion / X», Controller
  «Aktion / ✚ ←». `kit_abenteuer.geraet()` (touch | pad | tasten, zuletzt benutzt) + `taste_text()`; kit_hud zeigt in der
  Aktions-Zeile den Knopf des Geräts ([E] / [□] / [X], Springen [Leertaste] / [✕] / [A]).
- **A3 Maggie-Einstieg:** `bergtal.gd WEIDE_LUECKEN` – Durchgang (2 Zaunteile, 5 m) im Weidezaun bei Tal −5,1 / 37,5 auf der Linie
  Start (30 / 22) → Grabstelle (−10 / 40); `_fence(…, {"luecken": …})`. Der alte Durchgang bei −4 / 57 ist der Höhenweg West
  (Zaun weicht jedem Weg aus) und bleibt offen.
- **B1 / B2 Wegweisung** (kit_abenteuer.gd): Schritt-Felder `punkt` [s, q] (Ziel ohne Ort: Leiter K1), `naechstes` [«fund:…» /
  «aktion:…»] (nächster offener: Stämme, Zeichen K3), `ueber` jetzt [s, q, r, (Höhen-Toleranz)] und überspringbar (ein
  späterer Punkt zählt auch). Kapitel 6 (`kit_k6.gd _wegweisung`): `weg_schlucht` [s von, s bis] = Punkte aus
  `kit_k6_gelaende.WEG_SCHLUCHT`, alle 6 m (Felsrippe, Band zum Vorhang, Rinne), `weg_bruch` (Kante, dann drüben),
  `punkt_schlucht` (Spalt: Brett).
- **B3 Fortschritt:** neu `kit_stand.gd` (Kopf lesen) – pro Spielstand-Platz in user://spielstand.json «k_stand»: fertige Kapitel,
  Abzeichen / Funde je Kapitel, «lauf» (Kapitel + Abschnitt + was bis dahin erledigt war). Gemerkt beim Start jedes Abschnitts
  (Szene mit Startpunkt) und am Kapitelende. «Weiterspielen» (Geschichten-Karte, Kapitelwähler-Knopf `weiter`, control kit
  `stand`) = Start am ANFANG des Abschnitts (`start({kapitel, szene, weiter})`, `Stand.laden_in`), nicht mitten im Schritt.
  Karte: `geschichten.gd _kit_stand()`; der alte Ablauf bleibt (ohne k_stand wie bisher, sonst Knopf `weiter_alt`).
  `geschichten_faden.gd karte_fertig()` = altes Finale ODER alle 6 Kapitel → Abzeichen «Beide Geschichten geschafft».
- **B4 «Maggie, such!» (K1):** Aktion mit `ab_szene` + `zone` (kit_parcours.gd aktion_bei) – erst ab Szene 8, nur draussen.
- **B5:** «Abschnitt springen» setzt bei der Leiter auf den Dachboden (Schritt-Feld `sprung`); Sperr-Meldungen in Kapitel 6
  kommen nach 6 s Anrennen wieder (`SPERRE_WIEDER_S`); kein Toast «alle_funde» in Kapitel 1; 8 fehlende Wörter übersetzt.
- **Nebenbei behoben:** `bergtal_aussicht.gd _pano_run` – wird das Tal während des Panoramafotos verlassen, bricht es sauber ab
  (vorher Skript-Fehler, danach ging kein Panorama mehr); gefunden im `kit_stand_test`.
- **Offen (nicht billig):** Tastennamen in ~20 Ziel- / Hinweistexten der Kapitel 3, 5, 6 («Leertaste», «C», «A / D», «H») – brauchen
  Platzhalter wie `{sitz_taste}` + 4 Übersetzungen je Text; Startpunkte an Kanten (W2: K3 Blockfeld, K6 Steg) nicht verschoben;
  Gleiten an Kanten (G1), Maggie-Gabelungen (M2), Maggie-Texte nur Tastatur (M3) nicht in den Paketen.
- Tests: `werkzeuge/kit_spielpruefung_test.gd` (K1, K2, K3, K5), `kit_spielpruefung_k6_test.gd`, `kit_stand_test.gd`,
  `maggie_zaun_test.gd`.

## NEU 3.119.0 (real-folge-quad, 22.12.2026): Fahrzeuge im Roboter-Labor – Quad und Mover mit echter Fahrdynamik (Idee 46)

- **Was:** zwei Modelle mit Rädern im Roboter-Labor (Modell-Liste, auch in der geheimen Höhle): «Quad (4 Räder)» – jedes Rad einzeln gefedert – und «Mover (6 Räder)» als Labor-Modell mit Wippen (Rocker-Bogie, Differential). Beide mit Mast und MoveEye-Kopf (Gehäuse v7 grob; im Web-Labor ebenfalls, Vorlage «Roboter-Labor Web» nimmt `gehaeuse.gd`, `geraet_v7.json`, `gehaeuse_v7_beta_modell.json`, `gehaeuse_v7_lite.glb` mit: +0,9 MB, gepackt +0,6 MB). Der Mover der Szenen (`mover_fahrwerk.gd`, `main._drive`) ist unverändert.
- **Dateien:** `scripts/roboter_fahrzeug_modell.gd` (Physik), `…_bewegung.gd` (Fahrbefehl → Räder, gleiche Schnittstelle wie `roboter_bewegung.gd`), `…_seiten.gd` (Bedienfeld: gleiche 5 Reiter, eigene Gruppen, eingeklappte «Anleitung: Fahrzeuge» in der Gruppe «Fahren»), `…_gelaende.gd` (Bahnen Fels mit Stufen 10 / 20 cm, Schlamm, Schnee, Gras, Kies, Hang 5–45°), `…_anzeige.gd` (Last je Rad, Schwerpunkt, Stützfläche). Tests `werkzeuge/roboter_fahrzeug_test.gd`, `roboter_fahrzeug_hoehle_test.gd`; Bilder `roboter_fahrzeug_bilder.gd`.
- **Physik (ein RigidBody3D + gerechnete Räder, `step()`):**
  - Federung: Kugel (Ø = Rad) von oben entlang der Federachse (`cast_motion`), Feder + Dämpfer je Rad; der Dämpfer rechnet mit der Geschwindigkeit des Rumpfs gegen die Bodennormale (nicht mit der Differenz zweier Einfederungen – das zitterte).
  - Reifen = **Haft-Anker** (Bürsten-Modell, `ANKER_WEG` 5 mm): Feder + Dämpfer zwischen Berührpunkt und Anker, längs und quer. Stehendes Rad = echte Haftreibung bis μ·N (Haftkreis), darüber wird der Anker nachgezogen (Gleiten; μ fällt mit der Gleitgeschwindigkeit vom Haft- auf den Gleitwert, `STRIBECK_V`). Rollendes Rad: der Anker entspannt sich mit dem abgerollten Weg → Kraft nach Schlupf-Verhältnis / Schräglauf-Winkel, Haftgrenze beim Schlupf `v0` des Bodens (`BODEN`). Rad + Boden + Motor implizit gerechnet (stabil bei 120 und 60 Schritten / s).
  - Kein Fahrbefehl = Bremse (trockene Reibung bis «Bremsmoment», ohne Strom): steht am Hang, kriecht nicht. `freilauf` (nur Modell-Variable, für Tests) = Räder frei.
  - Schlupfregelung kennt den Boden nicht: sie begrenzt die Soll-Drehzahl des Rads auf Fahrzeugtempo ± (`ASR_V0` + `ASR_ANTEIL` · Tempo + `ASR_QUER` · Quergeschwindigkeit).
  - Strom aus dem Drehmoment: I = T / kt, kt = Drehmoment / (Leistung / 14,8 V), Wicklungswärme am vollen Moment = `VERLUST` (20 %, Annahme) der Leistung.
  - Stufe / Wand («steil», `_rad_geometrie()`): trifft die Kugel etwas Steileres als 60° zur Federachse, gilt für dieses Rad: Boden mit einem Strahl, Stufe mit einem Fächer von Strahlen in der Radebene (Rad als Kreis, Berührpunkt + Normale an Fläche / Kante), zweiter Kontakt neben dem Boden mit derselben Raddrehzahl; der Reifen gibt nach (`WAND_K`), die Nabe hebt sich nur, wenn Stufe und Reibung sie tragen.
  - Kipp-Reserve (`_kippen()`): Winkel zwischen Schwerkraft-Richtung (minus Beschleunigung) durch den Schwerpunkt und jeder Kante der Stützfläche, kleinster Wert; Warnung unter `KIPP_WARNUNG` (10°).
  - Hinstellen (`place()`): Einfederung = Radlast / Federrate (`ruhe_einfederung()`), kein Sprung.
  - Lenkung «Auto»: Regler «Lenkwinkel» = Einschlag in der Achsmitte, R = Achsabstand / tan(Winkel) (`wende_radius()`), Räder nach Ackermann, inneres Rad bis `INNEN_MAX` (65°). Panzerlenkung treibt immer alle Räder (Knopf «Heck (2WD)» dort gesperrt, Hinweis, `info_fz()["antrieb"]` = wirksam, `antrieb_wahl` = gewählt).
- **Vereinfacht (ehrlich):** Räder ohne eigene Hubmasse (sie zählen zur Rumpfmasse), Federachse senkrecht im Rumpf (Schwinge nur Bild), Wippen des Movers ohne Masse (stellen sich ins Momenten-Gleichgewicht), kein Luftwiderstand, kein ABS, Motor ohne Drehzahl-Kennlinie (Moment- und Leistungsgrenze).
- **Neues Fahrzeug hinzufügen – 3 Schritte:**
  1. `roboter_labor.gd`: eine Zeile in `VARIANTEN_F` und in `MODELLE` (Kennung, Name); Bildchen in `roboter_symbole.gd` (Zweig `id in ["q4", "mover"]`).
  2. `roboter_fahrzeug_modell.gd`: Startwerte (`START_…`, `start_werte()`), Räder (`rad_zahl()`, `rad_namen()`, `_rad_x()`, Achsen in `build()`), Form (`rumpf_mass()`, `bodenfreiheit()`, `_mast_x()`), Antrieb (`angetrieben()`); alle Stellen mit `art == "mover"` durchgehen (17 Stellen – bei einem dritten Fahrzeug lohnt eine Tabelle je Art).
  3. Texte und Tests: `python3 werkzeuge/sim_texte.py` (neue Namen in 5 Sprachen eintragen, danach `--pruefen`), das Fahrzeug in `werkzeuge/roboter_fahrzeug_test.gd` (`for v in ["q4", "mover"]`) und `roboter_fahrzeug_hoehle_test.gd` aufnehmen, `python3 werkzeuge/landkarte.py`.
- **Grenzen, die die Physik setzt (gemessen 22.12.2026, 120 Schritte / s):** Hang Gras mit Schlupfregelung bis 30° zügig, 34° nur noch langsam, 38° nicht (Haftwert 0,75 → arctan = 36,9°); abgestellt hält es bis zur Haftgrenze (Fels ~42°, Gras ~37°, Schnee ~19°). Stufe 10 cm: aus dem Stand mit 30 % Gas (Quad 2,3 s, Mover 3,0 s). Stufe 20 cm (⅔ des Raddurchmessers): ab etwa 45–60 % Gas (Quad 1,8 s auch direkt an der Stufe; Mover braucht dafür 10 N·m je Motor = neuer Startwert, vorher 6); mit 30 % Gas (Kriechgang) bleibt bei beiden die letzte Achse an der Stufe stehen – Motoren am Momentlimit und Haftgrenze erreicht (eine 2D-Nachrechnung in der Seitenansicht mit denselben Formeln und die Messung stimmen überein). Heck (2WD) kommt nur über die 10-cm-Stufe und nur mit Schwung.
- **Tests:** `roboter_fahrzeug_test.gd` (~5 min) prüft u. a. Stand ruhig, Hinstellen ohne Sprung, drei Lenkarten, Wendekreis = Rechnung, Hang 20° / 42°, abgestellt am Hang 20 / 25 / 30° < 1 cm in 10 s, Freilauf rollt, Strom beim Halten, quer am Hang + Kipp-Reserve = Handrechnung, Schlamm / Fels, Stufen, 2WD / 4WD, Lite.

## NEU 3.118.1 (real-sim-verbunden, 22.12.2026): «verbunden» erst mit Kopf-Daten
- Zwei Linien (Besitzer 22.12.2026): MoveEye hat am Tunnel zwei Linien mit eigenem Code, benutzt aber nur eine. Karte «Verbindung»
  (`main.conn_use`): «MoveEye benutzt diesen Simulator» (grün, `tunnel.steuert()` = Kopf-Daten in 5 s) oder «verbunden, wartet – in MoveEye
  antippen» (orange, `tunnel.steht()`); gleich mit älterem MoveEye. Neue Antwort «NO BUSY» = Linie von einem anderen Computer belegt (`BESETZT`).
- Kopf-Problem 21.12.2026: zwei Simulator-Fenster am Laptop, beide sagten etwas Falsches. tunnel.gd steuert() (POST /state in den letzten
  KOPF_S = 5 s), anzeige() = Text der Karte «Verbindung» (state()["msg"], state()["ok"]), Symbol der Karte grün nur mit steuert().
  Antwort «NO OLD» von MoveEye ab 5.19.0 (180 _tun_instance_ok) = Text ALT statt «Code falsch». Test werkzeuge/tunnel_anzeige_test.gd.

## NEU 3.118.0 (wip-simapple, 21.12.2026): Stil «Klassisch / Apple» wie MoveEye (Teil 639zzzzzzzzzzzzzv)

- `scripts/ui_style.gd`: `static var apple`, Werte `AP` (iOS dunkel wie `html.mw-apple`), `farbe(k)`, `ap(c)` (Klassisch-Farbe -> gleiche Rolle in Apple), `to_apple()` / `to_classic()` (StyleBoxFlat, Klassisch-Werte als Meta «ui_cl», genau zurück), `apple_font()` (SystemFont SF Pro / Segoe UI / Inter …, Rückfall Godot-Schrift), `fill_theme()` (theme() füllt sich neu, Marke «ui_th»), `chevron()` (Pfeil › / ⌄ gezeichnet – Container setzen `rotation` zurück). box() / theme() / fold_card / sub_fold / segment / switch_tex (46 × 28 grün) / group_icon (graues Quadrat) / primary bauen im gewählten Stil; Klassisch unverändert.
- `scripts/stil_apple.gd`: `apply(root, stil)` färbt Offenes um (Theme-Neufüllung, theme_override_styles, -colors, ColorRect), solange Apple gilt auch neue Bedienelemente (`node_added`). `main.set_stil()` (ruft danach paint der Karten / Teile, Leiste, Kinder-Segment, Mehr).
- Wahl `ui_stil` (classic | apple, ab Werk classic) unter System › Grafik gleich nach `ui_theme`, auch in «Einfach» (SIMPLE_MORE), gespeichert (KEEP). Eigener Schalter pro PC: MoveEye schickt «mw-stil» (web_ui) nicht im Abgleich (639zb `ui_values`, ui_gemeinsam.json «sync») – Übernahme bräuchte ein MoveEye-Release. Test `werkzeuge/sim_stil_test.gd` (mit `--bilder DIR` unter xvfb Bilder).

## NEU 3.116.0 (real-sim-hoehle2, 21.12.2026): Höhle – Uhr und Blinki beim Steuern aus

- `leisten_haken` kennt neu «uhr» (erkunden_sachen.gd) und «blinki» (erkunden_begleiter.gd); hoehle_labor.gd blendet sie beim Roboter-Steuern aus. Test hoehle_labor_test.gd Punkt 13.

## NEU 3.115.0 (real-sim-hoehle, 21.12.2026): Geheime Höhle mit Roboter-Labor (Idee 48)

- `scripts/hoehle_labor.gd`, `scripts/hoehle_roboter.gd`, `shaders/hoehle_spur.gdshader`: Eingang Tal (x, z) = (−716, −988), ~2205 m, nur «Frei erkunden», nie Karte/Suche/Paket. Felsplatte klappt hoch (Stein drücken), Öffnung 3,0 × 2,6 m, Felsgang → Labor ohne Laden, Auswahl Modell (roboter_labor.gd `modell_liste()`) / Gangart / Losfahren, draussen Tempo 1–10× (ab Werk 10×, Füsse gleiten), zurück mit «wechsel» (H). Anzeigen beim Steuern über Haken-Liste `leisten_haken` (explore_person.gd). Test `werkzeuge/hoehle_labor_test.gd`.

## NEU 3.114.0 (real-sim-mover, 21.12.2026): Mover geländegängig

- `scripts/mover_fahrwerk.gd`: Fahrwerk «6 Räder mit Wippen» (Rocker-Bogie, Ballonreifen Ø 30 cm, Federbeine, Bodenfreiheit 20 cm, Räder folgen `ground_y`, Rumpf nickt/rollt); Raupen unverändert in `chassis_raupen`. Einstellung «Fahrwerk des Movers», ab Werk 6 Räder. Stange mit 6 Rädern mindestens 0,5 m (`mast_foot`). `_drive()` unverändert. `erkunden_camp.gd`: Mover zuerst ausblenden, dann Stange setzen. Test `werkzeuge/mover_fahrwerk_test.gd`.

## NEU 3.113.0 (real-sim-maggie, 20.12.2026): Maggie echter (nur Aussehen)

- `werkzeuge/maggie_fein.py` verfeinert `modelle/maggie_hund_glb.bin` (nach `maggie_modell.py`, Marke `asset.extras.maggie_fein`, zweiter Lauf abgewiesen): Muster als Maske im Vertex-Alpha (RGB = Braunton), neuer Schwanz (aufrecht, Sichel, weisse Spitze; Tail1–3 neu entlang), runde Pfoten (halbes Ellipsoid), eine Unterteilung mehr + Taubin; Augen/Nase unterteilt. ~14 400 statt ~3 650 Punkte, 1,1 MB.
- `shaders/maggie_fell.gdshader`: Uniform `kante` (0 = wie bisher, alle anderen Tiere), scharfer, leicht unruhiger Rand. Neu `maggie_glanz.gdshader` (Lichtpunkt Augen/Nase, next_pass), `maggie_fell_schale.gdshader` (3 Fell-Schalen ab «mittel», ohne Schatten, nicht im Wärmebild), `maggie_aus.gdshader`.
- `maggie_modell.gd`: `materialien()` / `fell_schalen()` (statisch), `RUECKEN` 2.3447. Verhalten unverändert.

## NEU 3.112.0 (real-sim3112, 20.12.2026): chiaki-ng mit richtigem Flathub-Namen

- Flathub-ID von chiaki-ng ist `io.github.streetpea.Chiaki4deck` (nicht `io.github.streetpea.chiaki-ng`): `hp_chiaki.sh`, `scripts/ps5_bruecke.gd` (CHIAKI_APP, CHIAKI_FLATPAK), LIESMICH, Tests. `hp_chiaki.sh` schreibt bei Fehler die letzten 5 Zeilen von flatpak ins Protokoll (Besitzer 20.12.2026).

## NEU 3.111.0 (wt-sim-gehaeuse, 20.12.2026): Kopfkamera ohne eigenes Gehäuse, HP richtet PS5-Brücke selbst ein

- Gehäuseteile auf eigener Render-Ebene (Gerät 1: 256, Gerät 2: 512); Kopfkamera Gerät 1 Maske 1|32|512, Gerät 2 1|256; alle anderen Kameras sehen beide Ebenen; Schatten bleiben. Test `werkzeuge/gehaeuse_ebene_test.gd`. Mast nicht auf der Ebene (kann senkrecht nach unten sichtbar sein).
- HP: `hp_update.sh` HP_FASSUNG 10: `ps5_uinput` (Regel streng geprüft, nur aus signiertem Paket), `chiaki_dienst` (`moveeye-chiaki.path/.service`, `beilagen_linux/hp_chiaki.sh`, Status `/run/moveeye-chiaki/status.json`); Karte: «chiaki-ng installieren / starten», «Controller-Recht».

## NEU 3.110.0 (wt-ps5-linux, 20.12.2026): PS5-Brücke unter Linux (HP)

- `beilagen/ps5_bruecke/ps5_bruecke.py`: Linux-Teile (X11 Fenster + mss, Wayland: XWayland, sonst Portal ScreenCast/PipeWire mit Token in `~/.config/motionwatch/`; Controller über `/dev/uinput` als PS4-Controller 054c:09cc; `pad: kein_uinput` ohne Recht). udev-Regel `60-moveeye-ps5-bruecke.rules`, im Linux-Paket oben als `ps5_bruecke.x86_64` + `ps5_bruecke_LIESMICH.md`. HP-Prüfung: `werkzeuge/ps5_bruecke_hp_check.py`.

## NEU 3.109.0 (wt-ps5, 20.12.2026): PS5-Brücke, Simulator-Teil

- Vertrag: `docs/PS5_Bruecke_Schnittstelle.md`. `scripts/ps5_bruecke.gd`: startet die Beilage `ps5_bruecke.exe` (gesucht neben der .exe,
  in `ps5_bruecke/` daneben, in `beilagen/ps5_bruecke/`; Entwicklung `ps5_bruecke.py` mit python3; Tests `MWSIM_PS5_BRUECKE`) mit
  `--port-bild 8772 --port-steuer 8771 --schluessel <16 hex, je Start neu, nur im Speicher> --breite --hoehe --fps --fenster`,
  automatisch, wenn MoveEye verbunden ist (`main.connected()`) UND «PS5-Brücke an»; stoppt bei Verbindung weg / Schalter aus /
  Ende (`POST /ende`, nach 2 s Prozess beenden; `release_ports()` und `_exit_tree` beenden sie auch). `/status` 1 × pro s,
  `/frame.jpg` mit den fps der Karte nur, solange MoveEye die Kopfkamera holt.
- world_reply «ps5» (`main.gd`, schnittstelle.json): `{an, bereit, port, k, fenster, fps}`, aus = `{"an": false}`; Zuschauer-MoveEye
  (`net.gd`) und Gerät 2 (`device.gd`) bekommen nur `{"an": false}`. In `_meta.world_reply`, bis MoveEye «ps5» in `SimLink.tick` /
  `simvals_take` liest (dann darf es dort raus).
- «Bild von der PS5»: `net.gd` liefert für `/cam/0/` (Snapshot und MJPEG) das Brückenbild, solange es frisch ist (< 3 s);
  `main._wanted_fps(0)` rendert die 3D-Kopfkamera dann nicht mehr für MoveEye (lokale Zwecke wie Kopf steuern bleiben).
- Karte «PS5-Brücke» (Symbol «pad», vor «Tasten»): An / Aus (ab Werk aus), Bild von der PS5 (an), Auflösung (1280 × 720),
  fps (10), Fenstertitel («chiaki»), Zustand. `user://ps5_bruecke.json` (ohne Schlüssel). Test: `werkzeuge/ps5_bruecke_test.gd`.

## NEU 3.108.0 (sim-v7-geraet, 19.12.2026): Gerät in der Szene = Gehäuse v7 Beta-2 (Besitzer 21:35 / 21:38, Ergänzung 21:39 / 21:40)

- `gehaeuse.gd`: `build()` lädt v7 (fein `gehaeuse_v7_beta.glb`, grob `gehaeuse_v7_lite.glb`, Daten `geraet_v7.json` von
  `werkzeuge/gehaeuse_v7_beta.py --geraet`); Teile um «verschiebung» verschoben (Kippachse Lager / Stift / Rohr = `main.head_pitch`),
  Gruppen base / pan / tilt wie `werkstatt_kopf.gd`. Sichtweiten wie v5 (LOD_M 6 m, FAR_M 150 m; Lite nur grob). Nicht am Gerät:
  Transporthaube 34 + Stopfen 35, Halter 18 / 37. v5.2 / v5.3 am Gerät nicht mehr (`load_parts`, `place_parts`, `show_variant`,
  `lamp_pivot` … bleiben für Werkstatt 5.4 und Tests).
- Lage aus dem Modell: `cam_off(0 | 2)` (Kopfkamera / Wärmebild in `main.gd` und `device.gd`), `wide_case()` (Weitwinkel im Fenster
  der Stirnwand, 12° nach unten, IR-Modul daneben; `weitwinkel.gd`), Lichter in den Linsen am Lampenhalter (am Kopf, kippen mit),
  Status-LED auf dem Diffusor 14, Mast endet unter den Füssen (`kippachse_ueber_boden_m`). Ohne Gehäuse wie bisher.
- Regenhaube 42 + U-Teil 45 + Gummiband: `set_regen()`, Werkstatt-Schalter «Regenhaube am Gerät in der Szene (v7)», `/control`
  `{"action": "werkstatt", "do": "regenhaube", "on": …}`, gespeichert in `user://gehaeuse.json` («regen»), ab Werk aus.
- `servo_typ.gd`: mit v7 am Gerät ist FT90M (280°, ±140°) der Standard fürs Schwenken, solange keine eigene Wahl gespeichert ist
  («pan_gewaehlt»); MoveEye verbunden = dessen Servo. Wirkt auch auf die Kopf-Schieber in «Bauen» (Servo des Simulators).
- Tests: `werkzeuge/geraet_v7_test.gd` (neu), `werkzeuge/geraet_test.gd` auf v7 umgestellt.

## NEU 3.107.1 (real-v7-vorschau, 16.12.2026): v7-Vorschau feiner (Besitzer 16.12.2026 10:15: 1,2 mm)

- `werkzeuge/gehaeuse_v7_beta.py`: Zellgrösse fürs Vereinfachen der v7-eigenen Teile im Modell überall 1,2 mm (vorher bis 3,2 mm: grösser als die
  halbe Wandstärke = zerknitterte Dreiecke). `gehaeuse_v7_beta.glb` 4,58 → 6,26 MB, 166 431 → 275 635 Dreiecke; Release `geh7-beta-3` (ZIP gleich).
  Die aus v6 kopierten Teile und `gehaeuse_v6_beta.glb` bleiben; die Anzeige nimmt weiter die Normalen aus dem Modell (weich, Kante ab 40°).

## NEU 3.107.0 (real-karten-sim, 16.12.2026): offene Karte hebt sich ab (wie MoveEye 5.0.0, Besitzer «Variante A + C»)

- `ui_style.gd` `fold_card` (Karten mit Symbol): offen = Rahmen 2 px `ACC`, Titel und ▾ `ACC`, die Zeilen auf `FIELD` (gezeichnet von `body.draw`,
  8 px vom Rahmen, Rundung 10, 3 px Strich links `ACC`); der Kopf bleibt an seinem Platz (`KO_IN`, `KO_PAD`). Zu = wie 3.106.0. Der grüne / orange
  Pfeil («Funktion an») gilt nur zu; offen ist ▾ blau (das Symbol zeigt den Zustand weiter).
- Fehler: `main.set_simple()` malt jetzt den Knopf «Einfach | Experte» (`leiste.paint`) – vorher blieb er bei einem Wechsel von aussen
  (Bedienermodus `abgleich.gd`, `/control`, Tests) auf der alten Wahl.
- Menüstruktur unverändert, nichts entfernt, keine neuen Texte. Test: `werkzeuge/sim_einst_karten_test.gd` (Szene offen / wieder zu, Knopf Einfach / Experte).

## NEU 3.106.0 (real-sim-einst-karten, 16.12.2026): Karten des Bedienfelds wie die Einstellungs-Karten von MoveEye 4.97.1

- `ui_style.gd` `fold_card` mit Symbol = Karte (Rahmen PANEL2 / LINE, Rundung 14, Titel fett 15 px über `card_font()`, graue Zeile `set_card_sub`,
  Linie unter dem Kopf nur offen); ohne Symbol (Kiosk, Labor) wie bisher. `main_menues.gd` `_card_subs()` füllt die graue Zeile nach
  Einfach / Experte (erste drei sichtbare Einträge, «…»); Abstand der Karten 4 statt 10. `main_status.gd`: Titel «Verbindung · …» wie geschrieben.
- Menüstruktur, Gruppen und Reihenfolge unverändert, nichts entfernt, keine neuen Texte. Test: `werkzeuge/sim_einst_karten_test.gd`
  (mit `KARTEN_BILD=<ordner>` unter Xvfb: zu.png, offen.png, einfach.png).

## NEU 3.105.1 (real-sim-31051, 15.12.2026): «Bauen» zuoberst in «Mehr»

- Nur Nummer, «NEU IN» und diese Übergabe: die neue Reihenfolge (`ui_gemeinsam.json` «more_order»: build, help, …; `build` order 5) und die
  Zeile `werkstatt` zuoberst in `scripts/mehr.gd` kamen schon mit MoveEye 4.98.0 (Commit de79a17f; Selbsttest 639zb prüft mehr.gd).

## NEU 3.105.0 (real-lange-seiten-klappen, 15.12.2026): Werkstatt – Reiter umbrechen statt seitlich scrollen

- `werkstatt.gd`: die Reiterzeile ist ein `HFlowContainer` (vorher `ScrollContainer` + `HBoxContainer`) – wie MoveEye 4.96.0 (639w `.tabs` ab
  Tablet-Breite `flex-wrap`, Besitzer 15.12.2026 12:46). Die Knöpfe heissen weiter `_w["tab_<id>"]`.
- `werkstatt_v6.gd build_sel`: «Auswahl» ist eine Klappe (`WK.fold(box, "v6-ms", …, false)`, wie MoveEye 639wd `wk-v6-ms`); `_ui["sel_box"]` bleibt sichtbar. `werkstatt_kopf.gd build_ui`: «Kopf bewegen» ebenso (`WK.fold(box, "v6-kopf", …)`, MoveEye `wk-v6-kopf`).

## NEU 3.104.0 (real-v7-beta2, 15.12.2026): Gehäuse v7 Beta-2 – Regenhaube 42 + U-Teil 45, Knopf «Regenhaube»

- Daten / Modell / ZIP: `inhalte/gehaeuse/v7_beta.json` (Teile 42 / 45, Platten K / L, Einkauf Schrauben 3 × 10 + Gummiband, 2 Montage-Schritte,
  5 Punkte Nachmessen), `gehaeuse_v7_beta.glb` mit den Teilen `regenhaube`, `u_teil`, `gummiband` (`werkzeuge/gehaeuse_v7_beta.py --modell`),
  Release `geh7-beta-2` (Form: `hardware/gehaeuse/Quellcode/beta7/beta7_haube.py`, Besitzer 15.12.2026 08:41, nicht geändert).
- `werkstatt_v6.gd`: `TG["regen"]`, `HAUBEN = ["haube", "regen"]` (höchstens eine aufs Mal), Knopf `tg_regen` nur sichtbar, wenn das Modell
  der Linie `regenhaube` hat (also nur v7); `UMSCHALT` + `werkstatt_kopf.gd FEST_TEILE` kennen die drei Teile. Wie MoveEye (639wd TG6 «regen»).
  Tests: `werkstatt_v7_test.gd`, `werkstatt_haube_test.gd`, `werkstatt_kopf_test.gd`, `werkstatt_klebehalter_test.gd`.

## NEU 3.103.0 (real-werkstatt-klappen, 15.12.2026): Werkstatt «Bauen» – Bereiche einklappbar wie MoveEye 4.92.0 (639wa)

- `werkstatt_klappen.gd`: `fold(parent, id, titel, offen)` = `UI.sub_fold` mit gemerktem Zustand (`user://werkstatt_klappen.json`, gleiche ids wie
  MoveEye: g6-warn, g6-einzel, g6-platten, g6-buy-<gruppe>, g6-buy-optional, wu-nr-<gruppe>, wp-box, g-wire), `erster_satz()`.
- Benutzt in `werkstatt_v6.gd` (`_warn` Hinweis: erster Satz + «Vor dem Druck nachmessen (N)», Einkauf-Gruppen, Drucken), `werkstatt_unterlagen.gd`
  (Spezialteile-Gruppen, «Platte zusammenstellen» ganz), `werkstatt.gd` (Verkabeln: Verbindungen). Montage bleibt (der Sim zeigt ohnehin einen
  Schritt aufs Mal). Test: `werkzeuge/werkstatt_klappen_test.gd`.

## NEU 3.99.0 (real-spezialteile, 13.12.2026): Spezialteile + «Platte zusammenstellen» wie MoveEye 4.86.0 (639we / 639wf)

- `werkstatt_unterlagen.gd`: `nachruesten(pv)` zeigt «🔧 Spezialteile (provisorisch)» (bau.json «nachruesten», Gehäuse 6.3.6: Taster, Kopf +
  Seitendeckel SG90, Dreh-Adapter, K1–K4 aus dem v6-ZIP), Vermerk «entfällt mit der Gehäuse-Beta», Platte «Zusatzteile» (`save_stl`).
  `platte(pv)`: gleiche Liste wie MoveEye `wp_teile()` (`teile()`, Ids `v6:NN` / `sp:id`), `pick`, `auswahl`, `an_druckstudio()` (Teileliste
  mit STL base64 an `http://127.0.0.1:5180/api/auftrag`, Knopf nur aktiv nach `/api/info`; Meta `ds_url` für Tests), `ueber_moveeye()`
  (öffnet `/build/platte?t=…` der verbundenen MoveEye). **Unterschied zu MoveEye:** der Simulator verteilt selbst nicht (kein 3MF-Bau in
  GDScript) – DruckStudio oder MoveEye machen die Platte. Dokumente mit `bb` je Sprache (fr / it / rm / en).
- Daten: `inhalte/gehaeuse/unterlagen.json` + `nachruesten_*` (STL, 3MF, JPG) aus `werkzeuge/werkstatt_unterlagen.py`; Test
  `werkzeuge/werkstatt_unterlagen_test.gd`.

## NEU 3.98.0 (real-werkstatt-unterlagen, 13.12.2026): Unterlagen in «Bauen» wie MoveEye 4.85.0 (Teil 639we)

- `werkstatt_unterlagen.gd` (neu, `werkstatt.gd` → `wu`): `buttons(pv, tab)` – Verkabeln oben «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan»,
  darunter der Kasten «Offen» (offene Punkte aus `unterlagen.json`); Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt
  Speicherkarte». `open(id)` = Fenster über «Bauen» (Symbol + Titel, ✕), Bild mit Zoom / Verschieben (`zoom`, `move`, `fit`, `start`;
  gleiche Regeln wie MoveEye), Dokument als BBCode im RichTextLabel (nur Deutsch, Hinweis in den anderen Sprachen); Esc schliesst zuerst
  die Ansicht. `/control` werkstatt `{do: unterlagen, id}`; `info().unterlagen`.
- Daten: `inhalte/gehaeuse/unterlagen.json` + `unterlagen_pinout.jpg` / `unterlagen_strom.jpg` (importer «keep», roh gelesen), erzeugt von
  `werkzeuge/werkstatt_unterlagen.py` (auch bei jedem Bau von MoveEye, `bauen.py`) aus `hardware/gehaeuse/Dokumente/Verkabelung`, `docs/`
  und `bau.json` – dieselben Daten wie MoveEye 639ve. Test: `werkzeuge/werkstatt_unterlagen_test.gd`.
- Drucken: `nachruesten(pv)` – «🔧 Nachrüsten (provisorisch)» am Ende (mit v6 und 5.4; Texte aus `werkstatt_daten.gd` BAU «nachruesten»,
  Gehäuse 6.3.5), `save_stl(name)` nach `user://MoveEye_Druck/` (Dateien `inhalte/gehaeuse/nachruesten_*.stl`), Vorschau / Skizze in der
  gleichen Ansicht. `werkstatt_daten.gd` ist mit Gehäuse 6.3.5 neu erzeugt (bringt auch die Bau-Infos von 6.3.2 / 6.3.3 mit: Zusatztasten, «unklar»).

## NEU 3.97.1 (11.12.2026): Gruppe «Kopfteile» / «Head parts» wie MoveEye 4.70.1 (werkstatt_v6.gd GRUPPEN, texte.json)

## NEU 3.97.0 (real-werkstatt-mehrfach, 10.12.2026): mehrere Teile auswählen in der Werkstatt v6

- `werkstatt_v6.gd`: `msel` (Auswahl, Reihenfolge), `nur_sel`, `toggle(id, keep)` (Antippen / Häkchen: dazu / weg; `keep` = zweites
  Tippen des Doppeltipps), `add(id)` (Liste / pick: dazu, leer = leeren), `clear_sel()`, `set_nur()`, `set_group()`, `gruppen()`
  (nur aus `gehaeuse_v6_beta_modell.json`: kleb_*, gruppe base / pan / tilt, druck; `UMSCHALT` nicht in den grossen Gruppen –
  gleiche Regeln wie MoveEye `geh6_gruppen`), `frame_sel()`, `build_sel()` (Block «Auswahl» unter «Haube · Halterung»),
  `info()` mit `msel`, `nur`, `blue`, `framed`, `gruppen`. `werkstatt.gd`: `_tap` / «click» = `v6.toggle`, `select` = `v6.add`,
  Befehle `toggle`, `sel_clear`, `sel_only`, `sel_group`; «Ansicht zurücksetzen» rahmt bei «Nur Auswahl» die Auswahl.
  Test: `werkzeuge/werkstatt_mehrfach_test.gd`. Gleich wie MoveEye 639wd (`#v6-ms`, `B.ms6`).
- Daten (Gehäuse 6.3.1, Besitzer «Vor Schritt 3 einsortieren»): in `v6_beta.json` ist «Klebehalter einkleben» jetzt Schritt 3 (vor
  X1206 + Pi), die folgenden Schritte rücken eins weiter (Haube 19, Halter hinten 20); `werkstatt_daten.gd` mit Gehäuse 6.3.1.

## NEU 3.96.0 (real-klebehalter, 10.12.2026): Klebehalter K1–K4 (Teile 38–41) im Werkstatt-Modell

- Nur Daten / Modell, kein Code: `gehaeuse_v6_beta.glb` mit `kleb_mic`, `kleb_usb`, `kleb_pca`, `kleb_pam` (Gruppe des Unterteils,
  innen, Druckteile = ohne Knopf sichtbar wie 20 / 21; `werkzeuge/gehaeuse_v6_beta.py --klebehalter`, Quelle
  `hardware/gehaeuse/Quellcode/v6/klebehalter6.py`), `v6_beta.json` Teile 38–41, Platte K, Schritt 20, Einkauf, Pin `geh6-beta-7`.
  Gleich wie MoveEye 4.67.0 (639vd). Test: `werkzeuge/werkstatt_klebehalter_test.gd`.

## NEU 3.95.0 (real-haube-v6, 09.12.2026): Transport-Haube v6 + Knöpfe «Haube» / «Halterung» in der Werkstatt

- `werkstatt_v6.gd`: `TG` / `tg` (beide aus beim Öffnen, `build_ui`), `build_toggles()` (von `werkstatt.gd` unter «Ansicht» nach
  «Innenleben zeigen» aufgerufen, nur bei v6 sichtbar), `set_toggle()`, `info()["tg"]`. Haube + Stopfen (34, 35) und Halter (18)
  nur mit ihrem Knopf sichtbar – oder im Montage-Schritt / als gewähltes Teil. Der Knopf «Halterung» zeigt den Halter «hinten»
  (37, Standard); den seitlichen (18) gibt es nur gewählt oder im Schritt (`TG["seitlich"]`, ohne Knopf). Gleich wie MoveEye 639wd (`#v6-tg`, `TG6`).
- Modell: `gehaeuse_v6_beta.glb` mit Haube, Stopfen und Halter hinten (`werkzeuge/gehaeuse_v6_beta.py --haube`), Daten `v6_beta.json`
  (Teile 34–37, Platten H / I / J, Schritte 18 / 19, `halter_varianten`, Pin `geh6-beta-6`). Test: `werkzeuge/werkstatt_haube_test.gd`.

## NEU (Branch sim-kamerabild, Nummer setzt der Integrator): Tropfen auf der Linse unscharf, «Linse verschmutzt» an MoveEye

- Ursache der dunkelgrünen Scheiben im Kamerabild (3.67.0): Tropfen von linse.gd fast deckend, scharf, dunkler Rand, gebrochenes
  Bild der Wiese. Jetzt (nur Normal / Hoch, `wetter.soft_drops_ok()`; Lite, Prüfstand, `--quality`, Testlauf wie vorher):
  `linse.gdshader soft_drops` = weich gezeichnet, wenig verschoben, milchig, Deckung ~55 %, weicher Rand; `linse.gd soft` =
  weicheres Profil, Fleck 1,35 × Tropfen, Tropfen setzen mit 35 % an.
- `wetter.lens_hint()` (Kopfkamera: > 4 % bedeckt oder Beschlag > 0,45) -> Statuszeile «Linse verschmutzt (…) – «Linse putzen»».
- Schnittstelle: world_reply `lens` = `wetter.lens_reply()` {head / wide {cover, fog, drops}, dirty} (null: Physik aus; optional,
  kein SIM_MIN / MW_MIN); MoveEye 558l / 639zl zeigt Chip und Live-Zeile mit Knopf «Linse putzen» (control `wetter` do wipe).
- Brauner Boden: reine NoIR-Abbildung (mit «NoIR-Farben» 0 ist die Wiese grün wie in der freien Ansicht) – unverändert.
- Werkzeug: `werkzeuge/kamerabild_bilder.gd` (freie Ansicht / Kopf / Weitwinkel / Wärmebild, `--noir`, `--splash`).

## NEU (Branch sim-fassaden, Nummer setzt der Integrator): verschiedene Fassaden und Dachfarben der swisstopo-Häuser

- Nur Normal / Hoch (`fassaden.gd` `enabled()`: nicht Lite, kein Testlauf, kein Prüfstand). Lite und Prüfstand unverändert
  (gleiche Netze, `b3d.gdshader`); keine Ziehung aus einem RandomNumberGenerator, Samen = LV95-Lage des Hauses (`hf()`).
- `fassaden.gd`: Art pro Haus aus OSM-Tags (building, building:levels, roof:shape, building:colour, roof:colour, start_date) oder
  aus Grösse / Höhe / Dach / Nachbarn (Haus, Wohnblock, Bauernhaus, Chalet, Scheune, Geschäft, Industrie, Garage, Kirche);
  Fassadenfarbe (Weiss, Crème, Ocker, Hellgrau, Pastell; Holz), Geschosshöhe, Fensterläden (grün / rot / braun / grau / keine);
  Dachfarbe aus SWISSIMAGE im Grundriss (Median, ohne Schatten / Blendung / Bäume, zur nächsten echten Dachfarbe gezogen),
  sonst Palette. `wall_planes()`: Anfang und Länge jeder ebenen Wand (Fenster mittig in Spalten).
- `b3d._finish`: pro Ecke COLOR (Fassade, a = Art) + CUSTOM0 (u0, Wandlänge, Boden, Traufe) + CUSTOM1 (Geschoss, Läden,
  Samen Haus, Samen Wand); Dächer COLOR (Dachfarbe, a = flach). Shader `b3d_fassade.gdshader` (Fenster nach Geschossen,
  Läden, Sockel, Haustür, Garagentore, Schaufenster, Balkone, Chalet-Holz, Scheunenbretter, Wellblech) und `b3d_dach.gdshader`
  (Ziegelreihen / Kies). Wärmezwillinge und Hindernisse unverändert. Luftbild wird jetzt vor den 3D-Gebäuden gesetzt.
- Seon ohne OSM (Overpass war aus): 117 Häuser, 44 Wohnblöcke, 24 Bauernhäuser, 3 Scheunen, 2 Chalets, 2 Garagen;
  Dachfarbe aus dem Luftbild 130, Palette 62 (Häuser ausserhalb des nahen Luftbilds).

## NEU in 3.90.0 (MoveEye 4.34.0): Werkstatt – Teil allein zeigen, v6-Modell mit Pan-Servo (geh6-beta-3)

- mw-werkstatt-solo @ 5cd2f150: werkstatt.gd `_tap` / `solo` (Doppeltipp, «Alle Teile»), werkstatt_v6.gd `set_solo` / `frame`,
  werkstatt_einzel.gd; gehaeuse_v6_beta.glb neu (2567308 B, Pan-Servo, Hörner, Kugeln, Lager 61800, Stift), Pin geh6-beta-3 in
  v6_beta.json; Tests werkstatt_solo_test.gd / .py. Offen: Montage v6 sagt nicht, wie der Pan-Servo in den Deckel kommt.

## NEU in 3.89.0 (MoveEye 4.33.0): drei Wünsche, Gehäuse-Modelle 5.4.1

- sim-drei-wuensche @ 2e815ab8 (CI 46937764095 grün): neue Szene → Ansicht in die Mitte hinter MoveEye (main.gd), Start mit allen
  Menüs zu (main_menues.gd, «Meine Ansicht» = eigener Stand), K6 verstecktes Tal ohne Nebel (kit_k6*.gd); Tests
  sim_drei_wuensche_test.gd, k6_welt_test.gd, kit_k6_test.gd; legende_test.gd wartet auf den Zustand statt fest 0,3 s.
- gehaeuse_bauen.py --sim zu Gehäuse 5.4.1: die glb bleiben Byte für Byte gleich, nur modelle.json / gehaeuse_transport.json
  (Nummer, quelle_sha256); werkstatt_daten.gd + texte.json (RGB-Lade-LED) waren seit MoveEye 4.33.0 schon im Repository.

## NEU in 3.88.0 (MoveEye 4.32.1): Werkstatt «Bauen» mit Gehäuse v6 Beta (ungetestet) neben 5.4, Story-Datum der Grossvater-Kapitel

- mw-werkstatt-v6-beta @ 004a9db3 (seit MoveEye 4.32.0/4.32.1 auf main): werkstatt.gd Wahl 5.4 / v6 Beta, werkstatt_v6.gd (Modell
  gehaeuse_v6_beta.glb Runde 9, Teile, Einkauf, Drucken, Montage, Download des Beta-ZIP aus dem Release geh6-beta-2 nur mit Grösse +
  SHA-256 aus v6_beta.json); Werkzeug werkzeuge/gehaeuse_v6_beta.py, Tests werkstatt_v6_test.gd / .py. Gehäuse-Spur bleibt 5.4.0.
- sim-story-sonne @ d02096f9 (CI 46874612263 grün): main.gd `story_datum` / `set_story_datum()` (kit_abenteuer.gd setzt pro Kapitel
  einen festen Tag: Sonne, Mond, Himmel), `MWSIM_HEUTE=MM-TT` nur für Tests; kit_k5 Sonnenaufgang sofort hell; kit_k5_test.gd prüft
  Dezember. ci.yml: Godot-Tests mit Zeitbudget pro Versuch (rot statt «cancelled»), FEHL-Zeilen als ::error::.

## NEU in 3.87.1 (MoveEye 4.31.0): Grünstich IR / Wärmebild nach den Rissen (K6) behoben, «Normale Sicht», Sprung ins Tal

- sim-k6-gruen @ 5114b5e0 (CI 46517686651 grün): kit_abenteuer sicht_normal() bei Szenenstart (ausser «sicht_bleibt»),
  Szenen-Sprung und Checkpoint, Taste N; kit_hud Knopf «Normale Sicht»; kit_k6 Zeile unter «Wechseln»;
  devtool_kapitel «Zum versteckten Tal» (/control dev k6_tal); Test werkzeuge/kit_sicht_test.gd.

## NEU in 3.87.0 (MoveEye 4.30.0): Grossvater Kapitel 6 «Das versteckte Tal», Story-Figuren wieder richtig

- sim-k6-spiel @ e9eeb7d0 (CI 46412510012 grün; enthält sim-k6-welt @ 786bfebc). Der Entwurf sim-k6-welt-schoen ist NICHT dabei.
- Integrator: actor.gd – Story-Figuren (npc_look «schoen») bekommen nicht mehr den Zufalls-Stil eines Passanten (menschen_stil.gd);
  Geschlecht, Frisur («haar», Zopf → lang: das Menschen-Paket hat keinen Zopf) und Haarfarbe aus kit_abenteuer.STORY_LOOK; Test story_figuren_test.gd.
  Lias Haarfarbe (rotbraun) hat der Integrator gewählt – bitte prüfen. Kapitel-Chip «6» auf der Homepage kommt mit MoveEye 4.31.0.

## NEU in 3.86.0 (MoveEye 4.29.0): PS5-Belegung, schöne Figur immer, Menschen-Paket im Download, Bergkristall-Seitenversatz

- sim-ps5-belegung @ 37f6e442: PS5-Standard, Profil «Klassisch (bisher)», PS-Symbole, Controller-Legende (legende.gd).
- sim-figur-immer @ 35f78e0d: MakeHuman-Figur in jeder Grafikstufe, figur_pflicht.gd lädt das Paket nach.
- sim-bergkristall-gameplay @ 3e5b613e: Figur seitlich versetzt neben Maggie (maggie_spiel.gd).
- Integrator: werkzeuge/menschen_ins_paket.sh legt simulator3d/pakete/menschen_v1.zip als figuren/menschen_v1.zip in die Pakete Windows und Linux (Prüfung gegen MPACK_SIZE / MPACK_SHA), Test werkzeuge/menschen_paket_test.py; maggie_story.gd: Legende-Ort (PS5) + laufender Hilfetext (Bergkristall) zusammen.

## NEU in 3.85.0 (MoveEye 4.28.0): Grossvater Kapitel 5 «Das Versprechen» und Finale «Sonnenaufgang», Hospiz und Bergkristall wie das erste Spiel, kein Flackern beim Erkunden

- sim-k5 @ 37523551: Kapitel 5 und Finale, Abzeichen «Sturmfest» und «Das Versprechen». Kapitel-Chip «5» auf der Homepage kommt mit dem nächsten MoveEye-Release (HP_GV_KAPITEL, Teil 639zzzh).
- sim-hospiz-gameplay @ 93ee1619 (CI 46289355850 grün): Hospiz wie das Grossvater-Spiel, Maggie ohne Alarm, Wechsel erst in der Nähe (MAGGIE_NAH 25 m, kit_abenteuer.gd).
- sim-bergkristall-gameplay @ 3e9cde21 (CI 46286405830 grün; der neuere Stand mit Seitenversatz kommt später): Figur ⇄ Maggie, schlanker Bildschirm, Hilfe in Stufen.
- sim-flackern @ da9b0753 (CI 46281653510 grün): kein Flackern beim Frei erkunden, Menüs der Leiste schliessen beim Verlassen, Mini-Fenster mit «Vergrössern», Grösse und Ort kommen zurück.

## NEU in 3.84.0 (MoveEye 4.28.0): Kapitel 4 mehr Hilfe im Nebel, Erkunden frei belegbar, Maggie in den Kapiteln steuern

- sim-k4-nebel @ d47b94f2 (CI 46260004979 grün): Wegzeichen, Hilfe-Stufen (Blinki, Maggie, Licht), Zurückholen, Stahlseil; Test kit_k4_nebel_test.gd.
- sim-erkunden-tasten @ 020916ad: «Belegung …» beim Erkunden, Hund beisst an mehr Dingen fest, Maggie in den Kapiteln steuern (kit_abenteuer.maggie_gesteuert).
- Integrator: kit_k4.gd `_maggie_hilfe_tick` bewegt Maggie nicht, solange der Spieler sie steuert (sonst zögen Nebel-Hilfe und Spieler an ihr).

## NEU in 3.83.0 (MoveEye 4.28.0): Knopf-Symbole im Roboter-Labor, Grossvater als eigene Web-Seite, Hund steuern

- sim-labor-symbole @ 3217828b: roboter_symbole.gd, Welt → Ansicht «Text / Symbol + Text / Nur Symbol» (gespeichert).
- sim-spiel-web @ 068508b6: Paket grossvater-web.zip (sim_web_paket.py, Workflow «Sim-Pakete»), signiert als sim.anhang.grossvater; MoveEye Teil 300 / 639zzzh: Grossvater/ auf dem Webspace, Kachel-Links.
- sim-hund @ 8a4bb6b4: Hund steuern beim freien Erkunden (Taste H), Gangarten, Sprünge, Tricks, Apportieren, G = festbeissen.

## NEU in 3.82.0 (MoveEye 4.27.0): Klettern und Hüpfen, Roboter-Labor als eigene Web-Seite, Feedback aus dem Labor

- sim-klettern-huepfen @ 19f209d2: Hand-/Fuss-IK (anim_mensch.gd, figur_paket.gd), Leiter, Hochziehen, Trittsteine (kit_figur.gd); Test figur_ik_test.gd.
- sim-labor-web @ 1384f7ae: Vorlage «Roboter-Labor Web» (labor.tscn / labor_web.gd), Paket roboter-web.zip (sim_web_paket.py, Workflow «Sim-Pakete»), MoveEye Teil 300 / 639zzzh: Roboter/ auf dem Webspace.
- sim-labor-feedback @ 21762b3d: Knopf «Feedback» (roboter_feedback.gd), MoveEye Teil 639zzzzw_labor_feedback (nur Host, nur eigene Herkunft, Bremse pro Besucher, Netzsperre nur für die Feedback-Threads).

## NEU in 3.81.0 (MoveEye 4.25.0): Roboter-Labor neu – Menü, Steuerung, Gang-KI mit Lernen, neue Modelle, matte Figuren

- sim-labor-menue @ f80fb599 (CI 46181821438 grün): fünf Reiter mit Gruppen und Suche, Modellwahl mit Bildern, freie Belegung (Tastatur / Controller / virtueller Stick), Körper verschieben an Ort, Gangart «KI» mit Geländeerkennung und Lernen (roboter_ki_gang.gd, roboter_ki_lernen.gd), neue Prüfstrecken, Segment-Roboter mit 3 / 2 Segmenten, Vier- und Sechsbeiner, matte Figuren mit Kontaktschatten.

## NEU in 3.80.2 (MoveEye 4.24.0): Ring öffnen im Roboter-Labor

- sim-ring-oeffnen @ d5aab687: Knopf «Ring öffnen (gerade)», bei geschlossenem Ring öffnen alle Haltungen ausser «Ring» zuerst den Riegel (roboter_bewegung.gd, roboter_labor.gd); Test roboter_ring_oeffnen_test.gd.

## NEU in 3.80.1 (MoveEye 4.23.0): iPad-WebGL-Speicher, Roboter-Labor-Ansicht

- sim-ipad-webgl @ fcf8e67 (CI 45241221144 grün): Web-Paket mit Speicher-Grenze (werkzeuge/sim_web_speicher.py in sim_web_paket.py), web.gd / main_start.gd, project.godot msaa_3d.web=0, Spar-Modus-Hinweis; Test sim_web_speicher_test.py.
- sim-roboter-ansicht @ aae2a63 (CI 45241524153 grün): Kamera / Info / Bedienfeld ausblendbar, schmale Bildschirme, Touch-Hinweise.

## NEU in 3.80.0 (MoveEye 4.23.0): Roboter-Labor 6 / 4 Segmente, «Rund rollen», Start direkt ins Labor

- sim-roboter-4 @ a4574f9 (CI 45072790302 grün): 6 und 4 Segmente, Reiter «Rund rollen» (vier Methoden, Messung, Vergleich), Spurbreite, roboter4_test.gd.
- roboter-link @ 2364b2a: ?roboter=1|4|6 / --roboter=<Variante> (web.gd, roboter_start.gd); MoveEye 4.23.0 Kachel «🤖 Roboter-Labor».
- ci-wackler @ 1a9dba9: inhalte.gd beendet sauber (curl als Prozess, Faden mit wait_to_finish), Erkunden-Tests in Bildzeit.

## NEU in 3.79.0 (MoveEye 4.22.0): Roboter-Labor, Aussichtspunkte von Hand gesetzt

- sim-roboter-labor @ 32e4ca0 (CI 45055571891 grün): Roboter-Labor Stufen 1–4 (Mehr → Roboter, nur PC), roboter_test (~13 min).
- sim-aussicht-kamera @ d41f021 (CI 45055540789 grün): VISIT_CAM für vp_gletscher / vp_pass (bergtal_aussicht.gd).
- Nicht dabei: sim-aussicht-verschieben (aufgegeben).

## NEU in 3.78.0 (MoveEye 4.21.0): Grossvater Kapitel 4, Kapitelwahl, Haltungen im Abenteuer

- sim-grossvater-k4 @ 968499c (CI 45032754170 grün): Kapitel 4 «Nebel im Couloir» (Fixes), Kapitelkette und Kapitelwahl (KAPITEL_FERTIG [1,2,3,4]; ?grossvater=1&kapitel=N; --grossvater-kapitel=N; Steuerbefehl kit grossvater kapitel), Haltungen aus Erkunden im Abenteuer (figur_haltung.gd), Tests kit_kette_test.gd + kit_haltung_test.gd.
- sim-frei-erkunden @ 18c9fa8: Schnelllauf waagrecht pro Bild begrenzt (nie schneller als gewählt), Test misst mit den Bildzeiten der Engine.
- sim-camp @ 84bf08f: Camp aufstellen (Zelt, Tarp, Feuer, MoveEye auf dem Mini-Stativ, Nacht spulen), ruhiger Bildschirm beim Erkunden, Test erkunden_camp_test.gd.
- sim-aussicht-sprung @ 509f2bf: freier Blick an den Aussichtspunkten, Waldboden mit Struktur.
- MoveEye 4.21.0 zeigt auf der Startseite die Kapitel-Knöpfe 1–4 ab dieser Version (HP_GV_KAPITEL).

## NEU in 3.77.0 (MoveEye 4.21.0): Wildruhezonen im Bergtal, Sprung zur schönsten Aussicht

- wildcamp-karte @ 5c5f18d (CI 45018484609 grün): bergtal.gd erfundene Wildruhezonen (Übersichtskarte, Warnung «Hier übernachten»), bergkarte.gd / export.gd -> vektor.json t = «wrz» (Bergtal-Paket bergkarte-2).
- sim-aussicht-sprung @ 6a034a1: Entwickler-Knopf «Zur schönsten Aussicht springen» (vp_kanzel, wechselt ins Bergtal).
- Dabei: hp_update.sh HP_FASSUNG 9 und Beilagen aus ci-tempo.

## NEU in 3.76.0 (MoveEye 4.20.0): Grossvater Kapitel 3, Frei erkunden, Gäste besuchen das Zelt

- sim-grossvater-k3 @ 695e2ce (CI 44998151423 grün): Kapitel 3 «Der Seeblock» (11 Szenen, Duftspur, Floss, Zahlenschloss, Lia/kerstin), Zelt-Fix (auch K2), Wand-Prüfung der Filmaufnahmen, kit_k3.gd + kit_k3_test.
- sim-frei-erkunden @ 06a0e0e: Etappen 1–4 (Kit-Figur ersetzt «🚶 Person», «🥾 Frei erkunden», Haltungen, Wasser, Schnelllauf bis 40 m/s mit Entwickler-Schalter, Gestalten, Begleiter, MoveEye-Schalter und Auge, Rucksack, Entspannt/Echt, Tageszeit/Wetter, Karte, Ort merken, Fotomodus, Haken startpunkt_melden).
- gaeste-licht @ 272a4c6 (mit MoveEye 4.20.0): Scheinwerfer kippt mit, Szenario «Gäste besuchen das Zelt», Zustandsfeld «guests», abgleich.gd Chip-Layout.
- Korrektur: NEU IN 3.74.0 / 3.75.0 in Schweizer Hochdeutsch statt Mundart.

## NEU in 3.75.0 (MoveEye 4.19.0): Bergtal-Karte: Antwort «bkarte» für MoveEye 4.19.0

- Zweig bergtal-karte @ e276efe (CI 44967877178 grün) + main (4.18.1 / Sim 3.74.0).
- scripts/bergkarte.gd: world_reply «bkarte» (Lage, Figur, Mover, gefundene geheime Orte), control «bkarte» do=tour (Figur läuft die Tour ab, sonst der Mover).
- Paket aus dem Sim: werkzeuge/bergkarte/export.gd + paket.py, Workflow «Bergtal-Karte» (Release bergkarte-1); Test werkzeuge/bergkarte_test.gd.

## NEU in 3.74.0 (MoveEye 4.18.1): Grossvater Kapitel 1, Maggie-Fix Kapitel 2, Kamera / Innenraum, 22 Stimmen

- Zweig sim-grossvater-k1 @ cea8f34 (CI 44961985959 grün, Bilder geprüft: Murmeli-Rahmen gut, Loch-Bereich behoben).
- Kapitel 1 «Die Karte» (10 Szenen); Fixes: Regen in der Hütte, Kamera im Raum, Murmeli-Kamera, Ofenlicht.
- Kapitel 2 Szene 3: Maggie-Lücke und «hinter der Wand stecken» mit Rückholung.
- Neue Tests kit_k1_test und kit_figur_test; 22 Piper-Stimmen (Lia = kerstin CC0, in den Credits); sim_pi.yml auftrag-<name>.
- Dabei: HP-Kiosk 3-Minuten-Regel (hp_wache.py, testbild.py, kiosk_sitzung.sh).

## NEU in 3.73.0 (MoveEye 4.16.1): Grossvater Kapitel 2 im neuen Modus, Bergtal-Fix, Musik und Stimmen, Testkanal

- Zweig sim-grossvater-k2 @ e5784f4 (CI 44907470226 grün), Übergabe: simulator3d/docs/grossvater_k2_stand.md.
- Kapitel 2 «Wo der Bach zweimal fällt» im neuen Modus (Standard), Bergtal-Fix (02f2b81), Kamera, Klettern, Grafik.
- klang/sp_kit_*.ogg (Musik CC BY, Namensnennung in klang/LIZENZEN.txt), klang/stimmen/ (Piper, Thorsten CC0); export_presets.cfg nimmt klang/stimmen mit.
- Testkanal: Knopf «🧪 Neuste Testversion holen» (testkanal.gd), sim_pi.yml testkanal=true (feste Vorabversion «sim-test», nie latest) und auftrag=musik-vorschau|musik-ganz|stimmen.
- Offen: Rumantsch der neuen Texte zum Korrekturlesen, Stimmen nur Deutsch.

## NEU in 3.72.0 (MoveEye 4.16.0): Tab im Hintergrund, Schalter «Mit MoveEye auf der Homepage verbinden»

- web_moveeye.gd: «VIS hidden» / «VIS visible» über /simtun (visibilitychange per JavaScriptBridge-Rückruf, gleich beim Wechsel; nach «OK» der aktuelle Zustand). MoveEye ab 4.16.0 behält im Hintergrund das letzte Bild, fragt nichts und verbindet nicht neu; ältere MoveEye übergehen den Text.
- handy.gd: Schalter «Mit MoveEye auf der Homepage verbinden» (vorher «Mit Demo-MoveEye verbinden»), Texte in texte.json.

## NEU in 3.71.0 (MoveEye 4.11.0): Sim 3.71.0: Handy-Modus im Browser, offizielles Web-Paket, Verbindung zur Host-Demo, Markier-Karte

- handy.gd / fenster_waechter.gd: Handy-Modus (Leiste, Blätter von unten), hoch und quer; Fenster bleiben im Bild (sim-handy 606babc).
- quality.gd / Shader: im Browser wieder alle Körper (threaded_cull_minimum_instances.web=1000000), Render-Skalierung min(1, 2/DPR) (5e4abb5).
- werkzeuge/sim_web_paket.py: Sandbox-Patch, Pack in Teilen zu 12 MB (index_pck1..N.wasm), index.js?v=<sha>, «pruefen»; index.pck bleibt für MoveEye bis 4.7.0.
- web_moveeye.gd: Schalter «Mit Demo-MoveEye verbinden» (ab Werk an) über /simtun der Host-Demo (sim-host-demo 25d825b, MoveEye 639zzzzw).
- markierkarte.gd: Markier-Karte als Gegenstand (MoveEye 639zzzzm).
- i18n: Sprache des Browsers, Rückfall Deutsch.

## NEU in 3.70.0 (MoveEye 3.93.0): Sim 3.70.0: Leiste «Darstellung», Feineinstellungen erst ab drei, Hilfe-Knopf «?» im Kreis, HP job_ende.sh räumt Reste

- bedienleiste.gd: «Symbole farbig | schlicht» und «Alle zuklappen · Meine Ansicht · Nur Gruppen · Alle aufklappen» in einem MenuButton «Darstellung»; «Einfach | Experte» bleibt sichtbar (05d3c57, wie MoveEye 3.88 Design «Klar» Etappe 1).
- main_menues.gd: _fine_flatten – «Feineinstellungen» mit 1–2 Einstellungen ohne eigene Klappstufe; ab drei bleibt sie.
- kopf.gd: Hilfe-Knopf als «?» im Kreis (a50ed95, wie MoveEye 3.93 Etappe 2).
- i18n/texte.json: «Darstellung», «Symbole», «Menüs auf- und zuklappen» (en / fr / it / rm).
- Linux-Paket: werkzeuge/test_runner/job_ende.sh beendet Reste des Runner-Benutzers (Simulator, Xvfb, MoveEye), bevor die Kiosk-Pause fällt (HP_FASSUNG bleibt 8; Prüfung: Kiosk = anderer Benutzer, nie berührt).

## NEU in 3.69.0 (MoveEye 3.87.0): Sim 3.69.0: als Person gehen, Mover beim Erkunden bis 10 m/s (sim-person-schneller)

- explore_person.gd: Knopf «🚶 Person» / «🚜 Mover» (Erkunden-Leiste, Menü Ansicht, Abenteuer-Spalte), Taste U, Controller Select 1 s (nur im Modus «sim», dort frei); Figur = actor.gd; nie bei Messung, Spiel am PC, Spielrunde (ausser frei), zu zweit, Maggie.
- main.walker_pos() / walker_kind(): Aussicht, Kanten, Grat, «Hier übernachten» messen an der Person, sonst am Mover, sonst an der freien Ansicht.
- Tempo beim Erkunden main.ex_speed (1,8 … 10 m/s, gespeichert); main.mover_max bleibt das Tempo, wenn MoveEye fährt (Erkunden ändert es nicht mehr). Shift × 2,2 höchstens 10 m/s; folgt MoveEye: höchstens 5 m/s.
- main._drive in Schritten ≤ 0,2 m (keine Wand durchfahren), Drehen wie bei 2 m/s, sanftere Rampe ab 3 m/s; beim Standardtempo 0,8 m/s dieselbe Rechnung wie bisher (ein Schritt, gleiche Drehung, Rampe 1).
- Test werkzeuge/person_tempo_test.gd (51 Prüfungen). padmap.gd unverändert.

## NEU in 3.68.0 (MoveEye 3.86.1): Sim 3.68.0: Karte «Simulator-PC» (HP_FASSUNG 8), Kopf steuern ohne MoveEye, erste Pakete als Release-Asset

- hp_kiosk.gd: Karte «Simulator-PC» nur im Kiosk des HP (MOVEEYE_HP_KIOSK): Controller koppeln, Browser, Ausschalten (Herunterfahren / Neu starten / ins BIOS, nur wenn der PC es kann); jede Aktion mit Rückfrage.
- beilagen_linux: hp_knoepfe.sh (Benutzer des Kiosks, ohne Rechte), hp_aus.sh (root über moveeye-aus.path / .service, nur drei feste Befehle, es zählt nur der Dateiname), browser_leiste.py; hp_update.sh HP_FASSUNG 8.
- kopf_selbst.gd: ohne MoveEye dreht «Kopf steuern» den Kopf selbst (Werte wie MoveEyes Standard), nie während einer Messung oder wenn etwas anderes den Kopf hat; beim Verbinden gewinnt MoveEyes Stellung.
- Pakete: zum ersten Mal als Assets am Release sim-3.68.0 (sim_pi.yml), signiert unter «sim.anhang» / «sim.pi» in versions.json; «sim.win» / «sim.linux» bleiben 3.67.2 (Zwischenschritt für ältere Geräte).
- HP: zwei Update-Runden (Runde 1 mit dem alten Skript: Simulator + neues Skript; Runde 2: «neue Fassung» -> Knöpfe, moveeye-aus, openbox.xml).

## NEU in 3.67.2 (MoveEye 3.81.3): Simulator-Anhang + HP_FASSUNG 7 (mw-sim-anhang, hp-bluetooth-controller)

- update.gd: platform() / pick() / anhang_info(): nimmt das Paket aus dem Block «anhang» von version.json, wenn es neuer ist; Adresse muss genau asset_base + "<ver>/<Dateiname>" sein; Grösse und SHA-256 wie immer; nichts Halbes bleibt liegen. Test: werkzeuge/sim_anhang_test.gd.
- Sim 3.67.2 ist die LETZTE Version mit Paketen im Repository: version.json (oberste Felder, «linux») und versions.json («sim.win», «sim.linux») bleiben danach eingefroren; Neueres steht unter «anhang» / «sim.anhang» (Workflow «Sim-Pakete», sim_anhang.py, versionen.py --anhang-json). Zurück ins Repository: MW_SIM_IM_REPO=1 versionen.py --sim-json mit einer höheren Nummer.
- beilagen_linux (HP_FASSUNG 7): controller_fenster.py (Liste, Akku, Trennen, Vergessen, --ecke), controller_koppeln.sh, hp_wache.py (Sticks zählen; gehalten höchstens 10 Min.; Fenster «Controller koppeln» zählt nicht; 20 Min. ohne Eingabe -> Bluetooth trennen), kiosk_sitzung.sh (CONTROLLER_KNOPF, ab Werk aus: der Knopf läge über der unteren Leiste / dem Mover-Stick).
- Szenen, Kamera, Schnittstelle zu MoveEye: unverändert.

## NEU in 3.67.1 (MoveEye 3.70.0): Kamerabild (sim-kamerabild)

- linse.gdshader / wetter.gd soft_drops_ok(): weiche Tropfen nur Normal / Hoch; lens_reply() -> world_reply «lens» (optional), Steuerung wetter do wipe.

## NEU in 3.67.0 (MoveEye 3.69.2): Fassaden (sim-fassaden)

- fassaden.gd: Art pro Haus (OSM-Tags oder Grösse / Höhe / Dach / Nachbarn), Fassadenfarbe, Geschosse, Läden; Dachfarbe aus SWISSIMAGE; Shader b3d_fassade / b3d_dach; nur Normal / Hoch (enabled()), Samen = LV95-Lage.

## NEU in 3.66.0 (MoveEye 3.65.0): echte 3D-Gebäude von swisstopo in «Ort von der Karte»

- **Ursache, warum es nie ging:** swisstopo liefert swissBUILDINGS3D (3D Tiles, `v1/tileset.json` → `20260520/tileset.json` →
  Regionsdateien `tilesetNN.json` 5–10 MB → b3dm auf Stufe 11) als glTF mit **KHR_draco_mesh_compression** (Draco 2.2, Edgebreaker
  mit Valenz-Kodierung, Positionen quantisiert + Parallelogramm-Vorhersage). Godot 4.3 kann Draco nicht → jede Kachel «glTF nicht
  lesbar» → still OSM-Klötze. Baum, Verweise und Bounding-Volumes waren in Ordnung.
- **Lösung:** `scripts/draco.gd` = eigener Draco-Entpacker in GDScript (nur Dreiecke + Positionen + `_BATCHID`; Edgebreaker
  Standard/Valenz, Durchlauf depth-first/max-prediction-degree, rANS, tagged/raw, Vorhersage Differenz/Parallelogramm/
  Multi-/Constrained-Multi-Parallelogramm, Wrap, Quantisierung). Gewählt, weil gleich auf Windows, Linux und Pi, ohne Bibliothek,
  ohne Export-Änderung (GDExtension mit Google-Draco wäre schneller, braucht aber drei Binärdateien und Pflege; einen unkomprimierten
  Dienst von swisstopo gibt es auf den erlaubten Adressen nicht). Geprüft gegen die min/max-Werte in jeder Kachel und einen
  unabhängigen Python-Entpacker (78 Teile Seon + Luzern gleich), Fuzz ohne Hänger. Test: `werkzeuge/b3d_test.gd` (Kachel in
  `werkzeuge/testdaten/`, © swisstopo).
- `b3d.gd` neu: eigener glb-Leser (Knotenbaum, matrix/TRS, CESIUM_RTC, auch unkomprimierte Accessoren), 3D Tiles 1.1 `contents`,
  relative Adressen (`_join`), oberste tileset.json immer frisch (nennt die aktuelle Fassung), Regionsdateien zstd im Cache,
  entpackte Kacheln im Cache (`DRACO_CACHE`, Name ändern wenn draco.gd anders entpackt), Entpacken in einem Thread.
  Pro Haus (Kachel + `_BATCHID`) ein Grundriss (`geo.b3d_foot`): Hindernis-Kasten wie bei OSM (`geo._b3d_obstacle`), `geo.buildings`,
  Haus um MoveEye weg (`b3d.head_in` → Hinweis). Wände «caravan», Dächer «stone» für die Wärmekamera (wie OSM), 2 × 2 Teile × Wand/Dach
  = höchstens 8 Netze. Splitter < 0,02 m² weg, auf Lite < 0,25 m² (~20 % weniger Dreiecke). OSM-Häuser zählen dann nur noch
  (`counts.osm_buildings`); Hindernisse kommen von swisstopo, also auch ohne Overpass.
- **Nicht mehr still:** `geo.b3d_reason` (kurz), Zeile in Schritt 2 der Karte (Details im Tooltip und in
  `user://orte/3d_gebaeude_bericht.txt`), `main.geo_note` in der Statuszeile, Test-Befehl `geo` → `b3d`, `b3d_reason`, `b3d_diag`.
- Messung hier (x86, headless): Seon 20 Kacheln, 192 Häuser, 73 000 Dreiecke; Luzern Altstadt 23 Kacheln, 283 Häuser, 185 000 Dreiecke,
  Entpacken 2,8 s (aus dem Cache 0,2 s). Bilder: `werkzeuge/gebaeude_bilder.gd` (auch Wärmebild und Kopfkamera, `--b3d on|off`).

## NEU in 3.65.1 (MoveEye 3.64.0): Hoch-Schutz (sim-hoch-schutz)

- grafik_hoch.gd: Software-Vulkan -> sofort Normal mit Hinweis, Wachhund 60 s ohne erstes Bild -> Normal; Test werkzeuge/hoch_schutz_test.sh.

## NEU in 3.65.0 (MoveEye 3.64.0): Wege Schritt 2b (sim-wege3)

- wege.gd (Strassenrand, Lampen, Parkfelder), ferienpark.gd / kompakt.gd / bergtal.gd, strasse.gdshader; nur Normal / Hoch.

## NEU in 3.64.0 (MoveEye 3.64.0): Wege Schritt 2a (sim-wege2), Gehäuse-Daten 5.3.1

- wege.gd (Wanderwege, Wegweiser, Kurven, Stufen), wanderweg.gdshader / wege_laub.gdshaderinc, Schnee-Fix (jahreszeiten.gd /
  wetter.gd); nur Normal / Hoch. Werkstatt-Daten 5.3.1 (gehaeuse_bauen.py --sim). Wegweiser-Namen in allen Sprachen gleich.

## NEU in 3.63.0 (MoveEye 3.63.2): Wege und Strassen, Schritt 1 (sim-wege)

- wege.gd, strasse.gdshader / feldweg.gdshader, geo.gd / gelaende.gd / scenes.gd; nur Normal / Hoch (Gras.an), Lite, MW_FLORA=alt
  und --quality unverändert. Bilder: werkzeuge/wege_bilder.gd.

## NEU in 3.62.2 (MoveEye 3.63.2): HP-Update HP_FASSUNG 6

- hp_update.sh: Zeitplan prüft jedes Mal (versions.json 10 KB), Marke ZUSTAND/wartet, nach 6 Std. trotz Test (Neustarts danach);
  dauer.py hält bei der Marke und bei Fassung < 6 (Übergang) den HP zwischen zwei Paketen frei.

## NEU in 3.62.1 (MoveEye 3.63.2): Wildschwein-Hauer, Hase überarbeitet (sim-flora-hase)

- tier_modell.gd / tier_modelle.py: Hauer am Kopf-Knochen (Wärmebild kühl), Hase runder mit Hocke in Ruhe; Pi-Paket weiter ohne Modelle.

## NEU in 3.62.0 (MoveEye 3.63.2): Tier-Modelle Schritt 2 (sim-flora-tiere2)

- Wolf, Dachs, Wildschwein, Hase (modelle/*_glb.bin), vogel_modell.gd (auch in den Bäumen, fauna.gd), Liegen / Sitzen;
  Pi-Paket ohne die Tier-Modelle (Preset «Linux Pi» exclude_filter). Messung: tiere_fps_hp.yml / tier_fps.sh.

## NEU in 3.61.0 (MoveEye 3.63.2): Tier-Modelle (Flora Paket 3, Schritt 1), Bildschirm für HP-Tests

- tier_modell.gd: Reh, Hund (Husky / Shiba), Katze, Igel, Fuchs als GLB mit Skelett (modelle/*_glb.bin, werkzeuge/tier_modelle.py),
  thermal_tier.gdshader; nur Normal / Hoch (MW_TIERE=modell|alt für Tests). Pi-Paket ohne diese Modelle (Lite nutzt sie nie;
  fehlen sie, bleiben die Grundformen).
- HP-Update HP_FASSUNG 5: TEST_BENUTZER=mwrunner, xhost +SI:localuser:mwrunner in der laufenden Kiosk-Sitzung.

## NEU in 3.60.0 (MoveEye 3.63.2): Flora Paket 2: Boden, Trampelpfade, Farbstimmung (sim-flora-gras)

- gras.gd (nur Normal / Hoch, Flora.stufe), Boden-Shader gras_boden.gdshaderinc in terrain / bergtal_boden / ferienpark_boden,
  Trampelpfade zwischen Tür, Tisch, Grill, Zelt; farbstimmung.gd (CanvasLayer, freie Ansicht, etwa halb so stark; mit --quality aus),
  Prüfung werkzeuge/farbstimmung_pruefen.gd. Lite, MW_FLORA=alt und --quality unverändert.

## NEU in 3.59.0 (MoveEye 3.63.2): Privatsphäre und echte Einbruch-Abläufe (sim-szenen)

- privatplatz.gd: Besucher meiden den eigenen Platz (Schalter unter Besuch → Verhalten), ausgenommen Einbrecher, Diebe, Gäste,
  Spiele, Geschichten; Test privatplatz_test.gd. Bekannte Lücke: ferienpark_leben.gd setzt Figuren direkt (gehen noch über den Platz).
- einbruch.gd: «Nachts ums Zelt schleichen, dann stehlen», «Velo-Diebstahl»; Erkennungstest Plan «real» (in «alle»), Dauerrechnen
  ERK_PLAENE mit «real».

## NEU in 3.58.0 (MoveEye 3.62.1): Bäume und Sträucher (Flora Paket 1), Piper im Simulator

- baeume.gd (Äste, Blatt-/Nadelbüschel, Rinde, Fernbilder flora_fern_*.png aus werkzeuge/flora_fernbilder.gd), Shader baum_*,
  rinde; Hecken mit Blättern; Herbst/Winter; Wind nach Szenenwechsel (f67ba53). Mit «--quality» (Prüfstand) altes Aussehen.
- Piper: POST /speech (simint.gd speech_in, net.gd) spielt die Ansage von MoveEye statt des Gemurmels.

## NEU in 3.57.0 (MoveEye 3.61.0): Echtes Gerät, Flora und Fauna, PS5-Controller, Simulator intern (Pi)

- Gerät wie das echte (gehaeuse.gd, device.gd, weitwinkel.gd; Test geraet_test.gd).
- Flora: flora.gd, blatt_karten / gras_halme, tier_modell.gd + modelle/fuchs_glb.bin; mit «--quality» (Prüfstand) bleibt das alte
  Aussehen (flora.gd stufe «alt»). Kiosk: GRAFIK=normal (kiosk_sitzung.sh, nicht auf ARM).
- PS5-Controller: controller_koppeln.sh / controller_fenster.py, hp_wache.py, Ctrl+Alt+B, HP_FASSUNG=4 (controller_test.sh).
- Simulator intern: Preset «Linux Pi» (arm64), MoveEyeSim3D_Pi.zip als Release-Asset sim-3.57.0 (Workflow sim_pi.yml),
  signiert in versions.json «sim.pi»; MoveEye Teil 639zx (sim_intern_test.py).

## NEU in 3.56.0 (MoveEye 3.55.2): Drei Spuren (versionen.py --spuren, rel_mw.sh / rel_sim.sh / rel_geh.sh)

- Eigene Nummern für MoveEye, Simulator und Gehäuse; Prüfsummen des Simulators signiert als Block «sim» in versions.json
  (Teil 300 / 390 / 545), Versions-Paar mit Mindestversion (abgleich.gd, Teil 639zb), HP-Update holt Sim-Spur (HP_FASSUNG=3).

## NEU in 3.55.2 (MoveEye 3.55.2): Fix schwarze Kamerabilder (nur MoveEye: Teile 510, 520, 530, 550 u. a.)

- Verbindung nur für sichtbare Bilder, Vorschauen als Einzelbilder (2/s), Neuverbinden nach 5 s ohne Bild, ↻ lädt den Reiter
  neu; Test `werkzeuge/bildstrom_test.py` im CI. Simulator nur neu exportiert (eine Nummer für alles).

## NEU in 3.55.1 (MoveEye 3.55.1): Fix Absturz und Linsen-Shader (`scripts/bergtal.gd`, `shaders/linse.gdshader`, `scripts/tracks.gd`)

- _rank_add mit Null-Prüfung (Morgen im Bergtal in einer Welt), GRAB-Makro im Linsen-Shader für Kompatibilität, has_meta in
  tracks.gd; Test `werkzeuge/bergtal_morgen_test.gd`.

## NEU in 3.55.0 (MoveEye 3.55.0): HP rechnet rund um die Uhr (`beilagen_linux/hp_wache.py`, `werkzeuge/test_runner/dauer.py`, MoveEye Teil 639zu)

- Workflow `dauer_hp.yml` (Zeitplan alle 30 Min., nur DonElektro, nie neben einem anderen HP-Job), Pause bei Spielen / Zuschauen,
  15 Min. Nachlauf, Bildschirm schläft nach 10 Min., HP_FASSUNG=2; Tests dauer_test.sh / hp_update_test.sh im CI.

## NEU in 3.54.0 (MoveEye 3.54.0): Sim-Ansicht und Spielen mit einem Tipp (MoveEye Teil 639zt, `scripts/gamewiz.gd`, `main_kamera.gd`)

- Live-Seite im Simulator-Betrieb mit grossem Bild und Knöpfen, «🎮 Spielen» (gamewiz: Start mit einem Tipp, Knöpfe im
  Browser), Bild unbeschnitten (main_kamera.gd); schnittstelle.json ergänzt.

## NEU in 3.53.0 (MoveEye 3.53.0): HP-Testbild und HP-Update (`beilagen_linux/testbild.py`, `werkzeuge/test_runner/hp_update.sh`, Datei `hp`)

- Kiosk zeigt während Tests das Testbild (kiosk_sitzung.sh, fortschritt.py), linux_paket.sh packt testbild.py und hp/
  (update.gd überspringt hp/); hp_update.sh spielt nachts nur signierte Versionen ein; Einstieg `curl … /raw/main/hp | sudo bash`.

## NEU in 3.52.0 (MoveEye 3.52.0): Geschichten-Fenster · Test-Runner HP

- real-story-fenster: «× Beenden» und Esc auf den Karten der Geschichten, alle Overlays im Handy-Stream (main_kamera.gd,
  padview.gd dock=1), Geschichten vom Handy (Mehr › Spielen, Teil 639i), Touch-Stick «gehen»; Test `werkzeuge/story_karten_test.gd`.
- real-test-runner: HP als self-hosted Runner (`werkzeuge/test_runner/`, Workflow `erkennung_hp.yml` nur von Hand / Zeitplan,
  Prüfstand «rechner: hp»), Erkennungstest in `werkzeuge/erkennungstest/`, Kiosk-Pause-Hook; Linux-Paket mit den neuen Kiosk-Skripten.

## NEU in 3.51.0 (MoveEye 3.51.0): Gehäuse v5.3 Standard (`hardware/gehaeuse/Quellcode/v53.py`, 3MF in `Druckdateien/v5-3/`)

- Gewindeeinsätze M3, Halter Wand/Baum mit Gurt, Akkuklappe im Boden, Luftkanal Pi-Lüfter, Zugentlastung, Platte C;
  bau.json variante_standard.gehaeuse = v53, v5.2 / v5.1 wählbar; Daten mit gehaeuse_bauen.py (Freigabe des Besitzers).

## NEU in 3.50.0 (MoveEye 3.50.0): Werkstatt als eigene HTML-Datei (`werkzeuge/werkstatt_html.py`, MoveEye Teil 639w)

- Erzeugt MoveEye_Werkstatt.html (offline, three.js und Modelle eingebettet); Workflow bausatz.yml hängt sie an den Release
  (MoveEye_Werkstatt.html + MoveEye_Werkstatt_X.Y.Z.html) und legt sie in den Bausatz; nicht im Repo (.gitignore).

## NEU in 3.49.0 (MoveEye 3.49.0): Erkennung (MoveEye Teile 190, 410, 411, 418, 577)

- Auto-Tune gedeckelt, Wind-Regel nur letzte 2 Min., aufrechte KI-Person sofort «Person?» (nie «Tier»), Scheinwerfer nachts
  keine Person, Nachlauf des Kopfs beim Verfolgen. Test 3: Personen 42 % → 69 %, Kinder 92 %.

## NEU in 3.48.1 (MoveEye 3.48.1): Werkstatt wie MoveEye (`scripts/werkstatt_einzel.gd`, `werkstatt.gd`)

- Karte unter dem Bild, Symbole/Farben wie /build, zweizeilige Knopftexte; Modelle für Füsse und Stopfen (gehaeuse.glb,
  modelle.json), Lage auf den Platten neu (druck_lage.json, 639wb); Bau-Infos vom Besitzer bestätigt.

## NEU in 3.48.0 (MoveEye 3.48.0): Einzelteil-Vorschau und Druckplatten (`scripts/werkstatt_einzel.gd`, MoveEye Teile 639wb / 639wc)

- Lage auf der Platte aus den 3MF (`werkzeuge/druck_lage.py` -> inhalte/gehaeuse/druck_lage.json, 639wb); /build/platten.zip
  holt die Platten auf dem Pi wie /build/alle.zip selbst (geh_druck_holen, Cache, Basisnamen), keine Weiterleitung zu GitHub.

## NEU in 3.47.1 (MoveEye 3.47.1): Download-Fix Druckdateien (MoveEye Teil 639w)

- /build/datei und /build/alle.zip?var=v52|v51: Pi holt fehlende 3MF selbst von GitHub (Cache ~/.config/motionwatch/druck_cache),
  ZIP nur der gewählten Variante mit LIESMICH.txt; Rauchtest prüft es (web_rauchtest.py).

## NEU in 3.47.0 (MoveEye 3.47.0): Abgleich v5.2 · Trailer-Knöpfe weg · Name «Elektro»

- real-abgleich-v52: Montage-Texte, Szene immer v5.2 (Stopfen 12/19), Farben aus bau.json «farben» (Grau #9a9ea3, Kopf
  orange), «Stand MoveEye X.Y.Z», Versionsnamen im Bausatz, power.gd UPS HAT (E) 4 × 21700, Bausatz-Link auf /info/.
- real-trailer-knoepfe-weg: Schnell-Karte mit den Trailer-Knöpfen im Sim-Reiter entfernt (Teil 639n).
- real-name-ip: Person «Besitzer» in Kommentaren, als Autor «Elektro»; IP-Platzhalter 192.0.2.56; 3MF-Designer «Elektro».

## NEU in 3.46.0 (MoveEye 3.46.0): Sammel-Release v5.2 Standard · Bausatz · USB-Installer

- real-v52-standard: bau.json variante_standard.gehaeuse = v52, Werkstatt (_shown) und /build (639w) gleich; bauen_test.gd.
- real-bausatz: `werkzeuge/bausatz.py`, Workflow `.github/workflows/bausatz.yml` legt bei signiertem versions.json den
  Release vX.Y.Z mit MoveEye_Bausatz_X.Y.Z.zip und MoveEye_Bausatz.zip an (Paket nicht im Repo).
- real-usb-installer: `werkzeuge/usb_installer/` (autoinstall-Vorlage ohne Passwort, erststart.sh, stick_erstellen.sh).

## NEU in 3.45.0 (MoveEye 3.45.0): Sammel-Release Varianten (MoveEye Teile 639zs, 639zj, 620)

- real-varianten-sw (639zs): Servo-Hinweis ohne PCA9685, Wärmebild-Meldung, Relay 1 ab Werk aus, Mover-Fahrt ohne Alarm.
- real-varianten-hw: Stopfen 18–24 (3MF in Druckdateien/v5-2), Kanal 4 → IR-Modul, Ladequelle, Pakete Basis/Komplett/Autark.
- real-fertig-kaufen (639zj): Hinweis «fixfertig kaufen» in Bauen, Werkstatt (werkstatt.gd) und Pi-Fenster, Bestell-Rückmeldung.
- real-homepage: /info/ als Produktseite (Teil 620, auf Basis der Fassung vom 30.10.).

## NEU in 3.44.2 (MoveEye 3.44.2): Versionshinweis als kleine Zeile (`scripts/abgleich.gd`)

- Versions-Paar unten rechts mit Knopf und ✕ statt Balken; Test `werkzeuge/versionshinweis_test.gd`.

## NEU in 3.44.1 (MoveEye 3.44.1): Simulator-Fenster in der Bildschirmhöhe (MoveEye Teile 470, 530)

- Bild zentriert und unverzerrt in der Höhe, Klick-Koordinaten rechnen die Ränder heraus. Nur MoveEye.

## NEU in 3.44.0 (MoveEye 3.44.0): Tastatur statt Scrollrad (`scripts/tasten.gd`)

- + / − Zoom, Bild↑/↓ Listen, Pfeile Ansicht, F1 Tasten-Hilfe, Shift+Bild↑/↓ Mast; Scrollbalken sichtbar (ui_style.gd).
  Test `werkzeuge/tasten_test.gd`.
- Linux-Kiosk (real-linux-kiosk): `beilagen_linux/kiosk_ein.sh` / `kiosk_aus.sh` / `kiosk_sitzung.sh` (Openbox-Sitzung, Schleife
  mit Neustart nach Absturz, wartet nach einem Update auf den neu gestarteten Simulator); kommen über linux_paket.sh ins
  Linux-Paket und mit dem Update neben die Programmdatei. Die Kopie in /usr/local/lib/moveeye-kiosk/ erneuert nur kiosk_ein.sh.

## NEU in 3.43.1 (MoveEye 3.43.1): Linux-Download auf /sim (MoveEye Teil 300 SIM3D_LINUX, 470, 550)

- /sim/simulator3d_linux.zip, Prüfsumme aus version.json «linux» (bauen.py --neue-version, versionen.py --pruefen prüft sie).

## NEU in 3.43.0 (MoveEye 3.43.0): Gehäuse v5.2b (`hardware/gehaeuse/Quellcode/v52.py`, 3MF in `Druckdateien/v5-2/`)

- SD-Schlitz + USB-C mit Stopfen, Kopf 06 mit Status-LED, Rippen/Trennsteg ≥ 1,5 mm, Sicherung 5 A, Entwicklungs-Sockel 13
  (12 V an der GX16), Lochraster im Zwischenboden, Lampentreiber-Feld, Reserve-Öffnung GX12; 3MF nach `Druckdateien/v5-2/`
  verschoben. Daten neu mit `gehaeuse_bauen.py --sim` (nach dem Merge mit 3.42.0).

## NEU in 3.42.0 (MoveEye 3.42.0): Sammel-Release Linux · Lade-LED · Gehäuse v5.2

- **Linux** (real-linux): eigenes Paket `MoveEyeSim3D_Linux.zip` (`werkzeuge/linux_paket.sh`, aus simpack.sh), Block «linux»
  in version.json (`versionen.py --sim-json` / `--linux-json`, update.gd linux_info), `beilagen_linux/installieren.sh`
  (Startmenü + Desktop, ohne sudo); Sparmodus in quality.gd (≤ 4 GB RAM / ältere Intel-Grafik → Lite), Test sparmodus_test.gd.
- **Lade-LED** (real-lade-led, MoveEye Teil 639zi): state «charge_led», Fenster «Gerät» (statusled.gd) blinkt mit.
- **Gehäuse v5.2** (real-gehaeuse-v52): Unterteil mit Weitwinkel-Fenster, IR-Modul 120°, Kabelkamm; bau.json «farben»;
  Schrauben von v5.2 (vom Besitzer bestätigt). Daten neu mit `gehaeuse_bauen.py --sim`.

## NEU in 3.41.1 (MoveEye 3.41.1): Hardware-Klärung (MoveEye Teil 639zh, Bau-Infos)

- INA219 Solar 0x44 (0x41 = PCA9685), I2C-Konfliktprüfung (auch Wärmebild 0x40), Shunt 0,01 Ω; werkstatt_daten.gd und
  bau.json nachgezogen (Freigabe des Besitzers).

## NEU in 3.41.0 (MoveEye 3.41.0): Links zu Neuerungen (`scripts/news.gd`, MoveEye Teil 639zc)

- Ziele in `ui_gemeinsam.json` «neu_ziele» (Version -> Seite / Einstellung / Simulator-Menü / -Aktion); Projektschalter
  `projekt_veroeffentlicht` (vorerst false = Links an), eigene Wahl im Entwickler-Bereich (auto / an / aus).

## NEU in 3.40.0 (MoveEye 3.40.0): Bauen (`scripts/werkstatt.gd`, MoveEye Teile 639v / 639vb / 639w)

- Ein Eintrag «Bauen» (ui_gemeinsam.json «more»: build, alias case, order 20), /build in MoveEye (/case leitet weiter),
  3D im Browser (werkzeuge/three), 3MF je Teil in hardware/gehaeuse/Druckdateien, Prüfung `werkzeuge/bau_pruefen.py`,
  Test `werkzeuge/bauen_test.gd`. Bau-Infos nachziehen nur nach Fragebogen an den Besitzer (CLAUDE.md).

## NEU in 3.39.2 (MoveEye 3.39.2): Push ohne WLAN-Namen (MoveEye Teil 635c)

- Datenschutz-Fix nur in MoveEye: Meldungen (Push, E-Mail, Telegram) enthalten keine SSID mehr, Platzhalter «bekanntes WLAN».

## NEU in 3.39.1 (MoveEye 3.39.1): main.gd zerlegt (real-maingd, Vorschlag 24)

- main.gd leitet an 6 Module weiter (main_steuerung / _einstellungen / _menues / _kamera / _status / _start.gd); Werkstatt wird
  erst beim ersten Gebrauch angelegt. MoveEye-Selbsttest (639p) sucht alte Gruppennamen jetzt in main.gd und allen main_*.gd.

## NEU in 3.39.0 (MoveEye 3.39.0): Abgleich der Ansicht (`scripts/abgleich.gd`, MoveEye Teil 639zb) + main.gd zerlegt (Teilstand real-maingd)

- Feld `ui` mit Revision (letzte Änderung gewinnt, Gleichstand: MoveEye), level / push / diag, Versions-Paar, Bedienermodus.
- main.gd leitet weiter an main_steuerung / main_einstellungen / main_menues / main_kamera / main_status / main_start.gd.
  Neue /control-Aktionen in main_steuerung.gd und zusätzlich in der Liste in main.gd «func _control» (schnittstelle.gd prüft sie).
  Im Zweig Teil 639z, umbenannt in 639zb (639z = Bergtal-Geheimnis).

## NEU in 3.38.0 (MoveEye 3.38.0): Sicherung (`scripts/sicherung.gd`, MoveEye Teil 639za)

- ZIP mit manifest.json (Prüfsummen), Ziele PC / Ordner / MoveEye (mw_cmd «sim_sicherung», /control sicherung), vor dem
  Wiederherstellen automatisch eine Sicherung. Test `werkzeuge/sicherung_test.gd`. Im Zweig 639s, wegen 639s_dev_zugang umbenannt.

## NEU in 3.37.0 (MoveEye 3.37.0): Foto-Texturen im Bergtal (`scripts/bergtal_texturen.gd`, `texturen/`)

- Fotos des Besitzers (nahtlos, `werkzeuge/texturen_bauen.py`, Quellen in `texturen/QUELLEN.txt`), Boden-Shader bergtal_boden /
  bergsee; Schalter `foto_tex` (System › Grafik, Experte). `texturen/unbenutzt/` hat .gdignore (nicht im Export), Linux Pi
  schliesst `texturen/*` aus. LIZENZEN.md: eigene Fotos mit Erlaubnis.

## NEU in 3.36.0 (MoveEye 3.36.0): Figuren menschlicher

- **A, mittel/hoch:** `figur_mensch.gd` (abgeleitet von `figur_paket.gd`): MakeHuman-Körper aus `pakete/menschen_v1.zip`
  (~5 MB, nicht im Sim-ZIP; Knopf «Menschen-Paket laden», System → Grafik; Wahl «Figuren der Menschen»: auto = Menschen →
  Quaternius → Ringe). Gebaut mit `werkzeuge/menschen_paket.py` aus MPFB2-Daten (CC0): 8 Körper (Mann/Frau schlank/kräftig,
  Ältere, Kinder), Skelett mit Quaternius-Ruhe-Ausrichtung (Retarget beim Bauen, gleiche Clips), Teile Haut/Jacke/Ärmel/Hose/
  Schuhe/Haare (kurz, lang, Dutt, Kranz)/Kapuze/Augen/Brauen/Wimpern, pro Figur zu einem Netz zusammengesetzt (geteilt),
  Auto-LOD (`ImporterMesh.generate_lods`), ab 25 m Knochen nur jedes 2. Bild, ab 50 m jedes 4. Haut: Rim + Subsurface
  (nur Forward+), Stoff-/Haar-Normalkarten im Code erzeugt. Hook `_nach_clip()` in figur_paket.gd (Becken-Höhe, gebeugte Ältere).
- **B, einfach (Pi):** `actor.gd _shape_body` neu: Becken, Taille, Brustkorb, Brust/Büste, Schultern, Kragen, Säume,
  Hände mit Daumen, Schuhe mit Kappe/Ferse/Sohle, Kopf mit Kinn, Kiefer, Wangen, Augenhöhlen, Lidern, Iris, Nase, Lippen,
  Ohren; `_hair_and_hat`: Haare als Volumen (kurz, lang, Zopf, Kranz), Mütze, Hut, Cap. Gelenke/Felder unverändert.
- **Vielfalt:** `menschen_stil.gd`: Kleidung wandern/freizeit/arbeit/regen nach Szene (Tabelle `SZENE`), Bau, Rucksack,
  Kopfbedeckung, Wanderstöcke (`actor.add_poles`), Stirnlampe/Laterne (`add_lamp("lantern")`). Tests: `/control figuren`
  op `stil` {value, bau}, op `mensch` {value: aus, lods}.
- Kapuze (01.11. nachgebessert): ovale Gesichtsöffnung, hängt bis zum Kragen, Gewichte der nächsten Haut (vorher
  wirkte sie wie verrutschte Haare). `MPACK_SIZE`/`MPACK_SHA` in figur_mensch.gd nach jedem Neubau des ZIP nachführen.

## NEU in 3.35.0 (MoveEye 3.35.0): Bergtal-Geheimnis (`scripts/bergtal_ei.gd`, MoveEye Teil 639z)

- Ablauf und Entwickler-Notiz in bergtal_ei.gd (nicht in sichtbare Texte schreiben); Test `werkzeuge/ei_test.gd` (auch Lite).
  Im Zweig Teil 639s, wegen 639s_dev_zugang in 639z umbenannt.

## NEU in 3.34.0 (MoveEye 3.34.0): Gehäuse & Werkstatt (`scripts/gehaeuse.gd`, `scripts/werkstatt.gd`, MoveEye Teile 639v / 639w)

- Eine Quelle `hardware/gehaeuse/` (Modell v5.1 + bau.json), `werkzeuge/gehaeuse_bauen.py --sim` baut `inhalte/gehaeuse/*.glb`,
  werkstatt_daten.gd, Texte und MoveEye-Daten. Im Zweig 639q / 639r, umbenannt (639q_schalter, 639r_meine_ansicht gibt es schon).

## NEU in 3.33.0 (MoveEye 3.33.0): Fehler-QR (`scripts/fehler_hilfe.gd`, `fehler_katalog.json`, MoveEye Teil 639u)

- Ein Katalog für beide (27 Fehler, 11 Aktionen, 5 Sprachen), QR selbst gezeichnet (bitgleich mit qr_matrix), Knopf in der
  Selbstdiagnose, /control «fehler». Test: `werkzeuge/fehler_qr_test.gd`. Teil im Zweig 639s, wegen dev-zugang in 639u umbenannt.

## NEU in 3.32.0 (MoveEye 3.32.0): Ruhebild (`scripts/ruhebild.gd`, MoveEye Teil 639y)

- `busy` in world_reply (schnittstelle.json) solange Update / Ort lädt; ruhiger Hintergrund im Update-Fenster; Startbild
  `ruhebild_start.png` (boot_splash, gebaut von `werkzeuge/ruhebild_start_bauen.py`).

## NEU in 3.31.0 (MoveEye 3.31.0): Ein gemeinsamer Kopf (`scripts/kopf.gd`, MoveEye Teil 639t)

- ? 🔔 ↻ DE ☰ ⛶ ▲ 🛠 in fester Reihenfolge, Liste und Texte aus `ui_gemeinsam.json` («kopf», geprüft von ui_gemeinsam_test);
  🛠 nur mit Entwickler-Bereich und Besitzer. devzugang.gd blendet seinen eigenen Werkzeug-Knopf aus, sobald `main.kopf` da ist.

## NEU in 3.30.0 (MoveEye 3.30.0): Entwickler-Zugang (`scripts/devzugang.gd`, MoveEye Teil 639s)

- Langer Druck (0,8 s) auf Schriftzug / Titel öffnet das Entwickler-Fenster (`mehr.act("dev")`, prüft `main._dev_card_ok()`);
  eigener Werkzeug-Knopf 🛠 nur, solange der gemeinsame Kopf (kopf.gd) keinen hat. CI: Godot-Tests bis zu 3 Versuche.

## NEU in 3.29.0 (MoveEye 3.29.0): Fenster andocken (`scripts/fenster.gd`)

- Leisten links/rechts ohne Überlappung, passt sich der Bildschirmgrösse an, «Neu anordnen»; Karte, Kompass, SmallTV, CPU als
  Reiter in einem Fenster; Entwickler zuoberst, klein/mittel/gross, einklappbar. Test: `werkzeuge/fenster_dock_test.gd`.

## NEU in 3.28.1 (MoveEye 3.28.1): CI auf GitHub

- `.github/workflows/ci.yml` («CI»): Parse-Check, alle `werkzeuge/*_test.gd`, sim_texte, Export Linux + Windows (ohne Signatur)
  laufen auf GitHub; Stand mit `werkzeuge/ci_status.sh <commit> --warten --fehler`. «Selbsttest»-Workflow entfernt.

## NEU in 3.28.0 (MoveEye 3.28.0): Spielton (`scripts/klang.gd`)

- Busse Musik / Effekte / Umgebung / UI mit Begrenzer, Regler unter Licht & Ton → Spiel-Ton, Aktion `spielton`.
- 18 Klänge `klang/sp_*.ogg` (CC0, erzeugt mit `werkzeuge/spielton_bauen.py`), nur in Spielen und Geschichten
  (still bei Tests, Prüfstand, MoveEye-Aufgaben). Test: `werkzeuge/spielton_test.gd` (in der Release-Kette).

## NEU in 3.27.0 (MoveEye 3.27.0): Weniger Schalter (Teil 639q, Schritt 2)

- Updates: eine Auswahl `update_mode` (von Hand / automatisch / Entwicklungsphase), alte Schalter übernommen.
- Neu «Bewegung reduzieren» (`reduce_motion`, `UI.motion_still`) und «Stimme» (`stimme_modus`: an · aus · nur Untertitel),
  Rundgang/Blinki nur unter System → Gerät & Hilfe (`tour_auto`, `blinki_on`); «Beim Start: Nur Gruppen» entfernt.
- Alter Python-Basis-Simulator (`SIM_ZIP_B64`, Teil 639h) entfernt.

## NEU in 3.26.0 (MoveEye 3.26.0): Maggie realistischer (`maggie_modell.gd`, `maggie_einfach.gd`)

- Ab Grafik «mittel»: Modell mit Skelett (Quaternius, CC0, `simulator3d/LIZENZEN.md`) aus `modelle/maggie_hund_glb.bin`
  (erzeugt mit `werkzeuge/maggie_modell.py`), Fell-Shader `shaders/maggie_fell.gdshader`; in «einfach» weiche Grundformen mit
  ihrem Muster. `maggie_hund.gd` wählt die Form. Export: `modelle/*.bin`.

## NEU in 3.25.0 (MoveEye 3.25.0): «Meine Ansicht» (Teil 639r)

- Mittlerer Knopf der Bedienleiste = «Meine Ansicht» (eigenes Auf-/Zuklappen pro Benutzer und Seite, `/api/ansicht`, auf allen
  Geräten gleich); «Nur Gruppen» mit langem Druck / Rechtsklick. Simulator `bedienleiste.gd`, `main.gd` (`mine_on`, `mine_mig`
  in KEEP), `ui_style.gd` (Symbol «mine»). Teil im Zweig als 639p geliefert, wegen 639p_ui_gemeinsam als 639r eingereiht.

## NEU in 3.24.0 (MoveEye 3.24.0): Schalter aufgeräumt (Teil 639q)

- MoveEye: Schalter notify_sandbox, sim_separate, login_https_only entfernt (Freigabe des Besitzers 01.11.2026) – die Funktionen
  sind immer an; update_unsigned nur im Entwickler-Bereich, nach 24 h aus. Simulator: «Ton am PC» (`simint.gd`,
  `mikrofon.gd`) statt der zwei alten Schalter, `ui_style.gd`: Symbole farbig als Standard.

## NEU in 3.23.1 (MoveEye 3.23.1): echte Klänge im Trailer (`klang/`)

- `simulator3d/klang/`: CC0-Aufnahmen als OGG (Simulator, Schleife und Pegel in `klaenge.json`) und MP3 in `klang/web/`
  (Browser), Lizenzen in `klang/LIZENZEN.txt` und `LIZENZEN.md`; erzeugt mit `werkzeuge/klang_bauen.py`. `trailer_ton.gd`
  lädt die Dateien (alte Synthese als Rückfall), Bus «Trailer» mit Begrenzer; `net.gd` liefert MP3 aus, MoveEye 639n reicht
  sie unter /sim/trailer_ton/ weiter (gleicher Begrenzer im Browser). Export: `klang/*.ogg, klang/*.json, klang/web/*.mp3`.

## NEU in 3.23.0 (MoveEye 3.23.0): gemeinsame Menü-Datei (`ui_gemeinsam.json`)

- `simulator3d/ui_gemeinsam.json`: Gruppen-IDs, Namen, Symbole, Reihenfolge und Texte für beide Projekte; `bauen.py` bettet
  sie als `UI_GEMEINSAM` in Teil 639p ein (`--pruefen` meldet Unterschiede), der Export nimmt sie in die .exe
  (`include_filter`). Simulator `ui_gemeinsam.gd` (Prüfung beim Start, `features()` in hello, Alias alter IDs
  `system`/`sensors`, `migrate_fold`). «Sensoren» → «Zusatzgeräte» (extras) nach «Licht & Ton», System → «Kinder-Modus».
  Test `werkzeuge/ui_gemeinsam_test.gd` (in der Release-Kette). FR «schlicht» = «simples» (auch Teil 639o).

## NEU in 3.22.0 (MoveEye 3.22.0): eine Bedienleiste (`bedienleiste.gd`, Teil 639o)

- Ein Baustein für Web, Pi-Fenster und Simulator: Einfach/Experte, Symbole farbig/schlicht (`ui_icons`, in KEEP),
  Nur Gruppen, Alle zuklappen · Nur Gruppen · Alle aufklappen. Reiter- und Statuszeile einzeln einklappbar (pro Gerät,
  roter Punkt bei Warnungen). MoveEye Teil 639o, Simulator `bedienleiste.gd` + `ui_style.gd`.

## NEU in 3.21.0 (MoveEye 3.21.0): Berg-Orte (`bergtal_ziele.gd`, `bergtal_wegweiser.gd`)

- `bergtal_ziele.gd`: Tuffwasserfall im Schattwald, Chalchstock (Kalkgipfel, Antenne, Plattform, Drahtseil) über der
  bestehenden Bergstation der Materialseilbahn; Wege Tobelweg / Gipfelweg Chalchstock, Gelände (`sculpt`), Schnellreise,
  Entdecken `berg.ort.tuffwasserfall|chalchstock|bergstation`, Steuerung `{"action":"bergtal","do":"ziele"}`.
- `bergtal_wegweiser.gd`: Wegweiser an allen Gabelungen, Zeiten aus dem Wegnetz (Schweizer Formel), Tafeln je Richtung;
  ersetzt die feste Liste in `bergtal.gd` (dort nur Anschlüsse; die Wege von 3.16.0 bleiben). `bib_berg.gd`: Richtungstafeln.

## NEU in 3.20.0 (MoveEye 3.20.0): Animationen (`anim_mensch.gd`, `anim_tier.gd`)

- `anim_mensch.gd` / `anim_tier.gd`: Ergänzung **nach** der Grund-Animation von `actor.gd` (die Gelenke aus 3.18.0 bauen den
  Körper; `anim.vorher()` nimmt die Änderungen des letzten Bildes zurück, `anim.post()` legt Atmen, Blick, Gesicht, Wetter,
  Handlungen obendrauf). Handlungen über `actor.aktion()` (aufheben, klettern, highfive …), Mund über `actor.sprechen()`.
  `anim_spuren.gd` (Spuren im Schnee), `anim_kamera.gd` (Schalter «Ansicht wippt beim Gehen»). Maggies `tail_wag` bleibt vor
  `anim.post()`. Test `werkzeuge/anim_test.gd` (headless, in der Release-Kette; «Arme verschränkt» / «Hände in den Taschen»
  scheitern selten, wenn die Testfigur nicht still steht).

## NEU in 3.19.3 (MoveEye 3.19.3): Trailer-Stopp ohne schwarzen Simulator

- `trailer.gd` / `maggie_vorfuehrung.gd`: beim Stopp (auch vom iPad über `net.gd`) kommen Kamera und Knöpfe zurück; Knopf
  «× Zurück» oben rechts, Esc. Teil 639n/639m: Ton am iPad mit einem Tippen (Erzähler, Musik, Geräusche).
  `werkzeuge/trailer_test.gd` prüft auch den Stopp.

## NEU in 3.19.2 (MoveEye 3.19.2): beste Stimme automatisch

- `abenteuer_stimme.gd`: wählt am PC die beste installierte Stimme (Premium/Enhanced/Natural bevorzugt), ruhigeres Tempo;
  `trailer.gd` nutzt sie. Teil 639n: Knopf «🗣 Stimme» (Liste, Hörprobe, Geschwindigkeit, pro Gerät gespeichert), Hinweis
  zu Premium-Stimmen.

## NEU in 3.19.1 (MoveEye 3.19.1): Sprachausgabe im Browser

- `trailer.gd` / `maggie_vorfuehrung.gd`: `info` liefert `sprechen {id, text, lang}`; Teil 639n spricht im Browser selbst
  (Web Speech, «🔊 Ton an/aus», Sprache von MoveEye), hält den Bildschirm wach (Wake Lock); Karte «🛠 Entwickler» offen.

## NEU in 3.19.0 (MoveEye 3.19.0): Trailer der Geschichten (`trailer.gd`)

- `trailer.gd` (Ablauf, Kamerafahrt, Texttafeln, Erzähler), `trailer_buehne.gd` (Szenen), `trailer_ton.gd` (Musik/Klänge
  erzeugt): je ca. 3 Min. zu «Die Karte des Grossvaters» und «Maggie und der Bergkristall». Knopf «Trailer ansehen» auf der
  Story-Karte (`geschichten.gd`), oben im Entwickler-Fenster (`devtool.gd`); Steuerbefehl `trailer` {do: start|stop|info},
  Start mit `--trailer grossvater|maggie` (`werkzeuge/trailer_aufnehmen.sh` für die MP4). MoveEye Teil 639n: /sim/trailer,
  /api/trailer, Karte «🛠 Entwickler» oben im Reiter «Sim». Test `werkzeuge/trailer_test.gd` (headless, in der Release-Kette).

## NEU in 3.18.0 (MoveEye 3.18.0): Gelenke (`actor.gd`)

- `actor.gd`: Figuren aus Grundformen mit Gelenken (Knie, Ellbogen, Schultern, Hüfte, Sprunggelenk), Gang mit Beugung, Füsse
  am Boden; Maggies `tail_wag` (3.15.0) bleibt. Test `werkzeuge/gelenke_test.gd` (headless, in der Release-Kette).

## NEU in 3.17.0 (MoveEye 3.17.0): Notfall-Start, Fehlerbericht, Fotos kleiner, Ports

- **Beilagen der ZIP** neu im Repository: `simulator3d/beilagen/*.bat` (CRLF, nur ASCII, `.gdignore`). `simpack.sh` nimmt sie
  von dort statt aus der alten ZIP. Neu: «Notfall-Start.bat» (ANGLE, `--grafik lite --no-inhalte --no-update --no-hoch`,
  mit `MoveEyeSim3D.console.exe` im Fenster der .bat), «Fehlerbericht sammeln.bat» (cmd/PowerShell-Zwitter: logs\*.log,
  Absturz-Merker und ausgewählte JSON ohne Codes/Passwörter → ZIP auf dem Desktop; nie `motionwatch_pc/`,
  `pruefstand/schluessel.txt`, `bergtal_horror.json`), «Start auf Port 8768.bat» statt «… 8766» (`update.gd GONE_FILES`
  löscht die alte nach dem Update).
- `export_presets.cfg`: `debug/export_console_wrapper=2` (Windows) → `MoveEyeSim3D.console.exe`; simpack.sh packt sie mit.
- `main.gd _grafik_keep`: `--grafik …` gilt nur für diesen Start (gespeichert bleibt die eigene Wahl).
- `inhalte.gd _img_job`: in der .exe (ohne Kompression) Fotos höchstens 1024 px (`TEX_MAX_EXE`), HDRI höchstens 2048 breit
  (`HDRI_MAX_W_EXE`); im Editor wie bisher 2048 px + S3TC und `HDRI_MAX_W`.
- Ports: Tabelle `schnittstelle.json «_ports»`, geprüft in MoveEye 558 `ports_check` und `schnittstelle.gd _ports_cmp`.
  `game.gd game_ports()`; MoveEye 300 `SIM_SCAN_PORTS` sucht auch 8775 / 8785 / 8795.

## NEU in 3.16.0 (MoveEye 3.16.0): Bergtal wie auf den Fotos des Besitzers (`bergtal_landschaft.gd`)

- `bergtal_landschaft.gd` (neu): Kalkfels mit Grasbändern und Schuttkegeln, Karstweide, Felszähne, Legföhren, Alpenrosen
  (Hoch); `bergtal.gd`, `bib_berg.gd`; Shader `bergsee.gdshader` (neu, Smaragd, Ufer, Spiegelung), `bergtal_boden.gdshader`,
  `sky.gdshader` (Dunst, Quellwolken, Abendhimmel); `scenes.gd`: schlanke dunkle Fichten nur für die Szene bergtal.
  `_roads_and_trails` / `_road_flatten` unverändert.

## NEU in 3.15.2 (MoveEye 3.15.2): Vollbild-Bedienung in der Simulation (nur MoveEye)

- Simulator-Code unverändert. MoveEye 530: im Vollbild in der Simulation auch ◎, ⇆, 🚜 und Mover-Stick ausgeblendet.

## NEU in 3.15.1 (MoveEye 3.15.1): Live-Bedienung in der Simulation (nur MoveEye)

- Simulator-Code unverändert. MoveEye 530 / 536 / 138 / 570 / 595: in der Simulation Tempo, ⇆, 🚜, Mitte, Kalibrieren und
  Wegpunkte ausgeblendet (Web und Pi-Fenster), beim echten Live-Bild sichtbar; Simulations-Band sofort.

## NEU in 3.15.0 (MoveEye 3.15.0): Maggie sieht aus wie der Hund des Besitzers

- `maggie_hund.gd` `_maggie_koerper()`: baut Maggie nach der Grundform «dog» neu (andere Hunde unverändert): schlank,
  hochbeinig (Schulter ≈ 31 cm), Beine mit Gelenk (`legs[i][2]`), feste Kippohren, Schwanz aus 3 Teilen nach oben gebogen,
  Farben fest (Liste im Kopf der Datei: WEISS, BRAUN, NASENR, NASE, AUGE, GLANZ; 6 Materialien über `m.mat()`).
  Schnittstelle bleibt: `body_root` (scale 0.6, innen Knoten `maggie_koerper` in Metern), `head`, `tail`, `legs`.
  `freuen(sek)`: wedelt kräftig (Rätsel gelöst/Fund, Graben-Erfolg, Kristall); sonst läuft der Schwanz leicht mit.
  `_schwanz()` senkt beim Laufen den Körper um die Höhe der tiefsten Pfote (Pfoten bleiben am Boden).
- `actor.gd`: neues Feld `tail_wag` (≥ 0 = Ausschlag von aussen, −1 = wie bisher; nur Maggie setzt es).
- `zwei_bausteine.gd`: die übrigen Emoji (📸 🙌 💎) durch Text ersetzt.

## NEU in 3.14.0 (MoveEye 3.14.0): Geheimnisse und Action im Grossvater-Abenteuer

- `abenteuer_geheim.gd` (neu, `bergtal_abenteuer.gd` `geheim`): Steinmännchen mit Geheimwort, doppelter Boden, Licht auf der
  Nachtaufnahme, Nacht-Geräusche mit «Wer war es?»; `abenteuer_action.gd` (neu): ein Action-Teil pro Kapitel. Steht neben den
  Team-Bausteinen von 3.13 (Kapitelseite und Lager: beide). `devtool.gd`, `devtool_kontakt.gd`.
- `zwei_bausteine.gd`: Kategorie-Emoji (💎 🐾 🗿 👣 📖 📸 🤝) durch übersetzten Text ersetzt (Godot-Standardschrift ohne Emoji).

## NEU in 3.13.0 (MoveEye 3.13.0): Team-Bausteine zu zweit (`zwei_bausteine.gd`)

- `zwei_bausteine.gd` (neu, zehn Bausteine), `abenteuer_zwei_team.gd` (Karte des Grossvaters), `maggie_zwei_team.gd` (Maggie);
  eingehängt in `abenteuer_zweit.gd`, `bergtal_abenteuer.gd`, `maggie_zwei.gd`, `maggie_story.gd`.
- Konzept-Check: 🎮 in `abenteuer_zwei_team.gd` durch Text «(Controller)» ersetzt; die Kategorie-Zeichen 💎 🐾 🗿 👣 📖 in
  `zwei_bausteine.gd` sind noch Emoji (ob die Schrift sie hat, offen).

## NEU in 3.12.0 (MoveEye 3.12.0): Blinki ohne Sichtfächer

- Simulator `mehr_icons.gd`, `tour.gd`, `gamemore.gd`: Blinki ohne orangen Kegel, Stimmungszeichen (Ecken, Pfeil, Herz, Punkte)
  kurz in einer Sprechblase; MoveEye 589_blinki.py und 635_uebersetzungen_blinki.py ebenso. Logo und Fensterkopf unverändert.

## NEU in 3.11.1 (MoveEye 3.11.1): OSM-Kacheln wieder sichtbar (nur MoveEye)

- Simulator-Code unverändert. MoveEye 530 / 540: Kachel-Bilder mit `referrerPolicy = "origin"` (die Seiten bleiben
  `Referrer-Policy: no-referrer`, 550) – OSM blockiert Kacheln ohne Referer («Access blocked … 403»).

## NEU in 3.11.0 (MoveEye 3.11.0): Maggie zu zweit (`maggie_zwei.gd`, `zweit_bild.gd`)

- `maggie_zwei.gd` (neu): 1 oder 2 Spieler, Rolle (zwei Wanderer / Spieler 2 ist Maggie), Teamrätsel je Region, Partner rettet;
  `zweit_bild.gd` (neu): Bildschirm geteilt / gemeinsam; `maggie_story.gd`, `maggie_hund.gd`, `geschichten.gd`, `padmap.gd`
  (Controller von maggie_zwei, ausserhalb des mit MoveEye 542 verglichenen JS-Blocks).
- Konzept-Check: `abenteuer_zweit.gd` ohne die Emoji 🎮 / ⌨ (Text «Controller» / «Tastatur», wie maggie_zwei).

## NEU in 3.10.1 (MoveEye 3.10.1): Vorführung – «Spiel-Knöpfe zeigen»

- `maggie_vorfuehrung.gd`, `devtool_vorfuehrung.gd`: Schalter «Spiel-Knöpfe zeigen» (ab Werk aus), die Knöpfe bleiben sichtbar
  und leuchten beim Druck des Autopiloten auf; `maggie_story.gd`, `schnittstelle.json`.

## NEU in 3.10.0 (MoveEye 3.10.0): Vorführmodus «Maggie»

- Simulator: Vorführung (Entwickler) – Maggie spielt sich selbst (ganz ≈ 2 h / Kurzfassung ≈ 15 Min.), Kamerawechsel,
  Untertitel, Erzählerstimme, eigener Spielstand, Autopilot meldet Hänger; neue /control-Aktion (schnittstelle.json 34).
  MoveEye: Teil `639m_vorfuehrung.py` (Vollbild /sim/vorfuehrung im Browser, Steuerung Pause/Kapitel).
- Erste zweistellige Mittelzahl: 3.10.0 > 3.9.x überall numerisch geprüft (versionen.py/gd, sim_vkey, Web vnum, sort -V).

## NEU in 3.9.2 (MoveEye 3.9.2): Start-Absturz behoben (Foto-Inhalte)

- `inhalte.gd`: Foto-Inhalte erst anwenden, wenn die Welt steht (vorher während der Update-Suche → Absturz unter Windows);
  Absturz-Schutz beim Einlesen (nächster Start ohne Fotos, Hinweis in der Statuszeile); `main.gd` Startoption `--no-inhalte`;
  `fauna.gd`.

## NEU in 3.9.1 (MoveEye 3.9.1): Diebstahl-Kartenlink, überall «Mover»

- MoveEye: Kartenlink vollständig in jeder Diebstahl-Meldung, Sabotage mit letzter GPS-Position (635b, 579a), «Mover» in
  Web/Fenster/Übersetzungen (538, 542, 549, 597, 600, 623, 628). Simulator: `padmap.gd`; Spielart «Verstecken mit dem Mover»
  (`gamewiz.gd`, `main.gd`, `game.gd`, Übersetzungen) – interne Schlüssel (`seek`, `rover`) unverändert.

## NEU in 3.9.0 (MoveEye 3.9.0): Hospiz – Knopf «Ohne Passwort starten», eine Regel für alle Wege

- `bergtal_horror.gd`: eine Prüfung für Passwort / Knopf am Simulator (auch «Weiterspielen» über /control, Kapitel-Sprung),
  Knopf «Ohne Passwort starten» (nicht im Kinder-Modus, Warnung und Widmung bleiben); `geschichten.gd`, `net.gd`,
  `devtool_kapitel.gd`. Tests: `werkzeuge/hospiz_test.gd` (headless, in der Release-Kette), `werkzeuge/hospiz_test.py` (live).

## NEU in 3.8.0 (MoveEye 3.8.0): MoveEye-Datei verkleinert (Zusatzdatei)

- MoveEye: grosse Literale in `moveeye_daten_X_Y_Z.zip` (bauen.py, Teile 012 / 397), Brücke 3.0.2 dauerhaft (`"bridge": true`),
  versions.json mit signiertem `"data"`-Eintrag. Simulator: `mwpc.gd` – der Prüfstand kopiert die ZIP neben der .py mit.

## NEU in 3.7.1 (MoveEye 3.7.1): Maggie – Pfeil und Dauer

- `maggie_story.gd`, `maggie_hund.gd`, `maggie_welt.gd`, `maggie_helfer.gd`, `maggie_gefahr.gd`: Pfeil zeigt auf die Stationen,
  pro Region 3 Rastplätze und 4 Rätsel (≈ 25–28 Min.), Rastplatz-Anzeige, Tipps verschwinden wieder. Spieltest-Haken erhalten.

## NEU in 3.7.0 (MoveEye 3.7.0): Simulator-Menüs aufgeräumt (Menü A)

- `main.gd` (Bedienfeld): «Einfach» 61 statt 101 Einträge, Besuch → Menschen / Tiere mit Unterkarten, doppelte Regler
  zusammengelegt (Tropfen, Scheinwerfer, Jahreszeit, Tagesablauf), Prüfstand und Rückmeldung nur an einem Ort, «Mover» /
  «Patrouille» einheitlich, ein Testen-Symbol, Foto-Regler grau ohne Foto; alte Steuerbefehle bleiben. Dazu `toolbar.gd`,
  `quick.gd`, `mehr.gd`, `kids.gd`, `fotomodus.gd` u. a.; MoveEye 139, 470, 540.

## NEU in 3.6.2 (MoveEye 3.6.2): Fehlerkorrekturen MoveEye (nur MoveEye)

- Simulator-Code unverändert. MoveEye: 060, 130, 139, 180, 232 (`thermal_ai_checked`, Signatur `veto=(), ai=None` neben
  E1 `thermal_vehicle_step`), 410, 417, 635a, 635b, 639i; `bauen.py` bricht über 8 MiB ab und warnt ab 7,5 MiB.

## NEU in 3.6.1 (MoveEye 3.6.1): Sicherheit und Fehler im Simulator

- `net.gd`: gefährliche /control-Befehle (werk reset, spieltest clear, set_password) und /dev/… nur von diesem PC oder vom
  verbundenen MoveEye (sonst `--fernsteuerung-offen` / `MWSIM_FERNSTEUERUNG_OFFEN=1`). Hospiz-Rätsel und Maggie-Bild pro
  Spielstand (`spielstand.gd`, `horror_raetsel.gd`, `geschichten.gd`), Kapitel-Sprung ohne echten Spielstand
  (`devtool_kapitel.gd`). `werk.gd`: sicherer Neustart, `KEEP_COPIES` 3, `parcours/lernbilder/` in KEEP.

## NEU in 3.6.0 (MoveEye 3.6.0): Feste Fehl-Personen (nur MoveEye)

- Simulator-Code unverändert. MoveEye: neue Teile `418_feste_fehlperson.py` (Personen-Kasten, der sich nie bewegt → Karte
  «ignorieren?», Kopf folgt nicht; warme Motoren keine Person; KI-Tier bleibt Tier), `599f_fenster_fehlperson.py`,
  `639l_uebersetzungen_fehlperson.py`; 232, 410 (`veto_` neben dem Kriech-Block von 418k), 550.

## NEU in 3.5.0 (MoveEye 3.5.0): Kriechende nachts, KI-Lupe weit (nur MoveEye)

- Simulator-Code unverändert. MoveEye: neue Teile `418k_kriechende_nacht.py` (Voralarm «⚠ Etwas Grosses am Boden», nach 6 s
  «Person? (kriecht)»; Fuchs/Igel nicht), `418z_ki_zoom_weit.py` (KI-Lupe auch für kleine, weite Bewegungen, nicht bei
  starkem Wind), `639x_uebersetzungen_kriechende.py`; 180, 410.

## NEU in 3.4.0 (MoveEye 3.4.0): Nebel-Modus und Dämmerung/Wind (nur MoveEye)

- Simulator-Code unverändert. MoveEye: neuer Teil `411_nebel_daemmerung.py` (Nebel erkennen, Kontrast, mehr Wärmebild,
  Hinweis «🌫 Nebel», kein «Kamera verdreht» im Nebel; Dämmerung/Wind: 2–3 Treffer in Folge), `639k_uebersetzungen_nebel.py`;
  060, 066, 180, 232, 410, 530, 540, 570.

## NEU in 3.3.0 (MoveEye 3.3.0): Roter Faden (`geschichten_faden.gd`)

- `geschichten_faden.gd` (neu): die beiden Geschichten kennen sich (Ruedi, Anna, Sepp, Vrenis Käse, Wanderbuch im Finale,
  Kapelle auf der alten Karte), Abzeichen «Beide Geschichten geschafft». Stand pro Spielstand in
  `user://spielstand/<n>/faden.json`, dazu Maggies eigene Datei dieses Platzes (`spielstand.gd path_maggie`).

## NEU in 3.2.0 (MoveEye 3.2.0): Statisten (`statisten.gd`)

- `statisten.gd` (neu): Hintergrund-Leute mit Zielen (Bank, Brunnen, Hütte, Aussicht), Tätigkeiten, Gruppen, grüssen,
  weichen aus, gehen abends heim (bei Regen schneller), halten in Spielmodi Abstand zu Rätseln und Gefahren
  (`bergtal_abenteuer.gd`); Menge wenig / normal / belebt. `actor.gd`, `figur_paket.gd`, `main.gd` angepasst.

## NEU in 3.1.0 (MoveEye 3.1.0): Kurze Push-Nachrichten (nur MoveEye)

- Simulator-Code unverändert. MoveEye: neuer Teil `635b_push_kurz.py` (ein Aufbau für alle Meldungen: Titel mit Symbol,
  eine Zeile, Bild; «🛡 Schutz ein»; im Simulator nur Alarme, Info per Schalter unter Push → Erweitert), 060, 130, 531a, 571a.

## NEU in 3.0.2 (MoveEye 3.0.2): Angleichungen

- `main.gd`: «Nur Gruppen» wie in MoveEye (Gruppen offen, Themen zu). `abenteuer_figuren_daten.gd`: Anna ist Betreuerin der
  Hütte, Sepp spricht passend zur gewählten Jahreszeit.

## NEU in 3.0.1 (MoveEye 3.0.1): Lektorat der Geschichten-Texte

- Texte in `maggie_*.gd`, `bergtal_abenteuer*.gd`, `abenteuer_figuren_daten.gd`, `bergtal_erleben_b.gd`, `entdecken.gd`,
  `spielbereich.gd` und `i18n/texte.json` überarbeitet; Titel überall «Die Karte des Grossvaters».

## NEU in 3.0.0 (MoveEye 3.0.0): Gemeinsame Versionsnummer

- MoveEye und MoveEye Sim haben ab jetzt dieselbe Nummer X.Y.Z (neue Funktion = Y+1, Fehlerkorrektur = Z+1). `version.json`
  mit Brücke `"version": "3D-5.0.0"` + `"ver": "3.0.0"` (geschrieben mit `werkzeuge/versionen.py --sim-json`).

## Versionsnummern (Paket «Versionierung 3.0.0», umgestellt mit dem Release 3.0.0)

Ab **3.0.0** haben MoveEye und der Simulator **dieselbe Nummer** («MoveEye 3.0.0» / «MoveEye Sim 3.0.0») und werden immer
zusammen veröffentlicht; `VERSION` in `scripts/main.gd` ist dann `"X.Y.Z"` (vorher `"3D-A.B"`). Vergleich und Anzeige nur
über `scripts/versionen.gd` (`key`, `newer`, `label`, `legacy`). **Brücke:** alte Simulatoren (bis 3D-4.8x) lesen in
`version.json` nur `version` – dort steht darum `3D-(X+2).Y.Z` (3.0.0 → `3D-5.0.0`), die echte Nummer in `ver`.
`version.json` nur mit `python3 werkzeuge/versionen.py --sim-json X.Y.Z "Notiz"` schreiben, danach `--pruefen`.
Regeln und Ablauf: CLAUDE.md, Abschnitt «Versionierung».

## NEU in 3D-4.85 (MoveEye 2.98.116): Fenster «Spielen» mit Geschichten (`geschichten.gd`)

- `geschichten.gd` (neu): Regal mit Geschichten-Karten (Die Karte des Grossvaters = Bergtal-Abenteuer, Maggie, Hospiz nur
  Besitzer mit Schloss, Teil 2 gesperrt), gleicher Start (Spielstand → Figur → Schwierigkeit/Jahreszeit); `spielbereich.gd`
  mit Kopfzeile Stufe/Spielstand/Weiterspielen und «Entdecken»; Abzeichen im Entdeckungsbuch (`entdecken.gd`).
- MoveEye: Reiter «Spielen» gleich aufgebaut (639i, 139; Bild `/sim/story_pic`), `net.gd`/`schnittstelle.json` angepasst.

## NEU in 3D-4.84 (MoveEye 2.98.115): «Beim Start: Nur Gruppen» (MoveEye und Simulator)

- `main.gd`: Einstellungen öffnen beim Start in «Nur Gruppen», Schalter «Beim Start: Nur Gruppen» (ab Werk ein); aus =
  die eigenen auf-/zugeklappten Menüs kommen zurück.
- MoveEye: Schalter `ui_start_groups` (020, 530, 470, 550, 570), neuer Teil `639j_nurgruppen.py` (Übersetzungen,
  Anleitung); Pi-Fenster: drei Aufklapp-Knöpfe in Reihenfolge und Symbolen wie im Web.

## NEU in 3D-4.83 (MoveEye 2.98.114): Werkseinstellungen (`werk.gd`)

- `werk.gd` (neu): Mehr → «⚠ Auf Werkseinstellungen zurücksetzen …» (nur Besitzer, Wort wie MoveEye FACTORY_WORDS), Kopie
  nach `user://werk_kopie/`, Löschen beim nächsten Start in `main._ready` (apply_pending). `KEEP` behält u. a.
  Horror-Passwort (nur Hash), `simulator_sprache.json` (wie MoveEye), heruntergeladene Inhalte, Entwickler-/Prüfdaten.

## NEU in 3D-4.82 (MoveEye 2.98.113): Abenteuer A6 (`spielstand.gd`, `abenteuer_stimme.gd`, `abenteuer_blinki.gd`)

- `spielstand.gd` (neu): 3 Familien-Spielstände, Autosave an Hütte und Lager, «Weiterspielen»; gemeinsames Level für
  Abenteuer, Spielbereich und Entdecken (`entdecken.gd`, `spielbereich.gd`).
- `abenteuer_stimme.gd` (neu): Tagebuch vorlesen (TTS) – `project.godot` `[audio] general/text_to_speech=true`.
- `abenteuer_blinki.gd` (neu): Blinki-Tipps. `bergtal_abenteuer.gd`: Kamerafahrt beim Kapitelstart, Jahreszeit wählbar,
  Kinder-Modus (Leicht, keine Gefahren, kein Hunger), Seite zu Teil 2 nach Kapitel 5.

## NEU in 3D-4.81 (MoveEye 2.98.112): Kleidung nach Jahreszeit (`kleidung.gd`)

- `kleidung.gd` (neu, `stufe(main)`): Winter / Nacht / Berg / Regen → lang mit Jacke, Sommer gemischt. `waerme.gd`
  `cloth_level(amb, variant, stufe)` und Haut wärmer als Stoff; `figur_paket.gd` ohne durchscheinende Beine; `actor.gd`,
  `figur.gd`, `menschen.gd`, `simreal.gd` angepasst.

## NEU in 3D-4.80 (MoveEye 2.98.111): Ein «Entwickler» (`devtool_schalter.gd`)

- `devtool_schalter.gd` (neu): Reiter «Schalter» im Fenster Mehr → Entwickler (Prüfstand, Störungen testen, Diagnose-Paket).
  Die Bedienfeld-Karte «Entwickler» (`main.gd`) öffnet nur noch dieses Fenster; Spieltest-Schalter nur noch einmal
  (`spieltest.gd`, `devtool_extra.gd`, `mehr.gd`).

## NEU in 3D-4.79 (MoveEye 2.98.110): «Maggie und der Bergkristall» (`maggie_*.gd`)

- `maggie_story.gd` (Rahmen, `main.maggie`), `maggie_welt.gd` (4 Regionen), `maggie_hund.gd` (S2: Maggie, Rätsel),
  `maggie_gefahr.gd` (S3: böse Tiere, Gruppe `maggie_boese`), `maggie_helfer.gd` (Eule, Steinbock, Murmeltier, Fuchs).
- `main.gd`: `spieltest` und `maggie` werden nebeneinander angelegt.
- Spieltest-Haken (`Spieltest.ereignis("maggie", …)`): `start` + `ort` (Region gestartet), `ende` (Region fertig),
  `erwischt`, `fortschritt` (Rätsel gelöst, maggie_hund), `hilfe` (Eule). Kein `tipp`: Maggie hat keinen Tipp-Knopf, und
  `story.tipp()` zeigt alle Hinweise (auch Erfolgsmeldungen) – das würde falsch zählen.

## NEU in 3D-4.78 (MoveEye 2.98.109): Kamera für Sprung und Kontaktbogen (`devtool_kamera.gd`)

- `devtool_kamera.gd` (neu): sucht freie Sicht (eigene Strahlen gegen Gelände, Wasser, Dinge), Augenhöhe, bevorzugte
  Blickrichtung der Aussichtspunkte; Lite über `Quality.lite()` (keine eigene Abfrage mehr). Eingebunden in `devtool.gd`
  und `devtool_kontakt.gd`. 38 von 55 Problem-Orten gut, Schluchten bleiben schwierig.
- `i18n/texte.json`: Suchwort «höhle» aus `DEEP` (kein sichtbarer Text) mit Übersetzung, damit sim_texte 0 Lücken meldet.

## NEU in 3D-4.77 (MoveEye 2.98.108): Spieltest-Assistent (`spieltest.gd`, `devtool_spieltest.gd`)

- `spieltest.gd` (neu): beobachtet alle Spielmodi, Smiley-Frage nach jeder Runde, Vorschläge, «ZIP für Claude»;
  Entwickler → Spieltest (`devtool_spieltest.gd`, `devtool_extra.gd`). world_reply «spieltest» (schnittstelle.json, 37 Felder).
- MoveEye `quelle/635a_spieltest.py` (neu, 350): Spieltest-Meldungen über den Haupt-Push, nur mit Schalter (Standard aus).

## NEU in 3D-4.76 (MoveEye 2.98.107): Weltfehler Bergtal, Rest (K3)

- `bergtal.gd`, `bergtal_orte.gd`, `bergtal_erleben_a/b.gd`, `bib_berg.gd`, `bib_objekte.gd`, `scenes.gd`, `kompakt_dorf.gd`,
  `shaders/bergtal_boden.gdshader`: Innenräume ohne Gras/Bäume, Sennerei mit Dach, keine Geländelöcher, Steinbrücke, runde
  Tarnwiese, Arvenhain, Herbstblumen, Gletscherspalten und Felsen auf dem Boden. K2 (`_roads_and_trails`, `_road_flatten`)
  unverändert.

## NEU in 3D-4.75 (MoveEye 2.98.106): Abenteuer-Pakete verbunden (A1–A5)

- `abenteuer_bestenliste.gd` mit A1 verbunden (Wertung, Sammlung, Wildkamera – keine Stubs mehr), A4-Tausch nach den
  A2-Wunschlisten, Wildhüter-Aufträge erkennen A1-Fotos.
- Entscheid des Besitzers: nur Grossvaters Feldstecher; Seil / Ersatzteil je ein Fundort (zweiter nur auf Leicht); Hilfe-Stufe (A3)
  = Schwierigkeit (eine Wahl), auf Mittel «Tipp jetzt».

## NEU in 3D-4.74 (MoveEye 2.98.105): Weltfehler Bergtal / Pfadilager (`bergtal.gd`, `kompakt_pfadi.gd`)

- `bergtal.gd`: Passstrasse auf dem Gelände (runde Kehren, nichts schwebt), Bergdorf auf Strassenhöhe, ebene Parkplätze.
- `kompakt_pfadi.gd`: keine Tanne mehr vor MoveEye beim Standort Zelte.

## NEU in 3D-4.73 (MoveEye 2.98.104): MoveEye im Abenteuer (`abenteuer_moveeye.gd`, Paket A1)

- `abenteuer_moveeye.gd` (neu, `bergtal_abenteuer.gd` `a1`): Lager bewachen / Wildkamera am Wildwechsel, Fuchs am Proviant,
  Hinweis-Aufnahme (Licht am Berg), Aufnahmen auswerten, Sammlung 7 seltener Tiere, `foto_wertung()`; Luchs in `bergtal.gd`,
  Murmeltier/Steinadler/Bartgeier in `waerme.gd`. Steht neben A2 `a2`.
- MoveEye 579b `NACHT_CAUSES` + 599e: neue Ursachen lynx/ibex/marmot/eagle/vulture/light und die älteren chamois/cow/hare/
  stoat/deer/rockfall/storm mit Übersetzungen (vorher roh angezeigt).
- Offen: `abenteuer_bestenliste.gd` (A5) nutzt für Tiere, Foto-Wertung und Wildkamera noch die Stubs (TODO A1).

## NEU in 3D-4.72 (MoveEye 2.98.103): Leben im Ferienpark (`ferienpark_leben.gd`)

- `ferienpark_leben.gd` (neu): Tagesablauf nach Uhrzeit (Grillabend mit Glut im Wärmebild, WC-Gänge, Jogger, Bäcker) und
  3 Aufgaben mit MoveEye (Kind finden, Velo-Dieb, Zeltwache) unter Spiel → Entdecken (Experte).
- `erlebniswelt.gd`: der Rahmen-Abgleich ist jetzt gemeinsam (Erlebnisse und Ferienpark-Aufgaben); `ferienpark.gd`,
  `szenenplus.gd`, `waerme.gd`, `main.gd` angepasst.

## NEU in 3D-4.71 (MoveEye 2.98.102): Tiere im Schlafzimmer (`zimmertiere.gd`)

- `zimmertiere.gd` (neu): Hamster im Laufrad, Wellensittich im Käfig, Hauswinkelspinne (Wand/Decke, seilt sich nachts vor
  die Linse ab); `lens.gdshader` neuer Block `spider` (Uniform `spider`, 0 = Block übersprungen); Wärme in `waerme.gd`.

## NEU in 3D-4.70 (MoveEye 2.98.101): Figuren, Gespräche, Nebenaufgaben (`abenteuer_figuren.gd`, `_daten`)

- `abenteuer_figuren.gd` / `abenteuer_figuren_daten.gd` (neu, `bergtal_abenteuer.gd` `a2`): Leute im Tal, Gespräche mit
  Antwortwahl und Gedächtnis, mit dem Hut mehr; Nebenaufgaben. Steht neben A3 `raetsel` und A5 `zweit`.
- Schalter «Test: Hut des Grossvaters tragen» auf der Kapitelseite entfernt (A3 liefert den Hut); für Tests bleibt
  `/control abenteuer a2 {sub: hut}`.

## NEU in 3D-4.69 (MoveEye 2.98.100): Abenteuer-Rätsel (`abenteuer_raetsel.gd`)

- `abenteuer_raetsel.gd` (neu, `bergtal_abenteuer.gd` `raetsel`): Peilung, Polarstern, 10 Tagebuchseiten, Gegenstände des
  Grossvaters, Wege freischalten, 6 Abzeichen, Hilfe-Stufen. Steht neben A5 `zweit` (Variable, Malen, `state()` → `a3`).
- MoveEye 2.98.100: erste dreistellige Patch-Nummer – bauen.py, `_vkey`, Manifest, Web-`vnum`, `sort -V` vergleichen numerisch.

## NEU in 3D-4.68 (MoveEye 2.98.99): Rätsel im Hospiz (`horror_raetsel.gd`)

- `horror_raetsel.gd` (neu, über `bergtal_horror.gd` `raetsel`): pro Kapitel ein Rätsel (Schlüssel, Zahlenschloss, Uhrzeit),
  Lösung nur auf den MoveEye-Aufnahmen, Hinweis-Knopf, unter 25 % Schreck keine Schreckmomente; Befehle `r_*`.
  Passwortschutz, Widmung und Warnung unverändert.

## NEU in 3D-4.67 (MoveEye 2.98.98): Entwicklertool Teil 3 (`devtool_extra.gd`, `_notizen`, `_kontakt`, `_kapitel`)

- Notizen an Claude (mit Bild, ZIP-Export), Kontaktbogen (alle Orte einer Welt), Kapitel-Sprung in einem Test-Spielstand.
- `devtool.gd`: Teil 2 (`eb()`, Ebenen) und Teil 3 (`extra`) hängen nebeneinander in `_build`, `control` und `_draw`.

## NEU in 3D-4.66 (MoveEye 2.98.97): Abenteuer zu zweit (`abenteuer_zweit.gd`, `abenteuer_bestenliste.gd`)

- `abenteuer_zweit.gd` (neu): Spielarten gemeinsam / Rollen / Wettrennen, geteilter Bildschirm (wird eins, wenn beide nah
  sind), Handy-Begleiter per QR.
- `abenteuer_bestenliste.gd` (neu): Familien-Bestenliste (`user://bergtal_abenteuer/familie.json`). `hat()` nutzt jetzt
  `preload` von `abenteuer_inventar.gd` (A4) statt Laden zur Laufzeit. Offen (TODO A1): seltene Tiere, Foto-Wertung,
  Wildkamera – kommen mit dem MoveEye-Lager-Paket.

## NEU in 3D-4.65 (MoveEye 2.98.96): Entwicklertool Teil 2 «Regler + Ebenen» (`devtool_ebenen.gd`)

- `devtool_ebenen.gd` (neu): Schnellregler als Spiegel der Bedienfeld-Regler (Uhrzeit, Wetter, Jahreszeit, Grafik), Ebenen
  Sichtfeld / Wege / Startpunkte / Auslöser / Lampen in 3D und auf der Karte; `/control dev layer|set|regler|parts`.
- `i18n/texte.json`: Eintrag «klar» (Wetter-Auswahl, main.gd `options`) von Hand ergänzt – sim_texte findet ihn nicht im Code
  (Zeile «nicht mehr im Code»), `--aufraeumen` würde ihn entfernen.

## NEU in 3D-4.64 (MoveEye 2.98.95): Wärmebild-Tier, «Person?», «Höhe der Kamera»

- MoveEye (232, 180, 410, Selbsttest 417): Wärmebild-Tier nur bei flacher Form (h/b ≤ 0.8); «Person?» bei flacher Box +
  KI ≥ 0.15 + Bewegung/Wärme (`weak_person_feed`, Zähler `person_maybe`). Feld «Höhe der Kamera (m)» in Platz einrichten
  (317, 537, 582); die Simulator-Stange hat Vorrang, solange verbunden.
- Simulator: «Stange» heisst «Höhe der Kamera» (toolbar, explore, fotomodus, padmap, tour; T.t-Übersetzungen).

## NEU in 3D-4.63 (MoveEye 2.98.94): Abenteuer-Rucksack (`abenteuer_inventar.gd`, `abenteuer_rucksack.gd`)

- `abenteuer_inventar.gd` (neu): gemeinsames Inventar (hat / gib / nimm / anzahl / gewicht), mit dem Rucksack verbunden.
- `abenteuer_rucksack.gd` (neu): Essen und Trinken mild (nur langsamer, nie Spielende), Quellen, Kochen in der Hütte,
  Ausrüstung finden (Kompass, Stirnlampe als Licht, Feldstecher, Seil), Tausch-Fenster ohne Geld; eingebunden in
  `bergtal_abenteuer.gd`. Texte in `i18n/texte.json` (sim_texte nach dem Merge neu gelaufen, 0 Lücken).
- Nicht live geprüft: Kochen, Quelle, Stirnlampe als Licht, Lite.

## NEU in 3D-4.62 (MoveEye 2.98.93): Entwicklertool Teil 1 (`devtool.gd`)

- `devtool.gd` (neu): Fenster Mehr → Entwickler (nur Besitzer) mit Übersichtskarte aller Welten und Orte (`explore.gd`
  `alle_orte()`), Klick = hinspringen, Flugkamera (W A S D, Esc zurück); `/control dev`. Anpassungen in `mehr.gd`,
  `padmap.gd`, `main.gd`; Texte in `i18n/texte.json` (sim_texte nach dem Merge neu gelaufen, 0 Lücken).

## NEU in 3D-4.61 (MoveEye 2.98.92): Kriechende Paket-Figuren (`figur_paket.gd`)

- `figur_paket.gd`: die Bezugshaltung (Grundpose) der Paket-Figuren wird gerade gerichtet – kriechende und liegende Figuren
  liegen flach (Kopf nicht mehr im Boden, Fuss nicht in der Luft), Arme bei Winken / Handy unverändert.

## NEU in 3D-4.60 (MoveEye 2.98.91): Simulator-Sprachen Schritt 2 (`i18n/texte.json`)

- Die 231 fehlenden Übersetzungen (en/fr/it/rm) ergänzt, nur `simulator3d/i18n/` (texte.json, abdeckung.txt).
  `werkzeuge/sim_texte.py --pruefen` meldet jetzt 0 Lücken (neue Basis 0 statt 231). Rätoromanisch noch nicht von
  Muttersprachlern geprüft.

## NEU in 3D-4.59 (MoveEye 2.98.90): Schwachlicht-Hysterese in MoveEye, nur noch eine Exe im ZIP

- Simulator-Code unverändert. MoveEye (Teil 410 `_lowlight_decide`): Helligkeit 10 s Median, Aus erst über Schwelle +
  `lowlight_gap`, Wartezeit `lowlight_hold` (Regler in der Gruppe Schwachlicht).
- ZIP ohne die Übergangs-Kopie `MotionWatch3D.exe` (simpack.sh TRANSITION=0 ist jetzt Vorgabe). `update.gd`
  `old_name_forward` / `remove_old_name_files` bleiben für Installationen, die die alte Datei noch haben.

## NEU in 3D-4.58 (MoveEye 2.98.89): Foto-Modus (`fotomodus.gd`)

- `fotomodus.gd` (neu, über `zwilling.gd`): Foto als Kugel um die Kamera, Horizont/Höhe/Neigung, Farbanpassung der Figuren
  (camfx.gdshader `foto_*`, eigene Teile getrennt vom Weitwinkel und camphys), Maske «Vorne malen» (fotomaske/fotowelt, foto.gdshaderinc).
  `before_capture` vor wetter und camphys.

## NEU in 3D-4.57 (MoveEye 2.98.88): Echte Oberflächen und Himmel (`inhalte.gd`, CC0-Paket)

- `inhalte.gd` (neu): lädt `inhalte/katalog.json` (Paket `pakete/MoveEye_Inhalte_F2.zip` von raw.githubusercontent.com mit
  SHA-256, sonst Einzeldateien) nach `user://inhalte/`; Shader grass/sky/flecken. Aus in Lite und im Prüfstand (`--quality`).
  Quellen: `CREDITS.md`. Das Paket enthält 6 der 11 Inhalte; die übrigen lädt der Simulator einzeln von den Quellen.

## NEU in 3D-4.56 (MoveEye 2.98.87): Figuren-Paket und Wind (`figur_paket.gd`, `wind_fx.gd`)

- `figur_paket.gd` (gleiche Schnittstelle wie figur.gd; Paket `pakete/figuren_v1.zip` mit `.gdignore` → nicht im Export,
  Download von raw.githubusercontent.com/…/main/simulator3d/pakete/figuren_v1.zip mit SHA-256), `werkzeuge/figuren_paket.py`.
  Lizenz: LIZENZEN.md (Quaternius, CC0). `wind_fx.gd` + Shader grass_wind / tent_wind / foliage (`gust_amt`).
- Bekannt: Kriechen mit Paket-Figuren 1/4 erkannt (Ringfiguren 4/4).

## NEU in 3D-4.55 (MoveEye 2.98.86): Grafikstufe «Hoch» (`grafik_hoch.gd`, `quality.gd`)

- `grafik_hoch.gd` (neu, Forward+/Vulkan, nur Godot-Bordmittel); `quality.gd` MODES (auto, lite, normal, hoch), eine Wahl
  `grafik_mode`, Einzelheiten Experte. Rückfall auf Normal, wenn Vulkan fehlt oder Hoch zu langsam ist.

## NEU in 3D-4.54 (MoveEye 2.98.85): Spielbereich «Spielen» (`spielbereich.gd`, MoveEye 639i)

- `spielbereich.gd` (neu): Startbildschirm «Spielen» (Kapitel, Entdeckungen, Abzeichen, Stufe, Blinki), Kachel ⭐ in `quick.gd`,
  Steuerung `{"action":"spielbereich"}`. MoveEye 639i: Web `/play` unter Mehr (bis der Besitzer über einen 7. Reiter entscheidet),
  im Fenster Knopf «⭐ Spielen» in der Leiste von Mehr (572).

## NEU in 3D-4.53 (MoveEye 2.98.84): Servo-Mechanik MG90S (`servo.gd`)

- `servo.gd` (neu): MG90S-Modell pro Achse (Tempo, Spiel, Nachschwingen, Strom, 5-V-Einbruch), Kopfbewegung in `main._process`,
  Störungen über `simint.gd`. Steuerung `{"action":"servo","do":"info|set|sim"}`. Lite: nichts abzuschalten.

## NEU in 3D-4.52 (MoveEye 2.98.83): PIR AS312, Mikrofon und Umgebungsgeräusche (`pir.gd`, `mikrofon.gd`)

- `pir.gd` (AS312: Fächer, Reichweite nach Temperatur, Fehlauslösung), `mikrofon.gd` + `mikrofon_*.gd` (Pegel, Umgebungsgeräusche),
  `simint.gd`; Feld `mic` (schnittstelle.json). MoveEye 558p (Mithören im Simulator), 250/350/530/550/570.
  `mikrofon._lite()` = `Quality.lite()`.

## NEU in 3D-4.51 (MoveEye 2.98.82): Wetter physikalisch (`wetter.gd`, `linse.gd`)

- `wetter.gd` (Regenstärke, Sicht, Bodennebel, Schnee, Linsenklima, Blitze; `sky_tick`, `before_capture` vor camphys) und
  `linse.gd` + Shader (Tropfen/Beschlag, Vierecke vor der Kamera: expo → camfx → Bodennebel → Linse → lens). Steuerung
  `{"action":"wetter"}`. Testlauf «wetter» (testrun.gd, pruefstand.py, von Hand). Lite: weniger Teilchen.

## NEU in 3D-4.50 (MoveEye 2.98.81): Kamera wie Camera Module 3 NoIR (`camphys.gd`)

- `camphys.gd` (neu): Belichtung, Verstärkung, Rauschen, NoIR-Farben, Unschärfe, Rolling Shutter; läuft in `_capture` nach
  `weit.before_capture` und setzt `distort` nicht für die Weitwinkel-Kamera (deren Fischauge bleibt). camfx.gdshader: eigene
  Uniforms getrennt von den Weitwinkel-Teilen. `ir_range` 10 m (vorher 14). Lite: Farbrauschen statt Flecken, kein Leuchten.

## NEU in 3D-4.49 (MoveEye 2.98.80): Gelände und Pflanzen (`gelaende.gd`, `vegetation.gd`)

- `gelaende.gd` (Relief, Wege, Sichtlinien `los`, Wolkenschatten), `vegetation.gd` (Bäume, Hecken, Gras/Blumen als MultiMesh);
  `main.hilly()` (statt nur `terrain`), `ground_y()`: zuerst `ground_fn`, dann Ort, dann Hügel. foliage.gdshader: Jahreszeit
  (`bare`, `blossom`) + Wolkenschatten (`cloud_amt`). Steuerung `{"action":"gelaende"}`. Lite: Gras/Blumen ausgedünnt.

## NEU in 3D-4.48 (MoveEye 2.98.79): Jahreszeiten (`jahreszeiten.gd`)

- `jahreszeiten.gd` (neu): Laub, Blüten, Blätter, Schnee, Bodennebel, Tageslauf, Belegung (`accept_visit`, `visit_factor`);
  `main.jahreszeit()`, Feld `season` in world_reply. Regler `jz_*`. Bergtal behält seine Berg-Jahreszeit (Juni = Frühling)
  über denselben Monat (`main.season`); eigener Schnee, der Winterschnee dieses Pakets ist dort aus.

## NEU in 3D-4.47 (MoveEye 2.98.78): Licht & Nacht (`licht.gd`)

- `licht.gd` (neu): Sonne, Dämmerung, Mond, Sterne, Lichtverschmutzung, Lampen, Blendung; `main.licht.lux_at(p)`, `main.licht.sky`,
  `night_level()` für `main.light_level`. sky.gdshader `star_vis` / `star_lim` (+ `milky` vom Bergtal). Feld `sky` in
  world_reply (schnittstelle.json; MoveEye liest es noch nicht). Teil «Licht & Nacht» in der Karte Szene. Lite: höchstens 4 Lampen, keine Schatten.

## NEU in 3D-4.46 (MoveEye 2.98.77): Fahrzeuge wie echt (`fahrzeuge.gd`)

- `fahrzeuge.gd` (neu): Tempo, Licht, Blendung (`_glare_tick`), Türen, Parkieren; Motorwärme aus `Waerme.engine()` (nur die
  Lampe mit eigenem Wert), läuft `waerme_welt`, macht diese die Motorwärme. Steuerung `{"action":"fahrzeuge"}`.
  Testlauf «Fahrzeuge in der Nacht» (testrun.gd, pruefstand.py, Workflow sonntags).

## NEU in 3D-4.45 (MoveEye 2.98.76): Tiere wie echt (`tiere.gd`, `fauna.gd`)

- `tiere.gd` (neu): Verhalten pro Art (auf actor.gd / simreal.gd / life.gd), Steuerung `{"action":"tiere","do":"info|spawn|threat|curl|pounce|car"}`.
  `fauna.gd`: Bodenvögel (Krähe, Elster, Möwe), Wärme über `Waerme.animal("bird")`. `actor.gd`: echte Grössen, Fell über
  `Waerme.animal()` (eigene Werte nur noch Rückfall). Lite: weniger Vögel, keine segelnden Möwen.

## NEU in 3D-4.44 (MoveEye 2.98.75): Wärmebild wie Thermal-90, Wärmetabelle (`thermsensor.gd`, `waerme.gd`)

- `thermsensor.gd` (Sensor-Modell Thermal-90), `waerme.gd` (Wärmetabelle: `Waerme.…` für Menschen, Tiere, Motoren, Feuer, Sonne),
  `waerme_welt.gd` (Oberflächen nach Sonne/Wetter, Auto-Motor); Shader `thermal*.gdshader` + `thermal_inc.gdshaderinc`.
  Neue Pakete mit eigenen Wärmewerten sollen `Waerme` nutzen. Lite: ohne Unschärfe, höchstens 8 Wärmebilder/s.

## NEU in 3D-4.43 (MoveEye 2.98.74): Einbruch-Abläufe (`einbruch.gd`)

- `einbruch.gd` (neu): 7 Abläufe mit Bewertung, Steuerung `{"action":"einbruch","do":"info|start|serie|stop|state|result"}`;
  im Nacht-Testlauf als Vorfall (`nachtlauf.register_kind`). `menschen._testing()` kennt `main.einbruch`. Lite: halb so oft prüfen.

## NEU in 3D-4.42 (MoveEye 2.98.73): Menschen-Verhalten (`menschen.gd`)

- `menschen.gd` (neu): Gangarten, Vielfalt, Gruppen, Tagesablauf, Schnittstelle für Szenarien (`main.menschen.spawn_kind`);
  Knöpfe `m_send_*` unter Besuch → Menschen schicken. `actor.gd`: Feld `hold_post`. Lite: `Quality.lite()`.

## NEU in 3D-4.41 (MoveEye 2.98.72): Pfadilager, Bergdorf, Hofladen, Festival (`kompakt*.gd`)

- `kompakt.gd` + `kompakt_pfadi.gd`, `kompakt_dorf.gd`, `kompakt_hof.gd`, `kompakt_festival.gd`, Shader `kompakt_ort.gdshader`;
  `worlds.gd` (Orte/Welt Festival), `bergtal.gd` (`place_c`: Mitte des Orts, MoveEye kann daneben stehen), `ferienpark.gd`.
  Regler `szene_spot` nur in diesen Orten («only»). Lite: `Bib.lite()` = `Quality.lite()` (`nl()` ≈ 35 %).

## NEU in 3D-4.40 (MoveEye 2.98.71): Horror-Modus «Das Hospiz» (`bergtal_horror.gd`)

- `bergtal_horror.gd` (neu): Passwort nur als gesalzener Hash (PBKDF2) in `user://bergtal_horror.json`, nie im Repo/Log;
  `{"action":"horror"}` (start nur entsperrt), Bilder `/horror_pic/<i>.jpg` (net.gd), Feld `horror` (schnittstelle.json),
  MoveEye 539a (Verlauf), 350.
- Einstieg nur über den 5. Platz der Stimmungswahl im Abenteuer (`mood_slot()` / `open_from_mood()`); Knopf unter «Szene» entfernt.

## NEU in 3D-4.39 (MoveEye 2.98.70): Bergtal-Abenteuer (`bergtal_abenteuer.gd`)

- `bergtal_abenteuer.gd` (Ablauf + Fenster) und `bergtal_abenteuer_daten.gd` (Stimmungen, Rucksack, Kapitel); Steuerung
  `{"action":"abenteuer","do":…}`, `busy_with`; Nacht über `nachtlauf.gd` (eigener Plan).
- Start als Schnellstart-Karte im Spiel-Assistenten (`gamewiz.gd`, `v` «abenteuer») statt Knopf in der Karte «Spiel».

## NEU in 3D-4.38 (MoveEye 2.98.69): Orte zum Erkunden im Bergtal (`bergtal_orte.gd`)

- `bergtal_orte.gd` (neu): Innenräume, Wasser, Grat, Geschichte; ersetzt in `bergtal.gd` die einfachen Gebäude (`REPLACES`,
  `orte.replaces()`), Steuerung `{"action":"bergtal","do":"orte"}`, Hooks `hospiz_door` / `hospiz_light` (für den Horror-Modus).
  Lite: `Bib.lite()` = `Quality.lite()`.
- Vignette 31 (Sennerei) nutzt den Käse im Gestell der Sennerei (`s.data["bt_dairy_cheese"]`), kein zweiter Käse mehr.

## NEU in 3D-4.37 (MoveEye 2.98.68): Erlebnisse im Bergtal 18–34, gemeinsame Basis (`bergtal_erleben_b.gd`, `bergtal_erleben_base.gd`)

- `bergtal_erleben_b.gd` (neu, Vignetten 18–34), Steuerung `{"action":"bergtal","do":"erleben_b"}`.
- Neu `bergtal_erleben_base.gd`: gemeinsame Hilfen, `_process`, Klasse `Vig` für Teil A und B (vorher doppelt, ~500 Zeilen);
  jeder Teil: `extends` Basis, `_part()`, `_make_vigs()`, `_register()`. Meta «be_y». Lite: `_lite()` = `Bib.lite()` = `Quality.lite()`.

## NEU in 3D-4.36 (MoveEye 2.98.67): Aussichtspunkte im Bergtal, Teil «Bergtal» in Szene (`bergtal_aussicht.gd`)

- `bergtal_aussicht.gd` (neu): Fernrohr, Panorama, Beobachten, MoveEye-Reichweite, Stimmungen (sky.gdshader `milky`),
  Karte aufdecken (minimap.gd), Wetter von weitem; Regler über `add_controls(main)`, Steuerung `{"action":"bergtal","do":"aussicht"}`.
  `_lite()` = `Quality.lite()`.
- main.gd: alle `bt_*`-Regler der Karte Szene im Teil «Bergtal» (GROUPS Szene), mit «only» nur im Bergtal (Fenster und MoveEye).

## NEU in 3D-4.35 (MoveEye 2.98.66): Erlebnisse im Bergtal 1–17 (`bergtal_erleben_a.gd`)

- `bergtal_erleben_a.gd` (neu): 17 Abläufe an den VIGNETTES-Plätzen von `bergtal.gd` (Hook `_erleben()`,
  `s.data["bt_erleben_a"]`), aktiv unter 60 m, versteckt über 220 m, bei Tests weg. Entdeckungen `berg.*` (18).
  Steuerung `{"action":"bergtal","do":"erleben","what":"info|where|go|state"}`. `_lite()` = `Bib.lite()` = `Quality.lite()`.

## NEU in 3D-4.34 (MoveEye 2.98.65): Welt «Bergtal» und Szenen zusammengefasst (`bergtal.gd`, `worlds.gd`)

- `bergtal.gd` + `bib_berg.gd` (erbt von Bib → `Quality.lite()`), Bodenshader `bergtal_boden.gdshader`, Karte mit Höhenlinien
  (`minimap.gd`). Regler `bt_*` mit `controls[…]["only"]`: nur im Bergtal (Jahreszeit, Schnellreise, Ereignisse auch in seinen Orten).
- `worlds.gd` (neu): alte Szenen sind Orte in Welten (`Worlds.world_of`, `is_place`, `solo`); `main.scene` bleibt die alte
  Kennung. Steuerung `{"action":"welt"}`, `{"action":"scenario","solo":true}`, Schalter `welt_solo`, Start `--solo`
  (Prüfstand). MoveEye 141 (Trainingsnacht allein), 551 (Name «Zuhause»). Details: REAL_BERGTAL, REAL_KONSOL.

## NEU in 3D-4.33 (MoveEye 2.98.64): Weitwinkel wie Gehäuse v5.2 (`weitwinkel.gd`, `camfx.gdshader`)

- `weitwinkel.gd`: Montage «case» (neuer Standard, Masse aus Gehäuse v5.2) und «none» (Blindstopfen); äquidistantes Fischauge
  und Vignette in `camfx.gdshader` (`fe_*`, Kamera 1: `distort` = 0), IR-LED Kanal 4 (ca. 4 m). Lite: `Quality.lite()`.
- MoveEye 163/591/568: «Im Gehäuse» zählt als Montage am Gerät, Kachel 🔭 mit den neuen Knöpfen. Prüfstand `--weitwinkel case`.

## NEU in 3D-4.32 (MoveEye 2.98.63): Gameplay ausfeilen (12 Punkte, `gamemore.gd` u. a.)

- Neu: `gamemission.gd`, `gamenacht.gd`, `gamesneak.gd`, `gameschwitzen.gd`, `gameturm.gd`, `gameturnier.gd`, `gameziele.gd`,
  gemeinsamer Teil `gamemore.gd` (Probe, Wiederholung, Höhepunkte, Werkzeuge). Geändert: game.gd, gamewiz.gd, gamerules.gd,
  gametools.gd, localplay.gd. MoveEye 548/596: Rangliste KI-Turm.
- `gamemore._lite()` = `Quality.lite()` (keine Leucht-Materialien, kein Kies-Schmuck, Film 4 statt 8 Bilder).

## NEU in 3D-4.31 (MoveEye 2.98.62): Nacht-Testlauf (`nachtlauf.gd`, MoveEye /nacht)

- `nachtlauf.gd` (neu): Ablauf einer Nacht mit festem Zufall, schreibt die Wahrheit (Ereignisse, Abstand, Sichtbarkeit);
  Steuerung `{"action":"nacht",…}` (schnittstelle.json), `busy_with` «Nacht-Testlauf». Eigene Arten:
  `main.nacht.register_kind(kind, f, cat, cause)`. MoveEye: 579b (Abgleich, /nacht), 599d (Fenster), 599e (Texte).
- Abbrechen im Simulator-Fenster bleibt erlaubt (Besitzer 31.10.); Start nur in MoveEye durch den Besitzer.
- MoveEye: «Trainings-Nacht» 🏋 und «Nacht-Generalprobe» 🎭 statt 🌙 (🌙 nur noch Nacht-Testlauf).

## NEU in 3D-4.30 (MoveEye 2.98.61): Erlebniswelt im Ferienpark (`erlebniswelt.gd`, 19 Vignetten)

- `erlebniswelt.gd` (neu): 18 Abläufe (innere Klassen) an den reservierten Orten von `ferienpark.gd`, nur aktiv unter 60 m
  (Ansicht oder MoveEye), unsichtbar über 180 m, bei Testlauf / Prüfstand weg. Figuren aus `actor.gd` («puppet», neue Geste
  «wave»). Steuerung `{"action":"ferienpark","do":"erleben","what":…}`. Entdeckungen über `main.entdecken.register()`.
- `_lite()` = `Quality.lite()`. Knopf `disc_seek` mit `controls[-1]["only"]` nur in der Szene «ferienpark» (Fenster und MoveEye).
- `overlay3d.gd`: MoveEye-Boxen auf Erlebniswelt-Figuren = «✓ erkannt». Details: Zweig `erlebniswelt`, REAL_ERLEBEN.

## NEU in 3D-4.29 (MoveEye 2.98.60): «Neu in dieser Version» scrollt, Esc schliesst (`news.gd`)

- `news.gd`: Liste in einem `ScrollContainer` (`_scroll`/`_list`), Knöpfe ausserhalb – nie höher als der Bildschirm;
  `_unhandled_input`: Esc = `close(false)`.

## NEU in 3D-4.28 (MoveEye 2.98.59): Szenen-Bibliothek `bib_objekte.gd` + Szene «Ferienpark am See» (`ferienpark.gd`)

- **Bibliothek** (~90 Dinge mit Parametern, echte Grösse, Hindernis, Wärme, Sichtweite): `var bib = Bib.new(main, scenes, knoten,
  transform)`, `bib.add(art, pos, drehung, {…})`, `bib.many(art, liste)`, `bib.line(art, a, b, n)`, `bib.finish()`. Teile gleicher
  Oberfläche pro 48-m-Zelle in einem Netz (+ Wärmebild-Zwilling), viele gleiche Dinge als MultiMesh (128-m-Gruppen).
  **Lite:** `Bib.lite()` = `Quality.lite()` (zusätzlich Grafik «simple»): 6 statt 10 Ecken, kleine Teile weg, Sichtweiten
  320/110/45 m, halber Wald, 4 Lampenlichter, 1 Rauchfahne.
- **Ferienpark** (~500 × 500 m): See, Terrassen (`main.ground_fn` = Höhe in Weltkoordinaten), Wald, Dorf; Boden-Shader
  `shaders/ferienpark_boden.gdshader`; Ortsschilder nur im Fenster (HELPER_LAYER), nicht im MoveEye-Bild.
  5 MoveEye-Standorte (`ferienpark.gd SPOTS`, Einstellung `fp_spot`, gespeichert in KEEP): zelt, wohnmobil, bungalow, steg, rezeption.
- **Neu: Regler nur in ihrer Szene.** `add_control(…)` danach `controls[-1]["only"] = func(): return scene == "…"`: der Regler
  fehlt dann im Fenster (`_dev_hidden` / `_apply_simple`, nach `set_scene` → `_only_refresh`) und in `control_info()` – MoveEye
  baut seine Simulator-Steuerung bei geänderter Liste von selbst neu (kein MoveEye-Code nötig). Erster Fall: «Standort im
  Ferienpark am See».
- MoveEye 551: Szenen-Name in allen Sprachen.

## NEU in 3D-4.27 (MoveEye 2.98.58): Entdecken (`entdecken.gd`, Erlebniswelt 20–23)

- **API** `main.entdecken`: `register(id, info)` während des Szenenbaus (main `_build_scene` ruft vorher `begin_scene`, danach
  `on_scene`), `mark_found`, `is_found`, `count`, `total`, `possible_now`, `list`, `reset`, `forget`, `take_photo`, `show_hint`,
  `open_book`; Signal `found(id)`. `info`: title, short_text, hint, icon, position/node, size, radius, when (night/day/morning/
  evening/rain/dry/snow/fog, Array = alle), kind (ort/szene/tier/mensch), photo_required, active (Callable), los, demo.
  **ids szenenübergreifend eindeutig** (`<szene>.<name>`). Ganze Tabelle: Zweig-Doku REAL_ENTDECKEN.md (Kopf von entdecken.gd).
- Gefunden per Ansicht (näher als radius, im Bild, Sichtlinie, 0.5 s) oder Foto der Kopfkamera (ganze Kiste im Bild, ≥ 22 px).
  Gespeichert `user://entdecken.json`, Bilder `user://entdecken/<szene>/<id>.jpg`. /control `entdecken` (info/open/photo/mark/
  reset/hint/set/where/register/unregister/forget), Bild `GET /disc_pic/<i>.jpg`.
- Buch = «Mehr»-Fenster (Symbol `book`, neu gezeichnet in `ui_style.gd group_icon`, Kachel «Entdeckungen» unter Spielen mit Buch
  statt Stern – wie 📖 in MoveEye). **Blinki-Hinweis im Fensterrahmen** (`entdecken.join_fenster(fenster)`, id «blinki»):
  Häkchen in «Fenster» = Einstellung «Blinki-Hinweise» (kein zweiter Schalter), ✕ des Rahmens schaltet sie aus.
- Lite: `entdecken._lite()` = `Quality.lite()` (Bilder 128 × 72, Prüfung 2× statt 4× pro Sekunde).
- MoveEye (139, 550, 639g): Kachel 📖 Entdeckungen in der Simulator-Zentrale (Blatt, Foto, im Simulator öffnen, Blinki-Hinweis).

## NEU in 3D-4.26 (MoveEye 2.98.57): Fenster im gemeinsamen Rahmen (`fenster.gd`)

- `scripts/fenster.gd`: ein Rahmen für alle schwebenden Fenster (Kompass, Karte, Livebild, SmallTV, Gerät, Mover-Stick,
  Kopf steuern, Kameras bei zugeklapptem Bedienfeld, CPU-Anzeige): Titelleiste ziehen (Doppelklick = Standardplatz),
  Grösse über die Ecke (Bilder mit festem Seitenverhältnis; Kompass/CPU/Mover fest), ✕ blendet aus, Schnappen 12 px an
  Rand (14 px), Bedienfeld, Leiste, «Bedienfeld zeigen» und andere Fenster (6 px oder bündig).
- Dock-Knopf **«Fenster»** (zwischen «Ansicht» und «Menü»): Liste mit Häkchen + «Anordnung zurücksetzen». Fenster mit eigener
  Taste/Einstellung schalten darüber (Karte = M, Livebild = L, Kameras = «Kamerabilder», SmallTV/Gerät = ihre Einstellung).
- Gemerkt pro PC in `user://fenster.json` (Ort relativ zum freien Platz, Grösse, ausgeblendet). Nie verschobene Fenster bleiben
  am alten Platz und rücken wie bisher mit.
- **Für andere Pakete:** eigenes Panel mit einer Zeile anmelden: `main.fenster.add("id", "Titel", panel)` (Optionen im Kopf von
  `fenster.gd`); Skripte, die sich selbst platzieren, prüfen `has_meta("fenster")`. Test-Aktion `/control {"action":"fenster",
  "do": info|drag|resize|close|list|check|reset}`. `cam_fx`/`cam_fy` werden nicht mehr gelesen.
- Lite: kostet nur ein paar Vergleiche pro Bild, keine eigene Lite-Abfrage nötig. Ungetestet: echter Touch, Windows, Controller in der Liste.

## NEU in 3D-4.25 (MoveEye 2.98.55): Grafik-Stufe «Lite» für den Raspberry Pi 5 (`quality.gd`)

- **Zentrale Abfrage (für alle Pakete, auch parallele Zweige):** `const Quality = preload("res://scripts/quality.gd")` →
  `Quality.lite() -> bool`; ohne preload: `Engine.has_meta("lite") and Engine.get_meta("lite")`. Gesetzt nur von
  `main.gd lite_update()` (beim Start und bei jedem Wechsel) über `Quality.set_lite()`. Wer etwas Teures baut (Partikel,
  Gras, Effekte, Schatten), fragt das ab; `Quality.n(anzahl)` gibt in Lite ~35 % zurück.
- **Einstellung** «Grafik-Modus» (`grafik_mode`, System → Grafik, auch in «Einfach»; gespeichert in user://, KEEP):
  `auto` (Standard) / `lite` / `normal`. Stufen-Liste `Quality.MODES` – **erweiterbar**: Lite < Normal (= Grafik bis 3D-4.24)
  < Hoch (Zweig «foto-hoch», `scripts/grafik_hoch.gd`, hängt dort `["hoch", "Hoch …"]` an MODES an; `mode_id()` /
  `mode_name()` nehmen neue Stufen von selbst). Test-Option `--grafik auto|lite|normal` (alt «voll»/«full» = normal).
- **Automatisch → Lite**, wenn `Quality.weak_reason()` etwas findet: `/proc/device-tree/model` enthält «Raspberry Pi»,
  Linux auf arm64/arm32, oder Grafik «V3D/VideoCore»; sonst nach 6–40 s im Mittel unter 12 Bilder/s (`_lite_tick`, einmal pro
  Start, nicht mit `--quality` = Prüfstand).
- **Was Lite macht** (`_lite_apply`, `_lite_scene`): Grafik «einfach» (keine Schatten, kein Glow, kein SSAO/SSR/SDFGI/Volumen-
  nebel, kein MSAA), `scaling_3d_scale` ≤ 0.6, höchstens 25 Bilder/s (auch `_check_active`), Regen/Schnee/Spritzer und alle
  Partikel der Szene ×0.35, Wiese `visible_instance_count` ×0.35, kleine Dinge (< 1.5 m) mit `visibility_range_end` 70 m,
  `max_visitors` ≤ 6, `/view.jpg` / `/view.mjpg` ≤ 640 px, JPEG 55 %, ≤ 4 Bilder/s. **Unverändert:** die Kamerabilder für
  MoveEye (960 × 540 / 640 × 360) – die Erkennung bekommt dieselben Bildgrössen (nur ohne Schatten). Die eigenen Werte
  (Grafik, Schärfe, Bilder/s, Besucher) liegen in `_perf_orig`, werden so gespeichert und mit «Normal» zurückgesetzt.
- **Renderer:** das ganze Projekt läuft schon mit Compatibility (OpenGL); `project.godot` hat neu zusätzlich
  `renderer/rendering_method.arm64="gl_compatibility"`, damit das arm64-Paket (Preset «Linux Pi») auch dann Compatibility
  bleibt, wenn ein anderer Zweig den Standard auf Forward+ stellt. Zur Laufzeit lässt sich der Renderer nicht wechseln: Lite
  von Hand am PC mit Vulkan (`.bat`) schaltet nur die Effekte ab.
- **«🩺 Leistung»** in Mehr → Selbstdiagnose (Zeile «Leistung», vorher «Grafik und Bilder pro Sekunde»): Bilder/s, Lite an/aus
  (mit Grund), Renderer, 3D-Auflösung (%), Kamerabild für MoveEye; dazu Kurzform auf der Karte und in «Über» (`main.perf_info()`).
- Gemessen hier (Xvfb, llvmpipe, 2 Kerne, PC-CPU 100 % durch andere Helfer): Normal 1 Bild/s, Lite 1–3 Bilder/s (3D 864 × 516
  statt 1440 × 860) – **nicht aussagekräftig**, keine Pi-Zahlen. MoveEye am Lite-Simulator: verbunden, Kamerabilder kommen
  (0.9 Bilder/s), Bewegungsrahmen um die Person. arm64-Export baut; auf echtem Pi 5 **ungetestet**.

## NEU in 3D-4.24 (MoveEye 2.98.53): Datei heisst MoveEyeSim3D.exe, frischer Start; Schriftzug mit echtem Gang

- **Neuer Dateiname:** export_presets `MoveEyeSim3D.exe` / `MoveEyeSim3D.x86_64` / `MoveEyeSim3D.arm64`, Datei-Eigenschaften
  «MoveEye Sim 3D» / Firma «MoveEye» (wirken erst mit `application/modify_resources=true` + rcedit – ist aus, also noch
  Godot-Standardangaben in der .exe). project.godot `config/name="MoveEye Sim 3D"` → **neuer Ordner der Benutzerdaten** (user://),
  die alten Einstellungen bleiben unbenutzt liegen (Entscheid des Besitzers: frischer Start, keine Übernahme).
- **Alte Installationen (bis 3D-4.23, MotionWatch3D.exe):** ihr Updater sucht im ZIP `MotionWatch3D.exe`. Darum enthält das
  ZIP (Ordner `MoveEyeSim3D/`) **übergangsweise dieselbe Datei zweimal**: `MoveEyeSim3D.exe` und `MotionWatch3D.exe`
  (ZIP ~64 MB statt ~32 MB; `simpack.sh` mit `TRANSITION=0` lässt die Kopie weg). Ablauf: alter Updater legt beide hin,
  ersetzt die laufende Datei durch die neue `MotionWatch3D.exe` und startet sie mit `--updated`; die merkt am alten Namen
  (`update.gd old_name_forward()`, ganz am Anfang von `main._ready`), dass `MoveEyeSim3D.exe` daneben liegt, startet diese mit
  denselben Argumenten + `--renamed` und beendet sich. `MoveEyeSim3D.exe` biegt den Autostart um (`autostart.gd repair()`:
  alter Wert «MotionWatch3D» / `motionwatch3d.desktop` → neuer «MoveEyeSim3D» / `moveeyesim3d.desktop`, alter entfernt) und
  löscht nach 4 / 20 / 90 s `MotionWatch3D.exe` und `MotionWatch3D.exe.old*` (`remove_old_name_files()`, nur wenn kein
  Autostart mehr auf den alten Namen zeigt). Der neue Updater überspringt die Kopie im ZIP. Unter Linux mit der echten
  3D-4.23-Datei geprüft, unter Windows ungetestet.
- Bleibt (Kennungen für Entferntes): ZIP-Pfad `simulator3d/MotionWatch3D_Simulator.zip` (alte Simulatoren und ältere
  MoveEye-Versionen holen ihn dort), User-Agent «MotionWatch3D…», Repo-URLs. MoveEye 100 erkennt den Simulator-Prozess an
  «moveeyesim3d» oder «motionwatch3d». Firewall-Regel «MoveEye Simulator» gilt pro Datei: Windows fragt für die neue nochmals.
- `wordmark.gd`: echter Gang wie im Web (MoveEye 144): Bein 1 + Arm 2 im Takt, Bein 2 + Arm 1 einen halben Schritt
  (0.35 s von 0.7 s) später.

## NEU in 3D-4.23 (MoveEye 2.98.52): Schriftzug bewegt wie im Web (`wordmark.gd`)

- `scripts/wordmark.gd` ist jetzt ein Control: `build(height)` zeichnet die Ebenen einmal (Sichtfächer, Person+Ecken,
  4 Glieder, Buchstaben, Ring, Pupille; je 2× fein, auf den benutzten Bereich zugeschnitten), `_draw()` verschiebt / dreht nur.
  Zeiten wie die Keyframes von MoveEye 144 (`WORDMARK_CSS`): Gehen 7 s ease-in-out (cubic-bezier .42,0,.58,1), Schritte 0.7 s
  ±18°, Fächer ±14.1° ums Auge, Pupille x −2.96…4.6 / y −2 auf derselben Kurve, Blinzeln 23 s (bei 39.6 % und 95.6 %, auf 10 %).
  Höchstens 30 Bilder/s, nichts, wenn unsichtbar oder minimiert. `texture(h)` (ganzes Logo still) bleibt.
- Die Ebenen sind aus `WORDMARK_W6` von quelle/144 geschnitten (rote Person wie im Web, vorher noch die alte orange Figur).
  Ändert sich das Logo im Web, die Konstanten in wordmark.gd neu daraus erzeugen.
- Nur main.gd (Kopf des Bedienfelds) zeigt den Schriftzug; mehr.gd, mini.gd, gamewiz.gd zeigen das Symbol (`mw_logo.gd`).

## NEU in 3D-4.22 (MoveEye 2.98.51): Namen «MoveEye» statt «MW», Lautsprecher in «Licht & Ton», Hinweis Tasten-Regeln

- Sichtbare Namen: «MoveEye Sim · 3D %s» (main.gd `beacon_name` / `control_info`, net.gd, update.gd, device.gd «· Gerät 2»),
  Autostart-Eintrag Linux `Name=MoveEye Sim 3D` (autostart.gd; Kennung «MotionWatch3D» / Datei `motionwatch3d.desktop` bleiben,
  `repair()` schreibt einen alten Eintrag mit «Name=MW Sim» neu), mini.gd «MoveEye-CPU %d %%», data.yaml-Kommentar (dataset.gd).
  MoveEye erkennt den Simulator weiter an «3D-x.y» im Namen (300 `sim_versions`), nicht an «MW».
- Trainingspakete: `MoveEye-Trainingsbilder_<Zeit>.zip`; kidaten.gd `ZIP_PREFIXES` erkennt auch die alten `MW-Trainingsbilder_…`.
- simint.gd: «Lautsprecher» (spk_vol, spk_mute) in der Gruppe «Licht & Ton» (GROUPS: «", Status-LED & Tasten, Lautsprecher» wie
  MoveEye «Lichter, Status-LED, Lautsprecher»), vorher «Sensoren».
- statusled.gd `add_info`: Hinweis «Regeln der Tasten … stellt man in MoveEye ein» + Knopf «Regeln der Tasten → in MoveEye»
  (nur sichtbar, solange MoveEye verbunden ist; öffnet `/settings?open=sec:Status LED`).
- Nicht umbenannt (technisch): project.godot `config/name` (= Ordner der Benutzerdaten), export_presets (Exe-Name
  MotionWatch3D.exe, Firmenname), ZIP `simulator3d/MotionWatch3D_Simulator.zip` und Ordner im ZIP, User-Agent, Repo-URLs.
  (3D-4.24: Exe-Name, config/name, Ordner im ZIP und Autostart doch umbenannt, siehe oben.)

## NEU in 3D-4.21 (MoveEye 2.98.50): Status-LED & Tasten, Gruppe «Licht & Ton», Sprachen Schritt 1, Karte «Mehr», Angleichen

- `scripts/statusled.gd`: LED-Kuppel in Blinkis Augen-Ring (state `led` von MoveEye 599c), Fenster «Gerät» mit LED-Punkt und den
  Knöpfen «Schutz» / «Alarm quittieren» (world_reply `buttons`, wie ein GPIO). Einstellung: **Licht & Ton → Status-LED & Tasten**
  (neue Gruppe in `GROUPS`, gid `lightsound`, Symbol `sun` in ui_style.gd – wie MoveEye «Licht & Ton»). Die Regeln der Tasten
  (dürfen alles, einzeln abschaltbar, Push bei Ausschalten / Sirene-Stopp) sind MoveEye-Einstellungen, nicht im Simulator.
- Sprachen Schritt 1: `scripts/i18n.gd` (T.t), `i18n/texte.json` (gesammelt mit `werkzeuge/sim_texte.py`), Zustandsfeld `lang`
  von MoveEye (292). Noch nichts sichtbar übersetzt; Texte aus wt-angl / wt-simmehr / wt-led haben noch Lücken (`--pruefen`).
- Karte «Mehr» (wt-simmehr) und Angleichen (wt-angl): siehe Commits 2b68263 / 543271d.

## NEU in 3D-4.21 (MoveEye 2.98.50): Gegenstände und Umgebung wie echt (`objekte_neu.gd`, `objekte_plus.gd`, `umgebung.gd`)

- **`scripts/objekte_neu.gd`** (nur Daten, Format wie objects.gd): 57 neue Dinge in 5 neuen Katalog-Reitern (Wertsachen, Camping,
  Garten & Haus, Lockt Tiere an, Fehlalarm-Quellen) + neues Obst / Essen im Reiter «Essen» und die Strassenlampe in «Draussen».
  Neu im Format: Teil «f» = Stoff mit `flap.gdshader` (flattert im Wind), Farbe «*…» = leuchtet, 12. Feld = Rolle (bewegliches Teil:
  «fruit» oder ein Drehpunkt aus «piv»), «w» als Zahl = °C, «steal» / «wind» / «lure» / «fx». `coco` "" = die KI kennt es nicht.
  objects.gd: `Obj.def(kind)`, `Obj.kinds()`, `Obj.cats()`; inventar.gd nimmt diese statt `Obj.OBJ` / `Obj.CATS` (Kachel «KI: –»).
- **`scripts/objekte_plus.gd`** (Knoten `main.objplus`, `user://objekte_plus.json`): `on_placed(n, kind)` (aus inventar.add_object) gibt
  jedem Ding sein Verhalten: Wind (`main.wind * gust()`): Früchte fallen (ab 22 km/h, liegen dann und locken Reh / Wildschwein / Igel),
  Hängematte, Windspiel, Ballon, Tonnendeckel, Gartentor, Plastiksack (wandert), Stoff über `main.cloth_mats`. Licht: Strassenlampe /
  Laterne / Solarleuchten über `main.lamps` / `main.lamp_mats` (nachts an), Lampe mit Bewegungsmelder (45 s nach der letzten Bewegung
  in 8 m), Fernseher flackert (18:30–0:40), Kerze / Lagerfeuer flackern (+ Funken). Rauch / Dampf / Bienen (CPUParticles, Gruppe «smoke»).
  Hühner am Hühnerstall (picken, nachts im Stall). **Wertsachen** kommen in `main.test_props` (Name wie die Kachel, z. B. «Kamera»,
  zweite «Kamera 2») → «Bewachte Sachen», Referenz-Scan, Spielziel «Diebstahl». Handy, Handtasche, Laptop (objects.gd) auch (`STEAL_OLD`).
  **Lockmittel:** Futternapf, Abfallsack, offene Kühlbox, Obst auf dem Tisch, Mülltonne, Chipstüte → `send_lure()`: passendes Tier
  (nachts Fuchs / Wildschwein / Marder / Dachs / Igel, tags Katze / Eichhörnchen / Reh) kommt, schnüffelt / wühlt 14–30 s, geht.
  Von selbst nur mit «Besucher von selbst» (Schalter Besuch → Verhalten «Tiere kommen absichtlich …», Knopf in «Tiere schicken»).
- **Spiel «Diebstahl»** (gameplus.gd / gamewiz.gd): Auswahl «was wird geklaut?» + alle Wertsachen (`gamewiz.theft_opts()`); fehlt die
  gewählte Wertsache, stellt `objplus.ensure_valuable()` sie neben das Zelt. «zufällig» nimmt auch hingestellte Wertsachen.
  `gameplus.theft_info(nm)` statt `THEFT_OBJ[nm]`. MoveEye merkt das Fehlen wie bisher über Referenz-Scan / Vergleich.
- **`scripts/umgebung.gd`** (Knoten `main.umgebung`, `user://umgebung.json`, `on_scene()` nach simreal): Schalter in
  Kamerabild → Schwierige Bedingungen (u_lamps Lampe mit Bewegungsmelder + Fenster mit Fernseher, u_reflect Pfützen spiegeln +
  Spritzer, u_smoke Rauch / Dampf / Funken / Nebelschwaden, u_insects Mücken-Schwarm, u_doors Gartentor + Mülltonne im Bild),
  Wetter → Natur und Wind (u_plants fallende Blätter Sep–Nov, Schnee fällt in Böen von den Ästen; u_tracks Spuren im Schnee / Matsch
  bleiben, MultiMesh 600; u_steps Schritte auf Kies / Laub / Schnee → `add_sound`), Besuch → Von selbst (u_vehicles).
  Was ins Bild stellt (u_lamps, u_doors, u_insects, u_vehicles) ist **aus**, damit der Prüfstand vergleichbar bleibt.
  Neue Besucher (main.spawn → `umgebung.spawn_kind`): `e_trotti`, `rollstuhl` (Personen: actor.gd-Varianten «escooter» /
  «wheelchair»), `delivery_bot`, `robomower` (keine Personen, eigene Fahrer), `cat_fence` (Zaun + Katze, simreal-Track «roof»),
  `chickens` (Hühnerstall), `hedgehog_bowl` (Futternapf + Igel). Grafik «einfach»: keine Partikel, keine kleinen Lichter.
- **Prüfstand-Plan «gegenstaende»** (testrun.gd, «props»: true): `objplus.test_place()` stellt TEST_SET (18 Dinge, 2 mit COCO-Namen: Futternapf, Campingstuhl)
  vor die Kopfkamera, Phasen Tag mit Böen / Dämmerung / Nacht IR, Besuche «lure» (Tier zum Lockmittel) und Roboter (zählen nicht als
  Wahrheit). Bericht `szene` = `{art: gegenstaende, dinge, ki_kennt, ki_kennt_nicht, lockmittel_tiere, lockmittel_angekommen,
  push_falsch, push_richtig}`. pruefstand.py kennt den Plan; GitHub nur sonntags (pruefstand.yml), nicht in «quick».
- Test-Aktionen: `{"action": "objekte", "do": info | lure | test_place | test_clear | set}`, `{"action": "umgebung", "do": info |
  set (key, value) | spawn (kind) | snow_puff | clear_tracks}` (nicht in schnittstelle.json: MoveEye braucht sie nicht).
- main.gd: nur Knoten, `on_scene`, `spawn`-Haken, `add_controls`, zwei Aktionen. actor.gd: zwei Personen-Varianten + `_animate_ride`.

## NEU in 3D-4.20 (MoveEye 2.98.49): Simulator «wie echt» – Lautsprecher, Servo-Störungen, Thermal-90 (`simint.gd`)

- `scripts/simint.gd` (Knoten `simint` in main.gd, eigene Datei `user://simint.json`), Antwort an MoveEye über net.gd (`rep.merge(simint.reply())`, nicht in world_reply):
  - **Lautsprecher:** `mw.sound` (MoveEye 554 schickt jetzt die echte Art: siren / two-tone / beeps / horn / whistle / bangs / chime / birds / marmot / tts / talk, dazu `sound_vol`) wird am PC als einfacher Ton gespielt (Licht & Ton → Lautsprecher, bis 3D-4.21 Sensoren: Lautstärke, «Am PC stumm»; Schalter «Geräusche» gilt auch). Das simulierte Mikrofon hört ihn am Gerät (`add_sound`, -2 dB bei 100 %), Pieps / Knall zusätzlich als `sound_ev` «clap» (n = 3, alle 2 s) – MoveEye muss das ignorieren. Fliehen bei Sirene: unverändert (on_state, _update_visitors).
  - **Störungen** (Karte Testen → «Störungen», Gruppe Testlauf / Teil «Störungen», auch in der Simulator-Steuerung von MoveEye): `stoer_uv` (5 V erzwingen), `stoer_pca` (PCA9685-Reset: Kopf steht, bis `mw.servo.reinit` steigt), `stoer_i2c` (5 s), `stoer_block` (pan / tilt klemmt), `stoer_off`. 5-V-Schiene aus `simwerte.volts` (unter 6.8 V sackt sie ab, Servo-Strom -0.18 V), Unterspannung unter 4.63 V: Servos 35 % Tempo und kurze Stopps (`servo_k`, `hold` in der Kopf-Nachführung von main.gd). Antwort `servo_sim` {v5, uv, i2c, pca_reset, pca_hold, blocked, head_mw}.
  - **Wärmebild-Modell** (Kamerabild → Wärmebild): «Thermal-90 (Waveshare)» Standard (80 × 62, 90° × 67°, 15 Bilder/s, NETD 125 mK; Datenblatt Waveshare / Core Electronics: 90° H × 67° V, bis 25 fps, 125–150 mK) oder «45°-Modell (alt)» (45° × 35°, 8 Bilder/s). Gerendert 160 × 106 (nicht quadratische Pixel), `decode_thermal_img` tastet nach Bildgrösse ab, Rauschen `randfn(0, th_noise)`; /info `thermal` = `simint.thermal_info()` (mit model / name / netd_mk), jede Antwort `thermal_model`. testrun.gd nimmt fov_v des Modells.
  - **Warme Hand** (`warm_hand`): Hand + Unterarm (34 / 33 / 32.5 °C) 2 m vor der Kopfkamera, langsame Acht – für MoveEye «Wärmebild ausrichten» (557), schaltet MoveEye selbst ein und aus.
  - Test-Aktion `{"action": "simint", "do": info | uv (on) | pca | i2c (s) | block (axis) | off | model (m) | hand (on)}`.
- main.gd: nur kleine Stellen (TH_FOV jetzt var + th_fps / th_noise, Knoten, Kopf-Nachführung, info(), GROUPS-Teile, Testen-Unterkarte, Aktion «simint»).
**NEU (Entwurf, Zweig wt-aufr, Aufräumen 2):** eine Feldliste `simulator3d/schnittstelle.json` (world_reply, state, info,
control) für beide Seiten – neue `scripts/schnittstelle.gd` prüft sie 2 s nach dem Start (Log «Schnittstelle: OK …» oder
«SCRIPT ERROR: Schnittstelle: …»), MoveEye im Selbsttest (Teil 558). Neues Feld = eine Zeile in der Liste. world_reply sendet
nicht mehr `sim_time` (= clock), `active` (bei Verbindung immer an), `weather` (= forecast.weather); `humidity` geht in den
Klima-Sensor von MoveEye, `sim_cpu_own` in die Kachel «CPU des PCs», `leader` in die Meldung «schaut nur zu». Von MoveEye
neu `ups_mah` (power.gd: «Kapazität einer Zelle» bei Verbindung nur lesbar, `controls[i]["ro"]`), nicht mehr `picture_mode`
und `simtask`; `armed` und `relays` stehen in der Statuszeile (schnittstelle.gd `mw_extra`). `smalltv.gd game_live()` ist
die eine Quelle für SmallTV, TV-Anzeige (MoveEye 150) und den TV-Modus (`tv.gd`); dazu Farbe, Ziel, Adresse, Verlauf,
Rangliste, Aufgabe, Sieger, «als Nächstes». Kommentare zu Einfach/Experte (MoveEye speichert es jetzt für die Seite «sim»).

## NEU in 3D-4.19 (MoveEye 2.98.48): virtueller SmallTV (`smalltv.gd`, Plan `docs/SmallTV_Anzeige_Plan.md`) – gleiche HTTP-Schnittstelle wie das Gerät auf dem Simulator-Port, Kachel, Macken-Schalter, Zähler im Prüfstand.

## NEU in 3D-4.18 (MoveEye 2.98.47): Neue Szenen (szenenplus.gd, Branch wt-szenen)

- `scripts/szenenplus.gd` (Knoten `szenen` in main.gd) baut drei Szenen (statisch `build_scene`, aus scenes.gd): **Voller
  Campingplatz** (`camping_voll`: dein Platz mit Pfosten und Seil vorne, Weg, Nachbarreihe, WC-Haus, Spielwiese),
  **Tarnen und Kriechen** (`tarnen`: trockene Wiese in den Farben der Tarnkleidung, hohes Gras, Büsche), **Velodieb**
  (`velodieb`: Veloständer im Bild, Hecke mit Lücke zur Strasse). Liste `Scenes.LIST`, `AUTO`, `EXTRA_HIDE`, `Scenes.EN`
  (englische Namen, MoveEye übersetzt sie, Teil 551), templates.gd (grün = neu).
- Nachbarn (`camping_voll`): Figuren von actor.gd / figur.gd **unter dem Szenen-Knoten** (nicht in `visitors`): bleiben bei
  Testläufen und Spielrunden, sind nie «Wahrheit»; 22:30–6:30 schlafen sie, nur die WC-Gänge (mit Lampe) gehen weiter.
- Besuch-Arten (`main.spawn`, Knöpfe unter «Besuch → Abläufe»): `platz_besuch`, `tarn_robben` (Tarnkleidung über
  `Actor.npc_camo`), `tarn_schirm` / `tarn_karton` (dieselben Dinge wie im Spiel, `gameplus.dress`), `velodieb` (löst
  `add_event("Velo", "tag")` aus, schiebt eine Kopie des Velos weg, das echte ist so lange versteckt).
- Testläufe (testrun.gd): Pläne mit `"scene"` (laden die Szene, danach zurück) und `"dists"`; `_cause` meldet «Nachbar»;
  Bericht `szene` (Reaktion ab Platz / ab Griff, Pushes wegen Nachbarn, pro Tarn-Art). CONTROL `{"action": "szenen"}`.
- Spiel: Ziel pro Szene (`szenen.goal_key`), im Assistenten eine Karte «Spiel zur Szene» (Presets `szene_voll`,
  `szene_tarnen`, `szene_velo`); Tarnkleidung wirkt in «Tarnen» stärker (0.6 statt 0.8), Bots nehmen dort immer ein Ding;
  in «Velodieb» immer das Velo, beim Greifen meldet der Velo-Sensor.

## NEU in 3D-4.18 (MoveEye 2.98.47): Simulator-Werte für MoveEye (power.gd, Branch wt-simwerte)

- `scripts/power.gd` (Knoten `simwerte` in main.gd): simulierter UPS HAT (E) (4 × 21700 in Serie, 14,4 V; nur bei MoveEye «ups_model» ina das alte HAT mit 2 × 18650; Kapazität pro Zelle, Ladung jetzt,
  Netzteil, Solarpanel-Watt; Verbrauch aus Pi + CPU von MoveEye + Servos + Licht + Ton, Laden mit `solar_reading()`, Kälte senkt
  die nutzbare Kapazität), Pi-Temperatur im Gehäuse (Aussentemperatur + Last + Sonne, Test «Lüftung blockiert»), Test
  «WLAN weg» / «Internet weg», Tageszähler über Mitternacht (Zeitraffer). Einstellungen in `user://simwerte.json`.
- `world_reply()` hängt `simwerte.reply()` an: `battery`, `pi_temp`, `net`, `clock` (date, hour, speed, tz_h), `place`
  (lat, lon, name wie `sun_pos`), `forecast` (gust_kmh, weather, storm, tmax, tmin). MoveEye: Teil 285.
- Regler: Karte Sensoren → «Akku und Strom» (mit Statuszeile) und «Netz-Ausfall testen» (auch in der Simulator-Steuerung von MoveEye).
## NEU in 3D-4.18 (MoveEye 2.98.47): Verfolgungs-Parcours (`parcours.gd`, Plan `docs/Verfolgungs_Parcours.md`)

- Szene `parcours` (Wiese, Distanzmarken 5/10/20/40 m, Busch, Zelt, Auto, Baum, Ring 8 m schaltbar), gebaut von
  `parcours.build_scene` (Aufruf in `scenes.gd`). Lektionen 1–7 als Puppen-Besucher (`actor.puppet`) mit festen Wegen, 8 = nachts mit IR.
- Wahrheit pro Lektion (20 Hz, Echtzeit über `main.now()`): Zielfehler, Zeit im Bild, Verluste / Wiederfinden, Pendeln /
  Überschwingen, Servo-Weg, Verwechslungen → Note 1–6, Ergebniskarte, Einblendung (Weg, Blickstrahl `laser.gd`, Fehlerkurve).
- Steuerbefehl `{"action": "parcours", "do": info | start (lessons, night, seed, prep_s) | stop | state | result | overlay | ring |
  pics | card | game (name, bot, secs) | steer (x, z, run) | game_stop}`. `busy_with()` meldet «Verfolgungs-Parcours».
- Spiel «Entkomme der Kamera» (Punkte in `game.board_add_extra`), Lernbilder unter `user://parcours/lernbilder/` →
  `dataset.gd` (`add_to_pack`). Fenster: Karte «Testlauf» → Teil «Verfolgungs-Parcours».
- Texte «feste Kamera» für die zweite Wächter-Ansicht heissen jetzt «Weitwinkel-Kamera» (game, gamerules, gameshutter,
  planner, testrun).

## NEU in 3D-4.17 (MoveEye 2.98.46): Balance-Paket 30.10.2026 + KI-Wächter, Stange-Regler, nacktes /sim-Bild

Spiel-Balance nach dem Code-Review (vom Besitzer freigegeben, Punkte 1, 3–11 und 12 teilweise):
- **Eine Punkte-Regel für alle Wächter** (`gameshutter.score_catch`, `game.guard_score`): jeder Fang zählt sofort so, wie er
  angezeigt wird (Auslöser 100–300, sonst 150), derselbe Schleicher nochmals in der Runde 50 % / 25 % / 0 %, jeder Fehlalarm
  einmal −50, am Schluss + 200 × Anteil «nicht im Ziel». Die Endzeile rechnet es vor («… = N Punkte»). Kein doppelter Abzug mehr.
- **Schuss auf Geschützte** (gerade erwischt, Startschutz) ist neutral: keine Punkte, keine Energie, Hinweis «schon erwischt» /
  «Startschutz». Der KI-Autopilot zielt nicht auf Geschützte (Rahmen-Feld 5 in `gamekihilfe.boxes`).
- **Startschutz** (`spawn_protect`): nach Start/Neustart geschützt, bis 6 m vom Start weg oder 6 s um.
- **Zwei Stufen:** Schleicher-Stufe = `game_level`, Wächter-Stufe = `game_glevel` (gamerules, «auto» = wie Schleicher-Stufe).
  Leichter Wächter = grosser Kreis **und** 130 ⚡ (0.5/s), schwer = kleiner Kreis **und** 70 ⚡ (0.3/s); normal unverändert.
- **Verzögerung Handy-Wächter:** Treffer werden gegen Kopf und Schleicher von vor 0.25 s geprüft (`_hist`). Der Wächter bekam
  nie das kleine 320×180-Bild (das gilt nur für Schleicher-Ansichten), jetzt im Code vermerkt.
- **Busch-Hüpfen:** Verstecken hat eine Wartezeit pro Person (4 s nach früh raus, 10 s nach «zu lange»), für alle Büsche.
- **Ein Text** für Stufen und Wächter (`gamerules.LEVEL_TXT`, `GLEVEL_TXT`, `GUARD_TXT`) im Assistenten und in den Einstellungen.
- **Profil «Wie echte Hardware»** (`game_real`, Standard aus): nur die eine feste Kamera zählt – kein Drehen, keine feste
  zweite Kamera, keine Wärmebild-Kamera, kein Mikrofon, kein Licht/IR, keine Sirene; im Assistenten «nur Simulator».
  `gamelearn` schreibt `"profil": "echt" | "simulator"` in Bericht, verpasste Bilder, Schleichwege und blinde Flecken.
- **Sieger pro Rolle:** Endbild mit bestem Wächter und bestem Schleicher plus Team-Ergebnis (`win.roles`, `win.team`);
  «Rollen reihum – wer am wenigsten erwischt wurde» vergleicht jetzt per Platz (nicht Name) und nennt die Anzahl.
- **«Team gegen Team» entfernt**; gespeichertes `teamguard` wird beim Laden zu `guard`.
- Beim Rundenstart werden auch die Sperr-Ringe und das Schuss-Protokoll für MoveEye geleert.

## Wer und wie

- Immer **auf Deutsch** antworten, mit **«ss» statt «ß»**.
- Kurz und verständlich bleiben. Ehrlich sagen, was **nicht getestet** ist.
- Ausgeliefert wird eine **fertige Windows-.exe als ZIP**, kein Quellcode zum Selberbauen.
- Der Ziel-PC: älterer Intel i5, 16 GB RAM, Windows, NVIDIA- oder AMD-Grafikkarte.
- Bedienung über das PC-Fenster **und** über die Motion-Watch-Webseite (CONTROL-Protokoll).

## Was es ist

Ein 3D-Simulator (Godot 4.3) auf einem Windows-PC. Er spielt für Motion Watch (Raspberry Pi 5) die Hardware nach:

- Kopfkamera auf Schwenk-/Neige-Servos, feste zweite Kamera, Wärmebildkamera (80×62);
- weisses Licht und Infrarot, Tag/Nacht, Wetter, Wind, Sensoren;
- Besucher: Menschen, Tiere, Auto, Dieb;
- ein Handy-/Tablet-Simulator (Taste P), der die echte Motion-Watch-Webseite über ein unsichtbares Edge/Chrome anzeigt.

Seit 3D-1.9 gibt es **«Motion Watch auf diesem PC»** (`scripts/mwpc.gd`): Damit das Handy ohne Pi etwas zeigt, läuft das echte
Motion Watch unsichtbar neben dem Simulator. Beim ersten Mal: Python 3.12.7 für Windows aus python-build-standalone (GitHub,
`PY_URL`/`PY_SHA`), ausgepackt mit `tar.exe` von Windows; `pip install` von `PKGS` (PyPI); dann jeweils die neuste Datei aus
`versions.json` (geprüft mit deren SHA-256, **nicht** mit der Signatur). Start: `python.exe <datei> --headless --config <…>/config
--port 5000 --bind 127.0.0.1`; die Einstellungen `sim_on`, `sim_url`, `sim_auto=False` schreibt Python selbst (Godots JSON
macht aus ganzen Zahlen Kommazahlen). Alles unter `user://motionwatch_pc`. Unter Linux nimmt es das System-Python
(`--mw-python`), `--mw-base http://…/` ersetzt GitHub (Test: `python3 -m http.server` im Repository).
Grosse Downloads unter Windows mit **curl.exe** (Teil von Windows 10/11: Windows-Zertifikate und -Proxy, folgt der Weiterleitung von
github.com zu release-assets.githubusercontent.com); Godots HTTPRequest ist nur Ersatz – in 3D-1.9 scheiterte damit der
Python-Download beim Besitzer («Fehler 0» = keine Verbindung). Fehlertexte nennen jetzt den Grund (`RESULTS`).
`--mw-test-python` lädt und entpackt das Windows-Python auch unter Linux (mit curl über den Proxy getestet: Download,
SHA-256 und tar gehen). Die Webseiten-Prüfung fragt mit HEAD (die Startseite ist ~400 KB), Wartezeit bis 5 Minuten.
Nur `sim_on` reicht nicht: Motion Watch suchte dann weiter eine USB-Kamera («NO CAMERA FOUND», schwarzes Handy-Bild). `_settings()`
setzt darum wie der Schalter «Simulation» auch `source = sim:0`, `thermal_source = sim:thermal` und `sim:1` in `extra_cams`.
Das Handy startet ab 3D-1.11 mit der normalen Startseite (Knopf «Vollbild» = nur Live-Bild).
**Handy-Eingaben (3D-1.13):** `Input.dispatchTouchEvent` erzeugte keinen Klick (Schalter wie «Marks» reagierten nicht, der
Joystick bewegte sich nicht). Jetzt `Input.dispatchMouseEvent` (mousePressed / mouseMoved mit `buttons: 1` / mouseReleased) –
die Seite bekommt Pointer-Ereignisse und Klicks. **Wichtig:** In der Sitzung mit `setDeviceMetricsOverride` teilt Chrome die
Eingabe-Koordinaten durch den deviceScaleFactor, darum CSS-Punkte × `DSF`. `DSF` ist jetzt 1 (ein Viertel der Bildpunkte, das
Handy wird ohnehin kleiner als 390 px gezeichnet), Screenshot JPEG 65 mit `optimizeForSpeed`, alle 150 ms.
Läuft noch ein Browser eines früheren Laufs auf Port 9333 (Profil gesperrt), wird er weiter benutzt (`_browser_running`).
Getestet mit dem Chromium von Playwright (`/opt/pw-browsers/...`, Option `--browser`) und Klicks per XTest: Marks ein/aus,
Joystick Pan 35 % → 99 %. Das PID von Motion Watch auf dem PC steht in `motionwatch_pc/mw.pid` (zum Stoppen nach Wiederverwenden).

**Bedienfeld (3D-1.13)** im Stil der Motion-Watch-Webseite: `scripts/ui_style.gd` (Farben `--bg #0a0e14`, Karten `#151e2b`,
Rand `#1f2b3a`, Akzent `#3b8cff`, gesperrte Grossbuchstaben als Überschrift, ▸/▾ grün). Karten: Verbindung, Kameras,
Werkzeuge, dann je Gruppe der Regler (Knöpfe nebeneinander), Tasten. **Virtuelle Maschine** (`main._in_vm()`, auch llvmpipe):
Grafik «einfach» und weniger Vorschaubilder. Motion Watch auf dem PC: `sim_fps` 4 (wenn noch 6), `sim_eco` an.
Gewehr geht beim Verlassen der Wildbeobachtung von selbst aus.
Unter Linux getestet bis «verbunden mit Motion Watch» und Webseite auf 127.0.0.1:5000; **unter Windows nicht getestet**
(Python-Download, tar, pip, Motion Watch selbst unter Windows).

**Der Besitzer testet in einer VMware-Maschine** (Log: «VMware, Inc. – SVGA3D», Mesa 24.1). Deren OpenGL lehnt die Godot-Shader ab
(«declarations for uniform `world_transform` have mismatching invariant qualifiers»), sichtbar ist nur der Himmel; Vulkan geht
dort gar nicht. Ab 3D-1.8 erkennt `main._vm_needs_angle()` die virtuelle Grafik am Namen und startet einmal neu mit
`--rendering-driver opengl3_angle` (Kennzeichen `--angle-tried`, abschalten mit `--no-angle`). Godot 4.3 gibt Grafik-Optionen
beim Neustart nicht weiter (`OS.get_cmdline_args()` ist dann leer) und kennt `get_current_rendering_driver_name()` noch nicht.
Unter ANGLE **nicht getestet** – falls es auch so nicht geht: in VMware die 3D-Beschleunigung prüfen, sonst echte Hardware.

Seit 3D-1.7 **aktualisiert sich der Simulator selbst** (`scripts/update.gd`): Vor dem Bau der Welt lädt er
`simulator3d/version.json` von GitHub (`{"version", "file", "size", "sha256", "notes"}`). Ist die Version neuer, zeigt er
«Jetzt aktualisieren» / «Ohne Update starten». Beim Aktualisieren: ZIP nach `user://update.zip`, Grösse + SHA-256 prüfen,
Dateien neben die .exe legen, die laufende .exe in `.old` umbenennen, neue hinlegen, mit denselben Optionen plus `--updated`
neu starten (die `.old` wird beim nächsten Start gelöscht). Ohne Antwort nach 6 s startet er normal. `--no-update` schaltet es ab,
`--update-url http://…/` nimmt eine andere Quelle (zum Testen mit einem lokalen `python3 -m http.server`).
Der Programmpfad wird **vor** dem Umbenennen gemerkt (unter Linux zeigt er danach auf die `.old`).
Ab 3D-1.12 gibt es den Knopf **«Nach Updates suchen»** (`main.check_updates()`, `Updater.manual = true`: meldet auch
«schon die neuste Version» / «GitHub antwortet nicht»). Das Update-ZIP lädt unter Windows **curl.exe**; Godots HTTPRequest
nur als Ersatz, mit `download_chunk_size` 1 MB (mit 64 KB pro Bild dauerte es bei laufender Simulation viele Minuten).
**3D-3.16 bis 3D-3.36** wurden in einem anderen Chat gemacht (siehe Git-Geschichte und «Lies mich.txt», Abschnitte «NEU IN …»).

**NEU (Entwurf für 3D-4.17, Zweig wt-weit):** neue `weitwinkel.gd` – die frühere feste Kamera (cams[1]) ist die **Weitwinkel-Kamera**
(Camera Module 3 Wide NoIR, 102° × 67°, 640×360 / 8 Bilder/s, nur gerechnet wenn abgerufen) mit Montage `scene` (Mast, wie bisher,
Standard) · `base` (Unterteil vorne, fest, Neigung −12°) · `head_front` · `head_rear` (dreht mit, Versatz 180°), auf dem Kopf nur
mitschwenken oder auch mitneigen; Fischauge (camfx `distort`), NoIR-Look, eigenes IR-Bild nachts, zweites IR-Licht 120°
(`lights.ir_wide`, PCA9685 Kanal 4 bei MoveEye) an der Montagestelle. Kopf-Montage: Drehgrenze ± 170° (Kabel, Schleifring für
360°-Servos) und etwas trägerer Kopf (`servo_k`). `/info` cameras[1] meldet `mount`, `tilt_deg`, `yaw_offset`, `pan_follow`,
`tilt_follow`, `fov_h/fov_v`, `on_head`; die Antwort auf POST /state hat `wide` (MoveEye 163 sieht Wechsel sofort). Einstellungen:
Kamerabild → «Weitwinkel-Kamera» (`wide_mount`, `wide_tilt`, `wide_tilt_follow`, `wide_fisheye`, `wide_pan_limit`, `wide_heavy`;
`cam1_yaw` = Richtung am Mast). Steuerbefehl `weit` (mount …, `do: probe | spawn` für den Prüfstand). Der zweite Gerät-Simulator
(`device.gd`) hat weiterhin seine feste Kamera.

**3D-4.16:** neue `gamekihilfe.gd` (KI-Hilfe: Rahmen, zielen, Autopilot; `ki_hilfe` im Spielbericht, Runde ohne Wertung), Steuerbefehl «ki». **3D-4.15:** neue `figur.gd` (Skelett 15 Knochen, Körper aus Ringen, im Code gebaut, keine fremde Lizenz – `LIZENZEN.md`), `thermal_vc.gdshader`, `actor.gd` treibt die Knochen, `vielfalt.vary_person`, Steuerbefehl `figuren` (Test). **3D-4.14:** neue `padmap.gd` (eine Controller-Belegung, Kopie in MoveEye 542 `window.MWPad`, Selbsttest vergleicht), `padhud.gd` (Fadenkreuz, Mini-Karte), `padroles.gd` (mehrere Controller), `toolbar.gd` als Symbol-Dock. **3D-4.13:** `gamelearn.gd` Wahrheit 3 s gepuffert, Rahmen aus Meshes, `fa_box` mit Personen in der Nähe / erwarteter Höhe / Kopf ruhig, `fa_pruefung` im Spielbericht (MoveEye 2.98.42 Teil 148 sortiert nach `fa_learn/zweifel/`). **3D-4.12:** neue `gamerules.gd` (Rollen reihum, Fairness, Infos für Schleicher, Siegerbild), `gametools.gd` (Wächter-Energie), `gamecompare.gd` (Mensch gegen KI, Steuerbefehl `game_compare`); `tunnel.gd` lässt 8770/8771 (Spiel-Ports) durch; `_fold_all("groups")` öffnet nur «Kameras». **3D-4.11:** neues `gameshutter.gd` (Auslöser: Trefferkreis nach Schwierigkeit, `shut` in `world_reply` → Test-Postfach von MoveEye, Steuerbefehl `game_shut` für Tests); Kopf fährt mit gesendeter Geschwindigkeit weiter, `head_deg` in `world_reply`. **3D-4.10:** neues `padview.gd` (nacktes Bild für die Controller-Ansicht von MoveEye 2.98.32, Ansichtswechsel). **3D-4.9:** `main._mw_lead()` (ein MoveEye führt: `uid` aus dem Zustand, `helper` gibt nach, 4 s Stille = Wechsel; andere bekommen `follower`/`leader` und kein `mw_cmd`, `mw_watchers()` in der Verbindungs-Zeile); Controller in `localplay.gd` (über `explore.stick()`), Gamepad-API auf der Spielerseite in `game.gd`, `pad` {hold} nur für Tests. **3D-4.8:** `tunnel.gd` `inst` = «Startzeit-PID» in der Anmeldung «MWTUN1 code inst»; MoveEye 2.98.26 nimmt nur Leitungen des neuesten Fensters (`_tun_instance_ok`). **3D-4.7:** Karte «Spiel» nur Assistent/Start/Stopp (Einstellungen im Assistenten, Gruppen-Kennung `gid` für MoveEye), «Bewachte Sachen» = alle `test_props` in «Dein Platz» (über `set_prop`), Unsichtbar-Trank (früher Tarnkappe). **3D-4.6:** `zwilling.gd` + `inventar.gd` = ein Fenster «Dein Platz» (interne Namen bleiben), Zelt als Gegenstand, `game_teams` folgt dem Spielziel (nur «Fahne erobern»), Spielart «Team gegen Team» aus der Auswahl; neues `kidaten.gd` (Pakete aufräumen: 3 neueste, 30 Tage). **3D-4.5:** neues `gameplus.gd` (Wetterwechsel, Tarn-Sachen, Ziel Diebstahl mit refscan/refcompare über `mw_request`, Lern-Punkte; `user://spiel/extras.json`), Steuerbefehl `gameplus`. **3D-4.4:** neue `simreal.gd` (Pi-5-Modus, Objektiv, IR, Wärme; `user://simreal.json`), `zwilling.gd` (Dein Platz, `user://zwilling.json`), `flap.gdshader`, `kitrain.gd` (KI trainieren, Token über `pruef._token()`, braucht Actions: Read/Write), `dataset.gd` Vielfalt normal/hoch + `labels_meta/`; neue Besucherarten hooded, backpacker, phoner, group2–4, edge_sneak, deer_bedded, dog_leash, boar_herd, cat_roof; `camfx` Nachzieh-Bild nie heller als das neue. **3D-4.3:** neues `gamejaeger.gd` (Spielart Fehlalarm-Jäger, `fa_box` mit `info`); `testrun.gd` Pushes richtig/falsch aus `mw_det.pushes` (MoveEye 2.98.19 Teil 068), Wärmebild-Wahrheit (cams[2]), Pläne `nacht` und `echtenaechte` (`res://pruefnaechte/`), Seeds; `pruefstand.gd` Knöpfe Schleichwege senden / Alarm-Rückblick als Fall; `replay.gd` merkt die letzte Spur. **3D-4.2:** Unterteil «Diebstahlschutz prüfen» in «Testen» (vorher «Schutz testen»). **3D-4.1:** neue `gamexp.gd` (Stufen, `user://spiel/stufen.json`), `gamebots.gd` (Bots, Bot-Wächter `game_botguard`), `gamewatch.gd` (Zuschauer-Tipps, Köder); `gamewiz.apply_preset()` (Schnellstarts, auch für kids.gd und explore.set_invite); Ziel «Sprint»; Steuerbefehle `game_debug`, `busy` (eine Sperre mit MoveEye 2.98.14, `busy_with` kennt Aufgaben von MoveEye). Karte «Testlauf» in «Testen». `main.ir_ex` (eigene Belichtung des Infrarotbilds in `_auto_exposure`), `camfx` Nachzieh-Bild nie heller als jetzt, `colors.gd` Bodennebel 0.04, `dataset.gd` wartet auf ruhige Belichtung. **3D-4.0:** `testrun.gd`: `mult` (Steuerbefehl `test_start` {mult}), `_route()` (Wege quer durch das Bild von `cams[0]`, Abstände nach Tag / Nacht mit Licht), `visible()` verlangt auch freien Körper, `SETTLE` 15 s, Bericht hat `mult` und `realism`. `pruefstand/pruefstand.py`: `--mal`, `--realismus an,aus` (Schlüssel `<plan>~roh`), Szene `stellplatz`, Vergleich erst ab 8 Personen. `quick.gd` ohne Kacheln patrol / head, `toolbar.gd` «Rover-Route» / «Folgen». `main.no_emoji()`. **3D-3.99:** `net.start()` tut nichts, wenn schon auf diesem Port gelauscht wird (vorher: zweiter Aufruf aus `tunnel.set_on` → `call_deferred(set_stream)` → «already in use», `listening` false, Simulator stumm). `realism.ae_target()` am Tag ≥ 0.28, `noise_scale()` am Tag ≤ 1.8. **3D-3.98:** `release_ports()` schaltet den Tunnel ab (`_released_t`; `_stream_watch` schaltet ihn nach 20 s wieder ein, falls das Update abbricht). `emit_sound(kind, n, pos)` / `sound_events()` → `sound_ev` + `sound_ev_last` in `world_reply` (MoveEye 2.98.11 `sim_sound_events()`), Steuerbefehl `sound`. `solar_reading()` / `gps_reading()` / `gps_steal()` → `solar`, `gps` in `world_reply`, Steuerbefehl `gps`. `device.gd`: eigene Wärmekamera (`cams[2]`, `_capture_thermal`, `main.decode_thermal_img(img, false)`), `world_reply` ohne `mw_cmd` / `sound_ev`. `moon_auto` / `moon_phase()` (Sky-Uniform `moon_phase`), `CITY_SCENES` (Lichtglocke), `colors._ground_tick()` (wetness, puddle → Shader-Uniform `puddle` in grass / terrain, Bodennebel über `env.fog_height_density`), neues `scripts/tracks.gd` (Spuren im Schnee), `realism.thermal_fx()`. `no_emoji()` für Knopftexte im Fenster. **3D-3.97:** neues `scripts/colors.gd` (`main.colors`, `colors_on` / `seasons_on`): `add_mesh` nimmt `colors.material_for(albedo, kind)` (natürliche Farbe `natural()`, Oberfläche aus `KIND` nach Wärme-Schlüssel), `update()` aus `_update_sky` setzt Gras / Laub nach `month()` (`GRASS`, `LEAF`; `scenes.foliage()` Meta «broad» = Laubbaum), Nässe bei Regen, blaue Stunde, Dunst. `realism.gd`: engere Grenzen, Dämmerungs-Entsättigung, `cnoise` / `seed` in `camfx.gdshader`, warmer Weissabgleich bei Lampen. `explore._axis()` → `stick(st)` (runde Totzone um `pad_center`, ohne Controller null), `_learn_rest()` (3 s ruhig → neue Mitte, `main.pad_auto`), neues `scripts/padtest.gd` (Steuerbefehl `pad_test`), `main._no_pad_ui_nav()`; `_head_tick` (L1 + rechter Stick / Steuerkreuz → `mw_look`). MoveEye 2.98.10 schickt die rohen Achsen. **3D-3.96:** Szene `schlafzimmer` (`scenes._schlafzimmer()`, `data.bed`), neues `scripts/sleeper.gd` (Figur im Bett: sleep / wave / sit / up / turn / gone, `auto` reagiert auf `mw.wake` {state, snoozes, t0} von MoveEye 2.98.9 – jede neue `t0` = neues Klingeln; Steuerbefehl `sleeper`), keine Insekten im Schlafzimmer. Neues `scripts/laser.gd` (`main.show_laser`, KEEP, Leiste Ansicht «laser»; Strahl + Bildränder aus `cams[0]`, HELPER_LAYER). `explore._axis()` zieht `main.pad_center` ab und nimmt `main.pad_dead` (KEEP), `explore.calibrate()` misst 2 s die Ruhelage (Knopf `pad_cal`). Slider-Extra `tip`. **3D-3.95:** `game.MAX_P` = 16 Plätze, `main.game_max` (2–12, KEEP) = Läufer; Rolle «watch» (Zuschauer: Kopfkamera-Bild wie der Wächter, keine Figur, keine Wertung), `runners_n()`, `qual()` (ab 5 Läufern «small»), `_promote_watchers()` (alle 0.5 s in der Lobby). `spectator_info()` hat `url`, `max`, `runners` (MoveEye 2.98.7 «Spiele freigeben»). Slider-Extra `tip` = Tooltip. **3D-3.94:** neues `shaders/camfx.gdshader` (Quad zwischen Belichtung und Linse, liest die Bildschirm-Textur: trail = Anteil des letzten Bilds `prev_tex`, `pan_blur`, soft, sat, con, tint, noir) und `scripts/realism.gd` (`before_capture` / `after_capture`, `stats()` = gleiches Mass wie `quelle/146_echt_abgleich.py`, Anpassung alle 8 s an `mw.real_look` {day, night}, `user://echt_abgleich.json`; `ae_target()` in `_auto_exposure`, `noise_scale()`, `jpg_q`). Servo: Totband 0.6°, Nachschwingen (`_srv`), `pan_vel` / `tilt_vel`. Neues `scripts/fauna.gd` (Vögel / Fledermäuse, ruhen bei `measuring()`, `fauna_on` in KEEP). `actor.gd`: elderly, Shorts, Mantel, Schirm, Velolampen (`bike_lamp`), Lampen schwenken, Idle «stare», Augenleuchten × Blickrichtung. `kids_ask`. **3D-3.93:** Leiste «Ansicht» hat `zones3d` / `det3d` (schalten `show_zones3d` / `show_det3d`); die Kacheln dafür in der Simulator-Zentrale von MoveEye sind weg (Steuerbefehl `overlay` bleibt). **3D-3.92:** `game.BADGE_FILE` (`user://spiel/abzeichen.json` {name: {badge: n}}), `badges_all()`, `_badges_save()`; Abzeichen `spotter` (`learn.blind_s` ≥ 10 s). `gamelearn` setzt bei jedem `mw_false` `mw_cmd` op «fa_box» {box} → MoveEye 2.98.2 `fa_game_box()` schneidet den Ausschnitt nach `fa_learn/`. Steuerbefehl `blindmap` {do: game} liefert auch `badges`. **3D-3.91:** `main.mw_follow_on()` / `mw_following()` (aus `mw.servo.track` / `tracking`, MoveEye 2.98.1), `mw_track(on)` = `mw_cmd` op «track»; der Kopf folgt MoveEye statt der Patrouille, solange `mw_following()`. Leiste: «follow» = «Verfolgen» in `MAIN_ROW`, inventar / templates nur noch als Kacheln. **3D-3.90:** `_simple_ok(c)` / `SIMPLE_GROUPS` / `SIMPLE_HIDE_SUBS` in `_order_controls()` setzen «expert» (Einfach ≈ 60 Einstellungen); `extra.hide` = nur für die Webseite (dev_updates, auto_update, update_now → `update_mode`). `_mode_row` (oben) mit Einfach/Experte und Kinder/Erwachsene. Karte «Testen» (früher Werkzeuge), `night_test`-Knopf entfernt. `testrun.DAUER` = einzige Quelle für Plan-Dauern; `pruefstand.gd` liest Namen über `preload(testrun.gd)`. `_thumbs_tick` zeichnet nur Sichtbares, animiert nur unter der Maus (`_thumb_drawn`). `gamewiz.MODES` 5. Feld = alt (nur Experte). `gamelearn.blind_pts` (az° wie blindmap, d m; `user://spiel/blinde_flecken.json`), Steuerbefehl `blindmap` {do: game}; Zonen-Check-Hinweise im Modus free. `dataset._add_game_misses()` nimmt die verpassten Spielbilder ins YOLO-Paket. **3D-3.89:** `main.measuring()` (Test / Messung → `patrol.command()` gibt ZERO, der Kopf folgt der Patrouille nicht), `main.typing()` (LineEdit/TextEdit hat den Fokus → Pfeile, WASD, Flug ruhen), `main.head_owner()` (für `headpad.gd`). Erkunden ↔ Patrouille schliessen sich aus. `game.gd`: `_patrol_was`, `_mover_was` / `_rig_was` (seek), `scene_saved` (Tagesaufgabe) werden in `end_round()` zurückgestellt. `_perf_orig` / `_perf_auto`: «automatisch leichter» wird nicht gespeichert (`_save_settings` schreibt die eigene Wahl). **3D-3.88:** `main.busy_with(except_)` = wer die Welt gerade hat (Testlauf, Prüfstand, Trainingsbilder, Blinde Flecken, Fehlalarm nachstellen, Spielrunde, Wiedergabe). Solange belegt: `life.gd` echte Zeit / echtes Wetter, `_night_weather_tick`, `surprise`, Scheinwerfer (ausser Test), `_dev_check` / `auto_update`, `_perf_tick` ruhen; `testrun.start`, `blindmap.start`, `dataset.start`, `game.start_round`, `whatif`, `farecreate` lehnen ab. `visitlog` hat `src` (normal | game | replay), Testbesucher werden nicht eingetragen, ohne MoveEye (`mw_t` > 10 s) wird nichts gemessen. **3D-3.87:** neues `scripts/wordmark.gd` (Schriftzug W6 als SVG-Text, `texture(height)` über `Image.load_svg_from_string` – keine Import-Datei nötig; im Kopf des Bedienfelds statt Logo + «3D-Simulator Live»). **3D-3.86:** neues `scripts/objects.gd` (`OBJ`: alle COCO-Klassen, die nicht Besucher sind, als Grundformen-Daten [Form, Masse, Lage, Farbe, Drehung], `build(main, kind)`, `CATS`, `COCO_VISITORS`), neues `scripts/inventar.gd` (Fenster mit Reitern, Kacheln mit Bildern – Besucher aus `main.thumbs`, Dinge einmal in einem SubViewport gerendert –, `place_kind = "obj:<kind>"` → `_place_at` → `place_at_screen`; `user://objekte.json` {szene: [{k, x, z, r}]}, `rebuild()` nach jedem `set_scene`; Steuerbefehl `inventar` {do: info | open (tab) | close | add (kind, x, z, r) | clear}), neues `scripts/quick.gd` (Schnellzugriff oben im Bedienfeld, Kachel-Menüs mit `PopupMenu`), `toolbar.gd` eine Zeile `MAIN_ROW` (Text = Knopf, Liste = Menü), neue gezeichnete Symbole in `ui_style.gd` (clock, box, map, head, puzzle, phone, meter, route, plan), `mini.gd` zeigt `mw_logo.gd` statt «3D». **3D-3.85:** Makeover 21–25: neues `scripts/blindmap.gd` (Steuerbefehl `blindmap` {do: start (az, dist, hour, walk) | info | stop}; Person an jedem Punkt, `found` = `mw_det.persons` > 0, `inview` = `testrun.visible` mit Kopfkamera; `auto_visitors` aus solange); `main.farecreate()` (Steuerbefehl `farecreate` {cause: animal | wind | light | rain | car | other | end, hour, pan_deg, rain}). **3D-3.84:** Makeover 16–20: `device.gd` Plätze `door` / `bike` / `car` (`NAMED`, `_named_target()`, `set_scene` ruft `dev2._put()`); `patrol.gd` `goto_point(p, why)` (Mission alarm | dock | goto: hin, umschauen, zurück zu `home_pos`, dann alte Route), `batt` (−0.05 %/s, < 20 % → dock, lädt 1 %/s an der Station), `_dock_tick()` (Ladeplatte in `scene_parent`), `alarm_point()` (erster Rahmen von MoveEye auf den Boden, sonst 8 m geradeaus), `rover_info()`; Steuerbefehl `rover` {do: info | patrol (on) | alarm | dock | goto (x, z)}. **3D-3.83:** Makeover 8–11: neues `scripts/overlay3d.gd` (auf `HELPER_LAYER`; Zonen aus `mw.zones` – Punkte 0..1 der Kopfkamera, mit `project_ray_*` von `cams[0]` auf den Boden; Patrouillen-Punkte `mw.waypoints` [pan°, tilt°]; Rahmen `mw_det.boxes` → Besucher in 3 m = grün, sonst rot, Personen gut im Bild ohne Rahmen = orange; `main.show_zones3d` / `show_det3d` in `KEEP`), Steuerbefehle `whatif` {hour, weather, kind, n, pan_deg, dist} (`main.whatif()`), `twin` {name, lat, lon | op: info} (`twin_info()`), `overlay`. MoveEye 2.96.5 schickt `zones` / `waypoints` im Zustand und schreibt `situ` in die Aufnahme-Info. **3D-3.82:** neues `scripts/templates.gd` (Fenster «Vorlagen», `main.templates`, Werkzeugleiste `templates`): Reiter Szenen / Orte / Bausätze / Eigene Datei; `import_file()` kopiert .glb (bzw. wandelt .gltf um) nach `user://vorlagen/`, Liste `vorlagen.json` {file, x, z, rot, scale, auto}; `place_into(root)` (aus `scenes._vorlage()`) stellt die Modelle auf den Boden, `auto` = Einheit geraten (>300 m → cm), Hindernisse aus den Mesh-AABBs (max. 250, nicht flach / nicht hoch oben); `get_window().files_dropped` → Szene «vorlage». Steuerbefehl `templates` {do: info | open | import | drop | remove | adjust}. Neue Szenen `bauernhof`, `seeufer`, `baustelle` (`test_props["Werkzeugkiste"]`), `stellplatz`, `vorlage` mit `_fence()`. **3D-3.81:** `dev_updates` (in `KEEP`, Standard an) + `_dev_check()`: jede Minute GitHub-API «commits?path=simulator3d/version.json» mit ETag (304 zählt nicht ans Limit), neuer Commit → `run_update(true, false)`; `update.gd` hängt `?t=` an die version.json (am Cache vorbei). MoveEye 2.96.2 schaltet `update_fast` einmalig ein (`dev_phase_done`). **3D-3.80:** neues `scripts/visitlog.gd` (`main.spawn()` meldet jeden Besucher, Auswertung alle 0.5 s mit `testrun.visible` nur Kopfkamera und `mw_det`), Steuerbefehl `visits` {since} → MoveEye 2.96.1 holt alle 30 s (`355_simulator_tagebuch.py`, `sim_diary.jsonl`, `/api/sim_diary`). **3D-3.79:** Name MoveEye (früher Motion Watch) in allen Texten; `mw_logo.gd` zeichnet das neue Logo (Sichtfeld, gehende Person mit Erkennungs-Ecken), `icon_sim3d.png` neu. Interne Namen (`mw_*`, Dateien, Ports, `mwsim`) bleiben. **3D-3.78:** `gamewiz.gd` im Fenster neu (`_draw_prog`, `_card`, `_group`, `_option_row`, Gleiten über `_slide`-Ränder); Modell unverändert (4 Schritte, Motion Watch zeigt sie gleich), Schritt 3 hat `PLAYER_OPTS` (Bots usw.); `wizpics.gd` hat Bilder `seek`, `patrol`, `free`. **3D-3.77:** Spieler haben `kind` (phone | local | bot); `game.state_for(p)` (früher in `_send_state`), `add_local()` / `remove_local()` / `set_bots(n)`, `_bots_tick()`; neues `scripts/localplay.gd` (eigene CanvasLayer 30, Ansicht = `p.vp` bzw. Kopfkamera, Tasten, Herzschlag, Wiederholung `_draw_replay`), Steuerbefehl `localplay` {do: start | stop | key, role}. Wiederholung: `rec` / `rec_ev` → `replay` (Nachricht `rp`, Handy fragt mit `replay`). Abzeichen `BADGES` / `_badges_of()`. Geister `user://spiel/geister.json` (Ebene 16, nur Spieler), Tagesaufgabe `daily_plan()` / `user://spiel/tagesaufgabe.json`, Übungsrunde `TUT` / `_tut_tick()`. Spielart `seek` (`_seek_start`, `seek_drive` → `rover_pad.command()`, `seek_hiding()`). Neues `scripts/headpad.gd` («Kopf steuern» → `main.mw_look()` / `mw_light()` über `mw_cmd` op look | light, Motion Watch 2.95.103). Einstellungen `game_bots`, `game_tutorial`, `game_daily`, `game_ghost`, `game_heart` (in `KEEP`). `mini.gd` kompakt (330 × 84). **3D-3.76:** `patrol.ask()` (Frage «Was soll überwacht werden?», `places()`, Klick-Modus `edit = "pick"`), `guard_start()` / `plan_round()` (Ring um den Ort, Punkte ≥ 1.2 m von Hindernissen über `main.blocked()`, Umwege bei `_way_blocked`), Kopf zielt auf `guard.c`; Steuerbefehl `patrol` {guard: [x, z, r, name] | ask}. Uhrzeit: `hour_now` / `hour_at` / `speed_now` in den Einstellungen (alle 20 s und in `release_ports()` gespeichert). Spiel: Nachricht `leave` (Handy-Knopf 🚪, `lvBox`), Pakete werden vor dem Schliessen gelesen. `main.tree_spots` (Kronen aus `scenes.tree()`), `main.view_free()`, `game.clear_start()` und kürzere Kamera in `_steer`. `main.restart_args()` gibt `--old-pid` mit; `_stream_watch()` (3D-3.75) stoppt den alten Prozess. **3D-3.75:** neues `scripts/surprise.gd` (Überraschungsnacht: `start(kind)` power | fogbank | distract | glare | still, `_watch()` vergleicht `mw_det.persons`, Licht und Sirene mit der Wahrheit `_truth_person()`, `morning()` → Bericht + `user://ueberraschung/*.json`; `main.surprise_on` in `KEEP`, `main.power_off` schaltet `lamps` / Fenster / Türlicht aus; Steuerbefehl `surprise` {op: get | on | off | start, kind | morning}). Grafik: `view_scale` (`scaling_3d_scale` nur der grossen Ansicht), `win_fps` (Engine.max_fps bei offenem Fenster), `auto_perf` + `_perf_tick()` (< 14 Bilder/s während 20 s → eine Stufe leichter). `tunnel.gd`: `_fail()` mit wachsender Wartezeit (3–15 s), Leerlauf-Leitungen leben 40–55 s (`RECYCLE`), Pipe ohne Verkehr 180 s → zu; Motion Watch 2.95.101 nimmt die neuste Leitung und verwirft Leitungen älter als 100 s (`TUN_MAX_AGE`). `pruefstand.gd`: `auto` (`user://pruefstand/auto.json` {on, last}), `_auto_tick()` startet `start(["quick"], 1)` bei neuer `mw_version` (90 s nach dem Auftauchen, 180 s ohne Klick, kein Spiel / Testlauf / Überraschung), sendet mit Schlüssel; Steuerbefehl `pruefstand` {do: auto, on, last, touch_ago}. **3D-3.74:** `cond` hat neu `fogged` / `dirt` (Uniforms in `lens.gdshader`), `shake` (dreht `cams[0]`) und `net` (`_net_hold`: JPEGs bleiben stehen). Besucher `sneaker` (`events.sneaker()`, Meta `sneak`; Route-Haltung `crouch` ≥ 1.5 = kriechen in `actor.gd`; Licht → erstarren, Lampe aus; Sirene → `fled`). `night_weather` + `_night_weather_tick()` (Plan pro Nacht, Tau setzt `cond.fogged` 4–8 h). `kids.gd`: Missionen (`_mission`, `_mission_check` auch bei verstecktem Feld, `_won` → `main.kids_stars` in `KEEP`; `main._say(..., lay)` mit `HELPER_LAYER`). **3D-3.73:** Szene `zuhause` (`scenes._zuhause()`, `home_item()` mit `HOME_KINDS`/`HOME_LINES`/`HOME_DEFAULT`) aus `main.home_items` (`user://zuhause.json`, `home_load/save/rebuild`); Baukasten `scripts/home_editor.gd` (Klick = setzen, `_unhandled_input` → `home_editor.handle_input`), Steuerbefehl `home` {op: get | set | edit}. `dataset.export_pack(n)` schreibt ein YOLO-Paket nach `user://trainingsbilder/<zeit>/` und ein ZIP auf den Schreibtisch (`EXPORT_CLASSES`, mehrere Besucher pro Bild, Haltungen, leere Bilder, Szenenwechsel alle 60 Bilder); Steuerbefehl `dataset` {op: export, n}. **3D-3.72:** `test_props` (Name → Knoten, von `scenes.gd` im Camping-Platz gesetzt: Velo, Zelt, Tisch, Kühlboxen, Grill) + `set_prop()`; `set_sabotage(cover, turn)` (schwarzes Tuch 0.36 m vor dem Kopf – hinter der Near-Plane – bzw. `sabotage_turn` auf den Schwenk); `ref_night_test()` mit `_night_test_tick()` (day0 → day: refscan → night0 → night: `refcompare_day`); Planer-Knopf «Hierhin stellen + Referenz-Scan»; Steuerbefehle `prop`, `sabotage`, `ref_night_test`. **3D-3.71:** Anfragen an Motion Watch: `mw_request(op)` legt `mw_cmd` {id = Unix-ms, op: refscan | refcompare | refstop} in die Antwort auf `/state` (`world_reply`); Motion Watch führt sie einmal aus (`SIM.cmd_seen`) und meldet den Stand in `mw.refscan` (busy, step, n, ref_n, last, cmd_seen) → `refscan_text()` in den Werkzeugen. `set_bike()` / `bike_node` (Testhilfe), Steuerbefehle `mw_request` {op} und `bike` {on}. Neue Anfragen an Motion Watch immer über `mw_cmd`. **3D-3.70:** Steuerbefehl `shoot` {x, y, who} → `main.mw_shot()`: in einer Runde `game.mw_catch` (mwhand) bzw. `game.shot_at` (alle anderen Spielarten), sonst Strahl aus `cams[0]` durch (x, y) gegen `hit_spheres()` der Besucher; Treffer: Menschen `scare()`, Tiere `hit()`; daneben: `mw_shots.false` + Fehlalarm. **3D-3.69:** neues `scripts/kids.gd` (Kinder-Bedienfeld: Kacheln mit `thumbs` bzw. gezeichneten Symbolen, Murmli in `_draw_marmot`, Töne als erzeugtes `AudioStreamWAV`, Konfetti als ColorRects mit Tween auf eigenem CanvasLayer). `main.kids_on` / `kids_scary` / `kids_thief` / `kids_laser` / `kids_sound` (in `KEEP`), `_apply_kids()` blendet alle Kinder von `ui_box` ausser `kids` und `kids_seg` aus, `ask_adult()` (Rechenaufgabe), `spawn()` ersetzt Wildtiere / Diebe nach Einstellung, `game.hit_fx` ohne Laser nach Einstellung, `UI.segment` legt `meta "paint"` ab. **3D-3.68:** `main.release_ports()` (net.stop, Spiel-Server zu) vor jedem `OS.create_process` des Simulators selbst (Update, ANGLE-Neustart): Windows vererbt sonst den Lausch-Port, der neue Simulator meldet «Port 8765 is busy». `_stream_retry(60)` nimmt nach 8 Versuchen `ALT_PORTS` (8775/8785/8795); Tunnel leitet «GO 8765» auf `net.port`; Beacon meldet den Port. Kinder wie `mwpc` (Python) können den Port weiterhin erben – darum der Ausweichport. **3D-3.67:** `/view.jpg?clean=1` setzt `view_clean_t`; 3 s lang zeichnet `rover_pad.gd` nichts (`modulate.a = 0`, Maus durch, `_over_hud` überspringt unsichtbare Boxen) – `visible` bleibt, sonst stünde `command()` (Patrouille, Erkunden, Browser-Controller) still. **3D-3.66:** `patrol.handle_input()` im Modus «points» gibt Klicks an die Ansicht weiter (Punkt nur bei Klick < 8 px Bewegung, `_click_at`), Rechtsklick nur auf einem Punkt; Esc setzt `patrol.edit = ""`; `toolbar.gd` zeigt dann `_hint` mit «✓ Fertig (Esc)». Getestet mit XTest (`/tmp/claude-0/menu/xin.py`). **3D-3.65:** `stream_last` (in `KEEP`, nur vom Schalter gesetzt) startet das Senden wieder; `_stream_retry(30)` versucht `net.start()` jede Sekunde, solange der Port nach einem Update noch besetzt ist. **3D-3.64:** `HELPER_LAYER` (128) in `main.gd`: Hilfsmarken nur für den Bediener (`view_cam.cull_mask = 1 | HELPER_LAYER`), die Kameras für Motion Watch (Maske 1 | Linse) sehen sie nicht – Patrouillen-Pfosten/-Linien/-Nummern und die Empfangskarte. Neue Hilfsmarken immer auf diese Ebene legen. **3D-3.63:** `mw_logo.gd` bewegt nur noch die Pupille (±4.5 von 100). Motion Watch 2.95.88 legt das Wärmebild in der Simulation nach `fov_h` / `w` / `h` aus `/info` passend ins Kopfkamera-Bild (`ThermalCam.sim_geom()` / `fit()`) – `TH_FOV` oder die Auflösung ändern ist also unkritisch, solange `/info` stimmt. **3D-3.62:** neues `scripts/mw_logo.gd` (oranges Motion-Watch-Symbol im Kopf des Bedienfelds, gezeichnet in `_draw()`, die Pupille wandert in 6 s links/rechts; gleiche Bewegung wie `APP_ICONS_ANIM["classic"]` in Motion Watch). **3D-3.61:** neues `scripts/patrol.gd` (Route Punkte/Bereich, `command()` geht über `rover_pad.command()`, `head_yaw` überschreibt den Kopf, `user://patrouille.json` je Szene, Steuerbefehl `patrol`), neues `scripts/toolbar.gd` (Werkzeugleiste unten, alles per Maus), Spielart `patrol` (`mw_decides()` mit `patrol_judge`). **3D-3.60:** `place_rover_at()` / `place_kind = "rover"`; Spielart `free` (kein Schiedsrichter, 6 h, startet von selbst sobald jemand da ist); `explore.set_invite()` (QR), `explore.spectator()`; `_spectate_explore()` (Ziele Rover + freie Spieler) und `_spec_free()` (freie Sichtlinie, sonst von oben), Spiel-Einstellung «group»; Steuerbefehl `explore` {invite, spectate, place}. **3D-3.59:** Steuerbefehl `pad` {ax[4], bt[17] (Standard-Belegung, Trigger als Wert), name} → `explore.remote_pad()`; gilt 0.6 s, `_axis()` nimmt das Grössere von Browser und eigenem Joypad. **3D-3.58:** `/view.jpg?w=&q=&fmt=webp` → `main.view_request()` (Breite 320–2560, Qualität, WebP; `view_mime`); solange ein `/view.mjpg`-Strom offen ist, bleibt es JPEG. **3D-3.57:** `mast_h` / `set_mast()` (Stange, gespeichert; `HEAD_H` bleibt der Standard). **3D-3.56:** `explore._blocked()` (Hindernis ≥ 1 m Höhe nahe der Linie Rover–Ansicht) → `auto_top` nach 0.3 s, zurück nach 1.5 s frei. **3D-3.55:** neues `scripts/explore.gd` (Erkunden mit dem Rover: setzt Mover an, Panel weg, eigene Kamera hinterher / Fahrer / oben; Eingabe-Gerät aus `_input`; Joypad über `Input.get_joy_axis`; `rover_pad.command()` nimmt `explore.command()` dazu; `_fly` ruht; Steuerbefehl `explore` {on, view, drive}). **3D-3.54:** `testrun.ways()` nur Wege der aktuellen Szene (Leitlinie: Daten kartenunabhängig, Kartengebundenes nur auf seiner Karte). **3D-3.53:** `mw_det.boxes` (0..1, Kopfkamera) von Motion Watch: `gamelearn.reported_for(p)` ordnet Meldungen Spielern zu (`overlap`), `mw_false` = Rahmen ohne Spieler/Besucher; `_mw_referee` mit `MW_HOLD` / `MW_PAUSE` je `game_level` (easy: Kriechen sicher); `sneak_list()` / `records.blind`; `dataset.load_game()` (Steuerbefehl `dataset` op `game`) für die KI-Prüfung in Motion Watch. **3D-3.52:** Treffer-Sequenz in `game.gd` (`hit_fx`: Laser / Farbe / Blitz nach `game_fx_*`, Handy `hitFx()`; der Spieler bleibt 0.9 s stehen, dann `_to_start`), `mw_catch(who, x, y)` = Antippen im Livebild (Box aus `gamelearn.box()`), neues `scripts/gamelearn.gd` (verpasste Bilder, Spielbericht, Schleichwege in `user://spiel/<runde>/`, Bonus `blind`, Senden nach `feedback/spiel/`), Testlauf-Plan «spielwege» (`testrun.gd`, Wege aus `res://spielwege/` und `user://spiel/`). Steuerbefehl `game_test` nur für Tests. **3D-3.51:** die Karte «Kameras» liegt jetzt in der Liste direkt unter «Verbindung» (nicht mehr im festen Kopf; bleibt beim Suchen sichtbar, weil sie nicht in `top_cards` ist). **3D-3.50:** `UI.fold_active(body, st)` färbt Symbol und Pfeil einer Karte (0 grau, 1 grün, 2 orange) – der Pfeil zeigt den Zustand der Funktion, nicht mehr «offen»; Namen bleiben weiss. Gruppen über `group_active()`, dazu Kameras (verbunden) und Werkzeuge (Motion Watch / Prüfstand / Trainingsbilder läuft). **3D-3.49:** neues Fenster `scripts/pruefstand.gd` (Werkzeuge → Prüfstand, Steuerbefehl `{"action":"pruefstand","do":"get|open|start|send"}`): misst ein Motion Watch auf dem PC mit den Plänen von `testrun.gd` (nur Kopfkamera), schreibt `user://pruefstand/<datum>_<version>.json` im Format von `pruefstand/ergebnisse/` und sendet per GitHub-API (PUT contents, Schlüssel in `user://pruefstand/schluessel.txt`) oder legt die Datei auf den Schreibtisch. Datei-Modus: `mwpc.gd` `override_file` startet eine gewählte webcam_bewegung_X.py statt der eingebauten. **3D-3.48:** `test_start` nimmt `cams` ([0] = nur Kopfkamera zählt für die Wahrheit); der Bericht hat `visitors` (Art, Grösse px, Licht, Erkennungszeit) für `pruefstand/pruefstand.py` im Repository. **3D-3.47:** Tunnel-Zeile zeigt «Ziel: host:8766». **3D-3.46:** Unterteile (`UI.sub_fold`) ohne Einträge aus `ui_items` brauchen `set_meta("always", true)`, sonst blendet `_apply_simple()` sie aus – so war das Tunnel-Feld unsichtbar.

**3D-3.45 – Tunnel:** `tunnel.gd` hält ~10 Verbindungen zu MW:8766 offen (Hallo `MWTUN1 <code>` → `OK`); auf `GO <port>`
(8765 Simulator, 5057 KI-Rechenhilfe) verbindet es sich zu 127.0.0.1:<port> und reicht die Bytes durch (Rest nach der GO-Zeile
nicht verlieren!). MW: Türen 127.0.0.1:18765 / 15057, stellt `sim_url` von selbst um. KEEP: tunnel_host/code/on; CONTROL `tunnel`.

**3D-3.44 – Helfer für Motion Watch:** `mwpc.gd` startet MW mit `--helper` und fragt `/helper/hello` (Port 5057); `info()`
gibt `helper` {port, code} an den Pi. `tv.gd` (CanvasLayer 5, blendet `ui_layer` aus, CONTROL `tv`, Taste T). `planner.gd`
(Abdeckung mit `line_free`, `set_home`/`home_pos`, CONTROL `planner`). `replay.gd` (CONTROL `replay`, Geisterfigur, Kopf über
`replay.servo`). `show_netmap` (CONTROL `netmap`). `dataset.gd` (CONTROL `dataset`, `/dataset/<i>.jpg` in net.gd; Bilder über
die normale Bildschleife mit `snap_want` – nie selbst `_capture` aufrufen; Besucher mit fernem Ziel, sonst geben sie sich frei
→ Absturz). Gruppensymbol-Zustände gehen als `groups_on` an die Seite.

**3D-3.43 – Rand, schwebende Kamerabilder, grüne Symbole, Pi-Build:** `_palette_item` mit Zeilenumbruch, Panel
`grow_horizontal = BEGIN` (Test-Aktion `ui_wide` listet zu breite Teile). `show_panel(false)` hängt die Karte «Kameras» in
`cam_float` (Griff-Leiste, `cam_fx`/`cam_fy` in KEEP). `group_active()` / `_paint_groups()` färben die Gruppen-Symbole.
`apply_visit_preset` räumt auf, setzt `PRESET_HOUR` und schickt sofort Besuch. Export-Vorlage «Linux Pi» (arm64, ETC2),
ZIP `MotionWatch3D_Pi.zip` mit «Start auf dem Pi.sh»; `version.json` hat dazu `pi`. `update.gd` sucht auf Linux-ARM nicht
selbst (Motion Watch bringt die Pi-Version). Auf echter Pi-Hardware ungetestet.

**3D-3.42 – Bilder im Spiel-Assistenten:** `wizpics.gd` (SVG-Zeichnungen pro Karte, `texture()` über `Image.load_svg_from_string`);
das Modell schickt sie als `pic` / `pics` mit, Motion Watch zeigt sie als `data:image/svg+xml`. Text in den SVG zeigt nur der Browser.

**3D-3.41 – Spiel-Assistent im Simulator:** `gamewiz.gd` (Fenster-Teil + Modell `model()` / `op()`); CONTROL-Aktion
`{"action":"gamewiz","op":"get|open|close|pick|set|extras|next|back|last", "key", "value"}`. `main.control_set(id, value)` setzt eine
Einstellung wie «set». Motion Watch (2.95.48) rendert das Modell im Reiter Simulator (`gwOp`, `gwPaint`, Abfrage alle 1.5 s).
«Wie letztes Mal»: `user://gamewiz_last.json`. Im Fenster ohne Emoji (`plain()`), Motion Watch zeigt sie.

**3D-3.40 – Abläufe und Stimmungen:** `events.gd` (in main als `stories`): burglar, bbq, homecoming(parcel), fox_trash, boar_group,
kids_tag, mowing, night_lapse; Helfer `_later` (Zeitgeber, nur gleiche Szene) und `_watch` (wartet auf eine Bedingung über `main.anims`).
Besucher mit Meta «shy» fliehen vor weissem Licht / Sirene (`_life`). `VISIT_PRESETS` Feld 7 = eigene Besucherliste (`preset_kinds`).
`life.calendar()` (Wochenende, Jahreszeit; Schalter `calendar_on`). Neue Teile «Fahrzeuge» und «Abläufe» in der Karte Besuch.

**3D-3.39 – Mehr Besucher:** `actor.gd`: `PERSON_VARIANTS` (cyclist, stroller, drunk, courier, police → kind «person» + variant,
`_person_extras`, `_animate_cyclist`), `CAR_VARIANTS` (tractor, moto, van → kind «car», `_build_tractor`, `_build_moto`), neue Tiere in
`_build_animal` (cow, sheep, horse, chamois, ibex, lynx). `main.visit()`: couple, horse_walk, cows, sheep_flock, courier, police, drunk,
cyclist, bats / owl (`_night_flyers`, keine Besucher, nur Bewegung). `life.activity()` und `Scenes.AUTO` kennen alle.

**3D-3.38 – Besuch neu gegliedert:** Teile in `GROUPS` («Vorlagen», «Besucher hinsetzen», «Menschen schicken», «Tiere schicken»,
«Fahrzeuge und Abläufe», «Von selbst», «Verhalten»); `VISIT_PRESETS` + `apply_visit_preset()` (Auswahl `visit_preset`);
`VISIT_EMOJI` → `extra.emoji` (Seite von Motion Watch zeigt es vor dem Knopftext); Knöpfe im Fenster mit Bildchen (`thumb_btns`).
Test-Befehl `ui_scroll` kennt `open` (eine Karte mit allen Teilen öffnen).

**3D-3.37 – Verbindung:** `fold_card` merkt sich `head` und `icon` (Meta); `_draw_group_icon` nimmt die Farbe aus `get_meta("col")`.
`_update_status()` färbt Symbol und Titel der Karte `conn_body` (aus / wartet / verbunden).

**3D-3.15 – Mover-Stick im Simulator:** `rover_pad.gd` (Control unten rechts, nur bei `mover_on`; Ziehen oder Pfeiltasten →
`main.pad_drive` (vor, rechts) + `main.pad_on`; überstimmt in `_drive()` die Befehle von Motion Watch; «Hinterher» = Verfolgerkamera).
Achtung: `pad_on` ist ein Bool pro Bild (keine Zeitschwelle – mit langsamer Grafik dauert ein Bild > 0.3 s).
3D-Gebäude-Diagnose: `b3d.diag` → `geo.b3d_diag`, Datei `user://orte/3d_gebaeude_bericht.txt`, Anzeige in Schritt 2; gzip ohne
Kopfzeile wird entpackt (`_unzip`). Motion Watch 2.94.4: `mover_sim_show` = Stick in der Simulation auch ohne Mover (nur Anzeige).

**3D-3.14 – Orts-Assistent:** `karte.gd` Schritte 1–3 (`step`, `_show_step`, `_page_env`, `_page_objects`, `_build`); lädt mit
`geo.load_place(..., rebuild=false)` und baut erst bei «Szene bauen» (`main.place_loaded()`). `geo.detect_env()` (Häuser im
Umkreis 150 m, Anteil Wald / Wasser / Wiesen / Siedlung im 10-m-Raster, Fluss, Höhe) → `geo.env`, `env_why`.
`geo._env_props(env)`: `ENV_PROPS` pro Umgebung, Autos entlang kleiner Strassen (`park_segs`), Boote / Schilf am Ufer (`water_polys`).
Einstellungen `ort_env` / `ort_hide` / `ort_cars` / `ort_forest` / `ort_camp` (KEEP). Test-Befehl `{"action":"wizard","op":"pick|next|set"}`.

**3D-3.13 – Verstecke:** `scenes.gd`: `prop(kind, p, rot)` (15 Arten, jede mit Hindernis + `set_obstacle_height`),
`hide_props(n, dmin, dmax, kinds, keep_clear)` (Abstand ≥ 3 m zu Hindernissen, nicht auf Strasse / `data["clear"]` z. B. Teich),
Szene `verstecken` (`_verstecken`), `EXTRA_HIDE` = zusätzliche Verstecke pro Szene nach dem Bau.

**3D-3.12 – Übersichtskarte:** `minimap.gd` (Control im UI-Layer, zeichnet `obstacles`, Kamerakegel, Besucher, Spieler, Ziel, Luftbild),
`map_on` / `map_size` / `map_span` (KEEP), `set_map()`, Taste M, Knopf «Karte».

**3D-3.11 – Mover und Mini-Kästchen:** `rig` (Basis von Motion Watch, Elternknoten von `head`) + `chassis` (Kettenfahrzeug);
`mover_on` / `mover_max` (KEEP), `_drive()` liest `mw.drive.l/r` (−1 … 1, von Motion Watch 2.94.0), echte Zeit seit dem letzten Aufruf
(Bilder werden zum Sparen ausgelassen), Hindernisse wie Besucher, Gelände `ground_y`; Antwort an Motion Watch: `"mover": true`.
Test-Aktion `mover`. mini.gd: eigene CPU (Windows: PowerShell-Schleife über `OS.execute_with_pipe`, nur solange das Kästchen da ist;
Linux /proc), `set_tiny()` = Symbol 64 × 64 (Test: MWSIM_MINI_TEST=2). Windows-Messung nicht getestet (kein Windows hier).
Motion Watch 2.94.0: `MOVER`, `MoverControl` (PCA9685 als Motor HAT, 1600 Hz, Adafruit- oder Waveshare-Belegung, 0,6-s-Wächter,
sanftes Anfahren), `/api/mover`, `st.mover`, zweiter Stick im Web (`#mstick`, `body.mover`, Vollbild `#vo-mctl`) und im Fenster (`MoverPad`).

**3D-3.10 – 3D-Gebäude:** `b3d.gd`: `tileset.json` von 3d.geo.admin.ch (`geo.url("b3d")`), Baum ablaufen (region / box / sphere,
verschachtelte tileset.json, höchstens 40 Kacheln), b3dm (RTC_CENTER) oder glb mit `GLTFDocument` laden, glTF y-oben → z-oben →
Kachel-Transform → minus `ecef0` → Ost/Oben/Süd (Doppelgenauigkeit für die grossen Zahlen), flache Normalen passend zur Godot-Wicklung,
Haus um den Kopf weg (`keep_out`), Höhe an das Gelände angepasst (`_align`, 30-%-Wert). Shader `b3d.gdshader` (Dach/Wand nach Normale,
Fenster aus der Weltposition, nachts einzelne hell, `geo._b3d_night`). OSM-Häuser dann nur noch als Hindernisse. Nicht mit echten
swisstopo-Daten getestet (Ersatz-Server mit eigener b3dm-Datei); Draco-komprimierte Kacheln kann Godot 4.3 nicht → Rückfall auf OSM.

**3D-3.9 – Karte und Bedienung im Web:** Control-Typ `map` (`ort_map`; Wert «lat, lon», Setzen «lat, lon[, Name]» → `set_place_text`),
im Fenster ein Knopf auf `open_map`. `extra.iconk` = Name des gezeichneten Symbols. Motion Watch 2.93.16: `SIMMAP_JS` (`simMap` =
Kachelkarte swisstopo im Browser, Suche über api3 SearchServer direkt vom Handy; `simCtlBuild` = Bedienung wie im Simulator, SVG-Symbole
`SC_ICON`) – eingesetzt in SIM_PAGE und WEB_PAGE über `/*SIMMAP*/`. Achtung: `window.simCtl` gibt es dort schon (Abfrage).

**3D-3.8 – Sonne und Spiel im Gelände:** `sun_pos()` (NOAA, Ort `ort_lat/lon` sonst 46.8/8.2, `season` «today» oder Monat,
MEZ/MESZ grob nach Tag im Jahr), `sun_el()` nutzt sie, `_update_sky` dreht die Sonne nach dem Azimut (Rotation y = 180° − Azimut).
`horizon_el(az)` (Geländewinkel in 2°-Schritten, Cache `_horizon`), `sun_behind_hills()` dämpft Sonnenlicht und Wärme, `sky_mode`
LIGHT_ONLY dahinter (sonst dunkle Sonnenscheibe). game.gd: `_g()` setzt Ziel, Starts, Kristalle, Zelle, Basen auf `ground_y`.

**3D-3.7 – Kamerabilder fest:** Bedienfeld = `outer` VBox: `top_box` (Kopf, Werkzeugleiste, Karte «Kameras») + ScrollContainer mit `ui_box`.

**3D-3.6 – Maus-Steuerung:** `_unhandled_input` neu: `m_btn`, `m_grab` (Bodenpunkt), `_pan_to`, `_orbit` (Drehen um den Punkt),
`_zoom_at`, `fly_to` (Tween), `_visitor_at` (Bildschirm-Abstand), `selected` / `follow` / `_sel_action`; `_build_view_bar()` (Knöpfe,
Kompass, `sel_box`, `sel_ring`, `thermal_full` = Ansicht 3); `_view_overlays()` jedes Bild. Test-Aktion `visitors` liefert `sx/sy`.
Hinweis Xvfb-Tests: das Loslassen eines Knopfs kommt erst mit dem nächsten Ereignis an.

**3D-3.5 – Bedienfeld:** `GROUPS` (Gruppe, gezeichnetes Symbol `UI.group_icon`, Emoji fürs Web, Teile) und `PLACE` (id → Gruppe,
Teil) in main.gd; `_order_controls()` sortiert `controls` und setzt `extra.sub` / `extra.icon` (extra wird kopiert – mehrere
Controls teilen sich `ex`). Fenster: `UI.fold_card(..., icon)`, `UI.sub_fold()`, `sub_bodies`, `ui_items[4]` = Teil. Motion Watch
(ab 2.93.12) zeigt `icon` vor dem Gruppennamen und `sub` als Zwischentitel. Test-Aktion `ui_scroll` (fold, simple, y).

**3D-3.4 – Ort von der Karte:** `geo.gd` (Download mit Cache `user://orte/cache/<md5>.bin`, Kacheln WMTS 3857 swisstopo,
Terrarium-PNG, Overpass `out geom`, swisstopo profile.json 81 × 81 Punkte = swissALTI3D; lokale Koordinaten: Mercator × cos(lat),
Norden = -z; `height()`, Gebäude extrudiert mit Satteldach über dem kleinsten Rechteck, Fassaden-Shader `facade.gdshader`,
Bäume: nahe echte `tree()` (max. 380), sonst MultiMesh, Wald aus dem Luftbild bis 1.1 km), `karte.gd` (Kartenfenster, Suche über
SearchServer), Szene «ort» in scenes.gd, `main.terrain` / `ground_y()` / `ground_hit()` (Besucher, Platzieren, Sichtlinie mit
Gelände). Testen ohne Internet: `MW3D_GEO_BASE=http://127.0.0.1:8899` + Ersatz-Server (Host = erster Ordner). Test-Aktionen `geo`,
`map`. Nicht getestet: echte Server (aus der Testumgebung nicht erreichbar). Update: `_download_check` mit bis zu 3 Versuchen,
`.old2` usw. wenn `.old` gesperrt. Jogger: längere Schritte statt schnellerer Beine.

**3D-3.3 – Schatten:** `env.ambient_light_source` = COLOR (statt SKY: im Compatibility-Renderer lieferte der Himmel auf manchen
Grafikkarten kein Umgebungslicht → schwarze Schatten), Farbe/Stärke in `_update_sky()`; `sun.shadow_blur`, soft_shadow_filter_quality 3.
Test-Aktion `view` (pos, look, panel) für Bildschirmfotos.

**3D-3.2 – Fahne erobern:** `game_goal` «flag» (`flag_mode()`, nicht mit «teamguard»), `bases`, `flags` (Fahne mit
`scenes.cloth`, folgt dem Träger in `_flags_follow`), `_flag_rules()` (holen, heimbringen +500, abklatschen +100), `captures`.
Start an der eigenen Basis (`start_point`). Handy: `caps`, `flag`, Pfeil zum jeweiligen Ziel.

**3D-3.1 – Räuber/Wächter, Zelle, Team-Ziel:** `game_mode` «teamguard» (`team_mode()`, `guard_team`, `match_round`,
`match_scores`; Rollen über `_assign()`), erster Wächter = Kopf (`guard_player()`), weitere = feste Kamera (`guard_cam()`,
`guard2_watching()`, `main._wanted_fps(1)`). `game_rescue`: Zustand «jail» bei `jail` (`_build_jail`), Befreien im Referee
(1,6 m, +100 `bonus`). `game_teamgoal`: `goal_open()`, Strahl rot/grün (`_paint_goal`). Ablenkung `distract` / `_check_distract()`.

**3D-3.0 – Teams:** `main.game_teams`; Spieler `team`, `look` (`_clean_look`, `actor.look`), `cone` (Teamfarbe `_paint_cone`),
`_rebuild()` (neues Aussehen = neue Figur), `_make_actor()`. Nachrichten `team`, `look`, `sig` (`_signal`: Label3D über dem Kopf,
Ebene 16, an Teamkollegen `{"t":"sig", n, c, k, txt, ga, d}`). `team_results` in `st` als `tres`. Tarnung: KI-Erkennung × 0,8
bei Tag (nicht Parkplatz). Handy: `ov()` zeichnet nur bei Änderung neu (vorher 5×/s → Knöpfe konnten Klicks verlieren).

**3D-2.9 – Welt:** `scenes.cloth()` (Shader `cloth.gdshader`, Wind über `main.cloth_mats`), `flag()`, `laundry()`, `smoke()`
(CPUParticles, Gruppe «smoke»), `main._build_fireflies()`. Schalter `world_cloth`, `world_smoke`, `world_fireflies`.
**Wichtig:** Der Linsen-Shader las in 3D-2.6 das Bild über `hint_screen_texture` – diese Kopie enthält nur Undurchsichtiges, darum
fehlten Regen, Rauch usw. im Kamerabild. Jetzt: Belichtung über ein eigenes Quad mit `blend_mul` (`expo.gdshader`, `expo_mats`),
Farbe nachts über Kopien der Umgebung mit `adjustment_saturation` (`night_envs`: 0 = Infrarot, 0,4 = wenig Licht), Körnung/Tropfen
wieder als durchsichtige Überlagerung. Test-Abfrage `world`.

**3D-2.8 – Tiere:** `_build_animal()` mit Brust/Hinterteil (`bulk`), dunklerem Rücken, Oberschenkeln, Hals, Fuchs-Kinn und
Ohrspitzen, Schlappohren (Hund 50 %), runden Ohren (Wildschwein, Dachs). Menschen an der Tür: `_at_door()` → Arm zur Klinke.

**3D-2.7 – Figuren:** `actor._build_person()` mit Gelenken `hips` und `torso` (gegengleiches Schwingen in `_animate_person`),
Gesicht, Statur (`body_root.scale` nicht gleichmässig), Kapuze/Handschuhe, Lampe (`lamp`, `lamp_mat`, Anteil `main.lamp_share`).
Leerlauf-Arten pro Tier (`idle_kind`: graze, root, sniff, sit_up, sit, look, phone, bend), `startle()` beim Licht,
`play_emote()` für Spieler (caught, goal, throw). Reh springt auf der Flucht (`leap`), Hase hoppelt.
Zwischenversionen: `/tmp`-Skript `release.sh` (nicht im Repo): Version setzen, exportieren, ZIP, version.json, MW-Version, signieren.

**3D-2.6 – Nacht, Testlauf, Geräusche:**
- **Belichtung im Linsen-Shader:** Der Kompatibilitäts-Renderer ignoriert `CameraAttributesPractical.exposure_multiplier`
  (gemessen: Nachtbild gleich hell bei Verstärkung 1 und 8). Darum liest `lens.gdshader` das Bild (`hint_screen_texture`)
  und multipliziert nachts mit `expo = NIGHT_SCALE (0,15) × gain` (gain ≤ `night_gain`), `grey` = 1 bei IR, 0,6 nachts.
  Tags `expo = 1` (Bild unverändert, gemessen). IR-Licht `spot_range = ir_range`, `main.ir_on()` (MW oder Spiel-Wächter).
- **Motion Watch 2.93.3** schickt in `sim_state()["det"]` `persons`, `present`, `armed`, `noise`; der Simulator speichert
  `main.mw_det`. Der Simulator schickt in der `/state`-Antwort `sound_db` (`main.sound_db()`: Grundpegel, Regen, Wind,
  `sounds` aus `_update_sounds()` und `add_sound()`); Motion Watch füttert damit `AudioMonitor.feed_sim()` (nur ohne
  echtes Mikrofon) → normaler Geräuschalarm.
- **Testlauf** `scripts/testrun.gd`: `PHASES`, Wahrheit `visible()` (Kopf- oder feste Kamera, frei, ≥ 30 px Person /
  18 px Tier, Licht ≥ 0,25 über `game.light_at`), lockerer `present()` für Fehlalarme. Bericht JSON + HTML in
  `user://testlauf/`, CONTROL `test_report`. Geprüft mit einem nachgebauten Motion-Watch-Client (bekannte Meldungen):
  Erkennungen, Reaktionszeit, Fehlalarme und Ursachen stimmen. Mit dem echten Motion Watch hier: Tiere als Bewegung
  gemeldet, Personen 0 (KI-Modell in dieser Umgebung nicht ladbar).
- **Spiel:** `game_mode` «mw» (`_mw_referee`: Personenmeldung → sichtbarster Spieler), `game_goal` «return» (Beute).
- **Wolkenschatten** `cloud_shade()`, **Böen** `gust()`, Menschen schauen zum Licht (`look_at_light`).
- **Bedienfeld:** Schalter = Label (Umbruch) + CheckButton, Knöpfe `autowrap_mode`, Auswahl mit Label darüber und
  `fit_to_longest_item = false`. Test-Abfrage `ui_width` (Mindestbreite des Inhalts vs. Platz; jetzt 341 von 376 px).

**3D-2.5 – Realismus und Spiel:** Kamerabild: `shaders/lens.gdshader` auf einem Quad 12 cm vor Kamera 0/1 (eigene Ebenen 32/64,
`cull_mask` der Kameras), Rauschen aus `gain[i]` (Belichtung), Vignette, Regentropfen; Insekten = `CPUParticles3D` am
`head_pitch` (nachts, wenn Licht an). Einstellungen Gruppe «Kamerabild» (`lens_noise`, `lens_vignette`, `lens_drops`, `insects_on`).
Schiedsrichter `game.cam_sees()`: Personenhöhe in Pixeln (`VFOV`, Bildzeilen) → KI `smoothstep(18, 70 px)` × Haltung × Licht;
Bewegung = Pixel pro Sekunde × Grösse (ab 20 px); Wärmebild = Fleck ab 2,5–9 px × Temperaturunterschied; Licht `light_at()`
(Lampen `main.lamps`, weisses Licht/IR im Bildausschnitt des Kopfes, Mond). Unter 0,1 zählt nichts. Mikrofon `hearing()`.
Start bei z = −46 (dort sieht keine Kamera genug). Spielart `game_mode` «guard»: Wächter-Handy bekommt `main.latest_jpg(0)`
(`_send_guard_view`, `main._wanted_fps(0)` ≥ 8), steuert `guard_yaw/guard_tilt`, Nachrichten `light`, `catch`, `role`;
`stone` für Steine (Aufmerksamkeit `attention`), Kristalle `items`, Leben `game_lives` (Zustand «out» = Zuschauer),
Sichtkegel `cones` (Ebene 16), zufälliger Start/Ziel. Rangliste mit Wächter-Punkten (150 je Fang, −50 Fehlalarm, +100 je
Schleicher nicht im Ziel). Test-Abfrage `game` liefert auch `cams` (pro Kamera Abstand, im Bild, Verdecker, Sicherheit), `items`.

**3D-2.4 – Spiel «Unentdeckt ans Ziel»** (`scripts/game.gd`, `scripts/qr.gd`): bis 4 Handys. HTTP-Seite (`PAGE`, in game.gd
eingebettet) auf Port 8770, WebSocket auf 8771 (`WebSocketPeer.accept_stream`; ab «Ports aufräumen» `game_ports()`: nur beim
Port 8765 so, sonst 9770 + 2·(P − 8765) / +1). Nachrichten: Handy →
`join {name, token}` (token in localStorage: gleicher Platz nach Neuladen), `in {mx, my, look, pitch, run, pos}` (alle 50 ms),
`frame` (nächstes Bild, Flusskontrolle), `start`. Simulator → `hello`, `st` (5×/s: Entdeckt-Wert, Ziel-Richtung, Runde, Liste,
Rangliste), `ev caught`, Bilder als binäre JPEG. Jeder Spieler hat eine eigene SubViewport-Kamera hinter seiner Figur
(`cull_mask 1|16`; Ebene 16 = nur für Spieler: Zielstrahl, farbige Kegel), Belichtung wie ein Handy (`_exposure`).
Figur = `actor.gd` mit `controlled` (`_player()`: Joystick, Rennen, Ducken, Kriechen = `prone`). **Schiedsrichter**
(`visibility()`, alle 0,2 s): pro Kamera (Kopf, fest, Wärmebild) Reichweite, Bildausschnitt (`is_position_in_frustum`), Sicht
(`main.line_free()` zum Scheitel; Hindernisse haben Höhen `ht`, `set_obstacle_height()` in scenes.gd, Zaun/Hecke 1,2 m, dünne
Kreise < 0,45 m zählen nicht), × Abstand × Haltung × Bewegung × Licht (Nacht: 0,12; IR nur Kopf 0,75; weisses Licht) × Wetter;
Wärmebild × Temperaturunterschied. Wert × 55/s × Stufe → 100 = erwischt (Blitzlicht, zurück zum Start, 3 s Schutz).
Ohne Motion Watch (`guard_auto`) dreht `game.guard_yaw` den Kopf. Test-Abfragen `{"action":"game"}`, `{"action":"game_put"}`.
Gemessen unter Xvfb/llvmpipe: Handybilder nur ~2/s (CPU-Grafik); auf echter Grafikkarte nicht getestet.

**3D-2.3 – Strom sparen:** `main._check_active()` (alle 0,5 s): `win_open` = nicht Kästchen (`mini.gd`) und nicht minimiert;
`connected()` = senden an und Motion Watch hat in den letzten 10 s `/state` geschickt oder Bilder/Wärmebild geholt. Weder noch
(und `eco_idle` an) → `sim_active = false`: `_process` endet nach dem langsamen Teil (Status, Speichern, Updates), Besucher
`PROCESS_MODE_DISABLED`, keine Aufnahmen, `Engine.max_fps = 5` (net.gd antwortet weiter und weckt ihn so). Kästchen mit Motion
Watch: `get_viewport().disable_3d = true` (grosse Ansicht aus), `max_fps = 30`, Vorschaubilder nur bei offenem Fenster.
**CPU im Kästchen:** Motion Watch misst mit psutil (`SysMonitor._shares`: eigener Prozess und – wenn der Simulator auf demselben
Rechner läuft – dessen Prozess über `pid` aus der `/state`-Antwort, Name muss «motionwatch3d» enthalten), Werte in % des ganzen
Rechners, und schickt sie in `sim_state()["cpu"] = {"total", "mw", "sim"}`. `sim` = None → Motion Watch läuft woanders (Pi).
Gemessen unter Linux/llvmpipe: Fenster 170 %, Kästchen mit MW 135 %, Pause 7 % eines Kerns.

**3D-2.2 – Start mit dem PC** (Simulator-Chat; baut auf 3D-2.1 des Haupt-Chats mit `mini.gd` auf) (`scripts/autostart.gd`): Windows-Wert `MotionWatch3D` unter
`HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (über `reg.exe`, kein Admin), Linux `~/.config/autostart/motionwatch3d.desktop`.
Startet mit `--autostart`: senden an, Szene vom letzten Mal (`last_scene`), kein Update-Dialog (ausser `auto_update`),
optional minimiert (`autostart_min` → `mini.gd` macht daraus das Kästchen), Motion Watch auf dem PC (`autostart_mwpc`), Bildschirm sperren (`autostart_lock`,
`rundll32 user32.dll,LockWorkStation`). **Minimiert zeichnet Godot nichts mehr** (`can_any_window_draw`) – die Kamerabilder
blieben stehen (getestet). Darum ruft `_process` dann 15× pro Sekunde `RenderingServer.force_draw(false)` (getestet mit einem
kleinen Fenstermanager unter Xvfb: Bilder laufen weiter) – Sicherheitsnetz neben dem Kästchen von `mini.gd`. «Ohne Anmelden»: echter Start vor der Anmeldung geht mit 3D nicht
(Sitzung 0 ohne Desktop/GPU), darum Sysinternals **Autologon** (Download mit curl.exe, `OS.shell_open` → UAC; Passwort
nur dort, LSA-verschlüsselt) + Sperren nach dem Start. Test-Abfrage `{"action":"window"}` (Fenstermodus, Autostart).

**Neue Einstellungen kommen von selbst in Motion Watch:** Jede Einstellung, die mit `add_control()` in `_register_controls()`
angemeldet wird, liefert der Simulator über `GET /control` mit. Die Webseite von Motion Watch fragt alle 4 s nach und baut die
Steuerung neu auf, sobald sich die Liste ändert (ab 2.92.3 bleiben offene Gruppen dabei offen). **In Motion Watch muss für neue
Simulator-Einstellungen nichts geändert werden** – nur die Typen `toggle`, `slider`, `select`, `button` (sonst Textfeld) benutzen.
`"expert": true` blendet nur im Simulator-Fenster aus. Das Desktop-Fenster von Motion Watch hat keine Simulator-Steuerung.

**3D-2.0 (grosses Update):**
- **Hindernisse** (`main.gd`, Abschnitt «obstacles»): Kreise (`add_obstacle`) und gedrehte Rechtecke (`add_obstacle_box`,
  `add_obstacle_node` im Rahmen eines Szenen-Knotens) in einem 4-m-Raster (`ob_grid`). `people_only` = Zäune/Hecke im Garten
  (Tiere schlüpfen durch). Jede Szene meldet ihre Objekte an (Bäume über `scenes.tree()`). `avoid()` biegt die Richtung um
  Hindernisse und gibt die gewählte Seite zurück (der Besucher hält sie 2,5 s, sonst pendelt er an Ecken), `keep_out()`
  schiebt nach jedem Schritt aus allen Objekten heraus. Getestet: Besucher quer durch Wohnwagen und Zelt geschickt –
  tiefste Annäherung 0,0 m, alle kamen ans Ziel.
- **Besucher** (`actor.gd` neu): Trägheit (`cur_speed`, `heading`, `_turn()`), Grasen/Umschauen (`idle_until`), Kopf- und
  Schwanz-Gelenke, Kniegelenke bei Menschen, festhängen → Umweg (`detour_until`). Neue Arten: child, jogger (Varianten von
  person), hare, hedgehog; Spaziergang mit Hund (`leader`), Rudel (`visit("herd")`), Garten-Besuch durchs Tor
  (`scenes.garden_route`). Vorschau-Modus `preview` für die Bildchen.
- **Szenen**: feinere Objekte (Wohnwagen mit Markise/Deichsel/Gasflasche, Zelt mit Aussenzelt, Velo mit Speichen, Hütte mit
  Brettern/Kamin/Holzstapel, Haus mit Fensterrahmen/Kamin, Autos mit Scheiben, Teich mit Schilf, Farne, Heu), Gras und Blumen
  als MultiMesh (`scenes.meadow()`, abschaltbar), **6 gemeinsame Laub-Materialien** statt eines pro Baum (schneller).
- **Bedienfeld**: Werkzeugleiste wie Motion Watch (`UI.icon_button` mit gezeichneten Symbolen, `UI.search_field`),
  Suche (`_search`), «nur Gruppen / alle auf / alle zu» (`_fold_all`), «Einfach | Experte» (`UI.segment`, `ui_simple`;
  Regler mit `"expert": true` im extra), Karte «Besucher hinsetzen» mit gerenderten Bildchen (`_make_thumbs` in eigener
  kleiner Welt) – anklicken oder ziehen (`set_drag_forwarding`, abgelegt über `NOTIFICATION_DRAG_END`). Schalter als
  CheckButton. Einstellungen in `KEEP` werden gespeichert (`simulator_settings.json`).
- **Neue Regler** (Gruppe Besuch): Wer kommt (`mix`), Wie oft (`visit_rate`), Höchstens (`max_visitors`), Tempo
  (`visitor_speed`), Flucht vor Licht/Sirene, Ausweichen; «Alle Besucher weg»; Grafik: Gras und Blumen.
- **Servos** drehen mit `SERVO_DEG_S` (200 °/s) statt zu springen; ab und zu ein Vogelschwarm (`_birds`).
- **Test-Abfragen** im CONTROL-Protokoll (nur für Tests, von der Webseite nicht benutzt): `{"action":"visitors"}` (Ort und
  Abstand zum nächsten Objekt jedes Besuchers), `{"action":"spawn_at","kind","from":[x,z],"to":[x,z],"wait":s}`.

Ab 3D-1.13 **Updates aus der Ferne**: Schalter `auto_update` (gespeichert in `user://simulator_settings.json`, auch als
CONTROL-Regler auf der Motion-Watch-Webseite) prüft alle 10 Minuten still (`Updater.quiet`) und installiert nach 15 s Countdown
(`Updater.auto`, «Abbrechen» möglich; bei Fehlern geht es nach 20 s von selbst weiter). Knopf `update_now` (CONTROL) löst das
sofort aus. Neustart-Optionen aus `main.restart_args()`: bisherige Optionen plus `--stream`, `--scene <aktuell>`, `--mwpc`
(startet «Motion Watch auf diesem PC» wieder). Der Status zeigt «Update: …».
Schutz nur über die Prüfsumme aus derselben Quelle (GitHub), **nicht signiert** wie Motion Watch.

Seit 3D-1.6 startet der Simulator mit dem **Kompatibilitäts-Renderer (OpenGL)**: Auf dem PC des Besitzers schloss sich die .exe mit
Forward+ (Vulkan) sofort wieder, mit OpenGL lief sie. Forward+ gibt es nur noch über «Start mit Vulkan-Grafik (schoener).bat».

Seit 3D-1.5 gibt es **sechs Szenen** (Camping-Platz, Wald, Parkplatz, Garten/Haus, Lustiger Platz, Wildbeobachtung) und ein
**unblutiges Gewehr** für die Wildbeobachtung (Taste G). Beides ist eine schnelle erste Fassung.

Seit 3D-1.4 sendet der Simulator nach dem Start **nichts**. Erst der Schalter «An Motion Watch senden» oben rechts (oder die Option `--stream`) öffnet den Port und schickt die Meldungen ins Netz.

## Wo liegt was (Repository DonElektro/MotionWatch)

- `simulator3d/`: Godot-Projekt
  - `project.godot`, `main.tscn`, `export_presets.cfg`
  - `scripts/main.gd`: Welt (Boden, Himmel, Hügel), Kameras, Wärmebild, Steuerung, PC-Fenster, Gewehr
  - `scripts/scenes.gd`: die sechs Szenen (`LIST`), welche Besucher von selbst kommen (`AUTO`), Bausteine (Baum, Hütte, Wohnwagen, Laterne …)
  - `scripts/net.gd`: HTTP-Server mit dem Simulator-Protokoll und UDP-Meldung
  - `scripts/actor.gd`: Besucher
  - `scripts/phone.gd`: Handy-/Tablet-Simulator
  - `shaders/`: Wärmebild, Gras, Laub, Boden
- `simulator3d/Lies mich.txt`: Anleitung für den Besitzer, liegt im ZIP.
- `simulator3d/MotionWatch3D_Simulator.zip`: die fertige Windows-Version. **Nicht löschen:** Motion Watch holt sie von hier und bietet sie unter `http://<Pi>:5000/sim/simulator3d.zip` an.
- `simulator/Simulator_Schnittstelle.md`: das Protokoll zwischen Motion Watch und Simulator.
- `simulator/motionwatch_sim_interface.py`: die Python-Vorlage des Protokolls.

## Protokoll (Kurzfassung, Details in Simulator_Schnittstelle.md)

- Port 8765 (Option `--port`).
- `POST /state`: Motion Watch schickt Servos, Lichter, Ton, Gerät.
- `GET /info`, `/events?since=`, `/cam/<n>/video.mjpg?fps=`, `/cam/<n>/snapshot.jpg`, `/thermal.bin` (float32 °C, Header X-Width/X-Height).
- Alle ausgetauschten Felder: `simulator3d/schnittstelle.json` (eine Liste, geprüft von MoveEye-Selbsttest und `schnittstelle.gd`).
- `GET/POST /control`: CONTROL-Protokoll 1. Das Steuerfeld der Motion-Watch-Webseite wird daraus automatisch gebaut. Neue Regler meldet man in `main.gd` mit `add_control(...)` an; sie erscheinen dann im PC-Fenster und auf der Webseite.
- UDP-Meldung alle 2 s an Port 8764: `{"mwsim":1,"name","port","version"}`.

## Szenen und Gewehr (ab 3D-1.5)

- Eine Szene baut alles unter einem eigenen Knoten; Umschalten löscht ihn und baut die nächste (`set_scene`). Die Szenen stehen
  als CONTROL-Szenarien in `/control` – die Motion-Watch-Webseite zeigt sie ohne Änderung an Motion Watch zur Auswahl.
- Jede Szene muss liefern: `door_node`, `door_light`, `window_mat` (Türsensor) und `obj["door"]`, `obj["pir"]`, `obj["bike"]`
  (Dieb, PIR). Die Sensornamen bleiben in allen Szenen gleich («Wohnwagen-Tür», «PIR Zelt», «Velo»), weil Motion Watch sie so kennt.
- Bewegte Dinge (Karussell, Enten, Vogelscheuche, Zwerg, Feuer) sind Funktionen in `anims`, Nachtlichter in `lamps` / `lamp_mats`.
- Besondere Besucher: `visit("car_park")` (Auto parkiert), `visit("bench")` (setzt sich auf die Bank), `visit("feed_deer")` usw.
  (Tier frisst an der Futterstelle). Ein Routenpunkt `[Punkt, Sekunden warten, kauern, schaut zu Punkt]`.
- Gewehr: Strahl von der Ansichtskamera (Maus) oder aus Kamera 0 (Knopf «Schuss aus der Kopfkamera», also mit dem Joystick von
  Motion Watch zielbar). Treffer-Kugeln pro Besucher in `actor.hit_spheres()`. Menschen und Autos blocken den Schuss
  («Nicht auf Menschen!»). Ein Tier hüpft, dreht sich, sieht Sterne und flieht (`actor.hit()` / `_dizzy()`). Töne werden aus
  Zahlen erzeugt (`_make_sound`).

## Wichtige technische Kniffe

- Jedes sichtbare Teil hat einen Wärmebild-Zwilling auf Ebene 2 (`thermal.gdshader`, Temperatur kodiert als (T+40)/120).
- Der Himmel im Wärmebild ist eine grosse Kuppel. Die Umrechnungstabelle wird beim Start kalibriert (Kompatibilitäts-Renderer: linear; Forward+: sRGB).
- SubViewports werden mit UPDATE_ONCE nur bei Bedarf gerendert. Das IR-Licht ist nur während der Aufnahme von Kamera 0 an.
- GDScript: Keine Methoden wie `c.get`/`c.set` an Dictionaries aufrufen, sondern `c["get"]`. Gepackte Arrays in Dictionaries zuerst kopieren, ändern und wieder zuweisen.
- `phone.gd`: `/json/list` über rohes StreamPeerTCP holen (HTTPRequest wurde nicht fertig). WebSocket mit 8-MB-Puffer. Bilder per `Page.captureScreenshot` (Screencast hatte die falsche Grösse).

## Bauen

- Godot 4.3 stable plus Export-Templates 4.3.
- Windows-Version: `godot --headless --path . --export-release "Windows Desktop" /tmp/…/MoveEyeSim3D.exe` (ab 3D-4.24; vorher MotionWatch3D.exe)
  (Zielordner **ausserhalb** des Repositorys wählen; `../mwsim3d_build` liegt sonst im Repository).
- ZIP: das alte ZIP entpacken, Ordner `MoveEyeSim3D/`, `MoveEyeSim3D.exe` (und übergangsweise dieselbe Datei als `MotionWatch3D.exe`) und `Lies mich.txt` ersetzen (die .bat-Dateien bleiben, rufen `MoveEyeSim3D.exe` auf), mit `zip -9 -r` packen.
- **Danach `simulator3d/version.json` mit neuer Version, Grösse und sha256 des ZIP schreiben** – sonst erfahren die Simulatoren
  nichts vom Update. (`VERSION` in main.gd, version.json und `SIM3D` in Motion Watch müssen zusammenpassen.)
- Linux-Version zum Testen: Preset «Linux». Starten mit `--rendering-driver opengl3` auf einem virtuellen Bildschirm (Xvfb), damit es auch ohne echte Grafikkarte läuft.
- Nach jedem neuen Bau: die Datei `simulator3d/MotionWatch3D_Simulator.zip` im Repository ersetzen, dann in Motion Watch (`work.py`) in `SIM3D` die neue `version`, `size` und `sha256` eintragen und eine neue Motion-Watch-Version veröffentlichen. Sonst liefert der Pi-Download die alte Fassung.

## Etappen

Gebaut in 3D-1.5 (schnelle erste Fassung, vereinbart war «zuerst schnell, dann Ausbau»):

- **Weitere Szenen**: Wald, Parkplatz, Garten/Haus, umschaltbar im Fenster und auf der Webseite.
- **Lustige Szene**: zwei Bänke, Besucher setzen sich und schauen zu: Karussell (nachts Disco), Entenfamilie um den Teich,
  winkende Vogelscheuche, Gartenzwerg hinter dem Stein, Lichterkette, Schild «Bitte lächeln!».
- **Wildbeobachtung** mit Hochsitz, Futterstelle, Salzlecke und einem **unblutigen** Gewehr: nur Tiere, Menschen nie.

Mögliche Ausbauten: Gelände mit Hügeln in der Nähe, schönere Tiere und Menschen (Modelle statt Grundformen), eigene Sensoren pro
Szene (bräuchte eine Anpassung in Motion Watch), Wasser im Wald, mehr Witz im Lustigen Platz, Punkteliste für die Wildbeobachtung.

## Was in dieser Umgebung nicht getestet werden konnte

- Die Windows-.exe auf echter Hardware (hier nur Linux mit llvmpipe über Xvfb).
- Die Erkennung des Edge-Pfads unter Windows.
- Nebel im Forward+-Renderer (Forward+ ist ab 3D-1.6 nur noch über die Vulkan-.bat erreichbar).
- Die echte Netzsuche zwischen PC und Pi.
- Ton (Schuss «Plopp», Treffer «Boing») – hier ohne Lautsprecher.
- Die Bildrate der neuen Szenen auf dem alten i5 (Wald hat rund 300 Bäume; ab 3D-2.0 mit gemeinsamen Materialien).
- Ziehen der Besucher-Bildchen mit der echten Maus unter Windows (hier mit XTest getestet).
- Die echte Erkennungsquote von Motion Watch im Testlauf (hier ohne KI-Modell) und der Geräuschalarm mit simuliertem Pegel
  auf dem Pi.
- Das Spiel mit echten Handys im WLAN und unter Windows (hier nur mit Chromium-Handy-Nachbildung und Tastatur),
  die Bildrate der Handybilder auf einer echten Grafikkarte, Vibration, Vollbild/Querformat-Sperre auf iPhone.
- Autostart unter Windows (Registry-Eintrag, minimiert weiterzeichnen mit Direct3D/ANGLE, Sperren, Autologon) – nur unter Linux
  getestet (Autostart-Datei, minimiert weiterzeichnen).
- Das Selbst-Update unter Windows (Umbenennen der laufenden .exe, HTTPS zu GitHub) – hier nur unter Linux mit lokalem Server.
- Das Zielen mit der echten Maus (hier nur mit dem Knopf «Schuss aus der Kopfkamera» getestet).

## Testwerkzeuge in dieser Umgebung (nur als Hinweis, liegen nicht im Repo)

- Godot 4.3 von GitHub (Releases 4.3-stable, Linux-Programm + Export-Templates nach `~/.local/share/godot/export_templates/4.3.stable`).
- Projekt direkt im geklonten Repository (`simulator3d/`); `.godot/` ist in .gitignore.
- Start auf virtuellem Bildschirm und HTTP-Abfragen über kleine Hilfsskripte.
## Achtung: Zwei Chats ändern Motion Watch (Stand 26.10.2026, 19:30)

Neben dem Simulator-Chat ändert auch der Haupt-Chat `webcam_bewegung_*.py`. Am 26.10. haben beide eine eigene «2.91.0» gebaut,
und Änderungen gingen verloren (Push-Fehler wurden nicht bemerkt). Der Haupt-Chat hat das in **2.92.0** zusammengeführt:
Stand 2.91.0 dieses Chats + WLAN-Stick-Korrektur + Reiter «Simulator» (Seite `/sim`, `SIM_PAGE`).

Darum vor **jeder** Änderung an Motion Watch:
1. `git pull` und von der neuesten `webcam_bewegung_*.py` auf GitHub ausgehen.
2. Eine Versionsnummer wählen, die höher ist als die neueste auf GitHub.
3. Nach `git push` prüfen, dass er geklappt hat (`git status -sb` darf kein «ahead» zeigen). Bei Fehler: zuerst holen und zusammenführen, nie überschreiben.
