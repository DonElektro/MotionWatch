extends Node
## «Ruhiger Bildschirm» beim Frei erkunden (Fragebogen des Besitzers 22.11.2026, Frage 8): solange man als Figur erkundet, sind
## alle Fenster und Leisten weg, die man dafür nicht braucht (Menüs, Statusfelder, Kamerabilder, Entwickler-Anzeigen, die
## Handy-Leiste …). Es bleiben: die Steuerung der Figur (grüner Stick, Knöpfe am Rand mit der Haltung), der Knopf «Camp» und
## klein oben rechts «☰ Menü» - damit kommt alles zurück (nochmals = wieder ruhig). Beim Verlassen ist alles wie vorher.
## NICHTS wird entfernt: die Knoten werden nur unsichtbar gemacht und genau so wieder gezeigt, wie sie waren (auch was
## während des Erkundens erscheinen wollte, kommt danach). PC, Handy und iPad gleich. Ein Kind von explore_person.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

var person
var main
var an := false                      # the screen is quiet now
var menu_zeigen := false             # «☰ Menü»: everything back for a moment (until tapped again or exploring ends)
var _weg := {}                       # instance id -> [WeakRef, visible before]
var _frei := []                      # 29.11.2026: what the player opened himself while it is quiet (map, overview map, panel) - stays
var _map_last := false
var _scan_t := -100.0
var _layer: CanvasLayer
var knopf: Button


func _ready() -> void:
	process_priority = 99                                             # after the others have shown their things
	_layer = CanvasLayer.new()
	_layer.layer = 9
	add_child(_layer)
	knopf = Button.new()
	knopf.name = "ruhe_menu"
	knopf.focus_mode = Control.FOCUS_NONE
	knopf.custom_minimum_size = Vector2(48, 44)
	knopf.add_theme_font_size_override("font_size", 15)
	knopf.pressed.connect(func():
		if _gamen():
			person.pause.zeigen(true)
		else:
			set_menu(not menu_zeigen))
	pille(knopf)
	knopf.visible = false
	_layer.add_child(knopf)


func _soll() -> bool:
	return person != null and person.ok() and bool(person.active) and person.ex != null and bool(person.ex.on)


func _gamen() -> bool:
	"""Nr. sim-62: beim Gamen ist der Knopf oben rechts «II» und öffnet die Pause (erkunden_pause.gd)"""
	return person != null and person.get("pause") != null and person.pause.an()


func set_menu(v: bool) -> void:
	"""«☰ Menü»: v = true shows everything again (the menus work as always), false = quiet again"""
	if _gamen() and main.gamen.versteckt() == v:
		main.gamen.fenster_zeigen(v)                                  # («Fenster zeigen»: eine Stelle weiss es, gamen.gd)
	menu_zeigen = v
	if v and an:
		aus()
		main.show_panel(true)
	elif not v and _soll():
		main.show_panel(false)
		ein()


func _erlaubt(n: Node) -> bool:
	"""what stays: the figure's own controls (explore with the figure, its children), the green stick, this button"""
	for g in n.get_tree().get_nodes_in_group("ruhe_bleibt"):         # 29.11.2026: e.g. the HUD of «Das Hospiz» (horror_spiel.gd)
		if g == n or (g as Node).is_ancestor_of(n):
			return true
	for a in [main.get("rover_pad"), _layer, person, person.get("camp")]:
		if a != null and is_instance_valid(a) and (a == n or (a as Node).is_ancestor_of(n)):
			return true
	var ex = main.get("explore")
	if ex != null and is_instance_valid(ex) and n == ex:
		return true
	return _ist_frei(n)


func _ist_frei(n: Node) -> bool:
	for w in _frei:
		var f = (w as WeakRef).get_ref()
		if f != null and is_instance_valid(f) and (f == n or (f as Node).is_ancestor_of(n)):
			return true
	return false


func _haelt_frei(n: Node) -> bool:
	for w in _frei:
		var f = (w as WeakRef).get_ref()
		if f != null and is_instance_valid(f) and n.is_ancestor_of(f):
			return true
	return false


static func versteckt(m, n: Node) -> bool:
	"""29.11.2026 (Flackern): does the quiet screen hide n just now? Panels that show themselves every frame (toolbar.gd,
	the frames of fenster.gd) ask this instead of fighting it - one place decides, nothing flips on and off"""
	var ex = m.get("explore") if m != null else null
	var p = ex.get("person") if ex != null and is_instance_valid(ex) else null
	var r = p.get("ruhe") if p != null and is_instance_valid(p) else null
	if r == null or not is_instance_valid(r) or not bool(r.an) or bool(r.menu_zeigen):
		return false
	return (r._weg as Dictionary).has(n.get_instance_id())


