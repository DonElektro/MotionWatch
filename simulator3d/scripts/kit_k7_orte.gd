extends RefCounted
## Kapitel 7: die Orte des Ablaufs in Tal-Koordinaten [x, z] (x = Osten, z = Süden). Gehört zu kit_k7_gelaende.gd; Höhen dort mit
## G.boden(x, z) / G.hoehe(x, z) oder hier in KANTEN / HOEHEN (m, wie bergtal.gy). Geprüft mit werkzeuge/kit_k7_karte.gd --orte.
## Alle Kletterkanten in KANTEN steigen genau in Richtung +x: passt zu «kante» / «block» des Parcours (ACHSE liegt auf x).

const G = preload("res://scripts/kit_k7_gelaende.gd")

const ANKER := {
	# 1 der Spalt am Morgen
	"spalt": [-1404.6, 886.5],              # Start der Figur, noch im dunklen Gang
	"spalt_lia": [-1405.6, 890.5],          # hier stösst Lia dazu
	"spalt_aus": [-1412.0, 916.0],          # Ende des Gangs, erster Blick ins Tal
	"steinbock": [-1443.4, 929.6],          # wo der Steinbock am Anfang steht (kit_k7_welt.gd)
	"nische1": [-1445.0, 871.0],            # Kristalle (gebaut); die uralte Spur ist daneben
	# 2 die Stufe quer durchs ganze Tal (2,6 m; wächst in Richtung (-0.52, -0.854))
	"stufe": [-1554.5, 831.0],              # Mitte der Felskante (Linie quer dazu, nicht umgehbar)
	"stufe_unten": [-1551.0, 831.2],        # Figur steht unten vor der Wand
	"stufe_lia": [-1551.9, 830.5],          # Lia mit dem Rücken zur Wand (Räuberleiter)
	"stufe_maggie": [-1549.6, 832.6],       # Maggie wartet unten
	"stufe_oben": [-1554.0, 827.0],         # oben, wo man sie nachzieht
	"schluckloch": [-1563.6, 837.4],        # hier verschwindet das Wasser im Fels (unten, links)
	"nische2": [-1504.0, 771.4],            # Fels voller Ammoniten
	# 3 Trittsteine über den Bach (Wasser 678.28, Oberkanten 678.62; Abstand je 1,7 m)
	"steine": [-1623.1, 705.6],             # Mitte der Furt
	"steine_ufer1": [-1618.6, 711.3],       # hier springt man ab
	"steine_1": [-1621.1, 708.3], "steine_2": [-1622.1, 707.0], "steine_3": [-1623.1, 705.6], "steine_4": [-1624.05, 704.2], "steine_5": [-1624.9, 702.7],
	"steine_ufer2": [-1625.9, 700.0],       # trocken auf der anderen Seite
	"nische3": [-1611.6, 583.4],            # stille Quelle (man steht davor)
	"platte_1": [-1582.5, 596.3],           # Felsplatte über den Bach (Weg)
	# 4 erste Gabelung
	"gabel1": [-1541.0, 588.0],             # hier trennt es sich: links unten dem Bach nach, geradeaus über das Band
	"gabel1_unten": [-1552.0, 565.0],       # ein Stück im unteren Weg
	"band1_1": [-1527.9, 587.5],            # unten vor der ersten Kante des oberen Wegs (KANTEN.band1_1)
	"band1_2": [-1521.9, 587.2],            # auf dem ersten Absatz vor der zweiten Kante (KANTEN.band1_2)
	"band1_oben": [-1516.0, 586.0],         # oben
	"aussicht1": [-1549.6, 530.4],          # oberer Weg: niedriger Rücken, Blick hinunter auf den Bach
	"aussicht1_blick": [-1566.0, 525.0],    # wohin man schaut
	"gabel1_ende": [-1576.0, 448.0],        # beide Wege wieder zusammen
	"nische4": [-1536.4, 424.0],            # vor der hohlen Arve
	"arve": [-1532.6, 428.6],               # die Arve selbst
	# 5 Ringstein und drei Steine: Linie ring_blick → durchgang5
	"ring_blick": [-1484.0, 398.0],         # die Figur schaut hier durch das Loch (Augen 1,5 m)
	"ring": [-1483.8, 396.2],               # der Ringstein (Mitte des Lochs HOEHEN.ring_loch über dem Boden)
	"stein_a": [-1482.5, 384.1],            # fest
	"stein_b": [-1481.6, 376.1],            # Ziel des beweglichen Steins (in der Linie)
	"stein_b_start": [-1485.1, 375.7],      # hier steht er am Anfang (3,5 m links)
	"stein_c": [-1480.7, 368.2],            # fest
	"lia_schieben": [-1486.6, 375.5],       # Lia hinter dem Stein (schiebt nach rechts)
	"durchgang5": [-1479.2, 354.0],         # der verborgene Durchgang hinter Efeu / Moos (G.sperren["durchgang5"])
	"durchgang5_aus": [-1480.0, 333.0],     # drüben
	"platte_2": [-1483.8, 329.6],           # Felsplatte vor Nische 5
	"nische5": [-1507.0, 317.2],            # Blick hinauf zu den Geissen
	"geissen": [-1514.5, 311.5],            # Absatz in der Wand mit Geiss und Kitz
	# 6 zweite Gabelung
	"platte_3": [-1418.6, 237.2],           # Felsplatte über den Bach
	"gabel2": [-1414.0, 240.0],             # rechts dem Bach nach (Sackgasse mit dem niedrigen Gang), links hinauf
	"gang_vor": [-1380.6, 245.6],           # davor kauern, Maggie losschicken
	"gang_ein": [-1376.4, 245.4],           # Öffnung des niedrigen Gangs (~0,9 m hoch), Maggie verschwindet
	"gang_aus": [-1356.6, 236.6],           # hier kommt sie wieder heraus; von hier bellt sie (Klangringe)
	"maggie_wartet": [-1353.0, 232.0],
	"hochfluh": [-1375.0, 214.0],           # Mitte der oberen Terrasse
	"gabel2_sack": [-1371.0, 191.0],        # blindes Ende (falsche Fährte)
	"durchgang6": [-1365.0, 212.4],         # der versteckte Durchgang (G.sperren["durchgang6"]), Efeu davor
	"gabel2_ende": [-1342.0, 203.0],        # wieder zusammen, Maggie kommt von rechts
	"nische6": [-1295.6, 102.8],            # Mauerrest mit Feuerstelle
	"platte_4": [-1301.6, 81.6],            # Felsplatte vor Nische 6
	# 7 das Felsband (4,8 m, quer durchs ganze Tal; drei Kanten)
	"band": [-1286.5, 78.5],                # Mitte der Felskante
	"band_1": [-1293.4, 76.5],              # unten vor der ersten Kante
	"band_2": [-1290.5, 72.0],              # auf dem ersten Absatz vor der zweiten
	"band_3": [-1287.7, 71.0],              # auf dem zweiten Absatz vor der dritten
	"band_oben": [-1283.6, 72.5],           # oben
	"band_blick": [-1283.4, 77.0],          # Aussicht zurück ins Tal (nach Westen)
	"band_maggie": [-1295.0, 79.0],         # Maggie wartet unten
	# 8 Rastplatz am Abend
	"rast": [-1226.0, 32.0],
	"rast_feuer": [-1227.5, 30.0],          # Mitte der Sitzsteine
	"zeichen": [-1225.0, 18.6],             # das Zeichen im Fels, davor stehen
	"quelle": [-1219.0, 39.5]}              # hier entspringt der zweite Bach

