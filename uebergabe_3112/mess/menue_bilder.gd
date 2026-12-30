extends SceneTree
# -- aus=<Ordner> was=<breite>x<hoehe>:<modell>:<seite[+ansicht|+info|+wahl|+leiste|+zu|+mehr|+such=..]>,…   (--touch dazu)
var n
var lab
func _initialize():
	RenderingServer.render_loop_enabled = false
	_l.call_deferred()
func w(s):
	for i in int(s*60): await process_frame
func _l():
	var aus := "/tmp/menue"; var was := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("aus="): aus = a.substr(4)
		if a.begins_with("was="): was = Array(a.substr(4).split(","))
		if a.begins_with("stil="): load("res://scripts/ui_style.gd").kacheln = true
		if a.begins_with("sprache="): load("res://scripts/i18n.gd").set_lang(a.substr(8))
	n = load("res://labor.tscn").instantiate(); root.add_child(n)
	while n.roboter == null or not n.roboter.is_open(): await process_frame
	lab = n.roboter; lab.feedback_on = "feedback" in OS.get_cmdline_user_args(); lab.control({"do": "close"}); lab.open()
	var h = lab.layer.find_child("hinweis_pc", true, false)
	if h: h.queue_free()
	for e in was:
		var t = e.split(":"); var g = t[0].split("x")
		root.size = Vector2i(int(g[0]), int(g[1]))
		lab.set_variante(t[1]); await w(0.6)
		var opt = Array(t[2].split("+")); var s = opt.pop_front()
		lab.ansicht_zeigen(false); lab.steu.set_leiste("leiste" in opt); lab.set_panel(not "zu" in opt)
		lab.set_tab(s)
		if "ansicht" in opt: lab.ansicht_zeigen(true)
		if "info" in opt: lab.menue.info_um()
		if "wahl" in opt: lab.menue.wahl_zeigen(true)
		if "mehr" in opt:
			for b in lab._sub_folds(lab.menue.seiten[lab.menue.pfad[-1]]["box"]): if b.has_meta("mehr"): lab.menue.klappe(b, true)
		for o in opt: if o.begins_with("such="):
			lab.menue.suche_zeigen(true); lab._w["suche"].text = o.substr(5); lab.menue.suche(o.substr(5))
		if "koerper" in opt: lab.steu.aktion("koerper")
		await w(0.6)
		RenderingServer.render_loop_enabled = true
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		var nm = e.replace(":", "_").replace("+", "_").replace("=", "")
		root.get_texture().get_image().save_png(aus + "/%s.png" % nm); print("BILD ", nm, " Breite ", lab._panel_w)
		RenderingServer.render_loop_enabled = false
	quit()
