extends Node
## Ein kleines Fenster mit Titel, Text und ein paar Knöpfen über allem anderen (Ebene 72), mit × und Esc. Gemeinsam für
## spacemouse_einrichten.gd (Nr. sim-48) und desktop_symbol.gd (Nr. sim-88): _fenster(id, titel), dann _text() und _reihe().

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

var main
var layer: CanvasLayer
var win: PanelContainer = null
var win_id := ""                         # "" = zu, sonst der Name des Fensters (frage, laeuft, ergebnis)


func _ready() -> void:
	layer = CanvasLayer.new()
	layer.layer = 72
	add_child(layer)


func close() -> void:
	if win != null and is_instance_valid(win):
		win.get_parent().get_parent().queue_free()
	win = null
	win_id = ""


func _fenster(id: String, titel: String) -> VBoxContainer:
	close()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(dim)
	var mitte := CenterContainer.new()
	mitte.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.add_child(mitte)
	win = PanelContainer.new()
	win.theme = main.ui_root.theme if main.ui_root != null else UI.theme()
	win.add_theme_stylebox_override("panel", UI.box(UI.PANEL, UI.LINE, 14, 18))
	mitte.add_child(win)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	win.add_child(v)
	var r := HBoxContainer.new()
	v.add_child(r)
	var h := Label.new()
	h.text = titel
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_theme_font_override("font", UI.heading_font())
	h.add_theme_font_size_override("font_size", 18)
	r.add_child(h)
	var x := Button.new()
	x.text = "×"
	x.tooltip_text = T.t("Schliessen")
	x.custom_minimum_size = Vector2(44, 44)
	x.pressed.connect(close)
	r.add_child(x)
	win_id = id
	return v


func _text(v: VBoxContainer, t: String) -> void:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(minf(420.0, get_viewport().get_visible_rect().size.x - 80.0), 0)
	l.add_theme_font_size_override("font_size", 15)
	l.add_theme_color_override("font_color", UI.farbe("txt"))
	v.add_child(l)


func _reihe(v: VBoxContainer, knoepfe: Array) -> void:
	"""[Text, Funktion] oder [Text, Funktion, true] = der hervorgehobene Knopf"""
	var r := HBoxContainer.new()
	r.alignment = BoxContainer.ALIGNMENT_END
	r.add_theme_constant_override("separation", 8)
	v.add_child(r)
	for k in knoepfe:
		var b := Button.new()
		b.text = k[0]
		b.custom_minimum_size = Vector2(120, 44)
		b.pressed.connect(k[1])
		r.add_child(b)
		if k.size() > 2 and k[2]:
			UI.primary(b)
	(r.get_child(0) as Button).grab_focus()                    # «Später» / «Nein» / «Schliessen»: Enter macht nie etwas aus Versehen


func _unhandled_key_input(e: InputEvent) -> void:
	if win != null and e is InputEventKey and e.pressed and (e as InputEventKey).keycode == KEY_ESCAPE:
		close()
		get_viewport().set_input_as_handled()
