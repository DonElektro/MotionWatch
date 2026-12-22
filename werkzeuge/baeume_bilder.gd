extends SceneTree
## Vorher/Nachher-Bilder der Bäume (Grafik «Bäume nah / fern», 21.12.2026) – wie flora_bilder.gd, dazu pro Ansicht
## «spot» (Bergtal-Schlafplatz, z. B. "waldlichtung"), «saison» und «ground_look». Ohne Fenster unter Xvfb:
##   cd simulator3d && HOME=<test-home> xvfb-run -s "-screen 0 1280x720x24" <godot> --path . -s "$PWD/../werkzeuge/flora_bilder.gd" \
##       -- --no-update --grafik normal --ansichten <ansichten.json> --aus <ordner/prefix_>
## ansichten.json: [{"name", "scene", "hour", "pos": [x,y,z], "look": [x,y,z], "fov", "tier": {"kind", "at": [x,z], "to": [x,z]},
##                  "wind", "fps_s"}]
## Schreibt <prefix><name>.png (freie Ansicht, ohne Bedienung), <prefix><name>_kopf.png (Bild der Kopfkamera für MoveEye)
## und <prefix>fps.json (Bilder pro Sekunde je Ansicht, gemessen mit derselben Kameralage in der grossen Ansicht).

var main
var vp: SubViewport
var cam: Camera3D
var out := "/tmp/baeume_"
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


var nur: Array = []


