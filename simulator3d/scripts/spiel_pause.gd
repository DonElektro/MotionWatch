extends PanelContainer
## Nr. sim-62: überall dieselbe Pause: Weiter · (Extras) · Karte · Spielstand · Optionen · Beenden.
## angaben: {"spiel": id, "zeile": Text, "weiter": Callable, "ende": Callable, "text": Callable (Steuerung),
##           "extras": [[Text, Symbol, Callable, blau]], "karte": Callable oder null, "spielstand": bool,
##           "optionen": {"spiel": [Control], "anzeigen": [Control]}}
## Feste Knotennamen: weiter, karte, spielstand, optionen, beenden, steuerung, y_umkehren, pflanzen_spiel, kindermodus, fundbuch_auf.
##   spiel       kit | maggie | horror | erkunden | runde
##   extras      auch als Callable -> Array (bei jedem Öffnen neu gelesen); ein fünfter Wert ist der Knotenname («Fundbuch» heisst von
##               selbst fundbuch_auf). Mehr als vier: der Rest steht unter «Mehr …»
##   karte       fehlt der Schlüssel: spiel_karte.gd sucht Ort und Ziel selbst. Callable: gibt dieselben Angaben zurück oder einen Text (= der
##               Grund, warum es keine gibt). null: grau, Grund aus "karte_grund"
##   optionen    auch "steuerung", "bild", "ton": eigene Bedienelemente stehen auf ihrer Seite zuoberst
## Das Feld stellt sich selbst in die Mitte (auch nach dem Drehen) und rollt, wenn es nicht passt. Alle Seiten stehen von Anfang an darin,
## sichtbar ist eine. Pfeiltasten, Enter und Esc (eine Seite zurück) liest es selbst; den Controller führt padmap.gd karten_tick,
## B ruft zuerst zurueck(). Bleibt das Feld stehen (Kapitel), genügt visible: beim Zeigen steht wieder das Hauptmenü da.
## Test: werkzeuge/spiel_pause_test.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const Icons = preload("res://scripts/mehr_icons.gd")
const Anzeigen = preload("res://scripts/spiel_anzeigen.gd")
const Optionen = preload("res://scripts/spiel_optionen.gd")
const Karte = preload("res://scripts/spiel_karte.gd")
const SS = preload("res://scripts/spielstand.gd")
const RAND := 8.0                       # frei bis zum Rand des Bilds
const EXTRAS := 4                       # so viele stehen im Hauptmenü, der Rest unter «Mehr …»
const ZURUECK := {"mehr": "haupt", "karte": "haupt", "spielstand": "haupt", "optionen": "haupt"}      # alle anderen Seiten: zu den Optionen
const BREITE := {"haupt": 400.0, "mehr": 400.0, "optionen": 400.0, "spielstand": 440.0, "karte": 860.0}

static var _offen: WeakRef = null

var main
var angaben := {}
var inhalt: VBoxContainer               # alles in diesem Feld (das Fundbuch ersetzt es im selben Feld)
var seite := "haupt"
var seiten := {}                        # Name -> VBoxContainer
var titel := {}                         # Name -> Überschrift
var kartenbild: Control = null
var _titel: Label
var _zeile: Label
var _zurueck: Button
var _sc: ScrollContainer
var _stapel: VBoxContainer
var _gitter: GridContainer              # die Punkte zwischen «Weiter» und «Beenden»
var _alle_gitter: Array = []
var _extras: Array = []                 # die Knöpfe
var _extras_sig := ""
var _frisch: Array = []                 # Callables: Schalter zeigen, was gilt
var _woher := {}                        # Seite -> Knopf, der sie geöffnet hat
var _zeigen := false                    # zuletzt mit Maus oder Finger: keine Auswahl-Rahmen
var _ruhig := 0


static func bauen(m, a: Dictionary) -> Control:
	var p = load("res://scripts/spiel_pause.gd").new()
	p.main = m
	p.angaben = a
	p._aufbau()
	return p


static func jetzt() -> Control:
	"""die Pause, die gerade im Bild steht, sonst null"""
	var p = _offen.get_ref() if _offen != null else null
	return p if p != null and not p.is_queued_for_deletion() and p.is_visible_in_tree() else null


static func zurueck_in(c) -> bool:
	"""B an einer Karte, die vielleicht eine Pause ist: true = nur eine Seite zurück"""
	return c != null and is_instance_valid(c) and c.has_method("zurueck") and c.zurueck()


