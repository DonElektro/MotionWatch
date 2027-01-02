extends PanelContainer
## 3D-3.86: das Inventar - alles, was die KI von MoveEye kennt (80 COCO-Klassen) und alle Besucher, in einem Fenster.
## Reiter: Menschen · Tiere · Fahrzeuge · Draussen · Gepäck & Sport · Küche & Essen · Haus & Elektro (+ Suche).
## Bild anklicken = setzen (dann in die Welt klicken, mehrmals möglich, Esc = fertig) oder direkt in die Welt ziehen.
## Menschen / laufende Tiere / fahrende Fahrzeuge kommen als Besucher; Gegenstände bleiben stehen und werden pro Szene in
## user://objekte.json gespeichert (beim Laden der Szene wieder hingestellt). Grosse Dinge sind Hindernisse.
## 3D-4.x (Aufräumen, Besitzer 29.10.2026): das Fenster heisst «Dein Platz» - ein Fenster statt zwei (früher «Inventar» und der
## Reiter «Dein Platz» in «Vorlagen»). Erster Reiter «Dein Platz»: Zelt und Auto setzen (zwilling.gd, mit PIR «Zelt» und
## Hindernis), die bewachten Sachen Velo und Kühlbox (main.test_props, dieselben wie beim Spielziel «Diebstahl» in
## gameplus.gd: wegnehmen / zurückstellen) und das Foto / Panorama des echten Platzes (zwilling.gd). Interne Namen bleiben
## (inventar, control-Aktion «inventar», user://objekte.json).
## 3D-4.22 (Angleichen, Besitzer 30.10.2026): das Fenster heisst «Gegenstände» («Dein Platz» ist der Platz von MoveEye: Ort, Zonen,
## Patrouille). Statt 14 Reitern 5 Gruppen: Menschen & Tiere · Fahrzeuge · Essen · Sachen & Wertsachen · Platz & Umgebung
## (+ «In der Szene»); in einer Gruppe Filter-Knöpfe («Alle», Menschen, Tiere …). Die Kennungen (cat, kind, obj:…) bleiben,
## die Suche findet alles. Zelt / Auto, «Bewachte Sachen» und «Foto des Platzes» sind Teile von «Platz & Umgebung».

var main
var Obj = preload("res://scripts/objects.gd")
const Plus = preload("res://scripts/gameplus.gd")    # THEFT_OBJ: the guarded things (bike, cool box) of the theft game
var tabs: TabContainer
var _search: LineEdit
var _grids := {}                      # cat -> GridContainer
var _tiles := {}                      # key -> Button
var _list: VBoxContainer
var _msg: Label
var _kopf: Array = []                 # [title, ×, the box of the window] (stil_neu)
const MIT_BODEN := ["car_static", "bus", "truck", "train", "boat", "paddling_pool"]   # kein Gras darunter (Nr. sim-86)
var placed := {}                      # scene -> [{k, x, z, r}]
var _nodes: Array = []                # the objects of this scene in the world
var obj_thumbs := {}                  # kind -> Texture2D
var _thumbs_done := false
var _built := false
var _guard_box: VBoxContainer         # 3D-4.x: «Bewachte Sachen» (3D-4.22: a part of «Platz & Umgebung»)
var _secs := {}                       # 3D-4.22: section id -> [group index, VBoxContainer, title]
var _chips := {}                      # group index -> {section id ("" = Alle): Button}
var _chip_on := {}                    # group index -> chosen section id ("" = Alle)
# 3D-4.22: the 5 groups and their parts (section id = the category «cat» of the tiles, or platz / guard / photo); a new
# category that is not listed goes to «Sachen & Wertsachen»
const GROUPS := [["Menschen & Tiere", ["people", "animals", "lure"]], ["Fahrzeuge", ["vehicles"]], ["Essen", ["food"]],
		["Sachen & Wertsachen", ["valuables", "bags", "home"]],
		["Platz & Umgebung", ["platz", "guard", "camping", "garden", "street", "falsealarm", "photo"]]]
const SEC_NAMES := {"platz": "Zelt & Auto", "guard": "Bewachte Sachen", "photo": "Foto des Platzes"}
const PLATZ_TILES := [["twin_tent", "", "Zelt", "dein Zelt – Hindernis, der PIR «Zelt» und die Besucher gehen dorthin"],
		["twin_car", "", "Auto (parkiert)", "dein Auto, steht still"]]    # [key, -, name, what] (pictures: _make_thumbs)

