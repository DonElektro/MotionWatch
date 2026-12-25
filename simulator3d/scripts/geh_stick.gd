extends Control
## Der kleine Stick zum Gehen am Handy (Besitzer 25.12.2026): im Handy-Modus sind alle Fenster ausgeblendet (handy.gd
## handy_hide), auch das mit dem grünen Stick (rover_pad.gd) - mit dem Finger konnte man beim «Frei erkunden» nicht gehen.
## Dieser hier sitzt frei unten rechts und stellt nur den grünen Stick (pad.knob / pad.dragging); gerechnet wird wie immer dort
## (rover_pad.command, _process). Auch das Hospiz benutzt ihn (hospiz_wege.gd _stick).
##   * handy.gd baut ihn, legt ihn an den Platz des Kreuzes für den Kopf von MoveEye und blendet dieses solange aus.
##   * noetig(main): zu Fuss (als Figur oder Hund) unterwegs und nichts Grosses offen. Im Hospiz nicht: dort baut hospiz_wege.gd seinen eigenen (nie zwei).
##   * Der Finger zählt selbst (nicht nur die daraus gemachte Maus): Gehen und mit dem anderen Daumen springen geht zusammen.

const GR := 132.0                    # px: Seite der Tippfläche

var pad                              # rover_pad.gd
var _finger := -1                    # Nummer des Fingers auf dem Stick
var _maus := false


static func noetig(main) -> bool:
	var ex = main.get("explore")
	var p = ex.get("person") if ex != null else null
	if p == null or not ex.person_on() or not p.ok() or bool(ex.fly) or not bool(main.mover_on):
		return false
	var ho = main.get("horror")
	if ho != null and bool(ho.running):
		return false
	if p.ruhig() or p.leisten_aus("stick") or (p.gestalten != null and bool(p.gestalten.offen)):
		return false
	return not (p.tasten != null and p.tasten.fenster_offen())


func _init() -> void:
	name = "geh_stick"
	size = Vector2(GR, GR)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	add_to_group("geh_stick")        # (rover_pad.gd: ein Finger hält ihn)
	add_to_group("ruhe_bleibt")      # (der ruhige Bildschirm von «Frei erkunden» lässt ihn stehen)
	visibility_changed.connect(func():
		if not is_visible_in_tree():
			loslassen())


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventScreenTouch:
		if ev.pressed and _finger < 0:
			_finger = ev.index
			_maus = false
			_ziehen(ev.position)
		elif not ev.pressed and ev.index == _finger:
			loslassen()
	elif ev is InputEventScreenDrag:
		if ev.index == _finger:
			_ziehen(ev.position)
	elif ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		pass                                              # (derselbe Finger nochmals als Maus)
	elif ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if ev.pressed and _finger < 0:
			_maus = true
			_ziehen(ev.position)
		elif _maus:
			loslassen()
	elif ev is InputEventMouseMotion:
		if _maus:
			_ziehen(ev.position)
	else:
		return
	accept_event()


func gehalten() -> bool:
	return _finger >= 0 or _maus


func _ziehen(p: Vector2) -> void:
	pad.dragging = true
	pad.knob = ((p - size * 0.5) / float(pad.R)).limit_length(1.0)
	pad.queue_redraw()
	queue_redraw()


func loslassen() -> void:
	if gehalten() and pad != null and is_instance_valid(pad):
		pad.dragging = false
		pad.knob = Vector2.ZERO
		pad.queue_redraw()
	_finger = -1
	_maus = false
	queue_redraw()


func _process(_dt: float) -> void:
	if visible:
		queue_redraw()                                    # (Tasten und Controller bewegen die Kugel auch)


func _draw() -> void:
	if pad == null:
		return
	var c := size * 0.5
	var r: float = pad.R
	draw_circle(c, r + 6.0, Color(0.05, 0.07, 0.09, 0.55))
	draw_arc(c, r + 5.0, 0.0, TAU, 48, Color(0.35, 0.8, 0.45, 0.9), 2.0, true)
	draw_circle(c + (pad.knob as Vector2) * (r - 20.0), 22.0, Color(0.3, 0.85, 0.42, 0.95))
