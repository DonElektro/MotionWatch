extends RefCounted
## The look of the web page of MoveEye for the window of the simulator (from 3D-1.13): the same colours (dark blue-grey,
## cards with round corners, blue accent), small spaced capitals as headings, buttons like on the page.

const BG := Color("#0a0e14")
const PANEL := Color("#111822")
const PANEL2 := Color("#151e2b")
const LINE := Color("#1f2b3a")
const TXT := Color("#e8eef5")
const MUT := Color("#8a9bb0")
const ACC := Color("#3b8cff")
const GRN := Color("#3fcf6b")
const ORG := Color("#f59a4a")
const RED := Color("#ff4d4d")
const FIELD := Color("#0c121a")
const BTN2 := Color("#1a2433")


# real-layout-leiste: «Symbole farbig | schlicht» like MoveEye. schlicht (true): grey, green while on (the look up to 3.19);
# farbig: every symbol in its own colour, a green dot while on (orange: something to watch)
static var motion_still := false             # 3.23 «Bewegung reduzieren» (main.gd motion_reduced): Logo, Blinki, Wippen still
static var icons_plain := false              # 3.23: «Symbole farbig» is the standard
const ICON_COL := {"link": Color("#3b8cff"), "keys": Color("#b38cff")}


# ---- Sim 3.118.0 (wie MoveEye Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026): Stil «Klassisch / Apple» -------------------------------
# Klassisch = die Werte oben, genau wie bisher. Apple = die Farben von MoveEye «html.mw-apple» (iOS dunkel): ruhiges Grau-Schwarz,
# Karten ohne Rahmen, runder (12 px), halbtransparente Flächen, Systemschrift, iPhone-Schalter (grün), Segment-Auswahl, Symbole auf
# einem grauen Quadrat. box() / theme() bauen im Stil, der gerade gilt; stil_apple.gd färbt beim Umschalten das offene Fenster um.
static var apple := false
const AP := {"bg": Color("#161618"), "panel": Color("#1c1c1e"), "line": Color("#38383a"), "txt": Color("#ffffff"), "mut": Color("#8e8e93"),
		"acc": Color("#0a84ff"), "grn": Color("#30d158"), "org": Color("#ff9f0a"), "red": Color("#ff453a"),
		"fill": Color(0.463, 0.463, 0.502, 0.24), "ic": Color("#2c2c2e"), "chev": Color("#5b5b60"), "sel": Color("#636366"), "sw": Color("#39393d")}
const AP_BG_A := 0.88                  # the panel over the 3D view: translucent (like the header of the web page)
const AP_PANEL_A := 0.94               # cards: a little translucent
const CL := {"bg": BG, "panel": PANEL, "panel2": PANEL2, "line": LINE, "txt": TXT, "mut": MUT, "acc": ACC, "grn": GRN, "org": ORG,
		"red": RED, "field": FIELD, "btn2": BTN2}


# ---- Stil «Kacheln» (Nr. sim-34, wie MoveEye ab 5.35.0: html.mw-apple.mw-kacheln, Werte --k-… dunkel / hell) --------------------------
# «Kacheln» baut auf dem Weg von «Liste» (intern «apple») auf: apple UND kacheln sind wahr. Alle Flächen decken, keine Unschärfe.
# Hell: farbschema.gd dreht die Helligkeit des fertigen Bildes um; ka() gibt darum die Farbe, die NACH dem Umdrehen genau der helle Wert
# von MoveEye ist (vor() ist seine eigene Umkehrung). acc = blaue Schrift, akz = blaue Fläche mit weisser Schrift (akz_t).
static var kacheln := false
static var tablet := false                # Nr. sim-64: Schalter «Tablet» (tablet.gd): breiter Balken, hohe Zeilen
static var pad_vorn := false              # Nr. sim-83: Tablet, aber zuletzt ein Controller oder die SpaceMouse (tablet.gd)


static func finger() -> bool:
	"""spielt man mit dem Finger? Die eine Frage für alle Finger-Tasten (Nr. sim-83): ein Touchscreen, den Godot kennt (Handy, iPad), oder
	der Schalter «Tablet» - unter Linux kennt Godot keinen. Mit «Tablet» gehen die Tasten weg, solange ein Controller oder die SpaceMouse lenkt"""
	return DisplayServer.is_touchscreen_available() or (tablet and not pad_vorn)


const KA := {"bg": Color("#0b0b0c"), "panel": Color("#232326"), "karte_aus": Color("#232326"), "txt": Color("#ffffff"), "mut": Color("#b1b1b7"),
		"fill": Color("#38383c"), "chev": Color("#8e8e95"), "sw": Color("#66666d"), "akz": Color("#1f6feb"), "akz_t": Color("#ffffff"),
		"acc": Color("#74b3ff"), "regler": Color("#3b8cff"), "sym": Color("#ffb469"), "an": Color("#f4f4f6"), "an_t": Color("#111113"),
		"red": Color("#ff9a94"), "grn": Color("#6ee08f"), "org": Color("#ffb057"), "line": Color(0, 0, 0, 0)}
const KA_HELL := {"bg": Color("#e9e9ed"), "panel": Color("#ffffff"), "karte_aus": Color("#d9d9de"), "txt": Color("#111113"), "mut": Color("#56565d"),
		"fill": Color("#dadade"), "chev": Color("#66666c"), "sw": Color("#85858d"), "akz": Color("#1f6feb"), "akz_t": Color("#ffffff"),
		"acc": Color("#1250b5"), "regler": Color("#1f6feb"), "sym": Color("#b34a00"), "an": Color("#ffffff"), "an_t": Color("#111113"),
		"red": Color("#a3121c"), "grn": Color("#0d5c26"), "org": Color("#8a3800"), "line": Color(0, 0, 0, 0)}
const KA_LUFT := 8.0                   # free room between a list and its scroll bar
const KA_RUND := 22                    # --k-rund (Felder, Karten, Knöpfe); kleinere Teile 12


static func vor(c: Color) -> Color:
	"""the lightness turned round (HSL), hue and chroma stay - what the shader of farbschema.gd does for «Hell»"""
	var l := (maxf(c.r, maxf(c.g, c.b)) + minf(c.r, minf(c.g, c.b))) * 0.5
	return Color(c.r + 1.0 - 2.0 * l, c.g + 1.0 - 2.0 * l, c.b + 1.0 - 2.0 * l, c.a)


static func ka(k: String) -> Color:
	k = {"panel2": "panel", "field": "fill", "btn2": "fill", "ic": "fill", "sel": "akz"}.get(k, k)
	if theme_now == "light":
		var h: Color = KA_HELL.get(k, KA_HELL["txt"])
		return h if h.a == 0.0 else vor(h)
	return KA.get(k, KA["txt"])


static func av(k: String) -> Color:
	"""a value of «Liste» (AP) or, in «Kacheln», of KA"""
	return ka(k) if kacheln else AP[k]


static func ka_box(k: String, r := KA_RUND, pad := 0) -> StyleBoxFlat:
	"""a plain round surface of «Kacheln» (its colour is final: to_apple leaves it alone)"""
	var s := StyleBoxFlat.new()
	s.bg_color = ka(k)
	s.set_corner_radius_all(r)
	s.set_content_margin_all(pad)
	s.anti_aliasing = true
	s.set_meta("k_fest", true)
	return s


static func ka_font(fett := false) -> Font:
	if not fett:
		return apple_font()
	var fv := FontVariation.new()
	fv.base_font = apple_font()
	fv.variation_embolden = 0.5
	return fv


static func _ka_ton(c: Color, flaeche: bool) -> Color:
	"""a colour of the classic look -> its role in «Kacheln»; surfaces are never translucent (a faint tint = no surface)"""
	var m := c
	for k in ["bg", "panel", "panel2", "line", "txt", "mut", "acc", "grn", "org", "red", "field", "btn2"]:
		if _same(c, CL[k]):
			m = ka("akz" if k == "acc" and flaeche else k)
			break
	if _same(c, Color("#2a3542")):
		m = ka("sw")
	if flaeche:
		for d in [0.15, 0.2, 0.25, 0.3, 0.45, 0.55, 0.6]:         # (the darkened blue of a chosen / pressed part)
			if _same(c, ACC.darkened(d)):
				m = ka("akz")
		m.a = 0.0 if c.a < 0.35 or m.a == 0.0 else 1.0
	elif m.a > 0.0:
		m.a = c.a
	return m


