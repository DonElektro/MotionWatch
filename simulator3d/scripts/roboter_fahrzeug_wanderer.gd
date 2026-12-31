extends Node3D
## Roboter-Labor, Wanderwagen: die gehende Figur, die den Wagen zieht (nur Bild, einfache Körper; Besitzer 22.12.2026). Sie steht
## mit den Füssen im Ursprung und schaut nach +X (wie alle Fahrzeuge des Labors). Wo sie steht und wie schnell sie geht, rechnet
## roboter_fahrzeug_wagen.gd. «kopf» trägt die Roboter-Kamera (Blick der Figur).
## Schritt 2: sitzen() auf dem Wagen, laufen() hinter dem Zugbügel (Gehen, Joggen, Inlineskates). Dort haben die Arme Ellbogen und die Füsse Knöchel, und Füsse und
## Hände werden an ihre Punkte gestellt (_glied: zwei Glieder, Knie / Ellbogen zur Polrichtung). gehen() ist unverändert.

const HUEFTE := 0.92                   # m
const SCHRITT := 0.70                  # m je Schritt

var kopf: Node3D
var _bein := []                        # [Oberschenkel, Unterschenkel] links / rechts
var _arm := []
var _phase := 0.0
var _mat_c := {}
var _rumpf: Node3D                     # alles über der Hüfte
var _arm2 := []                        # [Oberarm, Unterarm] links / rechts, erst mit sitzen() / laufen()
var _haken: Array = []                 # Kupplung der Deichsel
var _skates: Array = []
var _dazu: Array = []                  # Schultern und Hosenboden für sitzen() / laufen()
var _schuh: Array = []                 # Schuhe von gehen() (fest am Unterschenkel)
var _fuss: Array = []                  # Füsse mit Knöchel für sitzen() / laufen()
var _pose := ""

const OBERSCHENKEL := 0.43
const UNTERSCHENKEL := 0.40            # Knie bis Knöchel
const KNOECHEL := 0.09                 # Knöchel über der Sohle
const SKATE_H := 0.075
const SCHULTER := Vector3(0, 0.48, 0.22)   # über der Hüfte
const OBERARM := 0.29
const UNTERARM := 0.29


func _m(c: Color, rough := 0.85) -> StandardMaterial3D:
	var k := c.to_html()
	if not _mat_c.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = rough
		_mat_c[k] = m
	return _mat_c[k]


