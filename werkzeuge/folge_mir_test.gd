extends SceneTree
## Test «🎒 Folge mir» im Simulator (mover_folge.gd, MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/folge_mir_test.gd" -- --no-update --no-tour
## Prüft:
##   1. world_reply «mover_pose»: null ohne Mover; mit Mover x / y / yaw / odo / pitch / roll / obst / load_kg / stall / vmax / track
##   2. Neigung aus dem Boden (eigener Boden main.ground_fn): bergauf vorne = pitch +, rechte Seite höher = roll +
##   3. Abstandssensoren: frei = 4 m, ein Hindernis 2 m vor der Mitte (r 0,5) = Mitte ~1,1 m, seitlich nur links / rechts
##   4. Fahren: x / y / yaw / odo stimmen (vorwärts, nach rechts drehen = yaw +)
##   5. Last: 60 kg mit dem heutigen Motor an 15° = steht («stall»), mit dem starken Motor fährt er; 0 kg flach wie bisher
##   6. Fahrzeug: «follow» vehicle quad + angemeldeter Quad (quad_hook) -> er bekommt v / w, der Mover steht; «mover» fährt der Mover;
##      Quad gewählt, keiner angemeldet: der Mover bleibt stehen (Prüfung G8, 22.12.2026); mover_pose hand / quad
##   6b. Tempo: solange «Folge mir» fährt, gilt «full» (fm_vmax, höchstens 1,4 m/s) als Tempo bei vollen Ketten, danach der alte Wert
##   7. Test-Steuerung «folge_test» (last, hindernis, weg, wahr) und die Einstellungen «Last auf dem Mover» / «Motor des Movers» (gespeichert)
## Ende: «Folge-mir-Test OK» oder «SCRIPT ERROR: Folge-mir-Test: …» (Exit-Code 0 / 1).

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(f: Callable, max_s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while not bool(f.call()):
		if Time.get_ticks_msec() - t0 > int(max_s * 1000.0):
			return false
		await process_frame
	return true


var stall_seen := false


var fahrt_s := 0.0


func _tempo() -> float:
	"""m/s der letzten Fahrt ab der Ausgangslage. 23.12.2026: Weg durch die wirklich gefahrene Zeit – der Mover rechnet mit der echten
	Zeit zwischen seinen Bildern (main._drive_t), ein Hänger des Rechners machte den Weg länger als «1 s»"""
	return main.rig.position.length() / maxf(fahrt_s, 0.01)


func _fahre(l: float, r: float, s: float, follow = null) -> void:
	var t0 := Time.get_ticks_msec()
	stall_seen = false
	fahrt_s = 0.0
	var tv: float = main._drive_t
	# 23.12.2026: s Sekunden, die der Mover wirklich fährt, nicht der Uhr: dauerte ein Bild länger als s, war die Zeit um, bevor er sich
	# überhaupt bewegt hatte (yaw 0.0)
	while fahrt_s < s and Time.get_ticks_msec() - t0 < 30000:
		main.mw["drive"] = {"l": l, "r": r}
		if follow != null:
			main.mw["follow"] = follow
		main.mw_t = main.now()
		await process_frame
		if main.mfolge != null and main.mfolge.stall:
			stall_seen = true
		fahrt_s += clampf(main._drive_t - tv, 0.0, 1.0)
		tv = main._drive_t
	main.mw["drive"] = {"l": 0.0, "r": 0.0}
	main.mw.erase("follow")
	await wait(0.2)


func _run() -> void:
	await _bis(func(): return main.rig != null and main.chassis != null and main.scene != "", 30.0)
	await wait(0.5)
	main.eco_idle = false
	main.set_scene("camping")
	await _bis(func(): return main.scene == "camping", 30.0)
	await wait(0.5)
	main.clear_obstacles()
	main.home_pos = Vector3.ZERO
	main.home_yaw = 0.0
	main.ground_fn = func(_x, _z): return 0.0
	# ---- 1. mover_pose ----
	main.set_mover(false)
	await wait(0.2)
	ok("ohne Mover: mover_pose = null", main.world_reply().get("mover_pose", 0) == null)
	main.set_mover(true)
	main.mover_home()
	main.mover_max = 0.8
	await _fahre(0.0, 0.0, 0.2)
	var p = main.world_reply().get("mover_pose", null)
	ok("mit Mover: mover_pose mit allen Feldern", typeof(p) == TYPE_DICTIONARY and p.has_all(["x", "y", "yaw", "odo", "blocked", "pitch", "roll", "obst", "load_kg", "stall", "vmax", "track"]))
	ok("flach: pitch 0, roll 0, frei 4 m", typeof(p) == TYPE_DICTIONARY and absf(float(p["pitch"])) < 0.5 and absf(float(p["roll"])) < 0.5 and p["obst"] == [4.0, 4.0, 4.0])
	# ---- 2. Neigung ----
	main.ground_fn = func(_x, z): return -0.3 * z            # vorne (−z) bergauf
	main.mover_home()
	var n: Vector2 = main.mfolge.neigung()
	ok("bergauf vorne: pitch ~ +16,7° (%.1f)" % n.x, absf(n.x - 16.7) < 0.5 and absf(n.y) < 0.5)
	main.ground_fn = func(x, _z): return 0.2 * x             # rechts höher
	main.mover_home()
	n = main.mfolge.neigung()
	ok("rechte Seite höher: roll ~ +11,3° (%.1f)" % n.y, absf(n.y - 11.3) < 0.5 and absf(n.x) < 0.5)
	main.ground_fn = func(_x, _z): return 0.0
	main.mover_home()
	# ---- 3. Abstandssensoren ----
	var r: Dictionary = main.mfolge.control({"do": "hindernis", "ahead": 2.0, "side": 0.0, "r": 0.5})
	var ob: Array = main.mfolge.sensoren()
	print("  Sensoren mit Hindernis vorne: ", ob)
	ok("Hindernis 2 m vor der Mitte: Mitte ~1,1 m frei, Seiten mehr", r.get("ok", false) and absf(float(ob[1]) - 1.1) < 0.15 and float(ob[0]) > float(ob[1]) and float(ob[2]) > float(ob[1]))
	main.mfolge.control({"do": "weg"})
	ok("Hindernis weg: wieder frei", main.mfolge.sensoren() == [4.0, 4.0, 4.0])
	main.mfolge.control({"do": "hindernis", "ahead": 1.6, "side": -1.0, "r": 0.3})
	ob = main.mfolge.sensoren()
	ok("Hindernis links vorne: nur links", float(ob[0]) < 3.0 and float(ob[2]) == 4.0)
	main.mfolge.control({"do": "weg"})
	# ---- 4. Fahren ----
	main.mover_home()
	await _fahre(0.0, 0.0, 0.3)
	main.mfolge.reset()
	var tf := Time.get_ticks_msec()
	while main.mfolge.odo < 0.6 and Time.get_ticks_msec() - tf < 8000:     # (frames come late on a busy computer: by the way, not the time)
		main.mw["drive"] = {"l": 1.0, "r": 1.0}
		main.mw_t = main.now()
		await process_frame
	main.mw["drive"] = {"l": 0.0, "r": 0.0}
	await wait(0.2)
	p = main.mfolge.pose()
	print("  vorwärts: ", p)
	ok("vorwärts: y > 0, x ~0, yaw ~0, odo ~ y", float(p["y"]) > 0.55 and absf(float(p["x"])) < 0.05 and absf(float(p["yaw"])) < 1.0 and absf(float(p["odo"]) - float(p["y"])) < 0.1)
	await _fahre(0.5, -0.5, 0.6)
	p = main.mfolge.pose()
	ok("links schneller = nach rechts gedreht (yaw > 0: %.1f)" % float(p["yaw"]), float(p["yaw"]) > 10.0)
	# ---- 5. Last ----
	main.ground_fn = func(_x, z): return -tan(deg_to_rad(15.0)) * z
	main.mover_home()
	main.mover_last = 60.0
	main.mover_motor = "heute"
	var y0: float = main.rig.position.z
	await _fahre(1.0, 1.0, 0.8)
	ok("60 kg, heutiger Motor, 15° bergauf: steht (stall)", absf(main.rig.position.z - y0) < 0.05 and stall_seen)
	main.mover_motor = "stark"
	main.mover_home()
	await _fahre(1.0, 1.0, 0.8)
	ok("starker Motor: fährt den Hang hinauf", main.rig.position.z < y0 - 0.3 and not main.mfolge.stall)
	main.mover_last = 0.0
	main.mover_motor = "heute"
	main.ground_fn = func(_x, _z): return 0.0
	main.mover_home()
	await _fahre(1.0, 1.0, 1.0)
	ok("0 kg flach: Tempo wie bisher (0,8 m/s): %.2f" % _tempo(), main.rig.position.length() > 0.6 and absf(_tempo() - 0.8) < 0.08)
	# ---- 6. Fahrzeug ----
	var got := []
	main.quad_hook = func(v: float, w: float): got.append([v, w])
	main.mover_home()
	await _fahre(1.0, 1.0, 0.5, {"on": true, "vehicle": "quad", "v": 0.7, "w": -0.2, "st": "follow"})
	ok("Quad gewählt + angemeldet: er bekommt v / w, der Mover steht", got.size() > 3 and absf(float(got[-1][0]) - 0.7) < 0.001 and absf(float(got[-1][1]) + 0.2) < 0.001 and main.rig.position.length() < 0.02)
	got.clear()
	main.mover_home()
	await _fahre(1.0, 1.0, 0.5, {"on": true, "vehicle": "mover", "v": 0.7, "w": 0.0, "st": "follow"})
	ok("Mover gewählt: der Mover fährt, der Quad nicht", got.is_empty() and main.rig.position.length() > 0.2)
	main.quad_hook = Callable()
	main.mover_home()
	await _fahre(1.0, 1.0, 0.5, {"on": true, "vehicle": "quad", "v": 0.7, "w": 0.0, "st": "follow"})
	ok("Quad gewählt, aber keiner angemeldet: der Mover bleibt stehen (Prüfung G8)", main.rig.position.length() < 0.02)
	p = main.mfolge.pose()
	ok("mover_pose: hand = false, quad = false", p.has_all(["hand", "quad"]) and p["hand"] == false and p["quad"] == false)
	main.quad_hook = func(_v: float, _w: float): pass
	ok("Quad angemeldet: mover_pose quad = true", main.mfolge.pose()["quad"] == true)
	main.quad_hook = Callable()
	main.pad_on = true
	ok("im Simulator selbst gefahren: mover_pose hand = true (MoveEye pausiert «Folge mir»)", main.mfolge.pose()["hand"] == true)
	main.pad_on = false
	# ---- 6b. Tempo: solange «Folge mir» fährt, gilt sein Höchsttempo («full»), danach wieder der eingestellte Wert ----
	main.mover_max = 0.8
	var fo := {"on": true, "vehicle": "mover", "v": 1.0, "w": 0.0, "st": "follow", "full": 1.4}
	main.mw["follow"] = fo
	main.mw_t = main.now()
	ok("«Folge mir» fährt: Tempo bei vollen Ketten = 1,4 m/s (mover_pose vmax)", absf(main.mover_speed() - 1.4) < 0.001 and absf(float(main.mfolge.pose()["vmax"]) - 1.4) < 0.011)
	fo["full"] = 0.5
	ok("fm_vmax 0,5: Tempo 0,5", absf(main.mover_speed() - 0.5) < 0.001)
	fo["full"] = 9.0
	ok("nie über Schritttempo (9 -> 1,4)", absf(main.mover_speed() - 1.4) < 0.001)
	fo["st"] = "paused"
	ok("pausiert (von Hand): der eingestellte Wert", absf(main.mover_speed() - 0.8) < 0.001)
	fo["st"] = "follow"
	main.pad_on = true
	ok("im Simulator selbst gefahren: der eingestellte Wert", absf(main.mover_speed() - 0.8) < 0.001)
	main.pad_on = false
	fo["on"] = false
	ok("«Folge mir» aus: wieder der eingestellte Wert (0,8), nichts umgestellt", absf(main.mover_speed() - 0.8) < 0.001 and main.mover_max == 0.8)
	main.mover_home()
	await _fahre(1.0, 1.0, 1.0, {"on": true, "vehicle": "mover", "v": 1.4, "w": 0.0, "st": "follow", "full": 1.4})
	print("  1 s volle Ketten mit «Folge mir»: ", main.rig.position.length(), " m")
	ok("1 s volle Ketten mit «Folge mir»: ~1,4 m/s (mehr als 0,8, nie mehr als Schritttempo): %.2f" % _tempo(), main.rig.position.length() > 1.0 and absf(_tempo() - 1.4) < 0.14)
	main.mover_home()
	await _fahre(1.0, 1.0, 1.0)
	ok("danach ohne «Folge mir»: wieder 0,8 m/s: %.2f" % _tempo(), main.rig.position.length() > 0.6 and absf(_tempo() - 0.8) < 0.08)
	# ---- 7. Steuerung + Einstellungen ----
	r = main._control({"action": "folge_test", "do": "last", "kg": 45, "motor": "stark"})
	ok("folge_test last", r.get("ok", false) and main.mover_last == 45.0 and main.mover_motor == "stark")
	r = main._control({"action": "folge_test", "do": "wahr"})
	ok("folge_test wahr: pose", r.get("ok", false) and typeof(r.get("pose")) == TYPE_DICTIONARY)
	main._save_settings()
	var d = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	ok("gespeichert: mover_last / mover_motor", typeof(d) == TYPE_DICTIONARY and float(d.get("mover_last", -1)) == 45.0 and str(d.get("mover_motor", "")) == "stark")
	main.mover_last = 0.0
	main.mover_motor = "heute"
	main._load_settings()
	ok("geladen", main.mover_last == 45.0 and main.mover_motor == "stark")
	var src := FileAccess.get_file_as_string("res://scripts/main_einstellungen.gd")
	ok("Einstellungen unter «Mover»", src.find("\"mover_last\", \"Last auf dem Mover\"") >= 0 and src.find("\"mover_motor\", \"Motor des Movers\"") >= 0)
	main.mover_last = 0.0
	main.mover_motor = "heute"
	main._save_settings()
	main.set_mover(false)
	if errs.is_empty():
		print("Folge-mir-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Folge-mir-Test: ", ", ".join(errs))
		quit(1)
