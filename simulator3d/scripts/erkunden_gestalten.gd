extends CanvasLayer
## «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026): das Fenster «Figur gestalten». Knopf «🎨 Figur» in der
## Erkunden-Leiste (als Figur), Taste I, Steuerbefehl {"action": "explore", "gestalten": true | false, "figur": {…}}.
##   * Reiter Person · Gesicht · Haare · Hut · Kleider · Ausrüstung · Unterwegs (Begleiter Maggie / Blinki, MoveEye sieht die Figur, Auge-Symbol)
##   * jede Wahl gilt sofort: die Figur wird neu gebaut (explore_person.figur_setzen) und steht als Vorschau vor der Kamera
##     (Porträt von vorn, bei Gesicht / Haare / Hut nah am Kopf, lebend in der Welt - so wie MoveEye sie sieht), gespeichert in main.ex_figur
##   * PC / iPad quer: das Fenster rechts, die Figur links daneben; Handy hochkant: das Fenster unten, die Figur oben
##   * «Zufall», «Zurücksetzen», «Fertig» (Esc)
## Farben als Felder, Nase / Kinn / Wangen / Augen als Schieber, alles andere als Knöpfe (Daumen-gross auf dem Handy). Texte in 5 Sprachen (T.t).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const EF = preload("res://scripts/erkunden_figur.gd")
const FK = preload("res://scripts/figur_kopf.gd")
const RS = preload("res://scripts/erkunden_rucksack.gd")
const AbD = preload("res://scripts/bergtal_abenteuer_daten.gd")

const REITER := [["person", "Person"], ["gesicht", "Gesicht"], ["kopf", "Haare"], ["hut", "Hut"], ["kleider", "Kleider"], ["ausruestung", "Ausrüstung"], ["rucksack", "Rucksack"], ["unterwegs", "Unterwegs"], ["welt", "Welt"]]
const INHALT := {"person": [["sex", "Geschlecht"], ["alter", "Alter"], ["groesse", "Grösse"], ["bau", "Statur"]],
		"gesicht": [["gesicht", "Gesicht"], ["r_nase", "Nase"], ["r_kinn", "Kinn"], ["r_wangen", "Wangen"], ["r_augen", "Augen"], ["haut", "Hautfarbe"], ["augen", "Augenfarbe"],
				["brauen", "Augenbrauen"], ["sommersprossen", "Sommersprossen"], ["brille", "Brille"]],
		"kopf": [["haar", "Frisur"], ["haarfarbe", "Haarfarbe"], ["bart", "Bart"], ["bart_form", "Bartform"]],
		"hut": [["hut", "Kopfbedeckung"], ["hutfarbe", "Farbe"]],
		"kleider": [["oben", "Oberteil"], ["jacke", "Farbe"], ["hose_art", "Hose"], ["hose", "Farbe"], ["schuhfarbe", "Schuhe"], ["rucksack", "Rucksack"], ["sackfarbe", "Farbe"]],
		"ausruestung": [["stirnlampe", "Stirnlampe (leuchtet nachts)"], ["stoecke", "Wanderstöcke"], ["feldstecher", "Feldstecher"]],
		"rucksack": [],
		"welt": [],
		"unterwegs": [["stufe", "Darstellung der Figur"], ["ex_kraft_echt", "Kraft, Hunger, Durst, Kälte: «Echt» (aus = «Entspannt»)"], ["ex_maggie", "Maggie kommt mit"], ["ex_blinki", "Blinki kommt mit"],
				["ex_mw_sieht", "MoveEye sieht die Figur (Bild und Alarm)"], ["ex_auge", "Auge-Symbol «MoveEye sieht dich»"],
				["ex_ankunft", "Kamera zeigt neue Orte beim ersten Besuch"]]}

# Reiter Gesicht: diese Zeilen sind zugeklappt, bis man sie antippt (3.129.0, auf dem Handy war der Reiter viermal zu hoch)
const KLAPP := {"r_nase": "Regler", "r_kinn": "Regler", "r_wangen": "Regler", "r_augen": "Regler", "haut": "Farben", "augen": "Farben"}
const MIT_PAKET := ["person", "gesicht", "kopf", "hut", "kleider"]    # Reiter, deren Knöpfe die Köpfe-Pakete brauchen

