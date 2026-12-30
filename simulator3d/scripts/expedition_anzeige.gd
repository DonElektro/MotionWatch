extends CanvasLayer
## Expedition: was am Bildschirm steht. Die Auftragstafel (Karte mit den sechs Punkten, Auftrag, Roboter, «Losfahren»), unterwegs die
## Leiste oben (Pfeil, Meter, Ladung), die Meldungen und der Abschluss. Logik: expedition.gd (ex).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const RL = preload("res://scripts/roboter_labor.gd")
const Bt = preload("res://scripts/bergtal.gd")
const DUNKEL := Color(0.08, 0.1, 0.13, 0.95)
const ORANGE := Color("#ef9f27")

var ex
var wurzel: Control
var knopf: Button                      # «Auftragstafel» in der Halle
var tafel: PanelContainer = null
var leiste: PanelContainer = null
var gewaehlt := "brot"
var _pfeil: Control
var _zeile: Label
var _last: Label
var _balken: Control
var _melde: Label
var _melde_t := 0.0
var waerme: PanelContainer = null      # das Wärmebild (expedition_suche.gd)
var _w_bild: TextureRect
var _abschluss: PanelContainer = null
var _w := {}


func _ready() -> void:
	layer = 27
	wurzel = Control.new()
	wurzel.set_anchors_preset(Control.PRESET_FULL_RECT)
	wurzel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wurzel.theme = UI.theme()
	add_child(wurzel)
	knopf = _knopf(T.t("Auftragstafel"), func(): tafel_zeigen())
	knopf.name = "auftragstafel"
	knopf.visible = false
	_orange(knopf)
	wurzel.add_child(knopf)
	waerme = PanelContainer.new()
	waerme.name = "waerme"
	waerme.visible = false
	waerme.mouse_filter = Control.MOUSE_FILTER_IGNORE
	waerme.add_theme_stylebox_override("panel", UI.box(DUNKEL, Color(ORANGE, 0.7), 12, 6, 1))
	wurzel.add_child(waerme)
	_w_bild = TextureRect.new()
	_w_bild.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_w_bild.stretch_mode = TextureRect.STRETCH_SCALE
	_w_bild.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_w_bild.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sm := ShaderMaterial.new()
	sm.shader = preload("res://shaders/expedition_waerme.gdshader")
	_w_bild.material = sm
	waerme.add_child(_w_bild)
	_melde = Label.new()
	_melde.name = "meldung"
	_melde.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_melde.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_melde.add_theme_font_size_override("font_size", 18)
	_melde.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_melde.add_theme_constant_override("outline_size", 7)
	_melde.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_melde.visible = false
	wurzel.add_child(_melde)


func _knopf(text: String, tun: Callable, hoch := 44.0) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(44, hoch)
	b.pressed.connect(tun)
	return b


func _orange(b: Button) -> void:
	for z in [["normal", 0.0], ["hover", 0.1], ["pressed", -0.15]]:
		var c := ORANGE.lightened(z[1]) if float(z[1]) >= 0.0 else ORANGE.darkened(-float(z[1]))
		b.add_theme_stylebox_override(z[0], UI.box(c, c, 12, 10, 0))
	b.add_theme_stylebox_override("disabled", UI.box(Color("#3a3f47"), Color("#3a3f47"), 12, 10, 0))
	for z in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(z, Color("#1c1204"))


func _gross() -> Vector2:
	return wurzel.get_viewport_rect().size


func klein() -> bool:
	return _gross().x < 700.0 or _gross().y < 500.0


func _quer() -> bool:
	return klein() and _gross().x > _gross().y


