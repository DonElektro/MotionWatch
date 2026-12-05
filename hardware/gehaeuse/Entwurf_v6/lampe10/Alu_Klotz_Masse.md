# Alu-Klotz für die Scheinwerfer (Gehäuse v6, Runde 10) – Masse für die Fertigung

**Entwurf, ungetestet.** Zeichnung: [`lampe10_4_Alu_Klotz_Masszeichnung.png`](lampe10_4_Alu_Klotz_Masszeichnung.png),
3D: [`lampe10_5_Alu_Klotz_3D.png`](lampe10_5_Alu_Klotz_3D.png). Quelle: `../../Quellcode/v6/v6_entwurf.py` (Abschnitt «RUNDE 10»,
`KL_…`), Bilder: `../../Quellcode/v6/v6_lampe10.py bilder`.

Koordinaten am Klotz: **x** Tiefe (0 = Rückseite, 15 = Vorderseite mit den Sternen), **y** Breite (0 = Aussenseite zur
linken Lasche, 24 = Innenseite zum Kopf), **z** Höhe (0 = unten).

| Merkmal | Mass (mm) | Toleranz / Bemerkung |
|---|---|---|
| Aussenmass B × T × H | **24 × 15 × 64** | B und T −0,1 / −0,2 (Schacht 24,4 × 15,4), H ±0,1 |
| Kanten | 0,5 × 45° gebrochen | gleitet im gedruckten Schacht |
| Werkstoff | Alu EN AW-6060 oder 6082 (AlMgSi) | blank oder natur eloxiert (Gewinde vorher schneiden) |
| Vorderseite | plan, Ebenheit 0,05, Ra ≤ 1,6 | Wärmeübergang zu den Sternen |
| Stern weiss (ILS ILH-ON01-STWH-SC211-WIR200) | Mitte y 12 / z 49, Ø20 | aufgeklebt (Wärmeleitkleber) – keine Bohrung (Annahme) |
| Stern IR 850 nm (ILS ILH-IN01-85SL-SC211-WIR200) | Mitte y 12 / z 15, Ø20 | wie oben |
| Abstand Sterne Mitte–Mitte | **34** | |
| Litzenlöcher | 2 × **Ø3 durch** (x), bei y 18 / z 27,5 und z 36,5 | zwischen den Sternen, zur Innenseite; entgraten |
| Gewinde hinten | 2 × **M3, 6 tief** (Kernloch Ø2,5 × 7), bei y 9 / z 12 und z 52 | Schrauben M3 × 8 durch die Rückwand (4) des Schachts |
| Volumen / Gewicht | ca. 22,7 cm³ / ca. **61 g** | Dichte 2,70 g/cm³ |
| Stückzahl | 1 | |

Hinweise:
- Die Sterne stehen 3,85 mm vor (Platine + LED); sie laufen beim Einschieben in einer Rinne vorne im Schacht.
- Wer leichter will: hinten zwischen den M3 eine Tasche ca. 16 × 32 × 8 tief fräsen (ca. −11 g; die Litzenlöcher münden in die Tasche); für 5 Min. bei 2 W (ein Stern) und +20 K reichen ca. 25–35 g Alu
  (siehe ENTWURF.md, Runde 10, Wärme). Dann Schwerpunkt neu ausgleichen (`V6_KL_XC`).
