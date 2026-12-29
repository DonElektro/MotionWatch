extends Control
## Nr. sim-62: «Karte» in der Pause: die Übersichtskarte gross, mit dem eigenen Ort (weisser Pfeil) und dem Ziel (gelb).
## Geheimnisse verrät sie nicht: keine Funde, keine Tiere, keine Personen, kein geheimer Pfad, keine Orte unter dem Schleier; ein Ziel, das ausserhalb der Karte liegt, fehlt.
##   lage(main, art)   {"ort": Vector3, "blick": Vector2, "ziel": Vector3 oder null} oder {"grund": warum es hier keine Karte gibt}
## Ziehen = verschieben, Rad oder − / + = näher und weiter, der Knopf mit dem Kreis = zurück zu mir. minimap.gd zeichnet die kleine Karte.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const K6G = preload("res://scripts/kit_k6_gelaende.gd")
const LO := -1024.0                     # bergtal.gd: der Rand der Karte im Tal
const TIEF := 3.0                       # m unter dem Boden = in einer Höhle

var main
var l := {}
var mitte := Vector2.ZERO               # Welt x, z
var span := 600.0                       # Meter über die kürzere Seite
var _zieht := false


# ---- wo bin ich, wohin geht es -----------------------------------------------------------------------------------------------------------
static func lage(main, art: String) -> Dictionary:
	var ort = null
	var blick := Vector2.ZERO
	var ziel = null
	match art:
		"kit":
			var k = main.get("kit")
			if k != null and k.running and k.figur != null and k.figur.ok():
				ort = k.figur.pos()
				blick = _blick(k.figur.a)
				ziel = k.ziel_welt()
		"maggie":
			var m = main.get("maggie")
			if m != null and m.spieler() != null:
				ort = m.spieler_pos()
				blick = _blick(m.spieler())
				var g: Array = m._next_goal()
				ziel = g[0] if not g.is_empty() else null
		"horror":
			var h = main.get("horror")
			var ex = main.get("explore")
			if h != null and ex != null and ex.on and ex.person_on() and str(h.wege.modus) in ["", "spur"]:
				ort = ex.person.figur.pos()
				blick = _blick(ex.person.actor)
				if h.wege.modus == "spur" and h._hut != null and is_instance_valid(h._hut):
					ziel = h._hut.global_position
			elif h != null and h.running:
				return {"grund": T.t("In der Hütte gibt es keine Karte.")}
		"erkunden":
			var e = main.get("explore")
			if e != null and e.on and e.person_on():
				ort = e.person.figur.pos()
				blick = _blick(e.person.actor)
				ziel = e.person.sachen.ziel if e.person.sachen != null else null
		"runde":
			var g = main.get("game")
			var ich = g.local_player() if g != null else null
			if ich != null and is_instance_valid(ich.get("actor")):
				ort = ich["actor"].global_position
				blick = _blick(ich["actor"])
				ziel = g.goal
			elif main.get("rig") != null and main.localplay != null and main.localplay.active:
				ort = main.rig.global_position                        # der Wächter ist MoveEye selbst
				ziel = g.goal
	if not (ort is Vector3):
		return {"grund": T.t("Hier gibt es keine Karte.")}
	var grund := _grund(main, ort)
	if grund != "":
		return {"grund": grund}
	if ziel is Vector3 and not _auf_karte(main, ziel):
		ziel = null
	return {"ort": ort, "blick": blick, "ziel": ziel if ziel is Vector3 else null}


static func _blick(a) -> Vector2:
	var y = a.get("heading") if a != null else null
	return Vector2(-sin(float(y)), -cos(float(y))) if y != null else Vector2.ZERO


static func _grund(main, ort: Vector3) -> String:
	var d: Dictionary = main.scenes.data
	if not d.has("map_img"):
		return ""
	if str(d.get("orientation", "leicht")) == "schwer":
		return T.t("«Orientierung» steht auf schwer: ohne Karte.")
	if not _auf_karte(main, ort):
		return T.t("Für diesen Ort gibt es keine Karte.")
	if main.ground_y(ort.x, ort.z) - ort.y > TIEF:
		return T.t("Unter der Erde hilft keine Karte.")
	return ""


static func _tal(main, p: Vector3) -> Vector2:
	"""ein Punkt der Welt in den Koordinaten des Tals (m)"""
	var mi: Array = main.scenes.data["map_img"]
	var o: Vector3 = mi[1]
	var ax := Vector2(mi[2].x - o.x, mi[2].z - o.z)
	var ay := Vector2(mi[3].x - o.x, mi[3].z - o.z)
	var q := Vector2(p.x - o.x, p.z - o.z)
	return Vector2(LO + q.dot(ax) / ax.length_squared() * -2.0 * LO, LO + q.dot(ay) / ay.length_squared() * -2.0 * LO)


