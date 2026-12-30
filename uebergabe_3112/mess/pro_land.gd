extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Vierbeiner Pro» (Besitzer 23.12.2026, 21:18), im echten Labor, ohne Bild. Geprüft:
##   · Liste «Modell», 27 Antriebe, Masse der Skizze, Gewicht; der alte Vierbeiner behält seine Form
##   · Bein-Rechnung hin und zurück (beide Knie-Seiten), Knie ohne Anschlag durch 0°
##   · steht, Schritt, Trab, Krabbeln, automatische Gangart, seitwärts, rückwärts, an Ort drehen
##   · Rampe: der Fuss liegt flach auf der Schräge; Stufe 6 / 10 cm, Treppe, Kies, Geröll; unter dem Balken durch (von selbst)
##   · Umfallen: der Arm ist vor dem Aufprall in der Mulde, die Beine klappen durch, er läuft weiter, das Bild ist aufrecht
##   · Umdrehen auf die Oberseite, Knie umschalten, Winken, Haltungen, Regler je Gelenk, Körper verschieben
##   · Kamera-Arm: Laufrichtung, hoch, unter den Körper, Stick von Hand, «Y umkehren»; Licht
##   · Überlast: mit zu schwachen Motoren sackt er ein und meldet es (die Grenze ist echt)
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_pro_test.gd" [-- --nur rampe]
## Ende: «RoboterPro-Test OK» oder «SCRIPT ERROR: RoboterPro-Test: …» (Exit-Code 0 / 1).

const RL = preload("res://scripts/roboter_labor.gd")
const KL = preload("res://scripts/roboter_klassisch_modell.gd")

var main
var lab
var m
var b
var errs := []
var jobs := []                         # [{name, dauer, do, check, tick?}]
var job := {}
var jt := 0.0
var p0 := Vector3.ZERO
var yaw0 := 0.0
var kipp := 0.0                        # ° largest tilt in this job
var tau2 := 0.0
var tau_n := 0
var gaenge := {}
var merk := {}


func _initialize() -> void:
	for f in ["roboter_labor.json", "pro_steuerung.json"]:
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


func yaw() -> float:
	var x: Vector3 = m.body_xf().basis.x
	return rad_to_deg(atan2(-x.z, x.x))


func neu(ort := "start") -> void:
	lab.stop_all()
	b.gang = "auto"
	b.tempo = 0.2
	b.knie = [-1.0, 1.0]
	b.lage = 1.0
	b.umklappen = 0.0
	b.mode = ""
	b.aufgestellt()
	b.spur = "--spur" in OS.get_cmdline_user_args()
	b.kl.spur = b.spur
	b.knie_auto = true
	b.arm.waehle("normal")
	b.arm.blick = Vector2.ZERO
	m.root_xf = lab.starts[ort]
	lab.apply_pose("stehen", true)


func lauf(g: String, c: Vector3, tempo: float, ort := "start") -> void:
	neu(ort)
	b.tempo = tempo
	lab.control({"do": "gang", "name": g, "drive": c.y, "strafe": c.x, "turn": c.z})


func weg() -> Vector3:
	return m.body_xf().origin - p0


func geht(name: String, soll: Vector2, tempo: float, sek: float, grenze := 6.0) -> void:
	"""soll = direction in the world (x, z)"""
	var w := weg()
	var d := Vector2(w.x, w.z).dot(soll.normalized())
	check(name, d > tempo * (sek - 1.6) * 0.65 and kipp < grenze and b.lage > 0.0, "%.2f m in %.0f s, Neigung max. %.1f°, Effektivlast %.1f N·m, Gang %s" % [d, sek, kipp, sqrt(tau2 / maxf(1, tau_n)), str(gaenge.keys())])


var ORT := OS.get_environment("ORT") if OS.get_environment("ORT") != "" else "graben"
var ZIEL := float(OS.get_environment("ZIEL")) if OS.get_environment("ZIEL") != "" else 3.45


