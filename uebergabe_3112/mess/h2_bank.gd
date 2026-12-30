extends SceneTree
# Bank: n Roboter in eigenen Ebenen (y = 0, 60, 120 …), jeder leicht gestört.  -- hang <n> key=wert…
# art=dreh (Ebene kippt unter ihm, wie ring.gd) | wendel (Fläche verwindet sich auf 1.5 m)
const RL = preload("res://scripts/roboter_labor.gd")
var par := {}; var R := []; var a
var sp: RID
func f(k, d) -> float: return float(par.get(k, d))
func _initialize():
	a = OS.get_cmdline_user_args()
	for x in a.slice(2): par[x.split("=")[0]] = x.split("=")[1]
	_l()
func neu(k: int, v: String) -> Dictionary:
	var w := Node3D.new(); w.position = Vector3(0, 0, 0); root.add_child(w)
	var r: Dictionary = RL.roboter_bauen(v, {}, w, null, false)
	r["welt"] = w; r["y"] = k * 60.0
	r["model"].space_rid = sp
	RL.groesse_setzen(r["model"], r["bew"], r["anz"], r["ki"], f("g", 1))
	return r
func stell(r, pose: String, o: Vector3, yaw := 0.0):
	r["model"].build(Transform3D(Basis(Vector3.UP, yaw), o), {})
	r["bew"].apply(r["bew"].pose(pose)); r["model"].place(true)
	if par.has("p"):
		r["model"].set_power(true); r["bew"].set_power(true)
	for q in par:
		if q in r["bew"]: r["bew"].set(q, float(par[q]))
		var kn = r["bew"].get("segk")
		if kn != null and q in kn: kn.set(q, float(par[q]))
func schritt(r, c: Vector3):
	var dt := 1.0/120.0
	r["bew"].cmd = c; r["bew"].keys = Vector2(clampf(c.z + c.x, -1, 1), c.y)
	r["bew"].step(dt * r["model"].zeit()); r["model"].step(dt)
func platte(r, size: Vector3, pos: Vector3, fr := 0.9) -> StaticBody3D:
	var h := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = size; cs.shape = bs
	h.add_child(cs); h.collision_layer = 1; h.collision_mask = 0
	var pm := PhysicsMaterial.new(); pm.friction = fr; h.physics_material_override = pm
	h.position = pos; r["welt"].add_child(h); return h
func wendel(r, grad: float, L: float, x0: float):
	# flach, dann in 1.5 m verwunden, dann schräg; lauter feste Klötze (keine dünne Haut)
	var g := f("g", 1); var h := StaticBody3D.new(); h.collision_layer = 1; h.collision_mask = 0
	var pm := PhysicsMaterial.new(); pm.friction = 0.9; h.physics_material_override = pm; h.position.y = r["y"]; r["welt"].add_child(h)
	var P := func(x, z): return Vector3(x, -z * tan(deg_to_rad(grad * smoothstep(0, 1, (x - x0) / L))), z)
	var zell := func(xa, xb, za, zb):
		var c := CollisionShape3D.new(); var q := ConvexPolygonShape3D.new(); var pts := PackedVector3Array()
		for x in [xa, xb]:
			for z in [za, zb]: pts.append(P.call(x, z)); pts.append(P.call(x, z) - Vector3(0, 1.0 * g, 0))
		q.points = pts; c.shape = q; h.add_child(c)
	zell.call(-8.0 * g, x0, -9.0 * g, 9.0 * g); zell.call(x0 + L, x0 + L + 16.0 * g, -9.0 * g, 9.0 * g)
	for i in 10:
		for k in 72: zell.call(x0 + L * i / 10.0, x0 + L * (i + 1) / 10.0, (-9.0 + k * 0.25) * g, (-8.75 + k * 0.25) * g)
func _l():
	Engine.physics_ticks_per_second = 120; Engine.max_physics_steps_per_frame = 8
	for i in 5: await process_frame
	sp = root.find_world_3d().space
	PhysicsServer3D.space_set_param(sp, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, 24)
	RL.MODELL.raum_werte(sp, f("g", 1))
	await call(a[0])
	quit()
