extends RefCounted
## Roboter-Labor «Robi»: Gleichgewicht, Stehen, Gehen (roboter_robi_modell.gd, freigegeben, Nr. robi-1). Alles in Metern.
##
## Wie er das Gleichgewicht hält (jeden Physik-Schritt neu, aus Schwerpunkt c und seinem Tempo v):
##   · Fangpunkt ξ = c + v / ω, ω = √(g / h): dort müsste er hintreten, um stehen zu bleiben.
##   · Druckpunkt p unter den Füssen: p = p_soll + K · (ξ − ξ_soll), nie ausserhalb der Sohlen. Er schiebt den Schwerpunkt.
##   · Daraus die Bodenkraft f (Gewicht, Höhe halten, schieben) und ein Moment, das den Rumpf aufrecht hält. Die Antriebe des
##     Standbeins geben genau die Momente, die diese Kraft am Fuss ergeben; stehen beide Füsse, teilen sie sich die Last.
##   · Gehen: der nächste Tritt liegt dort, wo der Fangpunkt beim Aufsetzen sein wird (minus Abstand für das gewünschte Tempo).
##     Wird er gestossen, tritt er darum von selbst weiter - das ist der Ausfallschritt.

const G := 9.81
var m                                  # roboter_robi_modell.gd
var gehen := false
var soll_v := Vector3.ZERO             # x vor, z rechts (m/s), y drehen (rad/s, + = links)
var hoehe := 0.93                      # Schwerpunkt über dem Boden (aus dem Stand gemessen)
var T_ss := 0.55
var T_ds := 0.12
var weite := 0.21                      # Abstand der Füsse
var hub := 0.07
var phase := "stand"                   # stand | ds | ss
var t := 0.0
var stand_s := 1                       # Standbein (bei «ds»: das Bein, das die Last übernimmt)
var yaw := 0.0                         # Blickrichtung (Soll)
var schwung := {}                      # Start des Schwungbeins
var ziel := Vector3.ZERO
var info := {}
var k_dcm := 1.9
var umgefallen := false
var schritte := 0
var nachgeben := 0.7


func _init(modell) -> void:
	m = modell


func stell_auf() -> void:
	"""standing pose: knees a little bent"""
	var h0: float = m.u("oberschenkel") + m.u("unterschenkel") - 0.035
	for s in [-1, 1]:
		var w: Array = m.bein_ik(s, Transform3D(Basis(), m.huefte(s) + Vector3(0, -h0, 0)))
		for k in range(6):
			m.set_target(m.TEILE_BEIN[k] + ("l" if s < 0 else "r"), w[k])
	for q in ["l", "r"]:
		m.set_target("sx" + q, 8.0)
		m.set_target("el" + q, 18.0)
	m.place(true)
	gehen = false
	phase = "stand"
	umgefallen = false
	schritte = 0
	var x: Vector3 = m.frame_of(m.becken).basis.x
	yaw = atan2(-x.z, x.x)
	hoehe = m.com().y - _boden()
	for s in m.bein:
		m.bein[s]["art"] = "moment"


func _boden() -> float:
	return minf(sohle(-1).y, sohle(1).y)


func sohle(s: int) -> Vector3:
	"""middle of the sole"""
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func _in_beiden(q: Vector3) -> Vector3:
	"""nearest point to q in the area between and under both soles (heading frame, a rectangle is close enough side by side)"""
	var H := Basis(Vector3.UP, yaw)
	var a := H.inverse() * sohle(-1)
	var b := H.inverse() * sohle(1)
	var d := H.inverse() * q
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - 0.01
	var lz: float = m.u("fuss_breite") * 0.5 - 0.01
	return H * Vector3(clampf(d.x, minf(a.x, b.x) - lx, maxf(a.x, b.x) + lx), d.y, clampf(d.z, a.z - lz, b.z + lz))


func _kann_halten(xi: Vector3, H: Basis) -> bool:
	"""feet side by side and the capture point well between them: he may stop stepping"""
	var r := H.inverse() * (sohle(1) - sohle(-1))
	var mi := flach(sohle(1) + sohle(-1)) * 0.5
	return absf(r.x) < 0.06 and r.z < weite + 0.10 and flach(xi - mi).length() < 0.10


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _in_sohle(s: int, q: Vector3, rand := 0.012) -> Vector3:
	"""the nearest point to q inside the sole of foot s (world, height of the sole)"""
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := q - o
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + x * clampf(d.dot(x), -lx, lx) + z * clampf(d.dot(z), -lz, lz)


func _takt(S_v: Vector3, S_w: Vector3, w: float) -> Vector3:
	"""distance capture point – new foot at touch-down in a steady gait (S_v = step of the motion, S_w = sideways part, alternating)"""
	var D := exp(-w * T_ds)
	var E := exp(-w * T_ss)
	var q := (1.0 - D) / (w * T_ds)
	return S_v * (-1.0 + q + E * D) / (1.0 - E * D) + S_w * (-1.0 + q - E * D) / (1.0 + E * D)


