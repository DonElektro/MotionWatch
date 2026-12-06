# Bericht Auftrag 2026-12-06_menue-web-1 (Menü-Umbau Web, Teil 1 von 4) – 2. Lauf

## Geändert
- **Start:** `einsendung_holen.py --zweig real-menue-umbau` bricht mit Exit 1 ab (`origin/real-menue-umbau` gibt es nicht).
  Ein früherer Lauf dieses Auftrags (lokaler Zweig `auftrag-2026-12-06_menue-web-1-20261206-214308`, Commit 6002c83, Abbruch vor
  dem Schlussbericht) hatte den Helfer-Stand (WIP 65235e76, lokal vorhanden) schon übernommen und weitergebaut. Dessen Quell-Dateien
  habe ich übernommen, geprüft und neu gebaut (die gebaute Datei / ZIP nur über `bauen.py`, keine neue Nummer).
- **Neu `quelle/639zzzzzzzzz_menue_zentral.py`** (Helfer): btn_* → Abschnitt «Buttons», fuehrer_* → «Guide», Morse → «Morse & radio»,
  radio_volume → Lautsprecher, game_funnel_hours → «Remote access», nacht_auto_* → «Simulator»; 28 Unterabschnitte (MENU_SUB),
  43 zentrale Einstellungen in 5 Karten über `/api/zentral` (nur Admin, ruft die vorhandenen Setzer; keine Geheimnisse heraus);
  Kopf in 3 Karten (Kopf / Automatik / Sicherheit).
- **`639zzzg_mehr_stil.py`** (MS_PAGES, Einstellungen/Schutz): Gruppen «Anzeigen & Tasten», «Fragen & Assistenten»,
  «System & Updates» (statt «Daten & Updates», mit Gerät & Hilfe, Updates, Rucksack, → Protokoll, Einrichtung/Werkseinstellungen,
  Homepage, Entwickler); Zeilen-Titel «Passwort & Benutzer», «Warnungen»; Abkürzungen «→ …» für Kameras, Aufnahme, Gehtest, Zonen,
  Protokoll, Ort; Zeilen für Markier-Karten, Lade-LED, Apple Home, Fernzugriff, Simulator, «Gäste erwartet»; alte Zeilen-IDs leiten
  auf die Abkürzung «@…» weiter; Texte in 5 Sprachen.
- **`639zzzb_klar.py` (MORE_GROUPS)**: Mehr = Unterwegs (inkl. «Chatten mit Claude») · Spielen · **Fragen & Assistenten** (Blinki
  fragen, Anleitung, Tipps) · Hilfe & Drucken · **Werkzeuge & Gerät** (inkl. Homepage-Zeilen). «Weitere» nur noch Fangnetz; Selbsttest
  rot, wenn ein Eintrag dort landet. Gruppen-IDs travel/play/help/device bleiben, «ask» ist neu. Hinweis unten → «System & Updates».
- `525_web_mehr_seite.py`: Gehtest in Mehr als Abkürzung «→ Einstellungen › Erkennung».
- `639zzzi_favoriten.py`: alte Favoriten finden die Abkürzung «@…».
- Selbsttests angepasst: 599c (btn_* in «Buttons»), 639c (Karte mit gleichem Titel zählt), 639zzy (Karten-ID «sec:File exchange»).
- `simulator3d/ui_gemeinsam.json` + Kopie in `639p`: Blöcke `subs` (28) und `einstellungen` (nur neue Blöcke, Bestehendes gleich).
- **Neu `werkzeuge/menue_gruppen_test.py`** (ohne Browser) + Zeile in `ci_tests.txt` (Gruppe basis, Thema basis – im neuen
  Spalten-Format). `werkzeuge/live_tipps_test.py` auf die neuen Gruppennamen.

## Tests
- `bauen.py` / `bauen.py --pruefen`: ok (Luft 223 KiB bis zur 4-MiB-Warnung).
- `ci_lauf.py --pruefen`: OK (151 Tests).
- `menue_gruppen_test.py`: GRÜN, 5 gelbe Faustregel-Warnungen (Kamera & Kopf 13 Karten, Erkennung 15, Netz & Zugang 7,
  System & Updates 9, Schutz-Werkzeuge 8 – wie im Hinweis erwartet; Aufteilen ist Teil 2).
- `landkarte_test.py`: OK. `web_rauchtest.py` (ohne Browser): OK.
- `--self-test .`: alle Teile grün ausser
  - «versions.json signatures» (normal, neu gebaute Datei ist nicht signiert);
  - «Start page: own pictures (639zzzzf)» – `ValueError: substring not found`. Ursache: der Test erwartet den Link
    `Sim/?grossvater=1`; auf diesem Pi ist im Datenordner ein geprüftes Sim-Manifest mit freigegebenem `grossvater-web.zip`, dann
    zeigt die Kachel auf `Grossvater/`. Hängt am Gerät, nicht am Menü-Umbau (639zzzzf/639zzzh nicht angefasst); im CI mit leerem
    Datenordner sollte er grün sein.
- **Nicht getestet:** Browser-Tests (mehrstil_test, favoriten_test, live_tipps_test, sicherheit_karte_test, claude_vollbild_test …),
  Godot/Simulator mit den neuen JSON-Blöcken – laufen auf GitHub.

## Offen / Fragen
- Zweig `real-menue-umbau` fehlt auf origin; der Helfer-Stand kam aus dem lokalen WIP-Commit (über den 1. Lauf). Bitte prüfen, ob
  das der gewollte Stand war.
- `sicherheit_karte_test.py` (Gruppe rechte) erwartet den Titel «Sicherheit»: die Zeile heisst jetzt «Passwort & Benutzer», die Karte
  selbst (GROUPS) blieb wegen der festen Anker unverändert – möglich, dass der Test rot wird und nachgezogen werden muss.
- Startbilder-Selbsttest (639zzzzf) hängt vom Sim-Manifest im Datenordner ab – sollte robuster werden (eigener Auftrag?).
- Texte/Anleitung mit «Einstellungen › System» / «Daten & Updates» (Entscheid 5) sind noch alt – laut Kette Teil 2.
  Achtung: viele Schlüssel (z. B. «… Settings → System → Device & help») teilt das Web mit dem Fenster, das noch «System» hat.
- Unterschiede Web ↔ Fenster ↔ Simulator (vorübergehend, gewollt): neue Gruppen «Anzeigen & Tasten», «Fragen & Assistenten»,
  «System & Updates», Namen «Passwort & Benutzer» / «Warnungen» / «Werkzeuge & Gerät», Mehr-Gruppe «Fragen & Assistenten» und
  die Abkürzungen «→ …» gibt es nur im Web; Fenster (TK_GROUPS: nur neue Abschnitte Buttons/Guide/Morse & radio/Remote access/
  Simulator) und Simulator (mehr.gd) noch alt.
- Lokal committen ging nicht (git-Identität fehlt, `git -c user.…` brauchte eine Freigabe, die headless nicht möglich ist).
  Alle Änderungen sind gestaged (`git add`); MoveEye committet/sendet selbst ein.
- `moveeye_start.json` / `moveeye_start.py` im Hauptordner hat der Selbsttest angelegt (Starter für das Gerät) – nicht gestaged,
  gehören nicht zur Einsendung; können gelöscht werden.
