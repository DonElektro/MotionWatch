extends SceneTree
# -- läufe g [neu]
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = load("res://scripts/roboter_labor.gd").new(); lab.main = main; lab.mehr = main.mehr; root.add_child(lab)
	lab.open(); lab.set_variante(a[2] if a.size()>2 else "8"); await warte(0.3)
	lab.set_groesse(float(a[1]))
	var g: float = lab.model.g
	for w in [0, 180, 90, -90, 150, -150]:
		for lauf in int(a[0]):
			lab.stop_all()
			lab.bew.mode = ""
			lab.model.root_xf = Transform3D(Basis(), Vector3(-1.0*g+lauf*0.03, 0, 0))
			lab.apply_pose("eingeklappt", true)
			var c = lab.model.com()
			var R := Basis(Vector3.RIGHT, deg_to_rad(w))
			for b in lab.model.bodies:
				var rb: RigidBody3D = b["rb"]
				var x := rb.global_transform
				x = Transform3D(R*x.basis, c + R*(x.origin-c) + Vector3(0, 0.12*g, 0))
				rb.global_transform = x; PhysicsServer3D.body_set_state(rb.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, x)
				rb.linear_velocity = Vector3.ZERO; rb.angular_velocity = Vector3.ZERO
			await warte(2.0*sqrt(g))
			var o0 = lab.bew._oben()
			lab.start_ablauf("aufstehen")
			var t := 0; var tr := []
			while lab.bew.mode == "ablauf" and t < 120*20*sqrt(g):
				await physics_frame; t += 1
				if t % 60 == 0: tr.append("%.1f" % lab.bew._oben())
			await warte(1.0)
			print("AUF w%d oben0 %.2f -> %.2f y %.3f in %.1f s %s" % [w, o0, lab.bew._oben(), lab.model.com().y/g, t/120.0, " ".join(tr)])
	quit()
