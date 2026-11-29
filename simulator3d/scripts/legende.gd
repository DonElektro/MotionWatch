extends Control
## Controller-Legende verschiebbar und ausblendbar (Besitzer 29.11.2026, 19:00): die Anzeige des Controllers (padhud.gd: Chips
## und Mini-Karte) und das Feld oben beim Erkunden (explore.gd: Infozeile mit der Hilfe) werden in den Spielen sonst von
## anderen Menüs verdeckt. Dieser kleine Griff (sechs Punkte = ziehen, ✕ = ausblenden; ausgeblendet ein Knopf «Legende»)
## hängt an der Legende. Ort und «aus» merkt main.legende_ort pro Modus (erkunden | mover | kapitel | spiel | fenster),
## gespeichert mit den Einstellungen; main.legende_an = Einstellung «Controller-Legende zeigen» (aus = nirgends, auch kein
## Knopf). Nichts entfernt: ab Werk an, am bisherigen Ort.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

var main
var art := "padhud"                  # padhud | erkunden: wessen Legende (zwei Orte pro Modus)
var _drag := false
var _drag_von := Vector2.ZERO
var _o_von := Vector2.ZERO
var _x: Button
var _wieder: Button


static func modus(m, art_: String) -> String:
	"""der Modus für den gemerkten Ort"""
	if m == null:
		return art_ + ":fenster"
	var md := "fenster"
	if m.get("kit") != null and bool(m.kit.get("running")):
		md = "kapitel"
	elif m.get("localplay") != null and bool(m.localplay.get("active")):
		md = "spiel"
	elif m.get("explore") != null and bool(m.explore.get("on")):
		md = "erkunden" if m.explore.person_on() else "mover"
	return art_ + ":" + md


static func eintrag(m, art_: String) -> Dictionary:
	var d = m.get("legende_ort")
	if typeof(d) != TYPE_DICTIONARY:
		return {}
	return d.get(modus(m, art_), {})


static func versatz(m, art_: String) -> Vector2:
	var e := eintrag(m, art_)
	return Vector2(float(e.get("x", 0.0)), float(e.get("y", 0.0)))


static func an(m, art_: String) -> bool:
	"""soll die Legende gezeigt werden (Einstellung an und in diesem Modus nicht mit ✕ ausgeblendet)?"""
	return bool(m.get("legende_an") if m.get("legende_an") != null else true) and not bool(eintrag(m, art_).get("aus", false))


static func setzen(m, art_: String, werte: Dictionary) -> void:
	var d = m.get("legende_ort")
	if typeof(d) != TYPE_DICTIONARY:
		d = {}
	var k := modus(m, art_)
	var e: Dictionary = (d.get(k, {}) as Dictionary).duplicate()
	e.merge(werte, true)
	d[k] = e
	m.legende_ort = d
	m._settings_dirty = true


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	custom_minimum_size = Vector2(22, 20)
	size = Vector2(22, 20)
	tooltip_text = T.t("Legende verschieben (ziehen)")
	_x = Button.new()
	_x.text = "✕"
	_x.flat = true
	_x.focus_mode = Control.FOCUS_NONE
	_x.add_theme_font_size_override("font_size", 12)
	_x.tooltip_text = T.t("Legende ausblenden (Knopf «Legende» = wieder zeigen)")
	_x.position = Vector2(22, -4)
	_x.size = Vector2(22, 22)
	_x.pressed.connect(func(): setzen(main, art, {"aus": true}))
	add_child(_x)
	_wieder = Button.new()
	_wieder.text = T.t("Legende")
	_wieder.focus_mode = Control.FOCUS_NONE
	_wieder.add_theme_font_size_override("font_size", 12)
	_wieder.tooltip_text = T.t("Controller-Legende wieder zeigen")
	_wieder.pressed.connect(func(): setzen(main, art, {"aus": false}))
	_wieder.visible = false
	add_child(_wieder)


func zustand(sichtbar: bool) -> void:
	"""vom Besitzer der Legende jedes Bild: sichtbar = die Legende wäre jetzt zu sehen (Controller benutzt, Feld offen)"""
	var ein: bool = bool(main.get("legende_an") if main.get("legende_an") != null else true)
	var aus := bool(eintrag(main, art).get("aus", false))
	visible = sichtbar and ein
	_x.visible = not aus
	_wieder.visible = aus
	mouse_filter = Control.MOUSE_FILTER_IGNORE if aus else Control.MOUSE_FILTER_STOP
	if aus:
		_wieder.position = Vector2(0, 0)
	queue_redraw()


func _draw() -> void:
	if not _x.visible:
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.05, 0.08, 0.75))
	for i in range(3):
		for j in range(2):
			draw_circle(Vector2(7 + j * 8, 4 + i * 6), 1.6, Color(1, 1, 1, 0.85))


func _gui_input(ev: InputEvent) -> void:
	var p := Vector2.ZERO
	if ev is InputEventMouseButton and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_drag = ev.pressed
		_drag_von = get_global_mouse_position()
		_o_von = versatz(main, art)
		accept_event()
	elif ev is InputEventScreenTouch:
		_drag = ev.pressed
		_drag_von = (ev as InputEventScreenTouch).position
		_o_von = versatz(main, art)
		accept_event()
	elif ev is InputEventMouseMotion and _drag:
		p = get_global_mouse_position()
		ziehen(p - _drag_von)
		accept_event()
	elif ev is InputEventScreenDrag and _drag:
		p = (ev as InputEventScreenDrag).position
		ziehen(p - _drag_von)
		accept_event()


func ziehen(d: Vector2) -> void:
	"""um d (Bildschirm-Pixel) gegenüber dem Beginn verschieben; nie ganz aus dem Bild"""
	var vs: Vector2 = get_viewport_rect().size
	var o := _o_von + d
	o.x = clampf(o.x, -vs.x * 0.9, vs.x * 0.9)
	o.y = clampf(o.y, -vs.y * 0.9, vs.y * 0.9)
	setzen(main, art, {"x": snappedf(o.x, 1.0), "y": snappedf(o.y, 1.0)})
