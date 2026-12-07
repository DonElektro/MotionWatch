# Bericht Auftrag 2026-12-07_menue-web-1 (läuft)

## Geändert
- Start: `einsendung_holen.py --zweig real-menue-umbau …` → Exit 1 (Zweig `origin/real-menue-umbau` gibt es nicht).
  Der WIP-Commit 65235e76 des Helfers war aber lokal vorhanden; die drei Dateien seit seiner Basis auf main unverändert →
  mit `git checkout 65235e76 -- <3 Dateien>` übernommen.
- Danach gefunden: ein früherer, vollständiger Lauf desselben Auftrags (lokaler Zweig
  `auftrag-2026-12-06_menue-web-1-20261206-223127`, Commit 8cad1d8, MoveEye 4.44.0) hatte den Helfer-Stand schon fertig gebaut und
  getestet (Mehr-Gruppe «Fragen & Assistenten», «Werkzeuge & Gerät», menue_gruppen_test.py usw.). Die betroffenen Quell-Dateien
  sind auf main seit dessen Basis (c19350d) unverändert → Quell-Dateien (nicht gebaute Datei/ZIP) aus 8cad1d8 übernommen und auf
  4.44.2 neu gebaut.
- Inhalt (wie im 1. Lauf beschrieben):
  - **Neu `quelle/639zzzzzzzzz_menue_zentral.py`** (Helfer): btn_* → «Buttons», fuehrer_* → «Guide», Morse → «Morse & radio»,
    radio_volume → Lautsprecher, game_funnel_hours → «Remote access», nacht_auto_* → «Simulator»; 28 Unterabschnitte (MENU_SUB),
    43 zentrale Einstellungen in 5 Karten über `/api/zentral` (nur Admin, ruft vorhandene Setzer, keine Geheimnisse); Kopf in 3 Karten.
  - **`639zzzg_mehr_stil.py`**: Gruppen «Anzeigen & Tasten», «Fragen & Assistenten», «System & Updates»; Zeilen «Passwort & Benutzer»,
    «Warnungen»; Abkürzungen «→ …» (Kameras, Aufnahme, Gehtest, Zonen, Protokoll, Ort); alte Zeilen-IDs leiten auf «@…» weiter.
  - **`639zzzb_klar.py` (MORE_GROUPS)**: Mehr = Unterwegs (inkl. «Chatten mit Claude») · Spielen · **Fragen & Assistenten** (Blinki
    fragen, Anleitung, Tipps) · Hilfe & Drucken · **Werkzeuge & Gerät** (inkl. Homepage). «Weitere» nur Fangnetz, Selbsttest rot,
    wenn dort etwas landet. IDs travel/play/help/device bleiben, «ask» neu. Hinweis unten → «System & Updates». Texte in 5 Sprachen.
  - `525_web_mehr_seite.py` (Gehtest «→ Einstellungen › Erkennung»), `639zzzi_favoriten.py` (alte Favoriten → «@…»),
    Selbsttests 599c / 639c / 639zzy angepasst, `639p` + `simulator3d/ui_gemeinsam.json`: neue Blöcke `subs` und `einstellungen`.
  - **Neu `werkzeuge/menue_gruppen_test.py`** + Zeile in `ci_tests.txt` (basis); `live_tipps_test.py` auf neue Gruppennamen.
- Gebaut mit `bauen.py` (4.44.2, keine neue Nummer): `webcam_bewegung_4_44_2.py`, `moveeye_daten_4_44_2.zip`, `LANDKARTE.md`.

## Tests
- `bauen.py --pruefen`: ok (Luft 224 KiB bis 4 MiB).
- `ci_lauf.py --pruefen`: OK (151 Tests).
- `menue_gruppen_test.py`: GRÜN, 5 gelbe Faustregel-Warnungen (Kamera & Kopf 13 Karten, Erkennung 15, Netz & Zugang 7,
  System & Updates 9, Schutz-Werkzeuge 8 – wie im Hinweis erwartet; Aufteilen ist Teil 2).
- `landkarte_test.py`: OK. `web_rauchtest.py` (ohne Browser): OK.
- `--self-test .`: alles grün ausser
  - «versions.json signatures» (normal: neu gebaute Datei nicht signiert);
  - «Start page: own pictures (639zzzzf)» – `ValueError: substring not found`: der Test erwartet den Link `Sim/?grossvater=1`;
    auf diesem Pi liegt ein geprüftes Sim-Manifest mit `grossvater-web.zip` im Datenordner, dann zeigt die Kachel auf `Grossvater/`.
    Hängt am Gerät, nicht am Menü-Umbau (639zzzzf nicht angefasst, war schon im 1. Lauf so).
- **Nicht getestet:** Browser-Tests (mehrstil_test, favoriten_test, live_tipps_test, sicherheit_karte_test …), Simulator/Godot mit
  den neuen JSON-Blöcken – laufen auf GitHub.

## Offen / Fragen
- Zweig `real-menue-umbau` fehlt auf origin; der Helfer-Stand kam aus dem lokalen WIP-Commit 65235e76 bzw. dem 1. Lauf (8cad1d8).
  Bitte prüfen, ob das der gewollte Stand ist. `git ls-remote` brauchte eine Freigabe (abgelehnt).
- `sicherheit_karte_test.py` erwartet evtl. den Titel «Sicherheit» (Zeile heisst jetzt «Passwort & Benutzer», GROUPS-Karte wegen
  fester Anker unverändert) – kann auf GitHub rot werden.
- Startbilder-Selbsttest (639zzzzf) hängt vom Sim-Manifest im Datenordner ab → robuster machen (eigener Auftrag?).
- Texte/Anleitung mit «Einstellungen › System» / «Daten & Updates» (Entscheid 5) noch alt – laut Kette Teil 2.
- Unterschiede Web ↔ Fenster ↔ Simulator (vorübergehend, gewollt): neue Gruppen «Anzeigen & Tasten», «Fragen & Assistenten»,
  «System & Updates», Namen «Passwort & Benutzer» / «Warnungen» / «Werkzeuge & Gerät», Mehr-Gruppe «Fragen & Assistenten» und
  Abkürzungen «→ …» nur im Web; Fenster (TK_GROUPS: nur neue Abschnitte) und Simulator noch alt.
- Lokal committen ging nicht (git-Identität fehlt); alle Änderungen sind gestaged, MoveEye sendet selbst ein.
- Datei `.selftest.log` (Ausgabe des Selbsttests) liegt ungetrackt im Hauptordner; `rm` war nicht erlaubt – kann gelöscht werden.
- `auftraege/2026-12-07_menue-umbau-web-2/auftrag.md` (Entscheide 1–6) fehlt in der Kopie; Zweig
  `origin/einsendung/2026-12-06_auftrag-2026-12-07_menue-umbau-web-2` ebenfalls nicht vorhanden.
