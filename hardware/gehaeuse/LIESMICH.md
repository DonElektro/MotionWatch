# MoveEye Gehäuse

> **Ab Gehäuse 6.0.0 ist v6 der Standard** (Auftrag des Besitzers 07.12.2026, Plan: [docs/v6_Standard_Plan.md](../../docs/v6_Standard_Plan.md)).
> **Ab 08.12.2026 wird nur noch v6 angeboten** (MoveEye und Simulator «Bauen», Bausatz); `bau.json` «gehaeuse_standard.aeltere.angeboten» = false.
>
> | Gehäuse v6 (Standard) | Wo |
> |---|---|
> | Teile, Platten, Einkauf (eine vollständige Liste je Paket: Grundliste ohne «einkauf_ohne» + v6-Zeilen), Montage, Nachmessen (5 Sprachen) | [simulator3d/inhalte/gehaeuse/v6_beta.json](../../simulator3d/inhalte/gehaeuse/v6_beta.json) (`bau.json` «gehaeuse_standard» zeigt dorthin) |
> | Parametrisches Modell v6 (Python, Runde 12) | [Quellcode/v6/](Quellcode/v6/) |
> | Druckdaten (STL, Platten 3MF, Anleitungen, Alu-Klotz) | ein ZIP: [../gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip](../gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip), Release `geh6-beta-N`; im Bausatz `2_MoveEye_v6_Druck_X.Y.Z/` |
>
> **Noch kein Teil von v6 ist gedruckt:** vor dem Druck X1206-Höhe, Thermal-90-Platine, Lochbild der LED-Sterne und die
> Kühler-Löcher am Pi nachmessen. Elektronik, Verkabeln, Software, Inbetriebnahme, Fehlersuche und Wartung gelten für v6 und 5.4
> gleich (bau.json).
>
> Alles darunter (ab «Gehäuse v5.1») beschreibt das **ältere Gehäuse 5.x** (v5.1 / v5.2 / v5.3, Stand 5.4.1): die Dateien bleiben
> im Repository (Quelle, Druckdateien, `bau.json` als Grundliste der Elektronik), werden aber nicht mehr angeboten.

## Gehäuse v7 Beta-4 (02.01.2027) – BETA, ungetestet, noch nicht gedruckt

> **v6 bleibt der Standard und Byte für Byte gleich.** v7 Beta ist eine eigene Linie daneben (Besitzer 14.12.2026 19:16: «… landet als
> Beta Version d.h. das jetzige Modell bleibt nach wie vor auf der Homepage»). Beta-1 (geh7-beta-1, 14.12.2026) war ohne Regenhaube 42.
> **Beta-2** (geh7-beta-2, Besitzer 15.12.2026 08:45 / 09:16) = mit **Regenhaube 42** + **U-Teil vorne 45** (Form `beta7_haube.py`,
> Endfassung 08:41): Gummiband 10 mm in zwei Bandhaken mit Mulde, 4 Kunststoffschrauben 3 × 10 nur zwischen U-Teil und Haube –
> weiterhin **ohne Dome / Schrauben am Unterteil** (Besitzer 14.12.2026 22:21: nie freigegeben).
> **Beta-3** (Freigabe Besitzer 29.12.2026 23:58): Verbesserungen aus der Untersuchung von Beta-2, alles gerechnet, nichts gedruckt (Liste unten).

**Änderungen in Beta-4** (freigegeben, Nr. gehaeuse-6; v6, Kopf, Regenhaube 42 und Aussenmasse bleiben)

- **Ladebuchse:** Loch Ø 12 hinten links (y 18 / z 49, ab linker Wand innen und Boden aussen) für den Hohlstecker 5,5 / 2,1, darüber die kleine **Regenhaube 43** in neuer Form: 27 × 38 × 22 mm,
  oben mit 2 × M3 in Kernlöcher Ø 2,5 geschraubt, Ausschnitt für den geraden Stecker. Die alte Form mit seitlichem Flansch ragte hier über die Gehäusekante und lag auf der Lade-LED.
- **Lade-LED:** Öffnung Ø 5,2 (y 42 / z 49) mit Halter innen, Fase aussen für klares Silikon und Tropfnase darüber.
- **SSD-Karte mit zwei Lüftern** (noch nicht gekauft, alle Masse **angenommen**): Der Pi sitzt 7 mm tiefer (Abstandhalter 11 statt 18 mm), über ihm sind 29 mm bis zum Dreh-Servo frei (verlangt 28).
  Beide Kamera-Flachkabel laufen zwischen Pi und Karte, das der Kopfkamera nach hinten und hoch zur Klemme (im Gehäuse rund 120 mm wie bisher).
- **Lüftung:** Lüfterhalter 20 und Luftkanal 21 entfallen in v7 (v6 behält sie). Einlass rechts 15 mm tiefer, seine Haube ist 2,3 mm flacher, damit der Halter 18 (seitlich) daneben Platz hat. Auslass links unverändert.
- **Folientastatur 1 × 4** hinten unten: Mulde 71 × 21 × 1 mm (y 10 … 80, z 8,5 … 28,5), Schlitz 15 × 4 mm hinter ihrer oberen Kante, Verlängerung mit 5 Adern zu GPIO 25 / 20 / 21 / 19 und GND.
- **Erst nach dem Nachmessen drucken:** SSD-Karte, Ladebuchse, Folientastatur und Lade-LED sind im Modell angenommen. Ob die Lüfter nach Temperatur laufen, klärt sich mit der Karte.

**Änderungen in Beta-3**

- **Kamera:** Weitwinkel 12° nach **unten** (v6 und Beta-2: nach oben), 2,5 mm weiter innen, neue Dome; Tablar K2 mit Soundkarte 9 mm nach hinten.
- **Halt:** Schlitzende der Bandhaken 42 gerundet und Wand dort dicker, Front und Ecken des U-Teils 45 dicker.
- **Passung:** Deckelfuge 0,3 mm rundum, Kammklemme 10 / 11 und Dichtung 13 mit engeren Ecken (nur zusammen mit Deckel 02 der Beta-3), Mulden im
  U-Teil 45 für die Deckelschrauben, breitere Lippen am Innenhalter 16, Rippe der Transporthaube 34 1 mm kürzer.
- **Druck:** Rippen unter den Lüftungshauben; 07 und 42 **mit Stützen**; 08 auf der Rückseite, 43 auf dem Dach liegend (beide ohne Stützen).
- **Montage:** X1206 mit Innenhalter aussen vormontieren, Schrauben **M3 × 8**, die Schraube bei (40 / 10) durch das Loch Ø 10 im Tablar K3;
  **Kabelschlaufe rund 230 mm und ±140° ohne Regenhaube** (steht als Bogen hinter dem Kopf), mit Regenhaube wie bisher 190 mm und höchstens
  **±105°** (reicht bis rund 108°). Kopf bis Haken rund 80 mm. Das 500-mm-Kamerakabel läuft im Gehäuse neu auf
  dem kurzen Weg (rund 120 statt 162 mm, vor dem Luftkanal hoch): so bleiben rund 28 mm Reserve, vorher fehlten 13 mm. Nur gerechnet, nicht gemessen.
