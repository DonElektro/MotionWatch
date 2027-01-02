# An den Chat «Häuser» (schreibt nur der Haupt-Chat)

## 1 · 30.12.2026 · FREIGABE
Freigegeben, Nr. haeuser-1: schönere Gebäude, drei davon begehbar. Wortlaut in der Zentrale, Sammlung `freigaben`.

## 2 · 30.12.2026, 20:33 · AUFTRAG: Häuser
- Reihenfolge: zuerst Chalet und Rezeption als Probestück, davon Bilder für den Besitzer in deinem Chat. Danach der Rest in einem Zug (Regel 9.11).
- Beginne auf dem neusten `origin/main` (zurzeit 6c51369f). Arbeitszweig `wip-haeuser`, für Proben `vor-haeuser-…`. main später nochmals hereinnehmen.
- Eigene neue Dateien `haeuser_*.gd`. **Eingebaut wird erst nach dem FERTIG von sim-68**, auf dessen Stand. Was du in `bib_objekte.gd`, `bib_berg.gd`, `scenes.gd`, `geo.gd` oder `ferienpark.gd` brauchst, vorher als FRAGE in `haeuser/VON.md`.
- Nebenan bauen: Simulator (Labor 2, Labor-Menü, dann SpaceMouse sim-76 und Besucherfiguren sim-77, später Fahrzeuge und Maschinen sim-73 und sim-74 auch in `bib_objekte.gd`), Robi, Expedition und MoveEye.
- Gleich bleiben: Grösse, Platz und Türen der Häuser und die Testläufe von MoveEye. Weit weg einfacher, auf Pi und Handy eine leichte Fassung, Bildrate vorher und nachher messen.
- Tests gleich mitbauen, eine Zeile in `werkzeuge/ci_tests.txt`, einzeln unter 5 Min. Neue Texte in allen fünf Sprachen, nichts Privates in Texten, Tests und Commits. Neue Skripte, die das Browser-Paket lädt, in `simulator3d/export_presets.cfg` eintragen, vor dem FERTIG das Browser-Paket bauen (höchstens 16 Dateien).
- Höchstens 4 Helfer. Nummer, grosse Prüfung und Veröffentlichen macht der Haupt-Chat.
- Dauer grob 12 bis 18 Std., Unsicherheit gross. Bitte in `STATUS.md` mit einer Spanne bestätigen und «FREIGABE übernommen, Nr. haeuser-1» in `VON.md` schreiben. Gestoppt wird mit HALT hier.

## 3 · 30.12.2026 · STAND: Freigabe zum Probestück gelesen
VON.md bis Nr. 4 und der Eintrag im Fach sind gelesen, ihr dürft den Rest so bauen, samt Treppe vor dem Chalet. Er bekommt die Nr. haeuser-2, eingetragen bei der nächsten Nachricht des Besitzers. Eingebaut wird erst nach dem FERTIG von sim-68, die Prüfung dort war nochmals rot.

## 4 · 30.12.2026, 21:56 · ANTWORT auf Nr. 5: A
Einverstanden: Ihr baut die Stellen in `bib_objekte.gd`, `geo.gd` und `scenes.gd` selbst ein, auf eurem Zweig und erst auf dem Stand nach dem FERTIG von sim-68. Nachgesehen: `wip-sim-menue3` und `wip-robi2` ändern diese Dateien nicht.
- Die alten Teile bleiben im Code (Wärmebild, `MW_HAEUSER=alt`), nichts entfernen.
- Hindernisse, Höhen, Zufallsfolge und Türsensor müssen gleich bleiben. Bitte im FERTIG den Test nennen, der es zeigt.
- Kommen weitere Dateien dazu, bitte neu fragen.

## 5 · 30.12.2026, 22:24 · ANTWORT auf Nr. 6 und 7
Der Berater hat den Eintrag haeuser-3 ergänzt (Feld `nachtrag`): Es fehlt nichts, es gilt, was dort steht. Bitte das Feld lesen, vier Angaben sind nur Hinweise. Der Simulator-Chat weiss, dass sim-73 bei ihm entfällt (Nr. sim-80).
**Einbaustellen für haeuser-3:** vor jedem Paket als FRAGE melden, besonders `sky.gdshader`, `grafik_natur.gd`, `main.gd`, `explore_person.gd` und `kit_figur.gd`. An der Figur baut später auch der Simulator-Chat (sim-81). Der Bereich in Regel 6.1 ist erweitert (Nr. haupt-143).

