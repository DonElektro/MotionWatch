extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 5): MoveEye auf einem Mast, abnehmbar, in zwei Höhen (STUFEN). Der Mast steckt in einer Hülse
## rechts hinten aussen am Rahmen (neben dem Deckel: Deckel, Gepäck, Sitz und Zelt bleiben frei). Der Kopf ist derselbe wie bei Quad
## und Mover: gebaut von roboter_fahrzeug_modell.gd _bild_kopf() (Klasse Kopf). Masse und Kollisionsform zählen (Schwerpunkt!).
## Kamerabild: der Weg, den es schon gibt - die «Roboter-Kamera» des Labors folgt model.robot_cam; ist das Mastbild an, zeigt
##   robot_cam auf den Kopf am Mast, sonst wie immer auf den Blick der Figur. Orte ohne dieses Bild im Bild (Höhle, Bergtal) bekommen mit bild()
##   ein eigenes kleines (320 × 180, höchstens 10 Bilder / s, nur solange es sichtbar ist, auf Lite aus).
## Schwenken (±170°) und Neigen (−35 … +25°). Teil von roboter_fahrzeug_wagen_aufbau.gd.

const Quality = preload("res://scripts/quality.gd")
const STUFEN := [0.0, 1.45, 2.10]      # m: Oberkante des Rohrs über dem Boden
const ORT := Vector2(-0.46, 0.335)     # x, z
const FUSS_H := 0.46                   # Unterkante des Rohrs über dem Boden
const M_KOPF := 1.5                    # kg (wie Quad und Mover)
const M_ROHR := 0.9
const M_HUELSE := 0.3
const P_KOPF := 7.0                    # W: Rechner, Kamera, Servos (Annahme)
const NEIGE := [-35.0, 25.0]
const BILD_S := 0.1
const ACHSE := 0.1623                  # m: Neige-Achse über dem Rohr


class Kopf extends "res://scripts/roboter_fahrzeug_modell.gd":
	## baut nur den Kopf mit Rohr (nichts davon rechnet)
	func _mast_x() -> float:
		return 0.0


var w
var stufe := 0
var bild_an := true
var schwenk := 0.0                     # ° (+ = links)
var neige := 0.0                       # ° (+ = hinauf)
var kopf: Node3D = null
var kamera: Node3D = null
var _neig: Node3D = null
var _kam_h := 0.0
var _knoten: Node3D = null
var _formen := []
var _rumpf: Node3D = null
var _cam_alt = null                    # robot_cam des Wagens ohne Mast
var _vp: SubViewport = null
var _vp_cam: Camera3D = null
var _vp_folgt: RemoteTransform3D = null    # hängt am Kopf: das Bild ist nie einen Schritt hinter ihm (sonst sähe er sich von hinten)
var _vp_t := 0.0
var _vp_zeigt: Control = null


func _init(wagen) -> void:
	w = wagen


func kopf_lokal() -> Vector3:
	return Vector3(ORT.x, w.h_lokal(STUFEN[stufe] + ACHSE), ORT.y)


func masse_teile() -> Array:
	if stufe == 0:
		return []
	var h: float = STUFEN[stufe]
	return [[M_KOPF, kopf_lokal() - Vector3(0, 0.03, 0), Vector3(0.12, 0.18, 0.12)],
			[M_ROHR, Vector3(ORT.x, w.h_lokal((FUSS_H + h) * 0.5), ORT.y), Vector3(0.03, h - FUSS_H, 0.03)],
			[M_HUELSE, Vector3(ORT.x, w.h_lokal(0.52), ORT.y - 0.03), Vector3(0.05, 0.14, 0.06)]]


func hoch_genug(s: int) -> bool:
	"""hat der Mast Platz nach oben (Decke, Ast)?"""
	var st = w._strahlen()
	if st == null:
		return true
	var xf: Transform3D = w._xf()
	var u := Vector3(ORT.x, w.h_lokal(FUSS_H), ORT.y)
	var q := PhysicsRayQueryParameters3D.create(xf * u, xf * Vector3(ORT.x, w.h_lokal(STUFEN[s] + 0.28), ORT.y), w.LAYER_GELAENDE)
	q.exclude = [w.chassis.get_rid()]
	return st.intersect_ray(q).is_empty()


