# Bauplan: Landschaft von Kapitel 2, 4 und 5 im Stil von Kapitel 7

Stand 23.12.2026, 21:30, Karten-Chat. **Nur gelesen und geplant, nichts gebaut, nichts laufen gelassen** (hier gibt es kein Godot).
Grundlage: `wip-land-probe` 819078c (Probestück Kapitel 6 mit den Bausteinen `stil_*.gd`), darunter main 5a7c3c5.
**Gebaut wird erst, wenn dem Besitzer das Probebild von Kapitel 6 gefällt.** Rahmen (Codewort 21:01): rein optisch.

## 1. Kurz
| Kapitel | Welt | Wetter, Zeit | Was sich ändert | Aufwand |
|---|---|---|---|---|
| 2 | Schlucht, 15 bis 19 m tief (`SCHLUCHT`) | Tag 10:30, Regen in der Rückblende, Nacht am Lager | Fels, Boden, Wasser, Farn und Bäume, Licht | gross |
| 4 | Couloir im Nebel (`SCHLUCHT`), Biwak | Nebel 9:30, danach klar, Nacht | Fels, Stufen, Biwak, wenig Licht | klein |
| 5 | Grat (`SCHLUCHT` mit `grat`), Gipfel, Kammer | Nacht 3:12, Sturm, Sonnenaufgang | Fels am Grat, Zähne, Kammer, Morgenlicht | mittel |

**Einfachste Lösung:** ein neuer Shader für die Schlucht, eingeschaltet nur für diese drei Kapitel. Der alte Fels bleibt für alle anderen und für «einfach», Lite, Web und den Pi.
Reine Arbeit etwa **3 bis 5 Stunden**, mit 3 Assistenten rund **2 bis 3 Stunden**. Dazu Bilder und Tests auf dem HP, etwa **1 bis 2 Stunden**. Unsicherheit **mittel**: die Helligkeit braucht erfahrungsgemäss mehrere Runden.

## 2. Was ich im Code gefunden habe
1. **Eckpunktfarbe:** `k7_fels.gdshader` liest r = Licht, g = Moos, b = nass. `kit_schlucht.bauen()` schreibt dort Farbe (rgb) und Schatten (a). `k7_fels` einfach einzusetzen ergäbe überall Nässe und falsches Licht.
2. **Boden und Wand sind ein Netz.** `FELS_SHADER` mischt nach Steilheit: steil = Fels, flach = Eckpunktfarbe (Kies, Moos, Weide). `k7_fels` kennt keinen Boden, er würde Weide und Kies auch zu Fels machen.
3. **Der alte Fels wird geteilt.** `Schlucht.fels_material()` benutzen auch `kit_k6_schlucht.gd` (erbt von `kit_schlucht.gd`), `kit_k6_welt.gd`, `k6_boden.gd` und `kit_kammer.gd` (Kapitel 5 **und** 6). `par.fels()` benutzen Kapitel 2 bis 7. Diese zwei Funktionen dürfen sich ohne Schalter nicht ändern.
4. **Kisten und Kugeln haben keine Eckpunktfarbe.** Mit `k7_fels` wären sie ganz nass; dafür gibt es `StilFels.quader()` und `StilFels.faerben()`.
5. **Helligkeit:** `k7_fels` hat den Ton 0.47 und deckelt bei 0.62, der alte Fels liegt bei 0.58 bis 0.80. Kapitel 7 gleicht das mit Umgebungslicht 1.95 aus. `kit_abenteuer._licht()` begrenzt hier auf 0.55 bis 0.75. Ohne Anpassung wird die Schlucht **zu dunkel**.
6. **Reihenfolge des Lichts:** Kapitel 7 setzt sein Licht mit `process_priority = 100` nach `_licht()`. Kapitel 4 (`kit_k4.gd`, 1000) setzt danach Nebel und Nacht. Auch Kapitel 5 setzt eigene Nachtwerte.
7. **Kapitel 4 im Wärmebild:** `kit_schlucht` baut ein zweites Netz auf Ebene 2 (12 °C). Es teilt sich das Netz, nicht das Material, und bleibt unberührt.
8. **Kamera:** `kugeln` (Brocken, Platten) halten die Kamera frei. Neue grosse Steine müssen dort hinein oder gleich gross wie die alten bleiben.
9. **Zufall mit festem Startwert:** `_details()` zieht alles aus einer Reihe (`seed 7411`, Grat `5252`). Ein zusätzlicher `rng`-Aufruf mittendrin verschiebt alle folgenden Steine und damit `kugeln`. Neues bekommt einen **eigenen** Zufall.

## 3. Bauweise
**Schalter:** `static func stil_an(m, kapitel) -> bool` in `stil_fels.gd`: nur Kapitel 2, 4, 5, nicht Lite, nicht «einfach», nicht `MW_STIL=alt`. Alles Neue fragt nur diese Stelle. Damit bleibt der Vergleich vorher / nachher jederzeit möglich.

