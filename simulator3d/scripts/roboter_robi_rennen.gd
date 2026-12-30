extends RefCounted
const BEIDE := [-1, 1]
var TS := [0.27, 0.21]               # s: ein Fuss am Boden (bei 0 und bei V_REF)
var TF := [0.06, 0.12]               # s: beide in der Luft
const V_REF := 2.5
var HOEHE := [0.95, 0.94]            # m: Schwerpunkt beim Aufsetzen und Abheben
var HALB := 0.075                    # m: halber Abstand der Fussspuren
var HUB := [0.08, 0.22]              # m: so hoch hebt er den Fuss
var RATE_AUF := 0.9                  # m/s² schneller
var RATE_AB := 1.3                   # m/s² langsamer
const V_AN := 0.65                     # m/s: ab diesem Geh-Tempo springt er in den Lauf
const AN_HANG := 3.5                   # s: am Hang geht er langsamer; danach genügt …
const V_AN_HANG := 0.38                # m/s
const V_AUS := 0.7                     # m/s: so langsam geht er wieder
const V_MAX := 2.5
const DREH_MAX := 1.0
const QUER_MAX := 1.3
const AN_MAX := 10.0                   # s: länger versucht er nicht, in den Lauf zu kommen
const UNEBEN := 0.035                  # m: grössere Absätze läuft er nicht an
const STEIL := 0.985                   # Normale y: rund 10°
var K_AUF := 1100.0
var D_AUF := 130.0
var K_ARM := 1.0

var G := 9.81
var FORM := 0.6                        # Kraftprofil sin^FORM: flacher als ein Sinus, das Knie kommt mit weniger Moment aus
var LEHNE := 4.0                       # ° nach vorne bei V_REF
var GLATT := 0.012                     # s Glättung des Dralls der Glieder
var MO_MAX := 0.12                     # m: so weit am Schwerpunkt vorbei darf die Bodenkraft
var K_P := 0.8
var K_H := 3.0
var GL := 1.0
var K_G := 500.0
var KURVE := 1.0
var D_G := 16.0
var _Lg := Vector3.ZERO
var LERN_N := 0.15
var m
var b = null
var fertig := false
var gescheitert := false
var phase := ""
var grund := ""
var soll_v := Vector3.ZERO
var ist_v := Vector3.ZERO
var halt := false
var art := ""                          # an | lauf | aus
var teil := ""                         # stand | flug
var schritte := 0
var t := 0.0
var yaw := 0.0
var stand_s := 1
var Ts := 0.25
var Tf := 0.07
var h_td := 0.94
var by := 0.0                          # Boden unter dem Standfuss
var bn := Vector3.UP
var schwung := {}                      # Bein -> {p (gegen Schwerpunkt, Laufrichtung), y, t, F}
var info := {}
var korr := Vector3.ZERO
var _L_alt := Vector3.ZERO
var _L_da := false
var _dL := Vector3.ZERO
var _vs := Vector3.ZERO                # Summe des Tempos über einen Doppelschritt
var _vt := 0.0
var _nick := 0.0                       # gelernt: so viel mehr lehnt er sich vor
var _ns := 0.0
var _landung := {}


func _init(modell) -> void:
	m = modell


func start(bewegung) -> void:
	b = bewegung
	fertig = false
	gescheitert = false
	halt = false
	grund = ""
	art = "an"
	phase = "läuft an"
	schritte = 0
	t = 0.0
	korr = Vector3.ZERO
	_nick = 0.0

func _bremsrate(H: Basis) -> float:
	"""downhill he brakes more gently (measured: 8° down at 1.3 m/s² he fell in 2 of 12 stops)"""
	var faellt := maxf(0.0, (bn.x * H.x.x + bn.z * H.x.z) / bn.y)
	return RATE_AB * clampf(1.0 - 2.5 * faellt, 0.5, 1.0)


func _will_aus() -> bool:
	return halt or soll_v.x < V_AUS


