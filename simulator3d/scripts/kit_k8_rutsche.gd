extends "res://scripts/kit_k8_szene.gd"
## Kapitel 8, Station 5: der Rand bricht, und alle drei rutschen das Geröll hinunter (15–20 s). Links / rechts weicht man den Felsen
## aus; die Kamera bleibt hinter der Figur. Lia rutscht voraus und zeigt so den Weg, sie kommt immer sicher unten an. Maggie bleibt
## nach der Geschichte (kit_k8_daten.gd, H2) oben, bellt und geht über das Felsband (Station 6); MAGGIE_RUTSCHT = true: sie rutscht mit.
## Ein Fels bremst und schüttelt; beim dritten (FEHLER) wird es kurz dunkel, und man steht wieder oben. Kindermodus: langsamer, die
## Felsen schieben einen von selbst vorbei, und niemand muss zurück.

const Streu = preload("res://scripts/boden_streu.gd")
const ZIEL_S := 17.0                   # s from the top to the bottom without a bump
const KINDER_TEMPO := 0.8
const ANLAUF_S := 2.2                  # s until the full speed
const QUER_V := 4.6                    # m/s to the side
const QUER_A := 15.0                   # m/s²: how quickly the side changes
const BREIT := 4.6                     # m: half the width one slides on
const FELS_R := 0.95                   # m: so near (sideways) one bumps into a rock
const FELS_TIEF := 0.8                 # m along the way
const FELS_DAZU := [[22.5, 1.7], [35.0, 1.6], [57.5, 1.6]]   # [m, m to the right]: rocks of the scene between those of the valley
const FEHLER := 3                      # bumps until one is back at the top
const BRUCH_S := 1.3                   # s the edge breaks
const SCHONZEIT := 1.4                 # s after a bump nothing counts
const MAGGIE_RUTSCHT := false          # the texts of station 5 / 6: she goes round it above and gets stuck on the ledge
const LIA_VOR := 5.5                   # m ahead
const SITZ := 0.42                     # m: so much lower the body sits

var pts := PackedVector3Array()        # the way down, every metre (world, y on the ground)
var L := 70.0
var s := 0.0
var q := 0.0                           # m to the right of the way
var vq := 0.0
var v := 0.0
var stoss := 0                         # bumps
var _schon := 0.0
var felsen: Array = []                 # [s, q, built by the scene?]
var _y := 0.0
var _vy := 0.0
var _st_t := 0.0
var _lia_s := 0.0
var _lia_q := 0.0
var _hund_s := 0.0
var _hund_q := 0.0
var _kugeln: Array = []                # rolling stones: {n, s, q, v, r}
var _rand: Array = []
var _gebaut := false
var _kipp := 0.0
var _gerufen := 0                      # rocks that were called out


func _init(regeln) -> void:
	super(regeln)
	id = "rutsche"


func _gel():
	return load("res://scripts/kit_k8_gelaende.gd") if ResourceLoader.exists("res://scripts/kit_k8_gelaende.gd") else null


func _masse() -> void:
	if not pts.is_empty():
		return
	var oben: Vector2 = r.ort("rutsch_oben")
	var unten: Vector2 = r.ort("rutsch_unten")
	var P := PackedVector2Array([oben])
	var g = _gel()
	if g != null:                                            # the trail leads down the gully
		var pf: PackedVector2Array = g.pfad
		var i0: int = _naechst(pf, oben)
		var i1: int = _naechst(pf, unten)
		for i in range(i0 + 2, i1 - 1):
			P.append(pf[i])
	P.append(unten)
	for k in range(4):                                       # rounder
		for i in range(1, P.size() - 1):
			P[i] = (P[i - 1] + P[i] * 2.0 + P[i + 1]) * 0.25
	var c := Curve2D.new()
	for p in P:
		c.add_point(p)
	L = c.get_baked_length()
	var n := int(ceil(L))
	for i in range(n + 1):
		pts.append(w3(c.sample_baked(L * i / n)))
	L = 0.0
	for i in range(pts.size() - 1):
		L += flach(pts[i + 1] - pts[i]).length()
	for p in orte().reihe("rutsch_fels"):
		var w := w3(p)
		var bs := 0.0
		var bd := INF
		for i in range(pts.size()):
			var dd := flach(pts[i] - w).length()
			if dd < bd:
				bd = dd
				bs = float(i) * L / (pts.size() - 1)
		var e := _bei(bs)
		felsen.append([bs, (w - (e[0] as Vector3)).dot(rechts(e[1])), false])
	for x in FELS_DAZU:
		felsen.append([float(x[0]) / 86.4 * L, float(x[1]), true])
	felsen.sort_custom(func(x, y): return float(x[0]) < float(y[0]))


