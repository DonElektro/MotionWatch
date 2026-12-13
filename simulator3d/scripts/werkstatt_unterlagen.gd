extends RefCounted
## «Bauen» → Unterlagen (real-werkstatt-unterlagen, Besitzer 13.12.2026; gleich wie MoveEye /build, Teil 639we):
## Verkabeln oben zwei Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, ziehen = verschieben, Rad / zwei Finger
## = zoomen, Doppelklick = 2,5× bzw. zurück, Knöpfe − / + / Einpassen, ✕ schliesst), darunter der Kasten «Offen» mit den offenen
## Punkten der Verkabelung; Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt Speicherkarte» (Dokument lesbar, ✕).
## Entscheide des Besitzers: «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator» (gleiches Aussehen).
## Daten: res://inhalte/gehaeuse/unterlagen.json + unterlagen_pinout.jpg / unterlagen_strom.jpg (importer «keep», roh gelesen),
## erzeugt von werkzeuge/werkstatt_unterlagen.py aus hardware/gehaeuse/Dokumente/Verkabelung, docs/ und bau.json – dieselben
## Daten wie MoveEye 639ve. Titel und offene Punkte in 5 Sprachen aus der Datei; die Dokumente gibt es nur auf Deutsch (Hinweis).
## Drucken: «🔧 Nachrüsten (provisorisch)» (Besitzer 13.12.2026 «Ich will dieses Teil auch in der Werkstatt verfügbar haben», Gehäuse
## 6.3.5): Taster-Führung und Stopfen für den Taster PSW des X1206 – Hinweis, Vorschau / Skizze (gleiche Ansicht), je Teil Masse,
## Material, Druck und «STL speichern» (nach user://MoveEye_Druck/, Ordner wird geöffnet), «Dazu braucht es», «Einbau». Texte aus
## werkstatt_daten.gd BAU «nachruesten» (bau.json, T.t übersetzt), Dateien aus unterlagen.json «dateien» (nachruesten_*.stl).
## Ansicht: ein Fenster über «Bauen» (Symbol + Titel oben links, ✕ oben rechts) wie die Unterseiten-Hülle von MoveEye; Esc schliesst
## zuerst die Ansicht (werkstatt.gd). Tests: werkzeuge/werkstatt_unterlagen_test.gd.

const UI = preload("res://scripts/ui_style.gd")
const T = preload("res://scripts/i18n.gd")
const PFAD := "res://inhalte/gehaeuse/unterlagen.json"
const ORDNER := "res://inhalte/gehaeuse/"

var w                               # werkstatt.gd
var D := {}                         # unterlagen.json
var cur := ""                       # the open picture / document ("" = none)
var view: PanelContainer = null
var _ui := {}
var _tex := {}                      # id -> ImageTexture (loaded once)
var Z := {"s": 1.0, "x": 0.0, "y": 0.0, "min": 1.0}
var _drag := false
var _last := Vector2.ZERO
var last_saved := ""                # tests: the STL saved last (absolute path)
const DATA = preload("res://scripts/werkstatt_daten.gd")


func _init(werkstatt) -> void:
	w = werkstatt
	if FileAccess.file_exists(PFAD):
		var d = JSON.parse_string(FileAccess.get_file_as_string(PFAD))
		if d is Dictionary:
			D = d


func ok() -> bool:
	return not D.is_empty()


func tx(v) -> String:
	"""a text of the file in the current language (rm -> de, fr / it -> en -> de, like MoveEye gx)"""
	if v is Dictionary:
		var l := T.lang()
		for k in [l, "de" if l == "rm" else "en", "de"]:
			if str(v.get(k, "")) != "":
				return str(v[k])
		return ""
	return str(v)


func meta(id: String) -> Dictionary:
	var b: Dictionary = D.get("bilder", {})
	var d: Dictionary = D.get("doks", {})
	return b.get(id, d.get(id, {}))


func ids(tab: String) -> Array:
	var out := []
	for grp in ["bilder", "doks"]:
		var g: Dictionary = D.get(grp, {})
		var ks := g.keys()
		if grp == "bilder":
			ks = ["pinout", "strom"] if g.has("pinout") and g.has("strom") else ks     # the order of MoveEye: pin assignment first
		for k in ks:
			if str((g[k] as Dictionary).get("reiter", "")) == tab:
				out.append(str(k))
	return out


