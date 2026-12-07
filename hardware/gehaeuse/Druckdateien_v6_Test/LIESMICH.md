# MoveEye Gehäuse v6 – Druckdateien TEST (Beta)

**Beta – ungetestet, vor dem Druck X1206-Höhe, Thermal-Platine und Lampen nachmessen.**

> **BETA – UNGETESTET.** Noch kein Teil ist gedruckt oder zusammengebaut. **Vor dem Druck nachmessen:**
> **Höhe X1206 mit Akkus**, **Thermal-90-Platine** (Löcher, Linse, Stecker) und **Lampen** (ILS-Stern, Lötpads, Linse).
> Nicht freigegeben; die Freigabe kommt erst als Gehäuse 6.0.0. v5.x und seine Druckdateien bleiben gültig.
>
> **⚠ LOCHBILD DER LED-STERNE GESCHÄTZT** (2 × M3 je Stern, 15 mm übereinander – nicht gemessen): **vor dem Druck an den
> eigenen Sternen messen** (Abstand, Lage, M3 oder M2) und erst dann den Alu-Klotz 24 × 15 × 64 fertigen lassen
> (`Alu_Klotz_Masse.md`: im Beta-ZIP im Ordner `Alu_Klotz/`, im Repository `../Entwurf_v6/lampe11/`).

Quelle: `../Quellcode/v6/v6_entwurf.py` (Entwurf, Runden 1–11; Runde 9 = Bügel nach Skizze + neuer Drehteller, Runde 10 = Scheinwerfer mit Alu-Klotz, Runde 11 = Sterne geschraubt + Pad, Linse auch vor IR, Klotz mit Taschen, Runde 12 = Lüfterhalter + Luftkanal für den Lüfter 30 × 30) und `../Quellcode/v6/v6_druck.py` (Details für den Druck).
Prüfung: `../Quellcode/v6/check6.py` -> `Pruefung_v6.txt`. Entwurf und Entscheide: `../Entwurf_v6/ENTWURF.md`.

| Datei | Inhalt |
|---|---|
| `MoveEye_v6-Test_NN_Name.stl` | ein Teil, schon in Druckrichtung gedreht (mm) |
| `Teile_und_Einkauf_v6.md` | Teileliste, Druckangaben, Einkaufsliste mit Preisen |
| `Montage_v6.md` | kurze Montageanleitung |
| `Pruefung_v6.txt` | Ergebnis von `check6.py` (Kollisionen, Passungen, Wand, Überhang, Bauraum) |

Druckplatten (3MF) und Bilder der Platten liegen nur im Beta-ZIP `MoveEye_Gehaeuse_v6_Beta.zip` (Ordner `Platten/` und
`Bilder/`, dazu `Alu_Klotz/` mit Mass-Tabelle und Zeichnung; Ablage im Repository klein halten); neu erzeugen: im Ordner `Quellcode/v6/` `python3 v6_druck.py platten` und `… bilder <ordner>`.

## Drucken (Bambu Lab X2D, Düse 0,4, Schicht 0,2)

| Nr | Teil | Anz. | Material | Füllung | Stützen | Ausrichtung |
|---|---|---|---|---|---|---|
| 01 | Unterteil | 1 | PETG | 15 %, 3 Wände | nein | offen nach oben, Rückwand glatt |
| 02 | Deckel | 1 | PETG / ASA | 15 %, 3 Wände | **ja**, Baumstützen nur innen unter der Deckelplatte | Laufring und Kragen oben |
| 03 | Drehteller mit Mulde, Schienen 30° und Kabelhaken (neu) | 1 | PETG | 40 %, 4 Wände | nein (Rille, Horn-Tasche, Senkungen als kurze Brücken) | aufrecht, Rille unten |
| 04 | Bügel rechts (Servo-Lasche + rechte Bodenhälfte) | 1 | PETG / ASA (**nicht PLA**) | 40 %, 5 Wände | nein | liegend auf der Rückseite |
| 05 | Bügel links + Mitte (Lager 61800 + 685) | 1 | PETG / ASA (**nicht PLA**) | 40 %, 5 Wände | nein | liegend auf der Rückseite |
| 06 | Kopf 66 × 64 | 1 | PETG / ASA schwarz | 20 % | nein | offene Seite unten |
| 07 | Seitendeckel (Rohr 10) | 1 | PETG / ASA | 40 % | nein | flach |
| 08 | Lampenhalter = Schacht für den Alu-Klotz (Runde 10 / 11) | 1 | **ASA** (Wärme, **nicht PLA**) | 40 %, 4 Wände | nein | auf der Vorderseite (Linsenfenster unten) |
| 10, 11 | Kammklemme Hälfte A, B | je 1 | PETG | 30 % | nein | umgedreht |
| 12 | TPU-Streifen der Kammklemme | 1 | TPU 95A | 100 % | nein | flach |
| 13 | Flachdichtung | 1 | TPU 95A | 100 % | nein | flach |
| 14 | Diffusor Status-LED | 1 | PETG natur | 100 % | nein | Zapfen unten |
| 15 | DS18B20-Käfig | 1 | PETG | 100 % | nein | flach |
| 16 | Innenhalter X1206 | 1 | PETG | 30 % | nein | Füsse unten |
| 17 | Fuss | 4 | TPU oder PETG | 100 % | nein | wie v5 |
| 18 | Halter Wand / Baum | 1 | PETG | 25 %, 4 Wände | nein | Plattform unten |
| 19 | Deckel des Lampenhalters (Status-LED, neu Runde 10) | 1 | **ASA** | 40 %, 4 Wände | **ja**, Baumstützen unter der Platte (Unterseite verdeckt) | Zapfen unten |
| 20 | Lüfterhalter (Lüfter 30 × 30 × 7,5, neu Runde 12) | 1 | **ASA** oder PETG (Wärme, **nicht PLA**) | 100 % | nein | umgedreht: Platte auf dem Bett, alle Stifte oben |
| 21 | Luftkanal (Einlass → Lüfter, neu Runde 12) | 1 | **ASA** oder PETG (**nicht PLA**) | 20 %, 3 Wände | nein (Kanalboden = Brücke 30 mm) | umgedreht: Dach auf dem Bett |

