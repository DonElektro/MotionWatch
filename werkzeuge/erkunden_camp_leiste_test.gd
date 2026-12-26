extends SceneTree
## Test «Leiste beim Camp-Aufstellen» am Handy (sim-34): erkunden_camp.gd _layout.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/erkunden_camp_leiste_test.gd" -- --no-update --no-tour
## Der echte Weg mit dem Finger: «Camp» → «Einmannzelt» → ⟲ ⟳ → «Abbrechen», nochmals → «Aufstellen». 360 × 640, 390 × 844, 667 × 375,
## 844 × 390 (zwei Reihen) und 1280 × 800 (eine Reihe, wie bisher): alle vier Knöpfe da, ab 44 × 44, ganz im Bild; die Leiste liegt
## auf keinem Knopf, nicht auf dem Stick und auf keinem Text - auch mit Warnungen, mit der offenen Hund-Leiste, mit einem
## Fund, wenn Blinki etwas sagt, und in allen fünf Sprachen. Nach dem Aufstellen ist die Hund-Leiste wieder offen.
## CI: --fixed-fps 30
## Mit --bilder <prefix> (unter Xvfb): Bilder dazu. Ende: «Camp-Leiste-Test OK» oder «SCRIPT ERROR: Camp-Leiste-Test: …».

const T = preload("res://scripts/i18n.gd")
const GR := [Vector2i(360, 640), Vector2i(390, 844), Vector2i(667, 375), Vector2i(844, 390), Vector2i(1280, 800)]
const WARN := {"bach_m": 5.0, "steinschlag": 0.6}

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


func _teile() -> Dictionary:
	"""what the bar must not cover: name -> rectangle"""
	var g = main.handy.get("geh")
	var L := {"☰ Menü": p.ruhe.knopf, "Camp": p.camp.knopf, "Leiste oben": main.explore, "Auge": p.begleiter.auge, "Uhr": p.sachen._uhr,
			"Kompass": p.sachen._kompass, "Meldung": p.sachen._msg, "Blinki": p.begleiter.blinki, "Blinki sagt": p.begleiter._bl_box, "Hund": p.hund._bar,
			"Fund": main.entdecken._found_box, "Hinweis": p.hinweise.knopf,
			"Stick": g if g is Control and g.is_visible_in_tree() else main.rover_pad}
	for id in p.touch.knoepfe:
		L["Knopf " + str(id)] = p.touch.knoepfe[id]
	var out := {}
	for k in L:
		if (L[k] as Control).is_visible_in_tree():
			out[k] = (L[k] as Control).get_global_rect()
	return out


func _knopf(nm: String) -> Button:
	return p.camp._leiste.find_child(nm, true, false)


func _pruefen(was: String, handy: bool) -> void:
	var vs := Rect2(Vector2.ZERO, root.get_visible_rect().size)
	var r: Rect2 = p.camp._leiste.get_global_rect()
	var schlecht := []
	var reihen := {}
	for nm in ["links", "rechts", "auf", "weg"]:
		var b := _knopf(nm)
		if b == null or not b.is_visible_in_tree():
			schlecht.append("%s fehlt" % nm)
			continue
		var br := b.get_global_rect()
		reihen[int(round(br.position.y / 20.0))] = true
		if br.size.x < 44.0 or br.size.y < 44.0:
			schlecht.append("%s nur %s" % [nm, br.size])
		if not vs.encloses(br) or not r.grow(0.5).encloses(br):
			schlecht.append("%s ausserhalb %s" % [nm, br])
	ok("%s: vier Knöpfe ab 44 × 44, ganz im Bild %s" % [was, schlecht], schlecht.is_empty() and vs.encloses(r))
	ok("%s: %d Reihe(n)" % [was, reihen.size()], reihen.size() == (2 if handy else 1))
	var te := _teile()
	var drauf: Array = te.keys().filter(func(k): return (te[k] as Rect2).grow(-0.5).intersects(r))
	var ro: ScrollContainer = p.camp.get("_leiste_rolle")
	if ro != null and ro.visible:
		ok("%s: Warnungen: %d px sichtbar, ganz zu ziehen (%d)" % [was, ro.size.y, ro.get_v_scroll_bar().max_value], ro.size.y >= 17.0
				and ro.get_v_scroll_bar().max_value >= p.camp._leiste_hinweis.get_combined_minimum_size().y - 1.0)
	ok("%s: Leiste %s liegt auf nichts %s" % [was, r, drauf.map(func(k): return "%s %s" % [k, te[k]])], drauf.is_empty())


func _anfangen(was: String) -> void:
	"""with the finger: «Camp», then «Einmannzelt»"""
	await _finger(p.camp.knopf.get_global_rect().get_center())
	await wait(0.4)
	var kn: Button = null
	for b in p.camp._box.find_children("*", "Button", true, false):
		if T.t("Einmannzelt") in (b as Button).text and not (b as Button).disabled:
			kn = b
	ok("%s: «Camp» öffnet das Menü mit «Einmannzelt»" % was, p.camp._panel.is_visible_in_tree() and kn != null)
	if kn == null:
		return
	(p.camp._panel.get_node("scroll") as ScrollContainer).ensure_control_visible(kn)
	await wait(0.2)
	await _finger(kn.get_global_rect().get_center())
	await wait(0.6)
	ok("%s: die Leiste ist da" % was, p.camp.vorschau == "einmannzelt" and p.camp._leiste.is_visible_in_tree())


