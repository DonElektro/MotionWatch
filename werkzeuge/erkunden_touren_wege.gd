extends SceneTree
## Werkzeug (kein Test): rechnet die Wege der Tagestouren (simulator3d/scripts/erkunden_touren.gd, WEGE) auf der Landschaft des
## Bergtals neu - nach jeder Änderung am Gelände, an Bäumen oder Gebäuden, wenn erkunden_touren_test.gd rot ist.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_touren_wege.gd" -- --no-update --no-tour
## Eine Tour allein : TOUREN=kapelle davor setzen. Gitter 2 m, A*: Steigung höchstens MAX_STEIL (die Figur schafft 1.25), Abstand zu Hindernissen, kein See, Bäche möglichst
## selten, am liebsten auf den Wanderwegen und der Strasse. Ausgabe: «WEG <id> [Vector2(…), …]» (Tal-Meter) zum Einsetzen.

const Bt = preload("res://scripts/bergtal.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const G := 2.0
const RAND := 70.0
const SPERRE := 1.0e6
const MAX_STEIL := 0.95
# id -> die Stationen (Tal-Meter): Start, Funde, Ziel
const STATIONEN := {
	"see": [Vector2(66, -4), Vector2(-195, -588), Vector2(107, -424), Vector2(66, -4)],
	"kapelle": [Vector2(66, -4), Vector2(214, -334), Vector2(210, -693)],
	"gletscher": [Vector2(66, -4), Vector2(256, 249), Vector2(486, 285), Vector2(641, 440)],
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


var _zellen := {}                                           # Vector2i (0.5 m) -> bool


func _zelle_ok(k: Vector2i) -> bool:
	"""free, no lake, and not steep in ANY direction (a way slanting over a bank looks gentle, one step beside it is a wall)"""
	if not _zellen.has(k):
		var q := Vector2(k) * 0.5
		var gut := _frei(q, 0.5) and not _wasser(q) in ["see", "flaeche"]
		if gut:
			var gx := _h(q + Vector2(0.4, 0)) - _h(q - Vector2(0.4, 0))
			var gz := _h(q + Vector2(0, 0.4)) - _h(q - Vector2(0, 0.4))
			gut = Vector2(gx, gz).length() / 0.8 <= MAX_STEIL
		_zellen[k] = gut
	return _zellen[k]


func kante_ok(a: Vector2, c: Vector2) -> bool:
	"""a straight piece: every 0.5 m a good cell"""
	var n := maxi(1, int(ceil(a.distance_to(c) / 0.5)))
	for i in range(n + 1):
		if not _zelle_ok(Vector2i((a.lerp(c, float(i) / n) * 2.0).round())):
			return false
	return true


func kosten(a: Vector2, c: Vector2) -> float:
	if not kante_ok(a, c):
		return SPERRE
	return a.distance_to(c) * (1.0 if _weg_nah(c) else 2.4) * (3.0 if _wasser(c) == "bach" else 1.0)


class Netz extends AStar2D:
	## the edges are checked only where the search comes by
	var w

	func _compute_cost(u: int, v: int) -> float:
		return w.kosten(get_point_position(u), get_point_position(v))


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
	var st := Netz.new()
	st.w = self
	st.reserve_space(nx * nz)
	for j in range(nz):
		for i in range(nx):
			st.add_point(j * nx + i, lo + Vector2(i, j) * G)
	for j in range(nz):
		for i in range(nx):
			for d in [[1, 0], [0, 1], [1, 1], [-1, 1]]:
				if i + int(d[0]) >= 0 and i + int(d[0]) < nx and j + int(d[1]) < nz:
					st.connect_points(j * nx + i, (j + int(d[1])) * nx + i + int(d[0]))
	var ia := _start(st, a)
	var ic := _start(st, c)
	var p := st.get_point_path(ia, ic)
	for i in range(p.size() - 1):
		if not kante_ok(p[i], p[i + 1]):
			print("GESPERRT bei ", p[i])
			return PackedVector2Array()
	print("BEIN ", a, " -> ", c, ": ", p.size(), " Punkte; Start ab ", st.get_point_position(ia), " Ziel ", st.get_point_position(ic))
	return p


func _start(st: AStar2D, q: Vector2) -> int:
	"""the nearest good point of the grid"""
	var best := -1
	var bd := INF
	for id in st.get_point_ids():
		var d := st.get_point_position(id).distance_squared_to(q)
		if d < bd and d < 144.0 and _zelle_ok(Vector2i((st.get_point_position(id) * 2.0).round())):
			bd = d
			best = id
	return best


func _fein(a: Vector2, c: Vector2) -> bool:
	"""nothing in the way every 0.2 m (the corner of a wall between two cells)"""
	var n := maxi(1, int(ceil(a.distance_to(c) / 0.2)))
	return range(n + 1).all(func(i): return _frei(a.lerp(c, float(i) / n), 0.45))


func _kurz(p: PackedVector2Array) -> Array:
	"""fewer points: as far as the straight piece (at most 24 m) stays walkable"""
	var out := [p[0]]
	var i := 0
	while i < p.size() - 1:
		var k := i + 1
		for j in range(mini(p.size() - 1, i + 12), i + 1, -1):
			if kante_ok(p[i], p[j]) and _fein(p[i], p[j]):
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
