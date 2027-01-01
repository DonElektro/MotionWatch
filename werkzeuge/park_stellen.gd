extends RefCounted
## Park-Dinge (Nr. haeuser-3, Punkt 7): die elf Einbaustellen aus PLAN_PARK.md Abschnitt 7, nur im Speicher eingesetzt (die Dateien bleiben, wie sie
## sind), für park_einbau_test.gd und park_welt_bilder.gd. VOR dem Laden von main.tscn aufrufen. Stehen sie schon in den Dateien, tut es nichts.

const CONST := "const ParkEinbau = preload(\"res://scripts/park_einbau.gd\")   # Boote, Spielplatz, Hecken, Brunnen, Bänke, Lampen (haeuser-3)\n"
## [Datei, ab hier suchen, Anker, davor?, neuer Text]
const STELLEN := [
	["bib_objekte.gd", "", "const ParkBaeume = preload(\"res://scripts/park_baeume.gd\")   # schöne Bäume statt Kugeln (haeuser-3)\n", false, CONST],
	["bib_objekte.gd", "func add(", "\t\tfor part in d[\"p\"]:\n", true, "\t\tvar ding: bool = ParkEinbau.hat(kind) and ParkEinbau.an(m)\n\t\tif ding:\n\t\t\tParkEinbau.stelle(self, kind, q, xf)\n"],
	["bib_objekte.gd", "func add(", "(baum and ParkBaeume.krone(kind, part))", false, " or ding"],
	["bib_objekte.gd", "func many(", "\t\tParkBaeume.viele(self, kind, list, q, root.get_children().slice(n0))\n", false, "\tif ParkEinbau.hat(kind) and ParkEinbau.an(m):\n\t\tParkEinbau.viele(self, kind, list, q, root.get_children().slice(n0))\n"],
	["scenes.gd", "", "const Haeuser = preload(\"res://scripts/haeuser_einbau.gd\")   # schöne Gebäude (Nr. haeuser-1)\n", false, CONST],
	["scenes.gd", "func bench(", "\t\tput(b, m.box(0.06, 0.45, 0.4), Vector3(x, 0.22, 0), Color(0.15, 0.15, 0.15), \"stone\")\n", false, "\tif ParkEinbau.an(m):\n\t\tParkEinbau.knoten(self, \"bench\", b, {})\n"],
	["scenes.gd", "", "func lamp_post(p: Vector3, h := 4.5) -> void:\n", false, "\tvar n0 := root.get_child_count()\n"],
	["scenes.gd", "func lamp_post(", "\tm.lamps.append(l)\n", false, "\tif ParkEinbau.an(m):\n\t\tParkEinbau.lampe(self, p, h, root.get_children().slice(n0))\n"],
	["scenes.gd", "func prop(", "\tp.y = m.ground_y(p.x, p.z)\n", false, "\tvar n0 := root.get_child_count()\n"],
	["scenes.gd", "func prop(", "\t\t_:\n\t\t\tprop(\"bush\", p, rot_y)\n", false, "\tif kind in [\"hedge\", \"boat\"] and ParkEinbau.an(m):\n\t\tParkEinbau.versteck(self, kind, p, rot_y, root.get_children().slice(n0))\n"],
	["scenes.gd", "func home_item(", "\t\t\t\tm.set_obstacle_height(1.8 * sc)\n", false, "\t\t\t\tif ParkEinbau.an(m):\n\t\t\t\t\tParkEinbau.knoten(self, \"hedge\", c, {\"len\": ln, \"h\": 1.8 * sc, \"dick\": 1.0})\n"],
	["scenes.gd", "func home_item(", "\t\t\tput(n, m.box(1.8, 0.27, 1.8), Vector3(0, 0.13, 0), Color(0.9, 0.82, 0.6), \"stone\")\n", false, "\t\t\tif ParkEinbau.an(m):\n\t\t\t\tParkEinbau.knoten(self, \"sandpit\", n, {\"w\": 2.0})\n"],
]
static var _halten := []


static func einsetzen() -> String:
	"""setzt die Stellen ein; gibt «» oder den Fehler zurück"""
	var text := {}
	for s: Array in STELLEN:
		var pfad: String = "res://scripts/" + s[0]
		if not text.has(pfad):
			text[pfad] = FileAccess.get_file_as_string(pfad)
			if (text[pfad] as String).contains("park_einbau.gd"):
				text[pfad] = ""
		if text[pfad] == "":
			continue
		var t: String = text[pfad]
		var ab: int = maxi(0, t.find(s[1])) if s[1] != "" else 0
		var i := t.find(s[2], ab)
		if i < 0:
			return "Anker fehlt in %s: %s" % [s[0], (s[2] as String).strip_edges()]
		if not s[3]:
			i += (s[2] as String).length()
		text[pfad] = t.substr(0, i) + s[4] + t.substr(i)
	for pfad: String in text:                                       # zuerst die Bibliothek, dann scenes.gd (die lädt sie mit)
		if text[pfad] == "":
			continue
		var g: GDScript = load(pfad)
		g.source_code = text[pfad]
		_halten.append(g)
		if g.reload(true) != OK:
			return "Fehler beim Übersetzen: " + pfad
	return ""
