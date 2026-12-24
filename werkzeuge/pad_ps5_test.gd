extends SceneTree
## Test «PS5-Standard» (Besitzer 29.11.2026, 18:10), ohne Bild, echte Welt, mit dem Controller im Browser (padmap.gd WEB,
## Standard-Belegung der Gamepad-API: 0 ✕, 1 ○, 2 □, 3 △, 4 L1, 5 R1, 6 L2, 7 R2, 10 L3, 11 R3, 12–15 ✚, 17 Touchpad):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/pad_ps5_test.gd" -- --no-update --no-tour
## Geprüft: «Standard» = PS5 (Gehen links, Kamera rechts, ✕ △ R2 L1 Touchpad …), «Klassisch (bisher)» als Profil mit der alten
## Belegung; PS-Symbole bei einem DualSense, sonst Xbox-Namen; als Figur: linker Stick geht, rechter Stick dreht die Kamera,
## △ Person ⇄ Hund, ✕ springen, Touchpad = Karte, L2 tippen = Feldstecher, L2 halten + rechter Stick = Kopf von MoveEye (die
## Kamera bleibt), L3 = sprinten; im Mover: linker Stick fährt, ✚ ↑ = Höhe der Kamera stufenlos, △ = zur Person;
## «Klassisch (bisher)»: der rechte Stick geht wieder.
## Ende: «PS5-Test OK» oder «SCRIPT ERROR: PS5-Test: …».

const Steu = preload("res://scripts/roboter_steuerung.gd")

var main
var errs := []
var n_ok := 0
var ax := [0.0, 0.0, 0.0, 0.0]
var bt := []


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
	bt.resize(18)
	bt.fill(0.0)
	_run.call_deferred()


func _pad() -> void:
	var ex = main.explore
	ex.rp_ax = ax.duplicate()
	ex.rp_bt = bt.duplicate()
	ex.rp_t = main.now()
	ex.rp_name = "DualSense Wireless Controller"


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		_pad()
		await create_timer(0.03, true, false, true).timeout
		t += 0.03
	_pad()


func druck(i: int, s := 0.12) -> void:
	bt[i] = 1.0
	await wait(s)
	bt[i] = 0.0
	await wait(0.2)


func tippen_l2() -> void:
	"""L2 kurz antippen: loslassen, sobald der Druck angekommen ist. 23.12.2026: vorher feste 0,15 s – auf einem vollen Rechner wurden
	daraus über 0,45 s, und das ist richtig kein Tippen mehr, sondern Halten («L2 tippen: Feldstecher (karte)»)"""
	for an in [true, false]:
		bt[6] = 1.0 if an else 0.0
		var ende := Time.get_ticks_msec() + 5000
		while main.explore.person.tasten._l2.is_empty() == an and Time.get_ticks_msec() < ende:
			_pad()
			await process_frame
	await wait(0.2)


