extends SceneTree
## Test «Steile Wände beim Frei erkunden» (Nr. sim-81, B): bis 35 Grad normal, bis 42 Grad langsam mit den Händen, darüber rutschen,
## auch nach einem Sprung; Wanderwege und Klettersteige gehen überall; Schalter «Überall hochlaufen»; alle Ziele bleiben erreichbar.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_hang_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 30
## (fester Takt: gezählt wird in Spielsekunden, auf einem vollen Rechner lief die Figur sonst in der gleichen Zeit weniger weit)
## Ob jedes Ziel erreichbar ist, rechnet werkzeuge/erkunden_hang_karte.gd (PRUEFEN=1). Ende: «Erkunden-Hang-Test OK» oder «SCRIPT ERROR: …».

const Hang = preload("res://scripts/erkunden_hang.gd")
var main
var p
var b
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(f: Callable, s: float) -> bool:
	var t := 0.0
	while t < s:
		if f.call():
			return true
		await process_frame
		t += root.get_process_delta_time()
	return f.call()


func _hang(von: float, bis: float) -> Array:
	"""[place (world), heading uphill] on an even slope of von … bis degrees, 8 m long, free, no way near, no water"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in range(60000):
		var w: Vector3 = b.WG(rng.randf_range(-900, 900), rng.randf_range(-900, 900))
		var s := Hang.steigung(main, w.x, w.z)
		var g := rad_to_deg(atan(s.length()))
		if g < von or g > bis:
			continue
		var d := s.normalized()
		var gut := true
		for k in range(-3, 9):
			var q := w + Vector3(d.x, 0, d.y) * k
			var g2 := rad_to_deg(atan(Hang.steigung(main, q.x, q.z).length()))
			if g2 < von or g2 > bis or p.hang._weg(q) or main.keep_out(Vector2(q.x, q.z), 0.6, true, true).distance_to(Vector2(q.x, q.z)) > 0.01 \
					or str(load("res://scripts/erkunden_welt.gd").wasser(main, Vector3(q.x, main.ground_y(q.x, q.z), q.z)).get("art", "")) != "":
				gut = false
				break
		if gut:
			return [Vector3(w.x, main.ground_y(w.x, w.z), w.z), atan2(-d.x, -d.y)]
	return []


func _geh(ort: Array, s: float, v := Vector2(1, 0), rennt := false) -> Dictionary:
	"""from ort uphill for s seconds: {hoch, weit, haende, rutscht, v}"""
	p.figur.setzen(ort[0], ort[1])
	p.haltung = "stehen"
	await wait(0.4)
	p.actor.heading = ort[1]
	p.actor.rotation.y = ort[1]
	var a0: Vector3 = p.actor.position
	var o := {"haende": false, "rutscht": false, "max": 0.0}
	p._test = {"v": v, "run": rennt, "left": s}
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()
		o["haende"] = o["haende"] or p.hang.haende
		o["rutscht"] = o["rutscht"] or p.hang.rutscht
		o["max"] = maxf(o["max"], p.actor.position.y - a0.y)
	p._test = {}
	o["hoch"] = p.actor.position.y - a0.y
	o["weit"] = Vector2(p.actor.position.x - a0.x, p.actor.position.z - a0.z).length()
	o["v"] = o["weit"] / s
	return o


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.bt_season = "sommer"
	main.set_scene("bergtal")
	await wait(2.0)
	b = main.scenes.data["bergtal"]
	main.weather = "clear"
	main.set_hour(13.0)
	main.explore.set_on(true)
	main.explore.set_person(true)
	await wait(1.0)
	p = main.explore.person
	ok("Person unterwegs, Schalter ab Werk aus, Regel gilt", main.explore.person_on() and not main.ex_ueberall and p.hang.gilt())
	var sanft := _hang(24.0, 33.0)
	var mittel := _hang(36.0, 41.0)
	var wand := _hang(47.0, 62.0)
	ok("drei Hänge gefunden (%s, %s, %s)" % [sanft.size(), mittel.size(), wand.size()], not sanft.is_empty() and not mittel.is_empty() and not wand.is_empty())
	var r := await _geh(sanft, 3.0)
	ok("bis 35 Grad normal hinauf (%.1f m, %.2f m/s)" % [r["hoch"], r["v"]], r["hoch"] > 1.2 and not r["haende"] and not r["rutscht"])
	var v_sanft: float = r["v"]
	r = await _geh(mittel, 4.0)
	ok("bis 42 Grad langsam mit den Händen (%.1f m, %.2f m/s)" % [r["hoch"], r["v"]], r["hoch"] > 0.8 and r["haende"] and not r["rutscht"] and r["v"] < v_sanft * 0.75)
	r = await _geh(wand, 3.0)
	ok("steiler: rutscht zurück (%.1f m, höchstens %.1f m)" % [r["hoch"], r["max"]], r["rutscht"] and r["hoch"] < -0.5 and r["max"] < 0.8)
	r = await _geh(wand, 3.0, Vector2(1, 0), true)
	ok("auch rennend (%.1f m, höchstens %.1f m)" % [r["hoch"], r["max"]], r["rutscht"] and r["hoch"] < -0.5 and r["max"] < 0.8)
	# springen hilft nicht
	p.figur.setzen(wand[0], wand[1])
	await wait(0.2)
	var y0: float = p.actor.position.y
	var hoechst := 0.0
	for i in range(8):
		p.wunsch("sprung")
		p._test = {"v": Vector2(1, 0), "run": true, "left": 0.5}
		var t := 0.0
		while t < 0.5:
			await process_frame
			t += root.get_process_delta_time()
			hoechst = maxf(hoechst, p.actor.position.y - y0)
	ok("Springen hilft auch nicht (%.1f m, höchstens %.1f m)" % [p.actor.position.y - y0, hoechst], p.actor.position.y < y0 - 0.5 and hoechst < 1.8)
	ok("unten hört das Rutschen auf", await _bis(func(): return not p.hang.rutscht and p.figur.zustand == "boden", 60.0))
	# der Entwickler-Schalter: wie früher
	main.ex_ueberall = true
	r = await _geh(mittel, 3.0)
	ok("«Überall hochlaufen»: wie früher, ohne Hände, ohne Rutschen (%.1f m)" % r["hoch"], r["hoch"] > 1.0 and not r["haende"] and not r["rutscht"])
	p.figur.setzen(wand[0], wand[1])
	await wait(1.0)
	ok("… und an der Wand bleibt man stehen (%.2f m)" % (p.actor.position.y - wand[0].y), absf(p.actor.position.y - wand[0].y) < 0.1)
	main.ex_ueberall = false
	# ein Klettersteig von unten bis oben, dann wieder hinunter
	for st in Hang.STEIGE.slice(0, 1):
		var a0: Vector2 = st[1][0]
		var a1: Vector2 = st[1][-1]
		var u: Vector3 = b.WG(a0.x, a0.y)
		var o: Vector3 = b.WG(a1.x, a1.y)
		for zurueck in [false, true]:
			var von := o if zurueck else u
			var bis := u if zurueck else o
			var d := Vector2(bis.x - von.x, bis.z - von.z).normalized()
			p.figur.setzen(Vector3(von.x, main.ground_y(von.x, von.z), von.z), atan2(-d.x, -d.y))
			await wait(0.3)
			var hand := false
			var t := 0.0
			while t < 90.0 and Vector2(bis.x - p.actor.position.x, bis.z - p.actor.position.z).length() > 2.5:
				p.actor.heading = atan2(-(bis.x - p.actor.position.x), -(bis.z - p.actor.position.z))
				p._test = {"v": Vector2(1, 0), "run": true, "left": 0.5}
				await process_frame
				t += root.get_process_delta_time()
				hand = hand or p.hang.haende
			p._test = {}
			ok("%s %s: geschafft in %.0f s, mit den Händen (noch %.1f m)" % [st[0], "hinunter" if zurueck else "hinauf", t, Vector2(bis.x - p.actor.position.x, bis.z - p.actor.position.z).length()], t < 90.0 and hand)
	# als Hund gilt die Regel nicht
	p.figur.setzen(sanft[0], sanft[1])
	print("Erkunden-Hang-Test: %d geprüft, %d Fehler" % [n_ok + errs.size(), errs.size()])
	if errs.is_empty():
		print("Erkunden-Hang-Test OK")
	else:
		print("SCRIPT ERROR: Erkunden-Hang-Test: ", "; ".join(PackedStringArray(errs)))
	quit(0 if errs.is_empty() else 1)