const UI = preload("res://scripts/ui_style.gd")
const Teile = preload("res://scripts/kacheln_teile.gd")   # Stil «Kacheln» (Nr. sim-35)
const FILE := "user://objekte.json"
const ANIMAL_VISITORS := ["fox", "deer", "boar", "cat", "dog", "badger", "hare", "hedgehog", "wolf", "marten", "squirrel", "cow", "sheep", "horse",
		"chamois", "ibex", "lynx"]
const VEHICLE_VISITORS := [["car", "Auto (fährt)", "car"], ["moto", "Motorrad (fährt)", "motorcycle"], ["van", "Lieferwagen (fährt)", "truck"],
		["tractor", "Traktor (fährt)", "truck"], ["cyclist", "Velofahrer", "bicycle"]]


func _ready() -> void:
	visible = false
	add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.97), UI.ACC, 14, 10, 1))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	var hd := HBoxContainer.new()
	hd.add_theme_constant_override("separation", 8)
	v.add_child(hd)
	var t := UI.heading("Gegenstände")
	hd.add_child(t)
	_search = UI.search_field("Suchen (z. B. Zelt, Koffer, Hund, Auto) …")
	_search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_search.text_changed.connect(func(_s): _filter())
	hd.add_child(_search)
	var x := Button.new()
	x.text = "✕"
	x.pressed.connect(func(): close())
	hd.add_child(x)
	_kopf = [t, x, v]
	tabs = TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(tabs)
	_build_groups()
	var ps := ScrollContainer.new()                    # the last tab: what stands in this scene
	ps.name = "In der Szene"
	tabs.add_child(ps)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ps.add_child(_list)
	_msg = UI.small("Bild anklicken und in die Welt klicken (mehrmals, Esc = fertig) – oder ins Bild ziehen. KI = so heisst es bei der Erkennung von MoveEye.")
	_msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_msg.custom_minimum_size = Vector2(600, 0)
	v.add_child(_msg)
	_load()


func stil_neu() -> void:
	"""after «Stil» changed (kacheln_teile.gd): search below the title, tabs as round buttons, bigger tiles"""
	if UI.kacheln:
		Teile.umzug(self, _search, _kopf[2], 1)
		Teile.Kacheln.merk(_msg, "visible", true)
		Teile.kopf(self, _kopf[0], "Gegenstände", _kopf[1])
		Teile.reiter(self, main, tabs)
		Teile.Kacheln.merk(_kopf[2], "theme_override_constants/separation", 10)
		Teile.Kacheln.merk(_msg, "custom_minimum_size", Vector2.ZERO)
		Teile.Kacheln.merk(_guard_box, "theme_override_constants/separation", 10)
		for sid in _secs:
			Teile.Kacheln.merk(_secs[sid][1], "theme_override_constants/separation", 10)
			Teile.als(_secs[sid][1].get_child(0), 20, "txt", true)
		for sid in _grids:
			Teile.Kacheln.merk(_grids[sid], "theme_override_constants/h_separation", 10)
			Teile.Kacheln.merk(_grids[sid], "theme_override_constants/v_separation", 10)
			Teile.Kacheln.merk(_grids[sid], "size_flags_horizontal", SIZE_EXPAND_FILL)
		for sid in _grids:                              # (all of them: a cyclist stands in two groups)
			for b in _grids[sid].get_children():
				_kachel(b)
	for i in _chips:
		_paint_chips(i)
	_paint()
	if _built:
		_paint_list()
		_paint_guard()
	if main.zwilling != null:
		main.zwilling._paint()


func _flach(on: bool) -> void:
	"""a phone held across: the search beside the title, no text below - room for the tiles"""
	if (_search.get_parent() == _kopf[0].get_parent()) == on:
		return
	_search.get_parent().remove_child(_search)
	var ziel: Node = _kopf[0].get_parent() if on else _kopf[2]
	ziel.add_child(_search)
	ziel.move_child(_search, 1)
	_msg.visible = not on


