extends "sim_stil_test.gd"
## Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35): Pausenmenüs der Spiele, Fundbuch, Figur, Rucksack mit Tagestouren · Werkstatt,
## Roboter-Labor, Entwickler, Kinder-Modus, TV (kacheln_fenster.gd, kachel_knopf.gd). Hilfen: sim_stil_test.gd.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k3_test.gd" -- --no-update --no-tour
## Dieser Teil: Kinder, TV, Entwickler, Werkstatt; dazu sim_kacheln_k3b_test.gd und sim_kacheln_k3c_test.gd (gemeinsamer Code nur hier).
##   nur einige: --nur kit,fundbuch · Bilder (nicht headless): --bilder ORDNER [--stile apple,kacheln]
## Je Menü, während es offen ist: Klassisch -> Liste -> Kacheln -> Liste -> Klassisch; dieselben Punkte in derselben Reihenfolge mit denselben
## Funktionen; Klassisch und Liste danach genau wie vorher; in Kacheln bei 390 × 844, 844 × 390 und 1280 × 800, dunkel und hell: Tippflächen
## ab 44 px, Kontrast ab 4,5 : 1, nichts durchsichtig, Texte in Kacheln höchstens zwei Zeilen, sichtbares ×, nichts ragt aus dem Bild.
## CI: --fixed-fps 60
## Ende: «Kacheln-K3-Test OK» oder «SCRIPT ERROR: Kacheln-K3-Test: …».

const GR := {"handy": Vector2i(390, 844), "quer": Vector2i(844, 390), "pc": Vector2i(1280, 800)}
const MENUES := ["kinder", "tv", "dev", "werkstatt", "werkseite", "labor", "figur", "figur_sack", "rucksack", "touren", "local", "maggie", "hospiz", "kit", "fundbuch"]
# three files, about five minutes each (all fifteen in one were too long for the CI): this one, …_k3b_test.gd and …_k3c_test.gd
const TEILE := {"K3": ["kinder", "tv", "dev", "werkstatt", "werkseite"], "K3b": ["labor", "figur", "figur_sack", "rucksack", "touren"],
		"K3c": ["local", "maggie", "hospiz", "kit", "fundbuch"]}
# menus that have no × today (reported, not added): what closes them instead
const OHNE_X := {"kinder": "Umschalter Erwachsene", "tv": "Taste T", "dev": "× der Fensterleiste", "figur": "Fertig", "figur_sack": "Fertig",
		"local": "Weiterspielen", "kit": "Weiterspielen"}
const NUR_PC := ["dev"]                  # (floating windows are off on the phone: fenster.gd handy_hide)

var bilder := ""
var nur: Array = []
var zahl := {}
var _balken := 0                         # how many scroll bars were measured


func teil() -> String:
	"""which part of TEILE this file tests"""
	return "K3"


