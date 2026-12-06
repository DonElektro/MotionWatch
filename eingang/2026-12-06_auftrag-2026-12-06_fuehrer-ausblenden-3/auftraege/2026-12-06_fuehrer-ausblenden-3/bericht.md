# Bericht: Claude-Führer-Knopf 🤖 ausblenden (3. Anlauf)

## Geändert
`quelle/639zzzzk_claude_zzz_fuehrer.py`, `werkzeuge/claude_fuehrer_test.py` (dazu neu gebaut: `webcam_bewegung_4_43_0.py`,
`moveeye_daten_4_43_0.zip`, `LANDKARTE.md` – keine neue Nummer).

1. **Führer-Fenster:** unten ein kleiner Knopf «🙈 Knopf ausblenden». Er fragt nach: «Den Knopf 🤖 ausblenden? Wieder einblenden:
   Einstellungen › Gerät & Hilfe › Claude-Führer oder Menü ☰.» mit «🙈 Ausblenden» und «Abbrechen». Neue Route `POST /api/fuehrer/hide`
   (nur Administrator, wie die anderen `/api/fuehrer/*`: kein App-Schlüssel, nicht im Bedienermodus). Sie setzt `fuehrer_on` über
   `set_cfg` + `save_settings` (wie der Schalter) und schreibt eine Zeile ins Protokoll.
2. **Langes Drücken** auf 🤖 (0,8 s ohne Bewegung, auch Rechtsklick / langes Tippen) öffnet ein kleines Menü mit sichtbarem ×:
   «🙈 Ausblenden» (danach dieselbe Rückfrage) / «↺ Verschieben zurücksetzen» (löscht die gemerkte Position von Knopf und Fenster) /
   «Abbrechen». Bewegt man sich zuerst um mehr als 8 px, wird wie bisher gezogen. Nach langem Drücken wird das Fenster nicht geöffnet.
   Esc oder ein Tippen daneben schliesst das Menü.
3. **Menü ☰:** Solange der Führer aus ist (nur für den Administrator, nur wenn die Cloud eingerichtet ist), hängt `render_page` einen
   versteckten 🤖 an den Kopf. Das ☰-Menü zeigt ihn unter «Allgemein» als «🤖 Claude-Führer einblenden» (dafür kommt `cgd-show` in die
   Liste GENERAL von `KOPF_JS`, gleiche Art wie bei Radio/Vorlesen). Klick → `POST /api/fuehrer/show` → Seite lädt neu, der Knopf ist wieder da.
   Pi-Fenster (Tk): Mehr → heisst bei ausgeschaltetem Führer «🤖 Claude-Führer einblenden» und schaltet ihn beim Klick wieder ein.
4. **Menü-Landkarte:** Neue Liste mit Zusatzwörtern `FUE_SYN` (Knopf, ausblenden, unten rechts, hide, masquer, nascondere, zuppar …),
   damit `menu_search` «Knopf ausblenden» → `setting:fuehrer_on` findet. Die Systemanweisung sagt Claude, dass es selbst der 🤖-Knopf ist
   und wie man ihn aus- und wieder einblendet. Im Modus «Claude stellt ein» darf Claude `fuehrer_on` **nur ausschalten** (nach «So sei es»).
   Einschalten geht so nicht. Die Rechteliste von Blinki gilt dabei nicht, weil der Schalter wegen USER_SETTINGS_DENY dort gar nicht
   vorkommt. Die anderen Schalter aus Gerät & Hilfe waren schon in der Landkarte; für den Führer fehlten nur die Wörter.
- Texte in de/fr/it/rm/en (FUE_TX), Anleitung (HELP_PAGE de/en, HELP_X fr/it/rm): neuer Punkt «Knopf ausblenden», SET_HELP ergänzt.
- Selbsttest `fue_selftest` erweitert: Suche (de/en/fr), nur Ausschalten, ☰-Eintrag, Routen gesperrt für Bedienermodus.

## Tests
- `python3 werkzeuge/bauen.py` und `--pruefen`: OK. `python3 werkzeuge/ci_lauf.py --pruefen`: OK.
- `python3 werkzeuge/claude_fuehrer_test.py` (Teil A über HTTP, erweitert): **OK**. Neu geprüft: menu_search «Knopf ausblenden»
  findet «Claude-Führer» mit can_set; Rückfrage zum Ausschalten; «So sei es» schaltet aus; Seite ohne 🤖, aber mit dem ☰-Eintrag;
  `/api/fuehrer/show` und `/hide`; Gast ohne Eintrag; Zeile im Protokoll.
- **Nicht getestet:**
  - Browser-Teil (`--browser`): Playwright ist auf dem Pi nicht installiert (`ModuleNotFoundError`). Der Test ist erweitert
    (langes Drücken → Menü mit ×, Verschieben zurücksetzen, 🙈 im Fenster, ☰ blendet wieder ein), muss aber auf GitHub/HP laufen.
  - Die JS-Syntax konnte ich nicht maschinell prüfen (kein Node), nur von Hand durchgelesen.
  - Selbsttest (`--self-test`): Der Aufruf wurde in dieser Sitzung nicht freigegeben. Der erweiterte `fue_selftest` ist also nicht
    gelaufen; dieselben Pfade (Suche, Ausschalten, ☰-Eintrag) deckt aber Teil A über HTTP ab.
  - Tk-Fenster: nicht gestartet.

## Offen / Fragen
- Der ☰-Eintrag erscheint nur, wenn die Cloud eingerichtet ist (sonst gäbe es den Führer ohnehin nicht). Soll er auch ohne Cloud erscheinen?
- Auf der Hauptseite steht der Eintrag im ☰ unter «Allgemein». Ist das der gewünschte Ort, oder lieber ein eigener Abschnitt?
- «Claude stellt ein» darf den Führer ohne Rechteliste von Blinki ausschalten (nur aus, nur mit «So sei es»). Ist das so recht?
- Langes Tippen auf iOS (Safari) ist nicht auf einem echten Gerät ausprobiert.
