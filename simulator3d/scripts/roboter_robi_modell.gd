extends "res://scripts/roboter_klassisch_modell.gd"
## Roboter-Labor «Robi» (Besitzer 29.12.2026, freigegeben, Nr. robi-1): ein Zweibeiner, 1.8 m gross, 26 Antriebe, aufrecht im
## eigenen Gleichgewicht. Vorbild sind grosse Laufroboter, das Aussehen ist eigen (Entwurf «Wanderer»: Rucksack, Kamera als Kopf).
## Alle Werte in Metern, «massstab» ist immer 1. Körper-Koordinaten: X vorne, Y oben, Z rechts; Seite s = +1 rechts, −1 links.
##
## 26 Antriebe (l / r = Seite):
##   Bein 6:  hz drehen (Y) · hx spreizen (X) · hy vor / zurück (Z, + = Bein nach vorne) · kn Knie (− = Unterschenkel nach
##            hinten) · fk Fuss kippen (Z, + = Spitze hoch) · fn Fuss neigen (X)
##   Taille 2: tz drehen (Y) · tk beugen (Z, − = nach vorne) · Hals 2: ay schwenken, ah nicken (+ = hoch)
##   Arm 5:   sk Schulter vor / zurück (Z) · sx abspreizen (X) · sz Oberarm drehen (Y) · el Ellbogen (Z, + = beugen) · hd Hand (Y)
##
## Physik wie die anderen (RigidBody3D je Teil, HingeJoint3D je Achse). Neu: jedes Bein kennt zwei Arten (bein_art):
##   «lage»   der Motor des Scharniers fährt zum Winkel (Schwungbein, wie bei den anderen Robotern)
##   «moment» der Antrieb gibt genau das Moment, das roboter_robi_bewegung.gd rechnet (Standbein), begrenzt auf das Motor-Moment.
##            (Aufstehen nach einem Sturz: roboter_robi_aufstehen.gd.)
##            Das Moment wirkt auf beide Teile gegengleich (innere Kraft). Es gibt KEINE Kraft von aussen, die ihn hält.
## Moment und Tempo der Antriebe laufen über antrieb_moment() / antrieb_tempo() (Grösse und Power-Mode, roboter_modell.gd).
## Das Aussehen (nur Bild) steht in roboter_robi_form.gd; die Roboterkamera sitzt im Kopf in der grossen Linse.

const Form = preload("res://scripts/roboter_robi_form.gd")
const START_R := {
	"beine": 4, "massstab": 1.0,
	"huefte_z": 0.105, "oberschenkel": 0.41, "unterschenkel": 0.41, "fuss_hoehe": 0.085, "fuss_vorne": 0.17, "fuss_hinten": 0.09,
	"fuss_breite": 0.125, "becken_hoehe": 0.13, "rumpf_hoehe": 0.47, "schulter_z": 0.235, "oberarm": 0.29, "unterarm": 0.27,
	"masse_becken": 9.0, "masse_bauch": 2.5, "masse_rumpf": 24.0, "masse_rucksack": 4.0, "masse_kopf": 2.5,
	"masse_huefte": 2.2, "masse_ober": 6.5, "masse_unter": 3.6, "masse_knoechel": 0.9, "masse_fuss": 1.5,
	"masse_schulter": 0.9, "masse_oberarm": 2.0, "masse_unterarm": 1.4, "masse_hand": 0.5,
	"moment_huefte": 280.0, "moment_knie": 320.0, "moment_fuss": 180.0, "moment_taille": 250.0, "moment_arm": 60.0, "moment_kopf": 15.0,
	"tempo_servo": 700.0, "reibung": 1.0, "strom_stall": 40.0, "strom_ruhe": 0.05,
	# nur für geerbte Anzeigen
	"koerper_laenge": 0.24, "halbe_breite": 0.16, "halbe_hoehe": 0.065, "mast_hoehe": 0.1, "moment_bein": 280.0, "moment_koerper": 250.0,
	"masse_bein": 14.0, "masse_koerper": 35.0, "halbe_breite_spitze": 0.05, "laenge_mittelteil": 0.24, "abstand_gelenk": 0.02,
}
const ARM_TR := 0.05                   # kg·m²: Läufer × Übersetzung² der grossen Antriebe
const ARM_KL := 0.012                  # der kleinen (Arme, Hals)
const K_LAGE_R := 25.0                 # 1/s Lageregler der Scharniere
# Rucksack und Rolltasche quer darüber: [Grösse, Mitte ab Oberkante Rumpf] - nur Kollision, 18 cm tief hinter dem Rumpf
const RUCKSACK := [[Vector3(0.18, 0.40, 0.38), Vector3(-0.24, -0.22, 0)], [Vector3(0.13, 0.13, 0.44), Vector3(-0.215, 0.045, 0)]]
const TEILE_BEIN := ["hz", "hx", "hy", "kn", "fk", "fn"]
const GRENZE_BEIN := {"hz": [-50, 50], "hx": [-45, 45], "hy": [-60, 120], "kn": [-140, 0], "fk": [-60, 50], "fn": [-35, 35]}

