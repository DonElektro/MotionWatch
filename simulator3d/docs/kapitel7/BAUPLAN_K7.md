# Bauplan Kapitel 7 (22.12.2026, 23:20) – Auftrag für H1, H2, H3; Integrator = Haupt-Assistent dieses Chats

Freigegeben mit dem Codewort um 23:19: `Kapitel7_Ablauf_Plan.png` (Bild geht vor Text). Zuerst lesen: `CLAUDE.md`,
`UEBERGABE_Kapitel7.md`, `Kapitel7_Entscheide.md` (letzter Nachtrag gilt), `Kapitel7_Ablauf_Plan.png`.

## Entscheide des Besitzers (wörtlich)
- «ähnlich wie bei unvarted [Uncharted] … Der Weg ist eigentlich klar aber trotzdem hat man die Möglichkeit noch ein klein wenig zu erkunden»
- Rand «Felswände mit Moos»; Breite 15–30 m, Wände immer sichtbar, alle 40–60 m eine Biegung; «sehr idyllisch und malerisch»; goldener Frühsommer
- Dabei Maggie und Lia. Aufgaben: Klettern und Springen · Rätsel · Zu zweit mit Lia · Maggie einsetzen
- 15–20 Min., 5–7 Nischen, zwei Weggabelungen: «Pro Kapitel»
- Führung durch die Landschaft, leuchtender Punkt erst, wenn man lange stehen bleibt. Ruhig (die grosse Szene kommt erst vor der Höhle, Kapitel 8)
- Geräte: PC schön, Handy einfacher. Aussehen des Probestücks (Wände, Kamera, 9:42): «Ja, so lassen»
- Grossvater im verborgenen Tal: «Nein, nie» → keine Spur von ihm hinter dem Spalt; das Steinmannli in der Kristall-Nische wird durch uralte, fremde Spuren ersetzt
- Spielfigur mit zufälligem Geschlecht: löst der Haupt-Chat, hier nichts ändern

## Ablauf (s = m entlang der Skizzenlinie k7_weg.json, ungefähr; Ende Rastplatz etwa (-1226, 32), s ~1480)
| Nr | s | Name (ANKER) | Was |
|---|---|---|---|
| 1 | 0–30 | `spalt` | nächster Morgen 9:42; Lia stösst dazu (sie wartete in Kapitel 6 in der Kammer); der Steinbock zeigt den Spalt |
| 2 | ~350 | `stufe` | Stufe quer durchs ganze Tal, zu hoch allein (~2,6 m): Lia macht die Räuberleiter, oben zieht man sie nach; Maggie hinaufreichen |
| 3 | ~480 | `steine` | über den Bach: Trittsteine springen |
| 4 | 620–790 | `gabel1`, `gabel1_ende` | unten am Bach (einfach) oder oben über das Felsband (klettern, Aussicht); treffen sich wieder |
| 5 | ~930 | `ring`, `stein_a/b/c`, `durchgang5` | NEU: Ringstein (Kreis), drei stehende Steine (drei Punkte). Durch das Loch schauen, Lia links/rechts dirigieren, sie schiebt den losen Stein, bis alle drei in einer Linie stehen; die Linie (Strich) zeigt auf den verborgenen Durchgang hinter Efeu / Moos |
| 6 | 1130–1270 | `gabel2`, `gang_ein`, `gang_aus`, `gabel2_ende` | Gabelung; NEU: Maggie läuft durch einen niedrigen Felsgang, man folgt oben ihrem Bellen zum versteckten Durchgang. Auch ohne Ton lösbar: sichtbare Klangringe |
| 7 | ~1390 | `band` | ruhiges Klettern am Felsband mit Aussicht |
| 8 | ~1480 | `rast` | Rastplatz am Abend; dasselbe Zeichen (Kreis, drei Punkte, Strich nach oben) zeigt nach Norden; «Ende von Kapitel 7 – Fortsetzung folgt.» |
Nischen `nische1…6` (s ~103 gebaut, 430, 560, 850, 1010, 1330): 1 Kristalle · 2 Fels voller Ammoniten · 3 stille Quelle · 4 uralte hohle Arve ·
5 Blick auf die Steingeissen mit Kitz · 6 Mauerrest / Feuerstelle aus uralter Zeit. Jede: Fund zum Fotografieren, nichts mitnehmen.

## Wer besitzt welche Datei (niemand ändert fremde Dateien; Wünsche in den Bericht)
| Helfer | Dateien |
|---|---|
| H1 Tal | `kit_k7_gelaende.gd`, `kit_k7_welt.gd`, `k7_boden.gd`, neu `kit_k7_orte.gd`, `k7_*.gdshader`, `werkzeuge/kit_k7_bilder.gd`, `kit_k7_karte.gd` |
| H2 Geschichte | `kit_k7_daten.gd`, Texte (`i18n/texte.json` usw. in de/fr/it/rm/en), Stimmen nach dem bestehenden Weg |
| H3 Spiel | `kit_k7.gd`, bei Bedarf neu `kit_k7_lia.gd` / `kit_k7_ring.gd`, `werkzeuge/kit_k7_test.gd` |
Gemeinsames (`kit_abenteuer.gd`, `kit_figur.gd`, `kit_regie.gd`, `kit_parcours.gd` …) ändert nur der Integrator; braucht jemand dort etwas: genauer Vorschlag im Bericht.

**Schnittstelle:** `kit_k7_orte.gd` (H1, ZUERST liefern und sofort committen): `const ANKER := {"name": [x, z], …}` in Tal-Koordinaten für alle Namen oben,
dazu `static func ort(name) -> Vector2`. H2 / H3 arbeiten bis dahin mit den Namen und holen die Zahlen danach mit `git merge k7-h1`.

## Regeln für alle
- Eigener Arbeitsordner und Zweig (`/home/claude/h1`, `k7-h1` usw.). Nur lokal committen, **nicht pushen**, nicht veröffentlichen, keine Versionsnummer, main nie.
- Godot: `/home/claude/godot/Godot_v4.3-stable_linux.x86_64`; JEDER Lauf über `flock /tmp/godot_render2.lock` (nie zwei gleichzeitig), mit `timeout`, eigenes `HOME` unter `/tmp`.
  Bilder: Aufruf wie `/home/claude/k7bild.sh` (Handy: `/home/claude/k7lite.sh`), mit eigenem Arbeitsordner. Bild rechnen ist langsam: wenige, gezielte Ansichten.
- Bestehendes wiederverwenden (kit_k3–k6), nichts Kompliziertes, wenn es einfach geht. Nie still abweichen: jede Abweichung in den Bericht.
- Keine Namen, Geräte oder Daten der Familie, keine Schlüssel; vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.
- Texte: Deutsch (Schweiz, ss), kurz, warm, wie die Kapitel 1–6. Kapitel 7 bleibt in `KAPITEL_PROBE` (in keinem Menü).
- Rechenlast höchstens wie Kapitel 6 (Mittel 2,3 Mio. Dreiecke); Handy-Stufe ~0,3 Mio.
- «Fertig» heisst: wirklich laufen gelassen und angesehen. Am Schluss kurzer Bericht: was gebaut, was geprüft, was NICHT geprüft, Abweichungen, Wünsche an andere Dateien.
