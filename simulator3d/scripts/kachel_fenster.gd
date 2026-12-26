extends Node
## Stil «Kacheln» (Nr. sim-35): Bausteine für die Blätter am Handy, die Fenster aus «Mehr» und die kleinen Menüs (☰, ?, Sprache). In den anderen
## Stilen tun sie nichts: karte() gibt die Box selbst zurück, titel() die gewohnte Überschrift, fuss() die gewohnte Reihe Knöpfe.
##   knopf()     ein Feld als Knopf: Symbol, Name, höchstens zwei Zeilen darunter («kachel» gross mit ›, «kurz» klein)
##   einzeln()   ein Platz über die ganze Breite (das Feld darin steht allein in seiner Reihe)
##   rahmen()    ein Fenster mit rollendem Inhalt und Knöpfen darunter; dieser Knoten hält Breite, Höhe und Ort im freien Platz (auch
##               nach dem Drehen des Handys), nichts wird verkleinert. anker: ein kleines Menü bei seinem Knopf
## Farben, Rundungen und Schriften kommen aus ui_style.gd (KA), die Anordnung der Felder aus kacheln.gd / kachel_feld.gd / kachel_gitter.gd.

const UI = preload("res://scripts/ui_style.gd")
const T = preload("res://scripts/i18n.gd")
const Icons = preload("res://scripts/mehr_icons.gd")
const Kacheln = preload("res://scripts/kacheln.gd")
const RAND := 8.0                      # free room between a window and the edge of the picture
const BREIT := 560.0                   # inner width of a window on the PC (the old windows: 520 to 560)
const MENUE := 340.0                   # inner width of a small menu
const EIGENE := ["cloudy", "rain", "fog", "snow", "paw", "bike", "car"]

var main
var win: PanelContainer
var sc: ScrollContainer
var inhalt: Control
var breit := BREIT
var anker: Control = null
var _ruhig := 0


# ---- symbols ---------------------------------------------------------------------------------------------------------------------
static func symbol(kind: String) -> Control:
	if not kind in EIGENE:
		return UI.group_icon(kind)
	var d := Control.new()
	d.custom_minimum_size = Vector2(20, 20)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.draw.connect(func(): _zeichne(d, kind))
	return d


static func _zeichne(d: Control, kind: String) -> void:
	var k := d.size.x / 20.0
	d.draw_set_transform(Vector2.ZERO, 0.0, Vector2(k, k))
	var col := UI.ka("sym")
	var w := 1.4
	var c := Vector2(10, 10)
	var linie := func(pts: Array): d.draw_polyline(PackedVector2Array(pts.map(func(q): return c + q)), col, w, true)
	match kind:
		"cloudy", "rain", "snow":
			d.draw_arc(c + Vector2(-4, 0), 3.5, PI * 0.5, PI * 1.6, 12, col, w, true)
			d.draw_arc(c + Vector2(0, -3), 4.6, PI * 1.1, PI * 1.95, 14, col, w, true)
			d.draw_arc(c + Vector2(5, 0.5), 3.0, PI * 1.45, PI * 2.5, 12, col, w, true)
			linie.call([Vector2(-4, 3.5), Vector2(5, 3.5)])
			for x in [-4.0, 0.0, 4.0] if kind != "cloudy" else []:
				if kind == "rain":
					linie.call([Vector2(x + 0.8, 5.5), Vector2(x - 0.8, 9)])
				else:
					d.draw_circle(c + Vector2(x, 7.2), 1.2, col)
		"fog":
			for z in [[-6.0, -4.0, 7.0], [-2.0, -8.0, 5.0], [2.0, -5.0, 8.0], [6.0, -7.0, 4.0]]:
				linie.call([Vector2(z[1], z[0]), Vector2(z[2], z[0])])
		"paw":
			for q in [Vector2(-6.5, -1.5), Vector2(-2.6, -5.8), Vector2(2.6, -5.8), Vector2(6.5, -1.5)]:
				d.draw_circle(c + q, 1.9, col)
			linie.call([Vector2(0, -1), Vector2(3, 1), Vector2(4.8, 4.6), Vector2(3, 7), Vector2(0, 6), Vector2(-3, 7), Vector2(-4.8, 4.6), Vector2(-3, 1), Vector2(0, -1)])
		"bike":
			for x in [-5.5, 5.5]:
				d.draw_arc(c + Vector2(x, 3), 3.6, 0.0, TAU, 20, col, w, true)
			linie.call([Vector2(-5.5, 3), Vector2(-2.5, -3), Vector2(3.5, -3), Vector2(0, 3), Vector2(-5.5, 3)])
			linie.call([Vector2(5.5, 3), Vector2(2.8, -6), Vector2(5.5, -6)])
			linie.call([Vector2(0, 3), Vector2(-3.2, -5), Vector2(-5, -5), Vector2(-1.5, -5)])
		"car":
			linie.call([Vector2(-9, 4), Vector2(-9, 0), Vector2(-6, -1), Vector2(-3.5, -5), Vector2(3.5, -5), Vector2(6, -1), Vector2(9, 0), Vector2(9, 4), Vector2(-9, 4)])
			linie.call([Vector2(-6, -1), Vector2(6, -1)])
			for x in [-5.0, 5.0]:
				d.draw_circle(c + Vector2(x, 4.5), 2.0, col)
	d.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