- **Listen:** Schraubenliste vollständig, 4 Abstandhalter unter dem Pi (18 mm, angenommen), Weitwinkel-Kamera mit M2 × 4.

| Was | Wo |
|---|---|
| Quelle der Teile | [Quellcode/beta7/](Quellcode/beta7/) (`beta7_teile.py`, `beta7_transport.py`, `beta7_haube.py` (42, 45); Paket `beta7_paket.py`, Prüfung `beta7_pruefen.py`) |
| Teile, Platten, Einkauf, Montage, Nachmessen (5 Sprachen) | [simulator3d/inhalte/gehaeuse/v7_beta.json](../../simulator3d/inhalte/gehaeuse/v7_beta.json) |
| Druckdaten (STL, 12 Platten 3MF für den X2D – Platte K Regenhaube auf dem ganzen Bett einer Düse –, Anleitungen, Bilder, Prüfung) | ein ZIP: [../gehaeuse_v7_beta/MoveEye_Gehaeuse_v7_Beta.zip](../gehaeuse_v7_beta/MoveEye_Gehaeuse_v7_Beta.zip), Release `geh7-beta-N` (Workflow «Gehäuse v7 Beta», `geh7_beta.yml`) |
| Werkstatt | MoveEye (ab 4.91.0, Beta-2 ab 4.95.0) und Simulator (ab 3.102.0, Beta-2 ab 3.104.0): Bauen → oben «v7 Beta (ungetestet)» – alle Knöpfe wie v6, dazu «Regenhaube» (42, 45, Gummiband; höchstens eine Haube aufs Mal), «Platte zusammenstellen» mit den v7-Teilen |
| Werkzeug | `python3 werkzeuge/gehaeuse_v7_beta.py --modell / --paket / --pin / --daten / --pruefen` |

- **Neu gegenüber v6:** Lüftung seitlich als Z-Labyrinth mit Edelstahl-Gaze und 2 Abtropflöchern (Einlass seit Beta-4 15 mm tiefer, 20 / 21
  entfallen), Tropfleiste Stirnwand, Tropfnase über dem Taster, Taster PSW fest an der Rückwand (Rohr, 24 mm, Höhe 33 mm = 30 gemessen +
  3 Moosgummi, Annahme), K1–K4 + Dome der Deckel-Einsätze fest im Unterteil (38–41 entfallen), Innenhalter 16 mit RJ45 / USB-A frei, Käfig 15 kürzer, Kopf 06
  + Seitendeckel 07 für SG90, Deckel 02 für FT90M (Dreh-Adapter entfällt), Transporthaube 34 Beta ohne Laschen (vorne 1,5 mm kürzer;
  vorderen TPU-Streifen 1,5 mm schmaler zuschneiden), Regenhaube klein 43 (seit Beta-4 über der Ladebuchse), Taster-Stopfen 44; Beta-2: Regenhaube 42 +
  U-Teil 45 (Montage-Schritte 23 / 24).
- **Spezialteile (provisorisch)** bleiben, bis v7 der Standard ist (Fragebogen 21:44).
- **Nachmessen:** `Nachmessen_v7_Beta.md` im ZIP (Taster-Höhe, Moosgummi, Rastmasse, PETG-Brücken, Halt der Gaze, X1206, Gummiband rechts,
  Seitendeckel 07 Stützen lösen, Abstandhalter Pi, Servos FT90M / SG90 …; Beta-2: Bandzug, Schraubhalt PETG, U-Teil im Wärmebild bis ca. 8° bei Neigen −20°,
  Lampe weiss bei +5° ca. 3,6° angeschnitten, Lichtkegel der Lampen angenommen).
- **3D-Modell mit allen Komponenten (29.12.2026):** Bauteile, Anschlüsse, Schrauben, Einsätze und Kabel aus `Quellcode/beta7/beta7_komp_a.py` und
  `beta7_komp_b.py`; in `gehaeuse_v7_beta_modell.json` je Teil `art` (verbaut, anschluss, geplant, kleinteil, kabel), `masse` und `lage` (woher), weitere
  Farben eines Bauteils als `teil_von`. Druckteile damals unverändert. Befunde (in Beta-3 zum Teil umgesetzt): [Dokumente/Umbauliste_v7_Komponenten.md](Dokumente/Umbauliste_v7_Komponenten.md).
- **Kabel am Kopf, die sich mitbiegen (30.12.2026):** gerechnet in [Quellcode/beta7/beta7_kabel.py](Quellcode/beta7/beta7_kabel.py) (`--pruefen`), Tabellen und
  Netze in `simulator3d/inhalte/gehaeuse/kabel_v7.json`, gezeichnet im Simulator von `simulator3d/scripts/gehaeuse_kabel.gd` (Test
  `werkzeuge/werkstatt_kabel_test.gd`). Nach jedem `--modell` neu rechnen. Mit Regenhaube wird die kurze Schlaufe über ±108° rot.
- **Prüfung (gerechnet):** alle Teile passen aufs X2D-Bett; ohne Regenhaube Kopf FT90M ±140° / ±70° ohne neue Überschneidung gegenüber v6;
  Innenhalter frei von RJ45 / USB-A. K4 (PAM8403) überschneidet das Platinenmodell um 19 mm³: das Modell ist ein 6 mm hoher Kasten, die Platine selbst (1,6 mm) passt.
  Ab Beta-3 meldet `beta7_pruefen.py` auch geerbte Fehler, getrennt nach «NEU» und «SCHON IN V6».

## Pinout und Stromlaufplan Pi 5 (Gehäuse 6.3.2, 12.12.2026)

- **Pinout** des 40-Pin-Steckers mit allen Bauteilen: [Dokumente/Verkabelung/MoveEye_Pinout_Pi5.jpg](Dokumente/Verkabelung/MoveEye_Pinout_Pi5.jpg)
- **Stromlaufplan** (Ladebuchse → Sicherung → X1206 → Pi, 5-V-Schiene, 3,3 V, Signale): [Dokumente/Verkabelung/MoveEye_Stromlaufplan.jpg](Dokumente/Verkabelung/MoveEye_Stromlaufplan.jpg)
- Erklärung und offene Punkte: [Dokumente/Verkabelung/LIESMICH.md](Dokumente/Verkabelung/LIESMICH.md); neu zeichnen mit
  `python3 Dokumente/Verkabelung/pinout_pi5.py` und `…/stromlaufplan.py` (Daten wie `bau.json` → `verkabelung`).
- **Zusatztasten 1–4** (ab MoveEye 4.79.0, Gehäuse 6.3.3): GPIO 25 / 20 / 21 / 19 (Pin 22 / 38 / 40 / 35) je gegen GND (z. B. Pin 39), interner Pull-up; 1×4-Folientastatur: gemeinsame Leitung an GND (`bau.json` → `verkabelung` «zusatztasten»).
- Gehäuse 6.3.4 (13.12.2026): Pinout und Stromlaufplan zeigen die Zusatztasten ab Werk (Taste 1–4 = GPIO 25 / 20 / 21 / 19).
- **OFFEN:** Wert der Lampen-Vorwiderstände (je nach LED). **Geklärt (13.12.2026):** Wärmebild-Kabel 10-pol. von der RESET-Taste her: RESET, READY, SDA, SCL, SS, CLK, MISO, MOSI, GND, VCC; Wärmebild I2C 0x40 per Lötbrücke – nie 0x41 (PCA9685).
- In der Werkstatt von MoveEye / Simulator (ab MoveEye 4.85.0 · Sim 3.98.0): «Bauen» → Verkabeln, Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan», darunter «Offen».

