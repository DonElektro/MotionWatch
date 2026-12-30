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
	{"id": "holz", "nr": 2, "name": "Holz fürs Hospiz", "art": "last", "last": "holz", "kg": 60, "offen": false, "oeffnet": "", "ziel": Vector2(40, 786), "ort": "Hospiz"},
	{"id": "nebel", "nr": 3, "name": "Nebel am Gumpisee", "art": "suchen", "offen": true, "oeffnet": "rettung", "ziel": Vector2(-60, -390), "ort": "Gumpisee"},
	{"id": "rettung", "nr": 4, "name": "Rettung in der Schlucht", "art": "suchen", "offen": false, "oeffnet": "", "ziel": Vector2(24, -170), "ort": "Schlucht"},
	{"id": "zahn", "nr": 5, "name": "Auf den Gumpizahn", "art": "gelaende", "offen": true, "oeffnet": "gletscher", "ziel": Vector2(107, -424), "ort": "Gumpizahn"},
	{"id": "gletscher", "nr": 6, "name": "Zum Gletschertor", "art": "gelaende", "offen": false, "oeffnet": "", "ziel": Vector2(641, 440), "ort": "Gletschertor"}]

const WEGE := {
	"brot": [Vector2(184, -292), Vector2(184, -284), Vector2(183, -276), Vector2(180, -268), Vector2(180, -260), Vector2(180, -252), Vector2(180, -244), Vector2(180, -236), Vector2(180, -228),
		Vector2(180, -220), Vector2(180, -212), Vector2(180, -204), Vector2(177, -196), Vector2(176, -188), Vector2(176, -180), Vector2(176, -172), Vector2(176, -164), Vector2(176, -156),
		Vector2(176, -148), Vector2(176, -140), Vector2(176, -132), Vector2(176, -124), Vector2(176, -116), Vector2(176, -108), Vector2(175, -100), Vector2(172, -92), Vector2(172, -84),
		Vector2(172, -76), Vector2(172, -68), Vector2(172, -60), Vector2(172, -52), Vector2(172, -44), Vector2(172, -36), Vector2(172, -28), Vector2(168, -20), Vector2(160, -15),
		Vector2(152, -11), Vector2(144, -4), Vector2(136, 0), Vector2(128, 0), Vector2(120, 0), Vector2(112, 0), Vector2(104, 0), Vector2(96, 0), Vector2(88, 0),
		Vector2(80, 0), Vector2(72, 1), Vector2(64, 4), Vector2(60, 0)]}


static func auftrag(id: String) -> Dictionary:
	for a in LISTE:
		if a["id"] == id:
			return a
	return {}


static func gebaut(id: String) -> bool:
	return WEGE.has(id)


static func offen(id: String, fertig: Array) -> bool:
	return bool(auftrag(id).get("offen", false)) or LISTE.any(func(a): return a["oeffnet"] == id and a["id"] in fertig)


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
