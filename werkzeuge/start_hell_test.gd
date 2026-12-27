extends SceneTree
## CI: --fixed-fps 60
## Test «Der Simulator startet hell» (Nr. sim-40), mit der echten Welt (main.tscn), ohne Bild:
##   cd simulator3d && HOME=<test-home unter /tmp> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/start_hell_test.gd" -- --no-update --no-tour
## Prüft (nur über die Wege des Benutzers, darum läuft er auch mit einer alten Fassung – und ist dort rot):
##   1. Start (eigener Prozess): 12:00 Uhr trotz gespeicherter Nacht, auch ohne Einstellungen; das Tempo der Uhr bleibt; «--hour» und
##      «Echte Uhrzeit» gehen vor
##   2. neuer Platz = 12:00 Uhr: Auswahl «Szene», «Ort in dieser Welt», Handy, Vorlagen, Kinder, Seite von MoveEye, «Hinreisen», Karte,
##      «Mein Zuhause bauen», eigene 3D-Datei
##   3. eingestellte Zeit bleibt: Neuaufbau, Jahreszeit, Schlafplatz, Standort, von selbst geladener Ort, Übung («solo»), unbekannter Platz
##   4. «Frei erkunden» (Spielen, Spielassistent, Steuerbefehl) und «Weiter am gemerkten Ort» = 12:00 Uhr
##   5. «Echte Uhrzeit» an: kein Sprung
##   6. stehen gelassenes Camp: «Feuer aus um …» nach der Uhr beim Weggehen
##   7. Nacht-Testlauf, Nacht-Runde, Geschichte (Kit) und Horror-Geschichte behalten ihre Uhrzeit, auch wenn dort zu Fuss erkundet wird
## Ende: «Start-Hell-Test OK» oder «SCRIPT ERROR: Start-Hell-Test: …» (Exit-Code 0 / 1).

const CAMP := "user://start_hell_camp.json"

var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func _initialize() -> void:
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(f: Callable, max_s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < max_s * 1000.0:
		if f.call():
			return true
		await wait(0.2)
	return f.call()


func _ist(h: float, soll := 12.0) -> bool:
	return absf(fposmod(h - soll + 12.0, 24.0) - 12.0) < 0.2


func _uhr() -> String:
	return "%.2f" % float(main.hour())


func _ctl(d: Dictionary) -> Dictionary:
	return main._control(d)


# ---- 1. der Start ---------------------------------------------------------------------------------------------------------
func _kind() -> void:
	"""der eigene Prozess: starten, Uhr und Tempo nennen"""
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	print("STARTUHR %.3f TEMPO %.1f ECHT %s" % [float(main.hour()), float(main.speed), str(main.real_time)])
	quit(0)


func _start(einst: Dictionary, mehr: Array) -> PackedStringArray:
	"""[Uhr, Tempo, Echte Uhrzeit] nach einem Start mit diesen gespeicherten Einstellungen"""
	var pfad := "user://simulator_settings.json"
	if einst.is_empty():
		if FileAccess.file_exists(pfad):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(pfad))
	else:
		var f := FileAccess.open(pfad, FileAccess.WRITE)
		f.store_string(JSON.stringify(einst))
		f.close()
	var a := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", str(get_script().resource_path), "--",
			"--no-update", "--no-tour", "--nur-start"]
	a.append_array(mehr)
	var aus := []
	OS.execute(OS.get_executable_path(), PackedStringArray(a), aus, true)
	for z in str(aus[0] if not aus.is_empty() else "").split("\n"):
		if z.begins_with("STARTUHR "):
			var w := z.split(" ")
			return PackedStringArray([w[1], w[3], w[5]])
	print(str(aus).right(1500))
	return PackedStringArray(["-1", "-1", "?"])


