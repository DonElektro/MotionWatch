extends Node3D
## Das Stativ von MoveEye (Nr. sim-72): drei ausziehbare Beine mit orangen Klemmen und Gummifüssen, eine Säule zum Ausziehen. Steht im
## rig, dreht also nicht mit dem Kopf. Auf dem Mover gibt es nur eine runde Stange (main.gd mast_pole).
##   setze(hoch)  hoch = Oberkante über dem Boden (m): zuerst werden die Beine länger (bis NABE_MAX), dann die Säule; tief unten spreizen
##                sich die Beine, weil sie nicht kürzer als BEIN_MIN werden.
##   Die Füsse stehen auf dem Boden, auch am Hang (bis HANG). Die eigene Kopfkamera sieht das Stativ nicht (Ebene des eigenen Gehäuses).

const NABE_MAX := 1.45                   # m: so hoch heben die Beine die Nabe
const NABE_MIN := 0.12
const SAEULE_MIN := 0.1                  # m: so weit schaut die Säule immer heraus
const BEIN_MIN := 0.6                    # m: ganz zusammengeschoben
const SPREIZ := 0.42                     # Fuss-Abstand von der Mitte je Meter Nabenhöhe
const HANG := 0.4                        # m: so viel höher / tiefer darf ein Fuss stehen
const GRAU := Color(0.56, 0.58, 0.61)
const DUNKEL := Color(0.13, 0.14, 0.15)
const ORANGE := Color(0.93, 0.47, 0.1)
const R_BEIN := [0.017, 0.0138, 0.0108]
const R_SAEULE := [0.021, 0.0172, 0.0138]

var main
var ebene := 1                           # VisualInstance3D.layers
var hoch := 0.0
var nabe := 0.0
var fuesse: Array = []                   # Vector3 im rig (Tests)
var _beine: Array = []                   # je Bein {rohre: [3], klemmen: [2], fuss, gelenk}
var _saeule: Array = []
var _ringe: Array = []
var _nabe: Array = []
var _stand := ""


static func bauen(main_, rig: Node3D, ebene_: int) -> Node3D:
	var d = load("res://scripts/dreibein.gd").new()
	d.name = "dreibein"
	d.main = main_
	d.ebene = ebene_
	rig.add_child(d)
	d._bauen()
	return d


func _teil(r_oben: float, r_unten: float, farbe: Color, glanz := 0.45, metall := 0.0) -> MeshInstance3D:
	"""a tube of length 1 along y"""
	var c := CylinderMesh.new()
	c.top_radius = r_oben
	c.bottom_radius = r_unten
	c.height = 1.0
	c.radial_segments = 14
	c.rings = 1
	var m := StandardMaterial3D.new()
	m.albedo_color = farbe
	m.roughness = glanz
	m.metallic = metall
	var mi := MeshInstance3D.new()
	mi.mesh = c
	mi.material_override = m
	mi.layers = ebene
	add_child(mi)
	return mi


func _bauen() -> void:
	for i in range(3):
		var b := {"rohre": [], "klemmen": []}
		for r in R_BEIN:
			b["rohre"].append(_teil(r, r, GRAU, 0.35, 0.6))
		for k in range(2):
			b["klemmen"].append(_teil(R_BEIN[k] + 0.007, R_BEIN[k] + 0.007, ORANGE))
		b["fuss"] = _teil(0.017, 0.026, DUNKEL, 0.95)
		b["gelenk"] = _teil(0.022, 0.022, DUNKEL, 0.6)
		_beine.append(b)
	for r in R_SAEULE:
		_saeule.append(_teil(r, r, GRAU, 0.35, 0.6))
	for k in range(2):
		_ringe.append(_teil(R_SAEULE[k] + 0.007, R_SAEULE[k] + 0.007, ORANGE))
	_nabe = [_teil(0.05, 0.058, DUNKEL, 0.6), _teil(0.032, 0.032, ORANGE), _teil(0.04, 0.03, DUNKEL, 0.6)]     # hub, its clamp, the plate on top


