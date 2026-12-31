extends RefCounted
## SpaceMouse, vierte Belegung «Spiel» (Nr. sim-56): in Spielen, Geschichten und Menüs meldet sich die SpaceMouse wie ein normaler Controller.
## Kein Spiel muss sie kennen: tick() schickt Godot die Ereignisse eines gedachten Controllers (GERAET), pads.gd führt ihn in der Liste,
## solange er gebraucht wird. Das rohe Joypad der SpaceMouse bleibt weiter ausgeschlossen (Nr. sim-45).
##   * Er erscheint erst, wenn im Spiel eine Taste gedrückt oder die Kappe bewegt wird (sonst wäre er bei «zu zweit» ungefragt ein Mitspieler),
##     und geht mit dem Spiel wieder weg, alles losgelassen. Abziehen oder 0,5 s ohne Paket = ebenso.
##   * Kappe schieben = linker Stick, drehen und kippen = rechter Stick. Es gilt immer nur die stärkere Bewegung (Gehen und Schauen vermischen sich nicht).
##   * 1 bis 4: steht eine Karte mit Knöpfen da, drücken sie den 1. bis 4. Knopf, sonst X, Y, L2, R2.
##   * Zeiger: Wo man auf eine Stelle klicken oder zeichnen muss (ZEIGER_FENSTER, Patrouille, Rätselkarte), bewegt die Kappe einen Zeiger:
##     schieben = Zeiger, FIT = Klick (halten = ziehen), hochziehen / runterdrücken = Mausrad, ESC = Fenster zu.
##   * Als Figur in «Frei erkunden» (Nr. sim-57): schieben = gehen (über spacemouse.gd fahren(), der normale Controller hat dort andere Sticks),
##     FIT = Ansicht hinter die Figur, ESC = Erkunden beenden. Camp aufstellen: FIT = hier, 1 / 2 = drehen, ESC = nein.
##   * Als Figur, auch in den Geschichten (rolle(), Nr. sim-76): 1 = Rennen ein / aus, 2 = Ducken, 3 = Aktion (lang: Camp), 4 = Springen. Beim Grossvater
##     1 lang = Foto, 2 lang = Maggie; bei Maggie 2 = in den Kristall schauen (dort gibt es kein Ducken und kein Springen).
##     Gehen und Drehen gehen gleichzeitig: Beim Laufen lenkt das Drehen (lenken(), main.sm_lenken), im Stehen schaut man um.
##   * Geschichten (Nr. sim-66): ESC = zurück; gibt es nichts, wohin es zurückgeht, die Pause.
##   * Rundgang: FIT oder nach rechts = weiter, nach links = zurück, ESC = später.
##   * ROT kurz = R3, lang = L3.
## Test: werkzeuge/spacemouse_test.gd _spiel().

const T = preload("res://scripts/i18n.gd")
const Pads = preload("res://scripts/pads.gd")
const Pause = preload("res://scripts/spiel_pause.gd")
const GERAET := 90
const KNOPF := {"FIT": JOY_BUTTON_A, "ESC": JOY_BUTTON_B, "1": JOY_BUTTON_X, "2": JOY_BUTTON_Y, "SHIFT": JOY_BUTTON_LEFT_SHOULDER, "CTRL": JOY_BUTTON_RIGHT_SHOULDER,
	"ALT": JOY_BUTTON_BACK, "T": JOY_BUTTON_DPAD_UP, "F": JOY_BUTTON_DPAD_DOWN, "ROLL": JOY_BUTTON_DPAD_LEFT, "R": JOY_BUTTON_DPAD_RIGHT}
const ZUG := {"3": JOY_AXIS_TRIGGER_LEFT, "4": JOY_AXIS_TRIGGER_RIGHT}
const ZEIGER_FENSTER := ["karte", "planer", "bauen"]     # Kennungen aus ein_fenster.gd
const VP_MOUSE_ENTER := 1010            # Viewport: «die Maus ist im Fenster» (in Godot 4.3 ohne eigenen Namen)
const ZEIGER_PX_S := 700.0
const WECHSEL := 1.3                     # so viel stärker muss die andere Bewegung sein, bis sie übernimmt

