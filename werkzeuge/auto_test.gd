extends SceneTree
## Fahrzeuge (Nr. haeuser-3, Punkt 4): prüft die Netze von auto_pkw.gd, auto_gross.gd, auto_traktor.gd, auto_toeff.gd und auto_mofa.gd, ohne Bild und ohne Simulator:
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/auto_test.gd"
## Masse innerhalb der heutigen Hindernisse, Räder am Boden, keine kaputten Zahlen, Dreiecke im Rahmen, gleich bei jedem Aufruf, kein Griff in den
## gemeinsamen Zufall, und mit Strahlen von aussen: nirgends trifft man zuerst eine Rückseite (Loch oder verkehrte Fläche).

const Netz = preload("res://scripts/auto_netz.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const Traktor = preload("res://scripts/auto_traktor.gd")
const Toeff = preload("res://scripts/auto_toeff.gd")
const Mofa = preload("res://scripts/auto_mofa.gd")
const Gross = preload("res://scripts/auto_gross.gd")
## [grösste Breite, Höhe von, bis, z von, bis, Dreiecke je Stufe 0, 1, 2]
const SOLL := {"auto": [1.97, 1.38, 1.44, -2.2, 2.2, [3600, 17000, 29000]], "kombi": [1.97, 1.38, 1.44, -2.2, 2.2, [3800, 17500, 30000]], "suv": [1.97, 1.65, 1.75, -2.35, 2.35, [4000, 18500, 32500]],
		"van": [2.2, 2.0, 2.1, -2.3, 2.3, [3400, 15000, 26000]], "van_park": [2.1, 2.1, 2.2, -2.56, 2.56, [3400, 15000, 26000]],
		"wohnmobil": [2.47, 3.0, 3.2, -3.45, 3.5, [3500, 17000, 27000]], "wm_i": [2.47, 3.1, 3.3, -3.7, 3.75, [3500, 17000, 27000]],
		"traktor": [2.37, 2.6, 2.8, -1.95, 1.7, [5200, 24500, 31000]], "toeff": [0.8, 1.2, 1.3, -1.05, 1.05, [4200, 12500, 19000]], "mofa": [0.8, 1.2, 1.3, -1.05, 1.05, [3100, 7500, 10500]]}
var fehler := 0


func ok(b: bool, t: String) -> void:
	print("  ok   " if b else "  FEHLER ", t)
	if not b:
		fehler += 1


func _netz(name: String, stufe: int) -> Netz:
	match name:
		"auto", "kombi":
			return Pkw.parkiert(stufe, Netz.LACK, name == "kombi")
		"suv":
			return Pkw.gelaende(stufe)
		"van":
			return Gross.van_parkiert(stufe, Netz.LACK, Vector3.ONE)
		"van_park":
			return Gross.van_parkiert(stufe)
		"wohnmobil":
			return Gross.wm_parkiert(stufe, Netz.LACK, 6.75, {"achse_v": 0.91, "achse_h": 1.27, "hoch": 3.0, "bib": false})
		"wm_i":
			return Gross.wm_parkiert(stufe, Netz.LACK, 7.2, {"integriert": true})
		"mofa":
			return Mofa.parkiert(stufe)
		"traktor":
			return Traktor.parkiert(stufe)
	return Toeff.parkiert(stufe)


func _initialize() -> void:
	for name: String in SOLL:
		var s: Array = SOLL[name]
		for stufe in range(3):
			seed(7)
			var zufall := randi()
			seed(7)
			var n := _netz(name, stufe)
			ok(randi() == zufall, "%s %d: gemeinsamer Zufall unberührt" % [name, stufe])
			var b: AABB = n.netz().get_aabb()
			ok(b.size.x <= s[0] and b.end.y >= s[1] and b.end.y <= s[2] and b.position.z >= s[3] and b.end.z <= s[4], "%s %d: Masse %.2f × %.2f × %.2f" % [name, stufe, b.size.x, b.size.y, b.size.z])
			ok(absf(b.position.y) < 0.025, "%s %d: Räder am Boden (%.3f)" % [name, stufe, b.position.y])
			ok(n.zahl() <= int(s[5][stufe]), "%s %d: %d Dreiecke" % [name, stufe, n.zahl()])
			var gut := true
			for i in range(n._v.size()):
				if not n._v[i].is_finite() or absf(n._n[i].length() - 1.0) > 0.02:
					gut = false
			ok(gut, "%s %d: Zahlen und Normalen" % [name, stufe])
			ok(_netz(name, stufe)._v == n._v, "%s %d: zweimal gleich" % [name, stufe])
		_strahlen(name)
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


func _strahlen(name: String) -> void:
	var n := _netz(name, 1)
	var b: AABB = n.netz().get_aabb()
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var treffer := 0
	var falsch := 0
	var wo := []
	for i in range(160):
		var ziel := b.position + b.size * Vector3(r.randf_range(0.1, 0.9), r.randf_range(0.15, 0.95), r.randf_range(0.05, 0.95))
		var a := r.randf() * TAU
		var d := Vector3(cos(a), r.randf_range(-0.7, 0.0), sin(a)).normalized()
		var von := ziel - d * 8.0
		var h := _erster(n._v, von, d)
		if h[0] == INF or h[0] > _erster(n._gv, von, d)[0]:       # daneben oder durch eine Scheibe
			continue
		treffer += 1
		if (n._n[h[1]] + n._n[h[1] + 1] + n._n[h[1] + 2]).normalized().dot(d) > 0.15:
			falsch += 1
			wo.append((von + d * h[0]).snapped(Vector3.ONE * 0.01))
	ok(falsch <= treffer / 50, "%s: %d Strahlen von aussen, %d auf Rückseiten %s" % [name, treffer, falsch, wo])


func _erster(v: PackedVector3Array, von: Vector3, d: Vector3) -> Array:
	var best := INF
	var k := -1
	for i in range(0, v.size(), 3):
		var m := v[i] - von
		if (m - d * m.dot(d)).length_squared() > maxf(0.1, 1.01 * maxf(v[i].distance_squared_to(v[i + 1]), v[i].distance_squared_to(v[i + 2]))):      # geht sicher daneben
			continue
		var p = Geometry3D.ray_intersects_triangle(von, d, v[i], v[i + 1], v[i + 2])
		if p != null and von.distance_to(p) < best:
			best = von.distance_to(p)
			k = i
	return [best, k]