func graben_n(n: int) -> void:
	for nr in range(int(OS.get_environment("VON")), int(OS.get_environment("VON")) + int(OS.get_environment("N"))):
		dran("GRABEN %d" % nr, 140.0, func():
			lauf("auto", Vector3(0, 1, 0), 0.2, ORT)
			m.root_xf = lab.starts[ORT]
			m.root_xf.origin += Vector3(0.05 * fmod(nr * 0.618034, 1.0) - 0.025, 0, 0.06 * fmod(nr * 0.7548777, 1.0) - 0.03)
			m.root_xf.basis = Basis(Vector3.UP, 0.08 * fmod(nr * 0.5698403, 1.0) - 0.04)
			lab.apply_pose("stehen", true)
			lab.control({"do": "gang", "name": "auto", "drive": 1.0, "strafe": 0.0, "turn": 0.0}), func():
			print("GRABEN %d %s x %.2f kipp %.0f auto %s umw %d %s" % [nr, "da in %.0f" % jt if merk.get("da", false) else "NICHT", m.segment_xf(1).origin.x, kipp, merk.get("z", "-"), lab.auto.umwege if "auto" in lab else -1, b.hinweis(RL.T)]), func(_dt):
			if "auto" in lab and lab.auto.zustand != "frei":
				merk["z"] = str(merk.get("z", "")) + lab.auto.zustand[0]
			if "vorher" in b:
				for i in 2:
					for s in [-1, 1]:
						var id: String = b.bein(i, s)
						var sch := bool(b.fuss_z.get(id, {}).get("schwingt", false))
						if not sch and merk.get("s" + id, false) and b.vorher.has(id) and b.gang_now == "schritt":
							print("LAND %s soll %.3f ist %.3f fehler %.3f kante %.3f y %.2f" % [id, b.vorher[id].x, m.foot_world(i, s).x, m.foot_world(i, s).x - b.vorher[id].x, b.kante[id], m.foot_world(i, s).y])
						merk["s" + id] = sch
			if int(jt * 120.0) % 8 == 0 and not merk.has("sturz"):
				var bx: Transform3D = m.body_xf()
				var zl := "   %.2f x %.2f z %.2f nick %.0f roll %.0f %s u%.2f ph %.2f" % [jt, bx.origin.x, bx.origin.z, rad_to_deg(asin(clampf(bx.basis.x.y,-1,1))), rad_to_deg(asin(clampf(bx.basis.z.y,-1,1))), b.gang_now, b.uneben, b.phase]
				for i in 2:
					for s in [-1, 1]:
						var q: Vector3 = m.foot_world(i, s)
						zl += " | %d%s %.2f %.2f %.2f%s%s" % [i, "l" if s < 0 else "r", q.x, q.z, q.y, "*" if m.foot_contact(i, s) else "", "~" if b.fuss_z.get(b.bein(i, s), {}).get("schwingt", false) else ""]
				if not merk.has("zl"):
					merk["zl"] = []
				merk["zl"].append(zl)
				if merk["zl"].size() > 32:
					merk["zl"].pop_front()
				if absf(bx.basis.y.y) < 0.85:
					merk["sturz"] = true
					print("STURZ %d\n%s" % [nr, "\n".join(merk["zl"])])
			if OS.get_environment("STOSS") != "" and jt >= 3.0 + 3.0 * fmod(nr * 0.41, 1.0) and not merk.has("st"):
				merk["st"] = true
				for bo in m.bodies:
					bo["rb"].linear_velocity += Vector3(0, 0, float(OS.get_environment("STOSS")) * (1 if nr % 2 == 0 else -1))
			if m.segment_xf(1).origin.x >= ZIEL:
				merk["da"] = true
				job["dauer"] = minf(float(job["dauer"]), jt))