## Kletterkanten, alle in Richtung +x: x der Kante, z von … bis, Boden unten / oben (absolut). Für den Parcours z. B.
## {"art": "block", "kante": true, "s": x + ls, "q": Mitte z, "ls": 0.8, "lq": halbe Breite, "top": oben - G.boden(vor der Kante)}
const KANTEN := {
	"band1_1": {"x": -1526.5, "z": [584.5, 590.0], "unten": 680.65, "oben": 681.85},
	"band1_2": {"x": -1520.5, "z": [584.5, 590.0], "unten": 681.95, "oben": 683.5},
	"band_1": {"x": -1292.5, "z": [74.0, 79.0], "unten": 686.7, "oben": 688.35},
	"band_2": {"x": -1289.5, "z": [70.5, 73.6], "unten": 688.35, "oben": 689.9},
	"band_3": {"x": -1286.5, "z": [69.5, 73.4], "unten": 689.9, "oben": 691.7}}

const HOEHEN := {"stufe": 2.6, "wasser_steine": 678.28, "steine": 678.62, "ring_loch": 1.45, "gang": 0.9}


static func ort(name: String) -> Vector2:
	if not ANKER.has(name):
		push_error("kit_k7_orte: kein Ort «%s»" % name)
		return Vector2.ZERO
	return Vector2(ANKER[name][0], ANKER[name][1])


static func boden(name: String) -> float:
	"""the floor at a place (absolute, valley height)"""
	var p := ort(name)
	return G.boden(p.x, p.y)


static func reihe(praefix: String) -> Array:
	"""steine_1, steine_2 … as Vector2"""
	var out := []
	var i := 1
	while ANKER.has("%s_%d" % [praefix, i]):
		out.append(ort("%s_%d" % [praefix, i]))
		i += 1
	return out