## Spezialteile (provisorisch), Platte «Zusatzteile» und Nachträge (Gehäuse 6.3.6, 13.12.2026; bis 6.3.5 «Nachrüsten»)

- **Spezialteile (provisorisch):** Taster-Führung + Stopfen, Kopf + Seitendeckel SG90, Dreh-Servo-Adapter 2,5 mm, Klebehalter K1–K4 –
  [Dokumente/Nachruesten/](Dokumente/Nachruesten/LIESMICH.md); in der Werkstatt unter Drucken → «🔧 Spezialteile (provisorisch)».
  Kommen später fest ins Gehäuse (entfallen mit der Gehäuse-Beta). Alle zusammen: Druckplatte **«Zusatzteile»**
  (`Dokumente/Nachruesten/MoveEye_Platte_Zusatzteile_X2D.3mf`, Bambu X2D). Im Bausatz: Ordner `Spezialteile_provisorisch`.
- **Platte zusammenstellen** (Werkstatt, Drucken): beliebige Druckteile v6 + Spezialteile anhaken → 3MF für den X2D (MoveEye) bzw. an DruckStudio.
- **Servos SG90 / FT90M:** Masse A–H in [Dokumente/Servos/](Dokumente/Servos/LIESMICH.md) und `bau.json` → `servos`.
- **Gesammelte Nachträge** für eine spätere Gehäuse-Version (gesammelt, nicht umgesetzt): [Dokumente/Gehaeuse_Nachtraege.md](Dokumente/Gehaeuse_Nachtraege.md)

## Transport-Haube v6 (Gehäuse 6.2.0, 09.12.2026) – Nicht getestet

> **Noch nicht gedruckt und nicht erprobt.** Testdruck 1 nach den Entscheiden des Besitzers vom 09.12.2026: Haube aus einem
> Stück, oben R 10 mm abgerundet (keine scharfen Kanten), Rand greift unten übers Gehäuse (Verdrehsicherung im Rucksack),
> PETG + TPU-Streifen, Gummiband ca. 10 mm quer darüber, vorne Kamera und Öffnungen frei, hinten mehr Luft fürs Kabel,
> Stopfen mit Griffmulde, Wand 2,0 mm. **2. Runde (09.12.2026):** Band in der Mitte der Haube, Laschen als Brücke übers Regendach
> des Lüfters (beidseits gleich).

| Nr | Teil | Material | Druck |
|---|---|---|---|
| 34 | Haube (ein Stück, mit Laschen) | PETG | Dach unten, ohne Stützen, ca. 158 × 173 × 145 mm, ca. 207 cm³ ≈ 260 g |
| 35 | Stopfen fürs Sichtfenster, mit Griffmulde | PETG | Flansch unten |
| 36 | TPU-Streifen 4 × (2 × 149 mm, 2 × 121 mm), 7,2 × 1,2 mm | TPU 95A | flach |

- **Was sie macht:** Kopf, Lampenschacht und Bügel-Laschen bleiben in Grundstellung; Rippen von oben sperren Neigen und
  Schwenken (gerechnet nach ca. 2–3°). Der Rand greift ca. 6,7 mm übers Unterteil (0,6 mm Luft + TPU-Streifen), darum verdreht
  und verrutscht nichts. Hinten fällt die Schräge mit 50° bis über die Kammklemme ab; hinter dem Kopf keine Rippen, damit das
  Kabel frei ist (über dem Kabelbogen ca. 35 mm Luft, Bogen geschätzt). Das Gummiband läuft quer über die Mitte der Haube
  (y −40): auf dem Dach in einer Rille (12 × 2 mm, darunter das Dach innen 2 mm dicker), an den Seiten zwischen zwei runden
  Leisten hinunter, unter dem Rand über je eine Lasche (2 mm, bis z −90, Innenfläche |x| 75) und unter dem Boden durch. Die
  Lasche rechts hält das Band vom Regendach des Lüfter-Einlasses fern (gemessen bis x 73,0 bei z −71,7 … −73,7), links ist sie
  gleich (Lüftungsschlitze bleiben frei). Vorne bleiben Weitwinkel,
  IR-Modul, PIR, Mikrofon und Lautsprecher frei (Rand 7 mm über der höchsten Öffnung); das Sichtfenster für Kamera und Wärmebild
  deckt der Stopfen 35 ab.
- **Montage:** TPU-Streifen innen unten in den Rand kleben · Kopf in Grundstellung (Transportmodus) · Haube senkrecht von oben
  aufsetzen, bis sie auf den 10 Klötzen auf dem Deckel aufliegt · Stopfen eindrücken (abnehmen an der Griffmulde) · Gummiband
  quer über die Mitte in die Rille, seitlich zwischen den Leisten, über die Laschen, unter dem Boden durch · vor dem Einschalten abnehmen.
- **Gerechnet:** keine Kollision mit dem v6-Modell (kleinste Luft Bügel links 0,6 mm, Kopf 0,8 mm), Sperre nach 2–3°; Laschen
  2,0 mm vom Regendach (links 2,6 mm vom Unterteil); senkrecht von oben aufsetzbar, nichts bleibt hängen (die vorderen
  Auflage-Klötze liegen dafür bei x ±60); überhängend nur die Rundung am Bett (erste ~3 mm), die Rille (12 mm Brücke) und die
  Fensterkante (55 mm Brücke).
- **Nicht getestet / geschätzt:** Höhe des Kabelbogens, Spiel der Sperre, Rastnasen des Stopfens (0,45 mm), Fensterkante
  (Brücke), Gewicht und Druckzeit.
- **Dateien:** im Beta-ZIP [../gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip](../gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip)
  (Release `geh6-beta-6`): `STL/MoveEye_v6-Test_34_Haube.stl`, `…_35_Stopfen.stl`, `…_36_TPU_Streifen_4x.stl`,
  `Platten/MoveEye_v6-Test_Platte_H_Haube_PETG.3mf`, `…_Platte_I_Haube_TPU.3mf`, Anleitung `LIESMICH_Haube_v6.md`, Bilder.
  Daten (Teile, Platten, Montage-Schritt 19, 5 Sprachen): [v6_beta.json](../../simulator3d/inhalte/gehaeuse/v6_beta.json).
- **Quelle und Prüfung** im Ordner [Quellcode/v6/](Quellcode/v6/): `haube6.py` (STL), `haube6_check.py` (Kollision, Sperre,
  Abstand der Laschen, Aufsetzen von oben), `haube6_druck.py` (Druckrichtung, Überhänge, Druckdateien 34 / 35 und Platte H). Ins 3D-Modell der Werkstatt: `python3 werkzeuge/gehaeuse_v6_beta.py --haube`
  (nur Haube + Stopfen neu, alle anderen Teile bleiben). In der Werkstatt (MoveEye und Simulator) sind Haube und Halterung
  (Halter Wand / Baum, Teil 18) ab Werk ausgeblendet: Knöpfe «Haube» und «Halterung» bei den Ansicht-Knöpfen.

