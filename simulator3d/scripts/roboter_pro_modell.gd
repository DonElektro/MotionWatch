extends "res://scripts/roboter_klassisch_modell.gd"
## Roboter-Labor «Vierbeiner Pro» (Besitzer 23.12.2026, 21:18): ein eigener, grösserer Laufroboter; der «Vierbeiner» (k4) bleibt.
## Masse der freigegebenen Skizze (alle Werte in Metern, «massstab» ist hier immer 1): Körper 64 × 22 × 12 cm, Hüften ± 24.5 cm,
## Oberschenkel 24 cm, Unterschenkel 21 cm, im Stand rund 48 cm hoch, runde Fussplatte Ø 8 cm mit Gummi, vorne in der Mitte der
## Stirnseite ein Kamera-Arm 2 × 15 cm, oben im Körper eine Mulde für ihn.
##
## 27 Antriebe. Je Bein 6 (i = Beinpaar 0 vorne / 1 hinten, l / r):
##   hp0l  Hüfte hoch / runter   + = das Bein spreizt nach aussen (Achse längs, im Körper)
##   hy0l  Hüfte vor / zurück    + = das Bein schwingt nach vorne (Achse quer); dreht frei an der Körperseite vorbei
##   kn0l  Knie                  0 = gestreckt, + = Unterschenkel nach vorne (Knie zeigt nach hinten), − = nach hinten;
##                               KEIN Anschlag bei 0: es knickt nach beiden Seiten durch, ± 180°
##   fk0l / fn0l / fd0l  Fuss kippen / seitlich neigen / drehen
## Kamera-Arm 3: ay schwenken, ah heben (0 = nach vorne, 90 = hoch, 180 = nach hinten in die Mulde), ak knicken.
##
## Antriebe wie echte: Hüfte und Knie = Getriebemotoren der Grösse «9 N·m Spitze, 3 N·m dauernd, 368 g, 24 V, 22.7 A Spitze»
## (Datenblatt CubeMars AK60-6 V1.1, gelesen 23.12.2026), Füsse und Arm = kräftige Servos (3.4 N·m, rund 60 g, Annahme).
## Gewicht: Rumpf 2.55 kg (4 Motoren 1.47, Akku 0.45, Rahmen und Elektronik 0.63), je Bein 1.26 kg (Hüfte 0.42 mit Motor,
## Oberschenkel 0.50 mit Knie-Motor nahe der Hüfte, Unterschenkel 0.22 mit 2 Fuss-Servos, Fuss 0.12), Arm 0.32 → 7.9 kg.
##
## Physik wie beim Segment-Roboter (Scharniere mit begrenztem Motor). Ausnahme Fuss: die drei Achsen kreuzen sich im Knöchel, darum
## EIN Kugelgelenk (PinJoint3D) und ein Lageregler, der je Achse höchstens das Servo-Moment aufbringt (Gegenmoment am Unterschenkel).
## Kleine Zwischenteile mit 100 g unter 8 kg wären im Löser weich.

const START_P := {
	"beine": 4, "massstab": 1.0,
	"koerper_laenge": 0.64, "halbe_breite": 0.11, "halbe_hoehe": 0.06, "huefte_x": 0.245, "huefte_z": 0.10, "huefte_versatz": 0.075,
	"oberschenkel": 0.24, "unterschenkel": 0.21, "fuss_radius": 0.04, "fuss_hoehe": 0.03, "arm_laenge": 0.15,
	"masse_koerper": 2.55, "masse_huefte": 0.42, "masse_ober": 0.50, "masse_unter": 0.22, "masse_fuss": 0.12, "masse_arm": 0.32,
	"moment_huefte": 9.0, "moment_knie": 9.0, "moment_fuss": 3.4, "moment_arm": 3.4, "moment_dauer": 3.0,
	"tempo_servo": 400.0, "reibung": 1.0, "strom_spitze": 22.7, "strom_spitze_klein": 3.0, "strom_ruhe": 0.05,
	"strom_stall": 22.7, "mast_hoehe": 0.1, "moment_bein": 9.0, "moment_koerper": 9.0, "masse_bein": 1.26,      # (nur für geerbte Anzeigen)
	"halbe_breite_spitze": 0.05, "laenge_mittelteil": 0.64, "abstand_gelenk": 0.02,
}
const GRENZEN_P := {
	"koerper_laenge": [0.56, 0.80], "halbe_breite": [0.09, 0.16], "oberschenkel": [0.18, 0.30], "unterschenkel": [0.15, 0.27],
	"masse_koerper": [1.0, 6.0], "masse_huefte": [0.1, 1.0], "masse_ober": [0.1, 1.2], "masse_unter": [0.05, 0.6], "masse_fuss": [0.05, 0.4],
	"masse_arm": [0.1, 0.8], "moment_huefte": [1.0, 25.0], "moment_knie": [1.0, 25.0], "moment_fuss": [0.3, 10.0], "moment_arm": [0.3, 10.0],
	"moment_dauer": [0.5, 10.0], "tempo_servo": [60.0, 1200.0], "reibung": [0.05, 1.5],
}
const FORM_P := [["koerper_laenge", "Körperlänge", "m", 0.01], ["halbe_breite", "Halbe Breite", "m", 0.005], ["oberschenkel", "Oberschenkel", "m", 0.005], ["unterschenkel", "Unterschenkel", "m", 0.005],
	["masse_koerper", "Masse des Körpers", "kg", 0.05], ["masse_huefte", "Masse je Hüfte", "kg", 0.01], ["masse_ober", "Masse je Oberschenkel", "kg", 0.01],
	["masse_unter", "Masse je Unterschenkel", "kg", 0.01], ["masse_fuss", "Masse je Fuss", "kg", 0.01], ["masse_arm", "Masse des Kamera-Arms", "kg", 0.01]]
