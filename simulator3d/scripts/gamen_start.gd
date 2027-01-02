extends Control
## Das Startbild «Zwei Welten» (Nr. sim-70, vorher Nr. sim-62): zwei schräg geteilte Hälften, links Abenteuer mit «Gamen», rechts Technik
## mit «MoveEye testen» (gamen.gd öffnet es: startbild()). Breit nebeneinander, hoch übereinander. Jede Hälfte ist ein Knopf; die mit
## dem Fokus (Maus, Tastatur, Controller) wird grösser und heller. ✕, Esc und Controller B: gamen.zurueck(). Am Simulator-PC (Kiosk)
## dazu klein «Simulator-PC» (Controller koppeln, Browser, Ausschalten), weil das Bedienfeld beim Gamen weg ist.
## Gemalt wird alles in einem Zug: shaders/startbild.gdshader. Die Bilder (texturen/start_*.webp) sind in der Landschaft des Simulators
## aufgenommen (werkzeuge/startbild_bilder.gd) und werden erst hier geladen; fehlen sie, bleiben Farbverläufe.
## Auf schwachen Geräten (Lite) steht das Bild still. Feste Namen: gamen, testen, schliessen, simulator_pc.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const BILDER := ["res://texturen/start_abenteuer.webp", "res://texturen/start_technik.webp"]
const MITTE := [Vector2(0.42, 0.50), Vector2(0.44, 0.50)]    # was im Bild in der Mitte der Hälfte liegen soll (0 … 1)
const AUGE := Vector2(0.339, 0.490)                        # wo auf dem Nachtbild die Kamera steht (0 … 1)
const ZIEL := Rect2(0.434, 0.385, 0.052, 0.205)            # … und der Besuch, den sie erkennt
const FARBE := [Color("#f07a1f"), Color("#0b2036")]
const RAND := [Color.WHITE, Color("#63c7ff")]
const GROSS := 0.06                                        # so viel wächst die gewählte Hälfte

var main
var gamen
var still := false                                         # schwaches Gerät: nichts bewegt sich
var _gr := Vector2.ZERO
var _hoch := false
var _wahl := 0.0                                           # 0 = links … 1 = rechts (gleitet)
var _zeit := 0.0
var _mat: ShaderMaterial
var _tex := [null, null]
var _halb := []                                            # die zwei Knöpfe
var _taste := []                                           # darin das Schild mit Symbol und Text


class Haelfte extends Button:
	var feld := PackedVector2Array()                       # nur dieser Teil gehört ihr (die Trennlinie ist schräg)

	func _has_point(p: Vector2) -> bool:
		return Geometry2D.is_point_in_polygon(p, feld) if feld.size() > 2 else Rect2(Vector2.ZERO, size).has_point(p)


func _ready() -> void:
	name = "Startbild"
	theme = main.ui_root.theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	if main.mehr != null:
		main.mehr.farben.register(self, "all")
	still = preload("res://scripts/quality.gd").lite()
	_wahl = 1.0 if main.start_wahl == "testen" else 0.0
	for i in 2:
		if ResourceLoader.exists(BILDER[i]):
			_tex[i] = load(BILDER[i])
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/startbild.gdshader")
	_malen()


func _process(dt: float) -> void:
	if get_viewport_rect().size != _gr:                      # gedreht, Fenster grösser oder kleiner
		_malen()
		return
	var soll := _soll()
	if absf(soll - _wahl) > 0.001:
		_wahl = soll if still else lerpf(_wahl, soll, 1.0 - exp(-dt * 9.0))
		_legen()
	elif not still:
		_zeit += dt
		_mat.set_shader_parameter("zeit", _zeit)
		return
	if not still:
		_zeit += dt
		_mat.set_shader_parameter("zeit", _zeit)


func _input(ev: InputEvent) -> void:
	"""Pfeile und Steuerkreuz wechseln die Hälfte (sonst nimmt sie die Kamera des Simulators)"""
	var f := get_viewport().gui_get_focus_owner()
	if not visible or f != null and not f in _halb:          # (Rechenaufgabe, «Simulator-PC»)
		return
	for i in 2:
		if ev.is_action_pressed((["ui_up", "ui_down"] if _hoch else ["ui_left", "ui_right"])[i]):
			_halb[i].grab_focus()
			get_viewport().set_input_as_handled()


