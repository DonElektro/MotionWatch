extends Node3D
## Grafik Schritt 4 «Streuobjekte», Nahfeld im Bergtal (auch Grossvater und «Verschollen im Bergtal»): Grasbüschel und
## Alpenblumen rund um die Kamera und rund um den Lagerplatz. Die Wiese war vorher ein glatter, grüner Teppich; kleine Dinge
## im ganzen Tal (4 km²) fest zu verteilen geht nicht (Millionen), darum wandern sie mit: Felder von 12 m, die nahen werden
## gebaut (eins pro Bild), die fernen wieder freigegeben. Jedes Feld ist aus seinem Ort berechnet (immer gleich, egal von wo
## man kommt). Farbe = Farbe des Bodens an der Stelle (Zonen-Farbe, Jahreszeit, dieselben Flecken wie bergtal_boden.gdshader),
## darum stehen die Büschel nicht «aufgesetzt» auf der Wiese. Am Rand werden sie einzeln kleiner (kein Strich).
## Nur wenn boden_streu.gd on() gilt (Foto-Texturen, ab Qualität «mittel», nie Lite / Web); im Winter nichts.

const Streu = preload("res://scripts/boden_streu.gd")

const CELL := 12.0
const R_CAM := {"medium": 36.0, "high": 48.0}       # Sichtweite der Büschel um die Kamera (m)
const R_SPOT := 24.0                                # immer da: rund um den Lagerplatz (die Kameras von MoveEye)
const DICHTE := {"medium": 3.6, "high": 5.0}        # Büschel je m² auf der Wiese (weiter weg stehen im Shader weniger)
const R_STEIN := 26.0                               # Sichtweite der kleinen Steine (Geröll, Ufer, Bach)
const STEINE := 0.45                                # Stein-Gruppen je m² auf Geröll

var bt
var m
var BT
var cells := {}                 # Vector2i -> Array of nodes
var todo: Array = []
var _last := Vector2(1e9, 1e9)
var _r := 40.0
var _dichte := 1.15
var _mat_g: ShaderMaterial
var _nz: FastNoiseLite
var _flowers := true
var n_tufts := 0
var n_flowers := 0
var n_stones := 0
var _wind := -1.0
var stat := {}                   # Tests: warum Büschel wegfallen (Zählung je Grund)
var _mat_s: ShaderMaterial
var merk = null                  # tests: an Array -> every place planted (Vector2); without a graphics card a MultiMesh gives no transforms back
var nichts_bei := Callable()     # (Vector2) -> bool: nothing of ours there (frei_halten)
var focus_cam: Camera3D = null   # Bildwerkzeuge: diese Kamera statt der des Fensters

static var _tuft: Array = []


