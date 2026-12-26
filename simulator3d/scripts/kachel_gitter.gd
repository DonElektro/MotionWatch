extends Container
## Stil «Kacheln» (Nr. sim-34): Felder in Spalten wie MoveEye (main .mgl): 2 Spalten, ab 700 Punkten 3, ab 1100 Punkten 4; Lücke 10. Das
## letzte Feld einer Reihe füllt den Rest (keine Lücke); ein Feld allein in seiner Reihe = «breit» (Meta «k_breit», kachel_feld.gd).
## kacheln.gd setzt das Gitter ein und nimmt es beim Zurückschalten wieder weg; die Reihenfolge der Kinder bleibt.

const LUECKE := 10.0

var schmal := 2                        # columns in a narrow place
var _h := 0.0


func _get_minimum_size() -> Vector2:
	return Vector2(0, _h)


func _notification(what: int) -> void:
	if what == NOTIFICATION_SORT_CHILDREN:
		_ordnen()


func spalten() -> int:
	return 4 if size.x >= 1100.0 else (3 if size.x >= 700.0 else schmal)


func aufnehmen(c: Control) -> void:
	c.visibility_changed.connect(_zeigen)


func loslassen(c: Control) -> void:
	c.visibility_changed.disconnect(_zeigen)


func _zeigen() -> void:
	var v := false
	for c in get_children():
		v = v or (c as Control).visible
	if v != visible:
		visible = v
	queue_sort()


func _ordnen() -> void:
	var fs := get_children().filter(func(c): return c is Control and c.visible)
	var n := spalten()
	var cw := (size.x - LUECKE * (n - 1)) / n
	var y := 0.0
	var i := 0
	while i < fs.size():
		var m := 1                                          # (Meta «k_voll»: a whole row for itself, e.g. the blue main button)
		while m < n and i + m < fs.size() and not fs[i].has_meta("k_voll") and not fs[i + m].has_meta("k_voll"):
			m += 1
		var reihe := fs.slice(i, i + m)
		var x := 0.0
		var rh := 0.0
		var ws := []
		for k in reihe.size():
			var f: Control = reihe[k]
			var span: int = n - k if k == reihe.size() - 1 else 1
			var w := cw * span + LUECKE * (span - 1)
			ws.append(w)
			f.set_meta("k_breit", span == n and n > 1)
			var innen: Control = f.get_meta("k_innen", f)
			rh = maxf(rh, innen.hoehe(w) if innen.has_method("hoehe") else f.get_combined_minimum_size().y)
		for k in reihe.size():
			fit_child_in_rect(reihe[k], Rect2(x, y, ws[k], rh))
			var innen2: Node = (reihe[k] as Control).get_meta("k_innen", reihe[k])
			if innen2 is Container:
				(innen2 as Container).queue_sort()
			x += ws[k] + LUECKE
		y += rh + LUECKE
		i += m
	y = maxf(0.0, y - LUECKE)
	if absf(y - _h) > 0.5:
		_h = y
		update_minimum_size()
