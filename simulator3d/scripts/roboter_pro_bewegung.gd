extends "res://scripts/roboter_klassisch_bewegung.gd"
## Roboter-Labor «Vierbeiner Pro»: Bein-Rechnung, Füsse, Gangarten, Rückenlage (roboter_pro_modell.gd, Besitzer 23.12.2026).
## Alles in Metern. Die Füsse rechnen in einem waagrechten Rahmen (Blickrichtung des Körpers); «lage» = +1 normal, −1 auf dem Rücken:
## dort zeigen dieselben Beine um 180° geschwungen auf die andere Seite des Körpers, das Knie behält sein Vorzeichen (in der Skizze
## zeigen die Knie dann zur Mitte).
##   hoehe  = Körpermitte über dem Boden, spreiz = Fuss weiter aussen als die Bein-Ebene
##   knie   = [vorne, hinten]: −1 Knie nach vorne, +1 Knie nach hinten (Werk: vorne nach vorne, hinten nach hinten)
## Fuss: schwebt → waagrecht; setzt auf → weich (er legt sich an Schräge oder Stein an); danach hält er genau diese Lage in der
## Welt, während der Unterschenkel darüber schwenkt.

const ARM = preload("res://scripts/roboter_pro_arm.gd")
const POSEN_P := [["stehen", "Stehen"], ["ducken", "Ducken"], ["strecken", "Strecken"], ["liegen", "Liegen"]]
const GAENGE_P := [["schritt", "Schritt"], ["trab", "Trab"], ["krabbeln", "Krabbeln"], ["auto", "Automatisch"]]
const ABLAEUFE_P := [["aufstehen", "Aufstehen"], ["hinlegen", "Hinlegen"]]
const BETA_P := {"schritt": 0.80, "trab": 0.55, "krabbeln": 0.80}
const HOEHE := 0.42                    # Körpermitte im Stand: Oberkante 48 cm
const HOEHE_KRABBELN := 0.15
const WEICH_S := 0.12                  # s nach dem Aufsetzen legt sich der Fuss an

var knie := [-1.0, 1.0]
var lage := 1.0
var arm = null
var fuss_z := {}                       # leg id -> {schwingt, t, liegt}
var wiegen := 0.0                      # 0 … 1: how much the body sways over the standing feet
var umklappen := 0.0                   # > 0: the legs swing through after a fall (s since then)
var umgefallen := 0                    # how often (tests, display)


func _init() -> void:
	hoehe = HOEHE
	spreiz = 0.0
	tempo = 0.15
	schritt_laenge = 0.14
	schritt_hoehe = 0.05
	arm = ARM.new()


func posen() -> Array:
	return POSEN_P


func gaenge() -> Array:
	return GAENGE_P


func ablaeufe() -> Array:
	return ABLAEUFE_P


func gang_werk() -> String:
	return "auto"


# ---- Bein-Rechnung ---------------------------------------------------------------------------------------------------------
static func bein(i: int, s: int) -> String:
	return "%d%s" % [i, "l" if s < 0 else "r"]


func bein_ik(i: int, s: int, a: Vector3, ks := 0.0) -> Array:
	"""[hp, hy, kn] in degrees so that the ankle of this leg is at a (body frame, metres); ks = knee side (0 = as set)"""
	var d: Vector3 = a - m.hip(i, s)
	var zo := s * d.z
	var off: float = m.u("huefte_versatz")
	var L := lage * sqrt(maxf(1.0e-6, d.y * d.y + zo * zo - off * off))
	var th := wrapf(atan2(zo, -d.y) - atan2(off, L), -PI, PI)
	var l1: float = m.u("oberschenkel")
	var l2: float = m.u("unterschenkel")
	var r := clampf(sqrt(d.x * d.x + L * L), absf(l1 - l2) + 0.002, l1 + l2 - 0.0005)
	var k := signf(ks if ks != 0.0 else float(knie[i])) * acos(clampf((r * r - l1 * l1 - l2 * l2) / (2.0 * l1 * l2), -1.0, 1.0))
	var h := rad_to_deg(atan2(d.x, L) - atan2(l2 * sin(k), l1 + l2 * cos(k)))
	return [rad_to_deg(th), _nah_hy(h, i, s), rad_to_deg(k)]


