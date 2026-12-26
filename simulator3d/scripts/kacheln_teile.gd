extends RefCounted
## Stil «Kacheln» (Nr. sim-35, Teil B, Block 3): gemeinsame Teile für Vorlagen, Gegenstände, Karte (Ort wählen), Aufstellen, Prüfstand,
## Spiel-Assistent, Entdeckungsbuch und Spielstände. Farben, Rundungen und Felder wie überall (ui_style.gd KA, kachel_feld.gd, kachel_gitter.gd).
##   aus(main) / an(main)   kacheln.gd bedienfeld(): die sechs Fenster, die immer da sind, zurück / umgebaut. Jedes hat stil_neu():
##                          in «Kacheln» seinen Rahmen umbauen, in jedem Stil seinen Inhalt neu zeichnen
##   umzug() / dazu()       ein Teil woanders hin / ein neues Teil; zurueck() macht beides rückwärts genau rückgängig
##   einpassen()            am Handy: das Fenster füllt den freien Platz (nicht mehr als Ganzes verkleinert)
##   kachel() · wahl() · eintrag() · text() · kuerzen()   Bausteine; Unterzeilen höchstens zwei Zeilen, gekürzt am Satzzeichen

const UI = preload("res://scripts/ui_style.gd")
const Kacheln = preload("res://scripts/kacheln.gd")
const Feld = preload("res://scripts/kachel_feld.gd")
const Gitter = preload("res://scripts/kachel_gitter.gd")
const Bild = preload("res://scripts/kachel_bild.gd")
const Icons = preload("res://scripts/mehr_icons.gd")
const RAND := 8.0                       # free room round a window on the phone (like «Spielen»)
const ENDE := "\u00a0…"                  # (never alone in a line)
const TRENNER := [" – ", ". ", ", ", ": ", " · ", " ("]
const BILD_SH := "shader_type canvas_item;
void fragment() {
	float l = (max(COLOR.r, max(COLOR.g, COLOR.b)) + min(COLOR.r, min(COLOR.g, COLOR.b))) * 0.5;
	COLOR.rgb = clamp(COLOR.rgb + vec3(1.0 - 2.0 * l), 0.0, 1.0);
}"

static var _mat: ShaderMaterial = null


# ---- the windows -------------------------------------------------------------------------------------------------------------------
static func fenster(main) -> Array:
	return [main.templates, main.inventar, main.karte, main.planner, main.pruef, main.gamewiz].filter(func(w): return w != null and is_instance_valid(w))


static func aus(main) -> void:
	for w in fenster(main):
		zurueck(w)
	(func():
		if not UI.kacheln and is_instance_valid(main):       # (after stil_apple.gd: the content in the style in use)
			for w in fenster(main):
				w.stil_neu()).call_deferred()


static func an(main) -> void:
	for w in fenster(main):
		zurueck(w)
		Kacheln.merk(w, "theme_override_styles/panel", UI.ka_box("bg", UI.KA_RUND, 16))
		if main.mehr != null and main.mehr.farben != null:
			main.mehr.farben.register(w, "kacheln")
		w.stil_neu()
		Kacheln.masse(w)


# ---- moving parts, and exactly back --------------------------------------------------------------------------------------------------
static func _buch(win: Node) -> Array:
	if not win.has_meta("k_buch"):
		win.set_meta("k_buch", [])
	return win.get_meta("k_buch")


static func umzug(win: Node, c: Node, ziel: Node, at := -1) -> void:
	_buch(win).append(["ort", c, c.get_parent(), c.get_index()])
	c.get_parent().remove_child(c)
	ziel.add_child(c)
	if at >= 0:
		ziel.move_child(c, at)


static func dazu(win: Node, c: Node, ziel: Node, at := -1) -> Node:
	_buch(win).append(["neu", c])
	ziel.add_child(c)
	if at >= 0:
		ziel.move_child(c, at)
	return c


static func horch(win: Node, sig: Signal, cb: Callable) -> void:
	_buch(win).append(["ruf", sig, cb])
	sig.connect(cb)


static func zurueck(win: Control) -> void:
	Kacheln.aus(win)
	var b: Array = _buch(win)
	while not b.is_empty():
		var e: Array = b.pop_back()
		match e[0]:
			"ort":
				e[1].get_parent().remove_child(e[1])
				e[2].add_child(e[1])
				e[2].move_child(e[1], e[3])
			"neu":
				if is_instance_valid(e[1]) and e[1].get_parent() != null:    # (null: the grid is gone already)
					e[1].get_parent().remove_child(e[1])
					e[1].queue_free()
			"ruf":
				(e[1] as Signal).disconnect(e[2])
	_platz_zurueck(win)


