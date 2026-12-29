extends SceneTree
## Test «Knöpfe quer in zwei Spalten» beim Frei erkunden am Handy (Besitzer 25.12.2026): erkunden_touch.gd _layout / mitte().
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/frei_erkunden_quer_test.gd" -- --no-update --no-tour
## Quer 844 × 390, 740 × 360, 667 × 375, Camping und Bergtal: alle runden Knöpfe ganz im Bild, so gross wie vorher, und nichts
## überdeckt sich: Knöpfe, «☰ Menü», «Camp», Leiste oben, Auge, Uhr, Kompass, Tour-Zeile, Blinki und was er sagt, Hund-Leiste (zu und
## offen), Fund-Meldung, Hinweis, Meldung, Stick, Menü «Rucksack». Ein simulierter Finger auf den Rucksack-Knopf öffnet ihn.
## Hoch 390 × 844, iPad 820 × 1180, PC 1280 × 720: alles genau dort, wo es vorher war (VORHER, aufgenommen mit dab15994 vor dieser
## Änderung; neu aufnehmen: -- --stand). Mit --bilder <prefix> (unter Xvfb): Bilder dazu.
## Ende: «Erkunden-Quer-Test OK» oder «SCRIPT ERROR: Erkunden-Quer-Test: …».

const QUER := [Vector2i(844, 390), Vector2i(740, 360), Vector2i(667, 375)]
const GROESSEN := {"haltung": 72.0, "sprung": 56.16, "sitzen": 56.16, "liegen": 56.16, "ansicht": 56.16, "rucksack": 56.16}
const VORHER := {
	"1280x720": {"Auge": [515, 166, 250, 34], "Blinki": [16, 214, 46, 52], "Camp": [1174, 58, 96, 48], "Fund": [497, 567, 287, 57], "Hinweis": [491, 446, 298, 48], "Hund": [530, 676, 220, 34], "Knopf ansicht": [30, 266, 73, 73], "Knopf haltung": [20, 606, 94, 94], "Knopf liegen": [30, 351, 73, 73], "Knopf rucksack": [30, 181, 73, 73], "Knopf sitzen": [30, 436, 73, 73], "Knopf sprung": [30, 521, 73, 73], "Kompass": [460, 206, 360, 30], "Leiste oben": [320, 44, 640, 114], "Stick": [1110, 518, 150, 186], "Uhr": [756, 240, 56, 22], "☰ Menü": [1185, 8, 87, 44]},
	"390x844": {"Auge": [70, 109, 250, 34], "Blinki": [332, 111, 46, 52], "Camp": [23, 290, 96, 48], "Fund": [99, 338, 287, 57], "Hinweis": [46, 523, 298, 48], "Hund": [12, 262, 220, 34], "Knopf ansicht": [23, 422, 61, 61], "Knopf haltung": [15, 701, 78, 78], "Knopf liegen": [23, 492, 61, 61], "Knopf rucksack": [23, 352, 61, 61], "Knopf sitzen": [23, 561, 61, 61], "Knopf sprung": [23, 631, 61, 61], "Kompass": [65, 149, 300, 30], "Leiste oben": [64, 44, 320, 57], "Stick": [244, 632, 132, 132], "Uhr": [301, 183, 56, 22], "☰ Menü": [23, 242, 87, 44]},
	"820x1180": {"Auge": [285, 166, 250, 34], "Blinki": [16, 214, 46, 52], "Camp": [714, 58, 96, 48], "Fund": [267, 1027, 287, 57], "Hinweis": [261, 732, 298, 48], "Hund": [300, 1136, 220, 34], "Knopf ansicht": [34, 573, 87, 87], "Knopf haltung": [22, 975, 112, 112], "Knopf liegen": [34, 674, 87, 87], "Knopf rucksack": [34, 473, 87, 87], "Knopf sitzen": [34, 774, 87, 87], "Knopf sprung": [34, 875, 87, 87], "Kompass": [230, 206, 360, 30], "Leiste oben": [90, 44, 640, 114], "Stick": [650, 978, 150, 186], "Uhr": [526, 240, 56, 22], "☰ Menü": [725, 8, 87, 44]}}

var main
var errs := []
var n_ok := 0
var bilder := ""
var stand := false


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
	stand = "--stand" in a
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func _bild(nm: String) -> void:
	if bilder != "" and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(bilder + nm + ".png")