static func _naechst(pf: PackedVector2Array, p: Vector2) -> int:
	var b := 0
	var bd := INF
	for i in range(pf.size()):
		var dd := p.distance_squared_to(pf[i])
		if dd < bd:
			bd = dd
			b = i
	return b


func _bei(m: float) -> Array:
	"""[point (world), direction (flat)] after m metres"""
	var x := clampf(m / maxf(L, 0.1), 0.0, 1.0) * (pts.size() - 1)
	var i := clampi(int(x), 0, pts.size() - 2)
	var a := pts[maxi(0, i - 1)]
	var b := pts[mini(pts.size() - 1, i + 2)]
	return [pts[i].lerp(pts[i + 1], x - i), flach(b - a).normalized()]


func platz(m: float, quer: float) -> Vector3:
	"""on the ground, quer metres to the right of the way"""
	var e := _bei(m)
	var w: Vector3 = (e[0] as Vector3) + rechts(e[1]) * quer
	w.y = boden(w)
	return w


func _grenze(m: float, quer: float) -> float:
	"""inside the gully: never into its rock"""
	quer = clampf(quer, -BREIT, BREIT)
	var g = _gel()
	if g == null:
		return quer
	for i in range(8):
		var p := tal(platz(m, quer))
		if absf(quer) < 0.2 or g.abstand(p.x, p.y) > 0.75:
			break
		quer *= 0.85
	return quer


func sicher(m: float, wunsch: float, abstand := 1.7) -> float:
	"""a side near «wunsch» without a rock from m to m + 7 (Lia, Maggie, the help of the Kindermodus)"""
	for f in felsen:
		if float(f[0]) > m - 1.2 and float(f[0]) < m + 7.0:
			if absf(wunsch - float(f[1])) < abstand:
				var re := _grenze(float(f[0]), float(f[1]) + abstand)
				var li := _grenze(float(f[0]), float(f[1]) - abstand)
				var re_ok := absf(re - float(f[1])) > abstand - 0.25
				var li_ok := absf(li - float(f[1])) > abstand - 0.25
				if re_ok and li_ok:
					wunsch = re if absf(re - wunsch) < absf(li - wunsch) else li
				else:
					wunsch = re if re_ok or not li_ok and absf(re - float(f[1])) > absf(li - float(f[1])) else li
			break
	return _grenze(m, wunsch)


func start() -> void:
	if an:
		return
	_masse()
	an = true
	versuche += 1
	_beginn()


func _beginn() -> void:
	var p := tal(kit.figur.pos())
	s = 0.0
	q = 0.0
	vq = 0.0
	v = 0.0
	stoss = 0
	_schon = 0.0
	_lia_s = -0.8
	_lia_q = 1.5
	_hund_s = -0.3
	_hund_q = -1.3
	_nehmen()
	_y = kit.figur.pos().y
	_vy = 0.0
	if p.distance_to(tal(pts[0])) > 6.0:
		_y = pts[0].y
	_phase("bruch")
	if lia_ok():
		r.lia.modus = "skript"
	_steine_bauen()
	kit.ton("einsturz")
	beben(0.8)
	kit.musik("action")
	ruf("rutsche_los")
	_gerufen = 0
	kit.figur.a.aktion("schreck", BRUCH_S)
	if not MAGGIE_RUTSCHT and hund_da():
		kit.hund.modus = "warten"
		var hw := w3(tal(pts[0] - (_bei(0.0)[1] as Vector3) * 2.6))
		if kit.hund.welt().distance_to(pts[0]) < 2.0:
			kit.hund.setzen_welt(hw)
			kit.hund.modus = "warten"
		bellen(2)
	var d: Vector3 = _bei(0.0)[1]
	for i in range(3):
		staub(pts[0] + rechts(d) * (i - 1) * 1.3 + d * 0.6, 1.3)
	steine(pts[0] + d, d, 3.0)


