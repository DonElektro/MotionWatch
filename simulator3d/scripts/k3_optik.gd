extends "res://scripts/tal_optik.gd"
## Kapitel 3 «Der Seeblock»: am Gumpisee dichte Wiese bis ans Ufer, Schilf in Gruppen, Ufersteine; Seeblock, Trittsteine, Blöcke und Stufen aus
## dem Kalkfels von Kapitel 7. Der Seeblock behält seine Form (Zeichen, Riss und Kiste liegen auf ihr), nur das Material ist neu. Frei
## bleiben Duftspur, Parcours, Strand mit den Stämmen, Feuer, Lias Zelt, Floss-Strecke und 15 m um den Seeblock. Der Feuerabend behält
## sein Licht.


func werte() -> Dictionary:
	return {"ton": Vector3(0.6, 0.555, 0.46), "warm": Vector3(1.25, 1.03, 0.76), "moos": 0.45, "teil": 0.95, "dunkel": 1.2, "nacht": 1.7,
			"licht": {"sonne": 1.45, "umgebung": 1.05, "belichtung": 1.04, "dunst": 0.0009, "sonne_farbe": Color(1.0, 0.88, 0.68),
				"umgebung_farbe": Color(0.76, 0.79, 0.8), "dunst_farbe": Color(0.84, 0.85, 0.8)}}


func mitten() -> Array:
	return [[Vector2(-30.0, -330.0), 190.0, 330.0], [Vector2(-10.0, -16.5), 60.0, 160.0]]


func frei_liste() -> Array:
	var L := []
	for n in par.daten.WEGE:
		var w: Array = par.daten.WEGE[n]
		for i in range(w.size() - 1):
			L.append([par.tal(w[i][0], w[i][1]), par.tal(w[i + 1][0], w[i + 1][1]), 0.5])
	var z := Vector2(-10.0, -16.5)                               # Lia's tent, the prints behind it
	L.append([z, z + Vector2(0.01, 0), 2.1])
	L.append([Vector2(-9.7, -18.0), Vector2(-9.2, -31.0), 0.55])
	for e in [[par.daten.FEUER, 1.7], [par.daten.FLOSS["bau"], 2.0]]:
		var c: Vector2 = par.tal(float(e[0][0]), float(e[0][1]))
		L.append([c, c + Vector2(0.01, 0), e[1]])
	return L


func dichte_dazu(x: float, z: float, d: Vector2) -> Vector2:
	var e: float = Bt._ell(Vector2(x, z), Bt.LAKE1)
	if e < 1.18:                                                 # the shore: grass thins out towards the water
		return Vector2(0.8 * smoothstep(1.04, 1.12, e), 0.12)
	return d


func _am_strand(p: Vector2) -> bool:
	"""where one walks, builds the raft, poles across or lands: nothing new there"""
	var sq: Vector2 = par.sq(p)
	if sq.x > -4.0 and sq.x < 32.0 and sq.y < 16.0:
		return true
	if sq.distance_to(Vector2(42.0, 38.0)) < 15.0:
		return true
	var k: Array = [par.daten.FLOSS["start"]] + par.daten.FLOSS["kurs"]
	for i in range(k.size() - 1):
		if Geometry2D.get_closest_point_to_segment(sq, Vector2(k[i][0], k[i][1]), Vector2(k[i + 1][0], k[i + 1][1])).distance_to(sq) < float(par.daten.FLOSS["breite"]) + 1.5:
			return true
	return false


func _ufer_punkt(a: float, e: float) -> Vector2:
	var lk: Array = Bt.LAKE1
	return (lk[0] as Vector2) + Vector2(cos(a) * float(lk[1]) * e, sin(a) * float(lk[2]) * e).rotated(float(lk[3]))