func stopp() -> void:
	halt = true


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func sohle(s: int) -> Vector3:
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func step(dt: float) -> void:
	G = m.schwere()
	match art:
		"an":
			_anlauf(dt)
		"lauf":
			_lauf(dt)
		_:
			b.step(dt)


func _anlauf(dt: float) -> void:
	b.gehen = true
	b.soll_v = Vector3(1.0, soll_v.y, 0)
	b.step(dt)
	if b.umgefallen:
		_sturz()
		return
	t += dt
	if not halt and b.grund != "":
		_bremse(b.grund)
	elif not halt and t > AN_MAX:
		_bremse("Kommt hier nicht in Schwung")
	if halt or soll_v.x < V_AUS:
		b.gehen = not halt
		b.soll_v = Vector3.ZERO
		_aus()
		return
	if b.phase == "ss" and b.t > b.T_ss * 0.45 and b.ist_v.x > (V_AN if t < AN_HANG else V_AN_HANG) and b._eilt < 0.3:
		art = "lauf"
		phase = "rennt"
		teil = "stand"
		stand_s = b.stand_s
		yaw = b.yaw
		ist_v = Vector3(b.ist_v.x, b.ist_v.y, 0)
		_takt()
		by = b._by[stand_s]
		bn = b._bn[stand_s]
		_voraus(Basis(Vector3.UP, yaw))
		if halt:                                               # vorne ist kein Platz zum Rennen: er geht weiter
			b.gehen = false
			_aus()
			return
		t = Ts * 0.35
		schwung = {}
		_hebt(-stand_s)
		schwung[-stand_s]["t"] = 0.12
		_L_da = false
		_dL = b._dL


func _aus() -> void:
	art = "aus"
	phase = "geht wieder"
	fertig = true


func _sturz() -> void:
	gescheitert = true
	phase = "gestürzt"
	art = "aus"
	b.umgefallen = true
	for s in m.bein:
		m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


func uebergib(_bewegung) -> bool:
	return fertig and not gescheitert


func _takt() -> void:
	var q := clampf(absf(ist_v.x) / V_REF, 0.0, 1.2)
	Ts = lerpf(TS[0], TS[1], q)
	Tf = lerpf(TF[0], TF[1], q)
	h_td = lerpf(HOEHE[0], HOEHE[1], q)


func _hebt(s: int) -> void:
	var H := Basis(Vector3.UP, yaw)
	var F: Transform3D = m.fuss_xf(s)
	var so := sohle(s)
	var c: Vector3 = m.com()
	schwung[s] = {"p": H.inverse() * flach(so - c), "y": so.y, "t": 0.0, "F": H.inverse() * F.basis.orthonormalized()}
	m.bein[s]["art"] = "lage"


func _profil(x: float) -> float:
	return pow(sin(PI * clampf(x, 0.0, 1.0)), FORM)


func _phi(t0: float, A: float, h: float) -> Vector4:
	"""linear map of (distance from the foot, speed) over the rest of the stance: x'' = F(t) / (M h) · x"""
	var n := 10
	var d := (Ts - t0) / n
	var x1 := 1.0
	var v1 := 0.0
	var x2 := 0.0
	var v2 := 1.0
	for i in range(n):
		var a := A * _profil((t0 + (i + 0.5) * d) / Ts) / h
		x1 += v1 * d * 0.5
		x2 += v2 * d * 0.5
		v1 += a * x1 * d
		v2 += a * x2 * d
		x1 += v1 * d * 0.5
		x2 += v2 * d * 0.5
	return Vector4(x1, x2, v1, v2)


func _schub(t0: float, vy: float, ziel_vy: float) -> float:
	"""amplitude (m/s²) of the half sine so that the mass leaves the ground with ziel_vy"""
	var rest := Ts - t0
	var flaeche := 0.0
	for i in range(12):
		flaeche += _profil((t0 + (i + 0.5) * rest / 12.0) / Ts) * rest / 12.0
	return (ziel_vy - vy + G * rest) / maxf(flaeche, 0.02)


