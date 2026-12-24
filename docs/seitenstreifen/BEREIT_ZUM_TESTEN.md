# Bereit zum Testen: MoveEye 5.28.0 (Seitenstreifen im Vollbild)

**0. ZUERST alle Regeln lesen:** `CLAUDE.md`, `docs/regeln/`.

- **Stand:** Zweig `wip-528-zusammen`, gebauter Commit `e2491fac` (danach nur diese Datei). Enthält 5.27.0 (real-5270 `3ee4e9ed`) und `wip-528-streifen`.
- **Schon gebaut:** `webcam_bewegung_5_28_0.py` + `moveeye_daten_5_28_0.zip` liegen im Zweig, **nicht neu bauen**.
- **Schon grün im Vorlauf auf GitHub** (5.26.0 + Seitenstreifen, `cbcfc2e9`): alle betroffenen Tests ausser `live_flacker_test.py`.

```
git fetch --depth=20 origin wip-528-zusammen && git worktree add ../test528 FETCH_HEAD && cd ../test528
export MW=$PWD/webcam_bewegung_5_28_0.py
```

## Zuerst
```
python3 werkzeuge/seitenstreifen_test.py --datei "$MW"
python3 werkzeuge/neu_in_test.py --datei "$MW"
python3 werkzeuge/neu_fenster_test.py --datei "$MW" --nur web      # Link «Zum Vollbild ›» -> /?vo=1
python3 werkzeuge/live_flacker_test.py --datei "$MW"               # mehrmals
```

## Bekannt: `live_flacker_test.py`, Fall «quer»
Ganze Seite springt um 36 Punkte, wenn im Kopf eine Zeile Status-Chips dazukommt oder wegfällt (Demo: Personen, Wind, Hinweise).
Nachgemessen auf 5.26.0 ohne Seitenstreifen: Kopf 215 -> 179. Kommt es wieder: Kopfhöhe vor / nach mitmelden, Test nicht abschwächen.

