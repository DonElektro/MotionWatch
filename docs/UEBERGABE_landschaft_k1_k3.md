# Übergabe: Landschaft von Kapitel 1 und 3 (24.12.2026)

Zuerst lesen: `CLAUDE.md`, `docs/regeln/Testen_CI.md` (HP-Testweg), Bauplan `docs/landschaft/PLAN_K1_K3.md` auf `wip-land-schluchten`
(Bauweise, freie Zonen, Pakete, Prüfungen). Diese Datei ergänzt ihn. Grundlage: Zweig `wip-land-probe`.

## Entscheid des Besitzers (24.12.2026, 03:04, «A»)
- Stil wie das Probestück in Kapitel 6.
- **Kapitel 1:** Boden trocken und die Sonne scheint. **Kapitel 3:** die Sonne scheint.
- Nur in der Geschichte. «Frei erkunden» und die Kameras von MoveEye bleiben unverändert.

## Warum die beiden Kapitel grau aussehen
1. **Kapitel 1, weisser Boden = Nässe, kein Schnee.** Am Morgen (s10) ist `snow_amount` 0, aber `wet` 1. Gegenbild mit `colors.wetness = 0`:
   das Weiss ist weg. `colors.gd _ground_tick()` trocknet mit `dt × main.speed`, die Geschichte setzt `_set_speed(0)`: vermutlich trocknet
   es darum nie (aus dem Code gelesen, nicht im ganzen Kapitel durchgespielt).
   Naheliegend: `main.colors.wetness` und `puddle` auf 0, wenn das Wetter in der Geschichte auf «clear» wechselt. Die Ankunft im Regen
   bleibt nass. Alten Wert beim Beenden zurückgeben.
2. **Kapitel 1 und 3 düster = Sonne hinter dem Berg.** Beide haben kein `DATUM`, es gilt `STORY_DATUM` (21. November). In Kapitel 1 um 9:42:
   Sonne 15° hoch, `sun_behind_hills()` = 1. In Kapitel 3 um 10:12 fehlen im Bild ebenso Sonne und Schatten (dort nicht nachgemessen, Kapitel 2 um 10:30: auch 1).
   Naheliegend: `DATUM` in `kit_k1_daten.gd` / `kit_k3_daten.gd` wie in Kapitel 6 (15. Juli). ACHTUNG: das verschiebt Abend, Nacht und Mond
   in Kapitel 1 (19:36, 20:18: im Juli noch hell) und den Feuerabend in Kapitel 3 (19:42). Stunden dieser Szenen mitprüfen und melden.
3. `StilLicht.setzen()` lässt die Sonne hinter dem Berg absichtlich aus, bei Regen, Nacht und drinnen macht es nichts.
   Es ändert `main.env`, und das teilen sich Fenster und MoveEye-Kameras: im Bergtal nicht verwenden, bevor das gelöst ist.

## Bausteine
`stil_licht.gd`, `stil_wiese.gd`, `stil_wasser.gd`, `stil_fels.gd`, `stil_krone.gd` (Kopf lesen). `MW_STIL=alt` zeigt Kapitel 6 wie früher.
`StilWiese.TIEF` ist im Bergtal unnötig (Hütte rund 150 m, See rund 70 m; steinige Alp malt der Boden erst ab 300 m).

## Bilder und HP
- `werkzeuge/kit_land_bilder.gd` (Orte in `ORTE`), auf dem HP über `werkzeuge/land_bilder_hp.py --kapitel N --name X [--nur a,b] [--qual simple]
  [--trocken]`. Es nimmt das **Fenster des Spiels** auf. Ein eigener Viewport zeigt Falsches: Boden grau, See flach blau.
- Ein Sprung in eine Szene lässt die Filme davor aus, damit auch ihren Wetterwechsel: Wetter steht darum als 6. Wert in `ORTE`.
- `hp_test.txt` braucht eine `godot`-Zeile, sonst fehlt Godot. Nur in den Zweig `hp-test/<name>`, nie in den Arbeitszweig.
- Die erste Zeile nach dem Start dauert 5 bis 10 Min. (Shader), darum `--max-s 900` bis 1200. Die Bildrate wird erst nach 12 s Vorlauf gemessen.
- Bilder holen: `gh run download <Lauf> -R DonElektro/MotionWatch`. Es läuft immer nur ein Auftrag, vorher nachsehen.

## Umgesetzt (24.12.2026, Zweig `wip-land-k13`)
- `tal_optik.gd` (gemeinsam), `k1_optik.gd`, `k3_optik.gd`; Prüfung `werkzeuge/tal_optik_test.gd`. Licht nur für `m.view_cam` (eigene Umgebung),
  `main.env` und Sonne bleiben unangetastet.
- Datum je Szene (`DATUM_SZENEN`): Kapitel 1 nur der Morgen im Juli, Kapitel 3 der Tag im Juli; Abend, Nacht und Feuerabend bleiben am 21. November.
  Stunden: Kapitel 1 Morgen 9:00 → 10:00, Kapitel 3 Beginn 10:12 → 11:00 (vorher steht die Sonne auch im Juli hinter dem Berg: bis 9:45 / 10:45).
- `KLAR_TROCKEN`: bei klarem Wetter ist der Boden trocken; ein Sprung in eine Szene holt Wetter und Stunde der Filme davor nach.
- MultiMesh der Stil-Bausteine immer mit eigener Farbe (`use_colors`): ohne sie wurden Farne in einem zweiten Viewport flach dunkelblau.
- `stil_schlucht.gdshader`: helle Farben werden bei Nacht weich begrenzt statt abgeschnitten (Kapitel 5: Fels ohne Struktur).
- Kapitel 4: Die schwebenden Brocken waren flache Steine von `boden_nah.gd` auf der alten Talhöhe. `"nah_frei": true` in `SCHLUCHT` hält sie aus der Schlucht.
- Kapitel 5, Bild ohne Figur: Eine Böe hatte sie über die Kante geweht, danach stand sie am Checkpoint. `schlucht_bilder.gd` hält die Böen jetzt an.
- Tempo nur im gleichen Lauf vergleichen (`land_bilder_hp.py --vergleich altmain,neu`, eine Stelle je Kapitel). Kapitel 1: Gras bei «mittel» bis 30 m.
