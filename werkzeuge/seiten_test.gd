extends SceneTree
## Nr. sim-63 «Menüs als Seiten», Rahmen (scripts/seiten.gd): jede Karte und jeder Teil geht als eigene Seite auf und kommt an denselben
## Platz zurück; Direktsprünge landen auf der richtigen Seite; Stil, H, Kinder-Modus, Szene, Suche, B, Esc und Zurück-Geste bei offener Seite.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/seiten_test.gd" -- --no-update --no-tour
## Ende: «Seiten-Test OK» oder «SCRIPT ERROR: Seiten-Test: …». Bilder (xvfb-run, --rendering-driver opengl3): SEITEN_BILD=<ordner>.

const UI := preload("res://scripts/ui_style.gd")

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


func bilder(n: int) -> void:
	for i in n:
		await process_frame


func _initialize() -> void:
	bild = OS.get_environment("SEITEN_BILD")
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"mine_mig": true, "last_scene": "camping", "news_popup": false, "start_wahl": "testen"}))
	f.close()
	root.size = Vector2i(1600, 900)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _ende() -> void:
	if errs.is_empty():
		print("Seiten-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Seiten-Test: %d Fehler: %s" % [errs.size(), " | ".join(errs)])
		quit(1)


func karte(titel: String) -> Control:
	for b in main.fold_bodies:
		if str(b.get_meta("title", "")) == titel:
			return b
	return null


func teil(titel: String, in_karte := "") -> Control:
	for b in main.sub_bodies:
		if str(b.get_meta("title", "")) == titel and (in_karte == "" or _wurzel(b) == karte(in_karte)):
			return b
	return null


func _wurzel(b: Control) -> Control:
	while S.eltern(b) != null:
		b = S.eltern(b)
	return b


func kopf(b: Control) -> Button:
	return S._kopf(b) as Button


func stand() -> Dictionary:
	"""der ganze Aufbau der Übersicht: Inhalt -> [Eltern, Platz, Kinder]"""
	var out := {}
	for b in main.fold_bodies + main.sub_bodies:
		out[b] = [b.get_parent(), b.get_index(), b.get_children(), S._zeile(b).get_index()]
	return out


func seiten_offen() -> int:
	var n := 0
	for c in S._blatt.get_children():
		if c is ScrollContainer and c.visible and not c.is_queued_for_deletion():
			n += 1
	return n if S._blatt.visible else 0


func letzte(name_: String) -> bool:
	return not S.pfad().is_empty() and S.pfad()[-1] == name_


func aktion(a: String) -> void:
	for p in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = p
		Input.parse_input_event(e)
	await bilder(3)


func taste(k: int) -> void:
	for p in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = p
		Input.parse_input_event(e)
	await bilder(3)


func _run() -> void:
	var t := 0
	while t < 1500 and (main.fold_bodies.is_empty() or main._fold_init.is_empty()):
		await process_frame
		t += 1
	await bilder(90)
	S = main.get("seiten")
	if S == null:
		ok("das Bedienfeld hat Seiten (main.seiten)", false)
		_ende()
		return
	root.size = Vector2i(1600, 900)                       # (der Simulator stellt das Fenster beim Start selbst)
	main.handy.set_mode("tablet")
	await bilder(20)
	main.show_panel(true)
	await bilder(5)
	ok("PC: kein Handy-Modus, Fenster %s" % str(main.handy.view_size()), not main.handy.on)
	if bild != "":
		await _bilder()
		quit(0)
		return
	await _kopf_und_kasten()
	await _auf_und_zurueck()
	await _spruenge()
	await _umbau()
	await _bedienung()
	await _suche()
	await _handy()
	_ende()


