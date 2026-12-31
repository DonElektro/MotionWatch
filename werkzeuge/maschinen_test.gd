extends SceneTree
## Maschinen und Geräte (Nr. sim-74): Netze (Masse, Grösse, Dreiecke), aufgestellt in jedem Ort, frei von Hindernissen, nicht auf dem
## eigenen Platz, passend zur Jahreszeit, mit Zwilling im Wärmebild; mit MW_HAEUSER=alt nichts.
##   godot --headless --path simulator3d --script ../werkzeuge/maschinen_test.gd   (Exit-Code 0 = gut)
const Ma = preload("res://scripts/maschinen.gd")
const Hang = preload("res://scripts/erkunden_hang.gd")
const MO = preload("res://scripts/maschinen_orte.gd")
var main
var fails := 0

func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()

func ok(n: String, b: bool) -> void:
	print(("  ok   " if b else "  FEHLER ") + n)
	if not b:
		fails += 1

func dreiecke(n: ArrayMesh) -> int:
	var d := 0
	for s in range(n.get_surface_count()):
		d += n.surface_get_array_len(s) / 3
	return d

func finde(n: Node, ort := "") -> Node:
	for c in n.find_children("maschinen*", "Node3D", true, false):
		if c.get_script() == MO and (ort == "" or c.ort == ort):
			return c
	return null

func _run() -> void:
	await create_timer(2.5).timeout
	main.auto_visitors = false
	main.eco_idle = false
	for art in Ma.ARTEN:
		var g: Array = Ma.ARTEN[art]
		var n: ArrayMesh = Ma.netz(art)
		var l: ArrayMesh = Ma.netz(art, 0)
		var b := n.get_aabb()
		var gut: bool = b.size.x < g[1] * 1.55 and b.size.z < g[2] * 1.35 and absf(b.size.y - g[3]) < 0.3 + g[3] * 0.25 and b.position.y > -0.2 and b.position.y < 0.06
		ok("%s: %.2f × %.2f × %.2f m, %d Dreiecke, einfach %d" % [art, b.size.x, b.size.z, b.size.y, dreiecke(n), dreiecke(l)], gut and dreiecke(n) < 16000 and dreiecke(l) < 6000)
	for ort in MO.ORTE:
		main.set_scene(ort)
		await create_timer(1.0).timeout
		var s = finde(main.scene_parent, ort)
		ok("%s: aufgestellt" % ort, s != null)
		if s == null:
			continue
		var soll: int = MO.ORTE[ort].size()
		print("     ", s.dinge.map(func(d): return "%s %.1f/%.1f" % [d["art"], d["p"].x, d["p"].y]), " fehlt ", s.fehlt)
		ok("%s: alle %d haben Platz" % [ort, soll], s.fehlt.is_empty() and s.dinge.size() == soll)
		var nah := true
		var zwilling := true
		for d in s.dinge:
			var w: Vector3 = d["node"].global_position
			nah = nah and Vector2(w.x, w.z).length() > 2.0 and absf(w.y - main.ground_y(w.x, w.z)) < 0.35
			zwilling = zwilling and d["node"].get_children().any(func(c): return c.layers == 2)
		ok("%s: am Boden, neben dem Gerät frei, mit Zwilling im Wärmebild" % ort, nah and zwilling)
		if ort == "bergtal":                                  # nie auf einem Weg: rund 1,6 m Platz neben dem Gerät
			var netz: Dictionary = Hang.wege(main.scenes.data["bergtal"])
			var im_weg: Array = s.dinge.filter(func(d): return Hang.auf_weg(netz, d["p"], maxf(Ma.ARTEN[d["art"]][1], Ma.ARTEN[d["art"]][2]) * 0.5 + 1.6))
			ok("bergtal: alle Wander- und Tourenwege frei %s" % [im_weg.map(func(d): return "%s %s" % [d["art"], d["p"]])], im_weg.is_empty())
		if ort == "camping":
			main.weather = "snow"
			ok("Schnee: kein Roller, kein Heu", not s.passt("trocken") and not s.passt("heu") and s.passt("schnee") and s.passt(""))
			main.weather = "clear"
			main.season = "7"
			main.season_day = 0
			await create_timer(1.2).timeout
			ok("Sommer: Heu ja, Schneesachen nein (%s)" % main.jahreszeit(), s.passt("heu") and s.passt("trocken") and not s.passt("schnee"))
	OS.set_environment("MW_HAEUSER", "alt")
	main.set_scene("camping")
	await create_timer(0.5).timeout
	ok("Prüflauf (MW_HAEUSER=alt): nichts davon", finde(main.scene_parent) == null)
	print("Maschinen: %d Fehler" % fails)
	quit(1 if fails > 0 else 0)
