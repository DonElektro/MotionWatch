extends RefCounted
## «Pflanzen im Spiel» (Nr. sim-37): Aus · Ruhig · Normal (main.pflanzen_spiel, gespeichert, ab Werk Normal). Umschaltbar im
## Pausenmenü der Spiele (padmap.gd pause_schluss, kit_hud.gd) und bei System → Grafik (main_einstellungen.gd).
##   spiel(main)   die EINE Abfrage «wird gespielt» für alle Spiele: welches Spiel läuft ("" = keines). Neues Spiel = eine Zeile dort.
##   stufe(main)   was jetzt gilt: ausserhalb der Spiele und bei der Patrouille mit echter Erkennung immer «normal»
##   setzen(wf)    in jedem Bild von wind_fx.gd: Stärke, Tempo, Flattern; der Wechsel ist dort weich (TRAEGE), nichts springt
##   wahl(main)    die Zeile mit drei Knöpfen für die Pausenmenüs (Maus, Finger, Controller)
## Betrifft nur die Pflanzen-Shader (pflanzen_wind.gdshaderinc): Zelte, Tücher, Fahnen, Wasser, Wetter und Töne lesen main.wind selbst.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

const STUFEN := {"aus": [0.0, 0.0, 0.0], "ruhig": [0.2, 0.25, 0.0], "normal": [1.0, 1.0, 1.0]}     # Stärke, Tempo, Flattern
const NAMEN := [["aus", "Aus"], ["ruhig", "Ruhig"], ["normal", "Normal"]]
const NAME := "Pflanzen im Spiel"
const TIPP := "Wie stark sich Gras, Büsche und Bäume im Wind bewegen, solange du spielst (auch bei «Frei erkunden»). «Aus»: ganz still. «Ruhig»: kleiner und langsamer. Ausserhalb der Spiele und bei der Patrouille mit der echten Erkennung bewegen sie sich immer normal."
const PATROUILLE := "Bei der Patrouille mit der echten Erkennung bewegen sich die Pflanzen immer normal."


static func norm(v) -> String:
	return str(v) if STUFEN.has(str(v)) else "normal"


static func _teil(main, name_: String):
	var n = main.get(name_)
	return n if n != null and is_instance_valid(n) else null


static func spiel(main) -> String:
	"""welches Spiel läuft gerade, "" = keines"""
	for n in ["kit", "maggie", "horror"]:                   # die Karte des Grossvaters · Maggie (auch zu zweit) · Das Hospiz
		var s = _teil(main, n)
		if s != null and bool(s.running):
			return n
	var ab = _teil(main, "abenteuer")                       # die frühere Tour auf der Karte: unterwegs, Nachtlager, Nacht
	if ab != null and bool(ab.shown) and not (ab.R as Dictionary).is_empty() and int(ab.step) in [4, 5, 6]:
		return "tour"
	var g = _teil(main, "game")                             # alle Spielarten des Spiel-Assistenten, am PC und mit Handys
	if g != null and (str(g.round_state) in ["countdown", "play"] or (g.cmp != null and g.cmp.busy())):
		return "runde"
	var lp = _teil(main, "localplay")
	if lp != null and bool(lp.active):
		return "runde"
	var pc = _teil(main, "parcours")
	if pc != null and bool((pc.game as Dictionary).get("on", false)):
		return "parcours"                                   # «Entkomme der Kamera» (die Messung selbst ist kein Spiel)
	var fp = main.get_node_or_null("fp_aufgaben") if main is Node else null
	if fp != null and str(fp.what) != "":
		return "ferienpark"                                 # die Aufgaben im Ferienpark
	var ex = _teil(main, "explore")
	if ex != null and ex.person_on():
		return "erkunden"                                   # «Frei erkunden» (als Figur; Erkunden mit dem Mover ist kein Spiel)
	return ""


static func patrouille_echt(main, welches: String) -> bool:
	"""die Patrouille, bei der die echte Erkennung von MoveEye zählt (auch die Patrouille ohne Spiel)"""
	if welches == "runde" and str(main.game_mode) == "patrol":
		return str(main.patrol_judge) != "sim"
	var p = _teil(main, "patrol")
	return p != null and bool(p.active)


static func stufe(main) -> String:
	var w := spiel(main)
	return "normal" if w == "" or patrouille_echt(main, w) else norm(main.pflanzen_spiel)


static func setzen(wf) -> void:
	if wf.main.get("pflanzen_spiel") == null:               # (Tests mit einer kleinen Welt stellen die Werte selbst)
		return
	var s: Array = STUFEN[stufe(wf.main)]
	wf.staerke = s[0]
	wf.tempo = s[1]
	wf.flattern = s[2]


static func waehlen(main, v) -> void:
	main.pflanzen_spiel = norm(v)
	main._settings_dirty = true


static func wahl(main) -> VBoxContainer:
	"""Name und drei Knöpfe in einer Zeile; zeigen(zeile, main) stellt sie auf den jetzigen Wert (Menüs, die stehen bleiben)"""
	var v := VBoxContainer.new()
	v.name = "pflanzen_spiel"
	v.add_theme_constant_override("separation", 2)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	v.add_child(h)
	var l := Label.new()
	l.text = T.t(NAME)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(56, 0)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	var gruppe := ButtonGroup.new()
	for n in NAMEN:
		var b := Button.new()
		b.name = "pflanzen_" + str(n[0])
		b.text = T.t(str(n[1]))
		b.toggle_mode = true
		b.button_group = gruppe
		b.custom_minimum_size = Vector2(56, 44)
		for st in [["normal", UI.FIELD, UI.LINE], ["hover", UI.FIELD, UI.ACC], ["pressed", UI.ACC, UI.ACC], ["hover_pressed", UI.ACC, UI.ACC]]:
			b.add_theme_stylebox_override(st[0], UI.box(st[1], st[2], 10))
		b.pressed.connect(func(): waehlen(main, n[0]))
		h.add_child(b)
	var hinweis := Label.new()
	hinweis.name = "pflanzen_hinweis"
	hinweis.text = T.t(PATROUILLE)
	hinweis.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hinweis.add_theme_font_size_override("font_size", 12)
	hinweis.add_theme_color_override("font_color", UI.MUT)
	v.add_child(hinweis)
	zeigen(v, main)
	return v


static func zeigen(v: Control, main) -> void:
	for n in NAMEN:
		(v.find_child("pflanzen_" + str(n[0]), true, false) as Button).set_pressed_no_signal(norm(main.pflanzen_spiel) == str(n[0]))
	(v.find_child("pflanzen_hinweis", true, false) as Label).visible = patrouille_echt(main, spiel(main))
