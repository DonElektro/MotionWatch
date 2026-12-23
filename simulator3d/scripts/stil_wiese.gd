extends Node3D
## Stil «Landschaft» (Probestück 23.12.2026), Teil Boden und Wiese, für offene Täler auf einem 4-m-Höhenraster (Kapitel 6):
##   * boden(): das Bodennetz tiefer gelegt (der Knoten steht dafür höher) – bergtal_boden.gdshader malt ab 300 m steinige Alp,
##     die Täler der Kapitel 6 und 7 liegen auf 540 bis 690 m; so wird die Wiese saftig, ohne den Shader zu ändern. Dazu satteres,
##     fleckiges Grün statt eines Farbtons.
##   * Nahfeld: Grasbüschel und Blumen in Feldern von 12 m rund um die Kamera (Idee und Netze von boden_nah.gd, Dichte wie Kapitel 7);
##     nicht auf dem Weg, im Bach und auf Fels. Kapitel 7 stellt alles fest auf – das geht im engen Schlauch, nicht in einem Tal von
##     1,2 × 1,2 km. Farbe = Farbe des Bodens dort. «einfach»: 20 m weit und dünn.
## Benutzung: var w = StilWiese.new(); holder.add_child(w); w.aufsetzen(welt, {hoehe, farbe, dichte, wege, bach}).

const Streu = preload("res://scripts/boden_streu.gd")
const Nah = preload("res://scripts/boden_nah.gd")

const TIEF := 430.0                    # like kit_k7_welt.gd
const FELD := 12.0
const RASTER := 4.0                    # the height map under it
const C_SAFTIG := Color(0.3, 0.465, 0.145)
const C_GOLD := Color(0.47, 0.535, 0.2)

var bt
var m
var hoehe: Callable                    # (x, z) -> valley y of the ground
var farbe: Callable                    # (x, z) -> Color of the ground (the same as in its mesh)
var dichte: Callable                   # (x, z) -> Vector2(grass 0 … 1, flowers 0 … 1)
var strecken: Array = []               # [a, b, half width]: nothing grows there (way, stream)
var felder := {}
var offen: Array = []
var kamera: Camera3D = null            # tools: this camera instead of the one of the window
var weit := 42.0
var je_m2 := 3.4
var n_gras := 0
var n_blumen := 0
var _alt_nah: Node3D = null            # boden_nah.gd of the Bergtal: its cells end at the edge of its map
var _letzte := Vector2(1e9, 1e9)
var _mat: ShaderMaterial
var _wind := -1.0
static var _nz: FastNoiseLite


static func rauschen() -> FastNoiseLite:
	if _nz == null:
		_nz = FastNoiseLite.new()
		_nz.seed = 23
		_nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		_nz.frequency = 1.0 / 26.0
		_nz.fractal_octaves = 3
	return _nz


static func satt(c: Color, x: float, z: float) -> Color:
	"""the colour of the zone, green parts lusher and in patches (forest, scree and rock stay)"""
	var g := smoothstep(0.12, 0.24, c.g - c.b) * smoothstep(0.3, 0.42, c.g)
	if g <= 0.0:
		return c
	var n := rauschen().get_noise_2d(x, z)
	var o := c.lerp(C_SAFTIG.lerp(C_GOLD, clampf(0.42 + n * 1.5, 0.0, 1.0)), 0.75 * g)
	o.a = c.a
	return o


static func boden(mesh: ArrayMesh, tief := TIEF) -> ArrayMesh:
	"""a copy of a ground mesh lowered by «tief» (the caller lifts the node by as much) and in the lusher colours"""
	var arr := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var c: PackedColorArray = arr[Mesh.ARRAY_COLOR]
	for i in range(v.size()):
		c[i] = satt(c[i], v[i].x, v[i].z)
		v[i].y -= tief
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_COLOR] = c
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


func aufsetzen(bt_, o: Dictionary, einfach: bool) -> void:
	bt = bt_
	m = bt.m
	name = "stil_wiese"
	hoehe = o["hoehe"]
	farbe = o["farbe"]
	dichte = o["dichte"]
	strecken = o.get("strecken", [])
	var q := str(m.quality)
	weit = 20.0 if einfach else (42.0 if q == "medium" else 58.0)
	je_m2 = 1.2 if einfach else (3.6 if q == "medium" else 5.0)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/halme_nah.gdshader")
	_mat.set_shader_parameter("noise_tex", m.noise_tex)
	_mat.set_shader_parameter("t_halme", load("res://texturen/boden_halme.png") if ResourceLoader.exists("res://texturen/boden_halme.png") else null)
	_mat.set_shader_parameter("fade_far", weit)
	_mat.set_shader_parameter("tal_inv", bt.tal.global_transform.affine_inverse())
	_mat.set_shader_parameter("grass_tint", Vector3(1.04, 1.0, 0.88))
	Streu.flower_mat(m).set_shader_parameter("fade_far", weit)
	Streu.weather_mats(m, [_mat, Streu.flower_mat(m)], true)
	_alt_nah = bt.tal.get_node_or_null("boden_nah")


