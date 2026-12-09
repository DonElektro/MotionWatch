# MoveEye v6 – Halter «hinten» (Baum / Wand) – Entwurf, ungetestet

Stand 09.12.2026. Noch **nicht gedruckt und nicht am Baum ausprobiert**. Noch nicht in den Bau-Infos / der Werkstatt
eingebunden (Vorschlag dafür: `bau_eintrag_vorschlag.json`).

Das Gerät steht in einer Wanne, die **Rückwand zeigt zum Baum**. Der tote Bereich (90°) des Schwenkbereichs von 270°
(±135° um vorne) zeigt so zum Stamm – die Kamera kann den ganzen übrigen Bereich nutzen, der Baum kommt nicht ins Bild.
Der heutige Halter (Teil 18 «Halter Wand / Baum», Befestigung an der Seite) bleibt als Variante **«seitlich»** wählbar.

![Ansichten](Halter_hinten_1_Ansichten.png)

## Dateien

| Datei | Inhalt |
|---|---|
| `MoveEye_v6_Halter_hinten.stl` | das Teil, liegt schon in Druckrichtung (Boden unten) |
| `MoveEye_v6_Halter_hinten_Platte_H.3mf` | Druckplatte (Teil in der Mitte des Betts) |
| `Halter_hinten_1_Ansichten.png` … `_4_Gurtweg.png` | Vorschaubilder |
| `Pruefung_Halter_hinten.json` / `.txt` | Prüfwerte (aus `halter_hinten_pruefen.py`) |
| `bau_eintrag_vorschlag.json` | Felder für bau.json / v6_beta.json, Texte de / en / fr / it / rm |

Quelle: `hardware/gehaeuse/Quellcode/v6/halter_hinten.py` (Geometrie, STL, 3MF) und `halter_hinten_pruefen.py` (Prüfungen,
Bilder). Neu erzeugen: `python3 halter_hinten.py --bilder`, prüfen: `python3 halter_hinten_pruefen.py [--haube haube.stl]`.

## Masse

- Aussen 164 × 234 × 102 mm (passt auf die X2D, 230 × 249; das Teil liegt mit 234 mm in der langen Richtung)
- Volumen 373 cm³ → voll gedruckt ca. 400 g ASA; mit 4 Wänden und 25 % Füllung **ca. 280 g** (grob geschätzt), Druckzeit grob 12–15 h
- Wanne: Boden 5 mm, **Rand 10 mm** rundum, 1 mm Luft zum Unterteil, 4 Mulden für die Füsse (Ø14,8, 3 tief)
- **Platte** 6 mm, 32 mm hinter der Rückwand (Spalt), oben bündig mit dem Deckel (z −57,3) – die Transport-Haube passt weiter
- **Fenster 100 × 48** (Ecken R5), darüber **16 mm Steg**, darunter 38 mm; die Bohrfläche (60 × 40, hinten links) liegt ganz darin
- **Streben 50° zur Platte**, 8 mm dick, nach hinten verlängert = **zwei Auflagen am Baum** (26 mm hinter der Platte)
- **Zwei innere Auflagen**, 80 mm auseinander, **15 mm hoch** (die linke ist am Fenster unterbrochen)
- **Schlitze 38 × 5** (runde Enden) für das Spannset 35 mm – je einer in der linken und rechten Strebe, direkt vor der Platte
- **4 Ablauflöcher Ø6** in den Ecken der Wanne (schneiden je eine Mulde an: auch dort kein Wasser); im Spalt ist der Boden offen
- Wie Teil 18: Loch für die Schraube 1/4" in die Stativmutter, Loch Ø42 unter dem Lautsprecher, Öffnung unter dem DS18B20
- Rundungen: Aussenkanten R3 (Rand R1,4), Innenecken R2, Fensterecken R5, Schlitze / Löcher rund, auf dem Druckbett Fase 0,6

## Drucken

- **ASA** (draussen, Sonne), 4 Wände, 25 % Füllung, Schicht 0,2. PETG geht auch, wird in der Sonne aber eher weich.
- Liegt so, wie es am Baum hängt: **Boden auf dem Bett, keine Stützen.**
- Brücke: die Oberkante des Fensters ist eine **Brücke von 100 mm** (ca. 460 mm²). Sie darf etwas durchhängen – die Unterseite
  sieht man nicht. Sonst nur die Bögen oben in den Schlitzen (R2,5) und Rundungs-Unterseiten (ca. 70 mm²).