func _freigeben(n) -> void:
	"""the player opened n himself: it stays (and what holds it); not hidden again until exploring ends"""
	if n == null or not is_instance_valid(n):
		return
	var p: Node = (n as Node).get_parent()
	while p != null and p != main:                                    # inside a window of fenster.gd: the whole window stays
		if p.get("mgr") != null and p.get("content") != null:
			n = p
		p = p.get_parent()
	if _ist_frei(n):
		return
	_frei.append(weakref(n))
	var g = n.get("group")                                            # a window shown as a tab: its frame with the tabs stays too
	if g is Node and is_instance_valid(g) and g != n:
		_freigeben(g)
	for id in _weg.keys():
		var x = (_weg[id][0] as WeakRef).get_ref()
		if x != null and is_instance_valid(x) and (_ist_frei(x) or _haelt_frei(x)):
			_weg.erase(id)
			x.visible = true


func _benutzer() -> void:
	"""what the player opens himself while it is quiet (K map, M overview map, H panel): shown, not hidden every 0.25 s"""
	var k = main.get("karte")
	if k is CanvasItem and (k as CanvasItem).visible:
		_freigeben(k)
	var mo := bool(main.get("map_on"))
	if mo != _map_last:                                               # M (or the dock): the player wants the overview map
		var mm = main.get("minimap")
		if not mo and mm is Node and not _ist_frei(mm) and main.has_method("set_map"):
			main.set_map(true)                                        # it was hidden by the quiet screen: M shows it (not off)
			mo = true
		_map_last = mo
		if mo:
			var fe = main.get("fenster")
			if fe != null and is_instance_valid(fe) and fe.get("tab_host") != null:
				fe.tab_active = "map"                                 # (the side window with tabs shows the map, not the compass)
			_freigeben(mm)
	var ui = main.get("ui_root")
	if ui is CanvasItem and (ui as CanvasItem).visible:
		_freigeben(ui)


func _haelt_erlaubtes(n: Node) -> bool:
	"""n holds something that stays (the frame of the green stick, the layer of «Erkunden»): not hidden as a whole"""
	var stick = main.get("rover_pad") if not person.leisten_aus("stick_bild") else null   # (beim Gamen am PC: auch sein Fenster weg)
	for a in [stick, main.get("explore"), _layer, person]:
		if a != null and is_instance_valid(a) and n.is_ancestor_of(a):
			return true
	return _haelt_frei(n)


func _ist_bild(c: Control) -> bool:
	"""full screen and click-through: a picture effect (lens, fade, night) or a holder of other things - not a panel itself"""
	var s: Vector2 = c.get_viewport_rect().size
	return c.mouse_filter == Control.MOUSE_FILTER_IGNORE and c.size.x >= s.x * 0.9 and c.size.y >= s.y * 0.9


func kandidaten() -> Array:
	"""the visible panels: the top Controls of every CanvasLayer and of main, windows - without the allowed ones"""
	var out := []
	var wurzeln := [main]
	var tree := get_tree()
	if tree != null and tree.root != null:
		for c in tree.root.get_children():
			if c != main:
				wurzeln.append(c)
	var stapel := []
	for w in wurzeln:
		stapel.append([w, 0])
	while not stapel.is_empty():
		var e: Array = stapel.pop_back()
		var n: Node = e[0]
		var tief: int = e[1]
		if _erlaubt(n) and n != main:
			continue
		if n != main and _haelt_erlaubtes(n):
			if n.get("mgr") != null and n.get("content") != null:
				continue                                              # a window of fenster.gd round the stick: stays whole (29.11.2026:
				                                                      # its title bar was hidden and shown again every frame)
			if tief < 6:                                              # (e.g. the window frame round the green stick): look inside
				for k in n.get_children():
					stapel.append([k, tief + 1])
			continue
		if n is Window and n != tree.root:
			if (n as Window).visible:
				out.append(n)
			continue
		if n is Control and n != main:
			var c := n as Control
			if c.visible and _ist_bild(c):
				if tief < 6:                                          # a full-screen holder (no buttons of its own): look inside
					for k in c.get_children():
						stapel.append([k, tief + 1])
			elif c.visible:
				out.append(c)
			continue                                                  # (its children go with it)
		if tief < 4:
			for k in n.get_children():
				stapel.append([k, tief + 1])
	# inside «Erkunden» itself: the long help text at the top and the invitation (the buttons of the figure stay)
	var ex = main.get("explore")
	if ex != null and is_instance_valid(ex):
		for nm in ["_info", "invite"]:
			var x = ex.get(nm)
			if x is Control and is_instance_valid(x) and (x as Control).visible and not _ist_frei(x):   # opened by the player: stays
				out.append(x)
	return out


func ein() -> void:
	an = true
	_frei = []
	_map_last = bool(main.get("map_on"))
	_verstecken()


