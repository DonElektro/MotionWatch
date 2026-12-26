extends Container
## Stil «Kacheln» (Nr. sim-35): der Inhalt einer Kachel mit Bild (Spiel-Assistent, Entdeckungsbuch) oder nur mit Text (Auswahl): oben das Bild
## über die ganze Breite (Meta «k_bild_oben»), darunter die Texte. Ein Feld allein in seiner Reihe («k_breit») hat das Bild links.
## hoehe() sagt dem Gitter (kachel_gitter.gd) die Höhe, wie kachel_feld.gd.

const Feld = preload("res://scripts/kachel_feld.gd")
const RAND := 14.0
const H_MIN := 64.0

var verhaeltnis := 0.5625               # height : width of the picture


func _notification(what: int) -> void:
	if what == NOTIFICATION_SORT_CHILDREN:
		_ordnen()


func _bild() -> Control:
	var c: Control = get_child(0) if get_child_count() > 0 else null
	return c if c != null and c.has_meta("k_bild_oben") else null


func _texte() -> Array:
	var b := _bild()
	return get_children().filter(func(c): return c is Control and c.visible and c != b)


func _links(w: float) -> float:
	"""the width of the picture when it stands on the left (a field alone in its row), else 0"""
	return minf(200.0, w * 0.38) if _bild() != null and bool(get_parent().get_meta("k_breit", false)) else 0.0


static func teil_h(c: Control, w: float) -> float:
	return Feld.text_h(c, w) if c is Label else c.get_combined_minimum_size().y


func _texte_h(w: float) -> float:
	var h := 0.0
	for c in _texte():
		h += teil_h(c, w) + 2.0
	return h


func hoehe(w: float) -> float:
	var l := _links(w)
	if l > 0.0:
		return maxf(l * verhaeltnis, _texte_h(w - l - 2 * RAND) + 2 * RAND)
	if _bild() == null:
		return maxf(H_MIN, _texte_h(w - 2 * RAND) + 2 * RAND)
	return w * verhaeltnis + 10.0 + _texte_h(w - 2 * RAND) + RAND


func _ordnen() -> void:
	var b := _bild()
	var l := _links(size.x)
	var x := RAND
	var y := RAND
	if b != null:
		var r := Rect2(0, 0, l, size.y) if l > 0.0 else Rect2(0, 0, size.x, size.x * verhaeltnis)
		fit_child_in_rect(b, r)
		x = l + RAND
		y = RAND if l > 0.0 else r.size.y + 10.0
	var w := size.x - x - RAND
	for c in _texte():
		var h := teil_h(c, w)
		fit_child_in_rect(c, Rect2(x, y, w, h))
		y += h + 2.0
