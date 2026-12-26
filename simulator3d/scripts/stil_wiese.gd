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
const C_SAFTIG := Color(0.31, 0.452, 0.158)
const C_GOLD := Color(0.47, 0.535, 0.2)
const C_MOOS := Color(0.3, 0.42, 0.155)
const C_LAUB := Color(0.42, 0.385, 0.2)                  # needles and leaves under the trees
const C_ERDE := Color(0.43, 0.372, 0.275)
const C_KIES := Color(0.6, 0.555, 0.455)

var bt
var m
var hoehe: Callable                    # (x, z) -> valley y of the ground
var farbe: Callable                    # (x, z) -> Color of the ground (the same as in its mesh)
var dichte: Callable                   # (x, z) -> Vector2(grass 0 … 1, flowers 0 … 1)
var wald := Callable()                 # (x, z) -> 0 … 1: forest floor (ferns, short grass); may be missing
var strecken: Array = []               # [a, b, half width (, "weg" | "bach")]: nothing grows there (way, stream)
var felder := {}
var offen: Array = []
var kamera: Camera3D = null            # tools: this camera instead of the one of the window
var immer: Array = []                  # [centre, radius]: always planted there (the cameras of MoveEye)
var farn_mat: Material = null          # another material for the ferns (tal_optik.gd: matt); null = that of the flowers
var merk = null                        # tests: an Array -> every place planted (Vector2), see boden_nah.gd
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


static func waldboden(c: Color, k: float, x: float, z: float) -> Color:
	"""forest floor (k 0 … 1): moss with patches of needles instead of the dark brown zone colour"""
	if k <= 0.0:
		return c
	var n := rauschen().get_noise_2d(x * 1.9 + 70.0, z * 1.9)
	var o := c.lerp(C_MOOS.lerp(C_LAUB, clampf(0.35 + n * 1.6, 0.0, 1.0)), k)
	o.a = c.a * lerpf(1.0, 0.35, k)                          # steep forest ground stays overgrown
	return o


static func am_weg(c: Color, p: Vector2, nah: Array) -> Color:
	"""the fine colours beside the way (trodden earth) and the stream (gravel, lush banks); nah = the stretches near p"""
	var weg := INF
	var bach := INF
	for e in nah:
		var d := Geometry2D.get_closest_point_to_segment(p, e[0], e[1]).distance_to(p)
		if e.size() > 3 and str(e[3]) == "bach":
			bach = minf(bach, d)
		else:
			weg = minf(weg, d)
	var n := rauschen().get_noise_2d(p.x * 9.0, p.y * 9.0)
	var n2 := rauschen().get_noise_2d(p.x * 3.1 + 40.0, p.y * 3.1)
	var a := c.a
	c = c.lerp(C_SAFTIG, 0.7 * (1.0 - smoothstep(2.5, 6.5, bach)))
	c = c.lerp(C_KIES.lerp(C_ERDE, clampf(0.35 + n2, 0.0, 1.0)), 1.0 - smoothstep(1.5, 2.6, bach + n * 0.9 + n2 * 0.5))
	c = c.lerp(C_ERDE.lerp(C_KIES, clampf(0.3 + n, 0.0, 1.0)), 0.9 * (1.0 - smoothstep(0.35, 1.25, weg + n * 0.55 + n2 * 0.35)))
	c.a = a
	return c


