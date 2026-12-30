# Bauplan Kapitel 8 «Das Tal der Hirten» (Arbeitstitel, 29.12.2026)
Freigegeben, Nr. k8-1. Auftrag für H1 bis H4; Integrator = Kapitel-8-Chat. Zuerst lesen: `REGELBLATT.md` (Zweig `briefkasten`,
`git show origin/briefkasten:REGELBLATT.md`), `CLAUDE.md`, `docs/kapitel7/` (Entscheide, Bauplan, RUECKGABE mit den bekannten Schwächen), dieser Plan.

## Was gilt (sinngemäss)
- Vom Rastplatz am Ende von Kapitel 7 nach Norden bis zur uralten Höhle, rund 1,5 km, 20 bis 25 Min. **Mehr Spannung und mehr zu entdecken als in
  Kapitel 7**, Spannung schon unterwegs, dazwischen meist eine ruhige Stelle.
- Durchgehend sonnig, enges Tal (15–30 m), Wände mit Moos wie in Kapitel 7, alle 40–60 m eine Biegung, malerisch. Der Weg ist klar, trotzdem etwas zu erkunden.
- Mit Maggie und Lia. **Der Grossvater war nie hier** (keine Spur von ihm, nur in Gedanken).
- Das Zeichen = Wegzeichen uralter Hirten: Kreis = Tal, Punkte = Steine, Strich = Weg. Die Spuren unterwegs erzählen, wer sie waren. Erklärt wird es erst in der Höhle.
- Schluss offen: Die Wandkarte zeigt weitere versteckte Täler. **Die geheime Roboter-Höhle wird nicht verraten** (kein Wort, kein Blick, keine Tür).
- Kapitel 1 bis 7 bleiben unverändert. Kein Hangeln. Am Handy einfacher dargestellt. Führung durch die Landschaft, leuchtender Punkt erst nach langem Stehen.
- Niemand verletzt sich: Wer fällt, steht nach einer kurzen Blende am letzten Checkpoint. Kindermodus (`kit.kinder`): Zeitdruck aus.

## Ablauf (s = m ab Rastplatz entlang `docs/kapitel7/k7_weg.json` ab Punkt 114; x/z ungefähr, H1 legt genau fest)
| Nr | s | x, z | Anker (kit_k8_orte.gd) | Was |
|---|---|---|---|---|
| 1 | 0 | -1226, 32 | `rast`, `zeichen`, `rast_aus` | Morgen am Rastplatz, 8:10; das Zeichen zeigt nach Norden, dort ein schmaler Durchgang |
| 2 | 130 | -1248, -70 | `mauern`, `mauer_zeichen` | Trockenmauern der Hirten, Steinpferch, erstes Ritzzeichen, Gämsen / Murmeltiere |
| 3 | 270 | -1171, -173 | `stamm_a`, `stamm_b`, `stamm_unten` | Baumstamm über eine Schlucht (~9 m breit, ~8 m tief): balancieren, er dreht sich zweimal, gegenhalten |
| 4 | 400–540 | -1206, -262 | `gabel1`, `gabel1_hoehle`, `gabel1_wiese`, `gabel1_ende` | Höhle (Lampe, Kristalle, Tropfen) oder Blumenwiese (Sonne, Schmetterlinge); treffen sich |
| 5 | 620–700 | -1150, -434 | `rutsch_oben`, `rutsch_unten`, `rutsch_fels_1…5` | Der Rand bricht, Geröll hinunter (~14 m tief, ~70 m lang), links / rechts ausweichen, 15–20 s |
| 6 | 770 | -1203, -562 | `band_maggie`, `band_auf`, `band_zu` | Maggie sitzt auf einem Felsband fest: hinaufklettern, ruhig nähern, Lia fängt sie unten auf |
| 7 | 900–1060 | -1107, -618 | `gabel2`, `gabel2_pfad`, `gabel2_bach`, `ritz_1…3`, `ritz_tor`, `gabel2_ende` | Hirtenpfad oder Bach; Rätsel: drei Ritzzeichen unterwegs lesen (Kreis, Punkte, Strich), am Tor drei Drehsteine richtig stellen; von beiden Wegen lösbar |
| 8 | 1130 | -994, -735 | `griffe_unten`, `griffe_oben`, `griffe_1…9` | Wand ~9 m: Griffe bröckeln nach 1,5–2,5 s, weitersteigen; zwei kurze sichere Absätze |
| 9 | 1280 | -906, -841 | `bruecke_a`, `bruecke_b`, `bruecke_griff` | **Grosse Szene:** natürliche Felsbrücke (~34 m) über eine Schlucht bricht hinter einem ein: rennen, zwei Lücken springen, letzter Sprung reicht knapp nicht, Lia zieht einen hoch |
| 10 | 1476 | -735, -830 | `hoehle_ein`, `hoehle_zeichen`, `wandkarte` | Uralte Höhle, warmes Licht von oben, Zeichen werden erklärt, Wandkarte, «Ende von Kapitel 8 – Fortsetzung folgt.» |

Nischen `nische1…7` (s etwa 70, 200, 340, 520, 700, 840, 1210): Hirtenhütte · Murmeltierkolonie · Tropfsteinhöhle · Bartgeier-Horst · Salamander-Tümpel ·
Höhle mit Handabdrücken · Wasserfall mit Regenbogen. Jede: Foto-Fund, nichts mitnehmen, dazu ein Satz, der von den Hirten erzählt, wo es passt.
Bodenhöhe ungefähr: Rastplatz 685 → sanft auf 698 bei s 610 → Rutsche hinunter auf 684 → 688 bei s 1120 → Wand hinauf 697 → Höhle 697.

