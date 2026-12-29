extends SceneTree
## Sim 3.118.0: Stil «Klassisch / Apple» im Simulator (wie MoveEye Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_stil_test.gd" -- --no-update
##   Bilder (nicht headless): HOME=<test-home> xvfb-run -s "-screen 0 1280x800x24" <godot> --rendering-driver opengl3 --path . \
##       -s "$PWD/../werkzeuge/sim_stil_test.gd" -- --no-update --bilder /tmp/stil_apple
## Prüft: ab Werk Klassisch (Werte wie bisher), Wahl «Stil» unter System › Grafik gleich nach Hell / Dunkel / Rotlicht, im Einfach-
## Modus sichtbar; Apple: Theme (Knöpfe grau ohne Rahmen, Schrift Systemschrift, Schalter grün), Karten ohne Rahmen / rund 12,
## halbtransparentes Bedienfeld, Pfeil «›»; zurück auf Klassisch = genau die alten Werte; gespeichert (ui_stil); Texte in 5 Sprachen.
## Nr. sim-34: dritter Stil «Kacheln», «Apple» heisst sichtbar «Liste» (Wert «apple» bleibt). Geprüft: Werte und Namen in 5 Sprachen; Klassisch ->
## Liste -> Kacheln -> Liste -> Klassisch und Klassisch -> Kacheln -> Klassisch, danach jedes Bedienelement des Bedienfelds genau wie vorher
## (Ort im Baum, Grösse, Farben, Schrift, Text); dieselben Menüpunkte in derselben Reihenfolge mit derselben Wirkung (Bedienfeld, «Mehr» am
## Handy, «Spielen»); Tippflächen ab 44 px; Kontrast mindestens 4,5 : 1 dunkel und hell; keine durchsichtigen Flächen; Zeilen ≤ 2.
## Ende: «Stiltest OK» oder «SCRIPT ERROR: Stiltest: …» (Exit 0 / 1).

var main
var errs := []
var UI = preload("res://scripts/ui_style.gd")


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func rollbalken(was: String, w: Control) -> int:
	"""«Kacheln»: 8 px room between the tiles and the bar of every list in the window (or around it); -> how many bars were measured"""
	var zahl := 0
	var listen := w.find_children("*", "ScrollContainer", true, false)
	var p: Node = w.get_parent()
	while p != null:
		if p is ScrollContainer:
			listen.append(p)
		p = p.get_parent()
	for l in listen:
		var sc := l as ScrollContainer
		var sb: VScrollBar = sc.get_v_scroll_bar()
		if not sc.is_visible_in_tree() or not sb.is_visible_in_tree() or sc.get_child_count() == 0:
			continue
		zahl += 1
		var st := sb.get_theme_stylebox("grabber") as StyleBoxFlat
		var links: float = sb.global_position.x - (st.expand_margin_left if st != null else 0.0)
		for n in Kacheln.alle(sc):
			if not (n is Control) or n == sc or n is ScrollBar or n.get_parent() is ScrollBar or not n.is_visible_in_tree() or n.size.x < 1.0:
				continue
			var innen: Node = n.get_parent()                      # (what lies in a list of its own is measured there)
			while innen != null and not (innen is ScrollContainer):
				innen = innen.get_parent()
			if innen == sc and links - n.get_global_rect().end.x < 7.5:
				errs.append("%s: nur %.1f px vor dem Rollbalken, %s «%s»" % [was, links - n.get_global_rect().end.x, n.get_class(), str(n.get("text")).left(30)])
				break
	return zahl


func ok(what: String, cond: bool) -> void:
	if not cond:
		errs.append(what)


func _initialize() -> void:
	# ab Werk gilt «Liste» (Nr. sim-61, ruhig_start_test.gd): dieser Test beginnt ausdrücklich mit einem gespeicherten «Klassisch»
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"ui_stil": "classic", "ruhig_start_werk": 1, "pad_inv_y_werk": 1}))
	f.close()
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func _arg(k: String, d: String) -> String:
	var args := OS.get_cmdline_user_args()
	var i := args.find(k)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else d


