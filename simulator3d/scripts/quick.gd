extends VBoxContainer
## 3D-3.86: «Schnellzugriff» - seit Nr. sim-63 (Besitzer 29.12.2026) die Seite der ersten Zeile im Bedienfeld: grosse Kacheln für das, was man oft braucht. Ein Klick tut es oder
## öffnet ein kleines Menü direkt an der Kachel (Tageszeit, Wetter, Besuch). Alles andere bleibt in den Menüs darunter.

var main
var _grid: GridContainer
var _tiles := {}
var _subs := {}
var _t := 0.0
var _names := {}                       # id -> Label
var _stand := []                       # language and style of what is shown now
var _da := false

const UI = preload("res://scripts/ui_style.gd")
const Kacheln = preload("res://scripts/kacheln.gd")
const T = preload("res://scripts/i18n.gd")
var _heads := []


func kacheln() -> void:
	"""style «Kacheln»: the headings like on the page (kacheln.gd puts the tiles into its grid and takes all of it back)"""
	Kacheln.merk(self, "theme_override_constants/separation", 10)
	for h in _heads:
		Kacheln.merk(h[0], "theme_override_font_sizes/font_size", 20)
		Kacheln.merk(h[0], "theme_override_fonts/font", UI.ka_font(true))
		Kacheln.merk(h[0], "theme_override_colors/font_color", UI.ka("txt"))
	_paint()

# [id, symbol, name]
const TILES := [["scene", "globe", "Szene"], ["time", "clock", "Tageszeit"], ["weather", "cloud", "Wetter"], ["visit", "person", "Besuch"],
		["inventar", "box", "Gegenstände"], ["map", "map", "Echter Ort"], ["planner", "plan", "Aufstellen"],
		["test", "check", "Testen"], ["learn", "lens", "Trainingsbilder"], ["game", "pad", "Spiel-Assistent"],
		["disc", "book", "Entdeckungen"], ["play", "star", "Spielen"]]   # Paket «Spielbereich»: the start screen (spielbereich.gd)                 # Erlebniswelt 20: the Entdeckungsbuch (entdecken.gd), like the tile 📖 of MoveEye 139
# 3D-4.21 (Menü 2): the tiles under the same four headings as the simulator centre of MoveEye
# Menüs A (Besitzer 31.10.2026): the Prüfstand only once - in the card «Testen» (the tile «Testen» opens it), no tile of its own
const HEADS := [["Welt", ["scene", "time", "weather", "visit", "inventar", "map", "planner"]], ["Testen", ["test"]],
		["Lernen", ["learn"]], ["Spielen", ["play", "game", "disc"]]]
# 3D-4.0 (Gesamtrunde): «Patrouille» (Menüs A: one name, like MoveEye) and «Kopf steuern» only in the bar below - the bar moves, the tiles hold content
const TIMES := [["Morgen 07:00", 7.0], ["Mittag 13:00", 13.0], ["Abend 19:30", 19.5], ["Dämmerung 21:00", 21.0], ["Nacht 23:00", 23.0], ["Tiefe Nacht 03:00", 3.0]]
const WEATHER := [["Klar", "clear"], ["Bewölkt", "cloudy"], ["Regen", "rain"], ["Nebel", "fog"], ["Schnee", "snow"]]
const VISITS := [["Person", "person"], ["Dieb (Velo, Tür)", "thief"], ["Kind", "child"], ["Spaziergang mit Hund", "dogwalk"], ["Velofahrer", "cyclist"],
		["Auto", "car"], ["Fuchs", "fox"], ["Reh", "deer"], ["Katze", "cat"], ["Wildschwein", "boar"], ["Igel", "hedgehog"], ["Alle wegschicken", "clear"]]


