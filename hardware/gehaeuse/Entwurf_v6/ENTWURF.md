# Gehäuse v6 – Entwurf Runde 1–12 und Druckfassung Beta (30.11. – 07.12.2026)

**Entwurf + Beta-Druckfassung (ungetestet).** Kein Release, `bau.json` und die Bau-Infos von v5 bleiben unverändert (Bau-Infos v6 ab Runde 11 nachgezogen); die Beta-STL
liegen in [`../Druckdateien_v6_Test/`](../Druckdateien_v6_Test/LIESMICH.md).
v5.x ist unverändert. Quelle: [`../Quellcode/v6/v6_entwurf.py`](../Quellcode/v6/v6_entwurf.py) (nutzt v5 / v52 / pantilt nur
lesend; für die neue Kamera-Lage setzt sie zwei Werte von pantilt nur während eines Aufrufs um, die Datei bleibt gleich).

> Name: Im Archiv gibt es schon ein altes «PanTilt v6» (22.10.2026, ältere Linie). «v6» ist hier nur ein Arbeitsname.

Im Ordner `Quellcode/v6/`: Standard ist jetzt Runde 12 (`V6_RUNDE=12`, Runde 11 mit `V6_RUNDE=11`, Runde 10 mit `V6_RUNDE=10`, Runde 9 mit `V6_RUNDE=9`, Runde 8 mit `V6_RUNDE=8`); die Bilder der Runde 7 mit
`V6_RUNDE=7 V6_OUT=<ordner> python3 v6_entwurf.py bilder` (ca. 8 Min.; ältere Runden mit `V6_RUNDE=6 / 5 / 4 … bilder`), `… festigkeit` (Rohr / Nabe / Lager), Runde 3 mit `V6_RUNDE=3 … bilder_r3`), `… kabel` (Abstände Klemme / Schlaufe ↔ Kopf und Halter), `… bilder_r2`,
`… bilder_r1`; `python3 v6_entwurf.py masse_r3` (Schwerpunkt + Haltemoment Runde 3), `… kopf` (passen die Platinen in den
Kopf?), `… masse` / `… balance` (Runde 1 / 2). Runde 3 rechnet mit dem Kopf 66 × 64; `bilder_r1`, `bilder_r2`, `masse`
wählen den alten Kopf 58 × 58 selbst (sonst `V6_KOPF=v5`).

## Runde 12 (07.12.2026): Lüfterhalter + Luftkanal für den Lüfter 30 × 30

**Auftrag des Besitzers (✅ 07.12.2026):** Er hat nur einen **Axiallüfter 30 × 30 × 7,5** (Lochabstand 24, Löcher Ø3,3, 4-polig
an der Buchse FAN des Pi 5, der Pi regelt) – kein Active Cooler, kein Kühlkörper. Zwei neue Druckteile, **das Gehäuse und alle
bestehenden Teile bleiben unverändert** (Teile 01–19 Runde 11 ↔ 12 geometrisch verglichen: gleich). Quelle: `v6_entwurf.py`
Abschnitt «RUNDE 12» (`R12`, `PI5_…`, `FAN_…`, `LH12_…`, `LK12_…`), Bilder / Zahlen `python3 v6_luefter12.py bilder | zahlen`,
Prüfung `python3 check6.py luefter`.

| ![](luefter12/luefter12_1_Gesamtansicht.png) | 1 · Gesamtansicht: Lüfter im Halter (20), Luftkanal (21) zum Einlass |
|---|---|
| ![](luefter12/luefter12_2_Draufsicht_Masse.png) | 2 · Draufsicht Pi 5 mit Massen (Koordinaten der offiziellen Zeichnung) und Abständen |
| ![](luefter12/luefter12_3_Schnitt_Luftweg.png) | 3 · Schnitt: Luftweg Einlass → Kanal → Lüfter → SoC |
| ![](luefter12/luefter12_4_Druckteile.png) | 4 · Teile 20 + 21 in Druckrichtung (beide umgedreht, ohne Stützen) |

- **Masse des Pi 5 (Quelle):** Raspberry Pi 5 mechanical drawing (Raspberry Pi Ltd, RP-008347-DS-1, «Ø3, 6 mm innen neben
  Loch 1 und Loch 4»): Kühler-Löcher **Ø3 bei (3,5 / 9,5) und (61,5 / 46,5)** (Ursprung Ecke USB-C-Kante × microSD-Kante, x zu
  Ethernet / USB, y zur GPIO-Leiste). Lage SoC (33,05 / 24,01, 17 × 14,5), Stecker FAN, CAM/DISP, GPIO usw. aus der Auswertung
  der Zeichnung und des offiziellen STEP-Modells in github.com/59psi/SporePrint (`models/lib/pi5_dims.scad`). Die
  Pi-Zeichnung selbst konnte hier nicht geladen werden (Netz gesperrt); die Zahlen der Zeichnung (Ø2,7, Ø3, 6, 6, 58, 49 …)
  stimmen mit dieser Auswertung überein. **ANNAHME:** Höhe SoC 2,0 mm, Platine 1,6 (echt 1,34–1,41).
- **20 Lüfterhalter** (ASA oder PETG, 100 %, ca. 2,4 g): Platte 34 × 34 × 2 mit Öffnung Ø28 **über** dem Lüfter; der Lüfter
  hängt darunter und bläst nach unten auf den SoC. **4 Klipsstifte** Ø3,0 (Schlitz 0,6, Rastnase Ø3,7) durch die Lüfterlöcher
  Ø3,3 – rasten unter dem Lüfter ein, ohne Werkzeug. **2 Arme** zu Säulen Ø5,5 (unten Fuss Ø4,2, 2 mm hoch: Platz neben LED und
  USB-C) mit **Klipsfüssen** Ø2,8 (Schlitz 0,6, Rastnase Ø3,6, Spitze) in die 2 Kühler-Löcher Ø3. Lüfter-Unterseite 5,0 mm über
  der Platine = **3 mm über dem SoC**. Lüftermitte (31 / 24): über dem SoC, 2 mm Richtung microSD, damit der Klipsstift unten
  rechts 2,2 mm vom Stecker CAM/DISP 0 wegbleibt. Alle Stifte zeigen nach unten: **umgedreht gedruckt** (Platte auf dem Bett),
  ohne Stützen, keine Überhänge.
- **21 Luftkanal** (ASA oder PETG, ca. 7 g): Haube mit Schürze **von oben auf die Platte gesteckt** (2 Rastnasen 0,35 rasten unter
  der Platte ein, Kerben für die Arme) – abziehbar, dann sind Pi und SD frei. Kanal zur Mündung x 85–117,7 an der rechten Wand
  (0,5 mm Luft) vor dem bestehenden Einlass `R3_IN` (mit Regendach): 5 der 7 Schlitze ganz, einer halb (die Deckelschraube bei
  x 80 lässt links keinen Platz). Kanalboden 1,6 über dem Arm, innen 7,8 hoch, oben z 76,6 → **14,4 mm frei** bis zum Deckel.
  Gedruckt **umgedreht** (Dach auf dem Bett), der Kanalboden ist eine Brücke von 30 mm (ohne Stützen).
- **Luftweg:** Frischluft durch den Einlass → Kanal → Lüfter → auf den SoC; die warme Luft geht unter dem Lüfter seitlich weg und
  frei zum Auslass links (`R3_OUT`). Der Einlass hat ca. 5 × 2,8 × 8 ≈ 110 mm² im Kanal – kleiner als die Lüfterfläche; reicht
  für den geregelten Lüfter vermutlich, sonst Kanal nur aufstecken ohne Dichtung an der Wand (zieht dann auch Innenluft).
- **Prüfung** (`check6.py luefter`, Raster 0,4): kleinste Abstände Halter ↔ Platine 0,6 (Fuss steht gewollt auf), Kanal ↔
  Unterteil 1,0 (Mündung), Halter ↔ LED 1,2, ↔ Stecker FAN / Dupont-GPIO 1,5, Lüfter ↔ CAM/DISP 0 2,2, Kanal ↔ Lüfter 2,6,
  Lüfter ↔ SoC 3,0; keine Überschneidung. Wand / Überhang: siehe `Pruefung_v6.txt` (dünn sind nur die geschlitzten Stifte und
  die Rastnasen – gewollt).
- **Material:** ASA (oder PETG) wegen der Wärme über der CPU, **nicht PLA**. Neu zu kaufen: nichts (Lüfter vorhanden).
- **Nicht geprüft:** nichts gedruckt; Rastung der Stifte (Schlitz 0,6 – je nach Drucker zu streng / zu locker), Halt der
  Klipsfüsse in der echten Platine (1,34–1,41 statt 1,6: 0,2–0,3 mm Spiel nach oben), Kühlleistung nicht gemessen.
  **Nachmessen:** Lage der 2 Kühler-Löcher am eigenen Pi (Abstand zu den Befestigungslöchern 6 mm), Lüfter (30 × 30 × 7,5,
  Lochabstand 24, Ø3,3, gehen die Löcher ganz durch?), Länge des Lüfterkabels bis FAN (ca. 45 mm Luftlinie).

## Runde 11 (06.12.2026): Sterne geschraubt, Linse auch vor IR, Klotz mit Taschen, Bau-Infos v6 nachgezogen

**Auftrag des Besitzers (✅ 05.12.2026):** Kabel weiter durchs Rohr; Sterne auf dem Alu-Klotz **schrauben** (M3 / M2 +
Wärmeleitpad), Lochbild als Parameter; Linse auch vor der IR-LED; Klotz hinten leichter (mehrere kleine Taschen, Gewinde und
Wärmeweg nicht schwächen); Bau-Infos v6 nachziehen («Ja, mit dem nächsten Beta»). Quelle: `v6_entwurf.py` Abschnitt «RUNDE 11»
(`R11`, `STERN_…`, `KL_TASCHEN`), Bilder / Zahlen `python3 v6_lampe10.py bilder | zahlen` (Runde 10: `V6_RUNDE=10`).

| ![](lampe11/lampe11_1_Gesamtansicht.png) | 1 · Gesamtansicht, Kippen ±70° |
|---|---|
| ![](lampe11/lampe11_2_Explosion_Klotz_von_oben.png) | 2 · Explosion + Montage (Sterne schrauben, Linsen, Klotz von oben, Deckel) |
| ![](lampe11/lampe11_3_Halter_Ansichten.png) | 3 · Halter: Ansichten, Schnitte, Masse |
| ![](lampe11/lampe11_4_Alu_Klotz_Masszeichnung.png) | 4 · Mass-Zeichnung Alu-Klotz mit Gewinden vorne und Taschen (Tabelle: [`lampe11/Alu_Klotz_Masse.md`](lampe11/Alu_Klotz_Masse.md)) |
| ![](lampe11/lampe11_5_Alu_Klotz_3D.png) | 5 · Alu-Klotz 3D (vorne / hinten) |

- **Sterne geschraubt:** je Stern 2 × **M3 × 6** Linsenkopf ISO 7380 mit **Kunststoff-Scheibe** 0,5 (Datenblatt ILS:
  «mounting holes using M3 screws», Metallschrauben isolieren), dazwischen **Wärmeleitpad 0,25**. Gewinde im Klotz vorne
  4 × M3, 5 tief, bei y 12 / z 7,5 · 22,5 · 41,5 · 56,5. **Lochbild = Annahme (15 mm übereinander): am echten Stern
  nachmessen**, bevor der Klotz gefertigt wird – Parameter `STERN_LOCH_ABST`, `STERN_LOCH_WINKEL` (90 / 0), `STERN_SCHRAUBE`
  (M3 / M2). Schraubenköpfe 0,7 mm unter dem Rand der Linse; Rinne im Schacht unten 1 mm tiefer für den unteren Kopf.
- **Linse vor weiss UND IR** (2 × Carclo 10196): der IR-Stern ist mit seiner 50°-Linse 4,2 hoch (weiss 3,85) – die
  Linsenfassungen liegen jetzt 0,25 vor dem höheren Stern (+0,6 mm), der Schacht ist 35,5 statt 34,9 tief. Ob die Carclo
  10196 optisch zur IR-LED (OSLON Black mit eigener Linse) passt, ist nicht geprüft (Probe: Lichtfleck an der Wand).
- **Klotz leichter:** 4 Taschen hinten, 7 tief, Ecken R 2 (Fräser Ø4): neben den M3 hinten, den Litzenlöchern und den
  Kanten (Stege ≥ 2,5 / Rand 2,5–3). Die **Vorderplatte bleibt 8 mm voll** (Wärmeweg Stern → Klotz unverändert), Steg Gewinde
  vorne ↔ Tasche 2,5. **51 g statt 61 g** (−10 g).
- **Schwerpunkt** neu ausgeglichen: Klotz-Mitte x **−8,4** (Runde 10: −7,0).
- **Kabel:** wie Runde 10 durchs Rohr (Rille hinten → Rille innen → Durchgang Ø7 → Rohr 10 × 1 → Seitendeckel → Kopf).

| | Runde 10 | **Runde 11** |
|---|---|---|
| Alu-Klotz | 61 g | **51 g** (4 Taschen) |
| Halter-Gruppe (Schacht 40, Deckel 3, Klotz, Sterne + 2 Linsen 7, Schrauben + Pads 2, Rohr + Stift 7, LED 1) | 120 g | **113 g** |
| kippend gesamt | 200 g | **192 g** |
| Schwerpunkt | x +0,08 / z +0,28 mm | **x +0,02 / z +0,28 mm** |
| Haltemoment max (±70°) | 0,57 mNm | **0,51 mNm = 0,3 %** des MG90S |
| Anfahren (524 rad/s²) | 50 mNm = 28 % | **49 mNm = 28 %** |
| Schacht (08) | 34,9 × 31,4 × 66,6 | **35,5 × 31,4 × 66,6** (+ Deckel 69,1, LED-Sockel 72,1) |
| Wärme 5 Min. ohne Abgabe: 1 Stern / beide | +8 / +16 K | **+9,8 / +19,5 K** (Klotz 46 J/K) |

**Prüfung Runde 11** (`check6.py`, `Druckdateien_v6_Test/Pruefung_v6.txt`): **Kollision Pan ±90° / Neigung ±70° alles OK**
(Halter ↔ Bügel links 1,8 mm, Halter ↔ Drehteller 9,9, ↔ Bügel rechts 25,3, ↔ Klemme 27,6, ↔ Schlaufe 19,3 (Soll 9,5);
Kopf wie bisher 1,8 / 2,6). Passungen: beide Linsenfassungen Ø20,37 (Soll 20,3), Öffnung Ø18,05, M3 / M2 / Stift wie Runde 10.
Wand 08 / 19 wie Runde 10 (Bund am Rohr 0,7, Kabeldurchgang 0,9, Innenwand an der Rille 1,4 – gewollt / klein); Überhang 08
neu eine winzige Insel 0,5 mm² (Rinne-Ecke, nicht weiter untersucht), sonst wie Runde 10. STL 08 und 19 neu.

**Bau-Infos v6 nachgezogen** (`Druckdateien_v6_Test/`): Teile- und Einkaufsliste (Alu-Klotz statt Becher + Fischer ICK + Alu-
Scheiben, Sternschrauben + Kunststoff-Scheiben, Pads, 2 Linsen, Teil 19), Montage (Lochbild nachmessen, Sterne schrauben,
Linsen einlegen, Klotz von oben, Deckel, Verkabelung durchs Rohr, Test höchstens 5 Min. am Stück), LIESMICH (Nachmessen).