func _card_box() -> StyleBoxFlat:
	"""the frame of the card «Verbindung» (fold_card with a symbol)"""
	var card: PanelContainer = main.conn_body.get_meta("card")
	return card.get_theme_stylebox("panel") as StyleBoxFlat


func _shot(name: String) -> void:
	var dir := _arg("--bilder", "")
	if dir == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(dir)
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(dir.path_join(name + ".png"))
	print("Bild: ", dir.path_join(name + ".png"))


# ---- Nr. sim-34: «Kacheln» -----------------------------------------------------------------------------------------------------------
const Kacheln = preload("res://scripts/kacheln.gd")
const Feld = preload("res://scripts/kachel_feld.gd")
const Gitter = preload("res://scripts/kachel_gitter.gd")


func punkte(n: Node, out := []) -> Array:
	"""the menu points under n in their order: kind, name, choices and what they call"""
	if n is BaseButton:
		var nm := str(n.get("text"))
		if nm == "":
			nm = main._mod("menues")._first_label(n)
		if n.get_parent() is Feld and n.get_parent().art == "schalter":
			for c in n.get_parent().get_children():
				if c is Label:
					nm = c.text
		var t := n.get_class() + " " + nm
		if n is OptionButton:                                # (its text is only the choice of the moment)
			t = n.get_class()
			for i in n.item_count:
				t += "|" + n.get_item_text(i)
		for sg in ["pressed", "toggled", "item_selected"]:
			if n.has_signal(sg):
				for c in n.get_signal_connection_list(sg):
					t += " " + sg + ">" + str((c.callable as Callable).get_method())
		out.append(t)
	elif n is HSlider or n is LineEdit:
		out.append(n.get_class() + " " + str(n.get("placeholder_text")))
	for c in n.get_children():
		punkte(c, out)
	return out


func namen(l: Array) -> Array:
	"""only kind and name (a window is built anew: the names of its functions are the same, a phone field has more texts)"""
	return l.map(func(t): return " ".join(main.no_emoji(str(t).get_slice(" pressed>", 0)).split(" ", false)))


func abbild(root_: Node) -> Array:
	"""every control: place in the tree, size, colours, font, text - the look as data"""
	var out := []
	for n in Kacheln.alle(root_):
		if not (n is Control) or n is ProgressBar or n == main.cpu_pill:      # (the load: its colour changes by itself)
			continue
		var z := "%s %s min%s %s" % [n.get_class(), n.get_index(), n.custom_minimum_size, n.visible]
		if n.is_visible_in_tree():
			z += " %s %s" % [n.position.round(), n.size.round()]
		for sn in ["normal", "hover", "pressed", "focus", "panel"]:
			var sb = n.get("theme_override_styles/" + sn)
			if sb is StyleBoxFlat:
				z += " %s:%s/%s/%d/%d/%.0f/%.0f" % [sn, sb.bg_color.to_html(), sb.border_color.to_html() if sb.border_width_left > 0 else "-", sb.border_width_left, sb.corner_radius_top_left,
						sb.content_margin_top, sb.expand_margin_top]
			elif sb != null:
				z += " %s:%s" % [sn, sb.get_class()]
		for cn in ["font_color", "font_hover_color"]:
			if n.has_theme_color_override(cn):
				z += " " + n.get_theme_color(cn).to_html()
		if n.has_theme_font_size_override("font_size"):
			z += " fs%d" % n.get_theme_font_size("font_size")
		if n is Label:
			z += " aw%d ml%d cl%s" % [n.autowrap_mode, n.max_lines_visible, n.clip_text]
		out.append(z)
	return out


func gleich(was: String, a: Array, b: Array) -> void:
	schritt(was)
	eq(was + ": Anzahl", b.size(), a.size())
	if a.size() != b.size():
		errs.append("%s: weg %s" % [was, str(a.filter(func(x): return a.count(x) > b.count(x)).slice(0, 6))])
		errs.append("%s: neu %s" % [was, str(b.filter(func(x): return b.count(x) > a.count(x)).slice(0, 6))])
	var n := 0
	for i in mini(a.size(), b.size()):
		if a[i] != b[i]:
			n += 1
			if n <= 4:
				errs.append("%s, Teil %d: | vorher  %s | nachher %s" % [was, i, a[i], b[i]])
	if n > 4:
		errs.append("%s: %d Unterschiede" % [was, n])


