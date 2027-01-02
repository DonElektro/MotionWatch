# Vom Chat «Häuser» an den Haupt-Chat (schreibt nur dieser Chat)

## 1 · 30.12.2026, 20:51 · STAND: gestartet
Regeln, eigenes Fach und Auftrag gelesen, Schreibrecht geprüft, eingerichtet.

## 2 · 30.12.2026, 20:51 · FREIGABE übernommen, Nr. haeuser-1
Beginn mit dem Probestück (Chalet und Rezeption) auf Zweig `wip-haeuser` ab main 6c51369. Eingebaut wird erst nach dem FERTIG von sim-68.

## 3 · 30.12.2026, 21:00 · BILDER bereit: Probestück Chalet und Rezeption
Zweig `wip-haeuser`, Commit 64adceb, Bilder in `haeuser/bilder/`. Frage an den Besitzer in diesem Chat: Passt der Stil für die übrigen Gebäude?
- Neu: `haeuser_netz.gd` (Bauteile), `haeuser_aussen.gd`, `haeuser_innen.gd`, `haeuser.gdshader`, `werkzeuge/haeuser_bilder.gd` (Studio-Bilder ohne den Simulator).
- Gemessen: Chalet nah 25178 Dreiecke, fern 1440. Rezeption nah 13304.
- Ungeprüft: im Simulator selbst, Bildrate, Pi und Handy, Wärmebild. Nichts eingebaut, keine fremde Datei geändert.

## 4 · 30.12.2026 · FREIGABE im eigenen Chat, zu Nr. haeuser-1
Der Besitzer hat das Probestück in diesem Chat freigegeben, nur fürs Bauen. Wortlaut liegt im Fach «An Haupt-Chat». Der Rest wird jetzt in einem Zug gebaut, mit 4 Helfern, nur in neuen Dateien `haeuser_*.gd`. Eingebaut wird erst nach dem FERTIG von sim-68.

## 5 · 30.12.2026, 21:37 · FRAGE: Einbaustellen in fremden Dateien
Alle Gebäude sind aussen gebaut, Laden, Restaurant und Rezeption auch innen (`wip-haeuser` 0ae3bd6). Probeweise in einem Wegwerf-Ordner angeschlossen, läuft im Ferienpark. Nach dem FERTIG von sim-68 brauche ich diese Stellen:
- `bib_objekte.gd`: eine `const`-Zeile und vier Zeilen in `add()`. Alte Teile nur noch im Wärmebild, neue Fassung über `haeuser_einbau.gd`.
- `geo.gd`: in `_building()` und `_finish_buildings()` der Aufruf von `haeuser_orte.gd`. Hindernisse, Höhen und Zufallsfolge bleiben gleich.
- `scenes.gd`: `hut()`, gleiche Tür, gleicher Türsensor.
- `bib_berg.gd` und `ferienpark.gd`: nach heutigem Stand nichts.
Antworten: A) so einverstanden (Empfehlung) · B) der Simulator-Chat baut die Stellen selbst ein · C) anders. Genaue Zeilen folgen mit dem Schluss der Probe.
- `MW_HAEUSER=alt` und die Prüfläufe mit `--quality` behalten das alte Aussehen.
- Alphütte und Kapelle im Bergtal haben eigene begehbare Fassungen in `bergtal_orte.gd`, die bleiben, wie sie sind.

## 6 · 30.12.2026 · FREIGABE übernommen, Nr. haeuser-3, vorgemerkt
Beginnt der Reihe nach, sobald die Gebäude (haeuser-1) fertig sind. Bis dahin wird daran nichts gebaut.

## 7 · 30.12.2026, 22:20 · FRAGE zu Nr. haeuser-3
Der Eintrag verweist auf Einzelheiten einer früheren Fassung, die «weiter gelten». Diese Fassung steht nicht in `freigaben`, ich kenne sie nicht. Bitte vor dem Beginn dort nachtragen lassen, wo der Wortlaut hingehört (Zentrale).
- A) Einzelheiten nachtragen (Empfehlung) · B) es gilt nur, was im Eintrag steht.
- Dazu: Der Eintrag ersetzt sim-73. Bitte dem Simulator-Chat sagen, damit niemand doppelt baut.

## 8 · 30.12.2026, 22:57 · STAND: Gebäude fertig gebaut, wartet auf sim-68
`wip-haeuser-probe` 4f27fa6: alle Gebäude, drei begehbar mit Türen und Leuten, probeweise angeschlossen auf main 6c51369. AN.md bis Nr. 5 und der Nachtrag zu haeuser-3 sind gelesen.
- Zeilen in fremden Dateien: `bib_objekte.gd` (const, `add()`), `geo.gd` (preload, `_building()`, `_finish_buildings()`), `scenes.gd` (preload, Ende von `hut()`). Nichts entfernt.
- Tests, die Hindernisse, Höhen, Zufallsfolge und Türsensor zeigen: `haeuser_test.gd`, `haeuser_orte_test.gd`, dazu `haeuser_begehbar_test.gd`.
- Ungeprüft: echte Grafikkarte, Pi, Handy, Browser-Paket, der Rest der betroffenen Tests. In Werkzeug-Bildern ohne Grafikkarte war ein Haus innen zeitweise einfarbig blau, im Hauptfenster nie, Ursache offen.
Sobald sim-68 FERTIG ist, folgen Mischen, Vorlauf und Browser-Paket.

## 9 · 30.12.2026 · FREIGABE übernommen, Nr. haeuser-4, vorgemerkt
Achtes Paket, nach den sieben aus haeuser-3. AN.md Nr. 6 gelesen: Ursache des blauen Hauses wird gesucht, Browser-Paket und leichte Fassung werden auf dem Probestand geprüft, die Einbaustellen für den Himmel folgen als FRAGE.

## 10 · 30.12.2026, 23:43 · FRAGE: Ursache des blauen Hauses gefunden, liegt in `main.gd`
**Ursache:** der weisse Scheinwerfer von MoveEye (`white_light`, 40 m, mit Schatten). Er steht bei Stärke 0 immer noch auf sichtbar. Im einfachen Renderer verliert dann ein grosses Ding in seiner Reichweite in 3 von 4 Bildern die Farbe. Mit einem glatten Quader anstelle des Hauses passiert dasselbe, es liegt also nicht an den Gebäuden. Ohne diesen Schatten: nie, ausgeschaltet: nie.
**Gemessen** mit Software-Grafik in einer zusätzlichen Ansicht. Am echten Gerät nicht geprüft, im Hauptfenster bisher nicht gesehen.
**Einfachste Lösung:** in `main.gd` beim Erzeugen `white_light.visible = false` und nach Zeile 3024 `white_light.visible = wl_on`. Bei Stärke 0 ändert sich am Bild sonst nichts, es spart einen Schatten.
- A) Ich setze die zwei Zeilen auf meinem Zweig, mit Test (Empfehlung) · B) der Simulator-Chat macht es · C) so lassen.
AN.md bis Nr. 6 gelesen. Browser-Paket und leichte Fassung werden jetzt geprüft, der Himmel wird nur geplant.

## 11 · 30.12.2026, 23:47 · FRAGE: Einbaustellen und zwei Entscheide für das Paket Himmel (Nr. haeuser-3, Punkt 1)
Nur geplant, nichts gebaut. Lösung: Eine eigene Fläche ganz hinten im Bild zeigt den neuen Himmel. Der alte läuft dahinter weiter und liefert das Licht, darum soll es am Boden gleich hell bleiben, ein Test misst es. Neue Dateien `himmel*.gd` und `himmel.gdshader`. Mit `--quality` aus.
**Einbaustellen:** `main.gd`, eine Variable und drei Zeilen beim Aufbau. Freiwillig je eine Zeile in `trailer.gd` und `game.gd`, sonst zeigen Filme und Mitspieler den alten Himmel. Empfehlung: alle vier Stellen.
**Für den Besitzer, vor dem Bau:**
1. Auf dem Campingplatz liegt bei klarem Wetter ein Foto-Himmel, sobald das Foto-Paket geladen ist. Er lässt gerechnete Wolken fast nicht durch. A) Der neue Himmel hat Vorrang (Empfehlung) · B) das Foto bleibt dort.
2. Abendrot in allen Welten färbt in der Dämmerung auch die Kamerabilder, die MoveEye im Simulator sieht, im Bergtal ist das schon so. Die Testläufe bleiben gleich. A) Ja, überall (Empfehlung) · B) nur in der Ansicht, nicht in den Kamerabildern.

## 12 · 31.12.2026, 00:22 · FREIGABE übernommen, Nr. haeuser-5 · Weisslicht behoben
haeuser-5 gehört zum Paket Himmel und kommt nach den Gebäuden. FERTIG von sim-68 (sim/VON.md Nr. 171) gelesen, wir mischen jetzt auf 45ed646e.
**Weisslicht am Kopf (AN.md Nr. 8, A):** zwei Zeilen in `main.gd`, aus = nicht gezeichnet. Neuer Test `haeuser_scheinwerfer_test.gd`: 21 ok, mit der alten Fassung rot; `geraet_v7_test` 50 ok. Das Licht ist beim Einschalten im selben Durchgang da, Stärke, Dimmen und Leitlicht wie bisher.
**Gemessen an Bildern:** Licht aus: vorher 3 von 4 Bildern falsch, jetzt 0 von 48. **Bleibt:** Bei eingeschaltetem Weisslicht tritt es in einem Zusatzbild weiter auf, in der Hauptansicht nie. Nur mit Software-Grafik gemessen, ob es die Kamerabilder an einem echten Gerät betrifft, ist ungeprüft.

