extends "res://scripts/kit_k8_szene.gd"
## Kapitel 8, Station 3: über den Baumstamm. Vorwärts gehen; zweimal knarrt er und dreht sich (zuerst kippt man nach rechts, dann
## nach links): mit links / rechts DAGEGEN halten. Vorzeichen überall gleich: kippt die Figur nach rechts, neigt sich das Bild
## nach rechts, der Zeiger wandert nach rechts, und der Pfeil links leuchtet. Aus eigener Kraft kippt niemand (zu viel
## Gegenhalten hört vor dem Rand auf). Wer kippt, hält sich am Stamm fest und zieht sich hoch; lässt man los: Blende, zurück an den Anfang.
## Maggie trottet nachher hinüber, Lia balanciert nach. Kindermodus: man kippt nie, der Stamm wartet, bis man dagegenhält.

const TEMPO := 1.05                    # m/s
const DREH_BEI := [0.3, 0.66]          # where on the trunk it turns (0..1)
const DREH_SEITE := [1.0, -1.0]        # the side one tips to (+ right)
const KNARR_S := 0.9                   # s warning: creaking, trembling, the arrow is there
const DREH_S := 2.3                    # s it turns
const DRUCK := [0.62, 0.7]             # 1/s towards the side (1.0 = off the trunk: without holding against it after ~1.5 s)
const GEGEN := 1.7                     # 1/s by holding against it
const EIGEN_MAX := 0.6                 # so far one can push oneself to the other side
const FANGEN := 0.35                   # 1/s back to the middle by itself
const WACKELN := 0.16                  # the harmless swaying while walking
const WINKEL := 0.55                   # rad the trunk turns each time
const LIA_AB := 6.8                    # m behind the figure Lia follows on the trunk (behind the camera), when it lies still
const LIA_V := 2.8                     # m/s she catches up afterwards
const HALTEN_S := 3.4                  # s one hangs on (kit_figur.gd: 4)

var a0 := Vector3.ZERO                 # the ends of the trunk, upper side (world)
var a1 := Vector3.ZERO
var d := Vector3.FORWARD
var L := 10.0
var u := 0.0                           # m on the trunk
var kipp := 0.0                        # −1 left … 1 right
var gedreht := 0                       # how many turns are behind us
var _stamm: Node3D = null
var _tr0 := Transform3D()
var _tr_da := false
var _rolle := 0.0                      # rad the trunk is turned
var _knarr := 0.0
var _anz: Control = null
var _lia_s := -1.0                     # m on the trunk, < 0: she waits


func _init(regeln) -> void:
	super(regeln)
	id = "stamm"


func bedingung(_id: String) -> bool:
	return not an


func _masse() -> void:
	a0 = w3(r.ort("stamm_a"))
	a1 = w3(r.ort("stamm_b"))
	var y: float = y_welt(orte().stamm_y())
	a0.y = y
	a1.y = y
	d = flach(a1 - a0).normalized()
	L = flach(a1 - a0).length()
	_stamm = teil("stamm")
	if _stamm == null:                                       # only while the world has no trunk
		_stamm = holder().get_node_or_null("ersatz")
	if _stamm == null:
		var n := Node3D.new()
		n.name = "ersatz"
		holder().add_child(n)
		n.global_position = (a0 + a1) * 0.5 - Vector3(0, 0.42, 0)
		n.look_at(n.global_position + d, Vector3.UP)
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.36
		cm.bottom_radius = 0.42
		cm.height = L + 1.2
		cm.radial_segments = 10
		mi.mesh = cm
		mi.rotation.x = PI * 0.5
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.36, 0.27, 0.18)
		mi.material_override = mt
		n.add_child(mi)
		_stamm = n
	if not _tr_da:
		_tr_da = true
		_tr0 = _stamm.global_transform


func start() -> void:
	if an:
		return
	_masse()
	an = true
	versuche += 1
	u = 0.0
	kipp = 0.0
	gedreht = 0
	_lia_s = -1.0
	_dreh_bild(0.0)
	_nehmen()
	_phase("hinauf")
	kit.musik("spannung")
	if lia_ok():
		r.lia.modus = "skript"
	if hund_da():
		kit.hund.modus = "warten"
	_anzeige(true)


