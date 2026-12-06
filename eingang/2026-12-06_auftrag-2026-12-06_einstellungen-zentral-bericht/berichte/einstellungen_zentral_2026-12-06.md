# Einstellungen zentral – Bericht (06.12.2026)

Nur gelesen, nichts im Programm geändert. Grundlage: `quelle/`, `simulator3d/scripts/`, Menü-Bericht vom 06.12. (Commit 183cfab).
Gruppen-Namen unten = Web-Gruppen nach dem Menü-Bericht (mit «System & Updates» statt «Daten & Updates»). E = Einfach, X = Experte.

## 1. Einstellungen ausserhalb von «Einstellungen»

| Einstellung | wo heute | Vorschlag | E/X | Grund |
|---|---|---|---|---|
| Blinki: Vorlesen (`blinki_speak`), Auslöser fragt «Frag MoveEye/Plaudern» (`blinki_listen_mode`), Klatschen/Taste (`blinki_clap`, `blinki_btn`) | Mehr › Blinki fragen › «⚙️ Blinki einstellen» (`/api/ki/set`) | neu **«Fragen & Assistenten» › Blinki** | E | Hauptbeispiel des Besitzers |
| Blinki: Kerne (`blinki_threads`), Cloud (an, Format, Adresse, Modell, Schlüssel), Cloud-Spracherkennung (`blinki_cloud_stt`) | dito | Fragen & Assistenten › **Cloud & Modell** | X | Cloud gilt auch für «Chatten mit Claude» und den Führer → ein Ort |
| Blinki steuern: Rechte pro Aktion, Bestätigungssatz, Gesprächsende (`blinki_rights`, `blinki_confirm`, `blinki_ses_idle`, `blinki_tools_*`) | Seite `/blinki/steuern` | Fragen & Assistenten › Blinki › «Steuern» | X | nur Admin; Sicherheits-Einstellung, gehört gesammelt |
| Claude-Werkzeuge: Dateien, Code, Internet (+ Sperrliste), Gedächtnis, Infos, Kamera, Aufnahmen, Erinnerungen, Radio, Steuern (`claude_*_on`, `claude_files_mb`, `claude_web_max` …) | `/claude` › «⚙️ Werkzeuge» (`/api/claude/tools`) | Fragen & Assistenten › **Claude** | X | heute nur im Chat sichtbar |
| Claude: Sprech-Pause (`claude_voice_idle`) | `/claude` (`/api/claude/voice`) | Fragen & Assistenten › Claude | X | dito |
| Cloud-Budget, Kurs CHF, Preise (`cloud_budget_*`, `cloud_chf_rate`, `cloud_prices`, `cloud_ws_usd`, `cloud_cx_usd`) | `/claude/kosten` | Fragen & Assistenten › Cloud & Modell › «Kosten» | X | gilt für Blinki + Claude; Kostenansicht selbst bleibt |
| Homepage: Adresse, automatisch, Startseite, Funk/Sim mit hochladen, Upload-Schlüssel (`hp_*`) | Mehr › 🌐 Homepage | System & Updates › Homepage | X | Admin-Einrichtung, kein Werkzeug |
| Homepage (Host) (`hs_*`) | Mehr › 🔄 Homepage (Host) | System & Updates › Homepage | X | dito |
| Morse: Dauer, Tempo, Ausgänge, Relais, Empfang/Push/Ansage (`morse_minutes`, `morse_wpm`, `morse_outs`, `morse_ssr`, `morse_rx*`) | Mehr › Morse-Modus | Licht & Ton › **Morse & Funk** | X | Vorgaben, nicht das Senden selbst |
| Eigenes Protokoll / Mehrton: Schlüssel, Format, Töne, Fehlerkorrektur (`morse_key`, `morse_fmt`, `morse_fa/fb`, `morse_mf_*`) | Morse-Seite / Funkgerät | dito | X | Schlüssel nur Admin |
| Radio: Lautstärke, Senderliste (`radio_volume`, `radio_stations`) | Mehr › Radio | Licht & Ton › Lautsprecher (nur Lautstärke) | E | Senderliste = Inhalt, bleibt beim Radio |
| Nacht-Testlauf automatisch: an, Stunde, Tag, Vorgaben (`nacht_auto_*`, `nacht_opts`) | Simulator › `/nacht` | Sektion «Simulator» (siehe Frage 1) | X | heute nur auf der Nacht-Seite |
| Sektion «Simulator» + Kachel-Schalter (`train_night_on`, `rover_alarm`, `fa_learn_auto`, `rehearsal_on_arm`, `weekcheck_on`) | Web: Simulator-Seite `#c-simset` und Kacheln (bewusst seit 2.98.14); Fenster: `TK_SIM_GROUPS` | Zeile «Simulator» in Einstellungen, die dieselbe Sektion zeigt | X | heute nur dort, wo man sie nicht sucht |
| Funnel-Höchstdauer (`game_funnel_hours`) | Spiel-Einladung (Web + Fenster `_tk_funnel_row`) | Netz & Zugang › Fernzugriff | X | Netz-Thema |
| Schutz-Gruppen: Push, Abschreckung, Aufnahme, Nachtbericht, Diebstahl, Referenz-Scan, Sicherung, Zeitplan, Nachtzeit, Anwesenheit, Zonen, Camping/Schutz | Reiter **Schutz** (Web `GROUPS` tab protect, Fenster `TK_GROUP_TAB`) | bleiben (Frage 2) oder Gruppe «Schutz & Alarm» unter Einstellungen | E | grösster Brocken; im Schutz-Reiter gut auffindbar |