func _initialize() -> void:
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("Kacheln-K3-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	DirAccess.remove_absolute(data.path_join("bergtal_horror.json"))
	super()


func schritt(t: String) -> void:
	print("  %.1f s  %s" % [Time.get_ticks_msec() / 1000.0, t])


func ruhe(n := 12) -> void:
	for i in n:
		await process_frame


func bis(f: Callable, secs: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < secs * 1000.0:
		if f.call():
			return true
		await process_frame
	return bool(f.call())


func punkte(n: Node, out := []) -> Array:
	"""like sim_stil_test.gd, a tile keeps its whole text in «k_text»"""
	if n is Button and n.has_meta("k_text"):
		var t := "Button " + str(n.get_meta("k_text"))
		for c in n.get_signal_connection_list("pressed"):
			t += " pressed>" + str((c.callable as Callable).get_method())
		out.append(t)
		return out
	if n is Control and not n.visible and not (n is BaseButton):
		return out
	if n is BaseButton:
		var nm := str(n.get("text"))
		if nm == "":
			nm = main._mod("menues")._first_label(n)
		var t2 := n.get_class() + " " + nm
		if n is OptionButton:
			t2 = n.get_class()
			for i in n.item_count:
				t2 += "|" + n.get_item_text(i)
		for sg in ["pressed", "toggled", "item_selected"]:
			if n.has_signal(sg):
				for c in n.get_signal_connection_list(sg):
					t2 += " " + sg + ">" + str((c.callable as Callable).get_method())
		out.append(t2)
	elif n is HSlider or n is LineEdit:
		out.append(n.get_class() + " " + str(n.get("placeholder_text")))
	for c in n.get_children():
		punkte(c, out)
	return out


# ---- the menus: open and give back [the window, …] ------------------------------------------------------------------------------------
func auf(m: String) -> Control:
	match m:
		"kinder":
			main.show_panel(true)
			if not main.kids_on:
				main.kids_on = true
				main._apply_kids()
			if main.handy.on:
				main.handy._panel(true)
			return main.kids
		"tv":
			main.tv.set_on(true, false)
			await wait(0.8)
			return main.tv
		"dev":
			main.dev_area = true                                  # (MoveEye's «Entwickler-Bereich» on)
			main.mehr.dev.open()
			main.mehr.dev.extra.show_tab("schalter")
			return main.mehr.dev.panel
		"werkstatt", "werkseite":
			main.werkstatt.mehr = main.mehr
			main.werkstatt.open()
			main.werkstatt.set_tab("montage" if m == "werkstatt" else "teile")
			await wait(0.5)
			return main.werkstatt.win
		"labor":
			main.roboter.mehr = main.mehr
			main.roboter.open()
			await wait(0.5)
			main.roboter.set_panel(true)
			return main.roboter._w["panel"]
		"figur", "figur_sack":
			var g = main.explore.person.gestalten
			g.reiter = "gesicht" if m == "figur" else "rucksack"
			g._auf = {"Regler": true}
			g.panel.custom_minimum_size = Vector2.ZERO          # (known, reported in sim-35: turned from upright, the window stays as high as before)
			g.zeigen(true)
			return g.panel
		"rucksack":
			main.explore.person.sachen.menu(true)
			return main.explore.person.sachen._menu
		"touren":
			main.explore.person.sachen.menu(true)
			main.explore.person.sachen.tu("touren")
			return main.explore.person.sachen._menu
		"local":
			main.localplay._open_menu()
			return main.localplay.menu_box
		"maggie":
			main.maggie._pause()
			return main.maggie._card
		"hospiz":
			main.horror._set_pause(true)
			return main.horror._card
		"kit":
			main.kit.pause(true)
			return main.kit.hud._menu
		"fundbuch":
			main.kit.pause(true)
			main.kit.hud.fundbuch(true)
			return main.kit.hud._menu
	return null


func fenster_von(m: String) -> Control:
	"""the window now (a pause card is built anew by some switches)"""
	match m:
		"maggie":
			return main.maggie._card
		"hospiz":
			return main.horror._card
	return _win


func zu(m: String) -> void:
	match m:
		"kinder":
			main.kids_on = false
			main._apply_kids()
			main.handy._panel(false)
		"tv":
			main.tv.set_on(false, false)
		"dev":
			main.mehr.dev.close()
		"werkstatt", "werkseite":
			main.werkstatt.close()
		"labor":
			main.roboter.close()
		"figur", "figur_sack":
			main.explore.person.gestalten.zeigen(false)
		"rucksack", "touren":
			main.explore.person.sachen.menu(false)
		"local":
			main.localplay._close_menu()
		"maggie":
			main.maggie._unpause()
		"hospiz":
			main.horror._set_pause(false)
		"kit":
			main.kit.pause(false)
		"fundbuch":
			main.kit.hud.fundbuch(false)
			main.kit.pause(false)


func vorher(m: String) -> bool:
	"""the game the menu belongs to runs (once for all its menus)"""
	if m in ["figur", "figur_sack", "rucksack", "touren"]:
		if main.explore.on and main.explore.person_on():
			return true
		main.set_scene("bergtal")
		await wait(1.0)
		main.explore.frei_erkunden()
		var da: bool = await bis(func(): return main.explore.person != null and main.explore.person.ok() and bool(main.explore.person.active), 90.0)
		await wait(1.0)
		return da
	match m:
		"local":
			main.explore.set_on(false)
			main.gamewiz.apply_preset("kids_pc")
			main.game.set_bots(2)
			main.localplay.start("runner")
			await wait(1.5)
			return main.localplay.on if "on" in main.localplay else true
		"maggie":
			main.localplay.stop()
			main.maggie.control({"do": "reset"})
			main.maggie.control({"do": "region", "id": "herbst"})
			var da: bool = await bis(func(): return main.maggie.running and str(main.maggie.phase) in main.maggie.WALK, 120.0)
			return da
		"hospiz":
			main.maggie.stop()
			await wait(1.0)
			main.horror.set_password("nur-ein-test-1")
			main.horror.command({"do": "start", "chapter": 1, "strength": 0.0})
			var da: bool = await bis(func(): return main.horror.running and str(main.horror.phase) == "intro", 90.0)
			main.horror.filme.ueberspringen()
			await wait(0.5)
			main.horror.command({"do": "go"})
			await wait(0.5)
			return da
		"kit":
			main.horror.stop()
			await wait(0.5)
		"fundbuch":
			if main.kit != null and main.kit.running:
				return true
	if m in ["kit", "fundbuch"]:
		preload("res://scripts/spielstand.gd").set_setting("k_stand", [{"fertig": [1], "funde": {"1": ["dose", "stamm1"]}}])
		main.control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
		var da: bool = await bis(func(): return main.kit != null and main.kit.running and main.kit.phase in ["film", "spiel"], 120.0)
		for i in 8:
			if main.kit.phase == "film":
				main.control({"action": "kit", "do": "skip"})
				await wait(0.5)
		return da
	return true


# ---- one menu ----------------------------------------------------------------------------------------------------------------------
var _win: Control = null


func groesse(g: String) -> void:
	root.size = GR[g]
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_size(GR[g])
	await ruhe(8)
	main.handy.set_mode("tablet" if g == "pc" else "phone")
	await ruhe(8)


func im_bild(was: String, w: Control) -> void:
	var vs := root.get_visible_rect().grow(1.0)
	ok("%s: Fenster im Bild %s" % [was, w.get_global_rect()], vs.encloses(w.get_global_rect()) or _m == "kinder")     # (kinder: a page that scrolls)
	ok("%s: Fenster in seiner Grösse, nicht verkleinert (%.2f)" % [was, w.get_global_transform().get_scale().x], w.get_global_transform().get_scale().x > 0.99)
	for n in Kacheln.alle(w):
		if n is Control and n.is_visible_in_tree() and (n is BaseButton or n is Label or n is HSlider or n is LineEdit) and n.size.x > 1.0:
			var r: Rect2 = n.get_global_rect()
			if r.position.x < -1.0 or r.end.x > vs.size.x:
				errs.append("%s: ragt seitlich hinaus %s «%s» %s" % [was, n.get_class(), str(n.get("text")).left(30), r])
				continue
			var p: Node = n.get_parent()                         # (cut by a list that does not scroll sideways = not readable)
			while p != null and p != w and not (p is ScrollContainer):
				p = p.get_parent()
			if p is ScrollContainer and (r.position.x < p.get_global_rect().position.x - 1.5 or r.end.x > p.get_global_rect().end.x + 1.5):
				errs.append("%s: von der Liste abgeschnitten %s «%s» %s in %s" % [was, n.get_class(), str(n.get("text")).left(30), r, p.get_global_rect()])


func zweizeilig(was: String, w: Control) -> void:
	for n in Kacheln.alle(w):
		if n is Label and n.is_visible_in_tree() and n.text != "" and not n.has_meta("chev_hook"):
			var p: Node = n.get_parent()
			while p != null and not (p is Feld):
				p = p.get_parent()
			if p != null and p.art in ["kachel", "kurz", "schalter"]:
				ok("%s: «%s» hat %d Zeilen" % [was, n.text.left(40), n.get_line_count()], n.get_line_count() <= 2)
		elif n is CheckButton and n.is_visible_in_tree() and n.text != "" and n.size.y > 72.0:
			errs.append("%s: Schalter «%s» braucht mehr als zwei Zeilen (%s)" % [was, n.text, n.size])


func kreuz(m: String, was: String, w: Control) -> void:
	var da := false
	for n in Kacheln.alle(w):
		if n is Button and n.is_visible_in_tree() and (str(n.text).strip_edges().left(1) in ["×", "✕"] or n.has_meta("k_x")):
			da = true
	ok("%s: sichtbares ×" % was, da or OHNE_X.has(m))
	if OHNE_X.has(m):
		ok("%s: × ist jetzt da, OHNE_X nachführen" % was, not da)


func reiter(was: String) -> void:
	"""every tab of the workshop fits the phone (the wiring plan, 960 px wide, made the whole window small)"""
	for t in main.werkstatt.TABS:
		main.werkstatt.set_tab(t[0])
		await ruhe(60)                                       # (fenster_waechter.gd looks every half second)
		im_bild("%s Reiter %s" % [was, t[0]], _win)
		_balken += rollbalken("%s Reiter %s" % [was, t[0]], _win)
	main.werkstatt.set_tab("teile")
	await ruhe(60)


func labor_rand(was: String, schmal: bool) -> void:
	"""upright phone: nothing of the view looks out beside the panel, and its own chip leads back to the view"""
	var chip: Button = main.roboter._w["chip_schmal"]
	var sicht: Control = main.roboter._w["area"]
	eq(was + ": Ansicht neben dem Bedienfeld", sicht.is_visible_in_tree(), not schmal)
	eq(was + ": Knopf «Bedienfeld» im Bedienfeld", chip.is_visible_in_tree(), schmal)
	if schmal:
		eq(was + ": Bedienfeld so breit wie das Bild", _win.get_global_rect().size.x, root.get_visible_rect().size.x)
		chip.pressed.emit()
		await ruhe(4)
		ok(was + ": Knopf führt zur Ansicht", sicht.is_visible_in_tree() and not _win.is_visible_in_tree())
		main.roboter.set_panel(true)
		await ruhe(4)


func bild_von(m: String) -> Control:
	return main.tv.side if m == "tv" else _win              # (tv: without the clock)


func aussen(m: String, g: String) -> Array:
	"""the look as data. kinder on the phone: without places and sizes - the head of the panel is wider than the phone in «Klassisch» and
	«Liste» and pushes it out by some points, more or less after each change (known, reported in sim-35; not this menu)"""
	if m in ["rucksack", "touren"]:                           # (one long name wraps or not depending on the height the menu had before)
		main.explore.person.sachen._menu_scroll.custom_minimum_size.y = 700.0
		main.explore.person.sachen._menu_bauen()
		await ruhe(14)
	elif m == "kinder":                                       # (built while everything has its width)
		main.kids._build()
		await ruhe(14)
	elif m in ["maggie", "hospiz", "werkstatt", "werkseite"]: # (from «Klassisch» to «Liste» the card keeps some points of air: as small as it can;
		# werkstatt: the title of «Liste» is wider, fenster_waechter.gd takes the air away only at its next look, up to a second later)
		_win.reset_size()
		await ruhe(6)
	var l := abbild(bild_von(m))
	if m == "kinder" and g != "pc":
		var re := RegEx.create_from_string(" (true|false) \\([-0-9., ]+\\) \\([-0-9., ]+\\)")
		l = l.map(func(t): return re.sub(t, ""))
	return l


func namen(l: Array) -> Array:
	return super(l).map(func(t): return str(t).to_lower())      # (a heading in capitals is written normally in «Kacheln»)


func stellen(v: String) -> Control:
	main.set_stil(v)
	await ruhe(14)
	if _m == "dev":
		await wait(1.2)                                       # (devtool_extra.gd fits the map to the window every 0.5 s)
	_win = fenster_von(_m)
	return _win


var _m := ""


func menue(m: String) -> void:
	_m = m
	schritt("== " + m)
	if not await vorher(m):
		errs.append(m + ": das Spiel dazu startet nicht")
		return
	for g in GR:
		if m in NUR_PC and g != "pc":
			continue
		main.set_stil("classic")
		main.mehr.set_theme("dark")
		await groesse(g)
		_win = await auf(m)
		if _win == null:
			errs.append(m + ": geht nicht auf")
			return
		await ruhe(90)                                       # (fenster_waechter.gd looks at a new window after a moment)
		var was := "%s %s" % [m, g]
		if bilder != "":
			await fotos(m, g)
			zu(m)
			await ruhe()
			continue
		await stellen("apple")                               # (once there and back without «Kacheln»: what is built anew stands as after every change)
		await stellen("classic")
		var kl: Array = await aussen(m, g)
		var p0 := namen(punkte(_win))
		var f0 := punkte(_win).map(func(t): return str(t).count(">"))
		if g == "handy":
			zahl[m] = p0.size()
		await stellen("apple")
		var li: Array = await aussen(m, g)
		await stellen("kacheln")
		gleich(was + ": dieselben Punkte", p0, namen(punkte(_win)))
		eq(was + ": angeschlossene Funktionen", punkte(_win).map(func(t): return str(t).count(">")), f0)
		for th in ["dark", "light"]:
			main.mehr.set_theme(th)
			await ruhe(20)
			_win = fenster_von(m)
			aussehen("%s %s" % [was, th], _win, 5 if m in ["local", "tv"] else 6)      # (the smallest menus have five)
			im_bild("%s %s" % [was, th], _win)
			_balken += rollbalken("%s %s" % [was, th], _win)
			zweizeilig("%s %s" % [was, th], _win)
			kreuz(m, "%s %s" % [was, th], _win)
			if m in ["werkstatt", "werkseite"] and g == "handy":
				var r: Rect2 = _win.get_global_rect()
				ok("%s %s: Fenster mit Luft links und rechts %s" % [was, th, r], r.position.x > 7.5 and r.end.x < root.get_visible_rect().size.x - 7.5)
			if m == "labor":
				await labor_rand("%s %s" % [was, th], g == "handy")
		main.mehr.set_theme("dark")
		await ruhe()
		await stellen("apple")
		gleich(was + ": Liste nach Kacheln", li, await aussen(m, g))
		await stellen("classic")
		gleich(was + ": Klassisch danach", kl, await aussen(m, g))
		if m == "werkseite" and g != "pc":                   # (after the comparisons: a tab seen once keeps its state)
			await stellen("kacheln")
			await reiter(was)
			await stellen("classic")
		zu(m)
		await ruhe()


func fotos(m: String, g: String) -> void:
	for st in _arg("--stile", "apple,kacheln").split(","):
		for th in (["dark", "light"] if st == "kacheln" else ["dark"]):
			main.mehr.set_theme(th)
			await stellen(st)
			await ruhe(20)
			RenderingServer.render_loop_enabled = true
			for i in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			var nm := "%s_%s_%s_%s" % [m, g, {"apple": "liste"}.get(st, st), {"dark": "dunkel", "light": "hell"}[th]]
			root.get_texture().get_image().save_png(bilder.path_join(nm + ".png"))
			print("Bild ", nm, " ", _win.get_global_rect())
			RenderingServer.render_loop_enabled = false
	main.mehr.set_theme("dark")


func wait(s: float) -> void:
	await create_timer(s).timeout


func _run() -> void:
	bilder = _arg("--bilder", "")
	var alle := []
	for t in TEILE:
		alle.append_array(TEILE[t])
	eq("jedes Menü steht genau einmal in den drei Teilen", alle, MENUES)
	nur = Array(_arg("--nur", ",".join(TEILE[teil()])).split(","))     # (--nur: any of the fifteen, in every file)
	for m in nur:
		ok("Menü «%s» gibt es" % m, m in MENUES)
	if bilder != "":
		DirAccess.make_dir_recursive_absolute(bilder)
		RenderingServer.render_loop_enabled = false
	for _i in 900:
		if main.get("ui_root") != null and main.get("mehr") != null and main.get("handy") != null and main.get("kids") != null and main.get("localplay") != null:
			break
		await wait(0.1)
	main.mini_box.auto = false
	if main.mini_box.mini:
		main.mini_box.leave()
	main.eco_idle = false
	await wait(2.0)
	if main.get("news") != null:
		main.news.close()
	for m in MENUES:
		if m in nur:
			await menue(m)
	main.set_stil("classic")
	print("Punkte je Menü: ", zahl)
	print("Rollbalken gemessen: ", _balken)
	if errs.is_empty():
		print("Kacheln-%s-Test OK" % teil())
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Kacheln-%s-Test: " % teil() + str(e))
		quit(1)