func _lauf(dt: float) -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	if P.basis.y.y < 0.6 or c.y - by < 0.62:
		_sturz()
		return
	t += dt
	_drall(c, v, dt)
	var sv := Vector3.ZERO if _will_aus() else Vector3(minf(soll_v.x, V_MAX), 0, 0)
	sv.y = clampf(soll_v.y, -DREH_MAX, DREH_MAX)
	sv.y = clampf(sv.y, -QUER_MAX / maxf(ist_v.x, 0.5), QUER_MAX / maxf(ist_v.x, 0.5))
	var H0 := Basis(Vector3.UP, yaw)
	ist_v.x = move_toward(ist_v.x, sv.x, (RATE_AUF if sv.x > ist_v.x else _bremsrate(H0)) * dt)
	ist_v.y = move_toward(ist_v.y, sv.y, 1.5 * dt)
	yaw += ist_v.y * dt
	_takt()
	var H := Basis(Vector3.UP, yaw)
	_vs += H.inverse() * flach(v) * dt
	_vt += dt
	_ns += (asin(clampf(-(H.inverse() * P.basis.y).x, -1.0, 1.0)) + deg_to_rad(LEHNE) * clampf(ist_v.x / V_REF, 0.0, 1.0)) * dt
	# der Boden als schiefe Ebene durch den Standfuss: Höhe und Steigen zählen gegen sie
	var unten := sohle(stand_s) if teil == "stand" else c
	var bh := by - (bn.x * (c.x - unten.x) + bn.z * (c.z - unten.z)) / bn.y
	var steigt := -(bn.x * v.x + bn.z * v.z) / bn.y
	var h := maxf(c.y - bh, 0.5)
	var vyb := v.y - steigt
	var vy_ab := G * Tf * 0.5
	var A0 := _schub(0.0, -vy_ab, vy_ab)
	var ph0 := _phi(0.0, A0, h_td - 0.02)
	var vl := HALB * ph0.z / (1.0 + ph0.w)                     # seitwärts pendelt er mit diesem Tempo
	var rest_td := 0.0                                         # Zeit bis zum nächsten Aufsetzen
	var c_td := c                                              # dort ist der Schwerpunkt dann
	var v_td := v
	if teil == "stand":
		var rest := maxf(Ts - t, 0.0)
		var vy_ziel := clampf(vy_ab + (h_td - h - (vyb + vy_ab) * rest * 0.5) * K_H, 0.1, 0.9)
		var A := clampf(_schub(t, vyb, vy_ziel), 0.0, 3.2 * G)
		var ph := _phi(t, A, h)
		var ve := Basis(Vector3.UP, yaw + ist_v.y * (rest + Tf * 0.5)) * Vector3(ist_v.x + korr.x, 0, -stand_s * vl)
		var p0 := flach(sohle(stand_s))
		var wird := flach(c - p0) * ph.z + flach(v) * ph.w
		var p := p0 - (ve - wird) * (ph.z / (ph.z * ph.z + K_P))
		_standbein(c, v, P, H, p, A * _profil(t / Ts) * m.total_mass)
		var ab := flach(c - p0) * ph.x + flach(v) * ph.y + p0
		rest_td = rest + Tf
		v_td = wird
		c_td = ab + v_td * Tf
		if t >= Ts or (t > Ts * 0.7 and not m.fuss_kontakt(stand_s)):
			teil = "flug"
			t = 0.0
			_hebt(stand_s)
			stand_s = -stand_s                                 # der nächste
			info["ab_v"] = v
			info["ab_h"] = h
	if teil == "flug":
		var y0 := (float(_landung.get("y", by)) + h_td)
		var fall := v.y * v.y + 2.0 * G * (c.y - y0)
		rest_td = (v.y + sqrt(maxf(fall, 0.0))) / G if fall > 0.0 else 0.0
		c_td = flach(c) + flach(v) * rest_td
		v_td = flach(v)
	# Trittstelle des nächsten Fusses: so, dass er am Ende des Stands das gewünschte Tempo hat
	var s := stand_s if teil == "flug" else -stand_s
	var H1 := Basis(Vector3.UP, yaw + ist_v.y * rest_td)
	var ve1 := Basis(Vector3.UP, yaw + ist_v.y * (rest_td + Ts + Tf * 0.5)) * Vector3(ist_v.x + korr.x, 0, -s * vl)
	var d := (ve1 - flach(v_td) * ph0.w) / ph0.z               # Schwerpunkt gegen Fuss
	var r := H1.inverse() * -d
	r.x = clampf(r.x, -0.35, 0.5)
	var zo := ist_v.x * ist_v.y / G * h_td                     # in der Kurve treten beide Füsse weiter aussen auf
	r.z = zo + s * clampf(s * (r.z - zo), -0.02, 0.35)
	_boden(flach(c_td) + H1 * r, dt)
	info["r"] = r
	_schwung(s, r, rest_td, c, v, P, H, H1, dt)
	# das andere Bein (nur im Flug: gerade abgehoben) zielt auf den übernächsten Tritt
	if teil == "flug":
		_schwung(-s, Vector3(ist_v.x * Ts * 0.5, 0, zo - s * HALB), rest_td + Ts + Tf, c, v, P, H, H1, dt)
		if m.fuss_kontakt(s) and (rest_td < 0.05 or t > Tf * 0.5) or t > 0.4:
			_landet(s, H, v)
	_arme(dt)


