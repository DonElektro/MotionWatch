extends SceneTree
## Test «Das Murmeltier, das zu spät kommt» (berg.murmeltier_zu_spaet, sim-34): die Entdeckung gelingt beim Zuschauen als Figur,
## sobald der Wächter gepfiffen hat - vorher nicht, nachts nicht und im Winter nicht (Winterschlaf).
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/bergtal_murmeltier_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 30
## Ende: «Murmeltier-Test OK» oder «SCRIPT ERROR: Murmeltier-Test: …».

const ID := "berg.murmeltier_zu_spaet"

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


func _bis(f: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if f.call():
			return true
		main.win_open = true                                       # (headless: no window, main._check_active says «nobody looks»)
		await process_frame
		t += root.get_process_delta_time()
	return bool(f.call())


func _erleben():
	return main.get_tree().root.find_child("bergtal_erleben_a", true, false)


func _hin():
	"""«Frei erkunden» in the whole valley, the figure stands 12 m from the burrows and looks at them; returns the vignette"""
	if main.news != null and main.news.visible:
		main.news.close(false)
	if not main.explore.person_on():
		main._control({"action": "spielbereich", "do": "frei"})
	await _bis(func(): return false, 1.0)
	var p = main.explore.person
	var v = _erleben().by_id["murmeltier_zu_spaet"]
	var ziel: Vector3 = v.where()
	var beste := Vector3.ZERO
	var hoch := -INF
	for i in range(16):                                            # the highest place round it: nothing in between
		var q := ziel + Vector3(12.0, 0, 0).rotated(Vector3.UP, TAU * i / 16.0)
		var y: float = main.ground_y(q.x, q.z)
		if y > hoch:
			hoch = y
			beste = q
	p.figur.setzen(Vector3(beste.x, hoch, beste.z), atan2(-(ziel.x - beste.x), -(ziel.z - beste.z)))
	p.actor.heading = atan2(-(ziel.x - beste.x), -(ziel.z - beste.z))
	main.explore.view = "driver"                                   # own eyes
	await _bis(func(): return false, 1.5)
	return v


func _run() -> void:
	await _bis(func(): return false, 2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_scene("bergtal")
	main.set_hour(11.0)
	await _bis(func(): return false, 3.0)
	var ed = main.entdecken
	var v = await _hin()
	ed.reset("bergtal")
	ok("Sommer, Tag: die Murmeltiere sind da (%s)" % v.st, v.shown and v.active)
	v.go("graze")
	await _bis(func(): return false, 2.0)
	ok("sie fressen noch: nicht entdeckt", not ed.is_found(ID))
	v.go("eagle")                                                  # (else 22 to 34 s until the eagle comes)
	ok("der Wächter pfeift, die anderen flüchten", await _bis(func(): return v.st == "flee", 8.0))
	ok("beim Zuschauen entdeckt", await _bis(func(): return ed.is_found(ID), 10.0))
	ok("und im Entdeckungsbuch", ed.list("bergtal").any(func(e): return str(e.id) == ID and e.found))
	# the same at night
	ed.reset("bergtal")
	v.go("flee")
	main.set_hour(1.0)
	await _bis(func(): return false, 1.0)
	ok("Nacht: nicht möglich", not ed.possible_now(ID))
	# winter: hibernation
	main.set_hour(12.0)
	main.bt_season = "winter"
	main.set_scene("camping")
	await _bis(func(): return false, 1.0)
	main.set_scene("bergtal")
	main.set_hour(12.0)
	await _bis(func(): return false, 3.0)
	v = await _hin()
	ed.reset("bergtal")
	ok("Winter: das Tal ist im Winter (%s)" % _erleben().season, str(_erleben().season) == "winter" and not main.is_dark())
	v.go("flee")
	v.shown = true                                                 # (even if they were shown: the season alone must say no)
	ok("Winter: Winterschlaf, nicht möglich", not ed.possible_now(ID) and not v.when_ok())
	await _bis(func(): return false, 3.0)
	ok("Winter: keine Murmeltiere, nicht entdeckt", not v.shown and not ed.is_found(ID))
	if errs.is_empty():
		print("Murmeltier-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Murmeltier-Test: ", e)
	quit(0 if errs.is_empty() else 1)
