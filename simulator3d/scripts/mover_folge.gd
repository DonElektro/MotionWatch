extends RefCounted
## «🎒 Folge mir» (MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026): was der Simulator dafür rechnet – ein Kind von main
## (main.mfolge), ohne eigenes Bild.
##   * pose(): world_reply «mover_pose» {x, y (m ab dem Startpunkt: x rechts, y vorwärts in Startrichtung), yaw (Grad, + = nach rechts
##     gedreht), odo (gefahrene Meter), blocked (an einem Hindernis weggeschoben), pitch / roll (Grad, + = Nase hoch / rechte Seite hoch),
##     obst [links, Mitte, rechts] (freie Meter vor dem Rover, Abstandssensoren ±30°, höchstens 4 m; Personen zählen nicht),
##     load_kg, stall (der Motor schafft die Last an dieser Steigung nicht), vmax (m/s bei vollen Ketten), track (Spurbreite m)}.
##   * limit(v): Last richtig rechnen (Besitzer: «Last über 40 kg», heutiger Motortreiber zu schwach): Masse = Rover + Last, Kraft am
##     Hang m·g·(sin θ + c_rr·cos θ); mehr als der Motor kann = steht (stall), sonst Tempo höchstens Leistung / Kraft.
##   * Fahrzeug: MoveEye schickt im Zustand «follow» {on, vehicle (mover | quad), v (m/s), w (rad/s, + = rechts), st}. Ist «quad»
##     gewählt und hat sich der Quad des Roboter-Labors mit main.quad_hook = Callable(v: float, w: float) angemeldet, bekommt ER
##     die Befehle und der Mover steht; ohne angebundenen Quad steht der Mover auch (Prüfung G8, 22.12.2026: nie still der Mover an seiner
##     Stelle; Hinweis in der Statuszeile, MoveEye sperrt «Quad» bis mover_pose «quad» = true). Schnittstelle für den Quad: gleiche
##     Fahrbefehle v / w wie der Mover. «full» im Zustand = Höchsttempo von «Folge mir»: tempo() -> main.mover_speed().
##     mover_pose dazu: hand (im Simulator selbst gefahren – MoveEye pausiert «Folge mir»), quad (der Quad ist angebunden).
##   * Test-Steuerung {"action": "folge_test", "do": "wahr" | "gehe" | "hindernis" | "last" | "weg"} (main_steuerung.gd) für
##     werkzeuge/folge_mir_sim_test.py: wo die eigene Figur relativ zum Rover ist, die Figur einen Weg gehen lassen (gleichmässig,
##     um Hindernisse herum wie eine Person: main.keep_out), ein Hindernis vor den Rover, Last / Motor.
## Test: werkzeuge/folge_mir_test.gd

const RUMPF_KG := 12.0                 # the rover itself (chassis, battery, MoveEye)
const G := 9.81
const C_RR := 0.08                     # rolling resistance on a trail (gravel, grass)
const MOTOREN := {"heute": {"f": 120.0, "p": 60.0}, "stark": {"f": 450.0, "p": 300.0}}   # N at most, W - «heute» = today's motor driver (TB6612)
const SENS_MAX := 4.0
const SENS_WINKEL := [-30.0, 0.0, 30.0]
const LAENGE_HALB := 0.4               # m from the middle to the front

var main
var odo := 0.0
var blocked := false
var stall := false
var _hinweis_t := 0.0
var _quad_t := -99.0


func _init(m) -> void:
	main = m


func reset() -> void:
	odo = 0.0
	blocked = false
	stall = false


func _fwd(yaw: float) -> Vector3:
	return Vector3(-sin(yaw), 0, -cos(yaw))


func _right(yaw: float) -> Vector3:
	return Vector3(cos(yaw), 0, -sin(yaw))


func neigung() -> Vector2:
	"""(pitch, roll) in degrees from the ground under the rover"""
	var p: Vector3 = main.rig.position
	var f := _fwd(main.rig.rotation.y)
	var r := _right(main.rig.rotation.y)
	var a := 0.4
	var b := 0.3
	var dp: float = main.ground_y(p.x + f.x * a, p.z + f.z * a) - main.ground_y(p.x - f.x * a, p.z - f.z * a)
	var dr: float = main.ground_y(p.x + r.x * b, p.z + r.z * b) - main.ground_y(p.x - r.x * b, p.z - r.z * b)
	return Vector2(rad_to_deg(atan2(dp, 2.0 * a)), rad_to_deg(atan2(dr, 2.0 * b)))


