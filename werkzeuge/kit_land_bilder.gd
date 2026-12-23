extends SceneTree
## Vergleichsbilder der Landschaft: die Kapitel 1 bis 7 der Grossvater-Geschichte, so wie sie ein Spieler sieht (Folgekamera),
## alle gleich gross und in der gleichen Qualitätsstufe. Dazu die Bildrate jeder Stelle (nur dieses Bild, ohne VSync).
##   cd simulator3d && HOME=<test-home> <godot> --path . --disable-vsync -s "$PWD/../werkzeuge/kit_land_bilder.gd" -- \
##     --no-update --no-tour --grafik normal --qual medium --kapitel 6 --aus <prefix_> [--nur wiese,urwald] [--messen 4] [--groesse 1280x720]
## Schreibt <prefix>k<N>_<name>.png und druckt «LAND k6_wiese fps … draw … dreiecke …». Auf dem HP: werkzeuge/land_bilder_hp.py.

# (weather at the end: a jump to a scene leaves out the films before it, and they change the weather - without it Kapitel 1 stays in the
# rain of its first scene, Kapitel 4 in the fog)
# name, start scene, figure at [s, q] or "tal": [x, z], looking at the same way, hour (0 = as the chapter has it)
const ORTE := {
	1: [["huette", "s10_morgen", [-15.0, -3.5], [0.0, 0.0], 9.7, "clear"], ["wiese", "s10_morgen", [-9.0, 6.0], [-30.0, 14.0], 9.7, "clear"]],
	2: [["schlucht", "s02_schlucht", [8.0, 0.0], [26.0, 0.0], 0.0], ["riegelwand", "s03_maggie_riegel", [29.0, 0.6], [37.0, 0.4], 0.0]],
	3: [["see", "s04_floss", [1.0, 2.0], [28.0, 26.5], 0.0], ["bach", "s03_blockfeld", [28.5, -7.2], [12.0, -6.0], 0.0]],
	4: [["fels", "s03_peilung", [18.0, 0.0], [25.0, 0.0], 0.0], ["biwak", "s08_biwak", [44.0, 0.4], [52.0, 1.4], 16.0, "cloudy"]],
	5: [["grat", "s07_gipfel", [84.0, 0.0], [99.0, 0.0], 9.0, "clear"], ["gipfel", "s09_sonnenaufgang", [126.0, 0.4], [134.0, 1.0], 8.4, "clear"]],
	6: [["wiese", "", {"tal": [-1292, 705]}, {"tal": [-1330, 755]}, 9.7], ["urwald", "", {"tal": [-1155, 432]}, {"tal": [-1168, 458]}, 9.7],
		["talende", "", {"tal": [-1388, 818]}, {"tal": [-1404, 880]}, 9.7], ["bach", "", {"tal": [-1268, 668]}, {"tal": [-1290, 700]}, 9.7]],
	7: [["wiese", "", {"k7": [196.0, 3.0]}, {"k7": [221.0, -2.0]}, 9.7], ["golden", "", {"tal": [-1453.0, 303.0]}, {"tal": [-1457.0, 283.0]}, 9.7],
		["steine", "", {"tal": [-1618.2, 712.4]}, {"ort": "steine_3"}, 9.7]]}

var m
var vp: SubViewport
var cam: Camera3D
var aus := "/tmp/land_"


func _initialize() -> void:
	aus = _arg("--aus", aus)
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	_lauf.call_deferred()


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


func _punkt(e) -> Vector2:
	if e is Dictionary:
		if e.has("k7"):
			return load("res://scripts/kit_k7_gelaende.gd").punkt(e["k7"][0], e["k7"][1])
		if e.has("ort"):
			return load("res://scripts/kit_k7_orte.gd").ort(e["ort"])
		return Vector2(e["tal"][0], e["tal"][1])
	return m.kit.par.tal(float(e[0]), float(e[1]))


func _bereit() -> void:
	for i in range(4000):
		await process_frame
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
	c({"do": "frei", "on": true})
	for i in range(8):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await _frames(4)