# ---- was die Spiele rufen ------------------------------------------------------------------------------------------------------------
func zurueck() -> bool:
	"""B / Esc: eine Unterseite zu; false = schon im Hauptmenü"""
	if seite == "haupt" or not inhalt.visible:
		return false
	var von := seite
	zeige(str(ZURUECK.get(seite, "optionen")))
	var b = _woher.get(von)
	if b != null and is_instance_valid(b) and not _zeigen and b.is_visible_in_tree():
		b.grab_focus()
	return true


func auffrischen() -> void:
	"""die Schalter zeigen, was gilt"""
	_extras_neu()
	_zeile.text = str(angaben.get("zeile", ""))
	_kopf()
	for f in _frisch:
		f.call()
	if is_inside_tree():
		KF.neu(self)
	_ruhig = 0


func zeige(name_: String) -> void:
	if not seiten.has(name_):
		return
	var auswahl := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	if auswahl != null and is_ancestor_of(auswahl):
		auswahl.release_focus()
	seite = name_
	for s in seiten:
		seiten[s].visible = s == seite
	if seite == "karte" and kartenbild != null:
		kartenbild.setzen(lage())
	_kopf()
	_sc.scroll_vertical = 0
	if is_inside_tree():
		KF.neu(self)
		if not _zeigen and auswahl != null and main.padmap != null:
			main.padmap.focus_first(self)
	_ruhig = 0
	_ort()


func weiter() -> void:
	_ruf("weiter")


func lage() -> Dictionary:
	"""Ort und Ziel für die Karte, oder {"grund": warum es hier keine gibt}"""
	if angaben.has("karte"):
		var k = angaben["karte"]
		if not (k is Callable and k.is_valid()):
			return {"grund": str(angaben.get("karte_grund", T.t("Hier gibt es keine Karte.")))}
		var r = k.call()
		if r is Dictionary:
			return r
		if r is String:
			return {"grund": r}
	return Karte.lage(main, art())


func art() -> String:
	"""das Spiel in der Schreibweise dieser Dateien"""
	var s := str(angaben.get("spiel", ""))
	return {"grossvater": "kit", "kapitel": "kit", "hospiz": "horror", "explore": "erkunden", "frei": "erkunden", "pc": "runde", "localplay": "runde"}.get(s, s)


func _ruf(was: String) -> void:
	var c = angaben.get(was)
	if c is Callable and c.is_valid():
		c.call()


# ---- Aufbau ----------------------------------------------------------------------------------------------------------------------------
func _aufbau() -> void:
	name = "spiel_pause"
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_STOP
	theme = UI.theme()
	var flaeche := UI.box(UI.BG, UI.LINE, 18, 14, 1)
	flaeche.bg_color.a = 0.97                                # (die Fenster von «Liste» sind sonst durchsichtiger: über dem Spiel liest man schlecht)
	add_theme_stylebox_override("panel", flaeche)
	inhalt = VBoxContainer.new()
	inhalt.add_theme_constant_override("separation", 8)
	add_child(inhalt)
	var kopf := HBoxContainer.new()
	kopf.add_theme_constant_override("separation", 8)
	inhalt.add_child(kopf)
	_zurueck = _kopfknopf(kopf, "‹", T.t("Zurück"), func(): zurueck())
	_zurueck.name = "zurueck"
	_titel = Label.new()
	_titel.name = "titel"
	_titel.add_theme_font_override("font", UI.heading_font())
	_titel.add_theme_font_size_override("font_size", 22)
	_titel.add_theme_color_override("font_color", UI.TXT)
	_titel.clip_text = true
	_titel.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_titel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	KF.titel(_titel)
	kopf.add_child(_titel)
	_kopfknopf(kopf, "×", T.t("Weiterspielen"), weiter).name = "schliessen"
	_zeile = text(inhalt, "", 14)
	_zeile.name = "zeile"
	_sc = ScrollContainer.new()
	_sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_sc.follow_focus = true
	preload("res://scripts/kacheln.gd").ruhig(_sc)
	inhalt.add_child(_sc)
	_stapel = VBoxContainer.new()
	_stapel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sc.add_child(_stapel)
	_haupt()
	_mehr()
	_spielstand()
	kartenbild = Karte.new()
	kartenbild.main = main
	kartenbild.name = "kartenbild"
	neue_seite("karte", T.t("Karte")).add_child(kartenbild)
	Optionen.bauen(self)
	for s in seiten:
		seiten[s].visible = s == "haupt"
	auffrischen()
	KF.fenster(main, self, {"flach": func(): return KF.quer(self), "schalter2": true, "nach": _stil_neu})
	_stil_neu()
	visibility_changed.connect(_gezeigt)


