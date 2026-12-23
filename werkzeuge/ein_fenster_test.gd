extends SceneTree
## Test «ein Fenster aufs Mal und Y umkehren» (Besitzer 23.12.2026), ohne Bild, echter Simulator:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/ein_fenster_test.gd" -- --no-update --no-tour
## 1. jedes grosse Fenster aus ein_fenster.gd nacheinander geöffnet: nur das neue bleibt offen; Rückfragen (Datei-Dialog, «Frage
##    für Erwachsene», Patrouille) und schwebende Fenster schliessen nichts; die Auswahl im Spiel-Assistenten bleibt; «Neu in
##    dieser Version» kommt nie über ein Spiel oder ein anderes Fenster
## 2. «Y umkehren»: ab Werk aus = Stick hoch, Blick hoch; einmaliger Umzug auf aus, danach gilt die eigene Wahl; in jedem Spiel
##    wird am Bild der Kamera gemessen, wohin der Blick geht (auch in der Ich-Sicht): freie Ansicht, Flugkamera, Mover, «Frei erkunden», Grossvater-Kapitel, Maggie (auch Spieler 2); der Kopf von MoveEye dreht nie
##    verkehrt; eigene «Achsen umkehren» in «Frei erkunden» nie doppelt; Roboter-Labor eigene Achsen; Schalter in allen Pausenmenüs
## Ende: «Ein-Fenster-Test OK» oder «SCRIPT ERROR: Ein-Fenster-Test: …» (Exit 0 / 1).

const Steu = preload("res://scripts/roboter_steuerung.gd")

var main
var errs := []
var ax := [0.0, 0.0, 0.0, 0.0]
var bt := []


func ok(what: String, cond: bool, info = null) -> void:
	print(("  ok   " if cond else "  FEHLER ") + what + ("" if cond or info == null else "  (%s)" % str(info)))
	if not cond:
		errs.append(what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	bt.resize(18)
	bt.fill(0.0)
	_run.call_deferred()


func bilder(n := 3) -> void:
	for i in n:
		await process_frame


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		var ex = main.explore
		ex.rp_ax = ax.duplicate()
		ex.rp_bt = bt.duplicate()
		ex.rp_t = main.now()
		ex.rp_name = "DualSense Wireless Controller"
		await create_timer(0.03, true, false, true).timeout
		t += 0.03


func stick(y: float, s := 0.35, rechts := true) -> void:
	ax = [0.0, 0.0, 0.0, y] if rechts else [0.0, y, 0.0, 0.0]
	await wait(s)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.1)


func blick_hoch() -> float:
	"""wohin schaut die Kamera wirklich (+ = höher)"""
	return -main.view_cam.global_transform.basis.z.y


func _run() -> void:
	await create_timer(1.0, true, false, true).timeout
	main.eco_idle = false
	ok("Y umkehren: ab Werk aus (neuer Simulator)", not main.pad_inv_y)
	await _fenster()
	await _umzug()
	await _richtung()
	await _pausen()
	if errs.is_empty():
		print("Ein-Fenster-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Ein-Fenster-Test: " + str(e))
		quit(1)


