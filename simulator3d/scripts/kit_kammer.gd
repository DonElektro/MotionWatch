extends RefCounted
## Die Kammer der Kristallkluft am Tschingelspitz (Kapitel 5, 29.11.2026): Felswände, Felsdach, eine Felsrippe aussen, der
## Eingang in der Ostwand (vom {bezug} zugemauert, unten ein Loch für Maggie), die Kristalle, der erste Sonnenstrahl und hinten
## in der Westwand der Gang nach Westen (Lichtschein, Zugluft). Eigene Lage in Tal-Koordinaten (Achse von Kapitel 5:
## s = 640 − z, q = x + 830; Daten: kit_k5_daten.gd KAMMER) - unabhängig von der Achse des Kapitels, das sie baut.
## Kapitel 5 baut sie mit allem; Kapitel 6 (Start in der Kammer) ohne das Ende des Gangs, ohne die Sperre und ohne Mauer:
##   var kammer = preload("res://scripts/kit_kammer.gd").new()
##   kammer.bauen(par, main, {"gang_ende": false, "sperre": false, "mauer": false})   # par: kit_parcours.gd (holder, part …)
## Der Boden der Kammer ist Tal-Höhe 745.0 (ebener Platz im Gelände: in K5 kit_k5_daten.gd SCHLUCHT.grat.plaetze).

const Schlucht = preload("res://scripts/kit_schlucht.gd")
const D5 = preload("res://scripts/kit_k5_daten.gd")
const K_ := D5.KAMMER

var par
var main
var _rng := RandomNumberGenerator.new()
var _mauer_steine: Array = []
var _kristalle: Array = []
var _sonne_licht: SpotLight3D = null
var _gang_licht: Array = []
var _zug_pt: CPUParticles3D = null


func _init() -> void:
	_rng.seed = 5205


static func tal_k5(sv: float, qv: float) -> Vector2:
	"""[s, q] of Kapitel 5 -> valley (x, z)"""
	var o: Vector2 = D5.ACHSE[0]
	var d: Vector2 = (D5.ACHSE[1] as Vector2).normalized()
	return o + d * sv + Vector2(-d.y, d.x) * qv


func _tal(sv: float, qv: float) -> Vector2:
	return tal_k5(sv, qv)


func _box(n_par: Node3D, s0: float, s1: float, q0: float, q1: float, y0: float, y1: float, col := Color(0.55, 0.53, 0.5), moos := true) -> MeshInstance3D:
	"""a rock box in the frame of the axis (valley height y0 … y1); moos: the rock shader (moss on flat tops), else plain rock"""
	var c: Vector2 = _tal((s0 + s1) * 0.5, (q0 + q1) * 0.5)
	var n: Node3D = par.node(n_par, Vector3(c.x, (y0 + y1) * 0.5, c.y), 0.0)
	var mi: MeshInstance3D = par.part(n, par.boxm(absf(q1 - q0), absf(y1 - y0), absf(s1 - s0)), Vector3.ZERO, col, "stone")
	if moos:
		par.fels(mi)                                      # (else: the plain stone of the parcours - no moss on the floor)
	return mi


func _wand(s0: float, s1: float, q0: float, q1: float, ht := 3.0) -> void:
	"""a wall for people and for the camera (main's obstacles)"""
	var c: Vector2 = _tal((s0 + s1) * 0.5, (q0 + q1) * 0.5)
	var w: Vector3 = par.W(Vector3(c.x, float(K_["boden"]), c.y))
	main.add_obstacle_box(w, absf(q1 - q0), absf(s1 - s0), 0.0)
	main.set_obstacle_height(ht)


