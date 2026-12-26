extends RefCounted
## Stil «Kacheln» (Nr. sim-35, Teil B Block 4 und 5) für die Menüs über dem Spiel und die eigenen Fenster: Pausenmenüs, Fundbuch, Figur,
## Rucksack, Werkstatt, Roboter-Labor, Entwickler, Kinder, TV. Dieselben Farben, Rundungen und Felder wie «Mehr» (ui_style.gd KA,
## kachel_feld.gd, kachel_gitter.gd); in den anderen Stilen tut hier nichts etwas.
##   fenster(main, win, opt)   beim Bauen, in jedem Stil: das Fenster ist bekannt (main.set_stil ruft stil() auf) und wird umgebaut
##   neu(win)                  nach jedem Neubau eines Teils darin
##   kachel(b, symbol)         beim Bauen: dieser Knopf ist in «Kacheln» eine Kachel. Der Knopf bleibt derselbe (Wirkung, Fokus, Name); sein
##                             Text steht dann im Feld: erste Zeile = Name, der Rest = Unterzeile (höchstens zwei Zeilen)
##   titel(l) · bild(c)        Titel des Fensters · ein Bild, das in «Hell» seine Farben behält
## opt: "bauen" Callable: der Inhalt wird nach dem Umschalten des Stils neu gebaut · "einzeln" true: eine Leiste ohne Fläche, jeder Knopf für sich · "klein" true: das Fenster ist so gross wie sein Inhalt · "selbst" true: nur «bauen» · "bg" false = eigene Fläche lassen · "mitte" Breite: das Fenster steht in der Mitte · "flach" Callable -> bool:
##      niedrige Kacheln (Handy quer), dazu "schalter2": die Schalter nebeneinander · "nach" Callable: danach (Platz neu rechnen)
## Hell / Rotlicht: farbschema.gd liegt auf Ebene 62; für Fenster darüber gibt es hier eine zweite, gleiche Schicht.

const UI = preload("res://scripts/ui_style.gd")
const Kacheln = preload("res://scripts/kacheln.gd")
const Icons = preload("res://scripts/mehr_icons.gd")
const Sym = preload("res://scripts/symbole.gd")
const Farb = preload("res://scripts/farbschema.gd")
const Knopf = preload("res://scripts/kachel_knopf.gd")
const OBEN := 120                       # the second layer of «Hell»: above the games (kit_hud.gd 115)
const BILD_SH := "shader_type canvas_item;
void fragment() {
	vec3 c = COLOR.rgb;
	float l = (max(c.r, max(c.g, c.b)) + min(c.r, min(c.g, c.b))) * 0.5;
	COLOR.rgb = clamp(c + vec3(1.0 - 2.0 * l), 0.0, 1.0);
}"

# more shapes in the units of symbole.gd (20 × 20), only for these menus
const FORMEN := {
	"back": [["l", 3, 10, 17, 10], ["p", [8.5, 4.5, 3, 10, 8.5, 15.5]]],
	"map": [["p", [2, 5, 7, 3, 13, 5, 18, 3, 18, 15, 13, 17, 7, 15, 2, 17, 2, 5]], ["l", 7, 3, 7, 15], ["l", 13, 5, 13, 17]],
	"food": [["p", [3, 12, 5, 6.5, 10, 4.5, 15, 6.5, 17, 12, 3, 12]], ["l", 2, 15.5, 18, 15.5], ["l", 7, 7.5, 8, 9.5], ["l", 12, 7.5, 13, 9.5]],
	"pot": [["p", [4, 8, 4, 16, 16, 16, 16, 8]], ["l", 2, 8, 18, 8], ["l", 7, 2, 7, 5], ["l", 10, 1.5, 10, 5], ["l", 13, 2, 13, 5]],
	"drop": [["p", [5.2, 11, 10, 2.5, 14.8, 11]], ["a", 10, 12.7, 5.1, -0.1, 1.1]],
	"fill": [["p", [4, 4, 5.5, 18, 14.5, 18, 16, 4]], ["p", [4.7, 10, 7.5, 8.8, 10, 10, 12.5, 11, 15.3, 10]]],
	"aid": [["r", 2, 6, 16, 11], ["p", [7, 6, 7, 3, 13, 3, 13, 6]], ["l", 10, 8.5, 10, 14.5], ["l", 7, 11.5, 13, 11.5]],
	"rope": [["l", 10, 1, 10, 13], ["p", [6, 9.5, 10, 13.5, 14, 9.5]], ["l", 3, 18, 17, 18]],
	"tent": [["p", [1.5, 17, 10, 3, 18.5, 17, 1.5, 17]], ["p", [7, 17, 10, 11, 13, 17]]],
	"zurueck": [["a", 10, 10, 7.5, 1.25, 3.0], ["p", [4.5, 1, 4.5, 5.3, 8.8, 5.3]], ["l", 10, 10, 10, 6], ["l", 10, 10, 7, 11.5]],
	"vor": [["a", 10, 10, 7.5, 0.0, 1.75], ["p", [15.5, 1, 15.5, 5.3, 11.2, 5.3]], ["l", 10, 10, 10, 6], ["l", 10, 10, 13, 11.5]],
	"weg": [["c", 4, 16, 1.8], ["c", 16, 4, 1.8], ["p", [6, 16, 13, 16, 14, 14.5, 13, 12, 7, 9.5, 6, 7.5, 7, 5, 13.5, 4]]],
}

