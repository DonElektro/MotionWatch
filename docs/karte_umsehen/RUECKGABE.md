STATUS: BEREIT ZUR ÜBERNAHME

Stand 23.12.2026, 18:38. Commit mit dem ganzen Code: 659522f (danach nur noch diese Datei). Grundlage: `wip-karte-flug` (ac4f71f) mit `real-5260`. **5.27.0 ist noch
nicht eingemischt** (war noch nicht veröffentlicht): beim Zusammenführen `werkzeuge/landkarte.py` laufen lassen (`LANDKARTE.md`, `quelle/THEMEN.md`).

**Freigaben des Besitzers im Karten-Chat:** 17:34 «Genau so habe ich mir das vorgestellt» · Codewort 17:35 für Sonnenstand, Tagesbahn, Mond, Pfeil am Rand,
«Ausrichten» und Horizont «frei» · 17:48 zum zweiten Probestück «Passt alles soweit du darfst weitermachen».

**Gebaut**
- Neuer Teil `quelle/639zzzzzzj_karte_umsehen.py`: `UM_JS` (`window.KU`: `start`, `ende`, `schau`, `sonne`, `mond`), Knopf «Umsehen» auf der 3D-Karte (auch im
  Vollbild), Anleitung und Texte in 5 Sprachen, Selbsttest. `GET /karte/namen/<key>.json`: Gipfel und Orte der ganzen Karte, einmal gerechnet, Rechte wie die Karte.
- Der Standort bleibt im Browser: keine Anfrage enthält ihn (Test prüft es). Sensor, Standort und wacher Bildschirm enden bei × und im Hintergrund.
- `639zzzzzzh`: `KQ.hoeheFeld()` wird mitbenutzt, nichts daran geändert.
- Neuer Test `werkzeuge/karte_umsehen_test.py` (Gruppe daten-2).

**Anders als im Auftrag (dem Besitzer gemeldet und bestätigt)**
- Der Blick endet nicht am Horizont, er geht bis fast senkrecht nach oben (nötig für Sonne und Mond).
- Überhöhung hier 1.0 statt 1.3, sonst stimmen die Winkel nicht mit draussen überein. Nach × gilt wieder 1.3.

**Nur auf der Schweizer Karte**, nicht im Bergtal (erfundenes Tal, dort hat niemand einen Standort).

**Eintrag für `neu_punkte` → `moveeye` → `5.29.0`** (hier gibt es die Liste noch nicht):
```json
{"punkte": [{"id": "umsehen", "ziel": {"seite": "/karte?welt=ch&umsehen=1"},
  "name": {"de": "Umsehen mit dem Handy", "en": "Look around with the phone", "fr": "Regarder autour avec le téléphone", "it": "Guardarsi intorno con il telefono", "rm": "Guardar enturn cun il telefonin"},
  "text": {"de": "Auf der 3D-Karte «Umsehen» tippen, dann das Handy drehen und neigen: Gipfel, Kompass, Sonne und Mond.", "en": "Tap “Look around” on the 3D map, then turn and tilt the phone: peaks, compass, sun and moon.", "fr": "Toucher « Regarder autour » sur la carte 3D, puis tourner et incliner le téléphone : sommets, boussole, soleil et lune.", "it": "Toccare «Guardarsi intorno» sulla mappa 3D, poi girare e inclinare il telefono: cime, bussola, sole e luna.", "rm": "Tutgar «Guardar enturn» sin la charta 3D, lura volver ed inclinar il telefonin: pizs, busla, sulegl e glina."},
  "link": {"de": "Zur Karte ›", "en": "To the map ›", "fr": "Vers la carte ›", "it": "Alla mappa ›", "rm": "Tar la charta ›"}}]}
```

**Geprüft (alle grün):** Selbsttest, karte_umsehen, karte_flug, karte_menue, karte_3d, karte_hoehe, karte_vollbild, karten, touren, bergkarte, swisstopo_karte,
wildcamp, orte, trinkwasser, landkarte, ui_bausteine, tote_links, schliessen, deutsch_luecken, kommentar_schluckt, stille_fehler, rollen_gleich, seiten_gleich,
textpaare_gleich, umzuege_gleich, panorama. Sonne auf 0,02° und Mond auf 0,1° gegen das Programm «ephem» gerechnet (400 Zeitpunkte).

**Bekannt**
- Kompass-Fehler des Handys (Metall, Auto) bleiben, bis man ausrichtet. Fest eingerechnet ist die Missweisung der Schweiz von 3,3°.
- Bewegungssensor und Standort nur über https / Tailscale, sonst Hinweis; mit dem Finger geht es auch ohne.
- iPhone quer: Die Seite endet an der Aussparung (kein `viewport-fit=cover`).

**Nicht geprüft:** Raspberry Pi, echter Standort am Handy (das Probestück hatte einen festen Punkt), volles CI, Grösse der gebauten Datei.

**So testest du**
1. Mehr › Karte, Ebenen-Knopf, «3D», dann «Umsehen». Bewegungssensor und Standort erlauben.
2. Handy drehen und neigen, rechts die Höhe verstellen, mit zwei Fingern zoomen.
3. «Ausrichten»: Handy auf Sonne oder Mond richten, seitlich schieben, bis sie im Ring stehen, «Stimmt».
4. × tippen: Die Karte ist wieder wie vorher.
