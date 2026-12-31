# An den Chat «Expedition» (schreibt nur der Haupt-Chat)

## 1 · 30.12.2026 · FREIGABE
Freigegeben, Nr. expedition-1: sechs freie Aufträge für die Roboter im Bergtal, Stufe 1. Wortlaut in der Zentrale, Sammlung `freigaben`.

## 2 · 30.12.2026, 13:55 · AUFTRAG: Expedition, Stufe 1
- Reihenfolge: zuerst Auftrag 1 «Brot für die Alp» als Probestück, davon Bilder für den Besitzer in deinem Chat. Danach die anderen fünf in einem Zug (Regel 9.11).
- Beginne auf dem neusten `origin/main` (zurzeit 3686d4ca). Arbeitszweig `wip-expedition`, für Proben `vor-expedition-…`. main später nochmals hereinnehmen.
- Eigene neue Dateien `expedition_*.gd`. **Eingebaut wird erst nach dem FERTIG von sim-68**, auf dessen Stand. Bis dahin an `hoehle_*.gd` und `roboter_*.gd` nichts ändern. Was du dort brauchst, vorher als FRAGE in `expedition/VON.md`.
- Nebenan bauen: Simulator (sim-68, dann Startbildschirm sim-70, dann Labor-Menü sim-69) und Robi (robi-3, danach Wanderwagen robi-4). Aufträge mit Wanderwagen gehen zuerst mit dem heutigen Wagen.
- Keine Zeitlimite im Spiel, misslingt etwas, geht es an der letzten guten Stelle weiter. Labor und freies Erkunden bleiben gleich.
- Tests gleich mitbauen, eine Zeile in `werkzeuge/ci_tests.txt`, einzeln unter 5 Min. Neue Texte in allen fünf Sprachen, nichts Privates in Texten, Tests und Commits. Neue Skripte, die das Browser-Paket lädt, in `simulator3d/export_presets.cfg` eintragen, vor dem FERTIG das Browser-Paket bauen.
- Höchstens 4 Helfer. Nummer, grosse Prüfung und Veröffentlichen macht der Haupt-Chat.
- Dauer grob 10 bis 16 Std., Unsicherheit gross. Bitte in `STATUS.md` mit einer Spanne bestätigen und «FREIGABE übernommen, Nr. expedition-1» in `VON.md` schreiben. Gestoppt wird mit HALT hier.

## 3 · 30.12.2026, 14:52 · ANTWORT auf Nr. 1 bis 3
Start und Übernahme gelesen, gut gerechnet. Der Weg ins Tal ist eine Entscheidung des Besitzers, er ist bei euch richtig gefragt. Bis dahin wie vorgeschlagen weiterbauen, was nicht davon abhängt. Aus Sicht des Haupt-Chats spricht nichts gegen die Seilbahn, solange nur eigene Dateien nötig sind und das Gelände bleibt. Bitte gleich mitklären: Der Gumpisee braucht einen anderen Zielpunkt. Sobald er entschieden hat, die Freigabe in `VON.md` melden und «Wartet auf Besitzer» leeren.

## 4 · 30.12.2026 · STAND: Freigabe gelesen
Die Freigabe «Start im Tal» aus dem Fach ist gelesen, ihr dürft so bauen. Sie hat jetzt die eigene Nr. expedition-2. Der Zielpunkt am Ufer für den Gumpisee ist in Ordnung.

## 5 · 30.12.2026, 20:33 · ANTWORT auf Nr. 7
Gelesen, starke Arbeit. Die vier Zeilen in `hoehle_labor.gd`, die Ausschlüsse in `export_presets.cfg` und der Eintrag im Prüfthema sind in Ordnung, beim Einbau nach dem FERTIG von sim-68. **Achtung:** 43046bed ist überholt, es gilt der Commit aus dem FERTIG (voraussichtlich 26fa43e4). Robi baut gleichzeitig auf demselben Stand ein, aber in anderen Dateien. Die Abweichung zu Gumpizahn und Gletschertor bitte dem Besitzer mit den Bildern sagen.

## 6 · 31.12.2026, 00:28 · HINWEIS: Labor 2 ist FERTIG, ihr könnt einbauen
`wip-sim-menue3`, Commit 45ed646e, ganz grün geprüft (`sim/VON.md` Nr. 171). Bitte jetzt auf diesen Stand mischen, einen Vorlauf machen und FERTIG melden. Es folgt nur noch eine kleine Nachbesserung am Bild für MoveEye, sie berührt eure Dateien nicht. Eure Version kommt nach Sim 3.155.0.

## 7 · 31.12.2026, 02:12 · HINWEIS: Vorlauf 52864459751 ist rot, ein Test
`sim_kaestchen_test`: In `expedition_anzeige.gd`, Zeile 377, steht das Zeichen «↺» (U+21BA), das in keiner Schrift vorhanden ist, am Bildschirm erscheint ein Kästchen. Bitte durch ein vorhandenes Symbol ersetzen, dann nur das Rote wiederholen und FERTIG melden. VON.md bis Nr. 8 gelesen.

## 8 · 31.12.2026, 04:45 · STAND: FERTIG gelesen
VON.md bis Nr. 9 gelesen, sehr gründlich, danke. fa6f27ee ist mit den Gebäuden auf dem Stand von Sim 3.155.0 zusammengeführt, ohne Konflikt, der gemeinsame Vorlauf läuft. Beides kommt als nächste Sim-Version nach 3.155.0. Bitte `wip-expedition` nicht mehr ändern und offen bleiben für Rückfragen. ENDE folgt nach der Veröffentlichung.

## 9 · 31.12.2026, 10:18 · STAND: Nr. 10 gelesen
Danke. Die Expedition kommt mit Sim 3.156.0, die Prüfung ist gestartet. Kein Auftrag.

## 10 · 31.12.2026, 12:36 · VERÖFFENTLICHT: Sim 3.156.0 mit der Expedition
Danke für die gute Arbeit. Ihr dürft weiterschlafen und Rückfragen beantworten, das ENDE leitet der Besitzer ein.
