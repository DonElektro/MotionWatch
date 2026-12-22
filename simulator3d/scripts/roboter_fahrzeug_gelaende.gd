extends RefCounted
## Roboter-Labor: Gelände für die Fahrzeuge (Besitzer 21.12.2026 Nr. 46: «Schlamm, Schnee, Fels, Hang», Hang mit einstellbarer
## Steigung). Nördlich der Prüfstrecken der Laufroboter (z > 10, roboter_gelaende.gd bleibt, wie es ist); jede Bahn 4 m breit,
## von x = 0 bis 22 m, davor ein Vorplatz (Laborboden). Jeder Boden trägt den Merker «boden» (roboter_fahrzeug_modell.gd
## BODEN: Haftwert, Gleiten, Rollwiderstand, Einsinken) - dieselben Böden wie draussen im Bergtal.
##   Fels (z 14): Fels-Platte mit Stufe 10 cm, Stufe 20 cm und Felsbrocken · Schlamm (z 19) · Schnee (z 24) · Gras (z 29) ·
##   Kies (z 34) · Hang (z 40, 6 m breit): Rampe mit einstellbarer Steigung (5 … 45°, ab Werk 20°), Untergrund wählbar.
## Ebene 1 (Gelände) wie roboter_gelaende.gd.

const T = preload("res://scripts/i18n.gd")
const G = preload("res://scripts/roboter_gelaende.gd")
const BAHN_X0 := 0.0
const BAHN_X1 := 22.0
const START_X := 0.8                   # on the lane itself (its ground), 4.2 m before the first step
const HANG_X := 2.0                    # where the ramp begins
const HANG_LAENGE := 6.0               # m along the slope
const HANG_PLATEAU := 3.0
# [key, Name, z von, z bis, boden]
const BAHNEN := [["fels", "Fels", 12.0, 16.0, "fels"], ["schlamm", "Schlamm", 17.0, 21.0, "schlamm"],
		["schnee", "Schnee", 22.0, 26.0, "schnee"], ["gras", "Gras", 27.0, 31.0, "gras"], ["kies", "Kies", 32.0, 36.0, "kies"],
		["hang", "Hang", 37.0, 43.0, "gras"]]
const FARBE := {"fels": Color("#8f8a80"), "schlamm": Color("#5b4632"), "schnee": Color("#eef1f5"), "gras": Color("#5f8f3a"),
		"kies": Color("#a8a194"), "labor": Color("#6c7077")}
const STUFE_1 := [5.0, 8.0, 0.10]      # x von, x bis, Höhe (Fels-Bahn)
const STUFE_2 := [11.0, 14.0, 0.20]
const HANG_WERK := 20.0


static func bahn(key: String) -> Array:
	for b in BAHNEN:
		if b[0] == key:
			return b
	return BAHNEN[0]


static func mitte_z(key: String) -> float:
	var b := bahn(key)
	return (float(b[2]) + float(b[3])) * 0.5


