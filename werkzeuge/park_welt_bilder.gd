extends SceneTree
## Park-Dinge (Nr. haeuser-3, Punkt 7): Bilder in der echten Welt, alt und neu, am Tag, am Abend und mit Schnee:
##   cd simulator3d && xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/park_welt_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> --nur spielplatz,steg [--gross 1280x800] [--lite] [--nur-neu | --nur-alt]     (nur Fälle derselben Szene zusammen: das spart Zeit)
## Bildzeit (frisch gebaut, neu alt alt neu, die Welt steht still): --messen 3 [--runden 4] [--nur park,hecken,…] [--lite] [--teile] [--liste]
## Die Kamera steht neben dem ersten Ding der genannten Art (Lage in seinem Raum).

## Name: [Szene, Art, Auge, Ziel (im Raum des Dings), Bildwinkel, Uhrzeit, Schnee]
const FAELLE := {
	"spielplatz": ["ferienpark", "sandpit", Vector3(3.0, 2.6, 13.0), Vector3(1.0, 1.0, -5.0), 62.0, 12.5, false],
	"spielplatz_schnee": ["ferienpark", "sandpit", Vector3(3.0, 2.6, 13.0), Vector3(1.0, 1.0, -5.0), 62.0, 12.5, true],
	"steg": ["ferienpark", "rowboat", Vector3(-5.5, 2.6, -4.5), Vector3(3.0, 0.2, 2.0), 62.0, 12.5, false],
	"hecken": ["ferienpark", "hedge", Vector3(6.0, 1.7, 6.5), Vector3(-1.0, 0.8, -3.0), 62.0, 12.5, false],
	"hecken_schnee": ["ferienpark", "hedge", Vector3(6.0, 1.7, 6.5), Vector3(-1.0, 0.8, -3.0), 62.0, 12.5, true],
	"dorf": ["bergdorf", "fountain", Vector3(-4.5, 1.9, 7.5), Vector3(0.5, 1.2, -2.0), 62.0, 12.5, false],
	"dorf_abend": ["bergdorf", "fountain", Vector3(-4.5, 1.9, 7.5), Vector3(0.5, 1.2, -2.0), 62.0, 20.8, false],
	"dorf_nacht": ["bergdorf", "fountain", Vector3(-4.5, 1.9, 7.5), Vector3(0.5, 1.2, -2.0), 62.0, 23.0, false],
	"dorf_schnee": ["bergdorf", "fountain", Vector3(-4.5, 1.9, 7.5), Vector3(0.5, 1.2, -2.0), 62.0, 12.5, true],
	"garten": ["garten", "hedge", Vector3(4.0, 1.7, 7.0), Vector3(0.0, 0.8, 0.0), 62.0, 12.5, false],
	"garten_nacht": ["garten", "lamp", Vector3(4.0, 1.7, 10.0), Vector3(0.0, 2.2, 0.0), 62.0, 23.0, false]}
var main
var vp: SubViewport
var cam: Camera3D
var lagen := {}                                # Art -> Lage in der Welt (vom neuen Bau, gilt auch für den alten)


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


func _mittel(b: Image) -> float:
	var s := 0.0
	var n := 0
	for y in range(0, b.get_height(), 8):
		for x in range(0, b.get_width(), 8):
			s += b.get_pixel(x, y).get_luminance()
			n += 1
	return s / n * 255.0


