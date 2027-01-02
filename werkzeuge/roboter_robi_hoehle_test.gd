extends SceneTree
## CI: --fixed-fps 60
## Test «Robi in der Höhle im Bergtal» (Nr. robi-1), ohne Bild: dort gebaut mit derselben Stelle wie im Labor. Geprüft:
##   · wählbar, ab Werk «Gehen», eingefroren im Labor · geht in der Halle, im Felsgang und draussen auf dem Vorplatz, immer 1 ×
##     (kein Schub: er würde ihn umwerfen) · dreht · rennt in Halle und Gang, bremst vor der Wand, springt · Power-Mode · 2 × ist zu gross für den Gang · die Leiste nennt ihn · zurück ins Labor
##   cd simulator3d && <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_robi_hoehle_test.gd" -- --no-update --no-tour
## Ende: «RoboterRobiHoehle-Test OK» oder «SCRIPT ERROR: RoboterRobiHoehle-Test: …» (Exit-Code 0 / 1).

const Bt = preload("res://scripts/bergtal.gd")
const HL = preload("res://scripts/hoehle_labor.gd")
var main
var hl
var errs := []


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + " (" + detail + ")")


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


func _schritte(n: int) -> void:
	for i in range(n):
		await physics_frame


func _geht(wo: String, xf: Transform3D, n: int, r := 0.0) -> void:
	hl.control({"do": "fahren"})
	hl.robo.versetzen(xf)
	await _schritte(120)
	var c: Vector3 = hl.robo.model.com()
	var f0: Vector3 = hl.robo.richtung()
	hl.control({"do": "fahren", "v": 0.0 if r != 0.0 else 1.0, "r": r})
	await _schritte(n)
	var d: Vector3 = hl.robo.model.com() - c
	var weg := Vector2(d.x, d.z).length()
	var dreh := rad_to_deg(f0.angle_to(hl.robo.richtung()))
	var auf: bool = hl.robo.model.body_xf().basis.y.y > 0.9 and hl.robo.bew.zustand == ""
	ok(wo, auf and (dreh > 50.0 if r != 0.0 else weg > float(n) / 120.0 * 0.4 * 0.5) and float(hl.robo.faktor()) == 1.0,
			"%.2f m, %.0f°, × %.0f, %s" % [weg, dreh, hl.robo.faktor(), str(hl.robo.bew.werte())])
	hl.control({"do": "fahren"})


func _rennt(wo: String, xf: Transform3D, v_min: float) -> void:
	"""with the gait «Rennen», 7 s forwards: never into a wall, never a fall"""
	hl.control({"do": "fahren"})
	hl.robo.set_gang("rennen")
	hl.robo.versetzen(xf)
	await _schritte(120)
	var stuerze: int = hl.robo.bew.stuerze
	var c: Vector3 = hl.robo.model.com()
	var v := 0.0
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	for i in range(840):
		await physics_frame
		v = maxf(v, Vector2(hl.robo.model.com_tempo().x, hl.robo.model.com_tempo().z).length())
	var d: Vector3 = hl.robo.model.com() - c
	ok(wo, hl.robo.bew.stuerze == stuerze and hl.robo.bew.zustand in ["", "rennt"] and v > v_min and (v_min > 0.0 or hl.robo.model.com_tempo().length() < 1.0),
			"%.2f m, bis %.2f m/s, %s" % [Vector2(d.x, d.z).length(), v, str(hl.robo.bew.werte())])
	hl.control({"do": "fahren"})
	await _schritte(300)
	hl.robo.set_gang("gehen")


func _flach(um: Vector2, f: Vector3) -> Vector2:
	"""the flattest 3 m to walk within 30 m (valley metres)"""
	var beste := um
	var wert := INF
	var f2 := Vector2(f.x, f.z).normalized()
	for i in range(-15, 16):
		for j in range(-15, 16):
			var q := um + Vector2(i, j) * 2.0
			var hs := []
			for k in range(-1, 5):
				for s in [-0.6, 0.0, 0.6]:
					var o: Vector2 = q + f2 * float(k) + f2.orthogonal() * float(s)
					hs.append(Bt.H(o.x, o.y))
			var w: float = hs.max() - hs.min()
			if w < wert:
				wert = w
				beste = q
	print("  flachste Stelle: %.2f m Höhenunterschied auf 5 m" % wert)
	return beste