func setze(s: int) -> void:
	stufe = clampi(s, 0, STUFEN.size() - 1)
	if _rumpf != null and is_instance_valid(_rumpf):
		_stellen()
		w._massen()


func gebaut(rumpf: Node3D) -> void:
	"""der Wagen ist neu gebaut (die alten Knoten gibt es nicht mehr)"""
	_rumpf = rumpf
	_knoten = null
	_formen = []
	_cam_alt = w.robot_cam
	_stellen()


func _stellen() -> void:
	if _knoten != null and is_instance_valid(_knoten):
		_rumpf.remove_child(_knoten)
		_knoten.free()
	_knoten = null
	for cs in _formen:
		if is_instance_valid(cs):
			cs.get_parent().remove_child(cs)
			cs.free()
	_formen = []
	kopf = null
	kamera = null
	_neig = null
	if stufe > 0:
		_bauen()
	w.cam_head = kopf
	kamera_waehlen()


func _bauen() -> void:
	var h: float = STUFEN[stufe]
	_knoten = Node3D.new()
	_knoten.name = "mast"
	_knoten.position = Vector3(ORT.x, 0, ORT.y)
	_rumpf.add_child(_knoten)
	var alu: Material = w._mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	var dunkel: Material = w._mat(Color(0.12, 0.13, 0.13))
	var orange: Material = w._mat(Color(0.9, 0.55, 0.1))
	# head and thin tube, the very same as on the Quad and the Mover
	var k := Kopf.new()
	var oben := 0.55
	k.bp["mast"] = oben
	var halter := Node3D.new()
	halter.position = Vector3(0, w.h_lokal(h) - k.RUMPF_H * 0.5 - oben, 0)
	_knoten.add_child(halter)
	k._bild_kopf(halter)
	kopf = k.cam_head
	kamera = k.robot_cam
	_neig = (k._kopf_basis as Node3D).get_child(0)
	k.free()
	_teilen(halter)
	_kam_h = kamera.position.y - _neig.position.y
	# the lower tube slides over the upper one; clamp, sleeve at the frame, cable
	var unten := h - oben + 0.10
	w._zyl(_knoten, 0.021, unten - FUSS_H, Transform3D(Basis(), Vector3(0, w.h_lokal((unten + FUSS_H) * 0.5), 0)), alu)
	w._zyl(_knoten, 0.026, 0.035, Transform3D(Basis(), Vector3(0, w.h_lokal(unten), 0)), dunkel)
	w._kasten(_knoten, Vector3(0.012, 0.02, 0.035), Vector3(0, w.h_lokal(unten), 0.034), orange)
	w._zyl(_knoten, 0.027, 0.13, Transform3D(Basis(), Vector3(0, w.h_lokal(0.525), 0)), dunkel)
	w._kasten(_knoten, Vector3(0.05, 0.05, 0.10), Vector3(0, w.h_lokal(0.52), -0.055), alu)
	w._kasten(_knoten, Vector3(0.018, 0.018, 0.04), Vector3(0, w.h_lokal(0.56), 0.038), orange)
	for e in [[Vector3(0.14, 0.20, 0.14), h + 0.10], [Vector3(0.04, h - FUSS_H, 0.04), (h + FUSS_H) * 0.5]]:
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = (e[0] as Vector3) * w.g
		cs.shape = b
		cs.position = Vector3(ORT.x, w.h_lokal(e[1]), ORT.y) * w.g
		w.chassis.add_child(cs)
		_formen.append(cs)
	richten(schwenk, neige)


func _teilen(halter: Node3D) -> void:
	"""am echten Gerät steht das Gehäuse still, nur der Kopf darauf dreht und neigt sich: die Teile nach ihrer Gruppe aufteilen"""
	var GEH = load(Kopf.GEH_PFAD) if ResourceLoader.exists(Kopf.GEH_PFAD) else null
	if GEH == null:
		return
	var gruppe := {}
	for e in GEH.modell7().get("teile", []):
		gruppe["geh_" + str(e.get("id", ""))] = str(e.get("gruppe", "base"))
	var fest := Node3D.new()                               # stays with the mast
	fest.transform = kopf.transform * (_neig.get_parent() as Node3D).transform * _neig.transform
	halter.add_child(fest)
	var dreht := Node3D.new()                              # turns, does not tilt
	dreht.transform = _neig.transform
	_neig.get_parent().add_child(dreht)
	for mi in _neig.get_children():
		var g: String = gruppe.get(str(mi.name), "tilt")
		if g != "tilt":
			_neig.remove_child(mi)
			(fest if g == "base" else dreht).add_child(mi)


