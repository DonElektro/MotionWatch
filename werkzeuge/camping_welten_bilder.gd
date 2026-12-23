extends SceneTree
## Vorher/Nachher-Bilder Grafik «Campingplatz» Paket 2 (Wohnwagen, Velo, Fahne, Wäsche in anderen Szenen, Nachbarn), unter Xvfb:
##   … <godot> --path . -s "$PWD/../werkzeuge/camping_welten_bilder.gd" -- --no-update --no-tour --grafik normal --aus <prefix_> [--nur a,b] [--messen 0]
## Die Kamera richtet sich nach dem neuen Netz («ziel», Versatz im Rahmen des Dings); danach dieselbe Kamera in der alten Szene
## (MW_CAMPING=alt). Schreibt <prefix><name>_neu.png und _alt.png; --messen N: Rechenzeit pro Bild alt, neu, neu, alt.

const VIEWS := [
	{"name": "parkplatz", "szene": "parkplatz", "ziel": "wohnwagen_schoen", "von": [-5.5, 2.3, 6.5], "auf": [0.2, 1.1, 0.0]},
	{"name": "voll", "szene": "camping_voll", "ziel": "wohnwagen_schoen", "von": [5.5, 2.4, 10.5], "auf": [0.5, 1.0, 0.0]},
	{"name": "nachbarn", "szene": "stellplatz", "ziel": "nachbarn_schoen", "von": [-4.5, 2.2, 9.5], "auf": [0.0, 1.0, 0.0]},
	{"name": "waesche", "szene": "garten", "ziel": "waesche_leine", "von": [0.6, 1.6, -4.2], "auf": [0.1, 1.2, 0.0]},
	{"name": "velo", "szene": "velodieb", "ziel": "velo_schoen", "von": [-3.2, 1.4, 1.2], "auf": [0.0, 0.5, 0.0]}]

var main
var vp: SubViewport
var cam: Camera3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func _bauen(id: String, alt: bool) -> void:
	OS.set_environment("MW_CAMPING", "alt" if alt else "")
	main.set_scene(id)
	await wait(3.0)
	for vis in main.visitors.get_children():
		vis.queue_free()
	main.weather = "clear"
	main.wind = 3.0
	main.set_hour(14.5)
	main.visitors.visible = true


func _cpu() -> float:
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ)
	var w := (f.get_line() if f != null else "").get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0 if w.size() > 12 else Time.get_ticks_usec() / 1000.0


func _bild(n: int) -> Array:
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(5):
		await RenderingServer.frame_post_draw
	if n > 0:                                                         # Messung ohne Leute und Tiere (sie stehen jedes Mal anders)
		for w in main.find_children("*", "Skeleton3D", true, false):
			(w as Node3D).visible = false
		main.visitors.visible = false
		await RenderingServer.frame_post_draw
	var z := []
	for i in range(n):
		var t0 := _cpu()
		await RenderingServer.frame_post_draw
		z.append(_cpu() - t0)
	return z


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(2.0)
	main.eco_idle = false
	main.auto_perf = false
	if main.get("handy") != null:
		main.handy.on = false
	main.season = "7"
	main._set_quality(_arg("--qual", "medium"))
	main.control({"action": "set", "id": "auto", "value": false})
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
	cam.fov = 60.0
	vp.add_child(cam)
	cam.current = true
	var out := _arg("--aus", "/tmp/welten_")
	var nur := _arg("--nur")
	var n := int(_arg("--messen", "0"))
	for v in VIEWS:
		if nur != "" and not v["name"] in nur.split(","):
			continue
		await _bauen(v["szene"], false)
		var t := Transform3D.IDENTITY
		var best := 1e9
		for mi in main.scene_parent.find_children("*", "MeshInstance3D", true, false):
			if not v["ziel"] in str(mi.name) and not (v["ziel"] == "nachbarn_schoen" and mi.has_meta("wagen")):
				continue
			var liste: Array = mi.get_meta("wagen") if mi.has_meta("wagen") else [Transform3D.IDENTITY]
			for x in liste:
				var w: Transform3D = mi.get_parent().global_transform * x
				if w.origin.length() < best:
					best = w.origin.length()
					t = w
		if best > 1e8:
			print("WELTEN ", v["name"], ": Ziel fehlt")
			continue
		var von: Vector3 = t * Vector3(v["von"][0], v["von"][1], v["von"][2])
		von.y = maxf(von.y, main.ground_y(von.x, von.z) + 1.0)
		cam.look_at_from_position(von, t * Vector3(v["auf"][0], v["auf"][1], v["auf"][2]), Vector3.UP)
		main.view_cam.global_transform = cam.global_transform
		print(Time.get_ticks_msec(), " WELTEN ", v["name"], " Ziel ", t.origin)
		var neu: Array = await _bild(n)
		vp.get_texture().get_image().save_png(out + str(v["name"]) + "_neu.png")
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		await _bauen(v["szene"], true)
		var alt: Array = await _bild(n)
		vp.get_texture().get_image().save_png(out + str(v["name"]) + "_alt.png")
		if n > 0:                                                     # neu, alt, alt, neu
			alt += await _bild(n)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			await _bauen(v["szene"], false)
			neu += await _bild(n)
			alt.sort()
			neu.sort()
			print("WELTEN ergebnis %s: alt %.0f ms, neu %.0f ms (%+.0f %%), kürzeste %+.0f %%" % [v["name"], alt[alt.size() / 2], neu[neu.size() / 2],
					(neu[neu.size() / 2] / alt[alt.size() / 2] - 1.0) * 100.0, (neu[0] / alt[0] - 1.0) * 100.0])
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("WELTEN fertig")
	quit(0)
