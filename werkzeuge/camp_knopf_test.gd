extends SceneTree
## Test «Camp»-Knopf mit gezeichnetem Zelt (Besitzer 25.12.2026: «Das Zelt wird als Linien-Symbol gezeichnet, wie bei den anderen
## runden Knöpfen»): erkunden_camp.gd _zelt_malen, erkunden_touch.gd «zelt».
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/camp_knopf_test.gd" -- --no-update --no-tour
## Kein Emoji im Text (auf dem Simulator-PC war es ein leeres Kästchen); Grösse und Lage wie vorher (VORHER, aufgenommen mit
## f890a415) am Handy hoch / quer, iPad, PC und in allen Sprachen; Antippen öffnet das Camp. Mit einem Bildschirm (xvfb, HP) dazu: das
## Zelt zeichnet wirklich etwas (Punkte zählen, ohne Schrift); --aus <prefix>: Bilder.
## Ende: «Camp-Knopf-Test OK» oder «SCRIPT ERROR: Camp-Knopf-Test: …».

const T = preload("res://scripts/i18n.gd")
const VORHER := {"390x844": [23, 290, 96, 48], "844x390": [738, 58, 96, 48], "820x1180": [714, 58, 96, 48], "1280x720": [1174, 58, 96, 48]}
const BREITE := {"de": 96, "fr": 96, "it": 103, "rm": 96, "en": 96}

var main
var errs := []
var n_ok := 0
var aus := ""


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.find("--aus") >= 0:
		aus = a[a.find("--aus") + 1]
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func _fremd(s: String) -> Array:
	"""characters that are no plain letters (emoji, pictographs)"""
	var out := []
	for i in range(s.length()):
		if s.unicode_at(i) > 0x2000:
			out.append("U+%X" % s.unicode_at(i))
	return out


func _punkte(p, k: Button) -> void:
	"""the button alone on black, without its word: what is left inside the ring is the tent"""
	p.camp.set_process(false)
	var vp := SubViewport.new()
	vp.size = Vector2i(k.size)
	vp.add_to_group("ruhe_bleibt")                                 # (the quiet screen would hide what is in it)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var bg := ColorRect.new()
	bg.color = Color.BLACK
	bg.size = k.size
	vp.add_child(bg)
	var eltern := k.get_parent()
	k.reparent(vp, false)
	k.position = Vector2.ZERO
	for st in ["font_color", "font_outline_color"]:
		k.add_theme_color_override(st, Color(0, 0, 0, 0))
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	var n := 0
	var x0 := 999
	var x1 := -1
	for y in range(11, img.get_height() - 11):
		for x in range(12, img.get_width() - 12):
			if img.get_pixel(x, y).get_luminance() > 0.4:
				n += 1
				x0 = mini(x0, x)
				x1 = maxi(x1, x)
	ok("das Zelt zeichnet etwas: %d helle Punkte, x %d … %d, links vom Wort" % [n, x0, x1], n > 60 and n < 400 and x1 < 38 and x1 - x0 > 12)
	if aus != "":
		img.resize(img.get_width() * 6, img.get_height() * 6, Image.INTERPOLATE_NEAREST)
		img.save_png(aus + "nur_zelt.png")
	k.reparent(eltern, false)
	k.remove_theme_color_override("font_color")
	k.remove_theme_color_override("font_outline_color")
	preload("res://scripts/erkunden_ruhe.gd").pille(k)
	p.camp.set_process(true)
	vp.queue_free()


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.set_hour(11.0)
	if main.mini_box != null:                                      # headless the window counts as minimized: out of the small box
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.set_scene("camping")
	await wait(3.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(1.0)
	var p = main.explore.person
	p.touch.forced = 1
	main.explore.device = "touch"
	var k: Button = p.camp.knopf
	for gr in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(820, 1180), Vector2i(1280, 720)]:
		root.size = gr
		await wait(0.7)
		var key := "%dx%d" % [gr.x, gr.y]
		var r := k.get_global_rect()
		var ist := [int(round(r.position.x)), int(round(r.position.y)), int(round(r.size.x)), int(round(r.size.y))]
		ok("%s: Knopf sichtbar, Grösse und Lage wie vorher %s" % [key, ist], k.is_visible_in_tree()
				and range(4).all(func(i): return absi(int(ist[i]) - int(VORHER[key][i])) <= 1))
		ok("%s: kein Emoji im Text «%s» %s" % [key, k.text, _fremd(k.text)], k.text != "" and _fremd(k.text).is_empty())
		if aus != "":
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(aus + key + ".png")
	var alt: String = T.lang()
	for l in BREITE:
		T.set_lang(l)
		await wait(0.3)
		ok("%s: «%s» %d px breit wie vorher, kein Emoji" % [l, k.text, int(round(k.size.x))], absf(k.size.x - float(BREITE[l])) <= 1.0 and _fremd(k.text).is_empty())
	T.set_lang(alt)
	await wait(0.3)
	if DisplayServer.get_name() != "headless":
		await _punkte(p, k)
		await wait(0.3)
	k.pressed.emit()
	await wait(0.3)
	ok("Antippen öffnet das Camp", p.camp._panel.is_visible_in_tree())
	if errs.is_empty():
		print("Camp-Knopf-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Camp-Knopf-Test: ", e)
	quit(0 if errs.is_empty() else 1)
