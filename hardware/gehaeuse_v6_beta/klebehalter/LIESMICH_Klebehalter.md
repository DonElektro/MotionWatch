# Klebehalter v6 (Entwurf 10.12.2026, ungetestet)

Vier kleine Halter für Teile, die im Unterteil v6 noch lose sind. Das Gehäuse wird **nicht** neu gedruckt:
die Halter werden ins fertige Unterteil geklebt (3M VHB – lösbar; fest: Sekundenkleber). Quelle: `hardware/gehaeuse/Quellcode/v6/klebehalter6.py`.

| Teil | Halter | wo kleben | Bauteil hält mit |
|---|---|---|---|
| K1 | Mikrofon-Rahmen | Stirnwand innen, um die Mikrofon-Löcher | von oben einschieben, 2 mm Schaumstoff hinter dem Mikrofon |
| K2 | Konsole USB-Soundkarte | Stirnwand über dem Lautsprecher (rechts der Weitwinkel-Kamera) | 2 Kabelbinder durch 4 Schlitze |
| K3 | Tablar PCA9685 | linke Wand, Füsse links / rechts vom Lüftungsauslass | 4 × M2.5 selbstschneidend in die Zapfen |
| K4 | Bock PAM8403 | Boden, hinter der Tasche des Temperaturfühlers | Platine von hinten in die Nut schieben (klemmt) |

Druck: PETG, 3 Wände, 20 % Füllung, ohne Stützen; die STL liegen schon in der Drucklage (Klebefläche auf dem Bett, K4 stehend).
Lage und Masse der Platinen aus dem Modell v6 Runde 12 (nicht nachgemessen) – vor dem Kleben anhalten und prüfen.
Prüfung: `python3 klebehalter6.py --pruefen` (Wand, Dome, Innenhalter, andere Teile, Klebefläche ≥ 100 mm², Überhang).