func _kopf_und_kasten() -> void:
	"""als Allererstes, bevor eine Seite schon einmal offen war"""
	for st in ["apple", "kacheln", "classic"]:
		main.set_stil(st)
		await bilder(4)
		for name_ in ["Mehr Besuch", "Vorlagen"]:
			var b := teil(name_)
			if b == null:
				continue
			UI.set_sub_open(b, true)
			await bilder(10)
			var p: Control = b.get_parent()
			ok("%s: Kasten «%s» so hoch wie sein Inhalt (%.0f, %.0f)" % [st, name_, p.size.y, p.get_combined_minimum_size().y], absf(p.size.y - p.get_combined_minimum_size().y) < 1.0)
			S.heim()
		UI.set_open(karte("Szene"), true)
		await bilder(4)
		var ic: Control = S.info.get_child(0)
		ok("%s: ⓘ ganz in seinem Knopf und im Bedienfeld (%s in %s)" % [st, ic.get_global_rect(), S.info.get_global_rect()], S.info.is_visible_in_tree()
				and S.info.get_global_rect().encloses(ic.get_global_rect()) and main.ui_root.get_global_rect().encloses(S.info.get_global_rect())
				and ic.get_global_rect().get_center().distance_to(S.info.get_global_rect().get_center()) < 1.5)
		S.heim()
	main.set_stil("apple")
	await bilder(4)


func _auf_und_zurueck() -> void:
	ok("Start auf der Übersicht", S.pfad().is_empty() and S._ueb.visible and not S._blatt.visible)
	ok("Start: alles zu", main._fold_state() == "close")
	var erste: Control = null                               # (nach dem Schalter «Tablet», Nr. sim-64, und der Zeile Kinder | Erwachsene)
	for c in main.ui_box.get_children():
		if c.visible and c != main._mode_row and c != main.tablet.knopf and erste == null:
			erste = c
	ok("erste Zeile «Schnellzugriff»", erste == karte("Schnellzugriff").get_meta("card"))
	var pm: PopupMenu = main.leiste.view_btn.get_popup()
	ok("«Darstellung» ohne Auf- und Zuklappen", pm.item_count == 3 and pm.get_item_index(13) < 0)
	main.set_simple(false)
	await bilder(3)
	var vor := stand()
	var schlecht := []
	var breit := 0.0
	var ueb: float = main.ui_root.size.x
	for b in main.fold_bodies + main.sub_bodies:
		if b.has_meta("immer_offen"):
			continue
		if b.has_meta("wrap"):
			UI.set_sub_open(b, true)
		else:
			kopf(b).pressed.emit()
		await process_frame
		await process_frame
		var name_ := main._fold_key(b) as String
		if not letzte(str(b.get_meta("title", ""))) or seiten_offen() != 1 or S._ueb.visible:
			schlecht.append("auf " + name_)
		if S._zeile(b).visible and not main._fold_is_open(b):
			schlecht.append("nicht offen " + name_)
		if not b.is_visible_in_tree() or not S.rollfeld().is_ancestor_of(b) or S.titel.text == "":
			schlecht.append("nicht sichtbar " + name_)
		if main.ui_root.size.x > breit:
			breit = main.ui_root.size.x
			print("    Breite %.0f bei %s" % [breit, name_])
		var tiefe: int = S.pfad().size()
		if not S.zurueck() or S.pfad().size() != tiefe - 1:
			schlecht.append("zurück " + name_)
		S.heim()
	ok("jede Karte und jeder Teil als Seite und zurück (%s)" % str(schlecht.slice(0, 6)), schlecht.is_empty())
	ok("Leiste nie breiter als 440 (%.0f; Übersicht %.0f)" % [breit, ueb], breit <= 440.0 and breit <= ueb + 0.5)   # (427 mit Inter, 437 mit DejaVu; vor sim-63 450)
	ok("danach steht alles am alten Platz", stand() == vor)
	ok("danach ist alles zu", main._fold_state() == "close" and not S.zurueck())
	# Teil im Teil über die Köpfe, wie ein Finger
	var tief: Control = null
	for b in main.sub_bodies:
		if S.eltern(b) != null and S.eltern(b).has_meta("wrap") and S._zeile(b).visible and S._zeile(S.eltern(b)).visible and not b.has_meta("immer_offen"):
			tief = b
			break
	ok("es gibt einen Teil im Teil", tief != null)
	if tief != null:
		var kette := [_wurzel(tief), S.eltern(tief), tief]
		for b in kette:
			ok("Zeile sichtbar: " + str(b.get_meta("title")), kopf(b).is_visible_in_tree())
			kopf(b).pressed.emit()
			await bilder(2)
		ok("drei Ebenen (%s)" % str(S.pfad()), S.pfad().size() == 3 and seiten_offen() == 1)
		UI.set_open(kette[0], true)
		ok("Karte nach dem Teil geöffnet: der Teil bleibt", S.pfad().size() == 3)
		S.knopf.pressed.emit()
		ok("«‹ Zurück»: eine Ebene", S.pfad().size() == 2)
	S.heim()
	ok("heim: am alten Platz", stand() == vor)
	main.set_simple(true)