func _nah_hy(h: float, i: int, s: int) -> float:
	"""the same angle, as near as possible to where the hip is now (it turns freely past the body, ± 270°)"""
	var ref: float = m.servos[m.servo_index("hy" + bein(i, s))]["cmd"]
	var best := wrapf(h, -180.0, 180.0)
	for k in [-360.0, 360.0]:
		if absf(best + k) <= 268.0 and absf(best + k - ref) < absf(best - ref):
			return best + k
	return best


func bein_fk(i: int, s: int, hp: float, hy: float, kn: float) -> Vector3:
	"""ankle in the body frame (the same maths as roboter_pro_modell.fk)"""
	var a := deg_to_rad(hy)
	var b := deg_to_rad(hy + kn)
	var l1: float = m.u("oberschenkel")
	var l2: float = m.u("unterschenkel")
	var q := Vector3(l1 * sin(a) + l2 * sin(b), -l1 * cos(a) - l2 * cos(b), s * float(m.u("huefte_versatz")))
	return m.hip(i, s) + Basis(Vector3.RIGHT, deg_to_rad(-s * hp)) * q


func _setze(d: Dictionary, i: int, s: int, a: Vector3, ks := 0.0) -> void:
	var w := bein_ik(i, s, a, ks)
	var id := bein(i, s)
	d["hp" + id] = w[0]
	d["hy" + id] = w[1]
	d["kn" + id] = w[2]
	d["fk" + id] = wrapf(-float(w[1]) - float(w[2]) + (0.0 if lage > 0.0 else 180.0), -180.0, 180.0)      # (only for placing: the sole level)
	d["fn" + id] = clampf(s * float(w[0]), -50.0, 50.0)
	d["fd" + id] = 0.0


func stand_z(extra := 0.0) -> float:
	"""ankle beside the middle of the body (m)"""
	return float(m.u("huefte_z")) + float(m.u("huefte_versatz")) + spreiz + extra


func stand_foot(s: int, h := -1.0) -> Vector3:
	var hh: float = hoehe if h < 0.0 else h
	return Vector3(0, float(m.u("fuss_hoehe")) - hh, s * stand_z())


func spur_gehen() -> float:
	return 2.0 * stand_z()


func set_spur_gehen(v: float) -> void:
	spreiz = clampf(v * 0.5 - float(m.u("huefte_z")) - float(m.u("huefte_versatz")), -0.05, 0.22)


# ---- Haltungen ---------------------------------------------------------------------------------------------------------------
func pose(name: String) -> Dictionary:
	var d := {}
	var h := hoehe
	var ex := 0.0
	var x := 0.0
	match name:
		"ducken":
			h = 0.24
			ex = 0.04
		"strecken":
			h = 0.468
		"liegen":
			h = float(m.u("halbe_hoehe")) + 0.004
			ex = 0.03
			x = 0.20
	for i in range(2):
		for s in [-1, 1]:
			var aus := -float(knie[i]) * lage                 # lying: the feet on the side where the knee points
			_setze(d, i, s, Vector3(m.leg_x(i) + aus * x, lage * (float(m.u("fuss_hoehe")) - h), s * stand_z(ex)))
	return d


func start_ablauf(name: String) -> void:
	match name:
		"aufstehen":
			seq = [{"t": 1.5, "pose": pose("liegen")}, {"t": 2.0, "pose": pose("stehen")}]
		"hinlegen":
			seq = [{"t": 2.0, "pose": pose("liegen")}]
		_:
			return
	seq_name = name
	seq_i = 0
	seq_t = 0.0
	mode = "ablauf"
	goal = null
	_seq_from = m.targets()


func start_gang(g: String) -> void:
	super.start_gang(g)


func stop() -> void:
	mode = ""
	seq = []
	seq_name = ""
	goal = null
	drive = 0.0
	turn = 0.0
	keys = Vector2.ZERO
	cmd = Vector3.ZERO
	side = 0.0
	_amp = 0.0
	apply(pose("stehen"))


