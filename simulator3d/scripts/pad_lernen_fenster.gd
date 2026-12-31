extends PanelContainer
## Das Fenster «Controller anlernen» (Nr. sim-71, pad_lernen.gd): fragt eine Taste nach der anderen ab. Überspringen: Taste im Fenster,
## Leertaste oder A eine Sekunde halten. Solange es offen ist, gilt der Controller sonst nirgends (pads.gd gesperrt).

const Pads = preload("res://scripts/pads.gd")
const PL = preload("res://scripts/pad_lernen.gd")
const UI = preload("res://scripts/ui_style.gd")
const T := preload("res://scripts/i18n.gd")
const SCHRITTE := [["a", "Drücke A"], ["b", "Drücke B"], ["x", "Drücke X"], ["y", "Drücke Y"], ["l1", "Drücke L1 (oben links)"],
		["r1", "Drücke R1 (oben rechts)"], ["l2", "Drücke L2 ganz durch (unten links)"], ["r2", "Drücke R2 ganz durch (unten rechts)"],
		["start", "Drücke Menu (Start)"], ["select", "Drücke Select (zweite kleine Taste)"], ["up", "Drücke das Kreuz nach oben"],
		["down", "Drücke das Kreuz nach unten"], ["left", "Drücke das Kreuz nach links"], ["right", "Drücke das Kreuz nach rechts"],
		["l3", "Drücke den linken Stick hinein"], ["r3", "Drücke den rechten Stick hinein"],
		["lx", "Linken Stick ganz nach rechts, dann loslassen"], ["ly", "Linken Stick ganz nach unten, dann loslassen"],
		["rx", "Rechten Stick ganz nach rechts, dann loslassen"], ["ry", "Rechten Stick ganz nach unten, dann loslassen"]]
const HALTEN := 0.12                            # s: so lange muss etwas gedrückt sein

var pl
var geraet := -1
var schritt := -1                               # -1 = Controller wählen, SCHRITTE.size() = fertig
var karte := {}
var _ruhe := []                                 # Achsen in Ruhe
var _beob := {}                                 # {"q": Quelle, "t": s, "spitze"} was gerade gedrückt ist
var _los := false                               # wartet aufs Loslassen
var _los_t := 0.0
var _los_x := []
var _a_t := 0.0
var _kopf: Label
var _gross: Label
var _klein: Label
var _knoepfe: HFlowContainer


func _ready() -> void:
	visible = false
	add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.97), UI.ACC, 16, 18, 2))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	_kopf = UI.heading(T.t("Controller anlernen"))
	_kopf.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(_kopf)
	var x := Button.new()
	x.text = "✕"
	x.name = "zu"
	x.tooltip_text = T.t("Schliessen (Esc)")
	x.custom_minimum_size = Vector2(44, 44)
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(schliessen)
	kopf.add_child(x)
	_gross = Label.new()
	_gross.add_theme_font_size_override("font_size", 24)
	_gross.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_gross)
	_klein = UI.small("", UI.TXT)
	_klein.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_klein)
	_knoepfe = HFlowContainer.new()
	_knoepfe.add_theme_constant_override("h_separation", 8)
	_knoepfe.add_theme_constant_override("v_separation", 8)
	v.add_child(_knoepfe)


func oeffnen() -> void:
	visible = true
	geraet = -1
	schritt = -1
	karte = {}
	_male()


func schliessen() -> void:
	visible = false
	Pads.gesperrt = -1


func echte() -> Array:
	return Pads.alle().filter(func(d): return not Pads.ist_spacemouse(d))


func beginne(d: int) -> void:
	geraet = d
	schritt = 0
	karte = {}
	Pads.gesperrt = d
	_ruhe = _achsen()
	_beob = {}
	_warte_los()
	_male()


func ueberspringen() -> void:
	if schritt >= 0 and schritt < SCHRITTE.size():
		_weiter()


func _achsen() -> Array:
	return range(PL.ACHSEN_ROH).map(func(a): return Input.get_joy_axis(geraet, a))


func _weiter() -> void:
	schritt += 1
	_beob = {}
	_warte_los()
	if schritt >= SCHRITTE.size():
		if not karte.is_empty():
			pl.merke(geraet, karte)
		Pads.gesperrt = -1
	_male()


func _warte_los() -> void:
	_los = true
	_los_t = 0.0
	_los_x = _achsen()


func _belegt(q: Dictionary) -> String:
	for k in karte:
		var w: Dictionary = karte[k]
		if w["t"] == q["t"] and w["i"] == q["i"] and (q["t"] == "b" or signf(float(w["v"]) - float(w["r"])) == signf(float(q["v"]) - float(q["r"]))):
			return k
	return ""


func _input(ev: InputEvent) -> void:
	if visible and ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode == KEY_SPACE:
			ueberspringen()
			get_viewport().set_input_as_handled()
		elif ev.keycode == KEY_ESCAPE:
			schliessen()
			get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not visible:
		return
	var vs := get_viewport_rect().size
	var b := clampf(vs.x - 64.0, 240.0, 520.0)
	_gross.custom_minimum_size.x = b
	_klein.custom_minimum_size.x = b
	reset_size()
	position = (vs - size) / 2.0
	if schritt < 0:
		var L := echte()
		for d in L:                                     # mehrere: wer zuerst eine Taste drückt
			if range(PL.KNOEPFE_ROH).any(func(i): return Input.is_joy_button_pressed(d, i)):
				beginne(d)
				return
		return
	if schritt >= SCHRITTE.size():
		return
	if not geraet in Pads.alle():
		schliessen()
		pl.main.start_info = T.t("Controller getrennt, das Anlernen ist abgebrochen")
		return
	lies(dt)


