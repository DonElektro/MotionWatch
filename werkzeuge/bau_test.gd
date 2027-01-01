extends SceneTree
## Baustelle (Nr. haeuser-3, Punkt 6): prüft die Netze von bau_*.gd, ohne Bild und ohne Simulator:
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/bau_test.gd"
## Masse innerhalb der heutigen Hindernisse, am Boden, keine kaputten Zahlen, Dreiecke im Rahmen, gleich bei jedem Aufruf, kein Griff in den
## gemeinsamen Zufall, Strahlen von aussen treffen keine Rückseite, und neben dem Hindernis hängt nichts tiefer als 1,9 m.

const Netz = preload("res://scripts/bau_netz.gd")
const Kran = preload("res://scripts/bau_kran.gd")
const Bagger = preload("res://scripts/bau_bagger.gd")
const Cont = preload("res://scripts/bau_container.gd")
const Geruest = preload("res://scripts/bau_geruest.gd")
const Material_ = preload("res://scripts/bau_material.gd")
## [x von, bis, Höhe von, bis, z von, bis, Dreiecke je Stufe 0, 1, 2, Hindernis [x von, bis, z von, bis] oder leer]
const SOLL := {
	"kran": [-18.1, 6.05, 21.9, 22.3, -0.8, 1.6, [1600, 5500, 7500], [-0.8, 0.8, -0.8, 0.8]],
	"bagger": [-1.55, 1.55, 3.6, 3.95, -2.05, 4.65, [1900, 13500, 19000], [-1.6, 1.6, -2.1, 2.1]],
	"container": [-3.05, 3.05, 2.55, 2.65, -1.25, 1.25, [600, 1800, 2100], [-3.05, 3.05, -1.3, 1.3]],
	"buero": [-3.07, 3.05, 2.55, 2.65, -1.25, 1.33, [300, 1700, 2000], [-3.07, 3.05, -1.25, 1.33]],
	"geruest": [-2.7, 2.7, 4.9, 5.2, -0.6, 0.55, [800, 1700, 3900], [-2.7, 2.7, -0.6, 0.55]],
	"backsteine": [-0.7, 1.96, 1.05, 1.35, -0.5, 0.5, [400, 800, 1900], [-0.7, 1.96, -0.5, 0.5]],
	"zement": [-0.7, 1.96, 1.0, 1.35, -0.5, 0.5, [700, 5500, 9500], [-0.7, 1.96, -0.5, 0.5]],
	"paletten": [-0.7, 1.96, 1.0, 1.35, -0.5, 0.5, [600, 2100, 2400], [-0.7, 1.96, -0.5, 0.5]],
	"schalbretter": [-0.7, 1.96, 0.6, 1.35, -0.5, 0.5, [300, 800, 1000], [-0.7, 1.96, -0.5, 0.5]],
	"eisen": [-0.7, 1.96, 0.6, 1.35, -0.5, 0.5, [700, 1900, 2700], [-0.7, 1.96, -0.5, 0.5]],
	"mischer": [-0.7, 2.0, 1.1, 1.45, -0.5, 0.5, [1400, 4400, 6000], [-0.7, 2.0, -0.5, 0.5]],
	"kisten": [-1.15, 1.15, 1.95, 2.05, -0.65, 1.67, [900, 1000, 1000], [-1.15, 1.15, -0.65, 1.67]],
	"kies": [-1.15, 1.15, 1.5, 2.05, -1.0, 1.67, [400, 800, 1100], [-1.15, 1.15, -0.95, 1.67]],
	"faesser": [-1.0, 1.0, 0.85, 0.95, -1.0, 1.0, [300, 3700, 5700], [-1.0, 1.0, -1.0, 1.0]],
	"mauer": [-2.55, 2.55, 1.25, 1.35, -0.3, 0.3, [150, 150, 150], [-2.55, 2.55, -0.3, 0.3]],
	"rohre": [-2.5, 2.5, 0.68, 0.72, -0.7, 0.7, [1100, 2100, 3000], [-2.5, 2.5, -0.7, 0.7]],
	"bauzaun": [-5.15, 5.15, 1.95, 2.05, -0.36, 0.36, [200, 800, 1100], []],
	"absperrung": [-1.05, 1.05, 1.0, 1.3, -0.4, 0.4, [350, 650, 800], []],
	"karre": [-0.85, 0.75, 0.6, 0.75, -0.35, 0.35, [550, 1200, 1900], []],
	"kegel": [-0.2, 0.2, 0.65, 0.75, -0.2, 0.2, [150, 300, 400], []],
	"kiste": [-0.67, 0.67, 0.75, 0.85, -0.4, 0.4, [100, 1700, 1900], [-0.67, 0.67, -0.42, 0.42]]}
