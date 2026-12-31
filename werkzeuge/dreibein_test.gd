extends SceneTree
## Dreibein (Nr. sim-72): nur der Kopf dreht, Höhe 0,4 … 4 m (zuerst Beine, dann Säule), Füsse am Boden, Mover = eine Stange,
## die eigene Kopfkamera sieht es nicht, Gerät 2 hat ein eigenes.
##   godot --headless --path simulator3d --script ../werkzeuge/dreibein_test.gd   (Exit-Code 0 = gut)
var main
var fails := 0


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func ok(n: String, b: bool) -> void:
	print(("  ok   " if b else "  FEHLER ") + n)
	if not b:
		fails += 1


func _teile(d: Node3D) -> Array:
	var r := []
	for c in d.get_children():
		if c is MeshInstance3D and c.visible:
			r.append(c.global_transform)
	return r


func _pruefe(d: Node3D, oben: float, wo: String) -> void:
	ok(wo + ": Säule endet unter dem Gehäuse", absf(d.hoch - oben) < 0.002)
	var hoechst := -9.0
	for t in _teile(d):
		hoechst = maxf(hoechst, t.origin.y + t.basis.y.length() * absf(t.basis.y.normalized().y) / 2.0)
	ok(wo + ": nichts ragt ins Gehäuse", hoechst <= d.get_parent().global_position.y + oben + 0.002)
	var gut: bool = d.fuesse.size() == 3
	for f in d.fuesse:
		var g: Vector3 = d.get_parent().global_transform * f
		var b: float = main.ground_y(g.x, g.z)
		gut = gut and g.y > b - 0.002 and g.y < b + 0.045
	ok(wo + ": drei Füsse stehen auf dem Boden (oder der Ladeplatte)", gut)


func _run() -> void:
	await create_timer(2.5).timeout
	main.eco_idle = false
	main.auto_visitors = false
	main.set_scene("camping")
	await create_timer(0.5).timeout
	main.set_mover(false)
	await process_frame
	await process_frame
	var d: Node3D = main.dreibein
	ok("ohne Mover: Dreibein zu sehen, Stange nicht", d != null and d.is_visible_in_tree() and not main.mast_pole.visible)
	var alt := 0.0
	var steigt := true
	for h in [0.4, 0.8, 1.2, 1.6, 2.4, 4.0]:
		main.set_mast(h)
		await process_frame
		await process_frame
		_pruefe(d, main.mast_h - main.gehaeuse.drop(), "%.1f m" % h)
		steigt = steigt and d.nabe >= alt
		alt = d.nabe
		ok("%.1f m: Säule erst lang, wenn die Beine ganz ausgezogen sind" % h, d.hoch - d.nabe < 0.101 or absf(d.nabe - 1.45) < 0.001)
	ok("Beine werden mit der Höhe länger, höchstens 1,45 m", steigt and d.nabe <= 1.4501)
	var tief: Dictionary = d.masse(0.3)
	var mittel: Dictionary = d.masse(1.0)
	ok("tief unten spreizen sich die Beine", float(tief["radius"]) > float(mittel["radius"]) and float(tief["radius"]) > 0.5)
	# nur der Kopf dreht
	main.set_mast(1.6)
	await process_frame
	await process_frame
	var vor := _teile(d)
	main.head.rotation.y += 1.1
	await process_frame
	var nach := _teile(d)
	var still := vor.size() == nach.size() and vor.size() > 15
	for i in range(mini(vor.size(), nach.size())):
		still = still and (vor[i] as Transform3D).is_equal_approx(nach[i])
	ok("Kopf dreht, Rohre und Beine stehen still", still)
	# Kameras
	var ebene := true
	for c in d.get_children():
		if c is VisualInstance3D:
			ebene = ebene and c.layers == 256
	ok("eigene Kopfkamera sieht das Dreibein nicht, die Ansicht schon", ebene and (main.cams[0].cull_mask & 256) == 0 and (main.view_cam.cull_mask & 256) != 0)
	# Mover
	main.set_mover(true)
	await process_frame
	await process_frame
	ok("auf dem Mover: eine runde Stange statt Dreibein", main.mast_pole.is_visible_in_tree() and not d.is_visible_in_tree() and main.mast_pole.mesh is CylinderMesh)
	var p0: Transform3D = main.mast_pole.global_transform
	main.head.rotation.y += 0.8
	await process_frame
	ok("Mover: Stange dreht nicht mit dem Kopf", absf(main.mast_pole.basis.x.x - 1.0) < 0.001 and main.mast_pole.get_parent() == main.rig and p0.basis.y.length() > 0.2)
	main.set_mover(false)
	await process_frame
	ok("Mover aus: Dreibein wieder da", d.is_visible_in_tree() and not main.mast_pole.visible)
	# Gerät 2
	var g2 = main.dev2
	if g2 != null and g2.has_method("set_on"):
		g2.set_on(true)
		await create_timer(0.5).timeout
		var d2: Node3D = g2.dreibein
		ok("Gerät 2: eigenes Dreibein, nicht am Kopf", d2 != null and d2.is_visible_in_tree() and d2.get_parent() == g2.rig)
		if d2 != null:
			_pruefe(d2, main.HEAD_H - g2._drop, "Gerät 2")
	else:
		ok("Gerät 2 gefunden", false)
	print("Dreibein: %d Fehler" % fails)
	quit(1 if fails > 0 else 0)