var sm                                   # spacemouse.gd
var main
var an := false                          # der gedachte Controller ist da
var zeiger := false                      # die Kappe bewegt gerade den Zeiger
var ort := Vector2.ZERO
var _druck := false
var _drin := false
var _rad_t := 0.0
var _marke: Control = null
var _ei = null                           # ein Ort, an dem man etwas zeichnen kann: ALT schaltet dort den Zeiger ein und aus
var _kreuz := {}                         # im Rucksack: das Schieben als Steuerkreuz
var _rund_t := 0.0
var teil := ""                           # schieben | drehen
var _menue := false                      # das Menü nur wegen eines grossen Fensters geöffnet: es geht mit dem Fenster wieder zu
var _kn := {}                            # Knopf -> gedrückt
var _ax := {}                            # Achse -> Wert


var _renn := false                       # als Figur: 1 hat das Rennen eingeschaltet, es endet beim Anhalten
var _still := 0.0
var _tipp := {}                          # Knopf -> kurz gedrückt bis


func rolle() -> String:
	"""ist man gerade selbst als Figur unterwegs, ohne Karte, Menü und Pause? frei (Frei erkunden) | kit (Grossvater) | maggie | «»"""
	if not aktiv() or main.padmap.menu or _pause_da() or zeiger_noetig() or _camp() == "vorschau" or _rundgang() or not antworten().is_empty():
		return ""
	if figur() != null:
		return "" if _rucksack() else "frei"
	return geschichte() if _pause_frei() else ""


func rennt() -> bool:
	return _renn


func mit_lang() -> Array:
	"""welche der Tasten 1 bis 4 haben gerade auch «lang»? (sie wirken erst beim Loslassen)"""
	match rolle():
		"kit":
			return ["1", "2"]
		"frei":
			return ["3"] if _camp() == "knopf" else []
	return []


func rolle_text(n: String) -> String:
	var r := rolle()
	if r == "" or not n in ["1", "2", "3", "4"]:
		return ""
	match n:
		"1":
			return T.t("Rennen aus") if _renn else T.t("Rennen ein")
		"2":
			return T.t("Kristall") if r == "maggie" else T.t("Ducken")
		"3":
			return T.t("Aktion")
	return "–" if r == "maggie" else T.t("Springen")


func rolle_lang(n: String) -> String:
	return {"1": T.t("Foto"), "2": "Maggie", "3": T.t("Camp")}[n] if n in mit_lang() else ""


func rolle_taste(n: String, lang: bool) -> void:
	"""1 bis 4 als Figur; das Springen in den Geschichten hält tick() so lange wie die Taste (weiter springen)"""
	var r := rolle()
	if n == "1" and not lang:
		_renn = not _renn
		_still = 0.0
	elif r == "frei":
		match n:
			"2":
				figur().tasten.aktion("haltung", "pad")
			"3":
				if lang:
					figur().camp.menu(true)
				else:
					figur().tasten.aktion("klettern", "pad")
			"4":
				figur().tasten.aktion("sprung", "pad")
	elif r == "kit":
		match n:
			"1":
				main.kit._foto_wunsch = true
			"2":
				if lang:
					main.kit._wechsel_wunsch = true
				else:
					tippe(JOY_BUTTON_DPAD_DOWN)
			"3":
				tippe(JOY_BUTTON_X)
	elif r == "maggie":
		match n:
			"2":
				tippe(JOY_BUTTON_Y)
			"3":
				tippe(JOY_BUTTON_X)


