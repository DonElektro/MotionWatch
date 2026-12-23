extends "res://scripts/schlucht_optik.gd"
## Kapitel 2 «Wo der Bach zweimal fällt»: warmer, ockerfarbener Kalk mit Moos, Wiese und Farn am Boden, Kiesufer, Bach mit Tiefe,
## zwei Gumpen mit unregelmässigem Ufer, Wasserfälle mit Fäden und Gischt. Gefahrenzonen (gumpe, gumpe2) und Trittsteine: Lage wie im
## Parcours; das gemalte Ufer liegt höchstens 0,35 m daneben.

const BACH_Q := 0.6

var _pools: Array = []                   # [s, half length, half width]


func werte() -> Dictionary:
	return {"ton": Vector3(0.6, 0.485, 0.335), "warm": Vector3(1.32, 0.98, 0.62), "moos": 0.85, "hell": 1.0, "nass": 0.0, "erde": 0.8, "teil": 1.0, "kies": Vector3(0.3, 0.255, 0.18), "versatz": 0.85, "gras": 3.6,
			"blumen": 0.16, "farn": 230, "stein": Color(0.44, 0.365, 0.265),
			"licht": {"sonne": 1.7, "umgebung": 1.55, "belichtung": 1.0, "dunst": 0.002, "sonne_farbe": Color(1.0, 0.88, 0.67),
				"umgebung_farbe": Color(0.74, 0.78, 0.8), "dunst_farbe": Color(0.88, 0.85, 0.75)}}


func aufbauen() -> void:
	_pools.clear()
	for id in ["gumpe", "gumpe2"]:
		if par.dinge.has(id):
			var d: Dictionary = par.dinge[id]["d"]
			_pools.append([float(d["s"]), float(d["ls"]), float(d["lq"])])
	super.aufbauen()


func bach_q(s: float) -> float:
	"""the middle of the stream: a little winding, straight at the falls, the step and the gate"""
	var k := 1.0
	for x in [25.5, 37.0, 44.5]:
		k = minf(k, smoothstep(0.8, 4.0, absf(s - x)))
	if s > 44.0:
		k = 0.0                                              # (the slot in the upper terrace)
	return BACH_Q + k * (0.55 * sin(s * 0.42) + 0.25 * sin(s * 0.93 + 1.0))


func _ufer(q: float, z: float) -> float:
	return 0.22 * sin(q * 1.13 + z * 2.0) + 0.13 * sin(q * 2.7 - z)


func _gumpe_d(s: float, q: float) -> float:
	"""distance to the shore of the nearest pool (negative = in the water)"""
	var d := 1.0e6
	for p in _pools:
		var z := signf(s - float(p[0]))
		d = minf(d, maxf(absf(s - float(p[0])) - float(p[1]) - _ufer(q, z), absf(q) - float(p[2]) - 0.6))
	return d


func nass_bei(s: float, q: float) -> float:
	var n := 1.0 - smoothstep(0.75, 1.6, absf(q - bach_q(s)))
	n = maxf(n, 1.0 - smoothstep(0.0, 0.9, _gumpe_d(s, q)))
	for f in [[44.3, 0.9, 2.6], [59.6, 0.9, 4.0], [25.0, 0.6, 1.6]]:
		n = maxf(n, 1.0 - smoothstep(float(f[2]) * 0.4, float(f[2]), Vector2(s, q).distance_to(Vector2(f[0], f[1]))))
	return n


func rasen_bei(s: float, q: float, rel: float) -> float:
	if rel < -1.0:                                              # the slot of the upper stream
		return 0.1
	var t: Vector2 = sch.tal(s, q)
	var n := _nz.get_noise_2d(t.x * 1.1, t.y * 1.1)
	var u := minf(absf(q - bach_q(s)) - 0.8, _gumpe_d(s, q))
	var g := 0.95 * smoothstep(0.5, 2.0, u + n * 1.6)            # a strip of gravel along the water
	g = minf(g, 1.0 - 0.75 * smoothstep(0.1, 0.45, _nz.get_noise_2d(t.x * 0.7 + 90.0, t.y * 0.7)) * (1.0 - smoothstep(0.3, 2.0, rel)))
	return maxf(g, smoothstep(2.0, 5.0, rel))


func tiefer(s: float, q: float) -> float:
	var g := _gumpe_d(s, q)
	return maxf(0.16 * (1.0 - smoothstep(0.55, 1.35, absf(q - bach_q(s)))), 0.2 * (1.0 - smoothstep(-0.7, 0.1, g)))


func kahl(s: float, q: float) -> bool:
	return s > 52.0 and s < 60.0 and absf(q) < 5.0 or sch._kanal_bei(s, q)