## Halter «hinten» v6 (Teil 37, Gehäuse 6.2.0, 09.12.2026) – Nicht getestet

> **Noch nicht gedruckt und nicht am Baum ausprobiert.** Entscheid des Besitzers 09.12.2026: «Beide anbieten» – neu
> **«hinten» ist der Standard**, **«seitlich»** (Teil 18 «Halter Wand / Baum») bleibt wählbar. In der Werkstatt zeigt der Knopf
> «Halterung» den Halter hinten; den seitlichen zeigt die Teileliste («im 3D zeigen»).

- **Was er macht:** Das Gerät steht in einer Wanne (Boden 5 mm, Rand 10 mm, 1 mm Luft, Mulden für die Füsse, Schraube 1/4" in die
  Stativmutter wie Teil 18), die **Rückwand zeigt zum Baum**. So zeigt der tote Bereich (90°) des Schwenkbereichs von 270°
  (±135° um vorne) zum Stamm. Platte 32 mm hinter der Rückwand mit Fenster 100 × 48 mittig, Streben 50° mit Aussparungen und
  Auflagen am Baum (innen x ±56, aussen), Schlitze 38 × 5 für ein **Spannset 35 mm**. Aussen 164 × 243 × 102 mm, ca. 250 g ASA.
- **Schwenkbereich:** Servo-Typ «FeeTech FT90M 280°» wählen (Einstellungen › Kopf › Servo-Typ, ab MoveEye 4.89.0) und
  «Schwenk-Grenze» **135**, die Mitte nach vorne (weg vom Baum). Das alte Feld «Schwenk-Servo: Drehbereich» ist ab 4.90.1 ausgeblendet.
- **Mit der Transport-Haube:** Das Gummiband liegt bei Haube und Halter in derselben Ebene (y −40): Rille im Dach, Leisten an den
  Seiten, Laschen der Haube, Leisten aussen an der Wanne, Rinne unter dem Boden. Gerechnet: Haube und Halter berühren sich
  nicht (kleinster Abstand 12,9 mm).
- **Einkauf:** Spannset 35 mm (Ratsche oder Klemmschloss, ab ca. 2 m) statt des Spanngurts 25 mm (für den Halter seitlich bleibt
  der Gurt 25 mm); Preis geschätzt.
- **Dateien:** im Beta-ZIP (Release `geh6-beta-6`): `STL/MoveEye_v6-Test_37_Halter_hinten.stl`,
  `Platten/MoveEye_v6-Test_Platte_J_Halter_hinten_ASA.3mf`, Anleitung `LIESMICH_Halter_hinten.md`, `Pruefung_Halter_hinten.txt`,
  Bilder. Arbeitsordner mit allen Dateien: [../gehaeuse_v6_beta/halter_hinten/](../gehaeuse_v6_beta/halter_hinten/).
  Daten (Teil 37, Platte J, Montage-Schritt «Halter hinten am Baum», Einkauf, «halter_varianten»):
  [v6_beta.json](../../simulator3d/inhalte/gehaeuse/v6_beta.json).
- **Quelle und Prüfung:** [Quellcode/v6/halter_hinten.py](Quellcode/v6/halter_hinten.py) (STL, 3MF),
  `halter_hinten_pruefen.py` (Kollision, Haube, Bäume, Überhang, Bauraum, Festigkeit); ins Werkstatt-Modell mit
  `python3 werkzeuge/gehaeuse_v6_beta.py --haube` (Haube, Stopfen und Halter hinten neu, alle anderen Teile bleiben).
- **Nicht getestet:** Brücke 100 mm in ASA, Passung der Mulden, Festigkeit (nur grob gerechnet), Spannset, Gummiband auf den
  Leisten, Wasserablauf, ob der Stamm bei Grenze 135° ins Bild kommt.

## Klebehalter v6 (Teile 38–41, Gehäuse 6.3.0, 10.12.2026) – Nicht getestet

> **Noch nicht gedruckt, Lage und Masse aus dem Modell (nicht nachgemessen).** Wunsch des Besitzers 10.12.2026: das Gehäuse
> nicht neu drucken – kleine Halter, die man ins fertige Unterteil legt oder klebt. **Das Unterteil (01) bleibt Byte für Byte.**

| Nr | Halter | wo kleben | Bauteil hält mit |
|---|---|---|---|
| 38 (K1) | Mikrofon-Rahmen | Stirnwand innen, um die Mikrofon-Löcher (IR-Fenster frei) | von oben einschieben, 2 mm Schaumstoff dahinter |
| 39 (K2) | Konsole USB-Soundkarte | Stirnwand über dem Lautsprecher, rechts der Weitwinkel-Kamera | 2 Kabelbinder 2,5 mm durch 4 Schlitze |
| 40 (K3) | Tablar PCA9685 | linke Wand, Füsse links / rechts vom Lüftungsauslass | 4 × M2.5 × 6 selbstschneidend in die Zapfen (Lochbild 55,9 × 19) |
| 41 (K4) | Bock PAM8403 | Boden, hinter der Tasche des Temperaturfühlers | Platine von hinten in die Nut schieben (klemmt) |

- **Druck:** PETG, 3 Wände, 20 % Füllung, ohne Stützen, alle vier auf **Platte K**; die STL liegen in der Drucklage.
- **Einkleben** (Montage-Schritt 3 «Klebehalter einkleben», ab Gehäuse 6.3.1 vor X1206 und Pi): zuerst ohne Klebeband anhalten und mit dem Bauteil anprobieren,
  mit Isopropanol reinigen; lösbar mit 3M VHB (30 s andrücken, 24 h ruhen), fest mit Sekundenkleber. Bei einem neuen Aufbau
  in Schritt 3 kleben, vor X1206 und Pi (Schritt 4); danach prüfen, ob beide noch hineingehen.
- **Einkauf** (Preise geschätzt): 3M VHB doppelseitig, Schaumstoff 2 mm, 4 × Schraube M2.5 × 6 selbstschneidend (Kunststoff),
  Kabelbinder 2,5 mm (Schaumstoff und Kabelbinder nur, wenn die der Grundliste nicht reichen).
- **Dateien:** im Beta-ZIP (Release `geh6-beta-7`): `STL/MoveEye_v6-Test_38_Klebehalter_Mikrofon.stl` … `_41_Klebehalter_Bock_PAM8403.stl`,
  `Platten/MoveEye_v6-Test_Platte_K_Klebehalter_PETG.3mf`, `LIESMICH_Klebehalter.md`, `Pruefung_Klebehalter.json`,
  `Bilder/Klebehalter_im_Unterteil.png`. Arbeitsordner: [../gehaeuse_v6_beta/klebehalter/](../gehaeuse_v6_beta/klebehalter/).
  Daten (Teile 38–41, Platte K, Schritt 3, Einkauf, Nachmessen): [v6_beta.json](../../simulator3d/inhalte/gehaeuse/v6_beta.json).
