extends CanvasLayer
## «Frei erkunden mit eigener Figur» (Besitzer 21.11.2026): die Knöpfe für Handy / iPad am linken Bildrand, solange man als
## Figur erkundet (der grüne Stick zum Gehen bleibt unten rechts, rover_pad.gd):
##   * Haltung (gross): stehen → geduckt → kriechen → stehen - das Symbol zeigt die Haltung JETZT (wie Taste C)
##   * Sitzen (X), Hinlegen (Z), Springen / Hochklettern (Leertaste) - nochmals Sitzen / Hinlegen = aufstehen
##   * Ansicht (V): hinter der Figur → aus den Augen → von oben
## Striche mit draw_polyline: mit draw_line fehlten sie auf dem Simulator-PC in der laufenden App (Intel HD 4600, Mesa: nur der Kopf war
## zu sehen, 25.12.2026). Auf einem leeren Bildschirm zeichnet draw_line dort normal; die Ursache ist noch nicht nachgewiesen.
## Die Symbole sind gezeichnet (keine Emoji-Schrift nötig). Gross genug für Daumen (≥ 60 px, auf dem Handy grösser).

const T = preload("res://scripts/i18n.gd")

var person                           # explore_person.gd
var root: Control
var knoepfe := {}                    # id -> Knopf
var zwei := false                    # phone across: the buttons stand in two columns (_layout)
var forced := -1                     # tests / screenshots: 1 = always shown, 0 = never, -1 = touch screen


