extends SceneTree
## Test «Bild für MoveEye ohne Bedienfeld» (Nr. sim-75): mit view.jpg?dock=1 darf keine Fläche aus dem Fenster kopiert werden, die das
## Bedienfeld trifft (padview.gd overlay_rects). Das Bedienfeld ist offen, mit und ohne Farbstimmung über der 3D-Ansicht, in mehreren Szenen.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/padview_bild_test.gd" -- --no-update --no-tour
## Ende: «Padview-Bild-Test OK» oder «SCRIPT ERROR: Padview-Bild-Test: …» (Exit-Code 0 / 1).

var main
var errs := []


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_lauf.call_deferred()


func ok(name: String, gut: bool, info = "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if gut else "  (%s)" % str(info)))
	if not gut:
		errs.append(name)


func warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _treffer() -> Array:
	"""the copied rectangles that touch the panel by more than its shadow"""
	var feld: Rect2 = main.ui_root.get_global_rect().grow(-20.0)
	return main.padview.overlay_rects().filter(func(r): return (r as Rect2).intersects(feld))


func _lauf() -> void:
	await warte(1.0)
	main.news_popup = false
	main.eco_idle = false
	root.size = Vector2i(1366, 768)
	var bis := Time.get_ticks_msec() + 40000
	while Time.get_ticks_msec() < bis and not (main.get("gamen") != null and main.gamen._bereit):
		await process_frame
	await warte(6.0)                                       # der Startvorhang ist weg
	if main.news != null and main.news.visible:
		main.news.close(false)
	for n in main.get_children():                          # ohne Bildschirm gilt das Fenster als minimiert: das Kästchen (mini.gd) weg
		var s = n.get_script()
		if s != null and s.resource_path.get_file() == "mini.gd":
			n.leave()
			n.set_process(false)
			n.visible = false
	main.show_panel(true)
	for sz in ["camping", "bergtal"]:
		main.set_scene(sz)
		await warte(5.0)
		main.padview.dock_t = main.now()
		ok(sz + ": Bedienfeld offen, Bild wird zusammengesetzt", main.ui_root.is_visible_in_tree() and main.padview.dock_compose())
		var tr := _treffer()
		ok(sz + ": nichts vom Bedienfeld im Bild", tr.is_empty(), tr)
		var teile := {"Leiste unten": main.toolbar, "kleine Karte": main.minimap, "Gerät (LED und Tasten)": main.statusled.tile, "Hinweis der Leiste": main.toolbar._hint}
		for n in teile:                                    # (Nr. sim-79) offen am Fenster, nicht im Bild
			var c: Control = teile[n]
			var war := c.visible
			c.visible = true
			if c.size.x < 20.0 or c.size.y < 20.0:
				c.size = Vector2(120, 60)
			await process_frame
			c.visible = true
			var mitte := c.get_global_rect().get_center()
			ok("%s: «%s» ist nicht im Bild" % [sz, n], c.is_visible_in_tree() and not main.padview.overlay_rects().any(func(r): return (r as Rect2).has_point(mitte)), [c.get_global_rect(), c.is_visible_in_tree(), main.padview.overlay_rects()])
			c.visible = war
	var l := CanvasLayer.new()                             # Farbstimmung nachgestellt: Fläche über das ganze Fenster unter den Knöpfen
	l.layer = -50
	var c := ColorRect.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(c)
	main.add_child(l)
	await warte(1.3)
	ok("eine Ebene unter den Knöpfen zählt nicht als Fenster", _treffer().is_empty(), _treffer())
	l.queue_free()
	var kl := CanvasLayer.new()                            # eine Karte einer Geschichte (eigene Ebene) bleibt, ein Hinweis-Kästchen daneben nicht
	kl.layer = 60
	main.add_child(kl)
	var karte := Panel.new()
	karte.position = Vector2(200, 200)
	karte.size = Vector2(300, 160)
	kl.add_child(karte)
	var hin := Panel.new()
	hin.position = Vector2(200, 420)
	hin.size = Vector2(200, 60)
	hin.set_meta("nur_fenster", true)
	kl.add_child(hin)
	await warte(1.3)
	var re: Array = main.padview.overlay_rects()
	ok("eine Karte bleibt im Bild", re.any(func(r): return (r as Rect2).encloses(karte.get_global_rect())), re)
	ok("ein Hinweis-Kästchen nicht", not re.any(func(r): return (r as Rect2).has_point(hin.get_global_rect().get_center())), re)
	kl.queue_free()
	if errs.is_empty():
		print("Padview-Bild-Test OK")
	else:
		push_error("Padview-Bild-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
