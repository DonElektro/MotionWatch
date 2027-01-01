extends SceneTree
## Park-Dinge (Nr. haeuser-3, Punkt 7): Bilder in der echten Welt, alt und neu, am Tag, am Abend und mit Schnee:
##   cd simulator3d && xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/park_welt_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> --nur spielplatz,steg [--gross 1280x800] [--lite] [--nur-neu | --nur-alt]     (nur Fälle derselben Szene zusammen: das spart Zeit)
## Die Einbaustellen setzt park_stellen.gd im Speicher ein. Die Kamera steht neben dem ersten Ding der genannten Art (Lage in seinem Raum).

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
	var s: String = load((get_script() as GDScript).resource_path.get_base_dir() + "/park_stellen.gd").einsetzen()
	if s != "":
		print("FEHLER ", s)
		quit(1)
		return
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
		main._set_quality("nice")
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