func _kachel(b: Button) -> void:
	"""a tile of «Kacheln»: the picture, name and «KI: …» readable, as wide as its column"""
	Teile.Kacheln.merk(b, "custom_minimum_size", Vector2(44, 138))
	Teile.Kacheln.merk(b, "size_flags_horizontal", SIZE_EXPAND_FILL)
	Teile.Kacheln.merk(b, "mouse_filter", MOUSE_FILTER_PASS)
	for st in ["normal", "hover", "pressed"]:
		Teile.Kacheln.merk(b, "theme_override_styles/" + st, UI.ka_box("akz" if st == "pressed" else "panel"))
	var v := b.get_child(0)
	for s in [["offset_left", 6.0], ["offset_right", -6.0], ["offset_top", 10.0], ["offset_bottom", -8.0]]:
		Teile.Kacheln.merk(v, s[0], s[1])
	Teile.Kacheln.merk(v.get_child(0), "material", null)
	Teile.bild(v.get_child(0))
	Teile.als(v.get_child(1), 12, "txt", true)
	Teile.als(v.get_child(2), 12, "mut")
	Teile.zwei_da(self, v.get_child(1))
	b.set_meta("k_name", str(v.get_child(1).get_meta("voll")))
	Teile.Kacheln.merk(v.get_child(2), "autowrap_mode", TextServer.AUTOWRAP_OFF)
	Teile.Kacheln.merk(v.get_child(2), "text_overrun_behavior", TextServer.OVERRUN_TRIM_ELLIPSIS)


static func group_of(sec: String) -> int:
	"""3D-4.22: the group (tab) of a part; unknown categories: «Sachen & Wertsachen»"""
	for i in range(GROUPS.size()):
		if sec in GROUPS[i][1]:
			return i
	return 3


func _build_groups() -> void:
	"""3D-4.22: 5 tabs (groups), in each the parts with a title; filter chips «Alle · …» when a group has several parts"""
	var names := {}
	for c in Obj.cats():
		names[c[0]] = c[1]
	var gsecs := []
	for i in range(GROUPS.size()):
		gsecs.append((GROUPS[i][1] as Array).duplicate())
	for c in Obj.cats():                               # a new category that no group lists
		if group_of(c[0]) == 3 and not c[0] in gsecs[3]:
			gsecs[3].append(c[0])
	for i in range(GROUPS.size()):
		var sc := ScrollContainer.new()
		sc.name = GROUPS[i][0]
		sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		tabs.add_child(sc)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 8)
		sc.add_child(v)
		var secs: Array = gsecs[i]
		_chip_on[i] = ""
		_chips[i] = {}
		if secs.size() > 1:
			var fl := HFlowContainer.new()
			fl.add_theme_constant_override("h_separation", 6)
			fl.add_theme_constant_override("v_separation", 6)
			v.add_child(fl)
			for sid in [""] + secs:
				var cb := Button.new()
				cb.text = "Alle" if sid == "" else str(SEC_NAMES.get(sid, names.get(sid, sid)))
				cb.focus_mode = Control.FOCUS_NONE
				var gi: int = i
				var sid_: String = sid
				cb.pressed.connect(func(): _chip(gi, sid_))
				fl.add_child(cb)
				_chips[i][sid] = cb
		for sid in secs:
			var title := str(SEC_NAMES.get(sid, names.get(sid, sid)))
			var box := VBoxContainer.new()
			box.add_theme_constant_override("separation", 6)
			v.add_child(box)
			var hl := UI.small(title, UI.TXT)
			hl.add_theme_font_size_override("font_size", 12)
			box.add_child(hl)
			_secs[sid] = [i, box, title]
			if sid == "guard":
				box.add_child(UI.small("Wegnehmen und schauen, ob MoveEye es merkt (Referenz-Scan; Velo und Kühlbox auch Spielziel «Diebstahl»):", UI.MUT))
				_guard_box = VBoxContainer.new()
				box.add_child(_guard_box)
			elif sid == "photo":
				box.add_child(UI.small("Foto / Panorama deines echten Platzes als Hintergrund – am besten mit dem Handy von dort, wo MoveEye steht (Panorama: ganz herum drehen). Auch: Bild einfach ins Fenster ziehen. Richtung und Winkel unter «Szene · Foto des Platzes».", UI.MUT))
				if main.zwilling != null:
					main.zwilling.build_tab(box)
			else:
				if sid == "platz":
					box.add_child(UI.small("Dein Zelt und dein Auto – anklicken und in die Welt klicken (oder hineinziehen):", UI.MUT))
				var g := GridContainer.new()
				g.columns = 6
				g.add_theme_constant_override("h_separation", 6)
				g.add_theme_constant_override("v_separation", 6)
				box.add_child(g)
				_grids[sid] = g
		_paint_chips(i)


