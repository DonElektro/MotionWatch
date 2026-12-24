extends SceneTree
## Test «Aufstell-Planer: Weitwinkel» (Besitzer 23.12.2026), ohne Bild, echter Simulator:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/planer_test.gd" -- --no-update --no-tour
## Der Planer rechnet das Weitwinkel an dem Platz, der ausprobiert wird, nicht dort, wo MoveEye gerade steht: für jede Halterung
## wird MoveEye wirklich hingestellt und die Lage der echten Kamera mit der gerechneten verglichen. Eigener Mast in der Szene:
## bleibt stehen. Ohne Weitwinkel: nichts. Dazu: die Kapitel-Zahl im Trailer ergibt sich aus der Liste der Kapitel.
## Ende: «Planer-Test OK» oder «SCRIPT ERROR: Planer-Test: …» (Exit 0 / 1).

var main
var errs := []


func ok(what: String, cond: bool, info = null) -> void:
	print(("  ok   " if cond else "  FEHLER ") + what + ("" if cond or info == null else "  (%s)" % str(info)))
	if not cond:
		errs.append(what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _run() -> void:
	await warte(2.0)
	main.eco_idle = false
	main.set_mover(false)
	main.set_scene("camping")
	await warte(2.0)
	main.clear_obstacles()
	var pl = main.planner
	var w = main.weit
	var start: Vector3 = main.rig.global_position
	var yaw0: float = main.rig.rotation.y
	var ziel := start + Vector3(14.0, 0, 9.0)
	var yaw1 := yaw0 + deg_to_rad(130.0)
	for m in ["case", "base", "head_front", "head_rear"]:
		w.mount = m
		main.set_home(start, yaw0)
		await warte(0.6)
		var r: Dictionary = pl._wide_at(ziel, yaw1)      # gerechnet, bevor MoveEye dort steht
		main.set_home(ziel, yaw1)
		await warte(0.6)
		var c: Transform3D = main.cams[1].global_transform
		var fw := -c.basis.z
		var dreh: float = main.head.global_rotation.y - main.rig.global_rotation.y if m.begins_with("head") else 0.0   # wohin der Kopf gerade zeigt
		var soll := wrapf(atan2(-fw.x, -fw.z) - dreh, -PI, PI)
		var ab: float = Vector2(c.origin.x - (r["pos"] as Vector3).x, c.origin.z - (r["pos"] as Vector3).z).length()
		ok("%s: Lage der Kamera stimmt (%.2f m daneben)" % [m, ab], ab < 0.3, [c.origin, r["pos"]])
		ok("%s: Richtung stimmt" % m, absf(wrapf(soll - float(r["yaw"]), -PI, PI)) < deg_to_rad(3.0), [soll, r["yaw"]])
	# sieht vor sich, nicht hinter sich - am neuen Platz, während MoveEye noch am alten steht
	w.mount = "case"
	main.set_home(start, yaw0)
	await warte(0.6)
	pl.night = false
	var k: Dictionary = pl._wide_at(ziel, yaw1)
	var vor := Vector3(-sin(yaw1), 0, -cos(yaw1))
	ok("sieht 8 m vor dem neuen Platz", pl._sees_fixed(k, ziel + vor * 8.0 + Vector3(0, 1, 0)))
	ok("sieht nicht hinter dem neuen Platz", not pl._sees_fixed(k, ziel - vor * 8.0 + Vector3(0, 1, 0)))
	pl.night = true
	ok("nachts nur 12 m weit", not pl._sees_fixed(k, ziel + vor * 14.0 + Vector3(0, 1, 0)))
	# der Mast in der Szene bleibt, wo er ist; ohne Weitwinkel zählt nur der Kopf
	w.mount = "scene"
	await warte(0.4)
	ok("eigener Mast: bleibt stehen", (pl._wide_at(ziel, yaw1)["pos"] as Vector3).distance_to(main.cams[1].global_position) < 0.01)
	w.mount = "none"
	await warte(0.3)
	ok("ohne Weitwinkel: nichts", pl._wide_at(ziel, yaw1).is_empty() == (not w.installed()))
	w.mount = "case"
	pl.open(true)
	await warte(0.3)
	ok("der Planer rechnet (%d %%)" % int(pl.stats["pct"]), int(pl.stats["n"]) > 50 and float(pl.stats["pct"]) >= float(pl.stats["head_pct"]))
	pl.open(false)
	# Trailer: die Zahl der Kapitel
	var KA = load("res://scripts/kit_abenteuer.gd")
	var TB = load("res://scripts/trailer_buehne.gd")
	var worte := {5: "Fünf", 6: "Sechs", 7: "Sieben", 8: "Acht", 9: "Neun", 10: "Zehn"}
	ok("Trailer: %s Kapitel wie in der Liste" % TB.kapitel_wort(), TB.kapitel_wort() == worte.get(KA.kapitel_liste().size(), str(KA.kapitel_liste().size())))
	if errs.is_empty():
		print("Planer-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Planer-Test: " + str(e))
		quit(1)