**Neuer Shader `shaders/stil_schlucht.gdshader`** (`k7_fels.gdshader` bleibt unverändert, Kapitel 7 ändert sich nicht):
- Fels wie `k7_fels`: Weltkoordinaten, Schichten, Fugen, Wasserstreifen, Moos, Foto-Relief aus `boden_relief.gdshaderinc`.
- `COLOR` bleibt wie heute (Bodenfarbe und Schatten), Licht / Moos / Nässe kommen neu über `CUSTOM0` (`ARRAY_CUSTOM_RGBA8_UNORM`). Die Mischung nach Steilheit bleibt (0.55 bis 0.85), der Boden bekommt Foto-Gras und Foto-Geröll statt Farbflächen.
- Regler: `tint`, `moos_k`, `hell` (Helligkeit je Kapitel), `boden_k`.
- `CUSTOM0` wird aus schon berechneten Werten gefüllt: Licht aus `_ao()`, Moos aus Tiefe und Fuss der Wand, nass nahe Bach, Kanal und Fall. **Kein Eckpunkt verschiebt sich.**

| | Ton | Moos | Schnee / nass |
|---|---|---|---|
| Kapitel 2 | warm, `TON_KALK` (0.60 / 0.555 / 0.46) | 1.0, unten dicht | nass am Bach und an den Fällen |
| Kapitel 4 | kühler, etwa 0.52 / 0.51 / 0.48 | 0.35 | leicht feucht (Nebel) |
| Kapitel 5 | grau, etwa 0.55 / 0.55 / 0.54 | 0.15, nur Flechten | trocken |

Die Zahlen sind Startwerte, sie werden an den Bildern eingestellt.

**Griffe und Kanten:** Die Spielteile (`block`, `wand`, `stein`) behalten Grösse und Decks. `quader()` steht höchstens `rau` vor oder zurück: für alles, worauf man geht oder klettert, `rau ≤ 0.05`, und der helle Streifen an der Kante (`kante: true`, Farbe 0.66 / 0.62 / 0.55) bleibt **unverändert obenauf**. Zu prüfen: Er darf im neuen Licht nicht im Fels verschwinden, sonst heller, nie weglassen. Haken und Stahlseil (K4) und das Fenster für Maggie (K2) bleiben, wie sie sind.

## 4. Pakete, je Assistent eigene Dateien
**H1 · Fels und Schlucht** (zuerst, 60 bis 90 Min.)
`shaders/stil_schlucht.gdshader` (neu), `scripts/kit_schlucht.gd`, `scripts/stil_fels.gd` (nur ergänzen)
1. `stil_an()`, `schlucht_material(m, kapitel)`, dann `CUSTOM0` in `bauen()` nur bei eingeschaltetem Stil. **Nach etwa 30 Min. als ersten Stand abgeben, damit H2 weiterkommt.**
2. `_details()` und `_details_grat()`: gleiche Orte und Grössen, neue Formen: Steine aus `boden_streu.rock_mesh()`, Platten und Simse aus `quader()`, Farn und Lärchen aus den Pflanzen des Bergtals. `kugeln` bleibt gleich.
3. `kit_k6_schlucht.gd` erbt `bauen()`: dort bleibt der Stil **aus** (Kapitel 6 gehört dem Helfer des Haupt-Chats), ausser er wünscht es.

**H2 · Spielteile und Wasser** (60 bis 90 Min., nach Schritt 1 von H1)
`scripts/kit_parcours.gd`, `scripts/stil_wasser.gd` (nur ergänzen)
1. `fels()`, `_box()`, `_wand()`, Trittsteine, Steinmann, Findling: bei `stil_an` `quader()` oder `faerben()` mit `k7_fels`, sonst wie heute.
2. Kapitel 2: `_bach()`, `_fall()`, `wasser` mit `StilWasser.band()`, `Natur.fall_material()`, `gischt()`. `StilWasser` erwartet eine «Welt» mit `m` und `holder`; der Parcours hat beide, die Höhen kommen aus `_H()`. Breite und Lage der Gumpen gleich (daran hängen `gefahren`).
3. Kapitel 1, 3, 6 und 7 laufen durch dieselben Funktionen: Vergleichsbild «gleich wie vorher» je Kapitel.

**H3 · Licht, Biwak, Kammer** (60 bis 90 Min., gleichzeitig mit H1)
`scripts/stil_licht.gd` (nur neue Werte), `scripts/kit_abenteuer.gd` (nur `_licht()`), `scripts/kit_k4.gd`, `scripts/kit_k5.gd`, `scripts/kit_kammer.gd`
1. `_licht()`: am Tag bei `stil_an` am Schluss `StilLicht.setzen(main, StilLicht.SCHLUCHT)`. Startwerte: Sonne 1.6, Umgebung 1.5, Belichtung 1.0, Dunst 0.002. Nacht, IR und Wärmebild unverändert.
2. Kapitel 4: Nebel (0.075), Nebellücken und Nacht bleiben Zahl für Zahl. Biwak-Wände mit `StilFels.material()`.
3. Kapitel 5: Nacht und Sturm bleiben; neu nur Sonnenaufgang und Morgen (ab `s08_licht`). Kammer: gleicher Fels, Kristalle und Bodenhöhe unverändert. `kit_kammer.gd` braucht auch Kapitel 6, darum über den Schalter.

