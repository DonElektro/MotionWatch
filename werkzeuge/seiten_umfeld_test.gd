extends SceneTree
## Nr. sim-63 «Menüs als Seiten», Umfeld: Schnellzugriff auf eigener Seite (quick.gd), Rundgang (tour.gd), Sprünge aus «Neu in …» und «Mehr»,
## /control ui_scroll und ui_width, Handy, Anleitungstext, fünf Sprachen.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/seiten_umfeld_test.gd" -- --no-update --no-tour
## Ende: «Seiten-Umfeld-Test OK» oder «SCRIPT ERROR: Seiten-Umfeld-Test: …». Bilder (xvfb-run, --rendering-driver opengl3): UMFELD_BILD=<ordner>.

const UI := preload("res://scripts/ui_style.gd")
const T := preload("res://scripts/i18n.gd")
const STILE := ["apple", "kacheln", "classic"]

var main
var S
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


func bilder(n := 4) -> void:
	for i in n:
		await process_frame


func _initialize() -> void:
	bild = OS.get_environment("UMFELD_BILD")
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"mine_mig": true, "last_scene": "camping", "news_popup": false, "start_wahl": "testen"}))
	f.close()
	root.size = Vector2i(1600, 900)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _ende() -> void:
	T.set_lang("auto")
	if errs.is_empty():
		print("Seiten-Umfeld-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Seiten-Umfeld-Test: %d Fehler: %s" % [errs.size(), " | ".join(errs)])
		quit(1)


func karte(titel: String) -> Control:
	for b in main.fold_bodies:
		if str(b.get_meta("title", "")) == titel:
			return b
	return null


func im_bild(c: Control) -> bool:
	return c != null and c.is_visible_in_tree() and Rect2(Vector2.ZERO, root.get_visible_rect().size).grow(1).encloses(c.get_global_rect())


func _run() -> void:
	var t := 0
	while t < 1500 and (main.fold_bodies.is_empty() or main._fold_init.is_empty()):
		await process_frame
		t += 1
	await bilder(90)
	S = main.get("seiten")
	if S == null or karte("Schnellzugriff") == null:
		ok("das Bedienfeld hat Seiten und die Zeile «Schnellzugriff»", false)
		_ende()
		return
	if main.mini_box != null:                              # (headless zählt als minimiert)
		main.mini_box.auto = false
		if main.mini_box.mini:
			main.mini_box.leave()
	main.show_panel(true)
	await bilder(5)
	if bild != "":
		await _bilder()
		quit(0)
		return
	await _schnellzugriff()
	await _rundgang()
	await _spruenge()
	await _steuerung()
	await _handy()
	_ende()