# ---- parts -----------------------------------------------------------------------------------------------------------------------
static func knopf(parent: Control, art: String, titel_: String, sub: String, sym: Control, cb: Callable, an := false, tipp := "") -> Button:
	"""a field that is a button (texts already in the language of the simulator); an: the chosen one (blue frame, like the quick tiles)"""
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS           # (a swipe scrolls the list)
	b.tooltip_text = tipp if tipp != "" else sub
	for st in ["normal", "hover", "pressed"]:
		var s := UI.ka_box("fill" if st == "pressed" else "panel", UI.KA_RUND if art == "kachel" else 18)
		s.border_color = UI.ka("acc")
		s.set_border_width_all(2 if an else 0)
		b.add_theme_stylebox_override(st, s)
	b.set_meta("k_an", an)
	parent.add_child(b)
	var h: BoxContainer = HBoxContainer.new() if art == "kachel" else VBoxContainer.new()
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	h.add_child(sym)
	var v: Control = h
	if art == "kachel":
		v = VBoxContainer.new()
		v.add_theme_constant_override("separation", 0)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(v)
	for i in 2:
		var l := UI.small(titel_ if i == 0 else sub, UI.TXT if i == 0 else UI.MUT)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.visible = i == 0 or sub != "" or art == "kurz"
		v.add_child(l)
	if art == "kachel":
		var ar := Label.new()
		ar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UI.chevron(ar, false, UI.ka("chev"))
		h.add_child(ar)
	Kacheln.feld(h, art)
	b.pressed.connect(cb)
	return b


static func passend(t: String, w: float, px: int, fett := false) -> String:
	"""the text in at most two lines of this width: longer ones end at a comma, a dash or a bracket (the whole text: tooltip)"""
	var f := UI.ka_font(fett)
	var hoch := f.get_height(px) * 2.5
	if f.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, px).y < hoch:
		return t
	var teil := t
	while true:
		var i := maxi(maxi(teil.rfind(" ("), teil.rfind(" –")), teil.rfind(", "))
		if i < 1:
			i = teil.rfind(" ")
		if i < 1:
			return t
		teil = teil.left(i)
		if f.get_multiline_string_size(teil + " …", HORIZONTAL_ALIGNMENT_LEFT, w, px).y < hoch:
			return teil + " …"
	return t


static func einzeln(parent: Control) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(v)
	return v


static func reihe(parent: Control, spalten: int) -> VBoxContainer:
	"""the fields in here stand side by side, so many in a narrow place"""
	var v := einzeln(parent)
	v.set_meta("k_spalten", spalten)
	return v


static func karte(parent: Container) -> Container:
	"""a plain round card for texts (the other styles: right into the box as before)"""
	if not UI.kacheln:
		return parent
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", UI.ka_box("panel", UI.KA_RUND, 14))
	parent.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	p.add_child(v)
	return v


static func titel(t: String) -> Label:
	"""a heading between the cards, like on the page"""
	var l := UI.heading(t)
	if UI.kacheln:
		l.text = t
		l.add_theme_font_override("font", UI.ka_font(true))
		l.add_theme_font_size_override("font_size", 20)
		l.add_theme_color_override("font_color", UI.ka("txt"))
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


static func titel_passt(l: Label, w: float) -> void:
	"""the title of a window in one line: 22 px, smaller when the font of the computer is wider (else the window leaves the phone)"""
	var f := l.get_theme_font("font")
	var px := 22
	while px > 15 and f.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > w:
		px -= 1
	if l.get_theme_font_size("font_size") != px:
		l.add_theme_font_size_override("font_size", px)
		l.update_minimum_size()                          # (at once: the window measures itself right after this)


static func text(l: Label, w: float) -> void:
	"""a text over the whole width of its card (the other styles: at least w wide, as before)"""
	if not UI.kacheln:
		l.custom_minimum_size = Vector2(w, 0)
		return
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", 15)


static func fuss(b: Control) -> Container:
	"""the row of buttons at the end of a window (rahmen(): below the list, always in reach)"""
	if not UI.kacheln:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		h.alignment = BoxContainer.ALIGNMENT_END
		b.add_child(h)
		return h
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 8)
	f.add_theme_constant_override("v_separation", 8)
	(b.get_meta("k_unten", b) as Control).add_child(f)
	return f


