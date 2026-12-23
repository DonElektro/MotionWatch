# Übergabe: Grafik «Campingplatz» (Paket 1 und 2)

Stand 22.12.2026 · Zweig `wip-gfx-camping`, Ausgangspunkt main `b85ea9c5` (Sim 3.121.0) · keine Versionsnummer gesetzt,
nicht veröffentlicht. Entscheide des Besitzers: Codewort 22.12.2026 16:08; Bäume nicht anfassen (16:18); Boden und Gras hier
drin lassen, aber diese Übergabe schreiben (16:22).

## Worauf das andere Release (Bäume und Oberflächen) achten muss

| Thema | Achtung |
|---|---|
| **Bäume: hier NICHTS geändert** | **Erledigt mit Sim 3.125.0.** Fund für das andere Release: 8 Fernbilder haben 0 % Blätter (`texturen/baum_imp_{ahorn,birke,buche,eiche,esche,hasel,laerche,obst}.webp`, grüner Kanal = Blatt). Diese Bäume sehen auf Distanz auch im Sommer kahl und fast schwarz aus, in allen Szenen. Wahrscheinliche Ursache: `werkzeuge/baum_impostor.gd` setzt keine Jahreszeit und lief im Dezember («bare»). Vorschlag: dort `main.season = "7"` setzen und diese 8 neu backen. Nicht ausprobiert. |
| **`shaders/grass.gdshader`** | Hier nicht geändert, aber gelesen: `camping_umgebung.gd _boden_shader()` setzt einen Zusatz in den Code ein. Zwei Ankerzeilen müssen genau einmal vorkommen: `shader_type spatial;` und `c = mix(c, snow.rgb * (0.92 + 0.08 * fine), snow_amount);`. Im Zusatz gebraucht: `w`, `c`, `noise_tex`, `snow_amount`. Ändert sich der Anker, bleibt der Boden ohne Relief (Warnung im Log), der Test meldet «Boden mit Zusatz». |
| **`boden_nah.gd tuft_mesh(1)`, `halme_nah.gdshader`, `boden_halme.png`** | Werden hier mitbenutzt. Andere Höhe, Dichte oder Helligkeit ändert auch das Gras auf dem Campingplatz. Farbabgleich: `GRAS_HELL` in `camping_umgebung.gd`. Das Gras muss kurz bleiben (höchstens 25 cm): die Kameras von MoveEye sollen Igel und Hasen sehen. |
| **`boden_streu.gd`** (`rock_mat`, `rock_mesh("round")`, `pebbles_mesh(1)`, `weather_mats`, `on`) und **`bergtal_texturen.gd`** (`relief_on`, `tex`) | Mitbenutzt: Namen und Parameter nicht ändern oder hier nachziehen. |
| **`gras.gd fine_mesh`, `vegetation.gd _clump / _tall`** | An diesen Netzen erkennt `_gras_bauen()` die alten Halme im 15-m-Ring und nimmt sie aus dem Bild. Neue Netze dort eintragen, sonst stehen beide Gräser übereinander. |
| **`main.gd flat_nodes`** | Ab Eintrag 2 die Hügel-Kugeln: hier auf Ebene 0, solange die Szene steht (`_exit_tree` stellt sie zurück). |

## Gemeinsame Datei, die geändert ist

Nur `scripts/scenes.gd`: `const Schoen`, je ein Aufruf hinter `if Schoen.an(m)` in `caravan`, `bike`, `flag`, `laundry`, `_camping`
(Zelt, Tisch mit Kühlboxen, Grill) und einer in `build_legacy` (Umgebung). Beim Zusammenführen alle behalten.
Das **Velo** steht neu bei `pos_of(44, 6)` statt `pos_of(32, 6)`: es steckte 37 cm im Zelt, jetzt 78 cm Abstand. Hindernis, Ziel der
Diebe und Wärme-Zwilling sind mitgewandert.

## Neue Dateien

| Datei | Inhalt |
|---|---|
| `scripts/schoen_netz.gd` | Baukasten: ein Ding = ein Netz mit wenigen Oberflächen |
| `scripts/camping_schoen.gd` | Wohnwagen, Tür, Firstzelt, Velo, Tisch, Kühlboxen, Grill, Fahne, Wäsche |
| `scripts/camping_umgebung.gd` | Berge, Boden, Gras, Steine |
| `shaders/zeltstoff`, `tuch_schoen`, `camping_berge`, `camping_berge_einfach` (`.gdshader`) | Stoff, Tuch, Berge |
| `werkzeuge/camping_schoen_test.gd` | Test ohne Bild (kommt im CI von selbst dazu) |
| `werkzeuge/camping_bilder.gd` | Bilder und Tempo alt gegen neu (`--vergleich 10`) |