func _steine_bauen() -> void:
	alles_ganz()
	if _kugeln.is_empty():
		for i in range(3 if handy() else 9):                 # stones that roll along
			var gr := randf_range(0.18, 0.42)
			var n := fels(pts[0], Vector3(gr, gr * randf_range(0.7, 0.95), gr * randf_range(0.8, 1.2)), false)
			n.mesh = Streu.rock_mesh(["block", "round"][i % 2])
			n.material_override = Streu.rock_mat(main, Color(0.5, 0.44, 0.34), false)
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_kugeln.append({"n": n, "s": 0.0, "q": 0.0, "v": 1.0, "r": gr * 0.45})
	if _rand.is_empty():
		var d: Vector3 = _bei(0.0)[1]
		for i in range(2 if handy() else 4):                 # the edge itself
			var n := fels(pts[0], Vector3(randf_range(0.7, 1.2), 0.3, randf_range(0.6, 1.0)))
			n.global_position = pts[0] + rechts(d) * (i - 1.5) * 0.9 + d * 0.7 + Vector3(0, -0.05, 0)
			n.rotation = Vector3(randf_range(-0.1, 0.1), randf() * 3.0, randf_range(-0.1, 0.1))
			_rand.append(n)
	for i in range(_kugeln.size()):
		_kugel_neu(_kugeln[i], -randf_range(0.5, 4.0))
	for n in _rand:
		(n as Node3D).visible = true
		faellt(n, (_bei(0.0)[1] as Vector3) * randf_range(1.0, 2.4) + Vector3(0, randf_range(0.0, 1.0), 0))
	if not _gebaut:
		_gebaut = true
		for f in felsen:
			if bool(f[2]) or teil("rutsch_fels_1") == null:
				var w := platz(float(f[0]), float(f[1]))
				var n := fels(w + Vector3(0, -0.2, 0), Vector3(1.3, 1.25, 1.15), false)
				n.mesh = Streu.rock_mesh("block")
				var vor := teil("rutsch_fels_1")               # the same stone as the rocks of the valley
				for mi in (vor.find_children("*", "MeshInstance3D", true, false) if vor != null else []):
					n.material_override = (mi as MeshInstance3D).material_override
				n.rotation.y = float(f[0])


func _kugel_neu(k: Dictionary, ab: float) -> void:
	k["s"] = s + ab
	k["q"] = randf_range(-BREIT - 1.0, BREIT + 1.0)
	k["v"] = randf_range(0.85, 1.35)


func _kugeln_tick(dt: float) -> void:
	for k in _kugeln:
		var ds := maxf(v, 1.0) * float(k["v"]) * dt
		k["s"] = float(k["s"]) + ds
		if float(k["s"]) > s + 14.0 or float(k["s"]) > L or float(k["s"]) < s - 7.0:
			_kugel_neu(k, -randf_range(3.0, 6.0))
		var n: Node3D = k["n"]
		n.visible = float(k["s"]) > 0.0
		if n.visible:
			var e := _bei(float(k["s"]))
			var w := platz(float(k["s"]), float(k["q"]))
			n.global_position = w + Vector3(0, float(k["r"]) + 0.18 * absf(sin(float(k["s"]) * 2.3 + float(k["q"]))), 0)
			n.global_basis = Basis(-rechts(e[1]), -ds / float(k["r"])) * n.global_basis


func _tick(dt: float, ein: Dictionary) -> Dictionary:
	var e := _bei(s)
	var d: Vector3 = e[1]
	var vorn: Vector3 = _bei(s + 5.0)[1]
	kamera(vorn, dt, 2.7, 0.34, 3.2)             # (at this speed it trails 1.5 m more)
	_schon -= dt
	_st_t -= dt
	match ph:
		"bruch":                                             # the edge gives way under the feet
			var p: Vector3 = kit.figur.pos()
			var z := pts[0]
			var x := p.move_toward(Vector3(z.x, p.y, z.z), 2.4 * dt)
			x.y = move_toward(p.y, boden(x) - SITZ * smoothstep(0.7, BRUCH_S, t), 3.0 * dt)
			figur_an(x, d, 0.0, dt, 5.0)
			_gefaehrten(dt, 0.0)
			if t > BRUCH_S:
				_y = x.y + SITZ
				_phase("rutscht")
				kit.regie.schuetteln(0.5)
		"rutscht":
			var st := stick(ein, vorn)
			var kin: bool = kit.kinder
			var vz := L / ZIEL_S * 1.12 * (KINDER_TEMPO if kin else 1.0) * smoothstep(-0.3, ANLAUF_S, t)
			vz *= 1.0 - 0.6 * smoothstep(L - 6.0, L, s)        # it runs out at the bottom
			v = move_toward(v, maxf(vz, 1.2), 3.6 * dt)
			s += v * dt
			vq = move_toward(vq, clampf(st.x * 1.25, -1.0, 1.0) * QUER_V, QUER_A * dt)
			if kin:
				var zq := sicher(s, q, 1.6)
				if absf(zq - q) > 0.05:                         # past the rock by itself
					vq = move_toward(vq, signf(zq - q) * QUER_V * 0.8, QUER_A * 1.6 * dt)
			var nq := _grenze(s, q + vq * dt)
			if absf(nq - (q + vq * dt)) > 0.001:
				vq *= 0.3
			q = nq
			_rufen()
			_stoss_pruefen()
			_boden_folgen(dt)
			_haltung(_bei(s)[1], dt)
			_gefaehrten(dt, v)
			_kugeln_tick(dt)
			if _st_t <= 0.0:
				_st_t = 0.34 if handy() else 0.15
				var w: Vector3 = kit.figur.pos() + Vector3(0, SITZ + 0.05, 0)
				staub(w - d * 0.5, clampf(v / 5.0, 0.4, 1.1))
				if randf() < 0.5:
					steine(w + d * 0.4, d + Vector3(0, 0.5, 0), 1.0 + v * 0.4)
				kit.regie.schuetteln(0.12 + 0.03 * v)
				if randf() < 0.3:
					kit.ton("klettern")
			_fov = lerpf(_fov, clampf(v * 1.4, 0.0, 7.0), dt * 2.0)
			if s >= L - 0.05:
				_unten()
	return nur_schauen()