func richten(s: float, n: float) -> void:
	schwenk = clampf(s, -170.0, 170.0)
	neige = clampf(n, NEIGE[0], NEIGE[1])
	if kopf == null or not is_instance_valid(kopf):
		return
	kopf.rotation.y = deg_to_rad(schwenk)
	var a := deg_to_rad(neige)
	_neig.rotation.x = a                                   # (its front is −Z: + = up)
	kamera.position = Vector3(0, _neig.position.y, 0) + Basis(Vector3.BACK, a) * Vector3(0.07, _kam_h, 0)
	kamera.rotation = Vector3(a, -PI * 0.5, 0)


func kamera_waehlen() -> void:
	"""robot_cam des Wagens: der Kopf am Mast oder wie immer der Blick der Figur"""
	w.robot_cam = kamera if stufe > 0 and bild_an else (_cam_alt if is_instance_valid(_cam_alt) else null)


func watt() -> float:
	return P_KOPF if stufe > 0 and w.soc > 0.0 else 0.0


# ---- eigenes kleines Bild (nur wo es die Roboter-Kamera des Labors nicht gibt) ---------------------------------------------------
func bild(zeigt: Control) -> Texture2D:
	"""das Kamerabild als Textur; zeigt = das Bildfeld, in dem es steht (nur solange es sichtbar ist, wird gerechnet). null: kein Mast, Lite"""
	if Quality.lite() or stufe == 0 or not bild_an or not w.is_inside_tree():
		bild_weg()
		return null
	_vp_zeigt = zeigt
	if _vp == null or not is_instance_valid(_vp):
		_vp = SubViewport.new()
		_vp.size = Vector2i(320, 180)
		_vp.world_3d = w.get_world_3d()
		_vp.positional_shadow_atlas_size = 0
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		_vp_cam = Camera3D.new()
		_vp_cam.fov = 62.0
		_vp_cam.near = 0.02
		_vp_cam.current = true
		_vp.add_child(_vp_cam)
		w.add_child(_vp)
		_vp_t = 0.0
		_vp_folgt = null
	return _vp.get_texture()


func bild_weg() -> void:
	if _vp != null and is_instance_valid(_vp):
		_vp.queue_free()
	_vp = null


func schritt(dt: float) -> void:
	if _vp == null:
		return
	if not is_instance_valid(_vp):                         # (the wagon was built again)
		_vp = null
		return
	if stufe == 0 or not bild_an or Quality.lite():
		bild_weg()
		return
	_vp_t -= dt
	if _vp_t <= 0.0 and is_instance_valid(kamera) and is_instance_valid(_vp_zeigt) and _vp_zeigt.is_visible_in_tree():
		_vp_t = BILD_S
		if not is_instance_valid(_vp_folgt) or _vp_folgt.get_parent() != kamera:      # (new mast, new head)
			_vp_folgt = RemoteTransform3D.new()
			_vp_folgt.update_scale = false
			kamera.add_child(_vp_folgt)
			_vp_folgt.remote_path = _vp_folgt.get_path_to(_vp_cam)
		var vc: Camera3D = w.get_viewport().get_camera_3d()                           # (as the view: its sky, no helper marks, no thermal layer)
		if vc != null and vc != _vp_cam:
			_vp_cam.environment = vc.environment
			_vp_cam.attributes = vc.attributes
			_vp_cam.cull_mask = vc.cull_mask
			_vp_cam.far = vc.far
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func info() -> Dictionary:
	return {"stufe": stufe, "hoehe": STUFEN[stufe], "bild": bild_an and stufe > 0, "schwenk": schwenk, "neige": neige, "watt": watt()}
