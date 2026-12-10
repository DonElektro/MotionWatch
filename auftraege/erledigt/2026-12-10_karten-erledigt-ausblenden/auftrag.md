# Auftrag: Erledigte Pi-Aufträge von selbst ausblenden

- **Von:** Koordinator (Claude), Wunsch Elektro (Übergabe 09.12.2026)
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 90
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** quelle/639zzzzzzzt_pi_claude.py (Liste / Karten der Aufträge), passender Test werkzeuge/pi_claude*_test.py

## Entscheide des Besitzers (wörtlich)

- Übergabe 09.12.2026: «Kleiner Fix (Wer fragen): Pi-Auftragskarten erledigter Aufträge (Ordner `auftraege/erledigt/`) von selbst ausblenden.»
- Fragebogen 09.12.2026: «Wer soll den kleinen Fix machen: Pi-Auftragskarten erledigter Aufträge von selbst ausblenden?» = «Pi-Claude (Empfehlung)»

## Was

In MoveEye (Einstellungen › System › Entwickler-Kopie › Aufträge) erscheinen Karten von Aufträgen, die schon erledigt sind
(Ordner liegt in `auftraege/erledigt/<name>/` auf main oder es gibt eine fertige Einsendung). Diese Karten sollen von selbst
ausgeblendet werden. Nichts löschen: Protokoll und Daten bleiben; nur die Anzeige. Ein Link «Erledigte zeigen (N)» darf die
ausgeblendeten auf Wunsch wieder zeigen. Laufende, wartende («⏳», «⏸») und abgelehnte Aufträge bleiben sichtbar wie heute.
Nicht anfassen: Start-Logik, Budget, Einsendung, Schlüssel. Texte in de/en/fr/it/rm.

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`
- den vorhandenen Test für die Pi-Aufträge (`werkzeuge/pi_claude_*_test.py`, mit nachgestelltem GitHub) um einen Fall
  «erledigter Auftrag wird ausgeblendet, ‹Erledigte zeigen› zeigt ihn» ergänzen und laufen lassen.
- Neue MoveEye-Nummer nach den Regeln (`bauen.py --neue-version "…"`). Grosse Tests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- nicht fertig: Hier nicht fertig oder abgebrochen, auf GitHub aber fertig erledigt: Diese Karte wird jetzt auch ausgeblendet. heisst: endet mit , oder eine Einsendung dieses A · Einsendung `einsendung/2026-12-10_auftrag-2026-12-10_karten-erledigt-ausblenden` · Kosten $1.7080 · 10.12.2026 07:13
