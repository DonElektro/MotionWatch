extends Node
## Kapitel 7, Station 5: «Drei Steine». Der Ringstein ist der Kreis, die drei stehenden Steine sind die drei Punkte, der Strich
## zeigt auf den verborgenen Durchgang. Aktion am Ringstein: man schaut durch das Loch und schickt Lia nach links / rechts
## (A / D, Stick, Wischrad ◀ ▶, Knöpfe auf dem Schirm); sie schiebt den losen Stein. Kommt er in die Linie, rastet er fein ein,
## eine Lichtlinie läuft über die Steine bis zum Efeu. Kein Zeitdruck, kein Scheitern; Aktion / Leertaste = zurück, der Stein
## bleibt, wo er ist. Hilfe: nach HILFE_1 s sagt Blinki die Seite, nach HILFE_2 s blinkt der richtige Pfeil.

const G = preload("res://scripts/kit_k7_gelaende.gd")
const T = preload("res://scripts/i18n.gd")
const Stufe = preload("res://scripts/kit_k7_stufe.gd")
const HILFE_1 := 22.0
const HILFE_2 := 40.0
const START_Q := 2.3                   # m beside the line (when the anchor of the loose stone lies in the line)
const LINIE := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform float k = 0.0;
uniform float hell = 1.0;
void fragment() {
	float a = smoothstep(k + 0.002, k - 0.02, UV.x) * smoothstep(0.5, 0.0, abs(UV.y - 0.5));
	float puls = 0.8 + 0.2 * sin(UV.x * 40.0 - TIME * 3.0);
	ALBEDO = vec3(1.0, 0.78, 0.36);
	ALPHA = a * a * 0.75 * puls * hell;
}
"""

var k7
var kit
var par
var main
var da := false
var an := false                        # looking through the ring
var geloest := false
var q := 0.0                           # the loose stone: m to the right of the line (seen from the ring)
var q_max := 3.0
var node: Node3D = null                # the loose stone
var ring_h := 1.45                     # the hole over the ground
var R := Vector2.ZERO                  # valley points: ring, goal of the loose stone, passage
var B := Vector2.ZERO
var Z := Vector2.ZERO
var d := Vector2.ZERO                  # ring -> passage
var n := Vector2.ZERO                  # to the right
var t := 0.0
var t_ein := -1.0                      # > 0: it stands in the line, the light runs
var _ohne := 0.0                       # s without help
var _hilfe := 0
var _seite := 0.0                      # what the player wants: -1 left, 1 right
var _knopf := 0.0
var _lia_ok := false
var _um := 0
var _node_y := 0.0
var _hand := []
var _strich: MeshInstance3D = null
var _strich_mt: ShaderMaterial = null
var _strich_k := 0.0
var _strich_weg := false
var _box: Control = null
var _bl: Button
var _br: Button
var _maske: ColorRect = null


func _init(k) -> void:
	k7 = k
	kit = k.kit
	par = k.par
	main = k.main
	name = "ring"
	process_priority = 97                                   # after kit_spaet.gd: the look through the hole wins


func _w(p: Vector2, h := 0.0) -> Vector3:
	return par.W(par.G(p.x, p.y, h))


func bauen(ring: Vector2, steine: Array, durchgang: Vector2, node_b: Node3D, h: float) -> void:
	"""steine = [a, b (the loose one), c] valley points; node_b = the loose stone of the world"""
	R = ring
	Z = durchgang
	node = node_b
	ring_h = h
	var a: Vector2 = steine[0]
	var c: Vector2 = steine[2]
	var b: Vector2 = steine[1]
	d = (c - R).normalized()
	n = Vector2(-d.y, d.x)
	B = R + d * (b - R).dot(d)                              # its goal: in the line ring – a – c
	q = (b - R).dot(n)
	if absf(q) < 0.6:                                       # (the anchor lies in the line: it starts beside it)
		var frei_r: float = G.strahl(B, n, 6.0)
		var frei_l: float = G.strahl(B, -n, 6.0)
		q = START_Q if frei_r >= frei_l else -START_Q
	q_max = maxf(absf(q) + 0.5, 2.6)
	if node != null:
		_node_y = node.position.y - par._H(b.x, b.y)
	da = true
	if absf((a - R).dot(n)) > 0.35 or absf((Z - R).normalized().dot(n)) > 0.1:
		push_warning("Kapitel 7: Ring, stein_a, stein_c und durchgang5 liegen nicht in einer Linie")
	_stein()
	_strich_bauen()


func _stein() -> void:
	if node == null:
		return
	var p := B + n * q
	node.position = Vector3(p.x, par._H(p.x, p.y) + _node_y, p.y)


func stein_ort() -> Vector2:
	return B + n * q


func _strich_bauen() -> void:
	"""the line of light, knee-high over the grass: ring – three stones – passage"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var L := R.distance_to(Z)
	var m := int(L / 0.4) + 1
	for i in range(m + 1):
		var u := float(i) / m
		var p := R.lerp(Z, u)
		for s in [-1.0, 1.0]:
			var e: Vector2 = p + n * s * 0.13
			st.set_uv(Vector2(u, 0.5 + 0.5 * s))
			st.add_vertex(Vector3(e.x, par._H(p.x, p.y) + 0.62, e.y))
	_strich_mt = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = LINIE
	_strich_mt.shader = sh
	_strich = MeshInstance3D.new()
	_strich.name = "k7_strich"
	_strich.mesh = st.commit()
	_strich.material_override = _strich_mt
	_strich.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_strich.visible = false
	par.holder.add_child(_strich)


