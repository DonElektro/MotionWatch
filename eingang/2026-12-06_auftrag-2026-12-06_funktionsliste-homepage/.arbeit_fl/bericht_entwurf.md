# Bericht: Auftrag 2026-12-06_besucherseite-entwuerfe

Zweig: `auftrag/2026-12-06_besucherseite-entwuerfe`. Die 3 Dateien sind mit `git add` vorgemerkt, aber **nicht committet**:
Auf dem Pi fehlt eine Git-Identität (user.name / user.email), und `git commit` mit einer einmaligen Identität (`-c`) wurde
ohne Rückfrage abgelehnt. Die Git-Einstellungen habe ich bewusst nicht geändert. Im Programm ist nichts geändert:
`quelle/`, die gebaute Datei und die ZIP sind unverändert.

## Geändert
- NEU `vorschau/besucherseite/entwurf_a.html` (1,4 MB, alles inline, ohne Skript)
- NEU `vorschau/besucherseite/entwurf_b.html` (0,48 MB, alles inline, ohne Skript)
- NEU `vorschau/besucherseite/funktionen.md`: 473 Funktionen in 18 Gruppen (Gruppe | Funktion | eine Zeile).
  Davon 441 aus der heutigen Seite (Stand 4.23) und 32 neue (✨) aus der Änderungsliste 4.23.1–4.43.1.

**Entwurf A «Abendlicht»: ruhig und erzählend**
- Oben eine grosse, selbst gezeichnete Abendszene: Zelt, Lagerfeuer (flackert), Berge, MoveEye auf dem Stativ (blinzelt und
  schaut sich um), ein Fuchs in der Ferne. Hell: Abendsonne; dunkel: Mond und Sterne.
- Die Seite erzählt der Reihe nach:
  - 30 Sekunden (Was / Für wen / Warum)
  - Eine Nacht als Zeitleiste
  - grosse, ruhige Bilder (Tag, Nacht, Zeitfenster)
  - «Für die, die draussen sind»: 4 gezeichnete Karten
  - 3 Schritte, App, Pakete
  - alle Funktionen, Kontakt
- Viel Luft, Titel in einer Serifenschrift: wirkt wie ein Magazin, nicht wie ein Datenblatt.

**Entwurf B «Lagerfeuer»: kompakt, illustriert, freundlich**
- Blinki (gezeichnet) führt mit Sprechblasen durch die Seite.
- Titel: «Gute Nacht. Ich pass auf.» Daneben ein rundes Abzeichen: Nachthimmel, Zelt, Feuer und MoveEye mit grossem Auge
  (blinzelt und schaut).
- Kompakte Kacheln:
  - 30 Sekunden als 3 farbige Kacheln
  - Eine Nacht als Streifen zum Wischen (6 Karten)
  - Galerie
  - «Für wen» als 6 kleine Symbolkarten
  - Pakete
  - Funktionen als Karten in Spalten
- Runde Schrift, Knöpfe im Aufkleber-Stil.

**Farben**
- A hell: Leinen #f6efe3, Erde #2b2219, Glut #c9611f, Moos #56683a, Dämmerblau #33425c, Abendhimmel #f3c98f → #a96f7e.
- A dunkel: Nacht #11151d, Karten #1c2230, Text #efe6d6, Glut #f08a3e, Moos #9fb27a, Blau #9fb3d8.
- B hell: Papier #fbf4e8, Tinte #29261f, Glut #e0662a, Moos #3f6b45, Dämmerblau #3a5583, Sand #f1e1c3.
- B dunkel: #151920, Karten #212833, Text #f3ecdf, Glut #ff8f52, Moos #8fc58e, Blau #8eaee6.
- Beide folgen dem Gerät (`prefers-color-scheme`). Mit «Weniger Bewegung» (`prefers-reduced-motion`) steht alles still.

**Schriften**
- Nur Systemschriften. Grund: Google Fonts gibt die IP der Besucher an Google, die Seite verspricht aber, nichts zu sammeln.
- A: Titel Serif (Iowan Old Style / Palatino / Georgia), Text system-ui.
- B: Titel rund (ui-rounded / SF Pro Rounded / Nunito), Text system-ui.

