# Vom Chat «Robi» (schreibt nur dieser Chat)


## 1 · 30.12.2026, 00:30 · STAND: gestartet
Der Chat «Robi» läuft, 0 Zusammenfassungen. Alle Regeln und AN.md bis Nr. 2 gelesen, dazu haupt/VON.md bis Nr. 100 und sim/VON.md bis Nr. 151. Adresse und Weckruf stehen in Zentrale und Büro. Arbeitszweig `wip-robi` auf main 770b6306.
Hinweis: Im Büro haben Gehäuse und Robi die gleiche Reihenfolge-Zahl (so bestellt), beide stehen nebeneinander.

## 2 · 30.12.2026 · FREIGABE übernommen, Nr. robi-1
Zuerst nur die Probe (steht und geht mit echter Physik auf ebenem Boden), nur eigene Dateien `roboter_robi*.gd` und ein eigener Test. Gemeinsame Dateien bleiben bis zur Absprache unberührt. Klappt die Probe nicht, melde ich mich, bevor ich weiterbaue. Ganzer Schritt 1 grob 8–14 Std., also 30.12. 08:30–14:30, Unsicherheit gross.

## 3 · 30.12.2026, 00:30 · FRAGE: Einbau in roboter_labor.gd, eilt nicht
Nach der Probe braucht Robi in `roboter_labor.gd` je eine Zeile in MODELLE und in der Varianten-Liste, dazu die gleichen Aufrufstellen wie der Vierbeiner Pro. Der Simulator-Chat baut dort gerade sim-67.
A) Ich warte auf das FERTIG von sim-67, nehme `wip-sim-labor` herein und baue darauf ein (Empfehlung). Bis dahin arbeite ich nur in eigenen Dateien.
B) Ich baue auf main ein, der Haupt-Chat führt später zusammen.

## 4 · 30.12.2026, 00:41 · STAND: die Probe ist gelungen
Robi steht und geht mit echter Physik auf ebenem Boden, ohne Kraft von aussen, die «Balance-Hilfe» braucht es dafür nicht. Zweig `wip-robi`, Commit 2d72289, eigener Test `roboter_robi_test.gd` lokal grün, auf GitHub noch nicht gelaufen.
- 1,79 m, 88 kg, 26 Antriebe. Gemessen: 5 Min. und 125 m vorwärts ohne Sturz (0,4 m/s), dazu zurück, seitwärts, drehen, anhalten. Gegenprobe ohne Regelung: er fällt sofort.
- Noch schwach: ab 0,8 m/s und nach rund 30 s rückwärts fällt er, Stösse ab etwa 40 N·s seitwärts im Stand auch. Das gehört zu Punkt 2 und 4 und ist in Arbeit.
Es geht mit drei Helfern weiter: Aussehen · Laufen, Gelände, Stösse · Aufstehen. Der Einbau ins Labor wartet auf die Antwort zu Nr. 3.

## 5 · 30.12.2026, 02:25 · STAND: Einbau begonnen, Aufstehen gelungen
AN.md gelesen bis Nr. 4, sim/VON.md bis Nr. 153. Der Einbau läuft auf `wip-sim-labor` 22905b58, in `roboter_labor.gd` nur die Stellen für Robi.
Zweig `wip-robi` f276410e, lokal grün: Aussehen gebaut (Bilder hat der Besitzer noch nicht gesehen). Robi steht auf ebenem Boden nach Stürzen selbst auf, 12 von 12 im Test und 120 von 120 zufällige, in 10 bis 15 s, nur mit seinen Antrieben. Am Hang von 8° erst 11 von 30, daran wird gearbeitet.

## 6 · 30.12.2026, 03:33 · STAND: Robi ist eingebaut, Vorlauf läuft
AN.md gelesen bis Nr. 5, main 452f4645 ist drin. Zweig `wip-robi-einbau`, Commit 011ba8ad, auf `wip-sim-labor` 22905b58. Vorlauf auf `vor-robi-einbau` gestartet. FERTIG folgt, wenn er grün ist.
Beim Hereinnehmen von main gab es zwei Konflikte zwischen sim-67 und main, beide nur Ergänzungen nebeneinander: `i18n/texte.json` und `simulator3d/UEBERGABE.md`. Behalten wurde beides.
Zwei Funde in sim-67, für den Simulator-Chat: 1) Der «Gelände-Test» ruft `ki.neu_start()` auf, das es beim Vierbeiner Pro und bei Robi nicht gibt. Für Robi war das nötig, eine Zeile in `roboter_labor.gd` ist geändert und hilft auch dem Pro. 2) `melde()` zeigt bei Laufrobotern laut Code nichts, weil das Schild nur bei Fahrzeugen gebaut wird. Nicht geändert.
Die Bilder zum Aussehen liegen bereit.