func _boden(o: Vector3, _dt: float) -> void:
	var q: Dictionary = m.strahl(Vector3(o.x, by + 0.6, o.z), Vector3(o.x, by - 0.6, o.z))
	if q.is_empty():
		_landung = {"y": by, "n": Vector3.UP}
	else:
		_landung = {"y": q["position"].y, "n": q["normal"]}


func _voraus(H: Basis) -> void:
	"""once per step: is the ground on his way (the arc he runs) fit for running, as far as he needs to stop?"""
	if halt:
		return
	var weit := ist_v.x * ist_v.x / (2.0 * _bremsrate(H)) + ist_v.x * 0.6 + 0.5
	var p := sohle(stand_s)
	var r := H.x
	var y := by
	var n0 := bn
	for i in range(int(weit / 0.12)):
		p += r * 0.12
		r = r.rotated(Vector3.UP, ist_v.y * 0.12 / maxf(ist_v.x, 0.5))
		var q: Dictionary = m.strahl(Vector3(p.x, y + 0.7, p.z), Vector3(p.x, y - 0.7, p.z))
		if q.is_empty():
			_bremse("Lücke voraus")
			return
		var n: Vector3 = q["normal"]
		var soll := -(n0.x * r.x + n0.z * r.z) / n0.y * 0.12
		var knick := -(n.x * r.x + n.z * r.z) / maxf(n.y, 0.2) * 0.12
		var dy: float = q["position"].y - y
		if dy > maxf(maxf(soll, knick), 0.0) + UNEBEN or dy < minf(minf(soll, knick), 0.0) - UNEBEN:
			_bremse("Boden voraus zu uneben zum Rennen")
			return
		if n.y < STEIL:
			_bremse("Boden voraus zu steil zum Rennen")
			return
		y = q["position"].y
		n0 = n


func _bremse(why: String) -> void:
	grund = why
	halt = true


