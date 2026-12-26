extends RefCounted
## Grafik Schritt 4 «Streuobjekte» (Besitzer 21.12.2026: Felsbrocken, Geröll, Totholz, Blumen) für das Bergtal (auch Grossvater
## und «Verschollen im Bergtal», die in derselben Welt spielen).
##
## - Felsbrocken: die Felsblöcke («boulder») und Kalkblöcke («karst») von bib_berg.gd sind keine Kugeln und Kisten mehr, sondern
##   kantige Felsen (Ikosaeder mit Rauschen und schrägen Schnittflächen, einmal erzeugt) mit dem Kalkfels von ambientCG
##   (texturen/boden_fels*.jpg) von drei Seiten, Flechten und Moos oben, dunklerem Fuss; Hindernisse, Wärmebild und Sichtweite
##   wie vorher (bib_objekte.gd _extras, tmat «stone»).
## - Geröll: Gruppen kleiner Steine auf Schutthalden, im Blockfeld, an Ufern, im und am Bach, unter steilen Hängen, wenig auf Weiden.
## - Totholz: liegende Stämme, Strünke und Astbündel im Wald und am Waldrand.
## - Blumen: Büschel aus Alpenblumen auf den Wiesen (Frühling, Sommer; im Herbst wenige späte), in Flecken (boden_nah.gd).
## - Grasbüschel: wie die Blumen im Nahfeld um die Kamera und den Lagerplatz (boden_nah.gd) - die Wiese ist kein Teppich mehr.
## Geröll und Totholz als MultiMesh in 64-m-Gruppen mit kurzer Sichtweite (Geröll 110 m, Totholz 130 m), Listen einmal je
## Jahreszeit berechnet (statisch gemerkt). Nur mit den Foto-Texturen ab Qualität «mittel» (bergtal_texturen.gd relief_on):
## Lite (Raspberry Pi), Web und «einfach» bleiben wie vorher.

const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Quality = preload("res://scripts/quality.gd")

const GROUP := 128.0                  # the rocks of bib_berg.gd (as before)
const GROUP_S := 64.0                 # Geröll, Totholz, Blumen: smaller groups (the range counts from the middle of a group)
const VIS := {"geroell": 110.0, "totholz": 130.0}   # (+ half the diagonal of a group, see _multimesh)

static var _meshes := {}
static var _mats := {}
static var _lists := {}
static var test_aus := false          # Tests: wie ohne Streuobjekte (Vergleich der Hindernisse)


static func on(main) -> bool:
	return not test_aus and not Quality.lite() and Texturen.relief_on(main)


# ---- meshes ----------------------------------------------------------------------------------------------------------------
static func _ico(sub: int) -> Array:
	"""[points (unit sphere), triangles (index triples)]"""
	var t := (1.0 + sqrt(5.0)) / 2.0
	var v: Array = [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
			Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	for i in range(v.size()):
		v[i] = (v[i] as Vector3).normalized()
	var f: Array = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
			[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	for _s in range(sub):
		var mid := {}
		var nf: Array = []
		for tri in f:
			var m3 := []
			for e in [[tri[0], tri[1]], [tri[1], tri[2]], [tri[2], tri[0]]]:
				var key := "%d_%d" % [mini(e[0], e[1]), maxi(e[0], e[1])]
				if not mid.has(key):
					mid[key] = v.size()
					v.append(((v[e[0]] as Vector3) + (v[e[1]] as Vector3)).normalized())
				m3.append(mid[key])
			nf.append([tri[0], m3[0], m3[2]])
			nf.append([tri[1], m3[1], m3[0]])
			nf.append([tri[2], m3[2], m3[1]])
			nf.append([m3[0], m3[1], m3[2]])
		f = nf
	return [v, f]


static func _rock_pts(rng: RandomNumberGenerator, sub: int, size: Vector3, cuts: int, bump: float) -> Array:
	"""a rock: sphere with noise, squashed, cut by planes (facets); the foot flattened. Returns [points, triangles]."""
	var ico := _ico(sub)
	var pts: Array = ico[0]
	var nz := FastNoiseLite.new()
	nz.seed = rng.randi()
	nz.frequency = 1.3
	var planes := []
	for _c in range(cuts):
		var n := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.45, 1.0), rng.randf_range(-1, 1)).normalized()
		planes.append([n, rng.randf_range(0.6, 0.88)])
	for i in range(pts.size()):
		var p: Vector3 = pts[i]
		p *= 1.0 + bump * nz.get_noise_3dv(p * 1.7)
		for pl in planes:
			var d: float = p.dot(pl[0])
			if d > float(pl[1]):
				p -= (pl[0] as Vector3) * (d - float(pl[1]))
		if p.y < -0.35:
			p.y = -0.35 + (p.y + 0.35) * 0.25
		pts[i] = p * size
	return [pts, ico[1]]


