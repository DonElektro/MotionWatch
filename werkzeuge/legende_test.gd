extends SceneTree
## Test «Controller-Legende verschiebbar und ausblendbar» (Besitzer 29.11.2026, 19:00), ohne Bild, echte Welt:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/legende_test.gd" -- --no-update --no-tour
## Geprüft: das Feld oben beim Erkunden (explore.gd) und die Controller-Anzeige (padhud.gd) haben einen Griff; verschieben
## wirkt und wird pro Modus gemerkt (als Figur ≠ im Mover); ✕ blendet aus, «Legende» zeigt wieder; die Einstellung
## «Controller-Legende zeigen» aus = nirgends; der Ort ist eine gespeicherte Einstellung (main.KEEP).
## Ende: «Legende-Test OK» oder «SCRIPT ERROR: Legende-Test: …».

const Leg = preload("res://scripts/legende.gd")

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


func _pad() -> void:
	var ex = main.explore
	ex.rp_ax = [0.0, 0.0, 0.0, 0.0]
	var b := []
	b.resize(18)
	b.fill(0.0)
	ex.rp_bt = b
	ex.rp_t = main.now()
	ex.rp_name = "DualSense Wireless Controller"
	main.padmap.last_use = main.now()


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		_pad()
		await create_timer(0.05, true, false, true).timeout
		t += 0.05


func _bis(cond: Callable, max_s := 5.0) -> bool:
	"""02.12.2026 (wackelte: «Einstellung an: wieder da» nach fest 0,3 s): auf den Zustand warten (höchstens max_s) statt
	einmal nach fester Zeit lesen - die Anzeigen folgen der Einstellung erst in ihrem nächsten Takt"""
	var t := 0.0
	while t < max_s and not bool(cond.call()):
		await wait(0.05)
		t += 0.05
	return bool(cond.call())


func _run() -> void:
	await create_timer(2.0, true, false, true).timeout
	main.eco_idle = false
	main.set_scene("camping")
	await create_timer(2.0, true, false, true).timeout
	var ex = main.explore
	main._control({"action": "spielbereich", "do": "frei"})
	# 20.12.2026 (CI-Wackler): Ausgangslage festlegen - ein HOME mit Resten eines früheren Laufs (legende_ort schon
	# verschoben) liess «Feld verschoben (30 / -10)» rot werden; die Prüfungen messen ab dem Ort ohne Versatz
	main.legende_ort = {}
	main.legende_an = true
	await wait(1.0)
	ok("Einstellung gespeichert (KEEP: legende_an, legende_ort)", "legende_an" in main.KEEP and "legende_ort" in main.KEEP)
	ok("Erkunden: Griff am Feld oben", ex._griff != null and ex._griff.is_visible_in_tree())
	var t0: float = ex.offset_top
	var l0: float = ex.offset_left
	Leg.setzen(main, "erkunden", {"x": 80.0, "y": 50.0})
	await _bis(func(): return absf(ex.offset_left - l0 - 80.0) < 1.0 and absf(ex.offset_top - t0 - 50.0) < 1.0)
	ok("Feld verschoben (%.0f / %.0f)" % [ex.offset_left - l0, ex.offset_top - t0], absf(ex.offset_left - l0 - 80.0) < 1.0 and absf(ex.offset_top - t0 - 50.0) < 1.0)
	ex._griff._o_von = Leg.versatz(main, "erkunden")
	ex._griff.ziehen(Vector2(-30, 10))
	await wait(0.2)
	ok("ziehen: um (-30, 10) weiter", Leg.versatz(main, "erkunden").is_equal_approx(Vector2(50, 60)))
	ex._griff._x.pressed.emit()
	ok("✕: Hilfe ausgeblendet, Knopf «Legende» da", await _bis(func(): return not ex._info.visible and ex._griff._wieder.visible and not ex._griff._x.visible))
	ex._griff._wieder.pressed.emit()
	ok("«Legende»: wieder da", await _bis(func(): return ex._info.visible and not ex._griff._wieder.visible))
	# padhud (Controller benutzt)
	var ph = main.padview if main.get("padview") != null else null
	var hud = main.padmap.hud
	# 20.12.2026 (CI-Wackler, unter Last 2 von 4 rot): der Griff folgt im nächsten _process der Anzeige (padhud.gd: zustand()
	# mit _hat aus dem letzten _draw) - auf den Zustand warten statt einmal lesen
	ok("Controller-Anzeige mit Griff", hud != null and hud.griff != null and await _bis(func(): return hud.griff.visible))
	var g0: Vector2 = hud.griff.position
	Leg.setzen(main, "padhud", {"x": 120.0, "y": -200.0})
	await _bis(func(): return hud.griff.position.distance_to(g0 + Vector2(120, -200)) < 2.0)
	ok("Controller-Anzeige verschoben (%s → %s)" % [g0, hud.griff.position], hud.griff.position.distance_to(g0 + Vector2(120, -200)) < 2.0)
	# pro Modus
	ex.set_person(false)
	await _bis(func(): return Leg.modus(main, "erkunden") == "erkunden:mover")
	ok("im Mover: eigener Ort (%s)" % str(Leg.versatz(main, "erkunden")), Leg.versatz(main, "erkunden") == Vector2.ZERO and Leg.modus(main, "erkunden") == "erkunden:mover")
	ex.set_person(true)
	await _bis(func(): return Leg.versatz(main, "erkunden").is_equal_approx(Vector2(50, 60)))
	ok("zurück als Figur: der Ort von vorher", Leg.versatz(main, "erkunden").is_equal_approx(Vector2(50, 60)))
	# Einstellung aus
	main.legende_an = false
	ok("Einstellung aus: nirgends (kein Knopf)", await _bis(func(): return not hud.griff.visible and not ex._griff.visible and not ex._info.visible))
	main.legende_an = true
	var da: bool = await _bis(func(): return hud.griff.visible and ex._info.visible)
	ok("Einstellung an: wieder da (Griff %s, Hilfe %s)" % [hud.griff.visible, ex._info.visible], da)
	ex.set_on(false)
	await wait(0.2)
	if errs.is_empty():
		print("Legende-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Legende-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