func _spruenge() -> void:
	main.open_testen()
	ok("Testen › Erkennung (%s)" % str(S.pfad()), S.offen(main.testen_measure) and S._stapel[-1]["b"] == main.testen_measure)
	main.open_train()
	ok("Testen › Trainingsbilder", S._stapel[-1]["b"] == main.testen_train)
	main.set_simple(false)
	main._open_stoer()
	ok("Testen › Störungen", S._stapel[-1]["b"] == main.testen_stoer)
	main.set_simple(true)
	ok("«Einfach»: die Seite eines Teils, den es dort nicht gibt, geht zu (%s)" % str(S.pfad()), not S.offen(main.testen_stoer))
	main.mehr.open_updates()
	await bilder(6)
	ok("Mehr › Updates → System › Updates (%s)" % str(S.pfad()), S.pfad()[0] == "System" and letzte("Updates"))
	main.mehr.open_grafik()
	await bilder(6)
	ok("Hell / Dunkel → System › Grafik (%s)" % str(S.pfad()), S.pfad()[0] == "System" and letzte("Grafik"))
	main.mehr.show_card()
	await bilder(4)
	ok("☰ › Mehr", S.pfad() == ["Mehr"])
	for id in ["pad_inv_y", "news_popup", "update_mode", "foto_tex", "wind"]:
		var r: Dictionary = main.mehr.news.goto_setting(id) if main.mehr.get("news") != null else main.news.goto_setting(id)
		await bilder(4)
		ok("Neu › %s (%s)" % [id, str(S.pfad())], bool(r.get("ok", false)) == (r.get("error", "") == "") and (not r.get("ok", false) or bool(r.get("visible", false))))
	main.set_simple(false)
	for p in ["System/Sicherung", "System/Gerät & Hilfe"]:
		var n = main.mehr.news if main.mehr.get("news") != null else main.news
		var r2: Dictionary = n.goto_menu(p)
		await bilder(4)
		ok("Menü %s (%s)" % [p, str(S.pfad())], r2.get("found", false) and S.pfad()[0] == "System" and letzte(p.get_slice("/", 1)))
	main.set_simple(true)
	S.heim()


func _umbau() -> void:
	var vor := stand()
	var w := karte("Wetter")
	for st in ["classic", "kacheln", "apple"]:
		S.heim()
		main.set_stil(st)
		await bilder(4)
		var ueb: float = main.ui_root.size.x
		main.set_stil({"classic": "apple", "kacheln": "classic", "apple": "kacheln"}[st])
		UI.set_open(w, true)
		main.set_stil(st)
		await bilder(4)
		ok("Stil %s: dieselbe Seite (%s)" % [st, str(S.pfad())], S.pfad() == ["Wetter"] and seiten_offen() == 1 and w.is_visible_in_tree())
		ok("Stil %s: Seite nicht breiter als die Übersicht (%.0f, %.0f)" % [st, main.ui_root.size.x, ueb], main.ui_root.size.x <= ueb + 0.5)
		S.heim()
	main.set_stil("apple")
	ok("nach drei Stilen alles am alten Platz", stand() == vor)
	UI.set_open(w, true)
	await bilder(2)
	main.show_panel(false)
	await bilder(3)
	ok("H: Inhalt am Platz, Leiste weg", S.pfad().is_empty() and not main.ui_root.visible)
	ok("H: die Kamerabilder schweben", main.cam_float.visible and main.cam_float.is_ancestor_of(main.cam_card) and main.cam_card.visible)
	main.show_panel(true)
	await bilder(3)
	ok("H: wieder dieselbe Seite", S.pfad() == ["Wetter"])
	S.heim()
	UI.set_open(main.cam_body, true)
	ok("Seite Kameras", S.pfad() == ["Kameras"] and main.prev0.is_visible_in_tree())
	main.show_panel(false)
	await bilder(3)
	ok("H auf der Seite Kameras: die Bilder schweben offen", main.cam_float.visible and main.cam_body.visible and main.cam_float.is_ancestor_of(main.prev0))
	kopf(main.cam_body).pressed.emit()
	ok("schwebend klappt die Karte am Platz", not main.cam_body.visible and S.pfad().is_empty())
	main.show_panel(true)
	await bilder(3)
	ok("H zurück: Seite Kameras", S.pfad() == ["Kameras"] and stand().size() == vor.size())
	S.heim()
	ok("nach H am alten Platz", stand() == vor)
	UI.set_open(w, true)
	main.kids_on = true
	main._apply_kids()
	await bilder(2)
	ok("Kinder-Modus: keine Seite, Tafel sichtbar", S.pfad().is_empty() and main.kids.is_visible_in_tree())
	UI.set_open(w, true)
	ok("Kinder-Modus: es geht keine Seite auf", S.pfad().is_empty())
	main.kids_on = false
	main._apply_kids()
	await bilder(2)
	UI.set_open(w, true)
	main.set_scene("wald")
	await bilder(20)
	ok("Szene gewechselt: Seite bleibt", S.pfad() == ["Wetter"] and w.is_visible_in_tree())
	S.heim()
	ok("nach Kinder-Modus und Szene am alten Platz", stand() == vor)


