extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi steht nach einem Sturz selbst auf» (freigegeben, Nr. robi-1), ohne Bild und ohne das Labor, echte Physik.
##   · 8 Stürze durch einen Stoss (80–120 N·s; vorne, hinten, links, rechts; im Stand und im Gehen) und 4 mal abgelegt (Bauch,
##     Rücken, beide Seiten). Fällt er vom Stoss nicht um, kommt 3 s später ein stärkerer.
##   · Ziel: innert 25 s nach dem Sturz steht er und danach 5 s sicher (mit dem Gleichgewicht von roboter_robi_bewegung.gd),
##     mindestens 7 von 8 Stürzen und 3 von 4 Ablagen
##   · am Hang von 15° (Kopf oben, unten, quer) mindestens 3 von 4 innert 45 s
##   · an Kanten auf dem Gelände des Labors (roboter_gelaende.gd; Stufe 6 und 10 cm, Rampe mit ihrer bis 37 cm hohen Wand), ungünstig
##     hingelegt: mindestens 7 von 8 innert 70 s
##   · Gegenprobe «keine Kraft von aussen»: in der Luft fällt sein Schwerpunkt genau mit der Schwerkraft, während er sich bewegt
##   · Gegenprobe «der Antrieb macht es»: ohne Drehmoment bleibt er liegen
## Die Roboter stossen nicht aneinander, darum laufen alle Fälle gleichzeitig nebeneinander.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_aufstehen_test.gd"
##   Zusatz «-- zufall=24 saat=3 neigung=5 reibung=0.7»: so viele zufällige Stürze statt der festen, auf Wunsch am Hang (°) und
##   auf glatterem Boden (nur zum Messen)
## Ende: «RoboterRobiAuf-Test OK» oder «SCRIPT ERROR: RoboterRobiAuf-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const A = preload("res://scripts/roboter_robi_aufstehen.gd")
const BODEN = preload("res://scripts/roboter_gelaende.gd")
const ZEIT := 25.0
const SICHER := 5.0
# [Name, Stoss N·s (vor, seitwärts), Tempo (vor, drehen, seitwärts)]
const STUERZE := [["Stoss von hinten", Vector2(100, 0), Vector3.ZERO], ["Stoss von vorne", Vector2(-100, 0), Vector3.ZERO],
		["Stoss von links", Vector2(0, 110), Vector3.ZERO], ["Stoss von rechts", Vector2(0, -110), Vector3.ZERO],
		["im Gehen von hinten", Vector2(110, 0), Vector3(0.4, 0, 0)], ["im Gehen von vorne", Vector2(-90, 0), Vector3(0.4, 0, 0)],
		["im Gehen von links", Vector2(0, 120), Vector3(0.4, 0, 0)], ["im Gehen schräg", Vector2(-70, -90), Vector3(0.3, 0, 0)]]
# [Name, Drehung um quer (Z), um längs (X)]
# am Hang von 15° auf dem Bauch: [Name, Richtung des Kopfes (° nach links, 0 = hangaufwärts)]
const HANG := 15.0
const AM_HANG := [["Hang, Kopf oben", 0.0], ["Hang, Kopf unten", 180.0], ["Hang, quer links", 90.0], ["Hang, quer rechts", -90.0]]
const ZEIT_HANG := 45.0
# an Kanten: [Name, Prüfstrecke, Ort des Beckens ab Anfang der Strecke (längs, hoch, quer), Lage (Drehung wie ABLAGEN), Kopf zu (° nach links, 0 = +X)]
const GELAENDE_Z := 120.0
const ZEIT_KANTE := 70.0
const AN_KANTE := [["Stufe 6 cm, Kopf oben", "stufe", Vector3(-0.2, 0.07, 0.1), -88.0, 0.0, 0.0], ["Stufe 6 cm, Kante längs", "stufe", Vector3(0.05, 0.07, 0), -88.0, 0.0, 90.0],
		["Stufe 10 cm, Kopf oben", "stufe_hoch", Vector3(-0.3, 0.11, 0), -88.0, 0.0, 10.0], ["Stufe 10 cm, Kopf unten", "stufe_hoch", Vector3(0.2, 0.11, 0.2), -88.0, 0.0, 180.0],
		["Stufe 10 cm, Rücken", "stufe_hoch", Vector3(-0.1, 0.11, -0.2), 85.0, 0.0, 60.0], ["Rampe, Kopf unten", "rampe", Vector3(0.9, 0.38, 0), -88.0, 0.0, 170.0],
		["Rampe, Seite an der Wand", "rampe", Vector3(1.9, 0.01, 1.15), 0.0, 88.0, 90.0], ["Rampe, quer über die Kante", "rampe", Vector3(2.0, 0.39, 0.6), -88.0, 0.0, 90.0]]
const ABLAGEN := [["auf dem Bauch", -88.0, 0.0], ["auf dem Rücken", 85.0, 0.0], ["auf der rechten Seite", 0.0, 88.0], ["auf der linken Seite", 0.0, -88.0]]
var faelle := []
var luft := {}
var lahm := {}
var T := 0.0
var errs := []
var bereit := false
var zufall := 0


