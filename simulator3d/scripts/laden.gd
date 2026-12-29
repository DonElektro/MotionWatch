extends CanvasLayer
## «Bergtal wird geladen …» mit Herzschlag (Nr. sim-59), solange ein gewählter Platz aufgebaut wird (main.platz_laden).
##   * Der Aufbau läuft wie immer in einem Stück durch: set_scene() liefert eine fertige Szene, Geschichten, Spiele und Tests merken nichts.
##     Damit das Herz dabei weiterschlägt, rufen die Stellen, die beim Aufbau oft drankommen (main.add_mesh, ground_y, bergtal.gd), takt() auf:
##     höchstens alle 40 ms ein Bild, nur diese Anzeige, die 3D-Welt wird solange nicht gezeichnet.
##   * Mitten im Aufbau zeichnet Godot Controls nicht neu. Darum ist alles hier direkt über den RenderingServer gezeichnet, bewegt wird
##     nur über Verschieben und Vergrössern.
##   * Danach geht das Bedienfeld zu, wenn am PC gewählt wurde und der Haken «Fenster nach dem Laden schliessen» an ist (main.laden_zu).
## Test: werkzeuge/laden_test.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const TAKT_MS := 40
const SCHLAG_S := 1.05                    # so lange dauert ein Herzschlag
const BILDER_DANACH := 3                  # so viele Bilder der neuen Welt, bis die Anzeige weggeht
const EKG := [Vector2(-190, 0), Vector2(-92, 0), Vector2(-80, -9), Vector2(-68, 0), Vector2(-50, 0), Vector2(-42, 9), Vector2(-28, -52), Vector2(-13, 26), Vector2(-4, 0),
	Vector2(24, 0), Vector2(42, -14), Vector2(60, 0), Vector2(190, 0)]

static var jetzt = null                  # die laufende Anzeige, nur während des Aufbaus (puls)
var main
var an := false
var schliessen := false                   # nachher das Bedienfeld zu
var bilder := 0                           # während des letzten Aufbaus gezeichnet (Test)
var luecke := 0                           # längste Pause zwischen zwei Bildern, ms (Test)
var name_ := ""
var _wurzel: Node2D
var _rid: Array = []
var _herz: RID
var _punkt: RID
var _mitte := Vector2.ZERO
var _t0 := 0
var _letzt := 0
var _lebt := 0
var _baut := false
var _rest := 0
var _alt_3d := false
var _vps: Array = []


func _ready() -> void:
	layer = 119                                             # über allen Fenstern und Spielen (kit 115), unter der Hell-Schicht (kacheln_fenster.gd 120)
	process_priority = 2000
	_wurzel = Node2D.new()
	add_child(_wurzel)


func zeige(platz: String) -> void:
	"""sofort sichtbar, auch wenn gleich danach im selben Bild aufgebaut wird"""
	_weg()
	an = true
	_baut = true
	jetzt = self
	name_ = platz                                          # («Bergtal (Alp, See, Pass)»: der erste Teil genügt, _malen)
	bilder = 0
	luecke = 0
	_t0 = Time.get_ticks_msec()
	_letzt = _t0
	_lebt = _t0
	var vp := get_viewport()
	_alt_3d = vp.disable_3d
	vp.disable_3d = true
	for v in main.find_children("*", "SubViewport", true, false):       # die Bilder der Kameras: solange nichts Halbes zeichnen
		if v.render_target_update_mode != SubViewport.UPDATE_DISABLED:
			_vps.append([v, v.render_target_update_mode])
			v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_malen(vp.get_visible_rect().size)
	_bild()


func fertig() -> void:
	"""die Welt steht: wieder zeichnen, die Anzeige bleibt noch, bis die ersten Bilder da sind"""
	if not an:
		return
	takt()
	_baut = false
	jetzt = null
	_rest = BILDER_DANACH
	get_viewport().disable_3d = _alt_3d
	for e in _vps:
		if is_instance_valid(e[0]) and e[0].render_target_update_mode == SubViewport.UPDATE_DISABLED:
			e[0].render_target_update_mode = e[1]
	_vps = []


func takt() -> void:
	"""beim Aufbau möglichst oft aufrufen; kostet fast nichts, wenn nichts geladen wird"""
	if not _baut or OS.get_thread_caller_id() != OS.get_main_thread_id():
		return
	var t := Time.get_ticks_msec()
	if t - _letzt >= TAKT_MS:
		_bild()


static func puls() -> void:
	"""dasselbe für statische Stellen ohne main (bergtal.gd)"""
	if jetzt != null:
		jetzt.takt()


static var _n := 0


static func oft() -> void:
	"""für sehr oft gerufene Stellen (Bodenhöhe): nur jedes 64. Mal auf die Uhr sehen"""
	if jetzt == null:
		return
	_n += 1
	if _n & 63 == 0:
		jetzt.takt()