static func farbe(k: String) -> Color:
	"""a colour of the style in use: bg panel panel2 line txt mut acc grn org red field btn2 (+ Apple only: fill ic chev sel sw)"""
	if kacheln:
		return ka(k)
	if apple:
		match k:
			"bg":
				return Color(AP["bg"], AP_BG_A)
			"panel", "panel2":
				return Color(AP["panel"], AP_PANEL_A)
			"field", "btn2":
				return AP["fill"]
		return AP.get(k, CL.get(k, TXT))
	return CL.get(k, {"fill": FIELD, "ic": BTN2, "chev": MUT, "sel": ACC, "sw": Color("#2a3542")}.get(k, TXT))


static func _same(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) < 0.004 and absf(a.g - b.g) < 0.004 and absf(a.b - b.b) < 0.004


static func ap(c: Color) -> Color:
	"""a colour of the classic look -> the same role in the Apple look (alpha kept); any other colour stays"""
	if kacheln:
		return _ka_ton(c, false)
	for k in ["bg", "panel", "panel2", "line", "txt", "mut", "acc", "grn", "org", "red", "field", "btn2"]:
		if _same(c, CL[k]):
			var m: Color
			match k:
				"bg":
					m = Color(AP["bg"], AP_BG_A)
				"panel", "panel2":
					m = Color(AP["panel"], AP_PANEL_A)
				"field", "btn2":
					m = AP["fill"]
				_:
					m = AP[k]
			m.a *= c.a
			return m
	if _same(c, Color("#2a3542")):                   # the old switch (off)
		return Color(AP["sw"], c.a)
	return c


static func to_apple(s: StyleBoxFlat) -> void:
	"""a box of the classic look in the Apple look (keeps the classic values in the box, to_classic brings them back)"""
	if s == null or s.has_meta("ap") or s.has_meta("k_fest"):
		return
	s.set_meta("ui_cl", [s.bg_color, s.border_color, [s.border_width_left, s.border_width_top, s.border_width_right, s.border_width_bottom],
			[s.corner_radius_top_left, s.corner_radius_top_right, s.corner_radius_bottom_right, s.corner_radius_bottom_left]])
	s.set_meta("ap", true)
	s.set_block_signals(true)                          # (one message at the end, not one per value)
	var frame := _same(s.border_color, LINE) or _same(s.border_color, LINE.lightened(0.25))
	s.bg_color = _ka_ton(s.bg_color, true) if kacheln else ap(s.bg_color)
	s.border_color = ap(s.border_color)
	if frame:                                          # Apple: surfaces without a frame (hairlines only between rows)
		s.set_border_width_all(0)
	for i in 4:
		var r := s.get_corner_radius(i)
		if kacheln:
			if r >= 8:
				s.set_corner_radius(i, KA_RUND if r >= 12 else 12)
		elif r >= 12:
			s.set_corner_radius(i, 12)
		elif r >= 8:
			s.set_corner_radius(i, 10)
	s.set_block_signals(false)
	s.emit_changed()


static func to_classic(s: StyleBoxFlat) -> void:
	if s == null or not s.has_meta("ap"):
		return
	var o: Array = s.get_meta("ui_cl")
	s.set_block_signals(true)
	s.bg_color = o[0]
	s.border_color = o[1]
	s.border_width_left = o[2][0]
	s.border_width_top = o[2][1]
	s.border_width_right = o[2][2]
	s.border_width_bottom = o[2][3]
	for i in 4:
		s.set_corner_radius(i, o[3][i])
	s.remove_meta("ap")
	s.remove_meta("ui_cl")
	s.set_block_signals(false)
	s.emit_changed()


static var _font: Font = null


static func apple_font() -> Font:
	"""the font of the Apple look: the system font (San Francisco on a Mac, Segoe UI on Windows, else a clean sans), the font of the
	simulator as fallback for every sign it has not"""
	if _font == null:
		var f := SystemFont.new()
		f.font_names = PackedStringArray([&"SF Pro Text", &"SF Pro Display", &".AppleSystemUIFont", &"Helvetica Neue", &"Segoe UI", &"Inter",
				&"Roboto", &"Noto Sans", &"Cantarell", &"DejaVu Sans", &"Arial"])   # (&: names, no texts to translate - sim_texte.py)
		f.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
		f.fallbacks = [ThemeDB.fallback_font]
		_font = f
	return _font


static func base_font() -> Font:
	return apple_font() if apple else ThemeDB.fallback_font


