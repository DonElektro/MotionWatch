extends Control
## 3D-3.55: «Erkunden» - drive the rover (the mover) through the world and look around, to try out and develop the
## simulation. Works with the keyboard (W A S D or the arrows, Shift = faster), the mouse (green stick, right button
## drag = look round, wheel = distance), touch (green stick) and a game controller, also by Bluetooth.
## 3D-4.13: the controller follows the ONE mapping of padmap.gd (right stick = drive, R1 + right stick = look round,
## left stick = the head of MoveEye, R3 = view, Select = live picture, Start held = end); here only the device symbol.
## A symbol at the top shows what steers right now: mouse, touch, controller or keyboard.
## Entwicklertool 1 (devtool.gd, 31.10.2026): «Flugkamera» (fly) - the free camera flies through everything (walls, ground,
## no collision): W A S D / Q E (Shift × 3), right mouse button = look round, wheel or + / − = speed; controller: right
## stick = fly, left stick = look round (the head of MoveEye stays still meanwhile), R2 / L2 = up / down, ✚ ↑↓ = speed,
## Start held = back. Esc or «Zurück» = the normal view again. Exploring and flying exclude each other.
## Besitzer 13.11.2026: «🚶 Person» / «🚜 Mover» - als Person gehen statt fahren (explore_person.gd, Knopf in der Leiste oben,
## Taste U, Controller Select 1 s halten), und das Tempo des Movers wählbar 1,8 / 3 / 5 / 7,5 / 10 m/s (Knopf «Tempo» oben,
## Bedienfeld Mover › «Tempo beim Erkunden», main.ex_speed - bleibt gespeichert). Shift (schnell) = × 2,2 auf das gewählte
## Tempo, aber nie mehr als 10 m/s; folgt MoveEye gerade etwas (main.mw_following), höchstens 5 m/s (der Kopf kommt sonst
## nicht mit). Schnell fahren rechnet main._drive in Schritten von höchstens 0,2 m (kein Durchfahren von Wänden), das Drehen
## bleibt so schnell wie bisher. Messungen, Prüfstand, Testläufe und die Patrouille brauchen den Mover nicht oder setzen ihr
## eigenes Tempo (patrol.gd) - main.mover_max (MoveEye fährt) wird hier nicht mehr verändert.
## Besitzer 21.11.2026 «Frei erkunden mit eigener Figur» (Etappe 1): die Person ist jetzt die Figur aus Grossvater Kapitel 2
## (explore_person.gd: Haltungen C / X / Z, springen, klettern, waten, schwimmen, Schnelllauf bis 40 m/s, drei Ansichten);
## frei_erkunden() startet Erkunden gleich als Figur (Menüpunkt «🥾 Frei erkunden»). Als Figur: C = Haltung (der Beobachter
## bleibt beim Mover auf C), der Knopf «Tempo» stellt das Rennen der Figur (1,8 … 40 m/s, nur mit «Schnelllauf» im Entwickler-Bereich).

const Pads = preload("res://scripts/pads.gd")   # die eine Controller-Liste, ohne SpaceMouse
const SmSpiel = preload("res://scripts/spacemouse_spiel.gd")   # Hinweise mit den Tasten der SpaceMouse (Nr. sim-76)
const T = preload("res://scripts/i18n.gd")
const Person = preload("res://scripts/explore_person.gd")
const Sym = preload("res://scripts/symbole.gd")
const SPEEDS := [1.8, 3.0, 5.0, 7.5, 10.0]   # m/s: Tempo des Movers beim Erkunden (Besitzer 13.11.2026)
const V_MAX := 10.0                   # m/s: mehr nie, auch nicht mit Shift
const V_FOLLOW := 5.0                 # m/s: höchstens so schnell, solange MoveEye etwas folgt

var main
var on := false
var view := "chase"                   # chase: behind the rover · driver: from the rover · top: from above
var device := "keyboard"              # keyboard | mouse | touch | pad
var orbit := 0.0                      # looking round (rad) around the rover
var pitch := 0.5                     # how steep from above (rad)
var dist := 6.0                       # distance of the view behind the rover (m)
var speed := 1.8                      # top speed while exploring (m/s) = main.ex_speed (kept between sessions)
var person                            # explore_person.gd: als Person gehen (Besitzer 13.11.2026)
var _btn_person: Button
var _pad_rechts := false               # 29.11.2026: ✚ → / L3 gehalten (Hund: Festbeissen, Trick-Rad, Person ⇄ Hund)
var _pad_l3 := false
var _btn_speed: Button
var _btn_figur: Button                # 21.11.2026 Etappe 2: «🎨 Figur» - the window «Figur gestalten» (erkunden_gestalten.gd)
var _btn_tasten: Button               # 29.11.2026: «Belegung …» - Tasten und Controller frei wählen (erkunden_tasten.gd)
var _leg_an_vorher = null             # the last state of the legend (only a change shows the help again)
var _griff = null                     # 29.11.2026: legende.gd - verschieben, die Hilfe ausblenden («Legende» = wieder)
var _btn_sig := ""
var turbo := false
var _saved := {}
var _info: Label
var _dev_t := 0.0
var auto_top := false                # 3D-3.56: something stands between the rover and the view: from above for now
var _blk_t := 0.0                     # blocked since … / free since …
var _free_t := 0.0
var info_hidden := false              # 3D-3.61: the info at the top hidden (tool bar «Info»)
var invite: Control = null           # 3D-3.60: «Mitspieler einladen»: QR code + address, players move freely (game mode «free»)
var _inv_qr: TextureRect
var _inv_lbl: Label
var _inv_for := ""
var rp_ax: Array = []                 # 3D-3.59: the controller at the browser (standard mapping): axes, buttons, when, its name
var rp_bt: Array = []
var rp_t := -100.0
var rp_name := ""
var test_drive := Vector2.ZERO        # for tests (control «explore» drive)
var test_until := 0.0
var fly := false                      # Entwicklertool 1: the free fly camera (devtool.gd)
var fly_speed := 8.0                  # m/s (devtool.gd SPEEDS; Shift = × 3)
var _fly_back: Button = null
const FLY_SPEEDS := [1.0, 3.0, 8.0, 20.0, 60.0]
const VIEWS := ["chase", "driver", "top"]
const VIEW_NAMES := {"chase": "hinterher", "driver": "Fahrersicht", "top": "von oben"}
const VIEW_NAMES_P := {"chase": "hinterher", "driver": "Ich-Sicht", "top": "von oben"}   # als Person
const DEAD := 0.18                    # dead zone of the sticks
const LINKS_FREI := 64.0              # px: the round buttons at the left edge of the phone (map, keys, camera) stay free