func _starts() -> void:
	print("1. Start")
	var jetzt := int(Time.get_unix_time_from_system())
	var s := _start({"hour_now": 2.0, "hour_at": jetzt, "speed_now": 10.0}, [])
	ok("Neustart nach gespeicherter Nacht: 12 Uhr (%s)" % s[0], float(s[0]) >= 11.99 and float(s[0]) < 13.0)   # (die Uhr läuft 10-fach)
	ok("… das Tempo der Uhr bleibt (%s)" % s[1], is_equal_approx(float(s[1]), 10.0))
	s = _start({}, [])
	ok("allererster Start: 12 Uhr (%s)" % s[0], _ist(float(s[0])))
	s = _start({"hour_now": 2.0, "hour_at": jetzt, "speed_now": 1.0}, ["--hour", "5"])
	ok("--hour 5 geht vor (%s)" % s[0], _ist(float(s[0]), 5.0))
	s = _start({"hour_now": 2.0, "hour_at": jetzt, "speed_now": 1.0, "real_time": true}, [])
	var t := Time.get_time_dict_from_system()
	ok("«Echte Uhrzeit»: die Uhr des PCs (%s)" % s[0], s[2] == "true" and _ist(float(s[0]), float(t["hour"]) + float(t["minute"]) / 60.0))
	_start({}, [])


# ---- 2. bis 5. -------------------------------------------------------------------------------------------------------------
func _neu(was: String, tun: Callable, szene := "") -> void:
	"""21 Uhr einstellen, Platz laden: 12 Uhr"""
	main.set_hour(21.0)
	tun.call()
	ok("%s: 12 Uhr (%s, %s)" % [was, _uhr(), str(main.scene)], _ist(main.hour()) and (szene == "" or str(main.scene) == szene))
	await wait(0.3)


func _bleibt(was: String, tun: Callable, h := 21.0) -> void:
	main.set_hour(h)
	tun.call()
	ok("%s: die Zeit bleibt (%s)" % [was, _uhr()], _ist(main.hour(), h))
	await wait(0.3)


func _glb() -> String:
	"""eine kleine 3D-Datei (ein Würfel) zum Laden"""
	var m := Node3D.new()                                 # (mit einem Knoten darüber, wie aus Blender)
	var w := MeshInstance3D.new()
	w.mesh = BoxMesh.new()
	m.add_child(w)
	w.owner = m
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	var weg := OS.get_user_data_dir() + "/start_hell_wuerfel.glb"
	ok("Test-Datei geschrieben", d.append_from_scene(m, s) == OK and d.write_to_filesystem(s, weg) == OK)
	m.free()
	return weg


func _plaetze() -> void:
	print("2. neuer Platz")
	await _neu("Auswahl «Szene»", func(): main.control_set("scene", "ferienpark"), "ferienpark")
	await _bleibt("Standort im gleichen Platz", func(): main.set_fp_spot(str(preload("res://scripts/ferienpark.gd").SPOT_ORDER[1])))
	await _neu("Seite von MoveEye", func(): _ctl({"action": "scenario", "id": "camping"}), "camping")
	await _neu("Handy", func(): main.handy._pick_scene("stellplatz"), "stellplatz")
	await _neu("Vorlagen", func(): main.templates._open_scene("camping"), "camping")
	await _neu("«Mein Zuhause bauen»", func(): main.home_editor.open(true), "zuhause")
	await _bleibt("«Mein Zuhause bauen» nochmals geöffnet", func(): main.home_editor.open(true))
	main.home_editor.open(false)
	var glb := _glb()
	await _neu("eigene 3D-Datei geladen", func(): main.templates.import_file(glb), "vorlage")
	await _bleibt("zweite 3D-Datei im gleichen Platz", func(): main.templates.import_file(glb))
	main.templates.visible = false
	await _neu("Kinder, nächste Welt", func(): main.kids._next_world())
	await _neu("«Ort in dieser Welt»", func(): main.control_set("welt_ort_bergtal", "seeufer"), "seeufer")
	await _neu("«Ort in dieser Welt», zurück", func(): main.control_set("welt_ort_bergtal", ""), "bergtal")
	print("3. eingestellte Zeit bleibt")
	await _bleibt("Schlafplatz im Bergtal", func(): main.set_bt("bt_spot", str(preload("res://scripts/bergtal.gd").SPOT_ORDER[1])))
	await _bleibt("Jahreszeit", func(): main.set_bt("bt_season", "herbst"))
	await _neu("«Hinreisen» (Spielen)", func(): main.spielbereich.start_adventure("camping"), "camping")
	await _bleibt("Neuaufbau (Inventar)", func(): main.set_scene(main.scene))
	await _bleibt("Übung von MoveEye (solo)", func(): _ctl({"action": "scenario", "id": "stellplatz", "solo": true}))
	await _bleibt("unbekannter Platz", func(): _ctl({"action": "scenario", "id": "gibtesnicht"}))
	# die Karte: der Ort ist da (ohne Internet: ein leerer Ort)
	var g = main.geo
	g.near_n = int(2 * g.NEAR / g.NEAR_STEP) + 1
	g.near_h.resize(g.near_n * g.near_n)
	g.far_n = int(2 * g.FAR / g.FAR_STEP) + 1
	g.far_h.resize(g.far_n * g.far_n)
	main.geo.loaded = true
	main.geo.lat = 46.6
	main.geo.lon = 7.9
	main.geo.place_name = "Test"
	await _neu("Ort von der Karte", func(): main.karte._build(), "ort")
	await _bleibt("Ort von selbst geladen (Start, Neuaufbau)", func(): main.place_loaded())


