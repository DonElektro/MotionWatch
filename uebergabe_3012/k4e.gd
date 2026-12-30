extends SceneTree
var main; var lab
func _initialize():
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = main.roboter; lab.open(); lab.set_variante("k4"); await warte(0.5)
	for x in OS.get_cmdline_user_args():
		var q = x.split(","); var g := float(q[0]); lab.stop_all(); lab.set_groesse(g)
		lab.bew.tempo = float(q[1]); 
		lab.model.raum_werte(lab.model.space_rid, float(q[2])); await warte(1.0*sqrt(g))
		var c = lab.model.com(); lab.start_gang("auto"); var o = []; var mi = 1.0
		for i in int(1000*sqrt(g)):
			await physics_frame; var b = lab.model.segment_xf(0).basis; mi = minf(mi, b.y.y)
			if i % int(40*sqrt(g)) == 0: o.append("%d" % rad_to_deg(asin(clampf(b.z.y,-1,1))))
		print("PROBE %s min %.2f x %.2f | %s" % [x, mi, (lab.model.com().x-c.x)/g, " ".join(o)])
	quit()
