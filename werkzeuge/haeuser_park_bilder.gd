extends SceneTree
## Häuser im Simulator selbst, alt und neu (Nr. haeuser-1), unter Xvfb aus simulator3d/:
##   … <godot> --path . -s "$PWD/../werkzeuge/haeuser_park_bilder.gd" -- --no-update --no-tour --aus <prefix_> [--szene ferienpark] [--nur a,b] [--messen N] [--qual medium] [--lite] [--runden 2] [--stunde 14.5] [--wetter clear]
## Die Kamera steht vor dem Haus (Knoten «haus_<art>» bzw. dieselbe Stelle in der alten Szene). --messen N: Rechenzeit und Zeichenaufrufe je Bild,
## mit --runden 2 zählt die zweite Runde. «ueberblick»: vom Kopf von MoveEye aus 6 m Höhe zur Mitte aller Häuser. --lite: Grafik-Modus Lite.

# Name: [Art, das wievielte, Auge und Ziel im Rahmen des Hauses]
const ORTE := {"ueberblick": ["", 0, Vector3.ZERO, Vector3.ZERO], "rezeption": ["reception", 0, Vector3(6.5, 2.2, 15.0), Vector3(-0.6, 1.8, 2.0)], "laden": ["shop", 0, Vector3(5.0, 2.0, 11.0), Vector3(0, 1.7, 2.0)],
		"restaurant": ["restaurant", 0, Vector3(9.0, 3.2, 17.0), Vector3(0, 2.6, 2.0)], "chalets": ["chalet", 1, Vector3(9.0, 3.0, 16.0), Vector3(-2.0, 3.2, 0)],
		"bungalows": ["bungalow", 2, Vector3(9.0, 3.0, 14.0), Vector3(-3.0, 1.8, 0)], "dorf": ["church", 0, Vector3(26.0, 5.0, 34.0), Vector3(-4.0, 7.0, 4.0)],
		"innen": ["reception", 0, Vector3(5.2, 1.7, 3.3), Vector3(-1.4, 1.1, -2.2)],
		"laden_innen": ["shop", 0, Vector3(2.7, 1.7, 2.6), Vector3(-1.2, 1.1, -1.2)], "gaststube": ["restaurant", 0, Vector3(0.9, 2.4, 1.6), Vector3(-5.6, 1.3, 0.4)],
		"theke": ["restaurant", 0, Vector3(0.6, 2.3, 3.2), Vector3(5.6, 1.6, -1.4)],
		"tisch": ["restaurant", 0, Vector3(-4.6, 2.0, 2.0), Vector3(-7.0, 1.1, 3.3)], "sofa": ["reception", 0, Vector3(-2.4, 1.5, 3.4), Vector3(-5.2, 0.7, 0.5)]}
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
	await create_timer(s).timeout


func _bauen(alt: bool) -> void:
	OS.set_environment("MW_HAEUSER", "alt" if alt else "")
	var t := Time.get_ticks_msec()
	main.set_scene(_arg("--szene", "ferienpark"))
	print("PARK ", "alt" if alt else "neu", " gebaut in ms ", Time.get_ticks_msec() - t)
	await wait(2.0)
	for v in main.visitors.get_children():
		v.queue_free()
	main.weather = _arg("--wetter", "clear")
	main.set_hour(float(_arg("--stunde", "14.5")))
	await wait(1.0)


func _mitte() -> Vector3:
	"""die Mitte aller Häuser (auch der Felder am Ort von der Karte)"""
	var p := Vector3.ZERO
	var n := 0
	for h in main.scene_parent.find_children("haus_*", "Node3D", true, false):
		p += h.global_position
		n += 1
	var f: Node = main.scene_parent.find_child("haeuser_orte", true, false)
	if f != null:
		return f.felder[f.felder.size() / 3]["mitte"]
	return p / maxf(1.0, n) if p.length() > 1.0 else Vector3(0, 0, -10)


func _cpu() -> float:
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ)
	var w := f.get_line().get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(1.0)
	main.eco_idle = false
	main.auto_perf = false
	if main.get("handy") != null:
		main.handy.on = false
	main.season = _arg("--monat", "7")
	if "--lite" in OS.get_cmdline_user_args():
		main.set_grafik_mode("lite")
	else:
		main.set_grafik_mode("normal")
		main._set_quality(_arg("--qual", "medium"))
	main.control({"action": "set", "id": "auto", "value": false})
	vp = SubViewport.new()
	vp.size = Vector2i(1280, 720)
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask                    # wie die Ansicht: auch die Leute in den Häusern
	cam.far = 4000.0
	cam.fov = 58.0
	vp.add_child(cam)
	cam.current = true
	var aus := _arg("--aus", "/tmp/park_")
	var nur := _arg("--nur")
	var lage := {}
	var mitte := Vector3.ZERO
	var runden := []
	for i in range(int(_arg("--runden", "1"))):
		runden += [false, true]
	for alt in runden:
		await _bauen(alt)
		if lage.is_empty():
			for h in main.scene_parent.find_children("haus_*", "Node3D", true, false):
				var art := str(h.name).trim_prefix("haus_").rstrip("0123456789")
				lage[art] = lage.get(art, []) + [h.global_transform]
			var zahl := {}
			for a in lage:
				zahl[a] = lage[a].size()
			print("PARK Häuser ", zahl)
			mitte = _mitte()
		for name in ORTE:
			if nur != "" and not name in nur.split(","):
				continue
			var o: Array = ORTE[name]
			if o[0] == "":
				cam.look_at_from_position(Vector3(0, 6, 0), mitte, Vector3.UP)
			elif not lage.has(o[0]):
				continue
			else:
				var t: Transform3D = lage[o[0]][mini(o[1], lage[o[0]].size() - 1)]
				cam.look_at_from_position(t * o[2], t * o[3], Vector3.UP)
			main.view_cam.global_transform = cam.global_transform
			var v: Node = main.scene_parent.find_child("haeuser", true, false)
			var v2: Node = main.scene_parent.find_child("haeuser_orte", true, false)
			if v2 != null:
				v2.stand(true)
			if v != null:
				v.stand(true)
				await wait(float(_arg("--warten", "0")))        # Leute, Lampen, Tür (haeuser_begehbar.gd)
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(5):
				await RenderingServer.frame_post_draw
			var n := int(_arg("--messen", "0"))
			var ms := INF                                           # der ruhigste von fünf Blöcken: andere Programme stören weniger
			for k in range(5 if n > 0 else 0):
				var c0 := _cpu()
				for i in range(maxi(1, n / 5)):
					await RenderingServer.frame_post_draw
				ms = minf(ms, (_cpu() - c0) / maxi(1, n / 5))
			var info := vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
			var prim := vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
			print("PARK ", name, " ", "alt" if alt else "neu", " Aufrufe ", info, " Dreiecke ", prim, " ms/Bild ", snappedf(ms, 0.1) if n > 0 else "-")
			vp.get_texture().get_image().save_png("%s%s_%s.png" % [aus, name, "alt" if alt else "neu"])
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	quit()