func strecke(k: String, tempo := 0.2, sek := 60.0, g := "auto") -> void:
	dran("Strecke " + k, sek, func(): lauf(g, Vector3(0, 1, 0), tempo, k),
			func(): check("Strecke " + k, merk.get("da", false) and b.lage > 0.0, "%s, x %.2f von %.2f, Neigung max. %.0f°, Gang %s" % [("geschafft in %.0f s" % jt) if merk.get("da", false) else "nicht am Ende",
					m.segment_xf(1).origin.x, float(RL.GELAENDE.ENDE.get(k, RL.PRO_SEITEN.ende(k))), kipp, str(gaenge.keys())]),
			func(_dt): if m.segment_xf(1).origin.x >= float((RL.GELAENDE.ENDE.get(k, RL.PRO_SEITEN.ende(k)))) + 0.1:
				merk["da"] = true
				job["dauer"] = minf(float(job["dauer"]), jt))


func _plan() -> void:
	dran("öffnen", 2.0, _open, _check_bau)
	dran("Bein-Rechnung", 0.1, func(): pass, _check_ik)
	dran("steht", 2.0, neu, func():
		var knie := 0.0
		for s in ["0l", "0r", "1l", "1r"]:
			knie = maxf(knie, absf(m.servos[m.servo_index("kn" + s)]["tau"]))
		check("steht: Oberkante 48 cm, alle Füsse am Boden, nichts berührt sich", absf(m.body_xf().origin.y + 0.06 - 0.48) < 0.01 and m.feet_on_ground().size() == 4 and m.colliding_names().is_empty(),
				"%.3f m, %d Füsse, %s" % [m.body_xf().origin.y + 0.06, m.feet_on_ground().size(), str(m.colliding_names())])
		check("steht: das Knie trägt 1 – 3 N·m (echt gemessen)", knie > 1.0 and knie < 3.0, "%.2f N·m" % knie))
	dran("Gang schritt", 8.0, func(): lauf("schritt", Vector3(0, 1, 0), 0.2), func(): geht("Schritt 0.2 m/s", Vector2(1, 0), 0.2, 8.0, 5.0))
	graben_n(12)
	dran("Gang trab", 8.0, func(): lauf("trab", Vector3(0, 1, 0), 0.4), func(): geht("Trab 0.4 m/s", Vector2(1, 0), 0.4, 8.0))
	dran("Gang krabbeln", 12.0, func(): lauf("krabbeln", Vector3(0, 1, 0), 0.15), func():
		geht("Krabbeln 0.15 m/s", Vector2(1, 0), 0.15, 10.0, 9.0)
		var knie: Vector3 = m.body_xf().affine_inverse() * m.frame_of(m.servos[m.servo_index("kn0r")]["child"]).origin
		check("Krabbeln: Körper tief, Knie weit aussen", m.body_xf().origin.y < 0.17 and knie.z > 0.20, "Oberkante %.0f cm, Knie %.0f cm neben der Mitte" % [(m.body_xf().origin.y + 0.06) * 100, knie.z * 100]))
	dran("Gang seitwärts", 8.0, func(): lauf("auto", Vector3(1, 0, 0), 0.2), func():
		geht("seitwärts links", Vector2(0, -1), 0.2, 8.0)
		check("die Kamera schaut in die Laufrichtung (links)", absf(m.servos[m.servo_index("ay")]["angle"] - 90.0) < 15.0, "%.0f°" % m.servos[m.servo_index("ay")]["angle"]))
	dran("Gang rückwärts", 8.0, func(): lauf("auto", Vector3(0, -1, 0), 0.2), func(): geht("rückwärts", Vector2(-1, 0), 0.2, 8.0))
	dran("Gang drehen", 5.0, func(): lauf("auto", Vector3(0, 0, 1), 0.2), func():
		check("dreht an Ort", absf(wrapf(yaw() - yaw0, -180, 180)) > 45.0 and Vector2(weg().x, weg().z).length() < 0.15 and kipp < 6.0, "%.0f°, %.2f m verschoben" % [wrapf(yaw() - yaw0, -180, 180), Vector2(weg().x, weg().z).length()]))
	dran("Gang auto langsam", 5.0, func(): lauf("auto", Vector3(0, 1, 0), 0.15), func(): check("Automatisch langsam = Schritt", b.gang_now == "schritt", b.gang_now))
	dran("Gang auto schnell", 5.0, func(): lauf("auto", Vector3(0, 1, 0), 0.4), func(): check("Automatisch schnell = Trab", b.gang_now == "trab", b.gang_now))
	dran("Gang festgehalten", 5.0, func(): lauf("schritt", Vector3(0, 1, 0), 0.35), func(): check("Schritt festgehalten bleibt Schritt", gaenge.keys() == ["schritt"], str(gaenge.keys())))
	dran("Rampe: Fuss liegt flach", 13.0, func(): lauf("schritt", Vector3(0, 1, 0), 0.15, "rampe"), _check_schraege, _tick_schraege)
	for k in ["rampe", "stufe", "kies", "treppe", "geroell"]:
		strecke(k, 0.2, 60.0)
	strecke("balken", 0.2, 60.0)
	for k in ["stufe_hoch", "rohr_dick", "graben", "luecke", "block_20", "block_24", "treppe_hoch"]:
		strecke(k, 0.2, 140.0)
	dran("Lücke 30 cm: zu weit", 60.0, func(): lauf("auto", Vector3(0, 1, 0), 0.2, "luecke_breit"), func():
		check("Lücke 30 cm: er fällt nicht hinein", b.lage > 0.0 and kipp < 15.0 and m.body_xf().origin.y > 0.25, "x %.2f, Höhe %.2f, Neigung max. %.0f°, %s" % [m.body_xf().origin.x, m.body_xf().origin.y, kipp, b.hinweis(RL.T)]))
	dran("Block 28 cm: an der Grenze", 90.0, func(): lauf("auto", Vector3(0, 1, 0), 0.2, "block_28"), func():
		check("Block 28 cm: oben oder stehen geblieben, nie umgefallen", b.lage > 0.0 and b.umgefallen == int(merk["um"]) and kipp < 40.0, "x %.2f, Neigung max. %.0f°, %s" % [m.body_xf().origin.x, kipp, b.hinweis(RL.T)]), func(_dt): if not merk.has("um"):
		merk["um"] = b.umgefallen)
	dran("Klettern: zu hoch", 45.0, func():
		_mauer(true, 20.0)                                     # (Nr. sim-68: vor einer schmalen geht er jetzt aussen herum)
		lauf("auto", Vector3(0, 1, 0), 0.2), func():
		check("vor einer 40-cm-Mauer bleibt er stehen, auf den Beinen, und sagt warum", b.lage > 0.0 and kipp < 12.0 and m.body_xf().origin.y < 0.5 and merk.get("text", "") != "" and weg().x < 0.8, "%s, %.2f m, Neigung max. %.0f°" % [merk.get("text", "-"), weg().x, kipp])
		_mauer(false), func(_dt): if b.hinweis(RL.T) != "":
		merk["text"] = lab.pro_seiten.zusatz_text())
	dran("Mauer mit Umweg", 60.0, func():
		_mauer(true)
		lauf("auto", Vector3(0, 1, 0), 0.2), func():
		check("um eine 2 m breite Mauer geht er aussen herum, ohne Power, ohne zu kippen", b.lage > 0.0 and kipp < 12.0 and not bool(merk.get("power", false)) and lab.auto.umwege >= 1 and m.body_xf().origin.x > lab.starts["start"].origin.x + 1.65 + 0.3 and absf(m.body_xf().origin.z) < 0.5,
				"%.2v, Neigung max. %.0f°, %s" % [m.body_xf().origin, kipp, lab.auto.zustand])
		_mauer(false), func(_dt): if lab.power:
		merk["power"] = true)
	dran("Knie automatisch", 22.0, func(): lauf("auto", Vector3(0, 1, 0), 0.2, "block_20"), func():
		check("Knie automatisch: vor dem Block zeigen beide nach hinten", b.knie == [1.0, 1.0], str(b.knie)))
	dran("Knie automatisch aus", 12.0, func():
		lauf("auto", Vector3(0, 1, 0), 0.2, "block_20")
		b.knie_auto = false, func():
		check("ausgeschaltet: die Knie bleiben, wie sie sind", b.knie == [-1.0, 1.0] and b.knie_auto == false, str(b.knie)))
	dran("Umfallen", 11.0, func(): lauf("schritt", Vector3(0, 1, 0), 0.2), _check_umfallen, _tick_umfallen)
	dran("Umdrehen", 11.0, func(): lab.control({"do": "ablauf", "name": "drehen"}) if _halt() else null, func():
		check("Umdrehen: steht wieder auf der Oberseite", b.lage > 0.0 and m.body_xf().basis.y.y > 0.98 and m.body_xf().origin.y > 0.38, "oben %.2f, Höhe %.2f m" % [m.body_xf().basis.y.y, m.body_xf().origin.y]))
	dran("Knie umschalten", 7.5, func():
		neu()
		merk = {"min": 99.0, "max": -99.0}
		lab.control({"do": "ablauf", "name": "knie_vorne"}), func():
		var k0: float = m.servos[m.servo_index("kn0l")]["angle"]
		check("Knie vorne umgeschaltet, durch 0° ohne Anschlag", k0 > 40.0 and float(merk["min"]) < -40.0 and kipp < 8.0 and m.body_xf().origin.y > 0.4, "von %.0f° bis %.0f°, Neigung max. %.1f°" % [merk["min"], k0, kipp]), func(_dt):
		merk["min"] = minf(merk["min"], m.servos[m.servo_index("kn0l")]["angle"]))
	dran("Knie: läuft danach", 6.0, func(): lab.control({"do": "gang", "name": "schritt", "drive": 1.0}), func(): geht("läuft mit beiden Knien nach hinten", Vector2(1, 0), 0.2, 6.0))
	dran("Winken", 7.0, func():
		neu()
		lab.control({"do": "ablauf", "name": "winken"}), func(): check("winkt mit dem Fuss über 40 cm hoch, steht dabei auf drei Beinen", float(merk.get("hoch", 0.0)) > 0.40 and kipp < 5.0 and b.mode == "", "%.2f m, Neigung max. %.1f°" % [merk.get("hoch", 0.0), kipp]), func(_dt):
		merk["hoch"] = maxf(float(merk.get("hoch", 0.0)), m.foot_world(0, 1).y))
	for ps in [["ducken", 0.24], ["strecken", 0.468], ["liegen", 0.064], ["stehen", 0.42]]:
		dran("Haltung " + ps[0], 3.0, func(): lab.control({"do": "pose", "name": ps[0]}), func():
			check("Haltung " + ps[0], absf(m.body_xf().origin.y - float(ps[1])) < 0.02 and kipp < 6.0, "%.3f m" % m.body_xf().origin.y))
	dran("Regler", 1.5, func():
		neu()
		lab._sl["fk0l"]["sl"].value = 25.0
		lab._sl["ah"]["sl"].value = 120.0, func():
		check("Regler: Fuss und Arm gehen von Hand", absf(m.servos[m.servo_index("fk0l")]["target"] - 25.0) < 0.5 and absf(m.servos[m.servo_index("ah")]["angle"] - 120.0) < 4.0 and lab._sl.size() == 27,
				"%.0f°, %.0f°, %d Regler" % [m.servos[m.servo_index("fk0l")]["angle"], m.servos[m.servo_index("ah")]["angle"], lab._sl.size()]))
	dran("Körper verschieben", 4.0, func():
		neu()
		lab.control({"do": "koerper", "on": true, "y": 0.3}), func():
		var x := weg().x
		var f: float = m.foot_world(0, 1).distance_to(merk["f"])
		check("Körper verschieben: der Körper geht nach vorne, die Füsse bleiben", x > 0.02 and f < 0.02 and kipp < 5.0, "%.3f m, Fuss %.3f m, %.1f°" % [x, f, kipp])
		lab.steu._k_ende(), func(_dt): if jt > 0.6 and not merk.has("f"):
		merk["f"] = m.foot_world(0, 1))
	_plan_arm()
	dran("Überlast", 3.0, func():
		neu()
		for k in ["moment_huefte", "moment_knie"]:
			lab.control({"do": "param", "key": k, "value": 1.0}), func():
		check("Überlast: mit 1 N·m sackt er ein und meldet es", m.body_xf().origin.y < 0.38 or not m.overloaded().is_empty(), "%.2f m, %s" % [m.body_xf().origin.y, str(m.overloaded())])
		for k in ["moment_huefte", "moment_knie"]:
			lab.control({"do": "param", "key": k, "value": 9.0}))