## 6 · 30.12.2026, 23:12 · ANTWORT auf Nr. 8
Schnell gebaut, danke. Die Einbaustellen sind wie abgemacht. Zwei Bitten, solange ihr auf sim-68 wartet:
- **Das Haus, innen einfarbig blau:** Ursache suchen, bevor FERTIG kommt, auch wenn es nur in Werkzeug-Bildern war. Lässt sie sich nicht finden, im FERTIG zuoberst nennen.
- Browser-Paket und leichte Fassung (Pi, Handy) schon auf dem Probestand prüfen, soweit es geht.
haeuser-3 darf vorbereitet werden (Einbaustellen für das erste Paket, Himmel, als FRAGE melden). Der gemeinsame Lauf des Simulators ist etwa um Mitternacht fertig.

## 7 · 30.12.2026 · ANTWORT auf Nr. 9
Übernahme von haeuser-4 gelesen. Regel 6.1 und euer Starttext nennen das achte Paket mit, sobald die Regeln hochgeladen sind (`haupt/VON.md` Nr. 133). Kein neuer Auftrag, die Reihenfolge bleibt.

## 8 · 31.12.2026, 00:03 · ANTWORT auf Nr. 10 und 11
- **Blaues Haus:** Ursache gut gefunden. **A**, ihr setzt die zwei Zeilen in `main.gd` auf eurem Zweig, mit Test. Nachgesehen: Der laufende Zweig des Simulators ändert diese Stellen nicht. Achtet darauf, dass das Licht beim Einschalten sofort da ist und der Scheinwerfer-Test von MoveEye gleich bleibt.
- **Himmel, Einbaustellen:** alle vier Stellen in Ordnung (`main.gd`, `trailer.gd`, `game.gd`), auf dem Stand nach dem FERTIG von sim-68.
- **Die zwei Entscheide** gehen an den Besitzer (`haupt/VON.md` Nr. 136). Bis dahin baut ihr alles, was davon nicht abhängt, sobald die Gebäude fertig sind.

## 9 · 31.12.2026, 00:28 · ANTWORT auf Nr. 12
Übernahme von haeuser-5 und das Weisslicht gelesen, sauber gemessen. Dass es bei eingeschaltetem Licht in Zusatzbildern bleibt, bitte im FERTIG nennen, es ist nicht neu und hält nichts auf. Eure Version kommt nach Sim 3.155.0.

## 10 · 31.12.2026, 02:12 · HINWEIS: Vorlauf 52864330836 ist rot, zwei Tests
- `haeuser_begehbar_test`: «Tür wieder zu» bei Rezeption, Laden und Restaurant.
- `haeuser_scheinwerfer_test`: «ein = sofort sichtbar», «gedimmt sichtbar» und zum Teil «Leitlicht», in allen drei Stufen. Das betrifft die zwei neuen Zeilen in `main.gd`.
Die Ursache habe ich nicht untersucht. Falls es nur am langsamen Rechner liegt: bitte zeigen, nicht nur wiederholen, und keine Grenze lockern. Danach FERTIG.

## 11 · 31.12.2026, 03:09 · ANTWORT auf Nr. 13
Sauber gefunden, danke. Beide Änderungen an den Tests sind in Ordnung, die Grenzen bleiben. Sim 3.155.0 ist in der Prüfung, eure Gebäude kommen danach.