func i_opts(args: PackedStringArray) -> void:
	"""--nur a,b = nur diese Ansichten · --breite 960 = Bildgrösse (16:9) · --ohne-kameras = MoveEye-Kameras aus (schneller)"""
	var i := args.find("--nur")
	if i >= 0:
		nur = Array(args[i + 1].split(","))
	i = args.find("--breite")
	if i >= 0:
		vp.size = Vector2i(int(args[i + 1]), int(args[i + 1]) * 9 / 16)
	if "--ohne-kameras" in args:
		for x in main.find_children("*", "SubViewport", true, false):
			(x as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED


func wait(s: float) -> void:
	await create_timer(s).timeout


func _layout() -> String:
	"""Fingerabdruck der Szene (Hindernisse, Kronen): muss vorher / nachher gleich sein"""
	var h := 0.0
	for o in main.obstacles:
		h += str(o).hash() % 100000
	for t in main.tree_spots:
		h += Vector2(t[0]).x * 3.1 + Vector2(t[0]).y * 1.7 + float(t[1])
	var f := FileAccess.open(out + "hindernisse_%s.txt" % str(main.scene), FileAccess.WRITE)
	if f != null:
		for o in main.obstacles:
			f.store_line(str(o))
		for t in main.tree_spots:
			f.store_line(str(t))
		f.close()
	return "obstacles=%d trees=%d sum=%.2f" % [main.obstacles.size(), main.tree_spots.size(), h]


func _naechster_baum(pos: Vector3, min_h: float) -> Vector3:
	"""Fuss des nächsten Baums (Hindernis mit Höhe «ht» ab min_h: die Bäume der Bergtal-Bibliothek) – gleich im alten und im
	neuen Stand, weil die Hindernisse gleich bleiben"""
	var best := 1e18
	var foot := pos
	for o in main.obstacles:
		if not (o is Dictionary) or float(o.get("ht", 0.0)) < min_h or not o.has("c"):
			continue
		var c: Vector2 = o["c"]
		var d := Vector2(c.x - pos.x, c.y - pos.z).length_squared()
		if d < best:
			best = d
			foot = Vector3(c.x, main.ground_y(c.x, c.y), c.y)
	return foot


func _quiet() -> void:
	main.control({"action": "set", "id": "auto", "value": false})
	for v in main.visitors.get_children():
		v.queue_free()


func _run() -> void:
	await wait(3.0)
	main.eco_idle = false
	main.auto_perf = false                    # sonst schaltet die Auto-Grafik unter llvmpipe nach 30 s auf «einfach»
	var args := OS.get_cmdline_user_args()
	var qi := args.find("--qual")
	if qi >= 0:
		main._set_quality(args[qi + 1])
	var si := args.find("--saison")
	if si >= 0 and main.get("jahreszeiten") != null:
		main.control({"action": "jahreszeiten", "do": "set", "key": "mode", "value": args[si + 1]})
	var Q = load("res://scripts/quality.gd")
	print("BAEUME lite=", Q.lite(), " quality=", main.quality, " grafik=", main.grafik_mode, " renderer=", Q.renderer())
	vp = SubViewport.new()
	vp.size = Vector2i(1280, 720)
	vp.world_3d = root.world_3d
	vp.msaa_3d = root.msaa_3d
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.own_world_3d = false
	root.add_child(vp)
	var fl = main.get_node_or_null("flora_licht")             # Paket 2: the free view's colour grading also in these pictures
	if fl != null:
		fl.attach(vp)
	cam = Camera3D.new()
	cam.cull_mask = 1
	cam.far = 2000.0
	vp.add_child(cam)
	cam.current = true
	i_opts(args)
	var cur_scene := ""
	for v in views:
		if not nur.is_empty() and not str(v["name"]) in nur:
			continue
		var sc := str(v.get("scene", "camping"))
		var spot := str(v.get("spot", ""))
		var sais := str(v.get("bt_season", ""))
		if sc + "|" + spot + "|" + sais != cur_scene:
			if spot != "":
				main.set("bt_spot", spot)
			if v.has("bt_season"):
				main.set("bt_season", str(v["bt_season"]))
				if main.BT_MONTH.has(str(v["bt_season"])):
					main.season = main.BT_MONTH[str(v["bt_season"])]
			main.set_scene(sc)
			cur_scene = sc + "|" + spot + "|" + sais          # (a new season needs a new scene too)
			await wait(float(v.get("load_s", 6.0)))
		_quiet()
		await wait(0.3)
		print("BAEUME layout ", sc, " ", _layout())
		main.weather = str(v.get("weather", "clear"))
		main.wind = float(v.get("wind", 8.0))
		main.set_hour(float(v.get("hour", 13.0)))
		var p: Array = v["pos"]
		var l: Array = v["look"]
		var pos := Vector3(p[0], p[1], p[2])
		var look := Vector3(l[0], l[1], l[2])
		if v.get("ground", false):
			pos.y += main.ground_y(pos.x, pos.z)
			look.y += main.ground_y(look.x, look.z)
		elif v.get("ground_look", false):
			look.y += main.ground_y(look.x, look.z)
		if v.has("baum"):                                       # right in front of the tree nearest to pos (cones of the Bergtal library)
			var bd: Dictionary = v["baum"]
			var foot := _naechster_baum(pos, float(bd.get("min_h", 6.0)))
			var dirh := Vector3(pos.x - foot.x, 0, pos.z - foot.z).normalized()
			pos = foot + dirh * float(bd.get("dist", 5.0))
			pos.y = main.ground_y(pos.x, pos.z) + 1.7
			look = foot + Vector3(0, float(bd.get("h", 3.0)), 0)
			print("BAEUME baum ", v["name"], " fuss=", foot, " kamera=", pos)
		cam.fov = float(v.get("fov", 60.0))
		cam.look_at_from_position(pos, look, Vector3.UP)
		main.view_cam.global_transform = cam.global_transform
		main.view_cam.fov = cam.fov
		var tier = v.get("tier", null)
		var actor = null
		if tier != null:
			var at: Array = tier["at"]
			var to: Array = tier.get("to", at)
			var a3 := Vector3(at[0], 0, at[1])
			var t3 := Vector3(to[0], 0, to[1])
			actor = main.spawn(str(tier["kind"]), a3, t3)
			await wait(float(tier.get("walk_s", 2.5)))
			if tier.get("freeze", true) and actor != null and is_instance_valid(actor):
				actor.process_mode = Node.PROCESS_MODE_DISABLED
		await wait(1.5)
		# FPS: the big view with this camera
		var fs := float(v.get("fps_s", 6.0))
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		await wait(fs)
		var fps := (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0)
		var dc := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		var prim := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		var obj := Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		img.save_png(out + str(v["name"]) + ".png")
		var hc: Image = main.vps[0].get_texture().get_image()
		if hc != null:
			hc.save_png(out + str(v["name"]) + "_kopf.png")
		res[str(v["name"])] = {"fps": snappedf(fps, 0.01), "draw_calls": dc, "primitives": prim, "objects": obj}
		print("BAEUME view ", v["name"], " ", res[str(v["name"])])
		if actor != null and is_instance_valid(actor):
			actor.queue_free()
	var f := FileAccess.open(out + "fps.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(res))
	f.close()
	print("BAEUME fertig")
	quit(0)