static func lenken(d: float, v: float, direkt: float) -> float:
	"""beim Laufen: d = wie stark die Kappe gedreht ist (−1 … 1), v = Tempo in m/s, direkt 0 … 1 -> so stark dreht die Richtung (−1 … 1).
	Weich: grössere Totzone, weniger Wirkung. Je schneller, desto weiter die Kurve."""
	var tot := lerpf(0.25, 0.08, direkt)
	var x := clampf((absf(d) - tot) / (1.0 - tot), 0.0, 1.0)
	return signf(d) * pow(x, lerpf(1.6, 1.0, direkt)) * lerpf(0.45, 1.0, direkt) / (1.0 + maxf(v, 0.0) / 8.0)


func tempo() -> float:
	"""m/s der Figur"""
	match rolle():
		"frei":
			return figur().speed_now()
		"kit":
			var f = main.kit.get("figur")
			return float(f.a.cur_speed) if f != null and f.ok() else 0.0
		"maggie":
			var a = main.maggie.spieler()
			return float(a.cur_speed) if a != null else 0.0
	return 0.0


func aktiv() -> bool:
	"""ein Spiel, eine Geschichte, ein Menü oder ein grosses Fenster ist offen"""
	return sm.da() and not sm.fenster.offen() and sm.labor() == null and not sm.frei()


func figur():
	"""explore_person.gd, wenn man in «Frei erkunden» als Figur unterwegs ist, sonst null (in der Höhle mit einem Roboter: Ansicht wie bisher)"""
	var ex = main.get("explore")
	if ex == null or not ex.on or ex.fly or not ex.person_on() or sm.hoehlen_roboter() != null:
		return null
	return ex.person


func geschichte() -> String:
	"""welche Geschichte läuft: kit (Grossvater) | maggie | «»"""
	if main.kit != null and is_instance_valid(main.kit) and bool(main.kit.running):
		return "kit"
	if main.maggie != null and is_instance_valid(main.maggie) and bool(main.maggie.running):
		return "maggie"
	return ""


func film() -> bool:
	"""eine Filmszene der Geschichte: ohne das Bild der SpaceMouse"""
	var g := geschichte()
	return g != "" and str((main.kit if g == "kit" else main.maggie).phase) == "film"


func _pause_frei() -> bool:
	"""Nr. sim-66: man spielt gerade und es gibt nichts, wohin ESC zurückgeht: dann öffnet es die Pause"""
	match geschichte():
		"kit":
			var k = main.kit
			if str(k.phase) != "spiel" or k.karte_an or k._sk_layer != null or k.waehler_offen() or (k.hud != null and k.hud.wahl_offen()):
				return false
			return k.k3 == null or not ("_schloss" in k.k3) or k.k3._schloss == null
		"maggie":
			return str(main.maggie.phase) in main.maggie.WALK and not main.maggie._card_open()
	return false


func _rucksack() -> bool:
	var f = figur()
	return f != null and f.sachen != null and f.sachen.menu_offen()


func _pause_da() -> bool:
	"""die Pause steht im Bild (spiel_pause.gd, Nr. sim-62): darin wie ein Controller wählen, nicht gehen"""
	return Pause.jetzt() != null


func _camp() -> String:
	"""«» | knopf (das Camp-Menü lässt sich öffnen) | fenster | vorschau"""
	var f = figur()
	var c = f.camp if f != null else null
	if c == null:
		return ""
	if c.vorschau != "":
		return "vorschau"
	if c.dialog != "" or c._panel.visible:
		return "fenster"
	return "knopf" if c.knopf.visible else ""


func _rundgang() -> bool:
	return main.get("mehr") != null and main.mehr.tour != null and bool(main.mehr.tour.active)