func step(dt: float) -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	if P.basis.y.y < 0.6 or c.y - _boden() < hoehe * 0.6:
		umgefallen = true
	if umgefallen:
		return
	t += dt
	yaw += soll_v.y * dt if gehen else 0.0
	var H := Basis(Vector3.UP, yaw)
	var w := sqrt(G / hoehe)
	var xi := flach(c) + flach(v) / w
	var T := T_ss + T_ds
	var S_v := H * Vector3(soll_v.x, 0, soll_v.z) * T
	var breite := weite + absf(soll_v.z) * T                    # going sideways: the feet never come closer than in the stand
	var last := {-1: 0.5, 1: 0.5}
	var p_soll := Vector3.ZERO
	var xi_soll := Vector3.ZERO
	if phase == "stand":
		p_soll = flach(sohle(-1) + sohle(1)) * 0.5
		xi_soll = p_soll
		var raus := flach(xi - _in_beiden(xi)).length()         # capture point outside the soles: he has to step
		if (gehen and t > 0.3) or raus > 0.005:
			var seite := (xi - p_soll).dot(H.z)
			phase = "ds"
			t = 0.0
			stand_s = 1 if schritte % 2 == 0 else -1
			if raus > 0.005 and absf(seite) > 0.03:
				stand_s = 1 if seite > 0.0 else -1
			schwung = {"p0": p_soll, "td": 0.06 if raus > 0.005 else 0.35}
	if phase == "ds":
		# the load moves over to the leg stand_s
		var neu := flach(sohle(stand_s))
		var alt: Vector3 = schwung["p0"]
		var Td := float(schwung.get("td", T_ds))
		var a := clampf(t / Td, 0.0, 1.0)
		var pd := (neu - alt) / Td
		var S_w := H * Vector3(0, 0, -stand_s * breite)
		var b := _takt(S_v, S_w, w)
		var d := (S_v + S_w + b) * exp(-w * T_ss)              # capture point against the foot at the start of single support
		p_soll = alt + (neu - alt) * a
		xi_soll = p_soll + pd / w + (d - pd / w) * exp(-w * (Td - t))
		last[stand_s] = a
		last[-stand_s] = 1.0 - a
		if t >= 0.04 and not gehen and _kann_halten(xi, H):
			phase = "stand"
			t = 0.0
		elif t >= Td:
			phase = "ss"
			t = 0.0
			var F: Transform3D = m.fuss_xf(-stand_s)
			schwung = {"p": sohle(-stand_s), "F": F}
			m.bein[-stand_s]["art"] = "lage"
	if phase == "ss":
		var p0 := flach(sohle(stand_s))
		p_soll = p0
		var S_w := H * Vector3(0, 0, -stand_s * breite)
		var b := _takt(S_v, S_w, w)
		var rest := maxf(0.0, T_ss - t)
		xi_soll = p0 + (S_v + S_w + b) * exp(-w * rest)
		var eile := clampf(((xi - xi_soll).length() - 0.09) * 12.0, 0.0, 0.9)     # pushed: he puts the foot down sooner
		t += dt * eile
		rest /= 1.0 + eile
		last[stand_s] = 1.0
		last[-stand_s] = 0.0
		var pk := _in_sohle(stand_s, p0 + (xi - xi_soll) * k_dcm)
		pk.y = 0
		var xi_ende := pk + (xi - pk) * exp(w * rest)
		var tritt := xi_ende - b
		# reach: not across the standing foot, not too far
		var rel := H.inverse() * (tritt - p0)
		rel.x = clampf(rel.x, -0.65, 0.75)
		rel.z = -stand_s * clampf(-stand_s * rel.z, 0.15, 0.60)
		ziel = p0 + H * rel
		_schwungbein(-stand_s, P, H, dt)
		var auf: bool = m.fuss_kontakt(-stand_s) and t > T_ss * 0.6
		if auf or t > T_ss + 0.25:
			phase = "ds"
			t = 0.0
			schwung = {"p0": p0}
			m.bein[-stand_s]["art"] = "moment"
			stand_s = -stand_s
			schritte += 1
			last = {stand_s: 0.0, -stand_s: 1.0}
			p_soll = p0
			xi_soll = xi
	_standbeine(c, v, xi, p_soll, xi_soll, last, w, P, H)
	info = {"xi": xi, "xi_soll": xi_soll, "p_soll": p_soll, "c": c}


