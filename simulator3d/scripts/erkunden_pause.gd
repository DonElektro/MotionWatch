extends Node
## Nr. sim-62 «Gamen», Frei erkunden: das freie Bild und die Pause. Ein Kind von explore_person.gd («person»).
##   * leiste(was) hängt in person.leisten_haken: die EINE Stelle, die beim Gamen sagt, was gerade weg ist (Leiste oben, Auge,
##     Kompass, Uhr, Ziel, Kraft, Blinki, Hund-Leiste, «Camp», Bild des Sticks). Die Teile fragen nur, sie verstecken nie selbst.
##   * «II» oben rechts (der Knopf von erkunden_ruhe.gd), Esc und Start am Controller öffnen die Pause (spiel_pause.gd). Die Figur
##     und der Mover stehen solange, die Welt läuft weiter (MoveEye schaut vielleicht zu).
## Unter «MoveEye testen», im TV-Modus und im Hospiz tut dieser Teil nichts: dort ist alles wie immer, auch Esc.

const T = preload("res://scripts/i18n.gd")
const Anzeigen = preload("res://scripts/spiel_anzeigen.gd")
const Pause = preload("res://scripts/spiel_pause.gd")
const Karte = preload("res://scripts/spiel_karte.gd")
const KNAPP := 30.0                  # %: darunter erscheinen die Balken (Kraft, Hunger, Durst, Wärme)
const ERLAUBT := ["ui_up", "ui_down", "ui_left", "ui_right", "ui_accept", "ui_focus_next", "ui_focus_prev"]

var person
var main
var fenster: Control = null          # spiel_pause.gd, nur solange die Pause offen ist
var _layer: CanvasLayer
var _dunkel: ColorRect


func _ready() -> void:
	name = "erkunden_pause"
	_layer = CanvasLayer.new()
	_layer.layer = 60                                         # über allem vom Erkunden
	add_child(_layer)
	_dunkel = ColorRect.new()
	_dunkel.color = Color(0, 0, 0, 0.35)
	_dunkel.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dunkel.mouse_filter = Control.MOUSE_FILTER_STOP          # Klicks und Rad gehen nicht in die Welt dahinter
	_dunkel.visible = false
	_layer.add_child(_dunkel)
	person.leisten_haken.append(leiste)
	person.halte_haken.append(offen)


func an() -> bool:
	"""beim Gamen frei unterwegs, als Figur, als Hund oder im Mover (im Hospiz führt horror_spiel.gd)"""
	var ex = person.ex if person != null else null
	if ex == null or not bool(ex.on) or bool(ex.fly) or main.gamen == null or not main.gamen.an():
		return false
	var ho = main.get("horror")
	return ho == null or not bool(ho.running)


func frei() -> bool:
	"""das freie Bild (nicht, solange «Fenster zeigen» gilt)"""
	return an() and main.gamen.versteckt()


func finger() -> bool:
	"""mit dem Finger: die Knöpfe zum Spielen bleiben"""
	return person.touch.zeigen() or (main.handy != null and bool(main.handy.on))


func offen() -> bool:
	return fenster != null


# ---- was gerade weg ist --------------------------------------------------------------------------------------------------------
func leiste(was: String) -> bool:
	"""explore_person.gd leisten_haken: true = ausgeblendet"""
	if not frei():
		return false
	match was:
		"leiste":
			return true                                       # ihre vier Knöpfe stehen in der Pause
		"stick", "hinweis":
			return false                                      # («stick» = nicht mehr steuern; am PC geht nur sein Bild weg)
		"stick_bild", "camp":
			return not finger()
	var st := Anzeigen.stufe(main)
	var sa = person.sachen
	match was:
		"kompass", "uhr":                                     # (die Uhr geht mit dem Kompass)
			return not Anzeigen.an(main, "kompass", {"wert": _ziel(), "steht": _steht()})
		"ziel":
			return not Anzeigen.an(main, "ziel", {"wert": _ziel(), "steht": _steht()})
		"kraft":
			var knapp: bool = minf(minf(sa.kraft, sa.hunger), minf(sa.durst, sa.waerme)) < KNAPP or sa.verletzt
			return st == "aus" or st == "auto" and not knapp
		"auge":
			var z := str(person.begleiter.auge.zustand)
			return not Anzeigen.an(main, "auge", {"wert": z, "wichtig": z == "open" and st == "auto"})
		"blinki":                                             # nur mit einem Satz
			return not Anzeigen.an(main, "blinki", {"wert": person.begleiter._bl_txt.text if main.now() < float(person.begleiter._bl_bis) else ""})
		"hund":                                               # als Hund oder kurz nach T
			return not Anzeigen.an(main, "hund", {"wert": "T" if main.now() < float(person.hund.zeig_bis) else "", "wichtig": person.hund_steuert()})
	return false


