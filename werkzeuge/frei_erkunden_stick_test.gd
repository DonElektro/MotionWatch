extends SceneTree
## Test «Stick zum Gehen am Handy» beim Frei erkunden (Besitzer 25.12.2026): geh_stick.gd, handy.gd.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/frei_erkunden_stick_test.gd" -- --no-update --no-tour
## Echter Weg: ein simulierter Finger (InputEventScreenTouch / -Drag, dazu die Maus, die Godot daraus macht) zieht dort, wo ein
## Stick zum Gehen sichtbar ist - die Figur geht mehr als 0,5 m. Camping und Bergtal, 390 × 844 und 844 × 390; das Kreuz für den
## Kopf von MoveEye ist solange weg und nachher wieder da; zwei Finger; Knöpfe, Fund-Meldung, Hinweis, Camp überdecken nichts.
## 820 × 1180 und 1280 × 720: wie bisher (der grüne Stick, kein zweiter). Mit --bilder <prefix> (unter Xvfb): Bilder dazu.
## Ende: «Geh-Stick-Test OK» oder «SCRIPT ERROR: Geh-Stick-Test: …».

var main
var errs := []
var n_ok := 0
var bilder := ""


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.find("--bilder") >= 0:
		bilder = a[a.find("--bilder") + 1]
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	"""s seconds of the game (the sum of the frame times)"""
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func _finger(i: int, pos: Vector2, an: bool, maus := true) -> void:
	"""a finger down / up at pos (window coordinates), like the screen of a phone; the first finger is a mouse too"""
	var t := InputEventScreenTouch.new()
	t.index = i
	t.position = pos
	t.pressed = an
	if maus:
		var m := InputEventMouseButton.new()
		m.device = InputEvent.DEVICE_ID_EMULATION
		m.button_index = MOUSE_BUTTON_LEFT
		m.button_mask = MOUSE_BUTTON_MASK_LEFT if an else 0
		m.position = pos
		m.global_position = pos
		m.pressed = an
		Input.parse_input_event(m)
	Input.parse_input_event(t)


func _zieh(i: int, von: Vector2, nach: Vector2, maus := true) -> void:
	var d := InputEventScreenDrag.new()
	d.index = i
	d.position = nach
	d.relative = nach - von
	if maus:
		var m := InputEventMouseMotion.new()
		m.device = InputEvent.DEVICE_ID_EMULATION
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		m.position = nach
		m.global_position = nach
		m.relative = nach - von
		Input.parse_input_event(m)
	Input.parse_input_event(d)


func _stick() -> Control:
	"""the visible stick to walk with, whichever it is (null = none: nobody can walk with a finger)"""
	var g = main.handy.get("geh")
	if g is Control and g.is_visible_in_tree():
		return g
	return main.rover_pad if main.rover_pad.is_visible_in_tree() else null


func _mitte(s: Control) -> Vector2:
	return s.get_global_rect().position + (main.rover_pad.center() if s == main.rover_pad else s.size * 0.5)


func _gehen(p, was: String) -> void:
	var s := _stick()
	ok("%s: ein Stick zum Gehen ist sichtbar" % was, s != null)
	var c: Vector2 = _mitte(s) if s != null else main.handy.dpad.get_global_rect().get_center()
	var a: Vector3 = p.figur.pos()
	var or0: float = main.explore.orbit
	_finger(0, c, true)
	await process_frame
	_zieh(0, c, c + Vector2(0, -50))
	await wait(1.2)
	var b: Vector3 = p.figur.pos()
	ok("%s: Finger auf dem Stick nach oben, die Figur geht %.2f m" % [was, Vector2(b.x - a.x, b.z - a.z).length()], Vector2(b.x - a.x, b.z - a.z).length() > 0.5)
	ok("%s: die Kamera dreht dabei nicht" % was, absf(wrapf(main.explore.orbit - or0, -PI, PI)) < 0.3)
	_finger(0, c + Vector2(0, -50), false)
	await wait(0.8)
	var d: Vector3 = p.figur.pos()
	await wait(0.6)
	ok("%s: losgelassen, sie steht" % was, p.figur.pos().distance_to(d) < 0.1 and not main.rover_pad.dragging and p.cmd == Vector2.ZERO)


func _bild(nm: String) -> void:
	if bilder != "" and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(bilder + nm + ".png")


func _frei_legen(p, was: String) -> void:
	"""nothing lies on the stick: edge buttons, «☰ Menü», «Camp», the message of a find, the hint, the backpack menu"""
	var r: Rect2 = _stick().get_global_rect()
	var vs: Vector2 = root.get_visible_rect().size
	ok("%s: der Stick liegt ganz im Bild, nicht auf der Leiste" % was, Rect2(Vector2.ZERO, vs).encloses(r) and not r.intersects(main.handy.bar.get_global_rect()))
	var ed = main.entdecken
	ed.register("test.fund", {"title": "Der Tuffwasserfall", "position": Vector3(0, 1, -300), "radius": 1.0})
	ed.mark_found("test.fund")
	p.hinweise.art = "seil_fehlt"                                  # (the longest hint)
	p.hinweise._t = 30.0
	await wait(0.5)
	var L := [["Fund-Meldung", ed._found_box], ["Hinweis", p.hinweise.knopf], ["☰ Menü", p.ruhe.knopf]]
	for id in p.touch.knoepfe:
		L.append(["Knopf " + str(id), p.touch.knoepfe[id]])
	for b in p.camp.find_children("*", "Button", true, false):
		L.append(["Camp «%s»" % b.text, b])
	for b in p.hund.find_children("*", "Button", true, false):
		L.append(["Hund «%s»" % b.text, b])
	var drauf := []
	var n := 0
	for e in L:
		if (e[1] as Control).is_visible_in_tree():
			n += 1
			if (e[1] as Control).get_global_rect().intersects(r):
				drauf.append(e[0])
	ok("%s: nichts überdeckt den Stick (%d sichtbare Teile) %s" % [was, n, drauf], drauf.is_empty() and n >= 8
			and ed._found_box.is_visible_in_tree() and p.hinweise.knopf.is_visible_in_tree())
	await _bild(was.replace(" ", "_").replace("×", "x").replace(",", ""))
	ed.forget("test.fund")
	ed._found_box.visible = false
	p.hinweise._t = 0.0
	if vs.x < vs.y:
		p.sachen.menu(true)
		await wait(0.4)
		ok("%s: das Menü «Rucksack» liegt über dem Stick" % was, not p.sachen._menu.get_global_rect().intersects(r))
		p.sachen.menu(false)