### Offene Punkte Runde 11
- **Lochbild der ILS-Sterne nachmessen** (Abstand, Lage, M3 oder M2) – erst dann den Klotz fertigen lassen.
- Carclo 10196 vor der IR-LED: Lichtbild prüfen (oder ohne Linse 50°, die Fassung bleibt).
- MoveEye begrenzt die Einschaltdauer (5 Min., dann Pause): eigener Zweig `mw-licht-pause`, noch nicht veröffentlicht.

## Runde 10 (05.12.2026): Scheinwerfer mit Alu-Klotz statt Bechern + Fischer-Kühlkörpern

**Auftrag des Besitzers (Skizzen 05.12.2026 21:11–21:27, OK zum Umsetzen):** ein gefertigter Alu-Klotz trägt beide
ILS-Sterne (Fischer ICK zu teuer; Einschaltdauer höchstens ca. 5 Min., Sterne ca. 2 W). Lage wie bisher seitlich (links)
am Bügel neben dem Kopf (Annahme, die Frage «eigener Bügel?» ist offen). Quelle: `v6_entwurf.py` Abschnitt «RUNDE 10»
(`KL_…`, `SH_…`), Bilder / Zahlen `python3 v6_lampe10.py bilder | zahlen`; Druckteile 08 (Schacht) und **19 (Deckel, neu)**.

| ![](lampe10/lampe10_1_Gesamtansicht.png) | 1 · Gesamtansicht mit Kopf, Bügel, Drehteller; Kippen ±70° |
|---|---|
| ![](lampe10/lampe10_2_Explosion_Klotz_von_oben.png) | 2 · Explosion: Klotz von oben einschieben, Montage |
| ![](lampe10/lampe10_3_Halter_Ansichten.png) | 3 · Halter: 5 Ansichten, 2 Schnitte, Masse |
| ![](lampe10/lampe10_4_Alu_Klotz_Masszeichnung.png) | 4 · Mass-Zeichnung Alu-Klotz (Tabelle: [`lampe10/Alu_Klotz_Masse.md`](lampe10/Alu_Klotz_Masse.md)) |
| ![](lampe10/lampe10_5_Alu_Klotz_3D.png) | 5 · Alu-Klotz 3D |

- **Alu-Klotz** 24 × 15 × 64 (B × T × H = Kopfhöhe), EN AW-6060/6082, ca. **61 g**; vorne Stern weiss (oben, z 49) und IR
  850 nm (unten, z 15), **Mitte–Mitte 34** (bisher 26,8); 2 × Ø3 durch für die Litzen (zwischen den Sternen), hinten 2 × M3
  6 tief. Sterne mit Wärmeleitkleber (Annahme, keine Bohrungen).
- **Schacht (08)** 34,9 tief × 31,4 breit × 66,6 hoch, mit **Deckel (19)** 69,1 (LED-Sockel 72,1). Tasche 15,4 × 24,4 (Spiel
  0,2), Wände hinten 4 / innen 3 / aussen 4, Boden 2. Klotz **von oben** einschieben; vorne eine Rinne (20,6 × 4,1) für die
  Sterne. **Linsenfassungen** Ø20,3 × 10 mit Schulter 1,6 / Öffnung Ø18 vor jeder LED (Carclo 10196 Ø20 × 10, Parameter
  `LINSE_D` / `LINSE_H`; IR-Linse optional) – Linsen vor dem Klotz von innen einlegen, der Stern hält sie (0,25 mm Luft).
  2 × M3 × 8 durch die Rückwand in den Klotz. Aussen ringsum gerundet: Seitenprofil R 8 (oben R 3, Deckel), Kanten R 2, Aussenseite R 5 (passt
  in die Kehle r 6 der linken Lasche).
- **Deckel (19):** Platte 2,5 mit Zapfen in die Tasche (drückt 0,1 mm auf den Klotz; bei Spiel Pad 0,5), Status-LED Ø5 +
  Diffusor v5.2 wie bisher ganz oben, Kanal für die LED-Beine in die Kabelrille, 3 × M2 × 8 selbstschneidend.
- **Drehgelenke wie Runde 9:** innen Nabe Ø30 auf dem **Rohr 10 × 1** (61800 in der Mittellasche, Klemmschraube M3 von oben,
  Rohr 6,5 mm in Nabe + Wand), aussen **Stift Ø5** durch die Aussenwand (kleben) im **685** der linken Lasche.
- **Kabel:** Litzen hinten aus dem Klotz in die **Kabelrille hinten** (5,5 × 2,2, Innenseite), auf Höhe der Achse durch die Rille
  innen **ins Rohr** und durch den Seitendeckel in den Kopf – wie bisher, nichts biegt beim Kippen. **Hinten unten** ein Loch
  Ø4 als Ablauf (Wasser) und möglicher Kabelauslass; ein Kabel aussen müsste um die Mittellasche und stösst beim Kippen
  (nicht empfohlen). → Frage an den Besitzer, siehe unten.
- **Bügel:** Lampenfach **37,9** statt 36,4 (Aussenwand 4 für den Stift), linke Lasche 1,5 mm weiter aussen, Bügel **121,9**
  statt 120,4 breit; Teile 04 / 05 neu erzeugt, sonst unverändert (Kasten innen 160 bleibt).
- **Lichtachsen:** die Sterne strahlen gerade nach vorne (bisher auf die Kamera in 4 m ausgerichtet, 0,6° / 0,03°): in 4 m
  ca. 60 mm neben der Bildmitte – vernachlässigbar.

**Gewicht und Kipp-Servo** (`v6_lampe10.py zahlen`, Gewichte der Druckteile aus dem Modell, 85 % Dichte wie bisher):

| | Runde 9 | **Runde 10** |
|---|---|---|
| Halter-Gruppe (Halter, Lampen / Klotz, Deckel, LED, Rohr, Stift, Schrauben) | ca. 66 g | **120 g** (Klotz 61, Schacht 39, Deckel 3, Sterne + Linsen 7, Rohr + Stift 7) |
| kippend gesamt | 149 g | **200 g** |
| Schwerpunkt (Klotz-Mitte x −7,0 ausgeglichen) | x −0,09 / z +0,14 mm | **x +0,08 / z +0,28 mm** |
| Haltemoment max (±70°) | 0,24 mNm | **0,57 mNm = 0,3 %** des MG90S (177 mNm bei 4,8 V) |
| Trägheit / Anfahren (524 rad/s², Annahme) | 65,6 kg·mm² / 34 mNm | **95,9 kg·mm² / 50 mNm = 28 %** |

→ Für den MG90S unkritisch: Halten fast null (ausgeglichen), nur das Anfahren braucht ca. 46 % mehr Moment als bisher. Der
Pan-Servo trägt ca. 50 g mehr (auf dem Kugelring, nicht gerechnet).

**Wärme** (`lampen_temperatur_r10`, Annahme 75 % der elektrischen Leistung als Wärme): Klotz 61 g = 56 J/K.

| | 5 Min. ohne Abgabe | 5 Min. mit grober Abgabe | Dauerbetrieb |
|---|---|---|---|
| ein Stern 2 W (1,5 W Wärme) | **+8 K** | +7,7 K | ca. +100 K (nicht erlaubt) |
| beide Sterne 2 × 2 W | **+16 K** | +15 K | ca. +200 K (nicht erlaubt) |

Bei 35 °C Umgebung bleibt der Klotz nach 5 Min. unter ca. 51 °C (Stern-Platine einige K darüber); abkühlen dauert lange
(Zeitkonstante ca. 1 h im Gehäuse) – nach 5 Min. Licht also eine längere Pause oder MoveEye begrenzt die Einschaltdauer
(Software). 25–35 g Alu würden für einen Stern auch reichen (Tasche hinten, siehe Masse-Tabelle).

**Prüfung Runde 10** (`check6.py`, Ergebnis in `Druckdateien_v6_Test/Pruefung_v6.txt`):

| Prüfung | Ergebnis |
|---|---|
| Kollision Pan ±90°, Neigung ±70°, 5°-Schritte (alle Teile, Halter mit Klotz, Linsen, Deckel, Stift) | **alles OK:** Halter ↔ Bügel links 2,0 mm (axial, gewollt 1 mm Spalt + Raster), Halter ↔ Drehteller 10,5, Halter ↔ Bügel rechts 25,4, Halter ↔ Klemme 28 (Soll 10), Halter ↔ Schlaufe 19,9 (Soll 9,5); Kopf ↔ Bügel rechts 1,8 / links 2,6 (wie Runde 9 im Raster ± 0,7); Bügel ↔ Klemme 17,7, Schlaufe 9,8 (Soll 9,5) |
| Wandstärke fein (04, 05, 08, 19) | 08: nur der Bund am Rohr (0,6 hoch, wie Runde 9) und kleine Kanten am Kabeldurchgang; Rückwand hinter der Rille 1,8; 19: nur der Zapfen (0,5 hoch, gewollt) |
| Überhänge | 08 auf der Vorderseite ohne Stützen, Rückwand = Brücke 24,4 über der Tasche (hängt sie durch: Stützen nur in der Tasche); 19 mit Stützen unter der Platte (Unterseite verdeckt) |
| Passungen | Linsenfassung Ø20,37 (Soll 20,3), Öffnung Ø18, Stift Ø5,13, Rohr Ø10,11, M3 Ø3,41, M2-Kernloch Ø1,6, LED Ø5,2, Diffusor Ø14,4 |
| Bauraum | 08: 66,6 × 36,5 × 34,9, 19: 34,9 × 31,4 × 6; 04 / 05 je 63 × 60,9 × 28 |

### Offene Punkte Runde 10

- **Kabelweg:** umgesetzt durchs Rohr (wie bisher). Wenn das Kabel wirklich **hinten unten aussen** hinaus soll: wohin danach?
  (Kopf und Halter kippen zusammen, aber dazwischen steht die Mittellasche.)
- Sterne kleben oder schrauben? (Lochbild der ILS-Sterne nicht gesichert, «2 mm» / «M3» widersprüchlich.)
- IR-Linse: auch vor der IR-LED eine Carclo 10196 (35°) oder ohne Linse 50°? Fassung ist vorne für beide da.
- Klotz leichter (Tasche hinten, −11 g) oder voll 61 g?
- Teile- und Einkaufsliste, Montage (`Druckdateien_v6_Test/`) nennen noch Becher + Fischer-Kühlkörper – nachziehen nach Freigabe.
- Einschaltdauer in MoveEye begrenzen (5 Min., dann Pause) – heute nicht im Programm geprüft.

## Runde 9 (01.12.2026): Bügel und Drehteller nach der Skizze des Besitzers

**Entscheid des Besitzers:** Skizze als Vorlage, ersetzt Variante C (Runde 8). Bilder: `/home/claude/helfer/gehaeuse_v6/buegel_neu/`
(nicht im Repository), Kopien unten.

| ![](buegel9/buegel9_3_auf_Drehteller.png) | Bügel auf dem neuen Drehteller, Masse |
|---|---|
| ![](buegel9/buegel9_4_Explosion.png) | Explosion: Teller, 8 × M3 von unten, Einsätze, Teil 1 + 2 |
| ![](buegel9/buegel9_6_mit_Kopf_Halter.png) | mit Kopf und Lampenhalter |

- **Bügel:** drei gleich hohe Laschen (5 dick, 28 tief, oben Halbkreis r 14 um die Kippachse): links aussen (Lager 685,
  Stift Ø5), Mitte (Lager 61800, Rohr 10 × 1), rechts aussen (Servo-Horn einarmig nach unten, innen eingelassen). Lampenfach
  36,4, Kopffach 69, **Gesamtbreite 120,4** (Halter ↔ linke Lasche 1,0 statt 1,5 mm Luft). Boden bündig mit den äusseren
  Laschen, aussen unten r 6 gerundet (U), innen Kehlen r 6, alle senkrechten Kanten 0,6 gebrochen; keine Stützen, kein Clip.
- **Pan-Achse in der Mitte des Bügels** (Kopf-Mitte 20,7 mm daneben). Die Kippachse liegt 5 mm höher (48 über dem Teller),
  damit der Boden 10 dick sein kann (Kopf / Halter drehen bis 2,6 / 3,0 mm darüber).
- **Trennstelle über der Pan-Achse**, Fase 0,8 als Schattenfuge: Teil 1 (05) = linke + mittlere Lasche + linke Bodenhälfte,
  Teil 2 (04) = rechte Lasche + rechte Hälfte. In der Fuge ein Loch Ø6,5 für die Mittelschraube des Pan-Servos.
- **Drehteller neu (03):** Mulde 1 mm, darin der Bügelboden; Schienen vorne / hinten bis zur Oberkante des Bodens, 30° auf den
  Teller auslaufend, Enden ebenfalls 30° (nirgends über den Teller hinaus). Je Teil 4 × M3 × 8 von unten (Köpfe versenkt) in
  Gewindeeinsätze im Boden; Kugelrille, Horn-Tasche und Hornschrauben wie bisher, alte Löcher und Taschen weg.
- Aussen am Boden (ab |y| 34 von der Pan-Achse) 45° hoch auf z 2,7: die Kabelschlaufe bleibt ≥ 9,5 mm frei.
- **Kasten innen 160** (R8: 175, R7: 186), aussen **165,5 × 137 × 94**: der Bügel schwenkt nur bis r 61; kürzer verhindert
  der Freiraum 30 mm hinter X1206 / Pi.
- Gewicht gedruckt (40 % Füllung, geschätzt): Teil 1 ca. 20 g, Teil 2 ca. 16 g, Teller ca. 17 g (voll: 28 / 21 / 24 g). Trägheit um die Pan-Achse etwa wie Runde 8 (Halter und Kopf liegen
  jetzt beidseits der Achse).
- **Festigkeit (grob, `festigkeit_r9`, Sturz 300 g wie Runde 6/7):** Boden aussen (Kragarm ab der Mulde) 2,2; Einsätze
  (Kippen an der Mulden-Kante) 11,8; Lager 2,6; Rohr 16,7; Nabe 5,0 (bleibt das schwächste Glied am Halter); Lasche bei Last
  quer 1,3, längs 1,9 (wie die 5-mm-Arme von v5).
- **Sicht / Licht:** weisser Kegel frei; Kamera sieht den Teller erst ab 60° nach unten (wie mit dem alten Teller);
  IR-Kegel (50°, Annahme) streift ab 45° nach unten Schiene und Boden (Runde 8: ab 55–60°); Wärmebild sieht ab 30° nach unten
  den Boden (wie bisher).

**Prüfung Runde 9** (`check6.py`, Kasten innen 160, `Druckdateien_v6_Test/Pruefung_v6.txt`):

| Prüfung | Ergebnis |
|---|---|
| Kollision Pan ±90°, Neigung ±70°, 5°-Schritte | alles OK: Halter ↔ Bügel links 2,0 mm, Kopf ↔ Bügel rechts 2,5, Kopf ↔ Bügel links 2,7, Kopf ↔ Teller 6,4; Klemme ≥ 18,4 (Soll 10), stehende Kabel ≥ 32, Schlaufe ≥ 9,9 (Soll 9,5) |
| Wandstärke fein | Bügel und Teller ohne dünne Wände; gemeldet nur Messstellen an der auslaufenden Schienenkante (Keil auf dem Teller) und am Rand der Kehlen; übrige Teile wie Runde 8 |
| Überhänge | 04 / 05 liegend auf der Rückseite ohne Stützen (Lager- und Einsatzlöcher mit Tropfen-Dach); 03 aufrecht, nur kurze Brücken (Horn-Tasche 6,4 breit, Senkungen, Kugelrille) |
| Passungen | 61800 Ø19,1 / 685 Ø11,1 / Einsätze Ø4,0 (je mit Dach), Teller M3 Ø3,4 + Senkung Ø6,5 × 3, Horn-Mittelloch Ø5,5 |
| Bauraum | Teil 04 / 05 je 63 × 60 × 28, Teller 83 × 68 × 15, Unterteil 165,5 × 149; alle Platten in 220 × 220 |


