# Übergabe: Kapitel 7 «Die Karte des Grossvaters» (22.12.2026, 21:26)

Von: MoveEye-Haupt-Chat. An: eigener Chat nur für Kapitel 7 (später 8).
Zweig: `wip-kapitel7` im Repo DonElektro/MotionWatch. Auftraggeber: Elektro (der Besitzer).

## 1. Auftrag jetzt: nur das PROBESTÜCK fertig machen
Vom Besitzer am 22.12.2026 um 20:33 mit dem Codewort freigegeben: Karte (Skizze 3) und Probestück.
Den Rest von Kapitel 7 und Kapitel 8 erst bauen, wenn er das Probestück gesehen und dafür das Codewort gegeben hat.

Ziel: Er sieht 5–6 gute Bilder (so, wie ein Spieler es sieht) und entscheidet, ob das Tal so aussieht, wie er es sich vorstellt.

## 2. Dateien in diesem Ordner
| Datei | Inhalt |
|---|---|
| `Kapitel7_Entscheide.md` | alle Entscheide, teils wörtlich. Gültig ist der letzte Nachtrag |
| `Kapitel7_Karte.svg` | Skizze 3, freigegeben |
| `k7_weg.json` | 227 Wegpunkte [x, z] vom Spalt (-1404, 884) bis zur Höhle (-735, -830), Rastplatz etwa (-1226, 32) |

Das Wichtigste daraus: kleines, verwinkeltes Tal, Wände mit Moos immer sichtbar (15–30 m breit), etwa alle 40–60 m eine
Biegung, idyllisch und malerisch, goldener Frühsommer. Vorbild ist die Art von «Uncharted»: Der Weg ist klar, trotzdem gibt es
ein wenig zu erkunden. Das bisherige Tal (Kapitel 6) war ihm zu weit, zu gerade und zu wenig malerisch.
Einstieg am nächsten Morgen: Der Steinbock zeigt einen verborgenen Spalt hinter dem Zeichen.

## 3. Stand (Commit 4fe571e, Zwischenstand)
Gebaut, rund 2100 Zeilen:
| Datei | Aufgabe |
|---|---|
| `simulator3d/scripts/kit_k7_gelaende.gd` | Form des Tals (Achse, Nischen, Felsnasen, Bach, Pfad), nur Rechnung |
| `simulator3d/scripts/kit_k7_welt.gd` | das Bild: Boden, Felswände, Dach, Bach, Wasserfälle, Pflanzen, Licht, Steinbock |
| `simulator3d/scripts/kit_k7_daten.gd` | Kapitel-Daten, noch ohne Dialoge, Rätsel und Stimmen |
| `simulator3d/scripts/kit_k7.gd`, `k7_boden.gd` | Regeln und Boden, gleiche Schnittstelle wie Kapitel 6 |
| `simulator3d/shaders/k7_fels.gdshader` | Fels mit Moos |
| `simulator3d/scripts/kit_abenteuer.gd` | `KAPITEL_PROBE := [7]`: in keinem Menü, wird nicht gespeichert |
| `werkzeuge/kit_k7_test.gd`, `kit_k7_bilder.gd`, `kit_k7_karte.gd` | Test, Bilder, Karte mit Zahlen |

Der gebaute Abschnitt: dunkler Gang im Spalt (~29 m), verwinkeltes Tal, Blumenwiese am Bach, eine Nische; Pfad 306 m.
Der Weg weicht bis etwa 30 m von der Skizzenlinie ab, weil er mehr Biegungen hat.

**Geprüft (ohne Bild, «K7-Test OK», gegen 21:12):** Die Figur läuft den ganzen Pfad und in die Nische. Maggie kommt mit und steckt nie im
Fels. Die Kamera ist nie im Fels (0 von 2473 Bildern). Niemand kommt über die Wand (50 Versuche). Nach dem Ende gilt wieder das Bergtal.

**NICHT geprüft:** Aussehen. Es gibt noch kein einziges fertiges Bild. Ebenso offen: Rechenlast gegenüber Kapitel 6, Handy und Web,
echtes Spielen mit Controller, die Tests der Kapitel 1–6 nach der Änderung in `kit_abenteuer.gd`.

## 4. Nächste Schritte
1. Bilder rechnen (`kit_k7_bilder.gd`, Aufruf im Kopf der Datei), zuerst `--nur blick,wiese`, und selbst kritisch ansehen.
2. Aussehen verbessern, bis Fels, Moos, Licht, Bach und Wiese stimmig sind. Nichts Halbfertiges zeigen.
3. Rechenlast mit `--messen 8` und `--kapitel6` vergleichen (Ziel: nicht mehr als Kapitel 6), dazu eine einfache Stufe fürs Handy.
4. K7-Test und Spiel-Kamera-Test nochmals.
5. Elektro 5–6 Bilder zeigen (Blick aus dem Spalt, Biegung, Bach, Wiese, Nische, Steinbock) und ihn entscheiden lassen.

## 5. Umgebung einrichten
- **Repo nur flach holen**, die volle Geschichte ist über 12 GB gross:
  `git clone --depth 60 --branch wip-kapitel7 <Repo>`, danach `git fetch --depth 60 origin main`.
- Godot 4.3: `https://github.com/godotengine/godot/releases/download/4.3-stable/Godot_v4.3-stable_linux.x86_64.zip`.
  Vor dem ersten Lauf einmal importieren (wie im CI, `.github/workflows/ci.yml`).
- `HOME` für Tests auf einen Ordner unter `/tmp` setzen, sonst brechen Tests ab.
- Ohne Grafikkarte unter `xvfb-run` ist Rendern sehr langsam. **Nie zwei Godot gleichzeitig**: Je Lauf bis 1,2 GB Speicher,
  der Kernel hat hier deswegen Läufe beendet.
- Tests ohne Bild dürfen bis 31.12.2026 auf den HP: `docs/regeln/Testen_CI.md`, «HP-Testweg», Zweigname `hp-test/kapitel7`.
  Der HP rechnet einen Auftrag aufs Mal, andere Helfer warten auch. Höchstens ein Lauf in der Schlange, nie fremde abbrechen.

## 6. Grenzen
- **Nicht veröffentlichen**, kein `release.py`, keine Versionsnummer setzen, main nicht anfassen, nur `wip-kapitel7` (und `hp-test/kapitel7`) pushen.
- Keine fremden Zweige ändern. In diesem Zweig steckt auch die noch nicht veröffentlichte Campingplatz-Grafik (Sim 3.124.0): nicht ändern.
- Keine Passwörter, Schlüssel, privaten Namen oder Kanalnamen in Dateien. Vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.
- Projektregeln: `CLAUDE.md` und `docs/regeln/`.

## 7. Rückgabe an den Haupt-Chat
Wenn Elektro zufrieden ist, schreibt der Kapitel-7-Chat einen kurzen Text zum Einfügen: Zweig, Commit, was gebaut und geprüft ist,
was nicht geprüft ist, 3–4 Schritte «So testest du». Der Haupt-Chat veröffentlicht.