func _soll() -> float:
	var f := get_viewport().gui_get_focus_owner()
	if f == _halb[1]:
		return 1.0
	return 0.0 if f == _halb[0] else roundf(_wahl)


func _malen() -> void:
	_gr = get_viewport_rect().size
	var war := ""
	var fo := get_viewport().gui_get_focus_owner()
	if fo != null and fo in _halb:
		war = str(fo.name)
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_halb = []
	_taste = []
	_hoch = _gr.x < _gr.y or _gr.x < 560.0
	var knapp := _gr.y < 480.0                               # Handy quer
	var bild := ColorRect.new()
	bild.name = "bild"
	bild.material = _mat
	bild.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bild.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bild)
	for i in 2:
		_haelfte(["gamen", "testen"][i], [T.t("Gamen"), T.t("MoveEye testen")][i],
				[T.t("Geschichten, Entdecken und Frei erkunden. Nur das Spiel, ohne Menüs am Rand."), T.t("Der Simulator mit Bedienfeld, Kameras und Messungen.")][i], i, knapp)
	_halb[0].focus_neighbor_right = _halb[0].get_path_to(_halb[1])
	_halb[0].focus_neighbor_bottom = _halb[0].focus_neighbor_right
	_halb[1].focus_neighbor_left = _halb[1].get_path_to(_halb[0])
	_halb[1].focus_neighbor_top = _halb[1].focus_neighbor_left
	var wm = preload("res://scripts/wordmark.gd").new()
	if wm.build(32.0 if knapp or _hoch else 48.0):
		wm.position = Vector2(14, 12)
		add_child(wm)
	else:
		wm.free()
	var x := Button.new()
	x.name = "schliessen"
	x.text = "✕"
	x.tooltip_text = T.t("Schliessen")
	x.custom_minimum_size = Vector2(44, 44)
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(func(): gamen.zurueck())
	add_child(x)
	x.size = x.get_combined_minimum_size()
	x.position = Vector2(_gr.x - x.size.x - 12.0, 12.0)
	var unten := HBoxContainer.new()
	unten.alignment = BoxContainer.ALIGNMENT_CENTER
	unten.mouse_filter = Control.MOUSE_FILTER_IGNORE
	unten.add_theme_constant_override("separation", 14)
	var fuss := UI.small(T.t("Enter startet deine letzte Wahl. Wechseln geht jederzeit in der Pause oder im Menü."), Color(1, 1, 1, 0.86))
	fuss.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fuss.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fuss.add_theme_font_size_override("font_size", 12 if knapp or _hoch else 14)
	var pc: Button = null
	if main.hp_kiosk != null and main.hp_kiosk.active():
		pc = Button.new()
		pc.name = "simulator_pc"
		pc.text = T.t("Simulator-PC")
		pc.custom_minimum_size = Vector2(150, 44)
		pc.pressed.connect(func(): main.hp_kiosk.open_klein())
	fuss.custom_minimum_size.x = minf(_gr.x - 32.0 - (170.0 if pc != null else 0.0), 640.0)
	fuss.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	unten.add_child(fuss)
	if pc != null:
		unten.add_child(pc)
		_halb[1].focus_next = _halb[1].get_path_to(pc) if pc.is_inside_tree() else NodePath("")
	add_child(unten)
	unten.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 10)
	var nr := UI.small(T.t("Sim %s") % str(main.VERSION), Color(1, 1, 1, 0.7))      # Nr. sim-86: klein und ruhig in der Ecke
	nr.name = "version"
	nr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nr.autowrap_mode = TextServer.AUTOWRAP_OFF
	nr.add_theme_font_size_override("font_size", 11 if knapp or _hoch else 12)
	add_child(nr)
	nr.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 8)
	if (_gr.x - unten.get_combined_minimum_size().x) / 2.0 < nr.get_combined_minimum_size().x + 16.0:      # schmal: die Zeile rückt darüber
		unten.offset_top -= 18.0
		unten.offset_bottom -= 18.0
	_legen()
	(_halb[1] if war == "testen" or (war == "" and main.start_wahl == "testen") else _halb[0]).grab_focus.call_deferred()   # Enter genügt: die letzte Wahl


