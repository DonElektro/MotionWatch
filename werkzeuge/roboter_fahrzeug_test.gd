extends SceneTree
## CI: --fixed-fps 60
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
## Nach der unabhängigen Prüfung vom 22.12.2026 dazu:
##   2a. Stand: die Summe der Radlasten ist ruhig (± 1 %), im Stillstand wird kein Schlupf ausgewiesen
##   2b. hinstellen ohne Sprung, auch mit harter (12 N/mm) und weicher (0.6 N/mm) Feder: Rumpf bewegt sich < 5 mm
##   4b. Wendekreis «wie ein Auto» = Rechnung (Achsabstand / tan(Lenkwinkel)), inneres / äusseres Rad nach Ackermann
##   5b. abgestellt am Hang 20° / 25° / 30° (Fels, hochgefahren und losgelassen): in 10 s < 1 cm; 30° Gras ebenso;
##       ohne Bremse (Freilauf) rollt es hinunter; der Motor, der am Hang hält, zieht Strom (die Bremse nicht)
##   6.  quer am Hang 20° und 30° (Fels und Gras): in 10 s < 1 cm (nicht nur «nicht gekippt»); Kipp-Reserve = Handrechnung
##       arctan(halbe Spur / Schwerpunkthöhe) − Querneigung (Quad 20°: 51.4° − 20° − Wanken ≈ 30°)
##   8a. Stufen ohne Vollgas-Anlauf, aus dem Stand: 10 cm mit 30 % Gas, 20 cm mit 60 % Gas (Quad auch direkt an der Stufe);
##       20 cm mit 30 % Gas nur als Information (die letzte Achse bleibt stehen: Momentlimit der Motoren + Haftgrenze)
##   8c. Panzerlenkung + «Heck (2WD)»: es treiben alle Räder und die Anzeige sagt das auch (Knopf gesperrt)
##   10. extreme Regler (leicht / schwer, kleine / grosse Räder, harte / weiche Feder, viel Haftung, schnell): bleibt stabil
##   Lite: steht am Hang 30°, Stufe 10 cm mit 30 % Gas
## Ende: «Fahrzeug-Test OK» oder «SCRIPT ERROR: Fahrzeug-Test: …» (Exit-Code 0 / 1).

const Quality = preload("res://scripts/quality.gd")

var main
var lab
var errs := []
var n_ok := 0
var nur := ""
# [x of the body centre at the start, gas, seconds, must succeed for ("" = both, "q4", "mover", "-" = information only),
#  only for ("" = both)]. Steps at x = 5 (10 cm) and x = 11 (20 cm); 10.49 / 10.42 = the front tyre touches the step.
# 20 cm with 30 % gas (0.6 / 0.45 m/s) is information only: the last axle stays at the step - the motors are at their
# torque limit and the grip is used up (2D hand calculation and measurement agree); from about 45 % gas it goes.
const ROBUST := [{"masse": 2.0, "masse_rad": 0.1, "rad_d": 0.12, "feder": 0.2, "daempfer": 2.0}, {"masse": 120.0, "feder": 12.0, "daempfer": 600.0, "moment": 60.0, "leistung": 2000.0},
		{"masse": 14.0, "masse_rad": 6.0, "rad_d": 0.6, "feder": 1.1, "daempfer": 60.0, "haftung": 1.5, "tempo_max": 6.0, "moment": 60.0, "leistung": 2000.0, "sp_hoehe": 0.0}]