static func _auf_karte(main, p: Vector3) -> bool:
	if not main.scenes.data.has("map_img"):
		return true
	var t := _tal(main, p)
	return absf(t.x) <= -LO and absf(t.y) <= -LO and not K6G.im_tal(t.x, t.y)


# ---- das Feld ------------------------------------------------------------------------------------------------------------------------------
func _ready() -> void:
	clip_contents = true
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	custom_minimum_size = Vector2(0, 240)
	set_meta("k_lassen", true)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	v.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN
	v.offset_right = -8
	v.offset_bottom = -8
	add_child(v)
	for e in [["naeher", "+", "Näher", func(): zoom(0.7)], ["weiter_weg", "−", "Weiter weg", func(): zoom(1.0 / 0.7)], ["zu_mir", "◎", "Zu mir", zu_mir]]:
		var b := Button.new()
		b.name = e[0]
		b.text = e[1] if e[0] != "zu_mir" else ""
		b.tooltip_text = T.t(str(e[2]))
		b.custom_minimum_size = Vector2(44, 44)
		b.add_theme_font_size_override("font_size", 22)
		b.add_theme_stylebox_override("normal", UI.box(Color(UI.BG, 0.85), UI.LINE, 12))
		b.pressed.connect(e[3])
		if e[0] == "zu_mir":
			b.draw.connect(func():
				b.draw_arc(b.size * 0.5, 8.0, 0.0, TAU, 24, UI.farbe("txt"), 2.0, true)
				b.draw_circle(b.size * 0.5, 3.0, UI.farbe("txt")))
		v.add_child(b)


func setzen(neu: Dictionary) -> void:
	l = neu
	zu_mir()


func zu_mir() -> void:
	"""ich in der Mitte, das Ziel noch im Bild"""
	if not l.get("ort") is Vector3:
		return
	mitte = Vector2(l["ort"].x, l["ort"].z)
	var w := 500.0 if main.scenes.data.has("map_img") else 60.0
	if l.get("ziel") is Vector3:
		w = maxf(w, mitte.distance_to(Vector2(l["ziel"].x, l["ziel"].z)) * 2.4)
	span = clampf(w, 30.0, 2600.0)
	queue_redraw()


func zoom(f: float) -> void:
	span = clampf(span * f, 30.0, 2600.0)
	queue_redraw()


func k() -> float:
	return minf(size.x, size.y) / span


func w2m(x: float, z: float) -> Vector2:
	return size * 0.5 + (Vector2(x, z) - mitte) * k()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			_zieht = ev.pressed
			accept_event()
		elif ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom(0.8 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 1.25)
			accept_event()
	elif ev is InputEventMouseMotion and _zieht:
		mitte -= ev.relative / k()
		queue_redraw()
		accept_event()


# ---- zeichnen ------------------------------------------------------------------------------------------------------------------------------
func _draw() -> void:
	var feld := Rect2(Vector2.ZERO, size)
	draw_rect(feld, Color(0.2, 0.27, 0.2))
	if not l.get("ort") is Vector3:
		return
	var d: Dictionary = main.scenes.data
	if d.has("map_img"):
		_bild(d["map_img"], Color.WHITE)
		_linien()
		if d.has("map_fog"):
			_bild(d["map_fog"], Color.WHITE)
		_orte(d, feld)
	else:
		_hindernisse(feld)
	if l.get("ziel") is Vector3:
		var z := w2m(l["ziel"].x, l["ziel"].z)
		var am := z.clamp(Vector2(16, 16), size - Vector2(16, 16))      # ausserhalb des Bilds: am Rand, in seiner Richtung
		draw_circle(am, 10.0, Color(0.1, 0.08, 0.0, 0.8))
		draw_circle(am, 8.0, Color(1.0, 0.8, 0.25))
		draw_circle(am, 3.0, Color(0.1, 0.08, 0.0))
		_schrift(am + Vector2(14, 5), T.t("Ziel"), 15)
	var p := w2m(l["ort"].x, l["ort"].z)
	var b: Vector2 = l.get("blick", Vector2.ZERO)
	draw_circle(p, 13.0, Color(0.1, 0.4, 1.0, 0.95))
	if b.length() > 0.1:
		draw_colored_polygon(PackedVector2Array([p + b * 10.0, p + b.orthogonal() * 6.5 - b * 7.0, p - b * 3.0, p - b.orthogonal() * 6.5 - b * 7.0]), Color.WHITE)
	else:
		draw_circle(p, 5.0, Color.WHITE)
	_schrift(p + Vector2(17, 5), T.t("Du"), 15)
	_schrift(Vector2(size.x * 0.5 - 5.0, 20), T.t("N"), 16)
	var m := 1000.0
	for x in [1000.0, 500.0, 200.0, 100.0, 50.0, 20.0, 10.0, 5.0]:
		m = x
		if x * k() < size.x * 0.3:
			break
	draw_polyline(PackedVector2Array([Vector2(12, size.y - 16), Vector2(12, size.y - 10), Vector2(12 + m * k(), size.y - 10), Vector2(12 + m * k(), size.y - 16)]), Color(0.05, 0.05, 0.05), 2.0)
	_schrift(Vector2(12, size.y - 20), "%d m" % int(m), 13)