func _landet(s: int, H: Basis, v: Vector3) -> void:
	teil = "stand"
	info["flug"] = t
	info["td_v"] = v
	t = 0.0
	stand_s = s
	by = _landung["y"]
	bn = _landung["n"]
	schwung.erase(s)
	m.bein[s]["art"] = "moment"
	m.bein[s]["reib"] = 3.0
	schritte += 1
	if schritte % 2 == 0:
		if _vt > 0.2:
			var f := ist_v.x - _vs.x / _vt
			if absf(f) < 0.5:
				korr.x = clampf(korr.x + f * 0.15, -0.3, 0.3)
			info["v"] = _vs / _vt
			_nick = clampf(_nick - _ns / _vt * LERN_N, -0.25, 0.25)
		_vs = Vector3.ZERO
		_vt = 0.0
		_ns = 0.0
	_voraus(H)
	if _will_aus() and ist_v.x <= V_AUS and (H.inverse() * v).x < V_AUS + 0.25:
		_ins_gehen(s)


func _ins_gehen(s: int) -> void:
	"""hands over in the moment a foot has landed: the walk goes on in single support on it"""
	b._stand()
	b.phase = "ss"
	b.t = 0.0
	b.stand_s = s
	b.yaw = yaw
	b.gehen = not halt
	b.soll_v = Vector3(0.4, 0, 0) if b.gehen else Vector3.ZERO
	b.ist_v = Vector3(ist_v.x, ist_v.y, 0)
	b.T_ss = b.SS[0]
	b.T_ds = b.DS[0]
	b._b = by
	b._by = {-1: by, 1: by}
	b._h = m.com().y - by
	b.schwung = {"p": sohle(-s), "F": m.fuss_xf(-s), "tick": 0}
	m.bein[-s]["art"] = "lage"
	_aus()


func _drall(c: Vector3, v: Vector3, dt: float) -> void:
	var L := Vector3.ZERO
	_Lg = Vector3.ZERO
	for i in range(m.bodies.size()):
		if int(m.bodies[i]["side"]) == 0:
			_Lg += (m.mitte_von(i) - c).cross(m.tempo_von(i) - v) * m.masse_von(i) + m.drall_von(i)
			continue
		L += (m.mitte_von(i) - c).cross(m.tempo_von(i) - v) * m.masse_von(i) + m.drall_von(i)
	_Lg += L
	if _L_da:
		_dL = _dL.lerp(((L - _L_alt) / dt).limit_length(300.0), minf(1.0, dt / GLATT))
	_L_alt = L
	_L_da = true


func _in_sohle(s: int, q: Vector3) -> Vector3:
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := flach(q - o)
	var rand := 0.012 + clampf((1.0 - F.basis.y.dot(bn)) * 4.0, 0.0, 0.03)
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + F.basis.x * clampf(d.dot(x), -lx, lx) + F.basis.z * clampf(d.dot(z), -lz, lz)