static func box(bg: Color, border := LINE, r := 10, pad := 8, bw := 1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	s.set_corner_radius_all(r)
	s.content_margin_left = pad + 2
	s.content_margin_right = pad + 2
	s.content_margin_top = pad - 2
	s.content_margin_bottom = pad - 2
	s.anti_aliasing = true
	if apple:
		to_apple(s)
	return s


static func _buttons(t: Theme, kind: String) -> void:
	if kacheln:                                        # «Kacheln»: round grey fields, pressed / chosen = blue with white text
		var rr := KA_RUND if kind == "Button" else 12
		for st in [["normal", "fill"], ["hover", "fill"], ["pressed", "akz"], ["hover_pressed", "akz"], ["disabled", "fill"]]:
			var kb := ka_box(st[1], rr)
			if st[0] == "hover":
				kb.bg_color = kb.bg_color.lightened(0.06)
			kb.content_margin_left = 12
			kb.content_margin_right = 12
			kb.content_margin_top = 6
			kb.content_margin_bottom = 6
			t.set_stylebox(st[0], kind, kb)
		var fk := ka_box("fill", rr)
		fk.draw_center = false
		fk.border_color = ka("acc")
		fk.set_border_width_all(2)
		t.set_stylebox("focus", kind, fk)
		for st in [["font_color", "txt"], ["font_hover_color", "txt"], ["font_focus_color", "txt"], ["font_pressed_color", "akz_t"],
				["font_hover_pressed_color", "akz_t"], ["font_disabled_color", "chev"]]:
			t.set_color(st[0], kind, ka(st[1]))
		return
	if apple:                                          # Apple: grey filled, no frame, pressed / chosen = blue
		var fill: Color = AP["fill"]
		t.set_stylebox("normal", kind, box(BTN2))
		t.set_stylebox("hover", kind, box(Color(fill, 0.36), Color(0, 0, 0, 0), 10, 8, 0))
		t.set_stylebox("pressed", kind, box(AP["acc"], AP["acc"], 10, 8, 0))
		t.set_stylebox("hover_pressed", kind, box(Color(AP["acc"]).lightened(0.1), AP["acc"], 10, 8, 0))
		t.set_stylebox("disabled", kind, box(Color(fill, 0.12), Color(0, 0, 0, 0), 10, 8, 0))
		var fa := box(Color(0, 0, 0, 0), Color(AP["acc"], 0.6), 10, 8, 2)
		fa.draw_center = false
		t.set_stylebox("focus", kind, fa)
		t.set_color("font_color", kind, AP["txt"])
		t.set_color("font_hover_color", kind, Color.WHITE)
		t.set_color("font_pressed_color", kind, Color.WHITE)
		t.set_color("font_hover_pressed_color", kind, Color.WHITE)
		t.set_color("font_focus_color", kind, AP["txt"])
		t.set_color("font_disabled_color", kind, Color(AP["mut"], 0.6))
		return
	t.set_stylebox("normal", kind, box(BTN2))
	t.set_stylebox("hover", kind, box(BTN2.lightened(0.07), LINE.lightened(0.25)))
	t.set_stylebox("pressed", kind, box(ACC.darkened(0.25), ACC))
	t.set_stylebox("hover_pressed", kind, box(ACC.darkened(0.15), ACC))
	t.set_stylebox("disabled", kind, box(BTN2.darkened(0.25), LINE))
	var f := box(Color(0, 0, 0, 0), ACC, 10, 8, 1)
	f.draw_center = false
	t.set_stylebox("focus", kind, f)
	t.set_color("font_color", kind, TXT)
	t.set_color("font_hover_color", kind, Color.WHITE)
	t.set_color("font_pressed_color", kind, Color.WHITE)
	t.set_color("font_hover_pressed_color", kind, Color.WHITE)
	t.set_color("font_focus_color", kind, TXT)
	t.set_color("font_disabled_color", kind, MUT.darkened(0.2))


static func theme() -> Theme:
	var t := Theme.new()
	t.set_meta("ui_th", true)                          # Sim 3.118.0: stil_apple.gd fills it again when the style changes
	fill_theme(t)
	return t


static func fill_theme(t: Theme) -> void:
	"""the content of theme() in the style in use (Sim 3.118.0: also to fill a theme again after «Stil» changed);
	everything that uses it hears of it ONCE, at the end (before: at each of the ~100 values)"""
	t.set_block_signals(true)
	_theme_werte(t)
	t.set_block_signals(false)
	t.emit_changed()


static func _theme_werte(t: Theme) -> void:
	t.clear()
	t.default_font_size = 14
	t.default_font = apple_font() if apple else null
	_buttons(t, "Button")
	_buttons(t, "OptionButton")
	for kind in ["CheckBox", "CheckButton"]:
		var e := StyleBoxEmpty.new()
		e.content_margin_top = 3
		e.content_margin_bottom = 3
		for st in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
			t.set_stylebox(st, kind, e)
		t.set_color("font_color", kind, farbe("txt"))
		t.set_color("font_hover_color", kind, Color.WHITE)
		t.set_color("font_pressed_color", kind, farbe("txt"))
		t.set_color("font_hover_pressed_color", kind, Color.WHITE)
		t.set_color("font_focus_color", kind, farbe("txt"))
	# 3D-4.21 (Menü 2): switches like MoveEye (.sw): on = blue pill, knob right; off = grey pill, knob left
	for st in [["checked", true, 1.0], ["unchecked", false, 1.0], ["checked_disabled", true, 0.45], ["unchecked_disabled", false, 0.45]]:
		t.set_icon(st[0], "CheckButton", switch_tex(st[1], st[2]))
	t.set_color("font_color", "Label", farbe("txt"))
	t.set_stylebox("normal", "LineEdit", box(FIELD, LINE, 8))
	t.set_stylebox("focus", "LineEdit", box(FIELD, ACC, 8, 8, 2 if apple else 1))
	t.set_color("font_color", "LineEdit", farbe("txt"))
	t.set_color("font_placeholder_color", "LineEdit", farbe("mut") if apple else MUT.darkened(0.2))
	var track := box(LINE, LINE, 3, 2, 0)
	track.content_margin_top = 2
	track.content_margin_bottom = 2
	t.set_stylebox("slider", "HSlider", track)
	var fill := box(ACC, ACC, 3, 2, 0)
	fill.content_margin_top = 2
	fill.content_margin_bottom = 2
	t.set_stylebox("grabber_area", "HSlider", fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", fill)
	t.set_stylebox("panel", "PopupMenu", box(PANEL2, LINE, 10, 6))
	t.set_stylebox("hover", "PopupMenu", box(ACC if apple else ACC.darkened(0.3), ACC.darkened(0.3), 6, 4, 0))
	t.set_color("font_color", "PopupMenu", farbe("txt"))
	if apple:                                          # Apple: the menu a little translucent, round, hairlines
		t.set_color("font_separator_color", "PopupMenu", farbe("mut"))
		t.set_constant("v_separation", "PopupMenu", 8)
	if tablet:
		t.set_constant("v_separation", "PopupMenu", 22)
	t.set_color("font_hover_color", "PopupMenu", Color.WHITE)
	t.set_stylebox("panel", "PanelContainer", box(PANEL2, LINE, 14, 12))
	if kacheln:
		for kind in ["CheckBox", "CheckButton"]:
			t.set_color("font_hover_color", kind, ka("txt"))
			t.set_color("font_hover_pressed_color", kind, ka("txt"))
		t.set_color("font_hover_color", "PopupMenu", ka("akz_t"))
		for st in [["slider", "sw"], ["grabber_area", "regler"], ["grabber_area_highlight", "regler"]]:
			var sl := ka_box(st[1], 4)
			sl.content_margin_top = 4
			sl.content_margin_bottom = 4
			t.set_stylebox(st[0], "HSlider", sl)
		for st in ["grabber", "grabber_highlight"]:
			t.set_icon(st, "HSlider", _punkt(22, ka("regler")))
		t.set_stylebox("background", "ProgressBar", ka_box("fill", 3))
		t.set_stylebox("fill", "ProgressBar", ka_box("regler", 3))
	# tasten.gd (Touchpad ohne Mausrad): the scroll bars are visible and wide enough to drag with the mouse (were 4 px, #1f2b3a
	# on #111822 - hardly to see): a faint track 10 px wide, a grey grabber, lighter on hover, blue while dragged
	for kind in ["VScrollBar", "HScrollBar"]:
		var bahn := Color(1, 1, 1, 0.0 if kacheln else 0.05)
		t.set_stylebox("scroll", kind, scroll_box(bahn, kind == "VScrollBar"))
		t.set_stylebox("scroll_focus", kind, scroll_box(bahn, kind == "VScrollBar"))
		t.set_stylebox("grabber", kind, scroll_box(ka("sw") if kacheln else (Color(AP["mut"], 0.55) if apple else MUT.darkened(0.3)), kind == "VScrollBar"))
		t.set_stylebox("grabber_highlight", kind, scroll_box(farbe("mut"), kind == "VScrollBar"))
		t.set_stylebox("grabber_pressed", kind, scroll_box(farbe("acc"), kind == "VScrollBar"))
	if kacheln:                                        # room between the list and its bar (the bar touched the right fields)
		for st in ["scroll", "scroll_focus", "grabber", "grabber_highlight", "grabber_pressed"]:
			var luft := t.get_stylebox(st, "VScrollBar") as StyleBoxFlat
			luft.content_margin_left += KA_LUFT                   # (the bar takes 8 px more ...)
			luft.expand_margin_left = -KA_LUFT                    # (... and is drawn as wide as before, at the right)


static func scroll_box(col: Color, vertical: bool) -> StyleBoxFlat:
	"""a scroll bar part: 10 px thick, round ends (ui_style theme, tasten.gd)"""
	var s := StyleBoxFlat.new()
	s.bg_color = col
	var d := 14.0 if tablet else 5.0                    # (Nr. sim-64: mal 1.5 = rund viermal so breit)
	s.set_corner_radius_all(int(d))
	s.anti_aliasing = true
	s.content_margin_left = d if vertical else 4.0
	s.content_margin_right = d if vertical else 4.0
	s.content_margin_top = 4.0 if vertical else d
	s.content_margin_bottom = 4.0 if vertical else d
	return s


static func _punkt(d: int, col: Color) -> ImageTexture:
	"""a filled circle (the handle of a slider in «Kacheln»)"""
	var img := Image.create(d, d, false, Image.FORMAT_RGBA8)
	for y in d:
		for x in d:
			img.set_pixel(x, y, Color(col, clampf(d / 2.0 - Vector2(x + 0.5 - d / 2.0, y + 0.5 - d / 2.0).length(), 0.0, 1.0)))
	return ImageTexture.create_from_image(img)


static func switch_tex(on: bool, alpha := 1.0) -> ImageTexture:
	"""a drawn switch 44 × 24 (no font, the same on every PC) - the colours of MoveEye; Apple (Sim 3.118.0): like on the iPhone,
	46 × 28, green when on, knob white"""
	var w := 46 if apple else 44
	var h := 28 if apple else 24
	if kacheln:                                        # «Kacheln»: 51 × 31, blue when on (like html.mw-kacheln input.sw)
		w = 51
		h = 31
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var bg: Color = ACC if on else Color("#2a3542")
	if apple:
		bg = AP["grn"] if on else AP["sw"]
	if kacheln:
		bg = ka("akz") if on else ka("sw")
	var knopf := ka("akz_t") if kacheln else Color.WHITE
	var r := h / 2.0 - 1.0
	var cy := h / 2.0
	var kr := r - 2.0 if apple else 8.5
	var kx := (w - 1.0 - r) if on else (1.0 + r)
	if not apple:
		kx = 32.0 if on else 12.0
	for y in range(h):
		for x in range(w):
			var px := x + 0.5
			var py := y + 0.5
			var cx := clampf(px, 1.0 + r, w - 1.0 - r)
			var d := Vector2(px - cx, py - cy).length()
			var a_bg := clampf(r + 0.5 - d, 0.0, 1.0)
			var dk := Vector2(px - kx, py - cy).length()
			var a_k := clampf(kr - dk, 0.0, 1.0)
			if a_bg <= 0.0:
				continue
			var c := bg.lerp(knopf, a_k)
			c.a = a_bg * alpha
			img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)


static func short(label: String) -> Array:
	"""3D-4.21 (labels at most ~40 characters, like MoveEye): [short text, tooltip] - the part in brackets or after « – »
	goes into the tooltip"""
	if label.length() <= 42:
		return [label, ""]
	for m in [" (", " – ", " - ", ": "]:
		var i := label.find(m)
		if i >= 8 and i <= 42:
			return [label.substr(0, i).strip_edges(), label]
	return [label, label]


static func primary(b: Button) -> void:
	"""the blue main button of a card (like «Simulation ausschalten» on the page)"""
	if kacheln:                                        # (to_classic gets the classic values back from the meta «ui_cl»)
		for st in [["normal", ACC, 0.0], ["hover", ACC.lightened(0.12), 0.0], ["pressed", ACC.darkened(0.2), 0.15], ["disabled", ACC.darkened(0.5), -1.0]]:
			var kb := box(st[1], ACC if st[0] == "pressed" else st[1])
			kb.bg_color = ka("fill") if st[2] < 0.0 else ka("akz").darkened(st[2])
			kb.border_color = kb.bg_color
			kb.set_corner_radius_all(KA_RUND)
			b.add_theme_stylebox_override(st[0], kb)
		b.add_theme_color_override("font_color", Color.WHITE)
		b.add_theme_color_override("font_disabled_color", ka("chev"))
		return
	var a := farbe("acc")
	b.add_theme_stylebox_override("normal", box(ACC, ACC))
	b.add_theme_stylebox_override("hover", box(a.lightened(0.12), a.lightened(0.12)))
	b.add_theme_stylebox_override("pressed", box(a.darkened(0.2), ACC))
	b.add_theme_stylebox_override("disabled", box(a.darkened(0.5), a.darkened(0.5)))
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.6))


