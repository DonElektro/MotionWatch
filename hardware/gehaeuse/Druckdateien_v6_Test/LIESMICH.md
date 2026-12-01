# MoveEye Gehäuse v6 – Druckdateien TEST (Beta)

**Beta – ungetestet, vor dem Druck X1206-Höhe, Thermal-Platine und Lampen nachmessen.**

> **BETA – UNGETESTET.** Noch kein Teil ist gedruckt oder zusammengebaut. **Vor dem Druck nachmessen:**
> **Höhe X1206 mit Akkus**, **Thermal-90-Platine** (Löcher, Linse, Stecker) und **Lampen** (ILS-Stern, Lötpads, Linse).
> Nicht freigegeben; die Freigabe kommt erst als Gehäuse 6.0.0. v5.x und seine Druckdateien bleiben gültig.

Quelle: `../Quellcode/v6/v6_entwurf.py` (Entwurf, Runden 1–8; Runde 8 = Doppelwand-Gabel C) und `../Quellcode/v6/v6_druck.py` (Details für den Druck).
Prüfung: `../Quellcode/v6/check6.py` -> `Pruefung_v6.txt`. Entwurf und Entscheide: `../Entwurf_v6/ENTWURF.md`.

| Datei | Inhalt |
|---|---|
| `MoveEye_v6-Test_NN_Name.stl` | ein Teil, schon in Druckrichtung gedreht (mm) |
| `Teile_und_Einkauf_v6.md` | Teileliste, Druckangaben, Einkaufsliste mit Preisen |
| `Montage_v6.md` | kurze Montageanleitung |
| `Pruefung_v6.txt` | Ergebnis von `check6.py` (Kollisionen, Passungen, Wand, Überhang, Bauraum) |

Druckplatten (3MF) und Bilder der Platten liegen nur im Beta-ZIP `MoveEye_Gehaeuse_v6_Beta.zip` (Ordner `Platten/` und
`Bilder/`; Ablage im Repository klein halten); neu erzeugen: im Ordner `Quellcode/v6/` `python3 v6_druck.py platten` und `… bilder <ordner>`.

## Drucken (Bambu Lab X2D, Düse 0,4, Schicht 0,2)

| Nr | Teil | Anz. | Material | Füllung | Stützen | Ausrichtung |
|---|---|---|---|---|---|---|
| 01 | Unterteil | 1 | PETG | 15 %, 3 Wände | nein | offen nach oben, Rückwand glatt |
| 02 | Deckel | 1 | PETG / ASA | 15 %, 3 Wände | **ja**, Baumstützen nur innen unter der Deckelplatte | Laufring und Kragen oben |
| 03 | Drehteller mit Kabelhaken | 1 | PETG | 30 % | nein | umgedreht (Rille unten) |
| 04 | Gabel mit Arm 1 und Lasche | 1 | PETG | 30 %, 4 Wände | nein | Gabelboden unten |
| 05 | Arm 2 mit Aussenwand (Doppelwand, Lager 61800 + 685) | 1 | PETG / ASA (**nicht PLA**) | 40 %, 5 Wände | **ja**, nur unter Arm 2 und dem Klotz (1,6 mm hoch) | stehend, Steg und Wand unten |
| 06 | Kopf 66 × 64 | 1 | PETG / ASA schwarz | 20 % | nein | offene Seite unten |
| 07 | Seitendeckel (Rohr 10) | 1 | PETG / ASA | 40 % | nein | flach |
| 08 | Lampenhalter | 1 | **ASA** (Wärme, **nicht PLA**) | 40 %, 4 Wände | **ja**, nur in den Becherbohrungen | Aussenplatte unten |
| 10, 11 | Kammklemme Hälfte A, B | je 1 | PETG | 30 % | nein | umgedreht |
| 12 | TPU-Streifen der Kammklemme | 1 | TPU 95A | 100 % | nein | flach |
| 13 | Flachdichtung | 1 | TPU 95A | 100 % | nein | flach |
| 14 | Diffusor Status-LED | 1 | PETG natur | 100 % | nein | Zapfen unten |
| 15 | DS18B20-Käfig | 1 | PETG | 100 % | nein | flach |
| 16 | Innenhalter X1206 | 1 | PETG | 30 % | nein | Füsse unten |
| 17 | Fuss | 4 | TPU oder PETG | 100 % | nein | wie v5 |
| 18 | Halter Wand / Baum | 1 | PETG | 25 %, 4 Wände | nein | Plattform unten |

