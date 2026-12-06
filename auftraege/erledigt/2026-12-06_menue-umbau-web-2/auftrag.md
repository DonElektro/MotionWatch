# Auftrag: Menü-Umbau im Web (nach Bericht vom 06.12.) (2. Anlauf)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 8.00
- **Dateien:** siehe Bericht `berichte/menue_bericht_2026-12-06.md` (liegt in der Einsendung
  `einsendung/2026-12-06_auftrag-2026-12-06_menue-pruefen`, Abschnitt «Angeschaut»); vor allem `quelle/639zzzg_mehr_stil.py`,
  `quelle/639zzzb_klar.py` (MORE_GROUPS), `quelle/530_web_hauptseite.py` (GROUPS), `quelle/525_web_mehr_seite.py`,
  `quelle/639zzzzzzzt_entwickler_kopie.py`, Übersetzungen (DE / TRX fr/it/rm), Anleitung.

## Was (Entscheide des Besitzers – nur das Web, NICHT Desktop-Fenster und NICHT Simulator)

1. Einstellungen: Gruppe «Daten & Updates» heisst neu **«System & Updates»** (en «System & updates», fr/it/rm passend). Dorthin gehören:
   Gerät & Hilfe, Updates, Protokoll, Einrichten/Rundgänge/Werkseinstellungen, Entwickler-Kopie, Gruppe «Entwickler» (nur mit
   Entwicklerbereich). In «Darstellung & Sprache» bleiben nur Darstellung/Sprache/Symbole/Unterseiten/App-Symbol.
2. Doppelte Einträge: **je ein Hauptort mit allen Einstellungen, an den anderen Stellen nur eine Abkürzung «→ …»**, die zum Hauptort
   springt: Gehtest (Hauptort: Einstellungen › Erkennung), Aufnahme (Einstellungen › Kamera & Kopf), Ort (Gerät & Akku › Ort & Uhr),
   Zonen (Schutz › Zonen), Kameras (Einstellungen › Kameras), Protokoll (Verlauf › Protokoll). Nichts entfernen, was es nur einmal gibt.
3. Namen (alle 5 Sprachen): «Sicherheit» → **«Passwort & Benutzer»**; in Mehr «Gerät» → **«Werkzeuge & Gerät»**;
   «Gerätewarnungen» → **«Warnungen»**.
4. Mehr: neue Gruppe **«Fragen & Assistenten»** mit Blinki fragen, Anleitung, Tipps. **«Chatten mit Claude» bleibt in «Unterwegs»** (ausdrücklich so gewünscht). Homepage-Zeilen ausdrücklich in «Werkzeuge & Gerät».
5. Hinweistext unten auf «Mehr» («… Einstellungen › System») auf die neue Gruppe anpassen; ebenso alle Texte/Anleitung, die
   «Einstellungen › System» oder «Daten & Updates» nennen.
6. **Selbsttest/Test:** Jeder Menüpunkt in Einstellungen (Mehr-Stil) und Mehr muss einer Gruppe zugeordnet sein; landet einer in
   «Weitere», ist der Test rot. Neuer Test `werkzeuge/menue_gruppen_test.py` in `ci_tests.txt` (Gruppe basis, ohne Browser wenn möglich).

Favoriten, Suche und alte Links müssen weiter funktionieren (alte Gruppen-Kennungen weiterleiten, nicht brechen).
Die Regel «gleiche Menüstruktur MoveEye ↔ Simulator ↔ Fenster» wird damit vorübergehend verletzt – der Besitzer zieht Fenster und
Simulator später auf sein Kommando nach. Bitte im Bericht die Unterschiede kurz auflisten.

## Wie testen

- `python3 werkzeuge/bauen.py` und `--pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- `python3 werkzeuge/menue_gruppen_test.py`
- Wenn möglich `python3 werkzeuge/web_rauchtest.py` (ohne Browser) – sonst im Bericht sagen.

## Ergebnis (MoveEye)

- nicht fertig: cancelled · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_menue-umbau-web-2` · Kosten $2.6961 · 06.12.2026 16:26