func _initialize() -> void:
	var par := {}
	for a in OS.get_cmdline_user_args():
		var q := a.split("=")
		if q.size() == 2:
			par[q[0]] = q[1]
	zufall = int(par.get("zufall", "0"))
	seed(int(par.get("saat", "1")))
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(400, 1, 400)
	cs.shape = bx
	cs.position.y = -0.5
	sb.add_child(cs)
	sb.rotation.z = deg_to_rad(float(par.get("neigung", "0")))
	if par.has("reibung"):
		sb.physics_material_override = PhysicsMaterial.new()
		sb.physics_material_override.friction = float(par["reibung"])
	root.add_child(sb)


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _robi(z: float, xf := Basis(), y := 0.0, winkel := {}, x := 0.0) -> Dictionary:
	var m = M.new()
	root.add_child(m)
	m.space_rid = root.get_world_3d().space
	m.build(Transform3D(xf, Vector3(x, y, z)), winkel)
	return {"m": m, "b": B.new(m), "a": A.new(m), "art": "geht", "t": 0.0, "stoss": 1.0, "ab": 2.0, "ok": false, "dauer": 0.0, "steht_seit": 0.0, "fallzeit": 0.0}


func _aufbau() -> void:
	var li := STUERZE.duplicate()
	if zufall > 0:
		li = []
		for k in range(zufall):
			var w := randf() * TAU
			li.append(["Zufall %.0f°" % rad_to_deg(w), Vector2(cos(w), sin(w)) * randf_range(80, 120), Vector3(randf_range(-0.2, 0.4), 0, 0) if k % 2 == 1 else Vector3.ZERO])
	var z := 0.0
	for l in li:
		var f := _robi(z)
		f["b"].stell_auf()
		f.merge({"name": l[0], "n": l[1], "v": l[2], "gruppe": "sturz"})
		if zufall > 0:
			f["ab"] = randf_range(2.0, 4.0)
		faelle.append(f)
		z += 5.0
	for l in ([] if zufall > 0 else ABLAGEN):
		var f := _robi(z, Basis(Vector3.RIGHT, deg_to_rad(l[2])) * Basis(Vector3.BACK, deg_to_rad(l[1])))
		f.merge({"name": l[0], "n": Vector2.ZERO, "v": Vector3.ZERO, "gruppe": "ablage", "art": "auf"}, true)
		f["a"].start()
		faelle.append(f)
		z += 5.0
	if zufall == 0:
		var sb := StaticBody3D.new()                            # eigene schiefe Platte, die Oberfläche geht bei x = 0 durch y = 0
		sb.collision_layer = M.LAYER_GELAENDE
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(30, 1, 30)
		cs.shape = bx
		cs.position.y = -0.5
		sb.add_child(cs)
		sb.position = Vector3(0, 20, -60)
		sb.rotation.z = deg_to_rad(HANG)
		root.add_child(sb)
		for k in range(AM_HANG.size()):
			var f := _robi(-66.0 + 4.0 * k, Basis(Vector3.BACK, deg_to_rad(HANG)) * Basis(Vector3.UP, deg_to_rad(AM_HANG[k][1])) * Basis(Vector3.BACK, deg_to_rad(-88)), 20.0)
			f.merge({"name": AM_HANG[k][0], "n": Vector2.ZERO, "v": Vector3.ZERO, "gruppe": "hang", "art": "auf"}, true)
			f["a"].start()
			faelle.append(f)
		var w := Node3D.new()
		w.position.z = GELAENDE_Z
		root.add_child(w)
		BODEN.build(w)
		for l in AN_KANTE:
			var o: Vector3 = l[2]
			var f := _robi(GELAENDE_Z + float(BODEN.SPUREN[l[1]]) + o.z, Basis(Vector3.UP, deg_to_rad(l[5])) * Basis(Vector3.RIGHT, deg_to_rad(l[4])) * Basis(Vector3.BACK, deg_to_rad(l[3])),
					o.y, {}, BODEN.lane_x(l[1]) + o.x)
			f.merge({"name": l[0], "n": Vector2.ZERO, "v": Vector3.ZERO, "gruppe": "kante", "art": "auf"}, true)
			f["a"].start()
			faelle.append(f)
	luft = _robi(z, Basis(Vector3.BACK, deg_to_rad(80)), 3.0)
	luft["a"].start()
	luft["c0"] = null
	lahm = _robi(z + 5.0, Basis(Vector3.BACK, deg_to_rad(-88)))
	lahm["a"].start()
	for k in ["moment_huefte", "moment_knie", "moment_fuss", "moment_taille", "moment_arm", "moment_kopf"]:
		lahm["m"].p[k] = 0.001


func _physics_process(dt: float) -> bool:
	if not bereit:
		bereit = true
		_aufbau()
		return false
	T += dt
	var offen := false
	for f in faelle:
		if f["art"] == "fertig":
			continue
		offen = true
		_fall(f, dt)
	_luft(dt)
	if T < 12.0:
		lahm["a"].step(dt)
		lahm["m"].step(dt)
	if offen or T < 12.0:
		return false
	_auswertung()
	return true