func _haelfte(id: String, titel: String, text: String, i: int, knapp: bool) -> void:
	var b := Haelfte.new()
	b.name = id
	b.tooltip_text = titel
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	for s in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var st := UI.box(Color(FARBE[i] as Color, 0.94 if i == 0 else 0.86), RAND[i], 22, 14, 2)
	st.content_margin_left = 16
	st.content_margin_right = 16
	p.add_theme_stylebox_override("panel", st)
	b.add_child(p)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 4)
	p.add_child(v)
	var r := HBoxContainer.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	r.add_theme_constant_override("separation", 12)
	v.add_child(r)
	var k := 1.5 if knapp or _hoch else 2.0
	var halt := Control.new()
	halt.custom_minimum_size = Vector2(24, 20) * k
	halt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	halt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	halt.draw.connect(func(): _symbol(halt, i, k))
	r.add_child(halt)
	var t := Label.new()
	t.text = titel
	t.add_theme_font_override("font", UI.heading_font())
	t.add_theme_font_size_override("font_size", 22 if knapp or _hoch else 30)
	t.add_theme_color_override("font_color", Color.WHITE)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.add_child(t)
	var s2 := UI.small(text, Color(1, 1, 1, 0.92))
	s2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	s2.add_theme_font_size_override("font_size", 13 if knapp or _hoch else 14)
	s2.custom_minimum_size.x = clampf((_gr.x * 0.92 if _hoch else _gr.x * 0.40) / 1.08 - 50.0, 170.0, 330.0)
	s2.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(s2)
	b.mouse_entered.connect(b.grab_focus)
	b.pressed.connect(func(): gamen.waehlen(id))
	add_child(b)
	_halb.append(b)
	_taste.append(p)


func _symbol(d: Control, i: int, k: float) -> void:
	"""weiss gezeichnet: links ein Controller, rechts das wachende Auge"""
	d.draw_set_transform(Vector2(12, 10) * k, 0.0, Vector2.ONE * k)
	var w := Color.WHITE
	if i == 0:
		var pad := PackedVector2Array()
		for q in [[-5, -5], [5, -5], [8.5, -3.6], [10.5, 3.5], [9.4, 6.4], [7.2, 6.4], [4.2, 2.8], [-4.2, 2.8], [-7.2, 6.4], [-9.4, 6.4], [-10.5, 3.5], [-8.5, -3.6]]:
			pad.append(Vector2(q[0], q[1]))
		d.draw_colored_polygon(pad, w)
		d.draw_rect(Rect2(-7.4, -1.9, 4.8, 1.6), FARBE[0])
		d.draw_rect(Rect2(-5.8, -3.5, 1.6, 4.8), FARBE[0])
		d.draw_circle(Vector2(4.0, -0.2), 1.1, FARBE[0])
		d.draw_circle(Vector2(6.4, -2.2), 1.1, FARBE[0])
	else:
		var rand := PackedVector2Array()
		for s in 25:
			var a := PI * s / 12.0
			rand.append(Vector2(-10.5 * cos(a), -6.8 * sin(a) * pow(absf(sin(a)), 0.25)))
		d.draw_polyline(rand, w, 1.8, true)
		d.draw_circle(Vector2.ZERO, 3.6, RAND[1])
		d.draw_circle(Vector2.ZERO, 1.5, Color.WHITE)


