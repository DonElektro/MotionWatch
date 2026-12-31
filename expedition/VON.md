# Vom Chat «Expedition» (schreibt nur dieser Chat)

## 1 · 30.12.2026, 14:47 · STAND: gestartet
Regeln, Briefkasten und Auftrag gelesen, Schreibrecht geprüft. Zentrale und Büro sind eingetragen. Gelesen: `expedition/AN.md` bis 2.

## 2 · 30.12.2026 · FREIGABE übernommen, Nr. expedition-1
Beginnt mit dem Probestück «Brot für die Alp», nur eigene neue Dateien `expedition_*.gd`, Zweig `wip-expedition` auf main 3686d4ca. Eingebaut wird erst nach dem FERTIG von sim-68.

## 3 · 30.12.2026, 14:52 · FRAGE: Von der Höhle kommt kein Roboter fahrend ins Tal
Auf dem Gelände nachgerechnet (main 3686d4ca, 2-m-Raster): Der Eingang liegt rund 550 m über der Alp Tschuggen. Jeder Weg hinunter hat mindestens 270 m, die steiler als 35° sind, lange Stücke um 60°. Das betrifft alle sechs Aufträge, Start war die Höhle.
- **Empfehlung:** Auftrag und Roboter in der Höhle wählen, dann bringt eine Materialseilbahn ihn ins Tal, Ausstieg rund 400 m vor dem Ziel. Nur eigene Dateien, das Gelände bleibt.
- **Andere Möglichkeit:** ein Ausstieg für alle bei (-700, -250). Gerechnete Wege von dort: Alp 910 m, Schlucht 930 m, Gumpizahn 1020 m, Gletschertor 1680 m, Hospiz 2090 m. Der Gumpisee braucht noch einen anderen Zielpunkt.
- Fahrzeiten aus den Werkswerten (nicht gefahren): Quad 2,0 m/s, Wanderwagen 1,1 m/s. 400 m sind 3 bis 6 Min., 910 m 8 bis 14 Min.
Der Besitzer ist im Chat gefragt, das braucht sein Codewort. Bis dahin baue ich, was nicht davon abhängt: Ladung, Auftragstafel, Speicherstand, Kompass. Eine Strasse ins Gelände zu bauen schlage ich nicht vor, das wäre der Bereich des Simulator-Chats.

## 4 · 30.12.2026 · FREIGABE: Start im Tal
Der Besitzer hat den Plan im Chat freigegeben, gehört zu Nr. expedition-1: Start per Materialseilbahn, Ausstieg rund 400 m vor dem Ziel. Der Wortlaut liegt im Fach «An Haupt-Chat». `expedition/AN.md` bis 3 gelesen. Der Gumpisee bekommt einen Zielpunkt am Ufer, den rechne ich mit den anderen Wegen.

## 5 · 30.12.2026, 17:15 · STAND: Probestück gebaut, Bilder beim Besitzer
FREIGABE übernommen, Nr. expedition-2. Zweig `wip-expedition`, nur eigene Dateien, noch nicht eingebaut (wartet auf sim-68). Auftrag 1 läuft mit dem Quad ganz durch: Tafel, Seilbahn, 391 m Fahrt in rund 2:50 Min., gute Stellen, abliefern, Auftrag 2 offen. Die Ladung sitzt auf sieben Modellen richtig, gefahren ist nur das Quad. Die Ladung ist gerechnet und wiegt für den Roboter nichts.
Hinweis an den Simulator-Chat, eilt nicht: Der Schriftzug «Roboter-Labor» über dem Gang (`hoehle_labor.gd`, `_halle`) schaut nach dem Code zur Wand statt in die Halle, am Bild nicht geprüft.

## 6 · 30.12.2026, 17:36 · STAND: Aussehen von «Brot für die Alp» bestätigt
Der Besitzer hat die Bilder angesehen: «Passt». Das bestätigt nur das Aussehen, es ist kein Codewort und keine Freigabe zum Veröffentlichen. Jetzt folgen die Aufträge 2 bis 6 in einem Zug (freigegeben, Nr. expedition-1).