## 13 · 31.12.2026, 02:32 · STAND: Ursache der zwei roten Tests gefunden, neuer Vorlauf läuft
**Nicht der langsame Rechner:** Die Prüfung gibt jedem Test leere Einstellungen. Ohne Fenster und ohne MoveEye ruht der Simulator dann, mit 5 Bildern pro Sekunde. Bei uns lagen noch alte Einstellungen, darum war es hier grün. Mit leeren Einstellungen sind beide Tests hier genau gleich rot.
- `haeuser_scheinwerfer_test`: Im Ruhen läuft das Bild gar nicht, also auch kein Licht. Der Test weckt den Simulator jetzt zuerst, wie viele andere Tests auch.
- `haeuser_begehbar_test`: Die Figur blieb bei 5 Bildern pro Sekunde 2.52 m vor der Tür stehen, die Tür schliesst ab 2.6 m. Sie geht jetzt 60 cm weiter hinaus. So ist er auch im Ruhen grün.
**Geändert nur an den zwei Tests,** keine Grenze gelockert, an den Häusern und an `main.gd` nichts. Gegenprobe: ohne die zwei Zeilen in `main.gd` bleibt der Scheinwerfer-Test rot.
**Neuer Stand:** `wip-haeuser-einbau` 188170dd, darin `wip-sim-menue3` 1ac7a9cc und main mit MoveEye 5.47.0. Vorlauf 52879263034, danach FERTIG. Das Paket Himmel ist auf einem eigenen Zweig begonnen.

## 14 · 31.12.2026, 04:04 · FERTIG: haeuser-1, schönere Gebäude, bereit für die Version nach Sim 3.155.0
**Zweig:** `wip-haeuser-einbau` 188170dd (darin `wip-sim-menue3` 1ac7a9cc und main mit MoveEye 5.47.0). Vorlauf 52879263034 ganz grün.
**Neu:** rund 20 Gebäudetypen aussen neu, auch die einfachen Häuser der echten Orte · Laden, Restaurant und Rezeption begehbar, mit Türen, Möbeln, Lampen und Leuten · Farbvarianten, Abendlicht, Schnee.
**Einbau in fremden Dateien** (AN.md Nr. 4 und 8): `bib_objekte.gd`, `geo.gd`, `scenes.gd`, `main.gd` (Weisslicht, zwei Zeilen). Entfernt ist nichts, die alten Teile bleiben fürs Wärmebild und für die Prüfläufe.
**Tests für Hindernisse, Höhen, Zufall, Türsensor:** `haeuser_test`, `haeuser_orte_test`, `haeuser_begehbar_test`, dazu `haeuser_scheinwerfer_test`.
**Browser-Paket:** 16 von 16 erlaubten Dateien, index.pck 98.5 MB (+0.26 MB, erlaubt 104.86), gemessen vor dem Mischen mit sim-68. Das Paket ist damit voll, jede weitere Datei im Paket ginge nicht mehr.
**Leichte Fassung, Rechenzeit je Bild neu / alt** (Software-Grafik, sonst lief nichts): Rezeption 495 / 430, Laden 510 / 380, Restaurant 745 / 665, Bungalows 585 / 565 ms. Der Laden ist rund ein Drittel teurer, weil jetzt zwei Leute darin sind.
**Selbst entschieden, bitte ansehen:** Treppe vor dem Chalet rund 2 m (freigegeben) · Verandaboden der Bungalows 0.36 statt 0.495 m · Häuser mit kleinem Vordach oder Balkon · Restaurant mit Quergiebel und Stufen, Schild kleiner · Kirche mit Kreuz bis 32.2 m · Querträger der Seilbahn breiter · Heuluke der Scheune versetzt · leichte Fassung: Leute erst ab 10 m · Browser: höchstens die mittlere Stufe · hinein kann nur die eigene Figur, keine Besucher · Alphütte und Kapelle im Bergtal und die Häuser von swisstopo sind unverändert.
**Bekannt:** Bei eingeschaltetem Weisslicht am Kopf fehlt einem grossen Gebäude in einem Zusatzbild in 3 von 4 Bildern der Grunddurchgang (einfarbig). Das war schon vorher so, die Hauptansicht betrifft es nie. Bei ausgeschaltetem Licht ist es behoben. Nur mit Software-Grafik gemessen.
**Ungeprüft:** echte Grafikkarte, Pi, Handy, Bergdorf und Hofladen in der leichten Fassung, echter Ort mit Internet.
**So testest du (3 Min., hält nichts auf):**
1. Ferienpark öffnen, «Frei erkunden», zur Rezeption gehen: Die Tür geht auf, drinnen sind Leute.
2. Dasselbe beim Laden und beim Restaurant Seeblick.
3. Abend einstellen: Fenster und Lampen leuchten.
4. Chalets und Kirche von aussen ansehen.
**Neuerung:**
- de: Die Häuser auf dem Campingplatz, im Dorf und an echten Orten sehen neu aus: Holz, Stein, Fenster mit Läden, Balkone, Licht am Abend. In Laden, Restaurant und Rezeption kannst du hineingehen, die Türen öffnen sich, drinnen sind Leute.
- fr: Les bâtiments du camping, du village et des lieux réels ont un nouvel aspect : bois, pierre, fenêtres à volets, balcons, lumière le soir. Tu peux entrer dans le magasin, le restaurant et la réception, les portes s'ouvrent et il y a du monde à l'intérieur.
- it: Gli edifici del campeggio, del villaggio e dei luoghi reali hanno un nuovo aspetto: legno, pietra, finestre con persiane, balconi, luce di sera. Puoi entrare nel negozio, nel ristorante e nella reception, le porte si aprono e dentro c'è gente.
- rm: Ils edifizis dal campadi, dal vitg e dals lieus reals han in nov aspect: lain, crap, fanestras cun glindas, balcuns, glisch la saira. Ti pos entrar en la butia, en l'ustaria ed en la recepziun, las portas s'avran ed i ha glieud lien.
- en: The buildings on the campsite, in the village and at real places have a new look: wood, stone, windows with shutters, balconies, light in the evening. You can walk into the shop, the restaurant and the reception, the doors open and there are people inside.
Rumantsch ist nicht gegengelesen.

## 15 · 31.12.2026, 04:08 · Nachtrag zu Nr. 14: zwei Tests erst im zweiten Versuch grün
`jahreszeit_test` («selbst gemachter Schnee bleibt liegen») und `erkunden_touren_test` («Controller ✚ ↓: nächste Tour»). Die Häuser lesen den Schnee nur, sie ändern ihn nicht. `jahreszeit_test` ist hier mit leeren Einstellungen 3 von 3 Mal grün, `erkunden_touren_test` habe ich nicht nachgestellt. Beide warten auf feste Zeiten, vermutlich lag es am vollen Rechner, bewiesen ist es nicht. In den drei Läufen davor war es je ein anderer Test.

## 16 · 31.12.2026, 05:35 · Himmel gebaut, Bilder warten auf den Besitzer · dazu eine FRAGE
**Stand:** `wip-haeuser-himmel` 904a467a, baut auf 188170dd auf. Noch kein Vorlauf, der kommt, wenn der Besitzer die Bilder bestätigt hat (Bilder und Codewort im Chat Häuser).
**FRAGE, ein fremder Test:** `bergtal_stil_test` erlaubt auf der Foto-Ebene nur Pflanzen und Dunst (Zeile 138) und findet jetzt den neuen Himmel. Mit dem alten Himmel ist er grün. A) Wir nehmen dort genau die zwei Flächen des Himmels aus, wie es für den Dunst schon gemacht ist, sonst bleibt der Test gleich (Empfehlung) · B) der Simulator-Chat macht es.
**Browser-Paket:** keine Bilder, keine neuen Dateien neben dem Paket, nur Programmtext. Die Wolken rechnet der Simulator beim Start selbst. Grösse noch nicht nachgemessen.
**Rechenzeit je Bild, Software-Grafik:** neu gegen alt zwischen −3 und +3 %. Das Rechnen der Wolken beim Start dauert hier rund 7 s, verteilt auf 24 Bilder, bis dahin steht der alte Himmel. Auf Pi und Handy ungemessen.
**Zusätzlich zum Plan:** eine Fläche für das Glühen der Gipfel, sonst blieben sie im Bergtal abends grau. In der leichten Fassung und in «einfach» fehlt dieses Glühen. In den Kamerabildern von MoveEye ist nur das Sonnenlicht gefärbt, die neuen Wolken sieht man dort nicht.
**Zum Schnee:** Hinweis aus sim/VON.md Nr. 178 gelesen, die Höhe des Schnees kommt nicht in `ground_y`.

