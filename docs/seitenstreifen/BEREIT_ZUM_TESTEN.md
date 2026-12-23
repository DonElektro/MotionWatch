# Bereit zum Testen: Seitenstreifen im Vollbild (für 5.28.0)

- **Stand:** Zweig `wip-528-streifen`, Code-Commit `2591aabc` (danach nur diese Datei). Grundlage: 5.26.0 (75bbca66).
- **Eigener Test:** `werkzeuge/seitenstreifen_test.py` (rund 4–5 Min.; `--bilder ORDNER`, `--nur quer,ordnen,fenster,heikel,lagen,rollen,sprachen`).

## So wird gebaut
Die gebaute Datei ist absichtlich **nicht** im Zweig (keine neue Nummer vergeben). In einer Kopie, nicht im Arbeitsordner:
```
git fetch --depth=20 origin wip-528-streifen && git worktree add ../test528 FETCH_HEAD   # oder eigener Klon
cd ../test528 && python3 werkzeuge/bauen.py        # baut 5.26.0 neu (noch nicht in versions.json): rund 2 Min., ~900 MB
export MW=$PWD/webcam_bewegung_5_26_0.py
```
Gebaute Datei, ZIP, `LANDKARTE.md`, `quelle/THEMEN.md` nicht in diesen Zweig committen.

## Zuerst (am nächsten dran)
```
python3 werkzeuge/seitenstreifen_test.py --datei "$MW"
python3 werkzeuge/live_sauber_test.py
python3 werkzeuge/lupe_test.py --browser
python3 werkzeuge/favoriten_test.py
python3 werkzeuge/ruhige_anzeige_test.py
python3 werkzeuge/joystick_klappen_test.py
python3 werkzeuge/kamerawahl_test.py
python3 werkzeuge/animation_test.py
python3 werkzeuge/radio_test.py --datei "$MW" --browser
python3 werkzeuge/landkarte_test.py               # hier an einem Zeitlimit von 200 s abgebrochen, Ausgabe endete mit «Landkarte: OK»
```

