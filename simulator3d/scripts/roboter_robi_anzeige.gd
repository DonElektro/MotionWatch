extends "res://scripts/roboter_anzeige.gd"
## Roboter-Labor «Robi» (Nr. robi-1): die Physik-Anzeigen wie bei den anderen (Schwerpunkt, Stützfläche, Kipp-Reserve, Ziel);
## anders sind nur die Kennungen seiner Antriebe. Die Last zeigt er als farbige Kugeln vor den Gelenken, denn seine Teile sind
## je ein einziges Netz (roboter_robi_form.gd).

const KUGELN := {"hy": ["ober", 0.080], "kn": ["unter", 0.070], "fk": ["knoechel", 0.050], "sk": ["schulter1", 0.068], "el": ["unterarm", 0.052]}
var _kugeln := []                      # [Antrieb-Nummer, Material]
var _fuer := -1


func _bauen() -> void:
	"""after every build of the robot: one small ball on the outside of each big joint"""
	_fuer = m.bodies[0]["rb"].get_instance_id()
	_kugeln = []
	var sm := SphereMesh.new()
	sm.radius = 0.016
	sm.height = 0.032
	sm.radial_segments = 12
	sm.rings = 6
	for sv in m.servos:
		if not KUGELN.has(sv["kind"]):
			continue
		var mi := MeshInstance3D.new()
		mi.name = "last"
		mi.mesh = sm
		var mat := StandardMaterial3D.new()
		mi.material_override = mat
		mi.position = Vector3(0, 0, float(sv["side"]) * float(KUGELN[sv["kind"]][1]))
		mi.transform = Transform3D(Basis() * scale.x, mi.position * scale.x)      # (the size of the robot: roboter_labor.gd groesse_setzen)
		(m.bodies[sv["child"]]["rb"] as Node3D).add_child(mi)
		_kugeln.append([m.servo_index(sv["id"]), mat, mi])


func _paint_load() -> void:
	if _fuer != m.bodies[0]["rb"].get_instance_id():
		_bauen()
	for q in _kugeln:
		(q[2] as Node3D).visible = show_load
		var l := float(m.servos[q[0]]["load"])
		(q[1] as StandardMaterial3D).albedo_color = load_color(l)
		(q[1] as StandardMaterial3D).emission_enabled = l >= 1.0
		(q[1] as StandardMaterial3D).emission = ROT * 0.6


func currents() -> Dictionary:
	var d := {"koerper": 0.0, "beine": 0.0, "rest": 0.0}
	for sv in m.servos:
		var k := "beine" if sv["kind"] in m.TEILE_BEIN else ("koerper" if sv["kind"] in ["tz", "tk"] else "rest")
		d[k] += float(sv["current"])
	d["total"] = d["koerper"] + d["beine"] + d["rest"]
	return d