static func heading_font() -> FontVariation:
	var fv := FontVariation.new()
	fv.base_font = base_font()                         # Sim 3.118.0: Apple = the system font
	fv.variation_embolden = 0.4 if apple else 0.7
	fv.spacing_glyph = 0 if kacheln else 1
	fv.set_meta("ui_fett", [0.4, 0.7])                # (font_neu: beim Wechsel des Stils)
	return fv


static func ist_haupt(n) -> bool:
	"""der blaue Hauptknopf einer Karte, in jedem Stil (die Kiste merkt sich ihre Farbe aus «Klassisch» in «ui_cl»)"""
	if not n is Button or not (n as Button).has_theme_stylebox_override("normal"):
		return false
	var sb := (n as Button).get_theme_stylebox("normal") as StyleBoxFlat
	return sb != null and (sb.get_meta("ui_cl")[0] if sb.has_meta("ui_cl") else sb.bg_color) == ACC


static func font_neu(f: Font) -> void:
	"""Nr. sim-61: die fette Schrift der Titel folgt dem Stil auch ohne Neustart (seit «Liste» ab Werk gilt, beginnt «Klassisch» meist so);
	«Kacheln» lässt sie, wie sie ist (dort setzen die Karten ihre eigene)"""
	if kacheln or f == null or not f.has_meta("ui_fett"):
		return
	var fv := f as FontVariation
	fv.base_font = base_font()
	fv.variation_embolden = float(f.get_meta("ui_fett")[0 if apple else 1])


static func heading(text: String) -> Label:
	"""small spaced capitals, like the card titles on the page"""
	var l := Label.new()
	l.text = text.to_upper()
	l.set_meta("k_roh", text)                          # («Kacheln»: a heading as it is written, kacheln_fenster.gd)
	l.add_theme_font_override("font", heading_font())
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", MUT)
	return l


static func card(parent: Control) -> VBoxContainer:
	"""a card (round corners, line); returns the box to put things into"""
	var c := PanelContainer.new()
	parent.add_child(c)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	c.add_child(v)
	return v


static func fold_card(parent: Control, title: String, open: bool, icon := "") -> VBoxContainer:
	"""a card whose heading opens / closes it (▸ / ▾ on the right, green when open - as on the page); from 3D-3.5 with a
	drawn symbol in front of the name. Sim 3.106.0 (like the settings cards of MoveEye 4.97.1, owner 15.12.2026): a card with
	a symbol = frame, symbol left, title bold, below a short grey line of what is inside (set_card_sub), ▸ / ▾ right; open = a
	line under the head, the rows as before; less space between the cards (main_menues.gd)"""
	var v := card(parent)
	var karte := icon != ""
	var sbk: StyleBoxFlat = null
	if karte:
		sbk = box(PANEL2, LINE, 14, 0)
		sbk.content_margin_left = 12
		sbk.content_margin_right = 10
		sbk.content_margin_top = 5
		sbk.content_margin_bottom = 5
		(v.get_parent() as PanelContainer).add_theme_stylebox_override("panel", sbk)
	var hdr := Button.new()
	hdr.flat = true
	hdr.focus_mode = Control.FOCUS_ALL                  # 3D-4.13: the controller opens it too (padmap.gd menu)
	hdr.custom_minimum_size = Vector2(0, 36 if karte else 22)
	var e := StyleBoxEmpty.new()
	for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		hdr.add_theme_stylebox_override(st, e)
	v.add_child(hdr)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr.add_child(row)
	var ic: Control = null
	if icon != "":
		row.add_theme_constant_override("separation", 12)
		ic = group_icon(icon)
		ic.set_meta("col", MUT)                       # 3D-3.50: grey until its function is on (then green)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(ic)
	var h: Label = null
	var sub: Label = null
	if karte:
		var tt := VBoxContainer.new()
		tt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tt.alignment = BoxContainer.ALIGNMENT_CENTER
		tt.add_theme_constant_override("separation", 0)
		tt.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(tt)
		h = Label.new()
		h.text = title
		h.add_theme_font_override("font", card_font())
		h.add_theme_font_size_override("font_size", 15)
		h.add_theme_color_override("font_color", TXT)
		h.clip_text = true
		h.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tt.add_child(h)
		sub = Label.new()
		sub.add_theme_font_size_override("font_size", 12)
		sub.add_theme_color_override("font_color", MUT)
		sub.clip_text = true
		sub.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		sub.mouse_filter = Control.MOUSE_FILTER_IGNORE
		sub.visible = false                           # until set_card_sub has something to show
		tt.add_child(sub)
	else:
		h = heading(title)
		h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(h)
	var arrow := Label.new()
	arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arrow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(arrow)
	var line: ColorRect = null
	if karte:                                         # open: a line under the head over the whole width of the card
		line = ColorRect.new()
		line.color = LINE
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.anchor_left = 0.0
		line.anchor_right = 1.0
		line.anchor_top = 1.0
		line.anchor_bottom = 1.0
		line.offset_left = -12
		line.offset_right = 10
		line.offset_top = 4
		line.offset_bottom = 5
		hdr.add_child(line)
	var body := VBoxContainer.new()
	body.add_theme_constant_override("separation", 6)
	v.add_child(body)
	var sbb: StyleBoxFlat = null
	if karte:                                         # Sim 3.107.0 (MoveEye «Karten», owner 15.12.2026 «A + C»): the area of the rows when open
		sbb = box(FIELD, ACC, 10, 0, 0)
		sbb.border_width_left = 3
		body.draw.connect(func():
			if body.visible and sbb != null and not apple and not body.has_meta("auf_seite"):   # Sim 3.118.0: Apple = the rows right on the card (no own area)
				body.draw_style_box(sbb, Rect2(Vector2(-KO_PAD, -KO_TOP), body.size + Vector2(KO_PAD * 2 - 2, KO_TOP + KO_BOT))))
		body.resized.connect(func(): body.queue_redraw())
	var hf: Font = h.get_theme_font("font")
	var hs: int = h.get_theme_font_size("font_size")
	var kopf := [null]                                 # «Kacheln»: the head of an open card is its own field
	if karte:
		hdr.draw.connect(func(): if kacheln and body.visible and kopf[0] != null: hdr.draw_style_box(kopf[0], Rect2(Vector2.ZERO, hdr.size)))
		body.set_meta("k_block", func(oben, unten):       # kacheln.gd bloecke(): [first, last] card of its block (null = as it is)
			var ab := 0
			if oben != null:
				ab = 12 if oben else 0
				if sbk.expand_margin_top != -ab:            # the gap above a block: inside the card, not drawn
					sbk.content_margin_top = ab
					sbk.expand_margin_top = -ab
				for i in [0, 1]:
					if sbk.get_corner_radius(i) != (KA_RUND if oben else 0):
						sbk.set_corner_radius(i, KA_RUND if oben else 0)
			for i in [2, 3]:
				if sbk.get_corner_radius(i) != (KA_RUND if unten else 0):
					sbk.set_corner_radius(i, KA_RUND if unten else 0))
	var paint := func():
		h.text = str(body.get_meta("anzeige", h.text))   # (Nr. sim-63: kurzer Name, seiten_inhalt.gd)
		arrow.text = "▾" if body.visible else "▸"
		if karte:
			h.add_theme_font_override("font", ka_font() if kacheln else hf)
			h.add_theme_font_size_override("font_size", 17 if kacheln else hs)
			sub.add_theme_font_size_override("font_size", 13 if kacheln else 12)
			hdr.custom_minimum_size.y = 68 if tablet else (56 if kacheln else 36)
			ic.custom_minimum_size = Vector2(26, 26) if kacheln else Vector2(20, 20)
			hdr.queue_redraw()
			if not kacheln:
				sbk.expand_margin_top = 0
				sbk.content_margin_top = 5
		# 3D-3.50: the arrow is green while the function of the card is on (not when it is open), orange = to watch
		arrow.add_theme_color_override("font_color", [MUT, GRN, ORG][clampi(int(body.get_meta("act", 0)), 0, 2)])
		chevron(arrow, false, Color.TRANSPARENT, false)
		if line != null:
			line.visible = body.visible
		if sbk != null:
			sbk.content_margin_bottom = 10 if body.visible else 5
		if apple:
			# Sim 3.118.0 Stil «Apple» (wie MoveEye html.mw-apple): grauer Pfeil › rechts, offen gedreht und blau; Karte ohne Rahmen,
			# Titel bleibt weiss, eine feine Linie unter dem Kopf; die Zeilen direkt auf der Karte (kein eigener Bereich)
			var op2 := body.visible
			var st2 := clampi(int(body.get_meta("act", 0)), 0, 2)
			chevron(arrow, op2, av("acc") if op2 else [av("chev"), av("grn"), av("org")][st2])
			if karte and kacheln:                       # «Kacheln»: a row of its block; open = the head alone, the fields on the ground
				sbk.bg_color = Color(0, 0, 0, 0) if op2 else ka("panel")
				sbk.set_border_width_all(0)
				sbk.content_margin_left = 0
				sbk.content_margin_right = 0
				sbk.content_margin_bottom = 0
				kopf[0] = ka_box("panel")
				row.offset_left = 14
				row.offset_right = -14
				line.color = ka("line")
				line.visible = false
				v.add_theme_constant_override("separation", 10 if op2 else 0)
				h.add_theme_color_override("font_color", ka("txt"))
			elif karte:
				sbk.bg_color = farbe("panel2")
				sbk.set_border_width_all(0)
				sbk.set_corner_radius_all(12)
				sbk.content_margin_left = 12
				sbk.content_margin_right = 10
				sbk.content_margin_bottom = 10 if op2 else 5
				row.offset_left = 0
				row.offset_right = 0
				line.color = farbe("line")
				line.offset_left = -12
				line.offset_right = 10
				line.offset_bottom = 4.5 if op2 else 5
				v.add_theme_constant_override("separation", 12 if op2 else 8)
				h.add_theme_color_override("font_color", av("txt"))
				body.queue_redraw()
			return
		if line != null:
			line.color = LINE
		if karte:
			sbk.bg_color = PANEL2
			sbk.set_corner_radius_all(14)
			# Sim 3.107.0 (owner 15.12.2026, «Variante A + C», like MoveEye): open = 2 px frame in the accent blue, title and ▾ blue,
			# the rows on a darker area (FIELD) 8 px from the edge of the card, rounded, 3 px blue line on the left; closed as in 3.106.0
			var op := body.visible
			sbk.border_color = ACC if op else LINE
			sbk.set_border_width_all(2 if op else 1)
			sbk.content_margin_left = 12 + (KO_IN if op else 0)
			sbk.content_margin_right = 10 + (KO_IN if op else 0)
			sbk.content_margin_bottom = (KO_BOT + 10) if op else 5
			row.offset_left = -KO_IN if op else 0     # the head stays where it was
			row.offset_right = KO_IN if op else 0
			line.offset_left = -12 - (KO_IN if op else 0)
			line.offset_right = 10 + (KO_IN if op else 0)
			v.add_theme_constant_override("separation", 18 if op else 8)
			h.add_theme_color_override("font_color", ACC if op else TXT)
			if op:
				arrow.add_theme_color_override("font_color", ACC)
			body.queue_redraw()
	body.visible = open
	paint.call()
	hdr.pressed.connect(func():
		if _seite(body, not body.visible):
			return
		body.visible = not body.visible
		paint.call())
	body.set_meta("card", v.get_parent())            # for «alle auf / zu», the search and Simple / Expert
	body.set_meta("paint", paint)
	body.set_meta("title", title)
	body.set_meta("head", h)
	if sub != null:
		body.set_meta("sub", sub)
	if ic != null:
		body.set_meta("icon", ic)
	return body