var robi := true
var bein := {}                         # -1 / 1 -> {"si": [6 Antriebe], "bi": [6 Körper], "art": "lage" | "moment", "tau": [6]}
var si_von := {}                       # Kennung -> Antrieb
var becken := -1
var rumpf := -1
var kopf_bi := -1
var netze := {}                        # Bild: Netze und Material von roboter_robi_form.gd (bleiben beim Neuaufbau)


func _init() -> void:
	p = START_R.duplicate()
	bp = p.duplicate()


func setze_beine(_b: int) -> void:
	p = START_R.duplicate()
	bp = p.duplicate()


func n() -> int:
	return 1


func leg_x(_i: int) -> float:
	return 0.0


func pitch_len() -> float:
	return 0.3


func actuator_count() -> int:
	return 26


static func servo_id(kind: String, _seg: int, side: int) -> String:
	return kind if side == 0 else kind + ("l" if side < 0 else "r")


func servo_index(id: String) -> int:
	return int(si_von.get(id, -1))


func _servo(kind: String, seg: int, side: int, parent: int, child: int, axis: Vector3, k: int, pivot: Vector3, post: Vector3,
		lo: float, hi: float, moment_key: String) -> int:
	var si := super._servo(kind, seg, side, parent, child, axis, k, pivot, post, lo, hi, moment_key)
	servos[si]["id"] = servo_id(kind, seg, side)
	si_von[servos[si]["id"]] = si
	return si


# ---- Aufbau --------------------------------------------------------------------------------------------------------------
func clear() -> void:
	super.clear()
	bein = {}
	si_von = {}


