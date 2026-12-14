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

- Aussen 164 × 243 × 102 mm (passt auf die X2D, 230 × 249; das Teil liegt mit 243 mm in der langen Richtung – 6 mm Luft)
- Volumen 308 cm³ → voll gedruckt ca. 330 g ASA; mit 4 Wänden und 25 % Füllung **ca. 250 g** nach meiner groben Formel.
  Dieselbe Formel ergibt für Teil 18 148 g (angegeben 128 g) → vergleichbar **ca. 215 g**. Gespart: Aussparungen in den
  Streben ca. 50 g, Öffnungen im Boden ca. 30 g; die tieferen Auflagen (Entscheid «B») kosten ca. 25 g mehr.
- **Symmetrisch** zu x = 0 – nur die Löcher im Boden (Lautsprecher, DS18B20, Stativschraube) folgen dem Gerät.
- Wanne: Boden 5 mm, **Rand 10 mm** rundum, 1 mm Luft zum Unterteil, 4 Mulden für die Füsse (Ø14,8, 3 tief)
- **Platte** 6 mm, 32 mm hinter der Rückwand (Spalt), oben bündig mit dem Deckel (z −57,3) – die Transport-Haube passt weiter
- **Fenster 100 × 48 mittig** (x −50 … +50, Ecken R5), darüber **16 mm Steg**, darunter 38 mm.
  Von der Bohrfläche (60 × 40, x −62 … −2) liegen **80 % im Fenster**; der linke Streifen **x −62 … −50 (12 × 40 mm)**
  liegt hinter der Platte bzw. der linken inneren Auflage – dort nur Teile bohren, die nicht weiter als ca. 29 mm herausragen
  (Spalt), oder die Buchsen weiter rechts setzen.
- **Streben 50° zur Platte**, 8 mm dick, mit **Aussparungen** (Rahmen 7 mm, Decken 45°), nach hinten verlängert =
  **zwei Auflagen am Baum** (36 mm hinter der Platte, auch die Auflage hat ein Fenster mit Spitzdach)
- **Zwei innere Auflagen** bei x ±56, **28 mm hoch**, auf ganzer Höhe durchgehend
- **Schlitze 38 × 5** (runde Enden) für das Spannset 35 mm – je einer in der linken und rechten Strebe, direkt vor der Platte
- **Öffnungen im Wannenboden** (92 cm², 6 Stück, Ecken R4, oben Fase 1, unten 0,6): Wasser läuft auch schräg montiert ab.
  Voll bleiben ein Ring von 6 mm um jede Fussmulde, der Streifen der Bandrinne (y −52 … −28), Ringe um Lautsprecher-,
  DS18B20- und Stativloch (auch gespiegelt, damit alles symmetrisch bleibt), 8 mm am Rand und die Rippen x 0 / ±40 hinten.
- **4 Ablauflöcher Ø6** in den Ecken der Wanne (schneiden je eine Mulde an: auch dort kein Wasser); im Spalt ist der Boden offen
- **Gummiband der Haube** (10 mm) quer bei **y −40** (Mitte der Haube): aussen an der Wanne je **zwei Leisten** (2 mm hoch,
  12 mm Platz dazwischen), unter dem Boden eine **Rinne** 12 × 1,2 mm quer über die ganze Breite. Die Streben enden vorne
  bei y −51, damit das Band frei am Rand hinunterläuft (keine Aussparung im Bandbereich).
- Wie Teil 18: Loch für die Schraube 1/4" in die Stativmutter, Loch Ø42 unter dem Lautsprecher, Öffnung unter dem DS18B20
- Rundungen: Aussenkanten R3 (Rand R1,4, Leisten R0,7), Innenecken R2, Fensterecken R5, Schlitze / Löcher rund, auf dem
  Druckbett Fase 0,6

## Drucken

- **ASA** (draussen, Sonne), 4 Wände, 25 % Füllung, Schicht 0,2. PETG geht auch, wird in der Sonne aber eher weich.
- Liegt so, wie es am Baum hängt: **Boden auf dem Bett, keine Stützen.**
- Brücken: die Oberkante des Fensters (**100 mm**, ca. 460 mm²; darf etwas durchhängen, die Unterseite sieht man nicht) und
  die Decke der Rinne unter dem Boden (ca. 10 mm breit). Sonst nur die Bögen oben in den Schlitzen (R2,5) und
  Rundungs-Spitzen (ca. 160 mm²). Die Aussparungen in den Streben haben Decken mit 45° bzw. ein Spitzdach.
- Teil 18 ist in v6 mit PETG angegeben; für draussen ist ASA besser (beide Halter).

## Montage am Baum

