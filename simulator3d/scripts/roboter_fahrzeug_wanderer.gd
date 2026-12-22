extends Node3D
## Roboter-Labor, Wanderwagen: die gehende Figur, die den Wagen zieht (nur Bild, einfache Körper; Besitzer 22.12.2026). Sie steht
## mit den Füssen im Ursprung und schaut nach +X (wie alle Fahrzeuge des Labors). Wo sie steht und wie schnell sie geht, rechnet
## roboter_fahrzeug_wagen.gd. «kopf» trägt die Roboter-Kamera (Blick der Figur).

const HUEFTE := 0.92                   # m
const SCHRITT := 0.70                  # m je Schritt

var kopf: Node3D
var _bein := []                        # [Oberschenkel, Unterschenkel] links / rechts
var _arm := []
var _phase := 0.0
var _mat_c := {}


func _m(c: Color, rough := 0.85) -> StandardMaterial3D:
	var k := c.to_html()
	if not _mat_c.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = rough
		_mat_c[k] = m
	return _mat_c[k]


func _teil(p: Node3D, mesh: Mesh, pos: Vector3, c: Color) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	mi.material_override = _m(c)
	p.add_child(mi)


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
	for s in [-1, 1]:
		var ob := Node3D.new()
		ob.position = Vector3(0, HUEFTE, s * 0.09)
		add_child(ob)
		_teil(ob, _kapsel(0.075, 0.48), Vector3(0, -0.21, 0), hose)
		var un := Node3D.new()
		un.position = Vector3(0, -0.43, 0)
		ob.add_child(un)
		_teil(un, _kapsel(0.055, 0.44), Vector3(0, -0.2, 0), hose)
		_teil(un, _kasten(Vector3(0.27, 0.09, 0.10)), Vector3(0.05, -0.445, 0), Color("#5a3d28"))
		_bein.append([ob, un])
		var ar := Node3D.new()
		ar.position = Vector3(0, 1.40, s * 0.22)
		add_child(ar)
		_teil(ar, _kapsel(0.045, 0.56), Vector3(0, -0.25, 0), jacke)
		_teil(ar, _kugel(0.045), Vector3(0, -0.56, 0), haut)
		_arm.append(ar)
	_teil(self, _kapsel(0.15, 0.62), Vector3(0, 1.18, 0), jacke)
	_teil(self, _kasten(Vector3(0.24, 0.16, 0.30)), Vector3(0, 0.94, 0), hose)
	_teil(self, _kasten(Vector3(0.27, 0.05, 0.33)), Vector3(0, 1.0, 0), orange)            # hip belt
	_teil(self, _kasten(Vector3(0.18, 0.44, 0.30)), Vector3(-0.23, 1.30, 0), sack)          # rucksack
	_teil(self, _kasten(Vector3(0.05, 0.16, 0.22)), Vector3(-0.34, 1.22, 0), sack.darkened(0.2))
	# the coupling: a bracket from the belt / rucksack to the ball
	var von := -0.13 if not am_rucksack else -0.30
	_teil(self, _kasten(Vector3(maxf(0.03, hinten + von), 0.035, 0.06)), Vector3((von - hinten) * 0.5, kupplung_h, 0), Color("#8a8d92"))
	_teil(self, _kugel(0.028), Vector3(-hinten, kupplung_h, 0), Color("#c0c4c8"))
	kopf = Node3D.new()
	kopf.position = Vector3(0, 1.62, 0)
	add_child(kopf)
	_teil(kopf, _kugel(0.105), Vector3.ZERO, haut)
	var hut := CylinderMesh.new()
	hut.top_radius = 0.09
	hut.bottom_radius = 0.17
	hut.height = 0.07
	_teil(kopf, hut, Vector3(0, 0.085, 0), Color("#b08d57"))


func gehen(weg: float, tempo: float) -> void:
	"""weg = seit dem letzten Bild gegangen (m, rückwärts −), tempo m/s: Beine und Arme"""
	_phase = wrapf(_phase + weg / SCHRITT * PI, -PI, PI)
	var a := clampf(absf(tempo) / 0.9, 0.0, 1.0) * 0.42
	for i in _bein.size():
		var ph := _phase + (PI if i == 1 else 0.0)
		var vor := sin(ph) * a
		(_bein[i][0] as Node3D).rotation = Vector3(0, 0, vor + a * 0.15)
		(_bein[i][1] as Node3D).rotation = Vector3(0, 0, -maxf(0.0, cos(ph)) * a * 1.3 - a * 0.1)
		(_arm[i] as Node3D).rotation = Vector3(0, 0, -vor * 0.8)
