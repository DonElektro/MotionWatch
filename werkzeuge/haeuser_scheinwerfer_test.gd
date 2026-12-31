extends SceneTree
## Test Weisslicht am Kopf (Nr. haeuser-1), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/haeuser_scheinwerfer_test.gd" -- --no-update --no-inhalte
##   Aus = nicht sichtbar (ein sichtbares Licht mit Stärke 0 nimmt grossen Dingen im Compatibility-Renderer den Grunddurchgang),
##   Ein = im selben Durchgang sichtbar und hell, gedimmt und als Leitlicht wie bisher, in jeder Qualität.
## Ende: «Scheinwerfer-Test OK» oder «SCRIPT ERROR: Scheinwerfer-Test: …» (Exit-Code 0 / 1).

var main
var errs := []


func ok(what: String, cond: bool) -> void:
	if cond:
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _schritt(lights: Dictionary) -> void:
	"""genau ein Durchgang von main mit diesen Lichtern (als käme es von MoveEye)"""
	main.own_light = false
	main.mw = {"lights": lights}
	main._process(0.016)


func _run() -> void:
	for i in range(5):
		await process_frame
	main.eco_idle = false                             # ohne Fenster und ohne MoveEye ruht der Simulator sonst (leeres HOME, wie im CI)
	main._check_active()
	ok("Simulator läuft", main.sim_active)
	var l: SpotLight3D = main.white_light
	ok("Weisslicht da", l != null)
	main.set_process(false)
	for q in ["simple", "medium", "nice"]:
		main._set_quality(q)
		_schritt({})
		ok("%s: aus = Stärke 0 und nicht sichtbar" % q, l.light_energy == 0.0 and not l.visible)
		_schritt({"white": true})
		ok("%s: ein = sofort sichtbar, volle Stärke" % q, l.visible and l.is_visible_in_tree() and is_equal_approx(l.light_energy, 9.0))
		ok("%s: breites Licht 32 Grad, 40 m" % q, is_equal_approx(l.spot_angle, 32.0) and is_equal_approx(l.spot_range, 40.0))
		_schritt({"white": true, "white_level": 0.3})
		ok("%s: gedimmt sichtbar" % q, l.visible and is_equal_approx(l.light_energy, 2.7))
		_schritt({"white": true, "guide": true})
		ok("%s: Leitlicht schmal und sichtbar" % q, l.visible and is_equal_approx(l.spot_angle, main.GUIDE_SPOT_DEG))
		_schritt({"white": false})
		ok("%s: wieder aus" % q, l.light_energy == 0.0 and not l.visible)
	main.mw = {}
	main.mw_t = main.now() - 60.0                     # kein MoveEye verbunden: die eigene Lichttaste
	main.own_light = true
	main._process(0.016)
	ok("eigene Taste: sofort sichtbar und hell", l.visible and l.light_energy > 0.0)
	main.own_light = false
	main._process(0.016)
	ok("eigene Taste: aus", not l.visible and l.light_energy == 0.0)
	if errs.is_empty():
		print("Scheinwerfer-Test OK")
	else:
		printerr("SCRIPT ERROR: Scheinwerfer-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
