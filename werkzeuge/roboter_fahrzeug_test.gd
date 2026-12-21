extends SceneTree
## Test «Roboter-Labor, Fahrzeuge» (Besitzer 21.12.2026 Nr. 46): Quad (4 Räder, Einzelradfederung) und Mover als Modell
## (6 Räder, Rocker-Bogie) mit echter Fahrdynamik (roboter_fahrzeug_*.gd). Ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_test.gd" -- --no-update --no-tour [--nur q4]
## Geprüft je Fahrzeug:
##   1. öffnen über /control (variante q4 / mover): Räder, Masse, Schwerpunkt, Trägheit, Kopf auf dem Mast, Bedienfeld mit
##      den Gruppen in den 5 Reitern, alle Texte übersetzt (de / fr / it / rm / en in i18n/texte.json)
##   2. steht: alle Räder am Boden, keine Kippwarnung, die Bremse hält (kein Wegrollen)
##   3. fährt geradeaus (Lenkung Auto): ≥ 3 m in 3 s, seitlich ≤ 0.3 m, Richtung ≤ 6°
##   4. alle drei Lenkarten drehen: Panzer an Ort ≥ 45°; Auto in der Kurve ≥ 30° (an Ort: kaum); Allrad an Ort ≥ 45° und
##      seitwärts ≥ 1 m ohne zu drehen
##   5. Hang hoch: 20° geht (oben angekommen); zu steil (42°): kommt nicht hinauf (die Räder drehen durch / rutschen)
##   6. kippt: quer am Hang 30° steht es; mit Schwerpunkt 0.8 m höher kippt es (Kippwarnung vorher, dann überschlagen)
##   7. Schlamm: deutlich mehr Schlupf und weniger Weg als auf Fels (gleiches Gas aus dem Stand)
##   8. Mover: die Wippen arbeiten (Wippen- / Bogie-Winkel), fährt mit vollem Tempo über Stufe 10 und 20 cm (Quad: 10 cm)
##   8b. Quad: Antrieb Heck (2WD, «Modellauto») gegen Allrad (4WD): 4WD schafft Hang 26°, 2WD nicht; Schlamm 2WD weniger Weg
##   9. Lite (schwache Geräte): 60 Schritte / s, fährt trotzdem geradeaus
## Ende: «Fahrzeug-Test OK» oder «SCRIPT ERROR: Fahrzeug-Test: …» (Exit-Code 0 / 1).

const Quality = preload("res://scripts/quality.gd")

