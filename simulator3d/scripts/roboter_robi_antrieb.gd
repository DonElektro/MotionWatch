extends "res://scripts/roboter_klassisch_bewegung.gd"
## Roboter-Labor «Robi» (Nr. robi-1): die Zwischenschicht. Das Labor, die Steuerung und die Höhle sprechen mit ihr wie mit jeder
## anderen «bew» (mode, gang, cmd, tempo, set_goal, start_gang, start_ablauf, stop, step …); innen rechnen
##   roboter_robi_bewegung.gd   Gleichgewicht, Stehen, Gehen, Ausfallschritt (gehen, soll_v, stell_auf, step, umgefallen, phase, grund)
##   roboter_robi_aufstehen.gd  nach einem Sturz aufstehen (start, step, fertig, gescheitert, phase, uebergib) - fehlt die Datei, bleibt er liegen
## Hier selbst: Fahrbefehl -> Soll-Tempo (sanft), Ziel anlaufen, Winken und Umschauen im Stand, Blick des Kopfs, Regler von Hand,
## Stösse zum Ausprobieren (die einzige Kraft von aussen: sie wirft ihn, sie hält ihn nie).
## Neu hingestellt wird er, sobald das Modell place() gezählt hat (roboter_robi_labor.gd gesetzt) - egal wer das war.

const BEWEGUNG = preload("res://scripts/roboter_robi_bewegung.gd")
const AUFSTEHEN := "res://scripts/roboter_robi_aufstehen.gd"
const POSEN_R := [["stehen", "Stehen"]]
const GAENGE_R := [["gehen", "Gehen"]]
const ABLAEUFE_R := [["winken", "Winken"], ["umschauen", "Umschauen"], ["aufstehen", "Aufstehen"]]
const TEMPO := [0.1, 0.6]              # m/s Regler (vorwärts)
const FLOTT_R := 1.25                  # Power-Mode: so viel schneller geht er (gehen, nicht rennen)
const V_MAX := [0.6, 0.7]              # m/s höchstens vorwärts (normal, Power-Mode)
const ANTEIL_ZURUECK := 0.75           # rückwärts, seitwärts: dieser Anteil des Tempos
const ANTEIL_SEITE := 0.6
const DREHEN := 0.5                    # rad/s bei vollem Befehl
const SANFT := 0.8                     # m/s²
const STOSS_S := 0.1                   # s: so lange wirkt ein Stoss
const LIEGT_S := 0.6                   # s nach dem Sturz, dann steht er auf
const RUHE_S := 2.5                    # s nach dem Gehen: tritt er danach ohne Befehl, fängt er sich ab

var b = null                           # roboter_robi_bewegung.gd
var auf = null                         # roboter_robi_aufstehen.gd
var arm = Blick.new()                  # der Kopf (heisst wie der Kamera-Arm des Vierbeiners Pro: dieselben Wege für Stick und SpaceMouse)
var selbst_auf := true                 # Schalter «Steht selbst wieder auf»
var stoss_n := 25.0                    # N·s je Stoss-Knopf
var zustand := ""                      # "" (auf den Beinen) | liegt | steht_auf
var stuerze := 0
var umklappen := 0.0                   # (für roboter_labor.gd _move_text)
var hand := {}                         # Antrieb -> Winkel von Hand (Regler), bis «Stehen» oder «Stopp»
var gehalten := false
var _auf = null                        # der laufende Versuch aufzustehen
var _gescheitert := false
var _gesehen := -1
var _soll := Vector3.ZERO
var _liegt := 0.0
var _ruhe := 99.0
var _stoss := []                       # [Kraft, Rest s]
var _geste := ""
var _geste_t := 0.0
var _geste_k := 0.0                    # 0 … 1 weich hinein und hinaus
var _geste_w := {}


class Blick extends RefCounted:
	## Blick des Kopfs: x = links +, y = hoch + (°). art / fest / hebel: gleiche Namen wie roboter_pro_arm.gd
	var blick := Vector2.ZERO
	var art := "auto"
	var fest := false
	var hebel := "normal"
	var jetzt := Vector2.ZERO

	func hoeher(_grad: float) -> void:
		pass


func _init() -> void:
	tempo = 0.4
	gang = "gehen"
	gang_now = "gehen"
	if ResourceLoader.exists(AUFSTEHEN):
		auf = load(AUFSTEHEN)


func posen() -> Array:
	return POSEN_R


