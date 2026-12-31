extends SceneTree
## Test «Gerät v7» (sim-v7-geraet, Sim 3.108.0, Besitzer 19.12.2026 21:35 / 21:38 und Ergänzung 21:39 / 21:40): im Spiel und in
## allen Szenen zeigt das Gerät das Gehäuse v7 Beta-2 (gehaeuse.gd, Daten geraet_v7.json von werkzeuge/gehaeuse_v7_beta.py --geraet).
## Geprüft: v7 geladen (fein + grob), Gruppen an main.head / main.head_pitch, Kippachse des Modells genau auf main.head_pitch,
## Kopfkamera / Wärmebild / Weitwinkel / Lampen / Status-LED an ihrer Stelle im v7-Modell, Mast endet unter den Füssen,
## Lite = nur grob, Regenhaube ab Werk aus + Schalter (/control, gespeichert), Gerät 2 mit v7, Pan-Servo FT90M (±140°) als
## Standard mit v7 (eigene Wahl und MoveEye gehen vor), Pan ±140° wird erreicht. Ohne Bild.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/geraet_v7_test.gd"   (absoluter Pfad nötig)
## Ende: «GeraetV7 OK» oder «SCRIPT ERROR: GeraetV7: …» (Exit-Code 0 / 1).

const GH = preload("res://scripts/gehaeuse.gd")
const ServoTyp = preload("res://scripts/servo_typ.gd")
const Quality = preload("res://scripts/quality.gd")

var main
var t0 := 0.0
var step := 0
var errs := []
var phase_t := 0.0


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main


func _find(n: Node, nm: String) -> Node:
	if str(n.name) == nm:
		return n
	for c in n.get_children():
		var r := _find(c, nm)
		if r != null:
			return r
	return null


func _check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FEHLER ") + what)
	if not ok:
		errs.append(what)


func _near(a: Vector3, b: Vector3, tol := 0.0015) -> bool:
	return a.distance_to(b) < tol


