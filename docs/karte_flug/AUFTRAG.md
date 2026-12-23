# Auftrag «Tour abspielen» (23.12.2026, 14:16), MoveEye 5.27.0

Von: Haupt-Chat. An: Karten-Chat. Auftraggeber: Elektro (der Besitzer), Codewort 14:15. Zweig: `wip-karte-flug`, Basis `wip-526-kartenmenue` (8dca405, mit Karte «Höhe» und Ebenen-Menü).

## 0. ZUERST ALLE REGELN LESEN, vorher nichts bauen, und sich die ganze Zeit daran halten
1. `Kurzregeln.md` (zuoberst der Merkzettel, dann «Mehrere Chats») und `CLAUDE_intern.md` auf der privaten Seite «MoveEye Interna»
2. `CLAUDE.md`, `docs/regeln/` im Repo, besonders `Testen_CI.md` und `Software.md`
3. `LIES_MICH.md` und `karte/AN.md` im Zweig `wip-briefkasten`
4. dieser Auftrag und `SKIZZE.html`
Danach 15-Minuten-Termin setzen, `karte/STATUS.md` schreiben, dann anfangen.

## 1. Entscheide des Besitzers (wörtlich)
- 14:08: «Ich kann jetzt schon Touren auf der Karte anzeigen lassen. Ich möchte sie mir abspielen lassen. Also quasi, dass die Kamera in Vogelperspektive der Route folgt.» Ohne Bilder.
- Kamera: «Schräg von hinten» (fliegt wie ein Vogel hinterher und dreht sanft mit den Kurven)
- Dauer: «Je nach Länge, 1–3 Min.» (Tempo im Flug: ½×, 1×, 2×, 4×)
- Anzeige: «Höhe und Kilometer», «Höhenprofil mit Punkt» (unten, antippen zum Spulen), «Orte, Gipfel, Hütten» (kurz einblenden beim Vorbeifliegen), «Möglichst leer»
- Wer: «Karten-Chat»
- 14:13: «Ich möchte auch die Geschwindigkeit visuell angezeigt haben. Die Linie […] soll verschiedene Farben haben je nach Geschwindigkeit.»
- 14:15: «Und das ganze natürlich auch im Vollbild möglich»

## 2. Dazu bestätigt (stand so vor dem Codewort)
- «Möglichst leer» heisst: Die **Knöpfe** verschwinden nach 3 Sekunden. Tempo, Höhe, Kilometer, Farbskala und Profil bleiben. Antippen holt die Knöpfe zurück.
- Fünf Farben, blau langsam bis rot schnell, auch im Höhenprofil: #2f7de1, #19b5c4, #3fbf4f, #ffc21a, #e0281e. Weisser Rand um die Linie, gemachte Strecke dicker, Punkt in der Farbe des Tempos.
- Das Tempo in km/h steht oben rechts zuoberst. Die Farbskala passt sich der Tour an (Wandern rot etwa 7 km/h, Velo entsprechend mehr), mit glatten Zahlen.
- Alle gespeicherten Touren, auch importierte GPX, soweit es für die Gegend 3D-Höhendaten gibt.
- Echte Geschwindigkeit nur mit Uhrzeiten in der Datei. Früher importierte Touren: Linie rot, bis die Datei neu importiert ist. Selbst gezeichnete: rot, ohne Tempo und ohne Skala.
- Zuerst ein **Probestück**, das der Besitzer auf dem Handy anschaut. Ruckelt es, wird zuerst das behoben.

## 3. Was es schon gibt (nachgesehen im Code)
- `639zzx_karten_touren.py`: Touren, Liste, Linie (Quelle `kt`), `fitBounds`. `kt_parse()` liest GPX / KML, **wirft `<time>` heute weg**, auch `<when>` bei gx:Track. Zeiten ergänzen, ohne alte Dateien, Export, Ausdünnen (`KT_MAX_PTS`) und andere Aufrufer (`need_route=False`) zu stören.
- `639zzzzzz_karte_ch_3d.py`: `K3.set()`, Gelände, Neigung, Überhöhung 1.3. Bergtal: `BK.set3d()`.
- Ebenen-Menü `639zzzzzzzzzzzzzvd_karten_menue.py`, Karte «Höhe» `639zzzzzzh_karte_hoehe.py`.
- Vollbild «⛶» der Karte gibt es schon: denselben Weg verwenden (iPhone kann kein echtes Vollbild, die Karte füllt dort das Fenster).

## 4. Zu beachten
- GPS-Ausreisser und Pausen glätten: kein Zittern der Kamera, keine Fantasie-Tempi, Pausen nicht minutenlang abspielen.
- Kamera nie im Berg: Höhe über dem Gelände halten.
- Kacheln entlang der Route vor dem Start laden (Fortschritt zeigen), mit Grenze für den Speicher am Handy.
- Schliessen mit × jederzeit, danach ist die Karte wie vorher (2D / 3D, Ausschnitt, Ebenen).
- «Bewegung reduzieren» des Geräts beachten. Bildschirm während des Flugs wach halten, wo das geht.
- Beide Stile, hell und dunkel, fünf Sprachen, Gäste-Rechte wie bei den Touren.
- Grösse der Programmdatei: Grenze 4 MiB, sie war bei 3,81. Bei Knappheit melden.
- Zu jedem Umbau gehören die Prüfungen im selben Schritt.

## 5. Grenzen
Nur `wip-karte-flug` und `wip-briefkasten` pushen. Keine Versionsnummer, main nicht anfassen, nichts veröffentlichen, nichts löschen, kein `real-*`. Keine echten Touren des Besitzers, Namen oder Orte aus seinem Umfeld in Tests und Bildern: eine erfundene Tour verwenden. Lange Befehle nur im Hintergrund mit Zeitlimit.

## 6. Ablauf
1. Probestück: Flug mit Farben und Vollbild auf der Schweizer Karte. Bilder oder kurzen Film dem Besitzer im Karten-Chat zeigen, dort gilt sein Codewort. Bildrate messen und ehrlich sagen, wo gemessen wurde.
2. Nach seiner Freigabe fertigbauen, Tests, `docs/karte_flug/RUECKGABE.md` («BEREIT ZUR ÜBERNAHME»), FERTIG in `karte/VON.md`.
3. Fragen ohne Bild als FRAGE in `karte/VON.md`.