# Sim 3.107.0: the open card (MoveEye «Karten»): rows KO_IN further in, their area KO_PAD around them (2 px frame + 8 px to the area)
const KO_IN := 10
const KO_PAD := 12
const KO_TOP := 5
const KO_BOT := 5


static func card_font() -> FontVariation:
	"""Sim 3.106.0: the bold title of a card (like MoveEye: bold, no extra spacing, not in capitals)"""
	var fv := FontVariation.new()
	fv.base_font = base_font()
	fv.variation_embolden = 0.5 if apple else 0.8
	fv.set_meta("ui_fett", [0.5, 0.8])
	return fv


static func chevron(l: Label, down: bool, c: Color, on := true) -> void:
	"""Sim 3.118.0 Stil «Apple»: the arrow of a card / part drawn as a chevron (› closed, ⌄ open; no font needed - a container
	would undo a rotation); on = false: the label shows its text again (Klassisch)"""
	if not l.has_meta("chev_hook"):
		l.set_meta("chev_hook", true)
		l.draw.connect(func():
			var k := str(l.get_meta("chev", ""))
			if k == "":
				return
			var m := l.size / 2.0
			var cc: Color = l.get_meta("chev_col", av("chev"))
			var pts := PackedVector2Array([m + Vector2(-3, -6), m + Vector2(3, 0), m + Vector2(-3, 6)]) if k == "r" else \
					PackedVector2Array([m + Vector2(-6, -3), m + Vector2(0, 3), m + Vector2(6, -3)])
			l.draw_polyline(pts, cc, 2.2, true))
	if on:
		if l.has_meta("chev_txt") == false:
			l.set_meta("chev_txt", true)
		l.text = ""
		l.custom_minimum_size = Vector2(16, 18)
		l.set_meta("chev", "d" if down else "r")
		l.set_meta("chev_col", c)
	elif l.has_meta("chev_txt"):
		l.remove_meta("chev_txt")
		l.set_meta("chev", "")
		l.custom_minimum_size = Vector2.ZERO
	l.queue_redraw()


static func set_card_sub(body: Control, text: String) -> void:
	"""Sim 3.106.0: the grey line under the title of a card (what is inside); empty = no line"""
	var sub: Label = body.get_meta("sub", null)
	if sub == null:
		return
	if sub.text != text:
		sub.text = text
	sub.visible = text != ""


static func fold_active(body: Control, st: int) -> void:
	"""3D-3.50: symbol and arrow of a card: 0 = grey (off), 1 = green (on), 2 = orange (something to watch)"""
	if int(body.get_meta("act", -1)) == st:
		return
	body.set_meta("act", st)
	var ic: Control = body.get_meta("icon", null)
	if ic != null:
		ic.set_meta("col", [MUT, GRN, ORG][clampi(st, 0, 2)])
		ic.queue_redraw()
	var p = body.get_meta("paint", null)
	if p != null:
		p.call()


