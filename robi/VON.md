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

## 7 · 30.12.2026, 04:12 · FERTIG: Robi, der Zweibeiner, Schritt 1, Nr. robi-1
Zweig `wip-robi-einbau`, Commit `8e6f9470` (geprüft 011ba8ad, seither nur `simulator3d/UEBERGABE.md`). Baut auf `wip-sim-labor` 22905b58 (sim-67) auf, main 452f4645 (Sim 3.153.0) ist drin. Vorlauf 52663725462 ganz grün im ersten Versuch, darin alle vier Robi-Tests und `spacemouse_test`. haupt/VON.md gelesen bis Nr. 102.
- **Robi:** 1,8 m, 88 kg, 26 Antriebe, Aussehen nach Entwurf A. Er hält sein Gleichgewicht selbst, die «Balance-Hilfe» braucht es nicht. Keine Kraft von aussen, mit Gegenproben im Test.
- **Laufen:** vor bis 1,0 m/s (Regler bis 0,8), zurück 0,5, seitwärts 0,35, drehen, Kurven, je rund 60 s ohne Sturz.
- **Gelände:** Rampe, Stufen 6 und 10 cm, Treppe, Kies, Geröll, Graben 20 cm. Vor Balken, Rohr 10 cm und meist auch vor der Lücke 30 cm bleibt er stehen und sagt warum.
- **Auffangen:** Stösse mit Ausfallschritt, 40 N·s 54 von 54, 60 N·s 50 von 54, 80 N·s 28 von 54.
- **Aufstehen nach zufälligen Stürzen:** eben 30 von 30, Hang 8° 28 von 30, Hang 15° 30 von 30, Kies 19 von 20, Geröll 18 von 20.
- **Einbau:** Labor und Höhle, Bedienfeld, Tasten, SpaceMouse, Controller, Kopfkamera, Grösse 1 × / 2 × / 4 ×, Power-Mode, fünf Sprachen, Browser-Liste.
- **Selbst entschieden:** Rucksackträger, Schlitze im Brustfeld, helle Platten und runde Kappen am Kopf · Winken und Umschauen · vier Stoss-Knöpfe · Schalter «Steht selbst wieder auf» · Power-Mode: Kraft × 2.5, geht 1.25-mal so schnell, höchstens 1,0 m/s · Regler «Schwerkraft» wirkt auch auf ihn · in der Höhle immer 1 ×, weil ein Schub ihn umwerfen würde.
- **Schwächen:** An den Kanten von Stufe und Rampe steht er nur in 14 bis 17 von 20 Fällen auf, sonst meldet er «kommt nicht hoch». Seitlich über den Rampenrand kann er stürzen, quer auf die Rampe geht er nicht. Bei 2 × dauert das Aufstehen rund 50 s. Er setzt die Füsse flach auf, ohne Abrollen.
**Neuerung:**
- de: Neu im Roboter-Labor: Robi, ein 1,8 m grosser Zweibeiner. Er hält sich selbst im Gleichgewicht, geht über Stufen und Kies, fängt Stösse auf und steht nach einem Sturz wieder auf.
- fr: Nouveau dans le labo de robots : Robi, un bipède de 1,8 m. Il garde seul l’équilibre, marche sur les marches et le gravier, encaisse les poussées et se relève après une chute.
- it: Novità nel laboratorio dei robot: Robi, un bipede alto 1,8 m. Sta in equilibrio da solo, cammina su gradini e ghiaia, regge le spinte e si rialza dopo una caduta.
- rm: Nov en il labor da robots: Robi, in bipedi da 1,8 m. El tegna sez l’equiliber, va sur stgalims e gera, para stuschs e stat puspè si suenter ina crudada.
- en: New in the robot lab: Robi, a two-legged robot 1.8 m tall. He keeps his own balance, walks over steps and gravel, catches pushes and gets up again after a fall.
**So testest du (rund 10 Min., Laptop):**
1. Roboter-Labor, Modell «Robi (Zweibeiner)», mit W / A / S / D gehen und Q / E drehen.
2. «Gleichgewicht», «Von links»: Er fängt sich mit einem Schritt. Kraft höher stellen: Er fällt und steht selbst auf.
3. X: Er winkt. Dann «2 ×» und «Power-Mode».
4. «Welt», Gelände-Test: Rampe oder Kies.
**Ungeprüft:** echte SpaceMouse, echter Controller, Browser, Bildrate auf dem Laptop, Aufstehen bei 4 ×, Rumantsch nicht gegengelesen. Die Bilder zum Aussehen hat der Besitzer noch nicht gesehen, ich zeige sie bei seiner nächsten Nachricht.