const PHYSIK_P := [["moment_huefte", "Moment Hüfte (Spitze)", "N·m", 0.5], ["moment_knie", "Moment Knie (Spitze)", "N·m", 0.5],
	["moment_dauer", "Dauermoment Hüfte und Knie", "N·m", 0.5], ["moment_fuss", "Moment Fuss", "N·m", 0.1], ["moment_arm", "Moment Kamera-Arm", "N·m", 0.1],
	["tempo_servo", "Tempo der Antriebe", "°/s", 10.0], ["reibung", "Reibung am Boden", "", 0.05]]
const SOHLE_TIEF := 0.0095             # m: Godot lets bodies sink 1 cm into each other (contact_max_allowed_penetration) - so the
                                       # visible sole stands ON the ground and not in it
const ARMATUR_P := {"huefte": 6.0e-3, "ober": 8.0e-3, "unter": 6.0e-3, "fuss": 2.0e-3, "arm0": 2.0e-3, "arm1": 2.0e-3, "arm2": 1.5e-3}
const K_PRO := 22.0                    # 1/s: Lageregler der Scharniere (dazu Vorsteuerung mit dem Soll-Tempo)
const AKKU_V := 24.0
const FUSS_KP := 14.0                  # N·m/rad  Fuss hält seine Lage
const FUSS_KP_WEICH := 0.8             # N·m/rad  Fuss legt sich an
const FUSS_KD := 0.10                  # N·m·s/rad
const FUSS_LIM := [100.0, 50.0, 80.0]  # ° kippen, neigen, drehen
const ARM_VERSATZ := 0.032             # der Ellbogen sitzt neben der Achse des Oberarms: gefaltet liegen beide Teile übereinander
const MULDE_T := 0.08                  # Tiefe der Mulde (von der Oberseite)
const MULDE_B := 0.035                 # halbe Breite
const MULDE_L := 0.20
const FARBE_P := {"koerper": Color("#6d7466"), "platte": Color("#3a3f38"), "kante": Color("#d8842f"), "bein": Color("#565b52"), "motor": Color("#2f3230"),
		"gummi": Color("#1c1c1c"), "arm": Color("#4a4f49"), "linse": Color("#378add")}

var pro := true
var fuss := {}                         # leg id «0l» -> {bi (body), ui (unter), si [3 servos], art: "welt" | "hand", soll: Basis, kp, tau: Vector3}
var arm_bi := []                       # bodies of the arm: turret, upper arm, forearm
var licht: SpotLight3D = null
var licht_an := false
var dauerlast_mittel := 0.0            # mean load of the most loaded big motor against its torque for continuous work (over ~ 10 s)
var _q2 := {}                          # servo -> mean of the squared torque
var _imp := []                         # momentum of all bodies one step ago (_momente)


func _init() -> void:
	p = START_P.duplicate()
	bp = p.duplicate()


func setze_beine(_beine: int) -> void:
	p = START_P.duplicate()
	bp = p.duplicate()


func grenzen() -> Dictionary:
	return GRENZEN_P


func set_param(k: String, v) -> void:
	if p.has(k) and GRENZEN_P.has(k):
		p[k] = clampf(float(v), float(GRENZEN_P[k][0]), float(GRENZEN_P[k][1]))
		if k == "halbe_breite":                             # the hips sit 1 cm inside the edge
			p["huefte_z"] = float(p[k]) - 0.01


func n() -> int:
	return 2


func leg_x(i: int) -> float:
	var x := u("huefte_x") + (u("koerper_laenge") - 0.64 * g) * 0.5
	return x if i == 0 else -x


func pitch_len() -> float:
	return leg_x(0) * 2.0


func actuator_count() -> int:
	return 27


func hip(i: int, s: int) -> Vector3:
	"""the crossing point the leg swings about, in the body frame (axis «hoch / runter»)"""
	return Vector3(leg_x(i), 0.0, s * u("huefte_z"))


# ---- Aufbau --------------------------------------------------------------------------------------------------------------
func clear() -> void:
	super.clear()
	fuss = {}
	arm_bi = []
	licht = null
	_imp = []


