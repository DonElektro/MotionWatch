extends SceneTree
## Park-Dinge (Nr. haeuser-3, Punkt 7): prüft die Netze von park_*.gd, ohne Bild und ohne Simulator:
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/park_test.gd"
## Je Teil und Stufe: gleich gross wie die heutige Form (aus dem echten Code gebaut), steht am Boden, keine kaputten Zahlen, Dreiecke im Rahmen,
## zweimal gleich, der gemeinsame Zufall bleibt unberührt, Strahlen von aussen treffen keine Rückseite; dazu Sitzhöhe, Lichthöhe, Hecke ohne Lücke.

const Netz = preload("res://scripts/park_netz.gd")
## Art, q, Dreiecke je Stufe 0, 1, 2, erlaubte Abweichung [x, oben, z] zur heutigen Form in m (bei Abweichung: Grund)
const SOLL := [
	["rowboat", {}, [900, 3000, 9000], [0.06, 0.16, 0.06]],
	["sunken_boat", {}, [900, 3000, 8000], [0.06, 0.10, 0.08]],
	["pedalboat", {}, [1100, 4500, 13000], [0.05, 0.05, 0.06]],
	["sailboat", {"len": 7.0}, [1400, 5000, 13000], [0.40, 0.06, 0.25]],                   # x: das heutige Segel ist falsch gedreht und steht quer hinaus
	["sailboat", {"len": 8.5}, [1400, 5000, 13000], [0.70, 0.06, 0.30]],
	["boat", {}, [700, 1800, 5000], [0.20, 0.12, 0.10]],                                  # x: nur ein Ruder auf einer Seite
	["swing", {"seats": 3}, [500, 2000, 11000], [0.20, 0.06, 0.06]],
	["slide", {}, [950, 2700, 7500], [0.05, 0.06, 0.15]],
	["sandpit", {}, [500, 1800, 4500], [0.05, 0.12, 0.05]],
	["climbing", {}, [800, 3500, 9000], [0.97, 0.06, 0.10]],                              # x: heute ragen sechs Stangen falsch gedreht 1 m hinaus, neben dem Hindernis
	["seesaw", {}, [450, 1300, 3800], [0.06, 0.10, 0.11]],
	["hedge", {"len": 3.4, "h": 1.5}, [110, 750, 1600], [0.33, 0.45, 0.25]],                # x, z: durchsichtige Ecken der Blatt-Karten; oben: heute stehen zwei Kugeln über den Kasten hinaus
	["hedge", {"len": 6.0, "h": 1.3}, [160, 1100, 2400], [0.33, 0.45, 0.25]],
	["fountain", {"r": 1.8}, [1100, 4000, 9000], [0.16, 0.06, 0.16]],                      # Achteck statt Zehneck
	["fountain", {"r": 1.6}, [1100, 4000, 9000], [0.16, 0.06, 0.16]],
	["trough", {"len": 3.0}, [350, 1000, 2600], [0.05, 0.06, 0.05]],
	["bench", {}, [110, 1900, 4600], [0.05, 0.05, 0.06]],
	["lamp", {"style": "lantern"}, [300, 1700, 4200], [0.16, 0.25, 0.20]],                   # oben: Spitze; seitlich: Leiterstange
	["lamp", {"style": "street"}, [350, 1000, 2500], [0.12, 0.06, 0.05]],
	["lamp", {"style": "path"}, [350, 700, 1400], [0.05, 0.05, 0.05]],
	["lamp_post", {"h": 4.5}, [300, 1700, 4200], [0.10, 0.50, 0.25]],                       # oben: das Dach der Laterne
]
var Bilder: GDScript = load((get_script() as GDScript).resource_path.get_base_dir() + "/park_bilder.gd")
var fehler := 0


func ok(b: bool, t: String) -> void:
	print("  ok   " if b else "  FEHLER ", t)
	if not b:
		fehler += 1


func _alles(b: Netz) -> Array:
	return [b._v + b._gv + b._lv + b._wv + b._bv, b._n + b._gn + b._ln + b._wn + b._bn]


static func huelle(v: PackedVector3Array) -> AABB:
	var g := AABB(v[0], Vector3.ZERO)
	for e in v:
		g = g.expand(e)
	return g


func _alt(art: String, q: Dictionary) -> AABB:
	var a: Array = Bilder.alt_wurzel(art, q, Transform3D())
	var p := PackedVector3Array()
	for mi: MeshInstance3D in (a[1] as Node3D).find_children("*", "MeshInstance3D", true, false):
		if mi.layers != 1:
			continue
		var t := mi.transform
		var e := mi.get_parent()
		while e != a[1]:
			t = (e as Node3D).transform * t
			e = e.get_parent()
		for s in range(mi.mesh.get_surface_count()):
			p.append_array(t * (mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array))
	a[1].free()
	a[0].free()
	return huelle(p)


