extends BoxContainer
## Stil «Kacheln» (Nr. sim-34, wie MoveEye html.mw-kacheln): ein Feld. Das Skript hängt an einer gewöhnlichen HBox / VBox und tut in den
## anderen Stilen nichts (dann ordnet die Box ihre Teile wie immer). Nur in «Kacheln» setzt es dieselben Teile anders hin – es kommt
## nichts dazu und nichts geht weg:
##   schalter  (HBox: [Symbol] · Text · Schalter)   Schalter oben rechts, Text unten; ein = helles Feld mit dunkler Schrift
##   zeile     (VBox: Name über Auswahl / Regler)   Feld über die ganze Breite
##   kurz      (VBox in einem Knopf: Symbol · Name · Zeile)   die kleinen Kacheln des Schnellzugriffs
##   kachel    (HBox in einem Knopf: Symbol · Texte · ›)   Symbol oben links, › oben rechts, Name und höchstens zwei Zeilen unten
## Ein Feld allein in seiner Reihe («breit») legt seine Teile nebeneinander. hoehe() sagt dem Gitter (kachel_gitter.gd) die Höhe.

const UI = preload("res://scripts/ui_style.gd")
const RAND := 14.0
const H_FELD := 116.0
const H_KACHEL := 124.0
const H_BREIT := 64.0
const KURZ := 14.0                      # «kurz»: 10 links, 4 rechts (mit Rollbalken fehlten «Dämmerung» und «wegschicken» 1 bis 3 Punkte)

var art := "zeile"
var _press := Vector2.INF
var _an := false
var _gefaerbt := false                  # (the text colour is set once per state: every change of it asks for a new layout)
static var laeufe := 0                  # layouts done (test: nothing moves any more once it stands)


func _notification(what: int) -> void:
	if not UI.kacheln:
		return
	if what == NOTIFICATION_SORT_CHILDREN:
		_ordnen()
	elif what == NOTIFICATION_DRAW and not (art in ["kachel", "kurz"]):
		draw_style_box(UI.ka_box("an" if art == "schalter" and _an else ("karte_aus" if art == "schalter" else "panel")), Rect2(Vector2.ZERO, size))


func _sicht() -> Array:
	return get_children().filter(func(c): return c is Control and c.visible and not c.has_meta("k_info"))


func _info() -> Control:
	"""Nr. sim-63: das ⓘ eines Schalters (seiten_inhalt.gd info_knopf), links neben dem Schalter"""
	for c in get_children():
		if c.has_meta("k_info"):
			return c
	return null


func breit() -> bool:
	return bool((get_parent() if art in ["kachel", "kurz"] else self).get_meta("k_breit", false))


static func text_h(l: Control, w: float) -> float:
	"""the height a text needs at this width (a box of labels: all of them)"""
	if l is Label:
		l.size.x = w
		return maxf(l.get_minimum_size().y, l.custom_minimum_size.y)   # (not the combined one: its cache is from the old width)
	var h := 0.0
	for c in l.get_children():
		if c is Label and c.visible and c.text != "":
			h += text_h(c, w)
	return h


func hoehe(w: float) -> float:
	var t := _sicht()
	match art:
		"schalter":
			var sw: Control = t.back()
			var tx: Control = t[t.size() - 2]
			var sy: float = (0.0 if t.size() < 3 else 34.0) + (0.0 if _info() == null else 44.0)
			if breit():
				return maxf(H_BREIT, text_h(tx, w - 2 * RAND - 12.0 - sw.get_combined_minimum_size().x - sy) + 2 * RAND)
			return maxf(H_FELD, 2 * RAND + sw.get_combined_minimum_size().y + 12.0 + text_h(tx, w - 2 * RAND))
		"kachel":
			if breit():
				return maxf(72.0, text_h(t[1], w - 2 * RAND - 26.0 - 14.0 - 30.0) + 2 * RAND)
			return maxf(H_KACHEL, 2 * RAND + 26.0 + 14.0 + text_h(t[1], w - 2 * RAND))
		"kurz":
			if breit():
				return 56.0
			return maxf(88.0, 20.0 + 22.0 + 6.0 + text_h(t[1], w - KURZ) + (text_h(t[2], w - KURZ) if t[2].text != "" else 0.0))
	var h := 2 * RAND - 4.0
	for c in t:
		h += _zeile_h(c, w - 2 * RAND) + 4.0
	return h


func _zeile_h(c: Control, w: float) -> float:
	if c is Label:
		return text_h(c, w)
	if c is HBoxContainer:                                  # a slider: [Symbol] · Name · Wert
		var rest := w
		var knopf := 0.0                                      # (Nr. sim-63: das ⓘ neben dem Namen)
		var lb: Label = null
		for x in c.get_children():
			if x is Label and x.autowrap_mode != TextServer.AUTOWRAP_OFF:
				lb = x
			else:
				rest -= x.get_combined_minimum_size().x + 4.0
				if x.has_meta("k_info"):
					knopf = x.get_combined_minimum_size().y
		return maxf(c.get_combined_minimum_size().y if lb == null else 0.0, maxf(knopf, text_h(lb, rest)) if lb != null else 0.0)
	return c.get_combined_minimum_size().y