static var _wins: Array = []            # [WeakRef, main, opt]
static var _oben: CanvasLayer = null
static var _kasten := {}                # colour -> the empty box
static var _bild_mat: ShaderMaterial = null


# ---- what the menus call ---------------------------------------------------------------------------------------------------------
static func fenster(main, win: Control, opt := {}) -> void:
	if _wins.is_empty() and main != null and not main.tree_exiting.is_connected(_ende):
		main.tree_exiting.connect(_ende)
	_wins = _wins.filter(func(w): return w[0].get_ref() != null and w[0].get_ref() != win)
	_wins.append([weakref(win), main, opt])
	if UI.kacheln:
		_an(main, win, opt)


static func _ende() -> void:
	"""the program ends: nothing stays in the static values (they are freed after the scripts)"""
	_wins = []
	_oben = null
	_bild_mat = null
	_kasten = {}


static func neu(win: Control) -> void:
	if not UI.kacheln:
		return
	for w in _wins:
		if w[0].get_ref() == win:
			if win.has_meta("k_flach") and bool(win.get_meta("k_flach")) != _flach(w[2]):
				aus(win)                                    # (the phone was turned: other columns)
			_an(w[1], win, w[2])


static func _flach(opt: Dictionary) -> bool:
	return opt.has("flach") and bool((opt["flach"] as Callable).call())


static func quer(c: Control) -> bool:
	"""a phone held across: low tiles, the switches side by side"""
	return c.is_inside_tree() and c.get_viewport_rect().size.y < 480.0


static func breite(c: Control, w: float) -> float:
	"""as wide as wanted, never wider than the picture"""
	return minf(w, c.get_viewport_rect().size.x - 16.0)


static func mitte(win: Control, w: float) -> void:
	"""a window over the game: w wide, as high as it needs, in the middle - and it stays there while the tiles find their height"""
	if not win.has_meta("k_mitte"):
		win.minimum_size_changed.connect(func(): if UI.kacheln: _mitte.call_deferred(win))
	win.set_meta("k_mitte", w)
	_mitte(win)


static func _mitte(win) -> void:
	if not is_instance_valid(win) or not win.is_inside_tree() or not UI.kacheln:
		return
	Kacheln.merk(win, "custom_minimum_size", Vector2(breite(win, float(win.get_meta("k_mitte"))), 0))
	win.size = win.get_combined_minimum_size()
	win.position = ((win.get_viewport_rect().size - win.size) * 0.5).floor()


static func stil(main, on: bool) -> void:
	"""main.set_stil: off before everything is coloured anew, on after it"""
	for w in _wins.duplicate():
		var c = w[0].get_ref()
		if c == null:
			_wins.erase(w)
		elif on:
			if not c.has_meta("k_ort"):                      # (Kacheln -> Kacheln, light / dark: the place from before stays the one)
				c.set_meta("k_ort", [c.get_viewport_rect().size, Kacheln.alle(c).size(), c.offset_left, c.offset_top, c.offset_right, c.offset_bottom])
			_an(main, c, w[2])
		else:
			aus(c)
			_klein(c, w[2])


