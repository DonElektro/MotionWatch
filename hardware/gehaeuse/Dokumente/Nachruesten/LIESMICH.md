# Spezialteile (provisorisch) – Gehäuse 6.3.6, 13.12.2026

> **Provisorisch:** diese Halterungen kommen später fest ins Gehäuse (eigene Gehäuse-Version, [../Gehaeuse_Nachtraege.md](../Gehaeuse_Nachtraege.md))
> – jedes Teil **entfällt mit der Gehäuse-Beta**. Masse zum Teil aus Fotos geschätzt: vor dem Einbau nachmessen. Noch nicht alle gedruckt.
> Innenhalter, Lüfterhalter und Luftkanal bleiben separate Teile (nicht hier).

In der Werkstatt «Bauen» (MoveEye und Simulator) unter **Drucken → «🔧 Spezialteile (provisorisch)»**: STL laden, Material, Druck,
Einbau, Vorschau / Skizze; darunter **«🧩 Platte zusammenstellen»** (beliebige Teile anhaken → 3MF für den Bambu X2D). Texte (5 Sprachen)
in `bau.json` → `nachruesten`. (Ordnername `Nachruesten` bleibt; bis Gehäuse 6.3.5 hiess der Abschnitt «Nachrüsten (provisorisch)».)

| Datei | Teil | Material | Druck |
|---|---|---|---|
| `Taster_Fuehrung.stl` | Führung Taster PSW: Flansch 18 × 18 × 2, Röhrchen 22 lang, innen Ø 3,2, aussen Ø 7 | PETG | Flansch unten, ohne Stützen, 100 % |
| `Taster_Stopfen.stl` | Stopfen: Kopf Ø 6, Zapfen Ø 2,9 × 3, Lasche | TPU (empfohlen) oder PETG | Kopf unten, ohne Stützen |
| `MoveEye_06_Kopf_SG90_provisorisch.stl` | Kopf für den Tilt-Servo SG90 (statt 06) | PETG oder ASA | offene Seite unten, ohne Stützen, 20 % |
| `MoveEye_07_Seitendeckel_SG90_provisorisch.stl` | Seitendeckel SG90 (statt 07) | PETG oder ASA | flach, ohne Stützen, 40 % |
| `Drehservo_Adapter_2_5mm.stl` | Dreh-Servo-Adapter 2,5 mm (FT90M, zwischen Horn und Drehteller) | PETG oder ASA | Platte unten, ohne Stützen, 100 % |
| K1–K4 (`../../../gehaeuse_v6_beta/klebehalter/`, Teile 38–41 im v6-ZIP) | Klebehalter K1–K4 | PETG | Klebefläche unten |

**Druckplatte «Zusatzteile»:** `MoveEye_Platte_Zusatzteile_X2D.3mf` – alle Teile oben einmal, X2D-Bett (für beide Düsen 235,5 × 256 mm
genutzt, 5 mm Rand). Erzeugt von `werkzeuge/werkstatt_unterlagen.py` mit `werkzeuge/platte_packen.py` (auch bei jedem Bau von MoveEye).

Erzeuger: `teile.py` (Taster, trimesh), `skizze.py`, `kopf_sg90.py` (aus der v6-Quelle `../../Quellcode/v6/`, Masse SG90 des Besitzers),
`adapter.py`. Vorschau: `Taster_Teile_Vorschau.jpg`, `Kopf_SG90_Vorschau.jpg` · Skizze: `Taster_Fuehrung_Skizze.jpg`,
Servo-Messskizze: `../Servos/SG90_Messskizze.jpg`.

**Einbau Taster:** 1. Moosgummi einlegen. 2. Höhe der Tastermitte messen. 3. Von aussen Ø 3 bohren, aussen leicht ansenken.
4. Zahnstocher durchs Loch bis auf den Taster. 5. Führung innen drüberschieben, Flansch an die Innenwand kleben. 6. Zahnstocher drin
lassen, bis der Kleber hart ist. 7. Einschalten = Zahnstocher durchs Loch, kurz drücken; Loch mit dem Stopfen schliessen.

**Dreh-Servo-Adapter:** Horn des FT90M in die Tasche unten, Zapfen oben in die Mulde des Drehtellers; Hornschraube länger nehmen.
