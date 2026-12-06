# Auftrag: Besucherseite /info/ – 2 Entwürfe «Warm & draussen» (nichts im Programm ändern)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 12.00
- **Dateien:** nur lesen: `quelle/620_daten_produktseite.py` (heutige Seite: `INFO_HTML_GZ` = gzip + base64 – zum Lesen mit
  python3 entpacken), `quelle/639zzzze_produktbilder.py` (Bildplätze data-pb), `quelle/000_kopf_aenderungen.py` (Änderungsliste =
  alle Funktionen seit der letzten Fassung der Seite), LANDKARTE.md. **Neue Dateien nur:** `vorschau/besucherseite/entwurf_a.html`,
  `vorschau/besucherseite/entwurf_b.html`, `vorschau/besucherseite/funktionen.md`.

## Was (Entscheide des Besitzers 06.12.2026)

Die Besucherseite `/info/` (Produktseite für Gäste, auch auf moveeye.kevlaschef.com) wird grundlegend neu gestaltet: **moderner und
menschlicher**, «ein richtig schönes Design, das zum Produkt passt». Zuerst nur **2 Entwürfe** – der Besitzer wählt, erst danach
wird umgebaut (eigener Auftrag).

1. **Stimmung «Warm & draussen»:** Abendlicht, Zelt, Lagerfeuer, Natur-Farben (Erde, Moos, Glut, Dämmerblau), Menschen im
   Mittelpunkt (wer ist draussen, was beschützt MoveEye). Nicht wie ein Technik-Datenblatt. Beide Entwürfe in dieser Stimmung,
   aber deutlich verschieden (z. B. A = grosse ruhige Bilder, erzählend; B = kompakter, illustrierter, freundlicher).
2. **Hell und dunkel**, folgt dem Gerät (`prefers-color-scheme`), beide sorgfältig.
3. **Bilder:** die vorhandenen Produktbilder der heutigen Seite (Set B «Grat», vom Besitzer für öffentlich freigegeben; liegen in
   INFO_HTML als Bilder/Bildplätze) + **neu gezeichnete Illustrationen** (SVG inline, eigene Zeichnungen: Zelt, MoveEye-Kopf,
   Berg, Tiere …). Keine fremden Bilder, keine Fotos von Personen, keine Marken.
4. **Aufbau wie heute:** oben in 30 s verstehen (was, für wen, warum) → … → **alle Funktionen kurz aufgelistet** (gruppiert, eine
   Zeile pro Funktion, nicht im Detail) → am Schluss **kleines Kontaktformular** (wie heute; im Entwurf ohne Senden).
5. **Neue Funktionen nachtragen** (seit der letzten Fassung): aus der Änderungsliste sammeln, z. B. Blinki fragen, Chatten mit
   Claude, Digitaler Rucksack, Videos, Gäste-Licht, Glut-Wächter, GoPro, Zeitfenster, Karten (Topo, Eigene Orte, 3D), Spiele
   (Grossvater, Bergtal), Roboter-Labor, Handy-Funkgerät/Morse, Akku X1206 … → `funktionen.md` (Gruppe | Funktion | eine Zeile).
   Interne Entwickler-Dinge (Pi-Aufträge, Entwickler-Kopie, CI) **nicht** auf die Besucherseite.
6. Handy zuerst (390 px), auch PC. Schrift: Systemschriften oder Google Fonts. Je Entwurf **eine** HTML-Datei, alles inline
   (CSS, SVG; Bilder als data:-URI oder aus INFO_HTML übernommen), ohne Skripte von fremden Seiten. Sprache Deutsch (Schweiz, ss);
   die anderen Sprachen kommen beim Umbau.

## Wie testen

Beide Dateien im Browser öffnen, wenn möglich (sonst `python3 -c` HTML-Prüfung). Im Bericht: Idee von A und B in je 3 Zeilen,
Farben, Schriften, welche Bilder verwendet, Länge der Funktionsliste.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_besucherseite-entwuerfe` · Kosten $2.6338 · 06.12.2026 21:12