func build(at: Transform3D, angles := {}) -> void:
	clear()
	bp = p.duplicate()
	root_xf = at
	_mat_red = StandardMaterial3D.new()
	_mat_red.albedo_color = FARBE["rot"]
	becken = _teil("becken", 0, float(bp["masse_becken"]), Vector3(0.24, 0.13, 0.26), Vector3(0, 0.02, 0), ARM_TR)
	seg_body = [becken]
	var lf := u("oberschenkel")
	var lt := u("unterschenkel")
	for s in [-1, 1]:
		var mh := float(bp["masse_huefte"])
		var b0 := _teil("huefte1", s, mh, Vector3(0.10, 0.10, 0.09), Vector3.ZERO, ARM_TR)
		var b1 := _teil("huefte2", s, mh, Vector3(0.11, 0.10, 0.10), Vector3.ZERO, ARM_TR)
		var b2 := _teil("ober", s, float(bp["masse_ober"]), Vector3(0.12, lf, 0.11), Vector3(0, -lf * 0.40, 0), ARM_TR)
		var b3 := _teil("unter", s, float(bp["masse_unter"]), Vector3(0.10, lt, 0.09), Vector3(0, -lt * 0.42, 0), ARM_TR)
		var b4 := _teil("knoechel", s, float(bp["masse_knoechel"]), Vector3(0.06, 0.05, 0.06), Vector3.ZERO, ARM_TR * 0.6)
		var b5 := _teil("fuss", s, float(bp["masse_fuss"]), Vector3(u("fuss_vorne") + u("fuss_hinten"), 0.05, u("fuss_breite")),
				Vector3((u("fuss_vorne") - u("fuss_hinten")) * 0.5, -u("fuss_hoehe") + 0.025, 0), ARM_TR * 0.6)
		var G := GRENZE_BEIN
		var sis := [_servo("hz", 0, s, becken, b0, Vector3.UP, 1, Vector3(0, -u("becken_hoehe") * 0.35, s * u("huefte_z")), Vector3.ZERO, G.hz[0], G.hz[1], "moment_huefte"),
				_servo("hx", 0, s, b0, b1, Vector3.RIGHT, 1, Vector3.ZERO, Vector3.ZERO, G.hx[0], G.hx[1], "moment_huefte"),
				_servo("hy", 0, s, b1, b2, Vector3.BACK, 1, Vector3.ZERO, Vector3.ZERO, G.hy[0], G.hy[1], "moment_huefte"),
				_servo("kn", 0, s, b2, b3, Vector3.BACK, 1, Vector3(0, -lf, 0), Vector3.ZERO, G.kn[0], G.kn[1], "moment_knie"),
				_servo("fk", 0, s, b3, b4, Vector3.BACK, 1, Vector3(0, -lt, 0), Vector3.ZERO, G.fk[0], G.fk[1], "moment_fuss"),
				_servo("fn", 0, s, b4, b5, Vector3.RIGHT, 1, Vector3.ZERO, Vector3.ZERO, G.fn[0], G.fn[1], "moment_fuss")]
		bein[s] = {"si": sis, "bi": [b0, b1, b2, b3, b4, b5], "art": "lage", "tau": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}
	var rh := u("rumpf_hoehe")
	var bauch := _teil("bauch", 0, float(bp["masse_bauch"]), Vector3(0.14, 0.10, 0.16), Vector3.ZERO, ARM_TR)
	_servo("tz", 0, 0, becken, bauch, Vector3.UP, 1, Vector3(0, u("becken_hoehe"), 0), Vector3.ZERO, -50, 50, "moment_taille")
	rumpf = _teil("rumpf", 0, float(bp["masse_rumpf"]) + float(bp["masse_rucksack"]), Vector3(0.26, rh, 0.36), Vector3(-0.02, rh * 0.55, 0), ARM_TR)
	_servo("tk", 0, 0, bauch, rumpf, Vector3.BACK, 1, Vector3.ZERO, Vector3.ZERO, -60, 20, "moment_taille")
	_rucksack(rh)
	var hals := _teil("hals", 0, 0.5, Vector3(0.08, 0.08, 0.08), Vector3.ZERO, ARM_KL)
	_servo("ay", 0, 0, rumpf, hals, Vector3.UP, 1, Vector3(0.01, rh + 0.07, 0), Vector3.ZERO, -90, 90, "moment_kopf")
	kopf_bi = _teil("kopf", 0, float(bp["masse_kopf"]), Vector3(0.20, 0.17, 0.20), Vector3(0.02, 0.10, 0), ARM_KL)
	_servo("ah", 0, 0, hals, kopf_bi, Vector3.BACK, 1, Vector3(0, 0.02, 0), Vector3.ZERO, -50, 40, "moment_kopf")
	var la := u("oberarm")
	var lu := u("unterarm")
	for s in [-1, 1]:
		var a0 := _teil("schulter1", s, float(bp["masse_schulter"]), Vector3(0.10, 0.10, 0.08), Vector3.ZERO, ARM_KL * 2)
		_servo("sk", 0, s, rumpf, a0, Vector3.BACK, 1, Vector3(0, rh - 0.05, s * u("schulter_z")), Vector3.ZERO, -120, 180, "moment_arm")
		var a1 := _teil("schulter2", s, float(bp["masse_schulter"]), Vector3(0.09, 0.09, 0.09), Vector3.ZERO, ARM_KL * 2)
		_servo("sx", 0, s, a0, a1, Vector3.RIGHT, -s, Vector3.ZERO, Vector3.ZERO, -10, 150, "moment_arm")
		var a2 := _teil("oberarm", s, float(bp["masse_oberarm"]), Vector3(0.08, la, 0.08), Vector3(0, -la * 0.5, 0), ARM_KL)
		_servo("sz", 0, s, a1, a2, Vector3.UP, 1, Vector3.ZERO, Vector3.ZERO, -90, 90, "moment_arm")
		var a3 := _teil("unterarm", s, float(bp["masse_unterarm"]), Vector3(0.07, lu, 0.07), Vector3(0, -lu * 0.5, 0), ARM_KL)
		_servo("el", 0, s, a2, a3, Vector3.BACK, 1, Vector3(0, -la, 0), Vector3.ZERO, 0, 140, "moment_arm")
		var a4 := _teil("hand", s, float(bp["masse_hand"]), Vector3(0.05, 0.12, 0.09), Vector3(0, -0.06, 0), ARM_KL * 0.5)
		_servo("hd", 0, s, a3, a4, Vector3.UP, 1, Vector3(0, -lu, 0), Vector3.ZERO, -90, 90, "moment_kopf")
	_vergroessern()
	total_mass = 0.0
	for b in bodies:
		total_mass += (b["rb"] as RigidBody3D).mass
	var zero := fk({})
	for bi in range(bodies.size()):
		(bodies[bi]["rb"] as RigidBody3D).global_transform = zero[bi] * bodies[bi]["off"]
	for si in fk_order:
		_make_joint(si, zero)
	_make_excl()
	for k in angles:
		set_target(str(k), float(angles[k]))
	place(true)
	built_ok = true


