extends SceneTree
## Bilder der Maschinen an ihrem Ort (Nr. sim-74) unter Xvfb nach /tmp/mo_<ort>_<nr>.png:  … -- ort:art,art[:monat] …
const MO = preload("res://scripts/maschinen_orte.gd")
var main
func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()
func _run() -> void:
	RenderingServer.render_loop_enabled = false   # needs --fixed-fps
	main.news_popup = false
	main.auto_visitors = false
	await create_timer(3.0).timeout
	if main.news != null and main.news.visible:
		main.news.close(false)
	main.eco_idle = false
	main.show_panel(false)
	for a in OS.get_cmdline_user_args():
		if not ":" in a or not MO.ORTE.has(a.get_slice(":", 0)):
			continue
		var ort: String = a.get_slice(":", 0)
		var monat: String = a.get_slice(":", 2) if a.get_slice_count(":") > 2 else "7"
		main.season = monat
		main.season_day = 0
		if ort in ["bergtal", "bergdorf", "pfadilager", "wald"]:
			main.bt_season = "winter" if monat == "1" else "sommer"
		main.set_scene(ort)
		main.set_hour(12.5 if monat == "1" else 10.5)
		main.weather = "clear"
		main.follow = false
		await create_timer(1.5).timeout
		var s = null
		for c in main.scene_parent.find_children("maschinen*", "Node3D", true, false):
			if c.get_script() == MO and c.ort == ort:
				s = c
		if s == null:
			print("MO kein ", ort)
			continue
		s._wann()
		var nr := 0
		for art in a.get_slice(":", 1).split(","):
			for d in s.dinge:
				if d["art"] != art:
					continue
				var n: Node3D = d["node"]
				var p := n.global_position
				var g: Array = s.Ma.ARTEN[art]
				var ab: float = maxf(3.2, maxf(g[1], g[2]) * 1.9 + 1.5)
				var q: Vector3 = p + n.global_basis.z.rotated(Vector3.UP, 0.7) * ab
				q.y = maxf(p.y, main.ground_y(q.x, q.z)) + 0.9 + ab * 0.16
				main.view_cam.global_transform = Transform3D(Basis(), q).looking_at(p + Vector3(0, float(g[3]) * 0.4, 0), Vector3.UP)
				for l in main.find_children("*", "CanvasLayer", true, false):
					l.visible = false
				await create_timer(0.6).timeout
				RenderingServer.render_loop_enabled = true
				for i in range(6):
					await process_frame
				root.get_texture().get_image().save_png("/tmp/mo_%s_%d.png" % [ort, nr])
				print("MO %s_%d %s sichtbar %s %s" % [ort, nr, art, n.visible, p])
				RenderingServer.render_loop_enabled = false
				nr += 1
				break
	quit()