## Regeln, die bleiben müssen

- Die alten Teile werden weiter gebaut und nur ausgeblendet (`alt_weg`): Wärmebild (Ebene 2), Zufallszahlen und Hindernisse bleiben gleich;
  `licht.gd` findet das Zelt am alten `PrismMesh` und die Fenster am Leucht-Material.
- `MW_CAMPING=alt` oder der Prüfstand (`--quality`): altes Aussehen (ausser dem Ort des Velos).
- Lite / «einfach»: schlichte Formen, Berge mit Farbe pro Eckpunkt, Boden und Gras wie bisher.

## Tempo (ohne Grafikkarte gemessen, Rechenzeit pro Bild)

| Stufe | Übersicht | Zelt | Berge | Grenze |
|---|---|---|---|---|
| «einfach» | -7 % | -5 % | -2 % | nicht langsamer |
| «mittel» | +15 % | +31 % | +26 % | höchstens 50 % (Besitzer 17:18, vorher 25 %) |

960 × 540, Median, alt gegen neu im selben Lauf (`camping_bilder.gd --vergleich`). Die Werte schwanken um etwa ±8 %. «Mittel» ist in der
Reihenfolge alt / neu / alt / neu gemessen, «einfach» alt / neu / neu / alt (ein früherer Lauf in der ersten Reihenfolge gab dort +3 … +9 %;
danach kam noch das durchscheinende Licht der Stoffe weg).

## Paket 2 (Freigabe des Besitzers 22.12.2026 18:21, Zweig `wip-gfx-camping2`, baut auf `be0f095` auf)

- **Korrektur zu Paket 1:** In `be0f095` hängen T-Shirts und Hosen an der Wäscheleine verkehrt herum (`tuch_schoen.gdshader`). Darum
  diesen Zweig nehmen, nicht nur `be0f095`.
- `camping_schoen.gd`: `an()` gilt jetzt in allen Szenen (Wohnwagen mit Türsensor, Velo, Fahne, Wäscheleine), `an_platz()` nur auf dem
  Camping-Platz (Zelt, Tisch, Kühlboxen, Grill, Boden, Berge). Das Schweizerkreuz trägt nur eine rote Fahne.
- Neu geändert: `bib_objekte.gd` (`add`, `_part`, `_netz`, `finish`: Wohnwagen der Nachbarn aus `camping_schoen.nachbar()`, alle Wagen eines
  Felds in gemeinsamen Netzen, die alten Teile nur noch im Wärmebild) und `szenenplus.gd` (Nachbar auf dem vollen Platz).
- Unverändert: verlassener Wohnwagen (`old_caravan`), Wohnmobile, Velos in Veloständern und Velos, auf denen jemand fährt.
- Tests: `werkzeuge/camping_schoen_welten_test.gd` (10 Szenen: gleiche Lage, gleiche Wärme-Zwillinge). Bilder und Tempo:
  `werkzeuge/camping_welten_bilder.gd`.
- Tempo (ohne Grafikkarte): «einfach» voller Platz -5 %, Stellplatz mit Nachbarn -2 %; «mittel» +7 % und -4 %.

## Offen

- Beim Zusammenführen: `python3 werkzeuge/landkarte.py`, Nummer, `neu_data.gd` und `UEBERGABE.md` setzt der Integrator.
- Die rote Fahne trägt neu ein Schweizerkreuz (Vorschlag, im Shader `form` 3; `form` 0 = einfarbig wie vorher).
- Nach der Messung wurden nur noch Farbwerte geändert (Gras und Boden heller).
- Bestehende Tests: 8 geprüft, alle grün. `frei_erkunden_test` und `mover_fahrwerk_test` messen Tempo: mit Nebenlast waren sie einmal rot, allein grün (`frei_erkunden_test` war auf main ebenfalls einmal rot).
- Nicht geprüft: Tempo auf echter Grafikkarte, Browser-Fassung, Stufen «Hoch» und «Ultra» (Forward+).