static func tuft_mesh(v: int) -> ArrayMesh:
	"""ein Grasbüschel: drei gekreuzte und zwei kleinere, oben geneigte Flächen mit der Halm-Textur (texturen/boden_halme.png,
	je rund 100 Halme - dicht wie eine Wiese bei nur 10 Dreiecken). Ecken-Farbe: rgb = Helligkeit, a = Höhe (0 Fuss, 1 oben:
	Wind, Farbe). v = 0 hoch (Wiese, 0,34 m), 1 kurz (Weide, Alp, 0,22 m)"""
	if _tuft.size() > v and _tuft[v] != null:
		return _tuft[v]
	_tuft.resize(maxi(_tuft.size(), v + 1))
	var r := RandomNumberGenerator.new()
	r.seed = 5150 + v * 17
	var vv := PackedVector3Array()
	var nn := PackedVector3Array()
	var cc := PackedColorArray()
	var uv := PackedVector2Array()
	var hh := 0.34 if v == 0 else 0.22
	for q in range(5):
		# three big ones crossed, two smaller ones beside them at other angles (seen from above: no neat star)
		var a := PI * q / 3.0 + r.randf_range(-0.25, 0.25) if q < 3 else r.randf() * PI
		var d := Vector3(cos(a), 0, sin(a))
		var nrm := Vector3(-sin(a), 0, cos(a))
		var w := r.randf_range(0.34, 0.42) if q < 3 else r.randf_range(0.2, 0.27)
		var c := nrm * r.randf_range(-0.06, 0.06) if q < 3 else Vector3(r.randf_range(-0.3, 0.3), 0, r.randf_range(-0.3, 0.3))
		var lean := nrm * (r.randf_range(0.08, 0.2) * (1.0 if r.randf() < 0.5 else -1.0)) * hh / 0.34 + d * r.randf_range(-0.05, 0.05)
		var h := hh * r.randf_range(0.85, 1.1) * (1.0 if q < 3 else 0.75)
		var sh := r.randf_range(0.9, 1.08)
		var u0 := 0.0 if q % 2 == 0 else 1.0                          # every second one mirrored
		var u1 := 1.0 - u0
		var bl := c - d * w
		var br := c + d * w
		var tl := c - d * w * 1.08 + Vector3(0, h, 0) + lean
		var tr := c + d * w * 1.08 + Vector3(0, h, 0) + lean
		var pts := [bl, br, tr, bl, tr, tl]
		var uvs := [Vector2(u0, 1), Vector2(u1, 1), Vector2(u1, 0), Vector2(u0, 1), Vector2(u1, 0), Vector2(u0, 0)]
		var hs := [0.0, 0.0, 1.0, 0.0, 1.0, 1.0]
		for k in range(6):
			vv.append(pts[k])
			nn.append(Vector3.UP)
			cc.append(Color(sh, sh, sh, float(hs[k])))
			uv.append(uvs[k])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vv
	arr[Mesh.ARRAY_NORMAL] = nn
	arr[Mesh.ARRAY_COLOR] = cc
	arr[Mesh.ARRAY_TEX_UV] = uv
	var me := ArrayMesh.new()
	me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_tuft[v] = me
	return me


func setup(bt_) -> void:
	bt = bt_
	m = bt.m
	BT = bt.get_script()
	name = "boden_nah"
	var q := str(m.quality)
	_r = float(R_CAM.get(q, R_CAM["high"]))
	_dichte = float(DICHTE.get(q, DICHTE["high"]))
	_flowers = bt.season in ["fruehling", "sommer", "herbst"]
	_nz = FastNoiseLite.new()
	_nz.seed = 77
	_nz.frequency = 1.0 / 45.0
	_mat_g = ShaderMaterial.new()
	_mat_g.shader = load("res://shaders/halme_nah.gdshader")
	_mat_g.set_shader_parameter("noise_tex", m.noise_tex)
	_mat_g.set_shader_parameter("t_halme", load("res://texturen/boden_halme.png"))
	_mat_g.set_shader_parameter("fade_far", _r)
	_mat_g.set_shader_parameter("tal_inv", bt.tal.transform.affine_inverse())
	Streu.flower_mat(m).set_shader_parameter("fade_far", _r)
	var gt = bt._gm.get_shader_parameter("grass_tint") if bt._gm != null else null
	_mat_g.set_shader_parameter("grass_tint", gt if gt != null else Vector3.ONE)
	Streu.weather_mats(m, [_mat_g, Streu.flower_mat(m)], true)
	_mat_s = Streu.rock_mat(m, Streu.GEROELL_TINT, false)
	# the place of MoveEye: always there
	for k in _wanted(bt.spot_xz, R_SPOT):
		_build(k)


func frei_halten(wo: Callable) -> void:
	"""wo(Vector2 in the valley) -> true = nothing grows or lies there from now on; Callable() = everywhere again. Kapitel 4: its gorge is cut
	into the valley, our flat stones and tufts were planted at the old height and hung in the air (24.12.2026)"""
	var alt := nichts_bei
	nichts_bei = wo
	for k in cells.keys():
		var trifft := false
		for j in range(7):
			for i in range(7):
				var p := Vector2((k.x + i / 6.0) * CELL, (k.y + j / 6.0) * CELL)
				trifft = trifft or (wo.is_valid() and wo.call(p)) or (alt.is_valid() and alt.call(p))
		if trifft:
			for n in cells[k]:
				(n as Node).queue_free()
			cells.erase(k)
	_last = Vector2(1e9, 1e9)


func _leer(x: float, z: float) -> bool:
	"""asked right before something is planted at (x, z)"""
	if nichts_bei.is_valid() and nichts_bei.call(Vector2(x, z)):
		return true
	if merk != null:
		merk.append(Vector2(x, z))
	return false


