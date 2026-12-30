extends RefCounted
## Expedition (Nr. expedition-1, 30.12.2026): die sechs freien Aufträge, ihre Reihenfolge und Belohnungen. Nur Daten und
## Rechnungen ohne Szene. Drei sind von Anfang an offen (1, 3, 5), jeder geschaffte öffnet den nächsten (1 → 2, 3 → 4, 5 → 6).
## Der Weg (Tal-Meter) ist mit werkzeuge/expedition_wege.gd gerechnet, sein Anfang ist der
## Ausstieg der Seilbahn; ohne Weg = noch nicht gebaut (die Tafel zeigt «kommt noch»).

const ART := {"last": Color("#ef9f27"), "suchen": Color("#3fc7b8"), "gelaende": Color("#a98bff")}

const LISTE := [
	{"id": "brot", "nr": 1, "name": "Brot für die Alp", "art": "last", "last": "brot", "kg": 40, "offen": true, "oeffnet": "holz", "ziel": Vector2(60, 0),
		"ort": "Alp Tschuggen", "aufgabe": "Alp Tschuggen, 40 kg heil abliefern", "gut": "Wanderwagen, Quad oder Robi",
		"auch": "jeder andere, aber schwieriger", "lohn": "traeger", "lohn_name": "Gepäckträger"},
	{"id": "holz", "nr": 2, "name": "Holz fürs Hospiz", "art": "last", "last": "holz", "kg": 60, "offen": false, "oeffnet": "", "ziel": Vector2(62, 797),
		"ort": "Hospiz", "aufgabe": "Hospiz am Pass, 60 kg Holz die Passstrasse hinauf", "gut": "Quad, Mover oder Wanderwagen", "auch": "jeder andere, das Holz rutscht leichter",
		"lohn": "rot", "lohn_name": "Farbe Hüttenrot"},
	{"id": "nebel", "nr": 3, "name": "Nebel am Gumpisee", "art": "suchen", "offen": true, "oeffnet": "rettung", "ziel": Vector2(-190, -410), "ort": "Gumpisee",
		"nebel": 0.055, "leute": 1, "aufgabe": "Eine Wanderin im Nebel finden, mit dem Wärmebild", "gut": "Vierbeiner Pro oder Quad", "auch": "jeder andere",
		"lohn": "lampe", "lohn_name": "Suchlampe"},
	{"id": "rettung", "nr": 4, "name": "Rettung in der Schlucht", "art": "suchen", "offen": false, "oeffnet": "", "ziel": Vector2(12, -214), "ort": "Schlucht",
		"leute": 2, "gebiet_s": Vector2(62.0, 112.0), "zurueck": true, "aufgabe": "Zwei Leute im Bachbett finden und zur Seilbahn führen", "gut": "Quad oder Vierbeiner Pro",
		"auch": "jeder, der über Steine kommt", "lohn": "gelb", "lohn_name": "Farbe Rettungsgelb"},
	{"id": "zahn", "nr": 5, "name": "Auf den Gumpizahn", "art": "gelaende", "offen": true, "oeffnet": "gletscher", "ziel": Vector2(110, -420), "ort": "Gumpizahn", "steg": true,
		"aufgabe": "Über den Holzsteg auf den Felsturm, 30 m hoch", "gut": "Vierbeiner Pro oder Sechsbeiner", "auch": "Quad, wenn du gut lenkst",
		"lohn": "fahne", "lohn_name": "Gipfelfahne"},
	{"id": "gletscher", "nr": 6, "name": "Zum Gletschertor", "art": "gelaende", "offen": false, "oeffnet": "", "ziel": Vector2(636, 424), "ort": "Gletschertor",
		"aufgabe": "Durchs Geröll hinauf bis zum Eis", "gut": "Vierbeiner Pro oder Sechsbeiner", "auch": "Fahrzeuge rutschen an den steilen Stellen",
		"lohn": "blau", "lohn_name": "Farbe Gletscherblau"}]

## Farben und Teile, die man bekommt
const FARBEN := {"rot": Color("b3261e"), "gelb": Color("f2c21a"), "blau": Color("4fb3e8")}
const TEILE := ["traeger", "lampe", "fahne"]

