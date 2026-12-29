extends SceneTree
## Nr. sim-64 und sim-65, Schalter «Tablet» (scripts/tablet.gd): grösser, breiter Balken, hohe Zeilen, Wischen über Fläche, Knopf und Regler,
## aus = alles genau wie vorher in jedem Stil; Ansicht «Tablet-PC» von selbst, beim Schreiben nie die Handy-Ansicht.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/tablet_test.gd" -- --no-update --no-tour
## Ende: «Tablet-Test OK» oder «SCRIPT ERROR: Tablet-Test: …». Bilder (xvfb-run, --rendering-driver opengl3): TABLET_BILD=<ordner>.
## CI: --fixed-fps 60

const UI := preload("res://scripts/ui_style.gd")

var main
var errs := []
var n_ok := 0
var bild := ""


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func wait(s: float) -> void:
	await create_timer(s).timeout


func _initialize() -> void:
	bild = OS.get_environment("TABLET_BILD")
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"mine_mig": true, "last_scene": "camping", "news_popup": false, "start_wahl": "testen", "ruhig_start_werk": 1, "ui_stil": "apple", "pad_inv_y_werk": 1}))
	f.close()
	root.size = Vector2i(1366, 768)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(bild)
	await wait(0.4)
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await process_frame
	root.get_texture().get_image().save_png(bild.path_join(name + ".png"))
	RenderingServer.render_loop_enabled = false


func maus(p: Vector2, art: String, vorher := Vector2.ZERO) -> void:
	"""ein Finger, wie ihn Linux schickt (als linke Maustaste)"""
	var e: InputEventMouse
	if art == "zieh":
		e = InputEventMouseMotion.new()
		e.relative = p - vorher
		e.velocity = (p - vorher) * 60.0
		e.button_mask = MOUSE_BUTTON_MASK_LEFT
	else:
		e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = art == "ab"
		e.button_mask = MOUSE_BUTTON_MASK_LEFT if art == "ab" else 0
	e.position = p
	e.global_position = p
	root.push_input(e, true)
	await process_frame


func wischen(von: Vector2, weg: Vector2) -> void:
	await maus(von, "ab")
	var a := von
	for i in 10:
		var b := von + weg * (i + 1) / 10.0
		await maus(b, "zieh", a)
		a = b
	await maus(a, "auf")
	main.tablet._tempo = 0.0
	await process_frame


func tippen(p: Vector2) -> void:
	await maus(p, "ab")
	await maus(p, "auf")
	await process_frame


func mitte(c: Control) -> Vector2:
	return c.get_global_rect().get_center()


func masse() -> Array:
	var o := []
	for n in main.ui_root.find_children("*", "Control", true, false):
		if n != main.tablet.knopf and not (n is ScrollBar) and n != main.cpu_pill:
			o.append("%s %s" % [n.get_class(), n.custom_minimum_size])
	return o