## Druckfassung Beta (Runde 8, ab Runde 9 mit dem neuen Bügel, 01.12.2026)

Auftrag «druckreif machen» mit der Gabel-Variante C. Quelle `../Quellcode/v6/v6_druck.py` (Teile, Druckrichtung, STL,
Platten, Bilder), Prüfung `../Quellcode/v6/check6.py` (Kollision, Wandstärke fein, Überhang, Passungen, Bauraum) ->
`../Druckdateien_v6_Test/Pruefung_v6.txt`. STL, Teile- und Einkaufsliste, Montage: `../Druckdateien_v6_Test/`.
Druckplatten (3MF) und Bilder nur im Beta-ZIP «MoveEye_Gehaeuse_v6_Beta.zip» (für die MoveEye-Werkstatt «Bauen», nicht im
Repository): 42 Dateien, 17'160'457 Bytes, SHA-256 `1f04f9414ec44f4b4acc63abd7f9180d569c2e2773bb956c69f378de43f6d990`
(Stand Runde 9). · **geh6-beta-4 (Runde 11, Stand 49fd9c8b):** 49 Dateien (dazu Teil 19, Bilder Runde 11, Ordner `Alu_Klotz/`),
17'492'631 Bytes, SHA-256 `ace93880e6002cc541c3f2d2063649a7a1d4a275f5cceb597b241d3c658bcff1` (Zweig `geh6-beta4-daten`, kommt mit MoveEye 4.44.0). · **geh6-beta-5 (Runde 12, Zweig `geh-v6-luefter`):** 55 Dateien (dazu
Teile 20 + 21, Platte D neu, Bilder Runde 12), 19'048'404 Bytes, SHA-256
`fe7b9205e97cb47d84ab2c585f075c19f9a76344ae35ca49bdf8803a7f648988` (Daten-Zweig `real-v6-luefter`, kommt mit dem nächsten MoveEye-Release).

Ergebnis `check6.py` (Kasten innen 175; Abstände über Punkte IM Material, Raster 1 mm, ca. ± 1 mm):

| Prüfung | Ergebnis |
|---|---|
| Kollision Pan ±90°, Neigung ±70°, 5°-Schritte | alles OK: Halter ↔ Teil 05 1,4 mm, Kopf ↔ Gabel 2,6, Kopf ↔ Teil 05 2,9; Klemme ≥ 13,9 (Soll 10), stehende Kabel ≥ 27, Schlaufe ≥ 9,8 (Soll 9,5) |
| Wandstärke fein (Sehnen) | neue Teile ≥ 1,6 bis auf: Fase-Stufen unter dem Dichtfalz (0,6 × 0,6, an der 2,5-mm-Wand), Bund am Lampenhalter (0,6 hoch, liegt am Lagerring), Senkungen der 2 Fuss-Schrauben von Arm 2 (wie Runde 2–7, Rand 0,7), Käfig 1,5–1,6 (Messschritt); Kopf, Seitendeckel, Drehteller wie v5 (0,9–1,5 an Domen / Kanten); TPU-Teile bewusst dünn |
| Überhänge / Inseln | Stützen nur: Deckel (innen unter der Platte), Lampenhalter (Becherbohrungen), Teil 05 (unter Arm 2 und Klotz, 1,6 mm); Unterteil: 2 Inseln < 2 mm² (Kamera-Dome / Fensterkante, druckt als Brücke) |
| Passungen | 61800 Ø19,1 / 685 Ø11,1 (Tropfen-Dach), Rohr Ø10,1, Stift Ø5,1 (kleben), Einsätze Ø4,0, M3 Ø3,4 – im Modell wie Soll |
| Bauraum | alle Teile ≤ 220 × 220 (grösstes Halter Wand / Baum 188,5 × 152, Unterteil 180,5 × 149); Platten A–G passen in 220 × 220 |

Gefunden und behoben beim Prüfen: Dichtfalz stand 0,8 mm frei vor der Wand (nur an den Domen gehalten) -> an der Wand,
1,8 dick, Fase darunter; Dome der Weitwinkel-Kamera schwebten 1,8 mm vor der Wand -> von der Wand bis an die Platine;
Kabelkanal in der Nabe des Halters (Wand 0,75) und unter dem LED-Sockel (Dach 1,0 / Boden 1,0) neu gelegt; Mutterfallen im
Klotz (Wand 0,3) -> Lasche breiter, Schrauben verschoben; Senkungen der Kammklemme (Boden 1,2) -> Linsenkopf, Boden 1,8;
LED-Sockel füllte die weisse Becherbohrung (seit Runde 2) -> frei.

**Beim Release (Gehäuse 6.0.0, erst nach Freigabe des Besitzers) in `bau.json` nachziehen** (jetzt bewusst nicht geändert):
`"version": "6.0.0"`; Teile 01–08, 10–18 aus `v6_druck.TEILE` (Name, Datei, Material, Füllung, Stützen, Anzahl) statt der
v5.3-Teile; Druckplatten A–G; Stückliste / Einkauf aus `Teile_und_Einkauf_v6.md` (ILS-Lampen RS 773-4716 / 188-0400,
Carclo 10196, Fischer ICK LED R 23,5 × 14 G, 61800-2RS, 685-2RS, Rohr 10 × 1, Stift Ø5 × 18, Einsätze, Schrauben, Moosgummi,
Spiralband, TPU-Dichtung); Montage aus `Montage_v6.md`; Masse aussen 165,5 × 137 × 94 mm (ohne Kopf); Varianten (Halter
Wand / Baum); Simulator-Modelle mit `werkzeuge/gehaeuse_bauen.py --sim`; danach `werkzeuge/bau_pruefen.py --festhalten`.
Die Druckdateien wandern dann von `Druckdateien_v6_Test/` nach `Druckdateien/v6/` (Namen ohne «Test»).

## Runde 8 (01.12.2026): Doppelwand-Gabel C eingebaut

**Entscheid des Besitzers (01.12.2026): Variante C** – Arm 2 (61800) und Aussenwand (685, Stift Ø5) als **ein** Teil (05),
dazu die Gabel (04). Die Stütze von hinten (Runde 7, Teil 09) entfällt.

| ![](gabel/gabel_C_Runde8.png) | C wie gebaut (Runde 8) |
|---|---|

- **Steifer nach unten** (Auftrag): Steg hinten unter dem Halter aus drei Blöcken (x -30 … -16, Oberkante 13 / 10,5 / 8,5 –
  dort dreht der Halter erst ab z 14,5 / 12 / 10; vorne bis z 7), Unterkante z 2,7, dazu ein Klotz hinter Arm 2
  (y -44 … -35, bis z 12) mit 2 × M3 auf einer breiteren Lasche der Gabel (Muttern oben im Klotz, Wände ≥ 1,7). Grob (10 N am
  äusseren Lager): seitlich 0,40 mm, nach unten **0,19 mm** (Konzept C: 0,52 / 0,76; heute R7: 0,40 / 0,13). Nichts verdeckt
  Kamera oder Lichtkegel zusätzlich.
- **Schlaufe:** Teil 05 und die Lasche liegen ausserhalb r 50 erst ab z 2,7 über dem Drehteller (Konzept: z 0, nur 6,8 mm
  zur Schlaufe) -> wieder ≥ 9,5 mm frei.
- **Lichtkegel:** Steg erst ab x -16 (hinten), Aussenwand vorne bei x 0 abgeschrägt: Teil 05 liegt nicht im IR-Kegel
  (50°, ILS); den Gabelboden (unverändert v5) streift der IR-Kegel ab ca. 55–60° nach unten wie heute; weisser Kegel
  (35°, Carclo) und Kamera frei über ±70°. Wärmebild sieht ab 30° nach unten den Gabelboden (wie heute).
- **Kasten so kurz wie möglich:** Ecken von Teil 05 ausserhalb r 82 um die Pan-Achse abgeschnitten, Rippe aussen 3 mm ->
  Schwenkradius 82 (R7: 91). Kasten innen **175** (R7: 186), aussen **180,5 × 137 × 94**. Kürzer geht nicht: bei 174 kommt
  die Schlaufe auf dem Weg zur Klemme der Aussenwand auf 9,3 mm nahe (Soll ≥ 9,5); die Klemme selbst hätte noch Luft
  (13,9 mm).
- **Montage:** Teil 05 ohne Zapfen in einer Nut (Nut der Gabel gefüllt) – es wird mit dem Halter auf dem Rohr in +y
  aufgeschoben, dann 2 × M3 im Fuss (wie v5) und 2 × M3 × 12 durch Lasche und Klotz. Stift Ø5 × 18 von aussen durch das 685 in
  die Aussenplatte des Halters (Bohrung Ø5,1, kleben). Beide Lager im selben Teil: fluchten ohne Ausrichten.
- Gewicht Teil 05 + Gabel ca. 34 g gedruckt (+ 7 g Lager, Stift, Schrauben), Trägheit um die Pan-Achse ca. 77 g·cm² (R7: 89).

## Gabel-Konzepte: Gabel + Stütze als ein Bügel (01.12.2026, Besitzer hat C gewählt)

Wunsch des Besitzers: Die Gabel ab dem Drehteller zusammen mit der Stütze des Lampenhalters neu denken. Nur Konzept-Bilder
und grobe Zahlen, keine Druckdateien. Quelle: [`../Quellcode/v6/gabel_konzepte.py`](../Quellcode/v6/gabel_konzepte.py)
(`zahlen`, `klemme`, `bilder <ordner>`; ändert `v6_entwurf.py` nicht).

| Bild | Inhalt |
|---|---|
| ![](gabel/gabel_0_Vergleich_vorne.png) | Alle vier von vorne (Kopf waagrecht) |
| ![](gabel/gabel_R7.png) | Heute (Runde 7): Gabel v5 + Arm 2 (61800) + Stütze von hinten (685 + Stift Ø5) |
| ![](gabel/gabel_A.png) | **A · U-Gabel aus einem Stück**: Arm 1 (Servo) + gleich geformter Aussenarm mit 61800, Rohr durchgehend |
| ![](gabel/gabel_B.png) | **B · O-Bügel**: wie A, oben über dem Kopf geschlossen |
| ![](gabel/gabel_C.png) | **C · Doppelwand**: Arm 2 + dreieckige Aussenwand (685) als ein Teil, Steg unten, Rippe aussen |

| | heute R7 | A U-Gabel | B O-Bügel | C Doppelwand |
|---|---|---|---|---|
| Teile Bügel | Gabel + Arm 2 + Stütze (3) | **1** | 1 | Gabel + Arm 2/Wand (2) |
| Lager / Stift | 61800 + 685 + Stift Ø5 | **61800** (Rohr 10 × 1 länger, ca. 52 mm) | 61800 | 61800 + 685 + Stift |
| Schwenkradius → Kasten innen | r 91 → 186 | r 87 → ca. 182 | r 87 → ca. 182 | r 86 → ca. 182* |
| Gewicht gedruckt (+ Lager, Schrauben) | 37 g (+7) | **28 g (+3)** | 48 g (+3) | 33 g (+7) |
| Trägheit um die Pan-Achse | 89 g·cm² | 78 | 129 | **70** |
| Steifigkeit, 10 N am äusseren Lager (seitlich / unten) | 0,40 / 0,13 mm | 0,49 / 0,42 | **0,38 / 0,41** | 0,52 / 0,76 |
| Kleinster Abstand Kopf / Halter (±70°) | 1,3 / 1,0 mm | 1,7 / 2,0 | 1,7 / 2,0 | 1,3 / 1,0 |
| Klemme / stehende Kabel (Kasten 186) | 13,8 / 28,8 mm | 14,1 / 32,7 | 14,1 / 32,7 | 14,8 / 32,8 |
| Schlaufe ↔ Bügel | 9,9 mm | 6,8 (Boden unter dem Halter) | 6,8 | 6,8 |
| Sichtfeld / Lichtkegel | frei (Wärmebild sieht ab 30° nach unten den Gabelboden, wie heute) | wie heute + IR-Kegel streift ab 60° nach unten den Boden | **Kamera und weisse Lampe ab 60° nach oben im Holm** | wie A |
| Druck | 3 Teile ohne Stützen | 1 Teil liegend, ohne Stützen (Lageraugen senkrecht) | 1 Teil, ca. 100 mm hoch; Holm als Brücke 120 mm (oder geteilt und verschraubt) | 2 Teile ohne Stützen |

\* Den Kasten kürzen begrenzt die Kammklemme (Abstand heute 13,8 mm, Soll ≥ 10): bei allen drei Varianten höchstens ca. 4 mm.

**Empfehlung: A (U-Gabel aus einem Stück).** Ein Teil statt drei, Arm 2 / Stütze / 685 / Stift entfallen (ca. CHF 8
weniger, 2 Montageschritte weniger), leichter, ruhiges symmetrisches Aussehen; das Rohr liegt jetzt zwischen Seitendeckel und
Aussenlager (an beiden Enden gehalten) statt frei auszukragen, die Nabe bleibt die Sollbruchstelle. Seitlich etwa so steif wie
heute, nach unten etwas weicher (0,42 statt 0,13 mm bei 10 N, für 150 g Last unkritisch). B nur, wenn Robustheit wichtiger ist
als der Blick nach oben (der Holm steht ab 60° oben im Bild und im weissen Licht). C behält das heutige Zwei-Lager-Prinzip,
bringt aber kaum Vorteile gegenüber A und ist nach unten am weichsten.

Was bei A noch zu klären ist (nach der Wahl): Schlaufe ↔ Boden nur 6,8 mm (heute 9,9; der Boden muss unter dem Halter durch,
dort dreht der Halter bis z 7) – Abhilfe falls nötig: Drehteller 3 mm höher oder die Schlaufe weiter aussen; Montage-Reihenfolge
(Halter einsetzen, dann das Rohr von aussen durch das Lager und die Nabe in den Seitendeckel, Madenschraube statt Kleber);
IR-Kegel: Boden vorne noch etwas abschrägen. **Steifigkeit, Wärmebild-Sichtfeld und Lichtkegel sind grob gerechnet**
(ebenes Stabmodell, PETG E = 2000 N/mm², Kegel ±15° ANNAHME, Wärmebild 90 × 67° ANNAHME, Lage unter der Kamera grob).

**Gewählt: C** (Besitzer 01.12.2026) – eingebaut in Runde 8 (oben), mit steiferem Steg und kürzerem Kasten.

## Runde 7 (01.12.2026)

