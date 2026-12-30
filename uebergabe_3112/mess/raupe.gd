extends SceneTree
# -- gang  dann Sätze key=wert,key=wert …
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = load("res://scripts/roboter_labor.gd").new(); lab.main = main; lab.mehr = main.mehr; root.add_child(lab)
	lab.open(); await warte(0.3)
	for satz in a.slice(1):
		var g := 1.0
		for x in satz.split(","):
			var k = x.split("=")
			if k[0] == "g": lab.set_groesse(float(k[1]))
			elif k[0] == "v": lab.set_variante(k[1])
			elif k[0] == "p": lab.set_power(k[1] == "1")
			elif k[0] in lab.bew: lab.bew.set(k[0], float(k[1]))
		lab.stop_all(); lab.model.root_xf = lab.starts["start"]; lab.apply_pose("gerade" if not lab.klassisch() else "stehen", true); await warte(1.0)
		var x0 = lab.model.com()
		lab.start_gang(a[0]); lab.manual = Vector3(0,1,0)
		await warte(8.0)
		var x1 = lab.model.com()
		print("RAUPE %s %s: %.1f cm/s quer %.2f up %.2f T-Phase" % [a[0], satz, (x1.x-x0.x)/8.0*100.0, x1.z-x0.z, lab.model.segment_xf(0).basis.y.y])
	quit()
