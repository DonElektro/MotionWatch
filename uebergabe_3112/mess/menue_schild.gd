extends SceneTree
# Schriftzug in der Halle, von innen gesehen: -- <datei.png>
func _initialize(): RenderingServer.render_loop_enabled = false; _l.call_deferred()
func _l():
	var h = load("res://scripts/hoehle_labor.gd").new(); var n := Node3D.new(); root.add_child(n)
	h.innen_n = n; h._halle()
	var c := Camera3D.new(); root.add_child(c); c.current = true; c.position = Vector3(23.0, 2.2, 1.5); c.look_at(Vector3(14.0, 2.6, 0)); c.cull_mask = 0xFFFFF
	for i in 3: await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[-1]); print("BILD"); quit()