| Bild | Inhalt |
|---|---|
| ![](runde7/r7_1_Deckel_oben_Schwenkbereich.png) | 1 · Deckel von oben: Schwenk- und Kippbereich mit Stütze (+ 10 mm), Kammklemme, Schlaufe |
| ![](runde7/r7_2_schraeg_hinten.png) | 2 · schräg hinten |
| ![](runde7/r7_3_Gesamtansicht.png) | 3 · Gesamtansicht |
| ![](runde7/r7_4_Lampenhalter_Kuehlkoerper.png) | 4 · Lampenhalter mit Aussenplatte, Kühlkörpern, Schwerpunkt |
| ![](runde7/r7_5_Stuetze_Schnitt.png) | 5 · Stütze: Schnitt durch die Kippachse und Ansicht von hinten aussen |
| ![](runde7/r7_6_Festigkeit.png) | 6 · Sicherheiten mit Stütze (Eigengewicht, 5 g, Sturz; Stütze steif / federnd) |

Entscheide des Besitzers: Edelstahlrohr 10 × 1 mit 61800-2RS (Frage 28) und **Stütze vom Gabelboden zum Halter bauen,
ca. 10 mm Mehrbreite ok** (Frage 29).

### Stütze (eingebaut)

- **Halter:** neue **Aussenplatte** (3 mm, verbindet beide Becher aussen, Steg zwischen den Bechern ausserhalb der Bohrungen)
  mit Nabe Ø 14 und **Stahlstift Ø 5** (eingepresst) genau auf der Kippachse.
- **Stütze** (PETG, ca. 11 g, dreht nur beim Schwenken mit): Anschluss **hinten an Arm 2 / Gabelboden** (in der Ebene von
  Arm 2, 2 × M3), **Balken 12 × 12** quer hinter / unter dem Halter (vordere obere Ecke 41 mm von der Kippachse – der Halter
  mit Kühlkörpern dreht bis r 39), **Wange 4 × 16** schräg hoch zum **Lagerauge** mit **Kugellager 685-2RS (5 × 11 × 5)**.
- Der Halter liegt damit **zwischen zwei Lagern**: innen Rohr 10 × 1 in 61800 (y −37), aussen Stift Ø 5 in 685 (y −78,4).
- **Kollisionen** (Oberflächenpunkte, Neigung ±70°): Halter ↔ Stütze ≥ 1,5 mm (axial am Lagerauge, gewollt), Kopf ↔ Stütze
  ≥ 3 mm. Lichtkegel (±25°, Neigung 0 / ±40°) und Sichtfeld beider Kameras (0 / −40 / +30 / −70°): **nichts verdeckt** durch
  die Stütze (bei 40° nach unten trifft wie bisher ca. 30 % des IR-Kegels den eigenen Deckel).

### Folgen für die Grundform (nachgerechnet)

- Die Stütze ist das äusserste Teil beim Schwenken: **r 89 mm** um die Pan-Achse (Runde 6: 75). Die Kammklemme braucht
  r ≥ 99 -> **innen 186 statt 171 mm lang**, Klemme weiter hinten mittig (x 140–184).
- Abstände (Pan ±90° / 10°, Neigung ±60° und ±70°):

  | | Kopf | Halter | Gabel / Arm 2 | **Stütze** | Drehteller |
  |---|---|---|---|---|---|
  | Kammklemme | 67 mm | 36 mm | 51 mm | **13,2 mm** | 66 mm |
  | stehende Kabel | 80 mm | 46 mm | 70 mm | **28,8 mm** | 85 mm |
  | Schlaufe (Bündel Ø7, **220 mm**) | 29 mm | 14 mm | **9,7 mm** | 10,8 mm | 18 mm |

- **Überstand beim Schwenken:** die Stütze ragt bei Pan ±90° **vorne ca. 47 mm** (bisher 33 mm durch den Halter) und in
  Grundstellung **rechts ca. 12 mm** (bisher 7 mm) über den Kasten – das sind die ca. 10 mm Mehrbreite.
- **Alternative (nicht gebaut, vom Besitzer verworfen):** Stütze als Bügel **über** den Halter (vom oberen Ende von Arm 2): reicht nur bis r ca. 83,
  Kasten wäre ca. 178 statt 186 lang, das Gerät aber ca. 18 mm höher (Bügel über dem Kippbereich des Halters).

### Masse Runde 7

| | Runde 6 | **Runde 7** |
|---|---|---|
| Grundfläche aussen | 176,5 × 137 | **191,5 × 137** |
| Höhe Unterteil + Deckel / höchster Punkt | 94 / 185 | 94 / 185 |
| Überstand vorne / rechts (Pan ±90° / Grundstellung) | 33 / 7 | **47 / 12** |
| Kabelschlaufe | 205 mm | 220 mm |
| kippend (Kopf + Halter + Lampen + Kühlkörper + Rohr + Stift) | 147 g | **152 g** |
| Schwerpunkt / Haltemoment Kipp-Servo | x −0,1 / z −0,03 mm; 0,15 mNm | **x −0,03 / z −0,08 mm; 0,12 mNm** (±30 % Gewichtsfehler: ≤ 2,3 mNm) |
| zusätzlich beim Schwenken (Pan-Servo) | – | Stütze ca. 11 g + Lager 685 ca. 1 g auf r 40–89 (nicht gerechnet) |

### Festigkeit Sturzfall neu (grob, `python3 v6_entwurf.py festigkeit`)

Halter + Aussenplatte + Lampen + Kühlkörper + LED = 66 g, Schwerpunkt 20,2 mm neben dem inneren Lager, Lagerabstand 41,4 mm ->
**49 %** der Last gehen in die Stütze. Zwei Fälle: «Stütze steif» (Halter starr zwischen den Lagern, Rohr trägt nur Querkraft)
und vorsichtig «Stütze federt» (nur die halbe Entlastung).

| Sturz ~300 g (ANNAHME) | Runde 6 (ohne Stütze) | Runde 7, Stütze steif | Runde 7, Stütze federt |
|---|---|---|---|
| Rohr Edelstahl 10 × 1 | 3,1 | **15,9** | **5,6** |
| Nabe (PETG) | 0,9 | 4,7 | 1,7 |
| Lager innen 61800 (Kraft) | ca. 0,7 (880 N) | 2,5 (233 N) | 1,1 (527 N) |
| Stift Ø 5 / Lager aussen 685 | – | 3,5 / 3,0 | 7,1 / 5,9 |
| Wange / Balken der Stütze (PETG) | – | 2,0 / 3,1 | 3,9 / 6,3 |

Eigengewicht und 5 g: alles Sicherheit > 60. **Ehrlich:** die schwächste Stelle beim harten Sturz ist jetzt die gedruckte
**Wange der Stütze** (2,0, wenn sie steif trägt) bzw. das **innere Lager** (1,1, wenn die Stütze federt) – das Rohr ist in
beiden Fällen weit weg von der Grenze.

### Was in Runde 7 nur grob ist (ehrlich)

- Stütze und Aussenplatte nur als Blöcke (keine Rundungen, Schrauben, Gewindeeinsätze, Druckrichtung); Anschluss an Arm 2 /
  Gabelboden nur angedeutet (2 × M3). Koaxialität der zwei Lager (Toleranzen) nicht betrachtet – beim Bau Stift mit etwas
  Spiel / Ausrichten beim Verschrauben.
- Lastverteilung zwischen den Lagern als Grenzfälle (steif / halb); echte Steifigkeit des gedruckten Bügels unbekannt.
- Sturz 300 g geschätzt, PETG 40 MPa angenommen, Lager-Tragzahlen Richtwerte; Pan-Servo mit der zusätzlichen Masse aussen
  nicht gerechnet.

### Offene Fragen (Stand Runde 7)

Erledigt: 28 (Edelstahlrohr + 61800), 29 (Stütze gebaut). Neu:

30. ~~Kasten 191,5 lang oder Bügel-Variante?~~ → **entschieden (Besitzer, 01.12.2026): Kasten 191,5 mm bleibt, keine
    Bügel-Variante.**
31. ~~Überstand beim Schwenken vorne ca. 47 mm – ok?~~ → **entschieden (Besitzer, 01.12.2026): ok.**

## Runde 6 (01.12.2026)

| Bild | Inhalt |
|---|---|
| ![](runde6/r6_1_Schnitt_Kippachse.png) | 1 · Schnitt durch die Kippachse: Rohr, Lager, Lagerauge, Nabe, Hebel und Last |
| ![](runde6/r6_2_Festigkeit_Tabelle.png) | 2 · Lastfälle und Sicherheiten (Rohr, Nabe, Lager) |
| ![](runde6/r6_3_Halter_Arm2.png) | 3 · Halter an Arm 2 |

Entscheide des Besitzers: Überstand des Halters 33 mm vorne ist ok (Frage 27 erledigt); Kühlkörper Fischer ICK LED R 23,5 × 14 G
entschieden (Frage 26). Sorge: Halter nicht stabil genug, Rohr 8 × 1 im Lager 688 bricht.

### Rechnung (grob, `python3 v6_entwurf.py festigkeit`)

- Last: Halter (gedruckt ca. 39 g) + 2 Lampen + 2 Kühlkörper + LED = **62 g**, Schwerpunkt **19,5 mm** neben der Lagermitte
  (Hebel a). Rohr im Seitendeckel eingeklebt (7,7 mm neben dem Lager), Nabe klemmt das Rohr auf **7 mm** Länge.
- Biegemoment am Lager M = F · a; Spannung σ = M / W; Nabe (gedruckt): Lochleibung p = 6 M / (d · L²); Lagerkraft
  R ≈ F + 1,5 M / 7,7 mm.
- Werkstoffe (Rp0,2, Richtwerte): Alu 6060-T6 150, 6063-T6 170, Stahl E235 235, Edelstahl 1.4301 190 MPa;
  gedruckt PETG 40, ASA 35 MPa (Lochleibung, ANNAHME; quer zu den Schichten weniger).

| Lastfall | M am Lager | Rohr Alu 8 × 1 (Runde 5) | Stahl 8 × 1,5 | **Edelstahl 10 × 1 (Runde 6)** | Nabe PETG / ASA (Runde 6) | Lagerkraft |
|---|---|---|---|---|---|---|
| Eigengewicht 1 g | 12 Nmm | Sicherheit 430–490 | 680–840 | 920–1140 | 274 / 240 | 3 N |
| Stoss 5 g (Transport, Anstossen) | 60 Nmm | 87–98 | 136–168 | 185–229 | 55 / 48 | 15 N |
| Windböe 30 m/s (108 km/h), Fläche 13,5 cm² | 17 Nmm | 300–340 | 470–590 | 645–800 | 191 / 167 | 4 N |
| **Sturz Tischhöhe, ca. 300 g (ANNAHME)** | 3,6 Nm | **1,4–1,6** | 2,3–2,8 | **3,1–3,8** | **0,9 / 0,8** | **880 N** |

- **Ehrlich:** Eigengewicht, Stösse beim Transport und Wind sind auch für das Alu-Rohr 8 × 1 **unkritisch** (Sicherheit
  > 80). Kritisch ist nur ein **harter Sturz** (Annahme 300 g, je nach Boden 150–500 g): dann wäre das Alu-Rohr an der Grenze
  (Sicherheit 1,4–1,6, bei 500 g ca. 1), die **gedruckte Nabe gibt nach** (Sicherheit unter 1) und das **Lager** wird über
  seine statische Tragzahl (ca. 570–590 N) belastet und kann Dellen bekommen.
- Fällt das Gerät **direkt auf den Halter**, sind die Kräfte viel grösser – dann bricht der Halter (das ist so gewollt, siehe
  Sollbruchstelle).

### Verbesserungen (Vorschläge) und was eingebaut ist

1. **Eingebaut und entschieden (Besitzer, 01.12.2026): Edelstahlrohr 10 × 1 (1.4301) + Kugellager 61800-2RS / 6800-2RS (10 × 19 × 5)**, Lagerauge in Arm 2 Ø 28
   (Wand 4,5 statt 2,5 mm), Dom im Seitendeckel Ø 16, Bund Ø 13. Rohr bei Sturz Sicherheit **3,1–3,8** statt 1,4–1,6;
   **Kabel-Durchlass Ø 8 statt 6** (mehr Platz für Lampen- und LED-Litzen). Gewicht Rohr ca. 4,9 g statt 1,4 g, liegt auf der
   Kippachse: **Schwerpunkt und Moment am Kipp-Servo unverändert** (nachgerechnet: x −0,1 / z −0,03 mm, 0,15 mNm, 147 g).
   Abstand Halter / Kopf zu Arm 2 und Gabel über ±70° unverändert (Nabe ↔ Arm 2 axial 1 mm).
2. **Eingebaut (Prinzip): Bruchstelle bewusst in der gedruckten Nabe.** Die Nabe gibt bei ca. 3,3 Nm nach; das Rohr hat dann
   noch Sicherheit 3,4 (Edelstahl) – es verbiegt nicht, nur der Halter muss neu gedruckt werden. Das Lager trägt dabei ca.
   640 N (knapp über der statischen Tragzahl) – Austauschteil.
3. **Nicht eingebaut, Optionen:**
   - **Zweites Lager / längere Lagerbasis:** bringt hier wenig – das Rohr ist schon im Seitendeckel eingespannt; zwei Lager
     dicht nebeneinander in Arm 2 erhöhen die Lagerkräfte sogar (kurzer Abstand). Nur sinnvoll, wenn der Halter dafür nicht
     weiter nach aussen muss.
   - **Stütze / Brücke zur Gabel:** ein zweites Lager aussen am Halter auf einem Bügel vom Gabelboden – der Halter läge dann
     zwischen zwei Lagern (Rohr fast ohne Biegung). Kostet ca. 10 mm Breite, einen Bügel, der mitschwenkt, und Platz für die
     Kühlkörper beim Kippen – nur wenn Stürze häufig sind.
   - **Halter näher an den Arm:** geht nicht mehr – zwischen Nabe und Arm 2 ist nur 1 mm, die Becher liegen schon direkt an der
     Platte.
   - **Für den Transport:** die Transportsicherung (Neigen sperren) entlastet Rohr und Lager bei Stössen – wie bei v5.4 eine
     neue Haube für v6.

### Was in Runde 6 nur grob ist (ehrlich)

- Balkenrechnung mit Punktlast im Schwerpunkt, Einspannung im Seitendeckel als fest angenommen (die Klebung selbst ist nicht
  gerechnet), keine Kerbwirkung (Klemmschraube, Kanten), keine Dauerfestigkeit.
- Sturz-Beschleunigung 300 g ist eine Schätzung (hängt stark vom Boden ab); Festigkeit gedruckter Teile stark von Druck und
  Schichtrichtung abhängig (ANNAHME 35–40 MPa). Lager-Tragzahlen sind Richtwerte (SKF-Katalog, ähnliche Lager).
- Gewicht des gedruckten Halters aus dem Modell (85 % Füllung), Wind mit Cw 1,2 auf die Fläche von vorne.

### Offene Fragen (Stand Runde 6)

Erledigt: 26 (Kühlkörper), 27 (Überstand 33 mm ok). Neu:

28. ~~Edelstahlrohr 10 × 1 + Lager 61800 – ok?~~ → **entschieden (Besitzer, 01.12.2026): Edelstahlrohr 10 × 1 (1.4301) mit
    Kugellager 61800-2RS (10 × 19 × 5).** Rohr ablängen und entgraten, innen glatt für die Kabel.
29. ~~Stütze vom Gabelboden?~~ → **entschieden (Besitzer): bauen** – eingebaut in Runde 7.

## Runde 5 (01.12.2026)

