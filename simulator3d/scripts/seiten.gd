extends Node
## Nr. sim-63 «Menüs als Seiten»: eine Karte oder ein Teil des Bedienfelds geht als eigene Seite auf («‹ Zurück», grosser Titel).
## Der Inhalt wird dabei umgehängt und kommt beim Zurück genau an denselben Platz; kein Menü wird neu gebaut.
## Alle Sprünge laufen über UI.set_open / UI.set_sub_open (ui_style.gd), darum landen sie von selbst auf der richtigen Seite.
## Zeichen am Inhalt (body): Meta «seite» = angemeldet · «auf_seite» = liegt gerade auf einer Seite · «immer_offen» = Klappe ohne eigene
## Seite, ihr Inhalt steht offen in der Seite darüber (setzt seiten_inhalt.gd ordnen()) · «anzeige» = sichtbarer Name (sonst «title»).
## Wer etwas am Aufbau rechnet oder umbaut (Stil, Kinder-Modus, is_ancestor_of), ruft vorher heim(); merken() / wieder() zeigen dieselbe Seite danach wieder.

const Pads := preload("res://scripts/pads.gd")
const UI := preload("res://scripts/ui_style.gd")
const T := preload("res://scripts/i18n.gd")
const Inhalt := preload("res://scripts/seiten_inhalt.gd")

var main
var flach := false:                                   # true = alte Klappen am Platz (Suche, Messen in Tests)
	set(v):
		if v == flach:
			return
		if v:
			heim()
		flach = v
		if not v and main != null:                       # zurück zu den Seiten: nichts bleibt am Platz offen
			for b in main.fold_bodies + main.sub_bodies:
				if is_instance_valid(b) and not _schwebt(b):
					if b.has_meta("fold"):
						UI.set_sub_open(b, false)
					else:
						UI.set_open(b, false)

var such := false                                      # die Suche hat «flach» eingeschaltet (main_menues.gd _search)
var knopf: Button                                      # «‹ Zurück»
var titel: Label
var info: Button                                       # ⓘ
var info_text: Label
var _ueb: ScrollContainer
var _blatt: VBoxContainer                              # die Seite: Kopf und darunter je Ebene ein Rollfeld (nur das letzte sichtbar)
var _stapel := []                                      # von aussen nach innen: {b, heim, i, sc}
var _tasten := false                                   # zuletzt Tasten / Controller (dann bekommt die Seite den Fokus), nicht Maus / Finger
var _sprache := -1


func setup(m, outer: Control, uebersicht: ScrollContainer) -> void:
	"""aus main_menues.gd: die Seite neben dem Rollfeld der Übersicht"""
	main = m
	_ueb = uebersicht
	_blatt = VBoxContainer.new()
	_blatt.name = "Seite"
	_blatt.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_blatt.add_theme_constant_override("separation", 8)
	_blatt.visible = false
	outer.add_child(_blatt)
	knopf = Button.new()
	knopf.alignment = HORIZONTAL_ALIGNMENT_LEFT
	knopf.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	knopf.custom_minimum_size = Vector2(110, 40)
	knopf.pressed.connect(func(): zurueck())
	_blatt.add_child(knopf)
	var z := HBoxContainer.new()
	z.add_theme_constant_override("separation", 8)
	_blatt.add_child(z)
	titel = Label.new()
	titel.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	titel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	z.add_child(titel)
	info = Button.new()
	info.flat = true
	info.custom_minimum_size = Vector2(40, 40)
	info.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var ic := UI.group_icon("info")
	info.add_child(ic)
	ic.set_anchors_preset(Control.PRESET_CENTER)         # (Abstände von der Mitte: «position» gälte noch für die Grösse 0)
	ic.offset_left = -10
	ic.offset_top = -10
	ic.offset_right = 10
	ic.offset_bottom = 10
	info.pressed.connect(func(): info_text.visible = not info_text.visible)
	z.add_child(info)
	info_text = UI.small("")
	info_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info_text.visible = false
	_blatt.add_child(info_text)
	stil()


func _process(_dt: float) -> void:
	if T.version != _sprache:
		stil()
	if not _stapel.is_empty():                           # beim ersten Öffnen brechen lange Namen noch schmal um; Godot meldet nicht, dass der Kasten danach kleiner sein darf
		var sc: ScrollContainer = _stapel[-1]["sc"]
		var p: Control = sc.get_child(0, false)
		if p.size.y > p.get_combined_minimum_size().y + 0.5:
			sc.queue_sort()


