# THEMEN – MoveEye nach Thema

_Automatisch erzeugt von `werkzeuge/landkarte.py` bei jedem Bau – nicht von Hand ändern._

Die Themen sind die des CI (`werkzeuge/ci_auswahl.py`: `KERN_QUELLE`, `THEMA_WORT` nach den Wörtern im Teil-Namen; `werkzeuge/ci_tests.txt`: Themen der Tests). Ein Teil kann mehrere Themen haben; eine Änderung an ihm lässt auf einem Arbeitszweig die Tests seiner Themen laufen (dazu immer «basis»). Mehr pro Teil (Funktionen, Routen, wer überschreibt wen, Tests): `LANDKARTE.md`. «Einstieg» kommt aus dem Kopf des Teils (sonst seine Routen).

## Übersicht

| Thema | Teile | Tests im CI |
|---|---:|---:|
| Kern (jede Änderung = alle Tests) | 34 | alle |
| [programm](#thema-programm) – läuft bei JEDER Änderung in quelle/ (Rauchtest, deutsche Lücken) | 349 | 6 |
| [web](#thema-web) – Web allgemein: Seitenbau, Navigation, Mehr-Stil, Sprachen, Anleitung, Übersetzungen | 128 | 26 |
| [fenster](#thema-fenster) – Pi-Fenster (Tkinter): jeder Test, der das Fenster (auch mit Ersatz-tkinter) prüft | 19 | 16 |
| [erkennung](#thema-erkennung) – Kamera, Live-Bild, Erkennung, Wärmebild, Zonen | 78 | 23 |
| [hardware](#thema-hardware) – Akku, Servos, Licht, LEDs, Netz, Transport | 40 | 15 |
| [push](#thema-push) – Meldungen / Push | 16 | 6 |
| [medien](#thema-medien) – Aufnahmen, Zeitraffer, Radio, Ton, Stimme | 23 | 14 |
| [wandern](#thema-wandern) – Wandern / Tour, GoPro, Zusatzkameras | 6 | 5 |
| [rechte](#thema-rechte) – Benutzer, Rechte, PIN, Schutz, QR-Karten | 14 | 12 |
| [funk](#thema-funk) – Morse, Funk, Botschaft im Bild | 3 | 5 |
| [karte](#thema-karte) – Offline-Karten, Touren, Orte, Bergtal, Wildcamp | 10 | 9 |
| [rucksack](#thema-rucksack) – Digitaler Rucksack, Almanach, Packlisten, Vorlesen | 10 | 20 |
| [homepage](#thema-homepage) – Homepage, Produkt- / Startbilder, Demo beim Host | 8 | 10 |
| [blinki](#thema-blinki) – Blinki, Chatten mit Claude, Claude-Führer | 36 | 28 |
| [pi-claude](#thema-pi-claude) – Pi-Claude, Entwickler-Kopie, Testversion | 6 | 5 |
| [gehaeuse](#thema-gehaeuse) – Gehäuse, Werkstatt «Bauen», Bausatz | 9 | 7 |
| [update](#thema-update) – Update, Versionen, Start, Simulator-Pakete | 6 | 6 |
| [simulator](#thema-simulator) – Simulator (Godot-Tests ausser Bewegung, laufender Simulator, Simulator intern) | 38 | 9 |
| [spiele](#thema-spiele) – Spielesammlung (games/) | 16 | 7 |
| [pidienst](#thema-pidienst) – echtes systemd (Job «Pi-Dienst») | 5 | 2 |
| Ohne sichere Zuordnung (= alle Tests) | 16 | alle |

## Kern

Von sehr vielen Teilen gebraucht oder Rahmen des Programms: eine Änderung lässt **alle** Tests laufen.

- `010_grundlagen.py` – Importe, Version (APP_VERSION), Ordner für Einstellungen. · Einstieg: APP_VERSION, set_data_dir(), prepare_settings_file(), _on_sigterm(), SELFTEST_MODE
- `012_zusatzdaten.py` – Zusatzdaten laden (moveeye_daten_X_Y_Z.zip neben dem Programm: grosse Web-Seiten, Bilder, Übersetzungen, ältere Änderungen). · Einstieg: _zd() (Literal aus der ZIP), zd_exec() (Programmtext …_PY), _zd_fn() (Selbsttests), zd_source(), ZD_SHA256
- `020_einstellungen.py` – CFG: alle Einstellungen mit Standardwerten. · Einstieg: CFG, STATE, DEFAULTS, push_alert(), log_event(), ALERTS
- `030_zonen_anwesenheit_zeitplaene.py` – Zonen, Anwesenheit, Text-Einstellungen, Zeitpläne. · Einstieg: ZoneWatch, Scheduler, PresenceMonitor, TEXTS, text_choice_pairs(), TEXT_CHOICE_HOOKS (spätere Teile hängen fn(key) -> P…
- `040_speichern_passwort.py` – Einstellungen speichern, Web-Passwort. · Einstieg: load_settings(), save_settings(), apply_settings(), _settings_migrations(), CFG_MIGRATIONS (spätere Teile hängen fn(cfg…
- `050_meldungen_push.py` – Meldungen (ntfy, Telegram, Webhook), Web-Push. · Einstieg: TRX, cur_lang(), norm_lang(), webpush_all()
- `060_sicherung_schutz_klima.py` – Sicherung, Diebstahlschutz, Linse, Klima, Wetter, Postausgang, Notifier. · Einstieg: Notifier (person, prealarm, _dispatch, _send_main), outbox_add(), outbox_loop(), Backup, TamperGuard
- `070_hardware_servos_licht.py` – Servos, PCA9685, Mover, Licht, Disco-Licht. · Einstieg: PCA9685, MoverControl, light_set(), lights_tick(), light_alarm()
- `072_servo_planer.py` – Servo-Bewegung wie bei einem Industrieroboter: ein Bewegungsplaner (Rampen, beide Achsen gemeinsam), sichere Zustände (Not-Aus, Freigeben, Grenzen ga… · Einstieg: servo_blocked(), servo_pos(), servo_pos_deg()
- `090_system_fern_sichtungen.py` – System, Fernzugriff, Sichtungen, Nachtbericht, Gast-Zugang. · Einstieg: tailscale_status(), diary_dir(), sight_load()
- `110_netz_wlan.py` – Netz, WLAN suchen und verbinden, QR-Codes. · Einstieg: page_address(), qr_svg(), wifi_backend()
- `120_eigenes_wlan_uhr_ort.py` – eigenes WLAN, Uhr vom Handy, Ort (GPS) vom Handy. · Einstieg: health_check(), gps_now(), gps_tag_jpg()
- `130_scharf_profile_modi.py` – Schutz ein / aus, Camping-Profil, einfache Einstellungen, Modi. · Einstieg: is_armed(), arm(), disarm(), arm_tick(), ARM
- `135_schutz.py` – Schutz (Schutz-Stufe, Assistent, Diebstahlschutz, Ampel, Abwesenheit, Eskalation, PIN, Schutz testen). · Einstieg: protect_on_alert(), protect_level(), protect_set()
- `141_makeover_uebungen.py` – Makeover – Trainings-Nacht, A/B-Vergleich, Test-Posteingang und Alarm-Kette, Störfall-Übungen. · Einstieg: simtask_busy(), sim_ready(), simtask_refuse()
- `180_ki_tierarten_helfer_tunnel.py` – Tierarten, Alarm-Rückblick, KI-Rechenhilfe, KI-Prüfung, Tunnel, AIDetector. · Einstieg: AIDetector (detect), species_for(), tunnel_start(), helper_server_start()
- `250_klatschen_bluetooth_ton.py` – Klatschschalter, Bluetooth, Lautsprecher, Sprachausgabe. · Einstieg: siren_alarm(), sound_play(), clap_action(), tts_make()
- `285_simwerte.py` – Simulator-Werte (Akku, Uhrzeit, Ort, Wetter, Pi-Wärme, Netz-Ausfall) aus dem 3D-Simulator statt vom Pi. · Einstieg: sim_now(), simvals_take(), simval_live()
- `290_simulator_verbindung.py` – Verbindung zum Simulator. · Einstieg: sim_state(), sim_control()
- `300_werkzeuge_simulator3d.py` – Werkzeuge, 3D-Simulator für Windows und den Pi, Simulator-Suche. · Einstieg: sim_manifest_take(), sim_vkey(), sim3d_path(), sim3d_ready()
- `340_spiele_seiten.py` – Extras: Seiten der Spielecke und des Spieleabends. · Einstieg: games_list(), sim_status(), sim_set()
- `390_protokoll_bedienermodus.py` – Protokoll, Bedienermodus, Pause, Update-Wächter. · Einstieg: update_check(), update_install(), update_restart(), start_guard(), self_test(), make_manifest(), UpdateWatcher
- `410_motionwatch_kern.py` – KERN: die Erkennungs-Schleife (Bewegung, Personen, Alarm). · Einstieg: MotionWatch (run, _run_loop, handle_recording, foreground, classify)
- `415_entfernung_gehtest.py` – Entfernung und Richtung einer Person, Gehtest beim Einrichten. · Einstieg: walktest_start() / walktest_stop() / walktest_state(), walktest_feed(), person_dist_m(), person_dist_text(), erk_frame()
- `420_webzugang_aufnahmen.py` – Web-Zugang, Aufnahmen, Speicher, Bild für andere Programme. · Einstieg: rec_dir(), open_writer() / FfmpegWriter, LoopRecorder (LOOPREC), storage_info() / storage_set(), ext_token() / ext_link…
- `450_web_gemeinsam.py` – Web: gemeinsames Aussehen (CSS), Bluetooth-Teil. · Einstieg: BASE_CSS (/*BASECSS*/), BT_JS
- `500_web_seitenbau.py` – Web: App-Symbol, Seiten zusammensetzen. · Einstieg: app_icon_png(), app_manifest(), app_title(), apple_icon_link(), host_variant()
- `510_web_kopf_alarm.py` – Web: Service Worker, Kopf, Alarm, gemeinsames JavaScript. · Einstieg: render_page(), PAGE_FILTERS (spätere Teile hängen fn(html, active, page) an), i18n_loader(), HEADER_JS, ALERT_JS, COMMO…
- `550_web_server.py` – Web: der Server (alle Adressen). · Einstieg: WebStream.start() (alle Adressen), ROUTE_HOOKS (spätere Teile hängen ihre Routen ein), web_serve(), web_make_server()
- `552_smalltv.py` – Zusatz-Bildschirm GeekMagic SmallTV Ultra (Status, Alarmbild, Spiel-Anzeige, Nacht dunkel + rot, mehrere Bildschirme, Suche im Netz, virtueller Small… · Einstieg: smalltv_routes() (erster Eintrag in ROUTE_HOOKS), StvDev, stv_alarm(), stv_render_status()
- `570_fenster.py` – Fenster auf dem Pi / PC (Tkinter). · Einstieg: App (das Fenster: _build, _build_section, _refresh), TOGGLES, SLIDERS, SECTIONS, TK_GROUPS, apply_theme()
- `578_sicher.py` – «Sicher» – Aus in der Push nur mit PIN, Push nach Stromausfall, freundliche Fehlerseiten, Dunkle Ansicht, Bildschirmleser, Aufnahmen nach N Tagen lös… · Einstieg: sx_routes() (/sx/ui.js, /api/sx/recwipe), sx_off_check(), sx_err(), sx_push_jpg(), sx_rec_prune(), run_guard_start(), _…
- `639i_spielbereich.py` – Reiter «Spielen» (Paket «Spielbereich», Besitzer 31.10.2026; Geschichten-Menü) – Kopfzeile (Stufe, Spielstand), «Weiterspielen»-Hinweis, Regal «Gesch… · Einstieg: play_page() (/play), play_state(), play_do() (/api/play), _639i_routes() (in ROUTE_HOOKS), _tk_play_tab() (Fenster); Pr…
- `640_start.py` – Start: Befehlszeile, Selbsttest, Programmstart.

## Thema programm

läuft bei JEDER Änderung in quelle/ (Rauchtest, deutsche Lücken)

Alle 349 Teile ausser «Kern» und «Ohne sichere Zuordnung» (Liste: die anderen Themen). Nur dieses Thema:

- `000_kopf_aenderungen.py` – Kopf: Beschreibung und die Liste aller Änderungen (neueste oben). · Einstieg: Änderungsliste (neueste oben) – neue Zeile nur über `bauen.py --neue-version "…"`

Tests (`werkzeuge/ci_tests.txt`, Thema programm):

- `python3 werkzeuge/web_rauchtest.py --browser` (Gruppe kern) – Web-Rauchtest (alle Adressen ohne / mit Anmeldung, jede Seite im Browser)
- `werkzeuge/deutsch_luecken_test.py` (Gruppe kern) – Deutsche Lücken (keine englischen Texte im deutschen Web, /messages übersetzt)
- `werkzeuge/umzuege_gleich_test.py` (Gruppe kern-4) – Umzüge alter Einstellungen über CFG_MIGRATIONS (Phase 2, P8c, Teil 040): _settings_migrations nur in 040, keine neue Hülle (auch nicht in ……
- `werkzeuge/textpaare_gleich_test.py` (Gruppe kern-4) – Auswahl-Paare der Text-Einstellungen über TEXT_CHOICE_HOOKS / TEXT_CHOICE_FILTERS (Phase 2, P8d, Teil 030): text_choice_pairs nur in 030, k…
- `werkzeuge/seiten_gleich_test.py` (Gruppe kern-5) – Seiten über PAGE_FILTERS (Phase 2, P8b, Teil 510): render_page nur in 510, keine neue Hülle (auch nicht in …_PY), jede Vorlage × Varianten…
- `werkzeuge/rollen_gleich_test.py` (Gruppe rechte) – Rollenrechte über ROLE_HOOKS (Phase 2, P8e, Teil 040; Sicherheit): role_allows nur in 040, keine neue Hülle (auch nicht in …_PY), Verbote o…

## Thema web

Web allgemein: Seitenbau, Navigation, Mehr-Stil, Sprachen, Anleitung, Übersetzungen

Teile (128):

- `137_neuigkeiten.py` – «Neu in dieser Version» – kurze Info nach jedem Update (Webseite und Fenster). · Einstieg: news_state(), news_seen(), news_href()
- `138_makeover_design.py` – Makeover Design – Simulations-Streifen auf allen Seiten, einheitliche Ereignis-Symbole. · Einstieg: ev_icon(), makeover_head()
- `139_makeover_simzentrale.py` – Makeover – Simulator-Zentrale, Startseiten-Kachel, Kachel-Steuerung fürs Handy. · Einstieg: sim_hub(), sim_hub_do(), simhub_head()
- `142_makeover_statistik_demo.py` – Makeover – mehrere Geräte, Rover, Statistik aus dem Simulator, Versionen-Kurve, Ein-Klick-Demo. · Einstieg: simdiary_stats(), rover_on_alarm(), demo_start()
- `143_makeover_lernen.py` – Makeover – Fehlalarm-Lernen, blinde Flecken, Nacht-Generalprobe, Schwellen automatisch, Wochen-Check. · Einstieg: falearn_start(), points_add(), fa_game_box()
- `144_logo_schriftzug.py` – der Schriftzug (Logo W1 / W6) für die Kopfzeile. · Einstieg: wordmark_h1()
- `146_echt_abgleich.py` – Echt-Abgleich für den Simulator (2.98.6) – das Aussehen der echten Bilder messen und dem Simulator schicken. · Einstieg: real_look(), real_look_stats(), real_look_build()
- `292_simulator_sprache.py` – die Sprache von MoveEye an den 3D-Simulator (Sprachen im Simulator, Phase 1, 30.10.2026). · Einstieg: sim_state() (Hülle: Sprache von MoveEye an den Simulator)
- `460_web_werkzeugseite.py` – Web: Seite Werkzeuge. · Einstieg: TOOLS_PAGE
- `470_web_simulatorseite.py` – Web: Seite Simulator. · Einstieg: SIM_PAGE, NAV_ITEMS / NAV_SUB / NAV_OF, nav_html(), PWA_HEAD, ui_seed_script(), SIMMAP_JS
- `480_daten_app_symbole.py` – Daten: App-Symbole (PNG). · Einstieg: APP_ICONS_PNG
- `490_daten_simulator_symbole.py` – Daten: Symbole der Simulatoren. · Einstieg: SIM_ICONS_PNG, APP_ICONS_ANIM
- `515_web_guide.py` – Guide – Erklärungen beim ersten Öffnen, Markierungen «neu / noch nie geöffnet» (2.98.9). · Einstieg: GUIDE_TIPS, guide_js(), guide_tip_for(), guide_mark_seen(), guide_seen()
- `516_web_guide2.py` – Web: Guide 2 – Einrichtung schnell / ausgiebig, Rundgänge mit Sprechblasen, Einfach/Experte pro Seite, «Tipps & Tricks», «?» bei Einstellungen, Tipp… · Einstieg: G2_JS (Skript /g2/ui.js), g2_js(), G2_TOURS, g2_page_key()
- `520_web_seiten_kameras_zonen_tagebuch.py` – Web: Kameras, Zonen, Tagebuch, Gast, Protokoll. · Einstieg: CAMS_PAGE, ZONES_PAGE, DIARY_PAGE, GUEST_PAGE, LOG_PAGE
- `522_web_nachrichten.py` – Web-Seite «Nachrichten» (Reiter Verlauf) – die Push-Nachrichten in einer Liste. · Einstieg: MSG_PAGE
- `523_web_zeitleiste.py` – Web-Seite «Zeitleiste» (Reiter Verlauf) – eine Nacht auf einer Zeitachse, dazu der Wochenbericht. · Einstieg: timeline_routes() (/timeline, /api/timeline, /api/weekreport; Aufruf in 550), TL_PAGE, tl_page_html()
- `525_web_mehr_seite.py` – Seite «Mehr» (2.98.0) – Anleitung, Spielecke, Werkzeuge, Gäste-Infoseite, Almanach, Rückmeldung. · Einstieg: MORE_PAGE, more_page(), main_tab_page()
- `530_web_hauptseite.py` – Web: Hauptseite. · Einstieg: WEB_PAGE (Hauptseite), SIMTOOLS_JS, SIMTUN_JS
- `531a_web_push_karten.py` – Web-Seite «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert) – baut die Felder des Abschnitts Benachrichtigungen um (530 ruft push… · Einstieg: PUSH_CARDS_JS (pushPanel, in WEB_PAGE eingesetzt)
- `535_web_erkennung.py` – Webseite: Gehtest (Live und Schutz), Akku-Sparen auf der Schutz-Seite. · Einstieg: WALKTEST_JS (in WEB_PAGE eingesetzt), WALKTEST_DE
- `536_web_live_ansicht.py` – Live-Seite neu angeordnet: Hoch- / Querformat, Bild immer ganz sichtbar, «Ansicht» (Vorlagen, Bildgrösse, Lieblingsknöpfe, Karten, Bearbeiten). · Einstieg: LIVE_VIEW_JS (in WEB_PAGE eingesetzt), live_has_head()
- `537_web_platz.py` – Webseite «Platz einrichten» (/place), die Karte auf der Schutz-Seite, das Angebot nach dem Hinstellen und «Blickwinkel der Kamera» in den Einstellung… · Einstieg: place_routes() (/place, /api/place, /api/camfov), place_page(), PLACE_PAGE, PLACE_MAIN_JS
- `538_web_controller_ansicht.py` – Web: «Controller-Ansicht» der Live-Seite für Handy und Tablet (Live-Bild + Simulator-Bild, Game-Controller, Gesten). · Einstieg: PADVIEW_JS (in WEB_PAGE eingesetzt)
- `539_web_ausloeser.py` – «Auslöser» – ein Mensch steuert die Kamera und drückt ab (Fadenkreuz, runder Knopf, R2, Test-Postfach). · Einstieg: shut_feed(), shut_alarm(), SHUT_JS (in WEB_PAGE eingesetzt)
- `540_web_anleitung_aufnahmen.py` – Web: Anleitung, Aufnahmen. · Einstieg: HELP_PAGE, REC_PAGE, web_schema(), web_specs(), set_cfg()
- `541_web_servo.py` – Webseite «Servos» (/servo): Not-Aus / Freigeben, wer den Kopf steuert, Teach-in-Positionen, Diagnose mit Export; dazu Not-Aus und «wer steuert» auf d… · Einstieg: servo_routes() (/servo, /api/servo, /api/servo/export), servo_client(), servo_api_op(), SERVO_PAGE, servo_live_js()
- `542_web_padmap.py` – EIN Controller-Konzept (MWPad): dieselbe Belegung des Game-Controllers für die Controller-Ansicht (538), die Simulator-Seite, das Handy-Spiel und den… · Einstieg: PADMAP_JS (MWPad, in WEB_PAGE und SIM_PAGE eingesetzt)
- `543_web_spiel_waechter.py` – «Wächter-Werkzeuge» der Wächter an MoveEye im Spiel des 3D-Simulators (Energie, Licht, Sirene, Scan, Zoom, Hinweis-Marken). · Einstieg: WAECHTER_JS (in WEB_PAGE eingesetzt)
- `544_web_spiel_online.py` – Web: auf der Seite Simulator in der Karte «Spiel» – «Mensch gegen KI» (Start, Stand, Ergebnis) und «Online über das WLAN hinaus» (Einladungslink mit… · Einstieg: GONL_JS (in SIM_PAGE eingesetzt), GONL_DE, DEMO_BLOCK
- `546_web_ki_hilfe.py` – «KI-Hilfe» für den Menschen am Auslöser (KI-Rahmen, KI zielt, KI-Autopilot) – Live-Seite, Controller-Ansicht, Kopf folgt, Runde «mit KI-Hilfe». · Einstieg: kihilfe_mode(), kihilfe_follow(), kihilfe_frame(), kihilfe_api(), KIH_JS (in WEB_PAGE eingesetzt)
- `547_web_benutzer.py` – Web-Karte «Benutzer» (Einstellungen → Sicherheit): Rollen Kind / Freund / Familie / Nur ansehen / Eigene Rechte, Zeitfenster, Ablaufdatum, Push pro B… · Einstieg: USERS_JS (in WEB_PAGE eingesetzt)
- `548_web_ki_waechter.py` – Web: «🤖 MoveEye als KI-Wächter» in der Karte «Spiel» der Seite Simulator (Schalter, Liste «gegen die KI») und das Simulator-Fenster ohne Einblendunge… · Einstieg: KIG_JS (in SIM_PAGE eingesetzt), KIG_KEYS
- `549_web_sim_kompakt.py` – Live-Seite «Sim-Kompakt»: mit verbundenem Simulator das Simulator-Bild gross, die Kamera als Bild im Bild (antippen = tauschen), darunter Kopf- und R… · Einstieg: SIMKOMPAKT_JS (in WEB_PAGE eingesetzt)
- `551_uebersetzungen_szenen.py` – Namen der Simulator-Szenen in allen Sprachen (der Simulator schickt ab 3D-4.x zu jeder Szene «en» mit; Teile 139 / 470 / 549 zeigen damit den Namen i… · Einstieg: _HX_szenen (TRX), Anleitung der neuen Szenen in HELP_PAGE
- `560_uebersetzungen_de.py` – Übersetzungen Deutsch. · Einstieg: tr(), trf(), tr_err(), hx_register(), DE, THEMES
- `561_uebersetzungen_funnel.py` – Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN für «Online-Spiel über Tailscale Funnel» (Teil 556, Web 544, Fenster 592). · Einstieg: _HX_FUNNEL (hx_register), _help_funnel() (HELP_PAGE)
- `562_uebersetzungen_smalltv.py` – Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN zum Zusatz-Bildschirm GeekMagic SmallTV (Teil 552, Einstellungen und Fenster 599b). · Einstieg: _HX_SMALLTV (hx_register), _help_smalltv() (HELP_PAGE)
- `563_uebersetzungen_smalltv2.py` – Übersetzungen (DE / FR / IT / RM) zu «Live-Bild und Wechsel» und der Alarm-Animation des SmallTV (Teil 553). · Einstieg: _HX_STV2 (hx_register)
- `564_uebersetzungen_aufr2.py` – Übersetzungen (DE / FR / IT / RM) zum Aufräumen 2 (Schnittstelle, Übungen mit dem Simulator, Akku-Grösse von MoveEye, Spiel-Anzeigen, «In 3D nachspie… · Einstieg: _HX_AUFR2, _HX_PORT (hx_register), _AUFR2_HELP (HELP_PAGE)
- `568_uebersetzungen_weit.py` – Übersetzungen und Anleitung der Weitwinkel-Kamera im Simulator (Teile 163 / 591). · Einstieg: _HX_weit (hx_register), Anleitung in HELP_PAGE
- `569_uebersetzungen_parcours.py` – Übersetzungen und Anleitung des Verfolgungs-Parcours (Teile 416 / 599). · Einstieg: _HX_parc (hx_register), Anleitung in HELP_PAGE
- `573_app_schluessel.py` – «App-Schlüssel» für andere Programme und «Sicherheit an einem Ort» (Passwort, Benutzer, App-Schlüssel, Sicherheits-Check unter Einstellungen → Sicher… · Einstieg: appkey_routes() (/api/appkeys, /api/seccheck), appkey_from_request(), appkey_guard(), appkey_denied(), APPKEY_DENY_PATH…
- `579_ki_modell_auto_schalter.py` – Schalter «Eigenes Modell von selbst aktualisieren» (Teil 196) für Web und Fenster. · Einstieg: Eintrag ai_own_auto in TOGGLES (Teil 196)
- `580_uebersetzungen_fr.py` – Übersetzungen Französisch. · Einstieg: TRX["fr"]
- `584_info_rueckmeldung.py` – Rückmeldung von überall (💬 auf jeder Seite, Fenster, Simulator; Art, Sterne, Bildschirmfoto) und «Über MoveEye» (Geschichte, Entwickler, Zeitleiste,… · Einstieg: fbx_routes() (/fbx/ui.js, /api/about, /api/fbx/…), about_info(), feedback_shot(), FBX_JS, App._feedback / App._about_win
- `585_fenster_guide2.py` – Fenster: Guide 2 – Einrichtung schnell / ausgiebig, Rundgang pro Reiter (Rahmen + Textfeld), «?» bei Einstellungen, Tipp des Tages, «Auf Werkseinstel… · Einstieg: _g2_tk_wizard(), _g2_tk_tour(), _g2_tk_tab(), _g2_tk_run(), TK_G2_TOURS
- `586_guide2.py` – Guide 2 – ein System für Einrichtung (schnell / ausgiebig), Rundgänge, Einfach/Experte pro Seite, Tipps & Tricks, «?» bei Einstellungen, Tipp des Tag… · Einstieg: g2_routes() (/g2/ui.js, /api/g2, /api/factory), g2_state(), g2_action(), page_simple(), SET_HELP, factory_reset()
- `590_uebersetzungen_it.py` – Übersetzungen Italienisch. · Einstieg: TRX["it"]
- `591_web_weitwinkel.py` – Weitwinkel-Kamera des Simulators auf den Seiten (Kachel in der Simulator-Zentrale und in Sim-Kompakt, Bild antippen = gross, Montage wählen), Zustand… · Einstieg: WIDE_JS, sim_state(), source_label(), open_source(), sim_hub()
- `594_uebersetzungen_kihilfe.py` – Übersetzungen für die «KI-Hilfe» am Auslöser (Teil 542: KI-Rahmen, KI zielt, KI-Autopilot). · Einstieg: _HX_KIHILFE (hx_register)
- `596_uebersetzungen_vier.py` – Übersetzungen für «MoveEye als KI-Wächter» (Teil 548) und den Schalter auf der Seite Simulator. · Einstieg: _HX_VIER (hx_register)
- `597_uebersetzungen_simkompakt.py` – Übersetzungen der Live-Ansicht «Sim-Kompakt» (Teil 549). · Einstieg: _HX_simkompakt
- `599_uebersetzungen_simwerte.py` – Übersetzungen der Simulator-Werte (Teile 285 und 598). · Einstieg: _HX_SIMWERTE (hx_register), _SVDE
- `599e_uebersetzungen_nacht.py` – Übersetzungen und Anleitungs-Absatz zum Nacht-Testlauf (Teile 579b / 599d). · Einstieg: _HX_nacht (hx_register), Anleitungs-Absatz in HELP_PAGE
- `600_uebersetzungen_rm.py` – Übersetzungen Rätoromanisch, Anleitungen. · Einstieg: TRX["fr" | "it" | "rm"].update, HELP_X, _HX… (hx_register)
- `601_uebersetzungen_guide.py` – Übersetzungen des Guides (Erklärungen beim ersten Öffnen, 2.98.9). · Einstieg: _HX_GUIDE (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte des Guides (586)
- `602_uebersetzungen_alarm.py` – Übersetzungen der Alarm-Extras (Teil 066 / 571, 2.98.13). · Einstieg: _HX_ALARM (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte der Alarm-Extras (066 / 571)
- `603_uebersetzungen_nachlauf.py` – Übersetzungen zum Nachlauf des Konzept-Checks (Teil 577 und die kleinen Änderungen in 135, 460, 470, 523, 530, 540). · Einstieg: _HX_NACHLAUF (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte von 577 und den kleinen Änderungen in 135, 46…
- `604_uebersetzungen_erkennung.py` – Übersetzungen für Gehtest, Entfernung, Wärmebild-Personen und Akku-Sparen (2.98.13). · Einstieg: _HX_ERKENNUNG (über hx_register (560): Deutsch + TRX fr / it / rm), _help_erk() (Abschnitt in HELP_PAGE de / en und HEL…
- `605_uebersetzungen_konzept.py` – Übersetzungen der Konzept-Bereinigung (Assistent «Erkennung verbessern», Modi, 6 Reiter im Fenster, Simulator-Einstellungen). · Einstieg: _HX_KONZEPT (über hx_register (560): Deutsch + TRX fr / it / rm) – Assistent «Erkennung verbessern», Modi, Reiter im Fe…
- `606_uebersetzungen_game.py` – Übersetzungen der Spiel-Verbesserungen (Schnellstart im Assistenten, Duell, Tipps der Zuschauer, Stufen). · Einstieg: _HX_GAME (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Verbesserungen
- `607_uebersetzungen_modell.py` – Übersetzungen «Eigenes KI-Modell» (Teil 195). · Einstieg: _HX_MODELL (über hx_register (560): Deutsch + TRX fr / it / rm) – «Eigenes KI-Modell» (195)
- `608_uebersetzungen_verlauf.py` – Übersetzungen für Zeitleiste der Nacht, Wochenbericht und Gesichter verpixeln (2.98.14). · Einstieg: _HX_VERLAUF (über hx_register (560): Deutsch + TRX fr / it / rm), _help_verlauf() (Abschnitt in HELP_PAGE und HELP_X)
- `609_uebersetzungen_robust.py` – Übersetzungen und Anleitung für Speicherkarte schonen, Selbstheilung, eine Simulator-Sperre (2.98.13). · Einstieg: _HX_ROBUST (über hx_register (560): Deutsch + TRX fr / it / rm), _help_sd() (Abschnitt in HELP_PAGE und HELP_X)
- `610_anleitung_ergaenzungen.py` – Anleitung: Ergänzungen in allen Sprachen. · Einstieg: _help_insert(), _help_298() (Abschnitte in HELP_PAGE und HELP_X), MSG_DEFAULTS fr / it / rm (Push-Texte)
- `611_uebersetzungen_users.py` – Übersetzungen und Anleitung «Benutzer und Handys» (Rollen, Zeitfenster, Handy verknüpfen, Push pro Benutzer; Teile 040, 041, 547, 573). · Einstieg: _HX_USERS (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*USRDE*/ = deutsche Texte), _help_users() (H…
- `612_uebersetzungen_spielA.py` – Übersetzungen der «Wächter-Werkzeuge» (Teil 543, Spielkonzept: Energie, Licht, Sirene, Scan, Zoom). · Einstieg: _HX_SPIELA (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*WAECHTERDE*/ = deutsche Texte)
- `613_uebersetzungen_sicher.py` – Übersetzungen zu Teil 578 («Sicher»: Aus nur mit PIN, Push nach Stromausfall, Fehlerseiten, Rotlicht-Ansicht, Bildschirmleser, Aufnahmen nach Tagen l… · Einstieg: _HX_SICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_sicher() (HELP_PAGE / HELP_X)
- `614_uebersetzungen_training.py` – Übersetzungen «KI trainieren» / eigenes Modell von selbst aktualisieren (Teile 195, 196, 579). · Einstieg: _HX_TRAINING (über hx_register (560): Deutsch + TRX fr / it / rm) – «KI trainieren» (195, 196, 579)
- `615_uebersetzungen_nopisim.py` – Übersetzungen «kluge Runde» als Unterschalter von «Patrouille» (2.98.41). · Einstieg: _HX_NOPISIM (über hx_register (560): Deutsch + TRX fr / it / rm) – «kluge Runde»
- `616_uebersetzungen_spiel2.py` – Übersetzungen der Spiel-Extras (Wetterwechsel, Tarn-Sachen, Diebstahl, Lern-Punkte; Simulator 3D-4.x). · Einstieg: _HX_SPIEL2 (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Extras
- `617_uebersetzungen_platz.py` – Übersetzungen «Dein Platz» (früher «Zwilling deines Platzes», Aufräumen 29.10.2026). · Einstieg: _HX_PLATZ (über hx_register (560): Deutsch + TRX fr / it / rm) – «Dein Platz»
- `618_uebersetzungen_kisicher.py` – Übersetzungen «KI-Daten aufräumen» (Teil 197) und «Anmelden nur verschlüsselt» (Teil 574). · Einstieg: _HX_KISICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_kisicher() (HELP_PAGE / HELP_X)
- `619_uebersetzungen_simdopp.py` – Übersetzungen der Aufräum-Punkte «Spiel-Karte schlank», «Dinge wegnehmen zusammenlegen», «Sim-Schalter nur einmal», «Unsichtbar-Trank» (2.98.24). · Einstieg: _HX_SIMDOPP (über hx_register (560): Deutsch + TRX fr / it / rm)
- `621_uebersetzungen_sicher3.py` – Übersetzungen zu Teil 573 (App-Schlüssel, Sicherheit an einem Ort) und zur Rotlicht-Ansicht (578), Anleitung «Sicherheit und App-Schlüssel». · Einstieg: _HX_sicher3 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AKDE*/ = deutsche Texte), _help_sicher3()…
- `622_uebersetzungen_info.py` – Übersetzungen zu 584 (Rückmeldung von überall, «Über MoveEye»). · Einstieg: _HX_INFO (über hx_register (560): Deutsch + TRX fr / it / rm), _HELP_INFO (Zeilen in HELP_X)
- `623_uebersetzungen_pad2.py` – Übersetzungen des einen Controller-Konzepts (542 MWPad, 538 Controller-Ansicht, 470). · Einstieg: _HX_pad2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (deutsche Texte vor <style id="pv-css">)
- `624_uebersetzungen_platzein.py` – Übersetzungen und Anleitung «Platz einrichten» (317, 537, 582) und «Blickwinkel der Kamera» (318). · Einstieg: _HX_PLATZEIN (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--PLACEJS--> = Skript von 537), _help_pl…
- `625_uebersetzungen_qr.py` – Übersetzungen der QR-Codes (Teil 585: Knopf neben Links, Galerie, Druckseite, Fenster). · Einstieg: _HX_QR (über hx_register (560): Deutsch + TRX fr / it / rm) – QR-Codes (585)
- `626_uebersetzungen_live.py` – Übersetzungen der neu angeordneten Live-Seite (536, Web) und des Fensters (570). · Einstieg: _HX_live (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE*/ = deutsche Texte)
- `627_uebersetzungen_live2.py` – Übersetzungen zu 2.98.29 Live-Seite (ein Bearbeiten-Modus, «Für alle Geräte», Grösse) und Fenster-«Ansicht» (536, 581). · Einstieg: _HX_live2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE2*/ = deutsche Texte)
- `628_uebersetzungen_padview.py` – Übersetzungen der «Controller-Ansicht» der Live-Seite (538). · Einstieg: _HX_padview (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PVDE*/ = deutsche Texte)
- `629_uebersetzungen_kopfauto.py` – Übersetzungen «Automatische Kopfbewegung» (Teile 162, 582, 2.98.30). · Einstieg: _HX_KOPFAUTO (über hx_register (560): Deutsch + TRX fr / it / rm) – «Automatische Kopfbewegung» (162, 582)
- `631_uebersetzungen_spielB.py` – Übersetzungen und Anleitung zu «Mensch gegen KI» und «Online über das WLAN hinaus» (343, 543, 592). · Einstieg: _HX_SPIELB (über hx_register (560): Deutsch + TRX fr / it / rm), _help_spielb() (HELP_PAGE / HELP_X)
- `632_uebersetzungen_aufr.py` – Übersetzungen der Aufräum-Runde (Servos an einem Ort, Kurzbefehl-Schlüssel = App-Schlüssel, Zonen «nur melden» / «bleibt am Platz», Abschrecken mit Z… · Einstieg: _HX_AUFR (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AUFRDE*/), ZONES_PAGE (/*ZAUFRDE*/), aufr_se…
- `633_uebersetzungen_guide2.py` – Übersetzungen Guide 2 (Einrichtung schnell / ausgiebig, Rundgänge, Tipps & Tricks, «?» bei Einstellungen, Tipp des Tages, Werkseinstellungen). · Einstieg: _HX_GUIDE2 (über hx_register (560): Deutsch + TRX fr / it / rm), _help_guide2() (HELP_PAGE / HELP_X)
- `634_uebersetzungen_ausl.py` – Übersetzungen für den «Auslöser» (Teil 539: Fadenkreuz, runder Knopf, R2, Test-Postfach). · Einstieg: _HX_AUSL (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AUSLDE*/ = deutsche Texte)
- `635_uebersetzungen_blinki.py` – Übersetzungen zu Blinki (Teil 589, die Figur der Einrichtung und der Rundgänge) und eine Zeile in der Anleitung. · Einstieg: _HX_BLINKI (über hx_register (560): Deutsch + TRX fr / it / rm), _help_blinki() (Zeile in HELP_PAGE / HELP_X)
- `637_uebersetzungen_servo.py` – Übersetzungen Servo-Bewegung, Not-Aus, Teach-in und Servo-Diagnose (072, 074, 076, 539, 588); füllt das Skript der Live-Seite ein. · Einstieg: _HX_SERVO (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--SERVOJS--> = servo_live_js(), Skript von…
- `638_uebersetzungen_bildlade.py` – Übersetzungen «Bild wird geladen» (Platzhalter ⏳ auf dem Live-Bild, 2.98.38). · Einstieg: _HX_BILDLADE (Schleife: DE + TRX fr / it / rm) – «Bild wird geladen»
- `639_uebersetzungen_falearn.py` – Übersetzungen «Lernbilder prüfen» (Fehlalarme aus den Spielen, 148). · Einstieg: _HX_FALEARN (über hx_register (560): Deutsch + TRX fr / it / rm) – «Lernbilder prüfen» (148)
- `639a_uebersetzungen_push.py` – Übersetzungen und «?»-Texte der neuen Push-Nachrichten (Teile 531a, 571a, 579a), dazu: was beim Zurücksetzen bleibt. · Einstieg: _HX_PUSH (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PXDE*/), SET_HELP («?»-Texte), FACTORY_KEEP…
- `639b_uebersetzungen_menu.py` – Übersetzungen (DE / FR / IT / RM / EN) der Menü-Struktur 2 (Teil 639c): neue Gruppen und Teile, kurze Beschriftungen (die lange steht im «?»). · Einstieg: _HX_MENU, _HX_MENU_SHORT (DE + TRX fr / it / rm), MENU_EN, MENU_SHORT (kurze Beschriftungen für 639c), WEB_PAGE (I18N.d…
- `639c_menu_struktur.py` – Menü-Struktur 2 (Besitzer 30.10.2026): Gruppen neu geteilt, Entwickler-Gruppe, Einfach = Hauptschalter + zugeklappte Feineinstellungen, kurze Beschri… · Einstieg: MENU_MAIN, MENU_TITLES, simple_hidden(), menu_fine() (Einfach = Hauptschalter + zugeklappte Feineinstellungen), g2_help…
- `639d_angleichen.py` – Angleichen MoveEye ↔ Simulator (Besitzer 30.10.2026): Entwickler-Schalter geteilt (dev_area an den Simulator), Fenster «Strom» und Teil «System» mit… · Einstieg: sim_state() (+ «dev_area» an den Simulator), ANGL_GROUP_DE, ANGL_SYS (Teil «System» im Fenster)
- `639e_uebersetzungen_angl.py` – Übersetzungen «Angleichen MoveEye ↔ Simulator» (639d, 470, 530, 549). · Einstieg: _HX_ANGL (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (I18N.de ergänzt)
- `639f_uebersetzungen_led.py` – Übersetzungen der Status-LED und der Tasten (163a / 599c) und der Platz im Fenster (Gruppe «Licht & Ton», nach der Menü-Struktur 639c). · Einstieg: _HX_LED (über hx_register (560): Deutsch + TRX fr / it / rm), Platz der Status-LED in TK_GROUPS («Licht & Ton»)
- `639g_uebersetzungen_entdecken.py` – Übersetzungen der Kachel «Entdeckungen» der Simulator-Zentrale (139, Erlebniswelt 20–23 – Entdeckungsbuch des 3D-Simulators). · Einstieg: _HX_DISC (über hx_register (560): Deutsch + TRX fr / it / rm) – Kachel «Entdeckungen» (139)
- `639k_uebersetzungen_nebel.py` – Übersetzungen des Nebel-Modus (411): Hinweis im Licht-Chip der Seite und des Fensters. · Einstieg: _HX_NEBEL (über hx_register (560): Deutsch + TRX fr / it / rm) – Nebel-Modus (411)
- `639l_uebersetzungen_fehlperson.py` – Übersetzungen und Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418) auf der Hauptseite, Anleitungs-Absa… · Einstieg: _HX_FIXP (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (fixp_main_js(), Karte von 418), Absatz in HELP…
- `639n_trailer.py` – Trailer der Geschichten (Besitzer 31.10.2026) – live im Browser: /sim/trailer?id=grossvater|maggie (Bild des Simulators wie /sim/vorfuehrung, startet… · Einstieg: trl_page() (/sim/trailer), trl_do() (/api/trailer), trl_plan(), _639n_routes() (in ROUTE_HOOKS); Programmtext in der ZI…
- `639o_bedienleiste.py` – Bedienleiste und einklappbarer Kopf (ein gemeinsamer Baustein für jede Web-Seite mit Reitern): Kopf – Reiterzeile und Statuszeile einzeln einklappbar… · Einstieg: _pf_mwb() (in PAGE_FILTERS: Baustein auf jeder Seite mit Reitern), MWB_JS, MWB_CSS, mwb_tx(), mwb_help(), window.MWB_PA…
- `639p_ui_gemeinsam.py` – gemeinsame Menü-Datei MoveEye ↔ MoveEye Sim (simulator3d/ui_gemeinsam.json, P1 «totale Integration», Besitzer 31.10.2026): Gruppen-IDs, Namen, Symbol… · Einstieg: UI_GEMEINSAM (simulator3d/ui_gemeinsam.json, von bauen.py eingebettet – nicht von Hand ändern), ui_gem_tr(), ui_gem_gid…
- `639q_schalter.py` – Schalter aufräumen (Besitzer 01.11.2026, review_schalter): Test-Postfach in der Simulation immer an, Simulation immer mit eigenen Einstellungen, Anme… · Einstieg: _tcp_639q() (in TEXT_CHOICE_HOOKS), _um_639q() / update_mode_migrate() (in CFG_MIGRATIONS), _pf_639q() (in PAGE_FILTERS…
- `639r_meine_ansicht.py` – «Meine Ansicht» – der mittlere Knopf der Bedienleiste (639o, Fenster 570, Simulator bedienleiste.gd): die Menüs / Karten auf- und zugeklappt, wie der… · Einstieg: ansicht_api(), ansicht_get(), ansicht_set() (pro Benutzer und Seite), _um_639r() / ansicht_mig() (in CFG_MIGRATIONS)
- `639u_fehler_hilfe.py` – Fehler-QR – neben jeder Fehlermeldung ein QR-Code bzw. Knopf «Beheben»: gemeinsamer Fehler-Katalog (simulator3d/fehler_katalog.json), Seite /hilfe/fe… · Einstieg: FEHLER_KATALOG (simulator3d/fehler_katalog.json, eingebettet), fx_page() / fx_list_page() (/hilfe/fehler/…), fx_run() (…
- `639x_uebersetzungen_kriechende.py` – Übersetzungen für Kriechende nachts (418k) und den KI-Zoom (418z). · Einstieg: _HX_E3 (über hx_register (560): Deutsch + TRX fr / it / rm), _HELP_E3 (Abschnitt in HELP_PAGE / HELP_X)
- `639zb_ui_abgleich.py` – Abgleich der Ansicht MoveEye ↔ Simulator (P2 «totale Integration»: Feld «ui» mit Revision, letzte Änderung gewinnt, MoveEye führt bei Gleichstand und… · Einstieg: ui_tick(), ui_take(), ui_apply(), UIS_KEYS (geteilte Werte), ui_ver_pair() (Versions-Paar), _pf_639zb() (in PAGE_FILTER…
- `639zc_neu_links.py` – Links zu Neuerungen – im Fenster «Neu in …» bei jeder Neuerung ein kleiner Link zur Funktion (Seite, Reiter, Einstellung), Schalter «Links zu Neuerun… · Einstieg: _tcp_639zc() (in TEXT_CHOICE_HOOKS), NEWS_LINK_MODES (news_links auto | on | off), Ziele in ui_gemeinsam.json «neu_ziel…
- `639zl_uebersetzungen_linse.py` – Übersetzungen und Seiten-Teil des Hinweises «Linse verschmutzt» im Simulator-Betrieb (558l). · Einstieg: _HX_LINSE (über hx_register (560): Deutsch + TRX fr / it / rm), LENS_JS (Hinweis «Linse verschmutzt», 558l) in WEB_PAGE
- `639zzl_deutsch_luecken.py` – deutsche Lücken der Web-Seiten – Texte, die es in der Python-Tabelle DE gibt, aber nie in die deutsche Liste einer Seite (I18N.de / TX) kopiert wurde… · Einstieg: i18n_de_gaps(), i18n_de_fill(), _pf_639zzl() (in PAGE_FILTERS)
- `639zzm_uebersetzungen_luecken.py` – Übersetzungen – die Lücken in Französisch / Italienisch / Romanisch geschlossen (Prüfung Punkt 7). · Einstieg: _HX_LUECKEN (fr / it / rm nach TRX), _RM_LUECKEN (nur wo TRX["rm"] fehlt)
- `639zzs_erststart.py` – «Eins nach dem anderen» – eine gemeinsame Warteschlange im Browser für alles, was sich beim Öffnen einer Seite von selbst meldet (Einrichtung, «Neu i…
- `639zzzb_klar.py` – Design «Klar», Etappe 1 (Besitzer 13.11.2026) – Texte der Etappe in fünf Sprachen, «Mehr» in Gruppen (Unterwegs · Spielen · Fragen & Assistenten · Hi…
- `639zzzc_klar_kopf.py` – Design «Klar», Etappe 2 – der Kopf (Besitzer 2026-11): Reiter mit einem Linien-Symbol über dem Wort (Handy) bzw. daneben (PC), der aktive Reiter hell…
- `639zzzd_daten_symbole_tk.py` – Daten – die Linien-Symbole des Kopfs für das Pi-Fenster (Alpha-Masken 20 × 20, erzeugt mit werkzeuge/symbole_tk.py aus MWI in 639zzzc).
- `639zzze_animation.py` – Animationen (Besitzer 2026-11, leicht, nur CSS / wenige Zeilen) und der CPU-Chip im Live-Bild.
- `639zzzg_mehr_stil.py` – «Mehr-Stil» auf allen Seiten (Besitzer 2026-11) – Gruppen-Titel ausserhalb der Karten, Zeilen mit Symbol, Titel, einer kurzen Zeile darunter, dem Zus…
- `639zzzh_mikrofon_info.py` – kein Mikrofon eingesteckt = ein grauer Hinweis, kein rotes Problem (Besitzer 2026-11) – ausser eine Funktion, die das Mikrofon braucht, ist an.
- `639zzzi_favoriten.py` – «★ Favoriten» (Besitzer 2026-11) – ein eigener Reiter mit Kacheln: Seiten, Aktionen, Schalter und Spiele, pro Benutzer gemerkt. · Einstieg: Routen `/fav`, `/api/fav/game (POST)`, `/api/fav (POST)`
- `639zzzzk_blinki_seite.py` – «Blinki fragen» – die Web-Seite /blinki (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP; ohne ZIP zeigt /blinki «Zusatzdaten fehlen»).
- `639zzzzk_blinki_web.py` – «Blinki fragen» – Seite /blinki (Chat mit Blinki als Gesicht, Text Stück für Stück, Vorlesen mit Piper), API /api/ki/…, Zeile unter Mehr → Übersicht,… · Einstieg: Routen `/blinki`, `/api/ki/state`, `/api/ki/job/<jid>` … (+7)
- `639zzzzk_blinki_y_mehr.py` – «Blinki fragen» Stufe 2 – 🔥 Lagerfeuer-Geschichten (Kinder / Erwachsene, Orte vom eigenen Platz), 🦌 Naturführer (zu dem, was MoveEye gesehen hat), 🎤… · Einstieg: Routen `/api/ki/quiz (POST)`
- `639zzzzk_blinki_z_sprache.py` – «Blinki fragen» Stufe 3 – Sprechen: Handy 🎙 gedrückt halten (Aufnahme im Browser → /api/ki/stt), am Gerät nur nach einem Auslöser (2× klatschen, Knop… · Einstieg: Routen `/api/ki/stt (POST)`, `/api/ki/speech (POST)`
- `639zzzzk_claude_chat_seite.py` – «Chatten mit Claude» – die Web-Seite /claude (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP). Handy zuerst (390 px), am PC links die Gesp…
- `639zzzzk_claude_sprache.py` – «Chatten mit Claude» per Sprache – am Gerät eine Sprach-Sitzung (Admin-QR-Karte «🤖 Gespräch mit Claude»: Mikrofon → Spracherkennung wie Blinki → Clau… · Einstieg: Routen `/api/claude/say (POST)`, `/api/claude/hush (POST)`, `/api/claude/voice (POST)`
- `639zzzzz_akku_luecken.py` – Akku-Lücken Geekworm X1206 (Besitzer 21.11.2026) – Kälteschutz beim Laden (GPIO 16), «Trotzdem laden», Notladen unter 10 %, «Akku schonen» (80 %), ge… · Einstieg: Routen `/api/akku2 (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema web):

- `python3 werkzeuge/web_rauchtest.py --browser` (Gruppe kern) – Web-Rauchtest (alle Adressen ohne / mit Anmeldung, jede Seite im Browser)
- `werkzeuge/sprachen_tour_test.py` (Gruppe kern) – Sprachen-Rundgang (Französisch, Italienisch, Rätoromanisch: die Seiten im Browser, keine englisch gebliebenen Texte)
- `werkzeuge/rucksack_test.py` (Gruppe kern) – «Digitaler Rucksack» statt «Datentausch» (5 Sprachen am Handy: neuer Name an jeder Stelle, kein alter Name sichtbar, Platz, alte Adressen g…
- `werkzeuge/kopf_chip_test.py` (Gruppe kern) – Kopf-Chip «N Hinweise» statt «alles ok», wenn etwas gemeldet wird
- `werkzeuge/werkskopie_test.py` (Gruppe kern) – Werkseinstellungen - Liste der Kopien mit Datum
- `werkzeuge/deutsch_luecken_test.py` (Gruppe kern) – Deutsche Lücken (keine englischen Texte im deutschen Web, /messages übersetzt)
- `werkzeuge/erststart_test.py` (Gruppe kern-2) – Erster Start ruhiger (Teil 639zzs - nie mehr als ein Hinweis gleichzeitig, Reihenfolge, neues Gerät ohne «Neu in dieser Version»)
- `werkzeuge/mehrstil_test.py` (Gruppe kern-2) – «Mehr-Stil» (Teil 639zzzg - Zeilen statt Karten auf Einstellungen / Schutz / Kameras / Sim / Verlauf, eine Unterseite pro Thema mit «‹ Zurü…
- `werkzeuge/live_tipps_test.py` (Gruppe kern-2) – «Gehtest & Tipps» weg von Live (Besitzer 30.11.2026): Live ohne den Block, «?» auf Live = «Hilfe zu dieser Seite» mit den Tipps zuerst + Ru…
- `werkzeuge/tipps_ausblenden_test.py` (Gruppe kern-2) – «Tipps & Tricks ausblenden» (Besitzer 07.12.2026): ✕ auf der Karte (44 px, klappt nicht auf) = tips_cards aus auf allen Seiten und Geräten,…
- `werkzeuge/favoriten_test.py` (Gruppe kern-2) – «★ Favoriten» (Teil 639zzzi - Reiter in 5 Sprachen bei 390 px, leer, «+ Hinzufügen», Kacheln schalten direkt, «Aus» mit PIN, ziehen / ✕, ☆…
- `werkzeuge/leiste_test.py` (Gruppe kern-2) – Eine Zeile weniger (Teil 639o, 4.x - keine Leiste unter den Reitern, «🎓 Experte» / «Einfach» neben 🔍 (sonst Statuszeile / Kopfzeile), Live…
- `werkzeuge/schliessen_test.py` (Gruppe kern-2) – Jede Seite hat einen Weg zurück (Besitzer 15.11.2026, App vom Home-Bildschirm nachgemacht: navigator.standalone / display-mode standalone,…
- `werkzeuge/fenster_test.py` (Gruppe kern-2) – Unterseiten als Fenster (Teil 639zzzzx – ab Werk «Ganze Seite» (4.66.0, eigene Wahl bleibt), Mitte, Von unten / Von der Seite / Ganze Seite…
- `werkzeuge/live_sauber_test.py` (Gruppe kern-2) – Live-Bild sauber (Knöpfe und Kacheln erst nach einem Tipp, 4 s, Vollbild, Maus, Schalter)
- `werkzeuge/animation_test.py` (Gruppe kern-2) – Animationen und CPU-Chip (Teil 639zzze - Chip im Live-Bild alle 2 s, auf nichts anderem, Kompass, atmender Punkt, Auge, aus bei «Bewegung r…
- `werkzeuge/joystick_klappen_test.py` (Gruppe kern-2) – «🕹 Kopf steuern» in «Bedienung» für sich einklappbar (Teil 536 – Standard offen, gemerkt «mw-open:headctl», Schnellschalter / «Einstellunge…
- `werkzeuge/schliessen_alle_test.py` (Gruppe kern-2) – Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück; Teil 341): jede Adresse aus der App als Seite (Dateien in der…
- `werkzeuge/claude_fuehrer_test.py` (Gruppe kern-3) – «Claude-Führer» 🤖 (Teil 639zzzzk_claude_zzz_fuehrer): Ersatz-Cloud (Anthropic, tool_use), nie das echte Internet: Lader / API nur Administr…
- `werkzeuge/ruhemodus_test.py` (Gruppe kern-3) – «😴 Ruhemodus» (Teil 639zzzzzzzzzzr + 390 rest_tick): /api/rest 30 Min. / bis ich es beende / aus / ungültig, nur Administrator (Familie, oh…
- `werkzeuge/controller_pi_test.py` (Gruppe kern-3) – «🎮 Game-Controller direkt am Pi» (Teil 639zzzzzzzzx): nachgestelltes evdev-Gerät (pty + struct input_event, /sys-Ordner mit Akku), echter L…
- `werkzeuge/claude_vollbild_zurueck_test.py` (Gruppe kern-3) – Chat aus dem Vollbild zurück ins Fenster von «Mehr» (639zzzzk_claude_chat_seite, 639zzzzx, 4.66.0): Mehr → Chat im Fenster (Titel + rundes…
- `werkzeuge/seiten_gleich_test.py` (Gruppe kern-5) – Seiten über PAGE_FILTERS (Phase 2, P8b, Teil 510): render_page nur in 510, keine neue Hülle (auch nicht in …_PY), jede Vorlage × Varianten…
- `werkzeuge/tote_links_test.py` (Gruppe rechte) – Tote Links (Besitzer 29.11.2026): jede Adresse im Quelltext hat eine Seite, ?setting= / neu_ziele / Favoriten / Mehr-Stil-Zeilen zeigen auf…
- `werkzeuge/untermenues_wie_radio_test.py` (Gruppe rechte-2) – Alle Untermenüs wie Radio (Besitzer 09.12.2026, Teil 639zzzzx MWFX), Teil 1: «Ganze Seite» – das Inventar aus der App gesammelt (Reiter + U…
- `werkzeuge/untermenues_wie_radio_test.py` (Gruppe daten-2) – Alle Untermenüs wie Radio, Teil 2: «Von unten» für jedes Untermenü (Stil-Klasse, Symbol + Titel, rundes ×, Ebenen), Stichproben «Mitte» (Ha…

## Thema fenster

Pi-Fenster (Tkinter): jeder Test, der das Fenster (auch mit Ersatz-tkinter) prüft

Teile (19):

- `571a_fenster_push.py` – Fenster «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert), gleich aufgebaut wie die Web-Seite (531a). · Einstieg: _px_tk_build_section() (App._build_section), _px_tk_panel(), _px_tk_card()
- `572_fenster_reiter.py` – Fenster – die Reiter Verlauf, Mehr und Simulator und der Assistent «Erkennung verbessern» im Fenster. · Einstieg: _tk_history_bar(), _tk_more_bar(), _tk_sim_head(), _tune_win() (an App gehängt)
- `575_fenster_erkennung.py` – Fenster und Einstellungen für Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen. · Einstieg: Einträge in TOGGLES / SLIDERS (Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen), App._walktest
- `576_fenster_zeitleiste.py` – Fenster: Zeitleiste der Nacht als einfache Liste, dazu der Wochenbericht. · Einstieg: tk_timeline_win()
- `581_fenster_ansicht.py` – Fenster – «Ansicht» des Reiters Live wie auf der Webseite (Vorlagen, Anordnung, Bildgrösse, Grösse, Lieblingsknöpfe, Karten, Joystick). · Einstieg: tkv(), tkv_set(), _tkv_build() (App._build), _tkv_dialog(), TKV_PRESETS
- `582_fenster_platz.py` – Fenster «Platz einrichten» (wie /place im Web) und «Blickwinkel der Kamera» im Abschnitt Kamera / Servos. · Einstieg: App._place (Fenster «Platz einrichten»), App._fov_box
- `585_fenster_guide2.py` – Fenster: Guide 2 – Einrichtung schnell / ausgiebig, Rundgang pro Reiter (Rahmen + Textfeld), «?» bei Einstellungen, Tipp des Tages, «Auf Werkseinstel… · Einstieg: _g2_tk_wizard(), _g2_tk_tour(), _g2_tk_tab(), _g2_tk_run(), TK_G2_TOURS
- `588_fenster_servo.py` – Einstellungen «Servo-Bewegung & Sicherheit» (Web und Fenster), Fenster «Servos» (Not-Aus / Freigeben, wer steuert, Teach-in-Positionen, Diagnose mit… · Einstieg: Abschnitt «Servo-Bewegung & Sicherheit» (SLIDERS / TOGGLES / TEXTS), servo_tk_line(), App._srv_win, App._srv_estop_btn
- `592_fenster_spiel_online.py` – Fenster – im Reiter Simulator die Karte «Spiel: Mensch gegen KI · Online-Einladung» (wie im Web, 543): beide Runden starten, Ergebnis, Einladungslink… · Einstieg: _tk_gonl_card(), _tk_sim_head()
- `593_fenster_aufraeumen.py` – Aufräumen im Fenster – Gruppe «Tierart» in der KI-Erkennung (wie «KI-Modell»). · Einstieg: App._tk_species_group
- `595_fenster_simstopp.py` – Fenster: der Knopf «⏹ Stopp» (Not-Aus der Servos) verschwindet in der Simulation (CFG sim_on) – dort werden die echten Servos nicht benutzt. · Einstieg: _ss_fbtn() (App._fbtn), _ss_refresh() (App._refresh)
- `599a_fenster_parcours.py` – Verfolgungs-Parcours im Fenster (Regler «Vorausschauen» bei Kamera / Servos, Karte im Reiter Simulator mit dem letzten Lauf, Start, Vorschlag des Aut… · Einstieg: _tk_parc_txt(), _tk_sim_head(), Regler in SLIDERS
- `599b_fenster_smalltv.py` – Zusatz-Bildschirm SmallTV (Teil 552) – Einstellungen (Web und Fenster lesen dieselben Listen), Abschnitt im Fenster (Liste, Testbild, Suche, Einricht… · Einstieg: _stv_tk_build_section() (App._build_section), _stv_tk_panel(), Einträge in TOGGLES / SLIDERS
- `599c_fenster_led.py` – Status-LED und Tasten (163a) – Einstellungen (Web und Fenster lesen dieselben Listen, Gruppe «Licht & Ton»), Statuszeile «LED: Wachsam (orange)», «LE… · Einstieg: led_routes() / _599c_routes (/api/led, ROUTE_HOOKS), led_api(), LED_JS, _led_tk_panel(), Einträge in TOGGLES / SLIDERS…
- `599d_fenster_nacht.py` – Nacht-Testlauf im Fenster (Karte im Reiter Simulator: Stand, letzter Bericht, Start / Abbrechen nur für den Besitzer, Bericht im Browser). · Einstieg: _tk_nacht_txt(), _tk_sim_head()
- `599f_fenster_fehlperson.py` – Fenster: Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418), gleicher Text und gleiche Knöpfe wie im Web. · Einstieg: _app_fixp_card() (App._fixp_card), _fx_tk_refresh() (App._refresh)
- `639zzzd_daten_symbole_tk.py` – Daten – die Linien-Symbole des Kopfs für das Pi-Fenster (Alpha-Masken 20 × 20, erzeugt mit werkzeuge/symbole_tk.py aus MWI in 639zzzc).
- `639zzzzx_fenster.py` – Unterseiten als Fenster über der Seite (Besitzer 15.11.2026) – Von unten / Mitte / Von der Seite oder «Ganze Seite» wie bisher (Einstellungen → Darst…
- `639zzzzzzzzzz_menue_fenster.py` – Menü-Umbau Fenster (Besitzer 06.12.2026, Auftrag menue-fenster) – das Pi-Fenster zeigt unter «Einstellungen» dieselben Gruppen, Reihenfolge, Namen un…

Tests (`werkzeuge/ci_tests.txt`, Thema fenster):

- `werkzeuge/mehrstil_test.py` (Gruppe kern-2) – «Mehr-Stil» (Teil 639zzzg - Zeilen statt Karten auf Einstellungen / Schutz / Kameras / Sim / Verlauf, eine Unterseite pro Thema mit «‹ Zurü…
- `werkzeuge/live_tipps_test.py` (Gruppe kern-2) – «Gehtest & Tipps» weg von Live (Besitzer 30.11.2026): Live ohne den Block, «?» auf Live = «Hilfe zu dieser Seite» mit den Tipps zuerst + Ru…
- `werkzeuge/favoriten_test.py` (Gruppe kern-2) – «★ Favoriten» (Teil 639zzzi - Reiter in 5 Sprachen bei 390 px, leer, «+ Hinzufügen», Kacheln schalten direkt, «Aus» mit PIN, ziehen / ✕, ☆…
- `werkzeuge/leiste_test.py` (Gruppe kern-2) – Eine Zeile weniger (Teil 639o, 4.x - keine Leiste unter den Reitern, «🎓 Experte» / «Einfach» neben 🔍 (sonst Statuszeile / Kopfzeile), Live…
- `werkzeuge/ki_test.py` (Gruppe kern-3) – «💬 Blinki fragen» (Teile 639zzzzk_blinki_*): Ersatz-llama-server (OpenAI-kompatibel, Stream) und lokaler Ersatz für Hugging Face, nie das e…
- `werkzeuge/ruhemodus_test.py` (Gruppe kern-3) – «😴 Ruhemodus» (Teil 639zzzzzzzzzzr + 390 rest_tick): /api/rest 30 Min. / bis ich es beende / aus / ungültig, nur Administrator (Familie, oh…
- `werkzeuge/controller_pi_test.py` (Gruppe kern-3) – «🎮 Game-Controller direkt am Pi» (Teil 639zzzzzzzzx): nachgestelltes evdev-Gerät (pty + struct input_event, /sys-Ordner mit Akku), echter L…
- `werkzeuge/radio_test.py` (Gruppe kern-4) – «📻 Radio» (Teil 639zzzzd – falsches Verzeichnis radio-browser.info und lokale Testströme mit ICY, nie das echte Internet: suchen / hinzufüg…
- `werkzeuge/licht_pause_test.py` (Gruppe kern-4) – Licht höchstens 5 Min. am Stück, dann Abkühlpause (Teil 639zzzzzzzzl): erfundene Uhr + PCA9685, ganzer Weg light_set -> lights_tick (alle H…
- `werkzeuge/push_pause_test.py` (Gruppe kern-4) – Mitteilungen pausieren (Teil 639zzzzp – Halten / Ausnahmen Sabotage, SOS, Akku, Ende-Nachricht mit Zahl, Knopf «🔕 1 h pausieren» statt Sire…
- `werkzeuge/led_blinksprache_test.py` (Gruppe kern-4) – 💬 Blinksprache der LEDs (Teil 163a, 599c, 639zi, 639zzzzzzzl): höchstens 3 Blitze pro Sekunde (alle Muster), Zeitachse Status-LED mit Aufna…
- `werkzeuge/gopro_test.py` (Gruppe kern-5) – 📹 GoPro als Zusatzkamera (Teil 639zzzzzze): nachgestellter RTMP-Strom (ffmpeg testsrc2) → Empfänger mediamtx (feste Fassung, Prüfsumme) und…
- `werkzeuge/wandern_aufnahme_test.py` (Gruppe kern-5) – 🥾 Modus «Wandern / Tour» (Teil 639zzzzzzw): nachgestellte Kopf-, Weitwinkel-, Wärmebild- und GoPro-Kamera (Haken ExtraCam), nachgestellte H…
- `werkzeuge/wandern_highlights_test.py` (Gruppe kern-5) – 🎬 Tour-Video (Teil 639zzzzzzx_wandern_highlights, W2): nachgestellte Tour im Format von W1 (Spur mit Gipfel + Pause, Hand-Marke, Testvideos…
- `werkzeuge/morse_fenster_test.py` (Gruppe rechte-2) – Morse-Modus im Pi-Fenster (Teil 639zzz Schritt 2, nachgebautes tkinter: Schalter Mikrofon, Testsignal per Infrarot, Text mit Ton, Gegenstel…
- `werkzeuge/kamera_drehen_test.py` (Gruppe live) – Bild drehen für jede Kamera (639zzzzzzd): Zusatzkamera 90° + spiegeln = Bild hochkant, 45° abgelehnt, Wärmebild drehen / spiegeln (Schema),…

## Thema erkennung

Kamera, Live-Bild, Erkennung, Wärmebild, Zonen

Teile (78):

- `080_waermebild_modul.py` – Treiber Wärmebild-Modul, Klasse Hardware. · Einstieg: Hardware (Servos, Licht, Wärmebild-Modul), senxor_pins()
- `148_fehlalarm_pruefen.py` – Fehlalarme aus den Spielen prüfen, bevor sie als «keine Person» ins Training gehen (falearn). · Einstieg: fa_ring_note(), fa_ring_find(), fa_box_check()
- `163_weitwinkel.py` – Weitwinkel-Kamera (Camera Module 3 Wide NoIR) als Übersicht – Montage aus dem Simulator (/info cameras[1]), «Übersicht lenkt den Kopf» von selbst, Ko… · Einstieg: weit_sim_cam(), weit_missing(), weit_from_sim()
- `170_ki_personen.py` – KI-Modell laden und herunterladen. · Einstieg: ai_model_paths(), ai_model_download(), ai_model_dirs()
- `195_ki_eigenes_modell.py` – Eigenes KI-Modell (YOLO als ONNX, trainiert auf GitHub aus Simulator- und echten Bildern). · Einstieg: own_ai_paths(), own_ai_text(), own_ai_download()
- `196_ki_modell_auto.py` – Eigenes KI-Modell von selbst aktualisieren (täglich, nur wenn die Auswertung nicht schlechter ist). · Einstieg: own_ai_current_meta(), own_ai_not_worse(), own_ai_long_text()
- `197_ki_daten.py` – KI-Daten aufräumen – Trainingspaket mit «Vielfalt», Liste der Pakete, alte Pakete löschen (Web und Fenster). · Einstieg: kidata_export(), kidata_packs(), kidata_tk_build()
- `200_erkennung_videoquellen.py` – Video-Quellen (USB, Pi-Kamera, Netz). · Einstieg: open_source() (210), source_label(), cam_turn_frame()
- `230_waermebild.py` – Wärmebild-Überlagerung, Nachtsicht, Easter Egg (Herz). · Einstieg: ThermalCam, thermal_absent(), ccw_heart()
- `232_waermebild_person.py` – Personen im Wärmebild (nachts, wenn die normale Kamera nichts sieht). · Einstieg: thermal_person_active(), foot_estimate(), cam_height_info()
- `312_erkennung_assistent.py` – Assistent «Erkennung verbessern» – ein geführter Ablauf statt sechs einzelner Funktionen. · Einstieg: tune_assist_start(), tune_assist_stop(), tune_assist_undo()
- `315_referenz_scan.py` – Referenz-Scan (2.95.97). · Einstieg: refscan_meta(), refscan_start(), refscan_dir()
- `316_panorama_bericht.py` – Panorama-Bericht «Fehlende Gegenstände» (aus dem Referenz-Scan). · Einstieg: pano_canvas(), pano_build(), pano_list()
- `317_platz.py` – «Platz einrichten» – ein Assistent nach dem Hinstellen: Rundblick, Vorschläge, Zelt / Zugang / Wertsachen / Ignorieren, Platz-Datensatz (place_items… · Einstieg: place_dir(), place_info(), place_start()
- `318_blickwinkel.py` – «Blickwinkel der Kamera» pro Kamera (Hauptkamera und jede Zusatzkamera): Liste der Kamera-Module, eigener Wert, automatisch erkannt (picamera2 / Simu… · Einstieg: cam_fov_hv(), cam_on_head(), cam_fov_h()
- `341_schliessen_ansicht.py` – Schliessen-Knopf überall (Besitzer 05.12.2026, Vollbild-Browser ohne Zurück-Taste): eine Datei, die direkt im Browser geöffnet wird (Bild, SVG, PDF,… · Einstieg: way_home(), way_back_kind(), way_back_view()
- `375_gesichter_verpixeln.py` – Gesichter verpixeln beim Teilen (nur die geteilte Kopie, das Original bleibt). · Einstieg: faces_pixelate(), faces_blur_image(), faces_blur_jpg()
- `396_kopf_abschrecken_zielen.py` – Abschrecken mit Ziel – beim Abschrecken (Licht, Blitzlicht, Sirene) dreht der Kopf Licht und Sirene zur Person oder zum Zelt (über den Kopf-Koordinat… · Einstieg: kopf_deter_target(), kopf_deter_aim()
- `411_nebel_daemmerung.py` – Nebel-Modus (Kontrast vor der KI anheben, Wärmebild zählt mehr, kein Sabotage-Alarm «Kamera verdreht» im Nebel) und strengere Dämmerung / Wind (Perso… · Einstieg: fog_twi_frame() (pro Bild: Nebel + Dämmerung), fog_on(), fog_ai_input(), fog_tamper_quiet(), strict_gate(), veh_light_v…
- `416_verfolgung_parcours.py` – Verfolgungs-Parcours des Simulators (Lektionen starten, Läufe speichern, A/B-Vergleich, Auto-Tuning nur als Vorschlag, mit / ohne Weitwinkel-Übergabe… · Einstieg: parc_start(), parc_ab(), parc_tune() / parc_apply(), parc_game(), parc_hub() (Kachel 🎯), MotionWatch.track (Vorausschau…
- `417_groessen_check.py` – Grössen-Prüfung – ist das Ding für seinen Platz im Bild gross genug für eine Person? · Einstieg: size_ok(), size_learn(), size_expected()
- `418_feste_fehlperson.py` – Feste Fehl-Personen lernen (ein Personen-Kasten, der sich über Minuten nicht bewegt = Gegenstand) und Tier vor Person (Spur-Klasse). · Einstieg: fixp_track(), fixp_veto(), fixp_filter_ai(), animal_track_decide(), fixp_routes() (/api/fixp), fixp_main_js()
- `418k_kriechende_nacht.py` – Kriechende nachts – Voralarm «etwas Grosses am Boden», dann «Person?». · Einstieg: crawl_feed(), crawl_decide(), crawl_measure(), crawl_push()
- `418z_ki_zoom_weit.py` – KI-Zoom für weite Bewegung (Reichweite im Wald). · Einstieg: ai_zoom_run(), zoom_far_feed(), zoom_pick() / zoom_accept(), ai_view() / ai_unscale()
- `520_web_seiten_kameras_zonen_tagebuch.py` – Web: Kameras, Zonen, Tagebuch, Gast, Protokoll. · Einstieg: CAMS_PAGE, ZONES_PAGE, DIARY_PAGE, GUEST_PAGE, LOG_PAGE
- `535_web_erkennung.py` – Webseite: Gehtest (Live und Schutz), Akku-Sparen auf der Schutz-Seite. · Einstieg: WALKTEST_JS (in WEB_PAGE eingesetzt), WALKTEST_DE
- `536_web_live_ansicht.py` – Live-Seite neu angeordnet: Hoch- / Querformat, Bild immer ganz sichtbar, «Ansicht» (Vorlagen, Bildgrösse, Lieblingsknöpfe, Karten, Bearbeiten). · Einstieg: LIVE_VIEW_JS (in WEB_PAGE eingesetzt), live_has_head()
- `537_web_platz.py` – Webseite «Platz einrichten» (/place), die Karte auf der Schutz-Seite, das Angebot nach dem Hinstellen und «Blickwinkel der Kamera» in den Einstellung… · Einstieg: place_routes() (/place, /api/place, /api/camfov), place_page(), PLACE_PAGE, PLACE_MAIN_JS
- `538_web_controller_ansicht.py` – Web: «Controller-Ansicht» der Live-Seite für Handy und Tablet (Live-Bild + Simulator-Bild, Game-Controller, Gesten). · Einstieg: PADVIEW_JS (in WEB_PAGE eingesetzt)
- `543_web_spiel_waechter.py` – «Wächter-Werkzeuge» der Wächter an MoveEye im Spiel des 3D-Simulators (Energie, Licht, Sirene, Scan, Zoom, Hinweis-Marken). · Einstieg: WAECHTER_JS (in WEB_PAGE eingesetzt)
- `546_web_ki_hilfe.py` – «KI-Hilfe» für den Menschen am Auslöser (KI-Rahmen, KI zielt, KI-Autopilot) – Live-Seite, Controller-Ansicht, Kopf folgt, Runde «mit KI-Hilfe». · Einstieg: kihilfe_mode(), kihilfe_follow(), kihilfe_frame(), kihilfe_api(), KIH_JS (in WEB_PAGE eingesetzt)
- `548_web_ki_waechter.py` – Web: «🤖 MoveEye als KI-Wächter» in der Karte «Spiel» der Seite Simulator (Schalter, Liste «gegen die KI») und das Simulator-Fenster ohne Einblendunge… · Einstieg: KIG_JS (in SIM_PAGE eingesetzt), KIG_KEYS
- `557_waermebild_ausrichten.py` – Assistent «Wärmebild ausrichten (warme Hand)» (Web /thermal_align und Fenster), Wärmebild-Modell des Simulators (Thermal-90 oder 45°), Texte und Anle… · Einstieg: talign_routes() (/thermal_align, /api/thermal_align), talign_start(), talign_fit(), talign_apply(), talign_sim()
- `568_uebersetzungen_weit.py` – Übersetzungen und Anleitung der Weitwinkel-Kamera im Simulator (Teile 163 / 591). · Einstieg: _HX_weit (hx_register), Anleitung in HELP_PAGE
- `569_uebersetzungen_parcours.py` – Übersetzungen und Anleitung des Verfolgungs-Parcours (Teile 416 / 599). · Einstieg: _HX_parc (hx_register), Anleitung in HELP_PAGE
- `575_fenster_erkennung.py` – Fenster und Einstellungen für Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen. · Einstieg: Einträge in TOGGLES / SLIDERS (Gehtest, Entfernung, Wärmebild-Personen, Akku-Sparen), App._walktest
- `579_ki_modell_auto_schalter.py` – Schalter «Eigenes Modell von selbst aktualisieren» (Teil 196) für Web und Fenster. · Einstieg: Eintrag ai_own_auto in TOGGLES (Teil 196)
- `579b_nacht_testlauf.py` – Nacht-Testlauf mit dem 3D-Simulator (eine ganze Nacht mit Wahrheit, Abgleich Treffer / verpasst / Fehlalarme mit Ursache, Bericht am Morgen mit Push,… · Einstieg: nacht_start() / nacht_stop(), nacht_api() (/api/nacht, /nacht), nacht_match(), nacht_summary(), nacht_auto_loop()
- `581_fenster_ansicht.py` – Fenster – «Ansicht» des Reiters Live wie auf der Webseite (Vorlagen, Anordnung, Bildgrösse, Grösse, Lieblingsknöpfe, Karten, Joystick). · Einstieg: tkv(), tkv_set(), _tkv_build() (App._build), _tkv_dialog(), TKV_PRESETS
- `582_fenster_platz.py` – Fenster «Platz einrichten» (wie /place im Web) und «Blickwinkel der Kamera» im Abschnitt Kamera / Servos. · Einstieg: App._place (Fenster «Platz einrichten»), App._fov_box
- `591_web_weitwinkel.py` – Weitwinkel-Kamera des Simulators auf den Seiten (Kachel in der Simulator-Zentrale und in Sim-Kompakt, Bild antippen = gross, Montage wählen), Zustand… · Einstieg: WIDE_JS, sim_state(), source_label(), open_source(), sim_hub()
- `599a_fenster_parcours.py` – Verfolgungs-Parcours im Fenster (Regler «Vorausschauen» bei Kamera / Servos, Karte im Reiter Simulator mit dem letzten Lauf, Start, Vorschlag des Aut… · Einstieg: _tk_parc_txt(), _tk_sim_head(), Regler in SLIDERS
- `599d_fenster_nacht.py` – Nacht-Testlauf im Fenster (Karte im Reiter Simulator: Stand, letzter Bericht, Start / Abbrechen nur für den Besitzer, Bericht im Browser). · Einstieg: _tk_nacht_txt(), _tk_sim_head()
- `599e_uebersetzungen_nacht.py` – Übersetzungen und Anleitungs-Absatz zum Nacht-Testlauf (Teile 579b / 599d). · Einstieg: _HX_nacht (hx_register), Anleitungs-Absatz in HELP_PAGE
- `599f_fenster_fehlperson.py` – Fenster: Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418), gleicher Text und gleiche Knöpfe wie im Web. · Einstieg: _app_fixp_card() (App._fixp_card), _fx_tk_refresh() (App._refresh)
- `604_uebersetzungen_erkennung.py` – Übersetzungen für Gehtest, Entfernung, Wärmebild-Personen und Akku-Sparen (2.98.13). · Einstieg: _HX_ERKENNUNG (über hx_register (560): Deutsch + TRX fr / it / rm), _help_erk() (Abschnitt in HELP_PAGE de / en und HEL…
- `607_uebersetzungen_modell.py` – Übersetzungen «Eigenes KI-Modell» (Teil 195). · Einstieg: _HX_MODELL (über hx_register (560): Deutsch + TRX fr / it / rm) – «Eigenes KI-Modell» (195)
- `614_uebersetzungen_training.py` – Übersetzungen «KI trainieren» / eigenes Modell von selbst aktualisieren (Teile 195, 196, 579). · Einstieg: _HX_TRAINING (über hx_register (560): Deutsch + TRX fr / it / rm) – «KI trainieren» (195, 196, 579)
- `617_uebersetzungen_platz.py` – Übersetzungen «Dein Platz» (früher «Zwilling deines Platzes», Aufräumen 29.10.2026). · Einstieg: _HX_PLATZ (über hx_register (560): Deutsch + TRX fr / it / rm) – «Dein Platz»
- `618_uebersetzungen_kisicher.py` – Übersetzungen «KI-Daten aufräumen» (Teil 197) und «Anmelden nur verschlüsselt» (Teil 574). · Einstieg: _HX_KISICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_kisicher() (HELP_PAGE / HELP_X)
- `624_uebersetzungen_platzein.py` – Übersetzungen und Anleitung «Platz einrichten» (317, 537, 582) und «Blickwinkel der Kamera» (318). · Einstieg: _HX_PLATZEIN (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--PLACEJS--> = Skript von 537), _help_pl…
- `626_uebersetzungen_live.py` – Übersetzungen der neu angeordneten Live-Seite (536, Web) und des Fensters (570). · Einstieg: _HX_live (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE*/ = deutsche Texte)
- `627_uebersetzungen_live2.py` – Übersetzungen zu 2.98.29 Live-Seite (ein Bearbeiten-Modus, «Für alle Geräte», Grösse) und Fenster-«Ansicht» (536, 581). · Einstieg: _HX_live2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE2*/ = deutsche Texte)
- `639_uebersetzungen_falearn.py` – Übersetzungen «Lernbilder prüfen» (Fehlalarme aus den Spielen, 148). · Einstieg: _HX_FALEARN (über hx_register (560): Deutsch + TRX fr / it / rm) – «Lernbilder prüfen» (148)
- `639g_uebersetzungen_entdecken.py` – Übersetzungen der Kachel «Entdeckungen» der Simulator-Zentrale (139, Erlebniswelt 20–23 – Entdeckungsbuch des 3D-Simulators). · Einstieg: _HX_DISC (über hx_register (560): Deutsch + TRX fr / it / rm) – Kachel «Entdeckungen» (139)
- `639k_uebersetzungen_nebel.py` – Übersetzungen des Nebel-Modus (411): Hinweis im Licht-Chip der Seite und des Fensters. · Einstieg: _HX_NEBEL (über hx_register (560): Deutsch + TRX fr / it / rm) – Nebel-Modus (411)
- `639l_uebersetzungen_fehlperson.py` – Übersetzungen und Karte «Hier steht etwas, das wie eine Person aussieht – ignorieren?» (feste Fehl-Personen, 418) auf der Hauptseite, Anleitungs-Absa… · Einstieg: _HX_FIXP (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (fixp_main_js(), Karte von 418), Absatz in HELP…
- `639r_meine_ansicht.py` – «Meine Ansicht» – der mittlere Knopf der Bedienleiste (639o, Fenster 570, Simulator bedienleiste.gd): die Menüs / Karten auf- und zugeklappt, wie der… · Einstieg: ansicht_api(), ansicht_get(), ansicht_set() (pro Benutzer und Seite), _um_639r() / ansicht_mig() (in CFG_MIGRATIONS)
- `639x_uebersetzungen_kriechende.py` – Übersetzungen für Kriechende nachts (418k) und den KI-Zoom (418z). · Einstieg: _HX_E3 (über hx_register (560): Deutsch + TRX fr / it / rm), _HELP_E3 (Abschnitt in HELP_PAGE / HELP_X)
- `639y_ruhebild.py` – Ruhebild – ein ruhiges Platzhalterbild statt Schwarz / «NO CAMERA FOUND», solange der Simulator startet, sich aktualisiert, eine Szene lädt oder nich… · Einstieg: simwait_reason(), calm_frame() (statt Schwarz / «NO CAMERA FOUND»), simwait_jpeg() (/sim/view.jpg), simwait_info(), SIM…
- `639zt_sim_ansicht.py` – «Sim-Ansicht» der Live-Seite im Simulator-Betrieb (Handy / Tablet zuerst): grosses Simulator-Bild, grosse Touch-Knöpfe (IR, Licht, Sirene, Aufnahme,… · Einstieg: SIMV_JS (Sim-Ansicht der Live-Seite in WEB_PAGE, nur im Simulator-Betrieb), _help_simv()
- `639zv_drei_ansichten.py` – «Drei Kamera-Ansichten» – Knopf «Ansicht» schaltet das Hauptbild 🎯 Kopf → 🌡 Wärmebild → 🔭 Weitwinkel (lang drücken = Auswahl), kleines Übersichtsbild… · Einstieg: view3_info(), view3_frame() (Rahmen im Weitwinkelbild), view3_wide_cam(), VIEW3_JS, VIEW3_ORDER, _v3_tk_update_video()…
- `639zw_weit_wache.py` – «Weitwinkel = Wache, Kopf = Detektiv» – leichte KI auf dem Weitwinkelbild (nur Person, optional Tier / Fahrzeug ruft den Kopf), Auslösezonen im Weitw… · Einstieg: weit_ki_frame(), weit_pick(), wk_ai(), wk_zones_active(), alarm_gate(), fus_decide() (Wärmebild-Bestätigung), _639zw_ro…
- `639zy_fehlalarm_push.py` – Paket «Fehlalarme und Pushes» – doppelte Bestätigung messbar (ab Werk in einer Zeile), Fehlalarm-Stellen lernen (3 × in 7 Tagen -> eine Frage «künfti… · Einstieg: fp_spot_note() / fp_spot_ask() (Fehlalarm-Stellen lernen), wind_guard_filter(), fp_bundle_add() / fp_bundle_take() (Pus…
- `639zz_objekte_profile.py` – Objekte und Profile – Erkennungsprofile (🏕️ Nacht am Zelt, 🌳 Garten tagsüber, 🏠 Hausüberwachung, 🔋 Akku sparen; von Hand, per Zeitplan oder bei tiefe… · Einstieg: PROFILES, prof_effective(), prof_tick(), prof_set(), ThingsWatch / SeenWatch / StaticChange, obj_push(), _639zz_routes(…
- `639zzd_bestimmen.py` – «🌿 Bestimmen» im Datentausch – die Art auf einem Foto erkennen (Pflanze, Tier, Pilz, Insekt) mit BioCLIP 1 ganz auf dem Pi: die drei wahrscheinlichst… · Einstieg: bio_infer(), bio_card(), bio_install() / bio_download(), bio_info_get() (Artinfo), _639zzd_routes() (/api/tausch/bio; i…
- `639zze_untersuchen.py` – «🔍 Untersuchen» – ein Sofortbild der Live-Ansicht (Kopf, Weitwinkel, Wärmebild) oder ein hochgeladenes Foto untersuchen: Personen / Tiere / Fahrzeuge… · Einstieg: unt_start(), unt_detect(), unt_bio(), unt_state(), _639zze_routes() / _639zze_routes_2() (/api/untersuchen…; in ROUTE_H…
- `639zzf_bildkopf.py` – Bildgrösse aus dem Dateikopf (vor cv2.imdecode bei hochgeladenen Bildern – Schutz vor Pixelbomben). · Einstieg: img_head(), img_head_ok(), img_decode_checked() (vor cv2.imdecode), IMG_MP_MAX, IMG_SIDE_MAX
- `639zzi_kamerawahl.py` – «Kamerawahl» – auf echter Hardware kleine Bilder (Kacheln) aller Videoquellen auf dem Live-Bild (Kopf, Weitwinkel, Wärmebild, USB-, Pi- und Netzwerk-… · Einstieg: kw_list(), kw_find(), KwPreview / kw_pv() (/cam_view/…), kw_thumb() (/cam_thumb/…), kw_routes() / _639zzi_routes() (in…
- `639zzj_live_sauber.py` – «Live-Bild sauber» – die Knöpfe auf dem Live-Bild (🎮, 🔍, 📷, Ansicht, Vollbild …) und die Kamera-Kacheln (639zzi, #v3-mini) sind ab Werk versteckt; An… · Einstieg: LVK_JS (Knöpfe auf dem Live-Bild ab Werk versteckt, Antippen zeigt sie), LVK_MS, _help_lvk()
- `639zzzl_lupe.py` – «🔍 Lupe» im Live-Bild – nur das Bild vergrössern (nicht die Seite): Rahmen ziehen, mit zwei Fingern zoomen, mit einem Finger verschieben, Doppeltipp… · Einstieg: Routen `/api/lupe (POST)`, `/api/lupe/crop.jpg`, `/g/<token>/lupe` … (+1)
- `639zzzm_kamera_doppelt.py` – ein Sensor = ein Eintrag – nach Simulator aus kommt genau die Kamera-Liste von vorher zurück, keine zweite «Pi camera 0», Selbstheilung beim Start (T…
- `639zzzw_glutwaechter.py` – «🔥 Glut-Wächter» – Feuerstelle einmal merken (Kopf + heisser Bereich im Wärmebild), «Ist das Feuer aus?» (Kopf dreht hin, ein paar Wärmebilder, höchs… · Einstieg: Routen `/api/glut (POST)`, `/api/glut/bild.jpg`
- `639zzzz_zeitfenster.py` – «⏪ Zeitfenster» im Live-Bild – Damals / Jetzt pro Blickrichtung mit Trennbalken, Änderungen markieren, «wann hat sich das geändert?» (binäre Suche) m… · Einstieg: Routen `/api/zeitfenster`, `/api/zeitfenster/bild`, `/api/zeitfenster/diff` … (+1)
- `639zzzzb_push_live.py` – Knopf «📷 Live öffnen» in den Alarm-, Personen- und Bewegungs-Pushes (ntfy, Telegram, Pushover, Web-Push) – damit er auch auf der Apple Watch steht (g…
- `639zzzzm_markier_karte.py` – «📍 Markier-Karte» (experimentell, ab Werk aus) – eine gedruckte Karte mit einem grossen ArUco-Marker vor die Kopf-Kamera halten: MoveEye piepst, folg… · Einstieg: Routen `/api/mk (POST)`, `/karten/markier`
- `639zzzzzx_waermebild_pruefen.py` – «Wärmebild prüfen und reparieren» (Mehr → Werkzeuge, nur Admin; Fenster: Einstellungen → Wärmebild): prüft Schritt für Schritt config.txt, /dev/spide… · Einstieg: Routen `/api/thermal_check (POST)`
- `639zzzzzzd_kamera_drehen.py` – «Bild drehen» für JEDE Kamera (Besitzer 28.11.2026) – Weitwinkel / Übersicht, Zusatzkameras (USB, Netzwerk, Simulator) und Wärmebild, wie bei der Hau… · Einstieg: Routen `/api/camturn (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema erkennung):

- `werkzeuge/live_tipps_test.py` (Gruppe kern-2) – «Gehtest & Tipps» weg von Live (Besitzer 30.11.2026): Live ohne den Block, «?» auf Live = «Hilfe zu dieser Seite» mit den Tipps zuerst + Ru…
- `werkzeuge/live_sauber_test.py` (Gruppe kern-2) – Live-Bild sauber (Knöpfe und Kacheln erst nach einem Tipp, 4 s, Vollbild, Maus, Schalter)
- `werkzeuge/animation_test.py` (Gruppe kern-2) – Animationen und CPU-Chip (Teil 639zzze - Chip im Live-Bild alle 2 s, auf nichts anderem, Kompass, atmender Punkt, Auge, aus bei «Bewegung r…
- `werkzeuge/joystick_klappen_test.py` (Gruppe kern-2) – «🕹 Kopf steuern» in «Bedienung» für sich einklappbar (Teil 536 – Standard offen, gemerkt «mw-open:headctl», Schnellschalter / «Einstellunge…
- `werkzeuge/weit_zonen_test.py` (Gruppe kern-4) – Weitwinkel-KI: Zonen pro Montage mit Zielen, Rechte, Wärmebild-Bestätigung nachts nach dem Update (Hinweis einmal), Kameras-Karte
- `werkzeuge/aufnahme_codec_test.py` (Gruppe kern-4) – Aufnahme mit Ersatz-Encoder (4.14.1, Teil 420): Hardware-Encoder / libx264 / ffmpeg fehlen -> trotzdem eine Aufnahme, genau eine Zeile im P…
- `werkzeuge/protokoll_ruhe_test.py` (Gruppe kern-4) – Ruhiges Protokoll (kein Hin und Her bei walk_frames und Wind)
- `werkzeuge/gopro_test.py` (Gruppe kern-5) – 📹 GoPro als Zusatzkamera (Teil 639zzzzzze): nachgestellter RTMP-Strom (ffmpeg testsrc2) → Empfänger mediamtx (feste Fassung, Prüfsumme) und…
- `werkzeuge/gopro_ble_test.py` (Gruppe kern-5) – GoPro über Bluetooth, Hero 9+ (639zzzzzzf, Open GoPro): nachgestellte Kamera als Ersatz für bleak – Suche (0xFEA6), Koppeln ohne / mit Kopp…
- `werkzeuge/markier_karte_test.py` (Gruppe rechte) – Markier-Karte (Teil 639zzzzm - Selbsttest, ohne cv2.aruco sauber aus (CI-OpenCV), mit ArUco: Demo-Kamera mit Marker, Folgen, Punkt 1 nach U…
- `werkzeuge/bildstrom_test.py` (Gruppe live) – Kamerabilder im Browser (Verbindungen, Selbstheilung, Neu laden bleibt im Reiter)
- `werkzeuge/ansichten_test.py` (Gruppe live) – Drei Kamera-Ansichten (Kopf / Wärmebild / Weitwinkel, Übersichtsbild, pro Gerät gemerkt)
- `werkzeuge/untersuchen_test.py` (Gruppe live) – «🔍 Untersuchen» im Live-Bild (Ausschnitt, Kopf, Weitwinkel, Wärmebild, Hochladen, Rechte, Gäste, Funde, Zeitlimit, Browser)
- `werkzeuge/kamerawahl_test.py` (Gruppe live) – Kamerawahl (kleine Bilder aller Videoquellen, Antippen wechselt nur das grosse Bild, Passwort nie im Browser)
- `werkzeuge/kamera_drehen_test.py` (Gruppe live) – Bild drehen für jede Kamera (639zzzzzzd): Zusatzkamera 90° + spiegeln = Bild hochkant, 45° abgelehnt, Wärmebild drehen / spiegeln (Schema),…
- `werkzeuge/lupe_test.py` (Gruppe live) – «🔍 Lupe» im Live-Bild (Rechte, Grenzen, Rate, Privatsphäre-Zone schwarz, schärfer als der Strom, Kopf erlaubt / nicht, Ort folgt; Handy Tou…
- `werkzeuge/nachtsicht_test.py` (Gruppe live) – Kachel «🌙 Nachtsicht» (aus = aus, auch nach «Heute Nacht bewachen» / automatisch, bleibt aus im Dunkeln über viele Bilder und nach Neustart…
- `werkzeuge/sim_kamera_zurueck_test.py` (Gruppe live) – Simulator aus: genau die Kamera-Liste von vorher, keine zweite «Pi camera 0», Selbstheilung (falsches picamera2, ein Öffnen pro Sensor)
- `werkzeuge/waermebild_pruefen_test.py` (Gruppe live) – Wärmebild prüfen: Thermal-90 nachgestellt (Treiber fehlt, GPIO 7 belegt, I2C still, kein DATA READY, gut, CS-Pin 8), Kopfbild läuft weiter,…
- `werkzeuge/zeitfenster_test.py` (Gruppe live-2) – «⏪ Zeitfenster» (Teil 639zzzz – Bilder pro Richtung ohne Kopfbewegung (Runde, stündlich, Zeitraffer), Suche nach Richtung / Zeit, Änderunge…
- `werkzeuge/glut_test.py` (Gruppe live-2) – «🔥 Glut-Wächter» mit erfundenen Wärmebildern (merken, «aus» / «Glut», 400+, Kopf hin und zurück, Wache: wieder heiss / neuer heisser Punkt…
- `werkzeuge/wasdas_zoom_test.py` (Gruppe live-2) – «Was war das?» mit vergrösserten Rahmen (Teil 066 – höchstens 3 Ausschnitte, die grössten; rechts vom Bild wenn Platz, sonst darunter; aus…
- `werkzeuge/gaeste_licht_test.py` (Gruppe live-2) – «🔦 Gäste erwartet» (Teil 639zzzzzg): Bodenpunkt, Licht 2 m voraus in Gehrichtung, Umdrehen, Person bleibt im Bild der Kopf-Kamera, Ziel err…

## Thema hardware

Akku, Servos, Licht, LEDs, Netz, Transport

Teile (40):

- `074_servo_diagnose.py` – Servo-Selbstdiagnose wie bei einer Robotersteuerung: Fehlerspeicher, Betriebsstunden, gefahrene Grad und Bewegungen pro Achse, Wartungshinweise, Expo… · Einstieg: servo_diag_clear_faults(), servo_diag_service_done(), servo_diag_state()
- `076_teach_punkte.py` – Teach-in: Positionen mit dem Joystick anfahren und mit Namen speichern («Zelt», «Eingang» …) – die Wegpunkte der Patrouille, erweitert um Name und «i… · Einstieg: wp_name(), teach_list(), teach_goto()
- `100_akku.py` – Akku / USV, Systemüberwachung. · Einstieg: UPS / Akku-Erkennung (0x2D → 0x36 → 0x42), ups_x12_pins(), battery_full()
- `105_akku_sparen.py` – Akku-Sparen automatisch (unter einer Schwelle weniger Bilder, die KI seltener). · Einstieg: batt_save_active(), batt_save_text(), batt_save_pace()
- `150_zweites_wlan_tv_netzcheck.py` – zweites WLAN, USB-Tethering, TV-Anzeige, Netz-Check, WLAN-Wächter. · Einstieg: tv_show(), tv_data(), nettest_open()
- `160_netzautomatik_patrouille.py` – Netz-Automatik, Patrouille. · Einstieg: netauto_pause(), NetAuto, Patrol
- `163a_status_led.py` – Status-LED (RGB auf PCA9685 Kanal 5/6/7) oben auf dem Kopf und zwei Tasten am Gerät («Schutz», «Alarm quittieren») – Farben pro Zustand, Alarm blinkt… · Einstieg: led_flash(), led_frame(), led_button_event()
- `190_relais_wetter_tracker.py` – Relais, Wetter-Analyse, Auto-Tuner, Tracker. · Einstieg: tr_trigger(), iou(), relay_update()
- `260_mehrere_geraete.py` – mehrere Motion-Watch-Geräte. · Einstieg: device_uid(), fleet_hello(), fleet_poll_one()
- `270_mqtt.py` – MQTT / Home Assistant. · Einstieg: MqttBridge, MiniMQTT
- `280_sms_sensoren_sturm_gps_solar.py` – SMS, Sensoren, Sturmwarnung, GPS, Solar. · Einstieg: sens_used_gpios(), sens_free_gpios(), sim_sensor()
- `330_usb_geraete.py` – USB-Geräte, Spielesammlung, Seite verlassen (✕ Zurück). · Einstieg: lan_guest_ip(), usb_list()
- `400_ausschalten.py` – Pi ausschalten / neu starten. · Einstieg: power_action()
- `538_web_controller_ansicht.py` – Web: «Controller-Ansicht» der Live-Seite für Handy und Tablet (Live-Bild + Simulator-Bild, Game-Controller, Gesten). · Einstieg: PADVIEW_JS (in WEB_PAGE eingesetzt)
- `541_web_servo.py` – Webseite «Servos» (/servo): Not-Aus / Freigeben, wer den Kopf steuert, Teach-in-Positionen, Diagnose mit Export; dazu Not-Aus und «wer steuert» auf d… · Einstieg: servo_routes() (/servo, /api/servo, /api/servo/export), servo_client(), servo_api_op(), SERVO_PAGE, servo_live_js()
- `542_web_padmap.py` – EIN Controller-Konzept (MWPad): dieselbe Belegung des Game-Controllers für die Controller-Ansicht (538), die Simulator-Seite, das Handy-Spiel und den… · Einstieg: PADMAP_JS (MWPad, in WEB_PAGE und SIM_PAGE eingesetzt)
- `555_sim_servo_stoerungen.py` – Servo-Störungen aus dem 3D-Simulator – Unterspannung vom simulierten Akku, PCA9685-Reset, I2C-Fehler und blockierter Servo (Kopf folgt nicht) wie bei… · Einstieg: simservo_take(), simvals_take(), servo_release(), sim_state()
- `558p_sim_mikrofon.py` – Mithören im Simulator – aus dem Feld «mic» des 3D-Simulators (Pegel, Hintergrund, lauteste Quellen) ein Geräusch in der richtigen Lautstärke erzeugen… · Einstieg: sim_mic_pcm()
- `588_fenster_servo.py` – Einstellungen «Servo-Bewegung & Sicherheit» (Web und Fenster), Fenster «Servos» (Not-Aus / Freigeben, wer steuert, Teach-in-Positionen, Diagnose mit… · Einstieg: Abschnitt «Servo-Bewegung & Sicherheit» (SLIDERS / TOGGLES / TEXTS), servo_tk_line(), App._srv_win, App._srv_estop_btn
- `599c_fenster_led.py` – Status-LED und Tasten (163a) – Einstellungen (Web und Fenster lesen dieselben Listen, Gruppe «Licht & Ton»), Statuszeile «LED: Wachsam (orange)», «LE… · Einstieg: led_routes() / _599c_routes (/api/led, ROUTE_HOOKS), led_api(), LED_JS, _led_tk_panel(), Einträge in TOGGLES / SLIDERS…
- `623_uebersetzungen_pad2.py` – Übersetzungen des einen Controller-Konzepts (542 MWPad, 538 Controller-Ansicht, 470). · Einstieg: _HX_pad2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (deutsche Texte vor <style id="pv-css">)
- `628_uebersetzungen_padview.py` – Übersetzungen der «Controller-Ansicht» der Live-Seite (538). · Einstieg: _HX_padview (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PVDE*/ = deutsche Texte)
- `635c_push_ohne_wlan.py` – Kein WLAN-Name in ausgehenden Meldungen (Datenschutz, Besitzer 01.11.2026): Push, ntfy, Telegram, Pushover, Web-Push, E-Mail, SMS, Webhook und das Te… · Einstieg: push_no_ssid() (Sicherheitsnetz in 060 Notifier._dispatch), push_net_label(), push_ssids()
- `637_uebersetzungen_servo.py` – Übersetzungen Servo-Bewegung, Not-Aus, Teach-in und Servo-Diagnose (072, 074, 076, 539, 588); füllt das Skript der Live-Seite ein. · Einstieg: _HX_SERVO (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (<!--SERVOJS--> = servo_live_js(), Skript von…
- `639f_uebersetzungen_led.py` – Übersetzungen der Status-LED und der Tasten (163a / 599c) und der Platz im Fenster (Gruppe «Licht & Ton», nach der Menü-Struktur 639c). · Einstieg: _HX_LED (über hx_register (560): Deutsch + TRX fr / it / rm), Platz der Status-LED in TK_GROUPS («Licht & Ton»)
- `639zh_i2c_adressen.py` – I2C-Adressen (Hardware-Klärung 01.11.2026) – Solar-Strommesser INA219 nicht mehr auf der Adresse des PCA9685, Shunt 0,01 Ohm, Selbsttests. · Einstieg: _um_639zh() (in CFG_MIGRATIONS): solar_addr_migrate() (INA219 nicht auf 0x41), solar_shunt_migrate() (Shunt 0,01 Ohm)
- `639zi_lade_led.py` – Lade-LED an GPIO 13 (Pin 33; ältere Geräte GPIO 6 = Pin 31; Einstellung «charge_led_gpio»; 330 Ω, Lichtleiter hinten): leuchtet beim Laden, blinkt la… · Einstieg: charge_led_start(), charge_led_tick(), charge_led_mode(), charge_led_pin() (Einstellung charge_led_gpio), CHARGE_LED_GP…
- `639zzzh_mikrofon_info.py` – kein Mikrofon eingesteckt = ein grauer Hinweis, kein rotes Problem (Besitzer 2026-11) – ausser eine Funktion, die das Mikrofon braucht, ist an.
- `639zzzn_rucksack_netz.py` – «Digitaler Rucksack» im Netzwerk – Freigabe «rucksack» über SMB (Samba) für Windows, Mac und iPhone: Schalter nur für den Admin (ab Werk aus), eigene… · Einstieg: Routen `/api/tausch/smb (POST)`
- `639zzzo_apple_home.py` – «🏠 Apple Home» – Homebridge auf dem Pi als eigener Dienst: Kamera (Live-Bild aus dem RTSP-Strom, Foto), Bewegungsmelder bei Alarm, Schalter «Schutz»,… · Einstieg: Routen `/k/hk/<action> (POST)`, `/api/homekit (POST)`
- `639zzzt_transportmodus.py` – «🧳 Transportmodus» – für die gedruckte Transportkappe: Kopf langsam in die Grundstellung, dann Servos ohne Strom; nichts bewegt den Kopf mehr, Alarme… · Einstieg: Routen `/api/transport (POST)`
- `639zzzzu_x1206.py` – Geekworm X1206 (Besitzer 16.11.2026) – Einstellung «Lade-LED: GPIO» (neue Geräte GPIO 13, Taste «Schutz» GPIO 12; ältere Einstellungen behalten 6 / 1…
- `639zzzzy_hotspot_bevorzugen.py` – «📶 Mein Handy-Hotspot bevorzugen» – ein gespeichertes Netz als eigener Handy-Hotspot, MoveEye wechselt hin, sobald er da ist.
- `639zzzzz_akku_luecken.py` – Akku-Lücken Geekworm X1206 (Besitzer 21.11.2026) – Kälteschutz beim Laden (GPIO 16), «Trotzdem laden», Notladen unter 10 %, «Akku schonen» (80 %), ge… · Einstieg: Routen `/api/akku2 (POST)`
- `639zzzzz_schlaf_wecken.py` – Schlafen und Wecken mit der Uhr des Pi 5 (RTC-Weckalarm, Besitzer 21.11.2026) – feste Zeiten, nach der Sonne, nur bei leerem Akku, einmal «Schlafen b… · Einstieg: Routen `/api/schlaf (POST)`
- `639zzzzzg_gaeste_licht.py` – «🔦 Gäste erwartet» – Führungslicht: Gäste lösen keinen Alarm aus (nur ein leiser Push «Gast kommt»), das weisse Licht blendet weich auf und leuchtet… · Einstieg: Routen `/api/gaeste (POST)`
- `639zzzzzzzl_lade_led_rgb.py` – RGB-Lade-LED (PCA9685 Kanal 8/9/10, frei wählbar) in der gemeinsamen Blinksprache – Akkustand als 1 Blitz alle 10 s (grün / gelb / orange / rot, Schw… · Einstieg: Routen `/api/cled (POST)`
- `639zzzzzzzs_statusbox.py` – Status-Anzeige am Pi-Bildschirm (Besitzer 01.12.2026): kleines Kästchen immer obenauf, verschiebbar, eigener Prozess (grün «MoveEye läuft» / rot «Web…
- `639zzzzzzzzl_licht_pause.py` – Licht-Pause – weisses und Infrarot-Licht höchstens light_max_min Minuten am Stück, dann eine Pause zum Abkühlen (Gehäuse v6, ILS-Sterne ohne grossen…
- `639zzzzzzzzx_controller_pi.py` – «🎮 Game-Controller» – ein PS5-Controller (DualSense) per Bluetooth direkt am Pi (Besitzer 07.12.2026, Auftrag controller-pi): Kopf drehen, Kopf zur M… · Einstieg: Routen `/api/padpi (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema hardware):

- `werkzeuge/mikrofon_info_test.py` (Gruppe kern-2) – Kein Mikrofon eingesteckt = grauer Hinweis, rot nur wenn eine Funktion es braucht (Teil 639zzzh, Ersatz-arecord)
- `werkzeuge/joystick_klappen_test.py` (Gruppe kern-2) – «🕹 Kopf steuern» in «Bedienung» für sich einklappbar (Teil 536 – Standard offen, gemerkt «mw-open:headctl», Schnellschalter / «Einstellunge…
- `werkzeuge/akku_nacht_test.py` (Gruppe kern-4) – «Akku bis Sonnenaufgang?» nach einem Neustart (am Netz nie, am Akku erst nach der Einschwingzeit, einmal pro Abend auch über Neustarts, kri…
- `werkzeuge/x1206_test.py` (Gruppe kern-4) – Geekworm X1206 (Teil 100 «x12», 639zzzzu): erfundener I2C-Bus 0x2D / 0x36 / 0x42 (Reihenfolge, Werte, UPS HAT (E) und INA219 unverändert),…
- `werkzeuge/servo270_test.py` (Gruppe kern-4) – Schwenk-Servo 270°: Grenzen, Teach-in, Runde, Zonen in Grad, sim_state ±135°, Gegenprobe 180° / 360°
- `werkzeuge/sim_push_ruhe_test.py` (Gruppe kern-4) – Simulator verbinden / trennen ist kein Stromausfall (4.17.1, Teil 639zzzzq): echter BatteryMonitor.tick + ups_events + Push-Weg - keine Pus…
- `werkzeuge/licht_pause_test.py` (Gruppe kern-4) – Licht höchstens 5 Min. am Stück, dann Abkühlpause (Teil 639zzzzzzzzl): erfundene Uhr + PCA9685, ganzer Weg light_set -> lights_tick (alle H…
- `werkzeuge/led_blinksprache_test.py` (Gruppe kern-4) – 💬 Blinksprache der LEDs (Teil 163a, 599c, 639zi, 639zzzzzzzl): höchstens 3 Blitze pro Sekunde (alle Muster), Zeitachse Status-LED mit Aufna…
- `werkzeuge/waermebild_pruefen_test.py` (Gruppe live) – Wärmebild prüfen: Thermal-90 nachgestellt (Treiber fehlt, GPIO 7 belegt, I2C still, kein DATA READY, gut, CS-Pin 8), Kopfbild läuft weiter,…
- `werkzeuge/transportmodus_test.py` (Gruppe live-2) – «🧳 Transportmodus» (Teil 639zzzt - Kopf langsam in Grundstellung, dann Servos stromlos (falscher PCA9685), alles Bewegen gesperrt mit Hinwe…
- `werkzeuge/gaeste_licht_test.py` (Gruppe live-2) – «🔦 Gäste erwartet» (Teil 639zzzzzg): Bodenpunkt, Licht 2 m voraus in Gehrichtung, Umdrehen, Person bleibt im Bild der Kopf-Kamera, Ziel err…
- `werkzeuge/hotspot_bevorzugen_test.py` (Gruppe live-2) – «📶 Mein Handy-Hotspot bevorzugen» mit erfundenem nmcli / iw / ip (Schalter aus = wie bisher, aus Heim-WLAN / eigenem WLAN / ohne Netz, Gerä…
- `werkzeuge/statusbox_test.py` (Gruppe live-2) – 🟢 Status-Anzeige am Pi-Bildschirm und Web-Wächter (Teil 639zzzzzzzs, 145, 550): sichere Seite (https) hängt nicht mehr an einer stummen Ver…
- `werkzeuge/rucksack_smb_test.py` (Gruppe daten-3) – Digitaler Rucksack im Netzwerk (SMB): ab Werk aus, nur Admin, Passwort nie in Protokoll / Einstellungen / Export, Samba-Datei (kein Gast, S…
- `werkzeuge/apple_home_test.py` (Gruppe daten-3) – Apple Home (Homebridge): ab Werk aus, nur Admin sieht Code / QR, config.json (RTSP, Bewegung nur lokal, keine PIN, 600 über stdin), Schlüss…

## Thema push

Meldungen / Push

Teile (16):

- `065_nachrichten.py` – Nachrichten – alle Push-Nachrichten (ntfy / Telegram / Webhook) in einer Liste, auch vom ntfy-Server. · Einstieg: msglog_add(), msglog_list(), msglog_img()
- `066_alarm_extras.py` – Alarm-Extras – Knöpfe in der Push-Nachricht, Akku-Prognose, Morgen-Push mit Bildstreifen, «Was war das?», doppelte Bestätigung, Ansage beim Einschalt… · Einstieg: alarm_gate(), alarm_ctx_note(), alx_ntfy_actions(), Route /na/<tok>/<act>
- `068_pruefstand_pushes.py` – Prüfstand – die letzten Push-Nachrichten für den 3D-Simulator (er zählt echte Pushes statt Flackern). · Einstieg: msglog_recent()
- `522_web_nachrichten.py` – Web-Seite «Nachrichten» (Reiter Verlauf) – die Push-Nachrichten in einer Liste. · Einstieg: MSG_PAGE
- `531a_web_push_karten.py` – Web-Seite «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert) – baut die Felder des Abschnitts Benachrichtigungen um (530 ruft push… · Einstieg: PUSH_CARDS_JS (pushPanel, in WEB_PAGE eingesetzt)
- `571_alarm_einstellungen.py` – Einstellungen der Alarm-Extras (Teil 066) – Schalter und Regler für Web und Fenster. · Einstieg: Einträge in TOGGLES / SLIDERS (Alarm-Extras, Teil 066)
- `571a_fenster_push.py` – Fenster «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert), gleich aufgebaut wie die Web-Seite (531a). · Einstieg: _px_tk_build_section() (App._build_section), _px_tk_panel(), _px_tk_card()
- `579a_push_logik.py` – Push-Nachrichten neu geordnet (Logik): Kanäle als Karten, Stufen «Nur Personen · Personen + Tiere · Alles», Ruhezeiten, Bilder mit / klein / ohne, St… · Einstieg: push_routes() (/api/push), push_allowed(), quiet_now(), push_channels(), push_test_one(), Notifier.person / Notifier.pr…
- `602_uebersetzungen_alarm.py` – Übersetzungen der Alarm-Extras (Teil 066 / 571, 2.98.13). · Einstieg: _HX_ALARM (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte der Alarm-Extras (066 / 571)
- `635b_push_kurz.py` – Kurze Push-Nachrichten (Paket «Handy-Mitteilungen kurz», Besitzer 31.10.2026): ein Aufbau für alle Meldungen (Titel kurz mit Symbol, höchstens eine Z… · Einstieg: push_short(), push_long(), push_kind(), push_sim_hold(), push_frame_jpg(), push_url_is_ntfy(), PK_TEXTS, PK_TITLES
- `635c_push_ohne_wlan.py` – Kein WLAN-Name in ausgehenden Meldungen (Datenschutz, Besitzer 01.11.2026): Push, ntfy, Telegram, Pushover, Web-Push, E-Mail, SMS, Webhook und das Te… · Einstieg: push_no_ssid() (Sicherheitsnetz in 060 Notifier._dispatch), push_net_label(), push_ssids()
- `639a_uebersetzungen_push.py` – Übersetzungen und «?»-Texte der neuen Push-Nachrichten (Teile 531a, 571a, 579a), dazu: was beim Zurücksetzen bleibt. · Einstieg: _HX_PUSH (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PXDE*/), SET_HELP («?»-Texte), FACTORY_KEEP…
- `639zy_fehlalarm_push.py` – Paket «Fehlalarme und Pushes» – doppelte Bestätigung messbar (ab Werk in einer Zeile), Fehlalarm-Stellen lernen (3 × in 7 Tagen -> eine Frage «künfti… · Einstieg: fp_spot_note() / fp_spot_ask() (Fehlalarm-Stellen lernen), wind_guard_filter(), fp_bundle_add() / fp_bundle_take() (Pus…
- `639zzzzb_push_live.py` – Knopf «📷 Live öffnen» in den Alarm-, Personen- und Bewegungs-Pushes (ntfy, Telegram, Pushover, Web-Push) – damit er auch auf der Apple Watch steht (g…
- `639zzzzp_push_pause.py` – Mitteilungen eine bestimmte Zeit pausieren (15 min · 30 min · 1 h · 2 h · bis morgen früh · bis ich zurück bin · eigene Zeit) – über die Glocke 🔔 im… · Einstieg: Routen `/api/pushpause (POST)`
- `639zzzzq_sim_push_ruhe.py` – Simulator verbunden / getrennt ist kein Ereignis – keine Push «Stromausfall» / «Strom wieder da», 60 s Ruhe für Gerätemeldungen, Schalter «Während de…

Tests (`werkzeuge/ci_tests.txt`, Thema push):

- `werkzeuge/akku_nacht_test.py` (Gruppe kern-4) – «Akku bis Sonnenaufgang?» nach einem Neustart (am Netz nie, am Akku erst nach der Einschwingzeit, einmal pro Abend auch über Neustarts, kri…
- `werkzeuge/sim_push_ruhe_test.py` (Gruppe kern-4) – Simulator verbinden / trennen ist kein Stromausfall (4.17.1, Teil 639zzzzq): echter BatteryMonitor.tick + ups_events + Push-Weg - keine Pus…
- `werkzeuge/push_live_test.py` (Gruppe kern-4) – Push-Knopf «📷 Live öffnen» (Teil 639zzzzb – ntfy erster Knopf «view» auf den Live-Reiter, höchstens 3 Knöpfe, Telegram / Pushover / Web-Pus…
- `werkzeuge/push_pause_test.py` (Gruppe kern-4) – Mitteilungen pausieren (Teil 639zzzzp – Halten / Ausnahmen Sabotage, SOS, Akku, Ende-Nachricht mit Zahl, Knopf «🔕 1 h pausieren» statt Sire…
- `werkzeuge/ntfy_themen_test.py` (Gruppe kern-4) – ntfy-Themen (Teil 635d): erfundener ntfy-Server, Fantasie-Thema; jede Push-Art über die echten Wege (Person, Vor-Alarm, Wärme, Lärm, Sabota…
- `werkzeuge/wasdas_zoom_test.py` (Gruppe live-2) – «Was war das?» mit vergrösserten Rahmen (Teil 066 – höchstens 3 Ausschnitte, die grössten; rechts vom Bild wenn Platz, sonst darunter; aus…

## Thema medien

Aufnahmen, Zeitraffer, Radio, Ton, Stimme

Teile (23):

- `067_speicherkarte.py` – Speicherkarte schonen: Schreibmenge pro Tag, Dateisystem-Fehler, Schreibschutz (Overlay). · Einstieg: sdcard_tick(), sdcard_health_item(), sdcard_rate()
- `220_zeitraffer.py` – Zeitraffer. · Einstieg: tl_dir(), Timelapse, servo_hold()
- `240_audio.py` – Mikrofon, Geräusch-Alarm. · Einstieg: sounds_dir(), own_sounds(), audio_scan()
- `255_wecker.py` – Wecker mit Schlafplatz und Gesten (2.98.7). · Einstieg: wake_hold(), wake_clap_listens(), wake_text()
- `316_panorama_bericht.py` – Panorama-Bericht «Fehlende Gegenstände» (aus dem Referenz-Scan). · Einstieg: pano_canvas(), pano_build(), pano_list()
- `425_zeitleiste.py` – Zeitleiste der Nacht – alles einer Nacht auf einer Zeitachse (Aufnahmen, Nachrichten, Tiere, Alarme, Akku, Temperatur, Wetter). · Einstieg: timeline_build(), timeline_text(), timeline_window()
- `426_wochenbericht.py` – Wochenbericht der Erkennung – einmal pro Woche ein Push mit dem Trend und einem Tipp. · Einstieg: weekrep_build(), weekrep_send(), weekrep_loop() (Thread), weekrep_tip()
- `430_pdf_bericht.py` – PDF-Bericht. · Einstieg: list_recordings(), rec_path(), rec_meta(), rec_report_pdf() (MiniPDF), rec_set_false() / fa_suggestions(), rec_zip(), r…
- `523_web_zeitleiste.py` – Web-Seite «Zeitleiste» (Reiter Verlauf) – eine Nacht auf einer Zeitachse, dazu der Wochenbericht. · Einstieg: timeline_routes() (/timeline, /api/timeline, /api/weekreport; Aufruf in 550), TL_PAGE, tl_page_html()
- `540_web_anleitung_aufnahmen.py` – Web: Anleitung, Aufnahmen. · Einstieg: HELP_PAGE, REC_PAGE, web_schema(), web_specs(), set_cfg()
- `554_sim_lautsprecher.py` – Lautsprecher im Simulator – Sirene, Wecker-Melodie und Stimme gehen auch im Test-Postfach-Betrieb an den 3D-Simulator (der echte Lautsprecher bleibt… · Einstieg: sim_speaker(), sim_speaker_only(), sim_sound_play(), own_sound_ignored(), sim_state()
- `576_fenster_zeitleiste.py` – Fenster: Zeitleiste der Nacht als einfache Liste, dazu der Wochenbericht. · Einstieg: tk_timeline_win()
- `608_uebersetzungen_verlauf.py` – Übersetzungen für Zeitleiste der Nacht, Wochenbericht und Gesichter verpixeln (2.98.14). · Einstieg: _HX_VERLAUF (über hx_register (560): Deutsch + TRX fr / it / rm), _help_verlauf() (Abschnitt in HELP_PAGE und HELP_X)
- `639zzb_piper_stimme.py` – Piper-Stimme – natürliche Offline-Stimme (neuronales TTS) für Ansagen, Test und «Gesundheit!»: Stimme pro Sprache, Tempo, Lautstärke, «Stimme testen»… · Einstieg: piper_synth(), tts_make(), tts_engine(), sound_play(), piper_ready(), PIPER_VOICES, _um_639zzb() (in CFG_MIGRATIONS), _…
- `639zzzi_mehrton.py` – «Mehrton» (MFSK) als dritter Weg neben Morse und «Eigenes Protokoll (2 Töne)» – nur über den Ton: Vorlagen 4 / 8 / 16 Töne und ein Baukasten, Rahmen…
- `639zzzv_zeitraffer_taeglich.py` – Zeitraffer – jeden Tag automatisch ein Video (kurz nach Mitternacht aus den Fotos von gestern, verpasste Tage nachholen).
- `639zzzzd_radio.py` – «📻 Radio» – Internet-Radio auf dem Lautsprecher (Sender aus dem offenen Verzeichnis radio-browser.info oder eine eigene Adresse), Einschlaf-Timer, Ra… · Einstieg: Routen `/api/radio (POST)`, `/radio/stream/<sid>`, `/radio`
- `639zzzzs_aufnahme_8gb.py` – Aufnahmeordner ab Werk 8 GB (vorher 2 GB), höchstens die Hälfte des Laufwerks; einmal beim Update 2 GB -> 8 GB (Laufwerk ab 16 GB) mit Hinweis.
- `639zzzzv_vorlesen.py` – «📖 Vorlesen» und «👁 Datei-Ansicht» im Digitalen Rucksack – Geschichten (.txt, .md, .epub, .docx, .pdf) mit der Piper-Stimme vorlesen, im Browser oder… · Einstieg: Routen `/vorlesen`, `/api/vorlesen (POST)`, `/api/vorlesen/audio` … (+2)
- `639zzzzv_vorlesen_almanach.py` – 🔊 im Überlebens-Almanach liest mit der Piper-Stimme («meine KI-Stimme») wie das Vorlesen im Digitalen Rucksack – derselbe Spieler, Laden-Anzeige, Sto… · Einstieg: Routen `/almanach/vorlesen`, `/almanach/vorlesen/ton`
- `639zzzzzzw_wandern_aufnahme.py` – Modus «🥾 Wandern / Tour» – Tour starten / beenden, Kamerawahl, Zeitraffer und Ereignis-Clips je Kamera, GoPro-Aufnahme auf deren Karte (Hero 8 über B… · Einstieg: Routen `/wandern`, `/api/wandern (POST)`, `/wandern/datei/<tid>/<path:p>`
- `639zzzzzzzp_pdf_einrichten.py` – «PDF lesen einrichten» – pdftotext (Paket poppler-utils) für Claude (Rucksack-Ordner «🤖 Claude») und das Vorlesen: Zeile in der Selbstdiagnose, Knopf… · Einstieg: Routen `/api/pdf_tools (POST)`
- `639zzzzzzzzv_videos_holen.py` – «🎬 Videos von GitHub» – fertige Videos des Workflows «Video erstellen» (video.yml) aus dem Repository Videos holen und in den Rucksack «Für alle › 🎬… · Einstieg: Routen `/api/videos (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema medien):

- `werkzeuge/mikrofon_info_test.py` (Gruppe kern-2) – Kein Mikrofon eingesteckt = grauer Hinweis, rot nur wenn eine Funktion es braucht (Teil 639zzzh, Ersatz-arecord)
- `werkzeuge/claude_zeigen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Bilder / Videos zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen): Ersatz-Cloud, nie das echte Interne…
- `werkzeuge/claude_roboter_test.py` (Gruppe kern-3) – «Claude als Gesicht» mit Bildern und Fragebogen per Stimme (Teil 639zzzzk_claude_zzzzzz_roboter): Ersatz-Cloud, nie das echte Internet; Erk…
- `werkzeuge/claude_stimme_test.py` (Gruppe kern-3) – Roboter-/Chat-Stimme flüssiger (Teile 639zzb + 639zzzzk_claude_sprache, Auftrag 08.12.2026): Ersatz-Piper / -Lautsprecher, keine Cloud; Sat…
- `werkzeuge/claude_gesicht_c_test.py` (Gruppe kern-3) – Roboter-Gespräch «Anordnung C» (Teil 639zzzzk_claude_zzzzzz_roboter, Gesicht v3, Besitzer 08.12.2026): Ersatz-Cloud mit show_media (Galerie…
- `werkzeuge/aufnahme_codec_test.py` (Gruppe kern-4) – Aufnahme mit Ersatz-Encoder (4.14.1, Teil 420): Hardware-Encoder / libx264 / ffmpeg fehlen -> trotzdem eine Aufnahme, genau eine Zeile im P…
- `werkzeuge/zeitraffer_taeglich_test.py` (Gruppe kern-4) – Zeitraffer: jeden Tag automatisch ein Video (falsche Uhr, falsche Fotos, echtes ffmpeg: gestern einmal, vorhandenes bleibt, wartet bei Alar…
- `werkzeuge/verlauf_zeitraffer_test.py` (Gruppe kern-4) – Verlauf: «Zeitraffer» = die Videos, darunter «Videos / Fotos» (4.17.1: ~1640 Fotos verdeckten die Videos); kind=timelapse (alt) = Videos, t…
- `werkzeuge/radio_test.py` (Gruppe kern-4) – «📻 Radio» (Teil 639zzzzd – falsches Verzeichnis radio-browser.info und lokale Testströme mit ICY, nie das echte Internet: suchen / hinzufüg…
- `werkzeuge/aufnahme_8gb_test.py` (Gruppe kern-4) – Aufnahmeordner 8 GB (4.18.1, Teil 639zzzzs): ab Werk 8.0, höchstens die Hälfte des Laufwerks (kleines Laufwerk), einmal 2.0 -> 8.0 ab 16 GB…
- `werkzeuge/wandern_highlights_test.py` (Gruppe kern-5) – 🎬 Tour-Video (Teil 639zzzzzzx_wandern_highlights, W2): nachgestellte Tour im Format von W1 (Spur mit Gipfel + Pause, Hand-Marke, Testvideos…
- `werkzeuge/almanach_vorlesen_test.py` (Gruppe daten-3) – 🔊 im Almanach mit der Piper-Stimme (Teil 639zzzzv_vorlesen_almanach – Adressen auch für Gäste, Rückfall ohne Piper / bei Fehler ohne alte S…
- `werkzeuge/piper_test.py` (Gruppe daten-3) – Piper-Stimme (Tabelle, Ersatz alte Stimme, Laden mit Prüfsumme, Browser «Ton im Browser», Simulator /speech)
- `werkzeuge/vorlesen_test.py` (Gruppe daten-3) – «📖 Vorlesen» und «👁 Datei-Ansicht» im Digitalen Rucksack (Teil 639zzzzv – Text aus txt / md / epub / docx / pdf, Zip-Bombe und <!ENTITY abg…

## Thema wandern

Wandern / Tour, GoPro, Zusatzkameras

Teile (6):

- `440_zusatzkameras.py` – zusätzliche Kameras. · Einstieg: ExtraCam, CAMS, cams_apply(), cams_status(), cams_add() / cams_remove(), cams_dedupe(), WATCH_REF
- `639zzzzzze_gopro_kern.py` – GoPro als Zusatzkamera – Grundgerüst (GOPRO, gopro_register_weg, gopro_quelle) und HERO8 über GoPro Labs (QR-Codes + RTMP-Live-Strom, Empfänger media… · Einstieg: Routen `/gopro`, `/api/gopro (POST)`, `/api/gopro/qr (POST)`
- `639zzzzzzf_gopro_ble.py` – GoPro Hero 9 und neuer über Bluetooth (Open GoPro) – Suche, Koppeln, ein / aus, wach halten, Akku, Livestream (RTMP an MoveEye), Kamera-WLAN, Heim-WL… · Einstieg: Routen `/api/gopro/ble (POST)`
- `639zzzzzzg_gopro_hero8.py` – GoPro Hero 8 über Bluetooth (inoffiziell) – wecken, GoPro-WLAN ein, Modus, Aufnahme über die älteren GoPro-BLE-Befehle; Vorschaubild über das GoPro-W… · Einstieg: Routen `/api/gopro/hero8 (POST)`
- `639zzzzzzw_wandern_aufnahme.py` – Modus «🥾 Wandern / Tour» – Tour starten / beenden, Kamerawahl, Zeitraffer und Ereignis-Clips je Kamera, GoPro-Aufnahme auf deren Karte (Hero 8 über B… · Einstieg: Routen `/wandern`, `/api/wandern (POST)`, `/wandern/datei/<tid>/<path:p>`
- `639zzzzzzx_wandern_highlights.py` – «🥾 Wandern / Tour» – Highlights und Tour-Video (W2): Erkennung (Aussicht / Weitblick, Himmel, Sonnenauf- und -untergang, Gipfel und Pause aus Spur un… · Einstieg: Routen `/wandern/video`, `/api/wandern/video (POST)`, `/wandern/media/<tid>/<path:fp>`

Tests (`werkzeuge/ci_tests.txt`, Thema wandern):

- `werkzeuge/gopro_test.py` (Gruppe kern-5) – 📹 GoPro als Zusatzkamera (Teil 639zzzzzze): nachgestellter RTMP-Strom (ffmpeg testsrc2) → Empfänger mediamtx (feste Fassung, Prüfsumme) und…
- `werkzeuge/gopro_hero8_test.py` (Gruppe kern-5) – GoPro Hero 8 über Bluetooth, inoffiziell (Teil 639zzzzzzg): Fake-BLE (wecken, WLAN ein, Name + Passwort), erfundenes nmcli / ip (Verbindung…
- `werkzeuge/wandern_aufnahme_test.py` (Gruppe kern-5) – 🥾 Modus «Wandern / Tour» (Teil 639zzzzzzw): nachgestellte Kopf-, Weitwinkel-, Wärmebild- und GoPro-Kamera (Haken ExtraCam), nachgestellte H…
- `werkzeuge/wandern_highlights_test.py` (Gruppe kern-5) – 🎬 Tour-Video (Teil 639zzzzzzx_wandern_highlights, W2): nachgestellte Tour im Format von W1 (Spur mit Gipfel + Pause, Hand-Marke, Testvideos…
- `werkzeuge/gopro_ble_test.py` (Gruppe kern-5) – GoPro über Bluetooth, Hero 9+ (639zzzzzzf, Open GoPro): nachgestellte Kamera als Ersatz für bleak – Suche (0xFEA6), Koppeln ohne / mit Kopp…

## Thema rechte

Benutzer, Rechte, PIN, Schutz, QR-Karten

Teile (14):

- `041_benutzer_zugang.py` – Benutzer mit Rechten – Zeitfenster und Ablaufdatum, Handy verknüpfen (QR-Einmal-Link), Push pro Benutzer, Geräte pro Benutzer. · Einstieg: user_req_perms(), users_push_dispatch(), push_cat(), Route /l/<tok>
- `547_web_benutzer.py` – Web-Karte «Benutzer» (Einstellungen → Sicherheit): Rollen Kind / Freund / Familie / Nur ansehen / Eigene Rechte, Zeitfenster, Ablaufdatum, Push pro B… · Einstieg: USERS_JS (in WEB_PAGE eingesetzt)
- `573_app_schluessel.py` – «App-Schlüssel» für andere Programme und «Sicherheit an einem Ort» (Passwort, Benutzer, App-Schlüssel, Sicherheits-Check unter Einstellungen → Sicher… · Einstieg: appkey_routes() (/api/appkeys, /api/seccheck), appkey_from_request(), appkey_guard(), appkey_denied(), APPKEY_DENY_PATH…
- `574_anmelden_verschluesselt.py` – «Anmelden nur verschlüsselt» – das Web-Passwort geht nie unverschlüsselt durchs Netz (Web und Fenster). · Einstieg: seclogin_mode(), seclogin_plain(), seclogin_block(), seclogin_url(), seclogin_info()
- `587_qr_codes.py` – QR-Codes überall, wo ein Link fürs Handy steht (Web und Fenster), «QR-Galerie» und Druckseite. · Einstieg: qr_routes() (/qr, /qr/print, /api/qr), qr_items(), qr_js(), qr_tk_dialog(), _pf_qr (PAGE_FILTERS)
- `611_uebersetzungen_users.py` – Übersetzungen und Anleitung «Benutzer und Handys» (Rollen, Zeitfenster, Handy verknüpfen, Push pro Benutzer; Teile 040, 041, 547, 573). · Einstieg: _HX_USERS (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*USRDE*/ = deutsche Texte), _help_users() (H…
- `613_uebersetzungen_sicher.py` – Übersetzungen zu Teil 578 («Sicher»: Aus nur mit PIN, Push nach Stromausfall, Fehlerseiten, Rotlicht-Ansicht, Bildschirmleser, Aufnahmen nach Tagen l… · Einstieg: _HX_SICHER (über hx_register (560): Deutsch + TRX fr / it / rm), _help_sicher() (HELP_PAGE / HELP_X)
- `621_uebersetzungen_sicher3.py` – Übersetzungen zu Teil 573 (App-Schlüssel, Sicherheit an einem Ort) und zur Rotlicht-Ansicht (578), Anleitung «Sicherheit und App-Schlüssel». · Einstieg: _HX_sicher3 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*AKDE*/ = deutsche Texte), _help_sicher3()…
- `625_uebersetzungen_qr.py` – Übersetzungen der QR-Codes (Teil 585: Knopf neben Links, Galerie, Druckseite, Fenster). · Einstieg: _HX_QR (über hx_register (560): Deutsch + TRX fr / it / rm) – QR-Codes (585)
- `639s_dev_zugang.py` – schneller Zugang zum Entwickler-Bereich – langer Druck (etwa 0,8 s) aufs MoveEye-Logo. · Einstieg: _pf_devz() (in PAGE_FILTERS), devz_ok() (Entwickler-Bereich an UND Besitzer), DEVZ_JS, DEVZ_HOLD_MS, App._build_header…
- `639zzk_pin_ueberall.py` – «PIN überall im Browser» – die PIN-Frage auf jeder Seite für alles, was den Schutz ausschaltet, und der Selbsttest der Korrekturen «Rechte / Schutz»… · Einstieg: _pf_pin() (in PAGE_FILTERS: PIN-Frage auf jeder Seite), PIN_ASK_JS, rechte_schutz_selftest()
- `639zzp_qr_karten.py` – «▦ QR-Befehls-Karten» (experimentell, ab Werk aus) – eine gedruckte Karte (oder ein Handy-Bildschirm) mit einem QR-Code vor die Kamera halten, MoveEy… · Einstieg: qrk_start() / qrk_loop() / qrk_tick() (Kamera lesen), qrk_parse(), qrk_exec(), qrk_create(), QRK_PAGE (/karten), _639zz…
- `639zzzzm_markier_karte.py` – «📍 Markier-Karte» (experimentell, ab Werk aus) – eine gedruckte Karte mit einem grossen ArUco-Marker vor die Kopf-Kamera halten: MoveEye piepst, folg… · Einstieg: Routen `/api/mk (POST)`, `/karten/markier`
- `639zzzzzzzt_dateimanager.py` – Dateimanager im Digitalen Rucksack – Auswählen (Antippen, am PC Shift / Strg) mit Leiste unten (Verschieben, Kopieren, Umbenennen, Löschen, «Für alle… · Einstieg: Routen `/tausch/zip/<tok>`

Tests (`werkzeuge/ci_tests.txt`, Thema rechte):

- `werkzeuge/claude_steuern_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Kamera, Aufnahmen, Erinnerungen, Radio, MoveEye steuern (Teil 639zzzzk_claude_zzz_steuern): Ersatz-Cloud, nie das ech…
- `werkzeuge/claude_rucksack_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Zugriff auf den ganzen Rucksack (Teil 639zzzzk_claude_zzzzzzz_rucksack): Ersatz-Cloud, nie das echte Internet: auflis…
- `werkzeuge/ruhemodus_test.py` (Gruppe kern-3) – «😴 Ruhemodus» (Teil 639zzzzzzzzzzr + 390 rest_tick): /api/rest 30 Min. / bis ich es beende / aus / ungültig, nur Administrator (Familie, oh…
- `werkzeuge/controller_pi_test.py` (Gruppe kern-3) – «🎮 Game-Controller direkt am Pi» (Teil 639zzzzzzzzx): nachgestelltes evdev-Gerät (pty + struct input_event, /sys-Ordner mit Akku), echter L…
- `werkzeuge/claude_zeigen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Bilder / Videos zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen): Ersatz-Cloud, nie das echte Interne…
- `werkzeuge/ntfy_themen_test.py` (Gruppe kern-4) – ntfy-Themen (Teil 635d): erfundener ntfy-Server, Fantasie-Thema; jede Push-Art über die echten Wege (Person, Vor-Alarm, Wärme, Lärm, Sabota…
- `werkzeuge/rechte_schutz_test.py` (Gruppe rechte) – Rechte und Schutz (Kind / Familie / ohne Rechte, PIN für alles im Browser, Stufe → Sirene, Zeitplan nach hartem Neustart)
- `werkzeuge/rollen_gleich_test.py` (Gruppe rechte) – Rollenrechte über ROLE_HOOKS (Phase 2, P8e, Teil 040; Sicherheit): role_allows nur in 040, keine neue Hülle (auch nicht in …_PY), Verbote o…
- `werkzeuge/sicherheit_karte_test.py` (Gruppe rechte) – Karte «Sicherheit» wieder da (Administrator sieht sie, andere Benutzer nicht)
- `werkzeuge/qr_karten_test.py` (Gruppe rechte) – QR-Befehls-Karten (Teil 639zzp - Prüfnummer, fremd / verändert / gesperrt, Sperrzeit, aus = kein Lesen, Rechte, Werkstatt im Browser)
- `werkzeuge/markier_karte_test.py` (Gruppe rechte) – Markier-Karte (Teil 639zzzzm - Selbsttest, ohne cv2.aruco sauber aus (CI-OpenCV), mit ArUco: Demo-Kamera mit Marker, Folgen, Punkt 1 nach U…
- `werkzeuge/dateimanager_test.py` (Gruppe rechte) – Dateimanager im Digitalen Rucksack (Teil 639zzzzzzzt: Auswählen + Leiste, Verschieben / Kopieren / Umbenennen / Ordner mit Inhalt, Für alle…

## Thema funk

Morse, Funk, Botschaft im Bild

Teile (3):

- `639zzz_morse.py` – «Morse-Modus» – einen Text als Morsezeichen senden (Licht, Relais, IR, Status-LED, Lautsprecher) und ein blinkendes Licht im Kamerabild lesen. · Einstieg: Routen `/api/morse (POST)`, `/morse`
- `639zzzf_funk.py` – «Eigenes Protokoll (2 Töne)» des Besitzers im Morse-Modus (senden über den Lautsprecher, lesen über das Mikrofon, Schlüssel nur für den Administrator… · Einstieg: Routen `/morse/funk`, `/morse/funk.html`, `/morse/audio.wav` … (+1)
- `639zzzzc_bild_stego.py` – «🔏 Botschaft im Bild» im «Digitalen Rucksack» – Steganographie: einen geheimen Text in ein Foto legen (verschlüsselt, als LSB in den RGB-Kanälen, Pix…

Tests (`werkzeuge/ci_tests.txt`, Thema funk):

- `werkzeuge/schliessen_test.py` (Gruppe kern-2) – Jede Seite hat einen Weg zurück (Besitzer 15.11.2026, App vom Home-Bildschirm nachgemacht: navigator.standalone / display-mode standalone,…
- `werkzeuge/morse_test.py` (Gruppe rechte-2) – Morse-Modus (Teil 639zzz - Zeichen, Zeitplan, Tempo-Grenzen pro Ausgang, Empfänger mit synthetischer Kamera, Rundlauf aller Zeichen, feindl…
- `werkzeuge/morse_fenster_test.py` (Gruppe rechte-2) – Morse-Modus im Pi-Fenster (Teil 639zzz Schritt 2, nachgebautes tkinter: Schalter Mikrofon, Testsignal per Infrarot, Text mit Ton, Gegenstel…
- `werkzeuge/funk_test.py` (Gruppe rechte-2) – Eigenes Protokoll (2 Töne) + Handy-Funkgerät (Teil 639zzzf - sein Decoder / transmit unverändert (Prüfsummen), funk/ aktuell, Schlüsselstro…
- `werkzeuge/stego_test.py` (Gruppe rechte-2) – «🔏 Botschaft im Bild» (Teil 639zzzzc + funk/stego.js): Python ↔ node bitgleich (fester Vektor, AES-256-GCM und HMAC-Ersatz), mehrere Grösse…

## Thema karte

Offline-Karten, Touren, Orte, Bergtal, Wildcamp

Teile (10):

- `531a_web_push_karten.py` – Web-Seite «Push-Nachrichten» als Karten (Kopf · Wohin · Was · Wann · Erweitert) – baut die Felder des Abschnitts Benachrichtigungen um (530 ruft push… · Einstieg: PUSH_CARDS_JS (pushPanel, in WEB_PAGE eingesetzt)
- `639zzp_qr_karten.py` – «▦ QR-Befehls-Karten» (experimentell, ab Werk aus) – eine gedruckte Karte (oder ein Handy-Bildschirm) mit einem QR-Code vor die Kamera halten, MoveEy… · Einstieg: qrk_start() / qrk_loop() / qrk_tick() (Kamera lesen), qrk_parse(), qrk_exec(), qrk_create(), QRK_PAGE (/karten), _639zz…
- `639zzq_offline_karten.py` – Offline-Karte Schweiz – Vektorkarte (PMTiles) + Ortssuche einmal laden (Admin, Release-Asset, Grösse + sha256, freier Platz), Kacheln lokal aus der D… · Einstieg: kq_page() (/karte), kq_state() (/api/karte), kq_search() (/api/karte/suche), KqPMTiles, kq_download(), _639zzq_routes()…
- `639zzx_karten_touren.py` – «🥾 Touren» auf der Offline-Karte (/karte) – Kachel «🗺 Karte» unter «Mehr», Routen zeichnen (Punkte antippen, verschieben, löschen, rückgängig), Dista… · Einstieg: Routen `/api/touren (POST)`, `/api/touren/profil (POST)`, `/api/touren/import (POST)` … (+2)
- `639zzzzm_markier_karte.py` – «📍 Markier-Karte» (experimentell, ab Werk aus) – eine gedruckte Karte mit einem grossen ArUco-Marker vor die Kopf-Kamera halten: MoveEye piepst, folg… · Einstieg: Routen `/api/mk (POST)`, `/karten/markier`
- `639zzzzo_eigene_orte.py` – «📌 Eigene Orte» auf der Offline-Karte (/karte) – Orte mit Symbolen setzen, ziehen, bearbeiten, löschen (nur Admin / files_admin), gespeichert als Dat… · Einstieg: Routen `/api/karte/orte (POST)`, `/api/karte/orte/hoehe`, `/karte/orte/foto/<fid>.jpg` … (+1)
- `639zzzzzt_bergtal_karte.py` – «⛰ Bergtal» auf der Offline-Karte (/karte, Schalter «Schweiz / Bergtal») – die Karte des Tals im Simulator wie die Landeskarte (Relief, Höhenlinien,… · Einstieg: Routen `/karte/berg/<key>/<path:fp>`, `/api/karte/berg (POST)`, `/api/karte/berg/hoehe` … (+1)
- `639zzzzzw_wildcamp.py` – «🏕 Wildcamp» auf der Offline-Karte (/karte, Schweiz und Bergtal) – Schutzgebiete aus den offenen Geodaten des Bundes (Wildruhezonen mit Schutzzeit un… · Einstieg: Routen `/karte/wildcamp/<key>/<path:fp>`, `/api/karte/wildcamp (POST)`, `/api/karte/wildcamp/punkt` … (+2)
- `639zzzzzwt_osm_pakete.py` – Offline-Pakete aus OpenStreetMap auf der Karte (/karte, Schweiz + Liechtenstein) – «💧 Trinkwasser» (Trinkwasser / kein Trinkwasser / unklar) und «🏕 D… · Einstieg: Routen `/karte/osm/<pk>/<key>/<path:fp>`, `/api/karte/osm (POST)`, `/api/karte/osm/<pk>/naechstes`
- `639zzzzzz_karte_ch_3d.py` – «2D / 3D» auf der Schweizer Karte (/karte, «🗺 Schweiz») – Gelände in 3D wie auf der Bergtal-Karte (neigen, drehen, Relief); Höhen-Kacheln (terrarium)… · Einstieg: Routen `/karte/dem/<key>/<int:z>/<int:x>/<int:y>.png`

Tests (`werkzeuge/ci_tests.txt`, Thema karte):

- `werkzeuge/claude_lesen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Werkzeuge «nur lesen» (Teil 639zzzzk_claude_zzzz_lesen): Ersatz-Cloud, nie das echte Internet: Protokoll (Alarme, Wör…
- `werkzeuge/karten_test.py` (Gruppe daten) – Offline-Karte Schweiz (Teil 639zzq - Laden gut / falsch, Platz, Byte-Bereiche, Suche, Seiten im Browser ohne Anfrage nach aussen, Quellenan…
- `werkzeuge/touren_test.py` (Gruppe daten) – «🥾 Touren» auf der Offline-Karte (Teil 639zzx - KML / GPX lesen, böse und grosse Dateien unter Zeitgrenze, Zahlen, Wanderzeit, Rechte, Gäst…
- `werkzeuge/orte_test.py` (Gruppe daten) – «📌 Eigene Orte» auf der Offline-Karte (Teil 639zzzzo - Orte im Digitalen Rucksack «🗺️ Karte/Meine Orte.geojson», Rechte Admin / files_admin…
- `werkzeuge/bergkarte_test.py` (Gruppe daten) – «⛰ Bergtal-Karte» auf /karte (Teil 639zzzzzt, werkzeuge/bergkarte/paket.py - Paket = Eingabe (Orte, Höhen der Kacheln an Stichproben, gleic…
- `werkzeuge/wildcamp_test.py` (Gruppe daten) – «🏕 Wildcamp» auf /karte (Teil 639zzzzzw, werkzeuge/wildcamp/paket.py - Paket aus erfundenen LV95-Rohdaten: --pruefen, gleiche Bytes, bekann…
- `werkzeuge/trinkwasser_test.py` (Gruppe daten-2) – «💧 Trinkwasser» und «🏕 Draussen» auf /karte (Teil 639zzzzzwt, werkzeuge/osm_pakete/paket.py - Bau aus einem kleinen erfundenen OSM-Auszug:…
- `werkzeuge/karte_vollbild_test.py` (Gruppe daten-2) – «⛶ Vollbild» der Karten auf /karte (Teil 639zzq, Haken in 639zzzzzt - Knopf unter Zoom / Kompass in Schweiz und Bergtal, Fullscreen API = K…
- `werkzeuge/karte_3d_test.py` (Gruppe daten-2) – «2D / 3D» der Schweizer Karte (Teil 639zzzzzz - terrarium hin und zurück auf 0.1 m, Kacheln /karte/dem aus einer kleinen Höhendatei = Höhen…

## Thema rucksack

Digitaler Rucksack, Almanach, Packlisten, Vorlesen

Teile (10):

- `630_almanach.py` – Extras: Überlebens-Almanach. · Einstieg: ALMANAC (Kapitel -> Artikel), ALM_PAGE (/almanach, Route in 550, auch für Gäste), almanac_tip() (Tipp des Abends), alm_…
- `639zzc_datentausch.py` – «📁 Datentausch» – Dateien teilen unter Mehr und /tausch: «📂 Für alle» (mit Ordnern) und «👤 Meine Dateien», Vorschaubilder, Hochladen in Stücken (fort… · Einstieg: tausch_list(), tausch_up_start() / tausch_up_chunk() / tausch_up_finish(), tausch_file(), tausch_can_see(), user_perms(…
- `639zzt_almanach_plus.py` – Überlebens-Almanach – Knoten-Zeichner, Standort für den Notruf, Wetter live, SOS-Lampe, «Heute Nacht». · Einstieg: Routen `/almanach/bilder`, `/almanach/plus`, `/almanach/live` … (+1)
- `639zzu_almanach_bilder.py` – Überlebens-Almanach – Zeichnungen (SVG), neue Artikel und Kapitel.
- `639zzw_packlisten.py` – «🎒 Packlisten» im Datentausch (/tausch/packlisten) – Listen mit Gewicht, Anzahl, Kategorie, Foto, «gepackt» und «fehlt noch / kaufen», Import aus Tex… · Einstieg: Routen `/tausch/packlisten`, `/api/tausch/pack (POST)`, `/api/tausch/pack/import (POST)` … (+5)
- `639zzy_digitaler_rucksack.py` – «Digitaler Rucksack» – neuer Name des Bereichs «Datentausch» (nur die Anzeige), Prüfung im Selbsttest.
- `639zzzn_rucksack_netz.py` – «Digitaler Rucksack» im Netzwerk – Freigabe «rucksack» über SMB (Samba) für Windows, Mac und iPhone: Schalter nur für den Admin (ab Werk aus), eigene… · Einstieg: Routen `/api/tausch/smb (POST)`
- `639zzzzk_claude_zzzzzzz_rucksack.py` – «Chatten mit Claude» – Zugriff auf den GANZEN Digitalen Rucksack: lesen (auflisten, Dateien lesen, suchen – auch private Dateien und die anderer Benu… · Einstieg: Routen `/api/claude/rucksack (POST)`
- `639zzzzr_rucksack_io.py` – «🎒 Rucksack bei Import/Export» – überall, wo MoveEye etwas importiert oder exportiert, kann man auch eine Datei aus dem Digitalen Rucksack wählen bzw… · Einstieg: Routen `/rk/io.js`, `/api/tausch/io (POST)`
- `639zzzzv_vorlesen_almanach.py` – 🔊 im Überlebens-Almanach liest mit der Piper-Stimme («meine KI-Stimme») wie das Vorlesen im Digitalen Rucksack – derselbe Spieler, Laden-Anzeige, Sto… · Einstieg: Routen `/almanach/vorlesen`, `/almanach/vorlesen/ton`

Tests (`werkzeuge/ci_tests.txt`, Thema rucksack):

- `werkzeuge/rucksack_test.py` (Gruppe kern) – «Digitaler Rucksack» statt «Datentausch» (5 Sprachen am Handy: neuer Name an jeder Stelle, kein alter Name sichtbar, Platz, alte Adressen g…
- `werkzeuge/claude_werkzeuge_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Rucksack-Ordner «🤖 Claude» und Code-Ausführung (Teil 639zzzzk_claude_werkzeuge): Ersatz-Cloud mit tool_use / server_t…
- `werkzeuge/claude_ordner_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Unterordner in «🤖 Claude» (639zzzzk_claude_werkzeuge, 639zzc): Claude legt an / listet / liest / schreibt darin, Code…
- `werkzeuge/claude_lesen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Werkzeuge «nur lesen» (Teil 639zzzzk_claude_zzzz_lesen): Ersatz-Cloud, nie das echte Internet: Protokoll (Alarme, Wör…
- `werkzeuge/claude_rucksack_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Zugriff auf den ganzen Rucksack (Teil 639zzzzk_claude_zzzzzzz_rucksack): Ersatz-Cloud, nie das echte Internet: auflis…
- `werkzeuge/claude_zeigen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Bilder / Videos zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen): Ersatz-Cloud, nie das echte Interne…
- `werkzeuge/videos_holen_test.py` (Gruppe kern-5) – «🎬 Videos von GitHub» (Teil 639zzzzzzzzv): nachgestellte GitHub-API (Läufe video.yml, Artefakte, ZIP über Weiterleitung ohne Schlüssel); ke…
- `werkzeuge/dateimanager_test.py` (Gruppe rechte) – Dateimanager im Digitalen Rucksack (Teil 639zzzzzzzt: Auswählen + Leiste, Verschieben / Kopieren / Umbenennen / Ordner mit Inhalt, Für alle…
- `werkzeuge/stego_test.py` (Gruppe rechte-2) – «🔏 Botschaft im Bild» (Teil 639zzzzc + funk/stego.js): Python ↔ node bitgleich (fester Vektor, AES-256-GCM und HMAC-Ersatz), mehrere Grösse…
- `werkzeuge/untermenues_wie_radio_test.py` (Gruppe rechte-2) – Alle Untermenüs wie Radio (Besitzer 09.12.2026, Teil 639zzzzx MWFX), Teil 1: «Ganze Seite» – das Inventar aus der App gesammelt (Reiter + U…
- `werkzeuge/orte_test.py` (Gruppe daten) – «📌 Eigene Orte» auf der Offline-Karte (Teil 639zzzzo - Orte im Digitalen Rucksack «🗺️ Karte/Meine Orte.geojson», Rechte Admin / files_admin…
- `werkzeuge/untermenues_wie_radio_test.py` (Gruppe daten-2) – Alle Untermenüs wie Radio, Teil 2: «Von unten» für jedes Untermenü (Stil-Klasse, Symbol + Titel, rundes ×, Ebenen), Stichproben «Mitte» (Ha…
- `werkzeuge/tausch_test.py` (Gruppe daten-3) – Datentausch (Dateien, Texte mit Versionen, Chats, Rechte, Gäste, Grenzen, Hochladen in Stücken, Browser)
- `werkzeuge/almanach_test.py` (Gruppe daten-3) – Überlebens-Almanach (Knoten: Bild = Kreuzungsfolge, halbe Schläge sperren, Bildtexte; Koordinaten, Sonne / Mond; SOS-Lampe: Gäste, Grenzen,…
- `werkzeuge/almanach_vorlesen_test.py` (Gruppe daten-3) – 🔊 im Almanach mit der Piper-Stimme (Teil 639zzzzv_vorlesen_almanach – Adressen auch für Gäste, Rückfall ohne Piper / bei Fehler ohne alte S…
- `werkzeuge/bioclip_test.py` (Gruppe daten-3) – «🌿 Bestimmen» im Datentausch (Ersatz-Modell, Rechte, Gäste, Laden mit Prüfsumme, Zwischenspeicher, besetzt, Browser)
- `werkzeuge/packlisten_test.py` (Gruppe daten-3) – «🎒 Packlisten» im Datentausch (Import Text / CSV / xlsx mit Vorschau, ZIP-Bomben abgewiesen, Summen, Ziel, Foto, zwei Handys, Rechte, Gäste…
- `werkzeuge/rucksack_smb_test.py` (Gruppe daten-3) – Digitaler Rucksack im Netzwerk (SMB): ab Werk aus, nur Admin, Passwort nie in Protokoll / Einstellungen / Export, Samba-Datei (kein Gast, S…
- `werkzeuge/rucksack_io_test.py` (Gruppe daten-3) – Rucksack bei Import/Export (Teil 639zzzzr – feste Export-Liste, Privates nur in «Meine Dateien», Rechte je Rolle, App-Schlüssel nie, Bedien…
- `werkzeuge/vorlesen_test.py` (Gruppe daten-3) – «📖 Vorlesen» und «👁 Datei-Ansicht» im Digitalen Rucksack (Teil 639zzzzv – Text aus txt / md / epub / docx / pdf, Zip-Bombe und <!ENTITY abg…

## Thema homepage

Homepage, Produkt- / Startbilder, Demo beim Host

Teile (8):

- `620_daten_produktseite.py` – Daten: Produktseite für Gäste (/info/). · Einstieg: info_html() (Produktseite /info/, Route in 550), INFO_HTML_GZ (gzip + base64), INFO_INJECT, INFO_MSGS
- `639zu_hp_rechnet.py` – «HP rechnet» – vom Handy aus zuschauen, was der Simulator-PC (HP) gerade rechnet (Dauerrechnen 3.55.0). · Einstieg: hpr_page() (/hp), hpr_status() (/api/hp), hpr_bild() (/api/hp/bild.png), hpr_zuschauer(), _639zu_routes() (in ROUTE_HOO…
- `639zzzh_homepage.py` – «🌐 Homepage» (Mehr → Homepage, nur der Admin): die öffentlichen Seiten des Besitzers auf seinen Webspace hochladen – Startseite, Handy-Funkgerät (Fun… · Einstieg: Routen `/api/homepage (POST)`, `/homepage`
- `639zzzze_produktbilder.py` – «🖼 Produktseite: Bilder» (Mehr → Homepage, neben dem Upload-Schlüssel; nur Administrator) – die Bilder der Gäste-Seite /info/ (Live-Bild im Handy, «S… · Einstieg: Routen `/produktbilder`, `/api/produktbilder (POST)`, `/api/produktbilder/bild/<slot>` … (+1)
- `639zzzzf_startbilder.py` – «🏞 Startseite: Bilder» (Karte «Homepage», nur Administrator) – eigene Fotos für die öffentliche Startseite (index.html auf dem Webspace): Variante A… · Einstieg: Routen `/startbilder`, `/startbilder/vorschau`, `/api/startbilder (POST)` … (+1)
- `639zzzzw_host_demo.py` – «Demo beim Host» (--host-modus): die Demo auf dem Webspace des Besitzers (moveeye.kevlaschef.com/demo/) – Sperren (kein Netz nach aussen, keine Progr… · Einstieg: Routen `/simtun`
- `639zzzzw_hp_selbst.py` – «🔄 Homepage (Host)» – die MoveEye beim Host hält die Homepage selbst aktuell (stündlich versions.json, nur signierte Pakete direkt in den Homepage-Or… · Einstieg: Routen `/api/hp_selbst (POST)`, `/hp-selbst`
- `639zzzzw_labor_feedback.py` – Feedback aus dem Roboter-Labor im Browser (Roboter/ auf der Homepage) über die MoveEye beim Host (POST /demo/api/labor/feedback -> feedback_send, Tei…

Tests (`werkzeuge/ci_tests.txt`, Thema homepage):

- `werkzeuge/produktbilder_test.py` (Gruppe kern-4) – «🖼 Produktseite: Bilder» (Teil 639zzzze): eigene Fotos statt Beispiele auf /info/ – hochladen (JPEG mit EXIF / GPS → 16:9 WebP ohne Metadat…
- `werkzeuge/startbilder_test.py` (Gruppe kern-4) – «🏞 Startseite: Bilder» (Teil 639zzzzf): eigene Fotos für die Startseite der Homepage gegen einen falschen Webspace – hochladen (JPEG mit EX…
- `werkzeuge/homepage_test.py` (Gruppe daten-3) – «🌐 Homepage» gegen einen falschen Webspace auf localhost (nur Admin, Schlüssel nie in Protokoll / Zustand / Export, nur Geändertes, falsche…
- `werkzeuge/hp_selbst_test.py` (Gruppe daten-3) – «🔄 Homepage (Host)» gegen lokale Server: MoveEye beim Host schreibt signierte Pakete selbst in den Homepage-Ordner (MoveEye + Zusatz-ZIP, S…
- `werkzeuge/hp_ordner_test.py` (Gruppe daten-3) – «🔄 Homepage (Host)» findet den Homepage-Ordner selbst (lokale Ordnerbäume): ein Treffer = automatisch, keiner / zwei / fremde index.html =…
- `werkzeuge/hp_nur_text_test.py` (Gruppe daten-3) – «🌐 Homepage» nur «Text» (Besitzer 30.11.2026): Startseite ab Werk «Text», keine Symbole, Schalter «Ansicht» ausgeblendet (nur in der Admin-…
- `werkzeuge/host_demo_test.py` (Gruppe daten-3) – Demo beim Host im Lauf hinter einem Proxy, der /demo abschneidet: Seiten, nichts an der Vorsilbe vorbei, 403-Sperren, hört nur auf 127.0.0.…
- `werkzeuge/sim_web_speicher_test.py` (Gruppe daten-3) – Simulator im Browser: WebGL-Kontext verloren (WEBGL_lose_context) -> Meldung «Grafikspeicher voll – im Spar-Modus neu laden?» statt alert()…
- `werkzeuge/labor_feedback_test.py` (Gruppe daten-3) – Feedback aus dem Roboter-Labor im Lauf: MoveEye im Host-Modus hinter einem Proxy, der /demo abschneidet - POST /demo/api/labor/feedback (gl…
- `werkzeuge/web_moveeye_test.py` (Gruppe simlive) – Web-Simulator ↔ Demo-MoveEye beim Host: web_moveeye.gd + net.gd über EINE WebSocket-Leitung (MWTUN2) gegen ein nachgemachtes MoveEye: Anmel…

## Thema blinki

Blinki, Chatten mit Claude, Claude-Führer

Teile (36):

- `292_simulator_sprache.py` – die Sprache von MoveEye an den 3D-Simulator (Sprachen im Simulator, Phase 1, 30.10.2026). · Einstieg: sim_state() (Hülle: Sprache von MoveEye an den Simulator)
- `589_blinki.py` – «Blinki», die kleine Figur aus dem MoveEye-Logo (Auge, Füsse; ohne Sichtfächer, Stimmung kurz in einer Sprechblase) für die Einrichtung und die Rundg… · Einstieg: BLINKI_SVG, blinki_js(), g2_js (mit Blinki), blinki_tk_label(), blinki_tk_say()
- `594_uebersetzungen_kihilfe.py` – Übersetzungen für die «KI-Hilfe» am Auslöser (Teil 542: KI-Rahmen, KI zielt, KI-Autopilot). · Einstieg: _HX_KIHILFE (hx_register)
- `635_uebersetzungen_blinki.py` – Übersetzungen zu Blinki (Teil 589, die Figur der Einrichtung und der Rundgänge) und eine Zeile in der Anleitung. · Einstieg: _HX_BLINKI (über hx_register (560): Deutsch + TRX fr / it / rm), _help_blinki() (Zeile in HELP_PAGE / HELP_X)
- `639zzh_spiele_vorschau.py` – Vorschaubilder der Spiele-Kacheln vom Haupt-Server (gleicher Ursprung wie die Seite, auch über https). · Einstieg: game_thumb_file(), game_thumb_src(), _game_icon(), _639zzh_routes() (…/thumb/<game>; in ROUTE_HOOKS)
- `639zzzzk_blinki_kern.py` – «Blinki fragen» – Kern: Sprachmodell auf dem Gerät (llama.cpp «llama-server» als eigener Prozess), Modell laden mit fester Prüfsumme, Motor einrichte…
- `639zzzzk_blinki_namen.py` – Eigennamen in der Spracherkennung – Hinweis an whisper.cpp / Cloud (MoveEye, Blinki, Claude, Rucksack) und eine vorsichtige Korrektur danach («Movie»…
- `639zzzzk_blinki_seite.py` – «Blinki fragen» – die Web-Seite /blinki (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP; ohne ZIP zeigt /blinki «Zusatzdaten fehlen»).
- `639zzzzk_blinki_texte.py` – «Blinki fragen» – Texte (Deutsch, Französisch, Italienisch, Rätoromanisch), Abschnitt der Anleitung, Selbsttest.
- `639zzzzk_blinki_web.py` – «Blinki fragen» – Seite /blinki (Chat mit Blinki als Gesicht, Text Stück für Stück, Vorlesen mit Piper), API /api/ki/…, Zeile unter Mehr → Übersicht,… · Einstieg: Routen `/blinki`, `/api/ki/state`, `/api/ki/job/<jid>` … (+7)
- `639zzzzk_blinki_wissen.py` – «Blinki fragen» – Wissen: Suche in der Anleitung und in der Hilfe der Einstellungen (BM25, ohne zweites Modell), «Öffnen»-Ziele, Fehlersuche aus Prot…
- `639zzzzk_blinki_y_cloud.py` – «Blinki fragen» – Cloud-Schalter (Stufe 2): Formate «OpenAI-kompatibel» und «Anthropic Messages», Schlüssel nur vom Administrator, geheim wie das Tel…
- `639zzzzk_blinki_y_mehr.py` – «Blinki fragen» Stufe 2 – 🔥 Lagerfeuer-Geschichten (Kinder / Erwachsene, Orte vom eigenen Platz), 🦌 Naturführer (zu dem, was MoveEye gesehen hat), 🎤… · Einstieg: Routen `/api/ki/quiz (POST)`
- `639zzzzk_blinki_z_sprache.py` – «Blinki fragen» Stufe 3 – Sprechen: Handy 🎙 gedrückt halten (Aufnahme im Browser → /api/ki/stt), am Gerät nur nach einem Auslöser (2× klatschen, Knop… · Einstieg: Routen `/api/ki/stt (POST)`, `/api/ki/speech (POST)`
- `639zzzzk_blinki_zz_plaudern.py` – «Blinki fragen» – 💬 Plaudern: Blinki beantwortet beliebige Fragen (nicht nur zu MoveEye), getippt oder gesprochen, mit kurzem Verlauf nur im Speicher. · Einstieg: Routen `/api/ki/new (POST)`
- `639zzzzk_blinki_zzz_steuern.py` – «Blinki steuert MoveEye» – in einem Gespräch (Admin-QR-Karte «Gespräch» oder Knopf auf /blinki) darf Blinki Werkzeuge benutzen (Cloud mit Tool-Use);… · Einstieg: Routen `/api/ki/session (POST)`, `/api/ki/steuern (POST)`, `/blinki/steuern` … (+1)
- `639zzzzk_claude_chat.py` – «Chatten mit Claude» – ein normaler Chat mit dem Cloud-Dienst von Blinki (Adresse, Schlüssel, Format), getrennt von Blinki: ohne Werkzeuge, ohne Move… · Einstieg: Routen `/claude`, `/claude/voll`, `/claude/voll.webmanifest` … (+5)
- `639zzzzk_claude_chat_seite.py` – «Chatten mit Claude» – die Web-Seite /claude (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP). Handy zuerst (390 px), am PC links die Gesp…
- `639zzzzk_claude_sprache.py` – «Chatten mit Claude» per Sprache – am Gerät eine Sprach-Sitzung (Admin-QR-Karte «🤖 Gespräch mit Claude»: Mikrofon → Spracherkennung wie Blinki → Clau… · Einstieg: Routen `/api/claude/say (POST)`, `/api/claude/hush (POST)`, `/api/claude/voice (POST)`
- `639zzzzk_claude_werkzeuge.py` – «Chatten mit Claude» – Werkzeuge NUR für den Rucksack-Ordner «🤖 Claude» (auflisten, lesen, NEUE Dateien anlegen; überschreiben nur nach «So sei es»,… · Einstieg: Routen `/api/claude/tools (POST)`
- `639zzzzk_claude_x_vorschau.py` – «Chatten mit Claude» – Vorschau der Dateien im Chat (erzeugt, gelesen, angehängt) und eine grosse Ansicht mit «‹ Zurück» und «⬇ Herunterladen» statt… · Einstieg: Routen `/api/claude/file`, `/api/claude/raw`, `/api/claude/att`
- `639zzzzk_claude_y_internet.py` – «Chatten mit Claude» – Internetzugang über die Werkzeuge von Anthropic (web_search, web_fetch; sie laufen bei Anthropic, nie auf dem Pi): Schalter «I…
- `639zzzzk_claude_z_regeln.py` – «Chatten mit Claude» – Regeln und Erinnerungen (Ordner «🤖 Claude/📏 Regeln» und «🤖 Claude/🧠 Erinnerungen» im Rucksack, jedem Chat im Systemtext mitgeg…
- `639zzzzk_claude_zz_gesicht.py` – «Chatten mit Claude» als sprechendes Gesicht (nur Handy / Browser): Umschalter 🙂 ⇄ 💬 im Chat-Kopf, Bildschirm-Roboter (v3: Rahmen, Bildschirm, Antenn…
- `639zzzzk_claude_zz_kosten.py` – Kostenkontrolle für die Cloud (Chatten mit Claude UND Blinki-Cloud, derselbe Schlüssel): Kosten jeder Antwort aus «usage» und einer Preistabelle, Mon… · Einstieg: Routen `/claude/kosten`, `/api/cloud/kosten (POST)`
- `639zzzzk_claude_zzz_fuehrer.py` – «Claude-Führer» 🤖 – schwebender Knopf auf jeder Web-Seite (nur Administrator, nur mit Cloud), kleines verschiebbares Fenster: Claude sucht in der Men… · Einstieg: Routen `/fuehrer/ui.js`, `/api/fuehrer/state`, `/api/fuehrer/ask (POST)` … (+4)
- `639zzzzk_claude_zzz_modelle.py` – «Chatten mit Claude» – Modell aus einer Liste wählen statt eintippen: die Modelle des Dienstes (GET /v1/models, 24 h gemerkt) mit Preis aus der Koste…
- `639zzzzk_claude_zzz_steuern.py` – «Chatten mit Claude» – Werkzeuge für MoveEye selbst: 📷 Kamerabild (nur auf ausdrückliche Frage), 🎞 Aufnahmen durchsuchen (Vorschaubilder nur mit Scha… · Einstieg: Routen `/api/claude/pin (POST)`
- `639zzzzk_claude_zzzz_lesen.py` – «Chatten mit Claude» – Werkzeuge «nur lesen»: 📜 Protokoll / Alarme, 🌦 Almanach / Wetter, 🗺 Karte / Touren / Wanderzeit, 🩺 Selbstdiagnose, 📁 Rucksack…
- `639zzzzk_claude_zzzz_video.py` – «Chatten mit Claude» – Werkzeug «🎬 Videos starten» (video_starten): Liste «Bereits gemacht» lesen, Themen vorschlagen und nach der Formel («So sei es…
- `639zzzzk_claude_zzzzz_zeigen.py` – «Chatten mit Claude» – Werkzeuge «🖼 Zeigen» (show_media: Bilder und Videos aus dem Rucksack – auch «Für alle» und «🤖 Claude» –, aus den Aufnahmen und… · Einstieg: Routen `/api/claude/form (POST)`
- `639zzzzk_claude_zzzzzz_roboter.py` – «Claude als Gesicht» (Roboter) mit den Werkzeugen «🖼 Zeigen» und «📋 Fragebogen-Karte»: Bilder / Videos und Karten erscheinen in Anordnung C (Handy ho…
- `639zzzzk_claude_zzzzzzz_profile.py` – «Chatten mit Claude» – Profile (Regeltext + Modell + Stimme / Tempo) als .md-Dateien im Rucksack «🤖 Claude/📏 Regeln/Profile», Wahl pro Gespräch, drei… · Einstieg: Routen `/api/claude/profile (POST)`
- `639zzzzk_claude_zzzzzzz_rucksack.py` – «Chatten mit Claude» – Zugriff auf den GANZEN Digitalen Rucksack: lesen (auflisten, Dateien lesen, suchen – auch private Dateien und die anderer Benu… · Einstieg: Routen `/api/claude/rucksack (POST)`
- `639zzzzzzzp_pdf_einrichten.py` – «PDF lesen einrichten» – pdftotext (Paket poppler-utils) für Claude (Rucksack-Ordner «🤖 Claude») und das Vorlesen: Zeile in der Selbstdiagnose, Knopf… · Einstieg: Routen `/api/pdf_tools (POST)`
- `639zzzzzzzt_pi_claude.py` – «Claude Code einrichten» (Anthropic-Schlüssel aus MoveEye nach Rückfrage in ~/.config/claude-api/key, Kurzbefehl claude-api) und «Aufträge an den Pi-… · Einstieg: Routen `/api/piclaude (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema blinki):

- `werkzeuge/claude_fuehrer_test.py` (Gruppe kern-3) – «Claude-Führer» 🤖 (Teil 639zzzzk_claude_zzz_fuehrer): Ersatz-Cloud (Anthropic, tool_use), nie das echte Internet: Lader / API nur Administr…
- `werkzeuge/ki_test.py` (Gruppe kern-3) – «💬 Blinki fragen» (Teile 639zzzzk_blinki_*): Ersatz-llama-server (OpenAI-kompatibel, Stream) und lokaler Ersatz für Hugging Face, nie das e…
- `werkzeuge/blinki_steuern_test.py` (Gruppe kern-3) – «Blinki steuert MoveEye» (Teil 639zzzzk_blinki_zzz_steuern): Ersatz-Cloud mit tool_use (OpenAI + Anthropic), nie das echte Internet: ausser…
- `werkzeuge/claude_chat_test.py` (Gruppe kern-3) – «Chatten mit Claude» (Teil 639zzzzk_claude_chat) und «⚙️ Blinki einstellen» einklappbar: Ersatz-Cloud (Anthropic + OpenAI, Stream), nie das…
- `werkzeuge/claude_sprache_test.py` (Gruppe kern-3) – «Chatten mit Claude» per Sprache (Teil 639zzzzk_claude_sprache): Ersatz-Cloud / -Spracherkennung / -Stimme, QR-Karte C, Frage → Antwort → v…
- `werkzeuge/sprache_handy_test.py` (Gruppe kern-3) – Vorlesen am Handy (iPhone / Safari, Besitzer 03.12.2026): Safari-Regel nachgestellt (Element nur nach Tippen) – /claude spielt nach Senden,…
- `werkzeuge/claude_werkzeuge_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Rucksack-Ordner «🤖 Claude» und Code-Ausführung (Teil 639zzzzk_claude_werkzeuge): Ersatz-Cloud mit tool_use / server_t…
- `werkzeuge/claude_ordner_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Unterordner in «🤖 Claude» (639zzzzk_claude_werkzeuge, 639zzc): Claude legt an / listet / liest / schreibt darin, Code…
- `werkzeuge/pdf_einrichten_test.py` (Gruppe kern-3) – «PDF lesen einrichten» (Teil 639zzzzzzzp): pdftotext fehlt -> klare Meldung an Claude + Knopf im Chat und in der Selbstdiagnose; Installati…
- `werkzeuge/claude_vorschau_test.py` (Gruppe kern-3) – «Chatten mit Claude»: thinking in der Werkzeug-Schleife (Fehler 400 «each thinking block must contain thinking», Ersatz-Cloud wie die echte…
- `werkzeuge/claude_internet_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Internet (Teil 639zzzzk_claude_y_internet): Ersatz-Cloud mit server_tool_use / web_search_tool_result (encrypted_cont…
- `werkzeuge/claude_regeln_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Regeln und Erinnerungen + MoveEye-Beschreibung (Teil 639zzzzk_claude_z_regeln): Ersatz-Cloud, nie das echte Internet:…
- `werkzeuge/claude_vollbild_test.py` (Gruppe kern-3) – «Chatten mit Claude» im Vollbild (639zzzzk_claude_chat / _seite): ⛶ ohne Menüleisten, × / ⛶ / Esc zurück, Neuladen bleibt, eigene Adresse /…
- `werkzeuge/claude_gesicht_test.py` (Gruppe kern-3) – «Claude als Gesicht» (Teil 639zzzzk_claude_zz_gesicht): Ersatz-Cloud, nie das echte Internet; Handy 390 × 844: Umschalter 🙂 ⇄ 💬 (gemerkt, V…
- `werkzeuge/claude_kosten_test.py` (Gruppe kern-3) – Cloud-Kosten (Teil 639zzzzk_claude_zz_kosten): Ersatz-Cloud (Anthropic Stream + ohne Stream, OpenAI mit / ohne stream_options), nie das ech…
- `werkzeuge/claude_guthaben_test.py` (Gruppe kern-3) – Guthaben-Balken (Teil 639zzzzk_claude_zz_kosten, 07.12.2026): Ersatz-Cloud, Browser Handy 390 × 844: Chat «💰 $3.20 von $4.00 übrig · 80 %»…
- `werkzeuge/claude_modelle_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Modell aus der Liste (Teil 639zzzzk_claude_zzz_modelle): Ersatz-Cloud GET /v1/models (2 Seiten) + OpenAI /models, nie…
- `werkzeuge/claude_steuern_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Kamera, Aufnahmen, Erinnerungen, Radio, MoveEye steuern (Teil 639zzzzk_claude_zzz_steuern): Ersatz-Cloud, nie das ech…
- `werkzeuge/claude_lesen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Werkzeuge «nur lesen» (Teil 639zzzzk_claude_zzzz_lesen): Ersatz-Cloud, nie das echte Internet: Protokoll (Alarme, Wör…
- `werkzeuge/claude_rucksack_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Zugriff auf den ganzen Rucksack (Teil 639zzzzk_claude_zzzzzzz_rucksack): Ersatz-Cloud, nie das echte Internet: auflis…
- `werkzeuge/namen_sprache_test.py` (Gruppe kern-3) – Eigennamen in der Spracherkennung (Teil 639zzzzk_blinki_namen): Korrektur «Movie» / «Move Eye» / «Blinky» / «Klaut» positiv + negativ (de/f…
- `werkzeuge/claude_zeigen_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Bilder / Videos zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen): Ersatz-Cloud, nie das echte Interne…
- `werkzeuge/claude_roboter_test.py` (Gruppe kern-3) – «Claude als Gesicht» mit Bildern und Fragebogen per Stimme (Teil 639zzzzk_claude_zzzzzz_roboter): Ersatz-Cloud, nie das echte Internet; Erk…
- `werkzeuge/claude_stimme_test.py` (Gruppe kern-3) – Roboter-/Chat-Stimme flüssiger (Teile 639zzb + 639zzzzk_claude_sprache, Auftrag 08.12.2026): Ersatz-Piper / -Lautsprecher, keine Cloud; Sat…
- `werkzeuge/claude_profile_test.py` (Gruppe kern-3) – «Chatten mit Claude»: Kopfzeile aufgeräumt, oberer Bereich einklappbar, Profile (Teil 639zzzzk_claude_zzzzzzz_profile): drei Profile ab Wer…
- `werkzeuge/claude_gesicht_c_test.py` (Gruppe kern-3) – Roboter-Gespräch «Anordnung C» (Teil 639zzzzk_claude_zzzzzz_roboter, Gesicht v3, Besitzer 08.12.2026): Ersatz-Cloud mit show_media (Galerie…
- `werkzeuge/claude_vollbild_zurueck_test.py` (Gruppe kern-3) – Chat aus dem Vollbild zurück ins Fenster von «Mehr» (639zzzzk_claude_chat_seite, 639zzzzx, 4.66.0): Mehr → Chat im Fenster (Titel + rundes…
- `werkzeuge/videos_holen_test.py` (Gruppe kern-5) – «🎬 Videos von GitHub» (Teil 639zzzzzzzzv): nachgestellte GitHub-API (Läufe video.yml, Artefakte, ZIP über Weiterleitung ohne Schlüssel); ke…

## Thema pi-claude

Pi-Claude, Entwickler-Kopie, Testversion

Teile (6):

- `258_entwickler.py` – Entwickler-Bereich (2.98.7). · Einstieg: dev_available(), dev_pin_set(), dev_unlock()
- `639s_dev_zugang.py` – schneller Zugang zum Entwickler-Bereich – langer Druck (etwa 0,8 s) aufs MoveEye-Logo. · Einstieg: _pf_devz() (in PAGE_FILTERS), devz_ok() (Entwickler-Bereich an UND Besitzer), DEVZ_JS, DEVZ_HOLD_MS, App._build_header…
- `639zzzzzzzt_entwickler_kopie.py` – «Entwickler-Kopie» – eine Kopie des ganzen Repositorys (git clone) für eigene Änderungen mit Claude Code, Einstellungen › System & Updates (Web + Fen… · Einstieg: Routen `/api/devcopy (POST)`
- `639zzzzzzzt_pi_claude.py` – «Claude Code einrichten» (Anthropic-Schlüssel aus MoveEye nach Rückfrage in ~/.config/claude-api/key, Kurzbefehl claude-api) und «Aufträge an den Pi-… · Einstieg: Routen `/api/piclaude (POST)`
- `639zzzzzzzu_testversion.py` – «Testversion» – die Entwickler-Kopie (639zzzzzzzt) bauen und NEBEN dem echten MoveEye starten (eigener Port, eigene Datenkopie, ohne Hardware, Standb… · Einstieg: Routen `/api/testv_child (POST)`, `/api/testversion (POST)`
- `639zzzzzzzzx_controller_pi.py` – «🎮 Game-Controller» – ein PS5-Controller (DualSense) per Bluetooth direkt am Pi (Besitzer 07.12.2026, Auftrag controller-pi): Kopf drehen, Kopf zur M… · Einstieg: Routen `/api/padpi (POST)`

Tests (`werkzeuge/ci_tests.txt`, Thema pi-claude):

- `werkzeuge/entwickler_kopie_test.py` (Gruppe kern-3) – «Entwickler-Kopie» (Teil 639zzzzzzzt): git clone in ~/Desktop/Claude/MotionWatch aus einem lokalen Ersatz-Repository (file://, kein GitHub)…
- `werkzeuge/pi_claude_test.py` (Gruppe kern-3) – «Claude Code einrichten» + «Aufträge an den Pi-Claude» (Teil 639zzzzzzzt_pi_claude) mit nachgestelltem claude (Skript) und nachgestelltem G…
- `werkzeuge/pi_claude_install_test.py` (Gruppe kern-3) – «⬇ Claude Code installieren» (Teil 639zzzzzzzt_pi_claude) mit nachgestelltem install.sh über lokales HTTP (nie claude.ai): nur nach Rückfra…
- `werkzeuge/ruhemodus_test.py` (Gruppe kern-3) – «😴 Ruhemodus» (Teil 639zzzzzzzzzzr + 390 rest_tick): /api/rest 30 Min. / bis ich es beende / aus / ungültig, nur Administrator (Familie, oh…
- `werkzeuge/testversion_test.py` (Gruppe live-2) – 🧪 Testversion (Teil 639zzzzzzzu) mit echten Prozessen und nachgestellter Entwickler-Kopie: neben MoveEye (eigener Port, +1 abgelehnt, Daten…

## Thema gehaeuse

Gehäuse, Werkstatt «Bauen», Bausatz

Teile (9):

- `639v_daten_gehaeuse.py` – Daten Gehäuse v5.1 (Teile, Materialliste, Montage in 5 Sprachen) für die Seite «Gehäuse & Bau» (639w). Erzeugt von werkzeuge/gehaeuse_bauen.py aus ha… · Einstieg: GEH_BAU (aus hardware/gehaeuse/bau.json, erzeugt von werkzeuge/gehaeuse_bauen.py – nicht von Hand), GEH_UI_DE / GEH_UI_…
- `639vb_daten_bau3d.py` – 3D-Werkstatt im Browser – three.js r160 (MIT, werkzeuge/three/) und das Gehäuse-Modell gehaeuse.glb (simulator3d/inhalte/gehaeuse/), gzip + base64. E… · Einstieg: BAU3D (three.js r160), BAU3D_GLB, BAU3D_GLB_TRANSPORT, BAU3D_MODELLE (gzip + base64, erzeugt von werkzeuge/gehaeuse_bau…
- `639vd_daten_v6_beta.py` – Daten Gehäuse v6 (Standard ab Gehäuse 6.0.0) für «Bauen» (639wd): Texte in 5 Sprachen, Teile, Platten, Einkauf, Montage, Download-Pins des Beta-ZIP u… · Einstieg: GEH6_BETA (Texte, Teile, Platten, Einkauf, Montage), GEH6_PIN (Download-Pins), GEH6_GLB, GEH6_M3
- `639w_gehaeuse.py` – Seite «Bauen» (/build, Mehr → Bauen; früher «Gehäuse & Bau» /case, leitet weiter): MoveEye komplett selbst bauen – 10 Reiter Übersicht · Teile · Eink… · Einstieg: geh_page() (/build, /case leitet weiter), geh_do() (/api/bau), geh_dl_page(), geh_alle_zip(), geh_check(), _639w_routes…
- `639wb_daten_druck_lage.py` – Daten Druck-Lage (wie jedes Druckteil auf der Druckplatte liegt, die Platten A / B je Variante) für die Einzelteil-Vorschau und die Ansicht «Druckpla… · Einstieg: GEH_DRUCK_LAGE (Lage jedes Druckteils, Platten A / B je Variante)
- `639wc_einzelteil.py` – Einzelteil-Vorschau und Ansicht «Druckplatten» der 3D-Werkstatt in «Bauen» (/build, 639w): ein angetipptes Teil allein zeigen (drehen, zoomen, zentri… · Einstieg: _geh_page_einzel() (Einzelteil-Vorschau, Ansicht «Druckplatten»), geh_platten_zip() (/build/platten.zip), _639wc_routes…
- `639wd_gehaeuse_v6_beta.py` – Gehäuse v6 BETA (ungetestet) in «Bauen» (/build, 639w): Auswahl «5.4 (Standard) · v6 Beta» oben, eigenes 3D-Modell (Teile antippen, Explosion, durchs… · Einstieg: _geh_page_v6() (v6 in «Bauen»), geh6_state(), geh6_download(), geh6_pakete(), _639wd_routes() (/api/v6beta, /build/v6be…
- `639zj_fertig_kaufen.py` – «Fertig kaufen» – Hinweis oben auf «Bauen» (/build, auch für die 3D-Werkstatt im Browser): «Keine Lust zu basteln? MoveEye gibt es auch fixfertig – B… · Einstieg: fertig_js() (Hinweis auf /build), fertig_text(), fertig_paket(), FERTIG (Basis, Komplett, Autark), App._tk_more_bar (Fe…
- `639zs_varianten_sw.py` – Ausbauvarianten ohne alle Teile (Basis, Komplett, Autark): ehrliche Selbstdiagnose ohne Servo-Treiber (GPIO-Ausweich ohne Rückmeldung) und ohne Wärme… · Einstieg: _HX_VARSW (Texte von 080 / 230 / 120), _varsw_item(), varianten_sw_selftest() – die Logik steht in 020, 040, 060, 070,…

Tests (`werkzeuge/ci_tests.txt`, Thema gehaeuse):

- `python3 werkzeuge/werkstatt_html.py --aus /tmp/werkstatt --test --bilder /tmp/w…` (Gruppe daten-3) – Werkstatt offline (eine HTML-Datei, file://, Netz gesperrt, keine JS-Fehler, Modell, Reiter)
- `werkzeuge/werkstatt_v6_test.py` (Gruppe daten-3) – «Bauen»: Gehäuse v6 neben 5.4 (Teil 639wd / 639vd) - Standard laut bau.json «gehaeuse_standard» (mw-v6standard: v6 ab Werk, 5.4 als ältere…
- `werkzeuge/werkstatt_solo_test.py` (Gruppe daten-3) – «Bauen»: Teil allein zeigen (5.4 und v6 Beta, Teil 639wc / 639wd) - «Nur dieses Teil zeigen» und Doppeltipp: nur 1 Teil sichtbar, Kamera ra…
- `werkzeuge/werkstatt_haube_test.py` (Gruppe daten-3) – «Bauen»: Knöpfe «Haube» und «Halterung» (Gehäuse v6, Teil 639wd, real-haube-v6 09.12.2026) - Modell mit Haube 34, Stopfen 35, Halter 18, Da…
- `werkzeuge/werkstatt_klebehalter_test.py` (Gruppe daten-3) – «Bauen»: Klebehalter K1–K4 (Teile 38–41, Gehäuse 6.3.0, Teil 639wd / 639vd, Besitzer 10.12.2026) - Modell mit den vier Haltern im Unterteil…
- `werkzeuge/werkstatt_mehrfach_test.py` (Gruppe daten-3) – «Bauen»: mehrere Teile auswählen (Gehäuse v6, Teil 639wd, real-werkstatt-mehrfach 10.12.2026) - Gruppen aus den Modell-Daten (Klebehalter K…
- `python3 werkzeuge/bausatz.py --sprachen de --unsigniert --aus /tmp/bausatz && l…` (Gruppe daten-3) – Selbstbau-Paket (bausatz.py, nur Deutsch, ohne Signaturprüfung)

## Thema update

Update, Versionen, Start, Simulator-Pakete

Teile (6):

- `140_autostart.py` – Autostart. · Einstieg: instance_lock(), start_watchdog_arm(), clock_guard_loop(), autostart_refresh(), sd_notify()
- `145_selbstheilung.py` – Selbstheilung: Wächter für Kamera-Schleife, KI und Webseite, Neustart mit Bremse; Ampeln Speicherkarte und Selbstheilung. · Einstieg: selfheal_restart(), selfheal_allowed(), web_ok_state()
- `380_updates.py` – Updates. · Einstieg: sig_ok(), update_unsigned_ok(), local_versions(), file_version()
- `397_zusatzdaten_nachladen.py` – Zusatzdaten nachladen (moveeye_daten_X_Y_Z.zip über die Update-Quelle holen, prüfen, einmal neu starten), alte Zusatzdateien aufräumen, Brücken-Versi… · Einstieg: zusatz_start(), zusatz_holen(), update_pick(), UPD_BRIDGE
- `545_simulator_updates.py` – Simulator-Updates: ein Besitzer (die Einstellung «Neue Versionen» des Simulators), MoveEye zeigt und stellt sie. · Einstieg: simupd_sync(), simupd_mode(), simupd_push(), SIM_MIN
- `636_werkseinstellungen_stand.py` – Werkseinstellungen – die Standardwerte aller Teile, bevor die gespeicherten Einstellungen geladen werden (für «Auf Werkseinstellungen zurücksetzen»,… · Einstieg: FACTORY_CFG (Kopie von CFG, bevor 640 die gespeicherten Einstellungen lädt; für «Auf Werkseinstellungen zurücksetzen»,…

Tests (`werkzeuge/ci_tests.txt`, Thema update):

- `werkzeuge/werkskopie_test.py` (Gruppe kern) – Werkseinstellungen - Liste der Kopien mit Datum
- `werkzeuge/testversion_test.py` (Gruppe live-2) – 🧪 Testversion (Teil 639zzzzzzzu) mit echten Prozessen und nachgestellter Entwickler-Kopie: neben MoveEye (eigener Port, +1 abgelehnt, Daten…
- `werkzeuge/statusbox_test.py` (Gruppe live-2) – 🟢 Status-Anzeige am Pi-Bildschirm und Web-Wächter (Teil 639zzzzzzzs, 145, 550): sichere Seite (https) hängt nicht mehr an einer stummen Ver…
- `werkzeuge/sim_intern_test.py` (Gruppe daten-3) – Simulator intern (gefälschtes Pi-Paket - holen, prüfen, auspacken, starten, beenden, zurück)
- `python3 werkzeuge/bausatz.py --sprachen de --unsigniert --aus /tmp/bausatz && l…` (Gruppe daten-3) – Selbstbau-Paket (bausatz.py, nur Deutsch, ohne Signaturprüfung)
- `werkzeuge/hp_selbst_test.py` (Gruppe daten-3) – «🔄 Homepage (Host)» gegen lokale Server: MoveEye beim Host schreibt signierte Pakete selbst in den Homepage-Ordner (MoveEye + Zusatz-ZIP, S…

## Thema simulator

Simulator (Godot-Tests ausser Bewegung, laufender Simulator, Simulator intern)

Teile (38):

- `139_makeover_simzentrale.py` – Makeover – Simulator-Zentrale, Startseiten-Kachel, Kachel-Steuerung fürs Handy. · Einstieg: sim_hub(), sim_hub_do(), simhub_head()
- `146_echt_abgleich.py` – Echt-Abgleich für den Simulator (2.98.6) – das Aussehen der echten Bilder messen und dem Simulator schicken. · Einstieg: real_look(), real_look_stats(), real_look_build()
- `147_simsperre.py` – Eine Sperre für Simulator-Aufgaben mit dem Simulator zusammen; blinde Flecken, die im Simulator gestartet wurden. · Einstieg: simtask_local(), sim_busy_remote(), simbusy_poll()
- `292_simulator_sprache.py` – die Sprache von MoveEye an den 3D-Simulator (Sprachen im Simulator, Phase 1, 30.10.2026). · Einstieg: sim_state() (Hülle: Sprache von MoveEye an den Simulator)
- `350_simulator_link.py` – Verbindung zum Simulator (Schleife). · Einstieg: follow_set(), SimLink
- `355_simulator_tagebuch.py` – Simulator-Tagebuch (alle Besuche im Simulator, Auswertung). · Einstieg: simdiary_read(), simdiary_poll(), simdiary_days()
- `360_daten_simulator_python.py` – Ordner des früheren Basis-Simulators (sim_dir), SMS über einen LTE-Stick. 3.23: der alte Python-Simulator «MoveEye Sim · Basis» (SIM_ZIP_B64, Install… · Einstieg: sms_send(), sms_numbers(), sim_dir()
- `490_daten_simulator_symbole.py` – Daten: Symbole der Simulatoren. · Einstieg: SIM_ICONS_PNG, APP_ICONS_ANIM
- `520_web_seiten_kameras_zonen_tagebuch.py` – Web: Kameras, Zonen, Tagebuch, Gast, Protokoll. · Einstieg: CAMS_PAGE, ZONES_PAGE, DIARY_PAGE, GUEST_PAGE, LOG_PAGE
- `539a_sim_horror.py` – Bergtal · Horror-Modus des 3D-Simulators – seine «Aufnahmen» kommen in den Verlauf (Nachrichten, als Test). · Einstieg: horror_feed(), horror_rec(), HORROR
- `545_simulator_updates.py` – Simulator-Updates: ein Besitzer (die Einstellung «Neue Versionen» des Simulators), MoveEye zeigt und stellt sie. · Einstieg: simupd_sync(), simupd_mode(), simupd_push(), SIM_MIN
- `549_web_sim_kompakt.py` – Live-Seite «Sim-Kompakt»: mit verbundenem Simulator das Simulator-Bild gross, die Kamera als Bild im Bild (antippen = tauschen), darunter Kopf- und R… · Einstieg: SIMKOMPAKT_JS (in WEB_PAGE eingesetzt)
- `553_smalltv_wechsel.py` – SmallTV «Live-Bild und Wechsel» (Entscheide Besitzer 30.10.2026 Abend): tagsüber alle 30 s Live-Bild ↔ Akku und Strom, Alarm als animiertes GIF (60 s… · Einstieg: stv_rot_plan(), stv_render_live(), stv_render_batt(), stv_render_alarm_gif(), stv_tick(), stv_state()
- `554_sim_lautsprecher.py` – Lautsprecher im Simulator – Sirene, Wecker-Melodie und Stimme gehen auch im Test-Postfach-Betrieb an den 3D-Simulator (der echte Lautsprecher bleibt… · Einstieg: sim_speaker(), sim_speaker_only(), sim_sound_play(), own_sound_ignored(), sim_state()
- `555_sim_servo_stoerungen.py` – Servo-Störungen aus dem 3D-Simulator – Unterspannung vom simulierten Akku, PCA9685-Reset, I2C-Fehler und blockierter Servo (Kopf folgt nicht) wie bei… · Einstieg: simservo_take(), simvals_take(), servo_release(), sim_state()
- `558_schnittstelle.py` – eine Feldliste MoveEye ↔ 3D-Simulator (simulator3d/schnittstelle.json) und ihre Prüfung im Selbsttest (Aufräumen 2, Besitzer 30.10.2026). · Einstieg: iface_list(), iface_check(), ports_check(), sim_status(), sim_stats()
- `558l_sim_linse.py` – «Linse verschmutzt» im Simulator-Betrieb – der 3D-Simulator meldet Tropfen und Beschlag auf seinen Linsen (world_reply «lens»), die Seite zeigt einen… · Einstieg: sim_lens_take(), sim_lens_wipe()
- `558p_sim_mikrofon.py` – Mithören im Simulator – aus dem Feld «mic» des 3D-Simulators (Pegel, Hintergrund, lauteste Quellen) ein Geräusch in der richtigen Lautstärke erzeugen… · Einstieg: sim_mic_pcm()
- `559_nachspielen_3d.py` – «In 3D nachspielen» (Alarm-Rückblick im 3D-Simulator) auch aus der Zeitleiste und den Aufnahmen, ein Knopf-Aussehen überall (Aufräumen 2, Besitzer 30… · Einstieg: replay3d_for(), R3D_JS / R3D_TL_JS / R3D_REC_JS
- `562_uebersetzungen_smalltv.py` – Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN zum Zusatz-Bildschirm GeekMagic SmallTV (Teil 552, Einstellungen und Fenster 599b). · Einstieg: _HX_SMALLTV (hx_register), _help_smalltv() (HELP_PAGE)
- `563_uebersetzungen_smalltv2.py` – Übersetzungen (DE / FR / IT / RM) zu «Live-Bild und Wechsel» und der Alarm-Animation des SmallTV (Teil 553). · Einstieg: _HX_STV2 (hx_register)
- `565_uebungen_sim.py` – die Übungen «Akku leer» und «WLAN / Internet weg» (141) spielen mit den Werten des Simulators (Aufräumen 2, Besitzer 30.10.2026). · Einstieg: drill_start(), drill_battery_tick(), _drill_end_later(), DRILL_SIM
- `595_fenster_simstopp.py` – Fenster: der Knopf «⏹ Stopp» (Not-Aus der Servos) verschwindet in der Simulation (CFG sim_on) – dort werden die echten Servos nicht benutzt. · Einstieg: _ss_fbtn() (App._fbtn), _ss_refresh() (App._refresh)
- `597_uebersetzungen_simkompakt.py` – Übersetzungen der Live-Ansicht «Sim-Kompakt» (Teil 549). · Einstieg: _HX_simkompakt
- `598_simwerte_anzeige.py` – «🧪 Simulator»-Hinweis bei allen Werten, die vom Simulator kommen (Webseite und Fenster) + Anleitung. · Einstieg: SIMVALS_JS (WEB_PAGE / SIM_PAGE), _sv_status() (App._status), _sv_sb() (App._sb)
- `599_uebersetzungen_simwerte.py` – Übersetzungen der Simulator-Werte (Teile 285 und 598). · Einstieg: _HX_SIMWERTE (hx_register), _SVDE
- `599b_fenster_smalltv.py` – Zusatz-Bildschirm SmallTV (Teil 552) – Einstellungen (Web und Fenster lesen dieselben Listen), Abschnitt im Fenster (Liste, Testbild, Suche, Einricht… · Einstieg: _stv_tk_build_section() (App._build_section), _stv_tk_panel(), Einträge in TOGGLES / SLIDERS
- `615_uebersetzungen_nopisim.py` – Übersetzungen «kluge Runde» als Unterschalter von «Patrouille» (2.98.41). · Einstieg: _HX_NOPISIM (über hx_register (560): Deutsch + TRX fr / it / rm) – «kluge Runde»
- `619_uebersetzungen_simdopp.py` – Übersetzungen der Aufräum-Punkte «Spiel-Karte schlank», «Dinge wegnehmen zusammenlegen», «Sim-Schalter nur einmal», «Unsichtbar-Trank» (2.98.24). · Einstieg: _HX_SIMDOPP (über hx_register (560): Deutsch + TRX fr / it / rm)
- `639n_trailer.py` – Trailer der Geschichten (Besitzer 31.10.2026) – live im Browser: /sim/trailer?id=grossvater|maggie (Bild des Simulators wie /sim/vorfuehrung, startet… · Einstieg: trl_page() (/sim/trailer), trl_do() (/api/trailer), trl_plan(), _639n_routes() (in ROUTE_HOOKS); Programmtext in der ZI…
- `639z_sim_ei.py` – ein Geheimnis im Bergtal des 3D-Simulators – das Herz in der Live-Ansicht (Besitzer 1.11.2026, Paket real-easter-egg). · Einstieg: simvals_take() (SIM["egg"]), egg_state(), egg_post() (/api/simegg), _639z_routes() (in ROUTE_HOOKS), EGG_JS
- `639za_sim_sicherung.py` – Sicherung des Simulators – Eintrag «Simulator» in Sicherung (Backup): ZIP vom Simulator abholen, ablegen, herunterladen, «Simulator wiederherstellen»… · Einstieg: simsich_routes() (/api/sim/sicherung…, von 550 WebStream.start gerufen), simsich_fetch(), simsich_store(), simsich_rest…
- `639zl_uebersetzungen_linse.py` – Übersetzungen und Seiten-Teil des Hinweises «Linse verschmutzt» im Simulator-Betrieb (558l). · Einstieg: _HX_LINSE (über hx_register (560): Deutsch + TRX fr / it / rm), LENS_JS (Hinweis «Linse verschmutzt», 558l) in WEB_PAGE
- `639zt_sim_ansicht.py` – «Sim-Ansicht» der Live-Seite im Simulator-Betrieb (Handy / Tablet zuerst): grosses Simulator-Bild, grosse Touch-Knöpfe (IR, Licht, Sirene, Aufnahme,… · Einstieg: SIMV_JS (Sim-Ansicht der Live-Seite in WEB_PAGE, nur im Simulator-Betrieb), _help_simv()
- `639zu_hp_rechnet.py` – «HP rechnet» – vom Handy aus zuschauen, was der Simulator-PC (HP) gerade rechnet (Dauerrechnen 3.55.0). · Einstieg: hpr_page() (/hp), hpr_status() (/api/hp), hpr_bild() (/api/hp/bild.png), hpr_zuschauer(), _639zu_routes() (in ROUTE_HOO…
- `639zv_drei_ansichten.py` – «Drei Kamera-Ansichten» – Knopf «Ansicht» schaltet das Hauptbild 🎯 Kopf → 🌡 Wärmebild → 🔭 Weitwinkel (lang drücken = Auswahl), kleines Übersichtsbild… · Einstieg: view3_info(), view3_frame() (Rahmen im Weitwinkelbild), view3_wide_cam(), VIEW3_JS, VIEW3_ORDER, _v3_tk_update_video()…
- `639zx_sim_intern.py` – «Simulator intern» – MoveEye Sim abgespeckt direkt auf dem Raspberry Pi 5 (arm64): holen und prüfen wie ein Update, auspacken, starten, mit localhost… · Einstieg: simpi_start(), simpi_stop(), simpi_install(), simpi_state(), simpi_routes() / _639zx_routes() (/api/simintern; in ROUTE…
- `639zzzzq_sim_push_ruhe.py` – Simulator verbunden / getrennt ist kein Ereignis – keine Push «Stromausfall» / «Strom wieder da», 60 s Ruhe für Gerätemeldungen, Schalter «Während de…

Tests (`werkzeuge/ci_tests.txt`, Thema simulator):

- `werkzeuge/sim_push_ruhe_test.py` (Gruppe kern-4) – Simulator verbinden / trennen ist kein Stromausfall (4.17.1, Teil 639zzzzq): echter BatteryMonitor.tick + ups_events + Push-Weg - keine Pus…
- `werkzeuge/sim_kamera_zurueck_test.py` (Gruppe live) – Simulator aus: genau die Kamera-Liste von vorher, keine zweite «Pi camera 0», Selbstheilung (falsches picamera2, ein Öffnen pro Sensor)
- `werkzeuge/bergkarte_test.py` (Gruppe daten) – «⛰ Bergtal-Karte» auf /karte (Teil 639zzzzzt, werkzeuge/bergkarte/paket.py - Paket = Eingabe (Orte, Höhen der Kacheln an Stichproben, gleic…
- `werkzeuge/sim_intern_test.py` (Gruppe daten-3) – Simulator intern (gefälschtes Pi-Paket - holen, prüfen, auspacken, starten, beenden, zurück)
- `werkzeuge/piper_test.py` (Gruppe daten-3) – Piper-Stimme (Tabelle, Ersatz alte Stimme, Laden mit Prüfsumme, Browser «Ton im Browser», Simulator /speech)
- `werkzeuge/sim_web_speicher_test.py` (Gruppe daten-3) – Simulator im Browser: WebGL-Kontext verloren (WEBGL_lose_context) -> Meldung «Grafikspeicher voll – im Spar-Modus neu laden?» statt alert()…
- `werkzeuge/smalltv_test.py` (Gruppe simlive) – SmallTV (MoveEye Teil 552 / 553) gegen den virtuellen SmallTV des laufenden Simulators
- `werkzeuge/hospiz_test.py` (Gruppe simlive) – «Das Hospiz» live: kein Start ohne Passwort über /control (Test-HOME)
- `werkzeuge/web_moveeye_test.py` (Gruppe simlive) – Web-Simulator ↔ Demo-MoveEye beim Host: web_moveeye.gd + net.gd über EINE WebSocket-Leitung (MWTUN2) gegen ein nachgemachtes MoveEye: Anmel…

## Thema spiele

Spielesammlung (games/)

Teile (16):

- `320_spielecke.py` – Extras: Spielecke und Spieleabend. · Einstieg: party_on(), games_all_open(), party_bump()
- `343_spiel_vergleich_online.py` – Spiel «Mensch gegen KI» (zwei Runden im 3D-Simulator, Ergebnis) und «Online über das WLAN hinaus»: Einladungslink mit Ablauf, Proxy /game/<token>/ zu… · Einstieg: ginv_routes(), ginv_revoke(), ginv_base(), Route /game/<tok>
- `543_web_spiel_waechter.py` – «Wächter-Werkzeuge» der Wächter an MoveEye im Spiel des 3D-Simulators (Energie, Licht, Sirene, Scan, Zoom, Hinweis-Marken). · Einstieg: WAECHTER_JS (in WEB_PAGE eingesetzt)
- `544_web_spiel_online.py` – Web: auf der Seite Simulator in der Karte «Spiel» – «Mensch gegen KI» (Start, Stand, Ergebnis) und «Online über das WLAN hinaus» (Einladungslink mit… · Einstieg: GONL_JS (in SIM_PAGE eingesetzt), GONL_DE, DEMO_BLOCK
- `592_fenster_spiel_online.py` – Fenster – im Reiter Simulator die Karte «Spiel: Mensch gegen KI · Online-Einladung» (wie im Web, 543): beide Runden starten, Ergebnis, Einladungslink… · Einstieg: _tk_gonl_card(), _tk_sim_head()
- `606_uebersetzungen_game.py` – Übersetzungen der Spiel-Verbesserungen (Schnellstart im Assistenten, Duell, Tipps der Zuschauer, Stufen). · Einstieg: _HX_GAME (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Verbesserungen
- `612_uebersetzungen_spielA.py` – Übersetzungen der «Wächter-Werkzeuge» (Teil 543, Spielkonzept: Energie, Licht, Sirene, Scan, Zoom). · Einstieg: _HX_SPIELA (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*WAECHTERDE*/ = deutsche Texte)
- `616_uebersetzungen_spiel2.py` – Übersetzungen der Spiel-Extras (Wetterwechsel, Tarn-Sachen, Diebstahl, Lern-Punkte; Simulator 3D-4.x). · Einstieg: _HX_SPIEL2 (über hx_register (560): Deutsch + TRX fr / it / rm) – Spiel-Extras
- `631_uebersetzungen_spielB.py` – Übersetzungen und Anleitung zu «Mensch gegen KI» und «Online über das WLAN hinaus» (343, 543, 592). · Einstieg: _HX_SPIELB (über hx_register (560): Deutsch + TRX fr / it / rm), _help_spielb() (HELP_PAGE / HELP_X)
- `635a_spieltest.py` – Spieltest-Meldungen (Paket «Spieltest-Assistent», Besitzer 31.10.2026) – der Spieltest-Assistent des 3D-Simulators meldet jede fertige Runde kurz, Mo… · Einstieg: spieltest_feed() (aus 350 SimLink.tick), spieltest_send(), spieltest_set(), SPIELTEST, Schalter spieltest_push (TOGGLES)
- `639zzg_fotaq.py` – «Flight of the Amazon Queen» (1995, CD-Fassung mit Sprachausgabe, Deutsch und Englisch) in der Spielecke – ScummVM als WebAssembly im Browser, Paket… · Einstieg: fotaq_state(), fotaq_action(), fotaq_download(), fotaq_start_html(), games_list(), games_file(), FOTAQ_FILES (feste Grö…
- `639zzh_spiele_vorschau.py` – Vorschaubilder der Spiele-Kacheln vom Haupt-Server (gleicher Ursprung wie die Seite, auch über https). · Einstieg: game_thumb_file(), game_thumb_src(), _game_icon(), _639zzh_routes() (…/thumb/<game>; in ROUTE_HOOKS)
- `639zzn_fertigspiele.py` – Fertige freie Spiele zum Nachladen in der Spielecke (Abenteuer mit Angst, Heroine Dusk …) – jedes Spiel ein eigenes Paket (Release-Asset, feste Gröss… · Einstieg: fs_state(), fs_download(), fs_delete(), games_list(), games_file(), FS_GAMES (Release-Asset, feste Grösse + sha256); Pr…
- `639zzo_spiele_ordnen.py` – Spiele unter «Mehr» aufgeräumt – EIN Einstieg: Unterreiter «Spielen», dort oben die Kachel «Spielecke» (/party); «Spiele freigeben» nur noch auf der… · Einstieg: nav_html(), play_page() (Unterreiter «Spielen» mit Kachel «Spielecke»); Programmtext in der ZIP (SO_PY, zd_exec)
- `639zzr_schach_fern.py` – Schach zu zweit mit je einem Handy (Vermittlung auf dem Pi). · Einstieg: Routen `/schachfern/<op> (POST)`, `/p/<key>/schachfern/<op> (POST)`, `/spiele/schachfern/<op> (POST)`
- `639zzv_fotaq_iostest.py` – «Queen – iPhone-Test»: Test-Varianten der Engine von «Flight of the Amazon Queen» für iPhone / iPad (Spieldaten in Stücken, kleine Funktionen), als e…

Tests (`werkzeuge/ci_tests.txt`, Thema spiele):

- `werkzeuge/spiele_test.py` (Gruppe spiele-1) – Spielesammlung (Paket, GAMES_PKG, jedes neue Spiel am Handy und PC ohne Internet; «Wobbly Truck», Schach) – ohne «Was nun?»
- `werkzeuge/spiele_test.py` (Gruppe spiele-1) – Spiele-Kacheln über https (Bilder vom gleichen Ursprung, keine http://-Bilder, Browser)
- `werkzeuge/fertigspiele_test.py` (Gruppe spiele-1) – Fertige Spiele zum Nachladen (nur der Admin lädt, Prüfsumme, Platz, Entpacken, Kachel, Spiele-Port, Entfernen - mit Ersatz-Paketen)
- `python3 werkzeuge/fotaq_iostest.py --datei "$MW"` (Gruppe spiele-1) – «Queen – iPhone-Test» (Teil 639zzv - Laden nur Admin, Pins, veränderte Datei, kein Eintrag ohne das Spiel, keine Kachel, Spiele-Port in Stü…
- `werkzeuge/spiele_ordnen_test.py` (Gruppe spiele-1) – Spiele unter «Mehr» - ein Einstieg «Spielen», Kachel «Spielecke», Freigeben von der Spielecke aus
- `werkzeuge/spiele_test.py` (Gruppe spiele-2) – Spielesammlung: «Was nun?» (15 Bilder: Lösungswege, Versatz, Räume, Notizbuch, Zufalls-Läufe – auf GitHub gemessen etwa 13 Minuten)
- `werkzeuge/schach_fern_test.py` (Gruppe spiele-2) – Schach zu zweit mit je einem Handy (Vermittlung auf dem Pi - Regeln, Code, Sitz-Schlüssel, Grenzen, Gäste, Browser mit zwei Handys)

## Thema pidienst

echtes systemd (Job «Pi-Dienst»)

Teile (5):

- `140_autostart.py` – Autostart. · Einstieg: instance_lock(), start_watchdog_arm(), clock_guard_loop(), autostart_refresh(), sd_notify()
- `145_selbstheilung.py` – Selbstheilung: Wächter für Kamera-Schleife, KI und Webseite, Neustart mit Bremse; Ampeln Speicherkarte und Selbstheilung. · Einstieg: selfheal_restart(), selfheal_allowed(), web_ok_state()
- `380_updates.py` – Updates. · Einstieg: sig_ok(), update_unsigned_ok(), local_versions(), file_version()
- `397_zusatzdaten_nachladen.py` – Zusatzdaten nachladen (moveeye_daten_X_Y_Z.zip über die Update-Quelle holen, prüfen, einmal neu starten), alte Zusatzdateien aufräumen, Brücken-Versi… · Einstieg: zusatz_start(), zusatz_holen(), update_pick(), UPD_BRIDGE
- `400_ausschalten.py` – Pi ausschalten / neu starten. · Einstieg: power_action()

Tests (`werkzeuge/ci_tests.txt`, Thema pidienst):

- `echo "Teste $MW mit den Paketen von Bookworm" && python3 -m py_compile "$MW" &&…` (Gruppe pidienst) – Selbsttest mit Python 3.11 und den Paketen von Raspberry Pi OS Bookworm (Flask / werkzeug 2.2.2, OpenCV 4.6, numpy 1.24 - werkzeuge/pakete_…
- `werkzeuge/pi_dienst_test.py` (Gruppe pidienst) – Pi-Dienst: quelle/ gebaut (ALT+1, ALT+2) als echter systemd-Dienst (Test-Benutzer mit linger) - kalter Start, kill -9 / stop, Stromausfall,…

## Ohne sichere Zuordnung

Kein Wort des Namens ist in `THEMA_WORT`: eine Änderung lässt **alle** Tests laufen (ein passendes Wort in `werkzeuge/ci_auswahl.py` eintragen macht es schneller).

- `131_konzept_modi.py` – Konzept – Modi und Profile zusammengeführt: alte Einstellungen sicher übernehmen. · Einstieg: concept_migrate()
- `162_kopf_auto.py` – Automatische Kopfbewegung (wer bewegt den Kopf: Hand > Alarm/Folgen > Gehtest > Wertsachen-Blick > Runde > Parken), kluge Runde, zum Alarm drehen, Pa… · Einstieg: kopf_may(), kopf_track_blocked(), kopf_game_hand()
- `210_demo.py` – Demo-Modus. · Einstieg: open_source(), scan_sources(), source_add()
- `310_testlaeufe.py` – Testläufe mit Auswertung und Optimierung. · Einstieg: testopt_save(), opt_restore(), opt_apply()
- `370_rueckmeldung_teilen_abschreckung.py` – Rückmeldung, Teilen, Abschreckung, Gegensprechen. · Einstieg: talk_stop(), feedback_send(), brand_image()
- `395_code_pflege.py` – Code-Pflege im Selbsttest – fehlende Übersetzungen (fr / it / rm), alte Einstellungen nur zum Übernehmen (MIGRATE_ONLY). · Einstieg: SELFTEST_EXTRA (jeder Teil hängt seine …_selftest an), i18n_missing()
- `556_tailscale_funnel.py` – Online-Spiel über Tailscale Funnel – nur der Spiel-Pfad /game/ öffentlich im Internet (Freunde ohne Tailscale), eigene Tür nur für /game/, Sperre all… · Einstieg: funnel_on() / funnel_off(), funnel_state(), funnel_check(), funnel_door_start(), ginv_routes() (/api/game_funnel)
- `577_nachlauf_konzept.py` – Nachlauf zum Konzept-Check – ein Wochenbericht, Rückkehr des Handys, Akku-Schwellen zusammen, Auto-Tuner begrenzt. · Einstieg: presence_back_mode(), autotune_clamp(), autotune_base_set(), nachlauf_migrate()
- `583_kopf_auto_einstellungen.py` – Einstellungen «Automatische Kopfbewegung» (Teil 162) für Web und Fenster, Servo-Art (positionell / 360° endlos), Übersichtskamera. · Einstieg: Einträge in TOGGLES / SLIDERS / TEXTS (Kopfbewegung), KOPF_CHOICES, _tcp_583 (TEXT_CHOICE_HOOKS), _kr_tk_refresh() (App…
- `635d_ntfy_themen.py` – ntfy-Pushes nach Themen sortiert (Besitzer 08.12.2026): Alarm (das bisherige Thema), Info, Gerät, Claude – je ein eigenes ntfy-Thema, damit die App s… · Einstieg: ntfy_cat(), ntfy_topic_url(), ntfy_topics_active(), ntfy_topics_routes() (/api/ntfythemen, über sx_routes), NT_CATS, NT…
- `639m_vorfuehrung.py` – Vorführung «Maggie und der Bergkristall» (Besitzer 31.10.2026) – live im Browser: Vollbild-Ansicht /sim/vorfuehrung ohne Bedienelemente (Bild des Sim… · Einstieg: vf_page() (/sim/vorfuehrung), vf_do() (/api/vorfuehrung, nur der Besitzer), _639m_routes() (in ROUTE_HOOKS); Programmte…
- `639t_kopf.py` – der gemeinsame Kopf (ein Baustein für jede Web-Seite, das Pi-Fenster und den Simulator): feste Knöpfe ? · 🔔 · ↻ · DE · ☰ · ⛶ · ▲ · 🛠 in fester Reihen… · Einstieg: _pf_kopf() (in PAGE_FILTERS), KOPF_JS / KOPF_CSS (window.MWK), kopf_web_data(), _kopf_tk() (Fenster), _kopf_view_menu()
- `639zzzzzzzt_tailscale_zert.py` – echtes https-Zertifikat über Tailscale («tailscale cert <name>.ts.net») für die sichere Seite (https), in DATA_DIR (0600), selbst erneuert, Rückfall… · Einstieg: Routen `/api/ts_cert (POST)`
- `639zzzzzzzzw_video_starten.py` – «🎬 Neues Video» – auf der Seite «🎬 Videos von GitHub» ein Video beim Workflow video.yml starten (Reihe Gus / Robi, Thema, Details, Budget), Liste «Be…
- `639zzzzzzzzz_menue_zentral.py` – Menü-Umbau Web (Besitzer 06.12.2026) – alle Einstellungen zentral unter «Einstellungen» (neue Gruppen «Fragen & Assistenten» und «Anzeigen & Tasten»,… · Einstieg: Routen `/api/zentral (POST)`
- `639zzzzzzzzzzr_ruhemodus.py` – «😴 Ruhemodus» eigenständig und einfach erreichbar (Besitzer 06.12.2026, Auftrag ruhemodus-einfach): wählbare Dauer (30 Min., 1 h, 3 h, bis ich es bee… · Einstieg: Routen `/api/rest (POST)`
