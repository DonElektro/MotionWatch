extends RefCounted
## Sim 3.118.0 (Besitzer 21.12.2026, wie MoveEye Teil 639zzzzzzzzzzzzzv): Stil «Klassisch / Apple» für das Bedienfeld und die Fenster.
## Die Werte stehen in ui_style.gd (AP, farbe(), to_apple() / to_classic()); box() und theme() bauen neue Teile gleich im gewählten
## Stil. Dieses Teil färbt beim Umschalten das, was schon offen ist, um – ohne Neustart:
##   * Themes aus UI.theme() (Marke «ui_th»): neu gefüllt
##   * StyleBoxFlat der Bedienelemente (theme_override_styles/…): Apple-Farben, kein Rahmen, runder; zurück genau wie vorher
##   * Schriftfarben (theme_override_colors/…) und Linien (ColorRect): die Farben von Klassisch -> Apple und zurück
## Danach zeichnen die Karten und Teile ihren Kopf neu (paint). Solange «Apple» gilt, bekommen neue Bedienelemente dieselbe Behandlung
## (node_added). Nr. sim-34: dritter Stil «Kacheln» (UI.kacheln, Werte KA; Umbau der Menüs: kacheln.gd). Die 3D-Ansicht bleibt, wie sie ist; Hell / Rotlicht (farbschema.gd) liegt weiter darüber.

const UI = preload("res://scripts/ui_style.gd")
const STYLES := ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled", "panel", "read_only", "slider", "grabber_area",
		"grabber_area_highlight", "scroll", "grabber", "grabber_highlight", "grabber_pressed", "background", "fill", "tab_selected",
		"tab_unselected", "tab_hovered", "tabbar_background", "embedded_border", "normal_mirrored", "hover_mirrored", "pressed_mirrored"]
const COLORS := ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color",
		"font_disabled_color", "font_placeholder_color", "default_color", "font_uneditable_color", "font_selected_color"]
const VALUES := ["classic", "apple", "kacheln"]     # Nr. sim-34: «apple» heisst sichtbar «Liste» (gespeicherte Werte bleiben gültig)
const NAMES := {"classic": "Klassisch", "apple": "Liste", "kacheln": "Kacheln"}

static var _hooked: SceneTree = null


static func norm(v) -> String:
	return str(v) if str(v) in VALUES else "classic"


static func apply(root: Node, stil: String) -> int:
	"""set the style and colour what is open now; returns the number of controls looked at"""
	var on := norm(stil) != "classic"
	if UI.kacheln or norm(stil) == "kacheln":            # from / to «Kacheln» (also dark <-> light): first back to the classic values
		if UI.apple:
			_lauf(root, false)
	UI.apple = on
	UI.kacheln = norm(stil) == "kacheln"
	return _lauf(root, on)


static func _lauf(root: Node, on: bool) -> int:
	var seen := {}
	var n := 0
	var stack: Array = [root]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		stack.append_array(nd.get_children(true))
		if nd is Control:
			n += 1
			restyle(nd, on, seen)
		elif nd is Window and (nd as Window).theme != null:
			_theme((nd as Window).theme, seen)
	if root.is_inside_tree():
		hook(root.get_tree())
	return n


static func hook(tree: SceneTree) -> void:
	"""while «Apple» is on: new controls get the colours too (one look later, when their parts are set)"""
	if _hooked == tree or tree == null:
		return
	_hooked = tree
	tree.node_added.connect(func(nd: Node):
		if UI.apple and nd is Control:
			(func(): if is_instance_valid(nd) and UI.apple: restyle(nd, true, {})).call_deferred())


static func _theme(t: Theme, seen: Dictionary) -> void:
	if t == null or seen.has(t) or not t.has_meta("ui_th"):
		return
	seen[t] = true
	UI.fill_theme(t)


static func restyle(c: Control, on: bool, seen: Dictionary) -> void:
	if c.theme != null:
		_theme(c.theme, seen)
	for nm in STYLES:
		var sb = c.get("theme_override_styles/" + nm)
		if sb is StyleBoxFlat:
			if on:
				UI.to_apple(sb)
			else:
				UI.to_classic(sb)
	if c.has_theme_font_override("font"):
		UI.font_neu(c.get_theme_font("font"))
	var keep: Dictionary = c.get_meta("ui_clc", {})
	for nm in COLORS:
		if not c.has_theme_color_override(nm):
			continue
		if on:
			var cur: Color = c.get_theme_color(nm)
			var m := UI.ap(cur)
			if UI.kacheln and cur == Color.WHITE:            # white text: on the blue surface it stays white, else the text colour
				m = UI.ka("akz_t") if _auf_blau(c) else UI.ka("txt")
			if m != cur and not keep.has(nm):
				keep[nm] = cur
				c.add_theme_color_override(nm, m)
		elif keep.has(nm):
			c.add_theme_color_override(nm, keep[nm])
	if on and not keep.is_empty():
		c.set_meta("ui_clc", keep)
	elif not on and c.has_meta("ui_clc"):
		c.remove_meta("ui_clc")
	if c is ColorRect:
		var r := c as ColorRect
		if on and not r.has_meta("ui_clr"):
			var m2 := UI.ap(r.color)
			if m2 != r.color:
				r.set_meta("ui_clr", r.color)
				r.color = m2
		elif not on and r.has_meta("ui_clr"):
			r.color = r.get_meta("ui_clr")
			r.remove_meta("ui_clr")
	c.queue_redraw()


static func _auf_blau(c: Control) -> bool:
	var sb = c.get("theme_override_styles/normal")
	return sb is StyleBoxFlat and (sb as StyleBoxFlat).bg_color.is_equal_approx(UI.ka("akz"))
