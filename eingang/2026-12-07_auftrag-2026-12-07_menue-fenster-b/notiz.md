# Einsendung: auftrag-2026-12-07_menue-fenster-b

- **Was:** Ergebnis des Auftrags «Menü-Umbau – Teil 3 von 4 (Desktop-Fenster gleich wie Web)» (`auftraege/2026-12-07_menue-fenster-b/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.2 · Entwickler-Kopie auf Commit 102a106 (07.12.2026 04:35)
- **Ergebnis:** fertig
- **Kosten:** $5.9801 (Schätzung von Claude Code) · Budget $10.00 · Dauer 38 Min. · Runden 133
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_menue-fenster-b/`

## Dateien

- `auftraege/2026-12-07_menue-fenster-b/bericht.md`
- `auftraege/2026-12-07_menue-fenster-b/fenster_probe.py`
- `auftraege/2026-12-07_menue-fenster-b/inspekt.py`
- `auftraege/2026-12-07_menue-fenster-b/selbsttest_kurz.py`
- `quelle/066_alarm_extras.py`
- `quelle/460_web_werkzeugseite.py`
- `quelle/470_web_simulatorseite.py`
- `quelle/516_web_guide2.py`
- `quelle/525_web_mehr_seite.py`
- `quelle/531a_web_push_karten.py`
- `quelle/540_web_anleitung_aufnahmen.py`
- `quelle/562_uebersetzungen_smalltv.py`
- `quelle/570_fenster.py`
- `quelle/572_fenster_reiter.py`
- `quelle/585_fenster_guide2.py`
- `quelle/593_fenster_aufraeumen.py`
- `quelle/599c_fenster_led.py`
- `quelle/602_uebersetzungen_alarm.py`
- `quelle/610_anleitung_ergaenzungen.py`
- `quelle/633_uebersetzungen_guide2.py`
- `quelle/639c_menu_struktur.py`
- `quelle/639p_ui_gemeinsam.py`
- `quelle/639q_schalter.py`
- `quelle/639zb_ui_abgleich.py`
- `quelle/639zi_lade_led.py`
- `quelle/639zzc_datentausch.py`
- `quelle/639zzd_bestimmen.py`
- `quelle/639zzi_kamerawahl.py`
- `quelle/639zzp_qr_karten.py`
- `quelle/639zzy_digitaler_rucksack.py`
- `quelle/639zzzb_klar.py`
- `quelle/639zzzg_mehr_stil.py`
- `quelle/639zzzi_favoriten.py`
- `quelle/639zzzn_rucksack_netz.py`
- `quelle/639zzzt_transportmodus.py`
- `quelle/639zzzz_zeitfenster.py`
- `quelle/639zzzzk_claude_zzz_fuehrer.py`
- `quelle/639zzzzm_markier_karte.py`
- `quelle/639zzzzzzzl_lade_led_rgb.py`
- `quelle/639zzzzzzzs_statusbox.py`
- `quelle/639zzzzzzzt_entwickler_kopie.py`
- `quelle/639zzzzzzzt_pi_claude.py`
- `quelle/639zzzzzzzu_testversion.py`
- `quelle/639zzzzzzzzv_videos_holen.py`
- `quelle/639zzzzzzzzz_menue_zentral.py`
- `quelle/639zzzzzzzzzz_menue_fenster.py`
- `simulator3d/ui_gemeinsam.json`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/live_tipps_test.py`
- `werkzeuge/menue_faustregel_test.py`
- `werkzeuge/menue_gruppen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht Auftrag 2026-12-07_menue-fenster-b (Menü-Umbau Teil 3 von 4)

Das Pi-Fenster zeigt unter «Einstellungen» jetzt dieselben 10 Gruppen wie das Web, mit gleicher Reihenfolge, gleichen Namen und gleichen Zeilen. Alles kommt aus derselben Quelle (`ui_gemeinsam.json` «einstellungen» und «subs»), es gibt keine zweite Liste. Die Tests ohne Browser sind grün. Rot sind nur zwei Fehler, die es schon vorher gab. Ein echtes Fenster unter Xvfb lief nicht.

## Geändert
- **Start:** `einsendung_holen.py` für menue-web-1 und menue-web-2-b gaben beide Exit 0. `hinweise.md` und die Berichte von Teil 1 und 2 habe ich aus den Einsende-Zweigen gelesen.
- **Entscheid, bitte prüfen:** `TK_GROUPS` behält innen die alten IDs. Sonst wird die Prüfung 639p rot, denn Web-`GROUPS` (530) und «groups» durfte ich nicht ändern. Sichtbar sind trotzdem die neuen Gruppen, wie beim Mehr-Stil im Web.
- **Neuer Teil `639zzzzzzzzzz_menue_fenster.py`:**
  - Er baut die sichtbaren Gruppen des Fensters.
  - Die Zeilentitel sind gleich wie im Web, zum Beispiel «Kopf / Automatik / Sicherheit» und «Passwort & Benutzer».
  - **Fragen & Assistenten und Homepage:** Blinki, Blinki steuern, Claude, Cloud & Modell und Homepage lassen sich jetzt im Fenster einstellen. Sie benutzen dieselben Setzer wie `/api/zentral`, mit den Unterabschnitten «Dateien & Internet», «Werkzeuge» und «Kosten».
  - Was nur im Web geht, hat einen Knopf «🌐 … ›» zum Browser.
  - **Darstellung & Sprache:** Hell/Dunkel, Sprache und Symbole.
  - Das Fenster «Blinki fragen» hat unten neu «⚙ Einstellungen».
  - In der Anleitung steht eine neue Zeile zum Fenster, in 5 Sprachen. Dazu gibt es einen eigenen Selbsttest.
- **639c:**
  - Der Kopf hat jetzt 3 eigene Teile, `TK_MENU_MERGE` ist leer. Dabei habe ich einen Fehler behoben: Automatik und Sicherheit waren im Zeilen-Fenster vorher gar nicht erreichbar.
  - Die Unterabschnitte «Name ▸» kommen aus «subs», mit gleicher Reihenfolge, Namen in 5 Sprachen und «x» = nur Experte. Neu sind `_menu_tk_subs` und `_menu_tk_keys`, `_menu_tk_fold` hat den Parameter `raw`.
- **570 und 593:** «KI-Modell ▸» und «Tierart ▸» sind jetzt Unterabschnitte. Die Schlüssel dazu kommen aus «subs». In 570 gibt es neu den Haken `_tk_groups_view`.
- **639zzzg (nur der Fenster-Teil):** Neu sind `TK_ROW_TITLES` und `TK_ROW_WORDS`, damit die 🔍-Suche auch die Einträge der Karten findet.
- `webcam_bewegung_4_44_2.py`, ZIP und `LANDKARTE.md` sind neu gebaut, ohne neue Nummer.

## Tests
- `bauen.py --pruefen`: ok, noch 209 KiB Platz.
- `ci_lauf.py --pruefen`: OK (152 Tests).
- `menue_gruppen_test.py`: grün mit 5 Warnungen.
- `menue_faustregel_test.py`: grün mit 8 Warnungen. Beide Zahlen sind gleich wie vorher.
- **Selbsttest:** 188 ✓ und 2 ✗.
  - Die zwei Fehler gab es schon vorher: die Signatur (der Bau ist nicht signiert) und die Startbilder (639zzzzf).
  - Grün sind unter anderem 639p (gleiche IDs in Web, Fenster und `ui_gemeinsam.json`), 639c und der neue Teil.
- **Fenster mit Ersatz-tkinter** (`fenster_probe.py`): Alle Zeilen sind in «Einfach» (65) und «Experte» (69) gebaut, die Unterabschnitte erscheinen. Fehler gab es nur bei Relais, WLAN und Updates. Sie kommen vom Ersatz-Fenster, nicht vom Umbau.
- Beim Laden des Programms für die Tests hat libcamera die Kameras kurz angesprochen und «busy» gemeldet, weil MoveEye läuft.
- **Nicht getestet:**
  - Ein echtes Fenster unter Xvfb: Ich konnte nicht nachsehen, ob Xvfb installiert ist, weil `ls` ausserhalb des Ordners abgelehnt wurde.
  - Die Klicks selbst: Speichern aus dem Fenster und der Knopf «⚙ Einstellungen» im Blinki-Fenster.
  - Der Start ohne ZIP.
  - Die Browser-Tests. Sie laufen auf GitHub.

## Offen / Fragen
1. Sollen die IDs in TK_GROUPS ganz umgestellt werden? Dann müssen Web-`GROUPS` (530), «groups» und der Simulator mitziehen. Das wäre ein eigener Auftrag.
2. Für die Abschreckung gibt es keinen Unterabschnitt in «subs». Die Tabelle bleibt im Reiter «Schutz» wie bisher.
3. Die Push-Karten im Fenster (571a) haben noch keine Unterabschnitte je Dienst. Das habe ich bewusst ausgelassen.
4. Den Cloud-Schlüssel kann man im Fenster eingeben, so wie die anderen geheimen Felder dort. Er wird nie angezeigt. Ist das gewollt, oder soll das nur im Browser gehen?
5. Committen ging nicht, weil die git-Identität fehlt. Alle Änderungen sind gestaged.
6. Die Hilfsskripte im Auftragsordner (`inspekt.py`, `fenster_probe.py`, `selbsttest_kurz.py`) können weg.

Der ganze Bericht steht in `auftraege/2026-12-07_menue-fenster-b/bericht.md`, die Kurzform in `.auftrag_bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 51 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (6 Befehle)
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 werkzeuge/menue_gruppen_test.py`
  - `python3 werkzeuge/menue_faustregel_test.py`
  - `python3 webcam_bewegung_4_44_2.py --self-test .`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 06:00._