static func sub_fold(parent: Control, title: String, open: bool) -> VBoxContainer:
	"""a part inside a card (3D-3.5): a thin line, the name with ▸ / ▾, the settings a bit indented"""
	var wrap := VBoxContainer.new()
	wrap.add_theme_constant_override("separation", 4)
	parent.add_child(wrap)
	var sep := ColorRect.new()
	sep.color = LINE
	sep.custom_minimum_size = Vector2(0, 1)
	wrap.add_child(sep)
	var hdr := Button.new()
	hdr.flat = true
	hdr.focus_mode = Control.FOCUS_ALL                  # 3D-4.13: the controller opens it too (padmap.gd menu)
	hdr.alignment = HORIZONTAL_ALIGNMENT_LEFT
	hdr.add_theme_font_size_override("font_size", 13)
	hdr.add_theme_color_override("font_color", MUT)
	hdr.add_theme_color_override("font_hover_color", TXT)
	var e := StyleBoxEmpty.new()
	for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		hdr.add_theme_stylebox_override(st, e)
	wrap.add_child(hdr)
	var mc := MarginContainer.new()
	mc.add_theme_constant_override("margin_left", 10)
	wrap.add_child(mc)
	var body := VBoxContainer.new()
	body.add_theme_constant_override("separation", 6)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mc.add_child(body)
	# 3D-4.21 (like the parts of MoveEye): the name left, the arrow ▸ / ▾ on the right
	var arr := Label.new()
	arr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arr.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	arr.offset_left = -18
	arr.offset_right = -4
	arr.offset_top = -10
	arr.offset_bottom = 10
	hdr.add_child(arr)
	var paint := func():
		hdr.text = str(body.get_meta("anzeige", title))
		wrap.set_meta("sub_title", hdr.text)             # Sim 3.106.0: for the grey line of its card
		arr.text = "▾" if mc.visible else "▸"
		hdr.add_theme_color_override("font_color", TXT if mc.visible else MUT)
		arr.add_theme_color_override("font_color", TXT if mc.visible else MUT)
		chevron(arr, false, Color.TRANSPARENT, false)
		sep.color = farbe("line")
		if apple:                                     # Sim 3.118.0 Stil «Apple»: Name weiss, › grau, offen ⌄ blau
			hdr.add_theme_color_override("font_color", av("txt"))
			chevron(arr, mc.visible, av("acc") if mc.visible else av("chev"))
		if kacheln != hdr.has_meta("k_sub") or kacheln:  # «Kacheln»: the name is a field over the whole width, the settings below it
			var hb: StyleBox = e
			if kacheln:
				hb = ka_box("panel")
				hb.content_margin_left = 14
				hb.content_margin_right = 38
				hdr.set_meta("k_sub", true)
			else:
				hdr.remove_meta("k_sub")
			for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
				hdr.add_theme_stylebox_override(st, hb)
			hdr.flat = not kacheln
			hdr.custom_minimum_size.y = 60 if tablet else (50 if kacheln else 0)
			hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if kacheln else TextServer.AUTOWRAP_OFF
			hdr.add_theme_font_size_override("font_size", 15 if kacheln else 13)
			arr.offset_left = -32 if kacheln else -18
			arr.offset_right = -14 if kacheln else -4
			sep.custom_minimum_size.y = 0 if kacheln else 1
			mc.add_theme_constant_override("margin_left", 0 if kacheln else 10)
			wrap.add_theme_constant_override("separation", 10 if kacheln and mc.visible else (0 if kacheln else 4))
		if body.has_meta("seite") and not kacheln:       # Nr. sim-63: eine Zeile, die eine Seite öffnet: lange Namen brechen um
			hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # (sonst wird das ganze Bedienfeld breiter)
			hdr.custom_minimum_size.y = 60 if tablet else 32
			e.content_margin_right = 24
	mc.visible = open
	paint.call()
	hdr.pressed.connect(func():
		if _seite(body, not mc.visible):
			return
		mc.visible = not mc.visible
		paint.call())
	body.set_meta("wrap", wrap)
	body.set_meta("fold", mc)
	body.set_meta("paint", paint)
	body.set_meta("title", title)
	return body


static func _seite(body: Control, open: bool) -> bool:
	"""Nr. sim-63: Karten und Teile des Bedienfelds gehen als Seite auf (seiten.gd); false = klappen wie immer (Labor, Werkstatt …)"""
	var s = body.get_meta("seite", null)
	return s != null and is_instance_valid(s) and s.klappe(body, open)


static func set_sub_open(body: Control, open: bool) -> void:
	if _seite(body, open):
		return
	(body.get_meta("fold") as Control).visible = open
	body.get_meta("paint").call()


static func group_icon(kind: String) -> Control:
	"""a small drawn symbol for a card (no emoji font needed - the same on every PC)"""
	var d := Control.new()
	d.custom_minimum_size = Vector2(20, 20)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.draw.connect(func(): _draw_group_icon(d, kind))
	return d