func build(at: Transform3D, angles := {}) -> void:
	clear()
	bp = p.duplicate()
	root_xf = at
	_mat_red = StandardMaterial3D.new()
	_mat_red.albedo_color = FARBE["rot"]
	_mat_red.emission_enabled = true
	_mat_red.emission = Color(0.6, 0.0, 0.0)
	var kb := _torso(float(bp["masse_koerper"]))
	seg_body = [kb, kb]
	var lf := u("oberschenkel")
	var lt := u("unterschenkel")
	for i in range(2):
		for s in [-1, 1]:
			var hb := _teil("huefte", i, s, float(bp["masse_huefte"]), Vector3(0, 0, s * u("huefte_versatz") * 0.5))
			_servo("hp", i, s, kb, hb, Vector3.RIGHT, -s, hip(i, s), Vector3.ZERO, -115, 115, "moment_huefte")
			var fb := _teil("ober", i, s, float(bp["masse_ober"]), Vector3(0, -lf * 0.22, 0))
			_servo("hy", i, s, hb, fb, Vector3.BACK, 1, Vector3(0, 0, s * u("huefte_versatz")), Vector3.ZERO, -270, 270, "moment_huefte")
			var tb := _teil("unter", i, s, float(bp["masse_unter"]), Vector3(0, -lt * 0.6, 0))
			_servo("kn", i, s, fb, tb, Vector3.BACK, 1, Vector3(0, -lf, 0), Vector3.ZERO, -180, 180, "moment_knie")
			var pb := _teil("fuss", i, s, float(bp["masse_fuss"]), Vector3(0, -0.018, 0))
			var sis := []
			for a in [["fk", Vector3.BACK, 0], ["fn", Vector3.RIGHT, 1], ["fd", Vector3.UP, 2]]:
				var si := _servo(a[0], i, s, tb, pb, a[1], 1, Vector3(0, -lt, 0), Vector3.ZERO, -float(FUSS_LIM[a[2]]), float(FUSS_LIM[a[2]]), "moment_fuss")
				fk_order.erase(si)                         # (one ball joint for the three: _make_ball, fk)
				sis.append(si)
			fuss["%d%s" % [i, "l" if s < 0 else "r"]] = {"bi": pb, "ui": tb, "si": sis, "art": "welt", "soll": Basis(), "kp": FUSS_KP, "tau": Vector3.ZERO}
	var ma := float(bp["masse_arm"])
	var al := u("arm_laenge")
	var a0 := _teil("arm0", 0, 0, ma * 0.25, Vector3.ZERO)
	_servo("ay", 0, 0, kb, a0, Vector3.UP, 1, Vector3(u("koerper_laenge") * 0.5 + 0.005, 0, 0), Vector3.ZERO, -200, 200, "moment_arm")
	var a1 := _teil("arm1", 0, 0, ma * 0.35, Vector3(al * 0.5, -ARM_VERSATZ * 0.4, 0))
	_servo("ah", 0, 0, a0, a1, Vector3.BACK, 1, Vector3.ZERO, Vector3.ZERO, -140, 200, "moment_arm")
	var a2 := _teil("arm2", 0, 0, ma * 0.40, Vector3(al * 0.6, 0, 0))
	_servo("ak", 0, 0, a1, a2, Vector3.BACK, 1, Vector3(al, -ARM_VERSATZ, 0), Vector3.ZERO, -185, 185, "moment_arm")
	arm_bi = [a0, a1, a2]
	_vergroessern()
	total_mass = 0.0
	for b in bodies:
		total_mass += (b["rb"] as RigidBody3D).mass
	var zero := fk({})
	for bi in range(bodies.size()):
		(bodies[bi]["rb"] as RigidBody3D).global_transform = zero[bi] * bodies[bi]["off"]
	for si in fk_order:
		_make_joint(si, zero)
	for k in fuss:
		_make_ball(fuss[k], zero)
	_make_excl()
	for k in angles:
		set_target(str(k), float(angles[k]))
	place(true)
	_gelenke_sammeln([FARBE_P["motor"]])
	built_ok = true


static func servo_id(kind: String, seg: int, side: int) -> String:
	if kind in ["ay", "ah", "ak"]:
		return kind
	return "%s%d%s" % [kind, seg, "l" if side < 0 else "r"]


func _servo(kind: String, seg: int, side: int, parent: int, child: int, axis: Vector3, k: int, pivot: Vector3, post: Vector3,
		lo: float, hi: float, moment_key: String) -> int:
	var si := super._servo(kind, seg, side, parent, child, axis, k, pivot, post, lo, hi, moment_key)
	servos[si]["id"] = servo_id(kind, seg, side)
	return si


func _koerper_rb(nm: String, mass: float, kontakte: int) -> RigidBody3D:
	var rb := RigidBody3D.new()
	rb.mass = maxf(0.01, mass)
	rb.collision_layer = LAYER_ROBOTER
	rb.collision_mask = LAYER_GELAENDE
	rb.contact_monitor = true
	rb.max_contacts_reported = kontakte
	rb.can_sleep = false
	rb.angular_damp = 0.3
	rb.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	var pm := PhysicsMaterial.new()
	pm.friction = float(p["reibung"])
	rb.physics_material_override = pm
	rb.name = nm
	add_child(rb)
	return rb


func _quader(rb: Node3D, g: Vector3, o: Vector3, col: Color, b := Basis()) -> MeshInstance3D:
	var bm := BoxMesh.new()
	bm.size = g
	return _mesh(rb, bm, Transform3D(b, o), col)


func _rolle(rb: Node3D, r: float, h: float, o: Vector3, achse: Vector3, col: Color) -> MeshInstance3D:
	"""a round part (motor, foot plate) along an axis"""
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	cm.radial_segments = 24
	var b := Basis()
	if achse == Vector3.BACK:
		b = Basis(Vector3.RIGHT, PI * 0.5)
	elif achse == Vector3.RIGHT:
		b = Basis(Vector3.BACK, PI * 0.5)
	return _mesh(rb, cm, Transform3D(b, o), col)


