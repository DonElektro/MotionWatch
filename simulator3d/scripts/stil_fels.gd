extends RefCounted
## Stil «Landschaft» (Probestück 23.12.2026), Teil Fels: der bemooste, geschichtete Kalkfels von Kapitel 7 (shaders/k7_fels.gdshader)
## für Quader und Platten anderer Kapitel, dazu wärmere Farben für die gestreuten Blöcke.
## ACHTUNG: im Shader heisst die Eckpunkt-Farbe r = Licht, g = Moos-Neigung, b = nass (nicht «Farbe»). Netze ohne Eckpunkt-Farbe
## (BoxMesh) wären ganz nass; darum immer mit quader() oder faerben().

const Streu = preload("res://scripts/boden_streu.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Quality = preload("res://scripts/quality.gd")

const TON := Vector3(0.47, 0.42, 0.335)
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


static func bloecke_waermer(holder: Node, m, k := 0.65) -> int:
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
			kopie.set_shader_parameter("tint", c.lerp(Color(0.56, 0.485, 0.37), k))
			kopie.set_shader_parameter("moss_k", 0.62)
			Streu.weather_mats(m, [kopie], false)
			neu[mt] = kopie
		(vi as MultiMeshInstance3D).material_override = neu[mt]
		n += 1
	return n
