extends SceneTree
## Drei Wünsche des Besitzers (02.12.2026):
##   1  Neue Szene laden -> die Ansichtskamera (nicht die MoveEye-Kamera) springt in die Mitte der Szene: hinter MoveEye,
##      sinnvolle Höhe, Blick auf MoveEye / die Mitte (main.ansicht_zur_mitte, auch im Bergtal).
##   2  Simulator-Start -> alle Menüs, Gruppen und Teile eingeklappt (wie «Alle zuklappen»), auch wenn der gespeicherte
##      Stand («Meine Ansicht», fold_mem) Karten offen hat; «Meine Ansicht» bringt den eigenen Stand zurück.
##   (3  Kein Nebel im versteckten Tal: k6_welt_test.gd Teil 6 und kit_k6_test.gd.)
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_drei_wuensche_test.gd" -- --no-update --no-tour
## Ende: «Drei-Wünsche-Test OK» oder «SCRIPT ERROR: Drei-Wünsche-Test: …». Mit Bild (Xvfb, ohne --headless): DREI_BILD=<ordner>.

var main
var errs := []
var n_ok := 0
var bild := ""


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	bild = OS.get_environment("DREI_BILD")
	# the saved state of the last time: cards open in «Meine Ansicht» (the start must close them all the same)
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"mine_mig": true, "last_scene": "camping", "news_popup": false,
			"fold_mem": {"c:Szene": true, "c:Besuch": true, "c:Kameras": true, "c:Tasten": true, "c:Testen": true}}))
	f.close()
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	for i in range(3):
		await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if img != null:
		img.save_png(bild.path_join(name + ".png"))
		print("  Bild ", bild.path_join(name + ".png"))


func _offen() -> Array:
	var out := []
	for b in main.fold_bodies + main.sub_bodies:
		if is_instance_valid(b) and main._fold_is_open(b) and not b.has_meta("immer_offen"):   # Nr. sim-63: «immer_offen» = kein eigenes Menü, sein Inhalt steht in dem darüber
			out.append(main._fold_key(b))
	return out


func _run() -> void:
	var t := 0.0
	while t < 60.0 and (main.fold_bodies.is_empty() or main._fold_init.is_empty()):
		await wait(0.2)
		t += 0.2
	await wait(1.5)
	# ---- 2 the start: everything closed ---------------------------------------------------------------------------------
	ok("Menü gebaut (%d Karten, %d Teile)" % [main.fold_bodies.size(), main.sub_bodies.size()], main.fold_bodies.size() > 3)
	var offen := _offen()
	ok("Start: alle Karten und Teile zu (offen: %s)" % str(offen), offen.is_empty())
	ok("Start: der Stand heisst «close» (%s)" % main._fold_state(), main._fold_state() == "close")
	ok("Start: die Übersicht, keine Seite offen (%s)" % str(main.seiten.pfad()), main.seiten.pfad().is_empty() and not main.seiten.flach)
	ok("der eigene Stand bleibt gespeichert (fold_mem %s)" % str(main.fold_mem), bool(main.fold_mem.get("c:Szene", false)))
	await _foto("start_zu")
	main._fold_all("mine")
	await wait(0.3)
	offen = _offen()
	ok("«Meine Ansicht» bringt den eigenen Stand zurück (offen: %s)" % str(offen), offen.has("c:Szene") and offen.has("c:Tasten"))
	main._fold_all("close")
	ok("danach wieder Seiten, alles zu (%s)" % str(_offen()), _offen().is_empty() and not main.seiten.flach)
	# Nr. sim-63 (Besitzer 29.12.2026): ein Menü ist eine Seite, es ist nie mehr als eines offen; die Knöpfe dafür sind weg
	for b in main.fold_bodies:
		if str(b.get_meta("title", "")) in ["Szene", "Tasten"]:
			main.UI.set_open(b, true)
	offen = _offen()
	ok("nacheinander geöffnet: nur das letzte Menü ist offen (%s)" % str(offen), offen == ["c:Tasten"] and main.seiten.pfad() == ["Tasten"])
	var pm: PopupMenu = main.leiste.view_btn.get_popup()
	for i in pm.item_count:
		ok("«Darstellung» ohne Auf- und Zuklappen (%s)" % pm.get_item_text(i), not pm.get_item_id(i) in [10, 11, 12, 13])
	ok("«Darstellung»: die Wahl der Symbole bleibt", pm.get_item_index(1) >= 0 and pm.get_item_index(2) >= 0)
	main.seiten.heim()
	ok("zurück: alles zu", _offen().is_empty())
	if bild != "":
		main.set_hour(12.0)                                 # (the pictures by day)
	# ---- 1 a new scene: the view in its middle --------------------------------------------------------------------------
	for id in ["wald", "seeufer", "camping", "bergtal"]:
		main.set_view(0)
		main.view_cam.global_transform = Transform3D(Basis(), Vector3(140, 60, -170)).looking_at(Vector3(300, 0, -300), Vector3.UP)
		var ok_set: bool = main.set_scene(id)
		var c: Vector3 = main.rig.global_position
		var e: Vector3 = main.view_cam.global_position
		var fw: Vector3 = -main.view_cam.global_transform.basis.z
		var zu_mw: Vector3 = (c - e).normalized()
		var flach := Vector2(e.x - c.x, e.z - c.z).length()
		var hoch: float = e.y - main.ground_y(e.x, e.z)
		ok("Szene %s: Ansicht in der Mitte bei MoveEye (%.1f m daneben, %.1f m über Boden, Blick zu MoveEye %.2f)" % [id, flach, hoch, fw.dot(zu_mw)],
				ok_set and flach > 6.0 and flach < 16.0 and hoch > 2.0 and hoch < 14.0 and fw.dot(zu_mw) > 0.9)
		ok("Szene %s: freie Ansicht, nicht die MoveEye-Kamera (Ansicht %d)" % [id, main.view_mode], main.view_mode == 0)
		await wait(2.0 if id != "bergtal" else 6.0)
		await _foto("szene_" + id)
	if errs.is_empty():
		print("Drei-Wünsche-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		for e2 in errs:
			push_error("Drei-Wünsche-Test: " + str(e2))
		printerr("SCRIPT ERROR: Drei-Wünsche-Test: %d Fehler" % errs.size())
		quit(1)