func buttons(pv: VBoxContainer, tab: String) -> void:
	"""the buttons on top of a tab (Verkabeln: and the box «Offen» below them)"""
	if not ok():
		return
	var l := ids(tab)
	if not l.is_empty():
		var r := HFlowContainer.new()
		r.add_theme_constant_override("h_separation", 8)
		r.add_theme_constant_override("v_separation", 8)
		pv.add_child(r)
		for id in l:
			var m := meta(id)
			var b := Button.new()
			b.text = str(m.get("ic", "")) + " " + tx(m.get("titel", {}))
			b.custom_minimum_size = Vector2(0, 40)
			UI.primary(b)
			var i: String = id
			b.pressed.connect(func(): open(i))
			r.add_child(b)
			_ui["btn_" + id] = b
	if tab == "verkabeln" and not (D.get("offen", []) as Array).is_empty():
		var pc := PanelContainer.new()
		var sb := UI.box(Color(Color("#b8860b"), 0.12), Color("#b8860b"), 8, 10, 0)
		sb.border_width_left = 4
		pc.add_theme_stylebox_override("panel", sb)
		pv.add_child(pc)
		_ui["offen"] = pc
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 3)
		pc.add_child(v)
		var h: Label = w._lbl(v, "⚠ " + T.t("Offen"), UI.TXT, true)
		_ui["offen_titel"] = h
		w._lbl(v, T.t("Noch nicht geklärt – vor dem Löten prüfen:"), UI.MUT)
		var n := 0
		for o in D["offen"]:
			w._lbl(v, "•  " + tx(o.get("text", {})))
			var s: Label = w._lbl(v, "    " + tx(o.get("pins", {})), UI.MUT)
			s.add_theme_font_size_override("font_size", 12)
			n += 1
		_ui["offen_n"] = n


func nachruesten(pv: VBoxContainer) -> void:
	"""«🔧 Nachrüsten (provisorisch)» at the end of Drucken (the same content as MoveEye #wu-nr)"""
	var N: Dictionary = DATA.BAU.get("nachruesten", {})
	if N.is_empty():
		return
	var pc := PanelContainer.new()
	var sb := UI.box(UI.FIELD, Color("#b8860b"), 10, 10, 0)
	sb.border_width_left = 4
	pc.add_theme_stylebox_override("panel", sb)
	pv.add_child(pc)
	_ui["nr"] = pc
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	pc.add_child(v)
	var ht: Label = w._lbl(v, T.t(str(N.get("titel", ""))), UI.TXT, true)
	_ui["nr_titel"] = ht
	w._lbl(v, "⚠ " + T.t(str(N.get("hinweis", ""))), Color("#d9a520"))
	var dat: Dictionary = D.get("dateien", {})
	var n_btn := 0
	for g in N.get("gruppen", []):
		w._lbl(v, T.t(str(g.get("titel", ""))), UI.TXT, true)
		w._lbl(v, T.t(str(g.get("text", ""))), UI.MUT)
		var br := HFlowContainer.new()
		br.add_theme_constant_override("h_separation", 8)
		v.add_child(br)
		for b in g.get("bilder", []):
			var bid := str(b.get("id", ""))
			if not (D.get("bilder", {}) as Dictionary).has(bid):
				continue
			var bb := Button.new()
			bb.text = str(b.get("ic", "")) + " " + T.t(str(b.get("titel", "")))
			bb.pressed.connect(func(): open(bid))
			br.add_child(bb)
			_ui["btn_" + bid] = bb
		for p in g.get("teile", []):
			var c: VBoxContainer = w._card(v)
			w._lbl(c, "%s  × %d" % [T.t(str(p.get("name", ""))), int(p.get("stueck", 1))], UI.TXT, true)
			w._lbl(c, T.t(str(p.get("masse", ""))), UI.MUT)
			w._lbl(c, T.t("Material") + ": " + T.t(str(p.get("material", ""))) + "  ·  " + T.t(str(p.get("druck", ""))), UI.MUT)
			var fn := str(p.get("datei", ""))
			if dat.has(fn):
				var sv := Button.new()
				sv.text = "⬇ " + T.t("STL speichern")
				sv.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
				UI.primary(sv)
				sv.pressed.connect(func(): save_stl(fn, true))
				c.add_child(sv)
				_ui["stl_" + fn] = sv
				n_btn += 1
		if not (g.get("material", []) as Array).is_empty():
			w._lbl(v, T.t("Dazu braucht es"), UI.TXT, true)
			for m in g["material"]:
				w._lbl(v, "•  " + T.t(str(m)))
		if not (g.get("schritte", []) as Array).is_empty():
			w._lbl(v, T.t("Einbau"), UI.TXT, true)
			var i := 0
			for s in g["schritte"]:
				i += 1
				w._lbl(v, "%d.  %s" % [i, T.t(str(s))])
	_ui["nr_stl"] = n_btn