const STUFEN_LANGSAM := [[4.3, 0.3, 15.0, "", ""], [10.3, 0.3, 12.0, "-", ""], [10.3, 0.6, 20.0, "", ""], [10.49, 0.6, 20.0, "q4", "q4"],
		[10.42, 0.6, 20.0, "-", "mover"]]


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
	# 2a. calm at a standstill: sum of the wheel loads, no slip shown, no current (the brake holds)
	var mg: float = float(m().total_mass) * float(lab.gravity)
	var smin := INF
	var smax := 0.0
	var ssum := 0.0
	var sch_max := 0.0
	var strom_max := 0.0
	for i in range(240):
		await physics_frame
		var su := 0.0
		for rad in m().raeder:
			su += float(rad["fn"])
			sch_max = maxf(sch_max, absf(float(rad["schlupf"])))
		smin = minf(smin, su)
		smax = maxf(smax, su)
		ssum += su / 240.0
		strom_max = maxf(strom_max, float(m().total_current))
	ok(nm + ": Stand ruhig: Radlast-Summe %.1f … %.1f N (m·g %.1f N), Schlupf-Anzeige %.0f %%, Strom %.2f A" % [smin, smax, mg, sch_max * 100.0, strom_max],
			smax - smin < 0.02 * mg and absf(ssum - mg) < 0.02 * mg and sch_max == 0.0 and strom_max == 0.0)
	# 2b. placed without a jump, also with a hard and a soft spring (static compression from mass and spring rate)
	var feder0 := float(m().p["feder"])
	for fe in [12.0, 0.6, feder0]:
		lab.control({"do": "param", "key": "feder", "value": fe})
		stopp()
		lab.control({"do": "hinstellen", "ort": "kies"})
		var ymin := INF
		var ymax := -INF
		for i in range(180):
			await physics_frame
			var yy: float = m().body_xf().origin.y
			ymin = minf(ymin, yy)
			ymax = maxf(ymax, yy)
		ok(nm + ": hinstellen ohne Sprung, Feder %.1f N/mm (Rumpf bewegt sich %.1f mm)" % [fe, (ymax - ymin) * 1000.0], ymax - ymin < 0.005)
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
	# 4b. turning circle like a car = the calculation. Quad from the factory: axle distance 0.70 m, steering 35° ->
	#     R = 0.70 / tan 35° = 1.00 m at the rear axle, 1.06 m at the centre of mass (0.365 m in front of it);
	#     inner wheel arctan(0.70 / (1.00 − 0.35)) = 47.1°, outer wheel arctan(0.70 / 1.35) = 27.4°
	await hin("kies")
	fahren("auto", 0.3, 1.0)
	await _sek(2.5)
	var bogen := 0.0
	var winkel := 0.0
	var pl := pos()
	var yl := yaw()
	var phi_in := 0.0
	var phi_aus := 99.0
	for i in range(40):
		await _sek(0.1)
		bogen += Vector2(pos().x - pl.x, pos().z - pl.z).length()
		winkel += absf(wrapf(yaw() - yl, -180.0, 180.0))
		pl = pos()
		yl = yaw()
	for rad in m().raeder:
		if str(rad["achse"]) == "v":
			phi_in = maxf(phi_in, absf(rad_to_deg(float(rad["phi"]))))
			phi_aus = minf(phi_aus, absf(rad_to_deg(float(rad["phi"]))))
	stopp()
	var r_soll: float = m().wende_radius()
	var l_achs: float = m().achs_abstand()
	var r_sp := Vector2(r_soll, float(m().com_lokal.x) - float(m()._x_ref())).length()
	var r_ist := bogen / maxf(deg_to_rad(winkel), 0.001)
	var in_soll := rad_to_deg(atan2(l_achs, r_soll - float(m().p["spur"]) * 0.5))
	var aus_soll := rad_to_deg(atan2(l_achs, r_soll + float(m().p["spur"]) * 0.5))
	# (Mover: only the front wheels steer, the middle and rear wheels scrub sideways - it turns a little wider than the
	#  geometry says, like every 6-wheeler with front steering: up to 15 %)
	ok(nm + ": Wendekreis wie gerechnet (Radius %.2f m, Rechnung %.2f m)" % [r_ist, r_sp], absf(r_ist - r_sp) < (0.06 if v == "q4" else 0.15) * r_sp)
	ok(nm + ": Ackermann: inneres Rad %.1f° (Rechnung %.1f°), äusseres %.1f° (%.1f°)" % [phi_in, in_soll, phi_aus, aus_soll],
			absf(phi_in - in_soll) < 1.0 and absf(phi_aus - aus_soll) < 1.0)
	await _sek(1.0)
	# 5. slope: 20° up, too steep fails
	var oben := await _hang(20.0, 8.0)
	var rise20 := 6.0 * sin(deg_to_rad(20.0))
	ok(nm + ": Hang 20° hinauf (%.2f m von %.2f m)" % [oben, rise20], oben > rise20 * 0.85)
	var oben42 := await _hang(42.0, 8.0)
	var rise42 := 6.0 * sin(deg_to_rad(42.0))
	var sch: float = m().schlupf_mittel()
	ok(nm + ": Hang 42° zu steil (%.2f m von %.2f m)" % [oben42, rise42], oben42 < rise42 * 0.6)
	# 5b. parked on the slope (driven up, let go): it stands - grip holds up to μ · N, nothing creeps below that
	#     (rock 0.9: holds up to arctan 0.9 = 42°; grass 0.75: up to 36.9°)
	for e in [[20.0, "fels"], [25.0, "fels"], [30.0, "fels"], [30.0, "gras"]]:
		var weg: float = await _hang_halt(float(e[0]), str(e[1]))
		ok(nm + ": steht abgestellt am Hang %.0f° (%s) mit Bremse: %.1f mm in 10 s" % [float(e[0]), str(e[1]), weg * 1000.0], weg < 0.01)
	# still on the slope (30° grass): the motor holds against the slope -> current, though nothing turns; without the
	# brake (free wheels) it rolls down
	var a_bremse: float = m().total_current
	var tm0 := float(m().p["tempo_max"])
	lab.control({"do": "param", "key": "tempo_max", "value": 0.2})
	fahren("auto", 0.05)
	await _sek(2.0)
	var a_motor: float = m().total_current
	var v_motor: float = absf(float(m().tempo))
	stopp()
	lab.control({"do": "param", "key": "tempo_max", "value": tm0})
	await _sek(1.0)
	ok(nm + ": Motor hält am Hang und zieht Strom (%.2f A bei %.3f m/s; mit Bremse %.2f A)" % [a_motor, v_motor, a_bremse], a_motor > 0.3 and v_motor < 0.05 and a_bremse == 0.0)
	var pf := pos()
	m().freilauf = true
	await _sek(1.0)
	var gerollt := pos().distance_to(pf)
	m().freilauf = false
	ok(nm + ": ohne Bremse rollt es den Hang hinunter (%.2f m in 1 s)" % gerollt, gerollt > 0.5)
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
		# 8c. Panzerlenkung needs all wheels: with «Heck (2WD)» chosen all wheels drive - and the display says so
		lab.control({"do": "antrieb", "name": "2wd"})
		lab.control({"do": "lenkung", "name": "panzer"})
		await _sek(0.3)
		lab.fz_seiten.auffrischen()
		var b2: Button = lab._w.get("antrieb_2")
		var hw: Label = lab.fz_seiten.w.get("antrieb_hinweis")
		ok(nm + ": Panzerlenkung + Heck (2WD): Anzeige «alle Räder» (%s), Knopf gesperrt, Hinweis sichtbar" % str(m().info_fz()["antrieb"]),
				str(m().info_fz()["antrieb"]) == "4wd" and str(m().info_fz()["antrieb_wahl"]) == "2wd" and b2 != null and b2.disabled and hw != null and hw.visible)
		lab.control({"do": "lenkung", "name": "auto"})
		await _sek(0.3)
		lab.fz_seiten.auffrischen()
		ok(nm + ": zurück auf «wie ein Auto»: Heck (2WD) gilt wieder", str(m().info_fz()["antrieb"]) == "2wd" and not b2.disabled and not hw.visible)
		lab.control({"do": "antrieb", "name": "4wd"})
	lab.control({"do": "hang", "grad": 30.0, "boden": "gras"})
	# 6. tipping across the slope
	await hin("hang_quer")
	await _sek(2.5)
	fz = m().info_fz()
	ok(nm + ": quer am Hang 30° steht (Reserve %.0f°)" % float(fz["kipp_winkel"]), not bool(fz["gekippt"]) and float(fz["kipp_winkel"]) > 0.0)
	# across the slope it really stands (tan 30° = 0.58 is below the grip of rock 0.9 and grass 0.75): way in 10 s,
	# and the tip reserve is the hand calculation: arctan(half track / height of the centre of mass) − roll angle.
	# Quad from the factory at 20°: arctan(0.35 / 0.279) − 20° − roll on the springs ≈ 51.4° − 20° − 1.5° ≈ 30°
	for e in [[20.0, "fels"], [30.0, "fels"], [30.0, "gras"]]:
		lab.control({"do": "hang", "grad": e[0], "boden": e[1]})
		await hin("hang_quer")
		await _sek(1.0)
		var pq := pos()
		await _sek(10.0)
		var wq := pos().distance_to(pq)
		var roll := absf(float(m().neigung.y))
		var soll := rad_to_deg(atan2(float(m().p["spur"]) * 0.5, float(m().info_fz()["schwerpunkt_hoehe"]))) - roll
		print("  quer %.0f° %s: Weg %.1f mm, Rollen %.1f°, Kipp-Reserve %.1f° (Rechnung %.1f°)" % [float(e[0]), str(e[1]), wq * 1000.0, roll, float(m().kipp_winkel), soll])
		ok(nm + ": quer am Hang %.0f° (%s) steht: %.1f mm in 10 s" % [float(e[0]), str(e[1]), wq * 1000.0], wq < 0.01 and not bool(m().gekippt))
		ok(nm + ": Kipp-Reserve quer am Hang %.0f° = Rechnung (%.1f° / %.1f°)" % [float(e[0]), float(m().kipp_winkel), soll], absf(float(m().kipp_winkel) - soll) < 3.0)
	lab.control({"do": "hang", "grad": 30.0, "boden": "gras"})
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
	# 8a. the steps slowly, from a standstill right in front of them (no run-up)
	for e in STUFEN_LANGSAM:
		if e[4] != "" and e[4] != v:
			continue
		var t_st: float = await _stufe(float(e[0]), float(e[1]), float(e[2]))
		print("  Stufe ab x %.1f mit %.0f %% Gas: %s" % [float(e[0]), float(e[1]) * 100.0, ("oben nach %.1f s" % t_st) if t_st >= 0.0 else "nicht hinauf"])
		if e[3] == "" or e[3] == v:
			ok(nm + ": Stufe %s aus dem Stand (ab x %.2f) mit %.0f %% Gas (%s)" % ["10 cm" if float(e[0]) < 8.0 else "20 cm", float(e[0]), float(e[1]) * 100.0,
					("%.1f s" % t_st) if t_st >= 0.0 else "nicht hinauf"], t_st >= 0.0)
	# 10. extreme sliders: the calculation stays stable (no explosion, no NaN) - light / heavy, small / big wheels, hard /
	#     soft spring, hardly any damper, a lot of grip, fast
	for e in ROBUST:
		for k in e:
			lab.control({"do": "param", "key": k, "value": e[k]})
		await _sek(0.8)                                  # (rebuilt)
		await hin("kies")
		var v_max := 0.0
		var w_max := 0.0
		var heil := true
		for ph in [[1.0, 0.0, 2.0], [0.6, 1.0, 2.0], [0.0, 0.0, 1.5]]:
			fahren("auto", float(ph[0]), float(ph[1]))
			for i in range(int(float(ph[2]) * 10.0)):
				await _sek(0.1)
				var lv: Vector3 = m().chassis.linear_velocity
				var o: Vector3 = m().body_xf().origin
				v_max = maxf(v_max, lv.length())
				w_max = maxf(w_max, (m().chassis.angular_velocity as Vector3).length())
				heil = heil and is_finite(o.x) and is_finite(o.y) and is_finite(o.z) and o.y > -1.0 and o.y < 3.0
		stopp()
		ok(nm + ": stabil mit %s (max. %.1f m/s, %.1f rad/s)" % [str(e), v_max, w_max], heil and v_max < 20.0 and w_max < 60.0)
	var sw: Dictionary = m().start_werte(v)              # back to the start values (the lab stores what was set)
	for k in sw:
		if not (sw[k] is Array):
			lab.control({"do": "param", "key": k, "value": sw[k]})
	await _sek(0.8)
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


