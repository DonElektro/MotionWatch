extends Node
## Nr. sim-62 (Besitzer 29.12.2026): «Gamen» oder «MoveEye testen». EINE Stelle entscheidet, ob der Rahmen des Simulators
## (Bedienfeld, Leiste, Fenster, Handy-Leisten) versteckt ist: versteckt(). Die Teile fragen hier (weg(main)), sie verstecken nie selbst.
##   * Startbild (gamen_start.gd) mit zwei Hälften: bei jedem Start (Nr. sim-70), die letzte Wahl (main.start_wahl) ist vorgewählt, Enter
##     genügt. Kein Startbild und «testen» für diesen Start, ohne die Wahl zu ändern: OHNE, im Browser.
##   * Beim Gamen ist immer etwas da: läuft kein Spiel und ist kein Fenster offen, kommt nach LEER_S der Spielbereich (ganzes Bild),
##     sein ✕ führt zum Startbild. Läuft gerade etwas ohne eigenen Ausgang (Spielrunde am Handy, Messung): Knopf «Spielen» oben rechts.
##   * MoveEye misst: ein Startbild geht zu, oben steht «MoveEye misst: …», danach kommt es wieder. /control und busy_with() fragen hier nie.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Startbild = preload("res://scripts/gamen_start.gd")
const OHNE := ["--no-tour", "--autostart", "--stream", "--mwpc", "--moveeye-intern", "--grossvater", "--roboter", "--trailer"]   # Anfang der Option
const LEER_S := 0.6                # so lange darf beim Gamen nichts offen sein (Spiele brauchen beim Beginnen und Enden ein paar Bilder)

var main
var ohne := ""                     # wegen dieser Option gilt bei diesem Start «testen»
var bild: Control = null           # das offene Startbild
var knopf: Button
var schild: PanelContainer         # «MoveEye misst: …»
var _schild_l: Label
var _layer: CanvasLayer            # Knopf und Schild
var _ebene: CanvasLayer            # Startbild
var _frage_ebene: CanvasLayer      # Rechenaufgabe des Kinder-Modus
var _bereit := false
var _offen := false                # fenster_zeigen(true): alles kurz zurück
var _ruht := "-"                   # solange start_wahl noch genau das ist, gilt «testen» (ohne != "")
var _vorher := {}                  # was vor dem Verstecken zu sehen war
var _panel_vor := false                                    # mitten im Spiel «Fenster zeigen»: war vorher das Bedienfeld da?
var _spiel_war := ""
var _leer := 0.0
var _nach_messung := false         # das Startbild ging wegen einer Messung zu


static func weg(m) -> bool:
	"""für die Teile: den Rahmen jetzt verstecken? (auch ohne main.gamen, z. B. in den Tests)"""
	var g = m.get("gamen") if m != null else null
	return g != null and is_instance_valid(g) and g.versteckt()


static func fenster_weg(m, id: String) -> bool:
	"""schwebende Fenster (fenster.gd): der Blinki-Hinweis bleibt, der grüne Stick nur bei Touch und beim Erkunden"""
	if not weg(m) or id == "blinki":
		return false
	return not (id == "mover" and m.explore != null and bool(m.explore.on)
			and (DisplayServer.is_touchscreen_available() or "--touch" in OS.get_cmdline_user_args()))


static func start_ohne(args, kiosk := false) -> String:
	"""die Option, wegen der es kein Startbild gibt, "" = keine. Der Kiosk startet immer mit --stream: dort zählt das nicht"""
	for a in args:
		for o in OHNE:
			if str(a).begins_with(o) and not (kiosk and o == "--stream"):
				return str(a)
	return "Browser" if OS.has_feature("web") else ""


func _ready() -> void:
	process_priority = 940                                  # nach den Fenstern und handy.gd (900), vor ein_fenster.gd (950)
	var args := OS.get_cmdline_args() + OS.get_cmdline_user_args() + preload("res://scripts/web.gd").args()
	ohne = start_ohne(args, preload("res://scripts/hp_kiosk.gd").helper_path() != "")
	if ohne != "":
		_ruht = main.start_wahl


func an() -> bool:
	"""«Gamen» gewählt, und der TV-Modus ist aus"""
	return main != null and main.start_wahl == "gamen" and _ruht != "gamen" and not (main.tv != null and main.tv.on)


func versteckt() -> bool:
	"""den Rahmen des Simulators jetzt verstecken?"""
	return an() and not _offen


func beginnen() -> void:
	"""am Ende von main._ready(): das Startbild oder (ohne) wie bisher"""
	_bereit = true
	if ohne != "" or main.ein_fenster.spiele() != "" or not main.ein_fenster.offen().is_empty():
		return
	startbild()                                              # bei jedem Start (Nr. sim-70), die letzte Wahl ist vorgewählt


