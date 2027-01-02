# Gehäuse v7 Beta-2: Liste zum Umbau aus der Platzprüfung mit allen Komponenten

Stand 29.12.2026, gerechnet am 3D-Modell mit allen Bauteilen (`Quellcode/beta7/beta7_komp_a.py`, `beta7_komp_b.py`), nichts gedruckt.
Befunde zu Beta-2; was davon in Beta-3 umgesetzt ist, steht am Schluss. «Angenommen» = Mass oder Lage nicht nachgemessen.

## Berührt sich
| Wo | Was | Mass | Vorschlag |
|---|---|---|---|
| Kammklemme 10 / 11 | Schürze zu nah an allen 4 Schrauben und Einsätzen | 0,79 mm bis zur Schraubenachse (nötig 2,1) | Schürze aussparen, zuerst am echten Teil ansehen |
| Deckel 02 / U-Teil 45 | Köpfe der 2 Deckelschrauben (80 / 3,5) und (80 / 128,5) | 1,0 mm im U-Teil (Kopfhöhe 3 mm angenommen) | flache Köpfe oder Mulde im U-Teil |
| Innenhalter 16 | Schrauben M3 × 10 | 1,8 mm zu lang, stossen in den Boden | M3 × 8 |
| Kamera-Flachkabel (Kopf) | Dom der Deckelschraube (80 / 128,5) | geradeaus nicht möglich | Falte davor, so gezeichnet (angenommen) |
| Kabel Taster | geplanter USB-Hub | 14 mm³ | Kabel anders führen |

## Zu wenig Platz oder Halt
- **Moosgummi am X1206:** liegt nur an drei Ecken 1,0 bis 1,5 mm auf, vorne rechts gar nicht.
- **Schaumstoff 3 mm unter dem X1206:** im Modell sind dort nur 0,5 mm frei.
- **Temperaturfühler:** Bodentasche 27 mm lang, übliche Hülsen sind länger (angenommen): nachmessen.
- **Soundkarte:** rechts nur 16 mm bis zur Wand, reicht nur für einen Winkelstecker.
- **USB-Hub (geplant):** 0,9 mm zum Unterteil, 2,0 mm zum Pi.

## Kein Halter oder keine Öffnung im v7
- MOSFET-Module (3), Sicherung, Lagesensor, Luftdrucksensor, Relais und USB-Hub haben keinen Halter, das Relais keine Buchse nach aussen.
- RGB-Lade-LED: keine Öffnung und keine Fassung. Ladebuchse und Taster: Löcher in der Rückwand werden von Hand gebohrt.

## Listen und Anleitung
- 15 Löcher ohne Schraube in der Einkaufsliste v7: Seitendeckel 3, Camera Module 3 4, Wärmebild 2, Servos 5, Klemmschraube Lampenhalter 1.
- Abstandhalter unter dem Pi (4 Stück, 18 mm angenommen) fehlen in Einkauf und Montage.
- Weitwinkel-Kamera: Montage sagt M2 × 4, bau.json M2 × 6. Madenschraube M3 des IR-Moduls: kein Loch im Druckteil.

## Umgesetzt in Beta-3 (Freigabe 29.12.2026 23:58)
- Kammklemme 10 / 11 (engere Ecken), Mulden im U-Teil 45, Innenhalter mit M3 × 8, breitere Lippen für das Moosgummi.
- Listen und Montage: alle 15 Schrauben (5 davon liegen den Servos bei), 4 Abstandhalter unter dem Pi (18 mm, angenommen).
- Weitwinkel-Kamera überall M2 × 4: Platine 1 mm, 3 mm im Dom, die Spitze bleibt 1,4 mm vor der Aussenfläche. Mit M2 × 6 stiessen die zwei
  oberen Schrauben durch die Stirnwand (Wand 2,5 mm). `bau.json` nennt weiter M2 × 6 und gilt für v6.
- **Weiter offen:** Halter für MOSFET, Sicherung und geplante Teile, Öffnung für die Lade-LED, Tasche des Temperaturfühlers, Madenschraube des IR-Moduls.

## Umgesetzt in Beta-4 (Nr. gehaeuse-6, 02.01.2027)
- Öffnung und Halter für die RGB-Lade-LED, Loch Ø 12 für die Ladebuchse mit Haube 43, Mulde und Schlitz für die Folientastatur. Weitere Taster bohrt der Besitzer selbst.
- Pi 7 mm tiefer, 29 mm Platz darüber für eine SSD-Karte mit zwei Lüftern (angenommen). Lüfterhalter 20 und Luftkanal 21 entfallen in v7.
- **Weiter offen:** Halter für MOSFET, Sicherung und geplante Teile, Tasche des Temperaturfühlers, Madenschraube des IR-Moduls.