func save_stl(name: String, show := false) -> String:
	"""an STL of «Nachrüsten» into user://MoveEye_Druck/ (the folder opens with show); returns the path or an empty text"""
	var e: Dictionary = D.get("dateien", {}).get(name, {})
	if e.is_empty():
		return ""
	var b := FileAccess.get_file_as_bytes(ORDNER + str(e.get("datei", "")))
	if b.size() != int(e.get("groesse", -1)):
		return ""
	DirAccess.make_dir_recursive_absolute("user://MoveEye_Druck")
	var p := "user://MoveEye_Druck/MoveEye_Nachruesten_" + name
	var f := FileAccess.open(p, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_buffer(b)
	f = null
	last_saved = ProjectSettings.globalize_path(p)
	if show:
		if w.mehr != null and w.mehr.has_method("toast"):
			w.mehr.toast(T.t("Gespeichert: %s") % last_saved)
		OS.shell_open(ProjectSettings.globalize_path("user://MoveEye_Druck"))
	return last_saved


func texture(id: String) -> ImageTexture:
	if _tex.has(id):
		return _tex[id]
	var b: Dictionary = D.get("bilder", {}).get(id, {})
	if b.is_empty():
		return null
	var bytes := FileAccess.get_file_as_bytes(ORDNER + str(b.get("datei", "")))
	var img := Image.new()
	if bytes.is_empty() or img.load_jpg_from_buffer(bytes) != OK:
		return null
	var t := ImageTexture.create_from_image(img)
	_tex[id] = t
	return t


func is_open() -> bool:
	return view != null and is_instance_valid(view)


func open(id: String) -> bool:
	var m := meta(id)
	if m.is_empty() or w.layer == null:
		return false
	close()
	var bild := (D.get("bilder", {}) as Dictionary).has(id)
	var tex: ImageTexture = texture(id) if bild else null
	if bild and tex == null:
		return false
	cur = id
	view = PanelContainer.new()
	view.theme = w.win.theme if w.is_open() else UI.theme()
	view.add_theme_stylebox_override("panel", UI.box(Color(UI.PANEL, 1.0), UI.LINE, 16, 12, 1))
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	for s in ["left", "top", "right", "bottom"]:
		view.set("offset_" + s, 16.0 if s in ["left", "top"] else -16.0)
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	w.layer.add_child(view)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 8)
	view.add_child(root)
	var hd := HBoxContainer.new()                     # the title row: symbol + title top left, ✕ top right
	hd.add_theme_constant_override("separation", 10)
	root.add_child(hd)
	var ic := Label.new()
	ic.text = str(m.get("ic", ""))
	ic.add_theme_font_size_override("font_size", 21)
	hd.add_child(ic)
	var tl := Label.new()
	tl.text = tx(m.get("titel", {}))
	tl.add_theme_font_override("font", UI.heading_font())
	tl.add_theme_font_size_override("font_size", 17)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hd.add_child(tl)
	_ui["titel"] = tl
	var x := Button.new()
	x.text = "✕"
	x.custom_minimum_size = Vector2(44, 44)
	x.tooltip_text = T.t("Schliessen (Esc)")
	x.pressed.connect(close)
	hd.add_child(x)
	_ui["x"] = x
	root.add_child(HSeparator.new())
	if bild:
		var zb := Control.new()
		zb.clip_contents = true
		zb.size_flags_vertical = Control.SIZE_EXPAND_FILL
		zb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		zb.mouse_filter = Control.MOUSE_FILTER_STOP
		zb.mouse_default_cursor_shape = Control.CURSOR_DRAG
		root.add_child(zb)
		var bg := ColorRect.new()                        # the pictures have a white background (like MoveEye)
		bg.color = Color.WHITE
		bg.set_anchors_preset(Control.PRESET_FULL_RECT)
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		zb.add_child(bg)
		var tr := TextureRect.new()
		tr.texture = tex
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_SCALE
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		zb.add_child(tr)
		_ui["zoom"] = zb
		_ui["tex"] = tr
		zb.gui_input.connect(_zoom_input)
		zb.resized.connect(func(): _paint())
		var cr := HBoxContainer.new()
		cr.add_theme_constant_override("separation", 8)
		root.add_child(cr)
		for d in [["−", T.t("Verkleinern"), 1.0 / 1.4], ["+", T.t("Vergrössern"), 1.4]]:
			var b := Button.new()
			b.text = str(d[0])
			b.tooltip_text = str(d[1])
			b.custom_minimum_size = Vector2(44, 40)
			var f: float = d[2]
			b.pressed.connect(func(): zoom(f))
			cr.add_child(b)
		var fb := Button.new()
		fb.text = T.t("Einpassen")
		fb.pressed.connect(fit)
		cr.add_child(fb)
		var hl := UI.small(T.t("Ziehen = verschieben · zwei Finger / Rad = zoomen · Doppeltipp = Zoom"))
		hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cr.add_child(hl)
		start.call_deferred()
	else:
		if T.lang() != "de":
			var nl := UI.small(T.t("Dieses Dokument gibt es nur auf Deutsch."))
			root.add_child(nl)
			_ui["note"] = nl
		var rt := RichTextLabel.new()
		rt.bbcode_enabled = true
		rt.text = str(m.get("bb", ""))
		rt.scroll_active = true
		rt.selection_enabled = true
		rt.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		root.add_child(rt)
		_ui["doc"] = rt
	return true