static func _draw_group_icon(d: Control, kind: String) -> void:
	var c := Vector2(10, 10)
	var gross := kacheln and d.size.x > 20.0 and d.size.x < 27.0
	if gross:                                          # «Kacheln»: line symbols 26 px, no square
		d.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * d.size.x / 20.0)
	if apple and not kacheln:                                           # Sim 3.118.0 Stil «Apple»: the symbol on a calm grey square (MoveEye «B», 7 px round)
		var sq := StyleBoxFlat.new()
		sq.bg_color = AP["ic"]
		sq.set_corner_radius_all(7)
		sq.anti_aliasing = true
		d.draw_style_box(sq, Rect2(Vector2(-4, -4), Vector2(28, 28)))
	var col: Color = d.get_meta("col", ACC)             # a symbol can change its colour (connection: green)
	if not icons_plain:                                 # «farbig»: own colour, the state as a dot in the corner
		if col == GRN or col == ORG:
			d.draw_circle(Vector2(18, 3), 3.0, ap(col))
		col = ICON_COL.get(kind, Color.from_hsv(float(absi(hash(kind)) % 360) / 360.0, 0.55, 0.95))
	if kacheln:                                         # one colour for all (--k-sym-farbe); «schlicht»: grey, green / orange = its state
		col = ka("sym") if not icons_plain else ap(d.get_meta("col", ACC))
		col = d.get_meta("k_col", col)                 # (a symbol on the blue of the chosen field: white)
	var w := 1.4 if gross else 1.8                    # (--k: stroke 1.7 of 24)
	var P := func(pts: Array) -> PackedVector2Array:
		var out := PackedVector2Array()
		for q in pts:
			out.append(c + q)
		return out
	match kind:
		"link":                                       # two links of a chain
			d.draw_arc(c + Vector2(-3.5, 0), 4.5, PI * 0.5, PI * 1.5, 10, col, w, true)
			d.draw_arc(c + Vector2(3.5, 0), 4.5, -PI * 0.5, PI * 0.5, 10, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3.5, -4.5), c + Vector2(-1, -4.5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3.5, 4.5), c + Vector2(-1, 4.5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(1, -4.5), c + Vector2(3.5, -4.5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(1, 4.5), c + Vector2(3.5, 4.5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3, 0), c + Vector2(3, 0)]), col, w, true)
		"camera":
			d.draw_rect(Rect2(c + Vector2(-8, -5), Vector2(16, 11)), col, false, w)
			d.draw_rect(Rect2(c + Vector2(-4, -8), Vector2(6, 3)), col, true)
			d.draw_arc(c + Vector2(0, 0.5), 3.2, 0, TAU, 16, col, w, true)
		"shield":                                     # Schutz (Handy-Modus)
			d.draw_polyline(P.call([Vector2(0, -8), Vector2(7, -5), Vector2(6, 2), Vector2(0, 8), Vector2(-6, 2), Vector2(-7, -5), Vector2(0, -8)]), col, w, true)
			d.draw_polyline(P.call([Vector2(-3, 0), Vector2(-0.5, 2.5), Vector2(3.5, -2.5)]), col, w, true)
		"tools":                                      # spanner
			d.draw_polyline(PackedVector2Array([c + Vector2(-6, 6), c + Vector2(2, -2)]), col, 2.6, true)
			d.draw_arc(c + Vector2(4, -4), 4.0, PI * 0.95, PI * 2.55, 14, col, w, true)
		"globe":
			d.draw_arc(c, 8, 0, TAU, 24, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-8, 0), c + Vector2(8, 0)]), col, 1.4, true)
			d.draw_arc(c, 8, 0, TAU, 24, col, w, true)
			var e := PackedVector2Array()
			for i in range(25):
				var a := TAU * i / 24.0
				e.append(c + Vector2(cos(a) * 3.6, sin(a) * 8))
			d.draw_polyline(e, col, 1.4, true)
		"cloud":
			d.draw_arc(c + Vector2(-3, 1), 4, PI * 0.5, PI * 1.6, 10, col, w, true)
			d.draw_arc(c + Vector2(1, -2), 5, PI * 1.05, PI * 2.0, 12, col, w, true)
			d.draw_arc(c + Vector2(5, 2), 3, PI * 1.5, PI * 2.5, 8, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3, 5), c + Vector2(5, 5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-2, 8), c + Vector2(-3, 10)]), col, 1.4, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(2, 8), c + Vector2(1, 10)]), col, 1.4, true)
		"person":
			d.draw_arc(c + Vector2(0, -5), 3, 0, TAU, 14, col, w, true)
			d.draw_arc(c + Vector2(0, 8), 7, PI * 1.1, PI * 1.9, 14, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-6.2, 4.6), c + Vector2(6.2, 4.6)]), col, w, true)
		"lens":                                       # an eye
			d.draw_arc(c + Vector2(0, 6), 10, PI * 1.22, PI * 1.78, 14, col, w, true)
			d.draw_arc(c + Vector2(0, -6), 10, PI * 0.22, PI * 0.78, 14, col, w, true)
			d.draw_circle(c, 2.6, col)
		"bell":
			d.draw_polyline(P.call([Vector2(-6, 4), Vector2(-5, -2), Vector2(-3, -6), Vector2(0, -7), Vector2(3, -6), Vector2(5, -2), Vector2(6, 4), Vector2(-6, 4)]), col, w, true)
			d.draw_circle(c + Vector2(0, 7), 1.8, col)
		"pad":                                        # game pad
			d.draw_rect(Rect2(c + Vector2(-9, -5), Vector2(18, 10)), col, false, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(-6, 0), c + Vector2(-2, 0)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-4, -2), c + Vector2(-4, 2)]), col, w, true)
			d.draw_circle(c + Vector2(3, -1), 1.3, col)
			d.draw_circle(c + Vector2(6, 1.5), 1.3, col)
		"book":                                       # open book (Entdeckungsbuch, like 📖 of MoveEye; shape of symbole.gd «book»)
			d.draw_polyline(P.call([Vector2(0, -5), Vector2(-4, -6.5), Vector2(-8, -6), Vector2(-8, 6), Vector2(-4, 5.5), Vector2(0, 7),
					Vector2(4, 5.5), Vector2(8, 6), Vector2(8, -6), Vector2(4, -6.5), Vector2(0, -5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, -5), c + Vector2(0, 7)]), col, w, true)
		"star":                                       # Paket «Spielbereich»: the start screen «Spielen» (like ⭐ of MoveEye)
			var sp := []
			for i in range(11):
				var a := -PI / 2.0 + i * PI / 5.0
				sp.append(Vector2(cos(a), sin(a)) * (8.5 if i % 2 == 0 else 3.6))
			d.draw_polyline(P.call(sp), col, w, true)
		"target":
			d.draw_arc(c, 7.5, 0, TAU, 24, col, w, true)
			d.draw_arc(c, 3.5, 0, TAU, 16, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, -10), c + Vector2(0, -5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 5), c + Vector2(0, 10)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-10, 0), c + Vector2(-5, 0)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(5, 0), c + Vector2(10, 0)]), col, w, true)
		"check":
			d.draw_rect(Rect2(c + Vector2(-7, -7), Vector2(14, 14)), col, false, w)
			d.draw_polyline(P.call([Vector2(-4, 0), Vector2(-1, 3), Vector2(4, -3)]), col, 2.2, true)
		"gear":
			for i in range(8):
				var a := TAU * i / 8.0
				d.draw_polyline(PackedVector2Array([c + Vector2(cos(a), sin(a)) * 5.5, c + Vector2(cos(a), sin(a)) * 8.5]), col, 2.6, true)
			d.draw_arc(c, 5.5, 0, TAU, 20, col, w, true)
			d.draw_arc(c, 2.2, 0, TAU, 12, col, 1.4, true)
		"track":                                      # tracked vehicle
			d.draw_rect(Rect2(c + Vector2(-9, -1), Vector2(18, 8)), col, false, w)
			for x in [-5, 0, 5]:
				d.draw_arc(c + Vector2(x, 3), 1.8, 0, TAU, 8, col, 1.4, true)
			d.draw_polyline(P.call([Vector2(-4, -1), Vector2(-4, -6), Vector2(4, -6), Vector2(4, -1)]), col, w, true)
		"keys":
			d.draw_rect(Rect2(c + Vector2(-9, -5), Vector2(18, 11)), col, false, w)
			for x in [-5, -1, 3]:
				d.draw_rect(Rect2(c + Vector2(x, -2), Vector2(2, 2)), col, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-4, 3), c + Vector2(4, 3)]), col, w, true)
		"clock":                                      # 3D-3.86: more symbols for the quick tiles
			d.draw_arc(c, 8, 0, TAU, 24, col, w, true)
			d.draw_polyline(PackedVector2Array([c, c + Vector2(0, -5)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c, c + Vector2(4, 2)]), col, w, true)
		"sun":                                        # 3D-4.21: group «Licht & Ton» (MoveEye ☀ / 💡)
			d.draw_arc(c, 4.5, 0, TAU, 18, col, w, true)
			for i in range(8):
				var ang_sun := TAU * i / 8.0
				d.draw_polyline(PackedVector2Array([c + Vector2(cos(ang_sun), sin(ang_sun)) * 7.0, c + Vector2(cos(ang_sun), sin(ang_sun)) * 9.5]), col, w, true)
		"box":
			d.draw_rect(Rect2(c + Vector2(-8, -3), Vector2(16, 11)), col, false, w)
			d.draw_polyline(P.call([Vector2(-8, -3), Vector2(-5, -8), Vector2(5, -8), Vector2(8, -3)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3, 1), c + Vector2(3, 1)]), col, w, true)
		"map":
			d.draw_polyline(P.call([Vector2(-9, -6), Vector2(-3, -8), Vector2(3, -6), Vector2(9, -8), Vector2(9, 7), Vector2(3, 9), Vector2(-3, 7), Vector2(-9, 9), Vector2(-9, -6)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-3, -8), c + Vector2(-3, 7)]), col, 1.2, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(3, -6), c + Vector2(3, 9)]), col, 1.2, true)
		"head":                                       # the camera head on its pole
			d.draw_rect(Rect2(c + Vector2(-6, -8), Vector2(12, 8)), col, false, w)
			d.draw_arc(c + Vector2(0, -4), 2.2, 0, TAU, 10, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 0), c + Vector2(0, 9)]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-5, 9), c + Vector2(5, 9)]), col, w, true)
		"puzzle":
			d.draw_rect(Rect2(c + Vector2(-8, -8), Vector2(16, 16)), col, false, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, -8), c + Vector2(0, 8)]), col, 1.2, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-8, 0), c + Vector2(8, 0)]), col, 1.2, true)
			d.draw_circle(c + Vector2(0, -4), 1.8, col)
			d.draw_circle(c + Vector2(4, 0), 1.8, col)
		"phone":
			d.draw_rect(Rect2(c + Vector2(-5, -9), Vector2(10, 18)), col, false, w)
			d.draw_circle(c + Vector2(0, 6), 1.2, col)
		"meter":
			d.draw_arc(c + Vector2(0, 4), 9, PI, TAU, 20, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 4), c + Vector2(5, -3)]), col, w, true)
			d.draw_circle(c + Vector2(0, 4), 1.6, col)
		"route":
			d.draw_polyline(P.call([Vector2(-8, 7), Vector2(-4, -2), Vector2(2, 3), Vector2(8, -7)]), col, w, true)
			for q in [Vector2(-8, 7), Vector2(-4, -2), Vector2(2, 3), Vector2(8, -7)]:
				d.draw_circle(c + q, 2.0, col)
		"plan":
			d.draw_arc(c + Vector2(0, -3), 5.5, PI * 0.85, PI * 2.15, 16, col, w, true)
			d.draw_polyline(P.call([Vector2(-5, -1), Vector2(0, 9), Vector2(5, -1)]), col, w, true)
			d.draw_circle(c + Vector2(0, -3), 1.8, col)
		_:
			if not preload("res://scripts/mehr_icons.gd").draw(d, kind, c, col, w):   # «Mehr»: more drawn symbols (mehr_icons.gd)
				d.draw_circle(c, 4, col)


static func set_open(body: Control, open: bool) -> void:
	if _seite(body, open):
		return
	body.visible = open
	var p = body.get_meta("paint", null)
	if p != null:
		p.call()


static func icon_button(kind: String, tip: String) -> Button:
	"""a square button with a drawn symbol like on the page of MoveEye (no font needed):
	hide «⟩», groups only (two bars), expand all (arrows out), collapse all (arrows in)"""
	var b := Button.new()
	b.custom_minimum_size = Vector2(38, 38)
	b.tooltip_text = tip
	b.focus_mode = Control.FOCUS_NONE
	var d := Control.new()
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(d)
	d.draw.connect(func(): _draw_icon(d, kind))
	return b


