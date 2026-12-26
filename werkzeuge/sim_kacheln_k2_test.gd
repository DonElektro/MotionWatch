extends "sim_stil_test.gd"
## Nr. sim-35: Stil «Kacheln» in Vorlagen, Gegenstände, Karte (Ort wählen), Aufstellen, Prüfstand, Spiel-Assistent, Entdeckungsbuch, Spielstände.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k2_test.gd" -- --no-update --no-tour
##   Bilder: xvfb-run … --rendering-driver opengl3 … -- --no-update --no-tour --bilder <ordner> [--nur buch,slot]
##   Abbild von Klassisch und Liste schreiben (zum Vergleich mit einem älteren Stand): … --abbild <datei.json>
## CI: --fixed-fps 30

const MENUES := ["vorlagen0", "vorlagen1", "vorlagen2", "vorlagen3", "sachen0", "sachen1", "sachen2", "sachen3", "sachen4", "sachen5",
		"karte1", "karte2", "karte3", "planer", "pruef", "wiz0", "wiz0own", "wiz1", "wiz2", "wiz3", "buch", "slot", "figur", "level"]


func pause(s: float) -> void:
	"""seconds of the game, at least some frames (a slow computer)"""
	var t := 0.0
	var n := 0
	while t < s or n < 6:
		await process_frame
		t += root.get_process_delta_time()
		n += 1


func zu() -> void:
	main.templates.visible = false
	main.inventar.close()
	main.karte.visible = false
	main.planner.open(false)
	main.pruef.open(false)
	main.gamewiz.close_wiz()
	main.mehr.close_window()


func oeffne(id: String) -> Control:
	"""open one menu; returns its window"""
	var n := int(id.right(1)) if id.right(1).is_valid_int() else -1
	if id.begins_with("vorlagen"):
		main.templates.toggle(n)
		await pause(0.5)
		return main.templates
	if id.begins_with("sachen"):
		main.inventar.open(n)
		await pause(0.5)
		return main.inventar
	if id.begins_with("karte"):
		main.karte.open(46.8, 8.23)
		main.karte._show_step(n)
		await pause(0.5)
		return main.karte
	if id == "planer":
		main.planner.open(true)
		await pause(0.8)
		return main.planner
	if id == "pruef":
		main.pruef.open(true)
		await pause(0.5)
		return main.pruef
	if id.begins_with("wiz"):
		var w = main.gamewiz
		w.merken = false
		w.open_wiz()
		if id == "wiz0own":
			w.op({"op": "own", "value": true})
		else:
			for i in n:
				w.step = i + 1
			w.extras_open = n == 3
			w._changed()
		await pause(1.2)
		return w
	if id == "buch":
		main.entdecken.open_book()
	elif id == "slot":
		main.spielbereich.regal.open_slots()
	else:
		main.spielbereich.regal.open_start("maggie" if id == "figur" else "grossvater", "neu")
		var g = main.spielbereich.regal
		while g._step() != id and int(g._fl["i"]) < g._fl["steps"].size() - 1:
			g._fl["i"] = int(g._fl["i"]) + 1
		g._paint_start()
	await pause(0.6)
	return main.mehr.win


func bereit() -> void:
	for _i in 600:
		if main.get("kids") != null and main.get("spielbereich") != null and main.get("inventar") != null:
			break
		await pause(0.1)
	if main.get("mini_box") != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.eco_idle = false
	main.weather = "clear"
	main.set_hour(11.0)
	RenderingServer.render_loop_enabled = false
	await pause(2.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	var L: Array = main.entdecken.list()
	for i in range(0, L.size(), 2):
		main.entdecken.mark_found(str(L[i].id))
	await pause(0.5)
	main.entdecken._found_box.visible = false
	main.entdecken._found_t = 0.0


func groesse(g: Vector2i) -> void:
	root.size = g
	await pause(0.3)
	main.handy.set_mode("tablet" if g.x >= 1000 else "phone")
	main.show_panel(g.x >= 1000)
	await pause(0.6)


func bild(pfad: String) -> void:
	if root.disable_3d:                                              # (nor the pictures of the cameras)
		for v in main.find_children("*", "SubViewport", true, false):
			v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(pfad)
	RenderingServer.render_loop_enabled = false
	print("Bild: ", pfad)


func _bilder(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	root.disable_3d = "--schnell" in OS.get_cmdline_user_args()      # (only the menus: much faster without a graphics card)
	var nur := _arg("--nur", ",".join(MENUES)).split(",")
	var fall := _arg("--fall", "liste_handy,kacheln_handy,hell_handy,kacheln_pc,hell_pc,kacheln_quer").split(",")
	for f in fall:
		var teil := f.split("_")
		main.mehr.set_theme("light" if teil[0] == "hell" else "dark")
		main.set_stil({"liste": "apple", "klassisch": "classic"}.get(teil[0], "kacheln"))
		await groesse({"handy": Vector2i(390, 844), "pc": Vector2i(1280, 800), "quer": Vector2i(844, 390)}[teil[1]])
		for id in nur:
			await oeffne(id)
			await pause(0.2)
			await bild(dir.path_join("%s_%s.png" % [id, f]))
			var runter := int(_arg("--runter", "0"))
			if runter > 0:
				for sc in oben(id).find_children("*", "ScrollContainer", true, false):
					if sc.is_visible_in_tree():
						sc.scroll_vertical = runter
				await pause(0.3)
				await bild(dir.path_join("%s_%s_unten.png" % [id, f]))
			zu()
			await pause(0.2)


func oben(id: String) -> Control:
	return main.templates if id.begins_with("vorl") else main.inventar if id.begins_with("sach") else main.karte if id.begins_with("karte") \
			else main.planner if id == "planer" else main.pruef if id == "pruef" else main.gamewiz if id.begins_with("wiz") else main.mehr.win


func _abbilder() -> Dictionary:
	"""Klassisch and Liste of every menu, PC and phone, as data"""
	var d := {}
	for st in ["classic", "apple"]:
		main.set_stil(st)
		for g in [Vector2i(1280, 800), Vector2i(390, 844)]:
			await groesse(g)
			for id in MENUES:
				var w: Control = await oeffne(id)
				d["%s %d %s" % [st, g.x, id]] = [abbild(w), punkte(w)]
				zu()
				await pause(0.1)
	return d


func _run() -> void:
	await bereit()
	if _arg("--bilder", "") != "":
		await _bilder(_arg("--bilder", ""))
		quit(0)
		return
	if _arg("--abbild", "") != "":
		var f := FileAccess.open(_arg("--abbild", ""), FileAccess.WRITE)
		f.store_string(JSON.stringify(await _abbilder(), " "))
		quit(0)
		return
	quit(0)
