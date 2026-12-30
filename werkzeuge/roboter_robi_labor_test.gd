extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi im Labor» (Nr. robi-1): der Einbau, im echten Labor, ohne Bild. Das Gleichgewicht selbst prüft
## roboter_robi_test.gd. Geprüft wird hier:
##   · Liste «Modell», 26 Antriebe, 26 Regler, Gruppen, nichts vom Ring, Symbole, jeder Text in 5 Sprachen
##   · steht, geht mit den Bedienbefehlen (/control «gang»), rückwärts, seitwärts, dreht, geht zum Ziel, Gelände-Test startet, Stopp, Neu aufstellen
##   · Tasten und Controller: linker Stick laufen, rechter Stick Blick, «Y umkehren», LB / RB drehen
##   · Winken, Umschauen, Regler am Arm, Festhalten, Stoss-Knopf, Kopfkamera, Last und Strom, Power-Mode (schneller, leuchtet), Grösse 2 × / 4 ×
##   · Rennen (Nr. robi-3): rennt, Kurve, hält, wechselt zum Gehen und zurück, bremst vor einer Wand (auch in der Kurve und bei 2 ×),
##     steht nach einem Sturz im Rennen auf; Tempo je Gangart, Regler bis 2.5 m/s nur beim Rennen
##   · Sprünge: hoch, weit, über Lücke und Balken, nicht gegen eine Wand; «Springt selbst» aus: er bleibt stehen, an: er springt und geht weiter
##   · Sturz: gemeldet, er steht selbst auf (Schalter aus: er bleibt liegen); «Neu aufstellen» hilft immer
##   · Wechsel zu jedem anderen Modell und zurück, seine Werte bleiben gespeichert
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_labor_test.gd" [-- --nur geht]
## Ende: «RoboterRobiLabor-Test OK» oder «SCRIPT ERROR: RoboterRobiLabor-Test: …» (Exit-Code 0 / 1).

const RL = preload("res://scripts/roboter_labor.gd")
const RS = preload("res://scripts/roboter_robi_seiten.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")

var main
var lab
var m
var b
var errs := []
var jobs := []                         # [{name, dauer, do, check, tick}]
var job := {}
var jt := 0.0
var p0 := Vector3.ZERO
var yaw0 := 0.0
var kipp := 0.0
var merk := {}


func _initialize() -> void:
	for f in ["roboter_labor.json", "robi_steuerung.json", "roboter_steuerung.json"]:
		var p := ProjectSettings.globalize_path("user://" + f)
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_plan()
	var a := OS.get_cmdline_user_args()
	var ni := a.find("--nur")
	if ni >= 0 and ni + 1 < a.size():
		jobs = jobs.filter(func(j): return j["name"] == "öffnen" or Array(a[ni + 1].split(",")).any(func(w): return str(j["name"]).contains(w)))


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not ok:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func dran(name: String, dauer: float, do: Callable, chk: Callable, tick := Callable()) -> void:
	jobs.append({"name": name, "dauer": dauer, "do": do, "check": chk, "tick": tick})


func holen() -> void:
	lab = main.roboter
	m = lab.model
	b = lab.bew


func yaw() -> float:
	var x: Vector3 = m.body_xf().basis.x
	return rad_to_deg(atan2(-x.z, x.x))


func neu() -> void:
	lab.stop_all()
	b.tempo = 0.4
	b.arm.blick = Vector2.ZERO
	m.root_xf = lab.starts["start"]
	lab.reset()


func lauf(c: Vector3, tempo := 0.4) -> void:
	neu()
	b.tempo = tempo
	lab.control({"do": "gang", "name": "auto", "drive": c.y, "strafe": c.x, "turn": c.z})


func weg() -> Vector3:
	return m.body_xf().origin - p0


func winkel(id: String) -> float:
	return float(m.servos[m.servo_index(id)]["angle"])


func steht() -> bool:
	return b.zustand == "" and m.body_xf().basis.y.y > 0.95 and m.body_xf().origin.y > 0.75 * m.g


func geht(name: String, richtung: Vector3, meter: float) -> void:
	var d := weg().dot(richtung)
	check(name, d > meter and steht() and kipp < 15.0, "%.2f m in %.0f s, Neigung max. %.1f°, %s" % [d, jt, kipp, str(b.werte())])


