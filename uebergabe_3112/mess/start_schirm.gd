extends SceneTree
# Startbild ansehen: -- aus-Ordner
var main
func _initialize():
	RenderingServer.render_loop_enabled = false     # braucht --fixed-fps 60
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l.call_deferred()
func w(s):
	for i in int(s*60): await process_frame
func bild(n):
	RenderingServer.render_loop_enabled = true
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/tmp/sb/%s.png" % n); print("BILD ", n)
	RenderingServer.render_loop_enabled = false
func _l():
	await w(2.0)
	main.eco_idle = false; main.news_popup = false
	var g = main.gamen
	for d in [[Vector2i(1280,720), "breit"], [Vector2i(844,390), "quer"], [Vector2i(390,844), "hoch"]]:
		root.size = d[0]; await w(0.5)
		var t0 = Time.get_ticks_usec()
		g.startbild(); print("ZEIT %.1f ms" % ((Time.get_ticks_usec()-t0)/1000.0))
		await w(1.0)
		for k in ["gamen", "testen"]:
			g.bild.find_child(k, true, false).grab_focus(); g.bild.still = false; await w(1.5); await bild("s_%s_%s" % [d[1], k])
	quit()
