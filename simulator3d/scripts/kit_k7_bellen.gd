extends Node
## Kapitel 7, Station 6: Maggie unter dem Berg. maggie_gang: sie verschwindet im niedrigen Felsgang. bellen_folgen: sie läuft unten
## weiter und bellt alle paar Sekunden; der Ton kommt räumlich von dort, wo sie ist, und am Boden darüber breiten sich
## Klangringe aus; am Bildrand zeigt eine kleine Schallwelle die Richtung (ohne Ton lösbar). Sie wartet immer ein Stück voraus,
## bis man nachkommt – kein Zeitdruck, kein Verlieren. Am versteckten Durchgang (gang_aus) kommt sie heraus.

const G = preload("res://scripts/kit_k7_gelaende.gd")
const VORAUS := 9.0                    # m along the way ahead of the figure
const TEMPO := 3.4                     # m/s under the rock
const PAUSE := 2.6                     # s between two barks
const DA := 4.0                        # m from gang_aus: found

var k7
var kit
var par
var main
var ein := Vector2.ZERO
var aus := Vector2.ZERO
var weg := PackedVector2Array()        # where one walks above her
var ls := PackedFloat32Array()
var an := false
var u := 0.0                           # m along weg: Maggie
var bellt := 0                         # how often
var _t := 0.0
var _ringe: Array = []                 # [node, material, start]
var _uhr := 0.0
var _anzeige: Control = null
var _puls := 10.0                      # s since the last bark
var _letzt := Vector3.ZERO
var _laeuft_hin := false


func _init(k) -> void:
	k7 = k
	kit = k.kit
	par = k.par
	main = k.main
	name = "bellen"
	process_priority = 97


func bauen(ein_: Vector2, aus_: Vector2, weg_: PackedVector2Array) -> void:
	ein = ein_
	aus = aus_
	weg = weg_
	ls = PackedFloat32Array([0.0])
	for i in range(1, weg.size()):
		ls.append(ls[-1] + weg[i].distance_to(weg[i - 1]))


func punkt(s: float) -> Vector2:
	for i in range(1, ls.size()):
		if ls[i] >= s:
			return weg[i - 1].lerp(weg[i], clampf((s - ls[i - 1]) / maxf(ls[i] - ls[i - 1], 0.001), 0.0, 1.0))
	return weg[-1]


func _s_bei(p: Vector2) -> float:
	var b := 0.0
	var bd := INF
	for i in range(1, weg.size()):
		var q := Geometry2D.get_closest_point_to_segment(p, weg[i - 1], weg[i])
		var dd := q.distance_to(p)
		if dd < bd:
			bd = dd
			b = ls[i - 1] + q.distance_to(weg[i - 1])
	return b


func hinein() -> void:
	"""«Maggie, such!»: to the hole, sniffing, in – she is gone"""
	if _laeuft_hin or an:
		return
	if kit.hund == null:
		k7.fertig("maggie_gang")
		_los()
		return
	_laeuft_hin = true
	var h = kit.hund
	if Vector2(h.ppos(h.hund).x, h.ppos(h.hund).z).distance_to(ein) > 12.0:
		var q: Vector2 = par.tal_von(kit.figur.pos())
		h.setzen_welt(par.W(par.G(q.x, q.y)))
	h.modus = "folgen"
	var rein := ein - G.grad_d(ein, 1.0) * 0.9               # on into the rock (the hole)
	h._aktion([{"t": "walk", "p": Vector3(ein.x, 0, ein.y), "spd": 2.6}, {"t": "idle", "k": "sniff", "s": 0.9},
		{"t": "walk", "p": Vector3(rein.x, 0, rein.y), "spd": 1.4, "y": par._H(k7.ort("gang_vor").x, k7.ort("gang_vor").y)}, {"t": "call", "fn": func(): _drin()}])
	kit.sag(kit.tx("Maggie, such!"), "figur")
	_wd = 0.0


var _wd := 0.0


func _drin() -> void:
	if not _laeuft_hin:
		return
	_laeuft_hin = false
	k7.fertig("maggie_gang")
	_los()


func _los() -> void:
	an = true
	u = 3.0
	_t = 1.0
	bellt = 0
	if kit.hund != null:
		kit.hund._q["q"] = []
		kit.hund.zustand_hund = "folgen"
		kit.hund.modus = "warten"
		kit.hund.hund.visible = false


func fertig() -> void:
	"""she comes out and runs to the figure"""
	an = false
	_laeuft_hin = false
	if kit.hund != null:
		kit.hund._q["q"] = []
		kit.hund.zustand_hund = "folgen"
		var p := aus
		if par.tal_von(kit.figur.pos()).distance_to(aus) > 12.0:   # (the other way round was taken: she comes from there)
			p = k7.lia._hinter(3.0)
		kit.hund.hund.visible = true
		kit.hund.setzen_welt(par.W(par.G(p.x, p.y)))
		k7.bellen(kit.hund.welt(), 3)
		kit.hund.freuen(3.0)
	kit.ton("fund")
	k7.fertig("bellen_folgen")


func ort() -> Vector3:
	"""where she barks: the ground over her"""
	var p := punkt(u)
	return par.W(par.G(p.x, p.y))


func tick(dt: float) -> void:
	if _laeuft_hin:
		_wd += dt
		if _wd > 9.0:                                       # (she did not get there: in all the same)
			_drin()
		return
	if not an:
		return
	if kit.hund != null:                                    # (a checkpoint puts her beside the figure: she stays in the rock)
		kit.hund.modus = "warten"
		kit.hund.hund.visible = false
	var fp: Vector2 = par.tal_von(kit.figur.pos())
	var sf := _s_bei(fp)
	var ziel := minf(sf + VORAUS, ls[-1])
	if ziel > u:
		u = minf(u + TEMPO * dt * (2.0 if ziel - u > 8.0 else 1.0), ziel)
	_t -= dt
	if _t <= 0.0:
		_t = PAUSE
		_bellt()
	if fp.distance_to(aus) < DA and absf(k7.hoehe(fp) - k7.hoehe(aus)) < 2.0 or fp.distance_to(k7.ort("gabel2_ende")) < 6.0:
		fertig()