| Bild | Inhalt |
|---|---|
| ![](runde5/r5_1_Deckel_oben_Schwenkbereich.png) | 1 · Deckel von oben: Schwenk- und Kippbereich (+ 10 mm), Kammklemme hinten mittig, Schlaufe bei Pan −90 … +90° |
| ![](runde5/r5_2_schraeg_hinten.png) | 2 · schräg hinten: Klemme mittig, Schlaufe, Bohrfläche |
| ![](runde5/r5_3_Gesamtansicht.png) | 3 · Gesamtansicht |
| ![](runde5/r5_4_Lampenhalter_Kuehlkoerper.png) | 4 · Lampenhalter mit Kühlkörpern, Temperatur, Schwerpunkt |

### 1 · Kammklemme auf der Mittellinie (Korrektur des Besitzers: NICHT durch die Pan-Achse)

- Eine hohle Pan-Achse wird **nicht** gebaut (zuerst so verstanden, dann vom Besitzer korrigiert; dazu nichts modelliert).
- **Klemme hinten mittig** auf der Mittellinie (y 66), Öffnung 26 × 44 (26 in Längsrichtung), Platte x 125,5–169,5 innen.
- **Pan-Achse auch auf der Mittellinie** (y 66) und so weit vorne wie sinnvoll (x 40; der Kugelring braucht r 33 + Rand,
  der Pan-Servo hängt dann über den Pi-Buchsen – deshalb bleibt die Höhe 94). Gerechnet: Klemme ≥ 10 mm ausserhalb des
  Bereichs von Kopf + Halter (+ Kühlkörper) bei Pan ±90°, Neigung ±70° -> **innen 171 mm** lang.

| Pan-Achse x (innen) | 36 | **40** | 46 | 66 (Mitte) |
|---|---|---|---|---|
| nötige Länge innen | 167 | **171** | 177 | 197 |

  Mit der Öffnung quer (44 in Längsrichtung) wären es 18 mm mehr. x 36 spart noch 4 mm, aber der Kugelring käme bis 3 mm an
  den Deckelrand – nicht gewählt.
- **Überstand:** der Halter ragt bei vollem Schwenk vorne ca. 33 mm und seitlich ca. 7 mm (links und rechts gleich) über den
  Kasten (Runde 4: vorne 28, rechts 19).
- **Kabel:** die Kabel laufen aus der Klemme unter dem Deckel (z 80–90) nach vorne, **über** dem freien Raum (z 38–78,
  hinten links hinter dem X1206), und erst davor nach unten.
- **Schlaufe:** Haken hinten am Drehteller (r 44, zeigt in Grundstellung zur Klemme), um den Drehteller auf r 58, dann zur
  Klemme. **Länge 205 mm** (längster Weg 182 mm + 10 %; kürzester 86 mm, der Rest als flacher Bogen auf dem Deckel).
- **Abstände** (Oberflächenpunkte, Pan ±90° / 10°, Neigung ±60° / 10°; mit ±70° gleich):

  | | Kopf | Lampenhalter + Kühlkörper | Gabel / Arm 2 | Drehteller |
  |---|---|---|---|---|
  | Kammklemme | 54 mm | **23,7 mm** | 36 mm | 51 mm |
  | stehende Kabel | 66 mm | 34 mm | 55 mm | 71 mm |
  | Schlaufe (Bündel Ø7) | 29 mm | 14 mm | **9,7 mm** | 18 mm |

### Masse Runde 5

| | Runde 3 | Runde 4 | **Runde 5** |
|---|---|---|---|
| Grundfläche aussen | 137,5 × 137 | 182,5 × 137 | **176,5 × 137** (1,29) |
| Höhe Unterteil + Deckel | 88 | 94 | **94** |
| Pan-Achse innen (x / y) | 66 / 66 | 46 / 77 | **40 / 66 (Mittellinie)** |
| Klemme | – | hinten links | **hinten mittig** |
| Kippachse / höchster Punkt | 145 / 179 | 151 / 185 | 151 / 185 |
| freier Raum hinten | links über dem X1206 | rechts hinter dem X1206 | **links hinter dem X1206** |

### 2 · Kühlkörper für die Scheinwerfer

- Wärme je Lampe ca. **0,79 W** (1,05 W bei 350 mA, davon ANNAHME 75 % Wärme).
- **Nur Alu-Scheibe Ø20 × 2:** Fläche gegen Luft ca. 4,4 cm² -> ca. 207 K/W -> rund **200 °C** bei 35 °C Luft (der Becher
  leitet kaum). **Reicht nicht.**