- **Quelle und Prüfung:** [Quellcode/v6/klebehalter6.py](Quellcode/v6/klebehalter6.py) (STL, Prüfung, Bild; `--platte` die 3MF);
  ins Werkstatt-Modell (MoveEye und Simulator, eingebaute Lage, ohne eigenen Knopf) mit
  `python3 werkzeuge/gehaeuse_v6_beta.py --klebehalter` (nur die Klebehalter neu, alle anderen Teile bleiben).
- **Nicht getestet:** Passung an den echten Platinen, Halt von VHB auf PETG bei Wärme / Kälte, ob X1206 und Pi bei einem neuen
  Aufbau noch hineingehen, Klemmkraft der Nut (K4).

## Gehäuse v5.1 (ältere Version)

Das 3D-Gehäuse für MoveEye (früher MotionWatch): Raspberry Pi 5 mit Schwenk-/Neigekopf (2 × MG90S), Camera Module 3 NoIR,
Thermal-90, Akku Geekworm X1206 V2.0 mit 4 × 21700 (früher UPS HAT (E), siehe unten), Lampen weiss + IR, Lautsprecher, PIR, Mikrofon. Stand 30.10.2026.

- **Unterteil:** 183 × 97 × 71,5 mm (mit Füssen 77,5 mm), **Gesamthöhe** ca. 161 mm, Kopf 58 × 58 mm
- **Drucker:** Bambu Lab X2D, PETG, alle Teile ohne Stützen
- **Grundstellung:** Der Kopf schaut zur Stirnseite mit PIR und Mikrofon («vorne»), die Ladebuchse ist hinten.

![Vorschau v5.1](Bilder/Vorschau_v5-1.png)

## Übersicht

| Was | Wo |
|---|---|
| Montage und Druck v5.1 | [Dokumente/LIESMICH_Montage_v5-1.md](Dokumente/LIESMICH_Montage_v5-1.md) |
| Kopf-Montage im Detail (v4.1) | [Dokumente/LIESMICH_Montage_v4-1_Kopf.md](Dokumente/LIESMICH_Montage_v4-1_Kopf.md) |
| Materialliste mit Bestellliste | [Dokumente/Materialliste.md](Dokumente/Materialliste.md) |
| Übergabe an die Software (Strom, Anschlüsse, Adressen) | [Dokumente/Uebergabe_Gehaeuse_v5.md](Dokumente/Uebergabe_Gehaeuse_v5.md) |
| Druckdateien (2 Platten + 11 einzelne Teile, 3MF; Variante v5.2 in `v5-2/`) | [Druckdateien/](Druckdateien/) |
| Parametrisches Modell (Python) | [Quellcode/](Quellcode/) |
| Teile, Materialliste, Montage, dazu Varianten, Einkauf (Preis-Schätzung, Händler-Suche), Drucken, Werkzeug, Sicherheit, Verkabeln, Software, Inbetriebnahme, Fehlersuche, Wartung – 5 Sprachen, eine Quelle für MoveEye und Simulator «Bauen» | [bau.json](bau.json) |
| Festgehaltener Stand für den Abgleich (`werkzeuge/bau_pruefen.py`) | [bau_abgleich.json](bau_abgleich.json) |
| Bilder | [Bilder/](Bilder/) |

## Druckdateien

- **Im Repository:** die zwei Platten für den X2D, fertig verteilt:
  - [Platte A: Unterteil, Zwischenboden, HDMI-Stopfen, 4 Füsse](Druckdateien/MotionWatch_v5-1_Platte_A_Unterteil.3mf)
  - [Platte B: Deckel, Drehteller, Gabel, Arm 2, Kopf, Seitendeckel, 2 Lampenhalter](Druckdateien/MotionWatch_v5-1_Platte_B_Deckel_Kopf.3mf)
- **Einzelne Teile als 3MF (real-bauen, 01.11.2026):** `MoveEye_v5-1_01_Unterteil.3mf` … `MoveEye_v5-1_11_Fuss_4x.3mf`, zusammen
  8,6 MB (komprimiert, Ecken auf 0,001 mm, Masse gegen die STL geprüft; Lampenhalter ×2 und Füsse ×4 liegen schon mehrfach auf
  der Platte). Erzeugt aus den STL des Übergabe-Pakets mit `python3 werkzeuge/gehaeuse_bauen.py --3mf <STL-Ordner>` (nur numpy).
  Die STL selbst (55 MB) bleiben ausserhalb; neu mit `python3 werkzeuge/gehaeuse_bauen.py --druck`.
- In MoveEye: Mehr → Bauen → Drucken: jede Datei einzeln oder alle als ZIP (`/build/alle.zip`).

Vor dem Druck des Unterteils bitte die Masse des **UPS HAT (E) mit Akkus** nachmessen (angenommen 90 × 80 × 26 mm,
Parameter `BAT_L/BAT_W/BAT_H` und `PI_Z_ABOVE_FLOOR` oben in `Quellcode/v5.py`).

## Akku: Geekworm X1206 V2.0 statt UPS HAT (E) (Entscheid des Besitzers 16.11.2026) – Gehäuse noch unverändert

- **Akku-Platine:** Geekworm X1206 V2.0, 4 × 21700 **parallel** (3,0–4,2 V), unter dem Pi (Pogo-Pins), 5,1 V / 6 A gesamt,
  Akku-Chip I2C **0x36**, GPIO 6 = Strom am Eingang, GPIO 16 = Laden ein / aus (gehören der Platine). Zellen Flat Top, ohne
  Schutzplatine, höchstens 70,5 × 21,1 mm, aus einer Lieferung und beim Einsetzen mit gleicher Spannung. Das UPS HAT (E) bleibt
  in MoveEye unterstützt (automatisch 0x2D → 0x36 → 0x42).
- **Laden:** GX16 → Sicherung 5 A → DC-Eingang des X1206, **9–18 V** (12 V empfohlen). **24-V-Quellen und Solarpanels direkt
  (Leerlauf über 18 V) passen nicht mehr** – Solar nur über einen Regler mit 12-V-Ausgang. D36V50F5 und USB-C-Ladeweg entfallen
  (bleiben nur für die Variante ohne Akku).
- **Servos, Licht, Verstärker:** 5,1-V-Ausgang XH des X1206 → Flachsicherung 5 A → PCA9685 V+, Lampen-MOSFETs, PAM8403. Step-Down
  und Sicherung in B+ entfallen (die Zellen liefern nur 3,0–4,2 V).
- **Ein / Aus:** Taster 12 mm an der Buchse PSW des X1206 in der Reserve-Öffnung hinten statt Blindstopfen 17 – **provisorisch**.
- **Lade-LED und Taste «Schutz»:** neu GPIO 13 (Pin 33) und GPIO 12 (Pin 32); ältere Geräte behalten GPIO 6 / 16.
- **Das CAD bleibt vorerst unverändert:** die Platine (108 × 85 mm) ist grösser als der Akku-Zaun (90 × 80) und stösst je nach
  Lage an PCA9685, USB-Hub, Tasten, Relais-Buchse und Zwischenboden. Erst nach dem Nachmessen des echten X1206 mit Akkus
  (Höhe, Lage des Akkuhalters, Löcher für den Pi, Buchsenseite, Jumper AUTO POWER ON) werden `v5.BAT_*`, Zaun, Akkuklappe und
  Zwischenboden angepasst («X1206: nachmessen» in `Quellcode/v5.py`).

