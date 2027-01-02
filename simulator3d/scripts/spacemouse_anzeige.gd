extends PanelContainer
## SpaceMouse: oben in der Mitte ein kleines Feld mit Symbolen, was die Kappe gerade bewegt (Nr. sim-76). Das Aktive leuchtet, die anderen zeigen,
## was mit MENU, ALT, CTRL oder SHIFT noch geht. Antippen wechselt wie MENU kurz; als Figur wechselt es von selbst (gehen, umschauen).
## Test: werkzeuge/spacemouse_test.gd _anzeige().

const T = preload("res://scripts/i18n.gd")
const Symbole = preload("res://scripts/symbole.gd")
const FARBE := Color("#7a4fc9")          # die Gruppe «Umschalten» (spacemouse_bild.gd)
const ART := {"ansicht": ["eye", "Ansicht"], "fahren": ["car", "Fahren"], "nur_kopf": ["camera", "Kopf und Stange"], "blick": ["camera", "Blick und Arm"],
	"koerper": ["robot", "Körper"], "gehen": ["person", "Gehen, lenken"], "umschauen": ["eye", "Umschauen"]}

var sm                                   # spacemouse.gd
var aktiv_jetzt := ""
var _reihe: HBoxContainer
var _stand := ""


func _ready() -> void:
	add_to_group("ruhe_bleibt")
	set_meta("waechter_aus", true)
	set_meta("nur_fenster", true)                             # nicht im Bild der Live-Seite von MoveEye (padview.gd rein())
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.07, 0.09, 0.72)
	sb.set_corner_radius_all(20)
	sb.set_content_margin_all(5)
	add_theme_stylebox_override("panel", sb)
	_reihe = HBoxContainer.new()
	_reihe.add_theme_constant_override("separation", 4)
	_reihe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_reihe)


func liste() -> Array:
	"""was die Kappe hier bewegen kann, in fester Reihenfolge; [] = keine Anzeige"""
	if sm.spiel.rolle() != "":
		return ["gehen", "umschauen"]
	if sm.spiel.aktiv() or not sm.frei():
		return []
	var l = sm.labor()
	var o := []
	if sm.main.sm_kopf_an and (l != null or sm.main.mover_on or sm.hoehlen_roboter() != null):
		o.append("fahren")
	if sm.main.sm_ansicht_an or l != null:
		o.append("ansicht")
	if sm.main.sm_kopf_an:
		if l == null:
			if sm.hoehlen_roboter() == null:
				o.append("nur_kopf")
		else:
			if l.pro():
				o.append("blick")
			if not l.fahrzeug():
				o.append("koerper")
	return o


func jetzt() -> String:
	if sm.spiel.rolle() != "":
		return "umschauen" if sm.spiel.teil == "drehen" else "gehen"
	return sm.stick()


func auffrischen(an: bool) -> void:
	"""jedes Bild von spacemouse.gd; neu gebaut nur bei Änderungen"""
	var li := liste() if an else []
	var l = sm.labor()
	if l != null and not (l._w["area"] as Control).is_visible_in_tree():
		li = []                                                # Labor am Handy: das Bedienfeld füllt den Bildschirm
	if visible != not li.is_empty():
		visible = not li.is_empty()
	if li.is_empty():
		_stand = ""
		return
	aktiv_jetzt = jetzt()
	var s := "%s|%s|%d" % [li, aktiv_jetzt, T.version]
	if s != _stand:
		_stand = s
		_bauen(li)
	mouse_filter = Control.MOUSE_FILTER_IGNORE if sm.spiel.rolle() != "" else Control.MOUSE_FILTER_STOP
	var vw: float = get_viewport().get_visible_rect().size.x
	if l == null and sm.main.ui_root != null and sm.main.ui_root.is_visible_in_tree() and vw - sm.main.ui_root.size.x > 480.0:
		vw -= sm.main.ui_root.size.x                             # Mitte der Ansicht, neben dem Bedienfeld
	elif l != null and vw > 700.0:
		var a: Rect2 = (l._w["area"] as Control).get_global_rect()
		vw = a.position.x * 2.0 + a.size.x
	var p := Vector2((vw - size.x) * 0.5, 58.0 if sm.spiel.rolle() != "" else 10.0)      # (als Figur unter dem Kompass)
	var ex = sm.main.explore
	if l == null and ex != null and ex.is_visible_in_tree() and ex.modulate.a > 0.05 and ex.get_global_rect().grow(6).intersects(Rect2(p, size)):
		var r: Rect2 = ex.get_global_rect()                      # Leiste von «Frei erkunden» offen: links daneben, sonst rechts, sonst darunter
		if r.position.x - size.x - 12.0 > 250.0:
			p = Vector2(r.position.x - size.x - 12.0, r.position.y)
		elif r.end.x + 12.0 + size.x < vw - 120.0:
			p = Vector2(r.end.x + 12.0, r.position.y)
		else:
			p.y = r.end.y + 100.0                                # (dazwischen: «Nicht im Bild» und Kompass)
	position = p


func _bauen(li: Array) -> void:
	for c in _reihe.get_children():
		_reihe.remove_child(c)
		c.queue_free()
	for k in li:
		var an: bool = k == aktiv_jetzt
		var f := PanelContainer.new()
		var sb := StyleBoxFlat.new()
		sb.bg_color = FARBE if an else Color(1, 1, 1, 0.06)
		sb.set_corner_radius_all(16)
		sb.content_margin_left = 9
		sb.content_margin_right = 9
		sb.content_margin_top = 5
		sb.content_margin_bottom = 5
		if an:
			sb.set_border_width_all(1)
			sb.border_color = FARBE.lightened(0.5)
		f.add_theme_stylebox_override("panel", sb)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.name = str(k)
		var h := HBoxContainer.new()
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_theme_constant_override("separation", 6)
		var b := TextureRect.new()
		b.texture = Symbole.tex(ART[k][0], 22, Color.WHITE if an else Color(0.62, 0.68, 0.75))
		b.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(b)
		if an:                                                    # nur das Aktive hat auch seinen Namen
			var t := Label.new()
			t.text = T.t(ART[k][1])
			t.add_theme_color_override("font_color", Color.WHITE)
			t.add_theme_font_size_override("font_size", 14)
			t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			h.add_child(t)
		f.add_child(h)
		_reihe.add_child(f)
	reset_size()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		sm.wechseln()
