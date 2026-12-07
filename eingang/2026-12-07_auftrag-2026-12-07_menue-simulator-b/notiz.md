# Einsendung: auftrag-2026-12-07_menue-simulator-b

- **Was:** Ergebnis des Auftrags «Menü-Umbau – Teil 4 von 4 (Simulator gleich wie MoveEye)» (`auftraege/2026-12-07_menue-simulator-b/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.2 · Entwickler-Kopie auf Commit 102a106 (07.12.2026 04:35)
- **Ergebnis:** fertig
- **Kosten:** $6.9284 (Schätzung von Claude Code) · Budget $9.00 · Dauer 3 Min. · Runden 12
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_menue-simulator-b/`

## Dateien

- `auftraege/2026-12-07_menue-simulator-b/bericht.md`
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
- `simulator3d/i18n/abdeckung.txt`
- `simulator3d/i18n/texte.json`
- `simulator3d/scripts/main_einstellungen.gd`
- `simulator3d/scripts/main_menues.gd`
- `simulator3d/scripts/mehr.gd`
- `simulator3d/ui_gemeinsam.json`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/live_tipps_test.py`
- `werkzeuge/menue_faustregel_test.py`
- `werkzeuge/menue_gruppen_test.py`
- `werkzeuge/ui_gemeinsam_test.gd`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht Auftrag 2026-12-07_menue-simulator-b (Menü-Umbau Teil 4 von 4, Simulator)

Der Umbau im Simulator ist erledigt, aber der Godot-Code lief nie: Auf dem Pi gibt es kein `godot`. Die Godot-Tests laufen erst auf GitHub; ein Tippfehler im GDScript würde erst dort auffallen.

## Geändert
- **Start:** Alle drei Vorgänger (menue-web-1, menue-web-2-b, menue-fenster-b) liessen sich holen (Exit 0). Ihre Berichte habe ich gelesen.
- **Hell / Dunkel / Rotlicht:**
  - Die Wahl steht neu in System › Grafik, in der Reihenfolge Hell, Rotlicht, Dunkel wie bei MoveEye. Sie ist auch in «Einfach» sichtbar.
  - In «Mehr» bleibt nur eine Abkürzung «→ System › Grafik», die dorthin springt.
  - ◐ in der Leiste und im Kopf-Menü schalten weiter direkt um.
- **Updates nur einmal:** Der Hauptort ist System › Updates.
  - Die Zeile in «Mehr» zeigt «→ System › Updates · Version …» und springt dorthin.
  - Der versteckte Schalter `dev_updates` steht nicht mehr unter Entwickler, sondern auch unter System › Updates. Das merkt man nur auf der Simulator-Seite von MoveEye.
- **Unterabschnitte «Name ▸» innerhalb eines Teils:**
  - Die Namen kommen aus dem Block `subs` in `ui_gemeinsam.json`. Heute betrifft das zwei Einstellungen, die es auch in MoveEye gibt:
    - Lautsprecher › «Stimme (Piper) ▸»
    - Gerät & Hilfe › «Tipps & Rundgänge ▸»
  - Für die Faustregel (höchstens 12 pro Unterabschnitt) neue Unterabschnitte in den Sim-eigenen Teilen:
    - Besuch › Verhalten: «Menschen ▸» und «Tiere ▸»
    - Besuch › Von selbst: «Statisten ▸»
    - Besuch › Abläufe und Wetter › Mehr Wetter: «Bergtal ▸»
  - Was darin steht, bleibt in «Einfach» erreichbar (zugeklappt).
- **`ui_gemeinsam.json`:** Bei `subs.voice` steht neu `"sim": ["stimme_modus"]`, dazu eine kurze Beschreibung. `bauen.py` hat die Datei in `639p` neu eingebettet; sonst habe ich an MoveEye nichts geändert.
- **Texte:** 6 neue Texte mit en/fr/it/rm in `texte.json`.
- **Test:** `werkzeuge/ui_gemeinsam_test.gd` hat einen neuen Abschnitt `_menue_umbau`, der diese Umstellungen prüft.
- Keine neue Sim-Nummer.
- **Bericht:** steht in `.auftrag_bericht.md` und `auftraege/2026-12-07_menue-simulator-b/bericht.md`.
- **Commit:** MoveEye hat den Stand des ersten Laufs selbst lokal committet (2b46a9e). Den nachgeführten Bericht konnte ich nicht committen, weil auf dem Pi die git-Identität fehlt; er ist nur gestaged.

## Tests
- `sim_texte.py --pruefen`: OK (0 neu, 0 Lücken).
- `bauen.py` und `bauen.py --pruefen`: OK.
- `menue_faustregel_test.py`: grün, mit denselben 8 Warnungen wie nach Teil 3.
- **Nicht getestet:**
  - Der Godot-Test `ui_gemeinsam_test.gd` und der Simulator selbst. Den GDScript-Code habe ich nur von Hand durchgesehen.
  - Die Zahlen zur Faustregel habe ich von Hand im Code gezählt, nicht im laufenden Simulator.
  - Den Selbsttest von MoveEye habe ich nicht laufen lassen.

## Offen / Fragen
1. Die Knöpfe für Testversionen («🧪 Neuste Testversion holen» / «⏪ Zurück») gibt es auch im Entwickler-Fenster. Ich habe sie dort nicht durch eine Abkürzung ersetzt (nichts entfernen ohne Nachfrage). Sollen sie dort bleiben?
2. Die Sim-Karte heisst weiter «System», im Web «System & Updates». Die Status-LED und der SmallTV stehen im Simulator nicht unter «Anzeigen & Tasten». Beides umzustellen braucht `main.gd` und MoveEye, also einen eigenen Auftrag, zusammen mit der Frage aus Teil 3 zu den Kennungen (IDs) im Fenster.
3. Die Namen der Unterabschnitte erscheinen auf Deutsch, wie heute alle Teil-Namen im Bedienfeld.
4. Der Rundgang (`tour.gd`) erwähnt Hell/Rotlicht/Dunkel noch unter «Mehr». Der Satz stimmt noch (dort steht jetzt die Abkürzung), darum habe ich ihn nicht geändert.
5. In `main.gd` steht bei der Gruppe Entwickler noch der Teil «Updates». Er bleibt leer und erscheint nicht; die Datei gehörte nicht zum Auftrag.

## Automatisch erfasst (MoveEye)

- **Geändert:** 54 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (1 Befehle)
  - `python3 werkzeuge/bauen.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 07:16._