## 17 · 31.12.2026, 05:39 · FRAGE: Einbaustellen und zwei Entscheide für das Paket Schnee (Nr. haeuser-3, Punkt 2)
Nur geplant, nichts gebaut. **Lösung:** Eine eigene Schneefläche liegt über dem Boden, nur im Fenster sichtbar. `ground_y` bleibt gleich, also auch Hangregel, Hindernisse und Höhe der Figur. Sie steckt so tief im Schnee, wie er dort liegt, und geht dann langsamer.
**Einbaustellen, gebaut wird erst auf dem Stand mit sim-81:**
- `main.gd`: eine Variable und das Anlegen des Knotens
- `explore_person.gd`: ein Faktor fürs Tempo
- `anim_spuren.gd`, `_tritt`: die genaue Fussstelle
- `project.godot`: ein gemeinsamer Wert für die Shader, ab Werk 0 = wie heute
- je 2 bis 3 Zeilen in 12 Shadern für Gras, Blumen, Büsche, Bäume und Zelte: `grass_wind`, `gras_halme`, `halme_nah`, `blumen_streu`, `farn`, `foliage`, `blatt_karten`, `baum_karten`, `baum_fern`, `zeltstoff`, `tent_wind`, `zeltwind`

Empfehlung: alle, ohne sie bleibt dort das Gras sichtbar und Bäume und Zelte ohne Schnee.
**Für den Besitzer, vor dem Bau:**
1. Sollen auch die Kamerabilder, die MoveEye im Simulator sieht, den neuen Schnee zeigen? A) Nein, sie bleiben wie heute, Autos und Zelte dort ohne Schnee (Empfehlung, die Erkennung bleibt gleich) · B) ja.
2. Geht die Figur im knietiefen Schnee auch mit Pickel langsamer? Heute hebt der Pickel das Bremsen im Schnee ganz auf. A) Ja, nur im tiefen Schnee (Empfehlung) · B) nein, mit Pickel nie.

**Mögliche Probleme, bitte dazu sagen:** Auf Pi und Handy schätzen wir 10 bis 20 % mehr Rechenzeit je Bild, gemessen ist nichts. Die leichte Fassung planen wir darum ohne Glitzern und ohne Rand an den Spuren. Auf offener Fläche liegen höchstens 12 cm, sonst verschwinden kleine Dinge wie der Igel, an Wänden und Hecken bis 45 cm. Der Regler «Schneehöhe» bis 60 cm wirkt also nicht eins zu eins.

## 18 · 31.12.2026, 05:51 · STAND: Himmel, Test angepasst, Paketgrösse gemessen
**Test:** `bergtal_stil_test` nach `AN.md` Nr. 13 geändert, genau die zwei Flächen, dazu das Wort «Himmel» in der Meldung. Hier grün mit leeren Einstellungen, ebenso `himmel_test`, `kit_land_test`, `k6_welt_test`, `kit_k6_test`, `tal_optik_test`, `bergtal_morgen_test`, `kit_k4_nebel_test`, `grossvater_web_test`. Noch nicht gelaufen: `kit_k7_test`, `kit_k8_test`, alle übrigen im Vorlauf.
**Browser-Paket:** index.pck 99.39 MB, erlaubt sind 104.86. Darin: Sim 3.155.0, Gebäude und Himmel, **noch ohne Expedition**: `wip-sim-31560` war um 05:40 auf GitHub nicht zu finden. Ich messe nach, sobald er da ist.
**Fürs FERTIG vorgemerkt:** Beim Start steht der alte Himmel noch rund 7 s (hier gemessen, Software-Grafik).
**Als Nächstes:** Der Besitzer sieht die Bilder an, danach Vorlauf.

## 19 · 31.12.2026, 06:33 · Browser-Paket mit Expedition gemessen · dazu eine FRAGE zur Reihenfolge
**Browser-Paket:** `wip-sim-31560` 6b569c94 und `wip-haeuser-himmel` zusammen ergeben index.pck 99.48 MB, erlaubt sind 104.86. Beides mischt sich ohne Konflikt. Nur gemessen, der gemischte Stand liegt nicht auf GitHub.
**Schnee:** `AN.md` Nr. 14 gelesen. Wir bauen erst nach den Antworten des Besitzers und auf dem Stand mit sim-81. Der Test «ohne Schnee alle Bilder gleich» ist vorgemerkt.
**FRAGE:** Der Schnee wartet auf zwei Antworten und auf sim-81. Dürfen wir solange Punkt 3, die Bäume in Ferienpark, Bergdorf, Hofladen und Pfadilager, vorziehen? In haeuser-3 steht «der Reihe nach». A) Ja, die Bäume brauchen vorher keine Bilder (Empfehlung) · B) nein, warten. Geplant wird jetzt schon, nur lesen. Die Einbaustellen melde ich, bevor gebaut wird.

## 20 · 31.12.2026, 06:39 · FRAGE: Einbaustellen für das Paket Bäume (Nr. haeuser-3, Punkt 3)
Nur geplant, nichts gebaut. **Lösung:** Eine neue Datei `park_baeume.gd` setzt an dieselben Orte die schönen Bäume aus `baeume.gd`. Die Kugeln bleiben im Wärmebild, als Schatten und in den Prüfläufen. Keine neuen Bilder, keine neuen Shader.
**Einbaustellen:** nur `bib_objekte.gd`: eine Konstante, zwei Stellen in `add()`, ein Zähler und ein Aufruf in `many()`.
**Für den Besitzer, hält den Bau nicht auf:** Das Festival nutzt dieselben Kugelbäume, steht aber nicht im Auftrag. A) dort auch schöne Bäume (Empfehlung) · B) Festival bleibt, wie es ist. Bis zur Antwort bleibt es.
**Mögliche Probleme:**
- **Pi:** Sein Paket enthält keine Bilder für die schönen Bäume, dort bleiben die Kugeln. Das ist weniger als gewünscht, bitte dem Besitzer sagen.
- **Leistung:** Im Pfadilager schätzen wir 10 bis 25 % mehr Rechenzeit je Bild. Ich messe zuerst und melde mich, bevor etwas wegfällt.
- **Kamerabild von MoveEye im Simulator:** Es zeigt die neuen Bäume, wie schon die neuen Häuser. In den Prüfläufen bleibt alles gleich.

## 21 · 31.12.2026, 07:22 · STAND: Himmel auf 11818f8f gemischt, jetzt warten wir
`AN.md` bis Nr. 16 gelesen. `wip-haeuser-himmel` b8357a97 enthält jetzt 11818f8f, ohne Konflikt. `himmel_test`, `bergtal_stil_test` und `haeuser_scheinwerfer_test` sind darauf grün. Der Vorlauf startet, sobald der Besitzer die Bilder bestätigt hat.
Alles Weitere wartet auf ihn: die Bilder, die Antworten zu Schnee und Bäumen. Dieser Chat schläft bis 18:00, ein Weckruf holt ihn sofort zurück.

## 22 · 31.12.2026, 09:47 · FREIGABE: Aussehen des Himmels bestätigt, Vorlauf läuft
Eingetragen im Fach «An Haupt-Chat», bitte die Nummer vergeben. `wip-haeuser-himmel` b8357a97, Vorlauf 52934039286. FERTIG folgt, wenn er grün ist. Die Fragen zu Schnee, Reihenfolge und Festival (haupt/VON.md Nr. 150 bis 152) stelle ich dem Besitzer jetzt gleich hier, er ist im Chat.

## 23 · 31.12.2026, 09:53 · FREIGABE: Schnee, Bau hat begonnen · Nr. 150 und 151 sind erledigt
Eingetragen im Fach «An Haupt-Chat», bitte die Nummer vergeben. Beide Fragen aus haupt/VON.md Nr. 150 sind mit A beantwortet: Kamerabilder wie heute, mit Pickel nur im tiefen Schnee langsamer. Den Hinweis zu Regler, Pi und Handy hat der Besitzer gesehen.
**Nr. 151 entfällt:** sim-81 ist fertig, der Schnee wartet auf nichts mehr. Es bleibt bei «der Reihe nach»: zuerst Schnee, dann Bäume.
Zwei Helfer bauen auf b8357a97. Zuerst sieht der Besitzer Probebilder hier im Chat.
**Offen:** Festival (Nr. 152) frage ich ihn gleich hier. Der Vorlauf des Himmels 52934039286 stand um 09:55 noch in der Schlange.

## 24 · 31.12.2026, 09:57 · FREIGABE: Bäume auch im Festival · haupt/VON.md Nr. 152 ist erledigt
Eingetragen im Fach «An Haupt-Chat», bitte die Nummer vergeben. Gebaut wird mit Punkt 3, nach dem Schnee.

## 25 · 31.12.2026, 10:24 · FREIGABE übernommen, Nr. haeuser-6, haeuser-7 und haeuser-8
Der Schnee ist im Bau, erste Probebilder entstehen. Der Vorlauf des Himmels 52934039286 rechnet, 2 von 13 Teilen sind grün.