func anmelden(b: Control) -> void:
	"""jede Karte und jeder Teil (_fold_setup)"""
	if b.has_meta("seite"):
		return
	b.set_meta("seite", self)
	if b.has_meta("paint"):
		b.get_meta("paint").call()


# ---- auf und zurück --------------------------------------------------------------------------------------------------------
func klappe(b: Control, open: bool) -> bool:
	"""von ui_style.gd: true = als Seite erledigt, false = wie früher am Platz klappen"""
	if flach or _schwebt(b):
		return false
	if b.has_meta("immer_offen"):
		(b.get_meta("fold") as Control).visible = true
		b.get_meta("paint").call()
		if open and eltern(b) != null:
			auf(eltern(b))
		return true
	if open:
		auf(b)
		return true
	if not offen(b):
		return false
	while offen(b):
		_ab()
	_zeigen()
	return true


func auf(b: Control) -> void:
	"""den Inhalt als Seite zeigen; liegt er schon unter der offenen Seite, bleibt diese"""
	if b == null or not b.has_meta("seite") or flach or main.kids_on or offen(b):
		return
	var kette := []                                    # von aussen nach innen
	var n := b
	while n != null:
		if not n.has_meta("immer_offen"):
			kette.push_front(n)
		n = eltern(n)
	var fokus := _will_fokus()
	var k := 0
	while k < _stapel.size() and k < kette.size() and _stapel[k]["b"] == kette[k]:
		k += 1
	while _stapel.size() > k:
		_ab()
	for i in range(k, kette.size()):
		_drauf(kette[i])
	_zeigen()
	if fokus and not main.padmap.focus_first(b):
		knopf.grab_focus()


func zurueck() -> bool:
	"""eine Ebene höher; false = schon auf der Übersicht"""
	if _stapel.is_empty():
		return false
	var fokus := _will_fokus()
	var b: Control = _stapel[-1]["b"]
	_ab()
	_zeigen()
	var k := _kopf(b)
	if fokus and k != null and k.is_visible_in_tree():
		k.grab_focus()
		main.padmap._keep_visible.call_deferred(k)
	return true


func heim() -> void:
	"""ganz zurück, alles am alten Platz"""
	if _stapel.is_empty():
		return
	while not _stapel.is_empty():
		_ab()
	_zeigen()


func _drauf(b: Control) -> void:
	var heimat := b.get_parent()
	var e := {"b": b, "heim": heimat, "i": b.get_index()}
	heimat.remove_child(b)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.visible = false
	_blatt.add_child(sc)
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if UI.kacheln:                                       # die Felder liegen dort auf dem Grund
		p.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	else:
		p.add_theme_stylebox_override("panel", UI.box(UI.PANEL2, UI.LINE, 14, 12, 1))
	sc.add_child(p)
	p.add_child(b)
	b.set_meta("auf_seite", true)
	e["sc"] = sc
	_stapel.append(e)
	_offen_zeichnen(b, true)


func _ab() -> void:
	"""die innerste Seite zu: der Inhalt zurück an seinen Platz"""
	var e: Dictionary = _stapel.pop_back()
	var b: Control = e["b"]
	if is_instance_valid(b) and is_instance_valid(e["heim"]):
		b.get_parent().remove_child(b)
		e["heim"].add_child(b)
		e["heim"].move_child(b, e["i"])
		b.remove_meta("auf_seite")
		_offen_zeichnen(b, false)
	e["sc"].visible = false
	e["sc"].queue_free()


func _offen_zeichnen(b: Control, open: bool) -> void:
	if b.has_meta("fold"):
		(b.get_meta("fold") as Control).visible = open
	else:
		b.visible = open
	if b.has_meta("paint"):
		b.get_meta("paint").call()


func _zeigen() -> void:
	var da := not _stapel.is_empty()
	_ueb.visible = not da
	_blatt.visible = da
	info_text.visible = false
	for i in _stapel.size():
		_stapel[i]["sc"].visible = i == _stapel.size() - 1
	_texte()


func _texte() -> void:
	knopf.text = T.t("‹ Zurück")
	if _stapel.is_empty():
		return
	var b: Control = _stapel[-1]["b"]
	titel.text = Inhalt.titel(b)
	info_text.text = Inhalt.info(b)
	info.visible = info_text.text != ""
	info.tooltip_text = info_text.text


# ---- wo sind wir -----------------------------------------------------------------------------------------------------------
func pfad() -> Array:
	"""die Namen der offenen Seiten von aussen nach innen (lange Namen, «title»)"""
	return _stapel.map(func(e): return str(e["b"].get_meta("title", "")))