var fehler := 0


func ok(b: bool, t: String) -> void:
	print("  ok   " if b else "  FEHLER ", t)
	if not b:
		fehler += 1


func _teil(art: String, st: int) -> Netz:
	match art:
		"kran":
			return Kran.bauen(st)
		"bagger":
			return Bagger.bauen(st)
		"container":
			return Cont.lager(Color(0.65, 0.2, 0.12), st)
		"buero":
			return Cont.buero(Color(0.15, 0.35, 0.65), st, true, true)
		"geruest":
			return Geruest.bauen(st)
	return Material_.bauen(art, st)


func _initialize() -> void:
	for art: String in SOLL:
		var s: Array = SOLL[art]
		for st in range(3):
			seed(7)
			var zufall := randi()
			seed(7)
			var b := _teil(art, st)
			ok(randi() == zufall, "%s %d: gemeinsamer Zufall unberührt" % [art, st])
			var g: AABB = b.netz().get_aabb()
			ok(g.position.x >= s[0] and g.end.x <= s[1] and g.end.y >= s[2] and g.end.y <= s[3] and g.position.z >= s[4] and g.end.z <= s[5],
					"%s %d: Masse x %.2f … %.2f, Höhe %.2f, z %.2f … %.2f" % [art, st, g.position.x, g.end.x, g.end.y, g.position.z, g.end.z])
			ok(absf(g.position.y) < 0.03, "%s %d: steht am Boden (%.3f)" % [art, st, g.position.y])
			ok(b.zahl() <= int(s[6][st]), "%s %d: %d Dreiecke" % [art, st, b.zahl()])
			var v := _alle(b, true)
			var n := _alle(b, false)
			var gut := true
			for i in range(v.size()):
				if not v[i].is_finite() or absf(n[i].length() - 1.0) > 0.02:
					gut = false
			ok(gut, "%s %d: Zahlen und Normalen" % [art, st])
			ok(_alle(_teil(art, st), true) == v, "%s %d: zweimal gleich" % [art, st])
			if not (s[7] as Array).is_empty():
				var h: Array = s[7]
				var tief := INF
				for e in v:
					if e.x < h[0] or e.x > h[1] or e.z < h[2] or e.z > h[3]:
						tief = minf(tief, e.y)
				ok(tief > 1.9, "%s %d: neben dem Hindernis nichts unter 1,9 m (%.2f)" % [art, st, tief])
		_strahlen(art)
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


func _alle(b: Netz, orte: bool) -> PackedVector3Array:
	return (b.h._v + b.a._v + b.h._gv + b.a._gv + b.tuecher[0].v + b.tuecher[1].v) if orte else (b.h._n + b.a._n + b.h._gn + b.a._gn + b.tuecher[0].n + b.tuecher[1].n)


func _strahlen(art: String) -> void:
	var b := _teil(art, 1)
	var v := b.h._v + b.a._v
	var n := b.h._n + b.a._n
	var g: AABB = b.netz().get_aabb()
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var treffer := 0
	var falsch := 0
	var wo := []
	for i in range(120):
		var ziel := g.position + g.size * Vector3(r.randf_range(0.03, 0.97), r.randf_range(0.1, 0.95), r.randf_range(0.03, 0.97))
		var w := r.randf() * TAU
		var d := Vector3(cos(w), r.randf_range(-0.7, 0.0), sin(w)).normalized()
		var von := ziel - d * 30.0
		var best := INF
		var k := -1
		for j in range(0, v.size(), 3):
			var m := v[j] - von
			if (m - d * m.dot(d)).length_squared() > maxf(0.01, 1.01 * maxf(v[j].distance_squared_to(v[j + 1]), v[j].distance_squared_to(v[j + 2]))):
				continue
			var p = Geometry3D.ray_intersects_triangle(von, d, v[j], v[j + 1], v[j + 2])
			if p != null and von.distance_to(p) < best:
				best = von.distance_to(p)
				k = j
		if k < 0:
			continue
		treffer += 1
		if (n[k] + n[k + 1] + n[k + 2]).normalized().dot(d) > 0.15:
			falsch += 1
			wo.append((von + d * best).snapped(Vector3.ONE * 0.01))
	ok(falsch <= treffer / 50, "%s: %d Strahlen von aussen, %d auf Rückseiten %s" % [art, treffer, falsch, wo.slice(0, 5)])