# ---- the place on the phone ------------------------------------------------------------------------------------------------------------
static func handy(main) -> bool:
	return main != null and main.get("handy") != null and bool(main.handy.on)


static func einpassen(win: Control, main, pc := []) -> bool:
	"""«Kacheln» on the phone: the window fills the free room; true = done here. pc: the offsets of a window with anchors on the PC
	(kept: fenster_waechter.gd moves it while the picture turns from phone to PC, and it stayed too wide)"""
	if not UI.kacheln or not (handy(main) or not pc.is_empty()):
		_platz_zurueck(win)
		return false
	if not win.has_meta("k_platz"):
		win.set_meta("k_platz", [win.offset_left, win.offset_top, win.offset_right, win.offset_bottom])
	var fr: Rect2 = main.handy.free_rect().grow(-RAND)
	var vs := win.get_viewport_rect().size
	var o := [fr.position.x - win.anchor_left * vs.x, fr.position.y - win.anchor_top * vs.y, fr.end.x - win.anchor_right * vs.x, fr.end.y - win.anchor_bottom * vs.y]
	if not handy(main):
		o = pc
	if absf(win.offset_left - o[0]) + absf(win.offset_top - o[1]) + absf(win.offset_right - o[2]) + absf(win.offset_bottom - o[3]) > 0.5:
		win.offset_left = o[0]
		win.offset_top = o[1]
		win.offset_right = o[2]
		win.offset_bottom = o[3]
	return true


static func _platz_zurueck(win: Control) -> void:
	if win.has_meta("k_platz"):
		var o: Array = win.get_meta("k_platz")
		win.remove_meta("k_platz")
		win.offset_left = o[0]
		win.offset_top = o[1]
		win.offset_right = o[2]
		win.offset_bottom = o[3]


# ---- head, tabs, headings ----------------------------------------------------------------------------------------------------------------
static func kopf(win: Control, t: Label, roh: String, x: Button) -> void:
	"""the title as it is written, 22 px, and the round × (44 px) like in the windows of «Mehr»"""
	for k in [["text", roh], ["autowrap_mode", TextServer.AUTOWRAP_WORD_SMART], ["size_flags_horizontal", Control.SIZE_EXPAND_FILL], ["size_flags_vertical", Control.SIZE_SHRINK_CENTER],
			["theme_override_fonts/font", UI.heading_font()], ["theme_override_font_sizes/font_size", 22], ["theme_override_colors/font_color", UI.ka("txt")]]:
		Kacheln.merk(t, k[0], k[1])
	for k in [["text", ""], ["flat", false], ["tooltip_text", x.tooltip_text if x.tooltip_text != "" else "Schliessen"], ["custom_minimum_size", Vector2(44, 44)],
			["size_flags_vertical", Control.SIZE_SHRINK_BEGIN]]:
		Kacheln.merk(x, k[0], k[1])
	x.set_meta("schliessen", true)
	var i := Icons.icon("x", UI.ka("txt"), 16.0)
	i.position = Vector2(14, 14)
	dazu(win, i, x)


static func reiter(win: Control, main, tabs: TabContainer) -> void:
	"""the tabs as round buttons, the chosen one blue; on the phone in one line to swipe (like the page of MoveEye)"""
	Kacheln.merk(tabs, "tabs_visible", false)
	Kacheln.merk(tabs, "theme_override_styles/panel", StyleBoxEmpty.new())
	var sc := ScrollContainer.new()
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	dazu(win, sc, tabs.get_parent(), tabs.get_index())
	var f := HFlowContainer.new()
	f.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for s in ["h_separation", "v_separation"]:
		f.add_theme_constant_override(s, 8)
	sc.add_child(f)
	for i in tabs.get_tab_count():
		var b := Button.new()
		b.text = tabs.get_tab_title(i)
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.custom_minimum_size = Vector2(44, 44)
		b.set_meta("k_reiter", i)
		b.pressed.connect(func(): tabs.current_tab = i)
		f.add_child(b)
	var malen := func(_i := 0):
		for b in f.get_children():
			gewaehlt(b, b.get_index() == tabs.current_tab)
		_reiter_hin(sc, f, tabs)
	horch(win, tabs.tab_changed, malen)
	horch(win, win.visibility_changed, malen)
	malen.call()
	var platz := func():                                    # phone: one line to swipe, else they wrap
		var w := 0.0
		if handy(main):
			for b in f.get_children():
				w += (b as Control).get_combined_minimum_size().x + 8.0
		sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER if handy(main) else ScrollContainer.SCROLL_MODE_DISABLED
		f.custom_minimum_size.x = w
		_reiter_hin(sc, f, tabs)
	horch(win, win.resized, platz)
	platz.call()


