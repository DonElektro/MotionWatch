extends Node
## «Controller anlernen» (Nr. sim-71): Controller, die Godot nicht oder falsch kennt. Der Besitzer drückt einmal jede Taste (Fenster:
## pad_lernen_fenster.gd), danach meldet dieser Teil statt des echten einen gedachten Controller (Gerät V0 + Nummer) mit den richtigen
## Tasten an, auf dem gleichen Weg wie die SpaceMouse (spacemouse_spiel.gd). Kein Spiel muss etwas davon wissen; pads.gd führt in der Liste
## nur den gedachten. Gemerkt in main.pad_gelernt: {Kennung: {"name", "t": {Taste: Quelle}}}, Quelle = {"t": "b", "i"} (Knopf) oder
## {"t": "a", "i", "r": Ruhe, "v": ganz gedrückt} (Achse); eine übersprungene Taste fehlt.
## Fehlt etwas, hilft Menu halten: ohne Kreuz + Y / B / A / X = hoch / rechts / runter / links · ohne L3 + L1 · ohne R3 + R1 · ohne
## Select + L2. Menu kurz wirkt dann erst beim Loslassen, lang beendet wie sonst (Zeit: pads.gd menu_lang).

const Pads = preload("res://scripts/pads.gd")
const T := preload("res://scripts/i18n.gd")
const V0 := 70                                  # gedachte Geräte 70 … (die SpaceMouse hat 90)
const TASTEN := ["a", "b", "x", "y", "l1", "r1", "l2", "r2", "start", "select", "up", "down", "left", "right", "l3", "r3"]
const STICKS := ["lx", "ly", "rx", "ry"]
const KNOPF := {"a": JOY_BUTTON_A, "b": JOY_BUTTON_B, "x": JOY_BUTTON_X, "y": JOY_BUTTON_Y, "l1": JOY_BUTTON_LEFT_SHOULDER,
		"r1": JOY_BUTTON_RIGHT_SHOULDER, "select": JOY_BUTTON_BACK, "start": JOY_BUTTON_START, "l3": JOY_BUTTON_LEFT_STICK,
		"r3": JOY_BUTTON_RIGHT_STICK, "up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT,
		"right": JOY_BUTTON_DPAD_RIGHT}
const ACHSE := {"l2": JOY_AXIS_TRIGGER_LEFT, "r2": JOY_AXIS_TRIGGER_RIGHT, "lx": JOY_AXIS_LEFT_X, "ly": JOY_AXIS_LEFT_Y,
		"rx": JOY_AXIS_RIGHT_X, "ry": JOY_AXIS_RIGHT_Y}
const ERSATZ := {"up": "y", "right": "b", "down": "a", "left": "x", "l3": "l1", "r3": "r1", "select": "l2"}   # mit gehaltenem Menu
const KNOEPFE_ROH := 32
const ACHSEN_ROH := 10

var main
var fenster                                     # pad_lernen_fenster.gd
var _an := {}                                   # echtes Gerät -> {"knopf": {}, "achse": {}} was der gedachte gerade meldet
var _menu := {}                                 # echtes Gerät -> {"t0", "benutzt", "lang", "tipp"}
var _sperre := {}                               # echtes Gerät -> {Taste: true}: war Teil von Menu + Taste, zählt bis zum Loslassen nicht
var _gemeldet := {}


func _ready() -> void:
	process_priority = -120                     # vor padmap.gd


func eintrag(d: int) -> Dictionary:
	var e = main.pad_gelernt.get(Pads.kennung(d), {}) if main.pad_gelernt is Dictionary else {}
	return e if e is Dictionary else {}


func belegung(d: int) -> Dictionary:
	var t = eintrag(d).get("t", {})
	return t if t is Dictionary else {}


static func fehlt(t: Dictionary) -> Array:
	"""welche Tasten Menu + … ersetzt (nur, wenn es Menu und die andere Taste gibt)"""
	if not t.has("start"):
		return []
	return ERSATZ.keys().filter(func(k): return not t.has(k) and t.has(ERSATZ[k]))


static func quelle(d: int, q: Dictionary) -> float:
	"""wie weit gedrückt (Achsen mit Vorzeichen -1 … 1)"""
	if str(q.get("t", "")) == "b":
		return 1.0 if Input.is_joy_button_pressed(d, int(q["i"])) else 0.0
	var r := float(q.get("r", 0.0))
	var w := float(q.get("v", 1.0)) - r
	return clampf((Input.get_joy_axis(d, int(q["i"])) - r) / w, -1.0, 1.0) if absf(w) > 0.05 else 0.0


func merke(d: int, t: Dictionary) -> void:
	main.pad_gelernt[Pads.kennung(d)] = {"name": Pads.geraete_name(d), "t": t}
	main._settings_dirty = true


func vergiss(d: int) -> void:
	main.pad_gelernt.erase(Pads.kennung(d))
	main._settings_dirty = true


