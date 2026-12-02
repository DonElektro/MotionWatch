extends SceneTree
## Test «Mini-Kästchen» (mini.gd, Fehler des Besitzers 29.11.2026, Sim 3.83.0, Windows): verkleinert im Roboter-Labor ragte
## die Labor-Oberfläche neben dem Kästchen heraus, man konnte es nur schliessen; ein anderes Mal blieb ein kleines Fenster mit
## nur dem Labor-Kopf (ohne Kästchen). Prüft im Hauptmodus und im Labor: im Mini-Zustand IMMER nur das Kästchen (alle anderen
## Ebenen versteckt, kein Handy-Modus), Knopf «Vergrössern», Doppelklick = gross, das System stellt das Fenster selbst
## gross / klein -> das Kästchen kommt wieder, Grösse und Ort von vorher kommen zurück (nie ein winziges Fenster),
## danach ist alles wie vorher (Labor wieder sichtbar).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_mini_test.gd" -- --no-update --no-tour
## Ende: «Sim-Mini-Test OK» oder «SCRIPT ERROR: Sim-Mini-Test: …». Mit Bild (Xvfb, ohne --headless): MINI_BILD=<ordner>.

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
	bild = OS.get_environment("MINI_BILD")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _nur_kaestchen(mb) -> bool:
	var i: Dictionary = mb.info()
	return bool(i["mini"]) and bool(i["panel"]) and i["size"] == [330, 84] and int(i["andere_sichtbar"]) == 0


func _warte_kaestchen(mb, mindest: float) -> void:
	"""02.12.2026 (wackelte im CI und lokal, auch auf main): eine Ebene, die sich selbst zeigt (handy.gd), blendet der Wächter erst
	im nächsten Takt (0,5 s) aus - darum auf den Zustand warten (höchstens 5 s) statt einmal nach fester Zeit lesen"""
	await wait(mindest)
	var t := 0.0
	while t < 5.0 and not _nur_kaestchen(mb):
		await wait(0.1)
		t += 0.1


func _foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if img != null:
		img.save_png(bild.path_join(name + ".png"))
		print("  Bild ", bild.path_join(name + ".png"))


func _gross(mb) -> void:
	"""like a big window on the PC: leave the box (headless the window counts as minimized), place it"""
	if mb.mini:
		mb.leave()
	var w := root
	w.mode = Window.MODE_WINDOWED
	w.size = Vector2i(1500, 880)
	w.position = Vector2i(40, 30)
	mb._normal = {"size": Vector2i(1500, 880), "pos": Vector2i(40, 30), "max": false}


func _pruef_mini(was: String, mb) -> void:
	mb.enter()
	await _warte_kaestchen(mb, 1.3)                                       # (headless the phone mode starts after the box: the watcher hides it)
	var i: Dictionary = mb.info()
	ok("%s: Kästchen da, nur das Kästchen (%d andere sichtbar, %d versteckt)" % [was, int(i["andere_sichtbar"]), int(i["versteckt"])],
			bool(i["mini"]) and bool(i["panel"]) and int(i["andere_sichtbar"]) == 0 and int(i["versteckt"]) >= 1)
	ok("%s: Fenster %s = 330 × 84" % [was, i["size"]], i["size"] == [330, 84])
	var h = main.get("handy")
	if DisplayServer.get_name() != "headless":          # (headless the box counts as phone, as before - other tests rely on it)
		ok("%s: kein Handy-Modus im Kästchen" % was, h == null or not bool(h.on))
	var b: Button = mb.panel.find_child("vergroessern", true, false)
	ok("%s: Knopf «Vergrössern» sichtbar" % was, b != null and b.is_visible_in_tree() and b.text == "Vergrössern")
	await _foto("mini_" + was)
	# the system restores the window by itself (Windows): the box comes back, nothing peeks out
	root.size = Vector2i(900, 600)
	mb.panel.visible = false
	await _warte_kaestchen(mb, 1.2)
	i = mb.info()
	ok("%s: vom System gross gestellt -> wieder das Kästchen %s" % [was, i["size"]], bool(i["panel"]) and i["size"] == [330, 84] and int(i["andere_sichtbar"]) == 0)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.news_popup = false
	var mb = main.mini_box
	ok("mini.gd da", mb != null)
	mb.auto = false
	mb.wache = true                                       # (headless off by default: other tests resize the window themselves)
	_gross(mb)
	await wait(0.6)
	var sichtbar0 := []
	for n in mb._andere():
		if n.visible:
			sichtbar0.append(n)
	await _foto("vorher_haupt")
	await _pruef_mini("Hauptmodus", mb)
	# «Vergrössern» = big again, exactly as before
	(mb.panel.find_child("vergroessern", true, false) as Button).pressed.emit()
	await wait(0.3)
	var i: Dictionary = mb.info()
	ok("Vergrössern: gross, Grösse und Ort wie vorher %s %s" % [i["size"], i["pos"]], not bool(i["mini"]) and i["size"] == [1500, 880] and i["pos"] == [40, 30])
	var fehlt := []
	for n in sichtbar0:
		if is_instance_valid(n) and not n.visible:
			fehlt.append(str(n.name))
	ok("danach alles wieder sichtbar %s" % [fehlt], fehlt.is_empty())
	# the lab
	main.roboter.open()
	await wait(1.5)
	ok("Roboter-Labor offen", main.roboter.is_open() and main.roboter.layer.visible)
	_gross(mb)
	await wait(0.3)
	await _foto("vorher_labor")
	await _pruef_mini("Labor", mb)
	ok("Labor: Labor-Oberfläche im Kästchen ganz weg", not main.roboter.layer.visible)
	# double click on the box = big again
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.double_click = true
	ev.position = Vector2(60, 40)
	mb._on_input(ev)
	await wait(0.3)
	i = mb.info()
	ok("Doppelklick: gross %s, Labor wieder sichtbar" % [i["size"]], not bool(i["mini"]) and i["size"] == [1500, 880] and main.roboter.layer.visible)
	await _foto("nachher_labor")
	# minimized the window may report a tiny size: never back to that
	mb._normal = {}
	root.size = Vector2i(160, 28)
	mb.enter()
	await wait(0.3)
	mb.leave()
	await wait(0.3)
	i = mb.info()
	ok("aus einem winzigen Fenster: gross mit 1440 × 860 %s" % [i["size"]], not bool(i["mini"]) and int(i["size"][0]) >= 400 and int(i["size"][1]) >= 300)
	main.roboter.close()
	if errs.is_empty():
		print("Sim-Mini-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		push_error("Sim-Mini-Test: " + "; ".join(PackedStringArray(errs)))
		print("SCRIPT ERROR: Sim-Mini-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