func _ready() -> void:
	set_anchors_preset(Control.PRESET_CENTER_TOP)
	custom_minimum_size = Vector2(640, 98)
	size = custom_minimum_size
	offset_left = -320
	offset_right = 320
	offset_top = 44                                       # under the CPU line at the top
	offset_bottom = 142
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_info = Label.new()
	_info.position = Vector2(62, 6)
	_info.size = Vector2(570, 52)
	_info.add_theme_font_size_override("font_size", 13)
	_info.add_theme_color_override("font_color", Color(1, 1, 1))
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_info.clip_text = true                               # 29.11.2026: nie über die Knöpfe darunter (lange Controller-Hilfe)
	_info.max_lines_visible = 2
	_info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_info)
	_griff = preload("res://scripts/legende.gd").new()     # 29.11.2026: das Feld verschieben / die Hilfe ausblenden (pro Modus)
	_griff.main = main
	_griff.art = "erkunden"
	_griff.position = Vector2(612, 4)
	add_child(_griff)
	visible = false
	invite = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.07, 0.09, 0.85)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(10)
	invite.add_theme_stylebox_override("panel", sb)
	var vb := VBoxContainer.new()
	invite.add_child(vb)
	_inv_lbl = Label.new()
	_inv_lbl.add_theme_font_size_override("font_size", 13)
	_inv_lbl.custom_minimum_size = Vector2(190, 0)
	_inv_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	vb.add_child(_inv_lbl)
	_inv_qr = TextureRect.new()
	_inv_qr.custom_minimum_size = Vector2(170, 170)
	_inv_qr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_inv_qr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_inv_qr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	vb.add_child(_inv_qr)
	invite.visible = false
	invite.mouse_filter = Control.MOUSE_FILTER_IGNORE
	invite.set_anchors_preset(Control.PRESET_TOP_LEFT)
	invite.position = Vector2(14, 236)                     # under the small map, above the view buttons
	call_deferred("_add_invite")
	_fly_back = Button.new()
	_fly_back.text = T.t("Zurück (Esc)")
	_fly_back.position = Vector2(520, 14)
	_fly_back.size = Vector2(110, 34)
	_fly_back.focus_mode = Control.FOCUS_NONE
	_fly_back.visible = false
	_fly_back.pressed.connect(func(): set_fly(false))
	add_child(_fly_back)
	person = Person.new()                                # «🚶 Person» / «🚜 Mover»
	person.ex = self
	person.main = main
	add_child(person)
	_btn_person = Button.new()
	_btn_person.position = Vector2(62, 60)
	_btn_person.size = Vector2(170, 32)
	_btn_person.focus_mode = Control.FOCUS_NONE
	_btn_person.pressed.connect(func(): set_person(not person_on()))
	add_child(_btn_person)
	_btn_speed = Button.new()
	_btn_speed.position = Vector2(242, 60)
	_btn_speed.size = Vector2(190, 32)
	_btn_speed.focus_mode = Control.FOCUS_NONE
	_btn_speed.pressed.connect(func():
		if person_on():
			person.tempo_stufe(1, true)
			_paint_btns()
		else:
			speed_step(1, true))
	_btn_speed.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT:
			if person_on():
				person.tempo_stufe(-1, false)
				_paint_btns()
			else:
				speed_step(-1, false))
	add_child(_btn_speed)
	_btn_figur = Button.new()
	_btn_figur.position = Vector2(442, 60)
	_btn_figur.size = Vector2(92, 32)
	_btn_figur.focus_mode = Control.FOCUS_NONE
	_btn_figur.pressed.connect(func(): figur_gestalten(not person.gestalten.offen))
	add_child(_btn_figur)
	_btn_tasten = Button.new()
	_btn_tasten.name = "belegung"
	_btn_tasten.position = Vector2(540, 60)
	_btn_tasten.size = Vector2(96, 32)
	_btn_tasten.focus_mode = Control.FOCUS_NONE
	_btn_tasten.clip_text = true
	_btn_tasten.pressed.connect(func(): if person_on(): person.tasten.belegung(not person.tasten.fenster_offen()))
	add_child(_btn_tasten)
	for b in [_btn_person, _btn_speed, _btn_figur, _btn_tasten]:
		b.clip_text = true                               # 29.11.2026: ein langer Text («Rennen: 10 m/s ›») macht den Knopf nicht breiter
		b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_paint_btns()
	var k6 = preload("res://scripts/k6_frei.gd").new()      # Kapitel 6: the hidden valley, only through the crystal cleft
	k6.name = "k6_frei"
	k6.main = main
	add_child(k6)
	var hl = preload("res://scripts/hoehle_labor.gd").new()  # 20.12.2026: die geheime Höhle mit Roboter-Labor (nur wer hinläuft)
	hl.name = "hoehle_labor"
	hl.main = main
	add_child(hl)


func _add_invite() -> void:
	get_parent().add_child(invite)


# ---- «🚶 Person» / «🚜 Mover» and the speed of the mover (Besitzer 13.11.2026) ----------------------------------------------
func person_on() -> bool:
	return on and person != null and bool(person.active)


func pause_umschalten() -> void:
	"""Start am Controller, MENU und ESC der SpaceMouse (padmap.gd erkunden_pause): die Pause beim Gamen (erkunden_pause.gd)"""
	if main.horror != null and bool(main.horror.running):
		main.horror.pause_umschalten()                       # (zu Fuss im Hospiz: dort gilt seine Pause)
	else:
		person.pause.umschalten()


func person_ok() -> bool:
	"""may the button be shown (no measurement, no game round …)?"""
	return Person.why_not(main) == ""


func set_person(v: bool) -> void:
	"""walk as a person (true) or drive the mover (false); exploring starts by itself"""
	if v:
		var why := Person.why_not(main)
		if why != "":
			main.start_info = T.t("Als Person gehen geht gerade nicht: %s") % T.t(why)
			return
		if not on:
			set_on(true)
		if fly or not on:
			return
	if person == null or v == bool(person.active):
		_paint_btns()
		return
	person.set_active(v)
	orbit = 0.0
	auto_top = false
	main.start_info = T.t("Du gehst jetzt als Person – der Mover mit MoveEye bleibt stehen") if v \
			else T.t("Zurück im Mover – die Person bleibt stehen, wo sie ist")
	_paint_btns()
	queue_redraw()


func figur_gestalten(v: bool) -> void:
	"""the window «Figur gestalten» (as the figure only)"""
	if person == null or person.gestalten == null:
		return
	if v and not person_on():
		set_person(true)
	person.gestalten.zeigen(v and person_on())


func frei_erkunden() -> bool:
	"""«🥾 Frei erkunden» (Besitzer 21.11.2026): Erkunden an und gleich als Figur, in der Welt, die gerade geladen ist"""
	var why := Person.why_not(main)
	if why != "":
		main.start_info = T.t("Frei erkunden geht gerade nicht: %s") % T.t(why)
		return false
	if fly:
		set_fly(false)
	if not on:
		set_on(true)
	set_person(true)
	if person_on():
		main.start_info = T.t("Frei erkunden: W A S D gehen · C Haltung · X sitzen · Z hinlegen · Leertaste springen · V Ansicht · U Mover")
		if person.extras != null and person.extras.am_ort_beginnen(person.extras.ort()):   # Etappe 4: where it stopped last time
			main.start_info = T.t("Weiter am gemerkten Ort")
	return person_on()


func hell_beginnen(ab := "") -> bool:
	"""sim-40: die Knöpfe «Frei erkunden» («»), «Weiter am gemerkten Ort» («ort») und die Startpunkte: es ist 12:00 Uhr.
	Spiele rufen frei_erkunden() direkt - dort bleibt ihre Zeit"""
	if Person.why_not(main) == "" and (ab == "" or ab != "ort" and person.extras.startpunkte().has(ab) or ab == "ort" and not person.extras.ort().is_empty()):
		main.mittag()
	return frei_ab(ab) if ab != "" else frei_erkunden()


func startpunkt_melden(id: String, name: String, scene: String, w: Vector3, heading := 0.0) -> void:
	"""Etappe 4, for other games (Grossvater K1: the ridge at sunrise, once the story is finished):
	main.explore.startpunkt_melden("grossvater_grat", T.t("Grat beim Sonnenaufgang"), "bergtal", welt_pos, heading)
	- kept in the settings, «Spielen» shows it under «Frei erkunden»"""
	person.extras.startpunkt_melden(id, name, scene, w, heading)


func frei_ab(id: String) -> bool:
	"""Etappe 4: «Frei erkunden» from a remembered place («ort») or a start point of another game - loads its world"""
	var o: Dictionary = person.extras.ort() if id == "ort" else person.extras.startpunkte().get(id, {})
	if o.is_empty():
		return false
	if str(main.scene) != str(o["scene"]):
		if on:
			set_on(false)
		main.set_scene(str(o["scene"]))
	if not frei_erkunden():
		return false
	person.place(Vector3(float(o["x"]), 0, float(o["z"])))
	person.figur.setzen(person.figur.pos(), float(o.get("h", 0.0)))
	person.regie.hinter_figur()
	return true


func set_speed(v: float) -> void:
	main.ex_speed = clampf(v, 0.5, V_MAX)
	speed = main.ex_speed
	main._settings_dirty = true
	_paint_btns()