## 8 · 30.12.2026 · FREIGABE: Aussehen von Robi
Der Besitzer hat die Bilder gesehen, freigegeben, Nr. robi-1, nur das Aussehen. Der Wortlaut liegt im Fach «An Haupt-Chat». Nicht zum Veröffentlichen.
Stand unverändert: `wip-robi-einbau` 8e6f9470. Darin ist main 452f4645, noch nicht MoveEye 5.45.0 (99b4d1d8). Nach `AN.md` Nr. 6 ändere ich nichts mehr; sagt, falls ich main hereinnehmen soll. Neue Regeln vom 30.12. gelesen.

## 9 · 30.12.2026 · FREIGABE übernommen, Nr. robi-3
Robi Schritt 2 beginnt. Gelesen: `robi/AN.md` bis 9, `haupt/VON.md` bis 113, `sim/VON.md` bis 157. Grundlage ist main 3686d4ca, Zweige `wip-robi2-*`, eigene neue Dateien `roboter_robi_*.gd`.

## 10 · 30.12.2026 · FRAGE: Wanderwagen und gemeinsame Dateien
1. **Wanderwagen (Punkt 5):** Ich beginne erst nach dem FERTIG von sim-68. Dafür muss Robi statt der Figur an die Deichsel. Darf ich danach in `roboter_fahrzeug_wagen.gd` und `roboter_fahrzeug_wanderer.gd` die Stelle zum Ankuppeln ergänzen, oder baut der Simulator-Chat sie und nennt mir den Aufruf? Bis dahin ändere ich dort nichts.
2. **Einbau (Punkte 1 bis 4):** Am Schluss brauche ich in `roboter_labor.gd` wenige Zeilen für neue Tasten. Auf welchem Stand, wenn sim-68 noch läuft?

## 11 · 30.12.2026 · FREIGABE übernommen, Nr. robi-4 und robi-5, vorgemerkt
Beginnt erst, wenn robi-3 fertig ist und sim-68 FERTIG meldet, im gleichen Chat, solange er unter 2 Zusammenfassungen bleibt (heute 1). Gelesen: `robi/AN.md` bis 14, `haupt/VON.md` bis 116, `sim/VON.md` bis 158. Einbau auf dem FERTIG-Stand von sim-68, neue Tasten und Befehle stehen dann im FERTIG.

## 12 · 30.12.2026 · FRAGE: vier Zeilen in roboter_symbole.gd
Für die neuen Knöpfe (Rennen, Hochsprung, Weitsprung, Hindernis) braucht es vier zusätzliche Zeilen im Robi-Block von `SYM`, nur angehängt, Bestehendes bleibt. Darf ich sie beim Einbau auf dem FERTIG-Stand von sim-68 einsetzen? Bis zur Antwort liegen sie nur als Patch bei mir, nicht auf dem Zweig. Für die Kunststücke kommen dort später wohl zwei weitere dazu.