func _bild() -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(3):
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
	var lite := "--lite" in OS.get_cmdline_user_args()
	main.set_grafik_mode("lite" if lite else "normal")
	if not lite:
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
	var merk := "%slagen_%s.txt" % [_arg("--aus", "/tmp/"), FAELLE[_arg("--nur").get_slice(",", 0)][0]]      # für --nur-alt (nach einem --nur-neu)
	var namen := _arg("--nur").split(",")
	for alt: bool in ([false] if "--nur-neu" in OS.get_cmdline_user_args() else ([true] if "--nur-alt" in OS.get_cmdline_user_args() else [false, true])):
		OS.set_environment("MW_PARK", "alt" if alt else "")
		main.set_scene(FAELLE[namen[0]][0])
		await wait(1.5)
		if not alt:
			for v in main.scene_parent.find_children("park_neu", "", true, false):
				if not v.is_queued_for_deletion():
					v.stand()
					for e: Dictionary in v.teile:
						var t: Transform3D = v.global_transform * (e["lage"] as Transform3D)
						if not lagen.has(e["kind"]):
							lagen[e["kind"]] = t
						elif t.origin.length() < (lagen[e["kind"]] as Transform3D).origin.length() and not e["kind"] in ["rowboat"]:
							lagen[e["kind"]] = t
			var d := FileAccess.open(merk, FileAccess.WRITE)
			d.store_string(var_to_str(lagen))
			d.close()
		elif lagen.is_empty():
			lagen = str_to_var(FileAccess.get_file_as_string(merk))
		for name: String in namen:
			var f: Array = FAELLE[name]
			var o: Transform3D = (lagen[f[1]] as Transform3D).orthonormalized()
			main.weather = "clear"
			main.jahreszeiten.set_mode("winter" if f[6] else "sommer")
			main.jahreszeiten.snow_mode = "on" if f[6] else "off"
			main.jahreszeiten.update()
			main.set_hour(f[5])
			main._sun_cache = [-1.0, Vector2.ZERO]
			for v in main.visitors.get_children():
				v.queue_free()
			main.white_light.visible = false
			cam.far = main.view_cam.far
			cam.fov = f[4]
			var auge: Vector3 = o * (f[2] as Vector3)
			auge.y = maxf(auge.y, float(main.ground_y(auge.x, auge.z)) + 1.5) if name != "steg" else auge.y
			cam.look_at_from_position(auge, o * (f[3] as Vector3))
			main.view_cam.global_transform = cam.global_transform
			main._update_sky()
			await wait(4.0 if f[6] else 1.2)
			var b := await _bild()
			b.save_png("%swelt_%s%s_%s.png" % [_arg("--aus", "/tmp/"), name, "_lite" if lite else "", "alt" if alt else "neu"])
			print("WELT %s %s: mittlere Helligkeit %.1f von 255" % [name, "alt" if alt else "neu", _mittel(b)])
	quit()


## Bildzeit: Name -> [Szene, Art, Auge, Ziel (im Raum des Dings), Uhrzeit]
const MESSEN := {"park": ["ferienpark", "sandpit", Vector3(3.0, 2.6, 13.0), Vector3(1.0, 1.0, -5.0), 12.5], "hecken": ["ferienpark", "hedge", Vector3(6.0, 1.7, 6.5), Vector3(-1.0, 0.8, -3.0), 12.5],
	"moveeye": ["ferienpark", "", Vector3(0, 1.6, 0), Vector3(0, 1.4, -10), 12.5], "abend": ["bergdorf", "fountain", Vector3(-4.5, 1.9, 7.5), Vector3(0.5, 1.2, -2.0), 21.5],
	"parkabend": ["ferienpark", "sandpit", Vector3(3.0, 2.6, 13.0), Vector3(1.0, 1.0, -5.0), 22.0], "seeufer": ["seeufer", "bench", Vector3(3.0, 1.7, 7.0), Vector3(0, 0.6, -3.0), 12.5],
	"garten": ["garten", "hedge", Vector3(4.0, 1.7, 7.0), Vector3(0.0, 0.8, 0.0), 12.5]}


func _knoten() -> Array:
	return main.scene_parent.find_children("park_neu", "", true, false).filter(func(v: Node) -> bool: return not v.is_queued_for_deletion())