func _erkunden() -> void:
	print("4. Frei erkunden")
	main.set_scene("camping")
	await wait(0.5)
	var ex = main.explore
	await _neu("Spielen → «Frei erkunden»", func(): _ctl({"action": "spielbereich", "do": "frei"}))
	ok("… als Figur unterwegs", ex.person_on())
	main.set_hour(21.0)
	await wait(0.5)
	ok("danach eingestellte Zeit bleibt (%s)" % _uhr(), _ist(main.hour(), 21.0))
	ex.person.extras.ort_merken()
	ex.set_on(false)
	await _neu("Spielassistent → «Frei erkunden»", func(): main.gamewiz.op({"op": "quick", "value": "frei_erkunden"}))
	ex.set_on(false)
	await _neu("Steuerbefehl «frei»", func(): _ctl({"action": "explore", "frei": true}))
	ex.set_on(false)
	main.set_scene("stellplatz")
	await wait(0.5)
	await _neu("«Weiter am gemerkten Ort»", func(): _ctl({"action": "spielbereich", "do": "frei_ab", "id": "ort"}), "camping")
	ex.set_on(false)
	await wait(0.3)
	print("5. Echte Uhrzeit")
	main.real_time = true
	await _bleibt("«Echte Uhrzeit», neuer Platz", func(): main.control_set("scene", "ferienpark"), 3.0)
	await _bleibt("«Echte Uhrzeit», «Frei erkunden»", func(): _ctl({"action": "spielbereich", "do": "frei"}), 3.0)
	main.real_time = false
	ex.set_on(false)
	main.speed = 1.0
	main.set_scene("camping")
	await wait(0.5)


func _camp() -> void:
	print("6. stehen gelassenes Camp")
	var ex = main.explore
	var cp = ex.person.camp
	var f := FileAccess.open(CAMP, FileAccess.WRITE)
	f.store_string(JSON.stringify({"scene": "camping", "tal": false, "uhr": 20.0, "zeit": Time.get_unix_time_from_system() - 7200.0,
			"stehen": [{"id": "feuerstelle", "x": 12.0, "y": 0.0, "z": -8.0, "yaw": 0.0}], "feuer": {"phase": "brennt", "holz": 3.0}}))
	f.close()
	cp.datei = CAMP
	main.set_hour(3.0)
	_ctl({"action": "spielbereich", "do": "frei"})
	await _bis(func(): return not cp.stehen.is_empty(), 10.0)
	var aus := float(cp.feuer.get("aus_seit", -1.0))
	ok("Camp steht wieder, Feuer aus", cp.stehen.size() == 1 and str(cp.feuer["phase"]) == "aus")
	ok("Feuer aus kurz nach 20 Uhr (%.2f)" % aus, aus > 20.0 and aus < 20.4)
	ok("im Camp ist es 12 Uhr (%s)" % _uhr(), _ist(main.hour()))
	ex.set_on(false)
	await wait(0.3)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(CAMP))


