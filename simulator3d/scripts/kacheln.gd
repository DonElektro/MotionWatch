extends RefCounted
## Stil «Kacheln» (Nr. sim-34, wie MoveEye ab 5.35.0, dort KA_CSS): der Umbau der Menüs – Farben und Kästen stehen in ui_style.gd (KA),
## stil_apple.gd färbt um; hier werden die Felder in Spalten gesetzt und wieder zurück, ohne Neustart und in alle Richtungen.
##   an(root)    Felder (Meta «k_feld») nebeneinander in ein Gitter, Tippflächen mindestens 44 px, Schriften der Felder
##   aus(root)   genau zurück: gleiche Eltern, gleiche Reihenfolge, gleiche Werte (Meta «k_alt»)
##   bloecke()   die Karten des Bedienfelds als Blöcke (wie MoveEye › Einstellungen)
## Umgebaut (Teil A): Bedienfeld mit allen Einstellungs-Karten, «Mehr» (PC und Handy), «Spielen». Alle anderen Menüs sehen vorläufig
## aus wie «Liste», in den Farben von «Kacheln».

const UI = preload("res://scripts/ui_style.gd")
const Feld = preload("res://scripts/kachel_feld.gd")
const Gitter = preload("res://scripts/kachel_gitter.gd")
const TIPP := 44.0
const BLOCK := ["Szene", "Kamerabild", "Spiel", "System", "Tasten", "Mehr"]   # a new block starts before these cards


static func merk(o: Object, prop: String, wert) -> void:
	"""set a value and remember the old one (aus() brings it back)"""
	var alt: Dictionary = o.get_meta("k_alt", {})
	if not alt.has(prop):
		alt[prop] = o.get(prop)
		o.set_meta("k_alt", alt)
	o.set(prop, wert)


static func zurueck(o: Object) -> void:
	if not o.has_meta("k_alt"):
		return
	var alt: Dictionary = o.get_meta("k_alt")
	for p in alt:
		o.set(p, alt[p])
	o.remove_meta("k_alt")


static func feld(c: BoxContainer, art: String) -> void:
	"""a box becomes a field (does nothing outside of «Kacheln»); call it while building"""
	c.set_script(Feld)
	feld_teil(c, art)


static func feld_teil(c: BoxContainer, art: String) -> void:
	"""the same for a box that already is a field (kacheln_fenster.gd, kachel_knopf.gd)"""
	c.art = art
	if art == "schalter":
		c.set_meta("k_feld", true)
		var s: BaseButton = c.schalter()
		s.draw.connect(c.stand)
	elif art in ["kachel", "kurz"]:
		c.get_parent().set_meta("k_feld", true)
		c.get_parent().set_meta("k_innen", c)


static func alle(root: Node) -> Array:
	var out := []
	var st: Array = [root]
	while not st.is_empty():
		var n: Node = st.pop_back()
		out.append(n)
		var ch := n.get_children()
		ch.reverse()
		st.append_array(ch)
	return out


static func an(root: Node) -> void:
	var ns := alle(root)
	var eltern := []
	for n in ns:
		if n.has_meta("k_feld") and not (n.get_parent() is Gitter) and not (n.get_parent() in eltern):
			eltern.append(n.get_parent())
	for p in eltern:
		_gitter(p)
	for n in ns:
		if n is Feld:
			_feld_an(n)
	masse(root)


static func _gitter(p: Node) -> void:
	"""every run of fields in this box goes into one grid, at its place"""
	if p is GridContainer:
		merk(p, "columns", 1)
	var g: Gitter = null
	for c in p.get_children():
		if not c.has_meta("k_feld"):
			g = null
			continue
		if g == null:
			g = Gitter.new()
			g.schmal = int(p.get_meta("k_spalten", 2))
			g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			g.mouse_filter = Control.MOUSE_FILTER_PASS
			var at: int = c.get_index()
			p.add_child(g)
			p.move_child(g, at)
		p.remove_child(c)
		g.add_child(c)
		g.aufnehmen(c)
	for c in p.get_children():
		if c is Gitter:
			c._zeigen()


static func _feld_an(f: BoxContainer) -> void:
	if f.art in ["kachel", "kurz"]:
		for k in [["offset_left", 0.0], ["offset_right", 0.0], ["offset_top", 0.0], ["offset_bottom", 0.0]]:
			merk(f, k[0], k[1])
		var ls: Array = alle(f).filter(func(n): return n is Label and not n.has_meta("chev_hook"))
		for i in ls.size():
			var l: Label = ls[i]
			var klein: bool = f.art == "kurz"
			merk(l, "autowrap_mode", TextServer.AUTOWRAP_WORD_SMART)
			merk(l, "clip_text", false)
			merk(l, "horizontal_alignment", HORIZONTAL_ALIGNMENT_LEFT)
			merk(l, "custom_minimum_size", Vector2.ZERO)
			merk(l, "theme_override_font_sizes/font_size", (14 if klein else 17) if i == 0 else (12 if klein else 13))
			merk(l, "theme_override_fonts/font", UI.ka_font(i == 0))
			if i > 0:
				merk(l, "max_lines_visible", 2)
				merk(l, "text_overrun_behavior", TextServer.OVERRUN_NO_TRIMMING)   # (with trimming a label asks for no height)
	else:
		for l in alle(f):
			if l is Label:
				merk(l, "theme_override_colors/font_color", UI.ka("txt"))
				merk(l, "theme_override_fonts/font", UI.ka_font(f.art == "schalter"))
				merk(l, "theme_override_font_sizes/font_size", 15)
				if f.art == "schalter":
					merk(l, "mouse_filter", Control.MOUSE_FILTER_PASS)
		merk(f, "custom_minimum_size", f.custom_minimum_size)
	f.queue_sort()
	f.queue_redraw()


