extends Control
## Das Trick-Rad (Besitzer 29.11.2026, «Hund steuern»): Taste / Knopf halten → Rad, mit Stick, Tasten oder Maus wählen,
## loslassen = Trick. Tippen auf ein Feld wählt auch (Touch). Gezeichnet (keine Bilder), die Felder aus hund_tricks.gd.

var eintraege: Array = []            # [[id, Name, Zeichen], …]
var wahl := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP


func waehle_richtung(dir: Vector2) -> void:
	if eintraege.is_empty():
		return
	var n := eintraege.size()
	var a := fposmod(atan2(dir.x, -dir.y), TAU)            # 0 = oben, im Uhrzeigersinn
	var i := int(round(a / (TAU / n))) % n
	var id: String = eintraege[i][0]
	if id != wahl:
		wahl = id
		queue_redraw()


func _gui_input(ev: InputEvent) -> void:
	var p := Vector2.ZERO
	if ev is InputEventScreenTouch or ev is InputEventScreenDrag or ev is InputEventMouseMotion or ev is InputEventMouseButton:
		p = ev.position - size * 0.5
		if p.length() > size.x * 0.12:
			waehle_richtung(p)
	if (ev is InputEventMouseButton and not ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT) or (ev is InputEventScreenTouch and not ev.pressed):
		var h = get_parent().get_parent()                     # (CanvasLayer → erkunden_hund.gd)
		if h != null and h.has_method("rad_klick"):
			h.rad_klick(wahl if p.length() > size.x * 0.12 else "")
		accept_event()


func _draw() -> void:
	var c := size * 0.5
	var r := size.x * 0.5
	var n := maxi(1, eintraege.size())
	draw_circle(c, r, Color(0.05, 0.07, 0.09, 0.82))
	var f := get_theme_default_font()
	for i in range(n):
		var a0 := -PI * 0.5 + (float(i) - 0.5) * TAU / n
		var a1 := a0 + TAU / n
		var on: bool = eintraege[i][0] == wahl
		if on:
			var pts := PackedVector2Array([c])
			for k in range(9):
				var a := lerpf(a0, a1, float(k) / 8.0)
				pts.append(c + Vector2(cos(a), sin(a)) * (r - 2.0))
			draw_colored_polygon(pts, Color(0.2, 0.5, 0.95, 0.85))
		draw_polyline(PackedVector2Array([c + Vector2(cos(a0), sin(a0)) * r * 0.3, c + Vector2(cos(a0), sin(a0)) * r]), Color(1, 1, 1, 0.25), 1.5)
		var am := (a0 + a1) * 0.5
		var tp := c + Vector2(cos(am), sin(am)) * r * 0.66
		var nm: String = eintraege[i][1]
		var fs := int(clampf(r * 0.085, 11.0, 16.0))
		var w := f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(f, tp - Vector2(w * 0.5, -fs * 0.35), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1))
	draw_circle(c, r * 0.28, Color(0.1, 0.13, 0.17, 0.95))
	var tt: String = preload("res://scripts/i18n.gd").t("Tricks")
	if wahl != "":
		for e in eintraege:
			if e[0] == wahl:
				tt = e[1]
	var fs2 := int(clampf(r * 0.1, 12.0, 18.0))
	var w2 := f.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs2).x
	draw_string(f, c - Vector2(w2 * 0.5, -fs2 * 0.35), tt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs2, Color(0.85, 0.92, 1.0))
	draw_arc(c, r - 1.0, 0, TAU, 64, Color(1, 1, 1, 0.35), 2.0, true)