var _auf := {}                       # aufgeklappt («Regler», «Farben»)
var _hinweis: Label = null
var _hinweis_t := 0.0
var person
var main
var offen := false
var reiter := "person"
var panel: PanelContainer
var _tabs: HFlowContainer
var _body: VBoxContainer
var _scroll: ScrollContainer
var _knoepfe := {}                   # id -> Button (tests)


func _ready() -> void:
	layer = 20                                                   # above the green stick and the edge buttons
	panel = PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UI.box(Color(UI.PANEL.r, UI.PANEL.g, UI.PANEL.b, 0.94), UI.LINE, 12, 10, 1))
	panel.visible = false
	add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	panel.add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	var ti := Label.new()
	ti.name = "titel"
	ti.add_theme_font_override("font", UI.heading_font())
	ti.add_theme_font_size_override("font_size", 17)
	ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(ti)
	KF.titel(ti)
	var fertig := Button.new()
	fertig.name = "fertig"
	fertig.focus_mode = Control.FOCUS_NONE
	fertig.pressed.connect(func(): zeigen(false))
	UI.primary(fertig)
	kopf.add_child(fertig)
	_tabs = HFlowContainer.new()                                  # wraps on the phone (no cut words)
	_tabs.add_theme_constant_override("h_separation", 4)
	_tabs.add_theme_constant_override("v_separation", 4)
	v.add_child(_tabs)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(_scroll)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 10)
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_body)
	var unten := HBoxContainer.new()
	unten.add_theme_constant_override("separation", 8)
	v.add_child(unten)
	for e in [["zufall", "Zufällige Figur"], ["zurueck", "Zurücksetzen"]]:
		var b := Button.new()
		b.name = str(e[0])
		b.focus_mode = Control.FOCUS_NONE
		b.set_meta("t", str(e[1]))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var id := str(e[0])
		b.pressed.connect(func(): _wahl(_behalten(EF.zufall() if id == "zufall" else EF.DEFAULT.duplicate())))
		unten.add_child(b)
	get_viewport().size_changed.connect(_layout)
	KF.fenster(main, panel, {"rand": 12, "bauen": func(): if offen: panel.custom_minimum_size = Vector2.ZERO; _bauen(); _layout()})


func zeigen(on: bool) -> void:
	if on and (person == null or not person.ok() or not bool(person.active)):
		return
	var war := offen
	offen = on
	panel.visible = on
	if on:
		person.portrait_start()
		_bauen()
		_layout()
	elif war and person != null and person.ok():
		person.portrait_ende()


func _handy() -> bool:
	var s: Vector2 = get_viewport().get_visible_rect().size
	return s.y > s.x


func _layout() -> void:
	if not offen:
		return
	var s: Vector2 = get_viewport().get_visible_rect().size
	if _handy():                                             # upright: the window below, the figure above
		panel.position = Vector2(6, s.y * 0.46)
		panel.size = Vector2(s.x - 12.0, s.y * 0.54 - 70.0)
	else:
		var w := clampf(s.x * 0.36, 340.0, 460.0)
		panel.position = Vector2(s.x - w - 10.0, 60.0)
		panel.size = Vector2(w, s.y - 130.0)
	if UI.kacheln:                                           # (bigger parts: a phone across needs the whole height; turned: smaller again)
		var r := Rect2(panel.position, Vector2(panel.size.x, s.y * 0.54 - 70.0 if _handy() else s.y - 130.0))
		if _handy():
			r.size.x = s.x - 12.0
		else:
			r.size.x = clampf(s.x * 0.36, 340.0, 460.0)
			if KF.quer(panel):
				r = Rect2(s.x - r.size.x - 8.0, 8.0, r.size.x, s.y - 16.0)
		panel.custom_minimum_size = Vector2.ZERO
		panel.position = r.position
		panel.size = r.size
	panel.custom_minimum_size = panel.size


