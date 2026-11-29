extends SceneTree
## Test «Anzeigen flackern» beim Frei erkunden (Fehler des Besitzers 29.11.2026, Sim 3.83.0) und die untere Menüleiste.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_flackern_test.gd" -- --no-update --no-tour
## Ursache war: zwei Stellen stellten jedes Bild gegensätzlich «visible» (toolbar.gd zeigte sich jedes Bild, der ruhige
## Bildschirm erkunden_ruhe.gd und der Handy-Modus versteckten; dazu versteckte der ruhige Bildschirm alle 0,25 s auch, was
## man selbst öffnet: Karte, Übersichtskarte, Bedienfeld). Prüft: 5 s mit offener Karte, Übersichtskarte und Bedienfeld, als
## Person und als Hund, keine wiederholten Wechsel; ein Klick auf die Karte kommt an; danach alles wie vorher; die Menüs der
## Leiste unten: Maus darüber = auf, Maus weg = innert 200 ms zu (auch nach einem Klick), Tippen = auf / zu, daneben = zu.
## Ende: «Erkunden-Flackern-Test OK» oder «SCRIPT ERROR: Erkunden-Flackern-Test: …».

var main
var errs := []
var n_ok := 0
var cnt := {}                        # node -> own visible changes


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	root.size = Vector2i(1600, 900)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _hook(n: Node) -> void:
	if n is CanvasItem and not n.has_meta("_flk"):
		var ci := n as CanvasItem
		ci.set_meta("_flk", ci.visible)
		ci.visibility_changed.connect(func():
			if is_instance_valid(ci) and ci.visible != bool(ci.get_meta("_flk")):
				ci.set_meta("_flk", ci.visible)
				cnt[ci] = int(cnt.get(ci, 0)) + 1)
	for k in n.get_children():
		_hook(k)


func _flackert(s: float, extra := []) -> Array:
	"""s seconds: which CanvasItems changed their own visible 3 times or more (= flicker); extra must stay visible"""
	cnt = {}
	_hook(root)
	var weg := []
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(s * 1000.0):
		await process_frame
		for e in extra:
			if is_instance_valid(e) and not (e as CanvasItem).is_visible_in_tree() and not weg.has(str(e.name)):
				weg.append(_wer(e))
	var out := []
	for n in cnt:
		if int(cnt[n]) >= 3 and is_instance_valid(n):
			out.append("%s×%d" % [_wer(n), cnt[n]])
	for w in weg:
		out.append(w + " weg")
	return out


func _wer(n: Node) -> String:
	"""a readable name: the node and its parents with their scripts"""
	var t := []
	var x := n
	while x != null and x != root and t.size() < 4:
		var sc = x.get_script()
		t.append("%s%s" % [x.get_class() if str(x.name).begins_with("@") else str(x.name), ("(" + str(sc.resource_path.get_file()) + ")") if sc != null and sc is Script and str(sc.resource_path) != "" else ""])
		x = x.get_parent()
	return "<".join(PackedStringArray(t))


func _maus(p: Vector2, button := false) -> void:
	var m := InputEventMouseMotion.new()
	m.position = p
	m.global_position = p
	m.relative = Vector2(3, 0)
	Input.parse_input_event(m)
	await process_frame
	if button:
		for pr in [true, false]:
			var b := InputEventMouseButton.new()
			b.position = p
			b.global_position = p
			b.button_index = MOUSE_BUTTON_LEFT
			b.pressed = pr
			Input.parse_input_event(b)
			await process_frame


func _tipp(p: Vector2) -> void:
	for pr in [true, false]:
		var t := InputEventScreenTouch.new()
		t.position = p
		t.pressed = pr
		Input.parse_input_event(t)
		await process_frame
	await process_frame


func _mitte(c: Control) -> Vector2:
	return c.get_global_rect().get_center()


func _offen_messen(was: String, ex) -> void:
	"""map, overview map and panel open: 5 s nothing flips, the click on the map arrives"""
	main.open_map()
	main.set_map(true)
	main.show_panel(true)
	await wait(0.6)
	var ru = ex.person.ruhe
	ok("%s: Karte offen und als selbst geöffnet gemerkt (%s)" % [was, ", ".join(PackedStringArray(ru.info()["frei"]))],
			main.karte.is_visible_in_tree() and "frei" in ru.info() and (ru.info()["frei"] as Array).size() >= 1)
	var fl: Array = await _flackert(5.0, [main.karte, main.minimap, main.ui_root])
	ok("%s: 5 s Karte, Übersichtskarte, Bedienfeld offen - nichts flackert, nichts verschwindet %s" % [was, fl], fl.is_empty())
	var klicks := [0]
	var cb := func(ev): if ev is InputEventMouseButton and ev.pressed: klicks[0] += 1
	main.karte.gui_input.connect(cb)
	main.karte.get_parent().move_child(main.karte, -1)
	await process_frame
	var p: Vector2 = main.karte.get_global_rect().position + Vector2(40, main.karte.size.y * 0.6)
	await _maus(p, true)
	await wait(0.1)
	main.karte.gui_input.disconnect(cb)
	ok("%s: Klick auf die Karte kommt an (%d)" % [was, klicks[0]], klicks[0] >= 1)
	main.karte.visible = false
	main.show_panel(false)
	await wait(0.4)


