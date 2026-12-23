extends SceneTree
## Bilder und Messung der Szene «Camping-Platz» (Grafik), ohne Fenster unter Xvfb:
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . -s "$PWD/../werkzeuge/camping_bilder.gd" \
##       -- --no-update --no-tour --grafik normal --qual medium --aus <ordner/prefix_> [--nur platz,zelt] [--groesse 1280x720] [--messen 12]
## Schreibt <prefix><name>.png und <prefix>info.json: je Ansicht ms pro Bild (Mittelwert aus --messen Bildern), Draw Calls,
## Dreiecke; dazu «lage» = Hindernisse, Orte und Test-Dinge der Szene (Vergleich: Lage und Grösse unverändert).

const VIEWS := [
	{"name": "platz", "pos": [1.5, 1.9, 6.5], "look": [-1.0, 1.0, -9.0], "fov": 65.0},
	{"name": "wohnwagen", "pos": [-0.6, 1.7, -2.4], "look": [-4.2, 1.3, -8.0], "fov": 60.0},
	{"name": "zelt", "pos": [-0.6, 1.5, -2.6], "look": [1.7, 0.6, -6.8], "fov": 55.0},
	{"name": "weite", "pos": [9.0, 3.2, 9.0], "look": [-6.0, 2.2, -22.0], "fov": 70.0},
	{"name": "berge", "pos": [0.0, 1.8, 2.0], "look": [14.0, 4.5, -30.0], "fov": 65.0},
	{"name": "boden", "pos": [3.2, 1.1, -1.5], "look": [0.0, 0.1, -8.0], "fov": 60.0},
	{"name": "abend", "pos": [1.5, 1.9, 6.5], "look": [-1.0, 1.0, -9.0], "fov": 65.0, "hour": 20.6},
	{"name": "hinten", "pos": [-1.0, 1.9, -4.0], "look": [4.0, 2.0, 25.0], "fov": 70.0},
	{"name": "winter", "pos": [1.5, 1.9, 6.5], "look": [-1.0, 1.0, -9.0], "fov": 65.0, "weather": "snow"}]

var main
var vp: SubViewport
var cam: Camera3D
var out := "/tmp/camping_"
var res := {}


func _initialize() -> void:
	out = _arg("--aus", out)
	root.disable_3d = true                    # nur das eigene Bild zeichnen (ohne Grafikkarte sonst sehr langsam)
	DisplayServer.window_set_size(Vector2i(320, 180))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func wait(s: float) -> void:
	await create_timer(s).timeout