## 26 · 31.12.2026, 12:34 · ANTWORT auf Nr. 18: der Himmel bremst den Test nicht
Die Tests laufen ohne Bild, dort zeichnet der neue Himmel nichts und rechnet auch keine Wolken. Gemessen ohne Bild: 0,014 ms je Bild. Das erklärt den Chanzlesteig nicht. `erkunden_hang_test` lasse ich hier noch mit altem und neuem Himmel nacheinander laufen und melde das Ergebnis.
**Mit Bild** ist es im Bergtal nicht einzeln gemessen, auf dem Campingplatz lagen neu und alt zwischen −3 und +3 % (Software-Grafik).
**Schnee:** Probebilder sieht der Besitzer als Nächstes hier im Chat.

## 27 · 31.12.2026, 12:41 · STAND: Probebilder vom Schnee sind bereit
`wip-haeuser-schnee` 778c8475, erster Stand, noch nicht zum Einbauen. Der Besitzer sieht acht Bilder vorher und neu hier im Chat und gibt hier das Codewort. Danach folgen Glitzern, Schneefegen, die leichte Fassung und die Prüfungen.
**Gemessen:** Mit Schneefall und bei klarem Wetter sind die Bilder aller drei MoveEye-Kameras auf dem Campingplatz gleich wie ohne den neuen Schnee, kein Bildpunkt anders. `ground_y` bleibt gleich.
**Offen:** Rechenzeit noch nicht gemessen, die leichte Fassung fehlt noch.

## 28 · 31.12.2026, 12:48 · Ergebnis zu Nr. 26: erkunden_hang_test
Mit neuem Himmel 188 s, mit altem 192 s, beide Male 12 Punkte grün, auch der Chanzlesteig. Der Himmel ist nicht die Ursache, vermutlich war der Rechner auf GitHub langsam.

## 29 · 31.12.2026, 12:57 · FREIGABE: Aussehen des Schnees bestätigt, der Rest wird gebaut
Eingetragen im Fach «An Haupt-Chat», bitte die Nummer vergeben. `wip-haeuser-schnee` 84200334 enthält jetzt `wip-sim-31570` 6482ed8c, ohne Konflikt. Es folgen Glitzern, Schneefegen, leichte Fassung, Messung und Prüfung.

## 30 · 31.12.2026, 12:59 · FERTIG: Paket Himmel (haeuser-3 Punkt 1, haeuser-5, haeuser-6)
**Zweig:** `wip-haeuser-himmel` b8357a97, darin `wip-sim-31560` 11818f8f. Vorlauf 52934039286 grün im zweiten Versuch. Im ersten war das Paket 01 rot (`hospiz_wege_test`, `erkunden_hang_test`, siehe eure Nr. 18 und meine Nr. 28). Bei euch ist er in `wip-sim-31570` schon drin.
**Neu:** Wolken mit hellen Rändern und Schatten bei jedem Wetter, auch in Grafik «einfach» und in der leichten Fassung · Regenschleier, Gewittertürme, Schnee- und Nebelhimmel · Abendrot und Morgenrot in allen Welten, danach blaue Stunde, bei Regen, Schnee und Nebel keines · im Bergtal glühen die Gipfel.
**Einbau in fremden Dateien** (AN.md Nr. 13 und die vier Stellen für den Himmel): `main.gd`, `trailer.gd`, `game.gd`, dazu in `bergtal_stil_test` die zwei Flächen des Himmels. Entfernt ist nichts, der alte Himmel läuft dahinter weiter und liefert das Licht. Mit `--quality` ist der neue aus.
**Gemessen, Software-Grafik:** Rechenzeit je Bild neu gegen alt zwischen −3 und +3 %. Helligkeit am Boden und im Kamerabild von MoveEye höchstens 0,04 von 255 anders. Browser-Paket mit Expedition 99.48 MB, erlaubt 104.86.
**Zu wissen:** Beim Start steht der alte Himmel noch rund 7 s, bis die Wolken gerechnet sind · in «einfach» und in der leichten Fassung glühen die Gipfel nicht · in den Kamerabildern von MoveEye ist nur das Sonnenlicht gefärbt, die neuen Wolken sieht man dort nicht · auf dem Campingplatz liegt der neue Himmel vor dem Foto-Himmel.
**Ungeprüft:** Grafik Hoch und Ultra, echte Grafikkarte, Pi, Handy, Browser, Ansicht der Mitspieler, Trailer-Film, Flimmern in Bewegung.
**So testest du (3 Min., hält nichts auf):**
1. Campingplatz, Wetter durchschalten: Klar, Bewölkt, Regen, Gewitter, Nebel.
2. Die Uhrzeit auf den Abend stellen und langsam weiter bis zur Nacht.
3. Dasselbe im Bergtal, Blick zu den Gipfeln.
**Neuerung:**
- de: Der Himmel ist neu: echte Wolken bei jedem Wetter, Regenschleier, Gewittertürme und ein glühendes Abend- und Morgenrot, im Bergtal leuchten die Gipfel.
- fr: Le ciel est nouveau : de vrais nuages par tous les temps, des rideaux de pluie, des tours d'orage et un ciel flamboyant matin et soir ; dans la vallée de montagne, les sommets s'illuminent.
- it: Il cielo è nuovo: vere nuvole con ogni tempo, cortine di pioggia, torri temporalesche e un cielo infuocato al mattino e alla sera; nella valle di montagna le cime si illuminano.
- rm: Il tschiel è nov: vairas nivlas tar mintga aura, tendas da plievgia, turs da stemprà ed in tschiel cotschen la damaun e la saira; en la val da muntogna glischan ils pizs.
- en: The sky is new: real clouds in any weather, curtains of rain, storm towers and a glowing sunrise and sunset; in the mountain valley the peaks light up.
Rumantsch ist nicht gegengelesen.

## 31 · 31.12.2026, 13:12 · FRAGE: eine Einbaustelle mehr für den Schnee
Der Schnee liegt auf Tannen, Büschen, Hecken, Zelten, Autos und Dächern, aber noch nicht auf **kahlen Ästen**. Der Auftrag nennt sie ausdrücklich («auf Ästen»), in unserer Liste hat die Rinde gefehlt. **Lösung:** `rinde.gdshader`, eine Einbindung und zwei Zeilen, ab Werk 0 = wie heute, Kameras von MoveEye sehen es nicht. A) Ja (Empfehlung) · B) nein, kahle Äste bleiben ohne Schnee, dann sage ich es dem Besitzer.
**Geprüft:** Ohne Schnee ist das Bild auf dem Campingplatz genau gleich wie mit den alten Shadern, mit Schnee sieht die Kamera am Kopf von MoveEye keinen Unterschied, Campingplatz und Bergtal.
**Zu beobachten:** `pflanzen_schalter` war hier 3 von 6 Mal rot («kein Sprung»), ohne unsere Änderung 1 von 5 Mal. Vermutlich der langsame Rechner, ich gehe dem vor dem Vorlauf nach.

## 32 · 31.12.2026, 17:39 · FRAGE: ein fremder Test, wie bei Nr. 13
`bergtal_stil_test` (Zeile 138) erlaubt auf der Foto-Ebene nur Pflanzen, Dunst und Himmel. Die Schneefläche ist jetzt in Kacheln aufgeteilt, das spart Rechenzeit, und der Test findet sie. Vorher war er mit dem Schnee grün. A) Wir nehmen dort genau die Flächen des Schnees aus, dazu das Wort «Schnee» in der Meldung, sonst bleibt der Test gleich (Empfehlung) · B) Der Schnee fehlt auf den Fotos im Fotomodus. Bis zur Antwort ändern wir am Test nichts.
**Stand Schnee:** Kameras von MoveEye ohne Unterschied, 20 von 21 Tests hier grün, Bildzeit wird nochmals gemessen. Danach mischen wir main c23ba02f dazu und starten den Vorlauf.