func _lauf() -> void:
	await _frames(20)
	for v in m.vps:                                          # the pictures of the cameras for MoveEye: not needed here
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m.eco_idle = false
	m.auto_perf = false
	if m.get("handy") != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	var kap := int(_arg("--kapitel", "6"))
	c({"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	await _bereit()
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	print("LAND bereit k", kap, " qualität ", m.quality, " grafik ", m.grafik_mode, " ms ", Time.get_ticks_msec())
	vp = SubViewport.new()
	var g := _arg("--groesse", "1280x720")
	vp.size = Vector2i(int(g.get_slice("x", 0)), int(g.get_slice("x", 1)))
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X if _arg("--msaa", "2") == "2" else Viewport.MSAA_DISABLED
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.far = 9000.0
	vp.add_child(cam)
	cam.current = true
	var nur := _arg("--nur")
	for v in ORTE[kap]:
		if nur != "" and not str(v[0]) in nur.split(","):
			continue
		if str(v[1]) != "":
			c({"do": "szene", "value": v[1]})
			await _bereit()
		if float(v[4]) > 0.0:
			m.set_hour(float(v[4]))
		if v.size() > 5:
			m.weather = str(v[5])
			for w in ["nebel_an", "sturm"]:
				if m.kit.k3 != null and m.kit.k3.get(w) != null:
					m.kit.k3.set(w, false)
			if m.kit.k3 != null and m.kit.k3.has_method("nacht_setzen"):
				m.kit.k3.nacht_setzen(false)
		m._update_sky()
		var at := _punkt(v[2])
		var zu := _punkt(v[3])
		c({"do": "setzen", "tal": [at.x, at.y], "blick": atan2(-(zu.x - at.x), -(zu.y - at.y))})
		await create_timer(2.5).timeout                      # (light, camera and near field settle - in real time, whatever the frame rate is)
		await _frames(16)
		cam.global_transform = m.view_cam.global_transform
		cam.fov = m.view_cam.fov
		cam.global_position += cam.global_transform.basis.x * 1.1       # a step to the side: the figure does not hide the place
		cam.cull_mask = m.view_cam.cull_mask
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		await _frames(4)
		await RenderingServer.frame_post_draw
		var bild := vp.get_texture().get_image()
		bild.save_png("%sk%d_%s.png" % [aus, kap, v[0]])
		bild.save_jpg("%sk%d_%s.jpg" % [aus, kap, v[0]], 0.85)
		if "--probe" in OS.get_cmdline_user_args():
			await _probe("%sk%d_%s" % [aus, kap, v[0]])
			continue
		Engine.max_fps = 0
		var ms := int(float(_arg("--messen", "4")) * 1000.0)
		await create_timer(float(_arg("--vorlauf", "12"))).timeout      # (shaders and textures of the first view still load: 0.3 instead of 3 pictures/s)
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < ms:
			await process_frame
		print("LAND k%d_%s fps %.1f draw %d dreiecke %d stunde %.1f grenze %d" % [kap, v[0], (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0),
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), m.hour(), Engine.max_fps])
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("LAND fertig k", kap)
	quit(0)


func _bild_vp(datei: String) -> void:
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await _frames(6)
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(datei)


func _probe(pre: String) -> void:
	"""which way shows the place as the game does? the same place: own viewport with / without MSAA, without the helper layer (haze), and
	the window of the game itself"""
	vp.msaa_3d = Viewport.MSAA_DISABLED
	await _bild_vp(pre + "_b_ohne_msaa.png")
	cam.cull_mask = m.view_cam.cull_mask & ~int(m.HELPER_LAYER)
	await _bild_vp(pre + "_c_ohne_dunst.png")
	cam.cull_mask = m.view_cam.cull_mask
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.disable_3d = false
	DisplayServer.window_set_size(Vector2i(1280, 720))
	await create_timer(6.0).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(pre + "_d_fenster.png")
	print("LAND probe ", pre.get_file(), " fenster ", root.size, " msaa ", root.msaa_3d, " cam ", m.view_cam.global_position)
	vp.msaa_3d = Viewport.MSAA_2X
	await _bild_vp(pre + "_e_mit_fenster.png")
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
