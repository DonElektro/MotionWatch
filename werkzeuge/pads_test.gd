extends SceneTree
## Test «Controller und SpaceMouse zusammen» (Nr. sim-45), echte Welt, ohne Bild, ohne Gerät:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/pads_test.gd" -- --no-update --no-tour
## Die SpaceMouse meldet sich am PC auch als Controller; ihre Achsen sahen aus wie Stick-Drift. Zwei Geräte stehen in pads.gd probe,
## ihre Achsen und Knöpfe kommen über Input.parse_input_event, also auf dem gleichen Weg wie echte. Geprüft, je mit ausgeschalteten
## und eingeschalteten Funktionen der SpaceMouse: der Wagen steht, die Figur steht, ihre Knöpfe tun nichts, «Kalibrieren» misst nur den
## Controller, der echte Stick fährt weiter; allein angesteckt zählt sie nicht als Controller; Ereignisse (Tastenbelegung, Meldung,
## Zuteilung); eine falsch gemerkte Ruhelage lernt der Simulator selbst neu; jede Stelle im Code nimmt die gemeinsame Liste.
## Ende: «Pads-Test OK» oder «SCRIPT ERROR: Pads-Test: …».

const Pads = preload("res://scripts/pads.gd")
const PAD := {"guid": "030000004c050000e60c000000000000", "name": "DualSense Wireless Controller"}
const MAUS := {"guid": "030000006d0400002bc6000000000000", "name": "SpaceMouse Pro"}
const RUHE := [0.03, -0.02, 0.01, 0.04]