func _teile(p) -> Dictionary:
	"""the visible parts: name -> rectangle"""
	var g = main.handy.get("geh")
	var L := {"☰ Menü": p.ruhe.knopf, "Camp": p.camp.knopf, "Leiste oben": main.explore, "Auge": p.begleiter.auge, "Uhr": p.sachen._uhr,
			"Kompass": p.sachen._kompass, "Tour": p.sachen._tour_l, "Blinki": p.begleiter.blinki, "Blinki sagt": p.begleiter._bl_box,
			"Hund": p.hund._bar, "Fund": main.entdecken._found_box, "Hinweis": p.hinweise.knopf, "Meldung": p.sachen._msg,
			"Stick": g if g is Control and g.is_visible_in_tree() else main.rover_pad}
	for id in p.touch.knoepfe:
		L["Knopf " + str(id)] = p.touch.knoepfe[id]
	var out := {}
	for k in L:
		if (L[k] as Control).is_visible_in_tree():
			out[k] = (L[k] as Control).get_global_rect()
	return out


func _pruefen(p, was: String, soll: Array, ohne := []) -> void:
	"""everything visible is on the screen and nothing lies on something else"""
	var T := _teile(p)
	var fehlt := soll.filter(func(k): return not T.has(k))
	var vs := Rect2(Vector2.ZERO, root.get_visible_rect().size)
	var weg := []
	var drauf := []
	var K: Array = T.keys().filter(func(k): return not k in ohne)
	for i in range(K.size()):
		if not vs.encloses(T[K[i]]):
			weg.append("%s %s" % [K[i], T[K[i]]])
		for j in range(i + 1, K.size()):
			if (T[K[i]] as Rect2).grow(-0.5).intersects((T[K[j]] as Rect2).grow(-0.5)):
				drauf.append("%s/%s" % [K[i], K[j]])
	ok("%s: %d Teile da %s, alle im Bild %s, nichts überdeckt sich %s" % [was, K.size(), fehlt, weg, drauf], fehlt.is_empty() and weg.is_empty() and drauf.is_empty())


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


func _ruhe(p) -> void:
	"""the passing messages away, a fixed state"""
	p.sachen._msg.visible = false
	p.begleiter._bl_bis = -1.0
	main.entdecken._found_box.visible = false
	p.hinweise.art = ""
	p.hinweise._t = 60.0