func _leiste() -> void:
	"""the menus of the dock at the bottom: mouse over = open, mouse gone = closed within 200 ms; tap = open / close"""
	var tb = main.toolbar
	ok("Leiste unten sichtbar", tb.is_visible_in_tree())
	var fl: Array = await _flackert(1.5, [tb])
	ok("Leiste unten: kein Flackern %s" % [fl], fl.is_empty())
	var gid := ""
	for d in tb.DOCK:
		if not (d[4] as Array).is_empty():
			gid = d[0]
			break
	var ib: Control = tb._items[gid]
	await _maus(Vector2(5, 5))
	await _maus(_mitte(ib))
	await wait(0.1)
	ok("Maus über «%s»: Menü auf" % gid, tb._sub.visible and tb._sub_for == gid)
	await _maus(_mitte(tb._sub))                          # into the menu: stays
	await wait(0.4)
	ok("Maus im Menü: bleibt offen", tb._sub.visible)
	var t0 := Time.get_ticks_msec()
	await _maus(Vector2(5, 5))
	while tb._sub.visible and Time.get_ticks_msec() - t0 < 1000:
		await process_frame
	var ms := Time.get_ticks_msec() - t0
	ok("Maus weg: Menü zu nach %d ms (≤ 200)" % ms, not tb._sub.visible and ms <= 200)
	await _maus(_mitte(ib), true)                         # a click gives the focus - it must not hold the menu
	await wait(0.1)
	ok("Klick: Menü offen", tb._sub.visible)
	t0 = Time.get_ticks_msec()
	await _maus(Vector2(5, 5))
	while tb._sub.visible and Time.get_ticks_msec() - t0 < 1000:
		await process_frame
	ms = Time.get_ticks_msec() - t0
	ok("nach einem Klick, Maus weg: zu nach %d ms (≤ 200), Knopf ohne Fokus" % ms, not tb._sub.visible and ms <= 200 and not ib.has_focus())
	# quickly over the whole bar: at the end nothing is open
	for k in tb._items:
		await _maus(_mitte(tb._items[k]))
	await _maus(Vector2(5, 5))
	await wait(0.25)
	ok("über die ganze Leiste gefahren, Maus weg: kein Menü offen", not tb._sub.visible)
	await _tipp(_mitte(ib))
	await wait(0.4)
	ok("Tippen: Menü auf (bleibt ohne Maus)", tb._sub.visible and tb._sub_for == gid)
	await _tipp(_mitte(ib))
	await wait(0.1)
	ok("nochmals tippen: zu", not tb._sub.visible)
	await _tipp(_mitte(ib))
	await wait(0.1)
	await _tipp(Vector2(800, 200))
	await wait(0.1)
	ok("Tippen daneben: zu", not tb._sub.visible)
	await _maus(Vector2(5, 5))
	await wait(0.2)


func _run() -> void:
	await wait(2.0)
	var mb = main.get("mini_box")
	if mb != null:                                        # (headless the window counts as minimized: mini.gd made it small)
		mb.auto = false
		if bool(mb.mini):
			mb.saved["size"] = Vector2i(1600, 900)
			mb.leave()
	root.size = Vector2i(1600, 900)
	await wait(0.5)
	main.eco_idle = false
	main.news_popup = false
	main.set_scene("camping")
	await wait(2.0)
	if main.news != null:
		main.news.visible = false
	var h = main.get("handy")
	ok("PC-Grösse, kein Handy-Modus (%s)" % [main.get_viewport().get_visible_rect().size], h == null or not bool(h.on))
	await _leiste()                                       # the dock without exploring
	var ex = main.explore
	var vorher := {}
	for n in [main.toolbar, main.minimap, main.ui_root]:
		vorher[n] = (n as CanvasItem).visible
	var map0: bool = main.map_on
	ex.frei_erkunden()
	await wait(1.0)
	var ru = ex.person.ruhe
	ok("ruhiger Bildschirm an (%d weg)" % int(ru.info()["versteckt"]), bool(ru.info()["an"]) and int(ru.info()["versteckt"]) >= 1)
	var fl: Array = await _flackert(2.0)
	ok("ruhig, als Person: nichts flackert %s" % [fl], fl.is_empty())
	ok("ruhig: Leiste unten weg (wie bisher)", not main.toolbar.is_visible_in_tree())
	await _offen_messen("Person", ex)
	ru.set_menu(true)                                     # «☰ Menü»: everything back - the dock works as always
	await wait(0.4)
	await _leiste()
	ru.set_menu(false)
	await wait(0.4)
	var hu = ex.person.get("hund")
	ok("Hund da", hu != null)
	if hu != null:
		hu.umschalten(true)
		await wait(1.2)
		ok("als Hund", hu.an())
		fl = await _flackert(2.0)
		ok("ruhig, als Hund: nichts flackert %s" % [fl], fl.is_empty())
		await _offen_messen("Hund", ex)
		hu.umschalten(false)
		await wait(0.4)
	main.set_map(map0)
	ex.set_on(false)
	await wait(0.6)
	var noch := []
	for n in vorher:
		if (n as CanvasItem).visible != bool(vorher[n]):
			noch.append(str(n.name))
	ok("Erkunden aus: alles wie vorher %s" % [noch], noch.is_empty() and not bool(ru.info()["an"]) if is_instance_valid(ru) else noch.is_empty())
	if h != null:                                         # phone mode: the dock does not fight handy.gd any more
		h.mode = "phone"
		await wait(1.0)
		fl = await _flackert(1.5)
		ok("Handy-Modus: nichts flackert %s" % [fl], fl.is_empty())
		ok("Handy-Modus: Leiste unten weg", not main.toolbar.visible)
		h.mode = "auto"
		await wait(0.6)
		ok("zurück am PC: Leiste unten da", main.toolbar.visible)
	if errs.is_empty():
		print("Erkunden-Flackern-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		push_error("Erkunden-Flackern-Test: " + "; ".join(PackedStringArray(errs)))
		print("SCRIPT ERROR: Erkunden-Flackern-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