## RGB-Lade-LED (MoveEye, Dezember 2026) – v5.4 ohne CAD-Änderung, Notiz für v6

- **v5.4:** die RGB-LED 5 mm (diffus, gemeinsame Kathode, Vorwiderstände 150 / 47 / 47 Ω) sitzt innen direkt hinter dem
  vorhandenen Lichtleiter Ø 3 mm der Lade-LED (Heisskleber); 4 Adern zum PCA9685 (Kanal 8 / 9 / 10, GND). Keine neue Öffnung.
  Die grüne 3-mm-LED an GPIO 13 darf daneben bleiben. Teileliste, Verkabeln und Inbetriebnahme («LEDs testen») in `bau.json`.
- **Notiz für v6:** eine eigene Öffnung oder ein Lichtleiter Ø 5 mm mit Diffusor-Kappe (wie Diffusor 14 der Status-LED), damit
  die Farben (grün / gelb / orange / rot, türkis, blau) von hinten gut zu unterscheiden sind; innen ein Halter für die 5-mm-LED
  (Ø 5,8 mm Bund) statt Heisskleber, Platz für die 3 Widerstände (Schrumpfschlauch) und eine Kabelführung zum PCA9685.
  VCC des PCA9685 = 5 V (bestätigt 02.12.2026): gemeinsame Kathode genügt. Offen: ob das Board die 220 Ω hat (Adafruit 815 / Klon).

## Eine Quelle: neu bauen

`Quellcode/` ist das parametrische Modell des Besitzers (eigene SDF-CSG-Bibliothek `csg.py`, Netz mit Marching Cubes,
Vereinfachung `decimate.py`). Gebraucht werden `numpy`, `scipy`, `scikit-image`, `matplotlib`.

```
python3 werkzeuge/gehaeuse_bauen.py --sim      # Simulator-Modelle + Texte (ca. 3–5 min)
python3 werkzeuge/gehaeuse_bauen.py --texte    # nur Texte (nach Änderungen an bau.json)
python3 werkzeuge/gehaeuse_bauen.py --druck    # STL + 3MF neu (lange: Unterteil allein ca. 20–25 min)
python3 werkzeuge/gehaeuse_bauen.py --bilder   # Vorschaubilder neu (prev51.py)
python3 werkzeuge/gehaeuse_bauen.py --pruefen  # passen Simulator-Modelle und Daten zur Quelle?
```

Direkt im Ordner `Quellcode/` gehen weiterhin die Befehle des Besitzers (`python3 v5.py`, `export5.py`, `plates5.py`,
`printcheck5.py`, `check5.py`, `prev51.py`, siehe Übergabe-Paket). Die grossen Zwischendateien `out51/*.npz` sind nicht im
Repository; `export5.py` erzeugt sie neu.

Was daraus entsteht:

| Ergebnis | Ort |
|---|---|
| vereinfachte Teile für den Simulator (alle Teile, ca. 58 000 Dreiecke) | `simulator3d/inhalte/gehaeuse/gehaeuse.glb` |
| äussere Teile, gröber, für «Lite» (ca. 8 000 Dreiecke) | `simulator3d/inhalte/gehaeuse/gehaeuse_lite.glb` |
| Gruppen (Unterteil / Pan / Tilt), Farben, Explosion, Prüfsumme der Quelle | `simulator3d/inhalte/gehaeuse/modelle.json` |
| Texte der Werkstatt (Teile, Materialliste, Montage) | `simulator3d/scripts/werkstatt_daten.gd`, Übersetzungen in `simulator3d/i18n/texte.json` |
| Daten für die MoveEye-Seite «Gehäuse & Bau» | `quelle/639v_daten_gehaeuse.py` |

Der Selbsttest von MoveEye (Teil 639w) prüft im Repository mit einer SHA-256-Prüfsumme über `Quellcode/*.py`, `bau.json`
und `werkzeuge/gehaeuse_bauen.py`, dass Simulator-Modelle und Texte zur Quelle passen.

## In MoveEye und im Simulator: «Bauen» (real-bauen, 01.11.2026)

Ein Eintrag **Mehr → «Bauen»** in beiden (früher «Gehäuse & Bau» bzw. «Werkstatt»; `/case` leitet auf `/build` weiter), mit
denselben Reitern: Übersicht · Teile · Einkauf · Drucken · Montage · Verkabeln · Software · Inbetriebnahme · Fehlersuche · Wartung.

- **MoveEye** (`/build`): 3D-Werkstatt im Browser mit three.js r160 (MIT, `werkzeuge/three/`) und demselben `gehaeuse.glb` –
  MoveEye liefert beides selbst aus (Zusatz-ZIP), **ohne Simulator und ohne Internet**; drehen, zoomen (Touch), Explosion,
  durchsichtig, Innenleben, Teil antippen (Materialliste, Druckdatei, Montageschritt), Montage animiert. Variante (v5.1 / v5.2,
  mit / ohne Akku, mit / ohne Mover), Einkauf mit CSV und Druckansicht, «Mein Bau» (Checkliste pro Benutzer auf dem Pi,
  `/api/bau`). «Im Simulator ansehen» erscheint nur mit verbundenem Simulator.
- **Simulator:** dasselbe Fenster mit Reitern (`werkstatt.gd`); «Mein Bau» lokal in `user://bau_mein.json`.
- **Abgleich:** `python3 werkzeuge/bau_pruefen.py` warnt (Selbsttest von MoveEye und CI), wenn Pins / Kanäle im Code, die
  Gehäuse-Quelle, die Doku, Druckdateien oder die Teileliste nicht mehr zu den Bau-Infos passen: «Bau-Infos veraltet: … –
  nachziehen?». Nichts wird automatisch nachgezogen; nach dem Nachziehen `bau_pruefen.py --festhalten`.
- **Am Gerät in der Szene** zeigt der Simulator die vereinfachten echten Teile (abschaltbar in der Werkstatt). Die Kameras
  und die Erkennung sitzen genau wie vorher.

## Variante v5.2 und älteres Material