func text(taste: String) -> String:
	if _rundgang():
		return {"FIT": T.t("Weiter"), "ESC": T.t("Später")}.get(taste, "–")
	if _camp() == "vorschau":
		return {"FIT": T.t("Hier aufstellen"), "1": T.t("Links drehen"), "2": T.t("Rechts drehen"), "ESC": T.t("Abbrechen")}.get(taste, "–")
	if zeiger_noetig():
		return {"FIT": T.t("Klicken, ziehen"), "ESC": T.t("Zurück")}.get(taste, "–")
	if taste in ["1", "2", "3", "4"] and not antworten().is_empty():
		return T.t("Antwort %s", [taste])
	var rt := rolle_text(taste)
	if rt != "":
		return rt + ("\n" + T.t("lang: %s", [rolle_lang(taste)]) if rolle_lang(taste) != "" else "")
	if figur() != null and not _rucksack() and not main.padmap.menu and not _pause_da():
		var t: String = {"MENU": T.t("Menü"), "FIT": T.t("Ansicht zurück"), "ESC": T.t("Pause") if main.gamen != null and main.gamen.an() else T.t("Beenden")}.get(taste, "")
		if t != "":
			return t
	if taste == "ESC" and _pause_frei():
		return T.t("Pause")
	return {"MENU": T.t("Pause"), "FIT": T.t("OK, Aktion") + " (A)", "ESC": T.t("Zurück") + " (B)", "1": "X", "2": "Y", "3": "L2", "4": "R2", "SHIFT": "L1", "CTRL": "R1",
			"ALT": "Select", "ROT": "R3\n" + T.t("lang: %s", ["L3"]), "T": T.t("Hoch"), "F": T.t("Runter"), "ROLL": T.t("Links"), "R": T.t("Rechts")}.get(taste, "–")


func stick_name() -> String:
	if zeiger_noetig():
		return T.t("Zeiger")
	if rolle() != "":
		return T.t("Umschauen") if teil == "drehen" else T.t("Gehen, lenken")
	return T.t("Umschauen") if teil == "drehen" else T.t("Gehen, wählen")


func zeiger_noetig() -> bool:
	"""ist gerade etwas offen, wo man eine Stelle antippen oder zeichnen muss?"""
	if main.patrol != null and str(main.patrol.edit) != "":
		return true
	if _ei != null and is_instance_valid(_ei) and _ei.can_heart():
		return true
	if _camp() == "fenster" or (figur() != null and figur().gestalten != null and figur().gestalten.offen):
		return true
	var ef = main.get("ein_fenster")
	if ef != null and ef.oben() != null and ef.oben_id() in ZEIGER_FENSTER:
		return true
	var ab = main.get("abenteuer")
	return ab != null and ab.get("raetsel") != null and ab.raetsel._ov != null and ab.raetsel._ov.is_visible_in_tree() and not ab.raetsel._puzzle().is_empty()


func _zeiger(a: Dictionary, dt: float) -> void:
	var vs: Vector2 = main.get_viewport().get_visible_rect().size
	if not zeiger:
		zeiger = true
		ort = vs * 0.5
		if _marke == null:
			var cl := CanvasLayer.new()
			cl.layer = 125
			main.add_child(cl)
			_marke = Marke.new()
			_marke.add_to_group("ruhe_bleibt")                 # erkunden_ruhe.gd: als Figur (Camp, Figur gestalten) sonst alle 0,25 s kurz weg
			cl.add_child(_marke)
	if not Rect2(Vector2.ZERO, vs).has_point(main.get_viewport().get_mouse_position()) or not _drin:
		_drin = true                                          # liegt der echte Mauszeiger neben dem Fenster, nähmen die Knöpfe sonst keinen Klick an
		main.get_viewport().notification(VP_MOUSE_ENTER)
	var weg := Vector2(a["rechts"], -a["vor"]) * ZEIGER_PX_S * float(main.sm_ansicht_tempo) * dt
	if weg != Vector2.ZERO:
		var neu := (ort + weg).clamp(Vector2.ZERO, vs - Vector2.ONE)
		var e := InputEventMouseMotion.new()
		e.position = neu
		e.global_position = neu
		e.relative = neu - ort
		e.button_mask = MOUSE_BUTTON_MASK_LEFT if _druck else 0
		ort = neu
		Input.parse_input_event(e)
	_maus(sm.haelt("FIT"))
	_rad_t -= dt
	if absf(a["hoch"]) > 0.4 and _rad_t <= 0.0:
		_rad_t = 0.12
		for p in [true, false]:
			_klick(MOUSE_BUTTON_WHEEL_UP if a["hoch"] < 0.0 else MOUSE_BUTTON_WHEEL_DOWN, p)      # runter = näher
	_marke.position = ort
	_marke.visible = true
	_marke.druck = _druck
	_marke.queue_redraw()