func _process(_dt: float) -> bool:
	var t := Time.get_ticks_msec() / 1000.0
	if step == 0:
		t0 = t
		step = 1
		return false
	if step == 1 and t - t0 > 10.0:
		main.eco_idle = false
		main.auto_visitors = false
		if main.patrol != null:
			main.patrol.active = false
		var gh = main.gehaeuse
		var G: Dictionary = GH.geraet()
		_check(not G.is_empty(), "geraet_v7.json lesbar")
		_check(gh != null and gh.ok and gh.on and gh.v7(), "v7 am Gerät geladen (%s)" % (str(gh.info()).left(160) if gh != null else "-"))
		if gh == null or not gh.ok or G.is_empty():
			return _end()
		_check(FileAccess.file_exists(GH.DIR + str(G["grob"]["datei"])) and FileAccess.file_exists(GH.DIR + str(G["fein"]["datei"])), "fein + grob vorhanden")
		_check(main.head_box != null and not main.head_box.visible, "roter Kasten ausgeblendet")
		_check(gh.lod or gh.lite, "Sichtweiten: fein bis %.0f m, dahinter grob" % gh.LOD_M)
		# Gruppen: Unterteil im rig, Drehteil an head (Pan), Kopf an head_pitch (Tilt)
		var tub: Node3D = _find(main.rig, "geh_tub")
		var yoke: Node3D = _find(main.rig, "geh_yoke")
		var hd: Node3D = _find(main.rig, "geh_head")
		var lens: Node3D = _find(main.rig, "geh_lens_w")
		_check(tub != null and tub.get_parent().get_parent() == main.rig, "Unterteil 01 fest im Gestell")
		_check(yoke != null and yoke.get_parent().get_parent() == main.head, "Bügel 04 dreht mit (main.head)")
		_check(hd != null and hd.get_parent().get_parent() == main.head_pitch, "Kopf 06 kippt mit (main.head_pitch)")
		_check(lens != null and lens.get_parent().get_parent() == main.head_pitch, "Lampen am Kopf (kippen mit)")
		for id in ["haube", "stopfen", "halter", "halter_hinten", "geh_tub52", "geh_head52", "geh_tub53"]:
			_check(_find(main.rig, "geh_" + id if not id.begins_with("geh_") else id) == null, "nicht am Gerät: %s" % id)
		# Kippachse: das Lager 61800 / Rohr des Modells liegt nach der Verschiebung auf main.head_pitch
		var M: Dictionary = GH.modell7()
		var mid := {}
		for e in M.get("teile", []):
			mid[str(e["id"])] = GH.v3(e.get("mitte"), Vector3.ZERO)
		var sh := GH.v3(G.get("verschiebung"), Vector3.ZERO)
		var ax: Vector3 = (mid["bearing"] + mid["tube"] + mid["pin"] + mid["bearing2"]) / 4.0 + sh
		_check(absf(ax.y) < 0.0005 and absf(ax.z) < 0.0005, "Kippachse des Modells auf main.head_pitch (%.4f, %.4f)" % [ax.y, ax.z])
		_check(absf((mid["balls"] + sh).x) < 0.0005 and absf((mid["balls"] + sh).z) < 0.0005, "Pan-Achse durch die Kugeln")
		# Lampen und Status-LED
		var wl: Vector3 = main.head_pitch.global_transform.affine_inverse() * main.white_light.global_position
		_check(main.white_light.get_parent() == main.head_pitch and _near(wl, GH.v3(G["lampe_weiss"], Vector3.ONE) + Vector3(0, 0, -0.01)), "Weisslicht in der Linse v7")
		_check(main.ir_light.get_parent() == main.head_pitch, "IR-Licht am Kopf")
		var sl = main.get("statusled")
		if sl != null and sl.get("_rig") != null:
			_check(_near((sl._rig as Node3D).position, GH.v3(G["status_led"], Vector3.ONE)), "Status-LED auf dem Diffusor 14")
		# Mast endet unter den Füssen
		var feet: Node3D = _find(main.rig, "geh_feet")
		if feet != null and main.mast_pole != null:
			var fb: AABB = feet.global_transform * (feet as MeshInstance3D).get_aabb()
			var top: float = main.mast_pole.global_position.y + main.mast_pole.scale.y / 2.0
			_check(absf(top - fb.position.y) < 0.004, "Mast endet unter den Füssen (%.4f / %.4f)" % [top, fb.position.y])
		# Weitwinkel «Im Gehäuse»: im Fenster der Stirnwand v7, 12° nach unten
		main.weit.mount = "case"
		main.weit.place()
		var wc: Vector3 = main.rig.global_transform.affine_inverse() * main.cams[1].global_position - main.head.position
		_check(_near(wc, GH.v3(G["weitwinkel"], Vector3.ONE)), "Weitwinkel im Fenster v7 (%s)" % wc)
		_check(absf(main.weit.tilt_deg() - float(G["weitwinkel_neigung_grad"])) < 0.01, "Weitwinkel 12° nach unten")
		_check(absf(wc.z - (mid["wcam"] + sh).z) < 0.006 and absf(wc.y - (mid["wcam"] + sh).y) < 0.006, "Weitwinkel bei der Kamera wcam")
		# Regenhaube: ab Werk aus, Schalter wirkt, gespeichert
		var rh: Node3D = _find(main.rig, "geh_regenhaube")
		_check(rh != null and not rh.visible and not gh.regen, "Regenhaube ab Werk aus")
		var r: Dictionary = main.control({"action": "werkstatt", "do": "regenhaube", "on": true})
		_check(rh != null and rh.visible and _find(main.rig, "geh_u_teil").visible and _find(main.rig, "geh_gummiband").visible, "Schalter: Regenhaube, U-Teil, Gummiband zu sehen")
		_check(bool((r.get("real_case", {}) as Dictionary).get("regen", false)), "/control meldet regen")
		var d = JSON.parse_string(FileAccess.get_file_as_string(GH.FILE))
		_check(d is Dictionary and bool(d.get("regen", false)), "gespeichert (user://gehaeuse.json)")
		main.control({"action": "werkstatt", "do": "real_case", "on": false})
		_check(not rh.visible and main.head_box.visible, "Echtes Gehäuse aus: Kasten, keine Haube")
		_check(main.gehaeuse.cam_off(0) == Vector3(0, 0, -0.13), "ohne Gehäuse: Kamera wie bisher (vor dem Kasten)")
		main.control({"action": "werkstatt", "do": "real_case", "on": true})
		main.control({"action": "werkstatt", "do": "regenhaube", "on": false})
		# gehaeuse-5: Kabel am Gerät (ab Werk an, Schalter, gespeichert, kurze Schlaufe mit Regenhaube)
		_check(gh.kabel != null and gh.kabel_an and gh.kabel.sichtbar(), "Kabel am Gerät ab Werk an")
		main.control({"action": "werkstatt", "do": "kabel", "on": false})
		_check(not gh.kabel.sichtbar(), "Kabel ausgeblendet (/control)")
		var dk = JSON.parse_string(FileAccess.get_file_as_string(GH.FILE))
		_check(dk is Dictionary and dk.get("kabel") == false, "Wahl Kabel gespeichert")
		main.control({"action": "werkstatt", "do": "kabel", "on": true})
		_check(not rh.visible, "Regenhaube wieder aus")
		# Pan-Servo: FT90M mit v7 (ohne eigene Wahl), ±140°
		main.servo_typ = {}
		_check(ServoTyp.own(main)["pan_servo_type"] == "ft90m" and absf(ServoTyp.half(main, "pan") - 140.0) < 0.01, "v7: Pan-Servo FT90M ±140° (Standard)")
		_check(ServoTyp.own(main)["tilt_servo_type"] == "std", "Neigen bleibt Standard")
		ServoTyp.set_value(main, "pan_servo_type", "std")
		_check(ServoTyp.own(main)["pan_servo_type"] == "std" and absf(ServoTyp.half(main, "pan") - 90.0) < 0.01, "eigene Wahl «std» geht vor (±90°)")
		main.servo_typ = {}
		ServoTyp.set_value(main, "tilt_servo_type", "std")
		_check(ServoTyp.own(main)["pan_servo_type"] == "ft90m", "Wahl beim Neigen ändert Pan nicht")
		main.servo_typ = {}
		main.mw = {"servo": {"pan_deg": 140.0, "tilt_deg": 0.0, "moving": false}, "lights": {}, "sound": "", "armed": false, "device": ""}
		main.mw_t = main.now()
		phase_t = t
		step = 2
	elif step == 2 and t - phase_t > 4.0:
		_cams()
		_check(absf(rad_to_deg(-main.head.rotation.y) - 140.0) < 1.5, "Pan +140° erreicht (%.1f°)" % rad_to_deg(-main.head.rotation.y))
		main.mw = {"servo": {"pan_deg": -140.0, "tilt_deg": 0.0, "moving": false}, "lights": {}, "sound": "", "armed": false, "device": ""}
		main.mw_t = main.now()
		phase_t = t
		step = 3
	elif step == 3 and t - phase_t > 6.0:
		_check(absf(rad_to_deg(-main.head.rotation.y) + 140.0) < 1.5, "Pan −140° erreicht (%.1f°)" % rad_to_deg(-main.head.rotation.y))
		# Lite = nur grob (zweiter Bau mit Lite, danach wieder weg)
		Quality.set_lite(true)
		var g2 = GH.new()
		g2.main = main
		main.add_child(g2)
		g2.build()
		var G: Dictionary = GH.geraet()
		var sum := 0
		for id in G["teile"]:
			sum += int((G["dreiecke_grob"] as Dictionary).get(id, 0))
		_check(g2.ok and g2.lite and not g2.lod and g2.tris == sum, "Lite: nur die groben Teile (%d Dreiecke)" % g2.tris)
		var fine_only := false
		for n in g2.lists.get("alle", []):
			if str(n.name).begins_with("geh_cam3") or str(n.name).begins_with("geh_therm"):
				fine_only = true
		_check(not fine_only, "Lite: ohne die feinen Kleinteile")
		for n in g2._nodes:
			(n as Node).queue_free()
		g2.queue_free()
		Quality.set_lite(false)
		main.dev2.set_on(true)
		phase_t = t
		step = 4
	elif step == 4 and t - phase_t > 1.0:
		var d2 = main.dev2
		_check(bool(d2.case.get("ok", false)), "Gerät 2: v7")
		_check(_find(d2.rig, "geh_head") != null and _find(d2.rig, "geh_head52") == null, "Gerät 2: Kopf v7")
		var rh2: Node3D = _find(d2.rig, "geh_regenhaube")
		_check(rh2 == null or not rh2.visible, "Gerät 2: ohne Regenhaube")
		d2.on_state({"servo": {"pan_deg": 0.0, "tilt_deg": 0.0}, "lights": {}}, "")
		phase_t = t
		step = 5
	elif step == 5 and t - phase_t > 1.0:
		var d2 = main.dev2
		var G: Dictionary = (d2.case.get("g", {}) as Dictionary)
		var c0: Vector3 = d2.head_pitch.global_transform.affine_inverse() * d2.cams[0].global_position
		_check(_near(c0, GH.v3(G.get("kamera"), Vector3.ONE)), "Gerät 2: Kopfkamera in der Linse v7")
		_check(d2.white.get_parent() == d2.head_pitch, "Gerät 2: Licht am Kopf")
		main.dev2.set_on(false)
		return _end()
	return false


