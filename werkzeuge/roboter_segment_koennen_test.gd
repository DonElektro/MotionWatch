extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor: Können des 8-Segmenters» (Nr. sim-68, 30.12.2026), ohne Bild. Je Fall mehrere leicht gestörte Roboter nebeneinander,
## der schlechteste zählt (Querhang: höchstens einer darf am Schluss noch liegen, gekippt sein darf keiner). Geprüft:
##   · Graben 30 cm ohne, 40 cm mit Power-Mode · Mauer 25 cm ohne, 30 cm mit Power-Mode (15 und 5 cm dick), Absatz 30 cm, 2 × so gross
##   · Querhang 15°: der Ring klappt auf, bevor er kippt, und steht danach auf den Beinen; in der Ebene greift nichts ein
##   · im echten Labor: was er kann (Schnittstelle für Auto-Power), W bricht nicht ab, Stopp bricht ab, zu grosser Graben = nein
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_segment_koennen_test.gd"
## Ende: «RoboterSegmentKoennen-Test OK» oder «SCRIPT ERROR: RoboterSegmentKoennen-Test: …» (Exit-Code 0 / 1).

const RL = preload("res://scripts/roboter_labor.gd")
const DT := 1.0 / 120.0

var errs := []
var sp: RID
var ebene := 0


func _initialize() -> void:
	_lauf()


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func kasten(w: Node3D, von: Vector3, bis: Vector3) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = 1
	b.collision_mask = 0
	var pm := PhysicsMaterial.new()
	pm.friction = 0.9
	b.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = bis - von
	cs.shape = bs
	b.position = (von + bis) * 0.5
	b.add_child(cs)
	w.add_child(b)


func verwunden(w: Node3D, y: float, grad: float) -> void:
	"""flat, then twisted over 1.5 m into a cross slope, then the slope (solid blocks)"""
	var b := StaticBody3D.new()
	b.collision_layer = 1
	b.collision_mask = 0
	b.position.y = y
	var pm := PhysicsMaterial.new()
	pm.friction = 0.9
	b.physics_material_override = pm
	w.add_child(b)
	var zelle := func(xa: float, xb: float, za: float, zb: float) -> void:
		var pts := PackedVector3Array()
		for x in [xa, xb]:
			for z in [za, zb]:
				var h: float = -z * tan(deg_to_rad(grad * smoothstep(1.2, 2.7, x)))
				pts.append(Vector3(x, h, z))
				pts.append(Vector3(x, h - 1.0, z))
		var q := ConvexPolygonShape3D.new()
		q.points = pts
		var cs := CollisionShape3D.new()
		cs.shape = q
		b.add_child(cs)
	zelle.call(-8.0, 1.2, -8.0, 8.0)
	zelle.call(2.7, 18.0, -8.0, 8.0)
	for i in 10:
		for k in 64:
			zelle.call(1.2 + 0.15 * i, 1.35 + 0.15 * i, -8.0 + 0.25 * k, -7.75 + 0.25 * k)


func neu(g: float, power: bool, pose: String, x: float, gier: float) -> Dictionary:
	var w := Node3D.new()
	root.add_child(w)
	var r: Dictionary = RL.roboter_bauen("8", {}, w, null, false)
	r["welt"] = w
	r["y"] = 60.0 * (ebene % 30)
	ebene += 1
	r["model"].space_rid = sp
	RL.groesse_setzen(r["model"], r["bew"], r["anz"], r["ki"], g)
	r["model"].build(Transform3D(Basis(Vector3.UP, gier), Vector3(x * g, r["y"], 0)), {})
	r["bew"].apply(r["bew"].pose(pose))
	r["model"].place(true)
	r["model"].set_power(power)
	r["bew"].set_power(power)
	return r


func schritt(r: Dictionary, vor: float) -> void:
	r["bew"].cmd = Vector3(0, vor, 0)
	r["bew"].keys = Vector2(0, vor)
	r["bew"].step(DT * r["model"].zeit())
	r["model"].step(DT)


func weg(R: Array) -> void:
	for r in R:
		(r["welt"] as Node).queue_free()


func hinueber(faelle: Array) -> void:
	"""[[Name, art, Mass, Dicke, Grösse, Power], …], alle zusammen, je 3 Roboter"""
	var R := []
	RL.MODELL.raum_werte(sp, float(faelle[0][4]))
	for f in faelle:
		for k in 3:
			var g: float = f[4]
			var r := neu(g, f[5], "gerade", 0.50 + 0.05 * k, 0.04 * (k - 1))
			var y: float = r["y"]
			var x: float = 0.9 * g
			if f[1] == "graben":
				kasten(r["welt"], Vector3(-6.0 * g, y - 1.0, -3.0 * g), Vector3(x, y, 3.0 * g))
				kasten(r["welt"], Vector3(x + float(f[2]) * g, y - 1.0, -3.0 * g), Vector3(8.0 * g, y, 3.0 * g))
			else:
				kasten(r["welt"], Vector3(-6.0 * g, y - 1.0, -3.0 * g), Vector3(12.0 * g, y, 3.0 * g))
				kasten(r["welt"], Vector3(x, y, -3.0 * g), Vector3(x + float(f[3]) * g, y + float(f[2]) * g, 3.0 * g))
			r["fall"] = f[0]
			r["g"] = g
			R.append(r)
	var s: float = sqrt(float(faelle[0][4]))
	for t in int(55.0 * s * 120.0):
		await physics_frame
		var offen := 0
		for r in R:
			if t == int(s * 120.0):
				r["los"] = r["bew"].segk.machen()
			schritt(r, 1.0)
			if t <= int(s * 120.0) or r["bew"].segk.laeuft():
				offen += 1
		if offen == 0:
			break
	for f in faelle:
		var gut := 0
		var det := []
		for r in R:
			if r["fall"] == f[0]:
				var k = r["bew"].segk
				gut += int(bool(r["los"]) and k.stand == "fertig" and r["bew"]._oben() > 0.9)
				det.append("%s%s oben %.2f" % [k.stand, " " + k.grund if k.grund != "" else "", r["bew"]._oben()])
		ok(f[0], gut == 3, ", ".join(det))
	weg(R)
	await process_frame