func _run() -> void:
	RenderingServer.render_loop_enabled = false
	for i in 200:
		await wait(0.1)
		if main.kids != null and main.tablet != null and main.quick != null and not (main.laden != null and main.laden.an):
			break
	await wait(1.0)
	main.handy.set_mode("tablet")
	if main.mini_box != null:                                      # headless gilt das Fenster als verkleinert: die kleine Box läge über allem
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	root.size = Vector2i(1366, 768)                              # (erst nach dem Start, vorher setzt ihn die kleine Box)
	main.show_panel(true)
	await wait(0.5)
	var tab = main.tablet
	var rolle := main.ui_box.get_parent() as ScrollContainer
	ok("Schalter zuoberst, ab Werk aus", tab.knopf.get_parent() == main.ui_box and tab.knopf.is_visible_in_tree() and not main.tablet_an and "tablet_an" in main.KEEP
			and main.ui_box.get_children().filter(func(c): return c.visible)[0] == tab.knopf)
	ok("aus: Massstab 1", is_equal_approx(root.content_scale_factor, 1.0))
	ok("aus: Balken 10 dick", is_equal_approx(rolle.get_v_scroll_bar().get_combined_minimum_size().x, 10.0))
	await _foto("aus")
	# aus: Ziehen rollt nicht (wie bisher, ohne Touch-Anzeige)
	var r0 := rolle.scroll_vertical
	await wischen(mitte(rolle), Vector2(0, -100))
	ok("aus: Ziehen rollt nicht", rolle.scroll_vertical == r0)

	for stil in ["apple", "kacheln", "classic"]:
		main.set_stil(stil)
		await wait(0.6)
		main.seiten.heim()
		var vorher := masse()
		await tippen(mitte(tab.knopf))
		await wait(0.6)
		ok(stil + ": Antippen schaltet ein", main.tablet_an and UI.tablet)
		ok(stil + ": rund 1.5-mal so gross (%.2f)" % root.content_scale_factor, root.content_scale_factor > 1.4)
		var balken: float = rolle.get_v_scroll_bar().get_combined_minimum_size().x - (UI.KA_LUFT if stil == "kacheln" else 0)
		ok(stil + ": Balken rund viermal so breit (%.0f)" % (balken * root.content_scale_factor), balken * root.content_scale_factor > 36.0)
		var klein := []
		for b in rolle.find_children("*", "BaseButton", true, false):
			if b.is_visible_in_tree() and b.size.y < 59.0:
				klein.append(b)
		ok(stil + ": Zeilen in der Liste hoch (%d kleine %s)" % [klein.size(), str(klein.slice(0, 3).map(func(b): return [b.size, str(b.get("text"))]))], klein.is_empty())
		ok(stil + ": das Bedienfeld passt ins Bild", main.ui_root.get_global_rect().position.x >= 0.0 and main.ui_root.size.x <= main.get_viewport().get_visible_rect().size.x * 0.62)
		var lr: Rect2 = main.toolbar.get_global_rect()
		ok(stil + ": die Leiste unten passt neben das Bedienfeld", not main.toolbar.visible or (lr.position.x >= 0.0 and lr.end.x <= main.ui_root.get_global_rect().position.x + 1.0))
		await _foto("ein_" + stil)
		# wischen über einer Kopfzeile: rollt, nichts geht auf
		rolle.scroll_vertical = 0
		await process_frame
		await wischen(rolle.get_global_rect().get_center(), Vector2(0, -120))
		ok(stil + ": Wischen über den Zeilen rollt (%d), keine Seite offen" % rolle.scroll_vertical, absi(rolle.scroll_vertical - 108) <= 16 and main.seiten.merken().is_empty())
		rolle.scroll_vertical = 0
		await process_frame
		await tippen(mitte(tab.knopf))
		await wait(0.6)
		ok(stil + ": Antippen schaltet aus", not main.tablet_an and is_equal_approx(root.content_scale_factor, 1.0))
		var nachher := masse()
		var anders := []
		for i in mini(vorher.size(), nachher.size()):
			if vorher[i] != nachher[i]:
				anders.append([vorher[i], nachher[i]])
		ok(stil + ": aus = alle Masse genau wie vorher (%d / %d, %s)" % [vorher.size(), nachher.size(), str(anders.slice(0, 3))], vorher.size() == nachher.size() and anders.is_empty())
	main.set_stil("apple")
	await wait(0.4)

	# eine eigene Liste mit Fläche, Knopf, Schalter, Regler und Feld
	main.tablet.setzen(true)
	main.show_panel(false)
	await wait(0.4)
	var cl := CanvasLayer.new()
	cl.layer = 100
	root.add_child(cl)
	var sc := ScrollContainer.new()
	sc.theme = main.ui_root.theme
	sc.position = Vector2(40, 40)
	sc.size = Vector2(320, 300)
	cl.add_child(sc)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(v)
	var gedrueckt := [0]
	var kn := Button.new()
	kn.text = "Knopf"
	kn.pressed.connect(func(): gedrueckt[0] += 1)
	v.add_child(kn)
	var sl := HSlider.new()
	sl.max_value = 100
	sl.value = 50
	v.add_child(sl)
	var feld := LineEdit.new()
	v.add_child(feld)
	var wahl := OptionButton.new()
	for t in ["eins", "zwei", "drei"]:
		wahl.add_item(t)
	v.add_child(wahl)
	for i in 20:
		var l := Label.new()
		l.text = "Zeile %d" % i
		l.custom_minimum_size.y = 40
		v.add_child(l)
	await wait(0.3)
	ok("neu gebaute Liste: Knopf und Regler hoch", kn.size.y >= 59.0 and sl.size.y >= 59.0 and feld.size.y >= 59.0)
	await tippen(mitte(kn))
	ok("tippen drückt genau einmal", gedrueckt[0] == 1)
	await wischen(mitte(kn), Vector2(0, -60))
	ok("wischen auf dem Knopf rollt und drückt nicht", sc.scroll_vertical > 30 and gedrueckt[0] == 1 and not kn.button_pressed)
	sc.scroll_vertical = 0
	await process_frame
	await wischen(mitte(sl) + Vector2(60, 0), Vector2(3, -60))
	ok("wischen auf dem Regler rollt und verstellt nichts", sc.scroll_vertical > 30 and is_equal_approx(sl.value, 50.0))
	sc.scroll_vertical = 0
	await process_frame
	await wischen(mitte(sl), Vector2(100, 4))
	ok("seitlich ziehen verstellt den Regler (%.0f)" % sl.value, sc.scroll_vertical == 0 and sl.value > 65.0)
	await tippen(mitte(feld))
	ok("tippen ins Feld: es lässt sich schreiben", root.gui_get_focus_owner() == feld)
	await tippen(mitte(wahl))
	await wait(0.2)
	ok("Auswahl: tippen öffnet die Liste, wählt nichts", wahl.get_popup().visible and wahl.selected == 0)
	wahl.get_popup().hide()
	var bk := sc.get_v_scroll_bar()
	await wischen(bk.global_position + Vector2(bk.size.x * 0.5, 20), Vector2(0, 60))
	ok("am Balken ziehen geht weiter", sc.scroll_vertical > 60)
	sc.scroll_vertical = 0
	await process_frame
	await maus(mitte(kn), "ab")
	await wait(0.7)
	ok("ruhig halten = gedrückt", kn.button_pressed or kn.is_pressed() or kn.get_draw_mode() == BaseButton.DRAW_PRESSED)
	await maus(mitte(kn), "auf")
	ok("und beim Loslassen einmal gewählt", gedrueckt[0] == 2)
	sc.scroll_vertical = 0
	await maus(mitte(kn), "ab")
	var o := mitte(kn)
	for i in 6:
		await maus(o + Vector2(0, -12.0 * (i + 1)), "zieh", o + Vector2(0, -12.0 * i))
	await maus(o + Vector2(0, -72), "auf")
	var s0 := sc.scroll_vertical
	await wait(0.4)
	ok("nach einem Schwung rollt es kurz nach", sc.scroll_vertical > s0)
	# ausserhalb einer Liste: ein Druck kommt genau einmal an
	var frei := Button.new()
	frei.position = Vector2(420, 60)
	frei.size = Vector2(120, 60)
	var zahl := [0, 0]
	frei.button_down.connect(func(): zahl[0] += 1)
	frei.pressed.connect(func(): zahl[1] += 1)
	cl.add_child(frei)
	await process_frame
	await tippen(mitte(frei))
	ok("Knopf ausserhalb einer Liste: genau ein Druck", zahl == [1, 1])
	cl.queue_free()

	# sim-65: Ansicht «Tablet-PC» von selbst, die eigene Wahl bleibt
	main.handy.set_mode("auto")
	root.size = Vector2i(1024, 460)
	await wait(0.4)
	ok("mit Schalter nie die Handy-Ansicht", not main.handy.wanted() and not main.handy.on and main.handy.mode == "auto")
	main.tablet.setzen(false)
	await wait(0.4)
	ok("Schalter aus: es gilt wieder die eigene Wahl", main.handy.on)
	root.size = Vector2i(1366, 768)
	await wait(0.4)
	ok("grosses Fenster: keine Handy-Ansicht", not main.handy.on)
	main.show_panel(true)
	await wait(0.2)
	main.search_in.grab_focus()
	root.size = Vector2i(1366, 380)                              # die Bildschirmtastatur macht das Fenster kurz
	await wait(4.0)
	ok("beim Schreiben: keine Handy-Ansicht, das Bedienfeld bleibt offen", not main.handy.on and main.ui_root.visible and root.gui_get_focus_owner() == main.search_in)
	main.search_in.release_focus()
	await wait(1.0)
	ok("gleich nach dem Schreiben noch nicht (die Tastatur geht erst zu)", not main.handy.on)
	root.size = Vector2i(1366, 768)
	await wait(2.0)
	ok("Tastatur weg: alles wie vorher", not main.handy.on and main.ui_root.visible)
	root.size = Vector2i(390, 844)
	await wait(0.5)
	ok("ohne Schreiben wie bisher: Handy-Ansicht", main.handy.on)
	if errs.is_empty():
		print("Tablet-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Tablet-Test: %d Fehler: %s" % [errs.size(), " | ".join(errs)])
		quit(1)
