extends SceneTree
## «Controller anlernen» (Nr. sim-71), echte Welt, ohne Gerät: ein nachgestellter Controller wie der Kanex (andere Tastennummern, kein Kreuz,
## kein Stick-Drücken, kein Select, Auslöser in Ruhe auf -1) steht in pads.gd probe, seine Tasten kommen über Input.parse_input_event.
##   godot --headless --path simulator3d --script ../werkzeuge/pad_lernen_test.gd   (Exit-Code 0 = gut)
const Pads = preload("res://scripts/pads.gd")
const PL = preload("res://scripts/pad_lernen.gd")
const D := 3
const KANEX := {"guid": "05000000c20e00004011000001000000", "name": "Gamepad"}
const B := {"a": 0, "b": 1, "x": 3, "y": 4, "l1": 6, "r1": 7, "start": 11}      # rohe Nummern
const A := {"lx": 0, "ly": 1, "rx": 2, "ry": 3, "r2": 4, "l2": 5}
var main
var fails := 0
var pm


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func ok(n: String, b: bool) -> void:
	print(("  ok   " if b else "  FEHLER ") + n)
	if not b:
		fails += 1


func wart(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func knopf(i: int, ja: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.device = D
	e.button_index = i
	e.pressed = ja
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func achse(i: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.device = D
	e.axis = i
	e.axis_value = v
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func druck(i: int, s := 0.25) -> void:
	knopf(i, true)
	await wart(s)
	knopf(i, false)


func ereignisse(s: float) -> Array:
	"""was padmap.gd in dieser Zeit an Tasten meldet"""
	var L := []
	var t0 := Time.get_ticks_msec()
	var n := 0
	while Time.get_ticks_msec() - t0 < s * 1000.0 or n < 12:      # (ein langsamer Rechner braucht genug Bilder)
		n += 1
		await process_frame
		for k in pm.keys():
			L.append(k)
	return L


func _run() -> void:
	await wart(2.5)
	pm = main.padmap
	main.pad_gelernt = {}
	Pads.probe = {D: KANEX}
	ok("Kanex erkannt, Menu beendet dort erst nach 3 s, sonst nach 1 s", Pads.ist_kanex(D) and Pads.menu_lang(D, 1.0) == 3.0 and Pads.menu_lang(8, 1.0) == 1.0)
	achse(A["l2"], -1.0)
	achse(A["r2"], -1.0)
	main.padlernen.oeffnen()
	var f = main.padlernen.fenster
	await process_frame
	await process_frame
	var vs: Vector2 = f.get_viewport_rect().size
	ok("Fenster offen, in der Mitte, mit ✕", f.visible and (f.position + f.size / 2.0).distance_to(vs / 2.0) < 4.0 and f.find_child("zu", true, false) != null)
	await druck(9, 0.1)
	await process_frame
	ok("erster Tastendruck wählt den Controller; solange gilt er sonst nirgends", f.geraet == D and f.schritt == 0 and Pads.geraete().is_empty())
	for s in f.SCHRITTE:
		var id: String = s[0]
		await wart(0.45)
		if f.schritt >= f.SCHRITTE.size() or f.SCHRITTE[f.schritt][0] != id:
			ok("Schritt «%s» an der Reihe" % id, false)
			break
		if B.has(id):
			await druck(B[id])
		elif id in ["l2", "r2"]:                             # der Auslöser meldet auch einen Knopf (8 / 9)
			knopf(8 if id == "l2" else 9, true)
			achse(A[id], 0.2)
			await wart(0.05)
			achse(A[id], 1.0)
			await wart(0.25)
			achse(A[id], -1.0)
			knopf(8 if id == "l2" else 9, false)
			await wart(0.7)
		elif A.has(id):
			achse(A[id], 0.95)
			await wart(0.25)
			achse(A[id], 0.0)
		elif id == "select":
			await druck(B["b"], 0.3)                         # schon vergeben: wird nicht angenommen
			ok("schon vergebene Taste gilt nicht", f.SCHRITTE[f.schritt][0] == "select" and "B" in f._klein.text)
			await wart(0.3)
			await druck(B["a"], 1.5)                         # A lang = überspringen
		else:
			f.ueberspringen()
		await wart(0.1)
	ok("fertig und gemerkt", f.schritt == f.SCHRITTE.size() and main.pad_gelernt.size() == 1)
	var t: Dictionary = main.padlernen.belegung(D)
	ok("richtige Quellen", B.keys().all(func(k): return t.has(k) and t[k]["t"] == "b" and int(t[k]["i"]) == B[k]) \
			and A.keys().all(func(k): return t.has(k) and t[k]["t"] == "a" and int(t[k]["i"]) == A[k]) and t.size() == 13)
	ok("Schluss nennt, was Menu halten kann", f._klein.text.split("\n").size() == 4)
	f.schliessen()
	main.pad_gelernt = JSON.parse_string(JSON.stringify(main.pad_gelernt))      # wie nach einem Neustart
	await wart(0.2)
	var v := PL.V0 + D
	ok("in der Liste steht nur der gedachte, mit dem richtigen Namen", Pads.geraete() == [v] and Pads.geraete_name(v) == "Gamepad" and Pads.echt(v) == D and Pads.ist_kanex(v))
	# Tasten und Sticks
	for k in ["b", "x", "y", "l1"]:
		knopf(B[k], true)
		await process_frame
		await process_frame
		ok("%s kommt als %s" % [B[k], k], pm.raw_btn(k, v) and PL.TASTEN.filter(func(n): return pm.raw_btn(n, v)) == [k])
		knopf(B[k], false)
		await process_frame
		await process_frame
	ok("Auslöser in Ruhe = nicht gedrückt", not pm.raw_btn("l2", v) and pm.raw_axis(JOY_AXIS_TRIGGER_LEFT, v) < 0.02)
	achse(A["ry"], -0.95)
	achse(A["r2"], 1.0)
	await process_frame
	await process_frame
	ok("rechter Stick hoch und R2 richtig", pm.raw_axis(JOY_AXIS_RIGHT_Y, v) < -0.95 and pm.raw_btn("r2", v) and not pm.raw_btn("l2", v))
	achse(A["ry"], 0.0)
	achse(A["r2"], -1.0)
	await wart(0.1)
	# Menu halten + Taste
	for e in [["y", "up"], ["b", "right"], ["a", "down"], ["x", "left"], ["l1", "l3"], ["r1", "r3"]]:
		knopf(B["start"], true)
		await wart(0.1)
		knopf(B[e[0]], true)
		await process_frame
		await process_frame
		var L := PL.TASTEN.filter(func(n): return pm.raw_btn(n, v))
		knopf(B["start"], false)                             # Menu zuerst los: die Taste darf nicht nachkommen
		await process_frame
		await process_frame
		var nach := PL.TASTEN.filter(func(n): return pm.raw_btn(n, v))
		knopf(B[e[0]], false)
		var ev: Array = await ereignisse(0.2)
		ok("Menu + %s = nur %s, danach nichts" % [e[0], e[1]], L == [e[1]] and nach.is_empty() and not "start" in ev and not "start_long" in ev)
	knopf(B["start"], true)
	await wart(0.1)
	achse(A["l2"], 1.0)
	await process_frame
	await process_frame
	ok("Menu + L2 = Select, kein L2", pm.raw_btn("select", v) and not pm.raw_btn("l2", v))
	achse(A["l2"], -1.0)
	await process_frame
	await process_frame
	knopf(B["start"], false)
	await wart(0.2)
	# Menu kurz und lang
	main.padlernen.set_process(true)
	knopf(B["start"], true)
	var waehrend: Array = await ereignisse(0.3)
	knopf(B["start"], false)
	var kurz: Array = await ereignisse(0.3)
	ok("Menu kurz: erst beim Loslassen, genau einmal", waehrend.is_empty() and kurz.count("start") == 1 and not "start_long" in kurz)
	if pm.menu:
		pm.set_menu(false)
	knopf(B["start"], true)
	var zwei: Array = await ereignisse(2.4)
	var drei: Array = await ereignisse(1.0)
	knopf(B["start"], false)
	var danach: Array = await ereignisse(0.3)
	ok("Kanex: beendet erst nach 3 s, danach kein kurzes Menu", zwei.is_empty() and drei.count("start_long") == 1 and not "start" in danach)
	# ein anderer Controller mit allem: Menu wirkt wie bisher
	var voll := {}
	for i in range(PL.TASTEN.size()):
		voll[PL.TASTEN[i]] = {"t": "b", "i": i}
	ok("hat ein Controller alles, gibt es keine Menu-Kombinationen", PL.fehlt(voll).is_empty())
	# Testfenster
	main._pad_test()
	knopf(B["x"], true)
	await ereignisse(0.1)
	var pt = main.padtest
	ok("Testfenster in der Mitte, ganz sichtbar, zeigt X", pt.visible and (pt.position + pt.size * pt.scale / 2.0).distance_to(vs / 2.0) < 2.0 and pt.position.x >= 0.0 and pt.position.y >= 0.0 and pt.an.keys() == ["x"])
	knopf(B["x"], false)
	(pt.find_child("zu", true, false) as Button).pressed.emit()
	ok("Testfenster: ✕ schliesst", not pt.visible)
	# vergessen
	main.padlernen.vergiss(D)
	await wart(0.1)
	ok("vergessen: wieder der echte", Pads.geraete() == [D])
	Pads.probe = null
	print("Controller anlernen: %d Fehler" % fails)
	quit(1 if fails > 0 else 0)
