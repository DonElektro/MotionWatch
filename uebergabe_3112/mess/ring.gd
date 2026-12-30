extends SceneTree
# -- fall,fall… läufe key=wert…   Fälle: gerade kurve stoss h8 h12 h15
var main; var lab; var a; var par := {}
func _initialize():
	a = OS.get_cmdline_user_args()
	for x in a.slice(2): par[x.split("=")[0]] = x.split("=")[1]
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main
	_l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = load("res://scripts/roboter_labor.gd").new(); lab.main = main; lab.mehr = main.mehr; root.add_child(lab)
	lab.open(); lab.set_variante(par.get("v","8")); await warte(0.3)
	if par.has("g"): lab.set_groesse(float(par["g"]))
	if par.has("p"): lab.set_power(true)
	for k in par:
		if k in lab.bew: lab.bew.set(k, float(par[k]))
	var hang := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(60,1,60); cs.shape = bs
	hang.add_child(cs); hang.collision_layer = 1; hang.collision_mask = 0; var pm := PhysicsMaterial.new(); pm.friction = 0.9; hang.physics_material_override = pm
	lab.world.add_child(hang)
	for f in a[0].split(","):
		var gut := 0; var det := []
		for lauf in int(a[1]):
			lab.stop_all(); lab.bew._latch_ft = {}
			var w := 0.0
			if f.begins_with("h"): w = float(f.substr(1))
			var wz := w; w = 0.0; hang.transform = Transform3D(Basis(), Vector3(0, 200, 0))
			var o := Vector3(-8 + lauf*0.05, 200 + 0.5/cos(deg_to_rad(w)) + 0.02, 0)
			lab.model.root_xf = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(w)*0.0), o)
			lab.apply_pose("ring", true)
			await warte(1.5)
			lab.bew.start_ring()
			await warte(0.5)
			var c0 = lab.model.com(); var maxl := 0.0; var t := 0; var N := int(float(par.get("t","12"))*120)
			lab.manual = Vector3(0, 1, 1.0 if f == "kurve" else 0.0)
			while t < N:
				await physics_frame; t += 1
				if wz > 0.0 and t > 120 and t <= 600:
					var B := Basis(Vector3.RIGHT, deg_to_rad(wz)*(t-120)/480.0)
					var pt: Vector3 = lab.model.com(); var piv := Vector3(pt.x, 200.5, pt.z)
					if t == 121: par["_piv"] = piv
					piv = par["_piv"]
					hang.transform = Transform3D(B, piv - B*(piv - Vector3(0,200,0)))
				if f == "stoss" and t == 600:
					for b in lab.model.bodies: b["rb"].linear_velocity += Vector3(0,0,0.25)*sqrt(lab.model.g)
				maxl = maxf(maxl, absf(lab.bew.ring_lean))
				if absf(lab.bew.ring_lean) > 55 or lab.model.latch["state"] != "locked": break
			var d = lab.model.com() - c0
			var ok: bool = t >= N
			if ok: gut += 1
			det.append("%s t%.0f lean%.0f x%.2f z%.2f" % ["ok" if ok else "KIPP", t/120.0, maxl, d.x, d.z])
			lab.manual = Vector3.ZERO
		print("RING %s %d/%s %s | %s" % [f, gut, a[1], str(par), "; ".join(det)])
	quit()