var _mauer_k: StaticBody3D = null


func _mauer(on: bool, breite := 2.0) -> void:
	if _mauer_k != null:
		_mauer_k.queue_free()
		_mauer_k = null
	if on:
		_mauer_k = StaticBody3D.new()
		_mauer_k.collision_layer = m.LAYER_GELAENDE
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(0.6, 0.4, breite)
		cs.shape = bx
		_mauer_k.add_child(cs)
		lab.world.add_child(_mauer_k)
		_mauer_k.global_position = Vector3(lab.starts["start"].origin.x + 1.35, 0.2, 0)


func _halt() -> bool:
	lab.stop_all()
	return true


func _open() -> void:
	var d: Dictionary = main.control({"action": "roboter", "do": "open", "variante": "vierbeiner_pro"})
	lab = main.roboter
	m = lab.model
	b = lab.bew
	check("offen als «kp»", str(d.get("variante", "")) == "kp" and bool(d.get("klassisch", false)), str(d.get("variante")))


func _check_bau() -> void:
	var l: Array = RL.modell_liste().map(func(x): return x[0])
	check("Liste «Modell»: Vierbeiner Pro nach dem Vierbeiner, alle anderen noch da", l == ["8", "6", "4", "3", "2", "k4", "kp", "k6", "robi", "q4", "mover", "wagen"], str(l))
	check("27 Antriebe (4 × 6 + 3)", m.actuator_count() == 27 and m.servos.size() == 27, "%d" % m.servos.size())
	check("Gewicht 7.9 kg, wie die Regler sagen", absf(m.total_mass - 7.91) < 0.02 and absf(m.masse_soll() - m.total_mass) < 0.02, "%.2f / %.2f kg" % [m.total_mass, m.masse_soll()])
	check("Masse der Skizze", is_equal_approx(m.u("koerper_laenge"), 0.64) and is_equal_approx(m.u("halbe_hoehe"), 0.06) and is_equal_approx(m.u("oberschenkel"), 0.24)
			and is_equal_approx(m.u("unterschenkel"), 0.21) and is_equal_approx(m.u("fuss_radius"), 0.04) and is_equal_approx(m.u("arm_laenge"), 0.15))
	var alt = KL.new()
	alt.setze_beine(4)
	check("der Vierbeiner k4 hat seine eigene Klasse und Form", alt.get("pro") == null and int(alt.p["beine"]) == 4)
	alt.free()
	check("Symbole der neuen Knöpfe", ["modell_kp", "ducken", "strecken", "winken", "knie_vorne", "knie_hinten", "drehen", "arm_normal", "arm_hoch", "arm_tief", "arm_mulde", "krabbeln", "klettern", "block_20", "treppe_hoch"].all(func(k): return RL.SYMBOLE.textur(k, 24) != null))