func _bild() -> void:
	var t := Time.get_ticks_msec()
	luecke = maxi(luecke, t - _letzt)
	bilder += 1
	_bewegen()
	if DisplayServer.get_name() != "headless":
		# niemand, der auf ein fertiges Bild wartet (Kamerabilder, Fotos), darf mitten im Aufbau weiterlaufen: die Signale kommen erst beim
		# nächsten richtigen Bild
		RenderingServer.set_block_signals(true)
		RenderingServer.force_draw(true)
		RenderingServer.set_block_signals(false)
		if t - _lebt > 700:                                     # sonst meldet Windows / Linux «reagiert nicht»; Eingaben fallen weg
			_lebt = t
			DisplayServer.force_process_and_drop_events()
	_letzt = Time.get_ticks_msec()


static func schlag(s: float) -> float:
	"""Grösse des Herzens zur Zeit s: zwei kurze Schläge, dann Ruhe"""
	var p := fposmod(s, SCHLAG_S) / SCHLAG_S
	return 1.0 + 0.2 * exp(-pow((p - 0.12) / 0.055, 2.0)) + 0.12 * exp(-pow((p - 0.34) / 0.06, 2.0))


func _bewegen() -> void:
	if _rid.is_empty():
		return
	var s := (Time.get_ticks_msec() - _t0) / 1000.0
	var still: bool = main.motion_reduced()
	var g := 1.0 if still else schlag(s)
	RenderingServer.canvas_item_set_transform(_herz, Transform2D(0.0, Vector2(g, g), 0.0, _mitte + Vector2(0, -70)))
	var x: float = lerpf(EKG[0].x, EKG[-1].x, fposmod(s / (SCHLAG_S * 2.0), 1.0))
	RenderingServer.canvas_item_set_transform(_punkt, Transform2D(0.0, _mitte + Vector2(x, 40.0 + _ekg_y(x))))
	RenderingServer.canvas_item_set_visible(_punkt, not still)


static func _ekg_y(x: float) -> float:
	for i in range(EKG.size() - 1):
		if x <= EKG[i + 1].x:
			return lerpf(EKG[i].y, EKG[i + 1].y, (x - EKG[i].x) / maxf(0.001, EKG[i + 1].x - EKG[i].x))
	return 0.0


func _item() -> RID:
	var r := RenderingServer.canvas_item_create()
	RenderingServer.canvas_item_set_parent(r, _wurzel.get_canvas_item())
	_rid.append(r)
	return r


func _malen(vs: Vector2) -> void:
	_mitte = vs * 0.5
	var rot := Color("#ff4d4d")
	var bg := _item()
	RenderingServer.canvas_item_add_rect(bg, Rect2(Vector2.ZERO, vs), Color("#0d131b"))
	var linie := PackedVector2Array()
	for p in EKG:
		linie.append(_mitte + p + Vector2(0, 40))
	RenderingServer.canvas_item_add_polyline(bg, linie, PackedColorArray([Color(rot, 0.45)]), 3.0, true)
	_herz = _item()
	var form := PackedVector2Array()
	for i in range(48):
		var a := TAU * i / 48.0
		form.append(Vector2(16.0 * pow(sin(a), 3.0), -(13.0 * cos(a) - 5.0 * cos(2.0 * a) - 2.0 * cos(3.0 * a) - cos(4.0 * a))) * 3.0)
	RenderingServer.canvas_item_add_polygon(_herz, form, PackedColorArray([rot]))
	RenderingServer.canvas_item_add_polyline(_herz, form + PackedVector2Array([form[0]]), PackedColorArray([rot]), 2.0, true)
	_punkt = _item()
	RenderingServer.canvas_item_add_circle(_punkt, Vector2.ZERO, 12.0, Color(1.0, 0.75, 0.7, 0.25))
	RenderingServer.canvas_item_add_circle(_punkt, Vector2.ZERO, 5.5, Color.WHITE)
	var text := T.t("%s wird geladen …", [T.t(name_).get_slice(" (", 0)])
	var fo := UI.heading_font()
	var gr := 34
	while gr > 16 and fo.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x > vs.x - 40.0:
		gr -= 1
	var b := fo.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x
	fo.draw_string(bg, _mitte + Vector2(-b * 0.5, 140), text, HORIZONTAL_ALIGNMENT_LEFT, -1, gr, Color.WHITE)


func _process(_dt: float) -> void:
	if not an or _baut:
		return
	_bewegen()
	_rest -= 1
	if _rest <= 0:
		_weg()
		if schliessen and bool(main.laden_zu) and main.ui_root.visible and not (main.handy != null and main.handy.on):
			main.show_panel(false)
		schliessen = false


func _weg() -> void:
	an = false
	_baut = false
	if jetzt == self:
		jetzt = null
	for r in _rid:
		RenderingServer.free_rid(r)
	_rid = []


func _exit_tree() -> void:
	_weg()