static func bauen() -> void:
	"""main.set_stil, at the end, for every style: menus with «bauen» build their content anew"""
	for w in _wins:
		if w[0].get_ref() != null and w[2].has("bauen"):
			(w[2]["bauen"] as Callable).call_deferred()


static func _klein(win: Control, opt: Dictionary) -> void:
	"""back in another style: a window that finds its own size gets as small as before, at its place"""
	var eigen: bool = opt.has("mitte") or bool(opt.get("klein", false))
	for i in (8 if eigen else 0):                            # (wrapped lines know their height only after a frame)
		await win.get_tree().process_frame
		if not is_instance_valid(win) or not win.is_inside_tree() or UI.kacheln:
			return
		win.reset_size()
		if opt.has("mitte"):
			win.position = (win.get_viewport_rect().size - win.size) * 0.5
	if opt.has("nach"):
		(opt["nach"] as Callable).call_deferred()
	if not win.is_inside_tree():
		return
	for i in (0 if eigen else 8):
		await win.get_tree().process_frame
		if not is_instance_valid(win) or not win.is_inside_tree() or UI.kacheln:
			return
	for b in Kacheln.alle(win):                              # (a button with wrapped text keeps the height of its two lines from «Kacheln»)
		if b is Button and b.autowrap_mode != TextServer.AUTOWRAP_OFF:
			b.update_minimum_size()
	if win.has_meta("k_ort"):                                # (mitte(): the place and the width it had before - else it stays as wide as «Liste» needs)
		var o: Array = win.get_meta("k_ort")
		win.remove_meta("k_ort")
		if win.has_meta("k_mitte") and o[0] == win.get_viewport_rect().size and o[1] == Kacheln.alle(win).size():
			win.offset_left = o[2]
			win.offset_top = o[3]
			win.offset_right = o[4]
			win.offset_bottom = o[5]


static func kachel(b: Button, symbol: String) -> Button:
	b.set_meta("k_sym", symbol)
	return b


static func titel(l: Label) -> Label:
	l.set_meta("k_titel", true)
	return l


static func bild(c: CanvasItem) -> void:
	c.set_meta("k_bild", true)


# ---- on --------------------------------------------------------------------------------------------------------------------------
static func _an(main, win: Control, opt: Dictionary) -> void:
	if bool(opt.get("selbst", false)):                      # (the menu builds itself for each style, «bauen»)
		return
	if bool(opt.get("einzeln", false)):                     # (a bar over the picture: each button for itself)
		for b in win.get_children():
			if b is Button:
				_schicht(main, b)
	else:
		_schicht(main, win)
	if win is PanelContainer and bool(opt.get("bg", true)):
		var p := UI.ka_box("bg", int(opt.get("rund", UI.KA_RUND)), int(opt.get("rand", 16)))
		Kacheln.merk(win, "theme_override_styles/panel", p)
	if not _hat_theme(win):
		Kacheln.merk(win, "theme", UI.theme())
	var flach := _flach(opt)
	win.set_meta("k_flach", flach)
	for n in Kacheln.alle(win):
		if n.has_meta("k_teil") or n.has_meta("k_lassen"):
			continue
		if n.has_meta("k_bild"):
			_bild(n)
		if n is Button:
			_knopf(n, opt, flach)
			_umbruch(n)
			if n is CheckBox:                                # (the frame of an empty box was hardly to be seen on these surfaces)
				for st in [["unchecked", false], ["checked", true], ["unchecked_disabled", false], ["checked_disabled", true]]:
					Kacheln.merk(n, "theme_override_icons/" + st[0], _haken(st[1], st[0].ends_with("disabled")))
		elif n is ItemList:
			Kacheln.merk(n, "theme_override_styles/panel", UI.ka_box("panel", 12, 8))
		elif n is PanelContainer and n != win:
			_karte(n)
	for n in Kacheln.alle(win):                              # a plain button between tiles (the blue main one): a row for itself
		if n is Button and not n.has_meta("k_sym") and not n.has_meta("k_feld") and not (n is CheckButton) \
				and n.get_parent().get_children().any(func(x): return x.has_meta("k_sym")):
			n.set_meta("k_feld", true)
			if not flach:
				n.set_meta("k_voll", true)
	for n in Kacheln.alle(win):                              # (after the surfaces: a text is measured on the one it stands on)
		if n is Label and not _in_teil(n):
			_text(n)
	Kacheln.an(win)
	if opt.has("mitte"):
		mitte(win, float(opt["mitte"]))
	if opt.has("nach"):
		(opt["nach"] as Callable).call_deferred()


