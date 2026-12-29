extends RefCounted
## Nr. sim-62: die kurzen Optionen in der Pause (spiel_pause.gd): Spiel · Steuerung · Bild · Ton · Anzeigen. Nichts davon wird hier
## gespeichert: jede Zeile zeigt und setzt eine bestehende Einstellung über ihre id (main.control_set). Alles Weitere steht unter
## «MoveEye testen», dorthin führt die unterste Zeile.
##   schalter() · wahl() · regler()   eine Zeile zu einer id, mit kurzem Namen
## Eigene Bedienelemente eines Spiels (angaben["optionen"][Seite]) stehen auf ihrer Seite zuoberst.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Pflanzen = preload("res://scripts/pflanzen_spiel.gd")
const SEITEN := [["spiel", "Spiel", "flag"], ["steuerung", "Steuerung", "pad"], ["bild", "Bild", "eye"], ["ton", "Ton", "note"], ["anzeigen", "Anzeigen", "target"]]


static func bauen(p) -> void:
	var v: Control = p.gitter(p.neue_seite("optionen", T.t("Optionen")))
	for s in SEITEN:
		var n := str(s[0])
		var t := T.t(str(s[1]))
		t = t.left(1).to_upper() + t.substr(1)
		var b: Button = p.knopf(v, t, str(s[2]), func(): p.zeige(n), false, true)
		b.name = "steuerung" if n == "steuerung" else "opt_" + n
		p._woher[n] = b
		var sv: VBoxContainer = p.neue_seite(n, t)
		for c in p.angaben.get("optionen", {}).get(n, []):
			sv.add_child(c)
	_wechsel(p, v)
	_spiel(p, p.seiten["spiel"])
	_steuerung(p, p.seiten["steuerung"])
	_bild(p, p.seiten["bild"])
	_ton(p, p.seiten["ton"])
	_anzeigen(p, p.seiten["anzeigen"])


# ---- die Seiten ------------------------------------------------------------------------------------------------------------------------
static func _wechsel(p, v: Control) -> void:
	"""jederzeit zum ganzen Simulator und zurück (Besitzer 29.12.2026)"""
	var m = p.main
	var b: Button = p.knopf(v, "", "wrench", func():
		if m.gamen == null:
			return
		if m.start_wahl != "gamen":
			m.gamen.waehlen("gamen")
			p.auffrischen()
			return
		p._ruf("ende")                                       # zuerst das Spiel: sonst läge der Simulator unsichtbar dahinter
		m.gamen.waehlen("testen"))
	b.name = "modus_wechseln"
	p._frisch.append(func(): b.text = (T.t("Zu «MoveEye testen»") + "\n" + T.t("Beendet das Spiel und zeigt den ganzen Simulator.")) if m.start_wahl == "gamen" \
			else (T.t("Zu «Gamen»") + "\n" + T.t("Beim Spielen ist nur das Spiel im Bild.")))


static func _spiel(p, v: VBoxContainer) -> void:
	var m = p.main
	if p.art() == "erkunden":
		var EP = load("res://scripts/explore_person.gd")
		if bool(m.ex_schnell):
			wahl(p, v, "ex_ptempo", T.t("Rennen beim Erkunden"), EP.TEMPI.map(func(x): return [EP._num(float(x)), EP._num(float(x))]))
		schalter(p, v, "ex_kraft_echt", T.t("Kraft, Hunger, Durst und Kälte wie in echt"))
		schalter(p, v, "ex_blinki", T.t("Blinki kommt mit"))
	else:
		schalter(p, v, "blinki_on", T.t("Blinki im Rundgang zeigen"))


static func _steuerung(p, v: VBoxContainer) -> void:
	var m = p.main
	var l: Label = p.text(v, "", 14, UI.TXT)
	l.name = "steuerung_text"
	p._frisch.append(func():
		var t = p.angaben.get("text")
		l.text = str(t.call()) if t is Callable and t.is_valid() else ""
		l.visible = l.text != "")
	var y: CheckButton = m.padmap.y_schalter()
	v.add_child(y)
	p._frisch.append(func(): y.set_pressed_no_signal(bool(m.pad_inv_y)))
	schalter(p, v, "pad_swap", T.t("Sticks tauschen"))
	schalter(p, v, "pad_rumble", T.t("Vibration"))
	regler(p, v, "pad_sens", T.t("Empfindlichkeit beim Umschauen"), 0.3, 2.5, 0.1, " ×")


static func _bild(p, v: VBoxContainer) -> void:
	var m = p.main
	var w := Pflanzen.wahl(m)
	v.add_child(w)
	p._frisch.append(func(): Pflanzen.zeigen(w, m))
	var hoch: bool = str(m.grafik_mode) in ["hoch", "ultra"]     # Hoch und Ultra brauchen einen Neustart: nie mitten im Spiel
	if hoch:
		p.text(v, T.t("Grafik") + ": " + ("Ultra" if m.grafik_mode == "ultra" else "Hoch"), 15, UI.TXT).name = "grafik_mode"
	else:
		wahl(p, v, "grafik_mode", T.t("Grafik"), [["auto", T.t("Automatisch")], ["lite", "Lite"], ["normal", T.t("Normal")]])
	p.text(v, T.t("«Hoch» und «Ultra» starten den Simulator neu. Du findest sie unter «MoveEye testen»."), 13)
	schalter(p, v, "cam_wippen", T.t("Ansicht wippt beim Gehen (Spielfigur)"))
	wahl(p, v, "reduce_motion", T.t("Bewegung reduzieren"), [["auto", T.t("Wie das System")], ["an", T.t("Ein")], ["aus", T.t("Aus")]])