func _maus(ja: bool) -> void:
	if ja != _druck:
		_druck = ja
		_klick(MOUSE_BUTTON_LEFT, ja)


func _klick(b: int, ja: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = b
	e.pressed = ja
	e.position = ort
	e.global_position = ort
	e.factor = 1.0
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if _druck else 0
	Input.parse_input_event(e)


func _zeiger_aus() -> void:
	if zeiger:
		_maus(false)
		zeiger = false
		_drin = false
		_marke.visible = false


class Marke extends Control:
	"""der Zeiger: gut sichtbar auf hell und dunkel"""
	var druck := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_meta("waechter_aus", true)

	func _draw() -> void:
		var r := 7.0 if druck else 11.0
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 32, Color.BLACK, 5.0, true)
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 32, Color("#f59a4a"), 2.5, true)
		draw_circle(Vector2.ZERO, 2.5, Color("#f59a4a"))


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
		if c is Button and not c.disabled and not str(c.text).strip_edges() in ["", "×", "✕", "‹"]:
			o.append(c)
		_knoepfe(c, o)


func gedrueckt(n: String) -> void:
	if _rundgang():
		sm._fertig[n] = true
		if n == "FIT":
			main.mehr.tour.go(1)
		elif n == "ESC":
			main.mehr.tour.stop("later")
		return
	if n == "ALT" and main.scene == "bergtal":
		if _ei != null:
			_ei = null
			sm._fertig[n] = true
			return
		var ei = main.find_child("bergtal_ei", true, false)
		if ei != null and ei.can_heart():
			_ei = ei
			sm._fertig[n] = true
			return
	if zeiger_noetig():
		if n == "ESC" and _ei != null:
			_ei = null
		elif n == "ESC":
			if _camp() == "fenster":
				if figur().camp.dialog != "":
					figur().camp._dlg_zu()
				else:
					figur().camp.menu(false)
			elif figur() != null and figur().gestalten != null and figur().gestalten.offen:
				_taste(KEY_ESCAPE)
			elif str(main.patrol.edit if main.patrol != null else "") != "":
				main.patrol.edit = ""
			elif main.ein_fenster != null and main.ein_fenster.oben() != null:
				main.ein_fenster.zu_oben()
		if n != "FIT":
			sm._fertig[n] = true
		return
	if _camp() == "vorschau":
		sm._fertig[n] = true
		var c = figur().camp
		match n:
			"FIT":
				c.aufstellen()
			"1":
				c.drehen(-PI / 8.0)
			"2":
				c.drehen(PI / 8.0)
			"ESC":
				c.vorschau_ende()
		return
	if figur() != null and not _rucksack() and not main.padmap.menu and not _pause_da() and n in ["FIT", "ESC"]:
		sm._fertig[n] = true
		match n:
			"FIT":
				sm.zurueck()
			"ESC":
				if (main.ein_fenster == null or not main.ein_fenster.zu_oben()) and not main.padmap.erkunden_pause():
					main.padmap.do_sim("exit")
		return
	if n == "ESC" and _pause_frei():
		sm._fertig[n] = true
		if geschichte() == "kit":
			main.kit.pause(true)
		else:
			main.maggie._pause()
		return
	if not n in ["1", "2", "3", "4"]:
		return
	var a := antworten()
	if a.size() >= int(n):
		sm._fertig[n] = true                                  # diese Taste ist verbraucht, nicht auch noch X, Y …
		(a[int(n) - 1] as Button).pressed.emit()
	elif rolle() != "" and not n in mit_lang():
		if n != "4" or rolle() != "kit":                               # (dort hält tick() den Sprung)
			sm._fertig[n] = true
		rolle_taste(n, false)