func _groesse(gr: Vector2i) -> void:
	var was := "%d × %d" % [gr.x, gr.y]
	var nm := "%dx%d" % [gr.x, gr.y]
	var handy := mini(gr.x, gr.y) < 600
	root.size = gr
	p.touch.forced = 1 if handy else 0
	main.explore.device = "touch" if handy else "keyboard"
	p.hund._bar.set_meta("zu", true)
	p.figur.setzen(Vector3(0, 0, 60), 0.0)
	main.set_meta("erkunden_camp_umgebung", {"bach_m": INF, "steinschlag": 0.0, "wildruhezone": {}})
	await wait(0.8)
	await _anfangen(was)
	if p.camp.vorschau == "":
		return
	_pruefen(was, handy)
	await _bild(nm)
	var d0: float = p.camp.dreh
	await _finger(_knopf("rechts").get_global_rect().get_center())
	var d1: float = p.camp.dreh
	await _finger(_knopf("links").get_global_rect().get_center())
	ok("%s: ⟳ und ⟲ drehen" % was, d1 > d0 + 0.1 and absf(p.camp.dreh - d0) < 0.01)
	if handy and gr.x > gr.y:
		var h0 := str(p.haltung)
		await _finger(p.touch.knoepfe["haltung"].get_global_rect().get_center())
		ok("%s: der Knopf «Haltung» geht auch jetzt" % was, str(p.haltung) != h0)
		p.set_haltung("stehen") if p.has_method("set_haltung") else null
	# warnings, the bar of the dog open, a find, Blinki talking - in every language
	main.set_meta("erkunden_camp_umgebung", WARN)
	p.hund.umschalten(true)
	p.hund.umschalten(false)
	p.hund._bar.set_meta("zu", false)
	p.hinweise.art = "seil_fehlt"
	var alt: String = T.lang()
	for l in ["de", "fr", "it", "rm", "en"]:
		T.set_lang(l)
		main.entdecken.register("test.fund", {"title": "Die Höhle hinter dem Gumpifall", "position": Vector3(0, 1, -300), "radius": 1.0})
		main.entdecken.mark_found("test.fund")
		p.begleiter.sag("Hallo! Ich komme mit. Duck dich (C), dann sieht MoveEye dich schlechter.", 30.0)
		await wait(0.6)
		_pruefen("%s %s, Warnungen, Hund-Leiste, Fund, Blinki" % [was, l], handy)
		if l == "de":
			await _bild(nm + "_voll")
		main.entdecken.forget("test.fund")
	T.set_lang(alt)
	p.begleiter._bl_bis = -1.0
	await wait(0.3)
	await _finger(_knopf("weg").get_global_rect().get_center())
	await wait(0.4)
	ok("%s: «Abbrechen» schliesst" % was, p.camp.vorschau == "" and not p.camp._leiste.visible)
	ok("%s: Hund-Leiste danach wieder offen" % was, p.hund._bar.is_visible_in_tree() and p.hund._knoepfe.values().filter(func(b): return b.visible).size() > 2)
	p.hund._bar.set_meta("zu", true)
	main.entdecken._found_box.visible = false
	main.set_meta("erkunden_camp_umgebung", {"bach_m": INF, "steinschlag": 0.0, "wildruhezone": {}})
	await wait(0.3)
	await _anfangen(was + ", nochmals")
	if not bool(p.camp.platz.get("ok", false)):
		print("    Platz: ", p.camp.platz)
	await _finger(_knopf("auf").get_global_rect().get_center())
	await wait(0.3)
	ok("%s: «Aufstellen» stellt das Zelt auf" % was, p.camp.vorschau == "" and (not p.camp.bau.is_empty() or p.camp.hat("einmannzelt")))
	p.camp.bau_fertig()
	p.camp.einpacken("*")
	await wait(0.2)


func _run() -> void:
	await wait(2.0)
	RenderingServer.render_loop_enabled = false
	main.eco_idle = false
	main.weather = "clear"
	main.set_hour(11.0)
	if main.mini_box != null:                                      # headless the window counts as minimized: out of the small box
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.ex_rucksack = {"pack": "70", "n": {"einmannzelt": 1, "isomatte": 1, "sommerschlafsack": 1, "kompass": 1, "taschenuhr": 1}}
	main.set_scene("camping")
	await wait(3.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	main.clear_obstacles()
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(1.0)
	p = main.explore.person
	for gr in GR:
		await _groesse(gr)
	if errs.is_empty():
		print("Camp-Leiste-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Camp-Leiste-Test: ", e)
	quit(0 if errs.is_empty() else 1)
