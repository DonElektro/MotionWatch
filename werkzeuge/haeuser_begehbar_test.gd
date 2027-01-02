extends SceneTree
## Test Häuser zum Hineingehen (Nr. haeuser-1), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/haeuser_begehbar_test.gd" -- --no-update --no-inhalte
## Baut den Ferienpark mit MW_HAEUSER=alt und neu und prüft bei Rezeption, Laden und Restaurant:
##   1. alt: keine neuen Häuser, dieselben Hindernisse; auch neu sind sie gleich, solange niemand hinein will
##   2. die eigene Figur geht durch die Tür hinein und wieder heraus, die Tür geht auf und wieder zu
##   3. die Wände halten (auch beim Schnelllauf), Boden und Stufen im Restaurant 0.6 m hoch
##   4. Leute sind da, aber weder Besucher noch auf einer Ebene der Kameras von MoveEye; in der leichten Fassung zwei, ohne Licht
##   5. weit weg: wieder die alten Hindernisse und die alte Bodenhöhe, keine Leute
##   6. Standort «rezeption»: die Tür des Türsensors geht mit, ohne Meldung · Schild passt auf die Tafel · Szenenwechsel räumt auf
## Mit --ohne-luecke (Wand ohne Türlücke) MUSS er rot werden.
## Ende: «Begehbar-Test OK» oder «SCRIPT ERROR: Begehbar-Test: …» (Exit-Code 0 / 1).

var main
var errs := []
var n_ok := 0
var Begehbar


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	OS.set_environment("MW_MASCHINEN", "aus")             # Nr. sim-74: die Geräte sind neu und gewollt, hier zählen nur die Häuser
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _hind() -> Array:
	var out := []
	for o in main.obstacles:
		out.append("%s %s %s %s" % [(o["c"] as Vector2).snapped(Vector2(0.01, 0.01)), o.get("h", o.get("r")), o["po"], o.get("ht", 0)])
	return out


func _hoehen(haus: Transform3D) -> Array:
	var out := []
	for x in [-9.0, -3.0, 0.0, 3.0, 9.0]:
		for z in [-7.0, 0.0, 5.5, 6.2, 9.0]:
			var p := haus * Vector3(x, 0, z)
			out.append(snappedf(main.ground_y(p.x, p.z), 0.001))
	return out


func _bauen(alt: bool, ort := "zelt") -> void:
	OS.set_environment("MW_HAEUSER", "alt" if alt else "")
	main.fp_spot = ort
	main.set_scene("ferienpark")
	await wait(1.0)


func _haeuser() -> Dictionary:
	var out := {}
	for b in main.scenes.root.find_children("begehbar", "Node3D", true, false):
		out[b.e["art"]] = b
	return out


func _geh(ziel: Vector3, secs: float) -> void:
	"""die eigene Figur geht geradeaus auf das Ziel zu (Welt), höchstens secs"""
	var p = main.explore.person
	var bis := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < bis:
		var v: Vector3 = ziel - p.figur.pos()
		v.y = 0.0
		if v.length() < 0.25:
			break
		p.actor.heading = atan2(-v.x, -v.z)
		p.actor.rotation.y = p.actor.heading
		p.test_walk(Vector2(1, 0), 0.3, false)
		await process_frame
	p.test_walk(Vector2.ZERO, 0.0, false)
	await process_frame