- **v5.2** (Weitwinkel-Kamera in der Stirnwand, IR-Modul 120°, Kabelkamm für CAM0/CAM1, 2 Tasten hinten): **echtes Unterteil
  im Repository** (01.11.2026). Quelle `Quellcode/v52.py` (importiert `v5.py`, v5.1 bleibt unverändert erzeugbar), Druck
  [Druckdateien/v5-2/MotionWatch_v5-2_Platte_A_Unterteil.3mf](Druckdateien/v5-2/MotionWatch_v5-2_Platte_A_Unterteil.3mf)
  (ersetzt Platte A; Platte B bleibt v5.1), Anleitung [Dokumente/LIESMICH_Montage_v5-2.md](Dokumente/LIESMICH_Montage_v5-2.md),
  Hintergrund `docs/Gehaeuse_Variante2_Weitwinkel.md`. Neu bauen: `python3 werkzeuge/gehaeuse_bauen.py --druck52` (ca. 30 min),
  prüfen: im Ordner `Quellcode/` `python3 check52.py` (Kollisionen, Sichtfeld, Stegbreiten, Abstände), Bilder `python3 prev52.py`.
  Werkstatt: «Variante v5.2 zeigen» zeigt das echte Unterteil v5.2; die Szene zeigt es, wenn die Weitwinkel-Kamera «Im Gehäuse
  (v5.2)» oder «Unterteil vorne» montiert ist. In `bau.json` stehen die Teile mit `art` v52, `ersetzt` und unter `varianten.v52`.

  **Korrekturen nach dem Druck-Check (01.11.2026, gelten auch für v5.1):** Schrauben Gabel ↔ Drehteller bei (±8, ±19) und
  M3 × 8 (3 mm Wand zur Kugelrille), Seitendeckel M3 × 10 Linsenkopf ISO 7380, Camera Module 3 M2 × 4, Lampenhalter mit
  Löchern hinter dem Becher (x −5,5, M3 × 8 + Scheibe), Aussparung um den Kippachsen-Kopf und Schürze für den Druck.
  Neu erzeugt: 03, 04, 05, 08 und Platte B.

  **Runde v5.2b (01.11.2026, Entscheide des Besitzers):** Service-Fenster hinten links (HDMI + USB-C, x 78–120) mit Stopfen 10 v5.2;
  SD-Schlitz in der Lüftungswand für eine microSD-Verlängerung mit Einbau-Kartenhalter (die Karte selbst steckt unter dem
  Pi mitten im Gehäuse) mit Stopfen 16; Kamerakopf 06 v5.2 mit Status-LED, Diffusor 14 und Pupillenring 15; Kamera-Rippen
  und Trennsteg ≥ 1,5 mm; Zwischenboden 09 mit Lochraster 5 mm (Ø 2,4 für M2,5 / M3); Feld für den Lampentreiber
  (PLATZHALTER 30 × 20, 2 Dome M2,5) an der Stirnwand unter dem Step-down und Klammer für den Sicherungshalter (Akku B+, 5 A)
  am Boden; Reserve-Öffnung hinten (GX12, Nut, Regendach) mit Blindstopfen 17; **13_Entwicklungs_Sockel** statt UPS HAT +
  Akkus (Pi in gleicher Lage und Höhe, Variante «Entwicklung» in Bauen). **Alle Druckdateien v5.2** (Platten A und B und
  jedes Teil einzeln, auch die unveränderten): [Druckdateien/v5-2/](Druckdateien/v5-2/).

  **Pakete (01.11.2026, Entscheid des Besitzers):** Basis (Kopf + Wärmebild), Komplett (v5.2 mit Weitwinkel, Ton, Sensoren, Relais),
  Autark (Komplett + Akku + Ladequelle) – Liste der bom-IDs und Preissumme in `bau.json` «pakete». Neue Stopfen für fehlende
  Teile: 18 Wärmebild-Fenster (Platte B), 19 IR-Modul-Loch, 20 DS18B20-Durchführung, 21 Relais-Buchse, 23 Mikrofon, 24 Lade-LED-Lichtleiter (Platte A); der Stopfen der
  5-mm-IR-LED heisst neu 22_Stopfen_IR_LED (vorher 13, das bleibt der Entwicklungs-Sockel). Prüfung
  `python3 check52.py stopfen`, `python3 printcheck52.py D G H J K M N`.

  **NACHMESSEN vor dem Druck v5.2** (Parameter oben in `Quellcode/v52.py`, alle geschätzt):

  | Was | Parameter | Annahme |
  |---|---|---|
  | IR-Modul 850 nm / 120°: Durchmesser, Länge, Linse vorne | `IRW_MOD_D`, `IRW_MOD_L`, `IRW_LENS_D` | Ø 18,8 (wie Scheinwerfer), 14 mm, Ø 17 |
  | Camera Module 3 Wide: Linsenhöhe ab Platine, Linsenmitte unter Oberkante, Frontlinse | `WC_LENS_H`, `WC_LENS_FROM_TOP`, `WC_R0` | 11,4 / 9,5 / Ø 6 mm |
  | Lage der Buchsen CAM/DISP 0 und 1 am Pi 5 (Kabelkamm) | `PI_CAM0_XY`, `PI_CAM1_XY`, `FPC_X0` | x 123–126, 11 mm vom Rand |
  | Trennsteg IR ↔ Fenster reicht? | `TRENN_Y`, `TRENN_L` | Steg in der Wand 3,2 mm, aussen 2 mm |
  | Abstand IR-Modul ↔ Lautsprecher, Kabel ↔ Lüfter / Lüftungsschlitze | (check52.py abstand) | 11 mm; 4 mm Gehäuse, 8 mm Ansaugung; 9 mm |
  | UPS HAT (E) mit Akkus (wie v5.1) | `v5.BAT_L/W/H` | 90 × 80 × 26 mm |
  | Lage USB-C / HDMI am Pi 5 (Service-Fenster) | `SVC_X0/X1` | USB-C x 85, HDMI x 100 / 113,5 |
  | microSD-Verlängerung: Halter-Platine, Lochabstand | `SD_*` | 22 × 15 mm, 18 mm |
  | Lampentreiber (unbekannt) | `DRV_*` | PLATZHALTER 30 × 20, Löcher diagonal |
  | Sicherungshalter Inline 5 A | `FUSE_*` | 30 × 13 × 10 mm |