class Knopf extends Control:
	var id := ""
	var symbol := ""
	var aktiv := false
	var gross := false
	var tap: Callable
	var _down := false

	func _gui_input(ev: InputEvent) -> void:
		if (ev is InputEventScreenTouch or (ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT)):
			if ev.pressed and not _down:
				_down = true
				if tap.is_valid():
					tap.call()
			elif not ev.pressed:
				_down = false
			queue_redraw()
			accept_event()

	func _draw() -> void:
		var r := minf(size.x, size.y) * 0.5
		var c := size * 0.5
		var col := Color(0.35, 0.75, 1.0) if aktiv else Color(0.9, 0.93, 0.96)
		draw_circle(c, r, Color(0.05, 0.07, 0.09, 0.62 if not _down else 0.85))
		draw_arc(c, r - 1.5, 0.0, TAU, 40, Color(col.r, col.g, col.b, 0.95), 3.0, true)
		Knopf.figur(self, symbol, c, r * 0.62, col)

	static func figur(ci: CanvasItem, s: String, c: Vector2, k: float, col: Color) -> void:
		"""a small person: stand | geduckt | kriechen | sitzen | liegen | sprung | schwimmen | ansicht"""
		var w := maxf(2.5, k * 0.16)
		var L := func(a: Vector2, b: Vector2): ci.draw_polyline(PackedVector2Array([c + a * k, c + b * k]), col, w, true)
		var H := func(p: Vector2): ci.draw_circle(c + p * k, k * 0.17, col)
		match s:
			"geduckt":
				H.call(Vector2(0.15, -0.45))
				L.call(Vector2(0.05, -0.28), Vector2(-0.25, 0.15))            # back, bent forward
				L.call(Vector2(-0.25, 0.15), Vector2(0.15, 0.35))             # thigh
				L.call(Vector2(0.15, 0.35), Vector2(-0.05, 0.8))              # shin
				L.call(Vector2(0.0, -0.15), Vector2(0.45, 0.1))               # arm
			"kriechen", "liegen":
				H.call(Vector2(-0.72, 0.38))
				L.call(Vector2(-0.52, 0.48), Vector2(0.75, 0.55))             # body on the ground
				if s == "kriechen":
					L.call(Vector2(-0.45, 0.5), Vector2(-0.85, 0.75))         # arm reaching forward
					L.call(Vector2(0.35, 0.53), Vector2(0.5, 0.3))            # knee drawn up
					L.call(Vector2(0.5, 0.3), Vector2(0.75, 0.55))
				else:
					ci.draw_polyline(PackedVector2Array([c + Vector2(-0.95, 0.75) * k, c + Vector2(0.95, 0.75) * k]), col, w * 0.6, true)   # the ground
			"sitzen":
				H.call(Vector2(-0.1, -0.6))
				L.call(Vector2(-0.1, -0.42), Vector2(-0.1, 0.15))             # upright back
				L.call(Vector2(-0.1, 0.15), Vector2(0.45, 0.15))              # thigh level
				L.call(Vector2(0.45, 0.15), Vector2(0.45, 0.75))              # shin down
				ci.draw_polyline(PackedVector2Array([c + Vector2(-0.55, 0.22) * k, c + Vector2(0.2, 0.22) * k]), col, w * 0.7, true)   # the seat
			"sprung":
				H.call(Vector2(0.0, -0.75))
				L.call(Vector2(0.0, -0.57), Vector2(0.0, 0.05))
				L.call(Vector2(0.0, -0.4), Vector2(-0.4, -0.75))              # arms up
				L.call(Vector2(0.0, -0.4), Vector2(0.4, -0.75))
				L.call(Vector2(0.0, 0.05), Vector2(-0.3, 0.35))
				L.call(Vector2(-0.3, 0.35), Vector2(-0.1, 0.55))
				L.call(Vector2(0.0, 0.05), Vector2(0.3, 0.4))
				ci.draw_polyline(PackedVector2Array([c + Vector2(-0.5, 0.85) * k, c + Vector2(0.5, 0.85) * k]), col, w * 0.6, true)
			"schwimmen":
				H.call(Vector2(-0.55, 0.05))
				L.call(Vector2(-0.38, 0.15), Vector2(0.6, 0.25))
				L.call(Vector2(-0.3, 0.12), Vector2(-0.75, -0.25))
				for i in range(3):                                          # waves
					var x0 := -0.9 + 0.62 * i
					ci.draw_arc(c + Vector2(x0 + 0.15, 0.55) * k, k * 0.16, PI, TAU, 8, col, w * 0.6, true)
			"ansicht":
				ci.draw_arc(c, k * 0.55, 0.0, TAU, 24, col, w, true)           # an eye
				ci.draw_circle(c, k * 0.22, col)
			"rucksack":                                                     # a backpack
				ci.draw_rect(Rect2(c + Vector2(-0.45, -0.45) * k, Vector2(0.9, 1.15) * k), col, false, w)
				ci.draw_rect(Rect2(c + Vector2(-0.3, 0.15) * k, Vector2(0.6, 0.35) * k), col, false, w * 0.7)
				ci.draw_arc(c + Vector2(0, -0.45) * k, k * 0.25, PI, TAU, 10, col, w, true)
			"zelt":                                                         # a tent (the button «Camp», erkunden_camp.gd)
				L.call(Vector2(0.27, -1.15), Vector2(-0.85, 0.75))            # two poles, crossed at the top
				L.call(Vector2(-0.27, -1.15), Vector2(0.85, 0.75))
				L.call(Vector2(-0.98, 0.75), Vector2(0.98, 0.75))             # the ground
			_:                                                              # standing
				H.call(Vector2(0.0, -0.72))
				L.call(Vector2(0.0, -0.54), Vector2(0.0, 0.2))
				L.call(Vector2(0.0, -0.35), Vector2(-0.35, 0.05))
				L.call(Vector2(0.0, -0.35), Vector2(0.35, 0.05))
				L.call(Vector2(0.0, 0.2), Vector2(-0.25, 0.85))
				L.call(Vector2(0.0, 0.2), Vector2(0.25, 0.85))


func _ready() -> void:
	layer = 6
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	for e in [["haltung", "Haltung wechseln (C): stehen → geduckt → kriechen"], ["sitzen", "Hinsetzen / aufstehen (X)"],
			["liegen", "Hinlegen und still liegen / aufstehen (Z)"], ["sprung", "Springen, an einer Kante hochklettern (Leertaste)"],
			["ansicht", "Ansicht (V): hinter der Figur, aus den Augen, von oben"], ["rucksack", "Rucksack (R): Lampe, Feldstecher, essen, trinken, übernachten …"]]:
		var b := Knopf.new()
		b.id = str(e[0])
		b.symbol = b.id
		b.tooltip_text = T.t(str(e[1]))
		b.mouse_filter = Control.MOUSE_FILTER_STOP
		var bid := b.id
		b.tap = func():
			if bid == "sprung" and person.main.get("rover_pad") != null:
				person.main.rover_pad.nachlauf()                  # Nr. sim-83
			person.touch_tipp(bid)
		root.add_child(b)
		knoepfe[b.id] = b
	get_viewport().size_changed.connect(_layout)
	_layout()
	visible = false


