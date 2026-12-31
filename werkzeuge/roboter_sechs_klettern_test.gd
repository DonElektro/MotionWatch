extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor: der Sechsbeiner klettert steile Felsen hinauf» (Nr. sim-68, 30.12.2026), im echten Labor, ohne Bild.
## Die Felsen stellt der Test selbst auf (weit weg von den Bahnen des Labors), so gross wie der Roboter (1 ×, 2 ×, 4 ×).
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_sechs_klettern_test.gd" [-- --nur hang,fels]
## Messen statt prüfen: -- --mess hang:38:1 --mess fels:45:1 --mess absatz:0.20:4 --mess fels:45:1:7 (anderer Fels) [--laeufe 6] [--ohne] [--hoeher] [--auto] [--kraftlos] [--spur]
##   (--ohne: das Klettern ist abgeschaltet, --kraftlos: ohne Power-Mode)
## Ende: «RoboterSechsKlettern-Test OK» oder «SCRIPT ERROR: RoboterSechsKlettern-Test: …» (Exit-Code 0 / 1).

const LANE_Z := 60.0
const OBEN := 0.75                      # m (1 ×): so hoch ist der Hang, wenn nichts anderes gesagt ist

var main
var lab
var errs := []
var nur := []
var fels: Node3D
var ohne := false
var kraftlos := false
var spur := false
var mit_auto := false                  # auch den Hang und den Fels mit Auto-Power statt mit dem Power-Mode von Hand
var steil_gesehen := 0.0
var fels_lang := 0.0
var saat := 6806                        # welcher Fels (Zufallszahl für die Stufen)


func _initialize() -> void:
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_lauf()


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func warte(s: float) -> void:
	for i in int(s * 120.0):
		await physics_frame


# ---- Felsen ------------------------------------------------------------------------------------------------------------------------
func _koerper(form: Shape3D, xf: Transform3D) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	cs.shape = form
	sb.add_child(cs)
	sb.transform = xf
	fels.add_child(sb)


func _quader(a: Vector3, b: Vector3) -> void:
	var f := BoxShape3D.new()
	f.size = b - a
	_koerper(f, Transform3D(Basis(), (a + b) * 0.5))


func bauen(art: String, wert: float, s: float) -> Dictionary:
	"""hang: glatte Schräge (°) · fels: unregelmässige Felsstufen mit dieser mittleren Neigung (°) · absatz: eine senkrechte Stufe (m)
	-> {oben (Höhe, m, echt)}; der Fuss des Felsens liegt bei x = 0"""
	if fels != null:
		lab.world.remove_child(fels)
		fels.free()
	fels = Node3D.new()
	fels.position = Vector3(0, 0, LANE_Z)
	lab.world.add_child(fels)
	var br := 1.0 * s
	_quader(Vector3(-3.0 * s, -0.5 * s, -br), Vector3(0.05 * s, 0.0, br))
	var hoch := OBEN * s
	fels_lang = 0.0
	match art:
		"hang":
			var L := hoch / tan(deg_to_rad(wert))
			fels_lang = L
			var f := ConvexPolygonShape3D.new()
			var pts := PackedVector3Array()
			for z in [-br, br]:
				pts.append_array([Vector3(0, 0, z), Vector3(L, hoch, z), Vector3(L, -0.5 * s, z), Vector3(0, -0.5 * s, z)])
			f.points = pts
			_koerper(f, Transform3D())
			_quader(Vector3(L - 0.001 * s, -0.5 * s, -br), Vector3(L + 2.5 * s, hoch, br))
		"fels":
			var rng := RandomNumberGenerator.new()
			rng.seed = saat
			var L := 0.0
			for k in range(-4, 5):                      # neun Säulen nebeneinander, jede mit eigenen Stufen
				var x := 0.0
				var y := 0.0
				var bz := 0.22 * s
				while y < hoch - 0.001 * s:
					var h := minf(rng.randf_range(0.045, 0.105) * s, hoch - y)
					if hoch - y - h < 0.03 * s:
						h = hoch - y
					y += h
					var t := h / tan(deg_to_rad(wert)) * rng.randf_range(0.8, 1.2)
					var f := BoxShape3D.new()
					f.size = Vector3(1.6 * s, 0.6 * s, bz)
					# leicht gekippt um die Vorderkante: jeder Tritt liegt anders
					var B := Basis(Vector3.BACK, deg_to_rad(rng.randf_range(-7.0, 7.0))) * Basis(Vector3.RIGHT, deg_to_rad(rng.randf_range(-5.0, 5.0)))
					if y >= hoch - 0.001 * s:
						B = Basis()
					_koerper(f, Transform3D(B, Vector3(x, y, k * bz) + B * Vector3(0.8 * s, -0.3 * s, 0)))
					x += t
				L = maxf(L, x)
			fels_lang = L
			_quader(Vector3(L, -0.5 * s, -br), Vector3(L + 2.5 * s, hoch, br))
		"absatz":
			hoch = wert * s
			_quader(Vector3(0, -0.5 * s, -br), Vector3(3.0 * s, hoch, br))
	return {"oben": hoch, "lang": fels_lang / s}