static func _hat_theme(n: Node) -> bool:
	while n is Control:
		if n.theme != null and n.theme.has_meta("ui_th"):
			return true
		n = n.get_parent()
	return false


static func _in_teil(n: Node) -> bool:
	while n != null:
		if n.has_meta("k_teil") or n.has_meta("k_lassen"):
			return true
		if n is PanelContainer:
			return false
		n = n.get_parent()
	return false


static func _karte(p: PanelContainer) -> void:
	"""a card in the window: the plain round surface of «Kacheln»"""
	var sb := p.get_theme_stylebox("panel")
	if sb == null or not (sb is StyleBoxFlat) or sb.has_meta("k_fest"):
		return
	var k := UI.ka_box("panel")
	for s in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		k.set_content_margin(s, maxf(12.0, sb.get_margin(s)))
	Kacheln.merk(p, "theme_override_styles/panel", k)


static func _knopf(b: Button, opt: Dictionary, flach: bool) -> void:
	if b.has_meta("k_sym"):
		_kachel_an(b, flach)
	elif b.has_meta("k_blau") or _blau(b):                   # the main button (also of a menu that has none in the other styles)
		for st in [["normal", 0.0], ["hover", 0.0], ["pressed", 0.15 if not b.toggle_mode else 0.0], ["hover_pressed", 0.0]]:
			var k := UI.ka_box("akz")
			k.bg_color = k.bg_color.darkened(st[1])
			_raender(k, b)
			Kacheln.merk(b, "theme_override_styles/" + st[0], k)
		for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
			Kacheln.merk(b, "theme_override_colors/" + c, UI.ka("akz_t"))
	elif _grau(b):
		for st in ["normal", "hover", "pressed", "hover_pressed"]:
			var an: bool = st in ["pressed", "hover_pressed"]
			var k := UI.ka_box("akz" if an else "fill")
			_raender(k, b)
			Kacheln.merk(b, "theme_override_styles/" + st, k)
		Kacheln.merk(b, "theme_override_styles/disabled", b.get("theme_override_styles/normal"))
	elif b is CheckButton and b.text != "":
		_schalter(b, 2 if flach and bool(opt.get("schalter2", false)) else 1)
	elif b.text.strip_edges() in ["✕", "×", "‹"] or b.has_meta("k_x"):
		Kacheln.merk(b, "flat", false)
		Kacheln.merk(b, "custom_minimum_size", Vector2(44, 44))
		Kacheln.merk(b, "size_flags_vertical", Control.SIZE_SHRINK_CENTER)
		Kacheln.merk(b, "theme_override_font_sizes/font_size", 20)
		for c in b.get_children():                          # (a drawn × of its own size: in the middle, in the colour of the text)
			if c.has_meta("col"):
				if not c.has_meta("k_col"):
					c.set_meta("k_col", c.get_meta("col"))
				c.set_meta("col", UI.ka("txt"))
				c.queue_redraw()
			if c is Control and c.anchor_right == 0.0:
				Kacheln.merk(c, "position", ((Vector2(44, 44) - c.custom_minimum_size) * 0.5).floor())
			elif c is Control:
				for o in [["offset_left", 13.0], ["offset_top", 13.0], ["offset_right", -13.0], ["offset_bottom", -13.0]]:
					Kacheln.merk(c, o[0], o[1])
		for st in ["normal", "hover", "pressed"]:
			Kacheln.merk(b, "theme_override_styles/" + st, UI.ka_box("akz" if st == "pressed" else "fill"))


static func _umbruch(b: Button) -> void:
	"""a button as wide as its column: a long name breaks into two lines instead of making the window wider"""
	var p := b.get_parent()
	if b.text != "" and not (b is OptionButton) and (p is VBoxContainer or (p is GridContainer and (b.size_flags_horizontal & Control.SIZE_EXPAND) != 0)) \
			and (b.size_flags_horizontal & Control.SIZE_FILL) != 0:
		Kacheln.merk(b, "autowrap_mode", TextServer.AUTOWRAP_WORD_SMART)