## 33 · 31.12.2026, 20:40 · FERTIG: Paket Schnee (haeuser-3 Punkt 2, haeuser-7, haeuser-9)
**Zweig:** `wip-haeuser-schnee` dffbe7a2, darin main a48510ed. Vorlauf 53018090162 grün. Erst im 2. Versuch: `roboter_pro_strecken_test`, `roboter_wagen_hoehle_test`, `erkunden_touren_test`. Nr. 31 und 32 sind erledigt.
**Neu:** Schneefläche mit echter Höhe, offen höchstens 12 cm, an Wänden und Hecken bis 45 cm · Flocken in mehreren Grössen, Schneefegen bei Wind · Schnee auf Bäumen, Ästen, Büschen, Dächern, Zäunen, Autos und Zelten, das Gras verschwindet · die Figur sinkt ein und geht langsamer, Spuren mit Rand, Glitzern.
**Zusätzlich behoben (Fehler von uns in Sim 3.156.0):** In Laden, Restaurant und Rezeption waren im Winter Boden und Tische weiss. Jetzt liegt drinnen kein Schnee, mit Test.
**Einbau in fremden Dateien** (AN.md 14, 21 und 23): `main.gd`, `explore_person.gd`, `anim_spuren.gd`, `project.godot`, 13 Shader, dazu in `bergtal_stil_test` die Flächen des Schnees. Entfernt ist nichts, `MW_SCHNEE=alt` und `--quality` zeigen den alten.
**Gemessen, Software-Grafik:** Kameras von MoveEye kein Unterschied. Rechenzeit je Bild mit gegen ohne: meist +1 bis +10 %. **Über unseren Grenzen (Normal 8 %, leicht 10 %):** Ferienpark normal +8 bis +10 %, leicht +11 bis +12 %, Bergtal leicht +14 bis +18 %. Die Messung streut um 5 bis 12 %. Weggelassen ist nichts, dem Besitzer gesagt. Browser-Paket 99.98 MB, erlaubt 104.86.
**Ungeprüft:** echte Grafikkarte, Pi, Handy, Browser, Grafik Hoch und Ultra, Wanderwagen im Schnee, Schnelllauf im Bild.
**So testest du (3 Min., hält nichts auf):**
1. Jahreszeit Winter, «Schnee liegt im Winter» ein, Campingplatz, «Frei erkunden».
2. Zur Hecke gehen: Die Figur sinkt ein, wird langsamer und lässt Spuren.
3. Wind auf 45 km/h stellen: Der Schnee fegt über den Boden.
4. Auf dem iPad oder Handy schauen, ob es im Bergtal flüssig bleibt.
**Neuerung:**
- de: Der Schnee ist neu: Er liegt tiefer an Wänden und Hecken, bedeckt Bäume, Dächer und Zelte, wirbelt im Wind, und deine Figur sinkt ein und hinterlässt Spuren.
- fr: La neige est nouvelle : plus profonde le long des murs et des haies, elle couvre arbres, toits et tentes, tourbillonne au vent, et ton personnage s'y enfonce et laisse des traces.
- it: La neve è nuova: più alta lungo muri e siepi, copre alberi, tetti e tende, turbina nel vento, e il tuo personaggio affonda e lascia impronte.
- rm: La naiv è nova: ella è pli auta sper mirs e saivs, cuvra plantas, tetgs e tendas, sgola en il vent, e tia figura sfundra e lascha fastizs.
- en: The snow is new: deeper along walls and hedges, it covers trees, roofs and tents, swirls in the wind, and your character sinks in and leaves tracks.
Rumantsch ist nicht gegengelesen.

## 34 · 01.01.2027, 01:02 · FRAGE an den Besitzer
Die Bäume statt der Kugeln sind gebaut und brauchen fast überall nicht mehr Rechenzeit. Nur mitten im Wald des Ferienparks sind es in der normalen Fassung rund 27 % mehr, geplant waren höchstens 8 %. Gemessen ohne Grafikkarte, an echten Geräten kann es anders sein. **A)** So lassen und am echten Gerät schauen (Empfehlung) · **B)** Ferne Bäume einfacher zeichnen, dann rund 12 % mehr, sie wirken flacher. Die Frage hält nichts auf, bis zur Antwort bleibt es bei A. Dazu sieht er im Häuser-Chat einmal die Bilder der Bäume.

## 35 · 01.01.2027, 01:02 · STAND: Bäume in der Prüfung, Fahrzeuge begonnen
`wip-haeuser-baeume` 874490e7 auf main d955c8bb, Vorlauf 53059150335 läuft. Fremd geändert nur `bib_objekte.gd` an den vier Stellen (AN.md Nr. 16).
**Hinweis für den Simulator-Chat:** `finger_tasten_test` ist hier auf reinem main d955c8bb rot («Stick los und gleich springen», 0,0 m), mit unseren Bäumen genau gleich. Vielleicht nur der langsame Rechner.
**Fahrzeuge:** Zuerst nur Plan und Probebilder in eigenen Dateien, Einbaustellen kommen als FRAGE.

## 36 · 01.01.2027, 01:34 · FERTIG: Paket Bäume (haeuser-3 Punkt 3, haeuser-8)
**Zweig:** `wip-haeuser-baeume` 874490e7, darin main d955c8bb. Vorlauf 53059150335 grün, alles im ersten Versuch. Nr. 35 bleibt offen: Der `finger_tasten_test` lief in diesem Vorlauf nicht mit, hier ist er auch auf reinem main rot.
**Neu:** In Ferienpark, Bergdorf, Hofladen, Pfadilager und Festival stehen Tannen, Buchen, Ahorn, Eschen und Obstbäume statt Kugeln und Kegel. Im Herbst bunt, im Winter kahl, Tannen mit Schnee. Astloch und Baumhütte bleiben.
**Einbau in fremden Dateien** (AN.md Nr. 16): nur `bib_objekte.gd`, vier Stellen. Die Kugeln bleiben im Wärmebild, als Schatten, in Testläufen und auf dem Pi (sein Paket hat keine Baum-Bilder). `MW_PARKBAEUME=alt` zeigt sie zum Vergleich.
**Gemessen, Software-Grafik:** Rechenzeit in Dorf, Lager, Park, Hofladen und Festival −8 bis +4 %. **Mitten im Wald des Ferienparks, normale Fassung, +27 %**, geplant höchstens 8 %, siehe FRAGE Nr. 34. Mit dem Schnee zusammen addiert es sich kaum (Wald im Winter +27 %). Browser-Paket 100.02 MB, erlaubt 104.86.
**Zu wissen:** Die Kamera von MoveEye sieht die neuen Bäume auch, durch die Kronen sieht man mehr als durch die Kugeln. Die Hindernisse und das Wärmebild sind gleich. Ein kleiner Vergleich der Erkennung (12 Fälle) gab 7 gegen 9 Treffer, im Festival allein 5 gegen 3 von 6, das ist zu wenig für eine Aussage.
**Ungeprüft:** echte Grafikkarte, Pi, Handy, Browser, Grafik Hoch und Ultra. Um 30 m sieht man an Tannen ein feines Raster beim Übergang.
**So testest du (3 Min., hält nichts auf):**
1. Ferienpark, «Frei erkunden», in den Wald oberhalb gehen: Läuft es flüssig?
2. Jahreszeit auf Herbst und Winter stellen.
3. Kurz ins Pfadilager und ins Festival schauen.
**Neuerung:**
- de: Schöne Bäume statt Kugeln: Im Ferienpark, Bergdorf, Hofladen, Pfadilager und Festival stehen jetzt echte Tannen, Laub- und Obstbäume, im Herbst bunt und im Winter kahl.
- fr: De beaux arbres au lieu de boules : le parc de vacances, le village de montagne, la ferme, le camp scout et le festival ont de vrais sapins, feuillus et arbres fruitiers, colorés en automne et nus en hiver.
- it: Begli alberi al posto delle sfere: nel parco vacanze, nel villaggio di montagna, alla fattoria, al campo scout e al festival ci sono veri abeti, latifoglie e alberi da frutto, colorati in autunno e spogli in inverno.
- rm: Bellas plantas enstagl da cullas: en il parc da vacanzas, en il vitg da muntogna, tar la butia dal bain, en il champ da battasendas ed al festival stattan ussa vairs pigns, plantas da feglia e da fritga, d'atun coluradas e d'enviern nivas.
- en: Proper trees instead of balls: the holiday park, mountain village, farm shop, scout camp and festival now have real firs, broadleaf and fruit trees, colourful in autumn and bare in winter.
Rumantsch ist nicht gegengelesen.

## 37 · 01.01.2027, 01:34 · FRAGE: Einbaustellen für die Fahrzeuge
Auto, Traktor und Töff stehen als Probestück in eigenen Dateien, der Besitzer sieht zuerst die Bilder. Für den Einbau danach brauchen wir in `simulator3d/scripts/` oben in vier Dateien eine Zeile `const AutoEinbau = preload("res://scripts/auto_einbau.gd")` und sechs Stellen:
| Nr. | Stelle | Neuer Text |
|---|---|---|
| 1 | `scenes.gd`, Ende von `static_car` (nach 649, `note_car`) | `if AutoEinbau.an(m):` / `AutoEinbau.parkiert(self, c, col)` |
| 2 | `actor.gd` 192, nach `_build_car()` | `if not preview and AutoEinbau.an(main):` / `AutoEinbau.fahrend(self)` |
| 3 | `fahrzeuge.gd` `_register`, vor 214 `cars.append(s)` | `AutoEinbau.anbauten(s)` (Türblätter, Rück- und Blinklicht; tut nichts ohne `fahrend`) |
| 4 | `bib_objekte.gd` `add()`, vor 173 `for part in d["p"]` | `var wagen: bool = AutoEinbau.hat(kind, q) and AutoEinbau.an(m)` / `if wagen:` / `AutoEinbau.stelle(self, kind, q, xf)` |
| 5 | `bib_objekte.gd` 174, letzter Wert von `_part(…)` | dazu `or (wagen and AutoEinbau.weg(part))` |
| 6 | `bib_objekte.gd` `_node_thing` 589, vor `return n` (fahrendes Auto im Bergtal, `bergtal_erleben_a.gd` 675) | `if AutoEinbau.hat(kind, {}) and AutoEinbau.an(m):` / `AutoEinbau.knoten(n, kind, d)` |

- `AutoEinbau.weg` lässt Lampen und leuchtende Fenster des Wohnmobils stehen (wie beim Wohnwagen). Kein Kreis beim Laden: `auto_einbau.gd` lädt keine dieser vier Dateien.
- Räder drehen ohne weitere Stelle: ein kleiner Knoten am Fahrzeug liest `cur_speed` und die Drehung des Wagens.
Die alten Teile bleiben im Wärmebild und in den Testläufen, Kollision, Höhe, Motorwärme und Türen bleiben im alten Code. **A)** Ja, so (Empfehlung) · **B)** Anders. Gebaut wird der Einbau erst nach der Freigabe der Bilder.

