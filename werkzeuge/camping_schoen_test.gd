extends SceneTree
## Test Grafik «Campingplatz» (Besitzer 22.12.2026), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/camping_schoen_test.gd" -- --no-update --no-inhalte
## Baut die Szene «Camping-Platz» mit altem (MW_CAMPING=alt) und neuem Aussehen und prüft:
##   1. Lage und Grösse gleich: Hindernisse, Orte, Test-Dinge, Tür und alle Wärme-Zwillinge (Ebene 2) sind identisch
##   2. das Velo steht mindestens 0,6 m neben dem Zelt (bis 3.121.0 steckte es 37 cm darin)
##   3. neue Netze da, alte sichtbare Teile aus, Fenster-Material des Türsensors sichtbar, Tür dreht das neue Türblatt
##   4. ab «mittel»: Boden mit Zusatz, Gras höchstens 25 cm hoch; «einfach»: kein Büschel, Boden-Shader wie bisher
##   5. die Kühlbox trägt der Dieb mitsamt neuem Netz weg (gameplus._parts_of)
##   6. Szenenwechsel: Hügel und Boden wieder wie vorher, danach zurück
##   7. die Dreiecke der neuen Netze zeigen nach aussen
## Ende: «Camping-Test OK» oder «SCRIPT ERROR: Camping-Test: …» (Exit-Code 0 / 1).

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _lage() -> Dictionary:
	var ob := []
	for o in main.obstacles:
		var d: Dictionary = o.duplicate()
		d.erase("id")
		ob.append(str(d))
	var tp := {}
	for k in main.test_props:
		tp[k] = str((main.test_props[k] as Node3D).global_transform)
	var warm := []
	for n in main.scenes.root.find_children("*", "MeshInstance3D", true, false):
		if (n as MeshInstance3D).layers == 2:
			warm.append(str(n.global_transform) + str((n as MeshInstance3D).get_aabb()))
	return {"Hindernisse": ob, "Orte": str(main.obj), "Test-Dinge": tp, "Tür": str(main.door_node.global_transform), "Wärme-Zwillinge": warm}


func _bauen(id: String, alt: bool) -> void:
	OS.set_environment("MW_CAMPING", "alt" if alt else "")
	main.set_scene(id)
	await wait(1.5)


func _netz(name_: String) -> MeshInstance3D:
	return main.scenes.root.find_child(name_, true, false)