func speed_step(dir: int, wrap := false) -> void:
	var i := 0
	for k in SPEEDS.size():
		if absf(float(SPEEDS[k]) - float(main.ex_speed)) < absf(float(SPEEDS[i]) - float(main.ex_speed)):
			i = k
	i += dir
	if wrap:
		i = posmod(i, SPEEDS.size())
	set_speed(float(SPEEDS[clampi(i, 0, SPEEDS.size() - 1)]))
	main.start_info = T.t("Tempo des Movers: %s m/s") % _num(float(main.ex_speed))


func drive_speed() -> float:
	"""the top speed of the mover while exploring (main._drive): the chosen speed, Shift × 2.2, never above 10 m/s,
	at most 5 m/s while MoveEye follows something (its head would lose it)"""
	var v := float(main.ex_speed) * (2.2 if turbo else 1.0)
	v = minf(v, V_MAX)
	if main.mw_following():
		v = minf(v, V_FOLLOW)
	return v


static func _num(v: float) -> String:
	return str(snappedf(v, 0.1)).trim_suffix(".0")


func _paint_btns() -> void:
	if _btn_person == null:
		return
	var show := on and not fly and person_ok()
	var sig := "%s|%s|%s|%s|%s|%s" % [show, person_on(), main.ex_speed, T.version, main.ex_ptempo, main.ex_schnell]
	if _btn_figur != null:
		_btn_figur.visible = on and not fly and person_on()
		_btn_figur.text = T.t("Figur") + " ›"              # (no emoji: the symbol font of the phone may lack it)
		_btn_figur.tooltip_text = T.t("I · Figur gestalten: Aussehen, Ausrüstung, Begleiter, MoveEye")
	if _btn_tasten != null:
		_btn_tasten.visible = on and not fly and person_on()
		_btn_tasten.text = T.t("Belegung …")
		_btn_tasten.tooltip_text = T.t("Tasten und Controller beim Erkunden frei belegen (Profile, Standard wiederherstellen)")
	if sig == _btn_sig:
		return
	_btn_sig = sig
	_btn_person.visible = show
	_btn_speed.visible = on and not fly and (not person_on() or Person.schnell_an(main))
	_btn_person.icon = null
	_btn_person.text = ("🚜 " + T.t("Mover")) if person_on() else ("🚶 " + T.t("Person"))
	_btn_person.tooltip_text = T.t("U · zurück in den Mover (MoveEye fährt mit)") if person_on() else T.t("U · als Person gehen (der Mover bleibt stehen)")
	Sym.deco_button(_btn_person)
	if person_on():                                       # 21.11.2026: the fast run of the figure (only with «Schnelllauf» on)
		_btn_speed.text = T.t("Rennen: %s m/s ›") % _num(float(main.ex_ptempo))
		_btn_speed.tooltip_text = T.t("Klick: schneller rennen (1,8 / 3 / 5 / 10 / 15 / 20 / 30 / 40 m/s) · Rechtsklick: langsamer · Shift = rennen · Schnelllauf zum Testen (Entwickler-Bereich)")
		return
	_btn_speed.text = T.t("Tempo: %s m/s ›") % _num(float(main.ex_speed))
	_btn_speed.tooltip_text = T.t("Klick: schneller (1,8 / 3 / 5 / 7,5 / 10 m/s) · Rechtsklick: langsamer · Shift fährt × 2,2, höchstens 10 m/s")


func set_invite(v: bool) -> void:
	"""players with their phone move freely in the world (walk, run, crouch, crawl) - to test the detection"""
	var g = main.game
	if g == null:
		return
	if v:
		if main.game_mode != "free":                     # 3D-3.88: say it instead of switching silently
			main.start_info = "Spielart auf «Zonen-Check» gestellt (Mitspieler einladen)"
		main.gamewiz.apply_preset("free")                # 3D-4.x: the preset of the wizard (no crystals, events, bots …)
	invite.visible = v
	_inv_for = ""


func set_fly(v: bool) -> void:
	"""Entwicklertool 1: the free fly camera on / off (the view stays where it is when it ends)"""
	if v == fly:
		return
	if v and on:
		set_on(false)                                    # exploring and flying exclude each other
	fly = v
	if fly:
		if main.spectate:
			main.spectate_stop()
		if main.fly_tw != null:
			main.fly_tw.kill()
		main.follow = false
		main.set_view(0)
		main.start_info = T.t("Flugkamera an – Esc oder «Zurück» = normale Ansicht")
	else:
		main.start_info = T.t("Flugkamera aus – normale Ansicht")
	_fly_back.visible = fly
	_info.size = Vector2(450 if fly else 570, 52)
	visible = fly or on
	queue_redraw()


func fly_step(dir: int) -> void:
	var i := 0
	for k in FLY_SPEEDS.size():
		if absf(float(FLY_SPEEDS[k]) - fly_speed) < absf(float(FLY_SPEEDS[i]) - fly_speed):
			i = k
	fly_speed = float(FLY_SPEEDS[clampi(i + dir, 0, FLY_SPEEDS.size() - 1)])


func _fly_input(ev: InputEvent) -> void:
	"""the keys and the mouse of the fly camera (W A S D Q E are read in _fly_tick)"""
	if ev is InputEventKey and ev.pressed and not ev.echo and not main.typing():
		_set_device("keyboard")
		match ev.keycode:
			KEY_ESCAPE:
				set_fly(false)
				get_viewport().set_input_as_handled()
			KEY_PLUS, KEY_KP_ADD, KEY_EQUAL:
				fly_step(1)
				get_viewport().set_input_as_handled()
			KEY_MINUS, KEY_KP_SUBTRACT:
				fly_step(-1)
				get_viewport().set_input_as_handled()
	elif ev is InputEventMouseButton and ev.pressed:
		if main._over_hud(ev.position):
			return
		_set_device("mouse")
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			fly_step(1)
			get_viewport().set_input_as_handled()
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			fly_step(-1)
			get_viewport().set_input_as_handled()
		elif ev.button_index == MOUSE_BUTTON_RIGHT:
			get_viewport().set_input_as_handled()        # right button: look round (not the orbit of the free view)
	elif ev is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		var cam: Camera3D = main.view_cam
		var r := cam.rotation
		cam.rotation = Vector3(clampf(r.x - ev.relative.y * 0.004, -1.5, 1.5), r.y - ev.relative.x * 0.004, 0.0)
		get_viewport().set_input_as_handled()