## Dateien (niemand ändert fremde; Wünsche in den Bericht)
| Helfer | Dateien (`scripts/`, wenn nicht anders gesagt) |
|---|---|
| H1 Tal | `kit_k8_orte.gd` (**zuerst**, Schnittstelle, sofort committen), `kit_k8_gelaende.gd`, `k8_boden.gd`, `kit_k8_welt.gd`, `kit_k8_kulissen.gd`, `shaders/k8_*`, `werkzeuge/kit_k8_bilder.gd`, `kit_k8_karte.gd` |
| H2 Geschichte | `kit_k8_daten.gd`, neue Texte in `i18n/` (de / fr / it / rm / en), Stimmen nach dem bestehenden Weg |
| H3 Spiel | `kit_k8.gd`, `kit_k8_lia.gd`, `kit_k8_ritz.gd` (Station 7), Fotos / Nischen, `werkzeuge/kit_k8_test.gd` und seine Zeile dort, wo K7 eingetragen ist |
| H4 Szenen | `kit_k8_stamm.gd` (3), `kit_k8_rutsche.gd` (5), `kit_k8_maggie.gd` (6), `kit_k8_griffe.gd` (8), `kit_k8_bruecke.gd` (9), `werkzeuge/kit_k8_szenen_test.gd` |

Kopieren und anpassen aus Kapitel 7 ist richtig (eigene Tabellen), Kapitel-7-Dateien selbst nie ändern. Unverändertes aus K7 per `preload` nutzen, wo es geht.

## Schnittstellen
- `kit_k8_orte.gd`: `const ANKER := {"name": [x, z]}`, `ort(name) -> Vector2`, `boden(name) -> float`, `reihe(praefix) -> Array` wie `kit_k7_orte.gd`; alle Namen oben.
- `kit_k8_gelaende.gd` / `k8_boden.gd`: gleiche Funktionen wie K7 (`hoehe`, `boden`, `pfad`, `SPUREN`, `NISCHEN`, `sperren`, `strahl` …).
- `kit_k8_welt.gd`: `teile[name] -> Node3D` für alles, was das Spiel bewegt: `stamm`, `griff_1…9`, `bruecke_1…N` (Segmente der Reihe nach), `ritz_1…3`, `drehstein_1…3`, `ritz_tor`.
  H3 und H4 bauen einen schlichten Ersatz, solange ein Teil fehlt (wie `_ersatz_steine` in kit_k7.gd).
- Jede Szene von H4: `extends Node`, `_init(regeln)` (= kit_k8.gd, hat `kit`, `par`, `main`, `welt`, `lia`, `ort()`, `hoehe()`, `fertig(id)`), `start()`, `laeuft() -> bool`,
  `tick(dt, ein) -> Dictionary` (gibt die Eingabe zurück, die noch gilt), `sofort()` (überspringen), `zurueck()` (nach einem Sturz), `info() -> Dictionary`, `aufraeumen()`.
- Aktionen (id = art): `zeichen_rast`, `mauer_zeichen`, `stamm`, `rutsche`, `maggie_hinauf`, `maggie_beruhigen`, `ritz_1…3`, `ritz_tor`, `griffe`, `bruecke`, `hoehle_zeichen`, `wandkarte`.
  Szenen `s01_rast` … `s10_hoehle`, eine je Station.
- Filmschlüssel für Lia: `lia8` (wie `lia7`).

## Regeln für alle
- Eigener Arbeitsordner und Zweig (`/home/claude/h1` … `h4`, `k8-h1` … `k8-h4`), nur lokal committen (`[skip ci]`), **nicht pushen**, keine Versionsnummer, main nie.
- Gemeinsame Dateien (`kit_abenteuer.gd`, `kit_hud.gd`, `kit_figur.gd`, `kit_regie.gd`, `kit_parcours.gd` …) **nicht ändern**; geht es wirklich nicht ohne: genauer Vorschlag im Bericht.
  Zum Starten braucht es `KAPITEL_PROBE := [8]` in `kit_abenteuer.gd`: nur lokal zum Testen, **nie committen**, bis der Integrator es sagt (Frage läuft).
- Godot: `/home/claude/godot/Godot_v4.3-stable_linux.x86_64`, JEDER Lauf über `flock /tmp/godot.lock` (2 Kerne, 8 GB, nie zwei gleichzeitig), mit `timeout`, eigenes `HOME` unter `/tmp`.
  Zuerst Tests ohne Bild; Bilder nur wenige und gezielt. Läufe über 10 Min. aufteilen.
- Keine Namen der Familie, Orte, Geräte, Schlüssel; vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.
- Texte: Deutsch (Schweiz, ss), kurz, warm, wie Kapitel 1–7. Kapitel 8 bleibt in `KAPITEL_PROBE`.
- Rechenlast höchstens wie Kapitel 7 (Mittel 1,4 Mio. Dreiecke, Handy-Stufe ~0,3 Mio.).
- «Fertig» heisst wirklich laufen gelassen. Schlussbericht höchstens 25 Zeilen: Commit, umgesetzt, geprüft, ungeprüft, Abweichungen, Wünsche.