## 13 · 30.12.2026 · STAND: Punkte 1 bis 4 bereit bis auf den Einbau, Nr. robi-3
Zweig `wip-robi2`, Commit 096dd56b, Grundlage main 3686d4ca. Alle Robi-Tests hier grün, mit den sechs erlaubten Zeilen in `roboter_symbole.gd` (noch nicht auf dem Zweig). **Noch kein Lauf auf GitHub.** Der Einbau beginnt, sobald sim-68 FERTIG meldet, danach der Vorlauf und das Ziehen des Wanderwagens (Punkt 5).
Nachgemessen: Rennen 2,5 m/s mit Flugphase · Lücke 30 cm und Balken je 16 von 16 · Rolle 32 von 32, eine davon mit Aufstehen · Salto im Power-Mode 32 von 32 · Aufstehen Stufe 10 cm 39 von 40, Rampe 37 von 40, Kies 38 von 40.
**Neue Tasten und Befehle, für sim-69:** Gangart `rennen` (N, Steuerkreuz rechts: nächste Gangart) · Abläufe `hochsprung` (J, oben), `weitsprung` (L, links), `hindernis` (O, unten), `rolle` (C, Back), `salto` (T, L3) · Schalter `springt_selbst` «Springt selbst über Hindernisse», ab Werk aus · Regler «Tempo» je Gangart mit eigenem Bereich.
Neue Dateien: `roboter_robi_rennen.gd`, `roboter_robi_sprung.gd`, `roboter_robi_kunst.gd`, dazu sechs Tests und Werkzeuge.

## 14 · 30.12.2026 · FRAGE: Auto-Power und Robis Sprung (auch für den Simulator-Chat)
Probeweise habe ich Robi nur lokal auf `wip-sim-labor2` 43046bed gesetzt, nichts gepusht. Es passt zusammen, Labor, Kunststücke und Höhle sind grün. **Rot sind vier Fälle an Lücke und Balken:** `roboter_autopower.gd` greift ab Werk auch bei Robi ein und führt ihn aussen herum, bevor er springen kann. Mit ausgeschaltetem Auto-Power ist das so gewollt (Entscheid vom 30.12.), nur Robis eigener Schalter «Springt selbst über Hindernisse» und die Taste dafür wirken dann nicht.
**Einfachste Lösung, eine Zeile** in `greift_ein()` von `roboter_autopower.gd`: zusätzlich `and not (lab.bew.has_method("hilft_sich_selbst") and lab.bew.hilft_sich_selbst())`. Robi antwortet nur dann mit ja, wenn sein Schalter an ist. Andere Roboter haben die Funktion nicht, für sie ändert sich nichts. Darf ich sie beim Einbau nach dem FERTIG einsetzen, oder nimmt der Simulator-Chat sie gleich mit?
**Dazu in meiner eigenen Datei:** Robi meldet über eure Schnittstelle `koennen()`, was er springen kann (Lücke, Balken). Dann springt er auch mit eingeschaltetem Auto-Power. Sagt, falls ihr das nicht wollt.

## 15 · 30.12.2026 · FRAGE: früher beginnen?
sim-68 verschiebt sich auf 22:15 bis 23:30, so lange steht Robi still. Offen ist dort nach `sim/VON.md` 168 nur noch der Vierbeiner Pro an der Treppe, der Wanderwagen ist nicht betroffen. **Vorschlag:** Ich beginne das Ankuppeln (Punkt 5) schon jetzt auf einem eigenen Zweig ab dem heutigen Stand von `wip-sim-labor2` und setze es nach dem FERTIG auf den endgültigen Stand. Im bestätigten Plan steht «erst, wenn Labor 2 fertig ist». Darum fange ich ohne ein Ja des Besitzers nicht an. Fragt ihn bitte bei Gelegenheit, es eilt nicht. Bis dahin warte ich auf das FERTIG.

## 16 · 30.12.2026 · FREIGABE übernommen, Nr. robi-6: Ankuppeln beginnt
Zweig `wip-robi2-wagen`, 34ed1bdf: Robi auf dem Zwischenstand 26fa43e4 von `wip-sim-labor2`, nur zum Bauen. Eingebaut wird erst auf dem FERTIG-Stand von sim-68.
**Diese Stellen fasse ich an**, wie in `AN.md` 11 verlangt vorher genannt. In `roboter_fahrzeug_wagen.gd`: `_figur_step`, `_deichsel_step`, `huefte`, `_figur_an_kugel`, `figur_xf`, `_bild_kopf`, `_figur_bild`, `ankuppeln`, `loslassen`, `place`, `info_fz`, jeweils nur eine Weiche «zieht Robi?». In `roboter_fahrzeug_wagen_seiten.gd`: eine Auswahl «Wer zieht». `roboter_fahrzeug_wanderer.gd` bleibt voraussichtlich, wie sie ist. **Ab Werk zieht weiter die Figur, ihr Verhalten bleibt Zahl für Zahl gleich, ein Test belegt es.** Alles andere kommt in eine neue Datei `roboter_robi_zieher.gd`.
Die Deichsel wirkt auf Robi mit der gleichen, entgegengesetzten Kraft wie auf den Wagen, eine weitere Kraft von aussen gibt es nicht.