func gaenge() -> Array:
	return GAENGE_R


func ablaeufe() -> Array:
	return ABLAEUFE_R


func gang_werk() -> String:
	return "gehen"


func ring_methods() -> Array:
	return []


func kann_aufstehen() -> bool:
	return auf != null


func bereit() -> bool:
	return b != null and m != null and m.built_ok and m.gesetzt == _gesehen


func _hingestellt() -> void:
	"""just placed anew and a command comes before the next step: begin first, or that step would forget the command"""
	if m != null and m.built_ok and m.gesetzt != _gesehen:
		aufgestellt()


func im_stand() -> bool:
	return bereit() and zustand == "" and not b.umgefallen and str(b.phase) == "stand"


func laeuft() -> bool:
	return mode == "gang" and _soll.length() > 0.02


# ---- Befehle -----------------------------------------------------------------------------------------------------------------
func start_gang(_g: String) -> void:
	gang = "gehen"
	gang_now = "gehen"
	mode = "gang"
	seq_name = ""
	_geste = ""


func stop() -> void:
	mode = ""
	goal = null
	goal_reached = false
	plan = ""
	cmd = Vector3.ZERO
	seq_name = ""
	_geste = ""
	hand = {}


func set_power(on: bool) -> void:
	flott = FLOTT_R if on else 1.0


func pose(_name: String) -> Dictionary:
	return m.stand_winkel() if m != null else {}


func apply(d: Dictionary) -> void:
	"""a ready pose: arms, waist and head go there - the legs belong to the balance"""
	hand = {}
	var beine: bool = m.hold
	for k in d:
		if beine or not str(k).left(2) in m.TEILE_BEIN:
			m.set_target(k, float(d[k]))


func von_hand(id: String) -> void:
	"""slider of a drive: it stays there"""
	_hingestellt()
	_geste = ""
	hand[id] = null


func start_ablauf(name: String) -> void:
	_hingestellt()
	if name == "aufstehen":
		if zustand == "liegt":
			_aufstehen()
		return
	if not name in ["winken", "umschauen"] or zustand != "":
		return
	goal = null
	cmd = Vector3.ZERO
	mode = "ablauf"                                        # (he stops first, then he waves: _gesten)
	seq_name = name
	_geste = name
	_geste_t = 0.0


func stossen(woher: String, ns := -1.0) -> void:
	"""a push of ns N·s against the trunk; woher: vorne | hinten | links | rechts (the side it comes from, seen from him)"""
	_hingestellt()
	if not bereit():
		return
	var x: Vector3 = m.body_xf().basis.x
	x = Vector3(x.x, 0, x.z).normalized()
	var z := x.cross(Vector3.UP)
	var r: Vector3 = {"vorne": -x, "hinten": x, "links": z, "rechts": -z}.get(woher, Vector3.ZERO)
	_stoss.append([r * clampf(ns if ns >= 0.0 else stoss_n, 0.0, 200.0) / STOSS_S, STOSS_S])


func aufgestellt() -> void:
	"""stands upright at root_xf: everything starts anew"""
	b = BEWEGUNG.new(m)
	m.eigene_lage = true
	b.stell_auf()
	m.eigene_lage = false
	_gesehen = m.gesetzt
	zustand = ""
	_soll = Vector3.ZERO
	_liegt = 0.0
	_ruhe = 99.0
	_stoss = []
	_geste = ""
	_geste_k = 0.0
	hand = {}
	arm.jetzt = Vector2.ZERO


func aufstehen_laeuft() -> bool:
	return zustand == "steht_auf"