# ---- water -------------------------------------------------------------------------------------------------------------------
func _wasser() -> void:
	var D: Dictionary = par.dinge
	for id in ["gumpe", "gumpe2"]:
		if D.has(id) and D[id]["node"] != null:
			_setzen(D[id]["node"], "visible", false)
	for mi in D["bach"]["teile"]:
		_setzen(mi, "visible", false)
	var mt := StilWasser.material(m)
	mt.set_shader_parameter("tiefe_farbe", Vector3(0.022, 0.108, 0.092))
	for t in [[-13.5, 13.5], [18.8, 24.95], [25.0, 39.9], [42.7, 44.25], [44.8, 59.5]]:
		var pts := PackedVector2Array()
		var hs := PackedFloat32Array()
		var s := float(t[1])
		while true:                                              # with the flow: from above to below
			var q := bach_q(s)
			pts.append(sch.tal(s, q))
			var h: float = sch.boden_sq(s, q)
			if s >= 24.96 and s < 27.2:                           # over the rock step
				h = maxf(h, float(D["stufe"]["top"]))
			hs.append(h + 0.055)
			if s <= float(t[0]) + 0.001:
				break
			s = maxf(s - 0.8, float(t[0]))
		StilWasser.band(self, pts, hs, 1.35 if s < 44.5 else 1.8, mt)
	var pm := StilWasser.see_material(m)
	pm.set_shader_parameter("tiefe_farbe", Vector3(0.022, 0.108, 0.092))
	pm.set_shader_parameter("tempo", 0.25)
	for p in _pools:
		_gumpe(p, pm)
	for id in ["wasserfall", "wasserfall2"]:
		_fall_neu(D[id])
	_faelle_stufe(D["stufe"])
	_ufersteine()


func _gumpe(p: Array, mt: Material) -> void:
	"""a pool from wall to wall with an uneven shore; UV2.x = 0 in the middle … 1 at the shore"""
	var lq := float(p[2]) + 0.8
	var n := int(lq * 2.0 / 0.4)
	var rei := [-1.12, -1.0, -0.86, -0.68, -0.4, 0.0, 0.4, 0.68, 0.86, 1.0, 1.12]
	var y: float = float(sch.boden_sq(float(p[0]), 0.0)) + 0.062
	var P := []
	for i in range(n + 1):
		var q := lerpf(-lq, lq, float(i) / n)
		var rand := 1.0 - smoothstep(0.0, 1.6, lq - absf(q))
		for r in rei:
			var z := signf(r)
			var s: float = float(p[0]) + float(r) * (float(p[1]) + _ufer(q, z))
			P.append([sch.tal(s, q), Vector2(s, q), clampf(maxf(absf(r) / 1.12, rand), 0.0, 1.0)])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := rei.size()
	for i in range(n):
		for j in range(w - 1):
			for k in [i * w + j, (i + 1) * w + j, i * w + j + 1, i * w + j + 1, (i + 1) * w + j, (i + 1) * w + j + 1]:
				var e: Array = P[k]
				st.set_normal(Vector3.UP)
				st.set_uv(e[1])
				st.set_uv2(Vector2(e[2], 0.06))
				st.add_vertex(Vector3((e[0] as Vector2).x, y, (e[0] as Vector2).y))
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mt
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _fall_netz(breite: float, hoch: float, bauch: float) -> ArrayMesh:
	"""a sheet of water, a little curved, wider towards the foot (UV like a QuadMesh)"""
	var nx := 8
	var ny := 12
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pt := func(i: int, j: int) -> Array:
		var u := float(i) / nx
		var v := float(j) / ny
		var x := (u - 0.5) * breite * (1.0 + 0.28 * v)
		return [Vector3(x, hoch * (0.5 - v), bauch * (1.0 - pow(u * 2.0 - 1.0, 2.0)) + 0.25 * sqrt(v)), Vector2(u, v)]
	for i in range(nx):
		for j in range(ny):
			for e in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
				var a: Array = pt.call(e[0], e[1])
				st.set_normal(Vector3(0, 0.25, 1).normalized())
				st.set_uv(a[1])
				st.add_vertex(a[0])
	return st.commit()


func _fall_neu(e: Dictionary) -> void:
	var n: Node3D = e["node"]
	for c in n.get_children():
		_setzen(c, "visible", false)
	var d: Dictionary = e["d"]
	var b := float(d.get("breite", 1.2))
	var h := float(d["top"]) + 0.6
	var mi := MeshInstance3D.new()
	mi.mesh = _fall_netz(b * 1.15, h, 0.12)
	mi.material_override = StilWasser.Natur.fall_material(m, b * 1.15, h, false)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.transform = n.transform
	var c: Vector2 = e["c"]
	StilWasser.gischt(self, Vector3(c.x, float(par._H(c.x, c.y)), c.y) - Vector3(sch.d.x, 0, sch.d.y) * 0.35, b)


