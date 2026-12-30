extends SceneTree
# Bestand VOR dem Umbau (alter Stand): alles, was sichtbar und erreichbar war, je Modell mit Anzahl -> Datei
var lab
func name_von(c) -> String:
	if c is OptionButton: return "Liste " + (c.tooltip_text if c.tooltip_text != "" else "Modell")
	if c is CheckButton: return "Schalter " + c.text
	if c is Button: return "Knopf " + (c.text if c.text != "" else c.tooltip_text)
	if c is HSlider:
		var b = c.get_parent().get_child(0)
		var t: String = b.text if b is Label else b.get_child(0).text
		if b is Label: for i in t.length(): if t[i].is_valid_int() or t[i] == "-": t = t.left(i).strip_edges(); break
		return "Regler " + t
	if c is LineEdit: return "Feld " + c.placeholder_text
	if c.get_script() == load("res://scripts/roboter_stick.gd"): return "Stick " + c.achsen
	return ""
func sammeln(n, o):
	for c in n.get_children():
		if c is Control and c.is_visible_in_tree():
			var t = name_von(c)
			if t.contains(" ") and t.split(" ", true, 1)[1] != "": o[c.get_instance_id()] = t
		sammeln(c, o)
func _initialize(): _l.call_deferred()
func _l():
	var n = load("res://labor.tscn").instantiate(); root.add_child(n)
	while n.roboter == null or not n.roboter.is_open(): await process_frame
	lab = n.roboter
	var out := {}
	for v in ["8","6","4","3","2","k4","kp","k6","robi","q4","mover","wagen"]:
		lab.set_variante(v); lab.steu.set_leiste(true); lab.set_panel(true)
		for i in 90: await process_frame
		lab.fold_all("open")
		if not lab.fahrzeug() and v != "robi": lab.steu.aktion("koerper")
		for i in 20: await process_frame
		var o := {}
		for t in lab.TABS:
			lab.set_tab(t[0]); await process_frame; sammeln(lab.win, o)
		var z := {}
		for t in o.values(): z[t] = int(z.get(t, 0)) + 1
		out[v] = z; print(v, " ", o.size(), " ", z.size())
	var f = FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "", false)); f.close(); quit()
