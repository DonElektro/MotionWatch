extends SceneTree
## Test «Fund-Meldung und das Menü Rucksack / Tagestouren» (sim-34): entdecken.gd _found_warten.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/erkunden_fund_menue_test.gd" -- --no-update --no-tour
## Der echte Weg mit dem Finger, gleich nach einem Fund: Rucksack-Knopf → «Tagestouren» → eine Tour genau dort antippen, wo die Meldung
## lag. Die Tour beginnt; danach kommt die Meldung wieder, für ihre ganze Zeit. Zwei weitere Funde bei offenem Menü: beide kommen,
## nacheinander. 360 × 640, 390 × 844, 844 × 390, 1280 × 800.
## CI: --fixed-fps 30
## Mit --bilder <prefix> (unter Xvfb): Bilder dazu. Ende: «Fund-Menü-Test OK» oder «SCRIPT ERROR: Fund-Menü-Test: …».

const GR := [Vector2i(360, 640), Vector2i(390, 844), Vector2i(844, 390), Vector2i(1280, 800)]

var main
var p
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
	var t := 0.0
	var n := 0
	while t < s or n < (10 if s >= 0.3 else 3):                    # (a slow computer: windows need some frames to find their place)
		await process_frame
		t += root.get_process_delta_time()
		n += 1


func _bild(nm: String) -> void:
	if bilder != "" and DisplayServer.get_name() != "headless":
		RenderingServer.render_loop_enabled = true                 # (drawn only for the picture: much faster without a graphics card)
		for i in range(5):
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(bilder + nm + ".png")
		RenderingServer.render_loop_enabled = false


func _finger(pos: Vector2) -> void:
	for an in [true, false]:
		var t := InputEventScreenTouch.new()
		t.position = pos
		t.pressed = an
		var m := InputEventMouseButton.new()
		m.device = InputEvent.DEVICE_ID_EMULATION
		m.button_index = MOUSE_BUTTON_LEFT
		m.button_mask = MOUSE_BUTTON_MASK_LEFT if an else 0
		m.position = pos
		m.global_position = pos
		m.pressed = an
		Input.parse_input_event(m)
		Input.parse_input_event(t)
		await process_frame
		await process_frame