- **Entschieden (Besitzer, 01.12.2026):** **Fischer Elektronik ICK LED R 23,5 × 14 G**, Ø 23,5 × 14 mm, schwarz eloxiert, **19,16 K/W**, mit
  Wärmeleitfolie zu kleben oder zu schrauben ([RS 722-6785](https://ie.rs-online.com/web/p/heatsinks/7226785), ca. € 25 pro
  Stück, an Lager). Mit 50 % Zuschlag (halb verdeckt, waagrecht) + Pad + Stern ca. 30 K/W -> **ca. 58 °C** bei 35 °C Luft
  (Nennwert 51 °C). Passt für PETG / ASA; mehr als 350 mA nur mit Messung. Günstigere 20-mm-Kühlkörper gibt es bei
  Bastlerhändlern, aber ohne Kennwert – dann messen.
- **Einbau:** direkt hinter der Alu-Scheibe (0,5 mm Pad), hinten aus dem Becher heraus, Rippen frei in der Luft; Becher hinten
  offen. Der Halter wird hinten um 14,5 mm länger (Platte, Kabelkanal).
- **Gewicht** je Kühlkörper ANNAHME 6 g (Fischer nennt keins). Damit kippend **143,5 g** (Runde 3: 117 g).
- **Neu ausgeglichen:** Becher 14,6 mm weiter vorne (Mitte x +3,4 statt −11,2), weil die schweren Kühlkörper hinten den
  Kopf schon ausgleichen. Schwerpunkt x −0,1 / z −0,03 mm, **Haltemoment ≈ 0,15 mNm** (bei ±30 % Fehler in den Gewichten
  ≤ 2,3 mNm = 1,3 % des MG90S), Trägheit 66 kg·mm² (Runde 3: 58).
- Licht frei (Strahlen ±25°, Neigung 0 / −40°): nichts verdeckt. Bei 40° nach unten trifft ein Teil des IR-Kegels (ca. 30 %)
  den eigenen Deckel – wie bei den Kameras.

### Was in Runde 5 nur grob ist (ehrlich)

- Wärme: Anteil Licht / Wärme, Zuschlag 50 % für den Einbau, Wärmeleitung im Becher vernachlässigt; Dauerbetrieb gerechnet.
  Gewicht der Kühlkörper geschätzt. Kühlkörper nur als Dummy (Rippen vereinfacht), Befestigung nicht konstruiert.
- Kabelweg im Halter bis zur Achse weiter nur skizziert (jetzt hinter den Kühlkörpern).
- Bereich der bewegten Teile und Abstände wie Runde 4 abgetastet; Schlaufe vereinfacht (9,7 mm zur Gabel knapp an 10).
- Die Kabel unter dem Deckel liegen über dem freien Raum (2 mm über dessen Oberkante) – beim Bohren oben bleiben.

### Offene Fragen (Stand Runde 5)

Erledigt: 23 (Länge -> 176,5 mm, Klemme mittig), 24 (Pan-Achse auf der Mittellinie). Neu:

26. ~~Kühlkörper Fischer oder günstiger?~~ → **entschieden (Besitzer, 01.12.2026): Fischer Elektronik ICK LED R 23,5 × 14 G**
    ([RS 722-6785](https://ie.rs-online.com/web/p/heatsinks/7226785)), je einer hinter dem weissen und dem IR-Scheinwerfer.
27. ~~Halter ragt bei vollem Schwenk vorne 33 mm über den Kasten – ok?~~ → **ok (Besitzer, Runde 6)**

## Runde 4 (01.12.2026)

| Bild | Inhalt |
|---|---|
| ![](runde4/r4_1_Deckel_oben_Schwenkbereich.png) | 1 · Deckel von oben: Schwenk- und Kippbereich (rot, + 10 mm gepunktet), Kammklemme, Kabelschlaufe bei Pan −90 … +90° |
| ![](runde4/r4_2_schraeg_hinten.png) | 2 · schräg hinten: Klemme, Schlaufe, Bohrfläche (jetzt rechts) |
| ![](runde4/r4_3_Gesamtansicht.png) | 3 · Gesamtansicht |

**Entscheide des Besitzers:** Form quadratisch / hoch aus Runde 3 (die flache Variante bleibt nur als Notiz in Runde 3);
Kammklemme B weg vom Kopf nach hinten, ≥ 10 mm Luft auch mit stehenden Kabeln; rechteckig erlaubt, nur so lang wie
nötig; Höhe mit Reserve für X1206 + Akkus.

### Warum länger (rechteckig)

- Der **Lampenhalter** steht seitlich am Kopf. Bei Pan ±90° (Standard `pan_limit` 90) zeigt er am Anschlag **nach hinten**
  bzw. **nach vorne** und reicht dort bis **r 76 mm** um die Pan-Achse (bis 55 mm über dem Deckel). Die Klemme mit den
  stehenden Kabeln braucht r ≥ 86 mm – im Quadrat 137 × 137 (Achse in der Mitte, halbe Länge 66) geht das nirgends.
- Gerechnet (`huelle_r4()` + Suche über Achslage und Klemmenlage, Klemme in der hinteren Hälfte, Achse y 50–82, Öffnung
  26 × 44 wie bisher): **kürzeste Lösung innen 176–177 mm lang** (+45 mm), Pan-Achse **20 mm nach vorne** (x 46) und
  **11 mm nach rechts** (y 77), Klemme **hinten links**. Eine kleinere Öffnung (20 × 32) spart nur ca. 8 mm; eine Achse ganz
  vorne links (x 36 / y 36) gäbe 162 mm, aber der Halter ragte dann weit über die Seite – nicht gewählt.
- Folge: der Halter ragt bei Pan ±90° vorne ca. 28 mm und rechts ca. 19 mm über den Kasten hinaus (über dem Deckel, nichts
  steht im Weg).

### Masse Runde 4

| | Runde 3 | **Runde 4** |
|---|---|---|
| Grundfläche aussen | 137,5 × 137 | **182,5 × 137** (Verhältnis 1,33) |
| Höhe Unterteil + Deckel (Füsse +6) | 88 | **94** |
| Pan-Achse innen (x / y) | 66 / 66 | **46 / 77** |
| Kippachse über Boden / höchster Punkt | 145 / 179 | **151 / 185** |
| Kammklemme ↔ Kopf / Halter / Gabel | überschneidet sich | **≥ 26,7 mm** (Halter), stehende Kabel ≥ 37 mm |
| freier Raum hinter der Rückwand | hinten links, über dem X1206 | **hinten rechts, hinter dem X1206** (30 × 60 × 40, z 38–78) |

### Kammklemme hinten und Kabelschlaufe

- **Klemme** (Variante B, 2 Hälften, Öffnung 26 × 44) hinten links bei x 131–175 / y 2–64 innen, kurze Seite zur Achse.
  Die Kabel gehen darunter hinter dem X1206 nach unten (nicht in den freien Raum, der liegt jetzt rechts); das Kamera-
  Flachkabel läuft hinter dem X1206 nach rechts und an der rechten Wand nach vorne zum Pi (CAM/DISP).
- **Schlaufe:** Kopf -> Kabelschlitz hinten -> Clip an Arm 1 -> **Kabelhaken an einem kurzen Arm am Drehteller** (dreht
  mit, r 44, zeigt in Grundstellung zur Klemme) -> flach auf dem Deckel **um den Drehteller herum auf r 58** (nur über
  hinten) -> gerade zur Klemme -> vor der Tropfkante hoch in die Kerben. Bündel ANNAHME Ø 7 mm (Flachkabel + Litzen in
  Spiralband).
- **Länge Haken -> Klemme: 225 mm** (längster Weg 203 mm bei Pan ±90° + 10 %). In Grundstellung ist der Weg nur 101 mm:
  der Rest liegt als flacher Bogen nach hinten auf dem Deckel (bis ca. 72 mm seitlich ausgebaucht, bleibt auf dem Deckel).
- **Geprüfte Abstände** (`python3 v6_entwurf.py kabel`, Oberflächenpunkte, Pan ±90° in 10°-, Neigung ±60° in 10°-Schritten):

  | | Kopf | Lampenhalter | Gabel / Arm 2 | Drehteller |
  |---|---|---|---|---|
  | Kammklemme | 56 mm | **26,7 mm** | 39 mm | 54 mm |
  | stehende Kabel (22 mm über der Klemme) | 70 mm | 37 mm | 60 mm | 76 mm |
  | Schlaufe (Bündel Ø7) | 29 mm | 17 mm | **11 mm** | 18 mm |

  Mit Neigung ±70°: Schlaufe ↔ Gabel 11 mm, sonst gleich. Mit Pan ±135° (Servo 270°): Klemme weiter ≥ 25,8 mm frei, die
  Schlaufe ist dann aber **zu kurz** (müsste länger werden) und kommt der Gabel auf 9,7 mm nahe.

### Höhe mit Reserve (HOEHE_RESERVE = 8)

- Angenommen bleibt: Akkuhalter + X1206 **28 mm**, X1206 ↔ Pi 10 mm. Neu sitzt der Pi **8 mm höher** (z 49 statt 41): so
  darf der echte X1206 mit Akkus bis **36 mm** hoch sein, ohne dass sich etwas ändert.
- Dafür wird das Gehäuse **6 mm höher** (88 -> 94): sonst stünde der Pan-Servo (unter dem Deckel, jetzt über den Pi-Buchsen,
  weil die Achse nach vorne kam) genau auf den USB-Buchsen.
- **Wie viel wirklich Reserve ist:** die 8 mm sind reine Reserve (heute leer, Pi auf längeren Abstandsbolzen). Dazu kommen an
  der engsten Stelle (Pan-Servo über den Pi-USB-Buchsen) noch **6 mm Luft** und über dem Active Cooler **24 mm** bis zum
  Deckel. Ist der X1206 mit Akkus wirklich 28 mm hoch, liegen also über dem Stapel 8 + 6 = **14 mm** bis zur ersten
  Berührung; der echte X1206 darf höchstens **42 mm** hoch sein (28 + 14), bevor der Pan-Servo die USB-Stecker berührt.
  Ist er niedriger als 28, wächst die Luft entsprechend.

### Was in Runde 4 nur grob ist (ehrlich)

- Bereich der bewegten Teile aus dem Modell (Kopf 66 × 64, Halter, Gabel, Arm 2, Drehteller), abgetastet in 5°- (Pan) und
  10°-Schritten (Neigung), Radius je 2°-Sektor; Abstände über Oberflächenpunkte (± 0,7 mm).
- Die Schlaufe ist vereinfacht (Bogen auf dem Deckel, Haken, Steifigkeit des Bündels unbekannt): ein steifes Bündel kann sich
  auch aufstellen – dann zählen die 17 mm zum Halter und 11 mm zur Gabel nicht mehr. Spiralband und ein flaches Bündel helfen.
- X1206-Höhe, Pi-Abstand, Cooler: weiter ANNAHME (siehe Reserve). Lage der Teile aus dem Foto wie Runde 3 (± 2 mm).
- Der Kabelhaken am Drehteller und der Arm dazu sind nur als Punkt gerechnet, nicht konstruiert.

### Offene Fragen (Stand Runde 4)

Erledigt: 18 (quadratisch / hoch, jetzt durch die Klemme 182,5 lang), 17 (Kabelschlaufe: Weg und Länge festgelegt).
Neu:

23. **Länge 182,5 mm** für die Klemme hinter dem Schwenkbereich – ok? (Alternative: Klemme näher, dafür Pan nur ±70° oder
    eine niedrige Klemme mit seitlich liegenden Kabeln.)
24. Pan-Achse 20 mm nach vorne / 11 mm nach rechts: Halter ragt bei vollem Schwenk 28 mm vorne / 19 mm rechts über den Kasten.
25. Kabelhaken am Drehteller + Schlaufe 225 mm in Spiralband – ok? Bleibt es bei Pan ±90° (MG90S 180°)?

## Runde 3 (01.12.2026)

| Bild | Inhalt |
|---|---|
| ![](runde3/r3_1_schraeg_hinten_Rueckwand.png) | 1 · schräg hinten: Rückwand glatt, Bohrfläche 60 × 40 markiert |
| ![](runde3/r3_2_Innenleben_oben.png) | 2 · Innenleben nach dem Foto: X1206 + Pi 5, freier Raum hinten (grün) |
| ![](runde3/r3_3_Schnitte_Hoehen.png) | 3 · zwei Schnitte mit Höhen (linke X1206-Hälfte + freier Raum; Pi + Cooler) |
| ![](runde3/r3_4_Vergleich_Aussenmasse.png) | 4 · Vergleich v5.4 / Runde 2 / Runde 3 (+ Variante «flach», nur gerechnet) |
| ![](runde3/r3_5_Kopf_Platinen_vorne.png) | 5 · Kopf geschnitten von vorne: v5 / Runde 2 / Runde 3, Platinen massstäblich, knappste Stellen |
| ![](runde3/r3_6_Kopf_oben_seitlich.png) | 6 · Kopf Runde 3 von oben (geschnitten) und von der Seite, mit Sichtkegeln |
| ![](runde3/r3_7_schraeg_vorne.png) | 7 · schräg vorne |

### Aussenmasse: v5.4 / Runde 2 / Runde 3

| | v5.3 / 5.4 | Runde 2 | **Runde 3** | Runde 3 «flach» (nur gerechnet) |
|---|---|---|---|---|
| Grundfläche aussen | 183 × 97 | 187 × 97 | **137,5 × 137** | 167,5 × 137 |
| Verhältnis lang / kurz | 1,89 | 1,93 | **1,00** | 1,22 |
| Höhe Unterteil + Deckel (Füsse +6) | 71,5 | 69 | **88** | 69 |
| Kippachse über Boden | 126 | 123 | **145** | ca. 123 |
| Kopf (B × H) | 58 × 58 | 58 × 58 | **66 × 64** | 66 × 64 |
| höchster Punkt | ca. 155 | 156 | **179** | ca. 157 |
| Breite Kopf + Halter | 127 | 102 | **111** | 111 |
| Volumen (Kasten) | 1,27 l | 1,25 l | 1,66 l | 1,58 l |

**Ehrlich:** Quadratisch und «30 mm frei hinter der Rückwand» gehen nur zusammen, wenn der freie Raum **über** der linken
(Pi-freien) Hälfte des X1206 liegt – dann wird das Gerät 19 mm höher. Soll es flach bleiben, liegt der freie Raum hinter
dem X1206 und die Grundfläche wird 167,5 × 137 (Frage 18).

### 1 · Rückseite glatt, freier Raum zum Bohren

- Rückwand **3 mm** dick, innen und aussen eben, **keine Öffnung** (Tastenfeld, Ladebuchse, Einlass, Regendach weg; das
  Tastenfeld und die Buchse sind nur «vorerst» weg – der Besitzer bohrt selbst).
- **Bohrfläche aussen 60 × 40 mm** (y 4–64, z 38–78; ganz im Unterteil, Trennfuge bei z 80; ausserhalb der
  Kantenrundung R 6), dahinter **30 mm frei** (x 102–132 innen): keine Platine, kein Kabel. Darunter liegt die linke
  X1206-Hälfte, nur ca. 6 mm hoch bestückt (Stecker PSW, LEDs). 3 mm daneben läuft die GPIO-Stiftleiste des Pi mit
  Dupont-Kabeln (Kabel vom freien Raum weg führen). Reicht für Taster 12–16 mm, Kippschalter, Einbaubuchsen (DC, GX12/16).
- Luft: Einlass rechts oben über dem Pi, Auslass links über der linken X1206-Hälfte, je mit Regendach.

### 2 · Innenleben nach dem Foto (X1206 + Pi 5)

- Quelle: Foto des Besitzers + Geekworm ([Wiki X1206](https://wiki.geekworm.com/X1206): PCB 108 × 85 mm, Pi 5 oben auf
  dem X1206, DC 5,5/2,1 9–18 V, 2 × USB-A, 2 × 5,1 V XH2.54, Taster XH2.54-2P). Eine Mass-Zeichnung mit Lage Pi ↔ X1206,
  Höhe mit Akkus oder Gesamtmass gibt Geekworm im Text nicht (auch nicht beim Gehäuse X1206-C1) → **aus dem Foto geschätzt
  (F, ± 2 mm, Massstab über die 108-mm-Kante)**:
  - Pi 5 auf der **rechten Hälfte**, rechts bündig, Pi-Platine vorne ca. 2 mm, USB / Ethernet ca. **8 mm** über die X1206-Kante (F).
  - linke Hälfte frei vom Pi: **2 × USB-A** am linken Rand (2–16 / 27–42 mm ab vorne, ragen ca. 2 mm heraus), **PWR IN 5,5/2,1**
    an der Vorderkante (21–34 mm ab links, Stecker nach vorne), XH-Eingang daneben, **5V Out, 5V Out, PSW** in einer Reihe
    (ca. 50–57 mm ab vorne), Jumper **ALON / AON**, Taster-Stecker **PSW** an der Hinterkante, LEDs (alles F).
  - Pi: GPIO-Stiftleiste am linken Rand (zur X1206-Hälfte hin), **CAM/DISP 0 / 1 am rechten Rand** ca. 24–34 mm ab vorne,
    Flachkabel nach rechts → **10 mm** Platz bis zur Wand, dann an der Wand hoch zur Kabeldurchführung (F).
  - Active Cooler mit Lüfter auf der hinteren Pi-Hälfte (F); Höhe 16 mm (ANNAHME wie v5.3).
- **ANNAHME (nicht auf dem Foto):** 4 × 21700 unter dem X1206 parallel zur 85-mm-Kante, Akkuhalter + Platine 28 mm hoch,
  X1206 ↔ Pi 10 mm. Diese drei Werte bestimmen die Höhe – bitte nachmessen.
- Lage im Gehäuse: X1206 hinten links (x 44–129, y 14–122), Pi-Buchsen nach vorne. Vorne 44 mm: Lautsprecher nach unten
  (Boden), darüber USB-Stecker des Pi (Soundkarte / Mikrofon an **Winkeladaptern**, ANNAHME) und PWR IN, ganz oben die
  Sensoren der Stirnwand (Weitwinkel 12° nach unten, IR 120°, PIR, Mikrofon). PCA9685 flach über der linken X1206-Hälfte,
  Pan-Servo in der Mitte unter dem Deckel. Prüfung: keine Überschneidung im Innenleben, nichts im freien Raum.
- **Kabeldurchführung:** Variante **B «Kammklemme»** (Entscheid des Besitzers) hinten rechts im Deckel, über dem
  Flachkabel-Weg des Pi. Variante A (Tüllenplatte) bleibt nur als Notiz (Runde 2), nicht mehr im Bild.

### 3 · Kopf: passen Camera Module 3 und Thermal-90? (Bild 5)

Geprüft mit echten Massen (Kamera 25 × 24 × 11,5, Löcher 21 × 12,5; Wärmebild 45 × 22, MX1.25 10-Pin) und als ANNAHME:
Kamera-Flachkabelstecker hinten an der Unterkante + Bogen R ≥ 2,5 mm, MX1.25 vorne am rechten Ende + 8 mm für Stecker und
Kabel, Dome Ø4,5 (M2), Stützen Ø3. Knappste Stellen (`python3 v6_entwurf.py kopf`):

| Anordnung | Ergebnis | knappste Stelle |
|---|---|---|
| v5 / Runde 1: übereinander versetzt, Kopf 58 | **geht nicht sauber** | Flachkabel-Bogen der Kamera liegt 2 mm in der Wärmebild-Platine; MX1.25-Kabel 0,5 mm in der Wand |
| Runde 2: nebeneinander auf Achsenhöhe, Kopf 58 | **geht nicht** | Kamera-Platine 0,0 mm vor dem MX1.25-Stecker, Dome −0,25 mm, Flachkabel-Bogen −2 mm |
| **Runde 3: übereinander, Linsen genau übereinander, Kopf 66 × 64** | **passt** (≥ 1,4 mm) | MX1.25-Kabel 1,4 mm, Kamera-Platine 1,5 mm zur Wand, Flachkabel 2 mm über der Wärmebild-Platine |
| nebeneinander in **einer** Ebene (ohne Überdeckung) | passt erst ab **Kopf 88 mm** breit (+30) | – |

**Empfehlung: übereinander** – Kamera oben (Linse z +14,5), Wärmebild unten (Linse z −15,5), beide Linsen bei y −16,5
(Abstand 30 mm, Parallaxe 2 m 0,86°, 8 m 0,21°; ein Wärmebild-Pixel ist ca. 1,1°). Dazwischen 5 mm Spalt, durch den das
Kamera-Flachkabel nach hinten geht (am Servo vorbei); MX1.25 rechts aussen. **Kopf +8 mm breiter (66) und +6 mm höher
(64)**, Kippachse dafür 43 statt 40 mm über dem Drehteller (sonst streift der Kopf beim Kippen den Gabelboden). Die
Linsen liegen symmetrisch um die Kippachse (passt zum zentrischen Schwerpunkt). Sicht geprüft (Neigung 0 / −40 / +30 /
−70°): Halter, LED, Lampen, Arme verdecken nichts.

### 4 · Lampenhalter nach scheinwerfer.md

- Lampen als Parameter (`LAMP_D`, `LAMP_L`, `LAMP_FIX`, `LAMP_CABLE`, `LAMP_AIR`, `G_LAMP_R3` oben in `v6_entwurf.py`).
  Eingesetzt: **ILS PowerStar Ø20** – weiss ILH-ON01-STWH-SC211-WIR200 + Linse Carclo 10196 (Ø20 × 10), IR 850 nm
  ILH-IN01-85SL-SC211-WIR200 (50°).
- Becher: **Bohrung Ø20,4** von hinten, vorne **Schulter Ø18** (hält die Linse), Baulänge 14 (Stern 3,85 + Linse 10), hinten
  **Alu-Scheibe Ø20 × 2** + Wärmeleitpad 0,5 + Klemmring (2 × M2), Rückseite offen; **Kerbe 3 × 2** für die Litzen (vorne am
  Stern angelötet) nach hinten zum Kabelkanal; **2 mm Luft** zwischen den Bechern (Mitte zu Mitte 26,8 mm). Becher 24,8 × 19,2 mm.
- Gewicht je Lampe **5,5 g** (geschätzt, statt 7 g) → Halter neu ausgeglichen: 11,2 mm hinter, 2,9 mm unter der Achse.

### 5 · Schwerpunkt und Haltemoment Runde 3 (Gewichte geschätzt, wie Runde 2)

| | Gewicht kippend | Schwerpunkt (x / z) | Haltemoment max. (±70°) | Trägheit |
|---|---|---|---|---|
| Runde 1 | 104 g | +10,4 / +11,7 mm | 15,9 mNm (9 % MG90S) | 101 kg·mm² |
| Runde 2 | 111 g | 0 / 0 mm | ≈ 0 | 45 kg·mm² |
| **Runde 3** (Kopf 66 × 64, Lampen ILS 5,5 g) | **117 g** | **0,05 / 0,02 mm** | **≈ 0** (bei ±30 % Fehler in den Gewichten ≤ 2,2 mNm = 1,2 %) | 58 kg·mm² |

### 6 · Vergleich zu Runde 2

| | Runde 2 | Runde 3 |
|---|---|---|
| Grundform | 187 × 97 × 69 (lang) | 137,5 × 137 × 88 (quadratisch, höher) |
| Innenleben | X1206 «unter dem Pi» (falsch) | nach Foto: Pi auf der rechten X1206-Hälfte |
| Rückseite | Hohlstecker, Tastenfeld, Einlass, Regendach | glatt, Bohrfläche 60 × 40, 30 mm frei |
| Kopf | 58 × 58, Kameras nebeneinander (passt nicht) | 66 × 64, übereinander (passt) |
| Lampen | Modul Ø18,8 × 14, 7 g | ILS Ø20 + Linse, 5,5 g |
| Kabeldurchführung | Variante A im Bild | Variante B (Entscheid) |
| Breite Kopf + Halter / höchster Punkt | 102 / 156 | 111 / 179 |

### Offene Fragen (Stand Runde 3)

Erledigt seit Runde 2: 13 (Buchse vorerst weg), 14 (Variante B), 16 (Kopf: übereinander). Weiter offen: 2, 3, 5, 8, 9, 10
(Dichtung), 11 (Halter einseitig), 12 (Lager + Rohr), 15 (Thermal-Modul nachmessen), 17 (Kabelschlaufe: die Kabel aus der
Kammklemme müssen flach zur Gabel laufen – gerade nach oben stehend streift sie der Halter).

Neu:

18. **Hoch oder lang?** Quadratisch (137,5 × 137 × 88) oder flach (167,5 × 137 × 69)?
19. **Kopf 66 × 64** mit Kippachse 43 mm (Gabel, Arm 2, Seitendeckel, Kopf neu) – ok?
20. Höhe X1206 mit Akkus und Abstand X1206 ↔ Pi **nachmessen** (bestimmen die Höhe des Geräts).
21. USB-Soundkarte / Mikrofon: an Winkeladaptern vorne am Pi ok, oder lieber ein kurzes Kabel und ein Platz anderswo?
22. Bohrfläche: 60 breit × 40 hoch richtig herum? Welche Teile kommen ungefähr hin (Einbautiefe)?

### Was in Runde 3 nur grob ist (ehrlich)

- **Aus dem Foto geschätzt (F):** Lage Pi ↔ X1206, aller Buchsen, Stecker, Jumper, LEDs, des Coolers und der CAM/DISP-Stecker
  (± 2 mm). **ANNAHME:** Akkuhalter-Höhe 28, Abstand X1206 ↔ Pi 10, Cooler 16, Akkus parallel zur 85-mm-Kante,
  Winkeladapter an den Pi-USB-Buchsen, Kamera-Flachkabelstecker und Biegeradius, Lage von Linse / Löchern / MX1.25 auf der
  Wärmebild-Platine, Lampengewichte, Lage der Lötpads am ILS-Stern.
- Kopf-Prüfung mit Quadern (keine Rundungen, keine Bauteile auf den Platinen ausser den genannten).
- Kollisionen grob abgetastet (1,2-mm-Raster, Neigung −70…+70° in 25°-Schritten, Schwenk 45°): Halter / Kopf frei zu Arm 2
  (≥ 0,5 mm), Gabel, Drehteller, Deckel, Kammklemme; Kabel nicht.
- Nichts druckbar geprüft; Innenhalter, Kabelwege, Luftführung nur skizziert.

## Runde 2 (30.11.2026)
Änderungen des Besitzers in Runde 2:

| Bild | Inhalt |
|---|---|
| ![](runde2/r2_1_schraeg_vorne.png) | 1 · schräg vorne |
| ![](runde2/r2_2_Kopf_seitlich_Schwerpunkt.png) | 2 · Kopf seitlich: Kippachse, Schwerpunkt (Runde 2 / Runde 1 / v5), Lichtachsen; von vorne mit Breite |
| ![](runde2/r2_3_Lampenhalter_nah.png) | 3 · Lampenhalter nah: weiss + IR übereinander, Status-LED ganz oben, Nabe, Rohr, Lager |
| ![](runde2/r2_4_Rueckseite_Buchse.png) | 4 · Rückseite: Hohlstecker-Buchse mit Kappe unter dem Regendach |
| ![](runde2/r2_5_Deckel_Durchfuehrung.png) | 5 · Deckel: grosse Kabeldurchführung, offen / Variante A / Variante B |
| ![](runde2/r2_6_Kopfkameras_Sichtkegel.png) | 6 · Kopfkameras neu: von vorne, Sichtkegel von oben und von der Seite |

### Masse aussen (neu)

| | Runde 2 | Runde 1 | v5.3 / 5.4 |
|---|---|---|---|
| Unterteil + Deckel | **187 × 97 × 69 mm** (mit Füssen 75) | 187 × 97 × 69 | 183 × 97 × 71,5 (77,5) |
| Kabeldurchführung mit Verschluss | bis 12,5 mm über dem Deckel | Kamin 9 mm | Kamin |
| Kippachse über Boden | 123 mm | 123 | 126 |
| Kopf oben / höchster Punkt | 152 / **156 mm** (Diffusor der LED) | 152 / 178 (Lampenbrücke) | 155 |
| Breite Kopf + Halter (quer zur Blickrichtung) | **102 mm** (einseitig: 35,5 + 66,5 ab der Mitte) | 71 | 127 (Lampen an beiden Armen) |
| Schwenk-Radius des Halters um die Pan-Achse | ca. 70 mm (über dem Deckel) | – | ca. 64 |

### 1 · Lampenhalter: ein Teil für weiss + IR + Status-LED, an der Kippachse

- **Ein Teil** (PETG, ca. 23 g geschätzt), sitzt **aussen an Arm 2 auf der Kippachse** und kippt mit dem Kopf. Becher wie
  Lampenhalter v5 (Modul Ø18,8 × 14): **weiss oben, IR unten** übereinander (Mitte z +10,1 / −14,5 mm zur Achse),
  **Status-LED mit dem Diffusor v5.2 ganz oben** (z +24,9). Der Kopf hat kein LED-Loch mehr.
- **Achse neu:** statt der M3-Schraube in Arm 2 ein **Kugellager 688-2RS (8 × 16 × 5, ANNAHME)** im 5 mm dicken Arm 2 und ein
  **Alu-Rohr 8 × 1 (ANNAHME)**, im Seitendeckel eingeklebt; der Halter klemmt aussen darauf (M3 + Verdrehschutz).
  **Die Kabel von Lampen und LED laufen durch das Rohr in den Kopf** und dort mit Kamera und Wärmebild hinten hinaus: an der
  Kippachse werden sie nur verdreht, nicht gebogen (Runde 1: Frage 7).
- Geänderte Teile: **Seitendeckel** (Rohr-Dom, Bund am Innenring), **Arm 2** (Lagerbohrung Ø16, Fuss 5 statt 9 mm, Rippen
  4 statt 8 mm nach aussen, damit die Nabe Ø30 frei dreht), **Gabelboden** (2 Löcher für Arm 2 näher am Arm).
- **Lichtachsen** zielen auf die Achse der Kopfkamera in 4 m: weiss 0,14° nach unten / 0,81° zur Seite, IR −0,21° / 0,81°.
  Die Becher sitzen ca. 57 mm neben der Kamera (Runde 1: 44 mm) → in 2 m liegt der Lichtfleck ca. 0,8° neben der Bildmitte,
  in 8 m ca. 0,4° – weiterhin mitten im Bild, bei jeder Neigung.
- **Kollisionen** (grob gerechnet, Neigung −70…+70°, Schwenk in 45°-Schritten): Halter frei zu Arm 2, Gabel, Drehteller, Kopf,
  Deckel; Abstand zur Tüllenplatte (Variante A) mind. 7,8 mm. **Kabelschlaufen nicht geprüft.**

### 2 · Schwerpunkt und Haltemoment (Gewichte geschätzt)

Annahmen: PETG 1,27 g/cm³ × 85 %, Volumen der gedruckten Teile aus dem Modell; Camera Module 3 4 g, Thermal-90 6 g,
MG90S-Körper 13,4 g (dreht mit dem Kopf), Lampenmodul je 7 g, LED 1 g, Schrauben / Einsätze 4 g, Kabel im Kopf 3 g, Rohr 1,4 g.
Moment = Gewicht × waagrechter Abstand Schwerpunkt ↔ Kippachse, grösster Wert über ±70° Neigung. MG90S: Stillstandsmoment
1,8 kg·cm = **177 mNm** bei 4,8 V (2,2 kg·cm bei 6 V, Datenblatt).

| | Gewicht kippend | Schwerpunkt (x vor / z über der Achse) | Haltemoment max. | Anteil MG90S | Trägheit |
|---|---|---|---|---|---|
| v5 (Lampen fest an den Armen) | 72 g | +5,5 / −0,7 mm | 3,9 mNm | 2,2 % | 33 kg·mm² |
| Runde 1 (Lampenbrücke oben) | 104 g | +10,4 / **+11,7 mm** | **15,9 mNm** | 9,0 % | 101 kg·mm² |
| **Runde 2 (Halter an der Achse)** | 111 g | **0,0 / 0,0 mm** | **≈ 0** (bei ±30 % Fehler in den Gewichten ≤ 2,3 mNm) | ≤ 1,3 % | 45 kg·mm² |

- Der Halter liegt dafür **9,2 mm hinter und 2,2 mm unter** der Achse (er gleicht den Kopf aus, dessen Schwerpunkt 5,5 mm vor
  der Achse liegt). Stimmen die echten Gewichte nicht, `G_…` oben in `masse()` anpassen und `balance` laufen lassen.
- **Ehrlich:** Schon Runde 1 wäre für den MG90S unkritisch gewesen (9 %); der Gewinn von Runde 2 ist vor allem: kein
  Dauer-Moment (Servo zittert weniger, hält ohne Strom besser), halbe Trägheit von Runde 1 (schneller und ruhiger anfahren:
  24 statt 53 mNm bei 524 rad/s², ANNAHME 60° in 0,1 s), Kabel durch die Achse.

### 3 · Ladebuchse: Hohlstecker 5,5 / 2,1 mm (bestätigt)

- **Einbaubuchse mit Mutter** hinten unter dem Regendach (Regendach neu 13 mm tief, Wangen bis z 11): ANNAHME Gewinde
  **M12, Loch Ø12,2** mit Nase gegen Verdrehen (gängig sind auch M8 / M11 – Ausführung mit **≥ 3 A**, besser 5 A, wählen).
- **Kappe aus Gummi am Halteband** (das Band wird unter dem Bund eingeklemmt), alternativ ein Gummistopfen. Kappe ab nur zum Laden.
- Innen: **Inline-Sicherung 5 A** (wie v5.2) → Kabel mit Hohlstecker in den DC-Eingang des X1206 (**9–18 V**, 12-V-Netzteil
  oder Auto). **PD-Trigger entfällt.** Mitte = Plus ist üblich, aber nicht überall – vor dem ersten Laden messen.
- **Tastenfeld neu unter der Buchse** (z 14–35): in Runde 1 lagen USB-C und Tastenfeld an derselben Stelle (Fehler im Entwurf).
- XT60 / Anderson sind damit nicht gemeint (Besitzer bestätigt 5,5 / 2,1).

### 4 · Grosse Kabeldurchführung im Deckel (statt Kabelkamin)

- Öffnung **26 × 44 mm** (Stecker gehen durch) an der Stelle des alten Kamins (x 94), **Kragen 5 mm** hoch (Wasser auf dem
  Deckel läuft nicht hinein), 4 Gewindeeinsätze M3, **Flachdichtung TPU 1,5 mm** (X2D). Am Anfang offen mit langen Kabeln.
- **Variante A «Tüllenplatte»** (PETG, 4 × M3, Tropfkante rundum): 1 grosse Membrantülle (Bündel), 2 Gummitüllen (je ein
  Kabel Ø3–5), 1 Schlitz fürs Kamera-Flachkabel mit aufgeschraubter TPU-Lippe. **Blindplatte** = dieselbe Platte ohne Löcher
  (Transport, ohne Kopf). Dichter, aber Kabel müssen durch → Stecker ab oder geschlitzte Tüllen.
- **Variante B «Kammklemme»** (2 Hälften à 2 × M3, TPU-Streifen mit Kerben Ø4 / Ø4 / Ø6 + Flachkabel-Spalt in der Nut
  dazwischen): Kabel **mit Steckern** einlegen, nichts lösen. Weniger dicht als A (Spalte an den Kerben).
- **Flach** (höchstens ca. 12,5 mm über dem Deckel), weil der Lampenhalter ca. 22–28 mm über dem Deckel vorbeischwenkt.
  Eine M16-Kabelverschraubung (ca. 15–20 mm hoch) ginge nur mit der Öffnung weiter hinten (x ≥ 132, ausserhalb des Halter-Radius).

### 5 · Kopfkameras neu angeordnet + Thermal-90 geprüft (Zusatz des Besitzers)

**Thermal-90 gegen Herstellerangaben:** Das CAD (pantilt.py, v5.2) ist für das **Thermal-90 Camera Module WS-31941**
gebaut. Hersteller: Platine **45,00 × 22,00 mm**, Stecker **MX1.25 10-Pin**, SPI + I2C, 3,3 / 5 V, Kabel MX1.25 → 2,54 ca.
200 mm, Sichtfeld **90° (H) × 66° (V)** (143° diagonal)
([Waveshare WS-31941](https://www.waveshare.com/thermal-44-camera-module.htm?sku=31941),
[Little Bird](https://littlebirdelectronics.com.au/products/thermal-imaging-camera-module-lwir-80x62-spi-i2c-raspberry-pi-compatible-44-90-fov-ws-31941)).
Im CAD: 45 × 22 ✔, MX1.25-Stecker ✔, Fenster 14,4 mm eckig vor dem Linsenblock 13,4 ✔ (Strahlen-Prüfung: 90 × 66° frei).
**Nicht prüfbar** (Mass-Zeichnung nur als Bild, Text ohne Zahlen): Lage der 2 Löcher M2, der Linse (7,4 / 10,5 mm ab
links / oben), des Linsenblocks und des Steckers → bleiben **ANNAHME, nachmessen**. I2C 0x40 und die Pins (SS GPIO 7,
nRESET 23, D_READY 24) stehen nur bei der HAT-Fassung im [Waveshare-Wiki](https://waveshare.com/wiki/Thermal_Camera_HAT).
**Achtung:** Die «Thermal-90 Camera **HAT**» ist **65,0 × 30,5 mm** (40-Pin, FPC-Kabel 15-Pin ~100 mm,
[Core Electronics](https://core-electronics.com.au/long-wave-ir-thermal-imaging-camera-module-raspberry-pi-ir-camera-8062-pixels-options-for-fov-and-connector.html))
und passt **nicht** in den Kopf (innen 53 × 53 × 24,5 mm). Falls es die HAT ist: Frage 15.

**Neue Lage (Bild 6):** beide Linsen **auf Höhe der Kippachse (z 0), nebeneinander, Achsen parallel**: Wärmebild-Linse
y −18,6 (wie bisher), Kamera **y +2,0** (vorher y −13,5 / z +13,5; Wärmebild z −12,5). Abstand **20,6 mm** statt 26,5 mm →
Parallaxe in 2 m 0,59°, in 8 m 0,15° (ein Wärmebild-Pixel ist ca. 1,1°). Die Kamera-Platine liegt vor der Wärmebild-Platine,
gleich neben deren Linsenblock (Prüfung: keine Überschneidung mit Wärmebild, Servo, Domen). Die untere Stütze am rechten
Ende der Wärmebild-Platine wandert 5 mm nach aussen (sie läge sonst hinter der Kamera-Platine).
- Beide Kameras nahe der Achse: passt zum zentrischen Schwerpunkt (beide liegen 19,5 mm vor der Achse, nicht mehr darüber /
  darunter) und die Linsen wandern beim Kippen kaum.
- **Freie Sicht** (Strahlen über das ganze Sichtfeld, Neigung 0 / ±40° / −70°): Halter, LED, Lampen, Arme verdecken nichts;
  ab ca. 40° nach unten sieht man das eigene Gehäuse, bei 70° die Gabel (wie bei v5).
- **Kabel kurz:** Kamera-Flachkabel unten aus der Platine, MX1.25 rechts aussen, beide zum Kabelschlitz hinten unten.
  Das mitgelieferte Wärmebild-Kabel (ca. 200 mm) reicht wohl nicht bis zum Pi (Kopf → Arm → Durchführung → Pi, mit
  Schwenk-Schlaufe ca. 300 mm, Schätzung) → Verlängerung; Kamera-Kabel Pi 5 mind. 300 mm.

### Vergleich zu Runde 1

| | Runde 1 | Runde 2 |
|---|---|---|
| Lampen | Brücke auf dem Kopfdach, 42 mm über der Achse, links / rechts der LED | ein Halter an der Achse aussen an Arm 2, übereinander |
| Status-LED | Kopfdach Mitte | ganz oben auf dem Halter |
| Schwerpunkt / Moment | +10,4 / +11,7 mm, 15,9 mNm | 0 / 0 mm, ≈ 0 mNm |
| Lampenkabel | laufen beim Kippen mit (biegen) | durch das Rohr der Achse (verdrehen) |
| Höhe / Breite | 178 / 71 mm | 156 / 102 mm |
| Kopfkameras | Kamera über dem Wärmebild (26,5 mm) | nebeneinander auf Achsenhöhe (20,6 mm) |
| Ladebuchse | USB-C PD + Trigger | Hohlstecker 5,5 / 2,1 + Sicherung |
| Kabel durch den Deckel | Kamin | Öffnung 26 × 44 + Verschlussteile |
| Öffnungen Unterteil | 11 | 11 (USB-C → Hohlstecker) |

### Offene Fragen (Stand Runde 2)

Aus Runde 1:

1. ~~12 V über USB-C PD~~ → **erledigt** (Hohlstecker 5,5 / 2,1). Neu dazu: Sicherung 5 A innen ok?
2. **offen:** IR-Modul 120° vorne bleibt, oder reicht der IR-Scheinwerfer im Halter?
3. **offen:** Ein/Aus am X1206 (Beschaltung des Taster-Anschlusses).
4. **teilweise erledigt:** lange Kabel + grosse Durchführung (Deckel kann daneben liegen). Später Steckverbinder im Deckel?
5. **offen:** Zellen tauschen = Pi + X1206 als Block heraus.
6. ~~Höhe +23 mm, Schwerpunkt hoch~~ → **erledigt** (Halter an der Achse, höchster Punkt 156 mm, Moment ≈ 0).
7. ~~Lampenkabel laufen beim Kippen mit~~ → **erledigt** (durch das Rohr der Achse).
8. **offen:** Transportsicherung 5.4.0 / Schutzschale 5.5.0 passen zu v6 nicht (Halter einseitig, keine Becher an den Armen).
9. **offen:** Stativmutter vorne, Akku hinten.
10. Status-LED → **erledigt** (ganz oben im Halter); **offen:** Dichtung der Trennfuge (Falz / Schnur / TPU).

Neu:

11. Halter **einseitig** an Arm 2 (Breite 102 mm, sieht asymmetrisch aus) – ok? Sonst zwei kleine Halter links / rechts
    (symmetrisch, 2 Rohre, Breite ca. 133 mm) oder Halter oben hinten (dann wieder Moment).
12. **Kugellager 688 + Alu-Rohr 8 × 1** statt M3-Achse in Arm 2 (Seitendeckel, Arm 2, Gabelboden neu) – ok?
13. Buchse: Gewinde M8 / M11 / M12? Mitte Plus? Kappe oder Gummistopfen?
14. Durchführung: Variante **A oder B** (oder beide drucken)? Reichen 26 × 44 mm für alle Stecker?
15. Thermal: ist es sicher das **Modul WS-31941 (45 × 22)** und nicht die HAT (65 × 30,5)? Löcher / Linse nachmessen.
16. Kopfkameras nebeneinander auf Achsenhöhe so ok? (Kopf vorne neu: Fenster und Dome verschoben.)
17. Kabelschlaufe von der Durchführung zur Gabel: der Halter schwenkt 22–28 mm über dem Deckel – Kabel dürfen dort nicht stehen.

### Was in Runde 2 nur grob ist (ehrlich)

- **Gewichte geschätzt** (Lampen, Servo, Platinen, Füllung); der Schwerpunkt «0 / 0» gilt nur für diese Annahmen. Moment
  nur aus dem Gewicht: Reibung, Kabelsteifigkeit, Wind und Stösse nicht gerechnet. MG90S-Werte aus dem Datenblatt.
- Halter: Form, Klemmung auf dem Rohr, Verdrehschutz und Kabelkanal nur skizziert (innen liegende Kanäle wären so nicht
  stützenfrei druckbar); Lager 688, Rohr 8 × 1 und deren Passung nicht geprüft.
- Kollisionen nur Halter ↔ Arm 2 / Gabel / Drehteller / Kopf / Deckel / Variante A, grob abgetastet (1-mm-Raster, Neigung
  in 10–20°-Schritten, Schwenk 45° / 15°); Kabel nicht. Sicht nur mit einem Strahlen-Raster geprüft.
- Kamera-Lage: echte Masse der Wärmebild-Platine (Löcher, Linse, Stecker) unbekannt; die Abstände Kamera-Platine ↔ Stützen
  sind knapp (unter 1 mm).
- Buchse (Gewinde, Länge), Kappe, Tüllen, Dichtungen: typische Werte, keine bestimmten Teile ausgesucht; Dichtheit ungetestet.

---

## Runde 1 (erster Entwurf, Bilder im Ordner hier)

| Bild | Inhalt |
|---|---|
| ![](v6_1_schraeg_vorne.png) | 1 · schräg vorne |
| ![](v6_2_schraeg_hinten.png) | 2 · schräg hinten, Service-Feld |
| ![](v6_3_Schnitt_X1206_Pi.png) | 3 · Schnitt in der Mitte: X1206 + 4 × 21700 unter dem Pi 5 |
| ![](v6_4_Kopf_Lichtachsen.png) | 4 · Kopf mit Lampenbrücke, Licht- und Kameraachsen (0° und −25°, von vorne) |
| ![](v6_5_Unterseite_DS18B20.png) | 5 · Unterseite mit DS18B20-Käfig |

## Masse aussen

| | v6-Entwurf | v5.3 / 5.4 |
|---|---|---|
| Unterteil + Deckel | **187 × 97 × 69 mm** (mit Füssen 75 mm), alle Kanten R 6 | 183 × 97 × 71,5 mm (77,5), nur senkrechte Kanten rund |
| Kippachse über Boden | 123 mm | 126 mm |
| Kopf oben / Lampenbrücke oben | 152 / **178 mm** (mit Füssen 158 / 184 mm) | Kopf oben 155 (mit Füssen ca. 161), Lampen an den Armen |

Die Grösse kommt fast ganz vom Stapel X1206 (108 × 85) + Pi 5 + Active Cooler. Vorne bleiben ca. 70 mm für Lautsprecher,
Pan-Servo, PCA9685, USB-Hub. Innen: 182 × 92 × 63,6 mm. Die Lampenbrücke macht das Gerät ca. 23 mm höher als heute.

## Was wo sitzt

- **Grundkörper:** schlichter Quader, Deckel als flache Kappe mit 8 mm Rand (Trennfuge rundum auf einer Höhe, Falz innen
  gegen Regen), 6 Deckelschrauben. Kein Zwischenboden, keine Akkuklappe.
- **Unten im Unterteil hinten:** Geekworm X1206 V2.0, darunter die 4 × 21700 (quer, in y), darüber der Pi 5 auf den
  Pogo-Pins, USB/Ethernet nach hinten. Auf dem Active Cooler die Haube mit Kanal zum Einlass hinten.
- **Vorne (Stirnseite, Blick in Grundstellung):** Weitwinkel-Kamera (12° nach unten), IR-Modul 120°, PIR, Mikrofon.
  Innen: Lautsprecher nach unten (Gitter im Boden), Pan-Servo unter dem Deckel (wie v5), PCA9685 stehend an der −y-Wand,
  USB-Hub + Soundkarte an der +y-Seite.
- **Hinten ein Service-Feld unter EINEM Regendach:** Luft-Einlass (Schlitze oben), Tastenfeld (4 Tasten + Lade-LED),
  USB-C-Einbaubuchse. Innen daneben PD-Trigger und PAM8403.
- **−y-Seite:** Luft-Auslass mit eigenem Regendach (Active Cooler bläst seitlich).
- **Unten:** Lautsprechergitter, 1/4"-Stativmutter (Lage wie v5: x 62 / y 36), Füsse in den Ecken wie v5.3 → der
  Halter Wand / Baum v5.3 passt vermutlich (nicht geprüft, Unterteil 4 mm länger). DS18B20 liegt waagrecht in einer
  9 mm tiefen Tasche im Boden, ein bündiger Gitter-Käfig deckt ihn ab (Schatten, Luft durch Schlitze und offene Enden).
- **Kopf, Gabel, Arm 2, Drehteller, Kugellager, Seitendeckel, Diffusor:** unverändert aus `pantilt.py` / v5 / v5.2
  (2 × MG90S an PCA9685). Arme ohne die Lampenlöcher (die Lampen sitzen nicht mehr an den Armen).
- **Neu: Lampenbrücke auf dem Kopf** (ein Teil, kippt mit): Becher links IR, rechts weiss (Becher-Mass wie Lampenhalter
  v5, Modul Ø 18,8 × 14), 42 mm über der Kippachse, je 19 mm neben der Mitte; dazwischen bleibt die Status-LED frei.
  Die Lichtachsen zielen auf die Achse der Kopfkamera in 4 m (`AIM_DIST`): weiss 0,41° nach unten / 0,47° zur Seite,
  IR 0,41° / 0,08°. Weil Lampe und Kamera nur ca. 44 mm auseinander liegen, liegt der Lichtfleck in 2 m 0,6° und in
  8 m 0,3° neben der Bildmitte – praktisch immer mitten im Bild, bei jeder Neigung (Idee #39). Befestigung: 4 × M3 von
  innen durch das Kopfdach in Einsätze der Brücke, je ein Kabelloch unter den Bechern.
- **Status-LED** in die Mitte (y 8 → 0, Idee #35), weil die Becher links / rechts davon sitzen.

## Öffnungen: v5.4 ↔ v6 (Unterteil, von aussen; Gruppen wie ein Gitter zählen 1 ×)

| v5.4 (18) | v6 (11) |
|---|---|
| Lautsprechergitter, Stativmutter | Lautsprechergitter, Stativmutter |
| DS18B20-Durchführung | DS18B20-Tasche mit Käfig |
| PIR, Mikrofon, Weitwinkel, IR-Modul 120° | PIR, Mikrofon, Weitwinkel, IR-Modul 120° |
| Lüftungsschlitze, Luft-Einlass | Luft-Auslass, Luft-Einlass |
| GX16-Ladebuchse, Lade-LED | USB-C PD |
| Taste 1, Taste 2 | Tastenfeld (4 Tasten + Lade-LED, 1 Kabelschlitz) |
| Service-Fenster, SD-Schlitz, Akkuklappe, Relais-Buchse, Reserve-GX12 | – (weg) |

**18 → 11 (−7, rund 40 % weniger).** Mit Tastenvorschlag A (Folie ohne LED) kommt der Lichtleiter der Lade-LED als
12. Öffnung dazu. Am Kopf gleich wie heute (Kamera, Wärmebild, LED, Kabelschlitz, Lüftung); neu 2 Kabellöcher und 4
Schraubenlöcher im Dach, alle unter der Lampenbrücke verdeckt. Deckel: Servo und Kabelkamin wie heute (verdeckt).

## Tastenblock: Vorschlag (Preise geschätzt, nicht verglichen)

Belegung: **Ein/Aus** (Anschluss für externen Taster am X1206, XH2.54-2P), **«Schutz»** (GPIO 12), 2 frei
(z. B. Licht, Ton aus). Lade-LED (GPIO 13) im selben Feld.

| | A: Folientastatur 1 × 4 (z. B. Adafruit 1332) | B: TPU-Tastenmatte + 4 abgedichtete Kurzhubtaster |
|---|---|---|
| Aufbau | fertige Folie 69 × 20 mm, selbstklebend, Flachkabel durch einen Schlitz; im Entwurf in 1 mm tiefer Mulde | kleine Lochrasterplatine mit 4 Tastern IP67 (z. B. C&K KSC-Reihe) + LED; darüber eine gedruckte TPU-Matte (X2D) mit 4 Tasten und dünnem, durchscheinendem LED-Fenster, Rahmen mit Dichtlippe |
| Dicht | Folie selbst geschlossen, aber kein IP-Wert angegeben; Schlitz innen mit Silikon zu | Taster IP67; Dichtheit hängt an Matte + Rahmen (ungetestet) |
| Lade-LED | eigener Lichtleiter daneben (+1 Öffnung) | durch die Matte (keine eigene Öffnung) |
| Ein/Aus getrennt? | 5 Anschlüsse für 4 Tasten → wohl gemeinsamer Leiter: prüfen, ob der Taster-Anschluss am X1206 dazu passt | ja, jede Taste eigene Kontakte |
| Preis | ca. CHF 5–7 (AUD 6.05 bei Core Electronics) | ca. CHF 8–15 (Schätzung: Taster, Platine, TPU) |

Empfehlung: **A zum Ausprobieren** (billig, sofort erhältlich), **B fürs Gerät draussen**.

## Annahmen (nicht gemessen – Parameter oben in `v6_entwurf.py`)

| Was | Parameter | Annahme |
|---|---|---|
| X1206: Platine | `X12_L`, `X12_W` | 108 × 85 mm (Herstellerwert) |
| X1206: Höhe Akkuhalter unten → Platine oben | `X12_H` | **28 mm** |
| X1206 oben → Pi 5 unten (Pogo-Pins / Bolzen) | `X12_PI_GAP` | **10 mm** |
| Lage Pi auf dem X1206, Lage DC-Buchse / USB-A / Tasten-Anschluss | `PI_X0`, Dummy | Pi vorne bündig, mittig; Buchsen hinten rechts |
| Active Cooler Höhe | `COOL_H` | 16 mm (wie v5.3) |
| USB-C-Einbaubuchse IP67 | `USBC_D` | runde Bauform M16, Loch Ø 16,2 (es gibt auch Flansch-Bauformen) |
| PD-Trigger | `PDT_L/W` | 22 × 11 mm |
| Lampenmodule, Weitwinkel, IR 120°, PIR, Mikrofon | wie v5.1 / v5.2 | dort schon als «nachmessen» geführt |

## Offene Punkte / Fragen an Elektro

1. **12 V über USB-C PD:** 12 V ist im PD-Standard eine freiwillige Stufe – viele Ladegeräte bieten nur 5 / 9 / 15 / 20 V.
   Der X1206 nimmt 9–18 V (≥ 3 A). Trigger fest **15 V** (oder 9 V) würde mit mehr Ladegeräten gehen. Bei 12 V bleiben?
   Sicherung 5 A zwischen Trigger und X1206 wie bisher?
2. **IR-Modul 120° vorne** (für die Weitwinkel-Kamera, v5.2) ist im Entwurf geblieben. Bleibt es, oder reicht der
   IR-Scheinwerfer auf dem Kopf? (Würde eine Öffnung sparen.)
3. **Ein/Aus am X1206:** Wie ist der Anschluss für den externen Taster beschaltet (gegen Masse?) – entscheidet, ob Folie A geht.
4. **Deckel ab = Kopf ab:** Pan-Servo, Kopf und Lampen hängen am Deckel. Für SD-Karte und Zellen hängt der Deckel an den
   Kabeln (Kamera-Flachkabel, Servos, Lampen, Status-LED). Steckverbinder im Deckel oder lange Kabel?
5. **Zellen tauschen:** sie sitzen unter der X1206-Platine → Pi + X1206 als Block herausheben. Ok so?
6. **Höhe +23 mm** durch die Lampenbrücke und der Schwerpunkt des Kopfs liegt höher (geschätzt +25–35 g, 42 mm über der
   Achse). MG90S reicht vermutlich – nicht gerechnet. Alternative: Becher niedriger und seitlich, dann wird der Kopf breiter.
7. **Lampenkabel** laufen jetzt beim Kippen mit (vorher fest an den Armen). Weg durch den Kabelschlitz des Kopfs ok?
8. **Transportsicherung 5.4.0 / Schutzschale 5.5.0** greifen an den Lampenbechern an den Armen – passen zu v6 nicht mehr.
9. **Stativmutter** sitzt vorne (wie v5), der Akku hinten: Schwerpunkt liegt dahinter. Mutter weiter nach hinten
   ginge nur mit Platz unter dem Akkuhalter.
10. Dichtung der Trennfuge (Falz allein oder zusätzlich Schnur / TPU-Dichtung)? Status-LED in die Mitte (Idee #35) so ok?

## Was nur grob ist (ehrlich)

- Kein Teil ist druckbar geprüft: keine Stützen-, Wand-, Kollisions- oder Sichtfeld-Prüfung (anders als `check5x.py`),
  keine Druckdateien. Weitwinkel-Fenster nur als einfacher Trichter, Innenhalter (Hub, PCA, Trigger, PAM, X1206-Befestigung,
  Kabelführung, Zugentlastung, Gewindeeinsätze) fehlen grösstenteils oder sind nur Klötze.
- Lampenbrücke: Form, Verschraubung und Kabelweg nur skizziert; Kippbereich nur überschlagen (die Arme reichen nur
  12 mm um die Achse, die Brücke liegt ab 29 mm), nicht durchgerechnet.
- Lage aller X1206-Teile (Buchsen, Taster, LEDs, USB-A, Akkuhalter) ist geraten; die echten Masse bestimmen Länge und Höhe.
- Gewicht, Kraft am Kipp-Servo, Wärme im Gehäuse (Luftkanal nur als Kasten) und Dichtheit sind nicht gerechnet.
- Im Schnittbild (3) ist der Kopf mitgeschnitten, darum sieht er offen aus.