func _ready() -> void:
	add_theme_constant_override("separation", 6)
	var grids := {}
	for hd in HEADS:
		var hl := UI.small(str(hd[0]).to_upper(), UI.MUT)
		_heads.append([hl, str(hd[0])])
		hl.add_theme_font_size_override("font_size", 10)
		add_child(hl)
		var g := GridContainer.new()
		g.columns = 4
		g.set_meta("k_spalten", 3)
		g.add_theme_constant_override("h_separation", 6)
		g.add_theme_constant_override("v_separation", 6)
		add_child(g)
		for k in hd[1]:
			grids[k] = g
	_grid = grids["scene"]
	for d in TILES:
		var b := Button.new()
		b.custom_minimum_size = Vector2(84, 74)              # (a name of two lines, e.g. «Images d’entraînement»)
		b.focus_mode = Control.FOCUS_NONE
		var v := VBoxContainer.new()
		v.set_anchors_preset(Control.PRESET_FULL_RECT)
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 3)
		b.add_child(v)
		var ic := UI.group_icon(d[1])
		ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(ic)
		var l := Label.new()
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(78, 0)
		_names[d[0]] = l
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", 11)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(l)
		var s := Label.new()
		s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		s.add_theme_font_size_override("font_size", 9)
		s.add_theme_color_override("font_color", UI.MUT)
		s.clip_text = true
		s.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		s.custom_minimum_size = Vector2(78, 0)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(s)
		Kacheln.feld(v, "kurz")
		_subs[d[0]] = s
		var id: String = d[0]
		b.pressed.connect(func(): _press(id, b))
		(grids.get(id, _grid) as GridContainer).add_child(b)
		_tiles[id] = b
	_texte()


func _menu(b: Button, items: Array, cb: Callable) -> void:
	var pm := PopupMenu.new()
	pm.theme = main.ui_root.theme
	for i in range(items.size()):
		pm.add_item(T.t(items[i][0]), i)
	pm.id_pressed.connect(func(i): cb.call(items[i][1]); pm.queue_free())
	pm.popup_hide.connect(func(): pm.queue_free.call_deferred())
	add_child(pm)
	var r := b.get_global_rect()
	pm.popup(Rect2i(Vector2i(r.position + Vector2(0, r.size.y)), Vector2i(0, 0)))


func _press(id: String, b: Button) -> void:
	match id:
		"scene":
			main.templates.toggle(0)
		"time":
			_menu(b, TIMES, func(h): main.set_hour(float(h)); main._settings_dirty = true)
		"weather":
			_menu(b, WEATHER, func(w): main.weather = str(w); main._update_sky(); main._sync_ui(); main._settings_dirty = true)
		"visit":
			_menu(b, VISITS, func(k):
				if k == "clear":
					for v in main.visitors.get_children():
						v.queue_free()
				elif k == "thief":
					main.thief()
				elif k == "car":
					main.car()
				else:
					main.visit(str(k)))
		"inventar":
			main.inventar.toggle()
		"test":                                      # 3D-4.x: one place for testing - the tile opens the card «Testen»
			main.open_testen()
		"game":
			main.gamewiz.open_wiz()
		"disc":
			if main.entdecken != null:
				main.entdecken.open_book()
		"play":
			if main.spielbereich != null:
				main.spielbereich.toggle()
		"learn":
			main.open_train()
		"patrol":
			if main.patrol.active:
				main.patrol.set_active(false)
			else:
				main.patrol.ask()
		"head":
			main.headpad.toggle()
		"map":
			main.open_map()
		"planner":
			main.planner.open(not main.planner.visible)
		"pruef":
			main.pruef.open(not main.pruef.visible)
	_paint()


func _process(dt: float) -> void:
	_t -= dt
	var da := is_visible_in_tree()
	if _stand == _jetzt() and da == _da and (_t > 0.0 or not da):   # a page that opens, a new style or language: at once, not up to 0.5 s later
		return
	_da = da
	_t = 0.5
	_paint()


func _jetzt() -> Array:
	return [T.version, UI.kacheln, UI.apple, UI.theme_now]


func _texte() -> void:
	"""the names in the language of the simulator (also after a change of it)"""
	for h in _heads:
		h[0].text = T.t(h[1]) if UI.kacheln else T.t(h[1]).to_upper()
	for d in TILES:
		_names[d[0]].text = T.t(d[2])
		_tiles[d[0]].tooltip_text = T.t(d[2])
		if not UI.kacheln:
			_passend(_names[d[0]])