static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, out_dir: Vector3, ns: Array, cols: Array) -> void:
	"""one triangle, turned so that its front (Godot: clockwise) faces out_dir; ns / cols: normal and colour per corner"""
	var fn := (b - a).cross(c - a)
	var order := [0, 2, 1] if fn.dot(out_dir) > 0.0 else [0, 1, 2]
	var ps := [a, b, c]
	for k in order:
		st.set_normal(ns[k])
		st.set_color(cols[k])
		st.add_vertex(ps[k])


static func _add_tris(st: SurfaceTool, pts: Array, tris: Array, xf: Transform3D, col_fn: Callable, flat: bool) -> void:
	"""triangles with face normals (flat = crisp facets) or with the direction from the centre mixed in (rounded)"""
	for tri in tris:
		var a: Vector3 = xf * (pts[tri[0]] as Vector3)
		var b: Vector3 = xf * (pts[tri[1]] as Vector3)
		var c: Vector3 = xf * (pts[tri[2]] as Vector3)
		var fn := (b - a).cross(c - a).normalized()      # outward (the sphere's faces turn counter-clockwise seen from outside)
		var ns := []
		var cs := []
		for k in range(3):
			var n := fn
			if not flat:
				n = (fn + (xf.basis * (pts[tri[k]] as Vector3)).normalized() * 0.8).normalized()
			ns.append(n)
			cs.append(col_fn.call([a, b, c][k]))
		_tri(st, a, b, c, fn, ns, cs)


static func _foot_col(base: float, span := 0.4) -> Callable:
	"""vertex colour: r = light near the ground (0 = in the earth, 1 = free; span = how high the dark foot reaches), g = 1 (rock)"""
	return func(p: Vector3) -> Color:
		return Color(clampf((p.y - base) / span, 0.0, 1.0), 1.0, 0.0)


static func rock_mesh(kind: String) -> ArrayMesh:
	"""«round» (rounded boulder), «slab» (flat slab), «block» (angular block), «karst0..3» (limestone blocks, size 1 m);
	made once (fixed seeds)"""
	if _meshes.has(kind):
		return _meshes[kind]
	var rng := RandomNumberGenerator.new()
	rng.seed = kind.hash()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match kind:
		"round":                                       # boulder r = 1: about 2 m wide, top at 1 m
			var r := _rock_pts(rng, 2, Vector3(1.05, 0.75, 0.95), 5, 0.22)
			_add_tris(st, r[0], r[1], Transform3D(Basis(), Vector3(0, 0.3, 0)), _foot_col(-0.2), false)
			var r2 := _rock_pts(rng, 1, Vector3(0.5, 0.42, 0.45), 4, 0.2)
			_add_tris(st, r2[0], r2[1], Transform3D(Basis(Vector3.UP, 0.7), Vector3(0.85, 0.1, 0.45)), _foot_col(-0.2), true)
		"slab":
			var r := _rock_pts(rng, 2, Vector3(1.25, 0.5, 0.95), 7, 0.15)
			_add_tris(st, r[0], r[1], Transform3D(Basis(Vector3(1, 0, 0.3).normalized(), 0.12), Vector3(0, 0.2, 0)), _foot_col(-0.2), true)
		"block":
			var r := _rock_pts(rng, 2, Vector3(0.95, 0.95, 0.9), 9, 0.12)
			_add_tris(st, r[0], r[1], Transform3D(Basis(Vector3(0.3, 0, 1).normalized(), 0.15), Vector3(0, 0.45, 0)), _foot_col(-0.2), true)
			var r2 := _rock_pts(rng, 1, Vector3(0.5, 0.45, 0.55), 6, 0.1)
			_add_tris(st, r2[0], r2[1], Transform3D(Basis(Vector3.UP, 1.9), Vector3(-0.8, 0.1, -0.4)), _foot_col(-0.2), true)
		_:                                             # karst blocks (size 1 ≈ 1 m, the foot sunk by bergtal_landschaft.gd)
			var v := int(kind.right(1))
			var sz: Vector3 = [Vector3(0.8, 0.75, 0.75), Vector3(1.05, 0.45, 0.85), Vector3(0.65, 1.0, 0.6), Vector3(0.45, 0.42, 0.42)][v % 4]
			var r := _rock_pts(rng, 2, sz, 6 + v, 0.18)
			_add_tris(st, r[0], r[1], Transform3D(Basis(), Vector3(0, sz.y * 0.35, 0)), _foot_col(-0.05), v != 0)
			if v == 3:                                  # three stones together
				for o in [Vector3(0.75, 0, 0.2), Vector3(-0.55, 0, 0.45)]:
					var r3 := _rock_pts(rng, 1, sz * rng.randf_range(0.7, 1.0), 5, 0.15)
					_add_tris(st, r3[0], r3[1], Transform3D(Basis(Vector3.UP, rng.randf() * TAU), o + Vector3(0, sz.y * 0.3, 0)), _foot_col(-0.05), true)
	var m := st.commit()
	_meshes[kind] = m
	return m