func _check_ik() -> void:
	var schlecht := 0.0
	for i in 2:
		for s in [-1, 1]:
			for ks in [-1.0, 1.0]:
				for hp in [-20.0, 0.0, 35.0]:
					for hy in [-40.0, 0.0, 30.0]:
						var a: Vector3 = b.bein_fk(i, s, hp, hy, ks * 60.0)
						var w: Array = b.bein_ik(i, s, a, ks)
						schlecht = maxf(schlecht, b.bein_fk(i, s, w[0], w[1], w[2]).distance_to(a))
	check("Bein-Rechnung hin und zurück", schlecht < 0.0005, "%.5f m" % schlecht)
	var sv: Dictionary = m.servos[m.servo_index("kn0l")]
	check("Knie ohne Anschlag bei 0° (± 180°)", float(sv["min"]) <= -180.0 and float(sv["max"]) >= 180.0)


func _tick_schraege(_dt: float) -> void:
	# a front foot that has stood on the slope for a while: angle between its sole and the slope
	var x0: float = RL.GELAENDE.START_X
	for s in [-1, 1]:
		var id: String = b.bein(0, s)
		var f: Vector3 = m.foot_world(0, s)
		var z: Dictionary = b.fuss_z.get(id, {})
		if f.x > x0 + 0.15 and f.x < x0 + 1.2 and bool(z.get("liegt", false)) and not bool(z.get("schwingt", true)):
			var n := Vector3(-sin(deg_to_rad(15.0)), cos(deg_to_rad(15.0)), 0)
			var w := rad_to_deg(m.frame_of(m.fuss[id]["bi"]).basis.y.angle_to(n))
			merk["n"] = int(merk.get("n", 0)) + 1
			merk["summe"] = float(merk.get("summe", 0.0)) + w