func _run() -> void:
	await process_frame
	for v in main.vps:                        # Kamerabilder für MoveEye: hier nicht gebraucht
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(2.0)
	main.eco_idle = false
	main.auto_perf = false
	print(Time.get_ticks_msec(), " CAMPING start")
	if main.get("handy") != null:
		main.handy.on = false                   # kleines Fenster = Handy-Modus: «einfach» hätte dort eigene Schatten
	main._set_quality(_arg("--qual", "medium"))
	main.season = "7"
	main._sun_cache = [-1.0, Vector2.ZERO]
	main.set_scene("camping")
	print(Time.get_ticks_msec(), " CAMPING gebaut")
	await wait(4.0)
	main.control({"action": "set", "id": "auto", "value": false})
	var Q = load("res://scripts/quality.gd")
	print(Time.get_ticks_msec(), " CAMPING lite=", Q.lite(), " quality=", main.quality, " grafik=", main.grafik_mode)
	var umg = main.scenes.root.get_node_or_null("camping_umgebung")
	print("CAMPING umgebung ", umg.info() if umg != null else "alt")
	vp = SubViewport.new()
	var g := _arg("--groesse", "1280x720")
	vp.size = Vector2i(int(g.get_slice("x", 0)), int(g.get_slice("x", 1)))
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = 1
	cam.far = 4000.0
	vp.add_child(cam)
	cam.current = true
	var fl = main.get_node_or_null("flora_licht")
	if fl != null:
		fl.attach(vp)
	var nur := _arg("--nur")
	if "--vergleich" in OS.get_cmdline_user_args():
		await _vergleich(nur.split(","), int(_arg("--vergleich", "6")))
		quit(0)
		return
	for v in VIEWS:
		if nur != "" and not (v["name"] in nur.split(",")):
			continue
		for vis in main.visitors.get_children():
			vis.queue_free()
		main.weather = str(v.get("weather", "clear"))
		main.wind = 3.0
		main.set_hour(float(v.get("hour", 14.5)))
		cam.fov = v["fov"]
		var p: Array = v["pos"]
		var l: Array = v["look"]
		cam.look_at_from_position(Vector3(p[0], p[1] + main.ground_y(p[0], p[2]), p[2]), Vector3(l[0], l[1], l[2]), Vector3.UP)
		main.view_cam.global_transform = cam.global_transform
		main.view_cam.fov = cam.fov
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in range(4):
			await process_frame
			print(Time.get_ticks_msec(), " CAMPING bild ", i)
		var n := int(_arg("--messen", "3"))
		var ms := []
		for i in range(n):
			var t0 := Time.get_ticks_usec()
			await RenderingServer.frame_post_draw
			ms.append((Time.get_ticks_usec() - t0) / 1000.0)
		ms.sort()
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png(out + str(v["name"]) + ".png")
		res[v["name"]] = {"ms_median": snappedf(ms[ms.size() / 2], 0.1), "ms_min": snappedf(ms[0], 0.1),
				"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)}
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		print(Time.get_ticks_msec(), " CAMPING view ", v["name"], " ", res[v["name"]])
	var f := FileAccess.open(out + "info.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"ansichten": res, "lage": lage()}, " "))
	f.close()
	quit(0)


func _cpu() -> float:
	"""verbrauchte Rechenzeit dieses Programms (ms, alle Fäden) – ruhiger als die Uhr, wenn der Rechner geteilt ist (Linux)"""
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ)
	var t := f.get_line() if f != null else ""
	var w := t.get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0 if w.size() > 12 else Time.get_ticks_usec() / 1000.0


func _vergleich(namen: Array, n: int) -> void:
	"""Tempo alt gegen neu im selben Lauf, in der Reihenfolge alt, neu, neu, alt: Median der Rechenzeit pro Bild je Ansicht"""
	var zeiten := {}
	for runde in range(4):
		var art := "alt" if runde in [0, 3] else "neu"      # alt, neu, neu, alt: gleicht ein langsames Wegdriften aus
		OS.set_environment("MW_CAMPING", "alt" if art == "alt" else "")
		main.set_scene("camping")
		await wait(3.0)
		main.weather = "clear"
		main.set_hour(14.5)
		for v in VIEWS:
			if not v["name"] in namen:
				continue
			for vis in main.visitors.get_children():
				vis.queue_free()
			var p: Array = v["pos"]
			var l: Array = v["look"]
			cam.fov = v["fov"]
			cam.look_at_from_position(Vector3(p[0], p[1] + main.ground_y(p[0], p[2]), p[2]), Vector3(l[0], l[1], l[2]), Vector3.UP)
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(4):
				await RenderingServer.frame_post_draw
			for i in range(n):
				var t0 := _cpu()
				await RenderingServer.frame_post_draw
				var k := "%s %s" % [v["name"], art]
				if not zeiten.has(k):
					zeiten[k] = []
				zeiten[k].append(_cpu() - t0)
			print("CAMPING vergleich %d %s %s draw=%d prim=%d" % [runde, art, v["name"], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
					Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for nm in namen:
		var a: Array = zeiten[nm + " alt"]
		var b: Array = zeiten[nm + " neu"]
		a.sort()
		b.sort()
		var ma: float = a[a.size() / 2]
		var mb: float = b[b.size() / 2]
		print("CAMPING ergebnis %s: alt %.0f ms, neu %.0f ms (%+.0f %%), kürzeste %.0f / %.0f (%+.0f %%)" % [nm, ma, mb, (mb / ma - 1.0) * 100.0, a[0], b[0], (b[0] / a[0] - 1.0) * 100.0])


func lage() -> Dictionary:
	var tp := {}
	for k in main.test_props:
		if is_instance_valid(main.test_props[k]):
			tp[k] = str((main.test_props[k] as Node3D).transform)
	var ob := []
	for o in main.obstacles:
		ob.append(str(o))
	return {"hindernisse": ob, "orte": str(main.obj), "dinge": tp, "tuer": str(main.door_node.global_transform)}
