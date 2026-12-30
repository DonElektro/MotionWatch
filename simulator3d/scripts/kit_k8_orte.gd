extends RefCounted
## Kapitel 8: die Orte des Ablaufs in Tal-Koordinaten [x, z] (x = Osten, z = Süden), Schnittstelle für H2 bis H4. Höhen: O.boden(name)
## oder G.boden(x, z) / G.hoehe(x, z) (kit_k8_gelaende.gd). Geprüft mit werkzeuge/kit_k8_karte.gd -- --orte.
## Namen bleiben, Zahlen werden feiner. s in den Kommentaren = m ab Rastplatz.
## Kletterkanten in KANTEN steigen genau in Richtung +x, auch die grosse Wand («griffe»: Wand bei x = -1000, man schaut nach +x).

const ANKER := {
	# 1 Morgen am Rastplatz
	"rast": [-1226.0, 32.0],
	"rast_feuer": [-1227.5, 30.0],
	"zeichen": [-1225.0, 18.6],             # davor stehen (wie Kapitel 7)
	"rast_aus": [-1217.0, 21.0],            # vor dem schmalen Durchgang rechts neben dem Zeichen
	"durchgang1_aus": [-1218.0, -15.0],     # drüben
	"nische1": [-1203.0, -33.0],            # Hirtenhütte
	# 2 Trockenmauern
	"mauern": [-1254.5, -62.0],
	"mauer_zeichen": [-1252.5, -71.0],      # Figur steht vor dem ersten Ritzzeichen
	"pferch": [-1264.5, -73.0],             # Mitte des Steinpferchs
	"gaemsen": [-1243.0, -93.0],
	"nische2": [-1186.0, -105.0],           # Murmeltierkolonie
	# 3 Baumstamm über die Schlucht; etwas schräg (man sieht ihn von weitem)
	"stamm_a": [-1179.2, -161.2],
	"stamm_b": [-1169.6, -167.6],
	"stamm_unten": [-1174.4, -164.4],       # Grund der Schlucht unter dem Stamm (8 m tiefer)
	"nische3": [-1149.0, -254.0],           # Tropfsteinhöhle
	# 4 erste Gabelung
	"gabel1": [-1208.0, -261.5],
	"gabel1_hoehle": [-1194.5, -273.5],     # Mund der Höhle (rechts)
	"gabel1_kristalle": [-1190.0, -301.0],  # grosse Kristallkammer
	"gabel1_hoehle_aus": [-1163.0, -349.0], # anderer Mund
	"gabel1_wiese": [-1237.0, -297.0],      # Mitte der Blumenwiese (links)
	"gabel1_ende": [-1170.0, -362.0],
	"nische4": [-1110.0, -354.0],           # Blick hinauf zum Horst
	"horst": [-1100.0, -360.5],
	# 5 Geröllrutsche
	"rutsch_oben": [-1139.2, -413.0],
	"rutsch_fels_1": [-1149.2, -425.6], "rutsch_fels_2": [-1157.0, -435.4], "rutsch_fels_3": [-1162.2, -446.3],
	"rutsch_fels_4": [-1172.5, -453.5], "rutsch_fels_5": [-1169.8, -466.2],
	"rutsch_unten": [-1182.0, -485.0],
	"nische5": [-1154.5, -519.5],           # Salamander-Tümpel
	# 6 Maggie auf dem Felsband (rechte Wand, 4,5 m hoch; drei Kanten, siehe KANTEN.band_1 … 3)
	"band_auf": [-1200.9, -538.5],          # unten vor der ersten Kante
	"band_zu": [-1194.3, -543.5],           # oben, hier beginnt das ruhige Nähern
	"band_maggie": [-1194.2, -553.0],       # hier sitzt Maggie
	"band_lia": [-1198.6, -553.5],          # Lia unten, fängt sie auf
	"nische6": [-1115.0, -541.0],           # Höhle mit Handabdrücken
	# 7 zweite Gabelung und das Tor
	"ritz_1": [-1104.0, -583.5],            # vor der Gabelung (für beide Wege)
	"gabel2": [-1100.0, -593.0],
	"gabel2_pfad": [-1084.0, -611.0],       # rechts hinauf, Hirtenpfad
	"gabel2_bach": [-1109.0, -610.5],       # links dem Bach nach
	"ritz_2": [-1091.0, -693.3],            # im Durchlass zwischen beiden Wegen (von beiden erreichbar)
	"ritz_3": [-1090.0, -737.0],            # beide Wege wieder zusammen
	"gabel2_ende": [-1078.0, -736.0],
	"drehstein_1": [-1070.3, -737.3], "drehstein_2": [-1069.7, -736.2], "drehstein_3": [-1069.1, -735.1],   # von links nach rechts
	"ritz_tor": [-1066.0, -742.0],          # der verschlossene Durchgang (G.sperren["ritz_tor"])
	"ritz_tor_aus": [-1052.0, -744.0],
	# 8 die Wand mit den Griffen (9 m, Richtung +x)
	"griffe_unten": [-1002.1, -735.0],
	"griffe_1": [-1001.1, -735.4], "griffe_2": [-1001.0, -734.5], "griffe_3": [-1000.9, -735.3], "griffe_4": [-1000.8, -736.2], "griffe_5": [-1000.6, -735.4],
	"griffe_6": [-1000.5, -734.5], "griffe_7": [-1000.4, -733.8], "griffe_8": [-1000.3, -734.7], "griffe_9": [-1000.2, -735.4],
	"griffe_oben": [-997.6, -735.0],
	"nische7": [-902.5, -740.5],            # Wasserfall mit Regenbogen
	# 9 die Felsbrücke; Richtung a → b = (0.707, -0.707), 34 m
	"bruecke_a": [-924.7, -815.3],
	"bruecke_b": [-899.3, -840.7],
	"bruecke_griff": [-900.0, -840.0],      # Kante drüben, an der man hängt
	"bruecke_unten": [-912.0, -828.0],      # Grund der Schlucht (22 m tiefer)
	# 10 uralte Höhle
	"hoehle_ein": [-751.0, -821.5],
	"hoehle_zeichen": [-730.0, -836.6],     # vor dem grossen Zeichen
	"wandkarte": [-723.4, -832.2]}          # vor der Karte