func _wanted(c: Vector2, r: float) -> Array:
	var out := []
	var i0 := int(floor((c.x - r) / CELL))
	var i1 := int(floor((c.x + r) / CELL))
	var j0 := int(floor((c.y - r) / CELL))
	var j1 := int(floor((c.y + r) / CELL))
	for j in range(j0, j1 + 1):
		for i in range(i0, i1 + 1):
			var mid := Vector2((i + 0.5) * CELL, (j + 0.5) * CELL)
			if mid.distance_to(c) < r + CELL * 0.71:
				out.append(Vector2i(i, j))
	return out


func _process(_dt: float) -> void:
	if bt == null or not is_instance_valid(bt.tal):
		return
	var cam := get_viewport().get_camera_3d()
	if focus_cam != null and is_instance_valid(focus_cam):
		cam = focus_cam
	if cam == null:
		cam = m.view_cam
	if cam == null:
		return
	if absf(float(m.wind) - _wind) > 0.5:                # wind for the tufts and flowers (gusts: wind_fx.gd blade_mats)
		_wind = float(m.wind)
		_mat_g.set_shader_parameter("wind", maxf(_wind, 0.01))
		Streu.flower_mat(m).set_shader_parameter("wind", maxf(_wind, 0.01))
	var lp: Vector3 = bt.tal.global_transform.affine_inverse() * cam.global_position
	var c := Vector2(lp.x, lp.z)
	if c.distance_to(_last) > 2.0:
		_last = c
		_mat_g.set_shader_parameter("tal_inv", bt.tal.global_transform.affine_inverse())
		var want := {}
		for k in _wanted(c, _r):
			want[k] = true
		for k in _wanted(bt.spot_xz, R_SPOT):
			want[k] = true
		for k in cells.keys():
			if not want.has(k):
				var mid := Vector2((k.x + 0.5) * CELL, (k.y + 0.5) * CELL)
				if mid.distance_to(c) > _r + CELL * 1.6:        # (a little later than built: no flicker at the edge)
					for n in cells[k]:
						(n as Node).queue_free()
					cells.erase(k)
		todo.clear()
		for k in want:
			if not cells.has(k):
				todo.append(k)
		todo.sort_custom(func(a, b): return Vector2((a.x + 0.5) * CELL, (a.y + 0.5) * CELL).distance_squared_to(c) \
				> Vector2((b.x + 0.5) * CELL, (b.y + 0.5) * CELL).distance_squared_to(c))
	# the nearest missing cells first; many at once only when far too few are there (start, jump of the camera)
	var n := 6 if todo.size() > 20 else 1
	while n > 0 and not todo.is_empty():
		_build(todo.pop_back())
		n -= 1


func fill_now() -> void:
	"""Tests / Bilder: alles Fehlende sofort bauen"""
	_last = Vector2(1e9, 1e9)
	_process(0.0)
	while not todo.is_empty():
		_build(todo.pop_back())


func _h(x: float, z: float) -> float:
	"""the height exactly like the drawn mesh (two triangles per 4-m cell, bergtal.gd chunk_mesh)"""
	var N: int = BT.N
	var u: float = clampf((x - BT.LO) / BT.STEP, 0.0, N - 1.001)
	var v: float = clampf((z - BT.LO) / BT.STEP, 0.0, N - 1.001)
	var i := int(u)
	var j := int(v)
	var fu := u - i
	var fv := v - j
	var hm: PackedFloat32Array = BT._hm
	var k := j * N + i
	if fu + fv <= 1.0:
		return hm[k] + fu * (hm[k + 1] - hm[k]) + fv * (hm[k + N] - hm[k])
	return hm[k + N + 1] + (1.0 - fu) * (hm[k + N] - hm[k + N + 1]) + (1.0 - fv) * (hm[k + 1] - hm[k + N + 1])