# ---- Schnellzugriff -------------------------------------------------------------------------------------------------------------
func _schnellzugriff() -> void:
	var q = main.quick
	ok("Übersicht: keine Kacheln", not q.is_visible_in_tree())
	for stil in STILE:
		main.set_stil(stil)
		await bilder(8)
		var breite: float = main.ui_root.size.x             # («Klassisch»: die Übersicht selbst ist 431 breit)
		UI.set_open(main.quick_body, true)
		await bilder(2)
		var kb = q._tiles["map"].get_theme_stylebox("normal")
		ok("%s: die Kacheln haben gleich das richtige Aussehen" % stil, kb is StyleBoxFlat and (kb.corner_radius_top_left == 18) == (stil == "kacheln") and q._tiles["map"].has_theme_stylebox_override("normal")
				and q._tiles["map"].has_theme_stylebox_override("hover") == (stil == "kacheln"))
		await bilder(8)
		ok("%s: Seite Schnellzugriff (%s)" % [stil, S.pfad()], S.pfad() == ["Schnellzugriff"])
		if stil == "kacheln":                              # (die grossen Felder rollen: jede Kachel lässt sich ganz ins Bild holen)
			for b in q._tiles.values():
				S.rollfeld().ensure_control_visible(b)
				await bilder(3)
				ok("kacheln: %s ganz auf der Seite" % b.tooltip_text, im_bild(b) and S.rollfeld().get_global_rect().grow(1.0).encloses(b.get_global_rect()))
		ok("%s: alle 12 Kacheln im Bild" % stil, q._tiles.size() == 12 and (stil == "kacheln" or q._tiles.values().all(im_bild)))
		ok("%s: Name nur einmal (im Kopf der Seite)" % stil, q.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree() and l.text.to_lower() == "schnellzugriff").is_empty())
		for l in ["en", "fr", "it", "rm", "de"]:
			T.set_lang(l)
			q._paint()
			await bilder()
			var namen := []
			for d in q.TILES:
				var lb: Label = q._names[d[0]]
				var b: Button = q._tiles[d[0]]
				if lb.text != T.lookup(d[2], l) or lb.text == "":
					namen.append("Text " + d[2])
				for x in [lb, q._subs[d[0]]]:
					if not b.get_global_rect().grow(1.0).encloses(x.get_global_rect()):
						namen.append("ragt hinaus %s %s in %s" % [x.text, x.get_global_rect(), b.get_global_rect()])
				if lb.get_line_count() > 2:
					namen.append("Zeilen " + lb.text)
			ok("%s %s: Namen der Kacheln %s" % [stil, l, namen], namen.is_empty())
			ok("%s %s: Leiste nicht breiter als die Übersicht (%.0f, %.0f)" % [stil, l, main.ui_root.size.x, breite], main.ui_root.size.x <= breite and breite <= 440.0)                 # (427 mit Inter, 437 mit DejaVu; vor sim-63 450)
		S.heim()
	main.set_stil("apple")
	await bilder()
	# die Kacheln tun, was sie taten
	UI.set_open(main.quick_body, true)
	await bilder()
	q._tiles["weather"].pressed.emit()
	await bilder()
	var pm: Array = q.get_children().filter(func(c): return c is PopupMenu)
	ok("Wetter: kleines Menü", pm.size() == 1 and pm[0].item_count == q.WEATHER.size())
	if pm.size() == 1:
		pm[0].id_pressed.emit(2)
		ok("Wetter: Regen gewählt", main.weather == "rain")
	await bilder()
	ok("die Seite bleibt offen", S.pfad() == ["Schnellzugriff"])
	main.weather = "clear"
	q._tiles["test"].pressed.emit()
	await bilder()
	ok("Kachel «Testen» → Testen › Erkennung (%s)" % str(S.pfad()), S.offen(main.testen_measure) and main.testen_measure.is_visible_in_tree())
	UI.set_open(main.quick_body, true)
	q._tiles["learn"].pressed.emit()
	await bilder()
	ok("Kachel «Trainingsbilder» (%s)" % str(S.pfad()), S.offen(main.testen_train) and main.testen_train.is_visible_in_tree())
	S.heim()


# ---- Rundgang -------------------------------------------------------------------------------------------------------------------
func _rundgang() -> void:
	var r = main.mehr.tour
	main.search_in.text = "wind"
	main._search("wind")
	UI.set_open(karte("Wetter"), true)
	r.start(0)
	await bilder(6)
	ok("Rundgang: beginnt auf der Übersicht, ohne Suche", r.active and S.pfad().is_empty() and main.search_in.text == "" and not S.flach)
	var n: int = r._steps.size()
	var gezeigt := []
	for k in n:
		await bilder(6)
		var s: Array = r._steps[r.i]
		gezeigt.append(str(s[1]))
		var soll: Array = ["Schnellzugriff"] if s.size() > 4 else []
		ok("Schritt %d «%s»: Seite %s" % [k + 1, s[1], S.pfad()], S.pfad() == soll)
		for c in s[0]:
			ok("Schritt %d: zeigt auf etwas Sichtbares" % (k + 1), c != null and c.is_visible_in_tree())
		if not s[0].is_empty():
			ok("Schritt %d: Rahmen %s im Bild" % [k + 1, r._rect], r._rect.size.x > 20.0 and Rect2(Vector2.ZERO, root.get_visible_rect().size).grow(1).encloses(r._rect))
			ok("Schritt %d: die Blase verdeckt es nicht" % (k + 1), not r._bub.get_global_rect().grow(-2).intersects(r._rect) or r._rect.size.y > 500.0)
		if k == 5:                                         # zurück und wieder vor
			r.go(-1)
			await bilder(6)
			r.go(1)
			await bilder(6)
		if k < n - 1:
			r.go(1)
	for want in ["Die Menüs", "Welt", "Testen", "Lernen", "Spielen und Spiel-Assistent", "Einfach oder Experte", "Verbindung zu MoveEye", "Mehr"]:
		ok("Rundgang: Schritt «%s»" % want, want in gezeigt)
	r.go(1)
	ok("Rundgang fertig", not r.active and main.mehr.tour_state == "done")
	r.start(3)
	await bilder(6)
	ok("Rundgang ab Schritt 4: gleich die richtige Seite", S.pfad() == (["Schnellzugriff"] if r._steps[3].size() > 4 else []))
	r.stop("later")
	ok("Später: Übersicht, Schritt gemerkt", S.pfad().is_empty() and main.mehr.tour_step == 3)
	main.mehr.tour_state = "done"


