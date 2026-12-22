extends SceneTree
## Vorher/Nachher-Bilder «Boden und Streuobjekte» im Bergtal (Grafik Schritt 3 + 4), ohne Fenster unter Xvfb:
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render.lock xvfb-run -s "-screen 0 1280x720x24" <godot> --path . -s "$PWD/../werkzeuge/boden_bilder.gd" \
##       -- --no-update --grafik normal --ansichten ../werkzeuge/boden_ansichten.json --aus <ordner/prefix_>
## Ansichten in TAL-Koordinaten (bergtal.gd: x = Osten, z = Süden): {"name", "pos": [x, z, Höhe über Boden], "look": [x, z, dy],
## "hour", "fov", "spot", "season" (sommer), "fps_s"}. Schreibt <prefix><name>.png und <prefix>fps.json (Bilder/s, Draw Calls je Ansicht).

var main
var vp: SubViewport
var cam: Camera3D
var out := "/tmp/boden_"
var views: Array = []
var res := {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1]
	i = args.find("--ansichten")
	if i >= 0:
		views = JSON.parse_string(FileAccess.get_file_as_string(args[i + 1]))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func _run() -> void:
	await wait(3.0)
	main.eco_idle = false
	main.auto_perf = false                    # sonst schaltet die Auto-Grafik unter llvmpipe mitten im Lauf auf «einfach»
	var args := OS.get_cmdline_user_args()
	var qi := args.find("--qual")
	if qi >= 0:
		main._set_quality(args[qi + 1])
	var Q = load("res://scripts/quality.gd")
	print("BODEN lite=", Q.lite(), " quality=", main.quality, " grafik=", main.grafik_mode, " renderer=", Q.renderer())
	vp = SubViewport.new()
	vp.size = Vector2i(800, 450)
	var gi := args.find("--groesse")          # z. B. --groesse 1280x720
	if gi >= 0:
		vp.size = Vector2i(int(args[gi + 1].get_slice("x", 0)), int(args[gi + 1].get_slice("x", 1)))
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.own_world_3d = false
	root.add_child(vp)
	root.disable_3d = true                    # nur dieses Bild zeichnen (Speicher, Zeit unter llvmpipe); Bilder/s = dieses Bild
	root.msaa_3d = Viewport.MSAA_DISABLED
	DisplayServer.window_set_size(Vector2i(320, 180))
	for v in main.vps:                        # Kamerabilder für MoveEye: hier nicht gebraucht (Speicher)
		(v as SubViewport).size = Vector2i(64, 64)
	cam = Camera3D.new()
	cam.cull_mask = 1
	cam.far = 4000.0
	vp.add_child(cam)
	cam.current = true
	var cur := ""
	var nur := ""
	var ni := args.find("--nur")              # z. B. --nur tal_tag,nah_fels
	if ni >= 0:
		nur = "," + args[ni + 1] + ","
	for v in views:
		if nur != "" and not nur.contains("," + str(v["name"]) + ","):
			continue
		if FileAccess.file_exists(out + str(v["name"]) + ".png") and not "--neu" in args:
			continue                              # schon da (Neustart nach Abbruch: weiter bei der nächsten Ansicht)
		var spot := str(v.get("spot", "huette")) + "|" + str(v.get("season", "sommer"))
		if spot != cur:
			var same: bool = cur == "" and str(main.scene) == "bergtal" and main.bt_season == str(v.get("season", "sommer")) \
					and main.bt_spot == spot.get_slice("|", 0)
			main.bt_season = str(v.get("season", "sommer"))
			main.bt_spot = spot.get_slice("|", 0)
			main.season = main.BT_MONTH[main.bt_season]      # Sonnenbahn passend zur Jahreszeit (sonst das heutige Datum)
			main._sun_cache = [-1.0, Vector2.ZERO]
			if not same:                          # schon so geladen (Einstellungen): nicht zweimal bauen (Speicher)
				main.set_scene("bergtal")
			cur = spot
			await wait(5.0)
			var fl = main.get_node_or_null("flora_licht")
			if fl != null:
				fl.attach(vp)
		main.control({"action": "set", "id": "auto", "value": false})
		for vis in main.visitors.get_children():
			vis.queue_free()
		var bt = main.scenes.data.get("bergtal", null)
		main.weather = str(v.get("weather", "clear"))
		main.wind = 3.0
		main.set_hour(float(v.get("hour", 13.0)))
		var p: Array = v["pos"]
		var l: Array = v["look"]
		if v.has("auto"):
			# «auto»: das Streuobjekt dieser Art, das pos am nächsten liegt - Kamera «dist» m davor (Richtung wie pos -> look)
			var L: Dictionary = load("res://scripts/boden_streu.gd").lists(bt)
			var best := Vector2.ZERO
			var bd := 1e9
			for e in L.get(str(v["auto"]), []):
				var q := Vector2(float(e[1]), float(e[2]))
				var dd := q.distance_to(Vector2(float(p[0]), float(p[1])))
				if dd < bd:
					bd = dd
					best = q
			var dir := (Vector2(float(l[0]), float(l[1])) - Vector2(float(p[0]), float(p[1]))).normalized()
			var c0 := best - dir * float(v.get("dist", 5.0))
			print("BODEN auto ", v["auto"], " bei ", best, " (", snappedf(bd, 0.1), " m von pos)")
			p = [c0.x, c0.y, p[2]]
			l = [best.x, best.y, float(l[2])]
		var pos: Vector3 = bt.WG(float(p[0]), float(p[1]), float(p[2]))
		var look: Vector3 = bt.WG(float(l[0]), float(l[1]), float(l[2]))
		if v.has("welt"):                          # Szenen-Koordinaten [x, y, z] (Zelt = 0,0,0), wie in baeume_bilder.gd
			pos = Vector3(v["welt"][0][0], v["welt"][0][1], v["welt"][0][2])
			look = Vector3(v["welt"][1][0], v["welt"][1][1], v["welt"][1][2])
		cam.fov = float(v.get("fov", 60.0))
		cam.look_at_from_position(pos, look, Vector3.UP)
		main.view_cam.global_transform = cam.global_transform
		main.view_cam.fov = cam.fov
		var nah = bt.tal.get_node_or_null("boden_nah")       # das Nahfeld (Grasbüschel, Blumen) sofort um diese Kamera bauen
		if nah != null:
			nah.focus_cam = cam
			nah.fill_now()
			print("BODEN nah ", nah.cells.size(), " Felder, ", nah.n_tufts, " Büschel, ", nah.n_flowers, " Blumen")
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		await wait(2.0)
		var fs := float(v.get("fps_s", 3.0))
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		await wait(fs)
		var fps := (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0)
		var dc := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		var prim := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		img.save_png(out + str(v["name"]) + ".png")
		res[str(v["name"])] = {"fps": snappedf(fps, 0.01), "draw_calls": dc, "primitives": prim}
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		print("BODEN view ", v["name"], " ", res[str(v["name"])])
	var f := FileAccess.open(out + "fps.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(res))
	f.close()
	print("BODEN fertig")
	quit(0)