static func _reiter_hin(sc: ScrollContainer, f: Control, tabs: TabContainer) -> void:
	"""the chosen one in view (a part of the one before it too)"""
	for _i in 2:
		if not sc.is_inside_tree():
			return
		await sc.get_tree().process_frame
		if not is_instance_valid(sc):
			return
	sc.scroll_horizontal = int(maxf(0.0, (f.get_child(tabs.current_tab) as Control).position.x - 44.0))


static func haupt(b: Button) -> void:
	"""the blue main button of a window that is always there (UI.primary() was called in another style)"""
	for st in ["normal", "hover", "pressed", "disabled"]:
		var k := UI.ka_box("fill" if st == "disabled" else "akz")
		k.content_margin_left = 14
		k.content_margin_right = 14
		if st == "pressed":
			k.bg_color = k.bg_color.darkened(0.15)
		Kacheln.merk(b, "theme_override_styles/" + st, k)
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		Kacheln.merk(b, "theme_override_colors/" + c, UI.ka("akz_t"))
	Kacheln.merk(b, "theme_override_colors/font_disabled_color", UI.ka("chev"))


static func gewaehlt(b: Button, on: bool) -> void:
	"""a round button, blue while it is the chosen one"""
	for st in ["normal", "hover", "pressed"]:
		var k := UI.ka_box("akz" if on or st == "pressed" else "fill")
		k.content_margin_left = 14
		k.content_margin_right = 14
		b.add_theme_stylebox_override(st, k)
	for c in ["font_color", "font_hover_color", "font_focus_color"]:
		b.add_theme_color_override(c, UI.ka("akz_t" if on else "txt"))


static func text(t: String, sz := 13, rolle := "mut", fett := false) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("font", UI.ka_font(fett))
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", UI.ka(rolle))
	return l


static func ueberschrift(t: String) -> Label:
	return text(t, 20, "txt", true)


static func als(l: Label, sz: int, rolle: String, fett := false) -> void:
	"""a label that is there in every style: the same as text(), and back with zurueck()"""
	for k in [["theme_override_fonts/font", UI.ka_font(fett)], ["theme_override_font_sizes/font_size", sz], ["theme_override_colors/font_color", UI.ka(rolle)],
			["autowrap_mode", TextServer.AUTOWRAP_WORD_SMART], ["custom_minimum_size", Vector2.ZERO]]:
		Kacheln.merk(l, k[0], k[1])


# ---- at most two lines -------------------------------------------------------------------------------------------------------------------
static func zwei_zeilen(l: Label, voll: String) -> Label:
	"""the text of a tile: at most two lines, shortened at a sign of its sentence; the whole one: meta «voll»"""
	l.text = voll
	l.set_meta("voll", voll)
	l.max_lines_visible = 2
	l.resized.connect(func(): _anpassen(l))
	return l


static func zwei_da(win: Control, l: Label) -> void:
	"""the same for a label that is there in every style (zurueck() brings its text back)"""
	var voll := l.text if not l.has_meta("k_alt") or not l.get_meta("k_alt").has("text") else str(l.get_meta("k_alt")["text"])
	Kacheln.merk(l, "text", voll)
	Kacheln.merk(l, "max_lines_visible", 2)
	l.set_meta("voll", voll)
	l.set_meta("k_w", 0.0)
	horch(win, l.resized, func(): _anpassen(l))
	_anpassen(l)


static func name_von(t: String, sz: int, rolle: String) -> Label:
	"""the name in a tile: at most two lines, smaller when a word is wider than the tile"""
	var l := zwei_zeilen(text("", sz, rolle, true), t)
	l.set_meta("k_sz", sz)
	return l


static func geteilt(titel: String, sub: String) -> Array:
	"""a long name with brackets: what stands in them goes to the lower line"""
	var i := titel.find(" (")
	if i > 0 and titel.length() > 24:
		var k := titel.substr(i + 2).trim_suffix(")")
		return [titel.left(i), k + (" · " + sub if sub != "" else "")]
	return [titel, sub]