func querhang() -> void:
	RL.MODELL.raum_werte(sp, 1.0)
	var R := []
	for k in 6:
		var r := neu(1.0, false, "ring", 0.05 * k, 0.03 * k)
		if k < 5:
			verwunden(r["welt"], r["y"], 15.0)
		else:
			kasten(r["welt"], Vector3(-8, r["y"] - 1.0, -8), Vector3(18, r["y"], 8))       # flat: nothing may happen
		r["schief"] = 0.0
		R.append(r)
	for t in 38 * 120:
		await physics_frame
		for r in R:
			if t == 180:
				r["bew"].start_ring()
				r["x"] = r["model"].com().x
			schritt(r, 1.0 if t > 240 else 0.0)
			if t > 240 and r["model"].latch["state"] == "locked":
				r["schief"] = maxf(r["schief"], absf(r["bew"].ring_state()["lean"]))
	var schief := R.slice(0, 5).map(func(r): return roundf(r["schief"]))
	ok("Querhang 15°: kein Ring kippt", schief.max() < 30.0, "Neigung höchstens %s°" % str(schief))
	var steht := R.slice(0, 5).filter(func(r): return r["bew"].segk.aufgeklappt == 1 and r["bew"]._oben() > 0.85)
	ok("Querhang 15°: aufgeklappt, steht auf den Beinen", steht.size() >= 4, "%d von 5" % steht.size())
	var e: Dictionary = R[5]
	ok("Ebene: rollt weiter, nichts greift ein", e["bew"].segk.aufgeklappt == 0 and e["bew"].segk.hang_k == 0.0 and e["model"].latch["state"] == "locked" and e["model"].com().x - e["x"] > 1.0,
			"%.1f m" % (e["model"].com().x - e["x"]))
	weg(R)
	await process_frame


func labor() -> void:
	print("== im Labor")
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	var main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	for i in 30:
		await process_frame
	var lab = main.roboter
	lab.open()
	lab.set_variante("8")
	for i in 60:
		await physics_frame
	var kn: Dictionary = lab.bew.koennen()
	ok("8: Schnittstelle nennt Klettern und Graben", kn.get("klettert", 0.0) >= 0.3 and kn.get("weit", 0.0) >= 0.4, str(kn))
	ok("freie Bahn: nichts zu tun", not lab.bew.koennen_start("klettert", {}) and not lab.bew.koennen_laeuft())
	lab.model.root_xf = lab.starts["luecke_breit"]
	lab.apply_pose("gerade", true)
	for i in 120:
		await physics_frame
	var h: Dictionary = lab.bew.segk.sehen()
	ok("sieht die Lücke 30 cm", h["art"] == "graben" and absf(float(h["breite"]) - 0.30) < 0.03, str(h.get("breite")))
	ok("beginnt", lab.bew.koennen_start("weit", {}))
	lab.start_gang("auto")
	ok("W oder Gangart: er macht zuerst fertig", lab.bew.koennen_laeuft())
	for i in 60:
		await physics_frame
	lab.stop_all()
	ok("Stopp bricht ab", not lab.bew.koennen_laeuft() and lab.bew.mode == "")
	lab.apply_pose("gerade", true)
	for i in 120:
		await physics_frame
	lab.bew.koennen_start("weit", {})
	for i in 50 * 120:
		await physics_frame
		if not lab.bew.koennen_laeuft():
			break
	ok("Lücke 30 cm im Labor: drüben", lab.bew.segk.stand == "fertig" and lab.model.segment_xf(7).origin.x > 3.3, "%s, letztes Segment x %.2f" % [lab.bew.segk.stand, lab.model.segment_xf(7).origin.x])
	for v in ["2", "k4"]:
		lab.set_variante(v)
		for i in 30:
			await physics_frame
		ok(v + ": kann das nicht", lab.bew.koennen().is_empty())
	lab.set_variante("8")
	for i in 30:
		await physics_frame
	lab.close()


func _lauf() -> void:
	Engine.physics_ticks_per_second = 120
	for i in 5:
		await process_frame
	sp = root.find_world_3d().space
	PhysicsServer3D.space_set_param(sp, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, RL.MODELL.LOESER)
	print("== Graben und Mauer")
	await hinueber([["Graben 30 cm ohne Power-Mode", "graben", 0.30, 0.0, 1.0, false], ["Graben 40 cm mit Power-Mode", "graben", 0.40, 0.0, 1.0, true],
			["Mauer 25 cm ohne Power-Mode", "mauer", 0.25, 0.15, 1.0, false], ["Mauer 30 cm mit Power-Mode", "mauer", 0.30, 0.15, 1.0, true],
			["dünne Mauer 30 cm mit Power-Mode", "mauer", 0.30, 0.05, 1.0, true], ["Absatz 30 cm mit Power-Mode", "mauer", 0.30, 5.0, 1.0, true]])
	await hinueber([["2 ×: Mauer 60 cm mit Power-Mode", "mauer", 0.30, 0.15, 2.0, true]])
	print("== Querhang")
	await querhang()
	await labor()
	if errs.is_empty():
		print("RoboterSegmentKoennen-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterSegmentKoennen-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