static func _haken(an: bool, zu: bool) -> Texture2D:
	"""the box to tick, 22 px: an empty frame, or blue with the tick"""
	var c := UI.ka("chev" if zu else ("acc" if an else "mut"))
	if an:
		return Sym.tex("check", 22, c)
	var key := c.to_html()
	if not _kasten.has(key):
		var img := Image.create(22, 22, false, Image.FORMAT_RGBA8)
		for y in 22:
			for x in 22:
				var d := maxf(absf(x - 10.5), absf(y - 10.5))
				if d >= 6.6 and d <= 8.6:
					img.set_pixel(x, y, c)
		_kasten[key] = ImageTexture.create_from_image(img)
	return _kasten[key]


static func _raender(k: StyleBoxFlat, b: Button) -> void:
	"""the margins of the button as it was (room for its symbol), never less than those of «Kacheln»"""
	var sb = b.get("theme_override_styles/normal")
	for s in [[SIDE_LEFT, 12.0], [SIDE_RIGHT, 12.0], [SIDE_TOP, 6.0], [SIDE_BOTTOM, 6.0]]:
		k.set_content_margin(s[0], maxf(s[1], sb.content_margin_left if s[0] == SIDE_LEFT and sb is StyleBoxFlat else 0.0))


static func _grau(b: Button) -> bool:
	"""the grey of an ordinary button, drawn by the menu itself (a part of a choice, a button with a symbol)"""
	var sb = b.get("theme_override_styles/normal")
	return sb is StyleBoxFlat and not b.flat and (UI._same(sb.bg_color, UI.BTN2) or UI._same(sb.bg_color, UI.FIELD) or UI._same(sb.bg_color, UI.ka("fill")))


static func _blau(b: Button) -> bool:
	"""blue in the classic look too (UI.primary, a chosen part)"""
	var sb = b.get("theme_override_styles/normal")
	return sb is StyleBoxFlat and (UI._same(sb.bg_color, UI.ACC) or UI._same(sb.bg_color, UI.ka("akz")))


static func _schalter(b: CheckButton, spalten: int) -> void:
	"""a switch with its own text: a field over the whole width, bright while it is on (kachel_feld.gd «schalter», broad)"""
	for st in ["normal", "hover", "disabled", "pressed", "hover_pressed"]:
		var an: bool = st in ["pressed", "hover_pressed"]
		var k := UI.ka_box("an" if an else "karte_aus")
		k.content_margin_left = 14
		k.content_margin_right = 14
		k.content_margin_top = 8
		k.content_margin_bottom = 8
		Kacheln.merk(b, "theme_override_styles/" + st, k)
	for c in [["font_color", "txt"], ["font_hover_color", "txt"], ["font_focus_color", "txt"], ["font_pressed_color", "an_t"], ["font_hover_pressed_color", "an_t"]]:
		Kacheln.merk(b, "theme_override_colors/" + c[0], UI.ka(c[1]))
	Kacheln.merk(b, "theme_override_font_sizes/font_size", 15)
	Kacheln.merk(b, "custom_minimum_size", Vector2(0, 56))
	if b.get_parent() is VBoxContainer or b.get_parent() is Kacheln.Gitter:      # (in a row with others: as wide as its text)
		Kacheln.merk(b, "autowrap_mode", TextServer.AUTOWRAP_WORD_SMART)
		Kacheln.merk(b, "size_flags_horizontal", Control.SIZE_EXPAND_FILL)
	if spalten > 1:
		b.set_meta("k_feld", true)


static func _text(l: Label) -> void:
	"""colours of the classic look or of a game -> the roles of «Kacheln», readable on its surface; no dark edge round the letters"""
	if l.has_meta("k_roh"):                                  # UI.heading(): small capitals -> a heading like on the page
		Kacheln.merk(l, "text", str(l.get_meta("k_roh")))
		Kacheln.merk(l, "theme_override_fonts/font", UI.ka_font(true))
		Kacheln.merk(l, "theme_override_font_sizes/font_size", 20)
		Kacheln.merk(l, "theme_override_colors/font_color", UI.ka("txt"))
		return
	if l.has_meta("k_titel"):
		Kacheln.merk(l, "horizontal_alignment", HORIZONTAL_ALIGNMENT_LEFT)
		Kacheln.merk(l, "theme_override_fonts/font", UI.heading_font())
		Kacheln.merk(l, "theme_override_font_sizes/font_size", 22)
		Kacheln.merk(l, "theme_override_colors/font_color", UI.ka("txt"))
	elif l.has_theme_color_override("font_color"):
		var r := rolle(l.get_theme_color("font_color"))
		if r != "":
			Kacheln.merk(l, "theme_override_colors/font_color", UI.ka(r))
	if l.has_theme_constant_override("outline_size"):
		Kacheln.merk(l, "theme_override_constants/outline_size", 0)