## 2. Bleibt bewusst am Ort (dort Link «⚙ Einstellungen» vorschlagen)

- **Aktionen / Zustände:** Push-Pause (Glocke), Morse senden, Radio spielen, Tour starten (`wandern_kams` = Auswahl beim Start), Transportmodus, Gehtest, Werkseinstellungen, Updates jetzt. Das sind keine Einstellungen.
- **Assistenten, die Einstellungen schreiben:** Platz einrichten, Blickwinkel (`cam_fov`, `cam_head`, `cam_height`), Servo-Grenzen lernen, Kopplung GoPro (`gopro_devs`). Ergebnis ist zentral sichtbar.
- **Persönliches pro Benutzer/Browser:** Favoriten (`ui_fav`), Meine Ansicht (`ui_ansicht`), Live-«Ansicht» im Fenster (581), Zuklapp-Zustand von Karten.
- **Inhalte:** Senderliste Radio, Spiel-Einladungen, Rucksack-Dateien, Claude-Gespräche, Kosten-Übersicht.
- **Link vorschlagen** auf: /blinki, /blinki/steuern, /claude, /claude/kosten, Homepage, Morse, Radio, /nacht, Simulator-Seite.

## 3. Doppelt (gleicher Wert an zwei Orten)

- `refscan_every`: Werkzeug-Seite (`rsSet`, 460) **und** Schutz › Referenz-Scan.
- `qrk_on` (QR-Karten-Seite, 639zzp), `mk_on` (Markier-Karte, 639zzzzm), `zf_mask_top` (Zeitfenster, 639zzzz), `browser_alarm` (Push-Karten, 531a): je eigene Seite **und** zentrale Sektion.
- `radio_volume`: Radio-Seite und Claude-Werkzeug «Radio» (639zzzzk_claude_zzz_steuern).
- Cloud-Zugang: nur in Blinki einstellbar, aber auch von Claude-Chat und Führer genutzt (eine Stelle, falscher Ort).
- Aus dem Menü-Bericht weiter offen: Aufnahme (Kamera & Kopf + Bei Alarm), Gehtest dreimal, Updates im Simulator dreimal (Mehr, System, Entwickler).
- Doppelt ist ok, wenn beide Stellen denselben Schlüssel über `/api/set` schreiben (ist so) – nur verwirrend, kein Datenfehler.

## 4. Abweichungen Web ↔ Fenster ↔ Simulator