func _fenster() -> void:
	var ef = main.ein_fenster
	main.news.close(false)
	await bilder()
	var auf := {
		"mehr": func(): main.spielbereich.open(),
		"assistent": func(): main.gamewiz.open_wiz(),
		"karte": func(): main.karte.open(),
		"vorlagen": func(): main.templates.toggle(0),
		"gegenstaende": func(): main.inventar.open(),
		"planer": func(): main.planner.open(true),
		"pruefstand": func(): main.pruef.open(true),
		"neu": func(): main.news.show_news(),
		"rueckmeldung": func(): main._feedback_open(),
		"bauen": func(): main.werkstatt.open(),
		"controller": func(): main.padmap.open_roles(),
		"tasten": func(): main.tasten.show_help(true)}
	if main.get("kit") != null:
		auf["kapitel"] = func(): main.kit.waehler()
	var ids: Array = auf.keys()
	var vor := ""
	for id in ids + ["assistent", "mehr", "assistent"]:   # (am Schluss der Fall des Besitzers, in beiden Richtungen)
		(auf[id] as Callable).call()
		await bilder()
		ok("«%s» nach «%s»: nur dieses ist offen" % [id, vor], ef.offen() == [id], ef.offen())
		vor = id
	# innerhalb von «Mehr» (derselbe Platz)
	main.spielbereich.open()
	await bilder()
	main.entdecken.open_book()
	await bilder()
	ok("Entdeckungen ersetzt Spielen", main.entdecken.book_open() and not main.spielbereich.is_open() and ef.offen() == ["mehr"])
	# die Auswahl im Assistenten
	main.gamewiz.open_wiz()
	main.gamewiz.W["game_minutes"] = 7
	main.gamewiz.step = 2
	await bilder()
	main.spielbereich.open()
	await bilder()
	ok("Assistent zu, als «Spielen» aufging", not main.gamewiz.shown and not main.gamewiz.visible)
	main.gamewiz.open_wiz()
	await bilder()
	ok("die Auswahl im Assistenten bleibt (Schritt und Wert)", main.gamewiz.step == 2 and int(main.gamewiz.W["game_minutes"]) == 7)
	main.gamewiz.close_wiz()
	main.gamewiz.open_wiz()
	ok("selbst geschlossen: der Assistent beginnt wieder vorn", main.gamewiz.step == 0)
	# Rückfragen
	await bilder()
	var box_vor = main.get("_adult_box")
	main._mod("menues").ask_adult(func(): pass)
	await bilder()
	ok("Rückfrage (Erwachsene) liegt über dem Fenster, es bleibt offen", main.get("_adult_box") != box_vor and ef.offen() == ["assistent"], ef.offen())
	if main.get("_adult_box") != null and is_instance_valid(main._adult_box):
		main._adult_box.queue_free()
		main._adult_box = null
	main.inventar.open()
	await bilder()
	var fd := FileDialog.new()
	main.inventar.add_child(fd)
	fd.popup()
	await bilder()
	ok("Datei-Dialog: das Fenster darunter bleibt offen", ef.offen() == ["gegenstaende"], ef.offen())
	fd.queue_free()
	# schwebende Fenster
	var schweb := func(): return ["compass", "map", "smalltv", "geraet"].map(func(i): return main.fenster.is_on(i))
	main.fenster.set_on("map", true)
	main.fenster.set_on("compass", true)
	await bilder()
	var s0: Array = schweb.call()
	ok("schwebendes Fenster aufgemacht: das grosse bleibt offen", ef.offen() == ["gegenstaende"], ef.offen())
	main.spielbereich.open()
	await bilder()
	ok("grosses Fenster aufgemacht: Karte und Kompass bleiben", schweb.call() == s0 and s0[1], [s0, schweb.call()])
	# TV-Modus zeigt den Assistenten: er bleibt offen
	main.gamewiz.open_wiz()
	await bilder()
	main.tv.set_on(true)
	await bilder()
	ok("TV-Modus: der Assistent bleibt offen", main.gamewiz.shown)
	main.tv.set_on(false)
	main.gamewiz.close_wiz()
	# «Neu in dieser Version» von selbst
	main.news_seen = "3.0.0"
	main.news_popup = true
	main.spielbereich.open()
	await bilder()
	ef.neuigkeiten()
	await bilder()
	ok("Neuigkeiten warten, solange ein Fenster offen ist", not main.news.visible and main.spielbereich.is_open())
	main.mehr.close_window()
	main.explore.set_on(true)
	await create_timer(3.4, true, false, true).timeout
	ok("Neuigkeiten warten beim Erkunden", not main.news.visible)
	main.explore.set_on(false)
	await create_timer(6.6, true, false, true).timeout
	ok("Neuigkeiten kommen danach", main.news.visible)
	# das eigene ✕ des Fenster-Wächters verschwindet mit einem gelöschten Fenster («Mehr» löscht seine Fenster)
	main.mehr.close_window()
	main.mehr.open_window("about")
	var x := Button.new()
	main.mehr.layer.add_child(x)
	main.waechter._track[main.mehr.win] = {"k": 1.0, "x": x, "ok": true}
	main.mehr.close_window()
	await bilder(5)
	ok("Fenster gelöscht: sein ✕ bleibt nicht allein stehen", not is_instance_valid(x))
	# der Rundgang von selbst: nie über ein offenes Fenster
	main.mehr.tour_state = "new"
	main.tour_auto = true
	main.spielbereich.open()
	main.mehr._auto_t = 0.05
	await create_timer(0.6, true, false, true).timeout
	ok("Rundgang von selbst wartet, solange ein Fenster offen ist", not main.mehr.tour.active and main.spielbereich.is_open())
	main.mehr._auto_t = 0.0
	main.mehr.close_window()
	main.news.show_news()
	await bilder()
	# Rundgang
	main.mehr.tour.start(0)
	await bilder()
	ok("Rundgang: das Fenster geht zu", ef.offen().is_empty(), ef.offen())
	main.spielbereich.open()
	await bilder()
	ok("Fenster beim Rundgang: er macht Pause", not main.mehr.tour.active and main.spielbereich.is_open())
	# «Mein Zuhause bauen»
	main.home_editor.visible = true
	await bilder()
	ok("Zuhause bauen: das grosse Fenster geht zu", ef.offen().is_empty())
	main.inventar.open()
	await bilder()
	ok("Gegenstände neben Zuhause bauen", main.home_editor.visible and ef.offen() == ["gegenstaende"])
	main.home_editor.visible = false
	main.inventar.close()
	await bilder()


