extends RefCounted
## Stil «Landschaft», Teil Riesenarve (Besitzer 24.12.2026, 03:04: «feinere Blattbüschel, sichtbarer Stamm und Äste, Krone höher, Farbe
## weniger einheitlich»): eine uralte Arve wie ein Kandelaber – der Stamm mit Foto-Rinde bis zuoberst, einzelne Äste ab gut 5 m Höhe, an
## jedem Ast-Ende eine KLEINE Arven-Krone aus baeume.gd (gleiche Netze und Fernbilder wie alle Arven: kleine Krone = feine Nadelbüschel).
## Nur das Bild. Der Stamm mit Hindernis und Wärmebild bleibt «riesenarve» (kit_k6_bib.gd, krone: false); die Rinde liegt 1,2 cm darüber,
## das Zeichen an der dicksten Arve steht weiter davor (kit_k6.gd: 3 cm).

const Baeume = preload("res://scripts/baeume.gd")
const FARBEN := ["33522c", "40592f", "2b4a30"]


static func bauen(bib, holder: Node3D, m, liste: Array) -> void:
	"""liste: [[foot (valley), turn, radius at the foot], …]"""
	var B := {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array(), "uv2": PackedVector2Array(), "c": PackedColorArray(),
			"cu": PackedFloat32Array(), "i": PackedInt32Array()}
	var c := Color(1, 1, 1, (Baeume.RINDE_ARTEN.find("arve") + 0.5) / 16.0)
	var kronen := [[], [], []]
	var rng := RandomNumberGenerator.new()
	rng.seed = 6677
	for e in liste:
		var f: Vector3 = e[0]
		var r: float = e[2]
		var dreh := Basis(Vector3.UP, float(e[1]))
		var st := [Vector3(0, -0.3, 0), Vector3(0, 2.5, 0), Vector3(0, 5.0, 0), Vector3(0.15, 7.4, 0.1), Vector3(0.2, 9.8, 0.1), Vector3(0.45, 12.0, 0.0)]
		var ra := [1.03, 0.885, 0.77, 0.66, 0.56, 0.22].map(func(x): return x * r + 0.012)
		_rohr(B, st.map(func(p): return f + dreh * p), ra, 12, c)
		_krone(kronen, rng, f + dreh * (st[5] as Vector3) - Vector3(0, 0.8, 0), rng.randf_range(0.58, 0.72))
		var n := rng.randi_range(6, 7)
		for k in range(n):
			var u := float(k) / (n - 1)
			var y := lerpf(5.4, 10.8, u) + rng.randf_range(-0.3, 0.3)
			var a := k * 2.4 + rng.randf_range(-0.3, 0.3)
			var d := Vector3(cos(a), 0, sin(a))
			var l := lerpf(3.5, 1.6, u) * rng.randf_range(0.85, 1.15) + r
			var von := Vector3(0.15 * smoothstep(5.0, 7.4, y), y, 0.1 * smoothstep(5.0, 7.4, y))
			var bis := von + d * l + Vector3(0, l * rng.randf_range(0.2, 0.42), 0)
			var mitte := von.lerp(bis, 0.55) - Vector3(0, l * 0.09, 0)             # it hangs a little, then rises
			var dick := r * lerpf(0.26, 0.16, u) + 0.03
			_rohr(B, [f + dreh * von, f + dreh * mitte, f + dreh * bis, f + dreh * (bis + Vector3(0, 0.7, 0))], [dick, dick * 0.72, dick * 0.5, 0.03], 7, c)
			_krone(kronen, rng, f + dreh * bis - Vector3(0, 0.25, 0), lerpf(0.52, 0.42, u) * rng.randf_range(0.88, 1.15))
	for i in range(FARBEN.size()):
		bib.many("arve", kronen[i], {"col": FARBEN[i], "noob": true})
	var mi := MeshInstance3D.new()
	mi.name = "stil_arven_rinde"
	mi.mesh = Baeume._bark_mesh(B)
	mi.material_override = _rinde_mat(m)
	mi.layers = 1
	mi.visibility_range_end = 700.0
	holder.add_child(mi)


static func _krone(kronen: Array, rng: RandomNumberGenerator, p: Vector3, gr: float) -> void:
	(kronen[rng.randi() % kronen.size()] as Array).append([p, rng.randf() * TAU, gr])


static func _rohr(B: Dictionary, pts: Array, ra: Array, seiten: int, c: Color) -> void:
	var null_ := pts.map(func(_p): return 0.0)
	Baeume._tube(B, pts, ra, seiten, c, pts[0], null_, null_)


static func _rinde_mat(m) -> ShaderMaterial:
	"""the bark of baeume.gd flush(), at every distance and without wind (thick old wood)"""
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/rinde.gdshader")
	mt.set_shader_parameter("noise_tex", m.noise_tex)
	mt.set_shader_parameter("near_d", 1.0e5)
	var bc := PackedColorArray()
	var bp := PackedColorArray()
	var lg := PackedFloat32Array()
	for a in Baeume.RINDE_ARTEN:
		bc.append(Baeume.RINDE_FOTO.get(a, Baeume.RINDE[a]))
		var v: Vector4 = Baeume.RINDE_P[a]
		bp.append(Color(v.x, v.y, v.z, v.w))
		lg.append(float(Baeume.RINDE_LAGE.get(a, -1)))
	mt.set_shader_parameter("bark_cols", bc)
	mt.set_shader_parameter("bark_p", bp)
	var rt := Baeume.rinde_tex()
	if rt != null:
		mt.set_shader_parameter("foto", 1.0)
		mt.set_shader_parameter("foto_tex", rt)
		mt.set_shader_parameter("foto_ref", PackedColorArray(Baeume.RINDE_REF))
		mt.set_shader_parameter("foto_lage", lg)
	return mt