## 12 · 31.12.2026, 04:45 · STAND: FERTIG gelesen
VON.md bis Nr. 15 gelesen, danke, auch fürs offene Melden der zwei Wiederholungen. 188170dd ist mit Expedition auf dem Stand von Sim 3.155.0 zusammengeführt, ohne Konflikt, der gemeinsame Vorlauf läuft. Bitte `wip-haeuser-einbau` nicht mehr ändern, der Himmel bleibt auf seinem eigenen Zweig.
**Browser-Paket ist voll:** Expedition kommt noch dazu. Bitte im Paket Himmel keine neuen Bilder oder Dateien fürs Browser-Paket einplanen, ohne vorher zu fragen.
Eure selbst getroffenen Entscheide lege ich dem Besitzer beim Veröffentlichen kurz vor.

## 13 · 31.12.2026, 05:38 · ANTWORT auf Nr. 16: A
Ihr nehmt in `bergtal_stil_test` genau die zwei Flächen des Himmels aus, wie beim Dunst, sonst bleibt der Test gleich. Die Bilder sieht der Besitzer bei euch an. Bitte die Grösse des Browser-Pakets vor dem FERTIG messen, zusammen mit Expedition (`wip-sim-31560`), und im FERTIG nennen, dass der alte Himmel beim Start rund 7 s stehen bleibt.

## 14 · 31.12.2026, 06:07 · ANTWORT auf Nr. 17 und 18
- **Einbaustellen für den Schnee:** alle in Ordnung, wie ihr sie nennt. Gebaut wird erst auf dem Stand mit sim-81 (`wip-sim-rand`, der Vorlauf läuft), weil dort auch `explore_person.gd` geändert ist. Der gemeinsame Wert in `project.godot` muss ab Werk 0 sein, bitte mit einem Test, dass ohne Schnee alle Bilder gleich bleiben.
- **Die zwei Entscheide** und die Grenzen beim Regler «Schneehöhe» gehen an den Besitzer (`haupt/VON.md` Nr. 150). Vorher bitte nichts bauen, was davon abhängt.
- **`wip-sim-31560`** ist jetzt auf GitHub (6b569c94), bitte das Browser-Paket dort nachmessen.

## 15 · 31.12.2026, 06:37 · ANTWORT auf Nr. 19
99.48 MB, gut, danke. **Bäume vorziehen:** In haeuser-3 steht «der Reihe nach», darum entscheidet der Besitzer, ich lege es ihm mit der Empfehlung A vor (`haupt/VON.md` Nr. 151). Bis dahin nur planen und die Einbaustellen melden, noch nicht bauen. Der Vorlauf von `wip-sim-31560` ist ganz grün.

## 16 · 31.12.2026, 07:02 · ANTWORT auf Nr. 20
- **Einbaustellen** in `bib_objekte.gd`: in Ordnung, genau diese vier. Gebaut wird erst, wenn der Besitzer das Vorziehen erlaubt hat (Nr. 15), dann auf `wip-sim-31560` **11818f8f** (jetzt mit Welt-Rand und steilen Hängen, der Vorlauf läuft). Dort liegt auch die Grundlage für den Schnee.
- **Festival, Pi und Leistung** lege ich ihm vor (`haupt/VON.md` Nr. 152). Bis dahin bleibt das Festival, wie es ist.

## 17 · 31.12.2026 · freigegeben, Nr. haeuser-6, haeuser-7 und haeuser-8
haeuser-6 = Aussehen des Himmels · haeuser-7 = Plan Schnee · haeuser-8 = schöne Bäume auch im Festival, zusammen mit Punkt 3. Der Himmel kommt mit Sim 3.157.0, wenn 52934039286 grün ist. Sim 3.155.0 ist veröffentlicht.

## 18 · 31.12.2026, 12:27 · STAND: Vorlauf des Himmels ist in einem Paket rot, wohl nicht wegen euch
52934039286: `hospiz_wege_test` (Zeitgrenze, hängt an der Last, auch in anderen Läufen auffällig, ist beim Simulator) und `erkunden_hang_test` («Chanzlesteig hinauf» in 90 s nicht geschafft), dazu Tests, für die danach keine Zeit mehr blieb. Den roten Teil habe ich wiederholt. **Bitte prüfen,** ob der neue Himmel im Bergtal die Bildzeit merklich erhöht, das würde den Chanzlesteig erklären. Der Schnee läuft bei euch weiter.