func close() -> void:
	if is_open():
		view.queue_free()
	view = null
	cur = ""
	for k in ["titel", "x", "zoom", "tex", "doc", "note"]:
		_ui.erase(k)


# ---- zoom / move (the same rules as MoveEye 639we: from the top as wide as the window, min = the whole picture, max 8×) --------
func _ratio() -> float:
	var b: Dictionary = D.get("bilder", {}).get(cur, {})
	return float(b.get("h", 1)) / max(1.0, float(b.get("w", 1)))


func _cs() -> Vector2:
	return (_ui["zoom"] as Control).size if _ui.has("zoom") else Vector2(1, 1)


func _min_s() -> float:
	var c := _cs()
	return minf(1.0, c.y / max(1.0, c.x * _ratio()))


func _paint() -> void:
	if not _ui.has("tex"):
		return
	var c := _cs()
	var iw: float = c.x * Z["s"]
	var ih: float = iw * _ratio()
	Z["x"] = (c.x - iw) / 2.0 if iw <= c.x else clampf(Z["x"], c.x - iw, 0.0)
	Z["y"] = (c.y - ih) / 2.0 if ih <= c.y else clampf(Z["y"], c.y - ih, 0.0)
	var tr: TextureRect = _ui["tex"]
	tr.position = Vector2(Z["x"], Z["y"])
	tr.size = Vector2(iw, ih)


func zoom_at(f: float, p: Vector2) -> void:
	Z["min"] = _min_s()
	var s2 := clampf(Z["s"] * f, Z["min"], 8.0)
	var k: float = s2 / Z["s"]
	Z["x"] = p.x - (p.x - Z["x"]) * k
	Z["y"] = p.y - (p.y - Z["y"]) * k
	Z["s"] = s2
	_paint()


func zoom(f: float) -> void:
	zoom_at(f, _cs() / 2.0)


func start() -> void:
	Z["min"] = _min_s()
	Z["s"] = 1.0
	Z["x"] = 0.0
	Z["y"] = 0.0
	_paint()


func fit() -> void:
	Z["min"] = _min_s()
	Z["s"] = Z["min"]
	Z["x"] = 0.0
	Z["y"] = 0.0
	_paint()


func move(d: Vector2) -> void:
	Z["x"] += d.x
	Z["y"] += d.y
	_paint()


func _zoom_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		var mb := ev as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			zoom_at(1.15, mb.position)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			zoom_at(1.0 / 1.15, mb.position)
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.double_click:
				if Z["s"] > 1.6:
					start()
				else:
					zoom_at(2.5 / Z["s"], mb.position)
			_drag = mb.pressed
			_last = mb.position
	elif ev is InputEventMouseMotion and _drag:
		var mm := ev as InputEventMouseMotion
		move(mm.position - _last)
		_last = mm.position
	elif ev is InputEventMagnifyGesture:
		var mg := ev as InputEventMagnifyGesture
		zoom_at(mg.factor, mg.position)
	elif ev is InputEventPanGesture:
		move(-(ev as InputEventPanGesture).delta * 8.0)


func info() -> Dictionary:
	var tr: TextureRect = _ui.get("tex")
	return {"ok": ok(), "open": is_open(), "cur": cur, "s": Z["s"], "x": Z["x"], "y": Z["y"], "min": Z["min"],
			"title": str((_ui["titel"] as Label).text) if _ui.has("titel") and is_instance_valid(_ui["titel"]) else "",
			"tex": [tr.texture.get_width(), tr.texture.get_height()] if tr != null and is_instance_valid(tr) and tr.texture != null else [],
			"doc": str((_ui["doc"] as RichTextLabel).get_parsed_text()).length() if _ui.has("doc") and is_instance_valid(_ui["doc"]) else 0,
			"note": _ui.has("note") and is_instance_valid(_ui["note"]),
			"buttons": _ui.keys().filter(func(k): return str(k).begins_with("btn_") and is_instance_valid(_ui[k])).map(func(k): return str(k).substr(4)),
			"offen": int(_ui.get("offen_n", 0)) if _ui.has("offen") and is_instance_valid(_ui["offen"]) else 0,
			"nr": _ui.has("nr") and is_instance_valid(_ui["nr"]), "nr_stl": int(_ui.get("nr_stl", 0)),
			"nr_titel": str((_ui["nr_titel"] as Label).text) if _ui.has("nr_titel") and is_instance_valid(_ui["nr_titel"]) else "", "saved": last_saved}
