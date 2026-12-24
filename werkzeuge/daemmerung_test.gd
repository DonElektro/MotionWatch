extends SceneTree
## Test «Prüfstand: Dämmerung nach der Sonne» (Sim 3.132.0, Besitzer 23.12.2026), ohne Bild, echter Simulator:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/daemmerung_test.gd" -- --no-update --no-tour
## Genau die vier Dämmerungs-Phasen beginnen in jedem Monat bei 3° unter dem Horizont; alle anderen Phasen behalten ihre feste
## Uhrzeit (alte Messwerte bleiben vergleichbar), auch «Ganze Nacht». Ende: «Dämmerung-Test OK» oder «SCRIPT ERROR: …».

var main
var errs := []


func ok(what: String, cond: bool, info = null) -> void:
	print(("  ok   " if cond else "  FEHLER ") + what + ("" if cond or info == null else "  (%s)" % str(info)))
	if not cond:
		errs.append(what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _run() -> void:
	await create_timer(2.0, true, false, true).timeout
	var tr = main.testrun
	var mit := []
	var fest := 0
	for p in tr.PLANS:
		for ph in tr.PLANS[p]["phases"]:
			if ph.has("sonne"):
				mit.append([p, ph])
			else:
				fest += 1
				if tr.phase_hour(ph) != float(ph["hour"]):
					ok("%s / %s: feste Uhrzeit" % [p, ph["name"]], false, tr.phase_hour(ph))
	ok("genau vier Phasen richten sich nach der Sonne", mit.size() == 4, mit.map(func(e): return e[1]["name"]))
	ok("alle anderen (%d) behalten ihre Uhrzeit, auch «Ganze Nacht»" % fest, fest > 25 and not tr.NACHT.any(func(q): return q.has("sonne")))
	for monat in ["1", "3", "6", "9", "12"]:
		main.season = monat
		main._sun_cache = [-1.0, Vector2.ZERO]
		for e in mit:
			tr.PHASES = [e[1]]
			tr.running = false
			tr._start_phase(0)
			main._sun_cache = [-1.0, Vector2.ZERO]
			var el: float = main.sun_el()
			ok("Monat %s, %s: Sonne bei %.1f° um %.2f Uhr" % [monat, e[0], el, main.hour()], absf(el + 3.0) < 0.6)
	if errs.is_empty():
		print("Dämmerung-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Dämmerung-Test: " + str(e))
		quit(1)