static func build(world: Node3D, hang_grad := HANG_WERK, hang_boden := "gras") -> Dictionary:
	"""die Fahrzeug-Bahnen unter «world»; -> {"fz_<bahn>": Start (Transform3D, Blick +X), "fz_start": Fels}"""
	var grid := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = G.GRID_SHADER
	grid.shader = sh
	_platte(world, Vector3(-10.0, -0.5, 10.0), Vector3(BAHN_X0, 0.0, 44.0), grid, "labor", "fz_vorplatz")
	var z := 10.0
	for b in BAHNEN:
		if float(b[2]) > z:                           # the grey strips between the lanes
			_platte(world, Vector3(BAHN_X0, -0.5, z), Vector3(BAHN_X1, 0.0, float(b[2])), grid, "labor", "fz_zwischen_%d" % int(z))
		_platte(world, Vector3(BAHN_X0, -0.5, float(b[2])), Vector3(BAHN_X1, 0.0, float(b[3])), _farbe(str(b[4])), str(b[4]), "fz_" + str(b[0]))
		z = float(b[3])
		G._sign(world, Vector3(BAHN_X0 - 0.4, 0.6, mitte_z(str(b[0]))), T.t(str(b[1])))
	_platte(world, Vector3(BAHN_X0, -0.5, z), Vector3(BAHN_X1, 0.0, 44.0), grid, "labor", "fz_zwischen_end")
	# behind the lanes: more floor, then a low wall all round (nobody drives off the edge of the lab)
	_platte(world, Vector3(BAHN_X1, -0.5, 10.0), Vector3(BAHN_X1 + 8.0, 0.0, 44.0), grid, "labor", "fz_auslauf")
	var wand := _farbe("labor")
	_platte(world, Vector3(BAHN_X1 + 8.0, -0.5, 10.0), Vector3(BAHN_X1 + 8.4, 0.5, 44.4), wand, "labor", "fz_wand_ost")
	_platte(world, Vector3(-10.4, -0.5, 44.0), Vector3(BAHN_X1 + 8.0, 0.5, 44.4), wand, "labor", "fz_wand_nord")
	_platte(world, Vector3(-10.4, -0.5, 10.0), Vector3(-10.0, 0.5, 44.0), wand, "labor", "fz_wand_west")
	_platte(world, Vector3(10.0, -0.5, 9.6), Vector3(BAHN_X1 + 8.4, 0.5, 10.0), wand, "labor", "fz_wand_sued")   # (the walking lanes end at x = 10)
	# Fels: two steps and boulders
	var zf0 := float(bahn("fels")[2])
	var zf1 := float(bahn("fels")[3])
	for st in [STUFE_1, STUFE_2]:
		_platte(world, Vector3(st[0], 0.0, zf0), Vector3(st[1], st[2], zf1), _farbe("fels"), "fels", "fz_stufe_%d" % int(round(float(st[2]) * 100)))
		G._sign(world, Vector3(float(st[0]) - 0.2, float(st[2]) + 0.5, zf0 + 0.3), T.t("Stufe %d cm") % int(round(float(st[2]) * 100)))
	_brocken(world, 15.5, 21.5, zf0 + 0.2, zf1 - 0.2)
	hang(world, hang_grad, hang_boden)
	var out := {}
	for b in BAHNEN:
		out["fz_" + str(b[0])] = Transform3D(Basis(), Vector3(START_X, 0.0, mitte_z(str(b[0]))))
	out["fz_start"] = out["fz_fels"]
	out["fz_hang_quer"] = hang_quer(hang_grad)
	return out


static func hang(world: Node3D, grad: float, boden: String) -> void:
	"""die Rampe der Bahn «Hang» (neu bei jeder Änderung von Steigung / Untergrund)"""
	for c in world.get_children():
		if c.is_in_group("fz_hang"):
			world.remove_child(c)
			c.queue_free()
	grad = clampf(grad, 5.0, 45.0)
	var a := deg_to_rad(grad)
	var lh := HANG_LAENGE * cos(a)
	var rise := HANG_LAENGE * sin(a)
	var z0 := float(bahn("hang")[2]) + 0.2
	var z1 := float(bahn("hang")[3]) - 0.2
	var mat := _farbe(boden)
	var up := _keil(world, Vector3(HANG_X, 0.0, z0), lh, rise, z1 - z0, false, mat, boden)
	var top := _platte(world, Vector3(HANG_X + lh, 0.0, z0), Vector3(HANG_X + lh + HANG_PLATEAU, rise, z1), mat, boden, "fz_hang_oben")
	var dn := _keil(world, Vector3(HANG_X + lh + HANG_PLATEAU, 0.0, z0), lh, rise, z1 - z0, true, mat, boden)
	for n in [up, top, dn]:
		n.add_to_group("fz_hang")
	var l := Label3D.new()
	l.text = T.t("Hang %d°") % int(round(grad))
	l.position = Vector3(HANG_X - 0.3, 0.7, z0 + 0.4)
	l.font_size = 64
	l.pixel_size = 0.0035
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.modulate = Color("#1b2430")
	l.outline_modulate = Color(1, 1, 1, 0.8)
	l.outline_size = 10
	l.add_to_group("roboter_schild")
	l.add_to_group("fz_hang")
	world.add_child(l)


static func hang_quer(grad: float) -> Transform3D:
	"""quer am Hang (Mitte der Steigung): Blick −Z (der Höhenlinie nach), rechts = bergauf"""
	var a := deg_to_rad(clampf(grad, 5.0, 45.0))
	var lh := HANG_LAENGE * cos(a)
	var x := HANG_X + lh * 0.5
	var nrm := Vector3(-sin(a), cos(a), 0)
	var bx := Vector3(0, 0, -1)
	var bz := bx.cross(nrm).normalized()
	return Transform3D(Basis(bx, nrm, bz), Vector3(x, lh * 0.5 * tan(a), mitte_z("hang")))