func _bach_teich(e: Dictionary) -> void:
	"""the wide place of the brook under the stepping stones: it was a bright rectangle. The same water surface, uneven bank, the water of
	the other chapters"""
	if e["node"] == null:
		return
	_setzen(e["node"], "visible", false)
	var d: Dictionary = e["d"]
	var a := float(d["ls"]) + 0.25
	var b := float(d["lq"]) + 0.25
	var y: float = float(e["top"]) + 0.01
	var ringe := [0.0, 0.35, 0.6, 0.76, 0.87, 0.96, 1.03, 1.1]
	var ufer := [0.0, 0.1, 0.25, 0.35, 0.45, 0.6, 0.8, 1.0]        # (the shader frays the bank: only outside of the place where one gets wet)
	var n := 64
	var P := []
	for r in ringe:
		for i in range(n):
			var w := TAU * i / n
			var c := cos(w)
			var s := sin(w)
			var rad := pow(pow(absf(c) / a, 4.0) + pow(absf(s) / b, 4.0), -0.25) * (1.0 + 0.09 * _nz.get_noise_2d(c * 40.0, s * 40.0))
			P.append(Vector2(float(d["s"]) + c * rad * float(r), float(d["q"]) + s * rad * float(r)))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in range(ringe.size() - 1):
		for i in range(n):
			var i2 := (i + 1) % n
			for k in [[r, i], [r + 1, i], [r, i2], [r, i2], [r + 1, i], [r + 1, i2]]:
				var sq: Vector2 = P[int(k[0]) * n + int(k[1])]
				var t: Vector2 = par.tal(sq.x, sq.y)
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(-sq.y, sq.x))
				st.set_uv2(Vector2(float(ufer[int(k[0])]), 0.05))
				st.add_vertex(Vector3(t.x, y, t.y))
	var mi := MeshInstance3D.new()
	mi.name = "bach_teich"
	mi.mesh = st.commit()
	var mt := wasser_mt()
	mt.set_shader_parameter("tiefe_farbe", Vector3(0.025, 0.14, 0.122))
	mi.material_override = mt
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _eigenes() -> void:
	_felsteile()
	_bach_teich(par.dinge["bach"])
	var rng := RandomNumberGenerator.new()
	rng.seed = 3303
	var wl: float = Bt.level_of(Bt.LAKE1)
	var schilf := []
	var farben := []
	var gross := []
	var klein := []
	var n := 2600
	for i in range(n):
		var a := TAU * i / n + rng.randf_range(-0.002, 0.002)
		var r1 := rng.randf()
		var r2 := rng.randf()
		var mitte := _ufer_punkt(a, 1.0)
		var gr := _nz.get_noise_2d(mitte.x * 0.55, mitte.y * 0.55)
		if gr > 0.12:                                             # reeds in groups, their feet in the water
			for j in range(2):
				var p := _ufer_punkt(a, rng.randf_range(0.955, 1.012))
				var y: float = Bt.H(p.x, p.y)
				if _am_strand(p) or y < wl - 1.1 or y > wl + 0.35:
					continue
				var h := rng.randf_range(2.6, 4.6) * (0.8 + 0.6 * gr)
				schilf.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(0.95, h, 0.95)), Vector3(p.x, maxf(y, wl - 0.5) - 0.03, p.y)))
				farben.append(Color(0.44, 0.5, 0.2).lerp(Color(0.6, 0.57, 0.3), rng.randf()))
		elif r1 < 0.5:                                            # stones between them
			var p := _ufer_punkt(a, rng.randf_range(0.985, 1.075))
			if _am_strand(p):
				continue
			var y: float = Bt.H(p.x, p.y)
			var s := rng.randf_range(0.16, 0.5) * (1.7 if r2 > 0.93 else 1.0)
			var b := Basis(Vector3.UP, rng.randf() * TAU)
			if r2 > 0.55:
				gross.append(Transform3D(b.scaled(Vector3(s, s * 0.75, s)), Vector3(p.x, y - 0.12 * s, p.y)))
			else:
				klein.append(Transform3D(b.scaled(Vector3.ONE * rng.randf_range(0.7, 1.4)), Vector3(p.x, y - 0.02, p.y)))
	var stein := _stein_mt(StilFels.STEIN)
	_viele(Streu.rock_mesh("karst3"), gross, stein, 120.0, true)
	_viele(Streu.pebbles_mesh(1), klein, stein, 40.0)
	if wiese != null:
		var sm: ShaderMaterial = wiese._mat.duplicate()
		sm.set_shader_parameter("fade_far", 170.0)
		_merken(sm, true)
		_viele(Nah.tuft_mesh(0), schilf, sm, 170.0, false, farben)
	info_d["schilf"] = schilf.size()
	info_d["ufersteine"] = gross.size() + klein.size()