func _torso(mass: float) -> int:
	"""the body: a lower deck and, beside the trough of the arm, two rails and a rear part up to the top"""
	var rb := _koerper_rb("koerper_0_1", mass, 12)
	rb.center_of_mass = Vector3(-0.01, 0, 0)               # (the battery sits a little behind the middle: the arm in front)
	var L := u("koerper_laenge")
	var w := u("halbe_breite")
	var h := u("halbe_hoehe")
	var y1 := h - MULDE_T                                   # floor of the trough
	var mis := []
	var cs0: CollisionShape3D = null
	var teile := [[Vector3(L, y1 + h, 2 * w), Vector3(0, (y1 - h) * 0.5, 0)],
			[Vector3(L - MULDE_L, MULDE_T, 2 * w), Vector3(-MULDE_L * 0.5, h - MULDE_T * 0.5, 0)],
			[Vector3(MULDE_L, MULDE_T, w - MULDE_B), Vector3((L - MULDE_L) * 0.5, h - MULDE_T * 0.5, (w + MULDE_B) * 0.5)],
			[Vector3(MULDE_L, MULDE_T, w - MULDE_B), Vector3((L - MULDE_L) * 0.5, h - MULDE_T * 0.5, -(w + MULDE_B) * 0.5)]]
	for t in teile:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = t[0]
		cs.shape = sh
		cs.position = t[1]
		rb.add_child(cs)
		if cs0 == null:
			cs0 = cs
		mis.append(_quader(rb, t[0], t[1], FARBE_P["koerper"]))
	# looks: skid rails on the edges (top and bottom - it also walks on its back), dark top strip like in the sketch, bolts
	for sz in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			_quader(rb, Vector3(L * 0.94, 0.012, 0.016), Vector3(0, sy * (h + 0.001), sz * (w - 0.006)), FARBE_P["kante"] if sy > 0 else FARBE_P["platte"])
		_quader(rb, Vector3(L * 0.45, h * 0.9, 0.006), Vector3(0, 0, sz * (w + 0.002)), FARBE_P["platte"])
	_quader(rb, Vector3(L - MULDE_L - 0.05, 0.004, w * 1.3), Vector3(-MULDE_L * 0.5, h + 0.002, 0), FARBE_P["platte"])
	for i in range(2):
		for s in [-1, 1]:                                   # the hip motors («hoch / runter») in the corners
			_rolle(rb, 0.042, 0.05, Vector3(leg_x(i) + (0.045 if i == 0 else -0.045), 0, s * u("huefte_z")), Vector3.RIGHT, FARBE_P["motor"])
	rb.inertia = Vector3(mass * (4 * h * h + 4 * w * w) / 12.0, mass * (L * L + 4 * w * w) / 12.0, mass * (L * L + 4 * h * h) / 12.0) + Vector3.ONE * 1.0e-3
	bodies.append({"rb": rb, "kind": "seg", "seg": 0, "side": 0, "off": Transform3D(), "mis": mis, "col": FARBE_P["koerper"], "cs": cs0})
	return bodies.size() - 1


