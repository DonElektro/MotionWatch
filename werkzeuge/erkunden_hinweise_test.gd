extends SceneTree
## Test «Hinweise beim Frei erkunden» (E1, Freigabe des Besitzers 24.12.2026): Meldung bei Funden trotz ruhigem Bildschirm,
## «Hochklettern» vor Kanten, «Abseilen» vor Abgründen.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_hinweise_test.gd" -- --no-update --no-tour
## Ende: «Erkunden-Hinweise-Test OK» oder «SCRIPT ERROR: Erkunden-Hinweise-Test: …».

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


func _ctl(d: Dictionary) -> Dictionary:
	return main._control(d)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.set_scene("camping")
	await wait(2.0)
	main.clear_obstacles()
	main.home_pos = Vector3.ZERO
	main.mover_home()
	main.weather = "clear"
	main.set_hour(13.0)
	_ctl({"action": "spielbereich", "do": "frei"})
	await wait(1.0)
	var p = main.explore.person
	var ed = main.entdecken
	ok("Frei erkunden, ruhiger Bildschirm", main.explore.person_on() and bool(p.ruhe.an))
	# ---- the message of a find ----
	ed.reset()
	ed.register("test.fund", {"title": "Testfund", "position": Vector3(0, 1, -300), "radius": 1.0})
	ok("Fund gemeldet", ed.mark_found("test.fund"))
	ok("Fund-Fenster erscheint", ed._found_box.is_visible_in_tree())
	await wait(1.0)                                                # erkunden_ruhe.gd scans every 0.25 s
	ok("Fund-Fenster bleibt trotz ruhigem Bildschirm sichtbar", ed._found_box.is_visible_in_tree())
	ok("… und geht nach 5 s von selbst weg", await _bis(func(): return not ed._found_box.visible, 7.0))
	p.ruhe.set_menu(true)
	await wait(0.5)
	ok("… «☰ Menü» bringt die alte Meldung nicht zurück", not ed._found_box.visible)
	p.ruhe.set_menu(false)
	await wait(0.5)
	ed.forget("test.fund")
	# ---- found by looking: the message comes by itself ----
	p.figur.setzen(Vector3.ZERO, 0.0)
	main.explore.view = "driver"                                   # own eyes
	await wait(0.5)
	var cam: Camera3D = main.view_cam
	ed.register("test.blick", {"title": "Testblick", "position": cam.global_position - cam.global_transform.basis.z * 3.0, "radius": 8.0})
	ok("beim Hinschauen gefunden, Meldung sichtbar", await _bis(func():
		main.win_open = true                                       # (headless: no window, main._check_active says «nobody looks»)
		return ed.is_found("test.blick") and ed._found_box.is_visible_in_tree(), 6.0))
	await wait(1.0)
	ok("… und noch sichtbar nach 1 s", ed._found_box.is_visible_in_tree())
	if root.get_visible_rect().size.x >= 640.0:
		ed._found_getippt()
		await wait(1.0)
		ok("Tippen: das Entdeckungsbuch bleibt offen", main.mehr.win_id == "book" and (main.mehr.win as Control).is_visible_in_tree())
		main.mehr.close_window()
	ed.forget("test.blick")
	main.explore.view = "chase"
	# ---- «Hochklettern» / «Abseilen» ----
	var g0: Callable = main.ground_fn
	var h = p.hinweise
	var boden := {"f": func(_x, _z): return 0.0}
	main.ground_fn = func(x, z): return float(boden["f"].call(x, z))
	main.ex_rucksack = {"pack": "50", "n": {"kompass": 1}}
	await _hin(p)
	ok("flach: kein Hinweis", h.art == "" and not h.knopf.visible)
	boden["f"] = func(_x, z): return 1.4 if z < -0.8 else 0.0
	await _hin(p)
	ok("Kante 1,4 m: «Hochklettern» mit Taste E (%s)" % h.knopf.text, h.art == "klettern" and h.knopf.is_visible_in_tree() and h.knopf.text.begins_with("E · "))
	main.explore.device = "touch"
	await wait(0.4)
	ok("Touch: ohne Taste (%s)" % h.knopf.text, not h.knopf.text.contains("·"))
	main.explore.device = "pad"
	await wait(0.4)
	ok("Controller: mit Knopf (%s)" % h.knopf.text, h.knopf.text.contains(" · ") and not h.knopf.text.begins_with("E ·"))
	main.explore.device = "keyboard"
	p.sachen.menu(true)
	await wait(0.4)
	ok("Rucksack offen: kein Hinweis", not h.knopf.visible)
	p.sachen.menu(false)
	await _hin(p)
	h.knopf.pressed.emit()
	ok("Tippen klettert hoch", await _bis(func(): return p.figur.pos().y > 1.3 and str(p.figur.zustand) == "boden", 6.0))
	boden["f"] = func(_x, z): return 4.0 if z < -0.8 else 0.0
	await _hin(p)
	ok("Wand 4 m: kein Hinweis (zu hoch)", h.art == "")
	for st in [0.4, 0.6, 0.9, 1.1]:
		boden["f"] = func(_x, z): return -z * st
		await _hin(p)
		ok("Hang hinauf %.1f: kein Hinweis" % st, h.art == "")
		boden["f"] = func(_x, z): return z * st
		await _hin(p)
		ok("Hang hinunter %.1f: kein Hinweis" % st, h.art == "")
	boden["f"] = func(_x, z): return -8.0 if z < -0.8 else 0.0
	await _hin(p)
	ok("Abgrund 8 m ohne Seil: «… braucht es ein Seil» (%s)" % h.knopf.text, h.art == "seil_fehlt" and h.knopf.is_visible_in_tree())
	main.ex_rucksack = {"pack": "50", "n": {"kompass": 1, "seil": 1}}
	await _hin(p)
	ok("Abgrund 8 m mit Seil: «Abseilen» (%s)" % h.knopf.text, h.art == "abseilen" and h.knopf.text == "E · Abseilen")
	h.knopf.pressed.emit()
	ok("Tippen seilt ab, Hinweis weg", await _bis(func(): return not p._abseil.is_empty() and not h.knopf.visible, 3.0))
	ok("unten angekommen", await _bis(func(): return p._abseil.is_empty() and p.figur.pos().y < -7.5, 15.0))
	main.ground_fn = g0
	_ende()


func _bis(f: Callable, max_s: float) -> bool:
	"""wait for a state, at most max_s seconds of the game (the sum of the frame times)"""
	var t := 0.0
	while not bool(f.call()):
		if t > max_s:
			return false
		await process_frame
		t += root.get_process_delta_time()
	return true


func _hin(p) -> void:
	"""back to the middle, looking north; then time for the hint (every 0.15 s, Lite 0.3 s)"""
	p.figur.setzen(Vector3.ZERO, 0.0)
	p.figur.geh_zu("boden")
	var t := 0.0
	while t < 0.7:
		await process_frame
		t += root.get_process_delta_time()


func _ende() -> void:
	if errs.is_empty():
		print("Erkunden-Hinweise-Test OK (%d)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Erkunden-Hinweise-Test: ", e)
	quit(0 if errs.is_empty() else 1)
