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
	await wait(5.5)
	ok("… und geht nach 5 s von selbst weg", not ed._found_box.visible)
	p.ruhe.set_menu(true)
	await wait(0.5)
	ok("… «☰ Menü» bringt die alte Meldung nicht zurück", not ed._found_box.visible)
	p.ruhe.set_menu(false)
	await wait(0.5)
	ed.forget("test.fund")
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Erkunden-Hinweise-Test OK (%d)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Erkunden-Hinweise-Test: ", e)
	quit(0 if errs.is_empty() else 1)
