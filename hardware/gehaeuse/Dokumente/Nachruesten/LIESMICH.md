# Nachrüsten (provisorisch) – Führung für den Taster PSW (Gehäuse 6.3.5, 13.12.2026)

> **Provisorisch:** wird später fest ins Gehäuse übernommen (eigene Gehäuse-Version, [../Gehaeuse_Nachtraege.md](../Gehaeuse_Nachtraege.md)
> Punkt 6). Masse aus einem Foto geschätzt – vor dem Bohren nachmessen. Noch nicht gedruckt und nicht erprobt.

In der Werkstatt «Bauen» (MoveEye und Simulator) unter **Drucken → «🔧 Nachrüsten (provisorisch)»**: STL laden, Material, Druck,
Einbau, Vorschau und Skizze. Texte (5 Sprachen) in `bau.json` → `nachruesten`.

Der Taster PSW des Geekworm X1206 sitzt seitlich an der vorderen Platinenkante und zeigt zur vorderen Wand (ca. 24 mm hinter der
Innenwand, ca. 52 mm von der linken Innenwand). Eine Führung an der Innenwand lenkt einen Zahnstocher durch ein Loch Ø 3 auf den Taster.

| Datei | Teil | Material | Druck |
|---|---|---|---|
| `Taster_Fuehrung.stl` | Führung: Flansch 18 × 18 × 2, Röhrchen 22 lang, innen Ø 3,2, aussen Ø 7 | PETG | Flansch unten, ohne Stützen, 100 % |
| `Taster_Stopfen.stl` | Stopfen: Kopf Ø 6, Zapfen Ø 2,9 × 3, Lasche | TPU (empfohlen) oder PETG | Kopf unten, ohne Stützen |

Vorschau: `Taster_Teile_Vorschau.jpg` · Skizze (Schnitt): `Taster_Fuehrung_Skizze.jpg` · Erzeuger: `teile.py` (trimesh), `skizze.py`.

**Einbau:** 1. Moosgummi einlegen. 2. Höhe der Tastermitte messen. 3. Von aussen Ø 3 bohren, aussen leicht ansenken.
4. Zahnstocher durchs Loch bis auf den Taster. 5. Führung innen drüberschieben, Flansch an die Innenwand kleben. 6. Zahnstocher drin
lassen, bis der Kleber hart ist. 7. Einschalten = Zahnstocher durchs Loch, kurz drücken; Loch mit dem Stopfen schliessen.
