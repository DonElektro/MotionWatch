STATUS: BEREIT ZUR ÜBERNAHME

Stand 23.12.2026, 16:23. Commit mit dem ganzen Code: ca5c578 (danach nur noch diese Datei). Grundlage: `real-5260` (5.26.0) ist ohne Konflikte eingemischt.

**Freigabe des Besitzers (Codewort 15:11, nach dem Probestück auf seinem Handy):** Flug wie gezeigt; Schutzgebiete während des Flugs ausgeblendet; Orte, Gipfel,
Hütten beim Vorbeiflug; Rest gemäss Auftrag.

**Gebaut**
- Neuer Teil `quelle/639zzzzzzi_karte_flug.py`: `kf_tour()` (Pausen, GPS-Ausreisser und Zittern heraus, Tempo, Farbskala, Namen am Weg), `FLUG_JS`
  (`window.KF`: `knopf`, `start`, `ende`, `zu(0…1)`), 5 Sprachen, Anleitung, Selbsttest. Schweiz und Bergtal; ohne Topo-Karte die 25-m-Höhen.
- `639zzx`: Uhrzeiten aus GPX / KML bleiben als Sekunden seit dem Start in der Tour (`zt`), `GET /api/touren?id=…&flug=1`, Knopf «▶ Tour abspielen»,
  `/karte?touren=1` springt zum Kasten «Touren».
- `639zzzzzz`: `K3.gelaende(v)`. `639zzzzzzh`: `KQ.hoeheFeld()`, `KQ.hoeheDrin()`.
- Neuer Test `werkzeuge/karte_flug_test.py` (Gruppe daten-2). Er steht noch nicht in einem ganzen CI-Lauf.

**Link für «Neu in dieser Version»:** `/karte?touren=1` – «Touren auf der 3D-Karte abspielen: Tour antippen, dann ▶ Tour abspielen.»

**Geprüft (alle grün, auf der zusammengeführten Fassung):** Selbsttest, karte_flug, touren, karte_menue, karte_3d, karte_hoehe, karten, karte_vollbild, bergkarte,
swisstopo_karte, wildcamp, orte, trinkwasser, landkarte, ui_bausteine, tote_links, schliessen. Bilder mit echten Kartendaten und erfundener Tour angesehen:
Handy hell / dunkel, quer im Vollbild mit «Klassisch».

**Bekannt**
- Früher importierte Touren haben keine Uhrzeiten: rot, bis die Datei neu importiert ist. Der Export (GPX / KML) enthält weiterhin keine Uhrzeiten.
- Hütten stehen nur in der Kartenstufe 15; bei sehr langen Touren werden höchstens 400 Kacheln danach durchsucht.
- Namen erscheinen nur, wenn der Ort im Bild und nicht hinter einem Berg ist; im Hochformat sind das weniger als quer.
- Tempo der Anzeige: hier ohne Grafikchip rund 6 Bilder/s, das sagt nichts über Handys. Ist ein Gerät langsam, zeichnet der Flug mit weniger Bildpunkten.

**Nicht geprüft:** Raspberry Pi, fertige Fassung auf einem echten Handy (nur das Probestück), volles CI, gebaute Datei mit neuer Nummer und ihre Grösse.

**So testest du**
1. Mehr › Karte, unten bei «Touren» eine Tour antippen (oder eine GPX-Datei mit Uhrzeiten importieren).
2. «▶ Tour abspielen» tippen. Nach 3 Sekunden verschwinden die Knöpfe, Antippen holt sie zurück.
3. Im Höhenprofil springen, 1× umschalten, Vollbild einschalten.
4. × tippen: Die Karte ist wieder wie vorher.