# ---- jeder Schritt -------------------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if m == null or not m.built_ok:
		return
	arm.m = m
	_lage_pruefen(dt)
	if umklappen > 0.0:
		_umklappen_step(dt)
	else:
		super.step(dt)
	_fuesse(dt)
	var v := Vector2(drive, side)
	arm.step(dt, rad_to_deg(atan2(v.y, v.x)) if mode == "gang" and v.length() > 0.2 and drive > -0.2 else 0.0)


func _fuesse(dt: float) -> void:
	"""attitude of the four feet: level in the air, soft when they touch down, then held in the world"""
	for i in range(2):
		for s in [-1, 1]:
			var id := bein(i, s)
			var f: Dictionary = m.fuss[id]
			if f["art"] == "hand":
				continue
			var z: Dictionary = fuss_z.get(id, {})
			if z.is_empty():
				z = {"schwingt": false, "t": 0.0, "liegt": false}
				fuss_z[id] = z
			var kontakt: bool = m.foot_contact(i, s)
			if z["schwingt"] or not kontakt:
				var x: Vector3 = m.frame_of(f["ui"]).basis.x
				x.y = 0.0
				x = x.normalized() if x.length() > 0.2 else Vector3.RIGHT
				f["soll"] = Basis(x, Vector3.UP, x.cross(Vector3.UP))
				f["kp"] = m.FUSS_KP
				z["t"] = 0.0
				z["liegt"] = false
			elif not z["liegt"]:
				z["t"] = float(z["t"]) + dt
				f["soll"] = m.frame_of(f["bi"]).basis.orthonormalized()
				f["kp"] = m.FUSS_KP_WEICH
				if float(z["t"]) >= WEICH_S:
					z["liegt"] = true
					f["kp"] = m.FUSS_KP


# ---- Gangarten -------------------------------------------------------------------------------------------------------------------
func phase_of(g: String, i: int, s: int) -> float:
	var left := s < 0
	if g == "trab":
		return 0.0 if (i == 0) == left else 0.5
	if i == 1:                                             # Schritt / Krabbeln: hinten links, vorne links, hinten rechts, vorne rechts
		return 0.0 if left else 0.5
	return 0.25 if left else 0.75


func _auto_gang(speed: float) -> String:
	return "schritt"