static func _von_bis(mi: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var d := b - a
	var L := maxf(d.length(), 0.001)
	var y := d / L
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	mi.transform = Transform3D(Basis(x, y * L, x.cross(y)), (a + b) * 0.5)


static func masse(h: float) -> Dictionary:
	"""{nabe, saeule, radius} for this height"""
	var n := clampf(h - SAEULE_MIN, NABE_MIN, NABE_MAX)
	return {"nabe": n, "saeule": maxf(0.02, h - n), "radius": maxf(SPREIZ * n, sqrt(maxf(0.0, BEIN_MIN * BEIN_MIN - n * n)))}


func platte_hoch(g: Vector3) -> float:
	"""the height of a foot at g: the flat charging station at the place of MoveEye (patrol.gd, 1.2 x 1.4 m) carries it (top + 2 cm)"""
	var p: Vector3 = main.patrol._dock.to_local(g)
	return maxf(g.y, main.patrol._dock.global_position.y + 0.02) if absf(p.x) < 0.6 and absf(p.z) < 0.7 else g.y


func setze(h: float) -> void:
	var rig := get_parent() as Node3D
	var platte: bool = rig.is_inside_tree() and main != null and main.patrol != null and is_instance_valid(main.patrol._dock) and main.patrol._dock.is_inside_tree()
	var s := "%.3f|%s|%s" % [h, rig.global_transform if rig.is_inside_tree() else rig.transform, platte]
	if s == _stand:
		return
	_stand = s
	hoch = h
	var M := masse(h)
	nabe = M["nabe"]
	fuesse = []
	for i in range(3):
		var w := deg_to_rad(60.0 + 120.0 * i)                # one leg points backwards, the front stays free
		var aus := Vector3(sin(w), 0, -cos(w))
		var fuss: Vector3 = aus * float(M["radius"])
		if main != null and main.hilly() and rig.is_inside_tree():
			var g: Vector3 = rig.global_transform * fuss
			fuss.y = clampf(float(main.ground_y(g.x, g.z)) - rig.global_position.y, -HANG, minf(HANG, nabe * 0.6))
		if platte:
			fuss.y = platte_hoch(rig.global_transform * fuss) - rig.global_position.y
		fuesse.append(fuss)
		var oben := aus * 0.055 + Vector3(0, nabe - 0.01, 0)
		var d := fuss - oben
		var L := d.length()
		var y := d / L
		var b: Dictionary = _beine[i]
		var erst := minf(BEIN_MIN * 0.86, L - 0.2)               # the thick tube never changes, the two inside slide out evenly
		var rest := L - erst
		var p := [oben, oben + y * erst, oben + y * (erst + rest * 0.5), fuss]
		for k in range(3):
			_von_bis(b["rohre"][k], p[k], p[k + 1])
		for k in range(2):
			_von_bis(b["klemmen"][k], p[k + 1] - y * 0.045, p[k + 1])
		_von_bis(b["fuss"], fuss, fuss - y * 0.055)
		_von_bis(b["gelenk"], oben + y * 0.05, oben - y * 0.012)
	var S: float = M["saeule"]
	var a0 := nabe - 0.02
	var teil := (h - a0) / 3.0 if S > 0.75 else 0.0                 # long: three tubes, short: only the first
	var q := [a0, a0 + teil, a0 + 2.0 * teil, h] if teil > 0.0 else [a0, h, h, h]
	for k in range(3):
		var da: bool = q[k + 1] - q[k] > 0.005
		_saeule[k].visible = da
		if da:
			_von_bis(_saeule[k], Vector3(0, q[k], 0), Vector3(0, q[k + 1], 0))
	for k in range(2):
		_ringe[k].visible = teil > 0.0
		if teil > 0.0:
			_von_bis(_ringe[k], Vector3(0, q[k + 1] - 0.05, 0), Vector3(0, q[k + 1], 0))
	_von_bis(_nabe[0], Vector3(0, nabe - 0.05, 0), Vector3(0, nabe + 0.03, 0))
	_von_bis(_nabe[1], Vector3(0, nabe + 0.03, 0), Vector3(0, nabe + 0.065, 0))
	_von_bis(_nabe[2], Vector3(0, h - 0.03, 0), Vector3(0, h, 0))