func _punkt(m: float) -> Vector3:
	return a0 + (a1 - a0) * clampf(m / L, 0.0, 1.0)


func _tick(dt: float, ein: Dictionary) -> Dictionary:
	var f = kit.figur
	var e := stick(ein, d)
	kamera(d, dt, 4.6, 0.4)
	_anz_neu()
	match ph:
		"hinauf":                                            # onto its end
			var p: Vector3 = f.pos()
			var z := a0
			var q := p.move_toward(Vector3(z.x, p.y, z.z), 1.6 * dt)
			q.y = move_toward(p.y, z.y, 1.4 * dt)
			figur_an(q, d if flach(z - p).length() < 0.3 else z - p, 1.2, dt)
			if flach(q - z).length() < 0.03 and absf(q.y - z.y) < 0.02 or t > 3.0:
				_phase("gehen")
		"gehen":
			var v := clampf(e.y, 0.0, 1.0) * TEMPO
			u += v * dt
			_kippen(0.0, e.x, dt)
			kipp += sin(kit.uhr * 2.1) * WACKELN * dt * (1.0 if v > 0.1 else 0.3) * (0.4 if kit.kinder else 1.0)
			_steh(v, dt)
			_lia_nach(dt)
			if gedreht < DREH_BEI.size() and u >= L * float(DREH_BEI[gedreht]):
				_phase("knarrt")
				kit.ton("riegel")
				ruf("stamm_%d" % (gedreht + 1))
				beben(0.25)
				staub(_punkt(u) - Vector3(0, 0.3, 0), 0.6)
			elif u >= L:
				_drueben()
		"knarrt":                                            # it creaks and trembles: one sees where it will turn
			var s: float = DREH_SEITE[gedreht]
			_kippen(0.0, 0.0, dt)
			_dreh_bild(_rolle + s * sin(t * 34.0) * 0.012)
			_steh(0.0, dt)
			if t > KNARR_S:
				_phase("dreht")
				kit.ton("riegel")
				beben(0.4)
		"dreht":
			var s2: float = DREH_SEITE[gedreht]
			_kippen(s2 * float(DRUCK[gedreht]), e.x, dt)
			if not kit.kinder or t < DREH_S * 0.5 or -s2 * e.x > 0.2 or t > 20.0:   # (Kindermodus: it waits until one holds against it)
				_rolle = move_toward(_rolle, _ziel_rolle(gedreht + 1), WINKEL / DREH_S * dt)
			_dreh_bild(_rolle + sin(t * 27.0) * 0.008)
			_steh(0.0, dt)
			_knarr -= dt
			if _knarr <= 0.0:
				_knarr = 0.55
				kit.ton("klettern")
				steine(_punkt(u) - Vector3(0, 0.4, 0), Vector3.DOWN, 0.6)
			if absf(kipp) >= 1.0:
				_gekippt()
			elif t > DREH_S and is_equal_approx(_rolle, _ziel_rolle(gedreht + 1)):
				gedreht += 1
				if gedreht == 1:
					ruf("stamm_mitte")
				_phase("gehen")
		"haengt":
			var z2 := str(f.zustand)
			if z2 == "klettern":                             # pulled up: back onto the trunk, on from here
				_nehmen()
				kipp = 0.0
				if gedreht < DREH_BEI.size() and u >= L * float(DREH_BEI[gedreht]):
					gedreht += 1
					_rolle = _ziel_rolle(gedreht)
				_phase("hoch")
			elif t > HALTEN_S and not kit.kinder:
				ruf("stamm_sturz")
				_sturz()
			else:
				return ein                                   # (jump / action pull up: kit_figur.gd)
		"hoch":
			var w := clampf(t / 0.8, 0.0, 1.0)
			var auf := _punkt(u)
			var p2: Vector3 = f.pos()
			figur_an(p2.lerp(auf, smoothstep(0.0, 1.0, w)), d, 0.0, dt)
			f.a.aktion("klettern", 0.3)
			if w >= 1.0:
				kit.musik("spannung")
				_phase("gehen")
	return nur_schauen(ein)