func _run() -> void:
	await wait(3.0)
	main.auto_perf = false
	main.season = "7"
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("medium")
	load("res://scripts/quality.gd").set_lite(false)
	await _bauen("camping", true)
	var alt := _lage()
	await _bauen("camping", true)
	var alt2 := _lage()                                           # was schon ohne Umbau bei jedem Bau zufällig anders liegt
	ok("MW_CAMPING=alt: kein neues Netz", _netz("wohnwagen_schoen") == null and _netz("camping_umgebung") == null)
	await _bauen("camping", false)
	var neu := _lage()
	var warm := func(a: Dictionary, b: Dictionary) -> Array:
		return (a["Wärme-Zwillinge"] as Array).filter(func(x): return not x in b["Wärme-Zwillinge"])
	var zufall: int = warm.call(alt, alt2).size()
	var anders: Array = warm.call(alt, neu)
	print("  Wärme-Zwillinge: ", alt["Wärme-Zwillinge"].size(), " alt, ", neu["Wärme-Zwillinge"].size(), " neu, zufällig anders ", zufall, ", jetzt anders ", anders.size(), " ", anders.slice(0, 3))
	ok("Wärme-Zwillinge: gleich viele, höchstens die zufälligen anders", alt["Wärme-Zwillinge"].size() == neu["Wärme-Zwillinge"].size() and anders.size() <= zufall)
	alt.erase("Wärme-Zwillinge")
	for k in alt:
		ok("gleich wie vorher: " + k, str(alt[k]) == str(neu[k]) and not str(alt[k]).is_empty())
	# 2. Velo neben dem Zelt
	var zelt: Node3D = main.test_props["Zelt"]
	var velo: Node3D = main.test_props["Velo"]
	var abst := 1e9
	for i in range(-20, 21):
		for x in [-0.28, 0.0, 0.28]:
			var p: Vector3 = zelt.global_transform.affine_inverse() * (velo.global_transform * Vector3(x, 0, 0.89 * i / 20.0))
			var ox := absf(p.x) - 1.45
			var oz := absf(p.z) - 1.2
			abst = minf(abst, Vector2(maxf(ox, 0.0), maxf(oz, 0.0)).length() if maxf(ox, oz) > 0.0 else maxf(ox, oz))
	ok("Velo %.2f m neben dem Zelt" % abst, abst >= 0.6)
	# 3. neue Netze
	for nm in ["wohnwagen_schoen", "tuer_schoen", "zelt_dach", "zelt_giebel", "zelt_kleinzeug", "velo_schoen", "tisch_schoen", "kuehlbox_schoen", "grill_schoen",
			"fahne_mast", "waesche_leine", "berge"]:
		var mi := _netz(nm)
		ok("Netz " + nm, mi != null and mi.is_visible_in_tree() and mi.layers == 1 and mi.mesh.get_faces().size() > 0)
	var fenster := 0
	for n in main.scenes.root.find_children("*", "MeshInstance3D", true, false):
		if (n as MeshInstance3D).material_override == main.window_mat and n.visible:
			fenster += 1
	ok("drei Fenster mit dem Material des Türsensors", fenster == 3)
	var dn := _netz("tuer_schoen")
	ok("das Türblatt hängt am Türsensor", dn != null and dn.get_parent() == main.door_node)
	for nm in ["wohnwagen_schoen", "velo_schoen", "grill_schoen", "tisch_schoen", "tuer_schoen"]:
		ok("Vorderseiten aussen: " + nm, _verkehrt(_netz(nm).mesh) == 0)
	# 4. Boden, Gras
	var u = _netz_u()
	await wait(1.0)
	var inf: Dictionary = u.info()
	print("  ", inf)
	if load("res://scripts/bergtal_texturen.gd").relief_on(main):
		ok("Boden mit Zusatz", inf["boden"])
		ok("dichtes Gras", int(inf["bueschel"]) > 2000)
		var hoch := 0.0
		for g in u.get_children():
			if g is MultiMeshInstance3D and g.is_in_group("meadow"):
				for i in range(0, g.multimesh.instance_count, 7):
					hoch = maxf(hoch, g.multimesh.get_instance_transform(i).basis.y.length() * g.multimesh.mesh.get_aabb().end.y)
		ok("Gras höchstens 25 cm (%.2f)" % hoch, hoch > 0.05 and hoch <= 0.25)
	main._set_quality("simple")
	await wait(1.2)
	inf = u.info()
	ok("«einfach»: Boden wie bisher", not inf["boden"] and main.grass_mat.shader.resource_path.ends_with("grass.gdshader"))
	var sichtbar := 0
	for g in u.get_children():
		if g is MultiMeshInstance3D and g.layers != 0:
			sichtbar += 1
	ok("«einfach»: keine Büschel", sichtbar == 0)
	main._set_quality("medium")
	await wait(1.2)
	# 5. Kühlbox
	if main.get("gameplus") != null:
		var teile: Array = main.gameplus._parts_of("Kühlboxen", main.test_props["Kühlboxen"])
		ok("Dieb nimmt das neue Netz der Kühlbox mit", teile.any(func(t): return str(t[0].name).begins_with("kuehlbox_schoen")))
	# 6. Wechsel
	await _bauen("wald", false)
	var hue := 0
	for i in range(2, main.flat_nodes.size()):
		if main.flat_nodes[i].layers == 1:
			hue += 1
	ok("andere Szene: Hügel wieder da (%d)" % hue, hue == 14)
	ok("andere Szene: Boden wieder wie vorher", main.grass_mat.shader.resource_path.ends_with("grass.gdshader"))
	ok("andere Szene: nichts Neues", _netz("camping_umgebung") == null)
	await _bauen("camping", false)
	await _bauen("camping", false)
	await wait(1.0)
	hue = 0
	for i in range(2, main.flat_nodes.size()):
		if main.flat_nodes[i].layers == 1:
			hue += 1
	ok("zweimal gebaut: Hügel-Kugeln aus dem Bild", hue == 0)
	if errs.is_empty():
		print("Camping-Test OK (", n_ok, ")")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Camping-Test: ", "; ".join(errs))
		quit(1)


func _netz_u():
	return main.scenes.root.get_node_or_null("camping_umgebung")


func _verkehrt(mesh: ArrayMesh) -> int:
	var bad := 0
	for s in range(mesh.get_surface_count()):
		var a := mesh.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i in range(0, v.size(), 3):
			var fn := (v[i + 1] - v[i]).cross(v[i + 2] - v[i])
			if fn.length() > 1e-9 and fn.dot(n[i] + n[i + 1] + n[i + 2]) > 1e-9:
				bad += 1
	return bad
