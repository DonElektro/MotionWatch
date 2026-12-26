extends RefCounted
## Stil «Kacheln» (Nr. sim-35): die Seiten des Spiel-Assistenten (gamewiz.gd _paint) als Kacheln – dieselben Punkte in derselben Reihenfolge mit
## derselben Wirkung (w.op), nur anders gezeichnet. Unterzeilen höchstens zwei Zeilen; der ganze Text der gewählten Karte steht unter den Karten.

const UI = preload("res://scripts/ui_style.gd")
const Teile = preload("res://scripts/kacheln_teile.gd")
const Pics = preload("res://scripts/wizpics.gd")


static func fortschritt(w, x0: float, x1: float, y: float) -> void:
	"""the steps: done and now blue, later grey; the name of the step below"""
	var p: Control = w.prog
	var st: Array = w.steps()
	var n := st.size()
	p.draw_polyline(PackedVector2Array([Vector2(x0, y), Vector2(x1, y)]), UI.ka("fill"), 4.0, true)
	p.draw_polyline(PackedVector2Array([Vector2(x0, y), Vector2(lerpf(x0, x1, w._prog_f / float(n - 1)), y)]), UI.ka("akz"), 4.0, true)
	var f := UI.ka_font()
	for i in n:
		var x := lerpf(x0, x1, float(i) / float(n - 1))
		if i == w.step:
			p.draw_circle(Vector2(x, y), 15.0, UI.ka("txt"))
		p.draw_circle(Vector2(x, y), 13.0, UI.ka("akz" if i <= w.step else "fill"))
		p.draw_string(f, Vector2(x - 12, y + 5), "✓" if i < w.step else str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, 24, 13, UI.ka("akz_t" if i <= w.step else "txt"))
		if w.flach() or (w.schmal() and i != w.step):
			continue
		var b := f.get_string_size(st[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		var bx: float = (p.size.x - b) / 2.0 if w.schmal() else clampf(x - b / 2.0, 0.0, p.size.x - b)      # (never beyond the edge)
		p.draw_string(f, Vector2(bx, y + 34), st[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UI.ka("txt" if i == w.step else "mut"))


static func _bild(w, v: String) -> Texture2D:
	if not w._tex.has(v):
		w._tex[v] = Pics.texture(v, 0.8)
	return w._tex[v]


static func _klappe(w, parent: Node, t: String, auf: bool, was: String) -> void:
	"""«Eigene Regeln», «Extras»: a field over the whole width with ⌄ / ›"""
	var ohne := t.trim_prefix("▾ ").trim_prefix("▸ ")
	var i := ohne.find(" – ")
	var g := Teile.gitter(parent)
	var b := Teile.kachel(w.plain(ohne.left(i) if i > 0 else ohne), w.plain(ohne.substr(i + 3)) if i > 0 else "", "gear", func(): w.op({"op": was, "value": not auf}))
	b.set_meta("k_name", w.plain(t))
	UI.chevron(b.get_child(0).get_child(2), auf, UI.ka("chev"))
	Teile.hinein(g, b)


static func seite(w, M: Dictionary) -> void:
	var body: VBoxContainer = w.body
	if w.error != "":
		body.add_child(Teile.text(w.plain(w.error), 13, "red"))
	body.add_child(Teile.text(w.plain(M["title"]), 22, "txt", true))
	if M["lead"] != "":
		body.add_child(Teile.text(w.plain(M["lead"]), 13, "mut"))
	if not M["quick"].is_empty():
		body.add_child(Teile.ueberschrift(w.plain(M["quick_title"])))
		var qg := Teile.gitter(body)
		for q in M["quick"]:
			var qv: String = q["v"]
			var pic: Texture2D = _bild(w, str(w.QUICK_PIC.get(qv, "mw"))) if str(q.get("pic", "")) != "" else null
			Teile.hinein(qg, Teile.wahl(w.plain(q["title"]), w.plain(q["text"]), func(): w.op({"op": "quick", "value": qv}), false, false, pic))
		_klappe(w, body, str(M["own_btn"]), w.own_open, "own")
		if str(M["own_title"]) != "":
			body.add_child(Teile.ueberschrift(w.plain(M["own_title"])))
	if M["last"] != "":
		var lt: String = w.plain("Wie letztes Mal: " + M["last"])
		var lg := Teile.gitter(body)
		var lb := Teile.kachel("Wie letztes Mal", w.plain(M["last"]), "clock", func(): w.op({"op": "last"}))
		lb.set_meta("k_name", lt)
		Teile.hinein(lg, lb)
	if not M["cards"].is_empty():
		var g := Teile.gitter(body)
		var k: String = M["key"]
		for c in M["cards"]:
			var v: String = c["v"]
			var cd := Teile.wahl(w.plain(c["title"]), w.plain(c["text"]), func(): w.op({"op": "pick", "key": k, "value": v}), c["on"], false, _bild(w, v), "" if M["cards"].all(func(x): return _bild(w, x["v"]) == null) else {"sprint": ":clock"}.get(v, ":pad"))
			cd.set_meta("k_karte", true)
			Teile.hinein(g, cd)
		for c in M["cards"]:                                  # the whole text of what is chosen
			if c["on"] and c["text"] != "":
				body.add_child(Teile.text("✓ " + w.plain(c["title"]) + ": " + w.plain(c["text"]), 13, "mut"))
	var basic: Container = null
	var extra: Container = null
	for o in M["options"]:
		if o["extra"]:
			if extra == null:
				_klappe(w, body, ("▾ " if w.extras_open else "▸ ") + str(M["extras_label"]), w.extras_open, "extras")
				extra = Teile.gitter(body)
				extra.set_meta("k_zu", not w.extras_open)
			if w.extras_open:
				Teile.hinein(extra, _option(w, o))
		else:
			if basic == null:
				body.add_child(Teile.ueberschrift("Wer spielt mit?" if w.step == 3 else "Einstellungen"))
				basic = Teile.gitter(body)
			Teile.hinein(basic, _option(w, o))
	if w.step == 3:
		_start(w, M)


static func _option(w, o: Dictionary) -> Control:
	"""one setting as a field (like in the panel): switch, slider or choice"""
	var id: String = o["id"]
	var merke := func():
		w.seq += 1
		w._painted = w.seq * 100 + (1 if w.main.game.open else 0) * 10 + mini(9, w.main.game.count())
	var voll: String = w.plain(o["label"])
	var f: BoxContainer = HBoxContainer.new() if o["type"] == "toggle" else VBoxContainer.new()
	f.tooltip_text = voll
	f.mouse_filter = Control.MOUSE_FILTER_PASS
	var l := Teile.zwei_zeilen(Teile.text("", 15, "txt", o["type"] == "toggle"), voll)
	match o["type"]:
		"toggle":
			f.add_child(l)
			var cb := CheckButton.new()
			cb.button_pressed = bool(o["value"])
			cb.toggled.connect(func(x): w.W[id] = x; merke.call())
			f.add_child(cb)
			Teile.Kacheln.feld(f, "schalter")
			return f
		"range":
			var h := HBoxContainer.new()
			h.add_child(l)
			var vl := Teile.text("%d%s" % [int(o["value"]), o["unit"]], 15, "txt", true)
			vl.autowrap_mode = TextServer.AUTOWRAP_OFF
			vl.size_flags_horizontal = Control.SIZE_FILL
			h.add_child(vl)
			f.add_child(h)
			var s := HSlider.new()
			s.min_value = o["min"]
			s.max_value = o["max"]
			s.step = 1
			s.value = float(o["value"])
			s.custom_minimum_size = Vector2(0, 44)
			var unit: String = o["unit"]
			s.value_changed.connect(func(x): vl.text = "%d%s" % [int(x), unit]; w.W[id] = int(x) if typeof(w.W[id]) == TYPE_INT else float(x); merke.call())
			f.add_child(s)
		"select":
			f.add_child(l)
			var ob := OptionButton.new()
			var opts: Array = o.get("options", w.LIVES)
			for i in range(opts.size()):
				ob.add_item(opts[i][1])
				if str(opts[i][0]) == str(o["value"]):
					ob.select(i)
			ob.clip_text = true
			ob.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			ob.custom_minimum_size = Vector2(44, 44)
			ob.item_selected.connect(func(i): w.W[id] = (int(opts[i][0]) if typeof(w.W[id]) == TYPE_INT else str(opts[i][0])); merke.call())
			f.add_child(ob)
	Teile.Kacheln.feld(f, "zeile")
	f.set_meta("k_feld", true)
	return f


static func _karte(parent: Node) -> VBoxContainer:
	var pc := PanelContainer.new()
	pc.add_theme_stylebox_override("panel", UI.ka_box("panel", UI.KA_RUND, 14))
	parent.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	pc.add_child(v)
	return v


static func _knopf(parent: Node, t: String, cb: Callable) -> void:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(44, 44)
	b.pressed.connect(cb)
	parent.add_child(b)


static func _reihe(parent: Node) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 8)
	f.add_theme_constant_override("v_separation", 8)
	parent.add_child(f)
	return f


static func _start(w, M: Dictionary) -> void:
	"""the last page: who plays (QR code), «Mehr», summary and rules"""
	var body: VBoxContainer = w.body
	var main = w.main
	var G: Dictionary = M["game"]
	body.add_child(Teile.ueberschrift("Mitspielen"))
	var pv := _karte(body)
	var pr: BoxContainer = VBoxContainer.new() if w.schmal() else HBoxContainer.new()
	pr.add_theme_constant_override("separation", 14)
	pv.add_child(pr)
	if G["open"]:
		var qr := TextureRect.new()
		qr.custom_minimum_size = Vector2(150, 150)
		qr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		qr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		qr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		qr.texture = main.game.Qr.texture(G["url"], 4)
		Teile.bild(qr)
		pr.add_child(qr)
	var pt := VBoxContainer.new()
	pt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pt.add_theme_constant_override("separation", 8)
	pr.add_child(pt)
	pt.add_child(Teile.text(("Handys: QR-Code scannen (gleiches WLAN) oder %s öffnen" % G["url"]) if G["open"] else "Handys: nach «Spiel öffnen» erscheint hier der QR-Code.", 13, "mut"))
	pt.add_child(Teile.text("Dabei: %d (laufen höchstens %d, die anderen schauen zu und tippen)" % [G["players"], int(G["max"])], 15, "txt"))
	var lr := _reihe(pt)
	_knopf(lr, "Hier am PC mitspielen", func(): w._apply_and_open(); main.localplay.start("runner"))
	if str(w.W.get("game_mode")) in ["guard", "seek"]:
		_knopf(lr, "Fänger am PC" if str(w.W.get("game_mode")) == "seek" else "Wächter am PC", func(): w._apply_and_open(); main.localplay.start("guard"))
	if not (M.get("actions", []) as Array).is_empty():
		body.add_child(Teile.ueberschrift("Mehr"))
		var ag := Teile.gitter(body)
		for a in M["actions"]:
			var aid: String = a["id"]
			Teile.hinein(ag, Teile.kachel(w.plain(str(a["label"])), "", {"tv_mode": "meter", "spectate_now": "camera", "game_board_reset": "star", "game_report_send": "chat"}.get(aid, "gear"),
					func(): w.op({"op": "act", "value": aid})))
	body.add_child(Teile.ueberschrift("Zusammenfassung"))
	var sg := _karte(body)
	var gs := GridContainer.new()
	gs.columns = 2
	gs.add_theme_constant_override("h_separation", 16)
	gs.add_theme_constant_override("v_separation", 4)
	sg.add_child(gs)
	for p in M["summary"]:
		var pl := Teile.text(w.plain(p[0]), 13, "mut")
		pl.autowrap_mode = TextServer.AUTOWRAP_OFF
		pl.size_flags_horizontal = Control.SIZE_FILL
		pl.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		gs.add_child(pl)
		gs.add_child(Teile.text(w.plain(p[1]), 13, "txt"))
	var rg := Teile.gitter(body)
	var rbox := _karte(body)
	rbox.get_parent().visible = false
	for r in M["rules"]:
		rbox.add_child(Teile.text(w.plain("• " + r), 13, "txt"))
	var rb := [null]
	rb[0] = Teile.kachel("Regeln (%d)" % M["rules"].size(), "", "book", func():
		rbox.get_parent().visible = not rbox.get_parent().visible
		UI.chevron(rb[0].get_child(0).get_child(2), rbox.get_parent().visible, UI.ka("chev")))
	Teile.hinein(rg, rb[0])