func _hang_halt(grad: float, boden: String) -> float:
	"""drive up the slope, let go, wait until it stands: how far it moves in the next 10 s (m)"""
	lab.control({"do": "hang", "grad": grad, "boden": boden})
	await hin("hang")
	fahren("auto", 0.6)
	for i in range(80):
		await _sek(0.1)
		if pos().x > 2.0 + 2.5 * cos(deg_to_rad(grad)):
			break
	stopp()
	await _sek(2.0)
	var p0 := pos()
	var weg := 0.0
	for i in range(10):
		await _sek(1.0)
		weg = maxf(weg, pos().distance_to(p0))
	print("  Hang %.0f° %s abgestellt bei x %.2f: %.2f mm in 10 s (Neigung %.1f°)" % [grad, boden, p0.x, weg * 1000.0, float(m().neigung.x)])
	return weg


func _stufe(x0: float, gas: float, dauer: float) -> float:
	"""placed on the rock lane with the body centre at x0 (right in front of a step), drive on with «gas»: seconds until the
	whole vehicle is on the step (centre 1.2 m further), −1 = not within «dauer»"""
	stopp()
	lab.control({"do": "hinstellen", "ort": "fels"})
	var xf: Transform3D = m().root_xf
	xf.origin.x = x0
	m().root_xf = xf
	m().place(true)
	await _sek(0.8)
	fahren("auto", gas)
	var t := 0.0
	while t < dauer:
		await _sek(0.1)
		t += 0.1
		if m().body_xf().origin.x > x0 + 1.2:
			stopp()
			await _sek(0.5)
			return t
	stopp()
	await _sek(0.5)
	return -1.0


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
	var wl: float = await _hang_halt(30.0, "fels")       # (the tyre model is as stiff as the coarser step allows: it still holds)
	ok("Lite: steht abgestellt am Hang 30° (Fels): %.1f mm in 10 s" % (wl * 1000.0), wl < 0.01)
	var tl: float = await _stufe(4.3, 0.3, 15.0)
	ok("Lite: Stufe 10 cm mit 30 %% Gas (%s)" % (("%.1f s" % tl) if tl >= 0.0 else "nicht hinauf"), tl >= 0.0)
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
