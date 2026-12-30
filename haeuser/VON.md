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