# =======================================================================================================================
# looking through the ring
# =======================================================================================================================
func start() -> void:
	if an or geloest or not da:
		return
	an = true
	t = 0.0
	_ohne = 0.0
	_hilfe = 0
	_seite = 0.0
	_um = 0
	var f = kit.figur
	f.setzen(_w(R - d * 1.25), atan2(-d.x, -d.y))
	f.geh_zu("steuern")
	kit.regie.yaw = float(f.a.heading)
	if kit.hund != null and kit.hund.modus in ["folgen", "warten"]:
		var hp: Vector2 = R - d * 2.4 + n * 1.2
		kit.hund.setzen_welt(_w(hp))
		kit.hund.modus = "warten"
	var L = k7.lia
	if not L.da or not L.ok():
		L.holen(R + n * 1.8)
	L._abbrechen()
	L.modus = "skript"
	kit._person_ziel.erase("lia")
	if L.pos().distance_to(stein_ort()) > 14.0:
		L.setzen(B + n * (q + signf(q) * 2.5) if G.abstand((B + n * (q + signf(q) * 2.5)).x, (B + n * (q + signf(q) * 2.5)).y) > 0.6 else R + n * 1.8)
		L.modus = "skript"
	_ui(true)
	kit.sag(kit.tx("Links oder rechts? Sag an, ich schiebe!"), "lia")


func ende() -> void:
	"""back beside the ring - also in the middle of it; the stone stays where it is"""
	if not an:
		return
	an = false
	_ui(false)
	_hand = []
	var f = kit.figur
	if f != null and f.ok():
		f.a.visible = true
		if f.zustand == "steuern":
			f.geh_zu("boden")
	k7.lia.modus = "folgen"
	k7.lia.kern = k7.lia.pos()
	k7.lia.off = Vector2.ZERO
	k7.lia.spur.clear()
	if kit.hund != null and kit.hund.modus == "warten":
		kit.hund.modus = "folgen"
	kit.regie.hinter_figur()


func loesen() -> void:
	"""solved at once («Zum nächsten Abschnitt springen», tests)"""
	q = 0.0
	_stein()
	geloest = true
	_strich.visible = true
	_strich_k = 1.0
	ende()
	k7.fertig("ring_schauen")


func richtung() -> float:
	"""where the stone has to go: -1 left, 1 right"""
	return -signf(q)