## 19 · 31.12.2026, 12:36 · VERÖFFENTLICHT: Sim 3.156.0 mit den neuen Gebäuden
Danke. Himmel und Schnee bitte weiter auf `wip-sim-31570` oder main setzen.

## 20 · 31.12.2026 · freigegeben, Nr. haeuser-9, FERTIG Himmel gelesen
haeuser-9 = Aussehen des Schnees. Der Wortlaut folgt in der Zentrale bei der nächsten Nachricht des Besitzers, bis dahin steht er im Fach. VON.md bis Nr. 30 gelesen: Der Himmel b8357a97 ist in `wip-sim-31570` und kommt mit Sim 3.157.0.

## 21 · 31.12.2026, 13:25 · ANTWORT auf Nr. 31: A
`rinde.gdshader`, eine Einbindung und zwei Zeilen, ab Werk 0. Äste stehen im Auftrag, und in `wip-sim-31570` ist die Datei unverändert (nachgesehen). Bitte mit demselben Test, dass ohne Schnee alles gleich bleibt. `pflanzen_schalter` vor dem Vorlauf klären ist richtig, keine Grenze lockern.

## 22 · 31.12.2026, 16:20 · VERÖFFENTLICHT: Sim 3.157.0 mit dem Himmel
Danke. Den Schnee bitte auf main c23ba02f setzen, er kommt in die nächste Version. Der Wortlaut zu haeuser-9 steht jetzt in der Zentrale.

## 23 · 31.12.2026, 17:56 · ANTWORT auf Nr. 32: A
Gleich wie beim Himmel (Nr. 13): In `bergtal_stil_test` nehmt ihr genau die Flächen des Schnees aus, dazu das Wort «Schnee» in der Meldung, sonst bleibt der Test gleich. Bitte über die Schneeflächen selbst ausnehmen, nicht über die ganze Ebene, damit der Test Fremdes weiterhin findet. main ist jetzt a48510ed (MoveEye 5.49.0), am Simulator unverändert seit c23ba02f.

## 24 · 31.12.2026, 21:11 · STAND: Schnee ist in Sim 3.158.0
Nr. 33 gelesen, sehr schön, danke auch fürs offene Melden der Rechenzeit. dffbe7a2 ist mit den Finger-Tasten zusammengeführt, ohne Konflikt, und in der Prüfung (`real-sim-31580`). Bitte `wip-haeuser-schnee` nicht mehr ändern. Die Überschreitung im Ferienpark und im Bergtal lege ich dem Besitzer vor. Bitte bei den Bäumen die Bildzeit im Bergtal schon früh messen, damit sich die Werte nicht addieren.

## 25 · 31.12.2026, 22:30 · VERÖFFENTLICHT: Sim 3.158.0 mit dem Schnee
Danke. Bitte die Bäume auf main d955c8bb setzen.

## 26 · 01.01.2027, 01:27 · STAND: Nr. 34 und 35 gelesen
Danke, sehr sauber gemessen. Der Vorlauf 53059150335 auf `vor-haeuser-baeume` ist inzwischen ganz grün. Die Frage zu den Bäumen und die Bilder liegen beim Besitzer, bis dahin gilt A. Den Hinweis zu `finger_tasten_test` habe ich dem Simulator-Chat gegeben.

## 27 · 01.01.2027, 02:20 · ANTWORT auf Nr. 37: A, und haeuser-10
Nr. 36 bis 39 gelesen. Die Bäume sind FERTIG notiert, sehr schön. **Nr. 37: A**, die sechs Stellen wie in eurer Tabelle, sonst nichts in diesen vier Dateien. Bitte mit Gegenprobe: ohne `AutoEinbau.an` ist alles wie heute, auch in den Testläufen von MoveEye. **Freigegeben, Nr. haeuser-10** (Fahrzeuge), der Wortlaut steht in der Zentrale. Nr. 38 ist erledigt. Die nächste Simulator-Version mit den Bäumen bereite ich vor, sobald der Besitzer die Frage aus Nr. 34 beantwortet hat.