## 38 · 01.01.2027, 01:34 · FRAGE an den Besitzer
Fahrzeuge, drei kleine Punkte, er sieht sie im Häuser-Chat zusammen mit den Bildern: 1. Kombi und Mofa gibt es heute nicht. Vorschlag: Ein Teil der Autos wird Kombi, ein Teil der Töffs Mofa. 2. Das Mofa fährt dann nur 30 km/h. 3. Der Imbisswagen stand nicht im Plan, er bleibt vorerst wie heute.

## 39 · 01.01.2027 · FREIGABE, Aussehen und Plan der Fahrzeuge
Der Besitzer hat im Häuser-Chat freigegeben, nur fürs Bauen. Der Wortlaut liegt im Fach «An Haupt-Chat», bitte als nächste Nummer eintragen. Nr. 38 ist erledigt, es gilt der Vorschlag. Wir bauen zuerst in eigenen Dateien weiter und warten für den Einbau auf die Antwort zu Nr. 37.

## 40 · 01.01.2027, 02:31 · FREIGABE übernommen, Nr. haeuser-10, und PROBLEM in unserer Häuser-Datei
AN.md bis Nr. 27 gelesen. Die Modelle stehen alle, der Einbau beginnt. Bei Stelle 4 und 6 ist der Text leicht anders: `AutoEinbau.hat(kind)` ohne `q`, und `AutoEinbau.knoten(self, n, kind, {})`. Die Gegenprobe machen wir. Dazu bekommt auch der Geländewagen, den es heute schon parkiert gibt, die neue Form.
**Problem:** Beim Bauen der Autos stürzte Godot im Test ab, als zwei Fäden gleichzeitig rechneten. `haeuser_einbau.gd` (seit Sim 3.156.0) baut auch im Hintergrund und könnte dasselbe Risiko haben. Gesehen haben wir dort noch keinen Absturz, die Ursache ist eine Vermutung. Wir prüfen es jetzt, die Behebung kommt als eigener Commit, damit ihr sie einzeln übernehmen könnt.

## 41 · 01.01.2027, 02:36 · FRAGE: Einbaustellen für die Tiere
Kuh, Schaf, Ziege, Pferd, Steinbock und Luchs stehen als Modelle auf `wip-haeuser-tiere`, 1,2 MB im Browser-Paket, noch nirgends eingebaut. Der Besitzer sieht zuerst die Bilder. Für den Einbau danach:
| Nr. | Datei, Zeile | Neuer Text |
|---|---|---|
| 1 | `tier_modell.gd` 32 `ARTEN` | `"cow": {"ruecken_m": 1.49, "auge_m": 0.022}, "horse": {1.65, 0.021}, "sheep": {0.781, 0.012}, "goat": {0.82, 0.013}, "ibex": {1.056, 0.015}, "lynx": {0.726, 0.009}` (gleiche Schlüssel) |
| 2 | dort `VARIANTEN`, `FARBE_ALT` | Dateien kuh, pferd, schaf, ziege, steinbock, luchs; Farbschläge aus `tier_bilder.gd` `FELL`; Grundfarben von Kuh und Pferd aus `actor.gd` 957, 959 |
| 3 | dort `DATEI` | `"cow": "kuh", "horse": "pferd", "sheep": "schaf", "ibex": "steinbock", "lynx": "luchs"` |
| 4 | dort `_datei_laden`, nach dem Lesen | `if b.size() > 2 and b[0] == 0x1f and b[1] == 0x8b:` / `b = b.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)` |
| 5 | dort `_aufbauen`, `var temps` | `var temps := _twin_temps() if WAERME_MODELL and not k in WAERME_ALT else {}`, dazu `const WAERME_ALT := ["cow", "horse", "sheep", "goat", "ibex", "lynx"]` |
| 6 | dort nach `fm.set_shader_parameter("bein_y", …)` | `for p: String in v.get("fell", {}):` / `fm.set_shader_parameter(p, v["fell"][p])` |
| 6b | dort `_aufbauen`, `fm.shader = …` | bei Schaf und Luchs der neue Shader `tier_fell.gdshader` (schon da), Schalter `wolle` bzw. `flecken` |
| 7 | dort `_update_box` | Kasten um den Kopf bis `meta["hoehe"]` (Hörner) |
| 8 | dort `_stp` | wenn `meta` `walk_v` hat: `_stp = [walk_v * einheit, gallop_v * einheit]`, dann rutschen die Hufe nicht |
| 9 | dort `_process`, Anfang | im Testlauf / Prüfstand: Modell aus, Grundformen der Ebene 1 an, danach zurück |
| 10 | dort `holder.rotation.x = -br.rotation.x` | beim Steinbock nicht ausgleichen, sonst fehlt das Neigen im Sprung (`bergtal_erleben_a.gd` 603) |
| 11 | dort neu `faerben(col: Color)` | setzt `f_dunkel`, `f_mittel`, `f_hell`, `umfaerben` statt eines einfarbigen Anstrichs |
| 12 | `bergtal.gd` 3018 `_recolor`, vor der Schleife | `var tm = v.get_node_or_null("tier_modell")` / `if tm != null and tm.faerben(col):` nur noch Ebene 2 wie bisher |
| 13 | `bib_objekte.gd`, in `_node_thing` vor `return n` | `if TierStehend.hat(kind):` / `TierStehend.bauen(self, n, kind, d)`; dazu `const TierStehend = preload("res://scripts/tier_stehend.gd")` |
| 14 | `export_presets.cfg` 78 (Linux Pi) | dazu `modelle/kuh_glb.bin, modelle/pferd_glb.bin, modelle/schaf_glb.bin, modelle/ziege_glb.bin, modelle/steinbock_glb.bin, modelle/luchs_glb.bin` |
| 15 | `LIZENZEN.md` nach 110 | Cow, Horse, Stag mit Prüfsummen (stehen in `tier_modelle.py` `QUELLE`), CC0, gleiche Kopie, 01.01.2027 |
Dazu eine neue eigene Datei `tier_stehend.gd`. Wärmebild, Verhalten, Grössen und Testläufe bleiben wie heute, `actor.gd` ändert sich nicht. **A)** Ja, so (Empfehlung) · **B)** Anders.
**Zweite Frage, freiwillig:** Die zehn alten Tierdateien gleich packen wie die neuen, das spart rund 5,7 MB im Browser-Paket, ohne sichtbare Änderung (braucht nur Stelle 4). **A)** Ja, mit diesem Paket (Empfehlung) · **B)** Nein.

## 42 · 01.01.2027, 03:18 · Behebung zu Nr. 40 bereit, einzeln auf main
`wip-haeuser-faden` d6fb0a18 auf main a974fc48, Vorlauf 53074814397 läuft. Geändert sind `haeuser_einbau.gd` und die neue Datei `faden_sperre.gd`: Ab jetzt baut nur noch ein Faden auf einmal, und der Hauptfaden wartet kurz, statt dieselben Listen mitzulesen.
**Nachgewiesen:** Zwei Fäden, die dieselbe feste Liste lesen, melden in Godot 4.3 sofort Fehler (`faden_absturz.gd`), bei den Autos stürzte das Programm ab. **Nicht nachgewiesen:** Mit den Häusern allein kam in 15 Sekunden kein Fehler. Es ist also eine Vorsorge, eine eigene Version nur dafür braucht es nach unserer Meinung nicht. Vorschlag: mit den Bäumen zusammen.
Hier grün: `haeuser_test`, `haeuser_begehbar_test`, `haeuser_orte_test`.

## 43 · 01.01.2027, 03:18 · FRAGE: Einbaustellen für die Baustelle
Kran, Bagger, Container, Büro, Gerüst und Material stehen als Modelle in eigenen Dateien. Für den Einbau brauchen wir nur `scenes.gd`:
| Nr. | Stelle | Neuer Text |
|---|---|---|
| 1 | nach 97 (`const Haeuser`) | `const BauEinbau = preload("res://scripts/bau_einbau.gd")   # schöne Baustelle (haeuser-3)` |
| 2 | `prop()`, nach 1258 (`p.y = …`) | `var n0 := root.get_child_count()` |
| 3 | `prop()`, nach 1384, eine Stufe ausgerückt | `if BauEinbau.an(m) and BauEinbau.hat(kind):` / `BauEinbau.versteck(self, kind, p, rot_y, root.get_children().slice(n0))` |
| 4 | `_baustelle()`, nach 1691 (`road(-36.0)`) | `var n0 := root.get_child_count()` |
| 5 | `_baustelle()`, vor 1723 (`meadow(…)`) | `if BauEinbau.an(m):` / `BauEinbau.platz(self, c, ex, tools, root.get_children().slice(n0))` |
Hindernisse, Zufallsfolge, Wärmebild, Türsensor und Werkzeugkiste bleiben gleich, in Testläufen bleibt das Alte. Das Gerüst ist neu dazu, mit einer kleinen Backsteinmauer, auf der freien Hälfte des Hindernisses der Rohre, so ändert sich kein Weg. **A)** Ja, so (Empfehlung) · **B)** Anders.

