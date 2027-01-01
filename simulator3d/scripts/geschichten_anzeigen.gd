extends RefCounted
## Nr. sim-62 «Gamen»: was Maggie, das Hospiz und das Spiel am PC gemeinsam haben. Welche Anzeige gerade nötig ist, sagt
## spiel_anzeigen.gd; hier steht nur, ob diese Regel überhaupt gilt (an), ob man mit dem Finger spielt (finger), der Knopf «II» oben
## rechts (pause_knopf) und wohin «Beenden» führt (ende). Unter «MoveEye testen» bleibt jede Anzeige wie bisher.

const T = preload("res://scripts/i18n.gd")
const Anzeigen = preload("res://scripts/spiel_anzeigen.gd")
const RAND := 8.0                       # «II» steht so weit vom Rand
const FREI_R := 64.0                    # so breit ist der Platz, den «II» oben rechts braucht (mit Abstand)


static func an(main) -> bool:
	var g = main.get("gamen") if main != null else null
	return g != null and is_instance_valid(g) and g.an()


static func zeigt(main, was: String, lage := {}) -> bool:
	"""ausserhalb von «Gamen» immer true"""
	return not an(main) or Anzeigen.an(main, was, lage)


static func finger(main) -> bool:
	"""spielt man mit dem Finger (Touchscreen, Handy-Grösse)? Dann bleiben die Knöpfe zum Spielen"""
	if preload("res://scripts/ui_style.gd").finger() or "--touch" in OS.get_cmdline_user_args():
		return true
	var ha = main.get("handy")
	var ex = main.get("explore")
	return (ha != null and bool(ha.on)) or (ex != null and str(ex.get("device")) == "touch")


static func pause_da(main) -> bool:
	"""«II»: bei «Aus» nur mit dem Finger (am PC gibt es Esc und Start)"""
	return an(main) and (Anzeigen.stufe(main) != "aus" or finger(main))


static func pause_knopf(eltern: Control, cb: Callable) -> Button:
	var b := Button.new()
	b.name = "pause_ii"
	b.text = "II"
	b.tooltip_text = T.t("Pause (Esc)")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(48, 44)
	b.add_theme_font_size_override("font_size", 15)
	preload("res://scripts/erkunden_ruhe.gd").pille(b)
	b.pressed.connect(cb)
	b.visible = false
	eltern.add_child(b)
	return b


static func pause_ort(b: Button, breite: float) -> void:
	b.size = b.get_combined_minimum_size()
	b.position = Vector2(breite - b.size.x - RAND, RAND).floor()


static func fenster(main, zeigen: bool) -> void:
	"""«Fenster zeigen» eines Spiels: auch der Rahmen des Simulators (gamen.gd weiss es an einer Stelle)"""
	if an(main):
		main.gamen.fenster_zeigen(zeigen)


static func ende(main, stop: Callable) -> void:
	"""«Beenden» in der Pause: beim Gamen danach «Spielen»"""
	var g := an(main)
	stop.call()
	if g:
		main.gamen.fenster_zeigen(false)
		main.spielbereich.open()                           # wie bei den Kapiteln, dessen × führt zum Startbild


static func schalter(name_: String, text: String, wert: bool, cb: Callable) -> CheckButton:
	"""ein eigener Schalter für die Seiten der Optionen (spiel_pause.gd angaben["optionen"])"""
	var c := CheckButton.new()
	c.name = name_
	c.text = text
	c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	c.custom_minimum_size = Vector2(0, 44)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.set_pressed_no_signal(wert)
	c.toggled.connect(cb)
	return c
