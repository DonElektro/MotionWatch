# Alu-Klotz für die Scheinwerfer (Gehäuse v6, Runde 11) – Masse für die Fertigung

**Entwurf, ungetestet.** Zeichnung: [`lampe11_4_Alu_Klotz_Masszeichnung.png`](lampe11_4_Alu_Klotz_Masszeichnung.png),
3D: [`lampe11_5_Alu_Klotz_3D.png`](lampe11_5_Alu_Klotz_3D.png). Quelle: `../../Quellcode/v6/v6_entwurf.py` (Abschnitt «RUNDE 10»
mit «RUNDE 11»: `KL_…`, `STERN_…`), Bilder: `../../Quellcode/v6/v6_lampe10.py bilder` (Runde 10: `V6_RUNDE=10`, Ordner `../lampe10`).

> **⚠ Lochbild der Sterne am echten Stern nachmessen, bevor der Klotz gebohrt wird.** Das Datenblatt der ILS PowerStar
> (SC211) nennt nur «mounting holes using M3 screws» und 20 × 20 × 3,85 mm; Lochabstand und Lage stehen nur in einer
> Zeichnung (Bild). Im Modell angenommen: **2 × M3 je Stern, 15 mm Mitte–Mitte, übereinander (z)**. Parameter
> `STERN_LOCH_ABST`, `STERN_LOCH_WINKEL` (90 = übereinander, 0 = nebeneinander), `STERN_SCHRAUBE` («M3» / «M2»).

Koordinaten am Klotz: **x** Tiefe (0 = Rückseite, 15 = Vorderseite mit den Sternen), **y** Breite (0 = Aussenseite zur
linken Lasche, 24 = Innenseite zum Kopf), **z** Höhe (0 = unten).

| Merkmal | Mass (mm) | Toleranz / Bemerkung |
|---|---|---|
| Aussenmass B × T × H | **24 × 15 × 64** | B und T −0,1 / −0,2 (Schacht 24,4 × 15,4), H ±0,1 |
| Kanten | 0,5 × 45° gebrochen | gleitet im gedruckten Schacht |
| Werkstoff | Alu EN AW-6060 oder 6082 (AlMgSi) | blank oder natur eloxiert (Gewinde vorher schneiden) |
| Vorderseite | plan, Ebenheit 0,05, Ra ≤ 1,6 | Wärmeübergang über das Pad zu den Sternen |
| Stern weiss (ILS ILH-ON01-STWH-SC211-WIR200) | Mitte y 12 / z 49, Ø20 | **geschraubt** + Wärmeleitpad 0,25 |
| Stern IR 850 nm (ILS ILH-IN01-85SL-SC211-WIR200) | Mitte y 12 / z 15, Ø20 | wie oben (IR-Stern 4,2 hoch) |
| Abstand Sterne Mitte–Mitte | **34** | |
| **Gewinde Sterne (neu)** | 4 × **M3, 5 tief** (Kernloch Ø2,5 × 5,5), bei y 12 / z **7,5 · 22,5** (IR) und **41,5 · 56,5** (weiss) | **Lochabstand 15 = Annahme – nachmessen!** Schrauben M3 × 6 ISO 7380 + Kunststoff-Scheibe 0,5 |
| Litzenlöcher | 2 × **Ø3 durch** (x), bei y 18 / z 27,5 und z 36,5 | zwischen den Sternen, zur Innenseite; entgraten |
| Gewinde hinten | 2 × **M3, 6 tief** (Kernloch Ø2,5 × 7), bei y 9 / z 12 und z 52 | Schrauben M3 × 8 durch die Rückwand (4) des Schachts |
| **Taschen hinten (neu)** | 4 × **7 tief**, Ecken R 2 (Fräser Ø4): y 13,5–21,5 / z 3–23 · y 13,5–21,5 / z 41–61 · y 2,5–11 / z 17,5–30 · y 2,5–11 / z 34–46,5 | Vorderplatte 8 mm bleibt voll; Stege ≥ 2,5 zu Gewinden und Litzenlöchern, Rand 2,5 / 3 |
| Volumen / Gewicht | ca. 19,0 cm³ / ca. **51 g** (Runde 10 voll: 61 g) | Dichte 2,70 g/cm³ |
| Stückzahl | 1 | |

Hinweise:
- Die Sterne stehen vorne 0,25 (Pad) + 3,85 / 4,2 mm vor; sie laufen beim Einschieben in einer Rinne vorne im Schacht. Die
  Schraubenköpfe (1,65 + Scheibe 0,5) liegen unter dem Rand der Linse: 0,7 mm Luft.
- Wärme (Runde 11, 51 g = 46 J/K, ohne Abgabe gerechnet): 5 Min. ein Stern +9,8 K, beide Sterne +19,5 K (Runde 10: +8 / +16 K).
  Darum höchstens ca. 5 Min. am Stück, dann Pause (MoveEye begrenzt das).
- Schwerpunkt neu ausgeglichen: Klotz-Mitte x −8,4 (Runde 10: −7,0), `V6_KL_XC`.