## Kletterkanten, alle in Richtung +x: x der Kante, z von … bis, Boden unten / oben (absolut), wie Kapitel 7
const KANTEN := {
	"band_1": {"x": -1199.5, "z": [-541.5, -535.5], "unten": 684.1, "oben": 685.6},
	"band_2": {"x": -1197.5, "z": [-541.5, -535.5], "unten": 685.6, "oben": 687.2},
	"band_3": {"x": -1195.5, "z": [-547.0, -535.5], "unten": 687.2, "oben": 688.8},
	"griffe": {"x": -1000.0, "z": [-742.0, -728.0], "unten": 688.4, "oben": 697.1}}

## Höhe der Griffe über O.boden("griffe_unten"); nach Griff 3 und 6 je ein kurzer sicherer Absatz
const GRIFF_H := [1.5, 2.4, 3.3, 4.2, 5.1, 6.0, 6.9, 7.8, 8.6]
const GRIFF_ABSATZ := [2.2, 4.9]            # Standhöhe der beiden Absätze (Mitte auf der Linie der Griffe 3 / 6)

## Felsbrücke: Segmente bruecke_1 … n von a nach b; Oberkante aller Segmente = O.bruecke(i).y
const BRUECKE := {"n": 14, "breit": 3.2}
const STAMM := {"lang": 13.0, "dick": 0.55}  # Halbmesser 0.55; Mitte über stamm_unten, Oberkante = O.stamm_y()
const HOEHEN := {"schlucht1": 8.0, "schlucht2": 22.0, "griffe": 9.0}

static var _g = null


static func _gel():
	if _g == null and ResourceLoader.exists("res://scripts/kit_k8_gelaende.gd"):
		_g = load("res://scripts/kit_k8_gelaende.gd")
		_g.generate()
	return _g


static func ort(name: String) -> Vector2:
	if not ANKER.has(name):
		push_error("kit_k8_orte: kein Ort «%s»" % name)
		return Vector2.ZERO
	return Vector2(ANKER[name][0], ANKER[name][1])


static func boden(name: String) -> float:
	"""the floor at a place (absolute, valley height)"""
	var p := ort(name)
	return _gel().boden(p.x, p.y) if _gel() != null else 690.0


static func reihe(praefix: String) -> Array:
	"""griffe_1, griffe_2 … as Vector2"""
	var out := []
	var i := 1
	while ANKER.has("%s_%d" % [praefix, i]):
		out.append(ort("%s_%d" % [praefix, i]))
		i += 1
	return out


static func griff(i: int) -> Vector3:
	"""hold i (1 … 9) in the wall: valley x, absolute height, z"""
	var p := ort("griffe_%d" % i)
	return Vector3(p.x, boden("griffe_unten") + float(GRIFF_H[i - 1]), p.y)


static func wand_x(h: float) -> float:
	"""x of the rock face of the big wall, h m over its foot"""
	return -1000.0 - 1.15 + 1.07 * clampf(h / 9.0, 0.0, 1.0)


static func bruecke(i: int) -> Vector3:
	"""the middle of the upper side of segment i (1 … n) of the rock bridge; 0 and n + 1: the ground on both ends"""
	var a := ort("bruecke_a")
	var b := ort("bruecke_b")
	var t := (i - 0.5) / float(BRUECKE["n"])
	var p := a.lerp(b, clampf(t, 0.0, 1.0))
	return Vector3(p.x, lerpf(boden("bruecke_a"), boden("bruecke_b"), clampf(t, 0.0, 1.0)) + 0.7 * sin(PI * clampf(t, 0.0, 1.0)), p.y)


static func stamm_y() -> float:
	"""the upper side of the trunk"""
	return maxf(boden("stamm_a"), boden("stamm_b")) + 0.35