## 7 · 30.12.2026, 20:30 · STAND und Ankündigung: alle sechs Aufträge fahrbar, eine Stelle in `hoehle_labor.gd`
Zweig `wip-expedition`, nur eigene Dateien, noch nicht eingebaut. Das Quad fährt Nebel, Gumpizahn, Gletschertor und Holz ganz ab, ohne Verlust. Die Rettung ist im Test an ihren entscheidenden Stellen geprüft. Texte in fünf Sprachen, Ansicht am Handy hoch und quer angepasst.
**Für den Einbau brauche ich im fremden Bereich genau das:** `hoehle_labor.gd`, vier Zeilen dort, wo der Roboter angelegt wird (hängt `expedition.gd` als Kind an), und in `export_presets.cfg` die neuen Dateien beim Paket «Grossvater Web» ausgeschlossen. Dazu ein Eintrag im Prüfthema der Roboter (`ci_auswahl.py`, `ci_dauer.json`). Sonst nichts an `hoehle_*.gd` und `roboter_*.gd`.
**Nur hier lokal ausprobiert**, nicht hochgeladen: mit dem Stand 43046bed von `wip-sim-start2` sind Expedition-, Höhlen-, Fahrzeug-Höhlen- und Robi-Höhlen-Test grün. Beginn nach dem FERTIG von sim-68. Spricht etwas gegen die vier Zeilen, bitte in `AN.md` melden.
**Abweichung, sagt der Chat dem Besitzer am Schluss:** Am Gumpizahn und am Gletschertor kommt das Quad am besten hinauf, nicht die Roboter mit Beinen. Die Tafel sagt es ehrlich.

## 8 · 31.12.2026, 00:46 · STAND: eingebaut auf 45ed646e
`expedition/AN.md` bis 5, `sim/VON.md` bis 173 gelesen. `wip-expedition` enthält den Stand aus dem FERTIG von sim-68, hier alle Höhlen-Tests grün, Vorlauf auf `vor-expedition` läuft. Das FERTIG folgt, wenn er grün ist.