static func hang_hoch(grad: float) -> Transform3D:
	"""am Fuss der Rampe, Blick bergauf"""
	return Transform3D(Basis(), Vector3(HANG_X - 1.2, 0.0, mitte_z("hang")))


static func _farbe(boden: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = FARBE.get(boden, FARBE["labor"])
	m.roughness = 0.25 if boden == "schnee" else (0.55 if boden == "schlamm" else 0.95)
	return m


static func _platte(world: Node3D, a: Vector3, b: Vector3, mat: Material, boden: String, nm: String) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.name = nm
	sb.collision_layer = 1
	sb.collision_mask = 0
	sb.set_meta("boden", boden)
	var pm := PhysicsMaterial.new()
	pm.friction = float({"fels": 0.9, "schlamm": 0.5, "schnee": 0.35, "gras": 0.75, "kies": 0.55}.get(boden, 0.85))
	sb.physics_material_override = pm
	sb.position = (a + b) * 0.5
	world.add_child(sb)
	var size := (b - a).abs()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	sb.add_child(mi)
	return sb


static func _keil(world: Node3D, start: Vector3, ln: float, rise: float, width: float, down: bool, mat: StandardMaterial3D, boden: String) -> StaticBody3D:
	"""ein Keil (konvex) von start über ln m (x), auf der Breite width (z ab start.z), hoch um rise (oder hinunter)"""
	var sb := StaticBody3D.new()
	sb.name = "fz_hang_ab" if down else "fz_hang_auf"
	sb.collision_layer = 1
	sb.collision_mask = 0
	sb.set_meta("boden", boden)
	world.add_child(sb)
	var y0 := rise if down else 0.0
	var y1 := 0.0 if down else rise
	var pts := PackedVector3Array()
	for q in [Vector3(0, 0, 0), Vector3(ln, 0, 0), Vector3(0, 0, width), Vector3(ln, 0, width),
			Vector3(0, y0, 0), Vector3(ln, y1, 0), Vector3(0, y0, width), Vector3(ln, y1, width)]:
		if not pts.has(q):
			pts.append(q)
	sb.position = start
	var cs := CollisionShape3D.new()
	var cv := ConvexPolygonShape3D.new()
	cv.points = pts
	cs.shape = cv
	sb.add_child(cs)
	var stt := SurfaceTool.new()
	stt.begin(Mesh.PRIMITIVE_TRIANGLES)
	var A := Vector3(0, y0, 0)
	var B := Vector3(ln, y1, 0)
	var C := Vector3(ln, y1, width)
	var D := Vector3(0, y0, width)
	var lo := [Vector3(0, 0, 0), Vector3(ln, 0, 0), Vector3(ln, 0, width), Vector3(0, 0, width)]
	var quads := [[A, D, C, B], [lo[0], A, B, lo[1]], [lo[3], lo[2], C, D]]
	quads.append([lo[1], B, C, lo[2]] if not down else [lo[0], A, D, lo[3]])
	for qd in quads:
		for tri in [[qd[0], qd[1], qd[2]], [qd[0], qd[2], qd[3]]]:
			for v in tri:
				stt.add_vertex(v)
	stt.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = stt.commit()
	var m2 := mat.duplicate() as StandardMaterial3D
	m2.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m2
	sb.add_child(mi)
	return sb


static func _brocken(world: Node3D, x0: float, x1: float, z0: float, z1: float) -> void:
	"""Felsbrocken (halb eingegraben, Ø 16 … 40 cm) auf der Fels-Bahn"""
	var sb := StaticBody3D.new()
	sb.name = "fz_brocken"
	sb.collision_layer = 1
	sb.collision_mask = 0
	sb.set_meta("boden", "fels")
	world.add_child(sb)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4646
	var mat := _farbe("fels")
	for i in 22:
		var r := rng.randf_range(0.08, 0.20)
		var pos := Vector3(rng.randf_range(x0, x1), -r * 0.35, rng.randf_range(z0, z1))
		var cs := CollisionShape3D.new()
		var ss := SphereShape3D.new()
		ss.radius = r
		cs.shape = ss
		cs.position = pos
		sb.add_child(cs)
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = r
		sm.height = r * 2.0
		sm.radial_segments = 8
		sm.rings = 4
		mi.mesh = sm
		mi.position = pos
		mi.material_override = mat
		sb.add_child(mi)