const WEGE := {
	"brot": [Vector2(184, -292), Vector2(184, -284), Vector2(183, -276), Vector2(180, -268), Vector2(180, -260), Vector2(180, -252), Vector2(180, -244), Vector2(180, -236), Vector2(180, -228),
		Vector2(180, -220), Vector2(180, -212), Vector2(180, -204), Vector2(177, -196), Vector2(176, -188), Vector2(176, -180), Vector2(176, -172), Vector2(176, -164), Vector2(176, -156),
		Vector2(176, -148), Vector2(176, -140), Vector2(176, -132), Vector2(176, -124), Vector2(176, -116), Vector2(176, -108), Vector2(175, -100), Vector2(172, -92), Vector2(172, -84),
		Vector2(172, -76), Vector2(172, -68), Vector2(172, -60), Vector2(172, -52), Vector2(172, -44), Vector2(172, -36), Vector2(172, -28), Vector2(168, -20), Vector2(160, -15),
		Vector2(152, -11), Vector2(144, -4), Vector2(136, 0), Vector2(128, 0), Vector2(120, 0), Vector2(112, 0), Vector2(104, 0), Vector2(96, 0), Vector2(88, 0),
		Vector2(80, 0), Vector2(72, 1), Vector2(64, 4), Vector2(60, 0)],
	"holz": [Vector2(108.0, 606.0), Vector2(112.7, 607.8), Vector2(117.4, 609.4), Vector2(122.2, 610.9), Vector2(126.9, 612.4), Vector2(131.5, 614.4), Vector2(136.1, 616.3), Vector2(140.9, 617.8),
		Vector2(145.7, 619.3), Vector2(150.2, 621.3), Vector2(154.8, 623.3), Vector2(159.6, 624.9), Vector2(164.3, 626.4), Vector2(168.9, 628.4), Vector2(173.9, 629.4), Vector2(178.4, 631.4),
		Vector2(183.1, 633.3), Vector2(187.8, 634.8), Vector2(192.6, 636.2), Vector2(197.4, 637.8), Vector2(202.8, 637.8), Vector2(207.6, 639.3), Vector2(211.7, 642.6), Vector2(217.0, 644.3),
		Vector2(219.7, 651.0), Vector2(217.3, 656.9), Vector2(211.6, 659.4), Vector2(206.6, 661.0), Vector2(201.4, 661.3), Vector2(196.4, 662.3), Vector2(192.0, 664.5), Vector2(187.4, 666.6),
		Vector2(182.7, 668.3), Vector2(178.0, 670.0), Vector2(173.3, 671.6), Vector2(168.7, 673.5), Vector2(164.1, 675.5), Vector2(159.4, 677.3), Vector2(154.8, 679.1), Vector2(150.2, 681.1),
		Vector2(145.6, 683.1), Vector2(140.9, 684.7), Vector2(136.2, 686.4), Vector2(131.4, 688.1), Vector2(126.9, 690.1), Vector2(122.2, 691.6), Vector2(117.2, 692.8), Vector2(112.3, 694.0),
		Vector2(107.9, 696.5), Vector2(103.3, 698.5), Vector2(98.8, 700.8), Vector2(93.7, 702.8), Vector2(90.5, 707.2), Vector2(87.7, 713.1), Vector2(90.5, 718.3), Vector2(95.2, 721.5),
		Vector2(99.4, 724.3), Vector2(103.8, 726.8), Vector2(108.1, 729.3), Vector2(112.3, 732.0), Vector2(117.7, 733.3), Vector2(121.2, 737.1), Vector2(124.6, 740.5), Vector2(129.2, 742.5),
		Vector2(133.8, 745.4), Vector2(137.6, 749.3), Vector2(139.8, 754.4), Vector2(141.7, 761.1), Vector2(137.8, 766.0), Vector2(132.9, 769.2), Vector2(127.7, 770.4), Vector2(122.7, 771.9),
		Vector2(118.1, 773.6), Vector2(113.4, 775.3), Vector2(108.8, 777.4), Vector2(104.1, 779.0), Vector2(99.4, 780.8), Vector2(95.0, 783.0), Vector2(90.6, 785.4), Vector2(86.2, 787.9),
		Vector2(82.4, 791.1), Vector2(78.7, 794.4), Vector2(75.8, 798.5), Vector2(72.1, 802.2), Vector2(71.6, 801.6), Vector2(68.4, 797.5), Vector2(63.0, 796.3), Vector2(62.0, 797.0)],
	"nebel": [Vector2(92, -356), Vector2(85, -360), Vector2(81, -368), Vector2(80, -376), Vector2(76, -384), Vector2(69, -392), Vector2(65, -400), Vector2(60, -408), Vector2(55, -416),
		Vector2(48, -424), Vector2(41, -432), Vector2(36, -440), Vector2(28, -448), Vector2(20, -456), Vector2(12, -464), Vector2(4, -469), Vector2(-4, -472), Vector2(-12, -472),
		Vector2(-20, -473), Vector2(-28, -476), Vector2(-36, -476), Vector2(-44, -477), Vector2(-52, -481), Vector2(-60, -484), Vector2(-68, -484), Vector2(-76, -484), Vector2(-84, -484),
		Vector2(-92, -484), Vector2(-100, -485), Vector2(-108, -488), Vector2(-116, -488), Vector2(-124, -484), Vector2(-132, -479), Vector2(-140, -475), Vector2(-148, -469), Vector2(-156, -465),
		Vector2(-164, -460), Vector2(-172, -452), Vector2(-180, -444), Vector2(-187, -436), Vector2(-191, -428), Vector2(-192, -420), Vector2(-190, -410)],
	"rettung": [Vector2(40.0, -102.0), Vector2(39.2, -104.4), Vector2(38.4, -106.7), Vector2(37.8, -109.2), Vector2(36.8, -111.5), Vector2(36.4, -114.0), Vector2(36.6, -116.6), Vector2(36.8, -119.1),
		Vector2(35.2, -121.4), Vector2(35.3, -124.0), Vector2(34.9, -126.4), Vector2(34.5, -128.9), Vector2(34.1, -131.4), Vector2(34.1, -133.9), Vector2(32.2, -136.0), Vector2(32.1, -138.6),
		Vector2(31.1, -140.9), Vector2(30.7, -143.4), Vector2(30.1, -145.8), Vector2(29.9, -148.3), Vector2(29.1, -150.7), Vector2(28.6, -153.1), Vector2(28.2, -155.6), Vector2(27.1, -157.9),
		Vector2(26.9, -160.4), Vector2(26.7, -162.9), Vector2(26.2, -165.3), Vector2(25.8, -167.8), Vector2(25.4, -170.2), Vector2(23.8, -172.5), Vector2(24.0, -175.1), Vector2(22.7, -177.3),
		Vector2(22.6, -179.9), Vector2(22.5, -182.4), Vector2(22.1, -184.9), Vector2(21.7, -187.4), Vector2(21.0, -189.8), Vector2(19.1, -191.8), Vector2(17.2, -194.0), Vector2(16.7, -196.6),
		Vector2(17.5, -199.2), Vector2(17.8, -201.9), Vector2(16.3, -204.0), Vector2(15.9, -206.5), Vector2(14.9, -208.8), Vector2(13.9, -211.1), Vector2(12.9, -213.4), Vector2(12.0, -214.0)],
	"zahn": [Vector2(-20, -728), Vector2(-24, -720), Vector2(-24, -712), Vector2(-24, -704), Vector2(-24, -696), Vector2(-24, -688), Vector2(-24, -680), Vector2(-20, -672), Vector2(-15, -664),
		Vector2(-8, -656), Vector2(0, -648), Vector2(8, -640), Vector2(16, -633), Vector2(24, -632), Vector2(32, -631), Vector2(40, -624), Vector2(44, -616), Vector2(44, -608),
		Vector2(41, -600), Vector2(39, -592), Vector2(36, -584), Vector2(33, -576), Vector2(32, -568), Vector2(32, -560), Vector2(31, -552), Vector2(28, -544), Vector2(32, -536),
		Vector2(36, -528), Vector2(36, -520), Vector2(39, -512), Vector2(44, -504), Vector2(49, -496), Vector2(56, -489), Vector2(64, -484), Vector2(72, -477), Vector2(80, -472),
		Vector2(87, -464), Vector2(89, -456), Vector2(93, -448), Vector2(100, -440), Vector2(108, -432), Vector2(115, -424), Vector2(112, -414)],
	"gletscher": [Vector2(379.4, 269.0), Vector2(383.6, 271.7), Vector2(387.5, 275.4), Vector2(393.0, 275.5), Vector2(398.6, 275.3), Vector2(403.9, 275.9), Vector2(407.3, 280.3), Vector2(410.9, 284.8),
		Vector2(416.1, 287.6), Vector2(420.7, 288.9), Vector2(425.7, 287.1), Vector2(430.9, 286.1), Vector2(435.6, 287.2), Vector2(440.9, 287.6), Vector2(447.0, 286.9), Vector2(449.2, 281.3),
		Vector2(451.1, 276.1), Vector2(453.7, 271.7), Vector2(456.5, 267.2), Vector2(461.7, 264.2), Vector2(467.6, 264.0), Vector2(471.8, 267.9), Vector2(474.4, 273.1), Vector2(475.0, 278.3),
		Vector2(475.0, 283.3), Vector2(474.4, 288.2), Vector2(473.9, 293.2), Vector2(473.2, 298.3), Vector2(472.6, 303.3), Vector2(471.6, 306.0), Vector2(469.3, 310.6), Vector2(466.4, 315.0),
		Vector2(467.2, 322.3), Vector2(472.7, 325.1), Vector2(476.4, 328.4), Vector2(480.0, 332.0), Vector2(482.0, 337.4), Vector2(486.0, 341.7), Vector2(491.7, 343.5), Vector2(497.4, 342.4),
		Vector2(502.3, 340.9), Vector2(507.5, 340.3), Vector2(511.1, 344.1), Vector2(513.8, 349.1), Vector2(518.0, 352.7), Vector2(521.6, 355.9), Vector2(525.7, 358.4), Vector2(529.5, 360.3),
		Vector2(532.8, 363.6), Vector2(538.0, 365.4), Vector2(541.1, 369.4), Vector2(542.9, 374.5), Vector2(546.5, 377.1), Vector2(551.8, 380.2), Vector2(557.6, 380.3), Vector2(562.9, 379.9),
		Vector2(566.8, 376.6), Vector2(571.3, 374.4), Vector2(575.6, 371.5), Vector2(580.7, 370.2), Vector2(587.3, 369.1), Vector2(591.4, 373.5), Vector2(595.0, 379.2), Vector2(594.0, 384.0),
		Vector2(594.0, 389.3), Vector2(597.6, 392.9), Vector2(602.6, 395.0), Vector2(606.2, 398.0), Vector2(610.5, 399.1), Vector2(613.4, 402.8), Vector2(618.0, 405.3), Vector2(622.5, 407.6),
		Vector2(628.0, 408.6), Vector2(633.0, 410.3), Vector2(635.9, 417.1), Vector2(636.5, 422.4), Vector2(636.0, 424.0)]}