func start_lang(v: int):
	"""padmap.gd: null = selbst messen, sonst ob Menu schon lang genug gehalten ist (Menu + Taste zählt nicht)"""
	var d := v - V0
	return bool(_menu.get(d, {}).get("lang", false)) if _menu.has(d) else null


func oeffnen() -> void:
	if fenster == null:
		var cl := CanvasLayer.new()
		cl.layer = 62
		main.add_child(cl)
		fenster = preload("res://scripts/pad_lernen_fenster.gd").new()
		fenster.pl = self
		fenster.theme = main.ui_root.theme if main.ui_root != null else null
		cl.add_child(fenster)
	if main.padmap != null:
		main.padmap.set_menu(false)
	fenster.oeffnen()


func _process(_dt: float) -> void:
	var soll := {}
	for d in Pads.alle():
		if Pads.ist_spacemouse(d):
			continue
		if not belegung(d).is_empty() and d != Pads.gesperrt:
			soll[d] = V0 + d
		elif Pads.probe == null and not _gemeldet.has(d) and not Input.is_joy_known(d):
			_gemeldet[d] = true
			main.start_info = T.t("Unbekannter Controller: einmal anlernen unter Mover › Controller › «Controller anlernen»")
	for d in _an.keys():
		if not soll.has(d):
			_los(d)
	Pads.ersatz = soll
	for d in soll:
		_tick(d, belegung(d))


func _los(d: int) -> void:
	for b in _an[d]["knopf"].keys():
		_knopf(d, b, false)
	for a in _an[d]["achse"].keys():
		_achse(d, a, 0.0)
	_an.erase(d)
	_menu.erase(d)
	_sperre.erase(d)


func _tick(d: int, t: Dictionary) -> void:
	if not _an.has(d):
		_an[d] = {"knopf": {}, "achse": {}}
	var z := {}
	for k in t:
		z[k] = quelle(d, t[k])
	var an := {}
	for k in TASTEN:
		an[k] = float(z.get(k, 0.0)) > 0.5
	var ers := fehlt(t)
	if not ers.is_empty():
		_mit_menu(d, an, z, ers)
	for k in KNOPF:
		_knopf(d, KNOPF[k], bool(an[k]))
	for k in ACHSE:
		_achse(d, ACHSE[k], maxf(0.0, float(z.get(k, 0.0))) if k in ["l2", "r2"] else float(z.get(k, 0.0)))


func _mit_menu(d: int, an: Dictionary, z: Dictionary, ers: Array) -> void:
	"""Menu + Taste: ändert an / z auf das, was der gedachte Controller meldet"""
	var sp: Dictionary = _sperre.get(d, {})
	for k in sp.keys():
		if not bool(an[k]):
			sp.erase(k)
	var m = _menu.get(d, {})
	var uhr: float = main.now()
	if bool(an["start"]):
		if m.is_empty() or m.has("ende") or bool(m.get("tipp", false)):     # (ein neuer Druck, auch gleich nach dem letzten)
			m = {"t0": uhr, "benutzt": false, "lang": false}
			_menu[d] = m
		for k in ers:
			var q: String = ERSATZ[k]
			an[k] = bool(an[q])
			if an[k]:
				m["benutzt"] = true
				sp[q] = true
		if not m["benutzt"] and uhr - float(m["t0"]) >= Pads.menu_lang(d, 1.0):
			m["lang"] = true
		an["start"] = bool(m["lang"]) and not bool(m["benutzt"])
	elif not m.is_empty():
		# losgelassen: ein kurzer Druck kommt erst jetzt, ein Bild lang
		if not bool(m["benutzt"]) and not bool(m["lang"]) and not bool(m.get("tipp", false)):
			m["tipp"] = true
			an["start"] = true
		else:
			m["ende"] = int(m.get("ende", 0)) + 1
			m["lang"] = bool(m["lang"]) and int(m["ende"]) < 3
			if int(m["ende"]) >= 3:
				_menu.erase(d)
	for q in sp:
		an[q] = false
		if z.has(q):
			z[q] = 0.0
	_sperre[d] = sp


func _knopf(d: int, b: int, ja: bool) -> void:
	var K: Dictionary = _an[d]["knopf"]
	if bool(K.get(b, false)) == ja:
		return
	K[b] = ja
	var e := InputEventJoypadButton.new()
	e.device = V0 + d
	e.button_index = b
	e.pressed = ja
	e.pressure = 1.0 if ja else 0.0
	Input.parse_input_event(e)


func _achse(d: int, a: int, v: float) -> void:
	var A: Dictionary = _an[d]["achse"]
	if is_equal_approx(float(A.get(a, 0.0)), v):
		return
	A[a] = v
	var e := InputEventJoypadMotion.new()
	e.device = V0 + d
	e.axis = a
	e.axis_value = v
	Input.parse_input_event(e)