# ---- Sprünge --------------------------------------------------------------------------------------------------------------------
func _spruenge() -> void:
	var w = main.news
	for p in ["System/Updates", "System/Sicherung", "Besuch/Vorlagen", "Mover/Controller"]:
		for vor in ["", p.get_slice("/", 0), "Wetter"]:        # von der Übersicht, von der Seite selbst, von einer anderen
			S.heim()
			if vor != "":
				UI.set_open(karte(vor), true)
			main.search_in.text = "mond" if vor == "Wetter" else ""
			main._search(main.search_in.text)
			var r: Dictionary = w.goto_menu(p)
			await bilder(5)
			ok("Neu › %s (%s)" % [p, S.pfad()], bool(r["ok"]) and bool(r["found"]) and not S.pfad().is_empty() and S.pfad()[0] == p.get_slice("/", 0) and S.pfad()[-1] == p.get_slice("/", 1))
			ok("%s: beginnt oben" % p, S.rollfeld().scroll_vertical == 0)
	var g: Dictionary = w.goto_menu("Wetter")
	ok("Neu › Wetter", bool(g["found"]) and S.pfad() == ["Wetter"])
	ok("unbekannter Teil wird gemeldet", not bool(w.goto_menu("Wetter/Gibt es nicht")["found"]))
	main.set_simple(true)
	for id in ["pad_inv_y", "news_popup", "update_mode", "foto_tex", "surprise_on"]:
		var r2: Dictionary = w.goto_setting(id)
		await bilder(6)
		var z: Control = null
		for c in main.controls:
			if c.id == id:
				for it in main.ui_items:
					if str(it[1]) == str(c.label):
						z = it[0]
		ok("Neu › %s ist zu sehen (%s)" % [id, S.pfad()], bool(r2.get("visible", false)) and z != null and im_bild(z))
	main._search("")
	main.search_in.text = ""
	for x in [["updates", ["System", "Updates"]], ["theme", ["System", "Grafik"]], ["mehr", ["Mehr"]]]:
		S.heim()
		main.mehr.act(x[0])
		await bilder(5)
		ok("Mehr › %s (%s)" % [x[0], S.pfad()], S.pfad() == x[1] and S.rollfeld().scroll_vertical == 0)
	S.heim()
	main.mehr.open_window("help")
	await bilder()
	var tx := ""
	for l in main.mehr.win.find_children("*", "Label", true, false):
		tx += l.text + "\n"
	ok("Anleitung im Fenster nennt Seiten und Zurück", tx.contains("eigene Seite") and tx.contains("Zurück") and not tx.contains("Kacheln oben"))
	main.mehr.close_window()


func _steuerung() -> void:
	var r: Dictionary = main.control({"action": "ui_scroll", "seite": "System/Grafik"})
	ok("ui_scroll seite System/Grafik (%s)" % str(r), bool(r["ok"]) and S.pfad() == ["System", "Grafik"])
	r = main.control({"action": "ui_scroll", "seite": "Gibt es nicht"})
	ok("ui_scroll: unbekannte Seite = nicht ok", not bool(r["ok"]))
	r = main.control({"action": "ui_scroll", "open": "Wetter"})
	ok("ui_scroll open: am Platz mit allen Teilen", S.flach and main._fold_is_open(karte("Wetter")) and S.pfad().is_empty())
	r = main.control({"action": "ui_scroll", "seite": "Wetter"})
	ok("ui_scroll seite nach open: wieder Seiten", not S.flach and S.pfad() == ["Wetter"])
	r = main.control({"action": "ui_width"})
	ok("ui_width misst und lässt die Seiten danach an (%s)" % str(r["content_min"]), float(r["content_min"]) > 100.0 and not S.flach and S.pfad().is_empty())