func _run() -> void:
	await wait(2.0)
	Begehbar = load("res://scripts/haeuser_begehbar.gd")
	Begehbar.ohne_luecke = "--ohne-luecke" in OS.get_cmdline_user_args()
	main.auto_perf = false
	main.eco_idle = false                                         # sonst ruht der Simulator hier (leeres HOME, wie im CI)
	var war := [main.ex_schnell, main.ex_ptempo]
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("medium")
	load("res://scripts/quality.gd").set_lite(false)
	await _bauen(true)
	var alt := _hind()
	ok("alt: kein neues Haus", _haeuser().is_empty() and main.scenes.root.find_child("haeuser", true, false) == null)
	await _bauen(true)
	var alt2 := _hind()                                           # was ohnehin bei jedem Bau zufällig anders liegt
	await _bauen(false)
	var neu := _hind()
	var zufall := alt.filter(func(x): return not x in alt2).size()
	var anders := alt.filter(func(x): return not x in neu).size()
	ok("Hindernisse gleich wie früher (%d, %d; verschieden %d, Zufall %d)" % [alt.size(), neu.size(), anders, zufall], alt.size() == neu.size() and anders <= zufall)
	var hs := _haeuser()
	ok("drei Häuser zum Hineingehen", hs.size() == 3)
	main.control({"action": "spielbereich", "do": "frei"})
	await wait(0.5)
	var fp = main.explore.person
	ok("eigene Figur da", fp.ok())
	for art in ["reception", "shop", "restaurant"]:
		var b = hs[art]
		var lage: Transform3D = b.global_transform
		var y_alt := _hoehen(lage)
		var t: Array = b.plan["tuer"]
		var innen: Rect2 = b.plan["raum"]
		var y0 := float(b.plan["boden"])
		var aussen := lage * Vector3(t[0], 0, t[1] + 2.7)
		var drin := lage * Vector3(t[0], 0, t[1] - 1.3)
		fp.place(aussen)
		await wait(0.6)
		ok(art + ": Wände statt Block", b.getauscht)
		ok(art + ": Tür zu, solange niemand davor steht", b.auf == 0.0)
		await _geh(drin, 9.0)
		var q: Vector3 = b._lage_i * fp.figur.pos()
		ok(art + ": durch die Tür hinein %s" % q.snapped(Vector3.ONE * 0.01), innen.has_point(Vector2(q.x, q.z)))
		ok(art + ": Tür offen", b.auf > 0.9)
		ok(art + ": Boden innen %.2f" % q.y, absf(q.y - y0) < 0.03)
		b.e["stufe"] = maxi(1, int(b.e["stufe"]))
		await wait(0.3)
		ok(art + ": zwei Flügel, offen verschoben", b._fluegel.size() == 2 and b._fluegel.all(func(f): return f[0].visible and (f[0].position.distance_to(f[1]) > 0.4 or absf(f[0].rotation.y) > 1.2)))
		# an jede Wand laufen, die Figur bleibt im Raum (rennen, auch schnell)
		main.ex_schnell = true
		main.ex_ptempo = 40.0
		var raus := 0
		for k in range(8):
			fp.actor.heading = lage.basis.get_euler().y + k * PI / 4.0 + 0.1
			fp.actor.rotation.y = fp.actor.heading
			if absf(wrapf(k * PI / 4.0 - PI, -PI, PI)) < 0.9:       # Richtung Tür: dort darf sie hinaus
				continue
			fp.test_walk(Vector2(1, 0), 0.7, true)
			await wait(0.8)
			q = b._lage_i * fp.figur.pos()
			if not innen.grow(0.01).has_point(Vector2(q.x, q.z)):
				raus += 1
			fp.place(drin)
			await wait(0.1)
		main.ex_schnell = war[0]
		main.ex_ptempo = war[1]
		ok(art + ": Wände halten von innen", raus == 0)
		var steckt := 0                                           # von aussen neben der Tür
		for x in [innen.position.x + 0.8, innen.position.x + 2.0]:
			fp.place(lage * Vector3(x, 0, t[1] + 2.4))
			await wait(0.1)
			await _geh(lage * Vector3(x, 0, 0), 1.6)
			q = b._lage_i * fp.figur.pos()
			if q.z < t[1]:
				steckt += 1
		ok(art + ": Wand hält von aussen", steckt == 0)
		# Leute
		var bis := Time.get_ticks_msec() + 15000
		while b.leute.size() < 4 and Time.get_ticks_msec() < bis:
			await wait(0.2)
		ok(art + ": vier Leute", b.leute.size() == 4)
		await wait(1.2)
		var falsch := 0
		var zeigt := 0
		for a in b.leute:
			for g in a.find_children("*", "GeometryInstance3D", true, false):
				if g.layers & 3 and g.visible:
					falsch += 1
				if g.layers & main.HELPER_LAYER:
					zeigt += 1
			var pa: Vector3 = b._lage_i * a.global_position
			if absf(pa.y - y0) > 0.03 or not innen.has_point(Vector2(pa.x, pa.z)):
				falsch += 1
		ok(art + ": MoveEye sieht sie nicht, die Ansicht schon", falsch == 0 and zeigt > 0)
		ok(art + ": nicht unter den Besuchern", b.leute.all(func(a): return a.get_parent() != main.visitors))
		ok(art + ": höchstens zwei Lampen", b._lampen.size() == 2)
		# hinaus
		fp.place(drin)
		await wait(0.3)
		await _geh(aussen + lage.basis * Vector3(0, 0, 0.6), 9.0)      # klar weiter weg als TUER_ZU (2.6 m), auch bei 5 Bildern je Sekunde
		q = b._lage_i * fp.figur.pos()
		ok(art + ": wieder heraus %s" % q.snapped(Vector3.ONE * 0.01), q.z > t[1] + 2.4)
		await wait(1.2)
		ok(art + ": Tür wieder zu", b.auf == 0.0 and (b._tuer_ob["c"] as Vector2).length() < 1.0e5)
		if art == "restaurant":
			var h := []
			for z in [2.2, 1.7, 1.4, 1.1, 0.7, 0.3]:
				var pz := lage * Vector3(0, 0, t[1] + z)
				h.append(main.ground_y(pz.x, pz.z) - lage.origin.y)
			ok("restaurant: Stufen steigen auf 0.6 m %s" % str(h), h[0] < 0.1 and h[5] > 0.59 and range(5).all(func(i): return h[i + 1] >= h[i] - 0.001 and h[i + 1] - h[i] < 0.3))
		fp.place(lage * Vector3(0, 0, 90.0))
		main.view_cam.global_position = lage * Vector3(0, 5, 95.0)
		await wait(1.0)
		ok(art + ": weit weg gilt wieder der Block, keine Leute", not b.getauscht and b.leute.is_empty())
		ok(art + ": Bodenhöhe wie vorher", _hoehen(lage) == y_alt)
	var jetzt := _hind().filter(func(x): return not x.begins_with("(1000000"))
	ok("am Ende wieder dieselben Hindernisse", neu.all(func(x): return x in jetzt) and jetzt.size() == neu.size())
	for l in main.scenes.root.find_children("*", "Label3D", true, false):
		if str(l.text).contains("Seeblick") and l.layers == 1:
			ok("Schild passt auf die Tafel (%.2f m)" % l.get_aabb().size.x, l.get_aabb().size.x < 4.4)
	# leichte Fassung
	load("res://scripts/quality.gd").set_lite(true)
	await _bauen(false)
	hs = _haeuser()
	main.control({"action": "spielbereich", "do": "frei"})
	await wait(0.3)
	fp = main.explore.person
	fp.place(hs["shop"].global_transform * Vector3(2.4, 0, 1.0 + 3.0 + 2.0))
	await wait(3.0)
	ok("leicht: zwei Leute, kein Licht", hs["shop"].leute.size() == 2 and hs["shop"]._lampen.is_empty())
	load("res://scripts/quality.gd").set_lite(false)
	# Standort «rezeption»
	await _bauen(false, "rezeption")
	hs = _haeuser()
	main.control({"action": "spielbereich", "do": "frei"})
	await wait(0.3)
	fp = main.explore.person
	var r = hs["reception"]
	fp.place(r.global_transform * Vector3(3.6, 0, 7.0))
	await wait(0.3)
	await _geh(r.global_transform * Vector3(3.6, 0, 2.7), 9.0)
	var q2: Vector3 = r._lage_i * fp.figur.pos()
	ok("Standort rezeption: hinein, Türblatt offen, keine Meldung", q2.z < 3.8 and main.door_node.rotation.y < -1.2 and not main.door_open)
	main.fp_spot = "zelt"
	main.set_scene("camping")
	await wait(1.0)
	ok("Szenenwechsel räumt auf", _haeuser().is_empty() and Begehbar._innen_an.is_empty())
	if errs.is_empty():
		print("Begehbar-Test OK (%d)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Begehbar-Test: ", " · ".join(errs))
		quit(1)