func _chip(gi: int, sid: String) -> void:
	_chip_on[gi] = sid
	_paint_chips(gi)
	_filter()


func _paint_chips(gi: int) -> void:
	"""the chosen filter blue (like the segment switches and the active state of MoveEye)"""
	for sid in _chips.get(gi, {}):
		var b: Button = _chips[gi][sid]
		var on: bool = str(_chip_on.get(gi, "")) == sid
		if UI.kacheln:
			Teile.gewaehlt(b, on)
			continue
		b.remove_theme_stylebox_override("pressed")
		b.remove_theme_color_override("font_hover_color")
		b.remove_theme_color_override("font_focus_color")
		for n in ["normal", "hover"]:
			if on:
				b.add_theme_stylebox_override(n, UI.box(UI.ACC, UI.ACC, 10, 6))
			else:
				b.remove_theme_stylebox_override(n)
		b.add_theme_color_override("font_color", Color.WHITE if on else UI.TXT)


func open_sec(sid: String) -> void:
	"""3D-4.22: open the window at one part (e.g. «guard» = Bewachte Sachen, «photo» = Foto des Platzes)"""
	if not _secs.has(sid):
		open()
		return
	var gi: int = _secs[sid][0]
	_search.text = ""
	_chip_on[gi] = sid if _chips.get(gi, {}).has(sid) else ""
	_paint_chips(gi)
	open(gi)
	_filter()


static func guard_names(props: Dictionary) -> Array:
	"""3D-4.7 («Dinge wegnehmen zusammenlegen»): ALL things of the scene that can be taken away (main.test_props: Velo, Zelt,
	Tisch, Kühlboxen, Grill … - the same as the theft game and the reference scan use); the theft things first"""
	var out := []
	for nm in Plus.THEFT_OBJ:
		if props.has(nm):
			out.append(nm)
	for nm in props:
		if not nm in out:
			out.append(nm)
	return out


static func guard_label(nm: String) -> String:
	return str(Plus.THEFT_OBJ[nm][2]) if Plus.THEFT_OBJ.has(nm) else nm    # 3D-4.x: valuables of the catalogue are named like their tile


func _paint_guard() -> void:
	"""the guarded things of this scene (main.test_props, the same as the theft game uses): there / taken away"""
	if _guard_box == null:
		return
	for c in _guard_box.get_children():
		c.queue_free()
	var n := 0
	for nm in guard_names(main.test_props):
		var nd = main.test_props.get(nm, null)
		if nd == null or not is_instance_valid(nd):
			continue
		n += 1
		var r := HBoxContainer.new()
		r.add_theme_constant_override("separation", 8)
		if not UI.kacheln:
			_guard_box.add_child(r)
		var l := Label.new()
		l.text = "%s – %s" % [guard_label(nm), "steht da" if nd.visible else "weggenommen"]
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.add_child(l)
		var b := Button.new()
		b.text = "Zurückstellen" if not nd.visible else "Wegnehmen (Test: merkt es MoveEye?)"
		var name_: String = nm
		b.pressed.connect(func():
			var n2 = main.test_props.get(name_, null)
			main.set_prop(name_, n2 == null or not is_instance_valid(n2) or not n2.visible)
			_paint_guard())
		if UI.kacheln:
			Teile.zeile(_guard_box, l.text, [b])
			r.free()
			continue
		r.add_child(b)
	if n == 0:
		_guard_box.add_child(UI.small("In «%s» gibt es nichts zum Wegnehmen (Szene «Camping-Platz»: Velo, Zelt, Tisch, Kühlbox, Grill)." % main.Scenes.name_of(main.scene)))


func open(tab := -1) -> void:
	if not _built:
		_built = true
		_fill()
	visible = true
	if tab >= 0 and tab < tabs.get_tab_count():
		tabs.current_tab = tab
	get_parent().move_child(self, -1)
	_paint_list()
	_paint_guard()
	if not _thumbs_done:
		_thumbs_done = true
		_make_thumbs()


