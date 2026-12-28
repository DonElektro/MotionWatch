extends RefCounted
## SpaceMouse, vierte Belegung «Spiel» (Nr. sim-56): in Spielen, Geschichten und Menüs meldet sich die SpaceMouse wie ein normaler Controller.
## Kein Spiel muss sie kennen: tick() schickt Godot die Ereignisse eines gedachten Controllers (GERAET), pads.gd führt ihn in der Liste,
## solange er gebraucht wird. Das rohe Joypad der SpaceMouse bleibt weiter ausgeschlossen (Nr. sim-45).
##   * Er erscheint erst, wenn im Spiel eine Taste gedrückt oder die Kappe bewegt wird (sonst wäre er bei «zu zweit» ungefragt ein Mitspieler),
##     und geht mit dem Spiel wieder weg, alles losgelassen. Abziehen oder 0,5 s ohne Paket = ebenso.
##   * Kappe schieben = linker Stick, drehen und kippen = rechter Stick. Es gilt immer nur die stärkere Bewegung (Gehen und Schauen vermischen sich nicht).
##   * 1 bis 4: steht eine Karte mit Knöpfen da, drücken sie den 1. bis 4. Knopf, sonst X, Y, L2, R2.
## Test: werkzeuge/spacemouse_test.gd _spiel().

const T = preload("res://scripts/i18n.gd")
const Pads = preload("res://scripts/pads.gd")
const GERAET := 90
const KNOPF := {"FIT": JOY_BUTTON_A, "ESC": JOY_BUTTON_B, "1": JOY_BUTTON_X, "2": JOY_BUTTON_Y, "SHIFT": JOY_BUTTON_LEFT_SHOULDER, "CTRL": JOY_BUTTON_RIGHT_SHOULDER,
	"ALT": JOY_BUTTON_BACK, "ROT": JOY_BUTTON_RIGHT_STICK, "T": JOY_BUTTON_DPAD_UP, "F": JOY_BUTTON_DPAD_DOWN, "ROLL": JOY_BUTTON_DPAD_LEFT, "R": JOY_BUTTON_DPAD_RIGHT}
const ZUG := {"3": JOY_AXIS_TRIGGER_LEFT, "4": JOY_AXIS_TRIGGER_RIGHT}
const WECHSEL := 1.3                     # so viel stärker muss die andere Bewegung sein, bis sie übernimmt

var sm                                   # spacemouse.gd
var main
var an := false                          # der gedachte Controller ist da
var teil := ""                           # schieben | drehen
var _menue := false                      # das Menü nur wegen eines grossen Fensters geöffnet: es geht mit dem Fenster wieder zu
var _kn := {}                            # Knopf -> gedrückt
var _ax := {}                            # Achse -> Wert


func aktiv() -> bool:
	"""ein Spiel, eine Geschichte, ein Menü oder ein grosses Fenster ist offen"""
	return sm.da() and not sm.fenster.offen() and sm.labor() == null and not sm.frei()


func text(taste: String) -> String:
	if taste in ["1", "2", "3", "4"] and not antworten().is_empty():
		return T.t("Antwort %s", [taste])
	return {"MENU": T.t("Pause"), "FIT": T.t("OK, Aktion") + " (A)", "ESC": T.t("Zurück") + " (B)", "1": "X", "2": "Y", "3": "L2", "4": "R2", "SHIFT": "L1", "CTRL": "R1",
			"ALT": "Select", "ROT": "R3", "T": T.t("Hoch"), "F": T.t("Runter"), "ROLL": T.t("Links"), "R": T.t("Rechts")}.get(taste, "–")


func stick_name() -> String:
	return T.t("Umschauen") if teil == "drehen" else T.t("Gehen, wählen")


func antworten() -> Array:
	"""die Knöpfe der Karte, die gerade eine Antwort verlangt (höchstens vier), sonst []"""
	var k = main.padmap.karte() if main.padmap != null else null
	var o := []
	if k != null:
		_knoepfe(k, o)
	return o.slice(0, 4) if o.size() >= 2 else []


func _knoepfe(n: Node, o: Array) -> void:
	for c in n.get_children():
		if c is Control and not c.visible:
			continue
		if c is Button and not c.disabled and not str(c.text).strip_edges() in ["", "×", "✕"]:
			o.append(c)
		_knoepfe(c, o)


func gedrueckt(n: String) -> void:
	if not n in ["1", "2", "3", "4"]:
		return
	var a := antworten()
	if a.size() >= int(n):
		sm._fertig[n] = true                                  # diese Taste ist verbraucht, nicht auch noch X, Y …
		(a[int(n) - 1] as Button).pressed.emit()


func pause() -> void:
	"""MENU kurz = Start"""
	if not an:
		_da(true)
	_knopf(JOY_BUTTON_START, true)
	await main.get_tree().create_timer(0.1).timeout
	_knopf(JOY_BUTTON_START, false)


func tick() -> void:
	"""jedes Bild von spacemouse.gd"""
	if _menue and main.ein_fenster.oben() == null:
		_menue = false
		main.padmap.set_menu(false)
	if not aktiv():
		if an:
			_da(false)
		return
	var a: Dictionary = sm.achsen("ansicht")
	var s := Vector2(a["rechts"], -a["vor"]).limit_length(1.0)
	var d := Vector2(-a["links"], -a["auf"]).limit_length(1.0)
	if s == Vector2.ZERO and d == Vector2.ZERO:
		teil = ""
	elif teil == "" or (teil == "schieben" and d.length() > s.length() * WECHSEL) or (teil == "drehen" and s.length() > d.length() * WECHSEL):
		teil = "drehen" if d.length() > s.length() else "schieben"
	if not an:
		if teil == "" and not sm._seit.keys().any(func(n): return KNOPF.has(n) or ZUG.has(n)):
			return
		_da(true)
	if teil != "schieben":
		s = Vector2.ZERO
	if teil != "drehen":
		d = Vector2.ZERO
	_achse(JOY_AXIS_LEFT_X, s.x)
	_achse(JOY_AXIS_LEFT_Y, s.y)
	_achse(JOY_AXIS_RIGHT_X, d.x)
	_achse(JOY_AXIS_RIGHT_Y, d.y)
	for n in KNOPF:
		_knopf(KNOPF[n], sm.haelt(n) and not sm._fertig.has(n))
	for n in ZUG:
		_achse(ZUG[n], 1.0 if sm.haelt(n) and not sm._fertig.has(n) else 0.0)


func _da(ja: bool) -> void:
	an = ja
	if ja:
		Pads.gedacht = GERAET
		if main.padmap != null and not main.padmap.menu and main.get("ein_fenster") != null and main.ein_fenster.oben() != null:
			_menue = true
			main.padmap.set_menu(true)                           # ein grosses Fenster ist offen: gleich darin wählen, ohne zuerst Start zu drücken
		return
	teil = ""
	for k in _kn.keys():
		_knopf(k, false)
	for x in _ax.keys():
		_achse(x, 0.0)
	Pads.gedacht = -1


func _knopf(b: int, ja: bool) -> void:
	if bool(_kn.get(b, false)) == ja:
		return
	_kn[b] = ja
	var e := InputEventJoypadButton.new()
	e.device = GERAET
	e.button_index = b
	e.pressed = ja
	e.pressure = 1.0 if ja else 0.0
	Input.parse_input_event(e)


func _achse(x: int, v: float) -> void:
	if is_equal_approx(float(_ax.get(x, 0.0)), v):
		return
	_ax[x] = v
	var e := InputEventJoypadMotion.new()
	e.device = GERAET
	e.axis = x
	e.axis_value = v
	Input.parse_input_event(e)