- **Blinki-Einstellungen gibt es nur im Web.** Das Fenster (`_blinki_tk_win`) hat nur Fragen, keine Einstellungen; «Steuern» ist `BLINKI_WEB_ONLY`. Claude öffnet im Fenster nur den Browser. Simulator: keine.
- **Fenster** hat noch die alten 10 + Entwickler-Gruppen (`TK_GROUPS`, 639c) – Web die Mehr-Stil-Gruppen (639zzzg). Videos holen und Entwickler-Kopie stehen im Fenster unter «System», im Web unter «Darstellung & Sprache».
- **Simulator:** Hell/Dunkel/Rotlicht in **Mehr** (mehr.gd `theme`), im Web unter Einstellungen › Darstellung. Entwickler-Schalter im Fenster «Mehr › Entwickler» (devwin), nicht im Einstellungs-Panel.
- Sektion «Simulator»: Web auf der Simulator-Seite, Fenster in eigener Gruppe `TK_SIM_GROUPS`, Simulator in seinem Panel.

## 5. Passt es zum Menü-Bericht?

- **Ja:** «System & Updates» nimmt Homepage, Videos holen, Entwickler-Kopie, Claude Code einrichten, Gerät & Hilfe auf (Menü-Bericht Idee 1).
- **Teilweise:** «Fragen & Assistenten» ist dort eine **Mehr**-Gruppe (Benutzen). Vorschlag: gleicher Name auch als **Einstellungs**-Gruppe (Einstellen) – Mehr zeigt Blinki/Claude, Einstellungen deren Werte. Der Führer (`fuehrer_on`, `fuehrer_model`, heute «Gerät & Hilfe») gehört dann auch dorthin.
- **Nicht:** Der Menü-Bericht lässt den Schutz-Reiter und die Simulator-Seite unangetastet; «alles zentral» würde beides berühren (Fragen 1, 2).

## 6. Grobe Schätzung

- **Web: mittel.** Blinki/Claude/Kosten/Homepage/Morse-Werte als Schema-Sektionen (TOGGLES/SLIDERS/TEXTS, Admin-only über `USER_SETTINGS_DENY`) + eigene Karte für Geheimnisse (Schlüssel dürfen nicht ins Schema/`/api/state`). Neue Zeilen in MS_TEXT_JS, Texte in 5 Sprachen, Links an den alten Orten. Die Literal-Teile (ZIP) beachten.
- **Fenster: gross.** TK_GROUPS erst auf die Web-Gruppen bringen (Menü-Bericht), dazu die Blinki/Claude-Einstellungen im Fenster ganz neu (gibt es heute nicht).
- **Simulator: klein.** Hell/Dunkel nach System › Grafik, Updates nur einmal; Blinki/Claude nicht betroffen.

## Fragen an Elektro

1. Sektion «Simulator» (seit 2.98.14 bewusst auf der Simulator-Seite): zusätzlich als Zeile unter Einstellungen zeigen oder ganz dorthin zurück?
2. Schutz-Reiter: bleiben seine Einstellungen dort (Vorschlag) oder gehören sie auch unter «Einstellungen»?
3. «Fragen & Assistenten» als Name für beides (Mehr und Einstellungen) – oder unter Einstellungen «Blinki & Claude»?

## Angeschaut

`020_einstellungen`, `530_web_hauptseite` (GROUPS), `639zzzg_mehr_stil` (pages), `570_fenster` + `639c_menu_struktur` (TK_GROUPS, TK_SIM_GROUPS, TK_INSIDE), `470_web_simulatorseite` (simset), `460_web_werkzeugseite`, alle `639zzzzk_blinki_*` / `639zzzzk_claude_*` (Schlüssel, Routen, Tk), `639zzzh_homepage`, `639zzzzw_hp_selbst`, `639zzz_morse`, `639zzzf_funk`, `639zzzi_mehrton`, `639zzzzd_radio`, `579b_nacht_testlauf`, `556_tailscale_funnel`, `639zzzzp_push_pause`, `639zzzzzzzzv_videos_holen`, `639zzzzzzzt_entwickler_kopie`/`_pi_claude`, `639zzzo_apple_home`, `639zzzn_rucksack_netz`, `639zzzw_glutwaechter`, `639zzzzy_hotspot_bevorzugen`, `639zzzt_transportmodus`, `581`/`599c` (Fenster), Aufrufe von `/api/set` ausserhalb der Einstellungsseite; Simulator `mehr.gd` (ITEMS), `main.gd` (GROUPS). Nicht im Browser geprüft; Spiele, Rucksack-Seite und Karte nur grob (keine eigenen CFG-Einstellungen gefunden ausser den genannten).
