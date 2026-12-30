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