func _taste(k: int) -> void:
	for p in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = p
		Input.parse_input_event(e)


func gehen() -> Vector2:
	"""als Figur: (vorwärts, rechts) für rover_pad.gd"""
	if teil != "schieben" or rolle() != "frei":
		return Vector2.ZERO
	var a: Dictionary = sm.achsen("ansicht")
	return Vector2(a["vor"], a["rechts"]).limit_length(1.0)


func _umschauen(a: Dictionary, dt: float) -> void:
	var k := clampf(float(main.sm_ansicht_tempo), 0.1, 3.0) * dt
	main.explore.orbit += a["links"] * 2.2 * k
	main.explore.pitch = clampf(main.explore.pitch - a["auf"] * 1.2 * k, 0.05, 1.3)


func pause() -> void:
	"""MENU kurz = Start"""
	if not zeiger_noetig():
		tippe(JOY_BUTTON_START)


func tippe(b: int) -> void:
	"""einen Knopf kurz drücken"""
	if not an:
		_da(true)
	_tipp[b] = sm.uhr() + 0.1                                       # (tick() liesse ihn sonst gleich wieder los)
	_knopf(b, true)
	await main.get_tree().create_timer(0.1).timeout
	_knopf(b, false)


func tick(dt: float) -> void:
	"""jedes Bild von spacemouse.gd"""
	if _menue and main.ein_fenster.oben() == null:
		_menue = false
		main.padmap.set_menu(false)
	if not aktiv():
		_zeiger_aus()
		if an:
			_da(false)
		return
	if zeiger_noetig():
		if an:
			_da(false)
		_zeiger(sm.achsen("ansicht"), dt)
		return
	_zeiger_aus()
	var a: Dictionary = sm.achsen("ansicht")
	var s := Vector2(a["rechts"], -a["vor"]).limit_length(1.0)
	var d := Vector2(-a["links"], -a["auf"]).limit_length(1.0)
	var ro := rolle()
	if s != Vector2.ZERO or d != Vector2.ZERO or not sm._seit.is_empty():
		Pads.maus_vorn = true
	elif Pads.maus_vorn and _controller():
		Pads.maus_vorn = false
	_still = 0.0 if s != Vector2.ZERO and ro != "" else _still + dt
	if _still > 0.6:                                              # angehalten: das Rennen ist wieder aus
		_renn = false
	if s == Vector2.ZERO and d == Vector2.ZERO:
		teil = ""
	elif ro != "" and s.length() > (0.05 if teil == "schieben" else 0.35):
		teil = "schieben"                                          # als Figur unterwegs: das Drehen lenkt nur, sie bleibt nicht stehen (Nr. sim-76)
	elif teil == "" or (teil == "schieben" and d.length() > s.length() * WECHSEL) or (teil == "drehen" and s.length() > d.length() * WECHSEL):
		teil = "drehen" if d.length() > s.length() else "schieben"
	if not an:
		if teil == "" and not sm._seit.keys().any(func(n): return KNOPF.has(n) or ZUG.has(n)):
			return
		_da(true)
	if _rundgang():
		if teil == "schieben" and absf(s.x) > 0.6 and main.now() > _rund_t:
			_rund_t = main.now() + 0.7
			main.mehr.tour.go(1 if s.x > 0.0 else -1)
		return
	if figur() != null and not main.padmap.menu and not _pause_da():                # gehen: gehen(), umschauen: hier; im Rucksack wählt das Schieben wie das Steuerkreuz
		if _rucksack():
			var w := Vector2.ZERO if s.length() < 0.5 else (Vector2(signf(s.x), 0) if absf(s.x) > absf(s.y) else Vector2(0, signf(s.y)))
			for e in [["ROLL", w.x < 0.0], ["R", w.x > 0.0], ["T", w.y < 0.0], ["F", w.y > 0.0]]:
				_kreuz[e[0]] = e[1]
		elif teil == "drehen":
			_umschauen(a, dt)
		elif teil == "schieben":
			main.explore.orbit += lenken(a["links"], tempo(), float(main.sm_lenken)) * 2.2 * dt
		s = Vector2.ZERO
		d = Vector2.ZERO
	else:
		_kreuz = {}
	if teil != "schieben":
		s = Vector2.ZERO
	if teil != "drehen":
		d = Vector2(lenken(d.x, tempo(), float(main.sm_lenken)), 0.0) if teil == "schieben" and ro in ["kit", "maggie"] else Vector2.ZERO
	if ro == "kit" and s != Vector2.ZERO:                           # ganz aussen rennt der Grossvater: nur mit 1
		s = s.normalized() if _renn else s.limit_length(0.94)
	_achse(JOY_AXIS_LEFT_X, s.x)
	_achse(JOY_AXIS_LEFT_Y, s.y)
	_achse(JOY_AXIS_RIGHT_X, d.x)
	_achse(JOY_AXIS_RIGHT_Y, d.y)
	for n in KNOPF:
		if ro != "" and n in ["1", "2"]:
			continue                                                 # rolle_taste()
		_knopf(KNOPF[n], float(_tipp.get(KNOPF[n], 0.0)) > sm.uhr() or (sm.haelt(n) and not sm._fertig.has(n)) or bool(_kreuz.get(n, false)) or (n == "FIT" and ro == "kit" and sm.haelt("4") and not sm._fertig.has("4")))
	for n in ZUG:
		_achse(ZUG[n], (1.0 if sm.haelt(n) and not sm._fertig.has(n) else 0.0) if ro == "" else (1.0 if ro == "maggie" and n == "4" and _renn else 0.0))