static func rolle(c: Color) -> String:
	"""which role a text colour has; "" = already one of «Kacheln»"""
	for k in ["txt", "mut", "acc", "grn", "org", "red", "akz_t", "an_t", "sym", "chev"]:
		if c.is_equal_approx(UI.ka(k)):
			return ""
	for k in ["txt", "mut", "acc", "grn", "org", "red"]:
		if UI._same(c, UI.CL[k]):
			return k
	if c.s > 0.42 and c.v > 0.3:
		if c.h < 0.045 or c.h > 0.92:
			return "red"
		return "org" if c.h < 0.19 else ("grn" if c.h < 0.45 else "acc")
	return "txt" if c.get_luminance() > 0.72 or c.get_luminance() < 0.1 else "mut"      # (very dark: the text on a white field of the lab)


# ---- a button as a tile ------------------------------------------------------------------------------------------------------------
static func _kachel_an(b: Button, flach: bool) -> void:
	var h: BoxContainer = b.get_meta("k_in") if b.has_meta("k_in") else null
	if h == null or not is_instance_valid(h):
		h = Knopf.new()
		h.set_meta("k_teil", true)
		h.set_anchors_preset(Control.PRESET_FULL_RECT)
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(symbol(str(b.get_meta("k_sym"))))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 0)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(v)
		for i in 2:
			var l := Label.new()
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
			v.add_child(l)
		var ar := Label.new()
		ar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UI.chevron(ar, false, UI.ka("chev"))
		h.add_child(ar)
		b.add_child(h)
		Kacheln.feld_teil(h, "kachel")
		b.set_meta("k_in", h)
		if not b.has_meta("k_hook"):
			b.set_meta("k_hook", true)
			b.draw.connect(func(): _stand(b))
	h.flach = flach
	h.get_child(2).visible = not flach                       # (no room for the ›)
	Kacheln.merk(b, "custom_minimum_size", Vector2.ZERO)
	for st in [["normal", "panel"], ["hover", "panel"], ["pressed", "fill"], ["hover_pressed", "fill"], ["disabled", "panel"]]:
		var k := UI.ka_box(st[1])
		if st[0] == "hover":
			k.bg_color = k.bg_color.lightened(0.06)
		Kacheln.merk(b, "theme_override_styles/" + st[0], k)
	_uebernehmen(b)
	_farben(b)


static func _uebernehmen(b: Button) -> void:
	"""the text of the button moves into its field (also when the game sets a new one later)"""
	var h = b.get_meta("k_in") if b.has_meta("k_in") else null
	if h == null or not is_instance_valid(h) or not UI.kacheln:
		return
	Kacheln.merk(b, "text", b.text)
	if b.text == "":
		return
	b.get_meta("k_alt")["text"] = b.text
	b.set_meta("k_text", b.text)
	var z := Sym.clean(b.text)
	var ls: Array = h.get_child(1).get_children()
	ls[0].text = z.get_slice("\n", 0)
	ls[1].text = z.substr(z.find("\n") + 1) if z.contains("\n") else ""
	ls[1].visible = ls[1].text != ""
	b.text = ""


static func _stand(b: Button) -> void:
	if not UI.kacheln or not b.has_meta("k_in"):
		return
	if b.text != "":
		_uebernehmen.call_deferred(b)
	if bool(b.get_meta("k_zu", false)) != b.disabled:
		_farben.call_deferred(b)


static func _farben(b: Button) -> void:
	var h = b.get_meta("k_in") if b.has_meta("k_in") else null
	if h == null or not is_instance_valid(h):
		return
	b.set_meta("k_zu", b.disabled)
	h.get_child(0).set_meta("col", UI.ka("chev" if b.disabled else "sym"))
	h.get_child(0).queue_redraw()
	var ls: Array = h.get_child(1).get_children()
	ls[0].add_theme_color_override("font_color", UI.ka("chev" if b.disabled else "txt"))
	ls[1].add_theme_color_override("font_color", UI.ka("chev" if b.disabled else "mut"))