## Alle betroffenen (`betroffen.py --basis 3ee4e9ed --befehle`)
```
python3 werkzeuge/bauen.py --pruefen
python3 werkzeuge/hauptdatei_groesse_test.py --datei "$MW"
python3 werkzeuge/sim_manifest_test.py --datei "$MW"
python3 werkzeuge/versionen.py --test > /dev/null && python3 werkzeuge/versionen_spuren_test.py
python3 werkzeuge/update_uebergang_test.py --nur stand $CI_STRENG
python3 werkzeuge/demo_start_test.py && python3 werkzeuge/host_demo_test.py
python3 werkzeuge/sigterm_test.py --datei "$MW"
python3 werkzeuge/selbsttest_ordner_test.py --datei "$MW"
python3 werkzeuge/landkarte_test.py
python3 werkzeuge/menue_gruppen_test.py --datei "$MW"
python3 werkzeuge/menue_faustregel_test.py --datei "$MW"
python3 werkzeuge/uebergabe_test.py
python3 werkzeuge/geheimnis_scan.py --selbsttest && python3 werkzeuge/geheimnis_scan.py
python3 werkzeuge/ci_auswahl.py --selbsttest && python3 werkzeuge/ci_kurz.py --selbsttest && python3 werkzeuge/betroffen.py --selbsttest
python3 werkzeuge/release_skript_test.py
python3 werkzeuge/nur_v6_test.py --datei "$MW"
python3 werkzeuge/update_uebergang_test.py --nur uebergang
python3 druckstudio/tests/druckstudio_test.py
python3 werkzeuge/kommentar_schluckt_test.py
python3 werkzeuge/stille_fehler_test.py
python3 werkzeuge/web_rauchtest.py --browser
python3 werkzeuge/sprachen_tour_test.py
python3 werkzeuge/rucksack_test.py
python3 werkzeuge/kopf_chip_test.py
python3 werkzeuge/deutsch_luecken_test.py
python3 werkzeuge/ruhige_anzeige_test.py
python3 werkzeuge/erststart_test.py
python3 werkzeuge/favoriten_test.py
python3 werkzeuge/unterwegs_reihenfolge_test.py
python3 werkzeuge/leiste_test.py
python3 werkzeuge/schliessen_test.py
python3 werkzeuge/fenster_test.py
python3 werkzeuge/live_sauber_test.py
python3 werkzeuge/seitenstreifen_test.py
python3 werkzeuge/animation_test.py
python3 werkzeuge/schliessen_alle_test.py
python3 werkzeuge/claude_fuehrer_test.py --datei "$MW" --browser
python3 werkzeuge/ki_test.py --datei "$MW" --browser
python3 werkzeuge/blinki_steuern_test.py --datei "$MW" --browser
python3 werkzeuge/claude_sprache_test.py --datei "$MW" --browser
python3 werkzeuge/claude_werkzeuge_test.py --datei "$MW" --browser
python3 werkzeuge/claude_ordner_test.py --datei "$MW"
python3 werkzeuge/claude_vollbild_test.py --datei "$MW" --browser
python3 werkzeuge/claude_gesicht_test.py --datei "$MW"
python3 werkzeuge/claude_lesen_test.py --datei "$MW"
python3 werkzeuge/claude_rucksack_test.py --datei "$MW" --browser
python3 werkzeuge/controller_pi_test.py --datei "$MW"
python3 werkzeuge/claude_zeigen_test.py --datei "$MW" --browser
python3 werkzeuge/claude_stimme_test.py --datei "$MW"
python3 werkzeuge/claude_vollbild_zurueck_test.py --datei "$MW"
python3 werkzeuge/ps5_quellen_test.py --datei "$MW"
python3 werkzeuge/akku_nacht_test.py
python3 werkzeuge/x1206_test.py --datei "$MW"
python3 werkzeuge/sim_push_ruhe_test.py
python3 werkzeuge/warum_test.py --datei "$MW"
python3 werkzeuge/radio_test.py --datei "$MW" --browser
python3 werkzeuge/blatt_scanner_test.py --datei "$MW" --browser
python3 werkzeuge/claude_nachschlagen_test.py --datei "$MW"
python3 werkzeuge/push_pause_test.py --datei "$MW" --browser
python3 werkzeuge/umzuege_gleich_test.py
python3 werkzeuge/textpaare_gleich_test.py
python3 werkzeuge/tasten_frei_test.py --datei "$MW"
python3 werkzeuge/gaesteseite_v2_test.py --datei "$MW" --browser
python3 werkzeuge/ps5_bruecke_test.py
python3 werkzeuge/videos_holen_test.py --datei "$MW" --browser
python3 werkzeuge/seiten_gleich_test.py
python3 werkzeuge/rollen_gleich_test.py
python3 werkzeuge/sicherheit_karte_test.py
python3 werkzeuge/tote_links_test.py --datei "$MW" --browser
python3 werkzeuge/dateimanager_test.py --browser
python3 werkzeuge/morse_test.py --browser
python3 werkzeuge/funk_test.py --browser
python3 werkzeuge/stego_test.py --browser
python3 werkzeuge/untermenues_wie_radio_test.py --datei "$MW" --runden ganz
python3 werkzeuge/vnc_bildschirm_test.py --datei "$MW"
python3 werkzeuge/ansichten_test.py
python3 werkzeuge/kamerawahl_test.py
python3 werkzeuge/live_flacker_test.py
python3 werkzeuge/lupe_test.py --browser
python3 werkzeuge/sim_kamera_zurueck_test.py
python3 werkzeuge/testversion_test.py --datei "$MW" --browser --bilder /tmp/testversion_bilder
python3 werkzeuge/zeitfenster_test.py
python3 werkzeuge/wasdas_zoom_test.py
python3 werkzeuge/gaeste_licht_test.py --browser
python3 -W ignore werkzeuge/karten_test.py
python3 -W ignore werkzeuge/touren_test.py
python3 -W ignore werkzeuge/swisstopo_karte_test.py
python3 -W ignore werkzeuge/orte_test.py
python3 -W ignore werkzeuge/bergkarte_test.py
python3 -W ignore werkzeuge/versteck_test.py --datei "$MW"
python3 -W ignore werkzeuge/karte_flug_test.py
python3 werkzeuge/untermenues_wie_radio_test.py --datei "$MW" --runden unten
python3 werkzeuge/tausch_test.py --browser
python3 werkzeuge/almanach_test.py --browser
python3 werkzeuge/almanach_vorlesen_test.py --browser
python3 werkzeuge/bioclip_test.py --browser
python3 werkzeuge/packlisten_test.py --browser
python3 werkzeuge/sim_intern_test.py
python3 werkzeuge/sim_wahl_test.py
python3 werkzeuge/piper_test.py --browser
python3 werkzeuge/werkstatt_html.py --aus /tmp/werkstatt --test --bilder /tmp/werkstatt && ls -la /tmp/werkstatt
python3 werkzeuge/werkstatt_v6_test.py --datei "$MW" --bilder /tmp/werkstatt_v6
python3 werkzeuge/werkstatt_solo_test.py --datei "$MW" --bilder /tmp/werkstatt_solo
python3 werkzeuge/bausatz.py --sprachen de --unsigniert --aus /tmp/bausatz && ls -la /tmp/bausatz
python3 werkzeuge/rucksack_smb_test.py --e2e
python3 werkzeuge/rucksack_io_test.py --browser
python3 werkzeuge/host_demo_test.py --lauf --browser --sim-aus --ohne-statisch
python3 werkzeuge/panorama_test.py --browser
python3 werkzeuge/vorlesen_test.py --datei "$MW" --browser
python3 werkzeuge/ruhig_zeigen_test.py --datei "$MW"
python3 werkzeuge/seiten_tempo_test.py --datei "$MW"
python3 werkzeuge/ueber_moveeye_test.py --datei "$MW"
python3 werkzeuge/neu_in_test.py --datei "$MW"
python3 werkzeuge/sim_web_speicher_test.py --browser
python3 werkzeuge/maggie_fein_test.py
python3 werkzeuge/spiele_test.py --ohne wasnun --teil 1/2
python3 werkzeuge/spiele_test.py --kacheln-https
python3 werkzeuge/fertigspiele_test.py
python3 werkzeuge/fotaq_iostest.py --datei "$MW"
python3 werkzeuge/spiele_test.py --ohne wasnun --teil 2/2
python3 werkzeuge/spiele_test.py --nur wasnun
python3 werkzeuge/schach_fern_test.py
python3 werkzeuge/smalltv_test.py --sim "$SIM" --datei "$MW"
python3 werkzeuge/hospiz_test.py --sim "$SIM" --datei "$SIM_HOSPIZ"
python3 werkzeuge/web_moveeye_test.py --godot "$GODOT_BIN"
python3 werkzeuge/folge_mir_sim_test.py --sim "$SIM" --datei "$MW"
python3 werkzeuge/gaeste_licht_test.py --nur-sim --sim env
python3 werkzeuge/uebergabe_test.py --nur S1 --netz
python3 werkzeuge/sim_linien_test.py --datei "$MW" --browser
cd simulator3d && godot --headless --path . --quit-after 30
cd simulator3d && godot --headless --path . -s ../werkzeuge/anim_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/b3d_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/baeume_gfx_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/bauen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/bergkarte_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/bergtal_morgen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/boden_streu_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/camping_schoen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/camping_schoen_welten_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/cpu_titel_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/ei_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_camp_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_extras_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_figur_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_flackern_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_hund_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/erkunden_sachen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/fehler_qr_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/fenster_dock_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/figur_ik_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/figur_immer_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/figur_kopf_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/figuren_matt_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/folge_mir_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/gaeste_spot_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/gehaeuse_ebene_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/gelenke_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/geraet_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/geraet_v7_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/grafik_natur_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/grossvater_web_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/hoehle_labor_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/hospiz_spiel_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/hospiz_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/hp_kiosk_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/k6_welt_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/kit_bellen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/kopf_selbst_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/legende_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/maggie_spiel_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/maggie_zaun_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/mover_fahrwerk_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/pad_ps5_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/privatplatz_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/ps5_bruecke_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/roboter23_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/roboter_wagen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sicherung_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_anhang_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_drei_wuensche_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_einst_karten_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_fenster_handy_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_mini_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_servo_typ_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_sprache_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sim_stil_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sparmodus_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/spiel_kamera_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/spielton_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/story_figuren_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/story_karten_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/tasten_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/testkanal_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/trailer_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/tunnel_anzeige_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/ui_gemeinsam_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/versionshinweis_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_haube_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_klappen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_klebehalter_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_kopf_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_mehrfach_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_solo_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_unterlagen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_v6_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_v7_test.gd
```

## Worauf achten
- Neu im Vollbild: `viewport-fit=cover` (nur solange das Vollbild offen ist) und `#ss` in `#vcard .vwrap`. Kamera-Kacheln
  (`#kw-row`, `#v3-mini`) stehen im Vollbild auf dem Bild statt im Streifen; die Karte «Platz einrichten» (`#pl-offer`) wartet, bis das Vollbild zu ist.
- `window.mwFav` hat neu `catalog` und `find` (639zzzi). In 530 nur eine Zeile: Meldung «Schutz aus» statt «Wachsam» beim Ausschalten.
- Neue Adresse `GET /api/voll/wetter` (auch «Nur ansehen»), darum `rollen_gleich` / `routen_gleich` ansehen (hier grün).
- Rot nie durch Abschwächen beheben, sondern melden. Vergleich bei Verdacht: derselbe Test auf 3ee4e9ed.