func _col(x: float, z: float) -> Color:
	"""the colour of the ground there (the 8-m colours of bergtal.gd, bilinear like the mesh draws them)"""
	var u: float = clampf((x - BT.LO) / 8.0, 0.0, BT.NC - 1.001)
	var v: float = clampf((z - BT.LO) / 8.0, 0.0, BT.NC - 1.001)
	var i := int(u)
	var j := int(v)
	var k: int = j * BT.NC + i
	var cl: PackedColorArray = BT._col
	return cl[k].lerp(cl[k + 1], u - i).lerp(cl[k + BT.NC].lerp(cl[k + BT.NC + 1], u - i), v - j)


func _platz_rand(x: float, z: float) -> float:
	"""0 = am Lagerplatz (4 m um das Zelt bzw. die ganze Fläche eines Platzes: place_c, place_r), 1 = ab 9,5 m weiter draussen,
	dazwischen allmählich, mit unregelmässigem Rand"""
	var d := Vector2(x, z).distance_to(bt.place_c) - (float(bt.place_r) + 2.5 if float(bt.place_r) > 0.0 else 4.0)
	if d <= 0.0:
		return 0.0
	return smoothstep(0.0, 1.0, clampf(d / 9.5 + 0.35 * _nz.get_noise_2d(x * 4.0, z * 4.0), 0.02, 1.0))


func _busy(x: float, z: float) -> bool:
	"""wie bergtal.gd _busy, aber ohne den Kreis um den Lagerplatz selbst (dort gilt _platz_rand: kein Strich im Gras)"""
	for b in bt._busy_pts:
		if (b[0] as Vector2) == bt.place_c and is_equal_approx(float(b[1]), maxf(9.0, float(bt.place_r) + 6.0)):
			continue
		if Vector2(x, z).distance_to(b[0]) < float(b[1]):
			return true
	return false