# ---- jeden Physik-Schritt ----------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if m == null or not m.built_ok or dt <= 0.0:
		return
	if m.hold:
		_festhalten()
		return
	if gehalten:                                               # let go: he stands on the ground below
		gehalten = false
		var o: Vector3 = m.body_xf().origin
		var x: Vector3 = m.body_xf().basis.x
		var h: Dictionary = m.strahl(o + Vector3(0, 0.2, 0), o - Vector3(0, 3.0, 0))
		m.root_xf = Transform3D(Basis(Vector3.UP, atan2(-x.z, x.x)), h["position"] if not h.is_empty() else o - Vector3(0, 0.9, 0))
		aufgestellt()
	if b == null or m.gesetzt != _gesehen:
		aufgestellt()
	for id in hand:                                            # what the slider wants now
		hand[id] = float(m.servos[m.servo_index(id)]["target"]) if hand[id] == null else hand[id]
	match zustand:
		"":
			_fahren(dt)
			b.step(dt)
			if b.umgefallen:
				_gestuerzt()
			else:
				_gesten(dt)
				_blicken(dt)
				for id in hand:
					if not str(id).left(2) in m.TEILE_BEIN:
						m.set_target(id, float(hand[id]))
		"liegt":
			_liegt += dt
			if selbst_auf and _liegt > LIEGT_S and not (auf != null and _gescheitert):
				_aufstehen()
		"steht_auf":
			_auf.step(dt)
			if _auf.fertig:
				_uebergeben()
			elif _auf.gescheitert:
				_gescheitert = true
				zustand = "liegt"
	stuetz_fuesse = m.feet_on_ground().size()
	for q in _stoss:
		(m.bodies[m.rumpf]["rb"] as RigidBody3D).apply_central_force(q[0] * minf(1.0, float(q[1]) / dt))
		q[1] = float(q[1]) - dt
	_stoss = _stoss.filter(func(q): return float(q[1]) > 1e-6)


func _fahren(dt: float) -> void:
	"""drive command -> speed for the balance: x forward, z to the right (m/s), y turn (rad/s, + left)"""
	var want := cmd if mode == "gang" else Vector3.ZERO
	if goal != null and want == Vector3.ZERO and mode == "gang":
		want = _plan_goal()
	var v: float = tempo * flott
	var soll := Vector3(want.y * v * (1.0 if want.y > 0.0 else ANTEIL_ZURUECK), want.z * DREHEN * clampf(v / 0.4, 0.6, 1.2), -want.x * v * ANTEIL_SEITE)
	var vm: float = V_MAX[1 if flott > 1.0 else 0]
	soll = Vector3(clampf(soll.x, -vm * ANTEIL_ZURUECK, vm), clampf(soll.y, -0.8, 0.8), clampf(soll.z, -vm * ANTEIL_SEITE, vm * ANTEIL_SEITE))
	_soll = Vector3(move_toward(_soll.x, soll.x, SANFT * dt), move_toward(_soll.y, soll.y, 1.5 * dt), move_toward(_soll.z, soll.z, SANFT * dt))
	drive = want.y
	side = want.x
	turn = want.z
	var geht := soll != Vector3.ZERO or _soll.length() > 0.05
	b.gehen = geht
	b.soll_v = _soll if geht else Vector3.ZERO
	_ruhe = 0.0 if geht else _ruhe + dt


func _plan_goal() -> Vector3:
	"""[strafe, forward, turn] to the goal; behind him he turns on the spot first"""
	var X: Transform3D = m.body_xf()
	var hd := Vector3(X.basis.x.x, 0, X.basis.x.z).normalized()
	var to: Vector3 = (goal as Vector3) - X.origin
	to.y = 0.0
	var weit := to.length()
	if weit < 0.20 or goal_reached:
		goal_reached = true
		plan = "angekommen"
		return Vector3.ZERO
	var vor := to.dot(hd)
	var links := to.dot(Vector3(hd.z, 0, -hd.x))
	var err := atan2(links, vor)
	if weit < 0.7:
		plan = "seitwaerts"
		var v := Vector2(links, vor).normalized() * clampf(weit / 0.5, 0.4, 1.0)
		return Vector3(v.x, v.y, 0.0)
	if absf(err) > deg_to_rad(50.0):
		plan = "drehen"
		return Vector3(0, 0, signf(err))
	plan = "kurve"
	return Vector3(0, clampf(weit / 1.0, 0.4, 1.0) * (1.0 - 0.5 * minf(1.0, absf(err))), clampf(err / 0.5, -1.0, 1.0))


func _gestuerzt() -> void:
	zustand = "liegt"
	stuerze += 1
	_liegt = 0.0
	_gescheitert = false
	goal = null
	mode = ""
	seq_name = ""
	_geste = ""
	_geste_k = 0.0
	hand = {}
	_beine_lage()


func _beine_lage() -> void:
	"""the legs hold their angles (no more balance torques)"""
	for s in m.bein:
		m.bein[s]["art"] = "lage"
		m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
		for si in m.bein[s]["si"]:
			m.servos[si]["cmd"] = m.servos[si]["angle"]
			m.servos[si]["target"] = m.servos[si]["angle"]


func _aufstehen() -> void:
	if auf == null:
		return
	_auf = auf.new(m)
	_auf.start()
	_gescheitert = false
	zustand = "steht_auf"