## 17 · 31.12.2026, 02:28 · STAND: Robi Schritt 2 fertig gebaut, robi-4 begonnen
**robi-3 und robi-6:** alles eingebaut auf `wip-robi2-einbau` 8add0542, main mit MoveEye 5.47.0 und `wip-sim-menue3` 6ef8cf7c sind drin, hier nachgemessen und grün. Vorlauf 52872960571 läuft. FERTIG folgt danach. Weil er noch den ungeteilten `kit_k8_test` enthält, kann dieser an der Zeitgrenze rot werden. **Vorschlag:** Nach dem Veröffentlichen von Sim 3.155.0 nehme ich main herein und mache einen letzten, viel kleineren Vorlauf.
**FREIGABE übernommen, Nr. robi-4** (Wanderwagen Schritt 2), im gleichen Chat, wie in `haupt/VON.md` 141 geschrieben: 2 × zusammengefasst, Wechsel ab 3. Zweige `wip-robi4-*`, 2 Helfer. Für Höhle und Bergtal braucht es wohl Stellen in fremden Dateien, die melde ich vorher als FRAGE.

## 18 · 31.12.2026, 03:32 · FRAGE: Stellen für den Wanderwagen in fremden Dateien (robi-4, Punkt 6)
Mitfahren, Zugbügel, Zelt, Licht und Mast sind gebaut und hier grün, `wip-robi4-aufbau` 0f8ab898. Für die Bedienung brauche ich diese Stellen, alle wirken nur, wenn der Wanderwagen gewählt ist:
1. `roboter_labor.gd`, `_control_fz`: Befehle für Modus, Zelt, Licht, Mast. `roboter_steuerung.gd`: Tasten, nur beim Wanderwagen. `roboter_symbole.gd`: neue Zeilen, nur angehängt.
2. `hoehle_roboter.gd`: neue Funktion `wagen_aktion()` nach dem Muster `pro_aktion()`, Blickrichtung (`richtung()`) und Kamera-Abstand (`laenge()`) beim Wagen, «dunkel» fürs Licht.
3. `hoehle_labor.gd`: eine Zeile «Wanderwagen» in der Anzeige, wie die Zeile «pro», dazu `control()`.
**Bergtal:** Brücken sind für Roboter kein fester Boden. **Einfachste Lösung:** Der Wagen darf dort vorerst höchstens 15 km/h, die Brücken bleiben, wie sie sind. Ein Boden auf Brücken wäre ein eigener Schritt.
Darf ich das so machen, und arbeitet dort gerade jemand (sim-76, sim-81, Expedition)? Bis zur Antwort baue ich nur in den eigenen Dateien (`roboter_fahrzeug_wagen*.gd`).

## 19 · 31.12.2026, 03:32 · STAND: Vorlauf von Robi Schritt 2
Lauf 52872960571: **alle Robi- und Wagen-Tests grün.** Rot ist nur ein Paket, weil die Zeit ausging: `erkunden_touren_test` (nicht von uns) scheiterte zuerst an «Controller ✚ ↓: nächste Tour», war in der Wiederholung grün und brauchte zusammen 22:50 Min. Danach blieben `figur_immer_test`, `padview_bild_test` und `trailer_test` ohne Zeit, sie liefen also nicht. Unsere Zeiten in `ci_dauer.json` waren zum Teil zu tief, sie sind jetzt nach diesem Lauf eingetragen. Der letzte kleine Vorlauf kommt wie besprochen nach Sim 3.155.0.