func bauen(par_, main_, opts := {}) -> void:
	"""the chamber of the crystal cleft: rock walls, a rock roof, a rock rib around it; the entrance in the east wall (sealed by
	the {bezug}: stacked stones with a hole for Maggie at the bottom), the passage to the west in the west wall"""
	par = par_
	main = main_
	var K: Dictionary = K_
	var gang_ende := bool(opts.get("gang_ende", true))
	var sperre := bool(opts.get("sperre", true))
	var mit_mauer := bool(opts.get("mauer", true))
	var c: Array = K["c"]
	var y0 := float(K["boden"])
	var ht := float(K["hoehe"])
	var d := float(K["wand"])
	var s0 := float(c[0]) - float(K["ls"])
	var s1 := float(c[0]) + float(K["ls"])
	var q0 := float(c[1]) - float(K["lq"])
	var q1 := float(c[1]) + float(K["lq"])
	var top := y0 + ht + d
	var n := Node3D.new()
	n.name = "kit_kammer"
	par.holder.add_child(n)
	var e: Dictionary = K["eingang"]
	var eb := float(e["breite"]) * 0.5
	var es := float(e["s"])
	var g: Dictionary = K["gang"]
	var gb := float(g["breite"]) * 0.5
	var gs := float(g["s"])
	var gh := float(g["hoehe"])
	var gl := float(g["laenge"])
	_box(n, s1, s1 + d, q0 - d, q1 + d, y0 - 0.4, top)                                    # north
	_box(n, s0 - d, s0, q0 - d, q1 + d, y0 - 0.4, top)                                    # south
	_box(n, s0, gs - gb, q0 - d, q0, y0 - 0.4, top)                                       # west, beside the passage
	_box(n, gs + gb, s1, q0 - d, q0, y0 - 0.4, top)
	_box(n, gs - gb, gs + gb, q0 - d, q0, y0 + gh, top)                                   # (over the passage)
	_box(n, s0, es - eb, q1, q1 + d, y0 - 0.4, top)                                       # east, beside the entrance
	_box(n, es + eb, s1, q1, q1 + d, y0 - 0.4, top)
	_box(n, es - eb, es + eb, q1, q1 + d, y0 + float(e["hoehe"]), top)                    # (over the entrance)
	_box(n, s0 - d, s1 + d, q0 - d, q1 + d, y0 + ht, top, Color(0.5, 0.48, 0.46))        # the roof
	_box(n, s0, s1, q0, q1, y0 - 0.3, y0 + 0.02, Color(0.46, 0.44, 0.41), false)         # the rock floor (over the meadow of the place)
	_box(n, gs - gb, gs + gb, q0 - d - gl, q0, y0 - 0.3, y0 + 0.02, Color(0.46, 0.44, 0.41), false)   # the floor of the passage
	# the passage: 0.9 m wide, low, about 5 m long to the west - at its end a bend with light behind it
	var qe := q0 - d - gl
	_box(n, gs - gb - 0.6, gs - gb, qe, q0 - d, y0 - 0.4, y0 + gh + 0.6)
	_box(n, gs + gb, gs + gb + 0.6, qe, q0 - d, y0 - 0.4, y0 + gh + 0.6)
	_box(n, gs - gb - 0.6, gs + gb + 0.6, qe, q0 - d, y0 + gh, y0 + gh + 0.6)
	if gang_ende:                                       # (Kapitel 6 builds the passage on from here: without it)
		_box(n, gs - gb - 0.6, gs + gb - 0.25, qe - 0.5, qe, y0 - 0.4, y0 + gh + 0.6)    # the end wall: a slit of light on the left
		_box(n, gs - gb - 0.6, gs + gb + 0.6, qe - 1.1, qe - 0.5, y0 - 0.4, y0 + gh + 0.6)
	# the rock rib: rounded masses outside the walls (they never reach inside)
	var fm: Material = Schlucht.fels_material(true, Color(0.95, 0.94, 0.92))
	for kb in [[s1 + d + 1.4, (q0 + q1) * 0.5, top - 0.8, 2.4, 2.6, 6.2], [s0 - d - 1.6, (q0 + q1) * 0.5, top - 0.2, 2.6, 3.4, 6.4],
			[(s0 + s1) * 0.5, (q0 + q1) * 0.5, top + 0.2, 4.4, 1.0, 6.0]] + ([[gs, qe - 1.6, y0 + 1.4, 2.6, 2.6, 2.0]] if gang_ende else []):
		var t2: Vector2 = _tal(float(kb[0]), float(kb[1]))
		var mi := MeshInstance3D.new()
		mi.mesh = par.sphm(1.0, -1.0, 12)
		mi.material_override = fm
		n.add_child(mi)
		mi.position = Vector3(t2.x, float(kb[2]), t2.y)
		mi.scale = Vector3(float(kb[5]), float(kb[4]), float(kb[3]))
	# walls for people and the camera (the entrance stays open; the passage is closed a little way in - Kapitel 6)
	_wand(s1, s1 + d, q0 - d, q1 + d)
	_wand(s0 - d, s0, q0 - d, q1 + d)
	_wand(s0, gs - gb, q0 - d, q0)
	_wand(gs + gb, s1, q0 - d, q0)
	_wand(s0, es - eb, q1, q1 + d)
	_wand(es + eb, s1, q1, q1 + d)
	if sperre:
		_wand(gs - gb, gs + gb, q0 - 0.6, q0 - 0.3, 0.25)                                # (low: the camera sees over it)
	# the seal of the {bezug}: stacked stones in the entrance (the parcours has its deck: «mauer_deck»)
	var steine := Node3D.new()
	steine.name = "kit_mauer"
	n.add_child(steine)
	var yy := y0 if mit_mauer else y0 + 99.0
	var reihe := 0
	while yy < y0 + float(e["hoehe"]) - 0.1:
		var hs := 0.28 + 0.06 * (reihe % 2)
		var sv := es - eb + 0.12
		while sv < es + eb - 0.1:
			var lw := 0.34 + 0.12 * _rng.randf()
			var mitte := sv + lw * 0.5
			if not (reihe == 0 and absf(mitte - es) < 0.24):                              # the hole for Maggie, at the bottom
				var t3: Vector2 = _tal(mitte, q1 + 0.45)
				var st := MeshInstance3D.new()
				st.mesh = par.boxm(0.42, hs, lw - 0.03)
				st.material_override = par.m.mat(Color(0.5, 0.48, 0.44).darkened(_rng.randf() * 0.2))
				steine.add_child(st)
				st.position = Vector3(t3.x, yy + hs * 0.5, t3.y)
				st.rotation.y = 0.0 + _rng.randf_range(-0.08, 0.08)
				_mauer_steine.append(st)
			sv += lw
		yy += hs
		reihe += 1
	if mit_mauer and par.get("dinge") is Dictionary and par.has_method("_deck"):
		par.dinge["mauer_deck"] = {"d": {"art": "wand", "s": es, "q": q1 + 0.45, "ls": eb, "lq": 0.3}, "c": _tal(es, q1 + 0.45),
			"top": y0 + float(e["hoehe"]), "decks": [par._deck(_tal(es, q1 + 0.45), 0.3, eb, y0 + float(e["hoehe"]))], "node": steine}
	# crystals: clusters of slim prisms on the floor and the walls, glassy, a little glow (in the first light: gold)
	var km := StandardMaterial3D.new()
	km.albedo_color = Color(0.85, 0.92, 1.0, 0.55)
	km.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	km.metallic = 0.2
	km.roughness = 0.05
	km.emission_enabled = true
	km.emission = Color(0.55, 0.7, 0.95)
	km.emission_energy_multiplier = 0.35
	km.rim_enabled = true
	var kr := CylinderMesh.new()
	kr.top_radius = 0.0
	kr.bottom_radius = 1.0
	kr.height = 1.0
	kr.radial_segments = 6
	kr.rings = 1
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = kr
	var xs: Array = []
	for i in range(26 if par.lite else 60):
		var sv2 := _rng.randf_range(s0 + 0.3, s1 - 0.3)
		var qv2 := _rng.randf_range(q0 + 0.3, q1 - 1.2)
		var an_wand := _rng.randf() < 0.55
		if an_wand:                                     # along the north and south walls and the back
			var w4 := _rng.randi() % 3
			if w4 == 0:
				sv2 = s1 - 0.15
			elif w4 == 1:
				sv2 = s0 + 0.15
			else:
				qv2 = q0 + 0.15
		elif absf(sv2 - gs) < 1.2 and qv2 < q0 + 2.0:
			continue                                      # the way to the passage stays free
		elif absf(sv2 - es) < 1.0:
			continue                                      # the way in stays free
		var t4: Vector2 = _tal(sv2, qv2)
		var hk := _rng.randf_range(0.25, 0.9)
		var b := Basis(Vector3.UP, _rng.randf() * TAU).rotated(Vector3(_rng.randf() - 0.5, 0, _rng.randf() - 0.5).normalized(), _rng.randf_range(0.0, 0.5))
		var yk := y0 + (_rng.randf_range(0.2, 2.2) if an_wand else 0.0)
		xs.append(Transform3D(b.scaled(Vector3(0.06 + hk * 0.06, hk, 0.06 + hk * 0.06)), Vector3(t4.x, yk + hk * 0.45, t4.y)))
	mm.instance_count = xs.size()
	for i in range(xs.size()):
		mm.set_instance_transform(i, xs[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.material_override = km
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(mmi)
	_kristalle = [mmi, km]
	var kl := OmniLight3D.new()                       # a soft glow of the crystals (visible with the headlamp, stronger in the sun)
	kl.light_color = Color(0.7, 0.82, 1.0)
	kl.light_energy = 0.25
	kl.omni_range = 5.5
	kl.shadow_enabled = false
	var tc: Vector2 = _tal(float(c[0]), float(c[1]))
	kl.position = Vector3(tc.x, y0 + 1.6, tc.y)
	n.add_child(kl)
	_kristalle.append(kl)
	# the first sunbeam through the entrance (on when the wall falls)
	_sonne_licht = SpotLight3D.new()
	_sonne_licht.light_color = Color(1.0, 0.78, 0.45)
	_sonne_licht.light_energy = 0.0
	_sonne_licht.spot_range = 14.0
	_sonne_licht.spot_angle = 22.0
	_sonne_licht.shadow_enabled = false
	var te: Vector2 = _tal(es, q1 + 3.5)
	_sonne_licht.position = Vector3(te.x, y0 + 2.6, te.y)
	n.add_child(_sonne_licht)
	var tz: Vector2 = _tal(float(c[0]), float(c[1]) - 1.0)
	_sonne_licht.look_at_from_position(_sonne_licht.position, Vector3(tz.x, y0 + 0.4, tz.y), Vector3.UP)
	# the light at the end of the passage and the draught (dust motes drifting in, towards the chamber)
	var gl_mat := StandardMaterial3D.new()
	gl_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gl_mat.albedo_color = Color(1.0, 0.93, 0.78)
	gl_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gl_mat.albedo_color.a = 0.0
	var schlitz := MeshInstance3D.new()
	schlitz.mesh = par.boxm(0.02, gh - 0.1, 0.28)
	schlitz.material_override = gl_mat
	var ts: Vector2 = _tal(gs + gb - 0.12, qe - 0.25)
	schlitz.position = Vector3(ts.x, y0 + gh * 0.5, ts.y)
	if gang_ende:
		n.add_child(schlitz)
	var gl_l := OmniLight3D.new()
	gl_l.light_color = Color(1.0, 0.9, 0.72)
	gl_l.light_energy = 0.0
	gl_l.omni_range = 3.4
	gl_l.shadow_enabled = false
	var tg: Vector2 = _tal(gs + 0.2, qe + 0.4)
	gl_l.position = Vector3(tg.x, y0 + 0.8, tg.y)
	n.add_child(gl_l)
	_gang_licht = [gl_mat, gl_l]
	_zug_pt = CPUParticles3D.new()
	_zug_pt.emitting = false
	_zug_pt.amount = 24 if par.lite else 60
	_zug_pt.lifetime = 4.0
	_zug_pt.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_zug_pt.emission_box_extents = Vector3(0.35, 0.5, 0.3)
	var dz: Vector3 = par.W(Vector3(_tal(gs, q0).x, 0, _tal(gs, q0).y)) - par.W(Vector3(_tal(gs, qe).x, 0, _tal(gs, qe).y))
	_zug_pt.direction = Vector3(dz.x, 0.05, dz.z).normalized()
	_zug_pt.spread = 8.0
	_zug_pt.gravity = Vector3.ZERO
	_zug_pt.initial_velocity_min = 0.6
	_zug_pt.initial_velocity_max = 1.0
	_zug_pt.scale_amount_min = 0.5
	_zug_pt.scale_amount_max = 1.0
	var pm := SphereMesh.new()
	pm.radius = 0.008
	pm.height = 0.016
	var pmt := StandardMaterial3D.new()
	pmt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pmt.albedo_color = Color(1.0, 0.95, 0.85)
	pm.material = pmt
	_zug_pt.mesh = pm
	var tp: Vector2 = _tal(gs, qe + 0.6)
	_zug_pt.position = Vector3(tp.x, y0 + 0.7, tp.y)
	n.add_child(_zug_pt)


func gang_licht(on: bool) -> void:
	"""the light at the end of the passage and the draught (Kapitel 5: the last film; Kapitel 6: as it likes)"""
	(_gang_licht[0] as StandardMaterial3D).albedo_color.a = 0.9 if on else 0.0
	(_gang_licht[1] as OmniLight3D).light_energy = 1.4 if on else 0.0
	_zug_pt.emitting = on