func _enter_tree() -> void:
	_offen = weakref(self)
	add_to_group("ruhe_bleibt")                              # erkunden_ruhe.gd: der ruhige Bildschirm nähme sie als Figur sonst weg, samt ihrer Ebene
	var cl := get_canvas_layer_node()
	if art() == "erkunden" and cl != null and cl != main.ui_layer:
		cl.add_to_group("ruhe_bleibt")
	_gezeigt()


func _exit_tree() -> void:
	Anzeigen.nach_pause()


func _gezeigt() -> void:
	if is_visible_in_tree():
		_offen = weakref(self)
		zeige("haupt")
		auffrischen()
		if main.padmap != null and main.padmap.zuletzt_pad():
			_zeigen = false
			main.padmap.focus_first.call_deferred(self)
	else:
		Anzeigen.nach_pause()


func _stil_neu() -> void:
	"""Symbole und Pfeile der Zeilen: in «Kacheln» zeichnet kacheln_fenster.gd eigene"""
	for b in find_children("*", "Button", true, false):
		for c in b.get_children():
			if c.has_meta("sp_deko"):
				c.visible = not UI.kacheln
	_ruhig = 0


func neue_seite(name_: String, titel_: String) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.name = "seite_" + name_
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 6)
	_stapel.add_child(v)
	seiten[name_] = v
	titel[name_] = titel_
	return v


func gitter(eltern: Control) -> GridContainer:
	"""Punkte untereinander, am Handy quer in zwei Spalten"""
	var g := GridContainer.new()
	g.add_theme_constant_override("h_separation", 6)
	g.add_theme_constant_override("v_separation", 6)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	eltern.add_child(g)
	_alle_gitter.append(g)
	return g


func _kopf() -> void:
	_titel.text = str(titel.get(seite, T.t("Pause")))
	_zurueck.visible = seite != "haupt"
	_zeile.visible = seite == "haupt" and _zeile.text != ""


func _haupt() -> void:
	var v := neue_seite("haupt", T.t("Pause"))
	var w := knopf(v, T.t("Weiterspielen") if T.lang() != "de" else "Weiter", "", weiter, true)      # («Weiter» heisst sonst «nächster Schritt»)
	w.name = "weiter"
	_gitter = gitter(v)
	var k := knopf(_gitter, T.t("Karte"), "map", func(): zeige("karte"), false, true)
	k.name = "karte"
	_woher["karte"] = k
	_frisch.append(func(): grau(k, T.t("Karte"), str(lage().get("grund", ""))))
	var s := knopf(_gitter, T.t("Spielstand"), "person", func(): zeige("spielstand"), false, true)
	s.name = "spielstand"
	_woher["spielstand"] = s
	_frisch.append(func(): grau(s, T.t("Spielstand"), "" if bool(angaben.get("spielstand", false)) else T.t("In diesem Spiel gibt es keinen Spielstand.")))
	var o := knopf(_gitter, T.t("Optionen"), "gear", func(): zeige("optionen"), false, true)
	o.name = "optionen"
	_woher["optionen"] = o
	var e := knopf(v, T.t("Beenden"), "power", func(): _ruf("ende"))
	e.name = "beenden"


func _mehr() -> void:
	neue_seite("mehr", T.t("Mehr"))


func _extras_neu() -> void:
	"""die Punkte, die nur dieses Spiel hat; wichtige (blau) zuoberst"""
	var ex = angaben.get("extras", [])
	if ex is Callable:
		ex = ex.call()
	var sig := str((ex as Array).map(func(x): return [x[0], x.size() > 3 and bool(x[3])]))
	if sig == _extras_sig:
		return
	_extras_sig = sig
	for b in _extras:
		b.get_parent().remove_child(b)
		b.queue_free()
	_extras = []
	var liste: Array = (ex as Array).filter(func(x): return x.size() > 3 and bool(x[3])) + (ex as Array).filter(func(x): return x.size() < 4 or not bool(x[3]))
	for i in liste.size():
		var x: Array = liste[i]
		var im_haupt: bool = i < EXTRAS
		var b := knopf(_gitter if im_haupt else seiten["mehr"], str(x[0]), str(x[1]), x[2], x.size() > 3 and bool(x[3]))
		b.name = str(x[4]) if x.size() > 4 else ("fundbuch_auf" if str(x[0]) == T.t("Fundbuch") else "extra_%d" % i)
		if im_haupt:
			_gitter.move_child(b, i)
		_extras.append(b)
	if liste.size() > EXTRAS:
		var m := knopf(_gitter, T.t("Mehr") + " …", "box", func(): zeige("mehr"), false, true)
		m.name = "mehr"
		_gitter.move_child(m, EXTRAS)
		_woher["mehr"] = m
		_extras.append(m)