func waehlen(was: String, erwachsen := false) -> void:
	"""«gamen» oder «testen»; wird gemerkt. Im Kinder-Modus kommt vor dem Wechsel zu «testen» die Rechenaufgabe - nur hier,
	für Startbild, Pause und Einstellung (erwachsen = schon gelöst)"""
	if not was in ["gamen", "testen"]:
		return
	if was == "testen" and not erwachsen and bool(main.kids_on) and (an() or startbild_offen()):
		_frage()
		return
	main.start_wahl = was
	_ruht = "-"
	_offen = false
	_nach_messung = false
	main._settings_dirty = true
	startbild_zu()
	if not _bereit:
		return
	if versteckt() and _vorher.is_empty():
		_verstecken()                                         # sofort, nicht erst im nächsten Bild: ein Spiel kann gleich danach beginnen
	if was == "testen":
		if main.spielbereich.is_open():
			main.mehr.close_window()
	elif spiel() == "" and main.busy_with() == "":
		main.ein_fenster.schliesse("")                       # Planer, Vorlagen …: keine Zusatzfenster
		main.spielbereich.open()


func startbild() -> void:
	"""die zwei Knöpfe: beim allerersten Start und mit × in «Spielen»"""
	_offen = false
	_leer = 0.0
	startbild_zu()
	if main.mehr != null:
		main.mehr.close_window()
	if _ebene == null:
		_ebene = CanvasLayer.new()
		_ebene.layer = 59                                    # über Fenstern und Handy-Leisten, unter «Mehr» (60) und «Simulator-PC» (62)
		add_child(_ebene)
	bild = Startbild.new()
	bild.main = main
	bild.gamen = self
	_ebene.add_child(bild)


func startbild_zu() -> void:
	if bild != null and is_instance_valid(bild):
		bild.visible = false
		bild.queue_free()
	bild = null


func startbild_offen() -> bool:
	return bild != null and is_instance_valid(bild)


func _frage() -> void:
	"""Kinder-Modus: die Rechenaufgabe (main.ask_adult), über dem Startbild und über jeder Pause"""
	main.ask_adult(func(ja):
		if ja:
			waehlen("testen", true))
	var b = main._adult_box
	if b != null and is_instance_valid(b) and not b.is_queued_for_deletion():
		if _frage_ebene == null:
			_frage_ebene = CanvasLayer.new()
			_frage_ebene.layer = 126
			_frage_ebene.process_mode = Node.PROCESS_MODE_ALWAYS
			_frage_ebene.add_to_group("ruhe_bleibt")         # (erkunden_ruhe.gd blendete sie beim Erkunden aus)
			add_child(_frage_ebene)
		b.reparent(_frage_ebene, false)


func zurueck() -> bool:
	"""✕, Esc und Controller B: vom Spielbereich zum Startbild, vom Startbild zurück in die letzte Wahl; false = hier nicht zuständig"""
	if startbild_offen():
		startbild_zu()
		_nach_messung = false
		if an():
			main.spielbereich.open()
		return true
	if versteckt() and main.spielbereich != null and main.spielbereich.is_open():
		startbild()
		return true
	return false


func fenster_zeigen(v: bool) -> void:
	"""alles kurz zurück (Pause: «Fenster zeigen»), bis das Spiel endet"""
	_offen = v


func panel_wunsch() -> void:
	"""main.show_panel(true) beim Gamen (Taste H, Start am Controller, Ende eines Spiels): das Bedienfeld bleibt zu und kommt erst
	bei «MoveEye testen» wieder; ohne Spiel öffnet sich stattdessen der Spielbereich"""
	_vorher["panel"] = true
	if spiel() == "" and _runde():
		main.spielbereich.open.call_deferred()


func spiel() -> String:
	"""was gerade läuft und seinen eigenen Ausgang hat"""
	var ef = main.ein_fenster
	if ef != null and ef.spiele() != "":
		return ef.spiele()
	if main.explore != null and (bool(main.explore.on) or bool(main.explore.fly)):
		return "erkunden"
	if main.localplay != null and bool(main.localplay.active):
		return "pc"
	if main.abenteuer != null and main.abenteuer.shown and int(main.abenteuer.step) in [4, 6]:
		return "tour"
	return "trailer" if main.has_meta("trailer") else ""


func _runde() -> bool:
	"""eine Spielrunde (Mitspieler am Handy) oder eine Messung: das Bild gehört ihr, kein Fenster geht von selbst darüber auf"""
	return main.busy_with() != ""


func _process(dt: float) -> void:
	if not _bereit or main.ein_fenster == null:
		return
	var sp := spiel()
	if sp != "" and _spiel_war == "":                       # ein Spiel beginnt: der Spielbereich und das Startbild gehen zu
		startbild_zu()
		if an() and main.spielbereich.is_open():
			main.mehr.close_window()
	elif sp == "" and _spiel_war != "":
		_offen = false
	_spiel_war = sp
	var w := versteckt()
	if w:
		if _vorher.is_empty():
			_verstecken()
		_halten()
	elif not _vorher.is_empty() and not (main.tv != null and main.tv.on) and (sp == "" or _offen):
		_zurueckgeben()                                     # (im TV-Modus und mitten im Spiel noch nicht: erst danach)
	_messung(sp)
	_leiste(sp)
	_controller()
	if not w or sp != "" or _runde() or not main.ein_fenster.offen().is_empty() or _anderes():
		_leer = 0.0
		return
	_leer += minf(dt, 0.05)
	if _leer >= LEER_S:
		_leer = 0.0
		if _nach_messung:
			_nach_messung = false
			startbild()
		else:
			main.spielbereich.open()