# ---- die Tafel -------------------------------------------------------------------------------------------------------------
func tafel_zeigen(id := "") -> void:
	ex.laden()
	if id != "":
		gewaehlt = id
	if tafel != null and is_instance_valid(tafel):
		wurzel.remove_child(tafel)
		tafel.queue_free()
	var au := A.auftrag(gewaehlt)
	tafel = PanelContainer.new()
	tafel.name = "tafel"
	layer = 64 if klein() else 27                        # am Handy über dem grünen Stick und dem Menü-Knopf
	tafel.add_theme_stylebox_override("panel", UI.box(Color(DUNKEL, 1.0) if klein() else DUNKEL, Color(ORANGE, 0.7), 16, 14, 1))
	wurzel.add_child(tafel)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tafel.add_child(sc)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 8)
	sc.add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	var kl := UI.small(T.t("Auftragstafel in der Höhle"))
	kl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	kopf.add_child(kl)
	var x := _knopf("×", tafel_zu, 40)
	x.name = "schliessen"
	x.tooltip_text = T.t("Schliessen")
	kopf.add_child(x)
	if _quer():                                          # Handy quer: links Karte und Name, rechts der Rest mit «Losfahren»
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 14)
		v.add_child(hb)
		v = VBoxContainer.new()
		v.custom_minimum_size = Vector2(_gross().x * 0.36, 0)
		v.add_theme_constant_override("separation", 6)
		hb.add_child(v)
	v.add_child(_karte())
	var ti := _text("%d · %s" % [int(au["nr"]), T.t(str(au["name"]))], 25)
	ti.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(ti)
	if _quer():
		var hb := v.get_parent()
		v = VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 6)
		hb.add_child(v)
	var geht: bool = A.gebaut(gewaehlt)
	var frei: bool = A.offen(gewaehlt, ex.fertig)
	if geht:
		var lohn := T.t(str(au["lohn_name"]))
		if str(au["oeffnet"]) != "":
			lohn = T.t("{teil}, dazu Auftrag {nr}", {"teil": lohn, "nr": int(A.auftrag(str(au["oeffnet"]))["nr"])})
		for z in [["Ziel", T.t(str(au["aufgabe"]))], ["Am besten", T.t(str(au["gut"]))], ["Geht auch", T.t(str(au["auch"]))], ["Du bekommst", lohn]]:
			v.add_child(_zeile_bauen(T.t(z[0]), z[1]))
	else:
		v.add_child(UI.small(T.t("Dieser Auftrag kommt noch.")))
	if not frei:
		v.add_child(UI.small(T.t("Noch zu: zuerst den Auftrag davor schaffen.")))
	elif gewaehlt in ex.fertig:
		v.add_child(UI.small(T.t("✓ Geschafft, du kannst ihn nochmals fahren."), Color("#7fd77f")))
	v.add_child(_roboter())
	var los := _knopf(T.t("Losfahren"), _los, 56)
	los.name = "losfahren"
	los.add_theme_font_size_override("font_size", 20)
	_orange(los)
	los.disabled = not (geht and frei)
	v.add_child(los)
	_aussehen(v)
	_legen()


func _zeile_bauen(links: String, rechts: String) -> HBoxContainer:
	var h := HBoxContainer.new()
	var l := UI.small(links)
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.custom_minimum_size = Vector2(96, 0)
	h.add_child(l)
	var r := Label.new()
	r.text = rechts
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_theme_font_size_override("font_size", 15)
	h.add_child(r)
	return h


func _karte() -> Control:
	"""Ausschnitt der Bergtal-Karte mit Höhle und Punkten"""
	var k := Control.new()
	k.name = "karte"
	k.custom_minimum_size = Vector2(0, 150 if klein() else 200)
	k.clip_contents = true
	var tex := Bt.map_texture()
	var mitte := Vector2(-40, -90)
	var lage := func(q: Vector2) -> Vector2:
		var s := k.size.y / 2000.0
		return k.size * 0.5 + (q - mitte) * s
	k.draw.connect(func():
		var s := k.size.y / 2000.0
		k.draw_rect(Rect2(Vector2.ZERO, k.size), Color("#20262d"))
		k.draw_texture_rect(tex, Rect2(lage.call(Vector2(-1024, -1024)), Vector2(2048, 2048) * s), false, Color(0.62, 0.62, 0.6))
		var h: Vector2 = lage.call(Vector2(-716, -988))
		k.draw_colored_polygon(PackedVector2Array([h + Vector2(-7, 6), h + Vector2(0, -7), h + Vector2(7, 6)]), Color.WHITE))
	for a in A.LISTE:
		var id := str(a["id"])
		var b := _knopf(str(a["nr"]), func(): tafel_zeigen(id), 34)
		b.name = "punkt_" + id
		b.custom_minimum_size = Vector2(34, 34)
		b.add_theme_font_size_override("font_size", 14)
		b.tooltip_text = T.t(str(a["name"]))
		var c: Color = A.ART[a["art"]]
		if not A.offen(id, ex.fertig):
			c = c.darkened(0.55)
		for z in ["normal", "hover", "pressed"]:
			var sb := UI.box(c, Color.WHITE if id == gewaehlt else c.darkened(0.4), 17, 2, 3 if id == gewaehlt else 1)
			b.add_theme_stylebox_override(z, sb)
		for z in ["font_color", "font_hover_color", "font_pressed_color"]:
			b.add_theme_color_override(z, Color("#12161b"))
		k.add_child(b)
	k.resized.connect(func():
		var i := 0
		for a in A.LISTE:
			var b: Button = k.get_child(i)
			b.size = Vector2(34, 34)
			b.position = lage.call(a["ziel"]) - Vector2(17, 17)
			i += 1
		_entzerren(k)
		k.queue_redraw())
	return k


