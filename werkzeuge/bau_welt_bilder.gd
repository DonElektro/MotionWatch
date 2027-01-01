extends SceneTree
## Baustelle (Nr. haeuser-3, Punkt 6): Bilder in der echten Welt, alt und neu, am Tag, am Abend, nachts und mit Schnee:
##   cd simulator3d && xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/bau_welt_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> [--nur tag,abend] [--gross 1280x800] [--lite] [--nur-neu]
## Ruft die fünf Einbaustellen selbst auf (Klasse Eingebaut in bau_einbau_test.gd), auch solange sie in scenes.gd noch fehlen.

## Name: [Auge, Ziel, Bildwinkel, Uhrzeit, Schnee, Person bei]
const FAELLE := {
	"moveeye": [Vector3(0, 1.2, 0), Vector3(1.0, 2.5, -16.0), 66.0, 12.5, false, null],
	"tag": [Vector3(-10.5, 1.7, -14.5), Vector3(2.0, 2.2, -19.5), 62.0, 12.5, false, null],
	"person": [Vector3(-1.5, 1.6, 26.0), Vector3(-1.5, 1.0, -6.0), 12.0, 12.5, false, Vector3(-1.7, 0, -6.5)],
	"abend": [Vector3(-7.0, 1.7, 0.5), Vector3(-4.0, 2.2, -14.0), 62.0, 20.6, false, null],
	"nacht": [Vector3(-7.0, 1.7, 0.5), Vector3(-4.0, 2.2, -14.0), 62.0, 23.5, false, null],
	"schnee": [Vector3(-10.5, 1.9, -14.0), Vector3(2.5, 1.9, -19.0), 62.0, 12.5, true, null],
	"schnee_oben": [Vector3(-3.0, 7.5, -8.5), Vector3(1.5, 0.8, -19.5), 62.0, 12.5, true, null],
	"buero_nacht": [Vector3(-12.5, 1.7, -2.5), Vector3(-14.0, 1.4, -10.0), 55.0, 22.0, false, null],
	"schnee_bagger": [Vector3(0.5, 2.6, -11.0), Vector3(6.0, 1.5, -16.0), 50.0, 12.5, true, null]}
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
	RenderingServer.render_loop_enabled = false        # beim Warten nichts zeichnen
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _bild() -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(4):
		await RenderingServer.frame_post_draw
	var im: Image = null
	var hell := -1.0
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b: Image = vp.get_texture().get_image()
		var h := _mittel(b)
		if h > hell:
			hell = h
			im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return im


func _mittel(b: Image) -> float:
	var s := 0.0
	var n := 0
	for y in range(0, b.get_height(), 8):
		for x in range(0, b.get_width(), 8):
			s += b.get_pixel(x, y).get_luminance()
			n += 1
	return s / n * 255.0


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("lite" if "--lite" in OS.get_cmdline_user_args() else "normal")
	if not "--lite" in OS.get_cmdline_user_args():
		main._set_quality("nice")
	var s = load(ProjectSettings.globalize_path("res://").path_join("../werkzeuge/bau_einbau_test.gd")).Eingebaut.new()
	s.m = main
	main.scenes = s
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var g := _arg("--gross", "1280x800").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	for alt: bool in ([false] if "--nur-neu" in OS.get_cmdline_user_args() else [true, false]):
		OS.set_environment("MW_BAUSTELLE", "alt" if alt else "")
		main.set_scene("baustelle")
		await wait(2.0)
		for name: String in _arg("--nur", ",".join(FAELLE.keys())).split(","):
			var f: Array = FAELLE[name]
			main.weather = "clear"
			main.jahreszeiten.set_mode("winter" if f[4] else "sommer")
			main.jahreszeiten.snow_mode = "on" if f[4] else "off"
			main.jahreszeiten.update()
			main.set_hour(f[3])
			main._sun_cache = [-1.0, Vector2.ZERO]
			for v in main.visitors.get_children():
				v.queue_free()
			main.white_light.visible = false
			if f[5] != null:
				var a = main.spawn("person", f[5], f[5] + Vector3(0.5, 0, 0))
				a.set_process(false)
			cam.far = main.view_cam.far
			cam.fov = f[2]
			cam.look_at_from_position(f[0], f[1])
			main.view_cam.global_transform = cam.global_transform
			main._update_sky()
			await wait(5.0 if f[4] else 1.5)
			var b := await _bild()
			b.save_png("%swelt_%s_%s.png" % [_arg("--aus", "/tmp/"), name, "alt" if alt else "neu"])
			if f[4]:
				print("       Schnee: Boden %s, Lage %s, Schichten %d" % [main.grass_mat.get_shader_parameter("snow_amount"), main.schnee.dinge._soll if main.schnee.dinge != null else null,
						s.root.find_children("auto", "MeshInstance3D", true, false).filter(func(x: MeshInstance3D) -> bool: return x.material_overlay != null).size()])
			print("WELT %s %s: mittlere Helligkeit %.1f von 255" % [name, "alt" if alt else "neu", _mittel(b)])
	quit()