func _teil(kind: String, i: int, s: int, mass: float, com_: Vector3) -> int:
	"""one part of a leg or of the arm; its frame sits in the joint that carries it (zero pose: the leg hangs down)"""
	var rb := _koerper_rb("%s_%d_%d" % [kind, i, s + 1], mass, 8 if kind == "fuss" else 4)
	rb.center_of_mass = com_
	var cs := CollisionShape3D.new()
	var mis := []
	var col: Color = FARBE_P["bein"]
	var lf := u("oberschenkel")
	var lt := u("unterschenkel")
	var al := u("arm_laenge")
	var I := Vector3.ONE * 1.0e-4
	match kind:
		"huefte":
			var sh := SphereShape3D.new()
			sh.radius = 0.035
			cs.shape = sh
			var v := u("huefte_versatz")
			mis.append(_rolle(rb, 0.04, 0.046, Vector3(0, 0, s * (v - 0.045)), Vector3.BACK, FARBE_P["motor"]))
			_quader(rb, Vector3(0.05, 0.05, 0.03), Vector3(0, 0, 0), FARBE_P["bein"])
			I = Vector3.ONE * mass * 0.04 * 0.04 * 0.5
		"ober", "unter":
			var lg := lf if kind == "ober" else lt
			var r := 0.026 if kind == "ober" else 0.019
			var sh := CapsuleShape3D.new()
			sh.radius = r
			sh.height = lg if kind == "ober" else lg - 0.02
			cs.shape = sh
			cs.position = Vector3(0, -sh.height * 0.5, 0)
			if kind == "ober":
				mis.append(_quader(rb, Vector3(0.050, lg, 0.030), Vector3(0, -lg * 0.5, 0), col))
				mis.append(_rolle(rb, 0.031, 0.040, Vector3(0, -lg, 0), Vector3.BACK, FARBE_P["kante"]))      # knee (index 1: coloured by its load)
				_rolle(rb, 0.043, 0.036, Vector3.ZERO, Vector3.BACK, FARBE_P["motor"])
				_quader(rb, Vector3(0.010, lg * 0.62, 0.036), Vector3(0.028, -lg * 0.52, 0), FARBE_P["platte"])
				_quader(rb, Vector3(0.010, lg * 0.62, 0.036), Vector3(-0.028, -lg * 0.52, 0), FARBE_P["platte"])
			else:
				mis.append(_quader(rb, Vector3(0.034, lg - 0.02, 0.024), Vector3(0, -lg * 0.5, 0), col))
				_quader(rb, Vector3(0.008, lg * 0.55, 0.030), Vector3(0.020, -lg * 0.48, 0), FARBE_P["kante"])  # shin guards, both sides
				_quader(rb, Vector3(0.008, lg * 0.55, 0.030), Vector3(-0.020, -lg * 0.48, 0), FARBE_P["kante"])
				_quader(rb, Vector3(0.030, 0.030, 0.034), Vector3(0, -lg + 0.02, 0), FARBE_P["motor"])
			var ia := mass * lg * lg / 12.0
			I = Vector3(ia, mass * r * r, ia)
		"fuss":
			var fr := u("fuss_radius")
			var fh := u("fuss_hoehe")
			var ft := fh + SOHLE_TIEF                       # (the collision shape reaches that much deeper, see SOHLE_TIEF)
			var pts := PackedVector3Array()
			for k in range(12):
				var d := Vector2.from_angle(TAU * k / 12.0)
				pts.append(Vector3(d.x * fr * 0.92, -ft, d.y * fr * 0.92))
				pts.append(Vector3(d.x * fr, -ft + 0.005, d.y * fr))
				pts.append(Vector3(d.x * fr, -fh + 0.014, d.y * fr))
			var sh := ConvexPolygonShape3D.new()
			sh.points = pts
			cs.shape = sh
			mis.append(_rolle(rb, fr, 0.009, Vector3(0, -fh + 0.0045, 0), Vector3.UP, FARBE_P["gummi"]))
			_rolle(rb, fr * 0.9, 0.007, Vector3(0, -fh + 0.0125, 0), Vector3.UP, FARBE_P["kante"])
			var km := SphereMesh.new()
			km.radius = 0.016
			km.height = 0.032
			_mesh(rb, km, Transform3D(), FARBE_P["motor"])
			col = FARBE_P["gummi"]
			I = Vector3.ONE * mass * fr * fr * 0.4
		"arm0":
			var sh := SphereShape3D.new()
			sh.radius = 0.018
			cs.shape = sh
			mis.append(_rolle(rb, 0.020, 0.044, Vector3.ZERO, Vector3.UP, FARBE_P["motor"]))
		"arm1", "arm2":
			var sh := CapsuleShape3D.new()
			sh.radius = 0.012 if kind == "arm1" else 0.016
			sh.height = al
			cs.shape = sh
			cs.transform = Transform3D(Basis(Vector3.BACK, PI * 0.5), Vector3(al * 0.5, 0, 0))
			col = FARBE_P["arm"]
			mis.append(_quader(rb, Vector3(al, 0.018, 0.020), Vector3(al * 0.5, 0, 0), col))
			if kind == "arm1":
				_quader(rb, Vector3(0.022, ARM_VERSATZ + 0.018, 0.024), Vector3(al, -ARM_VERSATZ * 0.5, 0), FARBE_P["motor"])
			else:
				_kamera(rb, al)
			I = Vector3(mass * 1.0e-4, mass * al * al / 12.0, mass * al * al / 12.0)
	rb.add_child(cs)
	rb.inertia = I + Vector3.ONE * float(ARMATUR_P.get(kind, 0.0))
	bodies.append({"rb": rb, "kind": kind, "seg": i, "side": s, "off": Transform3D(), "mis": mis, "col": col, "cs": cs})
	return bodies.size() - 1


func _kamera(rb: RigidBody3D, al: float) -> void:
	"""the camera head at the end of the forearm: it looks along the forearm; a light beside the lens"""
	_quader(rb, Vector3(0.046, 0.036, 0.044), Vector3(al - 0.01, 0, 0), FARBE_P["motor"])
	_rolle(rb, 0.012, 0.012, Vector3(al + 0.015, 0.002, -0.008), Vector3.RIGHT, FARBE_P["linse"])
	var lm := _rolle(rb, 0.006, 0.010, Vector3(al + 0.014, 0.002, 0.012), Vector3.RIGHT, Color("#fff4d0"))
	lm.name = "lampe"
	robot_cam = Node3D.new()
	robot_cam.name = "roboterkamera"
	robot_cam.position = Vector3(al + 0.022, 0.002, 0)
	robot_cam.rotation = Vector3(0, -PI * 0.5, 0)
	rb.add_child(robot_cam)
	licht = SpotLight3D.new()
	licht.name = "kameralicht"
	licht.position = Vector3(al + 0.024, 0.002, 0.012)
	licht.rotation = Vector3(0, -PI * 0.5, 0)
	licht.spot_range = 9.0
	licht.spot_angle = 32.0
	licht.light_energy = 3.0
	licht.visible = licht_an
	rb.add_child(licht)


func set_licht(on: bool) -> void:
	licht_an = on
	if licht != null and is_instance_valid(licht):
		licht.visible = on


func _vergroessern() -> void:
	super._vergroessern()
	if g == 1.0:
		return
	if licht != null:
		licht.spot_range *= g
	for k in fuss:                                          # bodies always sink in 1 cm (SOHLE_TIEF), however big they are
		var sh: ConvexPolygonShape3D = (bodies[fuss[k]["bi"]]["cs"] as CollisionShape3D).shape
		var pts := PackedVector3Array()
		for q in sh.points:
			pts.append(q + Vector3(0, SOHLE_TIEF * (g - 1.0), 0) if q.y < -u("fuss_hoehe") else q)
		sh.points = pts