static func symbol(kind: String) -> Control:
	"""a drawn symbol, 26 px: of «Mehr» (mehr_icons.gd) or one of symbole.gd drawn with lines"""
	if Icons.KINDS.has(kind):
		var ic := Icons.icon(kind, UI.ka("sym"), 26.0)
		ic.set_meta("px", 26.0)
		return ic
	var d := Control.new()
	d.custom_minimum_size = Vector2(26, 26)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.set_meta("col", UI.ka("sym"))
	d.draw.connect(func(): male(d, kind, d.get_meta("col")))
	return d


static func male(d: CanvasItem, kind: String, col: Color, k := 1.3, w := 2.0, o := Vector2.ZERO) -> void:
	"""a shape of symbole.gd (20 × 20 units) as lines, k = size of a unit"""
	for s in FORMEN.get(kind, Sym.SHAPES.get(kind, [])):
		match str(s[0]):
			"l":
				d.draw_polyline(PackedVector2Array([o + Vector2(s[1], s[2]) * k, o + Vector2(s[3], s[4]) * k]), col, w, true)
			"p":
				var ps := PackedVector2Array()
				for i in range(0, s[1].size(), 2):
					ps.append(o + Vector2(s[1][i], s[1][i + 1]) * k)
				d.draw_polyline(ps, col, w, true)
			"a":
				d.draw_arc(o + Vector2(s[1], s[2]) * k, s[3] * k, s[4] * PI, s[5] * PI, 24, col, w, true)
			"c":
				d.draw_circle(o + Vector2(s[1], s[2]) * k, s[3] * k, col)
			"r":
				d.draw_rect(Rect2(o + Vector2(s[1], s[2]) * k, Vector2(s[3], s[4]) * k), col, false, w)
			"R":
				d.draw_rect(Rect2(o + Vector2(s[1], s[2]) * k, Vector2(s[3], s[4]) * k), col)


# ---- off ---------------------------------------------------------------------------------------------------------------------------
static func aus(win: Control) -> void:
	"""exactly back (Meta «k_alt»), the parts added here are gone"""
	Kacheln.aus(win)
	for n in Kacheln.alle(win):
		if not is_instance_valid(n):
			continue
		if n.has_meta("k_col"):
			n.set_meta("col", n.get_meta("k_col"))
			n.remove_meta("k_col")
			n.queue_redraw()
		if not n.has_meta("k_in"):
			if n is Button and n.has_meta("k_feld") and not n.has_meta("k_innen"):
				n.remove_meta("k_feld")
				if n.has_meta("k_voll"):
					n.remove_meta("k_voll")
			continue
		var h: Node = n.get_meta("k_in")
		for m in ["k_in", "k_feld", "k_innen", "k_breit", "k_zu", "k_text"]:
			if n.has_meta(m):
				n.remove_meta(m)
		n.remove_child(h)
		h.queue_free()


# ---- light and red -------------------------------------------------------------------------------------------------------------------
static func _schicht(main, win: Control) -> void:
	if main.get("mehr") == null or main.mehr.farben == null:
		return
	var f = main.mehr.farben
	var cl := win.get_canvas_layer_node()
	if cl != null and cl.layer >= f.layer and win.get_viewport() == main.get_viewport():
		if _oben == null or not is_instance_valid(_oben):
			_oben = Farb.new()
			_oben.main = main
			main.add_child(_oben)
			_oben.layer = OBEN
			_oben.add_to_group("k_schicht")
		f = _oben
		f.set_mode(UI.theme_now)
	f.register(win, "kacheln")


static func _bild(c: CanvasItem) -> void:
	Kacheln.merk(c, "material", _bild_material())


static func _bild_material() -> ShaderMaterial:
	if UI.theme_now != "light":
		return null
	if _bild_mat == null:
		_bild_mat = ShaderMaterial.new()
		_bild_mat.shader = Shader.new()
		_bild_mat.shader.code = BILD_SH
	return _bild_mat


static func bild_an(c: CanvasItem) -> void:
	"""a picture in a menu that builds itself for each style (kids.gd)"""
	if UI.kacheln:
		c.material = _bild_material()