func _b_taste() -> void:
	"""B am Controller (über den Weg des Browser-Controllers), durch die echte Menü-Steuerung"""
	main.explore.rp_t = main.now()
	main.padmap._ev[main.padmap.WEB] = ["b"]
	main.padmap._menu_tick(0.016)
	main.padmap._ev[main.padmap.WEB] = []


func _bedienung() -> void:
	var w := karte("Wetter")
	main.padmap.set_menu(true)
	kopf(w).grab_focus()
	await aktion("ui_accept")
	var f := root.gui_get_focus_owner()
	ok("Controller A: Seite auf, Fokus auf der ersten Zeile", S.pfad() == ["Wetter"] and f != null and w.is_ancestor_of(f))
	_b_taste()
	f = root.gui_get_focus_owner()
	ok("B: eine Seite zurück, Menü bleibt offen (%s)" % str(S.pfad()), S.pfad().is_empty() and main.padmap.menu)
	ok("Fokus wieder auf der Zeile «Wetter»", f == kopf(w))
	_b_taste()
	ok("B auf der Übersicht schliesst das Menü wie bisher", not main.padmap.menu)
	main.explore.rp_t = -100.0
	main.padmap._ev.clear()
	# Tastatur
	kopf(w).grab_focus()
	await taste(KEY_ENTER)
	ok("Enter: Seite auf", S.pfad() == ["Wetter"])
	var r: ScrollContainer = main.tasten.side_menu()
	ok("Bild ↑ / ↓ blättert auf der Seite", r == S.rollfeld() and r != S._ueb)
	await taste(KEY_ESCAPE)
	ok("Esc mit Fokus in der Leiste: zurück", S.pfad().is_empty())
	kopf(w).release_focus()
	# Maus: kein Fokus
	var mb := InputEventMouseButton.new()
	mb.button_index = MOUSE_BUTTON_LEFT
	mb.position = Vector2(-5, -5)
	mb.pressed = false
	Input.parse_input_event(mb)
	await bilder(3)
	kopf(w).pressed.emit()
	await bilder(2)
	f = root.gui_get_focus_owner()
	ok("Maus: kein Fokus auf der Seite", S.pfad() == ["Wetter"] and f == null)
	await taste(KEY_ESCAPE)
	ok("Esc ohne Fokus in der Leiste: die Seite bleibt (%s, %s)" % [str(S.pfad()), str(root.gui_get_focus_owner())], S.pfad() == ["Wetter"])
	S.heim()


