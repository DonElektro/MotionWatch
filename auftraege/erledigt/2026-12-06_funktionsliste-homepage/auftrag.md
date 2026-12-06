# Auftrag: Funktionsliste der Besucherseite /info/ erneuern (473 Funktionen, aufklappbar, 5 Sprachen)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 15.00
- **Dateien:** `quelle/620_daten_produktseite.py` (`INFO_HTML_GZ` = gzip + base64 der Seite; mit python3 entpacken, ändern,
  wieder packen – Kommentar am Kopf nachführen), Übersetzungen der Seite (dort, wo sie heute stehen), Test (bestehende
  Produktseiten-Tests, z. B. `werkzeuge/produktbilder_test.py`, erweitern). NICHT: Aufbau, Bilder, Farben, Texte der übrigen
  Abschnitte – **der Rest der Seite bleibt genau wie er ist.**

## Grundlage

Die Liste stammt aus dem verworfenen Entwurf (nur die Liste hat dem Besitzer gefallen):
`git show origin/einsendung/2026-12-06_auftrag-2026-12-06_besucherseite-entwuerfe:eingang/2026-12-06_auftrag-2026-12-06_besucherseite-entwuerfe/vorschau/besucherseite/funktionen.md`
(473 Funktionen, 18 Gruppen, eine Zeile pro Funktion; 441 aus der heutigen Seite, 32 neu aus 4.23.1–4.43.1) und die Darstellung
im Entwurf A (`…/entwurf_a.html`, Abschnitt `id="funktionen"`: `<details class="fg">` je Gruppe mit Symbol, Name, Zähler; Zeile
«**Name** Erklärung»; Marke «neu»; grosse Zahl «473» oben). Bilder/Daten darin nicht übernehmen.

## Was (Entscheide des Besitzers 06.12.2026)

1. Die heutige Funktionsliste der Besucherseite durch die **ganze neue Liste** ersetzen: 18 aufklappbare Gruppen mit Zähler,
   eine Zeile pro Funktion, die 32 neuen mit Marke «neu», oben die Gesamtzahl. **Im Stil der heutigen Seite** (ihre Farben,
   Schriften, Abstände, hell/dunkel) – nicht im Stil des Entwurfs.
2. **Alle 5 Sprachen** (de, fr, it, rm, en) wie der Rest der Seite: bestehende Übersetzungen der 441 Zeilen weiterverwenden,
   die 32 neuen + Gruppennamen + «neu»/Zähler-Texte übersetzen. Rätoromanisch (Rumantsch Grischun) sorgfältig; unsichere
   Stellen im Bericht nennen.
3. Interne Dinge bleiben draussen (Pi-Aufträge, Entwickler-Kopie, CI, Homepage-Host, Gehäuse-Beta).
4. Ehrlich formulieren: wo eine Funktion Internet/Cloud braucht (Blinki-Cloud, Claude-Chat, Videos von GitHub), so sagen
   («mit Internet, wenn du es einschaltest»).
5. Auf dem Handy (390 px) gut bedienbar; «Weniger Bewegung» respektieren.

## Wie testen

`python3 werkzeuge/bauen.py --pruefen` (vorher `bauen.py` ohne neue Nummer), `python3 werkzeuge/ci_lauf.py --pruefen`,
Selbsttest, `python3 werkzeuge/produktbilder_test.py`; die Seite `/info/` mit einer Test-MoveEye (Temp-Datenordner) öffnen und
prüfen: 18 Gruppen, Summe 473, Sprachwechsel fr/it/rm/en zeigt übersetzte Zeilen. Im Bericht die Zahlen nennen.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_funktionsliste-homepage` · Kosten $7.2062 · 06.12.2026 22:16