static func stones_mesh(v: int) -> ArrayMesh:
	"""a group of 5 to 9 stones (0.05 … 0.4 m) in about 2 × 2 m - the Geröll"""
	var key := "stones%d" % v
	if _meshes.has(key):
		return _meshes[key]
	var rng := RandomNumberGenerator.new()
	rng.seed = 911 + v * 37
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 5 + v * 2
	for i in range(n):
		var s := rng.randf_range(0.05, 0.16) if i > 1 else rng.randf_range(0.2, 0.38)
		var r := _rock_pts(rng, 1, Vector3(s * rng.randf_range(0.9, 1.4), s * rng.randf_range(0.5, 0.9), s), 5, 0.15)
		var o := Vector3(rng.randf_range(-1.0, 1.0), s * 0.25, rng.randf_range(-1.0, 1.0)) * Vector3(1, 1, 1)
		_add_tris(st, r[0], r[1], Transform3D(Basis(Vector3.UP, rng.randf() * TAU), o), _foot_col(o.y - s * 0.3, s * 0.45), true)
	var m := st.commit()
	_meshes[key] = m
	return m


static func pebbles_mesh(v: int) -> ArrayMesh:
	"""small stones for the near ring (boden_nah.gd): one stone of 12–26 cm and six of 3–10 cm in about 1.6 × 1.6 m"""
	var key := "pebbles%d" % v
	if _meshes.has(key):
		return _meshes[key]
	var rng := RandomNumberGenerator.new()
	rng.seed = 733 + v * 41
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(7):
		var s := rng.randf_range(0.03, 0.1) if i > 0 else rng.randf_range(0.12, 0.26)
		var r := _rock_pts(rng, 1 if i == 0 else 0, Vector3(s * rng.randf_range(0.9, 1.5), s * rng.randf_range(0.45, 0.8), s), 4, 0.15)
		var o := Vector3(rng.randf_range(-0.8, 0.8), s * 0.2, rng.randf_range(-0.8, 0.8))
		_add_tris(st, r[0], r[1], Transform3D(Basis(Vector3.UP, rng.randf() * TAU), o), _foot_col(o.y - s * 0.3, s * 0.4), true)
	var m := st.commit()
	_meshes[key] = m
	return m