func taste(code: int, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = down
	lab._input(e)


func achse(i: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = i
	e.axis_value = v
	lab._input(e)


func knopf(i: int, down: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = i
	e.pressed = down
	lab._input(e)


func _plan() -> void:
	dran("öffnen", 2.0, func():
		var d: Dictionary = main.control({"action": "roboter", "do": "open", "variante": "robi"})
		holen()
		check("offen als «robi»", str(d.get("variante", "")) == "robi" and d.has("robi"), str(d.get("variante"))), _check_bau)
	dran("steht", 6.0, neu, func():
		check("steht 6 s im Gleichgewicht", steht() and kipp < 3.0 and weg().length() < 0.1 and str(b.b.phase) == "stand", "Neigung max. %.1f°, %.2f m" % [kipp, weg().length()])
		check("nichts ist rot (Teile berühren sich nicht)", m.colliding_names().is_empty(), str(m.colliding_names()))
		check("Kipp-Reserve im Stand", lab.anz.margin > 0.02 and not lab.anz.tipping, "%.1f cm" % (lab.anz.margin * 100.0))
		var kn: Dictionary = m.servos[m.servo_index("knl")]
		check("Last und Strom", m.total_current > 5.0 and float(kn["load"]) > 0.01 and lab.anz.currents()["beine"] > 1.0, "%.0f A, Knie %.0f N·m" % [m.total_current, kn["tau"]])
		var blick: Vector3 = -m.robot_cam.global_transform.basis.z
		check("Kopfkamera: rund 1.7 m hoch, schaut nach vorne", m.robot_cam.global_position.y > 1.5 and blick.x > 0.98, "%.2f m, %.2v" % [m.robot_cam.global_position.y, blick]))
	dran("geht vor", 12.0, func(): lauf(Vector3(0, 1, 0)), func(): geht("geht vorwärts 0.4 m/s", Vector3.RIGHT, 2.8))
	dran("geht: Stopp", 5.0, func(): lab.control({"do": "stop"}), func():
		check("Stopp: er steht wieder still", steht() and str(b.b.phase) == "stand" and lab.info()["mode"] == "", str(b.werte())))
	dran("geht zurück", 12.0, func(): lauf(Vector3(0, -1, 0)), func(): geht("geht rückwärts", Vector3.LEFT, 1.8))
	dran("geht links", 12.0, func(): lauf(Vector3(1, 0, 0)), func(): geht("geht nach links", Vector3.FORWARD, 1.3))
	dran("geht rechts", 12.0, func(): lauf(Vector3(-1, 0, 0)), func(): geht("geht nach rechts", Vector3.BACK, 1.3))
	dran("dreht", 6.0, func(): lauf(Vector3(0, 0, 1)), func():
		check("dreht an Ort nach links", wrapf(yaw() - yaw0, -180, 180) > 70.0 and weg().length() < 0.6 and steht(), "%.0f°, %.2f m" % [wrapf(yaw() - yaw0, -180, 180), weg().length()]))
	dran("geht Bogen", 8.0, func(): lauf(Vector3(0, 1, 0.5), 0.5), func():
		check("geht einen Bogen", weg().length() > 1.0 and wrapf(yaw() - yaw0, -180, 180) > 60.0 and steht(), "%.2f m, %.0f°" % [weg().length(), wrapf(yaw() - yaw0, -180, 180)]))
	dran("Ziel", 24.0, func():
		neu()
		var o: Vector3 = m.root_xf.origin
		merk["ziel"] = o + Vector3(1.6, 0, 1.2)
		lab.control({"do": "goal", "pos": [merk["ziel"].x, 0, merk["ziel"].z]}), func():
		var d: Vector3 = m.body_xf().origin - merk["ziel"]
		check("geht zum angeklickten Ziel", b.goal_reached and Vector2(d.x, d.z).length() < 0.5 and steht(), "%.2f m daneben, %s" % [Vector2(d.x, d.z).length(), b.plan]))
	dran("Gelände-Test", 3.5, func():
		neu()
		lab.control({"do": "gelaende", "name": "rampe"}), func():
		check("Gelände-Test: startet vor der Rampe und geht los", str(lab.terrain.get("name", "")) == "rampe" and weg().x > 0.4 and steht(), "%.2f m, %s" % [weg().x, str(lab.terrain_results)])
		lab.terrain = {}
		lab.stop_all())
	_plan_eingaben()
	_plan_koerper()
	_plan_rennen()
	_plan_sprung()
	dran("Power-Mode", 12.0, func():
		lauf(Vector3(0, 1, 0))
		lab.control({"do": "power", "on": true}), func():
		var d := weg().x
		check("Power-Mode: geht weiter in derselben Zeit, die Gelenke leuchten", d > 3.5 and steht() and m._leucht.size() >= 8 and m._leucht.all(func(q): return q.visible) and is_equal_approx(b.flott, b.FLOTT_R), "%.2f m" % d)
		lab.control({"do": "power", "on": false})
		check("Power-Mode aus: nichts leuchtet, Werte wie vorher", not m._leucht.any(func(q): return q.visible) and is_equal_approx(float(m.p["moment_knie"]), 320.0)))
	for g in [2.0, 4.0, 1.0]:
		dran("Grösse %d" % int(g), 1.0, func(): lab.control({"do": "groesse", "value": g}), func(): check("%d × gebaut: %.0f-mal so schwer" % [int(g), pow(g, 3.0)],
				absf(m.masse_echt() / pow(g, 3.0) - m.masse_soll()) < 0.1 and steht(), "%.0f kg" % m.masse_echt()))
		if g > 1.0:
			dran("Grösse %d geht" % int(g), 8.0 * sqrt(g), func(): lauf(Vector3(0, 1, 0)), func():
				check("%d ×: geht wie der kleine, √%d-mal so schnell" % [int(g), int(g)], steht() and kipp < 15.0 and weg().x > 1.8 * g, "%.2f m in %.0f s, Neigung max. %.1f°" % [weg().x, jt, kipp]))
			dran("Grösse %d rennt" % int(g), 7.0 * sqrt(g), func(): rennt(Vector3(0, 1, 0), -9.0), func():
				check("%d ×: rennt (bei 4 × ist der Boden zu kurz für das volle Tempo)" % int(g), aufrecht() and float(merk.get("v", 0.0)) > (1.8 if g < 3.0 else 1.3) * sqrt(g), "%.2f m/s, %s" % [merk.get("v", 0.0), str(b.werte())]), func(_dt): _tempo_max(1.4 * m.g))
			dran("Grösse %d springt" % int(g), 7.0 * sqrt(g), func():
				neu()
				lab.start_ablauf("weitsprung"), func():
				check("%d ×: Weitsprung" % int(g), steht() and weg().x > 0.85 * g and b.letzter_sprung.has("weit"), "%.2f m, %s" % [weg().x, str(b.werte())]))
			dran("Grösse %d Stoss" % int(g), 5.0 * sqrt(g), neu, func(): check("%d ×: fängt einen Stoss ab" % int(g), steht() and b.stuerze == int(merk.get("n", -1)), str(b.werte())), func(_dt): if jt > 1.0 and not merk.has("n"):
				merk["n"] = b.stuerze
				lab.control({"do": "stoss", "von": "links", "kraft": 25.0}))
	dran("Sturz", 3.0, func():
		neu()
		b.selbst_auf = false, func():
		check("ein viel zu starker Stoss wirft ihn um, das Labor sagt es", b.zustand == "liegt" and b.stuerze > 0 and lab.pro_seiten.zusatz_text() != "" and lab._move_text().contains("Umgefallen"), lab._move_text())
		neu(), func(_dt): if jt > 0.5 and not merk.has("s"):
		merk["s"] = true
		lab.control({"do": "stoss", "von": "links", "kraft": 200.0}))
	dran("Sturz: neu aufgestellt", 3.0, func(): pass, func(): check("«Neu aufstellen» stellt ihn wieder hin", steht(), str(b.werte())))
	dran("Sturz: aufstehen", 45.0, func():
		neu()
		b.selbst_auf = true, func():
		check("steht nach dem Sturz selbst wieder auf", merk.has("lag") and steht(), "%.0f s, %s" % [jt, str(b.werte())]), func(_dt):
		if jt > 0.5 and not merk.has("s"):
			merk["s"] = true
			lab.control({"do": "stoss", "von": "links", "kraft": 200.0})
		if b.zustand != "":
			merk["lag"] = true
		if merk.has("lag") and b.zustand == "" and str(b.b.phase) == "stand" and b._ruhe > 100.5:
			job["dauer"] = minf(float(job["dauer"]), jt))
	dran("Sturz bei 2 ×", 100.0, func():
		lab.control({"do": "groesse", "value": 2.0})
		b.selbst_auf = true, func():
		check("2 ×: steht nach dem Sturz selbst wieder auf", merk.has("lag") and steht(), "%.0f s, %s" % [jt, str(b.werte())])
		lab.control({"do": "groesse", "value": 1.0}), func(_dt):
		if jt > 0.5 and not merk.has("s"):
			merk["s"] = true
			lab.control({"do": "stoss", "von": "links", "kraft": 200.0})
		if b.zustand != "":
			merk["lag"] = true
		if merk.has("lag") and b.zustand == "" and str(b.b.phase) == "stand" and b._ruhe > 100.5:
			job["dauer"] = minf(float(job["dauer"]), jt))
	for v in ["kp", "8", "k6", "q4", "wagen", "k4"]:
		dran("Wechsel " + v, 1.0, func(): lab.control({"variante": v}), func():
			holen()
			check("Wechsel zu «%s»" % v, lab.variante == v and m.built_ok and m.get("robi") != true))
		dran("Wechsel zurück von " + v, 3.0, func():
			lab.control({"variante": "robi"})
			holen(), func():
			check("und zurück zu Robi: er steht, Tempo gemerkt", steht() and is_equal_approx(b.tempo, 0.4) and lab.pro_seiten.get_script() == RS, "%.2f m/s" % b.tempo))
	dran("schliessen", 0.5, func(): lab.control({"do": "close"}), func(): check("schliesst ohne Fehler", not lab.is_open()))


func aufrecht() -> bool:
	return b.zustand in ["", "rennt"] and m.body_xf().basis.y.y > 0.8


func rennt(c: Vector3, x := -9.0, tempo := 2.5, z := 0.0) -> void:
	"""anew at x (m of the small Robi, the floor of the lab is 20 m long) with the gait «Rennen»"""
	lab.stop_all()
	b.arm.blick = Vector2.ZERO
	var xf: Transform3D = lab.starts["start"]
	m.root_xf = Transform3D(xf.basis, Vector3(x, xf.origin.y, z))
	lab.reset()
	lab.start_gang("rennen")
	b.tempo = tempo
	lab.control({"do": "gang", "name": "rennen", "drive": c.y, "strafe": c.x, "turn": c.z})


func _tempo_max(ab := 3.0) -> void:
	"""merk v: mean speed (m/s) from «ab» metres on while he runs"""
	if b.zustand == "rennt" and weg().length() > ab:
		merk["n"] = int(merk.get("n", 0)) + 1
		merk["s"] = float(merk.get("s", 0.0)) + Vector2(m.com_tempo().x, m.com_tempo().z).length()
		merk["v"] = float(merk["s"]) / int(merk["n"])
		if not m.fuss_kontakt(-1) and not m.fuss_kontakt(1):
			merk["flug"] = int(merk.get("flug", 0)) + 1


func mauer(x: float, hoch := 2.5, z := 0.0, breit := 4.0) -> void:
	"""a wall across his way (its front at x)"""
	var sb := StaticBody3D.new()
	sb.name = "testmauer"
	sb.collision_layer = m.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(0.2, hoch, breit)
	cs.shape = bx
	sb.add_child(cs)
	sb.position = Vector3(x + 0.1, hoch * 0.5, z)
	m.get_parent().add_child(sb)
	merk["mauer"] = sb


func vor(k: String) -> void:
	"""he walks towards the test lane k"""
	neu()
	m.root_xf = Transform3D(Basis(), Vector3(GEL.lane_x(k) - 0.9, 0, float(GEL.SPUREN[k])))
	lab.reset()
	b.tempo = 0.4
	lab.control({"do": "gang", "name": "gehen", "drive": 1.0, "strafe": 0.0, "turn": 0.0})


func _plan_rennen() -> void:
	dran("Rennen", 7.0, func(): rennt(Vector3(0, 1, 0)), func():
		var v: float = merk.get("v", 0.0)
		check("Rennen: rund 2.5 m/s mit Flugphase, das Labor sagt es", aufrecht() and b.zustand == "rennt" and v > 2.0 and int(merk.get("flug", 0)) > 40 and lab._move_text().contains("Rennen"), "%.2f m/s, %d Schritte in der Luft, %s" % [v, merk.get("flug", 0), lab._move_text()])
		var sl: HSlider = lab.pro_seiten._w["tempo"]["sl"]
		var sl2: HSlider = lab.steu._ui["s_tempo"]["sl"]
		check("Regler Tempo bis 2.5 m/s (auch in der Leiste)", is_equal_approx(sl.max_value, 2.5) and is_equal_approx(sl2.max_value, 2.5) and is_equal_approx(sl2.value, 2.5) and is_equal_approx(b.tempo, 2.5), "%.2f / %.2f" % [sl.max_value, sl2.max_value]), func(_dt): _tempo_max(4.0))
	dran("Rennen: Stopp", 6.0, func(): lab.control({"do": "stop"}), func():
		check("Rennen: Stopp, er bremst, geht aus und steht", steht() and str(b.b.phase) == "stand" and weg().x < 5.5, "%.2f m Bremsweg, %s" % [weg().x, str(b.werte())]))
	dran("Rennen: Wechsel", 11.0, func(): rennt(Vector3(0, 1, 0), -9.0, 1.8), func():
		check("Wechsel Rennen, Gehen, Rennen ohne Sturz", aufrecht() and merk.get("ging", false) and b.zustand == "rennt" and b.stuerze == int(merk["st"]), "%.2f m, %s" % [weg().x, str(b.werte())])
		check("jede Gangart behält ihr Tempo", is_equal_approx(b.tempo, 1.8) and is_equal_approx(b.tempo_geh, 0.4), "%.2f / %.2f" % [b.tempo, b.tempo_geh]), func(_dt):
		if not merk.has("st"):
			merk["st"] = b.stuerze
		if jt > 4.0 and not merk.has("w1"):
			merk["w1"] = true
			lab.steu.aktion("gang_weiter")
			check("Taste «Nächste Gangart»: Gehen", b.gang == "gehen" and is_equal_approx(b.tempo, 0.4), b.gang)
		if jt > 7.4:
			if not merk.has("w2"):
				merk["w2"] = true
				merk["ging"] = b.zustand == "" and b.laeuft() and m.com_tempo().length() < 0.8 and is_equal_approx((lab.pro_seiten._w["tempo"]["sl"] as HSlider).max_value, 0.8)
				lab.steu.aktion("gang_weiter"))
	dran("Rennen: Kurve", 7.0, func(): rennt(Vector3(0, 1, 0.4), -5.0, 2.0), func():
		check("rennt eine Kurve nach links", aufrecht() and b.zustand == "rennt" and wrapf(yaw() - yaw0, -180, 180) > 30.0, "%.0f°, %.2f m/s" % [wrapf(yaw() - yaw0, -180, 180), merk.get("v", 0.0)]), func(_dt): _tempo_max(2.0))
	dran("Rennen: zurück", 5.0, func(): rennt(Vector3(0, -1, 0), 0.0), func(): check("Gangart Rennen, rückwärts: er geht", steht() and weg().x < -0.8 and b.zustand == "", "%.2f m" % weg().x))
	dran("Rennen: Ziel", 14.0, func():
		rennt(Vector3.ZERO, -8.0, 2.5)
		lab.manual = Vector3.ZERO
		lab.control({"do": "goal", "pos": [-0.5, 0, 0.8]}), func():
		var d: Vector3 = m.body_xf().origin - Vector3(-0.5, 0, 0.8)
		check("rennt zum Ziel und bleibt dort stehen", b.goal_reached and merk.has("v") and Vector2(d.x, d.z).length() < 0.6 and steht(), "%.2f m daneben, %.2f m/s, %s" % [Vector2(d.x, d.z).length(), merk.get("v", 0.0), str(b.werte())]), func(_dt): _tempo_max(1.5))
	for q in [["gerade", Vector3(0, 1, 0), 2.5, 0.0, 2.5], ["Knie", Vector3(0, 1, 0), 2.5, 0.0, 0.6], ["schräg", Vector3(0, 1, 0.12), 2.0, -1.0, 2.5]]:
		dran("Wand " + q[0], 9.0, func():
			rennt(q[1], -9.0, q[2])
			mauer(-2.0, q[4], q[3], 7.0), func():
			var ab: float = -2.0 - m.com().x
			check("Wand voraus (%s): er bremst rechtzeitig und steht davor" % q[0], steht() and (str(b.b.phase) == "stand" or q[0] == "schräg") and merk.has("v") and ab > 0.3 and ab < 3.0 and lab.pro_seiten.zusatz_text().contains("Wand"), "%.2f m davor, %.2f m/s, %s" % [ab, merk.get("v", 0.0), lab.pro_seiten.zusatz_text()])
			merk["mauer"].free(), func(_dt): _tempo_max(2.5))
	dran("Wand weg", 5.0, func():
		rennt(Vector3(0, 1, 0), -9.0)
		mauer(-8.0), func():
		check("nahe an der Wand läuft er gar nicht erst an", steht() and weg().x < 0.6, "%.2f m, %s" % [weg().x, str(b.werte())])
		merk["mauer"].free())
	dran("Rand", 9.0, func(): rennt(Vector3(0, 1, 0), 0.0), func():
		check("vor dem Rand des Bodens bremst er", steht() and m.com().x < 9.9 and str(b.werte()["gebremst"]) + str(b.werte()["grund"]) != "", "x %.2f, %s" % [m.com().x, str(b.werte())]))
	dran("Sturz im Rennen", 45.0, func():
		rennt(Vector3(0, 1, 0), -9.0)
		b.selbst_auf = true, func():
		check("Sturz im Rennen: er steht selbst wieder auf, danach geht er", merk.has("lag") and merk.has("rannte") and steht() and b.gang == "rennen", "%.0f s, %s" % [jt, str(b.werte())]), func(_dt):
		if jt > 4.0 and not merk.has("st"):
			merk["st"] = true
			merk["rannte"] = b.zustand == "rennt"
			lab.manual = Vector3.ZERO
			lab.control({"do": "stoss", "von": "links", "kraft": 200.0})
		if b.zustand == "liegt":
			merk["lag"] = true
		if merk.has("lag") and b.zustand == "" and str(b.b.phase) == "stand" and b._ruhe > 100.5:
			job["dauer"] = minf(float(job["dauer"]), jt))


func _plan_sprung() -> void:
	for q in [["hochsprung", KEY_J, 0.30], ["weitsprung", KEY_L, 0.85]]:
		dran("Sprung " + q[0], 6.5, func():
			neu()
			taste(q[1], true)
			taste(q[1], false), func():
			var d: Dictionary = b.letzter_sprung
			check("Taste: %s" % q[0], steht() and str(b.b.phase) == "stand" and merk.has("s") and str(d.get("art", "")) == q[0] and float(d["hoch" if q[0] == "hochsprung" else "weit"]) > q[2] and b.mode == "", str(d)), func(_dt): if b.zustand == "springt" and lab._move_text().contains("Springt"):
			merk["s"] = true)
	dran("Sprung aus dem Rennen", 11.0, func(): rennt(Vector3(0, 1, 0), -9.0, 2.0), func():
		check("Hochsprung aus dem Rennen: er hält zuerst an", steht() and merk.has("j") and str(b.letzter_sprung.get("art", "")) == "hochsprung", str(b.werte())), func(_dt): if jt > 4.0 and not merk.has("j"):
		merk["j"] = true
		b.letzter_sprung = {}
		lab.pro_seiten.aktion("hochsprung"))
	dran("Sprung ohne Hindernis", 2.0, func():
		neu()
		lab.start_ablauf("hindernis"), func(): check("kein Hindernis: er springt nicht und sagt es", steht() and b.zustand == "" and lab.pro_seiten.zusatz_text().contains("kein Hindernis"), lab.pro_seiten.zusatz_text()))
	dran("Sprung Wand", 2.0, func():
		neu()
		mauer(1.0, 2.5)
		b.letzter_sprung = {}
		lab.start_ablauf("weitsprung"), func():
		check("Wand: kein Weitsprung", steht() and b.letzter_sprung.is_empty() and lab.pro_seiten.zusatz_text().contains("Wand"), lab.pro_seiten.zusatz_text())
		merk["mauer"].free())
	for k in ["luecke_breit", "balken"]:
		dran("Hindernis " + k, 18.0, func():
			b.springt_selbst = false
			vor(k), func():
			check("«%s», Schalter aus: er bleibt davor stehen; auf Tastendruck springt er hinüber" % k, merk.get("stand", false) and steht() and b.letzter_sprung.get("art", "") == "hindernis" and m.com().x > GEL.lane_x(k) + (0.7 if k == "balken" else 0.95), "x %.2f, %s" % [m.com().x, str(b.werte())]), func(_dt): if jt > 9.0 and not merk.has("j"):
			merk["j"] = true
			merk["stand"] = b.zustand == "" and str(b.b.grund) != "" and m.com().x < GEL.lane_x(k) + 0.5
			b.letzter_sprung = {}
			lab.pro_seiten.aktion("hindernis"))
		dran("Springt selbst " + k, 16.0, func():
			vor(k)
			b.letzter_sprung = {}
			(lab.pro_seiten._w["springt_selbst"] as CheckButton).button_pressed = true, func():
			check("«%s», Schalter an: er springt selbst und geht dahinter weiter" % k, b.springt_selbst and steht() and str(b.letzter_sprung.get("art", "")) == "hindernis" and m.com().x > GEL.lane_x(k) + 1.4, "x %.2f, %s" % [m.com().x, str(b.werte())])
			(lab.pro_seiten._w["springt_selbst"] as CheckButton).button_pressed = false)


func _plan_eingaben() -> void:
	dran("Eingabe Taste W", 7.0, func():
		neu()
		taste(KEY_W, true), func():
		taste(KEY_W, false)
		geht("Taste W: geht vorwärts", Vector3.RIGHT, 1.0))
	dran("Eingabe Stick", 7.0, func():
		neu()
		achse(JOY_AXIS_LEFT_Y, -1.0), func():
		achse(JOY_AXIS_LEFT_Y, 0.0)
		geht("linker Stick hoch: geht vorwärts", Vector3.RIGHT, 1.0))
	dran("Eingabe LB", 5.0, func():
		neu()
		knopf(JOY_BUTTON_LEFT_SHOULDER, true), func():
		knopf(JOY_BUTTON_LEFT_SHOULDER, false)
		check("LB: dreht nach links", wrapf(yaw() - yaw0, -180, 180) > 40.0 and steht(), "%.0f°" % wrapf(yaw() - yaw0, -180, 180)))
	dran("Eingabe Blick", 0.7, func():
		neu()
		achse(JOY_AXIS_RIGHT_X, -1.0)
		achse(JOY_AXIS_RIGHT_Y, -0.6), func():
		var hoch: float = b.arm.blick.y
		check("rechter Stick: der Kopf schaut nach links und hoch", winkel("ay") > 25.0 and winkel("ah") > 8.0 and steht(), "%.0f°, %.0f°" % [winkel("ay"), winkel("ah")])
		main.pad_inv_y = true
		b.arm.blick = Vector2.ZERO
		lab.pro_seiten.steuern(0.2)
		check("mit «Y umkehren» schaut er runter", hoch > 5.0 and b.arm.blick.y < -3.0, "%.0f° / %.0f°" % [hoch, b.arm.blick.y])
		main.pad_inv_y = false
		achse(JOY_AXIS_RIGHT_X, 0.0)
		achse(JOY_AXIS_RIGHT_Y, 0.0)
		b.arm.blick = Vector2.ZERO)
	dran("Eingabe Körper verschieben", 0.2, func(): lab.steu.aktion("koerper"), func(): check("«Körper verschieben» gibt es bei ihm nicht", not lab.steu.koerper))


func _plan_koerper() -> void:
	dran("Winken", 7.0, func():
		neu()
		lab.control({"do": "ablauf", "name": "winken"}), func():
		check("winkt: die Hand ist über der Schulter und schwingt, er bleibt stehen", float(merk.get("hoch", 0.0)) > 1.55 and float(merk["max"]) - float(merk["min"]) > 0.15 and kipp < 6.0 and steht() and b.mode == "",
				"%.2f m hoch, schwingt %.2f m, Neigung max. %.1f°" % [merk.get("hoch", 0.0), float(merk["max"]) - float(merk["min"]), kipp]), func(_dt):
		if jt > 1.5 and jt < 4.0:
			var h: Vector3 = m.frame_of(m.servos[m.servo_index("hdr")]["child"]).origin
			merk["hoch"] = maxf(float(merk.get("hoch", 0.0)), h.y)
			merk["min"] = minf(float(merk.get("min", 99.0)), h.z)
			merk["max"] = maxf(float(merk.get("max", -99.0)), h.z))
	dran("Umschauen", 8.0, func():
		neu()
		lab.control({"do": "ablauf", "name": "umschauen"}), func():
		check("schaut nach links und rechts, danach wieder nach vorne", float(merk["max"]) > 60.0 and float(merk["min"]) < -60.0 and absf(winkel("ay")) < 8.0 and kipp < 6.0 and steht(), "%.0f … %.0f°, jetzt %.0f°" % [merk["min"], merk["max"], winkel("ay")]), func(_dt):
		merk["min"] = minf(float(merk.get("min", 99.0)), winkel("ay"))
		merk["max"] = maxf(float(merk.get("max", -99.0)), winkel("ay")))
	dran("Regler", 2.0, func():
		neu()
		lab._sl["ell"]["sl"].value = 90.0
		lab._sl["ay"]["sl"].value = -40.0, func():
		check("Regler: Ellbogen und Kopf gehen von Hand und bleiben", absf(winkel("ell") - 90.0) < 5.0 and absf(winkel("ay") + 40.0) < 5.0 and steht(), "%.0f°, %.0f°" % [winkel("ell"), winkel("ay")]))
	dran("Festhalten", 1.5, func():
		neu()
		lab.control({"do": "hold", "on": true}), func():
		lab._sl["hyl"]["sl"].value = 50.0)
	dran("Festhalten Bein", 1.5, func(): pass, func():
		check("Festhalten: das Bein folgt dem Regler", absf(winkel("hyl") - 50.0) < 6.0, "%.0f°" % winkel("hyl"))
		lab.control({"do": "hold", "on": false}))
	dran("Festhalten los", 3.0, func(): pass, func(): check("losgelassen: er steht wieder", steht(), str(b.werte())))
	dran("Stoss", 5.0, neu, func():
		check("leichter Stoss-Knopf (15 N·s von hinten): er schwankt, fällt nicht", merk.has("s") and float(merk.get("v", 0.0)) > 0.1 and steht(), "%.2f m/s" % merk.get("v", 0.0)), func(_dt):
		if jt > 0.6 and not merk.has("s"):
			merk["s"] = true
			b.stoss_n = 15.0
			(lab.pro_seiten._w["stoss_hinten"] as Button).pressed.emit()
		if merk.has("s"):
			merk["v"] = maxf(float(merk.get("v", 0.0)), m.com_tempo().x))


func _check_bau() -> void:
	var l: Array = RL.modell_liste().map(func(x): return x[0])
	check("Liste «Modell»: Robi dabei, alle anderen noch da", l == ["8", "6", "4", "3", "2", "k4", "kp", "k6", "robi", "q4", "mover", "wagen"], str(l))
	check("26 Antriebe, 26 Regler", m.actuator_count() == 26 and m.servos.size() == 26 and lab._sl.size() == 26, "%d / %d" % [m.servos.size(), lab._sl.size()])
	check("Gewicht wie die Regler sagen", absf(m.total_mass - m.masse_soll()) < 0.05, "%.1f / %.1f kg" % [m.total_mass, m.masse_soll()])
	for g in ["ring", "rund", "ki", "koerper"]:
		check("Gruppe «%s» ist weg" % g, not ((lab._gruppen[g] as Control).get_meta("card") as Control).visible)
	check("eigene Gruppen da", lab._gruppen.has("gleichgewicht") and lab._gruppen.has("kopf"))
	check("jeder Knopf mit Symbol", lab.sym_knoepfe().all(func(k): return RL.SYMBOLE.has(str(k.get_meta("sym")))), str(lab.sym_knoepfe().filter(func(k): return not RL.SYMBOLE.has(str(k.get_meta("sym")))).map(func(k): return k.get_meta("sym"))))
	check("Skizzen lassen sich zeichnen", ["modell_robi", "umschauen", "stoss_vorne", "stoss_hinten", "stoss_links", "stoss_rechts"].all(func(k): return RL.SYMBOLE.textur(k, 24) != null))
	check("die Regler lassen sich lesen", RS.MODELL.FORM_R.all(func(f): return lab._w.has("form_" + f[0])) and RS.MODELL.PHYSIK_R.all(func(f): return lab._w.has("form_" + f[0])))
	# every German word of his own files is translated
	var tx: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var soll := RS.AKTIONEN.map(func(a): return a[1]) + RS.GELENKE.map(func(a): return a[1]) + RS.MITTE.map(func(a): return a[1]) + RS.STOESSE.map(func(a): return a[1]) \
			+ RS.MODELL.FORM_R.map(func(a): return a[1]) + RS.MODELL.PHYSIK_R.map(func(a): return a[1]) + RS.ANTRIEB.ABLAEUFE_R.map(func(a): return a[1]) + RS.ANTRIEB.GAENGE_R.map(func(a): return a[1]) + RS.ANTRIEB.KUNST_R.map(func(a): return a[1]) \
			+ [RS.TITEL, RS.FUSS, RS.TASTEN_TEXT, "Springt", "Rennt", "Gleichgewicht", "Kopf und Kamera", "Arme", "Beine", "Robi (Zweibeiner)"]
	var re := RegEx.new()
	re.compile("T\\.t\\(\"((?:[^\"\\\\]|\\\\.)*)\"")
	for f in ["roboter_robi_seiten.gd", "roboter_robi_antrieb.gd"]:
		for q in re.search_all(FileAccess.get_file_as_string("res://scripts/" + f)):
			soll.append(q.get_string(1))
	for e in [["bewegung", "(?:grund = |why = |_halt\\(|else \\(?)\"([^\"]+)\""], ["aufstehen", "\\bphase = \"([^\"]+)\""],
			["rennen", "(?:_bremse\\(|\\bphase = |else )\"([^\"]+)\""], ["sprung", "(?:grund = |r\\[\"grund\"\\] = |\\bphase = |_neu\\(\"\\w+\", |else )\"([^\"]+)\""],
			["antrieb", "(?:return |_nein\\(|else )\"([a-zäöü][^\"]+ [^\"]+)\""], ["aufstehen", "\\[\"([^\"]+)\", [\\d.]+, [\\d.]+, (?:true|false)"]]:
		var r2 := RegEx.new()                               # what the balance and the getting up report
		r2.compile(e[1])
		for q in r2.search_all(FileAccess.get_file_as_string("res://scripts/roboter_robi_%s.gd" % e[0])):
			if q.get_string(1).length() > 3 and not q.get_string(1) in ["stand", "luecke", "hindernis", "stufe"]:
				soll.append(q.get_string(1))
	var fehlt := soll.filter(func(t): return not tx.has(t) or not ["en", "fr", "it", "rm"].all(func(s): return str(tx[t].get(s, "")) != ""))
	check("alle %d Texte in fünf Sprachen" % soll.size(), fehlt.is_empty(), str(fehlt))


func _physics_process(dt: float) -> bool:
	if main == null:
		return false
	if job.is_empty():
		if jobs.is_empty():
			if errs.is_empty():
				print("RoboterRobiLabor-Test OK")
			else:
				printerr("SCRIPT ERROR: RoboterRobiLabor-Test: " + " | ".join(errs))
			quit(0 if errs.is_empty() else 1)
			return true
		job = jobs.pop_front()
		jt = 0.0
		merk = {}
		kipp = 0.0
		(job["do"] as Callable).call()
		if m != null and is_instance_valid(m) and lab.is_open():
			p0 = m.body_xf().origin if m.has_method("body_xf") else m.com()
			yaw0 = yaw() if m.has_method("body_xf") else 0.0
		return false
	jt += dt
	if m != null and is_instance_valid(m) and m.get("robi") == true and m.built_ok:
		kipp = maxf(kipp, rad_to_deg(acos(clampf(m.body_xf().basis.y.y, -1.0, 1.0))))
	if (job["tick"] as Callable).is_valid():
		(job["tick"] as Callable).call(dt)
	if jt >= float(job["dauer"]):
		(job["check"] as Callable).call()
		job = {}
	return false
