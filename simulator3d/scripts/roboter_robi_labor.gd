extends "res://scripts/roboter_robi_modell.gd"
## Roboter-Labor «Robi» (Nr. robi-1): das Modell, wie das Labor es braucht. roboter_robi_modell.gd (Körper, Antriebe, Bein-Rechnung)
## bleibt unverändert; hier kommt nur dazu, was die Bedienung wissen will:
##   · Regler (FORM_R, PHYSIK_R, GRENZEN_R) · Power-Mode (Moment × 2.5, Antriebs-Tempo × 1.6, leuchtende Ringe an den Gelenken)
##   · Last und Strom je Antrieb, Stützfläche aus ganzen Sohlen, rote Teile bei Berührung · Körper-Rahmen (body_xf), Seitenansicht
##   · place() stellt ihn immer aufrecht hin und zählt mit (gesetzt): der Antrieb beginnt danach neu (roboter_robi_antrieb.gd)
## Grösse: vorerst nur 1 × (die Bewegung greift direkt auf die Körper zu, der Stellvertreter roboter_masse.gd kann das nicht).

const GRENZEN_R := {
	"oberschenkel": [0.38, 0.44], "unterschenkel": [0.38, 0.44], "oberarm": [0.22, 0.36], "unterarm": [0.20, 0.34],
	"masse_rumpf": [16.0, 32.0], "masse_rucksack": [0.0, 12.0], "masse_kopf": [1.0, 5.0], "masse_hand": [0.2, 2.0],
	"moment_huefte": [20.0, 500.0], "moment_knie": [20.0, 500.0], "moment_fuss": [10.0, 350.0], "moment_taille": [20.0, 400.0],
	"moment_arm": [5.0, 150.0], "tempo_servo": [120.0, 1200.0], "reibung": [0.2, 1.5],
}
const FORM_R := [["oberschenkel", "Oberschenkel", "m", 0.005], ["unterschenkel", "Unterschenkel", "m", 0.005], ["oberarm", "Oberarm", "m", 0.005],
	["unterarm", "Unterarm", "m", 0.005], ["masse_rumpf", "Masse des Rumpfs", "kg", 0.5], ["masse_rucksack", "Masse des Rucksacks", "kg", 0.5],
	["masse_kopf", "Masse des Kopfs", "kg", 0.1], ["masse_hand", "Masse je Hand", "kg", 0.1]]
const PHYSIK_R := [["moment_huefte", "Moment Hüfte (Spitze)", "N·m", 5.0], ["moment_knie", "Moment Knie (Spitze)", "N·m", 5.0],
	["moment_fuss", "Moment Fuss", "N·m", 5.0], ["moment_taille", "Moment Taille", "N·m", 5.0], ["moment_arm", "Moment Arme", "N·m", 1.0],
	["tempo_servo", "Tempo der Antriebe", "°/s", 10.0], ["reibung", "Reibung am Boden", "", 0.05]]
const RINGE := {"ober": 0.072, "unter": 0.062, "schulter1": 0.058, "unterarm": 0.046}      # Teil -> Radius des Rings an seinem Gelenk
const KNIE_WEICH := 0.035              # m: so viel kürzer als gestreckt steht er (wie roboter_robi_bewegung.gd stell_auf)

var gesetzt := 0                       # so oft hingestellt (auch nach jedem Neubau)
var eigene_lage := false               # der Antrieb gibt die Winkel für place() selbst vor


func grenzen() -> Dictionary:
	return GRENZEN_R


func set_param(k: String, v) -> void:
	if p.has(k) and GRENZEN_R.has(k):
		p[k] = clampf(float(v), float(GRENZEN_R[k][0]), float(GRENZEN_R[k][1]))


func set_groesse(_v: float) -> void:
	groesse = 1.0


func pitch_len() -> float:
	return 1.5                                             # (the side view: he is tall)


func body_xf() -> Transform3D:
	return frame_of(becken)


func masse_soll() -> float:
	var q := p
	return float(q["masse_becken"]) + float(q["masse_bauch"]) + float(q["masse_rumpf"]) + float(q["masse_rucksack"]) + float(q["masse_kopf"]) + 0.5 \
			+ 2.0 * (2.0 * float(q["masse_huefte"]) + float(q["masse_ober"]) + float(q["masse_unter"]) + float(q["masse_knoechel"]) + float(q["masse_fuss"])
			+ 2.0 * float(q["masse_schulter"]) + float(q["masse_oberarm"]) + float(q["masse_unterarm"]) + float(q["masse_hand"]))


# ---- hinstellen --------------------------------------------------------------------------------------------------------------
func stand_winkel() -> Dictionary:
	"""the angles of the upright stand, knees a little bent"""
	var d := {"skl": 0.0, "skr": 0.0, "sxl": 8.0, "sxr": 8.0, "szl": 0.0, "szr": 0.0, "ell": 18.0, "elr": 18.0, "hdl": 0.0, "hdr": 0.0,
			"tz": 0.0, "tk": 0.0, "ay": 0.0, "ah": 0.0}
	for s in [-1, 1]:
		var w := bein_ik(s, Transform3D(Basis(), huefte(s) + Vector3(0, -(u("oberschenkel") + u("unterschenkel") - KNIE_WEICH), 0)))
		for k in range(6):
			d[TEILE_BEIN[k] + ("l" if s < 0 else "r")] = w[k]
	return d