func hang():
	var n := int(a[1]); var g := f("g", 1); var grad := f("grad", 15); var T := f("t", 14) * sqrt(g)
	var art: String = par.get("art", "dreh"); var vor := f("vor", 1); var tn := f("kurve", 0)
	for k in n:
		var r := neu(k, par.get("v", "8")); R.append(r)
		if art == "dreh": r["h"] = platte(r, Vector3(120, 1, 120), Vector3(0, r["y"] - 0.5, 0))
		else: wendel(r, grad, 1.5 * g, 1.2 * g)
		stell(r, "ring", Vector3(k * 0.05 * g, r["y"], 0), k * 0.03)
		r["aus"] = ""; r["ml"] = 0.0
	await physics_frame
	for t in int((2.0 * sqrt(g) + T) * 120):
		await physics_frame
		for r in R:
			var tt: float = t / 120.0 / sqrt(g)
			if t == int(1.5 * sqrt(g) * 120): r["bew"].start_ring(); r["c0"] = r["model"].com()
			schritt(r, Vector3(0, vor, tn) if tt > 2.0 else Vector3.ZERO)
			if art == "dreh" and tt > 3.0 and tt < 7.02:
				if not r.has("piv"): var c = r["model"].com(); r["piv"] = Vector3(c.x, r["y"], c.z)
				var B := Basis(Vector3.BACK if par.has("rampe") else Vector3.RIGHT, deg_to_rad(grad) * minf(1.0, (tt - 3.0) / 4.0))
				r["h"].transform = Transform3D(B, r["piv"] - B * Vector3(r["piv"].x, 0.5, r["piv"].z))
			if tt > 2.0 and r["aus"] == "":
				if r["model"].latch["state"] == "locked": r["ml"] = maxf(r["ml"], absf(r["bew"].ring_state()["lean"]))
				if r["model"].latch["state"] == "locked" and absf(r["bew"].ring_lean) > 50: r["aus"] = "KIPP %.1f" % tt
				if par.has("log") and r == R[int(f("log", 0))] and t % 30 == 0:
					if r["bew"].mode == "ablauf" and r["model"].latch["state"] != "locked":
						var ob := ""; for i in 8: ob += "%.1f/%.1f/%.2f " % [r["model"].segment_xf(i).basis.y.y, r["model"].segment_xf(i).basis.z.y, r["model"].segment_xf(i).origin.y - r["y"]]
						var gl := ""; for i in 7: gl += "%.0f(%.0f)/%.0f(%.0f) " % [r["model"].servos[r["model"].servo_index("sp%d" % i)]["angle"], r["model"].targets()["sp%d" % i], r["model"].servos[r["model"].servo_index("sy%d" % i)]["angle"], r["model"].targets()["sy%d" % i]]
						print("%.2f %s %d+%.1f u%d | %s | %s" % [tt, r["bew"].seq_name, r["bew"].seq_i, r["bew"].seq_t, r["bew"]._um_seite, ob, gl]); continue
					var kn = r["bew"].get("segk"); var fw = r["bew"].ring_state()["fw"]
					print("%.2f lean %.0f gier %.0f v %.2f dr %.2f tu %.2f fang %.2f hang %s mode %s/%s phi %.0f key %.1f hi %.2f hoch %.3f" % [tt, r["bew"].ring_lean, rad_to_deg(atan2(-fw.z, fw.x)), r["bew"]._ring_v, r["bew"].drive, r["bew"].turn, r["bew"]._ring_fang, str(kn.hang_info) if kn else "", r["bew"].mode, r["bew"].seq_name, rad_to_deg(r["bew"].latch_phi()), r["bew"].keys.y, kn._hang_i, kn.hang_hoch])
	var gut := 0; var det := []
	for r in R:
		if r["aus"] == "" and (r["model"].latch["state"] == "locked" or r["bew"]._oben() > 0.8): gut += 1
		var d = r["model"].com() - r["c0"]
		det.append("%s l%.0f x%.1f z%.1f %s o%.2f %s a%d" % [r["aus"] if r["aus"] else "ok", r["ml"], d.x / g, d.z / g, r["model"].latch["state"], r["bew"]._oben(), r["bew"].mode, r["bew"].segk.aufgeklappt])
	print("HANG %s steht %d/%d gekippt %d | %s" % [str(par), gut, n, R.filter(func(r): return r["ml"] >= 29.5).size(), "; ".join(det)])