func _bild(mi: Array, c: Color) -> void:
	var o := w2m(mi[1].x, mi[1].z)
	draw_set_transform_matrix(Transform2D((w2m(mi[2].x, mi[2].z) - o) / float(mi[4]), (w2m(mi[3].x, mi[3].z) - o) / float(mi[4]), o))
	draw_texture(mi[0], Vector2.ZERO, c)
	draw_set_transform_matrix(Transform2D.IDENTITY)


static func linien(main) -> Array:
	"""Strassen, Wege, Seen der Karte ohne den geheimen Pfad"""
	var geheim: Array = load("res://scripts/bergtal.gd").TRAILS.filter(func(t): return "geheim" in str(t[0]).to_lower()).map(func(t): return t[1][-1])
	return main.scenes.data.get("map_lines", []).filter(func(ln):
		if ln[0].size() < 2:
			return false
		var ende := _tal(main, Vector3(ln[0][-1].x, 0, ln[0][-1].y))
		return not geheim.any(func(g): return g.distance_to(ende) < 5.0))


func _linien() -> void:
	for ln in linien(main):
		var pts := PackedVector2Array()
		for q in ln[0]:
			pts.append(w2m(q.x, q.y))
		draw_polyline(pts, ln[1], float(ln[2]), true)


func _orte(d: Dictionary, feld: Rect2) -> void:
	"""die Namen der Karte, nur so viele, wie nebeneinander Platz haben; was noch unter dem Schleier liegt, hat keinen"""
	var belegt: Array = []                                   # zuerst «Du» und «Ziel»
	for q in [l["ort"], l.get("ziel")]:
		if q is Vector3:
			belegt.append(Rect2(w2m(q.x, q.z) - Vector2(14, 14), Vector2(70, 28)))
	var schleier: Image = d["map_fog"][0].get_image() if d.has("map_fog") else null
	var f := ThemeDB.fallback_font
	for mk in d.get("map_marks", []):
		var p := w2m(mk[0].x, mk[0].z)
		if not feld.has_point(p):
			continue
		if schleier != null and not schleier.is_empty():
			var u := (_tal(main, mk[0]) - Vector2(LO, LO)) / (-2.0 * LO) * Vector2(schleier.get_size())
			if Rect2(Vector2.ZERO, schleier.get_size()).has_point(u) and schleier.get_pixelv(Vector2i(u)).a > 0.3:
				continue
		draw_circle(p, 4.5, Color(0.1, 0.1, 0.1))
		draw_circle(p, 3.5, mk[2])
		var t := T.t(str(mk[1]))
		var r := Rect2(p + Vector2(6, -8), Vector2(f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 6.0, 16))
		if span > 1300.0 or not feld.encloses(r) or belegt.any(func(x): return x.intersects(r)):
			continue
		belegt.append(r)
		_schrift(p + Vector2(8, 4), t, 12)


func _hindernisse(feld: Rect2) -> void:
	"""gezeichnete Szenen ohne Landkarte: Häuser, Wagen, Bäume von oben (wie minimap.gd)"""
	for o in main.obstacles:
		var c := w2m(o["c"].x, o["c"].y)
		if not feld.grow(40.0).has_point(c):
			continue
		if o.has("r"):
			var baum: bool = float(o["r"]) < 0.8
			draw_circle(c, maxf(2.2, float(o["r"]) * k()), Color(0.1, 0.36, 0.14) if baum else Color(0.55, 0.5, 0.45))
			continue
		var h: Vector2 = o["h"]
		var pts := PackedVector2Array()
		for e in [Vector2(-h.x, -h.y), Vector2(h.x, -h.y), h, Vector2(-h.x, h.y)]:
			var w: Vector3 = o["b"] * Vector3(e.x, 0, e.y)
			pts.append(c + Vector2(w.x, w.z) * k())
		draw_colored_polygon(pts, Color(0.62, 0.6, 0.58))


func _schrift(p: Vector2, t: String, px: int) -> void:
	var f := ThemeDB.fallback_font
	draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color(0.05, 0.06, 0.08, 0.9))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color.WHITE)
