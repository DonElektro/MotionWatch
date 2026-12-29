extends PanelContainer
## Nr. sim-62: das Startbild mit den zwei grossen Knöpfen «Gamen» und «MoveEye testen» (gamen.gd öffnet es: startbild()).
## Ganzes Bild, breit nebeneinander, hoch untereinander. ✕, Esc und Controller B: gamen.zurueck(). Am Simulator-PC (Kiosk) dazu klein
## «Simulator-PC» (Controller koppeln, Browser, Ausschalten), weil das Bedienfeld beim Gamen weg ist.
## Feste Namen: gamen, testen, schliessen, simulator_pc.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

var main
var gamen
var _gr := Vector2.ZERO


func _ready() -> void:
	name = "Startbild"
	theme = main.ui_root.theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	if main.mehr != null:
		main.mehr.farben.register(self, "all")
	_malen()


func _process(_dt: float) -> void:
	if get_viewport_rect().size != _gr:                      # gedreht, Fenster grösser oder kleiner
		_malen()


func _malen() -> void:
	_gr = get_viewport_rect().size
	for c in get_children():
		remove_child(c)
		c.queue_free()
	var hoch := _gr.x < _gr.y or _gr.x < 560.0
	var knapp := _gr.y < 480.0                               # Handy quer
	var st := UI.box(UI.BG, UI.BG, 0, 14, 0)
	st.bg_color.a = 1.0                                      # («Liste» macht Flächen durchsichtig: hier schiene das Bedienfeld durch)
	add_theme_stylebox_override("panel", st)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8 if knapp else 16)
	add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	var wm = preload("res://scripts/wordmark.gd").new()
	if wm.build(32.0 if knapp else 44.0):
		kopf.add_child(wm)
	else:
		wm.free()
	var luft := Control.new()
	luft.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(luft)
	var x := Button.new()
	x.name = "schliessen"
	x.text = "✕"
	x.tooltip_text = T.t("Schliessen")
	x.custom_minimum_size = Vector2(44, 44)
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(func(): gamen.zurueck())
	kopf.add_child(x)
	var mitte := CenterContainer.new()
	mitte.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(mitte)
	var m := VBoxContainer.new()
	m.add_theme_constant_override("separation", 10 if knapp else 22)
	mitte.add_child(m)
	var titel := Label.new()
	titel.text = T.t("Was möchtest du machen?")
	titel.add_theme_font_override("font", UI.heading_font())
	titel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titel.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	titel.add_theme_font_size_override("font_size", 20 if hoch or knapp else 28)
	m.add_child(titel)
	var reihe: BoxContainer = VBoxContainer.new() if hoch else HBoxContainer.new()
	reihe.add_theme_constant_override("separation", 14 if hoch else 20)
	m.add_child(reihe)
	var gr := Vector2(minf(_gr.x - 32.0, 420.0), clampf((_gr.y - 260.0) * 0.5, 130.0, 210.0)) if hoch \
			else Vector2(minf((_gr.x - 60.0) * 0.5, 400.0), clampf(_gr.y - 190.0, 130.0, 260.0))
	var a := _karte("gamen", "pad", T.t("Gamen"), T.t("Geschichten, Entdecken und Frei erkunden. Nur das Spiel, ohne Menüs am Rand."), gr)
	var b := _karte("testen", "check", T.t("MoveEye testen"), T.t("Der Simulator mit Bedienfeld, Kameras und Messungen."), gr)
	reihe.add_child(a)
	reihe.add_child(b)
	var fuss := UI.small(T.t("Der Simulator merkt sich die Wahl. Wechseln geht jederzeit in der Pause oder im Menü."), UI.MUT)
	fuss.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fuss.add_theme_font_size_override("font_size", 13)
	fuss.custom_minimum_size.x = minf(_gr.x - 32.0, 560.0)
	fuss.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	m.add_child(fuss)
	if main.hp_kiosk != null and main.hp_kiosk.active():
		var pc := Button.new()
		pc.name = "simulator_pc"
		pc.text = T.t("Simulator-PC")
		pc.custom_minimum_size = Vector2(150, 44)
		pc.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		pc.pressed.connect(func(): main.hp_kiosk.open_klein())
		m.add_child(pc)
	(b if main.start_wahl == "testen" else a).grab_focus.call_deferred()   # Tastatur und Controller: die letzte Wahl ist vorgewählt


func _karte(id: String, symbol: String, titel: String, text: String, gr: Vector2) -> Button:
	var b := Button.new()
	b.name = id
	b.custom_minimum_size = gr
	b.tooltip_text = titel
	var rand := 18
	for s in [["normal", UI.BTN2, UI.LINE, 1], ["hover", UI.BTN2, UI.ACC, 2], ["pressed", UI.BTN2, UI.ACC, 3]]:
		b.add_theme_stylebox_override(s[0], UI.box(s[1], s[2], rand, 14, s[3]))
	var fo := UI.box(Color(UI.ACC, 0.0), UI.ACC, rand, 14, 3)
	fo.draw_center = false
	b.add_theme_stylebox_override("focus", fo)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 8)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var k := 1.4 if gr.y < 160.0 else 2.2
	var halt := Control.new()
	halt.custom_minimum_size = Vector2(20, 20) * k
	halt.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	halt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic := UI.group_icon(symbol)
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ic.scale = Vector2(k, k)
	halt.add_child(ic)
	v.add_child(halt)
	var t := Label.new()
	t.text = titel
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_font_override("font", UI.heading_font())
	t.add_theme_font_size_override("font_size", 22 if gr.y < 160.0 else 26)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(t)
	var s2 := UI.small(text, UI.MUT)
	s2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	s2.add_theme_font_size_override("font_size", 14)
	s2.custom_minimum_size.y = 42.0                          # zwei Zeilen: Symbole und Titel beider Knöpfe auf gleicher Höhe
	s2.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(s2)
	b.pressed.connect(func(): gamen.waehlen(id))
	return b