func ueber():
	# ueber <n> art=graben|mauer mass=0.2,0.3 dick=0.15 p=1 : n gestörte Läufe je Mass, alle nebeneinander
	var n := int(a[1]); var g := f("g", 1); var art: String = par.get("art", "graben"); var k := 0
	for ms in str(par.get("mass", "0.2")).split(","):
		for j in n:
			var r := neu(k, par.get("v", "8")); R.append(r); k += 1
			var y: float = r["y"]; var mm := float(ms) * g; var x0 := 0.9 * g
			r["mass"] = ms
			if art == "graben":
				platte(r, Vector3(10*g, g, 6*g), Vector3(x0 - 5*g, y - g/2, 0), 1.0); platte(r, Vector3(10*g, g, 6*g), Vector3(x0 + mm + 5*g, y - g/2, 0), 1.0)
			else:
				platte(r, Vector3(20*g, g, 6*g), Vector3(0, y - g/2, 0), 1.0); var D := f("dick", 0.15) * g
				platte(r, Vector3(D, mm, 6*g), Vector3(x0 + D/2, y + mm/2, 0), 1.0)
			stell(r, "gerade", Vector3((0.35 + j * 0.037) * g, y, 0), (j - (n - 1) / 2.0) * f("gier", 0.03))
			r["aus"] = ""
	var T := f("t", 40) * sqrt(g)
	for t in int((1.0 * sqrt(g) + T) * 120):
		await physics_frame
		var offen := 0
		for r in R:
			var kn = r["bew"].segk
			if t == int(sqrt(g) * 120):
				if not kn.machen(): r["aus"] = "NICHT " + str(kn.sehen())
			schritt(r, Vector3.ZERO)
			if t > sqrt(g) * 120 and r["aus"] == "":
				offen += 1
				if kn.stand != "laeuft":
					r["aus"] = ("ok" if kn.stand == "fertig" and r["bew"]._oben() > 0.8 else "MISS " + kn.grund) + " %.0fs x%.2f o%.1f" % [t / 120.0 / sqrt(g), kn.info["x"] - kn._hind["x0"], r["bew"]._oben()]
				elif par.has("log") and r == R[int(f("log", 0))] and t % 120 == 0:
					var xs := []; var li: float = 0.0
					for i in 8: xs.append("%.2f/%.2f" % [(r["bew"].m.segment_xf(i).origin - kn._o).dot(kn._fx) - kn._hind["x0"], r["bew"].m.segment_xf(i).origin.y * 1.0 - r["y"] / g])
					var bs := ""
					for q in kn._bein: bs += str(kn._bein[q]["art"])[1] 
					var ue: Array = r["model"].overloaded()
					print("%.1f s%.2f ist%.2f st%d f%.0f o%.2f %s %s %s" % [t / 120.0, kn.info.get("s", 0), kn.info.get("ist", 0), kn.info.get("steht", 0), kn.info.get("fehl", 0), r["bew"]._oben(), " ".join(xs), bs, str(ue).left(60)])
		if t > sqrt(g) * 120 and offen == 0: break
	var je := {}
	for r in R:
		if not je.has(r["mass"]): je[r["mass"]] = []
		je[r["mass"]].append(r["aus"] if r["aus"] else "ZEIT " + str(r["bew"].segk.info))
	for q in je: print("UEBER %s %s %d/%d | %s" % [str(par), q, je[q].filter(func(z): return z.begins_with("ok")).size(), n, "; ".join(je[q])])