static func _anpassen(l: Label) -> void:
	if bool(l.get_meta("k_offen", false)) or l.size.x < 40.0 or absf(float(l.get_meta("k_w", 0.0)) - l.size.x) < 0.5:
		return
	l.set_meta("k_w", l.size.x)
	var sz := l.get_theme_font_size("font_size")
	if l.has_meta("k_sz"):
		sz = int(l.get_meta("k_sz"))
		while sz > 13 and not _wort_passt(str(l.get_meta("voll")), l.size.x, sz):
			sz -= 2
		l.add_theme_font_size_override("font_size", sz)
	var t := kuerzen(str(l.get_meta("voll")), l.size.x, sz, l.get_theme_font("font"))
	if t != l.text:
		l.text = t


static func _wort_passt(t: String, w: float, sz: int) -> bool:
	var f := UI.ka_font(true)
	for s in t.split(" "):
		if f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x > w:
			return false
	return f.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, sz).y < f.get_height(sz) * 2.5


static func kuerzen(t: String, w: float, sz: int, f: Font) -> String:
	var passt := func(s: String) -> bool:
		return f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, w, sz).y < f.get_height(sz) * 2.5
	if passt.call(t):
		return t
	var bei := []
	for tr in TRENNER:
		var i := t.find(tr)
		while i > 0:
			bei.append(i)
			i = t.find(tr, i + 1)
	bei.sort()
	bei.reverse()
	for i in bei:
		if i >= 12 and not t[i - 1].is_valid_int() and passt.call(t.left(i) + ENDE):
			return t.left(i) + ENDE
	var ws := t.split(" ")
	while ws.size() > 1:
		ws.remove_at(ws.size() - 1)
		if passt.call(" ".join(ws) + ENDE):
			break
	return " ".join(ws) + ENDE


# ---- tiles -------------------------------------------------------------------------------------------------------------------------------
static func gitter(parent: Node, schmal := 2) -> Container:
	var g := Gitter.new()
	g.schmal = schmal
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	g.mouse_filter = Control.MOUSE_FILTER_PASS
	if parent != null:
		parent.add_child(g)
	return g


static func hinein(g: Container, c: Control) -> Control:
	g.add_child(c)
	g.aufnehmen(c)
	return c


static func _knopf(cb: Callable, blau: bool, zu := false) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS               # (a swipe scrolls the list)
	b.disabled = zu
	for st in [["normal", "akz" if blau else "panel"], ["hover", "akz" if blau else "panel"], ["pressed", "akz" if blau else "fill"], ["disabled", "panel"]]:
		b.add_theme_stylebox_override(st[0], UI.ka_box(st[1]))
	b.pressed.connect(cb)
	return b


const FORMEN := {"zelt": [[-9, 7, 0, -7, 9, 7, -9, 7], [-3, 7, 0, 1, 3, 7]], "haus": [[-8, 0, 0, -8, 8, 0], [-6, -1, -6, 8, 6, 8, 6, -1], [-2, 8, -2, 3, 2, 3, 2, 8]]}


static func symbol(kind: String, rolle := "sym") -> Control:
	if FORMEN.has(kind):                                     # (only here: tent, house)
		var d := Control.new()
		d.custom_minimum_size = Vector2(26, 26)
		d.mouse_filter = Control.MOUSE_FILTER_IGNORE
		d.draw.connect(func():
			for f in FORMEN[kind]:
				var p := PackedVector2Array()
				for i in range(0, f.size(), 2):
					p.append(Vector2(13 + f[i] * 1.3, 13 + f[i + 1] * 1.3))
				d.draw_polyline(p, UI.ka(rolle), 1.8, true))
		return d
	var i: Control = Icons.icon(kind, UI.ka(rolle), 26.0) if Icons.KINDS.has(kind) else UI.group_icon(kind)
	if Icons.KINDS.has(kind):
		i.set_meta("px", 26.0)
	i.set_meta("k_col", UI.ka(rolle))
	return i


