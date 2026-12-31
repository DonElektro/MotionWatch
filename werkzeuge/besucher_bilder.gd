extends "figur_kopf_bilder.gd"
## Gruppenbild von Besuchern (Nr. sim-77): --aus <prefix> --arten person,child,… --samen 5 --alt (wie früher). Eigene kleine Welt.


func _fall(_f: Dictionary) -> void:
	var args := OS.get_cmdline_user_args()
	var arten := args[args.find("--arten") + 1].split(",")
	main.ambient = float(args[args.find("--grad") + 1]) if args.has("--grad") else 17.0
	main.weather = args[args.find("--wetter") + 1] if args.has("--wetter") else "clear"
	seed(int(args[args.find("--samen") + 1]))
	var S = load("res://scripts/besucher_schoen.gd")
	S.aus = args.has("--alt")
	main.quality = args[args.find("--grafik") + 1] if args.has("--grafik") else "nice"
	var ActorS = load("res://scripts/actor.gd")
	var n := arten.size()
	var tris := 0
	var ms := Time.get_ticks_msec()
	for i in range(n):
		main.menschen.before_build(arten[i])
		var nl: Dictionary = ActorS.npc_look
		var a = ActorS.new()
		welt.add_child(a)
		var x := (float(i) - (n - 1) * 0.5) * 0.82
		a.setup(main, arten[i], Vector3(x, 0, 0), Vector3(x, 0, -1), 0.0)
		ActorS.npc_look = {}
		a.process_mode = Node.PROCESS_MODE_DISABLED
		a.position = Vector3(x, 0, 0)
		await process_frame
		var fig = a.find_child("figur", true, false)
		if fig != null:
			for k in range(12):
				fig.sync(0.05)
		var d := 0
		for m in a.find_children("*", "MeshInstance3D", true, false):
			if (m.layers & 1) != 0 and m.is_visible_in_tree() and m.mesh != null:
				for si in range(m.mesh.get_surface_count()):
					var ar = m.mesh.surface_get_arrays(si)
					d += (ar[Mesh.ARRAY_INDEX].size() if ar[Mesh.ARRAY_INDEX] != null else ar[Mesh.ARRAY_VERTEX].size()) / 3
		tris += d
		print("BESUCHER ", arten[i], " ", nl.has("figur"), " ", d)
	print("BESUCHER erlaubt ", S.erlaubt(main), " real ", main.menschen.real(), " ", main.menschen.m_real, " ", main.menschen._testing(), " ", main.quality, " fps ", Engine.get_frames_per_second(), " ", S.FigurKopf.fassung(main, {}))
	print("BESUCHER Dreiecke ", tris, " Bau ms ", Time.get_ticks_msec() - ms)
	vp.size = Vector2i(1600, 760)
	cam.fov = 20.0 + n * 1.4
	cam.global_position = Vector3(0, 1.35, -7.2)
	cam.look_at(Vector3(0, 0.88, 0), Vector3.UP)
	for k in range(2):
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(out + ".png")