func _initialize() -> void:
	for s: Array in SOLL:
		var name := "%s %s" % [s[0], str(s[1]).replace("\"", "")]
		var alt := _alt(s[0], s[1])
		var d: Array = s[3]
		for st in range(3):
			seed(7)
			var zufall := randi()
			seed(7)
			var b: Netz = Bilder.teil(s[0], s[1], st)
			ok(randi() == zufall, "%s %d: gemeinsamer Zufall unberührt" % [name, st])
			var a := _alles(b)
			var v: PackedVector3Array = a[0]
			var n: PackedVector3Array = a[1]
			var g := huelle(v)
			ok(absf(g.position.x - alt.position.x) <= d[0] and absf(g.end.x - alt.end.x) <= d[0] and absf(g.end.y - alt.end.y) <= d[1]
					and absf(g.position.z - alt.position.z) <= d[2] and absf(g.end.z - alt.end.z) <= d[2],
					"%s %d: neu x %.2f … %.2f, oben %.2f, z %.2f … %.2f · heute x %.2f … %.2f, oben %.2f, z %.2f … %.2f" % [name, st, g.position.x, g.end.x, g.end.y, g.position.z, g.end.z,
					alt.position.x, alt.end.x, alt.end.y, alt.position.z, alt.end.z])
			if s[0] != "sailboat":
				ok(g.position.y > (-0.25 if s[0] == "hedge" else -0.09) and g.position.y < 0.03, "%s %d: steht am Boden (%.3f)" % [name, st, g.position.y])
			ok(b.zahl_dreiecke() <= int(s[2][st]), "%s %d: %d Dreiecke (höchstens %d)" % [name, st, b.zahl_dreiecke(), s[2][st]])
			var gut := 0
			for i in range(v.size()):
				if not v[i].is_finite() or not n[i].is_finite() or absf(n[i].length() - 1.0) > 0.02:
					gut += 1
			ok(gut == 0, "%s %d: Zahlen und Normalen (%d falsch)" % [name, st, gut])
			ok(_alles(Bilder.teil(s[0], s[1], st))[0] == v, "%s %d: zweimal gleich" % [name, st])
			var am := Netz.aus_daten(b.daten(), StandardMaterial3D.new())
			ok(am.get_surface_count() >= 1 and am.get_surface_count() <= 4, "%s %d: %d Flächen" % [name, st, am.get_surface_count()])
		_strahlen(name, s[0], s[1])
	_hecke()
	_sitz_und_licht()
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


static func treffer(v: PackedVector3Array, von: Vector3, d: Vector3, n := PackedVector3Array()) -> Array:
	"""[Entfernung, Nummer der ersten Ecke] des nächsten Dreiecks oder [INF, -1]; liegen zwei aufeinander (Segel: beide Seiten gebaut), gilt das,
	was zum Auge schaut"""
	var best := INF
	var k := -1
	for j in range(0, v.size(), 3):
		var m := v[j] - von
		if (m - d * m.dot(d)).length_squared() > maxf(0.01, 1.01 * maxf(v[j].distance_squared_to(v[j + 1]), v[j].distance_squared_to(v[j + 2]))):
			continue
		var p: Variant = Geometry3D.ray_intersects_triangle(von, d, v[j], v[j + 1], v[j + 2])
		if p == null:
			continue
		var w := von.distance_to(p)
		if w < best - 1e-4 or (w < best + 1e-4 and not n.is_empty() and n[j].dot(d) < 0.0):
			best = w
			k = j
	return [best, k]


func _strahlen(name: String, art: String, q: Dictionary) -> void:
	for st in range(2):
		var b: Netz = Bilder.teil(art, q, st)
		var g := huelle(b._v)
		var alle_v := b._v + b._wv                                    # Wasser deckt den Trog zu
		var alle_n := b._n + b._wn
		var r := RandomNumberGenerator.new()
		r.seed = 5
		var da := 0
		var falsch := 0
		var wo := []
		for i in range(150):
			var ziel := g.position + g.size * Vector3(r.randf_range(0.03, 0.97), r.randf_range(0.1, 0.95), r.randf_range(0.03, 0.97))
			var w := r.randf() * TAU
			var d := Vector3(cos(w), r.randf_range(-0.7, 0.0), sin(w)).normalized()
			var von := ziel - d * 30.0
			var t := treffer(alle_v, von, d, alle_n)
			if t[1] < 0:
				continue
			da += 1
			var k: int = t[1]
			if (alle_n[k] + alle_n[k + 1] + alle_n[k + 2]).normalized().dot(d) > 0.15:
				falsch += 1
				wo.append((von + d * t[0]).snapped(Vector3.ONE * 0.01))
		ok(falsch <= da / 50, "%s %d: %d Strahlen von aussen, %d auf Rückseiten %s" % [name, st, da, falsch, wo.slice(0, 5)])


func _hecke() -> void:
	"""dicht wie heute: kein Strahl quer durch drei Stücke nebeneinander kommt durch, auch nicht an den Fugen"""
	for st in range(3):
		var v := PackedVector3Array()
		for i in range(3):
			v.append_array(Transform3D(Basis(), Vector3(3.4 * (i - 1), 0, 0)) * (Bilder.teil("hedge", {"len": 3.4, "h": 1.5}, st)._v as PackedVector3Array))
		var durch := 0
		for i in range(60):
			for y: float in [0.1, 0.7, 1.2, 1.38]:
				var x := -4.9 + 9.8 * i / 59.0
				if treffer(v, Vector3(x, y, 5), Vector3.FORWARD)[1] < 0:
					durch += 1
		ok(durch == 0, "Hecke %d: dicht bis 1,38 m (%d Löcher)" % [st, durch])


func _sitz_und_licht() -> void:
	for st in range(3):
		var b: Netz = Bilder.teil("bench", {}, st)
		var h: float = 2.0 - float(treffer(b._v, Vector3(0.3, 2.0, 0.115), Vector3.DOWN)[0])
		ok(absf(h - 0.48) < 0.03, "Bank %d: Sitzhöhe %.3f m (heute 0,48)" % [st, h])
		for e: Array in [["lamp", {"style": "lantern"}, 3.5], ["lamp", {"style": "street"}, 5.83], ["lamp", {"style": "path"}, 0.95], ["lamp_post", {"h": 4.5}, 4.4]]:
			var l := huelle(Bilder.teil(e[0], e[1], st)._lv)
			ok(absf(l.get_center().y - float(e[2])) < 0.08, "%s %s %d: Leuchtkörper bei %.2f m, %.2f × %.2f m" % [e[0], e[1].get("style", ""), st, l.get_center().y, l.size.x, l.size.y])