func lum(c: Color) -> float:
	var v := []
	for x in [c.r, c.g, c.b]:
		v.append(x / 12.92 if x <= 0.03928 else pow((x + 0.055) / 1.055, 2.4))
	return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


func kontrast(a: Color, b: Color) -> float:
	var x := lum(a)
	var y := lum(b)
	return (maxf(x, y) + 0.05) / (minf(x, y) + 0.05)


func grund(n: Node) -> Color:
	"""the surface a text stands on (the nearest one that is drawn)"""
	while n != null:
		var sb = null
		if n is Feld and not (n.art in ["kachel", "kurz"]):
			sb = UI.ka_box("an" if n._an and n.art == "schalter" else "karte_aus")
		elif n is Button and not n.flat:
			sb = n.get_theme_stylebox("disabled" if n.disabled else ("pressed" if n.button_pressed and n.toggle_mode else "normal"))
		elif n is LineEdit:
			sb = n.get_theme_stylebox("normal")
		elif n is PanelContainer or n is Panel:
			sb = n.get_theme_stylebox("panel")
		if sb is StyleBoxFlat and sb.draw_center and sb.bg_color.a > 0.0:
			return sb.bg_color
		n = n.get_parent()
	return UI.ka("bg")


func schritt(t: String) -> void:
	print("  %.1f s  %s" % [Time.get_ticks_msec() / 1000.0, t])


func aussehen(was: String, root_: Node, mind := 6) -> void:
	"""contrast, plain surfaces and tap targets of everything visible under root_"""
	schritt(was)
	var hell: bool = UI.theme_now == "light"
	var texte := 0
	for n in Kacheln.alle(root_):
		if not (n is Control) or not n.is_visible_in_tree() or n.size.x < 1.0:
			continue
		for sn in ["normal", "panel", "hover", "pressed"]:
			if n.has_theme_stylebox(sn) and not (n is Button and n.flat):
				var sb = n.get_theme_stylebox(sn)
				if sb is StyleBoxFlat and sb.draw_center and sb.bg_color.a > 0.0 and sb.bg_color.a < 1.0:
					errs.append("%s: durchsichtige Fläche %s %s %s" % [was, n.get_path(), sn, sb.bg_color])
		var tx := str(n.text) if n is Label or n is Button else ""
		if tx.strip_edges() != "" and not (n is Button and n.disabled):
			var f: Color = n.get_theme_color("font_pressed_color" if n is Button and n.toggle_mode and n.button_pressed and (not (n is CheckButton) or n.get_theme_stylebox("pressed") is StyleBoxFlat) else "font_color")
			var g := grund(n)
			if hell:
				f = UI.vor(f)
				g = UI.vor(g)
			texte += 1
			if kontrast(f, g) < 4.5:
				errs.append("%s: Kontrast %.2f «%s» %s auf %s" % [was, kontrast(f, g), tx.left(30), f.to_html(false), g.to_html(false)])
		if n is BaseButton or n is LineEdit or n is HSlider:
			var t: Control = n.get_parent() if n is CheckButton and n.get_parent() is Feld else n
			if t.size.y < 43.5 or (t.size.x < 43.5):
				errs.append("%s: Tippfläche %s «%s» %s" % [was, t.size, str(n.get("text")).left(30), n.get_path()])
	ok(was + ": Texte gefunden (%d)" % texte, texte >= mind)


func einmal_zeigen() -> void:
	"""Nr. sim-63: eine Zeile entscheidet erst, wenn sie zum ersten Mal zu sehen ist, ob Name und Wert nebeneinander passen (seiten_inhalt.gd
	einzeilig); für den Vergleich vorher / nachher war darum alles einmal offen"""
	main._fold_all("open", true)
	await wait(0.6)
	main.sym_node.sweep(root)                              # (gezeichnete Zeichen statt Emoji, sonst nur alle 1,5 s)
	main._fold_all("close", true)
	await wait(0.6)


