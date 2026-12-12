# MoveEye · Verkabelung Raspberry Pi 5 (Gehäuse 6.3.2)

Zwei Übersichten, erzeugt aus `Quellcode/pinout_pi5.py` und `Quellcode/stromlaufplan.py`
(Daten wie in `bau.json` → `verkabelung`, Standardbelegung MoveEye 4.78.1):

- **Pinout** – 40-Pin-Stecker, jede belegte Leitung mit Bauteil (Buchstabe A–H): `Bilder/MoveEye_Pinout_Pi5.jpg`
- **Stromlaufplan** – Ladebuchse → Sicherung → X1206 → Pi und 5-V-Schiene, 3,3 V, Signale: `Bilder/MoveEye_Stromlaufplan.jpg`

![Pinout](../Bilder/MoveEye_Pinout_Pi5.jpg)

![Stromlaufplan](../Bilder/MoveEye_Stromlaufplan.jpg)

## Wichtig

- GPIO 6 (Pin 31) und GPIO 16 (Pin 36) gehören dem Geekworm X1206 – dort nichts anderes anschliessen.
- GPIO 5 (Pin 29) ist der PIR-Bewegungsmelder.
- Zusatztasten (Vorschlag, kommt mit MoveEye 4.79): GPIO 19 / 25 / 20 / 21, je gegen GND.
- Jeden 5-V-Ausgang zuerst ohne Last messen (5,0–5,2 V). Nie unter Strom verkabeln.

## OFFEN (noch zu klären)

| Punkt | Stand |
|---|---|
| Wert der Vorwiderstände (2 W) für Lampe weiss und Lampe IR | **OFFEN** – je nach LED, `bau.json` → `verkabelung` → `lampen` / `lampen_ir` («unklar») |
| Belegung des 10-poligen Wärmebild-Kabels (MX1.25) | **OFFEN** – nur aus dem Waveshare-Wiki, nicht am echten Modul geprüft (`therm`, «unklar») |
