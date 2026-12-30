extends SceneTree
func _initialize(): _l.call_deferred()
func breit(c, tiefe):
	for k in c.get_children():
		if k is Control and k.get_combined_minimum_size().x > 318 and k.visible:
			var t = k.text.left(50) if "text" in k else ""
			if not k.get_children().any(func(x): return x is Control and x.visible and x.get_combined_minimum_size().x > 318): print("    ", k.get_class(), " ", k.get_combined_minimum_size().x, " ", t, " in ", k.get_parent().get_class(), " ", k.get_children().map(func(x): return x.text.left(20) if "text" in x else ""))
			breit(k, tiefe+1)
func _l():
	for a in OS.get_cmdline_user_args(): if a.begins_with("sprache="): load("res://scripts/i18n.gd").set_lang(a.substr(8))
	var n = load("res://labor.tscn").instantiate(); root.add_child(n)
	while n.roboter == null or not n.roboter.is_open(): await process_frame
	var lab = n.roboter
	for v in ["8","k4","kp","robi","q4","mover","wagen"]:
		lab.set_variante(v); await process_frame
		print("== ", v, " ", lab._panel_w)
		for id in lab.menue.seiten:
			var b = lab.menue.seiten[id]["box"]
			if b.get_combined_minimum_size().x > 318: print("  ", id, " ", b.get_combined_minimum_size().x); breit(b, 0)
	quit()