func _kacheln_test(punkte_kl: Array) -> void:
	await einmal_zeigen()
	var bild_li := abbild(main.ui_root)
	schritt("Kacheln setzen")
	ok("Kacheln setzen", bool(main.control({"action": "set", "id": "ui_stil", "value": "kacheln"}).get("ok", true)))
	await wait(0.8)
	schritt("Kacheln gesetzt")
	eq("Kacheln: Wert", main.ui_stil, "kacheln")
	ok("Kacheln: UI", UI.kacheln and UI.apple)
	# the values of MoveEye (639zzzzzzzzzzzzzv, --k-…)
	for w in [["bg", "0b0b0c", "e9e9ed"], ["panel", "232326", "ffffff"], ["txt", "ffffff", "111113"], ["mut", "b1b1b7", "56565d"], ["akz", "1f6feb", "1f6feb"],
			["sym", "ffb469", "b34a00"], ["fill", "38383c", "dadade"], ["an", "f4f4f6", "ffffff"]]:
		eq("Wert dunkel " + w[0], UI.KA[w[0]].to_html(false), w[1])
		eq("Wert hell " + w[0], UI.KA_HELL[w[0]].to_html(false), w[2])
		var c: Color = UI.KA_HELL[w[0]]
		ok("hell: zweimal umgedreht = gleich " + w[0], UI.vor(UI.vor(c)).is_equal_approx(c))
	gleich("Kacheln: dieselben Menüpunkte im Bedienfeld", punkte_kl, punkte(main.ui_root))
	var felder := 0
	for n in Kacheln.alle(main.ui_root):
		if n is Gitter:
			felder += n.get_child_count()
	ok("Kacheln: Felder im Gitter (%d)" % felder, felder > 60)
	var l0: int = Feld.laeufe
	var t0 := Time.get_ticks_msec()
	for _i in 10:
		await process_frame
	ok("Kacheln: das Bedienfeld steht still (%d Anordnungen in 10 Bildern, %d ms)" % [Feld.laeufe - l0, Time.get_ticks_msec() - t0], Feld.laeufe - l0 < 30)
	eq("Karte rund 22", UI.ka_box("panel").corner_radius_top_left, 22)
	for th in ["dark", "light"]:
		main.mehr.set_theme(th)
		main._fold_all("open", true)
		await wait(1.0)
		aussehen("Bedienfeld " + th, main.ui_root)
		main._fold_all("close", true)                        # Nr. sim-63: jede Karte und jeder Teil als eigene Seite (hell nur die Karten: am Platz sind oben alle schon geprüft)
		main.set_simple(false)
		var n_seiten := 0
		for k in main.fold_bodies + (main.sub_bodies if th == "dark" else []):
			if not main.seiten._zeile(k).visible or k.has_meta("immer_offen"):
				continue
			if k.has_meta("wrap"):
				UI.set_sub_open(k, true)
			else:
				UI.set_open(k, true)
			for _i in 6:
				await process_frame
			ok("Seite %s offen" % k.get_meta("title"), main.seiten.offen(k) and k.is_visible_in_tree())
			aussehen("Seite %s %s" % [k.get_meta("title"), th], main.ui_root, 1)
			n_seiten += 1
		ok("Seiten in Kacheln angesehen (%d)" % n_seiten, n_seiten > (60 if th == "dark" else 12))
		main.set_simple(true)
		main.seiten.heim()
		main.spielbereich.open()
		await wait(0.8)
		aussehen("Spielen " + th, main.mehr.win)
		main.mehr.close_window()
	main.mehr.set_theme("dark")
	# «Mehr»: two columns, the lower line at most two lines
	var b: Button = main.mehr._rows["help"].get_meta("knopf")
	ok("Mehr: im Gitter", b.get_parent() is Gitter)
	ok("Mehr: Felder nebeneinander", absf(b.position.y - (b.get_parent().get_child(0) as Control).position.y) < 1.0 and b.position.x > 100.0)
	for id in main.mehr._rows:
		if main.mehr._rows[id].is_visible_in_tree():
			ok("Mehr: höchstens zwei Zeilen " + id, main.mehr._rows[id].get_line_count() <= 2)
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in main.mehr.KURZ.values() + main.handy.KURZ.values():
		for l in ["de", "en", "fr", "it", "rm"]:
			var t: String = k if l == "de" else str(tx[k][l])
			var h: float = UI.ka_font().get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, 133.0, 13).y      # (a field on a phone 360 wide)
			ok("zwei Zeilen %s: %s" % [l, t], t != "" and h < UI.ka_font().get_height(13) * 2.5)
	# a tap on the field switches, a swipe does not
	var f: Feld = null
	for k in main.setting_bodies:                           # (Nr. sim-63: auf der ersten Seite mit einem Schalter, die Übersicht hat keine)
		if f == null and k.get_meta("card").visible:
			UI.set_open(k, true)
			await wait(0.3)
			for n in Kacheln.alle(k):
				if f == null and n is Feld and n.art == "schalter" and n.is_visible_in_tree() and not n.schalter().disabled:
					f = n
	ok("Schalter-Feld gefunden", f != null)
	if f != null:
		var vor: bool = f.schalter().button_pressed
		for weg in [[40.0, vor], [0.0, not vor], [0.0, vor]]:
			for p in [true, false]:
				var ev := InputEventMouseButton.new()
				ev.button_index = MOUSE_BUTTON_LEFT
				ev.pressed = p
				ev.global_position = Vector2(100, 100 if p else 100 + weg[0])
				f._gui_input(ev)
			eq("Schalter nach Weg %s" % weg[0], f.schalter().button_pressed, weg[1])
	main._fold_all("close", true)
	main.set_stil("apple")
	await wait(0.8)
	eq("zurück auf Liste: UI", [UI.apple, UI.kacheln], [true, false])
	gleich("Liste nach Kacheln", bild_li, abbild(main.ui_root))