func _wahl(d: Dictionary) -> void:
	person.figur_setzen(d)
	person.portrait_start()
	_bauen()


func setze(feld: String, wert) -> void:
	"""one choice (a button, a colour, a switch) - fields of the figure or the switches of «Unterwegs» (main.ex_*)"""
	if feld.begins_with("ex_"):
		main.set(feld, bool(wert))
		main._settings_dirty = true
		_bauen()
		return
	_wahl(EF.setzen(person.figur_wahl(), feld, wert))


func _gruppe() -> VBoxContainer:
	"""«Kacheln»: what belongs together stands on one card; in the other styles straight on the page"""
	if not UI.kacheln:
		return _body
	var v := UI.card(_body)
	v.get_parent().add_theme_stylebox_override("panel", UI.ka_box("panel", UI.KA_RUND, 14))
	return v


func _bauen() -> void:
	_bauen_teile()
	KF.neu(panel)


func _bauen_teile() -> void:
	var ti: Label = panel.find_child("titel", true, false)
	ti.text = T.t("Figur gestalten")
	(panel.find_child("fertig", true, false) as Button).text = T.t("Fertig")
	for b in [panel.find_child("zufall", true, false), panel.find_child("zurueck", true, false)]:
		(b as Button).text = T.t(str(b.get_meta("t")))
	for c in _tabs.get_children():
		_tabs.remove_child(c)                                    # sofort weg: sonst stehen alte und neue ein Bild lang nebeneinander
		c.queue_free()
	var gross := _handy()
	for r in REITER:
		var tb := Button.new()
		tb.text = T.t(str(r[1]))
		tb.toggle_mode = true
		tb.button_pressed = str(r[0]) == reiter
		tb.focus_mode = Control.FOCUS_NONE
		tb.custom_minimum_size = Vector2(0, 40 if gross else 32)
		tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tb.add_theme_font_size_override("font_size", 13)
		var rid := str(r[0])
		tb.pressed.connect(func(): reiter = rid; _bauen())
		if rid == reiter:
			UI.primary(tb)
		_tabs.add_child(tb)
	for c in _body.get_children():
		_body.remove_child(c)
		c.queue_free()
	_knoepfe = {}
	if reiter == "rucksack":
		_rucksack_bauen(gross)
		return
	if reiter == "welt":
		_welt_bauen(gross)
		return
	_hinweis = null
	if reiter in MIT_PAKET and _hinweis_text() != "":
		_hinweis = UI.small(_hinweis_text(), Color(1, 0.82, 0.5))
		_hinweis.name = "paket_hinweis"
		_hinweis.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_hinweis.custom_minimum_size.x = 200.0
		_body.add_child(_hinweis)
	var fd: Dictionary = person.figur_wahl()
	var klapp := ""
	for zeile in INHALT[reiter]:
		var feld := str(zeile[0])
		if KLAPP.has(feld):
			if str(KLAPP[feld]) != klapp:
				klapp = str(KLAPP[feld])
				_klapp_kopf(klapp, gross)
			if not bool(_auf.get(klapp, false)):
				continue
		# nur, was gerade wirkt (die Seite bleibt kurz)
		if (feld == "bart_form" and not bool(fd["bart"])) or (feld == "hutfarbe" and str(fd["hut"]) == "") or (feld == "sackfarbe" and not bool(fd["rucksack"])):
			continue
		if feld in EF.REGLER:
			_regler(feld, str(zeile[1]), float(fd[feld]), gross)
			continue
		var lb := UI.small(T.t(str(zeile[1])), UI.TXT)
		var karte := _gruppe()
		karte.add_child(lb)
		var fl := HFlowContainer.new()
		fl.add_theme_constant_override("h_separation", 6)
		fl.add_theme_constant_override("v_separation", 6)
		karte.add_child(fl)
		if feld.begins_with("ex_") or feld in EF.SCHALTER:
			var an: bool = bool(main.get(feld)) if feld.begins_with("ex_") else bool(fd[feld])
			var gesperrt: bool = feld == "bart" and (str(fd["sex"]) != "m" or not str(fd["alter"]) in ["erw", "alt"])
			for e in [[true, "an"], [false, "aus"]]:
				var b := _chip(T.t(str(e[1])), an == bool(e[0]), gross)
				b.disabled = gesperrt
				var w = bool(e[0])
				b.pressed.connect(func(): setze(feld, w))
				fl.add_child(b)
				_knoepfe["%s=%s" % [feld, str(e[0]).to_lower()]] = b
			if gesperrt:
				karte.add_child(UI.small(T.t("Nur für erwachsene Männer"), UI.MUT))
		elif EF.OPT.has(feld):
			for o in EF.OPT[feld]:
				var b2 := _chip(T.t(str(o[1])), str(fd[feld]) == str(o[0]), gross)
				var w2 := str(o[0])
				b2.pressed.connect(func(): setze(feld, w2))
				fl.add_child(b2)
				_knoepfe["%s=%s" % [feld, w2]] = b2
		else:
			for hx in EF._werte(feld):
				var b3 := _farbe(str(hx), str(fd[feld]) == str(hx), gross)
				var w3 := str(hx)
				b3.pressed.connect(func(): setze(feld, w3))
				fl.add_child(b3)
				_knoepfe["%s=%s" % [feld, w3]] = b3