func _gang_step(dt: float) -> void:
	var want := cmd
	if goal != null and cmd == Vector3.ZERO:
		want = _plan_goal()
	side = move_toward(side, want.x, dt * 2.0)
	drive = move_toward(drive, want.y, dt * 2.0)
	turn = move_toward(turn, want.z, dt * 1.5)
	var vx := drive * tempo
	var vz := -side * tempo
	var foot_z := stand_z()
	var om := turn * tempo / Vector2(m.leg_x(0), foot_z).length()
	var speed := 0.0
	for i in range(2):
		for s in [-1, 1]:
			speed = maxf(speed, Vector2(vx + om * s * foot_z, vz - om * m.leg_x(i)).length())
	gang_now = _auto_gang(speed) if gang == "auto" else gang
	var beta: float = BETA_P.get(gang_now, 0.8)
	var amax := schritt_laenge * 0.5
	# first the body begins to sway, only then the feet lift; at the end the other way round
	var geht := speed > 0.004
	wiegen = move_toward(wiegen, 1.0 if geht or _amp > 0.0 else 0.0, dt * 1.6)
	_amp = move_toward(_amp, amax if geht and wiegen >= 1.0 else 0.0, dt * amax * 2.0)
	var T := 1.0
	if wiegen > 0.0:
		T = clampf(2.0 * amax / (beta * maxf(speed, 0.01)), 0.36, 4.0)
		phase = fposmod(phase + dt / T, 1.0)
	var kamp := clampf(_amp / maxf(amax, 1e-4), 0.0, 1.0)
	var lift := schritt_hoehe * kamp
	var hh := hoehe
	var fh: float = m.u("fuss_hoehe")
	var bx: Transform3D = m.body_xf()
	var fx := bx.basis.x
	fx.y = 0.0
	fx = fx.normalized() if fx.length() > 0.1 else Vector3.RIGHT
	var lvl := Basis(fx, Vector3.UP, fx.cross(Vector3.UP))
	var ydes := []
	for i in range(2):
		var po: Vector3 = m.segment_xf(i).origin
		if not anpassen:
			ydes.append(po.y)
			continue
		var gs := 0.0
		for s in [-1, 1]:
			gs += _ground_at(po + lvl * Vector3(0, 0, s * foot_z), po.y + 0.3, po.y - hh)
		ydes.append(maxf(gs * 0.5, _ground_at(po, po.y, po.y - hh) + float(m.u("halbe_hoehe")) + 0.02 - hh) + hh)
	schieben = _wiegen_bei(gang_now, beta, T, hh, foot_z) * wiegen
	var d := {}
	stuetz_fuesse = 0
	# the wanted attitude of the body: along the ground, not rolled (on its back: turned over); the standing legs are placed for
	# THAT attitude, so they push the body back to it - with the real attitude they would keep any tilt. The swinging leg uses the
	# real one: its foot has to come down where the ground is.
	var nick := clampf(atan2(float(ydes[0]) - float(ydes[1]), m.leg_x(0) - m.leg_x(1)), -0.6, 0.6)
	var soll := Basis(Vector3.BACK, nick) * Basis(Vector3.RIGHT, 0.0 if lage > 0.0 else PI)
	var ist := lvl.inverse() * bx.basis.orthonormalized()
	var ym := (float(ydes[0]) + float(ydes[1])) * 0.5
	for i in range(2):
		var xi: float = m.leg_x(i)
		var po: Vector3 = m.segment_xf(i).origin
		for q in [-1, 1]:
			var s := int(q * lage)                           # on its back the left legs are on the right
			var id := bein(i, s)
			var vf := Vector2(vx + om * q * foot_z, vz - om * xi)
			var a2 := vf * beta * T * 0.5
			if a2.length() > amax:
				a2 = a2.normalized() * amax
			a2 *= kamp
			var u := fposmod(phase - phase_of(gang_now, i, q), 1.0)
			var sw := 1.0 - beta
			var off := Vector2.ZERO
			var y := 0.0
			var runter := false
			var schwingt := u < sw and kamp >= 0.02
			if not schwingt:
				off = a2 * (1.0 - 2.0 * (u - sw) / beta) if u >= sw else Vector2.ZERO
				stuetz_fuesse += 1
			else:
				var w := u / sw
				runter = w > 0.6
				off = a2 * (-1.0 + 2.0 * w * w * (3.0 - 2.0 * w))
				y = lift * sin(PI * w)
			var f := Vector3(off.x - schieben.x, 0.0, q * foot_z + off.y - schieben.y)
			if anpassen:
				var gf := _ground_at(po + lvl * f, po.y, float(ydes[i]) - hh)
				f.y = gf + fh - float(ydes[i]) + y
			else:
				f.y = fh - hh + y
			if schwingt and runter and m.foot_contact(i, s):      # touched down early (stone, step): it stays there
				f.y = maxf(f.y, m.knoechel(i, s).y - float(ydes[i]))
				schwingt = false
			if fuss_z.has(id):
				fuss_z[id]["schwingt"] = schwingt
			var rel := Vector3(xi + f.x, f.y + float(ydes[i]) - ym, f.z)       # from the middle of the body, level frame
			_setze_gang(d, i, s, (ist if schwingt else soll).inverse() * rel)
	apply(d)


func _stuetz_mitte(g: String, beta: float, ph: float, foot_z: float) -> Vector2:
	"""middle of the standing feet at this phase (x fore, y right), softly blended when a foot changes"""
	var width := clampf(1.0 - beta + 0.08, 0.15, 0.5)
	var cen := Vector2.ZERO
	var wsum := 0.0
	for i in range(2):
		for q in [-1, 1]:                                  # q = side in the level frame (+1 = right as it walks now)
			var mid := fposmod(ph - phase_of(g, i, q) - (1.0 - beta) * 0.5, 1.0)
			mid = minf(mid, 1.0 - mid)
			var wgt := clampf(mid / width, 0.0, 1.0)
			cen += Vector2(m.leg_x(i), q * foot_z) * wgt
			wsum += wgt
	return cen / wsum if wsum > 0.01 else Vector2.ZERO