# ---- 7. eigene Uhrzeit --------------------------------------------------------------------------------------------------------
func _spiele() -> void:
	print("7. eigene Uhrzeit")
	var ex = main.explore
	main.set_hour(15.0)
	var r: Dictionary = main.nacht.start({"from": 22.0, "to": 23.0, "speed": 1.0, "scene": "camping"})
	ok("Nacht-Testlauf: 22 Uhr (%s)" % _uhr(), bool(r.get("ok", false)) and _ist(main.hour(), 22.0))
	_ctl({"action": "spielbereich", "do": "frei"})
	ok("… «Frei erkunden» stellt sie nicht um (%s)" % _uhr(), _ist(main.hour(), 22.0))
	main.nacht.stop()
	ok("… danach die Zeit von vorher (%s)" % _uhr(), _ist(main.hour(), 15.0))
	ex.set_on(false)
	await wait(0.3)
	# die Nacht-Runde: 23 Uhr, ein Platz mitten in der Runde ändert sie nicht
	main.game_night = true
	main.game.night_saved = 15.0
	main.game.round_state = "play"
	await _bleibt("Nacht-Runde, Platz geladen", func(): main.control_set("scene", "ferienpark"), 23.0)
	main.game.round_state = "lobby"
	main.game.night_saved = -1.0
	main.game_night = false
	await wait(0.3)
	# eine Geschichte (Abenteuer-Kit)
	main.set_hour(3.0)
	var kit = preload("res://scripts/kit_abenteuer.gd").ensure(main)
	kit.start({"kapitel": 2, "name": "Nina"})
	var soll := float(load("res://scripts/kit_k2_daten.gd").get_script_constant_map().get("START", {}).get("stunde", 10.5))
	var da: bool = await _bis(func(): return bool(kit.running) and _ist(main.hour(), soll), 90.0)
	ok("Geschichte (Kapitel 2): ihre Uhrzeit %.1f (%s)" % [soll, _uhr()], da)
	kit.stop()
	await wait(0.5)
	ok("… danach die Zeit von vorher (%s)" % _uhr(), _ist(main.hour(), 3.0))
	# die Horror-Geschichte, zu Fuss
	var h = main.horror
	h.set_password("probe-4711")
	main.set_hour(15.0)
	h.command({"do": "start", "chapter": 1, "strength": 0.0})
	da = await _bis(func(): return h.running and str(h.phase) == "intro", 90.0)
	ok("Horror-Geschichte beginnt", da)
	if not da:
		return
	h.filme.ueberspringen()                               # (die Filmszene «Ankunft» hat ihre eigene Zeit)
	await wait(0.5)
	ok("Horror-Geschichte: 22 Uhr (%s)" % _uhr(), _ist(main.hour(), 22.0))
	h.command({"do": "go"})
	await wait(0.5)
	var vor := float(main.hour())
	ok("… zu Fuss: es bleibt Nacht", h.spiel.zu_fuss(true) and _ist(main.hour(), vor) and (vor > 20.0 or vor < 6.0))
	_ctl({"action": "explore", "frei": true})
	ok("… auch mit dem Knopf «Frei erkunden» (%s)" % _uhr(), _ist(main.hour(), vor))
	h.stop()
	await wait(0.5)


func _run() -> void:
	if "--nur-start" in OS.get_cmdline_user_args():
		_kind()
		return
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/") or OS.get_environment("CI") != ""):
		push_error("Start-Hell-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	_starts()
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	for i in range(60):
		await process_frame
	await wait(1.5)
	main.auto_visitors = false
	main.daily_life = false
	await _plaetze()
	await _erkunden()
	await _camp()
	await _spiele()
	if errs.is_empty():
		print("Start-Hell-Test OK (%d Prüfungen)" % n_ok)
	else:
		print("SCRIPT ERROR: Start-Hell-Test: %d von %d falsch: %s" % [errs.size(), errs.size() + n_ok, " · ".join(PackedStringArray(errs))])
	quit(0 if errs.is_empty() else 1)
