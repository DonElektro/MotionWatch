extends Node
## «Eigene Belegung» der SpaceMouse (Nr. sim-55): oben die Belegung wählen, im Bild der Maus eine Taste antippen (oder an der SpaceMouse
## drücken), darunter die Funktion wählen. Gilt sofort und wird gespeichert (spacemouse_belegung.gd setze()). MENU und ESC sind fest.
## Öffnen: Knopf in Mover › Controller › SpaceMouse. Solange das Fenster offen ist, steuert die SpaceMouse nichts.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Bild = preload("res://scripts/spacemouse_bild.gd")

var main
var sm                                   # spacemouse.gd
var win: PanelContainer = null
var bel := "ansicht"
var platz := "1"                         # Platz aus spacemouse_belegung.gd PLAETZE
var maus                                 # spacemouse_bild.gd
var _layer: CanvasLayer
var _w := {}


func offen() -> bool:
	return win != null and is_instance_valid(win)


func open() -> void:
	close()
	bel = sm.belegung() if sm.belegung() != "spiel" else "ansicht"
	platz = "1"
	_layer = CanvasLayer.new()
	_layer.layer = 72
	add_child(_layer)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_layer.add_child(dim)
	var mitte := CenterContainer.new()
	mitte.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.add_child(mitte)
	win = PanelContainer.new()
	win.name = "spacemouse_belegung"
	win.theme = main.ui_root.theme if main.ui_root != null else UI.theme()
	win.add_theme_stylebox_override("panel", UI.box(UI.farbe("bg") if UI.kacheln else UI.PANEL, UI.LINE, 14, 14))
	mitte.add_child(win)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	win.add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	var h := Label.new()
	h.text = "SpaceMouse: " + T.t("Eigene Belegung")
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_theme_font_override("font", UI.heading_font())
	h.add_theme_font_size_override("font_size", 18)
	kopf.add_child(h)
	var x := Button.new()
	x.text = "×"
	x.tooltip_text = T.t("Schliessen")
	x.custom_minimum_size = Vector2(44, 44)
	x.pressed.connect(close)
	kopf.add_child(x)
	_w["bel"] = HFlowContainer.new()
	v.add_child(_w["bel"])
	for b in sm.bel.BELEGUNGEN:
		var kn := Button.new()
		kn.toggle_mode = true
		kn.text = T.t(b[1])
		kn.set_meta("id", b[0])
		kn.custom_minimum_size.y = 40
		kn.pressed.connect(func():
			bel = b[0]
			fuellen())
		_w["bel"].add_child(kn)
	var rahmen := CenterContainer.new()
	v.add_child(rahmen)
	maus = Bild.new()
	maus.sm = sm
	maus.gross = true
	maus.angetippt.connect(waehle)
	rahmen.add_child(maus)
	_w["taste"] = Label.new()
	_w["taste"].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_w["taste"])
	_w["art"] = HBoxContainer.new()
	v.add_child(_w["art"])
	for a in ["kurz", "lang"]:
		var ka := Button.new()
		ka.toggle_mode = true
		ka.text = T.t(a)
		ka.set_meta("id", a)
		ka.custom_minimum_size = Vector2(80, 40)
		ka.pressed.connect(func():
			platz = platz.trim_suffix("_lang") + ("_lang" if a == "lang" else "")
			fuellen())
		_w["art"].add_child(ka)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	_w["sc"] = sc
	_w["liste"] = HFlowContainer.new()
	_w["liste"].size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(_w["liste"])
	var st := Button.new()
	st.text = T.t("Zurück auf Standard")
	st.custom_minimum_size.y = 40
	st.pressed.connect(func():
		sm.bel.zurueck_auf_standard(bel)
		fuellen())
	v.add_child(st)
	_w["standard"] = st
	get_viewport().size_changed.connect(_gross)
	_gross()
	fuellen()


func close() -> void:
	if offen():
		get_viewport().size_changed.disconnect(_gross)
		_layer.queue_free()
	win = null
	maus = null
	_w = {}


func _gross() -> void:
	var vs := get_viewport().get_visible_rect().size
	var b := minf(660.0, vs.x - 52.0)
	maus.setze_k(clampf(minf(b / Bild.GR.x, (vs.y - 330.0) / Bild.GR.y), 0.62, 1.4))
	_w["taste"].custom_minimum_size.x = b
	_w["sc"].custom_minimum_size = Vector2(b, clampf(vs.y - maus.custom_minimum_size.y - 300.0, 92.0, 190.0))


func waehle(taste: String) -> void:
	if not offen():
		return
	if platz.trim_suffix("_lang") != taste:
		platz = taste
	fuellen()


func setze(f: String) -> void:
	sm.bel.setze(bel, platz, f)
	fuellen()


func fuellen() -> void:
	if not offen():
		return
	for b in _w["bel"].get_children():
		b.set_pressed_no_signal(b.get_meta("id") == bel)
	var t := platz.trim_suffix("_lang")
	var fest := t in ["MENU", "ESC"]
	maus.bel = bel
	maus.gewaehlt = t
	maus.queue_redraw()
	var lang_da: bool = (t + "_lang") in sm.bel.PLAETZE
	_w["art"].visible = lang_da
	for b in _w["art"].get_children():
		b.set_pressed_no_signal((b.get_meta("id") == "lang") == platz.ends_with("_lang"))
	var s := T.t("Taste %s", [t]) + ": "
	if fest:
		s += T.t("Diese Taste ist fest.")
	else:
		var n: String = sm.bel.name_von(bel, sm.bel.funktion(bel, platz))
		s += (T.t("lang") + ": " if platz.ends_with("_lang") else "") + (n if n != "" else T.t("nichts"))
		if t in sm.HALTE:
			s += ". " + T.t("Das gilt für kurzes Drücken, Halten bleibt fest.")
	_w["taste"].text = s
	for c in _w["liste"].get_children():
		_w["liste"].remove_child(c)
		c.queue_free()
	_w["sc"].visible = true
	if fest:
		return
	var jetzt: String = sm.bel.funktion(bel, platz)
	for f in [["", "nichts"]] + sm.bel.FUNKTIONEN[bel]:
		var b := Button.new()
		b.toggle_mode = true
		b.text = T.t(f[1])
		b.set_meta("id", f[0])
		b.custom_minimum_size.y = 40
		b.set_pressed_no_signal(f[0] == jetzt)
		b.pressed.connect(setze.bind(f[0]))
		_w["liste"].add_child(b)
	_w["standard"].disabled = not sm.main.sm_tasten.has(bel)