static func boden_teile(mesh: ArrayMesh, farbe_: Callable, strecken_: Array, tief := TIEF, fels := true, fels_bis := Callable()) -> Dictionary:
	"""like boden(), but in two parts: {"boden": the meadow (beside way and stream in 1-m triangles, exactly on the same planes: only the
	colours get finer), "fels": the steep triangles for StilFels.material (null: none)}. farbe_(Color, x, z) -> Color of a point;
	fels_bis(x, z): only there (far slopes keep the rock of the ground shader: no repeating pattern)."""
	var arr := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var nr: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	var c: PackedColorArray = arr[Mesh.ARRAY_COLOR]
	var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var v2 := v.duplicate()
	var c2 := PackedColorArray()
	c2.resize(v.size())
	var n2 := nr.duplicate()
	var bb := Rect2(Vector2(v[0].x, v[0].z), Vector2.ZERO)
	for i in range(v.size()):
		c2[i] = _kraeftig(farbe_.call(c[i], v[i].x, v[i].z))
		bb = bb.expand(Vector2(v[i].x, v[i].z))
	var im := []
	for e in strecken_:
		if bb.grow(8.0).intersects(Rect2(e[0], Vector2.ZERO).expand(e[1]).grow(0.1)):
			im.append(e)
	var ib := PackedInt32Array()
	var fv := PackedVector3Array()
	var fn := PackedVector3Array()
	var fc := PackedColorArray()
	for t in range(0, ix.size(), 3):
		var a := ix[t]
		var b := ix[t + 1]
		var d := ix[t + 2]
		var fl := (v[b] - v[a]).cross(v[d] - v[a])
		var steil := absf(fl.normalized().y) if fl.length_squared() > 1e-9 else 1.0
		if steil < 0.02:                                     # the curtains at the edges
			ib.append_array([a, b, d])
			continue
		if fels and (nr[a].y + nr[b].y + nr[d].y) / 3.0 < 0.77 and (c2[a].a + c2[b].a + c2[d].a) / 3.0 > 0.4 \
				and (not fels_bis.is_valid() or fels_bis.call(v[a].x, v[a].z)):
			for q in [a, b, d]:
				fv.append(v[q])
				fn.append(nr[q])
				fc.append(Color(1.0, lerpf(0.14, 1.0, smoothstep(0.52, 0.74, nr[q].y)), 0.0))
			continue
		var m2 := Vector2(v[a].x + v[b].x + v[d].x, v[a].z + v[b].z + v[d].z) / 3.0
		var nah := []
		for e in im:
			if Geometry2D.get_closest_point_to_segment(m2, e[0], e[1]).distance_to(m2) < 9.0:
				nah.append(e)
		if nah.is_empty() or Vector2(v[a].x - v[b].x, v[a].z - v[b].z).length() > 8.0:
			ib.append_array([a, b, d])
			continue
		var o := v2.size()                                   # 16 small triangles on the same plane
		for i in range(5):
			for j in range(5 - i):
				var wb := i / 4.0
				var wd := j / 4.0
				var p := v[a] * (1.0 - wb - wd) + v[b] * wb + v[d] * wd
				v2.append(p)
				n2.append((nr[a] * (1.0 - wb - wd) + nr[b] * wb + nr[d] * wd).normalized())
				var g: Color = c[a] * (1.0 - wb - wd) + c[b] * wb + c[d] * wd
				c2.append(_kraeftig(am_weg(farbe_.call(g, p.x, p.z), Vector2(p.x, p.z), nah)))
		var reihe := [0, 5, 9, 12, 14]
		for i in range(4):
			for j in range(4 - i):
				var q: int = o + reihe[i] + j
				var r: int = o + reihe[i + 1] + j
				ib.append_array([q, r, q + 1])
				if j < 3 - i:
					ib.append_array([q + 1, r, r + 1])
	for i in range(v2.size()):
		v2[i].y -= tief
	var out := {"boden": null, "fels": null}
	arr = []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v2
	arr[Mesh.ARRAY_NORMAL] = n2
	arr[Mesh.ARRAY_COLOR] = c2
	arr[Mesh.ARRAY_INDEX] = ib
	if not ib.is_empty():
		out["boden"] = ArrayMesh.new()
		out["boden"].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	if not fv.is_empty():
		arr = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = fv
		arr[Mesh.ARRAY_NORMAL] = fn
		arr[Mesh.ARRAY_COLOR] = fc
		out["fels"] = ArrayMesh.new()
		out["fels"].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return out


static func _kraeftig(c: Color) -> Color:
	"""the ground a little stronger in colour than the tufts: the photo on it takes some away (grey patches between the grass)"""
	var l := c.r * 0.3 + c.g * 0.55 + c.b * 0.15
	var k := 1.0 + 0.3 * smoothstep(0.1, 0.24, c.g - c.b)
	return Color(clampf(l + (c.r - l) * k, 0.0, 1.0), clampf(l + (c.g - l) * k, 0.0, 1.0), clampf(l + (c.b - l) * k, 0.03, 1.0), c.a)


static var _farn_netz: ArrayMesh = null


static func farn() -> ArrayMesh:
	"""a fern: seven arching fronds with leaflets, about 0.9 m across; corner colour = colour, a = height (wind), for blumen_streu.gdshader"""
	if _farn_netz != null:
		return _farn_netz
	var r := RandomNumberGenerator.new()
	r.seed = 88
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in range(7):
		var a := TAU * f / 7.0 + r.randf_range(-0.3, 0.3)
		var d := Vector3(cos(a), 0, sin(a))
		var q := Vector3(-d.z, 0, d.x)
		var lang := r.randf_range(0.42, 0.62)
		var hoch := r.randf_range(0.26, 0.42)
		var pt := func(u: float) -> Vector3: return d * lang * u + Vector3(0, hoch * (1.0 - (1.55 * u - 1.0) * (1.55 * u - 1.0)), 0)
		for k in range(9):
			var u0 := 0.12 + k * 0.095
			var p0: Vector3 = pt.call(u0)
			var p1: Vector3 = pt.call(u0 + 0.075)
			var br := 0.15 * sin(PI * clampf(u0 * 0.95 + 0.12, 0.0, 1.0)) + 0.012
			var hell := lerpf(0.75, 1.2, u0)
			for sd in [-1.0, 1.0]:
				var sp: Vector3 = (p0 + p1) * 0.5 + q * br * sd + d * 0.04 - Vector3(0, br * 0.28, 0)
				var no: Vector3 = (Vector3.UP + q * float(sd) * 0.35).normalized()
				for e in [[p0, 0.8], [p1, 0.9], [sp, 1.15]]:
					st.set_normal(no)
					st.set_color(Color(0.27 * hell * e[1], 0.43 * hell * e[1], 0.13 * hell * e[1], (e[0] as Vector3).y))
					st.add_vertex(e[0])
	_farn_netz = st.commit()
	return _farn_netz


