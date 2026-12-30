extends RefCounted
## Kabel am Kamerakopf (Gehäuse v7, gehaeuse-5, Besitzer 30.12.2026): Flachbandkabel, Servo-, Lampen- und Sensorkabel vom Kopf über den
## Haken am Drehteller zur Kammklemme, sie biegen sich beim Schwenken und Neigen mit. Gerechnet wird nichts: Tabellen und Netze kommen aus
## inhalte/gehaeuse/kabel_v7.json (hardware/gehaeuse/Quellcode/beta7/beta7_kabel.py, dort steht das Format), hier wird nur zwischen zwei
## Stellungen gemischt. Dasselbe macht MoveEye in «Bauen». Eigene Datei, benutzt von der Werkstatt und vom Gerät im Spiel:
##   var k = KABEL.new(); if k.bau(knoten_unterteil, knoten_drehteil): k.stelle(schwenken, neigen, regenhaube, transporthaube)
## Schwenken + = rechts, Neigen + = nach oben, Grad (wie werkstatt_kopf.gd). «zu_kurz» = die Schlaufe reicht nicht, sie ist rot.

const DATEI := "res://inhalte/gehaeuse/kabel_v7.json"
const SCHRITT := 0.25                          # Grad: kleinere Bewegungen zeichnen nicht neu

static var _daten := {}                        # für alle Geräte einmal gelesen
var zu_kurz := false
var variante := ""                             # lang | kurz | haube
var schlaufe: MeshInstance3D = null            # hängt am Unterteil
var kopf: MeshInstance3D = null                # hängt am Drehteil
var _mat: StandardMaterial3D = null
var _rot: StandardMaterial3D = null
var _alt := [INF, INF, ""]
var ms_last := 0.0


static func daten() -> Dictionary:
	if not _daten.is_empty():
		return _daten
	if not FileAccess.file_exists(DATEI):
		return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(DATEI))
	if not (j is Dictionary) or not j.has("lagen") or not j.has("netze"):
		return {}
	var out := {"lagen": {}, "netze": {}, "ersetzt": j.get("ersetzt", []), "sicht": float(j.get("sichtweite_m", 6.0)), "rot": Color(str(j.get("rot", "#e02020")))}
	for k in j["lagen"]:
		var t: Dictionary = j["lagen"][k]
		var P := []
		var U := []
		for i in (t["winkel"] as Array).size():
			P.append(_vek(t["p"][i], 0.0001))      # 0,1 mm -> m
			U.append(_vek(t["u"][i], 0.01))
		out["lagen"][k] = {"w": PackedFloat32Array(t["winkel"]), "n": int(t["n"]), "P": P, "U": U, "grenze": float(t["grenze_grad"])}
	for st in ["schlaufe", "kopf"]:                # alle Farben eines Stücks in einem Netz (Farbe je Punkt)
		var v := PackedVector3Array()
		var n := PackedVector2Array()
		var c := PackedColorArray()
		var f := PackedInt32Array()
		for m in j["netze"]:
			if str(m["stueck"]) != st:
				continue
			var o := v.size()
			var col := Color(str(m["farbe"]))
			for i in range(0, (m["v"] as Array).size(), 3):
				v.append(Vector3(float(m["v"][i]) / 10000.0, float(m["v"][i + 1]) * 0.00001, float(m["v"][i + 2]) * 0.00001))
				c.append(col)
			for i in range(0, (m["n"] as Array).size(), 2):
				n.append(Vector2(float(m["n"][i]), float(m["n"][i + 1])) * 0.01)
			var fa: Array = m["f"]
			for i in range(0, fa.size(), 3):       # Godot: im Uhrzeigersinn
				f.append_array([o + int(fa[i]), o + int(fa[i + 2]), o + int(fa[i + 1])])
		out["netze"][st] = {"v": v, "n": n, "c": c, "f": f}
	_daten = out
	return _daten