func _run() -> void:
	await create_timer(2.0, true, false, true).timeout
	main.eco_idle = false
	main.set_scene("camping")
	await create_timer(2.0, true, false, true).timeout
	main.clear_obstacles()
	var ex = main.explore
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(0.8)
	var p = ex.person
	var TB = p.tasten
	TB.control({"profil": "Standard"})
	var pr: Dictionary = TB.prof()["pad"]
	ok("Standard = PS5: Gehen linker Stick, Kamera rechter Stick", TB.ps5() and TB.kamera_auf_stick(1) and TB.kopf_l2())
	ok("Standard = PS5: ✕ springen, △ Wechsel, R2 werfen / festbeissen, L1 Trick-Rad, L3 sprinten, R3 Ansicht, Touchpad Karte",
			int(pr["sprung"]["i"]) == JOY_BUTTON_A and int(pr["wechsel"]["i"]) == JOY_BUTTON_Y and int(pr["werfen"]["i"]) == JOY_AXIS_TRIGGER_RIGHT
			and int(pr["h_beissen"]["i"]) == JOY_AXIS_TRIGGER_RIGHT and int(pr["rad"]["i"]) == JOY_BUTTON_LEFT_SHOULDER
			and int(pr["rennen"]["i"]) == JOY_BUTTON_LEFT_STICK and int(pr["ansicht"]["i"]) == JOY_BUTTON_RIGHT_STICK
			and int(pr["karte"]["i"]) == JOY_BUTTON_TOUCHPAD)
	ok("Standard = PS5: keine Doppelbelegung (%s)" % str(TB.info()["doppelt"]), (TB.info()["doppelt"] as Array).is_empty())
	ok("Profil «Klassisch (bisher)» da, mit der alten Belegung (L3 Wechsel, ✚ ↑ springen)", TB.steu.profile.has("Klassisch (bisher)")
			and int(TB.steu.profile["Klassisch (bisher)"]["pad"]["wechsel"]["i"]) == JOY_BUTTON_LEFT_STICK
			and int(TB.steu.profile["Klassisch (bisher)"]["pad"]["sprung"]["i"]) == JOY_BUTTON_DPAD_UP)
	# Symbole
	ok("Symbole: PS ✕ ○ □ △ L2 / Xbox A B X Y LT", Steu.pad_text(Steu._bt(0), true) == "✕" and Steu.pad_text(Steu._bt(3), true) == "△"
			and Steu.pad_text(Steu._ax(JOY_AXIS_TRIGGER_LEFT, 1), true) == "L2" and Steu.pad_text(Steu._bt(0), false) == "A"
			and Steu.pad_text(Steu._ax(JOY_AXIS_TRIGGER_LEFT, 1), false) == "LT" and Steu.pad_text(Steu._bt(JOY_BUTTON_TOUCHPAD), true) == "Touchpad")
	ok("DualSense im Browser erkannt", Steu.ps_erkannt(main))
	var fbs: Array = ThemeDB.fallback_font.fallbacks
	var sym_ok := false
	for f in fbs:
		if f != null and str(f.resource_path).ends_with("symbole.ttf") and f.has_char("✕".unicode_at(0)) and f.has_char("○".unicode_at(0)) \
				and f.has_char("□".unicode_at(0)) and f.has_char("△".unicode_at(0)):
			sym_ok = true
	ok("Schrift: ✕ ○ □ △ über die Rückfallschrift schrift/symbole.ttf", sym_ok)
	ok("Hilfe als Figur mit PS-Symbolen (%s)" % TB.pad_hilfe().left(60), "✕" in TB.pad_hilfe() and "△" in TB.pad_hilfe())
	# als Figur
	var p0: Vector3 = p.figur.pos()
	ax = [0.0, -1.0, 0.0, 0.0]
	await wait(1.6)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.3)
	var weg: float = Vector2(p.figur.pos().x - p0.x, p.figur.pos().z - p0.z).length()
	ok("linker Stick: die Figur geht (%.2f m)" % weg, weg > 1.0)
	var o0: float = main.view_cam.global_rotation.y
	ax = [0.0, 0.0, 1.0, 0.0]
	await wait(0.6)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.1)
	var dyaw: float = absf(wrapf(main.view_cam.global_rotation.y - o0, -PI, PI))
	ok("rechter Stick: die Kamera dreht (%.2f rad)" % dyaw, dyaw > 0.3)
	# 23.12.2026: zuerst gehen, dann L3 (wie beim Spielen). Vorher L3 im Stehen und danach gehen: Stehen länger als 0,4 s schaltet das
	# Sprinten richtig wieder aus, ein einziger Hänger des vollen Rechners dazwischen genügte für «L3: sprinten an» rot.
	ax = [0.0, -1.0, 0.0, 0.0]
	await wait(0.3)
	bt[10] = 1.0
	await wait(0.1)
	bt[10] = 0.0
	await wait(0.4)
	ok("L3: sprinten an", TB.sprint and p.run)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.8)
	ok("anhalten: sprinten aus", not TB.sprint)
	await druck(0)
	ok("✕ springen (%s)" % TB.letzte, TB.letzte == "sprung")
	await druck(3)
	await wait(0.4)
	ok("△ Person ⇄ Hund", p.hund_steuert())
	var g = p.hund.gang
	var h0: Vector3 = g.pos
	ax = [0.0, -1.0, 0.0, 0.0]
	await wait(1.2)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.2)
	ok("als Hund: linker Stick läuft (%.2f m)" % Vector2(g.pos.x - h0.x, g.pos.z - h0.z).length(), Vector2(g.pos.x - h0.x, g.pos.z - h0.z).length() > 0.8)
	bt[4] = 1.0
	await wait(0.5)
	ok("L1 halten: Trick-Rad", p.hund._rad.visible)
	bt[4] = 0.0
	await wait(0.2)
	await druck(5)
	ok("R1 als Hund: Sitz (%s)" % TB.letzte, TB.letzte == "h_sitz")
	await druck(3)
	await wait(0.4)
	ok("△ zurück zur Person", not p.hund_steuert())
	TB.letzte = ""
	await druck(17)
	ok("Touchpad: Karte (%s)" % TB.letzte, TB.letzte == "karte")
	if main.karte.visible:
		main.karte.visible = false
	await tippen_l2()
	ok("L2 tippen: Feldstecher (%s)" % TB.letzte, TB.letzte == "feldstecher")
	if p.sachen.fernglas:
		p.sachen.feldstecher(false)
	TB.letzte = ""
	var ht: float = main.padmap._head_t
	var o1: float = main.view_cam.global_rotation.y
	bt[6] = 1.0
	await wait(0.2)
	ax = [0.0, 0.0, 1.0, 0.0]
	await wait(0.6)
	ax = [0.0, 0.0, 0.0, 0.0]
	await wait(0.1)
	bt[6] = 0.0
	await wait(0.2)
	ok("L2 halten + rechter Stick: Kopf von MoveEye, Kamera bleibt, kein Feldstecher",
			main.padmap._head_t > ht and absf(wrapf(main.view_cam.global_rotation.y - o1, -PI, PI)) < 0.05 and TB.letzte != "feldstecher")
	# im Mover
	ex.set_person(false)
	await wait(0.4)
	ok("Mover: PS5", main.padmap.ps5_mover())
	ax = [0.0, -1.0, 0.0, 0.0]
	await wait(0.2)
	var dc: Vector2 = main.padmap.drive_cmd()
	ax = [0.0, 0.0, 0.0, 0.0]
	ok("Mover: linker Stick fährt (%s)" % str(dc), dc.x > 0.5)
	var m0: float = main.mast_h
	bt[12] = 1.0
	await wait(1.0)
	bt[12] = 0.0
	await wait(0.1)
	ok("Mover: ✚ ↑ Höhe der Kamera stufenlos (%.2f → %.2f m)" % [m0, main.mast_h], main.mast_h - m0 > 0.5)
	main.set_mast(m0)
	await druck(3)
	await wait(0.4)
	ok("Mover: △ = zur Person", ex.person_on())
	# klassisch
	TB.control({"profil": "Klassisch (bisher)"})
	ok("Klassisch: kein PS5", not TB.ps5() and not main.padmap.ps5_figur())
	TB.control({"profil": "Standard"})
	ex.set_on(false)
	await wait(0.3)
	if errs.is_empty():
		print("PS5-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: PS5-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