func _bellt() -> void:
	bellt += 1
	_letzt = ort()
	_puls = 0.0
	k7.bellen(_letzt - Vector3(0, 1.0, 0), 2)
	for i in range(3):
		_ring(_letzt, i * 0.32)


func _ring(w: Vector3, spaeter: float) -> void:
	var mi := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.9
	tm.outer_radius = 1.0
	tm.rings = 36
	tm.ring_segments = 4
	mi.mesh = tm
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.albedo_color = Color(1.0, 0.86, 0.45, 0.0)
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mt
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visible = false
	add_child(mi)
	# lying on the slope of the ground there
	var e := 1.0
	var nx := Vector3(2.0 * e, main.ground_y(w.x + e, w.z) - main.ground_y(w.x - e, w.z), 0.0)
	var nz := Vector3(0.0, main.ground_y(w.x, w.z + e) - main.ground_y(w.x, w.z - e), 2.0 * e)
	var up := nz.cross(nx).normalized()
	if up.y < 0.6:
		up = Vector3.UP
	var x := Vector3.RIGHT.slide(up).normalized()
	mi.global_transform = Transform3D(Basis(x, up, x.cross(up)), w + up * 0.12)
	_ringe.append([mi, mt, _uhr + spaeter, mi.global_transform.basis])


func _process(dt: float) -> void:
	if not kit.running or kit.phase in ["pause", "laden"]:
		return
	_uhr += dt
	_puls += dt
	for r in _ringe.duplicate():
		var f: float = (_uhr - float(r[2])) / 1.5
		var mi: MeshInstance3D = r[0]
		if f >= 1.0:
			mi.queue_free()
			_ringe.erase(r)
			continue
		mi.visible = f > 0.0
		if f > 0.0:
			var gr := lerpf(0.25, 2.6, 1.0 - (1.0 - f) * (1.0 - f))
			var B: Basis = r[3]
			mi.global_transform.basis = Basis(B.x * gr, B.y * 0.5, B.z * gr)
			(r[1] as StandardMaterial3D).albedo_color.a = 0.85 * (1.0 - f) * smoothstep(0.0, 0.08, f)
	_anzeige_tick()


func _anzeige_tick() -> void:
	var zeigen: bool = an and kit.phase == "spiel" and _puls < 1.9 and bellt > 0
	if zeigen and _anzeige == null:
		_anzeige = Control.new()
		_anzeige.name = "k7_schall"
		_anzeige.set_anchors_preset(Control.PRESET_FULL_RECT)
		_anzeige.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_anzeige.draw.connect(_malen)
		k7.oberflaeche().add_child(_anzeige)
	if _anzeige != null:
		_anzeige.visible = zeigen
		if zeigen:
			_anzeige.queue_redraw()


func anzeige_ort(vs: Vector2) -> Array:
	"""[point on the screen, direction] of the sound: at the place itself, else at the edge of the picture"""
	var cam: Camera3D = main.view_cam
	var w := _letzt + Vector3(0, 0.6, 0)
	var rand := minf(vs.x, vs.y) * 0.16
	var mitte := vs * 0.5
	if not cam.is_position_behind(w):
		var vp: Vector2 = cam.get_viewport().get_visible_rect().size
		var p := cam.unproject_position(w) * (vs / vp)
		if Rect2(Vector2.ZERO, vs).grow(-rand).has_point(p):
			return [p - Vector2(0, minf(vs.y * 0.09, 70.0)), Vector2(0, -1)]
	var l: Vector3 = cam.global_transform.basis.inverse() * (w - cam.global_position)
	var r := Vector2(l.x, l.z).normalized()                  # x right, y > 0 behind
	var ri := Vector2(r.x, r.y * 0.9)
	var gr := vs * 0.5 - Vector2(rand, rand)
	var k := minf(gr.x / maxf(absf(ri.x), 0.001), gr.y / maxf(absf(ri.y), 0.001))
	return [mitte + ri * k, ri.normalized()]


func _malen() -> void:
	var e := anzeige_ort(_anzeige.size)
	var p: Vector2 = e[0]
	var ri: Vector2 = e[1]
	var w := ri.angle()
	var gr := clampf(minf(_anzeige.size.x, _anzeige.size.y) / 720.0, 0.75, 1.4)
	var aus_ := 1.0 - smoothstep(1.2, 1.9, _puls)
	_anzeige.draw_circle(p, 6.0 * gr, Color(1.0, 0.86, 0.45, 0.95 * aus_))
	for i in range(3):
		var hell := clampf(sin(clampf(_puls * 1.6 - i * 0.28, 0.0, 1.0) * PI) + 0.25, 0.0, 1.0) * aus_
		_anzeige.draw_arc(p, (13.0 + 9.0 * i) * gr, w - 0.75, w + 0.75, 14, Color(0.05, 0.05, 0.05, 0.4 * hell), 6.5 * gr, true)
		_anzeige.draw_arc(p, (13.0 + 9.0 * i) * gr, w - 0.75, w + 0.75, 14, Color(1.0, 0.86, 0.45, hell), 3.5 * gr, true)


func info() -> Dictionary:
	return {"an": an, "u": snappedf(u, 0.1), "lang": snappedf(ls[-1], 0.1) if not ls.is_empty() else 0.0, "bellt": bellt, "ringe": _ringe.size()}