- **v5.3** (02.11.2026, **Standard** seit der Freigabe durch Elektro am 02.11.2026 – v5.2 und v5.1 bleiben wählbar, eine
  gespeicherte eigene Wahl in «Bauen» bleibt): Gewindeeinsätze M3 × 5,7 (Deckel, Zwischenboden, Akkuklappe), **Akkuklappe unten** (Zellen 21700
  tauschen ohne Deckel und ohne Pi-Ausbau; SD-Karte weiter über die Verlängerung von v5.2), **Halter Wand / Baum** (Gurt
  25 mm, Wandschrauben, 1/4"-Schraube in die Stativmutter), **Luftkanal** auf dem Active Cooler mit Einlass und Regendach,
  **Zugentlastung** (Ösen im Kabelkamin, an GX16 und Relais), Füsse in den Ecken. Quelle `Quellcode/v53.py`, Druck
  [Druckdateien/v5-3/](Druckdateien/v5-3/) (Platten A, B, C und alle Teile einzeln), Anleitung
  [Dokumente/LIESMICH_Montage_v5-3.md](Dokumente/LIESMICH_Montage_v5-3.md) mit der Liste NACHMESSEN. Neu bauen:
  `python3 werkzeuge/gehaeuse_bauen.py --druck53`; prüfen im Ordner `Quellcode/`: `check53.py`, `druckcheck53.py`,
  `printcheck53.py`, Bilder `prev53.py`. In `bau.json`: Variante «v53», Teile mit `art` v53, `gehaeuse_v53`, Montagetexte
  «v53» je Schritt; «wenn: v52» gilt auch für v5.3, Druckteile mit «nicht: v53» fallen in v5.3 weg.

- **5.3.1** (08.11.2026, Nachtrag zu v5.3, kein Teil von v5.3 geändert): **28 Adapter altes UPS HAT** (provisorisch) für das
  ältere Waveshare «UPS HAT» (SKU 18306, 2 × 18650, INA219 auf 0x42, 38 mm hoch): flacher Rahmen im Akku-Zaun statt UPS HAT (E)
  + Zellen, Pi 5 tief (z 8) und um 180° gedreht, das HAT mit GPIO-Verlängerung und Bolzen 17 mm darauf, Active Cooler bleibt.
  Laden über eine Einbaubuchse 5,5/2,1 in der Reserve-Öffnung hinten (statt Blindstopfen 17) mit Kabel in die 8,4-V-Buchse des
  HAT; Deckel und Service-Fenster zu, Luftkanal 27 bleibt draussen. Nur drinnen, nur mit dem 8,4-V-Ladegerät, nie über GX16 /
  Pololu. Quelle `Quellcode/upsalt531.py`, Druck
  [Druckdateien/v5-3/MoveEye_v5-3_28_Adapter_UPS_HAT_alt.3mf](Druckdateien/v5-3/MoveEye_v5-3_28_Adapter_UPS_HAT_alt.3mf),
  Anleitung mit Teileliste, Warnungen und NACHMESSEN [Dokumente/LIESMICH_Montage_v5-3-1.md](Dokumente/LIESMICH_Montage_v5-3-1.md);
  prüfen im Ordner `Quellcode/`: `check531.py`, `printcheck531.py`, `druckcheck531.py`, Bilder `prev531.py`.

- **5.4.0** (14.11.2026, **noch nicht freigegeben** – `bau.json` bleibt 5.3.1; die Teile liegen schon in MoveEye unter Bauen →
  Drucken, Abschnitt «🧳 Transportsicherung (noch nicht erprobt)»; zwei neue Druckteile, kein Teil von v5.3 geändert; passt auch auf v5.1 / v5.2): **Transportsicherung**
  aus zwei Teilen, zusammen ca. 22 g. Beide haben eine Öse (Ø 3,6) für eine Schnur.
  - **29 Haube** (37 × 131 × 55 mm, mit Öse): wird von oben über Kopf und Lampen gedrückt (Kopf in Grundstellung) und rastet an
    den beiden Lampenbechern ein. Sie sperrt das **Neigen** (Spiel ± 0,5°).
  - **30 Drehsperre-Klammer** (62 × 70 × 18 mm, flach): wird von hinten über den Deckel geschoben und rastet am Kabelkamin ein;
    zwei Pfosten an den hinteren Ecken des Gabelbodens sperren das **Schwenken** (Spiel + 0,6° / − 0,5°).
  - Kamera (auch Weitwinkel), Wärmebild und beide Lampen bleiben vorne ganz frei; kein Teil drückt auf Servos oder Kabel.
  - Quelle `Quellcode/kappe540.py` und `Quellcode/klammer540.py`, Druck
    [Druckdateien/v5-3/MoveEye_v5-3_29_Transportsicherung.3mf](Druckdateien/v5-3/MoveEye_v5-3_29_Transportsicherung.3mf)
    (umgedreht, Dach unten) und
    [Druckdateien/v5-3/MoveEye_v5-3_30_Drehsperre_Klammer.3mf](Druckdateien/v5-3/MoveEye_v5-3_30_Drehsperre_Klammer.3mf)
    (flach, wie eingebaut), beide ohne Stützen.
  - Anleitung mit Abständen und «Nicht getestet»: [Dokumente/LIESMICH_Montage_v5-4-0.md](Dokumente/LIESMICH_Montage_v5-4-0.md).
    In `bau.json` Teile «kappe» und «drehsperre» («transport»: haube), Druckangaben, Dateien und Montage im Abschnitt «transport».
  - Prüfen im Ordner `Quellcode/`: `check540.py`, `printcheck540.py`, `druckcheck540.py`, Bilder `prev540.py`, neu erzeugen
    `export540.py` (STL ausserhalb des Repositorys).

- **5.5.0** (14.11.2026, **noch nicht freigegeben**, ebenso im Abschnitt «🧳 Transportsicherung»; drei neue Druckteile, kein Teil geändert; passt auch auf v5.1 / v5.2): **Schutzschale** für den
  Rucksack, zu 108 × 132 × 108 mm, zusammen ca. 170 g. Sie umschliesst Kopf, Lampen, Gabel, Arm 2 und Drehteller bis auf den
  Deckel; bis 5 kg obendrauf gehen über Dach (8 Rippen), Wände und Schürzen in den Deckel (Dach 3,4 mm über dem Diffusor;
  Schätzung: Sicherheit 3,2 mit 5 kg auf einer Rippe).
  - **31 vorne** und **32 hinten**, Teilung seitlich bei den Lampenbechern; vorne von vorne, hinten von hinten aufschieben,
    4 gedruckte Steckzapfen Ø 4 und ein Gummiring in der Nut rundum halten sie zusammen. Zwei Rippen hinten am Kopf und die
    Ausbuchtungen an den Lampenbechern sperren **Neigen und Schwenken** (Spiel + 1,3° / − 0,6° bzw. ± 0,6°).
  - **33 Stopfen** für das gemeinsame Sichtfenster von Kamera (auch Weitwinkel) und Wärmebild; rastet ein, Öse für die Schnur.
    Lampen abgedeckt.
  - Quelle `Quellcode/schale550.py`, Druck `Druckdateien/v5-3/MoveEye_v5-3_31_Schutzschale_vorne.3mf` (Stirnseite unten),
    `…_32_Schutzschale_hinten.3mf` (Rückseite unten), `…_33_Schutzschale_Stopfen.3mf` (Platte unten), alle ohne Stützen.
  - Anleitung mit Abständen, Last und «Nicht getestet»:
    [Dokumente/LIESMICH_Montage_v5-5-0.md](Dokumente/LIESMICH_Montage_v5-5-0.md). In `bau.json` Teile «schale_vorne»,
    «schale_hinten», «schale_stopfen» («transport»: schale), Druckangaben, Dateien und Montage im Abschnitt «transport».
  - Prüfen im Ordner `Quellcode/`: `check550.py`, `printcheck550.py`, `druckcheck550.py`, Bilder `prev550.py`, neu erzeugen
    `export550.py` (STL ausserhalb des Repositorys).

- **Archiv «PanTilt v6» (22.10.2026):** `PanTilt_v6_X2D_alle_Teile.3mf`, 7 Teile mit der alten Nummerierung
  (1_Gehaeuse_Unterteil … 7_Rueckdeckel), Unterteil 122 × 87 × 48 mm. Das ist die **ältere** PanTilt-Linie (v4, geschlossener
  Kopf mit Rückdeckel – der gescheiterte Druck), nicht neuer als v5.1. Nicht im Repository (6,8 MB), nur als Archiv abgelegt.

## Lizenz

Das Gehäuse (Modell, Quellcode in `Quellcode/`, Druckdateien, Anleitungen und Bilder) ist **eigenes Werk von Elektro**.
Alle Rechte bei Elektro; eine offene Lizenz ist (noch) nicht vergeben. Die Werkzeuge im Repository
(`werkzeuge/gehaeuse_bauen.py`) gehören zum Projekt MoveEye.
