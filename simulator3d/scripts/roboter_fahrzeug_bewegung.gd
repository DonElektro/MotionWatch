extends RefCounted
## Roboter-Labor: Fahren der Fahrzeuge (roboter_fahrzeug_modell.gd, Besitzer 21.12.2026 Nr. 46). Gleiche Schnittstelle wie die
## Bewegung der Laufroboter (roboter_bewegung.gd), damit Labor, Steuerung und Höhle sie ohne Sonderweg brauchen:
##   cmd = (x seitwärts + links, y vor / zurück, z drehen + links), −1 … 1 - von Tastatur, Controller, Stick oder /control.
##   «Gangart» = Lenkart (gaenge(): Panzerlenkung · wie ein Auto · Allradlenkung inkl. seitwärts), wählbar wie die Gangart.
##   Ziel (Klick in die Welt): hinfahren (zuerst hindrehen, wo die Lenkart das kann), auf 0.3 m anhalten.
##   bremse (0 … 1, L2): solange es vorwärts rollt, bremsen die Räder mit diesem Anteil des Bremsmoments; steht es, gilt cmd
##   (dann rückwärts). «Wie ein Auto»: die Vorderräder folgen dem Stick auch im Stand und beim Bremsen.
## Turbo und Sprung im Power-Mode: roboter_fahrzeug_sprung.gd; koennen…() ist die Schnittstelle zu Auto-Power (roboter_autopower.gd).
## Kein Befehl = die Bremsen halten (ein Fahrzeug rollt nicht von selbst den Hang hinunter).

const MODELL = preload("res://scripts/roboter_fahrzeug_modell.gd")
const SPRUNG = preload("res://scripts/roboter_fahrzeug_sprung.gd")
const BREMS_V := 0.12                  # m/s: langsamer = steht (dann fährt L2 rückwärts)
const SPEICHER_KEYS := ["gang"]

var m                                  # roboter_fahrzeug_modell.gd
var ki = null
var sprung = SPRUNG.new()              # Turbo und Sprung (beim Wanderwagen ohne Wirkung)
var mode := ""                         # "" (steht) | "gang" (fährt)
var gang := "auto":                    # = Lenkart
	set(v):
		gang = _gang_pruefen(v)
		if m != null:
			m.lenkung = gang
var gang_now := "auto"
var cmd := Vector3.ZERO
var bremse := 0.0
var keys := Vector2.ZERO
var goal = null
var goal_reached := false
var plan := ""
var anpassen := true
var angepasst := false
var seq_name := ""
var ring_lean := 0.0
var latch_wait := false
var hoehe := 0.9                       # (Laufroboter-Regler der Leiste: hier ohne Wirkung)
var ring_hoehe := 0.0
var ring_methode := ""
var spur_rollen := 0.0
var stuetz_fuesse := 0
var tempo: float:                      # «Tempo» der Leiste = Höchsttempo des Fahrzeugs (m/s)
	get:
		return float(m.p["tempo_max"]) if m != null else 1.0
	set(v):
		if m != null:
			m.set_param("tempo_max", v)


func _gang_pruefen(v: String) -> String:
	return v if v in gaenge().map(func(x): return x[0]) else "auto"


func gaenge() -> Array:
	return MODELL.LENKARTEN


func posen() -> Array:
	return []


func ablaeufe() -> Array:
	return []


func werte() -> Dictionary:
	return {"gang": gang}


func laden(d: Dictionary) -> void:
	if d.has("gang"):
		gang = str(d["gang"])


func pose(_name: String) -> Dictionary:
	return {}


func apply(_d: Dictionary) -> void:
	pass


func start_gang(g: String) -> void:
	gang = g
	gang_now = gang
	mode = "gang"


func stop() -> void:
	if m != null and sprung.m == m:
		sprung.turbo_aus()
		sprung.abbrechen()
	mode = ""
	cmd = Vector3.ZERO
	bremse = 0.0
	goal = null
	goal_reached = false
	plan = ""


func set_goal(p: Vector3) -> void:
	goal = p
	goal_reached = false
	mode = "gang"


func set_power(on: bool) -> void:
	"""(m.flott(): the model knows it) - aus: auch der Turbo ist weg, wer schon springt, landet noch"""
	if not on and sprung.m != null:
		sprung.turbo_aus()


func turbo() -> bool:
	sprung.m = m
	return sprung.turbo()


func springen() -> bool:
	sprung.m = m
	return sprung.springen()


# ---- Schnittstelle «Können» (roboter_autopower.gd) ----------------------------------------------------------------------------
func koennen() -> Dictionary:
	sprung.m = m
	return sprung.koennen() if sprung.gibt_es() else {}