func _make_ball(f: Dictionary, fr: Array) -> void:
	var j := PinJoint3D.new()
	j.transform = Transform3D(Basis(), (fr[f["ui"]] as Transform3D) * Vector3(0, -u("unterschenkel"), 0))
	add_child(j)
	j.node_a = (bodies[f["ui"]]["rb"] as Node).get_path()
	j.node_b = (bodies[f["bi"]]["rb"] as Node).get_path()
	for sv in servos:                                       # the foot hangs behind every servo that carries this lower leg
		if (sv["distal"] as Array).has(f["ui"]):
			sv["distal"].append(f["bi"])
	for si in f["si"]:
		servos[si]["distal"] = [f["bi"]]


func _make_excl() -> void:
	super._make_excl()
	for k in fuss:                                          # foot – lower leg – thigh touch by design
		var a: int = fuss[k]["bi"]
		var b: int = fuss[k]["ui"]
		_excl[a].append((bodies[b]["rb"] as RigidBody3D).get_rid())
		_excl[b].append((bodies[a]["rb"] as RigidBody3D).get_rid())
		for si in fk_order:
			if servos[si]["child"] == b:
				_excl[a].append((bodies[servos[si]["parent"]]["rb"] as RigidBody3D).get_rid())
				_excl[servos[si]["parent"]].append((bodies[a]["rb"] as RigidBody3D).get_rid())
	for a in arm_bi:                                        # the arm lies in the trough of the body
		for b in arm_bi + [seg_body[0]]:
			_excl[a].append((bodies[b]["rb"] as RigidBody3D).get_rid())
			_excl[b].append((bodies[a]["rb"] as RigidBody3D).get_rid())


static func fuss_basis(kippen: float, neigen: float, drehen: float) -> Basis:
	"""foot against the lower leg: tip (Z), lean (X), turn (Y), degrees"""
	return Basis(Vector3.BACK, deg_to_rad(kippen)) * Basis(Vector3.RIGHT, deg_to_rad(neigen)) * Basis(Vector3.UP, deg_to_rad(drehen))


static func fuss_winkel(b: Basis) -> Vector3:
	"""the other way round: [tip, lean, turn] in degrees (Euler order Z X Y)"""
	var e := b.orthonormalized().get_euler(EULER_ORDER_ZXY)
	return Vector3(rad_to_deg(e.z), rad_to_deg(e.x), rad_to_deg(e.y))


func fk(angles: Dictionary, base := Transform3D(), use_base := false) -> Array:
	var fr := super.fk(angles, base, use_base)
	for k in fuss:
		var f: Dictionary = fuss[k]
		fr[f["bi"]] = (fr[f["ui"]] as Transform3D) * Transform3D(fuss_basis(float(angles.get("fk" + k, 0.0)), float(angles.get("fn" + k, 0.0)),
				float(angles.get("fd" + k, 0.0))), Vector3(0, -u("unterschenkel"), 0))
	return fr


func _low_points(bi: int) -> Array:
	var b: Dictionary = bodies[bi]
	match b["kind"]:
		"fuss":
			var out := []
			for k in range(8):
				var d := Vector2.from_angle(TAU * k / 8.0) * u("fuss_radius")
				out.append(Vector3(d.x, -u("fuss_hoehe"), d.y))
			return out
		"unter":
			return [Vector3(0, 0, 0)]
		"ober":
			return [Vector3(0, -0.026 * g, 0), Vector3(0, -u("oberschenkel") - 0.026 * g, 0), Vector3(0, -u("oberschenkel") + 0.026 * g, 0)]
		"arm1", "arm2":
			return [Vector3.ZERO, Vector3(u("arm_laenge"), 0, 0)]
		"seg":
			return super._low_points(bi)
	return [Vector3.ZERO]


# ---- Physik-Schritt --------------------------------------------------------------------------------------------------------
func read_angles() -> void:
	super.read_angles()
	for k in fuss:
		var f: Dictionary = fuss[k]
		var rel := frame_of(f["ui"]).basis.orthonormalized().inverse() * frame_of(f["bi"]).basis.orthonormalized()
		var w := fuss_winkel(rel)
		servos[f["si"][0]]["angle"] = w.x
		servos[f["si"][1]]["angle"] = w.y
		servos[f["si"][2]]["angle"] = w.z


func step(dt: float) -> void:
	if not built_ok:
		return
	_tick += 1
	_momente(dt)
	read_angles()
	var vmax := antrieb_tempo()
	var k_pro := K_PRO * zeit()
	for si in fk_order:
		var sv: Dictionary = servos[si]
		var tg := clampf(float(sv["target"]), float(sv["min"]), float(sv["max"]))
		var alt := float(sv["cmd"])
		sv["cmd"] = move_toward(alt, tg, vmax * dt)
		var j: HingeJoint3D = sv["joint"]
		var wv := clampf(k_pro * (float(sv["cmd"]) - float(sv["angle"])) + (float(sv["cmd"]) - alt) / dt, -vmax, vmax)
		j.set_param(HingeJoint3D.PARAM_MOTOR_TARGET_VELOCITY, -float(sv["k"]) * deg_to_rad(wv))
		j.set_param(HingeJoint3D.PARAM_MOTOR_MAX_IMPULSE, antrieb_moment(sv["mk"]) * dt / float(LOESER))
	for k in fuss:
		_fuss_regeln(fuss[k], dt)
	if _tick % 4 == 0:
		_loads(dt * 4.0)
	if _tick % 6 == 0:
		_self_collision()


