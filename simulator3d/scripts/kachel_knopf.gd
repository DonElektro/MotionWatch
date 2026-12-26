extends "res://scripts/kachel_feld.gd"
## Stil «Kacheln» (Nr. sim-35): das Feld «kachel» in einem gewöhnlichen Knopf (kacheln_fenster.gd). flach = niedrig, Symbol und Text
## nebeneinander, auch wenn mehrere in einer Reihe stehen (Handy quer).

const H_FLACH := 56.0

var flach := false


func breit() -> bool:
	return flach or super()


func _ordnen() -> void:
	super()
	var t := _sicht()
	if flach and t.size() == 2:                             # (without the › the text has the whole rest)
		var w := size.x - 2 * RAND - 40.0
		var h := text_h(t[1], w)
		fit_child_in_rect(t[1], Rect2(RAND + 40.0, (size.y - h) / 2.0, w, h))


func hoehe(w: float) -> float:
	if flach:
		return maxf(H_FLACH, text_h(_sicht()[1], w - 2 * RAND - 26.0 - 14.0) + 16.0)
	return super(w)