func _build(key: Vector2i) -> void:
	cells[key] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key) ^ 0x51f3
	var x0 := key.x * CELL
	var z0 := key.y * CELL
	var tufts := [[], []]            # [transforms, colours] per variant
	var cols := [[], []]
	var fl := {}
	# the kind of ground on a 3-m grid inside the cell (zone, forest, stream: slow to ask)
	var SUB := 4
	var ss := CELL / SUB
	var kind := []
	var any_grass := false
	var any_stone := false
	for b in range(SUB):
		for a in range(SUB):
			var sx := x0 + (a + 0.5) * ss
			var sz := z0 + (b + 0.5) * ss
			var zn: String = BT.zone(sx, sz)
			var h: float = BT.H(sx, sz)
			var info := {"zn": zn, "h": h, "grass": zn in ["meadow", "pasture", "flowers", "boulders"],
					"land": not zn in ["lake", "glacier", "moor"]}
			if info["land"]:
				info["fk"] = bt.forest_k(sx, sz, h)
				info["sd"] = Streu._stream_d(BT, sx, sz)
				info["busy"] = _busy(sx, sz)
				var sp := 0.02
				if zn in ["scree", "boulders", "shore"]:
					sp = 1.0
				elif bt.cone_at(sx, sz) > 0.2:
					sp = 0.7
				info["stone"] = sp
				any_grass = any_grass or (info["grass"] and not info["busy"])
				any_stone = any_stone or sp > 0.1 or (info["sd"] as Vector2).x < 12.0
			kind.append(info)
	var n := int(round(CELL * CELL * _dichte)) if any_grass else 0
	for i in range(n):
		var x := x0 + rng.randf() * CELL
		var z := z0 + rng.randf() * CELL
		var r1 := rng.randf()
		var r2 := rng.randf()
		var rot := rng.randf() * TAU
		var info: Dictionary = kind[mini(int((z - z0) / ss), SUB - 1) * SUB + mini(int((x - x0) / ss), SUB - 1)]
		if not info["grass"] or info["busy"]:
			stat["zone_busy"] = int(stat.get("zone_busy", 0)) + 1
			continue
		# the flat area of a place (its own ground, tent, bench): no tufts there, and around it they begin few and low -
		# a dense edge along the 3-m grid looked like the bank of a pond
		var rand := _platz_rand(x, z)
		if r1 >= rand:
			stat["platz"] = int(stat.get("platz", 0)) + 1
			continue
		var fk: float = info["fk"]
		var sd: Vector2 = info["sd"]
		if sd.x < 9.0:
			sd = Streu._stream_d(BT, x, z)
			if sd.x < sd.y + 0.5:
				stat["bach"] = int(stat.get("bach", 0)) + 1
				continue
		# fewer under the trees, high up and in the boulder field
		var keep := (1.0 - 0.75 * smoothstep(0.25, 0.7, fk)) * (1.0 - 0.6 * smoothstep(520.0, 700.0, float(info["h"])))
		if info["zn"] == "boulders":
			keep *= 0.45
		if r1 > keep:
			stat["wald_hoch"] = int(stat.get("wald_hoch", 0)) + 1
			continue
		var c := _col(x, z)
		if c.g - c.b < 0.13 or c.a < 0.5:                           # not green there (scree cone, shore, rock band)
			stat["farbe"] = int(stat.get("farbe", 0)) + 1
			continue
		# not where the shader draws rock or a bank (the same steepness: the smoothed normal of the mesh over 8 m and the
		# steeper one-sided slope over 4 m, bergtal_boden.gdshader «slope»); the small bumps of the meadow keep their grass
		var y := _h(x, z)
		var hx1 := _h(x + 4.0, z) - y
		var hx0 := y - _h(x - 4.0, z)
		var hz1 := _h(x, z + 4.0) - y
		var hz0 := y - _h(x, z - 4.0)
		var s_mesh := 1.0 - Vector3(-(hx1 + hx0), 8.0, -(hz1 + hz0)).normalized().y
		var s_steep := 1.0 - Vector3(-(hx1 if absf(hx1) > absf(hx0) else hx0), 4.0, -(hz1 if absf(hz1) > absf(hz0) else hz0)).normalized().y
		var sg := maxf(s_mesh, s_steep)
		var steep_k := smoothstep(0.24, 0.42, sg)
		var slope := lerpf(s_mesh, sg, 0.75 * steep_k)
		if slope > 0.2 + 0.08 * r2 or smoothstep(0.2, 0.4, sg - s_mesh) * steep_k > 0.35:
			stat["steil"] = int(stat.get("steil", 0)) + 1
			continue
		if bt._near_way(x, z, 1.1):
			stat["weg"] = int(stat.get("weg", 0)) + 1
			continue
		stat["ok"] = int(stat.get("ok", 0)) + 1
		# the tuft stands on the slope (its «up» = the ground: lit like the ground under it)
		var e := 0.6
		var nrm := Vector3(_h(x - e, z) - _h(x + e, z), 2.0 * e, _h(x, z - e) - _h(x, z + e)).normalized()
		var short: bool = float(info["h"]) > 430.0 or r2 < (0.6 if info["zn"] == "pasture" else 0.25)
		var patch := _nz.get_noise_2d(x * 3.1, z * 3.1)             # taller in patches (~15 m)
		var sc := rng.randf_range(0.75, 1.25) * (1.0 + 0.3 * patch) * lerpf(0.45, 1.0, rand)
		var bx := Vector3(cos(rot), 0, sin(rot))
		bx = (bx - nrm * bx.dot(nrm)).normalized()
		var bz := bx.cross(nrm).normalized()
		var bs := Basis(bx * sc, nrm * sc * rng.randf_range(0.8, 1.25), bz * sc)
		var v := 1 if short else 0
		if _leer(x, z):
			continue
		tufts[v].append(Transform3D(bs, Vector3(x, maxf(y, BT.H(x, z)) - 0.015, z)))
		cols[v].append(Color(c.r, c.g, c.b, 1.0))
	# small stones: on scree, in the boulder field, on shores, below the walls, in and along the streams
	var stones := {}
	var ns := int(round(CELL * CELL * STEINE)) if any_stone else 0
	for i in range(ns):
		var x := x0 + rng.randf() * CELL
		var z := z0 + rng.randf() * CELL
		var r1 := rng.randf()
		var rot := rng.randf() * TAU
		var sc := rng.randf_range(0.6, 1.5)
		var info: Dictionary = kind[mini(int((z - z0) / ss), SUB - 1) * SUB + mini(int((x - x0) / ss), SUB - 1)]
		if not info["land"] or info["busy"] or _platz_rand(x, z) <= 0.0:
			continue
		var sp: float = info["stone"]
		var sd: Vector2 = info["sd"]
		var wet := false
		if sd.x < 12.0:
			sd = Streu._stream_d(BT, x, z)
			if sd.x < sd.y + 2.5:
				sp = maxf(sp, 0.5 if sd.x < sd.y else 0.25)
				wet = sd.x < sd.y
		if r1 > sp or bt._near_way(x, z, 1.0):
			continue
		var v := rng.randi() % 3
		if _leer(x, z):
			continue
		if not stones.has(v):
			stones[v] = []
		stones[v].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3(sc, sc * 0.9, sc)), Vector3(x, _h(x, z) - (0.07 if wet else 0.015) * sc, z)))
	for v in stones:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Streu.pebbles_mesh(v)
		mm.instance_count = (stones[v] as Array).size()
		for i in range(mm.instance_count):
			mm.set_instance_transform(i, stones[v][i])
		_add(key, mm, _mat_s, R_STEIN)
		n_stones += mm.instance_count
	for v in range(2):
		if (tufts[v] as Array).is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = tuft_mesh(v)
		mm.instance_count = (tufts[v] as Array).size()
		for i in range(mm.instance_count):
			mm.set_instance_transform(i, tufts[v][i])
			mm.set_instance_color(i, cols[v][i])
		_add(key, mm, _mat_g, _r)
		n_tufts += mm.instance_count
	# flowers in patches (spring, summer; a few late ones in autumn)
	if _flowers:
		var nf := int(round(CELL * CELL * 0.5))
		for i in range(nf):
			var x := x0 + rng.randf() * CELL
			var z := z0 + rng.randf() * CELL
			var r1 := rng.randf()
			var rot := rng.randf() * TAU
			var sc := rng.randf_range(0.8, 1.35)
			var info: Dictionary = kind[mini(int((z - z0) / ss), SUB - 1) * SUB + mini(int((x - x0) / ss), SUB - 1)]
			if not info["grass"] or info["busy"] or float(info["fk"]) > 0.3 or float(info["h"]) > 720.0 or info["zn"] == "boulders":
				continue
			var patch := _nz.get_noise_2d(x, z)
			var p2 := _nz.get_noise_2d(x * 6.0 + 90.0, z * 6.0)      # small groups inside the big patches
			var fp := 0.75 * smoothstep(0.05, 0.5, patch) * smoothstep(-0.25, 0.35, p2) + (0.5 if info["zn"] == "flowers" else 0.0) + 0.02
			if bt.season == "herbst":
				fp *= 0.25
			if r1 > fp or bt._near_way(x, z, 0.9):
				continue
			var sd: Vector2 = info["sd"]
			if sd.x < 9.0 and Streu._stream_d(BT, x, z).x < sd.y + 0.6:
				continue
			var c := _col(x, z)
			if c.g - c.b < 0.13 or c.a < 0.5 or absf(_h(x + 1.5, z) - _h(x - 1.5, z)) + absf(_h(x, z + 1.5) - _h(x, z - 1.5)) > 2.0:
				continue
			var v := 3 if bt.season == "herbst" else (0 if p2 > 0.2 else (1 if float(info["h"]) < 300.0 else 2))
			if _leer(x, z):
				continue
			if not fl.has(v):
				fl[v] = []
			fl[v].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * sc), Vector3(x, _h(x, z) - 0.02, z)))
		for v in fl:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Streu.flowers_mesh(v)
			mm.instance_count = (fl[v] as Array).size()
			for i in range(mm.instance_count):
				mm.set_instance_transform(i, fl[v][i])
			_add(key, mm, Streu.flower_mat(m), _r)
			n_flowers += mm.instance_count


func _add(key: Vector2i, mm: MultiMesh, mat: Material, r: float) -> void:
	var vis := MultiMeshInstance3D.new()
	vis.multimesh = mm
	vis.layers = 1
	vis.material_override = mat
	vis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vis.visibility_range_end = r + CELL * 0.71 + 2.0
	add_child(vis)
	(cells[key] as Array).append(vis)
	if mat != _mat_s and m.boden_frei != null:               # not through the floor of a tent (Nr. sim-86)
		m.boden_frei.neu(vis)