func close() -> void:
	visible = false
	if main.place_kind.begins_with("obj:") or main.place_kind.begins_with("twin_") or main.place_kind in _tiles:
		main.place_kind = ""
	_paint()


func toggle() -> void:
	if visible:
		close()
	else:
		open()


func _process(_dt: float) -> void:
	if not visible:
		return
	if UI.kacheln:
		_flach(Teile.handy(main) and get_viewport_rect().size.y < 480.0)
	if UI.kacheln:                                     # as many columns as there is room (phone: three)
		var n := clampi(int((tabs.size.x + 10.0) / 116.0), 3, 7)
		for sid in _grids:
			if _grids[sid].columns != n:
				Teile.Kacheln.merk(_grids[sid], "columns", n)
	if Teile.einpassen(self, main):
		return
	var vs := get_viewport_rect().size
	var w := minf(760.0, vs.x - (420.0 if main.ui_root.visible else 30.0))
	size = Vector2(w, minf(470.0 if not UI.kacheln else 620.0, vs.y - 160.0))
	position = Vector2(14, vs.y - size.y - 110)


# ---- the tiles -----------------------------------------------------------------------------------------------------------
func _fill() -> void:
	for d in PLATZ_TILES:                              # 3D-4.x: your tent and car (zwilling.gd places them)
		_tile("platz", d[0], d[2], "", obj_thumbs.get(str(d[0]).trim_prefix("twin")), d[3])
	for k in main.VISITOR_LIST:                        # people and walking animals: the visitors with their moving pictures
		var kind: String = k[0]
		var cat := "people" if kind in main.PEOPLE_KINDS else ("animals" if kind in ANIMAL_VISITORS else "")
		if cat == "":
			continue
		var coco: String = "person" if cat == "people" else {"cat": "cat", "dog": "dog", "horse": "horse", "sheep": "sheep", "cow": "cow"}.get(kind, "Tier (2. KI)")
		_tile(cat, kind, k[1], coco, main.thumbs.get(kind), "läuft")
	for k in VEHICLE_VISITORS:
		_tile("vehicles", k[0], k[1], k[2], main.thumbs.get(k[0]), "fährt")
	for kind in Obj.kinds():
		var d: Dictionary = Obj.def(kind)
		var how := "steht"
		if main.objplus != null:
			how = main.objplus.tile_how(kind)          # 3D-4.x: «kann gestohlen werden», «bewegt sich im Wind», «lockt Tiere an» …
		_tile(d["cat"], "obj:" + kind, d["n"], str(d["coco"]) if str(d["coco"]) != "" else "–", null, how)