func _faelle_stufe(e: Dictionary) -> void:
	"""the stream runs over the rock step: a small cascade (the edge beside it stays free)"""
	var c: Vector2 = sch.tal(24.93, bach_q(25.0))
	var u: float = par._H(c.x, c.y)
	var h := float(e["top"]) - u + 0.08
	var mi := MeshInstance3D.new()
	mi.mesh = _fall_netz(0.95, h, 0.07)
	mi.material_override = StilWasser.Natur.fall_material(m, 0.95, h, false)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.position = Vector3(c.x, u + h * 0.5, c.y)
	mi.rotation.y = -par.rot


func _ufersteine() -> void:
	"""stones along the banks (small ones: nobody trips over them), not on the way"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 2207
	var mt := Streu.rock_mat(m, werte()["stein"], false)
	var X := [[], []]
	for i in range(150):
		var s := rng.randf_range(-12.0, 43.5)
		var q := bach_q(s) + (-1.0 if rng.randf() < 0.5 else 1.0) * rng.randf_range(0.65, 1.25)
		if i % 3 == 0:
			var p: Array = _pools[i % 2]
			q = rng.randf_range(-7.5, 7.5)
			var z := -1.0 if rng.randf() < 0.5 else 1.0
			s = float(p[0]) + z * (float(p[1]) + _ufer(q, z) + rng.randf_range(-0.15, 0.4))
		if _weg_d(Vector2(s, q)) < 0.9 or absf(s - 26.0) < 1.4 or absf(s - 37.0) < 0.7:
			continue
		var t: Vector2 = sch.tal(s, q)
		var g := rng.randf_range(0.14, 0.42)
		X[i % 2].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(g * 1.2, g * 0.8, g)), Vector3(t.x, float(sch.boden_sq(s, q)) - 0.08, t.y)))
	_viele(Streu.rock_mesh("karst3"), X[0], mt, 60.0, true)
	_viele(Streu.rock_mesh("round"), X[1], mt, 60.0, true)


func _eigenes() -> void:
	# the log over the second pool: real wood, exactly as thick and as long
	var b: Dictionary = par.dinge.get("baum", {})
	if b.is_empty():
		return
	for mi in (b["node"] as Node3D).get_children():
		if mi is MeshInstance3D and (mi as MeshInstance3D).layers & 1:
			_setzen(mi, "mesh", _stamm(0.22, float(b["d"]["ls"]) * 2.0 + 0.4))
			_setzen(mi, "material_override", Streu.wood_mat(m, false))


	var tor: Dictionary = par.dinge.get("tor", {})                # the gate: old boards instead of plain brown
	if not tor.is_empty():
		for mi in (tor["node"] as Node3D).get_children():
			if mi is MeshInstance3D and (mi as MeshInstance3D).layers & 1 and mi != tor.get("riegel"):
				_setzen(mi, "mesh", StilFels.faerben((mi as MeshInstance3D).mesh, Color(1.0, 0.0, 0.7)))
				_setzen(mi, "material_override", Streu.wood_mat(m, false))


func _stamm(r: float, laenge: float) -> ArrayMesh:
	"""a straight trunk along y with rough bark (the cut ends light: colour b)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 14
	var ri := 16
	var pt := func(i: int, j: int) -> Vector3:
		var a := TAU * (i % n) / n
		var v := float(j) / ri
		var k := 1.0 + 0.07 * _nz.get_noise_3d(cos(a) * 14.0, v * laenge * 7.0, sin(a) * 14.0) - 0.05 * absf(sin(a * 5.0 + v * 2.0))
		return Vector3(cos(a) * r * k, (v - 0.5) * laenge, sin(a) * r * k)
	for i in range(n):
		for j in range(ri):
			for e in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
				var p: Vector3 = pt.call(e[0], e[1])
				st.set_normal(Vector3(p.x, 0, p.z).normalized())
				st.set_color(Color(0.9, 0.0, 0.0))
				st.add_vertex(p)
		for y in [0, ri]:
			var c := Vector3(0, (float(y) / ri - 0.5) * laenge, 0)
			for p in ([c, pt.call(i, y), pt.call(i + 1, y)] if y == 0 else [c, pt.call(i + 1, y), pt.call(i, y)]):
				st.set_normal(Vector3(0, -1 if y == 0 else 1, 0))
				st.set_color(Color(1.0, 0.0, 1.0))
				st.add_vertex(p)
	return st.commit()