func _cams() -> void:
	"""Kameras: an ihrer Stelle im v7-Kopf (Kamera und Wärmebild übereinander, im Bereich der Platinen cam3 / therm)"""
	var G: Dictionary = GH.geraet()
	var M: Dictionary = GH.modell7()
	var mid := {}
	for e in M.get("teile", []):
		mid[str(e["id"])] = GH.v3(e.get("mitte"), Vector3.ZERO)
	var sh := GH.v3(G.get("verschiebung"), Vector3.ZERO)
	# Kameras: an ihrer Stelle im v7-Kopf (Kamera und Wärmebild übereinander, im Bereich der Platinen cam3 / therm)
	var c0: Vector3 = main.head_pitch.global_transform.affine_inverse() * main.cams[0].global_position
	var c2: Vector3 = main.head_pitch.global_transform.affine_inverse() * main.cams[2].global_position
	_check(_near(c0, GH.v3(G["kamera"], Vector3.ONE)), "Kopfkamera in der Linse v7 (%s)" % c0)
	_check(_near(c2, GH.v3(G["waermebild"], Vector3.ONE)), "Wärmebild in seiner Linse v7 (%s)" % c2)
	_check(absf(c0.x - (mid["cam3"] + sh).x) < 0.003 and c0.z < (mid["cam3"] + sh).z, "Kopfkamera vor der Platine cam3")
	_check(absf(c2.y - (mid["therm"] + sh).y) < 0.006, "Wärmebild auf Höhe der Platine therm")
	var cb: Node3D = _find(main.rig, "geh_cam3")
	var cz: float = (cb.transform * (cb as MeshInstance3D).get_aabb()).position.z if cb != null else c0.z
	_check(c0.z <= cz and c0.z > cz - 0.006, "Kopfkamera vor der Platine, in der Front des Kopfs (%.4f / %.4f)" % [c0.z, cz])


func _end() -> bool:
	if errs.is_empty():
		print("GeraetV7 OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: GeraetV7: " + str(e))
		quit(1)
	return true
