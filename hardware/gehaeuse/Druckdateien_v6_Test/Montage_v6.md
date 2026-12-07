# MoveEye Gehäuse v6 (Beta) – Montage kurz

> BETA – ungetestet. Reihenfolge und Masse aus dem Modell; beim ersten Bau Abweichungen notieren.
> Vor dem Druck nachmessen: X1206-Höhe mit Akkus, Thermal-90-Platine, Lampen (siehe LIESMICH.md).

1. **Einsätze setzen** (Lötkolben ca. 220 °C): 6 im Unterteil (Deckelschrauben), 4 im Boden (Dome des Innenhalters),
   4 im Kragen des Deckels (Kammklemme).
2. **Unterteil:** Füsse eindrücken, Stativmutter 1/4" in die Sechskant-Tasche (von innen), DS18B20 in die Bodentasche
   legen, Käfig (15) einrasten / einkleben, Kabel durch das Loch am Ende der Tasche nach innen.
3. **X1206 + Pi 5:** X1206 mit den 4 × 21700 (gleiche Spannung) auf die Rippen im Boden stellen, Pi auf dem X1206 wie
   vom Hersteller (Pi auf der rechten Hälfte, Buchsen nach vorne). **Innenhalter (16)** darüber, 4 × M3 × 10 in die Dome;
   zwischen der Lippe und der Platine Moosgummi so dick, dass die Platine leicht klemmt (bei 28 mm Akkuhöhe ca. 8 mm).
4. **Vorne:** Weitwinkel-Kamera mit 4 × M2 × 4 an die Dome hinter dem Trichter, IR-Modul 120°, PIR und Mikrofon wie v5.2;
   Lautsprecher in den Ring über dem Gitter. USB-Soundkarte / Mikrofon mit Winkeladaptern vorne am Pi.
5. **Kamera-Flachkabel** rechts neben dem Pi hoch, unter dem Deckel nach hinten zur Kammklemme.
5a. **Lüfter (Runde 12, Teile 20 + 21):** Lüfter 30 × 30 × 7,5 mit der Blasrichtung nach unten (Seite mit Aufkleber /
   Streben meist unten) von unten auf die 4 Klipsstifte des **Lüfterhalters (20)** drücken, bis alle 4 einrasten. Halter mit
   den 2 Klipsfüssen über die 2 Kühler-Löcher Ø3 neben dem SoC setzen (einer bei microSD / USB-C, einer bei USB 2 / GPIO) und
   gleichmässig eindrücken, bis es klickt – die Füsse stehen auf der Platine, der Lüfter bleibt 3 mm über dem SoC.
   **Lüfterstecker an FAN** (4-polig, neben der GPIO-Leiste bei den USB-Buchsen; der Pi regelt die Drehzahl), Kabel nicht unter
   den Lüfter. **Luftkanal (21)** von oben auf die Platte stecken, bis die 2 Nasen einrasten, Mündung zum Einlass an der rechten
   Wand. Zum Abnehmen (Pi / SD): Kanal abziehen; Halter: Pi vom X1206 nehmen und die Spitzen der Klipsfüsse unten zusammendrücken (nicht hebeln).
6. **Kopf (06):** Camera Module 3 oben (Linse oben links von vorne gesehen), Thermal-90 darunter, Linsen genau
   übereinander; Tilt-Servo wie v5. Kabel hinten unten aus dem Kabelschlitz.
7. **Lampen (Runde 11: Alu-Klotz, Schacht 08 + Deckel 19):**
   1. **Vorher (vor dem Druck!):** Lochbild an den eigenen ILS-Sternen messen (Modell: 2 × M3, 15 mm übereinander –
      **GESCHÄTZT**); den Klotz erst danach fertigen / bohren lassen (`Alu_Klotz_Masse.md`, Beta-ZIP Ordner `Alu_Klotz/`).
   2. **Sterne schrauben:** je Stern ein Wärmeleitpad 0,25 auf den Klotz, Stern drauf (weiss oben, IR unten), je 2 × M3 × 6
      Linsenkopf mit **Kunststoff-Scheibe** (Stern isolieren) – nur handfest. Litzen durch die 2 Löcher Ø3 nach hinten.
   3. **Linsen einlegen:** Schacht (08) auf die Vorderseite legen, **beide** Linsen Carclo 10196 (vor weiss und IR) von
      innen in die Fassungen, bis an die Schulter Ø18.
   4. **Klotz von oben** einschieben – die Sterne laufen in der Rinne vorne bis über die Linsen (0,25 mm Luft zur IR-LED).
      2 × M3 × 8 von hinten durch die Rückwand in den Klotz.
   5. **Litzen** in die Rille hinten (Innenseite) legen, nach unten bis auf Höhe der Achse, durch die Rille innen ins Rohr
      (siehe 7a).
   6. **Deckel (19):** Status-LED von unten in den Deckel, Beine im Kanal unter dem Deckel in die Rille, Diffusor (14) oben
      eindrücken; Deckel mit 3 × M2 × 8 selbstschneidend – der Zapfen drückt 0,1 mm auf den Klotz (bei Spiel Pad 0,5).