static func kachel(titel: String, sub: String, sym: String, cb: Callable, blau := false, rolle := "txt") -> Button:
	"""symbol, name, lower line and › (kachel_feld.gd «kachel»); blue = the chosen one"""
	var b := _knopf(cb, blau)
	b.tooltip_text = titel + ("\n" + sub if sub != "" else "")
	b.set_meta("k_name", titel)
	var ge := geteilt(titel, sub)
	titel = ge[0]
	sub = ge[1]
	var h := HBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	h.add_child(symbol(sym, "akz_t" if blau else "sym"))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(name_von(titel, 17, "akz_t" if blau else rolle))
	var s := zwei_zeilen(text("", 13, "akz_t" if blau else "mut"), sub)
	s.visible = sub != ""
	v.add_child(s)
	var ar := Label.new()
	ar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UI.chevron(ar, false, UI.ka("akz_t" if blau else "chev"))
	h.add_child(ar)
	Kacheln.feld(h, "kachel")
	return b


static func wahl(titel: String, sub: String, cb: Callable, blau := false, zu := false, pic: Texture2D = null, leer := "") -> Button:
	"""a choice, with a picture on top or only text; blue = the chosen one"""
	var b := _knopf(cb, blau, zu)
	b.tooltip_text = titel + ("\n" + sub if sub != "" else "")
	b.set_meta("k_name", titel)
	var ge := geteilt(titel, sub)
	sub = ge[1]
	_inhalt(b, [name_von(ge[0], 17 if pic != null or leer != "" else 15, "chev" if zu else ("akz_t" if blau else "txt")),
			zwei_zeilen(text("", 13, "chev" if zu else ("akz_t" if blau else "mut")), sub)], pic, leer)
	(b.get_child(0).get_child(-1) as Control).visible = sub != ""
	return b


static func _inhalt(p: Control, teile: Array, pic: Texture2D = null, leer := "") -> Container:
	"""the content of a tile (kachel_bild.gd) in its button or panel; leer = the sign (or symbol, «:clock») in place of a missing picture"""
	var h := Bild.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if pic != null or leer != "":
		var o := Panel.new()
		o.mouse_filter = Control.MOUSE_FILTER_IGNORE
		o.set_meta("k_bild_oben", true)
		o.add_theme_stylebox_override("panel", UI.ka_box("fill"))
		if pic != null:
			var tr := TextureRect.new()
			tr.texture = pic
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
			tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
			tr.set_anchors_preset(Control.PRESET_FULL_RECT)
			bild(tr)
			o.clip_contents = true
			o.add_child(tr)
			ecken(o, "bg", true)
		elif leer.begins_with(":"):
			var c := CenterContainer.new()
			c.set_anchors_preset(Control.PRESET_FULL_RECT)
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			c.add_child(symbol(leer.substr(1)))
			o.add_child(c)
		else:
			var q := text(leer, 22, "mut")
			q.set_anchors_preset(Control.PRESET_FULL_RECT)
			q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			q.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			o.add_child(q)
		h.add_child(o)
	for t in teile:
		h.add_child(t)
	p.add_child(h)
	p.set_meta("k_feld", true)
	p.set_meta("k_innen", h)
	return h


static func tafel(teile: Array, pic: Texture2D = null, leer := "") -> Panel:
	"""a tile to look at (no button); a tap shows its whole text"""
	var p := Panel.new()
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.add_theme_stylebox_override("panel", UI.ka_box("panel"))
	_inhalt(p, teile, pic, leer)
	aufklappen(p, teile)
	return p


static func aufklappen(p: Control, teile: Array) -> void:
	"""a tap (no swipe) on the tile: the shortened texts whole, again: short"""
	var ab := [Vector2.INF]
	p.gui_input.connect(func(ev):
		if not (ev is InputEventMouseButton) or ev.button_index != MOUSE_BUTTON_LEFT:
			return
		if ev.pressed:
			ab[0] = ev.global_position
		elif (ab[0] as Vector2).distance_to(ev.global_position) < 10.0:
			offen(p, teile, not bool(p.get_meta("k_offen", false))))


static func offen(p: Control, teile: Array, on: bool) -> void:
	p.set_meta("k_offen", on)
	for l in teile:
		if l is Label and l.has_meta("voll"):
			l.set_meta("k_offen", on)
			l.set_meta("k_w", 0.0)
			l.max_lines_visible = -1 if on else 2
			if on:
				l.text = str(l.get_meta("voll"))
			else:
				_anpassen(l)
	if p.get_parent() is Container:
		(p.get_parent() as Container).queue_sort()