- Teil 18 ist in v6 mit PETG angegeben; für draussen ist ASA besser (beide Halter).

## Montage am Baum

1. Spannset (Gurt 35 mm) um den Stamm legen, Ratsche / Schloss vorne seitlich.
2. Beide Enden **aussen an den Auflagen entlang** nach vorne führen und durch die **Schlitze in den Streben** in den Spalt
   zwischen Platte und Gerät fädeln: Gurtweg = um den Stamm → Schlitz links → **im Spalt quer** → Schlitz rechts → um den Stamm.
3. Halter an den Stamm ziehen, bis die Auflagen satt anliegen. Dünne Bäume (Ø15–30 cm) liegen auf den **inneren** Auflagen,
   dicke (Ø50 cm, Wand) auf den **äusseren**, bei ca. Ø40 cm liegen alle vier an. Die Platte berührt den Baum nie
   (gerechnet: mindestens 4,5 mm Luft bei Ø15 cm).
4. Gerät von oben in die Wanne stellen: die vier Füsse fallen in die Mulden. Wie bei Teil 18 von unten die Schraube 1/4"
   durch den Boden in die Stativmutter drehen (Boden gleich dick wie bei Teil 18: 5 mm → dieselbe Schraube).
5. Kabel aus der Rückwand (Bohrfläche) gehen durch den Spalt nach oben oder durchs Fenster. Stecker dürfen bis ca. 29 mm
   aus der Rückwand ragen (dort liegt der Gurt).

![Gurtweg](Halter_hinten_4_Gurtweg.png)

## Schwenkbereich einstellen

Nichts Neues nötig – die Grenzen stehen schon in den Einstellungen: **Einstellungen › Kamera / Servos**
- «Schwenk-Servo: Drehbereich (Grad: 180, 270 oder 360)» = **270**
- «Schwenk-Grenze: max. Grad aus der Mitte» = **135** (oder etwas weniger, wenn der Stamm am Rand noch ins Bild ragt)
- Die Mitte (Pan 50 %) muss **nach vorne** zeigen (weg vom Baum). Der tote Bereich liegt dann hinten beim Stamm.

![Am Baum von oben](Halter_hinten_3_am_Baum_von_oben.png)

## So testest du

1. Nur den Halter drucken (ASA, ohne Stützen) und die Brücke oben am Fenster anschauen.
2. Gerät ohne Schraube in die Wanne stellen: Füsse in den Mulden, rundum ca. 1 mm Luft, nichts klemmt; Haube aufsetzen – passt sie?
3. Mit dem Spannset an einen Baum (oder Pfosten) ziehen: liegt er nur auf den Auflagen? Am Gerät rütteln – wackelt es?
4. In MoveEye Drehbereich 270 / Grenze 135 einstellen und ganz nach links / rechts schwenken: sieht die Kamera den Stamm?
   Bei Regen schräg montiert: läuft das Wasser aus den Ecken ab?

## Nicht getestet

- Nichts gedruckt, nichts am Baum. Alle Werte gerechnet am vereinfachten 3D-Modell (gehaeuse_v6_beta.glb).
- Brücke 100 mm in ASA (Durchhang), Passung der Mulden (Ø14,8 für Füsse Ø14), Rand 1 mm Luft.
- Festigkeit nur grob: Gerät 1,2 kg (Schätzung ca. 1,0 kg) × 5 = 59 N → Biegung in der Strebe ca. 0,24 MPa, quer zu den
  Schichten ca. 0,04 MPa (ASA ca. 35 / 15 MPa). Das Spannset muss gegen Kippen ca. 130 N halten (beide Seiten zusammen,
  Faktor 5 schon drin) – jede Ratsche schafft das. Wie fest man das Spannset anziehen darf, ist nicht geprüft.
- Wasser bei schräger Montage: nur die Lage der Löcher ist gerechnet, nicht ausprobiert.
- Dass der Stamm bei Grenze 135° nicht ins Bild kommt: hängt vom Bildwinkel der Kamera ab – ausprobieren.