func _uebergeben() -> void:
	zustand = ""
	_auf.uebergib(b) if _auf.has_method("uebergib") else b.uebernimm()
	_soll = Vector3.ZERO
	_ruhe = 99.0
	_auf = null


func _festhalten() -> void:
	"""«Festhalten»: the pelvis hangs in the air, every drive goes to its slider"""
	if not gehalten:
		gehalten = true
		_beine_lage()
		zustand = ""


# ---- Arme und Kopf ---------------------------------------------------------------------------------------------------------------
func _gesten(dt: float) -> void:
	"""waving and looking round, only while he stands; ends by itself or as soon as he walks"""
	var an := _geste != "" and im_stand() and _ruhe > 0.3
	if an:
		_geste_t += dt
		var t := _geste_t
		if _geste == "winken":                                 # the right arm up, the forearm swings
			_geste_w = {"skr": 95.0, "sxr": 38.0, "elr": 82.0, "szr": 26.0 * sin(TAU * 1.1 * t), "hdr": 0.0, "ay": -12.0, "ah": 6.0}
			if t > 4.2:
				_geste = ""
		else:                                                  # head and trunk: left, right, up, middle
			var w := sin(TAU * t / 6.0)
			_geste_w = {"ay": 72.0 * w, "tz": 24.0 * w, "ah": 14.0 * sin(TAU * t / 3.0), "skl": -8.0 * w, "skr": 8.0 * w}
			if t > 6.0:
				_geste = ""
		if _geste == "" and mode == "ablauf":
			mode = ""
			seq_name = ""
	_geste_k = move_toward(_geste_k, 1.0 if an else 0.0, dt / 0.9)
	if _geste_w.is_empty():
		return
	var k := _geste_k * _geste_k * (3.0 - 2.0 * _geste_k)
	var ruhe: Dictionary = m.stand_winkel()
	for id in _geste_w:
		if not id in ["ay", "ah"]:                             # (the head: _blicken)
			m.set_target(id, lerpf(float(ruhe[id]), float(_geste_w[id]), k))
	if _geste_k <= 0.0:
		_geste_w = {}


func _blicken(dt: float) -> void:
	arm.jetzt = arm.jetzt.move_toward(arm.blick, 140.0 * dt)
	var z: Vector2 = arm.jetzt
	if _geste_w.has("ay"):
		z = z.lerp(Vector2(_geste_w["ay"], _geste_w["ah"]), _geste_k)
	if not hand.has("ay"):
		m.set_target("ay", z.x)
	if not hand.has("ah"):
		m.set_target("ah", z.y)


# ---- was macht er ------------------------------------------------------------------------------------------------------------------
static func uebersetzt(T, t: String) -> String:
	"""«Stufe zu hoch (12 cm)»: the numbers are put in after the translation"""
	var re := RegEx.new()
	re.compile("\\d+")
	var zahlen := re.search_all(t).map(func(x): return int(x.get_string()))
	if zahlen.is_empty():
		return T.t(t)
	var muster: String = T.t(re.sub(t, "%d", true))
	return muster % zahlen if muster.count("%d") == zahlen.size() else t


func hinweis(T) -> String:
	"""his state in words, "" = nothing special"""
	match zustand:
		"steht_auf":
			return T.t("Steht auf") + (" · " + uebersetzt(T, str(_auf.phase)) if _auf != null and str(_auf.phase) != "" else "")
		"liegt":
			if _gescheitert:
				return T.t("Umgefallen, er kommt nicht hoch: «Neu aufstellen» (R)")
			return T.t("Umgefallen") + ("" if auf != null and selbst_auf else ": " + T.t("«Neu aufstellen» (R)"))
	if not bereit():
		return ""
	var g = b.get("grund")
	if g != null and str(g) != "":
		return uebersetzt(T, str(g))
	if str(b.phase) != "stand" and _ruhe > RUHE_S:
		return T.t("Fängt sich ab")
	return ""


func werte() -> Dictionary:
	return {"zustand": zustand, "phase": str(b.phase) if b != null else "", "grund": str(b.get("grund")) if b != null and b.get("grund") != null else "", "stuerze": stuerze,
			"selbst_auf": selbst_auf, "kann_aufstehen": kann_aufstehen(), "soll": [_soll.x, _soll.y, _soll.z], "blick": [arm.blick.x, arm.blick.y], "stoss_n": stoss_n}