func aufsetzen(bt_, o: Dictionary, einfach: bool) -> void:
	bt = bt_
	m = bt.m
	name = "stil_wiese"
	hoehe = o["hoehe"]
	farbe = o["farbe"]
	dichte = o["dichte"]
	strecken = o.get("strecken", [])
	wald = o.get("wald", Callable())
	var q := str(m.quality)
	weit = 20.0 if einfach else (48.0 if q == "medium" else 62.0)
	je_m2 = 1.4 if einfach else (5.2 if q == "medium" else 6.0)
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
		_mat.set_shader_parameter("wind", maxf(_wind, 0.01))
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
	for e in immer:
		for j in range(int(floor((e[0].y - e[1]) / FELD)), int(floor((e[0].y + e[1]) / FELD)) + 1):
			for i in range(int(floor((e[0].x - e[1]) / FELD)), int(floor((e[0].x + e[1]) / FELD)) + 1):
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
	var fa := []
	var wk: float = wald.call(mitte.x, mitte.y) if wald.is_valid() else 0.0
	var nz := rauschen()
	var je := int(ceil(FELD * sqrt(je_m2)))                  # on a shaken grid: no bare holes as with pure chance
	for q in range(je * je):
		var u := clampf((q % je + rng.randf_range(-0.35, 1.35)) / je, 0.0, 0.9999) * (W - 1)
		var v := clampf((q / je + rng.randf_range(-0.35, 1.35)) / je, 0.0, 0.9999) * (W - 1)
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
		var sc := rng.randf_range(0.75, 1.3) * (0.62 + 0.5 * smoothstep(0.1, 1.8, frei)) * (1.05 + 0.2 * fl) * lerpf(0.75, 1.0, d.x)
		var bx := Vector3(cos(rot), 0, sin(rot))
		bx = (bx - no * bx.dot(no)).normalized()
		var art := 0 if r2 > 0.4 and frei > 0.6 and d.x > 0.5 else 1
		xs[art].append(Transform3D(Basis(bx * sc, no * sc * rng.randf_range(0.85, 1.35), bx.cross(no).normalized() * sc), Vector3(x, y - 0.02, z)))
		cs[art].append(Color(c.r, c.g, c.b, 1.0))
		if wk > 0.12 and frei > 0.7 and rng.randf() < 0.17 * wk * smoothstep(-0.25, 0.25, nz.get_noise_2d(x * 2.2 + 11.0, z * 2.2)):
			fa.append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * rng.randf_range(0.7, 1.5)), Vector3(x, y - 0.03, z)))
		if rng.randf() < d.y * (0.08 + 0.42 * smoothstep(-0.1, 0.35, nz.get_noise_2d(x * 0.9 - 200.0, z * 0.9))) * smoothstep(0.0, 0.5, frei):
			var f := 0 if fl > 0.12 else (1 if nz.get_noise_2d(x * 1.7, z * 1.7 + 300.0) > 0.0 else 2)
			bl[f].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * rng.randf_range(0.95, 1.55)), Vector3(x, y - 0.02, z)))
	for a in range(2):
		_viele(key, Nah.tuft_mesh(a), xs[a], _mat, cs[a])
		n_gras += (xs[a] as Array).size()
	_viele(key, farn(), fa, farn_mat if farn_mat != null else Streu.flower_mat(m), [])
	for f in range(3):
		_viele(key, Streu.flowers_mesh(f), bl[f], Streu.flower_mat(m), [])
		n_blumen += (bl[f] as Array).size()


func _viele(key: Vector2i, mesh: Mesh, xs: Array, mat: Material, cs: Array) -> void:
	if xs.is_empty():
		return
	if merk != null:
		for t in xs:
			merk.append(Vector2(t.origin.x, t.origin.z))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                                     # (always, see schlucht_optik._viele: ferns and flowers turned bluish)
	mm.mesh = mesh
	mm.instance_count = xs.size()
	for i in range(xs.size()):
		mm.set_instance_transform(i, xs[i])
		mm.set_instance_color(i, cs[i] if not cs.is_empty() else Color.WHITE)
	var vi := MultiMeshInstance3D.new()
	vi.multimesh = mm
	vi.layers = 1
	vi.material_override = mat
	vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vi.visibility_range_end = weit + FELD * 0.71 + 2.0
	add_child(vi)
	(felder[key] as Array).append(vi)