func _bauen(name: String, neu: bool) -> void:
	OS.set_environment("MW_PARK", "" if neu else "alt")
	var f: Array = MESSEN[name]
	seed(5)
	main.set_scene(f[0])
	await wait(3.0)
	for v in main.visitors.get_children():
		v.queue_free()
	main.weather = "clear"
	main.wind = 6.0
	main.gusts = false
	main.jahreszeiten.set_mode("sommer")
	main.set_hour(f[4])
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	var o := Transform3D()
	if f[1] != "":
		if not lagen.has(name):                                       # das nächste Ding der Art (beim Aufwärmen gemerkt, gilt für alle Runden)
			var best := INF
			for v in _knoten():
				for e: Dictionary in v.teile:
					var t: Transform3D = v.global_transform * (e["lage"] as Transform3D)
					if e["kind"] == f[1] and t.origin.length() < best:
						best = t.origin.length()
						lagen[name] = t.orthonormalized()
		o = lagen[name]
	var auge: Vector3 = o * (f[2] as Vector3)
	auge.y = maxf(auge.y, float(main.ground_y(auge.x, auge.z)) + 1.5)
	cam.far = main.view_cam.far
	cam.fov = 60.0
	cam.look_at_from_position(auge, o * (f[3] as Vector3))
	main.view_cam.global_transform = cam.global_transform
	await wait(2.0)
	main.view_cam.global_transform = cam.global_transform
	for v in _knoten():
		v._auge = Vector3.INF
		v.stand()


func _mitte(a: Array) -> float:
	a.sort()
	return (a[(a.size() - 1) / 2] + a[a.size() / 2]) / 2.0


func _zeit(n: int) -> float:
	var t0 := Time.get_ticks_usec()
	for i in range(n):
		await RenderingServer.frame_post_draw
	return (Time.get_ticks_usec() - t0) / 1000.0 / n


func _liste(name: String) -> void:
	for v in _knoten():
		var z := {}
		for e: Dictionary in v.teile:
			var k := "%s %d" % [e["kind"], e["stufe"]]
			z[k] = z.get(k, 0) + 1
		print("PARKWELT LISTE %s %s" % [name, z])


func _messen(n: int) -> void:
	var art := "leicht" if "--lite" in OS.get_cmdline_user_args() else "normal"
	for name: String in _arg("--nur", ",".join(MESSEN.keys())).split(","):
		await _bauen(name, true)                                 # einmal vorweg, zählt nicht
		if "--liste" in OS.get_cmdline_user_args():
			_liste(name)
		var zeit := {true: [], false: []}
		var rufe := {}
		var teile := {}
		for r in range(int(_arg("--runden", "4"))):
			var neu: bool = [true, false, false, true][r % 4]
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
		print("PARKWELT MESSEN %s %s: neu %.1f alt %.1f ms (Mitte %+.1f %%, ruhigster Block %+.1f %%), Streuung neu %.0f bis %.0f, alt %.0f bis %.0f, Aufrufe / Dreiecke neu %s alt %s" % [name, art, mn, ma,
				(mn / ma - 1.0) * 100.0, (zeit[true][0] / zeit[false][0] - 1.0) * 100.0, zeit[true][0], zeit[true][-1], zeit[false][0], zeit[false][-1], rufe[true], rufe[false]])
		for w: String in teile:
			print("PARKWELT TEIL %s %s %s: %.1f ms" % [name, art, w, _mitte(teile[w])])


func _teile(n: int, teile: Dictionary) -> void:
	"""was kostet wie viel: je Art einmal ausblenden"""
	var mmi := []
	for v in _knoten():
		mmi.append_array(v.get_children().filter(func(x: Node) -> bool: return x is MultiMeshInstance3D and x.visible))
	var arten := ["alles"]
	for x in mmi:
		var k := "ohne " + str(x.name).rstrip("0123456789").trim_suffix("_licht").trim_suffix("_").rstrip("0123456789").trim_suffix("_")
		if not k in arten:
			arten.append(k)
	arten.append_array(["ohne Schatten", "ohne alles Neue"])
	var wirft := mmi.map(func(x: MultiMeshInstance3D) -> int: return x.cast_shadow)
	for d in range(2):
		for was: String in arten:
			for i in range(mmi.size()):
				mmi[i].visible = was != "ohne alles Neue" and not (was.begins_with("ohne ") and str(mmi[i].name).begins_with(was.trim_prefix("ohne ") + "_"))
				mmi[i].cast_shadow = 0 if was == "ohne Schatten" else wirft[i]
			await _zeit(2)
			teile[was] = teile.get(was, []) + [await _zeit(n)]
	for i in range(mmi.size()):
		mmi[i].visible = true
		mmi[i].cast_shadow = wirft[i]