func _fly_tick(dt: float) -> void:
	main.view_mode = 0
	visible = true
	var cam: Camera3D = main.view_cam
	if main.fly_tw != null and main.fly_tw.is_running():
		return                                           # a jump of the developer tool is flying the view
	var mv := Vector3.ZERO
	if not main.typing() and not main.karte.visible:
		if Input.is_key_pressed(KEY_W):
			mv.z -= 1
		if Input.is_key_pressed(KEY_S):
			mv.z += 1
		if Input.is_key_pressed(KEY_A):
			mv.x -= 1
		if Input.is_key_pressed(KEY_D):
			mv.x += 1
		if Input.is_key_pressed(KEY_E):
			mv.y += 1
		if Input.is_key_pressed(KEY_Q):
			mv.y -= 1
	mv = mv.normalized()
	var pm = main.padmap
	if pm != null and not _game_pad():
		var m: Vector2 = pm.move()
		var lk: Vector2 = pm.blick()
		var up: float = pm.trig("r2") - pm.trig("l2")
		if m != Vector2.ZERO or lk != Vector2.ZERO or absf(up) > 0.0:
			_set_device("pad")
		mv += Vector3(m.x, up, m.y)
		if lk != Vector2.ZERO:
			var r := cam.rotation
			cam.rotation = Vector3(clampf(r.x - lk.y * dt * 1.2, -1.5, 1.5), r.y - lk.x * dt * 1.8, 0.0)
		if pm.hit("up"):
			fly_step(1)
		if pm.hit("down"):
			fly_step(-1)
	var f := fly_speed * (3.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	if mv != Vector3.ZERO:
		cam.global_translate(cam.global_transform.basis * mv.limit_length(1.0) * f * dt)   # no collision, no ground: through everything
	var dn: String = {"keyboard": T.t("Tastatur"), "mouse": T.t("Maus"), "touch": T.t("Touch"), "pad": T.t("Controller")}[device]
	var hl := T.t("rechter Stick fliegen · linker Stick umschauen · R2 / L2 hoch / runter · ✚ ↑↓ Tempo · Start halten = zurück") if device == "pad" \
			else T.t("W A S D fliegen · Q / E runter / hoch · Shift schneller · rechte Maustaste umschauen · Rad oder + / − Tempo · Esc zurück")
	_info.text = "%s · %s · %s m/s%s\n%s" % [T.t("Flugkamera"), dn, str(fly_speed).trim_suffix(".0"), " × 3" if Input.is_key_pressed(KEY_SHIFT) else "", hl]


func set_on(v: bool) -> void:
	if v == on:
		return
	if v and fly:
		set_fly(false)
	if not v and person != null and person.get("ruhe") != null:
		person.ruhe.aus()                                # 22.11.2026: the hidden panels back first (before the panel below)
	on = v
	if on and main.patrol != null and main.patrol.active:
		main.patrol.set_active(false)                    # 3D-3.88: exploring and patrol exclude each other
		main.start_info = "Patrouille angehalten (Erkunden)"
	if on:
		_saved = {"mover": main.mover_on, "max": main.mover_max, "panel": main.ui_root.visible}
		main.set_mover(true)
		main.view_mode = 0
		main.show_panel(false)
		orbit = 0.0
	else:
		if person != null:
			person.remove()                              # exploring ends: the person goes away
		main.mover_max = float(_saved.get("max", main.mover_max))
		if not bool(_saved.get("mover", false)):
			main.set_mover(false)
		if bool(_saved.get("panel", true)):
			main.show_panel(true)
		if invite != null:
			invite.visible = false
		if main.spectate:
			main.spectate_stop()
	visible = on
	_paint_btns()
	queue_redraw()


func state() -> Dictionary:
	var r: Node3D = main.rig
	return {"ok": true, "mast": main.mast_h, "on": on, "fly": fly, "fly_speed": fly_speed, "view": view, "auto_top": auto_top, "device": device, "speed": main.ex_speed, "turbo": turbo,
			"drive_max": drive_speed(), "speeds": SPEEDS, "person": person.state() if person != null else {}, "btn_person": _btn_person != null and _btn_person.visible,
			"ptempi": Person.TEMPI, "btn_speed": _btn_speed != null and _btn_speed.visible, "btn_speed_text": _btn_speed.text if _btn_speed != null else "",
			"x": snappedf(r.position.x, 0.01), "z": snappedf(r.position.z, 0.01), "pads": Pads.geraete().size(),
			"pad_name": Pads.geraete_name(Pads.geraete()[0]) if not Pads.geraete().is_empty() else ""}


var _wisch := preload("res://scripts/finger_tasten.gd").Zug.new()


func finger_umsehen(ev: InputEvent) -> bool:
	"""Nr. sim-83, Schalter «Tablet»: beim Erkunden dreht Wischen über das Bild die Ansicht (main.gd _unhandled_input: nur, was kein Knopf nahm)"""
	const UI = preload("res://scripts/ui_style.gd")
	if not UI.tablet or not on or fly or (person != null and person.pause != null and person.pause.offen()):
		_wisch.los()
		return false
	var z := _wisch.nimm(ev)
	if z.is_empty():
		return false
	if str(z["art"]) == "zug":
		orbit -= (z["rel"] as Vector2).x * 0.006
		pitch = clampf(pitch + (z["rel"] as Vector2).y * 0.004, 0.05, 1.3)
	return true


func _set_device(d: String) -> void:
	if d != device:
		device = d
		queue_redraw()
	_dev_t = main.now()


func _input(ev: InputEvent) -> void:
	# which device steers - also when exploring is off (the controller's Start switches it on)
	if Pads.fremd(ev):
		return                                           # die SpaceMouse als Controller: zählt nirgends (pads.gd)
	if fly:
		_fly_input(ev)                                   # Entwicklertool 1: the fly camera
		return
	if _game_pad():
		return                                           # 3D-4.x: the controller belongs to the player at the PC (localplay.gd)
	if ev is InputEventJoypadButton and ev.pressed:
		if on:
			_set_device("pad")                           # 3D-4.13: the keys themselves: padmap.gd
		return
	if not on:
		return
	if person != null and person.pause != null and person.pause.offen():
		return                                           # Nr. sim-62: die Pause bekommt Maus, Finger und Controller
	if person_on() and person.tasten.fenster_offen() and (ev is InputEventMouseButton or ev is InputEventMouseMotion):
		return                                           # 29.11.2026: das Fenster «Belegung» bekommt die Maus
	if ev is InputEventJoypadMotion and abs(ev.axis_value) > 0.35:
		_set_device("pad")
	elif ev is InputEventScreenTouch or ev is InputEventScreenDrag:
		_set_device("touch")
	elif ev is InputEventMouseButton and ev.pressed:
		if main._over_hud(ev.position):
			return                                       # 3D-3.60: over the panel / a box: scrolling and clicks are theirs
		if not (device == "touch" and main.now() - _dev_t < 0.6):   # a tap also sends a mouse click: keep «touch»
			_set_device("mouse")
		if ev.button_index == MOUSE_BUTTON_LEFT and ev.ctrl_pressed:   # Ctrl + click: the rover there (as a person: the person)
			if person_on():
				var hit = main.ground_hit(main.view_cam.project_ray_origin(ev.position), main.view_cam.project_ray_normal(ev.position))
				if hit != null:
					person.place(hit)
			else:
				main.place_rover_at(ev.position)
			get_viewport().set_input_as_handled()
			return
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = clampf(dist - 0.8, 2.5, 30.0)
			get_viewport().set_input_as_handled()
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = clampf(dist + 0.8, 2.5, 30.0)
			get_viewport().set_input_as_handled()
		elif ev.button_index == MOUSE_BUTTON_RIGHT and main.patrol.edit == "":
			get_viewport().set_input_as_handled()        # right button: look round (not the free view)
	elif ev is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and main.patrol.edit == "":
		_set_device("mouse")
		orbit -= ev.relative.x * 0.006
		pitch = clampf(pitch + ev.relative.y * 0.004, 0.05, 1.3)
		get_viewport().set_input_as_handled()
	elif ev is InputEventKey and person_on() and not main.typing() and (ev.keycode != KEY_ESCAPE or person.tasten.fenster_offen()) \
			and person.tasten.taste(ev):
		_set_device("keyboard")                          # 29.11.2026: die eigene Belegung (erkunden_tasten.gd) - Person, Hund, Ausrüstung,
		get_viewport().set_input_as_handled()            # Bedienfeld (F2), TV-Modus (F3); Standard H / T / G / Q / X / Z … wie bisher
	elif ev is InputEventKey and ev.pressed:
		_set_device("keyboard")
		if person_on() and not ev.echo and not main.typing() and ev.keycode in [KEY_L, KEY_B, KEY_R, KEY_O, KEY_COMMA, KEY_PERIOD,
				KEY_N, KEY_PLUS, KEY_KP_ADD, KEY_MINUS, KEY_KP_SUBTRACT, KEY_P, KEY_I, KEY_V, KEY_U, KEY_C, KEY_X, KEY_Z, KEY_SPACE,
				KEY_E, KEY_F, KEY_H, KEY_T, KEY_G, KEY_Q]:
			get_viewport().set_input_as_handled()        # als Figur: diese Tasten gehören der Belegung (frei = nichts, wie früher)
			return
		match ev.keycode:
			KEY_ESCAPE:
				if person != null and person.gestalten != null and person.gestalten.offen:
					person.gestalten.zeigen(false)              # Esc first closes «Figur gestalten»
					get_viewport().set_input_as_handled()
				elif person != null and person.extras != null and person.extras.foto_an:
					person.extras.fotomodus(false)              # … the photo mode
					get_viewport().set_input_as_handled()
				elif person != null and person.sachen != null and (person.sachen.fernglas or person.sachen.menu_offen()):
					person.sachen.feldstecher(false)            # … then the binoculars / the menu «Rucksack»
					person.sachen.menu(false)
					get_viewport().set_input_as_handled()
				elif person != null and person.pause != null and person.pause.an():
					person.pause.zeigen(true)                   # Nr. sim-62: beim Gamen die Pause; «Beenden» darin fragt nach dem Camp
					get_viewport().set_input_as_handled()
				elif person != null and person.get("camp") != null and person.camp.frage_beim_ende(func(): set_on(false)):
					get_viewport().set_input_as_handled()       # 22.11.2026: first «Camp stehen lassen oder einpacken?»
				else:
					set_on(false)
			KEY_P:
				if person_on() and not ev.echo and not main.typing():   # Etappe 4: the photo mode (else P = phone, main.gd)
					person.extras.fotomodus(not person.extras.foto_an)
					get_viewport().set_input_as_handled()
			KEY_L, KEY_B, KEY_R, KEY_O, KEY_COMMA, KEY_PERIOD, KEY_N, KEY_PLUS, KEY_KP_ADD, KEY_MINUS, KEY_KP_SUBTRACT:
				if person_on() and not ev.echo and not main.typing():   # Etappe 3: the things in the pack (erkunden_sachen.gd)
					var sa = person.sachen
					match ev.keycode:
						KEY_L:
							sa.lampe()
						KEY_B:
							sa.feldstecher(not sa.fernglas)
						KEY_R:
							sa.menu(not sa.menu_offen())
						KEY_O:
							sa.ort_merken()
						KEY_COMMA:
							sa.uhr(-0.5)
						KEY_PERIOD:
							sa.uhr(0.5)
						KEY_N:
							if sa.fernglas:
								sa.tu_fernglas("nacht")
						KEY_PLUS, KEY_KP_ADD:
							sa.set_zoom(sa.zoom + 1.0)
						KEY_MINUS, KEY_KP_SUBTRACT:
							sa.set_zoom(sa.zoom - 1.0)
					get_viewport().set_input_as_handled()
			KEY_I:
				if person_on() and not ev.echo and not main.typing():
					figur_gestalten(not person.gestalten.offen)
					get_viewport().set_input_as_handled()
			KEY_V:
				next_view()
				get_viewport().set_input_as_handled()
			KEY_U:                                       # «umsteigen»: Person <-> Mover (Besitzer 13.11.2026)
				if not ev.echo and not main.typing():
					set_person(not person_on())
					get_viewport().set_input_as_handled()
			KEY_C:
				if person_on():                          # 21.11.2026: as the figure C = posture (stand → crouch → crawl)
					if not ev.echo and not main.typing():
						person.haltung_weiter()
				else:
					spectator(not main.spectate)
				get_viewport().set_input_as_handled()
			KEY_X, KEY_Z, KEY_SPACE, KEY_E, KEY_F:       # 21.11.2026: the figure sits, lies down, jumps, climbs
				if person_on() and not ev.echo and not main.typing() and ev.keycode == KEY_SPACE and person.sachen.fernglas:
					person.sachen.foto()                         # through the binoculars: Space = a photo
					get_viewport().set_input_as_handled()
				elif person_on() and not ev.echo and not main.typing():
					person.wunsch({KEY_X: "sitzen", KEY_Z: "liegen", KEY_SPACE: "sprung", KEY_E: "klettern", KEY_F: "klettern"}[ev.keycode])
					get_viewport().set_input_as_handled()
			KEY_J:
				set_invite(not invite.visible)
				get_viewport().set_input_as_handled()
			KEY_HOME:
				orbit = 0.0
				get_viewport().set_input_as_handled()
			KEY_PAGEUP, KEY_PAGEDOWN:                    # the mast; tasten.gd: a list under the mouse scrolls (Shift = always the mast)
				var dn: int = 1 if ev.keycode == KEY_PAGEDOWN else -1
				if ev.shift_pressed or main.typing() or main.tasten == null or not main.tasten.scroll_page(dn, false):
					main.set_mast(main.mast_h - 0.1 * dn)
				get_viewport().set_input_as_handled()


func spectator(v: bool) -> void:
	"""3D-3.60: the spectator: changing camera shots of the rover and the players (C / controller X)"""
	if v:
		main.spectate_start()
	else:
		main.spectate_stop()
	queue_redraw()


func next_view() -> void:
	view = VIEWS[(VIEWS.find(view) + 1) % VIEWS.size()]
	orbit = 0.0
	auto_top = false
	queue_redraw()


func remote_pad(ax: Array, bt: Array, nm: String) -> void:
	"""a controller at the browser (MoveEye page, e.g. a PS5 controller at the PC while the simulator runs in a VM).
	Standard mapping: axes 0/1 left stick, 2/3 right stick; buttons 0 A/✕, 1 B/○, 3 Y/△, 6 LT/L2, 7 RT/R2, 8 Back/Create,
	9 Start/Options, 12 / 13 pad up / down"""
	if Pads.heisst_spacemouse(nm):
		return                                            # Nr. sim-87: die SpaceMouse ist kein Controller, ihre Ruhewerte drehten sonst den Kopf
	rp_ax = ax
	rp_bt = bt
	rp_t = main.now()
	rp_name = nm
	if on and not _game_pad():
		_set_device("pad")                               # 3D-4.13: the keys and sticks: padmap.gd (device WEB)


func _game_pad() -> bool:
	"""3D-4.x: somebody plays here at the PC (localplay.gd): the controller is his - no exploring, no MoveEye head"""
	return main.localplay != null and main.localplay.active


func _btn(gb: int, bi: int) -> bool:
	"""a button of the controller at the PC (Godot number) or at the browser (standard mapping number)"""
	if _rp_on() and bi < rp_bt.size() and float(rp_bt[bi]) > 0.5:
		return true
	for d in Pads.geraete():
		if Input.is_joy_button_pressed(d, gb):
			return true
	return false


func _lt_held() -> bool:
	return _raw_axis(JOY_AXIS_TRIGGER_LEFT) > 0.5


func _rp_on() -> bool:
	return main.now() - rp_t < 0.6


func _rp_axis(a: int) -> float:
	"""the browser controller in Godot's numbering (left x/y = 0/1, right x/y = 2/3, triggers = 4/5)"""
	if not _rp_on():
		return 0.0
	if a == JOY_AXIS_TRIGGER_LEFT or a == JOY_AXIS_TRIGGER_RIGHT:
		var i := 6 if a == JOY_AXIS_TRIGGER_LEFT else 7       # the triggers are buttons with a value in the browser
		return float(rp_bt[i]) if i < rp_bt.size() else 0.0
	return float(rp_ax[a]) if a < rp_ax.size() else 0.0


func _raw_axis(a: int) -> float:
	var v := _rp_axis(a)
	for d in Pads.geraete():
		var x := Input.get_joy_axis(d, a)
		if abs(x) > abs(v):
			v = x
	return v


func _axis(a: int) -> float:
	"""3D-3.97: stick drift cleaned properly (wish of the owner - the per-axis dead zone of 3D-3.96 was not enough):
	  1. the rest position of each stick is taken off (measured with «Controller kalibrieren», and learnt by itself while a
	     stick rests: a value that stays the same for 3 s with nothing pressed is drift, not a hand)
	  2. a ROUND dead zone per stick (x and y together) - no more creeping along one axis when the other drifts
	  3. outside the dead zone the stick starts smoothly at 0 (no jump) and still reaches 1"""
	if a == JOY_AXIS_TRIGGER_LEFT or a == JOY_AXIS_TRIGGER_RIGHT:
		var tv := _raw_axis(a)
		return 0.0 if tv < 0.12 else (tv - 0.12) / 0.88
	var st := 0 if a in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y] else 1
	var v := stick(st)
	return v.x if a in [JOY_AXIS_LEFT_X, JOY_AXIS_RIGHT_X] else v.y