const ZEITEN := [[7.0, "Morgen"], [12.0, "Mittag"], [19.5, "Abend"], [23.0, "Nacht"]]
const WETTER := [["clear", "klar"], ["cloudy", "bewölkt"], ["rain", "Regen"], ["fog", "Nebel"], ["snow", "Schnee"]]


func _welt_bauen(gross: bool) -> void:
	"""Etappe 4: time of day, weather, remember the place, the photo mode"""
	var karte := _gruppe()
	karte.add_child(UI.small(T.t("Tageszeit") + "  (" + person.sachen._zeit() + ")", UI.TXT))
	var fl := HFlowContainer.new()
	fl.add_theme_constant_override("h_separation", 6)
	karte.add_child(fl)
	var h: float = float(main.hour())
	for z in ZEITEN:
		var b := _chip(T.t(str(z[1])), absf(h - float(z[0])) < 0.3, gross)
		var w := float(z[0])
		b.pressed.connect(func(): main.set_hour(w); _bauen())
		fl.add_child(b)
		_knoepfe["zeit=" + str(z[1])] = b
	karte = _gruppe()
	karte.add_child(UI.small(T.t("Wetter"), UI.TXT))
	var fl2 := HFlowContainer.new()
	fl2.add_theme_constant_override("h_separation", 6)
	karte.add_child(fl2)
	for wt in WETTER:
		var b2 := _chip(T.t(str(wt[1])), str(main.weather) == str(wt[0]), gross)
		var w2 := str(wt[0])
		b2.pressed.connect(func(): main.weather = w2; main._settings_dirty = true; _bauen())
		fl2.add_child(b2)
		_knoepfe["wetter=" + w2] = b2
	karte = _gruppe()
	karte.add_child(UI.small(T.t("Ort"), UI.TXT))
	var o: Dictionary = person.extras.ort()
	karte.add_child(UI.small(T.t("Gemerkt: %s") % str(o.get("name", "")) if not o.is_empty() else T.t("Noch kein Ort gemerkt"), UI.MUT))
	var b3 := _chip(T.t("Ort hier merken (nächstes Mal weiter hier)"), false, gross)
	b3.pressed.connect(func(): person.extras.ort_merken(); _bauen())
	KF.kachel(b3, "pin")
	_body.add_child(b3)
	_knoepfe["ort_merken"] = b3
	var b4 := _chip(T.t("Fotomodus (P)"), false, gross)
	b4.pressed.connect(func(): zeigen(false); person.extras.fotomodus(true))
	KF.kachel(b4, "camera")
	_body.add_child(b4)
	_knoepfe["fotomodus"] = b4