func _tile(cat: String, key: String, name_: String, coco: String, tex, how: String) -> void:
	var b := Button.new()
	b.custom_minimum_size = Vector2(96, 104)
	b.clip_text = true
	b.focus_mode = Control.FOCUS_NONE
	b.tooltip_text = ("%s · KI: %s · %s" % [name_, coco, how] if coco != "" else "%s · %s" % [name_, how]) + " – anklicken und in die Welt klicken, oder hineinziehen"
	if coco == "–":
		b.tooltip_text += "\nKI: – = die KI von MoveEye kennt es nicht (Prüfstand: darf keinen Alarm auslösen)"
	b.set_meta("search", (name_ + " " + coco + " " + key).to_lower())
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	v.add_theme_constant_override("separation", 1)
	b.add_child(v)
	var tr := TextureRect.new()
	tr.custom_minimum_size = Vector2(84, 58)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tr.texture = tex
	tr.name = "pic"
	v.add_child(tr)
	var l := Label.new()
	l.text = name_
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 11)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(88, 0)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(l)
	var c := Label.new()
	c.text = "KI: " + coco if coco != "" else "Dein Zeug"
	c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_theme_font_size_override("font_size", 9)
	c.add_theme_color_override("font_color", UI.MUT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(c)
	b.pressed.connect(func():
		main.place_kind = "" if main.place_kind == key else key
		_paint()
		if main.place_kind != "":
			main.start_info = ("Setzen: %s – in die Welt klicken, Esc = abbrechen" if key.begins_with("twin_") else "Setzen: %s – in die Welt klicken (mehrmals), Esc = fertig") % name_)
	b.set_drag_forwarding(func(_p):
		main.drag_kind = key
		var pv := TextureRect.new()
		pv.texture = tr.texture
		pv.custom_minimum_size = Vector2(72, 60)
		pv.size = Vector2(72, 60)
		pv.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pv.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		b.set_drag_preview(pv)
		return {"visitor": key}, func(_p, _d): return false, func(_p, _d): pass)
	_grids[cat].add_child(b)
	_tiles[key] = b
	if UI.kacheln:
		_kachel(b)


func _paint() -> void:
	for k in _tiles:
		var on: bool = main.place_kind == k
		if UI.kacheln:                                 # the chosen one blue
			for st in ["normal", "hover", "pressed"]:
				Teile.Kacheln.merk(_tiles[k], "theme_override_styles/" + st, UI.ka_box("akz" if on or st == "pressed" else "panel"))
			for i in [1, 2]:
				_tiles[k].get_child(0).get_child(i).add_theme_color_override("font_color", UI.ka("akz_t" if on else ("txt" if i == 1 else "mut")))
			continue
		_tiles[k].add_theme_stylebox_override("normal", UI.box(UI.ACC.darkened(0.5) if on else UI.BTN2, UI.ACC if on else UI.LINE, 10, 4, 2 if on else 1))


func _filter() -> void:
	"""3D-4.22: the search finds everything (all groups; the first group with a hit opens, the chips are ignored);
	without search the chip of the group decides which parts are shown"""
	var q := _search.text.strip_edges().to_lower()
	var first := -1
	for sid in _secs:
		var gi: int = _secs[sid][0]
		var box: VBoxContainer = _secs[sid][1]
		var n := 0
		if _grids.has(sid):
			for b in _grids[sid].get_children():
				var ok: bool = q == "" or str(b.get_meta("search")).contains(q)
				b.visible = ok
				if ok:
					n += 1
		elif q != "" and str(_secs[sid][2]).to_lower().contains(q):
			n = 1                                      # «Bewachte Sachen» / «Foto des Platzes» found by their title
		var chip: String = str(_chip_on.get(gi, ""))
		box.visible = (n > 0) if q != "" else (chip == "" or chip == sid)
		if q != "" and n > 0 and (first < 0 or gi < first):
			first = gi
	for gi in _chips:                                  # while searching the chips are not in use
		for sid in _chips[gi]:
			_chips[gi][sid].disabled = q != ""
	if first >= 0:
		tabs.current_tab = first


func _make_thumbs() -> void:
	"""a picture of every object, once: one small world, the objects one after the other"""
	var vp := SubViewport.new()
	vp.size = Vector2i(128, 96)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 30
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.8, 0.82, 0.88)
	e.ambient_light_energy = 0.75
	cam.environment = e
	vp.add_child(cam)
	var sun_ := DirectionalLight3D.new()
	sun_.rotation = Vector3(deg_to_rad(-45), deg_to_rad(-35), 0)
	sun_.light_energy = 1.3
	vp.add_child(sun_)
	for kind in ["_tent", "_car"] + Obj.kinds():
		var n: Node3D = _platz_model(kind) if kind.begins_with("_") else Obj.build(main, kind)   # 3D-4.x: + tent / car of «Dein Platz»
		for ch in n.get_children():                    # the thermal twins are not needed here
			if ch is MeshInstance3D and (ch as MeshInstance3D).layers != 1:
				ch.visible = false
		vp.add_child(n)
		var box := AABB()
		var first := true
		for ch in n.find_children("*", "MeshInstance3D", true, false):   # 3D-4.x: also the parts under a pivot (objekte_neu.gd)
			if ch.visible and (ch as MeshInstance3D).layers == 1:
				var a: AABB = n.global_transform.affine_inverse() * (ch as MeshInstance3D).global_transform * (ch as MeshInstance3D).mesh.get_aabb() if ch.is_inside_tree() else (ch as MeshInstance3D).transform * (ch as MeshInstance3D).mesh.get_aabb()
				box = a if first else box.merge(a)
				first = false
		box = AABB(box.position * n.scale, box.size * n.scale)
		var c := box.get_center()
		var r := maxf(0.05, box.size.length() * 0.5)
		cam.position = c + Vector3(0.9, 0.55, 1.3).normalized() * r * 3.6
		cam.look_at(c, Vector3.UP)
		await get_tree().process_frame
		await get_tree().process_frame
		var img := vp.get_texture().get_image()
		obj_thumbs[kind] = ImageTexture.create_from_image(img)
		var tk: String = ("twin" + kind) if kind.begins_with("_") else "obj:" + kind
		if _tiles.has(tk):
			var pic: TextureRect = _tiles[tk].find_child("pic", true, false)
			if pic != null:
				pic.texture = obj_thumbs[kind]
		n.queue_free()
	vp.queue_free()