func stick_raw(st: int) -> Vector2:
	"""3D-4.13: the strongest controller (padmap.gd keeps the sticks of every controller)"""
	return main.padmap.stick_raw(st, -1) if main.padmap != null else Vector2.ZERO


func stick(st: int) -> Vector2:
	"""the stick with the rest position taken off and the round dead zone (3D-3.97, now in padmap.gd)"""
	return main.padmap.stick_clean(st, -1) if main.padmap != null else Vector2.ZERO


var _rest := [{"v": Vector2.ZERO, "t": 0.0}, {"v": Vector2.ZERO, "t": 0.0}]


func _learn_rest() -> void:
	"""a stick that stays exactly where it is for 3 s (± 0.02), not far out, with no button pressed: that is drift -
	it becomes the new rest position (the controller slowly drifts more when it gets warm or old)"""
	var t: float = main.now()
	var any_btn := _btn(JOY_BUTTON_A, 0) or _btn(JOY_BUTTON_LEFT_SHOULDER, 4) or _raw_axis(JOY_AXIS_TRIGGER_LEFT) > 0.2 or _raw_axis(JOY_AXIS_TRIGGER_RIGHT) > 0.2
	for st in range(2):
		var r := stick_raw(st)
		var R: Dictionary = _rest[st]
		if r.distance_to(R["v"]) > 0.02 or any_btn or r.length() > 0.4 or (Pads.geraete().is_empty() and not _rp_on()):
			R["v"] = r
			R["t"] = t
			continue
		if t - float(R["t"]) >= 3.0:
			var c := Vector2(float(main.pad_center[st * 2]), float(main.pad_center[st * 2 + 1]))
			if c.distance_to(r) > 0.01:
				main.pad_center[st * 2] = snappedf(r.x, 0.001)
				main.pad_center[st * 2 + 1] = snappedf(r.y, 0.001)
				main._settings_dirty = true
			R["t"] = t


