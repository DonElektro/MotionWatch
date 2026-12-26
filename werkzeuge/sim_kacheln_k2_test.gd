extends "sim_stil_test.gd"
## Nr. sim-35: Stil «Kacheln» in Vorlagen, Gegenstände, Karte (Ort wählen), Aufstellen, Prüfstand, Spiel-Assistent, Entdeckungsbuch, Spielstände.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k2_test.gd" -- --no-update --no-tour
## Prüft für jedes dieser Menüs: Klassisch und Liste sehen vor und nach «Kacheln» (dunkel, hell, Handy, quer, PC) genau gleich aus; in «Kacheln»
## dieselben Menüpunkte in derselben Reihenfolge mit derselben Wirkung; Tippflächen ab 44 px, Kontrast ab 4,5 : 1 (dunkel und hell), nichts
## durchsichtig, Texte in Kacheln höchstens zwei Zeilen (fünf Sprachen), × sichtbar und schliesst, nichts ragt hinaus (390 × 844, 844 × 390,
## 1280 × 800), nichts wird als Ganzes verkleinert. Ende: «Kacheln-K2-Test OK» oder «SCRIPT ERROR: Kacheln-K2-Test: …».
##   Bilder: xvfb-run … --rendering-driver opengl3 … -- --no-update --no-tour --bilder <ordner> [--nur buch,slot]
##   Abbild von Klassisch und Liste schreiben (zum Vergleich mit einem älteren Stand): … --abbild <datei.json>
## CI: --fixed-fps 30

const T = preload("res://scripts/i18n.gd")
const MENUES := ["vorlagen0", "vorlagen1", "vorlagen2", "vorlagen3", "sachen0", "sachen1", "sachen2", "sachen3", "sachen4", "sachen5",
		"karte1", "karte2", "karte3", "planer", "pruef", "wiz0", "wiz0own", "wiz1", "wiz2", "wiz3", "buch", "slot", "figur", "level"]


func pause(s: float) -> void:
	"""seconds of the game, at least some frames (a slow computer)"""
	var t := 0.0
	var n := 0
	while t < s or n < 6:
		await process_frame
		t += root.get_process_delta_time()
		n += 1


func zu() -> void:
	main.templates.visible = false
	main.inventar.close()
	main.karte.visible = false
	main.planner.open(false)
	main.pruef.open(false)
	main.gamewiz.close_wiz()
	main.mehr.close_window()


func oeffne(id: String) -> Control:
	"""open one menu; returns its window (ein_fenster.gd closes the one before in the next frame)"""
	await pause(0.05)
	var w: Control = await _oeffne(id)
	if w == null or not is_instance_valid(w) or not w.is_visible_in_tree():
		await pause(0.3)
		w = await _oeffne(id)
	return w


func _oeffne(id: String) -> Control:
	var n := int(id.right(1)) if id.right(1).is_valid_int() else -1
	if id.begins_with("vorlagen"):
		main.templates.toggle(n)
		await pause(0.5)
		return main.templates
	if id.begins_with("sachen"):
		main.inventar.open(n)
		await pause(0.5)
		return main.inventar
	if id.begins_with("karte"):
		main.karte.open(46.8, 8.23)
		main.karte._show_step(n)
		await pause(0.5)
		return main.karte
	if id == "planer":
		main.planner.open(true)
		await pause(0.8)
		return main.planner
	if id == "pruef":
		main.pruef.open(true)
		await pause(0.5)
		return main.pruef
	if id.begins_with("wiz"):
		var w = main.gamewiz
		w.merken = false
		w.open_wiz()
		if id == "wiz0own":
			w.op({"op": "own", "value": true})
		else:
			for i in n:
				w.step = i + 1
			w.extras_open = n == 3
			w._changed()
		await pause(0.5)
		return w
	if id == "buch":
		main.entdecken.open_book()
	elif id == "slot":
		main.spielbereich.regal.open_slots()
	else:
		main.spielbereich.regal.open_start("maggie" if id == "figur" else "grossvater", "neu")
		var g = main.spielbereich.regal
		while g._step() != id and int(g._fl["i"]) < g._fl["steps"].size() - 1:
			g._fl["i"] = int(g._fl["i"]) + 1
		g._paint_start()
	await pause(0.6)
	return main.mehr.win