7a. **Verkabelung durchs Rohr:** Litzen weiss (2), IR (2) und Status-LED (2–4) aus der Rille durch den Durchgang Ø7 ins Rohr
   10 × 1 (innen Ø8, ca. 9 von 50 mm² belegt), durch den Seitendeckel in den Kopf, mit den Kopfkabeln hinten unten aus dem
   Kabelschlitz in die Kabelschlaufe. Nichts biegt beim Kippen (Rohr = Kippachse). Unten: weiss an MOSFET-Modul PCA9685
   Kanal 2, IR an Kanal 3 (wie v5, Vorwiderstand nach Stern-Datenblatt). **Vor dem Einziehen** die Litzen beschriften.
8. **Bügel (Runde 9):** Lager 61800 in die mittlere Lasche und Lager 685 in die linke Lasche von Teil 05 einpressen
   (gerade, nur auf den Aussenring drücken). Je 4 Gewindeeinsätze von unten in den Boden von Teil 04 und 05 (Lötkolben).
   Einarmiges Servo-Horn (MG90S-Zubehör) in die Tasche innen in der rechten Lasche (Teil 04), Arm nach unten, 2 Schrauben.
9. **Drehteller (03):** Pan-Horn von unten in die Tasche (4 Schrauben wie v5). **Teil 04** in die Mulde legen, 4 × M3 × 8
   von unten durch die Senkungen in die Einsätze. Kopf (mit Seitendeckel, Rohr 10 × 1 eingeklebt, Litzen durch das Rohr)
   mit der Servo-Welle in das Horn der rechten Lasche schieben.
10. **Lampenhalter (08, mit Klotz und Deckel 19)** zwischen linke und mittlere Lasche von Teil 05 stellen, **Teil 05** in der Mulde von links her
    auf das Rohr schieben (Rohr durch das 61800 in die Nabe des Halters) bis an die Fuge, 4 × M3 × 8 von unten. Stift Ø5 × 18
    von aussen durch das 685 in die Aussenwand des Schachts schieben und kleben (2K / Loctite 638, auch im Innenring).
    Klemmschraube M3 × 8 der Nabe nur so fest, dass der Halter nicht rutscht – die Nabe ist die **Sollbruchstelle**.
    Kopf von Hand ganz nach oben und unten kippen: läuft leicht, nichts streift.
11. **Pan:** Kugeln in die Rille, Drehteller mit Bügel auf die Servo-Welle, Mittelschraube durch das Loch Ø6,5 in der Fuge
    des Bügels anziehen. **Zum Abnehmen** (z. B. Kopf wechseln): Mittelschraube durch dasselbe Loch lösen, Teller abheben,
    die 4 Schrauben von Teil 05 lösen, Teil 05 nach links abziehen.
12. **Kabelschlaufe:** alle Kabel vom Kopf (Kabelschlitz hinten) direkt zum Haken am Drehteller (der Clip an der Lasche
    entfällt: Aussenform glatt), dann in Spiralband flach auf dem Deckel um den Drehteller herum zur Kammklemme (ca. 190 mm
    vom Haken bis zur Klemme). Kopf in
    Grundstellung; prüfen: Pan −90 … +90° ohne Zug, die Schlaufe bleibt flach liegen.
13. **Kammklemme:** Flachdichtung (13) auf den Kragen, Kabel in die Kerben legen (Flachkabel in den Spalt), TPU-Streifen
    (12) in die Nut, beide Hälften (10, 11) mit je 2 × M3 × 8 Linsenkopf.
14. **Deckel** auf das Unterteil (Dichtfalz rundum), 6 × M3 × 10.
15. **Rückwand:** Buchsen und Schalter selbst bohren – Bohrfläche 60 × 40 mm hinten links (dahinter 30 mm frei); die Kabel
    unter dem Deckel laufen über dem freien Raum.
16. Test: Pan / Tilt über den ganzen Bereich langsam fahren, Lampen **höchstens 5 Min. am Stück** an (beide Sterne: ca.
    +20 K am Klotz gerechnet), danach Pause; der Klotz soll handwarm bleiben (unter ca. 55 °C). MoveEye begrenzt die
    Einschaltdauer selbst (5 Min., dann Pause – kommt mit einer der nächsten MoveEye-Versionen).