func _quer(p, sz: String, gr: Vector2i) -> void:
	var was := "%s %d × %d" % [sz, gr.x, gr.y]
	var kn := ["Knopf haltung", "Knopf sprung", "Knopf sitzen", "Knopf liegen", "Knopf ansicht", "Knopf rucksack"]
	var immer := kn + ["☰ Menü", "Camp", "Leiste oben", "Auge", "Uhr", "Kompass", "Blinki", "Hund", "Stick"]
	_ruhe(p)
	await wait(0.4)
	var gross: Array = GROESSEN.keys().filter(func(id): return absf(p.touch.knoepfe[id].size.x - float(GROESSEN[id])) > 0.1)
	ok("%s: kein Knopf kleiner oder grösser als vorher %s" % [was, gross], gross.is_empty())
	await _pruefen(p, was, immer)
	# a find on a day tour, the longest hint, a message
	if sz == "bergtal":
		p.touren.starten("see")
	p.sachen.sag("Fund 1 von 2: Die Höhle hinter dem Gumpifall", 30.0)
	p.hinweise.art = "seil_fehlt"
	main.entdecken.register("test.fund", {"title": "Die Höhle hinter dem Gumpifall", "position": Vector3(0, 1, -300), "radius": 1.0})
	main.entdecken.mark_found("test.fund")
	await wait(0.6)
	await _pruefen(p, was + ", Fund und Hinweis", immer + ["Fund", "Hinweis", "Meldung"] + (["Tour"] if sz == "bergtal" else []))
	await _bild("%s_%dx%d_fund" % [sz, gr.x, gr.y])
	main.entdecken._found_box.visible = false
	main.entdecken.forget("test.fund")
	p.begleiter.sag("Hallo! Ich komme mit. Duck dich (C), dann sieht MoveEye dich schlechter.", 30.0)
	await wait(0.4)
	await _pruefen(p, was + ", Blinki sagt etwas", immer + ["Blinki sagt", "Hinweis"])
	await _bild("%s_%dx%d_blinki" % [sz, gr.x, gr.y])
	p.touren.beenden(false)
	_ruhe(p)
	await wait(0.3)
	# the finger on the backpack
	await _finger(p.touch.knoepfe["rucksack"].get_global_rect().get_center())
	await wait(0.4)
	ok("%s: Finger auf den Rucksack-Knopf öffnet den Rucksack" % was, p.sachen.menu_offen())
	var r: Rect2 = p.sachen._menu.get_global_rect()
	var T := _teile(p)
	var drauf: Array = (kn + ["☰ Menü", "Camp", "Stick", "Hund", "Blinki"]).filter(func(k): return T.has(k) and (T[k] as Rect2).intersects(r))
	var zu: Rect2 = p.sachen._menu_box.find_child("zu", true, false).get_global_rect()
	ok("%s: Menü «Rucksack» im Bild, mit ×, überdeckt keinen Knopf %s %s" % [was, drauf, r], drauf.is_empty()
			and Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(r) and r.encloses(zu))
	await _bild("%s_%dx%d_rucksack" % [sz, gr.x, gr.y])
	await _finger(zu.get_center())
	await wait(0.3)
	ok("%s: Finger auf × schliesst ihn" % was, not p.sachen.menu_offen())
	# the dog is steered: its bar with all buttons
	p.hund.umschalten(true)
	p.hund._bar.set_meta("zu", false)
	await wait(0.6)
	_ruhe(p)
	await wait(0.3)
	var H := _teile(p)
	var hd: Array = (kn + ["☰ Menü", "Camp", "Stick", "Blinki", "Auge", "Uhr", "Kompass"]).filter(func(k): return H.has(k) and H.has("Hund") and (H[k] as Rect2).intersects(H["Hund"]))
	ok("%s: Hund-Leiste offen %s: überdeckt keinen Knopf und nicht den Stick %s" % [was, H.get("Hund"), hd], H.has("Hund") and hd.is_empty()
			and Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(H["Hund"]))
	await _bild("%s_%dx%d_hund" % [sz, gr.x, gr.y])
	p.hund.umschalten(false)
	p.hund._bar.set_meta("zu", true)
	await wait(0.3)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_hour(11.0)
	if main.mini_box != null:                                      # headless the window counts as minimized: out of the small box
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.ex_rucksack = {"pack": "50", "n": {"stirnlampe": 1, "kompass": 1, "taschenuhr": 1, "essen": 2, "wasser": 1}}
	var neu := {}
	for sz in ["camping", "bergtal"]:
		main.set_scene(sz)
		await wait(3.0)
		if main.news != null and main.news.visible:
			main.news.close(false)
		main._control({"action": "spielbereich", "do": "frei"})
		await wait(1.0)
		var p = main.explore.person
		p.touch.forced = 1
		main.explore.device = "touch"
		p.hund._bar.set_meta("zu", true)
		ok("%s: Frei erkunden" % sz, main.explore.person_on())
		if not stand:
			for gr in QUER:
				root.size = gr
				await wait(0.5)
				await _quer(p, sz, gr)
		if sz == "camping":
			main.set_stil("classic")                                 # VORHER sind die Werte von «Klassisch» (ab Werk «Liste», Nr. sim-61)
			for gr in [Vector2i(390, 844), Vector2i(820, 1180), Vector2i(1280, 720)]:
				root.size = gr
				_ruhe(p)
				await wait(0.8)
				_ruhe(p)
				p.hinweise.art = "seil_fehlt"
				main.entdecken.register("test.fund", {"title": "Der Tuffwasserfall", "position": Vector3(0, 1, -300), "radius": 1.0})
				main.entdecken.mark_found("test.fund")
				await wait(0.4)
				var key := "%dx%d" % [gr.x, gr.y]
				var T := _teile(p)
				var J := {}
				for k in T:
					var r: Rect2 = T[k]
					J[k] = [int(round(r.position.x)), int(round(r.position.y)), int(round(r.size.x)), int(round(r.size.y))]
				neu[key] = J
				if not stand:
					var ab := []
					for k in (VORHER[key] as Dictionary).keys() + J.keys():
						var a = VORHER[key].get(k)
						if a == null or J.get(k) == null or range(4).any(func(i): return absi(int(a[i]) - int(J[k][i])) > 1):
							ab.append("%s %s → %s" % [k, a, J.get(k)])
					ok("%s: alles genau wie vorher (%d Teile) %s" % [key, J.size(), ab], ab.is_empty() and J.size() >= 14)
				await _bild("gross_" + key)
				main.entdecken._found_box.visible = false
				main.entdecken.forget("test.fund")
			main.set_stil("apple")
		if stand:
			break
		main.explore.set_on(false)
		await wait(0.5)
	if stand:
		print("STAND ", JSON.stringify(neu))
	if errs.is_empty():
		print("Erkunden-Quer-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Erkunden-Quer-Test: ", e)
	quit(0 if errs.is_empty() else 1)