func _check_schraege() -> void:
	var n := int(merk.get("n", 0))
	var w := float(merk.get("summe", 99.0)) / maxf(1, n)
	check("Rampe 15°: die Füsse liegen flach auf der Schräge", n > 120 and w < 5.0, "im Mittel %.1f° daneben (%d Messungen)" % [w, n])


func _tick_umfallen(_dt: float) -> void:
	if jt >= 2.5 and not merk.has("stoss"):
		merk["stoss"] = true
		var c: Vector3 = m.body_xf().origin
		for bo in m.bodies:
			var rb: RigidBody3D = bo["rb"]
			rb.angular_velocity += Vector3(6, 0, 0)
			rb.linear_velocity += Vector3(6, 0, 0).cross(rb.global_transform.origin - c) + Vector3(0, 1.9, 0)
	if merk.has("stoss") and not merk.has("aufprall") and m.bodies[0]["rb"].get_contact_count() > 0:
		merk["aufprall"] = true
		merk["mulde"] = b.arm.in_mulde()
	if b.lage < 0.0 and b.umklappen <= 0.0 and b.mode == "gang" and not merk.has("p"):
		merk["p"] = m.body_xf().origin
		merk["t"] = jt


func _check_umfallen() -> void:
	check("Sturz: der Arm ist beim Aufprall in der Mulde", merk.get("mulde", false), str(merk))
	check("Umfallen: er läuft verkehrt herum weiter", merk.has("p") and b.lage < 0.0 and m.body_xf().basis.y.y < -0.98 and m.body_xf().origin.distance_to(merk.get("p", Vector3.ZERO)) > 0.3,
			"auf den Beinen nach %.1f s, danach %.2f m" % [float(merk.get("t", 99.0)) - 2.5, m.body_xf().origin.distance_to(merk.get("p", Vector3.ZERO))])
	check("auf dem Rücken ist das Bild aufrecht", b.arm.kamera_rollen() < 8.0, "%.1f°" % b.arm.kamera_rollen())