func _fall(f: Dictionary, dt: float) -> void:
	var m = f["m"]
	var b = f["b"]
	var a = f["a"]
	f["t"] += dt
	match f["art"]:
		"geht":
			b.gehen = f["v"] != Vector3.ZERO and f["t"] > 0.5
			b.soll_v = f["v"] * clampf(f["t"] - 0.5, 0.0, 1.0) if b.gehen else Vector3.ZERO
			if f["t"] > f["ab"] and f["t"] <= f["ab"] + 0.1:
				var H := Basis(Vector3.UP, b.yaw)
				m.bodies[m.rumpf]["rb"].apply_central_force(H * Vector3(f["n"].x, 0, f["n"].y) * f["stoss"] / 0.1)
			elif f["t"] > f["ab"] + 3.0:
				f["ab"] = f["t"]
				f["stoss"] *= 1.25
			b.step(dt)
			if b.umgefallen:
				f["art"] = "auf"
				f["t"] = 0.0
				a.start()
		"auf":
			a.step(dt)
			if a.fertig:
				f["dauer"] = f["t"]
				a.uebergib(b)
				f["art"] = "steht"
				f["t"] = 0.0
			elif a.gescheitert or f["t"] > (ZEIT_KANTE if f["gruppe"] == "kante" else 60.0):
				f["dauer"] = f["t"]
				f["art"] = "fertig"
		"steht":
			b.step(dt)
			if b.umgefallen or f["t"] > SICHER:
				f["ok"] = not b.umgefallen
				f["art"] = "fertig"
	m.step(dt)
	if f["art"] == "fertig":
		for k in m.bodies:
			k["rb"].freeze = true


func _luft(dt: float) -> void:
	"""in the air: the centre of mass must fall exactly like a stone while he moves"""
	if T > 0.6:
		return
	luft["a"].step(dt)
	luft["m"].step(dt)
	if T > 0.1 and luft["c0"] == null:
		luft["c0"] = luft["m"].com_tempo()
		luft["t0"] = T
	if T > 0.1 and T < 0.55:
		luft["dv"] = luft["m"].com_tempo() - luft["c0"]
		luft["dt"] = T - luft["t0"]
		luft["dreh"] = maxf(float(luft.get("dreh", 0.0)), absf(luft["m"].servos[luft["m"].si_von["knl"]]["angle"]))


func _auswertung() -> void:
	var gut := {"sturz": 0, "ablage": 0, "hang": 0, "kante": 0}
	var alle := {"sturz": 0, "ablage": 0, "hang": 0, "kante": 0}
	for f in faelle:
		var ok: bool = f["ok"] and f["dauer"] <= float({"hang": ZEIT_HANG, "kante": ZEIT_KANTE}.get(f["gruppe"], ZEIT))
		gut[f["gruppe"]] += int(ok)
		alle[f["gruppe"]] += 1
		print("  %s %-27s %5.1f s  Stoss ×%.2f  %s%s" % ["steht  " if ok else "NICHT  ", f["name"], f["dauer"], f["stoss"], " · ".join(f["a"].meldungen),
				"" if f["ok"] or not f["a"].fertig else " · danach umgefallen"])
	if zufall > 0:
		print("Zufall: %d von %d" % [gut["sturz"], alle["sturz"]])
	else:
		check("nach einem Stoss steht er wieder auf", gut["sturz"] >= 7, "%d von %d innert %.0f s, danach %.0f s sicher" % [gut["sturz"], alle["sturz"], ZEIT, SICHER])
		check("abgelegt steht er auf", gut["ablage"] >= 3, "%d von %d" % [gut["ablage"], alle["ablage"]])
		check("am Hang von %.0f° steht er auf" % HANG, gut["hang"] >= 3, "%d von %d innert %.0f s" % [gut["hang"], alle["hang"], ZEIT_HANG])
		check("an Stufe und Rampe steht er auf", gut["kante"] >= AN_KANTE.size() - 1, "%d von %d innert %.0f s" % [gut["kante"], alle["kante"], ZEIT_KANTE])
	var g: Vector3 = luft["dv"] / float(luft["dt"])
	check("Gegenprobe: in der Luft nur Schwerkraft", (g - Vector3(0, -9.81, 0)).length() < 0.1 and luft["dreh"] > 10.0,
			"Beschleunigung %.3f / %.3f / %.3f m/s², Knie bewegt sich bis %.0f°" % [g.x, g.y, g.z, luft["dreh"]])
	var q := FileAccess.get_file_as_string("res://scripts/roboter_robi_aufstehen.gd")
	check("Gegenprobe: gibt keinem Körper Kraft oder Tempo", q != "" and not q.contains("apply_") and not q.contains("velocity =") and not q.contains("transform ="), "Quelltext")
	check("Gegenprobe: ohne Antrieb bleibt er liegen", not lahm["a"].fertig and lahm["m"].com().y < 0.4, "Schwerpunkt %.2f m" % lahm["m"].com().y)
	print("RoboterRobiAuf-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobiAuf-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