static func _entzerren(k: Control) -> void:
	"""Punkte, die aufeinander liegen, ein wenig auseinander schieben"""
	for r in range(12):
		for i in range(k.get_child_count()):
			for j in range(i):
				var p: Control = k.get_child(i)
				var q: Control = k.get_child(j)
				var d := p.position - q.position
				if d.length() < 36.0:
					var s := (d.normalized() if d.length() > 0.1 else Vector2.RIGHT) * (36.0 - d.length()) * 0.5
					p.position += s
					q.position -= s


func _aussehen(v: VBoxContainer) -> void:
	"""verdiente Farben und Teile, erst wenn es welche gibt"""
	var h := HFlowContainer.new()
	h.name = "aussehen"
	h.add_theme_constant_override("h_separation", 6)
	h.add_theme_constant_override("v_separation", 6)
	var farben: Array = A.FARBEN.keys().filter(func(f): return A.belohnt(f, ex.fertig))
	if not farben.is_empty():
		for f in [""] + farben:
			var c: Color = A.FARBEN.get(f, Color("8b949e"))
			var b := _knopf("", func():
				ex.farbe = f
				ex.aussehen_neu()
				tafel_zeigen(), 38)
			b.name = "farbe_" + (f if f != "" else "werk")
			b.tooltip_text = T.t("Farbe ab Werk") if f == "" else T.t(_lohn_name(f))
			b.custom_minimum_size = Vector2(38, 38)
			for z in ["normal", "hover", "pressed"]:
				b.add_theme_stylebox_override(z, UI.box(c, Color.WHITE if f == ex.farbe else c.darkened(0.4), 19, 2, 3 if f == ex.farbe else 1))
			h.add_child(b)
	for t in A.TEILE:
		if A.belohnt(t, ex.fertig):
			var b := _knopf(T.t(_lohn_name(t)), func():
				if t in ex.aus:
					ex.aus.erase(t)
				else:
					ex.aus.append(t)
				ex.aussehen_neu()
				tafel_zeigen(), 38)
			b.name = "teil_" + t
			b.toggle_mode = true
			b.set_pressed_no_signal(not t in ex.aus)
			h.add_child(b)
	if h.get_child_count() > 0:
		v.add_child(UI.small(T.t("Aussehen")))
		v.add_child(h)
	else:
		h.free()


static func _lohn_name(t: String) -> String:
	for a in A.LISTE:
		if a["lohn"] == t:
			return a["lohn_name"]
	return t


func _modelle() -> Array:
	return RL.modell_liste().filter(func(e): return bool(e[2]))


func _roboter() -> HBoxContainer:
	var h := HBoxContainer.new()
	h.name = "roboter"
	var ms := _modelle()
	var i := maxi(0, ms.map(func(e): return str(e[0])).find(str(ex.hl.modell)))
	var wechsel := func(d: int):
		ex.hl.waehlen(str(ms[posmod(i + d, ms.size())][0]))
		tafel_zeigen()
	var l := _knopf("‹", func(): wechsel.call(-1))
	l.name = "vorher"
	h.add_child(l)
	var n := Label.new()
	n.name = "name"
	n.text = T.t("Roboter") + ": " + T.t(str(ms[i][1]))
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(n)
	var r := _knopf("›", func(): wechsel.call(1))
	r.name = "nachher"
	h.add_child(r)
	return h


func _los() -> void:
	if ex.starten(gewaehlt):
		tafel_zu()


func tafel_zu() -> void:
	if tafel != null and is_instance_valid(tafel):
		tafel.queue_free()
	tafel = null
	layer = 27


