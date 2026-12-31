extends SceneTree
## Tiefer Schnee (schnee.gd): Bilder vorher / nachher, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/schnee_bilder.gd" -- --no-update --no-tour --no-inhalte
##       --aus <ordner/> [--nur probe_1_verwehung,…] [--nur-neu] [--gross 960x540]
## Die Kamera hat die Maske der grossen Ansicht, ohne Bedienung. alt = MW_SCHNEE=alt. Hellstes von vier Bildern (Software-Grafik).

# Name: [Szene, Wetter, Stunde, Auge (x, Höhe über Boden, z), Ziel, Bildwinkel, Wind km/h, Schneehöhe cm, Figur [[Ort, Ziel] …] oder []]
const FAELLE := {
	"probe_1_verwehung": ["camping", "clear", 15.2, Vector3(-8.8, 1.6, -17.4), Vector3(-16.0, 0.5, -20.9), 58.0, 10.0, 25.0, []],
	"probe_2_figur": ["camping", "clear", 14.0, Vector3(-9.6, 1.5, -16.6), Vector3(-12.9, 0.6, -20.0), 52.0, 10.0, 25.0, [Vector2(-18.0, -20.15), Vector2(-12.6, -20.0)]],
	"probe_3_flocken": ["camping", "snow", 13.0, Vector3(6.0, 1.9, 3.5), Vector3(-1.5, 0.9, -9.0), 62.0, 28.0, 20.0, []],
	"probe_5_spuren": ["camping", "clear", 15.4, Vector3(-9.7, 2.3, -17.3), Vector3(-12.3, 0.1, -18.7), 56.0, 10.0, 25.0,
			[Vector2(-17.0, -20.1), Vector2(-13.3, -20.0), Vector2(-11.3, -18.2), Vector2(-11.6, -14.8)]],
	"probe_4_bergtal": ["bergtal", "clear", 14.5, Vector3(1.6, 1.9, 11.0), Vector3(10.0, 0.35, 15.4), 58.0, 10.0, 0.0, [], "biwak"],
	"t_c": ["bergtal", "clear", 12.5, Vector3(17.0, 2.0, 13.0), Vector3(8.0, 0.0, 22.0), 60.0, 10.0, 0.0, [], "pass"],
	"t_d": ["bergtal", "clear", 14.5, Vector3(-3.0, 2.2, -3.0), Vector3(4.0, 0.0, 1.0), 60.0, 10.0, 0.0, [], "felsnische"]}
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


var _t0 := Time.get_ticks_msec()


func wait(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _hell(im: Image) -> float:
	var s := 0.0
	for y in range(int(im.get_height() * 0.5), im.get_height(), 4):
		for x in range(0, im.get_width(), 4):
			s += im.get_pixel(x, y).get_luminance()
	return s


func _bild(n := 4) -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik (haeuser-1)
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(n):
		await RenderingServer.frame_post_draw
	var im: Image = null
	var hell := -1.0
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b: Image = vp.get_texture().get_image()
		var h := _hell(b)
		if h > hell:
			hell = h
			im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return im


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(1.0)
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.news_popup = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	main._set_quality(_arg("--grafik", "nice"))
	main.jahreszeiten.set_mode("winter")
	main.jahreszeiten.snow_mode = "on"
	main.bt_season = "winter"
	main.ambient = -4.0
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var g := _arg("--gross", "960x540").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	var aus := _arg("--aus", "/tmp/schnee_")
	var nur := _arg("--nur")
	var szene := ""
	for name in FAELLE:
		if nur != "" and not name in nur.split(","):
			continue
		var f: Array = FAELLE[name]
		if str(f[0]) + (str(f[9]) if f.size() > 9 else "") != szene:
			szene = str(f[0]) + (str(f[9]) if f.size() > 9 else "")
			if f.size() > 9:
				main.bt_spot = f[9]
			main.set_scene(f[0])
			await wait(5.0)
			main.snow.emitting = false
			main.snow.restart()
		for v in main.visitors.get_children():
			v.queue_free()
		main.white_light.visible = false
		main.weather = f[1]
		main.wind = f[6]
		main.gusts = false
		main.wetter.snow_cm = f[7]
		main.set_hour(f[2])
		main._sun_cache = [-1.0, Vector2.ZERO]
		main._update_sky()
		var auge: Vector3 = f[3]
		var ziel: Vector3 = f[4]
		auge.y += main.ground_y(auge.x, auge.z)
		ziel.y += main.ground_y(ziel.x, ziel.z)
		cam.far = main.view_cam.far
		cam.fov = f[5]
		cam.look_at_from_position(auge, ziel)
		if main.explore.on:
			main.explore.set_on(false)
		main.view_cam.global_transform = cam.global_transform
		OS.set_environment("MW_SCHNEE", "")
		await wait(4.0)
		if not (f[8] as Array).is_empty():
			await _gehen(f[8])
		main.view_cam.global_transform = cam.global_transform
		await wait(1.5)
		print("SCHNEE ", (Time.get_ticks_msec() - _t0) / 1000, " s ", name, " ", main.schnee.info(), " Sonne ", snappedf(main.sun_el(), 0.1), " tief ", snappedf(main.schnee.tiefe(ziel.x, ziel.z), 0.01))
		for neu in ([true] if "--nur-neu" in OS.get_cmdline_user_args() else [true, false]):
			OS.set_environment("MW_SCHNEE", "" if neu else "alt")
			await wait(1.2)
			for i in range(200):                       # bis die Karte steht
				if not neu or main.schnee._da:
					break
				await wait(0.1)
			(await _bild()).save_png("%s%s_%s.png" % [aus, name, "neu" if neu else "alt"])
	quit()


func _gehen(w: Array) -> void:
	"""die Figur geht wirklich: von w[0] nach w[1], dabei entstehen die Spuren"""
	main.explore.frei_erkunden()
	await wait(1.0)
	var p = main.explore.person
	var a: Vector2 = w[0]
	main.schnee._abdruecke.clear()                            # nur die Spur dieses Bildes
	main.schnee._spur_bild()
	p.place(Vector3(a.x, 0.0, a.y))
	await wait(2.5)
	var t0 := Time.get_ticks_msec()
	var weg := 0.0
	for i in range(1, w.size()):
		var b: Vector2 = w[i]
		var q0: Vector3 = p.figur.pos()
		a = Vector2(q0.x, q0.z)
		var r := (b - a).normalized()
		p.figur.setzen(q0, atan2(-r.x, -r.y))
		p.test_walk(Vector2(1, 0), 60.0, false)
		var t1 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t1 < 20000:
			await wait(0.05)
			var q: Vector3 = p.figur.pos()
			if (Vector2(q.x, q.z) - a).dot(r) > a.distance_to(b):
				break
		weg += a.distance_to(b)
	p.test_walk(Vector2.ZERO, 0.0, false)
	await wait(0.6)
	var qq: Vector3 = p.figur.pos()
	print("GEHEN ", snappedf(weg, 0.01), " m in ", (Time.get_ticks_msec() - t0) / 1000.0, " s, Ort ", qq, " tief ", main.schnee.tiefe(qq.x, qq.z), " tempo ", main.schnee.tempo(p), " Abdrücke ", main.schnee._abdruecke.size())
