STATUS: BEREIT ZUR ÜBERNAHME

Stand 23.12.2026, 12:20. Commit mit dem ganzen Code: 3482cb2 (danach nur noch diese Datei).
Bergtal und 3D: vom Besitzer am Bild freigegeben, 12:20 («Ja» im Karten-Chat).

**Freigabe des Besitzers (Codewort 11:29, zu den Bildern von 11:27):** die ursprünglichen 7 Farben der Skizze, hell und dunkel gleich; die Skala passt sich
dem sichtbaren Gelände an, mit glatten Zahlen (ersetzt «feste Skala» vom Morgen); Linien im hellen Aussehen etwas dicker; danach Bergtal, 3D, Vollbild,
«Klassisch», Tests.

**Gebaut**
- Neuer Teil `quelle/639zzzzzzh_karte_hoehe.py`: Schnittstelle wie abgemacht (`pref/setPref "hoehe"`, `hoeheArt/setHoeheArt`, `hoeheDa`, Ereignis
  `kq-ansicht`, Schweiz und Bergtal gleich), Farblinien, Fläche, Skala, Höhe beim Antippen, 5 Sprachen, Anleitung.
- `639zzq`: Relief-Kachel mit `?f=1` liefert bei fehlender Kachel 0 m (die leere Antwort liess Nachbarkacheln unfertig). `639zzzzzt`: drei Haken fürs
  Bergtal. `639zzzzzw`: Schutzgebiete in «Höhe» grau gestrichelt.
- `mw-kq-style`, `mw-kq-hoehe`, `mw-kq-3d` neu in `WEB_UI_LOCAL` (Wahl pro Gerät).
- Neuer Test `werkzeuge/karte_hoehe_test.py` (Gruppe daten-2), geht mit und ohne Ebenen-Menü.

**Geprüft**
- Selbsttest; karte_hoehe, karten, karte_3d, karte_vollbild, bergkarte, swisstopo_karte, wildcamp, touren, orte, karten_mehr, trinkwasser, tote_links, schliessen, landkarte: grün.
- Probeweise mit `wip-526-kartenmenue` (52f2c3f) zusammengeführt: karte_menue_test und karte_hoehe_test grün, Bilder mit echten Kartendaten angesehen
  (Handy, quer, PC, Vollbild, hell / dunkel, Apple / Klassisch). Konflikte nur in `LANDKARTE.md` und `quelle/THEMEN.md`: `werkzeuge/landkarte.py` laufen lassen.

**Bekannt**
- `stil_apple_test`: hier rot («/karte bleibt klassisch»), das ist die Basis; auf `wip-526-kartenmenue` ist die Prüfung schon berichtigt.
- Auf spitzen Gipfeln zeigt das Antippen rund 10 m zu wenig (Relief mit 10 m Raster).
- Rot-Grün-Sehschwäche: Gelb, Orange und Grün liegen nahe beieinander (gerechnet); dafür gibt es die Zahl beim Antippen und an den Linien.
- `wip-525` ist weiter (neue Zweige), hier nicht eingemischt.

**Nicht geprüft:** echtes Handy (Tempo der «Fläche», 3D), Raspberry Pi, volles CI, gebaute Datei mit neuer Nummer (Grösse).

**So testest du**
1. Mehr › Karte, Ebenen-Knopf oben links, «Höhe» wählen.
2. «Linien» und «Fläche» umschalten, dann hinein- und hinauszoomen: Die Zahlen unten ändern sich mit dem Gelände.
3. Irgendwo antippen: Oben links steht die Höhe mit ihrer Farbe.
4. Auf «Bergtal» wechseln und «3D» einschalten.