func _rucksack_bauen(gross: bool) -> void:
	"""Etappe 3: pack like in the adventure - 30 / 50 / 70 L, every thing with − / +, weight and volume"""
	var r: Dictionary = RS.norm(main.get("ex_rucksack"))
	var karte := _gruppe()
	karte.add_child(UI.small(T.t("Rucksack"), UI.TXT))
	var fl := HFlowContainer.new()
	fl.add_theme_constant_override("h_separation", 6)
	karte.add_child(fl)
	for pk in ["30", "50", "70"]:
		var b := _chip(T.t(str(AbD.PACKS[pk][0])), str(r["pack"]) == pk, gross)
		var w: String = pk
		b.pressed.connect(func(): main.ex_rucksack = RS.pack_setzen(RS.norm(main.get("ex_rucksack")), w); main._settings_dirty = true; _bauen())
		fl.add_child(b)
		_knoepfe["pack=" + pk] = b
	var kg := RS.gewicht(r)
	var zu_schwer := kg > RS.bequem(r)
	var sum := UI.small(T.t("%.1f kg (bequem bis %d kg) · %d von %d Liter") % [kg, int(RS.bequem(r)), int(RS.volumen(r)), int(RS.platz(r))],
			UI.ORG if zu_schwer else UI.MUT)
	sum.name = "summe"
	karte.add_child(sum)
	karte = _gruppe()
	for id in RS.ORDER:
		var e: Array = RS.item(id)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		karte.add_child(row)
		var lb := Label.new()
		var n := RS.anzahl(r, id)
		lb.text = "%s%s" % [T.t(str(e[0])), (" × %d" % n) if n > 1 else ""]
		lb.tooltip_text = T.t(str(e[4]))
		lb.mouse_filter = Control.MOUSE_FILTER_PASS
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lb.clip_text = true
		lb.add_theme_color_override("font_color", UI.TXT if n > 0 else UI.MUT)
		row.add_child(lb)
		var kgl := UI.small("%.1f kg" % float(e[1]), UI.MUT)
		kgl.custom_minimum_size = Vector2(54, 0)
		row.add_child(kgl)
		for k in [-1, 1]:
			var b2 := Button.new()
			b2.text = "−" if k < 0 else "+"
			b2.focus_mode = Control.FOCUS_NONE
			b2.custom_minimum_size = Vector2(44 if gross else 34, 40 if gross else 30)
			b2.disabled = (k < 0 and n == 0) or (k > 0 and n >= int(e[5]))
			var iid := str(id)
			var kk := int(k)
			b2.pressed.connect(func():
				var res: Dictionary = RS.dazu(RS.norm(main.get("ex_rucksack")), iid, kk)
				if bool(res["ok"]):
					main.ex_rucksack = res["d"]
					main._settings_dirty = true
				elif person.sachen != null:
					person.sachen.sag(T.t(str(res["grund"])))
				_bauen())
			row.add_child(b2)
			_knoepfe["%s%s" % [id, "+" if k > 0 else "-"]] = b2


func _klapp_kopf(name_: String, gross: bool) -> void:
	var b := Button.new()
	b.name = "klapp_" + name_
	b.text = T.t(name_) + ("" if bool(_auf.get(name_, false)) else "  ›")
	if bool(_auf.get(name_, false)):
		b.draw.connect(_pfeil_offen.bind(b))                  # «⌄» gezeichnet: das Zeichen fehlt in der Schrift (leeres Kästchen)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 44 if gross else 34)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(func(): _klappe(name_))
	_body.add_child(b)
	_knoepfe["klapp:" + name_] = b