func _legen() -> void:
	"""die Trennlinie, die zwei Felder und die Schilder an ihren Platz (die gewählte Hälfte ist grösser)"""
	var teil := 0.5 + GROSS * (1.0 - 2.0 * _wahl)
	var schraeg := 0.05 if _hoch else 0.12
	var a := teil + schraeg * 0.5                            # breit: oben, hoch: links
	var z := teil - schraeg * 0.5
	var W := _gr.x
	var H := _gr.y
	var ecken := [PackedVector2Array([Vector2.ZERO, Vector2(W * a, 0), Vector2(W * z, H), Vector2(0, H)]),
			PackedVector2Array([Vector2(W * a, 0), Vector2(W, 0), Vector2(W, H), Vector2(W * z, H)])]
	var feld := [Rect2(0, 0, W * a, H), Rect2(W * z, 0, W * (1.0 - z), H)]
	if _hoch:
		ecken = [PackedVector2Array([Vector2.ZERO, Vector2(W, 0), Vector2(W, H * z), Vector2(0, H * a)]),
				PackedVector2Array([Vector2(0, H * a), Vector2(W, H * z), Vector2(W, H), Vector2(0, H)])]
		feld = [Rect2(0, 0, W, H * a), Rect2(0, H * z, W, H * (1.0 - z))]
	for i in 2:
		var b: Haelfte = _halb[i]
		b.position = feld[i].position
		b.size = feld[i].size
		b.feld = PackedVector2Array(Array(ecken[i]).map(func(e): return e - feld[i].position))
		var an: float = (1.0 - _wahl) if i == 0 else _wahl
		var p: PanelContainer = _taste[i]
		var gr := p.get_combined_minimum_size()
		p.size = gr
		p.pivot_offset = gr * 0.5
		p.scale = Vector2.ONE * lerpf(0.94, 1.08, an)
		p.modulate = Color(1, 1, 1).darkened(0.22 * (1.0 - an))
		var frei := 58.0 if _gr.y < 480.0 else 84.0                          # unten steht der Hinweis
		var linie := W * (teil - schraeg * 0.3)                              # so weit reicht die linke Hälfte dort, wo die Schilder stehen
		var mx: float = b.size.x * 0.5 if _hoch else (linie * 0.5 if i == 0 else (linie + W) * 0.5 - feld[i].position.x)
		p.position = Vector2(clampf(mx - gr.x * 0.5, 10.0, maxf(10.0, b.size.x - gr.x - 10.0)),
				b.size.y - gr.y * 1.04 - (frei if not _hoch or i == 1 else 18.0 + H * schraeg))
	_mat.set_shader_parameter("schirm", _gr)
	_mat.set_shader_parameter("hoch", _hoch)
	_mat.set_shader_parameter("teil", teil)
	_mat.set_shader_parameter("schraeg", schraeg)
	_mat.set_shader_parameter("wahl", _wahl)
	for i in 2:
		var n: String = ["l", "r"][i]
		var f: Rect2 = feld[i]
		_mat.set_shader_parameter("feld_" + n, Vector4(f.position.x / W, f.position.y / H, f.size.x / W, f.size.y / H))
		_mat.set_shader_parameter("da_" + n, _tex[i] != null)
		var teil_b := Rect2(0, 0, 1, 1)
		if _tex[i] != null:
			_mat.set_shader_parameter(["links", "rechts"][i], _tex[i])
			var bg: Vector2 = _tex[i].get_size()
			var k: float = maxf(f.size.x / bg.x, f.size.y / bg.y) * lerpf(1.0, 1.05, (1.0 - _wahl) if i == 0 else _wahl)
			teil_b.size = f.size / (bg * k)
			teil_b.position = (MITTE[i] - teil_b.size * 0.5).clamp(Vector2.ZERO, Vector2.ONE - teil_b.size)
		_mat.set_shader_parameter("bild_" + n, Vector4(teil_b.position.x, teil_b.position.y, teil_b.size.x, teil_b.size.y))
		if i == 1:
			var au: Vector2 = f.position + (AUGE - teil_b.position) / teil_b.size * f.size
			_mat.set_shader_parameter("auge", au / _gr)
			var zi: Vector2 = f.position + (ZIEL.position - teil_b.position) / teil_b.size * f.size
			var zg: Vector2 = ZIEL.size / teil_b.size * f.size
			_mat.set_shader_parameter("ziel", Vector4(zi.x / W, zi.y / H, zg.x / W, zg.y / H) if _tex[1] != null else Vector4.ZERO)