func _zwei_finger(p) -> void:
	var c := _mitte(_stick())
	var k: Control = p.touch.knoepfe["sprung"]
	var a: Vector3 = p.figur.pos()
	_finger(0, c, true)
	await process_frame
	_zieh(0, c, c + Vector2(0, -40))
	await wait(0.4)
	_finger(1, k.get_global_rect().get_center(), true, false)
	var luft := false
	var t := 0.0
	while t < 1.0:
		await process_frame
		t += root.get_process_delta_time()
		luft = luft or str(p.figur.zustand) == "luft"
	_finger(1, k.get_global_rect().get_center(), false, false)
	ok("zwei Finger: gehen und dabei springen", luft and p.figur.pos().distance_to(a) > 0.5 and main.rover_pad.dragging)
	_finger(0, c + Vector2(0, -40), false)
	await wait(0.6)
	# the other way round: one finger lies somewhere else first, the stick gets the second one
	a = p.figur.pos()
	_finger(0, k.get_global_rect().get_center(), true)
	await wait(0.2)
	_finger(1, c, true, false)
	await process_frame
	_zieh(1, c, c + Vector2(0, -50), false)
	await wait(2.5)                                                # (the first finger made it jump: it lands before it walks)
	ok("der zweite Finger auf dem Stick geht auch (%.2f m, Kugel %s, %s)" % [p.figur.pos().distance_to(a), main.rover_pad.knob, p.figur.zustand], p.figur.pos().distance_to(a) > 0.5)
	_finger(1, c, false, false)
	_finger(0, k.get_global_rect().get_center(), false)
	await wait(0.4)
	# something big opens while the finger is down: the figure stops
	_finger(0, c, true)
	await process_frame
	_zieh(0, c, c + Vector2(0, -50))
	await wait(0.3)
	p.gestalten.zeigen(true)
	await wait(0.4)
	ok("«Figur gestalten» offen: Stick weg und losgelassen", _stick() == null and not main.rover_pad.dragging)
	_finger(0, c, false)
	p.gestalten.zeigen(false)
	await wait(0.4)
	ok("… zu: der Stick ist wieder da", _stick() != null)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_hour(11.0)
	if main.mini_box != null:                                      # headless the window counts as minimized: out of the small box, for good
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	for sz in ["camping", "bergtal"]:
		main.set_scene(sz)
		await wait(3.0)
		if sz == "camping":
			main.clear_obstacles()
		for gr in [Vector2i(390, 844), Vector2i(844, 390)]:
			root.size = gr
			await wait(0.5)
			var was := "%s %d × %d" % [sz, gr.x, gr.y]
			var t := 0.0
			while t < 12.0 and not main.handy.dpad.is_visible_in_tree():
				if main.news != null and main.news.visible:       # «Neu in dieser Version» comes a few seconds after the first start
					main.news.close(false)
				await process_frame
				t += root.get_process_delta_time()
			ok("%s: Handy-Modus, vorher das Kreuz %s" % [was, "" if main.handy.dpad.is_visible_in_tree() else str([main.handy.on, main.waechter.big_open, main.ein_fenster.offen(), main.handy.panel_x.visible, main.handy.view_size()])], main.handy.on and main.handy.dpad.is_visible_in_tree())
			main._control({"action": "spielbereich", "do": "frei"})
			await wait(1.0)
			var p = main.explore.person
			p.touch.forced = 1
			main.explore.device = "touch"
			await wait(0.3)
			ok("%s: zu Fuss" % was, main.explore.person_on())
			ok("%s: das Kreuz für den Kopf von MoveEye ist weg" % was, not main.handy.dpad.is_visible_in_tree())
			await _gehen(p, was)
			if _stick() != null:
				await _frei_legen(p, was)
				if sz == "camping" and gr.x < gr.y:
					await _zwei_finger(p)
			main.explore.set_on(false)
			await wait(0.5)
			ok("%s: nach dem Verlassen das Kreuz, kein Geh-Stick" % was, main.handy.dpad.is_visible_in_tree() and _stick() == null)
	# ---- tablet and PC as before ----
	main.set_scene("camping")
	await wait(2.0)
	main.clear_obstacles()
	for gr in [Vector2i(820, 1180), Vector2i(1280, 720)]:
		root.size = gr
		await wait(0.5)
		var was := "%d × %d" % [gr.x, gr.y]
		main._control({"action": "spielbereich", "do": "frei"})
		await wait(1.0)
		var g = main.handy.get("geh")
		ok("%s: kein Handy-Modus, der grüne Stick, kein zweiter" % was, not main.handy.on and main.rover_pad.is_visible_in_tree()
				and not (g is Control and g.is_visible_in_tree()))
		await _bild("gross_%dx%d" % [gr.x, gr.y])
		main.explore.set_on(false)
		await wait(0.4)
	if errs.is_empty():
		print("Geh-Stick-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Geh-Stick-Test: ", e)
	quit(0 if errs.is_empty() else 1)