func _plan_arm() -> void:
	dran("Arm hoch", 2.5, func():
		neu()
		lab.control({"do": "arm", "name": "hoch"}), func():
		check("Arm hoch: die Kamera ist 55 cm hoch oder mehr und schaut waagrecht nach vorne", m.robot_cam.global_position.y > 0.55 and _blick().distance_to(Vector3.RIGHT) < 0.12, "%.2f m" % m.robot_cam.global_position.y))
	dran("Arm tief", 3.0, func(): lab.control({"do": "arm", "name": "tief"}), func():
		var c: Vector3 = m.robot_cam.global_position
		var u := m.body_xf().origin.y - 0.06 as float
		check("Arm tief: die Kamera ist unter dem Körper und schaut zu den Füssen", c.y < u and c.y > 0.05 and _blick().x < -0.6 and _blick().y < -0.2 and b.arm.kamera_rollen() < 45.0, "%.2f m hoch, Blick %.2v" % [c.y, _blick()]))
	dran("Arm Stick", 1.6, func():
		lab.control({"do": "arm", "name": "normal"})
		b.arm.blick = Vector2.ZERO
		lab.steu._axes[JOY_AXIS_RIGHT_Y] = -1.0, func():
		var hoch: float = b.arm.blick.y
		main.pad_inv_y = true
		b.arm.blick = Vector2.ZERO
		lab.pro_seiten.steuern(0.2)
		check("rechter Stick hoch = Blick hoch, mit «Y umkehren» runter", hoch > 40.0 and b.arm.blick.y < -5.0, "%.0f° / %.0f°" % [hoch, b.arm.blick.y])
		main.pad_inv_y = false
		lab.steu._axes = {}
		b.arm.blick = Vector2.ZERO)
	dran("Licht", 0.2, func(): lab.control({"do": "licht", "on": true}), func():
		check("Licht an der Kamera", m.licht_an and m.licht != null and m.licht.visible)
		lab.control({"do": "licht", "on": false}))


