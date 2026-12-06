# Auftrag: Claude-Führer-Knopf 🤖 direkt ausblenden (3. Anlauf)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 3.00
- **Dateien:** quelle/639zzzzk_claude_zzz_fuehrer.py (Knopf, Fenster, Menü-Landkarte für Claude), ggf. Menü ☰ (Hauptseite), Texte

## Was

Heute lässt sich der schwebende Knopf 🤖 nur über Einstellungen › Gerät & Hilfe › «Claude-Führer» (`fuehrer_on`) ausblenden.
Der Besitzer fragte den Führer selbst «Kann ich den Knopf unten rechts ausblenden?» – der Führer fand den Schalter nicht.

1. Im Führer-Fenster einen kleinen Eintrag/Knopf **«🙈 Knopf ausblenden»** (mit kurzer Rückfrage: «Wieder einblenden: Einstellungen ›
   Gerät & Hilfe › Claude-Führer oder Menü ☰»). Er setzt `fuehrer_on` aus (nur Admin; gespeichert wie die Einstellung).
2. **Langes Drücken** (ca. 0,8 s) auf 🤖 öffnet ein kleines Menü «Ausblenden / Verschieben zurücksetzen / Abbrechen» – Ziehen zum
   Verschieben muss weiter gehen (langes Drücken ohne Bewegung ≠ Ziehen).
3. Im Menü ☰ (oben rechts) einen Eintrag «🤖 Claude-Führer einblenden», solange er ausgeblendet ist.
4. Die Menü-Landkarte des Führers muss den Schalter «Claude-Führer» (und andere Schalter aus Gerät & Hilfe) finden, damit er auf
   «Knopf ausblenden?» den Weg zeigt bzw. im Modus «Claude stellt ein» ihn nach «So sei es» ausschalten kann.
Texte in de/fr/it/rm/en. Sichtbarer × im Menü (Regel des Besitzers).

## Wie testen

- `python3 werkzeuge/bauen.py` und `--pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- `python3 werkzeuge/claude_fuehrer_test.py` (Test erweitern: Ausblenden über Fenster, Wieder-Einblenden, Suche findet «Claude-Führer»),
  wenn Playwright vorhanden; sonst im Bericht sagen.
- Bericht früh anlegen und laufend nachführen.

## Ergebnis (MoveEye)

- nicht fertig: budget reached · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_fuehrer-ausblenden-3` · Kosten $2.5561 · 06.12.2026 16:46
