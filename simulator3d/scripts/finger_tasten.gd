extends Control
## Nr. sim-83: Stick und runde Knöpfe für den Finger, wo ein Spiel noch keine hat (Maggies Geschichte, Schleicher und Wächter am PC).
## Zu sehen nur mit dem Schalter «Tablet» und solange UI.finger() stimmt: ein Controller oder die SpaceMouse blendet sie aus, der nächste
## Tipp bringt sie zurück (tablet.gd). Der Stick steht unten links, die Knöpfe unten rechts, wie in der Geschichte mit dem Grossvater.
##   mv = Vector2(rechts, zurück), Länge bis 1 (ab 0.96 = rennen) · blick: Callable(Vector2), wenn ein zweiter Finger beim Gehen wischt;
##   mit einem Finger allein dreht das Ziehen der Maus im Spiel selbst.
## Zug: ein Finger oder die linke Maustaste, je nachdem, was das Tablet meldet. Kommt beides, zählt nur, was zuerst da war.

const UI = preload("res://scripts/ui_style.gd")


class Zug:
	const KEINER := -1000
	const MAUS := -1
	var wer := KEINER                    # Nummer des Fingers, MAUS oder KEINER
	var _p := Vector2.ZERO

	func haelt() -> bool:
		return wer != KEINER

	func los() -> void:
		wer = KEINER

	func nimm(ev: InputEvent, mit_maus := true) -> Dictionary:
		"""{} = gehört nicht dazu; sonst art (an | zug | aus), p, rel"""
		var id := KEINER
		var an := false
		var aus := false
		if ev is InputEventScreenTouch:
			id = ev.index
			an = ev.pressed
			aus = not ev.pressed
		elif ev is InputEventScreenDrag:
			id = ev.index
		elif mit_maus and ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
			id = MAUS
			an = ev.pressed
			aus = not ev.pressed
		elif mit_maus and ev is InputEventMouseMotion:
			id = MAUS
		else:
			return {}
		if an:
			if haelt():
				return {}
			wer = id
			_p = ev.position
			return {"art": "an", "p": _p, "rel": Vector2.ZERO}
		if id != wer:
			return {}
		var rel: Vector2 = ev.position - _p
		_p = ev.position
		if aus:
			los()
			return {"art": "aus", "p": _p, "rel": Vector2.ZERO}
		return {"art": "zug", "p": _p, "rel": rel}


class Stick extends Control:
	var wert := Vector2.ZERO
	var zug := Zug.new()

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		visibility_changed.connect(func():
			if not is_visible_in_tree():
				loslassen())

	func loslassen() -> void:
		zug.los()
		wert = Vector2.ZERO
		queue_redraw()

	func _gui_input(ev: InputEvent) -> void:
		var z := zug.nimm(ev)
		if z.is_empty():
			return
		if str(z["art"]) == "aus":
			loslassen()
		else:
			wert = (((z["p"] as Vector2) - size * 0.5) / (size.x * 0.3)).limit_length(1.0)
			queue_redraw()
		accept_event()

	func _draw() -> void:
		var r := size.x * 0.5
		var c := size * 0.5
		draw_circle(c, r * 0.92, Color(0.05, 0.08, 0.1, 0.32))
		draw_arc(c, r * 0.92, 0.0, TAU, 48, Color(1, 1, 1, 0.45), 2.0)
		draw_circle(c + wert * r * 0.6, r * 0.36, Color(1, 1, 1, 0.55 if zug.haelt() else 0.35))