## Alle betroffenen (`betroffen.py --basis 1bf43e29 --befehle`)
```
python3 werkzeuge/bauen.py --pruefen
python3 werkzeuge/demo_start_test.py && python3 werkzeuge/host_demo_test.py
python3 werkzeuge/landkarte_test.py
python3 werkzeuge/menue_gruppen_test.py --datei "$MW"
python3 werkzeuge/uebergabe_test.py
python3 werkzeuge/geheimnis_scan.py --selbsttest && python3 werkzeuge/geheimnis_scan.py
python3 werkzeuge/ci_auswahl.py --selbsttest && python3 werkzeuge/ci_kurz.py --selbsttest && python3 werkzeuge/betroffen.py --selbsttest
python3 druckstudio/tests/druckstudio_test.py
python3 werkzeuge/kommentar_schluckt_test.py
python3 werkzeuge/stille_fehler_test.py
python3 werkzeuge/web_rauchtest.py --browser
python3 werkzeuge/sprachen_tour_test.py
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
python3 werkzeuge/claude_vollbild_test.py --datei "$MW" --browser
python3 werkzeuge/claude_gesicht_test.py --datei "$MW"
python3 werkzeuge/controller_pi_test.py --datei "$MW"
python3 werkzeuge/claude_stimme_test.py --datei "$MW"
python3 werkzeuge/claude_vollbild_zurueck_test.py --datei "$MW"
python3 werkzeuge/akku_nacht_test.py
python3 werkzeuge/x1206_test.py --datei "$MW"
python3 werkzeuge/warum_test.py --datei "$MW"
python3 werkzeuge/radio_test.py --datei "$MW" --browser
python3 werkzeuge/blatt_scanner_test.py --datei "$MW" --browser
python3 werkzeuge/push_pause_test.py --datei "$MW" --browser
python3 werkzeuge/umzuege_gleich_test.py
python3 werkzeuge/textpaare_gleich_test.py
python3 werkzeuge/tasten_frei_test.py --datei "$MW"
python3 werkzeuge/gaesteseite_v2_test.py --datei "$MW" --browser
python3 werkzeuge/seiten_gleich_test.py
python3 werkzeuge/rollen_gleich_test.py
python3 werkzeuge/sicherheit_karte_test.py
python3 werkzeuge/tote_links_test.py --datei "$MW" --browser
python3 werkzeuge/dateimanager_test.py --browser
python3 werkzeuge/morse_test.py --browser
python3 werkzeuge/funk_test.py --browser
python3 werkzeuge/untermenues_wie_radio_test.py --datei "$MW" --runden ganz
python3 werkzeuge/vnc_bildschirm_test.py --datei "$MW"
python3 werkzeuge/ansichten_test.py
python3 werkzeuge/kamerawahl_test.py
python3 werkzeuge/live_flacker_test.py
python3 werkzeuge/lupe_test.py --browser
python3 werkzeuge/zeitfenster_test.py
python3 werkzeuge/wasdas_zoom_test.py
python3 werkzeuge/gaeste_licht_test.py --browser
python3 -W ignore werkzeuge/karten_test.py
python3 -W ignore werkzeuge/touren_test.py
python3 -W ignore werkzeuge/swisstopo_karte_test.py
python3 -W ignore werkzeuge/orte_test.py
python3 werkzeuge/untermenues_wie_radio_test.py --datei "$MW" --runden unten
python3 werkzeuge/tausch_test.py --browser
python3 werkzeuge/bioclip_test.py --browser
python3 werkzeuge/packlisten_test.py --browser
python3 werkzeuge/werkstatt_v6_test.py --datei "$MW" --bilder /tmp/werkstatt_v6
python3 werkzeuge/werkstatt_solo_test.py --datei "$MW" --bilder /tmp/werkstatt_solo
python3 werkzeuge/rucksack_io_test.py --browser
python3 werkzeuge/host_demo_test.py --lauf --browser --sim-aus --ohne-statisch
python3 werkzeuge/vorlesen_test.py --datei "$MW" --browser
python3 werkzeuge/ruhig_zeigen_test.py --datei "$MW"
python3 werkzeuge/seiten_tempo_test.py --datei "$MW"
python3 werkzeuge/spiele_test.py --ohne wasnun --teil 1/2
python3 werkzeuge/spiele_test.py --kacheln-https
python3 werkzeuge/fertigspiele_test.py
python3 werkzeuge/fotaq_iostest.py --datei "$MW"
python3 werkzeuge/spiele_test.py --ohne wasnun --teil 2/2
python3 werkzeuge/spiele_test.py --nur wasnun
python3 werkzeuge/schach_fern_test.py
python3 werkzeuge/gaeste_licht_test.py --nur-sim --sim env
python3 werkzeuge/uebergabe_test.py --nur S1 --netz
cd simulator3d && godot --headless --path . -s ../werkzeuge/anim_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/ei_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/gelenke_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/kit_bellen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/roboter23_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/roboter_wagen_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/sparmodus_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/spielton_test.gd
cd simulator3d && godot --headless --path . -s ../werkzeuge/werkstatt_kopf_test.gd
```

## Worauf achten
- Neu im Vollbild: `viewport-fit=cover` (nur solange das Vollbild offen ist) und `#ss` in `#vcard .vwrap`. Kamera-Kacheln
  (`#kw-row`, `#v3-mini`) stehen im Vollbild auf dem Bild statt im Streifen; die Karte «Platz einrichten» (`#pl-offer`) wartet, bis das Vollbild zu ist.
- `window.mwFav` hat neu `catalog` und `find` (639zzzi). In 530 nur eine Zeile: Meldung «Schutz aus» statt «Wachsam» beim Ausschalten.
- Neue Adresse `GET /api/voll/wetter` (auch «Nur ansehen»), darum `rollen_gleich` / `routen_gleich` ansehen (hier grün).
- Rot nie durch Abschwächen beheben, sondern melden. Vergleich bei Verdacht: derselbe Test auf 75bbca66.
