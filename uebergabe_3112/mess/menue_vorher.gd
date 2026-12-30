extends SceneTree
# Bestand aller Kennungen und Bedienelemente je Modell: -- <aus.json>
var n
func ctl(x, o, weg):
	for c in x.get_children():
		if c is Control:
			var t := ""
			if c is OptionButton: t = "O:" + (c.tooltip_text if c.tooltip_text != "" else c.get_parent().get_child(0).text if c.get_parent().get_child(0) is Label else "")
			elif c is CheckButton: t = "S:" + c.text
			elif c is Button: t = "K:" + (c.text if c.text != "" else c.tooltip_text)
			elif c is HSlider:
				var b = c.get_parent().get_child(0)
				t = "R:" + (b.text if b is Label else b.get_child(0).text)
			elif c is LineEdit: t = "E:" + c.placeholder_text
			if t != "": o.append(t)
		ctl(c, o, weg)
func _initialize(): _l.call_deferred()
func _l():
	n = load("res://labor.tscn").instantiate(); root.add_child(n)
	while n.roboter == null or not n.roboter.is_open(): await process_frame
	var lab = n.roboter
	var out := {}
	for v in ["8","6","4","3","2","k4","kp","k6","robi","q4","mover","wagen"]:
		lab.set_variante(v)
		for i in 60: await process_frame
		var o := []
		ctl(lab.win, o, "")
		var sicht := []
		for id in lab._gruppen: if lab._gruppen[id].get_meta("card").visible: sicht.append(id)
		out[v] = {"w": lab._w.keys(), "sl": lab._sl.keys(), "ui": lab.steu._ui.keys(), "pro": lab.pro_seiten._w.keys() if lab.pro_seiten else [], "fz": lab.fz_seiten.w.keys() if lab.fz_seiten else [], "ki": lab.ki._w.keys() if "_w" in lab.ki else [], "gruppen": sicht, "teile": o, "breite": lab._panel_w}
		print(v, " ", o.size(), " Breite ", lab._panel_w, " Gänge ", lab._gaenge().size(), " Posen ", lab._posen().size(), " Abl ", lab._ablaeufe().size(), " tempo ", lab.bew.tempo)
	var f = FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	f.store_string(JSON.stringify(out, " ")); f.close()
	quit()
