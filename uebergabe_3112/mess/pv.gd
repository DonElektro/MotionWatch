extends SceneTree
var main
func _initialize():
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l.call_deferred()
func _l():
	await create_timer(3.0).timeout
	root.size = Vector2i(1366,768); main.news_popup = false
	await create_timer(1.0).timeout
	main.show_panel(true); await create_timer(1.0).timeout
	print("Fenster ", root.get_visible_rect(), " panel ", main.ui_root.get_global_rect(), " vis ", main.ui_root.is_visible_in_tree())
	main.padview.dock_t = main.now()
	print("compose ", main.padview.dock_compose(), " bare_t ", main.padview.bare_t)
	for r in main.padview.overlay_rects(): print("RECT ", r)
	for L in main.padview._ovl_layers:
		for c in L.get_children():
			if c is Control and c.is_visible_in_tree(): print("LAYER ", L.get_parent().name, "/", L.get_parent().get_script().resource_path.get_file() if L.get_parent().get_script() else "", " z", L.layer, " mat ", c.material.shader.resource_path if c.material is ShaderMaterial and c.material.shader else "", " farbe ", c.color if c is ColorRect else "", " ", L.name, " ", c.name, " ", c.get_class(), " ", c.get_global_rect(), " ", c.get_script().resource_path if c.get_script() else "")
	for L in main.padview._ovl_layers:
		if L.layer == 120:
			for x in L.find_children("*", "Label", true, false).slice(0,6): print("LAYER120 ", x.text.left(60))
			for x in L.find_children("*", "Button", true, false).slice(0,6): print("LAYER120B ", x.name, " ", x.text.left(60), x.tooltip_text)
	quit()