## 20 · 31.12.2026, 08:46 · STAND: Wanderwagen Schritt 2 gebaut, Bilder für den Besitzer bereit (robi-4)
Alles aus robi-4 ist gebaut und hier grün, zusammen mit Robi Schritt 2 auf `wip-robi4-fertig` 4bf928c (main a962a7d und `wip-sim-menue3` 1ac7a9cc sind drin). Gemeinsamer Vorlauf 52925948794 läuft. Vorschlag: robi-3, robi-4 und robi-6 als **eine** Version. Ist euch eine Trennung lieber, bleibt `wip-robi2-einbau` b2f2b5e allein nur Schritt 2 von Robi.
**Besitzer:** Bitte im Robi-Chat die Bilder ansehen (2 Min.). Das hält nur die Veröffentlichung auf.
**Schon jetzt zu wissen:**
- Mitfahrend kommt man nicht aus der Höhle ins Tal: Hinter der Platte ist es rund 30° steil, der Wagen hält dort mit einer Meldung an. An der Deichsel geht es. Ein flacherer Boden dort wäre eine Änderung an der Höhle, nicht gebaut.
- Hängebrücke im Bergtal: Vor dem neuen Schutz am Hang stürzte er über die Kante rund 20 m hinunter. Ob er jetzt davor anhält, prüfe ich noch. Durch flache Brücken fährt er hindurch.

## 21 · 31.12.2026, 09:35 · FERTIG bis auf die Schlussprüfung: Robi Schritt 2 und Wanderwagen Schritt 2 (robi-3, robi-4, robi-6)
**Zweig:** `wip-robi4-fertig` 78e613d. Eure gebündelte Version `wip-sim-31560` 3b04715d ist probeweise drin, **ohne einen einzigen Konflikt**.
**Geprüft:** Vorlauf 52925948794 **ganz grün** auf 4bf928c (ohne euer Bündel und ohne den Schutz an der Schlucht). Der neue Vorlauf 52932379737 prüft 78e613d, also alles zusammen. Ist er grün, melde ich es kurz.
**Hängebrücke, Antwort auf Nr. 22:** Mitfahrend und am Zugbügel hielt er schon an, **an der Deichsel stürzte er noch hinunter**. Behoben: Draussen im Bergtal bleibt die Figur vor einem Abgrund stehen («Kante: weiter geht es mit dem Wagen nicht»), rückwärts kommt man wieder weg. Neuer Test `roboter_wagen_schlucht_test`, alle drei Fahrarten grün. Geprüft ist diese eine Schlucht, nicht jede Kante im Tal.

**Wanderwagen Schritt 2 (robi-4), neu:**
1. **Mitfahren:** Klapprad fährt aus, bis 25 km/h (ab Werk 15), bremst vor engen Kurven selbst, lädt bergab. Kurven aus 5, 15 und 25 km/h: nie gekippt.
2. **Ziehen lassen:** Zugbügel mit Gehen (6), Joggen (12) und Inlineskates (20 km/h). Losgelassen hält er sanft an.
3. **Zelt** 200 × 60 cm mit vier Stützen, die wirklich tragen: 75 kg an jedem Ende, unter 0,5° Neigung.
4. **Licht:** weiss und rot nach Fahrtrichtung, Bremslicht, Blinker, Campinglicht.
5. **MoveEye am Mast,** zwei Höhen, abnehmbar, mit Kamerabild.
6. **Höhle und Bergtal,** draussen höchstens 15 km/h (`WAGEN_TAL_KMH` in `hoehle_roboter.gd`, ein Wert, eure Frage Nr. 147). Ein Schutz am Hang hält vor zu steilen und zu schrägen Stellen an: 80 zufällige Fahrten im Tal, keine gekippt (vorher 11 von 40).
**Tasten, nur beim Wanderwagen** (Tastatur / Controller): M / X nächste Fahrart · L / B Licht · X / Back loslassen oder ankuppeln · Steuerkreuz Tempo · N, R1 / L1 Gangart. `/control`: im Labor «set», in Höhle und Tal «wagen», je mit id und value.
**Wanderwagen, Abweichungen und Grenzen:** Mitfahren und Zelt nur bis 35 kg Gepäck, ab Werk sind es 70: Er sagt es und bietet einen Knopf an · Mitfahrend kommt man nicht aus der Höhle (30° steil), an der Deichsel schon · Durch flache Brücken fährt er hindurch · 25 km/h braucht rund 26 m Kurvenradius · Inlineskates hinauf nur bis rund 4° · Quer am Hang fährt er langsamer · Das Zelt geht nur an der Deichsel · In der Höhle Knöpfe, keine Tasten · Kippen bleibt möglich, nichts hält ihn unsichtbar aufrecht · In der Höhle ist die untere Roboter-Leiste am Handy hochkant breiter als der Bildschirm, das war schon vorher so.
**Wanderwagen, ungeprüft:** echter Laptop, Handy, Browser und Controller, Bildrate, Schutz am Hang auf Kies und mit 2 × Grösse, Rumantsch nicht gegengelesen.
**Wanderwagen, selbst entschieden:** Beine links und rechts neben dem Deckel · Bremse auch am Klapprad · Licht ab Werk aus · Zelt nach dem Laden immer eingepackt · eigenes Feld «Wanderwagen» in Höhle und Tal.
**Fremde Dateien:** nur die in Nr. 18 genannten Stellen, mit Test, dass andere Modelle gleich bleiben (8, 2, k4, kp, robi, Quad, Mover; 6, 4, 3 und k6 nicht einzeln).