static func _cyl(st: SurfaceTool, a: Vector3, b: Vector3, ra: float, rb: float, seg: int, rings: int, rng: RandomNumberGenerator, cap: bool) -> void:
	"""a rough, slightly bent branch / trunk from a to b; colour g = 0 (wood), b = 1 on the cut ends"""
	var ax := (b - a)
	var L := ax.length()
	var dir := ax / L
	var side := dir.cross(Vector3.UP)
	if side.length() < 0.1:
		side = dir.cross(Vector3.RIGHT)
	side = side.normalized()
	var up := side.cross(dir).normalized()
	var bend := Vector2(rng.randf_range(-0.06, 0.06), rng.randf_range(-0.04, 0.08)) * L
	var ring_pts := []
	for i in range(rings + 1):
		var t := float(i) / rings
		var c := a + ax * t + (side * bend.x + up * bend.y) * sin(t * PI)
		var r := lerpf(ra, rb, t) * (1.0 + 0.08 * sin(t * 17.0 + rng.randf()))
		var ring := []
		for k in range(seg):
			var ang := TAU * k / seg
			var rr := r * (1.0 + 0.1 * sin(ang * 3.0 + t * 5.0))
			ring.append(c + (side * cos(ang) + up * sin(ang)) * rr)
		ring_pts.append([c, ring])
	for i in range(rings):
		var r0: Array = ring_pts[i][1]
		var r1: Array = ring_pts[i + 1][1]
		for k in range(seg):
			var k2 := (k + 1) % seg
			var c0: Vector3 = ring_pts[i][0]
			for p3 in [[r0[k], r1[k], r1[k2]], [r0[k], r1[k2], r0[k2]]]:
				var ns := []
				var cs := []
				for p in p3:
					ns.append(((p as Vector3) - c0).normalized())
					cs.append(Color(clampf(((p as Vector3).y + 0.05) / 0.25, 0.0, 1.0), 0.0, 0.0))
				var ctr: Vector3 = ((p3[0] as Vector3) + (p3[1] as Vector3) + (p3[2] as Vector3)) / 3.0
				_tri(st, p3[0], p3[1], p3[2], ctr - c0, ns, cs)
	if cap:
		for e in [0, rings]:
			var c: Vector3 = ring_pts[e][0]
			var ring: Array = ring_pts[e][1]
			for k in range(seg):
				var k2 := (k + 1) % seg
				var nd := -dir if e == 0 else dir
				var cw := Color(1.0, 0.0, 1.0)
				_tri(st, c, ring[k], ring[k2], nd, [nd, nd, nd], [cw, cw, cw])


static func wood_mesh(kind: String) -> ArrayMesh:
	"""«log0..1» lying trunks (4–6 m), «stump» (with roots), «sticks» (a pile of branches)"""
	if _meshes.has(kind):
		return _meshes[kind]
	var rng := RandomNumberGenerator.new()
	rng.seed = kind.hash()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match kind:
		"stump":
			_cyl(st, Vector3(0, -0.15, 0), Vector3(0, 0.45, 0), 0.32, 0.27, 9, 3, rng, true)
			for i in range(4):
				var a := i * TAU / 4.0 + rng.randf() * 0.6
				_cyl(st, Vector3(cos(a) * 0.2, 0.08, sin(a) * 0.2), Vector3(cos(a) * 0.75, -0.12, sin(a) * 0.75), 0.11, 0.04, 5, 2, rng, false)
		"sticks":
			for i in range(7):
				var a := rng.randf() * TAU
				var c := Vector3(rng.randf_range(-0.4, 0.4), 0.04 + i * 0.012, rng.randf_range(-0.4, 0.4))
				var d := Vector3(cos(a), rng.randf_range(-0.05, 0.05), sin(a)) * rng.randf_range(0.6, 1.3)
				_cyl(st, c - d * 0.5, c + d * 0.5, rng.randf_range(0.025, 0.05), 0.015, 5, 2, rng, false)
		_:
			var L := 4.0 if kind == "log0" else 6.0
			var r := 0.2 if kind == "log0" else 0.26
			_cyl(st, Vector3(-L * 0.5, r * 0.7, 0), Vector3(L * 0.5, r * 0.55, 0), r, r * 0.6, 10, 6, rng, true)
			for i in range(3):                           # broken branch stubs
				var x := rng.randf_range(-L * 0.3, L * 0.4)
				var a := rng.randf_range(0.3, 2.8)
				var o := Vector3(x, r * 0.65, 0)
				_cyl(st, o, o + Vector3(rng.randf_range(-0.2, 0.4), sin(a), cos(a)) * rng.randf_range(0.35, 0.8), r * 0.25, r * 0.08, 5, 2, rng, false)
	var m := st.commit()
	_meshes[kind] = m
	return m


const FLOWER_COLS := {
	0: [Color("f2c81a"), Color("f6f4ea"), Color("4a5ad0"), Color("d84a8a"), Color("f2c81a"), Color("8a5ac8")],   # bunte Wiese
	1: [Color("f4d020"), Color("f4d020"), Color("e8b818"), Color("f6f4ea"), Color("f4d020"), Color("f4d020")],   # Hahnenfuss / Arnika
	2: [Color("f6f4ea"), Color("f6f4ea"), Color("2a46c0"), Color("f6f4ea"), Color("7a62d0"), Color("f6f4ea")],   # Margeriten, Enzian
	3: [Color("c8a8e0"), Color("b894d8"), Color("d8d4c4"), Color("c8a8e0"), Color("b89a50"), Color("b894d8")]}   # Herbst