func _lia_nach(dt: float) -> void:
	"""after the second turn the trunk lies still: Lia sets out too, well behind"""
	if gedreht < DREH_BEI.size() or u < LIA_AB or not lia_ok():
		return
	if _lia_s < 0.0:
		if r.lia.a.global_position.distance_to(a0) > 7.0:
			return
		_lia_s = 0.0
	_lia_s = minf(_lia_s + LIA_V * dt, u - LIA_AB)
	lia_an(_punkt(_lia_s), d, 1.0, dt)
	r.lia.a.aktion("balance", 0.3)


func _ziel_rolle(n: int) -> float:
	var x := 0.0
	for i in range(mini(n, DREH_SEITE.size())):
		x += float(DREH_SEITE[i]) * WINKEL
	return x


func _kippen(druck: float, quer: float, dt: float) -> void:
	"""quer: the stick (+ right). It pushes the figure upright to its side - but nobody throws himself off"""
	kipp += druck * dt * (0.55 if kit.kinder else 1.0)
	if absf(quer) > 0.12:
		var neu := kipp + quer * GEGEN * dt
		if absf(neu) < absf(kipp) or absf(neu) < EIGEN_MAX:
			kipp = neu
	kipp = move_toward(kipp, 0.0, FANGEN * dt * (0.0 if druck != 0.0 else 1.0))
	if kit.kinder:
		kipp = clampf(kipp, -0.8, 0.8)


func _steh(v: float, dt: float) -> void:
	var p := _punkt(u)
	var s := rechts(d)
	figur_an(p + s * kipp * 0.07, d, v, dt)
	kit.figur.a.aktion("balance", 0.3)
	_ik = {}
	if v < 0.05:                                             # standing: one foot before the other on the bark
		_ik = {"f0": p + d * 0.13 - s * 0.03, "f1": p - d * 0.13 + s * 0.03}
	_kipp_bild = kipp * 0.1


func _spaet(_dt: float) -> void:
	if str(kit.figur.zustand) == "k8" and ph != "hinauf":
		kit.figur.a.body_root.rotation.z = -kipp * 0.42      # (+ = to the right)


func _gekippt() -> void:
	var s := signf(kipp)
	var p := _punkt(u)
	var seite := rechts(d) * s
	_haltung_weg()
	_kipp_bild = 0.0
	kit.figur._haengen_start(p + seite * 0.42 - Vector3(0, 0.17, 0), p, "k8")
	kit.sag(kit.tx("Hoppla!"), "figur")
	_phase("haengt")


func _drueben() -> void:
	_anzeige(false)
	an = false
	_regie_zurueck()
	var z := a1
	for m in [1.1, 0.8, 0.5, 0.2, 0.0]:                      # off its end, onto the ground there
		z = a1 + d * float(m)
		if absf(boden(z) - a1.y) < 0.7:
			break
	z.y = boden(z)
	_lassen(z, d)
	kit.musik("explore")
	kit.ton("landen")
	r.fertig(id)


func nachkommen() -> void:
	"""kit_k8.gd, when the scene is over: Maggie and Lia come over the trunk after the figure"""
	if not kit.erledigt.has(id):
		return
	if hund_da():                                            # surefooted, as if it were a pavement
		var hw: Vector3 = kit.hund.welt()
		if hw.distance_to(a0) < hw.distance_to(a1):
			var von2 := hw if hw.distance_to(a0) < 8.0 else w3(tal(a0 - d * 1.2))
			var ziel := neben(a1 + d * 1.8, 1.0)
			zug_start("maggie", PackedVector3Array([von2, a0, a1, w3(tal(a1 + d * 0.9)), ziel]), 3.4)
	if not lia_ok():
		return
	var p: Vector2 = r.lia.pos()
	if p.distance_to(tal(a1)) < p.distance_to(tal(a0)):
		return
	if _lia_s >= 0.0:
		zug_start("lia", PackedVector3Array([_punkt(_lia_s), a1, w3(tal(a1 + d * 1.0))]), LIA_V, "balance")
		return
	var von: Vector3 = r.lia.a.global_position
	if von.distance_to(a0) > 7.0:
		von = w3(tal(a0 - d * 1.5))
		r.lia.setzen(tal(von))
	zug_start("lia", PackedVector3Array([von, a0, a1, w3(tal(a1 + d * 1.0))]), LIA_V, "balance")


func _dreh_bild(w: float) -> void:
	"""the trunk turned round its own axis (+ = its upper side goes to the right)"""
	if _stamm == null or not is_instance_valid(_stamm) or not _tr_da:
		return
	_stamm.global_basis = Basis(d, w) * _tr0.basis