func tick(dt: float, ein: Dictionary) -> void:
	"""kit_k7.tick while one looks through the ring"""
	t += dt
	kit.regie.drag_t = kit.uhr
	if t_ein >= 0.0:
		return
	if t > 0.5 and (bool(ein.get("aktion", false)) or bool(ein.get("sprung", false))):
		ende()
		return
	var re := Vector2(n.x, n.y)                             # (valley and world: the same directions)
	var r: float = Vector2(ein.get("mv", Vector2.ZERO)).dot(kit.tal_dir_welt(re).normalized())
	_seite = signf(r) if absf(r) > 0.35 else 0.0
	if _knopf != 0.0:
		_seite = _knopf
	var L = k7.lia
	_hand = []
	if not L.ok():
		return
	_ohne += dt
	if _seite == 0.0:
		var ruhe := stein_ort() + n * (1.05 * (signf(q) if q != 0.0 else 1.0)) - d * 0.1
		if G.abstand(ruhe.x, ruhe.y) < 0.35:
			ruhe = stein_ort() - n * (1.05 * signf(q)) - d * 0.1
		if _um == 0 and t < 6.0 and L.pos().distance_to(stein_ort()) > 1.6:
			L.gehen(ruhe, 2.4, dt)
		else:
			par.stop(L.a, dt)
			L.schauen(R, dt)
	else:
		_schieben(dt, L)
	if absf(q) < (0.3 if kit.kinder else 0.14):
		_einrasten()
		return
	if _ohne > HILFE_1 and _hilfe == 0:
		_hilfe = 1
		kit.sag(kit.tx("Der lose Stein muss nach links, dann stehen alle drei in einer Linie.") if richtung() < 0.0
				else kit.tx("Der lose Stein muss nach rechts, dann stehen alle drei in einer Linie."), "blinki")
	elif _ohne > HILFE_2 and _hilfe == 1:
		_hilfe = 2


func _schieben(dt: float, L) -> void:
	var s := _seite
	var am := stein_ort() - n * (0.72 * s)                  # she pushes from the other side
	var p: Vector2 = L.pos()
	var rel := (p - stein_ort()).dot(n) * s
	if rel > -0.45:                                         # on the wrong side: round behind the stone (not through the picture's middle)
		var hin := stein_ort() + d * 1.15 + n * (0.0 if rel > 0.35 else -0.85 * s)
		_um = 1
		L.gehen(hin, 2.6, dt)
		return
	if p.distance_to(am) > 0.12:
		_um = 1
		L.gehen(am, 2.2, dt)
		return
	if q * s > q_max or G.abstand((stein_ort() + n * s * 0.8).x, (stein_ort() + n * s * 0.8).y) < 0.2:
		par.stop(L.a, dt)                                    # the wall: not further on this side
		L.schauen(stein_ort(), dt)
		return
	_um = 0
	var v := 0.62
	if absf(q) < 0.7 and q * s < 0.0:
		v = 0.34                                            # near the line: finer
	q += s * v * dt
	_stein()
	L._stelle(stein_ort() - n * (0.72 * s))
	L.kern = L.pos()
	L.schauen(stein_ort(), dt)
	L.a.cur_speed = v
	var st := _w(stein_ort(), 1.05)
	var nw: Vector3 = Vector3(n.x, 0, n.y) * s
	var dw := Vector3(d.x, 0, d.y)
	_hand = [st - nw * 0.36 + dw * 0.17 * -s, st - nw * 0.36 - dw * 0.17 * -s]
	_ton_t -= dt
	if _ton_t <= 0.0:
		_ton_t = 0.9
		kit.ton("klettern")


var _ton_t := 0.0


func _einrasten() -> void:
	t_ein = 0.0
	geloest = true
	_ui(false)
	kit.ton("riegel")
	_strich.visible = true
	k7.lia.a.cur_speed = 0.0