static func flowers_mesh(v: int) -> ArrayMesh:
	"""a patch of 9 flowers (stem, 5 petals as a small star, a few leaves), about 0.8 m across; colour a = height (wind)"""
	var key := "flowers%d" % v
	if _meshes.has(key):
		return _meshes[key]
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242 + v * 13
	var cols: Array = FLOWER_COLS[v]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var green := Color(0.22, 0.36, 0.12)
	for i in range(9):
		var base := Vector3(rng.randf_range(-0.4, 0.4), 0.0, rng.randf_range(-0.4, 0.4))
		var h := rng.randf_range(0.14, 0.38)
		var top := base + Vector3(rng.randf_range(-0.04, 0.04), h, rng.randf_range(-0.04, 0.04))
		var sd := Vector3(0.006, 0, 0)
		var sw := Vector3(0, 0, 0.006)
		for q in [[base - sd, top - sd, top + sd], [base - sd, top + sd, base + sd], [base - sw, top - sw, top + sw], [base - sw, top + sw, base + sw]]:
			for p in q:
				st.set_normal(Vector3.UP)
				st.set_color(Color(green.r, green.g, green.b, (p as Vector3).y))
				st.add_vertex(p)
		# leaves: two small tilted blades at the foot
		for k in range(2):
			var a := rng.randf() * TAU
			var d := Vector3(cos(a), 0, sin(a))
			var tip := base + d * 0.12 + Vector3(0, 0.07, 0)
			var wv := d.cross(Vector3.UP) * 0.025
			for p in [base - wv, tip, base + wv]:
				st.set_normal(Vector3.UP)
				st.set_color(Color(green.r * 1.1, green.g * 1.1, green.b, (p as Vector3).y))
				st.add_vertex(p)
		# head: 5 petals around a centre, slightly tilted
		var c: Color = cols[i % cols.size()]
		var rad := rng.randf_range(0.018, 0.035)
		var tilt := Vector3(rng.randf_range(-0.3, 0.3), 1.0, rng.randf_range(-0.3, 0.3)).normalized()
		var u := tilt.cross(Vector3.FORWARD).normalized()
		var w := tilt.cross(u).normalized()
		for k in range(5):
			var a0 := TAU * k / 5.0
			var a1 := a0 + TAU / 10.0
			var a2 := a0 + TAU / 5.0
			var p1 := top + (u * cos(a0) + w * sin(a0)) * rad * 0.5
			var p2 := top + (u * cos(a1) + w * sin(a1)) * rad
			var p3 := top + (u * cos(a2) + w * sin(a2)) * rad * 0.5
			for p in [top, p1, p2, top, p2, p3]:
				st.set_normal(tilt)
				var cc := c if p != top else c.darkened(0.25)
				st.set_color(Color(cc.r, cc.g, cc.b, (p as Vector3).y))
				st.add_vertex(p)
	var m := st.commit()
	_meshes[key] = m
	return m


# ---- materials -------------------------------------------------------------------------------------------------------------
static func rock_mat(main, tint: Color, snow: bool) -> ShaderMaterial:
	var key := "rock%s%s" % [tint.to_html(false), snow]
	if _mats.has(key) and is_instance_valid(_mats[key]):
		return _mats[key]
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/fels_objekt.gdshader")
	mt.set_shader_parameter("tint", tint)
	mt.set_shader_parameter("snow", 1.0 if snow else 0.0)
	mt.set_shader_parameter("moss_k", 0.15 if tint == GEROELL_TINT else 0.5)
	mt.set_shader_parameter("noise_tex", main.noise_tex)
	mt.set_shader_parameter("t_kalk", Texturen.tex("boden_fels"))
	mt.set_shader_parameter("t_kalk_nh", Texturen.tex("boden_fels_nh"))
	_mats[key] = mt
	return mt


