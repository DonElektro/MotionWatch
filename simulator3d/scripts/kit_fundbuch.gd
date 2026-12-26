extends VBoxContainer
## Fundbuch im Pausenmenü von «Die Karte des Grossvaters» (Besitzer 24.12.2026): alle Funde der Kapitel 1 bis 7 mit ihrem Text;
## was noch fehlt, steht nur als «Noch nicht gefunden» da (kein Name, kein Ort).
## Es liegt IM Pausenmenü (kit_hud.gd _menu) und ersetzt dort den Inhalt: so ist immer nur ein grosses Fenster offen, und der
## Controller (padmap.karten_tick auf hud._menu) bedient es wie das Menü: ✚ / Stick blättert, A auf «×» schliesst.
## Tastatur: Pfeile blättern, Enter auf «×» oder Esc schliesst (zurück ins Pausenmenü). Finger: wischen, «×» antippen.
## Gebaut wird erst beim Öffnen, abgebaut beim Schliessen (Sparmodus: kostet im Spiel nichts). Was gefunden ist: kit_stand.gd alle_funde().
## Test: werkzeuge/kit_fundbuch_test.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KS = preload("res://scripts/kit_stand.gd")
const TINTE := Color(0.27, 0.17, 0.1)
const PAPIER := Color(0.92, 0.88, 0.76, 0.97)

var kit
var zu := Callable()                    # what «×» and Esc do (kit_hud.gd fundbuch(false))
var rolle: ScrollContainer
var liste: VBoxContainer
var zu_btn: Button
var gefunden := 0
var gesamt := 0


func _init(k) -> void:
	kit = k
	name = "fundbuch"
	add_theme_constant_override("separation", 10)


func _ready() -> void:
	var kopf := HBoxContainer.new()
	add_child(kopf)
	var titel := _text(T.t("Fundbuch"), 22, Color(1, 0.9, 0.7))
	titel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(titel)
	preload("res://scripts/kacheln_fenster.gd").titel(titel)
	var zahl := _text("", 15, Color(0.85, 0.88, 0.92))
	kopf.add_child(zahl)
	zu_btn = Button.new()
	zu_btn.name = "zu"
	zu_btn.text = "×"
	zu_btn.tooltip_text = T.t("Schliessen")
	zu_btn.custom_minimum_size = Vector2(48, 48)
	zu_btn.add_theme_font_size_override("font_size", 24)
	zu_btn.pressed.connect(func(): zu.call())
	kopf.add_child(zu_btn)
	rolle = ScrollContainer.new()
	rolle.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	rolle.follow_focus = true
	add_child(rolle)
	liste = VBoxContainer.new()
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	liste.mouse_filter = Control.MOUSE_FILTER_PASS
	liste.add_theme_constant_override("separation", 8)
	rolle.add_child(liste)
	_fuellen()
	zahl.text = T.t("%d von %d gefunden") % [gefunden, gesamt]


func _text(s: String, sz: int, col: Color) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _fuellen() -> void:
	var da: Dictionary = KS.alle_funde(kit)
	for n in KS.KAPITEL:
		var pfad := "res://scripts/kit_k%d_daten.gd" % n
		if not ResourceLoader.exists(pfad):
			continue
		var K: Dictionary = load(pfad).get_script_constant_map()
		var F: Dictionary = K.get("FUNDE", {})
		if F.is_empty():
			continue
		var hier: Array = da.get(str(n), [])
		var kopf: String = T.t("Kapitel %d") % n
		if not hier.is_empty() or n == int(kit.kapitel):       # (the title only where one has been)
			kopf += " · " + kit.tx(str(K.get("TITEL", "")))
		var h := _text(kopf, 17, Color(1, 0.86, 0.55))
		h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		h.set_meta("k_roh", kopf)                              # («Kacheln»: a heading like on the page)
		liste.add_child(h)
		for id in F:
			gesamt += 1
			var gef: bool = str(id) in hier
			if gef:
				gefunden += 1
			_eintrag("%d_%s" % [n, id], F[id], _lang(K, str(id)), gef)