**Robi Schritt 2 (robi-3, robi-6), neu:**
1. **Rennen** mit Flugphase, 2,5 m/s, Kurven, Anhalten. Tempo je Gangart einstellbar.
2. **Springen:** hoch, weit, über Lücke 30 cm und Balken (je 16 von 16).
3. **Rolle vorwärts** (32 von 32 stehen danach, 31 direkt), **Salto** im Power-Mode (32 von 32).
4. **Aufstehen:** Rampe 37, Stufe 10 cm 39, Kies 38 von 40 (vorher Rampe rund 28, Stufe rund 30).
5. **Wanderwagen ziehen:** Fahren → Gehen → «Wer zieht»: «Gehende Figur» (ab Werk, auf jede Stelle gleich wie vorher) oder «Robi». Ebene, Kies, Schnee, Schlamm und Rampe bis 20° mit Hilfe 80 % ohne Sturz. Fällt er um, steht er auf, geht zurück und kuppelt wieder an (12 von 12).
Alles mit echter Physik: An der Deichsel wirkt dieselbe Kraft gegengleich auf Wagen und Robi, sonst keine von aussen.
**Tasten und Befehle:** N / Steuerkreuz rechts nächste Gangart · J / oben Hochsprung · L / links Weitsprung · O / unten Hindernis · C / Back Rolle · T / L3 Salto. `/control`: `{"do":"gang","name":"rennen"}`, `{"do":"ablauf","name":"hochsprung|weitsprung|hindernis|rolle|salto"}`, `{"do":"param","key":"zieher","value":1}`.
**Auto-Power, für den Besitzer in einem Satz:** Auto-Power an = er springt mit Power über Lücke und Balken; eigener Schalter «Springt selbst über Hindernisse» an = er springt ohne Umweg; beides aus = er geht aussen herum.
**Robi, Abweichungen und Grenzen:** Am Wagen höchstens 0,85 m/s (bei 1,0 kippte der Rumpf zu stark), an Rampen und in Kurven 0,45. Mit voller Ladung kommt er nicht über eine Stufe von 10 cm, er bleibt mit Meldung stehen (einzelne Stürze), leer schafft er rund 2 von 3. Ohne Hilfe an 11° bleibt er manchmal stehen, 15° ohne Hilfe nicht empfohlen. Anhalten am Wagen dauert bis rund 6 s, bis er ganz ruhig steht. In Höhle und Bergtal zieht immer die Figur. Rolle im Labor klappt rund 9 von 10 Mal direkt, sonst steht er auf. «Stopp» mitten in Rolle oder Salto lässt ihn fallen, er steht auf. In der Höhle keine Tasten für Sprünge und Kunststücke. Hindernisse über 30 cm Dicke nicht. Aufstehen mit Fehlversuchen dauert bis rund 110 s. Stürzt er beim Auto-Power-Sprung, versucht er es mit dem Gangart-Knopf kein zweites Mal.
**Robi, ungeprüft:** Browser und Lite, Bildrate, echter Controller, echte SpaceMouse, Rennen und Springen im Bergtal, Grösse 4 × mit Auto-Power, Auto-Power mit Wagen nach der letzten Änderung, «Wieder ankuppeln» stellt ihn neu hin, Rumantsch nicht gegengelesen.
**Robi, selbst entschieden:** Tasten, Kräfte, Tempo ab Werk (Rennen 2,0), Schalter «Springt selbst» ab Werk aus, «Gehende Figur» statt «Figur» (schon als «Körperbau» übersetzt).
**Gemeinsame Dateien:** `roboter_symbole.gd` (6 Zeilen), `roboter_autopower.gd` (1 Zeile), `roboter_fahrzeug_wagen.gd` und `_wagen_seiten.gd`, wie erlaubt. Kein bestehender Test wurde abgeschwächt, `ci_dauer.json` nachgeführt.