func _rucksack(rh: float) -> void:
	"""backpack and roll bag as further collision shapes of the trunk (mass and centre of mass stay those of the trunk)"""
	var zus := []
	for q in RUCKSACK:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = q[0]
		cs.shape = sh
		cs.position = (q[1] as Vector3) + Vector3(0, rh, 0)
		(bodies[rumpf]["rb"] as RigidBody3D).add_child(cs)
		zus.append([cs.position, sh.size])
	bodies[rumpf]["zusatz"] = zus


func _teil(kind: String, s: int, mass: float, g: Vector3, mitte: Vector3, arm: float) -> int:
	"""one part; its frame sits in the joint that carries it, «mitte» = middle of the box and centre of mass"""
	var rb := RigidBody3D.new()
	rb.mass = mass
	rb.collision_layer = LAYER_ROBOTER
	rb.collision_mask = LAYER_GELAENDE
	rb.contact_monitor = true
	rb.max_contacts_reported = 8 if kind == "fuss" else 4
	rb.can_sleep = false
	rb.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	rb.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	rb.angular_damp = 0.1
	rb.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	rb.center_of_mass = mitte
	var pm := PhysicsMaterial.new()
	pm.friction = float(p["reibung"])
	rb.physics_material_override = pm
	rb.name = "%s_%d" % [kind, s + 1]
	add_child(rb)
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = g
	cs.shape = sh
	cs.position = mitte
	rb.add_child(cs)
	var mi := Form.netz(self, rb, kind, s)
	if kind == "kopf":
		_kamera(rb)
	rb.inertia = Vector3(g.y * g.y + g.z * g.z, g.x * g.x + g.z * g.z, g.x * g.x + g.y * g.y) * (mass / 12.0) + Vector3.ONE * arm
	bodies.append({"rb": rb, "kind": kind, "seg": 0, "side": s, "off": Transform3D(), "mis": [mi], "col": Color("#6b7a4b"), "cs": cs, "g": g, "mitte": mitte})
	return bodies.size() - 1