func _suche() -> void:
	var vor := stand()
	UI.set_open(karte("Besuch"), true)
	main.search_in.text = "wind"
	main._search("wind")
	await bilder(3)
	ok("Suche: Treffer in der Übersicht", S.flach and S._ueb.visible and S.pfad().is_empty())
	var zu := []
	var leer := []
	var n := 0
	for it in main.ui_items:
		if it[0].visible:
			n += 1
			if not it[0].is_visible_in_tree():
				zu.append(it[1])
	for b in main.sub_bodies:
		if S._zeile(b).is_visible_in_tree() and not main.ui_items.any(func(it): return it[0].visible and b.is_ancestor_of(it[0])):
			leer.append(b.get_meta("title"))
	ok("Suche: alle %d Treffer sind zu sehen (%s)" % [n, str(zu)], n > 0 and zu.is_empty())
	ok("Suche: keine Teile ohne Treffer (%s)" % str(leer), leer.is_empty())
	main.search_in.text = ""
	main._search("")
	await bilder(2)
	ok("Suche leer: wieder Seiten, alles zu", not S.flach and main._fold_state() == "close" and stand() == vor)
	main.search_in.text = "wind"
	main._search("wind")
	main.open_testen()
	ok("Sprung während der Suche (%s)" % str(S.pfad()), S.offen(main.testen_measure) and main.search_in.text == "")
	S.heim()
	for wort in ["Lektionen", "Testlauf"]:                 # Einstellungen der Karte «Testen»
		main.search_in.text = wort
		main._search(wort)
		await bilder(3)
		var tr: Array = main.ui_items.filter(func(it): return it[0].visible)
		ok("Suche «%s»: %d Treffer, alle zu sehen, sonst «Kein Treffer»" % [wort, tr.size()], tr.all(func(it): return it[0].is_visible_in_tree()) and main.search_none.visible == tr.is_empty())
		if wort == "Lektionen":
			ok("Suche: Treffer in «Testen»", tr.any(func(it): return it[3] == main.tools_body))
	main.search_in.text = ""
	main._search("")
	await bilder(2)
	ok("nach der Suche in «Testen» alles zu", main._fold_state() == "close" and stand() == vor)
	main._search("gibtesnicht")
	ok("kein Treffer", main.search_none.visible)
	main._search("")


func _handy() -> void:
	root.size = Vector2i(390, 844)
	main.handy.set_mode("phone")
	await bilder(20)
	main.handy._panel(true)
	await bilder(4)
	UI.set_open(karte("Wetter"), true)
	await bilder(4)
	ok("Handy: Seite Wetter, Breite %.0f" % (main.ui_root.size.x * main.ui_root.scale.x), S.pfad() == ["Wetter"] and main.ui_root.get_global_rect().position.x >= -1.0 and main.ui_root.size.x * main.ui_root.scale.x <= 391.0)
	main.handy._back()
	ok("Zurück-Geste: zuerst eine Seite zurück", S.pfad().is_empty() and main.handy.panel_x.visible)
	main.handy._back()
	ok("Zurück-Geste: dann die Leiste zu", not main.handy.panel_x.visible)


# ---- Bilder ------------------------------------------------------------------------------------------------------------------
func _foto(name_: String) -> void:
	await bilder(6)
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(bild.path_join(name_ + ".png"))
	RenderingServer.render_loop_enabled = false
	print("Bild ", name_)


func _bilder() -> void:
	RenderingServer.render_loop_enabled = false
	for g in [["pc", Vector2i(1600, 900)], ["handy", Vector2i(390, 844)]]:
		root.size = g[1]
		if g[0] == "handy":
			main.handy.set_mode("phone")
			await bilder(20)
			main.handy._panel(true)
		await bilder(10)
		root.size = g[1]
		S.heim()
		await _foto(g[0] + "_uebersicht")
		UI.set_open(karte("Schnellzugriff"), true)
		await _foto(g[0] + "_schnellzugriff")
		UI.set_open(karte("Wetter"), true)
		await _foto(g[0] + "_wetter")
		UI.set_sub_open(main.sub_bodies.filter(func(x): return x.has_meta("mehr") and x.get_meta("title") == "Mehr Wetter")[0], true)
		await _foto(g[0] + "_mehr_wetter")
		main.search_in.text = "wind"
		main._search("wind")
		await _foto(g[0] + "_suche")
		main.search_in.text = ""
		main._search("")