var _cal := {}


func calibrate() -> String:
	"""measure the rest position of both sticks for 2 s (do not touch them)"""
	if Pads.geraete().is_empty() and not _rp_on():
		return "Kein Controller gefunden"
	_cal = {"t": main.now(), "sum": [0.0, 0.0, 0.0, 0.0], "max": [0.0, 0.0, 0.0, 0.0], "n": 0}
	return "Sticks nicht berühren – messe 2 s …"


func _cal_tick() -> void:
	if main.pad_auto:
		_learn_rest()
	if _cal.is_empty():
		return
	for a in range(4):
		var v := _raw_axis(a)
		_cal["sum"][a] += v
		_cal["max"][a] = maxf(float(_cal["max"][a]), absf(v))
	_cal["n"] += 1
	if main.now() - float(_cal["t"]) >= 2.0 and int(_cal["n"]) > 0:
		var c := []
		var worst := 0.0
		for a in range(4):
			var m: float = float(_cal["sum"][a]) / float(_cal["n"])
			c.append(snappedf(m, 0.001))
			worst = maxf(worst, absf(m))
		main.pad_center = c
		var wob := 0.0                                                       # how far the stick wobbles round its rest position
		for a in range(4):
			wob = maxf(wob, absf(float(_cal["max"][a]) - absf(float(c[a]))))
		main.pad_dead = clampf(wob * 2.0 + 0.06, 0.06, 0.3)
		main._settings_dirty = true
		main.start_info = "Controller kalibriert: Ruhelage %s, Totzone %d %%" % [str(c), int(main.pad_dead * 100)]
		_cal = {}


func _pad_btn(b: int) -> bool:
	if _rp_on() and b == JOY_BUTTON_A and rp_bt.size() > 0 and int(rp_bt[0]) == 1:
		return true
	for d in Pads.geraete():
		if Input.is_joy_button_pressed(d, b):
			return true
	return false


func command() -> Vector2:
	"""(forward, turn right) from W A S D (the arrows come from rover_pad) and the controller"""
	if not on:
		return Vector2.ZERO
	var k := Vector2.ZERO
	if not main.karte.visible and not main.typing() and person_on() and person.tasten != null:
		k += person.tasten.gehen()                      # 29.11.2026: als Figur nach der eigenen Belegung (Standard W A S D)
	elif not main.karte.visible and not main.typing():
		if Input.is_key_pressed(KEY_W):
			k.x += 1.0
		if Input.is_key_pressed(KEY_S):
			k.x -= 1.0
		if Input.is_key_pressed(KEY_D):
			k.y += 1.0
		if Input.is_key_pressed(KEY_A):
			k.y -= 1.0
	if main.now() < test_until:
		k += test_drive
	if main.padmap != null and main.padmap.drive_cmd() != Vector2.ZERO:
		_set_device("pad")                               # 3D-4.13: the right stick drives (rover_pad.gd adds padmap.drive_cmd())
	return k.limit_length(1.0) if k.length() > 1.0 else k