func abbauen() -> void:
	m.ground_mats.erase(_mat)
	if m.get("wind_fx") != null:
		m.wind_fx.blade_mats.erase(_mat)
	if _alt_nah != null and is_instance_valid(_alt_nah):
		_alt_nah.visible = true
		Streu.flower_mat(m).set_shader_parameter("fade_far", float(_alt_nah.get("_r")))


func _process(_dt: float) -> void:
	if bt == null or not is_instance_valid(bt.tal):
		return
	var cam: Camera3D = kamera if kamera != null and is_instance_valid(kamera) else m.view_cam
	if cam == null:
		return
	if absf(float(m.wind) - _wind) > 0.5:
		_wind = float(m.wind)
		_mat.set_shader_parameter("wind", _wind)
	var lp: Vector3 = bt.tal.global_transform.affine_inverse() * cam.global_position
	var c := Vector2(lp.x, lp.z)
	if c.distance_to(_letzte) > 2.0:
		_letzte = c
		var will := _gewollt(c)
		if _alt_nah != null and is_instance_valid(_alt_nah):
			_alt_nah.visible = not (float(dichte.call(c.x, c.y).x) >= 0.0)
		for k in felder.keys():
			if not will.has(k) and ((Vector2(k) + Vector2(0.5, 0.5)) * FELD).distance_to(c) > weit + FELD * 1.6:
				for n in felder[k]:
					(n as Node).queue_free()
				felder.erase(k)
		offen.clear()
		for k in will:
			if not felder.has(k):
				offen.append(k)
		offen.sort_custom(func(a, b): return ((Vector2(a) + Vector2(0.5, 0.5)) * FELD).distance_squared_to(c) > ((Vector2(b) + Vector2(0.5, 0.5)) * FELD).distance_squared_to(c))
	var n := 5 if offen.size() > 20 else 1                   # many at once only after a jump
	while n > 0 and not offen.is_empty():
		_feld(offen.pop_back())
		n -= 1


func alles_jetzt() -> void:
	"""tools / tests: all the missing cells at once"""
	_letzte = Vector2(1e9, 1e9)
	_process(0.0)
	while not offen.is_empty():
		_feld(offen.pop_back())


func _gewollt(c: Vector2) -> Dictionary:
	var out := {}
	for j in range(int(floor((c.y - weit) / FELD)), int(floor((c.y + weit) / FELD)) + 1):
		for i in range(int(floor((c.x - weit) / FELD)), int(floor((c.x + weit) / FELD)) + 1):
			if ((Vector2(i, j) + Vector2(0.5, 0.5)) * FELD).distance_to(c) < weit + FELD * 0.71:
				out[Vector2i(i, j)] = true
	return out


