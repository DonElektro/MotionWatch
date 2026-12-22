extends SceneTree
## «Maggie und der Bergkristall», Einstieg (Spielprüfung 22.12.2026, Fund M1): zwischen dem Start bei der Alp Tschuggen und
## der Stelle, wo Maggie gräbt, stand der Weidezaun quer – der Test-Spieler lief dem Licht nach in den Zaun und kam in 103 s
## nicht hin. Jetzt hat der Zaun auf dem direkten Weg einen Durchgang (bergtal.gd WEIDE_LUECKEN).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/maggie_zaun_test.gd" -- --no-update --no-tour
## Geprüft: mit dem echten Stick des Spiels GERADEAUS zum Ziel (wie der Bot der Spielprüfung) kommt man bis zur Grabstelle
## (Phase «intro_dig»); der Durchgang liegt auf der Linie Start → Grabstelle; der Durchgang des Höhenwegs bleibt offen.
## Ende: «Maggie-Zaun-Test OK» oder «SCRIPT ERROR: Maggie-Zaun-Test: …».

const BT = preload("res://scripts/bergtal.gd")
const Welt = preload("res://scripts/maggie_welt.gd")

var errs: Array = []
var m = null
var s = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(sek: float) -> void:
	await create_timer(sek, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "maggie"
	return m.control(d)


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func tal(p: Vector3) -> Vector2:
	var l: Vector3 = s._bt().tal.to_local(p)
	return Vector2(l.x, l.z)


func _stick(dir: Vector3) -> void:
	"""the stick of the game towards a world direction (relative to the camera, like a player)"""
	var sp = s._spiel()
	if sp == null:
		return
	var yaw: float = s.cam_yaw
	var fwd := Vector3(-sin(yaw), 0, -cos(yaw))
	var rt := Vector3(cos(yaw), 0, -sin(yaw))
	dir.y = 0.0
	if dir.length() < 0.01:
		sp.test_mv = Vector2.ZERO
		return
	dir = dir.normalized()
	sp.test_mv = Vector2(dir.dot(fwd), dir.dot(rt))


func _lauf() -> void:
	# the passage lies on the straight line from the start to where Maggie digs (the fence: x from 0 at z 150 to −10 at z −70)
	var a := Welt.INTRO_SPOT
	var b := Welt.INTRO_DIG
	pruef(not (BT.WEIDE_LUECKEN as Array).is_empty(), "bergtal.gd: Durchgang im Weidezaun eingetragen")
	var lk: Vector2 = BT.WEIDE_LUECKEN[0][0]
	var q := Geometry2D.get_closest_point_to_segment(lk, a, b)
	pruef(lk.distance_to(q) < 1.0, "der Durchgang liegt auf dem direkten Weg Start → Grabstelle (%.1f m daneben)" % lk.distance_to(q))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	s = m.get("maggie")
	pruef(s != null, "Maggie-Geschichte da")
	if s == null:
		_ende()
		return
	c({"do": "start", "name": "Test"})
	var t := 0.0
	while t < 150.0 and str(s.phase) != "intro_walk":       # (the cards before: «Los»)
		await _warte(1.0)
		t += 1.0
		if s._card != null and is_instance_valid(s._card):
			c({"do": "los"})
	pruef(str(s.phase) == "intro_walk", "Einstieg: «Maggie folgen» (%s nach %.0f s)" % [str(s.phase), t])
	if str(s.phase) != "intro_walk":
		_ende()
		return
	await _warte(1.0)
	var bt = s._bt()
	# the fence itself: open at the passage and at the Höhenweg, closed in between
	var start: Vector2 = tal(s.spieler_pos())
	var ziel: Vector2 = tal(s._dig_p)
	pruef(ziel.distance_to(b) < 1.0 and start.distance_to(ziel) > 25.0, "Start %s, Grabstelle %s" % [str(start.snapped(Vector2(0.1, 0.1))), str(ziel.snapped(Vector2(0.1, 0.1)))])
	pruef(bt._near_way(-4.3, 57.6, 2.5), "der Durchgang beim Höhenweg West bleibt (dort steht kein Zaun)")
	# straight to the goal with the stick, like the bot of the Spielprüfung
	t = 0.0
	var best := 1.0e9
	while t < 90.0 and str(s.phase) == "intro_walk":
		if s._card != null and is_instance_valid(s._card):
			c({"do": "los"})
		var ng: Array = s._next_goal()
		if not ng.is_empty():
			_stick((ng[0] as Vector3) - s.spieler_pos())
		best = minf(best, tal(s.spieler_pos()).distance_to(ziel))
		await _warte(0.2)
		t += 0.2
	_stick(Vector3.ZERO)
	pruef(str(s.phase) != "intro_walk", "M1: geradeaus dem Licht nach kommt man zur Grabstelle (%.0f s, nächster Abstand %.1f m, Phase %s)" % [t, best, str(s.phase)])
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Maggie-Zaun-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Maggie-Zaun-Test: " + str(e))
		print("SCRIPT ERROR: Maggie-Zaun-Test: %d Fehler" % errs.size())
		quit(1)