func koennen_abstand(art: String, hindernis: Dictionary) -> float:
	sprung.m = m
	return sprung.abstand(art, hindernis) if sprung.gibt_es() else 1.0


func koennen_start(art: String, hindernis: Dictionary) -> bool:
	sprung.m = m
	return sprung.gibt_es() and sprung.start(art, hindernis)


func koennen_laeuft() -> bool:
	return sprung.laeuft()


func start_ring() -> void:
	pass


func start_ablauf(_name: String) -> void:
	pass


func start_oeffnen(_to := "gerade") -> void:
	pass


func latch_restore() -> void:
	pass


func ring_state() -> Dictionary:
	return {}


func ring_height_max() -> float:
	return 0.0


func spur_gehen() -> float:
	return float(m.p["spur"]) if m != null else 0.7


func set_spur_gehen(_v: float) -> void:
	pass


func _ziel_befehl() -> Vector3:
	"""zum Ziel: Richtung im Rumpf, dann vorwärts mit Lenkung (Panzer / Allrad: grosse Winkel zuerst an Ort drehen)"""
	var xf: Transform3D = m.body_xf()
	var d: Vector3 = (goal as Vector3) - xf.origin
	d.y = 0.0
	var dist := d.length()
	if dist < 0.3:
		goal_reached = true
		plan = "angekommen"
		return Vector3.ZERO
	var fw: Vector3 = xf.basis.x
	fw.y = 0.0
	var a := fw.normalized().signed_angle_to(d.normalized(), Vector3.UP)   # + = links
	var vor := clampf(dist, 0.35, 1.0)
	if gang != "auto" and absf(a) > 0.6:
		plan = "drehen"
		return Vector3(0, 0, clampf(a * 1.2, -1.0, 1.0))
	plan = "kurve"
	return Vector3(0, vor * clampf(1.2 - absf(a), 0.3, 1.0), clampf(a * 2.0, -1.0, 1.0))


func step(dt: float) -> void:
	if m == null or not m.built_ok:
		return
	m.lenkung = gang
	sprung.m = m
	sprung.step(dt * float(m.zeit()))
	if sprung.laeuft():                                    # beim Sprung hält er Richtung und Tempo
		mode = "gang"
		gang_now = gang
		m.bremsen = absf(sprung.v_soll) < 0.01
		m.brems_anteil = 1.0
		m.befehl = Vector3(sprung.v_soll, 0, 0)
		return
	var c := cmd
	if sprung.turbo_t > 0.0 and c == Vector3.ZERO and goal == null:      # Turbo ohne Befehl: geradeaus
		c = Vector3(0, 1, 0)
	if goal != null and c == Vector3.ZERO and not goal_reached:
		c = _ziel_befehl()
	var fahrt := c.length() > 0.02
	if fahrt:
		mode = "gang"
	gang_now = gang
	m.bremsen = not fahrt
	m.brems_anteil = 1.0
	var vmax: float = float(m.p["tempo_max"]) * float(m.flott())
	if bremse > 0.02 and m.tempo > BREMS_V:                # L2 while it rolls forward: brake, as hard as it is pressed
		m.bremsen = true
		m.brems_anteil = bremse
		c.y = clampf(m.tempo / vmax, 0.0, 1.0)               # (the wheels keep the angles for the way it still goes)
	var vx := c.y * vmax
	var vz := -c.x * vmax if gang == "allrad" else 0.0
	var wz := 0.0
	var spur := float(m.p["spur"])
	var rs := float(m.p["radstand"])
	match gang:
		"panzer":
			wz = c.z * vmax / (spur * 0.5) * 0.7
		"auto":
			if m.bremsen or absf(vx) < 0.01:                   # standing / braking: only the angle of the front wheels (the brake holds)
				m.bremsen = true
				vx = 1.0
			wz = vx * c.z / maxf(float(m.wende_radius()), 0.1)    # voller Einschlag = Wendekreis des Modells (Ackermann)
		_:
			wz = c.z * vmax / Vector2(rs * 0.5, spur * 0.5).length() * 0.8
	m.befehl = Vector3(vx, vz, wz)
	if sprung.turbo_t > 0.0:
		m.befehl = sprung.zaehmen(m.befehl)


class KiAus:
	## Fahrzeuge haben keine Gang-KI: dieselben Aufrufe wie roboter_ki_gang.gd, ohne Wirkung
	var lernen = null

	func setze_befehl(_c: Vector3) -> void:
		pass

	func step(_dt: float) -> void:
		pass

	func vorne_neigen() -> void:
		pass

	func info() -> Dictionary:
		return {"aus": true}

	func auffrischen() -> void:
		pass

	func steuern(_d: Dictionary) -> void:
		pass
