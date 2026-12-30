extends RefCounted
var m
var ablauf := {}
var liste := []
var i := 0
var t := 0.0
var von := {}
var phase := ""
var fertig := false
var richt := 1
var gescheitert := false
const SPIEGEL := ["hz", "hx", "fn", "sz", "hd"]
const BEIDE := ["hz", "hx", "hy", "kn", "fk", "fn", "sk", "sx", "sz", "el", "hd"]
func _init(modell) -> void:
	m = modell
func lage() -> String:
	var R: Basis = m.frame_of(m.rumpf).basis
	if absf(R.z.y) > 0.75:
		return "seite"
	return "ruecken" if R.x.y > 0 else "bauch"
func start() -> void:
	for s in m.bein:
		m.bein[s]["art"] = "lage"
	i = -1
	_weiter()
func _weiter() -> void:
	i += 1
	t = 0.0
	von = {}
	for sv in m.servos:
		von[sv["id"]] = float(sv["target"]) if i > 0 else float(sv["angle"])
	if i < liste.size():
		phase = liste[i]["n"]
	else:
		fertig = true
func step(dt: float) -> void:
	if fertig:
		_richten(dt)
		return
	t += dt
	var q: Dictionary = liste[i]
	if q.has("auf"):
		if not richtet:
			richt_start()
		_richten(dt)
		return
	var a := clampf(t / float(q["t"]), 0, 1)
	a = a * a * (3 - 2 * a)
	for k in q["p"]:
		var w := float(q["p"][k])
		var kk: String = k
		var se := [-1, 1]
		if kk.ends_with("+") or kk.ends_with("-"):
			se = [richt if kk.ends_with("+") else -richt]
			kk = kk.left(-1)
		if kk in BEIDE:
			for s in se:
				_z(kk + ("l" if s < 0 else "r"), w * (-s if kk in SPIEGEL else 1), a)
		else:
			_z(kk, w * (richt if kk in ["tz", "ay"] else 1), a)
	if q.has("b") and _bereit():
		while not liste[i].has("auf"):
			i += 1
		return
	if t >= float(q["t"]) + float(q.get("w", 0.3)):
		_weiter()
func _bereit() -> bool:
	if not (m.fuss_kontakt(-1) and m.fuss_kontakt(1)):
		return false
	var o := []
	for s in [-1, 1]:
		if m.fuss_xf(s).basis.y.y < 0.985:
			return false
		o.append(sohle(s))
	var c: Vector3 = m.com()
	var h: float = c.y - minf(o[0].y, o[1].y)
	var xi := flach(c) + flach(m.com_tempo()) / sqrt(G / maxf(h, 0.3)) - flach(o[0] + o[1]) * 0.5
	return h > 0.35 and xi.length() < 0.08
func _z(id: String, w: float, a: float) -> void:
	m.set_target(id, lerpf(von[id], w, a))

# ---- Aufrichten
const G := 9.81
var richtet := false
var yaw := 0.0
var hoehe := 0.4
var h_voll := 0.985
var tempo := 0.30
var mitte := Vector3.ZERO
var info := {}
static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)
func sohle(s: int) -> Vector3:
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)
func richt_start() -> void:
	richtet = true
	t = 0.0
	for s in [-1, 1]:
		m.bein[s]["art"] = "moment"
	var x: Vector3 = flach(m.frame_of(m.becken).basis.x)
	yaw = atan2(-x.z, x.x)
	hoehe = m.com().y - minf(sohle(-1).y, sohle(1).y)
	von = {}
	for sv in m.servos:
		von[sv["id"]] = float(sv["target"])
func _in_sohle(s: int, q: Vector3, rand := 0.012) -> Vector3:
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := q - o
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + x * clampf(d.dot(x), -lx, lx) + z * clampf(d.dot(z), -lz, lz)
func _richten(dt: float) -> void:
	t += dt
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	var H := Basis(Vector3.UP, yaw)
	var boden := minf(sohle(-1).y, sohle(1).y)
	var A := flach(sohle(-1))
	var B := flach(sohle(1))
	mitte = (A + B) * 0.5
	var h := c.y - boden
	var w := sqrt(G / maxf(h, 0.3))
	var xi := flach(c) + flach(v) / w
	if (xi - mitte).length() < 0.10 and t > 0.2:
		hoehe = minf(h_voll, minf(hoehe + tempo * dt, h + 0.12))
	var auf := clampf((h - 0.45) / (h_voll - 0.45), 0.0, 1.0)
	for k in ["tz", "ay", "ah", "tk"]:
		_z(k, -25.0 * (1.0 - auf) if k == "tk" else 0.0, clampf(t / 0.8, 0, 1))
	for q in ["l", "r"]:
		_z("sk" + q, 60.0 * (1.0 - auf), clampf(t / 0.8, 0, 1))
		_z("sx" + q, 8.0, clampf(t / 0.8, 0, 1))
		_z("el" + q, 18.0, clampf(t / 0.8, 0, 1))
		_z("sz" + q, 0.0, clampf(t / 0.8, 0, 1))
	var neig := deg_to_rad(-45.0 * (1.0 - auf))
	var M: float = m.total_mass
	var fz := M * clampf(G + 60.0 * (hoehe - h) - 14.0 * v.y, 3.0, 20.0)
	var q := (H * Basis(Vector3.BACK, neig) * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = (m.bodies[m.becken]["rb"] as RigidBody3D).angular_velocity
	var Mo := e * 700.0 - om * 70.0
	Mo = Vector3(clampf(Mo.x, -120, 120), clampf(e.y * 200.0 - om.y * 25.0, -30.0, 30.0), clampf(Mo.z, -120, 120))
	var pc := mitte + (xi - mitte) * 1.9
	var schub := Vector3(Mo.z, 0, -Mo.x) / fz
	var pt := pc + schub
	# Last nach der Lage des Punktes zwischen den Füssen
	var l := clampf((pt - A).dot(B - A) / maxf((B - A).length_squared(), 0.001), 0.02, 0.98)
	var last := {-1: 1.0 - l, 1: l}
	var ab := pt - (A * (1.0 - l) + B * l)
	var pf := {}
	var pi := Vector3.ZERO
	for s in [-1, 1]:
		pf[s] = _in_sohle(s, flach(sohle(s)) + ab)
		pi += flach(pf[s]) * float(last[s])
	var zuviel := pt - pi
	if zuviel.length() > 0.001:                       # Sohle zu kurz: zuerst Schwerpunkt fangen, der Rumpf gibt nach
		schub -= zuviel.limit_length(schub.length()) * 0.7
	var f := (flach(c) - (pi - schub)) * (fz / maxf(h, 0.3))
	f = f.limit_length(fz * 0.6)
	f.y = fz
	for s in [-1, 1]:
		_momente(s, f * float(last[s]), pf[s], Mo.y * float(last[s]))
	info = {"xi": xi - mitte, "h": h, "neig": rad_to_deg(asin(clampf(P.basis.x.y, -1, 1)))}
func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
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
		var a := float(sv["angle"])                    # weicher Anschlag an den Gelenkgrenzen
		var o1 := float(sv["max"]) - (4.0 if k == 3 else 0.0)
		if a > o1:
			tau -= (a - o1) * 12.0
		elif a < float(sv["min"]):
			tau += (float(sv["min"]) - a) * 12.0
		L["tau"][k] = tau
