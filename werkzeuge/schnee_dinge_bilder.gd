extends SceneTree
## Schnee auf Pflanzen, Zelten und festen Dingen (schnee_dinge.gd, Nr. haeuser-3): Bilder ohne / mit, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/schnee_dinge_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> [--nur baeume,zelt] [--gross 960x540] [--deckung 1.0] [--messen N] [--lite] [--nur-neu]
## Setzt schnee_lage selbst (sonst scripts/schnee.gd). Auto und Zaun auf dem Campingplatz stellt nur dieses Werkzeug hin.

# Name: [Szene, Ort der Kamera, Ziel, Monat, Bildwinkel]; Orte relativ zum Boden
const FAELLE := {
	"zelt_auto_zaun": ["camping", Vector3(-1.2, 2.1, -3.2), Vector3(4.2, 0.5, -9.6), "winter", 60.0],
	"zelt": ["camping", Vector3(5.6, 1.9, -3.4), Vector3(1.4, 0.6, -8.2), "winter", 58.0],
	"auto": ["camping", Vector3(8.6, 1.7, -5.4), Vector3(6.3, 0.7, -10.2), "winter", 50.0],
	"wohnwagen": ["camping", Vector3(-1.5, 2.0, -3.0), Vector3(-5.0, 1.0, -8.5), "winter", 58.0],
	"baeume": ["camping", Vector3(-3.0, 2.2, -14.0), Vector3(10.0, 2.8, -34.0), "sommer", 62.0],
	"baeume_winter": ["camping", Vector3(-3.0, 2.2, -14.0), Vector3(10.0, 2.8, -34.0), "winter", 62.0],
	"wiese": ["camping", Vector3(3.0, 1.5, 5.0), Vector3(9.0, 0.1, 13.0), "sommer", 62.0],
	"wiese_winter": ["camping", Vector3(3.0, 1.5, 5.0), Vector3(9.0, 0.1, 13.0), "winter", 62.0],
	"hecke": ["camping", Vector3(-9.0, 1.8, -15.5), Vector3(-17.0, 1.2, -21.3), "winter", 62.0],
	"garten": ["garten", Vector3(-6.0, 2.2, -20.5), Vector3(-12.0, 0.8, -27.0), "winter", 62.0],
	"hof": ["bauernhof", Vector3(9.5, 2.0, -6.0), Vector3(3.0, 0.6, -13.0), "winter", 60.0],
	"berg": ["bergtal", Vector3(7.0, 2.2, 9.0), Vector3(-3.0, 1.2, -6.0), "winter", 62.0],
	"huette_innen": ["bergtal", Vector3(27.5, 1.7, -8.6), Vector3(24.0, 0.7, -13.0), "winter", 80.0],
	"huette": ["bergtal", Vector3(16.0, 6.5, -24.0), Vector3(26.2, 4.2, -10.7), "winter", 62.0],
	"berg_wald": ["bergtal", Vector3(-7.0, 2.4, -9.0), Vector3(-30.0, 5.0, -45.0), "winter", 62.0]}
var main
var vp: SubViewport
var cam: Camera3D
var dinge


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
	RenderingServer.render_loop_enabled = false        # beim Warten nichts zeichnen
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _hell(im: Image) -> float:
	var s := 0.0
	for y in range(im.get_height() / 2, im.get_height(), 4):
		for x in range(0, im.get_width(), 4):
			s += im.get_pixel(x, y).get_luminance()
	return s


func _bild() -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(4):
		await RenderingServer.frame_post_draw
	var im: Image = null                                               # hellstes von vier (Software-Grafik)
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


func _schnee(d: float) -> void:
	RenderingServer.global_shader_parameter_set("schnee_lage", Vector4(d, 0.12 * d, 0.0, 1.0 if d > 0.0 else 0.0))
	dinge.stellen(d, cam.global_position)
	if d > 0.0:
		var n := 0
		RenderingServer.render_loop_enabled = false
		while not dinge.fertig() and n < 2000:
			n += 1
			await process_frame
		RenderingServer.render_loop_enabled = true


func _messen(name: String, n: int, d: float) -> void:
	var best := {true: INF, false: INF}
	for r in range(3):
		for neu in [true, false]:
			await _schnee(d if neu else 0.0)
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(4):
				await RenderingServer.frame_post_draw
			for b in range(3):
				var t0 := Time.get_ticks_usec()
				for i in range(n):
					await RenderingServer.frame_post_draw
				best[neu] = minf(best[neu], (Time.get_ticks_usec() - t0) / 1000.0 / n)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("MESSEN %s mit %.1f ohne %.1f ms je Bild (%+.1f %%)" % [name, best[true], best[false], (best[true] / best[false] - 1.0) * 100.0])


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	if main.get("handy") != null:
		main.handy.on = false
	main.wind = 6.0
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("lite" if "--lite" in OS.get_cmdline_user_args() else "normal")
	if not "--lite" in OS.get_cmdline_user_args():
		main._set_quality(_arg("--stufe", "nice"))
	dinge = load("res://scripts/schnee_dinge.gd").new()
	dinge.main = main
	root.add_child(dinge)
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var g := _arg("--gross", "960x540").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	var szene := ""
	var aus := _arg("--aus", "/tmp/schnee_")
	var nur := _arg("--nur")
	var deck := float(_arg("--deckung", "1.0"))
	for name in FAELLE:
		if nur != "" and not name in nur.split(","):
			continue
		var f: Array = FAELLE[name]
		if str(f[0]) != szene:
			await _schnee(0.0)
			szene = f[0]
			main.set_scene(szene)
			if szene == "camping":
				main.scenes.static_car(Vector3(6.3, main.ground_y(6.3, -10.2), -10.2), 0.7, Color(0.6, 0.1, 0.1))
				main.scenes._fence(Vector3(0.0, main.ground_y(3.0, -13.0), -13.0), Vector3(11.0, main.ground_y(8.0, -13.0), -13.0))
			await wait(12.0 if szene == "bergtal" else 4.0)
		main.weather = "clear"
		main.jahreszeiten.set_mode(f[3])
		main.jahreszeiten.snow_mode = "on"
		main.jahreszeiten.update()
		main.set_hour(12.5)
		main._sun_cache = [-1.0, Vector2.ZERO]
		for v in main.visitors.get_children():
			v.queue_free()
		main.white_light.visible = false
		cam.far = main.view_cam.far
		cam.fov = f[4]
		var p: Vector3 = f[1]
		var z: Vector3 = f[2]
		p.y += main.ground_y(p.x, p.z)
		z.y += main.ground_y(z.x, z.z)
		cam.look_at_from_position(p, z)
		main.view_cam.global_transform = cam.global_transform
		main._update_sky()
		await wait(3.0)
		if str(f[3]) == "sommer":                                       # frisch verschneit im Sommer: Boden weiss wie bei liegendem Schnee
			main.grass_mat.set_shader_parameter("snow_amount", 0.8)
			for gm in main.ground_mats:
				gm.set_shader_parameter("snow_amount", 0.8)
		if int(_arg("--messen", "0")) > 0:
			await _messen(name, int(_arg("--messen")), deck)
			continue
		for neu in ([true] if "--nur-neu" in OS.get_cmdline_user_args() else [false, true]):
			await _schnee(deck if neu else 0.0)
			(await _bild()).save_png("%s%s_%s.png" % [aus, name, "neu" if neu else "alt"])
			if neu:
				print("SCHNEE ", name, " Schichten ", dinge.an.size())
	quit()
