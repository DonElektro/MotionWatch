extends RefCounted
## Expedition: Dinge zum Anschauen, ohne eigene Regeln: die Auftragstafel an der Wand der Halle, der Abladeplatz am Ziel und die
## verdienten Teile am Roboter (Gepäckträger). Alles aus einfachen Körpern, kein eigenes Bild.

const T = preload("res://scripts/i18n.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const Bt = preload("res://scripts/bergtal.gd")
const ORANGE := Color("#ef9f27")


static func mat(c: Color, rau := 0.85, metall := 0.0, glut := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rau
	m.metallic = metall
	if glut > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = glut
	return m


static func quader(par: Node3D, g: Vector3, p: Vector3, m: Material, dreh := Vector3.ZERO) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = g
	return netz(par, b, p, m, dreh)


static func netz(par: Node3D, me: Mesh, p: Vector3, m: Material, dreh := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = me
	mi.position = p
	mi.rotation = dreh
	mi.material_override = m
	par.add_child(mi)
	return mi


static func text(par: Node3D, s: String, p: Vector3, hoch: float, c: Color, dreh := Vector3.ZERO) -> Label3D:
	var l := Label3D.new()
	l.text = s
	l.font_size = 64
	l.pixel_size = hoch / 64.0
	l.modulate = c
	l.outline_size = 0
	l.position = p
	l.rotation = dreh
	par.add_child(l)
	return l


static func wandtafel(fertig: Array) -> Node3D:
	"""2.4 × 1.7 m, Vorderseite +Z: links die Karte mit den Punkten, rechts die Liste"""
	var n := Node3D.new()
	n.name = "auftragstafel"
	quader(n, Vector3(2.5, 1.8, 0.05), Vector3(0, 0, 0), mat(Color("3a2c1f"), 0.8))
	quader(n, Vector3(2.38, 1.68, 0.02), Vector3(0, 0, 0.03), mat(Color("1b222a"), 0.9))
	text(n, T.t("Aufträge"), Vector3(0, 0.70, 0.045), 0.13, ORANGE)
	var q := QuadMesh.new()
	q.size = Vector2(1.25, 1.25)
	var km := mat(Color(0.8, 0.8, 0.78), 1.0)
	km.albedo_texture = Bt.map_texture()
	netz(n, q, Vector3(-0.5, -0.12, 0.045), km)
	var ort := func(v: Vector2) -> Vector3: return Vector3(-0.5 + v.x / 2048.0 * 1.25, -0.12 - v.y / 2048.0 * 1.25, 0.052)
	text(n, "▲", ort.call(Vector2(-716, -970)), 0.07, Color.WHITE)
	for a in A.LISTE:
		var c: Color = A.ART[a["art"]]
		var auf := A.offen(str(a["id"]), fertig)
		var s := CylinderMesh.new()
		s.top_radius = 0.048
		s.bottom_radius = 0.048
		s.height = 0.012
		netz(n, s, ort.call(a["ziel"]), mat(c if auf else c.darkened(0.5), 0.6, 0.0, 0.5 if auf else 0.0), Vector3(PI / 2, 0, 0))
		text(n, str(a["nr"]), ort.call(a["ziel"]) + Vector3(0, 0, 0.009), 0.065, Color("12161b"))
		var l := text(n, ("✓ " if a["id"] in fertig else "") + "%d · %s" % [a["nr"], T.t(str(a["name"]))], Vector3(0.2, 0.42 - 0.2 * (int(a["nr"]) - 1), 0.045), 0.062, c if auf else Color("6d747c"))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	return n


static func abladeplatz(name: String) -> Node3D:
	"""am Ziel: ein flacher Holzrost mit Pfosten, Fähnchen und Schild; Vorderseite +Z"""
	var n := Node3D.new()
	n.name = "abladeplatz"
	var holz := mat(Color("8a6a45"), 0.95)
	for i in range(7):
		quader(n, Vector3(1.8, 0.04, 0.2), Vector3(0, 0.14, -0.75 + i * 0.25), holz)
	for x in [-0.75, 0.0, 0.75]:
		quader(n, Vector3(0.1, 0.12, 1.75), Vector3(x, 0.06, 0), mat(Color("6b5033"), 0.95))
	for s in [-1.0, 1.0]:
		quader(n, Vector3(0.09, 2.3, 0.09), Vector3(s * 1.15, 1.0, -0.9), holz)
		var pr := PrismMesh.new()
		pr.size = Vector3(0.34, 0.5, 0.02)
		netz(n, pr, Vector3(s * 1.15 + 0.27, 1.95, -0.9), mat(ORANGE, 0.8, 0.0, 0.35), Vector3(0, 0, -PI / 2))
	quader(n, Vector3(2.0, 0.42, 0.05), Vector3(0, 1.35, -0.86), holz)
	text(n, name, Vector3(0, 1.35, -0.825), 0.17, Color("fff4dc"))
	return n


static func traeger() -> Node3D:
	"""Gepäckträger, passend unter die Kiste (Massstab 1: 0.50 × 0.44 m), Oberkante bei 0"""
	var n := Node3D.new()
	n.name = "teil_traeger"
	var rohr := mat(ORANGE, 0.45, 0.3)
	for s in [-1.0, 1.0]:
		quader(n, Vector3(0.52, 0.02, 0.022), Vector3(0, -0.012, s * 0.215), rohr)
		quader(n, Vector3(0.022, 0.02, 0.44), Vector3(s * 0.25, -0.012, 0), rohr)
		quader(n, Vector3(0.022, 0.09, 0.022), Vector3(0.25, 0.035, s * 0.215), rohr)
		quader(n, Vector3(0.022, 0.09, 0.022), Vector3(-0.25, 0.035, s * 0.215), rohr)
	quader(n, Vector3(0.022, 0.018, 0.44), Vector3(0.25, 0.078, 0), rohr)
	for i in range(3):
		quader(n, Vector3(0.5, 0.012, 0.02), Vector3(0, -0.01, -0.1 + i * 0.1), mat(Color("2b2f35"), 0.6))
	return n


static func am_roboter(teile: Array, robi: bool) -> Node3D:
	"""die verdienten Teile, Nullpunkt = Mitte der Ladefläche, Massstab wie die Kiste (0.44 × 0.40 m), X nach vorne"""
	var n := Node3D.new()
	n.name = "teile"
	if "traeger" in teile:
		n.add_child(traeger())
	var hoch := 0.0 if not robi else 0.1
	if "lampe" in teile:
		var k := CylinderMesh.new()
		k.top_radius = 0.045
		k.bottom_radius = 0.032
		k.height = 0.07
		for s in [-1.0, 1.0]:
			quader(n, Vector3(0.02, 0.1, 0.02), Vector3(0.27, 0.05 + hoch, s * 0.17), mat(Color("2b2f35"), 0.5, 0.4))
			netz(n, k, Vector3(0.3, 0.12 + hoch, s * 0.17), mat(Color("2b2f35"), 0.4, 0.5), Vector3(0, 0, -PI / 2))
			netz(n, k, Vector3(0.31, 0.12 + hoch, s * 0.17), mat(Color("fff3cf"), 0.3, 0.0, 2.2), Vector3(0, 0, -PI / 2)).scale = Vector3(0.85, 0.85, 0.85)
		var l := SpotLight3D.new()
		l.position = Vector3(0.36, 0.14 + hoch, 0)
		l.rotation = Vector3(-0.12, -PI / 2, 0)
		l.spot_range = 22.0
		l.spot_angle = 32.0
		l.light_energy = 2.5
		l.light_color = Color("fff0cc")
		n.add_child(l)
	if "fahne" in teile:
		quader(n, Vector3(0.012, 0.62, 0.012), Vector3(-0.24, 0.3 + hoch, 0.2), mat(Color("d8dde2"), 0.4, 0.5))
		var p := PrismMesh.new()
		p.size = Vector3(0.15, 0.24, 0.008)
		netz(n, p, Vector3(-0.36, 0.53 + hoch, 0.2), mat(Color("a98bff"), 0.8, 0.0, 0.25), Vector3(0, 0, PI / 2))
	return n


static func faerben(rb: Node, farbe) -> void:
	"""den Rumpf umfärben, Gummi und dunkle Teile bleiben; null = ab Werk. Die Stoffe des Modells selbst bleiben unverändert"""
	for mi: MeshInstance3D in rb.find_children("*", "MeshInstance3D", true, false):
		if not mi.layers & 1 or mi.mesh == null:
			continue
		if mi.material_override != null:                 # ein Stoff fürs ganze Teil: eine Deckschicht darüber
			var hell: bool = not mi.material_override is BaseMaterial3D or (mi.material_override as BaseMaterial3D).albedo_color.get_luminance() > 0.09
			mi.material_overlay = _deck(farbe) if farbe != null and hell else null
			continue
		for i in range(mi.mesh.get_surface_count()):
			var m = mi.mesh.surface_get_material(i)
			if farbe == null or not m is BaseMaterial3D or (m as BaseMaterial3D).albedo_color.get_luminance() < 0.09:
				mi.set_surface_override_material(i, null)
				continue
			var n: BaseMaterial3D = m.duplicate()
			var hell2 := clampf(n.albedo_color.get_luminance() * 2.2, 0.55, 1.25)    # hell und dunkel am Rumpf bleiben zu sehen
			n.albedo_color = Color(farbe.r * hell2, farbe.g * hell2, farbe.b * hell2, n.albedo_color.a)
			mi.set_surface_override_material(i, n)


static func _deck(farbe: Color) -> StandardMaterial3D:
	var m := mat(farbe, 0.55)
	m.albedo_color.a = 0.72
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m