func _lang(K: Dictionary, id: String) -> Array:
	"""the text to read again: the diary pages (Kapitel 6), the letter and its answer (Kapitel 5)"""
	if K.has("TAGEBUCH") and (K["TAGEBUCH"] as Dictionary).has(id):
		return (K["TAGEBUCH"][id] as Array).slice(1)
	if id == "brief" and K.has("BRIEF"):
		return K["BRIEF"] + K.get("ANTWORT", [])
	return []


func _eintrag(id: String, f: Array, lang: Array, gef: bool) -> void:
	var p := PanelContainer.new()
	p.name = id
	p.set_meta("gefunden", gef)
	p.mouse_filter = Control.MOUSE_FILTER_PASS                # (a finger on it still scrolls)
	var ruhig := UI.box(PAPIER, Color(0.45, 0.3, 0.18, 0.9), 6, 12, 1) if gef else UI.box(Color(1, 1, 1, 0.05), Color(1, 1, 1, 0.16), 6, 10, 1)
	var fokus := UI.box(ruhig.bg_color, Color(1, 0.75, 0.3), 6, 12 if gef else 10, 3)
	if UI.kacheln:                                            # (kit_hud.gd builds the pages anew when the style changes)
		ruhig = UI.ka_box("panel", UI.KA_RUND, 14)
		fokus = UI.ka_box("panel", UI.KA_RUND, 14)
		fokus.border_color = UI.ka("acc")
		fokus.set_border_width_all(2)
	p.add_theme_stylebox_override("panel", ruhig)
	liste.add_child(p)
	if not gef:
		var fehlt := _text(T.t("Noch nicht gefunden"), 14, Color(0.72, 0.75, 0.8) if not UI.kacheln else UI.ka("mut"))
		p.add_child(fehlt)
		_blaettern(fehlt, p, ruhig, fokus)
		return
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(v)
	var titel := _text(kit.tx(str(f[0])), 17, Color(0.45, 0.22, 0.08) if not UI.kacheln else UI.ka("txt"))
	titel.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(titel)
	for s in [str(f[1])] + lang:
		for teil in _teile(kit.tx(str(s))):
			var l := _text(teil, 15, TINTE if not UI.kacheln else UI.ka("mut"))
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			v.add_child(l)
			_blaettern(l, p, ruhig, fokus)


func _blaettern(l: Label, p: PanelContainer, ruhig: StyleBox, fokus: StyleBox) -> void:
	"""arrows and the controller go from paragraph to paragraph (the list follows), the page of the paragraph gets a bright edge"""
	l.focus_mode = Control.FOCUS_ALL
	l.focus_entered.connect(func(): p.add_theme_stylebox_override("panel", fokus))
	l.focus_exited.connect(func(): p.add_theme_stylebox_override("panel", ruhig))


func _teile(s: String) -> Array:
	"""a long diary page in paragraphs of whole sentences: each fits on a phone held across"""
	var out: Array = []
	for satz in s.split(". "):
		if not out.is_empty():
			out[-1] += ". "
			if out[-1].length() + satz.length() <= 260:
				out[-1] += satz
				continue
		out.append(satz)
	return out


func anpassen(vs: Vector2) -> void:
	"""as big as the picture allows (phone upright and across, iPad, PC)"""
	rolle.custom_minimum_size = Vector2(minf(vs.x - 56.0, 620.0), maxf(120.0, minf(vs.y - 130.0, 640.0)))
	if UI.kacheln:                                            # (the window has its width from kit_hud.gd)
		rolle.custom_minimum_size.x = 0.0


func _input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and (ev as InputEventKey).keycode == KEY_ESCAPE and is_visible_in_tree():
		get_viewport().set_input_as_handled()                 # (before kit_abenteuer.gd: Esc goes back to the pause menu)
		zu.call()
