extends SceneTree
# -- was(labor|hoehle) aus-Ordner
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args()
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main
	_l()
func w(s):
	# braucht --fixed-fps 60; ohne GPU-Partikel
	RenderingServer.render_loop_enabled = false
	for i in int(s * 60): await process_frame
func bild(n):
	RenderingServer.render_loop_enabled = true
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s/%s.jpg" % [a[1], n], 0.85); print("BILD ", n)
func _l():
	for i in 20: await process_frame
	if a[0] == "labor":
		lab = main.roboter; lab.open(); await w(0.8)
		for v in ["kp", "q4", "mover", "wagen"]:
			lab.set_variante(v); await w(0.4)
			lab.set_power(true); await w(1.0); await bild(v + "_1x_power")
			lab.set_groesse(4.0); lab.set_power(v == "kp"); await w(1.2); await bild(v + "_4x")
			lab.set_groesse(1.0); lab.set_power(false)

	if a[0] == "hoehle":
		main.set_scene("bergtal")
		for i in 90:
			await w(1.0)
			if main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null: break
		await w(1.5)
		main.explore.frei_erkunden(); await w(0.5)
		var hl = main.explore.get_node("hoehle_labor"); var HL = hl.get_script(); var Bt = load("res://scripts/bergtal.gd")
		var b = main.scenes.data["bergtal"]
		var q = HL.tal_xz(-6.0, 0.0)
		main.explore.person.place(b.W(Vector3(q.x, Bt.H(q.x, q.y), q.y)))
		await w(4.0)
		hl.hin(); await w(6.0); await bild("hoehle_wahl")
		hl.control({"do":"wahl","modell":"kp"}); await w(0.5); hl.set_power(true); await w(1.0); await bild("hoehle_power")
		hl.losfahren(); hl.control({"do":"fahren","v":1.0,"r":0.0}); await w(2.0); await bild("hoehle_fahren")
		hl.set_groesse(4.0, false); await w(3.0); await bild("hoehle_4x")
	quit()