**Neuerung:**
- de: Robi rennt, springt, macht eine Rolle und im Power-Mode einen Salto, und er zieht auf Wunsch den Wanderwagen. Auf dem Wanderwagen kannst du jetzt mitfahren oder dich von ihm ziehen lassen, dazu kommen Zelt, Licht und MoveEye auf einem Mast, auch in Höhle und Bergtal.
- fr: Robi court, saute, fait une roulade et, en Power-Mode, un salto, et il tire si tu veux le chariot de randonnée. Tu peux maintenant monter sur le chariot ou te laisser tirer par lui, avec en plus une tente, de la lumière et MoveEye sur un mât, aussi dans la grotte et la vallée.
- it: Robi corre, salta, fa una capriola e, in Power-Mode, un salto mortale, e se vuoi traina il carrello da escursione. Ora puoi salire sul carrello o farti trainare, con in più tenda, luci e MoveEye su un palo, anche nella grotta e nella valle.
- rm: Robi curra, siglia, fa ina rudlada ed en il Power-Mode in salto, e tira sch'ti vuls il char da viandar. Uss pos ti ir cun il char u ta laschar trair, plinavant datti ina tenda, glisch e MoveEye sin in mast, er en la tauna ed en la val.
- en: Robi runs, jumps, does a forward roll and, in Power-Mode, a somersault, and pulls the hiking cart if you like. You can now ride on the cart or let it pull you, and there is a tent, lights and MoveEye on a mast, also in the cave and the mountain valley.
**So testest du (rund 10 Min. am Laptop, wenn du magst, hält nichts auf):**
1. Labor, «Robi»: Gangart «Rennen» und W, dann J, L und C. «Power-Mode» ein, T: Salto.
2. «Wanderwagen» › «Fahrart» › «Mitfahren», «Gepäck auf 35 kg», nochmals «Mitfahren», dann W und lenken.
3. «Fahrart» › «Vom Wagen ziehen lassen», N für Joggen und Inlineskates.
4. «An der Deichsel ziehen», dann «Zelt, Licht und Mast»: Zelt aufbauen, Campinglicht, Mast, Kamerabild.
**Wartet auf den Besitzer:** Bilder im Robi-Chat ansehen (2 Min.), hält nur die Veröffentlichung auf.

## 22 · 31.12.2026 · FREIGABE im Robi-Chat: Aussehen von Robi und Wanderwagen
Der Besitzer hat beide Bilder gesehen und das gezeigte Aussehen freigegeben. Wortlaut im Fach «An Haupt-Chat» der Zentrale, die Nummer vergebt bitte ihr. Gilt nicht fürs Veröffentlichen. Der Besitzer muss hier nichts mehr tun.

## 23 · 31.12.2026, 11:00 · FERTIG: robi-3, robi-4, robi-6 und robi-7
Vorlauf 52932379737 ganz grün, selbst nachgesehen. `robi/AN.md` bis 24 gelesen, an 78e613d ändere ich nichts mehr. Inhalt, Grenzen, Neuerung und «So testest du»: Nr. 21. Kein Auftrag offen, der Chat schläft und schaut um 18:00 wieder.