func _layout() -> void:
	var s: Vector2 = get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(1280, 720)
	var k := clampf(minf(s.x, s.y) / 720.0, 0.62, 1.35)
	var hoch := s.y > s.x
	var gr := clampf(minf(s.x, s.y) * (0.2 if hoch else 0.13), 72.0, 112.0)    # the posture button: the biggest
	var kl := gr * 0.78
	var pad := 14.0 * k + 6.0
	var y := s.y - pad - gr - (s.y * 0.06 if hoch else 0.0)
	var hb: Knopf = knoepfe["haltung"]
	hb.size = Vector2(gr, gr)
	hb.position = Vector2(pad, y)
	var order := ["sprung", "sitzen", "liegen", "ansicht", "rucksack"]
	for i in range(order.size()):
		var b: Knopf = knoepfe[order[i]]
		b.size = Vector2(kl, kl)
		b.position = Vector2(pad + (gr - kl) * 0.5, y - (kl + pad * 0.6) * float(i + 1))
	zwei = not hoch and (knoepfe["rucksack"] as Knopf).position.y < 8.0
	if zwei:                                             # phone across (Besitzer 25.12.2026): the column was higher than the screen
		var schritt := kl + pad * 0.6                     # (the backpack cut off at the top) - two columns, the same sizes
		for e in [["sitzen", 0, 1], ["liegen", 0, 2], ["sprung", 1, 0], ["ansicht", 1, 1], ["rucksack", 1, 2]]:
			var b2: Knopf = knoepfe[e[0]]
			b2.position = Vector2(pad + (gr - kl) * 0.5 if int(e[1]) == 0 else pad + gr + pad * 0.6,
					y - schritt * float(e[2]) if int(e[2]) > 0 else y + (gr - kl) * 0.5)
	for b in knoepfe.values():
		b.queue_redraw()


func quer() -> bool:
	"""phone across with the two columns: the parts of «Frei erkunden» keep to mitte() (not in «Das Hospiz»: hospiz_wege.gd
	places everything there itself)"""
	if not visible or not zwei or person == null or person.get("main") == null:
		return false
	var ho = person.main.get("horror")
	return ho == null or not bool(ho.running)


func mitte() -> Rect2:
	"""phone across: the free room between the edge buttons and the stick, below the bar of «Erkunden»"""
	var s: Vector2 = get_viewport().get_visible_rect().size
	var r: Control = knoepfe["sprung"]
	var x0 := r.position.x + r.size.x + 8.0
	var x1 := s.x - 8.0
	var ha = person.main.get("handy")
	if ha != null and bool(ha.on) and ha.get("geh") != null:
		x1 = float(ha.geh.position.x) - 8.0
	var y0 := 164.0
	if person.ex is Control:
		y0 = float(person.ex.unten()) + 6.0
		if person.pause != null and person.pause.frei():
			y0 = 84.0                                        # Nr. sim-62: unter Kompass und Auge
	return Rect2(x0, y0, x1 - x0, s.y - 8.0 - y0)


func zeigen() -> bool:
	if forced >= 0:
		return forced == 1
	return preload("res://scripts/ui_style.gd").finger() or (person != null and person.ex != null and str(person.ex.device) == "touch")


func tick() -> void:
	var on: bool = person != null and person.ok() and bool(person.active) and zeigen() and not bool(person.ex.fly) \
			and not (person.gestalten != null and person.gestalten.offen) and not person.ruhig()
	if visible != on:
		visible = on
		if on:
			_layout()
	if not on:
		return
	var h := str(person.haltung)
	var hb: Knopf = knoepfe["haltung"]
	var sym := h if h in ["geduckt", "kriechen"] else "stehen"
	if str(person.wasser) == "schwimmen":
		sym = "schwimmen"
	if hb.symbol != sym:
		hb.symbol = sym
		hb.queue_redraw()
	for id in ["sitzen", "liegen"]:
		var b: Knopf = knoepfe[id]
		var a: bool = h == id
		if b.aktiv != a:
			b.aktiv = a
			b.queue_redraw()


func info() -> Dictionary:
	var o := {"visible": visible}
	for id in knoepfe:
		var b: Knopf = knoepfe[id]
		o[id] = {"symbol": b.symbol, "aktiv": b.aktiv, "rect": [int(b.position.x), int(b.position.y), int(b.size.x), int(b.size.y)]}
	return o
