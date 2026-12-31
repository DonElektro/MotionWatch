extends Node
## Schalter «Tablet» (Nr. sim-64 und sim-65): der Simulator lässt sich mit dem Finger bedienen. Aus = alles genau wie bisher.
##   * Alles 1.5-mal so gross (content_scale_factor), auf kleinen Bildschirmen etwas weniger, damit die Fenster Platz haben (mass()).
##   * Zeilen, Knöpfe, Regler und Felder in Listen höher (ZEILE), der Balken breiter (ui_style.gd scroll_box, UI.tablet).
##   * Wischen: jede Liste lässt sich am Inhalt schieben, auch über Knöpfen und Reglern. Der Druck wird zuerst zurückgehalten: Geht der Finger
##     nach oben oder unten, rollt die Liste und nichts wird gedrückt; sonst bekommt ihn das Feld darunter. Godot kann das unter Linux nicht
##     selbst (is_touchscreen_available() ist dort immer falsch).
##   * Finger-Tasten im Spiel (Nr. sim-83): UI.finger() (ui_style.gd) sagt mit dem Schalter Ja. Ein Controller oder die SpaceMouse blendet sie
##     aus (_wer_lenkt), der nächste Tipp bringt sie zurück.
##   * Ansicht «Tablet-PC» von selbst (handy.gd wanted()), die eigene Wahl dort bleibt gemerkt und gilt danach wieder.
## Der Schalter: Zeile zuoberst im Bedienfeld (knopf_bauen), gemerkt als main.tablet_an.

const UI = preload("res://scripts/ui_style.gd")
const T = preload("res://scripts/i18n.gd")
const GROSS := 1.5
const MIND := Vector2(800, 440)          # so viele Punkte bleiben mindestens
const ZEILE := 60.0
const WEG := 12.0                        # so weit darf ein Tippen zittern
const HALTEN := 0.5                      # so lange ruhig gehalten = drücken (z. B. Regler, Pfeile)

var main
var knopf: Button
var _art := ""                           # «» | wartet | rollt | durch
var _druck: InputEventMouseButton
var _start := Vector2.ZERO
var _t := 0.0
var _balken: ScrollBar
var _von := 0.0
var _tempo := 0.0
var _achse := 1                          # 0 = seitlich, 1 = hoch und runter
var _selbst := false
var _neu: Array = []
var _gestellt := false                   # der Massstab des Fensters ist von hier


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	UI.tablet = main.tablet_an
	get_tree().root.size_changed.connect(_massstab)
	get_tree().node_added.connect(_dazu)
	_massstab()


func _exit_tree() -> void:
	UI.tablet = false
	UI.pad_vorn = false
	if _gestellt:
		get_tree().root.content_scale_factor = 1.0


# ---- der Schalter ------------------------------------------------------------------------------------------------------------
func knopf_bauen(box: Control) -> void:
	knopf = Button.new()
	knopf.name = "tablet"
	knopf.focus_mode = Control.FOCUS_NONE
	knopf.tooltip_text = T.t("Für den Finger: grössere Schrift und Zeilen, breiter Balken, Listen durch Wischen schieben.")
	knopf.pressed.connect(func(): setzen(not main.tablet_an))
	box.add_child(knopf)
	main.top_cards.append(knopf)
	_malen()


func setzen(an: bool) -> void:
	if an == main.tablet_an:
		return
	_loslassen()
	main.tablet_an = an
	UI.tablet = an
	UI.pad_vorn = false
	_tipp_t = main.now()
	main._settings_dirty = true
	_massstab()
	main.set_stil(main.ui_stil)                          # Balken und Kopfzeilen neu (ruft auch zeilen())
	if an and main.handy != null and main.handy.on:
		main.handy._set_on(false)
		main.show_panel(true)