var main
var lab
var errs := []
var n_ok := 0
var nur := ""


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
		print("  ok ", what, ("  (" + detail + ")") if detail != "" else "")
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
		print("  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	var a := OS.get_cmdline_user_args()
	var ni := a.find("--nur")
	if ni >= 0 and ni + 1 < a.size():
		nur = a[ni + 1]
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _schritte(n: int) -> void:
	for i in range(n):
		await physics_frame


func _sek(s: float) -> void:
	await _schritte(int(round(s * Engine.physics_ticks_per_second)))


func m():
	return lab.model


func pos() -> Vector3:
	return m().com()


func yaw() -> float:
	var x: Vector3 = m().body_xf().basis.x
	return rad_to_deg(atan2(-x.z, x.x))


func _dreh(s: float) -> float:
	"""yaw turned (°, + = links) in s seconds, summed every 0.1 s (also more than 180°)"""
	var y := yaw()
	var sum := 0.0
	for i in range(int(round(s / 0.1))):
		await _sek(0.1)
		var y2 := yaw()
		sum += wrapf(y2 - y, -180.0, 180.0)
		y = y2
	return sum


func fahren(lenkung: String, drive: float, turn := 0.0, strafe := 0.0) -> void:
	lab.control({"do": "fahren", "name": lenkung, "drive": drive, "turn": turn, "strafe": strafe})


func stopp() -> void:
	lab.control({"do": "stop"})


func hin(ort: String) -> void:
	stopp()
	lab.control({"do": "hinstellen", "ort": ort})
	await _sek(1.0)


func _ende() -> void:
	Quality.set_lite(false)
	if errs.is_empty():
		print("Fahrzeug-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Fahrzeug-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _run() -> void:
	await process_frame
	await process_frame
	for v in ["q4", "mover"]:
		if nur != "" and nur != v:
			continue
		await _fahrzeug(v)
	if nur == "" or nur == "lite":
		await _lite()
	_texte()
	_ende()


func _fahrzeug(v: String) -> void:
	var nm := "Quad" if v == "q4" else "Mover"
	print("== ", nm)
	# 1. open
	var d: Dictionary = main.control({"action": "roboter", "do": "open", "variante": v})
	lab = main.roboter
	await _sek(1.5)
	var fz: Dictionary = lab.info().get("fahrzeug", {})
	var nr := 4 if v == "q4" else 6
	ok(nm + ": offen als Fahrzeug", bool(d.get("open", false)) and str(lab.info().get("variante")) == v and not fz.is_empty())
	ok(nm + ": %d Räder, Masse, Schwerpunkt, Trägheit" % nr, int(fz.get("raeder", 0)) == nr and float(fz.get("masse", 0)) > 5.0
			and m().traegheit().x > 0.1 and m().traegheit().y > 0.1 and m().traegheit().z > 0.1,
			"%.1f kg, Schwerpunkt %.0f cm, I %s" % [float(fz.get("masse", 0)), float(fz.get("schwerpunkt_hoehe", 0)) * 100.0, str(fz.get("traegheit"))])
	ok(nm + ": Kopf auf dem Mast (Gehäuse v7)", m().cam_head != null and m().robot_cam != null and m().cam_head.get_child_count() > 0
			and m().cam_head.position.y > float(m().p["mast"]) * 0.9)
	var gruppen: Array = lab._gruppen.keys()
	ok(nm + ": Bedienfeld mit den Fahrzeug-Gruppen", gruppen.has("fz_lenkung") and gruppen.has("fz_federn") and gruppen.has("fz_gelaende")
			and gruppen.has("fz_anzeige") and gruppen.has("ansicht") and not gruppen.has("posen") and not gruppen.has("ring"), str(gruppen))
	ok(nm + ": Last je Rad im Feld «Fahrdaten», Feder und Dämpfer je Rad einstellbar", (lab._w.get("fz_raeder", []) as Array).size() == nr
			and lab._w.has("form_feder_%d" % (nr - 1)) and lab._w.has("form_daempfer_%d" % (nr - 1)) and m().raeder.map(func(e): return e["key"]) == m().rad_namen())
	var reiter := {}
	for id in gruppen:
		reiter[lab.gruppe_reiter(id)] = true
	ok(nm + ": Gruppen in allen 5 Reitern", reiter.size() == 5, str(reiter.keys()))
	ok(nm + ": Modell-Liste mit Quad und Mover", lab.modell_liste().filter(func(e): return e[0] in ["q4", "mover"] and bool(e[2])).size() == 2)
	# 2. stands
	await hin("kies")
	var p0 := pos()
	await _sek(2.0)
	fz = m().info_fz()
	ok(nm + ": steht (alle Räder am Boden, keine Kippwarnung)", int(fz["kontakte"]) == nr and not bool(fz["kipp_warnung"]) and not bool(fz["gekippt"]),
			"Kontakte %d, Reserve %.0f°" % [int(fz["kontakte"]), float(fz["kipp_winkel"])])
	ok(nm + ": Bremse hält (%.1f mm in 2 s)" % (pos().distance_to(p0) * 1000.0), pos().distance_to(p0) < 0.02)
	# 3. straight on
	p0 = pos()
	var y0 := yaw()
	fahren("auto", 1.0)
	await _sek(3.0)
	var dv := pos() - p0
	stopp()
	var ri := Vector3(cos(deg_to_rad(y0)), 0, -sin(deg_to_rad(y0)))
	var vor := dv.dot(ri)
	var seit := absf(dv.dot(Vector3(ri.z, 0, -ri.x)))
	ok(nm + ": fährt geradeaus (%.2f m vor, %.2f m seitlich, %.1f° gedreht)" % [vor, seit, absf(wrapf(yaw() - y0, -180, 180))],
			vor > 3.0 and seit < 0.3 and absf(wrapf(yaw() - y0, -180, 180)) < 6.0)
	await _sek(1.5)
	# 4. the three kinds of steering
	await hin("kies")
	y0 = yaw()
	p0 = pos()
	fahren("panzer", 0.0, 1.0)
	var dy: float = await _dreh(3.0)
	stopp()
	ok(nm + ": Panzerlenkung dreht an Ort (%.0f°, %.2f m verschoben)" % [dy, pos().distance_to(p0)], dy > 45.0 and pos().distance_to(p0) < 0.35)
	await hin("kies")
	y0 = yaw()
	p0 = pos()
	fahren("auto", 0.0, 1.0)
	var dy0: float = absf(await _dreh(1.5))
	fahren("auto", 0.6, 1.0)
	dy = await _dreh(3.0)
	stopp()
	ok(nm + ": wie ein Auto: an Ort kaum (%.1f°), in der Kurve %.0f°" % [dy0, dy], dy0 < 5.0 and dy > 30.0)
	await hin("kies")
	y0 = yaw()
	p0 = pos()
	fahren("allrad", 0.0, 1.0)
	dy = await _dreh(3.0)
	stopp()
	ok(nm + ": Allradlenkung dreht an Ort (%.0f°, %.2f m)" % [dy, pos().distance_to(p0)], dy > 45.0 and pos().distance_to(p0) < 0.35)
	await hin("kies")
	y0 = yaw()
	p0 = pos()
	fahren("allrad", 0.0, 0.0, 1.0)
	await _sek(3.0)
	stopp()
	dv = pos() - p0
	ri = Vector3(cos(deg_to_rad(y0)), 0, -sin(deg_to_rad(y0)))
	var links := dv.dot(Vector3(ri.z, 0, -ri.x))       # left of the heading
	ok(nm + ": Allrad seitwärts (%.2f m links, %.1f° gedreht)" % [links, absf(wrapf(yaw() - y0, -180, 180))], links > 1.0 and absf(wrapf(yaw() - y0, -180, 180)) < 10.0)
	lab.control({"do": "lenkung", "name": "auto"})
	await _sek(0.5)
	# 5. slope: 20° up, too steep fails
	var oben := await _hang(20.0, 8.0)
	var rise20 := 6.0 * sin(deg_to_rad(20.0))
	ok(nm + ": Hang 20° hinauf (%.2f m von %.2f m)" % [oben, rise20], oben > rise20 * 0.85)
	var oben42 := await _hang(42.0, 8.0)
	var rise42 := 6.0 * sin(deg_to_rad(42.0))
	var sch: float = m().schlupf_mittel()
	ok(nm + ": Hang 42° zu steil (%.2f m von %.2f m)" % [oben42, rise42], oben42 < rise42 * 0.6)
	if v == "q4":                                    # (information: where the limit lies on grass)
		var grenze := 0.0
		for g in [30.0, 34.0, 38.0]:
			var o := await _hang(g, 7.0)
			if o > 6.0 * sin(deg_to_rad(g)) * 0.85:
				grenze = g
		print("  Grenze auf Gras (Haftwert 0.75 → tan⁻¹ ≈ 37°): schafft noch %.0f°" % grenze)
		ok(nm + ": Grenze am Hang plausibel (%.0f°, Haftung Gras 0.75)" % grenze, grenze >= 30.0 and grenze <= 38.0)
	if v == "q4":                                    # 2WD (Heck, «Modellauto») against 4WD: slope and mud
		lab.control({"do": "antrieb", "name": "2wd"})
		var h2 := await _hang(26.0, 7.0)
		var m2 := await _anfahren("schlamm")
		lab.control({"do": "antrieb", "name": "4wd"})
		var h4 := await _hang(26.0, 7.0)
		var m4 := await _anfahren("schlamm")
		var rise26 := 6.0 * sin(deg_to_rad(26.0))
		print("  2WD / 4WD: Hang 26° %.2f / %.2f m, Schlamm %.2f / %.2f m" % [h2, h4, m2[0], m4[0]])
		ok(nm + ": Allrad (4WD) schafft den Hang 26°, Heck (2WD) nicht (%.2f / %.2f m von %.2f)" % [h4, h2, rise26], h4 > rise26 * 0.85 and h2 < rise26 * 0.85)
		ok(nm + ": im Schlamm zieht 2WD schlechter als 4WD (%.2f / %.2f m)" % [m2[0], m4[0]], m2[0] < m4[0])
		ok(nm + ": Antrieb wird angezeigt (%s)" % str(m().info_fz()["antrieb"]), str(m().info_fz()["antrieb"]) == "4wd")
	lab.control({"do": "hang", "grad": 30.0, "boden": "gras"})
	# 6. tipping across the slope
	await hin("hang_quer")
	await _sek(2.5)
	fz = m().info_fz()
	ok(nm + ": quer am Hang 30° steht (Reserve %.0f°)" % float(fz["kipp_winkel"]), not bool(fz["gekippt"]) and float(fz["kipp_winkel"]) > 0.0)
	lab.control({"do": "param", "key": "sp_hoehe", "value": 0.8})
	await _sek(0.6)                                  # (rebuilt where it stood)
	await hin("hang_quer")
	var warnung := false
	var kipp := false
	for i in range(40):
		await _sek(0.1)
		warnung = warnung or bool(m().kipp_warnung)
		kipp = kipp or bool(m().gekippt)
	ok(nm + ": Schwerpunkt 0.8 m höher: Kippwarnung und überschlagen", warnung and kipp, "Warnung %s, gekippt %s" % [warnung, kipp])
	lab.control({"do": "param", "key": "sp_hoehe", "value": 0.0})
	await _sek(0.6)
	# 7. mud against rock (from standstill, full throttle, without the slip control: the wheels may spin)
	lab.control({"do": "param", "key": "asr", "value": 0.0})
	var fels := await _anfahren("fels")
	var schlamm := await _anfahren("schlamm")
	print("  anfahren 1.5 s: Fels %.2f m, Schlupf %.0f %% · Schlamm %.2f m, Schlupf %.0f %%" % [fels[0], fels[1] * 100.0, schlamm[0], schlamm[1] * 100.0])
	ok(nm + ": Schlamm mehr Schlupf als Fels (%.0f %% / %.0f %%)" % [schlamm[1] * 100.0, fels[1] * 100.0], schlamm[1] > fels[1] * 1.5 and schlamm[1] > 0.15)
	ok(nm + ": Schlamm weniger Weg als Fels (%.2f / %.2f m)" % [schlamm[0], fels[0]], schlamm[0] < fels[0])
	lab.control({"do": "param", "key": "asr", "value": 1.0})
	var schlamm_asr := await _anfahren("schlamm")
	ok(nm + ": mit Schlupfregelung weniger Schlupf im Schlamm (%.0f %% statt %.0f %%)" % [schlamm_asr[1] * 100.0, schlamm[1] * 100.0], schlamm_asr[1] < schlamm[1])
	# 8. steps (Fels lane): 10 cm (both), 20 cm (Mover with its rockers)
	await hin("fels")
	fahren("auto", 1.0)                              # (with momentum: slowly the Mover stays at the 20 cm step, see the report)
	var max_w := 0.0
	var max_b := 0.0
	var x_max := 0.0
	for i in range(int(14.0 / 0.1)):
		await _sek(0.1)
		max_w = maxf(max_w, absf(float(m().wippe)))
		max_b = maxf(max_b, maxf(absf(float(m().bogie[0])), absf(float(m().bogie[1]))))
		x_max = maxf(x_max, pos().x)
	stopp()
	print("  Fels-Bahn: bis x = %.1f m, Wippe max %.1f°, Bogie max %.1f°" % [x_max, rad_to_deg(max_w), rad_to_deg(max_b)])
	ok(nm + ": über die Stufe 10 cm (x %.1f)" % x_max, x_max > 9.0)
	if v == "mover":
		ok(nm + ": Wippen und Bogies arbeiten (%.1f° / %.1f°)" % [rad_to_deg(max_w), rad_to_deg(max_b)], max_w > deg_to_rad(1.0) and max_b > deg_to_rad(3.0))
		ok(nm + ": über die Stufe 20 cm (x %.1f)" % x_max, x_max > 14.5)
	ok(nm + ": nicht gekippt", not bool(m().gekippt))
	lab.control({"do": "close"})
	await _sek(0.5)


func _hang(grad: float, dauer: float) -> float:
	"""at the foot of the ramp, full drive up: how high it got (m above the floor, highest point)"""
	lab.control({"do": "hang", "grad": grad, "boden": "gras"})
	await hin("hang")
	var y0: float = m().body_xf().origin.y
	fahren("auto", 1.0)
	var top := 0.0
	for i in range(int(dauer / 0.1)):
		await _sek(0.1)
		top = maxf(top, m().body_xf().origin.y - y0)
		if pos().x > 2.0 + 6.0 * cos(deg_to_rad(grad)) + 1.0:
			break
	stopp()
	print("  Hang %.0f°: %.2f m hoch (Schlupf %.0f %%)" % [grad, top, m().schlupf_mittel() * 100.0])
	return top


func _anfahren(ort: String) -> Array:
	await hin(ort)
	var p0 := pos()
	fahren("auto", 1.0)
	var s := 0.0
	var k := 0
	for i in range(15):
		await _sek(0.1)
		s += m().schlupf_mittel()
		k += 1
	var w := pos().distance_to(p0)
	stopp()
	await _sek(0.5)
	return [w, s / float(k)]


func _lite() -> void:
	print("== Lite")
	Quality.set_lite(true)
	main.control({"action": "roboter", "do": "open", "variante": "q4"})
	lab = main.roboter
	await _sek(1.0)
	ok("Lite: 60 Physik-Schritte / s, vereinfacht", Engine.physics_ticks_per_second == 60 and bool(m().vereinfacht))
	await hin("kies")
	var p0 := pos()
	fahren("auto", 1.0)
	await _sek(3.0)
	stopp()
	var w := pos().distance_to(p0)
	ok("Lite: fährt geradeaus (%.2f m)" % w, w > 3.0 and not bool(m().gekippt))
	lab.control({"do": "close"})
	Quality.set_lite(false)
	ok("Lite: nach dem Schliessen wieder wie vorher (%d / s)" % Engine.physics_ticks_per_second, Engine.physics_ticks_per_second != 60)


func _texte() -> void:
	"""every new visible text of the vehicles in texte.json, with en / fr / it / rm"""
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var fehlt := []
	for f in ["res://scripts/roboter_fahrzeug_seiten.gd", "res://scripts/roboter_fahrzeug_modell.gd", "res://scripts/roboter_fahrzeug_gelaende.gd"]:
		var src := FileAccess.get_file_as_string(f)
		var re := RegEx.new()
		re.compile("T\\.t\\(\"([^\"]+)\"")
		for mt in re.search_all(src):
			var k := mt.get_string(1)
			if not (d is Dictionary and (d as Dictionary).has(k)):
				fehlt.append(k)
				continue
			for l in ["en", "fr", "it", "rm"]:
				if str(d[k].get(l, "")) == "":
					fehlt.append(k + " [" + l + "]")
	for lst in ["LENKARTEN", "BODEN", "SEITEN", "FORM_F", "ANTRIEB_F", "SCHWER_F"]:
		pass
	ok("Texte der Fahrzeuge übersetzt (de / fr / it / rm / en)", fehlt.is_empty(), ", ".join(PackedStringArray(fehlt.slice(0, 8))))