static func _ton(p, v: VBoxContainer) -> void:
	schalter(p, v, "st_musik", T.t("Musik"))
	for e in [["st_vol_musik", "Lautstärke Musik"], ["st_vol_eff", "Effekte"], ["st_vol_umg", "Umgebung"], ["st_vol_ui", "Menü-Klicks"]]:
		regler(p, v, e[0], T.t(str(e[1])), 0.0, 100.0, 5.0, " %")
	wahl(p, v, "stimme_modus", T.t("Stimme"), [["an", T.t("Ein")], ["aus", T.t("Aus")], ["untertitel", T.t("nur Untertitel")]])


static func _anzeigen(p, v: VBoxContainer) -> void:
	var m = p.main
	wahl(p, v, "spiel_anzeigen", T.t("Ziel, Kompass und mehr"), [["auto", T.t("Automatisch")], ["immer", T.t("Immer")], ["aus", T.t("Aus")]])
	p.text(v, T.t("Automatisch: nur wenn nötig, zum Beispiel bei einem neuen Ziel oder wenn du stehen bleibst. Untertitel und Warnungen bleiben immer."), 13)
	if p.art() == "erkunden":
		var b := _schalter(p, v, T.t("Fenster des Simulators zeigen"), func(an): m.gamen.fenster_zeigen(an))
		b.name = "fenster_zeigen"
		p._frisch.append(func():
			b.visible = m.gamen != null and m.gamen.an()
			b.set_pressed_no_signal(m.gamen != null and m.gamen.an() and not m.gamen.versteckt()))
	var h: Label = p.text(v, T.t("Gilt beim «Gamen». Unter «MoveEye testen» siehst du immer alle Anzeigen."), 13)
	p._frisch.append(func(): h.visible = m.start_wahl != "gamen")


# ---- eine Zeile zu einer id --------------------------------------------------------------------------------------------------------------
static func lesen(m, id: String):
	for c in m.controls:
		if c.id == id and c.get("get") != null:
			return c["get"].call()
	return m.get(id)


static func setzen(m, id: String, wert) -> void:
	if not bool(m.control_set(id, wert).get("ok", false)):   # (ohne eigenen Regler: der Wert selbst)
		m.set(id, wert)
		m._settings_dirty = true


static func _schalter(_p, v: Control, name_: String, cb: Callable) -> CheckButton:
	var b := CheckButton.new()
	b.text = name_
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.custom_minimum_size = Vector2(0, 44)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.toggled.connect(cb)
	v.add_child(b)
	return b


static func schalter(p, v: Control, id: String, name_: String) -> CheckButton:
	var m = p.main
	var b := _schalter(p, v, name_, func(an): setzen(m, id, an))
	b.name = id
	p._frisch.append(func(): b.set_pressed_no_signal(bool(lesen(m, id))))
	return b


static func wahl(p, v: Control, id: String, name_: String, werte: Array) -> VBoxContainer:
	"""Name, darunter ein Knopf je Wert (keine Klappliste: die geht mit Controller und Finger schlecht)"""
	var m = p.main
	var o := VBoxContainer.new()
	o.name = id
	o.add_theme_constant_override("separation", 4)
	v.add_child(o)
	p.text(o, name_, 15, UI.TXT)
	var h := HFlowContainer.new()                            # (lange Übersetzungen am Handy: der letzte Knopf rutscht auf die nächste Zeile)
	for s in ["h_separation", "v_separation"]:
		h.add_theme_constant_override(s, 4)
	o.add_child(h)
	var gruppe := ButtonGroup.new()
	var knoepfe := {}
	for w in werte:
		var b := Button.new()
		b.name = id + "_" + str(w[0]).replace(".", "_").replace(",", "_")
		b.text = str(w[1])
		b.toggle_mode = true
		b.button_group = gruppe
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		b.custom_minimum_size = Vector2(52, 44)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for st in [["normal", UI.FIELD, UI.LINE], ["hover", UI.FIELD, UI.ACC], ["pressed", UI.ACC, UI.ACC], ["hover_pressed", UI.ACC, UI.ACC]]:
			b.add_theme_stylebox_override(st[0], UI.box(st[1], st[2], 10))
		var wert = w[0]
		b.pressed.connect(func(): setzen(m, id, wert))
		h.add_child(b)
		knoepfe[str(w[0])] = b
	p._frisch.append(func():
		var jetzt := str(lesen(m, id))
		for k in knoepfe:
			knoepfe[k].set_pressed_no_signal(k == jetzt))
	return o


static func regler(p, v: Control, id: String, name_: String, von: float, bis: float, schritt: float, einheit := "") -> HSlider:
	var m = p.main
	var h := HBoxContainer.new()
	v.add_child(h)
	p.text(h, name_, 15, UI.TXT)
	var zahl := Label.new()
	zahl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	zahl.add_theme_font_size_override("font_size", 14)
	zahl.add_theme_color_override("font_color", UI.MUT)
	h.add_child(zahl)
	var s := HSlider.new()
	s.name = id
	s.min_value = von
	s.max_value = bis
	s.step = schritt
	s.custom_minimum_size = Vector2(120, 32)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(s)
	var zeig := func(x: float): zahl.text = (("%.1f" % x) if schritt < 1.0 else str(int(x))) + einheit
	s.value_changed.connect(func(x: float):
		setzen(m, id, x)
		zeig.call(x))
	p._frisch.append(func():
		s.set_value_no_signal(float(lesen(m, id)))
		zeig.call(s.value))
	return s