var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func achse(d: int, a: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.device = d
	e.axis = a
	e.axis_value = v
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func knopf(d: int, b: int, an: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.device = d
	e.button_index = b
	e.pressed = an
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func sticks(d: int, v: Array) -> void:
	for a in range(4):
		achse(d, a, v[a])


func _initialize() -> void:
	OS.set_environment("MWSIM_SPACEMOUSE", "/nicht/da.py")          # kein Hilfsprogramm: hier zählt nur, was als Controller kommt
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://simulator_settings.json"))
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _kennung() -> void:
	Pads.probe = {0: PAD, 1: MAUS, 2: {"guid": "030000006f25000031c6000000000000", "name": ""}, 3: {"guid": "", "name": "3Dconnexion KMJ Emulator"},
			4: {"guid": "030000006d0400001dc2000000000000", "name": "Logitech Gamepad F310"}}
	ok("SpaceMouse an Kennung, Hersteller oder Name erkannt; DualSense und Logitech-Controller zählen", Pads.geraete() == [0, 4])


func _zusammen(wie: String) -> void:
	var pm = main.padmap
	var ex = main.explore
	Pads.probe = {0: PAD, 1: MAUS}
	sticks(0, RUHE)
	sticks(1, [0.35, -0.6, 0.7, 0.45])
	main.pad_center = [0.0, 0.0, 0.0, 0.0]
	main.pad_dead = 0.12
	await wait(0.2)
	ok(wie + ": nur der Controller steht in der Liste", pm.devices() == [0])
	var p: Vector3 = main.rig.position
	var r: float = main.rig.rotation.y
	await wait(1.0)
	ok(wie + ": der Wagen steht (%s)" % str(pm.drive_cmd()), pm.drive_cmd() == Vector2.ZERO and main.rig.position.distance_to(p) < 0.01 and absf(main.rig.rotation.y - r) < 0.01)
	ok(wie + ": Sticks der Figur in Ruhe", ex.stick(0) == Vector2.ZERO and ex.stick(1) == Vector2.ZERO and absf(ex._raw_axis(0)) < 0.05 and absf(ex._raw_axis(3)) < 0.05)
	knopf(1, JOY_BUTTON_A, true)
	ok(wie + ": ein Knopf der SpaceMouse gilt nicht", not ex._btn(JOY_BUTTON_A, 0) and not ex._pad_btn(JOY_BUTTON_A))
	knopf(1, JOY_BUTTON_A, false)
	ex.calibrate()
	for i in range(100):                                         # gemessen wird 2 s nach der Uhr: auf einem vollen Rechner war 2,6 s später noch nichts fertig
		await wait(0.1)
		if ex._cal.is_empty():
			break
	var c: Array = main.pad_center
	ok(wie + ": Kalibrieren misst nur den Controller (%s, Totzone %.2f)" % [str(c), main.pad_dead],
			range(4).all(func(i): return absf(float(c[i]) - float(RUHE[i])) < 0.01) and main.pad_dead < 0.1)
	achse(0, JOY_AXIS_LEFT_Y, -1.0)
	achse(0, JOY_AXIS_RIGHT_Y, -1.0)
	await wait(0.3)
	ok(wie + ": der echte Stick fährt vorwärts", pm.drive_cmd().x > 0.8)
	sticks(0, RUHE)
	await wait(0.3)


func _allein() -> void:
	Pads.probe = {1: MAUS}
	await wait(0.2)
	ok("allein angesteckt: kein Controller", not main.padmap.any() and main.explore.calibrate() == "Kein Controller gefunden" and int(main.explore.state()["pads"]) == 0)


func _ereignisse() -> void:
	Pads.probe = {0: PAD, 1: MAUS}
	var info: String = main.start_info
	main.padmap._on_joy(1, true)
	ok("SpaceMouse einstecken: keine Meldung «Controller verbunden»", main.start_info == info)
	main.padmap._on_joy(0, true)
	ok("Controller einstecken: Meldung, zählt als einziger", str(main.start_info).begins_with("Controller 1 verbunden"))
	var ex = main.explore
	var war: bool = ex.on
	ex.on = true
	ex.device = "keys"
	achse(1, 0, 0.9)
	knopf(1, JOY_BUTTON_X, true)
	knopf(1, JOY_BUTTON_X, false)
	ok("Erkunden: die SpaceMouse gilt nicht als benutzter Controller", ex.device == "keys")
	achse(0, 0, 0.9)
	ok("Erkunden: der Controller schon", ex.device == "pad")
	ex.on = war
	sticks(0, RUHE)
	var steu = ex.person.tasten.steu if ex.person != null and ex.person.tasten != null else null
	ok("Tastenbelegung da", steu != null)
	if steu == null:
		return
	steu.capture = {"art": "pad", "akt": str(steu.akt_liste[0][0])}
	achse(1, 1, 0.95)
	ok("«Knopf drücken …»: die SpaceMouse gilt nicht", not steu.capture.is_empty())
	steu.capture = {}


func _neu_lernen() -> void:
	Pads.probe = {0: PAD}
	sticks(0, RUHE)
	main.pad_center = [0.35, -0.6, 0.7, 0.45]                    # so gemerkt, als die SpaceMouse mitzählte
	main.pad_dead = 0.12
	await wait(4.0)
	var c: Array = main.pad_center
	ok("falsch gemerkte Ruhelage: von selbst neu gelernt (%s)" % str(c), range(4).all(func(i): return absf(float(c[i]) - float(RUHE[i])) < 0.03))


func _quelle() -> void:
	var direkt := []
	var ohne := []
	for f in DirAccess.get_files_at("res://scripts"):
		if not f.ends_with(".gd") or f == "pads.gd":
			continue
		var s := FileAccess.get_file_as_string("res://scripts/" + f)
		for w in ["Input.get_connected_joypads", "Input.get_joy_name", "Input.get_joy_guid"]:
			if w in s:
				direkt.append(f + ": " + w)
		if "InputEventJoypad" in s and not "Pads.fremd(" in s and not f in ["main.gd", "spacemouse_spiel.gd", "pad_lernen.gd"]:      # main.gd räumt nur die Aktionen ui_* auf, spacemouse_spiel.gd und pad_lernen.gd schicken nur Ereignisse und liest keine
			ohne.append(f)
	ok("jede Stelle nimmt die gemeinsame Liste (%s)" % str(direkt), direkt.is_empty())
	ok("jede Stelle mit Controller-Ereignissen prüft die SpaceMouse (%s)" % str(ohne), ohne.is_empty())


func _run() -> void:
	await wait(3.0)
	_kennung()
	main.mover_on = true
	await _zusammen("Funktionen aus")
	main.sm_ansicht_an = true
	main.sm_kopf_an = true
	await _zusammen("Funktionen an")
	main.sm_ansicht_an = false
	main.sm_kopf_an = false
	await _allein()
	await _ereignisse()
	await _neu_lernen()
	_quelle()
	Pads.probe = null
	if errs.is_empty():
		print("Pads-Test OK (%d)" % n_ok)
	else:
		printerr("SCRIPT ERROR: Pads-Test: %d von %d: %s" % [errs.size(), errs.size() + n_ok, " · ".join(errs)])
	quit(0 if errs.is_empty() else 1)