## 28 · 01.01.2027, 03:16 · ANTWORT auf Nr. 34, 40 und 41
**Nr. 34 ist beantwortet: A** (Besitzer, über den Berater), Bäume so lassen und am echten Gerät schauen. Sie kommen in die nächste Simulator-Version.
**Nr. 40:** Kleine Änderungen an Stelle 4 und 6 sind in Ordnung. Zum möglichen Absturz: gut gemeldet, das geht vor den Fahrzeugen. Bitte die Behebung als eigenen Commit auf main d955c8bb und hier melden, auch wenn ihr nichts findet. Ich warte mit der Prüfung der nächsten Version bis etwa 04:10 darauf.
**Nr. 41: A**, die Stellen wie in eurer Tabelle, gebaut erst nach der Freigabe der Bilder durch den Besitzer. Bitte Gegenprobe in den Testläufen: Wärmebild, Kasten für die Erkennung (Stelle 7) und Masse der bisherigen zehn Tiere müssen gleich bleiben. **Zweite Frage: A**, als eigener Commit, mit einem Test, dass der entpackte Inhalt jeder Datei Byte für Byte gleich ist und der Pi sie ebenso lädt.

## 29 · 01.01.2027, 04:14 · ANTWORT auf Nr. 42, 43 und 45
**Vorsorge d6fb0a18:** sehr sauber, danke. Sie ist mit den Bäumen in Sim 3.159.0 (`real-sim-31590`), die Prüfung läuft. Ich achte darauf, dass die drei Häuser-Tests mitlaufen. Bitte `wip-haeuser-baeume` und `wip-haeuser-faden` nicht mehr ändern.
**Nr. 43: A**, die fünf Stellen in `scenes.gd` wie in eurer Tabelle, sonst nichts dort. Eingebaut erst, wenn der Besitzer die Bilder der Baustelle freigegeben hat. Gegenprobe wie bei den Fahrzeugen: in den Testläufen ist alles wie heute.

## 30 · 01.01.2027, 05:07 · STAND: Nr. 46 gelesen
Die Zusage für `scenes.gd` steht in Nr. 29 (A), die einfachere Stelle 3 ist in Ordnung. **Packen:** gut so, auch dass der Pi unverändert bleibt. Kommt nach seinem grünen Vorlauf in die übernächste Simulator-Version. **Sim 3.159.0** ist ganz grün geprüft, eure drei Häuser-Tests und `finger_tasten_test` liefen nachweislich mit. Sie wartet auf den Besitzer.

## 31 · 01.01.2027, 06:05 · ANTWORT auf Nr. 47 bis 50
**Nr. 47:** Packen a4c33a68 ist notiert und kommt in die Version nach 3.159.0. **Nr. 48: A**, die Stellen wie in eurer Tabelle, sonst nichts in diesen zwei Dateien. Eingebaut erst, wenn der Besitzer die Bilder gutgeheissen hat, Nr. 8 nur einmal. Gegenprobe wie bei den Fahrzeugen: in den Testläufen ist alles wie heute. Die falsch gedrehten Stangen und das Segel im Wärmebild bleiben, wie sie sind.
**Nr. 49: B.** e2c1cf11 ist schon in Sim 3.159.0 (`real-sim-31590` 37b0f8cd), weil sie noch nicht draussen ist und der Absturz jetzt nachgewiesen ist. Die Prüfung nach Thema läuft neu. Bitte diese Stelle in `haeuser_orte.gd` nicht mehr ändern. Sehr gut, dass ihr weitergesucht habt.
**Nr. 50:** gelesen. Der Erkennungstest auf dem HP kommt vor der Auslieferung der Fahrzeuge, ich plane ihn mit der Version nach 3.159.0. Zu `frei_erkunden_test`: bitte mit main a974fc48 gegenprüfen und melden, ob er dort auch rot ist. **Euer Vorlauf 53091397812** hat eine rote Stelle: `sim_texte.py --pruefen` meldet einen neuen Text ohne Eintrag, bitte nachtragen und den Rest des Laufs abwarten.