static func _vek(a: Array, k: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in range(0, a.size(), 3):
		out.append(Vector3(float(a[i]), float(a[i + 1]), float(a[i + 2])) * k)
	return out


func bau(unterteil: Node3D, drehteil: Node3D, versatz := Vector3.ZERO, ebene := 1, sichtweite := 0.0) -> bool:
	"""die zwei Netze anlegen; versatz = Lage des Modells im Knoten (geraet_v7.json «verschiebung»); sichtweite 0 = immer"""
	if daten().is_empty() or unterteil == null or drehteil == null:
		return false
	_mat = StandardMaterial3D.new()
	_mat.vertex_color_use_as_albedo = true
	_mat.vertex_color_is_srgb = true
	_mat.roughness = 0.6
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_rot = StandardMaterial3D.new()
	_rot.albedo_color = _daten["rot"]
	_rot.emission_enabled = true
	_rot.emission = _daten["rot"]
	_rot.emission_energy_multiplier = 0.5
	_rot.cull_mode = BaseMaterial3D.CULL_DISABLED
	schlaufe = MeshInstance3D.new()
	schlaufe.name = "KabelSchlaufe"
	unterteil.add_child(schlaufe)
	kopf = MeshInstance3D.new()
	kopf.name = "KabelKopf"
	drehteil.add_child(kopf)
	for mi in [schlaufe, kopf]:
		mi.mesh = ArrayMesh.new()
		mi.material_override = _mat
		mi.position = versatz
		mi.layers = ebene
		mi.visibility_range_end = sichtweite
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return true


func zeige(an: bool) -> void:
	for mi in [schlaufe, kopf]:
		if is_instance_valid(mi):
			mi.visible = an


func sichtbar() -> bool:
	return is_instance_valid(schlaufe) and schlaufe.visible


static func ersetzt() -> Array:
	"""die starren Kabel-Teile des Modells, an deren Stelle diese hier treten"""
	return daten().get("ersetzt", [])


func weg() -> void:
	for mi in [schlaufe, kopf]:
		if is_instance_valid(mi):
			mi.queue_free()
	schlaufe = null
	kopf = null


func stelle(pan: float, tilt: float, regenhaube := false, transporthaube := false) -> void:
	"""die Kabel zur Stellung des Kopfs; zeichnet nur neu, wenn sich etwas geändert hat"""
	if schlaufe == null or not is_instance_valid(schlaufe) or not is_instance_valid(kopf):
		return
	var v := "lang"
	if regenhaube:
		v = "kurz"
	elif transporthaube and absf(pan) <= float(_daten["lagen"]["haube"]["grenze"]):
		v = "haube"
	var t0 := Time.get_ticks_usec()
	if v != _alt[2] or absf(pan - float(_alt[0])) >= SCHRITT or (pan == 0.0 and _alt[0] != 0.0):
		_alt[0] = pan
		_alt[2] = v
		variante = v
		_zeichne(schlaufe, "schlaufe", v, -pan)     # Tabelle: + = gegen den Uhrzeiger
		zu_kurz = v != "haube" and absf(pan) > float(_daten["lagen"][v]["grenze"]) + 0.01
		schlaufe.material_override = _rot if zu_kurz else _mat
	if absf(tilt - float(_alt[1])) >= SCHRITT or (tilt == 0.0 and _alt[1] != 0.0):
		_alt[1] = tilt
		_zeichne(kopf, "kopf", "kopf", tilt)
	ms_last = (Time.get_ticks_usec() - t0) / 1000.0


static func linie(lage: String, grad: float) -> Array:
	"""[Punkte, Breiten-Richtungen] der Mittellinie, zwischen den zwei nächsten Stellungen gemischt (ausserhalb: die letzte)"""
	var L: Dictionary = _daten["lagen"][lage]
	var w: PackedFloat32Array = L["w"]
	var i := 0
	while i < w.size() - 2 and grad > w[i + 1]:
		i += 1
	if w.size() < 2:
		return [L["P"][0], L["U"][0]]
	var m := clampf((grad - w[i]) / (w[i + 1] - w[i]), 0.0, 1.0)
	var a: PackedVector3Array = L["P"][i]
	var b: PackedVector3Array = L["P"][i + 1]
	var c: PackedVector3Array = L["U"][i]
	var d: PackedVector3Array = L["U"][i + 1]
	var P := PackedVector3Array()
	var U := PackedVector3Array()
	for k in a.size():
		P.append(a[k].lerp(b[k], m))
		U.append(c[k].lerp(d[k], m))
	return [P, U]


static func _zeichne(mi: MeshInstance3D, stueck: String, lage: String, grad: float) -> void:
	var l := linie(lage, grad)
	var P: PackedVector3Array = l[0]
	var U: PackedVector3Array = l[1]
	var W := PackedVector3Array()
	var n := P.size()
	for i in n:                                    # Rahmen: u quer zum Kabel, w = t × u
		var t := (P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]).normalized()
		U[i] = (U[i] - t * U[i].dot(t)).normalized()
		W.append(t.cross(U[i]))
	var N: Dictionary = _daten["netze"][stueck]
	var v: PackedVector3Array = N["v"]
	var nn: PackedVector2Array = N["n"]
	var vo := PackedVector3Array()
	var no := PackedVector3Array()
	vo.resize(v.size())
	no.resize(v.size())
	for i in v.size():
		var q := v[i]
		var s := q.x * (n - 1)
		var k := mini(int(s), n - 2)
		var m := s - k
		var u := U[k].lerp(U[k + 1], m)
		var w := W[k].lerp(W[k + 1], m)
		vo[i] = P[k].cubic_interpolate(P[k + 1], P[maxi(k - 1, 0)], P[mini(k + 2, n - 1)], m) + u * q.y + w * q.z   # runde Bögen (Catmull-Rom)
		no[i] = (u * nn[i].x + w * nn[i].y).normalized()
	var A := []
	A.resize(Mesh.ARRAY_MAX)
	A[Mesh.ARRAY_VERTEX] = vo
	A[Mesh.ARRAY_NORMAL] = no
	A[Mesh.ARRAY_COLOR] = N["c"]
	A[Mesh.ARRAY_INDEX] = N["f"]
	var am := mi.mesh as ArrayMesh
	am.clear_surfaces()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
