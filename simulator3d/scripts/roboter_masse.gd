extends RefCounted
## Roboter-Labor, Grösse 2× und 4× (Nr. sim-67, 29.12.2026): der Stellvertreter des Modells für die Steuerungen (Bewegung,
## Gang-KI, Kamera-Arm, Klettern, «Körper verschieben»). Ein g-mal so grosser Roboter ist überall g-mal so lang, g³-mal so schwer,
## seine Antriebe sind g⁴-mal so stark und alles dauert √g-mal so lange (Froude-Ähnlichkeit) - dann fällt und läuft er genau so
## wie der kleine, nur grösser, und legt pro Sekunde √g-mal so viel Weg zurück. Darum rechnen die Steuerungen weiter in den
## Massen des kleinen Roboters: dieser Stellvertreter teilt jede Länge und Lage durch g, ihre Zeit läuft mit dt · zeit().
## Bei 1× gibt es ihn nicht (bew.m ist das Modell selbst): dort ist alles wie vorher.

const LAYER_GELAENDE := 1

var w                                  # the real model (world, real size)
var FUSS_KP: float:
	get: return w.FUSS_KP
var FUSS_KP_WEICH: float:
	get: return w.FUSS_KP_WEICH


func _init(modell) -> void:
	w = modell


func ein(p: Vector3) -> Vector3:
	return p / float(w.g)


func ein_xf(x: Transform3D) -> Transform3D:
	return Transform3D(x.basis, x.origin / float(w.g))


# ---- gleich wie im Modell (Winkel, Kennungen, Zustände) --------------------------------------------------------------------
var bp: Dictionary:
	get: return w.bp
var p: Dictionary:
	get: return w.p
var bodies: Array:
	get: return w.bodies
var servos: Array:
	get: return w.servos
var seg_body: Array:
	get: return w.seg_body
var fuss: Dictionary:
	get: return w.fuss
var arm_bi: Array:
	get: return w.arm_bi
var robot_cam:
	get: return w.robot_cam
var latch: Dictionary:
	get: return w.latch
var latch_wanted: bool:
	get: return w.latch_wanted
	set(v): w.latch_wanted = v
var built_ok: bool:
	get: return w.built_ok
var total_current: float:
	get: return w.total_current
var FARBE: Dictionary:
	get: return w.FARBE
var root_xf: Transform3D:
	get: return ein_xf(w.root_xf)
	set(v): w.root_xf = Transform3D(v.basis, v.origin * float(w.g))


var stoss: float:
	get: return w.stoss
	set(v): w.stoss = v
var stoss_kraft: float:
	get: return w.stoss_kraft
	set(v): w.stoss_kraft = v
var power: bool:
	get: return w.power
var POWER_FARBE: Color:
	get: return w.POWER_FARBE


func n() -> int:
	return w.n()

func ring_ok() -> bool:
	return w.ring_ok()

func targets() -> Dictionary:
	return w.targets()

func set_target(id: String, deg: float) -> void:
	w.set_target(id, deg)

func servo_index(id: String) -> int:
	return w.servo_index(id)

func overloaded() -> Array:
	return w.overloaded()

func ground_contacts() -> int:
	return w.ground_contacts()

func foot_contact(i: int, s: int) -> bool:
	return w.foot_contact(i, s)

func unlock() -> void:
	w.unlock()

func place(snap: bool) -> void:
	w.place(snap)

func dauerlast() -> float:
	return w.dauerlast()

func is_inside_tree() -> bool:
	return w.is_inside_tree()


# ---- Längen und Lagen: durch g -----------------------------------------------------------------------------------------------
func u(k: String) -> float:
	return float(w.u(k)) / float(w.g)

func pitch_len() -> float:
	return float(w.pitch_len()) / float(w.g)

func leg_x(i: int) -> float:
	return float(w.leg_x(i)) / float(w.g)

func hip(i: int, s: int) -> Vector3:
	return ein(w.hip(i, s))

func segment_xf(i: int) -> Transform3D:
	return ein_xf(w.segment_xf(i))

func frame_of(bi: int) -> Transform3D:
	return ein_xf(w.frame_of(bi))

func body_xf() -> Transform3D:
	return ein_xf(w.body_xf())

func foot_world(i: int, s: int) -> Vector3:
	return ein(w.foot_world(i, s))

func knoechel(i: int, s: int) -> Vector3:
	return ein(w.knoechel(i, s))

func com() -> Vector3:
	return ein(w.com())

func contact_points(kinds := []) -> Array:
	return (w.contact_points(kinds) as Array).map(func(q): return ein(q))

func form_punkte(bi: int) -> Array:
	return (w.form_punkte(bi) as Array).map(func(q): return ein(q))

func legs() -> Array:
	var out: Array = w.legs()
	for e in out:
		e["hip"] = ein(e["hip"])
	return out

func fk(angles: Dictionary, base := Transform3D(), use_base := false) -> Array:
	var b := Transform3D(base.basis, base.origin * float(w.g))
	return (w.fk(angles, b, use_base) as Array).map(func(x): return ein_xf(x))

func torso_tempo() -> Vector3:                         # m/s: Weg durch g, Zeit durch √g
	return (w.torso_tempo() as Vector3) / sqrt(float(w.g))

func torso_drehung() -> Vector3:                       # rad/s
	return (w.torso_drehung() as Vector3) * sqrt(float(w.g))

func strahl(von: Vector3, bis: Vector3) -> Dictionary:
	var h: Dictionary = w.strahl(von * float(w.g), bis * float(w.g))
	if not h.is_empty():
		h["position"] = ein(h["position"])
	return h


func _leuchten() -> void:
	w._leuchten()