static func _draw_icon(d: Control, kind: String) -> void:
	var c := d.size / 2.0
	var col := ap(TXT) if kacheln else TXT
	var w := 2.0
	if kind == "hide":
		d.draw_polyline(PackedVector2Array([c + Vector2(-3, -8), c + Vector2(4, 0), c + Vector2(-3, 8)]), col, w, true)
	elif kind == "show":
		d.draw_polyline(PackedVector2Array([c + Vector2(3, -8), c + Vector2(-4, 0), c + Vector2(3, 8)]), col, w, true)
	elif kind == "groups":
		d.draw_rect(Rect2(c + Vector2(-8, -7), Vector2(16, 5)), col, false, w)
		d.draw_rect(Rect2(c + Vector2(-8, 2), Vector2(16, 5)), col, false, w)
	elif kind == "mine":                                  # 639r «Meine Ansicht»: two bars and a small star
		d.draw_rect(Rect2(c + Vector2(-8, -7), Vector2(16, 5)), col, false, w)
		d.draw_rect(Rect2(c + Vector2(-8, 2), Vector2(8, 5)), col, false, w)
		var st := PackedVector2Array()
		for i in 10:
			var r := 4.0 if i % 2 == 0 else 1.8
			var a := -PI / 2.0 + i * PI / 5.0
			st.append(c + Vector2(5, 4.5) + Vector2(cos(a), sin(a)) * r)
		d.draw_colored_polygon(st, col)
	elif kind == "open":
		d.draw_polyline(PackedVector2Array([c + Vector2(-5, -3), c + Vector2(0, -8), c + Vector2(5, -3)]), col, w, true)
		d.draw_polyline(PackedVector2Array([c + Vector2(-5, 3), c + Vector2(0, 8), c + Vector2(5, 3)]), col, w, true)
	elif kind == "close":
		d.draw_polyline(PackedVector2Array([c + Vector2(-5, -8), c + Vector2(0, -3), c + Vector2(5, -8)]), col, w, true)
		d.draw_polyline(PackedVector2Array([c + Vector2(-5, 8), c + Vector2(0, 3), c + Vector2(5, 8)]), col, w, true)
	elif kind == "tools":                                 # developer window (MoveEye 🛠): wrench and screwdriver crossed
		d.draw_polyline(PackedVector2Array([c + Vector2(-7, 7), c + Vector2(1.5, -1.5)]), col, 3.0, true)
		d.draw_arc(c + Vector2(4.5, -4.5), 4.2, -PI / 4.0 + 0.95, -PI / 4.0 + TAU - 0.95, 16, col, 2.4, true)
		d.draw_polyline(PackedVector2Array([c + Vector2(-7, -7), c + Vector2(2.5, 2.5)]), col, 1.8, true)
		d.draw_polyline(PackedVector2Array([c + Vector2(3.5, 3.5), c + Vector2(7.5, 7.5)]), col, 4.2, true)


static func search_field(placeholder: String) -> LineEdit:
	"""the search field with a drawn magnifier on the left"""
	var e := LineEdit.new()
	e.placeholder_text = placeholder
	e.clear_button_enabled = true
	e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	e.custom_minimum_size = Vector2(0, 38)
	var n := box(FIELD, LINE, 10)
	n.content_margin_left = 34
	var f := box(FIELD, ACC, 10)
	f.content_margin_left = 34
	e.add_theme_stylebox_override("normal", n)
	e.add_theme_stylebox_override("focus", f)
	var d := Control.new()
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.position = Vector2(8, 9)
	d.size = Vector2(20, 20)
	e.add_child(d)
	d.draw.connect(func():
		var lc := ka("mut") if kacheln else MUT
		if kacheln:
			d.draw_set_transform(Vector2(0, (e.size.y - 38.0) / 2.0))
		d.draw_arc(Vector2(8, 8), 5.5, 0, TAU, 24, lc, 2.0, true)
		d.draw_polyline(PackedVector2Array([Vector2(12, 12), Vector2(17, 17)]), lc, 2.2, true))
	return e


static func segment(left: String, right: String, right_on: bool, on_change: Callable, compact := false) -> HBoxContainer:
	"""two buttons side by side, one of them blue (like «Einfach | Experte» at the bottom of the page); compact: small (3D-3.94)"""
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 0)
	var a := Button.new()
	var b := Button.new()
	for x in [a, b]:
		x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		x.custom_minimum_size = Vector2(0, 26 if compact else 40)
		x.focus_mode = Control.FOCUS_NONE
		if compact:
			x.add_theme_font_size_override("font_size", 12)
			x.clip_text = true
		h.add_child(x)
	a.text = left
	b.text = right
	var paint := func(r_on: bool):
		var on_box := box(ACC, ACC, 10)
		var off_box := box(FIELD, LINE, 10)
		if apple:                                       # Sim 3.118.0 Stil «Apple»: segmented control - the chosen one light grey
			on_box.bg_color = av("sel")
			on_box.set_border_width_all(0)
			off_box.bg_color = av("fill")
		if compact:
			for bx in [on_box, off_box]:
				bx.content_margin_top = 2
				bx.content_margin_bottom = 2
				bx.content_margin_left = 6
				bx.content_margin_right = 6
		on_box.corner_radius_top_right = 0 if not r_on else 10
		var l_st: StyleBoxFlat = off_box.duplicate() if r_on else on_box.duplicate()
		var r_st: StyleBoxFlat = on_box.duplicate() if r_on else off_box.duplicate()
		l_st.corner_radius_top_right = 0
		l_st.corner_radius_bottom_right = 0
		r_st.corner_radius_top_left = 0
		r_st.corner_radius_bottom_left = 0
		for st in ["normal", "hover", "pressed", "focus"]:
			a.add_theme_stylebox_override(st, l_st)
			b.add_theme_stylebox_override(st, r_st)
		a.add_theme_color_override("font_color", MUT if r_on else Color.WHITE)
		b.add_theme_color_override("font_color", Color.WHITE if r_on else MUT)
		a.add_theme_color_override("font_hover_color", Color.WHITE)
		b.add_theme_color_override("font_hover_color", Color.WHITE)
		if kacheln:                                     # (white only on the blue half)
			for x in [[a, not r_on], [b, r_on]]:
				for fc in ["font_color", "font_hover_color"]:
					x[0].add_theme_color_override(fc, ka("akz_t" if x[1] else "txt"))
	paint.call(right_on)
	h.set_meta("paint", paint)              # 3D-3.69: to show the other side again from outside
	a.pressed.connect(func():
		paint.call(false)
		on_change.call(false))
	b.pressed.connect(func():
		paint.call(true)
		on_change.call(true))
	return h


static func small(text: String, col := MUT) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", 12)
	l.add_theme_color_override("font_color", col)
	return l


# ---- 3D-4.2x «Mehr» (Wunsch des Besitzers 30.10.2026): the look of the panel like MoveEye – Hell → Rotlicht → Dunkel ----------------
# (the order of the button of MoveEye, 510 / 578). The colours below are those of MoveEye (450 :root / body.light /
# html.sxnight); farbschema.gd applies them to the panel and the windows, the 3D view stays as it is.
const THEMES := ["light", "red", "dark"]
const THEME_NAMES := {"light": "Hell", "red": "Rotlicht", "dark": "Dunkel"}
static var theme_now := "dark"


static func theme_next(cur: String) -> String:
	return {"light": "red", "red": "dark", "dark": "light"}.get(cur, "dark")


static func palette(name: String) -> Dictionary:
	if name == "light":
		return {"bg": Color("#eef2f7"), "panel": Color("#ffffff"), "line": Color("#d7dfea"), "txt": Color("#18212d"), "mut": Color("#5a6b80"), "acc": Color("#1f6feb")}
	if name == "red":
		return {"bg": Color("#000000"), "panel": Color("#070000"), "line": Color("#2a0606"), "txt": Color("#c0392b"), "mut": Color("#7d1f1a"), "acc": Color("#7a160e")}
	return {"bg": BG, "panel": PANEL, "line": LINE, "txt": TXT, "mut": MUT, "acc": ACC}


static func rollen(aussen: Container, inhalt: VBoxContainer, ui: Control, rest := 110.0) -> void:
	"""der Inhalt einer Karte rollt, wenn sie höher wäre als das Bild (Handy quer); sonst ändert sich nichts"""
	var sc := ScrollContainer.new()
	sc.name = "rollen"
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	inhalt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aussen.add_child(sc)
	sc.add_child(inhalt)
	var pass_ := func():
		if is_instance_valid(sc) and is_instance_valid(inhalt) and ui.size.y > 100.0:
			var h: float = inhalt.get_combined_minimum_size().y
			sc.custom_minimum_size.y = minf(h, maxf(80.0, ui.size.y - rest))
	inhalt.minimum_size_changed.connect(pass_)
	pass_.call_deferred()