func _malen() -> void:
	if knopf == null:
		return
	knopf.text = T.t("Tablet") + " · " + (T.t("Ein") if main.tablet_an else T.t("Aus"))
	knopf.custom_minimum_size.y = ZEILE if main.tablet_an else 44.0
	for st in ["normal", "hover", "pressed"]:
		if main.tablet_an:
			knopf.add_theme_stylebox_override(st, UI.box(UI.ACC.darkened(0.25), UI.ACC, 10, 8, 1))
		else:
			knopf.remove_theme_stylebox_override(st)
	for c in ["font_color", "font_hover_color", "font_pressed_color"]:
		if main.tablet_an:
			knopf.add_theme_color_override(c, Color.WHITE)
		else:
			knopf.remove_theme_color_override(c)


# ---- Grösse ------------------------------------------------------------------------------------------------------------------
func mass(punkte: Vector2) -> float:
	"""um so viel grösser, wenn ohne Schalter so viele Punkte da sind"""
	if not main.tablet_an:
		return 1.0
	return clampf(minf(punkte.x / MIND.x, punkte.y / MIND.y), 1.0, GROSS)


func _massstab() -> void:
	if main.get("web_demo") != null or OS.has_feature("web"):
		return                                              # im Browser rechnet web_demo.gd _rescale()
	var w := get_tree().root
	if main.tablet_an:
		w.content_scale_factor = mass(Vector2(w.size))
		_gestellt = true
	elif _gestellt:                                         # nie eingeschaltet: nichts anfassen
		w.content_scale_factor = 1.0
		_gestellt = false


func zurueck() -> void:
	"""genau die Höhen von vorher: vor jedem Wechsel des Stils (main.gd set_stil), sonst merkt sich «Kacheln» die grossen"""
	for n in get_tree().get_nodes_in_group("tablet_hoch"):
		n.custom_minimum_size.y = n.get_meta("t_alt")
		n.remove_meta("t_alt")
		n.remove_from_group("tablet_hoch")


func zeilen() -> void:
	"""alles zum Tippen in Listen höher"""
	_malen()
	if main.tablet_an:
		for n in preload("res://scripts/kacheln.gd").alle(get_tree().root):
			if n is Control:
				_hoch(n)


func _hoch(n: Control) -> void:
	if n == knopf or not (n is BaseButton or n is HSlider or n is LineEdit) or not _in_liste(n):
		return
	if n.custom_minimum_size.y >= ZEILE:
		return
	if not n.has_meta("t_alt"):
		n.set_meta("t_alt", n.custom_minimum_size.y)
		n.add_to_group("tablet_hoch")
	n.custom_minimum_size.y = ZEILE


func _in_liste(n: Node) -> bool:
	n = n.get_parent()
	while n != null:
		if n is ScrollContainer:
			return true
		n = n.get_parent()
	return false


func _dazu(n: Node) -> void:
	"""ein Fenster baut seine Liste neu"""
	if main.tablet_an and (n is BaseButton or n is HSlider or n is LineEdit):
		if _neu.is_empty():
			_neue.call_deferred()
		_neu.append(weakref(n))


func _neue() -> void:
	var l := _neu
	_neu = []
	for w in l:
		var n = w.get_ref()
		if n != null and n.is_inside_tree():
			_hoch(n)


# ---- Wischen -----------------------------------------------------------------------------------------------------------------
var _tipp_t := 0.0                       # der letzte Tipp (main.now())
var _maus_war := false
var _sm_t := -100.0                      # SpaceMouse: die letzte Bewegung, die schon gezählt ist


func _wer_lenkt() -> void:
	"""Controller oder SpaceMouse nach dem letzten Tipp benutzt: die Finger-Tasten gehen weg"""
	if not main.tablet_an:
		return
	var maus := Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	if maus and not _maus_war:                             # (localplay.gd nimmt sich die Maus schon vor _input() hier)
		UI.pad_vorn = false
		_tipp_t = main.now()
	_maus_war = maus
	if UI.pad_vorn:
		return
	var sm = main.get("spacemouse")
	var bewegt := false
	if sm != null:
		bewegt = sm._bewegt_t > _sm_t or int(sm._b) != 0
		_sm_t = sm._bewegt_t
	if bewegt or (main.padmap != null and float(main.padmap.last_use) > _tipp_t):
		UI.pad_vorn = true


