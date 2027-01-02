extends Node3D
## Fahrzeuge (Nr. haeuser-3, Punkt 4): das neue Bild eines fahrenden Wagens, hängt am selben Knoten wie die alten Teile (actor.gd body_root).
## Räder drehen nach dem Weg, den der Wagen wirklich macht, die vorderen lenken. Türen, Brems-, Blink- und Frontlicht steuert weiter
## fahrzeuge.gd: seine Knoten und Materialien tragen jetzt die neuen Formen (anbauten). Fassung nach Abstand, Testlauf = alte Teile.

const Netz = preload("res://scripts/auto_netz.gd")
const Lager = preload("res://scripts/auto_lager.gd")
const TUER := {"f_auto": [0.9, -0.62], "f_kombi": [0.9, -0.62], "f_van": [0.99, -1.0], "f_camper": [1.17, 0.35]}      # Anschlag (x, z), fahrzeuge.gd _register
const LENKT := 0.42                            # rad: weiter schlagen die Räder nicht ein
const RADSTAND := {"f_auto": 2.7, "f_kombi": 2.7, "f_van": 2.7, "f_camper": 4.6, "f_traktor": 2.0}

var main
var form := "f_auto"
var farbe := Color.WHITE
var stufe := -1
var teile := {}                                # Name -> MeshInstance3D
var alte: Array = []                           # die sichtbaren alten Teile
var alt := false                               # gerade steht das alte Bild da (Testlauf)
var _raeder: Array = []                        # [Knoten, Radius, Lage, lenkt, Drehsinn]
var _weg := 0.0
var _lenk := 0.0
var _vor := Transform3D()
var _bekannt := false
var _t := 0.0
var einbau: GDScript


func aufbauen(m, form_: String, farbe_: Color, licht: Material = null) -> void:
	main = m
	form = form_
	farbe = farbe_
	einbau = load("res://scripts/auto_einbau.gd")
	Lager.vorrat()
	for k: String in ["haupt", "licht", "schluss", "blink_l", "blink_r", "fahrer", "tuer_l", "tuer_r"]:
		teile[k] = _teil(k)
	(teile["licht"] as MeshInstance3D).material_override = licht
	for k in [["schluss", Color(0.75, 0.04, 0.03)], ["blink_l", Color(0.85, 0.45, 0.05)], ["blink_r", Color(0.85, 0.45, 0.05)]]:
		var s := StandardMaterial3D.new()                        # bis fahrzeuge.gd seine Lampen bringt
		s.albedo_color = k[1]
		s.roughness = 0.1
		(teile[k[0]] as MeshInstance3D).material_override = s
	for r: Array in Lager.raeder(form):
		var mi := _teil("rad")
		mi.set_meta("teil", r[0])
		mi.transform = r[2]
		_raeder.append([mi, r[1], r[2], r[3], -1.0 if (r[2] as Transform3D).basis.x.x > 0.0 else 1.0])
	_stellen(0)


func _teil(name_: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.layers = 1
	add_child(mi, true)
	return mi


func _stellen(s: int) -> bool:
	"""diese Fassung zeigen; false, solange sie noch entsteht"""
	if s == stufe:
		return true
	var d = Lager.hole(form, s)
	if d == null:
		return false
	var erst := stufe < 0
	stufe = s
	if erst:
		_zeigen()
	for k: String in teile:
		_netz(teile[k], d.get(k))
	for r: Array in _raeder:
		_netz(r[0], d.get(r[0].get_meta("teil")))
	return true


func _netz(mi: MeshInstance3D, n) -> void:
	mi.mesh = n
	if n != null and mi.material_override == null:
		for i in range(mi.mesh.get_surface_count()):
			if mi.mesh.surface_get_material(i) is ShaderMaterial:
				mi.set_surface_override_material(i, Netz.material(farbe))


func anbauten(s: Dictionary) -> void:
	"""fahrzeuge.gd _register ist fertig: Lampen-Materialien übernehmen, Türblätter an seine Drehknoten hängen, die alten Kästchen verbergen"""
	if not (s["tails"] as Array).is_empty():
		(teile["schluss"] as MeshInstance3D).material_override = s["tails"][0]
	for b: Array in s["blinks"]:
		(teile["blink_l" if int(b[1]) < 0 else "blink_r"] as MeshInstance3D).material_override = b[0]
	for d: Dictionary in s["doors"]:
		var n: Node3D = d["n"]
		var k := "tuer_l" if int(d["side"]) < 0 else "tuer_r"
		merken(n)
		var mi: MeshInstance3D = teile[k]
		mi.reparent(n, false)
		mi.transform = Transform3D(Basis(), -n.position)
	merken(get_parent())
	_zeigen()


func merken(n: Node) -> void:
	"""die sichtbaren alten Teile unter n (Ebene 1, ohne Rückstrahler und Kennzeichen von simreal.gd)"""
	for c in n.get_children():
		var mi := c as MeshInstance3D
		if mi != null and mi.layers == 1 and not mi in alte and not mi in teile.values() and not mi.mesh is QuadMesh:
			alte.append(mi)


func _zeigen() -> void:
	"""das neue Bild oder (Testlauf; der Faden rechnet gerade und das neue fehlt noch) die alten Teile"""
	var kisten := alt or stufe < 0
	visible = not kisten
	for k: String in ["tuer_l", "tuer_r"]:
		(teile[k] as MeshInstance3D).visible = not kisten
	for mi: MeshInstance3D in alte:
		if is_instance_valid(mi):
			mi.visible = kisten


func _process(dt: float) -> void:
	_rollen(dt)
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.2
	var a: bool = einbau.soll_alt(main)
	if a != alt:
		alt = a
		_zeigen()
	_stellen(einbau.stufe_fuer(main, global_position, stufe) if stufe >= 0 else 0)
	Lager.takt()


func _rollen(dt: float) -> void:
	var jetzt := global_transform
	if not _bekannt:
		_bekannt = true
		_vor = jetzt
		return
	var d := jetzt.origin - _vor.origin
	var vorn := -jetzt.basis.z.normalized()
	var ds := d.dot(vorn)
	if d.length() > 4.0:                                         # versetzt, nicht gefahren
		ds = 0.0
	var ziel := 0.0
	if absf(ds) > 0.0005 and RADSTAND.has(form):
		var dreh := (-_vor.basis.z).signed_angle_to(vorn, Vector3.UP)
		ziel = clampf(atan(float(RADSTAND[form]) * dreh / ds), -LENKT, LENKT)
		_lenk = lerpf(_lenk, ziel, 1.0 - exp(-dt * 6.0))
	_vor = jetzt
	if absf(ds) < 0.00001:
		return
	_weg += ds
	for r: Array in _raeder:
		var l: Transform3D = r[2]
		var b := l.basis * Basis(Vector3.RIGHT, fposmod(float(r[4]) * _weg / float(r[1]), TAU))
		if r[3]:
			b = Basis(Vector3.UP, _lenk) * b
		(r[0] as MeshInstance3D).transform = Transform3D(b, l.origin)