static func auftrag(id: String) -> Dictionary:
	for a in LISTE:
		if a["id"] == id:
			return a
	return {}


static func gebaut(id: String) -> bool:
	return WEGE.has(id)


static func offen(id: String, fertig: Array) -> bool:
	return bool(auftrag(id).get("offen", false)) or LISTE.any(func(a): return a["oeffnet"] == id and a["id"] in fertig)


static func belohnt(teil: String, fertig: Array) -> bool:
	return LISTE.any(func(a): return a["lohn"] == teil and a["id"] in fertig)


static func laenge(w: Array) -> float:
	var s := 0.0
	for i in range(w.size() - 1):
		s += (w[i] as Vector2).distance_to(w[i + 1])
	return s


static func punkt(w: Array, s: float) -> Vector2:
	"""der Punkt s Meter nach dem Anfang des Wegs"""
	for i in range(w.size() - 1):
		var l := (w[i] as Vector2).distance_to(w[i + 1])
		if s <= l and l > 0.0:
			return (w[i] as Vector2).lerp(w[i + 1], maxf(0.0, s) / l)
		s -= l
	return w[-1]


static func naechster(w: Array, q: Vector2, von := 0.0, bis := INF) -> Vector2:
	"""(Meter auf dem Weg, Abstand) der Stelle, die q am nächsten ist"""
	var s := 0.0
	var best := Vector2(von, INF)
	for i in range(w.size() - 1):
		var l := (w[i] as Vector2).distance_to(w[i + 1])
		if s + l >= von and s <= bis:
			var c := Geometry2D.get_closest_point_to_segment(q, w[i], w[i + 1])
			var d := c.distance_to(q)
			if d < best.y:
				best = Vector2(s + (w[i] as Vector2).distance_to(c), d)
		s += l
	return best
