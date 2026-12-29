extends "sim_stil_test.gd"
## Nr. sim-35, Block 1 und 2: Stil «Kacheln» für die Blätter am Handy (Szene, Tageszeit, Besuch, Schutz), Karte / Gerät / Kamera gross, die
## Leiste unten, die Fenster aus «Mehr» (Anleitung, Selbstdiagnose, Protokoll, Über, Rückmeldung), das ?- und ☰-Menü, Sprache, Neuigkeiten.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k1_test.gd" -- --no-update
## Geprüft je Menü: dieselben Punkte in derselben Reihenfolge mit derselben Wirkung wie «Klassisch»; Klassisch und Liste nach dem Hin- und
## Zurückschalten genau wie vorher; in Kacheln (Handy hoch, quer, schmal, PC; dunkel und hell) Tippflächen ab 44 px, Kontrast ab 4,5 : 1, keine
## durchsichtigen Flächen, sichtbares ×, alles im Bild und nichts verkleinert, Texte der Felder höchstens zwei Zeilen (5 Sprachen),
## 8 px Luft vor dem Rollbalken. Ende: «Kacheln-K1-Test OK» oder «SCRIPT ERROR: Kacheln K1: …» (Exit 0 / 1).

const T = preload("res://scripts/i18n.gd")
const BLAETTER := ["scene", "time", "visit", "protect"]
const GROSS := ["map", "geraet", "kameras"]
const FENSTER := ["help", "diag", "log", "about", "fehler", "feedback", "news", "frage", "burger", "sprache"]
const GROESSEN := {"hoch": Vector2i(390, 844), "quer": Vector2i(844, 390), "schmal": Vector2i(360, 740), "pc": Vector2i(1280, 800)}


func zu() -> void:
	main.mehr.close_window()
	main.mehr.close_menu()
	main.mehr.feedback.visible = false
	main.kopf.close_pop()
	main.news.close()
	main.handy.close()
	main.handy.show_win(main.handy.big_id, false)
	await process_frame
	await process_frame


func auf(m: String) -> Control:
	"""open one menu; returns its window"""
	await zu()
	var h = main.handy
	match m:
		"scene", "time", "visit", "protect":
			h._sheet(m)
		"map", "geraet", "kameras":
			h.show_win(m, true)
		"help", "diag", "log", "about":
			main.mehr.open_window(m)
		"fehler":
			main.mehr.open_window("fehler:" + str(load("res://scripts/fehler_hilfe.gd").entries()[0]["id"]))
		"feedback":
			main.mehr.feedback.open("Mehr")
		"news":
			main.news.show_news(main.news.pick(["3.137.0", "3.136.0"]))
		"frage":
			main.kopf.press("help", main.kopf.btns["help"])
			main.mehr._menu_out = 1e9
		"burger":
			main.kopf.press("menu", main.kopf.btns["menu"])
			main.kopf._pop_out = 1e9
		"sprache":
			main.kopf.press("lang", main.kopf.btns["menu"])
			main.kopf._pop_out = 1e9
	await wait(0.4)
	main.sym_node.sweep(root)                              # (the drawn symbols instead of emoji: otherwise only every 1.5 s)
	await process_frame
	return fenster(m)


func fenster(m: String) -> Control:
	if m in BLAETTER:
		return main.handy.sheet
	if m in GROSS:
		return main.handy.big
	return {"feedback": main.mehr.feedback, "news": main.news, "frage": main.mehr._menu, "burger": main.kopf._pop, "sprache": main.kopf._pop}.get(m, main.mehr.win)


func ist_x(b: Button) -> bool:
	return b.text == "✕" or (b.text == "" and b.tooltip_text.begins_with("Schliessen"))


func knoepfe(w: Node) -> Array:
	"""the visible buttons of a menu in their order (without the ×)"""
	return Kacheln.alle(w).filter(func(n): return n is BaseButton and n.is_visible_in_tree() and not (n is Button and ist_x(n)))


func name_von(b: BaseButton) -> String:
	"""the name one reads: its text, or the first line in it / in its card («Morgen» · «07:00» = «Morgen 07:00», the tooltip has both)"""
	var t := str(b.get("text")).strip_edges()
	if t == "":
		var ort: Node = b
		if b.get_child_count() == 0 and b.get_parent() is PanelContainer:   # (the classic row: the button lies over its card)
			ort = b.get_parent()
		for l in Kacheln.alle(ort):
			if l is Label and l.text != "" and t == "":
				t = l.text
		if b.has_meta("k_an") and b.tooltip_text.begins_with(t.trim_prefix("● ").trim_suffix(" …")):
			t = b.tooltip_text.get_slice(": ", 0)
	return t.trim_prefix("● ")


