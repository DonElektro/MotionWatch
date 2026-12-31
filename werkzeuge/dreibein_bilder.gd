extends SceneTree
## Bilder vom Dreibein (Nr. sim-72) unter Xvfb nach /tmp/db_<name>.png: fünf Höhen, Hang, Mover.
var main
func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()
func w(s: float) -> void:
	await create_timer(s).timeout
func foto(n: String, ab: float, h: float) -> void:
	main.follow = false
	var p: Vector3 = main.rig.global_position
	var d := Vector3(0.62, 0, -0.78) * ab
	var q := p + d + Vector3(0, h, 0)
	q.y = maxf(q.y, main.ground_y(q.x, q.z) + 0.25)
	main.view_cam.global_transform = Transform3D(Basis(), q).looking_at(p + Vector3(0, h * 0.62, 0), Vector3.UP)
	for l in main.find_children("*", "CanvasLayer", true, false):
		l.visible = false
	RenderingServer.render_loop_enabled = true   # (needs --fixed-fps)
	for i in range(6):
		await process_frame
	root.get_texture().get_image().save_png("/tmp/db_%s.png" % n)
	RenderingServer.render_loop_enabled = false
func _run() -> void:
	RenderingServer.render_loop_enabled = false   # needs --fixed-fps
	main.news_popup = false
	await w(3.0)
	if main.news != null and main.news.visible:
		main.news.close(false)
	main.eco_idle = false
	main.auto_visitors = false
	main.set_scene("camping")
	await w(1.0)
	main.season = "7"
	main.season_day = 0
	main.set_hour(11.0)
	main.weather = "clear"
	main.show_panel(false)
	main.set_mover(false)
	for m in [[0.4, 1.5, 0.6], [1.0, 2.2, 1.0], [1.6, 3.0, 1.4], [2.6, 4.4, 1.9], [4.0, 6.4, 2.6]]:
		main.set_mast(m[0])
		main.head.rotation.y = 0.9
		await w(0.4)
		await foto("%.1f" % m[0], m[1], m[2])
	main.set_mast(1.6)
	main.set_mover(true)
	await w(0.6)
	await foto("mover", 3.4, 1.5)
	quit()
