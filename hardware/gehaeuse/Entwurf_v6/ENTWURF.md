# Gehäuse v6 – erster grober Entwurf (30.11.2026)

**Nur ein Entwurf zum Ansehen.** Kein Release, keine Druckdatei, `bau.json` und alle Bau-Infos bleiben bei 5.4.0.
v5.x ist unverändert. Quelle: [`../Quellcode/v6/v6_entwurf.py`](../Quellcode/v6/v6_entwurf.py) (nutzt v5 / v52 / pantilt nur lesend).

> Name: Im Archiv gibt es schon ein altes «PanTilt v6» (22.10.2026, ältere Linie). «v6» ist hier nur ein Arbeitsname.

Bilder neu: im Ordner `Quellcode/v6/` `V6_OUT=<ordner> python3 v6_entwurf.py bilder` (ca. 3½ Min.).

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