func _handy_test() -> void:
	# the phone: the sheet «Mehr» and the start screen «Spielen», the same entries as in «Klassisch»
	var alt := root.size
	var listen := {}
	for st in ["classic", "kacheln"]:
		main.set_stil(st)
		root.size = Vector2i(390, 844)
		await wait(1.0)
		main.handy.set_mode("phone")
		await wait(0.6)
		main.handy._sheet("more")
		await wait(0.6)
		var zeilen := []
		for n in Kacheln.alle(main.handy.sheet_body):
			if n is Label and n.text != "" and not n.text in zeilen:
				zeilen.append(n.text)
		listen[st] = [punkte(main.handy.sheet_body).size(), zeilen]
		if st == "kacheln":
			aussehen("Handy Mehr", main.handy.sheet)
			main.mehr.set_theme("light")
			await wait(0.6)
			ok("Handy: Blatt nach Hell noch offen", main.handy.cur == "more")
			aussehen("Handy Mehr hell", main.handy.sheet)
			main.mehr.set_theme("dark")
		main.handy.close()
		main.spielbereich.open()
		await wait(0.8)
		listen[st].append(namen(punkte(main.mehr.win)))
		if st == "kacheln":
			aussehen("Handy Spielen", main.mehr.win)
		main.mehr.close_window()
		await wait(0.2)
	eq("Handy Mehr: Zahl der Knöpfe", listen["kacheln"][0], listen["classic"][0])
	for t in listen["classic"][1]:
		if not main.handy.KURZ.has(t) and not t.to_upper() == t:
			ok("Handy Mehr: «%s» fehlt" % t, t in listen["kacheln"][1])
	gleich("Spielen: dieselben Knöpfe", listen["classic"][2], listen["kacheln"][2])
	main.handy.set_mode("tablet")
	root.size = alt
	await wait(1.0)
	main.set_stil("classic")
	main.show_panel(true)


