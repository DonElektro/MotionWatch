extends RefCounted
## Stil «Landschaft» (Probestück 23.12.2026), Teil Fels: der bemooste, geschichtete Kalkfels von Kapitel 7 (shaders/k7_fels.gdshader)
## für Quader und Platten anderer Kapitel, dazu wärmere Farben für die gestreuten Blöcke.
## ACHTUNG: im Shader heisst die Eckpunkt-Farbe r = Licht, g = Moos-Neigung, b = nass (nicht «Farbe»). Netze ohne Eckpunkt-Farbe
## (BoxMesh) wären ganz nass; darum immer mit quader() oder faerben().

const Streu = preload("res://scripts/boden_streu.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Quality = preload("res://scripts/quality.gd")

const TON := Vector3(0.47, 0.42, 0.335)
const STEIN := Color(0.47, 0.41, 0.31)             # scattered blocks and stones
const TON_KALK := Vector3(0.6, 0.555, 0.46)            # the light limestone of the cirque


static func material(m, ton := TON, moos := 1.0) -> ShaderMaterial:
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/k7_fels.gdshader")
	mt.set_shader_parameter("noise_tex", m.noise_tex)
	mt.set_shader_parameter("tint", ton)
	mt.set_shader_parameter("moos_k", moos)
	Texturen.relief(m, mt)
	m.ground_mats.append(mt)                             # rain, snow, a change of the quality (main_start._apply_quality)
	return mt


static func quader(g: Vector3, saat: int, rau := 0.16, moos := 0.5) -> ArrayMesh:
	"""a rough block of the size g: a box with a fine grid, its faces pushed in and out (at most rau m, edges broken) - the outline
	stays the one of the box, so obstacles and places stay right"""
	var nz := FastNoiseLite.new()
	nz.seed = saat
	nz.frequency = 0.45
	nz.fractal_octaves = 3
	var h := g * 0.5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for f in range(6):
		var ax := f / 2                                      # the axis of the face
		var sg := 1.0 if f % 2 == 0 else -1.0
		var u := (ax + 1) % 3
		var v := (ax + 2) % 3
		var nu := clampi(int(ceil(g[u] / 0.55)), 2, 24)
		var nv := clampi(int(ceil(g[v] / 0.55)), 2, 24)
		var pt := func(i: int, j: int) -> Vector3:
			var p := Vector3.ZERO
			p[ax] = h[ax] * sg
			p[u] = lerpf(-h[u], h[u], float(i) / nu)
			p[v] = lerpf(-h[v], h[v], float(j) / nv)
			var innen := Vector3(maxf(absf(p.x) - (h.x - 0.35), 0.0), maxf(absf(p.y) - (h.y - 0.35), 0.0), maxf(absf(p.z) - (h.z - 0.35), 0.0))
			var kante := maxf(innen.length() - 0.35, 0.0)                    # broken edges and corners
			var d := nz.get_noise_3dv(p + Vector3(saat % 97, 0, 0)) * rau * 1.6 - rau * 0.3 - kante * 0.9
			return p + p.normalized() * d
		for i in range(nu):
			for j in range(nv):
				var a: Vector3 = pt.call(i, j)
				var b: Vector3 = pt.call(i + 1, j)
				var c: Vector3 = pt.call(i + 1, j + 1)
				var e: Vector3 = pt.call(i, j + 1)
				for p in ([a, c, b, a, e, c] if sg > 0.0 else [a, b, c, a, c, e]):
					var unten := smoothstep(-h.y, -h.y + minf(g.y * 0.5, 1.2), (p as Vector3).y)
					st.set_color(Color(lerpf(0.72, 1.0, unten), lerpf(moos + 0.25, moos, unten), 0.0))
					st.add_vertex(p)
	st.index()
	st.generate_normals()
	return st.commit()


static func faerben(mesh: Mesh, f := Color(1.0, 0.4, 0.0)) -> ArrayMesh:
	"""a copy of the mesh with one corner colour (light, moss, wet) - the shape stays exactly the same"""
	var arr := mesh.surface_get_arrays(0)
	var c := PackedColorArray()
	c.resize((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())
	c.fill(f)
	arr[Mesh.ARRAY_COLOR] = c
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


static func bloecke_waermer(holder: Node, m, k := 0.85) -> int:
	"""the scattered rocks (boden_streu.gd rock_mat, blue-grey) under holder in the warm colour of the walls; own copies of the
	material: the rocks of the Bergtal stay as they are"""
	var neu := {}
	var n := 0
	for vi in holder.find_children("*", "MultiMeshInstance3D", true, false):
		var mt = (vi as MultiMeshInstance3D).material_override
		if not (mt is ShaderMaterial) or (mt as ShaderMaterial).shader == null or not (mt as ShaderMaterial).shader.resource_path.ends_with("fels_objekt.gdshader"):
			continue
		if not neu.has(mt):
			var c: Color = (mt as ShaderMaterial).get_shader_parameter("tint")
			var kopie: ShaderMaterial = (mt as ShaderMaterial).duplicate()
			kopie.set_shader_parameter("tint", c.lerp(STEIN, k))
			kopie.set_shader_parameter("moss_k", 0.62)
			Streu.weather_mats(m, [kopie], false)
			neu[mt] = kopie
		(vi as MultiMeshInstance3D).material_override = neu[mt]
		n += 1
	return n


static func schlucht(sl, m, kiesel := 0.35) -> void:
	"""a gorge set of kit_schlucht.gd (after bauen()) in the rock of Kapitel 7: the same shape, walls and floor with moss, its recesses
	stay darker; the stones in it in the warm rock colour. kiesel: how much of the floor is bare (0 = all moss)"""
	if sl == null or sl.mesh_mi == null or not is_instance_valid(sl.mesh_mi):
		return
	var arr: Array = (sl.mesh_mi.mesh as ArrayMesh).surface_get_arrays(0)
	var no: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	var alt: PackedColorArray = arr[Mesh.ARRAY_COLOR]
	var c := PackedColorArray()
	c.resize(no.size())
	for i in range(no.size()):
		var flach := smoothstep(0.7, 0.95, absf(no[i].y))
		c[i] = Color(lerpf(0.5, 1.0, alt[i].a), lerpf(0.5, 0.75 - kiesel, flach), 0.0)
	arr[Mesh.ARRAY_COLOR] = c
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mt := material(m)
	sl.mesh_mi.mesh = am
	sl.mesh_mi.material_override = mt
	var stein := Streu.rock_mat(m, STEIN, false)
	Streu.weather_mats(m, [stein], false)
	var alt_sh = sl.get_script().get_base_script()._fels_sh if sl.get_script().get_base_script() != null else sl.get_script()._fels_sh
	for g in sl.mesh_mi.get_parent().find_children("*", "GeometryInstance3D", true, false):
		var o = (g as GeometryInstance3D).material_override
		if o is ShaderMaterial and (o as ShaderMaterial).shader == alt_sh and alt_sh != null:
			(g as GeometryInstance3D).material_override = stein


static func viele(holder: Node3D, mesh: Mesh, xs: Array, mat: Material, weit: float, schatten := true) -> void:
	"""a MultiMesh in cells of 24 m (visibility range, culling); places in the coordinates of holder"""
	var zellen := {}
	for x in xs:
		var o: Vector3 = (x as Transform3D).origin
		var k := Vector2i(floori(o.x / 24.0), floori(o.z / 24.0))
		if not zellen.has(k):
			zellen[k] = []
		zellen[k].append(x)
	for k in zellen:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = zellen[k].size()
		for i in range(mm.instance_count):
			mm.set_instance_transform(i, zellen[k][i])
			mm.set_instance_color(i, Color.WHITE)
		var vi := MultiMeshInstance3D.new()
		vi.multimesh = mm
		vi.layers = 1
		vi.material_override = mat
		vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vi.visibility_range_end = weit + 17.0
		holder.add_child(vi)


static func ufersteine(holder: Node3D, m, pts: PackedVector2Array, hoehe: Callable, frei: Callable, saat := 7) -> void:
	"""stones in and beside a stream: single blocks, groups of pebbles; frei(p) = may one lie there (ways stay clear)"""
	var rng := RandomNumberGenerator.new()
	rng.seed = saat
	var gross := []
	var klein := []
	for i in range(1, pts.size() - 1):
		var d := (pts[i + 1] - pts[i - 1]).normalized()
		var q := Vector2(-d.y, d.x)
		for k in range(4):
			var p := pts[i] + d * rng.randf_range(-1.5, 1.5) + q * rng.randf_range(0.7, 2.7) * (1.0 if rng.randf() < 0.5 else -1.0)
			if not frei.call(p):
				continue
			var b := Basis(Vector3.UP, rng.randf() * TAU)
			if k == 0 and rng.randf() < 0.75:
				var s := rng.randf_range(0.2, 0.62) * (1.0 if rng.randf() < 0.85 else 1.6)
				gross.append(Transform3D(b.scaled(Vector3(s, s * 0.8, s)), Vector3(p.x, float(hoehe.call(p.x, p.y)) - 0.1 * s, p.y)))
			elif k > 0:
				klein.append(Transform3D(b.scaled(Vector3.ONE * rng.randf_range(0.7, 1.4)), Vector3(p.x, float(hoehe.call(p.x, p.y)) - 0.02, p.y)))
	var mt := Streu.rock_mat(m, STEIN, false)
	Streu.weather_mats(m, [mt], false)
	viele(holder, Streu.rock_mesh("karst3"), gross, mt, 110.0)
	viele(holder, Streu.pebbles_mesh(1), klein, mt, 36.0, false)