func _input(ev: InputEvent) -> void:
	if main.tablet_an and not _selbst and ((ev is InputEventMouseButton and ev.pressed) or (ev is InputEventScreenTouch and ev.pressed)):
		UI.pad_vorn = false
		_tipp_t = main.now()
	if not main.tablet_an or _selbst or not (ev is InputEventMouse):
		return
	if ev is InputEventMouseButton:
		if ev.button_index != MOUSE_BUTTON_LEFT:
			return
		if ev.pressed:
			_loslassen()
			_tempo = 0.0
			if not _suchen(ev.position):                      # keine Liste: weiter wie immer (neu geschickt, _suchen() hat diesen Druck verbraucht)
				_art = ""
				_weiter(ev.duplicate())
				get_viewport().set_input_as_handled()
				return
			_art = "wartet"
			_druck = ev.duplicate()
			_start = ev.position
			_t = 0.0
			get_viewport().set_input_as_handled()
		elif _art == "wartet":
			_loslassen()
			_weiter(ev.duplicate())
			_art = ""
			get_viewport().set_input_as_handled()
		elif _art == "rollt":
			_art = ""
			get_viewport().set_input_as_handled()
		else:
			_art = ""
	elif ev is InputEventMouseMotion and _art in ["wartet", "rollt"]:
		var weg: Vector2 = ev.position - _start
		if _art == "wartet":
			if weg.length() < WEG:
				get_viewport().set_input_as_handled()
				return
			var a := 1 if absf(weg.y) >= absf(weg.x) else 0
			if a != _achse or not is_instance_valid(_balken):
				_loslassen()                                   # seitlich: ein Regler
				return
			_art = "rollt"
			_von = _balken.value
			_start = ev.position
			weg = Vector2.ZERO
		if is_instance_valid(_balken):
			_balken.value = _von - weg[_achse]
			_tempo = lerpf(_tempo, -ev.velocity[_achse], 0.4)
		get_viewport().set_input_as_handled()


func _loslassen() -> void:
	"""der zurückgehaltene Druck geht an das, was darunter liegt"""
	if _art == "wartet":
		_art = "durch"
		_weiter(_druck)


func _weiter(ev: InputEvent) -> void:
	_selbst = true
	get_viewport().push_input(ev, true)
	_selbst = false


func _process(dt: float) -> void:
	_wer_lenkt()
	if _art == "wartet":
		_t += dt
		if _t > HALTEN:
			_loslassen()
	elif _art == "" and absf(_tempo) > 30.0 and is_instance_valid(_balken):
		_balken.value += _tempo * dt                          # nachlaufen
		_tempo *= pow(0.02, dt)
	elif _art != "rollt":
		_tempo = 0.0


func _suchen(p: Vector2) -> bool:
	"""die Liste unter dem Finger, die sich schieben lässt (nicht am Balken selbst)"""
	var m := InputEventMouseMotion.new()                     # ein Finger kommt ohne Bewegung: Godot soll zuerst wissen, was darunter liegt
	m.position = p
	m.global_position = p
	_weiter(m)
	var c: Node = get_viewport().gui_get_hovered_control()
	if c == null or c is ScrollBar:
		return false
	while c != null:
		for a in [1, 0]:
			var f: String = ["get_h_scroll_bar", "get_v_scroll_bar"][a]
			if c.has_method(f) and not (a == 0 and c is TextEdit):
				var b := c.call(f) as ScrollBar
				if b != null and b.visible and b.max_value - b.page > 1.0:
					_balken = b
					_achse = a
					return true
		c = c.get_parent()
	return false
