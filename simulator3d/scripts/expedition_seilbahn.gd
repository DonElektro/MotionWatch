extends Node3D
## Expedition: die Materialseilbahn von der Höhle ins Tal (Besitzer 30.12.2026, «Start im Tal»). Vom Eingang der Höhle führt kein
## fahrbarer Weg hinunter (rund 550 m Höhe, 270 m davon über 35°). Der Roboter steht eingefroren auf der Plattform und fährt in FAHRT
## Sekunden mit; oben und unten langsam, dazwischen schnell. Danach übergibt expedition.gd ihn an die Physik.
## Gebaut wird erst beim Start eines Auftrags (zwei Masten, Seil, Plattform), weg ist sie mit dem Ende des Auftrags.

const FAHRT := 13.0
const HOCH := 5.5                      # m: Seil über dem Boden an den Masten
const FREI := 7.0                      # m: so hoch über dem Gelände bleibt das Seil mindestens
const TEILE := 64

var bt
var platte: Node3D = null
var t := 0.0
var faehrt := false
var _seil := PackedVector3Array()      # Tal-Koordinaten
var _breite := 1.2


func bauen(bt_, oben: Vector2, unten: Vector2, breite: float) -> void:
	bt = bt_
	_breite = maxf(1.2, breite + 0.5)
	var Bt = bt.get_script()
	var a := Vector3(oben.x, Bt.H(oben.x, oben.y) + HOCH, oben.y)
	var c := Vector3(unten.x, Bt.H(unten.x, unten.y) + HOCH, unten.y)
	for i in range(TEILE + 1):
		var f := float(i) / TEILE
		var p := a.lerp(c, f)
		p.y -= 4.0 * f * (1.0 - f) * a.distance_to(c) * 0.03
		if i > 0 and i < TEILE:
			p.y = maxf(p.y, Bt.H(p.x, p.z) + FREI)
		_seil.append(p)
	for r in range(3):                                   # über einer Kuppe rund statt geknickt
		for i in range(1, TEILE):
			_seil[i].y = maxf(_seil[i].y, (_seil[i - 1].y + _seil[i + 1].y) * 0.5) if _seil[i].y < Bt.H(_seil[i].x, _seil[i].z) + FREI + 1.0 else _seil[i].y
	var stahl := _mat(Color("4a5058"), 0.5, 0.6)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_LINES)
	for i in range(TEILE):
		st.add_vertex(_seil[i])
		st.add_vertex(_seil[i + 1])
	_netz(st.commit(), Vector3.ZERO, _mat(Color("22262b"), 0.7), self)
	for e in [[a, _seil[1] - a], [c, c - _seil[TEILE - 1]]]:
		_mast(e[0], e[1], stahl)
	platte = Node3D.new()
	add_child(platte)
	var orange := _mat(Color("d9791f"), 0.6)
	_quader(Vector3(_breite * 1.35, 0.08, _breite), Vector3(0, -0.04, 0), _mat(Color("6d5236"), 0.9), platte)
	for s in [-1.0, 1.0]:
		_quader(Vector3(_breite * 1.35, 0.1, 0.05), Vector3(0, 0.02, s * _breite * 0.5), orange, platte)
		for x in [-1.0, 1.0]:
			_stab(Vector3(x * _breite * 0.66, 0.0, s * _breite * 0.5), Vector3(0, HOCH - 0.95, 0), 0.018, stahl, platte)
	_quader(Vector3(0.7, 0.16, 0.14), Vector3(0, HOCH - 0.87, 0), orange, platte)
	stellen(0.0)


func _mast(kopf: Vector3, ri: Vector3, m: Material) -> void:
	var quer := Vector3(-ri.z, 0, ri.x).normalized()
	for s in [-1.0, 1.0]:
		_stab(kopf + quer * s * (_breite * 0.5 + 0.8) - Vector3(0, HOCH + 0.8, 0), kopf + quer * s * 0.12 + Vector3(0, 0.25, 0), 0.09, m, self)
	_stab(kopf - quer * (_breite * 0.3 + 0.5) - Vector3(0, 1.5, 0), kopf + quer * (_breite * 0.3 + 0.5) - Vector3(0, 1.5, 0), 0.05, m, self)
	var rad := CylinderMesh.new()
	rad.top_radius = 0.28
	rad.bottom_radius = 0.28
	rad.height = 0.08
	var mi := _netz(rad, kopf - Vector3(0, 0.05, 0), _mat(Color("d9791f"), 0.5), self)
	mi.basis = Basis(quer, 0.0) * Basis(Quaternion(Vector3.UP, quer))


static func _mat(c: Color, rau: float, metall := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rau
	m.metallic = metall
	return m


func _netz(m: Mesh, p: Vector3, mt: Material, par: Node3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.position = p
	mi.material_override = mt
	par.add_child(mi)
	return mi


func _quader(g: Vector3, p: Vector3, mt: Material, par: Node3D) -> void:
	var b := BoxMesh.new()
	b.size = g
	_netz(b, p, mt, par)


func _stab(a: Vector3, c: Vector3, r: float, mt: Material, par: Node3D) -> void:
	var z := CylinderMesh.new()
	z.top_radius = r
	z.bottom_radius = r
	z.height = a.distance_to(c)
	z.radial_segments = 8
	var mi := _netz(z, (a + c) * 0.5, mt, par)
	mi.basis = Basis(Quaternion(Vector3.UP, (c - a).normalized()))


static func weg_f(x: float) -> float:
	"""Zeit 0 … 1 -> Seil 0 … 1: an beiden Enden gemächlich"""
	return smoothstep(0.0, 1.0, smoothstep(0.0, 1.0, x))


func stellen(f: float) -> void:
	var x := clampf(f, 0.0, 1.0) * TEILE
	var i := mini(int(x), TEILE - 1)
	var p := _seil[i].lerp(_seil[i + 1], x - i)
	var d := _seil[TEILE] - _seil[0]
	platte.transform = Transform3D(Basis(Vector3.UP, atan2(-d.z, d.x)), p - Vector3(0, HOCH - 0.3, 0))


func schritt(dt: float) -> bool:
	"""true = unten angekommen"""
	t = minf(FAHRT, t + dt)
	stellen(weg_f(t / FAHRT))
	return t >= FAHRT


func stand() -> Transform3D:
	return platte.global_transform.orthonormalized()


func frei_min() -> float:
	"""kleinster Abstand Seil - Boden zwischen den Masten (Test)"""
	var Bt = bt.get_script()
	var m := INF
	for i in range(1, TEILE):
		m = minf(m, _seil[i].y - Bt.H(_seil[i].x, _seil[i].z))
	return m