func _blick() -> Vector3:
	return -m.robot_cam.global_transform.basis.z


func _physics_process(dt: float) -> bool:
	if main == null:
		return false
	if job.is_empty():
		if jobs.is_empty():
			_ende()
			return true
		job = jobs.pop_front()
		jt = 0.0
		merk = {}
		kipp = 0.0
		tau2 = 0.0
		tau_n = 0
		gaenge = {}
		(job["do"] as Callable).call()
		if m != null:
			p0 = m.body_xf().origin
			yaw0 = yaw()
		return false
	jt += dt
	if m != null and m.built_ok:
		if jt > 0.5:
			kipp = maxf(kipp, rad_to_deg(acos(clampf(absf(m.body_xf().basis.y.y), 0.0, 1.0))))
		if b.mode == "gang":
			gaenge[b.gang_now] = true
		for sv in m.servos:
			if sv["kind"] in ["hy", "hp", "kn"]:
				tau2 += pow(sv["tau"], 2)
				tau_n += 1
	if "--spur" in OS.get_cmdline_user_args() and int(jt * 120.0) % 40 == 0 and b != null:
		var x: Transform3D = m.body_xf()
		print("  spur %.1f x %.3v nick %.0f roll %.0f hh %.2f %s decke %.2f %.1f ph %.2f koll %s fuesse %d" % [jt, x.origin, rad_to_deg(asin(x.basis.x.y)), rad_to_deg(asin(x.basis.z.y)), b._hh, b.gang_now, b.decke, b._decke_t, b.phase, str(m.colliding_names()), m.feet_on_ground().size()])
	if (job["tick"] as Callable).is_valid():
		(job["tick"] as Callable).call(dt)
	if jt >= float(job["dauer"]):
		(job["check"] as Callable).call()
		job = {}
	return false


func _ende() -> void:
	if errs.is_empty():
		print("RoboterPro-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterPro-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
