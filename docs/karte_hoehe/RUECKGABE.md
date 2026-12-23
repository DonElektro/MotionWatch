STATUS: WARTET AUF ELEKTRO

Probestück (Schweiz, Linien und Fläche, hell und dunkel) ist gebaut, 23.12.2026. Noch NICHT übernehmen.

**Gebaut:** neuer Teil `quelle/639zzzzzzh_karte_hoehe.py` (Schnittstelle wie in der Übergabe: `K.pref/setPref "hoehe"`, `K.hoeheArt/setHoeheArt`,
`K.hoeheDa`, Ereignis `kq-ansicht`), Farbskala, Höhe beim Antippen; graue Schutzgebiete (`639zzzzzw_wildcamp.py`, `farben()`);
`639zzq_offline_karten.py`: Relief-Kachel mit `?f=1` liefert bei fehlender Kachel 0 m statt einer leeren Antwort.

**Geprüft (echte Kartendaten, Handy-Format 390 × 844, Chromium ohne Grafikkarte):** Umschalten Topo / Standard / Höhe, Linien / Fläche, Schutzgebiete
wieder farbig, Höhenwerte an vier Orten, ausserhalb der Daten keine Zahl, Bilder angesehen.

**Hinweise:** Skala über 3000 m bis 4600 m verlängert. `mw-kq-style`, `mw-kq-hoehe`, `mw-kq-3d` stehen neu in `WEB_UI_LOCAL` (vorher galt die Wahl für alle
Geräte). Plätze auf der Karte: Höhe oben links ab 66 px (daneben der Ebenen-Knopf), Skala unten; die Leiste «Setzen» läge sonst darauf.

**Offen:** Bergtal, 3D, Vollbild, Klassisch, Farbsehschwäche, Tempo, eigener Test, Anleitung, Landkarte (`bauen.py`), volle Tests, echtes Handy.