# ---- ein Lauf ------------------------------------------------------------------------------------------------------------------------
func hinstellen(s: float, k: int, ab := 0.55) -> void:
	"""vor den Fels, bei jedem Lauf leicht anders (Abstand, seitlich, Richtung)"""
	lab.stop_all()
	var dx: float = [0.0, 0.031, -0.027, 0.055, -0.048, 0.013][k % 6]
	var dz: float = [0.0, 0.04, -0.03, -0.06, 0.02, 0.07][k % 6]
	var gier: float = [0.0, 3.0, -2.0, 1.0, -4.0, 4.0][k % 6]
	lab.model.root_xf = Transform3D(Basis(Vector3.UP, deg_to_rad(gier)), Vector3((-ab + dx) * s, 0.0, LANE_Z + dz * s))
	lab.apply_pose("stehen", true)
	await warte(0.6 * sqrt(s))


func lauf(art: String, wert: float, s: float, k: int) -> Dictionary:
	"""-> {oben: ist er oben, t (Sekunden), hoch (m, 1 ×), kipp (grösste Neigung gegen den Hang, °)}"""
	var info := bauen(art, wert, s)
	await hinstellen(s, k)
	if (art == "absatz" or mit_auto) and not ohne:
		lab.set_power(false)
		lab.auto.neu()
		lab.set_autopower(true)
	else:
		lab.set_autopower(false)
		lab.set_power(not kraftlos)
	var auf := false
	if lab.bew.kletter != null:
		steil_gesehen = lab.bew.kletter._stufig(Vector3(0, 1, 0), 56)[2]
	lab.start_gang("auto")
	var n := 0
	var bis := int((70.0 + float(info["lang"]) * 20.0) * 120.0 * sqrt(s))
	var hoechst := 0.0
	var um := false
	var letzt: float = lab.model.body_xf().origin.x / s
	var seit := 0
	while n < bis:
		await physics_frame
		n += 1
		if n % 12 != 0:
			continue
		var x: Transform3D = lab.model.body_xf()
		var tief := INF
		for i in range(3):
			for q in [-1, 1]:
				tief = minf(tief, lab.model.foot_world(i, q).y)
		hoechst = maxf(hoechst, x.origin.y / s)
		if x.basis.y.y < 0.35:
			um = true
			break
		if spur and lab.bew.kletter != null:
			lab.bew.kletter.spur = true
		if spur and (n % 120 == 0 or n % 24 == 0 and "--fein" in OS.get_cmdline_user_args()):
			var kl = lab.bew.get("kletter")
			print("    t %.0f  %.2v  auf %.2f  power %s  auto %s  %s" % [n / 120.0, x.origin / s - Vector3(0, 0, LANE_Z / s), x.basis.y.y, lab.power, lab.auto.zustand, _spur_text(kl.werte()) if kl != null else ""])
		if x.origin.x / s > letzt + 0.02:
			letzt = x.origin.x / s
			seit = n
		if tief > float(info["oben"]) - 0.02 * s:
			auf = true
			break
		# (Auto-Power: erst nach 20 s kommt der zweite Anlauf)
		if n - seit > int((45.0 if art == "absatz" or mit_auto else 14.0) * 120.0 * sqrt(s)) or x.origin.y < -0.3 * s:
			break
	if auf and (art == "absatz" or mit_auto) and not ohne:            # Auto-Power macht fertig und schaltet den Power-Mode wieder aus
		for i in int(8.0 * 120.0 * sqrt(s)):
			await physics_frame
			if lab.auto.zustand == "frei":
				break
	lab.manual = Vector3.ZERO
	return {"oben": auf, "t": n / 120.0, "hoch": hoechst, "um": um}


func _spur_text(w: Array) -> String:
	for e in w[6]:
		print("   refused %d order %s %s loose %s  %s" % [e[0], str(e[1]), e[2], str(e[3]), " ".join(e[4].map(func(q): return "%.2v" % q))])
	return "climb %s %s steps %d refused %d %s pitch %.0f" % w.slice(0, 6)


func sechsmal(art: String, wert: float, s: float, laeufe := 6) -> Dictionary:
	var gut := 0
	var um := 0
	var ts := []
	var hs := []
	for k in range(laeufe):
		var r: Dictionary = await lauf(art, wert, s, k)
		if r["oben"]:
			gut += 1
			ts.append("%.0f" % r["t"])
		else:
			hs.append("%.2f%s" % [r["hoch"], " um" if r["um"] else ""])
		um += int(r["um"])
	return {"gut": gut, "um": um, "text": "%d von %d, Sekunden %s, nicht oben (Höhe) %s" % [gut, laeufe, ",".join(ts), ",".join(hs)]}