func _spielstand() -> void:
	var v := neue_seite("spielstand", T.t("Spielstand"))
	var l := text(v, "", 15, UI.TXT)
	l.name = "spielstand_text"
	_frisch.append(func(): l.text = _stand_text())
	var b := knopf(v, T.t("Speichern und zur Auswahl"), "zurueck", _zur_auswahl)
	b.name = "spielstand_wechseln"
	text(v, T.t("Das Spiel endet zuerst, dein Stand bleibt gespeichert. Danach wählst du, wer spielt."), 13)


func _stand_text() -> String:
	var id: String = {"kit": "grossvater", "maggie": "maggie", "horror": "horror"}.get(art(), "")
	var o := T.t("Spielstand %d", [SS.slot()]) + ((": " + SS.name_of(SS.slot())) if SS.name_of(SS.slot()) != "" else "")
	var regal = main.spielbereich.regal if main.get("spielbereich") != null else null
	if id == "" or regal == null:
		return o
	var p: Dictionary = regal.progress(id)
	o += "\n" + (T.t("%d %% geschafft", [int(p["pct"])]) if bool(p["started"]) else T.t("noch nicht begonnen"))
	if str(p["where"]) != "":
		o += "\n" + T.t("Letzter Speicherpunkt: %s", [str(p["where"])])
	return o


func _zur_auswahl() -> void:
	"""ein Wechsel mitten im Spiel schriebe in den falschen Platz: zuerst endet das Spiel"""
	var regal = main.spielbereich.regal if main.get("spielbereich") != null else null
	if regal != null:
		regal.slots_nach_spiel(angaben.get("ende"))


# ---- Bausteine (auch für spiel_optionen.gd) --------------------------------------------------------------------------------------------
func text(eltern: Control, t: String, gross := 14, farbe := UI.MUT) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", gross)
	l.add_theme_color_override("font_color", farbe)
	eltern.add_child(l)
	return l


func knopf(eltern: Control, t: String, symbol: String, cb: Callable, blau := false, pfeil := false) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(0, 46)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.mouse_filter = Control.MOUSE_FILTER_PASS               # (ein Wisch über den Knopf rollt die Liste)
	b.pressed.connect(cb)
	if blau:
		UI.primary(b)
		b.set_meta("k_blau", true)
		eltern.add_child(b)
		return b
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	for st in [["normal", UI.BTN2, UI.LINE], ["hover", UI.LINE, UI.ACC], ["pressed", UI.LINE, UI.ACC], ["disabled", UI.PANEL2, UI.LINE]]:
		var sb := UI.box(st[1], st[2], 12, 8)
		sb.content_margin_left = 52
		sb.content_margin_right = 32 if pfeil else 10
		b.add_theme_stylebox_override(st[0], sb)
	b.add_theme_color_override("font_disabled_color", UI.MUT)
	KF.kachel(b, symbol)
	var d := Control.new()
	d.set_meta("sp_deko", true)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	d.draw.connect(func(): _deko(d, b, symbol, pfeil))
	b.add_child(d)
	eltern.add_child(b)
	return b


func _deko(d: Control, b: Button, symbol: String, pfeil: bool) -> void:
	"""Symbol auf seinem Quadrat, rechts der Pfeil zur Unterseite («Liste» und «Klassisch»)"""
	var m := Vector2(27, d.size.y * 0.5)
	var sq := StyleBoxFlat.new()
	sq.bg_color = UI.farbe("ic")
	sq.set_corner_radius_all(8)
	d.draw_style_box(sq, Rect2(m - Vector2(15, 15), Vector2(30, 30)))
	var c := UI.farbe("mut" if b.disabled else "txt")
	if not Icons.KINDS.has(symbol) or not Icons.draw(d, symbol, m, c, 1.6):
		KF.male(d, symbol, c, 1.0, 1.6, m - Vector2(10, 10))
	if pfeil and not b.disabled:
		var q := Vector2(d.size.x - 18.0, m.y)
		d.draw_polyline(PackedVector2Array([q + Vector2(-3, -6), q + Vector2(3, 0), q + Vector2(-3, 6)]), UI.farbe("chev"), 2.0, true)