static func wood_mat(main, snow: bool) -> ShaderMaterial:
	var key := "wood%s" % snow
	if _mats.has(key) and is_instance_valid(_mats[key]):
		return _mats[key]
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/totholz.gdshader")
	mt.set_shader_parameter("noise_tex", main.noise_tex)
	mt.set_shader_parameter("snow", 1.0 if snow else 0.0)
	_mats[key] = mt
	return mt


static func flower_mat(main) -> ShaderMaterial:
	if _mats.has("flowers") and is_instance_valid(_mats["flowers"]):
		return _mats["flowers"]
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/blumen_streu.gdshader")
	mt.set_shader_parameter("noise_tex", main.noise_tex)
	_mats["flowers"] = mt
	return mt


static func weather_mats(main, mats: Array, sways: bool) -> void:
	"""Schnee und Nässe des Wetters wie der Boden (main.ground_mats: snow_amount, wet); sways: Wind und Böen wie Gras und Laub"""
	for mt in mats:
		if mt == null:
			continue
		if not main.ground_mats.has(mt):
			main.ground_mats.append(mt)
		if sways:
			if main.get("wind_fx") != null and not main.wind_fx.blade_mats.has(mt):
				main.wind_fx.blade_mats.append(mt)
			# (not main.foliage_mats: colors.gd / jahreszeiten.gd expect crowns there - the wind comes from boden_nah.gd)
			(mt as ShaderMaterial).set_shader_parameter("wind", maxf(float(main.wind), 0.01))


# ---- the rocks of bib_berg.gd (boulder, karst) ----------------------------------------------------------------------------
const ROCK_TINT := {"gneis": Color(0.54, 0.53, 0.5), "kalk": Color(0.64, 0.62, 0.57), "serpentin": Color(0.38, 0.42, 0.36),
		"rost": Color(0.56, 0.45, 0.36)}
const GEROELL_TINT := Color(0.6, 0.59, 0.55)            # the small stones: light limestone like the scree they lie on
const KARST_TINT := [Color(0.62, 0.61, 0.57), Color(0.56, 0.55, 0.51)]


static func rocks(bib, kind: String, list: Array, q: Dictionary) -> void:
	"""bib_berg.many() for «boulder» and «karst»: the same places, obstacles and thermal twin - real rock shapes"""
	if not (bib.clear.is_empty() and bib.keep.is_empty()):
		list = list.filter(func(e): return not bib._cleared(e[0]))
	if list.is_empty():
		return
	var d: Dictionary = bib.make(kind, q)
	var v := int(q.get("v", 0))
	var mesh: ArrayMesh
	var tint: Color
	if kind == "karst":
		mesh = rock_mesh("karst%d" % (v % 4))
		tint = KARST_TINT[int(q.get("c", 0)) % 2]
	else:
		mesh = rock_mesh(["round", "slab", "block"][v % 3])
		tint = ROCK_TINT.get(str(q.get("rock", "gneis")), ROCK_TINT["gneis"])
	var mat := rock_mat(bib.m, tint, bool(q.get("snow", false)))
	weather_mats(bib.m, [mat], false)
	var lod := str(d.get("lod", "rock"))
	var rng := RandomNumberGenerator.new()
	rng.seed = kind.hash() + v * 7 + list.size()
	var xfs := []
	for e in list:
		var sc := float(e[2]) if e.size() > 2 else float(q.get("scale", 1.0))
		var b := Basis(Vector3.UP, float(e[1])).scaled(Vector3(rng.randf_range(0.85, 1.15), rng.randf_range(0.8, 1.15), rng.randf_range(0.85, 1.15)) * sc)
		xfs.append(Transform3D(b, e[0]))
		bib._extras(d, Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), e[0]), float(e[1]))
		bib.stats["instances"] += 1
	_multimesh(bib.root, mesh, xfs, mat, bib.m.tmat("stone"), func(gi): bib._lod(gi, lod), bib.to_world, true)
	bib.stats["multimesh"] += 1