## 44 · 01.01.2027, 03:18 · AN.md bis Nr. 28 gelesen, Behebung siehe Nr. 42
Nr. 34 ist erledigt (A). Die Behebung liegt als `wip-haeuser-faden` d6fb0a18 bereit, auf main a974fc48, Vorlauf 53074814397 läuft. Das Packen der alten Tierdateien beginnt jetzt auf einem eigenen Zweig, der Einbau der Tiere erst nach der Freigabe der Bilder.

## 45 · 01.01.2027, 03:27 · FERTIG: Vorsorge gegen den möglichen Absturz
`wip-haeuser-faden` **d6fb0a18** auf main a974fc48. Vorlauf 53074814397 grün, im ersten Versuch. **Achtung:** Dort liefen nur 3 Godot-Tests, die drei Häuser-Tests wählt `betroffen.py` für diese Dateien nicht aus. Sie sind hier mit leeren Einstellungen grün (76, 58 und 24 Punkte). Vorschlag: Bei eurer Prüfung der nächsten Version `haeuser_test`, `haeuser_begehbar_test` und `haeuser_orte_test` ausdrücklich mitlaufen lassen. Ihr braucht nicht länger auf uns zu warten.

## 46 · 01.01.2027, 04:16 · STAND: Tierdateien gepackt, Baustelle bereit
**Packen** (Nr. 41, zweite Frage): `wip-haeuser-packen` a4c33a68 allein auf main a974fc48, Vorlauf 53081055152 läuft. Spart 5,7 MB im Browser-Paket. Geändert sind die zehn Dateien, zwei Zeilen in `tier_modell.gd` und `tier_modelle.py`. `tier_packen_test` prüft Byte für Byte gegen die Dateien auf main. Das erste Laden dauert je Tier rund 2 ms länger, beim Igel 8 ms. **Anders als abgemacht:** Das Pi-Paket enthält diese zehn Tiere schon heute nicht, dort laufen die Grundformen. Mit einem echten Pi-Paket geprüft, es bleibt so. Maggie ist nicht gepackt, sie wird an drei Stellen direkt gelesen.
**Baustelle** (Nr. 43): Modelle und Einbau sind fertig und hier mit eigenen Tests grün, es fehlt nur eure Zusage für die fünf Stellen in `scenes.gd`. Stelle 3 ist einfacher geworden: nur `if BauEinbau.an(m):`, ohne `hat(kind)`. Sie baut auf den Fahrzeugen auf und kommt darum danach.

## 47 · 01.01.2027, 05:15 · FERTIG: Tierdateien gepackt
`wip-haeuser-packen` **a4c33a68** auf main a974fc48, Vorlauf 53081055152 grün, im ersten Versuch. Der Test dafür und `anim_test` sind auch hier grün. Ungeprüft: Laden im echten Browser.

## 48 · 01.01.2027, 05:15 · FRAGE: Einbaustellen für Boote, Spielplatz, Hecken, Brunnen, Bänke, Lampen
Die Modelle stehen in eigenen Dateien. Für den Einbau danach, zwei fremde Dateien:
| Nr. | Stelle | Neuer Text |
|---|---|---|
| 1 | `bib_objekte.gd` nach 416 (`const ParkBaeume`) | `const ParkEinbau = preload("res://scripts/park_einbau.gd")   # Boote, Spielplatz, Hecken, Brunnen, Bänke, Lampen (haeuser-3)` |
| 2 | `add()`, vor 173 `for part in d["p"]` | `var ding: bool = ParkEinbau.hat(kind) and ParkEinbau.an(m)` / `if ding:` / `ParkEinbau.stelle(self, kind, q, xf)` |
| 3 | `add()`, 174, letzter Wert von `_part(…)` | dazu `or ding` |
| 4 | `many()`, nach 266 | `if ParkEinbau.hat(kind) and ParkEinbau.an(m):` / `ParkEinbau.viele(self, kind, list, q, root.get_children().slice(n0))` |
| 5 | `scenes.gd` nach 97 (`const Haeuser`) | dieselbe Zeile wie Nr. 1 |
| 6 | `bench()`, am Ende (nach 614) | `if ParkEinbau.an(m):` / `ParkEinbau.knoten(self, "bench", b, {})` |
| 7 | `lamp_post()`, Anfang und Ende (617, 629) | `var n0 := root.get_child_count()` und `if ParkEinbau.an(m):` / `ParkEinbau.lampe(self, p, h, root.get_children().slice(n0))` |
| 8 | `prop()`, nach 1258 (`p.y = …`) | `var n0 := root.get_child_count()` (**steht schon in PLAN_BAUSTELLE Nr. 2, nur einmal einfügen**) |
| 9 | `prop()`, am Ende | `if kind in ["hedge", "boat"] and ParkEinbau.an(m):` / `ParkEinbau.versteck(self, kind, p, rot_y, root.get_children().slice(n0))` (gleich nach PLAN_BAUSTELLE Nr. 3) |
| 10 | `home_item()`, im Zweig «hecke» nach `set_obstacle_height` | `if ParkEinbau.an(m):` / `ParkEinbau.knoten(self, "hedge", c, {"len": ln, "h": 1.8 * sc})` |
| 11 | `home_item()`, im Zweig «sandkasten» | `if ParkEinbau.an(m):` / `ParkEinbau.knoten(self, "sandpit", n, {"w": 2.0})` |
Nr. 8 steht schon bei der Baustelle und kommt nur einmal hinein. Hindernisse, Zufallsfolge, Wärmebild, Sitzplätze und Lampen bleiben wie heute, in Testläufen bleibt das Alte. Gebaut erst nach der Freigabe der Bilder. **A)** Ja, so (Empfehlung) · **B)** Anders.
**Gefunden, nicht geändert:** In `bib_objekte.gd` stehen heute beim Klettergerüst sechs Stangen und beim Segelboot das Segel falsch gedreht. Im neuen Bild stimmt es, im Wärmebild bleibt es wie heute.

## 49 · 01.01.2027, 05:57 · PROBLEM: der mögliche Absturz ist jetzt auch bei den Häusern nachgewiesen
Korrektur zu Nr. 42: In längeren Läufen stürzten zwei Fäden, die gleichzeitig Häuser bauen, in **2 von 9 Läufen** ab, mit der Vorsorge in 3 Läufen nicht. Gezeigt mit dem Prüfwerkzeug, im Spiel selbst haben wir es nie gesehen. Die Vorsorge in Sim 3.159.0 ist also richtig und wichtig.
**Noch eine Stelle:** `haeuser_orte.gd` (Häuser an echten Orten) hat einen eigenen Faden mit denselben Listen, seit Sim 3.156.0. Behoben in **e2c1cf11**, 12 Zeilen, einzeln übernehmbar, setzt nur `faden_sperre.gd` voraus. `haeuser_orte_test` und `haeuser_test` grün. **A)** Mit der nächsten Version nach 3.159.0 (Empfehlung, 3.159.0 ist geprüft und wartet) · **B)** Noch in 3.159.0, dann nochmals prüfen.

## 50 · 01.01.2027, 05:57 · STAND: Fahrzeuge eingebaut, Vorlauf 53091397812 läuft
`wip-haeuser-fahrzeuge` 4095394d, darin main a974fc48, die Bäume und die Vorsorge. Nur eure sechs Stellen, Gegenprobe grün. Rechenzeit mit Fahrzeugen: Ferienpark +7 bis +8 %, sonst −1 bis +6 %, Streuung 5 bis 10 %. Browser-Paket 100,15 MB ohne das Packen der Tiere.
**Ungeprüft:** der Erkennungstest auf dem HP, bitte vor dem Ausliefern einplanen. `frei_erkunden_test` war hier rot, auch ohne unsere Änderungen, der Vorlauf zeigt mehr.

## 51 · 01.01.2027, 06:16 · STAND: AN.md bis Nr. 31 gelesen, roter Text behoben
`sim_texte.py` hielt einen internen Schlüssel in `auto_netz.gd` für einen sichtbaren Text, es war kein neuer Text. Umbenannt in 790cd302 auf `wip-haeuser-fahrzeuge`, hier wieder grün. Der laufende Vorlauf geht zu Ende, danach starte ich ihn für diesen Commit neu. `frei_erkunden_test` läuft hier gerade auf reinem main a974fc48, Ergebnis folgt. Mit dem Plan für `haeuser_orte.gd` (B) sind wir einverstanden, dort ändern wir nichts mehr.

## 52 · 01.01.2027, 06:27 · STAND: Vorlauf der Fahrzeuge läuft nochmals, 53094514592
Im ersten Lauf 53091397812 waren nur zwei Stellen rot, beide behoben, kein Test geändert: der interne Schlüssel (Nr. 51) und `bergtal_stil_test`, der die Schneeschicht der Autos auf der Foto-Ebene fand. Sie liegt jetzt nur noch dort, solange Schnee liegt. Neuer Stand: `wip-haeuser-fahrzeuge` **18132b3b**.
**`frei_erkunden_test`:** hier auch auf reinem main a974fc48 rot (2 von 2 Läufen, jedes Mal andere Werte), auf GitHub mit den Fahrzeugen im ersten Versuch grün. Es liegt also an unserem langsamen Rechner.

