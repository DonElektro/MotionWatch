extends SceneTree
## Werkzeug (kein Test): rechnet die Wege der Tagestouren (simulator3d/scripts/erkunden_touren.gd, WEGE) auf der Landschaft des
## Bergtals neu - nach jeder Änderung am Gelände, an Bäumen oder Gebäuden, wenn erkunden_touren_test.gd rot ist.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_touren_wege.gd" -- --no-update --no-tour
## Eine Tour allein (rund 2 bis 3 min je Tour): TOUREN=kapelle davor setzen. Gitter 2 m, A*: Steigung höchstens MAX_STEIL (die Figur schafft 1.25), Abstand zu Hindernissen, kein See, Bäche möglichst
## selten, am liebsten auf den Wanderwegen und der Strasse. Ausgabe: «WEG <id> [Vector2(…), …]» (Tal-Meter) zum Einsetzen.

const Bt = preload("res://scripts/bergtal.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const G := 2.0
const RAND := 90.0
const MAX_STEIL := 0.95
# id -> die Stationen (Tal-Meter): Start, Funde, Ziel
const STATIONEN := {
	"see": [Vector2(66, -4), Vector2(-195, -588), Vector2(107, -424), Vector2(66, -4)],
	"kapelle": [Vector2(66, -4), Vector2(214, -334), Vector2(210, -693)],
	"gletscher": [Vector2(66, -4), Vector2(256, 249), Vector2(486, 285), Vector2(441, 212), Vector2(486, 285), Vector2(641, 440)],
	"pass": [Vector2(66, -4), Vector2(28, 794), Vector2(-26, 846), Vector2(2, 897)]}

var main
var b
var _wege: Array = []                                      # [a, c] segments of trails and the road


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _h(q: Vector2) -> float:
	var w: Vector3 = b.WG(q.x, q.y)
	return main.ground_y(w.x, w.z)


func _frei(q: Vector2, rad: float) -> bool:
	var w: Vector3 = b.WG(q.x, q.y)
	return main.keep_out(Vector2(w.x, w.z), rad, true, true).distance_to(Vector2(w.x, w.z)) < 0.01


func _wasser(q: Vector2) -> String:
	return str(Welt.wasser(main, b.WG(q.x, q.y)).get("art", ""))


func kante_ok(a: Vector2, c: Vector2) -> bool:
	"""a straight piece: every 0.4 m, both ways not too steep, nothing in the way, no lake"""
	var L := a.distance_to(c)
	var n := maxi(1, int(ceil(L / 0.4)))
	var alt := _h(a)
	for i in range(1, n + 1):
		var q := a.lerp(c, float(i) / n)
		var h := _h(q)
		if absf(h - alt) > MAX_STEIL * L / n or not _frei(q, 0.45) or _wasser(q) in ["see", "flaeche"]:
			return false
		alt = h
	return true


func _weg_nah(q: Vector2) -> bool:
	for s in _wege:
		if Geometry2D.get_closest_point_to_segment(q, s[0], s[1]).distance_squared_to(q) < 9.0:
			return true
	return false


func _bein(a: Vector2, c: Vector2) -> PackedVector2Array:
	var lo := Vector2(minf(a.x, c.x), minf(a.y, c.y)) - Vector2(RAND, RAND)
	var hi := Vector2(maxf(a.x, c.x), maxf(a.y, c.y)) + Vector2(RAND, RAND)
	var nx := int((hi.x - lo.x) / G) + 1
	var nz := int((hi.y - lo.y) / G) + 1
	var st := AStar2D.new()
	st.reserve_space(nx * nz)
	for j in range(nz):
		for i in range(nx):
			var q := lo + Vector2(i, j) * G
			if not _frei(q, 0.7):
				continue
			var ws := _wasser(q)
			if ws in ["see", "flaeche"]:
				continue
			st.add_point(j * nx + i, q, (1.0 if _weg_nah(q) else 2.4) * (3.0 if ws == "bach" else 1.0))
	for j in range(nz):
		for i in range(nx):
			var id := j * nx + i
			if not st.has_point(id):
				continue
			for d in [[1, 0], [0, 1], [1, 1], [-1, 1]]:
				var i2: int = i + int(d[0])
				var id2: int = (j + int(d[1])) * nx + i2
				if i2 >= 0 and i2 < nx and st.has_point(id2) and absf(_h(st.get_point_position(id)) - _h(st.get_point_position(id2))) < MAX_STEIL * G * 1.45 \
						and kante_ok(st.get_point_position(id), st.get_point_position(id2)):
					st.connect_points(id, id2)
	var p := st.get_point_path(st.get_closest_point(a), st.get_closest_point(c))
	print("BEIN ", a, " -> ", c, ": ", p.size(), " Punkte; Start ab ", st.get_point_position(st.get_closest_point(a)), " Ziel ", st.get_point_position(st.get_closest_point(c)))
	return p


func _kurz(p: PackedVector2Array) -> Array:
	"""fewer points: as far as the straight piece (at most 24 m) stays walkable"""
	var out := [p[0]]
	var i := 0
	while i < p.size() - 1:
		var k := i + 1
		for j in range(mini(p.size() - 1, i + 12), i + 1, -1):
			if kante_ok(p[i], p[j]):
				k = j
				break
		out.append(p[k])
		i = k
	return out


func _run() -> void:
	await create_timer(2.0, true, false, true).timeout
	main.eco_idle = false
	main.bt_season = "sommer"                                  # (in winter the lakes are ice: ways over them)
	main.set_scene("bergtal")
	await create_timer(3.0, true, false, true).timeout
	b = main.scenes.data["bergtal"]
	for tr in Bt.TRAILS:
		for i in range((tr[1] as Array).size() - 1):
			_wege.append([tr[1][i], tr[1][i + 1]])
	var nur := OS.get_environment("TOUREN")                 # e.g. TOUREN=kapelle,see: only these (one takes about 3 minutes)
	for id in STATIONEN:
		if nur != "" and not id in nur.split(","):
			continue
		var S: Array = STATIONEN[id]
		var weg := []
		var gut := true
		for i in range(S.size() - 1):
			var p := _bein(S[i], S[i + 1])
			if p.is_empty():
				gut = false
				print("KEIN WEG ", id, " ", S[i], " -> ", S[i + 1])
				continue
			var k := _kurz(p)
			if not weg.is_empty():
				k = k.slice(1)
			weg.append_array(k)
		var L := 0.0
		for i in range(weg.size() - 1):
			L += (weg[i] as Vector2).distance_to(weg[i + 1])
		print("WEG ", id, " ", "ok" if gut else "UNVOLLSTAENDIG", " ", int(L), " m, ", weg.size(), " Punkte: ",
				", ".join(weg.map(func(v): return "Vector2(%s, %s)" % [str(snappedf(v.x, 0.1)), str(snappedf(v.y, 0.1))])))
	quit()