func sensoren() -> Array:
	"""[left, middle, right]: free metres ahead from the front of the rover (things only for people do not count)"""
	var p := Vector2(main.rig.position.x, main.rig.position.z)
	var yaw: float = main.rig.rotation.y
	var out := []
	for wdeg in SENS_WINKEL:
		var y2: float = yaw - deg_to_rad(wdeg)
		var d := Vector2(-sin(y2), -cos(y2))
		var free := SENS_MAX
		var s := LAENGE_HALB
		while s <= SENS_MAX + LAENGE_HALB:
			var q := p + d * s
			var hit := false
			for o in main._ob_near(q):
				if not bool(o.get("po", false)) and float(main._ob_closest(o, q)[1]) < 0.05:
					hit = true
					break
			if hit:
				free = maxf(0.0, s - LAENGE_HALB)
				break
			s += 0.1
		out.append(snappedf(free, 0.01))
	return out


func pose():
	"""world_reply «mover_pose» (null when the mover is off)"""
	if not main.mover_on or main.rig == null:
		return null
	var hp: Vector3 = main.home_pos
	var hy: float = main.home_yaw
	var d: Vector3 = main.rig.position - hp
	var n := neigung()
	return {"x": snappedf(d.dot(_right(hy)), 0.01), "y": snappedf(d.dot(_fwd(hy)), 0.01),
			"yaw": snappedf(wrapf(rad_to_deg(hy - main.rig.rotation.y), -180.0, 180.0), 0.1), "odo": snappedf(odo, 0.01),
			"blocked": blocked, "pitch": snappedf(n.x, 0.1), "roll": snappedf(n.y, 0.1), "obst": sensoren(),
			"load_kg": snappedf(float(main.mover_last), 0.1), "stall": stall, "vmax": snappedf(float(main.mover_speed()), 0.01), "track": 0.74,
			"hand": bool(main.pad_on), "quad": main.quad_hook.is_valid()}


func tempo() -> float:
	"""«🎒 Folge mir» fährt (frisch, nicht pausiert): sein Höchsttempo in m/s (MoveEye «full» = fm_vmax, 0,3 … 1,4 = höchstens
	Schritttempo) – main.mover_speed() nimmt es als Tempo bei vollen Ketten; sonst 0 = der eingestellte Wert gilt"""
	var f = main.mw.get("follow", null)
	if typeof(f) != TYPE_DICTIONARY or main.now() - main.mw_t > 2.5 or not bool(f.get("on", false)):
		return 0.0
	if str(f.get("st", "")) == "paused" or not f.has("full"):
		return 0.0
	return clampf(float(f.get("full", 0.0)), 0.3, 1.4)


func folgen() -> Dictionary:
	"""MoveEye's state «follow» (fresh only): {on, vehicle, v, w, st}"""
	var f = main.mw.get("follow", null)
	if typeof(f) != TYPE_DICTIONARY or main.now() - main.mw_t > 2.5:
		return {"on": false}
	if bool(f.get("on", false)) and str(f.get("vehicle", "")) == "quad" and not main.quad_hook.is_valid() and main.now() - _quad_t > 20.0:
		_quad_t = main.now()
		main.start_info = "🎒 " + main.T.t("Folge mir: der Quad folgt im Roboter-Labor – er ist noch nicht angebunden, der Mover bleibt stehen")
	return f


func limit(v: float, dt: float) -> float:
	"""the speed the motor can give with the load on this slope (v in m/s, + = forward); sets «stall»"""
	var m := RUMPF_KG + maxf(0.0, float(main.mover_last))
	var mot: Dictionary = MOTOREN.get(str(main.mover_motor), MOTOREN["heute"])
	var th := deg_to_rad(neigung().x) * (1.0 if v >= 0.0 else -1.0)      # uphill in the direction of travel = positive
	var f_need := m * G * (sin(th) + C_RR * cos(th))
	stall = absf(v) > 0.02 and f_need > float(mot["f"])
	if stall:
		if main.now() - _hinweis_t > 5.0:
			_hinweis_t = main.now()
			main.start_info = "🎒 " + main.T.t("Mover: zu schwer für diese Steigung – der Motor schafft es nicht")
		return 0.0
	if f_need <= 1.0:
		return v
	var vl := float(mot["p"]) / f_need
	return clampf(v, -vl, vl)


var _test_obs := []                    # obstacles put by «folge_test» (ids in main.obstacles)
var _gehe := {}                        # «folge_test» gehe: {"pts": [Vector3 world], "t0", "v"} - the figure walks it (moved at every «wahr»)


func _welt(x: float, y: float) -> Vector3:
	"""a point of the pose frame (x right, y forward of the start) in the world"""
	var p: Vector3 = main.home_pos + _right(main.home_yaw) * x + _fwd(main.home_yaw) * y
	return Vector3(p.x, main.ground_y(p.x, p.z), p.z)