static func masse(root: Node) -> void:
	"""everything one can tap is at least 44 × 44 (a switch in a field: the whole field is the target)"""
	for n in alle(root):
		if n is HSlider or n is LineEdit:
			merk(n, "custom_minimum_size", Vector2(n.custom_minimum_size.x, maxf(n.custom_minimum_size.y, TIPP)))
		elif n is BaseButton and not (n.get_parent() is Feld and n is CheckButton):
			merk(n, "custom_minimum_size", Vector2(maxf(n.custom_minimum_size.x, TIPP), maxf(n.custom_minimum_size.y, TIPP)))
		elif n is ScrollContainer:
			ruhig(n)


static func ruhig(sc: ScrollContainer) -> void:
	"""a list whose bar comes and goes without end: without the bar the tiles are wider, their names larger, the list too high, the bar comes, the
	names smaller, the bar goes … all in one frame (the program stood still). After a few changes the bar stays"""
	if sc.has_meta("k_ruhig"):
		return
	sc.set_meta("k_ruhig", [0, 0])                       # changes, since which frame
	sc.get_v_scroll_bar().visibility_changed.connect(_balken_wechsel.bind(sc))


static func _balken_wechsel(sc: ScrollContainer) -> void:
	if not UI.kacheln or sc.vertical_scroll_mode != ScrollContainer.SCROLL_MODE_AUTO or not sc.is_visible_in_tree():
		return
	var z: Array = sc.get_meta("k_ruhig")
	if Engine.get_process_frames() - z[1] > 30:
		z[0] = 0
		z[1] = Engine.get_process_frames()
	z[0] += 1
	if z[0] > 8:
		merk(sc, "vertical_scroll_mode", ScrollContainer.SCROLL_MODE_SHOW_ALWAYS)


static func aus(root: Node) -> void:
	for n in alle(root):
		if n is Gitter:
			var p: Node = n.get_parent()
			var at: int = n.get_index()
			for c in n.get_children():
				n.loslassen(c)
				n.remove_child(c)
				c.remove_meta("k_breit")
				p.add_child(c)
				p.move_child(c, at)
				at += 1
			p.remove_child(n)
			n.queue_free()
	for n in alle(root):
		zurueck(n)
		if n is Feld:
			n._gefaerbt = false
			n.queue_sort()
			n.queue_redraw()


# ---- the panel ------------------------------------------------------------------------------------------------------------------
static func bedienfeld(main, on: bool) -> void:
	"""the whole panel (settings, «Mehr», quick tiles); after stil_apple.gd and the paints of the cards"""
	if main.ui_root == null or main.ui_box == null:
		return
	aus(main.ui_root)
	if not on:
		load("res://scripts/kacheln_teile.gd").aus(main)       # (Nr. sim-35: Vorlagen, Gegenstände, Karte, Aufstellen, Prüfstand, Assistent)
	if on:
		load("res://scripts/kacheln_teile.gd").an(main)
		merk(main.ui_box, "theme_override_constants/separation", 0)
		for b in main.fold_bodies + main.sub_bodies:
			if is_instance_valid(b):
				merk(b, "theme_override_constants/separation", 10)
		an(main.ui_root)
		if main.quick != null and main.quick.has_method("kacheln"):
			main.quick.kacheln()
		if main.kopf != null:
			main.kopf.kacheln()
	if not main.ui_box.has_meta("k_hook"):
		main.ui_box.set_meta("k_hook", true)
		main.ui_box.pre_sort_children.connect(func(): if UI.kacheln: bloecke(main))
	main.ui_box.queue_sort()


static func bloecke(main) -> void:
	"""closed cards one below the other are one block, only its corners are round; an open card stands alone"""
	var karten := {}
	for b in main.fold_bodies:
		if is_instance_valid(b) and b.has_meta("k_block"):
			karten[b.get_meta("card")] = b
	var vor: Control = null                                  # the closed card right above (same block)
	for c in main.ui_box.get_children():
		if not (c is Control) or not c.visible:
			continue
		if not karten.has(c):
			vor = null
			continue
		var b: Control = karten[c]
		var neu: bool = vor == null or b.visible or str(b.get_meta("title", "")) in BLOCK
		if vor != null:
			karten[vor].get_meta("k_block").call(null, neu)
		b.get_meta("k_block").call(neu, true)
		vor = null if b.visible else c
