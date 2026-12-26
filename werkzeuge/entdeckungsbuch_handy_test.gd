extends SceneTree
## Test «Entdeckungsbuch am Handy» (sim-34): entdecken.gd open_book / _book_w / _book_hoehe.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/entdeckungsbuch_handy_test.gd" -- --no-update --no-tour
## Der echte Weg mit dem Finger: «Spielen» → «Entdeckungsbuch» → ×. 360 × 640, 390 × 844, 640 × 360, 667 × 375, 844 × 390 in allen fünf
## Sprachen: das Buch passt, ohne verkleinert zu werden, nichts ragt hinaus, × mindestens 44 × 44, alle Einträge, Abzeichen und
## Knöpfe sind da, die Liste lässt sich bis unten ziehen. Beim Drehen passt es sich an. 1280 × 800: zwei Spalten, so breit wie bisher.
## CI: --fixed-fps 30
## Mit --bilder <prefix> (unter Xvfb): Bilder dazu. Ende: «Buch-Handy-Test OK» oder «SCRIPT ERROR: Buch-Handy-Test: …».

const T = preload("res://scripts/i18n.gd")
const GR := [Vector2i(360, 640), Vector2i(390, 844), Vector2i(640, 360), Vector2i(667, 375), Vector2i(844, 390), Vector2i(1280, 800)]

var main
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


func _pruefen(was: String, breit: bool) -> void:
	var ed = main.entdecken
	var w: Control = main.mehr.win
	var h = main.get("handy")
	var raum: Rect2 = h.free_rect() if h != null and h.on else root.get_visible_rect()
	var r := Rect2(w.global_position, w.size * w.scale)
	ok("%s: passt unverkleinert (Massstab %.2f) %s in %s" % [was, w.scale.x, r, raum.size], w.scale.x > 0.999 and raum.grow(0.5).encloses(r))
	var raus := []
	var sc: ScrollContainer = ed._book_list.get_parent()
	for c in w.find_children("*", "Control", true, false):
		if not (c as Control).is_visible_in_tree() or c is ScrollBar:
			continue
		var cr: Rect2 = (c as Control).get_global_rect()
		if cr.position.x < r.position.x - 0.5 or cr.end.x > r.end.x + 0.5:
			raus.append("%s %s" % [c.get_class(), cr])
		elif not sc.is_ancestor_of(c) and not r.grow(0.5).encloses(cr):
			raus.append("%s %s" % [c.get_class(), cr])
	ok("%s: nichts ragt hinaus %s" % [was, raus.slice(0, 3)], raus.is_empty())
	var x := _zu(w)
	ok("%s: × sichtbar, %s" % [was, x.get_global_rect() if x != null else "fehlt"], x != null and x.is_visible_in_tree()
			and raum.encloses(x.get_global_rect()) and x.size.x * w.scale.x >= (29.9 if breit else 43.9) and x.size.y * w.scale.y >= (29.9 if breit else 43.9))
	var gitter: Array = ed._book_list.get_children().filter(func(c): return c is GridContainer and not c.is_queued_for_deletion())
	var n_ab: int = main.spielbereich.badges().size()
	var zahl: Array = gitter.map(func(g): return g.get_child_count())
	ok("%s: alle %d Abzeichen und %d Einträge da %s" % [was, n_ab, ed.list().size(), zahl], zahl == [n_ab, ed.list().size()])
	var kn: Array = w.find_children("*", "Button", true, false).map(func(b): return (b as Button).text)
	ok("%s: beide Knöpfe unten da" % was, T.t("Blinki-Hinweis jetzt") in kn and T.t("Schliessen") in kn)
	ok("%s: Liste %d hoch, ganz zu ziehen" % [was, sc.size.y], sc.size.y >= 80.0 and sc.get_v_scroll_bar().max_value >= ed._book_list.size.y - 1.0)
	if breit:
		ok("%s: zwei Spalten, 582 breit wie bisher (%d, %d)" % [was, gitter[1].columns, sc.size.x], gitter.size() == 2 and gitter[1].columns == 2 and absf(sc.size.x - 582.0) < 1.0)


func _zu(w: Control) -> Button:
	for b in w.find_children("*", "Button", true, false):
		if (b as Button).text == "" and "chliess" in (b as Button).tooltip_text:
			return b
	return null


func _oeffnen(was: String) -> void:
	main.spielbereich.open()
	await wait(0.6)
	var kn: Button = null
	for b in main.mehr.win.find_children("*", "Button", true, false):
		if (b as Button).text == T.t("Entdeckungsbuch"):
			kn = b
	await _finger(kn.get_global_transform() * (kn.size * 0.5))
	await wait(0.6)
	ok("%s: Finger auf «Entdeckungsbuch» öffnet es" % was, main.entdecken.book_open())
	if not main.entdecken.book_open():
		print("    Knopf ", kn.get_global_rect() if is_instance_valid(kn) else "weg", " Fenster ", main.mehr.win_id, " unter dem Finger: ", root.gui_get_hovered_control())
		await _bild("nicht_offen_" + was.replace(" ", "_"))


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
	main.set_scene("bergtal")                                      # the longest list, long names
	await wait(3.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	var ed = main.entdecken
	var L: Array = ed.list()
	for i in range(0, L.size(), 2):
		ed.mark_found(str(L[i].id))
	await wait(1.0)
	ed._found_box.visible = false
	ed._found_t = 0.0
	var alt: String = T.lang()
	for gr in GR:
		root.size = gr
		await wait(0.8)
		for l in ["de", "fr", "it", "rm", "en"]:
			T.set_lang(l)
			await wait(0.1)
			var was := "%d × %d %s" % [gr.x, gr.y, l]
			await _oeffnen(was)
			if not ed.book_open():
				continue
			_pruefen(was, gr.x == 1280)
			if l in ["de", "rm"]:
				await _bild("%dx%d_%s" % [gr.x, gr.y, l])
			if l == "de":
				var sc: ScrollContainer = ed._book_list.get_parent()
				sc.scroll_vertical = 320
				await wait(0.1)
				await _bild("%dx%d_unten" % [gr.x, gr.y])
			var x := _zu(main.mehr.win)
			await _finger(x.get_global_transform() * (x.size * 0.5))
			await wait(0.2)
			ok("%s: Finger auf × schliesst" % was, not ed.book_open())
	T.set_lang(alt)
	# turning the phone while it is open
	root.size = Vector2i(390, 844)
	await wait(0.6)
	await _oeffnen("Drehen")
	for gr in ([Vector2i(844, 390), Vector2i(360, 640)] if ed.book_open() else []):
		root.size = gr
		await wait(0.8)
		ok("nach dem Drehen auf %s noch offen" % gr, ed.book_open())
		_pruefen("gedreht %d × %d" % [gr.x, gr.y], false)
	if errs.is_empty():
		print("Buch-Handy-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Buch-Handy-Test: ", e)
	quit(0 if errs.is_empty() else 1)