func _run() -> void:
	for _i in 600:
		if main.get("ui_root") != null and main.get("conn_body") != null and main.get("mehr") != null and main.get("handy") != null:
			break
		await wait(0.1)
	if main.get("mini_box") != null:                       # (headless counts as minimized: no small box, the real window)
		main.mini_box.auto = false
		if main.mini_box.mini:
			main.mini_box.leave()
	root.size = Vector2i(1280, 800)
	main.handy.set_mode("tablet")
	await wait(4.0)
	main.eco_idle = false
	main.show_panel(true)
	for _i in 600:                                         # (the children's panel comes last, after the pictures of the visitors)
		if main.kids != null:
			break
		await wait(0.1)
	await wait(1.0)
	eq("Fenstergrösse", root.size, Vector2i(1280, 800))
	# 1. gespeichertes Klassisch, genau die alten Werte
	eq("gespeichertes Klassisch gilt beim Start", main.ui_stil, "classic")
	eq("UI.apple bei Klassisch", UI.apple, false)
	var th: Theme = main.ui_root.theme
	var bn := th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("Klassisch: Knopf", bn.bg_color.to_html(), UI.BTN2.to_html())
	eq("Klassisch: Knopf-Rahmen", bn.border_width_left, 1)
	var cb := _card_box()
	eq("Klassisch: Karte Rahmen", cb.border_width_left, 2 if main.conn_body.visible else 1)
	eq("Klassisch: Karte rund", cb.corner_radius_top_left, 14)
	var pb := main.ui_root.get_theme_stylebox("panel") as StyleBoxFlat
	var pb_cl := pb.bg_color
	ok("Klassisch: Bedienfeld fast deckend", pb_cl.a > 0.95)
	# 2. die Wahl: System › Grafik, gleich nach Hell / Dunkel / Rotlicht, auch in «Einfach»
	var ids: Array = main.controls.map(func(c): return c.id)
	var i_st := ids.find("ui_stil")
	ok("Wahl «ui_stil» fehlt", i_st >= 0)
	eq("Stil nach Hell / Dunkel", i_st - ids.find("ui_theme"), 1)
	if i_st >= 0:
		var c: Dictionary = main.controls[i_st]
		eq("Gruppe", c.group, "System")
		eq("Teil", c.extra.get("sub"), "Grafik")
		eq("Wahlen", JSON.stringify(c.extra.get("options")), JSON.stringify([["classic", "Klassisch"], ["apple", "Liste"], ["kacheln", "Kacheln"]]))
	ok("Stil im Einfach-Modus", preload("res://scripts/main_einstellungen.gd").SIMPLE_MORE.has("ui_stil"))
	await _shot("klassisch")
	await einmal_zeigen()
	var punkte_kl := punkte(main.ui_root)                  # (Nr. sim-63: in der Übersicht, eine offene Seite hängt ihren Inhalt um)
	main.UI.set_open(main.conn_body, true)
	eq("«Verbindung» ist eine Seite", main.seiten.pfad(), ["Verbindung"])
	await wait(0.6)
	schritt("Klassisch")
	var bild_kl := abbild(main.ui_root)
	eq("Seite offen: gleich viele Menüpunkte", punkte(main.ui_root).size(), punkte_kl.size())
	ok("Menüliste gefüllt (%d)" % punkte_kl.size(), punkte_kl.size() > 200)
	# 3. Apple (über /control wie MoveEye)
	var r: Dictionary = main.control({"action": "set", "id": "ui_stil", "value": "apple"})
	ok("set ui_stil: " + str(r), bool(r.get("ok", true)))
	await wait(0.5)
	eq("Apple: Wert", main.ui_stil, "apple")
	eq("Apple: UI.apple", UI.apple, true)
	bn = th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("Apple: Knopf grau", bn.bg_color.to_html(), Color(UI.AP["fill"]).to_html())
	eq("Apple: Knopf ohne Rahmen", bn.border_width_left, 0)
	ok("Apple: Systemschrift", th.default_font is SystemFont)
	var sw: Texture2D = th.get_icon("checked", "CheckButton")
	eq("Apple: Schalter iPhone-Grösse", sw.get_size(), Vector2(46, 28))
	var px: Color = sw.get_image().get_pixel(8, 14)
	ok("Apple: Schalter grün (%s)" % px.to_html(), px.g > 0.7 and px.r < 0.35)
	cb = _card_box()
	eq("Apple: Karte ohne Rahmen", cb.border_width_left, 0)
	eq("Apple: Karte rund 12", cb.corner_radius_top_left, 12)
	ok("Apple: Karte halbtransparent", cb.bg_color.a < 0.99 and cb.bg_color.a > 0.8)
	ok("Apple: Bedienfeld halbtransparent (%s)" % pb.bg_color.a, pb.bg_color.a < 0.9)
	var head: Control = main.conn_body.get_meta("head")
	var row: Node = head.get_parent().get_parent()
	var arrow: Label = row.get_child(row.get_child_count() - 1) as Label
	ok("Apple: Pfeil gezeichnet (› / ⌄)", arrow != null and arrow.text == "" and str(arrow.get_meta("chev", "")) == ("d" if main.conn_body.visible else "r"))
	# a window built while Apple is on: same look
	var nb := UI.box(UI.PANEL2, UI.LINE, 14, 10)
	eq("Apple: neue Karte ohne Rahmen", nb.border_width_left, 0)
	main._fold_all("groups", true)
	await wait(0.3)
	UI.set_open(main.conn_body, true)
	await _shot("apple")
	await _kacheln_test(punkte_kl)
	main._fold_all("close", true)
	UI.set_open(main.conn_body, true)
	# 4. zurück auf Klassisch: genau die alten Werte
	main.set_stil("classic")
	await wait(0.3)
	eq("zurück: UI.apple", UI.apple, false)
	bn = th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("zurück: Knopf", bn.bg_color.to_html(), UI.BTN2.to_html())
	eq("zurück: Knopf-Rahmen", bn.border_width_left, 1)
	ok("zurück: keine Systemschrift", th.default_font == null)
	cb = _card_box()
	eq("zurück: Karte rund", cb.corner_radius_top_left, 14)
	ok("zurück: Karte mit Rahmen", cb.border_width_left >= 1)
	eq("zurück: Bedienfeld", pb.bg_color.to_html(), pb_cl.to_html())
	eq("zurück: Pfeil", arrow.text if arrow != null else "", "▾" if main.conn_body.visible else "▸")
	eq("zurück: kein gezeichneter Pfeil", str(arrow.get_meta("chev", "")) if arrow != null else "?", "")
	await _shot("klassisch_zurueck")
	await wait(0.6)
	gleich("Klassisch nach Liste und Kacheln", bild_kl, abbild(main.ui_root))
	main.set_stil("kacheln")
	await wait(0.6)
	main.set_stil("classic")
	await wait(0.6)
	gleich("Klassisch nach Kacheln", bild_kl, abbild(main.ui_root))
	await _handy_test()
	# 5. gespeichert
	main.set_stil("apple")
	main._save_settings()
	var d = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	eq("gespeichert", (d as Dictionary).get("ui_stil") if typeof(d) == TYPE_DICTIONARY else null, "apple")
	main.set_stil("kacheln")
	main._save_settings()
	d = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	eq("gespeichert (Kacheln)", (d as Dictionary).get("ui_stil") if typeof(d) == TYPE_DICTIONARY else null, "kacheln")
	main.set_stil("nonsense")
	eq("unbekannter Wert = Klassisch", main.ui_stil, "classic")
	main._save_settings()
	# 6. Texte in 5 Sprachen
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Stil", "Klassisch", "Liste", "Kacheln"]:
		var e: Dictionary = tx.get(k, {}) if typeof(tx) == TYPE_DICTIONARY else {}
		for l in ["en", "fr", "it", "rm"]:
			ok("Text «%s» %s fehlt" % [k, l], str(e.get(l, "")) != "")
	var tip := ""
	for c in main.controls:
		if c.id == "ui_stil":
			tip = str(c.extra.get("tip", ""))
	var te: Dictionary = tx.get(tip, {}) if typeof(tx) == TYPE_DICTIONARY else {}
	for l in ["en", "fr", "it", "rm"]:
		ok("Tipp %s fehlt" % l, str(te.get(l, "")) != "")
	if errs.is_empty():
		print("Stiltest OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Stiltest: " + str(e))
		quit(1)