func _kamera(rb: RigidBody3D) -> void:
	"""only markers: the cameras of the lab copy the place of robot_cam (looks along -Z, the head along +X)"""
	cam_head = Node3D.new()
	cam_head.name = "kamerakopf"
	cam_head.position = Vector3(0, Form.LINSE.y, 0)
	rb.add_child(cam_head)
	robot_cam = Node3D.new()
	robot_cam.name = "roboterkamera"
	robot_cam.position = Vector3(Form.LINSE.x + 0.002, 0, 0)
	robot_cam.rotation = Vector3(0, -PI * 0.5, 0)
	cam_head.add_child(robot_cam)


func _low_points(bi: int) -> Array:
	var b: Dictionary = bodies[bi]
	var out := []
	for x in [-0.5, 0.5]:
		for y in [-0.5, 0.5]:
			for z in [-0.5, 0.5]:
				out.append((b["mitte"] as Vector3) + (b["g"] as Vector3) * Vector3(x, y, z))
				for q in b.get("zusatz", []):
					out.append((q[0] as Vector3) + (q[1] as Vector3) * Vector3(x, y, z))
	return out


func _vergroessern() -> void:
	"""Grösse 2 × / 4 × (Nr. sim-67): also the boxes that place() looks at"""
	super._vergroessern()
	for b in bodies:
		b["g"] = (b["g"] as Vector3) * g
		b["mitte"] = (b["mitte"] as Vector3) * g
		b["zusatz"] = (b.get("zusatz", []) as Array).map(func(q): return [(q[0] as Vector3) * g, (q[1] as Vector3) * g])


# ---- Bein-Rechnung ----------------------------------------------------------------------------------------------------------
func huefte(s: int) -> Vector3:
	"""the hip point in the pelvis frame"""
	return Vector3(0, -u("becken_hoehe") * 0.35, s * u("huefte_z"))


func bein_ik(s: int, ziel: Transform3D) -> Array:
	"""the six angles (°) that bring the ankle frame to «ziel» (pelvis frame; Y of the foot up, X forward)"""
	var A := u("oberschenkel")
	var B := u("unterschenkel")
	var R := ziel.basis.orthonormalized()
	var r := R.inverse() * (huefte(s) - ziel.origin)          # from the ankle to the hip, in the foot frame
	var c := clampf(r.length(), 0.25, (A + B) * 0.9995)
	r = r.normalized() * c
	var kn := -(PI - acos(clampf((A * A + B * B - c * c) / (2.0 * A * B), -1.0, 1.0)))
	var ar := atan2(-r.z, r.y)
	var v := Vector2(r.x, sqrt(r.y * r.y + r.z * r.z))
	var uu := Vector2(0, B) + Vector2(0, A).rotated(-kn)
	var ap := uu.angle() - v.angle()
	var M := R * Basis(Vector3.RIGHT, -ar) * Basis(Vector3.BACK, -ap - kn)
	var e := M.get_euler(EULER_ORDER_YXZ)
	return [rad_to_deg(e.y), rad_to_deg(e.x), rad_to_deg(e.z), rad_to_deg(kn), rad_to_deg(ap), rad_to_deg(ar)]