func grau(b: Button, t: String, grund: String) -> void:
	"""ein Punkt, der gerade nicht geht, mit dem Grund darunter"""
	b.disabled = grund != ""
	b.focus_mode = Control.FOCUS_NONE if b.disabled else Control.FOCUS_ALL
	b.text = t + ("\n" + grund if grund != "" else "")
	for c in b.get_children():
		if c.has_meta("sp_deko"):
			c.queue_redraw()


func _kopfknopf(eltern: Control, t: String, tipp: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.tooltip_text = tipp
	b.focus_mode = Control.FOCUS_NONE                        # (Controller: B; die Auswahl beginnt beim ersten Punkt)
	b.custom_minimum_size = Vector2(44, 44)
	b.add_theme_font_size_override("font_size", 22)
	b.pressed.connect(cb)
	eltern.add_child(b)
	return b


# ---- Tastatur --------------------------------------------------------------------------------------------------------------------------
const TASTEN := {KEY_UP: "ui_up", KEY_DOWN: "ui_down", KEY_LEFT: "ui_left", KEY_RIGHT: "ui_right", KEY_ENTER: "ui_accept", KEY_KP_ENTER: "ui_accept", KEY_SPACE: "ui_accept"}


func _input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton or ev is InputEventScreenTouch:
		_zeigen = true
	elif ev is InputEventKey or ev is InputEventAction:
		_zeigen = false
	if not (ev is InputEventKey and ev.pressed) or not is_visible_in_tree() or not inhalt.visible:
		return
	if ev.keycode == KEY_ESCAPE and not ev.echo and zurueck():
		get_viewport().set_input_as_handled()
	elif TASTEN.has(ev.keycode) and main.padmap != null:
		get_viewport().set_input_as_handled()
		var fo := get_viewport().gui_get_focus_owner()
		if fo == null or not is_ancestor_of(fo):
			main.padmap.focus_first(self)
		elif not ev.echo or TASTEN[ev.keycode] != "ui_accept":
			main.padmap._ui(TASTEN[ev.keycode])               # (die Geschichten verschlucken alle Tasten, eine Aktion nicht)


# ---- Grösse und Ort --------------------------------------------------------------------------------------------------------------------
func _process(_dt: float) -> void:
	if is_visible_in_tree():
		_ort()


func _ort() -> void:
	if not is_inside_tree():
		return
	var frei: Vector2 = get_viewport_rect().size - Vector2(RAND, RAND) * 2.0
	if inhalt.visible:
		var quer := KF.quer(self) and frei.x >= 600.0
		var spalten := 2 if quer and not UI.kacheln else 1
		for g in _alle_gitter:
			if g.columns != spalten:
				g.columns = spalten
		var w := minf(640.0 if quer and seite in ["haupt", "optionen"] else float(BREITE.get(seite, 480.0)), frei.x - get_theme_stylebox("panel").get_minimum_size().x)
		if _sc.custom_minimum_size.x != w:
			_sc.custom_minimum_size.x = w
			_ruhig = 0
		var rest: float = get_combined_minimum_size().y - _sc.get_combined_minimum_size().y
		if seite == "karte":
			kartenbild.custom_minimum_size.y = clampf(frei.y - rest, 120.0, 560.0)
		if _ruhig < 5:                                       # (umbrochene Zeilen merken sich sonst die Höhe von einem schmaleren Platz)
			_ruhig += 1
			for b in seiten[seite].find_children("*", "Button", true, false):
				b.update_minimum_size()
		var h := minf(_stapel.get_combined_minimum_size().y, maxf(60.0, frei.y - rest))
		if absf(_sc.custom_minimum_size.y - h) > 0.5:
			_sc.custom_minimum_size.y = h
	var gr := get_combined_minimum_size()
	if size != gr:
		size = gr
	var p := ((get_viewport_rect().size - gr) * 0.5).floor()
	if global_position != p:
		global_position = p