func _standbein(c: Vector3, _v: Vector3, P: Transform3D, H: Basis, p: Vector3, fz: float) -> void:
	var q := (H * Basis(Vector3.RIGHT, -atan(ist_v.x * ist_v.y / G) * KURVE) * Basis(Vector3.BACK, _nick - deg_to_rad(LEHNE) * clampf(ist_v.x / V_REF, 0.0, 1.0)) * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = m.dreh_von(m.becken)
	var Mo := e * K_AUF - om * D_AUF
	Mo.y = e.y * 300.0 - om.y * 35.0
	Mo += _dL
	var Mg := e * K_G - _Lg * D_G
	Mo = Mo.lerp(Vector3(Mg.x, Mo.y, Mg.z), GL)
	var g := fz * MO_MAX                                         # mehr als so weit am Schwerpunkt vorbei drückt er nicht
	Mo = Vector3(clampf(Mo.x, -g, g), clampf(Mo.y, -fz * 0.04, fz * 0.04), clampf(Mo.z, -g, g))
	var pp := _in_sohle(stand_s, p)
	var h := maxf(c.y - pp.y, 0.4)
	var f := flach(c - pp) * (fz / h) + Vector3(Mo.z, 0, -Mo.x) * (-1.0 / h) * -1.0
	f = f.limit_length(fz * 0.7)
	f.y = fz
	info["p"] = pp
	info["fz"] = fz
	info["Mo"] = Mo
	_momente(stand_s, f, pp, Mo.y)


func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
	var L: Dictionary = m.bein[s]
	var kr := f
	var mo := wo.cross(f) + Vector3(0, my, 0)
	for k in range(5, -1, -1):
		var bi: int = L["bi"][k]
		var sv: Dictionary = m.servos[L["si"][k]]
		var g := Vector3(0, -G * m.masse_von(bi), 0)
		kr += g
		mo += m.mitte_von(bi).cross(g)
		var pa: Transform3D = m.frame_of(sv["parent"])
		var ax: Vector3 = pa.basis * (sv["axis"] as Vector3)
		var o: Vector3 = m.frame_of(bi).origin
		var tau := -(mo - o.cross(kr)).dot(ax)
		var rel: float = (m.dreh_von(bi) - m.dreh_von(sv["parent"])).dot(ax)
		tau -= rel * 1.0
		if k == 3 and float(sv["angle"]) > -4.0:
			tau -= (float(sv["angle"]) + 4.0) * 12.0
		L["tau"][k] = tau


func _schwung(s: int, r: Vector3, rest: float, c: Vector3, v: Vector3, P: Transform3D, H: Basis, H1: Basis, dt: float) -> void:
	if not schwung.has(s):
		return
	var S: Dictionary = schwung[s]
	S["t"] += dt
	var T: float = S["t"] + rest
	var a := clampf(float(S["t"]) / maxf(T, 0.01), 0.0, 1.0)
	var vr := H.inverse() * flach(v)
	var a2 := a * a
	var a3 := a2 * a
	var p0: Vector3 = S["p"]
	var o := p0 * (2 * a3 - 3 * a2 + 1) + (-vr * T) * (a3 - 2 * a2 + a) + r * (3 * a2 - 2 * a3) + (-vr * T * 0.9) * (a3 - a2)
	var auf := pow(sin(PI * pow(a, 0.8)), 2.0)
	var q := flach(c) + H * o
	var bod: float = _landung.get("y", by)
	q.y = lerpf(S["y"], bod - 0.012, a2 * (3.0 - 2.0 * a)) + lerpf(HUB[0], HUB[1], clampf(ist_v.x / V_REF, 0, 1)) * auf
	var n: Vector3 = _landung.get("n", Vector3.UP)
	var x := (H1.x - n * H1.x.dot(n)).normalized()
	var R := Basis(x, n, x.cross(n)) * Basis(Vector3.BACK, deg_to_rad(-35.0 * auf * clampf(ist_v.x / V_REF, 0, 1)))
	R = (H * (S["F"] as Basis)).orthonormalized().slerp(R.orthonormalized(), clampf(a / 0.5, 0.0, 1.0))
	var F := Transform3D(R, q + R * Vector3(-(m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, m.u("fuss_hoehe"), 0))
	var w: Array = m.bein_ik(s, P.affine_inverse() * F)
	for k in range(6):
		m.servos[m.bein[s]["si"][k]]["target"] = w[k]


func _arme(dt: float) -> void:
	var q := clampf(ist_v.x / V_REF, 0.0, 1.0)
	var d: float = float(m.servos[m.bein[1]["si"][2]]["angle"]) - float(m.servos[m.bein[-1]["si"][2]]["angle"])
	var zi := {"skl": K_ARM * d * 0.7, "skr": -K_ARM * d * 0.7, "sxl": 10.0, "sxr": 10.0, "szl": 0.0, "szr": 0.0, "ell": lerpf(40, 85, q), "elr": lerpf(40, 85, q),
			"hdl": 0.0, "hdr": 0.0, "tz": 0.0, "tk": -6.0 * q, "ay": 0.0, "ah": 3.0 * q}
	for k in zi:
		var sv: Dictionary = m.servos[m.servo_index(k)]
		var x := float(sv["target"])
		sv["target"] = x + clampf((zi[k] - x) * minf(1.0, dt * 20.0), -450.0 * dt, 450.0 * dt)