func _platz_model(kind: String) -> Node3D:
	"""only for the picture of the tile: the tent like zwilling._build_item builds it, a simple parked car"""
	var n := Node3D.new()
	var parts := [[Vector3(2.6, 1.5, 2.4), Vector3(0, 0.75, 0), Color(0.25, 0.45, 0.3)], [Vector3(2.9, 1.58, 2.0), Vector3(0, 0.78, 0), Color(0.2, 0.38, 0.25)],
			[Vector3(0.9, 0.9, 0.02), Vector3(0, 0.45, 1.21), Color(0.1, 0.08, 0.06)]]
	if kind == "_car":
		parts = [[Vector3(1.8, 0.7, 4.2), Vector3(0, 0.6, 0), Color(0.75, 0.75, 0.78)], [Vector3(1.6, 0.55, 2.2), Vector3(0, 1.22, -0.2), Color(0.3, 0.35, 0.42)]]
		for w in [Vector3(-0.85, 0.32, 1.3), Vector3(0.85, 0.32, 1.3), Vector3(-0.85, 0.32, -1.3), Vector3(0.85, 0.32, -1.3)]:
			parts.append([Vector3(0.25, 0.64, 0.64), w, Color(0.08, 0.08, 0.08)])
	for d in parts:
		var mi := MeshInstance3D.new()
		var pm = PrismMesh.new() if kind == "_tent" else BoxMesh.new()
		pm.size = d[0]
		mi.mesh = pm
		mi.position = d[1]
		var mt := StandardMaterial3D.new()
		mt.albedo_color = d[2]
		mi.material_override = mt
		n.add_child(mi)
	return n


# ---- placing, keeping ------------------------------------------------------------------------------------------------------
func is_obj(key: String) -> bool:
	return key.begins_with("obj:")


func place_at_screen(key: String, sp: Vector2) -> void:
	var cam: Camera3D = main.view_cam
	var from := cam.project_ray_origin(sp)
	var hit = main.ground_hit(from, cam.project_ray_normal(sp))
	if hit == null or from.distance_to(hit) > 400.0:
		return
	add_object(key.trim_prefix("obj:"), Vector3(hit.x, 0, hit.z), randf_range(0.0, 360.0))


func add_object(kind: String, p: Vector3, rot_deg: float, save := true) -> void:
	if Obj.def(kind).is_empty():
		return
	var n: Node3D = Obj.build(main, kind)
	n.position = Vector3(p.x, main.ground_y(p.x, p.z), p.z)
	n.rotation.y = deg_to_rad(rot_deg)
	main.scene_parent.add_child(n)
	_nodes.append(n)
	var o = Obj.def(kind).get("o")
	if o != null:
		main.add_obstacle_box(n.position, float(o[0]), float(o[1]), n.rotation.y)
		main.set_obstacle_boden(kind in MIT_BODEN)
	if main.objplus != null:
		main.objplus.on_placed(n, kind)                # 3D-4.x: wind, light, smoke, lures, valuables (objekte_plus.gd)
	if save:
		main.gras_frei()
		var arr: Array = placed.get(main.scene, [])
		arr.append({"k": kind, "x": snappedf(p.x, 0.01), "z": snappedf(p.z, 0.01), "r": snappedf(rot_deg, 0.1)})
		placed[main.scene] = arr
		_save()
		_paint_list()


func rebuild() -> void:
	"""called after a scene was built: put this scene's objects back"""
	_nodes.clear()
	if visible:
		_paint_guard.call_deferred()
	for e in placed.get(main.scene, []):
		add_object(str(e["k"]), Vector3(float(e["x"]), 0, float(e["z"])), float(e.get("r", 0.0)), false)