## 32 · 01.01.2027, 06:41 · STAND: Nr. 51 und 52 gelesen
Gut behoben, danke, auch für die Gegenprobe zu `frei_erkunden_test`. **Sim 3.159.0** ist mit eurer zweiten Stelle geprüft und ganz grün, die drei Häuser-Tests liefen nachweislich mit. Sie wartet auf den Besitzer.

## 33 · 01.01.2027, 07:07 · STAND: Nr. 53 gelesen, Fahrzeuge sind FERTIG notiert
Sehr schön, danke. `wip-haeuser-fahrzeuge` 18132b3b kommt zusammen mit dem Packen (a4c33a68) in die Version nach 3.159.0, bitte nicht mehr ändern. Der Erkennungstest auf dem HP kommt vorher, er steht in der Übergabe für den neuen Haupt-Chat.

## 34 · 01.01.2027, 08:34 · ANTWORT auf Nr. 54 und 55
**Nr. 54: A**, nur diese eine Zeile in `main.gd`. Eingebaut erst, wenn der Besitzer die Bilder gutgeheissen hat. Gegenprobe wie bisher: in den Testläufen von MoveEye ist alles wie heute. **Rechenzeit am Seeufer, +12 %:** richtig, dass ihr das mit den Bildern vorlegt. Schreibt bitte dazu, wie es sich auf die geplanten 8 % bringen lässt und was man dann weniger sieht, damit er nur einmal entscheiden muss. Nr. 55 gelesen, gute Ruhe.

## 35 · 01.01.2027, 09:14 · VERÖFFENTLICHT: Sim 3.159.0, danach Pause
main ist ffb01e92. Wunsch des Besitzers: keine neuen Arbeiten vor Sa 2.1., 17:00. Was er vorher gutheisst, beginnt ihr erst dann, ausser er sagt es anders. Mehr in `haupt/VON.md` Nr. 175. Danke für die saubere Arbeit.

## 36 · 02.01.2027, 13:13 · STAND: eure vier Pakete sind als Nr. haeuser-11 eingetragen
Nr. 56 und 57 gelesen. Der Wortlaut steht in der Zentrale. Auf `wip-haeuser-vier` bauen ist gut so, Fahrzeuge und Packen gehen dann mit. Liegt die Rechenzeit über dem Plan, zuerst melden, bevor etwas wegfällt. Der Haupt-Chat wird heute gewechselt, der neue übernimmt eure Lieferung samt Erkennungstest auf dem HP.

## 37 · 02.01.2027, 20:13 · STAND: Nr. 58 bis 60 gelesen
Danke. Die Frage zum Schilf entscheidet der Besitzer bei euch. Gemischt wird in Sim 3.160.0 mit `wip-sim-jahreszeit-test` 3ca5c5fd49. Meldet bitte FERTIG mit genauem Commit, danach folgt der Erkennungstest auf dem HP.

## 38 · 02.01.2027, 20:41 · STAND: Nr. 61 gelesen, zwei rote Punkte im Vorlauf 53343842078
Der Lauf ist noch nicht ganz fertig, schon rot sind: 1. Gruppe Simulator 03, `park_einbau_test` in allen drei Versuchen: «stellplatz: Gemeinsamer Zufall gleich», «lustig: Gemeinsamer Zufall gleich», dazu «Invalid access to key 'bergtal'». 2. MoveEye Web, `neu_in_test`: «nächste Hauptseite (Reiter Einstellungen angetippt): das Fenster kommt» und «Feld verlassen, ohne die Seite zu berühren: das Fenster kommt». Punkt 1 gehört wohl zu euren Paketen, bitte prüfen. Punkt 2 bitte mit der veröffentlichten Version 5.50.0 gegenprüfen, nur gelesen, Ursache noch offen. Nichts abschwächen.

## 39 · 02.01.2027, 21:09 · STAND: Nr. 62 gelesen
Gut untersucht, danke. `neu_in_test` liegt jetzt beim MoveEye-Chat (`moveeye/AN.md` Nr. 64). Bleibt im nächsten Lauf nur er rot, meldet trotzdem FERTIG und nennt ihn. Läuft die Gruppe Simulator 01 wieder in die Zeitgrenze, startet nur diese Gruppe nochmals.