func _boden_folgen(dt: float) -> void:
	var w := platz(s, q)
	_vy -= GRAV * dt
	_y += _vy * dt
	if _y <= w.y or absf(_y - w.y) < 0.06:                   # on the scree
		if _vy < -4.0:
			staub(w, 1.0)
			kit.ton("landen")
		_vy = minf(0.0, (w.y - _y) / maxf(dt, 0.001)) if _y < w.y else -v * 0.35
		_y = w.y
	figur_an(Vector3(w.x, _y - SITZ, w.z), _bei(s + 1.0)[1], 0.0, dt, 5.0)


func _haltung(d: Vector3, dt: float) -> void:
	"""sitting back, the feet ahead in the scree, the hands out"""
	var g: Vector3 = kit.figur.pos() + Vector3(0, SITZ, 0)
	var re := rechts(d)
	_ik = _rutsch_ik(g, d, s)
	_kipp = lerpf(_kipp, clampf(vq / QUER_V, -1.0, 1.0), dt * 6.0)
	_kipp_bild = _kipp * 0.045
	_ik["h0"] += re * _kipp * 0.12
	_ik["h1"] += re * _kipp * 0.12


func _rutsch_ik(g: Vector3, d: Vector3, m: float) -> Dictionary:
	var re := rechts(d)
	var o := {}
	for i in range(2):
		var sg := 1.0 if i == 1 else -1.0
		var f := g + d * (0.6 + 0.07 * sin(m * 1.9 + i * 2.0)) + re * 0.13 * sg
		f.y = boden(f) + 0.03
		o["f%d" % i] = f
		o["h%d" % i] = g + re * 0.5 * sg - d * 0.12 + Vector3(0, 0.42 + 0.08 * sin(m * 2.6 + i * 1.7), 0)
	return o


func _spaet(_dt: float) -> void:
	if ph != "rutscht":
		return
	if str(kit.figur.zustand) == "k8":
		kit.figur.a.body_root.rotation.x = 0.3
		kit.figur.a.body_root.rotation.z = -_kipp * 0.25
	if lia_ok():
		var a = r.lia.a
		if a.anim != null:
			a.body_root.rotation.x = 0.3
			var e := _bei(_lia_s)
			var x := _rutsch_ik((a as Node3D).global_position + Vector3(0, SITZ, 0), e[1], _lia_s + 0.7)
			var ik := {}
			for k in x:
				ik[k] = [x[k], 1.0]
			a.anim.ik = ik
			a.anim.ik_spaet()
			a.anim.ik = {}


func _rufen() -> void:
	"""Lia calls the side for every second rock that lies in the way, in time"""
	if _gerufen >= felsen.size():
		return
	var f: Array = felsen[_gerufen]
	if float(f[0]) - s > v * 1.7:
		return
	_gerufen += 1
	if _gerufen == 1:
		ruf("rutsche_fels")
	elif _gerufen % 2 == 0 and absf(float(f[1]) - q) < 1.5:
		ruf("rutsche_rechts" if sicher(float(f[0]), q) > float(f[1]) else "rutsche_links")