func remove(i: int) -> void:
	var arr: Array = placed.get(main.scene, [])
	if i < 0 or i >= arr.size():
		return
	arr.remove_at(i)
	placed[main.scene] = arr
	_save()
	main.set_scene(main.scene)                         # obstacles too: the scene is built again
	_paint_list()


func clear_scene() -> void:
	placed[main.scene] = []
	_save()
	main.set_scene(main.scene)
	_paint_list()


func _paint_list() -> void:
	if _list == null:
		return
	for c in _list.get_children():
		c.queue_free()
	var arr: Array = placed.get(main.scene, [])
	if UI.kacheln:
		_liste_kacheln(arr)
		return
	_list.remove_theme_constant_override("separation")
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	_list.add_child(h)
	var l := UI.small("%d Gegenstände in «%s»" % [arr.size(), main.Scenes.name_of(main.scene)], UI.TXT)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	var tw: Array = main.zwilling.cur().get("items", []) if main.zwilling != null else []
	if not tw.is_empty():                              # 3D-4.x: tent / car of «Dein Platz»
		var th := HBoxContainer.new()
		_list.add_child(th)
		var tl := Label.new()
		tl.text = "Dein Zelt / Auto: %d" % tw.size()
		tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		th.add_child(tl)
		var tb := Button.new()
		tb.text = "Weg"
		tb.pressed.connect(func(): main.zwilling.clear_items(); _paint_list())
		th.add_child(tb)
	if not arr.is_empty():
		var cb := Button.new()
		cb.text = "Alle entfernen"
		cb.pressed.connect(clear_scene)
		h.add_child(cb)
	for i in range(arr.size()):
		var e: Dictionary = arr[i]
		var r := HBoxContainer.new()
		_list.add_child(r)
		var t := Label.new()
		t.text = "%s  ·  %.0f / %.0f m" % [Obj.def(str(e["k"])).get("n", e["k"]), float(e["x"]), float(e["z"])]
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.add_child(t)
		var x := Button.new()
		x.text = "Weg"
		x.pressed.connect(remove.bind(i))
		r.add_child(x)


func _liste_kacheln(arr: Array) -> void:
	"""«Kacheln»: the same lines and buttons as in _paint_list, each line a field"""
	_list.add_theme_constant_override("separation", 10)
	_list.add_child(Teile.ueberschrift("%d Gegenstände in «%s»" % [arr.size(), main.Scenes.name_of(main.scene)]))
	var kn := func(t: String, cb: Callable) -> Button:
		var b := Button.new()
		b.text = t
		b.pressed.connect(cb)
		return b
	if not arr.is_empty():
		var h := HFlowContainer.new()
		_list.add_child(h)
		h.add_child(kn.call("Alle entfernen", clear_scene))
		Teile.Kacheln.masse(h)
	var tw: Array = main.zwilling.cur().get("items", []) if main.zwilling != null else []
	if not tw.is_empty():
		Teile.zeile(_list, "Dein Zelt / Auto: %d" % tw.size(), [kn.call("Weg", func(): main.zwilling.clear_items(); _paint_list())])
	for i in range(arr.size()):
		var e: Dictionary = arr[i]
		Teile.zeile(_list, "%s  ·  %.0f / %.0f m" % [Obj.def(str(e["k"])).get("n", e["k"]), float(e["x"]), float(e["z"])], [kn.call("Weg", remove.bind(i))])


func _save() -> void:
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(placed))


func _load() -> void:
	if not FileAccess.file_exists(FILE):
		return
	var js = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if typeof(js) == TYPE_DICTIONARY:
		placed = js


func info() -> Dictionary:
	var guard := {}
	for nm in guard_names(main.test_props):
		var nd = main.test_props.get(nm, null)
		if nd != null and is_instance_valid(nd):
			guard[nm] = nd.visible
	var gl := []
	for g in GROUPS:
		gl.append(g[0])
	return {"visible": visible, "title": "Gegenstände", "tab": tabs.get_tab_title(tabs.current_tab), "groups": gl, "tabs": tabs.get_tab_count(), "guarded": guard,
			"platz_items": main.zwilling.cur().get("items", []).size() if main.zwilling != null else 0, "objects": Obj.kinds().size(), "coco": Obj.coco_count(), "scene": placed.get(main.scene, []).size(),
			"thumbs": obj_thumbs.size(), "tiles": _tiles.size()}