# ---- unterwegs -------------------------------------------------------------------------------------------------------------
func auftrag(au: Dictionary) -> void:
	zu()
	if _abschluss != null and is_instance_valid(_abschluss):
		_abschluss.queue_free()
	_abschluss = null
	leiste = PanelContainer.new()
	leiste.name = "leiste"
	leiste.add_theme_stylebox_override("panel", UI.box(Color(DUNKEL, 0.86), Color(ORANGE, 0.6), 12, 8, 1))
	wurzel.add_child(leiste)
	var h := HFlowContainer.new()                        # am Handy hochkant zwei Zeilen
	h.add_theme_constant_override("h_separation", 10)
	h.add_theme_constant_override("v_separation", 6)
	leiste.add_child(h)
	_pfeil = Control.new()
	_pfeil.name = "pfeil"
	_pfeil.custom_minimum_size = Vector2(46, 46)
	_pfeil.draw.connect(_pfeil_malen)
	h.add_child(_pfeil)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.custom_minimum_size = Vector2(150, 0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(v)
	_zeile = Label.new()
	v.add_child(_zeile)
	_w["name"] = T.t(str(au["name"]))
	_last = null
	_balken = null
	if au.has("last"):
		_last = UI.small("")
		_last.autowrap_mode = TextServer.AUTOWRAP_OFF
		v.add_child(_last)
		_balken = Control.new()
		_balken.name = "balken"
		_balken.custom_minimum_size = Vector2(0, 7)
		_balken.draw.connect(_balken_malen)
		v.add_child(_balken)
	if str(au["art"]) == "suchen":
		var wb := _knopf(T.t("Wärmebild"), func(): ex.suche.bild(not ex.suche.bild_an))
		wb.name = "waermebild"
		h.add_child(wb)
	var g := _knopf("↺", func(): ex.zurueck_gut())
	g.name = "gute_stelle"
	g.tooltip_text = T.t("Zurück an die letzte gute Stelle")
	h.add_child(g)
	var x := _knopf("×", func(): ex.abbrechen())
	x.name = "abbrechen"
	x.tooltip_text = T.t("Auftrag abbrechen")
	h.add_child(x)


func zu() -> void:
	if leiste != null and is_instance_valid(leiste):
		leiste.queue_free()
	leiste = null


func _pfeil_malen() -> void:
	var c := _pfeil.size * 0.5
	_pfeil.draw_circle(c, 22, Color(1, 1, 1, 0.08))
	if ex.phase == "suchen" and ex.suche != null and ex.suche.hinweis_ort() == null:
		_pfeil.draw_string(UI.base_font(), c + Vector2(-7, 9), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, ORANGE)
		return
	var w: float = ex.pfeil_winkel()
	var p := PackedVector2Array()
	for q in [Vector2(0, -17), Vector2(12, 13), Vector2(0, 6), Vector2(-12, 13)]:
		p.append(c + (q as Vector2).rotated(w))
	_pfeil.draw_colored_polygon(p, ORANGE)


func _balken_malen() -> void:
	"""wie schräg die Ladung steht: grün bis rot, voll = sie kippt"""
	if ex.last == null:
		return
	var f := clampf(float(ex.last.schraeg) / ex.LAST.KIPP, 0.0, 1.0)
	f = maxf(f, clampf(ex.last.v.length() / ex.LAST.RAND, 0.0, 1.0))
	_balken.draw_rect(Rect2(Vector2.ZERO, _balken.size), Color(1, 1, 1, 0.12))
	_balken.draw_rect(Rect2(Vector2.ZERO, Vector2(_balken.size.x * f, _balken.size.y)), Color("#5ac85a").lerp(Color("#ff5a3c"), smoothstep(0.35, 0.85, f)))


func sag(text: String, s := 4.0) -> void:
	_melde.text = text
	_melde.visible = true
	_melde_t = s


func gute_stelle() -> void:
	sag(T.t("Gute Stelle gemerkt"), 2.0)


func fertig(au: Dictionary, neu: bool, heil: int) -> void:
	_melde_t = 0.01
	if _abschluss != null and is_instance_valid(_abschluss):
		_abschluss.queue_free()
	_abschluss = PanelContainer.new()
	_abschluss.name = "abschluss"
	_abschluss.add_theme_stylebox_override("panel", UI.box(DUNKEL, ORANGE, 16, 16, 2))
	wurzel.add_child(_abschluss)
	var v := VBoxContainer.new()
	v.custom_minimum_size = Vector2(300, 0)
	v.add_theme_constant_override("separation", 8)
	_abschluss.add_child(v)
	v.add_child(UI.small(T.t("Auftrag geschafft")))
	v.add_child(_text(T.t(str(au["name"])), 24))
	if heil >= 0:
		v.add_child(_text(T.t("Ladung zu {n} % heil abgeliefert", {"n": heil})))
	if neu:
		v.add_child(_text(T.t("Neu für deine Roboter: {teil}", {"teil": T.t(str(au["lohn_name"]))})))
		if str(au["oeffnet"]) != "":
			v.add_child(_text(T.t("Neuer Auftrag offen: {name}", {"name": T.t(str(A.auftrag(str(au["oeffnet"]))["name"]))})))
	var b := _knopf(T.t("Weiterfahren"), func():
		_abschluss.queue_free()
		_abschluss = null)
	b.name = "weiter"
	_orange(b)
	v.add_child(b)


func _text(t: String, gross := 15) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", gross)
	if gross > 20:
		l.add_theme_color_override("font_color", Color.WHITE)
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _legen() -> void:
	var s := _gross()
	if tafel != null and is_instance_valid(tafel):
		if klein():
			tafel.position = Vector2(8, 8)
			tafel.custom_minimum_size = Vector2(s.x - 16, s.y - 16)
		else:
			tafel.custom_minimum_size = Vector2(430, minf(tafel.get_child(0).get_child(0).get_combined_minimum_size().y + 34.0, s.y - 40))
			tafel.position = Vector2(maxf(20.0, s.x * 0.5 - 420), maxf(20.0, (s.y - tafel.custom_minimum_size.y) * 0.5))
		tafel.size = tafel.custom_minimum_size
	if leiste != null and is_instance_valid(leiste):
		var reihe := leiste.get_child(0) as HFlowContainer
		var breit := -10.0
		for c in reihe.get_children():
			breit += (c as Control).get_combined_minimum_size().x + 10.0
		reihe.custom_minimum_size.x = minf(breit, s.x - 34.0)
		leiste.size = Vector2.ZERO
		leiste.position = Vector2(maxf(4.0, (s.x - leiste.get_combined_minimum_size().x) * 0.5 - (40.0 if _quer() else 0.0)), 14 if not klein() else 6 if _quer() else 42)
	if _abschluss != null and is_instance_valid(_abschluss):
		_abschluss.size = Vector2.ZERO
		_abschluss.position = (s - _abschluss.get_combined_minimum_size()) * 0.5
	var wg := Vector2(300, 201) if not klein() else Vector2(180, 121) if _quer() else Vector2(minf(220.0, s.x * 0.5), minf(147.0, s.x * 0.335))
	_w_bild.custom_minimum_size = wg
	waerme.size = Vector2.ZERO
	waerme.position = Vector2(16, s.y * 0.5 - wg.y * 0.5) if not klein() else Vector2(8, 172) if not _quer() else Vector2(8, s.y - wg.y - 20)
	_melde.size = Vector2(minf(560.0, s.x - 30), 0)
	_melde.position = Vector2((s.x - _melde.size.x) * 0.5, 130 if not klein() else 72 if _quer() else 320)
	knopf.position = Vector2(20, s.y * 0.5) if not klein() else Vector2(10, s.y * 0.42 - 56)


func _process(dt: float) -> void:
	if ex == null or ex.hl == null:
		return
	var in_halle: bool = str(ex.hl.modus) == "wahl" and ex.aktiv == ""
	knopf.visible = in_halle and tafel == null
	if tafel != null and not in_halle:
		tafel_zu()
	if _melde_t > 0.0:
		_melde_t -= dt
		_melde.visible = _melde_t > 0.0
	var wb: bool = ex.suche != null and is_instance_valid(ex.suche) and ex.suche.bild_an and not ex.auf_seilbahn()
	waerme.visible = wb
	if wb:
		_w_bild.texture = ex.suche.textur()
	if leiste != null and is_instance_valid(leiste) and ex.suche != null and ex.phase == "suchen":
		_zeile.text = "%s · %s" % [_w["name"], T.t("noch {n} vermisst", {"n": ex.suche.offen()})]
		_pfeil.queue_redraw()
	elif leiste != null and is_instance_valid(leiste):
		_zeile.text = "%s · %d m" % [_w["name"], int(round(ex.rest / 5.0) * 5.0)] if not ex.auf_seilbahn() else T.t("Mit der Seilbahn ins Tal …")
		_pfeil.queue_redraw()
		if _last != null and ex.last != null:
			var z := {"fest": "sitzt gut", "rutscht": "rutscht!"}
			_last.text = T.t("Ladung") + " %d %% · " % int(round(ex.last.heil * 100.0)) + T.t(str(z.get(ex.last.zustand, "ist weg")))
			_balken.queue_redraw()
	_legen()
