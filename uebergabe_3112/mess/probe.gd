extends SceneTree
# -- variante groesse power [sekunden]
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args()
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main
	_l()
func warte(s):
	for i in int(s*120): await physics_frame
func lage() -> String:
	var u = lab.model.segment_xf(0).basis.y.y
	return "up %.2f y %.3f" % [u, lab.model.com().y]
func _l():
	for i in 20: await process_frame
	main.mehr.roboter_open() if main.get("mehr") != null and main.mehr.has_method("roboter_open") else null
	lab = main.get("robo_lab")
	for n in root.find_children("*","",true,false):
		if n.get_script() != null and str(n.get_script().resource_path).ends_with("roboter_labor.gd"): lab = n
	if lab == null:
		lab = load("res://scripts/roboter_labor.gd").new(); lab.main = main; lab.mehr = main.mehr; root.add_child(lab)
	if not lab.is_open(): lab.open()
	for v in a[0].split(","):
		lab.set_variante(v)
		await warte(0.5)
		for gs in a[1].split(","):
			for pw in a[2].split(","):
				lab.set_groesse(float(gs)); lab.set_power(pw == "1")
				await warte(2.0)
				var s0 = lab.model.com()
				var l0 = lage()
				if lab.fahrzeug(): lab.manual = Vector3(0,1,0)
				else:
					lab.bew.start_gang("auto"); lab.manual = Vector3(0,1,0)
				var T = float(a[3])
				var vm = 0.0; var um = 1.0; var last = 0.0
				for i in int(T*120):
					await physics_frame
					vm = maxf(vm, lab.model.max_speed()); um = minf(um, lab.model.segment_xf(0).basis.y.y)
				var d = lab.model.com() - s0
				print("PROBE %s g%s p%s masse %.2f stand %s weg %.2f m (%.3f m/s) quer %.2f minup %.2f vmax %.1f ende %s" % [v,gs,pw,lab.model.masse_echt(),l0,d.x,d.x/T,d.z,um,vm,lage()])
				lab.stop_all()
	quit()
