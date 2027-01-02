extends RefCounted
## Unter Dingen mit einem Boden wächst kein Gras (Nr. sim-86, Notiz des Besitzers: «Im Zelt wächst Gras aus dem Boden»): Zelte, Wohnwagen,
## Häuser, Autos, Container. Büschel und Blumen werden weiter gestreut wie immer (gleicher Zufall, die Szene bleibt dieselbe), danach
## verschwinden die, die in einer Fläche stehen. Das Gras rundherum bleibt.
## Woher die Flächen kommen:
##  - feste Dinge: die Hindernis-Kästen von main.gd (die reichen 10 bis 25 cm über das Ding hinaus). Ab Werk zählen Kästen ab 1,65 m Breite,
##    ohne Zäune und Hecken (people_only) und ohne Tische und Bänke (niedriger als 1,3 m). main.set_obstacle_boden(true / false) sagt es
##    fürs letzte Hindernis ausdrücklich: runde Jurten ja, Hochsitz nein.
##  - das eigene Camp beim Erkunden (erkunden_camp.gd): MASSE. Beim Einpacken oder Verschieben kommt das Gras zurück.
## Wer Gras neu baut, während man herumgeht (boden_nah.gd, bergtal_stil_flora.gd), ruft neu(vis).

const RAND := 0.05                     # so viel kleiner als der Hindernis-Kasten
const FELD := 4.0                      # Raster, damit auch ein ganzes Dorf schnell bleibt
const GRUPPE := "halme_frei"           # Gras, das beim Herumgehen entsteht (die Wiese der Szenen ist in «meadow»)
const MASSE := {                       # Ding des Camps: [Breite, Tiefe] oder [Radius]
	"kuppelzelt": [1.2], "einmannzelt": [0.95, 2.4], "tarp": [0.65, 2.0], "biwaksack": [0.65, 2.0], "isomatte": [0.65, 2.0]}
const BETT := {"tent": "kuppelzelt", "tent1": "einmannzelt", "tarp": "tarp", "bivy": "biwaksack", "mat": "isomatte"}

var m
var _ort := ""
var _fest := {}                        # Feld -> [Fläche, …]
var _camp := {}
var _camp_l: Array = []


func _init(main_, alt = null) -> void:
	m = main_
	_ort = str(m.scene)
	if alt != null and alt._ort == _ort:                        # die gleiche Szene neu gebaut (Grafik): das Camp steht noch
		_camp = alt._camp
		_camp_l = alt._camp_l


static func _flaeche(c: Vector2, mass: Array, b: Basis) -> Dictionary:
	if mass.size() == 1:
		return {"c": c, "r": float(mass[0])}
	return {"c": c, "h": Vector2(float(mass[0]), float(mass[1])) / 2.0, "bi": b.inverse()}


static func _weite(f: Dictionary) -> float:
	return float(f["r"]) if f.has("r") else (f["h"] as Vector2).length()


static func _ins_raster(raster: Dictionary, f: Dictionary) -> void:
	var w := Vector2.ONE * _weite(f)
	var lo := (((f["c"] as Vector2) - w) / FELD).floor()
	var hi := (((f["c"] as Vector2) + w) / FELD).floor()
	for x in range(int(lo.x), int(hi.x) + 1):
		for z in range(int(lo.y), int(hi.y) + 1):
			var k := Vector2i(x, z)
			if not raster.has(k):
				raster[k] = []
			raster[k].append(f)


static func _hat_boden(o: Dictionary) -> bool:
	if o.has("boden"):
		return bool(o["boden"]) and (not o.has("r") or float(o["r"]) > 0.9)
	if not o.has("h") or bool(o["po"]):
		return false
	var h: Vector2 = o["h"]
	var ht := float(o.get("ht", 0.0))
	return minf(h.x, h.y) >= 0.82 and (ht == 0.0 or ht >= 1.3)


func drin(p: Vector3) -> bool:
	"""steht (x, z) auf dem Boden eines Dings?"""
	var k := Vector2i(floori(p.x / FELD), floori(p.z / FELD))
	var q := Vector2(p.x, p.z)
	for raster in [_fest, _camp]:
		for f in raster.get(k, []):
			var d: Vector2 = q - (f["c"] as Vector2)
			if f.has("r"):
				if d.length() < float(f["r"]):
					return true
				continue
			var l: Vector3 = (f["bi"] as Basis) * Vector3(d.x, 0, d.y)
			if absf(l.x) < (f["h"] as Vector2).x and absf(l.z) < (f["h"] as Vector2).y:
				return true
	return false