static func zu_knopf(cb: Callable) -> Button:
	"""the round ×, 44 px"""
	var x := Button.new()
	x.custom_minimum_size = Vector2(Kacheln.TIPP, Kacheln.TIPP)
	x.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	x.focus_mode = Control.FOCUS_NONE
	x.tooltip_text = "Schliessen (Esc)"
	var xi := Icons.icon("x", UI.ka("txt"), 16.0)
	xi.position = Vector2(14, 14)
	x.add_child(xi)
	x.pressed.connect(cb)
	return x


static func auswahl(b: Button, an: bool) -> void:
	"""a chosen button: blue with white text"""
	for st in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(st, UI.ka_box("akz" if an else "fill", UI.KA_RUND, 8))
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(c, UI.ka("akz_t" if an else "txt"))


static func menue(main_, p: PanelContainer, kopf: String, zu: Callable, anker_: Control) -> VBoxContainer:
	"""the content of a small menu (☰, ?, language): a title and the ×, below it the list"""
	var s := UI.ka_box("bg", UI.KA_RUND, 14)
	s.border_color = UI.ka("fill")                       # (it lies on the panel, that has the same ground)
	s.set_border_width_all(2)
	p.add_theme_stylebox_override("panel", s)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	p.add_child(v)
	var hd := HBoxContainer.new()
	v.add_child(hd)
	var l := titel(kopf)
	l.add_theme_font_size_override("font_size", 22)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hd.add_child(l)
	hd.add_child(zu_knopf(zu))
	main_.mehr.farben.register(p, "kacheln")
	return rahmen(main_, p, v, MENUE, anker_)


static func rahmen(main_, w: PanelContainer, v: VBoxContainer, breit_ := BREIT, anker_: Control = null) -> VBoxContainer:
	"""«Kacheln»: the content of the window w (its column v) scrolls, the buttons of fuss() stay below it; returns the content"""
	var k = load("res://scripts/kachel_fenster.gd").new()
	k.main = main_
	k.win = w
	k.breit = breit_
	k.anker = anker_
	k.sc = ScrollContainer.new()
	k.sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	k.sc.follow_focus = true
	Kacheln.ruhig(k.sc)
	v.add_child(k.sc)
	var b := VBoxContainer.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_constant_override("separation", 10)
	k.sc.add_child(b)
	k.inhalt = b
	var u := VBoxContainer.new()
	v.add_child(u)
	b.set_meta("k_unten", u)
	w.add_child(k)
	w.set_meta("k_rahmen", k)
	k._neu()
	w.visibility_changed.connect(k._neu)
	return b


# ---- the size and the place of the window ---------------------------------------------------------------------------------------
func platz() -> Rect2:
	var r: Rect2 = main.waechter.free_rect() if main.get("waechter") != null else Rect2(Vector2.ZERO, win.get_viewport_rect().size)
	return r.grow(-RAND)


func _neu() -> void:
	"""shown (again): from the top, visible when it stands"""
	_ruhig = 0
	win.modulate.a = 0.0


func _process(_dt: float) -> void:
	if win == null or not is_instance_valid(win) or not win.is_visible_in_tree():
		return
	var fr := platz()
	var rand_: Vector2 = win.get_theme_stylebox("panel").get_minimum_size()
	var w := minf(breit, fr.size.x - rand_.x)
	if sc.custom_minimum_size.x != w:
		sc.custom_minimum_size.x = w
	var rest: float = win.get_combined_minimum_size().y - sc.get_combined_minimum_size().y
	var h := minf(inhalt.get_combined_minimum_size().y, maxf(80.0, fr.size.y - rest))
	if absf(sc.custom_minimum_size.y - h) > 0.5:
		sc.custom_minimum_size.y = h
	var vorher := win.size
	win.size = win.get_combined_minimum_size()
	var p := fr.position + (fr.size - win.size) / 2.0
	if anker != null and is_instance_valid(anker):
		var a := anker.get_global_rect()
		p.x = a.end.x - win.size.x
		p.y = a.end.y + 4.0 if a.get_center().y < fr.get_center().y else a.position.y - win.size.y - 14.0
	elif main.ui_root != null and main.ui_root.visible and not (main.handy != null and main.handy.on):   # beside the panel, if there is room
		var links: float = main.ui_root.position.x
		if links - win.size.x > 16.0:
			p.x = (links - win.size.x) / 2.0
	win.position = p.clamp(fr.position, (fr.end - win.size).max(fr.position)).floor()
	if win.modulate.a < 1.0:                              # (the texts find their lines within a few frames: shown when it stands)
		_ruhig = _ruhig + 1 if win.size == vorher else 0
		if _ruhig >= 3:
			win.modulate.a = 1.0
			sc.scroll_vertical = 0                        # (the text field took the focus: the list had rolled to it)