func rollfeld() -> ScrollContainer:
	"""das gerade sichtbare Rollfeld (Übersicht oder Seite)"""
	return _ueb if _stapel.is_empty() else _stapel[-1]["sc"]


func offen(b: Control) -> bool:
	"""liegt dieser Inhalt gerade auf einer Seite?"""
	return b != null and b.has_meta("auf_seite")


func eltern(b: Control) -> Control:
	"""der Inhalt (Karte oder Teil), in dem dieser Teil steht; null = Karte"""
	if b == null or not b.has_meta("wrap"):
		return null
	var n: Node = (b.get_meta("wrap") as Node).get_parent()
	while n != null:
		if n.has_meta("title") and (n.has_meta("card") or n.has_meta("wrap")):
			return n
		n = n.get_parent()
	return null


func merken() -> Array:
	"""die offenen Seiten, für wieder() nach einem Umbau"""
	return _stapel.map(func(e): return [e["b"], e["sc"].scroll_vertical])


func wieder(p: Array) -> void:
	for e in p:
		if not is_instance_valid(e[0]) or not _zeile(e[0]).visible:
			break
		auf(e[0])
	if p.is_empty() or _stapel.size() != p.size():
		return
	await get_tree().process_frame
	await get_tree().process_frame
	for i in mini(p.size(), _stapel.size()):
		if _stapel[i]["b"] == p[i][0]:
			_stapel[i]["sc"].scroll_vertical = p[i][1]


func pruefen() -> void:
	"""nach _apply_simple: eine Seite, deren Zeile es nicht mehr gibt, geht zu"""
	for i in _stapel.size():
		if not _zeile(_stapel[i]["b"]).visible:
			while _stapel.size() > i:
				_ab()
			_zeigen()
			return


func suche_aus() -> void:
	"""ein Sprung in ein Menü, während im Suchfeld noch etwas steht: das Feld leeren, sonst bliebe die Karte ausgeblendet"""
	if such:
		main.search_in.text = ""
		main._search("")


func _zeile(b: Control) -> Control:
	return b.get_meta("wrap") if b.has_meta("wrap") else b.get_meta("card")


func _kopf(b: Control) -> Control:
	"""der Knopf der Zeile, die diesen Inhalt öffnet"""
	return b.get_meta("wrap").get_child(1) if b.has_meta("wrap") else b.get_meta("card").get_child(0).get_child(0)


func _schwebt(b: Control) -> bool:
	"""die Kamerabilder über der Welt (Bedienfeld zu, H): dort klappt die Karte am Platz"""
	return main.cam_float != null and main.cam_float.is_ancestor_of(b)


# ---- Tasten und Aussehen -----------------------------------------------------------------------------------------------------
func _will_fokus() -> bool:
	"""nur mit Tasten oder Controller: mit der Maus drehten die Pfeiltasten sonst die Ansicht nicht mehr"""
	if main.padmap == null or not main.ui_root.is_visible_in_tree():
		return false
	return main.padmap.menu or (_tasten and _fokus_da())


func _fokus_da() -> bool:
	var f := get_viewport().gui_get_focus_owner()
	return f != null and main.ui_root.is_ancestor_of(f)


func _input(ev: InputEvent) -> void:
	if Pads.fremd(ev):                                     # die SpaceMouse als Controller: gilt nirgends (pads.gd)
		return
	if ev is InputEventMouseButton or ev is InputEventScreenTouch:
		_tasten = false
	elif ev is InputEventKey or ev is InputEventAction or ev is InputEventJoypadButton:
		_tasten = true
	if _stapel.is_empty() or not ev.is_action_pressed("ui_cancel") or main.ui_root == null or not main.ui_root.is_visible_in_tree():
		return
	if (main.handy != null and main.handy.on) or not _fokus_da() or (main.ein_fenster != null and main.ein_fenster.oben() != null):
		return                                             # (Handy: handy.gd _back; ein grosses Fenster darüber geht zuerst zu)
	zurueck()
	get_viewport().set_input_as_handled()


func stil() -> void:
	"""nach einem Wechsel von Stil oder Sprache"""
	_sprache = T.version
	titel.add_theme_font_override("font", UI.ka_font(true) if UI.kacheln else UI.card_font())
	titel.add_theme_font_size_override("font_size", 26 if UI.kacheln else 22)
	titel.add_theme_color_override("font_color", UI.farbe("txt"))
	_texte()