func _run() -> void:
	main.set_scene("bergtal")
	ok("Bergtal geladen", await _bis(func(): return main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null, 90.0))
	await wait(1.5)
	var b = main.scenes.data.get("bergtal", null)
	var ex = main.explore
	hl = ex.get_node_or_null("hoehle_labor")
	ex.frei_erkunden()
	await wait(0.5)
	var vor := HL.tal_xz(-6.0, 0.0)
	ex.person.place(b.W(Vector3(vor.x, Bt.H(vor.x, vor.y), vor.y)))
	ok("Höhle gebaut", await _bis(func(): return bool(hl.info()["gebaut"]), 10.0))
	hl.control({"do": "hin"})
	ok("im Labor der Höhle (Auswahl)", await _bis(func(): return str(hl.modus) == "wahl", 240.0))
	hl.control({"do": "wahl", "modell": "robi", "gang": "ki"})
	await wait(0.3)
	var robo = hl.robo
	ok("gewählt und gebaut, Gangart «gehen»", robo.gebaut() and str(robo.variante) == "robi" and robo.ist_robi() and str(robo.gang) == "gehen", str(robo.info()))
	ok("passt durch den Gang", robo.passt_in_gang(HL.OEFF_B, HL.OEFF_H), "%.2v m" % robo.umriss())
	hl.set_groesse(2.0, false)
	await wait(0.3)
	ok("2 × gebaut, zu gross für den Gang", absf(robo.umriss().y - 3.6) < 0.2 and not robo.passt_in_gang(HL.OEFF_B, HL.OEFF_H), "%.2v" % robo.umriss())
	hl.set_groesse(1.0, false)
	hl.control({"do": "los"})
	await wait(0.3)
	var B: Basis = robo.start_xf.basis
	await _geht("Halle: geht", robo.start_xf, 480)
	await _geht("Halle: dreht", robo.start_xf, 300, 1.0)
	await _geht("Felsgang: geht, kein Schub", Transform3D(B, hl.W(12.0, 0.0, 0.0)), 480)
	var pa := _flach(HL.tal_xz(-14.0, 0.0), B.x)
	await _geht("draussen auf der Wiese: geht, kein Schub", Transform3D(B, b.W(Vector3(pa.x, Bt.H(pa.x, pa.y), pa.y))), 480)
	await _rennt("Felsgang: rennt", Transform3D(B, hl.W(12.0, 0.0, 0.0)), 1.2)
	var Q: Basis = B * Basis(Vector3.UP, PI * 0.5)         # (the hall is 24 m wide: begin 6 m from the wall)
	await _rennt("Halle: rennt, bremst vor der Wand", Transform3D(Q, robo.start_xf.origin + Q.x * 6.0), 0.0)
	robo.versetzen(robo.start_xf)
	await _schritte(120)
	robo.bew.start_ablauf("hochsprung")
	await _schritte(600)
	ok("Halle: Hochsprung", robo.bew.zustand == "" and float(robo.bew.letzter_sprung.get("hoch", 0.0)) > 0.3, str(robo.bew.werte()))
	await wait(0.4)
	ok("die Leiste nennt ihn", hl._hud_lbl.text.contains("Robi") and (hl._w["tempo_text"] as Label).text.contains("Robi"), hl._hud_lbl.text)
	hl.set_power(true)
	ok("Power-Mode", robo.model.power and robo.model._leucht.all(func(q): return q.visible) and robo.bew.flott > 1.0)
	hl.set_power(false)
	hl.zurueck()
	await wait(0.4)
	ok("zurück im Labor, aufrecht und eingefroren", not robo.aktiv and robo.model.body_xf().basis.y.y > 0.99 and robo.model.com().distance_to(robo.start_xf.origin) < 1.3, "%.2v" % (robo.model.com() - robo.start_xf.origin))
	if errs.is_empty():
		print("RoboterRobiHoehle-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterRobiHoehle-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
