extends RefCounted
## Grossvater, Kapitel 1–7: die Ausblicke (G4, Freigabe des Besitzers 24.12.2026): 1 bis 2 Stellen pro Kapitel, an denen die
## Folgekamera im Gehen kurz weich zu etwas Sehenswertem dreht (kit_regie.gd ausblick()). Nur Daten.
##   id · szenen: nur in diesen Szenen · s, q (wie im Parcours des Kapitels), r: Umkreis (m) · von: woher man kommt (Test)
##   entweder blick / blick_see [s, q, Höhe]: ein nahes Ding (auch in Lite) – nah: so viele m davor darf etwas im Weg sein
##   oder richtung_tal [x, z] mit hoch (Grad über der Waagrechten): in die Ferne – in Lite nicht (dort ist die Ferne vereinfacht)
##   d: so lange bleibt der Blick (s)
## Nicht dort, wo es um Tempo, Wind, Duftspur oder Gleichgewicht geht, und nicht dort, wo ein Film dasselbe schon zeigt.
## Jede Stelle ist gerechnet und in werkzeuge/kit_ausblicke_test.gd abgelaufen; ändert sich das Gelände: nochmals laufen lassen.

const LISTE := {
	1: [{"id": "regen", "szenen": ["s01_ankunft"], "s": -12.0, "q": -1.7, "r": 1.6, "von": [-16.0, -1.5],      # die Berge im Regen
			"richtung_tal": [441.0, 179.0], "hoch": 14.0}],
	2: [{"id": "schlucht", "szenen": ["s02_schlucht"], "s": 6.0, "q": 0.1, "r": 1.6, "von": [2.0, 0.0],        # durch die Schlucht hinauf
			"richtung_tal": [106.0, 761.0], "hoch": 15.0},
		{"id": "nach_bruecke", "szenen": ["s07_steinmann"], "s": 55.8, "q": -4.5, "r": 1.0, "von": [54.0, -4.2],   # die Wand über der Schlucht
			"richtung_tal": [-298.0, 88.0], "hoch": 22.0}],
	3: [{"id": "seeblock", "szenen": ["s04_floss"], "s": 4.0, "q": 0.5, "r": 2.5, "von": [5.1, -4.0],            # dort will man hin
			"blick_see": [42.0, 38.0, 4.0], "nah": 6.0}],
	4: [{"id": "biwak", "szenen": ["s07_rucksack"], "s": 45.5, "q": 0.4, "r": 1.4, "von": [42.2, 0.0],          # im Nebel taucht es auf
			"blick": [54.0, 2.4, 1.6], "nah": 3.5}],
	5: [{"id": "osten", "szenen": ["s10_kluft"], "s": 134.5, "q": -0.5, "r": 1.8, "von": [131.0, 1.0],          # nach dem Sonnenaufgang
			"richtung_tal": [-399.0, 528.0], "hoch": -3.0}],
	6: [{"id": "verstecktes_tal", "szenen": ["s08_stufen"], "s": -1032.0, "q": 426.0, "r": 2.5, "von": [-1026.0, 429.0],
			"richtung_tal": [-1574.0, 1293.0], "hoch": 4.0},
		{"id": "talende", "szenen": ["s19_talende"], "s": -1352.0, "q": 780.0, "r": 4.0, "von": [-1342.0, 768.0],
			"richtung_tal": [-2058.0, 1104.0], "hoch": 15.0}],
	7: [{"id": "weite", "szenen": ["s03_steine"], "s": -1548.0, "q": 765.0, "r": 5.0, "von": [-1550.0, 774.0],
			"richtung_tal": [-1148.0, 657.0], "hoch": 6.0},
		{"id": "ueber_dem_bach", "szenen": ["s04_gabelung"], "s": -1549.6, "q": 530.4, "r": 3.5, "von": [-1546.0, 541.0],   # oberer Weg
			"blick": [-1566.0, 525.0, 0.5], "nah": 3.0}]}
