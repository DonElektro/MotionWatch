extends SceneTree
## Test «Ende der Welt beim Frei erkunden» (Nr. sim-81, A): echter Rand, umkehren mit Nebel, Wegweiser, Auswahl, Reisen in jede Welt.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_rand_test.gd" -- --no-update --no-tour
## Ende: «Erkunden-Rand-Test OK» oder «SCRIPT ERROR: Erkunden-Rand-Test: …».

var main
var p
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
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		if f.call():
			return true
		await process_frame
	return f.call()


func _hin(w: Vector3, h: float) -> void:
	p._test = {}
	p.figur.setzen(Vector3(w.x, main.ground_y(w.x, w.z), w.z), h)
	p.haltung = "stehen"
	await wait(0.3)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.set_scene("camping")
	await wait(1.5)
	main.set_hour(13.0)
	ok("Frei erkunden auf dem Campingplatz", main.explore.frei_erkunden() and main.explore.person_on())
	p = main.explore.person
	var r = p.rand
	await wait(0.5)
	ok("zwei Wegweiser an der Strasse", r.tore().size() == 2 and r._wurzel.get_child_count() > 0)
	# neben der Strasse: Nebel, umkehren
	await _hin(Vector3(100, 0, 60), 0.0)
	ok("in der Mitte kein Nebel", r.staerke == 0.0 and not r._nebel.visible)
	await _hin(Vector3(100, 0, 150), PI)
	ok("nahe am Rand Nebel (%.2f)" % r.staerke, r.staerke > 0.2 and r.staerke < 0.6 and r._nebel.visible)
	await _hin(Vector3(100, 0, 172), PI)
	p._test = {"v": Vector2(1, 0), "run": false, "left": 6.0}
	ok("am Rand dreht die Figur um", await _bis(func(): return r.umkehr > 0.0, 8.0))
	var z0: float = p.actor.position.z
	p._test = {}
	ok("… und geht ein paar Schritte zurück", await _bis(func(): return r.umkehr <= 0.0, 8.0) and p.actor.position.z < z0 - 1.0)
	await _hin(Vector3(100, 0, 400), PI)
	ok("nie über den Rand hinaus (%.0f)" % p.actor.position.z, p.actor.position.z <= r.KLEIN + 0.01)
	# am Wegweiser
	var t: Dictionary = r.tore()[0]
	await _hin(t["p"], t["h"])
	await wait(0.6)
	ok("am Wegweiser: Hinweis «Weiterreisen»", p.hinweise.art == "reisen" and p.hinweise.knopf.is_visible_in_tree())
	p.wunsch("klettern")
	ok("… öffnet die Auswahl", await _bis(func(): return p.sachen.menu_offen() and p.sachen.seite == "reisen", 2.0))
	var knoepfe: Array = p.sachen._menu_box.find_children("reise_*", "Button", true, false).map(func(b): return str(b.name))
	ok("vier Ziele, nicht der Campingplatz selbst (%s)" % [knoepfe], knoepfe.size() == 4 and not "reise_camping" in knoepfe)
	p.sachen.menu(false)
	# bis ans Ende der Strasse gehen: die Auswahl kommt von selbst, einmal
	await _hin(Vector3(-170, 0, t["p"].z), PI / 2.0)
	p._test = {"v": Vector2(1, 0), "run": false, "left": 8.0}
	var kam := await _bis(func(): return p.sachen.menu_offen() and p.sachen.seite == "reisen", 10.0)
	ok("am Ende der Strasse kommt die Auswahl von selbst (%.1f m vom Rand, %s)" % [r.rest(p.actor.position), r.info()], kam)
	p._test = {}
	ok("… ohne umzukehren", r.umkehr <= 0.0)
	# reisen: durch alle Welten
	for z in ["ferienpark", "bergtal", "festival", "garten", "camping"]:
		if not p.sachen.menu_offen() or p.sachen.seite != "reisen":
			r.fragen()
		await wait(0.2)
		var b := p.sachen._menu_box.find_child("reise_" + z, true, false) as Button
		ok("%s steht zur Wahl" % z, b != null)
		if b == null:
			continue
		b.pressed.emit()
		await wait(0.2)
		ok("%s: angekommen, als Person" % z, await _bis(func(): return not r.reist, 60.0) and str(main.scene) == z and main.explore.person_on())
		await wait(0.6)
		var tn: Dictionary = r.am_tor(p.actor.position, 9.0)
		ok("%s: am Eingang (%s), %.0f m vom Rand, Bild wieder hell" % [z, tn.get("name", "–"), r.rest(p.actor.position)], not tn.is_empty() and r.rest(p.actor.position) > 2.0 and not r._schwarz.visible)
		var a0: float = r.rest(p.actor.position)
		p._test = {"v": Vector2(1, 0), "run": false, "left": 3.0}
		await wait(3.2)
		ok("%s: der Weg führt hinein (%.1f m)" % [z, r.rest(p.actor.position) - a0], (r.rest(p.actor.position) > a0 + 2.0 or z == "festival") and p.wasser == "")
	# Bergtal: weiter als 180 m, bis zum echten Rand
	main.explore.set_on(false)
	main.set_scene("bergtal")
	await wait(1.5)
	main.explore.frei_erkunden()
	await wait(0.5)
	var bt = main.scenes.data["bergtal"]
	await _hin(bt.WG(150, 700), 0.0)
	ok("Bergtal: 700 m vom Tal-Nullpunkt ist frei", r.staerke == 0.0 and Vector2(p.actor.position.x, p.actor.position.z).length() > 400.0)
	await _hin(bt.WG(-100, -1200), 0.0)
	ok("Bergtal: am echten Rand ist Schluss (%.1f m)" % r.rest(p.actor.position), absf(r.rest(p.actor.position)) < 6.0)
	# ein Ort im Bergtal: dieselbe Welt
	main.explore.set_on(false)
	main.set_scene("wald")
	await wait(1.5)
	main.explore.frei_erkunden()
	await wait(0.5)
	await _hin(Vector3(0, 0, 300), 0.0)
	ok("Ort im Bergtal: über 180 m hinaus (%.0f)" % p.actor.position.z, p.actor.position.z > 290.0)
	print("Erkunden-Rand-Test: %d geprüft, %d Fehler" % [n_ok + errs.size(), errs.size()])
	if errs.is_empty():
		print("Erkunden-Rand-Test OK")
	else:
		print("SCRIPT ERROR: Erkunden-Rand-Test: ", "; ".join(PackedStringArray(errs)))
	quit(0 if errs.is_empty() else 1)