func bereit() -> void:
	for _i in 600:
		if main.get("kids") != null and main.get("spielbereich") != null and main.get("inventar") != null:
			break
		await pause(0.1)
	if main.get("mini_box") != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	main.eco_idle = false
	main.weather = "clear"
	main.set_hour(11.0)
	RenderingServer.render_loop_enabled = false
	await pause(2.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	var L: Array = main.entdecken.list()
	for i in range(0, L.size(), 2):
		main.entdecken.mark_found(str(L[i].id))
	await pause(0.5)
	main.entdecken._found_box.visible = false
	main.entdecken._found_t = 0.0
	await oeffne("vorlagen3")                                        # (symbole.gd takes an emoji out of a button after a while)
	await pause(2.5)
	zu()


func groesse(g: Vector2i) -> void:
	root.size = g
	await pause(0.3)
	main.handy.set_mode("tablet" if g.x >= 1000 else "phone")
	main.show_panel(g.x >= 1000)
	await pause(0.6)


func bild(pfad: String) -> void:
	if root.disable_3d:                                              # (nor the pictures of the cameras)
		for v in main.find_children("*", "SubViewport", true, false):
			v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(pfad)
	RenderingServer.render_loop_enabled = false
	print("Bild: ", pfad)


func _bilder(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	if "--nacht" in OS.get_cmdline_user_args():
		main.set_hour(23.0)
	root.disable_3d = "--schnell" in OS.get_cmdline_user_args()      # (only the menus: much faster without a graphics card)
	var nur := _arg("--nur", ",".join(MENUES)).split(",")
	var fall := _arg("--fall", "liste_handy,kacheln_handy,hell_handy,kacheln_pc,hell_pc,kacheln_quer").split(",")
	if nur[0].begins_with("sachen") or nur.size() > 20:              # (the pictures of the things need drawn frames)
		RenderingServer.render_loop_enabled = true
		main.inventar.open(0)
		var t0 := Time.get_ticks_msec()
		for _i in 1500:
			if _i % 10 == 0:                                         # (only them: no world, no cameras)
				root.disable_3d = true
				main.scene_parent.visible = false
				for v in main.find_children("*", "SubViewport", true, false):
					if not main.inventar.is_ancestor_of(v):
						v.render_target_update_mode = SubViewport.UPDATE_DISABLED
			await process_frame
			if main.inventar.obj_thumbs.size() >= main.inventar.Obj.kinds().size() + 2:
				break
		RenderingServer.render_loop_enabled = false
		main.scene_parent.visible = true
		print("Bilder der Gegenstände: %d in %d s" % [main.inventar.obj_thumbs.size(), (Time.get_ticks_msec() - t0) / 1000])
		zu()
	for f in fall:
		var teil := f.split("_")
		main.mehr.set_theme("light" if teil[0] == "hell" else "dark")
		main.set_stil({"liste": "apple", "klassisch": "classic"}.get(teil[0], "kacheln"))
		await groesse({"handy": Vector2i(390, 844), "pc": Vector2i(1280, 800), "quer": Vector2i(844, 390)}[teil[1]])
		for id in nur:
			await oeffne(id)
			await pause(0.2)
			if id == "wiz0own":                                        # (what is new there stands below)
				(main.gamewiz._slide.get_parent() as ScrollContainer).scroll_vertical = 100000
				await pause(0.2)
			await bild(dir.path_join("%s_%s.png" % [id, f]))
			var runter := int(_arg("--runter", "0"))
			if runter > 0:
				for sc in oben(id).find_children("*", "ScrollContainer", true, false):
					if sc.is_visible_in_tree():
						sc.scroll_vertical = runter
				await pause(0.3)
				await bild(dir.path_join("%s_%s_unten.png" % [id, f]))
			zu()
			await pause(0.2)


func oben(id: String) -> Control:
	return main.templates if id.begins_with("vorl") else main.inventar if id.begins_with("sach") else main.karte if id.begins_with("karte") \
			else main.planner if id == "planer" else main.pruef if id == "pruef" else main.gamewiz if id.begins_with("wiz") else main.mehr.win


func _abbilder(warten := 0.0) -> Dictionary:
	"""Klassisch and Liste of every menu, PC and phone, as data"""
	var d := {}
	for st in ["classic", "apple"]:
		main.set_stil(st)
		for g in [Vector2i(390, 844), Vector2i(1280, 800)]:       # (phone first: the assistant is 11 px higher on the PC when it never was narrow)
			await groesse(g)
			for id in MENUES:
				var w: Control = await oeffne(id)
				await pause(warten)
				if id.begins_with("wiz"):                              # (drawn once more at its final width: a wrapped button keeps the height it
					w._painted = -1                                    # had in the first frame, which depends on the window before)
					await pause(0.2)
				var a := abbild(w)
				for _i in 10:                                          # (until it stands still)
					await pause(0.15)
					var b := abbild(w)
					if a == b:
						break
					a = b
				if w == main.mehr.win:                                  # (its place: mehr.gd and fenster_waechter.gd take turns, 10 px by chance)
					a[0] = RegEx.create_from_string(" \\(-?\\d+, -?\\d+\\) ").sub(a[0], " ")
				d["%s %d %s" % [st, g.x, id]] = [a, punkte(w)]
				zu()
				await pause(0.1)
	return d


func _in(n: Node, w: Control, pruef: Callable) -> Node:
	"""the nearest parent (inside the window) that fits"""
	while n != null and n != w:
		n = n.get_parent()
		if n != null and n != w and pruef.call(n):
			return n
	return null


func name_von(n: Control) -> String:
	"""the name of a control, the same in every style: its text, else the text beside / above it"""
	var t := str(n.get_meta("k_name", ""))
	if t == "" and n is OptionButton:
		for i in n.item_count:
			t += "|" + n.get_item_text(i)
	elif t == "" and (n is Button):
		t = n.text
		if t == "":
			for l in Kacheln.alle(n):
				if l is Label and t == "" and l.text != "":
					t = l.text
		if t == "" and n.get_parent() is PanelContainer:               # (a card of the other styles: the button lies over it)
			t = name_von(n.get_parent())
	elif t == "" and n is PanelContainer:
		for l in Kacheln.alle(n):
			if l is Label and t == "" and l.text != "":
				t = l.text
	elif t == "" and n is LineEdit:
		t = n.placeholder_text
	if t == "" or n is HSlider:
		t = str(n.tooltip_text)
	t = main.no_emoji(t).replace("▾", "").replace("▸", "").replace("↳", "").replace("●", "").replace("✕", "×")
	return " ".join(t.get_slice("\n", 0).split(" ", false))


func menuepunkte(w: Control) -> Array:
	"""what one can use in the window, in its order; without the × and without what only this style adds (tabs as buttons, − / +)"""
	var out := []
	for n in Kacheln.alle(w):
		if not (n is BaseButton or n is LineEdit or n is HSlider or _karte(n)) or not n.is_visible_in_tree() or n.has_meta("k_reiter") or n.has_meta("k_zusatz"):
			continue
		if n.get_parent() is SpinBox or (n is Button and (n.has_meta("schliessen") or n.text in ["✕", "×"] or (n.text == "" and n.tooltip_text.begins_with("Schliessen")))):
			continue
		out.append(n)
	return out


func _karte(n: Node) -> bool:
	"""a card of the assistant in the other styles (no button, but one can tap it)"""
	return n is PanelContainer and n.mouse_default_cursor_shape == Control.CURSOR_POINTING_HAND


func schliessen(w: Control) -> Button:
	for b in w.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and (b.has_meta("schliessen") or (b.text == "" and "chliess" in b.tooltip_text)):
			return b
	return null


func _art(n: Control) -> String:
	return "Schalter" if n is CheckButton or n is CheckBox else ("Wahl" if n is OptionButton else ("Regler" if n is HSlider else ("Text" if n is LineEdit else "Knopf")))


var _balken := 0                         # how many scroll bars were measured


func _sauber(was: String, w: Control) -> void:
	"""size, place, tap targets, contrast, lines of one open menu"""
	var n0 := errs.size()
	aussehen(was, w)
	for i in range(errs.size() - 1, n0 - 1, -1):                    # (a box to tick in its field: the whole field is the target)
		if "Tippfläche" in str(errs[i]) and "CheckBox" in str(errs[i]):
			errs.remove_at(i)
	for n in Kacheln.alle(w):
		if n is CheckBox and n.is_visible_in_tree():
			ok(was + ": Feld um «%s»" % n.name, n.get_parent() is Feld and n.get_parent().size.y >= 43.5)
	var raum: Rect2 = main.handy.free_rect() if main.handy.on else root.get_visible_rect()
	var r := w.get_global_rect()
	ok("%s: im Bild, nicht verkleinert %s in %s (Massstab %.2f)" % [was, r, raum, w.scale.x], raum.grow(0.5).encloses(r) and w.scale.x > 0.999)
	for n in Kacheln.alle(w):
		if not (n is Control) or not n.is_visible_in_tree() or n is ScrollBar or n.size.x < 1.0 or n.get_parent() is ScrollBar:
			continue
		var sc := _in(n, w, func(p): return p is ScrollContainer)
		var cr: Rect2 = n.get_global_rect()
		if sc != null and sc.horizontal_scroll_mode == ScrollContainer.SCROLL_MODE_SHOW_NEVER:
			continue                                                 # (the tabs: one line to swipe)
		if cr.position.x < r.position.x - 0.5 or cr.end.x > r.end.x + 0.5 or (sc == null and _in(n, w, func(p): return p is Control and p.clip_contents) == null and not r.grow(0.5).encloses(cr)):
			errs.append("%s: ragt hinaus %s %s %s" % [was, n.get_class(), cr, str(n.get("text")).left(30)])
	_balken += rollbalken(was, w)
	_zeilen(was, w)
	var x := schliessen(w)
	ok("%s: × da und mindestens 44" % was, x != null and r.encloses(x.get_global_rect()) and x.size.x >= 43.9 and x.size.y >= 43.9)


var _wechsel := 0                        # how often a scroll bar came or went


func _zaehle(n: Node) -> void:
	if n is ScrollContainer:
		(n as ScrollContainer).get_v_scroll_bar().visibility_changed.connect(func(): _wechsel += 1)


func _zeilen(was: String, w: Control) -> void:
	for n in Kacheln.alle(w):
		if n is Label and n.is_visible_in_tree() and n.text != "" and _in(n, w, func(p): return p.has_meta("k_innen") or p is Feld or (p is Button and p.get_child_count() > 0) or (p is PanelContainer and p.get_parent() is GridContainer)) != null:
			var h: float = n.get_theme_font("font").get_multiline_string_size(n.text, HORIZONTAL_ALIGNMENT_LEFT, n.size.x if n.autowrap_mode != TextServer.AUTOWRAP_OFF else -1.0, n.get_theme_font_size("font_size")).y
			if h > n.get_theme_font("font").get_height(n.get_theme_font_size("font_size")) * 2.5:
				errs.append("%s: mehr als zwei Zeilen «%s» (%d breit)" % [was, n.text, n.size.x])


func _druck(n: Control) -> void:
	"""use it like a finger would: a button is pressed, a switch turned, a choice and a slider moved on by one"""
	if n is OptionButton:
		var i: int = (n.selected + 1) % n.item_count
		n.select(i)
		n.item_selected.emit(i)
	elif n is HSlider:
		n.value = n.min_value if n.value > n.min_value else n.max_value
	elif n is CheckButton or n is CheckBox:
		n.button_pressed = not n.button_pressed
	elif n is BaseButton:
		n.pressed.emit()
	elif _karte(n):
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = true
		n.gui_input.emit(ev)
		await pause(0.3)


func _wirkung(id: String) -> Array:
	"""the same menu opened again and again, each time one thing is used: what comes out (assistant, start of a story)"""
	var out := []
	var z := 1
	var i := 0
	while i < z:
		var w: Control = await oeffne(id)
		var l := menuepunkte(w)
		z = l.size()
		if i >= z:
			errs.append("Wirkung %s: Menüpunkt %d fehlt" % [id, i])
			break
		var n: Control = l[i]
		var nm := name_von(n)
		i += 1
		var wiz := id.begins_with("wiz")
		# not used here: what starts a game or a story, or leaves the window for another
		if n is LineEdit or (wiz and w.step == 3 and (nm.contains("PC") or nm.contains("öffnen") or nm.contains("starten") or nm.contains("TV") or nm.contains("Zuschauer") or nm.contains("Spielberichte")
				or nm.contains("Rangliste"))) or (wiz and w.step == 0 and i <= w.model()["quick"].size()) or nm in ["Los geht's!", "Übernehmen"]:
			zu()
			continue
		await _druck(n)
		await pause(0.05)
		if wiz:
			var m: Dictionary = w.model()
			for k in ["seq", "quick", "pics"]:
				m.erase(k)
			m["cards"] = m["cards"].map(func(c): return [c["v"], c["on"]])
			out.append([nm, JSON.stringify(m), JSON.stringify(w.W)])
		else:
			out.append([nm, JSON.stringify(main.spielbereich.regal.gs_info()), main.mehr.win_id])
		zu()
	return out


func _punkte_aller() -> Dictionary:
	var d := {}
	for id in MENUES:
		var w: Control = await oeffne(id)
		var reiter := []
		for t in w.find_children("*", "TabContainer", true, false):
			for i in t.get_tab_count():
				reiter.append(t.get_tab_title(i))
			if UI.kacheln:
				var kn := w.find_children("*", "Button", true, false).filter(func(b): return b.has_meta("k_reiter")).map(func(b): return b.text)
				eq("Reiter als Knöpfe " + id, kn, reiter)
		d[id] = [reiter] + menuepunkte(w).map(func(n): return _art(n) + " " + name_von(n))
		zu()
		await pause(0.05)
	return d


func _test() -> void:
	schritt("Klassisch und Liste vorher")
	if main.gamewiz.get("_kopf") != null:
		main.gamewiz._kopf[1].custom_minimum_size = Vector2(44, 44)        # (fenster_waechter.gd does it at some time while it pops up, in every style)
	await _abbilder(0.4)                                             # (once through: after it nothing changes any more by itself, e.g. the × gets
	                                                                 # 44 px and fenster_waechter.gd has moved the windows on the phone)
	var vorher := await _abbilder()
	main.set_stil("classic")
	await groesse(Vector2i(390, 844))
	var p_kl := await _punkte_aller()
	for id in MENUES:
		ok("Menüpunkte gefunden: %s (%d)" % [id, p_kl[id].size()], p_kl[id].size() > (1 if id != "sachen5" else 0))
	var wirk := ["wiz0own", "wiz1", "wiz2", "wiz3", "slot", "figur", "level"]
	var w_kl := {}
	for id in wirk:
		w_kl[id] = await _wirkung(id)
	schritt("Kacheln: Menüpunkte und Wirkung")
	main.set_stil("kacheln")
	await pause(0.5)
	var p_ka := await _punkte_aller()
	for id in MENUES:
		gleich("Menüpunkte " + id, p_kl[id], p_ka[id])
	for id in wirk:
		ok("Wirkung geprüft: %s (%d)" % [id, w_kl[id].size()], w_kl[id].size() >= 3)
		gleich("Wirkung " + id, w_kl[id], await _wirkung(id))
	await _einzeln()
	for f in [["dark", Vector2i(390, 844)], ["light", Vector2i(390, 844)], ["dark", Vector2i(844, 390)], ["dark", Vector2i(1280, 800)], ["light", Vector2i(1280, 800)]]:
		main.mehr.set_theme(f[0])
		await groesse(f[1])
		for id in MENUES:
			var w: Control = await oeffne(id)
			await pause(0.3)
			_sauber("%s %d × %d %s" % [id, f[1].x, f[1].y, f[0]], w)
			var x := schliessen(w)
			if x != null:
				x.pressed.emit()
				await pause(0.05)
				ok(id + ": × schliesst", not is_instance_valid(w) or w.is_queued_for_deletion() or not w.visible)
			zu()
			await pause(0.05)
	main.mehr.set_theme("dark")
	schritt("fünf Sprachen am Handy")
	var alt: String = T.lang()
	await groesse(Vector2i(360, 740))
	node_added.connect(_zaehle)                                      # (a bar that came and went without end: with a wide font the program stood
	for l in ["fr", "it", "rm", "en"]:                               # still for a minute in «level» fr, 17 000 changes in one frame)
		T.set_lang(l)
		main.set_stil("kacheln")
		for id in ["vorlagen0", "vorlagen1", "vorlagen2", "buch", "slot", "figur", "level"]:
			_wechsel = 0
			var w: Control = await oeffne(id)
			ok("%s %s: Rollbalken kommt zur Ruhe (%d Wechsel)" % [id, l, _wechsel], _wechsel < 60)
			_zeilen("%s %s" % [id, l], w)
			ok("%s %s: nicht verkleinert" % [id, l], w.scale.x > 0.999)
			zu()
	T.set_lang(alt)
	node_added.disconnect(_zaehle)
	schritt("Klassisch und Liste nachher")
	var nachher := await _abbilder()
	for k in vorher:
		gleich("Aussehen wie vorher: " + k, vorher[k][0], nachher[k][0])
		gleich("Punkte wie vorher: " + k, vorher[k][1], nachher[k][1])


func _einzeln() -> void:
	"""tiles that are drawn anew: their function (scene, map, a tap for the whole text, more / less runs)"""
	schritt("Kacheln: einzelne Wirkungen")
	var w: Control = await oeffne("vorlagen0")
	for n in menuepunkte(w):
		if name_von(n) == T.t(main.Scenes.name_of("vorlage")):
			n.pressed.emit()
	await pause(1.0)
	eq("Kachel «Meine Vorlage» lädt die Szene", main.scene, "vorlage")
	main.set_scene("camping")
	await pause(1.0)
	zu()
	w = await oeffne("vorlagen1")
	ok("Ganze Orte offen", not menuepunkte(w).is_empty())
	if not menuepunkte(w).is_empty():
		menuepunkte(w)[0].pressed.emit()
	await pause(0.2)
	ok("«Karte öffnen» öffnet die Karte", main.karte.visible and not main.templates.visible)
	zu()
	w = await oeffne("vorlagen1")
	for e in [["vorlagen1", main.templates.PLACES], ["vorlagen2", main.templates.KITS]]:
		w = await oeffne(e[0])
		eq("Namen der Kacheln " + e[0], Kacheln.alle(w).filter(func(n): return n is Panel and n.has_meta("k_name") and n.is_visible_in_tree()).map(func(n): return n.get_meta("k_name")),
				e[1].map(func(x): return T.t(x[0])))
	w = await oeffne("vorlagen1")
	var tafel: Panel = null
	for n in Kacheln.alle(w):
		if n is Panel and n.has_meta("k_innen") and n.is_visible_in_tree() and n.get_index() == 1:
			tafel = n
	ok("Kachel mit langem Text", tafel != null)
	if tafel != null:
		var l: Label = tafel.get_meta("k_innen").get_child(1)
		ok("gekürzt: " + l.text, l.text.ends_with("…"))
		for p in [true, false]:
			var ev := InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_LEFT
			ev.pressed = p
			tafel.gui_input.emit(ev)
		await pause(0.2)
		eq("Antippen zeigt den ganzen Text", l.text, str(l.get_meta("voll")))
		ok("… und Platz dafür", l.size.y >= l.get_minimum_size().y - 1.0 and l.get_line_count() > 2)
	zu()
	w = await oeffne("sachen0")
	var b: Button = main.inventar._tiles["fox"]
	b.pressed.emit()
	await pause(0.1)
	eq("Kachel wählt den Besucher", main.place_kind, "fox")
	eq("… und ist blau", (b.get_theme_stylebox("normal") as StyleBoxFlat).bg_color, UI.ka("akz"))
	main.inventar._search.text = "zelt"
	main.inventar._search.text_changed.emit("zelt")
	ok("Suche zeigt nur Treffer", not b.visible)
	main.inventar._search.text = ""
	main.inventar._search.text_changed.emit("")
	zu()
	main.inventar.add_object(main.inventar.Obj.kinds()[0], Vector3(8, 0, 8), 0.0)
	w = await oeffne("sachen5")
	eq("In der Szene: Zeile und Knöpfe", menuepunkte(w).map(func(n): return name_von(n)), ["Suchen (z. B. Zelt, Koffer, Hund, Auto) …", "Alle entfernen", "Weg"])
	menuepunkte(w)[2].pressed.emit()
	await pause(1.0)
	eq("«Weg» entfernt", main.inventar.placed.get("camping", []).size(), 0)
	zu()
	w = await oeffne("pruef")
	var vor: float = main.pruef.reps.value
	for n in Kacheln.alle(w):
		if n is Button and n.text == "+" and n.has_meta("k_zusatz"):
			n.pressed.emit()
	eq("«+» zählt die Wiederholungen", main.pruef.reps.value, vor + 1)
	main.pruef.reps.value = vor
	main.templates._say("")
	var cb: CheckBox = main.pruef.plan_cbs["hard"]
	var war: bool = cb.button_pressed
	for p in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = p
		cb.get_parent()._gui_input(ev)
	eq("das Feld schaltet den Testlauf", cb.button_pressed, not war)
	cb.button_pressed = war
	zu()


func _run() -> void:
	await bereit()
	if _arg("--bilder", "") != "":
		await _bilder(_arg("--bilder", ""))
		quit(0)
		return
	if _arg("--abbild", "") != "":
		var f := FileAccess.open(_arg("--abbild", ""), FileAccess.WRITE)
		f.store_string(JSON.stringify(await _abbilder(), " "))
		quit(0)
		return
	schritt("Beginn")
	await _test()
	if errs.is_empty():
		print("Rollbalken gemessen: ", _balken)
		print("Kacheln-K2-Test OK")
	for e in errs:
		printerr("SCRIPT ERROR: Kacheln-K2-Test: " + str(e).left(700))
	quit(0 if errs.is_empty() else 1)