func _umzug() -> void:
	var laden := func(d: Dictionary) -> bool:
		var f := FileAccess.open(main.SETTINGS_FILE, FileAccess.WRITE)
		f.store_string(JSON.stringify(d))
		f.close()
		main._load_settings()
		return main.pad_inv_y
	ok("Umzug: alte Datei mit «an» -> einmal aus", not laden.call({"pad_inv_y": true}))
	ok("Umzug: war es aus, bleibt es aus", not laden.call({"pad_inv_y": false}))
	main.pad_inv_y = true
	main._save_settings()
	main.pad_inv_y = false
	main._load_settings()
	ok("danach gilt die eigene Wahl (an bleibt an)", main.pad_inv_y)
	main.pad_inv_y = false
	main._save_settings()
	main.pad_inv_y = true
	main._load_settings()
	ok("… und aus bleibt aus", not main.pad_inv_y)


func _richtung() -> void:
	var pm = main.padmap
	var ex = main.explore
	main.set_scene("camping")
	await wait(1.5)
	main.clear_obstacles()
	for inv in [true, false]:
		main.pad_inv_y = inv
		var w := "Y umkehren %s: " % ("an" if inv else "aus")
		var hoch: float = -1.0 if inv else 1.0          # Stick hoch: +1 = der Blick geht hoch
		# freie Ansicht (R1 + rechter Stick)
		ex.set_on(false)
		main.set_view(0)
		main.view_cam.rotation = Vector3(-0.3, 0, 0)
		bt[5] = 1.0
		await stick(-1.0)
		bt[5] = 0.0
		ok(w + "freie Ansicht", signf(main.view_cam.rotation.x + 0.3) == hoch, main.view_cam.rotation.x)
		# Kopf von MoveEye: hoch ist hoch
		ax = [0.0, -1.0, 0.0, 0.0]
		await wait(0.1)
		ok(w + "Kopf von MoveEye bleibt normal", pm.look().y < -0.5, pm.look())
		ok(w + "Blick der Spielfiguren (Schleicher, Zweit-Spieler)", signf(-pm.blick().y) == hoch, pm.blick())
		ax = [0.0, 0.0, 0.0, 0.0]
		await wait(0.1)
		# Frei erkunden
		main._control({"action": "spielbereich", "do": "frei"})
		await wait(0.8)
		var tb = ex.person.tasten
		tb.control({"profil": "Standard"})
		for sicht in ["chase", "eyes"]:
			ex.view = sicht if sicht in ex.VIEWS else ex.VIEWS[1]
			ex.pitch = 0.6
			await wait(0.8)
			var b0 := blick_hoch()
			await stick(-1.0)
			await wait(0.4)
			ok(w + "Frei erkunden, Ansicht «%s»: der Blick geht %s" % [ex.view, "runter" if inv else "hoch"], signf(blick_hoch() - b0) == hoch and absf(blick_hoch() - b0) > 0.02, [b0, blick_hoch()])
		# eigenes «Achsen umkehren»: behält seine Richtung, nie doppelt
		tb.steu.umkehren(JOY_AXIS_RIGHT_Y, true)
		ex.pitch = 0.6
		await stick(-1.0)
		ok(w + "Frei erkunden mit eigenem «Achsen umkehren»: hoch = runter, nie doppelt", ex.pitch > 0.6, ex.pitch)
		tb.steu.umkehren(JOY_AXIS_RIGHT_Y, false)
		tb.control({"profil": "Standard"})
		# L2 + rechter Stick = Kopf
		ex.pitch = 0.6
		bt[6] = 1.0
		await stick(-1.0)
		bt[6] = 0.0
		ok(w + "L2 + rechter Stick lässt die Kamera stehen", absf(ex.pitch - 0.6) < 0.01, ex.pitch)
		ex.set_on(false)
		await wait(0.2)
	main.pad_inv_y = false
	var lab = Steu.standard()
	ok("Roboter-Labor: eigene Achsen, nichts umgekehrt", (lab["umkehren"] as Array).is_empty() and int(lab["pad"]["hoeher"]["d"]) == -1)


