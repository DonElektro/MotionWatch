# Klebehalter v6 (Entwurf 10.12.2026, ungetestet) – Teile 38–41, Gehäuse 6.3.0

Vier kleine Halter für Teile, die im Unterteil v6 noch lose sind. Das Gehäuse wird **nicht** neu gedruckt:
die Halter werden ins fertige Unterteil geklebt (3M VHB – lösbar; fest: Sekundenkleber). Quelle: `hardware/gehaeuse/Quellcode/v6/klebehalter6.py`.

| Teil | Halter | wo kleben | Bauteil hält mit |
|---|---|---|---|
| 38 (K1) | Mikrofon-Rahmen | Stirnwand innen, um die Mikrofon-Löcher | von oben einschieben, 2 mm Schaumstoff hinter dem Mikrofon |
| 39 (K2) | Konsole USB-Soundkarte | Stirnwand über dem Lautsprecher (rechts der Weitwinkel-Kamera) | 2 Kabelbinder 2,5 mm durch 4 Schlitze |
| 40 (K3) | Tablar PCA9685 | linke Wand, Füsse links / rechts vom Lüftungsauslass | 4 × M2.5 × 6 selbstschneidend (Kunststoff) in die Zapfen |
| 41 (K4) | Bock PAM8403 | Boden, hinter der Tasche des Temperaturfühlers | Platine von hinten in die Nut schieben (klemmt) |

Druck: PETG, 3 Wände, 20 % Füllung, ohne Stützen; die STL liegen schon in der Drucklage (Klebefläche auf dem Bett, K4 stehend).
Alle vier zusammen: Platte K (`MoveEye_v6-Test_Platte_K_Klebehalter_PETG.3mf`, `python3 klebehalter6.py --platte`).

Einkleben (Montage-Schritt «Klebehalter einkleben»): zuerst **ohne Klebeband** ans Unterteil halten und mit dem Bauteil
anprobieren. Klebestellen mit Isopropanol reinigen. Lösbar: 3M VHB doppelseitig, 30 s fest andrücken, 24 h ruhen lassen.
Fest: Sekundenkleber (dann nicht mehr lösbar).

Lage und Masse der Platinen aus dem Modell v6 Runde 12 (**nicht nachgemessen**) – vor dem Kleben anhalten und prüfen.
Prüfung: `python3 klebehalter6.py --pruefen` (Wand, Dome, Innenhalter, andere Teile, Klebefläche ≥ 100 mm², Überhang).
