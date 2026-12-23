STATUS: BEREIT ZUR ÜBERNAHME

Datum: 23.12.2026, 06:45
Zweig: `wip-spielfigur` · **Übernehmen: genau Commit `807a31f`** (enthält origin/main mit Sim 3.125.0 und MoveEye 5.23.0; Sim 3.126.0 noch nicht)
Beim Einmischen von Sim 3.126.0 gibt es genau einen Konflikt: `simulator3d/i18n/abdeckung.txt` (erzeugte Datei). Fassung von main nehmen, dann `python3 werkzeuge/sim_texte.py`.
Einfacher seit 23.12.2026, 10:47: Commit `471e579` enthält Sim 3.127.0 und MoveEye 5.24.0 ohne Konflikte, aber auch Teil 7 (dafür fehlt noch das Codewort).
Spätere Commits in diesem Zweig gehören zu Teil 7 (Geschichte) und sind NICHT Teil dieser Übernahme.

## Freigabe
- Probestück: Bilder gesehen, **mit dem Codewort freigegeben am 23.12.2026, 00:24**. Bau des Rests: Codewort 00:27.
- Teile 1-6: Bilder gesehen, **mit dem Codewort freigegeben am 23.12.2026, 06:28**, ausdrücklich ohne Teil 7 (Geschichte) zu übernehmen.
- Danach nur noch geändert: Bart in der einfachen Fassung dichter und heller (dem Besitzer angekündigt), origin/main eingemischt.
- Teil 7 (Geschichte): Lia mit dem Codewort freigegeben um 06:28, Grossvater / Vater und Toni als junge Männer um 07:35.
- Teil 7 mit zu übernehmen ist dem Besitzer vorgeschlagen, sein Codewort dafür steht noch aus. Bis dahin gilt nur Commit `807a31f`.

## Entscheide des Besitzers (Fragebogen 23.12.2026)
- Einfache Stufe: «Automatisch, mit Schalter»
- Für wen (ausser der eigenen Figur): «Auch die Personen der Geschichte» (neues Aussehen zuerst als Bild zeigen)
- Kleider wählen: Farbe von Jacke und Hose, Farbe von Rucksack und Schuhen, Jacke oder Shirt selber wählen, Regenjacke, Weste, kurze Hose

## Gebaut
| Teil | Stand |
|---|---|
| 1 Alle Körper: kräftig, Jugendliche, Kinder, Ältere | gebaut |
| 2 Frisuren (7), Bart (5), Brille (3), Kopfbedeckung (7), Farben | gebaut |
| 3 Acht Gesichter, vier Regler, Mund beim Sprechen, Freude / Schreck | gebaut |
| 4 Regenjacke, Weste, Pulli, Shirt, kurze Hose | gebaut |
| 5 Fenster «Figur gestalten» (neue Reiter Gesicht, Haare, Hut), Kamera nah am Kopf, 5 Sprachen, Handy | gebaut |
| 6 Einfache Fassung, automatisch oder unter «Unterwegs»; beide Pakete in den Downloads Windows / Linux, sonst Nachladen | gebaut |
| 7 Geschichte: eigene Figur spielt den Helden, Lia, Grossvater / Vater und Toni (`kit_aussehen.gd`) | gebaut in Commit `5266ffe` (mit Sim 3.126.0), noch NICHT Teil dieser Übernahme |

- Pakete: `koepfe_v1.zip` (46 MB, fein) und `koepfe_leicht_v1.zip` (17 MB, einfach); `menschen_v1.zip` unverändert
- Nach jedem Neubau der Pakete: `werkzeuge/koepfe_ins_paket.sh --eintragen` (Grösse und Prüfsumme in `figur_kopf.gd`)
- `actor.gd` nicht angefasst, `kit_figur.gd` erst in Teil 7. Alte gespeicherte Figuren bleiben gültig.

## Am Bild geprüft
- Alle acht Körper, alle Frisuren, Hüte, Brillen, Bartformen, Kleider, acht Gesichter, Regler an beiden Enden (Standbilder)
- Echte Welt (Szene Camping, Grafik schön), fein und einfach
- Gehen, Rennen, Sitzen, Ducken, Klettern mit Regenjacke, Weste, Pulli und kurzer Hose
- Fenster quer (PC) und hochkant (Handy-Grösse), nur auf Deutsch

## Tests (lokal, ohne Bild, grün)
figur_kopf (106 Prüfungen), erkunden_figur (54), figur_immer, figuren_matt, story_figuren, anim, kit_rollen, kit_figur, menschen_paket (mit den neuen Paketen). Gelaufen nach dem Einmischen von Sim 3.125.0.
`kit_figur` wackelt bei «Leiter: oben auf der Wand»: hier 2 von 4 Läufen rot, auf unverändertem main (Sim 3.123.0) 3 von 6 rot.

Teil 7 (Commit `5266ffe`): dazu kit_rollen (erweitert), Kapitel 1, 3, 4, 5 und 6 ganz durchgespielt, grün. Am Bild: Kapitel 6 mit
eigener Figur und Lia, eine Rückblende. Geändert dafür: `kit_figur.gd` (Aussehen), `kit_abenteuer.gd` (`_person`, `sag`).

## Nicht geprüft
- Teil 7: Kapitel 2 am Stück, Kapitel 7 am Bild (Test ohne Bild grün, mit `--fixed-fps 30`), Mund von Lia und Toni am Bild
- CI auf GitHub, HP, Web, echtes Handy, echte Grafikkarte
- Nachladen der Pakete aus dem Netz (geht erst, wenn sie auf main liegen)
- Mund beim Sprechen und Bewegungen als Film, Wärmebild am Bild, Fenster in fr / it / rm / en am Bild, Übersetzungen durch eine Fachperson

## Bekannte Lücken
- Die Downloads Windows und Linux werden rund 63 MB grösser.
- Rechenlast ohne Grafikkarte: einfache Fassung 17-30 % schneller als die feine (zwei Messungen: 2.6 statt 3.1 s und 2.2 statt 3.1 s je Bild); mit Grafikkarte nicht gemessen.
- Beim tiefen Ducken scheint der helle Pulli an der Taille ganz schmal durch die Weste.
- Der Schalter «Älter» gibt der eigenen Figur auch die gebeugte Haltung älterer Besucher; ihren Gehstock bekommt sie nicht.

## So testest du (im Zweig, aus dem Quelltext mit Godot 4.3)
1. Zweig `wip-spielfigur` holen, `simulator3d` in Godot öffnen, «Frei erkunden» starten, dann «🎨 Figur».
2. Reiter Person, Gesicht, Haare und Hut durchgehen, einen Schieber bewegen.
3. Reiter Kleider: Regenjacke, Weste, kurze Hose, Farben. Danach gehen, rennen, sitzen, klettern.
4. Reiter Unterwegs: «Darstellung der Figur» auf «Einfach» und zurück auf «Fein» stellen.