func _anderes() -> bool:
	"""kleine Fragen, der Wechsel der Szene, das Bauen: nicht dazwischenfahren"""
	return (main.laden != null and main.laden.an) or (main.home_editor != null and main.home_editor.visible) \
			or (main._adult_box != null and is_instance_valid(main._adult_box)) or main.ein_fenster._rundgang() \
			or (main.hp_kiosk != null and main.hp_kiosk.win_id != "")


# ---- der Rahmen ------------------------------------------------------------------------------------------------------------
func _verstecken() -> void:
	# nach «Fenster zeigen» mitten im Spiel gilt der Stand von vor dem Gamen, nicht das, was das Spiel gerade versteckt hat
	var panel: bool = main.ui_root.visible or (main.handy != null and main.handy.on) or (_spiel_war != "" and _panel_vor)
	_vorher = {"panel": panel, "handy_sim": main.phone.visible}
	_panel_vor = false
	if main.handy != null and main.handy.on:
		main.handy.ruhig()


func _zurueckgeben() -> void:
	"""alles genau wie vor dem Gamen; mit «Fenster zeigen» das Bedienfeld auf jeden Fall"""
	var v := _vorher
	_vorher = {}
	_panel_vor = _offen and bool(v.get("panel", true))
	if main.handy != null and main.handy.on:
		return
	main.phone.visible = bool(v.get("handy_sim", false))
	main.show_panel(_offen or bool(v.get("panel", true)))


func _halten() -> void:
	if main.ui_root.visible:
		main.show_panel(false)
	main.show_btn.visible = false
	main.phone.visible = false
	main.view_bar.visible = false


func _messung(sp: String) -> void:
	var b: String = main.busy_with()
	var misst := sp == "" and b != "" and b != "Spielrunde"
	if misst and startbild_offen():
		startbild_zu()
		_nach_messung = true
	elif _nach_messung and b == "" and not an() and main.ein_fenster.offen().is_empty() and sp == "":
		_nach_messung = false
		startbild()
	var zeigen: bool = misst and (versteckt() or _nach_messung) and not (main.tv != null and main.tv.on)
	if zeigen and schild == null:
		_bauen()
	if schild != null:
		schild.visible = zeigen
		if zeigen:
			_schild_l.text = T.t("MoveEye misst: %s", [T.t(b)])
			schild.reset_size()
			schild.position = Vector2(roundf((schild.get_viewport_rect().size.x - schild.size.x) * 0.5), 8.0)


func _leiste(sp: String) -> void:
	"""«Spielen» oben rechts, solange eine Runde oder Messung das Bild hat: der Ausgang für Maus, Finger und Controller"""
	var zeigen: bool = versteckt() and sp == "" and _runde() and main.ein_fenster.offen().is_empty()
	if zeigen and knopf == null:
		_bauen()
	if knopf == null:
		return
	knopf.visible = zeigen
	if zeigen:
		var vs := knopf.get_viewport_rect().size
		knopf.size = knopf.get_combined_minimum_size()
		knopf.position = Vector2(vs.x - knopf.size.x - 8.0, 8.0 if vs.x > 600.0 or schild == null or not schild.visible else schild.size.y + 16.0)


func _bauen() -> void:
	if _layer != null:
		return
	_layer = CanvasLayer.new()
	_layer.layer = 9
	add_child(_layer)
	knopf = Button.new()
	knopf.name = "gamen_spielen"
	knopf.text = "☰ " + T.t("Spielen")
	knopf.custom_minimum_size = Vector2(48, 44)
	knopf.focus_mode = Control.FOCUS_NONE
	preload("res://scripts/erkunden_ruhe.gd").pille(knopf)
	knopf.pressed.connect(func(): main.spielbereich.open())
	knopf.visible = false
	_layer.add_child(knopf)
	schild = PanelContainer.new()
	schild.name = "gamen_misst"
	schild.mouse_filter = Control.MOUSE_FILTER_IGNORE
	schild.add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.85), UI.LINE, 14, 8, 1))
	_schild_l = Label.new()
	_schild_l.add_theme_font_size_override("font_size", 13)
	schild.add_child(_schild_l)
	schild.visible = false
	_layer.add_child(schild)


func _controller() -> void:
	"""Startbild und Spielbereich: der Controller wählt gleich darin, ohne zuerst Start zu drücken"""
	var pm = main.padmap
	if pm != null and not pm.menu and pm.any() and (startbild_offen() or versteckt() and main.spielbereich.is_open()):
		pm.set_menu(true)


func info() -> Dictionary:
	return {"wahl": main.start_wahl, "ohne": ohne, "an": an(), "versteckt": versteckt(), "startbild": startbild_offen(), "spiel": spiel()}