static func _multimesh(root: Node3D, mesh: Mesh, xfs: Array, mat: Material, tmat, lod_fn: Callable, to_world: Transform3D, shadow: bool, vis_end := 0.0) -> int:
	"""MultiMesh in groups of 128 m (with vis_end: 64 m; local coordinates of root); returns the number of groups.
	Godot measures the visible range to the middle of a group: vis_end gets half its diagonal added (nothing near vanishes)."""
	var gs := GROUP_S if vis_end > 0.0 else GROUP
	if vis_end > 0.0:
		vis_end += gs * 0.71
	var groups := {}
	for xf in xfs:
		var p: Vector3 = (xf as Transform3D).origin
		var gk := Vector2i(int(floor(p.x / gs)), int(floor(p.z / gs)))
		if not groups.has(gk):
			groups[gk] = []
		groups[gk].append(xf)
	for gk in groups:
		var items: Array = groups[gk]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = items.size()
		for i in range(items.size()):
			mm.set_instance_transform(i, items[i])
		var vis := MultiMeshInstance3D.new()
		vis.multimesh = mm
		vis.layers = 1
		vis.material_override = mat
		if lod_fn.is_valid():
			lod_fn.call(vis)
		if vis_end > 0.0:
			vis.visibility_range_end = vis_end
			vis.visibility_range_end_margin = 10.0
			vis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var gc := to_world * Vector3((gk.x + 0.5) * gs, 0, (gk.y + 0.5) * gs)
		if Vector2(gc.x, gc.z).length() > 150.0:
			vis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(vis)
		if tmat != null:
			var th := MultiMeshInstance3D.new()
			th.multimesh = mm
			th.layers = 2
			th.material_override = tmat
			th.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			th.visibility_range_end = vis.visibility_range_end
			th.visibility_range_end_margin = vis.visibility_range_end_margin
			root.add_child(th)
	return groups.size()