class Knopf extends Control:
	var text := ""
	var col := Color.WHITE
	var tap: Callable
	var los: Callable                    # beim Loslassen (Knöpfe, die man hält)
	var zug := Zug.new()

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		visibility_changed.connect(func():
			if not is_visible_in_tree() and zug.haelt():
				zug.los()
				if los.is_valid():
					los.call())

	func _gui_input(ev: InputEvent) -> void:
		var z := zug.nimm(ev)
		if z.is_empty():
			return
		if str(z["art"]) == "an" and tap.is_valid():
			tap.call()
		elif str(z["art"]) == "aus" and los.is_valid():
			los.call()
		queue_redraw()
		accept_event()

	func _draw() -> void:
		var r := size.x * 0.5
		var c := size * 0.5
		draw_circle(c, r, Color(col.r, col.g, col.b, 0.6 if zug.haelt() else 0.32))
		draw_arc(c, r - 1.5, 0.0, TAU, 40, Color(col.r, col.g, col.b, 0.9), 3.0, true)
		var f := get_theme_default_font()
		var gr := 15
		while gr > 9 and f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x > size.x - 10.0:
			gr -= 1
		var p := Vector2(0, c.y + f.get_ascent(gr) * 0.4)
		draw_string_outline(f, p, text, HORIZONTAL_ALIGNMENT_CENTER, size.x, gr, 4, Color(0, 0, 0, 0.8))
		draw_string(f, p, text, HORIZONTAL_ALIGNMENT_CENTER, size.x, gr, Color.WHITE)


var stick: Stick
var mv := Vector2.ZERO:
	get:
		return stick.wert if stick != null else Vector2.ZERO
var blick: Callable
var knoepfe: Array = []                  # Knopf, der erste ist der grösste in der Ecke
var hoeher := 0.0                        # so viel Platz bleibt unter den Knöpfen frei (Maggie: dort steht ihr eigener Knopf)
var stick_hoeher := 0.0                  # dasselbe unter dem Stick
var ab := 0.0                            # so viel Platz von der Seite her frei lassen
var links := false                       # die Knöpfe unten links (ohne Stick, wenn rechts schon etwas steht)
var _blick := Zug.new()


func _init() -> void:
	name = "finger_tasten"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_to_group("spiel_bleibt")
	set_anchors_preset(Control.PRESET_FULL_RECT)
	stick = Stick.new()
	add_child(stick)
	visible = false


func setzen(liste: Array) -> void:
	"""die Knöpfe neu: [[Aufschrift, Farbe, beim Tippen, beim Loslassen (freiwillig)], …]"""
	for k in knoepfe:
		k.queue_free()
	knoepfe = []
	for e in liste:
		var k := Knopf.new()
		k.text = str(e[0])
		k.col = e[1]
		k.tap = e[2]
		k.los = e[3] if e.size() > 3 else Callable()
		add_child(k)
		knoepfe.append(k)


func zeigen(an: bool, mit_stick := true) -> void:
	"""jedes Bild vom Spiel gerufen"""
	an = an and UI.tablet and UI.finger()
	if an:
		stick.visible = mit_stick
		_ort()
	visible = an
	if not an:
		_blick.los()


func ueber(p: Vector2) -> bool:
	"""liegt da eine Taste oder der Stick?"""
	if not visible:
		return false
	for c in [stick] + knoepfe:
		if c.visible and c.get_global_rect().has_point(p):
			return true
	return false


func _ort() -> void:
	var s := size if size.x > 1.0 else get_viewport_rect().size
	var r := clampf(minf(s.x, s.y) * 0.17, 60.0, 120.0)      # wie kit_hud.gd _layout()
	var pad := 14.0
	stick.size = Vector2.ONE * r * 2.4
	stick.position = Vector2(pad, s.y - stick.size.y - pad - stick_hoeher)
	var b := r * 1.05                                         # zwei Reihen von rechts nach links, von unten nach oben
	for i in range(knoepfe.size()):
		var k: Control = knoepfe[i]
		k.size = Vector2.ONE * b
		var x := pad + ab + float(i / 2) * (b + 10.0)
		k.position = Vector2(x if links else s.x - b - x, s.y - pad - hoeher - b - float(i % 2) * (b + 10.0))


func _unhandled_input(ev: InputEvent) -> void:
	"""umsehen mit dem zweiten Finger, während der erste geht (allein dreht er im Spiel selbst, als Maus)"""
	if not visible or not blick.is_valid() or not (ev is InputEventScreenTouch or ev is InputEventScreenDrag):
		return
	if not stick.zug.haelt() and not _blick.haelt():
		return
	var z := _blick.nimm(ev, false)
	if str(z.get("art", "")) == "zug":
		blick.call(z["rel"])