func _process(dt: float) -> void:
	_cal_tick()                                              # 3D-3.96: calibration of the sticks
	if fly:
		_fly_tick(dt)
		return
	if not on:
		_paint_btns()
		return
	turbo = Input.is_key_pressed(KEY_SHIFT)
	speed = float(main.ex_speed)                          # main._drive asks drive_speed() (main.mover_max stays MoveEye's)
	var pm = main.padmap                                  # 3D-4.13: R1 + right stick turns the view (padmap.gd -> padview._look)
	if pm != null and not _game_pad() and pm.hit("select_long") and not person.pause.offen():
		_set_device("pad")
		set_person(not person_on())                      # Select held 1 s: Person <-> Mover (free in the «sim» mode)
	if person_on() and not person_ok():
		set_person(false)                                # a measurement / a game round started: back into the mover
		main.start_info = T.t("Zurück im Mover – als Person gehen geht gerade nicht")
	if person != null:
		person.tick(dt)
	if person_on() and not person.pause.offen() and pm != null and not _game_pad() and (not pm.btn("l2") or person.tasten.ps5()):   # 21.11.2026: ✚ = jump / posture / sit / lie (PS5: L2 gehört der Belegung)
		person.tasten.pad_tick()                          # 29.11.2026: nach der eigenen Belegung (erkunden_tasten.gd); Standard wie bisher:
		var kam: Vector2 = person.tasten.kamera()           # Kamera drehen / neigen (Standard leer; Vorlage «Kamera links»)
		if kam != Vector2.ZERO:
			_set_device("pad")
			orbit -= kam.x * dt * 2.2
			pitch = clampf(pitch + kam.y * dt * 1.1, 0.05, 1.3)
		# ✚ ↑ springen, ↓ Haltung (Hund: Platz), ← sitzen, → hinlegen (Hund: kurz Festbeissen, halten Trick-Rad), L3 kurz Person ⇄ Hund / halten Rad
	_paint_btns()
	if pm != null and pm.btn("r1") and pm.move() != Vector2.ZERO:
		_set_device("pad")
	elif not Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and (main.pad_on or (person_on() and person.cmd != Vector2.ZERO)) and view == "chase":
		orbit = lerp_angle(orbit, 0.0, clampf(dt * 0.8, 0.0, 1.0))   # driving: the view swings back behind the rover
	main.view_mode = 0
	_invite_tick()
	var ruhig: bool = person_on() and ((person.sachen != null and person.sachen.fernglas) or (person.extras != null and person.extras.foto_an))
	ruhig = ruhig or (person_on() and person.leisten_aus("leiste"))   # 21.12.2026: the robot of the cave is driven (leisten_haken)
	ruhig = ruhig or (person != null and person.pause.frei())   # Nr. sim-62: beim Gamen auch im Mover weg, ihre Knöpfe stehen in der Pause
	visible = not info_hidden and not ruhig                # binoculars / photo mode: the picture without the bar
	if main.spectate:                                    # the spectator moves the view
		_info.text = "Erkunden · Beobachter: %s\nC / X = zurück zur eigenen Ansicht · J / Steuerkreuz → = Mitspieler einladen" % main.spec_label
		return
	var rig: Node3D = main.rig
	var yaw: float = rig.rotation.y
	var pon := person_on() and person.actor != null and is_instance_valid(person.actor)
	_box_hoch(pon)
	if pon:                                               # 21.11.2026: the figure moves the view itself (explore_person.gd, after the actors)
		var dn0: String = {"keyboard": "Tastatur", "mouse": "Maus", "touch": "Touch", "pad": "Controller"}[device]
		var hl := T.t("Steht")
		match str(person.haltung):
			"geduckt":
				hl = T.t("Geht geduckt")
			"kriechen":
				hl = T.t("Kriecht")
			"sitzen":
				hl = T.t("Sitzt")
			"liegen":
				hl = T.t("Liegt still")
		if str(person.wasser) == "schwimmen":
			hl = T.t("Schwimmt")
		elif str(person.wasser) == "waten":
			hl += " · " + T.t("Watet")
		var vn := T.t("hinter der Figur")
		if view == "driver":
			vn = T.t("Ich-Sicht")
		elif view == "top":
			vn = T.t("von oben")
		if person.hund_steuert():                          # 29.11.2026: als Hund
			var hg = person.hund.gang
			var gn: String = {"schritt": T.t("Schritt"), "trab": T.t("Trab"), "galopp": T.t("Galopp"), "paddeln": T.t("Schwimmt")}.get(str(hg.gang), "")
			if float(hg.tempo) < 0.06:
				gn = T.t("Steht")
			if hg.trick != "":
				gn = T.t(str(preload("res://scripts/hund_tricks.gd").eintrag(str(hg.trick)).get("name", hg.trick)))
			_info.text = "%s · %s · %s · %s · %.1f km/h\n%s" % [T.t("Erkunden als Hund"), T.t(dn0), vn, gn, float(hg.tempo) * 3.6, _help()]
			return
		_info.text = "%s · %s · %s · %s · %.1f km/h%s\n%s" % [T.t("Erkunden als Person"), T.t(dn0), vn, hl,
				person.speed_now() * 3.6, (" · " + T.t("rennt")) if bool(person.actor.ctl_run) and person.speed_now() > 1.6 else "", _help()]
		return
	var body: Node3D = person.actor if pon else rig      # 13.11.2026: the view follows the person or the mover
	if pon:
		yaw = float(person.yaw)
	var fwd := Vector3(-sin(yaw), 0, -cos(yaw))
	var tp := body.global_position + Vector3(0, 1.2 if pon else 0.7, 0)
	var cam: Camera3D = main.view_cam
	var v_now: float = person.speed_now() if pon else main.mover_speed() * max(abs(main._pad_l), abs(main._pad_r))
	var follow_k := 4.0 + v_now * 0.8                     # fast: the view keeps up (10 m/s: about 3 × quicker than before)
	if view == "driver":                                  # from the rover: a bit above the front, looking ahead (turn with right stick / mouse); as a person: own eyes
		var y2 := yaw + orbit
		var f2 := Vector3(-sin(y2), 0, -cos(y2))
		if pon:
			cam.global_position = body.global_position + Vector3(0, person.EYE, 0) + fwd * 0.28
		else:
			cam.global_position = rig.global_position + Vector3(0, 1.05, 0) + fwd * 0.25
		cam.look_at(cam.global_position + f2 * 10.0 + Vector3(0, -1.2 + (0.38 - pitch) * 4.0, 0), Vector3.UP)
	elif view == "top":
		var want := tp + Vector3(0.01, dist * 2.6 + 6.0, 0.01)
		cam.global_position = cam.global_position.lerp(want, clampf(dt * (3.0 + v_now * 0.8), 0.0, 1.0))
		cam.look_at(tp, Vector3.FORWARD.rotated(Vector3.UP, yaw))
	else:
		var y3 := yaw + orbit
		var back := Vector3(sin(y3), 0, cos(y3))
		var want2 := tp + back * dist * cos(pitch) + Vector3(0, dist * sin(pitch) + 0.6, 0)
		# 3D-3.56: a caravan, a tent, a house between the rover and the view -> by itself from above (steep), back when free
		var t: float = main.now()
		if _blocked(tp, want2):
			_free_t = t
			if not auto_top and t - _blk_t > 0.3:
				auto_top = true
				queue_redraw()
		else:
			_blk_t = t
			if auto_top and t - _free_t > 1.5:
				auto_top = false
				queue_redraw()
		if auto_top:
			want2 = tp + back * 2.0 + Vector3(0, dist * 1.4 + 5.0, 0)
		want2.y = max(want2.y, main.ground_y(want2.x, want2.z) + 1.0)
		cam.global_position = cam.global_position.lerp(want2, clampf(dt * (2.5 if auto_top else follow_k), 0.0, 1.0))
		cam.look_at(tp + fwd * (0.5 if auto_top else 2.0), Vector3.UP)
	var kmh: float = v_now * 3.6
	var dn: String = {"keyboard": "Tastatur", "mouse": "Maus", "touch": "Touch", "pad": "Controller"}[device]
	if device == "pad" and _rp_on():
		dn = "Controller im Browser"
	if pon:
		_info.text = "%s · %s · %s · %.1f km/h%s\n%s" % [T.t("Erkunden als Person"), T.t(dn), T.t(str(VIEW_NAMES_P[view])) + (" (automatisch von oben)" if auto_top and view == "chase" else ""),
				kmh, (" · " + T.t("rennt")) if bool(person.actor.ctl_run) else "", _help()]
		return
	var cap := ""
	if main.mw_following() and float(main.ex_speed) * (2.2 if turbo else 1.0) > V_FOLLOW:
		cap = " · " + T.t("MoveEye folgt: höchstens %d m/s") % int(V_FOLLOW)
	_info.text = "Erkunden · %s · %s · %.1f km/h · Höhe der Kamera %.1f m%s%s\n%s" % [dn,
			VIEW_NAMES[view] + (" (automatisch von oben)" if auto_top and view == "chase" else ""), kmh, main.mast_h, " · schnell" if turbo else "", cap, _help()]


func unten() -> float:
	"""wo die Leiste oben aufhört (0 = weg, beim Gamen): darunter beginnt der Platz der anderen Anzeigen"""
	return 0.0 if person != null and person.pause != null and person.pause.frei() else get_global_rect().end.y


func _box_hoch(gross: bool) -> void:
	"""21.11.2026: as the figure the box has room for three lines (status + the longer key help), the buttons under it;
	on a narrow screen (phone upright) the whole box smaller, right of the round buttons at the left edge (map, keys, camera)"""
	var vw: float = get_viewport().get_visible_rect().size.x if is_inside_tree() else 1280.0
	var k := 1.0
	var ol := -320.0
	if vw < 640.0 + 2.0 * LINKS_FREI:
		k = clampf((vw - LINKS_FREI - 6.0) / 640.0, 0.35, 1.0)
		ol = LINKS_FREI - vw * 0.5                         # the left edge just right of the buttons
	if person != null and person.get("touch") != null and person.touch.quer():   # phone across: left of «Camp», above the edge buttons
		k = clampf(minf((person.camp.knopf.position.x - 8.0 - LINKS_FREI) / 640.0,
				((person.touch.knoepfe["rucksack"] as Control).position.y - 50.0) / 114.0), 0.35, 1.0)
		ol = LINKS_FREI - vw * 0.5
	var Leg = preload("res://scripts/legende.gd")
	var ov: Vector2 = Leg.versatz(main, "erkunden")         # 29.11.2026: verschoben (legende.gd, pro Modus)
	ol += ov.x
	var ot := 44.0 + ov.y
	var leg_an: bool = Leg.an(main, "erkunden")
	# legend off = the help stays hidden. Legend on = shown, unless the quiet screen hides it just now (erkunden_ruhe.versteckt,
	# the one place that decides - showing it every frame made the two fight: erkunden_flackern_test, Integrator 30.11.2026).
	# The player switching the legend on again («Legende» / setting) counts as opening it himself: it stays while it is quiet.
	var ru = person.get("ruhe") if person != null else null
	if not leg_an:
		_info.visible = false
	else:
		if _leg_an_vorher == false and ru != null and is_instance_valid(ru) and ru.has_method("_freigeben"):
			ru._freigeben(_info)
		if not preload("res://scripts/erkunden_ruhe.gd").versteckt(main, _info):
			_info.visible = true
	_leg_an_vorher = leg_an
	if _griff != null:
		_griff.zustand(true)
	if not is_equal_approx(scale.x, k) or not is_equal_approx(offset_left, ol) or not is_equal_approx(offset_top, ot):
		pivot_offset = Vector2.ZERO
		scale = Vector2(k, k)
		offset_left = ol
		offset_right = ol + 640.0
		offset_top = ot
		offset_bottom = ot + size.y
	var h := 114.0 if gross else 98.0
	if is_equal_approx(size.y, h):
		return
	custom_minimum_size = Vector2(640, h)
	size = Vector2(640, h)
	offset_bottom = offset_top + h
	_info.size = Vector2(570, h - 46.0)
	_info.max_lines_visible = 3 if gross else 2
	_btn_person.position.y = h - 38.0
	_btn_speed.position.y = h - 38.0
	_btn_figur.position.y = h - 38.0
	_btn_tasten.position.y = h - 38.0
	queue_redraw()