func _fuss_regeln(f: Dictionary, dt: float) -> void:
	"""the three foot servos: torque towards the wanted attitude (world, or angles by hand), never more than the servo gives"""
	var ub: RigidBody3D = bodies[f["ui"]]["rb"]
	var fb: RigidBody3D = bodies[f["bi"]]["rb"]
	var U := frame_of(f["ui"]).basis.orthonormalized()
	var F := frame_of(f["bi"]).basis.orthonormalized()
	var w: Vector3
	if f["art"] == "hand":
		w = Vector3(servos[f["si"][0]]["target"], servos[f["si"][1]]["target"], servos[f["si"][2]]["target"])
	else:
		w = fuss_winkel(U.inverse() * (f["soll"] as Basis))
	var alt := Vector3(servos[f["si"][0]]["cmd"], servos[f["si"][1]]["cmd"], servos[f["si"][2]]["cmd"])
	for a in range(3):                                      # the servos have a range and a speed
		w[a] = move_toward(alt[a], clampf(w[a], -FUSS_LIM[a], FUSS_LIM[a]), antrieb_tempo() * dt)
		servos[f["si"][a]]["cmd"] = w[a]
		if f["art"] != "hand":
			servos[f["si"][a]]["target"] = w[a]
	var err := (U * fuss_basis(w.x, w.y, w.z)) * F.inverse()
	var q := err.get_rotation_quaternion()
	if q.w < 0.0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0                   # small rotation vector (world)
	var t := e * float(f["kp"]) * pow(g, 4.0) - (fb.angular_velocity - ub.angular_velocity) * FUSS_KD * pow(g, 4.5)
	var lim := antrieb_moment("moment_fuss")
	var tl := U.inverse() * t                               # x = lean, y = turn, z = tip (axes of the lower leg)
	tl = tl.clamp(-Vector3.ONE * lim, Vector3.ONE * lim)
	f["tau"] = tl
	t = U * tl
	f["tw"] = t
	fb.apply_torque(t)
	ub.apply_torque(-t)


