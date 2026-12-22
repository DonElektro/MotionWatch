extends SceneTree
## CI: --fixed-fps 60
## Test «Fahrzeuge aus der Höhle hinaus» (Besitzer 21.12.2026 Nr. 46): Quad und Mover fahren in der geheimen Höhle im Bergtal
## (hoehle_labor.gd / hoehle_roboter.gd) mit derselben echten Fahrdynamik wie im Labor aus der Halle durch den Felsgang hinaus
## ins Tal. Ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_hoehle_test.gd" -- --no-update --no-tour
## Geprüft je Fahrzeug: wählbar und gebaut, Lenkarten als «Gangart», Losfahren (Physik an), fährt gelenkt von der Halle durch
## den Gang hinaus (draussen, nicht mehr «innen», Untergrund bekannt, Räder am Boden, nicht überschlagen), Faktor immer 1 ×
## (kein Schub: echte Fahrdynamik), zurück ins Labor.
## Ende: «Fahrzeug-Höhle-Test OK» oder «SCRIPT ERROR: Fahrzeug-Höhle-Test: …» (Exit-Code 0 / 1).

const Bt = preload("res://scripts/bergtal.gd")
const HL = preload("res://scripts/hoehle_labor.gd")

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
		print("  ok ", what, ("  (" + detail + ")") if detail != "" else "")
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
		print("  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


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


func _ende() -> void:
	if errs.is_empty():
		print("Fahrzeug-Höhle-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Fahrzeug-Höhle-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _run() -> void:
	main.set_scene("bergtal")
	ok("Bergtal geladen", await _bis(func(): return main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null, 90.0))
	await wait(1.5)
	var b = main.scenes.data.get("bergtal", null)
	var ex = main.explore
	var hl = ex.get_node_or_null("hoehle_labor")
	if b == null or hl == null:
		ok("Höhle da", false)
		_ende()
		return
	ex.frei_erkunden()
	await wait(0.5)
	var p = ex.person
	var vor := HL.tal_xz(-6.0, 0.0)
	p.place(b.W(Vector3(vor.x, Bt.H(vor.x, vor.y), vor.y)))
	ok("Höhle gebaut", await _bis(func(): return bool(hl.info()["gebaut"]), 10.0))
	hl.control({"do": "hin"})
	ok("im Labor der Höhle (Auswahl)", await _bis(func(): return str(hl.modus) == "wahl", 15.0))
	for v in ["q4", "mover", "wagen"]:
		await _hinaus(hl, b, v)
	_ende()


func _hinaus(hl, b, v: String) -> void:
	var nm: String = {"q4": "Quad", "mover": "Mover", "wagen": "Wanderwagen"}[v]
	hl.control({"do": "wahl", "modell": v, "gang": "auto"})
	await wait(0.3)
	var robo = hl.robo
	ok(nm + ": gewählt und gebaut", robo.gebaut() and str(robo.variante) == v and robo.ist_fahrzeug())
	var gg: Array = robo.gaenge().map(func(e): return str(e[0]))
	if v == "wagen":                                 # Wanderwagen (22.12.2026): the «Gangart» is the Hilfe-Stufe
		ok(nm + ": Hilfe-Stufen als Gangart (%s)" % ", ".join(PackedStringArray(gg)), gg == ["h0", "h1", "h2", "h3", "h4"] and str(robo.gang) in gg)
	else:
		ok(nm + ": Lenkarten als Gangart (%s)" % ", ".join(PackedStringArray(gg)), gg == ["panzer", "auto", "allrad"] and str(hl.gangart) == "auto")
	hl.control({"do": "los"})
	await wait(0.5)
	ok(nm + ": Losfahren (Physik an, 120 / s)", robo.aktiv and Engine.physics_ticks_per_second == 120)
	ok(nm + ": Faktor 1 × (echte Fahrdynamik, kein Schub)", float(robo.faktor()) == 1.0)
	await _bis(func(): return hl.platte_offen(), 30.0)   # the plate opens
	var a_min := 99.0
	var draussen_t := -1.0
	var gekippt := false
	for schritt in range(int(40.0 / 0.1)):           # 40 s of the robot's time (physics steps, not the clock)
		for k in range(12):
			await physics_frame
		var c: Vector3 = robo.model.com()
		var q: Vector3 = hl.lokal(c)
		a_min = minf(a_min, q.x)
		gekippt = gekippt or bool(robo.model.gekippt)
		# steer along the axis of the gang (b = 0), out (a smaller)
		var ziel: Vector3 = hl.W(q.x - 3.0, q.y, 0.0)
		var d := ziel - c
		d.y = 0.0
		var f: Vector3 = robo.richtung()
		var wink := f.signed_angle_to(d.normalized(), Vector3.UP)   # + = links
		hl.control({"do": "fahren", "v": 0.7, "r": clampf(-wink * 2.5, -1.0, 1.0)})
		var tk := schritt * 100
		if schritt % 10 == 0:
			print("    t %.1f a %.2f b %.2f y %.2f tempo %.2f Räder %d gekippt %s innen %s neigung %s" % [tk / 1000.0, q.x, q.z, q.y, float(robo.model.tempo),
					int(robo.model.kontakte), str(robo.model.gekippt), str(robo.innen), str(robo.model.neigung)])
		if q.x < -5.0 and draussen_t < 0.0:
			draussen_t = schritt * 0.1
		if q.x < -9.0:
			break
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	await wait(1.0)
	var c2: Vector3 = robo.model.com()
	var tv: Vector3 = b.V(c2)
	var gh: float = Bt.H(tv.x, tv.z)
	var fz: Dictionary = robo.model.info_fz()
	print("  %s: a min %.1f m, draussen nach %.1f s, %s, Boden %.2f, Schwerpunkt %.2f, Räder am Boden %d" % [nm, a_min, draussen_t, str(robo.info()), gh, tv.y, int(fz["kontakte"])])
	ok(nm + ": aus der Höhle hinaus (a = %.1f m vor der Platte)" % a_min, a_min < -5.0)
	ok(nm + ": draussen, nicht mehr «innen», Untergrund bekannt (%s)" % str(robo.untergrund), not bool(robo.innen) and str(robo.untergrund) not in ["", "hoehle"])
	ok(nm + ": steht auf dem Gelände (Räder am Boden %d)" % int(fz["kontakte"]), tv.y > gh - 0.1 and tv.y < gh + 1.0 and int(fz["kontakte"]) >= (2 if v == "wagen" else 3))
	ok(nm + ": nicht überschlagen", not gekippt)
	ok(nm + ": Boden draussen erkannt (%s)" % str(fz["raeder_info"][0]["boden"]), str(fz["raeder_info"][0]["boden"]) in ["fels", "kies", "gras", "schnee", "schlamm"])
	hl.control({"do": "fahren"})
	robo.ins_labor()
	await wait(0.5)
	ok(nm + ": zurück im Labor (eingefroren)", not robo.aktiv and robo.innen)
