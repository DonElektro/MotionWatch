extends SceneTree
## Test «Fahrwerk des Movers» (Wunsch des Besitzers 20.12.2026: geländegängig, 6 Ballonreifen an Wippen), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/mover_fahrwerk_test.gd" -- --no-update --no-tour
## Prüft:
##   1. ab Werk «6 Räder» (gespeicherte Wahl «Raupen» bleibt); Raupen unverändert (8 Räder, Stange bis zum Boden); Einstellung unter «Mover»
##   2. Schalter -> «6 Räder»: Raupen weg, 6 Räder (Ø 30 cm) da, Bodenfreiheit ~20 cm, Stange steht auf dem Rumpf, mind. 0,5 m,
##      Kamerahöhe über dem Boden bleibt main.mast_h
##   3. die Räder folgen dem Boden: Stufe unter dem Vorderrad (Hauptwippe dreht, Rumpf nickt), unter dem Mittelrad (Bogie
##      dreht, Vorderrad bleibt unten), Stufe rechts (Rumpf rollt), Schräge (Rumpf nickt wie der Hang); Federung schwingt aus
##   4. Fahren: der Mover fährt wie bisher (Tempo), die Räder drehen sich
##   5. Lite = weniger Stollen; zurück auf Raupen = alles wie vorher; die Einstellung wird gemerkt (speichern / laden)
## Ende: «Mover-Fahrwerk-Test OK» oder «SCRIPT ERROR: Mover-Fahrwerk-Test: …» (Exit-Code 0 / 1).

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


func _meshes(n: Node) -> int:
	var k := 0
	for c in n.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).layers == 1:
			k += 1
		k += _meshes(c)
	return k


func _stange_unten() -> float:
	"""wo die Stange unten endet, über dem Boden beim Mover (auch mit dem Gehäuse, gehaeuse.gd)"""
	var p: MeshInstance3D = main.mast_pole
	return p.position.y - p.scale.y / 2.0                      # (ab sim-72 steht sie im rig, nicht mehr am Kopf)