func _handy() -> void:
	var h = main.handy
	root.size = Vector2i(390, 844)
	h.set_mode("phone")
	await bilder(30)
	for x in [["Testen", func(): return S.offen(main.testen_measure)], ["Trainingsbilder", func(): return S.offen(main.testen_train)]]:
		h._sheet("more")
		await bilder(6)
		var kn: BaseButton = null
		for b in h.sheet_body.find_children("*", "BaseButton", true, false):
			var o: Node = b if b.get_child_count() > 0 else b.get_parent()
			for l in o.find_children("*", "Label", true, false):
				if l.text == x[0]:
					kn = b
		ok("Handy Mehr: «%s» da" % x[0], kn != null)
		if kn == null:
			continue
		kn.pressed.emit()
		await bilder(8)
		ok("Handy › %s: Seite offen (%s)" % [x[0], S.pfad()], x[1].call())
		ok("Handy › %s: ✕ da, passt in die Breite (%s)" % [x[0], main.ui_root.get_global_rect()], h.panel_x.visible and absf(main.ui_root.get_global_rect().position.x) < 2.0 and main.ui_root.get_global_rect().end.x <= 392.0)
		for i in 3:
			h._back()
		ok("Handy › %s: dreimal zurück, alles zu" % x[0], not h.panel_x.visible and not main.ui_root.visible)
	main.mehr.act("updates")
	await bilder(6)
	ok("Handy: Updates mit ✕", h.panel_x.visible and S.pfad() == ["System", "Updates"])
	h._panel(false)
	main.mehr.act("tour")
	await bilder(8)
	ok("Handy: Rundgang mit Bedienfeld und ✕", main.mehr.tour.active and h.panel_x.visible)
	for i in 3:
		main.mehr.tour.go(1)
		await bilder(8)
	ok("Handy: Rundgang zeigt die Kacheln im Bild (%s)" % main.mehr.tour._rect, S.pfad() == ["Schnellzugriff"] and main.mehr.tour._rect.size.x > 100.0 and main.mehr.tour._rect.end.x <= 391.0)
	ok("Handy: die Blase im Bild (%s)" % main.mehr.tour._bub.get_global_rect(), im_bild(main.mehr.tour._bub))
	main.mehr.tour.stop("done")


# ---- Bilder ------------------------------------------------------------------------------------------------------------------------
func _foto(name_: String) -> void:
	await bilder(8)
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(bild.path_join(name_ + ".png"))
	RenderingServer.render_loop_enabled = false
	print("Bild ", name_)


func _bilder() -> void:
	RenderingServer.render_loop_enabled = false
	main.set_hour(12.0)
	for g in [["pc", Vector2i(1600, 900)], ["handy", Vector2i(390, 844)]]:
		root.size = g[1]
		await bilder(10)
		root.size = g[1]
		if g[0] == "handy":
			main.handy.set_mode("phone")
			await bilder(30)
		for stil in STILE:
			main.set_stil(stil)
			main.mehr.bedienfeld()
			await bilder(6)
			S.heim()
			await _foto("%s_%s_uebersicht" % [g[0], stil])
			for s in ["Schnellzugriff", "Wetter", "Besuch"]:
				UI.set_open(karte(s), true)
				await _foto("%s_%s_%s" % [g[0], stil, s.to_lower()])
			S.heim()
		main.set_stil("apple")
		T.set_lang("fr")
		UI.set_open(main.quick_body, true)
		main.quick._paint()
		await _foto(g[0] + "_fr_schnellzugriff")
		T.set_lang("de")
		main.quick._paint()
		main.mehr.tour.start(2)
		await _foto(g[0] + "_rundgang_menues")
		main.mehr.tour.go(1)
		await _foto(g[0] + "_rundgang_welt")
		main.mehr.tour.stop("done")