func _schalter(wo: Node) -> CheckButton:
	return wo.find_child("y_umkehren", true, false) as CheckButton if wo != null else null


func _pruefe_schalter(name_: String, wo: Node) -> void:
	var cb := _schalter(wo)
	ok("Pausenmenü %s: Schalter «Y umkehren» da und aus" % name_, cb != null and cb.is_visible_in_tree() and not cb.button_pressed)
	if cb == null:
		return
	cb.button_pressed = true
	ok("Pausenmenü %s: derselbe Schalter wie Mover › Controller" % name_, main.pad_inv_y)
	main.pad_inv_y = false


func _pausen() -> void:
	# Spiel am PC
	var lpv: bool = main.localplay.visible
	main.localplay.visible = true
	main.localplay._open_menu()
	await create_timer(0.05).timeout
	_pruefe_schalter("Spiel am PC", main.localplay.menu_box)
	main.localplay._close_menu()
	main.localplay.visible = lpv
	# Grossvater-Kapitel
	main.spielbereich.open()
	await bilder()
	main._control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	for i in 200:
		await wait(0.1)
		if main.kit != null and main.kit.running and main.kit.phase == "spiel":
			break
		if main.kit != null and main.kit.phase == "film":
			main.kit.ueberspringen()
	ok("Kapitel 1 läuft (%s)" % str(main.kit.phase), main.kit.running and main.kit.phase == "spiel")
	ok("Spiel beginnt: das grosse Fenster ist zu", main.ein_fenster.offen().is_empty(), main.ein_fenster.offen())
	for inv in [true, false]:
		main.pad_inv_y = inv
		for sicht in ["folge", "augen"]:
			main.kit.ansicht = sicht
			main.kit.regie.pitch = 0.4
			await wait(1.0)
			var b0 := blick_hoch()
			await stick(-1.0, 0.25)
			await wait(0.6)
			ok("Y umkehren %s: Grossvater-Kapitel, Ansicht «%s»: der Blick geht %s" % ["an" if inv else "aus", sicht, "runter" if inv else "hoch"],
					(blick_hoch() < b0) == inv and absf(blick_hoch() - b0) > 0.02, [b0, blick_hoch()])
	main.kit.ansicht = "folge"
	main.pad_inv_y = false
	main.kit.pause(true)
	await bilder()
	_pruefe_schalter("Grossvater-Kapitel", main.kit.hud._menu)
	main.kit.pause(false)
	main.kit.zum_menue()
	await wait(4.0)
	ok("«Zurück zum Menü»: «Spielen» ist offen und bleibt es", not main.kit.running and main.spielbereich.is_open(), main.ein_fenster.info())
	main.mehr.close_window()
	# Maggie
	main._control({"action": "maggie", "do": "start"})
	await wait(1.0)
	var mg = main.maggie
	ok("Maggie läuft", mg != null and mg.running)
	# (Maggie liest den Stick direkt vom Controller, den gibt es im Test nicht: dieselbe Funktion, gemessen an der Kamera)
	for inv in [false, true]:
		main.pad_inv_y = inv
		mg.cam_pitch = 0.6
		mg._cam_snap()
		await bilder()
		var b0 := blick_hoch()
		mg.blick_neigen(-1.0, 0.25)
		mg._cam_snap()
		await bilder()
		ok("Y umkehren %s: Maggie: der Blick geht %s" % ["an" if inv else "aus", "runter" if inv else "hoch"], (blick_hoch() < b0) == inv and absf(blick_hoch() - b0) > 0.02, [b0, blick_hoch()])
		var z = load("res://scripts/maggie_zwei.gd").new()
		z.main = main
		z.pitch2 = 0.6
		z.blick_neigen(-1.0, 0.25)
		ok("Y umkehren %s: Maggie, Spieler 2 gleich herum" % ("an" if inv else "aus"), signf(z.pitch2 - 0.6) == signf(mg.cam_pitch - 0.6) and z.pitch2 != 0.6, z.pitch2)
		z.free()
	main.pad_inv_y = false
	main.maggie.phase = "region" if "region" in mg.WALK else str(mg.WALK[0])
	mg._pause()
	await bilder()
	_pruefe_schalter("Maggie", mg._card)
	mg.stop()
	await wait(0.5)
	# Hospiz: nur die Pause-Karte (ohne Nacht)
	if main.horror != null:
		main.horror._ensure_ui() if main.horror.has_method("_ensure_ui") else null
		main.horror.running = true
		main.horror._set_pause(true)
		await bilder()
		_pruefe_schalter("Hospiz", main.horror._card)
		main.horror._set_pause(false)
		main.horror.running = false