**Zusammenführen** (30 bis 60 Min.): einer allein, Bilder ansehen, Helligkeit einstellen, Tests.

## 5. Prüfen
**Bilder** (`werkzeuge/kit_land_bilder.gd`, HP-Testweg mit `land_bilder_hp.py`): die Orte für Kapitel 2, 4 und 5 sind schon drin, je einmal mit `MW_STIL=alt` und neu. **Zusätzlich nötig:** Stufe mit Kante und Riegelwand mit Fenster (K2), Haken und Biwak (K4), Grat bei Nacht, Messerschneide und Kammer (K5), dazu je ein Bild von Kapitel 1, 3, 6 und 7 als Gegenprobe. Diese Datei gehört dem Helfer des Haupt-Chats: vorher absprechen oder die Orte in einer eigenen Liste führen.

**Tests** (Godot, einer nach dem andern): `kit_figur`, `kit_weg`, `kit_punkt`, `kit_spielpruefung`, `kit_sicht`, `kit_haltung`, `kit_maggie_frei`, `kit_rollen`, `kit_k3`, `kit_k4`, `kit_k4_nebel`, `kit_k5`, `kit_k6`, `kit_k6b`, `kit_k6c`, `kit_k6d`, `kit_spielpruefung_k6`, `kit_k7`, `kit_kette`, `kit_stand`, `k6_welt`, `boden_streu`, `grafik_natur`, `grossvater_web`.
**Achtung:** `betroffen.py` nennt für diese Dateien von den `kit_*`-Tests nur bellen, figur, k5, k7, kette, punkt, stand und weg. **`kit_k4`, `kit_k4_nebel`, `kit_k3`, `kit_k6*`, `kit_sicht`, `kit_spielpruefung` und andere fehlen**, obwohl sie dieselbe Welt laden. Bitte von Hand dazunehmen; warum sie fehlen, habe ich nicht geklärt.
**Neuer Test** `kit_land_test.gd` (H1): mit und ohne Stil gleiche Bodenhöhe an 200 Punkten, gleiche Anzahl Decks, Gefahren, Aktionen und `kugeln`; Kanten vorhanden; bei Lite und «einfach» alles alt; nach `aufraeumen()` nichts mehr in `ground_mats`.

**Bildrate:** `kit_land_bilder.gd` misst sie. Ziel: nicht schlechter als `MW_STIL=alt` auf dem HP bei «mittel». Aussagekräftig nur mit Grafikkarte, nicht mit Xvfb.

## 6. Probleme und Vorschläge
| Problem | Vorschlag |
|---|---|
| **Zu dunkel oder ausgewaschen** (Punkt 5) | `hell` je Kapitel statt an der Belichtung zu drehen, zuerst Kapitel 2 fertig einstellen, dann die anderen |
| **Bildrate:** `k7_fels` liest viel mehr Texturen als der gerechnete Fels, und die Schlucht füllt das ganze Bild | nur ab «mittel»; das feine Moos blendet mit der Entfernung aus; reicht es nicht: weniger Lesungen für Flächen über 40 m Abstand |
| **Kapitel 4:** im dichten Nebel (0.075) sieht man vom neuen Fels wenig | bewusst klein halten: Wände, Stufen, Biwak. Kein eigenes Licht |
| **Kapitel 5 bei Nacht:** dunklerer Fels, Tritte schlechter zu sehen | Ton heller als in Kapitel 7, Kantenstreifen prüfen, Bild mit Stirnlampe als Pflicht |
| **Speicherloch:** Materialien in `m.ground_mats` bleiben nach dem Kapitel liegen | in `aufraeumen()` austragen, wie es `kit_k6_welt.gd` im Probestück macht; Test prüft es |
| **Zwei bauen am selben Ort:** `stil_*.gd` stammt vom Helfer des Haupt-Chats | hier nur **ergänzen**, nichts Bestehendes ändern; nach seiner Freigabe zuerst seinen Stand holen |
| **Web:** `grossvater_web` läuft als Lite | bleibt unverändert, Test ist die Gegenprobe |

## 7. Offen, entscheidet der Besitzer am Bild
1. Gefällt das Probebild von Kapitel 6? Ohne das wird hier nichts gebaut.
2. Danach zuerst **ein Probebild von Kapitel 2** zeigen (Schlucht und Wasserfall), dann erst Kapitel 4 und 5. Das spart Arbeit, falls ihm Ton oder Helligkeit nicht passen.