func _feld(key: Vector2i) -> void:
	felder[key] = []
	var x0 := key.x * FELD
	var z0 := key.y * FELD
	var W := int(FELD / RASTER) + 1                          # corners of the height map in the cell
	var H := PackedFloat32Array()                            # with one more row round it: the normals
	H.resize((W + 2) * (W + 2))
	for j in range(W + 2):
		for i in range(W + 2):
			H[j * (W + 2) + i] = hoehe.call(x0 + (i - 1) * RASTER, z0 + (j - 1) * RASTER)
	var N := []
	var C := []
	var D := []
	var gibt := false
	for j in range(W):
		for i in range(W):
			var k := (j + 1) * (W + 2) + i + 1
			N.append(Vector3(H[k - 1] - H[k + 1], 2.0 * RASTER, H[k - W - 2] - H[k + W + 2]).normalized())
			C.append(farbe.call(x0 + i * RASTER, z0 + j * RASTER))
			var d: Vector2 = dichte.call(x0 + i * RASTER, z0 + j * RASTER)
			gibt = gibt or d.x > 0.01
			D.append(d)
	if not gibt:
		return
	var nah := []                                            # the ways and streams that touch the cell
	var mitte := Vector2(x0 + FELD * 0.5, z0 + FELD * 0.5)
	for e in strecken:
		if Geometry2D.get_closest_point_to_segment(mitte, e[0], e[1]).distance_to(mitte) < FELD * 0.71 + 3.5:
			nah.append(e)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key) ^ 0x6b1d
	var xs := [[], []]
	var cs := [[], []]
	var bl := [[], [], []]
	var nz := rauschen()
	for _i in range(int(FELD * FELD * je_m2)):
		var u := rng.randf() * (W - 1)
		var v := rng.randf() * (W - 1)
		var r1 := rng.randf()
		var r2 := rng.randf()
		var rot := rng.randf() * TAU
		var i := int(u)
		var j := int(v)
		var fu := u - i
		var fv := v - j
		var o := j * W + i
		var d: Vector2 = (D[o] as Vector2).lerp(D[o + 1], fu).lerp((D[o + W] as Vector2).lerp(D[o + W + 1], fu), fv)
		if r1 > d.x:
			continue
		var x := x0 + u * RASTER
		var z := z0 + v * RASTER
		var p := Vector2(x, z)
		var frei := 9.0                                      # free space to the next way or stream
		for e in nah:
			frei = minf(frei, Geometry2D.get_closest_point_to_segment(p, e[0], e[1]).distance_to(p) - float(e[2]))
		if frei < 0.45 * r2:
			continue
		var no: Vector3 = (N[o] as Vector3).lerp(N[o + 1], fu).lerp((N[o + W] as Vector3).lerp(N[o + W + 1], fu), fv).normalized()
		if no.y < 0.8 + 0.06 * r2:                             # (rock and bare banks from about 35°)
			continue
		var h := (j + 1) * (W + 2) + i + 1                   # the two triangles of the drawn mesh
		var y := H[h] + fu * (H[h + 1] - H[h]) + fv * (H[h + W + 2] - H[h]) if fu + fv <= 1.0 else \
				H[h + W + 3] + (1.0 - fu) * (H[h + W + 2] - H[h + W + 3]) + (1.0 - fv) * (H[h + 1] - H[h + W + 3])
		var c: Color = (C[o] as Color).lerp(C[o + 1], fu).lerp((C[o + W] as Color).lerp(C[o + W + 1], fu), fv)
		var fl := nz.get_noise_2d(x * 2.6 + 50.0, z * 2.6)
		var sc := rng.randf_range(0.75, 1.3) * (0.62 + 0.5 * smoothstep(0.1, 1.8, frei)) * (1.0 + 0.5 * fl) * lerpf(0.75, 1.0, d.x)
		var bx := Vector3(cos(rot), 0, sin(rot))
		bx = (bx - no * bx.dot(no)).normalized()
		var art := 0 if r2 > 0.4 and frei > 0.6 and d.x > 0.5 else 1
		xs[art].append(Transform3D(Basis(bx * sc, no * sc * rng.randf_range(0.85, 1.35), bx.cross(no).normalized() * sc), Vector3(x, y - 0.02, z)))
		cs[art].append(Color(c.r, c.g, c.b, 1.0))
		if rng.randf() < d.y * (0.05 + 0.4 * smoothstep(-0.05, 0.4, nz.get_noise_2d(x * 0.9 - 200.0, z * 0.9))) * smoothstep(0.0, 0.5, frei):
			var f := 0 if fl > 0.12 else (1 if nz.get_noise_2d(x * 1.7, z * 1.7 + 300.0) > 0.0 else 2)
			bl[f].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * rng.randf_range(0.95, 1.55)), Vector3(x, y - 0.02, z)))
	for a in range(2):
		_viele(key, Nah.tuft_mesh(a), xs[a], _mat, cs[a])
		n_gras += (xs[a] as Array).size()
	for f in range(3):
		_viele(key, Streu.flowers_mesh(f), bl[f], Streu.flower_mat(m), [])
		n_blumen += (bl[f] as Array).size()


func _viele(key: Vector2i, mesh: Mesh, xs: Array, mat: Material, cs: Array) -> void:
	if xs.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = not cs.is_empty()
	mm.mesh = mesh
	mm.instance_count = xs.size()
	for i in range(xs.size()):
		mm.set_instance_transform(i, xs[i])
		if not cs.is_empty():
			mm.set_instance_color(i, cs[i])
	var vi := MultiMeshInstance3D.new()
	vi.multimesh = mm
	vi.layers = 1
	vi.material_override = mat
	vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vi.visibility_range_end = weit + FELD * 0.71 + 2.0
	add_child(vi)
	(felder[key] as Array).append(vi)