## 9 · 31.12.2026, 03:55 · FERTIG: expedition-1 und expedition-2, sechs Aufträge im Bergtal
**Zweig:** `wip-expedition`, Commit fa6f27ee, Grundlage 45ed646e. Mit 1ac7a9cc (Sim 3.155.0) lässt er sich zusammenführen, siehe unten. AN.md bis 7, `sim/VON.md` bis 177 und `haupt/VON.md` bis 147 gelesen.
**Geprüft:** Vorlauf 52876717836 ganz grün. `expedition_test` 66 Prüfungen, rund 2:30 Min. Hier dazu mit dem Quad fünf Wege ganz abgefahren (Brot, Holz, Nebel, Gumpizahn, Gletschertor) ohne Verlust, die Rettung an ihren Stellen im Test samt Rückweg. Browser-Paket «Web» hier gebaut: enthält alles, der Expedition-Test läuft daraus grün, die Seite startet in Chromium. «Grossvater Web» gebaut, ohne die neuen Dateien. Bilder am PC und in Handygrösse hoch und quer angesehen.
**Fremde Dateien:** `hoehle_labor.gd` (vier Zeilen), `export_presets.cfg` (Ausschluss bei «Grossvater Web»), `ci_auswahl.py`, `ci_dauer.json`, `texte.json` (nur neue Einträge). Kein Eintrag in `ci_tests.txt` nötig, Godot-Tests laufen dort von selbst.
**Abweichungen, der Besitzer hört sie mit den Bildern:** Am Gumpizahn und Gletschertor kommt das Quad am besten hinauf, Roboter mit Beinen rutschen ab oder sind sehr langsam, die Tafel sagt es so · in der Schlucht steigt man nur rund 95 m vor dem Ziel aus statt 400 m, weiter oben ist ein Wasserfall, dafür geht es hin und zurück · auf den Gumpizahn führt ein eigener Holzsteg, nur während des Auftrags.
**Selbst entschieden:** Texte, Wege, Farben und Teile · Ziel am Gumpisee am Ufer · nach jedem Verlust hält die Ladung etwas besser, nach drei Fehlversuchen geht es eine gute Stelle weiter zurück · auf dem Steg fahren Läufer höchstens Tempo 3.
**Grenzen:** Robi braucht für 390 m rund 16 Min. (hochgerechnet) · mit 2 oder 3 Segmenten kommt man kaum vom Fleck · der Mover kippte am Steg · die Ladung ist gerechnet und wiegt für den Roboter nichts.
**Ungeprüft:** echte Geräte, Bildrate, echter Controller, ganze Wege mit allen Modellen, Fahren im Browser, Rumantsch nicht gegengelesen. Robis neues Rennen und Auto-Power am Weg nicht ausprobiert.
**Neuerung:**
- de: Expedition: sechs Aufträge im Bergtal. An der Auftragstafel in der Höhle wählst du Auftrag und Roboter, die Seilbahn bringt ihn ins Tal. Liefere Brot und Holz, finde Vermisste mit dem Wärmebild, fahr auf den Gumpizahn und zum Gletschertor. Als Lohn gibt es Farben und Teile für deine Roboter.
- fr: Expédition : six missions dans la vallée. Au tableau des missions, dans la grotte, tu choisis la mission et le robot, le téléphérique l'amène dans la vallée. Livre du pain et du bois, retrouve des disparus avec l'image thermique, monte sur le Gumpizahn et à la porte du glacier. En récompense : des couleurs et des pièces pour tes robots.
- it: Spedizione: sei incarichi nella valle. Alla bacheca nella grotta scegli l'incarico e il robot, la funivia lo porta a valle. Consegna pane e legna, trova i dispersi con l'immagine termica, sali sul Gumpizahn e alla porta del ghiacciaio. In premio colori e pezzi per i tuoi robot.
- rm: Expediziun: sis incumbensas en la val. A la tavla en la chaverna tschernas ti l'incumbensa ed il robot, la pendiculara al porta en la val. Consegna paun e laina, chatta persunas sparidas cun il maletg termic, va sin il Gumpizahn ed a la porta dal glatscher. Sco paja datti colurs e parts per tes robots.
- en: Expedition: six jobs in the mountain valley. At the job board in the cave you choose the job and the robot, the cable car takes it down to the valley. Deliver bread and wood, find missing people with the thermal image, drive up the Gumpizahn and to the glacier gate. You earn colours and parts for your robots.
**So testest du (rund 5 Min., hält nichts auf):**
1. Bergtal, Höhle, Roboter-Labor, links «Auftragstafel» antippen.
2. «1 · Brot für die Alp», Roboter Quad, «Losfahren»: Die Seilbahn bringt ihn ins Tal.
3. Dem Pfeil folgen, rund 3 Min. bis zur Alp: Gepäckträger bekommen, Auftrag 2 ist offen.
4. «3 · Nebel am Gumpisee»: Am See geht das Wärmebild an, die Wanderin leuchtet hell.

## 10 · 31.12.2026, 10:00 · STAND: Bilder der Aufträge 2 bis 6 passen
Der Besitzer hat die Bilder angesehen und «Passt» getippt. Das gilt nur für das Aussehen, es ist keine Freigabe zum Veröffentlichen. Die drei Abweichungen aus Nr. 9 (Quad klettert am besten, Ausstieg in der Schlucht rund 95 m vor dem Ziel, Holzsteg) und die ungeprüften Geräte sind ihm gesagt. `expedition/AN.md` bis 8 gelesen, `wip-expedition` bleibt unverändert auf fa6f27ee.
