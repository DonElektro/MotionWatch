extends SceneTree
# Bilder der Kopfkamera (cams[0]) für den Vergleich der Fehlalarme: gleiche Szene, gleiche Uhr, kein Besuch. --aus <ordner> --szenen a,b --fenster 3 --sek 40 --alter 1200 --wind 30
var m
func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args(); var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d
func _frames(n: int):
	for i in range(n): await process_frame
func _initialize():
	seed(7); root.size = Vector2i(64, 64)
	m = load("res://main.tscn").instantiate(); m.set_script(load("/tmp/pf/uhr_main.gd"))
	root.add_child(m); current_scene = m; _lauf.call_deferred()
func _lauf():
	RenderingServer.render_loop_enabled = false          # nur mit --fixed-fps
	await _frames(100)
	if m.news != null and m.news.visible: m.news.close(false)
	m.eco_idle = false; m.auto_perf = false; m._set_quality("medium")
	m.control({"action": "set", "id": "auto", "value": false}); m.control({"action": "set", "id": "bt_events", "value": false})
	m._set_speed(0.0); m.weather = "clear"; m.wind = float(_arg("--wind", "30"))
	for v in m.vps: (v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	var fps := 10
	for sz in _arg("--szenen").split(","):
		m.film_uhr = -1.0
		m.set_scene(sz); await _frames(400)
		m.set_hour(11.0); m._sun_cache = [-1.0, Vector2.ZERO]; m._update_sky()
		for v in m.visitors.get_children(): v.visible = false
		var c0: float = m.clock0
		root.disable_3d = true
		var vp: SubViewport = m.vps[0]
		print("PA szene ", sz, " ", m.scene, " kamera ", vp.size, " flora ", load("res://scripts/flora.gd").stufe(m), " ort ", m.cams[0].global_position, m.cams[0].global_rotation)
		if sz == _arg("--szenen").split(",")[0]:                   # Laufzeit 20 Min.: TIME zählt nur gezeichnete Bilder
			m.process_mode = Node.PROCESS_MODE_DISABLED; RenderingServer.render_loop_enabled = true
			Engine.time_scale = float(_arg("--alter", "1200")) * fps / 40.0
			await _frames(40)
			Engine.time_scale = 1.0; m.process_mode = Node.PROCESS_MODE_INHERIT
		for f in range(int(_arg("--fenster", "3"))):
			m.film_uhr = c0 + 100.0 + 400.0 * f
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			RenderingServer.render_loop_enabled = true
			var d := "%s/%s_%d" % [_arg("--aus"), sz, f]; DirAccess.make_dir_recursive_absolute(d)
			var t0 := Time.get_ticks_msec()
			for i in range(int(float(_arg("--sek", "40")) * fps)):
				m.film_uhr += 1.0 / fps
				await RenderingServer.frame_post_draw
				vp.get_texture().get_image().save_jpg("%s/%04d.jpg" % [d, i], 0.92)
			print("PA fenster ", sz, " ", f, " ms ", Time.get_ticks_msec() - t0)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; RenderingServer.render_loop_enabled = false
	quit(0)