func _wiegen_bei(g: String, beta: float, T: float, h: float, foot_z: float) -> Vector2:
	"""where the body has to be so that the load - mass forces of the swaying included - stays over the standing feet:
	c − (h/g)·c'' = middle of the standing feet; periodic, so c is that middle smoothed with exp(−|t|/τ), τ = √(h/g)"""
	var tau := sqrt(maxf(h, 0.05) / 9.81)
	var c := Vector2.ZERO
	var sum := 0.0
	const N := 24
	for k in range(-N, N):
		var t := (k + 0.5) / N * 4.0 * tau
		var w := exp(-absf(t) / tau)
		c += _stuetz_mitte(g, beta, phase + t / T, foot_z) * w
		sum += w
	return c / sum


func _setze_gang(d: Dictionary, i: int, s: int, a: Vector3) -> void:
	var w := bein_ik(i, s, a)
	var id := bein(i, s)
	d["hp" + id] = w[0]
	d["hy" + id] = w[1]
	d["kn" + id] = w[2]


# ---- Umfallen: die Beine klappen durch ---------------------------------------------------------------------------------------------
func _lage_pruefen(dt: float) -> void:
	var y: Vector3 = m.body_xf().basis.y
	var up := y.y
	# a fall threatens: where the top of the body will point in a quarter of a second -> the camera arm goes into its trough
	var bald: float = (y + m.torso_drehung().cross(y) * 0.25).normalized().y * lage
	if umklappen <= 0.0 and bald < 0.70 and arm.art == "auto":
		arm.art = "mulde"
		_sturz = 1.5
	elif _sturz > 0.0:
		_sturz -= dt
		if _sturz <= 0.0 and arm.art == "mulde" and umklappen <= 0.0:
			if up * lage > 0.80:
				arm.art = "auto"
			else:
				_sturz = 0.3
	if umklappen <= 0.0 and up * lage < -0.5:
		umgefallen += 1
		umklappen = 0.001
		_uk_von = m.targets()
		lage = -lage


var _uk_von := {}
var _sturz := 0.0                      # > 0: the arm is in the trough because of a (threatening) fall


func _umklappen_step(dt: float) -> void:
	"""0 … 0.8 s: the legs swing through beside the body (they are in the air now) into the lying position; then stand up"""
	umklappen += dt
	arm.art = "mulde"
	for k in fuss_z:
		fuss_z[k]["schwingt"] = umklappen < 0.9
	if umklappen < 1.0:
		var z := pose("liegen")
		var e := smoothstep(0.0, 0.8, umklappen)
		var d := {}
		for k in z:
			if str(k).substr(0, 2) in ["hp", "hy", "kn"]:
				d[k] = lerpf(float(_uk_von.get(k, 0.0)), float(z[k]), e)
		apply(d)
	else:
		var e := smoothstep(1.0, 2.2, umklappen)
		var h0: float = float(m.u("halbe_hoehe")) + 0.004
		var d := {}
		for i in range(2):
			for s in [-1, 1]:
				var aus := -float(knie[i]) * lage
				_setze_gang(d, i, s, Vector3(m.leg_x(i) + aus * 0.20 * (1.0 - e), lage * (float(m.u("fuss_hoehe")) - lerpf(h0, hoehe, e)), s * stand_z(0.03 * (1.0 - e))))
		apply(d)
		if umklappen > 2.4:
			umklappen = 0.0
			arm.art = "auto"
			wiegen = 0.0                                    # (the gait begins anew: first sway, then lift)
			_amp = 0.0
			drive = 0.0
			side = 0.0
			turn = 0.0
			if mode != "gang":
				mode = ""