func _bis(f: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if f.call():
			return true
		await process_frame
		t += root.get_process_delta_time()
	return bool(f.call())


func _fund(id: String, titel: String) -> void:
	main.entdecken.register(id, {"title": titel, "position": Vector3(0, 1, -300), "radius": 1.0})
	main.entdecken.mark_found(id)


func _rucksack() -> void:
	"""(known, reported in sim-34: the menu opens over the finger, the button misses its release and ignores the next tap - not what
	is tested here)"""
	var k = p.touch.knoepfe["rucksack"]
	k._down = false
	await _finger(k.get_global_rect().get_center())


func _groesse(gr: Vector2i) -> void:
	var was := "%d × %d" % [gr.x, gr.y]
	var nm := "%dx%d" % [gr.x, gr.y]
	var handy := mini(gr.x, gr.y) < 600
	var ed = main.entdecken
	var box: Control = ed._found_box
	root.size = gr
	p.touch.forced = 1
	main.explore.device = "touch"
	p.touren.beenden(false)
	p.sachen.menu(false)
	box.visible = false
	ed._found_t = 0.0
	p.hund._bar.set_meta("zu", true)
	await wait(0.8)
	_fund("test.a", "Die Höhle hinter dem Gumpifall")
	await wait(0.3)
	ok("%s: die Fund-Meldung ist da" % was, box.is_visible_in_tree())
	var lag := box.get_global_rect()
	var drauf: Array = p.touch.knoepfe.keys().filter(func(k): return (p.touch.knoepfe[k] as Control).get_global_rect().grow(-0.5).intersects(lag))
	ok("%s: sie liegt auf keinem runden Knopf %s und ist ganz im Bild %s" % [was, drauf, lag], drauf.is_empty() and root.get_visible_rect().encloses(lag))
	await _rucksack()
	await wait(0.2)
	ok("%s: Finger auf den Rucksack öffnet ihn" % was, p.sachen.menu_offen())
	if not p.sachen.menu_offen():
		print("    Rucksack ", p.touch.knoepfe["rucksack"].get_global_rect(), " Meldung ", lag, " unter dem Finger: ", root.gui_get_hovered_control())
	var tb: Button = p.sachen._menu_box.find_child("touren", true, false)
	(p.sachen._menu_scroll as ScrollContainer).ensure_control_visible(tb)
	await wait(0.1)
	await _finger(tb.get_global_rect().get_center())
	await wait(0.3)
	ok("%s: Finger auf «Tagestouren» öffnet die Seite" % was, p.sachen.seite == "touren")
	await _bild(nm + "_menue")
	var menue: Rect2 = p.sachen._menu.get_global_rect()
	ok("%s: keine Meldung auf dem Menü" % was, p.sachen.menu_offen() and not (box.is_visible_in_tree() and box.get_global_rect().intersects(menue)))
	# a tour exactly where the message was (else the first one)
	var ziel := Vector2.ZERO
	var welche := ""
	var sicht: Rect2 = (p.sachen._menu_scroll as Control).get_global_rect()
	for b in p.sachen._menu_box.find_children("tour_*", "Button", true, false):
		var br: Rect2 = b.get_global_rect().intersection(sicht)
		if br.size.y < 10.0:
			continue
		var s := br.intersection(lag)
		if welche == "" or (s.size.x > 4.0 and s.size.y > 4.0 and not lag.has_point(ziel)):
			ziel = s.get_center() if s.size.x > 4.0 and s.size.y > 4.0 else br.get_center()
			welche = str(b.name).trim_prefix("tour_")
	await _finger(ziel)
	await wait(0.3)
	ok("%s: Finger auf die Tour «%s»%s: sie beginnt" % [was, welche, " (dort lag die Meldung)" if lag.has_point(ziel) else ""],
			p.touren.aktiv == welche and not p.sachen.menu_offen())
	ok("%s: die Meldung kommt danach wieder" % was, await _bis(func(): return box.is_visible_in_tree(), 1.0) and "Gumpifall" in ed._found_l.text)
	await _bild(nm + "_danach")
	await wait(3.0)
	ok("%s: … und bleibt ihre Zeit" % was, box.is_visible_in_tree())
	ok("%s: … und geht dann von selbst" % was, await _bis(func(): return not box.visible, 4.0))
	# two finds while the menu is open
	await _rucksack()
	await wait(0.2)
	_fund("test.b", "Fund B")
	_fund("test.c", "Fund C")
	await wait(0.5)
	ok("%s: Funde bei offenem Menü: es bleibt frei" % was, p.sachen.menu_offen() and not box.visible)
	var zu: Button = p.sachen._menu_box.find_child("zu", true, false)
	(p.sachen._menu_scroll as ScrollContainer).ensure_control_visible(zu)      # (the list is still pulled down from before)
	await wait(0.1)
	await _finger(zu.get_global_rect().get_center())
	ok("%s: × zu: zuerst Fund B" % was, await _bis(func(): return box.visible and "Fund B" in ed._found_l.text, 1.0))
	ok("%s: danach Fund C" % was, await _bis(func(): return box.visible and "Fund C" in ed._found_l.text, 8.0))
	box.visible = false
	ed._found_t = 0.0
	for id in ["test.a", "test.b", "test.c"]:
		ed.forget(id)
	if handy:
		await wait(0.2)


func _run() -> void:
	await wait(2.0)
	RenderingServer.render_loop_enabled = false
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_hour(11.0)
	if main.mini_box != null:                                      # headless the window counts as minimized: out of the small box
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.ex_rucksack = {"pack": "50", "n": {"stirnlampe": 1, "kompass": 1, "taschenuhr": 1, "essen": 2, "wasser": 1}}
	main.set_scene("bergtal")
	await wait(3.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(1.0)
	p = main.explore.person
	for gr in GR:
		await _groesse(gr)
	if errs.is_empty():
		print("Fund-Menü-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Fund-Menü-Test: ", e)
	quit(0 if errs.is_empty() else 1)