func sofort() -> void:
	_masse()
	_haltung_weg()
	_anzeige(false)
	_blende = -1.0
	an = false
	_regie_zurueck()
	_zug.clear()
	_rolle = _ziel_rolle(2)
	_dreh_bild(_rolle)
	var z := w3(tal(a1 + d * 0.8))
	_lassen(z, d)
	maggie_frei(neben(z))
	kit.musik("explore")


func zurueck() -> void:
	"""back at the beginning of the trunk: it lies as before, the action is offered again"""
	_anzeige(false)
	_regie_zurueck()
	an = false
	_blende = -1.0
	_rolle = 0.0
	_dreh_bild(0.0)
	_zug.clear()
	var z := w3(tal(a0 - d * 1.0))
	_lassen(z, d)
	maggie_frei(neben(z))
	kit.regie.hinter_figur()
	kit.musik("explore")


func abbrechen() -> void:
	super()
	_anzeige(false)
	_rolle = 0.0
	_dreh_bild(0.0)


func info() -> Dictionary:
	var o := super()
	o.merge({"u": snappedf(u, 0.01), "L": snappedf(L, 0.01), "kipp": snappedf(kipp, 0.01), "gedreht": gedreht})
	return o


# ---- the needle: a curved scale over the figure, the arrow of the side to hold lights up --------------------------------
func _anzeige(on: bool) -> void:
	if not on:
		if _anz != null and is_instance_valid(_anz):
			_anz.queue_free()
		_anz = null
		return
	if _anz != null or not r.has_method("oberflaeche"):
		return
	_anz = Control.new()
	_anz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_anz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_anz.draw.connect(_malen)
	r.oberflaeche().add_child(_anz)


func _anz_neu() -> void:
	if _anz != null and is_instance_valid(_anz):
		_anz.visible = ph in ["gehen", "knarrt", "dreht"]
		_anz.queue_redraw()


func _malen() -> void:
	if _anz == null or not is_instance_valid(_anz) or gedreht >= DREH_SEITE.size() and ph in ["knarrt", "dreht"]:
		return
	var g := _anz.size
	var br := minf(g.x * 0.5, 340.0)
	var m := Vector2(g.x * 0.5, g.y * 0.24)
	var rot := absf(kipp)
	var farbe := Color(0.55, 0.9, 0.5).lerp(Color(1.0, 0.35, 0.25), smoothstep(0.25, 0.9, rot))
	var pts := PackedVector2Array()
	for i in range(25):
		var x := -1.0 + i / 12.0
		pts.append(m + Vector2(x * br * 0.5, x * x * 14.0))
	_anz.draw_polyline(pts, Color(0, 0, 0, 0.45), 9.0, true)
	_anz.draw_polyline(pts, Color(1, 1, 1, 0.55), 3.0, true)
	_anz.draw_polyline(PackedVector2Array([m + Vector2(0, -8), m + Vector2(0, 8)]), Color(1, 1, 1, 0.8), 2.0)
	var k := clampf(kipp, -1.0, 1.0)
	_anz.draw_circle(m + Vector2(k * br * 0.5, k * k * 14.0), 10.0, Color(0, 0, 0, 0.5))
	_anz.draw_circle(m + Vector2(k * br * 0.5, k * k * 14.0), 8.0, farbe)
	var halt := 0.0                                          # the side to hold: against the tipping
	if ph in ["knarrt", "dreht"]:
		halt = -float(DREH_SEITE[gedreht])
	elif rot > 0.4:
		halt = -signf(kipp)
	for s in [-1.0, 1.0]:
		var an_: bool = halt == float(s)
		var o := m + Vector2(float(s) * (br * 0.5 + 34.0), 10.0)
		var gr := 20.0 if an_ else 12.0
		if an_:
			gr += 4.0 * sin(kit.uhr * 9.0)
		var drei := PackedVector2Array([o + Vector2(float(s) * gr, 0), o + Vector2(-float(s) * gr * 0.6, -gr), o + Vector2(-float(s) * gr * 0.6, gr)])
		_anz.draw_colored_polygon(drei, Color(1.0, 0.82, 0.3, 0.95) if an_ else Color(1, 1, 1, 0.25))