func _stoss_pruefen() -> void:
	for f in felsen:
		var ds: float = float(f[0]) - s
		if absf(ds) > FELS_TIEF or absf(float(f[1]) - q) > FELS_R:
			continue
		var weg := 1.0 if q >= float(f[1]) else -1.0
		if absf(_grenze(s, float(f[1]) + weg * FELS_R) - float(f[1])) < FELS_R - 0.2:
			weg = -weg                                      # (no room on this side)
		if kit.kinder:
			vq = weg * QUER_V
			q = _grenze(s, move_toward(q, float(f[1]) + weg * FELS_R, 0.12))
			return
		if _schon > 0.0:
			return
		stoss += 1
		_schon = SCHONZEIT
		vq = weg * QUER_V * 0.9
		v *= 0.45
		beben(0.9)
		kit.ton("landen")
		kit.ton("greifen")
		var w: Vector3 = kit.figur.pos() + Vector3(0, SITZ + 0.3, 0)
		staub(w, 1.2)
		steine(w, Vector3.UP, 2.5)
		kit.figur.a.aktion("schreck", 0.6)
		if stoss >= FEHLER:
			_sturz()
		elif stoss == 1:
			ruf("rutsche_treffer")
		return


func _gefaehrten(dt: float, tempo: float) -> void:
	"""Lia ahead (she shows the way), Maggie beside her: safely past every rock"""
	var soll := minf(s + LIA_VOR, L + 1.5)
	if tempo > 0.0:
		_lia_s = move_toward(_lia_s, soll, (tempo + 1.6) * dt) if _lia_s < soll else _lia_s + 0.3 * tempo * dt
	_lia_q = move_toward(_lia_q, sicher(_lia_s, 0.9 if _lia_q >= 0.0 else -0.9), 3.4 * dt)
	var e := _bei(_lia_s)
	var w := platz(maxf(_lia_s, 0.0), _lia_q) + (e[1] as Vector3) * minf(_lia_s, 0.0)
	var sitz := SITZ if tempo > 0.0 else 0.0
	w.y = boden(w) - sitz
	lia_an(w, e[1], 0.0, dt)
	if not MAGGIE_RUTSCHT:
		return
	var hz := minf(s + LIA_VOR * 0.55, L + 0.6)
	if tempo > 0.0:
		_hund_s = move_toward(_hund_s, hz, (tempo + 1.3) * dt) if _hund_s < hz else _hund_s
	_hund_q = move_toward(_hund_q, sicher(_hund_s, -_lia_q, 1.4), 3.8 * dt)
	var e2 := _bei(_hund_s)
	var w2 := platz(maxf(_hund_s, 0.0), _hund_q) + (e2[1] as Vector3) * minf(_hund_s, 0.0)
	w2.y = boden(w2)
	maggie_an(w2, e2[1], tempo * 0.8, dt)


func _unten() -> void:
	an = false
	_regie_zurueck()
	_aufraeumen_unten()
	kit.ton("landen")
	kit.musik("explore")
	staub(kit.figur.pos(), 1.3)
	r.fertig(id)


func _aufraeumen_unten() -> void:
	var e := _bei(L)
	var w := platz(L, q)
	_lassen(w, e[1])
	kit.figur.a.aktion("landung", 0.6, {"s": 0.8, "klein": false})
	if lia_ok():
		r.lia.a.body_root.rotation.x = 0.0
		var lw := platz(L, clampf(_lia_q, -1.6, 1.6)) + (e[1] as Vector3) * 1.4
		if absf(boden(lw) - w.y) > 0.6 or flach(lw - w).length() < 0.9:
			lw = neben(w, 1.4)
		lia_frei(tal(lw))
	if MAGGIE_RUTSCHT:
		maggie_frei(neben(w, 1.2))
	for k in _kugeln:
		(k["n"] as Node3D).visible = false


func sofort() -> void:
	_masse()
	an = false
	_blende = -1.0
	_haltung_weg()
	_regie_zurueck()
	alles_ganz()
	for n in _rand:
		(n as Node3D).visible = false
	q = 0.0
	_lia_q = 1.4
	_aufraeumen_unten()
	kit.musik("explore")


func zurueck() -> void:
	"""back at the top: a breath, then the scree slides again"""
	_haltung_weg()
	var d: Vector3 = _bei(0.0)[1]
	_lassen(w3(tal(pts[0] - d * 0.6)), d)
	kit.regie.hinter_figur()
	kit.regie.yaw = atan2(-d.x, -d.z)
	an = true
	_beginn()


func abbrechen() -> void:
	super()
	if lia_ok():
		r.lia.a.body_root.rotation.x = 0.0
	for k in _kugeln:
		(k["n"] as Node3D).visible = false


func info() -> Dictionary:
	var o := super()
	o.merge({"s": snappedf(s, 0.1), "L": snappedf(L, 0.1), "q": snappedf(q, 0.01), "v": snappedf(v, 0.1), "stoss": stoss})
	return o