func _schwungbein(s: int, P: Transform3D, H: Basis, _dt: float) -> void:
	var a := clampf(t / (T_ss * 0.92), 0.0, 1.0)
	var g := a * a * (3.0 - 2.0 * a)
	var von: Vector3 = schwung["p"]
	var boden := sohle(-s).y
	var q := von.lerp(Vector3(ziel.x, boden, ziel.z), g)
	q.y += hub * sin(PI * minf(1.0, a)) 
	if t > T_ss * 0.92:
		q.y -= (t - T_ss * 0.92) * 0.35                        # still in the air: reach down
	var F := Transform3D(H, q + H * Vector3(-(m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, m.u("fuss_hoehe"), 0))
	var w: Array = m.bein_ik(s, P.affine_inverse() * F)
	for k in range(6):
		m.servos[m.bein[s]["si"][k]]["target"] = w[k]


func _standbeine(c: Vector3, v: Vector3, xi: Vector3, p_soll: Vector3, xi_soll: Vector3, last: Dictionary, w: float, P: Transform3D, H: Basis) -> void:
	var M: float = m.total_mass
	var boden: float = sohle(-1).y * float(last[-1]) + sohle(1).y * float(last[1])
	var fz := M * clampf(G + 60.0 * (boden + hoehe - c.y) - 14.0 * v.y, 3.0, 20.0)
	# keep the pelvis upright and turned to the heading: moment about the centre of mass
	var q := (H * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = (m.bodies[m.becken]["rb"] as RigidBody3D).angular_velocity
	var Mo := e * 700.0 - om * 70.0
	Mo.y = clampf(e.y * 200.0 - om.y * 25.0, -30.0, 30.0)
	Mo = Vector3(clampf(Mo.x, -120, 120), Mo.y, clampf(Mo.z, -120, 120))
	# where the ground force acts: p (moves the mass) + shift by the moment Mo
	var pc := p_soll + (xi - xi_soll) * k_dcm
	var h := c.y - boden
	var schub := Vector3(Mo.z, 0, -Mo.x) / fz                   # (p − c) × f = Mo  ->  shift of the point of action
	var pt := pc + schub
	# not enough sole for both: catching himself goes first, the trunk may lean for a moment
	var eck := _in_beiden(pt) if float(last[-1]) > 0.0 and float(last[1]) > 0.0 else _in_sohle(stand_s, pt)
	var zuviel := flach(pt - eck)
	if zuviel.length() > 0.001:
		schub -= zuviel.limit_length(schub.length()) * nachgeben
		pt = pc + schub
	var beide: bool = float(last[-1]) > 0.0 and float(last[1]) > 0.0
	var pf := {}
	if beide:
		var mitte := sohle(-1) * float(last[-1]) + sohle(1) * float(last[1])
		if phase == "stand":                                    # share the load so that the point lies between the feet
			var A := flach(sohle(-1))
			var B := flach(sohle(1))
			var l := clampf((pt - A).dot(B - A) / (B - A).length_squared(), 0.02, 0.98)
			last[1] = l
			last[-1] = 1.0 - l
			mitte = sohle(-1) * (1.0 - l) + sohle(1) * l
		var ab := pt - flach(mitte)
		for s in [-1, 1]:
			pf[s] = _in_sohle(s, flach(sohle(s)) + ab)
	else:
		pf[stand_s] = _in_sohle(stand_s, pt)
	var pi := Vector3.ZERO
	for s in pf:
		pi += flach(pf[s]) * float(last[s])
	var f := (flach(c) - (pi - schub)) * (fz / h)
	f = f.limit_length(fz * 0.6)
	f.y = fz
	for s in [-1, 1]:
		if m.bein[s]["art"] != "moment":
			continue
		_momente(s, f * float(last[s]), pf.get(s, sohle(s)), Mo.y * float(last[s]))
	info["pt"] = pi


func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
	"""torques of the six joints for the ground force f at the point «wo» of the sole (weight of the leg parts included)"""
	var L: Dictionary = m.bein[s]
	var kr := f
	var mo := wo.cross(f) + Vector3(0, my, 0)
	for k in range(5, -1, -1):
		var bi: int = L["bi"][k]
		var rb: RigidBody3D = m.bodies[bi]["rb"]
		var sv: Dictionary = m.servos[L["si"][k]]
		var g := Vector3(0, -G * rb.mass, 0)
		kr += g
		mo += (rb.global_transform * rb.center_of_mass).cross(g)
		var pa: Transform3D = m.frame_of(sv["parent"])
		var ax: Vector3 = pa.basis * (sv["axis"] as Vector3)
		var o: Vector3 = m.frame_of(bi).origin
		var tau := -(mo - o.cross(kr)).dot(ax)
		var rel: float = (rb.angular_velocity - (m.bodies[sv["parent"]]["rb"] as RigidBody3D).angular_velocity).dot(ax)
		tau -= rel * 2.0
		if k == 3 and float(sv["angle"]) > -4.0:                # soft stop of the knee
			tau -= (float(sv["angle"]) + 4.0) * 12.0
		L["tau"][k] = tau