func _ordnen() -> void:
	laeufe += 1
	var t := _sicht()
	if t.is_empty():
		return
	var g := size
	if art == "zeile":
		var h := hoehe(g.x)
		if absf(custom_minimum_size.y - h) > 0.5:
			custom_minimum_size.y = h
		var y := RAND
		for c in t:
			var ch := _zeile_h(c, g.x - 2 * RAND)
			fit_child_in_rect(c, Rect2(RAND, y, g.x - 2 * RAND, ch))
			y += ch + 4.0
	elif art == "kurz":
		var a := text_h(t[1], g.x - (64.0 if breit() else KURZ))
		var b := text_h(t[2], g.x - (64.0 if breit() else KURZ)) if t[2].text != "" else 0.0
		if breit():
			fit_child_in_rect(t[0], Rect2(RAND, (g.y - 22.0) / 2.0, 22, 22))
			fit_child_in_rect(t[1], Rect2(50, (g.y - a - b) / 2.0, g.x - 64.0, a))
			fit_child_in_rect(t[2], Rect2(50, (g.y - a - b) / 2.0 + a, g.x - 64.0, b))
		else:
			fit_child_in_rect(t[0], Rect2(10, 10, 22, 22))
			fit_child_in_rect(t[1], Rect2(10, g.y - 10.0 - a - b, g.x - KURZ, a))
			fit_child_in_rect(t[2], Rect2(10, g.y - 10.0 - b, g.x - KURZ, b))
	elif art == "schalter":
		if not _gefaerbt or (schalter() != null and schalter().button_pressed != _an):
			_farbe()
		var sw: Control = t.back()
		var tx: Control = t[t.size() - 2]
		var ss := sw.get_combined_minimum_size()
		var ic: Control = t[0] if t.size() > 2 else null
		var inf := _info()
		if inf != null:
			fit_child_in_rect(inf, Rect2(g.x - RAND - ss.x - 46.0, (g.y - 44.0) / 2.0 if breit() else RAND + (ss.y - 44.0) / 2.0, 44, 44))
		if breit():
			var x0 := RAND + (34.0 if ic != null else 0.0)
			fit_child_in_rect(sw, Rect2(g.x - RAND - ss.x, (g.y - ss.y) / 2.0, ss.x, ss.y))
			var w1 := g.x - x0 - RAND - ss.x - 12.0 - (0.0 if inf == null else 44.0)
			var h1 := text_h(tx, w1)
			fit_child_in_rect(tx, Rect2(x0, (g.y - h1) / 2.0, w1, h1))
			if ic != null:
				fit_child_in_rect(ic, Rect2(RAND, (g.y - 24.0) / 2.0, 24, 24))
		else:
			fit_child_in_rect(sw, Rect2(g.x - RAND - ss.x, RAND, ss.x, ss.y))
			var h2 := text_h(tx, g.x - 2 * RAND)
			fit_child_in_rect(tx, Rect2(RAND, g.y - RAND - h2, g.x - 2 * RAND, h2))
			if ic != null:
				fit_child_in_rect(ic, Rect2(RAND, RAND + 2.0, 24, 24))
	else:                                                   # (this box fills its button)
		var ic: Control = t[0]
		var tx: Control = t[1]
		var ar: Control = t[2] if t.size() > 2 else null
		if breit():
			var w1 := g.x - 2 * RAND - 26.0 - 14.0 - 30.0
			var h1 := text_h(tx, w1)
			fit_child_in_rect(ic, Rect2(RAND, (g.y - 26.0) / 2.0, 26, 26))
			fit_child_in_rect(tx, Rect2(RAND + 40.0, (g.y - h1) / 2.0, w1, h1))
			if ar != null:
				fit_child_in_rect(ar, Rect2(g.x - RAND - 16.0, (g.y - 18.0) / 2.0, 16, 18))
		else:
			var h2 := text_h(tx, g.x - 2 * RAND)
			fit_child_in_rect(ic, Rect2(RAND, RAND, 26, 26))
			fit_child_in_rect(tx, Rect2(RAND, g.y - RAND - h2, g.x - 2 * RAND, h2))
			if ar != null:
				fit_child_in_rect(ar, Rect2(g.x - RAND - 14.0, RAND + 4.0, 16, 18))


# ---- a switch field: bright while it is on, the whole field is the target -----------------------------------------------------
func schalter() -> BaseButton:
	for c in get_children():
		if c is CheckButton or c is CheckBox:
			return c
	return null


func _farbe() -> void:
	var s := schalter()
	if s == null:
		return
	_an = s.button_pressed
	_gefaerbt = true
	for c in get_children():
		if c is Label:
			c.add_theme_color_override("font_color", UI.farbe("an_t" if _an else "txt"))
	queue_redraw()


func stand() -> void:
	"""the switch was drawn: follow its state (also when it was set without a signal)"""
	var s := schalter()
	if UI.kacheln and s != null and s.button_pressed != _an:
		_farbe.call_deferred()


func _gui_input(ev: InputEvent) -> void:
	if not UI.kacheln or art != "schalter" or not (ev is InputEventMouseButton) or ev.button_index != MOUSE_BUTTON_LEFT:
		return
	if ev.pressed:
		_press = ev.global_position
	elif _press.distance_to(ev.global_position) < 10.0:     # (a swipe scrolls, it does not switch)
		var s := schalter()
		if s != null and not s.disabled:
			s.button_pressed = not s.button_pressed
