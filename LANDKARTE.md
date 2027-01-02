# LANDKARTE – wo steht was in MoveEye

_Automatisch erzeugt von `werkzeuge/landkarte.py` bei jedem Bau (`python3 werkzeuge/bauen.py`) – nicht von Hand ändern._

Bearbeitet wird in `quelle/` (nie die gebaute Datei `webcam_bewegung_X_Y_Z.py`). Alle Teile sind zusammen *ein* Programm (gemeinsame Namen, keine Importe). Suchen: `grep -n "def name" quelle/*.py`. Regeln: `CLAUDE.md` (Pi-Claude: `CLAUDE_PI.md`), Regeln für die Teile und ihre Köpfe: `quelle/LIESMICH.md`, nach Thema: `quelle/THEMEN.md`.

Inhalt: **Abläufe** (Start, Alarm / Push, Update, Web / Seiten, Einstellungen, Selbsttest) · **Ketten** (wer überschreibt wen) · **Listen zum Eintragen** (ROUTE_HOOKS, PAGE_FILTERS, CFG_MIGRATIONS, TEXT_CHOICE_HOOKS, TEXT_CHOICE_FILTERS, ROLE_HOOKS) · **quelle/** (jeder Teil) · Kurzübersicht games/, werkzeuge/, simulator3d/.

## Abläufe – wo man einsteigt

Die wichtigsten Wege durchs Programm, Schritt für Schritt. Hinter jedem Namen die Teile, die ihn definieren (in Bau-Reihenfolge, **fett** = diese Fassung gilt am Schluss; ein späterer Teil ist meist eine Hülle, die die frühere Fassung aufruft). Die Schritte stehen in `werkzeuge/landkarte.py` (`ABLAEUFE`); «FEHLT» = den Namen gibt es nicht mehr – dort nachführen.

### Start

`python3 webcam_bewegung_X_Y_Z.py` – alles im Block `if __name__ == "__main__":` von Teil 640.

1. Befehlszeile; Signieren und Selbsttest steigen hier schon aus – `make_manifest` (390), `self_test` (390 → **557**)
2. Datenordner, Start-Wächter (die Webseite muss kommen) – `set_data_dir` (010), `start_watchdog_arm` (140)
3. Einstellungsdatei vorbereiten und laden (Umzüge alter Schlüssel: zuerst Teil 040, dann die Liste der späteren Teile statt Hüllen) – `prepare_settings_file` (010 → **639zzzzzzzu**), `load_settings` (040 → 557 → 639zb → **639zzzzzzzu**), `_settings_migrations` (040), `CFG_MIGRATIONS` (040 (17 Einträge aus 17 Teilen, Liste unten))
4. erste Hintergrund-Threads: Uhr, Postausgang, Wächter – `clock_guard_loop` (140), `outbox_loop` (060), `guard_watch_loop` (140)
5. nur eine MoveEye aufs Mal – `instance_lock` (140), `instance_takeover` (140)
6. nach einem Update: zurück, wenn die neue Version abstürzt; Zusatzdaten (ZIP) da oder nachladen – `start_guard` (390), `zusatz_start` (397), `run_guard_start` (390 → **578**)
7. Aufnahme-Ring, Kamera und Erkennung – `LoopRecorder` (420), `MotionWatch` (410)
8. Webserver (Flask) und Schutz-Zustand – `WebStream` (550), `WebStream.start` (550), `arm_tick` (130)
9. Netz und eigenes WLAN, Autostart nachführen – `NetAuto` (160), `boot_hotspot` (140 → **639zzzzzzzu**), `autostart_follow_version` (140 → **639zzzzzzzu**)
10. Kamera-Schleife im eigenen Thread, danach das Fenster (oder headless warten) – `MotionWatch.run` (410), `App` (570)

### Alarm / Push

Vom Kamerabild bis zur Nachricht aufs Handy.

1. Bild holen, Bewegung finden, einordnen (Wärmebild, KI) – `MotionWatch._run_loop` (410), `MotionWatch.foreground` (410 → 639zzt → **639zzz**), `MotionWatch.classify` (410), `AIDetector.detect` (180 → 639zz → **639zzz**)
2. Ist es ein Alarm? Schutz an, «Bist du's?», doppelte Bestätigung, Platz, Weitwinkel-Wache – `MotionWatch.handle_recording` (410), `is_armed` (130 → 639zzz → **639zzzt**), `alarm_gate` (066 → 317 → 639zw → **639zy**)
3. Bild und Rahmen für «Was war das?» und die Knöpfe in der Nachricht – `alarm_ctx_note` (066 → 552 → **639zy**)
4. Push über ntfy / Telegram / Webhook (eigener Thread, ohne Netz in den Postausgang) – `Notifier.person` (060 → 579a → 579b → 639zy → **639zzzzzg**), `Notifier._dispatch` (060 → 639zy → 639zzc → 639zzzzp → **639zzzzq**), `Notifier._send_main` (060), `outbox_add` (060)
5. Alarm im Browser, Schutz-Eskalation, LED, Vorlesen, Licht und Sirene – `push_alert` (020 → 163a → 639zzzzv_vorlesen → **639zzzzzg**), `protect_on_alert` (135), `light_alarm` (070 → 162 → 396 → **639zzzzzg**), `siren_alarm` (250 → 396 → 599c → **639zzzzzg**)
6. die Webseite holt die Alarme ab (`/api/alerts`) und zeigt sie (ALERT_JS); Protokoll – `ALERTS` (020), `ALERT_JS` (510 (+1 Teile ändern es)), `log_event` (020 → **163a**)

### Update

Neue Version holen, prüfen, wechseln – und zurück, wenn sie nicht läuft.

1. Liste holen (versions.json) und Version wählen (Brücke 3.0.2, «needs») – `update_check` (390), `local_versions` (380), `update_pick` (397)
2. selbst nachsehen (Update-Modus «auto» / «dev») – `UpdateWatcher` (390)
3. laden, Grösse / SHA-256 / Signatur prüfen, ablegen – `update_install` (390 → **639u**), `_verify_program` (390), `sig_ok` (380), `update_unsigned_ok` (380)
4. neu starten (os.execv), beim nächsten Start prüfen und notfalls zurück – `update_restart` (390), `start_guard` (390)
5. Zusatzdaten-ZIP: prüfen, fehlt sie, über dieselbe Quelle nachladen – `_zd` (012), `zusatz_start` (397)
6. Gegenseite beim Veröffentlichen: versions.json schreiben und signieren – `make_manifest` (390)

### Web / Seiten

Flask-App in `WebStream.start`; die Routen späterer Teile tragen sich mit einer eigenen Funktion in die Liste `ROUTE_HOOKS` ein (Phase 2, statt Hüllen um `smalltv_routes`).

1. Server, Anmeldung, die Routen – `WebStream.start` (550), `web_serve` (550), `web_make_server` (550)
2. Rechte der Benutzer mit Rolle (alle ausser Administrator, `role_guard`): Liste der späteren Teile statt Hüllen (der zuletzt eingetragene fragt zuerst, `ROLE_NEXT` = weiter), sonst Teil 040 – `role_allows` (040), `ROLE_HOOKS` (040 (29 Einträge aus 29 Teilen, Liste unten)), `ROLE_NEXT` (040)
3. Routen späterer Teile: Liste, in Teil-Reihenfolge aufgerufen (zuerst der SmallTV, 552) – `ROUTE_HOOKS` (550 (116 Einträge aus 115 Teilen, Liste unten)), `smalltv_routes` (552)
4. Seiten-Vorlagen – `WEB_PAGE` (530 (+95 Teile ändern es)), `HELP_PAGE` (540 (+172 Teile ändern es))
5. gemeinsame Teile einer Seite (`/*COMMON*/`, `/*ALERTS*/`, `<!--NAV-->`) über render_page, danach die Filter der späteren Teile (Liste statt Hüllen) – `render_page` (510), `PAGE_FILTERS` (510 (70 Einträge aus 70 Teilen, Liste unten)), `COMMON_JS` (510 (+1 Teile ändern es)), `HEADER_JS` (510), `ALERT_JS` (510 (+1 Teile ändern es)), `nav_html` (470 → 639zzo → 639zzzc → **639zzzi_favoriten**)
6. Unterseiten-Hülle «MWFX» (Mehr, Unterseiten) – `UF_JS` (639zzzzx)
7. Texte und Sprachen (Schlüssel = englischer Text) – `tr` (560 → **639c**), `DE` (560), `TRX` (050), `hx_register` (560), `web_texts` (030 → **639c**)

### Einstellungen

Schema-basiert: Standardwerte, Listen der Schalter / Regler / Texte, Abschnitte.

1. Standardwerte und Werkseinstellungen – `CFG` (020), `DEFAULTS` (020), `FACTORY_CFG` (636)
2. Schalter / Regler / Texte, Abschnitte, Fenster-Gruppen – `TOGGLES` (570 (+1 Teile ändern es)), `SLIDERS` (570 (+1 Teile ändern es)), `TEXTS` (030), `SECTIONS` (570), `TK_GROUPS` (570)
3. Auswahl einer Text-Einstellung (enum): Liste der späteren Teile statt Hüllen (der zuletzt eingetragene fragt zuerst, sonst Teil 030), danach die Filter – `text_choice_pairs` (030), `TEXT_CHOICE_HOOKS` (030 (20 Einträge aus 20 Teilen, Liste unten)), `TEXT_CHOICE_FILTERS` (030 (2 Einträge aus 2 Teilen, Liste unten))
4. Schema fürs Web (Menü, Gruppen) und gültige Werte – `web_schema` (540 → 639c → **639zzzzzzzzz**), `web_specs` (540)
5. ändern übers Web (`/api/set`) und Import – `set_cfg` (540 → **639zzp**), `apply_settings` (040)
6. speichern und laden (Umzüge alter Einstellungen über `CFG_MIGRATIONS`); nur der Administrator / gesperrt – `save_settings` (040 → **639zb**), `save_settings_now` (040), `load_settings` (040 → 557 → 639zb → **639zzzzzzzu**), `CFG_MIGRATIONS` (040 (17 Einträge aus 17 Teilen, Liste unten)), `USER_SETTINGS_DENY` (040), `LOCK_DENY_KEYS` (390)
7. im Fenster – `App._build_section` (570 → 571a → 573 → 578 → 587 → 588 → 599b → 599c → 639c → 639d → 639zw → 639zz → 639zzp → 639zzzn → 639zzzo → 639zzzt → 639zzzw → 639zzzz → 639zzzzy → 639zzzzz_akku_luecken → 639zzzzz_schlaf_wecken → 639zzzzzg → 639zzzzzx → 639zzzzzzzl → 639zzzzzzzt_entwickler_kopie → 639zzzzzzzt_pi_claude → 639zzzzzzzt_tailscale_zert → 639zzzzzzzu → 639zzzzzzzzv → 639zzzzzzzzx → 639zzzzzzzzzz → 639zzzzzzzzzzs_flipper → 639zzzzzzzzzzu → **639zzzzzzzzzzzp**)

### Selbsttest

`python3 webcam_bewegung_X_Y_Z.py --self-test .` (im CI ohne Signaturen).

1. Einstieg und die festen Prüfungen – `self_test` (390 → **557**)
2. weitere Prüfungen: jeder Teil hängt seine `…_selftest` an – `SELFTEST_EXTRA` (395)
3. die `…_selftest` stehen als Quelltext in der Zusatz-ZIP – `_zd_fn` (012)
4. Signaturen in versions.json (nur mit Ordner) – `sig_ok` (380)

## Ketten – mehrfach definierte Namen (308)

Ein späterer Teil definiert denselben Namen noch einmal (gewollt, markiert mit `_<name>_base = <name>` oder `# wraps:`, siehe `quelle/LIESMICH.md`). Reihenfolge = Bau-Reihenfolge; **fett** = diese Fassung gilt am Schluss. «Ersatz» = ruft die frühere Fassung nicht auf (ersetzt sie ganz), sonst Hülle. Wer etwas ändern will, sucht die Stelle in der **letzten** Fassung und prüft die Hüllen davor.

- `_blinki_stream`: 639zzzzk_blinki_kern → **639zzzzk_claude_zz_kosten**
- `_cc_call_once`: 639zzzzk_claude_chat → 639zzzzk_claude_werkzeuge → 639zzzzk_claude_y_internet → **639zzzzk_claude_zz_kosten**
- `_cc_on_event`: 639zzzzk_claude_chat → **639zzzzk_claude_zz_kosten**
- `_ccf_code_acts`: 639zzzzk_claude_werkzeuge → **639zzzzk_claude_y_internet**
- `_ccf_collector`: 639zzzzk_claude_werkzeuge → **639zzzzk_claude_y_internet**
- `_clean_schedule`: 030 → **639zz**
- `_drill_end_later`: 141 → **565**
- `_game_icon`: 340 → **639zzh**
- `_host_path_ok`: 639zzzzw_host_demo → **639zzzzw_hp_selbst**
- `_hp_ours`: 639zzzh_homepage → **639zzzzf**
- `_kopf_noise_tick`: 162 → **639zzzzzg**
- `_kopf_ov_tick`: 162 → **639zzzzzg**
- `_kopf_tick`: 162 → **639zzzt**
- `_px_tk_head`: 571a → **639zzzzp**
- `_px_tk_paint`: 571a → **639zzzzp**
- `_px_tk_panel`: 571a → **639zzzzp**
- `_rx_paths`: 639zzzzzze → **639zzzzzzf**
- `_servo_inhibit`: 072 → **639zzzzw_host_demo**
- `_tk_sim_head`: 572 → 592 → 599a → **599d**
- `_vh_tk_panel`: 639zzzzzzzzv → **639zzzzzzzzw**
- `_vh_work`: 639zzzzzzzzv → **639zzzzzzzzw**
- `ai_model_dirs`: 170 → **639zzzzw_host_demo**
- `ai_model_download`: 170 → **639zzzzw_host_demo**
- `AIDetector.detect`: 180 → 639zz → **639zzz**
- `AIDetector.infer`: 180 → **639zw**
- `alarm_ctx_note`: 066 → 552 → **639zy**
- `alarm_gate`: 066 → 317 → 639zw → **639zy**
- `alx_base`: 066 → **639zzzzb**
- `alx_buttons`: 066 → **639zzzzp**
- `alx_do`: 066 → **639zzzzp**
- `alx_label`: 066 → **639zy**
- `alx_ntfy_actions`: 066 → 639zy → 639zzzzb → **639zzzzp**
- `alx_telegram_markup`: 066 → 639zy → 639zzzzb → **639zzzzp**
- `alx_token`: 066 → **639zzzzp**
- `App.__init__`: 570 → **639zu**
- `App._blinki_win`: 639zzzzk_blinki_web → **639zzzzzzzzzz**
- `App._build`: 570 → **581**
- `App._build_header`: 570 → 639s → **639sb**
- `App._build_left`: 570 → **639zzzl**
- `App._build_section`: 570 → 571a → 573 → 578 → 587 → 588 → 599b → 599c → 639c → 639d → 639zw → 639zz → 639zzp → 639zzzn → 639zzzo → 639zzzt → 639zzzw → 639zzzz → 639zzzzy → 639zzzzz_akku_luecken → 639zzzzz_schlaf_wecken → 639zzzzzg → 639zzzzzx → 639zzzzzzzl → 639zzzzzzzt_entwickler_kopie → 639zzzzzzzt_pi_claude → 639zzzzzzzt_tailscale_zert → 639zzzzzzzu → 639zzzzzzzzv → 639zzzzzzzzx → 639zzzzzzzzzz → 639zzzzzzzzzzs_flipper → 639zzzzzzzzzzu → **639zzzzzzzzzzzp**
- `App._build_sidebar`: 570 → 639c → **639d**
- `App._build_source_box`: 570 → **639zzzzzze**
- `App._fbtn`: 570 → **595**
- `App._fov_box`: 582 → **639zzzzzzd**
- `App._qs_list`: 570 → 581 → **639zv**
- `App._qs_paint`: 570 → **639zv**
- `App._refresh`: 570 → 583 → 595 → **599f**
- `App._sb`: 570 → **598**
- `App._status`: 570 → **598**
- `App._sub`: 570 → **639c**
- `App._tabs`: 570 → **639zzzi_favoriten**
- `App._tk_extras`: 570 → 639zzzzz_akku_luecken → **639zzzzzzzzl**
- `App._tk_live_land`: 570 → **581**
- `App._tk_more_bar`: 639w → 639zj → 639zzc → 639zze → 639zzz → 639zzzzd → 639zzzzk_blinki_web → 639zzzzk_blinki_zzz_steuern → 639zzzzk_claude_chat → 639zzzzk_claude_zz_kosten → 639zzzzk_claude_zzz_fuehrer → 639zzzzv_vorlesen → 639zzzzzzf → **639zzzzzzx**
- `App._update_cpu`: 570 → **598**
- `App._update_health`: 570 → **639u**
- `App._update_video`: 570 → 578 → 639zv → **639zzzl**
- `App._update_wifi`: 570 → **598**
- `App._view_menu`: 570 → **639t**
- `App.toggle_theme`: 570 → **578**
- `apply_theme`: 570 → **578**
- `AudioMonitor._chunk`: 250 → 639zzz → **639zzzf**
- `autostart_check_boot`: 140 → **639zzzzzzzu**
- `autostart_follow_version`: 140 → **639zzzzzzzu**
- `autostart_refresh`: 140 → **639zzzzzzzu**
- `batt_save_pace`: 105 → **639zzz**
- `BatteryMonitor.ups_x12`: 100 → **639zzzzz_akku_luecken**
- `bio_free_need`: 639zzd → **639zzzzw_host_demo**
- `bks_cloud`: 639zzzzk_blinki_zzz_steuern → **639zzzzk_claude_zz_kosten**
- `blinki_answer`: 639zzzzk_blinki_kern → 639zzzzk_blinki_y_cloud → 639zzzzk_blinki_zz_plaudern → 639zzzzk_blinki_zzz_steuern → **639zzzzk_claude_zz_kosten**
- `blinki_ask`: 639zzzzk_blinki_wissen → 639zzzzk_blinki_y_cloud → 639zzzzk_blinki_y_mehr → 639zzzzk_blinki_zz_plaudern → 639zzzzk_blinki_zzz_steuern → **639zzzzk_claude_zz_kosten**
- `blinki_cloud_ready`: 639zzzzk_blinki_y_cloud → **639zzzzk_claude_zz_kosten**
- `blinki_engine_for`: 639zzzzk_blinki_wissen → **639zzzzk_blinki_y_cloud**
- `blinki_job_new`: 639zzzzk_blinki_kern → **639zzzzk_claude_zz_kosten**
- `blinki_job_view`: 639zzzzk_blinki_kern → 639zzzzk_blinki_y_mehr → 639zzzzk_blinki_zz_plaudern → **639zzzzk_blinki_zzz_steuern**
- `blinki_listen`: 639zzzzk_blinki_z_sprache → **639zzzzk_claude_sprache**
- `blinki_messages_more`: 639zzzzk_blinki_y_mehr → 639zzzzk_blinki_zz_plaudern → **639zzzzk_blinki_zzz_steuern**
- `blinki_page_state`: 639zzzzk_blinki_web → **639zzzzk_claude_zz_kosten**
- `blinki_session_start`: 639zzzzk_blinki_zzz_steuern → **639zzzzk_claude_sprache**
- `blinki_state`: 639zzzzk_blinki_kern → 639zzzzk_blinki_y_cloud → 639zzzzk_blinki_y_mehr → 639zzzzk_blinki_z_sprache → 639zzzzk_blinki_zz_plaudern → **639zzzzk_blinki_zzz_steuern**
- `boot_hotspot`: 140 → **639zzzzzzzu**
- `cam_fov_hv`: 318 → **639zzzzzzd**
- `cams_status`: 440 → 639zv → **639zzi**
- `cc_ask`: 639zzzzk_claude_chat → 639zzzzk_claude_werkzeuge → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zz_gesicht → 639zzzzk_claude_zz_kosten → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzz_video → 639zzzzk_claude_zzzzzz_roboter → **639zzzzk_claude_zzzzzzz_profile**
- `cc_call`: 639zzzzk_claude_chat → 639zzzzk_claude_werkzeuge → 639zzzzk_claude_y_internet → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzz_lesen → 639zzzzk_claude_zzzz_video → 639zzzzk_claude_zzzzz_zeigen → 639zzzzk_claude_zzzzzz_roboter → 639zzzzk_claude_zzzzzzz_profile → 639zzzzk_claude_zzzzzzz_rucksack → **639zzzzzzzzzzzzze**
- `cc_conv_view`: 639zzzzk_claude_chat → 639zzzzk_claude_x_vorschau → 639zzzzk_claude_zz_gesicht → **639zzzzk_claude_zzzzzzz_profile**
- `cc_delete`: 639zzzzk_claude_chat → 639zzzzk_claude_werkzeuge → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zzz_steuern → **639zzzzk_claude_zzzz_video**
- `cc_job_view`: 639zzzzk_claude_chat → 639zzzzk_claude_zz_gesicht → **639zzzzk_claude_zzzzzz_roboter**
- `cc_load`: 639zzzzk_claude_chat → **639zzzzk_claude_werkzeuge**
- `cc_messages`: 639zzzzk_claude_chat → 639zzzzk_claude_werkzeuge → **639zzzzk_claude_zz_gesicht**
- `cc_new`: 639zzzzk_claude_chat → **639zzzzk_claude_zzzzzzz_profile**
- `cc_state`: 639zzzzk_claude_chat → 639zzzzk_claude_sprache → 639zzzzk_claude_werkzeuge → 639zzzzk_claude_zz_gesicht → 639zzzzk_claude_zzz_modelle → 639zzzzk_claude_zzzzzzz_profile → **639zzzzzzzp**
- `ccf_acts_note`: 639zzzzk_claude_werkzeuge → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzzz_zeigen → **639zzzzk_claude_zzzzzzz_rucksack**
- `ccf_ensure`: 639zzzzk_claude_werkzeuge → **639zzzzk_claude_z_regeln**
- `ccf_run_tool`: 639zzzzk_claude_werkzeuge → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzz_lesen → 639zzzzk_claude_zzzz_video → 639zzzzk_claude_zzzzz_zeigen → 639zzzzk_claude_zzzzzzz_rucksack → **639zzzzzzzzzzzzze**
- `ccf_tool_defs`: 639zzzzk_claude_werkzeuge → 639zzzzk_claude_y_internet → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzz_lesen → 639zzzzk_claude_zzzz_video → 639zzzzk_claude_zzzzz_zeigen → 639zzzzk_claude_zzzzzzz_rucksack → **639zzzzzzzzzzzzze**
- `ccf_view`: 639zzzzk_claude_werkzeuge → 639zzzzk_claude_y_internet → 639zzzzk_claude_z_regeln → 639zzzzk_claude_zzz_steuern → 639zzzzk_claude_zzzz_lesen → 639zzzzk_claude_zzzz_video → 639zzzzk_claude_zzzzz_zeigen → **639zzzzk_claude_zzzzzzz_rucksack**
- `ccl_pack_ok`: 639zzzzk_claude_zzzz_lesen → **639zzzzk_claude_zzzzzzz_rucksack**
- `ccm_collect`: 639zzzzk_claude_z_regeln → **639zzzzk_claude_zzzzzzz_profile**
- `ccs_confirm`: 639zzzzk_claude_zzz_steuern → **639zzzzzzzzzzzzze**
- `ccv_say_job`: 639zzzzk_claude_sprache → **639zzzzk_claude_zzzzzz_roboter**
- `ccv_text_of`: 639zzzzk_claude_sprache → **639zzzzk_claude_zzzzzz_roboter**
- `ccv_units`: 639zzzzk_claude_sprache → **639zzzzk_claude_zz_gesicht**
- `clap_action`: 250 → 639zzzzzzw → **639zzzzzzzl**
- `crawl_push`: 418k → **639zzzzzg**
- `cur_lang`: 050 → **639c** (Ersatz)
- `DemoSource.__init__`: 210 → **639zzzzw_host_demo**
- `DemoSource.read`: 210 → **639zzzl**
- `DemoSource.set_fps`: 210 → **639zzzzw_host_demo**
- `desktop_notice`: 140 → **639zzzzzzzu**
- `Deterrence.check`: 370 → **639zzzzzg**
- `Deterrence.react`: 370 → **396**
- `diag_zip`: 300 → **639zb**
- `drill_battery_tick`: 141 → **565**
- `drill_start`: 141 → **565**
- `email_send`: 060 → **639zy**
- `ensure_cert`: 420 → **639zzzzzzzt_tailscale_zert**
- `erk_frame`: 415 → **546**
- `ExtraCam._process`: 440 → 639zzi → **639zzzzzzw**
- `fog_twi_frame`: 411 → **639zzz**
- `fotaq_action`: 639zzg → 639zzn → **639zzv**
- `fotaq_state`: 639zzg → 639zzn → **639zzv**
- `funk_audio_read`: 639zzzf → **639zzzi_mehrton**
- `funk_wav_bytes`: 639zzzf → **639zzzi_mehrton**
- `g2_help`: 586 → **639c**
- `g2_js`: 516 → **589**
- `games_file`: 340 → 639zzg → 639zzn → **639zzv**
- `games_install`: 340 → **639zzzzw_host_demo**
- `games_list`: 340 → 639zzg → **639zzn**
- `geh_page`: 639w → 639wc → **639wd**
- `ginv_base`: 343 → **556**
- `ginv_revoke`: 343 → **556**
- `ginv_routes`: 343 → 556 → **579b**
- `ginv_state`: 343 → **556**
- `Hardware._lights`: 080 → 163 → 163a → 639zi → 639zzz → **639zzzzzzzl**
- `health_check`: 120 → 639u → 639zb → 639zzzh_mikrofon_info → 639zzzzw_host_demo → 639zzzzzzzp → **639zzzzzzzzzzt**
- `helper_server_start`: 180 → **639zzzzzzzu**
- `host_routes`: 639zzzzw_host_demo → **639zzzzw_labor_feedback**
- `hotspot_switch_later`: 120 → **639zzzzzzzu**
- `hp_action`: 639zzzh_homepage → **639zzzzf**
- `hp_fixed_items`: 639zzzh_homepage → **639zzzzf**
- `hp_part`: 639zzzh_homepage → **639zzzzf**
- `hp_status`: 639zzzh_homepage → **639zzzzf**
- `is_armed`: 130 → 639zzz → **639zzzt**
- `kh_line`: 639zzx → **639zzzzzt**
- `kopf_claims`: 162 → 639zzz → 639zzzzm → **639zzzzzg**
- `kopf_frame`: 162 → 396 → 546 → **639zzzzzg**
- `kopf_ov_deg`: 162 → **163**
- `kopf_track_blocked`: 162 → 639zzzzm → **639zzzzzg**
- `kq_page`: 639zzq → 639zzx → 639zzzzo → 639zzzzzt → 639zzzzzw → 639zzzzzwt → **639zzzzzz**
- `kt_row`: 639zzx → **639zzzzzt**
- `led_button_event`: 163a → 639zzzzzzw → **639zzzzzzzl**
- `led_frame`: 163a → **639zzz**
- `led_routes`: 599c → **639zzzzzzzl**
- `LensCheck.feed`: 060 → **639zzz**
- `light_alarm`: 070 → 162 → 396 → **639zzzzzg**
- `light_out_pairs`: 070 → 163 → **163a**
- `light_pct`: 070 → **639zzzzzg**
- `lights_tick`: 070 → 163 → 639zzt → 639zzz → 639zzzzzg → **639zzzzzzzzl**
- `list_recordings`: 430 → **559**
- `load_settings`: 040 → 557 → 639zb → **639zzzzzzzu**
- `log_event`: 020 → **163a**
- `LoopRecorder._clean`: 420 → **639zzzzw_host_demo**
- `lupe_head_block`: 639zzzl → **639zzzt**
- `mode_disarms`: 135 → **639zzzzzzw**
- `mode_set`: 130 → **639zzzzzzw**
- `mode_state`: 130 → 639zzzw → **639zzzzzzw**
- `mode_tick`: 130 → **639zzzw**
- `morse_beep_chunks`: 639zzz → 639zzzf → **639zzzi_mehrton**
- `morse_do`: 639zzz → 639zzzf → **639zzzi_mehrton**
- `morse_end`: 639zzz → **639zzzf**
- `morse_plan`: 639zzz → 639zzzf → **639zzzi_mehrton**
- `morse_state`: 639zzz → 639zzzf → **639zzzi_mehrton**
- `MotionWatch._eco`: 410 → **639zzz**
- `MotionWatch._lowlight_decide`: 410 → 639zzt → **639zzz**
- `MotionWatch.foreground`: 410 → 639zzt → **639zzz**
- `MotionWatch.no_camera_frame`: 410 → **639u**
- `MotionWatch.track`: 410 → **416**
- `msglog_add`: 065 → **552**
- `nav_html`: 470 → 639zzo → 639zzzc → **639zzzi_favoriten**
- `NetAuto.__init__`: 160 → **639zzzzzzzu**
- `NetAuto.step`: 160 → **639zzzzy**
- `netauto_pause`: 160 → **639zzzzy**
- `Notifier._dispatch`: 060 → 639zy → 639zzc → 639zzzzp → **639zzzzq**
- `Notifier._webpush`: 060 → **639zzc**
- `Notifier.alert`: 060 → **639u**
- `Notifier.info`: 060 → **639u**
- `Notifier.main_configured`: 060 → **579a**
- `Notifier.person`: 060 → 579a → 579b → 639zy → **639zzzzzg**
- `Notifier.prealarm`: 060 → 579a → 579b → **639zzzzzg**
- `Notifier.test_all`: 060 → **579a**
- `obj_push`: 639zz → **639zzzzzg**
- `open_source`: 210 → 591 → 639zzzzw_host_demo → 639zzzzzze → **639zzzzzzzu**
- `own_ai_classmap`: 195 → **639zz**
- `own_ai_paths`: 195 → **639zz**
- `page_modes`: 586 → **639zb** (Ersatz)
- `PiCamSource.read`: 200 → **639zzzl**
- `play_page`: 639i → **639zzo**
- `prepare_settings_file`: 010 → **639zzzzzzzu**
- `protect_label`: 135 → 639zzz → **639zzzt**
- `protect_status`: 135 → **639zzz**
- `push_alert`: 020 → 163a → 639zzzzv_vorlesen → **639zzzzzg**
- `push_info`: 579a → **639zzzzp**
- `push_kind`: 635b → **639zz**
- `push_long`: 635b → **639zy**
- `push_short`: 635b → **639zy**
- `push_ssids`: 635c → **639zzzzy**
- `push_status_line`: 579a → **639zzzzp**
- `qr_routes`: 587 → **639u**
- `qrk_exec`: 639zzp → 639zzzzzzw → **639zzzzzzzl**
- `qrk_make_param`: 639zzp → 639zzzzk_blinki_z_sprache → 639zzzzk_blinki_zzz_steuern → 639zzzzk_claude_sprache → 639zzzzzzw → **639zzzzzzzl**
- `qrk_seen`: 639zzp → **639zzzzm**
- `qrk_what`: 639zzp → 639zzzzk_blinki_z_sprache → 639zzzzk_blinki_zzz_steuern → 639zzzzk_claude_sprache → 639zzzzzzw → **639zzzzzzzl**
- `radio_bplay`: 639zzzzd → **639zzzzv_vorlesen**
- `radio_play`: 639zzzzd → **639zzzzv_vorlesen**
- `radio_yield`: 639zzzzd → **639zzzzv_vorlesen**
- `rec_set_false`: 430 → **639zy**
- `RelayManager.update`: 190 → **639zzzzzg**
- `rest_tick`: 390 → 639zzzzzzzzx → **639zzzzzzzzzzs_flipper**
- `run_guard_start`: 390 → **578**
- `save_settings`: 040 → **639zb**
- `scan_sources`: 210 → **639zzi**
- `schedule_save`: 030 → **639zz**
- `security_check`: 300 → **639zzzzw_host_demo**
- `self_test`: 390 → **557**
- `sens_fire`: 280 → **639zzzzzg**
- `sens_used_gpios`: 280 → 599c → **639zi**
- `servo_client_state`: 541 → **639zzzt**
- `servo_release`: 072 → **555**
- `servo_routes`: 541 → 557 → **639zzzzzx**
- `set_cfg`: 540 → **639zzp**
- `set_text`: 030 → 579a → 639zz → **639zzzzz_schlaf_wecken**
- `sim_control`: 290 → **639y**
- `sim_hub`: 139 → 416 → 579b → **591**
- `sim_hub_do`: 139 → 416 → **591**
- `sim_state`: 290 → 292 → 554 → 555 → 591 → 599c → 635a → 639d → 639u → 639zb → 639zi → **639zzzzzg**
- `sim_stats`: 300 → **558**
- `sim_status`: 340 → 558 → 639p → **639zb**
- `simhub_head`: 139 → 416 → 579b → **591**
- `SimLink.tick`: 350 → **639zzzzw_host_demo**
- `simple_hidden`: 130 → **639c**
- `simtask_busy`: 141 → 416 → **579b**
- `simtask_local`: 147 → 416 → **579b**
- `simvals_take`: 285 → 552 → 555 → 557 → 599c → 639y → 639z → 639zb → **639zzzzzt**
- `simwait_reason`: 639y → **639zzzzw_host_demo**
- `simwait_texts`: 639y → **639zzzzw_host_demo**
- `siren_alarm`: 250 → 396 → 599c → **639zzzzzg**
- `sound_play`: 250 → **639zzb**
- `soundev_state`: 250 → **554**
- `SoundEvents.feed`: 250 → 639zzzzk_blinki_z_sprache → **639zzzzk_claude_sprache**
- `source_label`: 200 → 591 → **639zzzzzze**
- `species_update`: 180 → **552**
- `storage_apply`: 420 → **639zzzzzzzu**
- `stv_plan`: 552 → **639u**
- `stv_state`: 552 → **553**
- `stv_tick`: 552 → **553**
- `sx_push_jpg`: 578 → 579a → **639zy**
- `sx_routes`: 578 → 579a → 635d → 639zzzzp → 639zzzzz_akku_luecken → 639zzzzz_schlaf_wecken → 639zzzzzzd → 639zzzzzzf → **639zzzzzzx**
- `tailscale_https`: 050 → **556**
- `tailscale_https_url`: 050 → **556**
- `TamperGuard.feed`: 060 → 639zzt → **639zzz**
- `tausch_delete`: 639zzc → 639zzzzv_vorlesen → **639zzzzzzzt_dateimanager**
- `tausch_guest_html`: 639zzc → 639zzd → 639zzw → 639zzx → **639zzzzzzzzzzzzzmc**
- `tausch_guest_list`: 639zzc → **639zzd**
- `tausch_list`: 639zzc → 639zzd → 639zzzn → 639zzzzk_claude_werkzeuge → **639zzzzzzzt_dateimanager**
- `tausch_mkdir`: 639zzc → 639zzzzk_claude_werkzeuge → **639zzzzzzzt_dateimanager**
- `tausch_page_html`: 639zzc → 639zzd → 639zzzzo → 639zzzzv_vorlesen → **639zzzzzzzt_dateimanager**
- `tausch_rmdir`: 639zzc → 639zzzzk_claude_werkzeuge → **639zzzzzzzt_dateimanager**
- `tausch_up_finish`: 639zzc → **639zzw**
- `tausch_up_start`: 639zzc → **639zzw**
- `tausch_usage`: 639zzc → **639zzzzzzzt_dateimanager**
- `teach_edit`: 076 → **639zzzzm**
- `teach_list`: 076 → **639zzzzm**
- `ThermalCam.overlay`: 230 → **639zzzw**
- `ThermalCam.sim_geom`: 230 → **639zzzzzzd**
- `ThermalCam.wanted`: 230 → 557 → 639zw → 639zzi → **639zzzw**
- `Timelapse._shoot`: 220 → **639zzzz**
- `Timelapse.update`: 220 → 639zzzv → **639zzzz**
- `timeline_build`: 425 → 559 → **639zw**
- `tkv`: 581 → **639zv**
- `tl_status_text`: 560 → **639zzzzzx**
- `tr`: 560 → **639c**
- `tr_err`: 560 → **639zx**
- `tts_engine`: 250 → **639zzb**
- `tts_make`: 250 → **639zzb**
- `tunnel_start`: 180 → **639zzzzzzzu**
- `tv_data`: 150 → **639u**
- `update_install`: 390 → **639u**
- `update_wait_reason`: 390 → **639zzzzzzzt_pi_claude**
- `ups_x12_own_block`: 100 → **639zzzzz_akku_luecken** (Ersatz)
- `user_perms`: 040 → **639zzc**
- `users_push_dispatch`: 041 → 639zzc → **639zzzzp**
- `users_push_wants`: 041 → **639zzzzp**
- `vh_api`: 639zzzzzzzzv → **639zzzzzzzzw**
- `vh_check`: 639zzzzzzzzv → **639zzzzzzzzw**
- `vh_due`: 639zzzzzzzzv → **639zzzzzzzzw**
- `vh_state`: 639zzzzzzzzv → **639zzzzzzzzw**
- `walktest_draw`: 415 → 639zzp → 639zzz → **639zzzzm**
- `WeatherAnalyzer.wind`: 190 → **639zy**
- `web_disarms`: 135 → 639zzz → **639zzzt**
- `web_schema`: 540 → 639c → **639zzzzzzzzz**
- `web_texts`: 030 → **639c**
- `web_ui_update`: 040 → **639zb**
- `WebStream._serve`: 550 → **639zzzzw_host_demo**
- `weit_ki_frame`: 639zw → **639zzp**
- `wifi_connect`: 110 → **639zzzzy**
- `wifi_status`: 110 → **639zzzzy**
- `wk_ai`: 639zw → **639zz**

## Listen zum Eintragen (statt Hüllen)

Phase 2: ein späterer Teil hängt sich nicht mehr mit einer Hülle ein, sondern trägt eine eigene Funktion in eine Liste ein (`ROUTE_HOOKS.append(fn)`, `PAGE_FILTERS.append(fn)`, `CFG_MIGRATIONS.append(fn)`, `TEXT_CHOICE_HOOKS.append(fn)`, `TEXT_CHOICE_FILTERS.append(fn)`, `ROLE_HOOKS.append(fn)`). Das Programm ruft die Einträge in dieser Reihenfolge auf (= Bau-Reihenfolge der Teile; Teile im Literal `…_PY` tragen sich ein, wenn `zd_exec` sie an ihrer Stelle ausführt). Ausnahmen `TEXT_CHOICE_HOOKS` und `ROLE_HOOKS`: der zuletzt eingetragene fragt zuerst, die erste Antwort ausser None (bei `ROLE_HOOKS` ausser `ROLE_NEXT`) gilt (wie früher die äusserste Hülle).

- `ALARM_NOTE_HOOKS` (410, 1 Einträge): 639zzzzzzzzzzzzzzw `_wr_note`
- `ANIMAL_HOOKS` (639zz, 1 Einträge): 639zzzzzzzzzzs_flipper `_flp_animal`
- `ARM_PAUSE_HOOKS` (130, 1 Einträge): 639zzzzzzzzzzzzzzf `fm_active`
- `CC_SYSTEM_HOOKS` (639zzzzk_claude_chat, 2 Einträge): 639zzzzk_claude_zzzzzzzzz_wissen `_cck_sys_hook` → 639zzzzk_claude_zzzzzzzzzz_nachschlagen `_ckn_sys_hook`
- `CC_TK_MORE_HOOKS` (639zzzzk_claude_chat, 2 Einträge): 639zzzzk_claude_zzzzzzzzz_wissen `(lambda: '🌐 ' + tr('Open claude.ai'), lambda: __import__('webbrowser').open(CCK_URL))` → 639zzzzzzzzzzzzzq `(lambda: '📄 ' + tr('Scan a sheet'), lambda: bs_tk_open())`
- `CC_TOOL_HOOKS` (639zzzzk_claude_werkzeuge, 2 Einträge): 639zzzzk_claude_zzzzzzzzzz_nachschlagen `CKN_HOOK` → 639zzzzzzzzzzzzzq `BS_HOOK`
- `CC_VIEW_HOOKS` (639zzzzk_claude_werkzeuge, 2 Einträge): 639zzzzk_claude_zzzzzzzzz_wissen `_cck_view_hook` → 639zzzzk_claude_zzzzzzzzzz_nachschlagen `_ckn_view_hook`
- `CFG_MIGRATIONS` (040, 17 Einträge): 042 `_um_042` → 579a `_um_579a` → 599c `_um_599c` → 620 `_um_620_v2only` → 639q `_um_639q` → 639r `_um_639r` → 639zh `_um_639zh` → 639zzb `_um_639zzb` → 639zzzi_favoriten `_um_639zzzi` → 639zzzz `_um_639zzzz` → 639zzzzc `bild_key_migrate` → 639zzzzu `_um_639zzzzu` → 639zzzzzzzzl `_um_639zzzzzzzzl` → 639zzzzzzzzzzv `_um_639zzzzzzzzzzv` → 639zzzzzzzzzzzp `_um_639zzzzzzzzzzzp` → 639zzzzzzzzzzzzzh `_um_sim_linien` → 639zzzzzzzzzzzzzn `_um_ipcam_wipe`
- `CV_READ_HOOKS` (200, 1 Einträge): 639zzzzzzzzzzzzzq `bs_service`
- `ERK_FRAME_HOOKS` (415, 1 Einträge): 639zzzzzzzzzzzzzzf `_fm_frame`
- `KOPF_BLOCK_HOOKS` (162, 1 Einträge): 639zzzzzzzzzzzzzzf `fm_active`
- `KOPF_CLAIM_HOOKS` (162, 1 Einträge): 639zzzzzzzzzzzzzzf `lambda: 'follow' if FM['on'] else ''`
- `KOPF_GEN_HOOKS` (639t, 1 Einträge): 639zzzzzzzzzzzzzy `_ap_kopf_row`
- `LOG_TEXT_HOOKS` (390, 1 Einträge): 639zzzzzzzzzzzzzzp `prt_text`
- `LUPE_SVC_HOOKS` (639zzzl, 1 Einträge): 639zzzzzzzzzzzzzq `bs_service`
- `MOVER_HAND_HOOKS` (070, 1 Einträge): 639zzzzzzzzzzzzzzf `lambda who: fm_pause(who)`
- `PADPI_API_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxu `_kxp_api`
- `PADPI_BT_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxu `_kxp_bt`
- `PADPI_CLOSE_HOOKS` (639zzzzzzzzx, 3 Einträge): 639zzzzzzzzxp `_ps5pad_close` → 639zzzzzzzzxr `_simplay_close` → 639zzzzzzzzxu `_kxp_close`
- `PADPI_DEV_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxu `kxp_is_pad`
- `PADPI_EVENT_HOOKS` (639zzzzzzzzx, 4 Einträge): 639zzzzzzzzxp `_ps5pad_event` → 639zzzzzzzzxq `_ps5src_pad_event` → 639zzzzzzzzxr `_simplay_event` → 639zzzzzzzzxu `_kxp_event`
- `PADPI_LED_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxp `_ps5pad_led`
- `PADPI_OPEN_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxu `_kxp_open`
- `PADPI_RAW_HOOKS` (639zzzzzzzzx, 1 Einträge): 639zzzzzzzzxu `_kxp_raw`
- `PADPI_STATE_HOOKS` (639zzzzzzzzx, 3 Einträge): 639zzzzzzzzxp `_ps5pad_state` → 639zzzzzzzzxq `_ps5src_state` → 639zzzzzzzzxu `_kxp_state`
- `PADPI_TICK_HOOKS` (639zzzzzzzzx, 4 Einträge): 639zzzzzzzzxp `_ps5pad_tick` → 639zzzzzzzzxq `_ps5src_pad_tick` → 639zzzzzzzzxr `_simplay_tick` → 639zzzzzzzzxu `_kxp_tick`
- `PADPI_TK_HOOKS` (639zzzzzzzzx, 2 Einträge): 639zzzzzzzzxq `_ps5src_tk_rows` → 639zzzzzzzzxu `_kxp_tk_rows`
- `PADPI_WAIT_HOOKS` (639zzzzzzzzx, 3 Einträge): 639zzzzzzzzxp `_ps5pad_wait` → 639zzzzzzzzxr `_simplay_wait` → 639zzzzzzzzxu `_kxp_wait`
- `PAGE_FILTERS` (510, 70 Einträge): 510 `_pf_puls` → 578 `_pf_sx` → 584 `_pf_fbx` → 587 `_pf_qr` → 639o `_pf_mwb` → 639q `_pf_639q` → 639s `_pf_devz` → 639sb `_pf_anzeige` → 639t `_pf_kopf` → 639tb `_pf_kopf_scroll` → 639u `_pf_fx` → 639wl `_pf_lk` → 639wm `_pf_km` → 639zb `_pf_639zb` → 639zze `_pf_639zze` → 639zzk `_pf_pin` → 639zzl `_pf_639zzl` → 639zzp `_pf_qrk` → 639zzq `_pf_639zzq` → 639zzs `_pf_erststart` → 639zzsa `_pf_news` → 639zzz `_pf_morse` → 639zzzc `_pf_639zzzc` → 639zzze `_pf_639zzze` → 639zzzg `_pf_639zzzg` → 639zzzi_favoriten `_pf_639zzzi` → 639zzzzd `_pf_radio` → 639zzzze `_pf_639zzzze` → 639zzzzf `_pf_639zzzzf` → 639zzzzk_blinki_web `_pf_blinki` → 639zzzzk_blinki_zzz_steuern `_pf_steuern` → 639zzzzk_claude_chat `_pf_cc` → 639zzzzk_claude_zz_gesicht `_pf_ccg` → 639zzzzk_claude_zz_kosten `_pf_ck` → 639zzzzk_claude_zzz_fuehrer `_pf_fue` → 639zzzzk_claude_zzzzz_zeigen `_pf_ccz` → 639zzzzk_claude_zzzzzz_roboter `_pf_ccr` → 639zzzzk_claude_zzzzzzz_rucksack `_pf_ccb` → 639zzzzk_claude_zzzzzzzzz_wissen `_pf_cck` → 639zzzzr `_pf_rk` → 639zzzzv_vorlesen `_pf_vl` → 639zzzzw_host_demo `_pf_host_party` → 639zzzzw_hp_selbst `_pf_hs` → 639zzzzx `_pf_uf` → 639zzzzzzh `_pf_639zzzzzzh` → 639zzzzzzi `_pf_639zzzzzzi` → 639zzzzzzj `_pf_639zzzzzzj` → 639zzzzzzzzxt `_pf_knw` → 639zzzzzzzzz `_pf_mz` → 639zzzzzzzzzzr `_pf_rest` → 639zzzzzzzzzzw `_pf_wx` → 639zzzzzzzzzzy `_pf_pak` → 639zzzzzzzzzzz `_pf_rz` → 639zzzzzzzzzzzzzm `_pf_639zzzzzzzzzzzzzm` → 639zzzzzzzzzzzzzmc `_pf_639zzzzzzzzzzzzzmc` → 639zzzzzzzzzzzzzq `_pf_blatt` → 639zzzzzzzzzzzzzu `_pf_mo` → 639zzzzzzzzzzzzzv `_pf_stil` → 639zzzzzzzzzzzzzva `_pf_ui` → 639zzzzzzzzzzzzzvb `_pf_ku` → 639zzzzzzzzzzzzzvd `_pf_kbm` → 639zzzzzzzzzzzzzw `_pf_ledpunkte` → 639zzzzzzzzzzzzzzf `_pf_fm` → 639zzzzzzzzzzzzzzs `_pf_ss` → 639zzzzzzzzzzzzzzw `_pf_wr` → 639zzzzzzzzzzzzzzx_nachtstart `_pf_ns` → 639zzzzzzzzzzzzzzx_verbindung `_pf_cn` → 639zzzzzzzzzzzzzzy `_pf_ar` → 639zzzzzzzzzzzzzzyb `_pf_sg` → 639zzzzzzzzzzzzzzyc `_pf_ls`
- `PS5PAD_ON_HOOKS` (639zzzzzzzzxp, 1 Einträge): 639zzzzzzzzxq `_ps5src_pi_on`
- `ROLE_HOOKS` (040, 29 Einträge): 639sb `_ra_anzeige` → 639zzzzk_blinki_web `_ra_639zzzzk_blinki_web` → 639zzzzk_blinki_y_mehr `_ra_639zzzzk_blinki_y_mehr` → 639zzzzk_claude_chat `_ra_639zzzzk_claude_chat` → 639zzzzzzzp `_ra_639zzzzzzzp_pdf_einrichten` → 639zzzzzzzt_entwickler_kopie `_ra_639zzzzzzzt_entwickler_kopie` → 639zzzzzzzt_pi_claude `_ra_639zzzzzzzt_pi_claude` → 639zzzzzzzt_tailscale_zert `_ra_639zzzzzzzt_tailscale_zert` → 639zzzzzzzu `_ra_639zzzzzzzu_testversion` → 639zzzzzzzzv `_ra_639zzzzzzzzv_videos_holen` → 639zzzzzzzzx `_ra_639zzzzzzzzx_controller_pi` → 639zzzzzzzzxq `_ra_639zzzzzzzzxq_ps5in` → 639zzzzzzzzxr `_ra_639zzzzzzzzxr_simplay` → 639zzzzzzzzzzr `_ra_639zzzzzzzzzzr_ruhemodus` → 639zzzzzzzzzzs_flipper `_ra_639zzzzzzzzzzs_flipper` → 639zzzzzzzzzzu `_ra_639zzzzzzzzzzu_pi_system_updates` → 639zzzzzzzzzzzp `_ra_639zzzzzzzzzzzp_pakete` → 639zzzzzzzzzzzzb `_ra_639zzzzzzzzzzzzb_vnc` → 639zzzzzzzzzzzzzf `_ra_639zzzzzzzzzzzzzf` → 639zzzzzzzzzzzzzi `_ra_639zzzzzzzzzzzzzi` → 639zzzzzzzzzzzzzm `_ra_639zzzzzzzzzzzzzm` → 639zzzzzzzzzzzzzmb `_ra_639zzzzzzzzzzzzzmb` → 639zzzzzzzzzzzzzq `_ra_639zzzzzzzzzzzzzq` → 639zzzzzzzzzzzzzu `_ra_639zzzzzzzzzzzzzu` → 639zzzzzzzzzzzzzzf `_ra_639zzzzzzzzzzzzzzf` → 639zzzzzzzzzzzzzzw `_ra_639zzzzzzzzzzzzzzw` → 639zzzzzzzzzzzzzzx_nachtstart `_ra_639zzzzzzzzzzzzzzx` → 639zzzzzzzzzzzzzzx_verbindung `_ra_cn` → 639zzzzzzzzzzzzzzy `_ra_639zzzzzzzzzzzzzzy`
- `ROUTE_HOOKS` (550, 116 Einträge): 552 `smalltv_routes` → 599c `_599c_routes` → 639i `_639i_routes` → 639m `_639m_routes` → 639n `_639n_routes` → 639sb `_anzeige_routes` → 639w `_639w_routes` → 639wc `_639wc_routes` → 639wd `_639wd_routes` → 639we `_639we_routes` → 639wf `_639wf_routes` → 639wg `_639wg_routes` → 639z `_639z_routes` → 639zb `_639zb_routes` → 639zu `_639zu_routes` → 639zw `_639zw_routes` → 639zx `_639zx_routes` → 639zy `_639zy_routes` → 639zz `_639zz_routes` → 639zzb `_639zzb_routes` → 639zzc `_639zzc_routes` → 639zzd `_639zzd_routes` → 639zze `_639zze_routes` → 639zze `_639zze_routes_2` → 639zzh `_639zzh_routes` → 639zzi `_639zzi_routes` → 639zzp `_639zzp_routes` → 639zzq `_639zzq_routes` → 639zzr `_639zzr_routes` → 639zzra `_639zzra_routes` → 639zzrb `_639zzrb_routes` → 639zzt `_639zzt_routes` → 639zzw `_639zzw_routes` → 639zzx `_639zzx_routes` → 639zzz `_639zzz_routes` → 639zzzf `_639zzzf_routes` → 639zzzh_homepage `_639zzzh_homepage_routes` → 639zzzi_favoriten `_639zzzi_favoriten_routes` → 639zzzl `_639zzzl_routes` → 639zzzn `_639zzzn_routes` → 639zzzo `_639zzzo_routes` → 639zzzt `_639zzzt_routes` → 639zzzw `_639zzzw_routes` → 639zzzz `_639zzzz_routes` → 639zzzzd `_639zzzzd_routes` → 639zzzze `_639zzzze_routes` → 639zzzzf `_639zzzzf_routes` → 639zzzzk_blinki_web `_639zzzzk_blinki_web_routes` → 639zzzzk_blinki_y_mehr `_639zzzzk_blinki_y_mehr_routes` → 639zzzzk_blinki_z_sprache `_639zzzzk_blinki_z_sprache_routes` → 639zzzzk_blinki_zz_plaudern `_639zzzzk_blinki_zz_plaudern_routes` → 639zzzzk_blinki_zzz_steuern `_639zzzzk_blinki_zzz_steuern_routes` → 639zzzzk_claude_chat `_639zzzzk_claude_chat_routes` → 639zzzzk_claude_sprache `_639zzzzk_claude_sprache_routes` → 639zzzzk_claude_werkzeuge `_639zzzzk_claude_werkzeuge_routes` → 639zzzzk_claude_x_vorschau `_639zzzzk_claude_x_vorschau_routes` → 639zzzzk_claude_zz_kosten `_639zzzzk_claude_zz_kosten_routes` → 639zzzzk_claude_zzz_fuehrer `_639zzzzk_claude_zzz_fuehrer_routes` → 639zzzzk_claude_zzz_steuern `_639zzzzk_claude_zzz_steuern_routes` → 639zzzzk_claude_zzzzz_zeigen `_639zzzzk_claude_zzzzz_zeigen_routes` → 639zzzzk_claude_zzzzzzz_profile `_639zzzzk_claude_zzzzzzz_profile_routes` → 639zzzzk_claude_zzzzzzz_rucksack `_639zzzzk_claude_zzzzzzz_rucksack_routes` → 639zzzzk_claude_zzzzzzzz_boxmikro `_639zzzzk_claude_zzzzzzzz_boxmikro_routes` → 639zzzzm `_639zzzzm_routes` → 639zzzzo `_639zzzzo_routes` → 639zzzzr `_639zzzzr_routes` → 639zzzzu `_639zzzzu_routes` → 639zzzzv_vorlesen `_639zzzzv_vorlesen_routes` → 639zzzzv_vorlesen_almanach `_639zzzzv_vorlesen_almanach_routes` → 639zzzzw_host_testen `_ht_routes` → 639zzzzw_hp_selbst `_639zzzzw_hp_selbst_routes` → 639zzzzzg `_639zzzzzg_routes` → 639zzzzzt `_639zzzzzt_routes` → 639zzzzzw `_639zzzzzw_routes` → 639zzzzzwt `_639zzzzzwt_routes` → 639zzzzzz `_639zzzzzz_routes` → 639zzzzzze `_639zzzzzze_routes` → 639zzzzzzg `_639zzzzzzg_routes` → 639zzzzzzj `_639zzzzzzj_routes` → 639zzzzzzw `_639zzzzzzw_routes` → 639zzzzzzzp `_639zzzzzzzp_routes` → 639zzzzzzzt_dateimanager `_639zzzzzzzt_dateimanager_routes` → 639zzzzzzzt_entwickler_kopie `_639zzzzzzzt_entwickler_kopie_routes` → 639zzzzzzzt_pi_claude `_639zzzzzzzt_pi_claude_routes` → 639zzzzzzzt_tailscale_zert `_639zzzzzzzt_tailscale_zert_routes` → 639zzzzzzzu `_639zzzzzzzu_routes` → 639zzzzzzzzv `_639zzzzzzzzv_routes` → 639zzzzzzzzx `_639zzzzzzzzx_routes` → 639zzzzzzzzxq `_639zzzzzzzzxq_routes` → 639zzzzzzzzxr `_639zzzzzzzzxr_routes` → 639zzzzzzzzxt `_knw_routes` → 639zzzzzzzzz `_639zzzzzzzzz_routes` → 639zzzzzzzzzzr `_639zzzzzzzzzzr_routes` → 639zzzzzzzzzzs_flipper `_639zzzzzzzzzzs_routes` → 639zzzzzzzzzzu `_639zzzzzzzzzzu_routes` → 639zzzzzzzzzzw `_639zzzzzzzzzzw_routes` → 639zzzzzzzzzzy `_639zzzzzzzzzzy_routes` → 639zzzzzzzzzzzp `_639zzzzzzzzzzzp_routes` → 639zzzzzzzzzzzzb `_639zzzzzzzzzzzzb_routes` → 639zzzzzzzzzzzzzc `_639zzzzzzzzzzzzzc_routes` → 639zzzzzzzzzzzzze `_639zzzzzzzzzzzzze_routes` → 639zzzzzzzzzzzzzf `_639zzzzzzzzzzzzzf_routes` → 639zzzzzzzzzzzzzi `_639zzzzzzzzzzzzzi_routes` → 639zzzzzzzzzzzzzm `_639zzzzzzzzzzzzzm_routes` → 639zzzzzzzzzzzzzmb `_639zzzzzzzzzzzzzmb_routes` → 639zzzzzzzzzzzzzq `_639zzzzzzzzzzzzzq_routes` → 639zzzzzzzzzzzzzu `_639zzzzzzzzzzzzzu_routes` → 639zzzzzzzzzzzzzx `_639zzzzzzzzzzzzzx_routes` → 639zzzzzzzzzzzzzzf `_639zzzzzzzzzzzzzzf_routes` → 639zzzzzzzzzzzzzzs `_ss_routes` → 639zzzzzzzzzzzzzzw `_639zzzzzzzzzzzzzzw_routes` → 639zzzzzzzzzzzzzzx_letzte_nacht `_ln_routes` → 639zzzzzzzzzzzzzzx_nachtstart `_639zzzzzzzzzzzzzzx_routes` → 639zzzzzzzzzzzzzzx_verbindung `_cn_routes` → 639zzzzzzzzzzzzzzy `_639zzzzzzzzzzzzzzy_routes` → 639zzzzzzzzzzzzzzyc `_ls_routes`
- `SIM_REPLY_HOOKS` (290, 1 Einträge): 639zzzzzzzzxp `ps5pad_take`
- `TEXT_CHOICE_FILTERS` (030, 2 Einträge): 639zzzzu `_tcf_639zzzzu` → 639zzzzzzzzl `_tcf_639zzzzzzzzl`
- `TEXT_CHOICE_HOOKS` (030, 20 Einträge): 578 `_tcp_578` → 579a `_tcp_579a` → 583 `_tcp_583` → 588 `_tcp_588` → 599c `_tcp_599c` → 639q `_tcp_639q` → 639zc `_tcp_639zc` → 639zz `_tcp_639zz` → 639zzb `_tcp_639zzb` → 639zzp `_tcp_639zzp` → 639zzzz `_tcp_639zzzz` → 639zzzzu `_tcp_639zzzzu` → 639zzzzz_akku_luecken `_tcp_639zzzzz_akl` → 639zzzzz_schlaf_wecken `_tcp_639zzzzz_slp` → 639zzzzzx `_tcp_639zzzzzx` → 639zzzzzzzl `_tcp_639zzzzzzzl` → 639zzzzzzzzzzt `_tcp_639zzzzzzzzzzt` → 639zzzzzzzzzzv `_tcp_639zzzzzzzzzzv` → 639zzzzzzzzzzzzzf `_tcp_639zzzzzzzzzzzzzf` → 639zzzzzzzzzzzzzzf `_tcp_639zzzzzzzzzzzzzzf`
- `THEME_HOOKS` (570, 1 Einträge): 639zzzzzzzzzzzzzy `_ap_theme`
- `TK_ENUM_HOOKS` (570, 1 Einträge): 639zzzzzzzzzzzzzy `_lpk_tk_enum`
- `TK_STYLE_HOOKS` (570, 2 Einträge): 639zzzzzzzzxu `_kxp_style` → 639zzzzzzzzzzzzzy `_ap_style`

## quelle/ – 483 Teile

Reihenfolge = Reihenfolge in der gebauten Datei. «nutzt» = Funktionen / Klassen aus anderen Teilen (ohne die überall gebrauchten), «genutzt von» = so viele andere Teile rufen etwas aus diesem Teil auf. «überschreibt» = Namen, die ein früherer Teil schon definiert (in Klammern der direkte Vorgänger), «wird überschrieben von» = spätere Teile mit demselben Namen (ganze Kette oben unter «Ketten»), «ergänzt» = neue Methoden einer Klasse aus einem anderen Teil (`App._x = …`), «startet beim Laden» = Threads / atexit auf oberster Ebene. «Themen (CI)» = welche Tests eine Änderung hier auslöst (`werkzeuge/ci_auswahl.py`), «Tests» = Tests, die den Teil nennen (Datei, `ci_tests.txt`, Selbsttest).

Überall gebraucht (mehr als 25 Teile): `App`, `cur_lang`, `hx_register`, `is_armed`, `log_event`, `log_quiet`, `norm_lang`, `render_page`, `role_allows`, `save_settings`, `sim_control`, `tk`, `tr`, `tr_err`, `trf`, `zd_exec`

### `000_kopf_aenderungen.py` · 2166 Zeilen
Kopf: Beschreibung und die Liste aller Änderungen (neueste oben).
- Einstieg (Kopf): Änderungsliste (neueste oben) – neue Zeile nur über `bauen.py --neue-version "…"`
- Entscheide (Kopf): Name MoveEye ab 2.96.0, interne Namen bleiben (CLAUDE.md); jede Änderung = neue Version (drei Spuren, 03.11.2026)
- Themen (CI): programm
- Tests: `werkzeuge/claude_nachschlagen_test.py`, `werkzeuge/neu_in_test.py`, `werkzeuge/ueber_moveeye_test.py`

### `010_grundlagen.py` · 218 Zeilen
Importe, Version (APP_VERSION), Ordner für Einstellungen.
- Einstieg (Kopf): APP_VERSION, set_data_dir(), data_ro_check(), prepare_settings_file(), _on_sigterm(), SELFTEST_MODE
- Entscheide (Kopf): Dateiname webcam_bewegung_X_Y_Z.py bleibt (Update-Muster der Geräte); Einstellungen in ~/.config/motionwatch/ bleiben erhalten
- Funktionen: `_on_sigterm`, `_term_exit0`, `default_data_dir`, `_data_dir_probe`, `_data_dir_keep`, `set_data_dir`, `data_ro_check`, `_selftest_args`, `_settings_saved_time`, `find_old_settings`, `prepare_settings_file`
- wird überschrieben von: `prepare_settings_file` → 639zzzzzzzu
- startet beim Laden: atexit `_term_exit0`
- genutzt von: 4 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/release_skript_test.py`, `werkzeuge/selbsttest_ordner_test.py`, `werkzeuge/sigterm_test.py`, `werkzeuge/sim_manifest_test.py`, `werkzeuge/start_sicher_test.py`, `werkzeuge/testversion_test.py`, `werkzeuge/versionen_spuren_test.py`, `werkzeuge/vorlauf_test.py`

### `012_zusatzdaten.py` · 241 Zeilen
Zusatzdaten laden (moveeye_daten_X_Y_Z.zip neben dem Programm: grosse Web-Seiten, Bilder, Übersetzungen, ältere Änderungen).
- Einstieg (Kopf): _zd() (Literal aus der ZIP), zd_exec() (Programmtext …_PY), _zd_fn() (Selbsttests), zd_source(), ZD_SHA256
- Entscheide (Kopf): Zusatzdatei (Besitzer 31.10.2026): grosse Literale in moveeye_daten_X_Y_Z.zip, die Signatur der Hauptdatei bürgt über ZD_SHA256; ohne ZIP läuft der Kern
- Funktionen: `_zd_read`, `_zd_open`, `_zd`, `zd_exec`, `_zd_fn`, `_zd_hx`, `_zd_hx_en`, `_zd_hxk`, `zd_source`
- Klassen: `_ZDDict` (1 Methoden)
- genutzt von: 127 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/markier_karte_test.py`

### `020_einstellungen.py` · 584 Zeilen
CFG: alle Einstellungen mit Standardwerten.
- Einstieg (Kopf): CFG, STATE, DEFAULTS, push_alert(), log_event(), ALERTS
- Entscheide (Kopf): Relais ab Werk aus (Besitzer 01.11.2026, GPIO 22)
- Funktionen: `wp_text`, `wp_add`, `default_relays`, `quick_rec`, `quick_photo`, `patrol_status_text`, `quick_patrol`, `manual_active`, `move_camera`, `stick_camera`, `push_alert`, `log_important`, `log_event`, `quiet_text`, `log_quiet`
- Einstellungen: `detection_on`, `highlight_red`, `show_tracks`, `show_mask`, `show_hud`, `sensitivity`, `min_area`, `shadow_filter`, `shadow_ratio_max`, `shadow_ratio_min`, `walk_frames`, `walk_min_speed`, `walk_max_speed`, `speed_consistency`, `person_sticky`, `car_filter`, `car_aspect`, `car_speed`, `car_area_frac`, `rain_auto`, `rain_mode`, `rain_threshold`, `wind_auto`, `wind_threshold`, `wind_boost_max`, `ai_enabled`, `ai_require`, `ai_conf`, `ai_every`, `night_strict`, `size_check`, `ai_zoom`, `ai_model`, `ai_own_url`, `show_objects`, `object_conf`, `loop_on`, `loop_hours`, `loop_fps`, `ext_on`, `ext_token`, `rtsp_on`, `rtsp_port`, `storage_path`, `record`, `record_dir`, `record_tail`, `record_max_gb`, `snapshot_on_person`, `rec_marks`, `lowlight_auto`, `lowlight_threshold`, `lowlight_gap`, `lowlight_hold`, `lowlight_view`, `notify_url`, `notify_cooldown`, `proc_width`, `auto_tune`, `calib_seconds` … (+428)
- wird überschrieben von: `log_event` → 163a; `push_alert` → 163a, 639zzzzv_vorlesen, 639zzzzzg
- nutzt: 072_servo_planer (servo_blocked, servo_driver_note, servo_pos, srv_axis_limits); 120_eigenes_wlan_uhr_ort (gps_tag_jpg); 135_schutz (protect_on_alert); 141_makeover_uebungen (drill_note); 142_makeover_statistik_demo (rover_on_alarm); 390_protokoll_bedienermodus (log_rotate); 639zzzo_apple_home (homekit_on_alert)
- genutzt von: 269 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/stille_fehler_test.py` · Selbsttest `log_lock_selftest` (395), `log_quiet_selftest` (395)

### `030_zonen_anwesenheit_zeitplaene.py` · 1132 Zeilen
Zonen, Anwesenheit, Text-Einstellungen, Zeitpläne.
- Einstieg (Kopf): ZoneWatch, Scheduler, PresenceMonitor, TEXTS, text_choice_pairs(), TEXT_CHOICE_HOOKS (spätere Teile hängen fn(key) -> Paare oder None an), TEXT_CHOICE_FILTERS (fn(key, pairs) -> pairs), set_text(), web_texts()
- Entscheide (Kopf): Phase 2 «Erweitern über Listen statt Hüllen-Ketten»: Auswahl-Paare der Text-Einstellungen über TEXT_CHOICE_HOOKS / TEXT_CHOICE_FILTERS (Besitzer, Phase 2, Paket P8d)
- Funktionen: `_num`, `_clean_zone`, `_cam_deg`, `sleep_to_ang`, `sleep_project`, `fixed_zones`, `anchored_zones`, `zone_here`, `sleep_zones`, `fixed_migrate`, `sleep_update`, `sleep_polys`, `_side`, `zone_event`, `apply_privacy`, `point_in_poly`, `zone_allows`, `zone_box_ok`, `zones_set`, `presence_home`, `_ping`, `text_choice_pairs`, `_text_choice_pairs_030`, `_http_ok`, `_i2c_active`, `i2c_conflicts`, `text_value`, `set_text`, `web_texts`, `_clean_time`, `_day_ok`, `_clean_schedule`, `_mins`, `sun_times`, `_parse_skip`, `_is_skipped`, `_window_start`, `schedule_window_contains`, `presence_ok`, `schedule_active`, `days_text`, `_sched_forced`, `sched_manual_restore`, `_sched_manual_note`, `schedule_tick`, `sched_user_changed`, `schedule_add`, `schedule_save`, `schedule_remove`
- Klassen: `ZoneWatch` (2 Methoden), `PresenceMonitor` (3 Methoden), `Scheduler` (2 Methoden)
- Einstellungen: `notify_type`, `notify_url`, `telegram_token`, `pushover_user`, `msg_keyword_prefix`, `email_to`, `email_host`, `email_port`, `email_user`, `email_password`, `email_events`, `pushover_token`, `deter_person_act`, `deter_person_sound`, `deter_big_act`, `deter_big_sound`, `deter_small_act`, `deter_small_sound`, `deter_warm_act`, `deter_warm_sound`, `sms_numbers`, `sms_mode`, `sms_port`, `sms_hilink`, `mqtt_host`, `mqtt_port`, `mqtt_user`, `mqtt_password`, `mqtt_prefix`, `rec_marks`, `weekrep_day`, `backup_type`, `patrol_mode`, `backup_url`, `backup_user`, `backup_password`, `backup_folder`, `telegram_chat`, `public_url`, `thermal_source`, `thermal_map`, `device_name`, `msg_person_title`, `msg_person_text`, `msg_prealarm_title`, `msg_prealarm_text`, `msg_warm_title`, `msg_warm_text`, `msg_noise_title`, `msg_noise_text`, `audio_in`, `audio_out`, `siren_on`, `clap_2`, `clap_3`, `clap_4`, `sneeze_reply`, `tips_level`, `use_case`, `wake_time` … (+34)
- wird überschrieben von: `_clean_schedule` → 639zz; `schedule_save` → 639zz; `set_text` → 579a, 639zz, 639zzzzz_schlaf_wecken; `web_texts` → 639c
- nutzt: 130_scharf_profile_modi (arm_by_schedule, arm_tick, night_guard_tick, use_case_set); 240_audio (audio_choice_pairs, own_sounds, sound_choice_pairs); 250_klatschen_bluetooth_ton (clap_act_pairs, sneeze_reply_pairs, sound_stop); 020_einstellungen (manual_active, push_alert); 070_hardware_servos_licht (light_out_pairs, mover_choice_pairs); 285_simwerte (sim_now, sun_times_here); 290_simulator_verbindung (cam_fov, servo_half); 050_meldungen_push (msg_defaults) · +11 Teile
- genutzt von: 61 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/textpaare_gleich_test.py`

### `040_speichern_passwort.py` · 723 Zeilen
Einstellungen speichern, Web-Passwort.
- Einstieg (Kopf): load_settings(), save_settings(), apply_settings(), _settings_migrations(), CFG_MIGRATIONS (spätere Teile hängen fn(cfg_in) an), role_allows(), ROLE_HOOKS (spätere Teile hängen fn(role, path, method, d, perms) -> True / False oder ROLE_NEXT an), USER_SETTINGS_DENY, AUDIT_SECRET_KEYS / AUDIT_SECRET_RE (4.97.0, Protokoll 639zzzzzzzzzzx)
- Entscheide (Kopf): Phase 2 «Erweitern über Listen statt Hüllen-Ketten»: Umzüge alter Einstellungen über CFG_MIGRATIONS (Besitzer, Phase 2, Paket P8c); Rollenrechte späterer Teile über ROLE_HOOKS (Paket P8e)
- Funktionen: `pw_hash`, `pw_check`, `user_perms`, `user_get`, `users_clean`, `user_login`, `_trust_hash`, `trust_find`, `trust_add`, `_user_pw_ok`, `users_action`, `view_get_ok`, `perm_get_ok`, `role_allows`, `_role_allows_040`, `web_pw_active`, `web_pw_set`, `clean_web_ui`, `web_ui_update`, `settings_status_text`, `_read_settings_file`, `load_settings`, `settings_data`, `import_settings`, `apply_settings`, `relay1_migrate`, `_settings_migrations`, `_settings_migrations_run`, `save_settings_now`, `save_settings`, `save_settings_flush`
- wird überschrieben von: `load_settings` → 557, 639zb, 639zzzzzzzu; `save_settings` → 639zb; `user_perms` → 639zzc; `web_ui_update` → 639zb
- nutzt: 030_zonen_anwesenheit_zeitplaene (_clean_schedule, _clean_zone); 639zzzzzzzzzzx_protokoll_wer (audit_bulk_begin, audit_bulk_end); 020_einstellungen (default_relays); 041_benutzer_zugang (users_push_forget); 076_teach_punkte (wp_clean); 131_konzept_modi (concept_migrate); 135_schutz (protect_siren_sync); 190_relais_wetter_tracker (_clean_relay) · +12 Teile
- genutzt von: 197 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/rechte_schutz_test.py`, `werkzeuge/rollen_gleich_test.py`, `werkzeuge/umzuege_gleich_test.py`

### `041_benutzer_zugang.py` · 440 Zeilen
Benutzer mit Rechten – Zeitfenster und Ablaufdatum, Handy verknüpfen (QR-Einmal-Link), Push pro Benutzer, Geräte pro Benutzer.
- Einstieg (Kopf): user_req_perms(), users_push_dispatch(), push_cat(), Route /l/<tok>
- Funktionen: `_ul_hash`, `user_active`, `user_when_text`, `user_gate`, `user_perms_list`, `user_req_perms`, `user_link_base`, `user_link_make`, `user_link_page`, `user_devices`, `user_device_remove`, `users_public`, `push_cat`, `users_push_wants`, `push_sub_wants`, `users_push_forget`, `_users_ntfy_url`, `_users_ntfy_send`, `users_push_dispatch`, `users_push_games`, `users_ui_css`, `users_routes`, `users_api`, `users_selftest`
- Routen: `/l/<tok>`
- wird überschrieben von: `users_push_dispatch` → 639zzc, 639zzzzp; `users_push_wants` → 639zzzzp
- nutzt: 040_speichern_passwort (_trust_hash, save_settings_now, trust_add, user_get …); 050_meldungen_push (_hdr, _webpush_save, webpush_all, webpush_subs); 578_sicher (sx_err, sx_page, sx_req_lang, sx_wants_html); 574_anmelden_verschluesselt (seclogin_https_port, seclogin_mode, seclogin_plain); 110_netz_wlan (local_ip, page_address); 074_servo_diagnose (_h)
- genutzt von: 15 Teilen
- Themen (CI): programm, rechte

### `042_geraete_fernzugriff.py` · 377 Zeilen
Vertrauenswürdige Geräte aufräumen (umbenennen, Doppelte zusammenfassen nach Bestätigung – ab 4.97.1 eine Vorschlags-Karte pro Benutzer + Geräteart, alte grau, mehrere Benutzer pro Gerät, Filter) und «Wer schaut zu?» (Benutzer + Gerät in der Fernzugriff-Meldung, am Pi selbst Programm oder Mensch).
- Einstieg (Kopf): trust_api() (Route /api/trusted in 550; merge / nomerge mit «ids» ab 4.97.1), trust_suggestions(), remote_seen_req() (before_request in 550), remote_who_label() (RemoteMonitor in 090), _um_042 (CFG_MIGRATIONS)
- Entscheide (Kopf): Besitzer 15.12.2026 08:07 (Codewort): Meldung «👁 Don · Dons iPhone schaut zu»; am Pi: Programme keine Meldung (nur Eintrag in der Liste), ein Mensch höchstens 1 pro Stunde; Doppelte nur als Vorschlag, jedes Zusammenfassen bestätigt der Besitzer, nichts automatisch löschen; alt = über 30 Tage nicht benutzt (grau); mehrere Benutzer pro Gerät sichtbar; Filter nach Benutzer oder Gerät; 4.97.1 (Besitzer 15.12.2026, Codewort 17:39–17:40): Vorschläge «Dasselbe Gerät?» pro Benutzer + Geräteart EINE Karte («5 × Mac · Safari (Don) – alle zusammenfassen?»), Geräte mit Häkchen (alle vorgewählt, abwählbar, «zuletzt gebraucht»), «Nein, verschiedene Geräte» merkt sich jedes Paar der Karte; Fenster nur Anzeige
- Funktionen: `trust_dev`, `trust_dev_name`, `trust_label_clean`, `_trust_by_id`, `trust_entry_by_h`, `trust_is_old`, `trust_groups`, `_trust_nomerge_map`, `trust_suggestions`, `trust_merge_many`, `trust_rename`, `trust_merge`, `trust_split`, `trust_nomerge`, `trust_nomerge_many`, `trust_remove_id`, `trust_api`, `remote_who_label`, `_remote_local_file`, `_remote_local_push_t`, `_remote_local_push_save`, `remote_local_seen`, `remote_seen_req`, `_um_042`
- trägt ein: `CFG_MIGRATIONS` ← `_um_042`
- nutzt: 040_speichern_passwort (save_settings_now, web_pw_active); 090_system_fern_sichtungen (remote_touch)
- genutzt von: 4 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/fernzugriff_geraete_test.py`

### `050_meldungen_push.py` · 301 Zeilen
Meldungen (ntfy, Telegram, Webhook), Web-Push.
- Einstieg (Kopf): TRX, cur_lang(), norm_lang(), webpush_all()
- Funktionen: `norm_lang`, `cur_lang`, `msg_defaults`, `msg_template`, `render_msg`, `_hdr`, `_b64u`, `_b64u_dec`, `webpush_supported`, `_wp_file`, `webpush_key`, `webpush_public`, `webpush_subs`, `_webpush_save`, `webpush_add`, `webpush_remove`, `_webpush_encrypt`, `_vapid_header`, `webpush_send`, `webpush_all`, `tailscale_https`, `tailscale_https_url`
- wird überschrieben von: `cur_lang` → 639c (Ersatz); `tailscale_https` → 556; `tailscale_https_url` → 556
- nutzt: 041_benutzer_zugang (push_cat, push_sub_wants); 639zzzzb_push_live (push_live_kind, push_live_label); 090_system_fern_sichtungen (tailscale_status); 110_netz_wlan (_run)
- genutzt von: 174 Teilen
- Themen (CI): alle (Kern)

### `060_sicherung_schutz_klima.py` · 1548 Zeilen
Sicherung, Diebstahlschutz, Linse, Klima, Wetter, Postausgang, Notifier.
- Einstieg (Kopf): Notifier (person, prealarm, _dispatch, _send_main, _send_pic), push_open(), outbox_add(), outbox_loop(), Backup, TamperGuard
- Funktionen: `_dav_request`, `_shrink_video`, `backup_copy`, `temp_check`, `climate_dir`, `climate_log`, `climate_day`, `wmo_text`, `weather_dir`, `weather_fetch`, `weather_store`, `weather_day`, `weather_loop`, `moon_phase`, `day_summary`, `msg_keyword`, `email_ready`, `email_send`, `pushover_ready`, `_url_host`, `_outbox_dir`, `outbox_add`, `_outbox_rm`, `_outbox_sent`, `_outbox_done`, `_outbox_files`, `outbox_count`, `outbox_loop`, `_outbox_pic`, `push_open`, `push_pic_failed`
- Klassen: `Backup` (5 Methoden), `TamperGuard` (8 Methoden), `LensCheck` (3 Methoden), `EnvSensor` (7 Methoden), `_PushConn` (3 Methoden), `Notifier` (24 Methoden)
- wird überschrieben von: `LensCheck.feed` → 639zzz; `Notifier._dispatch` → 639zy, 639zzc … (4 Teile, zuletzt 639zzzzq); `Notifier._webpush` → 639zzc; `Notifier.alert` → 639u; `Notifier.info` → 639u; `Notifier.main_configured` → 579a; `Notifier.person` → 579a, 579b … (4 Teile, zuletzt 639zzzzzg); `Notifier.prealarm` → 579a, 579b, 639zzzzzg; `Notifier.test_all` → 579a; `TamperGuard.feed` → 639zzt, 639zzz; `email_send` → 639zy
- nutzt: 635b_push_kurz (pk_tr, push_frame_jpg, push_kind, push_long …); 285_simwerte (sim_net_down, sim_now, sim_place, sim_weather_day …); 050_meldungen_push (_hdr, webpush_all, webpush_subs); 141_makeover_uebungen (sandbox_active, sandbox_add, sandbox_lets_through); 411_nebel_daemmerung (fog_on, fog_tamper_quiet, fog_weather); 635d_ntfy_themen (ntfy_mask, ntfy_topic_url, ntfy_where); 041_benutzer_zugang (push_cat, users_push_dispatch); 066_alarm_extras (alx_ntfy_actions, alx_telegram_markup) · +18 Teile
- genutzt von: 35 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/meldungen_ankommen_test.py` · Selbsttest `outbox_once_selftest` (395)

### `065_nachrichten.py` · 141 Zeilen
Nachrichten – alle Push-Nachrichten (ntfy / Telegram / Webhook) in einer Liste, auch vom ntfy-Server.
- Einstieg (Kopf): msglog_add(), msglog_list(), msglog_img()
- Funktionen: `_msglog_dir`, `_msglog_load`, `msglog_add`, `msglog_list`, `msglog_img`, `msglog_clear`, `ntfy_server_messages`
- wird überschrieben von: `msglog_add` → 552
- nutzt: 060_sicherung_schutz_klima (_url_host)
- genutzt von: 19 Teilen
- Themen (CI): programm, push

### `066_alarm_extras.py` · 942 Zeilen
Alarm-Extras – Knöpfe in der Push-Nachricht, Akku-Prognose, Morgen-Push mit Bildstreifen, «Was war das?», doppelte Bestätigung, Ansage beim Einschalten, «Bist du's?».
- Einstieg (Kopf): alarm_gate(), alarm_ctx_note(), alx_ntfy_actions(), Route /na/<tok>/<act>
- Funktionen: `alx_base`, `alx_token`, `alx_buttons`, `alx_ntfy_actions`, `alx_telegram_markup`, `alx_use`, `alx_do`, `alx_routes`, `_alx_label_dir`, `alx_label_path`, `alarm_ctx_note`, `_alx_label_save`, `_alx_label_load`, `_alx_label_prune`, `alx_label_list`, `alx_zoom_pick`, `alx_zoom_rect`, `alx_zoom_list`, `_alx_zoom_read`, `alx_zoom_src`, `alx_zoom_jpg`, `alx_label`, `alx_web_texts`, `arm_forecast`, `arm_forecast_text`, `arm_announce_text`, `_alx_announce`, `alarm_gate`, `_alx_back_ask`, `alx_start`, `_alx_loop`, `alx_morning`, `alx_tk_zones`
- Routen: `/na/<tok>/<act> (POST)`, `/api/alarmlabel (POST)`, `/api/alarmlabel/img/<lid>`, `/api/alarmlabel/crop/<lid>/<int:i>`, `/alx/what.js`
- wird überschrieben von: `alarm_ctx_note` → 552, 639zy; `alarm_gate` → 317, 639zw, 639zy; `alx_base` → 639zzzzb; `alx_buttons` → 639zzzzp; `alx_do` → 639zzzzp; `alx_label` → 639zy; `alx_ntfy_actions` → 639zy, 639zzzzb, 639zzzzp; `alx_telegram_markup` → 639zy, 639zzzzb, 639zzzzp; `alx_token` → 639zzzzp
- nutzt: 578_sicher (sx_err, sx_off_check, sx_off_form, sx_page …); 250_klatschen_bluetooth_ton (out_selected, sound_play, sound_stop, tts_say); 100_akku (batt_est, batt_left_h, batt_until); 030_zonen_anwesenheit_zeitplaene (presence_home, zones_set); 090_system_fern_sichtungen (diary_dir, sight_load); 135_schutz (protect_cancel_escalation, protect_siren_sync); 141_makeover_uebungen (sandbox_active, sim_ready); 280_sms_sensoren_sturm_gps_solar (night_forecast, night_hold) · +10 Teile
- genutzt von: 13 Teilen
- Themen (CI): programm, push
- Tests: `werkzeuge/wasdas_zoom_test.py`

### `067_speicherkarte.py` · 319 Zeilen
Speicherkarte schonen: Schreibmenge pro Tag, Dateisystem-Fehler, Schreibschutz (Overlay).
- Einstieg (Kopf): sdcard_tick(), sdcard_health_item(), sdcard_rate()
- Funktionen: `_sd_file`, `_sd_block_of`, `_sd_find`, `_sd_read_int`, `_sd_sectors`, `cleanup_rm`, `cleanup_report`, `_sd_mounts`, `_sd_dmesg`, `_sd_boot_id`, `_sd_load`, `_sd_save`, `sdcard_tick`, `sdcard_rate`, `sdcard_state`, `sdcard_health_item`
- nutzt: 420_webzugang_aufnahmen (rec_dir)
- genutzt von: 14 Teilen
- Themen (CI): medien, programm
- Tests: Selbsttest `cleanup_stuck_selftest` (395)

### `068_pruefstand_pushes.py` · 23 Zeilen
Prüfstand – die letzten Push-Nachrichten für den 3D-Simulator (er zählt echte Pushes statt Flackern).
- Einstieg (Kopf): msglog_recent()
- Funktionen: `msglog_recent`
- nutzt: 065_nachrichten (_msglog_load)
- genutzt von: 1 Teilen
- Themen (CI): programm, push

### `070_hardware_servos_licht.py` · 493 Zeilen
Servos, PCA9685, Mover, Licht, Disco-Licht.
- Einstieg (Kopf): PCA9685, MoverControl, light_set(), lights_tick(), light_alarm()
- Entscheide (Kopf): Licht weiss / IR als Prozent (PWM) auf PCA9685 Kanal 2 / 3 (Besitzer 21.11.2026)
- Funktionen: `pca_present`, `mover_own_motion`, `mover_drive`, `_mover_num`, `_mover_pose`, `mover_sim_wake`, `mover_choice_pairs`, `disco_set`, `_disco_white`, `disco_state`, `is_dark`, `light_alarm`, `light_pct`, `lights_tick`, `light_set`, `light_out_pairs`, `thermal_gpios`
- Klassen: `PCA9685` (9 Methoden), `MoverControl` (7 Methoden)
- wird überschrieben von: `light_alarm` → 162, 396, 639zzzzzg; `light_out_pairs` → 163, 163a; `light_pct` → 639zzzzzg; `lights_tick` → 163, 639zzt … (5 Teile, zuletzt 639zzzzzzzzl)
- nutzt: 030_zonen_anwesenheit_zeitplaene (sun_times); 080_waermebild_modul (senxor_pins); 390_protokoll_bedienermodus (safe_user)
- genutzt von: 43 Teilen
- Themen (CI): alle (Kern)

### `072_servo_planer.py` · 639 Zeilen
Servo-Bewegung wie bei einem Industrieroboter: ein Bewegungsplaner (Rampen, beide Achsen gemeinsam), sichere Zustände (Not-Aus, Freigeben, Grenzen ganz unten, Störung, Unterspannung) und Watchdog.
- Einstieg (Kopf): servo_blocked(), servo_pos(), servo_pos_deg()
- Funktionen: `_srv_k`, `srv_limits_pct`, `srv_clamp`, `srv_axis_limits`, `srv_axis_step`, `srv_trap_time`, `srv_sync_scale`, `servo_pos`, `servo_pos_deg`, `servo_arrived`, `servo_blocked`, `servo_detached`, `servo_tp_home`, `servo_blocked_text`, `servo_park_target`, `servo_stop_point`, `servo_goto`, `servo_wait`, `servo_plan_tick`, `servo_speed_deg`, `servo_outputs_off`, `servo_driver_note`, `servo_driver`, `servo_estop`, `servo_release`, `servo_fault`, `_servo_push_once`, `servo_io_error`, `servo_io_ok`, `_servo_inhibit`, `servo_safety_tick`, `servo_limit_note`, `_servo_watchdog`, `servo_watchdog_start`, `servo_state`, `servo_planner_selftest`
- wird überschrieben von: `_servo_inhibit` → 639zzzzw_host_demo; `servo_release` → 555
- nutzt: 074_servo_diagnose (servo_diag_count, servo_diag_count_uv, servo_diag_fault, servo_diag_move_start); 080_waermebild_modul (Hardware, servo_gpio_fallback); 076_teach_punkte (teach_point_by_name); 162_kopf_auto (kopf_owner); 290_simulator_verbindung (servo_half); 390_protokoll_bedienermodus (toolmode_on)
- genutzt von: 43 Teilen
- Themen (CI): alle (Kern)

### `074_servo_diagnose.py` · 267 Zeilen
Servo-Selbstdiagnose wie bei einer Robotersteuerung: Fehlerspeicher, Betriebsstunden, gefahrene Grad und Bewegungen pro Achse, Wartungshinweise, Export.
- Einstieg (Kopf): servo_diag_clear_faults(), servo_diag_service_done(), servo_diag_state()
- Funktionen: `_svd_file`, `_svd_axis`, `_svd_bucket`, `_svd_blank`, `servo_diag_data`, `servo_diag_save`, `_svd_cur`, `servo_diag_count`, `servo_diag_move_start`, `servo_diag_count_uv`, `servo_diag_fault`, `servo_diag_clear_faults`, `servo_diag_service_done`, `_h`, `servo_diag_hints`, `servo_diag_state`, `servo_diag_export`, `servo_diag_selftest`
- nutzt: 072_servo_planer (_srv_k, servo_outputs_off, servo_state); 076_teach_punkte (teach_list)
- genutzt von: 20 Teilen
- Themen (CI): hardware, programm

### `076_teach_punkte.py` · 211 Zeilen
Teach-in: Positionen mit dem Joystick anfahren und mit Namen speichern («Zelt», «Eingang» …) – die Wegpunkte der Patrouille, erweitert um Name und «in der Runde». Genau anfahren, umbenennen, löschen, ordnen, als Park- / Grundstellung.
- Einstieg (Kopf): wp_name(), teach_list(), teach_goto()
- Funktionen: `wp_name`, `wp_patrol`, `_wp_make`, `wp_clean`, `teach_list`, `teach_point_by_name`, `_teach_i`, `_teach_unique`, `teach_add`, `teach_edit`, `teach_goto`, `teach_from_place`, `teach_choice_pairs`, `teach_selftest`
- wird überschrieben von: `teach_edit` → 639zzzzm; `teach_list` → 639zzzzm
- nutzt: 072_servo_planer (servo_blocked, servo_blocked_text, servo_driver_note, servo_goto …); 162_kopf_auto (kopf_items, kopf_stops); 290_simulator_verbindung (servo_half)
- genutzt von: 14 Teilen
- Themen (CI): hardware, programm

### `080_waermebild_modul.py` · 652 Zeilen
Treiber Wärmebild-Modul, Klasse Hardware.
- Einstieg (Kopf): Hardware (Servos, Licht, Wärmebild-Modul), senxor_pins()
- Entscheide (Kopf): ohne PCA9685 Servos auf GPIO 17 / 27 (Besitzer 01.11.2026)
- Funktionen: `senxor_pins`, `senxor_driver_path`, `senxor_explain`, `_senxor_data_to_frame`, `_thx_res`, `thermal_status_tr`, `thermal_tx_tick`, `servo_gpio_fallback`
- Klassen: `SenxorSource` (3 Methoden), `Hardware` (15 Methoden)
- Einstellungen: `senxor_cs`, `senxor_rst`, `senxor_drdy`
- wird überschrieben von: `Hardware._lights` → 163, 163a … (5 Teile, zuletzt 639zzzzzzzl)
- nutzt: 072_servo_planer (servo_detached, servo_fault, servo_io_error, servo_io_ok …); 070_hardware_servos_licht (PCA9685, light_pct, lights_tick, pca_present); 100_akku (ups_x12_pin_warn, ups_x12_pins); 290_simulator_verbindung (servo_half, servo_spec)
- genutzt von: 18 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/waermebild_pruefen_test.py` · Selbsttest `hardware_loop_selftest` (395)

### `090_system_fern_sichtungen.py` · 541 Zeilen
System, Fernzugriff, Sichtungen, Nachtbericht, Gast-Zugang.
- Einstieg (Kopf): tailscale_status(), diary_dir(), sight_load(), diary_ohne_zip() (/diary ohne Zusatzdatei, 550)
- Entscheide (Kopf): Tagebuch ohne Zusatzdatei: «Noch keine Einträge» statt Fehler (Besitzer 27.12.2026)
- Funktionen: `is_remote_ip`, `remote_touch`, `remote_stream`, `tailscale_status`, `diary_dir`, `_sight_file`, `sight_kind`, `sight_load`, `_sight_save`, `sight_purge`, `diary_items`, `diary_ohne_zip`, `diary_action`, `diary_thumb`, `report_window`, `report_build`, `morning_add`, `morning_wait`, `report_send`, `guest_ok`, `guest_info`, `guest_set`, `_pmic_watts`
- Klassen: `RemoteMonitor` (3 Methoden), `SightingTracker` (4 Methoden), `ReportScheduler` (2 Methoden)
- nutzt: 120_eigenes_wlan_uhr_ort (gps_now, gps_tag_jpg); 285_simwerte (sim_now, sim_to_real); 042_geraete_fernzugriff (remote_who_label); 060_sicherung_schutz_klima (Notifier); 066_alarm_extras (alx_morning); 110_netz_wlan (_run); 190_relais_wetter_tracker (tr_trigger); 370_rueckmeldung_teilen_abschreckung (brand_image) · +2 Teile
- genutzt von: 26 Teilen
- Themen (CI): alle (Kern)

### `100_akku.py` · 766 Zeilen
Akku / USV, Systemüberwachung.
- Einstieg (Kopf): UPS / Akku-Erkennung (0x2D → 0x36 → 0x42), ups_x12_pins(), BatteryMonitor.x12_source() (Netz / Akku / unklar), battery_full(), batt_left_h() / batt_until() / batt_floor() (die eine Prognose, bis zur Abschaltgrenze), batt_measured() / batt_est() (gemessen oder erst geschätzt, eine Regel für alle Anzeigen), UPS_READ_ERR / ups_err_text() (Platine antwortet nicht), ups_cell_kind(), ups_addr_shown()
- Entscheide (Kopf): Akku Geekworm X1206 1S4P (Besitzer 16.11.2026); GPIO 6 / 16 gehören der Platine, MoveEye liest nur (21.11.2026); Akku-Einstellungen: Zellen-Text je Modell, Platine antwortet nicht = eigene Meldung (12.12.2026); X1206: Stromquelle nicht lesbar = «Netz oder Akku? Unklar», sinkt der Akku dabei, gilt «auf Akku» (Warnung, Sparen, Ausschalten; Besitzer 25.12.2026); erst geschätzt = «geschätzt» statt Uhrzeit / Stunden (Besitzer 26.12.2026 «Angleichen»)
- Funktionen: `batt_floor`, `batt_left_h`, `batt_until`, `batt_measured`, `batt_est`, `batt_put`, `cell_pct`, `ups_i2c_why`, `ups_i2c_scan`, `ups_err_text`, `ups_cell_kind`, `ups_addr_shown`, `ups_read`, `ups_read_e`, `ups_x12_gpio`, `ups_read_x12`, `ups_x12_pins`, `ups_x12_chg_off`, `ups_x12_own_block`, `ups_x12_pin_warn`, `battery_full`
- Klassen: `BatteryMonitor` (10 Methoden), `SysMonitor` (7 Methoden)
- wird überschrieben von: `BatteryMonitor.ups_x12` → 639zzzzz_akku_luecken; `ups_x12_own_block` → 639zzzzz_akku_luecken (Ersatz)
- nutzt: 285_simwerte (sim_battery_tick, sim_now, sim_pi_temp, simvals_tick); 420_webzugang_aufnahmen (_dev_kind, _mount_of, mem_info, rec_dir); 141_makeover_uebungen (drill_active, drill_battery_tick); 280_sms_sensoren_sturm_gps_solar (night_hold, sim_sensor); 070_hardware_servos_licht (light_pct); 090_system_fern_sichtungen (_pmic_watts); 110_netz_wlan (_run); 130_scharf_profile_modi (mode_tick) · +4 Teile
- genutzt von: 16 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/akku_nacht_test.py`, `werkzeuge/akku_reicht_test.py`, `werkzeuge/x1206_test.py`

### `105_akku_sparen.py` · 122 Zeilen
Akku-Sparen automatisch (unter einer Schwelle weniger Bilder, die KI seltener).
- Einstieg (Kopf): batt_save_active(), batt_save_text(), batt_save_pace()
- Funktionen: `batt_save_active`, `batt_save_ai_k`, `batt_save_state`, `batt_save_text`, `_batt_save_set`, `batt_save_tick`, `batt_save_loop`, `batt_save_pace`
- wird überschrieben von: `batt_save_pace` → 639zzz
- nutzt: 020_einstellungen (manual_active)
- genutzt von: 13 Teilen
- Themen (CI): hardware, programm

### `110_netz_wlan.py` · 826 Zeilen
Netz, WLAN suchen und verbinden, QR-Codes.
- Einstieg (Kopf): page_address(), qr_svg(), wifi_backend()
- Funktionen: `_proc_wireless`, `_wifi_ifaces`, `_iw_link`, `wifi_pct`, `_run`, `_nm_split`, `wifi_backend`, `_perm_hint`, `_bars_from_pct`, `wifi_ip`, `local_ip`, `qr_matrix`, `qr_svg`, `qr_png`, `wifi_qr_text`, `setup_addresses`, `page_address`, `_nm_saved`, `_nm_scan`, `_nm_connect_now`, `_nm_save`, `_nm_forget`, `_nm_up`, `_wpa`, `_wpa_saved`, `_wpa_scan`, `_wpa_q`, `_wpa_save`, `wifi_status`, `wifi_scan`, `_valid`, `wifi_save`, `wifi_forget`, `wifi_connect`, `allow_wifi`
- Klassen: `NetMonitor` (5 Methoden)
- wird überschrieben von: `wifi_connect` → 639zzzzy; `wifi_status` → 639zzzzy
- nutzt: 120_eigenes_wlan_uhr_ort (_nm_active_names, hotspot_refresh, hotspot_set); 090_system_fern_sichtungen (tailscale_status); 140_autostart (beat); 141_makeover_uebungen (drill_active); 285_simwerte (sim_net_down); 635c_push_ohne_wlan (push_net_label)
- genutzt von: 48 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/fehler_qr_test.gd`

### `120_eigenes_wlan_uhr_ort.py` · 779 Zeilen
eigenes WLAN, Uhr vom Handy, Ort (GPS) vom Handy.
- Einstieg (Kopf): health_check(), clock_ok(), gps_now(), gps_tag_jpg()
- Entscheide (Kopf): Kurzanleitung /quick (Besitzer 15.12.2026): eingebauter Akku X1206 statt Powerbank (laden 9–18 V an der Ladebuchse), «Mehr › QR-Codes», «Mehr › Anleitung»
- Funktionen: `hotspot_password`, `_nm_active_names`, `_hotspot_clients`, `hotspot_refresh`, `hotspot_set`, `hotspot_switch_later`, `_ntp_synced`, `clock_ok`, `_set_timezone`, `_set_clock`, `gps_set`, `gps_now`, `gps_state`, `exif_gps`, `gps_tag_jpg`, `gps_iso6709`, `gps_tag_video`, `quick_guide_html`, `health_check`, `exif_read_gps`, `rec_gps`, `geo_km`, `places_file`, `places_names`, `places_save`, `place_rename`, `place_lookup`, `place_name`, `places_assign`, `sync_time_from_client`
- wird überschrieben von: `health_check` → 639u, 639zb … (6 Teile, zuletzt 639zzzzzzzzzzt); `hotspot_switch_later` → 639zzzzzzzu
- nutzt: 110_netz_wlan (_nm_split, _perm_hint, _run, page_address …); 060_sicherung_schutz_klima (Notifier, outbox_count); 072_servo_planer (servo_blocked, servo_blocked_text); 010_grundlagen (data_ro_check); 030_zonen_anwesenheit_zeitplaene (i2c_conflicts); 040_speichern_passwort (web_pw_active); 067_speicherkarte (sdcard_health_item); 080_waermebild_modul (servo_gpio_fallback) · +10 Teile
- genutzt von: 48 Teilen
- Themen (CI): alle (Kern)

### `130_scharf_profile_modi.py` · 561 Zeilen
Schutz ein / aus, Camping-Profil, einfache Einstellungen, Modi.
- Einstieg (Kopf): is_armed(), arm(), disarm(), arm_tick(), ARM
- Funktionen: `arm_paused`, `is_armed`, `arm`, `arm_level_sync`, `arm_by_schedule`, `disarm`, `demo_start_arm`, `arm_tick`, `use_case_set`, `simple_hidden`, `night_end_ts`, `night_guard_tick`, `night_guard`, `_governor`, `_ovl_handover`, `turbo_set`, `mode_power`, `_mode_keys`, `_mode_leave`, `mode_set`, `mode_tick`, `mode_state`, `turbo_state`, `camping_set`, `_camping_overlay`
- wird überschrieben von: `is_armed` → 639zzz, 639zzzt; `mode_set` → 639zzzzzzw; `mode_state` → 639zzzw, 639zzzzzzw; `mode_tick` → 639zzzw; `simple_hidden` → 639c
- nutzt: 320_spielecke (games_all_close, games_all_open, party_on); 120_eigenes_wlan_uhr_ort (health_check, hotspot_switch_later); 135_schutz (protect_cancel_escalation, protect_siren_sync); 150_zweites_wlan_tv_netzcheck (_tv_browser, tv_show); 390_protokoll_bedienermodus (toolmode_on, toolmode_set); 020_einstellungen (push_alert); 030_zonen_anwesenheit_zeitplaene (sched_user_changed); 040_speichern_passwort (save_settings_flush) · +7 Teile
- genutzt von: 64 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/nachtsicht_test.py` · Selbsttest `arm_once_selftest` (635b)

### `131_konzept_modi.py` · 60 Zeilen
Konzept – Modi und Profile zusammengeführt: alte Einstellungen sicher übernehmen.
- Einstieg (Kopf): concept_migrate()
- Funktionen: `_concept_fix_lights`, `concept_migrate`
- nutzt: 130_scharf_profile_modi (_mode_keys)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)

### `135_schutz.py` · 439 Zeilen
Schutz (Schutz-Stufe, Assistent, Diebstahlschutz, Ampel, Abwesenheit, Eskalation, PIN, Schutz testen).
- Einstieg (Kopf): protect_on_alert(), protect_level(), protect_set()
- Funktionen: `protect_level`, `protect_label`, `protect_set`, `_protect_auto`, `protect_auto_user`, `protect_siren_sync`, `protect_status`, `_protect_status`, `protect_on_alert`, `protect_cancel_escalation`, `protect_pin_set`, `protect_pin_ok`, `protect_pin_check`, `protect_disarm`, `mode_disarms`, `web_disarms`, `web_pin_guard`, `protect_test`, `_protect_test_run`
- wird überschrieben von: `mode_disarms` → 639zzzzzzw; `protect_label` → 639zzz, 639zzzt; `protect_status` → 639zzz; `web_disarms` → 639zzz, 639zzzt
- nutzt: 250_klatschen_bluetooth_ton (out_selected, siren_alarm, siren_quiet, sound_play); 130_scharf_profile_modi (arm, disarm, night_guard); 315_referenz_scan (refscan_meta, refscan_reports, refscan_start); 141_makeover_uebungen (simtask_busy, simtask_refuse); 554_sim_lautsprecher (sim_speaker, speaker_ok); 030_zonen_anwesenheit_zeitplaene (sched_user_changed); 066_alarm_extras (arm_forecast_text); 070_hardware_servos_licht (light_alarm) · +4 Teile
- genutzt von: 28 Teilen
- Themen (CI): alle (Kern)

### `137_neuigkeiten.py` · 211 Zeilen
«Neu in dieser Version» – kurze Info nach jedem Update (Webseite und Fenster).
- Einstieg (Kopf): news_state(), news_tick(), news_seen(), NEWS_NOTES (einmalige Hinweise späterer Teile), news_href(), changes_doc() (die Änderungsliste, auch für 584)
- Entscheide (Kopf): 4.97.1 (Besitzer 15.12.2026 19:04): «Neu in …» nach Updates wieder da – eine gemeinsame Funktion für die Änderungsliste; grosse Neuerungen mit Link und ✓, wieder da bis alles gesehen oder OK, für alle Geräte gemeinsam (Besitzer 23.12.2026 15:24)
- Funktionen: `_news_vt`, `changes_doc`, `news_entries`, `news_next`, `news_links_on`, `news_target`, `news_href`, `news_hint`, `news_link_item`, `news_last`, `news_points`, `_news_notes`, `_news_groups`, `news_state`, `news_tick`, `news_seen`
- Einstellungen: `news_ticks`
- genutzt von: 8 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/neu_fenster_test.py`, `werkzeuge/neu_in_test.py`

### `138_makeover_design.py` · 61 Zeilen
Makeover Design – Simulations-Streifen auf allen Seiten, einheitliche Ereignis-Symbole.
- Einstieg (Kopf): ev_icon(), makeover_head()
- Funktionen: `ev_icon`, `makeover_head`
- nutzt: 139_makeover_simzentrale (simhub_head); 639zzzzzzzzzzzzzh_sim_wahl (sim_bar_state)
- genutzt von: 4 Teilen
- Themen (CI): programm, web

### `139_makeover_simzentrale.py` · 559 Zeilen
Makeover – Simulator-Zentrale, Startseiten-Kachel, Kachel-Steuerung fürs Handy.
- Einstieg (Kopf): sim_hub(), sim_hub_do(), simhub_head()
- Funktionen: `sim_hub`, `sim_hub_do`, `simhub_head`, `kino_state`, `whatif_situ_now`, `whatif`, `sim_twin`, `sim_twin_info`
- wird überschrieben von: `sim_hub` → 416, 579b, 591; `sim_hub_do` → 416, 591; `simhub_head` → 416, 579b, 591
- nutzt: 430_pdf_bericht (_read_sidecar, parse_stamp, rec_path); 120_eigenes_wlan_uhr_ort (gps_now); 138_makeover_design (ev_icon); 290_simulator_verbindung (servo_half); 312_erkennung_assistent (tune_head); 390_protokoll_bedienermodus (log_text_show); 586_guide2 (page_simple)
- genutzt von: 8 Teilen
- Themen (CI): programm, simulator, web

### `140_autostart.py` · 933 Zeilen
Autostart.
- Einstieg (Kopf): instance_lock(), start_watchdog_arm(), clock_guard_loop(), autostart_refresh(), sd_notify()
- Entscheide (Kopf): Start-Wächter: die Webseite muss nach einem Update kommen (Besitzer 13.11.2026); eine Unit für Benutzer- und System-Dienst (14.11.2026)
- Funktionen: `_is_root`, `_run_user`, `_unit_path`, `_autostart_mode`, `_systemctl`, `instance_lock`, `instance_takeover`, `instance_restart_service`, `autostart_args`, `beat`, `_shift_times`, `clock_guard_loop`, `guard_counts`, `guard_watch_loop`, `sd_notify`, `watchdog_loop`, `_start_wd_dump`, `_start_wd_wait`, `start_watchdog_arm`, `start_watchdog_done`, `start_watchdog_wait_web`, `own_service`, `port_holders`, `port_free_children`, `port_foreign`, `_owner_like_here`, `start_launcher_ensure`, `_file_rec`, `start_pointer_set`, `start_on_trial`, `autostart_unit`, `_systemctl_log`, `_unit_write`, `dienst_selftest`, `desktop_notice`, `autostart_refresh`, `autostart_set`, `autostart_check_boot`, `autostart_follow_version`, `boot_hotspot`
- wird überschrieben von: `autostart_check_boot` → 639zzzzzzzu; `autostart_follow_version` → 639zzzzzzzu; `autostart_refresh` → 639zzzzzzzu; `boot_hotspot` → 639zzzzzzzu; `desktop_notice` → 639zzzzzzzu
- nutzt: 120_eigenes_wlan_uhr_ort (_ntp_synced, health_check, hotspot_set); 110_netz_wlan (_run); 500_web_seitenbau (app_icon_png)
- genutzt von: 18 Teilen
- Themen (CI): pidienst, programm, update
- Tests: `werkzeuge/pi_dienst_test.py` · Selbsttest `dienst_selftest`

### `141_makeover_uebungen.py` · 455 Zeilen
Makeover – Trainings-Nacht, A/B-Vergleich, Test-Posteingang und Alarm-Kette, Störfall-Übungen.
- Einstieg (Kopf): simtask_busy(), sim_ready(), simtask_refuse()
- Funktionen: `simtask_busy`, `simtask_refuse`, `sim_ready`, `sim_game_running`, `event_origin`, `sandbox_active`, `sandbox_lets_through`, `sandbox_add`, `alarmchain_test`, `drill_active`, `drill_note`, `drill_start`, `_drill_end_later`, `drill_battery_tick`, `train_run`, `_train_thread`, `train_loop`, `ab_run`, `_sim_free`, `_run_free`, `_ab_changes`, `_ab_thread`, `lab_state`
- wird überschrieben von: `_drill_end_later` → 565; `drill_battery_tick` → 565; `drill_start` → 565; `simtask_busy` → 416, 579b
- startet beim Laden: Thread `train_loop`
- nutzt: 310_testlaeufe (_clampv, _simtest, _testopt_thread, opt_apply …); 250_klatschen_bluetooth_ton (sound_play, sound_stop); 635b_push_kurz (push_kind, push_sim_hold); 060_sicherung_schutz_klima (Notifier); 067_speicherkarte (cleanup_rm); 070_hardware_servos_licht (light_alarm); 138_makeover_design (ev_icon); 143_makeover_lernen (points_add) · +2 Teile
- genutzt von: 28 Teilen
- Themen (CI): alle (Kern)

### `142_makeover_statistik_demo.py` · 157 Zeilen
Makeover – mehrere Geräte, Rover, Statistik aus dem Simulator, Versionen-Kurve, Ein-Klick-Demo.
- Einstieg (Kopf): simdiary_stats(), rover_on_alarm(), demo_start()
- Funktionen: `rover_on_alarm`, `simdiary_stats`, `demo_start`, `_demo_thread`
- nutzt: 141_makeover_uebungen (simtask_busy, simtask_refuse); 070_hardware_servos_licht (light_alarm); 355_simulator_tagebuch (simdiary_read)
- genutzt von: 3 Teilen
- Themen (CI): programm, web

### `143_makeover_lernen.py` · 385 Zeilen
Makeover – Fehlalarm-Lernen, blinde Flecken, Nacht-Generalprobe, Schwellen automatisch, Wochen-Check.
- Einstieg (Kopf): falearn_start(), points_add(), fa_game_box()
- Funktionen: `falearn_start`, `_falearn_thread`, `points_add`, `points_state`, `fa_count`, `points_week_loop`, `fa_game_box`, `blind_start`, `_blind_wait`, `blind_tip`, `rehearsal_on_arm`, `autoth_start`, `_autoth_thread`, `weekcheck_loop`, `blind_game_pts`, `learn_state`
- startet beim Laden: Thread `points_week_loop`, Thread `weekcheck_loop`
- nutzt: 148_fehlalarm_pruefen (fa_box_check, fa_check_meta, fa_next_number, fa_ring_find …); 141_makeover_uebungen (_sim_free, sim_ready, simtask_busy, simtask_refuse); 310_testlaeufe (_testopt_thread, testopt_run, testopt_save); 430_pdf_bericht (_read_sidecar, parse_stamp, rec_path); 420_webzugang_aufnahmen (rec_dir)
- genutzt von: 6 Teilen
- Themen (CI): programm, web

### `144_logo_schriftzug.py` · 127 Zeilen
der Schriftzug (Logo W1 / W6) für die Kopfzeile.
- Einstieg (Kopf): wordmark_h1()
- Entscheide (Kopf): Besitzer 22.11.2026, 23.11.2026 (Kommentare «Besitzer …» im Teil)
- Funktionen: `_wm_walk`, `wordmark_h1`
- genutzt von: 1 Teilen
- Themen (CI): programm, web

### `145_selbstheilung.py` · 489 Zeilen
Selbstheilung: Wächter für Kamera-Schleife, KI und Webseite, Neustart mit Bremse; Ampeln Speicherkarte und Selbstheilung.
- Einstieg (Kopf): selfheal_restart(), selfheal_allowed(), web_ok_state()
- Entscheide (Kopf): Selbstheilung (Besitzer 29.10.2026); Web-Wächter (01.12.2026: «zwei- bis dreimal über den Browser nicht erreichbar»)
- Funktionen: `_sh_file`, `_sh_load`, `_sh_save`, `selfheal_allowed`, `_sh_note`, `_sh_push`, `_sh_hold`, `selfheal_restart`, `_sh_after_start`, `_sh_busy`, `_sh_web_probe`, `webprobe_targets`, `webprobe_once`, `web_ok_state`, `web_diag`, `web_restart_only`, `webwatch_decide`, `webprobe_loop`, `webprobe_start`, `selfheal_check`, `selfheal_loop`, `selfheal_start`, `_selfheal_waiter`, `selfheal_health_item`
- startet beim Laden: Thread `_selfheal_waiter`
- nutzt: 390_protokoll_bedienermodus (_base_args, _close_fds_on_exec, toolmode_on); 180_ki_tierarten_helfer_tunnel (AIDetector, helper_ready); 550_web_server (web_make_server, web_serve); 040_speichern_passwort (save_settings_now); 067_speicherkarte (sdcard_tick); 250_klatschen_bluetooth_ton (sound_stop); 290_simulator_verbindung (viewers_now); 370_rueckmeldung_teilen_abschreckung (talk_stop)
- genutzt von: 4 Teilen
- Themen (CI): pidienst, programm, update
- Tests: Selbsttest `statusbox_selftest` (639zzzzzzzs)

### `146_echt_abgleich.py` · 74 Zeilen
Echt-Abgleich für den Simulator (2.98.6) – das Aussehen der echten Bilder messen und dem Simulator schicken.
- Einstieg (Kopf): real_look(), real_look_stats(), real_look_build()
- Funktionen: `real_look_stats`, `_real_look_files`, `real_look_build`, `real_look`
- nutzt: 090_system_fern_sichtungen (diary_dir); 420_webzugang_aufnahmen (rec_dir)
- genutzt von: 1 Teilen
- Themen (CI): programm, simulator, web

### `147_simsperre.py` · 136 Zeilen
Eine Sperre für Simulator-Aufgaben mit dem Simulator zusammen; blinde Flecken, die im Simulator gestartet wurden.
- Einstieg (Kopf): simtask_local(), sim_busy_remote(), simbusy_poll()
- Funktionen: `simtask_local`, `sim_busy_remote`, `_simbusy_adopt_blind`, `_sim_reachable`, `simbusy_poll`, `simbusy_loop`, `_simbusy_waiter`
- wird überschrieben von: `simtask_local` → 416, 579b
- startet beim Laden: Thread `_simbusy_waiter`
- nutzt: 143_makeover_lernen (_blind_wait); 545_simulator_updates (simupd_sync)
- genutzt von: 4 Teilen
- Themen (CI): programm, simulator

### `148_fehlalarm_pruefen.py` · 256 Zeilen
Fehlalarme aus den Spielen prüfen, bevor sie als «keine Person» ins Training gehen (falearn).
- Einstieg (Kopf): fa_ring_note(), fa_ring_find(), fa_box_check()
- Funktionen: `fa_ring_note`, `fa_ring_find`, `fa_near`, `fa_box_check`, `fa_check_meta`, `fa_next_number`, `_fa_is_game_dir`, `fa_counts`, `fa_review`, `facheck_state`, `falearn_tk_build`
- nutzt: 417_groessen_check (size_expected)
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm

### `150_zweites_wlan_tv_netzcheck.py` · 1091 Zeilen
zweites WLAN, USB-Tethering, TV-Anzeige, Netz-Check, WLAN-Wächter.
- Einstieg (Kopf): tv_show(), tv_data(), nettest_open()
- Funktionen: `_rd`, `_iw_phy`, `wifi_adapters`, `_nm_dev_autoconnect`, `dual_roles`, `_nm_unbind`, `dual_safety`, `dual_log`, `_visible_saved`, `tether_scan`, `tether_tick`, `tv_sim`, `tv_key`, `tv_url`, `_tv_browser`, `tv_show`, `tv_state`, `game_live_tv`, `tv_data`, `nettest_open`, `nettest_start`, `nettest_stop`, `_wifi_stations`, `_nt_grade`, `nettest_report`, `netwalk_add`, `nettest_state`, `noinet_apply`, `presence_eval`, `dual_state`, `dual_set`, `noinet_set`
- Klassen: `UplinkWatch` (3 Methoden), `WifiGuard` (8 Methoden)
- wird überschrieben von: `tv_data` → 639u
- nutzt: 110_netz_wlan (_iw_link, _nm_saved, _nm_split, _perm_hint …); 120_eigenes_wlan_uhr_ort (hotspot_set, hotspot_switch_later); 130_scharf_profile_modi (arm, disarm); 300_werkzeuge_simulator3d (_arp_table, oui_vendor); 320_spielecke (party_bump, party_on); 140_autostart (beat); 577_nachlauf_konzept (presence_back_mode); 630_almanach (almanac_tip) · +2 Teile
- genutzt von: 8 Teilen
- Themen (CI): hardware, programm

### `160_netzautomatik_patrouille.py` · 175 Zeilen
Netz-Automatik, Patrouille.
- Einstieg (Kopf): netauto_pause(), NetAuto, Patrol
- Funktionen: `netauto_pause`
- Klassen: `NetAuto` (5 Methoden), `Patrol` (4 Methoden)
- wird überschrieben von: `NetAuto.__init__` → 639zzzzzzzu; `NetAuto.step` → 639zzzzy; `netauto_pause` → 639zzzzy
- nutzt: 072_servo_planer (servo_blocked, servo_goto); 120_eigenes_wlan_uhr_ort (hotspot_refresh, hotspot_set); 162_kopf_auto (kopf_may, kopf_patrol_plan); 110_netz_wlan (wifi_backend); 220_zeitraffer (servo_hold)
- genutzt von: 7 Teilen
- Themen (CI): hardware, programm

### `162_kopf_auto.py` · 886 Zeilen
Automatische Kopfbewegung (wer bewegt den Kopf: Hand > Alarm/Folgen > Gehtest > Wertsachen-Blick > Runde > Parken), kluge Runde, zum Alarm drehen, Parken bei «Aus», Wertsachen-Blick, sparsam bei Akku / tiefer Nacht, Wildtier-Modus, Abdeckung / Verdrehen prüfen, 360°-Servos.
- Einstieg (Kopf): kopf_may(), kopf_track_blocked(), kopf_game_hand()
- Funktionen: `kopf_pct_per_deg`, `kopf_pan_add`, `kopf_tilt_add`, `kopf_pic_to_pan`, `servo_estimated`, `kopf_items`, `kopf_stops`, `kopf_best`, `kopf_ignored`, `kopf_save_active`, `kopf_wild_active`, `kopf_motion_gain`, `kopf_wild_quiet`, `light_alarm`, `kopf_game_hand`, `kopf_track_blocked`, `kopf_claims`, `kopf_owner`, `kopf_may`, `kopf_move`, `kopf_patrol_plan`, `kopf_frame`, `_kopf_loop`, `_kopf_status`, `_kopf_tick`, `_kopf_noise_tick`, `kopf_walk_follow`, `_kopf_walk_tick`, `kopf_walk_where`, `kopf_walk_lost_text`, `_kopf_val_dir`, `_kopf_val_reset`, `kopf_valuables`, `_kopf_glance_tick`, `kopf_glance_now`, `_kopf_glance_abort`, `_kopf_glance_run`, `_kopf_val_check`, `_kopf_val_alarm`, `kopf_tamper_wanted`, `_kopf_gray`, `kopf_tamper_look`, `kopf_state`, `kopf_text`, `kopf_ov_cam`, `kopf_ov_fov`, `kopf_ov_deg`, `kopf_ov_target`, `kopf_ov_calibrate`, `_kopf_ov_tick`
- überschreibt: `light_alarm` (070)
- wird überschrieben von: `_kopf_noise_tick` → 639zzzzzg; `_kopf_ov_tick` → 639zzzzzg; `_kopf_tick` → 639zzzt; `kopf_claims` → 639zzz, 639zzzzm, 639zzzzzg; `kopf_frame` → 396, 546, 639zzzzzg; `kopf_ov_deg` → 163; `kopf_track_blocked` → 639zzzzm, 639zzzzzg; `light_alarm` → 396, 639zzzzzg
- nutzt: 315_referenz_scan (_refscan_grab, _refscan_mark, _refscan_mark_watch, _refscan_settle …); 072_servo_planer (servo_goto, servo_park_target, servo_pos); 076_teach_punkte (teach_point_by_name, wp_name, wp_patrol); 020_einstellungen (manual_active, push_alert); 290_simulator_verbindung (cam_fov, servo_half); 415_entfernung_gehtest (dist_round, walktest_on); 070_hardware_servos_licht (light_alarm); 080_waermebild_modul (Hardware) · +10 Teile
- genutzt von: 26 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/kopf_heimweg_test.py` · Selbsttest `kopf_deter_selftest` (396)

### `163_weitwinkel.py` · 214 Zeilen
Weitwinkel-Kamera (Camera Module 3 Wide NoIR) als Übersicht – Montage aus dem Simulator (/info cameras[1]), «Übersicht lenkt den Kopf» von selbst, Kopf-Montage (Richtung = Kopf + Versatz, Eigenbewegung ausblenden), zweites IR-Licht breit auf PCA9685 Kanal 4.
- Einstieg (Kopf): weit_sim_cam(), weit_missing(), weit_from_sim()
- Entscheide (Kopf): Weitwinkel-Kamera nach Gehäuse-Variante 2 (Besitzer 30.10.2026)
- Funktionen: `weit_sim_cam`, `weit_mount`, `weit_missing`, `weit_from_sim`, `weit_auto`, `weit_ov_geom`, `weit_head_deg`, `kopf_ov_deg`, `weit_cam_turning`, `weit_ir_ch_free`, `lights_tick`, `_weit_hw_lights`, `light_out_pairs`, `weit_state`
- überschreibt: `Hardware._lights` (080); `kopf_ov_deg` (162); `light_out_pairs` (070); `lights_tick` (070)
- wird überschrieben von: `Hardware._lights` → 163a, 639zi … (4 Teile, zuletzt 639zzzzzzzl); `light_out_pairs` → 163a; `lights_tick` → 639zzt, 639zzz … (4 Teile, zuletzt 639zzzzzzzzl)
- nutzt: 070_hardware_servos_licht (light_out_pairs, lights_tick); 162_kopf_auto (kopf_ov_deg, kopf_ov_fov); 072_servo_planer (servo_pos_deg); 080_waermebild_modul (Hardware); 318_blickwinkel (cam_on_head)
- genutzt von: 7 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `weit_selftest` (591)

### `163a_status_led.py` · 754 Zeilen
Status-LED (RGB auf PCA9685 Kanal 5/6/7) oben auf dem Kopf und zwei Tasten am Gerät («Schutz», «Alarm quittieren») – Farben pro Zustand, Alarm blinkt rot bis quittiert, Störung violett, Erkennung kurz, Blinki-Zwinkern als «alles ok», Nacht gedimmt; im Simulator LED und Tasten des Simulators.
- Einstieg (Kopf): led_flash(), led_frame(), led_button_event()
- Entscheide (Kopf): Status-LED oben auf dem Kopf (30.10.2026); Taste «Schutz» auf GPIO 12 bei X1206 (16.11.2026); Blinksprache (01.12.2026); Code aus der ZIP nur als Haken nach dem alten Ablauf
- Funktionen: `led_pat`, `led_pat_len`, `led_event`, `led_signals`, `led_now`, `_led_int`, `led_colour`, `led_level`, `led_alarm_real`, `led_alarm`, `led_ack`, `led_fault`, `led_flash`, `led_test`, `led_frame`, `led_tick`, `led_sim_live`, `led_label`, `led_channels`, `led_channel_conflict`, `led_duty`, `led_pca_write`, `_led_hw_lights`, `light_out_pairs`, `log_event`, `push_alert`, `led_btn_params`, `led_device_notice`, `led_button_event`, `led_sim_buttons`, `led_gpio_pins`, `led_gpio_used`, `led_buttons_start`, `_led_buttons_close`, `_led_buttons_loop`
- Klassen: `LedButton` (2 Methoden)
- überschreibt: `Hardware._lights` (163); `light_out_pairs` (163); `log_event` (020); `push_alert` (020)
- wird überschrieben von: `Hardware._lights` → 639zi, 639zzz, 639zzzzzzzl; `led_button_event` → 639zzzzzzw, 639zzzzzzzl; `led_frame` → 639zzz; `push_alert` → 639zzzzv_vorlesen, 639zzzzzg
- nutzt: 135_schutz (protect_cancel_escalation, protect_level, protect_set); 070_hardware_servos_licht (is_dark, light_out_pairs); 100_akku (ups_x12_pin_warn, ups_x12_pins); 639zzzzzzzl_lade_led_rgb (cled_channels, cled_tap); 020_einstellungen (push_alert); 080_waermebild_modul (Hardware); 141_makeover_uebungen (sandbox_active); 250_klatschen_bluetooth_ton (sound_stop) · +5 Teile
- genutzt von: 11 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/led_blinksprache_test.py`, `werkzeuge/stille_fehler_test.py`, `werkzeuge/tasten_frei_test.py`, `werkzeuge/x1206_test.py` · Selbsttest `blink_selftest` (639zzzzzzzl), `led_selftest` (599c)

### `170_ki_personen.py` · 121 Zeilen
KI-Modell laden und herunterladen.
- Einstieg (Kopf): ai_model_paths(), ai_model_download(), ai_model_dirs()
- Funktionen: `ai_model_dirs`, `ai_model_paths`, `_short_net_err`, `ai_model_download`
- wird überschrieben von: `ai_model_dirs` → 639zzzzw_host_demo; `ai_model_download` → 639zzzzw_host_demo
- nutzt: 180_ki_tierarten_helfer_tunnel (AIDetector)
- genutzt von: 9 Teilen
- Themen (CI): erkennung, programm

### `180_ki_tierarten_helfer_tunnel.py` · 1291 Zeilen
Tierarten, Alarm-Rückblick, KI-Rechenhilfe, KI-Prüfung, Tunnel, AIDetector.
- Einstieg (Kopf): AIDetector (detect), species_for(), tunnel_start(), TUNS / tunnel_line() (zwei Linien), sim_switch() (einzige Stelle, die den Simulator wechselt), sim_key(), helper_server_start()
- Entscheide (Kopf): zwei Simulator-Linien mit eigenem Code, nur eine benutzt, MoveEye wechselt nie von selbst (Besitzer 22.12.2026)
- Funktionen: `species_dir`, `species_models`, `species_load`, `species_classify`, `species_update`, `species_for`, `species_install`, `_atr_file`, `alarm_tracks_load`, `_atr_save`, `alarm_track_sample`, `alarm_track_begin`, `alarm_tracks_list`, `helper_target`, `helper_ready`, `_helper_post`, `helper_detect`, `helper_tick`, `helper_state`, `_iou`, `_dset_detect`, `dset_run`, `dset_zip`, `dset_state`, `_tun_new`, `_tun_key`, `tunnel_code`, `tunnel_new_code`, `tunnel_line`, `tunnel_active`, `sim_key`, `_sim_token`, `_tun_shut`, `_sim_forget`, `sim_switch`, `sim_key_watch`, `_tun_pipe`, `_tun_dead`, `_tun_sweep`, `_tun_take`, `tunnel_info`, `_tun_inst_t`, `_tun_admit`, `_tun_reset`, `_tun_drop`, `tunnel_flush`, `_tun_hello`, `tunnel_start`, `_tun_reclaim`, `tunnel_state`, `tunnel_hide_codes`, `_tun_direct_port`, `_helper_own_key`, `_helper_net`, `helper_model_name`, `helper_run`, `helper_server_start`
- Klassen: `AIDetector` (3 Methoden)
- wird überschrieben von: `AIDetector.detect` → 639zz, 639zzz; `AIDetector.infer` → 639zw; `helper_server_start` → 639zzzzzzzu; `species_update` → 552; `tunnel_start` → 639zzzzzzzu
- nutzt: 639zzzzzzzzzzzzzh_sim_wahl (sim_chosen, sim_gone_info, sim_gone_tick, sim_line_up …); 195_ki_eigenes_modell (own_ai_detect, own_ai_load, own_ai_name, own_ai_paths …); 290_simulator_verbindung (_sim_get, servo_half, sim_base, sim_eco_now); 170_ki_personen (_short_net_err, ai_model_download, ai_model_paths); 418z_ki_zoom_weit (ai_unscale, ai_view, ai_zoom_run); 105_akku_sparen (batt_save_ai_k); 190_relais_wetter_tracker (iou); 210_demo (demo_ai) · +2 Teile
- genutzt von: 24 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/sim_linien_test.py` · Selbsttest `kopf_selftest` (583), `servo_typ_selftest` (639zzzzzzzzzzv)

### `190_relais_wetter_tracker.py` · 529 Zeilen
Relais, Wetter-Analyse, Auto-Tuner, Tracker.
- Einstieg (Kopf): tr_trigger(), iou(), relay_update()
- Entscheide (Kopf): rain_hold() – der eigene Schwenk zum Feuer ist kein Regen (Besitzer 30.12.2026, Freigabe moveeye-4)
- Funktionen: `tr_trigger`, `_clean_relay`, `relay_update`, `relay_add`, `relay_remove`, `class_color`, `draw_object`, `corner_marks`, `draw_outline`, `merge_boxes`, `iou`, `walk_frames_step`, `wind_level_of`, `fps_k`
- Klassen: `RelayManager` (2 Methoden), `WeatherAnalyzer` (4 Methoden), `LogHold` (2 Methoden), `AutoTuner` (4 Methoden), `Track` (5 Methoden), `Tracker` (2 Methoden)
- wird überschrieben von: `RelayManager.update` → 639zzzzzg; `WeatherAnalyzer.wind` → 639zy
- nutzt: 577_nachlauf_konzept (autotune_area_cap, autotune_base_reset, autotune_base_set, autotune_clamp …); 070_hardware_servos_licht (thermal_gpios); 180_ki_tierarten_helfer_tunnel (species_for); 312_erkennung_assistent (autotune_paused)
- genutzt von: 20 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/protokoll_ruhe_test.py`

### `195_ki_eigenes_modell.py` · 344 Zeilen
Eigenes KI-Modell (YOLO als ONNX, trainiert auf GitHub aus Simulator- und echten Bildern).
- Einstieg (Kopf): own_ai_paths(), own_ai_text(), own_ai_download()
- Funktionen: `own_ai_paths`, `own_ai_check_manifest`, `own_ai_name`, `own_ai_classmap`, `own_ai_letterbox`, `own_ai_decode`, `own_ai_thresholds`, `own_ai_detect`, `own_ai_load`, `own_ai_switched`, `_own_ai_get`, `own_ai_download`, `own_ai_info`, `own_ai_text`, `own_ai_selftest`
- Klassen: `OwnAiKept` (0 Methoden)
- wird überschrieben von: `own_ai_classmap` → 639zz; `own_ai_paths` → 639zz
- nutzt: 196_ki_modell_auto (own_ai_auto_selftest, own_ai_current_meta, own_ai_not_worse); 170_ki_personen (_short_net_err, ai_model_dirs); 030_zonen_anwesenheit_zeitplaene (_http_ok); 180_ki_tierarten_helfer_tunnel (AIDetector)
- genutzt von: 8 Teilen
- Themen (CI): erkennung, programm

### `196_ki_modell_auto.py` · 121 Zeilen
Eigenes KI-Modell von selbst aktualisieren (täglich, nur wenn die Auswertung nicht schlechter ist).
- Einstieg (Kopf): own_ai_current_meta(), own_ai_not_worse(), own_ai_long_text()
- Funktionen: `own_ai_current_meta`, `_own_ai_scores`, `own_ai_not_worse`, `own_ai_auto_check`, `_own_ai_auto_loop`, `own_ai_long_text`, `own_ai_auto_selftest`
- startet beim Laden: Thread `_own_ai_auto_loop`
- nutzt: 195_ki_eigenes_modell (own_ai_check_manifest, own_ai_download, own_ai_info, own_ai_paths …)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm

### `197_ki_daten.py` · 93 Zeilen
KI-Daten aufräumen – Trainingspaket mit «Vielfalt», Liste der Pakete, alte Pakete löschen (Web und Fenster).
- Einstieg (Kopf): kidata_export(), kidata_packs(), kidata_tk_build()
- Funktionen: `kidata_export`, `kidata_packs`, `kidata_text`, `kidata_tk_build`
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm

### `200_erkennung_videoquellen.py` · 250 Zeilen
Video-Quellen (USB, Pi-Kamera, Netz).
- Einstieg (Kopf): open_source() (210), source_label(), cam_turn_frame(), CV_READ_HOOKS (Haken vor jedem Bild einer USB- / Netzwerkkamera)
- Entscheide (Kopf): Bild drehen / spiegeln für jede Kamera (Besitzer 28.11.2026, 06.12.2026)
- Funktionen: `_url_ok`, `mask_url`, `_clean_ip_sources`, `find_ip_source`, `cam_orient`, `cam_turn_is_main`, `cam_turn_get`, `cam_turn_frame`, `_v4l_internal`, `_pi_cams`, `_open_usb`, `_open_url`, `source_label`
- Klassen: `CvSource` (4 Methoden), `PiCamSource` (4 Methoden)
- wird überschrieben von: `PiCamSource.read` → 639zzzl; `source_label` → 591, 639zzzzzze
- nutzt: 210_demo (_v4l_name)
- genutzt von: 20 Teilen
- Themen (CI): erkennung, programm

### `210_demo.py` · 322 Zeilen
Demo-Modus.
- Einstieg (Kopf): open_source(), scan_sources(), source_add()
- Funktionen: `demo_ai`, `open_source`, `_main_opening`, `_pi_open`, `_v4l_name`, `_is_pi`, `scan_sources`, `list_sources`, `source_info`, `source_select`, `source_add`, `source_remove`
- Klassen: `DemoSource` (6 Methoden), `SimCamSource` (3 Methoden)
- wird überschrieben von: `DemoSource.__init__` → 639zzzzw_host_demo; `DemoSource.read` → 639zzzl; `DemoSource.set_fps` → 639zzzzw_host_demo; `open_source` → 591, 639zzzzw_host_demo … (4 Teile, zuletzt 639zzzzzzzu); `scan_sources` → 639zzi
- nutzt: 200_erkennung_videoquellen (PiCamSource, _open_url, _open_usb, _pi_cams …); 440_zusatzkameras (cam_main_sensors, cam_sensor, cams_apply, cams_dedupe …); 290_simulator_verbindung (SimThermalSource, sim_base, sim_cam_fps, sim_eco_now); 080_waermebild_modul (SenxorSource); 180_ki_tierarten_helfer_tunnel (_sim_token); 639zzzzw_host_demo (host_sim_source); 639zzzzzzzzzzzzzn_netzkamera_loeschen (ip_cam_forget)
- genutzt von: 22 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/host_demo_test.py`

### `220_zeitraffer.py` · 208 Zeilen
Zeitraffer.
- Einstieg (Kopf): tl_dir(), Timelapse, servo_hold()
- Funktionen: `servo_hold`, `tl_dir`, `tl_photos`, `tl_overview`, `tl_path`, `tl_cleanup`, `timelapse_render`
- Klassen: `Timelapse` (6 Methoden)
- wird überschrieben von: `Timelapse._shoot` → 639zzzz; `Timelapse.update` → 639zzzv, 639zzzz
- nutzt: 067_speicherkarte (cleanup_report, cleanup_rm); 072_servo_planer (servo_arrived, servo_blocked); 639zzzzzzzzzzzzzf_panorama (pnr_tl_render_bg, pnr_tl_tick); 020_einstellungen (manual_active); 120_eigenes_wlan_uhr_ort (gps_tag_jpg); 255_wecker (wake_hold); 420_webzugang_aufnahmen (open_writer); 430_pdf_bericht (_read_sidecar)
- genutzt von: 11 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/zeitraffer_taeglich_test.py`

### `230_waermebild.py` · 442 Zeilen
Wärmebild-Überlagerung, Nachtsicht, Easter Egg (Herz).
- Einstieg (Kopf): ThermalCam, thermal_absent(), ccw_heart()
- Entscheide (Kopf): Wärmebild «nicht gefunden» ist ein Hinweis, kein Fehler (Besitzer 01.11.2026)
- Funktionen: `thermal_absent`, `thermal_tip_kind`, `belly_matrix`, `ccw_heart`, `heart_points`, `nightvision_tile`
- Klassen: `ThermalCam` (14 Methoden), `NightVision` (4 Methoden)
- wird überschrieben von: `ThermalCam.overlay` → 639zzzw; `ThermalCam.sim_geom` → 639zzzzzzd; `ThermalCam.wanted` → 557, 639zw … (4 Teile, zuletzt 639zzzw)
- nutzt: 080_waermebild_modul (senxor_pins, thermal_tx_tick); 030_zonen_anwesenheit_zeitplaene (zone_allows); 200_erkennung_videoquellen (cam_turn_frame); 210_demo (open_source); 232_waermebild_person (thermal_person_active)
- genutzt von: 13 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/ei_test.gd`

### `232_waermebild_person.py` · 491 Zeilen
Personen im Wärmebild (nachts, wenn die normale Kamera nichts sieht).
- Einstieg (Kopf): thermal_person_active(), foot_estimate(), cam_height_info()
- Entscheide (Kopf): «Tier» im Wärmebild nur nach KI-Prüfung, sonst «Person?» (Besitzer 31.10.2026)
- Funktionen: `thermal_migrate`, `thermal_person_active`, `_thermal_temps`, `cam_height_cfg`, `cam_height_info`, `_foot_cam_h`, `_foot_pitch_deg`, `foot_estimate`, `_foot_night`, `foot_shape`, `foot_decide`, `thermal_classify`, `_ov`, `weak_person_check`, `weak_person_feed`, `thermal_person_check`, `_tv_speed`, `thermal_vehicle_step`, `thermal_ai_checked`, `thermal_person_feed`
- nutzt: 415_entfernung_gehtest (dist_round, erk_note_thermal, erk_vfov, walktest_hit); 030_zonen_anwesenheit_zeitplaene (zone_box_ok); 070_hardware_servos_licht (is_dark); 072_servo_planer (servo_pos_deg); 139_makeover_simzentrale (sim_twin_info); 230_waermebild (ThermalCam); 290_simulator_verbindung (cam_fov); 418_feste_fehlperson (fixp_head_still)
- genutzt von: 10 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `foot_selftest` (417), `thermal_maybe_selftest` (417)

### `240_audio.py` · 87 Zeilen
Mikrofon, Geräusch-Alarm.
- Einstieg (Kopf): sounds_dir(), own_sounds(), audio_scan()
- Funktionen: `sounds_dir`, `own_sounds`, `_alsa_scan`, `audio_scan`, `audio_choice_pairs`, `sound_choice_pairs`, `_db`
- nutzt: 110_netz_wlan (_run)
- genutzt von: 6 Teilen
- Themen (CI): medien, programm

### `250_klatschen_bluetooth_ton.py` · 1260 Zeilen
Klatschschalter, Bluetooth, Lautsprecher, Sprachausgabe.
- Einstieg (Kopf): siren_alarm(), sound_play(), clap_action(), tts_make()
- Entscheide (Kopf): Code aus der ZIP umhüllt clap_action nicht, nur ein Haken danach (CLAUDE.md «Programmtext in der ZIP»)
- Funktionen: `clap_act_pairs`, `sneeze_reply_pairs`, `sev_beep`, `clap_action`, `sim_sound_events`, `yamnet_runtime`, `yamnet_path`, `yamnet_fetch`, `yamnet_interpreter`, `yamnet_scores`, `sneeze_count`, `sneeze_reply`, `sneeze_upload`, `sneeze_install`, `soundev_state`, `soundev_text`, `audio_mux`, `bt_available`, `_btctl`, `bt_info`, `bt_list`, `bt_scan`, `bt_connected`, `bt_connect`, `bt_disconnect`, `bt_keeper`, `_bt_sink`, `out_cmd`, `out_selected`, `_smooth`, `sound_samples`, `sound_play`, `tts_engine`, `tts_make`, `tts_say`, `sound_stop`, `siren_quiet`, `siren_alarm`
- Klassen: `SoundEvents` (6 Methoden), `AudioMonitor` (16 Methoden)
- wird überschrieben von: `AudioMonitor._chunk` → 639zzz, 639zzzf; `SoundEvents.feed` → 639zzzzk_blinki_z_sprache, 639zzzzk_claude_sprache; `clap_action` → 639zzzzzzw, 639zzzzzzzl; `siren_alarm` → 396, 599c, 639zzzzzg; `sound_play` → 639zzb; `soundev_state` → 554; `tts_engine` → 639zzb; `tts_make` → 639zzb
- nutzt: 554_sim_lautsprecher (own_sound_ignored, own_sound_now, sim_sound_play, sim_speaker …); 240_audio (_db, audio_scan, own_sounds, sounds_dir); 020_einstellungen (push_alert, quick_photo, quick_rec); 120_eigenes_wlan_uhr_ort (gps_iso6709, gps_now); 130_scharf_profile_modi (arm, disarm); 255_wecker (wake_clap_listens, wake_snooze); 639zzzzk_blinki_z_sprache (blinki_clap_listens, blinki_listen); 070_hardware_servos_licht (light_set) · +10 Teile
- genutzt von: 47 Teilen
- Themen (CI): alle (Kern)

### `255_wecker.py` · 431 Zeilen
Wecker mit Schlafplatz und Gesten (2.98.7).
- Einstieg (Kopf): wake_hold(), wake_clap_listens(), wake_text()
- Funktionen: `_hm`, `wake_next`, `wake_sleep_from`, `bed_zone`, `_pct`, `bed_view`, `away_view`, `wake_clap_listens`, `wake_hold`, `_look`, `_light`, `_ring_sound`, `wake_ring`, `wake_snooze`, `wake_stop`, `wake_sleep_now`, `wake_tick`, `wake_state`, `wake_feed`, `wake_text`, `wake_away_here`, `wake_action`
- Klassen: `WakeGestures` (6 Methoden)
- nutzt: 250_klatschen_bluetooth_ton (out_selected, sound_play, sound_stop); 030_zonen_anwesenheit_zeitplaene (sleep_project, sleep_zones); 639zzzzd_radio (radio_wake_end, radio_wake_sound); 020_einstellungen (manual_active); 070_hardware_servos_licht (light_set); 290_simulator_verbindung (servo_half)
- genutzt von: 11 Teilen
- Themen (CI): medien, programm

### `258_entwickler.py` · 391 Zeilen
Entwickler-Bereich (2.98.7).
- Einstieg (Kopf): dev_available(), dev_pin_set(), dev_unlock()
- Funktionen: `dev_available`, `dev_pin_ok`, `dev_pin_set`, `dev_unlocked`, `dev_unlock`, `dev_token_ok`, `dev_lock`, `_dev_note`, `_rev_dns`, `_dev_proc_map`, `_hx_ip`, `dev_connections`, `dev_dns`, `dev_ifaces`, `dev_state`, `dev_page`
- nutzt: 260_mehrere_geraete (device_uid); 390_protokoll_bedienermodus (_pin_hash)
- genutzt von: 4 Teilen
- Themen (CI): pi-claude, programm

### `260_mehrere_geraete.py` · 250 Zeilen
mehrere Motion-Watch-Geräte.
- Einstieg (Kopf): device_uid(), fleet_hello(), fleet_poll_one()
- Funktionen: `device_uid`, `fleet_hello`, `_fleet_https`, `_fleet_req`, `fleet_poll_one`, `fleet_loop`, `fleet_add`, `fleet_scan`, `fleet_snap`, `fleet_handover`
- nutzt: 090_system_fern_sichtungen (tailscale_status); 110_netz_wlan (wifi_ip)
- genutzt von: 6 Teilen
- Themen (CI): hardware, programm

### `270_mqtt.py` · 256 Zeilen
MQTT / Home Assistant.
- Einstieg (Kopf): MqttBridge, MiniMQTT
- Klassen: `MiniMQTT` (11 Methoden), `MqttBridge` (8 Methoden)
- nutzt: 130_scharf_profile_modi (arm, disarm); 070_hardware_servos_licht (light_set); 260_mehrere_geraete (device_uid); 280_sms_sensoren_sturm_gps_solar (zb_message)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm

### `280_sms_sensoren_sturm_gps_solar.py` · 978 Zeilen
SMS, Sensoren, Sturmwarnung, GPS, Solar.
- Einstieg (Kopf): sens_used_gpios(), sens_free_gpios(), sim_sensor()
- Entscheide (Kopf): Akku-Nacht-Push: Regeln Besitzer 13.11.2026
- Funktionen: `sens_used_gpios`, `sens_free_gpios`, `sens_clean`, `sens_find`, `sens_action`, `sens_text`, `sens_fire`, `sens_event`, `sens_seen`, `rf_message`, `zb_message`, `ruuvi_parse`, `ble_message`, `storm_forecast_gust`, `storm_trend`, `storm_warn`, `nmea_ok`, `_nmea_deg`, `nmea_parse`, `gpsmod_fix`, `osm_link`, `gps_map_link`, `gps_theft_check`, `sim_sensor`, `night_warned_get`, `night_warned_set`, `night_warn_reason`, `night_hold`, `ina219_read`, `next_sunrise`, `night_forecast`
- Klassen: `SensorHub` (8 Methoden), `StormWatch` (4 Methoden), `GpsModule` (4 Methoden), `SolarMonitor` (3 Methoden)
- wird überschrieben von: `sens_fire` → 639zzzzzg; `sens_used_gpios` → 599c, 639zi
- nutzt: 250_klatschen_bluetooth_ton (out_selected, siren_alarm, sound_play); 285_simwerte (sim_forecast, sim_now, sun_times_here); 070_hardware_servos_licht (is_dark, thermal_gpios); 060_sicherung_schutz_klima (weather_day); 100_akku (batt_left_h); 120_eigenes_wlan_uhr_ort (geo_km)
- genutzt von: 19 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/akku_nacht_test.py` · Selbsttest `servo_typ_selftest` (639zzzzzzzzzzv)

### `285_simwerte.py` · 234 Zeilen
Simulator-Werte (Akku, Uhrzeit, Ort, Wetter, Pi-Wärme, Netz-Ausfall) aus dem 3D-Simulator statt vom Pi.
- Einstieg (Kopf): sim_now(), simvals_take(), simval_live()
- Funktionen: `simval_live`, `simvals_take`, `sim_now`, `sim_to_real`, `sim_place`, `here_latlon`, `sun_times_here`, `sim_forecast`, `sim_weather_day`, `sim_pi_temp`, `sim_net_down`, `simnet_hold`, `simvals_tick`, `sim_battery_tick`
- wird überschrieben von: `simvals_take` → 552, 555 … (8 Teile, zuletzt 639zzzzzt)
- nutzt: 030_zonen_anwesenheit_zeitplaene (schedule_active, sun_times); 141_makeover_uebungen (drill_active, sandbox_active); 060_sicherung_schutz_klima (outbox_add); 065_nachrichten (msglog_add); 100_akku (batt_put); 280_sms_sensoren_sturm_gps_solar (sim_sensor); 635b_push_kurz (push_with_map)
- genutzt von: 33 Teilen
- Themen (CI): alle (Kern)

### `290_simulator_verbindung.py` · 410 Zeilen
Verbindung zum Simulator.
- Einstieg (Kopf): sim_state(), sim_control(), SIM_REPLY_HOOKS (Liste für Felder der Welt-Antwort)
- Funktionen: `sim_base`, `_sim_get`, `cam_fov`, `_servo_num`, `servo_spec`, `servo_half`, `_sim_refscan_info`, `_simtask_now`, `sim_state`, `viewers_now`, `qs_layout_clean`, `qs_layout_set`, `_dir_mb`, `project_info`, `_project_scan`, `sim_control`, `sim_upload`, `sim_eco_now`, `sim_cam_fps`
- Klassen: `SimThermalSource` (5 Methoden)
- wird überschrieben von: `sim_control` → 639y; `sim_state` → 292, 554 … (11 Teile, zuletzt 639zzzzzg)
- nutzt: 072_servo_planer (servo_blocked, servo_pos, servo_speed_deg); 068_pruefstand_pushes (msglog_recent); 146_echt_abgleich (real_look); 147_simsperre (simtask_local); 260_mehrere_geraete (device_uid); 315_referenz_scan (refscan_state); 318_blickwinkel (cam_fov_hv); 360_daten_simulator_python (sim_dir) · +1 Teile
- genutzt von: 90 Teilen
- Themen (CI): alle (Kern)

### `292_simulator_sprache.py` · 14 Zeilen
die Sprache von MoveEye an den 3D-Simulator (Sprachen im Simulator, Phase 1, 30.10.2026).
- Einstieg (Kopf): sim_state() (Hülle: Sprache von MoveEye an den Simulator)
- Funktionen: `sim_state`
- überschreibt: `sim_state` (290)
- wird überschrieben von: `sim_state` → 554, 555 … (10 Teile, zuletzt 639zzzzzg)
- nutzt: 290_simulator_verbindung (sim_state)
- Themen (CI): blinki, programm, simulator, web

### `300_werkzeuge_simulator3d.py` · 1290 Zeilen
Werkzeuge, 3D-Simulator für Windows und den Pi, Simulator-Suche.
- Einstieg (Kopf): sim_manifest_take(), sim_vkey(), sim3d_path(), sim3d_ready()
- Entscheide (Kopf): Simulator für den Pi (03.11.2026); Pakete als Release-Anhang statt im Repository (12.11.2026); Web-Simulator (14.11.2026)
- Funktionen: `oui_vendor`, `_arp_table`, `net_scan`, `net_known_set`, `presence_update`, `wifi_survey`, `speed_test`, `security_check`, `tracker_scan`, `focus_value`, `servo_test`, `sd_test`, `_scrub_text`, `diag_zip`, `power_calc`, `tools_state`, `_has_bleak`, `tools_cfg`, `sim_latest_check`, `sim_vkey`, `sim_vlegacy`, `sim_auto_update_check`, `sim_versions`, `sim_anhang_url`, `_sim_entry_ok`, `sim_manifest_verify`, `sim_manifest_take`, `sim_manifest_load`, `sim_manifest_refresh`, `sim3d_path`, `sim3d_ready`, `sim3d_fetch`, `sim3d_wait_page`, `_host_clean`, `sim_host`, `_local_ipv4`, `sim_scan`, `sim_stats`, `sim_found`, `sim_autostart_tick`, `sim_auto_adopt`
- Klassen: `ToolsWatch` (2 Methoden), `SimDiscovery` (3 Methoden)
- wird überschrieben von: `diag_zip` → 639zb; `security_check` → 639zzzzw_host_demo; `sim_stats` → 558
- nutzt: 639zzzzzzzzzzzzzh_sim_wahl (_sim_reopen, sim_chosen, sim_moved, sim_pick_active …); 390_protokoll_bedienermodus (_upd_error, _upd_request, toolmode_state); 150_zweites_wlan_tv_netzcheck (dual_state, presence_eval); 290_simulator_verbindung (project_info, sim_base); 340_spiele_seiten (sim_set, sim_status); 040_speichern_passwort (web_pw_active); 072_servo_planer (servo_wait); 110_netz_wlan (_run) · +7 Teile
- genutzt von: 24 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/homepage_test.py`, `werkzeuge/sim_anhang_test.py`, `werkzeuge/versionen_spuren_test.py` · Selbsttest `sim_manifest_selftest` (545)

### `310_testlaeufe.py` · 502 Zeilen
Testläufe mit Auswertung und Optimierung.
- Einstieg (Kopf): testopt_save(), opt_restore(), opt_apply()
- Funktionen: `_clean_report`, `_opt_trial_file`, `_opt_trial_mark`, `_opt_trial_end`, `testopt_recover`, `testopt_load`, `testopt_save`, `opt_snapshot`, `opt_score`, `_clampv`, `opt_suggest`, `opt_apply`, `opt_restore`, `_simtest`, `_testopt_dir`, `_testopt_frames`, `_testopt_pics`, `testopt_run`, `_testopt_wait`, `_testopt_thread`, `testopt_compare`, `testopt_nightly_loop`, `testopt_state`
- nutzt: 030_zonen_anwesenheit_zeitplaene (sched_user_changed); 141_makeover_uebungen (simtask_busy); 540_web_anleitung_aufnahmen (web_specs)
- genutzt von: 5 Teilen
- Themen (CI): alle (keine sichere Zuordnung)

### `312_erkennung_assistent.py` · 320 Zeilen
Assistent «Erkennung verbessern» – ein geführter Ablauf statt sechs einzelner Funktionen.
- Einstieg (Kopf): tune_assist_start(), tune_assist_stop(), tune_assist_undo()
- Funktionen: `autotune_paused`, `_tunea_plans`, `tune_assist_check`, `tune_assist_start`, `_tunea_thread`, `_tunea_autotune_base`, `tune_assist_stop`, `tune_assist_undo`, `tune_assist_set`, `tune_assist_state`, `tune_head`
- nutzt: 310_testlaeufe (_simtest, _testopt_thread, opt_restore, opt_snapshot); 141_makeover_uebungen (_sim_free, sim_ready, simtask_busy); 030_zonen_anwesenheit_zeitplaene (sched_user_changed); 577_nachlauf_konzept (autotune_base_set); 586_guide2 (page_simple)
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm

### `315_referenz_scan.py` · 454 Zeilen
Referenz-Scan (2.95.97).
- Einstieg (Kopf): refscan_meta(), refscan_start(), refscan_dir()
- Funktionen: `refscan_dir`, `refscan_positions`, `refscan_is_dark`, `refscan_meta`, `refscan_save_meta`, `refscan_set_watch`, `_refscan_move`, `_refscan_next`, `_refscan_small`, `_refscan_grab`, `_refscan_settle`, `refscan_start`, `refscan_stop`, `_refscan_run`, `_refscan_do_scan`, `_refscan_prep`, `refscan_compare_images`, `_refscan_watch_check`, `_ascii`, `_refscan_mark`, `_refscan_mark_watch`, `_refscan_do_compare`, `_refscan_trim`, `refscan_report`, `refscan_summary`, `refscan_reports`, `refscan_state`, `refscan_status_text`, `refscan_on_armed`, `refscan_tick`, `_refscan_loop`
- startet beim Laden: Thread `_refscan_loop`
- nutzt: 020_einstellungen (push_alert); 072_servo_planer (servo_goto)
- genutzt von: 11 Teilen
- Themen (CI): erkennung, programm

### `316_panorama_bericht.py` · 289 Zeilen
Panorama-Bericht «Fehlende Gegenstände» (aus dem Referenz-Scan).
- Einstieg (Kopf): pano_canvas(), pano_build(), pano_list()
- Funktionen: `pano_dir`, `_pano_reports`, `_pano_track`, `pano_canvas`, `pano_build`, `pano_list`, `pano_send`, `pano_tick`, `_pano_loop`
- startet beim Laden: Thread `_pano_loop`
- nutzt: 315_referenz_scan (_ascii, refscan_dir, refscan_meta, refscan_report); 090_system_fern_sichtungen (morning_add)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, medien, programm

### `317_platz.py` · 851 Zeilen
«Platz einrichten» – ein Assistent nach dem Hinstellen: Rundblick, Vorschläge, Zelt / Zugang / Wertsachen / Ignorieren, Platz-Datensatz (place_items / place_info).
- Einstieg (Kopf): place_dir(), place_info(), place_start()
- Funktionen: `place_dir`, `_place_load`, `_place_save`, `place_items`, `place_info`, `place_new_position`, `place_pic_to_ang`, `place_ang_to_pic`, `_box_ang`, `_ang_iou`, `_ang_union`, `place_ang_to_item`, `place_plan`, `place_busy_reason`, `place_start`, `place_stop`, `_place_grab_cam`, `_place_frame`, `_place_observe`, `place_suggest`, `_place_run`, `_place_pano`, `_place_to_refscan`, `place_scan`, `_clean_items`, `_zone_points`, `place_apply`, `place_set_watch`, `_place_ref_then_watch`, `place_clear`, `place_offer`, `place_offer_dismiss`, `place_state`, `place_report_migrate`, `_place_in`, `alarm_gate`, `place_selftest`
- überschreibt: `alarm_gate` (066)
- wird überschrieben von: `alarm_gate` → 639zw, 639zy
- nutzt: 315_referenz_scan (_refscan_grab, _refscan_move, _refscan_settle, refscan_dir …); 030_zonen_anwesenheit_zeitplaene (_cam_deg, _clean_zone, point_in_poly, sleep_project …); 290_simulator_verbindung (cam_fov, servo_half); 318_blickwinkel (cam_fov_hv, cam_wide_spec); 066_alarm_extras (alarm_gate); 141_makeover_uebungen (simtask_busy); 200_erkennung_videoquellen (source_label); 232_waermebild_person (cam_height_info) · +2 Teile
- genutzt von: 7 Teilen
- Themen (CI): erkennung, programm

### `318_blickwinkel.py` · 210 Zeilen
«Blickwinkel der Kamera» pro Kamera (Hauptkamera und jede Zusatzkamera): Liste der Kamera-Module, eigener Wert, automatisch erkannt (picamera2 / Simulator).
- Einstieg (Kopf): cam_fov_hv(), cam_on_head(), cam_fov_h()
- Funktionen: `_picam_models`, `cam_fov_detect`, `_vfov_from_h`, `cam_fov_hv`, `cam_fov_h`, `cam_on_head`, `cam_fov_set`, `cam_fov_list`, `cam_wide_spec`, `cam_fov_selftest`, `_extra_cams_boot`
- wird überschrieben von: `cam_fov_hv` → 639zzzzzzd
- startet beim Laden: Thread `_extra_cams_boot`
- nutzt: 440_zusatzkameras (cams_apply, cams_dedupe, cams_on); 200_erkennung_videoquellen (source_label); 290_simulator_verbindung (cam_fov); 390_protokoll_bedienermodus (toolmode_on)
- genutzt von: 10 Teilen
- Themen (CI): erkennung, programm

### `320_spielecke.py` · 791 Zeilen
Extras: Spielecke und Spieleabend.
- Einstieg (Kopf): party_on(), games_all_open(), party_bump()
- Funktionen: `party_on`, `party_bump`, `party_open`, `games_all_open`, `games_all_close`, `games_all_state`, `party_close`, `_pl`, `_pname`, `_pub_map`, `_pubify`, `party_unpub`, `party_view`, `_party_view`, `_c4_win`, `_draw_next`, `party_tick`, `_slf_norm`, `_slf_results`, `_ships_place`, `_ships_new`, `_ships_hit`, `_react_done`, `party_tick_more`, `party_act_more`, `_taboo_word`, `party_view_more`, `party_act`, `games_dir`
- nutzt: 340_spiele_seiten (games_install, games_list, sim_game); 390_protokoll_bedienermodus (toolmode_on, toolmode_set); 041_benutzer_zugang (users_push_games); 150_zweites_wlan_tv_netzcheck (nettest_open)
- genutzt von: 12 Teilen
- Themen (CI): programm, spiele
- Tests: `werkzeuge/spiele_test.py`

### `330_usb_geraete.py` · 178 Zeilen
USB-Geräte, Spielesammlung, Seite verlassen (✕ Zurück).
- Einstieg (Kopf): lan_guest_ip(), usb_list()
- Funktionen: `_srd`, `_usb_ids`, `_usb_links`, `usb_list`, `lan_guest_ip`
- nutzt: 090_system_fern_sichtungen (is_remote_ip)
- genutzt von: 6 Teilen
- Themen (CI): hardware, programm

### `340_spiele_seiten.py` · 981 Zeilen
Extras: Seiten der Spielecke und des Spieleabends.
- Einstieg (Kopf): games_list(), sim_status(), sim_set()
- Funktionen: `games_server_start`, `page_exit_inject`, `games_inject_back`, `games_url`, `_game_icon`, `spiele_page`, `games_list`, `games_clean`, `games_installed_version`, `games_install`, `games_file`, `_simgame_fetch`, `sim_game`, `sim_picture_ok`, `sim_live`, `_sim_view_fps`, `sim_status`, `simprof_keys`, `_simprof_file`, `_simprof_save`, `_simprof_load`, `simprof_on`, `simprof_off`, `simprof_ignore`, `simprof_answer`, `simprof_state`, `sim_set`
- wird überschrieben von: `_game_icon` → 639zzh; `games_file` → 639zzg, 639zzn, 639zzv; `games_install` → 639zzzzw_host_demo; `games_list` → 639zzg, 639zzn; `sim_status` → 558, 639p, 639zb
- nutzt: 300_werkzeuge_simulator3d (sim3d_ready, sim_found, sim_stats, sim_versions); 390_protokoll_bedienermodus (_upd_request, safe_hold, safe_saved); 320_spielecke (games_dir, party_on); 440_zusatzkameras (cams_apply, cams_dedupe); 639zzzzzzzzzzzzzh_sim_wahl (sim_pick_info, sim_title); 130_scharf_profile_modi (disarm); 180_ki_tierarten_helfer_tunnel (tunnel_active); 290_simulator_verbindung (sim_base) · +2 Teile
- genutzt von: 22 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/sim_kamera_zurueck_test.py`, `werkzeuge/spiele_test.py`

### `341_schliessen_ansicht.py` · 150 Zeilen
Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück-Taste): eine Datei, die direkt im Browser geöffnet wird (Bild, SVG, PDF, Text, Ton, Video, Bildstrom), kommt in einer kleinen Ansicht «‹ Zurück · Name · ⬇»; Fehlerseiten bekommen «‹ Zurück»; Startseite der Gruppe ohne Geschichte.
- Einstieg (Kopf): way_home(), way_back_kind(), way_back_view()
- Entscheide (Kopf): Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück-Taste)
- Funktionen: `way_home`, `way_back_kind`, `way_back_view`
- genutzt von: 3 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/schliessen_alle_test.py`

### `343_spiel_vergleich_online.py` · 481 Zeilen
Spiel «Mensch gegen KI» (zwei Runden im 3D-Simulator, Ergebnis) und «Online über das WLAN hinaus»: Einladungslink mit Ablauf, Proxy /game/<token>/ zur Handy-Seite des Spiels (nur das Spiel), Ratenbremse, Spielerzahl, Protokoll.
- Einstieg (Kopf): ginv_routes(), ginv_revoke(), ginv_base(), Route /game/<tok>; Programmtext in der ZIP (GINV_PY, zd_exec); ohne ZIP Ersatz ginv_routes
- Entscheide (Kopf): «Mensch gegen KI» und Spiel online (Besitzer 30.10.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `ginv_list`, `ginv_valid`, `ginv_find`, `ginv_create`, `ginv_revoke`, `ginv_base`, `ginv_url`, `ginv_note`, `ginv_players`, `ginv_state`, `ginv_target`, `_ginv_rate`, `_ginv_bad`, `ginv_routes`
- Routen: `/game/<tok>`, `/game/<tok>/`, `/game/<tok>/manifest.json`, `/game/<tok>/info`, `/game/<tok>/ws`, `/api/game_invite (POST)`, `/api/game_compare (POST)`
- wird überschrieben von: `ginv_base` → 556; `ginv_revoke` → 556; `ginv_routes` → 556, 579b; `ginv_state` → 556
- nutzt: 050_meldungen_push (tailscale_https_url); 110_netz_wlan (local_ip); 290_simulator_verbindung (sim_base)
- genutzt von: 4 Teilen
- Themen (CI): programm, spiele
- Tests: `werkzeuge/zusatzdaten_test.py`

### `350_simulator_link.py` · 180 Zeilen
Verbindung zum Simulator (Schleife).
- Einstieg (Kopf): follow_set(), SimLink (ruft SIM_REPLY_HOOKS aus 290)
- Funktionen: `follow_set`
- Klassen: `SimLink` (4 Methoden)
- wird überschrieben von: `SimLink.tick` → 639zzzzw_host_demo
- nutzt: 290_simulator_verbindung (_sim_get, sim_base, sim_cam_fps, sim_eco_now …); 180_ki_tierarten_helfer_tunnel (_sim_forget, _sim_token, sim_key_watch, tunnel_flush); 280_sms_sensoren_sturm_gps_solar (sens_clean, sens_event, sens_seen); 070_hardware_servos_licht (_mover_pose, light_set); 315_referenz_scan (refscan_start, refscan_stop); 635a_spieltest (spieltest_feed, spieltest_set); 020_einstellungen (move_camera); 030_zonen_anwesenheit_zeitplaene (sched_user_changed) · +15 Teile
- genutzt von: 9 Teilen
- Themen (CI): programm, simulator

### `355_simulator_tagebuch.py` · 92 Zeilen
Simulator-Tagebuch (alle Besuche im Simulator, Auswertung).
- Einstieg (Kopf): simdiary_read(), simdiary_poll(), simdiary_days()
- Funktionen: `simdiary_file`, `simdiary_poll`, `simdiary_read`, `simdiary_days`
- genutzt von: 4 Teilen
- Themen (CI): programm, simulator

### `360_daten_simulator_python.py` · 143 Zeilen
Ordner des früheren Basis-Simulators (sim_dir), SMS über einen LTE-Stick. 3.23: der alte Python-Simulator «MoveEye Sim · Basis» (SIM_ZIP_B64, Installieren / Starten auf dem Pi) ist entfernt.
- Einstieg (Kopf): sms_send(), sms_numbers(), sim_dir()
- Entscheide (Kopf): alter Python-Simulator ab 3.27.0 entfernt, nur der Ordner sim_dir bleibt (Besitzer 01.11.2026)
- Funktionen: `sim_dir`, `sens_has_pir`, `eco_fps_now`, `sms_numbers`, `_sms_mmcli`, `_sms_at`, `_sms_hilink`, `sms_send`
- nutzt: 110_netz_wlan (_run)
- genutzt von: 8 Teilen
- Themen (CI): programm, simulator
- Tests: Selbsttest `kopf_selftest` (583), `pnr_selftest` (639zzzzzzzzzzzzzf)

### `370_rueckmeldung_teilen_abschreckung.py` · 532 Zeilen
Rückmeldung, Teilen, Abschreckung, Gegensprechen.
- Einstieg (Kopf): talk_stop(), feedback_send(), brand_image()
- Funktionen: `_fb_file`, `feedback_send`, `_fb_shot_dir`, `_fb_shots_tidy`, `_fb_load`, `_fb_save`, `_fb_urls`, `_fb_host`, `_fb_req`, `feedback_flush`, `feedback_status`, `feedback_test`, `platform_model`, `feedback_loop`, `_font`, `brand_strip`, `brand_image`, `brand_jpg`, `jpg_without_exif`, `share_jpg`, `exif_gps_bytes`, `share_video`, `brand_video`, `talk_chunk`, `_talk_watch`, `talk_stop`
- Klassen: `Deterrence` (3 Methoden)
- wird überschrieben von: `Deterrence.check` → 639zzzzzg; `Deterrence.react` → 396
- nutzt: 250_klatschen_bluetooth_ton (out_cmd, out_selected, sound_play, sound_stop); 120_eigenes_wlan_uhr_ort (exif_gps, exif_read_gps); 375_gesichter_verpixeln (faces_blur_jpg, faces_blur_video); 050_meldungen_push (_hdr); 067_speicherkarte (cleanup_rm); 163a_status_led (led_event); 420_webzugang_aufnahmen (rec_dir); 500_web_seitenbau (app_icon_png) · +2 Teile
- genutzt von: 28 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/labor_feedback_test.py`

### `375_gesichter_verpixeln.py` · 307 Zeilen
Gesichter verpixeln beim Teilen (nur die geteilte Kopie, das Original bleibt).
- Einstieg (Kopf): faces_pixelate(), faces_blur_image(), faces_blur_jpg()
- Funktionen: `_faceblur_init`, `faceblur_there`, `_persons_find`, `faces_find`, `faces_pixelate`, `faces_blur_image`, `faces_blur_jpg`, `faces_blur_video`, `faceblur_selftest`
- Klassen: `BlurError` (1 Methoden)
- nutzt: 170_ki_personen (ai_model_paths); 420_webzugang_aufnahmen (rec_dir)
- genutzt von: 7 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/teilen_sperre_test.py` · Selbsttest `blur_fail_selftest` (395)

### `380_updates.py` · 243 Zeilen
Updates.
- Einstieg (Kopf): sig_ok(), update_unsigned_ok(), local_versions(), file_version()
- Entscheide (Kopf): nur signierte Versionen (ab 2.4.0); «Auch nicht signierte annehmen» höchstens 24 h
- Funktionen: `_restart_file`, `restart_est`, `restart_measure`, `_restart_mark`, `_ed25519_impl`, `_sig_msg`, `sig_ok`, `_installable`, `update_unsigned_ok`, `_vkey`, `file_version`, `file_notes`, `local_versions`, `_upd_source_ok`
- genutzt von: 10 Teilen
- Themen (CI): pidienst, programm, update
- Tests: `werkzeuge/demo_start_test.py`

### `390_protokoll_bedienermodus.py` · 1635 Zeilen
Protokoll, Bedienermodus, Pause, Update-Wächter.
- Einstieg (Kopf): update_check(), update_install(), update_restart(), start_guard(), self_test(), make_manifest(), UpdateWatcher
- Entscheide (Kopf): Veröffentlichtes nie neu bauen (Besitzer 07.12.2026); Update-Grösse bis 32 MiB ab 3.0.0 (UPD_MAX_BYTES)
- Funktionen: `log_dir`, `log_rotate`, `log_purge`, `log_archive`, `log_text_show`, `log_lines`, `status_line`, `preload_events`, `_pin_hash`, `lock_pin_ok`, `lock_snapshot`, `lock_restore`, `lock_info`, `lock_set`, `lock_allows`, `_upd_request`, `_upd_error`, `update_check`, `_verify_program`, `update_wait_reason`, `update_install`, `_close_fds_on_exec`, `_base_args`, `toolmode_on`, `toolmode_set`, `toolmode_state`, `rest_tick`, `pause_program`, `run_paused`, `_guard_file`, `safe_user`, `safe_held`, `safe_saved`, `safe_hold`, `health_ack`, `start_tell`, `_run_file`, `_run_write`, `run_guard_start`, `start_guard`, `update_restart`, `_selftest_data_dir`, `self_test`, `sim_manifest_check`, `make_manifest`, `manifest_refusals`, `sim_manifest_block`
- Klassen: `LogKeeper` (2 Methoden), `_SafeRedirect` (1 Methoden), `UpdateWatcher` (5 Methoden)
- wird überschrieben von: `rest_tick` → 639zzzzzzzzx, 639zzzzzzzzzzs_flipper; `run_guard_start` → 578; `self_test` → 557; `update_install` → 639u; `update_wait_reason` → 639zzzzzzzt_pi_claude
- nutzt: 380_updates (_ed25519_impl, _installable, _restart_mark, _sig_msg …); 040_speichern_passwort (apply_settings, pw_check, save_settings_now, settings_data …); 180_ki_tierarten_helfer_tunnel (_tun_pipe, _tun_take, tunnel_flush, tunnel_line); 050_meldungen_push (_b64u, _webpush_encrypt, webpush_supported); 140_autostart (beat, sd_notify, start_pointer_set); 300_werkzeuge_simulator3d (sim_anhang_url, sim_manifest_take, sim_manifest_verify); 397_zusatzdaten_nachladen (_zd_name_of, update_pick, zusatz_mitholen); 110_netz_wlan (qr_png, wifi_qr_text) · +13 Teile
- genutzt von: 53 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/pi_claude_test.py`, `werkzeuge/uebergabe_test.py`

### `395_code_pflege.py` · 401 Zeilen
Code-Pflege im Selbsttest – fehlende Übersetzungen (fr / it / rm), alte Einstellungen nur zum Übernehmen (MIGRATE_ONLY).
- Einstieg (Kopf): SELFTEST_EXTRA (jeder Teil hängt seine …_selftest an), i18n_missing()
- Entscheide (Kopf): Selbsttest bricht ab, wenn ein benutzter Text in fr / it / rm fehlt
- Funktionen: `i18n_used_keys`, `i18n_missing`, `i18n_selftest`, `migrate_only_selftest`, `log_quiet_selftest`, `log_lock_selftest`, `_st_no_remove`, `outbox_once_selftest`, `blur_fail_selftest`, `rec_delete_selftest`, `cleanup_stuck_selftest`, `hardware_loop_selftest`
- nutzt: 060_sicherung_schutz_klima (Notifier, _outbox_dir, _outbox_sent, outbox_add …); 220_zeitraffer (tl_cleanup, tl_dir, tl_photos); 370_rueckmeldung_teilen_abschreckung (share_jpg, share_video); 375_gesichter_verpixeln (BlurError, faces_blur_jpg); 420_webzugang_aufnahmen (LoopRecorder, loop_dir); 578_sicher (sx_rec_wipe, sx_wipe_text); 584_info_rueckmeldung (_fbx_jpg, fbx_shot_note); 012_zusatzdaten (zd_source) · +9 Teile
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `blur_fail_selftest`, `cleanup_stuck_selftest`, `dienst_selftest` (140), `hardware_loop_selftest`, `i18n_selftest`, `log_lock_selftest`, `log_quiet_selftest`, `migrate_only_selftest`, `outbox_once_selftest`, `rec_delete_selftest`

### `396_kopf_abschrecken_zielen.py` · 137 Zeilen
Abschrecken mit Ziel – beim Abschrecken (Licht, Blitzlicht, Sirene) dreht der Kopf Licht und Sirene zur Person oder zum Zelt (über den Kopf-Koordinator 162).
- Einstieg (Kopf): kopf_deter_target(), kopf_deter_aim()
- Funktionen: `kopf_deter_target`, `kopf_deter_aim`, `kopf_frame`, `light_alarm`, `siren_alarm`, `_deter_react_aim`, `kopf_deter_selftest`
- Einstellungen: `kopf_deter_aim`
- überschreibt: `Deterrence.react` (370); `kopf_frame` (162); `light_alarm` (162); `siren_alarm` (250)
- wird überschrieben von: `kopf_frame` → 546, 639zzzzzg; `light_alarm` → 639zzzzzg; `siren_alarm` → 599c, 639zzzzzg
- nutzt: 162_kopf_auto (kopf_frame, kopf_game_hand, kopf_may, kopf_pic_to_pan …); 070_hardware_servos_licht (light_alarm); 072_servo_planer (servo_pos); 250_klatschen_bluetooth_ton (siren_alarm); 317_platz (place_info); 370_rueckmeldung_teilen_abschreckung (Deterrence)
- Themen (CI): erkennung, programm
- Tests: Selbsttest `kopf_deter_selftest`

### `397_zusatzdaten_nachladen.py` · 281 Zeilen
Zusatzdaten nachladen (moveeye_daten_X_Y_Z.zip über die Update-Quelle holen, prüfen, einmal neu starten), alte Zusatzdateien aufräumen, Brücken-Version.
- Einstieg (Kopf): zusatz_start(), zusatz_holen(), update_pick(), UPD_BRIDGE
- Entscheide (Kopf): Brücke 3.0.2 bleibt für immer in versions.json (Besitzer 31.10.2026); Geräte suchen die ZIP neben der Programmdatei
- Funktionen: `_zd_name_of`, `_zd_fetch_bytes`, `_zd_check_bytes`, `_zd_save`, `zusatz_mitholen`, `_zd_restart_ok`, `zusatz_restart`, `_zd_entry_urls`, `zusatz_holen`, `zusatz_aufraeumen`, `zusatz_start`, `update_pick`, `zusatz_selftest`
- nutzt: 390_protokoll_bedienermodus (_base_args, _close_fds_on_exec, _upd_error, _upd_request); 012_zusatzdaten (zd_source); 040_speichern_passwort (save_settings_now); 250_klatschen_bluetooth_ton (sound_stop); 370_rueckmeldung_teilen_abschreckung (talk_stop); 380_updates (_vkey)
- genutzt von: 3 Teilen
- Themen (CI): pidienst, programm, update
- Tests: `werkzeuge/ablage_test.py`, `werkzeuge/update_uebergang_test.py` · Selbsttest `zusatz_selftest`

### `400_ausschalten.py` · 59 Zeilen
Pi ausschalten / neu starten.
- Einstieg (Kopf): power_action()
- Funktionen: `_power_cmd`, `power_action`
- nutzt: 040_speichern_passwort (save_settings_now); 110_netz_wlan (_run); 140_autostart (_is_root); 250_klatschen_bluetooth_ton (sound_stop)
- genutzt von: 7 Teilen
- Themen (CI): hardware, pidienst, programm

### `410_motionwatch_kern.py` · 1334 Zeilen
KERN: die Erkennungs-Schleife (Bewegung, Personen, Alarm).
- Einstieg (Kopf): MotionWatch (run, _run_loop, handle_recording, foreground, classify), alarm_note() + ALARM_NOTE_HOOKS (Beobachter der Alarm-Entscheide, 5.23.0)
- Entscheide (Kopf): Prüfstand vor und nach Änderungen an der Erkennung (CLAUDE.md «Prüfstand») die eigene Fahrt des Kopfs zum Feuer und zurück ist keine Bewegung und kein Regen (glut_turning), im Stand zählt alles sofort wieder (Besitzer 30.12.2026, Freigabe moveeye-4; Prüfung: werkzeuge/nachtstart_test.py)
- Funktionen: `alarm_note`, `lowlight_selftest`
- Klassen: `MotionWatch` (24 Methoden)
- wird überschrieben von: `MotionWatch._eco` → 639zzz; `MotionWatch._lowlight_decide` → 639zzt, 639zzz; `MotionWatch.foreground` → 639zzt, 639zzz; `MotionWatch.no_camera_frame` → 639u; `MotionWatch.track` → 416
- nutzt: 190_relais_wetter_tracker (AutoTuner, RelayManager, Tracker, WeatherAnalyzer …); 418_feste_fehlperson (animal_track_decide, fixp_animal_note, fixp_animal_of, fixp_draw …); 250_klatschen_bluetooth_ton (AudioMonitor, SoundEvents, bt_available, bt_keeper …); 060_sicherung_schutz_klima (Backup, EnvSensor, LensCheck, Notifier …); 030_zonen_anwesenheit_zeitplaene (PresenceMonitor, Scheduler, ZoneWatch, apply_privacy …); 162_kopf_auto (kopf_frame, kopf_motion_gain, kopf_track_blocked, kopf_wild_active …); 180_ki_tierarten_helfer_tunnel (AIDetector, alarm_track_begin, alarm_track_sample, species_for …); 120_eigenes_wlan_uhr_ort (gps_now, gps_tag_jpg, gps_tag_video, hotspot_password) · +46 Teile
- genutzt von: 8 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/almanach_test.py` · Selbsttest `cleanup_stuck_selftest` (395), `lowlight_selftest`

### `411_nebel_daemmerung.py` · 476 Zeilen
Nebel-Modus (Kontrast vor der KI anheben, Wärmebild zählt mehr, kein Sabotage-Alarm «Kamera verdreht» im Nebel) und strengere Dämmerung / Wind (Person erst nach 2–3 Treffern in Folge).
- Einstieg (Kopf): fog_twi_frame() (pro Bild: Nebel + Dämmerung), fog_on(), fog_ai_input(), fog_tamper_quiet(), strict_gate(), veh_light_veto()
- Funktionen: `fog_weather`, `fog_look`, `fog_decide`, `fog_frame`, `fog_on`, `fog_tamper_quiet`, `_fog_lut`, `fog_gray`, `fog_ai_input`, `picture_noise`, `twilight_decide`, `twilight_frame`, `wind_strong`, `strict_update`, `veh_light_veto`, `strict_gate`, `fog_twi_frame`, `fog_selftest`
- wird überschrieben von: `fog_twi_frame` → 639zzz
- nutzt: 060_sicherung_schutz_klima (TamperGuard, weather_day); 285_simwerte (sim_forecast, simval_live); 070_hardware_servos_licht (is_dark)
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `fog_selftest`

### `415_entfernung_gehtest.py` · 415 Zeilen
Entfernung und Richtung einer Person, Gehtest beim Einrichten.
- Einstieg (Kopf): walktest_start() / walktest_stop() / walktest_state(), walktest_feed(), person_dist_m(), person_dist_text(), erk_frame()
- Entscheide (Kopf): Entfernung und Gehtest beim Einrichten (Wunsch Besitzer, 2.98.13)
- Funktionen: `erk_vfov`, `person_dist_m`, `dist_round`, `_track_dist`, `_trend`, `erk_frame`, `erk_note_thermal`, `dist_overlay`, `person_dist_text`, `_walk_dir`, `walktest_on`, `walktest_start`, `walktest_stop`, `walktest_restore`, `_walk_beep`, `walktest_hit`, `walktest_feed`, `_walk_marks`, `_walktest_result`, `_walk_load`, `walktest_img`, `walktest_summary`, `walktest_state`, `walktest_draw`
- Einstellungen: `walktest_keep`
- wird überschrieben von: `erk_frame` → 546; `walktest_draw` → 639zzp, 639zzz, 639zzzzm
- nutzt: 162_kopf_auto (kopf_walk_follow, kopf_walk_lost_text, kopf_walk_where); 105_akku_sparen (batt_save_state, batt_save_text); 250_klatschen_bluetooth_ton (out_selected, sound_play); 135_schutz (protect_cancel_escalation); 190_relais_wetter_tracker (iou); 290_simulator_verbindung (cam_fov)
- genutzt von: 23 Teilen
- Themen (CI): alle (Kern)

### `416_verfolgung_parcours.py` · 626 Zeilen
Verfolgungs-Parcours des Simulators (Lektionen starten, Läufe speichern, A/B-Vergleich, Auto-Tuning nur als Vorschlag, mit / ohne Weitwinkel-Übergabe, Spiel «Entkomme der Kamera»), Vorausschauen beim Folgen, Kachel 🎯 in der Simulator-Zentrale.
- Einstieg (Kopf): parc_start(), parc_ab(), parc_tune() / parc_apply(), parc_game(), parc_hub() (Kachel 🎯), MotionWatch.track (Vorausschauen)
- Entscheide (Kopf): Verfolgungs-Parcours (Plan Besitzer 30.10.2026, docs/Verfolgungs_Parcours.md)
- Funktionen: `parc_params`, `parc_clip`, `parc_lead_shift`, `_track_lead`, `_parc_path`, `parc_runs`, `_parc_save`, `parc_run_by`, `_parc_short`, `_parc_one`, `_parc_thread`, `parc_start`, `_ab_params`, `parc_ab`, `parc_tune_cands`, `parc_tune`, `parc_apply`, `parc_ww`, `parc_game`, `parc_compare`, `parc_hub`, `simtask_busy`, `simtask_local`, `sim_hub`, `sim_hub_do`, `simhub_head`, `parc_selftest`
- überschreibt: `MotionWatch.track` (410); `sim_hub` (139); `sim_hub_do` (139); `simhub_head` (139); `simtask_busy` (141); `simtask_local` (147)
- wird überschrieben von: `sim_hub` → 579b, 591; `sim_hub_do` → 591; `simhub_head` → 579b, 591; `simtask_busy` → 579b; `simtask_local` → 579b
- nutzt: 139_makeover_simzentrale (sim_hub, sim_hub_do, simhub_head); 141_makeover_uebungen (sim_ready, simtask_busy, simtask_refuse); 290_simulator_verbindung (cam_fov, servo_half); 072_servo_planer (servo_pos); 147_simsperre (simtask_local); 163_weitwinkel (weit_sim_cam); 410_motionwatch_kern (MotionWatch)
- genutzt von: 1 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `parc_selftest`

### `417_groessen_check.py` · 180 Zeilen
Grössen-Prüfung – ist das Ding für seinen Platz im Bild gross genug für eine Person?
- Einstieg (Kopf): size_ok(), size_learn(), size_expected()
- Funktionen: `_size_bucket`, `size_learn`, `size_expected`, `size_ok`, `foot_selftest`, `thermal_maybe_selftest`
- nutzt: 232_waermebild_person (foot_decide, foot_estimate, thermal_ai_checked, thermal_person_check …); 230_waermebild (ThermalCam); 290_simulator_verbindung (cam_fov); 415_entfernung_gehtest (erk_vfov)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `foot_selftest`, `thermal_maybe_selftest`

### `418_feste_fehlperson.py` · 572 Zeilen
Feste Fehl-Personen lernen (ein Personen-Kasten, der sich über Minuten nicht bewegt = Gegenstand) und Tier vor Person (Spur-Klasse).
- Einstieg (Kopf): fixp_track(), fixp_veto(), fixp_filter_ai(), animal_track_decide(), fixp_routes() (/api/fixp), fixp_main_js()
- Entscheide (Kopf): nur ein Wärmebild, das es «nicht warm» sieht, macht eine feste Fehl-Person von selbst zum Gegenstand; ohne Wärmebild nur die Karte, sie bleibt Person (Entscheid Besitzer 31.10.2026)
- Funktionen: `fixp_reset`, `_fixp_ang`, `_fixp_match`, `_fixp_ov`, `_fixp_walked`, `_fixp_came`, `fixp_thermal_judge`, `_fixp_thermal`, `fixp_spot_step`, `fixp_new_spot`, `fixp_filter_ai`, `fixp_head_still`, `fixp_track`, `fixp_animal_note`, `fixp_animal_of`, `fixp_veto`, `animal_track_decide`, `_fixp_offer`, `fixp_state`, `fixp_answer`, `fixp_draw`, `fixp_routes`, `fixp_main_js`, `fixp_selftest`
- Routen: `/api/fixp (POST)`, `/api/fixp/pic/<oid>`
- nutzt: 030_zonen_anwesenheit_zeitplaene (sleep_project, zones_set); 232_waermebild_person (_ov, thermal_vehicle_step); 020_einstellungen (manual_active); 072_servo_planer (servo_pos_deg); 190_relais_wetter_tracker (iou); 290_simulator_verbindung (cam_fov)
- genutzt von: 5 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `fixp_selftest`, `fixp_tk_selftest` (599f)

### `418k_kriechende_nacht.py` · 248 Zeilen
Kriechende nachts – Voralarm «etwas Grosses am Boden», dann «Person?».
- Einstieg (Kopf): crawl_feed(), crawl_decide(), crawl_measure(), crawl_push()
- Entscheide (Kopf): Igel und Fuchs sind kleiner und wärmer; im Zweifel Person (Besitzer, Erkennungstest real-erk-e3 31.10.2026)
- Funktionen: `crawl_measure`, `crawl_decide`, `crawl_push`, `crawl_feed`, `crawl_selftest`
- wird überschrieben von: `crawl_push` → 639zzzzzg
- nutzt: 232_waermebild_person (_foot_night, _ov, foot_estimate); 415_entfernung_gehtest (dist_round, erk_vfov); 020_einstellungen (push_alert); 290_simulator_verbindung (cam_fov); 635b_push_kurz (push_kind)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `crawl_selftest`

### `418z_ki_zoom_weit.py` · 314 Zeilen
KI-Zoom für weite Bewegung (Reichweite im Wald).
- Einstieg (Kopf): ai_zoom_run(), zoom_far_feed(), zoom_pick() / zoom_accept(), ai_view() / ai_unscale()
- Funktionen: `ai_view`, `ai_full`, `ai_unscale`, `_zcell`, `zoom_far_feed`, `zoom_pick`, `zoom_tile`, `zoom_accept`, `ai_zoom_run`, `zoom_selftest`
- nutzt: 190_relais_wetter_tracker (iou)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `zoom_selftest`

### `420_webzugang_aufnahmen.py` · 725 Zeilen
Web-Zugang, Aufnahmen, Speicher, Bild für andere Programme.
- Einstieg (Kopf): rec_dir(), open_writer() / FfmpegWriter, LoopRecorder (LOOPREC), storage_info() / storage_set(), ext_token() / ext_links(), rtsp_start() / rtsp_stop(), ensure_cert(), install_service()
- Funktionen: `ensure_cert`, `_cert_python`, `service_text`, `install_service`, `_ffmpeg_enc_ok`, `_ffmpeg_hw_ok`, `_rec_enc_chosen`, `open_writer`, `_mounts`, `_dev_kind`, `_mount_of`, `storage_candidates`, `rec_limit_gb`, `storage_info`, `storage_apply`, `storage_set`, `loop_dir`, `loop_day`, `rtsp_wanted`, `ext_token`, `ext_new_token`, `ext_links`, `mediamtx_paths`, `_mediamtx_bin`, `rtsp_stop`, `rtsp_restart`, `rtsp_start`, `rtsp_watch`, `mem_info`, `rec_dir`
- Klassen: `_ExpiringSet` (2 Methoden), `FfmpegWriter` (5 Methoden), `LoopRecorder` (6 Methoden)
- wird überschrieben von: `LoopRecorder._clean` → 639zzzzw_host_demo; `ensure_cert` → 639zzzzzzzt_tailscale_zert; `storage_apply` → 639zzzzzzzu
- startet beim Laden: atexit `rtsp_stop`
- nutzt: 140_autostart (_unit_path, autostart_unit, beat, start_launcher_ensure …); 067_speicherkarte (cleanup_report, cleanup_rm); 110_netz_wlan (page_address); 430_pdf_bericht (parse_stamp); 440_zusatzkameras (_is_live)
- genutzt von: 34 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/aufnahme_codec_test.py`

### `425_zeitleiste.py` · 230 Zeilen
Zeitleiste der Nacht – alles einer Nacht auf einer Zeitachse (Aufnahmen, Nachrichten, Tiere, Alarme, Akku, Temperatur, Wetter).
- Einstieg (Kopf): timeline_build(), timeline_text(), timeline_window()
- Entscheide (Kopf): Zeitleiste der Nacht im Reiter Verlauf (Wunsch Besitzer, 2.98.14)
- Funktionen: `timeline_window`, `_tl_days`, `_tl_log`, `_tl_recordings`, `_tl_sightings`, `_tl_messages`, `_tl_series`, `timeline_build`, `timeline_text`
- wird überschrieben von: `timeline_build` → 559, 639zw
- nutzt: 060_sicherung_schutz_klima (climate_day, weather_day, wmo_text); 020_einstellungen (log_important); 065_nachrichten (msglog_list); 090_system_fern_sichtungen (sight_load); 190_relais_wetter_tracker (tr_trigger); 390_protokoll_bedienermodus (log_dir); 430_pdf_bericht (list_recordings)
- genutzt von: 8 Teilen
- Themen (CI): medien, programm

### `426_wochenbericht.py` · 225 Zeilen
Wochenbericht der Erkennung – einmal pro Woche ein Push mit dem Trend und einem Tipp.
- Einstieg (Kopf): weekrep_build(), weekrep_send(), weekrep_loop() (Thread), weekrep_tip()
- Entscheide (Kopf): einmal pro Woche ein Push, Standard Sonntag 18:00 (Wunsch Besitzer, 2.98.14)
- Funktionen: `_wr_recs`, `_wr_tests`, `_wr_sim`, `_wr_msgs`, `_wr_trend`, `weekrep_build`, `weekrep_simweek`, `weekrep_tip`, `weekrep_send`, `weekrep_due`, `weekrep_loop`, `verlauf_selftest`
- startet beim Laden: Thread `weekrep_loop`
- nutzt: 425_zeitleiste (timeline_build, timeline_text, timeline_window); 430_pdf_bericht (_read_sidecar, fa_suggestions, parse_stamp); 060_sicherung_schutz_klima (Notifier); 065_nachrichten (msglog_list); 142_makeover_statistik_demo (simdiary_stats); 190_relais_wetter_tracker (tr_trigger); 355_simulator_tagebuch (simdiary_read); 375_gesichter_verpixeln (faceblur_selftest) · +1 Teile
- genutzt von: 4 Teilen
- Themen (CI): medien, programm

### `430_pdf_bericht.py` · 809 Zeilen
PDF-Bericht.
- Einstieg (Kopf): list_recordings(), rec_path(), rec_meta(), rec_report_pdf() (MiniPDF), rec_set_false() / fa_suggestions(), rec_zip(), rec_delete()
- Entscheide (Kopf): Zeitraffer: Videos immer, Einzelbilder nur mit dem Filter «Zeitraffer → Fotos» (Besitzer, 4.17.1)
- Funktionen: `_report_jpg`, `_report_log`, `rec_report_pdf`, `rec_path`, `parse_stamp`, `_read_sidecar`, `rec_meta`, `_parse_day`, `rec_oldest`, `rec_pano_kind`, `list_recordings`, `_write_sidecar`, `rec_set_false`, `fa_suggestions`, `fa_apply`, `rec_set_fav`, `rec_clean_tmp`, `rec_zip`, `_scan_events`, `rec_stats`, `rec_thumb`, `_cache_path`, `_transcode`, `rec_play_state`, `rec_purge_extras`, `rec_delete`
- Klassen: `MiniPDF` (8 Methoden)
- wird überschrieben von: `list_recordings` → 559; `rec_set_false` → 639zy
- nutzt: 030_zonen_anwesenheit_zeitplaene (sched_user_changed, schedule_active, schedule_window_contains); 120_eigenes_wlan_uhr_ort (places_assign, rec_gps); 220_zeitraffer (tl_dir, tl_path); 420_webzugang_aufnahmen (rec_dir, rec_limit_gb); 067_speicherkarte (cleanup_rm); 280_sms_sensoren_sturm_gps_solar (osm_link); 390_protokoll_bedienermodus (log_dir); 440_zusatzkameras (_is_live)
- genutzt von: 21 Teilen
- Themen (CI): medien, programm
- Tests: Selbsttest `rec_delete_selftest` (395)

### `440_zusatzkameras.py` · 424 Zeilen
zusätzliche Kameras.
- Einstieg (Kopf): ExtraCam, CAMS, cams_apply(), cams_status(), cams_add() / cams_remove(), cams_dedupe(), WATCH_REF, cam_name()
- Entscheide (Kopf): jede Kamera drehbar / spiegelbar (Besitzer 28.11.2026, 639zzzzzzd); Zusatzkamera pausieren + umbenennen, Pause bleibt nach Neustart (Besitzer 19.12.2026, Codewort; 639zzzzzzzzzzzzzc)
- Funktionen: `_is_live`, `_pi_cams_c`, `cam_sensor`, `cams_on`, `cam_name`, `cam_auto_sensor`, `cam_main_sensors`, `cam_own_settings`, `cams_dedupe`, `cams_apply`, `cams_status`, `cams_add`, `cams_remove`, `cams_close_all`
- Klassen: `ExtraCam` (9 Methoden)
- wird überschrieben von: `ExtraCam._process` → 639zzi, 639zzzzzzw; `cams_status` → 639zv, 639zzi
- startet beim Laden: atexit `cams_close_all`
- nutzt: 200_erkennung_videoquellen (_pi_cams, _v4l_internal, cam_turn_frame, cam_turn_get …); 120_eigenes_wlan_uhr_ort (gps_tag_jpg); 163_weitwinkel (weit_cam_turning); 210_demo (open_source); 390_protokoll_bedienermodus (toolmode_on); 420_webzugang_aufnahmen (open_writer); 639zw_weit_wache (weit_ki_frame); 639zzi_kamerawahl (kw_usb_cams) · +1 Teile
- genutzt von: 17 Teilen
- Themen (CI): programm, wandern

### `450_web_gemeinsam.py` · 252 Zeilen
Web: gemeinsames Aussehen (CSS), Bluetooth-Teil.
- Einstieg (Kopf): BASE_CSS (/*BASECSS*/), BT_JS
- Themen (CI): alle (Kern)

### `460_web_werkzeugseite.py` · 1105 Zeilen
Web: Seite Werkzeuge.
- Einstieg (Kopf): TOOLS_PAGE
- Entscheide (Kopf): eine Stelle pro Einstellung, hier nur «→ …» (Besitzer 06.12.2026, Menü-Umbau); ein Werkzeug öffnet in der Hülle MWFX.level (Besitzer 09.12.2026, «alle Untermenüs wie Radio»)
- Themen (CI): programm, web

### `470_web_simulatorseite.py` · 1637 Zeilen
Web: Seite Simulator.
- Einstieg (Kopf): SIM_PAGE, NAV_ITEMS / NAV_SUB / NAV_OF, nav_html(), PWA_HEAD, ui_seed_script(), SIMMAP_JS
- Entscheide (Kopf): keine eigene Klapp-Ebene für eine oder zwei Einstellungen (Besitzer, 3.88)
- Funktionen: `nav_html`, `ui_seed_script`
- wird überschrieben von: `nav_html` → 639zzo, 639zzzc, 639zzzi_favoriten
- genutzt von: 5 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/claude_zeigen_test.py`

### `480_daten_app_symbole.py` · 4383 Zeilen
Daten: App-Symbole (PNG).
- Einstieg (Kopf): APP_ICONS_PNG
- Themen (CI): programm, web

### `490_daten_simulator_symbole.py` · 19 Zeilen
Daten: Symbole der Simulatoren.
- Einstieg (Kopf): SIM_ICONS_PNG, APP_ICONS_ANIM
- Themen (CI): programm, simulator, web

### `500_web_seitenbau.py` · 132 Zeilen
Web: App-Symbol, Seiten zusammensetzen.
- Einstieg (Kopf): app_icon_png(), app_manifest(), app_title(), apple_icon_link(), host_variant()
- Funktionen: `app_icon_id`, `host_variant`, `app_title`, `app_icon_png`, `apple_icon_href`, `apple_icon_link`, `apple_icon_selftest`, `app_manifest`
- nutzt: 090_system_fern_sichtungen (is_remote_ip)
- genutzt von: 13 Teilen
- Themen (CI): alle (Kern)
- Tests: Selbsttest `apple_icon_selftest`, `ps5src_selftest` (639zzzzzzzzxq)

### `510_web_kopf_alarm.py` · 825 Zeilen
Web: Service Worker, Kopf, Alarm, gemeinsames JavaScript.
- Einstieg (Kopf): render_page(), PAGE_FILTERS (spätere Teile hängen fn(html, active, page) an), i18n_loader(), HEADER_JS, ALERT_JS, COMMON_JS, _pf_puls() / PULS_CSS / PULS_JS (Puls unter der Versionsnummer, window.MWP)
- Entscheide (Kopf): Phase 2 «Erweitern über Listen statt Hüllen-Ketten»: render_page über PAGE_FILTERS (Besitzer, Phase 2, Paket P8b) Puls auf jeder Seite mit Versionsnummer (Besitzer 27.12.2026, haupt-35; zuerst nur Startseite, haupt-26): schlägt nur mit einer guten Antwort, 3 s ohne Daten orange und still, 8 s rot und flach mit Sekunden; Seiten ohne /api/state fragen /api/version jede Sekunde (nur sichtbar, eine aufs Mal, Zeitlimit 6 s); Vollbild-Spiele ohne Kopf bleiben ohne
- Funktionen: `i18n_loader`, `i18n_js`, `_pf_puls`, `render_page`, `_render_page_own`
- trägt ein: `PAGE_FILTERS` ← `_pf_puls`
- nutzt: 500_web_seitenbau (app_icon_id, app_title, apple_icon_link, host_variant); 470_web_simulatorseite (nav_html, ui_seed_script); 138_makeover_design (makeover_head); 144_logo_schriftzug (wordmark_h1); 515_web_guide (guide_js)
- genutzt von: 71 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/puls_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/seiten_gleich_test.py`

### `515_web_guide.py` · 254 Zeilen
Guide – Erklärungen beim ersten Öffnen, Markierungen «neu / noch nie geöffnet» (2.98.9).
- Einstieg (Kopf): GUIDE_TIPS, guide_js(), guide_tip_for(), guide_mark_seen(), guide_seen()
- Entscheide (Kopf): Karten «Tipps & Tricks» ausblendbar (Besitzer 07.12.2026)
- Funktionen: `guide_seen`, `guide_level`, `guide_tip_for`, `guide_mark_seen`, `guide_js`
- Einstellungen: `web_ui`
- nutzt: 516_web_guide2 (g2_page_key)
- genutzt von: 3 Teilen
- Themen (CI): programm, web

### `516_web_guide2.py` · 838 Zeilen
Web: Guide 2 – Einrichtung schnell / ausgiebig, Rundgänge mit Sprechblasen, Einfach/Experte pro Seite, «Tipps & Tricks», «?» bei Einstellungen, Tipp des Tages, Werkseinstellungen (Skript /g2/ui.js für alle Seiten).
- Einstieg (Kopf): G2_JS (Skript /g2/ui.js), g2_js(), G2_TOURS, g2_page_key()
- Entscheide (Kopf): Tipps-Karten ausblendbar (Besitzer 07.12.2026); keine Karte auf Live, Tipps unter «?» (Besitzer 30.11.2026)
- Funktionen: `g2_page_key`, `g2_js`
- wird überschrieben von: `g2_js` → 589
- nutzt: 586_guide2 (g2_help)
- genutzt von: 3 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/tipps_ausblenden_test.py`

### `520_web_seiten_kameras_zonen_tagebuch.py` · 850 Zeilen
Web: Kameras, Zonen, Tagebuch, Gast, Protokoll.
- Einstieg (Kopf): CAMS_PAGE, ZONES_PAGE, DIARY_PAGE, GUEST_PAGE, LOG_PAGE
- Entscheide (Kopf): Vorschauen als Einzelbilder (~2 / s) statt Dauerstrom (Besitzer, 3.55.2)
- Themen (CI): erkennung, programm, simulator, web
- Tests: `werkzeuge/protokoll_aeltere_test.py`

### `522_web_nachrichten.py` · 123 Zeilen
Web-Seite «Nachrichten» (Reiter Verlauf) – die Push-Nachrichten in einer Liste.
- Einstieg (Kopf): MSG_PAGE
- Entscheide (Kopf): eigenes Menü für die ntfy-Nachrichten (Wunsch Besitzer, 2.98.13)
- Themen (CI): programm, push, web

### `523_web_zeitleiste.py` · 364 Zeilen
Web-Seite «Zeitleiste» (Reiter Verlauf) – eine Nacht auf einer Zeitachse, dazu der Wochenbericht.
- Einstieg (Kopf): timeline_routes() (/timeline, /api/timeline, /api/weekreport; Aufruf in 550), TL_PAGE, tl_page_html()
- Entscheide (Kopf): Zeitleiste der Nacht, Handy zuerst (Wunsch Besitzer, 2.98.14)
- Funktionen: `tl_page_html`, `timeline_routes`
- Routen: `/timeline`, `/api/timeline`, `/api/weekreport (POST)`
- nutzt: 426_wochenbericht (weekrep_build, weekrep_send); 425_zeitleiste (timeline_build)
- genutzt von: 1 Teilen
- Themen (CI): medien, programm, web

### `525_web_mehr_seite.py` · 112 Zeilen
Seite «Mehr» (2.98.0) – Anleitung, Spielecke, Werkzeuge, Gäste-Infoseite, Almanach, Rückmeldung.
- Einstieg (Kopf): MORE_PAGE, more_page(), main_tab_page()
- Entscheide (Kopf): «Tipps & Tricks» und «Gehtest» weg von Live (Besitzer 30.11.2026); Verweis «Gehtest» weg aus Mehr (Besitzer 21.12.2026, nur noch Einst. › Erkennung); «Einrichtung» und «Werkseinstellungen» nach Einstellungen → System & Updates (Besitzer, 3.88 Klar Stufe 1)
- Funktionen: `more_page`, `main_tab_page`
- nutzt: 639zzzb_klar (more_grouped)
- genutzt von: 3 Teilen
- Themen (CI): programm, web

### `530_web_hauptseite.py` · 4839 Zeilen
Web: Hauptseite.
- Einstieg (Kopf): WEB_PAGE (Hauptseite; 5.1.1: meldet MWBAU «seite» auf Einstellungen / Schutz – gebaut + erster Zustand gemalt, 639zzzzzzzzzzz; Seiten-Tempo 18.12.2026: build() fragt /api/triggers, /api/schedule, /api/ui_simple gleichzeitig – preJson()), SIMTOOLS_JS, SIMTUN_JS
- Entscheide (Kopf): Puls (Besitzer 26.12.2026, haupt-26): Linie unter der Versionsnummer und Punkt bei LIVE schlagen nur mit einer guten Antwort von /api/state (MWP.frag = refresh); der Puls selbst steht seit 5.41.0 im gemeinsamen Kopf (510) · Powermodus in Akku & Strom › Stromsparen, Autostart in System & Updates › Pi-System (Besitzer 26.12.2026 «Umziehen», tabsArrange; Test: verbindung_test.py) · 5.12.0 Ruhige Anzeige (Besitzer 20.12.2026, Codewort): Schnellschalter grau an ihrem Platz (QS_GONE / QS_WHY / qsSteady), Chips oben erst nach 10 s weg (CHIP_HOLD_MS) – wörtlich in 639zzzzzzzzzzzzzg eine oder zwei Einstellungen ohne eigene Klapp-Ebene (Besitzer, 3.88); «Einrichtung · Hilfe» und «System» aus Mehr hierher (Besitzer, 3.88 Klar Stufe 1) 5.1.0 (Besitzer 16.12.2026 23:47, Codewort, Entfernen A–G freigegeben): weg sind ☰ Schnell «▶ Einstellungsbereich», Chip «⚙ Einstellungs- bereich», #btn-side / #side-open / #side-close (der Bereich selbst bleibt, Rechte wie bisher), Chips «🎮 Bedienelemente» / «🧪 Simulator- Steuerung» auf Schutz / Einstellungen, toter Ersatz (Hell/Dunkel, Sprache, Kopfzeile, alte Häkchen-Liste), Karte «Ereignisprotokoll (wichtig)» (Protokoll bleibt unter Verlauf › Log), Chip «⛺ Camping / Schutz», Live «⚙ Einstellungen» unter dem Stick (#set-foot); «◫ Ansicht der Live-Seite …» bleibt; «Schnell» nur mit Inhalt
- Themen (CI): programm, web
- Tests: `werkzeuge/direktlink_langsam_test.py`, `werkzeuge/kopf_chip_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/seiten_tempo_test.py`, `werkzeuge/sicherheit_karte_test.py`

### `531a_web_push_karten.py` · 290 Zeilen
Web-Seite «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert) – baut die Felder des Abschnitts Benachrichtigungen um (530 ruft pushPanel).
- Einstieg (Kopf): PUSH_CARDS_JS (pushPanel, in WEB_PAGE eingesetzt)
- Entscheide (Kopf): Push-Abschnitt als schlanke Karten (Wunsch Besitzer 30.10.2026); eine Stelle pro Einstellung, nur aktive Dienste offen (Besitzer 06.12.2026, Menü-Umbau)
- Themen (CI): karte, programm, push, web
- Tests: `werkzeuge/menue_faustregel_test.py`, `werkzeuge/menue_gruppen_test.py`, `werkzeuge/ntfy_themen_test.py`, `werkzeuge/push_pause_test.py`

### `535_web_erkennung.py` · 128 Zeilen
Webseite: Gehtest (Live und Schutz), Akku-Sparen auf der Schutz-Seite.
- Einstieg (Kopf): WALKTEST_JS (in WEB_PAGE eingesetzt), WALKTEST_DE
- Entscheide (Kopf): Gehtest-Karte nicht mehr auf Live, Zeile unter Einstellungen › Erkennung (Besitzer 30.11.2026)
- Themen (CI): erkennung, programm, web

### `536_web_live_ansicht.py` · 734 Zeilen
Live-Seite neu angeordnet: Hoch- / Querformat, Bild immer ganz sichtbar, «Ansicht» (Vorlagen, Bildgrösse, Lieblingsknöpfe, Karten, Bearbeiten).
- Einstieg (Kopf): LIVE_VIEW_JS (in WEB_PAGE eingesetzt), live_has_head()
- Entscheide (Kopf): Live ordnet sich nach dem Fensterformat (Wunsch Besitzer, 2.98.26); ein Bearbeiten-Modus (Wunsch Besitzer, 2.98.29)
- Funktionen: `live_has_head`
- nutzt: 340_spiele_seiten (sim_live)
- genutzt von: 11 Teilen
- Themen (CI): erkennung, programm, web
- Tests: `werkzeuge/joystick_klappen_test.py`

### `537_web_platz.py` · 455 Zeilen
Webseite «Platz einrichten» (/place), die Karte auf der Schutz-Seite, das Angebot nach dem Hinstellen und «Blickwinkel der Kamera» in den Einstellungen.
- Einstieg (Kopf): place_routes() (/place, /api/place, /api/camfov), place_page(), PLACE_PAGE, PLACE_MAIN_JS (18.12.2026: meldet MWBAU «pl» auf Schutz, 639zzzzzzzzzzz)
- Funktionen: `_place_de`, `place_page`, `_place_main_js`, `place_routes`
- Routen: `/place`, `/api/place (POST)`, `/place/file/<fn>`, `/api/camfov (POST)`
- nutzt: 317_platz (_place_load, place_apply, place_clear, place_dir …); 318_blickwinkel (cam_fov_list, cam_fov_selftest, cam_fov_set)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm, web
- Tests: Selbsttest `cam_fov_selftest` (318), `place_selftest` (317)

### `538_web_controller_ansicht.py` · 465 Zeilen
Web: «Controller-Ansicht» der Live-Seite für Handy und Tablet (Live-Bild + Simulator-Bild, Game-Controller, Gesten).
- Einstieg (Kopf): PADVIEW_JS (in WEB_PAGE eingesetzt); Listen für spätere Teile: window.pvExtra(id, q, first) (Knopf der Leiste), window.pvPadHook(fn) (fn() true = gpTick ruht, mwPadOwn true), window.pvBar() (639zzzzzzzzxq «🎮 An PS5»); window.pvPadSkip(fn) (fn(gamepad) true = dieser Controller gehört dem anderen Teil), window.pvHelpHook(fn) (fn(HELP) true = eigene Tastenhilfe), window.pvMenuHook(fn) (fn(MN, E, T)), window.pvAct(id) / pvOk(id) (639zzzzzzzzxt)
- Entscheide (Kopf): Vollbild-Ansicht für Handy und Tablet, nur Web (Wunsch Besitzer 29.10.2026); Knopf «🎮 An PS5» + virtueller Controller als einzige Ausnahme am Live-Reiter (Besitzer 20.12.2026)
- Themen (CI): erkennung, hardware, programm, web

### `539_web_ausloeser.py` · 198 Zeilen
«Auslöser» – ein Mensch steuert die Kamera und drückt ab (Fadenkreuz, runder Knopf, R2, Test-Postfach).
- Einstieg (Kopf): shut_feed(), shut_alarm(), SHUT_JS (in WEB_PAGE eingesetzt)
- Entscheide (Kopf): ein Mensch steuert die Kamera («Team gegen MoveEye», Wunsch Besitzer 30.10.2026)
- Funktionen: `shut_feed`, `shut_alarm`
- nutzt: 065_nachrichten (msglog_add); 070_hardware_servos_licht (light_alarm); 141_makeover_uebungen (sandbox_add); 290_simulator_verbindung (_sim_get)
- genutzt von: 1 Teilen
- Themen (CI): programm, web

### `539a_sim_horror.py` · 54 Zeilen
Bergtal · Horror-Modus des 3D-Simulators – seine «Aufnahmen» kommen in den Verlauf (Nachrichten, als Test).
- Einstieg (Kopf): horror_feed(), horror_rec(), HORROR
- Entscheide (Kopf): Aufnahmen des Horror-Modus «Das Hospiz» in den Verlauf (Wunsch Besitzer 31.10.2026)
- Funktionen: `horror_feed`, `horror_rec`
- nutzt: 065_nachrichten (msglog_add); 290_simulator_verbindung (_sim_get)
- genutzt von: 1 Teilen
- Themen (CI): programm, simulator

### `540_web_anleitung_aufnahmen.py` · 1356 Zeilen
Web: Anleitung, Aufnahmen.
- Einstieg (Kopf): HELP_PAGE (5.1.1: meldet MWBAU «seite», wenn die Anleitung gebaut ist, 639zzzzzzzzzzz), REC_PAGE, web_schema() (Seiten-Tempo 18.12.2026: web_texts() einmal pro Aufruf, nicht pro Abschnitt), web_specs(), set_cfg(), SETTING_MOVED (verschobene Einstellung: nur Hinweis, 4.90.1)
- Entscheide (Kopf): Anleitung nachgeführt (Besitzer 15.12.2026): Akku = Geekworm X1206 V2.0, UPS HAT nur ältere Geräte; Einrichtung über werkzeuge/einrichten.sh + docs/Einrichtung_Raspberry_Pi.md statt pip; «Mehr» nur Beispiele + «und weitere»; keine «(ab X.Y.Z)»-Vermerke
- Funktionen: `web_specs`, `schema_for_admin`, `web_schema`, `set_cfg`, `_set_cfg_sim`
- wird überschrieben von: `set_cfg` → 639zzp; `web_schema` → 639c, 639zzzzzzzzz
- nutzt: 030_zonen_anwesenheit_zeitplaene (sched_user_changed, web_texts); 130_scharf_profile_modi (simple_hidden); 141_makeover_uebungen (sim_ready); 390_protokoll_bedienermodus (safe_user); 545_simulator_updates (simupd_push)
- genutzt von: 14 Teilen
- Themen (CI): medien, programm, web
- Tests: `werkzeuge/sicherheit_karte_test.py`

### `541_web_servo.py` · 392 Zeilen
Webseite «Servos» (/servo): Not-Aus / Freigeben, wer den Kopf steuert, Teach-in-Positionen, Diagnose mit Export; dazu Not-Aus und «wer steuert» auf der Live-Seite und der Eintrag unter Mehr → Werkzeuge.
- Einstieg (Kopf): servo_routes() (/servo, /api/servo, /api/servo/export), servo_client(), servo_api_op(), SERVO_PAGE, servo_live_js()
- Entscheide (Kopf): eine Seite für die Servos, Handy zuerst (Wunsch Besitzer, 2.98.35)
- Funktionen: `servo_client`, `servo_client_state`, `servo_page`, `servo_live_js`, `servo_api_op`, `servo_routes`
- Routen: `/servo`, `/api/servo (POST)`, `/api/servo/export`
- wird überschrieben von: `servo_client_state` → 639zzzt; `servo_routes` → 557, 639zzzzzx
- nutzt: 072_servo_planer (servo_blocked, servo_blocked_text, servo_driver, servo_estop …); 076_teach_punkte (teach_add, teach_edit, teach_from_place, teach_goto …); 074_servo_diagnose (servo_diag_clear_faults, servo_diag_export, servo_diag_service_done, servo_diag_state)
- genutzt von: 9 Teilen
- Themen (CI): hardware, programm, web
- Tests: `werkzeuge/joystick_klappen_test.py`

### `542_web_padmap.py` · 232 Zeilen
EIN Controller-Konzept (MWPad): dieselbe Belegung des Game-Controllers für die Controller-Ansicht (538), die Simulator-Seite, das Handy-Spiel und den 3D-Simulator.
- Einstieg (Kopf): PADMAP_JS (MWPad, in WEB_PAGE und SIM_PAGE eingesetzt)
- Entscheide (Kopf): einheitliches Controller-Konzept (Wunsch Besitzer 30.10.2026)
- Funktionen: `_padmap_inject`, `padmap_selftest`
- Themen (CI): hardware, programm, web
- Tests: Selbsttest `kihilfe_selftest` (546), `padmap_selftest`

### `543_web_spiel_waechter.py` · 80 Zeilen
«Wächter-Werkzeuge» der Wächter an MoveEye im Spiel des 3D-Simulators (Energie, Licht, Sirene, Scan, Zoom, Hinweis-Marken).
- Einstieg (Kopf): WAECHTER_JS (in WEB_PAGE eingesetzt)
- Entscheide (Kopf): Wächter-Werkzeuge mit Kosten (Spielkonzept Besitzer 30.10.2026)
- Themen (CI): erkennung, programm, spiele, web

### `544_web_spiel_online.py` · 141 Zeilen
Web: auf der Seite Simulator in der Karte «Spiel» – «Mensch gegen KI» (Start, Stand, Ergebnis) und «Online über das WLAN hinaus» (Einladungslink mit QR-Code, Ablauf, Zurückziehen, Protokoll).
- Einstieg (Kopf): GONL_JS (in SIM_PAGE eingesetzt), GONL_DE, DEMO_BLOCK
- Themen (CI): programm, spiele, web

### `545_simulator_updates.py` · 209 Zeilen
Simulator-Updates: ein Besitzer (die Einstellung «Neue Versionen» des Simulators), MoveEye zeigt und stellt sie.
- Einstieg (Kopf): simupd_sync(), simupd_mode(), simupd_push(), SIM_MIN
- Entscheide (Kopf): Simulator-Updates gehören der Einstellung «Neue Versionen» des Simulators (2.98.13); drei Spuren mit eigener Nummer (Besitzer 03.11.2026, bis zum Zusammenführen)
- Funktionen: `simupd_mode`, `simupd_push`, `simupd_sync`, `versionen_selftest`, `sim_manifest_selftest`
- nutzt: 300_werkzeuge_simulator3d (sim3d_path, sim_anhang_url, sim_manifest_take, sim_vkey …); 380_updates (_ed25519_impl, _sig_msg, _vkey); 141_makeover_uebungen (sim_ready)
- genutzt von: 2 Teilen
- Themen (CI): programm, simulator, update
- Tests: `werkzeuge/versionen_spuren_test.py` · Selbsttest `sim_manifest_selftest`, `versionen_selftest`

### `546_web_ki_hilfe.py` · 274 Zeilen
«KI-Hilfe» für den Menschen am Auslöser (KI-Rahmen, KI zielt, KI-Autopilot) – Live-Seite, Controller-Ansicht, Kopf folgt, Runde «mit KI-Hilfe».
- Einstieg (Kopf): kihilfe_mode(), kihilfe_follow(), kihilfe_frame(), kihilfe_api(), KIH_JS (in WEB_PAGE eingesetzt)
- Entscheide (Kopf): KI-Hilfe für die Wächter in «Team gegen MoveEye» (Wunsch Besitzer 30.10.2026)
- Funktionen: `kihilfe_mode`, `kihilfe_follow`, `kihilfe_clean_stream`, `_kihilfe_human`, `kihilfe_frame`, `kihilfe_api`, `erk_frame`, `kopf_frame`, `kihilfe_selftest`
- überschreibt: `erk_frame` (415); `kopf_frame` (396)
- wird überschrieben von: `kopf_frame` → 639zzzzzg
- nutzt: 162_kopf_auto (kopf_frame, kopf_game_hand, kopf_may, kopf_track_blocked); 020_einstellungen (manual_active); 340_spiele_seiten (sim_game); 415_entfernung_gehtest (erk_frame)
- genutzt von: 3 Teilen
- Themen (CI): erkennung, programm, web
- Tests: Selbsttest `kihilfe_selftest`

### `547_web_benutzer.py` · 101 Zeilen
Web-Karte «Benutzer» (Einstellungen → Sicherheit): Rollen Kind / Freund / Familie / Nur ansehen / Eigene Rechte, Zeitfenster, Ablaufdatum, Push pro Benutzer, «Handy verknüpfen» (QR) und Geräte pro Benutzer.
- Einstieg (Kopf): USERS_JS (in WEB_PAGE eingesetzt)
- Themen (CI): programm, rechte, web

### `548_web_ki_waechter.py` · 95 Zeilen
Web: «🤖 MoveEye als KI-Wächter» in der Karte «Spiel» der Seite Simulator (Schalter, Liste «gegen die KI») und das Simulator-Fenster ohne Einblendungen.
- Einstieg (Kopf): KIG_JS (in SIM_PAGE eingesetzt), KIG_KEYS
- Entscheide (Kopf): «MoveEye überwacht automatisch» in Online-Spielen (Wunsch Besitzer 30.10.2026)
- Themen (CI): erkennung, programm, web

### `549_web_sim_kompakt.py` · 570 Zeilen
Live-Seite «Sim-Kompakt»: mit verbundenem Simulator das Simulator-Bild gross, die Kamera als Bild im Bild (antippen = tauschen), darunter Kopf- und Rover-Stick am Rand und die Simulator-Kacheln dazwischen.
- Einstieg (Kopf): SIMKOMPAKT_JS (in WEB_PAGE eingesetzt)
- Entscheide (Kopf): Sim-Kompakt (Wunsch Besitzer 30.10.2026); Bild im Bild, Variante C des Besitzers (2.98.53)
- Themen (CI): programm, simulator, web

### `550_web_server.py` · 3463 Zeilen
Web: der Server (alle Adressen).
- Einstieg (Kopf): WebStream.start() (alle Adressen), ROUTE_HOOKS (spätere Teile hängen ihre Routen ein), web_serve(), web_make_server()
- Entscheide (Kopf): Web-Wächter (Besitzer 01.12.2026, «zwei- bis dreimal nicht erreichbar»); Routen über die Liste ROUTE_HOOKS statt Hüllen (Phase 2, P8a)
- Funktionen: `web_make_server`, `web_serve`
- Klassen: `WebStream` (5 Methoden)
- Routen: `/api/seclogin`, `/api/trusted (POST)`, `/api/species (POST)`, `/api/sim (POST)`, `/api/qs (POST)`, `/api/simtest (POST)`, `/p/<key>/`, `/p/<key>/join (POST)`, `/p/<key>/s`, `/p/<key>/a (POST)`, `/p/<key>/g/<game>/`, `/p/<key>/g/<game>/<path:fn>`, `/api/usb`, `/api/dataset.zip`, `/almanach`, `/almanach/`, `/api/refscan (POST)`, `/refscan`, `/refscan/file/<path:fp>`, `/api/helper (POST)`, `/info`, `/info/`, `/info/ask (POST)`, `/api/info (POST)`, `/nt/`, `/nt/walk/`, `/nt/walk/points`, `/nt/walk/point (POST)`, `/nt/ping`, `/nt/down`, `/nt/up (POST)`, `/nt/report (POST)`, `/api/nettest (POST)`, `/tv/<key>/`, `/tv/<key>/data`, `/tv/<key>/view.jpg`, `/api/tv (POST)`, `/spiele`, `/spiele/`, `/spiele/g/<game>/` … (+187)
- wird überschrieben von: `WebStream._serve` → 639zzzzw_host_demo
- nutzt: 180_ki_tierarten_helfer_tunnel (_tun_drop, alarm_tracks_list, alarm_tracks_load, dset_run …); 300_werkzeuge_simulator3d (diag_zip, focus_value, net_known_set, net_scan …); 250_klatschen_bluetooth_ton (bt_available, bt_connect, bt_disconnect, bt_scan …); 340_spiele_seiten (games_file, games_inject_back, games_install, games_installed_version …); 150_zweites_wlan_tv_netzcheck (dual_roles, dual_set, nettest_open, nettest_report …); 390_protokoll_bedienermodus (health_ack, lock_allows, lock_info, lock_set …); 430_pdf_bericht (_cache_path, fa_apply, fa_suggestions, list_recordings …); 090_system_fern_sichtungen (diary_action, diary_dir, diary_items, diary_ohne_zip …) · +86 Teile
- genutzt von: 4 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/routen_gleich_test.py`, `werkzeuge/state_haenger_test.py`

### `551_uebersetzungen_szenen.py` · 54 Zeilen
Namen der Simulator-Szenen in allen Sprachen (der Simulator schickt ab 3D-4.x zu jeder Szene «en» mit; Teile 139 / 470 / 549 zeigen damit den Namen in der Sprache der Seite) und die Anleitung der neuen Szenen «Voller Campingplatz», «Tarnen und Kriechen», «Velodieb».
- Einstieg (Kopf): _HX_szenen (TRX), Anleitung der neuen Szenen in HELP_PAGE
- Themen (CI): programm, web

### `552_smalltv.py` · 1177 Zeilen
Zusatz-Bildschirm GeekMagic SmallTV Ultra (Status, Alarmbild, Spiel-Anzeige, Nacht dunkel + rot, mehrere Bildschirme, Suche im Netz, virtueller SmallTV des Simulators).
- Einstieg (Kopf): smalltv_routes() (erster Eintrag in ROUTE_HOOKS), StvDev, stv_alarm(), stv_render_status()
- Entscheide (Kopf): SmallTV-Anzeige (Plan Besitzer 30.10.2026, docs/SmallTV_Anzeige_Plan.md)
- Funktionen: `stv_norm_addr`, `_stv_clean`, `stv_entries`, `stv_sim_ok`, `stv_is_geekmagic`, `stv_edit`, `_stv_req`, `_stv_json`, `stv_files`, `stv_upload`, `stv_kick`, `species_update`, `stv_see_animals`, `_stv_crop`, `alarm_ctx_note`, `stv_alarm`, `simvals_take`, `msglog_add`, `_stv_txt`, `_stv_fit`, `_stv_wrap`, `_stv_logo`, `_stv_canvas`, `_stv_head`, `_stv_battery`, `_stv_person`, `_stv_red`, `_stv_jpg`, `stv_level_name`, `_stv_simtimes`, `stv_render_status`, `stv_render_alarm`, `_stv_alarm_im`, `_stv_warn`, `stv_render_game`, `stv_render_test`, `stv_night`, `_stv_cached`, `_stv_playing`, `stv_plan`, `stv_tick`, `stv_loop`, `stv_start`, `stv_test`, `stv_scan`, `stv_state`, `stv_img`, `smalltv_routes`
- Klassen: `StvDev` (6 Methoden)
- Routen: `/api/smalltv (POST)`, `/api/smalltv/img/<sid>.jpg`
- überschreibt: `alarm_ctx_note` (066); `msglog_add` (065); `simvals_take` (285); `species_update` (180)
- wird überschrieben von: `alarm_ctx_note` → 639zy; `simvals_take` → 555, 557 … (7 Teile, zuletzt 639zzzzzt); `stv_plan` → 639u; `stv_state` → 553; `stv_tick` → 553
- trägt ein: `ROUTE_HOOKS` ← `smalltv_routes`
- nutzt: 285_simwerte (sim_now, simval_live, simvals_take); 415_entfernung_gehtest (dist_round, person_dist_m, walktest_on); 065_nachrichten (msglog_add, msglog_list); 180_ki_tierarten_helfer_tunnel (species_for, species_update); 553_smalltv_wechsel (stv_render_alarm_gif, stv_rot_plan); 066_alarm_extras (alarm_ctx_note); 070_hardware_servos_licht (is_dark); 110_netz_wlan (wifi_ip) · +5 Teile
- genutzt von: 3 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/smalltv_test.py` · Selbsttest `smalltv_selftest` (599b)

### `553_smalltv_wechsel.py` · 332 Zeilen
SmallTV «Live-Bild und Wechsel» (Entscheide Besitzer 30.10.2026 Abend): tagsüber alle 30 s Live-Bild ↔ Akku und Strom, Alarm als animiertes GIF (60 s), danach das Standbild 5 min, Bilder pro Tag.
- Einstieg (Kopf): stv_rot_plan(), stv_render_live(), stv_render_batt(), stv_render_alarm_gif(), stv_tick(), stv_state()
- Entscheide (Kopf): Live-Bild und Wechsel (Entscheide Besitzer 30.10.2026 Abend)
- Funktionen: `stv_rot_page`, `_stv_batt_ok`, `stv_rot_plan`, `_stv_solar_w`, `stv_clean_frame`, `stv_live_frame`, `stv_hide_persons`, `stv_render_live`, `_stv_bolt`, `_stv_hours`, `stv_render_batt`, `stv_render_alarm_gif`, `_stv_day_hours`, `stv_per_day`, `stv_tick`, `stv_state`
- überschreibt: `stv_state` (552); `stv_tick` (552)
- nutzt: 552_smalltv (_stv_alarm_im, _stv_canvas, _stv_fit, _stv_head …); 030_zonen_anwesenheit_zeitplaene (sun_times); 285_simwerte (sim_now); 370_rueckmeldung_teilen_abschreckung (_font); 375_gesichter_verpixeln (faces_pixelate); 415_entfernung_gehtest (walktest_on)
- genutzt von: 2 Teilen
- Themen (CI): programm, simulator
- Tests: Selbsttest `smalltv_rot_selftest` (599b)

### `554_sim_lautsprecher.py` · 144 Zeilen
Lautsprecher im Simulator – Sirene, Wecker-Melodie und Stimme gehen auch im Test-Postfach-Betrieb an den 3D-Simulator (der echte Lautsprecher bleibt still), eigene Töne zählen nicht für Lärm-Alarm und Klatschschalter.
- Einstieg (Kopf): sim_speaker(), sim_speaker_only(), sim_sound_play(), own_sound_ignored(), sim_state()
- Entscheide (Kopf): Sirene im Test-Postfach an den Simulator (Wunsch Besitzer 30.10.2026)
- Funktionen: `sim_speaker`, `speaker_ok`, `sim_speaker_only`, `own_sound_now`, `sim_sound_play`, `sim_state`, `own_sound_ignored`, `soundev_state`, `sim_sound_selftest`
- überschreibt: `sim_state` (292); `soundev_state` (250)
- wird überschrieben von: `sim_state` → 555, 591 … (9 Teile, zuletzt 639zzzzzg)
- nutzt: 250_klatschen_bluetooth_ton (out_selected, sim_sound_events, siren_quiet, sound_play …); 290_simulator_verbindung (sim_state); 370_rueckmeldung_teilen_abschreckung (talk_stop)
- genutzt von: 4 Teilen
- Themen (CI): medien, programm, simulator
- Tests: Selbsttest `sim_sound_selftest`

### `555_sim_servo_stoerungen.py` · 237 Zeilen
Servo-Störungen aus dem 3D-Simulator – Unterspannung vom simulierten Akku, PCA9685-Reset, I2C-Fehler und blockierter Servo (Kopf folgt nicht) wie bei echter Hardware erkennen.
- Einstieg (Kopf): simservo_take(), simvals_take(), servo_release(), sim_state()
- Entscheide (Kopf): Servo-Störungen aus dem Simulator (Wunsch Besitzer 30.10.2026)
- Funktionen: `simservo_take`, `_simservo_limit`, `_simservo_block_check`, `simvals_take`, `servo_release`, `sim_state`, `simservo_selftest`
- Einstellungen: `sim_servo_block_check`
- überschreibt: `servo_release` (072); `sim_state` (554); `simvals_take` (552)
- wird überschrieben von: `sim_state` → 591, 599c … (8 Teile, zuletzt 639zzzzzg); `simvals_take` → 557, 599c … (6 Teile, zuletzt 639zzzzzt)
- nutzt: 072_servo_planer (servo_blocked, servo_fault, servo_io_error, servo_io_ok …); 290_simulator_verbindung (servo_half, sim_state); 163_weitwinkel (weit_sim_cam); 285_simwerte (simvals_take)
- Themen (CI): hardware, programm, simulator
- Tests: Selbsttest `simservo_selftest`

### `556_tailscale_funnel.py` · 630 Zeilen
Online-Spiel über Tailscale Funnel – nur der Spiel-Pfad /game/ öffentlich im Internet (Freunde ohne Tailscale), eigene Tür nur für /game/, Sperre aller anderen Adressen bei Funnel-Anfragen, automatisch aus (letzte Einladung weg, Höchstzeit, Neustart), klare Fehler mit Abhilfe.
- Einstieg (Kopf): funnel_on() / funnel_off(), funnel_state(), funnel_check(), funnel_door_start(), ginv_routes() (/api/game_funnel)
- Entscheide (Kopf): Tailscale-Tunnel für das Online-Spiel (Besitzer 30.10.2026); nur mit Web-Passwort (Besitzer, 2.98.47)
- Funktionen: `_fun_exe`, `_fun_run1`, `_fun_denied`, `_fun_run`, `_fun_save_now`, `funnel_ts`, `funnel_serve_cfg`, `_fun_ours`, `funnel_pick_port`, `funnel_explain`, `funnel_avail`, `_funnel_door_app`, `funnel_door_start`, `funnel_door_stop`, `_funnel_url`, `_fun_off_cmds`, `_funnel_remove`, `funnel_pw_set`, `funnel_on`, `funnel_off`, `funnel_check`, `_funnel_watch`, `funnel_cleanup`, `funnel_state`, `funnel_status_line`, `tailscale_https_url`, `tailscale_https`, `ginv_base`, `ginv_revoke`, `ginv_state`, `ginv_routes`, `_tk_funnel_row`
- Routen: `/api/game_funnel (POST)`
- überschreibt: `ginv_base` (343); `ginv_revoke` (343); `ginv_routes` (343); `ginv_state` (343); `tailscale_https` (050); `tailscale_https_url` (050)
- wird überschrieben von: `ginv_routes` → 579b
- nutzt: 343_spiel_vergleich_online (ginv_base, ginv_list, ginv_note, ginv_revoke …); 050_meldungen_push (tailscale_https, tailscale_https_url); 040_speichern_passwort (save_settings_now); 090_system_fern_sichtungen (tailscale_status); 570_fenster (Toggle)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)

### `557_waermebild_ausrichten.py` · 795 Zeilen
Assistent «Wärmebild ausrichten (warme Hand)» (Web /thermal_align und Fenster), Wärmebild-Modell des Simulators (Thermal-90 oder 45°), Texte und Anleitung der Teile 554 / 555 / 557.
- Einstieg (Kopf): talign_routes() (/thermal_align, /api/thermal_align), talign_start(), talign_fit(), talign_apply(), talign_sim()
- Entscheide (Kopf): Wärmebild wie Thermal-90 im Simulator (Wunsch Besitzer 30.10.2026)
- Funktionen: `talign_take`, `simvals_take`, `_th_wanted_557`, `talign_sim`, `talign_expected`, `talign_main_point`, `_talign_gray`, `talign_th_point`, `talign_fit`, `talign_pairs`, `talign_best_lag`, `_talign_run`, `talign_apply`, `talign_start`, `talign_undo`, `talign_state`, `talign_api`, `talign_page`, `talign_routes`, `servo_routes`, `_talign_tk_win`, `_talign_tk_build_section`, `_simint_late`, `load_settings`, `self_test`, `talign_selftest`
- Routen: `/thermal_align`, `/api/thermal_align (POST)`
- überschreibt: `ThermalCam.wanted` (230); `load_settings` (040); `self_test` (390); `servo_routes` (541); `simvals_take` (555)
- wird überschrieben von: `ThermalCam.wanted` → 639zw, 639zzi, 639zzzw; `load_settings` → 639zb, 639zzzzzzzu; `servo_routes` → 639zzzzzx; `simvals_take` → 599c, 639y … (5 Teile, zuletzt 639zzzzzt)
- nutzt: 040_speichern_passwort (load_settings); 230_waermebild (ThermalCam); 285_simwerte (simvals_take); 390_protokoll_bedienermodus (self_test); 541_web_servo (servo_routes)
- Themen (CI): erkennung, programm
- Tests: Selbsttest `talign_selftest`

### `558_schnittstelle.py` · 240 Zeilen
eine Feldliste MoveEye ↔ 3D-Simulator (simulator3d/schnittstelle.json) und ihre Prüfung im Selbsttest (Aufräumen 2, Besitzer 30.10.2026).
- Einstieg (Kopf): iface_list(), iface_check(), ports_check(), sim_status(), sim_stats()
- Entscheide (Kopf): eine Feldliste MoveEye ↔ Simulator (Aufräumen 2, Besitzer 30.10.2026)
- Funktionen: `_gd_func`, `_gd_top_keys`, `iface_list`, `iface_check`, `iface_selftest`, `ports_check`, `ports_selftest`, `sim_status`, `sim_stats`
- überschreibt: `sim_stats` (300); `sim_status` (340)
- wird überschrieben von: `sim_status` → 639p, 639zb
- nutzt: 012_zusatzdaten (zd_source); 290_simulator_verbindung (sim_state); 300_werkzeuge_simulator3d (sim_stats); 340_spiele_seiten (sim_status); 350_simulator_link (SimLink)
- genutzt von: 2 Teilen
- Themen (CI): programm, simulator
- Tests: Selbsttest `iface_selftest`, `ports_selftest`

### `558l_sim_linse.py` · 78 Zeilen
«Linse verschmutzt» im Simulator-Betrieb – der 3D-Simulator meldet Tropfen und Beschlag auf seinen Linsen (world_reply «lens»), die Seite zeigt einen Hinweis mit Knopf «Linse putzen».
- Einstieg (Kopf): sim_lens_take(), sim_lens_wipe()
- Entscheide (Kopf): Hinweis mit «Linse putzen» statt Dauer-Tropfen (Wunsch Besitzer 09.11.2026, Sim 3.67.0)
- Funktionen: `sim_lens_take`, `sim_lens_wipe`, `sim_lens_selftest`
- nutzt: 350_simulator_link (SimLink)
- genutzt von: 2 Teilen
- Themen (CI): programm, simulator
- Tests: Selbsttest `sim_lens_selftest`

### `558p_sim_mikrofon.py` · 74 Zeilen
Mithören im Simulator – aus dem Feld «mic» des 3D-Simulators (Pegel, Hintergrund, lauteste Quellen) ein Geräusch in der richtigen Lautstärke erzeugen (Paket real-pir-ton).
- Einstieg (Kopf): sim_mic_pcm()
- Funktionen: `_simmic_piece`, `sim_mic_pcm`, `_simmic_selftest`
- nutzt: 240_audio (_db)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm, simulator
- Tests: Selbsttest `_simmic_selftest`

### `559_nachspielen_3d.py` · 134 Zeilen
«In 3D nachspielen» (Alarm-Rückblick im 3D-Simulator) auch aus der Zeitleiste und den Aufnahmen, ein Knopf-Aussehen überall (Aufräumen 2, Besitzer 30.10.2026).
- Einstieg (Kopf): replay3d_for(), R3D_JS / R3D_TL_JS / R3D_REC_JS
- Entscheide (Kopf): «In 3D nachspielen» auch aus Zeitleiste und Aufnahmen (Aufräumen 2, Besitzer 30.10.2026)
- Funktionen: `replay3d_for`, `timeline_build`, `list_recordings`, `r3d_selftest`
- überschreibt: `list_recordings` (430); `timeline_build` (425)
- wird überschrieben von: `timeline_build` → 639zw
- nutzt: 180_ki_tierarten_helfer_tunnel (_atr_file, alarm_tracks_load); 425_zeitleiste (timeline_build); 430_pdf_bericht (list_recordings)
- Themen (CI): programm, simulator
- Tests: Selbsttest `r3d_selftest`

### `560_uebersetzungen_de.py` · 514 Zeilen
Übersetzungen Deutsch.
- Einstieg (Kopf): tr(), trf(), tr_err(), hx_register(), DE, THEMES
- Funktionen: `tl_status_text`, `tr_err`, `tr`, `trf`, `tr_status`, `hx_register`
- wird überschrieben von: `tl_status_text` → 639zzzzzx; `tr` → 639c; `tr_err` → 639zx
- genutzt von: 358 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/stego_test.py`

### `561_uebersetzungen_funnel.py` · 146 Zeilen
Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN für «Online-Spiel über Tailscale Funnel» (Teil 556, Web 544, Fenster 592).
- Einstieg (Kopf): _HX_FUNNEL (hx_register), _help_funnel() (HELP_PAGE)
- Funktionen: `_help_funnel`
- Themen (CI): programm, web

### `562_uebersetzungen_smalltv.py` · 175 Zeilen
Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN zum Zusatz-Bildschirm GeekMagic SmallTV (Teil 552, Einstellungen und Fenster 599b).
- Einstieg (Kopf): _HX_SMALLTV (hx_register), _help_smalltv() (HELP_PAGE)
- Funktionen: `_help_smalltv`
- Themen (CI): programm, simulator, web

### `563_uebersetzungen_smalltv2.py` · 29 Zeilen
Übersetzungen (DE / FR / IT / RM) zu «Live-Bild und Wechsel» und der Alarm-Animation des SmallTV (Teil 553).
- Einstieg (Kopf): _HX_STV2 (hx_register)
- Themen (CI): programm, simulator, web

### `564_uebersetzungen_aufr2.py` · 63 Zeilen
Übersetzungen (DE / FR / IT / RM) zum Aufräumen 2 (Schnittstelle, Übungen mit dem Simulator, Akku-Grösse von MoveEye, Spiel-Anzeigen, «In 3D nachspielen»).
- Einstieg (Kopf): _HX_AUFR2, _HX_PORT (hx_register), HELP_AUFR2 (HELP_PAGE)
- Themen (CI): programm, web

### `565_uebungen_sim.py` · 112 Zeilen
die Übungen «Akku leer» und «WLAN / Internet weg» (141) spielen mit den Werten des Simulators (Aufräumen 2, Besitzer 30.10.2026).
- Einstieg (Kopf): drill_start(), drill_battery_tick(), _drill_end_later(), DRILL_SIM
- Entscheide (Kopf): Übungen mit den Werten des Simulators (Aufräumen 2, Besitzer 30.10.2026)
- Funktionen: `_drill_sim_set`, `drill_start`, `drill_battery_tick`, `_drill_end_later`
- überschreibt: `_drill_end_later` (141); `drill_battery_tick` (141); `drill_start` (141)
- nutzt: 141_makeover_uebungen (_drill_end_later, drill_battery_tick, drill_start); 280_sms_sensoren_sturm_gps_solar (sim_sensor); 285_simwerte (sim_battery_tick)
- Themen (CI): programm, simulator

### `568_uebersetzungen_weit.py` · 66 Zeilen
Übersetzungen und Anleitung der Weitwinkel-Kamera im Simulator (Teile 163 / 591).
- Einstieg (Kopf): _HX_weit (hx_register), Anleitung in HELP_PAGE
- Themen (CI): erkennung, programm, web

### `569_uebersetzungen_parcours.py` · 131 Zeilen
Übersetzungen und Anleitung des Verfolgungs-Parcours (Teile 416 / 599).
- Einstieg (Kopf): _HX_parc (hx_register), Anleitung in HELP_PAGE
- Themen (CI): erkennung, programm, web

### `570_fenster.py` · 4154 Zeilen
Fenster auf dem Pi / PC (Tkinter).
- Einstieg (Kopf): App (das Fenster: _build, _build_section, _refresh), TOGGLES, SLIDERS, SECTIONS, TK_GROUPS, apply_theme(), TK_HIDE_IF / TK_REBUILD_KEYS / tk_hidden_by() (Zeilen nur bei Bedarf, 4.89.0)
- Entscheide (Kopf): 5.12.0 Ruhige Anzeige (Besitzer 20.12.2026): Abzeichen erst nach 10 s weg (CHIP_HOLD_S, _sb / _flow), grauer Schnellschalter sagt beim Antippen warum (_qs_why, QS_WHY) – wörtlich in 639zzzzzzzzzzzzzg ein Kopf ? · ♪ · ↻ · DE · ☰ · ⇱ · ▲ · ⚒ wie auf jeder Webseite (Besitzer 01.11.2026, 639t) 5.1.0 (Besitzer 16.12.2026, Codewort): Chip «📜 Ereignisprotokoll» und side_open weg; das alte ☰-Menü _view_menu bleibt vorerst (enthält «Symbole» – leiste_test.py verlangt es; Rückfrage an den Besitzer) 5.18.0 (Auftrag Besitzer 21.12.2026): Listen THEME_HOOKS / TK_STYLE_HOOKS / TK_ENUM_HOOKS, tk_apple(); 🎓 / 🔍 rund (_rbtn); Apple-Zweige in Toggle, Seg, _panel, _card, _paint_tabs (Klassisch unverändert) – Stil «Apple» in 639zzzzzzzzzzzzzy Stil «Kacheln» (Besitzer 25.12.2026, Codewort; Vorlage F): tk_stil() = classic | apple (sichtbar «Liste») | kacheln, tk_kacheln(); tk_apple() gilt für Liste UND Kacheln (Kacheln baut auf dem flachen Aussehen auf); runde Felder mit vier kleinen Eckbildern (tk_rund, tk_rund_bild, tk_png – Tk kann keine runden Rahmen) in _panel, _card, _fbtn, Suchfeld, gewählter Reiter; Schalter blau 5.18.0: _news nutzte die Farbe C["fg"], die es nicht gibt – das Fenster «Neu in dieser Version» erschien nie (jetzt C["txt"])
- Funktionen: `apply_theme`, `kind_colors`, `tk_hidden_by`, `tk_main_on`, `tk_icons`, `tk_apple`, `tk_stil`, `tk_kacheln`, `_tk_bg`, `tk_png`, `_tk_rgb`, `tk_rund_bild`, `tk_rund`
- Klassen: `tk` (0 Methoden), `Toggle` (5 Methoden), `Tip` (4 Methoden), `StickPad` (7 Methoden), `MoverPad` (6 Methoden), `Seg` (3 Methoden), `App` (161 Methoden)
- Einstellungen: `mover_speed`, `mover_turn`, `mover_ramp`, `species_conf`, `solar_shunt`, `gps_theft_m`, `storm_drop`, `storm_wind`, `wind_factor`, `tag_missing`, `sms_pause`, `sms_day_max`, `deter_seconds`, `deter_pause`, `tamper_tilt`, `refscan_pan_steps`, `refscan_pan_from`, `refscan_pan_to`, `refscan_tilt_steps`, `refscan_tilt_mid`, `refscan_tilt_span`, `refscan_photos`, `refscan_settle`, `refscan_sens`, `refscan_min_area`, `refscan_every`, `pan`, `tilt`, `track_gain`, `track_motion_min`, `track_motion_hold`, `track_deadzone`, `manual_hold`, `patrol_dwell`, `patrol_speed`, `ai_conf`, `ai_every`, `object_conf`, `web_quality`, `web_width`, `walk_seconds`, `sensitivity`, `shadow_ratio_max`, `shadow_ratio_min`, `min_area`, `walk_frames`, `walk_min_speed`, `walk_max_speed`, `speed_consistency`, `car_aspect`, `car_speed`, `rain_threshold`, `wind_threshold`, `wind_boost_max`, `record_tail`, `pre_roll`, `away_after`, `record_max_gb`, `loop_hours`, `loop_fps` … (+191)
- wird überschrieben von: `App.__init__` → 639zu; `App._build` → 581; `App._build_header` → 639s, 639sb; `App._build_left` → 639zzzl; `App._build_section` → 571a, 573 … (33 Teile, zuletzt 639zzzzzzzzzzzp); `App._build_sidebar` → 639c, 639d; `App._build_source_box` → 639zzzzzze; `App._fbtn` → 595; `App._qs_list` → 581, 639zv; `App._qs_paint` → 639zv; `App._refresh` → 583, 595, 599f; `App._sb` → 598; `App._status` → 598; `App._sub` → 639c; `App._tabs` → 639zzzi_favoriten; `App._tk_extras` → 639zzzzz_akku_luecken, 639zzzzzzzzl; `App._tk_live_land` → 581; `App._update_cpu` → 598; `App._update_health` → 639u; `App._update_video` → 578, 639zv, 639zzzl; `App._update_wifi` → 598; `App._view_menu` → 639t; `App.toggle_theme` → 578; `apply_theme` → 578
- nutzt: 110_netz_wlan (_nm_saved, _wpa_saved, local_ip, page_address …); 020_einstellungen (manual_active, move_camera, patrol_status_text, quick_patrol …); 250_klatschen_bluetooth_ton (bt_available, bt_connect, bt_disconnect, bt_scan …); 030_zonen_anwesenheit_zeitplaene (days_text, schedule_active, schedule_add, schedule_remove …); 390_protokoll_bedienermodus (lock_info, lock_set, log_text_show, pause_program …); 040_speichern_passwort (import_settings, settings_data, settings_status_text, web_pw_active …); 130_scharf_profile_modi (arm, mode_set, mode_state, night_guard …); 210_demo (list_sources, scan_sources, source_add, source_remove …) · +62 Teile
- genutzt von: 106 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/kacheln_fenster_test.py`

### `571_alarm_einstellungen.py` · 21 Zeilen
Einstellungen der Alarm-Extras (Teil 066) – Schalter und Regler für Web und Fenster.
- Einstieg (Kopf): Einträge in TOGGLES / SLIDERS (Alarm-Extras, Teil 066)
- Einstellungen: `push_actions`, `alarm_confirm2`, `arm_announce`, `presence_auto`, `report_strip`, `back_hold_s`
- Themen (CI): programm, push

### `571a_fenster_push.py` · 465 Zeilen
Fenster «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert), gleich aufgebaut wie die Web-Seite (531a).
- Einstieg (Kopf): _px_tk_build_section() (App._build_section), _px_tk_panel(), _px_tk_card()
- Funktionen: `_px_tk_label`, `_px_tk_hide`, `_px_tk_field`, `_px_tk_toggle`, `_px_tk_slider`, `_px_tk_head`, `_px_tk_card`, `_px_tk_test`, `_px_tk_quiet`, `_px_tk_msg_dialog`, `_px_tk_msgpaint`, `_px_tk_paint`, `_px_tk_add`, `_px_tk_panel`, `_px_tk_build_section`
- Klassen: `_PxSeg` (3 Methoden)
- überschreibt: `App._build_section` (570)
- wird überschrieben von: `App._build_section` → 573, 578 … (32 Teile, zuletzt 639zzzzzzzzzzzp); `_px_tk_head` → 639zzzzp; `_px_tk_paint` → 639zzzzp; `_px_tk_panel` → 639zzzzp
- nutzt: 579a_push_logik (push_add_card, push_info, push_keyword, push_keyword_set …); 030_zonen_anwesenheit_zeitplaene (set_text, text_choice_pairs, text_value); 050_meldungen_push (msg_defaults); 130_scharf_profile_modi (simple_hidden); 360_daten_simulator_python (sms_send); 570_fenster (Toggle); 639zzzzzzzzzzx_protokoll_wer (audit_as)
- genutzt von: 1 Teilen
- Themen (CI): fenster, programm, push
- Tests: `werkzeuge/ntfy_themen_test.py`

### `572_fenster_reiter.py` · 167 Zeilen
Fenster – die Reiter Verlauf, Mehr und Simulator und der Assistent «Erkennung verbessern» im Fenster.
- Einstieg (Kopf): _tk_history_bar(), _tk_more_bar() (+ TK_MORE_PAGES), _tk_sim_head(), _tune_win() (an App gehängt)
- Entscheide (Kopf): «Einrichtung», «Alle Rundgänge zurücksetzen» und «Werkseinstellungen» nicht mehr im Reiter Mehr (Besitzer, 3.88 Klar Stufe 1)
- Funktionen: `_tk_bar`, `_tk_history_bar`, `_tk_setup_again`, `_tk_more_bar`, `_tk_sim_head`, `_tune_txt`, `_tune_win`
- wird überschrieben von: `_tk_sim_head` → 592, 599a, 599d
- nutzt: 312_erkennung_assistent (tune_assist_set, tune_assist_start, tune_assist_state, tune_assist_stop …); 586_guide2 (g2_action, g2_state); 570_fenster (Toggle); 639zzzzzzzzzzzzzzxb_letzte_nacht_fenster (ln_tk_wahl)
- genutzt von: 3 Teilen
- Themen (CI): fenster, programm

### `573_app_schluessel.py` · 676 Zeilen
«App-Schlüssel» für andere Programme und «Sicherheit an einem Ort» (Passwort, Benutzer, App-Schlüssel, Sicherheits-Check unter Einstellungen → Sicherheit; Web und Fenster).
- Einstieg (Kopf): appkey_routes() (/api/appkeys, /api/seccheck), appkey_from_request(), appkey_guard(), appkey_denied(), APPKEY_DENY_PATHS / APPKEY_DENY_KEYS, appkey_create()
- Entscheide (Kopf): App-Schlüssel und Sicherheit an einem Ort (Wunsch Besitzer 29.10.2026); Pi-Fenster «Passwort & Benutzer» einklappbar genau wie die Webseite 4.94.0 (sechs Klappen ▸ / ▾, Titel mit Anzahl nur bei Listen, beim Start alle zu, das Fenster merkt sich den Zustand NICHT – Besitzer 15.12.2026, Codewort 12:08; _ak_tk_fold, _ak_tk_trusted)
- Funktionen: `_appkey_hash`, `appkey_entries`, `appkey_find`, `appkey_from_request`, `appkey_seen`, `appkey_denied`, `appkey_guard`, `appkey_refused`, `appkey_list`, `appkey_create`, `appkey_revoke`, `shortcut_migrate`, `shortcut_state`, `shortcut_action`, `seccheck_start`, `seccheck_state`, `appkey_routes`, `_ak_tk_build_section`, `_ak_tk_line`, `_ak_tk_fold`, `_ak_tk_security`, `_ak_tk_trusted`, `_ak_tk_users`, `_ak_tk_keys`, `_ak_tk_show`, `appkey_selftest`
- Routen: `/api/appkeys (POST)`, `/api/seccheck (POST)`
- überschreibt: `App._build_section` (571a)
- wird überschrieben von: `App._build_section` → 578, 587 … (31 Teile, zuletzt 639zzzzzzzzzzzp)
- nutzt: 041_benutzer_zugang (user_active, user_devices, user_link_make, user_when_text); 040_speichern_passwort (save_settings_now, users_action, web_pw_active); 574_anmelden_verschluesselt (_seclogin_json, seclogin_plain, seclogin_url); 042_geraete_fernzugriff (trust_groups); 060_sicherung_schutz_klima (msg_keyword); 300_werkzeuge_simulator3d (security_check); 587_qr_codes (qr_tk_dialog)
- genutzt von: 6 Teilen
- Themen (CI): programm, rechte, web
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/sicherheit_klappen_fenster_test.py` · Selbsttest `appkey_selftest`

### `574_anmelden_verschluesselt.py` · 234 Zeilen
«Anmelden nur verschlüsselt» – das Web-Passwort geht nie unverschlüsselt durchs Netz (Web und Fenster).
- Einstieg (Kopf): seclogin_mode(), seclogin_plain(), seclogin_block(), seclogin_url(), seclogin_info()
- Entscheide (Kopf): Web-Passwort nie unverschlüsselt (Wunsch Besitzer 29.10.2026); immer an, Schalter login_https_only weg (Besitzer 01.11.2026, 3.23)
- Funktionen: `_seclogin_ip`, `seclogin_tailscale`, `seclogin_own_ips`, `seclogin_https_port`, `seclogin_secure`, `seclogin_mode`, `seclogin_plain`, `seclogin_url`, `seclogin_block`, `seclogin_body_check`, `_seclogin_json`, `seclogin_info`, `seclogin_text`, `seclogin_selftest`
- nutzt: 578_sicher (sx_page, sx_req_lang, sx_wants_html); 040_speichern_passwort (web_pw_active); 074_servo_diagnose (_h); 110_netz_wlan (local_ip)
- genutzt von: 10 Teilen
- Themen (CI): programm, rechte
- Tests: Selbsttest `seclogin_selftest`

### `575_fenster_erkennung.py` · 94 Zeilen
Fenster und Einstellungen für Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen.
- Einstieg (Kopf): Einträge in TOGGLES / SLIDERS (Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen), App._walktest
- Funktionen: `_app_walktest`
- ergänzt: `App._walktest`
- nutzt: 415_entfernung_gehtest (walktest_img, walktest_start, walktest_state, walktest_stop)
- Themen (CI): erkennung, fenster, programm

### `576_fenster_zeitleiste.py` · 120 Zeilen
Fenster: Zeitleiste der Nacht als einfache Liste, dazu der Wochenbericht.
- Einstieg (Kopf): tk_timeline_win()
- Funktionen: `tk_timeline_win`, `_tk_tl_fill`, `_tk_tl_open`
- nutzt: 425_zeitleiste (timeline_build, timeline_text); 426_wochenbericht (weekrep_build, weekrep_send); 065_nachrichten (msglog_img); 090_system_fern_sichtungen (diary_dir); 430_pdf_bericht (rec_path)
- genutzt von: 2 Teilen
- Themen (CI): fenster, medien, programm

### `577_nachlauf_konzept.py` · 179 Zeilen
Nachlauf zum Konzept-Check – ein Wochenbericht, Rückkehr des Handys, Akku-Schwellen zusammen, Auto-Tuner begrenzt.
- Einstieg (Kopf): presence_back_mode(), autotune_clamp(), autotune_base_set(), nachlauf_migrate()
- Entscheide (Kopf): Nachlauf zum Konzept-Check: ein Wochenbericht, eine Wahl presence_back, Auto-Tuner ±20 % (Wunsch Besitzer, 2.98.15)
- Funktionen: `presence_back_mode`, `autotune_base_set`, `autotune_area_cap`, `autotune_start_values`, `autotune_base_reset`, `autotune_clamp`, `nachlauf_migrate`, `nachlauf_selftest`
- nutzt: 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 426_wochenbericht (weekrep_build)
- genutzt von: 9 Teilen
- Themen (CI): alle (keine sichere Zuordnung)

### `578_sicher.py` · 776 Zeilen
«Sicher» – Aus in der Push nur mit PIN, Push nach Stromausfall, freundliche Fehlerseiten, Dunkle Ansicht, Bildschirmleser, Aufnahmen nach N Tagen löschen, Push ohne Bild.
- Einstieg (Kopf): sx_routes() (/sx/ui.js, /api/sx/recwipe), sx_off_check(), sx_err(), sx_push_jpg(), sx_rec_prune(), run_guard_start(), _pf_sx (PAGE_FILTERS)
- Entscheide (Kopf): «Aus» in der Push nur mit PIN, Push nach Stromausfall, Fehlerseiten, Rotlicht-Ansicht (Wunsch Besitzer 29.10.2026)
- Funktionen: `_sx_put_after`, `_tcp_578`, `sx_push_jpg`, `sx_off_mode`, `sx_off_check`, `sx_off_form`, `sx_req_lang`, `sx_page`, `sx_wants_html`, `sx_err`, `sx_fmt_dur`, `sx_unclean_info`, `sx_unclean_text`, `_sx_unclean_tell`, `run_guard_start`, `_sx_rec_groups`, `_sx_live`, `_sx_fav`, `_sx_remove`, `sx_rec_prune`, `sx_rec_wipe`, `sx_wipe_text`, `sx_rec_counts`, `sx_housekeeping_start`, `sx_routes`, `sx_ui_tx`, `sx_ui_js_text`, `_pf_sx`, `apply_theme`, `tk_theme_step`, `_sx_tk_toggle_theme`, `_sx_tk_update_video`, `_sx_tk_build_section`, `_sx_tk_wipe`, `sicher_selftest`
- Routen: `/sx/ui.js`, `/api/sx/recwipe (POST)`
- überschreibt: `App._build_section` (573); `App._update_video` (570); `App.toggle_theme` (570); `apply_theme` (570); `run_guard_start` (390)
- wird überschrieben von: `App._build_section` → 587, 588 … (30 Teile, zuletzt 639zzzzzzzzzzzp); `App._update_video` → 639zv, 639zzzl; `sx_push_jpg` → 579a, 639zy; `sx_routes` → 579a, 635d … (8 Teile, zuletzt 639zzzzzzx)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_578`, `PAGE_FILTERS` ← `_pf_sx`
- nutzt: 390_protokoll_bedienermodus (_pin_hash, _run_file, run_guard_start); 040_speichern_passwort (user_login, web_pw_active); 135_schutz (protect_label, protect_pin_ok); 430_pdf_bericht (_read_sidecar, rec_purge_extras); 639zzzzzzzzzzzzzzx_letzte_nacht (ln_prev_run, ln_start); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 074_servo_diagnose (_h); 120_eigenes_wlan_uhr_ort (clock_ok) · +3 Teile
- genutzt von: 29 Teilen
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/schliessen_alle_test.py` · Selbsttest `rec_delete_selftest` (395)

### `579_ki_modell_auto_schalter.py` · 10 Zeilen
Schalter «Eigenes Modell von selbst aktualisieren» (Teil 196) für Web und Fenster.
- Einstieg (Kopf): Eintrag ai_own_auto in TOGGLES (Teil 196)
- Einstellungen: `ai_own_auto`
- Themen (CI): erkennung, programm, web

### `579a_push_logik.py` · 616 Zeilen
Push-Nachrichten neu geordnet (Logik): Kanäle als Karten, Stufen «Nur Personen · Personen + Tiere · Alles», Ruhezeiten, Bilder mit / klein / ohne, Stichwort als ein Feld, kurze Beschriftungen, Übernahme alter Einstellungen, /api/push.
- Einstieg (Kopf): push_routes() (/api/push), push_allowed(), quiet_now(), push_channels(), push_test_one(), Notifier.person / Notifier.prealarm, _um_579a (CFG_MIGRATIONS)
- Entscheide (Kopf): Push-Nachrichten neu geordnet (Wunsch Besitzer 30.10.2026, Menü-Durchsicht)
- Funktionen: `_px_relabel`, `_tcp_579a`, `set_text`, `sx_push_jpg`, `_px_min`, `quiet_clean`, `push_clock`, `quiet_now`, `push_allowed`, `_px_held`, `_px_person`, `_px_prealarm`, `_px_main_configured`, `_px_test_all`, `_px_url_swap`, `push_channels`, `push_set_channel`, `push_add_card`, `push_keyword`, `push_keyword_set`, `push_test_one`, `push_info`, `push_status_line`, `push_migrate`, `rename_migrate`, `_um_579a`, `push_routes`, `sx_routes`, `push_selftest`
- Routen: `/api/push (POST)`
- Einstellungen: `main_push_on`, `push_level`, `quiet_on`, `quiet_persons`, `quiet_windows`, `push_url_ntfy`, `push_url_webhook`, `push_cards`, `notify_type`
- überschreibt: `Notifier.main_configured` (060); `Notifier.person` (060); `Notifier.prealarm` (060); `Notifier.test_all` (060); `set_text` (030); `sx_push_jpg` (578); `sx_routes` (578)
- wird überschrieben von: `Notifier.person` → 579b, 639zy, 639zzzzzg; `Notifier.prealarm` → 579b, 639zzzzzg; `push_info` → 639zzzzp; `push_status_line` → 639zzzzp; `set_text` → 639zz, 639zzzzz_schlaf_wecken; `sx_push_jpg` → 639zy; `sx_routes` → 635d, 639zzzzp … (7 Teile, zuletzt 639zzzzzzx)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_579a`, `CFG_MIGRATIONS` ← `_um_579a`
- nutzt: 060_sicherung_schutz_klima (Notifier, _url_host, email_ready, email_send …); 578_sicher (_sx_put_after, sx_push_jpg, sx_routes); 030_zonen_anwesenheit_zeitplaene (set_text, text_choice_pairs); 050_meldungen_push (webpush_all, webpush_subs); 360_daten_simulator_python (sms_numbers, sms_send); 285_simwerte (sim_now)
- genutzt von: 7 Teilen
- Themen (CI): programm, push
- Tests: Selbsttest `push_selftest`

### `579b_nacht_testlauf.py` · 1030 Zeilen
Nacht-Testlauf mit dem 3D-Simulator (eine ganze Nacht mit Wahrheit, Abgleich Treffer / verpasst / Fehlalarme mit Ursache, Bericht am Morgen mit Push, Verlauf der letzten 10 Läufe, JSON), Kachel 🌙 in der Simulator-Zentrale, Seite /nacht.
- Einstieg (Kopf): nacht_start() / nacht_stop(), nacht_api() (/api/nacht, /nacht), nacht_match(), nacht_summary(), nacht_auto_loop(); Programmtext in der ZIP (NACHT_PY, zd_exec)
- Entscheide (Kopf): Nacht-Testlauf (Paket Besitzer 31.10.2026); starten / stoppen nur der Besitzer, nie im Bedienermodus; Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `nacht_may`, `_nacht_role`, `_nacht_person`, `_nacht_prealarm`, `_nacht_restore`, `_nacht_boot`, `nacht_hm`, `nacht_clock`, `nacht_opts`, `nacht_dedupe`, `_nacht_seen_near`, `nacht_match`, `nacht_segments`, `_nacht_path`, `_nacht_pic_dir`, `nacht_runs`, `_nacht_save`, `nacht_run_by`, `nacht_summary`, `_nacht_thumb`, `_nacht_moment`, `_nacht_alarm`, `nacht_start`, `nacht_stop`, `_nacht_thread`, `nacht_push_text`, `nacht_push`, `nacht_auto_loop`, `simtask_busy`, `simtask_local`, `nacht_state`, `nacht_api`, `ginv_routes`, `sim_hub`, `nacht_js`, `simhub_head`, `nacht_page`, `nacht_selftest`
- Routen: `/api/nacht (POST)`, `/api/nacht/img/<rid>/<name>`, `/api/nacht/export/<rid>`, `/nacht`
- überschreibt: `Notifier.person` (579a); `Notifier.prealarm` (579a); `ginv_routes` (556); `sim_hub` (416); `simhub_head` (416); `simtask_busy` (416); `simtask_local` (416)
- wird überschrieben von: `Notifier.person` → 639zy, 639zzzzzg; `Notifier.prealarm` → 639zzzzzg; `sim_hub` → 591; `simhub_head` → 591
- startet beim Laden: Thread `_nacht_boot`, Thread `nacht_auto_loop`
- nutzt: 130_scharf_profile_modi (arm, disarm); 139_makeover_simzentrale (sim_hub, simhub_head); 141_makeover_uebungen (simtask_busy, simtask_refuse); 147_simsperre (_sim_reachable, simtask_local); 060_sicherung_schutz_klima (Notifier); 065_nachrichten (_msglog_load); 135_schutz (protect_set); 343_spiel_vergleich_online (ginv_routes)
- genutzt von: 7 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/zusatzdaten_test.py` · Selbsttest `nacht_selftest`

### `580_uebersetzungen_fr.py` · 1408 Zeilen
Übersetzungen Französisch.
- Einstieg (Kopf): TRX["fr"]
- Themen (CI): programm, web

### `581_fenster_ansicht.py` · 371 Zeilen
Fenster – «Ansicht» des Reiters Live wie auf der Webseite (Vorlagen, Anordnung, Bildgrösse, Grösse, Lieblingsknöpfe, Karten, Joystick).
- Einstieg (Kopf): tkv(), tkv_set(), _tkv_build() (App._build), _tkv_dialog(), TKV_PRESETS
- Entscheide (Kopf): «Ansicht» im Fenster wie im Web (Wunsch Besitzer «Fenster nachziehen», 2.98.29)
- Funktionen: `tkv`, `tkv_set`, `_tkv_shared`, `tkv_qs_state`, `tkv_hidden_cards`, `_tkv_qs_list`, `_tkv_tiles`, `_tkv_more`, `_tk_head`, `_tk_ui`, `_tkv_card`, `_tkv_pic_weight`, `_tkv_side_w`, `_tkv_live_land`, `_tkv_setup_card`, `_tkv_redraw`, `_tkv_build`, `_tkv_preset`, `_tkv_status_line`, `_tkv_share`, `_tkv_reset`, `_tkv_dialog`
- Einstellungen: `layout`, `size`, `ui`, `joy`, `favs`, `qorder`, `qhide`, `more`, `preset`, `hide`, `tk_live_view`
- überschreibt: `App._build` (570); `App._qs_list` (570); `App._tk_live_land` (570)
- wird überschrieben von: `App._qs_list` → 639zv; `tkv` → 639zv
- ergänzt: `App._tkv_qs_list_orig`, `App._tkv_land_orig`, `App._tkv_build_orig`
- nutzt: 290_simulator_verbindung (qs_layout_clean, qs_layout_set); 536_web_live_ansicht (live_has_head)
- genutzt von: 1 Teilen
- Themen (CI): erkennung, fenster, programm

### `582_fenster_platz.py` · 310 Zeilen
Fenster «Platz einrichten» (wie /place im Web) und «Blickwinkel der Kamera» im Abschnitt Kamera / Servos.
- Einstieg (Kopf): App._place (Fenster «Platz einrichten»), App._fov_box
- Funktionen: `_app_place`, `_app_fov_box`
- wird überschrieben von: `App._fov_box` → 639zzzzzzd
- ergänzt: `App._place`, `App._fov_box`
- nutzt: 317_platz (_place_in, _place_load, place_apply, place_clear …); 318_blickwinkel (cam_fov_hv, cam_fov_list, cam_fov_set, cam_wide_spec); 232_waermebild_person (cam_height_cfg, cam_height_info)
- Themen (CI): erkennung, fenster, programm

### `583_kopf_auto_einstellungen.py` · 137 Zeilen
Einstellungen «Automatische Kopfbewegung» (Teil 162) für Web und Fenster, Servo-Art (positionell / 360° endlos), Übersichtskamera.
- Einstieg (Kopf): Einträge in TOGGLES / SLIDERS / TEXTS (Kopfbewegung), KOPF_CHOICES, _tcp_583 (TEXT_CHOICE_HOOKS), _kr_tk_refresh() (App._refresh)
- Entscheide (Kopf): «kluge Runde» als Unterschalter direkt unter «Patrouille» (Besitzer, 2.98.41)
- Funktionen: `_tcp_583`, `kopf_selftest`, `_kr_tk_sub_show`, `_kr_tk_refresh`
- Einstellungen: `kopf_on`, `kopf_alarm`, `kopf_deter_aim`, `kopf_return`, `kopf_park`, `kopf_glance`, `kopf_save`, `kopf_walk`, `kopf_tamper_look`, `kopf_ov_on`, `kopf_ov_calib`, `cont_set_mid`, `kopf_round_dwell`, `kopf_return_s`, `kopf_park_pan`, `kopf_park_tilt`, `kopf_glance_min`, `kopf_night_from`, `kopf_night_to`, `kopf_wild_photo_s`, `kopf_ov_offset`, `kopf_ov_fov`, `cont_dps`, `kopf_wild`, `kopf_ov`, `servo_kind`, `kopf_round`
- überschreibt: `App._refresh` (570)
- wird überschrieben von: `App._refresh` → 595, 599f
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_583`
- nutzt: 162_kopf_auto (kopf_ignored, kopf_may, kopf_pan_add, kopf_patrol_plan …); 200_erkennung_videoquellen (source_label); 536_web_live_ansicht (live_has_head)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `kopf_selftest`

### `584_info_rueckmeldung.py` · 626 Zeilen
Rückmeldung von überall (💬 auf jeder Seite, Fenster, Simulator; Art, Sterne, Bildschirmfoto) und «Über MoveEye» (Geschichte, Entwickler, Zeitleiste, Zahlen).
- Einstieg (Kopf): fbx_routes() (/fbx/ui.js, /api/about, /api/fbx/…), about_info(), feedback_shot(), FBX_JS, App._feedback / App._about_win
- Entscheide (Kopf): Rückmeldung von überall und «Über MoveEye» (Wunsch Besitzer, 2.98.33); Dialog in der Hülle von 639zzzzx (Besitzer 09.12.2026); 4.97.1 (Besitzer 15.12.2026 18:36): Zahl «Versionen in der Änderungsliste» repariert (info_versions), 18 Meilensteine 3.40–4.87 dazu, keine Klappe (darf lang sein) 30.12.2026 (Besitzer, Freigabe moveeye-10): Zeitstrahl 18.12. bis 30.12. mit Gruss an Anthropic; werkzeuge/aktuell_pruefen.py meldet, wenn er zurückliegt
- Funktionen: `info_versions`, `info_numbers`, `_fbx_n`, `about_info`, `_fbx_jpg`, `fbx_shot_note`, `feedback_shot`, `fbx_web_shot`, `_pf_fbx`, `_fbx_esc`, `fbx_tx`, `fbx_ui_js`, `fbx_routes`, `_fbx_tk_feedback`, `_fbx_tk_about`, `_fbx_tk_ver_tap`, `fbx_selftest`
- Routen: `/fbx/ui.js`, `/api/about`, `/api/fbx/status`, `/api/fbx/flush (POST)`, `/api/fbx/test (POST)`, `/api/fbx/shot.jpg`
- ergänzt: `App._feedback`, `App._about_win`, `App._ver_tap`
- trägt ein: `PAGE_FILTERS` ← `_pf_fbx`
- nutzt: 370_rueckmeldung_teilen_abschreckung (feedback_flush, feedback_send, feedback_status, feedback_test); 639zj_fertig_kaufen (fertig_paket, fertig_text); 137_neuigkeiten (changes_doc); 290_simulator_verbindung (_sim_get); 375_gesichter_verpixeln (faces_blur_image); 500_web_seitenbau (app_icon_png)
- genutzt von: 4 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/ueber_moveeye_test.py` · Selbsttest `blur_fail_selftest` (395), `fbx_selftest`

### `585_fenster_guide2.py` · 510 Zeilen
Fenster: Guide 2 – Einrichtung schnell / ausgiebig, Rundgang pro Reiter (Rahmen + Textfeld), «?» bei Einstellungen, Tipp des Tages, «Auf Werkseinstellungen zurücksetzen».
- Einstieg (Kopf): _g2_tk_wizard(), _g2_tk_tour(), _g2_tk_tab(), _g2_tk_run(), TK_G2_TOURS
- Funktionen: `_g2_tk_widget`, `_g2_tk_tour`, `_g2_tk_q`, `_g2_tk_factory`, `_g2_tk_wizard`, `_g2_tk_first`, `_g2_tk_tip`, `_g2_tk_tab`, `_g2_tk_run`
- nutzt: 586_guide2 (factory_backups, factory_check, factory_reset, factory_word …); 040_speichern_passwort (web_pw_active, web_pw_set, web_ui_update); 415_entfernung_gehtest (walktest_start, walktest_state, walktest_stop); 589_blinki (blinki_tk_image, blinki_tk_label, blinki_tk_say); 250_klatschen_bluetooth_ton (sound_play, sound_stop); 020_einstellungen (move_camera); 030_zonen_anwesenheit_zeitplaene (set_text); 070_hardware_servos_licht (light_set) · +5 Teile
- Themen (CI): fenster, programm, web

### `586_guide2.py` · 598 Zeilen
Guide 2 – ein System für Einrichtung (schnell / ausgiebig), Rundgänge, Einfach/Experte pro Seite, Tipps & Tricks, «?» bei Einstellungen, Tipp des Tages und «Auf Werkseinstellungen zurücksetzen».
- Einstieg (Kopf): g2_routes() (/g2/ui.js, /api/g2, /api/factory), g2_state(), g2_action(), page_simple(), SET_HELP, factory_reset()
- Entscheide (Kopf): ein System für Einrichtung, Rundgänge und Tipps (Wunsch Besitzer 29.10.2026, Konzept-Check); Tipps-Karten ausblendbar (Besitzer 07.12.2026)
- Funktionen: `g2_hw`, `g2_steps`, `g2_state`, `g2_action`, `page_modes`, `page_simple`, `ui_simple_now`, `_g2_default_txt`, `g2_help`, `_g2_seen`, `_g2_place_done`, `_g2_walk_done`, `_g2_refscan`, `g2_tip_today`, `g2_tip_seen`, `factory_word`, `factory_backup_when`, `factory_backups`, `factory_admin`, `factory_backup_path`, `factory_info`, `factory_check`, `_g2_rm_tree_files`, `factory_reset`, `g2_routes`
- Routen: `/g2/ui.js`, `/api/g2 (POST)`, `/api/factory (POST)`, `/api/factory/backup/<name>`
- Einstellungen: `mode`, `step`, `done`, `skipped`, `paused`, `finished`, `tours_auto`, `tip_of_day`, `tips_cards`
- wird überschrieben von: `g2_help` → 639c; `page_modes` → 639zb (Ersatz)
- nutzt: 040_speichern_passwort (pw_check, save_settings_now, settings_data, web_pw_active …); 415_entfernung_gehtest (_walk_load, walktest_on, walktest_stop); 130_scharf_profile_modi (disarm, use_case_set); 639zzzzzzzzzzx_protokoll_wer (audit_bulk_begin, audit_bulk_end); 020_einstellungen (default_relays); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 120_eigenes_wlan_uhr_ort (sync_time_from_client); 135_schutz (protect_pin_ok) · +8 Teile
- genutzt von: 12 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/werkskopie_test.py`

### `587_qr_codes.py` · 622 Zeilen
QR-Codes überall, wo ein Link fürs Handy steht (Web und Fenster), «QR-Galerie» und Druckseite.
- Einstieg (Kopf): qr_routes() (/qr, /qr/print, /api/qr), qr_items(), qr_js(), qr_tk_dialog(), _pf_qr (PAGE_FILTERS)
- Entscheide (Kopf): kleines QR-Symbol neben jedem Link fürs Handy (Wunsch Besitzer 30.10.2026)
- Funktionen: `ntfy_app_url`, `qr_items`, `qr_items_json`, `qr_js_tx`, `qr_js`, `_pf_qr`, `qr_print_page`, `qr_routes`, `qr_tk_dialog`, `qr_tk_gallery`, `_qr_hint`, `_qr_tk_btn`, `_qr_tk_build_section`, `qr_selftest`
- Routen: `/api/qr (POST)`, `/api/qr/items`, `/qr`, `/qr/print`
- überschreibt: `App._build_section` (578)
- wird überschrieben von: `App._build_section` → 588, 599b … (29 Teile, zuletzt 639zzzzzzzzzzzp); `qr_routes` → 639u
- trägt ein: `PAGE_FILTERS` ← `_pf_qr`
- nutzt: 110_netz_wlan (page_address, qr_png, qr_svg, setup_addresses …); 050_meldungen_push (tailscale_https_url); 090_system_fern_sichtungen (guest_info); 150_zweites_wlan_tv_netzcheck (tv_url); 320_spielecke (party_on); 341_schliessen_ansicht (way_home); 420_webzugang_aufnahmen (ext_links); 639zzzzzzzzzzzzzh_sim_wahl (tunnel_codes_text)
- genutzt von: 5 Teilen
- Themen (CI): programm, rechte
- Tests: `werkzeuge/qr_knoepfe_test.py` · Selbsttest `qr_selftest`

### `588_fenster_servo.py` · 336 Zeilen
Einstellungen «Servo-Bewegung & Sicherheit» (Web und Fenster), Fenster «Servos» (Not-Aus / Freigeben, wer steuert, Teach-in-Positionen, Diagnose mit Export), Not-Aus in der Kamerasteuerung des Fensters.
- Einstieg (Kopf): Abschnitt «Servo-Bewegung & Sicherheit» (SLIDERS / TOGGLES / TEXTS), servo_tk_line(), App._srv_win, App._srv_estop_btn
- Funktionen: `_tcp_588`, `servo_tk_line`, `_app_srv_estop_btn`, `_app_srv_win`, `_servo_tk_build_section`, `servo_web_selftest`
- Einstellungen: `servo_vmax_pan`, `servo_acc_pan`, `servo_vmax_tilt`, `servo_acc_tilt`, `servo_wd_s`, `servo_service_h`, `servo_estop_park`, `servo_uv_stop`, `sim_servo_block_check`, `servo_stop_btn`, `kopf_park_point`, `kopf_home_point`
- überschreibt: `App._build_section` (587)
- wird überschrieben von: `App._build_section` → 599b, 599c … (28 Teile, zuletzt 639zzzzzzzzzzzp)
- ergänzt: `App._srv_win`, `App._srv_estop_btn`
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_588`
- nutzt: 076_teach_punkte (teach_add, teach_choice_pairs, teach_edit, teach_from_place …); 072_servo_planer (servo_blocked, servo_blocked_text, servo_driver, servo_estop …); 074_servo_diagnose (servo_diag_clear_faults, servo_diag_export, servo_diag_selftest, servo_diag_service_done …); 541_web_servo (servo_api_op, servo_page); 020_einstellungen (move_camera); 300_werkzeuge_simulator3d (servo_test); 536_web_live_ansicht (live_has_head)
- genutzt von: 1 Teilen
- Themen (CI): fenster, hardware, programm
- Tests: Selbsttest `servo_diag_selftest` (074), `servo_planner_selftest` (072), `servo_web_selftest`, `teach_selftest` (076)

### `589_blinki.py` · 254 Zeilen
«Blinki», die kleine Figur aus dem MoveEye-Logo (Auge, Füsse; ohne Sichtfächer, Stimmung kurz in einer Sprechblase) für die Einrichtung und die Rundgänge – Web (SVG + CSS, Skript vor /g2/ui.js) und Fenster (kleines Bild, mit cv2 gezeichnet).
- Einstieg (Kopf): BLINKI_SVG, blinki_js(), g2_js (mit Blinki), blinki_tk_label(), blinki_tk_say()
- Entscheide (Kopf): eigene abstrakte Figur «Blinki» nur im Guide und in den Rundgängen (Wunsch Besitzer 30.10.2026); ohne orangen Fächer (Besitzer 31.10.2026)
- Funktionen: `blinki_js`, `_g2_js_blinki`, `blinki_png`, `blinki_tk_image`, `blinki_tk_label`, `blinki_selftest`, `blinki_tk_say`
- Einstellungen: `blinki_on`
- überschreibt: `g2_js` (516)
- nutzt: 516_web_guide2 (g2_js); 578_sicher (tk_theme_step)
- genutzt von: 4 Teilen
- Themen (CI): blinki, programm
- Tests: Selbsttest `blinki_selftest`

### `590_uebersetzungen_it.py` · 1404 Zeilen
Übersetzungen Italienisch.
- Einstieg (Kopf): TRX["it"]
- Themen (CI): programm, web

### `591_web_weitwinkel.py` · 194 Zeilen
Weitwinkel-Kamera des Simulators auf den Seiten (Kachel in der Simulator-Zentrale und in Sim-Kompakt, Bild antippen = gross, Montage wählen), Zustand an den Simulator (IR-Licht breit), Selbsttest von Teil 163.
- Einstieg (Kopf): WIDE_JS, sim_state(), source_label(), open_source(), sim_hub()
- Entscheide (Kopf): Weitwinkel als Kachel auf /sim und in Sim-Kompakt (Plan Besitzer 30.10.2026)
- Funktionen: `sim_state`, `sim_hub`, `sim_hub_do`, `open_source`, `source_label`, `simhub_head`, `weit_selftest`
- Einstellungen: `light_ir_wide`
- überschreibt: `open_source` (210); `sim_hub` (579b); `sim_hub_do` (416); `sim_state` (555); `simhub_head` (579b); `source_label` (200)
- wird überschrieben von: `open_source` → 639zzzzw_host_demo, 639zzzzzze, 639zzzzzzzu; `sim_state` → 599c, 635a … (7 Teile, zuletzt 639zzzzzg); `source_label` → 639zzzzzze
- nutzt: 163_weitwinkel (weit_auto, weit_from_sim, weit_ir_ch_free, weit_missing …); 139_makeover_simzentrale (sim_hub, sim_hub_do, simhub_head); 162_kopf_auto (kopf_ov_deg); 200_erkennung_videoquellen (source_label); 210_demo (open_source); 290_simulator_verbindung (sim_state)
- Themen (CI): erkennung, programm, web
- Tests: Selbsttest `weit_selftest`

### `592_fenster_spiel_online.py` · 137 Zeilen
Fenster – im Reiter Simulator die Karte «Spiel: Mensch gegen KI · Online-Einladung» (wie im Web, 543): beide Runden starten, Ergebnis, Einladungslink mit QR-Code erstellen / zurückziehen.
- Einstieg (Kopf): _tk_gonl_card(), _tk_sim_head()
- Funktionen: `_gonl_cmp_text`, `_tk_gonl_card`, `_tk_sim_head`
- überschreibt: `_tk_sim_head` (572)
- wird überschrieben von: `_tk_sim_head` → 599a, 599d
- nutzt: 343_spiel_vergleich_online (ginv_base, ginv_create, ginv_revoke, ginv_state …); 556_tailscale_funnel (_tk_funnel_row); 572_fenster_reiter (_tk_sim_head); 587_qr_codes (qr_tk_dialog)
- Themen (CI): fenster, programm, spiele

### `593_fenster_aufraeumen.py` · 45 Zeilen
Aufräumen im Fenster – Gruppe «Tierart» in der KI-Erkennung (wie «KI-Modell»).
- Einstieg (Kopf): App._tk_species_group
- Funktionen: `_app_tk_species_group`
- ergänzt: `App._tk_species_group`
- nutzt: 639c_menu_struktur (_menu_tk_fold, tk_sub_name); 130_scharf_profile_modi (simple_hidden); 570_fenster (Toggle)
- Themen (CI): fenster, programm

### `594_uebersetzungen_kihilfe.py` · 31 Zeilen
Übersetzungen für die «KI-Hilfe» am Auslöser (Teil 542: KI-Rahmen, KI zielt, KI-Autopilot).
- Einstieg (Kopf): _HX_KIHILFE (hx_register)
- Themen (CI): blinki, programm, web

### `595_fenster_simstopp.py` · 90 Zeilen
Fenster: der Knopf «⏹ Stopp» (Not-Aus der Servos) verschwindet in der Simulation (CFG sim_on) – dort werden die echten Servos nicht benutzt.
- Einstieg (Kopf): _ss_fbtn() (App._fbtn), _ss_refresh() (App._refresh)
- Entscheide (Kopf): «⏹ Stopp» in der Simulation weg (Wunsch Besitzer 30.10.2026); die ganze kleine Spalte weg (Besitzer 31.10.2026, 3.16)
- Funktionen: `_ss_fbtn`, `_ss_stop_show`, `_ss_refresh`
- überschreibt: `App._fbtn` (570); `App._refresh` (583)
- wird überschrieben von: `App._refresh` → 599f
- Themen (CI): fenster, programm, simulator

### `596_uebersetzungen_vier.py` · 42 Zeilen
Übersetzungen für «MoveEye als KI-Wächter» (Teil 548) und den Schalter auf der Seite Simulator.
- Einstieg (Kopf): _HX_VIER (hx_register)
- Themen (CI): programm, web

### `597_uebersetzungen_simkompakt.py` · 115 Zeilen
Übersetzungen der Live-Ansicht «Sim-Kompakt» (Teil 549).
- Einstieg (Kopf): _HX_simkompakt
- Themen (CI): programm, simulator, web

### `598_simwerte_anzeige.py` · 184 Zeilen
«🧪 Simulator»-Hinweis bei allen Werten, die vom Simulator kommen (Webseite und Fenster) + Anleitung.
- Einstieg (Kopf): SIMVALS_JS (WEB_PAGE / SIM_PAGE), _sv_status() (App._status), _sv_sb() (App._sb)
- Funktionen: `_sv_keys`, `_sv_status`, `_sv_sb`, `_sv_update_cpu`, `_sv_update_wifi`
- überschreibt: `App._sb` (570); `App._status` (570); `App._update_cpu` (570); `App._update_wifi` (570)
- Themen (CI): programm, simulator

### `599_uebersetzungen_simwerte.py` · 58 Zeilen
Übersetzungen der Simulator-Werte (Teile 285 und 598).
- Einstieg (Kopf): _HX_SIMWERTE (hx_register), _SVDE
- Themen (CI): programm, simulator, web

### `599a_fenster_parcours.py` · 73 Zeilen
Verfolgungs-Parcours im Fenster (Regler «Vorausschauen» bei Kamera / Servos, Karte im Reiter Simulator mit dem letzten Lauf, Start, Vorschlag des Auto-Tunings übernehmen).
- Einstieg (Kopf): _tk_parc_txt(), _tk_sim_head(), Regler in SLIDERS
- Entscheide (Kopf): Verfolgungs-Parcours (Plan Besitzer 30.10.2026, docs/Verfolgungs_Parcours.md)
- Funktionen: `_tk_parc_txt`, `_tk_sim_head`
- Einstellungen: `track_lead`
- überschreibt: `_tk_sim_head` (592)
- wird überschrieben von: `_tk_sim_head` → 599d
- nutzt: 416_verfolgung_parcours (parc_apply, parc_runs, parc_start); 139_makeover_simzentrale (sim_hub_do); 572_fenster_reiter (_tk_sim_head)
- Themen (CI): erkennung, fenster, programm

### `599b_fenster_smalltv.py` · 447 Zeilen
Zusatz-Bildschirm SmallTV (Teil 552) – Einstellungen (Web und Fenster lesen dieselben Listen), Abschnitt im Fenster (Liste, Testbild, Suche, Einrichtung mit QR-Codes), deutsche Texte der Webseite, Selbsttest mit einem nachgebauten Gerät (Firmware-Macken).
- Einstieg (Kopf): _stv_tk_build_section() (App._build_section), _stv_tk_panel(), Einträge in TOGGLES / SLIDERS
- Entscheide (Kopf): Alarm-Animation auf jedem Bildschirm, Live-Bild ohne Einblendungen (Besitzer 30.10.2026)
- Funktionen: `_stv_tk_build_section`, `_stv_tk_panel`, `_stv_fake_server`, `smalltv_selftest`, `smalltv_rot_selftest`
- Einstellungen: `stv_on`, `stv_animals`, `stv_person_pic`, `stv_night`, `stv_night_brt`, `stv_alarm_s`, `stv_alarm_keep_min`, `stv_bright_s`, `stv_gap_s`, `stv_clock_min`
- überschreibt: `App._build_section` (588)
- wird überschrieben von: `App._build_section` → 599c, 639c … (27 Teile, zuletzt 639zzzzzzzzzzzp)
- nutzt: 552_smalltv (StvDev, stv_edit, stv_files, stv_img …); 553_smalltv_wechsel (stv_hide_persons, stv_live_frame, stv_per_day, stv_render_alarm_gif …); 285_simwerte (simvals_take); 570_fenster (Toggle); 573_app_schluessel (_ak_tk_line); 587_qr_codes (qr_tk_dialog)
- Themen (CI): fenster, programm, simulator
- Tests: Selbsttest `smalltv_rot_selftest`, `smalltv_selftest`

### `599c_fenster_led.py` · 690 Zeilen
Status-LED und Tasten (163a) – Einstellungen (Web und Fenster lesen dieselben Listen, Gruppe «Licht & Ton»), Statuszeile «LED: Wachsam (orange)», «LED testen», «Alarm quittieren», Blinki in der Kopfzeile zwinkert mit der LED, Simulator (state «led», world_reply «buttons»), Anleitung, Selbsttest.
- Einstieg (Kopf): led_routes() / _599c_routes (/api/led, ROUTE_HOOKS), led_api(), LED_JS, _led_tk_panel(), Einträge in TOGGLES / SLIDERS / TEXTS
- Entscheide (Kopf): Blinksprache (Besitzer 01.12.2026); «Alarm quittieren» auch in der Alarm-Karte (Besitzer, 2.98.50)
- Funktionen: `led_btn_gpio_pairs`, `_sens_used_gpios_led_free`, `_tcp_599c`, `_um_599c`, `led_pin_rule_migrate`, `sens_used_gpios`, `siren_alarm`, `sim_state`, `simvals_take`, `led_api`, `led_routes`, `_599c_routes`, `led_web_de_refresh`, `_led_tk_build_section`, `_led_tk_panel`, `_led_tk_ack_row`, `led_selftest`
- Klassen: `_LedFakePCA` (2 Methoden)
- Routen: `/api/led (POST)`
- Einstellungen: `led_on`, `led_alarm_blink`, `led_fault_pulse`, `led_det_flash`, `led_heartbeat`, `led_sig_seen`, `led_sig_guests`, `led_sig_light`, `led_sig_rec`, `led_sig_follow`, `led_sig_net`, `led_sig_update`, `led_sig_listen`, `btn_on`, `btn_allow_arm`, `btn_allow_disarm`, `btn_allow_siren`, `btn_allow_ack`, `btn_notify_off`, `led_bright`, `led_night_bright`, `led_hb_min`, `led_seen_s`, `led_ch_r`, `led_ch_g`, `led_ch_b`, `btn_long_s`, `btn_debounce_ms`, `led_col_off`, `led_col_watch`, `led_col_full`, `led_col_seen`, `led_col_guests`, `led_col_light`, `led_col_rec`, `led_col_follow`, `led_col_net`, `led_col_update`, `led_col_listen`, `led_night`, `led_common`, `btn_gpio_protect`, `btn_gpio_ack`
- überschreibt: `App._build_section` (599b); `sens_used_gpios` (280); `sim_state` (591); `simvals_take` (557); `siren_alarm` (396)
- wird überschrieben von: `App._build_section` → 639c, 639d … (26 Teile, zuletzt 639zzzzzzzzzzzp); `led_routes` → 639zzzzzzzl; `sens_used_gpios` → 639zi; `sim_state` → 635a, 639d … (6 Teile, zuletzt 639zzzzzg); `simvals_take` → 639y, 639z … (4 Teile, zuletzt 639zzzzzt); `siren_alarm` → 639zzzzzg
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_599c`, `CFG_MIGRATIONS` ← `_um_599c`, `ROUTE_HOOKS` ← `_599c_routes`
- nutzt: 163a_status_led (LedButton, led_ack, led_alarm, led_button_event …); 639zzzzzzzzzzt_tasten_frei_hardware (xbtn_gpio_used, xbtn_sim, xbtn_summary); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 070_hardware_servos_licht (light_out_pairs); 100_akku (ups_x12_pins); 250_klatschen_bluetooth_ton (siren_alarm); 280_sms_sensoren_sturm_gps_solar (sens_used_gpios); 285_simwerte (simvals_take) · +3 Teile
- genutzt von: 2 Teilen
- Themen (CI): fenster, hardware, programm
- Tests: `werkzeuge/led_blinksprache_test.py`, `werkzeuge/tasten_frei_test.py` · Selbsttest `led_selftest`

### `599d_fenster_nacht.py` · 68 Zeilen
Nacht-Testlauf im Fenster (Karte im Reiter Simulator: Stand, letzter Bericht, Start / Abbrechen nur für den Besitzer, Bericht im Browser).
- Einstieg (Kopf): _tk_nacht_txt(), _tk_sim_head()
- Entscheide (Kopf): Start / Abbrechen nur für den Besitzer, im Bedienermodus nur Berichte (Nacht-Testlauf, Besitzer 31.10.2026)
- Funktionen: `_tk_nacht_txt`, `_tk_sim_head`
- überschreibt: `_tk_sim_head` (599a)
- nutzt: 579b_nacht_testlauf (nacht_may, nacht_push_text, nacht_runs, nacht_start …); 572_fenster_reiter (_tk_sim_head)
- Themen (CI): erkennung, fenster, programm

### `599e_uebersetzungen_nacht.py` · 144 Zeilen
Übersetzungen und Anleitungs-Absatz zum Nacht-Testlauf (Teile 579b / 599d).
- Einstieg (Kopf): _HX_nacht (hx_register), Anleitungs-Absatz in HELP_PAGE
- Themen (CI): erkennung, programm, web

### `599f_fenster_fehlperson.py` · 89 Zeilen
Fenster: Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418), gleicher Text und gleiche Knöpfe wie im Web.
- Einstieg (Kopf): _app_fixp_card() (App._fixp_card), _fx_tk_refresh() (App._refresh)
- Entscheide (Kopf): Karte auch im Fenster (Entscheid Besitzer 31.10.2026)
- Funktionen: `_app_fixp_card`, `_fx_tk_refresh`, `fixp_tk_selftest`
- überschreibt: `App._refresh` (595)
- ergänzt: `App._fixp_card`
- nutzt: 418_feste_fehlperson (fixp_answer, fixp_state)
- Themen (CI): erkennung, fenster, programm
- Tests: Selbsttest `fixp_tk_selftest`

### `600_uebersetzungen_rm.py` · 2040 Zeilen
Übersetzungen Rätoromanisch, Anleitungen.
- Einstieg (Kopf): TRX["fr" | "it" | "rm"].update, HELP_X, _HX… (hx_register)
- Entscheide (Kopf): Anleitung fr / it / rm gleich nachgeführt wie 540 (Besitzer 15.12.2026): X1206 als Standard, einrichten.sh statt pip, keine «(dès / da / a partir da X.Y.Z)»-Vermerke
- Themen (CI): programm, web

### `601_uebersetzungen_guide.py` · 100 Zeilen
Übersetzungen des Guides (Erklärungen beim ersten Öffnen, 2.98.9).
- Einstieg (Kopf): _HX_GUIDE (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte des Guides (586)
- Themen (CI): programm, web

### `602_uebersetzungen_alarm.py` · 134 Zeilen
Übersetzungen der Alarm-Extras (Teil 066 / 571, 2.98.13).
- Einstieg (Kopf): _HX_ALARM (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte der Alarm-Extras (066 / 571)
- Themen (CI): programm, push, web

### `603_uebersetzungen_nachlauf.py` · 31 Zeilen
Übersetzungen zum Nachlauf des Konzept-Checks (Teil 577 und die kleinen Änderungen in 135, 460, 470, 523, 530, 540).
- Einstieg (Kopf): _HX_NACHLAUF (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte von 577 und den kleinen Änderungen in 135, 460, 470, 523, 530, 540
- Themen (CI): programm, web

### `604_uebersetzungen_erkennung.py` · 143 Zeilen
Übersetzungen für Gehtest, Entfernung, Wärmebild-Personen und Akku-Sparen (2.98.13).
- Einstieg (Kopf): _HX_ERKENNUNG (über hx_register (560): Deutsch + TRX fr / it / rm), _help_erk() (Abschnitt in HELP_PAGE de / en und HELP_X fr / it / rm)
- Funktionen: `_help_erk`
- Themen (CI): erkennung, programm, web

### `605_uebersetzungen_konzept.py` · 101 Zeilen
Übersetzungen der Konzept-Bereinigung (Assistent «Erkennung verbessern», Modi, 6 Reiter im Fenster, Simulator-Einstellungen).
- Einstieg (Kopf): _HX_KONZEPT (über hx_register (560): Deutsch + TRX fr / it / rm) – Assistent «Erkennung verbessern», Modi, Reiter im Fenster, Simulator-Einstellungen
- Themen (CI): programm, web

### `606_uebersetzungen_game.py` · 25 Zeilen
Übersetzungen der Spiel-Verbesserungen (Schnellstart im Assistenten, Duell, Tipps der Zuschauer, Stufen).
- Einstieg (Kopf): _HX_GAME (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Verbesserungen
- Themen (CI): programm, spiele, web

### `607_uebersetzungen_modell.py` · 40 Zeilen
Übersetzungen «Eigenes KI-Modell» (Teil 195).
- Einstieg (Kopf): _HX_MODELL (über hx_register (560): Deutsch + TRX fr / it / rm) – «Eigenes KI-Modell» (195)
- Themen (CI): erkennung, programm, web

### `608_uebersetzungen_verlauf.py` · 123 Zeilen
Übersetzungen für Zeitleiste der Nacht, Wochenbericht und Gesichter verpixeln (2.98.14).
- Einstieg (Kopf): _HX_VERLAUF (über hx_register (560): Deutsch + TRX fr / it / rm), _help_verlauf() (Abschnitt in HELP_PAGE und HELP_X)
- Funktionen: `_help_verlauf`
- Themen (CI): medien, programm, web

### `609_uebersetzungen_robust.py` · 145 Zeilen
Übersetzungen und Anleitung für Speicherkarte schonen, Selbstheilung, eine Simulator-Sperre (2.98.13).
- Einstieg (Kopf): _HX_ROBUST (über hx_register (560): Deutsch + TRX fr / it / rm), _help_sd() (Abschnitt in HELP_PAGE und HELP_X)
- Funktionen: `_help_sd`
- Themen (CI): programm, web

### `610_anleitung_ergaenzungen.py` · 219 Zeilen
Anleitung: Ergänzungen in allen Sprachen.
- Einstieg (Kopf): _help_insert(), _help_298() (Abschnitte in HELP_PAGE und HELP_X), MSG_DEFAULTS fr / it / rm (Push-Texte)
- Funktionen: `_help_insert`, `_help_298`
- Themen (CI): programm, web

### `611_uebersetzungen_users.py` · 232 Zeilen
Übersetzungen und Anleitung «Benutzer und Handys» (Rollen, Zeitfenster, Handy verknüpfen, Push pro Benutzer; Teile 040, 041, 547, 573).
- Einstieg (Kopf): _HX_USERS (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*USRDE*/ = deutsche Texte), _help_users() (HELP_PAGE / HELP_X)
- Funktionen: `_help_users`
- nutzt: 041_benutzer_zugang (users_selftest)
- Themen (CI): programm, rechte, web
- Tests: Selbsttest `users_selftest` (041)

### `611a_uebersetzungen_geraete.py` · 40 Zeilen
Texte der Geräteliste (Vertrauenswürdige Geräte: umbenennen, zusammenfassen, Filter, alte Geräte) und der Fernzugriff-Meldung am Pi – Deutsch, Französisch, Italienisch, Romanisch.
- Einstieg (Kopf): _HX_GERAETE (hx_register), WEB_PAGE (/*TRUSTDE*/ = deutsche Texte der Karte, Teil 530 trustLoad)
- Entscheide (Kopf): Besitzer 15.12.2026 08:07 (Teil 042); 4.97.1: «pro Benutzer + Geräteart EINE Karte … – alle zusammenfassen?» (Besitzer 15.12.2026, Codewort 17:39–17:40)
- Themen (CI): hardware, programm, web

### `612_uebersetzungen_spielA.py` · 19 Zeilen
Übersetzungen der «Wächter-Werkzeuge» (Teil 543, Spielkonzept: Energie, Licht, Sirene, Scan, Zoom).
- Einstieg (Kopf): _HX_SPIELA (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*WAECHTERDE*/ = deutsche Texte)
- Themen (CI): programm, spiele, web

### `613_uebersetzungen_sicher.py` · 217 Zeilen
Übersetzungen zu Teil 578 («Sicher»: Aus nur mit PIN, Push nach Stromausfall, Fehlerseiten, Rotlicht-Ansicht, Bildschirmleser, Aufnahmen nach Tagen löschen, Push ohne Bild) und die Anleitung dazu.
- Einstieg (Kopf): _HX_SICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_sicher() (HELP_PAGE / HELP_X)
- Funktionen: `_help_sicher`
- Themen (CI): programm, rechte, web

### `614_uebersetzungen_training.py` · 26 Zeilen
Übersetzungen «KI trainieren» / eigenes Modell von selbst aktualisieren (Teile 195, 196, 579).
- Einstieg (Kopf): _HX_TRAINING (über hx_register (560): Deutsch + TRX fr / it / rm) – «KI trainieren» (195, 196, 579)
- Themen (CI): erkennung, programm, web

### `615_uebersetzungen_nopisim.py` · 12 Zeilen
Übersetzungen «kluge Runde» als Unterschalter von «Patrouille» (2.98.41).
- Einstieg (Kopf): _HX_NOPISIM (über hx_register (560): Deutsch + TRX fr / it / rm) – «kluge Runde»
- Themen (CI): programm, simulator, web

### `616_uebersetzungen_spiel2.py` · 11 Zeilen
Übersetzungen der Spiel-Extras (Wetterwechsel, Tarn-Sachen, Diebstahl, Lern-Punkte; Simulator 3D-4.x).
- Einstieg (Kopf): _HX_SPIEL2 (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Extras
- Themen (CI): programm, spiele, web

### `617_uebersetzungen_platz.py` · 11 Zeilen
Übersetzungen «Dein Platz» (früher «Zwilling deines Platzes», Aufräumen 29.10.2026).
- Einstieg (Kopf): _HX_PLATZ (über hx_register (560): Deutsch + TRX fr / it / rm) – «Dein Platz»
- Themen (CI): erkennung, programm, web

### `618_uebersetzungen_kisicher.py` · 121 Zeilen
Übersetzungen «KI-Daten aufräumen» (Teil 197) und «Anmelden nur verschlüsselt» (Teil 574).
- Einstieg (Kopf): _HX_KISICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_kisicher() (HELP_PAGE / HELP_X)
- Funktionen: `_help_kisicher`
- Themen (CI): erkennung, programm, web

### `619_uebersetzungen_simdopp.py` · 14 Zeilen
Übersetzungen der Aufräum-Punkte «Spiel-Karte schlank», «Dinge wegnehmen zusammenlegen», «Sim-Schalter nur einmal», «Unsichtbar-Trank» (2.98.24).
- Einstieg (Kopf): _HX_SIMDOPP (über hx_register (560): Deutsch + TRX fr / it / rm)
- Themen (CI): programm, simulator, web

### `620_daten_produktseite.py` · 26916 Zeilen
Daten: Produktseite für Gäste (/info/).
- Einstieg (Kopf): info_html(ver, web) (Gästeseite /info/, Route in 550; ver 1 = diese Seite, 2 = 620a; web = Seite für den Webspace, 639zzzh), info_ver(), INFO_FILTERS (fn(html, ver)), INFO_WEB_SKIP (nur auf dem Gerät), INFO_HTML_GZ (gzip + base64), INFO_INJECT, INFO_MSGS, _um_620_v2only() (CFG_MIGRATIONS)
- Entscheide (Kopf): Zwei Gästeseiten parallel, ab Werk v2 (CFG info_standard), v1 über «?v=1» (Besitzer 13.12.2026); nur noch v2, kein Umschalter, «?v=» wirkt nicht mehr; v1 bleibt im Programm, Schalter «Besucherseite: Version 1 verwenden» im Entwickler (info_standard 1), gilt für /info/ und die Homepage (Besitzer 19.12.2026); Geräte mit info_standard 1 einmalig auf 2 zurück (_um_620_v2only in CFG_MIGRATIONS, Besitzer 19.12.2026 Codewort); Anfrage-Formular direkt in v2 behalten (Besitzer 19.12.2026)
- Funktionen: `_um_620_v2only`, `info_ver`, `info_html`
- Einstellungen: `info_standard`
- trägt ein: `CFG_MIGRATIONS` ← `_um_620_v2only`
- genutzt von: 6 Teilen
- Themen (CI): homepage, programm
- Tests: `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/produktbilder_test.py`

### `620a_daten_produktseite_v2.py` · 12935 Zeilen
Daten: Gästeseite v2 (/info/, neue Fassung «MoveEye Gästeseite v2», Besitzer 13.12.2026).
- Einstieg (Kopf): INFO2_HTML_GZ (gzip + base64; gelesen von info_html(2), Teil 620; Wörterbuch, Anfrage-Formular und Fusszeile: 639zzzzea)
- Entscheide (Kopf): v2 mit den neuen Bildern fest als Vorlage (Besitzer 13.12.2026); ab 19.12.2026 die einzige Gästeseite auf /info/ und der Homepage (v1 nur mit dem Schalter im Entwickler, Besitzer 19.12.2026)
- Themen (CI): homepage, programm
- Tests: `werkzeuge/gaesteseite_v2_test.py`

### `621_uebersetzungen_sicher3.py` · 185 Zeilen
Übersetzungen zu Teil 573 (App-Schlüssel, Sicherheit an einem Ort) und zur Rotlicht-Ansicht (578), Anleitung «Sicherheit und App-Schlüssel».
- Einstieg (Kopf): _HX_sicher3 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AKDE*/ = deutsche Texte), _help_sicher3() (HELP_PAGE / HELP_X)
- Funktionen: `_help_sicher3`
- Themen (CI): programm, rechte, web

### `622_uebersetzungen_info.py` · 171 Zeilen
Übersetzungen zu 584 (Rückmeldung von überall, «Über MoveEye»).
- Einstieg (Kopf): _HX_INFO (über hx_register (560): Deutsch + TRX fr / it / rm), HELP_INFO (Zeilen in HELP_X)
- Themen (CI): programm, web

### `623_uebersetzungen_pad2.py` · 79 Zeilen
Übersetzungen des einen Controller-Konzepts (542 MWPad, 538 Controller-Ansicht, 470).
- Einstieg (Kopf): _HX_pad2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (deutsche Texte vor <style id="pv-css">)
- Themen (CI): hardware, programm, web

### `624_uebersetzungen_platzein.py` · 231 Zeilen
Übersetzungen und Anleitung «Platz einrichten» (317, 537, 582) und «Blickwinkel der Kamera» (318).
- Einstieg (Kopf): _HX_PLATZEIN (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--PLACEJS--> = Skript von 537), _help_platzein() (HELP_PAGE / HELP_X)
- Funktionen: `_help_platzein`
- nutzt: 537_web_platz (_place_main_js)
- Themen (CI): erkennung, programm, web

### `625_uebersetzungen_qr.py` · 137 Zeilen
Übersetzungen der QR-Codes (Teil 585: Knopf neben Links, Galerie, Druckseite, Fenster).
- Einstieg (Kopf): _HX_QR (über hx_register (560): Deutsch + TRX fr / it / rm) – QR-Codes (585)
- Themen (CI): programm, rechte, web

### `626_uebersetzungen_live.py` · 92 Zeilen
Übersetzungen der neu angeordneten Live-Seite (536, Web) und des Fensters (570).
- Einstieg (Kopf): _HX_live (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE*/ = deutsche Texte)
- Themen (CI): erkennung, programm, web

### `627_uebersetzungen_live2.py` · 85 Zeilen
Übersetzungen zu 2.98.29 Live-Seite (ein Bearbeiten-Modus, «Für alle Geräte», Grösse) und Fenster-«Ansicht» (536, 581).
- Einstieg (Kopf): _HX_live2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE2*/ = deutsche Texte)
- Themen (CI): erkennung, programm, web

### `628_uebersetzungen_padview.py` · 68 Zeilen
Übersetzungen der «Controller-Ansicht» der Live-Seite (538).
- Einstieg (Kopf): _HX_padview (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PVDE*/ = deutsche Texte)
- Themen (CI): hardware, programm, web

### `629_uebersetzungen_kopfauto.py` · 66 Zeilen
Übersetzungen «Automatische Kopfbewegung» (Teile 162, 582, 2.98.30).
- Einstieg (Kopf): _HX_KOPFAUTO (über hx_register (560): Deutsch + TRX fr / it / rm) – «Automatische Kopfbewegung» (162, 582)
- Themen (CI): programm, web

### `630_almanach.py` · 696 Zeilen
Extras: Überlebens-Almanach.
- Einstieg (Kopf): ALMANAC (Kapitel -> Artikel), ALM_PAGE (/almanach, Route in 550, auch für Gäste), almanac_tip() (Tipp des Abends), alm_notfall_seite()
- Entscheide (Kopf): in der Hülle von «Mehr» bleibt die eigene Leiste sichtbar, ohne eigenes ✕ / «‹ Mehr» (Besitzer 13.12.2026); neue Artikel und Kapitel «Winter» (Besitzer 18.12.2026 18:05); die Seite in der Sprache von MoveEye: __TX__ / T() für die Texte der Seite, Artikel mit deutschem Titel als Schlüssel, Hinweis auf Rätoromanisch, Fusszeile «übersetzt, nicht geprüft» (639zzu_almanach_sprachen, Besitzer 18.12.2026 18:16)
- Funktionen: `alm_notfall_seite`, `almanac_tip`
- genutzt von: 3 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `631_uebersetzungen_spielB.py` · 123 Zeilen
Übersetzungen und Anleitung zu «Mensch gegen KI» und «Online über das WLAN hinaus» (343, 543, 592).
- Einstieg (Kopf): _HX_SPIELB (über hx_register (560): Deutsch + TRX fr / it / rm), _help_spielb() (HELP_PAGE / HELP_X)
- Funktionen: `_help_spielb`
- Themen (CI): programm, spiele, web

### `632_uebersetzungen_aufr.py` · 119 Zeilen
Übersetzungen der Aufräum-Runde (Servos an einem Ort, Kurzbefehl-Schlüssel = App-Schlüssel, Zonen «nur melden» / «bleibt am Platz», Abschrecken mit Ziel, Tierart-Gruppe …).
- Einstieg (Kopf): _HX_AUFR (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AUFRDE*/), ZONES_PAGE (/*ZAUFRDE*/), aufr_selftest()
- Funktionen: `aufr_selftest`
- Themen (CI): programm, web
- Tests: Selbsttest `aufr_selftest`

### `633_uebersetzungen_guide2.py` · 477 Zeilen
Übersetzungen Guide 2 (Einrichtung schnell / ausgiebig, Rundgänge, Tipps & Tricks, «?» bei Einstellungen, Tipp des Tages, Werkseinstellungen).
- Einstieg (Kopf): _HX_GUIDE2 (über hx_register (560): Deutsch + TRX fr / it / rm), _help_guide2() (HELP_PAGE / HELP_X)
- Funktionen: `_help_guide2`
- Themen (CI): programm, web

### `634_uebersetzungen_ausl.py` · 42 Zeilen
Übersetzungen für den «Auslöser» (Teil 539: Fadenkreuz, runder Knopf, R2, Test-Postfach).
- Einstieg (Kopf): _HX_AUSL (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AUSLDE*/ = deutsche Texte)
- Themen (CI): programm, web

### `635_uebersetzungen_blinki.py` · 55 Zeilen
Übersetzungen zu Blinki (Teil 589, die Figur der Einrichtung und der Rundgänge) und eine Zeile in der Anleitung.
- Einstieg (Kopf): _HX_BLINKI (über hx_register (560): Deutsch + TRX fr / it / rm), _help_blinki() (Zeile in HELP_PAGE / HELP_X)
- Funktionen: `_help_blinki`
- Themen (CI): blinki, programm, web

### `635a_spieltest.py` · 252 Zeilen
Spieltest-Meldungen (Paket «Spieltest-Assistent», Besitzer 31.10.2026) – der Spieltest-Assistent des 3D-Simulators meldet jede fertige Runde kurz, MoveEye schickt sie über seinen Push (nur mit dem Schalter «Spieltest-Meldungen», Gruppe Entwickler).
- Einstieg (Kopf): spieltest_feed() (aus 350 SimLink.tick), spieltest_send(), spieltest_set(), SPIELTEST, Schalter spieltest_push (TOGGLES)
- Entscheide (Kopf): Paket «Spieltest-Assistent» (Besitzer 31.10.2026); der Simulator darf den Schalter nur ausschalten, einschalten nur in MoveEye (Code-Prüfung M1, 31.10.2026)
- Funktionen: `spieltest_clean`, `spieltest_due`, `spieltest_join`, `spieltest_flush`, `spieltest_feed`, `_spieltest_take`, `spieltest_payload`, `spieltest_send`, `spieltest_set`, `sim_state`, `spieltest_selftest`
- Einstellungen: `spieltest_push`
- überschreibt: `sim_state` (599c)
- wird überschrieben von: `sim_state` → 639d, 639u … (5 Teile, zuletzt 639zzzzzg)
- nutzt: 060_sicherung_schutz_klima (Notifier); 065_nachrichten (msglog_add); 110_netz_wlan (_run); 285_simwerte (sim_net_down); 290_simulator_verbindung (sim_state)
- genutzt von: 1 Teilen
- Themen (CI): programm, spiele
- Tests: Selbsttest `spieltest_selftest`

### `635b_push_kurz.py` · 792 Zeilen
Kurze Push-Nachrichten (Paket «Handy-Mitteilungen kurz», Besitzer 31.10.2026): ein Aufbau für alle Meldungen (Titel kurz mit Symbol, höchstens eine Zeile Text, Bild wo sinnvoll, nie JSON), im Simulator-Betrieb nur Alarme aufs Handy (Schalter «Im Simulator: Info-Meldungen aufs Handy», ab Werk aus), ntfy-Adresse in der Webhook-Karte geht als ntfy.
- Einstieg (Kopf): push_short(), push_long(), push_kind(), push_sim_hold(), push_frame_jpg(), push_url_is_ntfy(), PK_TEXTS, PK_TITLES
- Entscheide (Kopf): Paket «Handy-Mitteilungen kurz» (Besitzer 31.10.2026): Handy-Kanäle kurz, E-Mail vollständig (31.10.2026)
- Funktionen: `push_map`, `_pk_nomap`, `push_map_line`, `push_with_map`, `push_sms_text`, `push_url_is_ntfy`, `pk_line`, `pk_tr`, `pk_trf`, `_pk_tpl`, `_pk_match`, `_pk_fill`, `_pk_cut`, `push_kind`, `push_show_name`, `push_long`, `push_protect_on`, `push_short`, `push_frame_jpg`, `push_sim_hold`, `push_kurz_selftest`, `arm_once_selftest`, `push_map_selftest`
- Einstellungen: `sim_info_push`
- wird überschrieben von: `push_kind` → 639zz; `push_long` → 639zy; `push_short` → 639zy
- nutzt: 050_meldungen_push (msg_template, render_msg); 280_sms_sensoren_sturm_gps_solar (gps_map_link, osm_link); 060_sicherung_schutz_klima (Notifier); 130_scharf_profile_modi (arm_tick); 138_makeover_design (ev_icon); 635c_push_ohne_wlan (push_net_label)
- genutzt von: 12 Teilen
- Themen (CI): programm, push
- Tests: `werkzeuge/stille_fehler_test.py` · Selbsttest `arm_once_selftest`, `push_kurz_selftest`, `push_map_selftest`

### `635c_push_ohne_wlan.py` · 103 Zeilen
Kein WLAN-Name in ausgehenden Meldungen (Datenschutz, Besitzer 01.11.2026): Push, ntfy, Telegram, Pushover, Web-Push, E-Mail, SMS, Webhook und das Test-Postfach zeigen statt der SSID nur einen Platzhalter («bekanntes WLAN»).
- Einstieg (Kopf): push_no_ssid() (Sicherheitsnetz in 060 Notifier._dispatch), push_net_label(), push_ssids()
- Entscheide (Kopf): Kein WLAN-Name in ausgehenden Meldungen (Datenschutz, Besitzer 01.11.2026)
- Funktionen: `push_net_label`, `push_ssids`, `push_no_ssid`, `push_no_ssid_selftest`
- wird überschrieben von: `push_ssids` → 639zzzzy
- nutzt: 635b_push_kurz (pk_tr, push_long); 060_sicherung_schutz_klima (Notifier)
- genutzt von: 6 Teilen
- Themen (CI): hardware, programm, push
- Tests: Selbsttest `push_no_ssid_selftest`

### `635d_ntfy_themen.py` · 577 Zeilen
ntfy-Pushes nach Themen sortiert (Besitzer 08.12.2026): Alarm (das bisherige Thema), Info, Gerät, Claude – je ein eigenes ntfy-Thema, damit die App sie getrennt zeigt; Schalter «Pushes nach Themen sortieren» (ab Werk an), eigene Namen optional, Karte «Themen abonnieren» (nur Administrator).
- Einstieg (Kopf): ntfy_cat(), ntfy_topic_url(), ntfy_topics_active(), ntfy_topics_routes() (/api/ntfythemen, über sx_routes), NT_CATS, NT_TITLES
- Entscheide (Kopf): vier ntfy-Themen Alarm / Info / Gerät / Claude, Schalter aus = alles an notify_url (Besitzer 08.12.2026); Feedback-Thema des Entwicklers nur mit Entwickler-Bereich sichtbar; Karte frischt sich nach Änderungen auf (10.12.2026)
- Funktionen: `_nt_variants`, `ntfy_cat`, `ntfy_base`, `ntfy_topics_active`, `ntfy_topic_name`, `ntfy_topic_url`, `ntfy_where`, `ntfy_mask`, `ntfy_display`, `_nt_links`, `ntfy_topics_info`, `ntfy_test_all`, `ntfy_topics_routes`, `sx_routes`, `_help_nt`, `ntfy_topics_selftest`
- Routen: `/api/ntfythemen (POST)`
- Einstellungen: `ntfy_topics_on`, `ntfy_topic_info`, `ntfy_topic_geraet`, `ntfy_topic_claude`
- überschreibt: `sx_routes` (579a)
- wird überschrieben von: `sx_routes` → 639zzzzp, 639zzzzz_akku_luecken … (6 Teile, zuletzt 639zzzzzzx)
- nutzt: 635b_push_kurz (push_kind, push_url_is_ntfy); 030_zonen_anwesenheit_zeitplaene (set_text); 050_meldungen_push (_hdr); 060_sicherung_schutz_klima (Notifier); 258_entwickler (dev_available); 370_rueckmeldung_teilen_abschreckung (_fb_urls); 578_sicher (sx_routes)
- genutzt von: 2 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/ntfy_themen_test.py`, `werkzeuge/pi_klopft_an_test.py`, `werkzeuge/push_pause_test.py`, `werkzeuge/stille_fehler_test.py` · Selbsttest `ntfy_topics_selftest`

### `636_werkseinstellungen_stand.py` · 10 Zeilen
Werkseinstellungen – die Standardwerte aller Teile, bevor die gespeicherten Einstellungen geladen werden (für «Auf Werkseinstellungen zurücksetzen», 586).
- Einstieg (Kopf): FACTORY_CFG (Kopie von CFG, bevor 640 die gespeicherten Einstellungen lädt; für «Auf Werkseinstellungen zurücksetzen», 586)
- Themen (CI): programm, update

### `637_uebersetzungen_servo.py` · 164 Zeilen
Übersetzungen Servo-Bewegung, Not-Aus, Teach-in und Servo-Diagnose (072, 074, 076, 539, 588); füllt das Skript der Live-Seite ein.
- Einstieg (Kopf): _HX_SERVO (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--SERVOJS--> = servo_live_js(), Skript von 539)
- nutzt: 541_web_servo (servo_live_js)
- Themen (CI): hardware, programm, web

### `638_uebersetzungen_bildlade.py` · 16 Zeilen
Übersetzungen «Bild wird geladen» (Platzhalter ⏳ auf dem Live-Bild, 2.98.38).
- Einstieg (Kopf): _HX_BILDLADE (Schleife: DE + TRX fr / it / rm) – «Bild wird geladen»
- Themen (CI): programm, web

### `639_uebersetzungen_falearn.py` · 16 Zeilen
Übersetzungen «Lernbilder prüfen» (Fehlalarme aus den Spielen, 148).
- Einstieg (Kopf): _HX_FALEARN (über hx_register (560): Deutsch + TRX fr / it / rm) – «Lernbilder prüfen» (148)
- Themen (CI): erkennung, programm, web

### `639a_uebersetzungen_push.py` · 209 Zeilen
Übersetzungen und «?»-Texte der neuen Push-Nachrichten (Teile 531a, 571a, 579a), dazu: was beim Zurücksetzen bleibt.
- Einstieg (Kopf): _HX_PUSH (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PXDE*/), SET_HELP («?»-Texte), FACTORY_KEEP (bleibt beim Zurücksetzen)
- Themen (CI): programm, push, web

### `639b_uebersetzungen_menu.py` · 411 Zeilen
Übersetzungen (DE / FR / IT / RM / EN) der Menü-Struktur 2 (Teil 639c): neue Gruppen und Teile, kurze Beschriftungen (die lange steht im «?»).
- Einstieg (Kopf): _HX_MENU, _HX_MENU_SHORT (DE + TRX fr / it / rm), MENU_EN, MENU_SHORT (kurze Beschriftungen für 639c), WEB_PAGE (I18N.de ergänzt)
- Themen (CI): programm, web

### `639c_menu_struktur.py` · 433 Zeilen
Menü-Struktur 2 (Besitzer 30.10.2026): Gruppen neu geteilt, Entwickler-Gruppe, Einfach = Hauptschalter + zugeklappte Feineinstellungen, kurze Beschriftungen mit «?».
- Einstieg (Kopf): MENU_MAIN, MENU_TITLES, simple_hidden(), menu_fine() (Einfach = Hauptschalter + zugeklappte Feineinstellungen), g2_help(), tk_subs(), TK_GROUPS = Web-Gruppen
- Entscheide (Kopf): Menü-Struktur 2 (Besitzer 30.10.2026): Gruppen neu geteilt, Entwickler-Gruppe, kurze Beschriftungen mit «?»; gleiche Menüstruktur MoveEye ↔ Simulator (CLAUDE.md)
- Funktionen: `simple_hidden`, `menu_fine`, `cur_lang`, `web_texts`, `web_schema`, `_menu_short_apply`, `g2_help`, `tr`, `tk_subs`, `tk_sub_of`, `tk_sub_name`, `tk_sub_keys`, `_menu_tk_sidebar`, `_menu_tk_fold`, `_menu_tk_sub`, `_menu_tk_build_section`, `_menu_tk_subs`, `_menu_tk_keys`, `_menu_tk_deter`, `menu_selftest`
- überschreibt: `App._build_section` (599c); `App._build_sidebar` (570); `App._sub` (570); `cur_lang` (050, Ersatz); `g2_help` (586); `simple_hidden` (130); `tr` (560); `web_schema` (540); `web_texts` (030)
- wird überschrieben von: `App._build_section` → 639d, 639zw … (25 Teile, zuletzt 639zzzzzzzzzzzp); `App._build_sidebar` → 639d; `web_schema` → 639zzzzzzzzz
- nutzt: 586_guide2 (_g2_default_txt, g2_help, ui_simple_now); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs, web_texts); 570_fenster (Toggle, tk_hidden_by); 130_scharf_profile_modi (simple_hidden); 540_web_anleitung_aufnahmen (web_schema); 639zzzzzzzzzzy_pi_auftraege_karte (pa_tk)
- genutzt von: 3 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/pi_auftraege_karte_test.py`, `werkzeuge/tipps_ausblenden_test.py` · Selbsttest `menu_selftest`

### `639d_angleichen.py` · 78 Zeilen
Angleichen MoveEye ↔ Simulator (Besitzer 30.10.2026): Entwickler-Schalter geteilt (dev_area an den Simulator), Fenster «Strom» und Teil «System» mit Ausschalten / Neustart / Pause wie im Web.
- Einstieg (Kopf): sim_state() (+ «dev_area» an den Simulator), ANGL_GROUP_DE, ANGL_SYS (Teil «System» im Fenster)
- Entscheide (Kopf): Angleichen MoveEye ↔ Simulator (Besitzer 30.10.2026)
- Funktionen: `sim_state`, `_angl_build_section`, `_angl_sidebar`, `angl_selftest`
- überschreibt: `App._build_section` (639c); `App._build_sidebar` (639c); `sim_state` (635a)
- wird überschrieben von: `App._build_section` → 639zw, 639zz … (24 Teile, zuletzt 639zzzzzzzzzzzp); `sim_state` → 639u, 639zb … (4 Teile, zuletzt 639zzzzzg)
- nutzt: 290_simulator_verbindung (sim_state)
- Themen (CI): programm, web
- Tests: Selbsttest `angl_selftest`

### `639e_uebersetzungen_angl.py` · 16 Zeilen
Übersetzungen «Angleichen MoveEye ↔ Simulator» (639d, 470, 530, 549).
- Einstieg (Kopf): _HX_ANGL (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (I18N.de ergänzt)
- Themen (CI): programm, web

### `639f_uebersetzungen_led.py` · 139 Zeilen
Übersetzungen der Status-LED und der Tasten (163a / 599c) und der Platz im Fenster (Gruppe «Licht & Ton», nach der Menü-Struktur 639c).
- Einstieg (Kopf): _HX_LED (über hx_register (560): Deutsch + TRX fr / it / rm), Platz der Status-LED in TK_GROUPS («Licht & Ton»)
- nutzt: 599c_fenster_led (led_web_de_refresh)
- Themen (CI): hardware, programm, web

### `639g_uebersetzungen_entdecken.py` · 31 Zeilen
Übersetzungen der Kachel «Entdeckungen» der Simulator-Zentrale (139, Erlebniswelt 20–23 – Entdeckungsbuch des 3D-Simulators).
- Einstieg (Kopf): _HX_DISC (über hx_register (560): Deutsch + TRX fr / it / rm) – Kachel «Entdeckungen» (139)
- Themen (CI): erkennung, programm, web

### `639i_spielbereich.py` · 682 Zeilen
Reiter «Spielen» (Paket «Spielbereich», Besitzer 31.10.2026; Geschichten-Menü) – Kopfzeile (Stufe, Spielstand), «Weiterspielen»-Hinweis, Regal «Geschichten» (Karten nur zum Anschauen), «Entdecken» (Orte der Reihe nach), Blinki; Web /play und Fenster-Reiter, Daten vom 3D-Simulator (spielbereich.gd).
- Einstieg (Kopf): play_page() (/play), play_state(), play_do() (/api/play), _639i_routes() (in ROUTE_HOOKS), _tk_play_tab() (Fenster); Programmtext in der ZIP (PLAY_PY, zd_exec)
- Entscheide (Kopf): Geschichten-Menü wie im Simulator (Besitzer 31.10.2026); Kapitel «Geschichten» in der Anleitung (02.11.2026); «Die Karte des Grossvaters» ohne «Neu beginnen», wie im Simulator; ganz durchgespielt beginnt «Starten» neu bei Kapitel 1 (24.12.2026)
- Funktionen: `_play_file`, `play_state`, `play_for`, `play_story_pic`, `play_do`, `play_page`, `_639i_routes`, `_tk_play_tab`, `_tk_play_poll`, `_tk_play_act`, `_tk_play_paint`, `play_selftest`, `_help_story`
- Routen: `/play`, `/api/play (POST)`, `/sim/story_pic/<sid>.jpg`
- wird überschrieben von: `play_page` → 639zzo
- trägt ein: `ROUTE_HOOKS` ← `_639i_routes`
- nutzt: 579b_nacht_testlauf (_nacht_role, nacht_may); 589_blinki (blinki_js, blinki_tk_say); 290_simulator_verbindung (_sim_get)
- genutzt von: 2 Teilen
- Themen (CI): alle (Kern)
- Tests: Selbsttest `play_selftest`

### `639k_uebersetzungen_nebel.py` · 11 Zeilen
Übersetzungen des Nebel-Modus (411): Hinweis im Licht-Chip der Seite und des Fensters.
- Einstieg (Kopf): _HX_NEBEL (über hx_register (560): Deutsch + TRX fr / it / rm) – Nebel-Modus (411)
- Themen (CI): erkennung, programm, web

### `639l_uebersetzungen_fehlperson.py` · 58 Zeilen
Übersetzungen und Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418) auf der Hauptseite, Anleitungs-Absatz.
- Einstieg (Kopf): _HX_FIXP (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (fixp_main_js(), Karte von 418), Absatz in HELP_PAGE
- nutzt: 418_feste_fehlperson (fixp_main_js)
- Themen (CI): erkennung, programm, web

### `639m_vorfuehrung.py` · 293 Zeilen
Vorführung «Maggie und der Bergkristall» (Besitzer 31.10.2026) – live im Browser: Vollbild-Ansicht /sim/vorfuehrung ohne Bedienelemente (Bild des Simulators, Pause / Weiter / Kapitel / Beenden, am Handy tauglich), Start Kurzfassung / ganz; nur der Besitzer; Einstieg über Entwickler (Web, Fenster) und die Karte «Entwickler» der Simulator-Seite.
- Einstieg (Kopf): vf_page() (/sim/vorfuehrung), vf_do() (/api/vorfuehrung, nur der Besitzer), _639m_routes() (in ROUTE_HOOKS); Programmtext in der ZIP (VF_PY, zd_exec)
- Entscheide (Kopf): Vorführung «Maggie und der Bergkristall» live im Browser (Besitzer 31.10.2026)
- Funktionen: `vf_info`, `vf_do`, `vf_page`, `_639m_routes`, `vf_selftest`
- Routen: `/sim/vorfuehrung`, `/api/vorfuehrung (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639m_routes`
- nutzt: 579b_nacht_testlauf (_nacht_role, nacht_may)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `vf_selftest`

### `639n_trailer.py` · 602 Zeilen
Trailer der Geschichten (Besitzer 31.10.2026) – live im Browser: /sim/trailer?id=grossvater|maggie (Bild des Simulators wie /sim/vorfuehrung, startet den Trailer im Simulator), /api/trailer; Einstieg nur im Entwickler-Bereich (Einstellungen → Entwickler, Karte «Entwickler» des Reiters «Sim»); nur der Besitzer.
- Einstieg (Kopf): trl_page() (/sim/trailer), trl_do() (/api/trailer), trl_plan(), _639n_routes() (in ROUTE_HOOKS); Programmtext in der ZIP (TRL_PY, zd_exec)
- Entscheide (Kopf): Trailer der Geschichten (Besitzer 31.10.2026); Sprachausgabe im Browser, beste Stimme der Sprache (31.10.2026); Einstieg nur im Entwickler-Bereich, keine Schnell-Karte auf «Sim» (01.11.2026)
- Funktionen: `trl_info`, `trl_plan`, `trl_do`, `trl_page`, `_639n_routes`, `trl_selftest`
- Routen: `/sim/trailer`, `/api/trailer (POST)`, `/sim/trailer_ton/<nm>.wav`
- trägt ein: `ROUTE_HOOKS` ← `_639n_routes`
- nutzt: 579b_nacht_testlauf (_nacht_role, nacht_may); 290_simulator_verbindung (_sim_get); 639m_vorfuehrung (vf_page)
- Themen (CI): programm, simulator, web
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/trailer_test.gd` · Selbsttest `trl_selftest`

### `639o_bedienleiste.py` · 655 Zeilen
Bedienleiste und einklappbarer Kopf (ein gemeinsamer Baustein für jede Web-Seite mit Reitern): Kopf – Reiterzeile und Statuszeile einzeln einklappbar (Griff, roter Punkt bei Warnungen, pro Gerät gemerkt); Leiste unter den Reitern – Einfach / Experte · Symbole farbig / schlicht · Beim Start: Nur Gruppen · Alle zuklappen / Meine Ansicht (639r; lange drücken: Nur Gruppen) / Alle aufklappen.
- Einstieg (Kopf): _pf_mwb() (in PAGE_FILTERS: Baustein auf jeder Seite mit Reitern), MWB_JS (paintVw(): «⇕» nur ohne Live und mit Klappkarten, Beobachter für spätere Karten 20.12.2026; Seiten-Tempo 18.12.2026: items() fragt jeden Elternteil nur einmal – shown(x, memo)), MWB_CSS, mwb_tx(), mwb_help(), window.MWB_PAGE
- Entscheide (Kopf): Kopfbereich einklappbar, beide Teile einzeln; eine einheitliche Bedienleiste oben auf jeder Seite (Besitzer 31.10.2026); Statusleiste: ein Klappknopf, zugeklappt mit Zustand, offen ohne Doppel (Besitzer 12.12.2026); «⇕» nicht mehr auf Live (Statuszeile bekommt den Platz, «👁 1» in der ersten Zeile), dafür auf jeder anderen Seite mit Klappkarten, ohne Klappkarten ausgeblendet statt grau – auch wenn Karten später kommen (Besitzer 20.12.2026)
- Funktionen: `mwb_tx`, `mwb_help`, `_pf_mwb`, `_mwb_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_mwb`
- genutzt von: 1 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/joystick_klappen_test.py`, `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/led_punkte_test.py`, `werkzeuge/leiste_test.py`, `werkzeuge/seiten_tempo_test.py`, `werkzeuge/wasdas_zoom_test.py` · Selbsttest `_mwb_selftest`

### `639p_ui_gemeinsam.py` · 3802 Zeilen
gemeinsame Menü-Datei MoveEye ↔ MoveEye Sim (simulator3d/ui_gemeinsam.json, P1 «totale Integration», Besitzer 31.10.2026): Gruppen-IDs, Namen, Symbole, Reihenfolge, Texte der Leiste, geteilte Einstellungen; Selbsttest prüft beide Seiten dagegen.
- Einstieg (Kopf): UI_GEMEINSAM (simulator3d/ui_gemeinsam.json, von bauen.py eingebettet – nicht von Hand ändern), ui_gem_tr(), ui_gem_gid(), ui_gem_groups(), sim_features(), ui_gem_check()
- Entscheide (Kopf): eine Einfach/Experte-Wahl, eine Sprache, Auf-/Zuklappen nicht teilen, «Sensoren» → «Zusatzgeräte» (Besitzer 31.10.2026); Unterabschnitte und Gruppen der Einstellungen (06.12.2026); Theme bleibt pro Gerät (01.11.2026)
- Funktionen: `ui_gem_tr`, `ui_gem_gid`, `ui_gem_groups`, `sim_features`, `sim_status`, `ui_gem_check`, `ui_gem_selftest`
- überschreibt: `sim_status` (558)
- wird überschrieben von: `sim_status` → 639zb
- nutzt: 012_zusatzdaten (zd_source); 340_spiele_seiten (sim_status)
- genutzt von: 2 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/hauptdatei_groesse_test.py`, `werkzeuge/ui_gemeinsam_test.gd` · Selbsttest `ui_gem_selftest`

### `639q_schalter.py` · 255 Zeilen
Schalter aufräumen (Besitzer 01.11.2026, review_schalter): Test-Postfach in der Simulation immer an, Simulation immer mit eigenen Einstellungen, Anmelden immer verschlüsselt (vom Gerät selbst weiter ohne https), «Auch nicht signierte Versionen annehmen» nur im Entwickler-Bereich und nach 24 h von selbst aus.
- Einstieg (Kopf): _tcp_639q() (in TEXT_CHOICE_HOOKS), _um_639q() / update_mode_migrate() (in CFG_MIGRATIONS), _pf_639q() (in PAGE_FILTERS), UPDATE_MODES (update_mode off | auto | dev), VOICE_MODES, REDUCE_MOTION
- Entscheide (Kopf): Schalter aufräumen (Besitzer 01.11.2026): Test-Postfach in der Simulation immer an, Simulation immer mit eigenen Einstellungen, Anmelden immer verschlüsselt; 4 Update-Schalter werden eine Auswahl wie im Simulator
- Funktionen: `_tcp_639q`, `update_mode_migrate`, `_um_639q`, `rm_css`, `motion_head`, `_pf_639q`, `schalter_selftest`
- Einstellungen: `update_mode`, `reduce_motion`, `voice_mode`
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639q`, `CFG_MIGRATIONS` ← `_um_639q`, `PAGE_FILTERS` ← `_pf_639q`
- nutzt: 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 141_makeover_uebungen (sandbox_active); 380_updates (update_unsigned_ok); 500_web_seitenbau (app_icon_id)
- Themen (CI): programm, web
- Tests: Selbsttest `schalter_selftest`

### `639r_meine_ansicht.py` · 185 Zeilen
«Meine Ansicht» – der mittlere Knopf der Bedienleiste (639o, Fenster 570, Simulator bedienleiste.gd): die Menüs / Karten auf- und zugeklappt, wie der Benutzer sie selbst eingestellt hat; gespeichert pro Benutzer und Seite auf dem Pi (CFG ui_ansicht, /api/ansicht), auf allen Geräten gleich.
- Einstieg (Kopf): ansicht_api(), ansicht_get(), ansicht_set() (pro Benutzer und Seite), _um_639r() / ansicht_mig() (in CFG_MIGRATIONS)
- Entscheide (Kopf): der mittlere der 3 Knöpfe wird «Meine Ansicht» (Besitzer 1.11.2026); «Nur Gruppen» und «Beim Start: Nur Gruppen» bleiben (nichts entfernen ohne Zustimmung)
- Funktionen: `ansicht_user`, `_ansicht_ids`, `ansicht_clean`, `ansicht_mig`, `ansicht_get`, `ansicht_set`, `ansicht_api`, `_um_639r`, `_ansicht_selftest`
- trägt ein: `CFG_MIGRATIONS` ← `_um_639r`
- nutzt: 639o_bedienleiste (mwb_tx)
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm, web
- Tests: `werkzeuge/joystick_klappen_test.py`, `werkzeuge/live_sauber_test.py`, `werkzeuge/werkstatt_klappen_test.py` · Selbsttest `_ansicht_selftest`

### `639s_dev_zugang.py` · 242 Zeilen
schneller Zugang zum Entwickler-Bereich – langer Druck (etwa 0,8 s) aufs MoveEye-Logo.
- Einstieg (Kopf): _pf_devz() (in PAGE_FILTERS), devz_ok() (Entwickler-Bereich an UND Besitzer), DEVZ_JS, DEVZ_HOLD_MS, App._build_header (Fenster)
- Entscheide (Kopf): schneller Zugriff auf die Entwickler-Werkzeuge von möglichst überall (Besitzer 1.11.2026, Wahl 2)
- Funktionen: `devz_ok`, `_pf_devz`, `_devz_tk_build_header`, `_devz_press`, `_devz_motion`, `_devz_paint`, `_devz_pulse`, `_devz_release`, `_devz_fire`, `_devz_open`, `_devz_scroll`, `_devz_selftest`
- überschreibt: `App._build_header` (570)
- wird überschrieben von: `App._build_header` → 639sb
- trägt ein: `PAGE_FILTERS` ← `_pf_devz`
- nutzt: 579b_nacht_testlauf (_nacht_role, nacht_may); 258_entwickler (dev_available)
- Themen (CI): pi-claude, programm, rechte
- Tests: Selbsttest `_devz_selftest`

### `639sb_anzeige.py` · 632 Zeilen
«Anzeige» – 3× schnell auf das MoveEye-Logo tippen öffnet eine eigene Webseite des Besitzers (Adresse in den Einstellungen, leer ab Werk) oder, ab 5.42.0, die gespeicherte eigene Ansicht in einem kleinen Fenster.
- Einstieg (Kopf): _pf_anzeige() (in PAGE_FILTERS), ANZEIGE_JS, anzeige_url_ok() (auch für set_text, 030), anzeige_may(), _anzeige_routes() (ROUTE_HOOKS: /api/anzeige, /api/anzeige/rahmen, /ansicht, /loeschen), anzeige_view_info() / _check() / _save() / _delete(), App._build_header (Fenster), Einstellung anzeige_url
- Entscheide (Kopf): 3× aufs Logo = Anzeige, im gleichen Tab (Besitzer 23.12.2026 23:26, Codewort); Besitzer und Familie ja, Kind / Freund / «Nur ansehen» / Gäste nein; die Adresse steht auch im Pi-Fenster «Einfach» (Besitzer 24.12.2026 18:03, Codewort); eigene Ansicht im kleinen Fenster, MoveEye bleibt dahinter offen, der Alarm liegt darüber (Besitzer 27.12.2026, haupt-37, Codewort)
- Funktionen: `anzeige_url_ok`, `anzeige_may`, `anzeige_own`, `_anzeige_file`, `anzeige_view_info`, `anzeige_view_check`, `anzeige_view_save`, `anzeige_view_delete`, `_ra_anzeige`, `_anzeige_routes`, `_pf_anzeige`, `_help_anzeige`, `_anzeige_tk_build_header`, `_anzeige_tap`, `_anzeige_open`, `anzeige_selftest`
- Routen: `/api/anzeige/rahmen`, `/api/anzeige/ansicht (POST)`, `/api/anzeige/loeschen (POST)`, `/api/anzeige`
- Einstellungen: `anzeige_url`
- überschreibt: `App._build_header` (639s)
- ergänzt: `App._anzeige_tap`, `App._anzeige_open`
- trägt ein: `ROLE_HOOKS` ← `_ra_anzeige`, `ROUTE_HOOKS` ← `_anzeige_routes`, `PAGE_FILTERS` ← `_pf_anzeige`
- nutzt: 030_zonen_anwesenheit_zeitplaene (_http_ok, web_texts); 573_app_schluessel (appkey_denied)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/anzeige_logo_test.py` · Selbsttest `anzeige_selftest`

### `639sc_buero_status.py` · 298 Zeilen
«Status fürs Büro ablegen» – der Zustand von MoveEye als kleine Datei ~/Public/moveeye-status.json (ab Werk aus).
- Einstieg (Kopf): buero_status() (Inhalt der Datei), bst_look() (Anzahl Probleme), bst_write(), bst_tick(), bst_start() (Aufruf in 410, MotionWatch.__init__), Einstellung buero_status_on
- Entscheide (Kopf): (Besitzer 24.12.2026, Codewort 17:03) ab Werk aus; nur für den eigenen Benutzer lesbar (0600); «ausgeloest» nur, solange eine Person im Bild und der Schutz scharf ist; Claude-Guthaben nur in Prozent, ohne Budget gar nicht (Codewort 24.12.2026, 22:24); beim Ausschalten einmal «an»: false; Schalter in Web und Pi-Fenster, nicht im Simulator; dazu Stufe, Probleme (nur die Anzahl), letzter Alarm, freier Speicher, Strom, läuft seit (Codewort 26.12.2026, 02:18); der letzte echte Alarm bleibt über einen Neustart gemerkt (26.12.2026)
- Funktionen: `_bst_num`, `bst_credit`, `bst_look`, `_bst_ms`, `_bst_keep_file`, `bst_kept`, `bst_last_alarm`, `bst_keep`, `buero_status`, `bst_write`, `bst_tick`, `bst_end`, `bst_loop`, `bst_start`, `_help_bst`, `bst_selftest`
- Einstellungen: `buero_status_on`
- nutzt: 639zzzzk_claude_zz_kosten (ck_gauge, ck_status); 120_eigenes_wlan_uhr_ort (health_check); 135_schutz (protect_level)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/buero_status_test.py` · Selbsttest `bst_selftest`

### `639t_kopf.py` · 658 Zeilen
der gemeinsame Kopf (ein Baustein für jede Web-Seite, das Pi-Fenster und den Simulator): feste Knöpfe ? · 🔔 · ↻ · DE · ☰ · ⛶ · ▲ · 🛠 in fester Reihenfolge, seiteneigene Knöpfe im ☰-Menü («Diese Seite»), und die Ein-/Ausblenden-Listen als Chips mit Symbol in Gruppen.
- Einstieg (Kopf): _pf_kopf() (in PAGE_FILTERS), KOPF_JS / KOPF_CSS (window.MWK), kopf_web_data(), _kopf_tk() (Fenster), _kopf_view_menu()
- Entscheide (Kopf): ein gemeinsamer Kopf, überall gleiche Knöpfe in fester Reihenfolge (Besitzer 01.11.2026); Häkchen-Listen zweispaltig breit, einspaltig am Handy (01.11.2026) 5.1.0 (Besitzer 16.12.2026, Codewort): Pi-Fenster ☰ ohne «⚙ Einstellungen (Ctrl+B)» (Ctrl+B bleibt); #btn-side weg 5.18.0: Liste KOPF_GEN_HOOKS – weitere Zeilen unter ☰ «Allgemein» im Fenster (✨ Stil, 639zzzzzzzzzzzzzy)
- Funktionen: `kopf_chip`, `kopf_dev_ok`, `kopf_tx`, `kopf_web_data`, `_kopf_ctl`, `_pf_kopf`, `_kopf_tk`, `_kopf_open`, `_kopf_sound`, `_kopf_reload`, `_kopf_fold`, `_kopf_dev`, `_kopf_overflow`, `_kopf_view_menu`, `_kopf_selftest`
- überschreibt: `App._view_menu` (570)
- ergänzt: `App._kopf_tk`, `App._kopf_sound`, `App._kopf_reload`, `App._kopf_fold`, `App._kopf_dev`, `App._kopf_open`, `App._kopf_overflow`, `App._view_menu_alt`
- trägt ein: `PAGE_FILTERS` ← `_pf_kopf`
- nutzt: 579b_nacht_testlauf (_nacht_role, nacht_may); 258_entwickler (dev_available); 576_fenster_zeitleiste (tk_timeline_win)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/ui_gemeinsam_test.gd` · Selbsttest `_kopf_selftest`

### `639tb_kopf_scroll.py` · 114 Zeilen
der Kopf fährt beim Scrollen als Ganzes weg und wieder herein (Logo/Version, Reiterleiste, Statusleiste, Unterreiter-Zeile mit Suche).
- Einstieg (Kopf): _pf_kopf_scroll() (in PAGE_FILTERS), KOPF_SCROLL_CSS / KOPF_SCROLL_JS (window.MWKS: show / hide / away)
- Entscheide (Kopf): ein Schnitt unter der Unterreiter-Zeile, alles darüber fährt zusammen weg, beim kleinsten Hochscrollen zusammen zurück, am Seitenanfang immer da (Besitzer 12.12.2026, Variante B; ersetzt die Zeile «hdr-small» von Teil 530); am Seitenende (letzte 48 px), beim Gummiband und wenn Safari seine Leisten ein-/ausblendet kommt der Kopf nicht (iPad, Besitzer 15.12.2026)
- Funktionen: `_pf_kopf_scroll`
- trägt ein: `PAGE_FILTERS` ← `_pf_kopf_scroll`
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/kopf_scroll_test.py`, `werkzeuge/packlisten_test.py`

### `639u_fehler_hilfe.py` · 2778 Zeilen
Fehler-QR – neben jeder Fehlermeldung ein QR-Code bzw. Knopf «Beheben»: gemeinsamer Fehler-Katalog (simulator3d/fehler_katalog.json), Seite /hilfe/fehler/<KENNUNG>, «Jetzt beheben» nur für den Besitzer (POST + CSRF), QR im Fenster, im Bild «NO CAMERA», auf SmallTV und TV, Link in Push-Meldungen.
- Einstieg (Kopf): FEHLER_KATALOG (simulator3d/fehler_katalog.json, eingebettet), fx_page() / fx_list_page() (/hilfe/fehler/…), fx_run() (Beheben), fx_for_health(), _pf_fx() (in PAGE_FILTERS), /api/fehler
- Entscheide (Kopf): neben jeder Fehlermeldung ein QR-Code / Knopf «Beheben» (Besitzer 01.11.2026); Beheben nur der Besitzer, POST mit CSRF-Schlüssel
- Funktionen: `fx_entries`, `fx_entry`, `_fx_l`, `fx_t`, `fx_ui`, `fx_act_name`, `fx_base`, `fx_path`, `fx_url`, `_fx_cond`, `fx_for_health`, `fx_update_failed`, `_fx_extra_items`, `health_check`, `fx_info`, `fx_active`, `fx_token`, `fx_token_ok`, `_fx_local`, `fx_owner`, `_fx_watch`, `_fx_cam_reopen`, `_fx_bg`, `fx_run`, `update_install`, `_fx_head`, `fx_page`, `fx_list_page`, `_fx_lang_of`, `qr_routes`, `_pf_fx`, `fx_qr_gray`, `_fx_no_camera_frame`, `fx_for_text`, `fx_push_line`, `_fx_alert`, `_fx_info`, `stv_render_fehler`, `stv_plan`, `tv_data`, `fx_tk_dialog`, `_fx_tk_update_health`, `sim_state`, `fx_check`, `fx_selftest`
- Routen: `/hilfe/fehler/`, `/hilfe/fehler/<fid>`, `/hilfe/fehler/<fid>/beheben (POST)`, `/api/fehler`, `/api/fehler/fix (POST)`
- überschreibt: `App._update_health` (570); `MotionWatch.no_camera_frame` (410); `Notifier.alert` (060); `Notifier.info` (060); `health_check` (120); `qr_routes` (587); `sim_state` (639d); `stv_plan` (552); `tv_data` (150); `update_install` (390)
- wird überschrieben von: `health_check` → 639zb, 639zzzh_mikrofon_info … (5 Teile, zuletzt 639zzzzzzzzzzt); `sim_state` → 639zb, 639zi, 639zzzzzg
- trägt ein: `PAGE_FILTERS` ← `_pf_fx`
- nutzt: 110_netz_wlan (page_address, qr_matrix, qr_png, qr_svg …); 552_smalltv (_stv_canvas, _stv_fit, _stv_head, _stv_jpg …); 390_protokoll_bedienermodus (health_ack, update_check, update_install); 145_selbstheilung (selfheal_allowed, selfheal_restart); 300_werkzeuge_simulator3d (sim_auto_adopt, sim_scan); 380_updates (_installable, _vkey); 397_zusatzdaten_nachladen (zusatz_holen, zusatz_restart); 040_speichern_passwort (web_pw_active) · +10 Teile
- genutzt von: 1 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/fehler_qr_test.gd`, `werkzeuge/smalltv_test.py` · Selbsttest `fx_selftest`

### `639v_daten_gehaeuse.py` · 12 Zeilen
Daten Gehäuse v5.1 (Teile, Materialliste, Montage in 5 Sprachen) für die Seite «Gehäuse & Bau» (639w). Erzeugt von werkzeuge/gehaeuse_bauen.py aus hardware/gehaeuse/bau.json – NICHT VON HAND ÄNDERN.
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_v6_test.py`

### `639vb_daten_bau3d.py` · 18 Zeilen
3D-Werkstatt im Browser – three.js r160 (MIT, werkzeuge/three/) und das Gehäuse-Modell gehaeuse.glb (simulator3d/inhalte/gehaeuse/), gzip + base64. Erzeugt von werkzeuge/gehaeuse_bauen.py --texte – NICHT VON HAND ÄNDERN.
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_v6_test.py`

### `639vd_daten_v6_beta.py` · 11 Zeilen
Daten Gehäuse v6 (Standard ab Gehäuse 6.0.0) für «Bauen» (639wd): Texte in 5 Sprachen, Teile, Platten, Einkauf, Montage, Download-Pins des Beta-ZIP und des 3D-Modells (Release-Assets, Grösse + SHA-256). Erzeugt von werkzeuge/gehaeuse_v6_beta.py --daten aus simulator3d/inhalte/gehaeuse/v6_beta.json und gehaeuse_v6_beta.glb – NICHT VON HAND ÄNDERN.
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_klebehalter_test.py`, `werkzeuge/werkstatt_solo_test.py`, `werkzeuge/werkstatt_v6_test.py`, `werkzeuge/werkstatt_v7_test.py`

### `639ve_daten_unterlagen.py` · 37 Zeilen
Daten «Unterlagen» der Werkstatt «Bauen» (639we): Pin-Belegung und Stromlaufplan (JPG, base64), die Dokumente «Einrichtung Raspberry Pi» und «SSD statt Speicherkarte» (HTML) und die offenen Punkte der Verkabelung (5 Sprachen) und die Teile von «Nachrüsten (provisorisch)» (STL, Vorschau, Skizze). Erzeugt von werkzeuge/werkstatt_unterlagen.py (auch bei jedem Bau von werkzeuge/bauen.py) – NICHT VON…
- Einstieg (Kopf): WU_DATEN {meta, doks}, WU_BILDER, WU_DATEIEN (gelesen von 639we)
- Entscheide (Kopf): «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator», Unterlagen verknüpfen (Besitzer 13.12.2026)
- Funktionen: `wp_stl_lesen`, `wp_verteilen`, `wp_3mf`, `wp_paket`
- genutzt von: 1 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_unterlagen_test.py`

### `639vg_daten_v7_beta.py` · 15 Zeilen
Daten Gehäuse v7 BETA-2 (ungetestet) für «Bauen» (639wd, Linie «v7» neben v6): Texte in 5 Sprachen, Teile, Platten, Einkauf, Montage, Nachmessen, Download-Pins des Beta-ZIP und des 3D-Modells (Release «geh7-beta-N», Grösse + SHA-256). Erzeugt von werkzeuge/gehaeuse_v7_beta.py --daten aus simulator3d/inhalte/gehaeuse/v7_beta.json und gehaeuse_v7_beta.glb – NICHT VON HAND ÄNDERN.
- Einstieg (Kopf): GEH7_PIN, GEH7_GLB, GEH7_BETA, GEH7_M3 (gelesen von 639wd: Linie «v7»)
- Entscheide (Kopf): v7 Beta in die Werkstatt, v6 bleibt Standard (Besitzer 14.12.2026 19:16); dritte Wahl, alle Knöpfe wie v6, Platte zusammenstellen mit v7 (Fragebogen 21:44); Beta-1 ohne Regenhaube 42 (21:48); Beta-2 mit Regenhaube 42 + U-Teil 45, Knopf «Regenhaube» (15.12.2026 08:45 / 09:16)
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_v7_test.py`

### `639w_gehaeuse.py` · 1641 Zeilen
Seite «Bauen» (/build, Mehr → Bauen; früher «Gehäuse & Bau» /case, leitet weiter): MoveEye komplett selbst bauen – 10 Reiter Übersicht · Teile · Einkauf · Drucken · Montage · Verkabeln · Software · Inbetriebnahme · Fehlersuche · Wartung, 3D-Werkstatt im Browser (three.js lokal, ohne Simulator), Varianten, «Mein Bau» pro Benutzer (/api/bau), Druckdateien (/build/datei, alle als ZIP), Knopf «Im Sim…
- Einstieg (Kopf): geh_page() (/build, /case leitet weiter), geh_do() (/api/bau), geh_dl_page(), geh_alle_zip(), geh_check(), _639w_routes() (in ROUTE_HOOKS); Programmtext in der ZIP (GEH_PY, zd_exec)
- Entscheide (Kopf): ein Bediener kann MoveEye komplett selbst bauen; 3D-Werkstatt geht ohne Simulator (Besitzer 01.11.2026); Transportsicherung /build/transport.zip (15.11.2026); Gehäuse eigene Spur (03.11.2026) Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; Baustein wkFold in 639wa)
- Funktionen: `geh_fk`, `geh_m3`, `geh_page`, `geh_render_off`, `geh_offline_html`, `geh_do`, `bau_var_clean`, `bau_mein_get`, `bau_mein_set`, `geh_preview`, `geh_druck_dir`, `geh_druck_namen`, `geh_transport_namen`, `geh_cache_dir`, `geh_cache_file`, `_geh_meta`, `geh_base_name`, `geh_druck_holen`, `geh_var_namen`, `geh_var_std`, `geh_zip_name`, `_gx_py`, `geh_liesmich`, `_geh_bg_fetch`, `geh_transport_liesmich`, `geh_alle_zip`, `geh_dl_page`, `bau3d_bytes`, `_639w_routes`, `_help_geh`, `_geh_tk_more_bar`, `geh_quelle_sha`, `geh_check`, `bau_infos_veraltet`, `geh_selftest`, `geh_dl_selftest`
- Routen: `/build`, `/case`, `/case/preview.png`, `/build/preview.png`, `/bau3d/<path:p>`, `/build/gehaeuse.glb`, `/build/gehaeuse_transport.glb`, `/build/qr.svg`, `/build/datei/<path:name>`, `/build/transport.zip`, `/build/alle.zip`, `/api/bau (POST)`, `/api/case (POST)`
- Einstellungen: `bau_mein`
- wird überschrieben von: `App._tk_more_bar` → 639zj, 639zzc … (13 Teile, zuletzt 639zzzzzzx); `geh_page` → 639wc, 639wd
- ergänzt: `App._tk_more_bar`
- trägt ein: `ROUTE_HOOKS` ← `_639w_routes`
- nutzt: 074_servo_diagnose (_h); 110_netz_wlan (qr_svg); 390_protokoll_bedienermodus (_upd_request); 500_web_seitenbau (app_icon_png); 639p_ui_gemeinsam (ui_gem_tr); 639r_meine_ansicht (ansicht_user); 639zj_fertig_kaufen (fertig_js); 639zzzzzzzzzzzzzva_web_unterseiten_bausteine (ui_look) · +1 Teile
- genutzt von: 6 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/nur_v6_test.py`, `werkzeuge/werkstatt_klappen_test.py` · Selbsttest `geh_dl_selftest`, `geh_selftest`

### `639wa_werkstatt_klappen.py` · 124 Zeilen
Werkstatt «Bauen» (/build, 639w) mit einklappbaren Bereichen – gemeinsamer Baustein wkFold / wkBind (Titel mit Anzahl, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», übersteht das Neuzeichnen durch gRender; beim Drucken / PDF alles offen). Benutzt von 639w (Verkabeln: Tabelle der Verbindungen), 639wd (Hinweis-Kasten oben, Einkauf, Drucken, Montage), 639we (Spezialteile) und 63…
- Einstieg (Kopf): WK_JS (window.wkFold, window.wkBind, window.wkTitle; im Kopf der Seite, vor allen anderen Skripten), WK_CSS; Programmtext in der ZIP (WK_PY, zd_exec)
- Entscheide (Kopf): «Kannst du gewisse Bereiche ein klappbar machen» (Besitzer 14.12.2026 21:47); Drucken «Drucker passt» (22:00), Verkabeln, Montage «Ja» (22:01–22:02), Einkauf: Gruppen der Liste je einzeln, Gesamt sichtbar (22:40 «Ja»), oberer Hinweis-Kasten (22:03), leeres Feld in Übersicht (22:06); Plan mit Codewort 22:07 (MoveEye und Sim gleich, beim Drucken / PDF alles offen, der Browser merkt sich auf / zu)
- Funktionen: `_help_wkl`
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_klappen_test.gd`, `werkzeuge/werkstatt_klappen_test.py`, `werkzeuge/werkstatt_unterlagen_test.py`

### `639wb_daten_druck_lage.py` · 5 Zeilen
Daten Druck-Lage (wie jedes Druckteil auf der Druckplatte liegt, die Platten A / B je Variante) für die Einzelteil-Vorschau und die Ansicht «Druckplatten» der Seite «Bauen» (639wc). Erzeugt von werkzeuge/druck_lage.py – NICHT VON HAND ÄNDERN.
- Themen (CI): gehaeuse, programm

### `639wc_einzelteil.py` · 503 Zeilen
Einzelteil-Vorschau und Ansicht «Druckplatten» der 3D-Werkstatt in «Bauen» (/build, 639w): ein angetipptes Teil allein zeigen (drehen, zoomen, zentriert), Grösse, Druck-Infos bzw. Zukauf-Infos, Download 3MF genau dieses Teils, «Liegend wie gedruckt» auf einer Druckplatte 256 × 256 mm, «Wo es hingehört» (Einblendung mit dem ganzen Modell und dem Montageschritt); Druckplatten A / B der Variante mit…
- Einstieg (Kopf): _geh_page_einzel() (Einzelteil-Vorschau, Ansicht «Druckplatten»), geh_platten_zip() (/build/platten.zip), _639wc_routes() (in ROUTE_HOOKS); Programmtext in der ZIP (GEHE_PY, zd_exec)
- Entscheide (Kopf): Einzelteil-Vorschau (Wunsch des Besitzers, 01.11.2026)
- Funktionen: `_geh_page_einzel`, `geh_platten_zip`, `_639wc_routes`, `geh_einzel_selftest`
- Routen: `/build/platten.zip`
- überschreibt: `geh_page` (639w)
- wird überschrieben von: `geh_page` → 639wd
- trägt ein: `ROUTE_HOOKS` ← `_639wc_routes`
- nutzt: 639w_gehaeuse (_geh_bg_fetch, geh_base_name, geh_dl_page, geh_druck_dir …)
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/bauen_test.gd`, `werkzeuge/werkstatt_solo_test.gd`, `werkzeuge/werkstatt_solo_test.py`, `werkzeuge/werkstatt_v6_test.py` · Selbsttest `geh_einzel_selftest`

### `639wd_gehaeuse_v6_beta.py` · 1353 Zeilen
Gehäuse v6 BETA (ungetestet) in «Bauen» (/build, 639w): Auswahl «5.4 (Standard) · v6 Beta» oben, eigenes 3D-Modell (Teile antippen, Explosion, durchsichtig, Innenleben, Montage-Schritt leuchtet), Teile, Einkauf, Drucken und Montage aus 639vd; Druckdaten als EIN Beta-ZIP (Release-Asset, Grösse + SHA-256 fest in der signierten Hauptdatei), auch einzeln aus dem geprüften ZIP.
- Einstieg (Kopf): _geh_page_v6() (v6 in «Bauen»), geh6_state(), geh6_download(), geh6_pakete(), geh6_kopf(), _639wd_routes() (/api/v6beta, /build/v6beta…; in ROUTE_HOOKS); weitere Linien (v7 Beta, 639wg) über GEH6_LINIEN, im Browser g6Line / line6; Programmtext in der ZIP (GEH6_PY, zd_exec)
- Entscheide (Kopf): v6 vor dem Druck in der Werkstatt ansehen (Besitzer 01.12.2026); v6 Standard (07.12.2026); eine Einkaufsliste pro Paket, nur v6 angeboten (08.12.2026); Haube und Halterung einzeln (09.12.2026); mehrere Teile anwählen (10.12.2026); Kopf bewegen wie im Sim (Schieber Schwenken / Neigen, Rot bei Anstossen, Grundstellung; 13.12.2026 «Möchte, dass das alles nachgezogen wird»); v7 Beta als weitere Linie daneben, v6 bleibt Standard (14.12.2026 19:16, Fragebogen 21:44); Knopf «Regenhaube» (42, 45, Gummiband) für v7 Beta-2, höchstens eine Haube aufs Mal (15.12.2026 08:45 / 09:16) Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:40; Baustein wkFold in 639wa)
- Funktionen: `geh6_pin`, `geh6_path`, `geh6_have`, `geh6_download`, `geh6_namen`, `geh6_datei`, `geh6_state`, `geh6_glb`, `geh6_wait_page`, `geh6_mb`, `geh6_pending`, `geh6_nur`, `geh6_pakete`, `geh6_gruppen`, `geh6_std`, `geh6_kopf`, `_geh_page_v6`, `_639wd_routes`, `_help6`, `geh6_selftest`
- Routen: `/build/gehaeuse_v6_beta.glb`, `/api/v6beta`, `/build/v6beta.zip`, `/build/v6beta/datei/<path:name>`
- überschreibt: `geh_page` (639wc)
- trägt ein: `ROUTE_HOOKS` ← `_639wd_routes`
- nutzt: 639w_gehaeuse (_gx_py, geh_cache_dir, geh_page); 639zzd_bestimmen (bio_fetch, bio_free_need); 074_servo_diagnose (_h); 290_simulator_verbindung (servo_half); 639zzb_piper_stimme (piper_check_file)
- genutzt von: 3 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/werkstatt_haube_test.gd`, `werkzeuge/werkstatt_haube_test.py`, `werkzeuge/werkstatt_klappen_test.py`, `werkzeuge/werkstatt_klebehalter_test.gd`, `werkzeuge/werkstatt_klebehalter_test.py`, `werkzeuge/werkstatt_kopf_test.py`, `werkzeuge/werkstatt_mehrfach_test.gd`, `werkzeuge/werkstatt_mehrfach_test.py`, `werkzeuge/werkstatt_solo_test.gd`, `werkzeuge/werkstatt_solo_test.py`, `werkzeuge/werkstatt_v6_test.gd` … (+3) · Selbsttest `geh6_selftest`

### `639we_werkstatt_unterlagen.py` · 481 Zeilen
Unterlagen in der Werkstatt «Bauen» (/build, 639w): Verkabeln oben zwei Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, zoomen / verschieben, × in der gemeinsamen Hülle MWFX), darunter der Hinweis «Offen» (offene Punkte der Verkabelung, 5 Sprachen); Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt Speicherkarte» (Dokument lesbar, ×); Drucken «🔧 Spezialteile (provisori…
- Einstieg (Kopf): wu_bild() (/build/unterlagen/<id>.jpg), wu_datei() (/build/nachruesten/<name>.stl), _639we_routes() (in ROUTE_HOOKS), WU_JS (window.wuOpen / WU_API, #wu-nr), wu_selftest; Programmtext in der ZIP (WU_PY, zd_exec)
- Entscheide (Kopf): «Zwei Knöpfe oben im Reiter «Verkabeln»»; «MoveEye und Simulator» (gleiches Aussehen); dazu verknüpft «Pin-Belegung + Stromlaufplan (Verkabeln)», «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi (Software)», «SSD statt Speicherkarte (Wartung)» (Besitzer, Fragebogen 13.12.2026 12:07–12:12); Taster-Teile: «Ich will dieses Teil auch in der Werkstatt verfügbar haben», «Drucken: als «Nachrüsten (provisorisch)»», «MoveEye und Simulator» (Besitzer 13.12.2026 12:59–13:04); Name ««Spezialteile (provisorisch)»», Anleitungen «Ja, in fr / it / rm / en» (Besitzer 13.12.2026 14:46–15:12) Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; Baustein wkFold in 639wa) 5.1.0 (Besitzer 16.12.2026, iPhone: «in der Werkstatt zwei Knöpfe nicht funktionieren»): Knöpfe über einen Klick-Zuhörer statt onclick, zuerst gebunden (Fehler in «Offen» / «Spezialteile» nehmen ihnen die Funktion nie mehr), lehnt die Hülle ab: eigenes Fenster mit × (solo), Bild lädt nicht: Hinweis + nochmals versuchen; Grund in WU_API.state().fehler
- Funktionen: `_wu_knopf`, `_wu_bar`, `_wu_data`, `wu_bild`, `wu_datei`, `_639we_routes`, `_help_wu`, `wu_selftest`
- Routen: `/build/nachruesten/<name>`, `/build/unterlagen/<name>.jpg`
- trägt ein: `ROUTE_HOOKS` ← `_639we_routes`
- nutzt: 639w_gehaeuse (geh_cache_dir, geh_page); 390_protokoll_bedienermodus (_upd_request); 639wd_gehaeuse_v6_beta (geh6_namen)
- genutzt von: 1 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/neu_in_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/ueber_moveeye_test.py`, `werkzeuge/werkstatt_klappen_test.py`, `werkzeuge/werkstatt_knoepfe_test.py`, `werkzeuge/werkstatt_unterlagen_test.gd`, `werkzeuge/werkstatt_unterlagen_test.py` · Selbsttest `wu_selftest`

### `639wf_platte_bauen.py` · 331 Zeilen
«Platte zusammenstellen» in der Werkstatt «Bauen» → Drucken (/build, 639w): Teile anhaken (alle Druckteile des Gehäuses v6 + Spezialteile), Menge, «Auf Platte verteilen» = 3MF für den Bambu X2D (mehrere Platten als ZIP), «An DruckStudio senden» nur wenn DruckStudio auf diesem Rechner antwortet, «💾 DruckStudio herunterladen» (Link auf die neueste .exe auf GitHub, immer sichtbar).
- Einstieg (Kopf): wp_teile(), wp_bauen() (/build/platte), _639wf_routes() (in ROUTE_HOOKS), WPB_JS (#wp-box, #wp-dl, window.WP_API); Verteilen + 3MF: WP_PACKEN_PY (639ve, aus werkzeuge/platte_packen.py) mit zd_exec; Programmtext in der ZIP (WPB_PY, zd_exec)
- Entscheide (Kopf): «Ich möchte ausserdem noch eine Funktion haben, bei der ich verschiedene Teile auswählen kann und mir dann diese auf eine Druckplatte zu verteilen» – Wo «Werkstatt in MoveEye + Simulator», «DruckStudio (Laptop)»; Umfang «Alle Druckteile des Gehäuses + Spezialteile»; Drucker «x2D» (256 × 256 × 260, beide Düsen 235,5 × 256 × 256) (Besitzer 13.12.2026 14:46–17:55); «💾 DruckStudio herunterladen» = Link auf die neueste .exe auf GitHub, MoveEye speichert sie nicht, Hinweis Windows-Warnung, nur Windows, braucht Internet (Besitzer 14.12.2026 12:07 «Ja», 4.90.0); v7-Beta-Teile wählbar, wenn v7 gewählt ist (Fragebogen 14.12.2026 21:44) Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; Baustein wkFold in 639wa)
- Funktionen: `wp_teile`, `wp_bauen`, `_wpb_data`, `_help_wpb`, `_639wf_routes`, `wpb_selftest`
- Routen: `/build/platte`
- trägt ein: `ROUTE_HOOKS` ← `_639wf_routes`
- nutzt: 639ve_daten_unterlagen (wp_paket, wp_stl_lesen, wp_verteilen); 639w_gehaeuse (geh_page); 639wd_gehaeuse_v6_beta (geh6_datei); 639we_werkstatt_unterlagen (wu_datei); 639wg_gehaeuse_v7_beta (geh7_datei)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/werkstatt_klappen_test.py`, `werkzeuge/werkstatt_unterlagen_test.py`, `werkzeuge/werkstatt_v7_test.py` · Selbsttest `wpb_selftest`

### `639wg_gehaeuse_v7_beta.py` · 359 Zeilen
Gehäuse v7 BETA (Beta-2, ungetestet) in «Bauen» (/build, 639w / 639wd): dritte Wahl «v7 Beta (ungetestet)» neben «v6 (Standard)», gleiche Seite und Knöpfe wie v6 (639wd, Linie «v7» in GEH6_LINIEN), eigenes 3D-Modell, Teile, Einkauf, Drucken, Montage, Nachmessen aus 639vg; Druckdaten als EIN Beta-ZIP (Release «geh7-beta-N», Grösse + SHA-256 fest in der signierten Hauptdatei), auch einzeln aus dem…
- Einstieg (Kopf): _geh7_linie() (in GEH6_LINIEN, 639wd), geh7_state(), geh7_download(), geh7_datei(), geh7_glb(), _639wg_routes() (/api/v7beta, /build/v7beta…, /build/gehaeuse_v7_beta.glb; in ROUTE_HOOKS); Programmtext in der ZIP (GEH7_PY, zd_exec)
- Entscheide (Kopf): «… dass alles in der Werkstatt von MoveEye landet als Beta Version d.h. das jetzige Modell bleibt nach wie vor auf der Homepage» (Besitzer 14.12.2026 19:16); Fragebogen 21:44: «Dritte Wahl dazu», Spezialteile bleiben bis v7 Standard ist, 3D-Modell «Alle wie v6», Platte zusammenstellen mit v7 «Ja, wenn v7 gewählt»; 21:48: Beta-1 ohne Regenhaube 42, Bau-Infos 5 Sprachen mit «Beta – ungetestet»; 15.12.2026 08:45 / 09:16: Beta-2 mit Regenhaube 42 + U-Teil 45 (Knopf «Regenhaube», Platte zusammenstellen mit 42 / 45)
- Funktionen: `geh7_pin`, `geh7_path`, `geh7_have`, `geh7_download`, `geh7_namen`, `geh7_datei`, `geh7_state`, `geh7_glb`, `geh7_wait_page`, `geh7_pending`, `_geh7_beta_n`, `_geh7_linie`, `_639wg_routes`, `_help7`, `geh7_selftest`
- Routen: `/build/gehaeuse_v7_beta.glb`, `/api/v7beta`, `/build/v7beta.zip`, `/build/v7beta/datei/<path:name>`
- trägt ein: `ROUTE_HOOKS` ← `_639wg_routes`
- nutzt: 639w_gehaeuse (_gx_py, geh_cache_dir, geh_page); 639wd_gehaeuse_v6_beta (geh6_gruppen, geh6_mb, geh6_pakete); 639zzd_bestimmen (bio_fetch, bio_free_need); 074_servo_diagnose (_h); 639wf_platte_bauen (wp_teile); 639zzb_piper_stimme (piper_check_file)
- genutzt von: 1 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/werkstatt_v7_test.gd`, `werkzeuge/werkstatt_v7_test.py` · Selbsttest `geh7_selftest`

### `639wh_sicherheit_klappen.py` · 81 Zeilen
Einstellungen › «Passwort & Benutzer» (Sicherheit, 573 / 547 / 530) mit einklappbaren Teilen – gleicher Baustein wie die Werkstatt (639wa: wkFold / wkBind / wkTitle, Titel mit Anzahl, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», beim Drucken / PDF alles offen) jetzt auch auf der Hauptseite (WEB_PAGE).
- Einstieg (Kopf): WEB_PAGE (WK_JS + WK_CSS aus 639wa, /*WKFOLD*/), _HX_SECF (hx_register); die Klappen selbst: secExtras (530, «sec-conn»), secPanel (573: «sec-pw», «sec-users», «sec-trust», «sec-keys», «sec-check»), Titel mit Anzahl in usersLoad (547), trustLoad (530), akLoad (573); Programmtext in der ZIP (WH_PY, zd_exec)
- Entscheide (Kopf): «Das neue Benutzermenü ist viel zu lange, bitte die einzelnen Unterteile einklappbar machen» (Besitzer 15.12.2026 09:49); Plan mit Codewort 09:51: jeder Unterteil einklappbar wie in der Werkstatt, Titel mit Anzahl, ab Werk alles zu, der Browser merkt sich auf / zu (Neuzeichnen, Neuladen, «Meine Ansicht»), beim Drucken / PDF alles offen; Simulator hat keine solche Seite
- Funktionen: `_help_secf`
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/fenster_test.py`, `werkzeuge/fernzugriff_geraete_test.py`, `werkzeuge/sicherheit_karte_test.py`, `werkzeuge/sicherheit_klappen_test.py`

### `639wl_lange_seiten_klappen.py` · 238 Zeilen
lange Seiten einklappbar (Besitzer 15.12.2026) – Anleitung (/help: Kapitel + Inhalt, Suchfeld öffnet Treffer, Sprünge #… öffnen das Ziel), Blinki (/blinki/steuern: Karten + Gruppen der Rechte-Liste), Einstellungen (/settings: die Gruppen der Zeilen, nicht «Schutz»; ab 4.97.1 jede Gruppe eine Karte mit Symbol, Titel, grauer Zeile und ▸ / ▾, «Selbstdiagnose» gleich), Morse (/morse: Karten) und Baue…
- Einstieg (Kopf): _pf_lk() (PAGE_FILTERS: Seiten mit <details data-lk> = Anleitung 540, Morse 639zzz, Blinki 639zzzzk_blinki_zzz_steuern; Einstellungen = active «settings», Karten 4.97.1: gIcon() / GIC, icSpan + MWIC aus 530), LK_JS (window.LKFOLD; 5.1.1 meldet MWBAU «lk», 639zzzzzzzzzzz), LK_CSS; Programmtext in der ZIP (WL_PY, zd_exec)
- Entscheide (Kopf): «zu lange Seiten einklappbar machen: /help, /info (auch /info/), /blinki/steuern, /settings, /morse, /build; /karten und /protect bleiben wie sie sind» (Besitzer 15.12.2026, Codewort 12:18); Vorbild «Passwort & Benutzer» 4.94.0 (▸ / ▾, Zustand im Browser gemerkt, Druck / PDF alles offen, Zähler nur bei Listen); beim ersten Aufruf alle Bereiche zu; Anleitung: Suchfeld oben öffnet passende Kapitel und markiert Treffer (Ctrl+F findet zugeklappte Kapitel nicht), Anker-Links (#…) öffnen das Ziel-Kapitel; 4.97.1 (Besitzer 15.12.2026, Codewort 17:39–17:40): /info wieder wie in 4.95.1 (bewusst über 3 Bildschirme); Einstellungen: Gruppen-Köpfe als Karten wie in der bestätigten Skizze (Symbol links nach «Symbole: farbig / einfach», Titel fett, graue Zeile mit den ersten Einträgen, ▸ / ▾ rechts, offen = Karte umrahmt Kopf + Zeilen, «Selbstdiagnose» gleich, weniger Abstand); 31.12.2026 (moveeye-9): die Karten von Einstellungen und Schutz öffnen als Seite (639zzzzzzzzzzzzzzyb), auf / zu wird dort nicht mehr gemerkt; 4.99.0 (Besitzer 15.12.2026 20:59, Codewort): Reiter «Schutz» ebenso – «Schutz» und «Modus» oben bleiben offen wie bisher, Karten ab «Bei Alarm»
- Funktionen: `_pf_lk`, `_help_lk`, `_lk_inject`
- trägt ein: `PAGE_FILTERS` ← `_pf_lk`
- Themen (CI): programm, web
- Tests: `werkzeuge/blinki_steuern_test.py`, `werkzeuge/einst_karten_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/favoriten_test.py`, `werkzeuge/fenster_test.py`, `werkzeuge/flipper_test.py`, `werkzeuge/funk_test.py`, `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/kamera_drehen_test.py`, `werkzeuge/kopf_scroll_test.py`, `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/leiste_test.py` … (+10)

### `639wm_karten_mehr.py` · 175 Zeilen
Karten heben sich ab und «Mehr» als Karten (Besitzer 15.12.2026 23:18) – offene Karte mit 2 px Rahmen in Akzentblau, Titel und ▾ blau, die Zeilen auf einer dunkleren Fläche (8 px Abstand, abgerundet, 3 px blauer Strich links) in Einstellungen, Schutz (Karten ab «Bei Alarm») und den neuen Karten; Mehr › Übersicht ab «Fragen & Assistenten» und Mehr › Werkzeuge: jede Gruppe eine Karte wie die Einste…
- Einstieg (Kopf): _pf_km() (PAGE_FILTERS: Reiter settings / protect / more, Seite tools), _km_inject(), KM_CSS, KM_JS (window.KMCARDS; 5.1.1 meldet MWBAU «km», 639zzzzzzzzzzz); Programmtext in der ZIP (KM_PY, zd_exec); braucht wkBind (639wa) über _lk_inject (639wl)
- Entscheide (Kopf): (1) «Variante A + C» (Besitzer 15.12.2026 am Beispielbild, Codewort 23:18): offene Karte 2 px Rahmen Akzentblau, Titel und ▾ Akzentblau, Inhalt auf einer eine Stufe dunkleren Fläche, 8 px Abstand zum Kartenrand, abgerundet, 3 px blauer Strich links; geschlossene Karten wie 4.97.1; gilt für Einstellungen, Schutz und Sim. (2) «ich möchte, dass du das auch unter Mehr übernimmst … aber nur ab dem Bereich Fragen und Assistenten. Also Unterwegs kannst du sein lassen.» (3) «Die Werkzeugleiste» = Mehr › Werkzeuge: Gruppen als Karten wie (2). Simulator-Reiter und Verlauf nicht ändern; Menüstruktur bleibt (nur Aussehen).
- Funktionen: `_pf_km`, `_help_km`, `_km_inject`
- trägt ein: `PAGE_FILTERS` ← `_pf_km`
- Themen (CI): karte, programm, web
- Tests: `werkzeuge/claude_chat_test.py`, `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/karten_mehr_test.py`, `werkzeuge/ki_test.py`, `werkzeuge/kopf_scroll_test.py`, `werkzeuge/live_tipps_test.py`, `werkzeuge/untermenues_wie_radio_test.py`

### `639x_uebersetzungen_kriechende.py` · 41 Zeilen
Übersetzungen für Kriechende nachts (418k) und den KI-Zoom (418z).
- Einstieg (Kopf): _HX_E3 (über hx_register (560): Deutsch + TRX fr / it / rm), _HELP_E3 (Abschnitt in HELP_PAGE / HELP_X)
- Themen (CI): erkennung, programm, web

### `639y_ruhebild.py` · 449 Zeilen
Ruhebild – ein ruhiges Platzhalterbild statt Schwarz / «NO CAMERA FOUND», solange der Simulator startet, sich aktualisiert, eine Szene lädt oder nicht erreichbar ist (Web, Pi-Fenster, MJPEG / JPEG).
- Einstieg (Kopf): simwait_reason(), calm_frame() (statt Schwarz / «NO CAMERA FOUND»), simwait_jpeg() (/sim/view.jpg), simwait_info(), SIMWAIT_HTML / SIMWAIT_JS
- Entscheide (Kopf): ruhiges Platzhalterbild statt schwarzem Live-Bild, solange der Simulator startet / sich aktualisiert (Besitzer 01.11.2026)
- Funktionen: `simvals_take`, `sim_control`, `_simwait_picture_ok`, `simwait_reason`, `_mmss`, `simwait_texts`, `simwait_info`, `_ruhe_bg`, `_ruhe_draw`, `_ruhe_draw_new`, `_calm_lines_draw`, `calm_frame`, `simwait_jpeg`, `simwait_reason_view`, `ruhebild_selftest`
- überschreibt: `sim_control` (290); `simvals_take` (599c)
- wird überschrieben von: `simvals_take` → 639z, 639zb, 639zzzzzt; `simwait_reason` → 639zzzzw_host_demo; `simwait_texts` → 639zzzzw_host_demo
- nutzt: 200_erkennung_videoquellen (source_label); 285_simwerte (simvals_take); 300_werkzeuge_simulator3d (sim_versions); 340_spiele_seiten (sim_picture_ok); 370_rueckmeldung_teilen_abschreckung (_font); 500_web_seitenbau (app_icon_png); 589_blinki (blinki_png)
- genutzt von: 3 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `ruhebild_selftest`

### `639z_sim_ei.py` · 156 Zeilen
ein Geheimnis im Bergtal des 3D-Simulators – das Herz in der Live-Ansicht (Besitzer 1.11.2026, Paket real-easter-egg).
- Einstieg (Kopf): simvals_take() (SIM["egg"]), egg_state(), egg_post() (/api/simegg), _639z_routes() (in ROUTE_HOOKS), EGG_JS
- Entscheide (Kopf): Geheimnis im Bergtal (Besitzer 1.11.2026): keine sichtbaren Texte in Hilfe, Anleitung oder Blinki
- Funktionen: `simvals_take`, `egg_state`, `egg_post`, `_639z_routes`, `egg_selftest`
- Routen: `/api/simegg (POST)`
- überschreibt: `simvals_take` (639y)
- wird überschrieben von: `simvals_take` → 639zb, 639zzzzzt
- trägt ein: `ROUTE_HOOKS` ← `_639z_routes`
- nutzt: 230_waermebild (ccw_heart, heart_points); 285_simwerte (simvals_take)
- Themen (CI): programm, simulator
- Tests: Selbsttest `egg_selftest`

### `639za_sim_sicherung.py` · 259 Zeilen
Sicherung des Simulators – Eintrag «Simulator» in Sicherung (Backup): ZIP vom Simulator abholen, ablegen, herunterladen, «Simulator wiederherstellen» (nur der Besitzer).
- Einstieg (Kopf): simsich_routes() (/api/sim/sicherung…, von 550 WebStream.start gerufen), simsich_fetch(), simsich_store(), simsich_restore(), simsich_list()
- Entscheide (Kopf): Paket «Sicherung im Simulator» (Besitzer 01.11.2026): nur der Besitzer; im Simulator unter System (Entscheid 01.11.2026)
- Funktionen: `simsich_dir`, `simsich_list`, `simsich_path`, `simsich_check`, `_simsich_prune`, `simsich_store`, `_simsich_post`, `simsich_fetch`, `simsich_restore`, `simsich_routes`
- Routen: `/api/sim/sicherung (POST)`, `/api/sim/sicherung/<name>`
- nutzt: 060_sicherung_schutz_klima (backup_copy); 067_speicherkarte (cleanup_rm); 290_simulator_verbindung (sim_base)
- genutzt von: 3 Teilen
- Themen (CI): programm, simulator

### `639zb_ui_abgleich.py` · 671 Zeilen
Abgleich der Ansicht MoveEye ↔ Simulator (P2 «totale Integration»: Feld «ui» mit Revision, letzte Änderung gewinnt, MoveEye führt bei Gleichstand und nach dem Neuverbinden), eine Einfach/Experte-Wahl und eine Sprache (P3), Zustand Aus / Wachsam / Voll, Push-Vorschau, Diagnose gegenseitig, Versions-Paar und Bedienermodus im Simulator (★ review_integration2).
- Einstieg (Kopf): ui_tick(), ui_take(), ui_apply(), UIS_KEYS (geteilte Werte), ui_ver_pair() (Versions-Paar), _pf_639zb() (in PAGE_FILTERS), _639zb_routes() (/api/ui_sync; in ROUTE_HOOKS)
- Entscheide (Kopf): in MoveEye umschalten, der Simulator zieht sofort mit und umgekehrt, ohne eigenen Schalter (Besitzer 31.10. / 01.11.2026); drei Spuren: Verträglichkeit statt gleicher Nummer (03.11.2026)
- Funktionen: `ui_norm`, `ui_lang_unify`, `ui_values`, `ui_apply`, `ui_tick`, `ui_take`, `ui_update_mw`, `ui_level`, `ui_push_last`, `ui_diag_items`, `sim_state`, `simvals_take`, `ui_sim_diag_fetch`, `ui_vnum`, `ui_ver_pair`, `sim_status`, `health_check`, `ui_pair_items`, `diag_zip`, `save_settings`, `web_ui_update`, `page_modes`, `ui_mode_merge`, `load_settings`, `ui_sync_info`, `ui_tx`, `_pf_639zb`, `_639zb_routes`, `ui_sync_selftest`, `ui_more_selftest`, `ui_health_selftest`
- Routen: `/api/ui_sync (POST)`
- überschreibt: `diag_zip` (300); `health_check` (639u); `load_settings` (557); `page_modes` (586, Ersatz); `save_settings` (040); `sim_state` (639u); `sim_status` (639p); `simvals_take` (639z); `web_ui_update` (040)
- wird überschrieben von: `health_check` → 639zzzh_mikrofon_info, 639zzzzw_host_demo … (4 Teile, zuletzt 639zzzzzzzzzzt); `load_settings` → 639zzzzzzzu; `sim_state` → 639zi, 639zzzzzg; `simvals_take` → 639zzzzzt
- trägt ein: `PAGE_FILTERS` ← `_pf_639zb`, `ROUTE_HOOKS` ← `_639zb_routes`
- nutzt: 390_protokoll_bedienermodus (_pin_hash, lock_set, update_check, update_install); 300_werkzeuge_simulator3d (_scrub_text, diag_zip, sim_vkey); 040_speichern_passwort (load_settings, web_ui_update); 639p_ui_gemeinsam (sim_features, ui_gem_tr); 065_nachrichten (_msglog_load); 120_eigenes_wlan_uhr_ort (health_check); 135_schutz (protect_level); 163a_status_led (led_colour) · +6 Teile
- Themen (CI): programm, web
- Tests: `werkzeuge/lupe_test.py`, `werkzeuge/morse_test.py` · Selbsttest `ui_health_selftest`, `ui_more_selftest`, `ui_sync_selftest`

### `639zc_neu_links.py` · 143 Zeilen
Links zu Neuerungen – im Fenster «Neu in …» bei jeder Neuerung ein kleiner Link zur Funktion (Seite, Reiter, Einstellung), Schalter «Links zu Neuerungen» im Entwickler-Bereich, Standard aus dem Projektschalter «projekt_veroeffentlicht».
- Einstieg (Kopf): _tcp_639zc() (in TEXT_CHOICE_HOOKS), _help_news() (Anleitung), NEWS_LINK_MODES (news_links auto | on | off), Ziele in ui_gemeinsam.json «neu_ziele», Logik in 137
- Entscheide (Kopf): Links zu Neuerungen im Fenster «Neu in …» (Besitzer 01.11.2026); «auto» folgt projekt_veroeffentlicht (CLAUDE.md, Release)
- Funktionen: `_tcp_639zc`, `_help_news`, `news_links_selftest`
- Einstellungen: `news_links`
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zc`
- nutzt: 137_neuigkeiten (news_hint, news_href, news_link_item, news_links_on); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs)
- Themen (CI): programm, web
- Tests: Selbsttest `news_links_selftest`

### `639zh_i2c_adressen.py` · 114 Zeilen
I2C-Adressen (Hardware-Klärung 01.11.2026) – Solar-Strommesser INA219 nicht mehr auf der Adresse des PCA9685, Shunt 0,01 Ohm, Selbsttests.
- Einstieg (Kopf): _um_639zh() (in CFG_MIGRATIONS): solar_addr_migrate() (INA219 nicht auf 0x41), solar_shunt_migrate() (Shunt 0,01 Ohm)
- Entscheide (Kopf): Shunt ab Werk 0,01 Ohm, alte Einstellungen einmal umgestellt (Besitzer 01.11.2026)
- Funktionen: `solar_addr_migrate`, `solar_shunt_migrate`, `_um_639zh`, `i2c_adressen_selftest`, `solar_shunt_selftest`
- trägt ein: `CFG_MIGRATIONS` ← `_um_639zh`
- nutzt: 030_zonen_anwesenheit_zeitplaene (i2c_conflicts)
- Themen (CI): hardware, programm
- Tests: Selbsttest `i2c_adressen_selftest`, `solar_shunt_selftest`

### `639zi_lade_led.py` · 395 Zeilen
Lade-LED an GPIO 13 (Pin 33; ältere Geräte GPIO 6 = Pin 31; Einstellung «charge_led_gpio»; 330 Ω, Lichtleiter hinten): leuchtet beim Laden, blinkt langsam = Akku voll und Strom da, schnell = Akku fast leer, sonst aus; nachts / beim Akku-Sparen gedimmt oder aus wie die Status-LED; Schalter «Lade-LED» unter Strom → Akku (Experte); im Simulator im Fenster «Gerät»; Selbsttest.
- Einstieg (Kopf): charge_led_start(), charge_led_tick(), charge_led_mode(), charge_led_pin() (Einstellung charge_led_gpio), CHARGE_LED_GPIO
- Entscheide (Kopf): Lade-LED (Auftrag Besitzer 01.11.2026, Bau-Infos «ladeled»); neue Geräte GPIO 13 (Pin 33), ältere behalten GPIO 6 (Geekworm X1206, 16.11.2026)
- Funktionen: `charge_led_low_pct`, `charge_led_mode`, `charge_led_night_rule`, `charge_led_bright`, `charge_led_level`, `charge_led_tick`, `charge_led_label`, `charge_led_is_pi`, `charge_led_pin`, `charge_led_gpio_taken`, `_charge_led_close`, `charge_led_start`, `_charge_led_loop`, `_charge_led_hw_lights`, `sens_used_gpios`, `sim_state`, `charge_led_selftest`
- Einstellungen: `charge_led_on`
- überschreibt: `Hardware._lights` (163a); `sens_used_gpios` (599c); `sim_state` (639zb)
- wird überschrieben von: `Hardware._lights` → 639zzz, 639zzzzzzzl; `sim_state` → 639zzzzzg
- nutzt: 163a_status_led (_led_int, led_now, led_sim_live); 100_akku (ups_x12_pin_warn, ups_x12_pins); 280_sms_sensoren_sturm_gps_solar (sens_free_gpios, sens_used_gpios); 070_hardware_servos_licht (is_dark); 080_waermebild_modul (Hardware); 105_akku_sparen (batt_save_active); 290_simulator_verbindung (sim_state); 558_schnittstelle (iface_list)
- genutzt von: 2 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/led_blinksprache_test.py`, `werkzeuge/x1206_test.py` · Selbsttest `charge_led_selftest`

### `639zj_fertig_kaufen.py` · 186 Zeilen
«Fertig kaufen» – Hinweis oben auf «Bauen» (/build, auch für die 3D-Werkstatt im Browser): «Keine Lust zu basteln? MoveEye gibt es auch fixfertig – Basis, Komplett oder Autark», Knopf «Fertig bestellen (Anfrage)» öffnet die Rückmeldung (584) mit Art «Bestellung fertiges Gerät» (370 FB_KINDS «order») und dem Paket; Kontakt Pflicht, nur in der Nachricht, nie im Protokoll; Preise auf Anfrage; Texte…
- Einstieg (Kopf): fertig_js() (Hinweis auf /build), fertig_text(), fertig_paket(), FERTIG (Basis, Komplett, Autark), App._tk_more_bar (Fenster)
- Entscheide (Kopf): auf der Bastel- / Werkstatt-Seite sieht jeder, dass es MoveEye fixfertig gibt; derselbe Hinweis im Pi-Fenster (Besitzer 01.11.2026) 5.18.0: im Fenster legt sich der Hinweis nicht mehr über spätere Knöpfe – nach dem Aufbau (after_idle) alle Knöpfe 3 pro Zeile, Hinweis zuletzt
- Funktionen: `_fk_l5`, `fertig_text`, `fertig_paket`, `_fk_tk_more_bar`, `fertig_js`, `fertig_selftest`
- überschreibt: `App._tk_more_bar` (639w)
- wird überschrieben von: `App._tk_more_bar` → 639zzc, 639zze … (12 Teile, zuletzt 639zzzzzzx)
- nutzt: 370_rueckmeldung_teilen_abschreckung (feedback_send); 584_info_rueckmeldung (fbx_ui_js); 639w_gehaeuse (geh_page)
- genutzt von: 3 Teilen
- Themen (CI): gehaeuse, programm
- Tests: `werkzeuge/bauen_test.gd` · Selbsttest `fertig_selftest`

### `639zl_uebersetzungen_linse.py` · 78 Zeilen
Übersetzungen und Seiten-Teil des Hinweises «Linse verschmutzt» im Simulator-Betrieb (558l).
- Einstieg (Kopf): _HX_LINSE (über hx_register (560): Deutsch + TRX fr / it / rm), LENS_JS (Hinweis «Linse verschmutzt», 558l) in WEB_PAGE
- Themen (CI): programm, simulator, web

### `639zs_varianten_sw.py` · 188 Zeilen
Ausbauvarianten ohne alle Teile (Basis, Komplett, Autark): ehrliche Selbstdiagnose ohne Servo-Treiber (GPIO-Ausweich ohne Rückmeldung) und ohne Wärmebild-Modul («nicht gefunden» statt «USB-Kabel prüfen»), «Relay 1» ab Werk aus, Mover-Fahrt ist «eigene Fahrt» für Bewegungssensor und Bild-Sabotage; Texte in 5 Sprachen, Selbsttest.
- Einstieg (Kopf): _HX_VARSW (Texte von 080 / 230 / 120), _varsw_item(), varianten_sw_selftest() – die Logik steht in 020, 040, 060, 070, 080, 120, 230
- Entscheide (Kopf): Relais 1 (GPIO 22) ab Werk aus (Besitzer 01.11.2026, wie Teil 020)
- Funktionen: `_varsw_item`, `varianten_sw_selftest`
- nutzt: 072_servo_planer (servo_blocked, servo_state); 020_einstellungen (default_relays); 040_speichern_passwort (relay1_migrate); 060_sicherung_schutz_klima (TamperGuard); 070_hardware_servos_licht (mover_own_motion); 080_waermebild_modul (servo_gpio_fallback); 120_eigenes_wlan_uhr_ort (health_check); 230_waermebild (thermal_absent)
- Themen (CI): gehaeuse, programm
- Tests: Selbsttest `varianten_sw_selftest`

### `639zt_sim_ansicht.py` · 843 Zeilen
«Sim-Ansicht» der Live-Seite im Simulator-Betrieb (Handy / Tablet zuerst): grosses Simulator-Bild, quer über den ganzen Schirm, Kamera klein in der Ecke (antippen tauscht), Sticks für Kopf und Mover, Folgen, Licht, IR-Licht, Aufnahme, dazu «🎛 Einstellen» (Szene, Uhrzeit, Wetter …), «🎮 Spielen» mit einem Tipp (eigene Spielauswahl im Browser, Spielknöpfe und Spielanzeige im Browser) und «⋯ Mehr» (S…
- Einstieg (Kopf): SIMV_JS (Sim-Ansicht der Live-Seite in WEB_PAGE, nur im Simulator-Betrieb), _help_simv()
- Entscheide (Kopf): Sim-Ansicht nur im Simulator-Betrieb, alles andere hinter «⋯ Mehr», nichts entfernt (Besitzer 02.11.2026, Paket «spielmodus»); mit Simulator öffnet immer die Sim-Ansicht, einfach und gross (Besitzer 30.12.2026, Nr. moveeye-7)
- Funktionen: `simv_selftest`, `_help_simv`
- nutzt: 012_zusatzdaten (zd_source)
- Themen (CI): erkennung, programm, simulator
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/sim_ansicht_test.py`, `werkzeuge/sim_linien_test.py`, `werkzeuge/sim_spielen_test.py` · Selbsttest `simv_selftest`

### `639zu_hp_rechnet.py` · 536 Zeilen
«HP rechnet» – vom Handy aus zuschauen, was der Simulator-PC (HP) gerade rechnet (Dauerrechnen 3.55.0).
- Einstieg (Kopf): hpr_page() (/hp), hpr_status() (/api/hp), hpr_bild() (/api/hp/bild.png), hpr_zuschauer(), _639zu_routes() (in ROUTE_HOOKS), HPR_CARD
- Entscheide (Kopf): vom Handy nur zuschauen, was der HP rechnet, nichts steuern (Besitzer 02.11.2026); eine Verbindung MoveEye ↔ Simulator allein hält den HP nicht vom Rechnen ab (03.11.2026)
- Funktionen: `hpr_hosts`, `_hpr_get`, `_hpr_t`, `_hpr_z`, `hpr_sauber`, `hpr_status`, `hpr_zuschauer`, `hpr_fenster_schaut`, `_hpr_fenster_faden`, `_hpr_app_init`, `hpr_bild`, `hpr_tx`, `hpr_js`, `hpr_page`, `_639zu_routes`
- Routen: `/hp`, `/api/hp`, `/api/hp/zuschauer (POST)`, `/api/hp/bild.png`
- überschreibt: `App.__init__` (570)
- trägt ein: `ROUTE_HOOKS` ← `_639zu_routes`
- nutzt: 290_simulator_verbindung (sim_base)
- Themen (CI): homepage, programm, simulator

### `639zv_drei_ansichten.py` · 675 Zeilen
«Drei Kamera-Ansichten» – Knopf «Ansicht» schaltet das Hauptbild 🎯 Kopf → 🌡 Wärmebild → 🔭 Weitwinkel (lang drücken = Auswahl), kleines Übersichtsbild in der Ecke (antippen = gross / klein tauschen), Rahmen «wohin der Kopf schaut» im Weitwinkelbild; Live-Seite, Controller-Ansicht, Sim-Ansicht und Pi-Fenster.
- Einstieg (Kopf): view3_info(), view3_frame() (Rahmen im Weitwinkelbild), view3_wide_cam(), VIEW3_JS, VIEW3_ORDER, _v3_tk_update_video() (Fenster)
- Entscheide (Kopf): Drei Kamera-Ansichten Kopf → Wärmebild → Weitwinkel mit Bild im Bild (Besitzer 07.11.2026); langes Drücken: das Loslassen zählt nie als Klick, egal wie lange (Frist erst beim Loslassen, 4.90.0; Besitzer 14.12.2026 «Ja») 5.18.0: Fehler behoben – ohne Weitwinkel-Kamera fehlte self._v3_cam, das Live-Bild im Fenster blieb schwarz (getattr)
- Funktionen: `view3_wide_cam`, `view3_frame_calc`, `view3_frame`, `view3_info`, `cams_status`, `tkv`, `v3_avail`, `v3_cur`, `_v3_tk_set`, `_v3_tk_next`, `_v3_tk_swap`, `_v3_tk_menu`, `_v3_qs_list`, `_v3_qs_paint`, `_v3_wide_img`, `_v3_lease`, `_v3_tk_update_video`, `_v3_tk_tap`, `_help_v3`, `view3_selftest`
- überschreibt: `App._qs_list` (581); `App._qs_paint` (570); `App._update_video` (578); `cams_status` (440); `tkv` (581)
- wird überschrieben von: `App._update_video` → 639zzzl; `cams_status` → 639zzi
- nutzt: 163_weitwinkel (weit_head_deg, weit_missing, weit_sim_cam); 318_blickwinkel (cam_fov_h, cam_fov_hv); 581_fenster_ansicht (tkv, tkv_set); 072_servo_planer (servo_pos_deg); 162_kopf_auto (kopf_ov_fov); 290_simulator_verbindung (cam_fov); 440_zusatzkameras (cams_status)
- genutzt von: 5 Teilen
- Themen (CI): erkennung, programm, simulator
- Tests: `werkzeuge/ansichten_test.py`, `werkzeuge/lupe_test.py` · Selbsttest `view3_selftest`

### `639zw_weit_wache.py` · 1460 Zeilen
«Weitwinkel = Wache, Kopf = Detektiv» – leichte KI auf dem Weitwinkelbild (nur Person, optional Tier / Fahrzeug ruft den Kopf), Auslösezonen im Weitwinkelbild (Zonen-Editor /zones?cam=weit), Wärmebild-Fusion nachts ab Werk an (ohne Wärme kein Personen-Alarm), Zähler /api/wache, Anleitung «Weitwinkel einrichten und testen».
- Einstieg (Kopf): weit_ki_frame(), weit_pick(), wk_ai(), wk_zones_active(), alarm_gate(), fus_decide() (Wärmebild-Bestätigung), _639zw_routes() (/api/wache, /api/weit/…; in ROUTE_HOOKS)
- Entscheide (Kopf): Weitwinkel = Wache, Kopf = Detektiv (Besitzer 07.11.2026); neue Zonen und Klassen: alle drei ab Werk, Wärmebild-Bestätigung nachts auch für bestehende Geräte (14.11.2026)
- Funktionen: `_wk_infer_locked`, `wk_kind`, `wk_classes`, `wk_ai`, `wk_dark`, `wk_mode`, `wz_spec`, `wz_on_head`, `wz_geom`, `wz_head`, `wz_dir`, `wz_pic`, `wz_key`, `wz_key_name`, `wz_world`, `wz_raw`, `wz_store`, `wz_targets`, `wk_zones_clean`, `wk_zones_active`, `wk_zone_ok`, `wk_foot`, `wk_draw_zones`, `wk_wanted`, `wk_gap`, `wk_crop`, `weit_ki_frame`, `weit_pick`, `fus_thermal_ok`, `fus_night`, `fus_spots`, `fus_box_dir`, `fus_match`, `fus_cover`, `fus_sample`, `fus_decide`, `fus_note`, `alarm_gate`, `_wk_th_wanted`, `heat_confirm_migrate`, `timeline_build`, `wache_state`, `wk_cam`, `wk_zones_view`, `wk_zones_save`, `_639zw_routes`, `wk_raw`, `_wk_tk_build_section`, `wk_zone_lines`, `wk_tk_view`, `_help_wk`, `weit_wache_selftest`
- Klassen: `_WkCam` (1 Methoden)
- Routen: `/api/wache`, `/api/weit/zones (POST)`, `/api/weit/frame.jpg`
- Einstellungen: `kopf_ov_ki_fps`
- überschreibt: `AIDetector.infer` (180); `App._build_section` (639d); `ThermalCam.wanted` (557); `alarm_gate` (317); `timeline_build` (559)
- wird überschrieben von: `App._build_section` → 639zz, 639zzp … (23 Teile, zuletzt 639zzzzzzzzzzzp); `ThermalCam.wanted` → 639zzi, 639zzzw; `alarm_gate` → 639zy; `weit_ki_frame` → 639zzp; `wk_ai` → 639zz
- trägt ein: `ROUTE_HOOKS` ← `_639zw_routes`
- nutzt: 162_kopf_auto (kopf_ov_cam, kopf_ov_deg, kopf_ov_fov, kopf_ov_target …); 030_zonen_anwesenheit_zeitplaene (_clean_zone, _num, point_in_poly); 020_einstellungen (log_important, push_alert); 072_servo_planer (servo_pos, servo_pos_deg); 137_neuigkeiten (news_seen, news_state); 163_weitwinkel (weit_mount, weit_sim_cam); 290_simulator_verbindung (cam_fov, sim_eco_now); 318_blickwinkel (cam_fov_h, cam_on_head) · +10 Teile
- genutzt von: 6 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/weit_zonen_test.py` · Selbsttest `weit_wache_selftest`

### `639zx_sim_intern.py` · 1082 Zeilen
«Simulator intern» – MoveEye Sim abgespeckt direkt auf dem Raspberry Pi 5 (arm64): holen und prüfen wie ein Update, auspacken, starten, mit localhost verbinden, «Beenden» = zurück zur vorherigen Verbindung.
- Einstieg (Kopf): simpi_start(), simpi_stop(), simpi_install(), simpi_state(), simpi_routes() / _639zx_routes() (/api/simintern; in ROUTE_HOOKS), simpi_tk_build() (Fenster); Teile als Programmtext in der ZIP (SIMPI_PY, zd_exec)
- Entscheide (Kopf): unterwegs ohne HP / PC den Simulator abgespeckt auf dem Pi (Besitzer 03.11.2026); alte Starter einmal pro Version aufräumen (07.11.2026)
- Funktionen: `simpi_dir`, `simpi_inst_dir`, `simpi_state_file`, `simpi_arch_ok`, `simpi_possible`, `_simpi_read`, `_simpi_write`, `_simpi_pid_alive`, `simpi_running`, `simpi_tk_build`, `simpi_resources`, `simpi_check`, `_simpi_sha`, `simpi_install`, `_simpi_user`, `_simpi_display`, `_simpi_port_free`, `simpi_cmd`, `_simpi_url_set`, `_simpi_launch`, `_simpi_work`, `simpi_start`, `_simpi_kill`, `_simpi_restore`, `simpi_stop`, `_simpi_watch`, `_simpi_watch_start`, `simpi_state`, `simpi_routes`, `_639zx_routes`, `_simpi_desktop_exec`, `simpi_starter_kind`, `_simpi_homes`, `_simpi_safe_pw`, `_simpi_new_starter`, `simpi_launcher_cleanup`, `simpi_line`, `simpi_tr_num`, `tr_err`, `_help_simpi`, `simpi_selftest`
- Routen: `/api/simintern (POST)`
- überschreibt: `tr_err` (560)
- trägt ein: `ROUTE_HOOKS` ← `_639zx_routes`
- nutzt: 300_werkzeuge_simulator3d (sim3d_fetch, sim3d_path, sim3d_ready); 180_ki_tierarten_helfer_tunnel (sim_switch); 290_simulator_verbindung (sim_base); 340_spiele_seiten (sim_set); 639zzzzzzzzzzzzzh_sim_wahl (_sim_url_norm)
- genutzt von: 3 Teilen
- Themen (CI): programm, simulator
- Tests: `werkzeuge/sim_intern_test.py` · Selbsttest `simpi_selftest`

### `639zy_fehlalarm_push.py` · 1417 Zeilen
Paket «Fehlalarme und Pushes» – doppelte Bestätigung messbar (ab Werk in einer Zeile), Fehlalarm-Stellen lernen (3 × in 7 Tagen -> eine Frage «künftig ignorieren?»), Windschutz für Pflanzen-Bereiche, Pushes bündeln («+N weitere in M Min.» mit Bildstreifen), Zonen-Name im Push, kurzer Clip, «Bilder bleiben zu Hause».
- Einstieg (Kopf): fp_spot_note() / fp_spot_ask() (Fehlalarm-Stellen lernen), wind_guard_filter(), fp_bundle_add() / fp_bundle_take() (Pushes bündeln), push_short(), push_long(), _639zy_routes() (in ROUTE_HOOKS)
- Entscheide (Kopf): Paket «Fehlalarme und Pushes» (Besitzer 07.11.2026); doppelte Bestätigung ab Werk: entscheidet der Besitzer nach den HP-Messungen (ALARM_CONFIRM2_WERK); «Bilder bleiben zu Hause» ab Werk aus (Entscheid offen)
- Funktionen: `fp_file`, `fp_load`, `fp_save`, `fp_cell`, `fp_feet`, `fp_key`, `fp_spot_note`, `fp_spot_forget`, `fp_spot_due`, `fp_spot_check`, `fp_by_tok`, `fp_open`, `fp_cell_points`, `fp_spot_answer`, `fp_spot_pic`, `fp_spot_ask`, `fp_buttons`, `alx_ntfy_actions`, `alx_telegram_markup`, `fp_pending`, `alx_label`, `rec_set_false`, `alarm_ctx_note`, `wg_feed`, `wg_veg`, `wg_wind`, `wind_guard_filter`, `_fp_wind`, `_fp_thumb`, `fp_bundle_add`, `fp_bundle_pop`, `fp_pick4`, `fp_strip`, `fp_more_text`, `fp_bundle_take`, `fp_bundle_tick`, `_fp_person`, `fp_zone_name`, `push_short`, `push_long`, `pb_dir`, `pb_prune`, `pb_store`, `pb_link`, `fp_home`, `sx_push_jpg`, `email_send`, `fp_clip_feed`, `_fp_even`, `fp_clip_gif`, `fp_clip_mp4`, `fp_clip_make`, `_fp_multipart`, `fp_clip_channel`, `fp_clip_send`, `fp_clip_job`, `_fp_dispatch`, `alarm_gate`, `fp_state`, `_639zy_routes`, `_help_fp`, `fp_selftest`
- Routen: `/na/fs/<tok>/<act> (POST)`, `/api/fehlalarm_stellen (POST)`, `/pb/<name>`
- Einstellungen: `push_clip_s`, `push_clip_kb`
- überschreibt: `Notifier._dispatch` (060); `Notifier.person` (579b); `WeatherAnalyzer.wind` (190); `alarm_ctx_note` (552); `alarm_gate` (639zw); `alx_label` (066); `alx_ntfy_actions` (066); `alx_telegram_markup` (066); `email_send` (060); `push_long` (635b); `push_short` (635b); `rec_set_false` (430); `sx_push_jpg` (579a)
- wird überschrieben von: `Notifier._dispatch` → 639zzc, 639zzzzp, 639zzzzq; `Notifier.person` → 639zzzzzg; `alx_ntfy_actions` → 639zzzzb, 639zzzzp; `alx_telegram_markup` → 639zzzzb, 639zzzzp
- trägt ein: `ROUTE_HOOKS` ← `_639zy_routes`
- nutzt: 066_alarm_extras (_alx_label_load, alarm_ctx_note, alarm_gate, alx_base …); 635b_push_kurz (pk_line, pk_tr, pk_trf, push_long …); 030_zonen_anwesenheit_zeitplaene (point_in_poly, sleep_to_ang, zone_here, zones_set); 060_sicherung_schutz_klima (Notifier, email_send); 190_relais_wetter_tracker (WeatherAnalyzer, iou); 578_sicher (sx_err, sx_push_jpg); 050_meldungen_push (_hdr); 072_servo_planer (servo_pos) · +4 Teile
- genutzt von: 1 Teilen
- Themen (CI): erkennung, programm, push
- Tests: `werkzeuge/stille_fehler_test.py` · Selbsttest `fp_selftest`

### `639zz_objekte_profile.py` · 1523 Zeilen
Objekte und Profile – Erkennungsprofile (🏕️ Nacht am Zelt, 🌳 Garten tagsüber, 🏠 Hausüberwachung, 🔋 Akku sparen; von Hand, per Zeitplan oder bei tiefem Akku), Wildtiere mit Namen («🦊 Fuchs beim Zelt»), Fahrzeuge je Art (melden / nur protokollieren / ignorieren), Dinge (Paket vor der Tür, liegen gelassen, Gegenstand weg).
- Einstieg (Kopf): PROFILES, prof_effective(), prof_tick(), prof_set(), ThingsWatch / SeenWatch / StaticChange, obj_push(), ANIMAL_HOOKS, animal_hooks_call(), _639zz_routes() (/api/profile; in ROUTE_HOOKS), _tcp_639zz() (in TEXT_CHOICE_HOOKS)
- Entscheide (Kopf): Paket «Objekte und Profile» (vom Besitzer freigegeben)
- Funktionen: `wild_canon`, `wild_name`, `own_ai_classmap`, `obj_zone_phrase`, `obj_push_text`, `animal_hooks_call`, `obj_push`, `push_kind`, `obj_zone_of`, `_obj_jpg`, `prof_def`, `prof_energy`, `_prof_sched`, `prof_effective`, `prof_mode_default`, `prof_tick`, `prof_set`, `prof_why_text`, `prof_proc_width`, `prof_motion`, `_prof_detect`, `wk_ai`, `own_big_paths`, `own_ai_paths`, `_clean_schedule`, `schedule_save`, `prof_animal_policy`, `veh_policy`, `_grow`, `_obj_pkg_zone`, `_obj_remembered_save`, `_obj_remembered_load`, `things_check`, `obj_event`, `prof_frame`, `prof_state`, `prof_routes`, `_639zz_routes`, `_tcp_639zz`, `set_text`, `prof_web_de_refresh`, `_prof_tk_build_section`, `_prof_tk_panel`, `objprof_selftest`
- Klassen: `SeenWatch` (2 Methoden), `ThingsWatch` (6 Methoden), `StaticChange` (6 Methoden)
- Routen: `/api/profile (POST)`
- Einstellungen: `det_profile`, `prof_batt_on`, `prof_batt_pct`, `veh_car`, `veh_moto`, `veh_bike`, `veh_truck`, `obj_pkg_on`, `obj_pkg_min`, `obj_pkg_zone`, `obj_left_on`, `obj_left_min`, `obj_gone_on`, `obj_remember_min`, `obj_remembered`, `ai_model_big`
- überschreibt: `AIDetector.detect` (180); `App._build_section` (639zw); `_clean_schedule` (030); `own_ai_classmap` (195); `own_ai_paths` (195); `push_kind` (635b); `schedule_save` (030); `set_text` (579a); `wk_ai` (639zw)
- wird überschrieben von: `AIDetector.detect` → 639zzz; `App._build_section` → 639zzp, 639zzzn … (22 Teile, zuletzt 639zzzzzzzzzzzp); `obj_push` → 639zzzzzg; `set_text` → 639zzzzz_schlaf_wecken
- trägt ein: `ROUTE_HOOKS` ← `_639zz_routes`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zz`
- nutzt: 030_zonen_anwesenheit_zeitplaene (_clean_schedule, apply_privacy, point_in_poly, schedule_active …); 195_ki_eigenes_modell (own_ai_classmap, own_ai_paths, own_ai_switched); 180_ki_tierarten_helfer_tunnel (AIDetector, species_for); 579a_push_logik (_px_held, push_allowed); 635b_push_kurz (_pk_cut, push_kind); 020_einstellungen (manual_active); 170_ki_personen (ai_model_dirs); 190_relais_wetter_tracker (iou) · +4 Teile
- genutzt von: 5 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/flipper_test.py` · Selbsttest `objprof_selftest`

### `639zzb_piper_stimme.py` · 1401 Zeilen
Piper-Stimme – natürliche Offline-Stimme (neuronales TTS) für Ansagen, Test und «Gesundheit!»: Stimme pro Sprache, Tempo, Lautstärke, «Stimme testen», Laden mit fester Prüfsumme, Ersatz pico2wave / espeak-ng; zu hören am Lautsprecher, im Browser, im Pi-Fenster und im Simulator.
- Einstieg (Kopf): piper_synth(), tts_make(), tts_engine(), sound_play(), piper_ready(), PIPER_VOICES, _um_639zzb() (in CFG_MIGRATIONS), _tcp_639zzb() (in TEXT_CHOICE_HOOKS), _639zzb_routes() (/api/piper; in ROUTE_HOOKS)
- Entscheide (Kopf): Piper als Stimme von MoveEye (Besitzer 07.11.2026, freigegeben); Motor nach Lizenz (das Produkt wird verkauft); it_IT-paola gesperrt, bis die Herkunft geklärt ist (07.11.2026)
- Funktionen: `piper_dir`, `piper_cache_dir`, `piper_paths`, `piper_pin_ok`, `piper_pinned`, `piper_installed`, `piper_runtime`, `piper_voice_for`, `piper_ready`, `piper_key`, `piper_cache_path`, `piper_cache_put`, `piper_cache_trim`, `_piper_reader`, `piper_worker_start`, `piper_worker_stop`, `_piper_idle_watch`, `piper_synth`, `piper_warm`, `tts_make`, `piper_cached`, `piper_ahead`, `_piper_ahead_run`, `piper_ahead_wait`, `piper_ahead_clear`, `_um_639zzb`, `piper_speed_migrate`, `tts_engine`, `speech_alert`, `speech_to_sim`, `_announce_file_id`, `sound_play`, `piper_url`, `piper_check_file`, `piper_fetch`, `piper_download`, `piper_delete`, `piper_espeak_install`, `piper_install`, `piper_test`, `piper_engine_label`, `piper_state`, `piper_text`, `_tcp_639zzb`, `_639zzb_routes`, `piper_tk_box`, `_help_piper`, `_piper_boot_warm`, `piper_selftest`
- Routen: `/api/piper (POST)`, `/api/tts_audio/<name>`
- Einstellungen: `tts_speed`, `tts_volume`
- überschreibt: `sound_play` (250); `tts_engine` (250); `tts_make` (250)
- trägt ein: `CFG_MIGRATIONS` ← `_um_639zzb`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzb`, `ROUTE_HOOKS` ← `_639zzb_routes`
- nutzt: 250_klatschen_bluetooth_ton (sound_play, tts_engine, tts_make, tts_say); 390_protokoll_bedienermodus (_upd_error, _upd_request); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 240_audio (sounds_dir); 290_simulator_verbindung (sim_base); 554_sim_lautsprecher (sim_speaker)
- genutzt von: 13 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/claude_stimme_test.py`, `werkzeuge/piper_test.py` · Selbsttest `piper_selftest`

### `639zzc_datentausch.py` · 2863 Zeilen
«🎒 Datentausch» (am Bildschirm «Digitaler Rucksack», Symbol 🎒 ab 20.12.2026) – Dateien teilen unter Mehr und /tausch: «📂 Für alle» (mit Ordnern) und «👤 Meine Dateien», Vorschaubilder, Hochladen in Stücken (fortsetzbar, iPhone), Rechte pro Benutzer, Gäste nur ansehen, Grenzen und freier Speicher, Push gebündelt, Protokoll.
- Einstieg (Kopf): tausch_list(), tausch_up_start() / tausch_up_chunk() / tausch_up_finish(), tausch_file(), tausch_can_see(), user_perms(), TAUSCH_PAGE (/tausch), _639zzc_routes() (in ROUTE_HOOKS)
- Entscheide (Kopf): Paket «📁 Datentausch» (Besitzer, freigegeben 07.11.2026); Hochladen, das nicht hängen bleibt (08.11.2026); am Bildschirm «Digitaler Rucksack», Adressen und Rechte heissen weiter tausch… / files_… (CLAUDE.md); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026)
- Funktionen: `user_perms`, `tausch_imply`, `tausch_clean_name`, `tausch_ext`, `tausch_blocked`, `tausch_magic_exec`, `tausch_type`, `_tz_drive_ok`, `tausch_root`, `tausch_disk_free`, `_tz_write_json`, `_tz_meta_ok`, `_tz_load`, `_tz_folders_save`, `tausch_who`, `tausch_can_see`, `tausch_can_down`, `tausch_can_del`, `tausch_rate`, `tausch_usage`, `tausch_limits`, `tausch_fmt`, `tausch_room_error`, `tausch_public`, `tausch_list`, `tausch_up_start`, `_tz_up_get`, `tausch_up_chunk`, `tausch_up_finish`, `tausch_up_abort`, `_tz_unique`, `tausch_delete`, `tausch_mkdir`, `tausch_rmdir`, `tausch_file`, `tausch_is_text`, `tausch_can_edit`, `_tz_extra_room`, `_tz_read`, `tausch_text_get`, `tausch_text_save`, `tausch_create`, `_tz_chat`, `tausch_chat_clean`, `tausch_chat_get`, `tausch_chat_wait`, `_tz_chat_changed`, `_tz_chat_rewrite`, `tausch_chat_post`, `tausch_chat_change`, `tausch_img_dims`, `_tz_jpg_write`, `tausch_thumb_make`, `tausch_thumb_queue`, `_tz_thumb_worker`, `tausch_push_note`, `tausch_chat_note`, `_tz_bundle`, `tausch_push_text`, `tausch_chat_text`, `tausch_push_ok`, `tausch_push_tick`, `tausch_push_deliver`, `tausch_push_send`, `tausch_push_user`, `_tz_webpush_to`, `_tz_push_worker`, `_tz_dispatch`, `_tz_webpush`, `users_push_dispatch`, `_tz_send`, `_tz_int`, `tausch_guest_ok`, `tausch_guest_list`, `_639zzc_routes`, `_tz_tk_more_bar`, `tausch_page_html`, `tausch_guest_html`, `_help_tz`, `tausch_selftest`
- Routen: `/tausch`, `/tausch/`, `/api/tausch (POST)`, `/api/tausch/chunk (POST)`, `/api/tausch/text`, `/api/tausch/chat`, `/tausch/dl/<fid>`, `/tausch/svg/<fid>`, `/tausch/view/<fid>`, `/tausch/thumb/<fid>.jpg`, `/tausch/prev/<fid>.jpg`, `/g/<token>/tausch`, `/g/<token>/tausch/list`, `/g/<token>/tausch/text/<fid>`, `/g/<token>/tausch/chat/<fid>`, `/g/<token>/tausch/t/<fid>.jpg`, `/g/<token>/tausch/p/<fid>.jpg`
- Einstellungen: `tausch_on`, `tausch_guest`, `tausch_push`, `tausch_block_exec`, `tausch_total_gb`, `tausch_file_mb`, `tausch_user_gb`, `tausch_free_gb`
- überschreibt: `App._tk_more_bar` (639zj); `Notifier._dispatch` (639zy); `Notifier._webpush` (060); `user_perms` (040); `users_push_dispatch` (041)
- wird überschrieben von: `App._tk_more_bar` → 639zze, 639zzz … (11 Teile, zuletzt 639zzzzzzx); `Notifier._dispatch` → 639zzzzp, 639zzzzq; `tausch_delete` → 639zzzzv_vorlesen, 639zzzzzzzt_dateimanager; `tausch_guest_html` → 639zzd, 639zzw … (4 Teile, zuletzt 639zzzzzzzzzzzzzmc); `tausch_guest_list` → 639zzd; `tausch_list` → 639zzd, 639zzzn … (4 Teile, zuletzt 639zzzzzzzt_dateimanager); `tausch_mkdir` → 639zzzzk_claude_werkzeuge, 639zzzzzzzt_dateimanager; `tausch_page_html` → 639zzd, 639zzzzo … (4 Teile, zuletzt 639zzzzzzzt_dateimanager); `tausch_rmdir` → 639zzzzk_claude_werkzeuge, 639zzzzzzzt_dateimanager; `tausch_up_finish` → 639zzw; `tausch_up_start` → 639zzw; `tausch_usage` → 639zzzzzzzt_dateimanager; `users_push_dispatch` → 639zzzzp
- trägt ein: `ROUTE_HOOKS` ← `_639zzc_routes`
- nutzt: 041_benutzer_zugang (_users_ntfy_send, _users_ntfy_url, users_push_dispatch, users_push_wants); 050_meldungen_push (webpush_send, webpush_subs, webpush_supported); 040_speichern_passwort (user_get, user_perms); 420_webzugang_aufnahmen (_dev_kind, _mount_of); 578_sicher (sx_err, sx_req_lang); 060_sicherung_schutz_klima (Notifier); 074_servo_diagnose (_h); 090_system_fern_sichtungen (guest_ok) · +3 Teile
- genutzt von: 25 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/orte_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/tausch_test.py`, `werkzeuge/vorlesen_test.py` · Selbsttest `tausch_selftest`

### `639zzd_bestimmen.py` · 1377 Zeilen
«🌿 Bestimmen» im Datentausch – die Art auf einem Foto erkennen (Pflanze, Tier, Pilz, Insekt) mit BioCLIP 1 ganz auf dem Pi: die drei wahrscheinlichsten Arten mit deutschem und lateinischem Namen und Prozent, sonst die sichere Gattung / Familie; Modell einmal laden mit fester Prüfsumme, Rechnen in einem eigenen Prozess, Zwischenspeicher pro Datei, auch für Gäste.
- Einstieg (Kopf): bio_infer(), bio_card(), bio_install() / bio_download(), bio_info_get() (Artinfo), _639zzd_routes() (/api/tausch/bio; in ROUTE_HOOKS); Programmtext in der ZIP (BIO_PY, zd_exec)
- Entscheide (Kopf): «Bestimmen» mit BioCLIP ganz auf dem Pi (Besitzer 08.11.2026, Entscheide fest); Artinfo-Karte zu jeder der drei Arten (08.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `bio_dir`, `bio_path`, `bio_pinned`, `bio_total`, `bio_installed`, `bio_ok_mark`, `bio_runtime`, `bio_info_pinned`, `bio_info_path`, `bio_info_installed`, `bio_info_close`, `bio_info_get`, `_bio_edible`, `_bio_wiki_url`, `bio_card`, `_bio_reader`, `bio_worker_start`, `bio_worker_stop`, `_bio_idle_watch`, `bio_infer`, `bio_cache_dir`, `bio_key`, `bio_cache_get`, `bio_cache_put`, `bio_file_sha`, `bio_group`, `bio_name`, `bio_pct`, `bio_format`, `bio_url`, `bio_fetch`, `bio_free_need`, `bio_download`, `bio_delete`, `bio_install`, `bio_job_run`, `bio_file`, `bio_can`, `bio_state`, `tausch_list`, `tausch_guest_list`, `_639zzd_routes`, `tausch_page_html`, `tausch_guest_html`, `_help_bio`, `bio_selftest`
- Routen: `/api/tausch/bio (POST)`, `/g/<token>/tausch/bio/<fid> (POST)`
- überschreibt: `tausch_guest_html` (639zzc); `tausch_guest_list` (639zzc); `tausch_list` (639zzc); `tausch_page_html` (639zzc)
- wird überschrieben von: `bio_free_need` → 639zzzzw_host_demo; `tausch_guest_html` → 639zzw, 639zzx, 639zzzzzzzzzzzzzmc; `tausch_list` → 639zzzn, 639zzzzk_claude_werkzeuge, 639zzzzzzzt_dateimanager; `tausch_page_html` → 639zzzzo, 639zzzzv_vorlesen, 639zzzzzzzt_dateimanager
- trägt ein: `ROUTE_HOOKS` ← `_639zzd_routes`
- nutzt: 639zzc_datentausch (_tz_load, tausch_can_see, tausch_guest_html, tausch_guest_list …); 578_sicher (sx_req_lang); 639zzb_piper_stimme (piper_check_file)
- genutzt von: 14 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/bioclip_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `bio_selftest`

### `639zze_untersuchen.py` · 948 Zeilen
«🔍 Untersuchen» – ein Sofortbild der Live-Ansicht (Kopf, Weitwinkel, Wärmebild) oder ein hochgeladenes Foto untersuchen: Personen / Tiere / Fahrzeuge mit der KI, Arten mit BioCLIP (639zzd), Rahmen + Beschriftung über dem Live-Bild, Artinfo-Karte beim Antippen, Ergebnis automatisch im Datentausch-Ordner «Funde».
- Einstieg (Kopf): unt_start(), unt_detect(), unt_bio(), unt_state(), _639zze_routes() / _639zze_routes_2() (/api/untersuchen…; in ROUTE_HOOKS), _pf_639zze() (in PAGE_FILTERS); Programmtext in der ZIP (UNT_PY, zd_exec)
- Entscheide (Kopf): Idee 11 «Untersuchen» (Besitzer 09.11.2026, Entscheide fest)
- Funktionen: `unt_perms`, `unt_box`, `unt_cams`, `unt_frame`, `unt_aim`, `unt_kind`, `unt_detect`, `unt_bio`, `unt_save`, `unt_start`, `unt_result_json`, `unt_state`, `unt_text`, `unt_image`, `_639zze_routes`, `unt_live_html`, `_pf_639zze`, `unt_guest_js`, `_639zze_routes_2`, `_unt_tk_more_bar`, `_help_unt`, `unt_selftest`
- Routen: `/api/untersuchen (POST)`, `/api/untersuchen/upload (POST)`, `/api/untersuchen/img/<jid>.jpg`, `/g/<token>/untersuchen (POST)`
- überschreibt: `App._tk_more_bar` (639zzc)
- wird überschrieben von: `App._tk_more_bar` → 639zzz, 639zzzzd … (10 Teile, zuletzt 639zzzzzzx)
- trägt ein: `ROUTE_HOOKS` ← `_639zze_routes`, `PAGE_FILTERS` ← `_pf_639zze`, `ROUTE_HOOKS` ← `_639zze_routes_2`
- nutzt: 639zzd_bestimmen (bio_cache_get, bio_cache_put, bio_download, bio_format …); 639zzc_datentausch (_tz_folders_save, _tz_load, _tz_unique, _tz_write_json …); 040_speichern_passwort (user_get, user_perms); 072_servo_planer (servo_goto, servo_pos_deg); 290_simulator_verbindung (cam_fov, servo_half); 090_system_fern_sichtungen (guest_ok); 120_eigenes_wlan_uhr_ort (gps_now); 210_demo (demo_ai) · +3 Teile
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/untersuchen_test.py` · Selbsttest `unt_selftest`

### `639zzf_bildkopf.py` · 166 Zeilen
Bildgrösse aus dem Dateikopf (vor cv2.imdecode bei hochgeladenen Bildern – Schutz vor Pixelbomben).
- Einstieg (Kopf): img_head(), img_head_ok(), img_decode_checked() (vor cv2.imdecode), IMG_MP_MAX, IMG_SIDE_MAX
- Funktionen: `img_head`, `img_head_ok`, `img_decode_checked`, `_bk_bomb`, `bk_selftest`
- genutzt von: 5 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/tausch_test.py`, `werkzeuge/untersuchen_test.py` · Selbsttest `bk_selftest`

### `639zzg_fotaq.py` · 629 Zeilen
«Flight of the Amazon Queen» (1995, CD-Fassung mit Sprachausgabe, Deutsch und Englisch) in der Spielecke – ScummVM als WebAssembly im Browser, Paket einmal laden (Admin, feste Grösse + sha256, Fortschritt, 2 GB frei), Kachel «⌨️ Am PC» mit Hinweis, Warnseite auf iPad/iPhone, Spiele-Port /g/fotaq/.
- Einstieg (Kopf): fotaq_state(), fotaq_action(), fotaq_download(), fotaq_start_html(), games_list(), games_file(), FOTAQ_FILES (feste Grösse + sha256); Programmtext in der ZIP (FOTAQ_PY, zd_exec); ohne ZIP Ersatz fotaq_state / fotaq_action
- Entscheide (Kopf): CD-Fassung mit Sprache, Deutsch und / oder Englisch wählbar (Besitzer 09.11.2026, Entscheide fest); Fassung «Test B» wird das Spiel (14.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `fotaq_state`, `fotaq_action`, `fotaq_dir`, `fotaq_dl_dir`, `fotaq_pinned`, `fotaq_total`, `fotaq_unpacked`, `_fotaq_url`, `_fotaq_ok_read`, `_fotaq_ok_write`, `_fotaq_part_ok`, `fotaq_engine`, `fotaq_ios`, `fotaq_game`, `fotaq_langs`, `fotaq_installed`, `_fotaq_games_index`, `_fotaq_unzip`, `fotaq_need`, `fotaq_download`, `fotaq_cancel`, `fotaq_delete`, `fotaq_remove_lang`, `games_list`, `games_file`, `fotaq_start_html`, `fotaq_start_file`, `_help_fotaq`, `fotaq_selftest`
- überschreibt: `games_file` (340); `games_list` (340)
- wird überschrieben von: `fotaq_action` → 639zzn, 639zzv; `fotaq_state` → 639zzn, 639zzv; `games_file` → 639zzn, 639zzv; `games_list` → 639zzn
- nutzt: 340_spiele_seiten (games_file, games_list); 639zzd_bestimmen (bio_fetch, bio_free_need); 639zzb_piper_stimme (piper_check_file)
- genutzt von: 4 Teilen
- Themen (CI): programm, spiele
- Tests: `werkzeuge/fertigspiele_test.py`, `werkzeuge/spiele_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `fotaq_selftest`

### `639zzh_spiele_vorschau.py` · 110 Zeilen
Vorschaubilder der Spiele-Kacheln vom Haupt-Server (gleicher Ursprung wie die Seite, auch über https).
- Einstieg (Kopf): game_thumb_file(), game_thumb_src(), _game_icon(), _639zzh_routes() (…/thumb/<game>; in ROUTE_HOOKS)
- Funktionen: `game_thumb_file`, `game_thumb_src`, `_game_icon`, `_639zzh_routes`, `gthumb_selftest`
- Routen: `/party/thumb/<game>`, `/spiele/thumb/<game>`, `/p/<key>/thumb/<game>`
- überschreibt: `_game_icon` (340)
- trägt ein: `ROUTE_HOOKS` ← `_639zzh_routes`
- nutzt: 340_spiele_seiten (_game_icon, games_file, games_list); 320_spielecke (party_on); 330_usb_geraete (lan_guest_ip)
- Themen (CI): blinki, programm, spiele
- Tests: Selbsttest `gthumb_selftest`

### `639zzi_kamerawahl.py` · 735 Zeilen
«Kamerawahl» – auf echter Hardware kleine Bilder (Kacheln) aller Videoquellen auf dem Live-Bild (Kopf, Weitwinkel, Wärmebild, USB-, Pi- und Netzwerk-Kameras); antippen = diese Kamera gross, NUR die Anzeige (Erkennung und Einstellungen bleiben); fehlt Kopf / Weitwinkel / Wärmebild, eine graue Kachel «nicht angeschlossen» mit Hinweis; mehr als Platz hat: «⋯ Kameras».
- Einstieg (Kopf): kw_list(), kw_find(), KwPreview / kw_pv() (/cam_view/…), kw_thumb() (/cam_thumb/…), kw_routes() / _639zzi_routes() (in ROUTE_HOOKS), scan_sources(), KAMWAHL_JS
- Entscheide (Kopf): Kamerawahl im Live-Bild (Besitzer 09.11.2026, Entscheid bestätigt); Namen der Kameras in der Seitensprache (10.11.2026)
- Funktionen: `kw_usb_cams`, `kw_pi_cams`, `kw_used`, `kw_icon`, `kw_head_ok`, `kw_thermal_ok`, `kw_list`, `kw_pv_bad`, `kw_find`, `kw_pv`, `kw_pv_close`, `scan_sources`, `_kw_thermal_wanted`, `_kw_extra_process`, `kw_small`, `kw_frame`, `kw_thumb`, `kw_routes`, `_639zzi_routes`, `cams_status`, `_help_kw`, `kamwahl_selftest`
- Klassen: `KwPreview` (5 Methoden)
- Routen: `/cam_thumb/<path:key>`, `/cam_view/<path:key>`
- überschreibt: `ExtraCam._process` (440); `ThermalCam.wanted` (639zw); `cams_status` (639zv); `scan_sources` (210)
- wird überschrieben von: `ExtraCam._process` → 639zzzzzzw; `ThermalCam.wanted` → 639zzzw
- trägt ein: `ROUTE_HOOKS` ← `_639zzi_routes`
- nutzt: 200_erkennung_videoquellen (CvSource, _pi_cams, _v4l_internal, cam_turn_frame …); 210_demo (_v4l_name, open_source, scan_sources); 230_waermebild (ThermalCam, thermal_absent); 440_zusatzkameras (ExtraCam, cams_status); 090_system_fern_sichtungen (remote_stream); 390_protokoll_bedienermodus (toolmode_on); 639zv_drei_ansichten (view3_wide_cam)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/kamerawahl_test.py`, `werkzeuge/live_flacker_test.py`, `werkzeuge/live_sauber_test.py`, `werkzeuge/lupe_test.py`, `werkzeuge/netzkamera_loeschen_test.py` · Selbsttest `kamwahl_selftest`

### `639zzj_live_sauber.py` · 214 Zeilen
«Live-Bild sauber» – die Knöpfe auf dem Live-Bild (🎮, 🔍, 📷, Ansicht, Vollbild …) und die Kamera-Kacheln (639zzi, #v3-mini) sind ab Werk versteckt; Antippen des Bildes (PC: Maus darüber, Tastatur: Tab) zeigt sie 4 s, jede Berührung startet die 4 s neu, danach blenden sie weich aus; offene Menüs / Untersuchen / Steuern halten sie sichtbar. Schalter «Knöpfe im Live-Bild immer zeigen» (Einstellungen…
- Einstieg (Kopf): LVK_JS (Knöpfe auf dem Live-Bild ab Werk versteckt, Antippen zeigt sie), LVK_MS, _help_lvk()
- Entscheide (Kopf): das Live-Bild ist zu voll: Knöpfe und Kacheln ab Werk versteckt (Besitzer 10.11.2026)
- Funktionen: `_help_lvk`, `live_sauber_selftest`
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/ansichten_test.py`, `werkzeuge/erststart_test.py`, `werkzeuge/kamerawahl_test.py`, `werkzeuge/live_flacker_test.py`, `werkzeuge/live_sauber_test.py`, `werkzeuge/lupe_test.py`, `werkzeuge/untersuchen_test.py`, `werkzeuge/zeitfenster_test.py` · Selbsttest `live_sauber_selftest`

### `639zzk_pin_ueberall.py` · 217 Zeilen
«PIN überall im Browser» – die PIN-Frage auf jeder Seite für alles, was den Schutz ausschaltet, und der Selbsttest der Korrekturen «Rechte / Schutz» (Prüfung 10.11.2026)
- Einstieg (Kopf): _pf_pin() (in PAGE_FILTERS: PIN-Frage auf jeder Seite), PIN_ASK_JS, rechte_schutz_selftest()
- Entscheide (Kopf): Prüfung vom 10.11.2026: alle Punkte «Rechte / Schutz» korrigieren (Besitzer)
- Funktionen: `_pf_pin`, `rechte_schutz_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_pin`
- nutzt: 030_zonen_anwesenheit_zeitplaene (_clean_schedule, _sched_manual_note, sched_manual_restore, sched_user_changed …); 135_schutz (protect_auto_user, protect_pin_check, protect_siren_sync, web_disarms …); 390_protokoll_bedienermodus (_pin_hash)
- Themen (CI): programm, rechte
- Tests: `werkzeuge/erststart_test.py`, `werkzeuge/rechte_schutz_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `rechte_schutz_selftest`

### `639zzl_deutsch_luecken.py` · 117 Zeilen
deutsche Lücken der Web-Seiten – Texte, die es in der Python-Tabelle DE gibt, aber nie in die deutsche Liste einer Seite (I18N.de / TX) kopiert wurden, erscheinen auf der deutschen Seite nicht mehr englisch.
- Einstieg (Kopf): i18n_de_gaps(), i18n_de_fill(), _pf_639zzl() (in PAGE_FILTERS)
- Funktionen: `_i18n_js_str`, `i18n_de_gaps`, `i18n_de_fill`, `_pf_639zzl`, `deutsch_luecken_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzl`
- nutzt: 074_servo_diagnose (_h); 510_web_kopf_alarm (i18n_loader)
- Themen (CI): programm, web
- Tests: `werkzeuge/deutsch_luecken_test.py` · Selbsttest `deutsch_luecken_selftest`

### `639zzm_uebersetzungen_luecken.py` · 672 Zeilen
Übersetzungen – die Lücken in Französisch / Italienisch / Romanisch geschlossen (Prüfung Punkt 7).
- Einstieg (Kopf): _HX_LUECKEN (fr / it / rm nach TRX), _RM_LUECKEN (nur wo TRX["rm"] fehlt)
- Entscheide (Kopf): fehlende Übersetzungen schliessen (Prüfung Punkt 7, Entscheid Besitzer); von Muttersprachlern noch zu prüfen
- Themen (CI): programm, web
- Tests: `werkzeuge/sprachen_tour_test.py`

### `639zzn_fertigspiele.py` · 447 Zeilen
Fertige freie Spiele zum Nachladen in der Spielecke (Abenteuer mit Angst, Heroine Dusk …) – jedes Spiel ein eigenes Paket (Release-Asset, feste Grösse + sha256), einzeln durch den Admin geladen und entfernt, Kachel wie die anderen Spiele, Spiele-Port /g/<id>/.
- Einstieg (Kopf): fs_state(), fs_download(), fs_delete(), games_list(), games_file(), FS_GAMES (Release-Asset, feste Grösse + sha256); Programmtext in der ZIP (FS_PY, zd_exec)
- Entscheide (Kopf): fertige, frei lizenzierte Browserspiele in der Spielecke (Besitzer 10.11.2026)
- Funktionen: `_fs_tile`, `fs_root`, `fs_dir`, `fs_dl_dir`, `fs_pinned`, `fs_installed`, `_fs_unzip`, `fs_download`, `fs_cancel`, `fs_delete`, `fs_state`, `fotaq_action`, `fotaq_state`, `games_list`, `games_file`, `_help_fs_item`, `_help_fs`, `fs_selftest`
- überschreibt: `fotaq_action` (639zzg); `fotaq_state` (639zzg); `games_file` (639zzg); `games_list` (639zzg)
- wird überschrieben von: `fotaq_action` → 639zzv; `fotaq_state` → 639zzv; `games_file` → 639zzv
- nutzt: 340_spiele_seiten (games_file, games_list); 639zzd_bestimmen (bio_fetch, bio_free_need); 639zzg_fotaq (fotaq_action, fotaq_state); 639zzb_piper_stimme (piper_check_file)
- genutzt von: 1 Teilen
- Themen (CI): programm, spiele
- Tests: `werkzeuge/fertigspiele_test.py`, `werkzeuge/spiele_test.py` · Selbsttest `fs_selftest`

### `639zzo_spiele_ordnen.py` · 118 Zeilen
Spiele unter «Mehr» aufgeräumt – EIN Einstieg: Unterreiter «Spielen», dort oben die Kachel «Spielecke» (/party); «Spiele freigeben» nur noch auf der Seite der Spielecke; Unterreiter «Spielecke» und Listeneintrag «Spielecke» in der Übersicht entfallen.
- Einstieg (Kopf): nav_html(), play_page() (Unterreiter «Spielen» mit Kachel «Spielecke»); Programmtext in der ZIP (SO_PY, zd_exec)
- Entscheide (Kopf): Spiele unter «Mehr» aufgeräumt, EIN Einstieg (Besitzer 10.11.2026)
- Funktionen: `nav_html`, `play_page`, `_so_help`, `spiele_ordnen_selftest`
- überschreibt: `nav_html` (470); `play_page` (639i)
- wird überschrieben von: `nav_html` → 639zzzc, 639zzzi_favoriten
- nutzt: 470_web_simulatorseite (nav_html); 639i_spielbereich (play_page)
- Themen (CI): programm, spiele
- Tests: `werkzeuge/spiele_ordnen_test.py` · Selbsttest `spiele_ordnen_selftest`

### `639zzp_qr_karten.py` · 1802 Zeilen
«▦ QR-Befehls-Karten» (experimentell, ab Werk aus) – eine gedruckte Karte (oder ein Handy-Bildschirm) mit einem QR-Code vor die Kamera halten, MoveEye liest den Code und führt den Befehl darin aus. Nur eigene Karten gelten (Prüfnummer HMAC mit einem Schlüssel dieses Geräts), Karten sperren, «Karten-Werkstatt» im Web.
- Einstieg (Kopf): qrk_start() / qrk_loop() / qrk_tick() (Kamera lesen), qrk_parse(), qrk_exec(), qrk_create(), QRK_PAGE (/karten), _639zzp_routes() (in ROUTE_HOOKS), _pf_qrk() (in PAGE_FILTERS), _tcp_639zzp() (in TEXT_CHOICE_HOOKS)
- Entscheide (Kopf): Idee 13 QR-Befehls-Karten (Besitzer, Entscheide 10.11.2026, fest); zwei Formen pro Karte wählbar (11.11.2026)
- Funktionen: `_qrk_b32`, `qrk_key`, `qrk_key_fp`, `qrk_mac`, `qrk_in_code`, `qrk_payload`, `qrk_parse`, `qrk_cards`, `qrk_card`, `qrk_check`, `qrk_qr_size`, `qrk_range`, `qrk_secret_hit`, `qrk_points`, `qrk_modes`, `qrk_make_param`, `qrk_what`, `qrk_create`, `qrk_save_now`, `qrk_edit`, `qrk_set_text`, `qrk_rotate`, `qrk_decoder_name`, `qrk_detector`, `qrk_decode`, `qrk_cams`, `qrk_grab`, `qrk_pause_reason`, `qrk_tick`, `qrk_loop`, `qrk_start`, `qrk_show`, `qrk_seen`, `qrk_spawn`, `qrk_feedback`, `_qrk_jpg`, `qrk_photo`, `qrk_exec`, `qrk_run`, `_qrk_label_img`, `qrk_draw`, `walktest_draw`, `weit_ki_frame`, `qrk_card_json`, `qrk_state`, `qrk_choices`, `_qrk_wrap`, `qrk_card_svg`, `qrk_card_png`, `qrk_print_page`, `qrk_admin_ok`, `_639zzp_routes`, `_pf_qrk`, `set_cfg`, `_tcp_639zzp`, `_qrk_tk_build_section`, `_help_qrk`, `qrk_selftest`
- Routen: `/api/qrk (POST)`, `/api/qrk/card/<cid>.<ext>`, `/karten`, `/karten/print`
- Einstellungen: `qrk_on`, `qrk_cam_head`, `qrk_cam_wide`, `qrk_rate`, `qrk_cooldown`, `qrk_feedback`, `qrk_photo`, `qrk_cpu_max`, `qrk_cards`, `qrk_secret`
- überschreibt: `App._build_section` (639zz); `set_cfg` (540); `walktest_draw` (415); `weit_ki_frame` (639zw)
- wird überschrieben von: `App._build_section` → 639zzzn, 639zzzo … (21 Teile, zuletzt 639zzzzzzzzzzzp); `qrk_exec` → 639zzzzzzw, 639zzzzzzzl; `qrk_make_param` → 639zzzzk_blinki_z_sprache, 639zzzzk_blinki_zzz_steuern … (5 Teile, zuletzt 639zzzzzzzl); `qrk_seen` → 639zzzzm; `qrk_what` → 639zzzzk_blinki_z_sprache, 639zzzzk_blinki_zzz_steuern … (5 Teile, zuletzt 639zzzzzzzl); `walktest_draw` → 639zzz, 639zzzzm
- trägt ein: `ROUTE_HOOKS` ← `_639zzp_routes`, `PAGE_FILTERS` ← `_pf_qrk`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzp`
- nutzt: 076_teach_punkte (teach_goto, wp_name); 110_netz_wlan (qr_matrix, qr_png); 250_klatschen_bluetooth_ton (sound_play, tts_say); 639zz_objekte_profile (prof_def, prof_set); 040_speichern_passwort (save_settings_flush); 070_hardware_servos_licht (light_set); 105_akku_sparen (batt_save_active); 120_eigenes_wlan_uhr_ort (gps_tag_jpg) · +16 Teile
- genutzt von: 12 Teilen
- Themen (CI): karte, programm, rechte
- Tests: `werkzeuge/qr_karten_test.py` · Selbsttest `qrk_selftest`

### `639zzq_offline_karten.py` · 1760 Zeilen
Offline-Karte Schweiz – Vektorkarte (PMTiles) + Ortssuche einmal laden (Admin, Release-Asset, Grösse + sha256, freier Platz), Kacheln lokal aus der Datei (Python liest nur die nötigen Bytes), MapLibre GL JS lokal; Karte beim Standort, bei den Aufnahmen, auf /karte und bei «Ort von der Karte» des Simulators.
- Einstieg (Kopf): kq_page() (/karte), kq_state() (/api/karte), kq_search() (/api/karte/suche), KqPMTiles, kq_download(), _639zzq_routes() (in ROUTE_HOOKS), _pf_639zzq() (in PAGE_FILTERS); Programmtext in der ZIP (KQ_PY, zd_exec); kq_role() ausserhalb (auch ohne ZIP)
- Entscheide (Kopf): Idee 12 «Offline-Karten Schweiz» (Besitzer 09.11.2026); Topo-Karte, Option c (15.11.2026); Vollbild der Karten (22.11.2026); Idee 32 «Karte im echten swisstopo-App-Look» – «Umsetzen», wählbar auf allen Karten (21.12.2026)
- Funktionen: `kq_role`, `kq_dir`, `kq_dl_dir`, `kq_tag`, `kq_url`, `kq_key`, `kq_pinned`, `kq_total`, `kq_need_disk`, `kq_have`, `kq_installed`, `kq_on`, `kq_styles`, `kq_topo_on`, `kq_close`, `kq_tileid`, `kq_pm`, `kq_norm`, `kq_db`, `kq_search`, `_kq_unzip`, `_kq_gunzip`, `kq_free`, `kq_space_ok`, `_kq_keep`, `kq_download`, `kq_cancel`, `kq_delete`, `ks_dir`, `ks_dl_dir`, `ks_url`, `ks_key`, `ks_pinned`, `ks_have`, `ks_installed`, `ks_on`, `ks_total`, `ks_need_disk`, `ks_space_ok`, `ks_close`, `ks_pm`, `ks_meta`, `ks_layers`, `ks_download`, `ks_cancel`, `ks_delete`, `kq_sim_ok`, `kq_maxzoom`, `kq_layers`, `kq_state`, `_639zzq_routes`, `kq_tx`, `kq_head`, `_pf_639zzq`, `kq_page`, `_help_kq`, `kq_selftest`
- Klassen: `KqPMTiles` (6 Methoden)
- Routen: `/karte`, `/karte/t/<tag>/<int:z>/<int:x>/<int:y>.mvt`, `/karte/t/<key>/<sch>/<int:z>/<int:x>/<int:y>.<ext>`, `/karte/s/<key>/<sch>/<int:z>/<int:x>/<int:y>.<ext>`, `/karte/sw/<path:fp>`, `/karte/fonts/<path:fp>`, `/karte/web/<path:fp>`, `/api/karte/suche`, `/api/karte (POST)`
- Einstellungen: `map_topo`, `map_swisstopo`
- wird überschrieben von: `kq_page` → 639zzx, 639zzzzo … (6 Teile, zuletzt 639zzzzzz)
- trägt ein: `ROUTE_HOOKS` ← `_639zzq_routes`, `PAGE_FILTERS` ← `_pf_639zzq`
- nutzt: 639zzd_bestimmen (bio_fetch, bio_free_need); 340_spiele_seiten (sim_live); 639zzb_piper_stimme (piper_check_file); 639zzzzzz_karte_ch_3d (kd_flat)
- genutzt von: 13 Teilen
- Themen (CI): karte, programm
- Tests: `werkzeuge/bergkarte_test.py`, `werkzeuge/karte_vollbild_test.py`, `werkzeuge/karten_test.py`, `werkzeuge/orte_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/swisstopo_karte_test.py`, `werkzeuge/touren_test.py`, `werkzeuge/trinkwasser_test.py`, `werkzeuge/wildcamp_test.py` · Selbsttest `kq_selftest`

### `639zzr_schach_fern.py` · 769 Zeilen
Schach zu zweit mit je einem Handy (Vermittlung auf dem Pi).
- Einstieg (Kopf): _639zzr_routes() (ROUTE_HOOKS: /schachfern/<op>, /spiele/schachfern/<op>), sf_partie(), sf_legal(), sf_ziehe(), sf_ende_regeln()
- Entscheide (Kopf): Schach mit zwei Handys, der Pi vermittelt nur und prüft jeden Zug selbst (Idee 14 des Besitzers)
- Funktionen: `_sf_sq`, `_sf_name`, `sf_fen_lesen`, `sf_fen`, `_sf_farbe`, `sf_angegriffen`, `_sf_koenig`, `sf_schach`, `_sf_pseudo`, `sf_ziehe`, `sf_legal`, `sf_uci`, `sf_schluessel`, `sf_material_fehlt`, `sf_partie`, `sf_ende_regeln`, `sf_perft`, `_sf_hash`, `_sf_datei`, `_sf_speichern`, `_sf_laden`, `_sf_neu_rechnen`, `_sf_bump`, `_sf_aufraeumen`, `_sf_grenze`, `_sf_ip_ok`, `_sf_sitz`, `_sf_status`, `sf_sicht`, `_sf_neues_spiel`, `_sf_platz_machen`, `_sf_zurueck`, `_sf_eigene_zuege`, `_sf_ausfuehren`, `sf_api`, `sf_vorsilbe`, `sf_qr_text`, `sf_ip`, `sf_spieleport`, `_sf_antwort`, `_639zzr_routes`, `sf_selftest`
- Routen: `/schachfern/<op> (POST)`, `/p/<key>/schachfern/<op> (POST)`, `/spiele/schachfern/<op> (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzr_routes`
- nutzt: 110_netz_wlan (qr_svg); 320_spielecke (party_on); 330_usb_geraete (lan_guest_ip)
- genutzt von: 2 Teilen
- Themen (CI): programm, spiele
- Tests: `werkzeuge/schach_fern_test.py` · Selbsttest `sf_selftest`

### `639zzra_gipfeltreffen_fern.py` · 272 Zeilen
«Gipfeltreffen» mit zwei Handys (Vermittlung auf dem Pi, Muster 639zzr «Schach zu zweit»).
- Einstieg (Kopf): _639zzra_routes() (ROUTE_HOOKS: /gipfelfern/<op>, /spiele/gipfelfern/<op>), gf_api(), gf_spieleport(), gf_adresse_ok()
- Entscheide (Kopf): Gipfeltreffen mit zwei Handys, der Pi vermittelt nur (Besitzer 22.12.2026); Texte vorerst nur Deutsch (im Spiel)
- Funktionen: `_gf_hash`, `_gf_ip_ok`, `_gf_platz`, `_gf_sitz`, `gf_adresse_ok`, `gf_api`, `gf_spieleport`, `_639zzra_routes`, `gf_selftest`
- Routen: `/gipfelfern/<op> (POST)`, `/p/<key>/gipfelfern/<op> (POST)`, `/spiele/gipfelfern/<op> (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzra_routes`
- nutzt: 639zzr_schach_fern (_sf_antwort, sf_ip); 110_netz_wlan (qr_svg); 320_spielecke (party_on); 330_usb_geraete (lan_guest_ip)
- Themen (CI): programm, spiele
- Tests: `werkzeuge/gipfeltreffen_fern_test.py` · Selbsttest `gf_selftest`

### `639zzrb_spurlos_fern.py` · 294 Zeilen
«Spurlos» mit bis zu 4 Handys und einem Monitor (Vermittlung auf dem Pi, Muster 639zzra «Gipfeltreffen»).
- Einstieg (Kopf): _639zzrb_routes() (ROUTE_HOOKS: /spurlosfern/<op>, /spiele/spurlosfern/<op>), sl_api(), sl_spieleport()
- Entscheide (Kopf): «Spurlos» in die Spielecke, der Pi vermittelt nur (Besitzer 28.12.2026); Texte vorerst nur Deutsch (im Spiel) Spielleiter «Funzel» auf dem Gerät, das führt (Besitzer 30.12.2026, Freigabe moveeye-5): alles im Spiel selbst (games/spurlos/), der Pi vermittelt wie bisher
- Funktionen: `_sl_hash`, `_sl_ip_ok`, `_sl_raum_frei`, `_sl_platz`, `_sl_wer`, `_sl_neues`, `sl_api`, `sl_spieleport`, `_639zzrb_routes`, `sl_selftest`
- Routen: `/spurlosfern/<op> (POST)`, `/p/<key>/spurlosfern/<op> (POST)`, `/spiele/spurlosfern/<op> (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzrb_routes`
- nutzt: 639zzr_schach_fern (_sf_antwort, sf_ip); 320_spielecke (party_on); 330_usb_geraete (lan_guest_ip)
- Themen (CI): programm, spiele
- Tests: `werkzeuge/spurlos_fern_test.py` · Selbsttest `sl_selftest`

### `639zzs_erststart.py` · 110 Zeilen
«Eins nach dem anderen» – eine gemeinsame Warteschlange im Browser für alles, was sich beim Öffnen einer Seite von selbst meldet (Einrichtung, «Neu in dieser Version», Rundgang, Banner «Platz einrichten», «Was war das?», Tipp des Tages).
- Einstieg (Kopf): ERSTSTART_JS (window.MWQ: eine Meldung aufs Mal), _pf_erststart() (PAGE_FILTERS)
- Entscheide (Kopf): Ruhigerer erster Start: immer nur eine Meldung aufs Mal (Besitzer 11.11.2026)
- Funktionen: `_pf_erststart`
- trägt ein: `PAGE_FILTERS` ← `_pf_erststart`
- Themen (CI): programm, web
- Tests: `werkzeuge/erststart_test.py`, `werkzeuge/sicherheit_karte_test.py`

### `639zzsa_neu_fenster_web.py` · 149 Zeilen
Fenster «Neu in dieser Version» im Browser – auf jeder Hauptseite (alle Seiten der Reiter und Unterreiter) und bei der Rückkehr in die offene App.
- Einstieg (Kopf): NEWS_JS (newsCheck, früher in WEB_PAGE 530), NEWS_CSS (auch .prt-wiz / .prt-card des Schutz-Assistenten 530), _pf_news() (PAGE_FILTERS)
- Entscheide (Kopf): «Das Fenster erscheint nach einem Update auf jeder Hauptseite, auch wenn du nur in die offene App zurückkehrst … «Gesehen» gilt weiter für alle Geräte zusammen.» (Besitzer 25.12.2026 01:49, Codewort); «Später» gilt, bis er die App neu öffnet, nicht mehr bei jedem Reiterwechsel wieder (Besitzer 25.12.2026 09:26, Codewort); «Hast du auf der Seite schon getippt oder gescrollt, bleibt das Fenster zu. Es kommt dann auf der nächsten Hauptseite, die du öffnest.» (Besitzer 25.12.2026 17:52, Codewort)
- Funktionen: `news_page_state`, `_pf_news`, `_news_page_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_news`
- nutzt: 137_neuigkeiten (_news_notes, _news_vt, news_last)
- Themen (CI): fenster, programm, web
- Tests: Selbsttest `_news_page_selftest`

### `639zzt_almanach_plus.py` · 1084 Zeilen
Überlebens-Almanach – Knoten-Zeichner, Standort für den Notruf, Wetter live, SOS-Lampe, «Heute Nacht».
- Einstieg (Kopf): _639zzt_routes() (ROUTE_HOOKS: /almanach/bilder, /almanach/plus, /almanach/live, /almanach/sos), alm_knot_svg(), alm_nacht(), alm_wetter(), alm_merge()
- Entscheide (Kopf): Almanach mit Bildern (Wunsch Besitzer); die SOS-Lampe darf jeder starten, auch Gäste des Almanachs (Besitzer); /almanach/bilder in der Sprache der Seite (?lang=, alm_bilder_tx in 639zzu_almanach_sprachen, 5.2.0)
- Funktionen: `_alm_cr`, `_alm_seg_x`, `alm_knot_geo`, `alm_knot_svg`, `_alm_prusik`, `_alm_zimmer`, `_alm_knot_events`, `alm_knot_locks`, `alm_knot_det`, `alm_knot_steps`, `alm_lv95`, `alm_ort`, `_alm_dms`, `_alm_tsd`, `_alm_jd`, `_alm_altaz`, `_alm_ecl`, `alm_sun_pos`, `alm_moon_pos`, `_alm_utc_off`, `alm_events`, `alm_moon_lit`, `_alm_hm`, `alm_nacht`, `alm_wetter`, `alm_sos_lamp`, `alm_sos_phase`, `alm_sos_state`, `_alm_sos_blocked`, `alm_sos_push`, `alm_sos_set`, `lights_tick`, `alm_sos_dark`, `alm_sos_quiet`, `_alm_foreground`, `_alm_lowlight`, `alm_sos_lamp_lit`, `_alm_tamper_feed`, `alm_addr_local`, `alm_fern`, `alm_who`, `alm_bilder`, `_639zzt_routes`, `alm_merge`, `alm_selftest`
- Routen: `/almanach/bilder`, `/almanach/plus`, `/almanach/live`, `/almanach/sos (POST)`
- überschreibt: `MotionWatch._lowlight_decide` (410); `MotionWatch.foreground` (410); `TamperGuard.feed` (060); `lights_tick` (163)
- wird überschrieben von: `MotionWatch._lowlight_decide` → 639zzz; `MotionWatch.foreground` → 639zzz; `TamperGuard.feed` → 639zzz; `lights_tick` → 639zzz, 639zzzzzg, 639zzzzzzzzl
- trägt ein: `ROUTE_HOOKS` ← `_639zzt_routes`
- nutzt: 285_simwerte (here_latlon, sim_now, sim_place); 060_sicherung_schutz_klima (TamperGuard, moon_phase); 070_hardware_servos_licht (is_dark, lights_tick); 120_eigenes_wlan_uhr_ort (gps_now, gps_state); 639zzu_almanach_sprachen (alm_bilder_tx, alm_lang); 030_zonen_anwesenheit_zeitplaene (sun_times); 040_speichern_passwort (trust_find); 090_system_fern_sichtungen (is_remote_ip) · +1 Teile
- genutzt von: 4 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`, `werkzeuge/nachtsicht_test.py` · Selbsttest `alm_selftest`

### `639zzu_almanach_bilder.py` · 256 Zeilen
Überlebens-Almanach – Zeichnungen (SVG), neue Artikel und Kapitel.
- Einstieg (Kopf): ALM_PICS, ALM_FIG, ALM_QUELLEN, ALM_NEU (nur Daten; Logik in 639zzt)
- nutzt: 639zzt_almanach_plus (alm_merge)
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `639zzu_almanach_sprachen.py` · 119 Zeilen
Überlebens-Almanach in fr / it / rm / en – Sprache der Seite, übersetzte Kapitel, Artikel, Bilder und Texte, Rückfall Deutsch.
- Einstieg (Kopf): alm_lang() (Sprache einer Anfrage), alm_daten() (Kapitel -> Artikel in einer Sprache), alm_seite() (/almanach, Route in 550), alm_bilder_tx() (/almanach/bilder, 639zzt), alm_tx() (Tabellen ALM_TX_FR / _IT / _RM / _EN der Teile 639zzu_almanach_tx_*)
- Entscheide (Kopf): ganzer Almanach in fr / it / rm / en, Übersetzungen in der Zusatzdatei, Sprache von MoveEye auch für Gäste, Rückfall Deutsch, Rumantsch mit Hinweis «Übersetzung ohne Prüfung – im Notfall gilt die deutsche Fassung» (Besitzer 18.12.2026 18:16)
- Funktionen: `alm_tx`, `alm_lang`, `alm_daten`, `alm_w`, `alm_seite`, `alm_bilder_tx`, `alm_tip`, `alm_sprachen_selftest`
- nutzt: 074_servo_diagnose (_h); 630_almanach (almanac_tip); 639zzzzzzzzzzzzzva_web_unterseiten_bausteine (ui_look); 639zzzzzzzzzzzzzvb_stil_kacheln_unterseiten (ku_look)
- genutzt von: 4 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py` · Selbsttest `alm_sprachen_selftest`

### `639zzu_almanach_tx_en.py` · 806 Zeilen
Überlebens-Almanach – Übersetzung Englisch (Kapitel, Artikel, Bilder, Texte der Seite).
- Einstieg (Kopf): ALM_TX_EN (nur Daten; Logik in 639zzu_almanach_sprachen)
- Entscheide (Kopf): ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `639zzu_almanach_tx_fr.py` · 806 Zeilen
Überlebens-Almanach – Übersetzung Französisch (Kapitel, Artikel, Bilder, Texte der Seite).
- Einstieg (Kopf): ALM_TX_FR (nur Daten; Logik in 639zzu_almanach_sprachen)
- Entscheide (Kopf): ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `639zzu_almanach_tx_it.py` · 806 Zeilen
Überlebens-Almanach – Übersetzung Italienisch (Kapitel, Artikel, Bilder, Texte der Seite).
- Einstieg (Kopf): ALM_TX_IT (nur Daten; Logik in 639zzu_almanach_sprachen)
- Entscheide (Kopf): ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `639zzu_almanach_tx_rm.py` · 806 Zeilen
Überlebens-Almanach – Übersetzung Rätoromanisch (Rumantsch Grischun, ohne Prüfung) (Kapitel, Artikel, Bilder, Texte der Seite).
- Einstieg (Kopf): ALM_TX_RM (nur Daten; Logik in 639zzu_almanach_sprachen)
- Entscheide (Kopf): ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/almanach_test.py`

### `639zzv_fotaq_iostest.py` · 411 Zeilen
«Queen – iPhone-Test»: Test-Varianten der Engine von «Flight of the Amazon Queen» für iPhone / iPad (Spieldaten in Stücken, kleine Funktionen), als eigener Eintrag nur für den Admin neben dem Spiel – ersetzt nichts.
- Einstieg (Kopf): fqt_dir(), fqt_pinned(), fqt_installed()
- Entscheide (Kopf): «Test B» wird das Spiel (fotaq-2, Teil 639zzg, Besitzer 14.11.2026)
- Funktionen: `fqt_dir`, `fqt_pinned`, `fqt_installed`, `fqt_download`, `fqt_delete`, `fqt_reports_file`, `fqt_report_clean`, `fqt_reports`, `fqt_report_add`, `_fqt_admin`, `fqt_spieleport`, `fqt_state`, `fotaq_action`, `fotaq_state`, `games_file`, `fqt_selftest`
- überschreibt: `fotaq_action` (639zzn); `fotaq_state` (639zzn); `games_file` (639zzn)
- nutzt: 639zzg_fotaq (_fotaq_unzip, fotaq_action, fotaq_installed, fotaq_start_html …); 340_spiele_seiten (games_file, games_list); 639zzd_bestimmen (bio_fetch, bio_free_need)
- Themen (CI): programm, spiele
- Tests: Selbsttest `fqt_selftest`

### `639zzw_packlisten.py` · 3191 Zeilen
«📋 Packlisten» (Symbol 📋 ab 20.12.2026, vorher 🎒) im Datentausch (/tausch/packlisten) – Listen mit Gewicht, Anzahl, Kategorie, Foto, «gepackt» und «fehlt noch / kaufen», Import aus Text / CSV / Excel / Notizen mit Vorschau, gemeinsam packen
- Einstieg (Kopf): _639zzw_routes() (ROUTE_HOOKS: /tausch/packlisten, /api/tausch/pack (POST), /api/tausch/pack/import (POST) …), pl_load(), pl_export_csv(), PLError
- Entscheide (Kopf): Packlisten im Digitalen Rucksack, nicht im Almanach; Import immer mit Vorschau; Rechte wie der Rucksack, kein neues Recht (Besitzer 11.11.2026); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026)
- Funktionen: `pl_text`, `pl_num`, `_pl_grams`, `pl_weight`, `pl_fmt_g`, `pl_cat_key`, `pl_cat_clean`, `pl_cat_guess`, `pl_cat_head`, `pl_cat_icon`, `pl_kind_auto`, `_pl_tidy`, `_pl_fence`, `_pl_end_number`, `pl_parse_line`, `pl_parse_text`, `pl_decode`, `pl_html_text`, `pl_sniff`, `pl_csv_rows`, `_pl_xml`, `pl_xlsx_rows`, `_pl_head_norm`, `_pl_head_field`, `pl_table_guess`, `_pl_unquote`, `pl_table_items`, `pl_import_preview`, `_pl_write`, `_pl_item_ok`, `_pl_list_ok`, `pl_load`, `_pl_save`, `_pl_photo_paths`, `_pl_photo_rm`, `pl_can_see`, `pl_can_edit`, `pl_can_del`, `pl_can_export`, `pl_totals`, `_pl_pub_item`, `_pl_pub_head`, `pl_overview`, `_pl_tl`, `pl_get`, `_pl_ready`, `_pl_bump`, `_pl_new_item`, `pl_dups`, `pl_action`, `_pl_import_into`, `pl_preview_out`, `tausch_up_start`, `tausch_up_finish`, `pl_photo_finish`, `pl_csv_cell`, `_pl_sorted`, `pl_cat_name`, `pl_export_csv`, `pl_export_json`, `pl_export_zip`, `pl_file_name`, `pl_icon_svg`, `_pl_rows_html`, `_pl_sum_html`, `pl_print_html`, `pl_guest_html`, `_639zzw_routes`, `_pl_upload_js`, `pl_page_html`, `tausch_guest_html`, `_help_pl`, `_pl_test_xlsx`, `pl_selftest`
- Klassen: `PLError` (0 Methoden)
- Routen: `/tausch/packlisten`, `/api/tausch/pack (POST)`, `/api/tausch/pack/import (POST)`, `/tausch/pack/b/<lid>/<iid>.jpg`, `/tausch/pack/x/<lid>.<ext>`, `/tausch/pack/druck/<lid>`, `/g/<token>/tausch/pack`, `/g/<token>/tausch/pack/b/<lid>/<iid>.jpg`
- überschreibt: `tausch_guest_html` (639zzd); `tausch_up_finish` (639zzc); `tausch_up_start` (639zzc)
- wird überschrieben von: `tausch_guest_html` → 639zzx, 639zzzzzzzzzzzzzmc
- trägt ein: `ROUTE_HOOKS` ← `_639zzw_routes`
- nutzt: 639zzc_datentausch (_tz_int, _tz_jpg_write, _tz_load, _tz_send …); 578_sicher (sx_err, sx_req_lang); 639zzf_bildkopf (img_decode_checked, img_head); 074_servo_diagnose (_h)
- genutzt von: 1 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/packlisten_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/unterwegs_reihenfolge_test.py` · Selbsttest `pl_selftest`

### `639zzx_karten_touren.py` · 1581 Zeilen
«🥾 Touren» auf der Offline-Karte (/karte) – Kachel «🗺 Karte» unter «Mehr», Routen zeichnen (Punkte antippen, verschieben, löschen, rückgängig), Distanz, Auf- / Abstieg, Höhenprofil und Wanderzeit (Formel von swisstopo / SchweizMobil), Import von KML und GPX (swisstopo-App), Export GPX / KML, Höhendaten Schweiz als eigenes Paket (Release-Asset, Grösse + sha256), Gäste nur ansehen.
- Einstieg (Kopf): _639zzx_routes() (ROUTE_HOOKS: /api/touren (POST), /api/touren/profil (POST), /api/touren/import (POST) …), kt_dist(), kt_load(), kt_hike_minutes(), KTError, KhFile
- Entscheide (Kopf): Touren auf der Offline-Karte /karte: zeichnen, Höhenprofil, Wanderzeit, GPX / KML (Besitzer 12.11.2026); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026)
- Funktionen: `kt_hike_minutes`, `kt_round5`, `kt_dist`, `_kt_smooth`, `_kt_updown`, `kt_stats`, `_kt_name`, `_kt_num`, `_kt_coords`, `_kt_time`, `_kt_offsets`, `kt_parse`, `kt_dir`, `kt_load`, `kt_clean`, `kt_write`, `kt_can_see`, `kt_can_del`, `kt_tour_stats`, `_kt_thin`, `kt_row`, `kt_full`, `kt_action`, `kt_import`, `_kt_x`, `kt_gpx`, `kt_kml`, `kt_export_pts`, `kt_file_name`, `kh_path`, `kh_pinned`, `kh_installed`, `kh_lv95`, `kh_file`, `kh_close`, `kh_height`, `kh_line`, `kh_space_ok`, `kh_download`, `kh_delete`, `kh_state`, `_639zzx_routes`, `kt_fmt_min`, `kt_numbers`, `_kt_svg_sketch`, `_kt_svg_profile`, `kt_guest_html`, `tausch_guest_html`, `kt_tx`, `kq_page`, `_help_kt`, `kt_selftest`
- Klassen: `KTError` (0 Methoden), `KhFile` (5 Methoden)
- Routen: `/api/touren (POST)`, `/api/touren/profil (POST)`, `/api/touren/import (POST)`, `/touren/x/<tid>.<ext>`, `/g/<token>/touren`
- überschreibt: `kq_page` (639zzq); `tausch_guest_html` (639zzw)
- wird überschrieben von: `kh_line` → 639zzzzzt; `kq_page` → 639zzzzo, 639zzzzzt … (5 Teile, zuletzt 639zzzzzz); `kt_row` → 639zzzzzt; `tausch_guest_html` → 639zzzzzzzzzzzzzmc
- trägt ein: `ROUTE_HOOKS` ← `_639zzx_routes`
- nutzt: 639zzc_datentausch (tausch_guest_html, tausch_guest_ok, tausch_rate, tausch_who); 578_sicher (sx_err, sx_req_lang); 639zzd_bestimmen (bio_fetch, bio_free_need); 639zzq_offline_karten (kq_free, kq_page); 074_servo_diagnose (_h); 639zzzzzzi_karte_flug (kf_tour)
- genutzt von: 6 Teilen
- Themen (CI): karte, programm
- Tests: `werkzeuge/bergkarte_test.py`, `werkzeuge/karte_flug_test.py`, `werkzeuge/karten_test.py`, `werkzeuge/orte_test.py`, `werkzeuge/touren_test.py` · Selbsttest `kt_selftest`

### `639zzy_digitaler_rucksack.py` · 131 Zeilen
«Digitaler Rucksack» – neuer Name des Bereichs «Datentausch» (nur die Anzeige), Prüfung im Selbsttest.
- Einstieg (Kopf): rucksack_alt_in(), rucksack_alt_source()
- Entscheide (Kopf): «Datentausch» heisst «Digitaler Rucksack» – nur was man liest; Adressen, Schlüssel und Rechte bleiben (Besitzer 12.11.2026); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026)
- Funktionen: `rucksack_alt_in`, `rucksack_alt_source`, `rucksack_selftest`
- nutzt: 012_zusatzdaten (zd_source); 395_code_pflege (i18n_used_keys); 510_web_kopf_alarm (i18n_loader)
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/mehrstil_test.py`, `werkzeuge/rucksack_test.py`, `werkzeuge/unterwegs_reihenfolge_test.py` · Selbsttest `rucksack_selftest`

### `639zzz_morse.py` · 2343 Zeilen
«Morse-Modus» – einen Text als Morsezeichen senden (Licht, Relais, IR, Status-LED, Lautsprecher) und ein blinkendes Licht im Kamerabild lesen.
- Einstieg (Kopf): _639zzz_routes() (ROUTE_HOOKS: /api/morse (POST), /morse), _pf_morse() (PAGE_FILTERS), morse_on(), morse_outputs(), morse_plan(), MorseKey, MorseRx
- Entscheide (Kopf): Morse-Modus ab Werk aus, pausiert den Schutz für eine gewählte Zeit, nichts in den Einstellungen (Besitzer 12.11.2026)
- Funktionen: `morse_upper`, `morse_encode`, `morse_unit`, `morse_timeline`, `morse_edges`, `morse_on_at`, `_morse_split`, `morse_decode`, `morse_valid`, `morse_on`, `morse_end`, `morse_start`, `protect_level_cfg`, `is_armed`, `protect_label`, `protect_status`, `web_disarms`, `kopf_claims`, `_morse_foreground`, `_morse_lowlight`, `_morse_eco`, `_morse_tamper_feed`, `_morse_lens_feed`, `_morse_ai_detect`, `fog_twi_frame`, `_morse_audio_chunk`, `batt_save_pace`, `morse_out_wpm`, `morse_outputs`, `morse_plan`, `morse_plan_page`, `morse_tx_start`, `morse_tx_stop`, `morse_tx_key`, `lights_tick`, `_morse_hw_lights_wrap`, `led_frame`, `morse_beep_chunks`, `morse_beep_play`, `morse_clean`, `morse_is_test`, `morse_rx_text`, `_morse_rx_out`, `_morse_label`, `_morse_paste`, `morse_draw`, `walktest_draw`, `morse_state`, `morse_sound_state`, `morse_prefs`, `morse_may`, `morse_do`, `_639zzz_routes`, `_morse_tk_win`, `_morse_tk_more_bar`, `_pf_morse`, `_help_morse`, `morse_selftest`
- Klassen: `MorseKey` (7 Methoden), `MorseRx` (9 Methoden), `MorseAudio` (9 Methoden)
- Routen: `/api/morse (POST)`, `/morse`
- Einstellungen: `morse_minutes`, `morse_wpm`, `morse_fw`, `morse_outs`, `morse_ssr`, `morse_rx`, `morse_rx_live`, `morse_rx_hist`, `morse_rx_push`, `morse_rx_say`, `morse_rx_sound`
- überschreibt: `AIDetector.detect` (639zz); `App._tk_more_bar` (639zze); `AudioMonitor._chunk` (250); `Hardware._lights` (639zi); `LensCheck.feed` (060); `MotionWatch._eco` (410); `MotionWatch._lowlight_decide` (639zzt); `MotionWatch.foreground` (639zzt); `TamperGuard.feed` (639zzt); `batt_save_pace` (105); `fog_twi_frame` (411); `is_armed` (130); `kopf_claims` (162); `led_frame` (163a); `lights_tick` (639zzt); `protect_label` (135); `protect_status` (135); `walktest_draw` (639zzp); `web_disarms` (135)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzd, 639zzzzk_blinki_web … (9 Teile, zuletzt 639zzzzzzx); `AudioMonitor._chunk` → 639zzzf; `Hardware._lights` → 639zzzzzzzl; `is_armed` → 639zzzt; `kopf_claims` → 639zzzzm, 639zzzzzg; `lights_tick` → 639zzzzzg, 639zzzzzzzzl; `morse_beep_chunks` → 639zzzf, 639zzzi_mehrton; `morse_do` → 639zzzf, 639zzzi_mehrton; `morse_end` → 639zzzf; `morse_plan` → 639zzzf, 639zzzi_mehrton; `morse_state` → 639zzzf, 639zzzi_mehrton; `protect_label` → 639zzzt; `walktest_draw` → 639zzzzm; `web_disarms` → 639zzzt
- ergänzt: `App._morse_win`
- trägt ein: `ROUTE_HOOKS` ← `_639zzz_routes`, `PAGE_FILTERS` ← `_pf_morse`
- nutzt: 135_schutz (protect_cancel_escalation, protect_label, protect_level, protect_pin_check …); 250_klatschen_bluetooth_ton (AudioMonitor, out_cmd, out_selected, sound_stop …); 060_sicherung_schutz_klima (LensCheck, TamperGuard); 163a_status_led (_led_int, led_frame); 390_protokoll_bedienermodus (_pin_hash, toolmode_on); 639zzp_qr_karten (_qrk_label_img, qrk_admin_ok); 070_hardware_servos_licht (lights_tick); 080_waermebild_modul (Hardware) · +12 Teile
- genutzt von: 6 Teilen
- Themen (CI): funk, programm
- Tests: `werkzeuge/funk_test.py`, `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/morse_fenster_test.py`, `werkzeuge/morse_test.py`, `werkzeuge/nachtsicht_test.py` · Selbsttest `morse_selftest`

### `639zzzb_klar.py` · 277 Zeilen
Design «Klar», Etappe 1 (Besitzer 13.11.2026) – Texte der Etappe in fünf Sprachen, «Mehr» in Gruppen (Unterwegs · Spielen · Fragen & Assistenten · Hilfe & Drucken · Werkzeuge & Gerät), Statuszeile im Live-Bild übersetzt.
- Einstieg (Kopf): _HX_KLAR, more_grouped(), MORE_GROUPS, hud_tr(); «Unterwegs»-Reihenfolge: UNTERWEGS_ORDER, unterwegs_order(), more_travel_sorted() (CFG more_travel_order)
- Entscheide (Kopf): Design «Klar», Etappe 1 (Besitzer 13.11.2026); Menü-Umbau Web: Gruppe «Fragen & Assistenten» in «Mehr» (Besitzer 06.12.2026); «Unterwegs» ab Werk 1 Rucksack, 2 Karte, 3 Wetter, 4 Claude, 5 Radio, 6 Bauen, 7 Almanach, 8 Morse, 9 Tour-Video, vom Administrator verschiebbar (Besitzer 20.12.2026)
- Funktionen: `more_item_key`, `unterwegs_order`, `more_travel_sorted`, `more_unplaced`, `more_all_items`, `more_grouped`, `hud_tr`, `klar_selftest`
- Einstellungen: `more_travel_order`
- genutzt von: 5 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/menue_gruppen_test.py`, `werkzeuge/unterwegs_reihenfolge_test.py` · Selbsttest `klar_selftest`

### `639zzzc_klar_kopf.py` · 152 Zeilen
Design «Klar», Etappe 2 – der Kopf (Besitzer 2026-11): Reiter mit einem Linien-Symbol über dem Wort (Handy) bzw. daneben (PC), der aktive Reiter hell hinterlegt; die vier Kopf-Knöpfe als ruhige Linien-Symbole; ein Symbolsatz (SVG, Daten-ZIP) für Web und Fenster.
- Einstieg (Kopf): MWI, MWI_SPRITE_HTML, _pf_639zzzc() (PAGE_FILTERS), tk_icon()
- Entscheide (Kopf): Kopf wie im Entwurf A, das Logo bleibt gross (Besitzer)
- Funktionen: `nav_html`, `_pf_639zzzc`, `tk_icon_png`, `tk_icon`, `klar_kopf_selftest`
- überschreibt: `nav_html` (639zzo)
- wird überschrieben von: `nav_html` → 639zzzi_favoriten
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzc`
- nutzt: 470_web_simulatorseite (nav_html)
- genutzt von: 1 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/kommentar_schluckt_test.py` · Selbsttest `klar_kopf_selftest`

### `639zzzd_daten_symbole_tk.py` · 49 Zeilen
Daten – die Linien-Symbole des Kopfs für das Pi-Fenster (Alpha-Masken 20 × 20, erzeugt mit werkzeuge/symbole_tk.py aus MWI in 639zzzc).
- Einstieg (Kopf): MWI_TK (aus MWI in 639zzzc), KA_TK (aus KA_IC_JS in 639zzzzzzzzzzzzzv) - beide erzeugt mit werkzeuge/symbole_tk.py
- Themen (CI): fenster, programm, web

### `639zzze_animation.py` · 407 Zeilen
Animationen (Besitzer 2026-11, leicht, nur CSS / wenige Zeilen) und der CPU-Chip im Live-Bild.
- Einstieg (Kopf): _pf_639zzze() (PAGE_FILTERS; ANIM_CSS: Einblenden «header:has(>nav.nav)~main», Seiten-Tempo 18.12.2026), anim_motion(), anim_flash(), anim_box()
- Entscheide (Kopf): Animationen leicht und billig für Chromium auf dem Pi, aus bei «Bewegung reduzieren», ruhig im Rotlicht (Besitzer)
- Funktionen: `anim_tx`, `_pf_639zzze`, `anim_on`, `anim_motion`, `anim_flash`, `anim_box`, `anim_selftest`, `_anim_chips_mount`, `_anim_cpu_chip_start`, `anim_cpu_text`, `anim_batt_text`, `_anim_cpu_chip_tick`
- ergänzt: `App._anim_cpu_chip_start`, `App._anim_cpu_chip_tick`, `App._anim_chips_mount`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzze`
- nutzt: 570_fenster (Tip)
- genutzt von: 1 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/animation_test.py`, `werkzeuge/seiten_tempo_test.py` · Selbsttest `anim_selftest`

### `639zzzf_funk.py` · 2062 Zeilen
«Eigenes Protokoll (2 Töne)» des Besitzers im Morse-Modus (senden über den Lautsprecher, lesen über das Mikrofon, Schlüssel nur für den Administrator) und die Seite «📡 Handy-Funkgerät» (/morse/funk, dieselbe Seite als PWA in funk/).
- Einstieg (Kopf): _639zzzf_routes() (ROUTE_HOOKS: /morse/funk, /morse/funk.html, /morse/audio.wav …), funk_on(), funk_v2_keys(), funk_wav_bytes(), FunkRx; Programmtext in der ZIP (FUNK_PY, zd_exec); Haken AudioMonitor._chunk = _funk_audio_chunk (AUDIO_TONE_READERS, Hauptdatei)
- Entscheide (Kopf): Protokoll Bit für Bit wie die Seite «Morse-Funk» des Besitzers (14.11.2026); nur noch Schlüssel V2 (Besitzer 14.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `_funk_audio_chunk`, `funk_page`, `funk_norm`, `funk_prep`, `funk_v2_keys`, `funk_v2_stream`, `funk_v2_tag`, `funk_v2_nonce`, `funk_v2_seal`, `funk_v2_open`, `funk_v2_codes`, `funk_tx_codes`, `funk_rx_open`, `funk_timeline`, `funk_key`, `funk_cfg`, `funk_on`, `morse_plan`, `morse_beep_chunks`, `funk_rx_message`, `_funk_chunk_feed`, `morse_end`, `morse_state`, `morse_do`, `funk_wav_bytes`, `funk_audio_pcm`, `funk_file_msg`, `funk_audio_read`, `_639zzzf_routes`, `funk_help_add`, `funk_selftest`
- Klassen: `FunkRx` (14 Methoden)
- Routen: `/morse/funk`, `/morse/funk.html`, `/morse/audio.wav`, `/api/morse/audio (POST)`
- Einstellungen: `morse_fmt`, `morse_fa`, `morse_fb`, `morse_key`
- überschreibt: `AudioMonitor._chunk` (639zzz); `morse_beep_chunks` (639zzz); `morse_do` (639zzz); `morse_end` (639zzz); `morse_plan` (639zzz); `morse_state` (639zzz)
- wird überschrieben von: `funk_audio_read` → 639zzzi_mehrton; `funk_wav_bytes` → 639zzzi_mehrton; `morse_beep_chunks` → 639zzzi_mehrton; `morse_do` → 639zzzi_mehrton; `morse_plan` → 639zzzi_mehrton; `morse_state` → 639zzzi_mehrton
- trägt ein: `ROUTE_HOOKS` ← `_639zzzf_routes`
- nutzt: 639zzz_morse (MorseAudio, _morse_audio_chunk, morse_beep_chunks, morse_clean …); 250_klatschen_bluetooth_ton (AudioMonitor); 639zzzi_mehrton (mfsk_clean); 639zzzzzzzzzzzzzvb_stil_kacheln_unterseiten (ku_look)
- genutzt von: 4 Teilen
- Themen (CI): funk, programm
- Tests: `werkzeuge/funk_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/stego_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `funk_selftest`

### `639zzzg_mehr_stil.py` · 3510 Zeilen
«Mehr-Stil» auf allen Seiten (Besitzer 2026-11) – Gruppen-Titel ausserhalb der Karten, Zeilen mit Symbol, Titel, einer kurzen Zeile darunter, dem Zustand und ›; ein Tipp öffnet die eigene Unterseite mit «‹ Zurück». Dazu «Schutz klar» (oben Aus / Wachsam / Voll mit einer Statuszeile, Modus-Kacheln).
- Einstieg (Kopf): _pf_639zzzg() (PAGE_FILTERS), ms_tx() (5.1.1: meldet MWBAU «ms», baut gleich nach «seite», 639zzzzzzzzzzz; Seiten-Tempo 18.12.2026: paint() liest erst alle Zeilen, schreibt dann); Fenster: App._ms_fill (4.97.1: jede Gruppe eine Karte mit Symbol MS_TK_GIC, Titel, grauer Zeile)
- Entscheide (Kopf): Nichts entfernen, Karten als Zeilen mit Unterseite #ms-page; Gehtest unter Einstellungen › Erkennung, nicht mehr auf Live (Besitzer 30.11.2026); alle Untermenüs wie Radio (Besitzer 09.12.2026); Gruppen als Karten wie die Web-Seite (Besitzer 15.12.2026, Skizze, 4.97.1; im Fenster ohne Einklappen) Gruppen-Umbau (Besitzer 21.12.2026, Codewort 18:38): neue Gruppe «⏺ Aufnahme» nach Kamera & Kopf; QR-/Markier-Karten zu «Bedienung & Anzeigen» (früher «Anzeigen & Tasten»); Mover zu Zusatzgeräte; Pi-System, Warnungen, Ort & Uhr zu System & Updates; «Darstellung» Schutz › «Schutz-Werkzeuge» ohne die Verweise Gehtest, Platz einrichten, Uhrzeit/Standort/Temperatur, Selbstdiagnose (Besitzer 21.12.2026) 5.18.0: im Stil «Apple» (tk_apple) die Zeilen des Fensters in Blöcken wie ST_BREAKS, Symbole auf grauem Quadrat, grosser Seitentitel (639zzzzzzzzzzzzzy) Menüs, Variante A (Besitzer 29.12.2026, Freigabe moveeye-1, nur Webseite): Fach «Ausgeschaltet» zuunterst in jeder Gruppe von Einstellungen und Schutz; aus = im Fenster nur Hauptschalter und ein Satz (.ms-kurz, HS); ein Zustand für Zeile, Fenster und Karte (MS_ZUSTAND, auch 530 mainPaint): grün = läuft wirklich, gelb = an, aber etwas fehlt, grau = aus; Wärmebild, Regen/Wind/Schwachlicht, Status-/Lade-LED je eine Zeile (MERGE). MS_PAGES bleibt unverändert (Pi-Fenster, Simulator); ms_zst() liefert /api/state, was die Zeilen sonst nicht wissen MoveEye aufräumen (Besitzer 30.12.2026, Freigabe moveeye-4): das Pi-Fenster wie die Webseite – Fach (_ms_fach, _ms_auf), kurz wenn aus (_ms_tk_kurz, MS_TK_HS), ein Zustand (MS_TK_Z, gleiche Regeln wie ST), zusammengelegte Zeilen (MS_TK_MERGE). Wer ST, HS, SK2 oder MERGE im Web ändert, ändert die MS_TK_-Tabelle mit: der Test vergleicht beide mit tausenden Werten Menüs als Seiten (Besitzer 30.12.2026, Freigabe moveeye-9, Teil A, nur Webseite): Gruppen, «Mehr …», «Ausgeschaltet» und Klappen im Thema sind Seiten (639zzzzzzzzzzzzzzyb, window.MWSG); kurze Namen MS_KURZ, der lange (x.voll) bleibt in der Suche Stil «Kacheln» (Besitzer 25.12.2026): die Themen des Fensters als runde Felder in Spalten (_ka_ms_gruppe in 639zzzzzzzzzzzzzy)
- Funktionen: `ms_hk_ok`, `ms_zst`, `ms_tx`, `_sk_tv_de`, `_pf_639zzzg`, `ms_selftest`, `_mz_on`, `_mz_miss`, `_mz_need`, `_mz_auto`, `_mz_fact`, `_mz_d`, `_mz_spk`, `_mz_mic`, `_mz_head`, `_mz_cam`, `_mz_num`, `_mz_servo`, `_mz_lights`, `_mz_batt`, `_mz_updates`, `_mz_push`, `_mz_deter`, `_mz_relay`, `_mz_sensors`, `_mz_gps`, `_mz_wifi`, `_mz_z`, `ms_tk_s`, `ms_tk_title`, `ms_tk_z`, `ms_tk_reihe`, `_ms_teile`, `_ms_zeig`, `_ms_stand`, `_ms_tk_kurz`, `_ms_tk_rows`, `_ms_hin`, `_ms_fach`, `_ms_auf`, `_ms_fill`, `_ms_fachkopf`, `_ms_paint`, `_ms_themen_tick`, `_ms_tick`, `_ms_go`, `_ms_tk_search`, `_ms_tk_tab`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzg`
- nutzt: 570_fenster (tk_apple, tk_icons, tk_kacheln); 040_speichern_passwort (web_pw_active); 090_system_fern_sichtungen (guest_info); 130_scharf_profile_modi (simple_hidden); 250_klatschen_bluetooth_ton (soundev_state); 440_zusatzkameras (cams_status); 639zzzo_apple_home (hk_active); 639zzzzzzzzzzzzzy_fenster_nachzug (_ka_ms_gruppe)
- genutzt von: 3 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/direktlink_langsam_test.py`, `werkzeuge/einst_karten_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/favoriten_test.py`, `werkzeuge/fenster_test.py`, `werkzeuge/flipper_test.py`, `werkzeuge/glut_test.py`, `werkzeuge/kacheln_fenster_test.py`, `werkzeuge/kamera_drehen_test.py`, `werkzeuge/karten_test.py`, `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/leiste_test.py` … (+17) · Selbsttest `ms_selftest`

### `639zzzh_homepage.py` · 1974 Zeilen
«🌐 Homepage» (Einstellungen › System & Updates › Entwickler, nur der Admin, ab 19.12.2026 – vorher Mehr → Homepage): die öffentlichen Seiten des Besitzers auf seinen Webspace hochladen – Startseite, Handy-Funkgerät (Funk/), Simulator im Browser (Sim/, Release-Asset sim-web.zip, signiert) und die Test-Seite; nur Geändertes, im Hintergrund, nie während eines Alarms; danach jede öffentliche Adresse…
- Einstieg (Kopf): _639zzzh_homepage_routes() (ROUTE_HOOKS: /api/homepage (POST), /homepage), hp_quiet(), hp_action(), hp_index_html(), HpErr
- Entscheide (Kopf): MoveEye lädt die öffentlichen Seiten selbst auf den Webspace (Besitzer 14.11.2026); Startseite noch nicht, Simulator und Funk ja (15.11.2026); Roboter-Labor als eigene Seite (Besitzer 28.11.2026); Spiele auf der Homepage selbst, kein Link zum Raspberry Pi (Besitzer 22.12.2026)
- Funktionen: `hp_quiet`, `_hp_file`, `hp_state`, `hp_save`, `_hp_clean`, `hp_base_ok`, `hp_public_ok`, `hp_public_url`, `_hp_conn`, `_hp_api`, `_hp_status`, `_hp_norm`, `hp_list`, `hp_funk_files`, `_hp_item`, `hp_info_ver`, `hp_info_own`, `hp_info_page`, `hp_part_on`, `hp_start_on`, `hp_part`, `hp_any_on`, `hp_fixed_items`, `hp_sim_check`, `hp_sim_items`, `hp_roboter_web`, `hp_robo_items`, `hp_grossvater_web`, `hp_gv_items`, `_hp_pkg_items`, `hp_spiele_tile`, `_hp_spiele_zip`, `hp_spiele_items`, `hp_content_id`, `_hp_wait_quiet`, `_hp_upload_once`, `_hp_put`, `_hp_ours`, `hp_publish`, `_hp_publish`, `_hp_job`, `hp_start`, `hp_auto_tick`, `_hp_worker`, `_hp_src_ok`, `hp_csp`, `hp_probe`, `hp_check`, `hp_status`, `hp_action`, `_639zzzh_homepage_routes`, `hp_view_html`, `_hp_web_vkey`, `hp_gv_kapitel`, `hp_roboter`, `hp_tiles_tx`, `hp_links_html`, `hp_index_html`, `_help_hp`, `homepage_selftest`
- Klassen: `HpErr` (1 Methoden)
- Routen: `/api/homepage (POST)`, `/homepage`
- wird überschrieben von: `_hp_ours` → 639zzzzf; `hp_action` → 639zzzzf; `hp_fixed_items` → 639zzzzf; `hp_part` → 639zzzzf; `hp_status` → 639zzzzf
- trägt ein: `ROUTE_HOOKS` ← `_639zzzh_homepage_routes`
- nutzt: 300_werkzeuge_simulator3d (sim3d_fetch, sim3d_path, sim3d_ready, sim_manifest_load …); 639zzzze_produktbilder (pbild_apply, pbild_dir, pbild_meta); 574_anmelden_verschluesselt (seclogin_plain, seclogin_url); 620_daten_produktseite (info_html, info_ver); 074_servo_diagnose (_h); 390_protokoll_bedienermodus (_upd_request); 639zzp_qr_karten (qrk_admin_ok); 639zzzf_funk (funk_page)
- genutzt von: 8 Teilen
- Themen (CI): homepage, programm
- Tests: `werkzeuge/homepage_test.py`, `werkzeuge/host_demo_test.py`, `werkzeuge/hp_nur_text_test.py`, `werkzeuge/mikrofon_info_test.py`, `werkzeuge/roboter_web_browser_test.py` · Selbsttest `homepage_selftest`, `mic_info_selftest` (639zzzh_mikrofon_info)

### `639zzzh_mikrofon_info.py` · 112 Zeilen
kein Mikrofon eingesteckt = ein grauer Hinweis, kein rotes Problem (Besitzer 2026-11) – ausser eine Funktion, die das Mikrofon braucht, ist an.
- Einstieg (Kopf): health_check() (Hülle: Mikrofon fehlt), mic_needed_by(), mic_missing(), mic_health_fix()
- Funktionen: `mic_needed_by`, `mic_missing`, `mic_health_fix`, `health_check`, `mic_info_selftest`
- überschreibt: `health_check` (639zb)
- wird überschrieben von: `health_check` → 639zzzzw_host_demo, 639zzzzzzzp, 639zzzzzzzzzzt
- nutzt: 120_eigenes_wlan_uhr_ort (health_check); 639zzz_morse (morse_on)
- Themen (CI): hardware, programm, web
- Tests: `werkzeuge/homepage_test.py`, `werkzeuge/hp_nur_text_test.py`, `werkzeuge/mikrofon_info_test.py`, `werkzeuge/roboter_web_browser_test.py` · Selbsttest `homepage_selftest` (639zzzh_homepage), `mic_info_selftest`

### `639zzzi_favoriten.py` · 598 Zeilen
«★ Favoriten» (Besitzer 2026-11) – ein eigener Reiter mit Kacheln: Seiten, Aktionen, Schalter und Spiele, pro Benutzer gemerkt.
- Einstieg (Kopf): _639zzzi_favoriten_routes() (ROUTE_HOOKS: /fav, /api/fav/game (POST), /api/fav (POST)), _pf_639zzzi() (PAGE_FILTERS), fav_user(), fav_clean(), fav_get(), _um_639zzzi() (CFG_MIGRATIONS: Symbole 🎒 Rucksack / 📋 Packlisten, fav_icon_mig())
- Entscheide (Kopf): Symbol «Digitaler Rucksack» 🎒 statt 📁, Packlisten 📋 statt 🎒 (Besitzer 20.12.2026)
- Funktionen: `fav_user`, `fav_clean`, `fav_get`, `fav_set`, `fav_catalog`, `_639zzzi_favoriten_routes`, `fav_game`, `nav_html`, `_pf_639zzzi`, `fav_icon_mig`, `_um_639zzzi`, `fav_selftest`, `_fav_tk_tabs`, `_fav_tk_level`, `_fav_tk`, `_fav_tk_on`, `_fav_paint`, `_fav_go`
- Routen: `/fav`, `/api/fav/game (POST)`, `/api/fav (POST)`
- Einstellungen: `ui_fav`
- überschreibt: `App._tabs` (570); `nav_html` (639zzzc)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzi_favoriten_routes`, `PAGE_FILTERS` ← `_pf_639zzzi`, `CFG_MIGRATIONS` ← `_um_639zzzi`
- nutzt: 320_spielecke (games_all_open, party_act, party_bump, party_on); 135_schutz (protect_disarm, protect_set, protect_status); 110_netz_wlan (page_address); 470_web_simulatorseite (nav_html); 525_web_mehr_seite (main_tab_page); 639r_meine_ansicht (ansicht_user); 639zzzg_mehr_stil (ms_tx)
- Themen (CI): programm, web
- Tests: `werkzeuge/favoriten_test.py`, `werkzeuge/funk_test.py`, `werkzeuge/menue_gruppen_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `fav_selftest`, `mfsk_selftest` (639zzzi_mehrton)

### `639zzzi_mehrton.py` · 860 Zeilen
«Mehrton» (MFSK) als dritter Weg neben Morse und «Eigenes Protokoll (2 Töne)» – nur über den Ton: Vorlagen 4 / 8 / 16 Töne und ein Baukasten, Rahmen (Vorspann, Kopf, Nutzdaten, CRC-16), Fehlerkorrektur aus / leicht / stark (Faltungscode K=7 mit Viterbi, weiche Entscheidungen, Verschachtelung), Schlüssel wie V2 auf Bytes; dieselbe Rechnung auf der Seite «Handy-Funkgerät» (Block MFSK in FUNK_PAGE).
- Einstieg (Kopf): mfsk_clean(), MfskDet, MfskRx; Programmtext in der ZIP (MFSK_PY, zd_exec)
- Entscheide (Kopf): Mehrton als neue Art neben Morse und dem eigenen Protokoll, Bit für Bit gleich wie die Seite (Besitzer 14.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `_mf_rnd`, `mfsk_tones`, `mfsk_k`, `mfsk_check`, `mfsk_crc8`, `mfsk_crc16`, `mfsk_hash`, `mfsk_pack`, `mfsk_unpack`, `_mfsk_par`, `mfsk_conv`, `mfsk_coded_len`, `mfsk_fec_enc`, `_mfsk_trellis`, `mfsk_viterbi`, `mfsk_fec_dec`, `mfsk_ilv_order`, `_mfsk_bits`, `_mfsk_bytes`, `mfsk_key_stream`, `mfsk_frame`, `mfsk_render`, `mfsk_clean`, `mfsk_on`, `mfsk_custom`, `mfsk_setting`, `mfsk_tl`, `morse_plan`, `morse_beep_chunks`, `mfsk_rx_message`, `_mfsk_chunk_feed`, `morse_state`, `morse_do`, `funk_wav_bytes`, `funk_audio_read`, `mfsk_bad_text`, `mfsk_selftest`
- Klassen: `MfskDet` (8 Methoden), `MfskRx` (5 Methoden), `MfskTL` (0 Methoden)
- Einstellungen: `morse_mf_pid`, `morse_mf_fec`, `morse_mf_custom`
- überschreibt: `funk_audio_read` (639zzzf); `funk_wav_bytes` (639zzzf); `morse_beep_chunks` (639zzzf); `morse_do` (639zzzf); `morse_plan` (639zzzf); `morse_state` (639zzzf)
- nutzt: 639zzz_morse (morse_beep_chunks, morse_do, morse_may, morse_on …); 639zzzf_funk (funk_audio_pcm, funk_audio_read, funk_file_msg, funk_help_add …)
- genutzt von: 2 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/favoriten_test.py`, `werkzeuge/funk_test.py`, `werkzeuge/menue_gruppen_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `fav_selftest` (639zzzi_favoriten), `mfsk_selftest`

### `639zzzl_lupe.py` · 1471 Zeilen
«🔍 Lupe» im Live-Bild – nur das Bild vergrössern (nicht die Seite): Rahmen ziehen, mit zwei Fingern zoomen, mit einem Finger verschieben, Doppeltipp = ganzes Bild; der vergrösserte Bereich kommt scharf aus der vollen Auflösung der Kamera (Pi-Kamera: Sensor-Standbild), Privatsphäre-Zonen bleiben schwarz; mit Kopf-Recht dreht der Kopf den Bereich in die Mitte, der Ausschnitt folgt dem Ort.
- Einstieg (Kopf): _639zzzl_routes() (ROUTE_HOOKS: /api/lupe (POST), /api/lupe/crop.jpg, /g/<token>/lupe …), lupe_box(), lupe_head_block(), lupe_take() + Haken-Liste LUPE_SVC_HOOKS (eigenes Standbild im Faden der Kamera-Schleife)
- Entscheide (Kopf): Lupe nur für das Live-Bild statt die ganze Seite zu zoomen; zwei Finger auf dem Bild öffnen sie (Besitzer 13.11.2026)
- Funktionen: `lupe_num`, `lupe_box`, `lupe_world_xy`, `lupe_shift`, `lupe_rate`, `lupe_head_block`, `lupe_still_block`, `lupe_follow_ok`, `lupe_take`, `lupe_svc_hooks`, `lupe_service`, `_lupe_pi_hires`, `_lupe_demo_bg`, `_lupe_demo_hires`, `_lupe_pi_read`, `_lupe_demo_read`, `lupe_picture`, `lupe_crop`, `lupe_state`, `lupe_aim`, `_639zzzl_routes`, `lupe_tk_cam`, `lupe_tk_new`, `lupe_tk_follow`, `lupe_tk_view`, `lupe_tk_set`, `lupe_tk_render`, `lupe_tk_fetch`, `lupe_tk_status`, `lupe_tk_box_done`, `lupe_tk_wheel`, `_lupe_tk_xy`, `_lupe_tk_down`, `_lupe_tk_move`, `_lupe_tk_up`, `_lupe_tk_wheel_ev`, `_lupe_tk_dbl`, `_lupe_tk_open`, `_lupe_tk_close`, `_lupe_tk_esc`, `_lupe_tk_build_left`, `_lupe_tk_update_video`, `lupe_live_html`, `lupe_guest_js`, `_help_lupe`, `lupe_selftest`
- Routen: `/api/lupe (POST)`, `/api/lupe/crop.jpg`, `/g/<token>/lupe`, `/g/<token>/lupe/crop.jpg`
- überschreibt: `App._build_left` (570); `App._update_video` (639zv); `DemoSource.read` (210); `PiCamSource.read` (200)
- wird überschrieben von: `lupe_head_block` → 639zzzt
- ergänzt: `PiCamSource.lupe_hires`, `PiCamSource.lupe_gap`, `DemoSource.lupe_hires`, `DemoSource.lupe_gap`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzl_routes`
- nutzt: 072_servo_planer (servo_arrived, servo_blocked, servo_driver_note, servo_goto …); 639zv_drei_ansichten (_v3_wide_img, v3_cur, view3_wide_cam); 162_kopf_auto (kopf_game_hand, kopf_pic_to_pan); 200_erkennung_videoquellen (PiCamSource, cam_orient); 030_zonen_anwesenheit_zeitplaene (apply_privacy); 090_system_fern_sichtungen (guest_ok); 105_akku_sparen (batt_save_active); 141_makeover_uebungen (simtask_busy) · +9 Teile
- genutzt von: 5 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/live_flacker_test.py`, `werkzeuge/lupe_test.py` · Selbsttest `lupe_selftest`

### `639zzzm_kamera_doppelt.py` · 95 Zeilen
ein Sensor = ein Eintrag – nach Simulator aus kommt genau die Kamera-Liste von vorher zurück, keine zweite «Pi camera 0», Selbstheilung beim Start (Texte und Selbsttest; die Logik steht in 440, 340, 410, 210, 318).
- Einstieg (Kopf): _HX_KAMDOPP, kamdopp_selftest (die Logik steht in 440, 340, 410, 210, 318)
- Funktionen: `kamdopp_selftest`
- nutzt: 440_zusatzkameras (cam_auto_sensor, cam_main_sensors, cam_sensor, cams_add …)
- Themen (CI): erkennung, programm
- Tests: Selbsttest `kamdopp_selftest`

### `639zzzn_rucksack_netz.py` · 1189 Zeilen
«Digitaler Rucksack» im Netzwerk – Freigabe «rucksack» über SMB (Samba) für Windows, Mac und iPhone: Schalter nur für den Admin (ab Werk aus), eigenes Passwort, Samba auf Wunsch einmal installieren, eigene Datei /etc/samba/moveeye.conf, Abgleich Netzwerk ↔ Rucksack mit den Regeln des Rucksacks.
- Einstieg (Kopf): _639zzzn_routes() (ROUTE_HOOKS: /api/tausch/smb (POST)), smb_sys(), smb_lan(), smb_tr()
- Entscheide (Kopf): Rucksack im Netzwerk freigeben (SMB), ab Werk aus, nur der Administrator; das Passwort speichert MoveEye nie (Besitzer 14.11.2026)
- Funktionen: `smb_sys`, `smb_have`, `smb_lan`, `smb_unix_user`, `smb_conf`, `smb_wanted`, `_smb_links_ok`, `_smb_step`, `smb_install`, `smb_write_conf`, `smb_user_ok`, `smb_pw_store`, `smb_pw_check`, `smb_service`, `smb_cmds`, `smb_apply`, `smb_active`, `smb_status`, `smb_tr`, `smb_bg`, `smb_action`, `_smb_state_path`, `_smb_reject`, `_smb_drop`, `_smb_folder`, `_smb_import`, `smb_sync`, `_smb_scan`, `_smb_pass`, `smb_worker_start`, `_smb_worker`, `tausch_list`, `_639zzzn_routes`, `_help_smb`, `_smb_tk_build_section`, `rucksack_smb_selftest`
- Routen: `/api/tausch/smb (POST)`
- überschreibt: `App._build_section` (639zzp); `tausch_list` (639zzd)
- wird überschrieben von: `App._build_section` → 639zzzo, 639zzzt … (20 Teile, zuletzt 639zzzzzzzzzzzp); `tausch_list` → 639zzzzk_claude_werkzeuge, 639zzzzzzzt_dateimanager
- trägt ein: `ROUTE_HOOKS` ← `_639zzzn_routes`
- nutzt: 639zzc_datentausch (_tz_folders_save, _tz_load, _tz_unique, _tz_write_json …); 574_anmelden_verschluesselt (seclogin_plain, seclogin_url); 110_netz_wlan (local_ip); 140_autostart (_is_root); 639zzzzzzzt_dateimanager (dm_trash_file)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm, rucksack
- Tests: `werkzeuge/rucksack_smb_test.py` · Selbsttest `rucksack_smb_selftest`

### `639zzzo_apple_home.py` · 1555 Zeilen
«🏠 Apple Home» – Homebridge auf dem Pi als eigener Dienst: Kamera (Live-Bild aus dem RTSP-Strom, Foto), Bewegungsmelder bei Alarm, Schalter «Schutz», Kopf-Positionen und -Taster, «Patrouille», «Folgen», Licht weiss / Infrarot. Nur der Admin, ab Werk aus.
- Einstieg (Kopf): _639zzzo_routes() (ROUTE_HOOKS: /k/hk/<action> (POST), /api/homekit (POST)), homekit_on_alert()
- Entscheide (Kopf): MoveEye in der Home-App des iPhones, ab Werk aus, nur der Administrator; als «Beta» freigegeben (Besitzer 15.11.2026)
- Funktionen: `hk_cam_name`, `homekit_on_alert`, `hk_sys`, `hk_step`, `_hk_dir`, `_hk_write600`, `hk_state`, `hk_state_set`, `hk_new_code`, `hk_new_identity`, `hk_setup_uri`, `hk_setup_load`, `hk_setup_new`, `hk_quality_eff`, `hk_base`, `hk_config`, `hk_unit_text`, `hk_cam_link`, `_hk_pkg_have`, `_hk_node_ok`, `hk_cmds`, `hk_cmds_off`, `_hk_files_local`, `hk_install`, `_hk_key_new`, `hk_rtsp_sync`, `hk_write_config`, `hk_service`, `hk_apply`, `hk_repair`, `hk_uninstall`, `hk_bg`, `hk_active`, `hk_status`, `hk_mtx`, `hk_mtx_install`, `hk_action`, `_hk_name`, `_hk_clean`, `_hk_light`, `hk_items`, `_hk_why`, `hk_head_block`, `hk_refuse`, `hk_do`, `hk_items_on`, `_hk_local`, `_hk_vpw_ok`, `_hk_rate`, `_639zzzo_routes`, `hk_unit_update`, `_hk_tk_build_section`, `apple_home_selftest`
- Routen: `/k/hk/<action> (POST)`, `/api/homekit (POST)`
- Einstellungen: `hk_on`, `hk_quality`, `hk_step`, `hk_disarm_nopin`, `hk_st`
- überschreibt: `App._build_section` (639zzzn)
- wird überschrieben von: `App._build_section` → 639zzzt, 639zzzw … (19 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzo_routes`
- nutzt: 573_app_schluessel (appkey_create, appkey_entries, appkey_find, appkey_revoke …); 072_servo_planer (servo_blocked, servo_driver_note, servo_goto); 162_kopf_auto (kopf_claims, kopf_game_hand, kopf_pct_per_deg); 639zzzn_rucksack_netz (smb_lan, smb_sys, smb_tr); 076_teach_punkte (teach_goto, teach_list); 130_scharf_profile_modi (arm, disarm); 135_schutz (protect_cancel_escalation, protect_siren_sync); 420_webzugang_aufnahmen (_mediamtx_bin, rtsp_restart) · +7 Teile
- genutzt von: 2 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/apple_home_test.py` · Selbsttest `apple_home_selftest`

### `639zzzt_transportmodus.py` · 539 Zeilen
«🧳 Transportmodus» – für die gedruckte Transportkappe: Kopf langsam in die Grundstellung, dann Servos ohne Strom; nichts bewegt den Kopf mehr, Alarme ruhen, filmen geht weiter.
- Einstieg (Kopf): _639zzzt_routes() (ROUTE_HOOKS: /api/transport (POST)), tp_pick_home()
- Entscheide (Kopf): Transportmodus: Kopf in die Grundstellung, danach Servos ohne Puls, nur der Administrator (Besitzer 14.11.2026)
- Funktionen: `tp_on`, `tp_pick_home`, `tp_phase`, `tp_state`, `tp_push`, `tp_set`, `is_armed`, `protect_label`, `_kopf_tick`, `lupe_head_block`, `web_disarms`, `servo_client_state`, `_639zzzt_routes`, `tp_live_html`, `tp_page_hooks`, `tp_tk_toggle`, `_tp_tk_build_section`, `_help_tp`, `transport_selftest`
- Routen: `/api/transport (POST)`
- Einstellungen: `kopf_transport`, `kopf_transport_pos`, `kopf_transport_by`, `kopf_transport_t`
- überschreibt: `App._build_section` (639zzzo); `_kopf_tick` (162); `is_armed` (639zzz); `lupe_head_block` (639zzzl); `protect_label` (639zzz); `servo_client_state` (541); `web_disarms` (639zzz)
- wird überschrieben von: `App._build_section` → 639zzzw, 639zzzz … (18 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzt_routes`
- nutzt: 072_servo_planer (servo_blocked, servo_blocked_text, servo_detached, servo_goto …); 135_schutz (protect_cancel_escalation, protect_label, web_disarms); 541_web_servo (servo_client, servo_client_state); 020_einstellungen (move_camera); 040_speichern_passwort (save_settings_flush); 076_teach_punkte (teach_point_by_name); 130_scharf_profile_modi (arm); 162_kopf_auto (_kopf_tick) · +1 Teile
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/transportmodus_test.py` · Selbsttest `transport_selftest`

### `639zzzv_zeitraffer_taeglich.py` · 346 Zeilen
Zeitraffer – jeden Tag automatisch ein Video (kurz nach Mitternacht aus den Fotos von gestern, verpasste Tage nachholen).
- Einstieg (Kopf): tld_migrate()
- Entscheide (Kopf): Jeden Tag automatisch ein Zeitraffer-Video, ab Werk an, nach dem Update einmal auf allen Geräten an (Besitzer 14.11.2026)
- Funktionen: `tld_now`, `tld_busy`, `tld_has_video`, `tld_days`, `tld_folder_bytes`, `_tld_skip`, `tld_render`, `tld_tick`, `tld_loop`, `_tld_tl_update`, `tld_migrate`, `tld_selftest`
- überschreibt: `Timelapse.update` (220)
- wird überschrieben von: `Timelapse.update` → 639zzzz
- nutzt: 220_zeitraffer (Timelapse, tl_dir, tl_photos); 639zzzzzzzzzzzzzf_panorama (pnr_tl_days, pnr_tl_render); 105_akku_sparen (batt_save_active); 137_neuigkeiten (news_state)
- genutzt von: 2 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/zeitraffer_taeglich_test.py` · Selbsttest `tld_selftest`

### `639zzzw_glutwaechter.py` · 855 Zeilen
«🔥 Glut-Wächter» – Feuerstelle einmal merken (Kopf + heisser Bereich im Wärmebild), «Ist das Feuer aus?» (Kopf dreht hin, ein paar Wärmebilder, höchste Temperatur der Feuerstelle), Nachtwache «Feuer überwachen» (wieder heiss / neuer heisser Punkt daneben → leiser steigender Ton + Push).
- Einstieg (Kopf): _639zzzw_routes() (ROUTE_HOOKS: /api/glut (POST), /api/glut/bild.jpg), glut_taught(), glut_transport(), glut_alarm_busy()
- Entscheide (Kopf): Glutwächter: Feuerstelle merken und prüfen «Ist das Feuer aus?» (Besitzer 14.11.2026); die Glut löst bei keiner Prüfung einen Wärme-Alarm aus (Besitzer 27.12.2026) glut_turning(): solange der Kopf wirklich fährt, gilt die eigene Fahrt nicht als Bewegung (Besitzer 30.12.2026, Freigabe moveeye-4)
- Funktionen: `glut_taught`, `glut_transport`, `glut_alarm_busy`, `glut_at_spot`, `glut_alm_link`, `_glut_wanted`, `glut_frames`, `glut_find`, `glut_px`, `glut_measure`, `_glut_put`, `glut_temp_txt`, `glut_image`, `glut_err_tr`, `glut_result_text`, `glut_own_warm`, `glut_turning`, `glut_alarm_now`, `_glut_home_later`, `_glut_home`, `_glut_abort`, `glut_head_to`, `_glut_head_back`, `glut_teach`, `glut_check`, `glut_watch_eval`, `glut_alarm`, `glut_set_watch`, `glut_tick`, `mode_tick`, `glut_state`, `mode_state`, `glut_shown_box`, `_glut_overlay`, `_639zzzw_routes`, `glut_page_hooks`, `_glut_tk_build_section`, `_help_glut`, `glut_selftest`
- Routen: `/api/glut (POST)`, `/api/glut/bild.jpg`
- Einstellungen: `glut_spot`, `glut_off_c`, `glut_watch`, `glut_every_min`, `glut_rise_k`, `glut_new_c`
- überschreibt: `App._build_section` (639zzzt); `ThermalCam.overlay` (230); `ThermalCam.wanted` (639zzi); `mode_state` (130); `mode_tick` (130)
- wird überschrieben von: `App._build_section` → 639zzzz, 639zzzzy … (17 Teile, zuletzt 639zzzzzzzzzzzp); `mode_state` → 639zzzzzzw
- trägt ein: `ROUTE_HOOKS` ← `_639zzzw_routes`
- nutzt: 072_servo_planer (servo_blocked, servo_goto, servo_pos); 130_scharf_profile_modi (mode_state, mode_tick); 162_kopf_auto (kopf_may); 230_waermebild (ThermalCam); 250_klatschen_bluetooth_ton (sound_play); 541_web_servo (servo_client)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/glut_scharf_test.py`, `werkzeuge/glut_test.py` · Selbsttest `glut_selftest`

### `639zzzz_zeitfenster.py` · 982 Zeilen
«⏪ Zeitfenster» im Live-Bild – Damals / Jetzt pro Blickrichtung mit Trennbalken, Änderungen markieren, «wann hat sich das geändert?» (binäre Suche) mit Sprung in die Zeitleiste, tägliches Ausdünnen mit Obergrenze.
- Einstieg (Kopf): _639zzzz_routes() (ROUTE_HOOKS: /api/zeitfenster, /api/zeitfenster/bild, /api/zeitfenster/diff …), _tcp_639zzzz() (TEXT_CHOICE_HOOKS), _um_639zzzz() (CFG_MIGRATIONS), zf_dir(), zf_path(), zf_items()
- Entscheide (Kopf): Zeitfenster in drei Stufen, höchstens 5 GB, nur der Administrator (Besitzer 14.11.2026); zf_still_min statt zf_hourly (15.11.2026); eine Stelle pro Einstellung (Besitzer 06.12.2026)
- Funktionen: `zf_dir`, `zf_path`, `zf_items`, `zf_same_dir`, `zf_dir_items`, `zf_nearest`, `zf_save`, `zf_save_bg`, `zf_still_gap`, `zf_estimate_mb`, `zf_feed`, `_zf_tl_update`, `_zf_tl_shoot`, `zf_load`, `zf_small`, `zf_compare`, `zf_region_changed`, `zf_tod`, `zf_reference`, `zf_live`, `zf_item`, `zf_now`, `zf_diff`, `zf_when`, `zf_thin`, `zf_thin_loop`, `zf_no_pic`, `zf_state`, `_639zzzz_routes`, `zf_live_html`, `_tcp_639zzzz`, `_um_639zzzz`, `zf_tk_window`, `_zf_tk_build_section`, `_help_zf`, `zf_selftest`
- Routen: `/api/zeitfenster`, `/api/zeitfenster/bild`, `/api/zeitfenster/diff`, `/api/zeitfenster/wann`
- Einstellungen: `zf_max_gb`, `zf_mask_top`
- überschreibt: `App._build_section` (639zzzw); `Timelapse._shoot` (220); `Timelapse.update` (639zzzv)
- wird überschrieben von: `App._build_section` → 639zzzzy, 639zzzzz_akku_luecken … (16 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzz_routes`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzz`, `CFG_MIGRATIONS` ← `_um_639zzzz`
- nutzt: 067_speicherkarte (cleanup_report, cleanup_rm); 072_servo_planer (servo_arrived, servo_pos_deg); 220_zeitraffer (Timelapse); 290_simulator_verbindung (cam_fov); 425_zeitleiste (_tl_recordings); 639zze_untersuchen (unt_perms); 639zzzl_lupe (lupe_box)
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/zeitfenster_test.py` · Selbsttest `zf_selftest`

### `639zzzzb_push_live.py` · 128 Zeilen
Knopf «📷 Live öffnen» in den Alarm-, Personen- und Bewegungs-Pushes (ntfy, Telegram, Pushover, Web-Push) – damit er auch auf der Apple Watch steht (gespiegelte iOS-Mitteilungen).
- Einstieg (Kopf): push_live_label(), push_live_kind(), push_live_url()
- Entscheide (Kopf): Knopf «📷 Live öffnen» auf Alarm-, Personen- und Bewegungs-Pushes; nie ein Passwort, Schlüssel oder Token in der Adresse (Besitzer 14.11.2026)
- Funktionen: `push_live_kind`, `push_live_label`, `alx_base`, `push_live_url`, `alx_ntfy_actions`, `alx_telegram_markup`, `push_live_selftest`
- überschreibt: `alx_base` (066); `alx_ntfy_actions` (639zy); `alx_telegram_markup` (639zy)
- wird überschrieben von: `alx_ntfy_actions` → 639zzzzp; `alx_telegram_markup` → 639zzzzp
- nutzt: 066_alarm_extras (alx_base, alx_ntfy_actions, alx_telegram_markup)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm, push
- Tests: `werkzeuge/push_live_test.py` · Selbsttest `push_live_selftest`

### `639zzzzc_bild_stego.py` · 904 Zeilen
«🔏 Botschaft im Bild» im «Digitalen Rucksack» – Steganographie: einen geheimen Text in ein Foto legen (verschlüsselt, als LSB in den RGB-Kanälen, Pixel-Reihenfolge vom Schlüssel abhängig). Gleiche Rechnung wie das Modul funk/stego.js.
- Einstieg (Kopf): bild_capacity(), bild_hide_image(), bild_reveal_image(), BildCapacity
- Entscheide (Kopf): «Botschaft im Bild» und /tausch als Übersicht mit Zeilen (Besitzer 14.11.2026, erweitert 15.11.2026); alle Untermenüs wie Radio (09.12.2026)
- Funktionen: `_bild_pbkdf2`, `_bild_sub_nonce`, `_bild_mac_keys`, `_bild_keystream`, `_bild_hmac_enc`, `_bild_hmac_dec`, `_bild_pack`, `_bild_unpack`, `_bild_positions`, `_bild_slot_count`, `bild_capacity`, `_bild_embed`, `_bild_reader`, `_bild_load_rgba`, `_bild_save_png`, `bild_hide_image`, `bild_reveal_image`, `bild_key_migrate`, `bild_selftest`
- Klassen: `BildCapacity` (1 Methoden), `_BildPrng` (3 Methoden)
- trägt ein: `CFG_MIGRATIONS` ← `bild_key_migrate`
- nutzt: 040_speichern_passwort (clean_web_ui); 470_web_simulatorseite (ui_seed_script)
- Themen (CI): funk, programm
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/stego_test.py` · Selbsttest `bild_selftest`

### `639zzzzd_radio.py` · 2039 Zeilen
«📻 Radio» – Internet-Radio auf dem Lautsprecher (Sender aus dem offenen Verzeichnis radio-browser.info oder eine eigene Adresse), Einschlaf-Timer, Radio als Wecker; Sirene, Ansagen, Morse und Wecker gehen vor.
- Einstieg (Kopf): _639zzzzd_routes() (ROUTE_HOOKS: /api/radio (POST), /radio/stream/<sid>, /radio), _pf_radio() (PAGE_FILTERS), radio_yield(), radio_play(), radio_stop(), RadioBlocked; Programmtext in der ZIP (RADIO_PY, zd_exec); ohne ZIP Ersatz radio_wake_sound / radio_wake_end
- Entscheide (Kopf): Radio unter Mehr, keine geratene Stream-Adresse (Besitzer 15.11.2026); Weiterhören beim Seitenwechsel (Besitzer 15.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `_radio_kill`, `radio_yield`, `radio_wake_sound`, `radio_wake_end`, `_radio_txt`, `radio_url_ok`, `radio_clean`, `radio_list`, `radio_station`, `radio_addr_kind`, `radio_resolve_host`, `_rh_open`, `_rh_get`, `radio_lan_ok`, `radio_offline_err`, `radio_servers`, `radio_api`, `_radio_hit`, `radio_search`, `radio_resolve`, `radio_playlist_urls`, `radio_open`, `radio_hls_media`, `_radio_hls_reader`, `radio_icy_title`, `_radio_prctl`, `_radio_pre`, `radio_held`, `radio_play`, `radio_stop`, `_radio_session`, `_radio_reader`, `_radio_once`, `radio_sleep`, `radio_wake_pairs`, `radio_tr`, `radio_may`, `radio_state`, `radio_add`, `radio_do`, `radio_fav_items`, `radio_br_src`, `radio_bplay`, `_radio_icy_peek`, `_radio_br_watch`, `radio_br_proxy`, `_639zzzzd_routes`, `_radio_tk_win`, `_radio_tk_more_bar`, `radio_sym`, `_pf_radio`, `_help_radio`, `radio_selftest`
- Klassen: `RadioBlocked` (0 Methoden), `_RadioBrStream` (3 Methoden)
- Routen: `/api/radio (POST)`, `/radio/stream/<sid>`, `/radio`
- Einstellungen: `radio_stations`, `radio_volume`, `radio_last`
- überschreibt: `App._tk_more_bar` (639zzz)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzk_blinki_web, 639zzzzk_blinki_zzz_steuern … (8 Teile, zuletzt 639zzzzzzx); `radio_bplay` → 639zzzzv_vorlesen; `radio_play` → 639zzzzv_vorlesen; `radio_yield` → 639zzzzv_vorlesen
- ergänzt: `App._radio_win`
- startet beim Laden: atexit `radio_stop`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzd_routes`, `PAGE_FILTERS` ← `_pf_radio`
- nutzt: 250_klatschen_bluetooth_ton (out_cmd, out_selected); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 041_benutzer_zugang (user_req_perms); 639zzz_morse (morse_on); 639zzzf_funk (funk_on)
- genutzt von: 11 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/fenster_test.py`, `werkzeuge/radio_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `radio_selftest`

### `639zzzze_produktbilder.py` · 635 Zeilen
«🖼 Produktseite: Bilder» (Mehr → Homepage, neben dem Upload-Schlüssel; nur Administrator) – die Bilder der Gäste-Seite /info/ (Live-Bild im Handy, «Sieh selbst» Tag / Nacht, Zeitfenster damals / jetzt) durch eigene Fotos ersetzen: zuschneiden auf 16:9, WebP, ohne EXIF / GPS, Markierung mit Text, «Zurück zum Beispiel».
- Einstieg (Kopf): _639zzzze_routes() (ROUTE_HOOKS: /produktbilder, /api/produktbilder (POST), /api/produktbilder/bild/<slot> …), /info/bild2/<name> (4.81.0: Bilder der Gästeseite v2), _pf_639zzzze() (PAGE_FILTERS), _if_639zzzze() (INFO_FILTERS, 620), pbild_dir(ver), pbild_meta(ver), pbild_apply(h, base, ver) – ver 1 = bisherige Seite, 2 = neue (620a), je eigene Bilder
- Entscheide (Kopf): Eigene Fotos für die Bildplätze der Produktseite, nie im Repository (Wunsch Besitzer 11/2026); v1 und v2 mit getrennten eigenen Bildern (produktseite/ und produktseite_v2/), v2 ab Werk mit den neuen Bildern des Besitzers (Besitzer 13.12.2026)
- Funktionen: `pb_ver`, `pbild_dir`, `pbild_meta`, `_pb_write`, `_pb_save_meta`, `pbild_box_clean`, `pbild_make`, `pbild_set`, `pbild_box`, `pbild_reset`, `pbild_default`, `pbild_apply`, `_if_639zzzze`, `pbild_state`, `pbild_admin`, `_639zzzze_routes`, `_pf_639zzzze`, `produktbilder_selftest`
- Routen: `/produktbilder`, `/api/produktbilder (POST)`, `/api/produktbilder/bild/<slot>`, `/info/bild/<name>`, `/info/bild2/<name>`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzze_routes`, `PAGE_FILTERS` ← `_pf_639zzzze`
- nutzt: 620_daten_produktseite (info_ver)
- genutzt von: 3 Teilen
- Themen (CI): homepage, programm
- Tests: `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/produktbilder_test.py` · Selbsttest `produktbilder_selftest`

### `639zzzzea_produktseite_abstimmung.py` · 771 Zeilen
Gästeseite v2 auf dem Gerät und auf der Homepage (Besitzer 19.12.2026: nur noch Version 2) – Sprachen der v2 (de, fr, it, rm, en), breite Bildschirme, Anfrage-Formular in v2; Version 1 (Teil 620) nur über den Schalter «Besucherseite: Version 1 verwenden» (Entwickler). Bis 19.12.2026: zwei Versionen mit Umschalter und Abstimmung (ausgebaut).
- Einstieg (Kopf): _if_639zzzzea() (INFO_FILTERS, 620: Wörterbuch der v2, Fusszeile), _if_v2_breit() (INFO_FILTERS: v2 breit), _if_v2_anfrage() (INFO_FILTERS: Anfrage-Formular in v2), _if_v2_anfrage_dev() (INFO_FILTERS + INFO_WEB_SKIP: Senden an /info/ask, Kontaktadresse – nur auf dem Gerät), info_v1_set() (Schalter im Entwickler, 639zzzzzzzzz), INFO2_TX (Deutsch → fr, it, rm, en), INFO2_I18N_JS
- Entscheide (Kopf): Nur noch Version 2, kein Umschalter, Abstimmung ausgebaut (gespeicherte Stimmen bleiben liegen, werden nicht mehr gelesen); v1 bleibt im Programm, Schalter «Besucherseite: Version 1 verwenden» im Entwickler, gilt für /info/ und Homepage (Besitzer 19.12.2026); breite Bildschirme (iPad, PC) nutzen die Breite, Karten als Raster, Handy wie bisher (Besitzer 13.12.2026, 4.85.1); in der Hülle von MoveEye alles sofort ohne Einblenden (iPad blieb leer, Besitzer 21.12.2026, Codewort 20:05)
- Funktionen: `info2_tx_json`, `_if_639zzzzea`, `_if_v2_breit`, `_if_v2_anfrage`, `_if_v2_anfrage_dev`, `info_v1_on`, `info_v1_set`, `_help_gv`, `produktseite_abstimmung_selftest`
- nutzt: 620_daten_produktseite (info_html, info_ver); 639zzzze_produktbilder (pbild_default)
- genutzt von: 1 Teilen
- Themen (CI): homepage, programm
- Tests: `werkzeuge/gaesteseite_v2_test.py` · Selbsttest `produktseite_abstimmung_selftest`

### `639zzzzeb_funktionsliste.py` · 385 Zeilen
«Alle Funktionen» seit MoveEye 4.44 (Ergänzung zur gepackten Liste in 620 / 620a) und die Kartenreihe «Neu dazugekommen» der Gästeseite.
- Einstieg (Kopf): FL_NEU_TXT (eine Zeile je Funktion, fünf Sprachen), FL_KARTEN (sechs Karten, fünf Sprachen), fl_liste() (gepackte Liste + Ergänzung), _if_639zzzzeb() (INFO_FILTERS, 620: Liste und Zahlen in v1 und v2, Kartenreihe nur v2)
- Entscheide (Kopf): Liste mit allem seit 4.44, Marke «neu» und Zahl neu, nichts Internes, Reihe «Neu dazugekommen» mit Wetter, Karte und Touren, Panorama, Tresor, Letzte Nacht, Spurlos im heutigen Stil, fünf Sprachen (Besitzer 30.12.2026, Freigabe moveeye-10)
- Funktionen: `_fl_zeilen`, `_fl_ist_neu`, `fl_liste`, `_fl_js`, `_fl_reihe`, `_fl_neu`, `_if_639zzzzeb`, `_fl_woerter`, `funktionsliste_selftest`
- nutzt: 620_daten_produktseite (info_html)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/produktbilder_test.py` · Selbsttest `funktionsliste_selftest`

### `639zzzzf_startbilder.py` · 1047 Zeilen
«🏞 Startseite: Bilder» (Karte «Homepage», nur Administrator) – eigene Fotos für die öffentliche Startseite (index.html auf dem Webspace): Variante A «Bildgeschichte» oder B «Panorama + Bildleiste», Fokuspunkt, EXIF / GPS weg, Bilder nur auf dem Gerät, hochgeladen als Startbilder/… mit dem Schalter «Startseite».
- Einstieg (Kopf): _639zzzzf_routes() (ROUTE_HOOKS: /startbilder, /startbilder/vorschau, /api/startbilder (POST) …), _pf_639zzzzf() (PAGE_FILTERS), sb_dir(), sb_meta(), sb_make()
- Entscheide (Kopf): Eigene Fotos für die Startseite des Webspace, nie im Repository und nie in einem Paket (Besitzer 15.11.2026)
- Funktionen: `sb_dir`, `_sb_num`, `_sb_clean`, `sb_meta`, `_sb_write`, `_sb_save`, `sb_make`, `sb_set`, `sb_focus`, `sb_texts`, `sb_reset`, `sb_variant`, `sb_read`, `_sb_btn_tx`, `_sb_tx`, `sb_page_html`, `sb_publish_files`, `hp_fixed_items`, `hp_part`, `_hp_ours`, `hp_status`, `hp_action`, `sb_set_variant`, `sb_state`, `_639zzzzf_routes`, `_pf_639zzzzf`, `_help_sb`, `startbilder_selftest`
- Routen: `/startbilder`, `/startbilder/vorschau`, `/api/startbilder (POST)`, `/api/startbilder/bild/<slot>`
- überschreibt: `_hp_ours` (639zzzh_homepage); `hp_action` (639zzzh_homepage); `hp_fixed_items` (639zzzh_homepage); `hp_part` (639zzzh_homepage); `hp_status` (639zzzh_homepage)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzf_routes`, `PAGE_FILTERS` ← `_pf_639zzzzf`
- nutzt: 639zzzh_homepage (_hp_item, _hp_ours, hp_action, hp_fixed_items …); 074_servo_diagnose (_h); 639zzzze_produktbilder (pbild_admin)
- Themen (CI): homepage, programm
- Tests: `werkzeuge/startbilder_test.py` · Selbsttest `startbilder_selftest`

### `639zzzzk_blinki_kern.py` · 644 Zeilen
«Blinki fragen» – Kern: Sprachmodell auf dem Gerät (llama.cpp «llama-server» als eigener Prozess), Modell laden mit fester Prüfsumme, Motor einrichten, Pause bei Alarm / Bewegung / Hitze, Fragen der Reihe nach.
- Einstieg (Kopf): BLINKI_KERN_PY (zd_exec), blinki_state(), blinki_answer(), blinki_job_view(), BLINKI_MODELS
- Entscheide (Kopf): «Blinki fragen» Stufe 1, alles offline auf dem Pi (Besitzer 15.11.2026); Programmtext in einem Literal, Hauptdatei klein (15.11.2026)
- Funktionen: `blinki_dir`, `blinki_model_path`, `blinki_model_url`, `blinki_pinned`, `blinki_model_ok`, `blinki_download`, `blinki_delete`, `blinki_engine`, `_blinki_apt`, `_blinki_run`, `blinki_install`, `blinki_mem_mb`, `blinki_hold_reason`, `_blinki_signal`, `_blinki_pre`, `_blinki_start_proc`, `_blinki_health`, `blinki_stop`, `_blinki_mgr`, `blinki_ensure`, `_blinki_busy`, `blinki_job_new`, `_blinki_worker`, `blinki_answer`, `_blinki_stream`, `blinki_piece`, `blinki_job_view`, `blinki_state`
- Klassen: `_bsock_free` (2 Methoden), `BlinkiEngineError` (1 Methoden)
- wird überschrieben von: `_blinki_stream` → 639zzzzk_claude_zz_kosten; `blinki_answer` → 639zzzzk_blinki_y_cloud, 639zzzzk_blinki_zz_plaudern … (4 Teile, zuletzt 639zzzzk_claude_zz_kosten); `blinki_job_new` → 639zzzzk_claude_zz_kosten; `blinki_job_view` → 639zzzzk_blinki_y_mehr, 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern; `blinki_state` → 639zzzzk_blinki_y_cloud, 639zzzzk_blinki_y_mehr … (5 Teile, zuletzt 639zzzzk_blinki_zzz_steuern)
- nutzt: 639zzzzd_radio (_radio_kill, _radio_prctl); 390_protokoll_bedienermodus (_upd_error); 639zzb_piper_stimme (piper_fetch)
- genutzt von: 16 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/ki_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_namen.py` · 220 Zeilen
Eigennamen in der Spracherkennung – Hinweis an whisper.cpp / Cloud (MoveEye, Blinki, Claude, Rucksack) und eine vorsichtige Korrektur danach («Movie», «Move Eye» → MoveEye, «Blinky» → Blinki, «Klaut» → Claude), erweiterbar im Experten-Modus.
- Einstieg (Kopf): stn_fix(), stn_check(), stn_prompt()
- Entscheide (Kopf): Namen in der Spracherkennung korrigieren (MoveEye, Blinki, Claude; Besitzer 06.12.2026)
- Funktionen: `stn_check`, `stn_fix`, `stn_prompt`, `stn_rules`, `_stn_ctx`, `stn_is_prompt`, `stn_selftest`
- Einstellungen: `stn_names`
- genutzt von: 3 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/namen_sprache_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/videos_holen_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `stn_selftest`

### `639zzzzk_blinki_seite.py` · 545 Zeilen
«Blinki fragen» – die Web-Seite /blinki (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP; ohne ZIP zeigt /blinki «Zusatzdaten fehlen»).
- Einstieg (Kopf): BLINKI_PAGE, MW_VOICE_JS (window.MWVoice)
- Entscheide (Kopf): Aufbau nach Skizze (Bausteine …zva, 23.12.2026); Vorlesen im Browser, iPhone spielt erst nach einem Tipp; Meldungen in der Seite statt Popup (Besitzer 03.12.2026)
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_texte.py` · 489 Zeilen
«Blinki fragen» – Texte (Deutsch, Französisch, Italienisch, Rätoromanisch), Abschnitt der Anleitung, Selbsttest.
- Einstieg (Kopf): BKFRAG_TX, _HELP_BKFRAG (Abschnitt der Anleitung), bkfrag_selftest
- Entscheide (Kopf): iPhone / Safari spielt erst nach einem Tipp; «läuft schon» in der Seite statt Popup (Besitzer 03.12.2026)
- Funktionen: `_help_bkfrag`, `bkfrag_selftest`
- nutzt: 639zzzzk_blinki_kern (blinki_model_url, blinki_piece, blinki_pinned); 639zzzzk_blinki_wissen (blinki_fix, blinki_search, blinki_words); 639zzzzk_blinki_zz_plaudern (blinki_chat_add, blinki_chat_forget, blinki_chat_turns); 639zzzzk_blinki_web (blinki_mode_ok, blinki_pieces)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest`, `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_web.py` · 384 Zeilen
«Blinki fragen» – Seite /blinki (Chat mit Blinki als Gesicht, Text Stück für Stück, Vorlesen mit Piper), API /api/ki/…, Zeile unter Mehr → Übersicht, Rechte, Pi-Fenster (Mehr → «💬 Blinki fragen»).
- Einstieg (Kopf): _ra_639zzzzk_blinki_web() (ROLE_HOOKS), _639zzzzk_blinki_web_routes() (ROUTE_HOOKS: /blinki, /api/ki/state, /api/ki/job/<jid> …), _pf_blinki() (PAGE_FILTERS), blinki_mode_ok(), blinki_page_state(), blinki_set()
- Entscheide (Kopf): Programmtext in einem Literal, Hauptdatei klein (Besitzer / Koordinator 15.11.2026)
- Funktionen: `blinki_mode_ok`, `_ra_639zzzzk_blinki_web`, `blinki_modes`, `blinki_page_state`, `blinki_set`, `blinki_plain_text`, `blinki_pieces`, `blinki_say`, `_639zzzzk_blinki_web_routes`, `_pf_blinki`, `_blinki_tk_win`, `_blinki_tk_more_bar`
- Routen: `/blinki`, `/api/ki/state`, `/api/ki/job/<jid>`, `/api/ki/voice/<name>`, `/api/ki/ask (POST)`, `/api/ki/stop (POST)`, `/api/ki/say (POST)`, `/api/ki/fix (POST)`, `/api/ki/model (POST)`, `/api/ki/set (POST)`
- überschreibt: `App._tk_more_bar` (639zzzzd)
- wird überschrieben von: `App._blinki_win` → 639zzzzzzzzzz; `App._tk_more_bar` → 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_chat … (7 Teile, zuletzt 639zzzzzzx); `blinki_page_state` → 639zzzzk_claude_zz_kosten
- ergänzt: `App._blinki_win`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzk_blinki_web`, `ROUTE_HOOKS` ← `_639zzzzk_blinki_web_routes`, `PAGE_FILTERS` ← `_pf_blinki`
- nutzt: 639zzzzk_blinki_kern (blinki_delete, blinki_dir, blinki_download, blinki_install …); 639zzzzk_blinki_wissen (blinki_ask, blinki_fix, blinki_offline_ok); 250_klatschen_bluetooth_ton (tts_make, tts_say); 589_blinki (blinki_js, blinki_tk_label); 041_benutzer_zugang (user_req_perms); 639zzb_piper_stimme (piper_cache_path)
- genutzt von: 5 Teilen
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/ki_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_wissen.py` · 316 Zeilen
«Blinki fragen» – Wissen: Suche in der Anleitung und in der Hilfe der Einstellungen (BM25, ohne zweites Modell), «Öffnen»-Ziele, Fehlersuche aus Protokoll + Selbstdiagnose (nur lesen), Vorschläge nur mit OK.
- Einstieg (Kopf): blinki_ask(), blinki_offline_ok(), blinki_fix()
- Entscheide (Kopf): Programmtext in einem Literal, Hauptdatei klein (Besitzer / Koordinator 15.11.2026)
- Funktionen: `blinki_words`, `_blinki_plain`, `_blinki_help_html`, `blinki_chunks`, `blinki_index`, `blinki_search`, `blinki_messages`, `blinki_diag_facts`, `blinki_fix`, `blinki_offline_ok`, `blinki_engine_for`, `blinki_fallback`, `blinki_ask`
- wird überschrieben von: `blinki_ask` → 639zzzzk_blinki_y_cloud, 639zzzzk_blinki_y_mehr … (5 Teile, zuletzt 639zzzzk_claude_zz_kosten); `blinki_engine_for` → 639zzzzk_blinki_y_cloud
- nutzt: 639zzzzk_blinki_kern (blinki_engine, blinki_job_new, blinki_model_ok); 639u_fehler_hilfe (fx_entry, fx_run); 074_servo_diagnose (_h); 120_eigenes_wlan_uhr_ort (health_check); 137_neuigkeiten (news_href); 300_werkzeuge_simulator3d (_scrub_text); 639zzzzk_blinki_y_mehr (blinki_messages_more)
- genutzt von: 9 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_y_cloud.py` · 309 Zeilen
«Blinki fragen» – Cloud-Schalter (Stufe 2): Formate «OpenAI-kompatibel» und «Anthropic Messages», Schlüssel nur vom Administrator, geheim wie das Telegram-Token, Bilder nur mit Einzel-OK, ohne Netz zurück auf offline.
- Einstieg (Kopf): blinki_scrub(), blinki_cloud_fmt(), blinki_cloud_err()
- Entscheide (Kopf): Blinki darf einen Cloud-Dienst fragen, kein fester Anbieter, Schlüssel nur vom Administrator (Besitzer 15.11.2026, Stufe 2)
- Funktionen: `blinki_cloud_url_ok`, `blinki_cloud_auto_fmt`, `blinki_cloud_fmt`, `_bk_cfg_url`, `_bk_cfg_model`, `_bk_cfg_key`, `_bk_cfg_fmt`, `_bk_cfg_on`, `blinki_cloud_ready`, `blinki_cloud_state`, `blinki_scrub`, `blinki_state`, `blinki_engine_for`, `blinki_cloud_image`, `blinki_cloud_reason`, `blinki_cloud_refused`, `blinki_cloud_err`, `blinki_cloud_call`, `_blinki_cloud_call_once`, `blinki_answer`, `blinki_ask`
- Einstellungen: `blinki_cloud_on`, `blinki_cloud_fmt`, `blinki_cloud_url`, `blinki_cloud_model`, `blinki_cloud_key`
- überschreibt: `blinki_answer` (639zzzzk_blinki_kern); `blinki_ask` (639zzzzk_blinki_wissen); `blinki_engine_for` (639zzzzk_blinki_wissen); `blinki_state` (639zzzzk_blinki_kern)
- wird überschrieben von: `blinki_answer` → 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_zz_kosten; `blinki_ask` → 639zzzzk_blinki_y_mehr, 639zzzzk_blinki_zz_plaudern … (4 Teile, zuletzt 639zzzzk_claude_zz_kosten); `blinki_cloud_ready` → 639zzzzk_claude_zz_kosten; `blinki_state` → 639zzzzk_blinki_y_mehr, 639zzzzk_blinki_z_sprache … (4 Teile, zuletzt 639zzzzk_blinki_zzz_steuern)
- nutzt: 639zzzzk_blinki_kern (BlinkiEngineError, _blinki_stream, blinki_answer, blinki_state); 639zzzzk_blinki_wissen (blinki_ask, blinki_engine_for, blinki_offline_ok)
- genutzt von: 17 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_y_mehr.py` · 231 Zeilen
«Blinki fragen» Stufe 2 – 🔥 Lagerfeuer-Geschichten (Kinder / Erwachsene, Orte vom eigenen Platz), 🦌 Naturführer (zu dem, was MoveEye gesehen hat), 🎤 Quizmaster (neue Fragen für die Spielecke, Teil 320).
- Einstieg (Kopf): _ra_639zzzzk_blinki_y_mehr() (ROLE_HOOKS), _639zzzzk_blinki_y_mehr_routes() (ROUTE_HOOKS: /api/ki/quiz (POST)), blinki_messages_more()
- Entscheide (Kopf): Programmtext in einem Literal, Hauptdatei klein (Besitzer / Koordinator 15.11.2026)
- Funktionen: `blinki_places`, `blinki_seen`, `blinki_messages_more`, `blinki_ask`, `blinki_quiz_parse`, `blinki_quiz_take`, `blinki_job_view`, `blinki_state`, `_ra_639zzzzk_blinki_y_mehr`, `_639zzzzk_blinki_y_mehr_routes`
- Routen: `/api/ki/quiz (POST)`
- Einstellungen: `blinki_quiz`
- überschreibt: `blinki_ask` (639zzzzk_blinki_y_cloud); `blinki_job_view` (639zzzzk_blinki_kern); `blinki_state` (639zzzzk_blinki_y_cloud)
- wird überschrieben von: `blinki_ask` → 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_zz_kosten; `blinki_job_view` → 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern; `blinki_messages_more` → 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern; `blinki_state` → 639zzzzk_blinki_z_sprache, 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzk_blinki_y_mehr`, `ROUTE_HOOKS` ← `_639zzzzk_blinki_y_mehr_routes`
- nutzt: 639zzzzk_blinki_kern (blinki_job_view, blinki_state); 076_teach_punkte (wp_name); 120_eigenes_wlan_uhr_ort (places_names); 425_zeitleiste (_tl_sightings); 639zzzzk_blinki_wissen (blinki_ask)
- genutzt von: 3 Teilen
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_z_sprache.py` · 488 Zeilen
«Blinki fragen» Stufe 3 – Sprechen: Handy 🎙 gedrückt halten (Aufnahme im Browser → /api/ki/stt), am Gerät nur nach einem Auslöser (2× klatschen, Knopf am Gerät, QR-Karte) einen Satz zuhören, Antwort über den Lautsprecher. Spracherkennung offline mit whisper.cpp (feste Prüfsumme), Cloud möglich.
- Einstieg (Kopf): _639zzzzk_blinki_z_sprache_routes() (ROUTE_HOOKS: /api/ki/stt (POST), /api/ki/speech (POST)), blinki_listen(), blinki_clap_listens(), blinki_stt_engine()
- Entscheide (Kopf): Sprache Stufe 3, zuhören nur nach einem Auslöser, «2× klatschen» ab Werk aus (Besitzer 15.11.2026); «läuft schon» ohne Popup (03.12.2026)
- Funktionen: `blinki_clap_listens`, `blinki_stt_path`, `blinki_stt_engine`, `blinki_stt_model_ok`, `blinki_stt_download`, `_bk_tmpdir`, `blinki_stt_pcm`, `blinki_cloud_stt`, `blinki_stt_upload`, `blinki_listen_block`, `blinki_listen`, `blinki_mic_feed`, `_blinki_listen_run`, `blinki_listen_busy`, `blinki_listen_stop`, `_blinki_soundevents_feed`, `qrk_make_param`, `qrk_what`, `blinki_state`, `_639zzzzk_blinki_z_sprache_routes`
- Routen: `/api/ki/stt (POST)`, `/api/ki/speech (POST)`
- Einstellungen: `blinki_clap`, `blinki_btn`, `blinki_cloud_stt`
- überschreibt: `SoundEvents.feed` (250); `blinki_state` (639zzzzk_blinki_y_mehr); `qrk_make_param` (639zzp); `qrk_what` (639zzp)
- wird überschrieben von: `SoundEvents.feed` → 639zzzzk_claude_sprache; `blinki_listen` → 639zzzzk_claude_sprache; `blinki_state` → 639zzzzk_blinki_zz_plaudern, 639zzzzk_blinki_zzz_steuern; `qrk_make_param` → 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_sprache … (4 Teile, zuletzt 639zzzzzzzl); `qrk_what` → 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_sprache … (4 Teile, zuletzt 639zzzzzzzl)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_blinki_z_sprache_routes`
- nutzt: 639zzzzk_blinki_y_cloud (_bk_cfg_model, blinki_cloud_fmt, blinki_cloud_ready, blinki_scrub); 250_klatschen_bluetooth_ton (SoundEvents, sound_play, tts_say); 639zzzzk_blinki_kern (blinki_dir, blinki_install, blinki_state); 639zzzzk_blinki_namen (stn_fix, stn_is_prompt, stn_prompt); 639zzp_qr_karten (qrk_make_param, qrk_what); 639zzzzk_blinki_web (blinki_page_state, blinki_say); 163a_status_led (led_flash); 639zzb_piper_stimme (piper_fetch) · +5 Teile
- genutzt von: 7 Teilen
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_zz_plaudern.py` · 204 Zeilen
«Blinki fragen» – 💬 Plaudern: Blinki beantwortet beliebige Fragen (nicht nur zu MoveEye), getippt oder gesprochen, mit kurzem Verlauf nur im Speicher.
- Einstieg (Kopf): _639zzzzk_blinki_zz_plaudern_routes() (ROUTE_HOOKS: /api/ki/new (POST)), blinki_chat_turns(), blinki_chat_add(), blinki_chat_forget()
- Entscheide (Kopf): Art «💬 Plaudern» auf /blinki, blinki_listen_mode ab Werk «plaudern» (Besitzer 16.11.2026)
- Funktionen: `blinki_chat_key`, `blinki_chat_turns`, `blinki_chat_add`, `blinki_chat_forget`, `_blinki_chat_sweep`, `blinki_chat_messages`, `blinki_messages_more`, `blinki_ask`, `blinki_answer`, `blinki_job_view`, `blinki_state`, `_639zzzzk_blinki_zz_plaudern_routes`
- Routen: `/api/ki/new (POST)`
- Einstellungen: `blinki_listen_mode`
- überschreibt: `blinki_answer` (639zzzzk_blinki_y_cloud); `blinki_ask` (639zzzzk_blinki_y_mehr); `blinki_job_view` (639zzzzk_blinki_y_mehr); `blinki_messages_more` (639zzzzk_blinki_y_mehr); `blinki_state` (639zzzzk_blinki_z_sprache)
- wird überschrieben von: `blinki_answer` → 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_zz_kosten; `blinki_ask` → 639zzzzk_blinki_zzz_steuern, 639zzzzk_claude_zz_kosten; `blinki_job_view` → 639zzzzk_blinki_zzz_steuern; `blinki_messages_more` → 639zzzzk_blinki_zzz_steuern; `blinki_state` → 639zzzzk_blinki_zzz_steuern
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_blinki_zz_plaudern_routes`
- nutzt: 639zzzzk_blinki_kern (blinki_answer, blinki_job_view, blinki_state); 639zzzzk_blinki_wissen (blinki_ask, blinki_engine_for); 639zzzzk_blinki_y_mehr (blinki_messages_more)
- genutzt von: 1 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/dateimanager_test.py`, `werkzeuge/ki_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_blinki_zzz_steuern.py` · 1699 Zeilen
«Blinki steuert MoveEye» – in einem Gespräch (Admin-QR-Karte «Gespräch» oder Knopf auf /blinki) darf Blinki Werkzeuge benutzen (Cloud mit Tool-Use); Rechte-Liste pro Aktion (frei · mit Rückfrage · Rückfrage + PIN · nie), Bestätigung nur mit der Formel «So sei es», Protokoll, Push, Status-LED «hört zu», Instruktionen und Kurzanleitung.
- Einstieg (Kopf): _639zzzzk_blinki_zzz_steuern_routes() (ROUTE_HOOKS: /api/ki/session (POST), /api/ki/steuern (POST), /blinki/steuern …), _pf_steuern() (PAGE_FILTERS), bks_phrase_say(), bks_confirm_ok(), bks_right()
- Entscheide (Kopf): «Steuern mit Worten» erlaubt, nur im Gespräch und nur für den Administrator (Besitzer 03.12.2026, nach Fragebogen)
- Funktionen: `bks_norm`, `bks_phrases`, `bks_confirm_ok`, `bks_phrase_valid`, `bks_settings`, `bks_set_groups`, `bks_choices`, `bks_val_text`, `bks_frame`, `_bks_b`, `bkt_status`, `bkt_battery`, `bkt_events`, `bkt_show`, `bkt_find`, `bkt_light`, `bkt_head`, `bkt_point`, `bkt_patrol`, `bkt_follow`, `bkt_protect_on`, `bkt_detect_on`, `bkt_photo`, `bkt_clip`, `bkt_mark`, `bkt_ack`, `bkt_siren`, `bkt_push`, `bkt_say`, `bkt_camera_off`, `bkt_protect_off`, `bkt_update`, `bkt_reboot`, `bkt_poweroff`, `bkt_set`, `bkt_describe`, `_bks_t`, `bks_aid`, `bks_right`, `bks_actions`, `bks_set_rights`, `bks_tools_model`, `bks_what`, `bks_alarm`, `bks_push`, `bks_wording`, `bks_exec`, `bks_idle`, `bks_busy`, `blinki_session_start`, `blinki_session_end`, `_bks_tick`, `bks_view`, `bks_job`, `bks_pin_in`, `bks_utter`, `bks_confirmed`, `bks_phrase_say`, `bks_system`, `bks_tool_msgs`, `bks_call`, `bks_turn`, `bks_offline`, `bks_cloud`, `bks_guide`, `bks_rights_view`, `bks_set_texts`, `blinki_ask`, `blinki_answer`, `blinki_messages_more`, `blinki_job_view`, `blinki_state`, `qrk_make_param`, `qrk_what`, `blinki_session_qr`, `_639zzzzk_blinki_zzz_steuern_routes`, `_pf_steuern`, `_bks_tk_more_bar`, `_help_bks`, `bks_selftest`
- Routen: `/api/ki/session (POST)`, `/api/ki/steuern (POST)`, `/blinki/steuern`, `/blinki/kann`
- Einstellungen: `blinki_rights`, `blinki_tools_text`, `blinki_tools_guide`, `blinki_ses_idle`, `blinki_confirm`
- überschreibt: `App._tk_more_bar` (639zzzzk_blinki_web); `blinki_answer` (639zzzzk_blinki_zz_plaudern); `blinki_ask` (639zzzzk_blinki_zz_plaudern); `blinki_job_view` (639zzzzk_blinki_zz_plaudern); `blinki_messages_more` (639zzzzk_blinki_zz_plaudern); `blinki_state` (639zzzzk_blinki_zz_plaudern); `qrk_make_param` (639zzzzk_blinki_z_sprache); `qrk_what` (639zzzzk_blinki_z_sprache)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzk_claude_chat, 639zzzzk_claude_zz_kosten … (6 Teile, zuletzt 639zzzzzzx); `bks_cloud` → 639zzzzk_claude_zz_kosten; `blinki_answer` → 639zzzzk_claude_zz_kosten; `blinki_ask` → 639zzzzk_claude_zz_kosten; `blinki_session_start` → 639zzzzk_claude_sprache; `qrk_make_param` → 639zzzzk_claude_sprache, 639zzzzzzw, 639zzzzzzzl; `qrk_what` → 639zzzzk_claude_sprache, 639zzzzzzw, 639zzzzzzzl
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_blinki_zzz_steuern_routes`, `PAGE_FILTERS` ← `_pf_steuern`
- nutzt: 135_schutz (protect_cancel_escalation, protect_disarm, protect_label, protect_level …); 639zzzzk_blinki_y_cloud (blinki_cloud_err, blinki_cloud_fmt, blinki_cloud_image, blinki_cloud_ready …); 639zzzzk_blinki_kern (blinki_answer, blinki_job_new, blinki_job_view, blinki_state); 639zzp_qr_karten (qrk_make_param, qrk_secret_hit, qrk_what); 639zzzzk_blinki_wissen (blinki_ask, blinki_messages, blinki_offline_ok); 639zzzzk_blinki_z_sprache (blinki_listen, blinki_listen_block, blinki_stt_engine); 020_einstellungen (move_camera, quick_photo); 030_zonen_anwesenheit_zeitplaene (set_text, text_choice_pairs) · +16 Teile
- genutzt von: 12 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/blinki_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/lange_seiten_klappen_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest`

### `639zzzzk_claude_chat.py` · 1098 Zeilen
«Chatten mit Claude» – ein normaler Chat mit dem Cloud-Dienst von Blinki (Adresse, Schlüssel, Format), getrennt von Blinki: ohne Werkzeuge, ohne MoveEye-Daten, mehrere Gespräche auf dem Gerät, nur Administrator.
- Einstieg (Kopf): _ra_639zzzzk_claude_chat() (ROLE_HOOKS), _639zzzzk_claude_chat_routes() (ROUTE_HOOKS: /claude, /claude/voll, /claude/voll.webmanifest …), _pf_cc() (PAGE_FILTERS), cc_call(), cc_ask(), cc_load(), Haken-Listen CC_SYSTEM_HOOKS (Zusatz-Systemtext) und CC_TK_MORE_HOOKS (Knöpfe im Pi-Fenster)
- Entscheide (Kopf): «Chatten mit Claude» eigener Bereich unter Mehr, getrennt von Blinki, nur Cloud (Besitzer 03.12.2026); Zeile in «Unterwegs» nach «Karte» (05.12.2026); Sprechmodus kurz, ohne Symbole / Ampel (Besitzer 12.12.2026)
- Funktionen: `cc_dir`, `_cc_write`, `_cc_index`, `_cc_meta`, `_cc_index_put`, `cc_list`, `cc_load`, `_cc_trim_pictures`, `cc_save`, `cc_clean_title`, `cc_new`, `cc_rename`, `cc_set_model`, `cc_delete`, `_cc_thumb`, `cc_files`, `_cc_user_parts`, `_cc_size`, `cc_messages`, `cc_cloud_ok`, `_cc_live_new`, `_cc_live_add`, `_cc_live`, `_cc_on_event`, `_cc_call_once`, `cc_system_hooks`, `cc_call`, `_cc_run`, `cc_ask`, `cc_job_view`, `cc_conv_view`, `cc_state`, `_ra_639zzzzk_claude_chat`, `_639zzzzk_claude_chat_routes`, `cc_full_page`, `cc_full_manifest_json`, `_pf_cc`, `_help_cc`, `_cc_tk_more_bar`, `cc_selftest`
- Routen: `/claude`, `/claude/voll`, `/claude/voll.webmanifest`, `/api/claude/state`, `/api/claude/job`, `/api/claude/ask (POST)`, `/api/claude/stop (POST)`, `/api/claude/conv (POST)`
- überschreibt: `App._tk_more_bar` (639zzzzk_blinki_zzz_steuern)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzk_claude_zz_kosten, 639zzzzk_claude_zzz_fuehrer … (5 Teile, zuletzt 639zzzzzzx); `_cc_call_once` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_y_internet, 639zzzzk_claude_zz_kosten; `_cc_on_event` → 639zzzzk_claude_zz_kosten; `cc_ask` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_z_regeln … (8 Teile, zuletzt 639zzzzk_claude_zzzzzzz_profile); `cc_call` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_y_internet … (11 Teile, zuletzt 639zzzzzzzzzzzzze); `cc_conv_view` → 639zzzzk_claude_x_vorschau, 639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zzzzzzz_profile; `cc_delete` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_z_regeln … (4 Teile, zuletzt 639zzzzk_claude_zzzz_video); `cc_job_view` → 639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zzzzzz_roboter; `cc_load` → 639zzzzk_claude_werkzeuge; `cc_messages` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_zz_gesicht; `cc_new` → 639zzzzk_claude_zzzzzzz_profile; `cc_state` → 639zzzzk_claude_sprache, 639zzzzk_claude_werkzeuge … (6 Teile, zuletzt 639zzzzzzzp)
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzk_claude_chat`, `ROUTE_HOOKS` ← `_639zzzzk_claude_chat_routes`, `PAGE_FILTERS` ← `_pf_cc`
- nutzt: 639zzzzk_blinki_y_cloud (_bk_cfg_model, blinki_cloud_err, blinki_cloud_fmt, blinki_cloud_reason …); 500_web_seitenbau (app_manifest, app_title, host_variant); 639zzzzk_blinki_kern (BlinkiEngineError, _blinki_stream); 639zzzb_klar (more_grouped)
- genutzt von: 21 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_chat_test.py`, `werkzeuge/claude_sprechmodus_test.py`, `werkzeuge/claude_vollbild_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `cc_selftest`

### `639zzzzk_claude_chat_seite.py` · 1138 Zeilen
«Chatten mit Claude» – die Web-Seite /claude (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP). Handy zuerst (390 px), am PC links die Gespräche. 📎 öffnet das Datei-Feld ohne Knopf daneben: mit Rucksack fragt 639zzzzr «Von diesem Gerät / Aus dem Rucksack». Markdown wird nur mit createElement / textContent gebaut (nie HTML aus der Antwort), Links nur http(s), keine fremden Bilder.
- Einstieg (Kopf): CLAUDE_CHAT_PAGE
- Entscheide (Kopf): Vollbild nur der Chat (Besitzer 05.12.2026); oberer Block zuklappbar, Eingabe in eigener Zeile (08.12.2026); aus dem Vollbild zurück ins; ⤒ / ⤓ rechts nur beim Blättern, 2 s (Besitzer 19.12.2026, Variante A, Codewort) Fenster von «Mehr» (09.12.2026); 🎙 mit «MoveEye-Lautsprecher» = Mikrofon am Gerät, ohne https Link auf die sichere Seite (Besitzer 12.12.2026)
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/claude_vollbild_zurueck_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern)

### `639zzzzk_claude_sprache.py` · 994 Zeilen
«Chatten mit Claude» per Sprache – am Gerät eine Sprach-Sitzung (Admin-QR-Karte «🤖 Gespräch mit Claude»: Mikrofon → Spracherkennung wie Blinki → Claude-Chat → Antwort mit Piper aus dem Lautsprecher → wieder zuhören), am Handy 🎙 im Chat und «Antwort vorlesen: aus / Handy / MoveEye-Lautsprecher». Unterbrechen mit «Alarm quittieren» oder 2× klatschen; Alarm hat Vorrang.
- Einstieg (Kopf): _639zzzzk_claude_sprache_routes() (ROUTE_HOOKS: /api/claude/say (POST), /api/claude/hush (POST), /api/claude/voice (POST)), ccv_block(), ccv_norm(), ccv_units()
- Entscheide (Kopf): «Chatten mit Claude» per Sprache, Sitzung nur durch den Administrator (Besitzer 03.12.2026); Sprechmodus: beim Vorlesen keine Emojis / Symbole, keine «Ampel:»-Zeile (Besitzer 12.12.2026)
- Funktionen: `ccv_norm`, `ccv_idle`, `ccv_speech_cut`, `ccv_symbols`, `ccv_clean`, `_ccv_closed`, `ccv_cut`, `ccv_line`, `_ccv_cells`, `ccv_table`, `ccv_pieces`, `ccv_units`, `ccv_block`, `_ccv_hush_own`, `claude_voice_cut`, `_ccv_ahead`, `ccv_say_job`, `ccv_say_text`, `ccv_clap_feed`, `_ccv_soundevents_feed`, `ccv_stt_ok`, `ccv_listen_once`, `claude_voice_start`, `claude_voice_end`, `claude_voice_qr`, `_ccv_wait_quiet`, `_ccv_loop`, `blinki_listen`, `blinki_session_start`, `qrk_make_param`, `qrk_what`, `ccv_view`, `cc_state`, `ccv_text_of`, `ccv_phone_piece`, `_639zzzzk_claude_sprache_routes`, `_help_ccv`, `ccv_selftest`
- Routen: `/api/claude/say (POST)`, `/api/claude/hush (POST)`, `/api/claude/voice (POST)`
- Einstellungen: `claude_voice_idle`
- überschreibt: `SoundEvents.feed` (639zzzzk_blinki_z_sprache); `blinki_listen` (639zzzzk_blinki_z_sprache); `blinki_session_start` (639zzzzk_blinki_zzz_steuern); `cc_state` (639zzzzk_claude_chat); `qrk_make_param` (639zzzzk_blinki_zzz_steuern); `qrk_what` (639zzzzk_blinki_zzz_steuern)
- wird überschrieben von: `cc_state` → 639zzzzk_claude_werkzeuge, 639zzzzk_claude_zz_gesicht … (5 Teile, zuletzt 639zzzzzzzp); `ccv_say_job` → 639zzzzk_claude_zzzzzz_roboter; `ccv_text_of` → 639zzzzk_claude_zzzzzz_roboter; `ccv_units` → 639zzzzk_claude_zz_gesicht; `qrk_make_param` → 639zzzzzzw, 639zzzzzzzl; `qrk_what` → 639zzzzzzw, 639zzzzzzzl
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_sprache_routes`
- nutzt: 639zzzzk_claude_chat (cc_ask, cc_cloud_ok, cc_load, cc_new …); 250_klatschen_bluetooth_ton (SoundEvents, out_selected, sound_stop, tts_make …); 639zzzzk_blinki_z_sprache (blinki_listen, blinki_listen_block, blinki_stt_engine, blinki_stt_pcm); 639zzb_piper_stimme (piper_ahead, piper_ahead_clear, piper_cache_path); 639zzp_qr_karten (qrk_make_param, qrk_what); 639zzzzk_blinki_kern (blinki_dir); 639zzzzk_blinki_y_cloud (blinki_cloud_ready); 639zzzzk_blinki_zzz_steuern (blinki_session_start)
- genutzt von: 7 Teilen
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/claude_sprache_test.py`, `werkzeuge/claude_sprechmodus_test.py`, `werkzeuge/claude_stimme_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccv_selftest`

### `639zzzzk_claude_werkzeuge.py` · 1758 Zeilen
«Chatten mit Claude» – Werkzeuge NUR für den Rucksack-Ordner «🤖 Claude» (auflisten, lesen, NEUE Dateien anlegen; überschreiben nur nach «So sei es», löschen nie) und Code-Ausführung in der Sandbox von Anthropic (nie auf dem Pi; Dateien hin über die Files API, Ergebnisse als neue Dateien in den Ordner).
- Einstieg (Kopf): _639zzzzk_claude_werkzeuge_routes() (ROUTE_HOOKS: /api/claude/tools (POST)), ccf_tool_defs(), ccf_view(), ccf_view_all() + Haken-Liste CC_VIEW_HOOKS, ccf_act(), Haken-Liste CC_TOOL_HOOKS (weitere Werkzeuge: ccf_hook_tools(), Ausführung am Ende von ccf_run_tool)
- Entscheide (Kopf): Ordner «🤖 Claude» im Rucksack und Werkzeuge für den Chat, nur Administrator (Besitzer 03.12.2026, Stufen 5 und 6)
- Funktionen: `ccf_on`, `ccx_on`, `ccf_mb`, `ccf_is_mine`, `ccf_folder`, `ccf_split`, `ccf_ensure`, `_ccf_mkdirs`, `ccf_mkdir`, `ccf_plan_move`, `ccf_do_move`, `ccf_plan_delete`, `ccf_do_delete`, `ccf_ask`, `ccf_ask_say`, `ccf_find`, `ccf_bin`, `ccf_usage`, `ccf_room`, `ccf_show`, `ccf_list`, `ccf_read`, `ccf_write`, `ccf_save_bytes`, `ccx_api`, `ccx_upload`, `ccx_delete`, `ccx_download`, `ccf_hook_tools`, `ccf_tool_defs`, `ccf_act`, `ccf_run_tool`, `_ccf_collector`, `ccf_think_ok`, `ccf_clean_blocks`, `ccf_clean_msgs`, `ccf_think_bound`, `ccf_drop_think`, `_ccx_fam`, `_ccx_is_res`, `_ccx_text`, `ccx_fix_msgs`, `ccx_fix_blocks`, `_ccx_add_assistant`, `_ccx_fams`, `ccx_missing_pair`, `ccx_refuses`, `_cc_call_once`, `cc_load`, `_ccf_code_acts`, `_ccf_fetch`, `_ccf_round`, `_ccf_unfinished`, `cc_call`, `ccf_acts_note`, `cc_messages`, `ccf_phrase_ok`, `ccf_local`, `ccf_confirm`, `cc_ask`, `cc_delete`, `tausch_list`, `_ccf_has_subs`, `ccf_nest`, `tausch_mkdir`, `tausch_rmdir`, `ccf_view`, `ccf_view_all`, `cc_state`, `_639zzzzk_claude_werkzeuge_routes`, `_help_ccf`, `ccf_selftest`
- Routen: `/api/claude/tools (POST)`
- Einstellungen: `claude_files_on`, `claude_files_mb`, `claude_file_mb`, `claude_code_on`
- überschreibt: `_cc_call_once` (639zzzzk_claude_chat); `cc_ask` (639zzzzk_claude_chat); `cc_call` (639zzzzk_claude_chat); `cc_delete` (639zzzzk_claude_chat); `cc_load` (639zzzzk_claude_chat); `cc_messages` (639zzzzk_claude_chat); `cc_state` (639zzzzk_claude_sprache); `tausch_list` (639zzzn); `tausch_mkdir` (639zzc); `tausch_rmdir` (639zzc)
- wird überschrieben von: `_cc_call_once` → 639zzzzk_claude_y_internet, 639zzzzk_claude_zz_kosten; `_ccf_code_acts` → 639zzzzk_claude_y_internet; `_ccf_collector` → 639zzzzk_claude_y_internet; `cc_ask` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zz_gesicht … (7 Teile, zuletzt 639zzzzk_claude_zzzzzzz_profile); `cc_call` → 639zzzzk_claude_y_internet, 639zzzzk_claude_z_regeln … (10 Teile, zuletzt 639zzzzzzzzzzzzze); `cc_delete` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_video; `cc_messages` → 639zzzzk_claude_zz_gesicht; `cc_state` → 639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zzz_modelle … (4 Teile, zuletzt 639zzzzzzzp); `ccf_acts_note` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack; `ccf_ensure` → 639zzzzk_claude_z_regeln; `ccf_run_tool` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zzz_steuern … (7 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_tool_defs` → 639zzzzk_claude_y_internet, 639zzzzk_claude_z_regeln … (8 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_view` → 639zzzzk_claude_y_internet, 639zzzzk_claude_z_regeln … (7 Teile, zuletzt 639zzzzk_claude_zzzzzzz_rucksack); `tausch_list` → 639zzzzzzzt_dateimanager; `tausch_mkdir` → 639zzzzzzzt_dateimanager; `tausch_rmdir` → 639zzzzzzzt_dateimanager
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_werkzeuge_routes`
- nutzt: 639zzc_datentausch (_tz_extra_room, _tz_folders_save, _tz_load, _tz_unique …); 639zzzzk_claude_chat (_cc_call_once, cc_ask, cc_call, cc_delete …); 639zzzzk_blinki_y_cloud (blinki_cloud_err, blinki_cloud_fmt, blinki_cloud_reason, blinki_cloud_refused …); 639zzzzk_blinki_zzz_steuern (bks_confirm_ok, bks_phrase_say); 639zzzzzzzp_pdf_einrichten (pdf_missing_note, pdf_which); 639zzzzk_blinki_kern (BlinkiEngineError); 639zzzzk_claude_sprache (ccv_norm); 639zzzzk_claude_y_internet (ccw_domains)
- genutzt von: 17 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/claude_regeln_test.py`, `werkzeuge/claude_vorschau_test.py`, `werkzeuge/claude_werkzeuge_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccf_selftest`

### `639zzzzk_claude_x_vorschau.py` · 271 Zeilen
«Chatten mit Claude» – Vorschau der Dateien im Chat (erzeugt, gelesen, angehängt) und eine grosse Ansicht mit «‹ Zurück» und «⬇ Herunterladen» statt des Download-Links, der im Fenster ein schwarzes Bild ohne Zurück zeigte. Nur Administrator, nur Dateien im Ordner «🤖 Claude» und eigene Anhänge, nie HTML / Skript aus einer Datei.
- Einstieg (Kopf): _639zzzzk_claude_x_vorschau_routes() (ROUTE_HOOKS: /api/claude/file, /api/claude/raw, /api/claude/att), ccp_kind(), ccp_file(), ccp_info()
- Entscheide (Kopf): Dateien von Claude in einer Ansicht über dem Chat öffnen, Vorschau direkt im Chat (Besitzer 03.12.2026)
- Funktionen: `ccp_kind`, `ccp_file`, `ccp_info`, `_ccp_headers`, `ccp_att`, `cc_conv_view`, `_639zzzzk_claude_x_vorschau_routes`, `_help_ccp`, `ccp_selftest`
- Routen: `/api/claude/file`, `/api/claude/raw`, `/api/claude/att`
- überschreibt: `cc_conv_view` (639zzzzk_claude_chat)
- wird überschrieben von: `cc_conv_view` → 639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zzzzzzz_profile
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_x_vorschau_routes`
- nutzt: 639zzc_datentausch (_tz_load, tausch_ext, tausch_type); 639zzzzk_claude_werkzeuge (ccf_bin, ccf_is_mine, ccf_on); 639zzzzk_claude_chat (cc_conv_view, cc_load)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_vorschau_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccp_selftest`

### `639zzzzk_claude_y_internet.py` · 388 Zeilen
«Chatten mit Claude» – Internetzugang über die Werkzeuge von Anthropic (web_search, web_fetch; sie laufen bei Anthropic, nie auf dem Pi): Schalter «Im Internet suchen» (ab Werk an, nur Format «Anthropic Messages»), höchstens N Suchen pro Frage, Sperrliste von Domains, Quellen unter der Antwort, Fehler in 5 Sprachen. Nur im Claude-Chat (Text und Sprache), nicht bei Blinki.
- Einstieg (Kopf): ccw_domains()
- Entscheide (Kopf): Websuche und Abrufen für den Chat (Besitzer 03.12.2026)
- Funktionen: `ccw_on`, `ccw_max`, `ccw_domains`, `ccw_blocked`, `ccw_tools`, `ccf_tool_defs`, `cc_call`, `_ccw_step`, `_cc_call_once`, `_ccf_collector`, `ccw_url_ok`, `_ccw_src`, `ccw_web_acts`, `_ccf_code_acts`, `ccf_view`, `_help_ccw`, `ccw_selftest`
- Einstellungen: `claude_web_on`, `claude_web_max`, `claude_web_block`
- überschreibt: `_cc_call_once` (639zzzzk_claude_werkzeuge); `_ccf_code_acts` (639zzzzk_claude_werkzeuge); `_ccf_collector` (639zzzzk_claude_werkzeuge); `cc_call` (639zzzzk_claude_werkzeuge); `ccf_tool_defs` (639zzzzk_claude_werkzeuge); `ccf_view` (639zzzzk_claude_werkzeuge)
- wird überschrieben von: `_cc_call_once` → 639zzzzk_claude_zz_kosten; `cc_call` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zzz_steuern … (9 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_tool_defs` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zzz_steuern … (7 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_view` → 639zzzzk_claude_z_regeln, 639zzzzk_claude_zzz_steuern … (6 Teile, zuletzt 639zzzzk_claude_zzzzzzz_rucksack)
- nutzt: 639zzzzk_claude_werkzeuge (_ccf_code_acts, _ccf_collector, ccf_act, ccf_tool_defs …); 639zzzzk_claude_chat (_cc_call_once, cc_call); 639zzzzk_blinki_kern (BlinkiEngineError); 639zzzzk_blinki_y_cloud (blinki_cloud_fmt)
- genutzt von: 1 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_internet_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccw_selftest`

### `639zzzzk_claude_z_regeln.py` · 745 Zeilen
«Chatten mit Claude» – Regeln und Erinnerungen (Ordner «🤖 Claude/📏 Regeln» und «🤖 Claude/🧠 Erinnerungen» im Rucksack, jedem Chat im Systemtext mitgegeben, als Daten markiert) und die MoveEye-Beschreibung (cci_doc, aus vorhandenen Quellen erzeugt; ab 21.12.2026 gelesen über «🔎 Wissen nachschlagen», knowledge_search mit section).
- Einstieg (Kopf): ccm_on(), ccm_collect()
- Entscheide (Kopf): Ordner «📏 Regeln» und «🧠 Erinnerungen» gehen als Daten in jede Anfrage (Besitzer, Fragebogen 04.12.2026); Werkzeug moveeye_info in «🔎 Wissen nachschlagen» (knowledge_search) aufgegangen, Inhalt bleibt (Besitzer 21.12.2026 «1a2ja»)
- Funktionen: `ccm_on`, `cci_on`, `ccm_ensure_dirs`, `ccm_names_rule`, `ccf_ensure`, `ccm_files`, `ccm_collect`, `_ccm_esc`, `ccm_system`, `ccm_view`, `ccm_target`, `ccm_ask`, `ccm_run`, `cci_lang`, `cci_md`, `_cci_help`, `_cci_tr`, `_cci_menus`, `_cci_settings`, `_cci_l`, `_cci_hardware`, `_cci_build`, `cci_doc`, `ccf_tool_defs`, `ccf_run_tool`, `cc_call`, `cc_ask`, `cc_delete`, `ccf_view`, `_help_ccm`, `ccm_selftest`
- Einstellungen: `claude_mem_on`, `claude_info_on`
- überschreibt: `cc_ask` (639zzzzk_claude_werkzeuge); `cc_call` (639zzzzk_claude_y_internet); `cc_delete` (639zzzzk_claude_werkzeuge); `ccf_ensure` (639zzzzk_claude_werkzeuge); `ccf_run_tool` (639zzzzk_claude_werkzeuge); `ccf_tool_defs` (639zzzzk_claude_y_internet); `ccf_view` (639zzzzk_claude_y_internet)
- wird überschrieben von: `cc_ask` → 639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zz_kosten … (6 Teile, zuletzt 639zzzzk_claude_zzzzzzz_profile); `cc_call` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_lesen … (8 Teile, zuletzt 639zzzzzzzzzzzzze); `cc_delete` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_video; `ccf_run_tool` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_lesen … (6 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_tool_defs` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_lesen … (6 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_view` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_lesen … (5 Teile, zuletzt 639zzzzk_claude_zzzzzzz_rucksack); `ccm_collect` → 639zzzzk_claude_zzzzzzz_profile
- nutzt: 639zzzzk_claude_werkzeuge (_ccf_mkdirs, ccf_act, ccf_bin, ccf_confirm …); 639zzc_datentausch (_tz_load, tausch_clean_name, tausch_delete, tausch_ext); 639zzzzk_claude_chat (cc_ask, cc_call, cc_delete); 639zzzzk_blinki_zzz_steuern (bks_phrase_say)
- genutzt von: 2 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_regeln_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccm_selftest`

### `639zzzzk_claude_zz_gesicht.py` · 721 Zeilen
«Chatten mit Claude» als sprechendes Gesicht (nur Handy / Browser): Umschalter 🙂 ⇄ 💬 im Chat-Kopf, Bildschirm-Roboter (v3: Rahmen, Bildschirm, Antennen-Lampe, Seitenlichter, Ober- / Unterlider, bewegliche Brauen), 19 Gefühle aus einer Wertetabelle (Claude wählt sie mit einer Markierung am Antwortanfang, MoveEye entfernt sie), weiche Übergänge, Blinzeln, Equalizer-Mund beim Sprechen, Untertitel.
- Einstieg (Kopf): _pf_ccg() (PAGE_FILTERS), ccg_mood(), ccg_split(), ccg_req_face()
- Entscheide (Kopf): Gesicht-Modus nur auf /claude, Vorschlag A (Besitzer 05.12.2026); v2 «menschlicher» (05.12.2026); neuer Roboterkopf ohne Wangen (08.12.2026); Untertitel aus = Kopf füllt den Bildschirm; Untertitel ohne Ampel / Emojis (Besitzer 12.12.2026)
- Funktionen: `ccg_mood`, `ccg_split`, `ccg_req_face`, `cc_messages`, `cc_ask`, `cc_job_view`, `cc_conv_view`, `ccv_units`, `cc_state`, `_pf_ccg`, `_help_ccg`, `ccg_selftest`
- überschreibt: `cc_ask` (639zzzzk_claude_z_regeln); `cc_conv_view` (639zzzzk_claude_x_vorschau); `cc_job_view` (639zzzzk_claude_chat); `cc_messages` (639zzzzk_claude_werkzeuge); `cc_state` (639zzzzk_claude_werkzeuge); `ccv_units` (639zzzzk_claude_sprache)
- wird überschrieben von: `cc_ask` → 639zzzzk_claude_zz_kosten, 639zzzzk_claude_zzz_steuern … (5 Teile, zuletzt 639zzzzk_claude_zzzzzzz_profile); `cc_conv_view` → 639zzzzk_claude_zzzzzzz_profile; `cc_job_view` → 639zzzzk_claude_zzzzzz_roboter; `cc_state` → 639zzzzk_claude_zzz_modelle, 639zzzzk_claude_zzzzzzz_profile, 639zzzzzzzp
- trägt ein: `PAGE_FILTERS` ← `_pf_ccg`
- nutzt: 639zzzzk_claude_chat (cc_ask, cc_conv_view, cc_job_view, cc_messages …); 639zzzzk_claude_sprache (ccv_block, ccv_units)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_gesicht_c_test.py`, `werkzeuge/claude_gesicht_test.py`, `werkzeuge/claude_sprechmodus_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccg_selftest`

### `639zzzzk_claude_zz_kosten.py` · 1207 Zeilen
Kostenkontrolle für die Cloud (Chatten mit Claude UND Blinki-Cloud, derselbe Schlüssel): Kosten jeder Antwort aus «usage» und einer Preistabelle, Monatsbudget mit Stichtag, Warnung bei 80 %, Sperre bei 0 mit einmaligem Übersteuern durch den Administrator, Seite /claude/kosten.
- Einstieg (Kopf): _639zzzzk_claude_zz_kosten_routes() (ROUTE_HOOKS: /claude/kosten, /api/cloud/kosten (POST)), _pf_ck() (PAGE_FILTERS), ck_blocked(), ck_out_msg(), ck_load()
- Entscheide (Kopf): Kosten jeder Antwort zählen (Besitzer 05.12.2026); Guthaben-Anzeige, 100 % = Budget pro Monat (Besitzer 07.12. / 08.12.2026); 5.7.0: bei 0 keine Sperre mehr – «aufgebraucht» anzeigen, weiterrechnen bis der Dienst stoppt, Betrag über dem Budget zeigen (Besitzer 19.12.2026, Codewort); Handy (≤ 760 px): 💰-Chip nur mit Prozentzahl, ohne kleinen Balken (Besitzer 20.12.2026)
- Funktionen: `ck_file`, `ck_load`, `ck_save`, `ck_parse_prices`, `ck_prices`, `ck_price_for`, `ck_cost`, `ck_period`, `ck_sum`, `ck_status`, `ck_blocked`, `ck_ovr_here`, `ck_take_override`, `ck_out_msg`, `ck_date`, `ck_push`, `ck_check_warn`, `ck_record`, `ck_usage_body`, `_ck_more`, `_ck_block`, `_ck_oa`, `_ck_collector`, `_blinki_stream`, `ck_local_confirm`, `cc_ask`, `_cc_on_event`, `_cc_call_once`, `blinki_cloud_ready`, `blinki_ask`, `blinki_job_new`, `blinki_answer`, `bks_cloud`, `blinki_page_state`, `ck_brief`, `ck_gauge`, `ck_history`, `ck_models_unpriced`, `ck_view`, `_ck_num`, `ck_set`, `ck_arm`, `ck_reason_tr`, `_639zzzzk_claude_zz_kosten_routes`, `_pf_ck`, `_ck_tk_more_bar`, `_help_ck`, `ck_selftest`
- Routen: `/claude/kosten`, `/api/cloud/kosten (POST)`
- Einstellungen: `cloud_budget_usd`, `cloud_budget_day`, `cloud_chf_rate`, `cloud_prices`, `cloud_ws_usd`, `cloud_cx_usd`
- überschreibt: `App._tk_more_bar` (639zzzzk_claude_chat); `_blinki_stream` (639zzzzk_blinki_kern); `_cc_call_once` (639zzzzk_claude_y_internet); `_cc_on_event` (639zzzzk_claude_chat); `bks_cloud` (639zzzzk_blinki_zzz_steuern); `blinki_answer` (639zzzzk_blinki_zzz_steuern); `blinki_ask` (639zzzzk_blinki_zzz_steuern); `blinki_cloud_ready` (639zzzzk_blinki_y_cloud); `blinki_job_new` (639zzzzk_blinki_kern); `blinki_page_state` (639zzzzk_blinki_web); `cc_ask` (639zzzzk_claude_zz_gesicht)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzk_claude_zzz_fuehrer, 639zzzzv_vorlesen … (4 Teile, zuletzt 639zzzzzzx); `cc_ask` → 639zzzzk_claude_zzz_steuern, 639zzzzk_claude_zzzz_video … (4 Teile, zuletzt 639zzzzk_claude_zzzzzzz_profile)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zz_kosten_routes`, `PAGE_FILTERS` ← `_pf_ck`
- nutzt: 639zzzzk_blinki_kern (BlinkiEngineError, _blinki_stream, blinki_answer, blinki_job_new); 639zzzzk_claude_chat (_cc_call_once, _cc_on_event, cc_ask, cc_cloud_ok); 130_scharf_profile_modi (arm); 639zzzzk_blinki_web (blinki_page_state); 639zzzzk_blinki_wissen (blinki_ask); 639zzzzk_blinki_y_cloud (blinki_cloud_ready); 639zzzzk_blinki_zzz_steuern (bks_cloud); 639zzzzk_claude_werkzeuge (ccf_phrase_ok)
- genutzt von: 7 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_guthaben_test.py`, `werkzeuge/claude_kosten_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ck_selftest`

### `639zzzzk_claude_zzz_fuehrer.py` · 1305 Zeilen
«Claude-Führer» 🤖 – schwebender Knopf auf jeder Web-Seite (nur Administrator, nur mit Cloud), kleines verschiebbares Fenster: Claude sucht in der Menü-Landkarte und zeigt den Weg (Seite öffnen, Gruppe aufklappen, Element hervorheben, «Weiter ›») oder stellt eine Einstellung ein (Rechteliste von Blinki + «So sei es»).
- Einstieg (Kopf): _pf_fue() (PAGE_FILTERS), _639zzzzk_claude_zzz_fuehrer_routes() (ROUTE_HOOKS: /fuehrer/ui.js, /api/fuehrer/state, /api/fuehrer/ask (POST) …), fue_ready(), fue_may(), fue_phrase()
- Entscheide (Kopf): Eigenes Claude-Fenster zusätzlich zu Blinki, nur Administrator, überall ein × (Besitzer, Fragebogen 05.12.2026)
- Funktionen: `fue_ready`, `fue_may`, `fue_phrase`, `_fue_norm`, `_fue_clean`, `fue_sections`, `fue_sec_title`, `fue_pages`, `fue_settings`, `fue_index`, `fue_can_set`, `_fue_val`, `fue_search`, `fue_overview`, `fue_target`, `fue_plan_set`, `fue_do_set`, `fue_tool_defs`, `fue_run_tool`, `_fue_once`, `fue_loop`, `_fue_run`, `_fue_job`, `fue_ask`, `fue_job_view`, `fue_ui_js`, `fue_show_js`, `_pf_fue`, `_639zzzzk_claude_zzz_fuehrer_routes`, `fue_switch`, `_help_fue`, `_fue_tk_more_bar`, `fue_selftest`
- Routen: `/fuehrer/ui.js`, `/api/fuehrer/state`, `/api/fuehrer/ask (POST)`, `/api/fuehrer/job`, `/api/fuehrer/stop (POST)`, `/api/fuehrer/hide (POST)`, `/api/fuehrer/show (POST)`
- Einstellungen: `fuehrer_on`, `fuehrer_model`
- überschreibt: `App._tk_more_bar` (639zzzzk_claude_zz_kosten)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzv_vorlesen, 639zzzzzzf, 639zzzzzzx
- trägt ein: `PAGE_FILTERS` ← `_pf_fue`, `ROUTE_HOOKS` ← `_639zzzzk_claude_zzz_fuehrer_routes`
- nutzt: 639zzzzk_blinki_zzz_steuern (_bks_b, bks_choices, bks_confirm_ok, bks_norm …); 639zzzzk_blinki_y_cloud (blinki_cloud_err, blinki_cloud_fmt, blinki_cloud_refused, blinki_scrub); 639zzzzk_claude_chat (_cc_call_once, _cc_on_event, cc_cloud_ok); 639zzzzk_claude_werkzeuge (_ccf_collector, ccf_clean_blocks); 639zzzzk_claude_zz_kosten (ck_blocked, ck_out_msg); 030_zonen_anwesenheit_zeitplaene (set_text); 540_web_anleitung_aufnahmen (set_cfg); 639zzzzk_blinki_kern (BlinkiEngineError) · +1 Teile
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_fuehrer_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `fue_selftest`

### `639zzzzk_claude_zzz_modelle.py` · 249 Zeilen
«Chatten mit Claude» – Modell aus einer Liste wählen statt eintippen: die Modelle des Dienstes (GET /v1/models, 24 h gemerkt) mit Preis aus der Kostentabelle und ob Code / Internet geht; «Anderes …» für eine eigene Eingabe.
- Einstieg (Kopf): ccml_file(), ccml_sig(), ccml_load()
- Entscheide (Kopf): Modell-Auswahlliste statt Textfeld, Liste vom Dienst, nie der Schlüssel gespeichert (Besitzer 05.12.2026)
- Funktionen: `ccml_file`, `ccml_sig`, `ccml_load`, `ccml_save`, `ccml_fetch`, `_ccml_run`, `ccml_cached`, `ccml_name`, `_ccml_num`, `ccml_entry`, `ccml_view`, `cc_state`, `_help_ccml`, `ccml_selftest`
- überschreibt: `cc_state` (639zzzzk_claude_zz_gesicht)
- wird überschrieben von: `cc_state` → 639zzzzk_claude_zzzzzzz_profile, 639zzzzzzzp
- nutzt: 639zzzzk_blinki_y_cloud (_bk_cfg_model, blinki_cloud_fmt, blinki_scrub); 639zzzzk_claude_chat (cc_cloud_ok, cc_state); 639zzzzk_claude_zz_kosten (ck_price_for, ck_prices)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_modelle_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccml_selftest`

### `639zzzzk_claude_zzz_steuern.py` · 1092 Zeilen
«Chatten mit Claude» – Werkzeuge für MoveEye selbst: 📷 Kamerabild (nur auf ausdrückliche Frage), 🎞 Aufnahmen durchsuchen (Vorschaubilder nur mit Schalter, ab Werk aus), ⏰ Erinnerungen als Push, 📻 Radio, 🔦 MoveEye steuern über die Rechte-Liste von Blinki mit «So sei es».
- Einstieg (Kopf): _639zzzzk_claude_zzz_steuern_routes() (ROUTE_HOOKS: /api/claude/pin (POST)), ccs_act(), ccs_dt()
- Entscheide (Kopf): Kamerabild nur, wenn die aktuelle Nachricht des Administrators ausdrücklich danach fragt (Besitzer, Fragebogen 05.12.2026, freigegeben 06.12.2026)
- Funktionen: `ccs_on`, `ccs_act`, `ccs_tainted`, `ccs_jpeg`, `ccs_question`, `ccs_asked_to_see`, `ccs_camera`, `ccs_dt`, `ccs_zone_times`, `ccs_rec_list`, `ccs_rec_search`, `ccs_rec_picture`, `ccs_rem_file`, `ccs_rem_load`, `ccs_rem_save`, `ccs_push`, `ccs_rem_due`, `_ccs_tick`, `ccs_rem_start`, `ccs_when`, `ccs_rem_add`, `ccs_rem_list`, `ccs_radio`, `ccs_ctl_names`, `ccs_ctl_defs`, `ccs_exec`, `ccs_x`, `ccs_ctl`, `ccs_tool_list`, `ccf_tool_defs`, `ccf_run_tool`, `cc_call`, `ccs_confirm`, `cc_ask`, `cc_delete`, `ccs_pin`, `ccf_acts_note`, `ccf_view`, `_639zzzzk_claude_zzz_steuern_routes`, `_help_ccs`, `ccs_selftest`
- Routen: `/api/claude/pin (POST)`
- Einstellungen: `claude_cam_on`, `claude_rec_on`, `claude_rec_pics`, `claude_remind_on`, `claude_radio_on`, `claude_ctl_on`
- überschreibt: `cc_ask` (639zzzzk_claude_zz_kosten); `cc_call` (639zzzzk_claude_z_regeln); `cc_delete` (639zzzzk_claude_z_regeln); `ccf_acts_note` (639zzzzk_claude_werkzeuge); `ccf_run_tool` (639zzzzk_claude_z_regeln); `ccf_tool_defs` (639zzzzk_claude_z_regeln); `ccf_view` (639zzzzk_claude_z_regeln)
- wird überschrieben von: `cc_ask` → 639zzzzk_claude_zzzz_video, 639zzzzk_claude_zzzzzz_roboter, 639zzzzk_claude_zzzzzzz_profile; `cc_call` → 639zzzzk_claude_zzzz_lesen, 639zzzzk_claude_zzzz_video … (7 Teile, zuletzt 639zzzzzzzzzzzzze); `cc_delete` → 639zzzzk_claude_zzzz_video; `ccf_acts_note` → 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack; `ccf_run_tool` → 639zzzzk_claude_zzzz_lesen, 639zzzzk_claude_zzzz_video … (5 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_tool_defs` → 639zzzzk_claude_zzzz_lesen, 639zzzzk_claude_zzzz_video … (5 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_view` → 639zzzzk_claude_zzzz_lesen, 639zzzzk_claude_zzzz_video … (4 Teile, zuletzt 639zzzzk_claude_zzzzzzz_rucksack); `ccs_confirm` → 639zzzzzzzzzzzzze
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zzz_steuern_routes`
- nutzt: 639zzzzk_claude_werkzeuge (ccf_act, ccf_acts_note, ccf_confirm, ccf_local …); 639zzzzk_blinki_zzz_steuern (bks_aid, bks_alarm, bks_phrase_say, bks_right …); 639zzzzd_radio (radio_list, radio_play, radio_station, radio_stop); 639zzzzk_claude_chat (cc_ask, cc_call, cc_delete, cc_load); 639zzzzk_blinki_y_cloud (blinki_cloud_fmt, blinki_cloud_image, blinki_scrub); 390_protokoll_bedienermodus (log_dir, log_lines); 430_pdf_bericht (list_recordings, rec_path); 090_system_fern_sichtungen (sight_load) · +4 Teile
- genutzt von: 5 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccs_selftest`

### `639zzzzk_claude_zzzz_lesen.py` · 662 Zeilen
«Chatten mit Claude» – Werkzeuge «nur lesen»: 📜 Protokoll / Alarme, 🌦 Almanach / Wetter, 🗺 Karte / Touren / Wanderzeit, 🩺 Selbstdiagnose, 🎒 Rucksack «Für alle» (Liste, Text, PDF). Je ein Schalter unter ⚙️ Werkzeuge (ab Werk an).
- Einstieg (Kopf): ccl_pack_ok(), ccl_file_text()
- Entscheide (Kopf): Nur-lesen-Werkzeuge (Protokoll, Almanach …), Auftrag «2026-12-06_nur-lesen-werkzeuge» (freigegeben vom Besitzer); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026)
- Funktionen: `ccl_on`, `ccl_pack_ok`, `ccl_names`, `ccl_clean`, `ccl_int`, `ccl_log_lines`, `ccl_log`, `ccl_alm`, `ccl_map`, `ccl_tour_ok`, `ccl_tours`, `ccl_hike`, `ccl_diag`, `ccl_pack_list`, `ccl_file_text`, `ccl_pack_read`, `ccl_tool_list`, `ccf_tool_defs`, `ccf_run_tool`, `cc_call`, `ccf_view`, `_help_ccl`, `ccl_selftest`
- Einstellungen: `claude_log_on`, `claude_alm_on`, `claude_map_on`, `claude_diag_on`, `claude_pack_on`
- überschreibt: `cc_call` (639zzzzk_claude_zzz_steuern); `ccf_run_tool` (639zzzzk_claude_zzz_steuern); `ccf_tool_defs` (639zzzzk_claude_zzz_steuern); `ccf_view` (639zzzzk_claude_zzz_steuern)
- wird überschrieben von: `cc_call` → 639zzzzk_claude_zzzz_video, 639zzzzk_claude_zzzzz_zeigen … (6 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_run_tool` → 639zzzzk_claude_zzzz_video, 639zzzzk_claude_zzzzz_zeigen … (4 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_tool_defs` → 639zzzzk_claude_zzzz_video, 639zzzzk_claude_zzzzz_zeigen … (4 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_view` → 639zzzzk_claude_zzzz_video, 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack; `ccl_pack_ok` → 639zzzzk_claude_zzzzzzz_rucksack
- nutzt: 639zzx_karten_touren (kt_fmt_min, kt_hike_minutes, kt_load, kt_round5 …); 639zzzzk_claude_werkzeuge (ccf_bin, ccf_run_tool, ccf_tool_defs, ccf_view); 060_sicherung_schutz_klima (moon_phase, weather_day, wmo_text); 639zzt_almanach_plus (_alm_hm, alm_nacht, alm_wetter); 390_protokoll_bedienermodus (log_dir, log_lines); 639zzc_datentausch (_tz_load, tausch_ext); 639zzq_offline_karten (kq_on, kq_search); 639zzzzk_claude_zzz_steuern (ccs_act, ccs_dt) · +7 Teile
- genutzt von: 1 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_lesen_test.py`, `werkzeuge/claude_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccl_selftest`

### `639zzzzk_claude_zzzz_video.py` · 281 Zeilen
«Chatten mit Claude» – Werkzeug «🎬 Videos starten» (video_starten): Liste «Bereits gemacht» lesen, Themen vorschlagen und nach der Formel («So sei es») ein Video beim Workflow video.yml starten (Funktionen aus Teil 639zzzzzzzzw).
- Einstieg (Kopf): ccvs_on(), ccvs_ready(), ccvs_act()
- Entscheide (Kopf): Video starten erst nach der Formel in der nächsten Nachricht (Besitzer 06.12.2026, «2026-12-06_video-starten»)
- Funktionen: `ccvs_on`, `ccvs_ready`, `ccvs_act`, `ccvs_why`, `ccvs_budget`, `ccvs_what`, `ccvs_phrase`, `ccvs_run`, `ccf_tool_defs`, `ccf_run_tool`, `cc_call`, `cc_ask`, `cc_delete`, `ccf_view`, `_help_ccvs`, `ccvs_selftest`
- Einstellungen: `claude_video_on`
- überschreibt: `cc_ask` (639zzzzk_claude_zzz_steuern); `cc_call` (639zzzzk_claude_zzzz_lesen); `cc_delete` (639zzzzk_claude_zzz_steuern); `ccf_run_tool` (639zzzzk_claude_zzzz_lesen); `ccf_tool_defs` (639zzzzk_claude_zzzz_lesen); `ccf_view` (639zzzzk_claude_zzzz_lesen)
- wird überschrieben von: `cc_ask` → 639zzzzk_claude_zzzzzz_roboter, 639zzzzk_claude_zzzzzzz_profile; `cc_call` → 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzz_roboter … (5 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_run_tool` → 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze; `ccf_tool_defs` → 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze; `ccf_view` → 639zzzzk_claude_zzzzz_zeigen, 639zzzzk_claude_zzzzzzz_rucksack
- nutzt: 639zzzzzzzzw_video_starten (vs_can_read, vs_can_start, vs_check_input, vs_list_get …); 639zzzzk_claude_werkzeuge (ccf_act, ccf_local, ccf_phrase_ok, ccf_run_tool …); 639zzzzk_claude_chat (cc_ask, cc_call, cc_delete); 639zzzzzzzzv_videos_holen (_vh_t, vh_repo); 639zzzzk_blinki_zzz_steuern (bks_phrase_say)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccvs_selftest`

### `639zzzzk_claude_zzzzz_zeigen.py` · 920 Zeilen
«Chatten mit Claude» – Werkzeuge «🖼 Zeigen» (show_media: Bilder und Videos aus dem Rucksack – auch «Für alle» und «🤖 Claude» –, aus den Aufnahmen und das aktuelle Kamerabild direkt im Chat, eines gross oder bis 6 als Kacheln) und «📋 Fragebogen-Karte» (question_card: ankündigen mit «Los / Noch nicht», Runden mit höchstens 4 Fragen und 2–4 Möglichkeiten, Schlussfrage ✅ / ❌ / ✏️; die Antworten gehen…
- Einstieg (Kopf): _639zzzzk_claude_zzzzz_zeigen_routes() (ROUTE_HOOKS: /api/claude/form (POST)), _pf_ccz() (PAGE_FILTERS), ccz_on(), ccq_forms(), ccq_answer()
- Entscheide (Kopf): Bilder aus Rucksack und Aufnahmen im Chat zeigen, nur über die bestehenden geschützten Adressen (Besitzer, Fragebogen 07.12.2026)
- Funktionen: `ccz_on`, `_ccz_clean`, `ccz_bp_ok`, `ccz_bp_kind`, `ccz_bp_media`, `ccz_bp_path`, `_ccz_norm`, `ccz_bp_item`, `ccz_rec_ok`, `ccz_rec_item`, `ccz_cam_item`, `ccz_resolve`, `ccz_find`, `ccz_show`, `ccz_run`, `ccq_forms`, `ccq_go`, `_ccq_int`, `ccq_build`, `ccq_note`, `ccq_run`, `ccq_answer`, `ccq_mark`, `ccz_tool_list`, `ccf_tool_defs`, `ccf_run_tool`, `cc_call`, `ccf_acts_note`, `ccf_view`, `_639zzzzk_claude_zzzzz_zeigen_routes`, `_pf_ccz`, `_help_ccz`, `ccz_selftest`
- Routen: `/api/claude/form (POST)`
- Einstellungen: `claude_show_on`, `claude_form_on`
- überschreibt: `cc_call` (639zzzzk_claude_zzzz_video); `ccf_acts_note` (639zzzzk_claude_zzz_steuern); `ccf_run_tool` (639zzzzk_claude_zzzz_video); `ccf_tool_defs` (639zzzzk_claude_zzzz_video); `ccf_view` (639zzzzk_claude_zzzz_video)
- wird überschrieben von: `cc_call` → 639zzzzk_claude_zzzzzz_roboter, 639zzzzk_claude_zzzzzzz_profile … (4 Teile, zuletzt 639zzzzzzzzzzzzze); `ccf_acts_note` → 639zzzzk_claude_zzzzzzz_rucksack; `ccf_run_tool` → 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze; `ccf_tool_defs` → 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze; `ccf_view` → 639zzzzk_claude_zzzzzzz_rucksack
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zzzzz_zeigen_routes`, `PAGE_FILTERS` ← `_pf_ccz`
- nutzt: 639zzzzk_claude_chat (cc_ask, cc_call, cc_job_view, cc_list …); 639zzzzk_claude_werkzeuge (ccf_act, ccf_acts_note, ccf_run_tool, ccf_tool_defs …); 639zzc_datentausch (_tz_load, tausch_ext, tausch_type); 430_pdf_bericht (list_recordings, rec_path)
- genutzt von: 1 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_steuern_test.py`, `werkzeuge/claude_zeigen_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccz_selftest`

### `639zzzzk_claude_zzzzzz_roboter.py` · 726 Zeilen
«Claude als Gesicht» (Roboter) mit den Werkzeugen «🖼 Zeigen» und «📋 Fragebogen-Karte»: Bilder / Videos und Karten erscheinen in Anordnung C (Handy hoch: Kopf klein links oben, Untertitel als Sprechblase daneben, Inhalt darunter; quer / PC: Inhalt rechts), der Roboter liest die Karte vor (Ankündigung, Fragen, Möglichkeiten) und versteht gesprochene Antworten («Los», «die erste», «eins und drei», «…
- Einstieg (Kopf): _pf_ccr() (PAGE_FILTERS), ccr_norm(), ccr_pick(), ccr_segments()
- Entscheide (Kopf): Bilder im Gesicht-Modus zeigen (Besitzer, Fragebogen 07.12.2026); Anordnung C immer, keine eigene 🎙 (Besitzer 09.12.2026); Untertitel aus: Kopf gross, mit Bild halb-halb (Besitzer 12.12.2026)
- Funktionen: `ccr_norm`, `_ccr_nums`, `ccr_pick`, `ccr_segments`, `ccr_round`, `ccr_go`, `ccr_final`, `ccr_answer`, `ccr_why_text`, `_ccr_dot`, `ccr_speech`, `ccr_face_job`, `ccr_job_speech`, `ccr_open_card`, `ccr_req`, `ccr_unmark`, `ccr_voice`, `cc_ask`, `cc_call`, `cc_job_view`, `ccv_text_of`, `ccv_say_job`, `_pf_ccr`, `_help_ccr`, `ccr_selftest`
- überschreibt: `cc_ask` (639zzzzk_claude_zzzz_video); `cc_call` (639zzzzk_claude_zzzzz_zeigen); `cc_job_view` (639zzzzk_claude_zz_gesicht); `ccv_say_job` (639zzzzk_claude_sprache); `ccv_text_of` (639zzzzk_claude_sprache)
- wird überschrieben von: `cc_ask` → 639zzzzk_claude_zzzzzzz_profile; `cc_call` → 639zzzzk_claude_zzzzzzz_profile, 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze
- trägt ein: `PAGE_FILTERS` ← `_pf_ccr`
- nutzt: 639zzzzk_claude_chat (cc_ask, cc_call, cc_job_view, cc_load …); 639zzzzk_claude_zzzzz_zeigen (_ccz_clean, ccq_answer, ccq_forms, ccq_mark …); 639zzzzk_claude_sprache (ccv_block, ccv_say_job, ccv_text_of); 639zzzzk_claude_werkzeuge (ccf_local)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_gesicht_c_test.py`, `werkzeuge/claude_roboter_test.py`, `werkzeuge/claude_sprechmodus_test.py`, `werkzeuge/claude_zeigen_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccr_selftest`

### `639zzzzk_claude_zzzzzzz_profile.py` · 529 Zeilen
«Chatten mit Claude» – Profile (Regeltext + Modell + Stimme / Tempo) als .md-Dateien im Rucksack «🤖 Claude/📏 Regeln/Profile», Wahl pro Gespräch, drei Profile ab Werk.
- Einstieg (Kopf): _639zzzzk_claude_zzzzzzz_profile_routes() (ROUTE_HOOKS: /api/claude/profile (POST)), ccpf_file(), ccpf_memo(), ccpf_memo_set()
- Entscheide (Kopf): Profile = Regeltext + Modell + Stimme / Tempo, als Datei im Rucksack (Besitzer 08.12.2026)
- Funktionen: `ccpf_file`, `ccpf_memo`, `ccpf_memo_set`, `ccpf_last`, `ccpf_parse`, `ccpf_text`, `ccpf_folder`, `ccpf_ensure`, `ccpf_files`, `ccpf_read`, `ccpf_list`, `ccpf_get`, `ccpf_view`, `ccpf_clean`, `ccpf_set`, `ccpf_req`, `cc_new`, `cc_ask`, `ccm_collect`, `cc_call`, `cc_conv_view`, `cc_state`, `_639zzzzk_claude_zzzzzzz_profile_routes`, `_help_ccpf`, `ccpf_selftest`
- Routen: `/api/claude/profile (POST)`
- Einstellungen: `modell`, `model`, `modello`, `stimme`, `voice`, `voix`, `voce`, `vusch`, `vorlesen`, `tempo`, `speed`, `vitesse`, `sveltezza`
- überschreibt: `cc_ask` (639zzzzk_claude_zzzzzz_roboter); `cc_call` (639zzzzk_claude_zzzzzz_roboter); `cc_conv_view` (639zzzzk_claude_zz_gesicht); `cc_new` (639zzzzk_claude_chat); `cc_state` (639zzzzk_claude_zzz_modelle); `ccm_collect` (639zzzzk_claude_z_regeln)
- wird überschrieben von: `cc_call` → 639zzzzk_claude_zzzzzzz_rucksack, 639zzzzzzzzzzzzze; `cc_state` → 639zzzzzzzp
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zzzzzzz_profile_routes`
- nutzt: 639zzzzk_claude_chat (cc_ask, cc_call, cc_conv_view, cc_load …); 639zzzzk_claude_werkzeuge (ccf_bin, ccf_ensure, ccf_folder, ccf_on …); 639zzc_datentausch (_tz_load, tausch_ext); 639zzzzk_claude_z_regeln (ccm_collect, ccm_on); 639zzzzk_blinki_y_cloud (_bk_cfg_model)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_profile_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccpf_selftest`

### `639zzzzk_claude_zzzzzzz_rucksack.py` · 1037 Zeilen
«Chatten mit Claude» – Zugriff auf den GANZEN Digitalen Rucksack: lesen (auflisten, Dateien lesen, suchen – auch private Dateien und die anderer Benutzer, Packlisten) und Schreiben überall erst nach «✅ Ja» des Administrators auf einer Karte im Chat; löschen nie. Schalter «Zugriff auf ganzen Rucksack» (claude_pack_all, ab Werk an).
- Einstieg (Kopf): _639zzzzk_claude_zzzzzzz_rucksack_routes() (ROUTE_HOOKS: /api/claude/rucksack (POST)), _pf_ccb() (PAGE_FILTERS), ccb_on(), ccb_parse(), ccb_show()
- Entscheide (Kopf): Claude sieht den ganzen Rucksack, Schalter claude_pack_all ab Werk an, nur Administrator (Besitzer 08.12.2026); Symbol 🎒 für den Rucksack, 📋 für die Packlisten (Besitzer 20.12.2026) – Pfad «📋 Packlisten/…», «🎒 Packlisten/…» gilt weiter
- Funktionen: `ccb_on`, `ccb_parse`, `ccb_show`, `_ccb_folders`, `ccb_resolve`, `ccb_by_id`, `ccb_pack_lists`, `ccb_pack_name`, `ccb_pack_find`, `ccb_pack_text`, `ccb_secret_values`, `ccb_clean`, `ccb_settings_like`, `_ccb_when`, `_ccb_line`, `ccb_list`, `ccb_text_of`, `ccb_image`, `ccb_read`, `_ccb_words`, `ccb_search`, `ccb_owner_name`, `ccb_plan`, `ccb_propose`, `ccb_do`, `ccb_cards`, `ccb_answer`, `ccf_tool_defs`, `ccl_pack_ok`, `ccf_run_tool`, `cc_call`, `ccf_acts_note`, `ccf_view`, `_639zzzzk_claude_zzzzzzz_rucksack_routes`, `_pf_ccb`, `_help_ccb`, `ccb_selftest`
- Routen: `/api/claude/rucksack (POST)`
- Einstellungen: `claude_pack_all`
- überschreibt: `cc_call` (639zzzzk_claude_zzzzzzz_profile); `ccf_acts_note` (639zzzzk_claude_zzzzz_zeigen); `ccf_run_tool` (639zzzzk_claude_zzzzz_zeigen); `ccf_tool_defs` (639zzzzk_claude_zzzzz_zeigen); `ccf_view` (639zzzzk_claude_zzzzz_zeigen); `ccl_pack_ok` (639zzzzk_claude_zzzz_lesen)
- wird überschrieben von: `cc_call` → 639zzzzzzzzzzzzze; `ccf_run_tool` → 639zzzzzzzzzzzzze; `ccf_tool_defs` → 639zzzzzzzzzzzzze
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zzzzzzz_rucksack_routes`, `PAGE_FILTERS` ← `_pf_ccb`
- nutzt: 639zzc_datentausch (_tz_extra_room, _tz_load, _tz_write_json, tausch_blocked …); 639zzzzk_claude_werkzeuge (ccf_act, ccf_acts_note, ccf_bin, ccf_is_mine …); 639zzzzk_claude_chat (cc_call, cc_load, cc_save); 639zzw_packlisten (pl_export_csv, pl_load); 639zzzzk_claude_zzzz_lesen (ccl_file_text, ccl_pack_ok); 040_speichern_passwort (user_get); 300_werkzeuge_simulator3d (_scrub_text); 639zzf_bildkopf (img_head_ok) · +2 Teile
- Themen (CI): blinki, programm, rucksack
- Tests: `werkzeuge/claude_lesen_test.py`, `werkzeuge/claude_rucksack_test.py`, `werkzeuge/claude_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccb_selftest`

### `639zzzzk_claude_zzzzzzzz_boxmikro.py` · 410 Zeilen
«Chatten mit Claude» – Mikrofon am Gerät: geht das Vorlesen über den MoveEye-Lautsprecher (Bluetooth-Box oder Lautsprecher am Pi), nimmt 🎙 das Mikrofon der Box (nur während der Aufnahme Freisprechen / HFP, danach zurück auf guten Klang / A2DP), sonst das USB-Mikrofon; dazu die Anleitung für Untertitel aus (Kopf gross) und den Sprechmodus.
- Einstieg (Kopf): _639zzzzk_claude_zzzzzzzz_boxmikro_routes() (ROUTE_HOOKS: /api/claude/boxmic (POST)), ccbm_start(), ccbm_stop(), ccbm_card()
- Entscheide (Kopf): Box-Mikrofon nur beim Sprechen (HFP während der Aufnahme, danach A2DP), Rückfall USB-Mikrofon; Untertitel aus = Kopf füllt den Bildschirm, mit Bild halb-halb; Sprechmodus kurz, ohne Symbole / Ampel (Besitzer 12.12.2026)
- Funktionen: `ccbm_bt_mac`, `ccbm_card`, `ccbm_hfp`, `ccbm_source`, `ccbm_profile`, `_ccbm_back`, `_ccbm_read`, `_ccbm_usb`, `_ccbm_guard`, `_ccbm_end`, `ccbm_start`, `ccbm_stop`, `_639zzzzk_claude_zzzzzzzz_boxmikro_routes`, `_help_ccbm`, `ccbm_selftest`
- Routen: `/api/claude/boxmic (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzk_claude_zzzzzzzz_boxmikro_routes`
- nutzt: 639zzzzk_blinki_z_sprache (blinki_listen_block, blinki_stt_pcm); 639zzzzk_claude_sprache (ccv_stt_ok, claude_voice_cut); 110_netz_wlan (_run)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_sprechmodus_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ccbm_selftest`

### `639zzzzk_claude_zzzzzzzzz_wissen.py` · 402 Zeilen
«Chatten mit Claude» – Knopf «↗ claude.ai» oben im Chat (öffnet claude.ai mit den Chats des Besitzers in einem neuen Tab bzw. in der Claude-App; Pi-Fenster: Browser) und Schalter «📚 Projektwissen» (ab Werk aus, nur Administrator: Regeln CLAUDE.md, Versionsnummern und letzte Übergabe als Daten im Systemtext, höchstens ~6000 Zeichen).
- Einstieg (Kopf): cck_on(), cck_collect(), cck_block(), _pf_cck() (PAGE_FILTERS), _cck_sys_hook (CC_SYSTEM_HOOKS), _cck_view_hook (CC_VIEW_HOOKS), CC_TK_MORE_HOOKS (Pi-Fenster «🌐 claude.ai öffnen»)
- Entscheide (Kopf): claude.ai-Chat weiterführen + MoveEye-Chat klüger, beides im «Chatten mit Claude», vor allem Handy (Besitzer, Fragebogen 21.12.2026 00:51, Codewort 00:55)
- Funktionen: `cck_on`, `cck_scrub`, `_cck_read`, `_cck_mtime`, `_cck_head`, `cck_root`, `_cck_vkey`, `cck_versions`, `_cck_sections`, `_cck_cut`, `cck_handover`, `cck_rules`, `cck_collect`, `cck_block`, `_cck_sys_hook`, `_cck_view_hook`, `_pf_cck`, `_help_cck`, `cck_selftest`
- Einstellungen: `claude_wissen_on`
- trägt ein: `CC_SYSTEM_HOOKS` ← `_cck_sys_hook`, `CC_VIEW_HOOKS` ← `_cck_view_hook`, `CC_TK_MORE_HOOKS` ← `(lambda: '🌐 ' + tr('Open claude.ai'), lambda: __import__('webbrowser').open(CCK_URL))`, `PAGE_FILTERS` ← `_pf_cck`
- nutzt: 639zzzzk_blinki_y_cloud (blinki_scrub); 639zzzzk_claude_werkzeuge (ccf_view_all); 639zzzzzzzt_entwickler_kopie (dk_check_dir)
- genutzt von: 1 Teilen
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_chat_wissen_test.py`, `werkzeuge/claude_steuern_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `cck_selftest`

### `639zzzzk_claude_zzzzzzzzzz_nachschlagen.py` · 676 Zeilen
«Chatten mit Claude» – «MoveEye-Wissen» (eine Markdown-Datei in Kapiteln, zur Laufzeit aus den Daten der laufenden Version erzeugt: alle Funktionen, Menüs Webseite und Pi-Fenster, Anleitung, Neuerungen, Hardware und Pins, Bau, Fehlerkatalog; geschwärzt) und das Werkzeug «🔎 Wissen nachschlagen» (knowledge_search: Kapitelverzeichnis, Suche, Kapitel seitenweise, höchstens ~8000 Zeichen pro Aufruf).
- Einstieg (Kopf): ckn_doc() (die Wissensdatei als Markdown), ckn_sections(), ckn_search(), ckn_run(), _ckn_sys_hook (CC_SYSTEM_HOOKS), _ckn_view_hook (CC_VIEW_HOOKS), CKN_HOOK (CC_TOOL_HOOKS)
- Entscheide (Kopf): Claude im MoveEye-Chat soll MoveEye in- und auswendig kennen: Wissensdatei aus vorhandenen Quellen, Werkzeug «🔎 Wissen nachschlagen» ab Werk an (Auftrag des Besitzers 21.12.2026, freigegeben); moveeye_info darin aufgegangen, ein Schalter claude_info_on (Besitzer 21.12.2026 «1a2ja»)
- Funktionen: `ckn_on`, `ckn_fold`, `_ckn_de`, `_ckn_shift`, `_ckn_features`, `_ckn_set_labels`, `_ckn_card_lines`, `_ckn_web_menus`, `_ckn_help`, `_ckn_vkey`, `_ckn_news`, `_ckn_claude_md_hw`, `_ckn_hardware`, `_ckn_build`, `_ckn_errors`, `_ckn_build_doc`, `ckn_doc`, `ckn_sections`, `_ckn_cut`, `_ckn_name`, `ckn_toc`, `ckn_search`, `ckn_chapter`, `_ckn_pages`, `ckn_run`, `_ckn_section`, `_ckn_sys_hook`, `_ckn_view_hook`, `_help_ckn`, `ckn_selftest`
- trägt ein: `CC_TOOL_HOOKS` ← `CKN_HOOK`, `CC_SYSTEM_HOOKS` ← `_ckn_sys_hook`, `CC_VIEW_HOOKS` ← `_ckn_view_hook`
- nutzt: 639zzzzk_claude_z_regeln (_cci_build, _cci_hardware, _cci_help, _cci_l …); 639zzzzk_claude_werkzeuge (ccf_act, ccf_run_tool, ccf_tool_defs); 639zzzzk_claude_zzzzzzzzz_wissen (_cck_read, cck_root, cck_scrub); 012_zusatzdaten (zd_source); 639zzzzeb_funktionsliste (fl_liste); 639zzzzk_claude_zzz_steuern (ccs_act); 639zzzzzzzzzzt_tasten_frei_hardware (gpio_belegt)
- Themen (CI): blinki, programm
- Tests: `werkzeuge/claude_nachschlagen_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bkfrag_selftest` (639zzzzk_blinki_texte), `bks_selftest` (639zzzzk_blinki_zzz_steuern), `ckn_selftest`

### `639zzzzm_markier_karte.py` · 963 Zeilen
«📍 Markier-Karte» (experimentell, ab Werk aus) – eine gedruckte Karte mit einem grossen ArUco-Marker vor die Kopf-Kamera halten: MoveEye piepst, folgt der Karte mit dem Kopf, und «Karte kurz umdrehen und wieder zeigen» speichert die Kopfstellung als Teach-in-Punkt «Punkt 1», «Punkt 2» … (mit geschätztem Abstand, gleich in der Runde). Nur bei Schutz «Aus», nur Marker dieses Geräts.
- Einstieg (Kopf): _639zzzzm_routes() (ROUTE_HOOKS: /api/mk (POST), /karten/markier), mk_detector(), mk_cards(), mk_card_by_mid(), MkDetector
- Entscheide (Kopf): Markier-Karte = ArUco-Marker + freiwilliger QR-Code, nur bei Schutz «Aus», schaltet nie etwas aus (Besitzer 15.11.2026)
- Funktionen: `mk_detector`, `mk_cards`, `mk_card_by_mid`, `mk_card`, `mk_qr_payload`, `mk_qr_check`, `mk_create`, `mk_delete`, `mk_range`, `mk_card_svg`, `mk_print_page`, `mk_beep`, `mk_active`, `mk_end`, `mk_card_dir`, `mk_point_name`, `mk_step`, `mk_dist`, `mk_mark`, `mk_pause_reason`, `mk_armed`, `mk_tick`, `mk_loop`, `mk_start`, `mk_state`, `mk_card_json`, `kopf_claims`, `kopf_track_blocked`, `teach_list`, `teach_edit`, `_mk_teach_move`, `qrk_seen`, `walktest_draw`, `_639zzzzm_routes`, `_help_mk`, `mk_selftest`
- Klassen: `MkDetector` (4 Methoden)
- Routen: `/api/mk (POST)`, `/karten/markier`
- Einstellungen: `mk_on`, `mk_beep`, `mk_cards`, `mk_dist`
- überschreibt: `kopf_claims` (639zzz); `kopf_track_blocked` (162); `qrk_seen` (639zzp); `teach_edit` (076); `teach_list` (076); `walktest_draw` (639zzz)
- wird überschrieben von: `kopf_claims` → 639zzzzzg; `kopf_track_blocked` → 639zzzzzg
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzm_routes`
- nutzt: 639zzp_qr_karten (qrk_admin_ok, qrk_decode, qrk_grab, qrk_key …); 076_teach_punkte (teach_add, teach_edit, teach_list, wp_name …); 162_kopf_auto (kopf_claims, kopf_may, kopf_pct_per_deg, kopf_pic_to_pan …); 072_servo_planer (servo_blocked, servo_pos); 415_entfernung_gehtest (walktest_draw, walktest_on); 020_einstellungen (manual_active); 105_akku_sparen (batt_save_active); 110_netz_wlan (qr_matrix) · +5 Teile
- genutzt von: 1 Teilen
- Themen (CI): erkennung, karte, programm, rechte
- Tests: `werkzeuge/markier_karte_test.py` · Selbsttest `mk_selftest`

### `639zzzzo_eigene_orte.py` · 1313 Zeilen
«📌 Eigene Orte» auf der Offline-Karte (/karte) – Orte mit Symbolen setzen, ziehen, bearbeiten, löschen (nur Admin / files_admin), gespeichert als Datei im Digitalen Rucksack («🗺️ Karte/Meine Orte.geojson», Fotos daneben); jede GPX-, KML- und GeoJSON-Datei im Rucksack erscheint als eigene Ebene (ein / aus pro Gerät, Admin blendet für alle aus), Export GPX / KML, Höhe aus dem Höhenpaket.
- Einstieg (Kopf): _639zzzzo_routes() (ROUTE_HOOKS: /api/karte/orte (POST), /api/karte/orte/hoehe, /karte/orte/foto/<fid>.jpg …), eo_geojson(), eo_read(), eo_is_own(), EOError
- Entscheide (Kopf): Eigene Orte auf /karte; alle angemeldeten Benutzer sehen sie; kein KMZ (Entscheide 15.11.2026)
- Funktionen: `_eo_num`, `_eo_pos`, `_eo_text`, `_eo_emoji`, `_eo_col`, `_eo_sym`, `_eo_place`, `_eo_thin`, `eo_geojson`, `eo_read`, `eo_is_own`, `eo_own`, `eo_files`, `eo_photo_ok`, `eo_layer`, `eo_list`, `eo_find_layer`, `eo_folder`, `eo_empty`, `_eo_load_own`, `_eo_save`, `_eo_dump`, `_eo_feat_index`, `_eo_now`, `_eo_props`, `eo_action`, `_eo_x`, `eo_gpx`, `eo_kml`, `_639zzzzo_routes`, `_eo_flt`, `eo_tx`, `kq_page`, `tausch_page_html`, `_help_eo`, `eo_selftest`
- Klassen: `EOError` (0 Methoden)
- Routen: `/api/karte/orte (POST)`, `/api/karte/orte/hoehe`, `/karte/orte/foto/<fid>.jpg`, `/karte/orte/x/<fid>.<ext>`
- überschreibt: `kq_page` (639zzx); `tausch_page_html` (639zzd)
- wird überschrieben von: `kq_page` → 639zzzzzt, 639zzzzzw … (4 Teile, zuletzt 639zzzzzz); `tausch_page_html` → 639zzzzv_vorlesen, 639zzzzzzzt_dateimanager
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzo_routes`
- nutzt: 639zzc_datentausch (_tz_extra_room, _tz_folders_save, _tz_load, _tz_send …); 639zzx_karten_touren (KTError, _kt_name, _kt_x, kh_height …); 639zzq_offline_karten (kq_page)
- Themen (CI): karte, programm
- Tests: `werkzeuge/orte_test.py`, `werkzeuge/vorlesen_test.py` · Selbsttest `eo_selftest`

### `639zzzzp_push_pause.py` · 1084 Zeilen
Mitteilungen eine bestimmte Zeit pausieren (15 min · 30 min · 1 h · 2 h · bis morgen früh · bis ich zurück bin · eigene Zeit) – über die Glocke 🔔 im Kopf, auf der Seite Push-Nachrichten («Wann»), im Pi-Fenster und mit dem Knopf «🔕 1 h pausieren» in der Push-Nachricht; endet von selbst mit einer kurzen Nachricht.
- Einstieg (Kopf): pp_raw(), pp_active(), pp_presence_ready()
- Entscheide (Kopf): Push-Pause, die von selbst endet; Sabotage, SOS und leerer Akku kommen trotzdem (Besitzer 15.11.2026)
- Funktionen: `_pp_clean`, `pp_raw`, `pp_active`, `_pp_put`, `pp_presence_ready`, `pp_presence`, `pp_morning_ts`, `pp_morning_hm`, `pp_parse`, `_pp_log`, `pp_who`, `pp_start`, `pp_extend`, `pp_what`, `pp_end`, `pp_exempt`, `_pp_count`, `_pp_dispatch`, `users_push_dispatch`, `users_push_wants`, `_pp_notifier`, `_pp_send_info`, `pp_end_push`, `pp_confirm_push`, `pp_tick`, `pp_thread`, `pp_left_text`, `pp_badge`, `pp_left_long`, `pp_info`, `pp_tx`, `push_status_line`, `push_info`, `alx_token`, `alx_buttons`, `_pp_extra`, `alx_ntfy_actions`, `alx_telegram_markup`, `alx_do`, `pp_scope_of`, `pp_api`, `sx_routes`, `_help_pp`, `_pp_tk_box`, `_pp_tk_do`, `_pp_tk_own`, `_pp_tk_fill`, `_px_tk_head`, `_px_tk_panel`, `_px_tk_paint`, `push_pause_selftest`
- Routen: `/api/pushpause (POST)`
- überschreibt: `Notifier._dispatch` (639zzc); `_px_tk_head` (571a); `_px_tk_paint` (571a); `_px_tk_panel` (571a); `alx_buttons` (066); `alx_do` (066); `alx_ntfy_actions` (639zzzzb); `alx_telegram_markup` (639zzzzb); `alx_token` (066); `push_info` (579a); `push_status_line` (579a); `sx_routes` (635d); `users_push_dispatch` (639zzc); `users_push_wants` (041)
- wird überschrieben von: `Notifier._dispatch` → 639zzzzq; `sx_routes` → 639zzzzz_akku_luecken, 639zzzzz_schlaf_wecken … (5 Teile, zuletzt 639zzzzzzx)
- nutzt: 066_alarm_extras (alx_base, alx_buttons, alx_do, alx_ntfy_actions …); 041_benutzer_zugang (_users_ntfy_send, _users_ntfy_url, users_push_dispatch, users_push_wants); 571a_fenster_push (_px_tk_head, _px_tk_paint, _px_tk_panel); 579a_push_logik (push_info, push_status_line); 030_zonen_anwesenheit_zeitplaene (presence_home); 040_speichern_passwort (user_get); 060_sicherung_schutz_klima (Notifier); 065_nachrichten (msglog_add) · +2 Teile
- genutzt von: 1 Teilen
- Themen (CI): programm, push
- Tests: `werkzeuge/push_live_test.py`, `werkzeuge/push_pause_test.py`, `werkzeuge/stille_fehler_test.py` · Selbsttest `push_pause_selftest`

### `639zzzzq_sim_push_ruhe.py` · 106 Zeilen
Simulator verbunden / getrennt ist kein Ereignis – keine Push «Stromausfall» / «Strom wieder da», 60 s Ruhe für Gerätemeldungen, Schalter «Während der Simulator verbunden ist: keine Push».
- Einstieg (Kopf): simq_connected(), simq_quiet(), simq_hold()
- Entscheide (Kopf): Wechsel echt / Simulator ist kein Stromausfall; 60 s nach Verbinden und Trennen Gerätemeldungen nur ins Protokoll (Besitzer 21.11.2026)
- Funktionen: `simq_connected`, `simq_quiet`, `simq_hold`, `_simq_dispatch`, `sim_push_ruhe_selftest`
- Einstellungen: `sim_push_off`
- überschreibt: `Notifier._dispatch` (639zzzzp)
- nutzt: 060_sicherung_schutz_klima (Notifier); 065_nachrichten (msglog_add); 578_sicher (_sx_put_after); 635b_push_kurz (push_with_map)
- genutzt von: 1 Teilen
- Themen (CI): programm, push, simulator
- Tests: `werkzeuge/sim_push_ruhe_test.py`, `werkzeuge/stille_fehler_test.py` · Selbsttest `sim_push_ruhe_selftest`

### `639zzzzr_rucksack_io.py` · 695 Zeilen
«🎒 Rucksack bei Import/Export» – überall, wo MoveEye etwas importiert oder exportiert, kann man auch eine Datei aus dem Digitalen Rucksack wählen bzw. dort speichern (ein gemeinsames Skript /rk/io.js, Export-Adressen nur aus einer festen Liste, Privates nur in «Meine Dateien»).
- Einstieg (Kopf): _pf_rk() (PAGE_FILTERS), _639zzzzr_routes() (ROUTE_HOOKS: /rk/io.js, /api/tausch/io (POST)), rk_export_find(), rk_disp_name(), rk_probe()
- Entscheide (Kopf): Wo MoveEye importiert oder exportiert, auch Dateien im Rucksack wählen oder ablegen (Besitzer 15.11.2026)
- Funktionen: `rk_export_find`, `rk_disp_name`, `rk_probe`, `rk_fetch_export`, `rk_save_export`, `rk_js`, `_pf_rk`, `_639zzzzr_routes`, `_help_rk`, `rucksack_io_selftest`
- Routen: `/rk/io.js`, `/api/tausch/io (POST)`
- trägt ein: `PAGE_FILTERS` ← `_pf_rk`, `ROUTE_HOOKS` ← `_639zzzzr_routes`
- nutzt: 639zzc_datentausch (_tz_load, tausch_limits, tausch_rate, tausch_up_abort …)
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/rucksack_io_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `rucksack_io_selftest`

### `639zzzzs_aufnahme_8gb.py` · 62 Zeilen
Aufnahmeordner ab Werk 8 GB (vorher 2 GB), höchstens die Hälfte des Laufwerks; einmal beim Update 2 GB -> 8 GB (Laufwerk ab 16 GB) mit Hinweis.
- Einstieg (Kopf): rec8_migrate()
- Entscheide (Kopf): record_max_gb ab Werk 8.0, höchstens die Hälfte des Laufwerks; alter Standard 2.0 einmal auf 8.0 (Besitzer 21.11.2026)
- Funktionen: `rec8_migrate`
- nutzt: 420_webzugang_aufnahmen (rec_dir)
- genutzt von: 1 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/aufnahme_8gb_test.py`

### `639zzzzu_x1206.py` · 340 Zeilen
Geekworm X1206 (Besitzer 16.11.2026) – Einstellung «Lade-LED: GPIO» (neue Geräte GPIO 13, Taste «Schutz» GPIO 12; ältere Einstellungen behalten 6 / 16), Texte in 5 Sprachen, Selbsttest.
- Einstieg (Kopf): _um_639zzzzu() (CFG_MIGRATIONS), _tcp_639zzzzu() (TEXT_CHOICE_HOOKS), _tcf_639zzzzu() (TEXT_CHOICE_FILTERS), x12_pins_migrate(), x12_pins_fix(), upsUi (Web)
- Entscheide (Kopf): Akku Geekworm X1206 V2.0, UPS HAT (E) bleibt unterstützt; GPIO 6 / 16 gehören der Platine; neue Geräte Lade-LED GPIO 13, Taste «Schutz» GPIO 12 (Besitzer 16.11.2026); mit X1206 nie 6 / 16: Umzug auf 13 / 12, Zellen-Text je Modell, bis 6000 mAh, 0x42-Feld nur beim UPS HAT (A/B/C) (Besitzer 12.12.2026)
- Funktionen: `x12_pins_migrate`, `x12_pins_fix`, `_um_639zzzzu`, `_tcp_639zzzzu`, `_tcf_639zzzzu`, `ups_i2c_diag`, `_639zzzzu_routes`, `x1206_selftest`
- Routen: `/api/ups_diag (POST)`
- Einstellungen: `charge_led_gpio`
- trägt ein: `CFG_MIGRATIONS` ← `_um_639zzzzu`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzu`, `TEXT_CHOICE_FILTERS` ← `_tcf_639zzzzu`, `ROUTE_HOOKS` ← `_639zzzzu_routes`
- nutzt: 100_akku (ups_addr_shown, ups_cell_kind, ups_i2c_scan, ups_read_x12 …); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 163a_status_led (led_gpio_pins)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/stille_fehler_test.py`, `werkzeuge/textpaare_gleich_test.py`, `werkzeuge/x1206_test.py` · Selbsttest `x1206_selftest`

### `639zzzzv_vorlesen.py` · 2064 Zeilen
«📖 Vorlesen» und «👁 Datei-Ansicht» im Digitalen Rucksack – Geschichten (.txt, .md, .epub, .docx, .pdf) mit der Piper-Stimme vorlesen, im Browser oder auf dem Lautsprecher, Lesezeichen pro Person, 📖 im Kopf, Pause bei Alarm; dazu eine Ansicht für fast jede Datei (Text, E-Book, Word, PDF-Seiten, Bilder, Tabellen, JSON, Code).
- Einstieg (Kopf): _639zzzzv_vorlesen_routes() (ROUTE_HOOKS: /vorlesen, /api/vorlesen (POST), /api/vorlesen/audio …), _pf_vl() (PAGE_FILTERS), vl_saetze(), vl_sentence(), vl_forget(); Programmtext in der ZIP (VL_PY, zd_exec)
- Entscheide (Kopf): Eigene Seite /vorlesen; Radio und Vorlesen schliessen sich aus; Pause bei jedem Alarm; kein Einschlaf-Timer (Besitzer 15.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `tausch_delete`, `radio_yield`, `push_alert`, `vl_saetze`, `vl_decode`, `vl_from_text`, `_vl_tag`, `vl_from_epub`, `vl_from_docx`, `_vl_pdf_absatz`, `vl_tool`, `vl_from_pdf`, `vl_lang_guess`, `vl_root`, `vl_sig`, `vl_book`, `_vl_keep`, `vl_sentence`, `vl_prune`, `vl_forget`, `vl_pdf_pages`, `vl_pdf_page`, `vl_poppler_install`, `vl_view`, `vl_voice`, `vl_synth`, `vl_ton`, `vl_ton_trim`, `vl_next`, `vl_ahead`, `vl_bms`, `vl_bm_save`, `vl_bm_get`, `vl_bm_list`, `vl_held`, `radio_play`, `radio_bplay`, `vl_stop`, `vl_pi_play`, `_vl_wav`, `_vl_session`, `vl_pi_may`, `vl_pi_state`, `vl_get`, `vl_do`, `_639zzzzv_vorlesen_routes`, `tausch_page_html`, `vl_sym`, `_pf_vl`, `_vl_tk_win`, `_vl_tk_more_bar`, `_help_vl`, `vorlesen_selftest`
- Klassen: `_VlHtml` (5 Methoden), `_VlZip` (2 Methoden)
- Routen: `/vorlesen`, `/api/vorlesen (POST)`, `/api/vorlesen/audio`, `/api/tausch/ansicht`, `/tausch/seite/<fid>/<int:n>.jpg`
- überschreibt: `App._tk_more_bar` (639zzzzk_claude_zzz_fuehrer); `push_alert` (163a); `radio_bplay` (639zzzzd); `radio_play` (639zzzzd); `radio_yield` (639zzzzd); `tausch_delete` (639zzc); `tausch_page_html` (639zzzzo)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzzzf, 639zzzzzzx; `push_alert` → 639zzzzzg; `tausch_delete` → 639zzzzzzzt_dateimanager; `tausch_page_html` → 639zzzzzzzt_dateimanager
- ergänzt: `App._vl_win`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzv_vorlesen_routes`, `PAGE_FILTERS` ← `_pf_vl`
- nutzt: 639zzc_datentausch (_tz_jpg_write, _tz_load, _tz_send, _tz_write_json …); 639zzzzd_radio (_radio_kill, _radio_pre, radio_bplay, radio_held …); 639zzb_piper_stimme (piper_ready, piper_synth, piper_voice_for); 250_klatschen_bluetooth_ton (out_cmd, out_selected); 020_einstellungen (push_alert); 041_benutzer_zugang (user_req_perms); 140_autostart (_is_root); 578_sicher (sx_err)
- genutzt von: 2 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/orte_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/tausch_test.py`, `werkzeuge/untersuchen_test.py`, `werkzeuge/vorlesen_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `vorlesen_selftest`

### `639zzzzv_vorlesen_almanach.py` · 373 Zeilen
🔊 im Überlebens-Almanach liest mit der Piper-Stimme («meine KI-Stimme») wie das Vorlesen im Digitalen Rucksack – derselbe Spieler, Laden-Anzeige, Stopp, Sprache der Seite; ohne Piper oder bei einem Fehler die Browser-Stimme mit kurzem Hinweis.
- Einstieg (Kopf): _639zzzzv_vorlesen_almanach_routes() (ROUTE_HOOKS: /almanach/vorlesen, /almanach/vorlesen/ton), alm_vl_arts(), alm_vl_book(), alm_vl_ready()
- Entscheide (Kopf): Almanach liest mit der KI-Stimme wie das Vorlesen im Rucksack (Idee 31, Besitzer 28.11.2026); 5.2.0: liest in der Sprache des Almanachs, Rätoromanisch liest den deutschen Text mit der deutschen Stimme (alm_vl_lang, Besitzer 18.12.2026 18:16)
- Funktionen: `alm_vl_lang`, `alm_vl_arts`, `alm_vl_book`, `alm_vl_ready`, `alm_vl_dir`, `alm_vl_trim`, `alm_vl_ton`, `alm_vl_ahead`, `alm_vl_info`, `_639zzzzv_vorlesen_almanach_routes`, `_help_almvl`, `alm_vl_selftest`
- Routen: `/almanach/vorlesen`, `/almanach/vorlesen/ton`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzv_vorlesen_almanach_routes`
- nutzt: 639zzb_piper_stimme (piper_dir, piper_key, piper_ready, piper_voice_for …); 639zzzzv_vorlesen (vl_saetze, vl_sentence, vl_synth); 639zzu_almanach_sprachen (alm_daten)
- Themen (CI): medien, programm, rucksack
- Tests: `werkzeuge/almanach_vorlesen_test.py`, `werkzeuge/orte_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/tausch_test.py`, `werkzeuge/untersuchen_test.py`, `werkzeuge/vorlesen_test.py` · Selbsttest `alm_vl_selftest`, `vorlesen_selftest` (639zzzzv_vorlesen)

### `639zzzzw_host_demo.py` · 1558 Zeilen
«Demo beim Host» (--host-modus): die Demo auf dem Webspace des Besitzers (moveeye.kevlaschef.com/demo/) – Sperren (kein Netz nach aussen, keine Programme, keine Hardware, Dateien nur im eigenen Ordner), Pfad-Vorsilbe «/demo» (Server + kleines Skript in jeder Seite), Simulator über eine WebSocket-Leitung (/simtun).
- Einstieg (Kopf): host_mode_start(), host_after_settings(), host_sim_source(), HostSimSnap
- Entscheide (Kopf): Öffentliche Demo auf dem Webspace (Besitzer 15.11.2026); echtes MoveEye auf dem Host statt Demo (16.11.2026); KI-Erkennung wieder dabei (18.11.2026)
- Funktionen: `_host_fixed`, `host_enforce`, `_host_note`, `_host_notes_flush`, `_host_ip_ok`, `_host_inet`, `_host_guard_sockets`, `_host_dl_kind`, `_host_net_ok`, `_host_guard_programs`, `_host_path_ok`, `_host_guard_files`, `host_prefix_clean`, `host_mode_start`, `host_after_settings`, `_host_trim`, `_host_loop`, `host_ws_active`, `_host_sim_tick`, `host_idle_source`, `_host_back_to_demo`, `host_sim_source`, `open_source`, `_host_games_used`, `bio_free_need`, `games_install`, `host_ai_download`, `ai_model_dirs`, `ai_model_download`, `_host_ai_auto`, `host_media_trim`, `_host_loop_clean`, `host_sim_hidden`, `host_cam_waits`, `_servo_inhibit`, `_host_simlink_tick`, `simwait_reason`, `health_check`, `security_check`, `host_public_base`, `simwait_texts`, `host_path_in`, `host_door_start`, `host_seat_who`, `host_routes`, `_host_segs`, `host_rewrite`, `_pf_host_party`, `_host_serve`, `_host_demo_fps`, `_host_demo_init`
- Klassen: `_HostNoHardware` (1 Methoden), `HostSimSnap` (5 Methoden), `_HostHashReader` (2 Methoden), `_HostWsMux` (11 Methoden), `_HostSeat` (9 Methoden), `_HostPrefix` (2 Methoden)
- Routen: `/api/platz (POST)`, `/simtun`
- überschreibt: `DemoSource.__init__` (210); `DemoSource.set_fps` (210); `LoopRecorder._clean` (420); `SimLink.tick` (350); `WebStream._serve` (550); `_servo_inhibit` (072); `ai_model_dirs` (170); `ai_model_download` (170); `bio_free_need` (639zzd); `games_install` (340); `health_check` (639zzzh_mikrofon_info); `open_source` (591); `security_check` (300); `simwait_reason` (639y); `simwait_texts` (639y)
- wird überschrieben von: `_host_path_ok` → 639zzzzw_hp_selbst; `health_check` → 639zzzzzzzp, 639zzzzzzzzzzt; `host_routes` → 639zzzzw_labor_feedback; `open_source` → 639zzzzzze, 639zzzzzzzu
- trägt ein: `PAGE_FILTERS` ← `_pf_host_party`
- nutzt: 639y_ruhebild (_mmss, simwait_jpeg, simwait_reason, simwait_texts); 170_ki_personen (ai_model_dirs, ai_model_download, ai_model_paths); 340_spiele_seiten (games_install, sim_picture_ok, sim_set); 420_webzugang_aufnahmen (LoopRecorder, loop_dir, rec_dir); 210_demo (DemoSource, open_source); 370_rueckmeldung_teilen_abschreckung (_fb_host, _fb_urls); 639zzg_fotaq (fotaq_dir, fotaq_dl_dir); 639zzn_fertigspiele (fs_dl_dir, fs_root) · +15 Teile
- genutzt von: 4 Teilen
- Themen (CI): homepage, programm
- Tests: `werkzeuge/demo_start_test.py`, `werkzeuge/host_demo_test.py`, `werkzeuge/labor_feedback_test.py`, `werkzeuge/web_moveeye_test.py`

### `639zzzzw_host_testen.py` · 360 Zeilen
«Testen» auf der Homepage – Simulator und MoveEye in EINER Seite (/demo/testen), nur im Host-Modus: Ansichten Geteilt / Handy im Bild / Klein, «besetzt» mit Warten, Ausweg auf zwei Fenster.
- Einstieg (Kopf): ht_page() (/testen), HT_TX (Texte)
- Entscheide (Kopf): Eine Seite statt zwei Fenster, startet immer mit «Geteilt», der Erste testet ungestört (Besitzer 24.12.2026, 10:42 / 11:08 / 11:35)
- Funktionen: `ht_page`, `_ht_routes`, `ht_selftest`
- Routen: `/testen`
- trägt ein: `ROUTE_HOOKS` ← `_ht_routes`
- Themen (CI): homepage, programm
- Tests: `werkzeuge/demo_start_test.py`, `werkzeuge/host_demo_test.py`, `werkzeuge/host_testen_test.py`, `werkzeuge/web_moveeye_test.py` · Selbsttest `ht_selftest`

### `639zzzzw_hp_selbst.py` · 1397 Zeilen
«🔄 Homepage (Host)» – die MoveEye beim Host hält die Homepage selbst aktuell (stündlich versions.json, nur signierte Pakete direkt in den Homepage-Ordner, ohne Pi und ohne Upload-Schlüssel).
- Einstieg (Kopf): _639zzzzw_hp_selbst_routes() (ROUTE_HOOKS: /api/hp_selbst (POST), /hp-selbst), _pf_hs() (PAGE_FILTERS), hs_dir_raw(), hs_dir_env(), hs_dir(), HsErr
- Entscheide (Kopf): Homepage hält sich ohne Pi aktuell (Besitzer 29.11.2026); gelöscht wird nur die eigene ältere Datei in Pakete/ (29.11.2026); Ordner ohne MW_HP_ORDNER suchen (02.12.2026)
- Funktionen: `hs_dir_raw`, `hs_dir_env`, `hs_dir`, `_hs_short`, `_hs_cid`, `hs_scan_roots`, `_hs_skip`, `_hs_subs`, `_hs_marked`, `_hs_why`, `_hs_in_area`, `_hs_pick_ok`, `hs_scan`, `hs_resolve`, `hs_on`, `_hs_in`, `_host_path_ok`, `_hs_file`, `hs_state`, `hs_save`, `_hs_url_ok`, `_hs_final_ok`, `_hs_req`, `_hs_get`, `_hs_rm`, `_hs_sha_file`, `hs_write_check`, `_hs_used`, `_hs_space`, `hs_list`, `_hs_mw_entries`, `hs_candidates`, `_hs_osm_pins`, `hs_osm_candidates`, `_hs_vk`, `_hs_drift`, `_hs_put_file`, `_hs_put_mw`, `_hs_put_web`, `_hs_slot`, `hs_push_full`, `_hs_stand`, `hs_run`, `_hs_worker`, `hs_start_worker`, `hs_status`, `hs_action`, `hs_pick`, `_639zzzzw_hp_selbst_routes`, `_pf_hs`, `_help_hs`, `hp_selbst_selftest`
- Klassen: `HsErr` (1 Methoden)
- Routen: `/api/hp_selbst (POST)`, `/hp-selbst`
- überschreibt: `_host_path_ok` (639zzzzw_host_demo)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzw_hp_selbst_routes`, `PAGE_FILTERS` ← `_pf_hs`
- nutzt: 380_updates (_vkey, file_version, sig_ok); 300_werkzeuge_simulator3d (sim_manifest_verify, sim_vkey); 639zzzh_homepage (hp_index_html, hp_sim_check); 639zzzzw_host_demo (_host_path_ok, host_path_in); 370_rueckmeldung_teilen_abschreckung (feedback_send); 639zzp_qr_karten (qrk_admin_ok)
- Themen (CI): homepage, programm
- Tests: `werkzeuge/demo_start_test.py`, `werkzeuge/host_demo_test.py`, `werkzeuge/hp_ordner_test.py`, `werkzeuge/hp_selbst_test.py`, `werkzeuge/web_moveeye_test.py` · Selbsttest `hp_selbst_selftest`

### `639zzzzw_labor_feedback.py` · 195 Zeilen
Feedback aus dem Roboter-Labor im Browser (Roboter/ auf der Homepage) über die MoveEye beim Host (POST /demo/api/labor/feedback -> feedback_send, Teil 370).
- Einstieg (Kopf): labfb_norm(), labfb_origin_ok(), labfb_visitor()
- Entscheide (Kopf): Knopf «Feedback» im Roboter-Labor, nur im Host-Modus, keine Push-Adresse in der Seite (Besitzer, Fragebogen 29.11.2026)
- Funktionen: `labfb_norm`, `labfb_origin_ok`, `labfb_visitor`, `labfb_rate_ok`, `labfb_clean`, `labfb_take`, `labfb_routes`, `_labfb_host_routes`
- überschreibt: `host_routes` (639zzzzw_host_demo)
- nutzt: 370_rueckmeldung_teilen_abschreckung (feedback_send); 639zzzzw_host_demo (host_routes)
- Themen (CI): homepage, programm
- Tests: `werkzeuge/demo_start_test.py`, `werkzeuge/host_demo_test.py`, `werkzeuge/labor_feedback_test.py`, `werkzeuge/web_moveeye_test.py`

### `639zzzzx_fenster.py` · 678 Zeilen
Unterseiten als Fenster über der Seite (Besitzer 15.11.2026) – Von unten / Mitte / Von der Seite oder «Ganze Seite» wie bisher (Einstellungen → Darstellung → Unterseiten, pro Gerät, ab Werk «Mitte»); gilt für Einstellungen, Schutz, Verlauf und Mehr, Live bleibt.
- Einstieg (Kopf): _pf_uf() (PAGE_FILTERS), _if_fx_keep() (INFO_FILTERS, 620: die Gästeseite behält im Rahmen ihren <header>), uf_tx(), uf_help(); 18.12.2026: Karte «Unterseiten» (#fx-card) gleich nach MWBAU «seite» zurück in #settings (vor den Zeilen von 639zzzg)
- Entscheide (Kopf): Unterseiten als Fenster, Stil wählbar (Besitzer 15.11.2026); ab Werk «Ganze Seite» (09.12.2026); eine Hülle für jedes Untermenü (09.12.2026); in Einstellungen, Schutz, Verlauf, Mehr eine Seite unter den Reitern, .fx-seite (moveeye-9, 31.12.2026); Gästeseite im Rahmen mit Titelbild (13.12.2026)
- Funktionen: `uf_tx`, `uf_help`, `_pf_uf`, `_if_fx_keep`, `_uf_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_uf`
- nutzt: 074_servo_diagnose (_h); 620_daten_produktseite (info_html)
- Themen (CI): fenster, programm
- Tests: `werkzeuge/claude_vollbild_zurueck_test.py`, `werkzeuge/claude_vorschau_test.py`, `werkzeuge/fenster_test.py`, `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/ki_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/seiten_tempo_test.py`, `werkzeuge/sicherheit_karte_test.py`, `werkzeuge/ui_bausteine_test.py`, `werkzeuge/untermenues_wie_radio_test.py` · Selbsttest `_uf_selftest`

### `639zzzzy_hotspot_bevorzugen.py` · 448 Zeilen
«📶 Mein Handy-Hotspot bevorzugen» – ein gespeichertes Netz als eigener Handy-Hotspot, MoveEye wechselt hin, sobald er da ist.
- Einstieg (Kopf): hspref_set()
- Entscheide (Kopf): Ein Schalter (ab Werk aus) und ein gespeichertes Netz als «Mein Handy-Hotspot» (Besitzer 15.11.2026)
- Funktionen: `hspref_hand`, `_hsp_set`, `hspref_block`, `_hsp_saved`, `_hsp_active`, `hspref_scan`, `hspref_online`, `_hsp_ap`, `_hsp_fail`, `hspref_switch`, `hspref_tick`, `hspref_set`, `hspref_state`, `hspref_text`, `_hsp_netauto_step`, `netauto_pause`, `wifi_connect`, `wifi_status`, `push_ssids`, `_hsp_tk_build_section`, `_help_hsp`, `hspref_selftest`
- Einstellungen: `hs_prefer`, `hs_prefer_ssid`
- überschreibt: `App._build_section` (639zzzz); `NetAuto.step` (160); `netauto_pause` (160); `push_ssids` (635c); `wifi_connect` (110); `wifi_status` (110)
- wird überschrieben von: `App._build_section` → 639zzzzz_akku_luecken, 639zzzzz_schlaf_wecken … (15 Teile, zuletzt 639zzzzzzzzzzzp)
- nutzt: 110_netz_wlan (_nm_saved, _nm_split, _nm_up, _perm_hint …); 120_eigenes_wlan_uhr_ort (_hotspot_clients, hotspot_refresh, hotspot_set); 160_netzautomatik_patrouille (NetAuto, netauto_pause); 635c_push_ohne_wlan (push_ssids); 639zzzh_homepage (hp_quiet); 639zzzzzzzzzzzzzzx_verbindung (cn_tk_ask)
- genutzt von: 2 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/hotspot_bevorzugen_test.py` · Selbsttest `hspref_selftest`

### `639zzzzz_akku_luecken.py` · 803 Zeilen
Akku-Lücken Geekworm X1206 (Besitzer 21.11.2026) – Kälteschutz beim Laden (GPIO 16), «Trotzdem laden», Notladen unter 10 %, «Akku schonen» (80 %), gelernte Laufzeit, «Voll in …», Zyklen und Kapazität, Licht dimmen (Texte).
- Einstieg (Kopf): _tcp_639zzzzz_akl() (TEXT_CHOICE_HOOKS), akl_release_nozip(), akl_now(), akl_load()
- Entscheide (Kopf): MoveEye darf GPIO 16 schalten (nur dieser Teil); Kälteschutz beim Laden (Besitzer 21.11.2026)
- Funktionen: `akl_release_nozip`, `_akl_ups_x12`, `akl_now`, `akl_load`, `akl_save`, `akl_gpio16`, `akl_temp`, `akl_decide`, `akl_push`, `akl_apply`, `akl_tick`, `ups_x12_own_block`, `akl_rate`, `akl_nominal_wh`, `akl_cap_wh`, `akl_learned`, `akl_learn`, `akl_span_end`, `akl_health`, `akl_more`, `akl_override`, `_tcp_639zzzzz_akl`, `akl_lines`, `akl_api`, `sx_routes`, `_akl_tk_extras`, `_akl_tk_build_section`, `akl_selftest`
- Routen: `/api/akku2 (POST)`
- Einstellungen: `chg_cold_on`, `chg_cold_c`, `chg_cold_hyst`, `chg_emerg_pct`, `chg_override_h`, `chg_care`, `chg_care_max`, `chg_care_resume`, `chg_off_level`, `light_white_pct`, `light_ir_pct`
- überschreibt: `App._build_section` (639zzzzy); `App._tk_extras` (570); `BatteryMonitor.ups_x12` (100); `sx_routes` (639zzzzp); `ups_x12_own_block` (100, Ersatz)
- wird überschrieben von: `App._build_section` → 639zzzzz_schlaf_wecken, 639zzzzzg … (14 Teile, zuletzt 639zzzzzzzzzzzp); `App._tk_extras` → 639zzzzzzzzl; `sx_routes` → 639zzzzz_schlaf_wecken, 639zzzzzzd … (4 Teile, zuletzt 639zzzzzzx)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzz_akl`
- nutzt: 100_akku (BatteryMonitor, batt_put, ups_x12_own_block); 110_netz_wlan (_run); 140_autostart (_is_root); 578_sicher (sx_routes)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm, web
- Tests: `werkzeuge/akku_reicht_test.py`, `werkzeuge/stille_fehler_test.py`, `werkzeuge/x1206_test.py` · Selbsttest `akl_selftest`, `slp_selftest` (639zzzzz_schlaf_wecken)

### `639zzzzz_schlaf_wecken.py` · 674 Zeilen
Schlafen und Wecken mit der Uhr des Pi 5 (RTC-Weckalarm, Besitzer 21.11.2026) – feste Zeiten, nach der Sonne, nur bei leerem Akku, einmal «Schlafen bis …»; nur Admin.
- Einstieg (Kopf): _tcp_639zzzzz_slp() (TEXT_CHOICE_HOOKS), slp_now(), slp_window(), slp_next()
- Entscheide (Kopf): Schlafen und Wecken über den RTC-Weckalarm des Pi 5, nur Administrator (Besitzer 21.11.2026)
- Funktionen: `slp_now`, `_slp_hm`, `slp_window`, `slp_next`, `slp_rtc_ok`, `slp_block`, `slp_write_alarm`, `slp_eeprom`, `slp_save_plan`, `slp_sleep`, `slp_wake_check`, `slp_tick`, `slp_loop`, `slp_thread`, `slp_parse_until`, `slp_api`, `sx_routes`, `_tcp_639zzzzz_slp`, `set_text`, `slp_text`, `_slp_tk_build_section`, `_help_akl`, `slp_selftest`
- Routen: `/api/schlaf (POST)`
- Einstellungen: `sleep_mode`, `sleep_off`, `sleep_on`, `sleep_sun_min`, `sleep_low_pct`, `sleep_low_h`, `sleep_armed_ok`
- überschreibt: `App._build_section` (639zzzzz_akku_luecken); `set_text` (639zz); `sx_routes` (639zzzzz_akku_luecken)
- wird überschrieben von: `App._build_section` → 639zzzzzg, 639zzzzzx … (13 Teile, zuletzt 639zzzzzzzzzzzp); `sx_routes` → 639zzzzzzd, 639zzzzzzf, 639zzzzzzx
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzz_slp`
- nutzt: 030_zonen_anwesenheit_zeitplaene (set_text, sun_times, text_choice_pairs); 110_netz_wlan (_run); 140_autostart (_is_root); 400_ausschalten (power_action); 578_sicher (sx_routes); 639zzzh_homepage (hp_quiet)
- Themen (CI): hardware, programm
- Tests: `werkzeuge/akku_reicht_test.py`, `werkzeuge/stille_fehler_test.py`, `werkzeuge/x1206_test.py` · Selbsttest `akl_selftest` (639zzzzz_akku_luecken), `slp_selftest`

### `639zzzzzg_gaeste_licht.py` · 1370 Zeilen
«🔦 Gäste erwartet» – Führungslicht: Gäste lösen keinen Alarm aus (nur ein leiser Push «Gast kommt»), das weisse Licht blendet weich auf und leuchtet etwa 2 m vor die Füsse in Gehrichtung, bis zum Ziel (Zelt, Feuerstelle, Punkt) und beim Gehen wieder hinaus.
- Einstieg (Kopf): _639zzzzzg_routes() (ROUTE_HOOKS: /api/gaeste (POST)), gl_active(), GuideCore
- Entscheide (Kopf): «Gäste erwartet»: Person, Wärme und Bewegung lösen keinen Alarm aus, nur Administrator (Besitzer 21.11.2026; Ergänzung 22.11.2026)
- Funktionen: `gl_active`, `_gl_call`, `_gl_quiet`, `push_alert`, `siren_alarm`, `light_alarm`, `_gl_person`, `_gl_prealarm`, `_gl_relays`, `_gl_deter`, `crawl_push`, `obj_push`, `sens_fire`, `kopf_claims`, `kopf_track_blocked`, `kopf_frame`, `_kopf_noise_tick`, `_kopf_ov_tick`, `lights_tick`, `light_pct`, `sim_state`, `gl_guest_note`, `gl_lights_pre`, `gl_lights_post`, `gl_sim_patch`, `gl_dir_ground`, `gl_ground_dir`, `gl_angdiff`, `gl_aim_angles`, `gl_sim_head`, `gl_pitch_off`, `gl_head_deg`, `gl_cam_h`, `gl_box_ground`, `gl_wide_hit`, `gl_obs`, `gl_until_parse`, `gl_set`, `gl_tick`, `gl_target`, `gl_pct_dir`, `gl_targets`, `gl_set_target`, `gl_holds_head`, `gl_dark_ok`, `gl_frame`, `_gl_frame`, `gl_event`, `gl_phase_watch`, `gl_head_to`, `gl_level`, `gl_light_set`, `gl_light_want`, `gl_sim_info`, `gl_state`, `gl_phase_text`, `_639zzzzzg_routes`, `_gl_tk_build_section`, `gl_page_hooks`, `_help_gl`, `gl_selftest`
- Klassen: `GuideCore` (9 Methoden)
- Routen: `/api/gaeste (POST)`
- Einstellungen: `gl_on`, `gl_until`, `gl_until_t`, `gl_animals`, `gl_dark_only`, `gl_push`, `gl_pct`, `gl_fade_in_s`, `gl_fade_out_s`, `gl_lost_s`, `gl_still_s`, `gl_max_min`, `gl_target_r`, `gl_target`
- überschreibt: `App._build_section` (639zzzzz_schlaf_wecken); `Deterrence.check` (370); `Notifier.person` (639zy); `Notifier.prealarm` (579b); `RelayManager.update` (190); `_kopf_noise_tick` (162); `_kopf_ov_tick` (162); `crawl_push` (418k); `kopf_claims` (639zzzzm); `kopf_frame` (546); `kopf_track_blocked` (639zzzzm); `light_alarm` (396); `light_pct` (070); `lights_tick` (639zzz); `obj_push` (639zz); `push_alert` (639zzzzv_vorlesen); `sens_fire` (280); `sim_state` (639zi); `siren_alarm` (599c)
- wird überschrieben von: `App._build_section` → 639zzzzzx, 639zzzzzzzl … (12 Teile, zuletzt 639zzzzzzzzzzzp); `lights_tick` → 639zzzzzzzzl
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzg_routes`
- nutzt: 162_kopf_auto (_kopf_noise_tick, _kopf_ov_tick, kopf_claims, kopf_frame …); 070_hardware_servos_licht (is_dark, light_alarm, light_pct, lights_tick); 072_servo_planer (servo_blocked, servo_pos, servo_pos_deg); 290_simulator_verbindung (cam_fov, servo_half, sim_state); 020_einstellungen (manual_active, push_alert); 232_waermebild_person (_foot_cam_h, foot_estimate); 030_zonen_anwesenheit_zeitplaene (sched_user_changed); 060_sicherung_schutz_klima (Notifier) · +11 Teile
- genutzt von: 4 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/gaeste_licht_test.py`, `werkzeuge/gaeste_spot_test.gd` · Selbsttest `gl_selftest`

### `639zzzzzt_bergtal_karte.py` · 1138 Zeilen
«⛰ Bergtal» auf der Offline-Karte (/karte, Schalter «Schweiz / Bergtal») – die Karte des Tals im Simulator wie die Landeskarte (Relief, Höhenlinien, 3D, alle Orte mit Symbolen, Wanderwege gelb / rot / blau, Bäche, Seen), geheime Orte erst nach dem Finden im Simulator, live MoveEye, Figur, Mover und Erkanntes, Touren mit Bergtal-Höhen, «Tour im Sim nachlaufen», Vorschläge; Paket als Release-Asset…
- Einstieg (Kopf): _639zzzzzt_routes() (ROUTE_HOOKS: /karte/berg/<key>/<path:fp>, /api/karte/berg (POST), /api/karte/berg/hoehe …), bk_key(), bk_installed(), bk_in()
- Entscheide (Kopf): Schalter «Schweiz | Bergtal» auf /karte, Paket ohne Schweizer Karte (Besitzer 21.11.2026); Live-Daten nur neu zeichnen, wenn sie sich geändert haben (Besitzer 16.12.2026 11:12, MoveEye 5.0.1); Vorschläge auch, wenn die Karte später bereit ist als die Liste (Besitzer 24.12.2026, MoveEye 5.29.0)
- Funktionen: `bk_dir`, `bk_dl_dir`, `bk_pinned`, `bk_key`, `bk_reset`, `bk_installed`, `_bk_json`, `bk_meta`, `bk_heights`, `bk_xz`, `bk_ll`, `bk_in`, `bk_H`, `bk_height`, `bk_line`, `kh_line`, `kt_row`, `simvals_take`, `_bk_sim`, `bk_found`, `bk_geheim`, `bk_secret_total`, `_bk_pt`, `_bk_f`, `bk_live`, `bk_space_ok`, `bk_download`, `bk_delete`, `bk_orte`, `bk_vorschlaege`, `bk_state`, `bk_tour_sim`, `_639zzzzzt_routes`, `bk_tx`, `kq_page`, `_help_bk`, `bergkarte_selftest`
- Routen: `/karte/berg/<key>/<path:fp>`, `/api/karte/berg (POST)`, `/api/karte/berg/hoehe`, `/api/karte/berg/vorschlaege`
- überschreibt: `kh_line` (639zzx); `kq_page` (639zzzzo); `kt_row` (639zzx); `simvals_take` (639zb)
- wird überschrieben von: `kq_page` → 639zzzzzw, 639zzzzzwt, 639zzzzzz
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzt_routes`
- nutzt: 639zzx_karten_touren (_kt_name, kh_line, kt_can_see, kt_dist …); 639zzq_offline_karten (_kq_unzip, kq_free, kq_page, kq_role …); 040_speichern_passwort (clean_web_ui); 285_simwerte (simvals_take); 639zzc_datentausch (tausch_who); 639zzd_bestimmen (bio_fetch)
- genutzt von: 1 Teilen
- Themen (CI): karte, programm
- Tests: `werkzeuge/bergkarte_test.gd`, `werkzeuge/bergkarte_test.py`, `werkzeuge/karte_hoehe_test.py`, `werkzeuge/karte_vollbild_test.py` · Selbsttest `bergkarte_selftest`

### `639zzzzzw_wildcamp.py` · 1159 Zeilen
«🏕 Wildcamp» auf der Offline-Karte (/karte, Schweiz und Bergtal) – Schutzgebiete aus den offenen Geodaten des Bundes (Wildruhezonen mit Schutzzeit und verbindlich / empfohlen, eidg. Jagdbanngebiete, Nationalpark, Wasser- und Zugvogelreservate, Moore, Auen) als Ebene mit Schaltern je Kategorie und Legende, nach Datum blass / kräftig, Antippen = Schutzzone und Kanton, Hinweise bei «Eigene Orte» und…
- Einstieg (Kopf): _639zzzzzw_routes() (ROUTE_HOOKS: /karte/wildcamp/<key>/<path:fp>, /api/karte/wildcamp (POST), /api/karte/wildcamp/punkt …), wc_dir(), wc_dl_dir(), wc_pinned()
- Entscheide (Kopf): Offline-Paket «Wildcamp» für die Schweizer Karte, Daten des Bundes mit Quellenangabe (Besitzer 22.11.2026)
- Funktionen: `wc_dir`, `wc_dl_dir`, `wc_pinned`, `wc_key`, `wc_on_host`, `wc_host_fit`, `wc_reset`, `wc_installed`, `wc_meta`, `wc_space_ok`, `wc_download`, `wc_delete`, `wc_mmdd`, `wc_aktiv`, `_wc_dm`, `wc_zeit`, `_wc_polys`, `_wc_ring_in`, `wc_in_polys`, `_wc_index`, `wc_idx`, `wc_berg`, `_wc_find`, `wc_hits`, `wc_kanton`, `wc_text`, `wc_kanton_info`, `wc_punkt`, `wc_linie`, `wc_state`, `_639zzzzzw_routes`, `wc_tx`, `kq_page`, `_help_wc`, `wildcamp_selftest`
- Routen: `/karte/wildcamp/<key>/<path:fp>`, `/api/karte/wildcamp (POST)`, `/api/karte/wildcamp/punkt`, `/api/karte/wildcamp/linie (POST)`, `/api/karte/wildcamp/berg`
- überschreibt: `kq_page` (639zzzzzt)
- wird überschrieben von: `kq_page` → 639zzzzzwt, 639zzzzzz
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzw_routes`
- nutzt: 639zzq_offline_karten (_kq_unzip, kq_free, kq_page, kq_role); 639zzzzzt_bergtal_karte (_bk_json, bk_in, bk_installed, bk_key); 639zzd_bestimmen (bio_fetch); 639zzx_karten_touren (kt_dist)
- Themen (CI): karte, programm
- Tests: `werkzeuge/bergkarte_test.gd`, `werkzeuge/karte_hoehe_test.py`, `werkzeuge/wildcamp_test.py` · Selbsttest `wildcamp_selftest`

### `639zzzzzwt_osm_pakete.py` · 807 Zeilen
Offline-Pakete aus OpenStreetMap auf der Karte (/karte, Schweiz) – «💧 Trinkwasser» (Trinkwasser / kein Trinkwasser / unklar) und «🏕 Draussen» (Übernachten, Rast, Versorgung, Sicherheit, Unterwegs): eine Lade- und Ebenen-Logik für alle Pakete, Gruppen schaltbar, Cluster bei kleinem Zoom, Antippen = Info, «Nächstes Trinkwasser» / «Nächste Übernachtung» mit Distanz, Richtung und Linie; Paket als Rel…
- Einstieg (Kopf): _639zzzzzwt_routes() (ROUTE_HOOKS: /karte/osm/<pk>/<key>/<path:fp>, /api/karte/osm (POST), /api/karte/osm/<pk>/naechstes), op_dir(), op_dl_dir(), op_groups()
- Entscheide (Kopf): OSM-Pakete, Quelle nur OpenStreetMap, Laden nur der Administrator (Besitzer, Fragebogen 29.11.2026)
- Funktionen: `op_dir`, `op_dl_dir`, `op_groups`, `op_need`, `op_pinned`, `op_key`, `op_on_host`, `op_host_fit`, `op_reset`, `op_installed`, `op_meta`, `op_space_ok`, `op_download`, `op_delete`, `op_dist`, `op_bearing`, `op_dir8`, `op_points`, `op_naechstes`, `op_state`, `_639zzzzzwt_routes`, `op_tx`, `kq_page`, `_help_op`, `osm_pakete_selftest`
- Routen: `/karte/osm/<pk>/<key>/<path:fp>`, `/api/karte/osm (POST)`, `/api/karte/osm/<pk>/naechstes`
- Einstellungen: `trinkwasser`, `draussen`
- überschreibt: `kq_page` (639zzzzzw)
- wird überschrieben von: `kq_page` → 639zzzzzz
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzwt_routes`
- nutzt: 639zzq_offline_karten (_kq_unzip, kq_free, kq_page, kq_role); 639zzd_bestimmen (bio_fetch)
- Themen (CI): karte, programm
- Tests: `werkzeuge/trinkwasser_test.py` · Selbsttest `osm_pakete_selftest`

### `639zzzzzx_waermebild_pruefen.py` · 1333 Zeilen
«Wärmebild prüfen und reparieren» (Mehr → Werkzeuge, nur Admin; Fenster: Einstellungen → Wärmebild): prüft Schritt für Schritt config.txt, /dev/spidev*, /dev/i2c-1, Gruppen, I2C-Scan, Treiber pysenxor (auch in einer venv), numpy / cv2 / picamera2 in einem eigenen Prozess, Pins, Kopfbild, Wärmebild; Reparaturen mit Bestätigung und Rückgängig; Pins der Thermal-90 wählbar.
- Einstieg (Kopf): _tcp_639zzzzzx() (TEXT_CHOICE_HOOKS), tc_config_path(), tc_config_flags(), tc_config_fixed(); Programmtext in der ZIP (TC_PY, zd_exec)
- Entscheide (Kopf): Wärmebild selbst prüfen und reparieren, keine Befehle tippen (Besitzer 28.11.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `_tcp_639zzzzzx`, `_tc_run`, `_tc_root`, `tc_config_path`, `tc_config_flags`, `tc_config_fixed`, `_tc_kind`, `tc_probe`, `tc_find_senxor`, `tc_i2c_scan`, `tc_pin_conflicts`, `tc_pinctrl`, `_tc_groups`, `_tc_step`, `thermal_check`, `tc_report`, `_tc_undo_load`, `_tc_undo_save`, `tc_undo_list`, `_tc_user_site`, `tc_fix`, `tc_job_view`, `_tc_say`, `_tc_senxor_url`, `tc_senxor_download`, `_tc_zip_find`, `tc_senxor_unpack`, `_tc_apt`, `_tc_senxor_probe`, `tc_senxor_install`, `tc_senxor_uninstall`, `thermal_check_routes`, `servo_routes`, `tl_status_text`, `_tc_tk_win`, `_tc_tk_build_section`, `thermal_check_selftest`
- Klassen: `_TcNoOtherHost` (1 Methoden)
- Routen: `/api/thermal_check (POST)`
- überschreibt: `App._build_section` (639zzzzzg); `servo_routes` (557); `tl_status_text` (560)
- wird überschrieben von: `App._build_section` → 639zzzzzzzl, 639zzzzzzzt_entwickler_kopie … (11 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzx`
- nutzt: 080_waermebild_modul (_thx_res, senxor_driver_path, senxor_explain, senxor_pins …); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 100_akku (ups_x12_pins); 145_selbstheilung (selfheal_restart); 200_erkennung_videoquellen (source_label); 400_ausschalten (power_action); 541_web_servo (servo_routes); 560_uebersetzungen_de (tl_status_text)
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/waermebild_pruefen_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `thermal_check_selftest`

### `639zzzzzz_karte_ch_3d.py` · 497 Zeilen
«2D / 3D» auf der Schweizer Karte (/karte, «🗺 Schweiz») – Gelände in 3D wie auf der Bergtal-Karte (neigen, drehen, Relief); Höhen-Kacheln (terrarium) rechnet MoveEye selbst aus dem Paket «Höhendaten Schweiz» (/karte/dem/…, Zwischenspeicher mit Grenze), oder nimmt das Relief der Topo-Karte.
- Einstieg (Kopf): _639zzzzzz_routes() (ROUTE_HOOKS: /karte/dem/<key>/<int:z>/<int:x>/<int:y>.png), kd_encode(), kd_decode(), kd_png()
- Entscheide (Kopf): Schweizer Karte in 3D, Schalter «2D | 3D» wie im Bergtal (Idee 42, Besitzer 28.11.2026)
- Funktionen: `kd_encode`, `kd_decode`, `kd_png`, `kd_wgs84`, `kd_bounds`, `_kd_gather`, `kd_heights`, `kd_key`, `kd_host`, `kd_on`, `kd_flat`, `kd_cache_dir`, `_kd_scan`, `kd_trim`, `_kd_room`, `kd_tile`, `kd_state`, `_639zzzzzz_routes`, `k3_tx`, `kq_page`, `_help_k3`, `karte3d_selftest`
- Routen: `/karte/dem/<key>/<int:z>/<int:x>/<int:y>.png`
- überschreibt: `kq_page` (639zzzzzwt)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzz_routes`
- nutzt: 639zzx_karten_touren (kh_file, kh_installed, kh_lv95, kh_path); 639zzq_offline_karten (kq_free, kq_page); 639zzd_bestimmen (bio_free_need)
- genutzt von: 1 Teilen
- Themen (CI): karte, programm
- Tests: `werkzeuge/karte_3d_test.py`, `werkzeuge/karte_umsehen_test.py` · Selbsttest `karte3d_selftest`

### `639zzzzzzd_kamera_drehen.py` · 521 Zeilen
«Bild drehen» für JEDE Kamera (Besitzer 28.11.2026) – Weitwinkel / Übersicht, Zusatzkameras (USB, Netzwerk, Simulator) und Wärmebild, wie bei der Hauptkamera 0 / 90 / 180 / 270° + spiegeln.
- Einstieg (Kopf): cam_turn_set(), cam_turn_zones(), cam_turn_list()
- Entscheide (Kopf): Bild drehen für jede Kamera (Besitzer 28.11.2026); «↻ Drehen» und «⇋ Spiegeln» auf jeder Kamerakarte (Besitzer 06.12.2026)
- Funktionen: `cam_fov_hv`, `_ct_sim_geom`, `cam_turn_set`, `cam_turn_zones`, `cam_turn_list`, `sx_routes`, `_ct_app_fov_box`, `_ct_tk_box`, `_help_ct`, `cam_turn_selftest`
- Routen: `/api/camturn (POST)`
- Einstellungen: `thermal_rotate`, `thermal_mirror`
- überschreibt: `App._fov_box` (582); `ThermalCam.sim_geom` (230); `cam_fov_hv` (318); `sx_routes` (639zzzzz_schlaf_wecken)
- wird überschrieben von: `sx_routes` → 639zzzzzzf, 639zzzzzzx
- nutzt: 200_erkennung_videoquellen (cam_turn_frame, cam_turn_get, cam_turn_is_main, source_label); 162_kopf_auto (kopf_ov_deg, kopf_ov_fov); 440_zusatzkameras (cam_name, cams_status); 639zzzzzzzzzzzzzc_kamera_pause (cam_name_set, cam_pause_set); 230_waermebild (ThermalCam); 318_blickwinkel (cam_fov_hv); 578_sicher (sx_routes)
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/kamera_drehen_test.py` · Selbsttest `cam_turn_selftest`

### `639zzzzzze_gopro_kern.py` · 1536 Zeilen
GoPro als Zusatzkamera – Grundgerüst (GOPRO, gopro_register_weg, gopro_quelle) und HERO8 über GoPro Labs (QR-Codes + RTMP-Live-Strom, Empfänger mediamtx).
- Einstieg (Kopf): _639zzzzzze_routes() (ROUTE_HOOKS: /gopro, /api/gopro (POST), /api/gopro/qr (POST)), gopro_register_weg(), gopro_dev(), gopro_start()
- Entscheide (Kopf): GoPro als Zusatzkamera, drei Wege (rtmp, ble, hero8_ble; Besitzer, Fragebogen 28.11.2026 #44)
- Funktionen: `gopro_cfg_dev`, `open_source`, `source_label`, `gopro_register_weg`, `_gp_weg_info`, `_gp_weg_ok`, `gopro_sync`, `gopro_dev`, `gopro_quelle`, `gopro_status`, `gopro_open`, `_gp_save`, `gopro_add`, `_gp_set`, `gopro_remove`, `gopro_start`, `gopro_stop`, `gopro_wache_an`, `_gp_wache`, `gopro_tick`, `gopro_meldung`, `_gp_hinweis`, `gopro_lan_ssid`, `gopro_netze`, `gopro_rtmp_path`, `gopro_rtmp_url`, `gopro_qr_text`, `_rx_dir`, `rx_arch`, `rx_mtx_exe`, `rx_ports`, `_rx_paths`, `rx_conf_text`, `_rx_local_url`, `rx_stop`, `_rx_manage`, `_rx_log_tail`, `_rx_popen`, `_rx_start_mtx`, `_rx_start_ff`, `_rx_ff_read`, `_rx_api`, `_rtmp_start`, `_rtmp_stop`, `_rtmp_status`, `rx_install_block`, `rx_install`, `_rx_install_run`, `_gp_req`, `_rx_fetch`, `mtx_info`, `gopro_state`, `_639zzzzzze_routes`, `_gp_app_source_box`, `_gp_tk_qr`, `gopro_tk_dialog`, `_help_gp`, `gopro_selftest`
- Routen: `/gopro`, `/api/gopro (POST)`, `/api/gopro/qr (POST)`
- überschreibt: `App._build_source_box` (570); `open_source` (639zzzzw_host_demo); `source_label` (591)
- wird überschrieben von: `_rx_paths` → 639zzzzzzf; `open_source` → 639zzzzzzzu
- startet beim Laden: atexit `rx_stop`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzze_routes`
- nutzt: 110_netz_wlan (local_ip, qr_png, qr_svg, wifi_ip); 440_zusatzkameras (cams_add, cams_remove, cams_status); 200_erkennung_videoquellen (_open_url, source_label); 639zzzzd_radio (_radio_prctl, _radio_pre); 040_speichern_passwort (settings_data); 210_demo (open_source); 420_webzugang_aufnahmen (_mediamtx_bin)
- genutzt von: 3 Teilen
- Themen (CI): programm, wandern
- Tests: `werkzeuge/gopro_hero8_test.py`, `werkzeuge/gopro_test.py` · Selbsttest `gopro_selftest`

### `639zzzzzzf_gopro_ble.py` · 1825 Zeilen
GoPro Hero 9 und neuer über Bluetooth (Open GoPro) – Suche, Koppeln, ein / aus, wach halten, Akku, Livestream (RTMP an MoveEye), Kamera-WLAN, Heim-WLAN mit COHN (Hero 12+), Wiederverbinden.
- Einstieg (Kopf): gpb_bleak(), gopro_ble_client(), gopro_ble_scan(), GpbError, GpbAssembler
- Entscheide (Kopf): Open GoPro über Bluetooth, Komplettpaket GoPro #44 (Besitzer 28.11.2026)
- Funktionen: `_help_gpb`, `_rx_paths`, `gpb_uuid`, `gpb_frames`, `_pb_varint`, `_pb_rv`, `pb_enc`, `pb_dec`, `_pb1`, `_pbs`, `gpb_tlv`, `gpb_lv`, `gpb_is_pb`, `gpb_match`, `gpb_bleak`, `gpb_adapter`, `_gpb_loop`, `_gpb_run`, `_gpb_secret`, `_gpb_log`, `gopro_ble_client`, `gopro_ble_scan`, `_gpb_path`, `gpb_load`, `gpb_save`, `gpb_model_no`, `_gpb_new`, `_gpb_dev`, `_gpb_set`, `_gpb_notify`, `_gpb_gone`, `_gpb_status_vals`, `_gpb_conn`, `_gpb_cmd`, `_gpb_pb`, `gpb_hwinfo`, `gpb_status`, `gpb_faehig_ok`, `gpb_model_id`, `gpb_pair`, `gpb_forget`, `gpb_power`, `_gpb_refresh`, `_gpb_wait`, `_gpb_host`, `_gpb_join`, `gpb_push_url`, `gpb_start`, `gpb_start_now`, `gpb_wlan`, `_gpb_start_rtmp`, `_gpb_start_ap`, `_gpb_nm_join`, `_gpb_http`, `_gpb_halt`, `gpb_stop`, `gpb_cohn_setup`, `gpb_cohn_get`, `gpb_watch`, `_gpb_watch_loop`, `_gpb_watch_one`, `gpb_install`, `gpb_scan_start`, `gpb_state`, `_gpb_job`, `gpb_action`, `sx_routes`, `_gpb_tk_win`, `_gpb_tk_more_bar`, `gopro_ble_selftest`
- Klassen: `GpbError` (0 Methoden), `GpbAssembler` (2 Methoden), `GoProBleClient` (10 Methoden)
- Routen: `/api/gopro/ble (POST)`
- überschreibt: `App._tk_more_bar` (639zzzzv_vorlesen); `_rx_paths` (639zzzzzze); `sx_routes` (639zzzzzzd)
- wird überschrieben von: `App._tk_more_bar` → 639zzzzzzx; `sx_routes` → 639zzzzzzx
- ergänzt: `App._gpb_win`
- nutzt: 639zzzzzze_gopro_kern (_rtmp_status, _rx_local_url, _rx_paths, gopro_add …); 110_netz_wlan (wifi_ip); 120_eigenes_wlan_uhr_ort (hotspot_password); 578_sicher (sx_routes)
- genutzt von: 3 Teilen
- Themen (CI): programm, wandern
- Tests: `werkzeuge/gopro_ble_test.py`, `werkzeuge/gopro_hero8_test.py` · Selbsttest `gopro_ble_selftest`

### `639zzzzzzg_gopro_hero8.py` · 922 Zeilen
GoPro Hero 8 über Bluetooth (inoffiziell) – wecken, GoPro-WLAN ein, Modus, Aufnahme über die älteren GoPro-BLE-Befehle; Vorschaubild über das GoPro-WLAN auf einem 2. WLAN-Stick (wlan1), Heim-WLAN (wlan0) bleibt. Weg «hero8_ble» für die GoPro-Anbindung (#44, Kern 639zzzzzze).
- Einstieg (Kopf): _639zzzzzzg_routes() (ROUTE_HOOKS: /api/gopro/hero8 (POST)), h8_cmd()
- Entscheide (Kopf): Hero 8 über Bluetooth, inoffiziell, mit 2. WLAN-Stick (Besitzer 28.11.2026, Komplettpaket #44)
- Funktionen: `h8_uuid`, `h8_scrub`, `_h8_log`, `h8_sticks`, `h8_stick`, `h8_home_clash`, `h8_conn_name`, `h8_nm_args`, `h8_wifi_up`, `h8_route_ok`, `h8_wifi_down`, `h8_ble_ok`, `h8_ble`, `h8_scan`, `_h8_resp_ok`, `h8_ble_session`, `h8_addr`, `h8_cmd`, `h8_http`, `h8_stream_start`, `h8_battery`, `_h8_free_port`, `_h8_dev`, `_h8_set`, `_h8_connect`, `_h8_sock`, `_h8_loop`, `h8_start`, `h8_source`, `h8_stop`, `h8_status`, `h8_bereit`, `h8_api`, `_639zzzzzzg_routes`, `_help_h8`, `h8_selftest`
- Klassen: `_H8G2` (5 Methoden)
- Routen: `/api/gopro/hero8 (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzg_routes`
- nutzt: 110_netz_wlan (_nm_split, _run, wifi_backend); 639zzzzzzf_gopro_ble (gopro_ble_client, gopro_ble_scan, gpb_bleak); 579b_nacht_testlauf (_nacht_role, nacht_may); 150_zweites_wlan_tv_netzcheck (wifi_adapters); 639zzzzzze_gopro_kern (gopro_register_weg)
- genutzt von: 1 Teilen
- Themen (CI): programm, wandern
- Tests: `werkzeuge/gopro_hero8_test.py` · Selbsttest `h8_selftest`

### `639zzzzzzh_karte_hoehe.py` · 220 Zeilen
Ansicht «Höhe» auf der Karte (/karte) – farbige Höhenlinien («Linien») oder eingefärbtes Gelände («Fläche») mit einer Farbskala, die sich dem sichtbaren Gelände anpasst, genaue Höhe beim Antippen.
- Einstieg (Kopf): HOEHE_JS (window.KQ: pref / setPref "hoehe", hoeheArt / setHoeheArt "linien" | "flaeche", hoeheDa, hoeheAt, hoeheStil, hoeheMap), _pf_639zzzzzzh (PAGE_FILTERS)
- Entscheide (Kopf): Ansicht «Höhe» mit Linien / Fläche, Farben aus der Skizze, Skala passt sich dem sichtbaren Gelände an (statt fest), Höhe beim Antippen, graue Schutzgebiete (Besitzer 23.12.2026); Bedienung (Ebenen-Knopf) in einem anderen Teil
- Funktionen: `_pf_639zzzzzzh`, `_help_hoehe`, `hoehe_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzzzzh`
- nutzt: 639zzq_offline_karten (kq_page)
- Themen (CI): karte, programm
- Tests: `werkzeuge/karte_hoehe_test.py` · Selbsttest `hoehe_selftest`

### `639zzzzzzi_karte_flug.py` · 556 Zeilen
«Tour abspielen» auf der 3D-Karte (/karte) – die Kamera fliegt schräg von hinten der Tour nach, die Linie zeigt das Tempo in fünf Farben, Höhenprofil zum Spulen, auch im Vollbild.
- Einstieg (Kopf): FLUG_JS (window.KF: knopf(tour, zeile), start(tour), ende()), kf_tour(tour) (GET /api/touren?id=…&flug=1 in 639zzx)
- Entscheide (Kopf): Kamera schräg von hinten, 1–3 Min. je nach Länge, fünf Tempofarben, Knöpfe verschwinden nach 3 s, auch im Vollbild (Besitzer 23.12.2026, 14:15)
- Funktionen: `_help_flug`, `_pf_639zzzzzzi`, `flug_selftest`, `_kf_clean`, `_kf_unpause`, `_kf_glatt`, `_kf_at`, `_kf_skala`, `_kf_mvt`, `_kf_pois`, `_kf_vi`, `_kf_huetten`, `kf_orte`, `kf_tour`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzzzzi`
- nutzt: 639zzq_offline_karten (kq_db, kq_on, kq_page, kq_pm); 639zzx_karten_touren (kt_clean, kt_dist, kt_parse)
- genutzt von: 1 Teilen
- Themen (CI): karte, programm
- Tests: `werkzeuge/karte_flug_test.py` · Selbsttest `flug_selftest`

### `639zzzzzzj_karte_umsehen.py` · 348 Zeilen
«Umsehen» auf der 3D-Karte (/karte) – das Handy drehen und neigen steuert den Blick vom eigenen Standort aus, mit Höhen-Regler, Kompass, Gipfeln mit Höhe und Entfernung.
- Einstieg (Kopf): UM_JS (window.KU: start(), ende()), ku_namen() (GET /karte/namen/<key>.json)
- Entscheide (Kopf): drehen = Richtung, neigen = Blick, Höhe 2–1000 m (Start 120 m), Finger korrigiert den Kompass, Standort bleibt im Browser (Besitzer 23.12.2026, 17:02)
- Funktionen: `_pf_639zzzzzzj`, `_help_um`, `umsehen_selftest`, `ku_key`, `ku_namen`, `_639zzzzzzj_routes`
- Routen: `/karte/namen/<key>.json`
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzzzzj`, `ROUTE_HOOKS` ← `_639zzzzzzj_routes`
- nutzt: 639zzq_offline_karten (kq_db, kq_on, kq_page)
- Themen (CI): karte, programm
- Tests: `werkzeuge/karte_umsehen_test.py` · Selbsttest `umsehen_selftest`

### `639zzzzzzw_wandern_aufnahme.py` · 1641 Zeilen
Modus «🥾 Wandern / Tour» – Tour starten / beenden, Kamerawahl, Zeitraffer und Ereignis-Clips je Kamera, GoPro-Aufnahme auf deren Karte (Hero 8 über Bluetooth, Open GoPro, Labs) und Abschnitte holen, Spur, Hand-Marken, Speicherwarnung.
- Einstieg (Kopf): _639zzzzzzw_routes() (ROUTE_HOOKS: /wandern, /api/wandern (POST), /wandern/datei/<tid>/<path:p>), wandern_clap_listens(), wandern_marke(), wandern_tk_dialog()
- Entscheide (Kopf): Modus «🥾 Wandern / Tour» neben «Eigene Einstellungen», ruhig wie «Transport / Ruhe», dazu Aufnahme (Besitzer, Fragebogen 29.11.2026)
- Funktionen: `wandern_on`, `wandern_clap_listens`, `mode_set`, `mode_disarms`, `mode_state`, `led_button_event`, `clap_action`, `qrk_make_param`, `qrk_what`, `qrk_exec`, `_wd_extracam_process_hook`, `wandern_dir`, `_wd_now`, `_wd_log`, `_wd_write_json`, `_wd_save`, `wandern_lesen`, `wandern_tour`, `wandern_touren`, `_wd_art`, `wandern_kameras`, `_wd_grab`, `_wd_fit`, `_wd_frei_mb`, `_wd_push`, `_wd_check_frei`, `wandern_spur`, `_wd_spur_tick`, `_wd_gp_rec_h8`, `_wd_gp_medien_h8`, `_wd_gp_rec_ble`, `_wd_gp_medien_ble`, `_wd_gp_rec_rtmp`, `_wd_http`, `_wd_gp_liste`, `_wd_gp_kette`, `_wd_ffprobe_dauer`, `_wd_gp_eintrag`, `wandern_gopro_abschnitt`, `_wd_store`, `_wd_gp_start`, `_wd_gp_stop`, `wandern_start`, `_wd_resume`, `wandern_ende`, `_wd_zr_video`, `_wd_abschluss`, `wandern_ereignis`, `wandern_marke`, `_wd_clip_open`, `_wd_clip_close`, `_wd_clip_put`, `_wd_feed`, `_wd_thread`, `_wd_loop`, `_wd_hint`, `wandern_state`, `wandern_api`, `_639zzzzzzw_routes`, `wandern_tk_dialog`, `_help_wd`, `wandern_selftest`
- Klassen: `_WdProxy` (3 Methoden)
- Routen: `/wandern`, `/api/wandern (POST)`, `/wandern/datei/<tid>/<path:p>`
- Einstellungen: `wandern_kams`, `wandern_zr_s`, `wandern_clip_vor`, `wandern_clip_nach`, `wandern_warn_mb`, `wandern_stop_mb`, `wandern_klatschen`, `wandern_knopf`, `wandern_aktiv`
- überschreibt: `ExtraCam._process` (639zzi); `clap_action` (250); `led_button_event` (163a); `mode_disarms` (135); `mode_set` (130); `mode_state` (639zzzw); `qrk_exec` (639zzp); `qrk_make_param` (639zzzzk_claude_sprache); `qrk_what` (639zzzzk_claude_sprache)
- wird überschrieben von: `clap_action` → 639zzzzzzzl; `led_button_event` → 639zzzzzzzl; `qrk_exec` → 639zzzzzzzl; `qrk_make_param` → 639zzzzzzzl; `qrk_what` → 639zzzzzzzl
- startet beim Laden: Thread `_wd_resume`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzw_routes`
- nutzt: 639zzzzzze_gopro_kern (_gp_set, gopro_dev, gopro_start, gopro_stop); 130_scharf_profile_modi (disarm, mode_set, mode_state); 639zzp_qr_karten (qrk_exec, qrk_make_param, qrk_what); 639zzzzzzf_gopro_ble (_gpb_cmd, _gpb_conn, _gpb_dev); 163a_status_led (led_button_event, led_flash); 420_webzugang_aufnahmen (open_writer, rec_dir); 135_schutz (mode_disarms); 250_klatschen_bluetooth_ton (clap_action) · +3 Teile
- genutzt von: 3 Teilen
- Themen (CI): medien, programm, wandern
- Tests: `werkzeuge/wandern_aufnahme_test.py` · Selbsttest `wandern_selftest`

### `639zzzzzzx_wandern_highlights.py` · 1980 Zeilen
«🥾 Wandern / Tour» – Highlights und Tour-Video (W2): Erkennung (Aussicht / Weitblick, Himmel, Sonnenauf- und -untergang, Gipfel und Pause aus Spur und Höhe, Hand-Marken, Lachen / Jubeln, Wasser, schnelle Bewegung) mit Punkten, automatischer Vorschlag beim Tour-Ende + Push «Video fertig», Auswahl-Seite /wandern/video (Web + Fenster), Schnitt mit ffmpeg (kurz 9:16 mit mitlaufendem Zuschnitt, mittel…
- Einstieg (Kopf): wh_root(), wh_tour_dir(), wh_out_dir()
- Entscheide (Kopf): Highlights ohne Tiere und ohne Musik; Zusammenschnitt kurz 9:16 oder mittel 16:9 (Besitzer, Fragebogen 29.11.2026)
- Funktionen: `wh_root`, `_wh_json`, `_wh_write`, `wh_tour_dir`, `wh_out_dir`, `_wh_in`, `wh_spur_read`, `wh_tour`, `wh_tours`, `wh_ffmpeg`, `wh_probe`, `_wh_nice`, `wh_alarm_now`, `_wh_wait_alarm`, `wh_run`, `wh_frames`, `wh_audio`, `_wh_clip`, `_wh_tri`, `wh_frame_feats`, `wh_interest_x`, `wh_laugh_events`, `_wh_dist`, `wh_track_events`, `wh_spur_at`, `_wh_sun_kind`, `wh_file_time`, `wh_signals`, `wh_points`, `wh_runs`, `wh_combine`, `wh_sources`, `wh_thumb`, `wh_analyse`, `wh_default_schnitt`, `wh_schnitt_clean`, `wh_plan`, `_wh_text`, `wh_overlay`, `wh_track_crop`, `wh_segment`, `wh_render`, `wh_job_state`, `wh_start`, `wh_cancel`, `wh_push_ready`, `wh_tour_ended`, `wh_watch_step`, `wh_watch_start`, `wh_live_bild`, `wh_live_report`, `wh_live_summit`, `_wh_live_summit_check`, `_wh_on_end`, `wh_state`, `_wh_tour_label`, `wh_action`, `sx_routes`, `wh_page`, `_wh_tk_win`, `_wh_tk_more_bar`, `_help_wh`, `wandern_highlights_selftest`
- Routen: `/wandern/video`, `/api/wandern/video (POST)`, `/wandern/media/<tid>/<path:fp>`
- überschreibt: `App._tk_more_bar` (639zzzzzzf); `sx_routes` (639zzzzzzf)
- ergänzt: `App._wh_win`
- nutzt: 030_zonen_anwesenheit_zeitplaene (sun_times); 066_alarm_extras (alx_base); 420_webzugang_aufnahmen (rec_dir); 578_sicher (sx_routes)
- Themen (CI): programm, wandern
- Tests: `werkzeuge/wandern_highlights_test.py` · Selbsttest `wandern_highlights_selftest`

### `639zzzzzzzl_lade_led_rgb.py` · 1163 Zeilen
RGB-Lade-LED (PCA9685 Kanal 8/9/10, frei wählbar) in der gemeinsamen Blinksprache – Akkustand als 1 Blitz alle 10 s (grün / gelb / orange / rot, Schwellen einstellbar), lädt = atmen, voll am Netz = grün 1 Min., Solar = türkis atmen, Netz ohne Akku = blau, Abschalten droht = rot schnell, zu heiss / Akku-Chip weg = rot/blau im Wechsel; «Akkustand zeigen auf …» (Taste «Alarm quittieren» ohne Alarm,…
- Einstieg (Kopf): _tcp_639zzzzzzzl() (TEXT_CHOICE_HOOKS), cled_tap(), cled_channels()
- Entscheide (Kopf): Gemeinsame Blinksprache beider LEDs, RGB-Lade-LED an PCA9685 (Besitzer 01.12.2026); «Akkustand zeigen» nicht über «Schutz» (01.12.2026)
- Funktionen: `_cled_int`, `cled_colour`, `cled_level_col`, `cled_night_rule`, `cled_mode`, `cled_frame`, `cled_inputs`, `cled_tick`, `cled_label`, `cled_shows`, `cled_tap`, `cled_test`, `cled_channels`, `cled_channel_conflict`, `cled_pca_write`, `_cled_hw_lights`, `led_button_event`, `cled_clap_pairs`, `cled_clap_conflict`, `clap_action`, `qrk_make_param`, `qrk_what`, `qrk_exec`, `cled_inputs_text`, `_cled_choice_pairs`, `_tcp_639zzzzzzzl`, `cled_api`, `cled_routes`, `led_routes`, `_cled_tk_build_section`, `_cled_tk_panel`, `cled_web_de_refresh`, `led_rate_max`, `blink_selftest`
- Routen: `/api/cled (POST)`
- Einstellungen: `cled_on`, `cled_ch_r`, `cled_ch_g`, `cled_ch_b`, `cled_common`, `cled_bright`, `cled_night`, `cled_night_bright`, `cled_pct_hi`, `cled_pct_mid`, `cled_pct_low`, `cled_level_s`, `cled_full_s`, `cled_hot_c`, `cled_col_hi`, `cled_col_mid`, `cled_col_low`, `cled_col_crit`, `cled_col_solar`, `cled_col_full`, `cled_col_mains`, `cled_col_shutdown`, `cled_col_fault1`, `cled_col_fault2`, `cled_sig_level`, `cled_sig_charging`, `cled_sig_solar`, `cled_sig_full`, `cled_sig_mains`, `cled_sig_shutdown`, `cled_sig_fault`, `cled_tap_clap`, `cled_tap_qr`, `cled_tap_ack`, `cled_tap_gpio`
- überschreibt: `App._build_section` (639zzzzzx); `Hardware._lights` (639zzz); `clap_action` (639zzzzzzw); `led_button_event` (639zzzzzzw); `led_routes` (599c); `qrk_exec` (639zzzzzzw); `qrk_make_param` (639zzzzzzw); `qrk_what` (639zzzzzzw)
- wird überschrieben von: `App._build_section` → 639zzzzzzzt_entwickler_kopie, 639zzzzzzzt_pi_claude … (10 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzzzl`
- nutzt: 163a_status_led (_led_int, led_button_event, led_channel_conflict, led_channels …); 599c_fenster_led (_LedFakePCA, led_routes, led_web_de_refresh); 639zzp_qr_karten (qrk_exec, qrk_make_param, qrk_what); 070_hardware_servos_licht (is_dark, light_out_pairs); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 080_waermebild_modul (Hardware); 105_akku_sparen (batt_save_active); 250_klatschen_bluetooth_ton (clap_action) · +3 Teile
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/led_blinksprache_test.py` · Selbsttest `blink_selftest`

### `639zzzzzzzp_pdf_einrichten.py` · 391 Zeilen
«PDF lesen einrichten» – pdftotext (Paket poppler-utils) für Claude (Rucksack-Ordner «🤖 Claude») und das Vorlesen: Zeile in der Selbstdiagnose, Knopf im Chat und in der Selbstdiagnose (nur Administrator), einmal nach einem Update still im Hintergrund versuchen; auf dem Host (Webspace) nur eine Meldung.
- Einstieg (Kopf): _ra_639zzzzzzzp_pdf_einrichten() (ROLE_HOOKS), _639zzzzzzzp_routes() (ROUTE_HOOKS: /api/pdf_tools (POST)), pdf_which(), pdf_missing_note()
- Entscheide (Kopf): pdftotext (poppler-utils) selbst installieren, damit Claude PDFs im Rucksack lesen kann (Besitzer 03.12.2026)
- Funktionen: `pdf_which`, `pdf_ready`, `pdf_on_host`, `_pdf_root`, `pdf_quiet`, `pdf_offline`, `pdf_why`, `_pdf_run`, `_pdf_work`, `pdf_install`, `pdf_status`, `pdf_missing_note`, `_pdf_auto_file`, `pdf_auto_due`, `_pdf_auto_mark`, `pdf_auto_tick`, `_pdf_auto_worker`, `health_check`, `cc_state`, `_ra_639zzzzzzzp_pdf_einrichten`, `_639zzzzzzzp_routes`, `pdf_selftest`
- Routen: `/api/pdf_tools (POST)`
- überschreibt: `cc_state` (639zzzzk_claude_zzzzzzz_profile); `health_check` (639zzzzw_host_demo)
- wird überschrieben von: `health_check` → 639zzzzzzzzzzt
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzp_pdf_einrichten`, `ROUTE_HOOKS` ← `_639zzzzzzzp_routes`
- nutzt: 120_eigenes_wlan_uhr_ort (health_check); 210_demo (_is_pi); 639zzzh_homepage (hp_quiet); 639zzzzk_claude_chat (cc_state)
- genutzt von: 2 Teilen
- Themen (CI): blinki, medien, programm
- Tests: `werkzeuge/pdf_einrichten_test.py`, `werkzeuge/rollen_gleich_test.py` · Selbsttest `pdf_selftest`

### `639zzzzzzzs_statusbox.py` · 1048 Zeilen
Status-Anzeige am Pi-Bildschirm (Besitzer 01.12.2026): kleines Kästchen immer obenauf, verschiebbar, eigener Prozess (grün «MoveEye läuft» / rot «Web nicht erreichbar» oder «MoveEye läuft nicht» / gelb «startet»), Zuschauer, Schutz, Version, aufklappbare Details (CPU, Temperatur, RAM, Akku, SD-Karte, Netz, Kameras, Aufnahme, letzte Meldung, Web); Klick öffnet das Fenster oder die Webseite; Schalt…
- Einstieg (Kopf): STATUSBOX_SRC (eigener Prozess), statusbox_raise_poll(), _statusbox_waiter()
- Entscheide (Kopf): Status-Anzeige am Pi-Bildschirm als eigener Prozess (Besitzer 01.12.2026)
- Funktionen: `statusbox_wanted`, `statusbox_paths`, `_sbox_write`, `statusbox_texts`, `_sbox_gb`, `statusbox_lines`, `statusbox_data`, `statusbox_conf`, `statusbox_desktop`, `statusbox_python`, `statusbox_running`, `statusbox_install`, `statusbox_launch`, `statusbox_systemd_run`, `statusbox_stop`, `statusbox_tick`, `statusbox_loop`, `_statusbox_waiter`, `statusbox_raise_poll`, `_help_sbox`, `statusbox_selftest`
- startet beim Laden: Thread `_statusbox_waiter`
- nutzt: 145_selbstheilung (web_ok_state, webprobe_start, webwatch_decide); 639zx_sim_intern (_simpi_display, _simpi_user); 065_nachrichten (msglog_list); 110_netz_wlan (local_ip); 135_schutz (protect_level); 290_simulator_verbindung (viewers_now); 390_protokoll_bedienermodus (toolmode_on); 440_zusatzkameras (cams_status) · +1 Teile
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/statusbox_test.py` · Selbsttest `statusbox_selftest`

### `639zzzzzzzt_dateimanager.py` · 1825 Zeilen
Dateimanager im Digitalen Rucksack – Auswählen (Antippen, am PC Shift / Strg) mit Leiste unten (Verschieben, Kopieren, Umbenennen, Löschen, «Für alle ⇄ Nur ich», Auswahl als ZIP), Ordner umbenennen / verschieben (mit Inhalt, Unterordner überall), Ziehen & Ablegen am PC, Papierkorb 30 Tage, Rückgängig, Datei-Info, Speicher.
- Einstieg (Kopf): _639zzzzzzzt_dateimanager_routes() (ROUTE_HOOKS: /tausch/zip/<tok>), dm_trash_file()
- Entscheide (Kopf): Auswahlmodus und Ordner im Rucksack wie ein Dateimanager (Besitzer, Fragebogen 05.12.2026)
- Funktionen: `dm_now`, `_dm_claude`, `dm_protected`, `_dm_dir`, `dm_parent`, `dm_base`, `dm_join`, `dm_in_tree`, `dm_subtree`, `dm_path_err`, `dm_unique`, `dm_valid_path`, `dm_unique_dir`, `dm_clean_dir`, `dm_can_change`, `dm_dir_can_change`, `dm_target_err`, `_dm_sel`, `_dm_save`, `_dm_where`, `_dm_tdir`, `dm_trash_load`, `_dm_timer`, `_dm_groups_save`, `dm_trash_file`, `_dm_purge`, `_dm_groups_tidy`, `dm_expire`, `dm_trash_vis`, `dm_trash_can`, `_dm_trash_size`, `_dm_mkpath`, `_dm_restore_one`, `dm_restore`, `dm_purge_act`, `dm_empty`, `dm_trash_list`, `tausch_delete`, `tausch_rmdir`, `dm_rmdir`, `dm_trash_act`, `dm_retree`, `_dm_tree_len_err`, `dm_rename`, `dm_rename_dir`, `_dm_check_move`, `dm_move`, `dm_undo_move`, `dm_copy`, `dm_info`, `_dm_arc`, `dm_zip_prep`, `dm_zip_stream`, `tausch_list`, `dm_list_extra`, `tausch_usage`, `tausch_mkdir`, `_639zzzzzzzt_dateimanager_routes`, `tausch_page_html`, `_help_dm`, `dm_selftest`
- Klassen: `_DmSink` (4 Methoden)
- Routen: `/tausch/zip/<tok>`
- überschreibt: `tausch_delete` (639zzzzv_vorlesen); `tausch_list` (639zzzzk_claude_werkzeuge); `tausch_mkdir` (639zzzzk_claude_werkzeuge); `tausch_page_html` (639zzzzv_vorlesen); `tausch_rmdir` (639zzzzk_claude_werkzeuge); `tausch_usage` (639zzc)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzt_dateimanager_routes`
- nutzt: 639zzc_datentausch (_tz_extra_room, _tz_folders_save, _tz_load, _tz_meta_ok …); 639zzzzv_vorlesen (vl_forget, vl_stop); 639zzzzk_claude_werkzeuge (ccf_is_mine)
- genutzt von: 1 Teilen
- Themen (CI): programm, rechte
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `dk_selftest` (639zzzzzzzt_entwickler_kopie), `dm_selftest`

### `639zzzzzzzt_entwickler_kopie.py` · 1513 Zeilen
«Entwickler-Kopie» – eine Kopie des ganzen Repositorys (git clone) für eigene Änderungen mit Claude Code, Einstellungen › System & Updates (Web + Fenster, nur Administrator); auffrischen nie überschreibend, nach einem MoveEye-Update von selbst, mit Frage bei eigenen Änderungen.
- Einstieg (Kopf): _ra_639zzzzzzzt_entwickler_kopie() (ROLE_HOOKS), _639zzzzzzzt_entwickler_kopie_routes() (ROUTE_HOOKS: /api/devcopy (POST)), dk_platform(), dk_quiet(), dk_free(); Programmtext in der ZIP (DK_PY, zd_exec)
- Entscheide (Kopf): Entwickler-Kopie auf dem Pi, nach jedem Release von selbst auffrischen (Besitzer 05.12.2026); Einsendungen mit notiz.md (05.12.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
- Funktionen: `dk_url`, `dk_git`, `dk_home`, `dk_on_host`, `dk_platform`, `dk_quiet`, `dk_free`, `dk_min_free`, `_dk_fmt`, `_dk_inside`, `dk_check_dir`, `dk_push`, `_dk_t`, `_ra_639zzzzzzzt_entwickler_kopie`, `_dk_env`, `dk_run`, `dk_why`, `_dk_same_url`, `dk_info`, `_dk_date`, `dk_newer`, `_dk_remote_work`, `dk_remote_tick`, `_dk_file`, `dk_mem`, `dk_mem_set`, `dk_ask`, `_dk_done`, `_dk_create`, `_dk_fetch`, `_dk_refresh`, `_dk_work`, `dk_start`, `dk_choice`, `dk_auto_due`, `dk_auto_tick`, `_dk_auto_worker`, `dk_state`, `dk_set_dir`, `dk_api`, `dk_secret_values`, `dk_secret_hit`, `dk_gh_api`, `dk_gh_web`, `dk_changes`, `dk_sub_name`, `_dk_gh`, `dk_gh_why`, `dk_token_set`, `dk_token_test`, `dk_notiz`, `_dk_submit_work`, `dk_submit`, `_639zzzzzzzt_entwickler_kopie_routes`, `_dk_tk_build_section`, `_dk_tk_panel`, `_dk_tk_submit`, `_help_dk`, `dk_selftest`
- Routen: `/api/devcopy (POST)`
- Einstellungen: `devcopy_dir`, `devcopy_gh_token`
- überschreibt: `App._build_section` (639zzzzzzzl)
- wird überschrieben von: `App._build_section` → 639zzzzzzzt_pi_claude, 639zzzzzzzt_tailscale_zert … (9 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzt_entwickler_kopie`, `ROUTE_HOOKS` ← `_639zzzzzzzt_entwickler_kopie_routes`
- nutzt: 639zzc_datentausch (tausch_fmt, tausch_limits); 210_demo (_is_pi); 639zzzh_homepage (hp_quiet)
- genutzt von: 3 Teilen
- Themen (CI): pi-claude, programm
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/rollen_gleich_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/zusatzdaten_test.py` · Selbsttest `dk_selftest`, `dm_selftest` (639zzzzzzzt_dateimanager)

### `639zzzzzzzt_pi_claude.py` · 3727 Zeilen
«Claude Code einrichten» (Anthropic-Schlüssel aus MoveEye nach Rückfrage in ~/.config/claude-api/key, Kurzbefehl claude-api) und «Aufträge an den Pi-Claude» (auftraege/ auf GitHub, ▶ Starten nur nach Klick, claude -p in der Entwickler-Kopie mit Budget, Ergebnis als Einsendung), in Einstellungen › System & Updates › Entwickler-Kopie (Web + Fenster, nur Administrator).
- Einstieg (Kopf): _ra_639zzzzzzzt_pi_claude() (ROLE_HOOKS), _639zzzzzzzt_pi_claude_routes() (ROUTE_HOOKS: /api/piclaude (POST)), pc_paths(), pc_home_dirs(), pc_login_claude()
- Entscheide (Kopf): Claude Code direkt auf dem Pi und Aufträge an den Pi-Claude (Besitzer 05.12.2026); Playwright und Git-Name auf dem Pi (09.12.2026); Live-Infos laufender Aufträge (letzter Schritt, Kosten bisher / Budget, Restzeit / Zeitlimit, geänderte Dateien, pa_live; Push auch wenn ein Auftrag gar nicht starten konnte) – Auftrag «2026-12-19_pi-auftraege-mehr-infos» (Codewort 19.12.2026)
- Funktionen: `_ra_639zzzzzzzt_pi_claude`, `update_wait_reason`, `_help_pc`, `pa_lesen`, `pa_lesen_dirs`, `pc_paths`, `pc_home_dirs`, `_pc_exe`, `pc_login_claude`, `pc_claude`, `_pc_cli`, `pc_version`, `pc_flags`, `pc_mw_key`, `pc_key_file`, `pc_short_ok`, `pc_path_ok`, `pc_script`, `_pc_write`, `pc_setup`, `pc_inst_url`, `pc_user`, `pc_other_install`, `pc_inst_why`, `pc_scrub`, `pc_inst_path`, `_pc_inst_fetch`, `_pc_inst_work`, `pc_api_target`, `pc_api_sync`, `pc_install`, `_pa_file`, `pa_mem`, `pa_mem_put`, `pa_task_set`, `_pa_get`, `pa_parse`, `pa_mins`, `pa_push`, `pa_senders`, `pa_senders_set`, `_pa_commit_who`, `pa_senders_init`, `pa_origin`, `_pa_seen_cap`, `pa_seen_add`, `pa_trim`, `_pa_poll_work`, `pa_poll`, `_pa_poll_loop`, `pa_update_wait`, `pa_ready`, `pa_par`, `pa_par_set`, `pa_limit`, `pa_full`, `pa_busy_msg`, `_pa_take_slot`, `pa_oldest`, `pa_want`, `pa_deps_missing`, `_pa_b64`, `_pa_refs`, `_pa_notiz_of`, `pa_notiz_head`, `_pa_subs`, `_pa_erledigt`, `pa_fertig_erledigt`, `pa_fertig_notiz`, `_pa_remote_done`, `_pa_git_free`, `_pa_git_done`, `_pa_ident`, `pa_git_ident`, `pa_wt_path`, `_pa_wt_mine`, `pa_wt_remove`, `pa_wt_add`, `pa_wt_park`, `_pa_pids` … (+52)
- Routen: `/api/piclaude (POST)`
- Einstellungen: `pa_senders`
- überschreibt: `App._build_section` (639zzzzzzzt_entwickler_kopie); `update_wait_reason` (390)
- wird überschrieben von: `App._build_section` → 639zzzzzzzt_tailscale_zert, 639zzzzzzzu … (8 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzt_pi_claude`, `ROUTE_HOOKS` ← `_639zzzzzzzt_pi_claude_routes`
- nutzt: 639zzzzzzzt_entwickler_kopie (_dk_date, _dk_fetch, _dk_gh, _dk_inside …); 639zzzzk_claude_zz_kosten (ck_check_warn, ck_cost, ck_load, ck_price_for …); 639zzzzk_claude_chat (cc_load, cc_new, cc_save); 210_demo (_is_pi); 390_protokoll_bedienermodus (update_wait_reason)
- genutzt von: 2 Teilen
- Themen (CI): blinki, pi-claude, programm
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/pi_claude_install_test.py`, `werkzeuge/pi_claude_test.py`, `werkzeuge/rollen_gleich_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/uebergabe_test.py` · Selbsttest `dk_selftest` (639zzzzzzzt_entwickler_kopie), `dm_selftest` (639zzzzzzzt_dateimanager), `pi_claude_selftest`

### `639zzzzzzzt_tailscale_zert.py` · 505 Zeilen
echtes https-Zertifikat über Tailscale («tailscale cert <name>.ts.net») für die sichere Seite (https), in DATA_DIR (0600), selbst erneuert, Rückfall auf das selbst ausgestellte Zertifikat; Anzeige in Netz & Zugang › Web-Stream (Web + Fenster).
- Einstieg (Kopf): _ra_639zzzzzzzt_tailscale_zert() (ROLE_HOOKS), _639zzzzzzzt_tailscale_zert_routes() (ROUTE_HOOKS: /api/ts_cert (POST)), tsc_files(), tsc_on(), tsc_until()
- Entscheide (Kopf): Tailscale-Zertifikat statt selbst ausgestelltem, Auftrag «2026-12-06_tailscale-zertifikat» (freigegeben vom Besitzer)
- Funktionen: `tsc_files`, `tsc_on`, `tsc_until`, `tsc_name_of`, `tsc_valid`, `tsc_status_json`, `tsc_split_pem`, `_tsc_user`, `tsc_why`, `_tsc_write`, `tsc_fetch`, `tsc_apply`, `tsc_using`, `tsc_check`, `_tsc_worker`, `ensure_cert`, `tsc_state`, `_ra_639zzzzzzzt_tailscale_zert`, `_639zzzzzzzt_tailscale_zert_routes`, `_tsc_tk_build_section`, `_help_tsc`, `tsc_selftest`
- Routen: `/api/ts_cert (POST)`
- überschreibt: `App._build_section` (639zzzzzzzt_pi_claude); `ensure_cert` (420)
- wird überschrieben von: `App._build_section` → 639zzzzzzzu, 639zzzzzzzzv … (7 Teile, zuletzt 639zzzzzzzzzzzp)
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzt_tailscale_zert`, `ROUTE_HOOKS` ← `_639zzzzzzzt_tailscale_zert_routes`
- nutzt: 110_netz_wlan (_run); 420_webzugang_aufnahmen (ensure_cert)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/claude_ordner_test.py`, `werkzeuge/dateimanager_test.py`, `werkzeuge/entwickler_kopie_test.py`, `werkzeuge/rollen_gleich_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `dk_selftest` (639zzzzzzzt_entwickler_kopie), `dm_selftest` (639zzzzzzzt_dateimanager), `tsc_selftest`

### `639zzzzzzzu_testversion.py` · 1607 Zeilen
«Testversion» – die Entwickler-Kopie (639zzzzzzzt) bauen und NEBEN dem echten MoveEye starten (eigener Port, eigene Datenkopie, ohne Hardware, Standbild vom echten MoveEye), oder «Auf Testversion wechseln» (echtes MoveEye pausiert ganz, die Testversion läuft an seiner Stelle mit Hardware; ein Wächter im echten MoveEye bringt es zurück).
- Einstieg (Kopf): _ra_639zzzzzzzu_testversion() (ROLE_HOOKS), _639zzzzzzzu_routes() (ROUTE_HOOKS: /api/testv_child (POST), /api/testversion (POST)), testv_base(), testv_state_file(), testv_back_file(), TestvStill
- Entscheide (Kopf): Testversion neben dem echten MoveEye, ohne Hardware, Kamera als Standbild, Rückweg 10 Min. (Besitzer 05.12.2026)
- Funktionen: `_testv_envf`, `testv_base`, `testv_state_file`, `testv_back_file`, `testv_port`, `testv_hours`, `_testv_json_write`, `_testv_json_read`, `testv_copy`, `testv_copy_version`, `testv_build`, `testv_clean_cfg`, `testv_fixed`, `testv_prepare_data`, `_testv_env`, `_testv_args`, `_testv_kill`, `testv_probe`, `_testv_port_free`, `_testv_done`, `testv_running`, `testv_feed`, `_testv_side_loop`, `_testv_side_work`, `testv_start`, `testv_stop`, `testv_ackpin`, `_testv_admin_hashes`, `_testv_switch_work`, `testv_switch`, `_testv_auth_ok`, `_testv_watch_server`, `_testv_button`, `_testv_watch_run`, `_testv_watch_back`, `testv_watch_main`, `testv_path_blocked`, `testv_prog_blocked`, `testv_guards`, `testv_child_enforce`, `_testv_child_loop`, `testv_child_state`, `testv_child_action`, `testv_state`, `testv_api`, `testv_after_start`, `_ra_639zzzzzzzu_testversion`, `_639zzzzzzzu_routes`, `load_settings`, `open_source`, `_testv_noop_when_child`, `_testv_netauto_init_w`, `prepare_settings_file`, `_testv_tk_build_section`, `_testv_tk_panel`, `_help_tv`, `testv_selftest`
- Klassen: `_TestvNoHardware` (1 Methoden), `TestvStill` (4 Methoden)
- Routen: `/api/testv_child (POST)`, `/api/testversion (POST)`
- Einstellungen: `testv_port`, `testv_hours`, `testv_push`
- überschreibt: `App._build_section` (639zzzzzzzt_tailscale_zert); `NetAuto.__init__` (160); `autostart_check_boot` (140); `autostart_follow_version` (140); `autostart_refresh` (140); `boot_hotspot` (140); `desktop_notice` (140); `helper_server_start` (180); `hotspot_switch_later` (120); `load_settings` (639zb); `open_source` (639zzzzzze); `prepare_settings_file` (010); `storage_apply` (420); `tunnel_start` (180)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzv, 639zzzzzzzzx … (6 Teile, zuletzt 639zzzzzzzzzzzp)
- startet beim Laden: Thread `_testv_child_loop`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzu_testversion`, `ROUTE_HOOKS` ← `_639zzzzzzzu_routes`
- nutzt: 639zzzzzzzt_entwickler_kopie (_dk_t, dk_check_dir, dk_free, dk_min_free …); 040_speichern_passwort (_trust_hash, load_settings, pw_check, pw_hash …); 140_autostart (autostart_check_boot, autostart_follow_version, autostart_refresh, boot_hotspot …); 010_grundlagen (prepare_settings_file, set_data_dir); 180_ki_tierarten_helfer_tunnel (helper_server_start, tunnel_start); 390_protokoll_bedienermodus (_base_args, _close_fds_on_exec); 120_eigenes_wlan_uhr_ort (hotspot_switch_later); 160_netzautomatik_patrouille (NetAuto) · +5 Teile
- Themen (CI): pi-claude, programm
- Tests: `werkzeuge/rollen_gleich_test.py`, `werkzeuge/testversion_test.py` · Selbsttest `testv_selftest`

### `639zzzzzzzzl_licht_pause.py` · 530 Zeilen
Licht-Pause – weisses und Infrarot-Licht höchstens light_max_min Minuten am Stück, dann eine Pause zum Abkühlen (Gehäuse v6, ILS-Sterne ohne grossen Kühlkörper); bei Alarm kurz trotz Pause (light_alarm_s); letzte Hülle um lights_tick(), bleibt in der Hauptdatei.
- Einstieg (Kopf): _um_639zzzzzzzzl() (CFG_MIGRATIONS), _tcf_639zzzzzzzzl() (TEXT_CHOICE_FILTERS), lp_limits(), lp_until(), lp_filter()
- Entscheide (Kopf): Licht höchstens N Minuten am Stück, dann Pause (Besitzer 05.12.2026); «Auto: nachts bei Bewegung» – IR nur bei Bewegung (06.12.2026)
- Funktionen: `_lp_now`, `_lp_num`, `lp_limits`, `_lp_alarm_t`, `_lp_hm`, `lp_until`, `lp_filter`, `lp_motion_seen`, `lp_motion`, `lp_ir_migrate`, `_um_639zzzzzzzzl`, `_tcf_639zzzzzzzzl`, `lights_tick`, `lp_lines`, `_lp_tk_extras`, `_help_lp`, `lp_selftest`
- Einstellungen: `light_cool_on`, `light_max_min`, `light_pause_min`, `light_alarm_s`, `light_motion_s`, `light_ir_mig`
- überschreibt: `App._tk_extras` (639zzzzz_akku_luecken); `lights_tick` (639zzzzzg)
- trägt ein: `CFG_MIGRATIONS` ← `_um_639zzzzzzzzl`, `TEXT_CHOICE_FILTERS` ← `_tcf_639zzzzzzzzl`
- nutzt: 070_hardware_servos_licht (is_dark, lights_tick); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs)
- Themen (CI): hardware, programm
- Tests: `werkzeuge/licht_pause_test.py` · Selbsttest `lp_selftest`

### `639zzzzzzzzv_videos_holen.py` · 1043 Zeilen
«🎬 Videos von GitHub» – fertige Videos des Workflows «Video erstellen» (video.yml) aus dem Repository Videos holen und in den Rucksack «Für alle › 🎬 Videos › Gus / Robi» legen (höchstens alle 15 Min. und per Knopf), Einstellungen › System & Updates (Web + Fenster, nur Administrator).
- Einstieg (Kopf): (ab 4.89.0 Programmtext in der Zusatz-ZIP: VIDEOS_HOLEN_PY) _ra_639zzzzzzzzv_videos_holen() (ROLE_HOOKS), _639zzzzzzzzv_routes() (ROUTE_HOOKS: /api/videos (POST)), vh_repo(), vh_api_base(), vh_token()
- Entscheide (Kopf): Videos von GitHub in den Rucksack holen, Ordner «Für alle › 🎬 Videos › Gus / Robi» (Besitzer 06.12.2026)
- Funktionen: `_ra_639zzzzzzzzv_videos_holen`, `vh_selftest`, `vh_api_base`, `vh_repo`, `vh_token`, `vh_fp`, `vh_host`, `vh_quiet`, `_vh_file`, `vh_mem`, `vh_mem_set`, `vh_checked`, `vh_done`, `vh_done_add`, `vh_push`, `_vh_gh`, `_vh_url_ok`, `_vh_download`, `vh_why`, `vh_check`, `vh_folder`, `_vh_mkdirs`, `_vh_store`, `_vh_one`, `vh_can_fetch`, `_vh_done_msg`, `_vh_work`, `vh_fetch`, `vh_due`, `_vh_auto_worker`, `_vh_t`, `_vh_when`, `vh_state`, `vh_set_repo`, `vh_token_set`, `vh_switch`, `vh_api`, `_639zzzzzzzzv_routes`, `_vh_tk_build_section`, `_vh_tk_panel`, `_help_vh`
- Routen: `/api/videos (POST)`
- Einstellungen: `video_fetch_on`, `video_fetch_repo`, `video_gh_token`
- überschreibt: `App._build_section` (639zzzzzzzu)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzx, 639zzzzzzzzzz … (5 Teile, zuletzt 639zzzzzzzzzzzp); `_vh_tk_panel` → 639zzzzzzzzw; `_vh_work` → 639zzzzzzzzw; `vh_api` → 639zzzzzzzzw; `vh_check` → 639zzzzzzzzw; `vh_due` → 639zzzzzzzzw; `vh_state` → 639zzzzzzzzw
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzv_videos_holen`, `ROUTE_HOOKS` ← `_639zzzzzzzzv_routes`
- nutzt: 639zzc_datentausch (_tz_extra_room, _tz_folders_save, _tz_load, _tz_unique …); 639zzzh_homepage (hp_quiet)
- genutzt von: 2 Teilen
- Themen (CI): medien, programm
- Tests: `werkzeuge/rollen_gleich_test.py`, `werkzeuge/videos_holen_test.py` · Selbsttest `vh_selftest`

### `639zzzzzzzzw_video_starten.py` · 1350 Zeilen
«🎬 Neues Video» – auf der Seite «🎬 Videos von GitHub» ein Video beim Workflow video.yml starten (Reihe Gus / Robi, Thema, Details, Budget), Liste «Bereits gemacht» aus dem Repository, «💡 3 Vorschläge» über die Cloud; Web + Fenster, nur Administrator.
- Einstieg (Kopf): vs_reihe_name(), vs_check_input(), vs_can_read()
- Entscheide (Kopf): Neues Video über die GitHub-REST-API starten (Besitzer 06.12.2026, «2026-12-06_video-starten»)
- Funktionen: `_vs_clean`, `_vs_norm`, `_vs_reihe_of`, `vs_reihe_name`, `_vs_gh_send`, `_vs_path_ok`, `_vs_raw`, `_vs_content`, `_vs_dir`, `_vs_yval`, `vs_parse_inputs`, `vs_workflow`, `vs_map`, `vs_inputs_for`, `vs_check_input`, `vs_can_read`, `vs_can_start`, `vs_start_ok`, `vs_probe`, `vh_check`, `vs_start`, `_vs_start`, `_vs_md_clean`, `_vs_item`, `_vs_json_items`, `vs_parse_list`, `vs_skill_path`, `vs_parse_section`, `vs_skill_read`, `vs_list_why`, `vs_find_list`, `vs_list_get`, `vs_cloud_ready`, `vs_cloud_ask`, `vs_parse_ideas`, `vs_ideas`, `_vs_bg`, `vs_start_bg`, `vs_list_bg`, `vs_ideas_bg`, `_vs_early`, `vh_due`, `_vh_work`, `vs_state`, `vh_state`, `vh_api`, `_vh_tk_panel`, `_vs_tk_panel`, `_help_vs`, `vs_selftest`
- überschreibt: `_vh_tk_panel` (639zzzzzzzzv); `_vh_work` (639zzzzzzzzv); `vh_api` (639zzzzzzzzv); `vh_check` (639zzzzzzzzv); `vh_due` (639zzzzzzzzv); `vh_state` (639zzzzzzzzv)
- nutzt: 639zzzzzzzzv_videos_holen (_vh_gh, _vh_t, _vh_tk_panel, _vh_when …); 639zzzzk_blinki_y_cloud (blinki_cloud_err, blinki_cloud_fmt, blinki_cloud_refused, blinki_scrub); 639zzzzk_claude_chat (_cc_call_once, _cc_on_event, cc_cloud_ok); 639zzzzk_claude_zz_kosten (ck_blocked, ck_out_msg); 639zzzzk_blinki_kern (BlinkiEngineError)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/videos_holen_test.py` · Selbsttest `vs_selftest`

### `639zzzzzzzzx_controller_pi.py` · 1287 Zeilen
«🎮 Game-Controller» – ein PS5-Controller (DualSense) per Bluetooth direkt am Pi (Besitzer 07.12.2026, Auftrag controller-pi): Kopf drehen, Kopf zur Mitte, Licht weiss, Infrarot, Foto, Video, Folgen, Patrouille – ohne Browser, Belegung frei einstellbar (Web + Fenster), Koppeln / Entkoppeln, Akku, Vibration, Lichtleiste.
- Einstieg (Kopf): _ra_639zzzzzzzzx_controller_pi() (ROLE_HOOKS), _639zzzzzzzzx_routes() (ROUTE_HOOKS: /api/padpi (POST)), padpi_btn_ok(), padpi_map(), padpi_set_map(); Haken-Listen PADPI_EVENT_HOOKS / PADPI_TICK_HOOKS / PADPI_WAIT_HOOKS / PADPI_LED_HOOKS / PADPI_CLOSE_HOOKS / PADPI_STATE_HOOKS (für 639zzzzzzzzxp «An PS5 durchreichen»), PADPI_TK_HOOKS (Fenster-Karte, 639zzzzzzzzxq Tastatur an PS5), PADPI_DEV_HOOKS / PADPI_OPEN_HOOKS / PADPI_RAW_HOOKS / PADPI_BT_HOOKS / PADPI_API_HOOKS und window.padPiHooks (andere Controller, neue Belegung, Anlernen: 639zzzzzzzzxu, Nr. moveeye-14)
- Entscheide (Kopf): PS5-Controller direkt am Pi, Schutz kommt in keiner Aktion vor (Besitzer 07.12.2026, Auftrag controller-pi)
- Funktionen: `_padpi_eviocgabs`, `_padpi_t`, `padpi_btn_ok`, `padpi_map`, `_padpi_map_save`, `padpi_set_map`, `padpi_reset_map`, `padpi_action_of`, `_padpi_light`, `padpi_do`, `_padpi_norm`, `_padpi_press`, `padpi_event`, `padpi_feed`, `padpi_stick`, `padpi_tick`, `padpi_is_pad`, `padpi_find`, `_padpi_open`, `_padpi_close`, `padpi_rumble`, `padpi_led_dir`, `padpi_led_state`, `padpi_led_tick`, `padpi_battery`, `_padpi_loop`, `padpi_start`, `rest_tick`, `_padpi_bt_pads`, `_padpi_msg`, `_padpi_pair_one`, `_padpi_pair_work`, `padpi_pair_pick`, `padpi_pair`, `padpi_unpair`, `padpi_speed_name`, `padpi_state`, `padpi_api`, `_ra_639zzzzzzzzx_controller_pi`, `_639zzzzzzzzx_routes`, `_padpi_tk_build_section`, `_padpi_tk_panel`, `_help_padpi`, `padpi_selftest`
- Klassen: `_PadFFTrigger` (0 Methoden), `_PadFFReplay` (0 Methoden), `_PadFFEnvelope` (0 Methoden), `_PadFFPeriodic` (0 Methoden), `_PadFFRumble` (0 Methoden), `_PadFFUnion` (0 Methoden), `_PadFFEffect` (0 Methoden)
- Routen: `/api/padpi (POST)`
- Einstellungen: `padpi_on`, `padpi_rumble`, `padpi_led`, `padpi_speed`, `padpi_map`
- überschreibt: `App._build_section` (639zzzzzzzzv); `rest_tick` (390)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzzz, 639zzzzzzzzzzs_flipper … (4 Teile, zuletzt 639zzzzzzzzzzzp); `rest_tick` → 639zzzzzzzzzzs_flipper
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzx_controller_pi`, `ROUTE_HOOKS` ← `_639zzzzzzzzx_routes`
- nutzt: 020_einstellungen (manual_active, move_camera, quick_photo, quick_rec …); 250_klatschen_bluetooth_ton (_btctl, bt_available, bt_info, bt_list …); 070_hardware_servos_licht (light_set); 255_wecker (_pct); 350_simulator_link (follow_set); 390_protokoll_bedienermodus (rest_tick); 540_web_anleitung_aufnahmen (set_cfg)
- genutzt von: 3 Teilen
- Themen (CI): hardware, pi-claude, programm
- Tests: `werkzeuge/controller_pi_test.py` · Selbsttest `padpi_selftest`

### `639zzzzzzzzxp_ps5_durchreichen.py` · 528 Zeilen
«🎮 An PS5 durchreichen» – PS + Options 1 s halten: alle Eingaben des Game-Controllers gehen per UDP an die PS5-Brücke auf dem Laptop (Remote Play), der Kopf bleibt still (Besitzer 19.12.2026, Auftrag PS5-Brücke, Vertrag docs/PS5_Bruecke_Schnittstelle.md).
- Einstieg (Kopf): ps5pad_take() (SIM_REPLY_HOOKS), _ps5pad_event() / _ps5pad_tick() / _ps5pad_wait() / _ps5pad_led() / _ps5pad_close() / _ps5pad_state() (PADPI_…_HOOKS aus 639zzzzzzzzx), ps5pad_toggle(), ps5pad_packet(), ps5pad_send() (mit PS5PAD_LOCK), PS5PAD_ON_HOOKS (639zzzzzzzzxq: die anderen Quellen weichen, Besitzer 20.12.2026: nur eine Quelle)
- Entscheide (Kopf): Umschalten = Tastenkombi am Controller, Kopf bleibt still, eigener schneller Kanal (UDP) zur Brücke (Besitzer 19.12.2026, Fragebogen + Plan)
- Funktionen: `_ps5pad_t`, `ps5pad_take`, `ps5pad_host`, `ps5pad_avail`, `_ps5pad_rumble_twice`, `_ps5pad_clear_pad`, `ps5pad_set`, `ps5pad_toggle`, `_ps5pad_trig`, `ps5pad_bits`, `ps5pad_fields`, `ps5pad_rest`, `ps5pad_packet`, `ps5pad_send`, `_ps5pad_send`, `ps5pad_rate`, `_ps5pad_event`, `_ps5pad_combo`, `_ps5pad_tick`, `_ps5pad_wait`, `_ps5pad_led`, `_ps5pad_close`, `ps5pad_view`, `_ps5pad_state`, `_help_ps5pad`, `ps5pad_selftest`
- trägt ein: `SIM_REPLY_HOOKS` ← `ps5pad_take`, `PADPI_EVENT_HOOKS` ← `_ps5pad_event`, `PADPI_TICK_HOOKS` ← `_ps5pad_tick`, `PADPI_WAIT_HOOKS` ← `_ps5pad_wait`, `PADPI_LED_HOOKS` ← `_ps5pad_led`, `PADPI_CLOSE_HOOKS` ← `_ps5pad_close`, `PADPI_STATE_HOOKS` ← `_ps5pad_state`
- nutzt: 639zzzzzzzzx_controller_pi (_padpi_norm, padpi_feed, padpi_led_state, padpi_rumble …); 020_einstellungen (stick_camera); 290_simulator_verbindung (sim_base)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/controller_pi_test.py`, `werkzeuge/ps5_quellen_test.py` · Selbsttest `ps5pad_selftest`

### `639zzzzzzzzxq_ps5_quellen.py` · 817 Zeilen
«🎮 An PS5» aus dem Browser und dem Pi-Fenster – Game-Controller am Handy / iPad, virtueller Controller (Touch-Knöpfe), Tastatur im PC-Browser und im Pi-Fenster gehen über MoveEye an die PS5-Brücke (gleiches UDP-Paket wie 639zzzzzzzzxp). Immer nur eine Quelle, die zuletzt eingeschaltete gilt.
- Einstieg (Kopf): _639zzzzzzzzxq_routes() (ROUTE_HOOKS: /api/ps5in GET / POST, before_request für /api/stick · /api/move · /api/mover der aktiven Quelle), _ra_639zzzzzzzzxq_ps5in() (ROLE_HOOKS: Recht «head»), ps5src_on() / ps5src_off() / ps5src_input() / ps5src_view(), _ps5src_loop() (Sender), PS5IN_JS (window.pvExtra / pvPadHook aus 538), _ps5src_tk_rows() (PADPI_TK_HOOKS), _ps5src_pi_on() (PS5PAD_ON_HOOKS), _ps5src_pad_event() / _ps5src_pad_tick() / _ps5src_state() (PADPI_…_HOOKS), PS5KEYS (Tastatur-Belegung Browser + Fenster)
- Entscheide (Kopf): zusätzliche Quellen an die PS5 (Handy-Gamepad, Touch-Knöpfe / Web-Joystick, Tastatur Browser + Pi-Fenster), Knopf «🎮 An PS5» in der Controller-Ansicht (Ausnahme Live-Reiter nur für diesen Knopf und den virtuellen Controller), PS + Options 1 s am Handy-Controller, bestehender Kanal MoveEye → Brücke, nur eine Quelle (zuletzt eingeschaltete gilt, Ablösung mit Hinweis), nur mit Recht «head», 500 ms ohne Eingabe = Ruhe-Paket, Kopf still, Schutz / Alarm nie (Besitzer 20.12.2026)
- Funktionen: `_ps5src_t`, `ps5src_clean`, `ps5src_keys_fields`, `ps5src_fields`, `ps5src_active`, `_ps5src_note`, `ps5src_on`, `ps5src_off`, `ps5src_input`, `ps5src_joy`, `_ps5src_push`, `_ps5src_loop`, `ps5src_rate`, `ps5src_view`, `_ps5src_pi_on`, `_ps5src_pad_event`, `_ps5src_pad_tick`, `_ps5src_state`, `_ps5src_mine`, `_639zzzzzzzzxq_routes`, `_ra_639zzzzzzzzxq_ps5in`, `ps5src_tk_key`, `_ps5src_tk_rows`, `_help_ps5src`, `ps5src_selftest`
- Routen: `/api/ps5in (POST)`
- trägt ein: `PS5PAD_ON_HOOKS` ← `_ps5src_pi_on`, `PADPI_EVENT_HOOKS` ← `_ps5src_pad_event`, `PADPI_TICK_HOOKS` ← `_ps5src_pad_tick`, `PADPI_STATE_HOOKS` ← `_ps5src_state`, `ROUTE_HOOKS` ← `_639zzzzzzzzxq_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzxq_ps5in`, `PADPI_TK_HOOKS` ← `_ps5src_tk_rows`
- nutzt: 639zzzzzzzzxp_ps5_durchreichen (_ps5pad_clear_pad, _ps5pad_t, ps5pad_avail, ps5pad_rate …); 140_autostart (beat)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/ps5_quellen_test.py` · Selbsttest `ps5src_selftest`

### `639zzzzzzzzxr_sim_spielen.py` · 232 Zeilen
Spielen am Simulator mit dem Game-Controller am Pi – solange die Sim-Ansicht ein Spiel oder eine Geschichte zeigt, gehen alle Eingaben roh an den Simulator (seine Belegung gilt, Start = Pause); sonst steuert der zweite Stick den Mover (Besitzer 30.12.2026, Nr. moveeye-7, Punkte 10 und 11).
- Einstieg (Kopf): _639zzzzzzzzxr_routes() (ROUTE_HOOKS: /api/simplay), _ra_639zzzzzzzzxr_simplay() (ROLE_HOOKS: wie /api/sim), simplay_say(), _simplay_event() / _simplay_tick() / _simplay_wait() / _simplay_close() (PADPI_…_HOOKS aus 639zzzzzzzzx), _simplay_loop() (Sender)
- Entscheide (Kopf): Controller auf beiden Wegen (am Handy / iPad oder direkt am Pi), im Spiel gilt die Belegung des Simulators, ausserhalb Kopf und Mover; der Schutz kommt in keiner Aktion vor (Besitzer 30.12.2026, Nr. moveeye-7; Schutz: 07.12.2026)
- Funktionen: `simplay_mode`, `simplay_active`, `simplay_say`, `simplay_fields`, `_simplay_loop`, `_simplay_event`, `_simplay_mover`, `_simplay_tick`, `_simplay_wait`, `_simplay_close`, `_639zzzzzzzzxr_routes`, `_ra_639zzzzzzzzxr_simplay`, `simplay_selftest`
- Routen: `/api/simplay (POST)`
- trägt ein: `PADPI_EVENT_HOOKS` ← `_simplay_event`, `PADPI_TICK_HOOKS` ← `_simplay_tick`, `PADPI_WAIT_HOOKS` ← `_simplay_wait`, `PADPI_CLOSE_HOOKS` ← `_simplay_close`, `ROUTE_HOOKS` ← `_639zzzzzzzzxr_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzxr_simplay`
- nutzt: 639zzzzzzzzx_controller_pi (padpi_feed, padpi_map, padpi_rumble, padpi_tick); 020_einstellungen (stick_camera); 070_hardware_servos_licht (mover_drive)
- genutzt von: 1 Teilen
- Themen (CI): programm, simulator
- Tests: `werkzeuge/sim_spielen_test.py` · Selbsttest `simplay_selftest`

### `639zzzzzzzzxs_kanex_belegung.py` · 64 Zeilen
gemeinsame Belegung «Kanex steuert MoveEye»: Tasten, Rad, Menü-Tasten und Haltezeiten, einmal für die Webseite (iPhone) und das Pi (Fenster).
- Einstieg (Kopf): KNX_KEYS, KNX_WHEEL, KNX_MENU, KNX_T, knx_json(L)
- Entscheide (Kopf): eine Belegung für Kanex und andere Controller auf beiden Wegen; der Controller schaltet den Schutz nie, auch nicht im Menü; am PS5-Controller bleibt seine Belegung (Besitzer 31.12.2026, freigegeben, Nr. moveeye-14); Not-Aus mit Menu + B (Nr. moveeye-15)
- Funktionen: `knx_json`, `knx_selftest`
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `knx_selftest`

### `639zzzzzzzzxt_kanex_web.py` · 550 Zeilen
«Kanex steuert MoveEye», Weg der Webseite (iPhone, iPad, PC; Freigabe moveeye-14, Pakete 1 und 3): neue Belegung für jeden Controller, der kein PS5-Controller ist, auf der Live-Seite und in der Controller-Ansicht; Rad (L1), Belegungsbild (Menu lang), Menüs mit dem Controller bedienen (Menu kurz).
- Einstieg (Kopf): KNW_JS (/kanex/ui.js, window.MWKNX: stand / klick / sperrt / neu), knw_sperrt(path, d) (was der Controller nie auslöst), _knw_routes() (ROUTE_HOOKS), _pf_knw() (PAGE_FILTERS); Tabellen aus 639zzzzzzzzxs (knx_json); Haken: pvPadSkip / pvHelpHook / pvMenuHook / pvAct / pvOk (538), mwPadNeu (470), MW_FETCH_GUARDS (639zzk), mwLupe.zoom (639zzzl)
- Entscheide (Kopf): Plan moveeye-14 (Besitzer 31.12.2026): neue Belegung für alle Controller ausser dem PS5-Controller, dort wählbar; der Controller schaltet den Schutz nie, auch nicht im Menü; in Spielen gilt die Belegung des Simulators; Not-Aus der Servos mit Menu + B zusammen 1 s, auch im Menü, lösen nur am Bildschirm (Besitzer 31.12.2026, Nr. moveeye-15)
- Funktionen: `_pf_knw`, `knw_sperrt`, `knw_ui_js`, `_knw_routes`, `knw_tag`, `_help_knw`, `knw_selftest`
- Routen: `/kanex/ui.js`
- trägt ein: `PAGE_FILTERS` ← `_pf_knw`, `ROUTE_HOOKS` ← `_knw_routes`
- nutzt: 639zzzzzzzzxs_kanex_belegung (knx_json)
- Themen (CI): programm, web
- Tests: `werkzeuge/kanex_web_test.py` · Selbsttest `knw_selftest`

### `639zzzzzzzzxu_kanex_pi.py` · 1849 Zeilen
«Kanex steuert MoveEye» am Pi – andere Controller erkennen, koppeln und anlernen, die neue Belegung (639zzzzzzzzxs) mit Rad, Belegungsbild und Menü-Bedienung im Pi-Fenster.
- Einstieg (Kopf): _kxp_event() / _kxp_tick() / _kxp_raw() … (PADPI_…_HOOKS aus 639zzzzzzzzx), kxp_is_pad(), kxp_new(), kxp_learn_…(), kxp_wheel_do(), KxpUI (Pi-Fenster, gestartet über TK_STYLE_HOOKS), kxp_blocked() / kxp_guarded() (Sperre für Schutz, Alarm, Sirene)
- Entscheide (Kopf): neue Belegung für alle Controller ausser PS5 / PS4, dort wählbar; der Controller schaltet den Schutz nie, auch nicht im Menü (Besitzer 31.12.2026, freigegeben, Nr. moveeye-14); Not-Aus der Servos mit Menu + B zusammen 1 s, lösen nie mit dem Controller (Nr. moveeye-15)
- Funktionen: `_kxp_t`, `_kxp_read`, `kxp_bits`, `kxp_caps`, `kxp_is_pad`, `_kxp_open`, `_kxp_ranges`, `_kxp_table`, `_kxp_dig`, `_kxp_raw`, `kxp_learn_start`, `_kxp_learn_next`, `kxp_learn_skip`, `kxp_learn_end`, `kxp_learn_reset`, `_kxp_dev`, `_kxp_learn_feed`, `_kxp_learn_tick`, `kxp_new`, `_kxp_taken`, `_kxp_quiet`, `_kxp_stop_head`, `kxp_ui`, `_kxp_say`, `_kxp_dir`, `kxp_field`, `kxp_avail`, `kxp_is_on`, `kxp_wheel_do`, `_kxp_do`, `_kxp_btn`, `_kxp_event`, `_kxp_tick`, `_kxp_wait`, `_kxp_close`, `kxp_bt_kind`, `_kxp_bt`, `kxp_view`, `_kxp_state`, `_kxp_api`, `_kxp_tk_rows`, `kxp_word`, `_kxp_codes`, `_kxp_names`, `_kxp_later_bad`, `_kxp_profile`, `kxp_guarded`, `_kxp_wrap`, `_kxp_fit`, `kxp_wheel_img`, `kxp_pic_img`, `kxp_next`, `_kxp_kids`, `kxp_texts`, `kxp_blocked`, `_kxp_style`, `_help_kxp`, `kxp_selftest`
- Klassen: `KxpStop` (0 Methoden), `KxpUI` (38 Methoden)
- Einstellungen: `padpi_new_ps`, `padpi_new_other`, `padpi_learn`
- trägt ein: `PADPI_DEV_HOOKS` ← `kxp_is_pad`, `PADPI_OPEN_HOOKS` ← `_kxp_open`, `PADPI_RAW_HOOKS` ← `_kxp_raw`, `PADPI_EVENT_HOOKS` ← `_kxp_event`, `PADPI_TICK_HOOKS` ← `_kxp_tick`, `PADPI_WAIT_HOOKS` ← `_kxp_wait`, `PADPI_CLOSE_HOOKS` ← `_kxp_close`, `PADPI_BT_HOOKS` ← `_kxp_bt`, `PADPI_STATE_HOOKS` ← `_kxp_state`, `PADPI_API_HOOKS` ← `_kxp_api`, `PADPI_TK_HOOKS` ← `_kxp_tk_rows`, `TK_STYLE_HOOKS` ← `_kxp_style`
- nutzt: 639zzzzzzzzx_controller_pi (_padpi_eviocgabs, _padpi_t, padpi_do, padpi_is_pad …); 072_servo_planer (servo_blocked, servo_estop, servo_pos_deg); 639zzzl_lupe (lupe_tk_follow, lupe_tk_set, lupe_tk_view); 020_einstellungen (quick_patrol, stick_camera); 130_scharf_profile_modi (arm, disarm); 639zzzzd_radio (radio_do, radio_list); 639zzzzzzzzxr_sim_spielen (simplay_active, simplay_mode); 140_autostart (beat) · +7 Teile
- Themen (CI): pi-claude, programm
- Tests: `werkzeuge/controller_pi_test.py`, `werkzeuge/kanex_pi_test.py` · Selbsttest `kxp_selftest`

### `639zzzzzzzzz_menue_zentral.py` · 733 Zeilen
Menü-Umbau Web (Besitzer 06.12.2026) – alle Einstellungen zentral unter «Einstellungen» (neue Gruppen «Fragen & Assistenten» und «Anzeigen & Tasten», Blinki / Claude / Führer / Cloud & Modell / Homepage / Morse & Funk / Fernzugriff / Simulator), klappbare Unterabschnitte «Name ▸» aus EINER Quelle (ui_gemeinsam.json «subs»), Kopf in drei Karten, «⚙ Einstellungen» an den alten Orten.
- Einstieg (Kopf): _639zzzzzzzzz_routes() (ROUTE_HOOKS: /api/zentral (POST)), _pf_mz() (PAGE_FILTERS), mz_items_here(), mz_set(); MZ_JS meldet ab 18.12.2026 MWBAU «mz» auf Einstellungen (die Karten von /api/zentral sind da, 639zzzzzzzzzzz)
- Entscheide (Kopf): Alle Einstellungen zentral unter «Einstellungen», eine Stelle pro Einstellung (Besitzer 06.12.2026, Menü-Umbau Web); Karte «🌐 Homepage» in der Gruppe Entwickler, nicht mehr unter «Mehr» (Besitzer 19.12.2026)
- Funktionen: `mz_subs`, `mz_sub_of`, `mz_fill_sub`, `web_schema`, `_mz_bool`, `_mz_blinki`, `_mz_bks`, `_mz_ccf`, `_mz_voice`, `_mz_ck`, `_mz_hp`, `_mz_info_v1`, `mz_value`, `_mz_hs`, `mz_items_here`, `mz_view`, `mz_set`, `mz_admin`, `_639zzzzzzzzz_routes`, `_pf_mz`, `_help_mz`, `mz_selftest`
- Routen: `/api/zentral (POST)`
- überschreibt: `web_schema` (639c)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzz_routes`, `PAGE_FILTERS` ← `_pf_mz`
- nutzt: 639zzzh_homepage (hp_action, hp_part_on); 540_web_anleitung_aufnahmen (web_schema); 574_anmelden_verschluesselt (seclogin_plain); 586_guide2 (ui_simple_now); 639zzzzea_produktseite_abstimmung (info_v1_set); 639zzzzk_blinki_web (blinki_set); 639zzzzk_blinki_zzz_steuern (bks_set_texts); 639zzzzk_claude_zz_kosten (ck_set)
- genutzt von: 4 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/direktlink_langsam_test.py`, `werkzeuge/gaesteseite_v2_test.py`, `werkzeuge/seiten_tempo_test.py`, `werkzeuge/videos_holen_test.py` · Selbsttest `mz_selftest`

### `639zzzzzzzzzz_menue_fenster.py` · 354 Zeilen
Menü-Umbau Fenster (Besitzer 06.12.2026, Auftrag menue-fenster) – das Pi-Fenster zeigt unter «Einstellungen» dieselben Gruppen, Reihenfolge, Namen und Zeilen wie die Web-Seite, aus EINER Quelle (simulator3d/ui_gemeinsam.json «einstellungen» / «subs»); «Fragen & Assistenten» (Blinki, Blinki steuern, Claude, Cloud & Modell) und Homepage mit den Setzern von /api/zentral, «Darstellung & Sprache», Web…
- Einstieg (Kopf): mf_groups(), mf_open_row()
- Entscheide (Kopf): Pi-Fenster zeigt dieselben Gruppen, Reihenfolge und Namen wie das Web (Besitzer 06.12.2026, Auftrag menue-fenster)
- Funktionen: `_help_mf`, `mf_groups`, `mf_open_row`, `_mf_tk_note`, `_mf_tk_browser`, `_mf_tk_item`, `_mf_tk_z`, `_mf_tk_look`, `_mf_build_section`, `_mf_groups_view`, `_mf_blinki_win`, `mf_selftest`
- überschreibt: `App._blinki_win` (639zzzzk_blinki_web); `App._build_section` (639zzzzzzzzx)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzzzs_flipper, 639zzzzzzzzzzu, 639zzzzzzzzzzzp
- ergänzt: `App._tk_groups_view`
- nutzt: 639c_menu_struktur (_menu_tk_fold, tk_sub_name, tk_sub_of, tk_subs); 639zzzzzzzzz_menue_zentral (mz_items_here, mz_set, mz_value); 570_fenster (Toggle, tk_icons); 586_guide2 (ui_simple_now)
- genutzt von: 1 Teilen
- Themen (CI): fenster, programm
- Tests: Selbsttest `mf_selftest`

### `639zzzzzzzzzzr_ruhemodus.py` · 427 Zeilen
«😴 Ruhemodus» eigenständig und einfach erreichbar (Besitzer 06.12.2026, Auftrag ruhemodus-einfach): wählbare Dauer (30 Min., 1 h, 3 h, bis ich es beende), im ☰-Menü unter «Allgemein» und beim Tippen auf die Status-Anzeige (CPU / °C / FPS), Web und Fenster.
- Einstieg (Kopf): _ra_639zzzzzzzzzzr_ruhemodus() (ROLE_HOOKS), _639zzzzzzzzzzr_routes() (ROUTE_HOOKS: /api/rest (POST)), _pf_rest() (PAGE_FILTERS), rest_tx(), rest_state(), rest_api()
- Entscheide (Kopf): «😴 Ruhemodus» eigenständig mit wählbarer Dauer, Alarme bei Schutz an nie blockiert (Besitzer 06.12.2026, Auftrag ruhemodus-einfach)
- Funktionen: `rest_tx`, `rest_state`, `rest_api`, `_ra_639zzzzzzzzzzr_ruhemodus`, `_639zzzzzzzzzzr_routes`, `rest_page_ok`, `_pf_rest`, `_rest_tk_text`, `_rest_tk_set`, `_rest_tk_dialog`, `_rest_row`, `_help_rest`, `rest_selftest`
- Routen: `/api/rest (POST)`
- ergänzt: `App._rest_row`, `App._rest_hint`, `App._rest_dialog`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzr_ruhemodus`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzr_routes`, `PAGE_FILTERS` ← `_pf_rest`
- nutzt: 390_protokoll_bedienermodus (rest_tick, toolmode_on, toolmode_set, toolmode_state)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/rollen_gleich_test.py`, `werkzeuge/ruhemodus_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `rest_selftest`

### `639zzzzzzzzzzs_flipper.py` · 2149 Zeilen
«🐬 Flipper Zero» als Fernbedienung und Alarm-Pager (Paket 1, Besitzer 12.12.2026): Verbindung über Bluetooth LE (Serial-Dienst der offiziellen Firmware), Alarm sofort (vibriert), Status alle N s, Befehle (Schutz Aus / Wachsam / Voll, Licht, Gäste erwartet, Kopf Schritt / feste Richtung), stille Meldung bei Abbruch, neu verbinden, Signalstärke; App herunterladen und per USB aufspielen; Paket 2 (13…
- Einstieg (Kopf): _ra_639zzzzzzzzzzs_flipper() (ROLE_HOOKS), _639zzzzzzzzzzs_routes() (ROUTE_HOOKS: /api/flipper (POST), /api/flipper/app), _flp_animal() (ANIMAL_HOOKS, 639zz), flp_handle_line(), flp_status_line(), flp_alarm(), flp_start(), flp_fap_bytes() (App aus 639zzzzzzzzzzs_flipper_fap / Zusatz-ZIP), flp_state() (eindeutige Anzeige: verbunden · gekoppelt ✓ / nicht gekoppelt / App antwortet nicht), Paket 2: flp_bells_ring() (aus flp_alarm), _flp_rf_line() (RF|… vom Flipper), flp_bell_api() (POST /api/flipper action bell_*), flp_bells()
- Entscheide (Kopf): Flipper Zero als Fernbedienung und Alarm-Pager, 3 Pakete (hier Paket 1), Schutz aus per Flipper immer ohne PIN, nur mit offener App, Bluetooth: Flipper vor GoPro, Alarm ab Werk unter 2 s, Status ab Werk alle 30 s, Anwesenheit über das Signal ab Werk aus (Besitzer 12.12.2026, Fragebögen Flipper); Paket 2 Funk-Klingeln 433 + 868 MHz, mehrere Klingeln mit Namen, anlernen in MoveEye und im Menü der App, ab Werk nur bei «Mensch», je Ereignis und Klingel einstellbar, Testknopf, nur feste Codes, nur über die Firmware-API (Region), Codes auf dem Flipper (Besitzer 12./13.12.2026)
- Funktionen: `_ra_639zzzzzzzzzzs_flipper`, `_flp_bell_clean`, `flp_bells`, `_flp_bells_save`, `_flp_bell`, `flp_app_rf`, `flp_freq_text`, `_flp_rf_msg`, `flp_bells_ring`, `_flp_rf_line`, `flp_bell_api`, `_flp_t`, `_flp_log`, `flp_field`, `flp_line`, `_flp_num`, `flp_dirs`, `flp_dir_of`, `_flp_faults`, `_flp_weather`, `flp_status_line`, `flp_cf_line`, `flp_dirs_line`, `_flp_light_toggle`, `_flp_fold`, `_flp_got_hi`, `flp_handle_line`, `flp_bleak`, `flp_adapter`, `_flp_loop_get`, `_flp_run`, `flp_scan`, `_flp_on_data`, `_flp_on_gone`, `flp_send`, `flp_addr`, `_flp_connect`, `_flp_flush_queued`, `_flp_close`, `_flp_lost_check`, `_flp_send_alarm`, `flp_alarm`, `flp_box_pan`, `_flp_animal`, `_flp_resend`, `flp_tick`, `flp_bond`, `_flp_bond_refresh`, `flp_near`, `_flp_loop`, `_flp_alert_loop`, `flp_start`, `rest_tick`, `flp_fap_bytes`, `flp_app_file`, `flp_usb_port`, `flp_usb_install_run`, `flp_usb_install`, `flp_state`, `_flp_scan_start`, `_flp_pair_work`, `flp_pair_start`, `flp_pair_pin`, `flp_api`, `_639zzzzzzzzzzs_routes`, `_flp_tk_build_section`, `_flp_tk_panel`, `_help_flp`, `flp_selftest`
- Klassen: `FlpBleak` (7 Methoden), `FlpCli` (5 Methoden), `FlpBtctl` (5 Methoden)
- Routen: `/api/flipper (POST)`, `/api/flipper/app`
- Einstellungen: `flipper_on`, `flipper_addr`, `flipper_status_s`, `flipper_alarm_ms`, `flipper_head_step`, `flipper_presence`, `flipper_presence_dbm`, `flipper_bell_on`, `flipper_bell_gap_s`, `flipper_bells`
- überschreibt: `App._build_section` (639zzzzzzzzzz); `rest_tick` (639zzzzzzzzx)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzzzu, 639zzzzzzzzzzzp
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzs_flipper`, `ANIMAL_HOOKS` ← `_flp_animal`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzs_routes`
- nutzt: 076_teach_punkte (teach_goto, wp_name); 135_schutz (protect_level, protect_set); 290_simulator_verbindung (cam_fov, servo_half); 020_einstellungen (move_camera); 070_hardware_servos_licht (light_set); 072_servo_planer (servo_pos); 120_eigenes_wlan_uhr_ort (health_check); 390_protokoll_bedienermodus (rest_tick) · +3 Teile
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/flipper_test.py` · Selbsttest `flp_selftest`

### `639zzzzzzzzzzs_flipper_fap.py` · 643 Zeilen
die Flipper-App «MoveEye» (flipper/dist/moveeye.fap) kommt mit MoveEye mit (Besitzer 12.12.2026 «Wann kommt die App?»): eingebettet von werkzeuge/bauen.py als FLIPPER_FAP_B64, landet in der Zusatz-ZIP (über ZD_SHA256 durch die Signatur gedeckt).
- Einstieg (Kopf): FLIPPER_FAP_B64, FLIPPER_FAP_SHA256, FLIPPER_FAP_SIZE (von bauen.py fap_einbetten geschrieben – nicht von Hand ändern), flp_fap_bytes() (639zzzzzzzzzzs)
- Entscheide (Kopf): Installation «Download in MoveEye, MoveEye spielt sie per USB auf» (Besitzer 12.12.2026); keine unsignierte Quelle aus dem Netz
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/flipper_test.py` · Selbsttest `flp_selftest` (639zzzzzzzzzzs_flipper)

### `639zzzzzzzzzzt_tasten_frei_hardware.py` · 766 Zeilen
Weitere Tasten (Besitzer 12.12.2026) – bis zu 4 Zusatztasten frei belegbar (kurz · lang · doppelt), je an / aus, Name, GPIO (nur freie Pins), Aufgaben wie Blinki fragen, Status ansagen, Radio, Licht, Gäste erwartet, Foto / Clip, Kopf, Patrouille, SOS (nur lang, mind. 3 s); zentrale Liste der belegten GPIOs mit Konflikt-Meldung in der Selbstdiagnose.
- Einstieg (Kopf): gpio_belegt(), gpio_konflikte(), xbtn_event(), xbtn_do(), XBtnPress, xbtn_start(), xbtn_sim(), _tcp_639zzzzzzzzzzt() (TEXT_CHOICE_HOOKS)
- Entscheide (Kopf): Zusatztasten frei belegbar, kurz + lang + Doppelklick, «beides unterstützen» (4 Einzeltasten / 1×4-Folie), «Schutz aus» keine wählbare Aufgabe, SOS nur lang (Besitzer 12.12.2026); Belegungen zentral prüfen (Besitzer, «ob Belegungen zueinander passen»)
- Funktionen: `_gpio_int`, `gpio_belegt`, `gpio_konflikte`, `gpio_name_text`, `xbtn_free_gpios`, `xbtn_gpio_pairs`, `xbtn_act_pairs`, `_tcp_639zzzzzzzzzzt`, `xbtn_name`, `xbtn_action`, `xbtn_long_s`, `xbtn_double_s`, `xbtn_det`, `xbtn_gpio_used`, `xbtn_gpio_ok`, `xbtn_start`, `_xbtn_close`, `_xbtn_tick`, `_xbtn_loop`, `xbtn_sim`, `xbtn_event`, `xbtn_notice`, `xbtn_status_text`, `xbtn_do`, `xbtn_summary`, `health_check`, `_help_xbtn`, `xbtn_selftest`
- Klassen: `XBtnPress` (4 Methoden)
- Einstellungen: `xbtn_double_ms`
- überschreibt: `health_check` (639zzzzzzzp)
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzzzzzzt`
- nutzt: 163a_status_led (LedButton, led_btn_params, led_flash, led_level …); 639zzzzd_radio (radio_list, radio_play, radio_station, radio_stop); 020_einstellungen (move_camera, quick_photo); 070_hardware_servos_licht (light_set, thermal_gpios); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 080_waermebild_modul (senxor_pins); 100_akku (ups_x12_pins); 120_eigenes_wlan_uhr_ort (health_check) · +5 Teile
- genutzt von: 3 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/tasten_frei_test.py` · Selbsttest `xbtn_selftest`

### `639zzzzzzzzzzu_pi_system_updates.py` · 934 Zeilen
«🔄 Pi-System aktualisieren» – die Betriebssystem-Pakete des Pi (apt) prüfen und installieren, nur von Hand (Knopf), Einstellungen › System & Updates (Web + Fenster, nur Administrator); Rechte über EIN Hilfsskript mit fester sudoers-Regel (--allow-apt); wöchentlich eine leise Meldung «X Updates verfügbar». Nicht das MoveEye-Update.
- Einstieg (Kopf): allow_apt() (--allow-apt), _ra_639zzzzzzzzzzu_pi_system_updates() (ROLE_HOOKS), _639zzzzzzzzzzu_routes() (ROUTE_HOOKS: /api/sysupdate (GET, POST)), su_state(), su_check(), su_install(), su_block(), su_auto_tick(), su_allow_apt()
- Entscheide (Kopf): Pi-System aktualisieren nur von Hand + wöchentliche Meldung; nur wenn Schutz aus, kein Alarm / keine Aufnahme, Akku über 30 % oder am Strom (Besitzer 13.12.2026)
- Funktionen: `_ra_639zzzzzzzzzzu_pi_system_updates`, `allow_apt`, `su_helper`, `su_log_path`, `su_reboot_needed`, `su_which`, `su_ready`, `_su_root`, `su_setup_cmd`, `su_unavailable`, `_su_file`, `su_mem`, `su_mem_set`, `su_log_lines`, `su_log_end`, `su_log_running`, `su_conditions`, `su_block`, `_su_cmd`, `_su_env`, `_su_run`, `su_why`, `su_parse`, `_su_check_work`, `_su_upgrade_work`, `_su_start`, `su_check`, `su_install`, `su_setup`, `su_allow_apt`, `_su_t`, `_su_when`, `su_state`, `su_api`, `su_auto_tick`, `_su_auto_worker`, `_639zzzzzzzzzzu_routes`, `_su_tk_build_section`, `_su_tk_panel`, `_help_su`, `su_selftest`
- Routen: `/api/sysupdate (POST)`
- überschreibt: `App._build_section` (639zzzzzzzzzzs_flipper)
- wird überschrieben von: `App._build_section` → 639zzzzzzzzzzzp
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzu_pi_system_updates`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzu_routes`
- nutzt: 210_demo (_is_pi); 400_ausschalten (power_action)
- genutzt von: 1 Teilen
- Themen (CI): pi-claude, programm, update
- Tests: `werkzeuge/pi_systemupdate_test.py` · Selbsttest `su_selftest`

### `639zzzzzzzzzzv_servo_typ.py` · 301 Zeilen
Servo-Typ pro Achse (Besitzer 13.12.2026) – Vorlagen «MG90S / SG90 180°» (Standard, wie bisher), «FeeTech FT90M 280°» (1000–2000 µs) und «eigener» (Drehbereich + Puls min / max); Einstellungen im Unterabschnitt «Servo-Typ ▸» von Kamera / Servos (Web und Fenster), Hilfe, Anleitung, Prüfung beim Laden.
- Einstieg (Kopf): servo_spec() / servo_half() (290, die Umrechnung), Hardware._us() (080), _tcp_639zzzzzzzzzzv() (TEXT_CHOICE_HOOKS), _um_639zzzzzzzzzzv() (CFG_MIGRATIONS), servo_typ_clean(), _svt_tk_hide() (TK_HIDE_IF, 570), SVT_WEB_JS (Felder nur bei «eigener»), SVT_PY (Einstellungen, Texte, Anleitung – in der Zusatz-ZIP); 4.90.1: SETTING_MOVED["pan_servo_range"] (altes Feld nur als Hinweis, 540)
- Entscheide (Kopf): «Software: Drehwinkel 280° einstellbar» (Einstellung Servo-Typ / Winkelbereich), «MoveEye und Simulator» (Besitzer, Fragebogen 13.12.2026 14:46–14:48); Standard = wie bisher, bestehende Geräte unverändert; «Bei 270° und 360° wird «eigener» angezeigt, und die Felder dafür erscheinen nur, wenn «eigener» gewählt ist» (Besitzer 13.12.2026 23:06); altes Feld «Schwenk-Servo: Drehbereich» ausblenden, Hinweis «→ jetzt unter Servo-Typ»: «Ja» (Besitzer 14.12.2026 13:47)
- Funktionen: `servo_typ_clean`, `_um_639zzzzzzzzzzv`, `servo_typ_selftest`, `_tcp_639zzzzzzzzzzv`, `_svt_tk_hide`, `_help_svt`
- Einstellungen: `pan_servo_type`, `tilt_servo_type`, `pan_servo_deg`, `pan_servo_min_us`, `pan_servo_max_us`, `tilt_servo_deg`, `tilt_servo_min_us`, `tilt_servo_max_us`
- trägt ein: `CFG_MIGRATIONS` ← `_um_639zzzzzzzzzzv`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzzzzzzv`
- nutzt: 290_simulator_verbindung (_servo_num, servo_half, servo_spec); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 080_waermebild_modul (Hardware); 540_web_anleitung_aufnahmen (web_schema); 570_fenster (tk_hidden_by); 639zzzzzzzzz_menue_zentral (mz_fill_sub)
- Themen (CI): hardware, programm
- Tests: `werkzeuge/servo_typ_test.py`, `werkzeuge/sim_servo_typ_test.gd` · Selbsttest `servo_typ_selftest`

### `639zzzzzzzzzzw_wetter.py` · 1995 Zeilen
«⛅ Wetter» (Besitzer 13.12.2026) – Wetterkarten (Regenradar, Satellit / Wolken, Wind animiert, Vorhersage als Grafik) mit Zeitleiste und Vorschaubildern, im Hintergrund alle 10–60 Min. gespeichert (7 Tage, Grössengrenze), Warnungen per Push (Gewitter, Regen kommt näher, Frost / Hitze; Sturm / Böen = bestehende Sturmwarnung 280), Kachel unter Mehr › Unterwegs neben Rucksack und Claude, Fenster: Kn…
- Einstieg (Kopf): _639zzzzzzzzzzw_routes() (ROUTE_HOOKS: /wetter, /api/wetter (GET/POST, ?wind= / ?temp=), /wetter/bild/<key>/<kind>/<name>), _pf_wx() (PAGE_FILTERS), wx_cycle(), wx_check(), wx_warn(), wx_tidy(), wx_state(), wx_set(), wx_sat_newest(), wx_iso_epoch(), wx_detail(), wx_detail_area(), wx_ch(), wx_in_ch(), WX_ZOOM (Seite), chPaint() (Seite; 18.12.2026: meldet MWBAU «seite», wenn das erste Wetter gemalt ist, 639zzzzzzzzzzz); 19.12.2026 Vorhersage auf der Karte: wx_future_parse() / wx_future() (zukunft.json, /api/wetter?zukunft=1), Seite: past() / fut() / frames(), tlbar(), futMark(), gridGo()
- Entscheide (Kopf): Wetter-App mit Karten, Verlauf 7 Tage, Warnung läuft immer, Kachel neben Rucksack und Claude (Besitzer 13.12.2026); 4.98.0 (Besitzer 15.12.2026): Reiter 🌡 Temperatur (farbige Karte wie Wind, neben dem Regenradar; 5 × 5 Punkte aus derselben Open-Meteo-Abfrage wie der Wind), Tag antippen = Tagesansicht 0–24 Uhr + Stundenliste («‹ 7 Tage» zurück), Satellit holt das neueste Bild mit TIME aus GetCapabilities und speichert es unter seiner Bildzeit (vorher ohne TIME immer dasselbe Bild) 5.1.0 (Besitzer 16.12.2026): «auf der Wetterkarte möchte ich zoomen können» → «Ja, bei allen Karten», Variante B: zwei Finger + Doppeltipp, «⤢ zurück», Zoom bleibt beim Abspielen; schärfer nachladen nur bei Temperatur / Wind (Open-Meteo, sichtbarer Ausschnitt, nur beim Hineinzoomen: /api/wetter?detail=1, wx_detail); Radar (RainViewer Zoom 7 = Maximum) und Satellit (Meteosat ~1–2 km) nur vergrössert 5.3.0 (Besitzer 18.12.2026 22:34): Mittelpunkt des Ausschnitts in der Schweiz + Offline-Karte geladen (639zzq) -> Schweizer Karte (MapLibre im Browser, kqBg) als Grundkarte, Radar / Satellit / Temperatur / Wind durchsichtig darüber; sonst NASA wie bisher 19.12.2026 (Besitzer: «auch einen Vorhersage Bereich», Skizze A): Zeitleiste jeder Karte über «jetzt» hinaus – links Verlauf (blau), weisser Strich = jetzt, rechts Vorhersage (orange), Abzeichen «Vorhersage» oben rechts nur in der Zukunft, Zeit unten links, Knöpfe «Vorhersage: 2 Std. / 24 Std. / 3 Tage» (Verlauf-Knöpfe bleiben); Daten Open-Meteo (dieselbe stündliche 5 × 5-Abfrage wie der Wind, keine zusätzliche): Regen als Farbschicht wie das Radar, Temperatur, Wind, beim Satelliten nur «Wolkendecke» aus dem Modell; offline die letzte gespeicherte Vorhersage mit Hinweis; ▶ vom Verlauf über jetzt in die Vorhersage; kein RainViewer-Nowcast (nicht mehr gratis)
- Funktionen: `wx_cfg`, `wx_dir`, `wx_world`, `wx_latlon`, `wx_window`, `wx_in_ch`, `wx_ch`, `wx_get`, `wx_write`, `wx_tile`, `wx_stitch`, `wx_blend`, `wx_base`, `wx_base_img`, `wx_thumb`, `wx_rain_dist`, `wx_radar`, `wx_bbox`, `wx_iso_epoch`, `wx_sat_newest`, `wx_sat`, `wx_hourly`, `wx_future_parse`, `wx_fine`, `wx_future`, `wx_detail_area`, `wx_detail`, `wx_fc`, `wx_hours`, `wx_hhmm`, `wx_check`, `wx_warn`, `wx_frames`, `wx_tidy`, `wx_cycle`, `wx_loop`, `_wx_waiter`, `wx_used_mb`, `wx_fc_small`, `wx_state`, `wx_set`, `wx_do`, `_639zzzzzzzzzzw_routes`, `_pf_wx`, `wx_hint_text`, `wx_tk_open`, `_help_wx`, `wx_selftest`
- Routen: `/api/wetter (POST)`, `/wetter/bild/<key>/<kind>/<name>`, `/wetter`
- Einstellungen: `wx_cfg`, `on`, `thunder`, `rain`, `frost`, `rain_km`, `cape`, `thunder_h`, `frost_c`, `heat_c`, `cool_h`, `days`, `mb`, `sat_layer`
- startet beim Laden: Thread `_wx_waiter`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzw_routes`, `PAGE_FILTERS` ← `_pf_wx`
- nutzt: 120_eigenes_wlan_uhr_ort (gps_now); 540_web_anleitung_aufnahmen (set_cfg); 639zzq_offline_karten (kq_on)
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/wetter_ch_test.py`, `werkzeuge/wetter_test.py`, `werkzeuge/wetter_vorhersage_test.py`, `werkzeuge/wetter_zoom_test.py` · Selbsttest `wx_selftest`

### `639zzzzzzzzzzx_protokoll_wer.py` · 428 Zeilen
Protokoll «wer hat wann was geändert» (Besitzer 15.12.2026) – pro geänderter Einstellung eine Zeile «<Benutzer>: <Einstellung> alt → neu» (Pi-Fenster / Tasten: «am Pi»), zusammengefasst nach 10 s Ruhe, Geheimes nur «geändert», Sammelzeile bei Sicherung / Werkseinstellungen / Umzug / Bedienermodus, «Login: <Benutzer> (<Gerät>)» höchstens 1 pro Stunde.
- Einstieg (Kopf): audit_web_begin() / audit_web_end() (before_request / teardown_request in 550), audit_login_req() (remote_seen in 550), audit_as(AUDIT_PI) (Fenster 570 / 571a / 585, Zusatztasten 639zzzzzzzzzzt), audit_bulk_begin() / audit_bulk_end() (import_settings und _settings_migrations in 040, lock_restore in 390, factory_reset in 586), audit_secret() (AUDIT_SECRET_KEYS / AUDIT_SECRET_RE in 040), audit_flush()
- Entscheide (Kopf): Auftrag des Besitzers 15.12.2026 17:19 (Codewort): Zeile «<Benutzer>: <Einstellung> alt → neu», Benutzer = angemeldeter Web-Benutzer (sonst «admin»), Pi-Fenster / Tasten = «am Pi»; gleiche Einstellung + gleicher Absender erst nach 10 s Ruhe, zurück auf den Ausgangswert = keine Zeile; Geheimes nur «geändert» (lieber zu viel); viele auf einmal = eine Sammelzeile, Programm-interne Änderungen nicht; Login höchstens 1 pro Benutzer + Gerät pro Stunde, localhost-Programme nicht; Logout nur mit Abmelden-Knopf (gibt es nicht: nichts gebaut); keine Push-Meldungen; nichts entfernen
- Funktionen: `audit_keys`, `audit_label`, `audit_secret`, `_audit_freeze`, `audit_snap`, `audit_diff`, `audit_begin`, `audit_end`, `audit_as`, `audit_who_now`, `audit_who_text`, `audit_web_who`, `audit_web_begin`, `audit_web_end`, `audit_note`, `_audit_thread`, `audit_value`, `audit_line`, `audit_kind`, `audit_flush`, `audit_bulk_begin`, `audit_bulk_end`, `audit_device`, `audit_login_req`, `_help_audit`, `audit_selftest`
- nutzt: 042_geraete_fernzugriff (trust_dev, trust_dev_name, trust_entry_by_h); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 040_speichern_passwort (web_pw_active)
- genutzt von: 9 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/protokoll_wer_test.py` · Selbsttest `audit_selftest`

### `639zzzzzzzzzzy_pi_auftraege_karte.py` · 202 Zeilen
Karte «📨 Pi-Aufträge» auf der Entwickler-Seite (Besitzer 15.12.2026 20:33) – NUR Anzeige: wie viele Aufträge an den Pi-Claude warten / laufen (mit bisheriger Zeit und Kosten, letztem Schritt, Restzeit, geänderten Dateien – 19.12.2026) / auf mehr Zeit warten, die letzten 5 erledigten mit Kosten und «Einsendung geschickt», Link zur bestehenden Ansicht (Einstellungen › System & Updates › Entwickler-…
- Einstieg (Kopf): PAK_PY (zd_exec, Zusatz-ZIP): pa_karte(), pa_karte_text(), pa_tk() (Fenster), _639zzzzzzzzzzy_routes() (ROUTE_HOOKS: /api/piauftraege (GET, nur Administrator über PC_PATHS)), PA_KARTE_JS (devExtras in 530 ruft paKarte(), Fenster: Abschnitt «Developer» in 639c ruft pa_tk())
- Entscheide (Kopf): Auftrag des Besitzers 15.12.2026 20:33 (Codewort): nur Anzeige, nichts Neues steuern; wartend / läuft (Zeit, Kosten) / «wartet auf mehr Zeit»; letzte 5 erledigte mit Kosten und «Einsendung geschickt» (Zeit); Link zur Entwickler-Kopie; keine neuen Abfragen ins Netz; 5 Sprachen; Aussehen wie die Karten von 4.97.1. Auftrag 19.12.2026 (Codewort): bei laufenden Aufträgen zusätzlich letzter Schritt, Kosten bisher / Budget, Restzeit / Zeitlimit, Anzahl geänderter Dateien (pa_live, alle 20 s)
- Funktionen: `pa_karte`, `_pa_k_cost`, `pa_karte_text`, `pa_tk`, `_639zzzzzzzzzzy_routes`, `_pf_pak`, `pa_karte_selftest`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzy_routes`, `PAGE_FILTERS` ← `_pf_pak`
- nutzt: 639zzzzzzzt_pi_claude (pa_hidden, pa_live, pa_live_lines, pa_mem)
- genutzt von: 1 Teilen
- Themen (CI): karte, pi-claude, programm
- Tests: `werkzeuge/pi_auftraege_karte_test.py` · Selbsttest `pa_karte_selftest`

### `639zzzzzzzzzzz_ruhig_zeigen.py` · 61 Zeilen
Seiten ruhig zeigen (Besitzer 17.12.2026 13:44) – jede Seite von render_page hält ihren Inhalt (body > main) unsichtbar, bis ihr Umbau fertig ist (Karten, Klappen, Mehr-Stil …), dann erscheint sie auf einmal ohne Flackern; Kopfzeile und × bleiben sofort sichtbar; Rückfall: spätestens 2 s nach dem Seitenanfang trotzdem zeigen (auch bei JS-Fehler). Drucken / PDF unverändert.
- Einstieg (Kopf): _pf_rz() (PAGE_FILTERS: als erstes in <head>), RZ_HEAD (window.MWBAU: warte(name[, nach]) / fertig(name) / wartet(name)); 18.12.2026: offenes Untermenü-Fenster (body.fx-open) = Inhalt sofort sichtbar / antippbar; Wetter 639zzzzzzzzzzw meldet «seite»; melden: 530 («seite»: Einstellungen / Schutz gebaut + erster Zustand), 540 («seite»: Anleitung gebaut), 639zzzg («ms»: Mehr-Stil, nur wo er Zeilen baut), 639wl («lk»: Klappen / Karten), 639wm («km»: Karten Mehr)
- Entscheide (Kopf): «Einfachste Lösung, für alle Seiten» (Besitzer 17.12.2026 13:44, Codewort): im gemeinsamen Seitenkopf jede Seite unsichtbar, bis ihr Umbau fertig ist, Rückfall spätestens nach 2 s (auch bei JS-Fehler); die Umbau-Teile melden «fertig», Seiten ohne Umbau gleich nach dem Laden zeigen; nur den Inhalt verstecken, Kopfzeile / × sofort sichtbar; Drucken / PDF unverändert; kein Verhalten ändern, nichts entfernen; Pi-Fenster (Tk) nicht betroffen
- Funktionen: `_pf_rz`
- trägt ein: `PAGE_FILTERS` ← `_pf_rz`
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/direktlink_langsam_test.py`, `werkzeuge/ruhig_zeigen_test.py`, `werkzeuge/seiten_tempo_test.py`

### `639zzzzzzzzzzzp_pakete_nachladen.py` · 985 Zeilen
«📦 Pakete» – eine zentrale Liste aller optionalen Pakete (Karten, Stimmen, KI, Spiele) unter Einstellungen › System & Updates (Web + Fenster, nur Administrator): Grösse und Stand je Paket, «Alle laden» / «Ausgewählte laden» nacheinander mit Gesamtfortschritt, vorher Summe + Platzprüfung, Pause während eines Alarms; geladen wird mit den bestehenden Download-Funktionen; einmal nach der Erst-Einrich…
- Einstieg (Kopf): PAKETE (Register, Programmtext in der ZIP: PAKETE_PY), pk_entry(), pk_state(), pk_start(), pk_cancel(), pk_api(), pk_hint(), _ra_639zzzzzzzzzzzp_pakete() (ROLE_HOOKS), _639zzzzzzzzzzzp_routes() (ROUTE_HOOKS: /api/pakete (GET, POST)), _um_639zzzzzzzzzzzp() (CFG_MIGRATIONS)
- Entscheide (Kopf): Pakete-Seite nur für Admin, Gruppen Karten / Stimmen / KI / Spiele / Medien, «Alle laden» + «Ausgewählte laden» nacheinander, Summe + Platzprüfung vorher, Pause bei Alarm, Knöpfe an den einzelnen Orten bleiben, Hinweis einmal nach der Erst-Einrichtung (Besitzer 18.12.2026 23:57); KI-Modell (170) und eigenes Modell (195) nicht vorgewählt, nie in «Alle laden», Hinweis «schaltet die KI-Erkennung ein» (Besitzer 19.12.2026 00:47)
- Funktionen: `_ra_639zzzzzzzzzzzp_pakete`, `_um_639zzzzzzzzzzzp`, `pk_blocked_here`, `_639zzzzzzzzzzzp_routes`, `_pk_tk_build_section`, `_pk_tk_panel`, `_help_pk`, `_pk_fn`, `_pk_g`, `_pk_prog_dl`, `_pk_stop_dl`, `pk_entry`, `_pk_try`, `pk_size`, `pk_stand`, `pk_rest`, `pk_disk`, `pk_list`, `pk_by_id`, `pk_free`, `pk_reserve`, `pk_alarm`, `_pk_kq_upd`, `_pk_kq_disk`, `_pk_marker`, `_pk_prog_dl_sub`, `_pk_stop_dl_sub`, `_pk_voices`, `_pk_ai_prog`, `_pk_blinki_mid`, `_pk_fotaq_need`, `pk_progress`, `_pk_wait_alarm`, `_pk_one`, `_pk_work`, `pk_plan`, `pk_start`, `pk_cancel`, `pk_fmt`, `pk_hint`, `pk_state`, `pk_api`, `pk_selftest`
- Routen: `/api/pakete (POST)`
- überschreibt: `App._build_section` (639zzzzzzzzzzu)
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzp_pakete`, `CFG_MIGRATIONS` ← `_um_639zzzzzzzzzzzp`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzp_routes`
- nutzt: 639zzd_bestimmen (bio_free_need)
- Themen (CI): programm, update
- Tests: `werkzeuge/pakete_test.py` · Selbsttest `pk_selftest`

### `639zzzzzzzzzzzza_vnc_web_novnc.py` · 14127 Zeilen
noVNC 1.7.0 als EIN Skript (VNC_NOVNC_JS) für die Seite «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb).
- Einstieg (Kopf): VNC_NOVNC_JS (Literal, kommt beim Bauen in die Zusatz-ZIP), VNC_NOVNC_SHA256, VNC_NOVNC_VER
- Entscheide (Kopf): Pi-Bildschirm (VNC) im Browser mit noVNC, Dateien in die Zusatz-ZIP, Herkunft / Prüfsumme dokumentiert (Besitzer 18.12.2026 21:15)
- Themen (CI): programm, web
- Tests: `werkzeuge/vnc_bildschirm_test.py`

### `639zzzzzzzzzzzzb_vnc_web_rechte.py` · 1248 Zeilen
«🖥 Pi-Bildschirm (VNC)» – der Desktop des Pi im Browser (noVNC aus Teil 639zzzzzzzzzzzza) über eine WebSocket-Weiterleitung durch MoveEye zum lokalen VNC-Dienst (wayvnc unter Wayland, x11vnc unter X11, nur 127.0.0.1); Schalter ab Werk aus, eigenes VNC-Passwort, nur Administrator, nicht im Host-Modus; Vollbild, Handy-Tastatur mit Sondertasten, Gesten (Direkt / Touchpad), Zwischenablage in beide Ri…
- Einstieg (Kopf): _ra_639zzzzzzzzzzzzb_vnc() (ROLE_HOOKS), Programmtext in der ZIP (VNC_PY, zd_exec): _639zzzzzzzzzzzzb_routes() (ROUTE_HOOKS: /vnc, /vnc/novnc.js, /api/vnc (GET, POST), /vnc/ws (WebSocket)), vnc_detect(), vnc_cmd(), vnc_set(), vnc_start(), vnc_stop(), vnc_state(), vnc_ticket(), vnc_pw_set(), vnc_install(), vnc_guard(), VNC_PAGE, VNC_PAGE_JS; der Wächter _vnc_tick + atexit startet erst mit dem Webserver
- Entscheide (Kopf): Pi-Bildschirm (VNC) im Browser, Entwicklerbereich + Mehr › Werkzeuge, Vollbild, Tastatur mit Sondertasten, Maus-Gesten, nur Admin, ab Werk aus; Pi-Fenster (Tk) bewusst nicht (Besitzer 18.12.2026 21:15); Zwischenablage in beide Richtungen, Inhalt nie ins Protokoll (Besitzer 18.12.2026 21:20); Tastatur offen auf Handy / iPad: eine schmale Zeile, Sondertasten halbdurchsichtig über dem Bild, Zoom folgt dem Zeiger, Stufe pro Gerät gemerkt (mw-vnc-kbzoom, erstes Mal 2× – quer: Breite füllen (Besitzer 20:09) –, max. 5×), Tastatur zu = wie vorher (Besitzer 21.12.2026 19:42)
- Funktionen: `_ra_639zzzzzzzzzzzzb_vnc`, `_vnc_dir`, `_vnc_runtimes`, `_vnc_open_outside`, `_vnc_kbd`, `vnc_detect`, `_vnc_help`, `vnc_cmd`, `vnc_listening`, `_vnc_pidfile`, `_vnc_kill_left`, `_vnc_log_tail`, `vnc_start`, `vnc_stop`, `vnc_stop_quiet`, `_vnc_tick`, `vnc_who`, `vnc_guard`, `vnc_set`, `vnc_pw_set`, `vnc_ticket`, `vnc_ticket_take`, `_vnc_install_run`, `vnc_install`, `vnc_state`, `_vnc_ws_frames`, `_vnc_ws_head`, `_vnc_bridge`, `_639zzzzzzzzzzzzb_routes`, `vnc_page`, `_help_vnc`, `vnc_selftest`
- Routen: `/vnc`, `/vnc/novnc.js`, `/api/vnc (POST)`, `/vnc/ws`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzb_vnc`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzb_routes`
- nutzt: 040_speichern_passwort (pw_check, pw_hash, web_pw_active)
- Themen (CI): programm, rechte, web
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/vnc_bildschirm_test.py` · Selbsttest `vnc_selftest`

### `639zzzzzzzzzzzzzc_kamera_pause.py` · 240 Zeilen
Zusatzkamera pausieren und umbenennen (Besitzer 19.12.2026, Auftrag «Kamera pausieren + umbenennen», Codewort) – auf jeder Karte einer Zusatzkamera in Einstellungen › Kameras (/cams) «⏸ Pause» / «▶ Weiter» neben «Drehen» und «Spiegeln» und «✎ Name»; pausiert = kein Stream, kein Datenverkehr, keine Bewegungserkennung, kein Alarm (die Kamera wird nicht geöffnet, 440 cams_on), das Bild grau mit «pau…
- Einstieg (Kopf): cam_pause_set(), cam_name_set(), cam_pause_state(), _639zzzzzzzzzzzzzc_routes() (ROUTE_HOOKS: /api/campause GET / POST), CP_CAMS_JS (auf CAMS_PAGE)
- Entscheide (Kopf): Pause und Name pro Zusatzkamera, Pause bleibt nach Neustart, Hauptkamera nicht pausierbar (Schutz nie versehentlich blind) (Besitzer 19.12.2026, Codewort)
- Funktionen: `cam_pause_state`, `cam_pause_set`, `cam_name_set`, `_639zzzzzzzzzzzzzc_routes`, `_help_cp`, `cp_selftest`
- Routen: `/api/campause (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzc_routes`
- nutzt: 440_zusatzkameras (cam_name, cams_apply, cams_on, cams_status); 200_erkennung_videoquellen (source_label)
- genutzt von: 1 Teilen
- Themen (CI): erkennung, programm
- Tests: Selbsttest `cp_selftest`

### `639zzzzzzzzzzzzzd_menue_durchsicht.py` · 28 Zeilen
Menü-Durchsicht V1 / V2 (Besitzer 19.12.2026, Codewort) – Texte der neuen eindeutigen Namen
- Einstieg (Kopf): _HX_MD (Texte), md_selftest
- Entscheide (Kopf): Menü-Durchsicht V1 Namen + V2 Doppeltes als Links (Besitzer 19.12.2026, Codewort); nichts entfernt
- Funktionen: `md_selftest`
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `md_selftest`

### `639zzzzzzzzzzzzze_terminal.py` · 701 Zeilen
«💻 Terminal» (Besitzer 19.12.2026, Fragebogen + Codewort) – Befehle auf dem Pi vom Handy aus: eine Seite
- Einstieg (Kopf): term_run() / term_start() / term_job(), term_kind() (lesen / frei / Rückfrage / nie), term_free_set(), _639zzzzzzzzzzzzze_routes() (ROUTE_HOOKS: /terminal, /api/terminal GET / POST), ccf_tool_defs / ccf_run_tool / ccs_confirm (Werkzeug «terminal»)
- Entscheide (Kopf): Terminal (Besitzer 19.12.2026 18:37 Fragebogen, 18:53 Codewort, 18:55 Ergänzung) – siehe unten wörtlich
- Funktionen: `term_guard`, `term_free_left`, `term_free_set`, `term_kind`, `term_who`, `_term_cmdline`, `term_start`, `term_kill`, `term_job`, `term_run`, `term_state`, `_639zzzzzzzzzzzzze_routes`, `term_page`, `_help_term`, `term_selftest`, `term_claude_ready`, `ccf_tool_defs`, `term_claude`, `ccf_run_tool`, `ccs_confirm`, `cc_call`
- Klassen: `_TermNoZip` (0 Methoden)
- Routen: `/terminal`, `/api/terminal (POST)`
- überschreibt: `cc_call` (639zzzzk_claude_zzzzzzz_rucksack); `ccf_run_tool` (639zzzzk_claude_zzzzzzz_rucksack); `ccf_tool_defs` (639zzzzk_claude_zzzzzzz_rucksack); `ccs_confirm` (639zzzzk_claude_zzz_steuern)
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzze_routes`
- nutzt: 639zzzzk_claude_zzz_steuern (ccs_act, ccs_confirm, ccs_tainted); 639zzzzk_claude_werkzeuge (ccf_run_tool, ccf_tool_defs); 040_speichern_passwort (web_pw_active); 639zzzzk_blinki_y_cloud (blinki_scrub); 639zzzzk_blinki_zzz_steuern (bks_phrase_say); 639zzzzk_claude_chat (cc_call)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/terminal_test.py` · Selbsttest `term_selftest`

### `639zzzzzzzzzzzzzf_panorama.py` · 2709 Zeilen
«📸 Panorama / 360°-Foto» (Besitzer 19.12.2026, Fragebogen 22:05 + Codewort 22:11) – der Kopf fährt
- Einstieg (Kopf): pnr_start() / pnr_cancel() / pnr_state(), pnr_plan(), pnr_project() (eigene Projektion aus den Winkeln, pnr_refine), pnr_stitch_cv(), pnr_nadir() (Variante 4 + Abzeichen), pnr_tl_tick() / pnr_tl_render() (aus Timelapse.update / timelapse_render 220, tld_tick 639zzzv), pnr_mp4_spherical(), PNR_VIEW_JS (window.mwPano: Live, REC_PAGE, TAUSCH_PAGE), _tcp_639zzzzzzzzzzzzzf (TEXT_CHOICE_HOOKS: timelapse_kind), (OpenCV-Stitcher), pnr_gpano_jpeg() / pnr_gpano_read() (XMP «GPano»), pnr_alarm(), _639zzzzzzzzzzzzzf_routes() (ROUTE_HOOKS: /api/pano GET / POST, /api/pano/last.jpg, /api/pano/thumb/<n>.jpg), _ra_639zzzzzzzzzzzzzf (ROLE_HOOKS: Recht «arm» wie der Foto-Knopf), PNR_WEB_JS (Live-Reiter); 5.12.0 Mosaik: pnr_grid() / pnr_thumb_put() / pnr_cover() / pnr_rest() / pnr_mosaic() (Stand von /api/pano), pnr_window_progress() (Fenster); «📱 Handy bewegen» im Vollbild: PNR_VIEW_JS (gy / look / onOri / gyroApply, window.mwPano.view() für Tests); Breite / Höhe (20.12.2026): pnr_choice() / pnr_choice_save() (CFG pano_width / pano_rows), _pnr_wide_rows(), pnr_wide_geom(), pnr_ratio_est() / pnr_ratio_txt() (Seitenverhältnis vor dem Start), pnr_crop_box() (schwarze Ränder), pnr_fit(), /api/pano POST action «choice», Fenster pnr_window_choose() / pnr_window_info(); «Zusammensetzen» (20.12.2026 20:18): pnr_join_choice(), pnr_join_method(), pnr_join_est(kind, quality, n, method) (CFG pano_join)
- Entscheide (Kopf): Panorama / 360°-Foto (Besitzer, Fragebogen 19.12.2026 22:05, Codewort 22:11; Ergänzungen 22:13–22:16, Codewort 22:19; Nadir «4», Codewort 22:23); Mosaik-Vorschau + Restzeit + «📱 Handy bewegen» (Besitzer 20.12.2026, Codewort); Breite × Höhe des breiten Panoramas (Besitzer 20.12.2026, «etwas zu breit, dürfte ruhig etwas höher sein»); «Zusammensetzen» einstellbar (20:18, Codewort) – siehe unten
- Funktionen: `pnr_geo`, `_pnr_cols`, `pnr_choice`, `pnr_join_choice`, `pnr_join_method`, `pnr_choice_save`, `pnr_plan`, `_pnr_span`, `_pnr_wide_rows`, `_pnr_plan_ov`, `pnr_ratio_txt`, `pnr_alarm_mark`, `pnr_alarm`, `pnr_busy_reason`, `_pnr_sleep`, `_pnr_hires`, `_pnr_ae`, `_pnr_test_world`, `pnr_render_view`, `_pnr_shot`, `_pnr_cam_uv`, `_pnr_out_dirs`, `_pnr_footprint`, `_pnr_weight`, `_pnr_layout`, `pnr_wide_geom`, `pnr_ratio_est`, `pnr_gains`, `pnr_refine`, `pnr_project`, `_pnr_smear`, `pnr_badge_place`, `_pnr_badge_img`, `pnr_nadir`, `_pnr_mem_free_mb`, `pnr_crop_box`, `_pnr_crop`, `pnr_fit`, `pnr_stitch_cv`, `pnr_gpano_xml`, `pnr_gpano_jpeg`, `pnr_gpano_read`, `pnr_rucksack_put`, `_pnr_save`, `pnr_dir`, `pnr_join_est`, `pnr_grid`, `pnr_thumb_put`, `pnr_cover`, `pnr_rest`, `pnr_mosaic`, `pnr_start`, `pnr_cancel`, `_pnr_run`, `_tcp_639zzzzzzzzzzzzzf`, `pnr_tl_kind`, `pnr_tl_tick`, `pnr_tl_photos`, `pnr_tl_cleanup`, `pnr_tl_days`, `_mp4_boxes`, `_mp4_find`, `pnr_mp4_spherical`, `pnr_mp4_spherical_read`, `pnr_tl_render`, `pnr_tl_render_bg`, `pnr_state`, `_pnr_has_head`, `_639zzzzzzzzzzzzzf_routes`, `_ra_639zzzzzzzzzzzzzf`, `pnr_window_go`, `pnr_window_info`, `pnr_window_choose`, `_pnr_window_start`, `_pnr_window_cancel`, `pnr_window_progress`, `_help_pnr`, `pnr_selftest`
- Klassen: `_PnrStop` (0 Methoden)
- Routen: `/api/pano (POST)`, `/api/pano/test (POST)`, `/api/pano/thumb/<int:n>.jpg`, `/api/pano/last.jpg`
- Einstellungen: `timelapse_kind`, `pano_badge_place`
- trägt ein: `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzzzzzzzzzf`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzf_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzf`
- nutzt: 639zzc_datentausch (_tz_folders_save, _tz_load, _tz_unique, _tz_write_json …); 315_referenz_scan (_refscan_grab, _refscan_move, refscan_is_dark); 067_speicherkarte (cleanup_report, cleanup_rm); 072_servo_planer (servo_blocked, servo_goto); 120_eigenes_wlan_uhr_ort (gps_now, place_name); 290_simulator_verbindung (cam_fov, servo_half); 639zzzv_zeitraffer_taeglich (_tld_skip, tld_busy); 020_einstellungen (manual_active) · +9 Teile
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/panorama_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `pnr_selftest`

### `639zzzzzzzzzzzzzg_ruhige_anzeige.py` · 52 Zeilen
«Ruhige Anzeige» (Besitzer 20.12.2026) – Schnellschalter behalten ihren Platz (grau statt weg,
- Einstieg (Kopf): _HX_RUHIG (hx_register), ruhig_selftest()
- Entscheide (Kopf): Ruhige Anzeige (Besitzer 20.12.2026, Codewort) – siehe unten wörtlich
- Funktionen: `ruhig_selftest`
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/sim_wahl_test.py` · Selbsttest `ruhig_selftest`

### `639zzzzzzzzzzzzzh_sim_wahl.py` · 1016 Zeilen
Simulator «von Hand gewählt» bleibt gewählt, «Freigeben» (Besitzer 20.12.2026); Pop-up «Simulator wählen»,
- Einstieg (Kopf): sim_pick_use() / sim_pick_way() (550 «use», Fenster, Freigeben), sim_pick_set(), sim_pick_active(), sim_chosen() (180 _tun_reclaim, 300 sim_auto_adopt), sim_line_up() (180 Tunnel-Aufbau), sim_title() / sim_lines() / sim_gone_tick() (Name, Zustand, Ausfall), sim_pick_route() (180 helper_tick, alle 10 s), sim_release() (550 «release»), sim_pick_info() / sim_pick_rows() (340 sim_status «pick»), simwahl_tk_build() (570 Abschnitt Simulator), SIMPOP_JS (Seite Sim, Pop-up), sim_reach_kick() (Faden «simreach» bei Bedarf: /info der gefundenen Simulatoren, höchstens alle 12 s)
- Entscheide (Kopf): Wahl bleibt «Bis ich neu wähle oder er ~3 Min. ganz weg ist», «Freigeben = MoveEye nimmt sofort den anderen», Tunnel bleibt offen (Besitzer 20.12.2026, Codewort); Pop-up «Simulator wählen», nur Webseite, Weg automatisch (Besitzer 21.12.2026, Codewort 21:00) – siehe unten wörtlich; zwei Linien, Name Computername + Linie, Ausfall nur melden: MoveEye wechselt nie von selbst, auch nicht mehr nach ~3 Min. (Besitzer 22.12.2026, Codewort 15:25)
- Funktionen: `_sim_url_norm`, `_um_sim_linien`, `sim_pick_set`, `_sim_found_recent`, `sim_pick_active`, `sim_chosen`, `sim_used_mark`, `sim_line_up`, `_sim_pick_home`, `_url_hp`, `_sim_u`, `_tun_id_set`, `_tun_ask`, `_tun_ident`, `_tun_entry`, `_tun_url_line`, `_tun_match_url`, `tunnel_name`, `sim_line_now`, `sim_title`, `sim_title_text`, `sim_lines`, `tunnel_codes_text`, `sim_used_online`, `sim_bar_state`, `sim_ok_now`, `sim_gone_tick`, `sim_others`, `sim_gone_info`, `_sim_info_get`, `sim_direct_ok`, `sim_reach_kick`, `sim_pick_way`, `sim_pick_use`, `_sim_route_to`, `sim_pick_route`, `_sim_same_host`, `sim_moved`, `sim_release_targets`, `_sim_reopen`, `sim_release`, `sim_pick_rows`, `sim_pick_info`, `simwahl_tk_lines`, `simwahl_tk_build`, `_help_simwahl`, `_help_simpop`, `simwahl_selftest`
- Einstellungen: `sim_pick_url`, `sim_pick_t`, `sim_pick_direct`, `sim_pick_home`
- trägt ein: `CFG_MIGRATIONS` ← `_um_sim_linien`
- nutzt: 180_ki_tierarten_helfer_tunnel (_sim_token, sim_key, sim_switch, tunnel_active …); 300_werkzeuge_simulator3d (_host_clean, sim_found, sim_host); 290_simulator_verbindung (sim_base); 340_spiele_seiten (sim_picture_ok)
- genutzt von: 9 Teilen
- Themen (CI): programm, simulator
- Tests: `werkzeuge/schliessen_alle_test.py`, `werkzeuge/sim_linien_test.py` · Selbsttest `simwahl_selftest`

### `639zzzzzzzzzzzzzi_kamera_assistent.py` · 1316 Zeilen
«🎥 Kamera-Assistent» (Besitzer 20.12.2026, Codewort) – im Live-Bild eine Person oder einen
- Einstieg (Kopf): kas_start() / kas_stop() / kas_state(), KasFollow (Person / Gegenstand, step()), KasHead (Totzone, Glättung, Tempo-Grenze), kas_busy_reason(), _639zzzzzzzzzzzzzi_routes() (ROUTE_HOOKS: /api/kassist GET / POST start {x, y} · stop · set {rec}), _ra_639zzzzzzzzzzzzzi (ROLE_HOOKS: Recht «head» wie Kopf steuern), KAS_WEB_JS (Schnellschalter + Antippen + Rahmen im Live-Bild), kas_window_go() / kas_window_tick() (Fenster: Schnellschalter in 570 _qs_list, Klick ins Bild, Rahmen über dem Bild), kas_rec_keep() / kas_rec_low() (Aufnahme beim Folgen: so lange wie der Assistent, Stopp bei knappem Speicher), kas_selftest
- Entscheide (Kopf): Kamera-Assistent (Besitzer 20.12.2026, Fragebogen + Codewort) – siehe unten wörtlich; Nachtrag (Besitzer 20.12.2026): «Aufnahme beim Folgen» läuft so lange wie der Assistent (statt höchstens 10 Min.), Speicher knapp -> Aufnahme stoppt mit Hinweis, das Folgen läuft weiter; ⏺ behält die 10 Min.
- Funktionen: `_kas_px`, `kas_hist`, `kas_hist_d`, `kas_make_tracker`, `_kas_small`, `kas_thing_box`, `_kas_in`, `_kas_c`, `kas_aim`, `_kas_tw`, `kas_test_objects`, `kas_test_view`, `kas_test_on`, `kas_grab`, `kas_has_head`, `kas_alarm_mark`, `kas_alarm`, `kas_block_reason`, `kas_busy_reason`, `kas_note`, `kas_start`, `kas_stop`, `kas_rec_low`, `kas_rec_keep`, `kas_release`, `_kas_head_pos`, `kas_tick`, `kas_loop`, `kas_state`, `_639zzzzzzzzzzzzzi_routes`, `_ra_639zzzzzzzzzzzzzi`, `kas_window_go`, `kas_window_geo`, `kas_window_click`, `kas_window_tick`, `kas_window_on`, `_help_kas`, `kas_selftest`
- Klassen: `KasFollow` (8 Methoden), `KasHead` (2 Methoden)
- Routen: `/api/kassist (POST)`, `/api/kassist/test (POST)`
- Einstellungen: `kassist_rec`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzi_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzi`
- nutzt: 162_kopf_auto (kopf_pan_add, kopf_pct_per_deg, kopf_tilt_add); 639zzzzzzzzzzzzzf_panorama (pnr_alarm, pnr_alarm_mark, pnr_busy_reason); 072_servo_planer (servo_blocked, servo_pos); 290_simulator_verbindung (cam_fov, servo_half); 020_einstellungen (quick_rec); 041_benutzer_zugang (user_perms_list); 415_entfernung_gehtest (walktest_on); 420_webzugang_aufnahmen (rec_dir) · +2 Teile
- genutzt von: 1 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/kamera_assistent_test.py` · Selbsttest `kas_selftest`

### `639zzzzzzzzzzzzzm_rucksack_versteck.py` · 1627 Zeilen
«🔏 Verstecktes im Kanal» im «Digitalen Rucksack» (/tausch/versteck, nur Administrator) – einen ntfy-Kanal
- Einstieg (Kopf): _639zzzzzzzzzzzzzm_routes() (ROUTE_HOOKS: /tausch/versteck, /tausch/geheim, /api/versteck (POST)), _ra_639zzzzzzzzzzzzzm() (ROLE_HOOKS), _pf_639zzzzzzzzzzzzzm() (PAGE_FILTERS: Zeile im Rucksack), VK_CORE_JS (window.VK: lesen / verstecken), VK_SECRET_JS (window.VKS: geheimer Text), vk_relay(), vk_topic() (die vier Push-Themen aus 635d, nur lesen), VK_CSS (Aussehen nach der Vorlage)
- Entscheide (Kopf): Besitzer 22.12.2026 12:06 (Codewort): Kanal und geheime Zahlen nur im Browser; nur was der Server hat, MoveEye speichert nichts; nur Administrator; Ort auf der Karte, kopierte Nachricht einfügen, selbst senden (Ort: Karte, MoveEye-Gerät, Handy nur mit https) · Besitzer 22.12.2026 17:17 (Codewort): eigene Knöpfe (ein Tipp sendet, ohne Nachfrage), freier Text mit Vorschau, Antwort 2 Min. abwarten, Akkustand / eigene feste Texte als Antwort, geheimer Text (Passwort nur im Browser), Lese-Seite für die Familie ohne Kanal und Orte · Besitzer 22.12.2026 22:03 (Codewort, freigegebene Vorlage): fünf Kanäle oben (Mein Kanal, Alarm, Info, Gerät, Claude), der gewählte leuchtet blau; Knöpfe und Gruppen Senden / Lesen / Einrichten nur bei «Mein Kanal»; Mehr / Weniger zeigen; einzelne Nachrichten ausblenden statt löschen; Karte unter ihrer Nachricht, nur eine offen; Aussehen folgt dem Stil Klassisch / Apple – unten wörtlich · Besitzer 22.12.2026 23:05 (Codewort): auch die Lese-Seite /tausch/geheim im gleichen Aussehen; Statuszeile, graue Zusatzzeilen und «Weniger zeigen» nur am Listenende bleiben so
- Funktionen: `vk_may_read`, `_ra_639zzzzzzzzzzzzzm`, `vk_host`, `vk_ips`, `vk_ssl`, `vk_request`, `vk_messages`, `vk_topic`, `vk_relay`, `_639zzzzzzzzzzzzzm_routes`, `_vk_fill`, `_vk_look`, `vk_page`, `vk_read_page`, `_pf_639zzzzzzzzzzzzzm`, `_help_vk`, `vk_selftest`
- Klassen: `VkError` (0 Methoden), `_VkConn` (2 Methoden)
- Routen: `/tausch/versteck`, `/tausch/versteck/`, `/tausch/geheim`, `/tausch/geheim/`, `/api/versteck (POST)`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzm`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzm_routes`, `PAGE_FILTERS` ← `_pf_639zzzzzzzzzzzzzm`
- nutzt: 635d_ntfy_themen (ntfy_base, ntfy_topic_name, ntfy_topics_active); 578_sicher (sx_err); 635b_push_kurz (push_url_is_ntfy); 639zzc_datentausch (tausch_who); 639zzq_offline_karten (kq_role); 639zzzzzzzzzzzzzvb_stil_kacheln_unterseiten (ku_look)
- genutzt von: 1 Teilen
- Themen (CI): programm, rucksack
- Tests: `werkzeuge/versteck_test.py` · Selbsttest `vk_selftest`

### `639zzzzzzzzzzzzzma_tresor_kern.py` · 1227 Zeilen
«🔐 Tresor» im Digitalen Rucksack, der Kern – Verschlüsselung, Ablage auf dem Laufwerk, Öffnen mit
- Einstieg (Kopf): trs_setup(), trs_open(), trs_get(), trs_up_start() / trs_up_chunk() / trs_up_finish(), trs_read(), trs_backup_parts(), trs_import_open()
- Entscheide (Kopf): Besitzer 24.12.2026 00:17 (Codewort): alle sehen den Tresor, öffnen nur mit Passwort (mind. 10 Zeichen) oder Notfall-Code auf Papier (darf alles wie der Besitzer, jede Benutzung Push + Protokoll); schliesst nach 5 Min. ohne Tun; Papierkorb 30 Tage; nie Namen, Anzahl oder Grösse zeigen
- Funktionen: `tresor_selftest`, `trs_gcm`, `trs_ready`, `trs_hkdf`, `trs_scrypt`, `trs_pw`, `_trs_code_sum`, `trs_code_new`, `trs_code_clean`, `_trs_wrap_aad`, `trs_wrap`, `trs_unwrap`, `trs_blob_head`, `trs_blob_key`, `_trs_piece`, `trs_seal`, `trs_unseal`, `trs_pack`, `trs_stream`, `trs_wipe`, `trs_base`, `trs_dir`, `_trs_sync_dir`, `_trs_open_new`, `trs_write`, `trs_head_ok`, `trs_head`, `trs_head_save`, `trs_exists`, `_trs_heal`, `_trs_can_write`, `_trs_idx_new`, `_trs_idx_load`, `_trs_idx_save`, `trs_log`, `_trs_f`, `_trs_rm`, `_trs_tidy`, `trs_nf_key`, `_trs_fail_file`, `_trs_fails`, `_trs_fails_save`, `trs_wait`, `trs_try`, `_trs_th`, `_trs_end`, `_trs_expire`, `trs_sweep`, `trs_get`, `trs_left`, `trs_close`, `_trs_session`, `trs_pw_check`, `trs_setup`, `trs_open`, `trs_pw_change`, `trs_code_make`, `trs_code_ok`, `trs_text`, `trs_find`, `trs_list`, `trs_secret`, `trs_entry`, `trs_rename`, `trs_trash`, `trs_purge`, `trs_usage`, `trs_room`, `_trs_up_drop`, `trs_up_start`, `trs_up_chunk`, `trs_up_finish`, `trs_up_abort`, `trs_read`, `trs_stand`, `trs_stand_set`, `trs_due`, `trs_backup_parts`, `trs_imp_dir`, `trs_imp_start` … (+4)
- Klassen: `TrsErr` (1 Methoden), `trs_change` (3 Methoden)
- nutzt: 639zzc_datentausch (tausch_clean_name, tausch_disk_free, tausch_ext, tausch_fmt …)
- genutzt von: 1 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/tresor_test.py` · Selbsttest `tresor_selftest`

### `639zzzzzzzzzzzzzmb_tresor_wege.py` · 558 Zeilen
«🔐 Tresor», die Adressen (/tausch/tresor, /api/tresor…), Rechte, Push und Protokoll, «MoveEye sichern»
- Einstieg (Kopf): _639zzzzzzzzzzzzzmb_routes() (ROUTE_HOOKS), _ra_639zzzzzzzzzzzzzmb() (ROLE_HOOKS), trs_secure(), trs_snap_collect(), trs_snap_auto(), trs_snap_restore()
- Entscheide (Kopf): Besitzer 24.12.2026 00:17 (Codewort): nur https oder am Gerät selbst; keine Codes in Adressen; App-Schlüssel und Gäste nie; Push bei Notfall-Code und nach 5 Fehlversuchen; «MoveEye sichern» von selbst beim Öffnen, wenn sich etwas geändert hat, letzte 5
- Funktionen: `_ra_639zzzzzzzzzzzzzmb`, `_639zzzzzzzzzzzzzmb_routes`, `tresor_wege_selftest`, `trs_secure`, `trs_who`, `trs_push_on`, `trs_push`, `_trs_wifi_all`, `trs_snap_collect`, `trs_snap_save`, `trs_snap_auto`, `trs_snap_read`, `trs_snap_info`, `trs_snap_restore`, `trs_remind`, `trs_remind_loop`, `trs_pdf`, `_trs_routes`
- Routen: `/tausch/tresor`, `/tausch/tresor/`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzmb`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzmb_routes`
- nutzt: 639zzzzzzzzzzzzzma_tresor_kern (TrsErr, trs_aside, trs_backup_parts, trs_base …); 110_netz_wlan (_nm_saved, _run, qr_svg, wifi_backend …); 639zzc_datentausch (_tz_drive_ok, _tz_int, tausch_ext, tausch_push_send …); 040_speichern_passwort (import_settings, settings_data, web_pw_active); 574_anmelden_verschluesselt (seclogin_https_port, seclogin_own_ips, seclogin_url); 578_sicher (sx_err); 639zzzzzzzt_pi_claude (pc_paths); 639zzzzzzzzzzzzzmc_tresor_seite (tresor_page_html)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: Selbsttest `tresor_wege_selftest`

### `639zzzzzzzzzzzzzmc_tresor_seite.py` · 560 Zeilen
«🔐 Tresor», die Seite /tausch/tresor (öffnen, Dateien, Notizen, Zugangsdaten, Papierkorb, Notfall-Papier zum
- Einstieg (Kopf): TRESOR_PAGE, tresor_page_html(), _pf_639zzzzzzzzzzzzzmc() (PAGE_FILTERS: Kachel im Rucksack), TRESOR_TX
- Entscheide (Kopf): Besitzer 24.12.2026 00:17 (Codewort): Restzeit sichtbar, «Jetzt schliessen», zu beim Verlassen der Seite; Passwörter verdeckt bis zum Antippen; Notfall-Papier beim Einrichten drucken; beide Codes verloren = weg, das vorher bestätigen; nie Namen, Anzahl oder Grösse, solange er zu ist
- Funktionen: `tresor_page_html`, `_pf_639zzzzzzzzzzzzzmc`, `tausch_guest_html`, `tresor_seite_selftest`
- überschreibt: `tausch_guest_html` (639zzx)
- trägt ein: `PAGE_FILTERS` ← `_pf_639zzzzzzzzzzzzzmc`
- nutzt: 074_servo_diagnose (_h); 578_sicher (sx_req_lang); 639zzc_datentausch (tausch_guest_html); 639zzzzzzzzzzzzzm_rucksack_versteck (_help_vk)
- genutzt von: 1 Teilen
- Themen (CI): programm, web
- Tests: Selbsttest `tresor_seite_selftest`

### `639zzzzzzzzzzzzzn_netzkamera_loeschen.py` · 160 Zeilen
Netzwerk-Kamera löschen = überall weg (Besitzer 20.12.2026: gelöschte Netzwerk-Kameras tauchten in «Alle Kameras» weiter auf) – ein Löschen über Einstellungen › Kameras (✕ auf der Karte, 440 cams_remove), über die Kamerawahl in den Einstellungen (530 «Netzwerk-Kamera entfernen», 210 source_remove) oder im Pi-Fenster (570) nimmt die Kamera aus ALLEN Listen (ip_sources, extra_cams, extra_cams_off,…
- Einstieg (Kopf): ip_cam_forget() (aufgerufen von 210 source_remove und 440 cams_remove), IP_CAM_REFS (spätere Teile hängen (Schlüssel, Art) an), _um_ipcam_wipe (CFG_MIGRATIONS)
- Entscheide (Kopf): Löschen einer Netzwerk-Kamera nimmt sie aus allen Listen; einmalig alle Netzwerk-Kameras entfernen beim ersten Start der neuen Version (Besitzer 20.12.2026)
- Funktionen: `ip_cam_forget`, `_um_ipcam_wipe`, `ipcam_forget_selftest`
- Einstellungen: `ipcam_wipe_515_done`
- trägt ein: `CFG_MIGRATIONS` ← `_um_ipcam_wipe`
- nutzt: 440_zusatzkameras (cams_apply)
- genutzt von: 2 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/kamerawahl_test.py`, `werkzeuge/live_sauber_test.py`, `werkzeuge/netzkamera_loeschen_test.py`, `werkzeuge/sim_kamera_zurueck_test.py` · Selbsttest `ipcam_forget_selftest`

### `639zzzzzzzzzzzzzq_blatt_scan_claude.py` · 1909 Zeilen
«📄 Blatt-Scanner» (Besitzer 22.12.2026, Codewort) – MoveEye neben ein Blatt stellen, scharfes Foto, die vier
- Einstieg (Kopf): _639zzzzzzzzzzzzzq_routes() (ROUTE_HOOKS: /api/blatt (GET / POST), /api/blatt/foto.jpg, /api/blatt/bild.jpg, /blatt.js), _ra_639zzzzzzzzzzzzzq (ROLE_HOOKS), bs_find() / bs_flat() / bs_direction() (Bild-Rechnung, BLATT_BILD_PY), bs_photo(), bs_service() (LUPE_SVC_HOOKS, CV_READ_HOOKS), bs_af_open() / bs_af_poll() / bs_af_tend() (Autofokus nur fürs Scan-Foto), bs_block(), bs_approve(), bs_ask() (Cloud, nie mit Werkzeugen), BS_HOOK (CC_TOOL_HOOKS: scan_sheet), window.MWBLT (Knopf im Live-Bild, Karte im Claude-Chat)
- Entscheide (Kopf): Plan «Blatt-Scanner» (Besitzer 22.12.2026 20:56, Fragebogen + Codewort) – siehe unten; Autofokus nur für das Scan-Foto, danach zurück auf die vorherige Einstellung (Besitzer 23.12.2026)
- Funktionen: `_ra_639zzzzzzzzzzzzzq`, `bs_order`, `bs_quad_ok`, `_bs_fit4`, `chans_w`, `_bs_lines`, `_bs_paper`, `bs_find`, `_bs_refine`, `bs_ratio`, `bs_flat`, `bs_turn`, `_bs_ink`, `_bs_axis`, `_bs_updown`, `bs_direction`, `bs_purge`, `bs_shot`, `bs_drop`, `bs_block`, `bs_test_picture`, `bs_af_open`, `bs_af_start`, `bs_af_poll`, `bs_af_set`, `bs_af_is`, `bs_af_back`, `bs_af_tend`, `bs_af_quiet`, `bs_run_end`, `bs_run_start`, `bs_run_nofocus`, `bs_service`, `bs_photo`, `bs_new`, `bs_num`, `bs_corners`, `bs_render`, `bs_cut`, `bs_box`, `bs_approve`, `bs_turn_done`, `bs_view`, `bs_store`, `bs_split`, `bs_request`, `bs_run`, `bs_ready`, `bs_read`, `bs_solve`, `bs_asked`, `bs_tool_on`, `bs_tool_run`, `bs_api`, `_639zzzzzzzzzzzzzq_routes`, `bs_js_text`, `bs_loader`, `_pf_blatt`, `bs_tk_open`, `_help_bs`, `bs_selftest`
- Klassen: `_BsMap` (3 Methoden), `_BsUp` (1 Methoden)
- Routen: `/api/blatt (POST)`, `/api/blatt/foto.jpg`, `/api/blatt/bild.jpg`, `/blatt.js`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzq`, `LUPE_SVC_HOOKS` ← `bs_service`, `CV_READ_HOOKS` ← `bs_service`, `CC_TOOL_HOOKS` ← `BS_HOOK`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzq_routes`, `PAGE_FILTERS` ← `_pf_blatt`, `CC_TK_MORE_HOOKS` ← `(lambda: '📄 ' + tr('Scan a sheet'), lambda: bs_tk_open())`
- nutzt: 639zzzzk_claude_chat (_cc_call_once, _cc_on_event, _cc_thumb, _cc_user_parts …); 639zzc_datentausch (_tz_load, _tz_unique, _tz_write_json, tausch_room_error …); 639zzzzk_blinki_y_cloud (_bk_cfg_model, blinki_cloud_err, blinki_cloud_reason, blinki_cloud_refused …); 200_erkennung_videoquellen (CvSource, PiCamSource); 639zzzzk_claude_zzz_steuern (ccs_on, ccs_question); 030_zonen_anwesenheit_zeitplaene (apply_privacy); 072_servo_planer (servo_arrived); 210_demo (DemoSource) · +6 Teile
- Themen (CI): blinki, erkennung, programm
- Tests: `werkzeuge/blatt_scanner_test.py`, `werkzeuge/schliessen_alle_test.py` · Selbsttest `bs_selftest`

### `639zzzzzzzzzzzzzu_unterwegs.py` · 305 Zeilen
«Unterwegs» selbst ordnen (Besitzer 20.12.2026) – unter Mehr › «Unterwegs» der Knopf «✎ Reihenfolge» (nur Administrator): bei jedem Eintrag ↑ ↓, «Fertig» speichert, «Zurücksetzen» stellt ab Werk her, × bricht ab; gespeichert pro Gerät (CFG more_travel_order, für alle gleich).
- Einstieg (Kopf): unterwegs_merge(), unterwegs_set() (POST /api/more/order, ROUTE_HOOKS), _ra_639zzzzzzzzzzzzzu (ROLE_HOOKS: nur Administrator), _pf_mo() (PAGE_FILTERS: Reiter «more», nur Administrator), MO_JS / MO_CSS; zweite Einträge CC2_MORE_ROW / GEH2_MORE_ROW (5.18.0); die Reihenfolge selbst: 639zzzb (UNTERWEGS_ORDER, unterwegs_order(), more_travel_sorted())
- Entscheide (Kopf): (Besitzer 20.12.2026, Codewort) «Unterwegs» ab Werk: 1 Digitaler Rucksack, 2 Karte, 3 Wetter, 4 Chatten mit Claude, 5 Radio, 6 Bauen, 7 Almanach, 8 Morse-Modus, 9 Tour-Video. Neu selbst verschiebbar: Knopf «✎ Reihenfolge» → bei jedem Eintrag ↑ ↓ (kein Ziehen), «Fertig» speichert, «Zurücksetzen» stellt ab Werk her. Gespeichert pro Gerät in CFG (für alle gleich), ändern nur Administrator. Einträge, die nicht sichtbar sind (Rechte / abgeschaltet), bleiben in der Reihenfolge erhalten; neue künftige Einträge kommen ans Ende. (Besitzer 21.12.2026, 18:08) «Chatten mit Claude» und «Bauen» bleiben in «Unterwegs»; je ein zweiter Eintrag (Link) in «Fragen & Hilfe» bzw. «Bauen & Teilen» (eigene id, Adresse mit «?von=…», nicht in «✎ Reihenfolge»).
- Funktionen: `unterwegs_merge`, `unterwegs_set`, `_ra_639zzzzzzzzzzzzzu`, `_639zzzzzzzzzzzzzu_routes`, `_mo_second`, `_pf_mo`, `_help_mo`, `mo_selftest`
- Routen: `/api/more/order (POST)`
- trägt ein: `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzu`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzu_routes`, `PAGE_FILTERS` ← `_pf_mo`
- nutzt: 639zzzb_klar (more_grouped, more_item_key, unterwegs_order); 639zzp_qr_karten (qrk_admin_ok)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/unterwegs_reihenfolge_test.py` · Selbsttest `mo_selftest`

### `639zzzzzzzzzzzzzv_stil_apple.py` · 845 Zeilen
wählbarer Stil «Klassisch / Liste / Kacheln» für die Webseite (Besitzer 21.12.2026; «Kacheln» und der
- Einstieg (Kopf): _pf_stil() (PAGE_FILTERS), ST_CSS / KA_CSS / KA_IC_JS / ST_HEAD_JS / ST_JS, st_tx(); Zeile «Stil» unter Einstellungen › Darstellung (MS_PAGES «settings», Karte #st-card nach #fx-card); Wert «mw-stil» (classic | apple = «Liste» | kacheln) in web_ui (wie «mw-icons» / «mw-theme»: für alle Geräte)
- Entscheide (Kopf): Stil wählbar Klassisch / Apple, ab Werk Klassisch, nur Web zuerst (Besitzer 21.12.2026, Codewort 01:56); neuer Stil «Kacheln», «Apple» heisst sichtbar «Liste», «Klassisch» bleibt vorerst ab Werk (Besitzer 25.12.2026, Codewort 00:24) – siehe unten wörtlich
- Funktionen: `st_tx`, `_pf_stil`, `st_help`, `st_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_stil`
- Themen (CI): hardware, programm, web
- Tests: `werkzeuge/sim_stil_test.gd`, `werkzeuge/stil_apple_test.py`, `werkzeuge/stil_kacheln_test.py` · Selbsttest `st_selftest`

### `639zzzzzzzzzzzzzva_web_unterseiten_bausteine.py` · 202 Zeilen
gemeinsame Bausteine der Unterseiten im neuen Aufbau (Besitzer 23.12.2026): Block, Zeile, Kachel,
- Einstieg (Kopf): UI_PAGES (Namen der Vorlagen eintragen, dann kommt alles über _pf_ui() (PAGE_FILTERS) dazu), ui_look() für Seiten ohne render_page, UI_CSS (Klassen «u-…» unter <main class="ui">), UI_JS (window.UI: row, tile, pic, seg, sw, search, prog, steps, num, open)
- Entscheide (Kopf): Aufbau der 36 Unterseiten nach den gezeigten Skizzen, Klassisch bekommt denselben Aufbau in den alten Farben, keine Funktion fällt weg (Besitzer 23.12.2026 00:20, Codewort)
- Funktionen: `ui_look`, `_pf_ui`, `ui_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_ui`
- genutzt von: 4 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/ui_bausteine_test.py`, `werkzeuge/untermenues_wie_radio_test.py` · Selbsttest `ui_selftest`

### `639zzzzzzzzzzzzzvb_stil_kacheln_unterseiten.py` · 479 Zeilen
Stil «Kacheln» auf den Unterseiten (Besitzer 25.12.2026, Codewort 00:24, Paket 2): Farben, Flächen und
- Einstieg (Kopf): _pf_ku() (PAGE_FILTERS), ku_look() für Seiten ohne render_page, KU_CSS / KU_JS (window.MWKU) / KU_IC_JS (weitere Linien-Symbole)
- Entscheide (Kopf): «Alle Menüs bekommen denselben Look.» · «Nichts wird ohne meine Nachfrage entfernt.» · kein Milchglas (Besitzer 24.12.2026) · Druckseiten, Spiele selbst, Kino / TV und das Kartenbild bleiben (Auftrag Paket 2, 25.12.2026)
- Funktionen: `ku_kurz`, `ku_look`, `_pf_ku`, `ku_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_ku`
- nutzt: 639zzzzzzzzzzzzzva_web_unterseiten_bausteine (ui_look)
- genutzt von: 6 Teilen
- Themen (CI): programm, web
- Tests: `werkzeuge/stil_kacheln_test.py` · Selbsttest `ku_selftest`

### `639zzzzzzzzzzzzzvc_web_unterseiten_paket2.py` · 73 Zeilen
Unterseiten im neuen Aufbau, Paket 2 (Funk und Spiele, Kamera und Codes, Technik): meldet die Seiten
- Einstieg (Kopf): UI_PAGES (639zzzzzzzzzzzzzva)
- Entscheide (Kopf): Paket 2 der Unterseiten nach den gezeigten Skizzen (Besitzer 23.12.2026 00:20, Codewort)
- Themen (CI): programm, web

### `639zzzzzzzzzzzzzvd_karten_menue.py` · 159 Zeilen
Bedienung der Kartenseite (/karte, Schweiz und Bergtal): ein Ebenen-Knopf oben links auf der Karte (Karte als
- Einstieg (Kopf): _pf_kbm() (in PAGE_FILTERS), KBM_CSS, KBM_HTML, KBM_JS (window.KBM: open, close, paint)
- Entscheide (Kopf): EIN Ebenen-Knopf statt der Umschalter auf der Karte, «Setzen» unter der Karte (Besitzer 23.12.2026 10:21 und 10:26, Skizze freigegeben)
- Funktionen: `_pf_kbm`, `kbm_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_kbm`
- nutzt: 639zzq_offline_karten (kq_page)
- Themen (CI): karte, programm
- Tests: `werkzeuge/karte_3d_test.py`, `werkzeuge/karte_menue_test.py` · Selbsttest `kbm_selftest`

### `639zzzzzzzzzzzzzw_led_punkte.py` · 143 Zeilen
Farbauswahl der LEDs mit Farbpunkt und Blinkmuster (Besitzer 21.12.2026, Variante B) – in den
- Einstieg (Kopf): _pf_ledpunkte() (PAGE_FILTERS), LPK_JS, LPK_MUSTER, lpk_tx()
- Entscheide (Kopf): Variante B «genauso» (Besitzer 21.12.2026 14:20), nur Webseite (14:23), Codewort 14:36 – siehe unten wörtlich
- Funktionen: `lpk_tx`, `_pf_ledpunkte`, `lpk_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_ledpunkte`
- Themen (CI): hardware, programm
- Tests: `werkzeuge/led_punkte_test.py`, `werkzeuge/qr_knoepfe_test.py` · Selbsttest `lpk_selftest`

### `639zzzzzzzzzzzzzx_spielen_sim.py` · 113 Zeilen
Seite «Spielen» aufgeräumt (Besitzer 21.12.2026, Variante A) – auf /play stehen nur noch zwei
- Einstieg (Kopf): _639zzzzzzzzzzzzzx_routes() (ROUTE_HOOKS, /play/sim), PLAY_PAGE (Kachel + Ansicht), sps_selftest; Programmtext in der ZIP (SPS_PY, zd_exec)
- Entscheide (Kopf): Variante A, Link im gleichen Stil wie die Spielecke, nur Webseite (Besitzer 21.12.2026, Codewort 17:43) – unten wörtlich
- Funktionen: `sps_page`, `_639zzzzzzzzzzzzzx_routes`, `_sps_help`, `sps_selftest`
- Routen: `/play/sim`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzx_routes`
- nutzt: 639i_spielbereich (play_page)
- Themen (CI): programm, simulator
- Tests: Selbsttest `sps_selftest`

### `639zzzzzzzzzzzzzy_fenster_nachzug.py` · 720 Zeilen
das Pi-Fenster (Tk) zieht die Neuerungen der Webseite nach (Besitzer 21.12.2026, freigegeben) –
- Einstieg (Kopf): _ka_mehr_seite() / _ka_mehr_felder() (570 _build_left), ka_mehr_gruppen() (KA_MEHR), ka_symbol() (KA_TK, 639zzzd), TK_AP / TK_KA (Farben Liste / Kacheln), TK_STIL_NAMEN, _ka_ms_gruppe() (Themen als Felder, von 639zzzg _ms_fill), _ka_knoepfe() (runde ttk-Knöpfe), _ka_spalten(), _ap_theme() (THEME_HOOKS), _ap_style() (TK_STYLE_HOOKS: ttk-Stile, Schrift, <Map>-Durchgang _ap_map), _lpk_tk_enum() (TK_ENUM_HOOKS), lpk_level(), _ap_kopf_row() (KOPF_GEN_HOOKS); Teile mit Apple-Zweig: 570 (Toggle, Seg, _panel, _card, _paint_tabs, _mwbar / _rbtn, Suchfeld), 639zzzg (_ms_tk_rows, _ms_fill, _ms_paint)
- Entscheide (Kopf): Pi-Fenster zieht Leiste kompakt, LED-Punkte und Stil «Apple» nach (Besitzer 21.12.2026, Auftrag an Claude hier) – unten Stil «Kacheln» (Besitzer 25.12.2026, 00:17 / 00:20 / 00:22, Codewort): «Mir gefällt die Version F mit den Kacheln am besten … es gibt dann den alten Apple Stil … und diesen neuen Stil … ganz klar auch namentlich voneinander trennen … Apple muss nicht dabei sein.» Namen: «Kacheln», bisher «Apple» heisst sichtbar «Liste»; kein Milchglas (24.12., 23:54); «Klassisch» bleibt vorerst und ab Werk (fällt erst in Paket 5 weg). «“Mehr” am Pi auch als Kacheln bauen, gleich wie “Einstellungen”, und den zusammengedrückten Streifen beheben. Veröffentlicht wird erst, wenn du das neue Bild gesehen hast.» (Besitzer 25.12.2026, 10:01, Codewort). Texte in Feldern höchstens zwei Zeilen, ganz sichtbar (00:21). Variante A (25.12.2026, 11:17, Codewort): die Gruppen oben, darunter Wetter, Selbstprüfung, System; Reihenfolge wie im Bild, fest. Im Fenster: Einstellungs-Seite eines Themas = EIN rundes Feld (nicht je Schalter ein Feld wie im Web-Entwurf), Auswahllisten / Regler eckig.
- Funktionen: `_ap_theme`, `_ap_family`, `_ap_font`, `_ap_map`, `_ap_style`, `_ka_knoepfe`, `_ka_kontrast`, `_ka_spalten`, `_ka_ms_gruppe`, `_ka_ms_felder`, `ka_symbol`, `ka_mehr_gruppen`, `_ka_tipp`, `_ka_ziehen`, `_ka_mehr_seite`, `_ka_ins_bild`, `_ka_mehr_felder`, `_ka_wlan_zeigen`, `_fz_bereit`, `_ap_kopf_row`, `lpk_level`, `_lpk_tx`, `_lpk_tk_enum`, `tkap_selftest`
- trägt ein: `THEME_HOOKS` ← `_ap_theme`, `TK_STYLE_HOOKS` ← `_ap_style`, `KOPF_GEN_HOOKS` ← `_ap_kopf_row`, `TK_ENUM_HOOKS` ← `_lpk_tk_enum`
- nutzt: 570_fenster (Tip, _tk_rgb, apply_theme, tk_apple …); 639zzzg_mehr_stil (_ms_auf, _ms_stand, ms_tk_title); 030_zonen_anwesenheit_zeitplaene (text_choice_pairs); 040_speichern_passwort (web_ui_update)
- genutzt von: 3 Teilen
- Themen (CI): fenster, programm
- Tests: `werkzeuge/kacheln_fenster_test.py`, `werkzeuge/menue_fenster_aus_test.py` · Selbsttest `tkap_selftest`

### `639zzzzzzzzzzzzzzf_folge_mir.py` · 1671 Zeilen
«🎒 Folge mir» (Besitzer 21.12.2026, Grill-me 22:54–23:00, Codewort 23:00) – MoveEye erkennt dich (im Live-Bild antippen oder Markier-Karte zeigen), merkt sich deine Spur und lässt den Rover (Mover oder Quad) genau deiner Spur nach im eingestellten Abstand hinter dir herfahren: Transportfahrzeug für Gepäck und Ausrüstung. Anhalten + Push + Ton bei Verlust / Hindernis / zu steil / zu schwer, der Ko…
- Einstieg (Kopf): FmKern (Spur merken und ihr folgen, ohne Hardware – der Test fährt damit), fm_block() (nur Simulation mit Fahrzeug; Not-Aus / Störung / Transport), fm_start() / fm_stop() / fm_pause() / fm_resume() / fm_select() / fm_state(), _fm_frame() (ERK_FRAME_HOOKS, 415), _fm_loop() (10 × pro Sekunde: Lage, Sensoren, Befehl an mover_drive(v, w, "follow")), fm_tracks() / fm_cmd() (m/s + rad/s -> Ketten / Stick), fm_sim_state() (Zustand «follow» an den Simulator, 290), fm_qr() (QR-Karte «M», 639zzp), fm_card_flip() (Markier-Karte umdrehen = Stopp, 639zzzzm), _639zzzzzzzzzzzzzzf_routes() (ROUTE_HOOKS: /folge, /api/folge GET / POST), _ra_639zzzzzzzzzzzzzzf (ROLE_HOOKS: Recht «head»), _pf_fm() (PAGE_FILTERS), fm_tk_open() (TK_MORE_PAGES), Hooks ARM_PAUSE_HOOKS (130) / KOPF_CLAIM_HOOKS / KOPF_BLOCK_HOOKS (162) / MOVER_HAND_HOOKS (070: Hand-Fahrt pausiert)
- Entscheide (Kopf): (Besitzer 21.12.2026, Grill-me, Codewort) Erkennung: Antippen im Live-Bild + Markier-Karte · Abstand einstellbar 2–6 m, ab Werk 3 m · Verloren / Hindernis: Anhalten + Push, Kopf sucht dich, Tempo begrenzt, Ton bei Halt · Fahrzeug: Mover und Quad wählbar · Last über 40 kg (heutiger Motortreiber zu schwach; im Simulator gerechnet) · Start / Stopp: Knopf im Handy, QR- oder Markier-Karte · genau deiner Spur nach · du stehst: im Abstand warten · Hindernisse: Kamera vorne, Abstandssensoren, Neigung und Kippen · andere Leute: wählbar, ab Werk langsam weiterfahren · Software + Simulator, Hardware später · Nacht: IR-Licht und Wärmebild · Akku: Warnung aufs Handy · Wachen: nein, nur folgen · Kurve: deiner Spur weiter folgen, höchstens ca. 20 m, sonst Halt + Push · zu weit: einstellbar, ab Werk 15 m Prüfung 22.12.2026 (im Zweifel hält er, das Fahrzeug trägt über 40 kg): R1 Start nur in der Simulation mit gemeldetem Mover (kein Schalter daran vorbei) · R2 Not-Aus / Störung / Transportmodus beenden ganz, nach «Freigeben» nur ein neuer Start · G1 kein Bild / Fehler im Bild-Haken = Halt · G2 kaputte oder fehlende Sensorwerte = Halt · G3 verloren: nie näher als der Abstand an den letzten Ort · G4 nach «verloren» niemand still übernommen (3 m + Kleidung, nachts nie) · G5 Schutz danach mit Countdown · G7 Hand-Fahrt pausiert bis «Weiter» · G8 Quad gesperrt, bis angebunden · G9 eine Sperre im Kern · Tempo: der Simulator nimmt fm_vmax, solange «Folge mir» fährt
- Funktionen: `_fm_ang`, `fm_tracks`, `fm_cmd`, `fm_active`, `fm_vehicle`, `fm_block`, `fm_vehicle_ok`, `_fm_pose`, `_fm_pan_deg`, `_fm_box_obs`, `_fm_sig`, `_fm_sig_ok`, `_fm_pick`, `_fm_frame`, `_fm_frame_do`, `_fm_choose`, `_fm_cam_obst`, `_fm_card_obs`, `_fm_tilt`, `_fm_night`, `_fm_aim`, `_fm_search`, `_fm_card_pick`, `fm_card_flip`, `fm_qr`, `_fm_beep`, `_fm_push`, `fm_start`, `fm_stop`, `_fm_end`, `fm_pause`, `fm_resume`, `fm_select`, `_fm_event`, `_fm_loop`, `fm_sim_state`, `_fm_ev_txt`, `fm_state`, `_tcp_639zzzzzzzzzzzzzzf`, `_fm_can`, `_639zzzzzzzzzzzzzzf_routes`, `_ra_639zzzzzzzzzzzzzzf`, `_pf_fm`, `fm_tk_open`, `_help_fm`, `fm_drive_world`, `_fm_seg_dist`, `fm_selftest`
- Klassen: `FmKern` (13 Methoden)
- Routen: `/folge`, `/api/folge (POST)`
- Einstellungen: `fm_dist`, `fm_warn`, `fm_vmax`, `fm_others`, `fm_vehicle`, `fm_night`, `fm_card`
- trägt ein: `MOVER_HAND_HOOKS` ← `lambda who: fm_pause(who)`, `ARM_PAUSE_HOOKS` ← `fm_active`, `KOPF_CLAIM_HOOKS` ← `lambda: 'follow' if FM['on'] else ''`, `KOPF_BLOCK_HOOKS` ← `fm_active`, `ERK_FRAME_HOOKS` ← `_fm_frame`, `TEXT_CHOICE_HOOKS` ← `_tcp_639zzzzzzzzzzzzzzf`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzzf_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzzf`, `PAGE_FILTERS` ← `_pf_fm`
- nutzt: 070_hardware_servos_licht (_mover_num, is_dark, light_set, mover_drive …); 072_servo_planer (servo_blocked, servo_pos); 162_kopf_auto (kopf_may, kopf_pic_to_pan); 290_simulator_verbindung (cam_fov, servo_half); 020_einstellungen (manual_active); 130_scharf_profile_modi (arm_tick); 250_klatschen_bluetooth_ton (sound_play); 415_entfernung_gehtest (person_dist_m) · +2 Teile
- genutzt von: 3 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/folge_mir_sim_test.py`, `werkzeuge/folge_mir_test.gd`, `werkzeuge/folge_mir_test.py` · Selbsttest `fm_selftest`

### `639zzzzzzzzzzzzzzp_protokoll_sprache.py` · 12739 Zeilen
Protokoll in der gewählten Sprache (Besitzer 22.12.2026) – die Protokoll-Seite, das Protokoll im Pi-Fenster und die Zeile mit dem letzten Push-Grund zeigen ihre Einträge auf Deutsch / Französisch / Italienisch / Rätoromanisch (Rumantsch Grischun, ohne Prüfung) / Englisch; gespeichert, exportiert und ausgewertet wird weiter das englische Original.
- Einstieg (Kopf): prt_text(text, lang) (in LOG_TEXT_HOOKS, 390: log_text_show), PRT_TAB (Muster -> de / fr / it / rm), PRT_PY (Programmtext, nur mit Zusatz-ZIP)
- Entscheide (Kopf): Besitzer 22.12.2026 19:55 (Fragebogen, bestätigt 19:57): «Protokoll auf Deutsch» – «Einträge in deiner Sprache anzeigen, gespeichert bleibt das Original.»
- Funktionen: `_help_prt`, `prt_table`, `prt_index`, `_prt_fill`, `_prt_cut`, `_prt_part`, `_prt_value`, `_prt_last`, `_prt_thing`, `prt_text`, `prt_selftest`
- Klassen: `PrtSet` (5 Methoden)
- trägt ein: `LOG_TEXT_HOOKS` ← `prt_text`
- nutzt: 390_protokoll_bedienermodus (log_text_show); 639zz_objekte_profile (obj_zone_phrase)
- Themen (CI): blinki, programm, web
- Tests: `werkzeuge/protokoll_sprache_test.py` · Selbsttest `prt_selftest`

### `639zzzzzzzzzzzzzzs_seitenstreifen.py` · 564 Zeilen
«Seitenstreifen im Vollbild» (Besitzer 23.12.2026) – die schwarzen Streifen links / rechts (hoch und iPad: oben / unten) neben dem Live-Bild nehmen eigene Tasten und Anzeigen auf: Uhr, Akku, Radio ab Werk, dazu «＋»; lange drücken = ordnen / ✕.
- Einstieg (Kopf): SS_JS (window.mwStreifen: items, slots, edit …), SS_CSS, _pf_ss() (PAGE_FILTERS, Reiter «live»), _ss_routes() (ROUTE_HOOKS: GET /api/voll/wetter), ss_weather(); Programmtext in der ZIP (SS_PY, zd_exec)
- Entscheide (Kopf): (Besitzer 23.12.2026, Codewort 15:38, wörtlich in docs/seitenstreifen/AUFTRAG.md) Am Anfang Radio, Akku, Uhrzeit und «＋», alles löschbar; «Immer, nach 3 s blasser»; alles gelöscht: «＋ erscheint beim Tippen» (4 s); «Lange drücken, dann ziehen oder ✕»; Radio «Kleines Fenster öffnen»; «Pro Gerät»; dazu Temperatur und Wetter, Schutz-Zustand, letzter Alarm, Pi-Wärme und CPU; Anzeige antippen «Kleines Fenster mit Einzelheiten»; kein Streifen «Durchsichtig am Bildrand»; «Nachfrage vor dem Schalten» (Schutz ausschalten, Sirene, Relais)
- Funktionen: `ss_weather`, `_ss_routes`, `_help_ss`, `_pf_ss`, `ss_selftest`
- Routen: `/api/voll/wetter`
- trägt ein: `ROUTE_HOOKS` ← `_ss_routes`, `PAGE_FILTERS` ← `_pf_ss`
- nutzt: 060_sicherung_schutz_klima (weather_day, wmo_text); 285_simwerte (sim_weather_day, simval_live); 525_web_mehr_seite (main_tab_page)
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/seitenstreifen_test.py` · Selbsttest `ss_selftest`

### `639zzzzzzzzzzzzzzw_warum_kein_alarm.py` · 678 Zeilen
«Warum kein Alarm?» (Besitzer 22.12.2026) – Seite unter Schutz › Bei Alarm: oben «Jetzt» (käme jetzt eine Nachricht? alle Hindernisse mit Sprung zur Einstellung), darunter «Zuletzt» (die letzten erkannten Personen / Wärme- und Geräusch-Anlässe mit «Nachricht gesendet» oder dem Grund).
- Einstieg (Kopf): _wr_note() (ALARM_NOTE_HOOKS, 410), wr_now(), wr_last(), wr_state(), _639zzzzzzzzzzzzzzw_routes() (ROUTE_HOOKS: /protect/warum, /api/warum), _ra_639zzzzzzzzzzzzzzw() (ROLE_HOOKS: wie das Protokoll), _pf_wr() (PAGE_FILTERS), warum_tk_open() (Knopf im Pi-Fenster, 570)
- Entscheide (Kopf): «Warum kein Alarm?»: eine Seite unter Schutz zeigt auf Deutsch den Grund, wenn trotz Person keine Nachricht kam (Besitzer 22.12.2026)
- Funktionen: `_wr_go`, `_wr_hm`, `wr_unarmed`, `wr_push`, `wr_gate`, `_wr_put`, `_wr_note`, `wr_result`, `wr_now`, `wr_last`, `_wr_row`, `wr_state`, `_639zzzzzzzzzzzzzzw_routes`, `_ra_639zzzzzzzzzzzzzzw`, `_pf_wr`, `warum_tk_open`, `_help_wr`, `warum_selftest`
- Routen: `/protect/warum`, `/api/warum`
- trägt ein: `ALARM_NOTE_HOOKS` ← `_wr_note`, `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzzw_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzzw`, `PAGE_FILTERS` ← `_pf_wr`
- nutzt: 065_nachrichten (_msglog_load); 130_scharf_profile_modi (arm_paused); 141_makeover_uebungen (sandbox_active); 285_simwerte (sim_net_down); 360_daten_simulator_python (sms_numbers); 390_protokoll_bedienermodus (toolmode_on); 579a_push_logik (push_allowed); 639zw_weit_wache (fus_night) · +6 Teile
- genutzt von: 2 Teilen
- Themen (CI): programm, push
- Tests: `werkzeuge/warum_test.py` · Selbsttest `warum_selftest`

### `639zzzzzzzzzzzzzzx_letzte_nacht.py` · 535 Zeilen
«Letzte Nacht» (Besitzer 25.12.2026) – die Startansicht des Reiters «Verlauf»: was in der Nacht war, in einem Satz, mit Bild, Zeitband und den Wegen zu allem anderen. Hier: Daten, Merker, Adressen und Rechte; die Webseite steht in …xa, das Pi-Fenster in …xb.
- Einstieg (Kopf): ln_build() (alles für Seite und Fenster; Programmtext LN_BUILD_PY in der Zusatz-ZIP), ln_satz() (der Satz), ln_mark() (Merker), ln_report_satz() (derselbe Satz für den Nachtbericht 090 / 066, Besitzer 26.12.2026 «Angleichen»), _ln_routes() (ROUTE_HOOKS: /lastnight, /api/lastnight)
- Entscheide (Kopf): «Tippst du auf «Verlauf», kommt zuerst «Letzte Nacht» statt der Aufnahmen. Die Aufnahmen und alles andere bleiben, einen Tipp weiter.» Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort)
- Funktionen: `_ln_file`, `_ln_segs`, `_ln_save`, `ln_sees`, `ln_prev_run`, `ln_mark`, `ln_start`, `_ln_join`, `_ln_clip`, `_ln_sum`, `_ln_log`, `_ln_back`, `ln_from_log`, `ln_spans`, `_ln_minus`, `ln_alarms`, `ln_visits`, `_ln_hm`, `ln_dur`, `ln_one`, `ln_name`, `ln_seen`, `_ln_ranges`, `_ln_big`, `ln_satz`, `ln_facts`, `ln_report_satz`, `_ln_routes`, `ln_report`, `ln_build`
- Routen: `/lastnight`, `/api/lastnight`
- trägt ein: `ROUTE_HOOKS` ← `_ln_routes`
- nutzt: 090_system_fern_sichtungen (diary_dir, report_window, sight_load); 425_zeitleiste (_tl_days, _tl_recordings, _tl_series); 065_nachrichten (msglog_img, msglog_list); 180_ki_tierarten_helfer_tunnel (alarm_tracks_list); 190_relais_wetter_tracker (tr_trigger); 390_protokoll_bedienermodus (log_dir); 430_pdf_bericht (rec_path); 639zzzzzzzzzzzzzzxa_letzte_nacht_seite (ln_page_html)
- genutzt von: 4 Teilen
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/hotspot_bevorzugen_test.py`, `werkzeuge/letzte_nacht_test.py`, `werkzeuge/nachtstart_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/verbindung_test.py` · Selbsttest `cn_selftest` (639zzzzzzzzzzzzzzx_verbindung), `letzte_nacht_selftest` (639zzzzzzzzzzzzzzxb), `nachtstart_selftest` (639zzzzzzzzzzzzzzx_nachtstart)

### `639zzzzzzzzzzzzzzx_nachtstart.py` · 607 Zeilen
«Heute Nacht bewachen» zeigt auch Feuer und Nachtwetter (Besitzer 25.12.2026) – nach dem Antippen ein Fenster: Schutz mit Countdown, «Vor dem Schlafen» (ist das Feuer aus? wie wird die Nacht?), was noch fehlt, was eingeschaltet wurde.
- Einstieg (Kopf): ns_reply() (Route /api/night, 550), ns_tk_open() (App._night, 570), ns_state(), ns_fire(), ns_weather(), ns_again(), _639zzzzzzzzzzzzzzx_routes() (ROUTE_HOOKS: /api/nachtstart), _ra_639zzzzzzzzzzzzzzx() (ROLE_HOOKS), _pf_ns() (PAGE_FILTERS), window.mwNachtstart (Seite)
- Entscheide (Kopf): Nachtstart mit Feuer und Wetter, Skizze Variante A (Besitzer 25.12.2026, 11:13 und 11:50, Codewort)
- Funktionen: `_ns_hm`, `ns_block`, `_ns_worker`, `ns_begin`, `ns_again`, `_ns_last`, `ns_fire`, `ns_wx_eval`, `_ns_wx_page`, `_ns_wx_days`, `ns_wx_on`, `ns_weather`, `ns_hero`, `ns_state`, `ns_miss`, `ns_reply`, `_639zzzzzzzzzzzzzzx_routes`, `_ra_639zzzzzzzzzzzzzzx`, `_pf_ns`, `ns_tk_lines`, `ns_tk_open`, `_help_ns`, `nachtstart_selftest`
- Routen: `/api/nachtstart (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzzx_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzzx`, `PAGE_FILTERS` ← `_pf_ns`
- nutzt: 639zzzw_glutwaechter (glut_alarm_now, glut_at_spot, glut_check, glut_taught …); 639zzzzzzzzzzw_wetter (wx_cfg, wx_fc, wx_hours, wx_tk_open); 285_simwerte (sim_forecast, sim_net_down, simval_live); 060_sicherung_schutz_klima (weather_day, weather_dir); 639zzzzzzzzzzzzzzw_warum_kein_alarm (_wr_row, wr_unarmed); 072_servo_planer (servo_blocked); 130_scharf_profile_modi (night_end_ts)
- genutzt von: 2 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/hotspot_bevorzugen_test.py`, `werkzeuge/letzte_nacht_test.py`, `werkzeuge/nachtstart_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/verbindung_test.py` · Selbsttest `cn_selftest` (639zzzzzzzzzzzzzzx_verbindung), `letzte_nacht_selftest` (639zzzzzzzzzzzzzzxb), `nachtstart_selftest`

### `639zzzzzzzzzzzzzzx_verbindung.py` · 1133 Zeilen
Seite «Verbindung» (Besitzer 25.12.2026): zuoberst der aktuelle Weg ins Netz, darunter WLAN, Handy-Hotspot und
- Einstieg (Kopf): cn_view() (Zustand für Seite und Fenster), cn_ask() (Text der Rückfragen), _cn_routes() (ROUTE_HOOKS: /settings/verbindung, /api/verbindung), _ra_cn() (ROLE_HOOKS: wie /api/wifi), CN_PAGE (UI_PAGES), cn_tk_top() / cn_tk_ask() (Pi-Fenster, 570 / 639zzzzy)
- Entscheide (Kopf): Eine Seite für WLAN, eigenes WLAN, Handy-Hotspot und WLAN-Wächter, zuoberst der aktuelle Weg ins Netz; keine Funktion und kein Menüpunkt geht verloren (Besitzer 25.12.2026, 11:13, Codewort); Skizze B: drei Wege als Karten, vor jedem Wechsel eine Rückfrage, alte Menüpunkte bleiben und führen hierher, beim eigenen WLAN steht, wie man wieder hineinkommt (Besitzer 25.12.2026, 11:22)
- Funktionen: `_cn_routes`, `_ra_cn`, `_cn_keys`, `_pf_cn`, `cn_tk_ask`, `cn_tk_own`, `cn_tk_top`, `_help_cn`, `cn_selftest`, `cn_addr`, `cn_own_addr`, `cn_way`, `_cn_signal`, `cn_view`, `cn_ask`, `cn_resume`, `cn_tk_phone`, `cn_tk_fill`
- Routen: `/settings/verbindung`, `/api/verbindung (POST)`
- trägt ein: `ROUTE_HOOKS` ← `_cn_routes`, `ROLE_HOOKS` ← `_ra_cn`, `PAGE_FILTERS` ← `_pf_cn`
- nutzt: 110_netz_wlan (page_address, wifi_connect); 120_eigenes_wlan_uhr_ort (hotspot_password, hotspot_switch_later); 160_netzautomatik_patrouille (netauto_pause); 639zzzzy_hotspot_bevorzugen (hspref_state)
- genutzt von: 2 Teilen
- Themen (CI): alle (keine sichere Zuordnung)
- Tests: `werkzeuge/hotspot_bevorzugen_test.py`, `werkzeuge/letzte_nacht_test.py`, `werkzeuge/nachtstart_test.py`, `werkzeuge/schliessen_alle_test.py`, `werkzeuge/verbindung_test.py` · Selbsttest `cn_selftest`, `letzte_nacht_selftest` (639zzzzzzzzzzzzzzxb), `nachtstart_selftest` (639zzzzzzzzzzzzzzx_nachtstart)

### `639zzzzzzzzzzzzzzxa_letzte_nacht_seite.py` · 350 Zeilen
«Letzte Nacht» (Besitzer 25.12.2026): Texte in fünf Sprachen, Webseite /lastnight und Anleitung. Daten: …x, Pi-Fenster: …xb.
- Einstieg (Kopf): LN_PAGE, ln_page_html(), LN_ART (Tier mit Artikel), LN_LAB (feste Wörter der Seite und des Fensters)
- Entscheide (Kopf): Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort)
- Funktionen: `ln_lab`, `ln_page_html`, `_help_ln`
- genutzt von: 2 Teilen
- Themen (CI): erkennung, programm, web

### `639zzzzzzzzzzzzzzxb_letzte_nacht_fenster.py` · 323 Zeilen
«Letzte Nacht» im Pi-Fenster (Besitzer 25.12.2026): erste Ansicht des Reiters «Verlauf», gleicher Aufbau und gleiche Sätze wie die Webseite (…xa), dazu der Selbsttest.
- Einstieg (Kopf): ln_tk_seite() (570 _build_left, Reiter «Verlauf»), ln_tk_wahl() (hin und her zum Protokoll, 572), LN_TK (Symbole); Programmtext in der ZIP (LN_TK_PY, zd_exec)
- Entscheide (Kopf): Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort); Web und Fenster gleich
- Funktionen: `ln_tk_wahl`, `ln_tk_seite`, `letzte_nacht_selftest`, `_ln_tk_farben`, `_ln_tk_bild`, `_ln_tk_tipp`, `_ln_tk_ziehen`, `_ln_tk_malen`, `_ln_tk_knopf`, `_ln_tk_band`, `_ln_tk_bericht`
- nutzt: 570_fenster (Tip, _tk_rgb, tk_apple, tk_kacheln …); 639zzzzzzzzzzzzzzx_letzte_nacht (ln_build, ln_satz); 576_fenster_zeitleiste (tk_timeline_win); 639zzzzzzzzzzzzzy_fenster_nachzug (ka_symbol); 639zzzzzzzzzzzzzzxa_letzte_nacht_seite (ln_lab)
- genutzt von: 2 Teilen
- Themen (CI): erkennung, fenster, programm
- Tests: `werkzeuge/letzte_nacht_fenster_test.py` · Selbsttest `letzte_nacht_selftest`

### `639zzzzzzzzzzzzzzy_akku_reicht.py` · 607 Zeilen
«Akku reicht bis …» (Besitzer 25.12.2026) – Fenster hinter der Akku-Anzeige und der Karte «Akku»: bis wann der Akku reicht, die Nacht als Band, was Strom spart, was am meisten braucht.
- Einstieg (Kopf): ar_state(), ar_top(), ar_band(), ar_saves(), ar_tk_open() (570: Plakette und Abschnitt «Akku»), _639zzzzzzzzzzzzzzy_routes() (ROUTE_HOOKS: /api/akkureicht), _ra_639zzzzzzzzzzzzzzy() (ROLE_HOOKS), _pf_ar() (PAGE_FILTERS), window.mwAkku (Seite); die Rechnung selbst: 100 batt_left_h(), batt_until(), batt_floor()
- Entscheide (Kopf): «Akku reicht bis …», Skizze B samt Sonderfällen (Besitzer 25.12.2026, 12:28, Codewort)
- Funktionen: `ar_day`, `ar_part`, `ar_num`, `ar_hrs`, `ar_panel`, `ar_kind`, `ar_sun`, `ar_top`, `ar_band`, `ar_saves`, `ar_uses`, `ar_state`, `_639zzzzzzzzzzzzzzy_routes`, `_ra_639zzzzzzzzzzzzzzy`, `_pf_ar`, `ar_tk_open`, `_help_ar`, `akku_reicht_selftest`
- Routen: `/api/akkureicht`
- trägt ein: `ROUTE_HOOKS` ← `_639zzzzzzzzzzzzzzy_routes`, `ROLE_HOOKS` ← `_ra_639zzzzzzzzzzzzzzy`, `PAGE_FILTERS` ← `_pf_ar`
- nutzt: 100_akku (batt_floor, batt_left_h, batt_measured, batt_until); 280_sms_sensoren_sturm_gps_solar (next_sunrise, night_forecast, night_hold); 570_fenster (Tip, Toggle); 041_benutzer_zugang (user_req_perms); 070_hardware_servos_licht (light_pct); 285_simwerte (sim_now); 300_werkzeuge_simulator3d (power_calc); 540_web_anleitung_aufnahmen (set_cfg) · +2 Teile
- genutzt von: 1 Teilen
- Themen (CI): hardware, programm
- Tests: `werkzeuge/akku_reicht_test.py` · Selbsttest `akku_reicht_selftest`

### `639zzzzzzzzzzzzzzyb_menue_seiten.py` · 314 Zeilen
«Menüs als Seiten» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil A, nur Webseite) – in Einstellungen, Schutz, Verlauf und Mehr ist jede Ebene eine Seite an derselben Stelle: oben «‹ Zurück» und ein grosser Titel, die Reiter bleiben sichtbar; zuerst das Wichtige, der Rest unter «Mehr …»; lange Erklärungen hinter dem ⓘ.
- Einstieg (Kopf): _pf_sg() (PAGE_FILTERS), SG_JS (window.MWSG: auf / zeile / thema / heim / malen / ist), SG_WICHTIG (was zuerst sichtbar ist), SG_KURZ (kurze Namen); gerufen von 639zzzg (paint, open, shut, openId), 639wl, 639wm, 639wa (data-wkseite), 639o, 530 healthOpen; die Seite eines Themas ist die Hülle 639zzzzx (.fx-seite)
- Entscheide (Kopf): Plan moveeye-9 (Besitzer): jede Ebene eine Seite an derselben Stelle wie im Simulator (Nr. sim-63, seiten.gd / seiten_inhalt.gd); keine Fenster mehr für Menüs; kurze Namen, lange Erklärungen hinter ⓘ; nichts fällt weg (Suche, Favoriten, direkte Links, drei Stile); das Pi-Fenster bleibt vorerst, wie es ist
- Funktionen: `_pf_sg`, `sg_tx`, `sg_inject`, `_help_sg`, `sg_selftest`
- trägt ein: `PAGE_FILTERS` ← `_pf_sg`
- Themen (CI): programm, web
- Tests: `werkzeuge/karten_mehr_test.py`, `werkzeuge/menue_seiten_test.py` · Selbsttest `sg_selftest`

### `639zzzzzzzzzzzzzzyc_live_spalte.py` · 226 Zeilen
«Livebild als Spalte» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil B, nur Webseite) – neben Favoriten, Schutz, Verlauf, Einstellungen und Mehr läuft ein kleines Livebild mit: links, mit ⇄ rechts, mit ✕ weg (Knopf «Livebild» unten holt es zurück), pro Gerät gemerkt; Tippen öffnet «Live»; roter Rahmen bei einer Person; schmales Fenster = kleines Bild in der Ecke, Handy = keines.
- Einstieg (Kopf): _pf_ls() (PAGE_FILTERS), ls_da() (auf welcher Seite, für wen), LS_JS (window.MWLS: stand, setz, pruef), LS_CSS, ls_bild() / _ls_routes() (ROUTE_HOOKS: GET /cam_snap/spalte)
- Entscheide (Kopf): Plan moveeye-9, Teil B (Besitzer 30.12.2026): «Links, mit ⇄ nach rechts, mit ✕ weg. Jedes Gerät merkt es sich. Tippen öffnet Live.» Dabei: Favoriten, Schutz, Verlauf, Einstellungen, Mehr; ohne: Live, Simulator, Zonen, Platz einrichten, Kameras, Spielecke; Gäste nur mit dem Recht «live»; klein, 2 Bilder pro Sekunde, nur solange sichtbar; das Pi-Fenster bleibt, wie es ist
- Funktionen: `ls_da`, `_pf_ls`, `ls_bild`, `_ls_routes`, `ls_inject`, `_help_ls`, `ls_selftest`
- Routen: `/cam_snap/spalte`
- trägt ein: `PAGE_FILTERS` ← `_pf_ls`, `ROUTE_HOOKS` ← `_ls_routes`
- nutzt: 041_benutzer_zugang (user_req_perms); 639zzi_kamerawahl (kw_small)
- Themen (CI): erkennung, programm
- Tests: `werkzeuge/live_spalte_test.py` · Selbsttest `ls_selftest`

### `640_start.py` · 190 Zeilen
Start: Befehlszeile, Selbsttest, Programmstart.
- Einstieg (Kopf): Block «if __name__ == "__main__"»: Befehlszeile (argparse: --headless, --self-test, --make-manifest …), Selbsttest, Programmstart
- startet beim Laden: Thread `clock_guard_loop`, Thread `outbox_loop`, Thread `guard_watch_loop`, Thread `testopt_nightly_loop`, Thread `tunnel_start`, Thread `rtsp_watch`, Thread `watchdog_loop`, Timer `demo_start_arm`, Thread `WATCH.run`
- nutzt: 140_autostart (autostart_check_boot, autostart_follow_version, autostart_refresh, boot_hotspot …); 390_protokoll_bedienermodus (_base_args, make_manifest, run_guard_start, run_paused …); 420_webzugang_aufnahmen (LoopRecorder, install_service, rtsp_watch, service_text …); 010_grundlagen (_on_sigterm, prepare_settings_file, set_data_dir); 110_netz_wlan (allow_wifi, local_ip, page_address); 040_speichern_passwort (load_settings, web_pw_active); 130_scharf_profile_modi (arm_tick, demo_start_arm); 180_ki_tierarten_helfer_tunnel (helper_server_start, tunnel_start) · +12 Teile
- Themen (CI): alle (Kern)
- Tests: `werkzeuge/host_demo_test.py`, `werkzeuge/markier_karte_test.py`

<!-- ab hier: Kurzübersicht (bauen.py --pruefen warnt nur) -->

## games/ – Spiele (eigene Ordner, nicht in quelle/)

- `games/LIZENZEN.txt`
- `games/MoveEye_Spiele_GS1_27.zip`
- `games/MoveEye_Spiele_GS1_28.zip`
- `games/MoveEye_Spiele_GS1_29.zip`
- `games/MoveEye_Spiele_GS1_30.zip`
- `games/MoveEye_Spiele_GS1_31.zip`
- `games/MoveEye_Spiele_Web.zip`
- `games/MoveEye_Spiele_Web_GS1_28.zip`
- `games/MoveEye_Spiele_Web_GS1_29.zip`
- `games/MoveEye_Spiele_Web_GS1_30.zip`
- `games/MoveEye_Spiele_Web_GS1_31.zip`
- `games/gipfeltreffen/` (3 Einträge)
- `games/kacheltexte.json`
- `games/schach/` (11 Einträge)
- `games/spurlos/` (4 Einträge)
- `games/verschollen/` (6 Einträge)
- `games/wasnun/` (5 Einträge)
- `games/web/` (2 Einträge)

## werkzeuge/ – Bauen, Prüfen, Tests (Tests stehen in `werkzeuge/ci_tests.txt`)

- `ablage_test.py` – Ablage-Test: das Repository wächst pro MoveEye-Version nicht mehr um die ganze Zusatzdatei (Review Nov. 2026).
- `akku_nacht_test.py` – Test «Akku bis Sonnenaufgang?» (Teil 280 night_warn_reason, Teil 100 BATT_N) - die Abend-Meldung nach einem Neustart
- `akku_reicht_test.py` – Test «Akku reicht bis …» (MoveEye Teil 639zzzzzzzzzzzzzzy und die Rechnung in Teil 100; Besitzer 25.12.2026, 12:28, Skizze B samt Sonderfällen).
- `aktuell_pruefen.py` – Liegen die Funktionsliste oder der Zeitstrahl zurück? Nur ein Hinweis vor der Veröffentlichung, hält nichts auf.
- `almanach_test.py` – Test «Überlebens-Almanach» (Teile 630, 639zzt, 639zzu) – ohne Kamera, ohne Lampe, ohne Sensor:
- `almanach_vorlesen_test.py` – Test «🔊 im Almanach mit der Piper-Stimme» (Teil 639zzzzv_vorlesen_almanach) – ohne echte Stimme (Piper wird durch einen
- `anim_test.gd` – Test «Animationen verbessern» (31.10.2026, anim_mensch.gd / anim_tier.gd / anim_spuren.gd / anim_kamera.gd), ohne Bild:
- `animation_test.py` – Test «Animationen und CPU-Chip» (Teil 639zzze).
- `ansichten_test.py` – Test «Drei Kamera-Ansichten» (Teil 639zv) im Browser.
- `anzeige_logo_test.py` – Test «Anzeige»: 3× schnell auf das MoveEye-Logo tippen (Teil 639sb, Besitzer 23.12.2026 23:26, Codewort).
- `apple_home_test.py` – Test «🏠 Apple Home» (Teil 639zzzo) – ohne echte Installation, ohne echtes sudo, ohne echtes systemd:
- `aufnahme_8gb_test.py` – Test «Aufnahmeordner 8 GB» (4.18.1, Teil 639zzzzs, Wunsch des Besitzers, Karte 32 GB):
- `aufnahme_codec_test.py` – Test: Aufnahme mit Ersatz-Encoder (MoveEye 4.14.1, Teil 420 open_writer) – nie ohne Aufnahme, wenn ein Encoder fehlt.
- `ausgelassen.py` – Ausgelassene Teile laut melden (Besitzer 24.12.2026, 22:35): ein Test, der einen Teil überspringt, weil hier etwas fehlt (tkinter,
- `auto_bilder.gd` – Bilder der Fahrzeuge (Nr. haeuser-3, Punkt 4) im kleinen Studio (Himmel, Sonne, Wiese), ohne den Simulator zu starten:
- `auto_einbau_test.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): prüft auto_einbau.gd, auto_fahrend.gd und auto_lager.gd im echten Simulator, ohne Bild:
- `auto_test.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): prüft die Netze von auto_pkw.gd, auto_gross.gd, auto_traktor.gd, auto_toeff.gd und auto_mofa.gd, ohne Bild und ohne Simulat…
- `auto_welt_bilder.gd` – Neue Fahrzeuge in den Welten (Nr. haeuser-3, Punkt 4): Bilder _alt / _neu und Bildzeit, unter Xvfb aus simulator3d/:
- `b3d_test.gd` – Test des Draco-Entpackers (scripts/draco.gd) und des glb-Lesers der 3D-Gebäude (scripts/b3d.gd), ohne Internet:
- `baeume_bilder.gd` – Vorher/Nachher-Bilder der Bäume (Grafik «Bäume nah / fern», 21.12.2026) – wie flora_bilder.gd, dazu pro Ansicht
- `baeume_gfx_test.gd` – Test Grafik «Bäume nah / fern» (21.12.2026, scripts/baeume.gd, flora.gd, bib_berg.gd): ohne Bild (headless) geprüft:
- `bau_bilder.gd` – Bilder der Baustelle (Nr. haeuser-3, Punkt 6) im kleinen Studio, ohne den Simulator zu starten:
- `bau_einbau_test.gd` – Baustelle (Nr. haeuser-3, Punkt 6): prüft bau_einbau.gd im echten Simulator, ohne Bild:
- `bau_pruefen.py` – Bau-Infos prüfen (real-bauen, Regel des Besitzers 01.11.2026): passen die Infos zum Selberbauen (hardware/gehaeuse/bau.json →
- `bau_test.gd` – Baustelle (Nr. haeuser-3, Punkt 6): prüft die Netze von bau_*.gd, ohne Bild und ohne Simulator:
- `bau_welt_bilder.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Bilder in der echten Welt, alt und neu, am Tag, am Abend, nachts und mit Schnee:
- `bauen.py` – Setzt Motion Watch aus den Teilen in quelle/ zu der einen Datei webcam_bewegung_X_Y_Z.py zusammen.
- `bauen_test.gd` – Test «Bauen» im Simulator (ohne Bild, real-bauen 01.11.2026): die Daten aus werkstatt_daten.gd (erzeugt aus
- `baum_fototexturen.py` – Foto-Zweigbilder für die Bäume des MoveEye Sim (Grafik «Bäume nah», 21.12.2026).
- `baum_impostor.gd` – 3D-Bilder (Impostor) der Bäume für den MoveEye Sim (Grafik «Bäume fern», 21.12.2026): baut je Art einen Baum mit genau dem
- `baum_impostor.py` – 3D-Bilder der Bäume packen (Grafik «Bäume fern», 21.12.2026): aus den Rohbildern von werkzeuge/baum_impostor.gd
- `baum_rinde.py` – Foto-Rinde für die Bäume des MoveEye Sim (Grafik «Bäume nah», 22.12.2026).
- `baum_studio.gd` – Baum-Studio (Grafik «Bäume nah / fern», 22.12.2026): ein paar Bäume auf einer leeren Fläche mit Sonne und Schatten – schnell
- `bausatz.py` – MoveEye-Selbstbau-Paket (Bausatz) aus den Daten im Repository erzeugen.
- `werkzeuge/bergkarte/` (Ordner)
- `bergkarte_test.gd` – Test ohne Bild: das Kartenpaket «Bergtal» (MoveEye 639zzzzzt) passt zu den Daten des Simulators.
- `bergkarte_test.py` – MoveEye: Test der Bergtal-Karte (Teil 639zzzzzt, werkzeuge/bergkarte/paket.py).
- `bergtal_morgen_test.gd` – Test (ohne Bild): der Morgen im Bergtal in einer Welt (alte Szene als Ort im Tal, worlds.gd). Dort ist `spot` der Ort
- `bergtal_murmeltier_test.gd` – Test «Das Murmeltier, das zu spät kommt» (berg.murmeltier_zu_spaet, sim-34): die Entdeckung gelingt beim Zuschauen als Figur,
- `bergtal_stil_bilder.gd` – Vergleichsbilder «Bergtal im Stil von Kapitel 7» (bergtal_stil.gd): jede Stelle im selben Lauf mit und ohne Stil (gleiche Uhrzeit,
- `bergtal_stil_hp.py` – Vergleichsbilder und Nachweis für bergtal_stil.gd auf dem HP (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt je Lauf:
- `bergtal_stil_test.gd` – Bergtal im Stil von Kapitel 7 (bergtal_stil.gd) ist NUR das Fenster des Spielers, ohne Bild geprüft:
- `besucher_bilder.gd` – Gruppenbild von Besuchern (Nr. sim-77): --aus <prefix> --arten person,child,… --samen 5 --alt (wie früher). Eigene kleine Welt.
- `besucher_schoen_test.gd` – Test «Besucher mit den neuen Figuren» (Nr. sim-77, besucher_schoen.gd): bunt gemischt, höchstens 10, Testläufe wie früher, ohne Paket wie früher.
- `betroffen.py` – Welche Tests betrifft diese Änderung? – die betroffenen ZUERST, die grosse Prüfung einmal am Schluss (Besitzer 23.12.2026,
- `bildstrom_test.py` – Test der Kamerabilder im Browser (3.55.2, Fehler «Bilder oft schwarz – noch kein Bild» am iPhone / iPad).
- `bioclip_bauen.py` – BioCLIP-Dateien für «🌿 Bestimmen» im Datentausch (MoveEye Teil 639zzd) bauen – läuft im Workflow «BioCLIP»
- `bioclip_info_bauen.py` – Artinfos für «🌿 Bestimmen» (MoveEye Teil 639zzd) bauen – läuft im Workflow «BioCLIP-Infos» (.github/workflows/bioclip_info.yml)
- `bioclip_test.py` – Test «🌿 Bestimmen» im Datentausch (MoveEye Teil 639zzd) – ohne Internet und ohne echtes Modell (für CI):
- `blatt_scanner_test.py` – Test «📄 Blatt-Scanner» (Teil 639zzzzzzzzzzzzzq) – künstliche Blätter, Ersatz-Cloud, nie das echte Internet.
- `blinki_steuern_test.py` – Test «Blinki steuert MoveEye» (Teil 639zzzzk_blinki_zzz_steuern) – ohne echten Cloud-Dienst, ohne Internet.
- `boden_bilder.gd` – Vorher/Nachher-Bilder «Boden und Streuobjekte» im Bergtal (Grafik Schritt 3 + 4), ohne Fenster unter Xvfb:
- `boden_halme.py` – Grafik Schritt 4 «Streuobjekte», Nahfeld: die Halm-Textur der Grasbüschel (simulator3d/texturen/boden_halme.png).
- `boden_streu_test.gd` – Test Grafik Schritt 3 «Boden» + Schritt 4 «Streuobjekte» im Bergtal (Besitzer 21.12.2026), ohne Bild:
- `boden_texturen.py` – Boden-Texturen (Grafik Schritt 3, 21.12.2026): CC0-Materialien von ambientCG klein machen für simulator3d/texturen/.
- `buero_status_test.py` – Test «Status fürs Büro ablegen» (MoveEye Teil 639sc, Besitzer 24.12.2026, Codewort 17:03) – ohne Browser, ohne Netz:
- `camp_knopf_test.gd` – Test «Camp»-Knopf mit gezeichnetem Zelt (Besitzer 25.12.2026: «Das Zelt wird als Linien-Symbol gezeichnet, wie bei den anderen
- `camping_bilder.gd` – Bilder und Messung der Szene «Camping-Platz» (Grafik), ohne Fenster unter Xvfb:
- `camping_schoen_test.gd` – Test Grafik «Campingplatz» (Besitzer 22.12.2026), ohne Bild:
- `camping_schoen_welten_test.gd` – Test Grafik «Campingplatz» Paket 2 (Freigabe 22.12.2026), ohne Bild: Wohnwagen, Velo, Fahne, Wäscheleine in allen Szenen und die
- `camping_welten_bilder.gd` – Vorher/Nachher-Bilder Grafik «Campingplatz» Paket 2 (Wohnwagen, Velo, Fahne, Wäsche in anderen Szenen, Nachbarn), unter Xvfb:
- `ci_auswahl.py` – CI-Auswahl: welche Teile des CI für einen Stand laufen müssen - und der Torwächter am Schluss.
- `ci_chromium.sh` – CI (Jobs «MoveEye · Web · <Gruppe>», .github/workflows/ci.yml): Chromium für Playwright und seine Systempakete - ohne dass
- `ci_godot.py` – CI: die Godot-Tests eines Pakets (Job «Simulator · <Paket>» in .github/workflows/ci.yml), wie bisher die Schleife in ci.yml.
- `ci_kurz.py` – Zweite grosse Prüfung kurz (Besitzer 23.12.2026, Fragebogen 11:33 bis 11:45: «Doppelte grosse Prüfung kürzen», Sicherheit: «Kurz mit
- `ci_lauf.py` – CI-Läufer: führt die Tests einer Gruppe aus werkzeuge/ci_tests.txt nacheinander aus (Workflow .github/workflows/ci.yml).
- `ci_spur.sh` – Spuren im CI-Job (18.12.2026, Besitzer: «volles CI schneller, ohne weniger zu prüfen»): ein Job auf GitHub hat 4 Kerne, die
- `ci_status.sh` – CI-Stand (GitHub Actions, Workflow «CI») für einen Zweig oder Commit – statt lokal zu rechnen auf das CI warten.
- `claude_chat_test.py` – Test «Chatten mit Claude» (Teil 639zzzzk_claude_chat) und «⚙️ Blinki einstellen» einklappbar – ohne echten Cloud-Dienst, ohne Internet.
- `claude_chat_wissen_test.py` – Test «Chatten mit Claude»: Knopf «↗ claude.ai» und Schalter «📚 Projektwissen» (Teil 639zzzzk_claude_zzzzzzzzz_wissen) –
- `claude_fuehrer_test.py` – Test «Claude-Führer» 🤖 (Teil 639zzzzk_claude_zzz_fuehrer) – ohne echten Cloud-Dienst, ohne Internet. Eine Ersatz-Cloud (Anthropic
- `claude_gesicht_c_test.py` – Test «Roboter-Gespräch: Anordnung C» (Teil 639zzzzk_claude_zzzzzz_roboter, Gesicht v3 aus 639zzzzk_claude_zz_gesicht) – Ersatz-Cloud
- `claude_gesicht_test.py` – Test «Claude als Gesicht» (Teil 639zzzzk_claude_zz_gesicht) – Ersatz-Cloud, nie das echte Internet, Browser Handy 390 × 844.
- `claude_guthaben_test.py` – Test Guthaben-Balken (Teil 639zzzzk_claude_zz_kosten, Besitzer 07.12.2026) – Ersatz-Cloud, nie das echte Internet.
- `claude_internet_test.py` – Test «Chatten mit Claude»: Internetzugang (Teil 639zzzzk_claude_y_internet) – ohne echten Dienst, nie das echte Internet.
- `claude_kosten_test.py` – Test Cloud-Kosten (Teil 639zzzzk_claude_zz_kosten) – mit Ersatz-Cloud, nie das echte Internet.
- `claude_lesen_test.py` – Test «Chatten mit Claude»: Werkzeuge «nur lesen» (Teil 639zzzzk_claude_zzzz_lesen) – Ersatz-Cloud, nie das echte Internet.
- `claude_md_test.py` – CLAUDE.md bleibt kurz und stimmt (Besitzer 12.12.2026): Kurzfassung oben, Einzelheiten in docs/regeln/.
- `claude_modelle_test.py` – Test «Chatten mit Claude»: Modell aus einer Liste wählen (Teil 639zzzzk_claude_zzz_modelle) – mit Ersatz-Cloud, nie das echte Internet.
- `claude_nachschlagen_test.py` – Test «Chatten mit Claude»: «MoveEye-Wissen» und Werkzeug «🔎 Wissen nachschlagen» (Teil 639zzzzk_claude_zzzzzzzzzz_nachschlagen) –
- `claude_ordner_test.py` – Test Unterordner in «🤖 Claude» (Teil 639zzzzk_claude_werkzeuge + 639zzc): Claude legt Unterordner an (backpack_mkdir), listet,
- `claude_profile_test.py` – Test «Chatten mit Claude»: Kopfzeile aufgeräumt, oberer Bereich einklappbar, Profile (Teil 639zzzzk_claude_zzzzzzz_profile) – Ersatz-Cloud.
- `claude_regeln_test.py` – Test «Chatten mit Claude»: Regeln, Erinnerungen und MoveEye-Beschreibung (Teil 639zzzzk_claude_z_regeln) – Ersatz-Cloud, nie das echte Internet.
- `claude_roboter_test.py` – Test «Claude als Gesicht» mit Bildern und Fragebogen per Stimme (Teil 639zzzzk_claude_zzzzzz_roboter) – Ersatz-Cloud, nie das echte
- `claude_rucksack_test.py` – Test «Chatten mit Claude»: Zugriff auf den ganzen Digitalen Rucksack (Teil 639zzzzk_claude_zzzzzzz_rucksack) – Ersatz-Cloud, nie das
- `claude_sprache_test.py` – Test «Chatten mit Claude» per Sprache (Teil 639zzzzk_claude_sprache) – ohne echten Cloud-Dienst, ohne Mikrofon, ohne Lautsprecher.
- `claude_sprechmodus_test.py` – Test «Chatten mit Claude»: Untertitel aus / Sprechmodus / Mikrofon am Gerät (4.80.0, Besitzer 12.12.2026; Teile
- `claude_steuern_test.py` – Test «Chatten mit Claude»: Kamera, Aufnahmen, Erinnerungen, Radio, MoveEye steuern (Teil 639zzzzk_claude_zzz_steuern) – Ersatz-Cloud, nie das echte Internet.
- `claude_stimme_test.py` – Test «Roboter-/Chat-Stimme flüssiger» (Teile 639zzb_piper_stimme + 639zzzzk_claude_sprache, Auftrag 08.12.2026) – ohne echte
- `claude_vollbild_test.py` – Test «Chatten mit Claude» im Vollbild, ohne Auto-Blättern, mit Live-Vorschau (Teil 639zzzzk_claude_chat / _seite) – ohne echten
- `claude_vollbild_zurueck_test.py` – Test «Chatten mit Claude»: Vollbild aus dem Fenster von «Mehr» und zurück (4.66.0, Besitzer 09.12.2026) und die Prozentzahl unter 💰.
- `claude_vorschau_test.py` – Test «Chatten mit Claude»: thinking in der Werkzeug-Schleife (Teil 639zzzzk_claude_werkzeuge) und Vorschau / grosse Ansicht der
- `claude_werkzeuge_test.py` – Test «Chatten mit Claude»: Rucksack-Ordner «🤖 Claude» und Code-Ausführung (Teil 639zzzzk_claude_werkzeuge) – ohne echten Dienst.
- `claude_zeigen_test.py` – Test «Chatten mit Claude»: Bilder / Videos im Chat zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen) – Ersatz-Cloud,
- `controller_pi_test.py` – Test «🎮 Game-Controller direkt am Pi» (MoveEye Teil 639zzzzzzzzx) – an der gebauten Datei, in einem eigenen Temp-Datenordner.
- `cpu_titel_test.gd` – CPU-Anzeige (Besitzer 22.12.2026): Text der Titelzeile, im Vollbild beim Logo, kein Reiter «CPU» mehr.
- `daemmerung_test.gd` – Test «Prüfstand: Dämmerung nach der Sonne» (Sim 3.132.0, Besitzer 23.12.2026), ohne Bild, echter Simulator:
- `dateimanager_test.py` – Test Dateimanager im Digitalen Rucksack (Teil 639zzzzzzzt) – ohne Kamera, ohne echten USB-Stick:
- `demo_start_test.py` – Test für demo_start.py («MoveEye beim Host», Teil 639zzzzw) – ohne Netz, ohne Browser, mit einem Wegwerf-Schlüssel.
- `deutsch_luecken_test.py` – Test «deutsche Lücken» (Teil 639zzl): keine englischen Texte im deutschen Web, wo es den deutschen Text gibt.
- `direktlink_langsam_test.py` – Direktlinks auf langsamen Geräten (MoveEye 5.38.0, Teile 530 / 639zzzg / 639zzzzzzzzzzz): /settings#s=batt öffnete ein leeres Fenster «Akku».
- `dreibein_bilder.gd` – Bilder vom Dreibein (Nr. sim-72) unter Xvfb nach /tmp/db_<name>.png: fünf Höhen, Hang, Mover.
- `dreibein_test.gd` – Dreibein (Nr. sim-72): nur der Kopf dreht, Höhe 0,4 … 4 m (zuerst Beine, dann Säule), Füsse am Boden, Mover = eine Stange,
- `druck_lage.py` – Druck-Lage: wie jedes Druckteil auf der Druckplatte liegt (Einzelteil-Vorschau «Bauen», Paket real-einzelteil-vorschau, 01.11.2026).
- `durchklicken.py` – Rundgang: das gemeinsame Prüf-Skript vor «fertig» (Besitzer 13.12.2026, CLAUDE.md Regel 12).
- `durchklicken_laenge_test.py` – Test der Längen-Grenze im Rundgang (werkzeuge/durchklicken.py, Prüfung (g); Besitzer 15.12.2026 09:49 / 09:51).
- `ei_test.gd` – Test des Bergtal-Geheimnisses (simulator3d/scripts/bergtal_ei.gd) ohne Bild – der ganze Ablauf über die Steuer-API.
- `ein_fenster_test.gd` – Test «ein Fenster aufs Mal und Y umkehren» (Besitzer 23.12.2026), ohne Bild, echter Simulator:
- `einrichten.sh` – MoveEye auf einem frischen Raspberry Pi einrichten (Raspberry Pi OS Bookworm, Pi 5) - 2.98.18.
- `einsendung_holen.py` – Ergebnis einer früheren Einsendung in die Arbeitskopie holen (für Ketten von Pi-Aufträgen).
- `einst_karten_test.py` – Test MoveEye 4.97.1: Einstellungen als Gruppen-Karten, Gästeseite /info wieder offen (Teil 639wl + 639zzzg, Besitzer 15.12.2026).
- `entdeckungsbuch_handy_test.gd` – Test «Entdeckungsbuch am Handy» (sim-34): entdecken.gd open_book / _book_w / _book_hoehe.
- `entwickler_kopie_test.py` – Test «Entwickler-Kopie» (Teil 639zzzzzzzt): git clone des Repositorys für Claude Code, Auffrischen ohne Überschreiben.
- `werkzeuge/erkennungstest/` (Ordner)
- `erkunden_camp_bilder.gd` – Bilder «Camp aufstellen» beim Frei erkunden (Besitzer 22.11.2026): ruhiger Bildschirm vorher / nachher, Vorschau grün / rot,
- `erkunden_camp_leiste_test.gd` – Test «Leiste beim Camp-Aufstellen» am Handy (sim-34): erkunden_camp.gd _layout.
- `erkunden_camp_test.gd` – Test «Camp aufstellen» beim Frei erkunden (Fragebogen des Besitzers 22.11.2026): erkunden_camp.gd, erkunden_camp_daten.gd,
- `erkunden_extras_test.gd` – Test «Frei erkunden mit eigener Figur», Etappe 4 (Besitzer 21.11.2026): Tageszeit und Wetter (Reiter «Welt»), Karte mit
- `erkunden_figur_test.gd` – Test «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `erkunden_flackern_test.gd` – Test «Anzeigen flackern» beim Frei erkunden (Fehler des Besitzers 29.11.2026, Sim 3.83.0) und die untere Menüleiste.
- `erkunden_fund_menue_test.gd` – Test «Fund-Meldung und das Menü Rucksack / Tagestouren» (sim-34): entdecken.gd _found_warten.
- `erkunden_hang_karte.gd` – Werkzeug (kein Test): wohin kommt man im Bergtal, im Ferienpark … zu Fuss, wenn über 42 Grad niemand hochkommt (Nr. sim-81)?
- `erkunden_hang_test.gd` – Test «Steile Wände beim Frei erkunden» (Nr. sim-81, B): bis 35 Grad normal, bis 42 Grad langsam mit den Händen, darüber rutschen,
- `erkunden_hinweise_test.gd` – Test «Hinweise beim Frei erkunden» (E1, Freigabe des Besitzers 24.12.2026): Meldung bei Funden trotz ruhigem Bildschirm,
- `erkunden_hund_test.gd` – Test «Frei erkunden: Person ODER Hund steuern» (Besitzer 29.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `erkunden_rand_test.gd` – Test «Ende der Welt beim Frei erkunden» (Nr. sim-81, A): echter Rand, umkehren mit Nebel, Wegweiser, Auswahl, Reisen in jede Welt.
- `erkunden_sachen_test.gd` – Test «Frei erkunden mit eigener Figur», Etappe 3 (Besitzer 21.11.2026): Rucksack und Sachen, Kraft «Entspannt» / «Echt».
- `erkunden_touren_fern_test.gd` – Tagestouren, zweiter Teil: Gletschertour und Passwanderung von der echten Figur gelaufen (alles steht in erkunden_touren_test.gd).
- `erkunden_touren_test.gd` – Test «Tagestouren» (E2, Freigabe des Besitzers 24.12.2026): jede Tour von Anfang bis Ende begehbar auf der Landschaft des
- `erkunden_touren_wege.gd` – Werkzeug (kein Test): rechnet die Wege der Tagestouren (simulator3d/scripts/erkunden_touren.gd, WEGE) auf der Landschaft des
- `erststart_test.py` – Test «Eins nach dem anderen» (Teil 639zzs): beim Öffnen der Startseite ist nie mehr als eines sichtbar.
- `expedition_test.gd` – Test «Expedition» (Nr. expedition-1, 30.12.2026), ohne Bild, mit der echten Welt (main.tscn):
- `expedition_wege.gd` – Werkzeug (kein Test): rechnet die Wege der Expedition (simulator3d/scripts/expedition_auftraege.gd, WEGE) auf der Landschaft
- `expedition_wege_glatt.gd` – Werkzeug (kein Test): schiebt die Punkte der Expeditions-Wege seitlich, bis der Roboter möglichst wenig kippt (längs und quer).
- `faden_absturz.gd` – Nachweis (kein CI-Test, darf abstürzen): zwei Fäden bauen gleichzeitig mit denselben festen Listen. In Godot 4.3 schreibt «for e in LISTE»
- `farbstimmung_pruefen.gd` – Prüfung «Flora und Fauna» Paket 2: die Farbstimmung der freien Ansicht (scripts/farbstimmung.gd) darf die Bilder der
- `favoriten_test.py` – Test «★ Favoriten» (Teil 639zzzi).
- `fehler_qr_test.gd` – Test Fehler-QR im Simulator (ohne Bild): res://fehler_katalog.json (20–40 Fehler, real-bauen: + Hardware, 5 Sprachen, Aktionen), die Zuordnung zur
- `fenster_dock_test.gd` – Test ohne Bild für das Paket «Andocken» (fenster.gd, pack()): die Fenster in den Leisten links / rechts bei
- `fenster_test.py` – Test «Unterseiten als Fenster» (Teil 639zzzzx, Besitzer 15.11.2026).
- `fernzugriff_geraete_test.py` – Test «Wer schaut zu?» und Geräteliste (MoveEye Teil 042, Besitzer 15.12.2026) – ohne Netz, ohne Tailscale, Temp-Ordner.
- `werkzeuge/fertigspiele/` (Ordner)
- `fertigspiele_test.py` – MoveEye: Test der fertigen freien Spiele zum Nachladen (Teil 639zzn, werkzeuge/fertigspiele/).
- `figur_ik_test.gd` – «Klettern und Hüpfen echt» (Besitzer 28.11.2026): die Spielfigur (kit_figur.gd, anim_mensch.gd, figur_paket.gd) mit dem
- `figur_immer_test.gd` – Test «Spielfigur immer schön» (Besitzer 29.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `figur_kopf_bilder.gd` – Nahaufnahmen der Spielfigur (Gesicht, Haare, Kopfbedeckung), ohne Fenster unter Xvfb aus dem Quelltext:
- `figur_kopf_test.gd` – Neue Spielfigur (figur_kopf.gd, Köpfe-Paket), ohne Bild:
- `figuren_matt_test.gd` – Test «Figuren matt» (Idee #45, 28.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `figuren_paket.py` – Figuren-Paket für den 3D-Simulator bauen (F5, 31.10.2026): Quaternius-Figuren (CC0) mit Skelett und Animationen.
- `finger_tasten_test.gd` – Nr. sim-83, Schalter «Tablet»: im Spiel stehen Finger-Tasten (UI.finger() in ui_style.gd, finger_tasten.gd, tablet.gd, kit_hud.gd,
- `flipper_app_test.py` – Test der Flipper-App MoveEye (flipper/moveeye_app/) ohne Flipper und ohne Firmware-SDK – nur gcc.
- `werkzeuge/flipper_host/` (Ordner)
- `flipper_test.py` – Test «🐬 Flipper Zero» (MoveEye Teil 639zzzzzzzzzzs, Paket 1) – an der gebauten Datei, in einem eigenen Temp-Datenordner.
- `flipper_vorschau.py` – Vorschau der Flipper-App MoveEye als PNG (128 × 64 px, ×4 vergrössert, Flipper-Orange).
- `flora_bilder.gd` – Vorher/Nachher-Bilder für «Flora und Fauna» (Idee Nr. 5, Phase 1), ohne Fenster unter Xvfb aus dem Quelltext:
- `flora_fernbilder.gd` – Ferne-Bilder für «Flora und Fauna» Paket 1 (simulator3d/scripts/baeume.gd): baut je Art einen Baum mit genau dem Code
- `folge_mir_bild_test.py` – Test «🎒 Folge mir» – die GANZE Kette mit Bild (Prüfung 22.12.2026: «das Kamerabild, die Personen-Erkennung, die Wahl der Person
- `folge_mir_sim_test.py` – Test «🎒 Folge mir» im laufenden Simulator, im Bergtal (MoveEye Teil 639zzzzzzzzzzzzzzf + Sim mover_folge.gd, Besitzer 21.12.2026).
- `folge_mir_test.gd` – Test «🎒 Folge mir» im Simulator (mover_folge.gd, MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026), ohne Bild:
- `folge_mir_test.py` – Test «🎒 Folge mir» (MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026) – ohne Simulator, ohne Kamera:
- `werkzeuge/fotaq/` (Ordner)
- `fotaq_iostest.py` – Tests für «Queen – iPhone-Test» (MoveEye Teil 639zzv, werkzeuge/fotaq/ios/): Test-Varianten der Engine von
- `frei_erkunden_bilder.gd` – Bilder «Frei erkunden mit eigener Figur» (Etappe 1): geduckt, kriechen, sitzen, schwimmen - das ganze Fenster mit Bedienung
- `frei_erkunden_quer_test.gd` – Test «Knöpfe quer in zwei Spalten» beim Frei erkunden am Handy (Besitzer 25.12.2026): erkunden_touch.gd _layout / mitte().
- `frei_erkunden_stick_test.gd` – Test «Stick zum Gehen am Handy» beim Frei erkunden (Besitzer 25.12.2026): geh_stick.gd, handy.gd.
- `frei_erkunden_test.gd` – CI: --fixed-fps 60
- `funk_pwa.py` – Die Seite «Handy-Funkgerät» als PWA für GitHub Pages (Ordner funk/): eine HTML-Datei, Manifest, Service Worker, Symbole.
- `funk_test.py` – Test «Eigenes Protokoll (2 Töne)» und «Handy-Funkgerät» (MoveEye Teil 639zzzf) - die Verträglichkeit mit der Seite des Besitzers.
- `gaeste_licht_test.py` – Test «🔦 Gäste erwartet» (MoveEye Teil 639zzzzzg) – Führungslicht, ohne Hardware.
- `gaeste_spot_test.gd` – Test «Scheinwerfer kippt mit» + «Gäste besuchen das Zelt» (gaeste-licht, MoveEye 639zzzzzg / Simulator gehaeuse.gd, gaeste.gd) -
- `gaesteseite_v2_test.py` – Test «Gästeseite» – ab 19.12.2026 nur noch Version 2 (Besitzer 19.12.2026; vorher zwei Versionen mit Abstimmung, 13.12.2026;
- `gamen_erkunden_test.gd` – Nr. sim-62 «Gamen», Paket 3: Frei erkunden und die Kapitel vom Grossvater - freies Bild und Pause.
- `gamen_geschichten_test.gd` – Test Nr. sim-62 «Gamen» in Maggie, im Hospiz und beim Spiel am PC, echte Welt, ohne Bild:
- `gamen_start_test.gd` – Test «Knopf Gamen, Start und Modus» (Nr. sim-62, Paket 1), echter Simulator, ohne Bild:
- `gebaeude_bilder.gd` – Vorher/Nachher-Bilder und Messwerte für «Ort von der Karte» mit den 3D-Gebäuden von swisstopo (3.65.0),
- `gehaeuse_bauen.py` – Gehäuse v5.1 – eine Quelle (hardware/gehaeuse/) für Druckdateien, Simulator-Modelle, Vorschaubilder und Texte.
- `gehaeuse_ebene_test.gd` – Test «Eigenes Gehäuse ausblenden» (sim-gehaeuse-ebene, Sim 3.111.0, Besitzer 20.12.2026: «Eigenes Gehäuse ausblenden
- `gehaeuse_v6_beta.py` – Gehäuse v6 BETA in der Werkstatt «Bauen» (MoveEye /build und Simulator Mehr → Bauen), Auftrag des Besitzers 01.12.2026:
- `gehaeuse_v7_beta.py` – Gehäuse v7 BETA in der Werkstatt «Bauen» (MoveEye /build und Simulator Mehr → Bauen), Besitzer 14.12.2026 19:16: «… dass alles in
- `geheimnis_scan.py` – Geheimnis-Scan (Übergaben Nr 15, docs/Uebergaben_Pruefung.md): kein Schlüssel im Repository.
- `gelenke_test.gd` – CI: --fixed-fps 30
- `geraet_test.gd` – Test «Echtes Gerät» (sim-echte-kamera, Idee 4; ab Sim 3.108.0 sim-v7-geraet: Gehäuse v7 Beta-2 statt v5.2 / v5.3): das Gerät in
- `geraet_v7_test.gd` – Test «Gerät v7» (sim-v7-geraet, Sim 3.108.0, Besitzer 19.12.2026 21:35 / 21:38 und Ergänzung 21:39 / 21:40): im Spiel und in
- `gesicht_vorschau.py` – Vorschau «Claude als Gesicht» (Teile 639zzzzk_claude_zz_gesicht + 639zzzzk_claude_zzzzzz_roboter) – ohne MoveEye, ohne Playwright.
- `gfx_himmel_bilder.gd` – Vorher-/Nachher-Bilder «Grafik Wasser / Himmel / Ultra» (Bergtal, Sommer): gleiche Stellen, gleiche Zeiten, nur die 3D-Ansicht
- `gipfeltreffen_fern_test.py` – Test «Gipfeltreffen» mit zwei Handys (MoveEye Teil 639zzra + games/gipfeltreffen/), immer gegen die ECHTE Vermittlung.
- `gleichheit_pruefen.py` – Vorher/nachher-Vergleich beim Zusammenführen von Wrappern (2.98.18): schreibt das Ergebnis der zusammengeführten Funktionen
- `glut_scharf_test.py` – «Ist das Feuer aus?» und «Feuer überwachen» bei laufendem Schutz (MoveEye Teil 639zzzw, Besitzer 27.12.2026, haupt-42).
- `glut_test.py` – Test «🔥 Glut-Wächter» (MoveEye Teil 639zzzw) – mit erfundenen Wärmebildern (80 × 62, °C pro Pixel), ohne Hardware.
- `gopro_ble_test.py` – Test «GoPro über Bluetooth (Hero 9 und neuer, Open GoPro)» (Teil 639zzzzzzf) – ohne echtes Bluetooth, ohne Netz.
- `gopro_hero8_test.py` – Test «GoPro Hero 8 über Bluetooth (inoffiziell)» (MoveEye Teil 639zzzzzzg) – ohne echte GoPro, ohne echtes Netz.
- `gopro_test.py` – Test «GoPro als Zusatzkamera» (Teil 639zzzzzze_gopro_kern) am echten Programm – ohne echte GoPro.
- `gp4_bilder.gd` – Bilder Hospiz (H1 bis H4): Filmszenen, Wege, zu Fuss auf dem Handy - nur für den HP-Testweg (gp4_bilder_hp.py).
- `gp4_bilder_hp.py` – Bilder Hospiz (Filme, Wege, zu Fuss auf dem Handy) auf dem HP (HP-Testweg). Eine Zeile in hp_test.txt je Lauf:
- `grafik_natur_test.gd` – Test (ohne Bild): «Grafik Wasser / Himmel / Ultra» (grafik_natur.gd, grafik_ultra.gd, Stufe «Ultra» in quality.gd / grafik_hoch.gd).
- `gross_start.py` – Startschutz: die grosse Prüfung (volles CI) erst starten, wenn Vorlauf und Probe grün sind (Besitzer 24.12.2026, 22:35, Codewort:
- `gross_start_test.py` – Test für werkzeuge/gross_start.py und ausgelassen.py (Startschutz, Besitzer 24.12.2026, 22:35) – ohne Netz.
- `grossvater_web_browser_test.py` – Test «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): das Paket grossvater-web.zip (Vorlage «Grossvater Web»,
- `grossvater_web_test.gd` – Test «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): die Hauptszene der eigenen Web-Ausgabe (grossvater.tscn,
- `haeuser_begehbar_test.gd` – Test Häuser zum Hineingehen (Nr. haeuser-1), ohne Bild:
- `haeuser_bilder.gd` – Bilder der Häuser (Nr. haeuser-1) in einem kleinen Studio (Himmel, Sonne, Wiese), ohne den Simulator zu starten:
- `haeuser_orte_test.gd` – Test Häuser am Ort von der Karte (Nr. haeuser-1), ohne Bild und ohne Internet (nachgemachte Daten wie aus OpenStreetMap):
- `haeuser_park_bilder.gd` – Häuser im Simulator selbst, alt und neu (Nr. haeuser-1), unter Xvfb aus simulator3d/:
- `haeuser_scheinwerfer_test.gd` – Test Weisslicht am Kopf (Nr. haeuser-1), ohne Bild:
- `haeuser_test.gd` – Test Häuser (Nr. haeuser-1), ohne Bild:
- `hauptdatei_groesse_test.py` – Test «Hauptdatei-Grösse» (Paket «Hauptdatei kleiner», 12.11.2026): die Programmdatei webcam_bewegung_X_Y_Z.py bleibt klar
- `himmel_bilder.gd` – Neuer Himmel (himmel.gd): Bilder vorher / nachher, Rechenzeit und Helligkeit, unter Xvfb aus simulator3d/:
- `himmel_test.gd` – Test (ohne Bild): neuer Himmel (himmel.gd).
- `hoch_schutz_test.sh` – Prüfung «Hoch-Schutz» (grafik_hoch.gd, Besitzer 08.11.2026): Vulkan nur in Software -> sofort Normal; kein erstes Bild nach
- `hoehle_labor_test.gd` – Test «Geheime Höhle mit Roboter-Labor im Bergtal» (Idee 48, Besitzer 20.12.2026), ohne Bild, mit der echten Welt (main.tscn):
- `homepage_test.py` – Test «🌐 Homepage» (Teil 639zzzh) gegen einen falschen Webspace auf localhost – nie gegen den echten.
- `hospiz_filme_test.gd` – Test der drei Filmszenen im Hospiz (hospiz_filme.gd, H2, 24.12.2026): echte Welt (Bergtal), ohne Bild.
- `hospiz_spiel_test.gd` – Test «Das Hospiz» wie das erste Spiel (horror_spiel.gd, Besitzer 29.11.2026): echte Welt (Bergtal), ohne Bild.
- `hospiz_test.gd` – Test «Das Hospiz»: eine Regel für alle Wege (Code-Prüfung H1) und der Knopf «Ohne Passwort starten» (31.10.2026).
- `hospiz_test.py` – Live-Test «Das Hospiz» gegen einen laufenden 3D-Simulator (Code-Prüfung H1 + Knopf «Ohne Passwort starten», 31.10.2026).
- `hospiz_wege_haus_test.gd` – Test «Das Hospiz» – selbst gehen und öffnen, zweiter Teil: Wandkasten, durch das Hospiz, leichte Fassung (alles steht in hospiz_wege_test.gd).
- `hospiz_wege_test.gd` – Test «Das Hospiz» – selbst gehen und öffnen (hospiz_wege.gd, Besitzer 24.12.2026: H1, H3, H4): echte Welt (Bergtal), ohne Bild.
- `host_demo_test.py` – Test «Demo beim Host» (Teil 639zzzzw, --host-modus): Sperren, Pfad-Vorsilbe «/demo», WebSocket des Web-Simulators.
- `host_testen_test.py` – Seite «Testen» auf der Homepage (Teil 639zzzzw_host_testen): Simulator und MoveEye in einem Fenster, im Browser durchgeklickt.
- `hotspot_bevorzugen_test.py` – Test «📶 Mein Handy-Hotspot bevorzugen» (MoveEye Teil 639zzzzy) – mit erfundenem nmcli / iw / ip, nie mit dem echten Netz.
- `hp_helfer.py` – HP-Testweg: Tests auf einem der drei Testrechner (alter HP, HP-Laptop, Tablet; self-hosted Runner) statt im lokalen Container.
- `hp_kiosk_test.gd` – Test Karte «Simulator-PC» (scripts/hp_kiosk.gd: Controller koppeln, Browser, Ausschalten) - ohne Bild, ohne den HP:
- `hp_nur_text_test.py` – Test: die Startseite der Homepage zeigt nur die Ansicht «Text» (Besitzer 30.11.2026, Teil 639zzzh).
- `hp_ordner_test.py` – Test «🔄 Homepage (Host)» – den Homepage-Ordner selbst finden (Teil 639zzzzw_hp_selbst, hs_scan / hs_resolve / hs_pick).
- `hp_selbst_test.py` – Test «🔄 Homepage (Host)» (Teil 639zzzzw_hp_selbst): die MoveEye beim Host schreibt signierte Pakete selbst in den
- `info_seite_packen.py` – Besucherseite /info/ (Teil 620): eine fertige Seite (HTML, alles eingebettet) in INFO_HTML_GZ packen – und wieder auspacken.
- `info_seite_v2_packen.py` – Gästeseite v2 (Teil 620a): die neue Seite «MoveEye Gästeseite v2» (HTML, alles eingebettet) in INFO2_HTML_GZ packen – und
- `inhalte_paket.py` – Inhalts-Paket für den 3D-Simulator bauen (Fotorealismus F2, 31.10.2026).
- `jahreszeit_test.gd` – Test «Jahreszeit» im Simulator (Nr. sim-58), echte Welt, ohne Bild:
- `joystick_klappen_test.py` – Test «Kopf steuern» einklappbar (Teil 536): der Joystick-Block in der Karte «Bedienung» klappt für sich.
- `k6_welt_bilder.gd` – Bilder der Welt von Kapitel 6 (H6W): jeder Abschnitt am Morgen, Mittag und Abend, dazu eine Übersicht – mit Bild (Xvfb):
- `k6_welt_test.gd` – Kapitel 6 «Das versteckte Tal» – die Welt (H6W, 29.11.2026: kit_k6_gelaende.gd, kit_k6_welt.gd, kit_k6_schlucht.gd,
- `kacheln_fenster_test.py` – Test Stil «Kacheln» im Pi-Fenster (Teile 570, 639zzzg, 639zzzzzzzzzzzzzy; Besitzer 25.12.2026, 00:17 / 00:20, Codewort).
- `kaestchen_bilder.gd` – Leere Kästchen statt Symbolen: Bilder und Zeichen-Liste von einem Rechner ohne Emoji-Schrift (HP-Testweg, kaestchen_bilder_hp.py).
- `kaestchen_bilder_hp.py` – Bilder zu den leeren Kästchen (kaestchen_bilder.gd) auf dem HP (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt:
- `kamera_assistent_test.py` – Test «🎥 Kamera-Assistent» (Teil 639zzzzzzzzzzzzzi) – ohne Kamera und ohne Servos: MW_KASSIST_TEST=1 gibt dem Kopf eine künstliche
- `kamera_drehen_test.py` – Test «Bild drehen für jede Kamera» (Teil 639zzzzzzd) am echten Programm.
- `kamerabild_bilder.gd` – Vergleich freie Ansicht / Kopfkamera / Weitwinkel / Wärmebild in derselben Szene und Zeit (Fehlerbericht 3.67.0 «Kamerabild»):
- `kamerawahl_test.py` – Test «Kamerawahl» (Teil 639zzi): kleine Bilder aller Videoquellen im Live-Bild, am echten Gerät.
- `kanex_pi_test.py` – Test «Kanex steuert MoveEye» am Pi (MoveEye Teil 639zzzzzzzzxu, Nr. moveeye-14) – an der gebauten Datei, eigener Datenordner.
- `kanex_web_test.py` – Test «Kanex steuert MoveEye», Weg der Webseite (Teil 639zzzzzzzzxt, Freigabe moveeye-14, Besitzer 31.12.2026).
- `karte_3d_test.py` – MoveEye: Test «2D / 3D» auf der Schweizer Karte (Teil 639zzzzzz, Idee 42 des Besitzers, 28.11.2026).
- `karte_flug_test.py` – MoveEye: Test «Tour abspielen» auf /karte (Teil 639zzzzzzi, Uhrzeiten in 639zzx; Besitzer 23.12.2026).
- `karte_hoehe_test.py` – MoveEye: Test der Ansicht «Höhe» auf /karte (Teil 639zzzzzzh, Haken in 639zzzzzt und 639zzzzzw; Besitzer 23.12.2026).
- `karte_menue_test.py` – MoveEye: Test Ebenen-Knopf und «📌 Setzen» auf /karte (Teil 639zzzzzzzzzzzzzvd; Besitzer 23.12.2026).
- `karte_umsehen_test.py` – MoveEye: Test «Umsehen» auf der 3D-Karte (Teil 639zzzzzzj; Besitzer 23.12.2026).
- `karte_vollbild_test.py` – MoveEye: Test «⛶ Vollbild» der Karten auf /karte (Teil 639zzq, Haken in 639zzzzzt; Besitzer 22.11.2026).
- `werkzeuge/karten/` (Ordner)
- `karten_mehr_test.py` – Test Paket «Karten» (Teil 639wm, Besitzer 15.12.2026 23:18): offene Karten heben sich ab, «Mehr» und «Werkzeuge» als Karten.
- `karten_test.py` – MoveEye: Test der Offline-Karte Schweiz (Teil 639zzq, werkzeuge/karten/paket.py).
- `ki_messen.py` – «Blinki fragen» am echten Pi messen (für den Besitzer, freiwillig) – wie schnell, wie heiss, wie gut auf Deutsch.
- `ki_test.py` – Test «Blinki fragen» (MoveEye Teile 639zzzzk_blinki_*) – ohne echtes Modell, ohne Internet.
- `kiosk_ton_test.py` – Ton in der Kiosk-Sitzung (Nr. sim-61): ton_dienst() aus simulator3d/beilagen_linux/kiosk_sitzung.sh mit nachgemachten Befehlen
- `kit_ausblicke_test.gd` – Test der Ausblicke in den sieben Kapiteln (G4, kit_ausblicke.gd, kit_regie.gd ausblick()) und der Ankunft beim «Frei erkunden»
- `kit_bellen_test.gd` – Maggies Bellen kommt von Maggie selbst (Sim 3.127.0; vorher lag der Ton auf Talhöhe 0, Hunderte Meter unter ihr), ohne Bild:
- `kit_figur_test.gd` – Test des Abenteuer-Kits (Grossvater-Neubau 20.11.2026: kit_abenteuer.gd, kit_figur.gd, kit_parcours.gd, kit_regie.gd,
- `kit_fundbuch_test.gd` – Fundbuch und freiwillige Funde («Die Karte des Grossvaters», Besitzer 24.12.2026), mit der echten Welt, ohne Bild:
- `kit_haltung_test.gd` – «Die Karte des Grossvaters» mit den Bewegungen von «Frei erkunden» (22.11.2026, figur_haltung.gd), echte Welt, ohne Bild:
- `kit_k1_test.gd` – Kapitel 1 «Die Karte» (Grossvater Phase 2, 21.11.2026) einmal ganz durchspielen, mit der echten Welt, ohne Bild:
- `kit_k3_test.gd` – Kapitel 3 «Der Seeblock» (Grossvater Phase 2, 22.11.2026) einmal ganz durchspielen, mit der echten Welt, ohne Bild:
- `kit_k4_nebel_test.gd` – Kapitel 4 «Nebel im Couloir»: die Hilfe im Nebel (Besitzer 29.11.2026: «nicht ganz klar, wo es im Nebel durchgeht»),
- `kit_k4_test.gd` – Kapitel 4 «Nebel im Couloir» (Grossvater Phase 2, 22.11.2026) einmal ganz durchspielen, mit der echten Welt, ohne Bild:
- `kit_k5_test.gd` – Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang» (Grossvater Phase 2, 29.11.2026) einmal ganz durchspielen, mit der
- `kit_k6_bilder.gd` – Bilder der Schlüsselmomente von Kapitel 6 «Das versteckte Tal» (Spiel, H6S) – mit Bild (Xvfb):
- `kit_k6_test.gd` – Kapitel 6 «Das versteckte Tal» (Grossvater, 29.11.2026) einmal ganz durchspielen, mit der echten Welt (kit_k6_welt.gd von
- `kit_k6b_test.gd` – Kapitel 6 «Das versteckte Tal», Abschnitt 3 (eigener CI-Job: das ganze Kapitel dauert länger als ein Job darf).
- `kit_k6c_test.gd` – Kapitel 6 «Das versteckte Tal», Abschnitt 4 (eigener CI-Job: das ganze Kapitel dauert länger als ein Job darf).
- `kit_k6d_test.gd` – Kapitel 6 «Das versteckte Tal», Abschnitte 5 und 6 (eigener CI-Job: das ganze Kapitel dauert länger als ein Job darf).
- `kit_k7_bilder.gd` – Bilder und Messung von Kapitel 7 (Probestück), so wie sie ein Spieler sieht (Folgekamera), ohne Grafikkarte unter Xvfb:
- `kit_k7_karte.gd` – Kapitel 7: Karte und Zahlen des Tals ohne Bild und ohne Spiel (Sekunden):
- `kit_k7_spielbilder.gd` – Bilder aus dem laufenden Spiel von Kapitel 7 (Räuberleiter, Ringblick, Bellen, Lia unterwegs), dazu die Anzeige (<name>_ui.png).
- `kit_k7_test.gd` – Kapitel 7 ohne Bild, das ganze Tal: die Figur läuft vom Spalt bis zum Rastplatz, macht jede Station (Stufe zu dritt, Trittsteine
- `kit_k8_bilder.gd` – Bilder und Messung von Kapitel 8, so wie sie ein Spieler sieht (Folgekamera), ohne Grafikkarte unter Xvfb:
- `kit_k8_daten_test.gd` – Kapitel 8: prüft die Daten der Geschichte (kit_k8_daten.gd) ohne Welt und ohne Bild, wenige Sekunden:
- `kit_k8_geschichte_test.gd` – CI: --fixed-fps 30
- `kit_k8_karte.gd` – Kapitel 8: Karte und Zahlen des Tals ohne Bild und ohne Spiel (Sekunden):
- `kit_k8_szenen_test.gd` – Kapitel 8 ohne Bild: die fünf Action-Szenen (kit_k8_stamm / _rutsche / _maggie / _griffe / _bruecke.gd) im echten Tal. Jede wird
- `kit_k8_test.gd` – Kapitel 8 ohne Bild, das ganze Tal: die Figur läuft vom Rastplatz bis zur uralten Höhle, macht jede Station, geht beide Spuren
- `kit_kette_test.gd` – «Die Karte des Grossvaters»: Kapitel um Kapitel (22.11.2026), mit der echten Welt, ohne Bild:
- `kit_klettern_test.gd` – Klettern und Brücke (Gameplay G1 / G3, Besitzer 24.12.2026), mit der echten Welt, ohne Bild:
- `kit_land_bilder.gd` – Vergleichsbilder der Landschaft: die Kapitel 1 bis 7 der Grossvater-Geschichte, so wie sie ein Spieler sieht (Folgekamera),
- `kit_land_test.gd` – Landschaft der Kapitel 2, 4 und 5 (schlucht_optik.gd) ist NUR das Bild, ohne Bild geprüft:
- `kit_maggie_frei_test.gd` – Test «Kapitel: jederzeit Maggie steuern» (Besitzer 29.11.2026, 11:51), Kapitel 2, echte Welt, ohne Bild:
- `kit_punkt_test.gd` – Leuchtender Punkt und «Zum nächsten Abschnitt springen» in allen Schritten der 6 Kapitel («Die Karte des Grossvaters»,
- `kit_rollen_test.gd` – Test «Die eigene Spielfigur passt zur Rolle» (Besitzer 22.12.2026), ohne Bild, mit der echten Welt (main.tscn):
- `kit_sicht_test.gd` – Sichtmodus im Spiel «Die Karte des Grossvaters» (30.11.2026, Besitzer: «ab dem Spalt in der Kammer bleibt alles grün»):
- `kit_spielpruefung_k6_test.gd` – Funde der Spielprüfung vom 22.12.2026, Kapitel 6 «Das versteckte Tal» – der leuchtende Punkt führt den Weg entlang:
- `kit_spielpruefung_test.gd` – Funde der Spielprüfung vom 22.12.2026 («Die Karte des Grossvaters», Kapitel 1, 2, 3 und 5) – je Fund eine Prüfung, die vorher
- `kit_stand_test.gd` – Fortschritt der 8 Kapitel von «Die Karte des Grossvaters» (kit_stand.gd, Spielprüfung 22.12.2026, Fund P1):
- `kit_stimmen_test.gd` – Test «Alle sprechen» (Besitzer 23.12.2026): die Stimmen der «Karte des Grossvaters», ohne Bild, mit der echten Welt (main.tscn):
- `kit_weg_test.gd` – Erreichbarkeit des ganzen Parcours (Grossvater-Neubau, Besitzer 21.11.2026: in Szene 6 kam er nicht zum Brückenkopf - ein
- `klang_alt_export.gd` – Die alten, im Code erzeugten Trailer-Klänge (trailer_ton.gd synth) als WAV-Dateien – für werkzeuge/klang_bauen.py
- `klang_bauen.py` – Trailer-Klänge bauen (Besitzer 01.11.2026: «Musik und Geräusche im Trailer klingen furchtbar»).
- `klein_bilder.gd` – Kleine Objekte (Nr. haeuser-4): Bilder und Bildzeit in den echten Welten, alt und neu (dieselbe Szene, die kleinen Dinge aus- und eingeblendet).
- `klein_test.gd` – Test kleine Objekte (klein_streu.gd, klein_orte.gd, klein_netz.gd; Nr. haeuser-4), ohne Bild:
- `koepfe_haare.py` – Haare der Spielfigur aus Strähnen (Teil von koepfe_paket.py): Wurzeln auf der Kopfhaut, gekämmt entlang der Kopfform, unten
- `koepfe_huete.py` – Kopfbedeckungen der Spielfigur (Teil von koepfe_paket.py), nach der Form des Kopfes gerechnet, damit sie wirklich sitzen.
- `koepfe_ins_paket.sh` – Köpfe-Pakete der Spielfigur (figur_kopf.gd PAKETE) in die Simulator-Pakete Windows und Linux: legt simulator3d/pakete/koepfe_v1.zip
- `koepfe_kleider.py` – Kleider und Rucksack der Spielfigur (Teil von koepfe_paket.py), Besitzer 22.12.2026, PROBESTÜCK Frau und Mann schlank.
- `koepfe_leicht.gd` – Leichte Fassung des Köpfe-Pakets für schwache Rechner, Web und Handy (figur_kopf.gd, «Darstellung der Figur: Einfach»):
- `koepfe_paket.py` – Köpfe-Paket für die Spielfigur bauen (Besitzer 22.12.2026, «Gesicht, Haare, Kopfbedeckung»): PROBESTÜCK.
- `kommentar_schluckt_test.py` – Kein JavaScript hinter einem //-Kommentar in derselben Zeile (23.12.2026, 5.24.0).
- `kopf_chip_test.py` – Test «Kopf-Chip alles ok» (Teil 530, compactHeader): «✓ alles ok» nur, wenn kein Chip warnt.
- `kopf_heimweg_test.py` – Der Kopf kommt nach dem Folgen immer nach Hause (Teile 162 / 410; 31.12.2026).
- `kopf_scroll_test.py` – Test «Kopf fährt beim Scrollen als Ganzes weg» (Teil 639tb, Besitzer 12.12.2026, Variante B).
- `kopf_selbst_test.gd` – Test «Kopf steuern ohne MoveEye» (scripts/kopf_selbst.gd) - ohne Bild, ohne Welt, mit einer Ersatz-Hauptszene:
- `labor_feedback_test.py` – Test «Feedback aus dem Roboter-Labor» (Teil 639zzzzw_labor_feedback, Besitzer 29.11.2026): die Labor-Seite auf der
- `laden_test.gd` – Test «Szene laden mit Herzschlag» (Nr. sim-59), echte Welt, ohne Bild:
- `land_bilder_hp.py` – Landschaftsbilder (kit_land_bilder.gd) über den HP-Testweg (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt je Lauf:
- `landkarte.py` – Code-Landkarte: schreibt LANDKARTE.md im Wurzelordner und quelle/THEMEN.md (Besitzer 05.12.2026 «mobile Entwicklung»,
- `landkarte_test.py` – Test der Code-Landkarte (werkzeuge/landkarte.py -> LANDKARTE.md + quelle/THEMEN.md): deterministisch, aktuell, Inhalt pro Teil,
- `lange_seiten_klappen_test.py` – Test «lange Seiten einklappbar» (Teil 639wl + 540 / 639zzz / 639zzzzk_blinki_zzz_steuern / 639zzzg / 639wd / 639o; Besitzer 15.12.2026).
- `led_blinksprache_test.py` – Test Blinksprache der beiden LEDs (MoveEye Teil 163a, 599c, 639zi, 639zzzzzzzl) – erfundene Uhr, erfundene Akku-Werte, erfundener PCA9685.
- `led_punkte_test.py` – LED-Farbpunkte (Teil 639zzzzzzzzzzzzzw) und kompakte Leiste (639o, 5.17.0, Besitzer 21.12.2026):
- `legende_test.gd` – Test «Controller-Legende verschiebbar und ausblendbar» (Besitzer 29.11.2026, 19:00), ohne Bild, echte Welt:
- `leiste_test.py` – Test «eine Zeile weniger» (Teil 639o, 4.x): keine Leiste mehr unter den Reitern.
- `letzte_nacht_fenster_test.py` – Test «Letzte Nacht» im Pi-Fenster (Teil 639zzzzzzzzzzzzzzxb; Besitzer 25.12.2026 12:18, Codewort: Web und Fenster).
- `letzte_nacht_test.py` – Test «Letzte Nacht» (Teile 639zzzzzzzzzzzzzzx / …xa / …xb; Besitzer 25.12.2026 12:18, Codewort, Skizze Variante B und Sonderfälle).
- `licht_pause_test.py` – Test «Licht höchstens N Min. am Stück, dann Abkühlpause» (MoveEye Teil 639zzzzzzzzl) – mit erfundener Uhr und erfundenem PCA9685.
- `linux_paket.sh` – Paket Linux (Besitzer 01.11.2026): packt den exportierten Linux-Simulator (Preset «Linux», x86_64) in die ZIP für Linux-PCs.
- `live_flacker_test.py` – Test «Live-Bild flackert nicht» (Besitzer 20.12.2026, Teile 639zzi Kamerawahl, 639zzzl Lupe fitTools, 639zzj Live-Bild sauber).
- `live_sauber_test.py` – Test «Live-Bild sauber» (Teil 639zzj): Knöpfe und Kamera-Kacheln auf dem Live-Bild erst nach einem Tipp, 4 s.
- `live_spalte_test.py` – Test «Livebild als Spalte» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil B; Teil 639zzzzzzzzzzzzzzyc).
- `live_tipps_test.py` – Test «Gehtest & Tipps» weg von Live (Besitzer 30.11.2026).
- `lupe_test.py` – Test «🔍 Lupe» im Live-Bild (MoveEye Teil 639zzzl) – mit der Demo-Kamera, ohne echte Kamera und ohne echte Servos:
- `maggie_fein.py` – Maggie echter (Sim 3.113.0, Besitzer 20.12.2026): verfeinert das fertige Modell aus werkzeuge/maggie_modell.py.
- `maggie_fein_test.py` – Test «Maggie echter» (Sim 3.113.0): das Modell simulator3d/modelle/maggie_hund_glb.bin ist mit werkzeuge/maggie_fein.py
- `maggie_modell.py` – Maggie (Jack Russell) aus dem freien Hundemodell «ShibaInu» von Quaternius bauen (Simulator, Grafik ab «mittel»).
- `maggie_spiel_bilder.gd` – Bilder «Maggie und der Bergkristall» wie das erste Spiel (Besitzer 29.11.2026): Region Herbst, schlanker Bildschirm,
- `maggie_spiel_test.gd` – Test «Maggie und der Bergkristall wie das erste Spiel» (Besitzer 29.11.2026, 13:24; maggie_spiel.gd), echte Welt, ohne Bild:
- `maggie_zaun_test.gd` – «Maggie und der Bergkristall», Einstieg (Spielprüfung 22.12.2026, Fund M1): zwischen dem Start bei der Alp Tschuggen und
- `werkzeuge/markier_karte/` (Ordner)
- `markier_karte_test.py` – Test «📍 Markier-Karte» (MoveEye Teil 639zzzzm) – ohne echte Kamera:
- `maschinen_bilder.gd` – Bilder der Maschinen (Nr. sim-74) im Studio, unter Xvfb nach /tmp/ma_<art>.png: … -s maschinen_bilder.gd -- art art2
- `maschinen_orte_bilder.gd` – Bilder der Maschinen an ihrem Ort (Nr. sim-74) unter Xvfb nach /tmp/mo_<ort>_<nr>.png: … -- ort:art,art[:monat] …
- `maschinen_test.gd` – Maschinen und Geräte (Nr. sim-74): Netze (Masse, Grösse, Dreiecke), aufgestellt in jedem Ort, frei von Hindernissen, nicht auf dem
- `mehrstil_test.py` – Test «Mehr-Stil» (Teil 639zzzg): Zeilen statt Karten, eine Unterseite pro Thema, richtige Zustände.
- `meldungen_ankommen_test.py` – Test «Meldungen kommen auch bei schwachem Netz an» (MoveEye Teile 060, 100, 140) – ohne Internet, ohne Hardware.
- `menschen_ins_paket.sh` – Menschen-Paket in die Simulator-Pakete Windows und Linux (Besitzer 30.11.2026): legt simulator3d/pakete/menschen_v1.zip als
- `menschen_paket.py` – Menschen-Paket für den 3D-Simulator bauen («Figuren menschlicher», 01.11.2026): echte Körper aus MakeHuman (CC0).
- `menschen_paket_test.py` – Test: das Menschen-Paket liegt in den Simulator-Paketen Windows und Linux (Besitzer 30.11.2026).
- `menue_aus_test.py` – Test «Menüs, Variante A» (Besitzer 29.12.2026, Freigabe moveeye-1; Teil 639zzzg): Fach «Ausgeschaltet», kurz wenn aus, ein Zustand,
- `menue_faustregel_test.py` – MoveEye: Faustregel für die Menüs (Besitzer 06.12.2026, Entscheid C) - ohne Browser, nur Warnungen.
- `menue_fenster_aus_test.py` – Test «MoveEye aufräumen», Pi-Fenster wie die Webseite (Besitzer 30.12.2026, Freigabe moveeye-4; Teile 639zzzg, 639zzzzzzzzzzzzzy, 570).
- `menue_gruppen_test.py` – MoveEye: jeder Menüpunkt hat seine Gruppe (Menü-Umbau Web, Besitzer 06.12.2026, Entscheid 6) - ohne Browser.
- `menue_seiten_test.py` – Test «Menüs als Seiten» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil A; Teil 639zzzzzzzzzzzzzzyb).
- `mikrofon_info_test.py` – Test «Kein Mikrofon eingesteckt» (Teil 639zzzh): fehlt das Mikrofon, ist es ein grauer Hinweis, kein rotes Problem.
- `morse_fenster_test.py` – Test «Morse-Modus» im Pi-Fenster (Teil 639zzz, Schritt 2) - mit einem nachgebauten tkinter, läuft also auch ohne Bildschirm
- `morse_test.py` – Test und Prüfstand «Morse-Modus» (MoveEye Teil 639zzz) – ohne echte Kamera, ohne echte Lampe.
- `mover_fahrwerk_test.gd` – Test «Fahrwerk des Movers» (Wunsch des Besitzers 20.12.2026: geländegängig, 6 Ballonreifen an Wippen), ohne Bild:
- `werkzeuge/musik/` (Ordner)
- `musik_wahl_test.gd` – Test «Musik wählen, mit Radio» (Nr. sim-78, musik_wahl.gd): nie mit dem echten Internet, das Radio ist nachgestellt.
- `nachtsicht_test.py` – Test «🌙 Nachtsicht» – die Kachel schaltet die Nachtsicht wirklich aus (Fehler 3.86.1, iPhone, 13.11.2026).
- `nachtstart_test.py` – Test «Heute Nacht bewachen» mit Feuer und Nachtwetter (MoveEye Teil 639zzzzzzzzzzzzzzx, Besitzer 25.12.2026, 11:13 / 11:50, Codewort).
- `namen_sprache_test.py` – Test Eigennamen in der Spracherkennung (Teil 639zzzzk_blinki_namen) – ohne Netz, mit Ersatz-«whisper-cli».
- `netzkamera_loeschen_test.py` – Test «Netzwerk-Kamera löschen = überall weg» (Teil 639zzzzzzzzzzzzzn, Besitzer 20.12.2026).
- `neu_fenster_test.py` – Test Fenster «Neu in dieser Version» im Browser und im Pi-Fenster (Teile 137, 530, 550, 570; Besitzer 23.12.2026 15:24, Codewort).
- `neu_in_test.py` – Test «Neu in …» nach einem Update (Teil 137 + 584, MoveEye 4.97.1, Besitzer 15.12.2026 19:04, Codewort).
- `neu_sim_test.gd` – Test Fenster «Neu in dieser Version» im Simulator (news.gd, Sim 3.130.0; Besitzer 23.12.2026 15:24, Codewort; MoveEye: neu_fenster_test.py).
- `novnc_bauen.py` – noVNC für die Seite «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb) – holen, prüfen, zu EINEM Skript bündeln.
- `ntfy_themen_test.py` – Test ntfy-Themen (MoveEye Teil 635d, 060, 571a, 531a): Pushes nach Themen Alarm / Info / Gerät / Claude.
- `nur_v6_test.py` – Schutz «nur noch Gehäuse v6» (Besitzer 08./09.12.2026, ohne Browser): in den SICHTBAREN Texten der Werkstatt für v6 steht kein
- `orte_test.py` – MoveEye: Test «📌 Eigene Orte» auf der Offline-Karte (Teil 639zzzzo, mit 639zzx kt_parse und dem Digitalen Rucksack 639zzc).
- `werkzeuge/osm_pakete/` (Ordner)
- `packlisten_test.py` – Test «🎒 Packlisten» im Datentausch (Teil 639zzw) – ohne Kamera, ohne echten USB-Stick:
- `pad_lernen_bilder.gd` – Bilder von «Controller anlernen» und dem Testfenster (Nr. sim-71) unter Xvfb nach /tmp/pl_<name>.png.
- `pad_lernen_test.gd` – «Controller anlernen» (Nr. sim-71), echte Welt, ohne Gerät: ein nachgestellter Controller wie der Kanex (andere Tastennummern, kein Kreuz,
- `pad_ps5_test.gd` – Test «PS5-Standard» (Besitzer 29.11.2026, 18:10), ohne Bild, echte Welt, mit dem Controller im Browser (padmap.gd WEB,
- `pads_test.gd` – Test «Controller und SpaceMouse zusammen» (Nr. sim-45), echte Welt, ohne Bild, ohne Gerät:
- `padview_bild_test.gd` – Test «Bild für MoveEye ohne Bedienfeld» (Nr. sim-75): mit view.jpg?dock=1 darf keine Fläche aus dem Fenster kopiert werden, die das
- `pakete_test.py` – Test «📦 Pakete» (Teil 639zzzzzzzzzzzp): zentrale Liste aller optionalen Pakete, «Alle laden» / «Ausgewählte laden».
- `panorama_test.py` – Test «📸 Panorama / 360°-Foto» (Teil 639zzzzzzzzzzzzzf) – ohne Kamera und ohne Servos: MW_PANO_TEST=1 gibt dem Kopf eine
- `park_baeume_bilder.gd` – Bäume statt Kugeln (park_baeume.gd): Bilder, Bildzeit, Helligkeit und Umrisse, unter Xvfb aus simulator3d/:
- `park_baeume_test.gd` – Test Bäume statt Kugeln (park_baeume.gd, Nr. haeuser-3 Punkt 3), ohne Bild:
- `park_bilder.gd` – Bilder der Park-Dinge (Nr. haeuser-3, Punkt 7) im kleinen Studio, ohne den Simulator zu starten:
- `park_einbau_test.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): prüft park_einbau.gd im echten Simulator, ohne Bild:
- `park_test.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): prüft die Netze von park_*.gd, ohne Bild und ohne Simulator:
- `park_welt_bilder.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): Bilder in der echten Welt, alt und neu, am Tag, am Abend und mit Schnee:
- `pdf_einrichten_test.py` – Test «PDF lesen einrichten» (Teil 639zzzzzzzp): pdftotext / poppler-utils für Claude und «Vorlesen».
- `person_tempo_test.gd` – Test «Als Person gehen» und «schneller Mover» (Besitzer 13.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `pflanzen_schalter_test.gd` – CI: --fixed-fps 60
- `pi_asset.py` – Pi-Paket (Sim 3.57.0+, «Simulator intern», Teil 639zx) vom Release holen und prüfen - Schritt 3 nach dem Workflow
- `pi_auftraege_karte_test.py` – Test Karte «📨 Pi-Aufträge» auf der Entwickler-Seite (Teil 639zzzzzzzzzzy, Besitzer 15.12.2026 20:33) – ohne Netz.
- `pi_claude_install_test.py` – Test «⬇ Claude Code installieren» und die Suche nach `claude` (Teil 639zzzzzzzt_pi_claude).
- `pi_claude_test.py` – Test «Claude Code einrichten» + «Aufträge an den Pi-Claude» (Teil 639zzzzzzzt_pi_claude).
- `pi_dienst_test.py` – MoveEye als echter systemd-Dienst wie auf dem Pi des Besitzers (Benutzer-Dienst ~/.config/systemd/user/motionwatch.service,
- `pi_klopft_an.py` – Der Pi klopft an – meldet per ntfy (Thema «Claude»), wenn ein Chat auf den Besitzer wartet oder ein Problem hat.
- `pi_klopft_an_test.py` – Test für werkzeuge/pi_klopft_an.py («Der Pi klopft an», Aufträge 2026-12-29_pi-klopft-an und …-an-2).
- `pi_systemupdate_test.py` – Test «🔄 Pi-System aktualisieren» (Teil 639zzzzzzzzzzu): Betriebssystem-Pakete des Pi (apt) prüfen und installieren.
- `piper_stimmen.py` – Piper-Stimmen (MoveEye Teil 639zzb): die festen Werte (Revision, Grösse, Prüfsumme) in PIPER_VOICES prüfen und ergänzen.
- `piper_test.py` – Tests der Piper-Stimme (MoveEye Teil 639zzb) ohne Internet und ohne echte Stimme.
- `planer_test.gd` – Test «Aufstell-Planer: Weitwinkel» (Besitzer 23.12.2026), ohne Bild, echter Simulator:
- `platte_packen.py` – Druckplatte zusammenstellen (real-spezialteile, Besitzer 13.12.2026): Teile (STL, schon in Druck-Lage) auf das Bett des Bambu X2D
- `privatplatz_test.gd` – Test «Privatsphäre am Platz» und die neuen Einbruch-Abläufe (Wünsche Nr. 2 und 3, 07.11.2026), ohne Bild:
- `probebau.py` – Probe-Bau für Helfer (Pi-Aufträge): setzt quelle/ wie werkzeuge/bauen.py zusammen, schreibt aber NUR in einen eigenen Ordner
- `produktbilder_test.py` – Test «🖼 Produktseite: Bilder» (MoveEye Teil 639zzzze) – eigene Fotos statt der Beispielbilder der Gäste-Seite /info/.
- `protokoll_aeltere_test.py` – MoveEye: Protokoll (/log) – die neusten Zeilen, ältere hinter «Ältere anzeigen» (Teil 520; Besitzer 23.12.2026 12:55, 5.26.0).
- `protokoll_ruhe_test.py` – Test «ruhiges Protokoll» (Teil 190 / 410): keine Hin-und-her-Zeilen «Auto-tune: walk_frames 9 -> 8 -> 9» und «Wind: …».
- `protokoll_sprache.py` – Protokoll in der gewählten Sprache (Besitzer 22.12.2026): Texte der log_event-Aufrufe sammeln und mit der Tabelle vergleichen.
- `protokoll_sprache_test.py` – Test «Protokoll in deiner Sprache» (Teil 639zzzzzzzzzzzzzzp, Besitzer 22.12.2026) – ohne Netz, Temp-Ordner.
- `protokoll_wer_test.py` – Test Protokoll «wer hat wann was geändert» (MoveEye 4.97.0, Teil 639zzzzzzzzzzx, Besitzer 15.12.2026) – ohne Netz, Temp-Ordner.
- `ps5_bruecke_hp_check.py` – PS5-Brücke Linux - Kurzprüfung auf dem echten HP (Sim 3.110.0, Besitzer 20.12.2026).
- `ps5_bruecke_test.gd` – Test PS5-Brücke im Simulator (scripts/ps5_bruecke.gd, docs/PS5_Bruecke_Schnittstelle.md) - ohne Bild, ohne PS5, ohne Windows:
- `ps5_bruecke_test.py` – Test der PS5-Brücke (simulator3d/beilagen/ps5_bruecke/ps5_bruecke.py, Vertrag docs/PS5_Bruecke_Schnittstelle.md).
- `ps5_quellen_test.py` – Test «🎮 An PS5» aus dem Browser und dem Pi-Fenster (MoveEye Teil 639zzzzzzzzxq, Besitzer 20.12.2026) – an der gebauten Datei, im Prozess.
- `puls_test.py` – Test «Puls»: Linie unter der Versionsnummer und Punkt bei LIVE (Teile 510 / 530, Besitzer 26. / 27.12.2026).
- `push_live_test.py` – Test Push-Knopf «📷 Live öffnen» (MoveEye Teil 639zzzzb) – ohne Netz (urlopen / webpush_send ersetzt), ohne Hardware.
- `push_pause_test.py` – Test «Mitteilungen pausieren» (MoveEye Teil 639zzzzp) – ohne echtes Netz, ohne Hardware, nur mit Temp-Ordnern.
- `qr_karten_test.py` – Test «▦ QR-Befehls-Karten» (MoveEye Teil 639zzp) – ohne echte Kamera:
- `qr_knoepfe_test.py` – Test: die zwei Knöpfe «QR-Code zeigen» in den Einstellungen (Push-Adresse, Adresse für Links) sind bei JEDEM Aufruf da (Teil 587).
- `radio_seite_test.py` – Mini-Seite «Radio Pilatus» (radio/index.html) im Browser prüfen, ohne echtes Internet: Sender, Verzeichnis und der MoveEye-Stand
- `radio_test.py` – Test «📻 Radio» (MoveEye Teil 639zzzzd) – ohne das echte Internet, ohne Lautsprecher.
- `rechte_schutz_test.py` – Test «Rechte und Schutz» (Korrekturen der Prüfung vom 10.11.2026; Teile 040, 135, 130, 030, 550, 586, 639zzk).
- `release.py` – Veröffentlichen – der EINZIGE Weg für jede Spur (📷 MoveEye, 🎮 Sim, 🧩 Gehäuse). Besitzer 09.12.2026 17:30: «Veröffentlichen
- `release_pruefen.py` – Tor vor dem Push auf main (Übergaben Nr 11 / 12 / 13, docs/Uebergaben_Pruefung.md) – ersetzt die Prüfungen, die bisher nur in
- `release_skript_test.py` – Test für werkzeuge/release.py (Veröffentlichen nur über das Release-Skript, Besitzer 09.12.2026 17:30) – ohne Netz.
- `roboter23_test.gd` – CI: --fixed-fps 60
- `roboter4_test.gd` – Test «Roboter-Labor, 4 Segmente» (Besitzer 22.11.2026 21:33): die zweite Variante neben der mit 8 Segmenten. Ohne Bild.
- `roboter_autopower_test.gd` – CI: --fixed-fps 120
- `roboter_fahrzeug_aussehen_bilder.gd` – Bilder von Quad und Mover allein (Aussehen, Besitzer 22.12.2026), ohne Labor: kleine Welt mit Boden und Fels, eigene SubViewport.
- `roboter_fahrzeug_aussehen_test.gd` – CI: --fixed-fps 60
- `roboter_fahrzeug_bilder.gd` – Bilder der Fahrzeuge im Roboter-Labor (Quad, Mover; Besitzer 21.12.2026 Nr. 46) und Rechenzeit je Bild - mit Bild (Xvfb), nur
- `roboter_fahrzeug_hoehle_test.gd` – CI: --fixed-fps 60
- `roboter_fahrzeug_koennen_test.gd` – CI: --fixed-fps 120
- `roboter_fahrzeug_steuerung_test.gd` – CI: --fixed-fps 60
- `roboter_fahrzeug_test.gd` – CI: --fixed-fps 60
- `roboter_feedback_test.gd` – Test «Feedback im Roboter-Labor» (Besitzer 29.11.2026, roboter_feedback.gd): die eigene Labor-Seite (labor.tscn) mit dem
- `roboter_ki_gang_basis.gd` – Gemeinsamer Teil der Tests «Gang-KI» im Roboter-Labor (roboter_ki_gang.gd: Stufe 1 Sehen + Stufe 2 Setzen). Ohne Bild.
- `roboter_ki_gang_strecken_test.gd` – Test «Gang-KI» – der 8er auf Rampe 15° und Kies (gemeinsamer Teil: roboter_ki_gang_basis.gd, dort die ganze Liste). Ohne Bild.
- `roboter_ki_gang_test.gd` – Test «Gang-KI» – Sehen, Schnittstelle für Stufe 3, 8er an der Stufe 6 cm und an der Lücke 15 cm (gemeinsamer Teil: roboter_ki_gang_basis.gd, dort die ganze Lis…
- `roboter_ki_gang_varianten_test.gd` – Test «Gang-KI» – 6 und 4 Segmente an der Stufe 6 cm (gemeinsamer Teil: roboter_ki_gang_basis.gd, dort die ganze Liste). Ohne Bild.
- `roboter_ki_lernen_test.gd` – Test «Gang-KI lernen» (roboter_ki_lernen.gd, Stufe 3). Ohne Bild. Geprüft:
- `roboter_klassisch_test.gd` – Test «Roboter-Labor, klassische Laufroboter» (Besitzer 28.11.2026 14:40): Vierbeiner und Sechsbeiner. Ohne Bild.
- `roboter_kraft_test.gd` – CI: --fixed-fps 120
- `roboter_menue_test.gd` – CI: --fixed-fps 120
- `roboter_pro_strecken_test.gd` – CI: --fixed-fps 120
- `roboter_pro_test.gd` – CI: --fixed-fps 120
- `roboter_ring_oeffnen_test.gd` – Test «Roboter-Labor: Ring öffnen» (Besitzer 28.11.2026: «Gerade» brachte den Roboter nicht aus dem Ring, er kämpfte gegen
- `roboter_robi_aufstehen_test.gd` – CI: --fixed-fps 120
- `roboter_robi_bilder.gd` – Bilder von Robi allein (Aussehen, freigegeben, Nr. robi-1), ohne Labor: kleine Welt mit Boden, eigene SubViewport, echte Physik.
- `roboter_robi_hoehle_test.gd` – CI: --fixed-fps 60
- `roboter_robi_kunst_suchlauf.gd` – CI: --fixed-fps 120
- `roboter_robi_kunst_test.gd` – CI: --fixed-fps 120
- `roboter_robi_labor_flott_test.gd` – CI: --fixed-fps 120
- `roboter_robi_labor_kunst_test.gd` – CI: --fixed-fps 120
- `roboter_robi_labor_test.gd` – CI: --fixed-fps 120
- `roboter_robi_rennen_test.gd` – CI: --fixed-fps 120
- `roboter_robi_sprung_test.gd` – CI: --fixed-fps 120
- `roboter_robi_suchlauf.gd` – CI: --fixed-fps 120
- `roboter_robi_test.gd` – CI: --fixed-fps 120
- `roboter_robi_zieher_test.gd` – CI: --fixed-fps 120
- `roboter_sechs_klettern_test.gd` – CI: --fixed-fps 120
- `roboter_segment_koennen_test.gd` – CI: --fixed-fps 120
- `roboter_steuerung_test.gd` – Test «Roboter-Labor: Steuerung und Körper verschieben» (roboter_steuerung.gd, Besitzer 28.11.2026). Ohne Bild. Geprüft:
- `roboter_test.gd` – Test «Roboter-Labor» (roboter_labor.gd, roboter_modell.gd, roboter_bewegung.gd): der Segment-Roboter des Besitzers in
- `roboter_wagen_aufbau_bilder.gd` – Bilder «Wanderwagen: Zelt, Licht, Mast» (Nr. robi-4, Punkte 3 bis 5), mit Bild (Xvfb), eigene kleine Welt ohne Labor-Fenster:
- `roboter_wagen_aufbau_test.gd` – CI: --fixed-fps 60
- `roboter_wagen_fahren_bilder.gd` – Bilder vom Wanderwagen, Schritt 2 (Mitfahren, Zugbügel, Umbau), kleine Welt ohne Labor, echte Physik:
- `roboter_wagen_fahren_test.gd` – CI: --fixed-fps 120
- `roboter_wagen_hoehle_test.gd` – CI: --fixed-fps 60
- `roboter_wagen_labor_bilder.gd` – Bilder vom Wanderwagen im echten Labor (Nr. robi-4): Bedienfeld in Handy- und Laptop-Breite, zwei Fahrten. Nur das Labor (labor.tscn):
- `roboter_wagen_labor_test.gd` – CI: --fixed-fps 60
- `roboter_wagen_schlucht_test.gd` – CI: --fixed-fps 60
- `roboter_wagen_test.gd` – CI: --fixed-fps 60
- `roboter_web_browser_test.py` – Test «Roboter-Labor im Browser» (Besitzer 28.11.2026): das Paket roboter-web.zip (Vorlage «Roboter-Labor Web»,
- `roboter_web_test.gd` – Test «Roboter-Labor im Browser» (Besitzer 28.11.2026): die Hauptszene der kleinen Web-Ausgabe (labor.tscn, labor_web.gd,
- `rollen_gleich_test.py` – Rollen gleich (Phase 2, P8e, 11.12.2026): die Rechte der Benutzer mit Rolle über die Liste ROLE_HOOKS (Teil 040) statt
- `routen_gleich_test.py` – Test «Routen über eine Liste statt Hüllen» (4.72.0, Phase 2 P8a, Teile 550 / 552 / spätere): die Flask-Tabelle (url_map)
- `rucksack_io_test.py` – Test «🎒 Rucksack bei Import/Export» (Teil 639zzzzr):
- `rucksack_smb_test.py` – Test «Digitaler Rucksack im Netzwerk» (Teil 639zzzn) – ohne echte Installation, ohne echtes sudo:
- `rucksack_test.py` – Test «Digitaler Rucksack» (Teil 639zzy): der Bereich «Datentausch» heisst überall neu – in allen fünf Sprachen.
- `ruhebild_start_bauen.py` – Ruhebild (MoveEye 639y): das Startbild des Simulators (simulator3d/ruhebild_start.png, project.godot
- `ruhemodus_test.py` – Test «😴 Ruhemodus» (MoveEye Teil 639zzzzzzzzzzr + 390 rest_tick) – an der gebauten Datei, in einem eigenen Temp-Datenordner.
- `ruhig_start_test.gd` – Test «Liste und Ruhig ab Werk» (Nr. sim-61), echter Simulator, ohne Bild:
- `ruhig_zeigen_test.py` – Test MoveEye 5.1.1: Seiten ruhig zeigen (Teil 639zzzzzzzzzzz, Besitzer 17.12.2026 13:44).
- `ruhige_anzeige_test.py` – Test «Ruhige Anzeige» (MoveEye 5.12.0, Besitzer 20.12.2026): mit dem Simulator schwankten die Chips oben und die
- `schach_fern_test.py` – Test «Schach zu zweit mit je einem Handy» (MoveEye Teil 639zzr + games/schach/fern.js).
- `schliessen_alle_test.py` – Schliessen-Knopf überall (Besitzer 05.12.2026): am Handy läuft MoveEye oft in einem Vollbild-Browser OHNE Zurück-Taste.
- `schliessen_test.py` – Test «jede Seite hat einen Weg zurück» (Besitzer 15.11.2026: «Fenster, das ich nicht mehr zukriege»).
- `schlucht_bilder.gd` – Vergleichsbilder Kapitel 2, 4 und 5 (schlucht_optik.gd): jede Stelle «vorher» und «nachher» im gleichen Lauf (die Optik wird ab- und
- `schlucht_bilder_hp.py` – Vergleichsbilder vorher / nachher für Kapitel 2, 4 und 5 (schlucht_bilder.gd) über den HP-Testweg, eine Zeile in hp_test.txt je Lauf:
- `schnee_bilder.gd` – Tiefer Schnee (schnee.gd): Bilder vorher / nachher, unter Xvfb aus simulator3d/:
- `schnee_dinge_bilder.gd` – Schnee auf Pflanzen, Zelten und festen Dingen (schnee_dinge.gd, Nr. haeuser-3): Bilder ohne / mit, unter Xvfb aus simulator3d/:
- `schnee_dinge_test.gd` – Test: Schnee auf Pflanzen, Zelten und festen Dingen (schnee_dinge.gd, schnee_ding.gdshader, dreizehn Pflanzen- und Zelt-Shader).
- `schnee_test.gd` – Test: tiefer Schnee (schnee.gd).
- `schriftzug_erzeugen.py` – –
- `seiten_gleich_test.py` – Seiten gleich (Phase 2, P8b, 11.12.2026): render_page über die Liste PAGE_FILTERS statt über ~40 Hüllen.
- `seiten_inhalt_test.gd` – Nr. sim-63 «Menüs als Seiten», was auf den Seiten steht (seiten_inhalt.gd):
- `seiten_tempo_test.py` – Test Seiten-Tempo (Besitzer 18.12.2026 19:10): /settings und /protect schneller sichtbar, Verhalten gleich.
- `seiten_test.gd` – Nr. sim-63 «Menüs als Seiten», Rahmen (scripts/seiten.gd): jede Karte und jeder Teil geht als eigene Seite auf und kommt an denselben
- `seiten_umfeld_test.gd` – Nr. sim-63 «Menüs als Seiten», Umfeld: Schnellzugriff auf eigener Seite (quick.gd), Rundgang (tour.gd), Sprünge aus «Neu in …» und «Mehr»,
- `seitenstreifen_test.py` – Test «Seitenstreifen im Vollbild» (Teil 639zzzzzzzzzzzzzzs, Besitzer 23.12.2026, docs/seitenstreifen/AUFTRAG.md).
- `selbsttest_ordner_test.py` – Test «Selbsttest mit eigenem Datenordner» (4.71.0, Phase 2 P5, Teile 010 / 390): `--self-test` schreibt nie in die
- `servo270_test.py` – Test Schwenk-Servo 270° (MoveEye, Einstellung pan_servo_range = 270): alles rechnet mit ±135° statt ±90°.
- `servo_typ_test.py` – Test Servo-Typ pro Achse (MoveEye 4.89.0, Teil 639zzzzzzzzzzv): MG90S / SG90 180° (Standard, wie bisher), FeeTech FT90M 280°
- `sicherheit_karte_test.py` – Test «Karte Sicherheit» (Einstellungen → Sicherheit): Passwort, Benutzer, App-Schlüssel, Sicherheits-Check.
- `sicherheit_klappen_fenster_test.py` – Test «Passwort & Benutzer» einklappbar im Pi-Fenster (Tkinter; Teil 573 + 570, MoveEye 4.95.1).
- `sicherheit_klappen_test.py` – Test «Passwort & Benutzer» einklappbar (Teil 639wh + 573 / 547 / 530; real-benutzer-klappen 15.12.2026).
- `sicherung_test.gd` – Test «Sicherung im Simulator» (System → Sicherung, scripts/sicherung.gd) - ohne Bild, ohne Welt:
- `sigterm_test.py` – Test «systemctl stop = Exit-Code 0» (4.20.1, Teil 010 / 640): MoveEye endet auf SIGTERM sauber mit 0 – auch während es
- `sim_anhang.py` – Simulator-Anhang: Windows- und Linux-Paket des Simulators als Release-Asset (ab der Version NACH Sim 3.67.2) holen und
- `sim_anhang_test.gd` – Test ohne Bild für den Simulator-Anhang (update.gd, Sim 3.67.2): Windows- und Linux-Paket als Release-Asset.
- `sim_anhang_test.py` – Simulator-Anhang, MoveEye-Seite (/sim): Windows- und Linux-Paket des Simulators als Release-Asset («sim.anhang» in der
- `sim_ansicht_test.py` – Test «Sim-Ansicht der Live-Seite, einfach und gross» (Teil 639zt; Besitzer 30.12.2026, Nr. moveeye-7, Teil A).
- `sim_drei_wuensche_test.gd` – Drei Wünsche des Besitzers (02.12.2026):
- `sim_einst_karten_test.gd` – Sim 3.106.0: die Karten des Bedienfelds im Stil der Einstellungs-Karten von MoveEye 4.97.1 (Besitzer 15.12.2026, Codewort 21:28:
- `sim_fenster_handy_test.gd` – Test «Handy-Modus und Fenster» (Besitzer 15.11.2026): der echte Simulator in 390 × 844 Punkten (Handy hoch) oder 844 × 390
- `sim_intern_test.py` – Test «Simulator intern» (MoveEye Teil 639zx) mit einem gefälschten Pi-Paket - ohne echten Simulator, ohne Pi.
- `sim_kacheln_k1_test.gd` – Nr. sim-35, Block 1 und 2: Stil «Kacheln» für die Blätter am Handy (Szene, Tageszeit, Besuch, Schutz), Karte / Gerät / Kamera gross, die
- `sim_kacheln_k2_test.gd` – Nr. sim-35: Stil «Kacheln» in Vorlagen, Gegenstände, Karte (Ort wählen), Aufstellen, Prüfstand, Spiel-Assistent, Entdeckungsbuch, Spielstände.
- `sim_kacheln_k3_test.gd` – Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35): Pausenmenüs der Spiele, Fundbuch, Figur, Rucksack mit Tagestouren · Werkstatt,
- `sim_kacheln_k3b_test.gd` – Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35), Teil «K3b»: Roboter-Labor, Figur gestalten, Rucksack, Tagestouren.
- `sim_kacheln_k3c_test.gd` – Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35), Teil «K3c»: Pausenmenüs (Spiel am PC, Maggie, Hospiz, Karte des Grossvaters), Fundbuch.
- `sim_kaestchen_test.gd` – Keine leeren Kästchen auf Rechnern ohne Emoji-Schrift (Linux). Geprüft wird nur gegen die eigenen Schriften des Simulators (Open Sans
- `sim_kamera_zurueck_test.py` – Test «Simulator aus – die echte Kamera kommt zurück» (Teile 340 sim_set, 440 Zusatzkameras, 210 open_source).
- `sim_linien_test.py` – Test «zwei Simulator-Linien mit eigenem Code» (Besitzer 22.12.2026, Teile 180 / 639zzzzzzzzzzzzzh) gegen ein LAUFENDES MoveEye.
- `sim_manifest_test.py` – Drei Spuren: MoveEye nimmt einen Simulator, dessen Prüfsumme NUR im signierten Block «sim» von versions.json steht.
- `sim_mini_test.gd` – Test «Mini-Kästchen» (mini.gd, Fehler des Besitzers 29.11.2026, Sim 3.83.0, Windows): verkleinert im Roboter-Labor ragte
- `sim_pflanzen_test.gd` – CI: --fixed-fps 60
- `sim_push_ruhe_test.py` – Test «Simulator verbinden ist kein Stromausfall» (4.17.1, Teil 639zzzzq + 100 BatteryMonitor.tick).
- `sim_schutzanzeige_test.gd` – Test «Schutz-Anzeige im Handy-Modus» (Besitzer 24.12.2026: «● Aus» lag über «Tageszeit» in der Leiste): der echte Simulator in
- `sim_servo_typ_test.gd` – Test «Servo-Typ pro Achse» im Simulator (Sim 3.101.0, wie MoveEye 4.89.0 Teil 639zzzzzzzzzzv) – ohne Bild, mit Ersatz-Hauptszene.
- `sim_spielen_test.py` – Test «Spielen in der Sim-Ansicht mit dem Controller» (Teile 639zt, 639zzzzzzzzxr; Besitzer 30.12.2026, Nr. moveeye-7, Teil B).
- `sim_sprache_test.gd` – Test der Simulator-Sprachen (i18n.gd): Übersetzungen, Fallbacks, Platzhalter, Wahl / MoveEye-Sprache.
- `sim_stil_test.gd` – Sim 3.118.0: Stil «Klassisch / Apple» im Simulator (wie MoveEye Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026).
- `sim_striche_test.py` – Keine «draw_line» im Simulator. Nachgewiesen (25.12.2026): in der laufenden App fehlten auf dem Simulator-PC (Intel HD 4600, Mesa)
- `sim_texte.py` – Sim-Texte: die sichtbaren deutschen Texte des 3D-Simulators für die Übersetzung sammeln (Sprachen Phase 1, 30.10.2026).
- `sim_wahl_test.py` – Test «Simulator von Hand gewählt» und «Freigeben» (MoveEye Teil 639zzzzzzzzzzzzzg, Besitzer 20.12.2026) – ohne echten Simulator.
- `sim_web_handy_test.py` – Test «Browser-Demo auf dem Handy» (Besitzer 15.11.2026): ein fertiger Godot-Web-Export des Simulators in Chromium
- `sim_web_paket.py` – Simulator im Browser: aus dem Godot-Web-Export (Vorlage «Web», 8 Dateien) das Paket sim-web.zip für den Release sim-X.Y.Z.
- `sim_web_sandbox.py` – Simulator im Browser: Godot-4.3-Web-Export auch in einer Sandbox ohne «allow-same-origin» lauffähig machen.
- `sim_web_sandbox_test.py` – Test für sim_web_sandbox.py (ohne Godot-Export, ohne Browser; Node nur wenn vorhanden):
- `sim_web_speicher.py` – Simulator im Browser: Grafikspeicher auf iPhone / iPad (Besitzer 23.11.2026, iPad Pro 12.9": beim Laden «WebGL context
- `sim_web_speicher_test.py` – Test für sim_web_speicher.py (Grafikspeicher iPhone / iPad, Besitzer 23.11.2026: iPad Pro 12.9" «WebGL context lost»):
- `smalltv_test.py` – Test des Zusatz-Bildschirms SmallTV (MoveEye Teil 552) gegen den virtuellen SmallTV des 3D-Simulators (ab 3D-4.19).
- `spacemouse_test.gd` – Test «SpaceMouse» im Simulator (scripts/spacemouse.gd, Nr. sim-39), echte Welt, ohne Bild, ohne Gerät:
- `spacemouse_test.py` – Test des SpaceMouse-Hilfsprogramms (simulator3d/beilagen/spacemouse/spacemouse.py) mit nachgeahmtem Gerät, nur 127.0.0.1:
- `sparmodus_test.gd` – Test Paket Linux (ohne Bild): Sparmodus für schwache PCs (quality.gd weak_pc), das Update-Paket für Linux in
- `spiel_einbauen.py` – Ein eigenes Spiel aus einem Ordner (z. B. games/wasnun/) in die Spielesammlung (GAMES_PKG in quelle/320_spielecke.py) einbauen.
- `spiel_kamera_test.gd` – Kameraführung der Spielfigur in «Die Karte des Grossvaters» (Besitzer 22.12.2026, Paket C: «Kein Springen an der Tür, kein
- `spiel_pause_test.gd` – CI: --fixed-fps 60
- `spiele_ordnen_test.py` – MoveEye: Test «Spiele unter Mehr aufgeräumt» (Teil 639zzo) – im Browser (Playwright, Handy-Breite und PC).
- `spiele_test.py` – Test der Spielesammlung (GAMES_PKG in quelle/320_spielecke.py, ab GS-1.4):
- `spiele_web_paket.py` – Spiele der Homepage (Ordner Spiele/ auf dem Webspace) -> games/MoveEye_Spiele_Web_GS1_NN.zip
- `spiele_web_test.py` – Test der Spiele auf der Homepage (Spiele/, games/MoveEye_Spiele_Web_GS1_NN.zip aus werkzeuge/spiele_web_paket.py).
- `spielton_bauen.py` – Spielton bauen (Besitzer 01.11.2026: «Ton in den Spielen»).
- `spielton_test.gd` – Test «Spielton» (klang.gd) ohne Bild, mit der echten Welt (main.tscn):
- `sprache_handy_test.py` – Test Vorlesen am Handy (iPhone / Safari) und «Jetzt am Gerät zuhören (Test)» ohne Popup – Besitzer 03.12.2026 (MoveEye 4.37.0).
- `sprachen_tour_test.py` – Test «Sprachen-Rundgang» (Teil 639zzm): Französisch, Italienisch und Romanisch am Handy.
- `spurlos_fern_test.py` – Test «Spurlos» mit mehreren Handys und Monitor (MoveEye Teil 639zzrb + games/spurlos/), immer gegen die ECHTE Vermittlung.
- `stand.py` – Zeiten für den «St»: gemessen statt geschätzt (Besitzer 23.12.2026: «Zeiten im St rechnet ein Skript»).
- `start_hell_test.gd` – CI: --fixed-fps 60
- `start_sicher_test.py` – Test «Start nach Stromausfall» (Teile 010, 040, 390, 578, 120, 140) – das echte Programm mit eigenem Ordner, eigenem Port und einem
- `startbild_bilder.gd` – Die zwei Bilder des Startbildschirms «Zwei Welten» (Nr. sim-70), aufgenommen in der Landschaft des Simulators (Bergtal):
- `startbild_bilder_fertig.py` – Die zwei Aufnahmen von startbild_bilder.gd fertig machen (Nr. sim-70): Schatten etwas heller, die Nacht blau statt schwarz, als WebP
- `startbild_bilder_hp.py` – Bilder für den Startbildschirm «Zwei Welten» (startbild_bilder.gd, Nr. sim-70) über den HP-Testweg (docs/regeln/Testen_CI.md),
- `startbilder_test.py` – Test «🏞 Startseite: Bilder» (MoveEye Teil 639zzzzf) – eigene Fotos für die Startseite der Homepage, gegen einen falschen
- `state_haenger_test.py` – /api/state darf nie hängen (5.23.0, Teile 550 / 020): Funktionen, die /api/state ruft, schreiben ins Protokoll, und
- `statusbox_test.py` – Status-Anzeige am Pi-Bildschirm und Web-Wächter (Teil 639zzzzzzzs, 145, 550; Besitzer 01.12.2026: «zwei- bis dreimal über den
- `stego_test.py` – Test «🔏 Botschaft im Bild» (Steganographie, Teil 639zzzzc + Modul funk/stego.js).
- `stil_apple_test.py` – Test «Stil Klassisch / Liste» (Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026; der Stil «Apple» heisst sichtbar «Liste», Besitzer
- `stil_kacheln_test.py` – Test Stil «Kacheln» der Webseite (Teil 639zzzzzzzzzzzzzv, Besitzer 25.12.2026, Vorlage F; Paket 1: Hauptseiten mit Reitern).
- `stille_fehler_test.py` – Stille Fehler (5.23.0): `except …: pass` / `continue` in quelle/ (auch im Programmtext der Zusatz-ZIP, …_PY).
- `werkzeuge/stimmen/` (Ordner)
- `story_figuren_test.gd` – Test «Story-Figuren behalten ihr Aussehen» (Integrator 30.11.2026), ohne Bild, mit der echten Welt (main.tscn):
- `story_karten_test.gd` – Test «Karten der Geschichten» (Besitzer 02.11.2026) ohne Bild, mit der echten Welt (main.tscn):
- `swisstopo_karte_test.py` – MoveEye: Test der «swisstopo-Karte» (Idee 32, Teil 639zzq, werkzeuge/karten/swisstopo.py).
- `symbole_tk.py` – Die Linien-Symbole des Kopfs (Teil 639zzzc, MWI) für das Pi-Fenster: Tk kann kein SVG zeichnen - darum Alpha-Masken
- `tablet_test.gd` – Nr. sim-64 und sim-65, Schalter «Tablet» (scripts/tablet.gd): grösser, breiter Balken, hohe Zeilen, Wischen über Fläche, Knopf und Regler,
- `tal_optik_test.gd` – Landschaft der Kapitel 1 und 3 (tal_optik.gd) ist NUR das Bild und nur der Blick des Spielers, ohne Bild geprüft:
- `tasten_frei_test.py` – Test «Weitere Tasten» (MoveEye Teil 639zzzzzzzzzzt, 163a, 599c) – mit einem erfundenen gpiozero, nie mit echter Hardware.
- `tasten_test.gd` – Test ohne Bild: Tasten statt Mausrad (simulator3d/scripts/tasten.gd, Touchpad ohne Scrollfunktion).
- `tausch_test.py` – Test «📁 Datentausch» (Teil 639zzc) – ohne Kamera, ohne echten USB-Stick:
- `teilen_sperre_test.py` – Teilen nur mit verpixelten Gesichtern (5.23.0, Teile 375 / 370 / 550, Besitzer 22.12.2026), über echte Webabfragen
- `terminal_test.py` – Test «💻 Terminal» (Teil 639zzzzzzzzzzzzze) – ohne Kamera, ohne Cloud:
- `werkzeuge/test_runner/` (Ordner)
- `werkzeuge/testdaten/` (Ordner)
- `testkanal_test.gd` – Test ohne Bild für den Testkanal (testkanal.gd, 21.11.2026): ein kleiner HTTP-Server hier steht für GitHub
- `testrechner_stand.py` – Stand der Testrechner für das Büro (Nr. sim-54): eine kleine Datei je Gerät auf dem Zweig «testrechner-stand».
- `testversion_test.py` – «Testversion» (Teil 639zzzzzzzu) mit echten Prozessen: neben dem echten MoveEye und «Auf Testversion wechseln» mit Rückweg.
- `textpaare_gleich_test.py` – Textpaare gleich (Phase 2, P8d, 11.12.2026): die Auswahl-Paare der Text-Einstellungen (enum) über die Listen
- `texturen_bauen.py` – Foto-Texturen für den 3D-Simulator (Bergtal) aufbereiten – Texturen aus eigenen Fotos von Elektro.
- `werkzeuge/three/` (Ordner)
- `tier_bilder.gd` – Tiere (haeuser-3, Punkt 5): Probebilder der Tier-Modelle, unter Xvfb aus simulator3d/. Baut nichts in die Welten ein.
- `tier_fps.sh` – Bilder/s mit Tieren (Flora Paket 3) auf dem HP: Normal und Hoch, je mit den Grundformen (MW_TIERE=alt) und den Modellen
- `tier_hof.py` – Kuh, Pferd, Schaf, Ziege, Steinbock, Gämse und Luchs für den Simulator (haeuser-3, Punkt 5), feiner als tier_modelle.py.
- `tier_hof_test.gd` – Test: Kuh, Pferd, Schaf, Ziege, Steinbock, Gämse, Luchs als Modell (haeuser-3, Punkt 5, 02.01.2027; tier_modell.gd, tier_stehend.gd).
- `tier_ir_bilder.gd` – Sieht MoveEye die Tiere von haeuser-3 nachts mit Infrarot so hell wie die Grundformen? Misst je Art und Farbschlag die mittlere
- `tier_modelle.py` – Tier-Modelle mit Skelett und Bewegungen für den Simulator («Flora und Fauna»; Paket 3 «Tiere echt»).
- `tier_packen_test.gd` – Test: die zehn Tier-Dateien modelle/<art>_glb.bin liegen mit gzip gepackt im Paket (haeuser-3, 01.01.2027), der Inhalt ist
- `tier_welt_bilder.gd` – Tiere von haeuser-3 in den echten Welten: Bilder _alt / _neu (MW_HOFTIERE=alt) und Bildzeit, unter Xvfb aus simulator3d/:
- `tipps_ausblenden_test.py` – Test «Tipps & Tricks ausblenden» (Besitzer 07.12.2026).
- `ton_ausgang_test.gd` – Test «Ton hörbar» (Nr. sim-61), ohne Bild und ohne Soundkarte (der Ersatz-Treiber mischt mit, gemessen wird auf «Master»):
- `tote_links_test.py` – Tote Links (Besitzer 29.11.2026: «Bei MoveEye führen viele Klicks ins Leere, seit die Menüs umgestellt wurden»).
- `touren_test.py` – MoveEye: Test «🥾 Touren» auf der Offline-Karte (Teil 639zzx, werkzeuge/karten/hoehe.py).
- `trailer_aufnehmen.sh` – Trailer der Geschichten als Videodatei (MP4, H.264) aufnehmen – Besitzer 31.10.2026, Simulator: scripts/trailer.gd.
- `trailer_test.gd` – Test der Trailer (trailer.gd, trailer_buehne.gd, trailer_ton.gd) ohne Bild und ohne Welt:
- `transportmodus_test.py` – Test «🧳 Transportmodus» (Teil 639zzzt, Planer 072, Hardware 080, Aufnahme 410).
- `tresor_oeffnen.py` – Den Tresor von MoveEye ohne MoveEye öffnen (Notfall-Werkzeug zur Sicherungsdatei moveeye_tresor_….tar).
- `tresor_test.py` – Test «🔐 Tresor» im Digitalen Rucksack (Teile 639zzzzzzzzzzzzzma / mb / mc, Besitzer 24.12.2026 00:17).
- `trinkwasser_test.py` – MoveEye: Test der OSM-Pakete «💧 Trinkwasser» und «🏕 Draussen» (Teil 639zzzzzwt, werkzeuge/osm_pakete/paket.py).
- `tunnel_anzeige_test.gd` – Sim 3.118.1: Karte «Verbindung» meldet beim Tunnel erst grün, wenn MoveEye wirklich Kopf-Daten schickt (Besitzer 22.12.2026).
- `ueber_moveeye_test.py` – Test «Über MoveEye» (Teil 584 + 622, MoveEye 4.97.1, Besitzer 15.12.2026 18:36, Codewort).
- `uebergabe_test.py` – Übergaben («Handshakes») – Tests, die je eine Schwachstelle nachstellen (Auftrag des Besitzers 07.12.2026,
- `ui_bausteine_test.py` – Test «Bausteine der Unterseiten» (Teil 639zzzzzzzzzzzzzva, Besitzer 23.12.2026): eine Musterseite mit jedem Baustein.
- `ui_gemeinsam_test.gd` – Test der gemeinsamen Menü-Datei im Simulator (P1, ohne Bild): res://ui_gemeinsam.json gegen main.gd (Gruppen, IDs,
- `umzuege_gleich_test.py` – Umzüge gleich (Phase 2, P8c, 11.12.2026): die Umzüge alter Einstellungen über die Liste CFG_MIGRATIONS statt über
- `untermenues_wie_radio_test.py` – Alle Untermenüs wie Radio (Besitzer 09.12.2026): EINE Hülle für jedes Untermenü im Web.
- `untersuchen_test.py` – Test «🔍 Untersuchen» (MoveEye Teil 639zze) – ohne Kamera, ohne echte Modelle:
- `unterwegs_reihenfolge_test.py` – Test «Unterwegs» ordnen und Symbole 🎒 / 📋 (Teil 639zzzzzzzzzzzzzu, 639zzzb; Besitzer 20.12.2026).
- `update_neustart_test.py` – Update und Neustart: kommt die Webseite nach dem Update wieder? (Besitzer 13.11.2026: «Seit den letzten zwei Updates ist
- `update_uebergang_test.py` – Übergangs-Test: ein Gerät mit einer alten MoveEye holt die neue Version über eine lokale HTTPS-Update-Quelle
- `werkzeuge/usb_installer/` (Ordner)
- `verbindung_test.py` – Test «Verbindung» (MoveEye Teil 639zzzzzzzzzzzzzzx, Besitzer 25.12.2026) – mit erfundenem nmcli / iw / ip, nie mit dem echten Netz.
- `verlauf_zeitraffer_test.py` – Test «Verlauf: Zeitraffer-Videos getrennt» (4.17.1, Wunsch des Besitzers): im Filter «Zeitraffer» standen die Videos
- `versionen.py` – Versionsnummern der drei Spuren: 📷 MoveEye, 🎮 MoveEye Sim, 🧩 Gehäuse (Drei Spuren, Entscheid des Besitzers 03.11.2026).
- `versionen_spuren_test.py` – Drei Spuren: «versionen.py --pruefen» in einem kleinen Ersatz-Repository (git, nur die Dateien mit Nummern, falsche ZIPs).
- `versionshinweis_test.gd` – Test ohne Bild für den Versionshinweis (abgleich.gd, 3.44.2): Platz unten rechts im 3D-Bild bei 1920×1080 mit offenem
- `versteck_test.py` – Test «🔏 Verstecktes im Kanal» (Digitaler Rucksack, Teil 639zzzzzzzzzzzzzm_rucksack_versteck, Besitzer 22.12.2026).
- `videos_holen_test.py` – Test «🎬 Videos von GitHub» (Teil 639zzzzzzzzv): fertige Videos aus dem Repository Videos in den Rucksack «Nur für mich».
- `view_fps_test.gd` – Test «Flüssigeres Bild für MoveEye» (Nr. sim-75, Punkt 12): /view.jpg?fps= bestimmt, wie oft das Bild für MoveEye gezeichnet wird, /info nennt
- `vnc_bildschirm_test.py` – Test «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb, noVNC aus 639zzzzzzzzzzzza).
- `vorlauf.py` – Vorlauf starten, immer mit Probe-Version (Besitzer 25.12.2026, 01:51, Codewort: «Neues immer an einer Probe-Version prüfen. Das baue
- `vorlauf_test.py` – Test für werkzeuge/vorlauf.py (Vorlauf immer mit Probe-Version, Besitzer 25.12.2026, 01:51) – ohne Netz.
- `vorlesen_test.py` – Test «📖 Vorlesen» und «👁 Datei-Ansicht» im Digitalen Rucksack (MoveEye Teil 639zzzzv) – ohne echte Stimme, ohne Lautsprecher.
- `waermebild_pruefen_test.py` – Test «Wärmebild prüfen und reparieren» und robuster Start der Waveshare Thermal-90 / 44 (Teile 080, 230, 639zzzzzx).
- `wandern_aufnahme_test.py` – Test «🥾 Wandern / Tour» (Teil 639zzzzzzw, Zweig W1) – ohne echte Kameras, ohne echte GoPro.
- `wandern_highlights_test.py` – Test «Tour-Video: Highlights und Schnitt» (Teil 639zzzzzzx_wandern_highlights) mit einer nachgestellten Tour.
- `warum_test.py` – Test «Warum kein Alarm?» (MoveEye Teil 639zzzzzzzzzzzzzzw, Besitzer 22.12.2026) – ohne Kamera, ohne Netz, ohne Browser:
- `wasdas_zoom_test.py` – Test «Was war das?» mit vergrösserten Rahmen (Teil 066, Wunsch des Besitzers 15.11.2026).
- `web_moveeye_test.py` – Test für simulator3d/scripts/web_moveeye.gd («Demo beim Host»): der Simulator verbindet sich über EINE WebSocket-Leitung
- `web_rauchtest.py` – Rauchtest der Webseite (2.98.18, läuft auch auf GitHub im «CI»):
- `wege_bilder.gd` – Vorher/Nachher-Bilder für «Wege und Strassen» (wie flora_bilder.gd, dazu «puddle»: Pfützen 0 … 1 sofort, «wet» Nässe),
- `weit_zonen_test.py` – Test «Weitwinkel-KI» (Teil 639zw, Paket Weitwinkel-KI vom 14.11.2026) über die echte Web-Schnittstelle, ohne Simulator:
- `werkskopie_test.py` – Test «Kopien der alten Einstellungen» (Teil 586): nach «Auf Werkseinstellungen zurücksetzen» steht die Kopie in der Liste.
- `werkstatt_haube_test.gd` – Test «Haube» / «Halterung» in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, real-haube-v6 09.12.2026, wie MoveEye 639wd):
- `werkstatt_haube_test.py` – Test «Haube» / «Halterung» in der Werkstatt «Bauen» (Gehäuse v6, Teil 639wd; real-haube-v6, Besitzer 09.12.2026).
- `werkstatt_html.py` – Die Werkstatt «Bauen» als eigenständige HTML-Datei (Wunsch des Besitzers, 02.11.2026, Paket real-werkstatt-standalone).
- `werkstatt_klappen_test.gd` – Test «Bauen» des Simulators: einklappbare Bereiche (ohne Bild, real-werkstatt-klappen 14.12.2026, wie MoveEye 639wa).
- `werkstatt_klappen_test.py` – Test «Bauen»: einklappbare Bereiche der Werkstatt (Teil 639wa + 639w / 639wd / 639we / 639wf; real-werkstatt-klappen 14.12.2026).
- `werkstatt_klebehalter_test.gd` – Test Klebehalter K1–K4 (Teile 38–41) in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, Gehäuse 6.3.0, 10.12.2026, wie
- `werkstatt_klebehalter_test.py` – Test Klebehalter K1–K4 (Teile 38–41) in der Werkstatt «Bauen» (Gehäuse 6.3.0, Teil 639wd / 639vd; Besitzer 10.12.2026).
- `werkstatt_knoepfe_test.py` – Test «Bauen › Verkabeln»: die Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Teil 639we, MoveEye 5.1.0).
- `werkstatt_kopf_bilder.gd` – Kontrollbilder «Kopf bewegen» in «Bauen» (real-sim-werkstatt-kopf), ohne Fenster unter Xvfb:
- `werkstatt_kopf_test.gd` – Test «Kopf bewegen» in «Bauen» (Gehäuse v6) im Simulator, ohne Bild (real-sim-werkstatt-kopf, Besitzer 13.12.2026: «den Kopf
- `werkstatt_kopf_test.py` – Test «Kopf bewegen» in «Bauen» (Gehäuse v6, Teil 639wd; real-build-kopf, Besitzer 13.12.2026: «Möchte, dass das alles nachgezogen
- `werkstatt_mehrfach_test.gd` – Test «mehrere Teile auswählen» in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, real-werkstatt-mehrfach 10.12.2026, wie
- `werkstatt_mehrfach_test.py` – Test «mehrere Teile auswählen» in der Werkstatt «Bauen» (Gehäuse v6, Teil 639wd; real-werkstatt-mehrfach, Besitzer 10.12.2026).
- `werkstatt_solo_test.gd` – Test «Teil allein zeigen» in «Bauen» im Simulator (ohne Bild, mw-werkstatt-solo 02.12.2026, wie MoveEye 639wc / 639wd):
- `werkstatt_solo_test.py` – Test «Teil allein zeigen» in der Werkstatt «Bauen» (Wunsch des Besitzers 02.12.2026, mw-werkstatt-solo) und Pan-Servo im v6-Modell.
- `werkstatt_unterlagen.py` – Unterlagen in der Werkstatt «Bauen» (real-werkstatt-unterlagen, Besitzer 13.12.2026): eine Quelle für MoveEye und den Simulator.
- `werkstatt_unterlagen_test.gd` – Test «Unterlagen» in der Werkstatt «Bauen» des Simulators (ohne Bild, real-werkstatt-unterlagen 13.12.2026, wie MoveEye 639we):
- `werkstatt_unterlagen_test.py` – Test «Unterlagen» in der Werkstatt «Bauen» (Teil 639we / 639ve; real-werkstatt-unterlagen, Besitzer 13.12.2026).
- `werkstatt_v6_bilder.gd` – Bilder «Bauen» mit Gehäuse v6 Beta im Simulator (mw-werkstatt-v6-beta), ohne Fenster unter Xvfb:
- `werkstatt_v6_test.gd` – Test «Gehäuse v6 Beta» in «Bauen» im Simulator (ohne Bild, mw-werkstatt-v6-beta 01.12.2026, wie MoveEye 639wd):
- `werkstatt_v6_test.py` – Test «Gehäuse v6 Beta» in der Werkstatt «Bauen» (Teil 639wd / 639vd, Simulator werkstatt_v6.gd).
- `werkstatt_v7_test.gd` – Test Gehäuse v7 Beta (Beta-2) in der Werkstatt des Simulators (ohne Bild; real-v7-beta1, Besitzer 14.12.2026 19:16 / Fragebogen 21:44 / 21:48,
- `werkstatt_v7_test.py` – Test Gehäuse v7 Beta in der Werkstatt «Bauen» (MoveEye, Teile 639vg / 639wg und die Linien in 639wd / 639wf; real-v7-beta1, Beta-2:
- `wetter_ch_test.py` – Test «⛅ Wetter» – Schweizer Karte als Grundkarte (Teil 639zzzzzzzzzzw, MoveEye 5.3.0; Besitzer 18.12.2026 22:34: «Liegt der Ausschnitt
- `wetter_test.py` – Test «🌦 Wetter» (Teil 639zzzzzzzzzzw, Besitzer 13.12.2026) – ohne echtes Internet.
- `wetter_vorhersage_test.py` – Test «⛅ Wetter» – Vorhersage auf der Karte (Teil 639zzzzzzzzzzw; Besitzer 19.12.2026: «auch einen Vorhersage Bereich», Skizze A:
- `wetter_zoom_test.py` – Test «⛅ Wetter» – Zoomen (Teil 639zzzzzzzzzzw, MoveEye 5.1.0; Besitzer 16.12.2026: «auf der Wetterkarte möchte ich zoomen können»,
- `werkzeuge/wildcamp/` (Ordner)
- `wildcamp_test.py` – MoveEye: Test «🏕 Wildcamp» (Teil 639zzzzzw, werkzeuge/wildcamp/paket.py).
- `windows_paket.sh` – Windows-Paket des Simulators packen (Simulator-Anhang, ab der Version nach Sim 3.67.2 im Workflow «Sim-Pakete»):
- `x1206_test.py` – Test Geekworm X1206 (MoveEye Teil 100 «x12», 639zi, 163a, 080, 639zzzzu) – mit einem erfundenen I2C-Bus, nie mit echter Hardware.
- `zeitfenster_test.py` – Test «⏪ Zeitfenster» (Teil 639zzzz): Damals / Jetzt pro Blickrichtung, Änderungen, «wann geändert?», Ausdünnen.
- `zeitraffer_taeglich_test.py` – Test «Jeden Tag automatisch ein Video» (MoveEye Teil 639zzzv, Zeitraffer Teil 220).
- `zerlegen.py` – Einmalig (und bei Bedarf wieder): zerlegt eine fertige webcam_bewegung_X.py in die Teile in quelle/.
- `zusatzdaten_test.py` – Test der Zusatzdatei moveeye_daten_X_Y_Z.zip und der schlanken Hauptdatei (Paket «Schlank», für 3.59.0).
- `zweig_uebernehmen.py` – Ergebnis eines Helfers übernehmen – genau den GEMELDETEN Commit (Übergaben Nr 17, docs/Uebergaben_Pruefung.md).

## simulator3d/ – MoveEye Sim (Godot)

Ordner: `beilagen/`, `beilagen_linux/`, `docs/`, `i18n/`, `inhalte/`, `klang/`, `modelle/`, `pakete/`, `pruefnaechte/`, `schrift/`, `scripts/`, `shaders/`, `spielwege/`, `texturen/`

### simulator3d/scripts/

- `abenteuer_action.gd` – Action-Teile im Bergtal-Abenteuer (Besitzer 31.10.2026, bestätigt) - ein Teil von abenteuer_geheim.gd («hub», TEILE), das
- `abenteuer_bestenliste.gd` – Paket A5 (Bergtal-Abenteuer, Besitzer 31.10.2026): die Familien-Bestenliste.
- `abenteuer_blinki.gd` – Blinki als Helfer im Bergtal-Abenteuer (Paket A6, Besitzer 31.10.2026). Blinki ist dieselbe Figur wie im Spielbereich
- `abenteuer_figuren.gd` – A2 «Figuren, Gespräche, Nebenaufgaben» im Bergtal-Abenteuer (Besitzer, 31.10.2026 - Paket A2 des Abenteuer-Ausbaus).
- `abenteuer_figuren_daten.gd` – A2 «Figuren, Gespräche, Nebenaufgaben» - die Daten (Bergtal-Abenteuer, Besitzer 31.10.2026).
- `abenteuer_geheim.gd` – Paket «Die Karte des Grossvaters: Geheimnisse und Nacht» (Besitzer 31.10.2026, bestätigt) - ein Kind von bergtal_abenteuer.gd
- `abenteuer_inventar.gd` – Abenteuer-Inventar (Paket A4 «Rucksack», Besitzer dieser Datei; Besitzer 31.10.2026).
- `abenteuer_moveeye.gd` – Paket A1 «MoveEye im Abenteuer: Lager, Wildkamera, seltene Tiere» (Abenteuer-Ausbau Kapitel 1–5, Besitzer 31.10.2026).
- `abenteuer_raetsel.gd` – Bergtal-Abenteuer, Paket A3 (Besitzer, 31.10.2026): Rätsel, Tagebuch des Grossvaters, Gegenstände des Grossvaters, Wege
- `abenteuer_rucksack.gd` – Abenteuer A4 «Rucksack» (Besitzer, 31.10.2026): Essen und Trinken (mild), Ausrüstung finden, Tauschen, Rucksack-Anzeige.
- `abenteuer_stimme.gd` – Erzählerstimme (Paket A6, Besitzer 31.10.2026): die Tagebuchseiten des Grossvaters werden vorgelesen.
- `abenteuer_zwei_team.gd` – «Die Karte des Grossvaters» zu zweit - die Zwei-Spieler-Bausteine (zwei_bausteine.gd) eingebaut (Besitzer 31.10.2026).
- `abenteuer_zweit.gd` – Paket A5 «Zu zweit, Handy-Begleiter, Familien-Bestenliste» (Bergtal-Abenteuer, Besitzer 31.10.2026).
- `abgleich.gd` – P2 «totale Integration» (MoveEye Teil 639zb): die Ansicht mit dem verbundenen MoveEye abgleichen, ohne eigenen Schalter.
- `actor.gd` – A visitor: person (adult, child, jogger), animal (fox, deer, wild boar, cat, dog, badger, hare, hedgehog) or a car.
- `anim_kamera.gd` – «Animationen verbessern» 16 (Besitzer 31.10.2026): die Ansicht wippt leicht beim Gehen der Spielfigur (Maggie-Geschichte,
- `anim_mensch.gd` – «Animationen verbessern» (Besitzer 31.10.2026): mehr Leben für die Menschen von actor.gd - eine Ergänzung NACH der
- `anim_spuren.gd` – «Animationen verbessern» 17 (Besitzer 31.10.2026): Fussspuren im Schnee, Staub auf dem Kiesweg.
- `anim_tier.gd` – «Animationen verbessern» (Besitzer 31.10.2026): Tiere von actor.gd - eine Ergänzung NACH der Grund-Animation (wie
- `auto_einbau.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): bringt die neuen Fahrzeuge in die Welten. Die alten Kisten werden weiter gebaut und bleiben im
- `auto_fahrend.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): das neue Bild eines fahrenden Wagens, hängt am selben Knoten wie die alten Teile (actor.gd body_root).
- `auto_gross.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Lieferwagen und Wohnmobil, erfundene Formen. Masse wie actor.gd _build_car «van» und fahrzeuge.gd
- `auto_karosserie.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): eine gewölbte Karosserie aus Umriss (von oben), Höhenlinie (von der Seite) und Aufbau (Scheiben, Dach).
- `auto_lager.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): alle fertigen Netze an einem Ort. Jede Form entsteht je Stufe nur einmal und gilt für alle Farben
- `auto_mofa.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Mofa mit tiefem Durchstieg, Pedalen und Gepäckträger, mit oder ohne Fahrer. So gross wie der Töff in
- `auto_netz.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Baukasten für runde Fahrzeugteile aus EINEM Netz (dazu eines für die Scheiben), wie haeuser_netz.gd.
- `auto_pkw.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Personenwagen. Masse wie scenes.gd static_car und actor.gd _build_car (4,4 × 1,8 × 1,4 m, Räder 0,33 m
- `auto_toeff.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Töff mit oder ohne Fahrer. Masse wie actor.gd _build_moto: Räder 0,32 m bei z ±0,72, Lenker auf 1,05 m,
- `auto_traktor.gd` – Fahrzeuge (Nr. haeuser-3, Punkt 4): Traktor mit Kabine. Masse wie actor.gd _build_tractor: Hinterräder 0,75 m bei (±0,95, 0,75), Vorderräder
- `autostart.gd` – Start with the PC (from 3D-2.1).
- `b3d.gd` – The buildings of swisstopo in 3D (swissBUILDINGS3D, 3D Tiles of geo.admin.ch) for a real place (from 3D-3.10).
- `baeume.gd` – «Flora und Fauna» Paket 1 – Bäume und Sträucher mit echten Ästen (Freigabe des Besitzers):
- `bau_bagger.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Raupenbagger. Masse wie scenes.gd _baustelle: Raupen 3 × 4 m, 0,8 m hoch, Aufbau bis 2,4 m, Ausleger
- `bau_container.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Lagercontainer (6,0 × 2,6 × 2,45 m, scenes.gd prop «container») und Bürocontainer (6,0 × 2,6 × 2,4 m,
- `bau_einbau.gd` – Baustelle (Nr. haeuser-3, Punkt 6): bringt Kran, Bagger, Container, Gerüst und Material in die Welten. Die alten Kisten werden weiter gebaut
- `bau_geruest.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Fassadengerüst mit Rohren, Belägen, Bordbrettern, Leitern und Netz. Neu, heute steht keines da.
- `bau_kran.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Turmdrehkran ohne Spitze. Masse wie scenes.gd _baustelle: Mast 1 × 1 m, 22 m hoch, Ausleger quer dazu von
- `bau_material.gd` – Baustelle (Nr. haeuser-3, Punkt 6): Material und Geräte. bauen(art, stufe, q) -> Bauteil (q: n = Zahl der alten Paletten, l, col). Ursprung am Boden, vorn = +z.
- `bau_netz.gd` – Baustelle (Nr. haeuser-3, Punkt 6): ein Bauteil aus höchstens fünf Flächen in EINEM Netz: haus (Wände, Holz, Stahlträger, haeuser_netz.gd),
- `bedienleiste.gd` – Bedienleiste (Paket real-layout-leiste, Besitzer 31.10.2026): dieselbe Leiste wie oben auf jeder Seite von MoveEye
- `bergkarte.gd` – «Bergtal-Karte» (Besitzer 21.11.2026): die Karte des Bergtals in MoveEye (/karte, Schalter «Schweiz / Bergtal», Teil
- `bergtal.gd` – 3D-4.x «Bergtal» (Besitzer, 31.10.2026): ein einsames Schweizer Bergtal, rund 2 × 2 km - Haupttal von Norden (unten, Wald,
- `bergtal_abenteuer.gd` – Bergtal-Abenteuer «Die Karte des Grossvaters» (bis zum Geschichten-Menü «Die Karte des Bergführers»; Besitzer, 31.10.2026 - Plan: Story / Abenteuer, Spiel & Zi…
- `bergtal_abenteuer_daten.gd` – Bergtal-Abenteuer «Die Karte des Grossvaters» - die Daten (Besitzer, 31.10.2026, Abschnitt «Story / Abenteuer» im Plan):
- `bergtal_abenteuer_karte.gd` – Bergtal-Abenteuer: die alte Schatzkarte (vergilbte Landeskarte, 5 Stücke, Symbole, Weg, Sonne, Kompass) und die
- `bergtal_aussicht.gd` – «Bergtal · Aussichtspunkte» (Besitzer 31.10.2026 03:07/03:10, alles gewählt): was die 8 Aussichtspunkte des Bergtals
- `bergtal_ei.gd` – Bergtal · ein Geheimnis (Entscheid des Besitzers 1.11.2026, Paket real-easter-egg). NICHTS davon in Hilfe, Blinki oder Anleitung –
- `bergtal_erleben_a.gd` – 3D-4.x «Bergtal» – lustige und versteckte Ereignisse 1–17 (Besitzer 31.10.2026, Stil «dezent»):
- `bergtal_erleben_b.gd` – 3D-4.x «Bergtal» – lustige und versteckte Ereignisse 18–34 (Besitzer 31.10.2026, Stil «dezent»):
- `bergtal_erleben_base.gd` – 3D-4.37: gemeinsame Basis der Bergtal-Erlebnisse (bergtal_erleben_a.gd 1–17, bergtal_erleben_b.gd 18–34):
- `bergtal_horror.gd` – Bergtal · Horror-Modus «Das Hospiz» (Besitzer, 31.10.2026 05:38 / 05:44): früher die 5. Stimmung des Bergtal-Abenteuers, ab dem
- `bergtal_landschaft.gd` – «Bergtal wie auf den Fotos» (Besitzer, 31.10.2026, Vorlage: Fotos vom Stockhorn-Gebiet, Hinter-/Oberstockensee, Grat mit
- `bergtal_orte.gd` – 3D-4.x «Bergtal · Orte zum Erkunden» (Besitzer, 31.10.2026, alles gewählt): begehbare Gebäude mit gestaltetem Innenraum und
- `bergtal_stil.gd` – Bergtal frei, Maggie und Umgebung des Hospizes im Stil von Kapitel 7 (Besitzer 24.12.2026, 12:32; Plan docs/landschaft/PLAN_BERGTAL.md).
- `bergtal_stil_flora.gd` – Mehr Blumen und Büschel im Bergtal für das Fenster des Spielers (bergtal_stil.gd, Besitzer 24.12.2026): Blumen in Flecken auf den Wiesen, Büschel in
- `bergtal_texturen.gd` – Foto-Texturen im Bergtal (3.30): Texturen aus eigenen Fotos von Elektro, mit seiner Erlaubnis (LIZENZEN.md).
- `bergtal_wegweiser.gd` – «Bergtal · Wegweiser» (Besitzer 31.10.2026, Paket real-berg-orte): die gelben Wegweiser der Schweizer Wanderwege an den
- `bergtal_ziele.gd` – «Bergtal · Ziele» (Besitzer 31.10.2026, Paket real-berg-orte, Vorlage: Fotos des Besitzers): zwei neue Orte im Bergtal (bergtal.gd).
- `besuch_stufe.gd` – Nr. sim-61 (Besitzer 29.12.2026): «Wie viel los ist» – Ruhig · Normal · Belebt, ein Schalter direkt unter der Szene (Haken «besuch_stufe»).
- `besucher_schoen.gd` – Besucher mit den neuen Figuren (Nr. sim-77): Gesicht, Haare, Bart, Hut, Brille, Kleider, Schuhe und Rucksack aus dem Köpfe-Paket
- `bib_berg.gd` – 3D-4.x «Bergtal» (Besitzer, 31.10.2026): Dinge für die Berge - eine Erweiterung der Szenen-Bibliothek (bib_objekte.gd), gleiche
- `bib_objekte.gd` – 3D-4.x «Szenen-Bibliothek» (Besitzer, 31.10.2026, Variante A): gemeinsame Bausteine für grosse Szenen (Ferienpark am See,
- `blindmap.gd` – 3D-3.85 (Makeover 22 + 23): blinde Flecken / Nacht-Generalprobe. Eine Person steht nacheinander an Punkten rund um MoveEye
- `boden_nah.gd` – Grafik Schritt 4 «Streuobjekte», Nahfeld im Bergtal (auch Grossvater und «Verschollen im Bergtal»): Grasbüschel und
- `boden_streu.gd` – Grafik Schritt 4 «Streuobjekte» (Besitzer 21.12.2026: Felsbrocken, Geröll, Totholz, Blumen) für das Bergtal (auch Grossvater
- `camphys.gd` – «Kamera-Physik» (Zweig real-kamera, 31.10.2026): the cameras like the real Raspberry Pi Camera Module 3 NoIR (Sony IMX708,
- `camping_schoen.gd` – Grafik «Campingplatz» (Besitzer 22.12.2026, Codewort 16:08): neues Aussehen für Wohnwagen, Firstzelt, Velo, Tisch, Kühlboxen,
- `camping_umgebung.gd` – Grafik «Campingplatz» (Besitzer 22.12.2026): Boden, kurzes Gras, Steine und Berge der Szene «Camping-Platz». Bewusst eigene
- `colors.gd` – 3D-3.97 (wish of the owner: «mit Farben könnte man noch viel machen»): the colours and surfaces of the world like in a real
- `dataset.gd` – Trainingsbilder (3D-3.44): the simulator makes pictures of the head camera with a person or an animal in it - by day, at
- `device.gd` – A second MoveEye device in the same world (3D-3.27): its own pole with a pan/tilt head camera and a fixed camera,
- `devtool.gd` – Entwicklertool 1 «Karte, Sprung, Kamera» (Besitzer 31.10.2026): alle Szenen und Orte ansehen, ohne hinzulaufen.
- `devtool_ebenen.gd` – Entwicklertool 2 «Regler + Ebenen» (Besitzer 31.10.2026): zwei Abschnitte im Fenster «Mehr → Entwickler» (devtool.gd).
- `devtool_extra.gd` – Entwicklertool 3 «Notizen, Kontaktbogen, Kapitel-Sprung» (Besitzer 31.10.2026) - die Teile im Fenster «Mehr → Entwickler»
- `devtool_kamera.gd` – Entwicklertool · Kamera für Sprung und Kontaktbogen (K1, 31.10.2026). Vorher übernahm devtool.view_at() die Blickrichtung
- `devtool_kapitel.gd` – Entwicklertool 3 · Kapitel-Sprung (Besitzer 31.10.2026): Kapitel bzw. Schritt wählen und dorthin springen - zum Testen,
- `devtool_kontakt.gd` – Entwicklertool 3 · Kontaktbogen (Besitzer 31.10.2026): «Alle Orte fotografieren» - für jeden Ort aus Dev.alle_orte (eine
- `devtool_notizen.gd` – Entwicklertool 3 · Notizen an Claude (Besitzer 31.10.2026): eine Stelle markieren (in der 3D-Ansicht anklicken, die Kamera
- `devtool_schalter.gd` – Entwicklertool · Schalter (Besitzer 31.10.2026, Paket «Entwickler zusammenlegen»): der Reiter «Schalter» im Fenster
- `devtool_spieltest.gd` – Entwicklertool · Spieltest (Besitzer 31.10.2026, Paket «Spieltest-Assistent»): der Teil «Spieltest» im Fenster
- `devtool_vorfuehrung.gd` – Entwicklertool · Vorführung (Besitzer 31.10.2026): der Teil «Vorführung» im Fenster «Mehr → Entwickler» (nur der Besitzer,
- `devzugang.gd` – Schneller Zugang zum Entwickler-Fenster (Besitzer 1.11.2026, Wahl 2 und 4; Gegenstück zu MoveEye Teil 639s):
- `diagnose.gd` – 3D-4.2x «Mehr» → Selbstdiagnose (Wunsch des Besitzers 30.10.2026), wie «Selbstdiagnose» von MoveEye (120 health_check, 530):
- `draco.gd` – Draco decoder in GDScript (from 3.65.0): unpacks the meshes of glTF with KHR_draco_mesh_compression, which Godot 4.3 cannot read.
- `dreibein.gd` – Das Stativ von MoveEye (Nr. sim-72): drei ausziehbare Beine mit orangen Klemmen und Gummifüssen, eine Säule zum Ausziehen. Steht im
- `ein_fenster.gd` – Ein Fenster aufs Mal (Besitzer 23.12.2026: «dass immer nur ein Fenster offen ist»): geht ein grosses Fenster auf, geht das
- `einbruch.gd` – Einbruch-Abläufe (Paket «real-einbruch», 31.10.2026): echte Diebstahl- und Einbruch-Muster auf dem Campingplatz als
- `entdecken.gd` – «Entdecken belohnen» (Erlebniswelt Punkt 20–23, Besitzer 31.10.2026, Stil «dezent»): ein System für ALLE Szenen.
- `erkunden_ankunft.gd` – «Frei erkunden», Ankunft (E3, Freigabe des Besitzers 24.12.2026): kommt die Figur zum ersten Mal zu Fuss an einen Ort mit
- `erkunden_begleiter.gd` – «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026): Begleiter und «MoveEye sieht dich». Ein Kind von
- `erkunden_camp.gd` – «Camp aufstellen» beim Frei erkunden (Fragebogen des Besitzers 22.11.2026, 13:10–13:16). Ein Kind von explore_person.gd
- `erkunden_camp_daten.gd` – «Camp aufstellen» beim Frei erkunden (Fragebogen des Besitzers 22.11.2026, 13:10–13:16): nur Daten und Regeln, ohne Knoten -
- `erkunden_extras.gd` – «Frei erkunden mit eigener Figur», Etappe 4 (Besitzer 21.11.2026): Fotomodus, Ort merken / weiter am gemerkten Ort,
- `erkunden_figur.gd` – «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026): wie die eigene Figur aussieht. Nur Daten - gebaut wird
- `erkunden_gestalten.gd` – «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026): das Fenster «Figur gestalten». Knopf «🎨 Figur» in der
- `erkunden_hang.gd` – «Frei erkunden», steile Wände (Nr. sim-81, B): bis 35 Grad geht die Figur normal, bis 42 Grad langsam mit den Händen, darüber
- `erkunden_hinweise.gd` – «Frei erkunden», Hinweise (E1, Freigabe des Besitzers 24.12.2026): vor einer Kante «Hochklettern», vor einem Abgrund
- `erkunden_hund.gd` – «Frei erkunden»: Person ODER Hund steuern (Besitzer 29.11.2026, Fragebogen 00:30). Ein Kind von explore_person.gd
- `erkunden_pause.gd` – Nr. sim-62 «Gamen», Frei erkunden: das freie Bild und die Pause. Ein Kind von explore_person.gd («person»).
- `erkunden_rand.gd` – «Frei erkunden», Ende der Welt (Nr. sim-81, A). In den grossen Welten (Bergtal, Ferienpark) geht es bis an den echten Rand, in den
- `erkunden_rucksack.gd` – «Frei erkunden mit eigener Figur», Etappe 3 (Besitzer 21.11.2026): der Rucksack - packen wie im Abenteuer (30 / 50 / 70 L,
- `erkunden_ruhe.gd` – «Ruhiger Bildschirm» beim Frei erkunden (Fragebogen des Besitzers 22.11.2026, Frage 8): solange man als Figur erkundet, sind
- `erkunden_sachen.gd` – «Frei erkunden mit eigener Figur», Etappe 3 (Besitzer 21.11.2026): was die Sachen im Rucksack tun, und die Kraft.
- `erkunden_tasten.gd` – «Frei erkunden»: Tastenbelegung frei wählbar (Besitzer 29.11.2026, Fragebogen 09:07). Ein Kind von explore_person.gd
- `erkunden_touch.gd` – «Frei erkunden mit eigener Figur» (Besitzer 21.11.2026): die Knöpfe für Handy / iPad am linken Bildrand, solange man als
- `erkunden_touren.gd` – «Frei erkunden», Tagestouren (E2, Freigabe des Besitzers 24.12.2026): vier Touren im Bergtal, gewählt im Menü «Rucksack».
- `erkunden_welt.gd` – «Frei erkunden mit eigener Figur» (Besitzer 21.11.2026, Etappe 1): was die Welt der Figur beim Erkunden bietet -
- `erlebniswelt.gd` – 3D-4.x «Erlebniswelt Ferienpark am See» (Besitzer 31.10.2026, Vignetten 1–19 + Schnecken-Rennen aus 22, Stil «dezent»):
- `events.gd` – Little stories that play by themselves (from 3D-3.40): a break-in attempt, a barbecue evening, coming home late, a
- `expedition.gd` – Expedition, Stufe 1 (Nr. expedition-1, 30.12.2026): freie Aufträge für die Roboter im Bergtal. Ein Kind von hoehle_labor.gd,
- `expedition_anzeige.gd` – Expedition: was am Bildschirm steht. Die Auftragstafel (Karte mit den sechs Punkten, Auftrag, Roboter, «Losfahren»), unterwegs die
- `expedition_auftraege.gd` – Expedition (Nr. expedition-1, 30.12.2026): die sechs freien Aufträge, ihre Reihenfolge und Belohnungen. Nur Daten und
- `expedition_last.gd` – Expedition (Nr. expedition-1, 30.12.2026): die Ladung auf dem Roboter. GERECHNET, kein eigener Körper: sie wiegt für den Roboter
- `expedition_seilbahn.gd` – Expedition: die Materialseilbahn von der Höhle ins Tal (Besitzer 30.12.2026, «Start im Tal»). Vom Eingang der Höhle führt kein
- `expedition_steg.gd` – Expedition, Auftrag 5: der Holzsteg um den Gumpizahn. Der Felsturm steht frei (30 m), im Gelände führt nichts hinauf. Darum windet sich
- `expedition_suche.gd` – Expedition: Suchen und Retten (Aufträge 3 und 4). Im letzten Teil des Wegs beginnt das Suchgebiet: der Pfeil geht aus, gefunden wird mit dem
- `expedition_teile.gd` – Expedition: Dinge zum Anschauen, ohne eigene Regeln: die Auftragstafel an der Wand der Halle, der Abladeplatz am Ziel und die
- `explore.gd` – 3D-3.55: «Erkunden» - drive the rover (the mover) through the world and look around, to try out and develop the
- `explore_person.gd` – «Als Person gehen» (Besitzer 13.11.2026) - ab «Frei erkunden mit eigener Figur» (Besitzer 21.11.2026, Etappe 1) mit der
- `faden_sperre.gd` – EIN Hintergrund-Faden für alles, was Netze rechnet (Häuser, Fahrzeuge). Warum: in Godot 4.3 schreibt «for e in LISTE» auf einer festen
- `fahrzeuge.gd` – Paket «Fahrzeuge» (31.10.2026, Zweig real-fahrzeuge): Autos, Lieferwagen, Wohnmobile, Töffs, Traktoren, Velos und
- `farbschema.gd` – 3D-4.2x «Mehr» (Wunsch des Besitzers 30.10.2026): Hell / Rotlicht / Dunkel wie MoveEye (Reihenfolge Hell → Rotlicht → Dunkel,
- `farbstimmung.gd` – «Flora und Fauna» Paket 2: Licht / Farbstimmung NUR für die freie Ansicht (Normal / Hoch; Lite, MW_FLORA=alt und
- `fassaden.gd` – Facades and roofs of the swisstopo houses (b3d.gd), so they do not all look the same (Wunsch des Besitzers 09.11.2026).
- `fauna.gd` – 3D-3.94: small things that fly - birds by day (a flock crosses, now and then one flies low past the camera) and bats
- `feedback.gd` – «Rückmeldung an den Entwickler» im Simulator – dasselbe Fenster wie in MoveEye (584: Art Fehler / Wunsch / Lob / Frage,
- `fehler_hilfe.gd` – Fehler-QR (Wunsch des Besitzers 01.11.2026): neben jeder Fehlermeldung des Simulators ein Knopf bzw. QR-Code, der das Problem löst.
- `fenster.gd` – Paket «Fenster im Simulator» (31.10.2026, Wunsch des Besitzers: 1a, 2a, 3a, 4): EIN Rahmen für alle schwebenden Fenster über
- `fenster_waechter.gd` – Fenster-Wächter (Besitzer 15.11.2026: «Schau, dass sämtliche Fenster, die sich öffnen, sauber bedienen lassen»):
- `ferienpark.gd` – 3D-4.x «Ferienpark am See» (Besitzer, 31.10.2026, Variante A): ein grosser terrassierter Campingplatz am Seeufer, rund
- `ferienpark_leben.gd` – Paket «Ferienpark: kleine Aufgaben + Tag/Nacht-Leben» (Zweig real-ferienpark-leben, 31.10.2026).
- `figur.gd` – 3D-4.12 «Figuren» (Wunsch des Besitzers): echte 3D-Figuren mit Skelett statt Kästchen und Kapseln.
- `figur_haltung.gd` – Haltung und Wasser der Spielfigur - EIN Ablauf für «Frei erkunden» (explore_person.gd) und «Die Karte des Grossvaters»
- `figur_kopf.gd` – Neue Spielfigur (Besitzer 22./23.12.2026): Gesicht, Haare, Kopfbedeckung, Bart, Brille, Kleider, Schuhe und Rucksack.
- `figur_mensch.gd` – «Figuren menschlicher» (01.11.2026): Menschen aus dem Menschen-Paket (MakeHuman / MPFB2, CC0) für Grafik mittel / hoch.
- `figur_paket.gd` – F5 «Figuren-Paket» (31.10.2026): Menschen aus einem nachladbaren Paket (Quaternius, CC0) mit echtem Skelett und
- `figur_pflicht.gd` – «Spielfigur immer schön» (Besitzer 29.11.2026): die eigene Spielfigur (actor.gd controlled: Grossvater-Karte, Maggie und
- `finger_tasten.gd` – Nr. sim-83: Stick und runde Knöpfe für den Finger, wo ein Spiel noch keine hat (Maggies Geschichte, Schleicher und Wächter am PC).
- `flora.gd` – «Flora und Fauna» (Idee Nr. 5 des Besitzers, Phase 1 – erster Ausschnitt zur Freigabe): Pflanzen sollen echter aussehen.
- `fotomodus.gd` – 3D-4.27 Foto-Modus (Paket «Fotorealismus F4», Besitzer 31.10.2026): das echte Foto des Platzes IST die Welt.
- `gaeste.gd` – «Gäste besuchen das Zelt» (gaeste-licht, Wunsch des Besitzers 21.11.2026): ein oder zwei Gäste kommen von weit her (aus dem
- `game.gd` – Game «Unentdeckt ans Ziel» (from 3D-2.4, much extended in 3D-2.5): up to main.game_max runners (3D-3.95: 2-12, before 4) with their phones (only a browser,
- `gamebots.gd` – 3D-4.x: the computer players, smarter: they use the bushes and stones, collect crystals on the way and adapt their skill
- `gamecompare.gd` – 3D-4.x «Mensch gegen KI vergleichen» (Wunsch des Besitzers, 30.10.2026): the same round is played twice.
- `gamejaeger.gd` – 3D-4.x: game type «Fehlalarm-Jäger». The players are NOT persons: everyone steers a «Lockvogel» - an animal (fox, cat,
- `gamekihilfe.gd` – 3D-4.x «KI-Hilfe» (wish of the owner): a PERSON is the guard with the shutter (gameshutter.gd: «Team gegen MoveEye» or
- `gamekiwaechter.gd` – 3D-4.x «MoveEye als KI-Wächter» (wish of the owner 30.10.2026, for his development tests in online games): when the switch is
- `gamelearn.gd` – 3D-3.52: the game teaches MoveEye. While a round runs with MoveEye connected, this compares what the head
- `gamemission.gd` – «Missionen mit Gegenständen» (Gameplay ausfeilen, Punkt 4, Besitzer 31.10.2026): the game goal «🎒 Mission» with the things of
- `gamemore.gd` – «Gameplay ausfeilen» (alle Punkte gewählt vom Besitzer am 31.10.2026 01:58).
- `gamen.gd` – Nr. sim-62 (Besitzer 29.12.2026): «Gamen» oder «MoveEye testen». EINE Stelle entscheidet, ob der Rahmen des Simulators
- `gamen_start.gd` – Das Startbild «Zwei Welten» (Nr. sim-70, vorher Nr. sim-62): zwei schräg geteilte Hälften, links Abenteuer mit «Gamen», rechts Technik
- `gamenacht.gd` – Gameplay ausfeilen, Punkte 5 / 6 / 8 (Besitzer 31.10.2026 01:58) - three rules of the referee, kept by gamemore.gd:
- `gameplus.gd` – 3D-4.x: four extras of the phone games that also help MoveEye (Besitzer, 29.10.2026). Set up only in the wizard (gamewiz.gd).
- `gamerules.gd` – 3D-4.x Spielkonzept (Besitzer, 30.10.2026) - the rules around a round, here so game.gd stays small:
- `gameschwitzen.gd` – «Bring MoveEye ins Schwitzen» (Gameplay ausfeilen, Punkt 8, Besitzer 31.10.2026): the game goal «🥵». Nobody has to reach
- `gameshutter.gd` – 3D-4.x «Auslöser» (wish of the owner): when a PERSON steers the camera instead of the AI, the guard aims the middle of the
- `gamesneak.gd` – «Neue Werkzeuge» für die Schleicher (Gameplay ausfeilen, Punkt 7, Besitzer 31.10.2026) - with energy, ONE rule like the guard
- `gametools.gd` – 3D-4.x «Wächter-Werkzeuge mit Kosten» (Spielkonzept des Besitzers, 30.10.2026): the guard has a budget of energy per round
- `gameturm.gd` – «KI-Turm» (Gameplay ausfeilen, Punkt 9, Besitzer 31.10.2026): round after round against the AI guard, floor by floor harder.
- `gameturnier.gd` – «Spielabend-Turnier» (Gameplay ausfeilen, Punkt 8, Besitzer 31.10.2026): several people play one after the other on ONE
- `gamewatch.gd` – 3D-4.x: the watchers take part. Who watches (all places to run are taken, or out of lives) guesses «Wer kommt durch?»
- `gamewiz.gd` – The game wizard (from 3D-3.41): it lives here in the simulator. Step by step: game type -> goal -> difficulty (with
- `gamewiz_kacheln.gd` – Stil «Kacheln» (Nr. sim-35): die Seiten des Spiel-Assistenten (gamewiz.gd _paint) als Kacheln – dieselben Punkte in derselben Reihenfolge mit
- `gamexp.gd` – 3D-4.x: the level of a player (per name, over all evenings). Experience points (XP) come from the score of a round, the
- `gameziele.gd` – «Abzeichen pro Szene» (Gameplay ausfeilen, Punkt 10, Besitzer 31.10.2026): small goals per scene («Unsichtbar im vollen
- `geh_stick.gd` – Der kleine Stick zum Gehen am Handy (Besitzer 25.12.2026): im Handy-Modus sind alle Fenster ausgeblendet (handy.gd
- `gehaeuse.gd` – Gehäuse v5.1 am Gerät (Paket «real-gehaeuse», 01.11.2026): statt des dunklen Kastens zeigt der Simulator die
- `gelaende.gd` – 3D-4.x «Gelände & Pflanzen» (Zweig real-gelaende, 31.10.2026): leichte Hügel und Senken statt flachem Boden, Wege aus Kies
- `geo.gd` – A real place in Switzerland as a scene (from 3D-3.3). On the map (karte.gd) the user picks the place where MoveEye
- `geschichten.gd` – Geschichten-Menü (Besitzer, 31.10.2026): das Regal «Geschichten» im Fenster «Spielen» (spielbereich.gd) und der gemeinsame
- `geschichten_anzeigen.gd` – Nr. sim-62 «Gamen»: was Maggie, das Hospiz und das Spiel am PC gemeinsam haben. Welche Anzeige gerade nötig ist, sagt
- `geschichten_faden.gd` – Roter Faden zwischen den Geschichten (Besitzer, 31.10.2026): kleine Querverweise zwischen «Die Karte des Grossvaters»
- `grafik_hoch.gd` – F1 «Grafikstufe Hoch» (Paket Realismus, Besitzer 31.10.2026; Ziel: der 3D-Simulator Schritt für Schritt Richtung Fotorealismus).
- `grafik_natur.gd` – «Grafik Wasser und Himmel» (Besitzer 21.12.2026: «5 Wasser», «6 Himmel»; wirkt im ganzen Simulator und im Bergtal / in den
- `grafik_ultra.gd` – «7 Licht Ultra» (Besitzer 21.12.2026, Idee 9): die Stufe über «Hoch», nur für starke PCs mit Vulkan. grafik_hoch.gd schaltet
- `gras.gd` – «Flora und Fauna» Paket 2 – Gras, Boden, Wind (Zweig sim-flora-gras, erster Meilenstein: Stellplatz).
- `grossvater_web.gd` – «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): die Hauptszene (grossvater.tscn) der eigenen Web-Ausgabe
- `haeuser_aussen.gd` – Häuser (Nr. haeuser-1): die Gebäude von aussen, gebaut mit haeuser_netz.gd. Masse, Türen und Platz wie in bib_objekte.gd
- `haeuser_begehbar.gd` – Häuser (Nr. haeuser-1): Laden, Restaurant und Rezeption zum Hineingehen. Ein Knoten je Haus, Kind von «haus_<art>», angelegt vom
- `haeuser_berg.gd` – Häuser (Nr. haeuser-1): Hof, Berg, Wald und Kirche von aussen, gebaut mit haeuser_netz.gd. Masse, Türen und Platz wie in
- `haeuser_dorf.gd` – Häuser (Nr. haeuser-1): Dorf und Platz von aussen: Bungalow, Wohnhaus, Bäckerei, Kiosk, Sanitärgebäude, gebaut mit haeuser_netz.gd.
- `haeuser_einbau.gd` – Häuser (Nr. haeuser-1): bringt die schönen Gebäude in eine Szene. Die Bibliothek (bib_objekte.gd add) ruft stelle() auf, die alten
- `haeuser_gast.gd` – Häuser (Nr. haeuser-1): Laden und Restaurant im Ferienpark, von aussen und innen, gebaut mit haeuser_netz.gd. Masse, Tür und Platz
- `haeuser_innen.gd` – Häuser (Nr. haeuser-1): die Innenräume der begehbaren Gebäude im Ferienpark, mit haeuser_netz.gd gebaut.
- `haeuser_netz.gd` – Häuser (Nr. haeuser-1): Baukasten für schöne Gebäude aus EINEM Netz (ein Zeichenaufruf je Haus, dazu einer für klares Glas).
- `haeuser_orte.gd` – Häuser (Nr. haeuser-1): die einfachen Häuser der echten Orte (geo.gd, Daten aus OpenStreetMap) im Stil von haeuser_netz.gd.
- `handy.gd` – «Handy-Modus» (Besitzer 15.11.2026): auf dem Handy (Browser-Demo und Simulator in einem schmalen Fenster, auch quer)
- `headpad.gd` – 3D-3.77: «Kopf steuern» - turn the head of MoveEye from the simulator window: big arrows (hold = keeps turning),
- `himmel.gd` – «Neuer Himmel» (Nr. haeuser-3, haeuser-5): echte Wolken mit Form, hellen Rändern und Schatten in allen Grafikstufen (auch
- `hoehle_labor.gd` – Geheime Höhle mit Roboter-Labor im Bergtal (Idee 48; Besitzer 30.11.2026, Fragebögen 20.12.2026). Nur im «Frei erkunden»
- `hoehle_roboter.gd` – Geheime Höhle mit Roboter-Labor im Bergtal (Idee 48, Besitzer 30.11. / 20.12.2026): der Roboter, der aus der Höhle hinaus
- `home_editor.gd` – 3D-3.73: «Mein Zuhause bauen» - a little building kit. Choose a thing, click into the world to place it (fence, hedge,
- `horror_raetsel.gd` – Bergtal · Horror-Modus «Das Hospiz» – Rätsel (Besitzer, 31.10.2026): in jedem der 3 Kapitel ein Rätsel, dessen Lösung nur auf
- `horror_spiel.gd` – Bergtal · «Das Hospiz» – Spielweise wie im ersten Spiel «Die Karte des Grossvaters» (Besitzer 29.11.2026, 13:24).
- `hospiz_filme.gd` – Bergtal · «Das Hospiz» – drei Filmszenen (H2, Freigabe des Besitzers 24.12.2026). Ein Kind von bergtal_horror.gd («filme»);
- `hospiz_wege.gd` – Bergtal · «Das Hospiz» – selbst gehen und selbst öffnen (Besitzer 24.12.2026, 22:48: H1, H3, H4). Ein Kind von
- `hp_kiosk.gd` – Karte «Simulator-PC» (Besitzer 12.11.2026): die Knöpfe, die es nur am Simulator-PC des Projekts gibt (HP im Kiosk):
- `hund_beissziele.gd` – Festbeissen: weitere Ziele (Besitzer 29.11.2026, Fragebogen 09:07) - nur Bauen und Rechnen, den Ablauf hat erkunden_hund.gd.
- `hund_gang.gd` – Hund-Gang (Besitzer 29.11.2026, Fragebogen «Hund steuern»): bewegt Maggie (actor.gd «dog» mit dem Körper aus
- `hund_rad.gd` – Das Trick-Rad (Besitzer 29.11.2026, «Hund steuern»): Taste / Knopf halten → Rad, mit Stick, Tasten oder Maus wählen,
- `hund_spaet.gd` – erkunden_hund.gd, nach den Figuren (Besitzer 29.11.2026): was der Hund im Maul trägt oder schleift, der Riemen am
- `hund_tricks.gd` – Die Tricks des Hundes (Besitzer 29.11.2026, «Hund steuern»): eine Liste, die hund_gang.gd abspielt. Ein neuer Trick =
- `i18n.gd` – Sprachen des Simulators (Phase 1, 30.10.2026): die Sprachen von MoveEye - Deutsch, Français, Italiano, Rumantsch Grischun,
- `inhalte.gd` – Fotorealismus F2 «echte Inhalte» (Besitzer 31.10.2026): freie Foto-Inhalte (CC0) für Boden, Wege, Zelt, Bäume und Himmel.
- `inventar.gd` – 3D-3.86: das Inventar - alles, was die KI von MoveEye kennt (80 COCO-Klassen) und alle Besucher, in einem Fenster.
- `jahreszeiten.gd` – «Jahreszeiten & Tageslauf» (Zweig real-jahreszeiten, 31.10.2026): das Jahr wie echt - Pflanzen, Tageslänge, Belegung.
- `k1_optik.gd` – Kapitel 1 «Die Karte»: rund um die Hütte Alp Tschuggen stand im Kreis von 30 m kein Halm (bergtal._busy_pts). Jetzt Wiese mit Blumen bis
- `k2_optik.gd` – Kapitel 2 «Wo der Bach zweimal fällt»: warmer, ockerfarbener Kalk mit Moos, Wiese und Farn am Boden, Kiesufer, Bach mit Tiefe,
- `k3_optik.gd` – Kapitel 3 «Der Seeblock»: am Gumpisee dichte Wiese bis ans Ufer, Schilf in Gruppen, Ufersteine; Seeblock, Trittsteine, Blöcke und Stufen aus
- `k4_optik.gd` – Kapitel 4 «Nebel im Couloir»: kühler, feuchter Kalk mit wenig Moos, Geröll und Schutt im Lauf, oben karger Rasen, das Biwak aus
- `k5_optik.gd` – Kapitel 5 «Das Versprechen»: grauer, trockener Gratfels mit Flechten, Geröll in den Mulden, karger Alpenrasen am Gipfel, die Kammer
- `k6_boden.gd` – «Die Karte des Grossvaters», Kapitel 6 «Das versteckte Tal»: der Boden für das Spiel. Baut die WELT des Tals von H6W
- `k6_frei.gd` – «Frei erkunden» nach Kapitel 6 (Spielstand k6_tal_frei): das versteckte Tal bleibt geheim – nie auf der Karte, kein
- `k7_boden.gd` – Kapitel 7 (Probestück): der Boden für das Spiel (gleiche Schnittstelle wie k6_boden.gd) – baut die Welt kit_k7_welt.gd VOR
- `k8_boden.gd` – Kapitel 8: der Boden für das Spiel (gleiche Schnittstelle wie k6_boden.gd) – baut die Welt kit_k8_welt.gd VOR
- `kachel_bild.gd` – Stil «Kacheln» (Nr. sim-35): der Inhalt einer Kachel mit Bild (Spiel-Assistent, Entdeckungsbuch) oder nur mit Text (Auswahl): oben das Bild
- `kachel_feld.gd` – Stil «Kacheln» (Nr. sim-34, wie MoveEye html.mw-kacheln): ein Feld. Das Skript hängt an einer gewöhnlichen HBox / VBox und tut in den
- `kachel_fenster.gd` – Stil «Kacheln» (Nr. sim-35): Bausteine für die Blätter am Handy, die Fenster aus «Mehr» und die kleinen Menüs (☰, ?, Sprache). In den anderen
- `kachel_gitter.gd` – Stil «Kacheln» (Nr. sim-34): Felder in Spalten wie MoveEye (main .mgl): 2 Spalten, ab 700 Punkten 3, ab 1100 Punkten 4; Lücke 10. Das
- `kachel_knopf.gd` – Stil «Kacheln» (Nr. sim-35): das Feld «kachel» in einem gewöhnlichen Knopf (kacheln_fenster.gd). flach = niedrig, Symbol und Text
- `kacheln.gd` – Stil «Kacheln» (Nr. sim-34, wie MoveEye ab 5.35.0, dort KA_CSS): der Umbau der Menüs – Farben und Kästen stehen in ui_style.gd (KA),
- `kacheln_fenster.gd` – Stil «Kacheln» (Nr. sim-35, Teil B Block 4 und 5) für die Menüs über dem Spiel und die eigenen Fenster: Pausenmenüs, Fundbuch, Figur,
- `kacheln_teile.gd` – Stil «Kacheln» (Nr. sim-35, Teil B, Block 3): gemeinsame Teile für Vorlagen, Gegenstände, Karte (Ort wählen), Aufstellen, Prüfstand,
- `karte.gd` – The map to choose a place in Switzerland (from 3D-3.4): swisstopo map or aerial picture, drag with the mouse, zoom with
- `kidaten.gd` – «KI-Daten aufräumen» (Wunsch des Besitzers, 29.10.2026): die Trainingspakete (dataset.gd) brauchen viel Platz – jedes liegt als
- `kids.gd` – 3D-3.69: the «Kinder» mode of the panel - big colourful buttons with pictures, short sentences in the «Du» form,
- `kit_abenteuer.gd` – Abenteuer-Kit (Grossvater-Neubau «Die Karte des Grossvaters» im Uncharted-Stil, Besitzer 20.11.2026) – der Rahmen:
- `kit_ausblicke.gd` – Grossvater, Kapitel 1–7: die Ausblicke (G4, Freigabe des Besitzers 24.12.2026): 1 bis 2 Stellen pro Kapitel, an denen die
- `kit_aussehen.gd` – Aussehen in «Die Karte des Grossvaters» mit der neuen Spielfigur (figur_kopf.gd, Besitzer 23.12.2026):
- `kit_bruecke.gd` – Die Hängebrücke von Kapitel 2 stürzt ein, WÄHREND man rennt (G3, Besitzer 24.12.2026: «Bretter fallen hinter der Figur»).
- `kit_figur.gd` – Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): die eigene Spielfigur in der dritten Person - gehen, rennen,
- `kit_fundbuch.gd` – Fundbuch im Pausenmenü von «Die Karte des Grossvaters» (Besitzer 24.12.2026): alle Funde der Kapitel 1 bis 8 mit ihrem Text;
- `kit_hud.gd` – Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): der schlanke Bildschirm statt der Seitenspalte – nur das Nötigste:
- `kit_k1_daten.gd` – «Die Karte des Grossvaters» – Neubau Phase 2, Kapitel 1 «Die Karte» (Besitzer 21.11.2026: Vorschlag freigegeben): der Abend
- `kit_k2_daten.gd` – «Die Karte des Grossvaters» – Neubau, Kapitel 2 «Wo der Bach zweimal fällt» (Besitzer 20.11.2026, Geschichte freigegeben
- `kit_k3.gd` – «Die Karte des Grossvaters», Kapitel 3 «Der Seeblock»: die neuen Teile in einer eigenen Datei (kit_abenteuer.gd hängt sie
- `kit_k3_daten.gd` – «Die Karte des Grossvaters» – Kapitel 3 «Der Seeblock» (Phase 2, Besitzer 21.11.2026): der Morgen nach dem leeren Zelt.
- `kit_k4.gd` – «Die Karte des Grossvaters», Kapitel 4 «Nebel im Couloir»: die neuen Teile in einer eigenen Datei (kit_abenteuer.gd lädt
- `kit_k4_daten.gd` – «Die Karte des Grossvaters» – Kapitel 4 «Nebel im Couloir» (Phase 2, Besitzer 21.11.2026): mit Lia und Maggie vom
- `kit_k5.gd` – «Die Karte des Grossvaters», Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang»: die neuen Teile in einer eigenen Datei
- `kit_k5_daten.gd` – «Die Karte des Grossvaters» – Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang» (Phase 2, Plan 21.11.2026, Bau
- `kit_k6.gd` – «Die Karte des Grossvaters», Kapitel 6 «Das versteckte Tal»: die neuen Teile (gleiche Schnittstelle wie kit_k3.gd /
- `kit_k6_bib.gd` – Kapitel 6 (H6W, 29.11.2026): die Dinge des versteckten Tals – wie bib_berg.gd gebaut (Teile in Netzen, viele gleiche
- `kit_k6_daten.gd` – «Die Karte des Grossvaters» – Kapitel 6 «Das versteckte Tal» (Entwurf 29.11.2026, Entscheide des Besitzers in
- `kit_k6_gelaende.gd` – Kapitel 6 «Das versteckte Tal» (H6W, 29.11.2026): das Gelände westlich vom Bergtal-Rand – ohne Randproblem.
- `kit_k6_schlucht.gd` – Kapitel 6 (H6W, 29.11.2026): die Schlucht «Wo das Wasser singt» – das Set von kit_schlucht.gd mit den Daten
- `kit_k6_welt.gd` – Kapitel 6 «Das versteckte Tal» (H6W, 29.11.2026): die WELT des Tals westlich vom Bergtal-Rand – gebaut in die laufende
- `kit_k7.gd` – Kapitel 7: die Regeln des Kapitels (Schnittstelle wie kit_k6.gd). Aufgeteilt:
- `kit_k7_bellen.gd` – Kapitel 7, Station 6: Maggie unter dem Berg. maggie_gang: sie verschwindet im niedrigen Felsgang. bellen_folgen: sie läuft unten
- `kit_k7_daten.gd` – «Die Karte des Grossvaters» – Kapitel 7 «Das Tal der drei Steine» (22.12.2026, Ablauf-Plan Kapitel7_Ablauf_Plan.png): am Morgen
- `kit_k7_gelaende.gd` – Kapitel 7 (Probestück, 22.12.2026): das Gelände des verwinkelten Tals – nur Rechnung, kein Bild (das baut kit_k7_welt.gd).
- `kit_k7_kulissen.gd` – Kapitel 7: die KULISSEN des Tals (Teil von kit_k7_welt.gd, dort in bauen() gerufen): Felskanten (Stufe, Band, obere Spur), Trittsteine,
- `kit_k7_lia.gd` – Kapitel 7: Lia als Begleiterin auf dem ganzen Weg (Besitzer 22.12.2026: «Dabei Maggie und Lia»).
- `kit_k7_orte.gd` – Kapitel 7: die Orte des Ablaufs in Tal-Koordinaten [x, z] (x = Osten, z = Süden). Gehört zu kit_k7_gelaende.gd; Höhen dort mit
- `kit_k7_ring.gd` – Kapitel 7, Station 5: «Drei Steine». Der Ringstein ist der Kreis, die drei stehenden Steine sind die drei Punkte, der Strich
- `kit_k7_stufe.gd` – Kapitel 7, Station 2: die hohe Stufe zu dritt. raeuberleiter (Lia hebt die Figur, oben zieht sie sich hoch) → maggie_hinauf
- `kit_k7_welt.gd` – Kapitel 7 (Probestück, 22.12.2026): das BILD des verwinkelten Tals – gebaut in die laufende Szene «Bergtal», solange das
- `kit_k8.gd` – Kapitel 8: die Regeln des Kapitels (Schnittstelle wie kit_k7.gd). Aufgeteilt:
- `kit_k8_bruecke.gd` – Kapitel 8, Station 9, die grosse Szene: die natürliche Felsbrücke (O.BRUECKE.n Segmente, rund 36 m) bricht hinter einem ein.
- `kit_k8_daten.gd` – «Die Karte des Grossvaters» – Kapitel 8 «Das Tal der Hirten» (29.12.2026, docs/kapitel8/BAUPLAN_K8.md, Nr. k8-1): am Morgen nach
- `kit_k8_gelaende.gd` – Kapitel 8: das Gelände des Tals der Hirten – nur Rechnung, kein Bild (das baut kit_k8_welt.gd). Wie kit_k7_gelaende.gd: ein
- `kit_k8_griffe.gd` – Kapitel 8, Station 8: die bröckelnde Wand (9 m). Vorwärts (oder Springen / Aktion) = weiter zum nächsten Griff. Jeder Griff hält nur
- `kit_k8_kulissen.gd` – Kapitel 8: die KULISSEN des Tals der Hirten (Teil von kit_k8_welt.gd, dort in bauen() gerufen). Orte: kit_k8_orte.gd.
- `kit_k8_lia.gd` – Kapitel 8: Lia als Begleiterin auf dem ganzen Weg (Grundlage kit_k7_lia.gd: sie geht der SPUR der Figur nach, was die Figur
- `kit_k8_maggie.gd` – Kapitel 8, Station 6: Maggie sitzt auf einem Felsband fest. Über drei Kanten hinauf (gehen, Aktion oder Springen an der Kante,
- `kit_k8_orte.gd` – Kapitel 8: die Orte des Ablaufs in Tal-Koordinaten [x, z] (x = Osten, z = Süden), Schnittstelle für H2 bis H4. Höhen: O.boden(name)
- `kit_k8_ritz.gd` – Kapitel 8, Station 7: «Drei Zeichen». Unterwegs sind drei Ritzzeichen im Fels: ein Kreis, Punkte, ein Strich – die drei Teile
- `kit_k8_rutsche.gd` – Kapitel 8, Station 5: der Rand bricht, und alle drei rutschen das Geröll hinunter (15–20 s). Links / rechts weicht man den Felsen
- `kit_k8_stamm.gd` – Kapitel 8, Station 3: über den Baumstamm. Vorwärts gehen; zweimal knarrt er und dreht sich (zuerst kippt man nach rechts, dann
- `kit_k8_szene.gd` – Kapitel 8: das Gemeinsame der fünf Action-Szenen (kit_k8_stamm / _rutsche / _maggie / _griffe / _bruecke.gd).
- `kit_k8_welt.gd` – Kapitel 8: das BILD des Tals der Hirten – gebaut in die laufende Szene «Bergtal», solange das Kapitel läuft (das Bergtal selbst ist
- `kit_kammer.gd` – Die Kammer der Kristallkluft am Tschingelspitz (Kapitel 5, 29.11.2026): Felswände, Felsdach, eine Felsrippe aussen, der
- `kit_maggie.gd` – Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): Maggie als Begleiterin im neuen Spiel. Dieselbe Maggie wie in
- `kit_parcours.gd` – Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): der Parcours eines Kapitels aus seinen DATEN (kit_k2_daten.gd …) im
- `kit_pause.gd` – Nr. sim-62: was in der Pause der Kapitel steht (Karte des Grossvaters, das Feld selbst: spiel_pause.gd) und wann Ziel und Kompass beim
- `kit_regie.gd` – Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): die Kamera-Regie. Baut auf der Kamera-Mathematik der Trailer-Bühne
- `kit_schlucht.gd` – Abenteuer-Kit (Besitzer 21.11.2026, «Beides» – 1): eine eigene, von Hand gebaute Schlucht für Kapitel 2 – ein lokales
- `kit_spaet.gd` – Abenteuer-Kit: läuft nach den Figuren (process_priority 95) – Höhe, Wände, Aktionen, Kamera, Bildschirm (kit_abenteuer.gd spaet()).
- `kit_stand.gd` – Fortschritt von «Die Karte des Grossvaters» im neuen Modus (8 Kapitel, kit_abenteuer.gd) – Spielprüfung 22.12.2026, Fund P1:
- `kitrain.gd` – «KI trainieren» (3D-4.x, Wunsch des Besitzers): ein Knopf in der Karte «Testen» → «Trainingsbilder für eine eigene KI».
- `klang.gd` – Spielton (Besitzer 01.11.2026, Paket «Ton in den Spielen»): echte Geräusche, kurze Musik-Momente, Spannung, Überraschung,
- `kleidung.gd` – «Kleidung nach Jahreszeit» (Zweig real-kleidung, 31.10.2026, Entscheid des Besitzers): EINE Stelle, die sagt, was die Menschen
- `klein_netz.gd` – Kleine Objekte (Nr. haeuser-4): die Netze. Alles selbst gebaut, ohne Bilddatei; einmal gebaut, dann gemerkt.
- `klein_orte.gd` – Kleine Objekte (Nr. haeuser-4): was für ein Boden ist wo, und was steht dort fest (Beete, Töpfe, Obstkisten, Holzstapel)? Nur lesen:
- `klein_streu.gd` – Kleine Objekte (Nr. haeuser-4): Steine, Zapfen, Laub, Pilze, Kraut, Blumen, Sträucher, Schilf, Treibholz, Heu, Becher, Bretter und Beete in
- `kompakt.gd` – 3D-4.x «Vier kompakte Szenen» (Besitzer, 31.10.2026): je rund 200 × 200 m, jede mit eigenem Charakter und mehreren
- `kompakt_dorf.gd` – 3D-4.x «Bergdorf mit Stellplatz» (kompakt.gd): ein kleines Bergdorf an der Passstrasse, als Ort im Bergtal am Taleingang
- `kompakt_festival.gd` – 3D-4.x «Festival-Gelände» (kompakt.gd, eigene Welt): eine flache Wiese, rund 200 × 200 m, mit Hauptbühne und kleiner
- `kompakt_hof.gd` – 3D-4.x «Bauernhof mit Hofladen und Stellplätzen» (kompakt.gd): ein Hof im Flachland, als Ort im Ferienpark am See am
- `kompakt_pfadi.gd` – 3D-4.x «Pfadilager im Wald» (kompakt.gd): eine Lichtung in dichtem Wald, rund 200 × 200 m (allein), als Ort im Bergtal die Waldlichtung (Radius 60 m). Sarasani…
- `kontaktschatten.gd` – «Figuren matt» (Idee #45, 28.11.2026): ein weicher Kontaktschatten unter den Füssen jeder menschlichen Figur
- `kopf.gd` – Der gemeinsame Kopf (Besitzer 01.11.2026: «ein Kopf, überall gleich» – Gegenstück zu MoveEye Teil 639t und dem Pi-Fenster):
- `kopf_selbst.gd` – «Kopf steuern» ohne MoveEye (Besitzer 12.11.2026): ist MoveEye NICHT verbunden, drehen die Pfeile, ⌂, das Ziehen im Bild
- `labor_web.gd` – «Roboter-Labor im Browser» (Besitzer 28.11.2026): die Hauptszene (labor.tscn) der eigenen kleinen Web-Ausgabe
- `laden.gd` – «Bergtal wird geladen …» mit Herzschlag (Nr. sim-59), solange ein gewählter Platz aufgebaut wird (main.platz_laden).
- `laser.gd` – 3D-3.96: «Blickrichtung» for beginners (wish of the owner): a red laser beam from the head of MoveEye in the direction the
- `legende.gd` – Controller-Legende verschiebbar und ausblendbar (Besitzer 29.11.2026, 19:00): die Anzeige des Controllers (padhud.gd: Chips
- `licht.gd` – «Licht & Nacht» (Zweig real-licht, 31.10.2026): Himmel und Lichter wie echt - nachts zählt MoveEye am meisten.
- `life.gd` – Daily life (3D-3.27): who comes when. Animals and people come at their own times of the day (fox and badger at
- `linse.gd` – Paket «Wetter physikalisch» (Zweig real-wetter): Tropfen und Beschlag auf der Linse einer Kamera – ein eigenes Overlay mit
- `liveview.gd` – Live picture of a camera below the overview map (from 3D-3.34): camera 1, camera 2 or the thermal picture, size
- `localplay.gd` – 3D-3.77: play here at the PC - no phone needed. A player like the ones on the phones (game.gd, kind «local»):
- `maggie_einfach.gd` – Maggie aus Grundformen, «einfach» (Grafik «einfach» / Lite, Raspberry Pi; Besitzer 01.11.2026): statt einzelner Kugeln und
- `maggie_gefahr.gd` – «Maggie und der Bergkristall» · Paket S3: böse Tiere, Schutzdinge, Grusel-Stimmung und Jahreszeit-Tipps
- `maggie_helfer.gd` – «Maggie und der Bergkristall» – die lieben Tiere (Paket S2, Besitzer 31.10.2026). Werden von maggie_hund.gd gebaut und
- `maggie_hund.gd` – «Maggie und der Bergkristall» (Besitzer 31.10.2026, Paket S2 «Maggie + liebe Tiere»): Maggie, der Familienhund.
- `maggie_modell.gd` – Maggie mit Skelett (Besitzer 01.11.2026, «Maggie realistischer»), ab Grafik «mittel» (nicht Lite / «einfach»):
- `maggie_spiel.gd` – «Maggie und der Bergkristall» spielt sich wie das erste Spiel «Die Karte des Grossvaters» (kit_*.gd; Besitzer 29.11.2026, 13:24).
- `maggie_story.gd` – «Maggie und der Bergkristall» (Besitzer, 31.10.2026) – eine Geschichte für Kinder (ca. 12) im Bergtal. Paket S1 «Rahmen».
- `maggie_vorfuehrung.gd` – Vorführmodus «Maggie und der Bergkristall» (Besitzer, 31.10.2026): eine Simulation spielt die ganze Geschichte, man schaut
- `maggie_welt.gd` – «Maggie und der Bergkristall» – die Dinge der Welt (Paket S1 «Rahmen»): Daten der vier Regionen (Jahreszeiten),
- `maggie_zwei.gd` – «Maggie und der Bergkristall» für zwei Spieler (Besitzer, 31.10.2026): ein Bildschirm, zwei Controller, einfache Bedienung –
- `maggie_zwei_team.gd` – «Maggie und der Bergkristall» für zwei Spieler - die Zwei-Spieler-Bausteine (zwei_bausteine.gd) eingebaut (Besitzer 31.10.2026).
- `main.gd` – MoveEye 3D simulator - scenes: camping place, forest, car park, garden, funny place, wildlife watching (scenes.gd)
- `main_einstellungen.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): die Einstellungen (Controls): add_control, die Liste aller Regler und Schalter, Reihenfolge, Laden und Spei…
- `main_kamera.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): die Kamera-Ausgabe: Linsen-Bild, Wärmebild-Abgleich, Bilder für MoveEye (JPEG), die Ansicht als Bild für di…
- `main_menues.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): die Menüs und das Fenster: Seitenleiste mit den Karten, Ansichts-Leiste, Aufklappen, Suche, Kinder-Modus, V…
- `main_start.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): Start, Qualität und Grafik: Grafikstufe, Lite, Leistung, Neustart-Argumente, Fenster, Updates, Autostart.
- `main_status.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): Netzwerk und Status: Statuszeile, Gruppen-Symbole der Karten, Abgleich der Bedienelemente, Rechnername.
- `main_steuerung.gd` – Teil von main.gd (Vorschlag 24 «main.gd zerlegen»): die Fernsteuerung: alle /control-Aktionen (Fenster, Web-Seite von MoveEye, Tests).
- `markierkarte.gd` – «📍 Markier-Karte» (Vorschau, MoveEye mw-markier-karte): eine gedruckte Karte mit einem grossen ArUco-Marker und einem
- `maschinen.gd` – Maschinen und Geräte in der Welt (Nr. sim-74), selbst gebaut mit dem Baukasten haeuser_netz.gd: ein Netz je Gegenstand, vorn = +z,
- `maschinen_orte.gd` – Stellt die Maschinen und Geräte (Nr. sim-74, maschinen.gd) in die Orte: wenige je Ort, passend zur Jahreszeit. Die Welten rufen
- `mehr.gd` – 3D-4.2x «Mehr» (Wunsch des Besitzers 30.10.2026): der Simulator übernimmt die Seite «Mehr» von MoveEye (525 / 584 / 516 / 586 /
- `mehr_icons.gd` – 3D-4.2x «Mehr» (Wunsch des Besitzers 30.10.2026): gezeichnete Symbole für «Mehr», Rückmeldung, Selbstdiagnose, Protokoll,
- `menschen.gd` – P10 «Menschen-Verhalten» (Zweig real-menschen, 31.10.2026): Besucher bewegen und verhalten sich wie echte Menschen auf
- `menschen_stil.gd` – «Figuren menschlicher» (01.11.2026): Vielfalt der Menschen - zufällig, aber pro Szene gesteuert. EINE Stelle für alle
- `mikrofon.gd` – Paket «PIR, Mikrofon & Umgebungsgeräusche» (Zweig real-pir-ton, 31.10.2026): das USB-Mikrofon vorne oben am Gehäuse
- `mikrofon_klang.gd` – Erzeugte Klänge der Umgebungsgeräusche (mikrofon.gd, am PC hören): kurze Schleifen, alle etwa gleich laut (RMS −20 dBFS),
- `mini.gd` – Mini window: when the simulator window is minimized, it becomes a small box in the corner of the screen instead
- `minimap.gd` – Overview map in the corner of the view (from 3D-3.12): north up, MoveEye in the middle, what the cameras see (cones),
- `mover_fahrwerk.gd` – «Fahrwerk» des Movers (Wunsch des Besitzers 20.12.2026: geländegängig, Federung, Ballonreifen):
- `mover_folge.gd` – «🎒 Folge mir» (MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026): was der Simulator dafür rechnet – ein Kind von main
- `musik_wahl.gd` – Spiel-Ton, Auswahl «Musik» (Nr. sim-78): Ruhig (wie früher), drei Wanderstücke, Abwechselnd oder Radio Pilatus. Ein Kind von klang.gd.
- `mw_logo.gd` – 3D-3.62: the orange MoveEye symbol (like «Classic» in MoveEye) at the top left of the panel.
- `mwpc.gd` – «MoveEye auf diesem PC» (from 3D-1.9): runs the real MoveEye next to the simulator, without a Raspberry Pi, so that
- `nachtlauf.gd` – Nacht-Testlauf (Paket «Nacht-Testlauf», Besitzer 31.10.2026): MoveEye (Seite «Sim», nur der Besitzer) startet eine ganze
- `net.gd` – The connection to MoveEye: a small HTTP server with the same protocol as motionwatch_sim_interface.py
- `neu_data.gd` – generated from «Lies mich.txt» by neugen.py - the NEU IN blocks for the popup «Neu in dieser Version» (news.gd)
- `news.gd` – «Neu in dieser Version» (3D-3.82; neu gebaut für Sim 3.130.0, Besitzer 23.12.2026 15:24, gleich wie MoveEye 5.27.0 Teil 137):
- `objects.gd` – 3D-3.86: alle Dinge, die die KI von MoveEye kennt (die 80 COCO-Klassen), als Gegenstände für das Inventar - einfach aus
- `objekte_neu.gd` – 3D-4.x «Gegenstände» (Wunsch des Besitzers, 30.10.2026): mehr Dinge für den Katalog - Obst & Essen, Wertsachen zum Stehlen,
- `objekte_plus.gd` – 3D-4.x «Gegenstände» (Wunsch des Besitzers, 30.10.2026): was die neuen Dinge des Katalogs (objekte_neu.gd) können.
- `overlay3d.gd` – 3D-3.83 (Makeover 10 + 11), nur für den Bediener (HELPER_LAYER - die Kameras von MoveEye sehen nichts davon):
- `pad_lernen.gd` – «Controller anlernen» (Nr. sim-71): Controller, die Godot nicht oder falsch kennt. Der Besitzer drückt einmal jede Taste (Fenster:
- `pad_lernen_fenster.gd` – Das Fenster «Controller anlernen» (Nr. sim-71, pad_lernen.gd): fragt eine Taste nach der anderen ab. Überspringen: Taste im Fenster,
- `padhud.gd` – 3D-4.13: what the game controller shows on the screen (padmap.gd), drawn the same in the window and in the game at the PC:
- `padmap.gd` – 3D-4.13 «Ein Controller-Konzept» (wish of Elektro 30.10.2026): ONE mapping of the game controller for the whole simulator
- `padroles.gd` – 3D-4.13 «Controller zuteilen» (padmap.gd): every controller presses A to join and chooses its role with ◀ ▶ - Wächter
- `pads.gd` – Die eine Liste der angeschlossenen Controller (Nr. sim-45): alle Stellen fragen hier, keine fragt Godot direkt. Eine SpaceMouse meldet
- `padtest.gd` – 3D-3.97: «Controller testen» - both sticks as circles: grey dot = what the stick sends, ring = rest position + dead zone,
- `padview.gd` – «Controller-Ansicht» of MoveEye (MoveEye part 538, wish of the owner 29.10.2026): a phone / tablet shows the live picture
- `parcours.gd` – 3D-4.18 (Entwurf; Plan des Besitzers 30.10.2026, docs/Verfolgungs_Parcours.md): «Verfolgungs-Parcours» - the following mode of
- `park_baeume.gd` – Bäume statt Kugeln (Nr. haeuser-3 Punkt 3, haeuser-8): Ferienpark, Bergdorf, Hofladen, Pfadilager, Festival. Die Bibliothek
- `park_boote.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): Boote mit gewölbtem Rumpf. Ruderboot, Pedalo, Segelboot, umgedrehtes Boot am Ufer, versunkenes Boot.
- `park_einbau.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): bringt Boote, Spielplatz, Hecken, Brunnen, Bänke und Lampen in die Welten. Die alten Teile werden weiter
- `park_netz.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): Baukasten für Boote, Spielplatz, Hecken, Brunnen, Bänke und Lampen. Wände, Kisten und Stäbe kommen aus
- `park_spielplatz.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): Spielgeräte aus Rundholz, Brettern und lackiertem Stahl. Schaukel, Rutschbahn, Sandkasten, Klettergerüst,
- `park_wege.gd` – Park-Dinge (Nr. haeuser-3, Punkt 7): Hecke, Dorfbrunnen aus Stein, Brunnen-Trog der Alp, Bank mit Gusseisen, Laternen.
- `patrol.gd` – 3D-3.61: «Patrouille» - the mover drives MoveEye round a fixed route (points set with the mouse) or to random
- `pflanzen_spiel.gd` – «Pflanzen im Spiel» (Nr. sim-37): Aus · Ruhig · Normal (main.pflanzen_spiel, gespeichert, ab Werk Normal). Umschaltbar im
- `phone.gd` – Phone / tablet simulator inside the simulator: the real web page of MoveEye, as on a phone or a tablet, upright or
- `pir.gd` – Paket «PIR, Mikrofon & Umgebungsgeräusche» (Zweig real-pir-ton, 31.10.2026): der Bewegungsmelder AM GERÄT wie echt.
- `planner.gd` – Aufstell-Planer (3D-3.44): where should MoveEye stand? A map from above of the place: what the head camera can see
- `power.gd` – Simulator-Werte (30.10.2026, Wunsch des Besitzers): what MoveEye would measure on the real device, simulated here and sent with
- `privatplatz.gd` – Privatsphäre am eigenen Platz (Wunsch des Besitzers Nr. 2, 07.11.2026): normale Besucher meiden deinen Platz – den
- `protokoll.gd` – 3D-4.2x «Mehr» → Protokoll (Wunsch des Besitzers 30.10.2026): die letzten Ereignisse und Fehler des Simulators – Start,
- `pruefstand.gd` – Prüfstand auf diesem PC (3D-3.49): misst die Erkennung von MoveEye mit den festen Testläufen (testrun.gd), hier auf
- `ps5_bruecke.gd` – PS5-Brücke (Besitzer 19.12.2026, Vertrag docs/PS5_Bruecke_Schnittstelle.md): das Live-Bild eines PS5-Spiels (Remote Play mit
- `qr.gd` – QR code (byte mode, error correction M) for the join address of the game - after the encoder of MoveEye
- `quality.gd` – 3D-4.25 «Lite» (Wunsch des Besitzers 31.10.2026): die leichte Grafik-Stufe desselben Simulators, damit er auf einem Raspberry Pi 5
- `quick.gd` – 3D-3.86: «Schnellzugriff» - seit Nr. sim-63 (Besitzer 29.12.2026) die Seite der ersten Zeile im Bedienfeld: grosse Kacheln für das, was man oft braucht. Ein Kl…
- `realism.gd` – 3D-3.94: the cameras like real ones - and like YOUR real one.
- `recorder.gd` – Recording and replay (3D-3.27): an interesting situation (who walked where, how, at which time of day, in which
- `replay.gd` – Alarm-Rückblick in 3D (3D-3.44): MoveEye sends what its camera saw around an alarm - where its head looked and where in
- `roboter_anzeige.gd` – Roboter-Labor: Physik-Anzeigen in der 3D-Welt (Besitzer 22.11.2026)
- `roboter_autopower.gd` – Roboter-Labor «Auto-Power» (Nr. sim-68, 30.12.2026): der Roboter sieht das Gelände vor sich und hilft sich selbst.
- `roboter_bewegung.gd` – Roboter-Labor: Bewegungen des Segment-Roboters (roboter_modell.gd) - Bein-Rechnung (inverse Kinematik), fertige Posen.
- `roboter_fahrzeug_anzeige.gd` – Roboter-Labor, Fahrzeuge: Anzeigen in der 3D-Welt (Besitzer 21.12.2026 Nr. 46) - gleiche Schnittstelle wie roboter_anzeige.gd
- `roboter_fahrzeug_bewegung.gd` – Roboter-Labor: Fahren der Fahrzeuge (roboter_fahrzeug_modell.gd, Besitzer 21.12.2026 Nr. 46). Gleiche Schnittstelle wie die
- `roboter_fahrzeug_form.gd` – Roboter-Labor: das Aussehen von Quad und Mover (Besitzer 22.12.2026, Stil «Expedition», Vorlage Skizze 2). NUR BILD: Masse,
- `roboter_fahrzeug_gelaende.gd` – Roboter-Labor: Gelände für die Fahrzeuge (Besitzer 21.12.2026 Nr. 46: «Schlamm, Schnee, Fels, Hang», Hang mit einstellbarer
- `roboter_fahrzeug_modell.gd` – Roboter-Labor: Fahrzeuge mit Rädern (Besitzer 21.12.2026, Nr. 46): «Quad» (4 Räder, jedes Rad einzeln an einer Schwinge mit
- `roboter_fahrzeug_seiten.gd` – Roboter-Labor: das Bedienfeld der Fahrzeuge (Quad, Mover; Besitzer 21.12.2026 Nr. 46). Gleiche Seiten wie bei
- `roboter_fahrzeug_sprung.gd` – Roboter-Labor, Quad und Mover: Turbo und Sprung im Power-Mode (Nr. sim-68, 30.12.2026).
- `roboter_fahrzeug_wagen.gd` – Roboter-Labor: der «Wanderwagen» (Besitzer 22.12.2026, Schritt 1 von 2): motorisierter Gepäckwagen mit 2 Rädern (Ø 50 cm,
- `roboter_fahrzeug_wagen_aufbau.gd` – Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkte 3 bis 5): die Hülle für alles, was auf den Wagen kommt - Zelt (…_wagen_zelt.gd), Licht
- `roboter_fahrzeug_wagen_bewegung.gd` – Roboter-Labor, Wanderwagen (Besitzer 22.12.2026): der Fahrbefehl geht an die FIGUR (gehen, stehen, abbiegen), nicht an die
- `roboter_fahrzeug_wagen_buegel.gd` – Roboter-Labor, Wanderwagen Schritt 2: der Zugbügel. Der Wagen fährt auf seinen drei Rädern (roboter_fahrzeug_wagen_fahren.gd: Antrieb, Lenkung,
- `roboter_fahrzeug_wagen_fahren.gd` – Roboter-Labor, Wanderwagen Schritt 2: Umbau zwischen den Modi, Fahrantrieb und Mitfahren. Entsteht mit set_modus() des Wagens
- `roboter_fahrzeug_wagen_hangschutz.gd` – Roboter-Labor, Wanderwagen Schritt 2: der Hangschutz beim Mitfahren und am Zugbügel (gebraucht von roboter_fahrzeug_wagen_fahren.gd).
- `roboter_fahrzeug_wagen_klapprad.gd` – Roboter-Labor, Wanderwagen Schritt 2: das Klapprad (Ø 30 cm), das vorne ausfährt - Bodenkraft, Lenkung und Bild. Gebraucht von
- `roboter_fahrzeug_wagen_licht.gd` – Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 4): Licht. Vorne und hinten sitzt je eine Leiste mit Weiss, Rot und Blinker: das Weisse
- `roboter_fahrzeug_wagen_mast.gd` – Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 5): MoveEye auf einem Mast, abnehmbar, in zwei Höhen (STUFEN). Der Mast steckt in einer Hülse
- `roboter_fahrzeug_wagen_seiten.gd` – Roboter-Labor: das Bedienfeld des Wanderwagens (Besitzer 22.12.2026, Schritt 2: Nr. robi-4) - gleiche Seiten wie Quad und Mover
- `roboter_fahrzeug_wagen_zelt.gd` – Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 3): das Zelt auf dem Deckel. Zwei Klappen (je 50 cm) liegen auf dem Deckel und
- `roboter_fahrzeug_wanderer.gd` – Roboter-Labor, Wanderwagen: die gehende Figur, die den Wagen zieht (nur Bild, einfache Körper; Besitzer 22.12.2026). Sie steht
- `roboter_feedback.gd` – «Feedback» im Roboter-Labor im Browser (Besitzer, Fragebogen 29.11.2026 00:25): Art Fehler / Wunsch / Lob / Frage,
- `roboter_gelaende.gd` – Roboter-Labor: der Boden mit Raster und die Prüfstrecken (Besitzer 22.11.2026: Rampe, Stufe, Kies, Graben).
- `roboter_ki_gang.gd` – Roboter-Labor: Gang-KI Stufe 1 «Sehen» + Stufe 2 «Setzen» (Besitzer 28.11.2026 14:36; Schnittstelle mit Helfer B:
- `roboter_ki_lernen.gd` – Gang-KI Stufe 3 «Lernen» (Besitzer 28.11.2026 14:36, Schnittstelle in gang_ki_schnittstelle.md): der Roboter merkt sich pro
- `roboter_klassisch_bewegung.gd` – Roboter-Labor: Bewegungen der klassischen Laufroboter (roboter_klassisch_modell.gd, Besitzer 28.11.2026 14:40).
- `roboter_klassisch_modell.gd` – Roboter-Labor, klassische Laufroboter (Besitzer 28.11.2026, Fragebogen 14:40): «Vierbeiner» (ein Körper, 4 Beine, wie
- `roboter_labor.gd` – «Roboter-Labor» (Besitzer 22.11.2026, Fragebogen 15:36–15:40): eine eigene kleine 3D-Welt für den Segment-Roboter des
- `roboter_masse.gd` – Roboter-Labor, Grösse 2× und 4× (Nr. sim-67, 29.12.2026): der Stellvertreter des Modells für die Steuerungen (Bewegung,
- `roboter_menue.gd` – Roboter-Labor: das Menü als Seiten (Nr. sim-69, Besitzer 30.12.2026: «vereinfacht, klein, Optionen nur, wenn sie gebraucht werden»).
- `roboter_modell.gd` – Roboter-Labor (Besitzer 22.11.2026, Fragebogen 15:36–15:40): der Segment-Roboter des Besitzers als Physik-Modell.
- `roboter_pro_arm.gd` – Roboter-Labor «Vierbeiner Pro»: der Kamera-Arm (Besitzer 23.12.2026). 3 Antriebe (ay schwenken, ah heben, ak knicken); die Kamera
- `roboter_pro_bewegung.gd` – Roboter-Labor «Vierbeiner Pro»: Bein-Rechnung, Füsse, Gangarten, Rückenlage (roboter_pro_modell.gd, Besitzer 23.12.2026).
- `roboter_pro_klettern.gd` – Roboter-Labor «Vierbeiner Pro», Schritt 2: Klettern (Besitzer 23.12.2026, 21:18). Kein Takt wie beim Gehen, sondern Tritt für
- `roboter_pro_modell.gd` – Roboter-Labor «Vierbeiner Pro» (Besitzer 23.12.2026, 21:18): ein eigener, grösserer Laufroboter; der «Vierbeiner» (k4) bleibt.
- `roboter_pro_seiten.gd` – Roboter-Labor «Vierbeiner Pro»: was im Labor nur für ihn gilt - Aufbau (bauen), Bedienfeld-Gruppen, Tasten und Controller
- `roboter_pro_sprung.gd` – Roboter-Labor «Vierbeiner Pro»: der Sprung im Power-Mode (Nr. sim-67, 29.12.2026). Er duckt sich, stösst sich mit allen vier Beinen
- `roboter_robi_antrieb.gd` – Roboter-Labor «Robi» (Nr. robi-1): die Zwischenschicht. Das Labor, die Steuerung und die Höhle sprechen mit ihr wie mit jeder
- `roboter_robi_anzeige.gd` – Roboter-Labor «Robi» (Nr. robi-1): die Physik-Anzeigen wie bei den anderen (Schwerpunkt, Stützfläche, Kipp-Reserve, Ziel);
- `roboter_robi_aufstehen.gd` – Roboter-Labor «Robi»: nach einem Sturz selbst aufstehen (roboter_robi_modell.gd, freigegeben, Nr. robi-1).
- `roboter_robi_bewegung.gd` – Roboter-Labor «Robi»: Gleichgewicht, Stehen, Gehen (roboter_robi_modell.gd, freigegeben, Nr. robi-1). Alles in Metern.
- `roboter_robi_form.gd` – Roboter-Labor: das Aussehen von Robi (Besitzer 29.12.2026, freigegeben, Nr. robi-1, Entwurf A «Wanderer», Stil «Expedition» wie Quad
- `roboter_robi_kunst.gd` – Roboter-Labor «Robi»: Kunststücke (Schritt 2, freigegeben, Nr. robi-3): Rolle vorwärts und Salto rückwärts.
- `roboter_robi_labor.gd` – Roboter-Labor «Robi» (Nr. robi-1): das Modell, wie das Labor es braucht. Körper, Antriebe und Bein-Rechnung stehen
- `roboter_robi_masse.gd` – Roboter-Labor «Robi», Grösse 2 × und 4 × (Nr. sim-67 / robi-1): der Stellvertreter des Modells für Gleichgewicht, Gang, Aufstehen und
- `roboter_robi_modell.gd` – Roboter-Labor «Robi» (Besitzer 29.12.2026, freigegeben, Nr. robi-1): ein Zweibeiner, 1.8 m gross, 26 Antriebe, aufrecht im
- `roboter_robi_rennen.gd` – Roboter-Labor «Robi»: Rennen mit Flugphase (roboter_robi_modell.gd, freigegeben, Nr. robi-3). Alles in Metern.
- `roboter_robi_seiten.gd` – Roboter-Labor «Robi» (Nr. robi-1): was im Labor nur für ihn gilt - Aufbau (bauen), Bedienfeld-Gruppen, Tasten und Controller
- `roboter_robi_sprung.gd` – Roboter-Labor «Robi»: der beidbeinige Sprung aus dem Stand, hoch und weit (roboter_robi_modell.gd, freigegeben, Nr. robi-3).
- `roboter_robi_zieher.gd` – Roboter-Labor, Wanderwagen: Robi geht an der Deichsel statt der Figur (freigegeben, Nr. robi-3 Punkt 5 und robi-6). Auswahl «Wer
- `roboter_sechs_klettern.gd` – Roboter-Labor «Sechsbeiner»: im Power-Mode steile Felsen hinauf (Nr. sim-68, 30.12.2026). Kein Takt wie beim Gehen, sondern Tritt
- `roboter_segment_koennen.gd` – Roboter-Labor: das Können der Segment-Roboter (Nr. sim-68), gemessen am 8-Segmenter. Alles nur mit den Antrieben.
- `roboter_start.gd` – Roboter-Labor direkt öffnen (Kachel «🤖 Roboter-Labor» der Homepage, Besitzer 22.11.2026): Startoption --roboter, im
- `roboter_steuerung.gd` – Roboter-Labor: Steuerung (Besitzer 23.11.2026, freigegeben 28.11.2026) - Tastatur, Controller (Godot-Joypad) und Maus.
- `roboter_stick.gd` – Virtueller Stick fürs Roboter-Labor (Besitzer 28.11.2026 14:47): eine Komponente, mehrfach nutzbar (untere Leiste, Seite
- `roboter_symbole.gd` – Roboter-Labor: Symbole der Knöpfe als kleine Bewegungs-Skizzen (Besitzer, Fragebogen 28.11.2026 23:38) - keine Emojis,
- `rover_pad.gd` – Driving the mover in the simulator itself (from 3D-3.15): a green stick at the bottom right (drag with the mouse:
- `ruhebild.gd` – Ruhebild (MoveEye 639y): a calm background - dark gradient, two mountain ridges, a few faint stars - for the update window
- `scenes.gd` – The scenes of the 3D simulator (from 3D-1.5): camping place, forest, car park, garden with house, a funny place and
- `schlucht_optik.gd` – Landschaft (Besitzer 23.12.2026, 21:01 und 23:32): Kapitel 2 (Schlucht), 4 (Couloir) und 5 (Grat) im Stil von Kapitel 7 – NUR DAS BILD.
- `schnee.gd` – «Tiefer Schnee» (Nr. haeuser-3, Punkt 2): eine Schneefläche über dem Boden mit Verwehungen, Spuren und Flocken im Wind.
- `schnee_dinge.gd` – Schnee auf festen Dingen (Nr. haeuser-3, Punkt 2): legt rund um die Ansicht eine zweite Schicht (material_overlay,
- `schnittstelle.gd` – Schnittstelle zu MoveEye (Aufräumen 2, Besitzer 30.10.2026): eine Feldliste für beide Seiten (res://schnittstelle.json).
- `schoen_netz.gd` – Grafik «Campingplatz» (Besitzer 22.12.2026): Baukasten für Dinge aus EINEM Netz (scripts/camping_schoen.gd). Alle Teile eines
- `seiten.gd` – Nr. sim-63 «Menüs als Seiten»: eine Karte oder ein Teil des Bedienfelds geht als eigene Seite auf («‹ Zurück», grosser Titel).
- `seiten_inhalt.gd` – Nr. sim-63 «Menüs als Seiten»: was auf den Seiten steht – Wichtiges, «Mehr <Name>», kurze Namen, Text hinter dem ⓘ.
- `servo.gd` – «Servo-Mechanik» (Zweig real-servo, 31.10.2026): die beiden Kopf-Servos (Schwenken / Neigen) wie zwei echte MG90S - Teil
- `servo_typ.gd` – Servo-Typ pro Achse (Sim 3.101.0, wie MoveEye 4.89.0 Teil 639zzzzzzzzzzv; Regel 10 «gleiche Menüs in MoveEye und Simulator»).
- `sicherung.gd` – Paket «Sicherung im Simulator» (Besitzer 01.11.2026): System → Sicherung, bedient wie die Sicherung von MoveEye
- `simint.gd` – Simulator «wie echt» für MoveEye (Entwurf 30.10.2026, Wunsch des Besitzers) – vier Dinge, die bisher fehlten:
- `simreal.gd` – 3D-4.4 «simreal»: the simulator closer to the real device (Pi 5 + Camera Module 3 NoIR + Thermal-90) - every part can
- `sleeper.gd` – 3D-3.96: the person in the bed of the bedroom scene - to test the wake-up alarm of MoveEye 2.98.9 (gestures at the
- `smalltv.gd` – Virtueller Zusatz-Bildschirm «GeekMagic SmallTV Ultra» (Plan des Besitzers 30.10.2026, docs/SmallTV_Anzeige_Plan.md):
- `spacemouse.gd` – SpaceMouse Pro als zusätzliche Steuerung (Freigabe Nr. sim-39). Der normale Controller bleibt, wie er ist, und geht daneben weiter.
- `spacemouse_anzeige.gd` – SpaceMouse: oben in der Mitte ein kleines Feld mit Symbolen, was die Kappe gerade bewegt (Nr. sim-76). Das Aktive leuchtet, die anderen zeigen,
- `spacemouse_belegung.gd` – SpaceMouse Pro: was die Tasten tun (Freigabe Nr. sim-55). Drei Belegungen: «ansicht» (überall ausserhalb des Labors), «laufroboter» und
- `spacemouse_bild.gd` – Die SpaceMouse Pro von oben, gezeichnet (Nr. sim-55). Zwei Orte: klein und halb durchsichtig über dem Bild (spacemouse.gd, MENU lang = ein /
- `spacemouse_einrichten.gd` – SpaceMouse unter Linux ohne Terminal einrichten (Freigabe Nr. sim-48). Fehlt das Leserecht, fragt der Simulator «SpaceMouse einrichten?».
- `spacemouse_fenster.gd` – «Eigene Belegung» der SpaceMouse (Nr. sim-55): oben die Belegung wählen, im Bild der Maus eine Taste antippen (oder an der SpaceMouse
- `spacemouse_spiel.gd` – SpaceMouse, vierte Belegung «Spiel» (Nr. sim-56): in Spielen, Geschichten und Menüs meldet sich die SpaceMouse wie ein normaler Controller.
- `spiel_anzeigen.gd` – Nr. sim-62: welche Anzeige beim Gamen gerade nötig ist («Anzeigen»: Automatisch, Immer, Aus; Einstellung spiel_anzeigen).
- `spiel_karte.gd` – Nr. sim-62: «Karte» in der Pause: die Übersichtskarte gross, mit dem eigenen Ort (weisser Pfeil) und dem Ziel (gelb).
- `spiel_optionen.gd` – Nr. sim-62: die kurzen Optionen in der Pause (spiel_pause.gd): Spiel · Steuerung · Bild · Ton · Anzeigen. Nichts davon wird hier
- `spiel_pause.gd` – Nr. sim-62: überall dieselbe Pause: Weiter · (Extras) · Karte · Spielstand · Optionen · Beenden.
- `spielbereich.gd` – Spielbereich (Besitzer 31.10.2026, Paket «Spielbereich»): ein eigener Startbildschirm «Spielen» – wie der Reiter «Spielen»
- `spielstand.gd` – Spielstand (Paket A6, Besitzer 31.10.2026): drei Spielstand-Plätze für die Familie, ein Level für alles, automatisches
- `spieltest.gd` – Spieltest-Assistent (Besitzer 31.10.2026, Paket «Spieltest-Assistent»): beobachtet die Spielmodi, notiert, was passiert, und
- `statisten.gd` – Paket «Statisten (Hintergrund-Figuren)» (Zweig real-statisten, 31.10.2026): die Leute im Hintergrund ohne Story-Rolle –
- `statusled.gd` – Status-LED und Tasten des Geräts (Entscheide des Besitzers 30.10.2026 21:55, MoveEye Teil 163a / 599c):
- `stil_apple.gd` – Sim 3.118.0 (Besitzer 21.12.2026, wie MoveEye Teil 639zzzzzzzzzzzzzv): Stil «Klassisch / Apple» für das Bedienfeld und die Fenster.
- `stil_fels.gd` – Stil «Landschaft» (Probestück 23.12.2026), Teil Fels: der bemooste, geschichtete Kalkfels von Kapitel 7 (shaders/k7_fels.gdshader)
- `stil_krone.gd` – Stil «Landschaft», Teil Riesenarve (Besitzer 24.12.2026, 03:04: «feinere Blattbüschel, sichtbarer Stamm und Äste, Krone höher, Farbe
- `stil_licht.gd` – Stil «Landschaft» (Probestück 23.12.2026, Optik von Kapitel 7 für die anderen Kapitel), Teil Licht: warme Sonne, klare, kühle
- `stil_wasser.gd` – Stil «Landschaft» (Probestück 23.12.2026), Teil Wasser: Bäche mit Tiefe und Strömung, Wasserfälle mit Fäden und Gischt, kleine
- `stil_wiese.gd` – Stil «Landschaft» (Probestück 23.12.2026), Teil Boden und Wiese, für offene Täler auf einem 4-m-Höhenraster (Kapitel 6):
- `surprise.gd` – 3D-3.75: «Überraschungsnacht» - during the night, now and then something unexpected happens: a power cut (all lamps
- `symbole.gd` – 3D-4.22 (Angleichen, Besitzer 30.10.2026): gezeichnete Symbole statt fehlender Emoji.
- `szenenplus.gd` – 3D-4.x «Neue Szenen» (Besitzer, 30.10.2026): three scenes that train weak points of MoveEye,
- `tablet.gd` – Schalter «Tablet» (Nr. sim-64 und sim-65): der Simulator lässt sich mit dem Finger bedienen. Aus = alles genau wie bisher.
- `tal_optik.gd` – Landschaft (Besitzer 24.12.2026, 03:04): Kapitel 1 (Hütte Alp Tschuggen) und 3 (Gumpisee) im Stil von Kapitel 6 und 7 – NUR DAS BILD.
- `tasten.gd` – Tasten statt Mausrad (Wunsch des Besitzers, 01.11.2026: Touchpad ohne Scrollfunktion am Linux-PC). Alles, was das Mausrad kann,
- `templates.gd` – 3D-3.82: «Vorlagen» - every way to get a ready-made world into the simulator, in one window with four tabs:
- `testkanal.gd` – Testkanal (Besitzer 21.11.2026: «Dateien schieben ist mühsam»): in Mehr → Updates (Karte System → Updates, nur «Experte», nie
- `testrun.gd` – Test run with evaluation (from 3D-2.6): a fixed sequence of phases (day, wind and clouds, night with insects, rain at
- `thermsensor.gd` – «Wärmebild wie echt» – das Wärmebild-Modul wie das echte (Paket P2, 31.10.2026, Besitzer).
- `tier_modell.gd` – «Flora und Fauna»: Tiere als echte Modelle mit Skelett und eigenen Bewegungen (Phase 1: der Fuchs; Paket 3 «Tiere echt»:
- `tier_stehend.gd` – Die stehenden Tiere der Höfe (bib_objekte.gd «cow», «goat», «sheep»: Ferienpark, Hofladen) als Modell mit Skelett (haeuser-3,
- `tiere.gd` – Paket «Tiere» (Realismus, 31.10.2026): die Tiere verhalten sich wie echte - wichtig für die Fehlalarme von MoveEye.
- `ton_ausgang.gd` – Ton-Ausgang (Nr. sim-61): eine Zeile unter Licht & Ton → Lautsprecher, nur sichtbar, wenn der PC keinen Ton-Ausgang hat.
- `toolbar.gd` – 3D-3.61: the tool bar at the bottom of the simulator window - everything of «Erkunden», «Patrouille» and the view
- `tour.gd` – 3D-4.2x «Mehr» → Rundgang mit Blinki (Wunsch des Besitzers 30.10.2026), wie die Rundgänge von MoveEye (516 / 586 / 589):
- `tracks.gd` – 3D-3.98 (realism): tracks in the snow. While it snows (or snow lies), people, animals and cars leave prints on the
- `trailer.gd` – Trailer (Besitzer 31.10.2026): je ein Kino-Trailer (≈ 3 Min.) für «Die Karte des Grossvaters» und «Maggie und der Bergkristall» –
- `trailer_buehne.gd` – Trailer-Bühne (Besitzer 31.10.2026, Regie: trailer.gd): die Szenen der beiden Trailer im echten Bergtal – Orte aus bergtal.gd
- `trailer_ton.gd` – Trailer-Ton (Besitzer 31.10.2026, trailer.gd): Musik und Geräusche der beiden Trailer, alles im Code erzeugt (keine Dateien),
- `tunnel.gd` – Tunnel zu MoveEye (3D-3.45): for a PC or a virtual machine whose firewall lets nothing in (no admin rights to allow
- `tv.gd` – TV mode (3D-3.44): the simulator as a big screen for the games evening - on a television at the PC or at the HDMI of the Pi.
- `ui_gemeinsam.gd` – Gemeinsame Menü-Datei MoveEye ↔ Simulator (P1 «totale Integration», Besitzer 31.10.2026): res://ui_gemeinsam.json
- `ui_style.gd` – The look of the web page of MoveEye for the window of the simulator (from 3D-1.13): the same colours (dark blue-grey,
- `umgebung.gd` – 3D-4.x «Umgebung wie echt» (Wunsch des Besitzers, 30.10.2026): kleine Dinge der Umgebung, die echte Kameras stören - jedes
- `update.gd` – Before the start (from 3D-1.7): is there a newer simulator on GitHub (simulator3d/version.json)? Then a note with the buttons
- `vegetation.gd` – 3D-4.x «Gelände & Pflanzen» (Zweig real-gelaende, 31.10.2026): Pflanzen für alle Szenen – Gras, hohes Gras, Blumen,
- `versionen.gd` – Versionsnummern (Versionierung 3.0.0, Entscheid des Besitzers 31.10.2026): ab 3.0.0 haben MoveEye und der Simulator immer
- `vielfalt.gd` – 3D-4.x «Vielfalt» der Trainingsbilder (domain randomisation, Wunsch des Besitzers): dataset.gd fragt hier nach zufälligen
- `visitlog.gd` – 3D-3.80: the diary of the simulator - every visitor (person, animal, car) from coming to going: when, which scene,
- `vogel_modell.gd` – «Flora und Fauna» Paket 3, Schritt 2: Vögel echter (nur ab Stufe «Normal», wie tier_modell.gd) – fauna.gd baut und
- `waerme.gd` – Wärme-Tabelle (Paket «P3 Wärme-Signatur», 31.10.2026): EINE Stelle für die Temperaturen, die das Wärmebild zeigt –
- `waerme_welt.gd` – Wärme in der Welt (Paket P3 «Wärme-Signatur», 31.10.2026): was sich mit der Zeit ändert und die Werte aus waerme.gd braucht.
- `web.gd` – «Simulator im Browser» (Machbarkeit, Besitzer 14.11.2026): die Web-Ausgabe (Godot 4.3 Web, ohne Threads) für
- `web_bruecke.gd` – Browser-Demo, nur mit «?test=1» in der Adresse (web.gd legt den Knoten dann an): die Steuerung (main.control, sonst nur über
- `web_demo.gd` – «Simulator im Browser» – Demo (Besitzer 14.11.2026; nur im Browser, web.gd legt den Knoten an, sonst gibt es ihn nicht):
- `web_moveeye.gd` – «Demo beim Host» (Besitzer 15.11.2026): der Simulator im Browser (kevlaschef.com/moveeye/sim/ bzw. die Homepage) verbindet
- `wege.gd` – «Wege und Strassen» (Wunsch des Besitzers: «heute ist es nur ein Streifen»), Schritt 1: Asphalt-Strassen und Feldwege.
- `weitwinkel.gd` – 3D-4.17 (Plan des Besitzers 30.10.2026, docs/Gehaeuse_Variante2_Weitwinkel.md «Simulator-Einbindung der Weitwinkel-Kamera"):
- `werk.gd` – Paket «Werksrücksetzung im Simulator» (Besitzer 31.10.2026): «⚠ Auf Werkseinstellungen zurücksetzen …» wie in MoveEye
- `werkstatt.gd` – «Bauen» (Mehr → Bauen, früher «Werkstatt»; MoveEye: Mehr → «Bauen» /build; Pakete «real-gehaeuse» und «real-bauen»,
- `werkstatt_daten.gd` – Gehäuse v5.1 für die Werkstatt (werkstatt.gd) – erzeugt von werkzeuge/gehaeuse_bauen.py aus
- `werkstatt_einzel.gd` – «Bauen» → Einzelteil-Vorschau und «Druckplatten» (Paket real-einzelteil-vorschau, 01.11.2026; gleich wie MoveEye /build,
- `werkstatt_klappen.gd` – Werkstatt «Bauen»: einklappbare Bereiche (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; wie MoveEye Teil 639wa).
- `werkstatt_kopf.gd` – Kopf bewegen in «Bauen» (Gehäuse v6; real-sim-werkstatt-kopf, Besitzer 13.12.2026: «den Kopf bewegen können … über zwei
- `werkstatt_unterlagen.gd` – «Bauen» → Unterlagen (real-werkstatt-unterlagen, Besitzer 13.12.2026; gleich wie MoveEye /build, Teil 639we):
- `werkstatt_v6.gd` – Gehäuse v6 BETA (ungetestet) in «Bauen» – wie MoveEye /build (Teil 639wd), Auftrag des Besitzers 01.12.2026: das neue
- `wetter.gd` – Paket «Wetter physikalisch» (Zweig real-wetter, Wunsch des Besitzers 31.10.2026): das Wetter, das es schon gab (Regen, Nebel,
- `wind_fx.gd` – F6 «Wind» (31.10.2026): Gras, Büsche, Baumkronen und Zeltplanen bewegen sich im Wind (Vertex-Shader), Stärke aus dem
- `wizpics.gd` – Pictures of the game wizard (3D-3.42): small SVG drawings, the same in this window and on the page of MoveEye.
- `wordmark.gd` – 3D-3.87: der Schriftzug W6 von MoveEye (wie in der Kopfzeile der Webseite): «Move» hell, «Eye» orange, das «o» ist das
- `worlds.gd` – Welten (3D-4.x, Besitzer 31.10.2026): die alten Szenen leben als **Orte** in wenigen grossen Welten.
- `zimmertiere.gd` – Paket «Erlebniswelt: mehr Tiere drinnen» (Besitzer 31.10.2026): Tiere im Innenraum - in der Szene «Schlafzimmer» (der
- `zwei_bausteine.gd` – Zwei-Spieler-Bausteine (Besitzer 31.10.2026, Paket «Zwei-Spieler-Bausteine»): gemeinsame Bausteine fürs Spielen zu zweit
- `zweit_bild.gd` – «Bildschirm wechselnd» für zwei Spieler an EINEM Bildschirm – der gemeinsame Teil von abenteuer_zweit.gd («Die Karte des
- `zwilling.gd` – 3D-4.4 «Dein Platz» (first called «Zwilling», internal names twin_* / zwilling.json stay for old saves): a photo or a panorama of the real place behind the sce…