func _pose_xy(w: Vector3) -> Array:
	var d: Vector3 = w - main.home_pos
	return [snappedf(d.dot(_right(main.home_yaw)), 0.01), snappedf(d.dot(_fwd(main.home_yaw)), 0.01)]


func _gehe_tick(ex) -> bool:
	"""move the figure along the walk of «gehe» (time since the start × speed) -> true while it walks"""
	if _gehe.is_empty():
		return false
	var pts: Array = _gehe["pts"]
	var nw: float = main.now()                           # walks in step with the test: a late answer (busy computer) does not let it run away
	_gehe["s"] = float(_gehe.get("s", 0.0)) + float(_gehe["v"]) * clampf(nw - float(_gehe.get("tl", nw)), 0.0, 0.25)
	_gehe["tl"] = nw
	var s: float = float(_gehe["s"])
	var i := 0
	while i < pts.size() - 1:
		var seg: float = (pts[i] as Vector3).distance_to(pts[i + 1])
		if s <= seg:
			break
		s -= seg
		i += 1
	var at: Vector3 = pts[pts.size() - 1]
	var walking := i < pts.size() - 1
	if walking:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		at = a + (b - a).normalized() * s
		ex.person.yaw = atan2(-(b.x - a.x), -(b.z - a.z))
	ex.person.place(at)
	if not walking:
		_gehe["done"] = true
	return walking


func control(d: Dictionary) -> Dictionary:
	"""{"action": "folge_test", "do": …} - only for the test (werkzeuge/folge_mir_sim_test.py):
	  wahr: the truth - the rover pose and where the own figure (Erkunden als Person) is, seen from the rover {rel: [bearing°, m]}
	  hindernis {ahead, side, r}: a round obstacle ahead m in front of the rover (side m to the right)
	  weg: the obstacles of the test away · last {kg, motor}: the load and the motor"""
	var a := str(d.get("do", "wahr"))
	if a == "last":
		main.mover_last = clampf(float(d.get("kg", main.mover_last)), 0.0, 80.0)
		if d.has("motor"):
			main.mover_motor = "stark" if str(d["motor"]) == "stark" else "heute"
		return {"ok": true, "kg": main.mover_last, "motor": main.mover_motor}
	if a == "hindernis":
		var p: Vector3 = main.rig.position
		var y: float = main.rig.rotation.y
		var c: Vector3 = p + _fwd(y) * float(d.get("ahead", 2.0)) + _right(y) * float(d.get("side", 0.0))
		var r := clampf(float(d.get("r", 0.5)), 0.1, 3.0)
		_test_obs.append(main.obstacles.size())
		main.add_obstacle(Vector3(c.x, 0, c.z), r)
		return {"ok": true, "n": _test_obs.size()}
	if a == "gehe":                                  # {pts: [[x, y] …] pose frame, v m/s}
		var ex0 = main.explore
		if ex0 == null:
			return {"ok": false, "error": "no explore"}
		if not ex0.person_on():
			ex0.set_person(true)
		if not ex0.person_on():
			return {"ok": false, "error": "the figure cannot walk now"}
		var pts := []
		for q in d.get("pts", []):
			if typeof(q) == TYPE_ARRAY and (q as Array).size() >= 2:
				pts.append(_welt(float(q[0]), float(q[1])))
		if pts.size() < 2:
			return {"ok": false, "error": "a walk needs two points"}
		_gehe = {"pts": pts, "t0": main.now(), "v": clampf(float(d.get("v", 1.2)), 0.2, 3.0), "done": false}
		_gehe_tick(ex0)
		return {"ok": true}
	if a == "weg":
		for i in _test_obs:
			if int(i) < main.obstacles.size():
				main.obstacles[int(i)]["r"] = 0.0
				main.obstacles[int(i)]["c"] = Vector2(9999, 9999)
		_test_obs.clear()
		return {"ok": true}
	var out := {"ok": true, "mover": main.mover_on, "pose": pose(), "follow": folgen()}
	var ex = main.explore
	if ex != null and ex.person != null and ex.person_on():
		out["walks"] = _gehe_tick(ex)
		out["walk_done"] = bool(_gehe.get("done", false))
	if ex != null and ex.person != null and ex.person.actor != null and is_instance_valid(ex.person.actor) and ex.person_on():
		out["you"] = _pose_xy(ex.person.actor.global_position)
		var v: Vector3 = ex.person.actor.global_position - main.rig.global_position
		var y2: float = main.rig.rotation.y
		var fx := v.dot(_fwd(y2))
		var rx := v.dot(_right(y2))
		out["rel"] = [snappedf(rad_to_deg(atan2(rx, fx)), 0.1), snappedf(Vector2(v.x, v.z).length(), 0.01)]
		out["person_y"] = snappedf(ex.person.actor.global_position.y, 0.01)
	return out