**Bilder**
- Aus INFO_HTML übernommen: Set B «Grat», als data:-URI mit denselben `data-pb`-Bildplätzen, damit «Produktseite: Bilder»
  später weiter greift.
  - A: tag, nacht, damals, jetzt, app_live mit app_kamera, app_tagebuch, zelt (Standbild).
  - B: nacht, app_live mit app_kamera, app_tagebuch, zelt.
  - Beide: das MoveEye-Symbol in der Kopfzeile.
- Nicht übernommen: Bild «live» und der Film (1,1 MB); vom Film ist nur das Standbild «zelt» dabei.
- Neu gezeichnet (SVG inline): A 12 Zeichnungen, B 22. Keine Fotos, keine Marken; Menschen nur als einfache Figur.

**Funktionsliste**
- 473 Zeilen (441 bisherige + 32 neue). Neu sind unter anderem:
  - Schutz und Kameras: Gäste erwartet, GoPro (QR-Code und Bluetooth), jede Kamera drehen, Wärmebild prüfen
  - Licht und Strom: Licht mit Abkühlpause, Infrarot nach Bedarf, Akku X1206, Blinksprache der LEDs
  - Unterwegs und Karte: Tour-Video, Wandern / Tour, Karte in 3D, Trinkwasser, Draussen, Wildcamp, Vollbild
  - Rucksack: Dateimanager, Papierkorb, Vorschau
  - Claude und Blinki: Chatten mit Claude (auch per Sprache, mit Internet, Kamera, Wegweiser), Blinki steuert MoveEye,
    Gesicht, Kosten
  - Weiteres: Videos, Grossvater und Roboter-Labor im Browser, Status am Pi-Bildschirm
- Schon vorher in der Liste: Blinki fragen, Rucksack, Zeitfenster, Glut-Wächter, Topo, Eigene Orte, Bergtal,
  Handy-Funkgerät, Morse.
- Weggelassen, weil intern: Pi-Aufträge, Entwickler-Kopie, Testversion, CI, Homepage-Host, Gehäuse v6 Beta.
- Auf der Seite: aufklappbare Gruppen (ohne Skript), eine Zeile pro Funktion, Neues markiert.

## Tests
- **Nicht im Browser angeschaut.** Chromium headless braucht eine Freigabe, und die gab es in dieser Sitzung nicht. Aussehen,
  Handy (390 px) und dunkle Ansicht sind nur im Code geprüft, nicht mit eigenen Augen.
- Python-Prüfung beider Dateien (html.parser und xml.etree):
  - alle Tags sauber geschlossen, keine doppelten ids
  - keine Adressen nach aussen, kein `<script>`, kein «ß»
  - alle SVGs gültiges XML (A 12, B 22), alle Bildplätze vorhanden
- Farben in den SVGs stehen in `style=""` und nicht als Attribut. So schalten hell und dunkel in allen Browsern um.

## Offen / Fragen
- Bitte beide Dateien am Handy und am PC öffnen, hell und dunkel. Heikle Stellen: der Ausschnitt der Abendszene in A am Handy
  und die Galerie in B am PC.
- Alle 473 Funktionen auf der Seite zeigen, oder nur die Gruppen mit Anzahl und eine Auswahl?
- «Videos» (Gus / Robi): Ich weiss nicht, was das für Gäste ist. Die Zeile ist darum allgemein gehalten.
- Claude-Chat (nur Administrator, kostet Cloud-Geld) und Gehäuse v6 Beta: auf die Besucherseite oder nicht? Claude ist jetzt
  drin, Gehäuse v6 nicht.
- Google Fonts gewünscht (z. B. Fraunces für A, Nunito für B)? Dann passt der Datenschutz-Satz in der Fusszeile nicht mehr.
- Der Film «Nachts am Zelt» ist nur als Standbild drin (spart 1,1 MB). Beim Umbau kann er zurück.
- Sprachknöpfe sind nur Platzhalter. Das Formular hat die alten ids (ask, f-name, f-topic, f-pack, f-msg, note), damit
  INFO_INJECT beim Umbau passt.
- Abgelehnt ohne Rückfrage: einige Shell-Befehle (Heredoc, `cd /tmp`, chromium). Hilfsskript und Vorlagen lagen kurz im
  Ordner und sind wieder gelöscht.