func _bahn() -> void:
	"""der Weg des Besitzers: Knopf «Steiler Fels», Power-Mode ein, vorwärts (höchstens zwei Anläufe)"""
	print("== Bahn «Steiler Fels»")
	if fels != null:
		lab.world.remove_child(fels)
		fels.free()
		fels = null
	if lab.groesse != 1.0:
		lab.set_groesse(1.0)
	lab.set_autopower(false)
	var oben := false
	var anlauf := 0
	var x := Vector3.ZERO
	while not oben and anlauf < 2:
		anlauf += 1
		lab.stop_all()
		lab.set_power(false)
		(lab._w["ap_fels_btn"] as Button).pressed.emit()
		await warte(0.5)
		lab.set_power(true)
		lab.start_gang("auto")
		for i in 110 * 120:
			await physics_frame
			if i % 60 == 0:
				x = lab.model.body_xf().origin
				if x.x > 1.7 and x.x < 3.5 and x.y > 0.75:
					oben = true
					break
	ok("Knopf «Steiler Fels»: mit Power oben auf dem Plateau (%d. Anlauf)" % anlauf, oben, "%.2v" % x)


func _lauf() -> void:
	for i in 30:
		await process_frame
	lab = main.roboter
	lab.open()
	await warte(0.3)
	lab.set_variante("k6")
	await warte(0.3)
	var a := OS.get_cmdline_user_args()
	ohne = "--ohne" in a
	kraftlos = "--kraftlos" in a
	spur = "--spur" in a
	mit_auto = "--auto" in a
	if ohne and "kletter_aus" in lab.bew:
		lab.bew.kletter_aus = true
	elif "--hoeher" in a:
		lab.bew.koennen()
		lab.bew.kletter.sicher = 0.40                  # (beim Messen: auch versuchen, was er nicht sicher schafft)
	var laeufe := 6
	var mess := []
	for i in range(a.size() - 1):
		if a[i] == "--mess":
			mess.append(a[i + 1])
		elif a[i] == "--laeufe":
			laeufe = int(a[i + 1])
		elif a[i] == "--nur":
			nur = Array(a[i + 1].split(","))
	if not mess.is_empty():
		for e in mess:
			var t: PackedStringArray = str(e).split(":")
			var s := float(t[2])
			saat = int(t[3]) if t.size() > 3 else 6806
			if lab.groesse != s:
				lab.set_groesse(s)
			var r: Dictionary = await sechsmal(t[0], float(t[1]), s, laeufe)
			print("MESS ", e, " ", r["text"], "  steil %.2f" % steil_gesehen)
		quit(0)
		return
	var t0 := Time.get_ticks_msec()
	if dran("aus"):
		await _aus()
	if dran("fels"):
		await _fels()
	if dran("absatz"):
		await _absatz()
	if dran("bahn"):
		await _bahn()
	if dran("k4"):
		await _k4()
	print("%.0f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
	if errs.is_empty():
		print("RoboterSechsKlettern-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterSechsKlettern-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)


func dran(v: String) -> bool:
	return nur.is_empty() or v in nur


func groesse(s: float) -> void:
	if lab.groesse != s:
		lab.set_groesse(s)


func _aus() -> void:
	print("== ohne Power-Mode und auf ebenem Boden: wie bisher")
	groesse(1.0)
	kraftlos = true
	bauen("fels", 35.0, 1.0)
	await hinstellen(1.0, 0)
	lab.set_autopower(false)
	lab.set_power(false)
	lab.start_gang("auto")
	await warte(6.0)
	ok("ohne Power-Mode vor dem Fels: klettert nicht", lab.bew.kletter == null or not lab.bew.kletter.an)
	kraftlos = false
	lab.stop_all()
	lab.model.root_xf = lab.starts["start"]
	lab.apply_pose("stehen", true)
	lab.set_power(true)
	lab.start_gang("auto")
	await warte(2.0)
	ok("Power-Mode auf ebenem Boden: geht im Gang, klettert nicht", not lab.bew.kletter.an and lab.bew.gang_now == "dreifuss", lab.bew.gang_now)
	lab.stop_all()


func _fels() -> void:
	print("== Felsstufen und glatte Schräge, Power-Mode von Hand (Reibung 0.9: mehr als 42° glatt hält nicht)")
	for e in [["fels", 35.0, 1.0, 1, 6806], ["fels", 35.0, 1.0, 4, 7], ["fels", 35.0, 2.0, 2, 6806], ["fels", 35.0, 4.0, 3, 6806], ["hang", 38.0, 1.0, 2, 0]]:
		groesse(e[2])
		saat = e[4]
		var r: Dictionary = await lauf(e[0], e[1], e[2], e[3])
		if not r["oben"]:                                  # rund einer von zwanzig Läufen bleibt stecken: höchstens zwei Anläufe
			print("  (erster Anlauf: %.2f m hoch, dann steckengeblieben)" % r["hoch"])
			r = await lauf(e[0], e[1], e[2], e[3] + 1)
		ok("%s %d°, %d ×: oben" % ["Fels" if e[0] == "fels" else "Schräge", int(e[1]), int(e[2])], r["oben"] and not r["um"], "%.0f s, %.2f m hoch" % [r["t"], r["hoch"]])
	var gleich := true
	for q in lab.model.bodies:
		var rb: RigidBody3D = q["rb"]
		gleich = gleich and is_equal_approx(rb.physics_material_override.friction, 0.9) and rb.constant_force == Vector3.ZERO \
				and rb.constant_torque == Vector3.ZERO and rb.gravity_scale == 1.0
	ok("die Reibung ist die gleiche geblieben, keine Kraft von aussen", gleich)
	# mitten am Fels anhalten: er bleibt stehen, dann geht es weiter
	groesse(1.0)
	saat = 6806
	bauen("fels", 35.0, 1.0)
	await hinstellen(1.0, 0)
	lab.set_power(true)
	lab.start_gang("auto")
	var unten: float = lab.model.com().y
	for i in 30:                                               # bis er wirklich mitten am Fels ist, nicht nach fester Zeit
		await warte(1.0)
		if lab.model.com().y > maxf(0.25, unten + 0.12):
			break
	lab.stop_all()
	await warte(0.5)
	var c: Vector3 = lab.model.com()
	await warte(3.0)
	var weg: float = c.distance_to(lab.model.com())
	ok("Stopp mitten am Fels: er bleibt stehen", c.y > 0.2 and weg < 0.02, "Höhe %.2f m, verrutscht %.1f cm" % [c.y, weg * 100.0])
	lab.start_gang("auto")
	await warte(6.0)
	ok("und klettert danach weiter", lab.model.com().y > c.y + 0.08, "%.2f → %.2f m" % [c.y, lab.model.com().y])


func _absatz() -> void:
	print("== mit Auto-Power")
	for s in [1.0, 2.0, 4.0]:
		groesse(s)
		var r: Dictionary = await lauf("absatz", 0.13, s, int(s))
		ok("Absatz %d cm, %d ×: Power an, hinauf, Power wieder aus" % [int(13 * s), int(s)], r["oben"] and lab.auto.mit_power >= 1 and not lab.power and lab.auto.zustand == "frei", "%.0f s, %s" % [r["t"], lab.auto.zustand])
	groesse(1.0)
	mit_auto = true
	var f: Dictionary = await lauf("fels", 35.0, 1.0, 0)
	mit_auto = false
	ok("ganzer Fels 35° mit Auto-Power: hinauf, Power wieder aus", f["oben"] and not lab.power, "%.0f s, %s" % [f["t"], lab.auto.zustand])
	var g0: int = lab.auto.gescheitert
	var p0: int = lab.auto.mit_power
	var h: Dictionary = await lauf("absatz", 0.30, 1.0, 0)
	ok("Absatz 30 cm: zu hoch, er versucht es nicht und zeigt es an", not h["oben"] and lab.auto.mit_power == p0 and lab.auto.gescheitert > g0 and not h["um"], lab.auto.zustand)
	lab.set_autopower(false)
	lab.model.root_xf = lab.starts["start"]
	lab.apply_pose("stehen", true)
	await warte(0.3)
	ok("das eingetragene Können: Absatz 13 cm", is_equal_approx(lab.bew.koennen().get("klettert", 0.0), 0.13))


func _k4() -> void:
	print("== der Vierbeiner hat nichts davon")
	lab.set_variante("k4")
	await warte(0.3)
	ok("k4: kein Können eingetragen", lab.bew.koennen().is_empty())
	bauen("fels", 35.0, 1.0)
	await hinstellen(1.0, 0)
	lab.set_power(true)
	lab.start_gang("auto")
	await warte(5.0)
	# (Auto-Power führt ihn um den Fels herum oder hält ihn davor an; klettern darf er nicht)
	ok("k4 im Power-Mode vor dem Fels: klettert nicht", lab.bew.kletter == null and (lab.bew.gang_now == "trab" or lab.auto.zustand in ["umweg", "steht"]) and lab.model.com().y < 0.25, "%s, %s, %.2f m" % [lab.bew.gang_now, lab.auto.zustand, lab.model.com().y])
	lab.stop_all()