func _pfeil_offen(b: Button) -> void:
	var fs := b.get_theme_font_size("font_size")
	var x := b.get_theme_stylebox("normal").get_margin(SIDE_LEFT) + b.get_theme_font("font").get_string_size(b.text + "  ", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var m := Vector2(x + 5.0, b.size.y * 0.5 + 1.0)
	b.draw_polyline(PackedVector2Array([m + Vector2(-4, -2), m + Vector2(0, 2), m + Vector2(4, -2)]), b.get_theme_color("font_color"), 1.8, true)


func _klappe(name_: String) -> void:
	"""auf / zu; beim Öffnen rollt die Seite dorthin (auf dem Handy läge der offene Teil sonst unter dem Rand)"""
	_auf[name_] = not bool(_auf.get(name_, false))
	_bauen()
	if not bool(_auf[name_]):
		return
	await get_tree().process_frame
	await get_tree().process_frame
	var k = _knoepfe.get("klapp:" + name_)
	if k != null and is_instance_valid(k):
		_scroll.scroll_vertical = int((k as Control).position.y)


func _hinweis_text() -> String:
	"""fehlen die Köpfe-Pakete, wirken viele Knöpfe nicht - das sagen, solange es so ist"""
	match FK.fehlt():
		"laedt":
			return T.t("Die neuen Figuren werden noch geladen. Bis dahin wirken viele Knöpfe nicht.") + (" %d %%" % FK._prozent if FK._prozent > 0 else "")
		"fehlt":
			return T.t("Die neuen Figuren fehlen noch (kein Internet?). Darum wirken viele Knöpfe nicht. Beim nächsten Start wird es nochmals versucht.")
	return ""


func _regler(feld: String, name_: String, wert: float, gross: bool) -> void:
	"""Schieber -1..1: die Figur wird beim Loslassen neu gebaut"""
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	_gruppe().add_child(row)
	var lb := UI.small(T.t(name_), UI.TXT)
	lb.custom_minimum_size = Vector2(76, 0)
	row.add_child(lb)
	var sl := HSlider.new()
	sl.name = "s_" + feld
	sl.min_value = -1.0
	sl.max_value = 1.0
	sl.step = 0.1
	sl.value = wert
	sl.tick_count = 3
	sl.focus_mode = Control.FOCUS_NONE
	sl.scrollable = false
	sl.custom_minimum_size = Vector2(0, 44 if gross else 30)
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.drag_ended.connect(func(_neu): setze(feld, sl.value))
	row.add_child(sl)


func _behalten(d: Dictionary) -> Dictionary:
	"""«Zufällige Figur» und «Zurücksetzen» lassen die Darstellung (fein / einfach) dieses Geräts, wie sie ist"""
	d["stufe"] = str(person.figur_wahl().get("stufe", ""))
	return d


func _chip(text: String, an: bool, gross: bool) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(64, 44 if gross else 34)
	if an:
		UI.primary(b)
	return b


func _farbe(hx: String, an: bool, gross: bool) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	var d := 44 if gross else 34
	b.custom_minimum_size = Vector2(d, d)
	b.tooltip_text = "#" + hx
	for st in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color.html(hx)
		sb.set_corner_radius_all(int(d / 2.0))
		sb.border_color = UI.ACC if an else Color(1, 1, 1, 0.35)
		sb.set_border_width_all(4 if an else 1)
		b.add_theme_stylebox_override(st, sb)
	return b


func _unhandled_key_input(ev: InputEvent) -> void:
	if offen and ev is InputEventKey and ev.pressed and (ev as InputEventKey).keycode == KEY_ESCAPE:
		zeigen(false)
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	_hinweis_t -= dt
	if offen and _hinweis_t <= 0.0:
		_hinweis_t = 0.5
		if _hinweis != null and is_instance_valid(_hinweis):
			_hinweis.text = _hinweis_text()
			_hinweis.visible = _hinweis.text != ""             # die Pakete sind da: weg
	if offen and (person == null or not person.ok() or not bool(person.active) or not bool(person.ex.on)):
		zeigen(false)


func druecke(id: String) -> bool:
	"""tests: press a button of the window («feld=wert», «zufall», «zurueck», «fertig», a tab «reiter:kopf»)"""
	if id.begins_with("reiter:"):
		reiter = id.substr(7)
		_bauen()
		return true
	var b: Button = _knoepfe.get(id, panel.find_child(id, true, false))
	if b == null or b.disabled:
		return false
	b.pressed.emit()
	return true


func info() -> Dictionary:
	return {"offen": offen, "reiter": reiter, "knoepfe": _knoepfe.keys().size(),
			"rect": [int(panel.position.x), int(panel.position.y), int(panel.size.x), int(panel.size.y)]}
