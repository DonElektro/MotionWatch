STATUS: WARTET AUF ELEKTRO

Datum: 23.12.2026, 00:26
Zweig: `wip-spielfigur` · Commit: `91bc2a1` (Basis Sim 3.123.0; origin/main mit Sim 3.124.0 ist noch NICHT gemergt)

## Freigabe
- Probestück (Kopf, Haare, Hüte, Kleider, Schuhe, Rucksack): Bilder gesehen und **mit dem Codewort freigegeben am 23.12.2026, 00:24**.
- Noch nicht übernehmen: Entscheid des Besitzers im Fragebogen (23.12.2026): «Erst wenn alles fertig ist».

## Entscheide des Besitzers zum Rest (Fragebogen 23.12.2026, Antworten wörtlich; Schlussfrage «✅ OK», Codewort zum Bau steht noch aus)
- Übernahme: «Erst wenn alles fertig ist»
- Einfache Stufe: «Automatisch, mit Schalter»
- Für wen (ausser der eigenen Figur): «Auch die Personen der Geschichte»
- Kleider wählen: «Farbe von Jacke und Hose, Farbe von Rucksack und Schuhen, Jacke oder Shirt selber wählen, Weitere Stücke» (Beispiele in der Frage: Regenjacke, Weste, kurze Hose)
- Weiter gilt die Tabelle in UEBERGABE_Spielfigur.md, Abschnitt 1.

## Gebaut (nur Probestück: Frau und Mann, erwachsen, schlank, eigene Figur in «Frei erkunden»)
- Kopf: neues Gesicht, Augen, Blinzeln, Blick, Mimik; Haare aus Strähnen (Frau lang, Mann kurz)
- Kopfbedeckung: Frau Strickmütze und Wanderhut, Mann Cap und Helm mit Stirnlampe
- Kleider: Jacke, Sommer-Shirt, Wanderhose, Wanderschuhe; Rucksack mit Trägern, Brust- und Hüftgurt
- Neues Paket `simulator3d/pakete/koepfe_v1.zip` (rund 17 MB) zusätzlich zu `menschen_v1.zip` (unverändert)
- Code: `figur_kopf.gd`, `figur_mensch.gd`, Shader `kopf_*.gdshader`, Bau `werkzeuge/koepfe_*.py`, `kopf_strahl.c`
- `actor.gd` und `kit_figur.gd` nicht angefasst

## Am Bild geprüft
- Vorher / nachher im echten Simulator (Szene Camping, Grafik schön), Kopf auch in Grafik einfach
- Gehen, Rennen, Sitzen, Ducken, Klettern, Greifen, Arme verschränken (Standbilder in einer kleinen Testwelt)
- Mimik: Augen zu, Lächeln, Mund auf, Mund rund (Standbilder)

## Tests (ohne Bild, lokal, alle grün)
figur_kopf (neu, 52 Prüfungen), erkunden_figur, figuren_matt, figur_immer, story_figuren, anim, kit_figur, menschen_paket.
kit_figur war am 22.12. einmal von vier Läufen rot (Leiter, Film-Einstellung), danach immer grün. CI auf GitHub ist nicht gelaufen.

## Nicht geprüft
- Web, Handy, echte Grafikkarte, Wärmebild am Bild, Bewegung als Film (nur Standbilder), HP

## Bekannte Lücken und Fehler
- Rechenlast: ganzes Bild 36–48 % langsamer, gemessen ohne Grafikkarte (Bild voll Figur aus 4 m); rund 340'000 Dreiecke mehr (mit Schatten). Einfache Stufe fehlt noch.
- `koepfe_v1.zip` ist noch NICHT in den Paketen Windows / Linux und wird nicht nachgeladen. Ohne das Paket erscheint die alte Figur.
- Der Helm ist noch nicht im Fenster «Figur gestalten» wählbar (nur im Bild-Werkzeug).
- Kinder, Jugendliche mit anderem Körper, kräftig, Bart, Kapuze, andere Frisuren und die Figuren der Geschichte: noch wie bisher.
- Mund bewegt sich beim Sprechen noch nicht (Formen sind da, nicht angeschlossen).
- Dunkles Haar wirkt in der Sonne bräunlich.

## So testest du (im Zweig, aus dem Quelltext mit Godot 4.3)
1. Zweig `wip-spielfigur` holen, `simulator3d` in Godot öffnen und starten.
2. «Frei erkunden» starten, dann «🎨 Figur»: Frau, erwachsen, schlank, Haar lang. Danach Mütze und Hut wählen.
3. Mann, erwachsen, schlank, Haar kurz, ohne Bart. Danach Cap wählen, Jacke und Hose umfärben, Rucksack ein und aus.
4. Gehen, rennen, sitzen, klettern und die Figur von allen Seiten ansehen.