Nr. 09 (Stütze) gibt es nicht mehr. Bügel ab Runde 9 nach der Skizze des Besitzers: drei Laschen, geteilt über der
Pan-Achse (04 rechts, 05 links + Mitte), auf dem neuen Drehteller 03 von unten verschraubt.

Plattenvorschlag: A Unterteil · B Deckel · C Drehteller, Bügel rechts, Bügel links + Mitte, Kopf, Seitendeckel, Käfig · D (ASA)
Lampenhalter, Diffusor, Deckel des Lampenhalters, Lüfterhalter, Luftkanal · E Kammklemme A + B, Innenhalter, 4 Füsse · F (TPU) Streifen, Dichtung · G Halter Wand / Baum.
Alle Teile passen in 220 × 220 mm (grösstes: Halter Wand / Baum ca. 173,5 × 152, Unterteil ca. 165,5 × 149; Werte in `Pruefung_v6.txt`).

## Vor dem Druck nachmessen (sonst passt es nicht)

1. **X1206 mit 4 × 21700:** Höhe Unterkante Akkuhalter -> Oberkante Platine (angenommen 28 mm, Reserve 8 mm: bis 36 mm passt
   ohne Änderung; Moosgummi im Innenhalter gleicht aus), Lage des Pi auf dem X1206 (aus einem Foto geschätzt).
2. **Thermal-90 Camera Module (45 × 22):** Lage der 2 Löcher M2, der Linse (angenommen 7,4 / 10,5 mm ab links / oben) und
   des MX1.25-Steckers (vorne am rechten Ende angenommen).
3. **Lampen ILS PowerStar Ø20:** Durchmesser Stern, **Lochbild (2 × M3, Abstand – im Modell 15 mm übereinander angenommen)**,
   Lage der Lötpads, Höhe Stern (weiss 3,85 / IR 4,2) und Carclo-Linse (10); Alu-Klotz 24 × 15 × 64
   (`../Entwurf_v6/lampe11/Alu_Klotz_Masse.md`) **erst nach dem Nachmessen** fertigen lassen. Teile- / Einkaufsliste und
   Montage sind ab Runde 11 auf den Alu-Klotz nachgezogen.
4. **Lüfter und Pi (Runde 12):** Lage der 2 Kühler-Löcher Ø3 am eigenen Pi 5 (laut Zeichnung je 6 mm innen neben dem
   Befestigungsloch bei microSD / USB-C und dem bei USB 2 / GPIO), Lüfter 30 × 30 × 7,5 mit Lochabstand 24 / Ø3,3 (gehen
   die Löcher ganz durch?), Kabellänge bis FAN. Zuerst nur Teil 20 drucken (ca. 25 Min.) und die Rastung probieren.
5. Camera Module 3 NoIR / Wide: Linsenmitte unter der Oberkante (9,5 mm angenommen).
6. Lager 61800 / 685 und Rohr 10 × 1: Pressitz Ø19,1 / Ø11,1 und Klebespalt Ø10,1 – erst ein Probestück drucken
   (z. B. Teil 05), dann bei Bedarf die Masse in `v6_entwurf.py` (Runde 9) anpassen. Die Lagersitze und Einsatz-Löcher in
   04 / 05 haben ein flaches Tropfen-Dach (liegend gedruckt, ohne Stützen); Lager und Einsatz halten im Kreis darunter.

## Was geprüft ist und was nicht (ehrlich)

Geprüft am Modell (`Pruefung_v6.txt`): Kollisionen über Pan ±90° und Neigung ±70° in 5°-Schritten (bewegte Teile
gegeneinander, gegen Kasten, Kammklemme mit stehenden Kabeln und die Kabelschlaufe), Wandstärke (fein nachgemessen),
Überhänge / Inseln in Druckrichtung, Bohrungen gegen Sollmass, Bauraum.

**Nicht geprüft:** kein Teil gedruckt, nichts zusammengebaut; Lagersitze, Pressitze und Einsätze nur am Modell (Drucker
weichen ab – Probestück); Festigkeit und Steifigkeit nur grob gerechnet; Wärme der Lampen nur gerechnet; Dichtheit (Regen)
nicht getestet; Kabelschlaufe als Bündel Ø7 angenommen; die Masse von X1206, Thermal-90 und Lampen-Lötpads sind aus
Datenblättern und einem Foto geschätzt. Kopf und Seitendeckel sind die v5-Bauart in grösser (66 × 64), der Drehteller ist
wie v5; ihre dünnen Stellen (0,9–1,5 mm an Domen, Kanten und Rippen, siehe Prüfung) sind wie bei v5 und nicht geändert.