func _notification(was: int) -> void:
	# ein neuer Stil setzt seine Schrift erst nach set_stil() durch (Godot meldet ein geändertes Theme verzögert): danach nochmals messen
	if was == NOTIFICATION_THEME_CHANGED and not _names.is_empty():
		_einpassen.call_deferred()


func _einpassen() -> void:
	if not UI.kacheln:
		for k in _names:
			_passend(_names[k])


func _passend(l: Label) -> void:
	"""lange Wörter (z. B. Italienisch) mit einer breiten Systemschrift: etwas kleiner, damit der Name auf zwei Zeilen Platz hat"""
	var f := l.get_theme_font("font")
	var breit := l.custom_minimum_size.x
	var g := 11
	while g > 8:
		var gr := f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, breit, g)
		var wort := 0.0                                    # ein zu langes Wort bricht das Label mitten drin um
		for w in l.text.split(" "):
			wort = maxf(wort, f.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, g).x)
		if wort <= breit and gr.y <= f.get_height(g) * 2.5:
			break
		g -= 1
	l.add_theme_font_size_override("font_size", g)


func _paint() -> void:
	if _stand != _jetzt():
		_stand = _jetzt()
		_texte()
	var h: float = main.hour()
	_subs["scene"].text = T.t(main.Scenes.name_of(main.scene)) + " · " + T.t("Vorlagen")
	_subs["time"].text = "%02d:%02d %s" % [int(h), int(fmod(h, 1.0) * 60), T.t("Nacht") if main.is_dark() else T.t("Tag")]
	_subs["weather"].text = T.t({"clear": "klar", "cloudy": "bewölkt", "rain": "Regen", "fog": "Nebel", "snow": "Schnee"}.get(main.weather, main.weather))
	_subs["visit"].text = T.t("%d da", [main.visitors.get_child_count()])
	_subs["inventar"].text = T.t("Zelt, Velo, 80 Dinge")
	_subs["learn"].text = T.t("eigene KI")
	_subs["test"].text = T.t("Testlauf läuft") if main.testrun.running else (T.t("Blinde Flecken") if main.blindmap != null and main.blindmap.busy else T.t("Karte öffnen"))
	_subs["game"].text = (main.game.status() if main.game != null and main.game.status() != "" else T.t("einrichten"))
	if _subs.has("patrol"):
		_subs["patrol"].text = T.t("fährt") if main.patrol.active else T.t("aus")
	if _subs.has("head"):
		_subs["head"].text = T.t("Pfeile, Licht")
	_subs["map"].text = T.t("Karte der Welt")
	if main.entdecken != null:
		_subs["disc"].text = T.t("%d von %d", [main.entdecken.count(), main.entdecken.total()])
	if main.spielbereich != null:
		_subs["play"].text = main.spielbereich.tile_text()
	_subs["planner"].text = T.t("wohin?")
	var on := {"inventar": main.inventar != null and main.inventar.visible, "test": main.testrun.running,
			"patrol": main.patrol.active, "head": main.headpad != null and main.headpad.visible, "map": main.karte.visible,
			"planner": main.planner.visible, "game": main.gamewiz.visible,
			"play": main.spielbereich != null and main.spielbereich.is_open()}
	for k in _tiles:
		var a: bool = on.get(k, false)
		if UI.kacheln:
			var kb := UI.ka_box("panel", 18)
			kb.border_color = UI.ka("acc")
			kb.set_border_width_all(2 if a else 0)
			for st in ["normal", "hover"]:
				_tiles[k].add_theme_stylebox_override(st, kb)
			continue
		if _tiles[k].has_theme_stylebox_override("hover"):
			_tiles[k].remove_theme_stylebox_override("hover")
		_tiles[k].add_theme_stylebox_override("normal", UI.box(UI.ACC.darkened(0.55) if a else UI.BTN2, UI.ACC if a else UI.LINE, 10, 4, 2 if a else 1))