func _process(dt: float) -> void:
	if not da or not kit.running or kit.phase in ["pause", "laden"]:
		return
	if _strich.visible:
		_strich_mt.set_shader_parameter("k", _strich_k * 1.03)
		if _strich_weg:
			_hell = move_toward(_hell, 0.0, dt * 0.5)
			_strich_mt.set_shader_parameter("hell", _hell)
			if _hell <= 0.0:
				_strich.visible = false
	if not an:
		return
	if t_ein >= 0.0:
		t_ein += dt
		q = move_toward(q, 0.0, dt * 0.35)
		_stein()
		_strich_k = clampf((t_ein - 0.7) / 3.6, 0.0, 1.0)
		k7.lia.schauen(R, dt)
		if t_ein > 6.4:
			q = 0.0
			_stein()
			_strich_k = 1.0
			t_ein = -1.0
			ende()
			k7.fertig("ring_schauen")
			return
	if kit.phase != "spiel":
		return
	kamera()
	if _hand.size() == 2 and k7.lia.ok():
		Stufe.hand_an(k7.lia.a, _hand)
	_ui_tick()


var _hell := 1.0


func strich_weg() -> void:
	_strich_weg = true


func kamera() -> void:
	"""the eye behind the hole of the ring stone; when the line stands, it follows the light to the passage"""
	var cam: Camera3D = main.view_cam
	var hier := R - d * 1.02
	var y0: float = _w(R).y + ring_h
	var auge := _w(hier)
	auge.y = y0 + 0.02
	auge += Vector3(sin(t * 0.7) * 0.012, sin(t * 1.1) * 0.01, 0)   # (breathing)
	var ziel := _w(B)
	ziel.y = lerpf(y0, _w(B).y + 1.2, 0.75)
	var fov := 47.0
	if t_ein > 2.2:
		# through the hole, then up over the stones: the line and where it ends
		var v := smoothstep(2.2, 3.2, t_ein)
		var u := smoothstep(2.8, 4.8, t_ein)
		auge = auge.lerp(auge + Vector3(d.x, 0, d.y) * 2.0, v)
		auge += Vector3(d.x, 0, d.y) * 3.5 * u + Vector3(0, 3.4 * u, 0) + Vector3(n.x, 0, n.y) * 1.6 * u
		var zz := _w(Z)
		zz.y += 1.0
		ziel = ziel.lerp(zz, u)
		fov = lerpf(47.0, 52.0, u)
	kit.figur.a.visible = false                             # (one looks with her eyes)
	cam.fov = fov
	cam.near = 0.05
	cam.global_transform = Transform3D(Basis.IDENTITY, auge).looking_at(ziel, Vector3.UP)


# =======================================================================================================================
# the buttons on the screen
# =======================================================================================================================
func _pfeil(text: String, s: float) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(84, 84)
	b.add_theme_font_size_override("font_size", 34)
	b.button_down.connect(func(): _knopf = s)
	b.button_up.connect(func(): _knopf = 0.0)
	return b


func _ui(on: bool) -> void:
	_knopf = 0.0
	if on and _box == null:
		_box = Control.new()
		_box.name = "k7_ring_ui"
		_box.set_anchors_preset(Control.PRESET_FULL_RECT)
		_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		k7.oberflaeche().add_child(_box)
		_bl = _pfeil("◀", -1.0)
		_br = _pfeil("▶", 1.0)
		_box.add_child(_bl)
		_box.add_child(_br)
	if _box != null:
		_box.visible = on


func _ui_tick() -> void:
	if _box == null or not _box.visible:
		return
	var vs: Vector2 = _box.get_viewport().get_visible_rect().size
	var y := vs.y * 0.46
	_bl.position = Vector2(maxf(18.0, vs.x * 0.06), y)
	_br.position = Vector2(vs.x - _br.size.x - maxf(18.0, vs.x * 0.06), y)
	for e in [[_bl, -1.0], [_br, 1.0]]:
		var b: Button = e[0]
		var hell := 0.62
		if _seite == float(e[1]):
			hell = 1.0
		elif _hilfe >= 2 and richtung() == float(e[1]):
			hell = 0.75 + 0.25 * sin(t * 6.0)
		b.modulate = Color(1.0, 0.9, 0.65, hell) if hell > 0.65 else Color(1, 1, 1, hell)


func info() -> Dictionary:
	return {"da": da, "an": an, "geloest": geloest, "q": snappedf(q, 0.01), "hilfe": _hilfe, "strich": snappedf(_strich_k, 0.01)}