func _ziel() -> String:
	"""die Tagestour (ohne die Meter, die sich dauernd ändern) oder der gemerkte Ort"""
	var t: String = person.touren.zeile() if person.touren != null else ""
	if t != "":
		return t.rsplit(" · ", true, 1)[0]
	return str(person.sachen.ziel) if person.sachen.ziel is Vector3 else ""


func _steht() -> bool:
	if person.hund_steuert():
		return float(person.hund.gang.tempo) < 0.1
	return person.speed_now() < 0.1


# ---- die Pause -------------------------------------------------------------------------------------------------------------------
func umschalten() -> void:
	zeigen(not offen())


func zeigen(v: bool) -> void:
	if v == offen() or (v and not an()):
		return
	if v:
		person.sachen.menu(false)
		person.camp.menu(false)
		fenster = Pause.bauen(main, _angaben())
		_layer.add_child(fenster)
	else:
		fenster.queue_free()
		fenster = null
	_dunkel.visible = v


func zurueck() -> void:
	"""Esc: zuerst die offene Unterseite, dann die Pause"""
	if offen() and not fenster.zurueck():
		zeigen(false)


func _dann(f: Callable) -> Callable:
	return func():
		zeigen(false)
		f.call()


func beenden() -> void:
	"""wie Esc bisher: fragt zuerst nach dem Camp; danach «Spielen»"""
	zeigen(false)
	if not person.camp.frage_beim_ende(_ende):
		_ende()


func _ende() -> void:
	main.gamen.fenster_zeigen(false)
	person.ex.set_on(false)
	main.spielbereich.open()                               # wie bei den Kapiteln: «Spielen», dessen × führt zum Startbild


func _angaben() -> Dictionary:
	var ex = person.ex
	var als_figur: bool = ex.person_on()
	var extras := []
	if als_figur:
		extras = [[T.t("Camp"), "tent", _dann(func(): person.camp.menu(true)), false, "camp"],
				[T.t("Rucksack"), "box", _dann(func(): person.sachen.menu(true)), false, "rucksack"],
				[T.t("Figur gestalten"), "person", _dann(func(): ex.figur_gestalten(true)), false, "figur"],
				[T.t("Mover fahren"), "car", _dann(func(): ex.set_person(false)), false, "wechsel"],
				[T.t("Person steuern") if person.hund.steuert else T.t("Hund steuern"), "person",
						_dann(func(): person.hund.umschalten(not person.hund.steuert)), false, "hund"]]
	elif ex.person_ok():
		extras = [[T.t("Person"), "person", _dann(func(): ex.set_person(true)), false, "wechsel"]]
	var a := {"spiel": "erkunden", "zeile": person.touren.zeile() if als_figur and person.touren != null else "",
			"weiter": func(): zeigen(false), "ende": beenden, "text": func(): return ex._help(), "extras": extras, "spielstand": false,
			"optionen": {"spiel": [] if als_figur else [_tempo()], "steuerung": [_belegung()] if als_figur else []}}
	if not als_figur:
		a["karte"] = _karte_mover
	return a


func _karte_mover():
	var p: Vector3 = main.rig.global_position
	var grund := Karte._grund(main, p)
	var y: float = main.rig.rotation.y
	return {"ort": p, "blick": Vector2(-sin(y), -cos(y)), "ziel": null} if grund == "" else grund


func _knopf(name_: String, text: String, f: Callable) -> Button:
	var b := Button.new()
	b.name = name_
	b.text = text
	b.custom_minimum_size = Vector2(0, 46)
	b.pressed.connect(f)
	return b


func _tempo() -> Button:
	"""«Tempo» der Leiste (im Mover)"""
	var b: Button = person.ex._btn_speed
	var t := _knopf("tempo", b.text, func(): pass)
	t.pressed.connect(func():
		b.pressed.emit()
		t.text = b.text)
	return t


func _belegung() -> Button:
	return _knopf("belegung", T.t("Belegung …"), _dann(func(): person.tasten.belegung(true)))


func _process(_dt: float) -> void:
	if not offen():
		return
	if not an():
		zeigen(false)                                         # eine Messung, der TV-Modus … hat das Erkunden beendet


func _input(ev: InputEvent) -> void:
	if not offen() or not (ev is InputEventKey):
		return
	var k := ev as InputEventKey
	if k.keycode == KEY_ESCAPE:
		if k.pressed and not k.echo:
			zurueck()
		get_viewport().set_input_as_handled()
		return
	if k.keycode == KEY_F11 or ERLAUBT.any(func(a): return ev.is_action(a)):
		return                                                # wählen mit den Tasten, ganzes Bild
	get_viewport().set_input_as_handled()                     # die Tasten der Figur ruhen