func _boden(f: Callable) -> void:
	"""eigener Boden (main.ground_fn) und das Fahrwerk sofort darauf stellen"""
	main.ground_fn = f
	main.mover_home()
	main.mover_fw.tick(0.0, true)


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
	main.mover_home()
	var Fw = load("res://scripts/mover_fahrwerk.gd")
	# ---- 1. ab Werk: Raupen wie bisher ----
	var msrc := FileAccess.get_file_as_string("res://scripts/main.gd")
	ok("ab Werk «6rad» (main.gd, Besitzer 20.12.2026)", msrc.find("var fahrwerk := \"6rad\"") >= 0)
	var gespeichert = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE)) if FileAccess.file_exists(main.SETTINGS_FILE) else null
	if typeof(gespeichert) != TYPE_DICTIONARY or str(gespeichert.get("fahrwerk", "6rad")) == "6rad":   # (der Start speichert gleich)
		ok("beim Start (nichts / 6rad gespeichert): 6 Räder", main.fahrwerk == "6rad" and not main.chassis_raupen.visible)
	else:
		print("  Hinweis: gespeichert war «%s»" % str(gespeichert["fahrwerk"]))
	main.set_fahrwerk("raupen")
	await process_frame
	ok("Raupen gewählt: Raupen sichtbar, 6 Räder nicht", main.chassis_raupen.visible and (main.mover_fw == null or not main.mover_fw.root.visible))
	ok("Raupen: 8 Räder wie bisher", main.mover_wheels.size() == 8)
	var raupen_n := _meshes(main.chassis_raupen)
	ok("Raupen: Rumpf, 2 Raupen, 8 Räder, Balken (12 Teile)", raupen_n == 12)
	ok("Stange bis zum Boden (Raupen)", main.mast_foot == 0.0 and absf(_stange_unten()) < 0.002)
	var opts: Array = Fw.optionen()
	ok("Einstellung «Fahrwerk»: Raupen / 6 Räder", opts.size() == 2 and opts[0][0] == "raupen" and opts[1][0] == "6rad")
	var src := FileAccess.get_file_as_string("res://scripts/main_einstellungen.gd")
	ok("Einstellung steht unter «Mover»", src.find("\"fahrwerk\", \"Fahrwerk des Movers\"") >= 0 and src.find("main.set_fahrwerk(str(v)), \"Mover\"") >= 0)
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for t in ["Fahrwerk des Movers", "Raupen (wie bisher)", "6 Räder mit Wippen (geländegängig)"]:
		var e = tx.get(t, {}) if typeof(tx) == TYPE_DICTIONARY else {}
		ok("Text in 5 Sprachen: " + t, typeof(e) == TYPE_DICTIONARY and str(e.get("en", "")) != "" and str(e.get("fr", "")) != "" and str(e.get("it", "")) != "" and str(e.get("rm", "")) != "")
	# ---- 2. 6 Räder ----
	main.set_mover(true)
	var mh: float = main.mast_h
	main.set_fahrwerk("6rad")
	await process_frame
	var fw = main.mover_fw
	ok("6 Räder: gebaut und sichtbar", fw != null and fw.root.visible and fw.root.is_visible_in_tree())
	ok("6 Räder: Raupen ausgeblendet", not main.chassis_raupen.visible)
	ok("6 Räder: genau 6 Räder", fw != null and fw.sides.size() == 2 and fw.sides[0]["wheels"].size() == 3 and fw.sides[1]["wheels"].size() == 3)
	ok("Ballonreifen Ø 30 cm", absf(Fw.R * 2.0 - 0.30) < 0.001)
	_boden(func(_x, _z): return 0.0)
	print("  Rumpf-Unterseite %.3f m, Stange ab %.3f m" % [fw.heave, main.mast_foot])
	ok("Bodenfreiheit ~20 cm", absf(fw.heave - 0.20) < 0.01)
	ok("Stange steht auf dem Rumpf", absf(main.mast_foot - (fw.heave + Fw.BODY_H)) < 0.002 and absf(_stange_unten() - main.mast_foot) < 0.002)
	ok("Kamerahöhe über dem Boden unverändert (= mast_h)", absf(main.head.global_position.y - main.ground_y(0, 0) - mh) < 0.001)
	# Stange: mit 6 Rädern mindestens 0,5 m (Besitzer 20.12.2026), mit Raupen / ohne Mover wie bisher 0,4 m
	main.set_mast(0.4)
	ok("6 Räder: Stange mindestens 0,5 m", absf(main.mast_h - 0.5) < 0.001 and absf(main.mast_min() - 0.5) < 0.001)
	ok("6 Räder: Kopf über dem Rumpf", main.mast_h - 0.09 > main.mast_foot)
	main.set_fahrwerk("raupen")
	main.set_mast(0.4)
	ok("Raupen: Stange wie bisher bis 0,4 m", absf(main.mast_h - 0.4) < 0.001 and absf(main.mast_min() - 0.4) < 0.001)
	main.set_fahrwerk("6rad")
	await process_frame
	ok("zurück auf 6 Räder: Stange auf 0,5 m angehoben", absf(main.mast_h - 0.5) < 0.001)
	main.set_mover(false)
	await process_frame
	await process_frame
	main.set_mast(0.4)
	ok("ohne Mover (Stange am Boden): wieder bis 0,4 m, Stange bis zum Boden", absf(main.mast_h - 0.4) < 0.001 and main.mast_foot == 0.0 and absf(_stange_unten()) < 0.002)
	main.set_mover(true)
	await process_frame
	await process_frame
	ok("Mover wieder an: Stange 0,5 m, steht auf dem Rumpf", absf(main.mast_h - 0.5) < 0.001 and main.mast_foot > 0.3)
	main.set_mast(mh)
	main.mover_fw.tick(0.0, true)
	ok("eben: Rumpf gerade", absf(fw.pitch) < 0.002 and absf(fw.roll) < 0.002)
	# ---- 3. Räder folgen dem Boden ----
	_boden(func(_x, z): return 0.12 if z < -0.30 else 0.0)                 # Stufe nur unter den Vorderrädern
	var L: Dictionary = fw.last
	ok("Stufe vorne: Vorderräder 12 cm höher", absf(L["wheel_y"][0] - (0.12 + Fw.R)) < 0.002 and absf(L["wheel_y"][3] - (0.12 + Fw.R)) < 0.002)
	ok("Stufe vorne: Mittel- und Hinterrad bleiben unten", absf(L["wheel_y"][1] - Fw.R) < 0.002 and absf(L["wheel_y"][2] - Fw.R) < 0.002)
	ok("Stufe vorne: Hauptwippe dreht (Nase hoch)", L["th"][0] > 0.1 and L["th"][1] > 0.1)
	ok("Stufe vorne: Rumpf nickt (Nase hoch), rollt nicht", fw.pitch > 0.08 and absf(fw.roll) < 0.002)
	ok("Stufe vorne: Bogie bleibt gerade", absf(L["phi"][0]) < 0.002)
	var wn: Node3D = fw.sides[0]["wheels"][0]["node"]
	ok("Stufe vorne: Rad-Knoten sitzt auf der Stufe", absf(wn.position.y - (0.12 + Fw.R)) < 0.002)
	_boden(func(_x, z): return 0.10 if absf(z) < 0.1 else 0.0)              # Stein unter dem Mittelrad
	L = fw.last
	ok("Stein mittig: Bogie dreht", absf(L["phi"][0]) > 0.15)
	var am_boden := true                                   # (Höhen relativ zum Mover: der steht mit der Mitte auf dem Stein)
	for k in range(6):
		am_boden = am_boden and absf(float(L["wheel_y"][k]) - float(L["heights"][k]) - Fw.R) < 0.002
	ok("Stein mittig: alle Räder am Boden, Mittelrad 10 cm höher", am_boden and absf(L["wheel_y"][1] - L["wheel_y"][0] - 0.10) < 0.002)
	_boden(func(x, _z): return 0.12 if x > 0.0 else 0.0)                   # Stufe rechts
	ok("Stufe rechts: Rumpf rollt", fw.roll > 0.12 and absf(fw.pitch) < 0.01)
	_boden(func(_x, z): return -0.2 * z)                                  # Schräge: vorne (-z) höher
	print("  Schräge 11.3°: Rumpf nickt %.1f°" % rad_to_deg(fw.pitch))
	ok("Schräge: Rumpf nickt wie der Hang", absf(fw.pitch - atan(0.2)) < 0.03)
	ok("Schräge: Kamerahöhe über dem Boden unverändert", absf(main.head.global_position.y - main.ground_y(0, 0) - mh) < 0.001)
	# Federung: von eben auf die Stufe -> schwingt hin und kommt zur Ruhe
	_boden(func(_x, _z): return 0.0)
	main.ground_fn = func(x, _z): return 0.12 if x > 0.0 else 0.0
	fw.tick(0.03)
	var r1: float = fw.roll
	for i in range(100):
		fw.tick(0.02)
	ok("Federung: folgt gedämpft (erst wenig, dann ganz)", r1 < fw.last["t_roll"] * 0.6 and absf(fw.roll - fw.last["t_roll"]) < 0.003)
	# ---- 4. Fahren wie bisher, Räder drehen ----
	main.ground_fn = Callable()
	main.mover_home()
	var p0: Vector3 = main.rig.global_position
	var d0: float = fw.dist[0]
	main.mover_max = 0.8
	var t0 := Time.get_ticks_msec()
	# 23.12.2026: der Mover rechnet mit der echten Zeit zwischen seinen Bildern (main._drive_t). Ein Hänger vor dem ersten oder nach dem
	# letzten Bild zählte zum Weg, aber nicht zu den 1,5 s. Darum: 1,5 s seiner Zeit fahren und das Tempo über genau diese Zeit messen.
	var zeit := 0.0
	var tv: float = main._drive_t
	while zeit < 1.5 and Time.get_ticks_msec() - t0 < 30000:                 # MoveEye fährt (beide Raupen / Seiten vorwärts)
		main.mw["drive"] = {"l": 1.0, "r": 1.0}
		main.mw_t = main.now()
		await process_frame
		zeit += clampf(main._drive_t - tv, 0.0, 1.0)
		tv = main._drive_t
	main.mw["drive"] = {"l": 0.0, "r": 0.0}
	await wait(0.3)
	var gone: float = main.rig.global_position.distance_to(p0)
	print("  gefahren %.2f m in %.2f s, Räder %.2f m" % [gone, zeit, fw.dist[0] - d0])
	ok("fährt wie bisher (vorwärts, 0,8 m/s): %.2f m/s" % (gone / maxf(zeit, 0.01)), gone > 0.6 and absf(gone / maxf(zeit, 0.01) - 0.8) < 0.08)
	ok("Räder drehen sich mit dem Weg", absf((fw.dist[0] - d0) - gone) < 0.05 and absf(fw.sides[0]["wheels"][0]["spin"].rotation.x) > 0.5)
	main.mover_home()
	# ---- 5. Lite, zurück auf Raupen, gemerkt ----
	var n_voll := _meshes(fw.root)
	main.Quality.set_lite(true)
	fw.tick(0.02)
	var n_lite := _meshes(fw.root)
	print("  Teile: normal %d, Lite %d" % [n_voll, n_lite])
	ok("Lite: weniger Teile", n_lite < n_voll and fw.lite_built)
	main.Quality.set_lite(false)
	fw.tick(0.02)
	main._save_settings()
	var d = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	ok("gespeichert: fahrwerk = 6rad", typeof(d) == TYPE_DICTIONARY and str(d.get("fahrwerk", "")) == "6rad")
	main.set_fahrwerk("raupen")
	ok("zurück: Raupen sichtbar, 6 Räder weg", main.chassis_raupen.visible and not fw.root.visible)
	ok("zurück: Raupen unverändert", _meshes(main.chassis_raupen) == raupen_n and main.mover_wheels.size() == 8)
	ok("zurück: Stange wieder bis zum Boden", main.mast_foot == 0.0 and absf(_stange_unten()) < 0.002)
	main._load_settings()
	ok("geladen: fahrwerk = 6rad", main.fahrwerk == "6rad")
	main.set_fahrwerk("raupen")
	main._save_settings()
	main.fahrwerk = "6rad"
	main._load_settings()
	ok("gespeicherte Wahl «Raupen» bleibt", main.fahrwerk == "raupen")
	var dd = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	dd.erase("fahrwerk")                                   # ein älteres HOME ohne gespeicherte Wahl
	var fa := FileAccess.open(main.SETTINGS_FILE, FileAccess.WRITE)
	fa.store_string(JSON.stringify(dd))
	fa.close()
	main.fahrwerk = "6rad"                                 # = der Wert ab Werk (main.gd)
	main._load_settings()
	ok("älteres HOME ohne gespeicherte Wahl: 6 Räder", main.fahrwerk == "6rad")
	main.set_fahrwerk("6rad")
	main._save_settings()
	main.set_mover(false)
	if errs.is_empty():
		print("Mover-Fahrwerk-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Mover-Fahrwerk-Test: ", ", ".join(errs))
		quit(1)