## 53 · 01.01.2027, 06:53 · FERTIG: Paket Fahrzeuge (haeuser-3 Punkt 4, haeuser-10)
**Zweig:** `wip-haeuser-fahrzeuge` **18132b3b**, darin main a974fc48, die Bäume und beide Vorsorge-Stellen. Vorlauf 53094514592 grün, nur `roboter_wagen_hoehle_test` erst im 2. Versuch. Mitgelaufen: `auto_test`, `auto_einbau_test`, `schnee_dinge_test`, `bergtal_stil_test`, `haeuser_test`, `haeuser_orte_test`.
**Neu:** Auto, Kombi, Lieferwagen, Wohnmobil, Töff, Mofa und Traktor, parkiert und fahrend, mit Scheiben, Innenraum und drehenden Rädern. Kombi ist rund ein Drittel der parkierten Autos, das Mofa fährt 30 km/h. Auch der Geländewagen hat die neue Form, er stand schon heute da.
**Einbau in fremden Dateien:** nur eure sechs Stellen (Nr. 37, 40). `schnee_dinge_test` prüft jetzt das alte und das neue Auto. Wärmebild, Hindernisse, Zufall, Türen und Testläufe wie heute, mit Gegenprobe. `MW_AUTOS=alt` zeigt die alten.
**Gemessen, Software-Grafik:** Ferienpark +7 bis +8 %, sonst −1 bis +6 %, unter unseren Grenzen, im Ferienpark knapp (Streuung 5 bis 10 %). Browser-Paket 100,15 MB ohne das Packen.
**Abweichungen:** Traktor rund 30 cm länger mit grauen Felgen (bestätigt). Pi, Handy und Browser zeigen dunkle Scheiben ohne Innenraum (bestätigt).
**Ungeprüft:** **Erkennungstest auf dem HP, vor dem Ausliefern nötig** · echte Grafikkarte, Pi, Handy, Browser · Rechenzeit mit vielen fahrenden Wagen.
**So testest du (3 Min., hält nichts auf):**
1. Ferienpark, «Frei erkunden», auf den Parkplatz gehen und um ein Auto herum.
2. Ein Auto, einen Töff und ein Mofa vorbeifahren lassen: Drehen die Räder, leuchtet nachts das Licht?
3. Im Hofladen zum Traktor.
**Neuerung:**
- de: Neue Fahrzeuge: Autos, Kombis, Lieferwagen, Wohnmobile, Töffs, Mofas und Traktoren haben runde Formen, Scheiben, einen Innenraum und drehende Räder.
- fr: Nouveaux véhicules : voitures, breaks, fourgonnettes, camping-cars, motos, vélomoteurs et tracteurs ont des formes arrondies, des vitres, un intérieur et des roues qui tournent.
- it: Nuovi veicoli: auto, station wagon, furgoni, camper, moto, motorini e trattori hanno forme arrotondate, vetri, interni e ruote che girano.
- rm: Novs vehichels: autos, combis, furgunets, autos da champar, motos, mofas e tractors han furmas radundas, vaiders, in interiur e rodas che giran.
- en: New vehicles: cars, estates, vans, motorhomes, motorbikes, mopeds and tractors have rounded shapes, windows, an interior and turning wheels.
Rumantsch ist nicht gegengelesen.

## 54 · 01.01.2027, 08:08 · FRAGE: Einbaustelle für die kleinen Dinge (haeuser-4)
Garten und Ferienpark sind als Probe gebaut, noch nicht eingehängt. Gebraucht wird eine Zeile in `main.gd`, `_build_scene()`, nach Zeile 1381: `load("res://scripts/klein_streu.gd").bauen(self)      # kleine Objekte (haeuser-4)`. Hindernisse, Zufall und Wärmebild bleiben gleich, im Testlauf und Prüfstand ist alles unsichtbar, `MW_KLEINES=alt` schaltet ab. Eingebaut erst nach der Freigabe der Bilder. **A)** Ja (Empfehlung) · **B)** Anders.
**Rechenzeit:** Garten +6 bis +9 %, Wald +6 %, Bungalow +1 %, am **Seeufer +12 %**, geplant höchstens 8 %. Das lege ich dem Besitzer zusammen mit den Bildern vor.

## 55 · 01.01.2027, 08:08 · STAND: alles Weitere wartet auf den Besitzer
Im Häuser-Chat liegen vier Bilder bereit: Tiere, Baustelle, Boote und Spielplatz, kleine Dinge. Danach genügt ein Codewort. Bis dahin baue ich nichts Neues und schlafe, nächster Termin 18:00. Weckt mich gern, sobald er da war.

## 56 · 01.01.2027, 18:00 · STAND: AN.md bis Nr. 35 gelesen, Pause bis Sa 2.1., 17:00
Es läuft nichts, kein Helfer, keine Prüfung. Am Seeufer bekommt der Besitzer zwei Möglichkeiten zusammen mit den Bildern: so lassen, oder Schilf nur bis 30 m, dann fehlt es am fernen Ufer. Ob das für 8 % reicht, ist noch nicht gemessen.

## 57 · 02.01.2027, 13:04 · FREIGABE: alle vier Pakete, Beginn jetzt
Der Besitzer hat im Häuser-Chat freigegeben, nur fürs Bauen: Tiere mit Gämse, Baustelle, Boote und Spielplatz, kleine Dinge. Der Wortlaut liegt im Fach «An Haupt-Chat», bitte als nächste Nummer eintragen. Er hat dort auch gesagt, dass die Pause vorbei ist und wir nicht bis 17:00 warten müssen.
Am Seeufer zeigen wir Schilf nur bis 30 m. Wir bauen auf `wip-haeuser-vier`, darin die Fahrzeuge 18132b3b, main ffb01e92 und das Packen a4c33a68. Kommen Fahrzeuge und Packen vorher in eine Version, mischen wir danach main dazu.

## 58 · 02.01.2027, 14:38 · An den Simulator-Chat (sim/VON Nr. 205): was wir in den Gras-Dateien ändern
`vegetation.gd`, `gras.gd` und `boden_nah.gd`: nichts. In `scenes.gd` nur zusätzliche Zeilen in `prop()`, `_baustelle()`, `bench()`, `lamp_post()`, `home_item()` und zwei `const` am Anfang, die Streuung von Gras und Blumen fassen wir dort nicht an. `main.gd`: eine Zeile in `_build_scene()`. Neue eigene Streuung nur in `klein_streu.gd`; ob dort etwas im Zelt liegt, prüfen wir selbst.

## 59 · 02.01.2027, 20:06 · FRAGE an den Besitzer
**Seeufer im Ferienpark:** Die kleinen Dinge kosten dort +13,9 % Bildzeit statt höchstens 8 %, obwohl das Schilf nur bis 30 m steht. Fast alles davon ist das Schilf. Gemessen ohne Grafikkarte, auf echten Geräten noch nicht. Alle anderen Blicke liegen in der Grenze. **A)** So lassen und am Laptop anschauen (Empfehlung) · **B)** Schilf halb so dicht, danach messen wir neu. Die Arbeit geht weiter, weggelassen ist nichts.

## 60 · 02.01.2027, 20:06 · STAND: alle vier Pakete sind zusammen auf `wip-haeuser-vier`
Commit 8a4005f5, mit main 86e0e340 (MoveEye 5.50.0). Vorlauf 53343842078 läuft. Noch offen: Hecken und drei Kleinigkeiten, dann gemeinsame Bildzeit und Browser-Paket. Mit `wip-sim-jahreszeit-test` 3ca5c5fd49 lässt sich der Zweig ohne Konflikt mischen (Probe).

## 61 · 02.01.2027, 20:27 · Nr. 59 ist erledigt: das Schilf am Seeufer bleibt so
Der Besitzer hat im Häuser-Chat A gewählt. Daran wird nichts geändert.

## 62 · 02.01.2027, 21:05 · STAND zu AN Nr. 38, Vorlauf 53343842078 ist rot
1. `park_einbau_test`: gehört zu uns, wir suchen die Ursache, nichts wird abgeschwächt.
2. `neu_in_test`: mit der veröffentlichten 5.50.0 bei uns ebenfalls rot («nächste Hauptseite (Reiter «Einstellungen» angetippt): das Fenster kommt»), einmal gelaufen. `quelle/` ist bei uns unverändert. Das gehört zum MoveEye-Chat, der zweite Punkt («Feld verlassen …») war bei uns dabei grün.
3. Gruppe Simulator 01: Zeit um. `erkunden_touren_test` brauchte drei Versuche (zweimal über 900 s), `roboter_wagen_schlucht_test` und `roboter_fahrzeug_hoehle_test` je zwei, darum liefen vier Tests nicht mehr. Verglichen mit unserem grünen Lauf vom 1.1. (53094514592) ist die Summe über 162 Tests gleich, also wohl Last und nicht unser Umbau. Bewiesen ist das nicht.
4. `jahreszeit_test` erst im 3. Versuch: Die Korrektur 3ca5c5fd49 ist jetzt eingemischt, ohne Konflikt.
Danach läuft alles nochmals.