Nr. 09 (Stütze) gibt es nicht mehr: mit der Doppelwand-Gabel (Variante C, Besitzer 01.12.2026) ist sie Teil von 05.

Plattenvorschlag: A Unterteil · B Deckel · C Drehteller, Gabel, Arm 2 mit Aussenwand, Kopf, Seitendeckel, Käfig · D (ASA)
Lampenhalter, Diffusor · E Kammklemme A + B, Innenhalter, 4 Füsse · F (TPU) Streifen, Dichtung · G Halter Wand / Baum.
Alle Teile passen in 220 × 220 mm (grösstes: Halter Wand / Baum ca. 188,5 × 152, Unterteil ca. 180,5 × 149; Werte in `Pruefung_v6.txt`).

## Vor dem Druck nachmessen (sonst passt es nicht)

1. **X1206 mit 4 × 21700:** Höhe Unterkante Akkuhalter -> Oberkante Platine (angenommen 28 mm, Reserve 8 mm: bis 36 mm passt
   ohne Änderung; Moosgummi im Innenhalter gleicht aus), Lage des Pi auf dem X1206 (aus einem Foto geschätzt).
2. **Thermal-90 Camera Module (45 × 22):** Lage der 2 Löcher M2, der Linse (angenommen 7,4 / 10,5 mm ab links / oben) und
   des MX1.25-Steckers (vorne am rechten Ende angenommen).
3. **Lampen ILS PowerStar Ø20:** Durchmesser Stern, Lage der Lötpads (Kerbe 3 × 2 im Becher), Höhe mit Carclo-Linse (14 mm).
4. Camera Module 3 NoIR / Wide: Linsenmitte unter der Oberkante (9,5 mm angenommen).
5. Lager 61800 / 685 und Rohr 10 × 1: Pressitz Ø19,1 / Ø11,1 und Klebespalt Ø10,1 – erst ein Probestück drucken
   (z. B. Teil 05), dann bei Bedarf `PRESS` in `v6_druck.py` anpassen. Die Lagersitze in 05 haben oben ein flaches
   Tropfen-Dach (druckt ohne Stützen); das Lager hält im Kreis darunter.

## Was geprüft ist und was nicht (ehrlich)

Geprüft am Modell (`Pruefung_v6.txt`): Kollisionen über Pan ±90° und Neigung ±70° in 5°-Schritten (bewegte Teile
gegeneinander, gegen Kasten, Kammklemme mit stehenden Kabeln und die Kabelschlaufe), Wandstärke (fein nachgemessen),
Überhänge / Inseln in Druckrichtung, Bohrungen gegen Sollmass, Bauraum.

**Nicht geprüft:** kein Teil gedruckt, nichts zusammengebaut; Lagersitze, Pressitze und Einsätze nur am Modell (Drucker
weichen ab – Probestück); Festigkeit und Steifigkeit nur grob gerechnet; Wärme der Lampen nur gerechnet; Dichtheit (Regen)
nicht getestet; Kabelschlaufe als Bündel Ø7 angenommen; die Masse von X1206, Thermal-90 und Lampen-Lötpads sind aus
Datenblättern und einem Foto geschätzt. Kopf und Seitendeckel sind die v5-Bauart in grösser (66 × 64), der Drehteller ist
wie v5; ihre dünnen Stellen (0,9–1,5 mm an Domen, Kanten und Rippen, siehe Prüfung) sind wie bei v5 und nicht geändert.