func place(snap: bool) -> void:
	gesetzt += 1
	if not eigene_lage:
		var d := stand_winkel()
		for k in d:
			set_target(k, d[k])
	super.place(snap)


func build(at: Transform3D, angles := {}) -> void:
	super.build(at, angles)
	_leucht = []
	for b in bodies:
		if RINGE.has(b["kind"]):
			var tm := TorusMesh.new()
			tm.inner_radius = float(RINGE[b["kind"]]) - 0.006
			tm.outer_radius = float(RINGE[b["kind"]]) + 0.004
			tm.rings = 24
			tm.ring_segments = 8
			for z in [-1.0, 1.0]:
				var mi := MeshInstance3D.new()
				mi.name = "leuchtring"
				mi.mesh = tm
				mi.transform = Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, z * 0.066))
				var mt := StandardMaterial3D.new()
				mt.albedo_color = POWER_FARBE.darkened(0.6)
				mt.emission_enabled = true
				mt.emission = POWER_FARBE
				mi.material_override = mt
				(b["rb"] as Node3D).add_child(mi)
				_leucht.append(mi)
	_leuchten()


func _leuchten() -> void:
	for q in _leucht:
		if is_instance_valid(q):
			(q as Node3D).visible = power


func _make_excl() -> void:
	"""for the red marking: he is built more tightly than the others - parts up to 4 joints apart touch by design"""
	super._make_excl()
	for i in range(bodies.size()):
		var weit := [i]
		for _k in range(4):
			for si in fk_order:
				var pa: int = servos[si]["parent"]
				var ch: int = servos[si]["child"]
				if weit.has(pa) != weit.has(ch):
					weit.append(ch if weit.has(pa) else pa)
		_excl[i] = weit.map(func(b): return (bodies[b]["rb"] as RigidBody3D).get_rid())


# ---- jeden Physik-Schritt ----------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if not built_ok:
		return
	var werte := p
	if power:                                                  # stronger and quicker drives, nothing else changes
		p = p.duplicate()
		for k in PHYSIK_R:
			if str(k[0]).begins_with("moment_"):
				p[k[0]] = float(p[k[0]]) * POWER_MOMENT
		p["tempo_servo"] = float(p["tempo_servo"]) * POWER_TEMPO
	super.step(dt)
	p = werte
	if _tick % 4 == 0:
		_lasten(dt * 4.0)
	if _tick % 12 == 0:
		_self_collision()


func _lasten(dt: float) -> void:
	"""load and current of every drive; the standing legs: the torque they really give, the others: what they hold (as in the other robots)"""
	var echt := {}
	for s in bein:
		if bein[s]["art"] == "moment":
			for si in bein[s]["si"]:
				echt[si] = [float(servos[si]["tau"]), float(servos[si]["load"])]
	_loads(dt)
	for si in echt:
		var sv: Dictionary = servos[si]
		sv["tau"] = echt[si][0]
		sv["load"] = echt[si][1]
		var cur := float(p["strom_ruhe"]) + float(p["strom_stall"]) * minf(1.0, float(sv["load"]))
		total_current += cur - float(sv["current"])
		sv["current"] = cur


func spitzenlast() -> float:
	"""0 … 1: how much of its peak torque the most loaded drive of the legs gives"""
	var l := 0.0
	for s in bein:
		for si in bein[s]["si"]:
			l = maxf(l, minf(1.0, float(servos[si]["load"])))
	return l


func contact_points(kinds := []) -> Array:
	"""a foot that stands counts with its whole sole (Godot reports only a few touching points of it, never all corners): support area"""
	var out := []
	for b in bodies:
		if not kinds.is_empty() and not kinds.has(b["kind"]):
			continue
		var rb: RigidBody3D = b["rb"]
		var st := PhysicsServer3D.body_get_direct_state(rb.get_rid())
		if st == null or st.get_contact_count() == 0:
			continue
		if b["kind"] == "fuss" and rb.global_transform.basis.y.y > 0.8:
			for x in [-u("fuss_hinten"), u("fuss_vorne")]:
				for z in [-0.5, 0.5]:
					out.append(rb.global_transform * Vector3(x, -u("fuss_hoehe"), z * u("fuss_breite")))
			continue
		for ci in range(st.get_contact_count()):
			out.append(st.get_contact_local_position(ci))
	return out


func feet_on_ground() -> Array:
	return [-1, 1].filter(func(s): return fuss_kontakt(s)).map(func(s): return foot_world(0, s))


func legs() -> Array:
	return [-1, 1].map(func(s): return {"i": 0, "s": s, "id": "l" if s < 0 else "r", "hip": huefte(s)})