func _teil(p: Node3D, mesh: Mesh, pos: Vector3, c: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	mi.material_override = _m(c)
	p.add_child(mi)
	return mi


func _kapsel(r: float, h: float) -> CapsuleMesh:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = h
	c.radial_segments = 12
	c.rings = 4
	return c


func _kasten(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b


func _kugel(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 16
	s.rings = 8
	return s


func bauen(kupplung_h: float, hinten: float, am_rucksack: bool) -> void:
	"""die Figur (1.75 m); kupplung_h / hinten = wo die Deichsel angehängt ist (Hüftgurt oder Rucksack)"""
	var hose := Color("#3b4148")
	var jacke := Color("#2f6f9f")
	var haut := Color("#d9a883")
	var sack := Color("#4d6b3c")
	var orange := Color("#ef9f27")
	var hu := Vector3(0, HUEFTE, 0)
	_rumpf = Node3D.new()
	_rumpf.position = hu
	add_child(_rumpf)
	for s in [-1, 1]:
		var ob := Node3D.new()
		ob.position = Vector3(0, HUEFTE, s * 0.09)
		add_child(ob)
		_teil(ob, _kapsel(0.075, 0.48), Vector3(0, -0.21, 0), hose)
		var un := Node3D.new()
		un.position = Vector3(0, -0.43, 0)
		ob.add_child(un)
		_teil(un, _kapsel(0.055, 0.44), Vector3(0, -0.2, 0), hose)
		_schuh.append(_teil(un, _kasten(Vector3(0.27, 0.09, 0.10)), Vector3(0.05, -0.445, 0), Color("#5a3d28")))
		_bein.append([ob, un])
		var ar := Node3D.new()
		ar.position = Vector3(0, 1.40, s * 0.22) - hu
		_rumpf.add_child(ar)
		_teil(ar, _kapsel(0.045, 0.56), Vector3(0, -0.25, 0), jacke)
		_teil(ar, _kugel(0.045), Vector3(0, -0.56, 0), haut)
		_arm.append(ar)
	_teil(_rumpf, _kapsel(0.15, 0.62), Vector3(0, 1.18, 0) - hu, jacke)
	_teil(_rumpf, _kasten(Vector3(0.24, 0.16, 0.30)), Vector3(0, 0.94, 0) - hu, hose)
	_teil(_rumpf, _kasten(Vector3(0.27, 0.05, 0.33)), Vector3(0, 1.0, 0) - hu, orange)            # hip belt
	_teil(_rumpf, _kasten(Vector3(0.18, 0.44, 0.30)), Vector3(-0.23, 1.30, 0) - hu, sack)          # rucksack
	_teil(_rumpf, _kasten(Vector3(0.05, 0.16, 0.22)), Vector3(-0.34, 1.22, 0) - hu, sack.darkened(0.2))
	# the coupling: a bracket from the belt / rucksack to the ball
	var von := -0.13 if not am_rucksack else -0.30
	_haken.append(_teil(_rumpf, _kasten(Vector3(maxf(0.03, hinten + von), 0.035, 0.06)), Vector3((von - hinten) * 0.5, kupplung_h, 0) - hu, Color("#8a8d92")))
	_haken.append(_teil(_rumpf, _kugel(0.028), Vector3(-hinten, kupplung_h, 0) - hu, Color("#c0c4c8")))
	kopf = Node3D.new()
	kopf.position = Vector3(0, 1.62, 0) - hu
	_rumpf.add_child(kopf)
	_teil(kopf, _kugel(0.105), Vector3.ZERO, haut)
	var hut := CylinderMesh.new()
	hut.top_radius = 0.09
	hut.bottom_radius = 0.17
	hut.height = 0.07
	_teil(kopf, hut, Vector3(0, 0.085, 0), Color("#b08d57"))


func gehen(weg: float, tempo: float) -> void:
	"""weg = seit dem letzten Bild gegangen (m, rückwärts −), tempo m/s: Beine und Arme"""
	if _pose != "":
		_grundstellung()
	_phase = wrapf(_phase + weg / SCHRITT * PI, -PI, PI)
	var a := clampf(absf(tempo) / 0.9, 0.0, 1.0) * 0.42
	for i in _bein.size():
		var ph := _phase + (PI if i == 1 else 0.0)
		var vor := sin(ph) * a
		(_bein[i][0] as Node3D).rotation = Vector3(0, 0, vor + a * 0.15)
		(_bein[i][1] as Node3D).rotation = Vector3(0, 0, -maxf(0.0, cos(ph)) * a * 1.3 - a * 0.1)
		(_arm[i] as Node3D).rotation = Vector3(0, 0, -vor * 0.8)


# ---- Schritt 2: sitzen, Zugbügel ------------------------------------------------------------------------------------------------
func kupplung_zeigen(an: bool) -> void:
	for t in _haken:
		(t as Node3D).visible = an


func skates_zeigen(an: bool) -> void:
	if an and _skates.is_empty():
		_glieder()
		for f in _fuss:
			var k := Node3D.new()
			(f as Node3D).add_child(k)
			_teil(k, _kasten(Vector3(0.27, 0.022, 0.03)), Vector3(0.05, -KNOECHEL - 0.011, 0), Color("#c0c4c8"))
			for i in 4:
				var z := CylinderMesh.new()
				z.top_radius = 0.034
				z.bottom_radius = 0.034
				z.height = 0.022
				z.radial_segments = 14
				_teil(k, z, Vector3(-0.065 + 0.077 * i, -KNOECHEL - SKATE_H + 0.034, 0), Color("#ef9f27")).rotation = Vector3(PI * 0.5, 0, 0)
			_skates.append(k)
	for k in _skates:
		(k as Node3D).visible = an


func _grundstellung() -> void:
	"""zurück zu gehen(): aufrecht, gestreckte Arme"""
	_pose = ""
	_rumpf.transform = Transform3D(Basis(), Vector3(0, HUEFTE, 0))
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		(_bein[i][0] as Node3D).transform = Transform3D(Basis(), Vector3(0, HUEFTE, s * 0.09))
		(_bein[i][1] as Node3D).transform = Transform3D(Basis(), Vector3(0, -OBERSCHENKEL, 0))
		(_arm[i] as Node3D).visible = true
		(_schuh[i] as Node3D).visible = true
		if not _arm2.is_empty():
			(_arm2[i][0] as Node3D).visible = false
			(_fuss[i] as Node3D).visible = false
	for t in _dazu:
		(t as Node3D).visible = false


func _glieder() -> void:
	"""Arme mit Ellbogen, Füsse mit Knöchel (erst, wenn sie gebraucht werden)"""
	if _arm2.is_empty():
		for b in _bein:
			var f := Node3D.new()
			f.position = Vector3(0, -UNTERSCHENKEL, 0)
			(b[1] as Node3D).add_child(f)
			_teil(f, _kasten(Vector3(0.27, 0.09, 0.10)), Vector3(0.05, -0.045, 0), Color("#5a3d28"))
			_fuss.append(f)
		for s in [-1, 1]:
			var o := Node3D.new()
			o.position = Vector3(SCHULTER.x, SCHULTER.y, s * SCHULTER.z)
			_rumpf.add_child(o)
			_teil(o, _kapsel(0.047, OBERARM + 0.08), Vector3(0, -OBERARM * 0.5, 0), Color("#2f6f9f"))
			var u := Node3D.new()
			u.position = Vector3(0, -OBERARM, 0)
			o.add_child(u)
			_teil(u, _kapsel(0.041, UNTERARM + 0.04), Vector3(0, -UNTERARM * 0.5 + 0.01, 0), Color("#2f6f9f"))
			_teil(u, _kugel(0.045), Vector3(0, -UNTERARM, 0), Color("#d9a883"))
			_arm2.append([o, u])
		# shoulders, and trousers all round: bent arms and thighs would show gaps there
		var sch := _teil(_rumpf, _kapsel(0.058, 2.0 * SCHULTER.z + 0.09), SCHULTER * Vector3(1, 1, 0) + Vector3(0, -0.01, 0), Color("#2f6f9f"))
		sch.rotation = Vector3(PI * 0.5, 0, 0)
		_dazu = [sch, _teil(_rumpf, _kasten(Vector3(0.31, 0.13, 0.32)), Vector3(0, 0.015, 0), Color("#3b4148"))]
	(_dazu[0] as Node3D).visible = true
	(_dazu[1] as Node3D).visible = _pose == "sitzt"
	for i in 2:
		(_arm[i] as Node3D).visible = false
		(_schuh[i] as Node3D).visible = false
		(_arm2[i][0] as Node3D).visible = true
		(_fuss[i] as Node3D).visible = true


static func _glied(ob: Node3D, un: Node3D, a: Vector3, b: Vector3, l1: float, l2: float, pol: Vector3) -> Vector3:
	"""ob (Gelenk bei a, zeigt nach −Y) und un so drehen, dass das Ende von un bei b liegt; Knie / Ellbogen nach pol. Zu weit weg:
	gestreckt in die Richtung. -> das Ende. Alles im Rahmen des Vaters von ob"""
	var d := b - a
	var l := clampf(d.length(), absf(l1 - l2) + 0.02, l1 + l2 - 0.002)
	var e := d.normalized()
	var z := e.cross(pol).normalized()
	var x := z.cross(e)
	var c := clampf((l1 * l1 + l * l - l2 * l2) / (2.0 * l1 * l), -1.0, 1.0)
	var knie := a + (e * c + x * sqrt(1.0 - c * c)) * l1
	var ende := a + e * l
	var y1 := (a - knie).normalized()
	ob.transform = Transform3D(Basis(y1.cross(z), y1, z), a)
	var y2 := (knie - ende).normalized()
	un.transform = Transform3D(ob.transform.basis.inverse() * Basis(y2.cross(z), y2, z), Vector3(0, -l1, 0))
	return ende


func _bein_zu(i: int, huefte: Vector3, boden: Vector3, vorne: float, neig: float, pol: Vector3, hoch := KNOECHEL) -> void:
	"""Bein i: der Punkt der Sohle «vorne» (m vor dem Knöchel) steht bei «boden», der Fuss ist um neig geneigt (rad, + = Spitze hoch);
	hoch = Knöchel über dem Boden (Schuh, mit Skate mehr)"""
	var f := Basis(Vector3(0, 0, 1), neig)
	var ob: Node3D = _bein[i][0]
	var un: Node3D = _bein[i][1]
	_glied(ob, un, huefte, boden - f * Vector3(vorne, -hoch, 0), OBERSCHENKEL, UNTERSCHENKEL, pol)
	(_fuss[i] as Node3D).basis = (ob.transform.basis * un.transform.basis).inverse() * f


func _haende_zu(hand: Array, halten: float) -> void:
	"""halten 0 … 1: hängende Arme -> Hände am Griff (Punkte im Rahmen der Figur)"""
	var iv := _rumpf.transform.affine_inverse()
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var sch := Vector3(SCHULTER.x, SCHULTER.y, s * SCHULTER.z)
		var ruhe := sch + Vector3(0.10, -0.52, s * 0.03)
		_glied(_arm2[i][0], _arm2[i][1], sch, ruhe.lerp(iv * (hand[i] as Vector3), halten), OBERARM, UNTERARM, Vector3(-0.35, -1.0, s * 0.45))


func sitzen(a: float, vor: float, quer: float, seite: float, versatz: Vector3, fuss: Array, hand: Array, haelt: bool) -> void:
	"""a = 0 (steht) … 1 (sitzt); vor / quer = Rumpf nach vorne / nach rechts geneigt (rad); seite = von dort steigt sie auf (+1 rechts),
	versatz = so weit hat sie sich seit dem Stand verschoben (das nahe Bein bleibt zuerst am Boden, das andere geht über den Deckel); fuss / hand = Rasten und Griffe links, rechts (Rahmen der Figur, Hüfte auf HUEFTE)"""
	_pose = "sitzt"
	_glieder()
	_rumpf.transform = Transform3D(Basis(Vector3(0, 0, 1), -(0.06 + vor) * a) * Basis(Vector3(1, 0, 0), quer * a), Vector3(0, HUEFTE, 0))
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var steht := Vector3(0.05, 0, s * 0.09)
		var raste: Vector3 = (fuss[i] as Vector3) + Vector3(-0.010, 0.017, 0)
		var b := smoothstep(0.35, 1.0, a) if s == seite else smoothstep(0.0, 0.75, a)
		var ziel := (steht - versatz).lerp(raste, b) + Vector3(0, (0.10 if s == seite else 0.62) * sin(PI * b), 0)
		_bein_zu(i, Vector3(0, HUEFTE, s * 0.09), ziel, 0.05, 0.3 * b, Vector3(1, 0, 0).lerp(Vector3(0.4, 1.0, s * 1.0), b).normalized())
	_haende_zu(hand, smoothstep(0.6, 1.0, a) if haelt else 0.0)


func laufen(weg: float, v: float, art: String, hand: Array, haelt: bool) -> void:
	"""hinter dem Zugbügel: weg seit dem letzten Bild (m), v m/s, art gehen | joggen | skates. Der Fuss am Boden bleibt am Boden stehen"""
	_pose = "laeuft"
	_glieder()
	var t := absf(v)
	var an := smoothstep(0.02, 0.5, t)
	if art == "skates":
		_phase = wrapf(_phase + weg * 0.35, -PI, PI)
		_rumpf.transform = Transform3D(Basis(Vector3(0, 0, 1), -0.10 * an), Vector3(-0.08 * an, lerpf(0.965, 0.90, an), 0.012 * sin(_phase) * an))
		for i in 2:
			var s := -1.0 if i == 0 else 1.0
			_bein_zu(i, _rumpf.position + Vector3(0, 0, s * 0.09), Vector3(0.05 - s * (0.05 + 0.02 * sin(_phase)) * an, 0, s * 0.12), 0.05, 0.0, Vector3(1, 0, s * 0.12), KNOECHEL + SKATE_H)
		_haende_zu(hand, 1.0 if haelt else 0.0)
		return
	var jog := art == "joggen" and t > 1.6
	var stand := 0.32 if jog else 0.60                       # share of the cycle with the foot on the ground
	var zyklus := 0.55 + 0.52 * t if jog else 0.45 + 0.45 * t   # m per double step
	_phase = wrapf(_phase + weg / zyklus * TAU, -PI, PI)
	var ph := fposmod(_phase / TAU, 1.0)
	var hb := (0.865 + 0.025 * cos(4.0 * PI * (ph - stand * 0.5 - 0.25))) if jog else 0.88 + 0.012 * cos(4.0 * PI * (ph - 0.3))
	hb = lerpf(0.91, hb, an)
	_rumpf.transform = Transform3D(Basis(Vector3(0, 0, 1), -(0.13 if jog else 0.05) * an), Vector3(-0.02, hb, 0))
	var halb := zyklus * stand * 0.5
	var auf := -0.75 if jog else -0.55                       # rad: toe-off
	var ab := 0.10 if jog else 0.25                          # … and the heel comes down first
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var q := fposmod(ph + (0.5 if i == 1 else 0.0), 1.0)
		var x := 0.0
		var y := 0.0
		var neig := 0.0
		if q < stand:
			var b := q / stand
			x = lerpf(halb, -halb, b)
			neig = ab * (1.0 - smoothstep(0.0, 0.18, b)) + auf * smoothstep(0.55, 1.0, b)
		else:
			var b := (q - stand) / (1.0 - stand)
			x = lerpf(-halb, halb, smoothstep(0.0, 1.0, b))
			y = (0.22 if jog else 0.07) * sin(PI * pow(b, 0.8))
			neig = lerpf(auf, ab, smoothstep(0.0, 0.8, b))
		neig *= an
		# it rolls over the heel (tip up) or the ball of the foot (heel up): that point of the sole touches the ground
		var vorne := 0.17 if neig < 0.0 else -0.08
		var ziel := Vector3(vorne, 0, s * 0.09).lerp(Vector3(x + vorne, y, s * 0.075), an)
		_bein_zu(i, _rumpf.position + Vector3(0.02, 0, s * 0.09), ziel, vorne, neig, Vector3(1, 0, 0))
	_haende_zu(hand, 1.0 if haelt else 0.0)