# ---- Physik-Schritt ----------------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if not built_ok:
		return
	_tick += 1
	read_angles()
	var vmax := antrieb_tempo()
	var k_lage := K_LAGE_R * zeit()
	var gross := pow(g, 4.0)                                   # (the movement writes the torques of the small Robi)
	for s in bein:
		var L: Dictionary = bein[s]
		if L["art"] != "moment":
			continue
		for k in range(6):
			var sv: Dictionary = servos[L["si"][k]]
			var lim := antrieb_moment(sv["mk"])
			var t := clampf(float(L["tau"][k]) * gross, -lim, lim)
			var pa: RigidBody3D = bodies[sv["parent"]]["rb"]
			var ch: RigidBody3D = bodies[sv["child"]]["rb"]
			var ax: Vector3 = pa.global_transform.basis * (sv["axis"] as Vector3)
			ch.apply_torque(ax * t)
			pa.apply_torque(-ax * t)
			sv["tau"] = t
			sv["load"] = absf(t) / lim
			sv["cmd"] = sv["angle"]
			sv["target"] = sv["angle"]
			var jo: HingeJoint3D = sv["joint"]                  # «reib»: Haltebremse gegen Zittern (Nm, 0 = frei)
			jo.set_param(HingeJoint3D.PARAM_MOTOR_TARGET_VELOCITY, 0.0)
			jo.set_param(HingeJoint3D.PARAM_MOTOR_MAX_IMPULSE, float(L.get("reib", 0.0)) * gross * dt / float(LOESER))
	for si in fk_order:
		var sv: Dictionary = servos[si]
		if sv["side"] != 0 and sv["mk"] in ["moment_huefte", "moment_knie", "moment_fuss"] and bein[sv["side"]]["art"] == "moment":
			continue
		var tg := clampf(float(sv["target"]), float(sv["min"]), float(sv["max"]))
		var alt := float(sv["cmd"])
		sv["cmd"] = move_toward(alt, tg, vmax * dt)
		var wv := clampf(k_lage * (float(sv["cmd"]) - float(sv["angle"])) + (float(sv["cmd"]) - alt) / dt, -vmax, vmax)
		var j: HingeJoint3D = sv["joint"]
		j.set_param(HingeJoint3D.PARAM_MOTOR_TARGET_VELOCITY, -float(sv["k"]) * deg_to_rad(wv))
		j.set_param(HingeJoint3D.PARAM_MOTOR_MAX_IMPULSE, antrieb_moment(sv["mk"]) * dt / float(LOESER))


func fuss_xf(s: int) -> Transform3D:
	"""the ankle frame of the foot (world)"""
	return frame_of(bein[s]["bi"][5])


func fuss_kontakt(s: int) -> bool:
	var st := PhysicsServer3D.body_get_direct_state((bodies[bein[s]["bi"][5]]["rb"] as RigidBody3D).get_rid())
	return st != null and st.get_contact_count() > 0


# ---- ein Körper, wie ihn Bewegung und Aufstehen brauchen (bei 2 × / 4 × antwortet roboter_robi_masse.gd in kleinen Massen) ----------
func masse_von(bi: int) -> float:
	return (bodies[bi]["rb"] as RigidBody3D).mass


func mitte_von(bi: int) -> Vector3:
	"""centre of mass (world)"""
	var rb: RigidBody3D = bodies[bi]["rb"]
	return rb.global_transform * rb.center_of_mass


func tempo_von(bi: int) -> Vector3:
	return (bodies[bi]["rb"] as RigidBody3D).linear_velocity


func dreh_von(bi: int) -> Vector3:
	return (bodies[bi]["rb"] as RigidBody3D).angular_velocity


func drall_von(bi: int) -> Vector3:
	"""angular momentum about its own centre of mass (world)"""
	var rb: RigidBody3D = bodies[bi]["rb"]
	var B := rb.global_transform.basis
	return B * (rb.inertia * (rb.angular_velocity * B))


func kraft_auf(bi: int, f: Vector3) -> void:
	"""only for the push buttons of the lab"""
	(bodies[bi]["rb"] as RigidBody3D).apply_central_force(f)


func com_tempo() -> Vector3:
	var q := Vector3.ZERO
	for b in bodies:
		var rb: RigidBody3D = b["rb"]
		q += (rb.linear_velocity) * rb.mass
	return q / total_mass


func foot_world(_i: int, s: int) -> Vector3:
	return fuss_xf(s) * Vector3(0, -u("fuss_hoehe"), 0)


func foot_contact(_i: int, s: int) -> bool:
	return fuss_kontakt(s)


func schwere() -> float:
	"""gravity of his world (m/s², the slider in the lab), never 0: the balance divides by it"""
	if not space_rid.is_valid():
		return 9.81
	return maxf(1.0, float(PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY)))