func _controller() -> bool:
	"""bewegt gerade jemand einen richtigen Controller?"""
	for g in Pads.geraete():
		if g != GERAET and (range(15).any(func(b): return Input.is_joy_button_pressed(g, b)) or range(6).any(func(x): return absf(Input.get_joy_axis(g, x)) > 0.5)):
			return true
	return false


static func hilfe(r: String) -> String:
	"""die Tasten der SpaceMouse als Figur, für die Hilfe in Spielen: frei | kit | maggie"""
	match r:
		"kit":
			return T.t("SpaceMouse: schieben gehen, dabei drehen lenkt · im Stehen drehen umschauen · 1 rennen, lang Foto · 2 ducken, lang Maggie · 3 Aktion · 4 springen / greifen · ESC Pause")
		"maggie":
			return T.t("SpaceMouse: schieben gehen, dabei drehen lenkt · im Stehen drehen umschauen · 1 rennen · 2 Kristall · 3 Aktion · ESC Pause")
	return T.t("SpaceMouse: schieben gehen, dabei drehen lenkt · im Stehen drehen umschauen · 1 rennen · 2 ducken · 3 Aktion · 4 springen")


func _da(ja: bool) -> void:
	an = ja
	if ja:
		Pads.gedacht = GERAET
		if main.padmap != null and not main.padmap.menu and not zeiger_noetig() and main.get("ein_fenster") != null and main.ein_fenster.oben() != null:
			_menue = true
			main.padmap.set_menu(true)                           # ein grosses Fenster ist offen: gleich darin wählen, ohne zuerst Start zu drücken
		return
	teil = ""
	_renn = false
	_kreuz = {}
	for k in _kn.keys():
		_knopf(k, false)
	for x in _ax.keys():
		_achse(x, 0.0)
	Pads.gedacht = -1
	Pads.maus_vorn = false


func _knopf(b: int, ja: bool) -> void:
	if bool(_kn.get(b, false)) == ja:
		return
	_kn[b] = ja
	if ja and Pads.gedacht < 0:
		return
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