1. Spannset (Gurt 35 mm) um den Stamm legen, Ratsche / Schloss vorne seitlich.
2. Beide Enden **aussen an den Auflagen entlang** nach vorne führen und durch die **Schlitze in den Streben** in den Spalt
   zwischen Platte und Gerät fädeln: Gurtweg = um den Stamm → Schlitz links → **im Spalt quer** → Schlitz rechts → um den Stamm.
3. Halter an den Stamm ziehen, bis die Auflagen satt anliegen. Dünne Bäume (Ø15–30 cm) liegen auf den **inneren** Auflagen,
   dicke (Ø50 cm, Wand) auf den **äusseren**, bei ca. Ø40 cm liegen alle vier an. Die Platte berührt den Baum nie
   (gerechnet: Ø15 cm 5,3 mm Luft, Ø30 17,8, Ø50 23,6, Wand 35,6 mm).
4. Gerät von oben in die Wanne stellen: die vier Füsse fallen in die Mulden. Wie bei Teil 18 von unten die Schraube 1/4"
   durch den Boden in die Stativmutter drehen (Boden gleich dick wie bei Teil 18: 5 mm → dieselbe Schraube).
5. Transport: Haube aufsetzen, Gummiband (10 mm) quer über die Mitte der Haube, an beiden Seiten zwischen den Leisten hinunter
   und unten durch die Rinne – so halten Haube, Gerät und Halter zusammen. Das Band liegt dabei auch über den beiden
   Lüftungs-Regendächern an den Seiten (nur beim Transport).
6. Kabel aus der Rückwand (Bohrfläche) gehen durch den Spalt nach oben oder durchs Fenster. Stecker dürfen bis ca. 29 mm
   aus der Rückwand ragen (dort liegt der Gurt).

![Gurtweg](Halter_hinten_4_Gurtweg.png)

## Schwenkbereich einstellen

Ab MoveEye 4.89.0 über den Servo-Typ (das alte Feld «Schwenk-Servo: Drehbereich» ist ab 4.90.1 ausgeblendet):
- Servo-Typ «FeeTech FT90M 280°» wählen (**Einstellungen › Kopf › Servo-Typ**)
- «Schwenk-Grenze: max. Grad aus der Mitte» = **135** (oder etwas weniger, wenn der Stamm am Rand noch ins Bild ragt)
- Die Mitte (Pan 50 %) muss **nach vorne** zeigen (weg vom Baum). Der tote Bereich liegt dann hinten beim Stamm.

![Am Baum von oben](Halter_hinten_3_am_Baum_von_oben.png)

## So testest du

1. Nur den Halter drucken (ASA, ohne Stützen) und die Brücke oben am Fenster anschauen.
2. Gerät ohne Schraube in die Wanne stellen: Füsse in den Mulden, rundum ca. 1 mm Luft, nichts klemmt; Haube aufsetzen und
   das Gummiband durch Leisten und Rinne legen – hält alles zusammen, rutscht das Band nicht weg?
3. Mit dem Spannset an einen Baum (oder Pfosten) ziehen: liegt er nur auf den Auflagen? Am Gerät rütteln – wackelt es?
4. In MoveEye Servo-Typ «FeeTech FT90M 280°» wählen, Grenze 135 einstellen und ganz nach links / rechts schwenken: sieht die Kamera den Stamm?
   Bei Regen schräg montiert: läuft das Wasser aus den Ecken ab?

## Nicht getestet

- Nichts gedruckt, nichts am Baum. Alle Werte gerechnet am vereinfachten 3D-Modell (gehaeuse_v6_beta.glb).
- Brücke 100 mm in ASA (Durchhang), Passung der Mulden (Ø14,8 für Füsse Ø14), Rand 1 mm Luft.
- Festigkeit nur grob: Gerät 1,2 kg (Schätzung ca. 1,0 kg) × 5 = 59 N → Biegung in der Strebe an der Platte ca. 0,24 MPa,
  im Bereich der Aussparung ca. 1,5 MPa, quer zu den Schichten ca. 0,04 MPa (ASA ca. 35 / 15 MPa). Das Spannset muss gegen
  Kippen ca. 140 N halten (beide Seiten zusammen, Faktor 5 schon drin) – jede Ratsche schafft das. Boden: der Ring um
  eine Fussmulde ca. 2,9 MPa (Boden mit Öffnungen trägt kaum, das Gerät steht auf den Füssen direkt am Rand). Wie fest man das Spannset anziehen darf, ist nicht geprüft.
- Gummiband: Lage, Spannung und ob die 2-mm-Leisten reichen, nicht ausprobiert.
- Wasser bei schräger Montage: nur die Lage der Löcher ist gerechnet, nicht ausprobiert.
- Dass der Stamm bei Grenze 135° nicht ins Bild kommt: hängt vom Bildwinkel der Kamera ab – ausprobieren.