func _momente(dt: float) -> void:
	"""the REAL torque of every hinge motor in the step just done: change of momentum of everything behind the joint minus gravity
	and ground forces. (The estimate of the Segment-Roboter leaves out the mass of the parts and uses the contact impulses Godot
	reports; those are 0 for a foot that stands still and far too big when it touches down - checked 23.12.2026.) The ground forces
	follow from the momentum of the whole robot; with more than three standing feet they are shared out as evenly as possible."""
	var g := Vector3(0, -9.81 * dt, 0)
	if space_rid.is_valid():
		g.y = -float(PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY)) * dt
	var P := []
	var L := []
	var alt: bool = _imp.size() == 2 and (_imp[0] as Array).size() == bodies.size()
	var rp := []                                            # what still has to be explained (per body): forces, moments about the origin
	var rl := []
	var RP := Vector3.ZERO
	var RL := Vector3.ZERO
	var kont := []                                          # [body, point]
	for bi in range(bodies.size()):
		var b: Dictionary = bodies[bi]
		var rb: RigidBody3D = b["rb"]
		var st := PhysicsServer3D.body_get_direct_state(rb.get_rid())
		if st == null:
			return
		var c: Vector3 = st.transform * st.center_of_mass_local
		var mv: Vector3 = st.linear_velocity * rb.mass
		P.append(mv)
		L.append(c.cross(mv) + st.inverse_inertia_tensor.inverse() * st.angular_velocity)
		if not alt:
			continue
		rp.append(P[bi] - _imp[0][bi] - g * rb.mass)
		rl.append(L[bi] - _imp[1][bi] - c.cross(g * rb.mass))
		RP += rp[bi]
		RL += rl[bi]
		var nc := st.get_contact_count()
		if nc > 0:
			if b["kind"] == "fuss":
				kont.append([bi, frame_of(bi).origin])
			else:
				var mp := Vector3.ZERO
				for ci in range(nc):
					mp += st.get_contact_local_position(ci)
				kont.append([bi, mp / nc])
	_imp = [P, L]
	if not alt:
		return
	for k in fuss:                                          # moment of the ground on the sole, about the ankle: known exactly
		var bi: int = fuss[k]["bi"]
		var o: Vector3 = frame_of(bi).origin
		var mk: Vector3 = rl[bi] - o.cross(rp[bi]) - (fuss[k].get("tw", Vector3.ZERO) as Vector3) * dt
		if kont.any(func(q): return q[0] == bi):
			rl[bi] -= mk
			RL -= mk
	if not kont.is_empty():
		var A := []
		for i in range(6):
			A.append([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
			A[i][i] = 1.0e-5
		var o0: Vector3 = body_xf().origin                    # (about the body: well scaled)
		var B := [RP.x, RP.y, RP.z]
		var ml := RL - o0.cross(RP)
		B.append_array([ml.x, ml.y, ml.z])
		var W := []
		for q in kont:
			var a: Vector3 = q[1] - o0
			var rows := [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1), Vector3(0, -a.z, a.y), Vector3(a.z, 0, -a.x), Vector3(-a.y, a.x, 0)]
			W.append(rows)
			for i in range(6):
				for j in range(6):
					A[i][j] += (rows[i] as Vector3).dot(rows[j])
		var x := _solve6(A, B)
		for qi in range(kont.size()):
			var f := Vector3.ZERO
			for i in range(6):
				f += (W[qi][i] as Vector3) * float(x[i])
			var bi: int = kont[qi][0]
			rp[bi] -= f
			rl[bi] -= (kont[qi][1] as Vector3).cross(f)
	for sv in servos:
		if sv["kind"] in ["fk", "fn", "fd"]:
			continue
		var pf := frame_of(sv["parent"])
		var piv: Vector3 = pf * (sv["pivot"] as Vector3)
		var ax: Vector3 = (pf.basis.orthonormalized() * (sv["axis"] as Vector3)).normalized()
		var fs := Vector3.ZERO
		var ms := Vector3.ZERO
		for bi in sv["distal"]:
			fs += rp[bi]
			ms += rl[bi]
		var t := (ms - piv.cross(fs)).dot(ax) / dt
		sv["tau_t"] = t
		sv["tau_s"] = float(sv.get("tau_s", 0.0)) + t


func _loads(d: float) -> void:
	for sv in servos:
		sv["tau"] = float(sv.get("tau_s", 0.0)) * 0.25     # mean of the last four steps
		sv["tau_s"] = 0.0
		sv["load"] = absf(float(sv["tau"])) / maxf(0.01, antrieb_moment(sv["mk"]))
	for k in fuss:                                          # known exactly: what the controller applied
		var tl: Vector3 = fuss[k]["tau"]
		for a in range(3):
			var sv: Dictionary = servos[fuss[k]["si"][a]]
			sv["tau"] = [tl.z, tl.x, tl.y][a]
			sv["load"] = absf(float(sv["tau"])) / maxf(0.01, antrieb_moment("moment_fuss"))
	total_current = 0.0
	var q := 0.0
	# battery current: mechanical power + heat in the windings. Heat from the data sheet of the motor: at 3 N·m and 420 rpm it takes
	# 24 V × 6.5 A = 156 W and gives 132 W, so 24 W are lost at 3 N·m; the loss grows with the square of the torque.
	for sv in servos:
		var gross: bool = sv["kind"] in ["hy", "hp", "kn"]
		var w := deg_to_rad(float(sv["angle"]) - float(sv.get("angle_alt", sv["angle"]))) / maxf(1.0e-4, d)
		sv["angle_alt"] = sv["angle"]
		var t := float(sv["tau"])
		var waerme := 24.0 / 9.0 * t * t * pow(g, -4.5) if gross else 8.0 * float(p["strom_spitze_klein"]) * pow(g, 3.5) * pow(minf(1.0, float(sv["load"])), 2.0)
		sv["current"] = float(p["strom_ruhe"]) + (waerme + absf(t * w)) / AKKU_V
		total_current += sv["current"]
		if gross:
			_q2[sv["id"]] = lerpf(float(_q2.get(sv["id"], 0.0)), t * t, minf(1.0, d / 10.0))
			q = maxf(q, float(_q2[sv["id"]]))
	dauerlast_mittel = sqrt(q) / maxf(0.1, float(p["moment_dauer"]) * pow(g, 4.0))


func masse_soll() -> float:
	"""kg by the values of the sliders (before it is built again)"""
	return float(p["masse_koerper"]) + 4.0 * (float(p["masse_huefte"]) + float(p["masse_ober"]) + float(p["masse_unter"]) + float(p["masse_fuss"])) + float(p["masse_arm"])


func dauerlast() -> float:
	"""the biggest torque of hips and knees against what they can give for long (1.0 = the limit for continuous work)"""
	var t := 0.0
	for sv in servos:
		if sv["kind"] in ["hy", "hp", "kn"]:
			t = maxf(t, absf(float(sv["tau"])))
	return t / maxf(0.1, float(p["moment_dauer"]) * pow(g, 4.0))


# ---- Füsse -----------------------------------------------------------------------------------------------------------------
func foot_world(i: int, s: int) -> Vector3:
	"""the middle of the sole"""
	var f: Dictionary = fuss.get("%d%s" % [i, "l" if s < 0 else "r"], {})
	return frame_of(f["bi"]) * Vector3(0, -u("fuss_hoehe"), 0) if not f.is_empty() else Vector3.ZERO


func knoechel(i: int, s: int) -> Vector3:
	return frame_of(fuss["%d%s" % [i, "l" if s < 0 else "r"]]["bi"]).origin


func _fuss_kontakte(bi: int) -> int:
	var st := PhysicsServer3D.body_get_direct_state((bodies[bi]["rb"] as RigidBody3D).get_rid())
	return st.get_contact_count() if st != null else 0


func foot_contact(i: int, s: int) -> bool:
	return _fuss_kontakte(fuss["%d%s" % [i, "l" if s < 0 else "r"]]["bi"]) > 0


func feet_on_ground() -> Array:
	var out := []
	for k in fuss:
		if _fuss_kontakte(fuss[k]["bi"]) > 0:
			out.append(foot_world(int(k.left(1)), -1 if k.ends_with("l") else 1))
	return out


func legs() -> Array:
	var out := []
	for i in range(2):
		for s in [-1, 1]:
			out.append({"i": i, "s": s, "id": "%d%s" % [i, "l" if s < 0 else "r"], "hip": Vector3(0, 0, s * u("huefte_z"))})
	return out


func torso_tempo() -> Vector3:
	return (bodies[0]["rb"] as RigidBody3D).linear_velocity


func torso_drehung() -> Vector3:
	"""angular velocity of the body (world, rad/s)"""
	return (bodies[0]["rb"] as RigidBody3D).angular_velocity


func kopfueber() -> bool:
	"""lies / walks on its back (the top of the body points down)"""
	return body_xf().basis.y.y < 0.0
