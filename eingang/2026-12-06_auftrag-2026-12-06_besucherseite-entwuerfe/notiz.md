# Einsendung: auftrag-2026-12-06_besucherseite-entwuerfe

- **Was:** Ergebnis des Auftrags «Besucherseite /info/ – 2 Entwürfe «Warm & draussen» (nichts im Programm ändern)» (`auftraege/2026-12-06_besucherseite-entwuerfe/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.43.1 · Entwickler-Kopie auf Commit 891904f (06.12.2026 20:55)
- **Ergebnis:** fertig
- **Kosten:** $2.6338 (Schätzung von Claude Code) · Budget $12.00 · Dauer 10 Min. · Runden 67
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_besucherseite-entwuerfe/`

## Dateien

- `vorschau/besucherseite/entwurf_a.html`
- `vorschau/besucherseite/entwurf_b.html`
- `vorschau/besucherseite/funktionen.md`

## Bericht von Claude Code

# Bericht: Besucherseite /info/ – 2 Entwürfe «Warm & draussen»

Beide Entwürfe und die Funktionsliste sind fertig. Ich habe sie aber nie im Browser angeschaut, und sie sind nicht committet. Im Programm (`quelle/`, gebaute Datei, ZIP) ist nichts geändert.

## Geändert
Neu in `vorschau/besucherseite/` (Zweig `auftrag/2026-12-06_besucherseite-entwuerfe`):

- **`entwurf_a.html` «Abendlicht»** (1,4 MB): ruhig und erzählend.
  - Oben eine grosse, selbst gezeichnete Abendszene: Zelt, Lagerfeuer, Berge, MoveEye auf dem Stativ (blinzelt und schaut sich um). Hell mit Abendsonne, dunkel mit Mond und Sternen.
  - Dann der Reihe nach: 30 Sekunden (Was / Für wen / Warum), «Eine Nacht» als Zeitleiste, grosse Bilder (Tag, Nacht, Zeitfenster), «Für die, die draussen sind» (4 gezeichnete Karten), 3 Schritte, App, Pakete, alle Funktionen, Kontakt.
  - Titel in einer Serifenschrift, viel Luft – eher wie ein Magazin als wie ein Datenblatt.
- **`entwurf_b.html` «Lagerfeuer»** (0,48 MB): kompakt, illustriert, freundlich.
  - Blinki führt mit Sprechblasen durch die Seite. Titel: «Gute Nacht. Ich pass auf.», daneben ein rundes Bild mit Zelt, Feuer und MoveEye.
  - Kurze Kacheln statt langer Abschnitte; «Eine Nacht» ist ein Streifen zum Wischen. Runde Schrift, Knöpfe im Aufkleber-Stil.
- **`funktionen.md`**: 473 Funktionen in 18 Gruppen, eine Zeile pro Funktion.
  - 441 stammen aus der heutigen Seite (Stand 4.23), 32 sind neu aus der Änderungsliste 4.23.1–4.43.1. Zum Beispiel: GoPro, Gäste erwartet, Claude-Chat, Karte in 3D, Trinkwasser, Wildcamp, Tour-Video, Dateimanager, Akku X1206.
  - Interne Dinge sind nicht dabei (Pi-Aufträge, Entwickler-Kopie, CI, Homepage-Host, Gehäuse v6 Beta).

**Farben**
- A: Leinen #f6efe3, Erde #2b2219, Glut #c9611f, Moos #56683a, Dämmerblau #33425c; dunkel Nacht #11151d.
- B: Papier #fbf4e8, Glut #e0662a, Moos #3f6b45, Dämmerblau #3a5583; dunkel #151920.
- Beide folgen dem Gerät (hell/dunkel). Bei «Weniger Bewegung» steht alles still.

**Schriften**
- Nur Systemschriften: A mit Serif-Titeln (Palatino/Georgia), B rund (ui-rounded/Nunito).
- Keine Google Fonts, weil die Seite verspricht, nichts über Besucher zu sammeln.

**Bilder**
- Aus INFO_HTML übernommen (Set «Grat»), mit denselben Bildplätzen, damit eigene Bilder später weiter funktionieren:
  - A: tag, nacht, damals, jetzt, app_live mit app_kamera, app_tagebuch, zelt
  - B: nacht, app_live mit app_kamera, app_tagebuch, zelt
- Der Film «Nachts am Zelt» ist nur als Standbild drin (spart 1,1 MB).
- Neu gezeichnet: A 12, B 22 eigene Zeichnungen. Keine Fotos, keine Marken.

## Tests
- **Nicht im Browser angeschaut.** Chromium wurde ohne Rückfrage abgelehnt. Aussehen, Handy-Breite (390 px) und dunkle Ansicht sind nur im Code geprüft.
- Python-Prüfung beider Dateien ohne Fehler: Tags sauber geschlossen, keine doppelten ids, keine Adressen nach aussen, kein `<script>`, kein «ß», alle Zeichnungen gültig, alle Bildplätze da.

## Offen / Fragen
- **Nicht committet:** Auf dem Pi fehlt eine Git-Identität, und ein Commit mit einer einmaligen Identität wurde abgelehnt. Die 3 Dateien sind mit `git add` vorgemerkt; die Git-Einstellungen habe ich nicht geändert.
- Bitte beide Dateien am Handy und am PC öffnen, hell und dunkel. Heikle Stellen: der Ausschnitt der Abendszene in A am Handy und die Bildergalerie in B am PC.
- Sollen auf der Seite wirklich alle 473 Funktionen stehen, oder nur die Gruppen mit Anzahl?
- «Videos (Gus / Robi)»: Ich weiss nicht, was das für Gäste ist, darum ist die Zeile allgemein gehalten.
- Claude-Chat (nur Administrator, kostet Cloud-Geld) ist jetzt in der Liste, Gehäuse v6 Beta nicht – passt das?
- Google Fonts gewünscht? Dann stimmt der Datenschutz-Satz in der Fusszeile nicht mehr.
- Die Sprachknöpfe sind nur Platzhalter. Das Formular hat die alten ids, damit es beim Umbau wieder ans Senden angeschlossen werden kann.

Mein Hilfsskript und die Vorlagen lagen nur kurz im Ordner und sind wieder gelöscht. Der Bericht steht auch in `.auftrag_bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 3 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 21:12._