func _invite_tick() -> void:
	if invite == null or not invite.visible:
		return
	var g = main.game
	if g == null or not g.open:
		invite.visible = false
		return
	var url: String = g.address()
	if url != _inv_for:
		_inv_for = url
		_inv_qr.texture = g.Qr.texture(url, 6)
	var n: int = g.count()
	_inv_lbl.text = "Mitspieler: mit dem Handy scannen (gleiches WLAN)\n%s\n%s" % [url, ("%d dabei · frei bewegen, niemand wird erwischt" % n) if n > 0 else "noch niemand dabei"]


func _blocked(a: Vector3, b: Vector3) -> bool:
	"""is something higher than the rover close to the line between the rover (a) and the view (b)?"""
	var a2 := Vector2(a.x, a.z)
	var b2 := Vector2(b.x, b.z)
	var seg := b2 - a2
	var n := int(ceil(seg.length() / 0.7))
	for i in range(1, n + 1):
		var p: Vector2 = a2 + seg * (float(i) / float(n))
		for o in main._ob_near(p):
			if o.has("r") and float(o["r"]) < 0.3:
				continue                                  # thin poles, trunks: they hide nothing
			if float(o.get("ht", 3.0)) < 1.0:
				continue
			if float(main._ob_closest(o, p)[1]) < 0.6:
				return true
	return false


func _help() -> String:
	if Pads.maus_vorn and person_on() and not person.hund_steuert():
		return SmSpiel.hilfe("frei")
	if device == "pad" and person != null and person.get("tasten") != null and person.tasten.ps5():
		if person_on():                                  # 29.11.2026 PS5-Standard: die Hilfe aus der Belegung (✕ ○ □ △ bei PS)
			return person.tasten.pad_hilfe()
		var g: bool = preload("res://scripts/roboter_steuerung.gd").ps_erkannt(main)
		return T.t("Linker Stick fahren · rechter Stick Ansicht · L2 + rechter Stick Kopf von MoveEye · ✚ ↑ / ↓ Höhe der Kamera · %s zur Person · L3 Folgen · Options Menü") % ("△" if g else "Y")
	if person_on() and person.hund_steuert():            # 29.11.2026: als Hund
		match device:
			"pad":
				return T.t("rechter Stick laufen · ✚ ↑ springen · ✚ ← Sitz · ✚ ↓ Platz · ✚ → Festbeissen (halten: Trick-Rad) · L3 Person")
			"touch":
				return T.t("Grüner Stick laufen (am Rand = Galopp) · Hund-Leiste: Tricks, Werfen, Person")
		return T.t("W A S D laufen · Shift Galopp · Leertaste springen · X Sitz · Z Platz · C schnüffeln · B bellen · G Festbeissen · T Trick-Rad · Q werfen · H Person")
	if person_on():                                      # 13.11.2026: als Person - gleiche Tasten wie der Mover
		match device:
			"pad":
				return T.t("rechter Stick gehen · ✚ ↑ springen · ✚ ↓ Haltung · ✚ ← sitzen · ✚ → hinlegen · R1 + rechter Stick umschauen · R3 Ansicht · Select ⏱ Mover")
			"touch":
				return T.t("Grüner Stick unten rechts gehen (am Rand = rennen) · links: Haltung, springen, sitzen, hinlegen, Ansicht")
			"mouse":
				return T.t("Grünen Stick ziehen (am Rand = rennen) · rechte Taste = umschauen · Rad = Abstand · Strg+Klick = Person hierhin · Esc")
		return T.t("W A S D gehen · Shift rennen · C Haltung · X sitzen · Z hinlegen · Leertaste springen / klettern · V Ansicht · I Figur · R Rucksack · U Mover · Esc")
	var sw := " · " + T.t("Select ⏱ Person") if person_ok() else ""
	match device:
		"pad":
			return (main.padmap.help_line("sim", ["drive", "orbit", "head", "view", "swap", "exit", "pole", "menu"]) + sw) if main.padmap != null else ""
		"touch":
			return "Grüner Stick unten rechts fahren · Ansicht und Ende oben im Feld"
		"mouse":
			return "Grünen Stick ziehen · rechte Taste = umschauen · Rad = Abstand · Strg+Klick = Mover hierhin · C Beobachter · Esc"
	return "W A S D / Pfeile fahren · Shift schnell · V Ansicht · Bild ↑↓ Höhe der Kamera · C Beobachter · J Mitspieler · Esc" + ((" · " + T.t("U Person")) if person_ok() else "")


func _draw() -> void:
	if not on and not fly:
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.07, 0.09, 0.78))
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.25, 0.75, 0.4, 0.9), false, 1.5)
	var c := Vector2(30, 31)                              # the symbol of the device that steers
	var w := Color(0.4, 0.9, 0.5)
	match device:
		"pad":
			draw_rect(Rect2(c + Vector2(-19, -9), Vector2(38, 20)), w, false, 2.0)
			draw_circle(c + Vector2(-19, 5), 7.0, Color(0.05, 0.07, 0.09))
			draw_arc(c + Vector2(-19, 5), 7.0, PI * 0.5, PI * 1.5, 10, w, 2.0)
			draw_circle(c + Vector2(19, 5), 7.0, Color(0.05, 0.07, 0.09))
			draw_arc(c + Vector2(19, 5), 7.0, -PI * 0.5, PI * 0.5, 10, w, 2.0)
			draw_polyline(PackedVector2Array([c + Vector2(-13, 0), c + Vector2(-5, 0)]), w, 2.0)
			draw_polyline(PackedVector2Array([c + Vector2(-9, -4), c + Vector2(-9, 4)]), w, 2.0)
			draw_circle(c + Vector2(8, -2), 2.2, w)
			draw_circle(c + Vector2(13, 3), 2.2, w)
		"mouse":
			draw_rect(Rect2(c + Vector2(-10, -16), Vector2(20, 32)), w, false, 2.0)
			draw_polyline(PackedVector2Array([c + Vector2(0, -16), c + Vector2(0, -4)]), w, 2.0)
			draw_polyline(PackedVector2Array([c + Vector2(-10, -4), c + Vector2(10, -4)]), w, 2.0)
		"touch":
			draw_rect(Rect2(c + Vector2(-5, -16), Vector2(10, 22)), w, false, 2.0)
			draw_rect(Rect2(c + Vector2(-11, 2), Vector2(22, 14)), w, false, 2.0)
			draw_arc(c + Vector2(0, -16), 9.0, PI * 1.15, PI * 1.85, 8, w, 1.5)
		_:
			draw_rect(Rect2(c + Vector2(-20, -12), Vector2(40, 24)), w, false, 2.0)
			for i in range(4):
				draw_rect(Rect2(c + Vector2(-16 + i * 9, -8), Vector2(6, 5)), w)
				draw_rect(Rect2(c + Vector2(-16 + i * 9, -1), Vector2(6, 5)), w)
			draw_polyline(PackedVector2Array([c + Vector2(-10, 8), c + Vector2(10, 8)]), w, 2.0)