func lies(dt: float) -> void:
	"""ein Bild: was ist am echten Controller gedrückt?"""
	var x := _achsen()
	var kn := range(PL.KNOEPFE_ROH).filter(func(i): return Input.is_joy_button_pressed(geraet, i))
	if _los:                                             # alles losgelassen und 0,2 s ruhig: das ist die neue Ruhelage
		var ruhig: bool = kn.is_empty() and range(x.size()).all(func(a): return absf(x[a] - _los_x[a]) < 0.06)
		_los_x = x
		_los_t = _los_t + dt if ruhig else 0.0
		var weg := range(x.size()).all(func(a): return absf(x[a] - _ruhe[a]) < 0.25)
		if _los_t > (0.2 if weg else 0.8):
			_los = false
			_ruhe = x
			_a_t = 0.0
		return
	var id: String = SCHRITTE[schritt][0]
	var stick: bool = id in PL.STICKS
	var q := {}
	var am := -1
	for a in range(x.size()):
		if absf(x[a] - _ruhe[a]) > 0.5 and (am < 0 or absf(x[a] - _ruhe[a]) > absf(x[am] - _ruhe[am])):
			am = a
	if am >= 0 and (stick or kn.is_empty() or id in ["l2", "r2"]):
		q = {"t": "a", "i": am, "r": _ruhe[am], "v": x[am]}
	elif not kn.is_empty() and not stick:
		q = {"t": "b", "i": kn[0]}
	var schon := _belegt(q) if not q.is_empty() else ""
	_a_t = _a_t + dt if schon == "a" and not stick else 0.0
	if _a_t > 1.0:                                       # A lang = überspringen
		ueberspringen()
		return
	if schon != "":
		_klein.text = T.t("Diese Taste ist schon vergeben") + (" (%s)" % schon.to_upper()) + "\n" + _hinweis()
		_beob = {}
		return
	if q.is_empty():
		if _beob.has("fertig"):
			karte[id] = _beob["q"]
			_weiter()
			return
		_beob = {}
		return
	if _beob.is_empty() or _beob["q"]["t"] != q["t"] or _beob["q"]["i"] != q["i"]:
		if _beob.has("fertig"):
			return                                       # (der Auslöser meldet beim Loslassen noch seinen Knopf)
		_beob = {"q": q, "t": 0.0}
	_beob["t"] = float(_beob["t"]) + dt
	if q["t"] == "a" and absf(float(q["v"]) - float(q["r"])) > absf(float(_beob["q"]["v"]) - float(_beob["q"]["r"])):
		_beob["q"] = q                                   # der weiteste Ausschlag zählt
	if float(_beob["t"]) > HALTEN:
		_beob["fertig"] = true
		_klein.text = "✔ " + T.t("Erkannt, jetzt loslassen")


func _hinweis() -> String:
	return T.t("Fehlt die Taste? «Überspringen», Leertaste oder A eine Sekunde halten.")


func _knopf(text: String, was: Callable, haupt := false) -> void:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 44)
	if haupt:
		UI.primary(b)
	b.pressed.connect(was)
	_knoepfe.add_child(b)


static func ersatz_text(k: Dictionary) -> String:
	"""was Menu halten bei diesem Controller kann"""
	var f: Array = PL.fehlt(k)
	var z := PackedStringArray()
	if ["up", "right", "down", "left"].any(func(r): return r in f):
		z.append(T.t("Kreuz: Menu halten + Y hoch, B rechts, A runter, X links"))
	if "l3" in f:
		z.append(T.t("Rennen an und aus: Menu halten + L1"))
	if "r3" in f:
		z.append(T.t("Ansicht wechseln: Menu halten + R1"))
	if "select" in f:
		z.append(T.t("Select: Menu halten + L2"))
	return "\n".join(z)


func _male() -> void:
	for c in _knoepfe.get_children():
		_knoepfe.remove_child(c)
		c.queue_free()
	_kopf.text = T.t("Controller anlernen")
	if schritt < 0:
		var L := echte()
		_gross.text = T.t("Drücke am Controller eine Taste") if not L.is_empty() else T.t("Kein Controller verbunden (USB oder Bluetooth)")
		_klein.text = T.t("Danach fragt der Simulator jede Taste einzeln ab. Das dauert rund 1 Minute und gilt nur für diesen Controller.")
		for d in L:
			if not pl.belegung(d).is_empty():
				_knopf(T.t("Angelerntes vergessen") + ": " + Pads.geraete_name(d).left(24), func():
					pl.vergiss(d)
					_male())
		return
	if schritt < SCHRITTE.size():
		_kopf.text = T.t("Controller anlernen") + "  %d / %d" % [schritt + 1, SCHRITTE.size()]
		_gross.text = T.t(SCHRITTE[schritt][1])
		_klein.text = _hinweis()
		_knopf(T.t("Überspringen"), ueberspringen)
		_knopf(T.t("Abbrechen"), schliessen)
		return
	_gross.text = T.t("Fertig, der Controller ist angelernt") if not karte.is_empty() else T.t("Nichts angelernt")
	_klein.text = ersatz_text(karte)
	_klein.visible = true
	_knopf(T.t("Fertig"), schliessen, true)
	_knopf(T.t("Tasten testen"), func():
		schliessen()
		if pl.main.padtest == null or not pl.main.padtest.visible:
			pl.main._pad_test())