static func eintrag(titel: String, tx: String, extra: String, knopf: String, cb: Callable) -> Control:
	"""name, text (two lines, a tap shows all of it), a green line and a button"""
	var b := Button.new()
	b.text = knopf
	b.custom_minimum_size = Vector2(44, 44)
	b.pressed.connect(cb)
	var ge := geteilt(titel, tx)
	var teile := [name_von(ge[0], 17, "txt"), zwei_zeilen(text(""), ge[1])]
	if extra != "":
		teile.append(zwei_zeilen(text("", 13, "grn"), extra))
	var p := tafel(teile + [b])
	p.set_meta("k_name", titel)
	return p


static func zeile(parent: Node, tx: String, knoepfe: Array) -> Control:
	"""one line of a list: a field over the whole width, the text and its buttons (they go below when it is narrow)"""
	var p := PanelContainer.new()
	var sb := UI.ka_box("panel", UI.KA_RUND, 10)
	sb.content_margin_left = 14
	p.add_theme_stylebox_override("panel", sb)
	parent.add_child(p)
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 8)
	f.add_theme_constant_override("v_separation", 8)
	p.add_child(f)
	var l := text(tx, 15, "txt")
	l.custom_minimum_size = Vector2(170, 44)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	f.add_child(l)
	for b in knoepfe:
		(b as Control).custom_minimum_size = Vector2(maxf(44.0, b.custom_minimum_size.x), 44)
		f.add_child(b)
	return p


static func umbrechen(h: HBoxContainer) -> void:
	"""a line that is too long for the phone: its name above, the rest wraps (only for content that is built anew)"""
	var p := h.get_parent()
	var at := h.get_index()
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 8)
	f.add_theme_constant_override("v_separation", 8)
	for c in h.get_children():
		if c.is_queued_for_deletion():
			continue
		h.remove_child(c)
		if c is Label and f.get_child_count() == 0 and p.get_child(at) == h:
			c.custom_minimum_size = Vector2.ZERO
			c.add_theme_color_override("font_color", UI.ka("txt"))
			p.add_child(c)
			p.move_child(c, at)
			at += 1
		else:
			if c is LineEdit:
				c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			elif c is Button:
				c.custom_minimum_size.x = minf(c.custom_minimum_size.x, 88.0)   # (three side by side on a phone)
			f.add_child(c)
	p.add_child(f)
	p.move_child(f, at)
	p.remove_child(h)
	h.queue_free()


# ---- pictures ------------------------------------------------------------------------------------------------------------------------------
static func bild(c: CanvasItem) -> void:
	"""a picture keeps its colours in «Hell»: turned round here, farbschema.gd turns it back"""
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = Shader.new()
		_mat.shader.code = BILD_SH
	c.material = _mat if UI.theme_now == "light" else null


static func echt(c: Color) -> Color:
	"""a colour that must look the same in «Hell» (e.g. of a jacket)"""
	return UI.vor(c) if UI.theme_now == "light" else c


static func ecken(d: Control, rolle := "bg", nur_oben := false) -> Control:
	"""round corners over a picture or a map, in the colour of the ground"""
	var e := Control.new()
	e.set_anchors_preset(Control.PRESET_FULL_RECT)
	e.mouse_filter = Control.MOUSE_FILTER_IGNORE
	e.draw.connect(func():
		var r := float(UI.KA_RUND)
		var s := e.size
		var links: bool = nur_oben and d.get_parent() != null and d.size.x < (d.get_parent() as Control).size.x - 1.0
		for i in 4:                                          # top left, top right, bottom right, bottom left
			if (nur_oben and not links and i > 1) or (links and i in [1, 2]):
				continue
			var ec := Vector2(s.x if i in [1, 2] else 0.0, s.y if i > 1 else 0.0)
			var in_ := Vector2(-1 if i in [1, 2] else 1, -1 if i > 1 else 1)
			var p := PackedVector2Array([ec])
			for k in 9:
				var a := PI * 0.5 * k / 8.0
				p.append(ec + in_ * Vector2(r - r * cos(a), r - r * sin(a)))
			e.draw_colored_polygon(p, UI.ka(rolle)))
	d.add_child(e)
	return e


static func farbe_box(c: Color, on: bool) -> StyleBoxFlat:
	"""the button of a colour (jacket); the chosen one has a ring"""
	var k := UI.ka_box("panel", UI.KA_RUND, 4)
	k.bg_color = echt(c)
	k.border_color = UI.ka("txt" if on else "sw")
	k.set_border_width_all(4 if on else 1)
	return k