func liste(w: Node) -> Array:
	return knoepfe(w).map(func(b): return name_von(b) + "  >" + ",".join(b.get_signal_connection_list("pressed").map(func(c): return str((c.callable as Callable).get_method()))))


func druck(w: Node, name: String) -> void:
	for b in knoepfe(w):
		if name_von(b) == name:
			b.pressed.emit()
			return
	errs.append("Knopf «%s» fehlt" % name)


func ohne_ort(a: Array) -> Array:
	"""the look without places and sizes (windows with values that change all the time), every kind once"""
	var r := RegEx.create_from_string("\\([^)]*\\)")
	var out := {}
	for z in a:
		var t := r.sub(str(z), "", true)
		out[t.get_slice(" ", 0) + " " + t.get_slice("min", 1)] = true
	var l := out.keys()
	l.sort()
	return l


var _log: Array = []


func bild(m: String) -> Array:
	if m == "log":                                         # (every change of the look writes an entry, others leave the list: always the same ones)
		main.mehr.protokoll.set_process(false)
		if _log.is_empty():
			_log = main.mehr.protokoll.items.duplicate(true)
		main.mehr.protokoll.items = _log.duplicate(true)
	var w := await auf(m)
	if m == "feedback":                                    # (its check boxes know their height only when it opens again, in every style)
		w = await auf(m)
	if w == null:
		errs.append("%s geht nicht auf" % m)
		return []
	var a := abbild(w)
	if m == "help":                                        # (its place depends on when fenster_waechter.gd makes the × bigger)
		a[0] = a[0].replace(str(w.position.round()), "")
	return ohne_ort(a) if m in ["diag", "log", "about", "fehler", "visit", "kameras"] else a


func groesse(g: String) -> void:
	root.size = GROESSEN[g]
	main.handy.set_mode("tablet" if g == "pc" else "phone")
	await wait(0.8)
	main.show_panel(g == "pc")
	await wait(0.3)


func pruefe(was: String, m: String, w: Control) -> void:
	if w == null or not w.is_visible_in_tree():
		errs.append(was + ": nicht offen")
		return
	var n0 := errs.size()
	aussehen(was, w)
	if errs.size() > n0 and str(errs[-1]).contains("Texte gefunden"):   # (Karte, Gerät, Sprache, Leiste: few texts)
		errs.pop_back()
	if w == main.handy.bar:
		return
	var vs := Rect2(Vector2.ZERO, main.handy.view_size())
	ok("%s: ragt hinaus %s" % [was, w.get_global_rect()], vs.grow(0.5).encloses(w.get_global_rect()))
	eq(was + ": nicht verkleinert", w.scale, Vector2.ONE)
	ok(was + ": sichtbar", w.modulate.a == 1.0)
	var x: Button = null
	for b in Kacheln.alle(w):
		if b is Button and ist_x(b) and b.is_visible_in_tree():
			x = b
	ok(was + ": × fehlt", x != null)
	if x != null:
		ok(was + ": × im Bild und 44 px", vs.encloses(x.get_global_rect()) and minf(x.size.x, x.size.y) >= 44.0)
	for n in Kacheln.alle(w):
		if n is ScrollContainer and n.is_visible_in_tree():
			var sb: VScrollBar = n.get_v_scroll_bar()
			var inh := (n as ScrollContainer).get_child(0) as Control
			if inh != null and n.horizontal_scroll_mode == ScrollContainer.SCROLL_MODE_DISABLED:
				ok("%s: Inhalt breiter als die Liste (%s in %s)" % [was, inh.size.x, n.size.x], inh.size.x <= n.size.x + 0.5)
			if sb.is_visible_in_tree() and inh != null:
				var luft: float = sb.global_position.x - (sb.get_theme_stylebox("grabber") as StyleBoxFlat).expand_margin_left - inh.get_global_rect().end.x
				ok("%s: Luft vor dem Rollbalken %s" % [was, luft], luft >= 8.0)
		if n is Control and n.is_visible_in_tree() and n.size.x > 1.0 and not (n is ScrollBar):
			var r: Rect2 = n.get_global_rect()
			ok("%s: seitlich hinaus %s «%s» %s" % [was, n.get_path(), str(n.get("text")).left(20), r], r.position.x >= w.global_position.x - 0.5 and r.end.x <= w.get_global_rect().end.x + 0.5)
	zeilen(was, w)