func _verstecken() -> void:
	_benutzer()
	for c in kandidaten():
		var id: int = (c as Object).get_instance_id()
		if not _weg.has(id):
			_weg[id] = [weakref(c), true]
		c.visible = false
	for id in _weg:                                                   # wanted to show meanwhile: hidden again, shown afterwards
		var n = (_weg[id][0] as WeakRef).get_ref()
		if n != null and n.visible and not _ist_frei(n) and not _haelt_frei(n):
			_weg[id][1] = true
			n.visible = false


func aus() -> void:
	"""everything back exactly as it was"""
	for id in _weg:
		var n = (_weg[id][0] as WeakRef).get_ref()
		if n != null and is_instance_valid(n):
			n.visible = bool(_weg[id][1])
	_weg = {}
	_frei = []
	an = false


func spalte() -> Vector2:
	"""narrow screen with the edge buttons (erkunden_touch.gd): where the column ends at the top, else (-1, -1)"""
	var t = person.get("touch") if person != null else null
	var vs: Vector2 = knopf.get_viewport_rect().size
	if vs.x >= 600.0 or t == null or not t.visible or not (t.knoepfe as Dictionary).has("rucksack"):
		return Vector2(-1, -1)
	var b: Control = t.knoepfe["rucksack"]
	return Vector2(b.position.x, b.position.y - 6.0)


func knopf_unten() -> float:
	"""where the «Camp» button may begin (below this one)"""
	return knopf.position.y + knopf.get_combined_minimum_size().y if knopf.visible else 4.0


func _process(_dt: float) -> void:
	if person == null or main == null:
		return
	var s := _soll()
	var ga := _gamen()
	knopf.visible = (s or ga) and not person.ruhig() and not (ga and person.pause.offen())
	if ga:
		knopf.text = "II"
		knopf.tooltip_text = T.t("Pause (Esc)")
		knopf.size = knopf.get_combined_minimum_size()
		knopf.position = Vector2(knopf.get_viewport_rect().size.x - knopf.size.x - 8.0, 8.0)
		if s and menu_zeigen == main.gamen.versteckt():
			set_menu(not menu_zeigen)                                 # «Fenster zeigen» in der Pause ein- oder ausgeschaltet
	if not s:
		if an:
			aus()
		menu_zeigen = false
		return
	if not ga:
		_knopf_menue()
	if menu_zeigen:
		return
	if not an:
		ein()
	elif main.now() - _scan_t > 0.25:
		_scan_t = main.now()
		_verstecken()


func _knopf_menue() -> void:
	"""«☰ Menü» / «☰ Ruhig»: Text und Platz"""
	knopf.text = "☰ " + (T.t("Ruhig") if menu_zeigen else T.t("Menü"))
	knopf.tooltip_text = T.t("Alle Fenster und Menüs wieder zeigen / wieder ausblenden")
	var vs: Vector2 = knopf.get_viewport_rect().size
	knopf.size = knopf.get_combined_minimum_size()
	var sp := spalte()
	if sp.x >= 0.0:                                                   # phone: in the column of the edge buttons, above «Camp»
		knopf.position = Vector2(sp.x, sp.y - 2.0 * (knopf.size.y + 8.0))
	elif vs.x < 600.0:                                                # narrow without touch buttons: below the bar of «Erkunden»
		var ex = main.get("explore")
		var unten: float = (ex as Control).get_global_rect().end.y + 52.0 if ex is Control else 160.0
		knopf.position = Vector2(vs.x - knopf.size.x - 8.0, unten)
	else:
		knopf.position = Vector2(vs.x - knopf.size.x - 8.0, 8.0)


func info() -> Dictionary:
	var namen := []
	for id in _weg:
		var n = (_weg[id][0] as WeakRef).get_ref()
		if n != null:
			namen.append(str(n.name))
	var frei := []
	for w in _frei:
		var f = (w as WeakRef).get_ref()
		if f != null:
			frei.append(str(f.name))
	return {"an": an, "menu": menu_zeigen, "versteckt": namen.size(), "namen": namen, "knopf": knopf.visible, "frei": frei}


static func pille(b: Button) -> void:
	"""a pill like the round edge buttons of erkunden_touch.gd: dark, light ring (blue while pressed)"""
	var ring := Color(0.9, 0.93, 0.96, 0.95)
	b.add_theme_stylebox_override("normal", UI.box(Color(0.05, 0.07, 0.09, 0.62), ring, 26, 12, 3))
	b.add_theme_stylebox_override("hover", UI.box(Color(0.05, 0.07, 0.09, 0.75), ring, 26, 12, 3))
	b.add_theme_stylebox_override("pressed", UI.box(Color(0.05, 0.07, 0.09, 0.85), Color(0.35, 0.75, 1.0), 26, 12, 3))
	b.add_theme_color_override("font_color", Color(0.95, 0.97, 1.0))
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	b.add_theme_constant_override("outline_size", 4)