# ---- Geröll, Totholz, Blumen in the whole valley ----------------------------------------------------------------------------
static func _seg_d(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
	return p.distance_to(a + ab * t)


static func _stream_d(BT, x: float, z: float) -> Vector2:
	"""(distance to the nearest stream, its half width)"""
	var best := Vector2(1e9, 1.0)
	for s in BT.STREAMS:
		var pts: Array = s[0]
		for i in range(pts.size() - 1):
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[i + 1]
			if x < minf(a.x, b.x) - 12.0 or x > maxf(a.x, b.x) + 12.0 or z < minf(a.y, b.y) - 12.0 or z > maxf(a.y, b.y) + 12.0:
				continue
			var d := _seg_d(Vector2(x, z), a, b)
			if d < best.x:
				best = Vector2(d, float(s[1]) * 0.5)
	return best


static func lists(bt) -> Dictionary:
	"""where Geröll and Totholz lie (valley coordinates) - the same for every spot, once per season. Grass tufts and flowers
	are too many for a list: boden_nah.gd builds them around the camera."""
	var key: String = bt.season
	if _lists.has(key):
		return _lists[key]
	var t0 := Time.get_ticks_msec()
	var BT = bt.get_script()
	var rng := RandomNumberGenerator.new()
	rng.seed = 2112
	var nz := FastNoiseLite.new()
	nz.seed = 77
	nz.frequency = 1.0 / 45.0
	var out := {"geroell": [], "totholz": []}
	var busy0: Array = bt._busy_pts
	bt._busy_pts = busy0.filter(func(b): return (b[0] as Vector2) != bt.spot_xz and (b[0] as Vector2) != bt.place_c)   # cached for all spots
	var sp := 5.0
	var z: float = BT.LO + 4.0
	while z < -BT.LO - 4.0:
		var x: float = BT.LO + 4.0
		while x < -BT.LO - 4.0:
			var px := x + rng.randf_range(-2.4, 2.4)
			var pz := z + rng.randf_range(-2.4, 2.4)
			x += sp
			var r := rng.randf()
			var r2 := rng.randf()
			var patch := nz.get_noise_2d(px, pz)
			var h: float = BT.H(px, pz)
			var zn: String = BT.zone(px, pz)
			if zn in ["lake", "glacier"]:
				# stones in the shallow water at the shore and on the glacier's moraine: no
				continue
			var sl: float = BT.slope_deg(px, pz, 2.0)
			var sd := _stream_d(BT, px, pz)
			# Geröll
			var gp := 0.0
			match zn:
				"scree":
					gp = 0.55
				"boulders":
					gp = 0.45
				"shore":
					gp = 0.4
				"moor":
					gp = 0.0
				_:
					gp = 0.01 + 0.12 * smoothstep(420.0, 650.0, h) + 0.3 * smoothstep(24.0, 36.0, sl) * (1.0 - smoothstep(48.0, 60.0, sl))
					gp *= 0.6 + 0.8 * smoothstep(-0.2, 0.4, patch)
			if sd.x < sd.y + 3.5:
				gp = maxf(gp, 0.75 if sd.x < sd.y else 0.5)     # in and along the stream
			if bt.cone_at(px, pz) > 0.2:
				gp = maxf(gp, 0.5)
			if r < gp and sl < 58.0 and not bt._near_way(px, pz, 1.2) and not bt._busy(px, pz):
				var sunk := 0.12 if sd.x < sd.y else 0.03
				out["geroell"].append([rng.randi() % 3, px, pz, rng.randf() * TAU, rng.randf_range(0.6, 1.5), sunk])
				continue
			# Totholz (forest and its edge)
			var fk: float = bt.forest_k(px, pz, h)
			if fk > 0.12 and r2 < 0.035 * smoothstep(0.12, 0.5, fk) and sl < 35.0 and not bt._near_way(px, pz, 2.0) and not bt._busy(px, pz):
				var kinds := ["log0", "log1", "stump", "sticks"]
				var u := rng.randf()
				out["totholz"].append([kinds[0 if u < 0.3 else (1 if u < 0.5 else (2 if u < 0.75 else 3))], px, pz, rng.randf() * TAU, rng.randf_range(0.8, 1.2)])
				continue
		z += sp
	bt._busy_pts = busy0
	out["ms"] = Time.get_ticks_msec() - t0
	_lists[key] = out
	return out


static func build(bt) -> Dictionary:
	"""Geröll, Totholz and Blumen of the valley (bergtal.gd _vegetation); returns counts for bt.info"""
	var L := lists(bt)
	var m = bt.m
	var snowy: bool = bt.season == "winter"
	var info := {"streu_ms": int(L["ms"])}
	var ok := func(q: Vector2, r: float) -> bool:
		return q.distance_to(bt.spot_xz) > r and q.distance_to(bt.place_c) > bt.place_r + r
	# Geröll
	var by := {}
	for e in L["geroell"]:
		var q := Vector2(e[1], e[2])
		if not ok.call(q, 3.0):
			continue
		var k := int(e[0])
		if not by.has(k):
			by[k] = []
		var sc := float(e[4])
		by[k].append(Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3(sc, sc * 0.9, sc)), bt.P(q.x, q.y, -float(e[5]))))
	var n := 0
	var g := 0
	for k in by:
		g += _multimesh(bt.tal, stones_mesh(k), by[k], rock_mat(m, GEROELL_TINT, snowy), null, Callable(), bt.tal.transform, true, VIS["geroell"])
		n += (by[k] as Array).size()
	info["geroell"] = n
	# Totholz
	by = {}
	for e in L["totholz"]:
		var q := Vector2(e[1], e[2])
		if not ok.call(q, 4.0):
			continue
		var k := str(e[0])
		if not by.has(k):
			by[k] = []
		var sc := float(e[4])
		var y: Vector3 = bt.P(q.x, q.y, -0.05)
		# lying trunks follow the slope a little (the downhill end lower)
		var b := Basis(Vector3.UP, float(e[3])).scaled(Vector3.ONE * sc)
		if k.begins_with("log"):
			var ax: Vector3 = b.x.normalized() * 2.0
			var dh: float = bt.H(q.x + ax.x, q.y + ax.z) - bt.H(q.x - ax.x, q.y - ax.z)
			b = Basis(b.z.normalized(), atan2(dh, 4.0)) * b
		by[k].append(Transform3D(b, y))
	n = 0
	for k in by:
		g += _multimesh(bt.tal, wood_mesh(k), by[k], wood_mat(m, snowy), m.tmat("tree"), Callable(), bt.tal.transform, true, VIS["totholz"])
		n += (by[k] as Array).size()
	info["totholz"] = n
	weather_mats(m, [rock_mat(m, GEROELL_TINT, snowy), wood_mat(m, snowy)], false)
	# Grasbüschel und Blumen: das Nahfeld um die Kamera und den Lagerplatz (boden_nah.gd)
	if not snowy:
		var nah: Node3D = load("res://scripts/boden_nah.gd").new()
		bt.tal.add_child(nah)
		nah.setup(bt)
		info["nah_bueschel"] = nah.n_tufts
		info["nah_blumen"] = nah.n_flowers
		info["nah_steine"] = nah.n_stones
	info["streu_gruppen"] = g
	return info
