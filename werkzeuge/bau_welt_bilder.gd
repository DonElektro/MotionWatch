extends SceneTree
## Baustelle (Nr. haeuser-3, Punkt 6): Bilder in der echten Welt, alt und neu, am Tag, am Abend, nachts und mit Schnee:
##   cd simulator3d && xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/bau_welt_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> [--nur tag,abend] [--gross 1280x800] [--lite] [--nur-neu]
## Bildzeit (frisch gebaut, neu alt alt neu): --messen 5 [--runden 4] [--nur baustelle,zaun,platz,garten,parkplatz] [--lite]; --teile: was kostet wie viel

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
		main._set_quality("medium" if "--messen" in OS.get_cmdline_user_args() else "nice")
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
	if "--messen" in OS.get_cmdline_user_args():
		await _messen(int(_arg("--messen")))
		quit()
		return
	for alt: bool in ([false] if "--nur-neu" in OS.get_cmdline_user_args() else [true, false]):
		OS.set_environment("MW_BAUSTELLE", "alt" if alt else "")
		main.set_scene("baustelle")
		await wait(2.0)
		_stand()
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
main.scenes.root.find_children("schnee", "MeshInstance3D", true, false).filter(func(x: MeshInstance3D) -> bool: return x.visible and x.mesh != null).size()])
			print("WELT %s %s: mittlere Helligkeit %.1f von 255" % [name, "alt" if alt else "neu", _mittel(b)])
	quit()


## Bildzeit: Name -> [Szene, Auge, Ziel]; ohne Ziel: auf das nächste neue Teil
const MESSEN := {"baustelle": ["baustelle", Vector3(0, 1.6, 0), Vector3(0, 2.2, -16)], "zaun": ["baustelle", Vector3(-20.5, 1.6, -2.0), Vector3(0, 1.0, -4.6)],
	"platz": ["baustelle", Vector3(-10.5, 1.7, -14.5), Vector3(2.0, 2.2, -19.5)], "garten": ["garten", Vector3(14, 2.0, 2), Vector3(52, 4.0, -10)], "parkplatz": ["parkplatz", null, null]}


func _stand() -> void:
	for v in main.scene_parent.find_children("baustelle_neu", "", true, false):
		if not v.is_queued_for_deletion():
			v.stand()


func _bauen(name: String, neu: bool) -> void:
	OS.set_environment("MW_BAUSTELLE", "" if neu else "alt")
	seed(5)
	main.set_scene(MESSEN[name][0])
	await wait(3.0)
	for v in main.visitors.get_children():
		v.queue_free()
	main.weather = "clear"
	main.wind = 6.0
	main.gusts = false
	main.set_hour(12.5)
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	var auge = MESSEN[name][1]
	var ziel = MESSEN[name][2]
	if auge == null:
		if not has_meta("blick"):
			var best := INF
			for v in main.scene_parent.find_children("baustelle_neu", "", true, false):
				for e: Dictionary in v.teile:
					var p: Vector3 = (e["node"] as Node3D).global_position
					if e["art"] == "container" and p.length() < best:
						best = p.length()
						set_meta("blick", [p + Vector3(5.5, 1.9, 7.0), p + Vector3(0, 1.0, 0)])
		auge = get_meta("blick")[0]
		ziel = get_meta("blick")[1]
	cam.far = main.view_cam.far
	cam.fov = 60.0
	cam.look_at_from_position(auge, ziel)
	main.view_cam.global_transform = cam.global_transform
	await wait(2.0)
	main.view_cam.global_transform = cam.global_transform
	_stand()


func _mitte(a: Array) -> float:
	a.sort()
	return (a[(a.size() - 1) / 2] + a[a.size() / 2]) / 2.0


func _zeit(n: int) -> float:
	var t0 := Time.get_ticks_usec()
	for i in range(n):
		await RenderingServer.frame_post_draw
	return (Time.get_ticks_usec() - t0) / 1000.0 / n


func _liste(name: String) -> void:
	"""welche Teile in welcher Fassung, mit Dreiecken"""
	for v in main.scene_parent.find_children("baustelle_neu", "", true, false):
		for e: Dictionary in v.teile:
			var z := []
			for k: String in ["haus", "auto", "klar", "schatten"]:
				var t := 0
				var mesh: Mesh = (e[k] as MeshInstance3D).mesh
				if mesh != null:
					for i in range(mesh.get_surface_count()):
						t += (mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
				z.append(t)
			print("BAUWELT LISTE %s %s Stufe %d: haus, auto, klar, schatten %s" % [name, e["art"], e["stufe"], z])


func _messen(n: int) -> void:
	"""die Welt steht still, gezeichnet wird nur diese Ansicht"""
	var art := "leicht" if "--lite" in OS.get_cmdline_user_args() else "normal"
	for name: String in _arg("--nur", ",".join(MESSEN.keys())).split(","):
		await _bauen(name, true)                                 # einmal vorweg, zählt nicht
		if "--liste" in OS.get_cmdline_user_args():
			_liste(name)
			continue
		var zeit := {true: [], false: []}
		var rufe := {}
		var teile := {}
		for r in range(int(_arg("--runden", "4"))):
			var neu: bool = [true, false, false, true, true, false, false, true][r % 8]
			await _bauen(name, neu)
			root.disable_3d = true
			paused = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			await _zeit(3)
			for b in range(3):
				zeit[neu].append(await _zeit(n))
			var ri := vp.get_viewport_rid()
			rufe[neu] = [RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
					RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)]
			if neu and "--teile" in OS.get_cmdline_user_args():
				await _teile(n, teile)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			paused = false
		var mn := _mitte(zeit[true])
		var ma := _mitte(zeit[false])
		print("BAUWELT MESSEN %s %s: neu %.1f alt %.1f ms (Mitte %+.1f %%, ruhigster Block %+.1f %%), Streuung neu %.0f bis %.0f, alt %.0f bis %.0f, Aufrufe / Dreiecke neu %s alt %s" % [name, art, mn, ma,
				(mn / ma - 1.0) * 100.0, (zeit[true][0] / zeit[false][0] - 1.0) * 100.0, zeit[true][0], zeit[true][-1], zeit[false][0], zeit[false][-1], rufe[true], rufe[false]])
		for w: String in teile:
			print("BAUWELT TEIL %s %s %s: %.1f ms" % [name, art, w, _mitte(teile[w])])


func _teile(n: int, teile: Dictionary) -> void:
	var alle := []
	for v in main.scene_parent.find_children("baustelle_neu", "", true, false):
		v.set_process(false)
		alle.append_array(v.teile)
	for d in range(2):
		for was: String in ["alles", "ohne Zaun", "ohne Zaungitter", "ohne Gerüst", "ohne Kran", "ohne Bagger", "ohne Schatten", "ohne alles Neue"]:
			for e: Dictionary in alle:
				(e["node"] as Node3D).visible = not (was == "ohne alles Neue" or (was == "ohne Zaun" and e["art"] == "bauzaun") or (was == "ohne Gerüst" and e["art"] == "rohbau") or (was == "ohne Kran" and e["art"] == "kran") or (was == "ohne Bagger" and e["art"] == "bagger"))
				(e["klar"] as Node3D).visible = not (was == "ohne Zaungitter" and e["art"] == "bauzaun")
				(e["schatten"] as Node3D).visible = was != "ohne Schatten"
			await _zeit(2)
			teile[was] = teile.get(was, []) + [await _zeit(n)]
	for e: Dictionary in alle:
		for k in [e["node"], e["klar"], e["schatten"]]:
			(k as Node3D).visible = true