func zeilen(was: String, w: Node) -> void:
	"""texts in fields: at most two lines each, no word cut, everything of it inside its field"""
	for f in Kacheln.alle(w):
		if f is Feld and f.is_visible_in_tree() and f.art in ["kachel", "kurz"]:
			for l in Kacheln.alle(f):
				if l is Label and l.text != "" and not l.has_meta("chev_hook") and l.is_visible_in_tree():
					ok("%s: %d Zeilen «%s»" % [was, l.get_line_count(), l.text], l.get_line_count() <= 2)
					var fo: Font = l.get_theme_font("font")
					for wort in l.text.split(" "):
						var wb := fo.get_string_size(wort, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x
						ok("%s: Wort «%s» %.0f breiter als %.0f" % [was, wort, wb, l.size.x], wb <= l.size.x + 0.5)
					ok("%s: «%s» ragt aus dem Feld" % [was, l.text], f.get_global_rect().grow(0.5).encloses(l.get_global_rect()))


func _run() -> void:
	for _i in 900:
		if main.get("news") != null and main.get("mehr") != null and main.get("handy") != null and main.get("kids") != null and main.get("kopf") != null and main.get("statusled") != null:
			break
		await wait(0.1)
	main.mini_box.auto = false
	if main.mini_box.mini:
		main.mini_box.leave()
	main.eco_idle = false
	main.auto_visitors = false
	await wait(3.0)
	main.weather = "clear"
	await _vergleich()
	await _wirkung()
	await _aussehen()
	await _sprachen()
	await zu()
	main.set_stil("classic")
	if errs.is_empty():
		print("Kacheln-K1-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Kacheln K1: " + str(e))
		quit(1)


# ---- 1. the same points; «Klassisch» and «Liste» are what they were ------------------------------------------------------------------
func _vergleich() -> void:
	for g in ["hoch", "pc"]:
		await groesse(g)
		if g == "hoch":
			main.handy._panel(false)
		var menues: Array = (BLAETTER + GROSS if g == "hoch" else []) + FENSTER
		var vorher := {}
		var namen_ := {}
		for st in ["classic", "apple", "kacheln", "apple", "kacheln", "classic"]:
			main.set_stil(st)
			await wait(0.4)
			for m in menues:
				if st == "kacheln":
					var w := await auf(m)
					var l := liste(w)
					if m == "diag":                          # (the state decides how many «Hilfe & Beheben»)
						l = l.filter(func(x): return not x.begins_with("Hilfe"))
						namen_[m] = namen_[m].filter(func(x): return not x.begins_with("Hilfe"))
					gleich("%s %s: dieselben Punkte" % [g, m], namen_[m], l)
					continue
				var b := await bild(m)
				if st == "classic" and not namen_.has(m):
					namen_[m] = liste(fenster(m))
					ok("%s %s: Punkte gefunden" % [g, m], namen_[m].size() > 0 or m == "map")
				if vorher.has(st + m):
					gleich("%s %s: %s wie vorher" % [g, m, st], vorher[st + m], b)
				else:
					vorher[st + m] = b
	# the window that is open while the style changes: built anew, the text in the message stays
	await auf("feedback")
	main.mehr.feedback._text.text = "Probe"
	for st in ["kacheln", "apple", "kacheln", "classic"]:
		main.set_stil(st)
		await wait(0.3)
		ok("Rückmeldung offen nach " + st, main.mehr.feedback.visible)
		eq("Rückmeldung: Text bleibt", main.mehr.feedback._text.text, "Probe")
	main.mehr.feedback._text.text = ""
	for m in ["help", "news"]:
		await auf(m)
		main.set_stil("kacheln")
		await wait(0.4)
		ok(m + ": offen nach dem Umschalten", fenster(m) != null and fenster(m).visible)
		main.set_stil("classic")
		await wait(0.2)


# ---- 2. what they do -------------------------------------------------------------------------------------------------------------------
func _wirkung() -> void:
	const Q := preload("res://scripts/quick.gd")
	main.set_stil("kacheln")
	await groesse("hoch")
	for t in Q.TIMES:
		druck(await auf("time"), t[0])
		ok("Zeit " + t[0], absf(fmod(main.hour() - float(t[1]) + 36.0, 24.0) - 12.0) < 0.2)
	for t in Q.WEATHER:
		druck(await auf("time"), t[0])
		eq("Wetter " + t[0], main.weather, t[1])
		await process_frame
		var an := knoepfe(main.handy.sheet).filter(func(b): return not b.is_queued_for_deletion() and bool(b.get_meta("k_an", false))).map(func(b): return name_von(b))
		ok("Wetter gewählt gezeigt: %s in %s" % [t[0], an], t[0] in an)
	for t in Q.VISITS:
		var n: int = main.visitors.get_child_count()
		druck(await auf("visit"), t[0])
		await wait(0.2)
		if t[1] == "clear":
			eq("Besuch wegschicken", main.visitors.get_child_count(), 0)
		else:
			ok("Besuch " + t[0], main.visitors.get_child_count() > n)
	druck(await auf("scene"), "Camping-Platz")
	ok("Szene: Blatt zu", main.handy.cur == "" and main.scene == "camping")
	await auf("scene")
	main.handy._search.text = "wald"
	main.handy._search.text_changed.emit("wald")
	await wait(0.3)
	var tr := knoepfe(main.handy._scene_list).map(func(b): return name_von(b))
	ok("Szene suchen: %s" % [tr], tr.size() in range(1, 12) and tr.any(func(x): return x.contains("Schattwald")))
	druck(await auf("scene"), "Vorlagen, echte Orte, eigene 3D-Datei …")
	ok("Szene: Vorlagen", main.templates.visible)
	main.templates.visible = false
	for it in main.mehr.HILFE_MENUE:
		druck(await auf("frage"), it[2])
		await wait(0.2)
		if it[0] in ["help", "diag", "log", "about"]:
			eq("? " + it[2], main.mehr.win_id, it[0])
		elif it[0] == "tour":
			eq("? Rundgang", main.mehr.tour_state, "running")
			main.mehr.tour.stop("done")
		else:
			ok("? Mehr", main.ui_root.visible)
	druck(await auf("burger"), "Sprache")
	await process_frame
	eq("☰ Sprache", main.kopf._pop_wahl, "lang")
	druck(await auf("burger"), "Kopf einklappen")
	ok("☰ einklappen", main.kopf.folded)
	main.kopf.set_folded(false)
	var th: String = main.mehr.theme_name
	druck(await auf("burger"), "Hell / Dunkel / Rotlicht")
	ok("☰ Hell / Dunkel", main.mehr.theme_name != th and main.kopf._pop != null)
	main.mehr.set_theme("dark")
	druck(await auf("burger"), "Rückmeldung an den Entwickler")
	ok("☰ Rückmeldung", main.mehr.feedback.visible)
	var fb = main.mehr.feedback
	await auf("feedback")
	for k in fb.KINDS:
		fb._kind_btns[k[0]].pressed.emit()
		eq("Art " + k[1], fb._kind, k[0])
	fb._star_ics[3].get_parent().pressed.emit()
	eq("Sterne", fb._stars, 4)
	fb._set_stars(0)
	for x in [["feedback", func(): return fb.visible], ["news", func(): return main.news.visible], ["help", func(): return main.mehr.win != null], ["frage", func(): return main.mehr.menu_open()],
			["burger", func(): return main.kopf._pop != null], ["scene", func(): return main.handy.cur != ""], ["map", func(): return main.handy.big_id != ""]]:
		var w := await auf(x[0])
		for b in Kacheln.alle(w):
			if b is Button and ist_x(b) and b.is_visible_in_tree():
				b.pressed.emit()
				break
		ok(x[0] + ": × schliesst", not bool(x[1].call()))


# ---- 3. the look -----------------------------------------------------------------------------------------------------------------------
func _aussehen() -> void:
	for g in GROESSEN:
		main.set_stil("kacheln")
		await groesse(g)
		for th in ["dark", "light"]:
			main.mehr.set_theme(th)
			await wait(0.3)
			for m in (BLAETTER + GROSS if g != "pc" else []) + FENSTER:
				var w := await auf(m)
				await wait(0.3)
				pruefe("%s %s %s" % [m, g, th], m, w)
				if m == "scene":
					pruefe("Leiste %s %s" % [g, th], "", main.handy.bar)
	main.mehr.set_theme("dark")
	await groesse("quer")                                   # the whole panel beside the bar, not below it
	await zu()
	main.handy._panel(true)
	await wait(0.5)
	var fr: Rect2 = main.handy.free_rect()
	for c in [main.ui_root, main.handy.panel_x, main.kopf.btns["menu"]]:
		ok("quer: neben der Leiste %s" % c.get_global_rect(), c.get_global_rect().end.x <= fr.end.x + 0.5)
	main.kopf.press("menu", main.kopf.btns["menu"])
	await wait(0.3)
	var pt := knoepfe(main.kopf._pop).map(func(b): return name_von(b))
	ok("quer: ☰ mit allen Punkten %s" % [pt], "Sprache" in pt and "Vollbild" in pt and "Kopf einklappen" in pt)
	main.kopf.close_pop()
	main.handy._panel(false)


func _sprachen() -> void:
	for g in ["schmal", "quer"]:
		await groesse(g)
		for l in ["en", "fr", "it", "rm"]:
			T.set_lang(l)
			await wait(0.2)
			for m in BLAETTER + ["frage", "burger"]:
				zeilen("%s %s %s" % [m, g, l], await auf(m))
	T.set_lang("auto")