func szene() -> void:
	"""die Szene steht oder ein Ding kam dazu: alle Flächen neu, dann das Gras"""
	_fest = {}
	for o in m.obstacles:
		if not _hat_boden(o):
			continue
		if o.has("r"):
			_ins_raster(_fest, {"c": o["c"], "r": float(o["r"]) - RAND})
		else:
			_ins_raster(_fest, {"c": o["c"], "h": (o["h"] as Vector2) - Vector2.ONE * RAND, "bi": o["bi"]})
	if m.scene == "bergtal":                                    # der eigene Schlafplatz
		var n = m.test_props.get("Zelt", m.test_props.get("Schlafplatz"))
		if n is Node3D and is_instance_valid(n) and n.is_inside_tree() and BETT.has(str(m.get("bt_bed"))):
			_ins_raster(_fest, _ding(BETT[str(m.get("bt_bed"))], n.global_position, n.global_rotation.y))
	for vis in _alle():
		_maehen(vis)


func _ding(id: String, p: Vector3, yaw: float) -> Dictionary:
	return _flaeche(Vector2(p.x, p.z), MASSE[id], Basis(Vector3.UP, yaw))


func camp(stehen: Array) -> void:
	"""das Camp beim Erkunden hat sich geändert: [{id, x, y, z, yaw}, …] (die mit Boden zählen)"""
	var neu_l := []
	for e in stehen:
		if MASSE.has(str(e["id"])):
			neu_l.append(_ding(str(e["id"]), Vector3(float(e["x"]), 0, float(e["z"])), float(e["yaw"])))
	if neu_l.is_empty() and _camp_l.is_empty():
		return
	var orte := []                                              # nur dort nachsehen, wo etwas stand oder steht
	for f in neu_l + _camp_l:
		var w := _weite(f)
		orte.append(Rect2((f["c"] as Vector2) - Vector2.ONE * w, Vector2.ONE * w * 2.0))
	_camp_l = neu_l
	_camp = {}
	for f in neu_l:
		_ins_raster(_camp, f)
	for vis in _alle():
		var r := _rect(vis)
		for o in orte:
			if r.intersects(o):
				_maehen(vis)
				break


func neu(vis: MultiMeshInstance3D) -> void:
	"""Gras, das gerade entstanden ist (schon im Baum)"""
	vis.add_to_group(GRUPPE)
	if not (_fest.is_empty() and _camp.is_empty()):
		_maehen(vis)


func _alle() -> Array:
	return m.get_tree().get_nodes_in_group("meadow") + m.get_tree().get_nodes_in_group(GRUPPE)


static func _rect(vis: MultiMeshInstance3D) -> Rect2:
	var a: AABB = vis.global_transform * vis.get_aabb()
	return Rect2(a.position.x, a.position.z, a.size.x, a.size.z).grow(0.5)


func _maehen(vis) -> void:
	"""was in einer Fläche steht, verschwindet; was früher verschwand und jetzt frei steht, kommt zurück"""
	if not vis is MultiMeshInstance3D or vis.is_queued_for_deletion() or vis.multimesh == null:
		return
	var mm: MultiMesh = vis.multimesh
	if mm.transform_format != MultiMesh.TRANSFORM_3D or mm.instance_count == 0:
		return
	var weg: Dictionary = mm.get_meta("frei_weg", {})
	if weg.is_empty() and not _in_der_naehe(_rect(vis)):
		return
	var xf: Transform3D = vis.global_transform
	for i in range(mm.instance_count):
		var t: Transform3D = weg[i] if weg.has(i) else mm.get_instance_transform(i)
		if drin(xf * t.origin):
			if not weg.has(i):
				weg[i] = t
				mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), t.origin - Vector3(0, 3.0, 0)))
		elif weg.has(i):
			mm.set_instance_transform(i, t)
			weg.erase(i)
	mm.set_meta("frei_weg", weg)


func _in_der_naehe(r: Rect2) -> bool:
	var lo := (r.position / FELD).floor()
	var hi := (r.end / FELD).floor()
	if (hi.x - lo.x + 1.0) * (hi.y - lo.y + 1.0) > _fest.size() + _camp.size():
		for raster in [_fest, _camp]:
			for k in raster:
				if k.x >= lo.x and k.x <= hi.x and k.y >= lo.y and k.y <= hi.y:
					return true
		return false
	for x in range(int(lo.x), int(hi.x) + 1):
		for z in range(int(lo.y), int(hi.y) + 1):
			if _fest.has(Vector2i(x, z)) or _camp.has(Vector2i(x, z)):
				return true
	return false
