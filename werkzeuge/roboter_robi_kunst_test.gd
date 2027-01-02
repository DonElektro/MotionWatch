extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi: Kunststücke» (Rolle vorwärts und Salto rückwärts, freigegeben, Nr. robi-3), ohne Bild, echte Physik.
##   · 10 Rollen (2 davon im Power-Mode) und 10 Saltos, jede aus einer etwas anderen Startlage (kleiner Stoss kurz vorher, anderer
##     Zeitpunkt, andere Richtung): mindestens 8 bzw. 9 kommen ohne das Aufstehen auf die Füsse und stehen danach 4 s sicher
##   · Rolle: die Hände tragen mit, er fliegt nicht, der Rumpf dreht sich einmal herum
##   · Salto: rund 0.6 m höher als im Stand, einmal herum, nur die Füsse berühren den Boden (das Schienbein darf unten kurz streifen)
##   · Gegenprobe «keine Kraft von aussen»: im Flug fällt der Schwerpunkt genau mit der Schwerkraft, und der Drall wächst nicht
##   · Gegenprobe «der Antrieb macht es»: mit schwachen Antrieben gibt es keinen Salto
##   · er beginnt nicht: ohne Power-Mode (Salto), vor einer Wand, unter einer niedrigen Decke; danach sind die Antriebe wieder wie vorher
## Die Roboter stossen nicht aneinander, darum laufen alle gleichzeitig nebeneinander.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_kunst_test.gd"
## Ende: «RoboterRobiKunst-Test OK» oder «SCRIPT ERROR: RoboterRobiKunst-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const K = preload("res://scripts/roboter_robi_kunst.gd")
const SICHER := 4.0
var faelle := []
var nein := []
var errs := []
var bereit := false
var T := 0.0
var zufall := RandomNumberGenerator.new()


func _initialize() -> void:
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	zufall.seed = 4711
	_block(Vector3(400, 1, 400), Vector3(0, -0.5, 0))
	_block(Vector3(0.2, 2, 2), Vector3(1.5, 1, 400 * 0.25))        # Wand
	_block(Vector3(3, 0.2, 3), Vector3(0, 2.3, 110))               # Decke


func _block(g: Vector3, o: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = g
	cs.shape = bx
	sb.add_child(cs)
	sb.position = o
	root.add_child(sb)


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _robi(was: String, power: bool, gier: float, ort: Vector3) -> Dictionary:
	var m = M.new()
	root.add_child(m)
	m.space_rid = root.get_world_3d().space
	m.set_power(power)
	m.build(Transform3D(Basis(Vector3.UP, gier), ort))
	var b = B.new(m)
	b.stell_auf()
	return {"m": m, "b": b, "k": K.new(m), "was": was, "art": "stand", "t": 0.0, "ab": zufall.randf_range(0.6, 0.9), "ok": false, "hand": 0.0, "frei": 0.0, "phi": 0.0,
			"fremd": "", "stoss": Vector3.RIGHT.rotated(Vector3.UP, zufall.randf() * TAU) * zufall.randf() * 12.0, "v0": null, "drall0": 0.0, "drall1": 0.0, "g": Vector3.ZERO, "h": 0.0, "probe": false}


func _aufbau() -> void:
	for i in range(20):
		faelle.append(_robi("rolle" if i < 10 else "salto", i >= 8, zufall.randf_range(-PI, PI), Vector3(0, 0, 4.0 * i)))
	var lahm := _robi("salto", true, 0.0, Vector3(0, 0, -8))
	lahm["probe"] = true
	faelle.append(lahm)
	nein = [_robi("salto", false, 0.0, Vector3(0, 0, -16)), _robi("rolle", false, 0.0, Vector3(0, 0, 100)), _robi("salto", true, 0.0, Vector3(0, 0, 110))]


func _physics_process(dt: float) -> bool:
	if not bereit:
		bereit = true
		_aufbau()
		return false
	T += dt
	var offen := false
	for f in faelle:
		if f["art"] != "fertig":
			offen = true
			_fall(f, dt)
	if T < 0.6:
		for f in nein:
			f["b"].step(dt)
			f["m"].step(dt)
	elif not nein[0].has("ja"):
		for f in nein:
			f["ja"] = f["k"].start(f["was"])
			for q in f["m"].bodies:
				q["rb"].freeze = true
	if offen and T < 60.0:
		return false
	_auswertung()
	return true


func _beruehrt(m) -> Dictionary:
	var ko := {}
	for q in m.bodies:
		if PhysicsServer3D.body_get_direct_state((q["rb"] as RigidBody3D).get_rid()).get_contact_count() > 0:
			ko[q["kind"]] = true
	return ko


func _fall(f: Dictionary, dt: float) -> void:
	var m = f["m"]
	var k = f["k"]
	f["t"] += dt
	match f["art"]:
		"stand":
			if f["t"] > 0.4 and f["t"] <= 0.5:
				m.bodies[m.rumpf]["rb"].apply_central_force(f["stoss"] / 0.1)
			f["b"].step(dt)
			if f["t"] > f["ab"]:
				if f["probe"]:
					for q in ["moment_huefte", "moment_knie", "moment_fuss"]:
						m.p[q] *= 0.3
				f["h0"] = m.com().y
				f["art"] = "kunst"
				if not k.start(f["was"]):
					f["art"] = "fertig"
		"kunst":
			k.step(dt)
			_miss(f, m, k, dt)
			if k.fertig and k.uebergib(f["b"]):
				f["art"] = "steht"
				f["t"] = 0.0
			elif not k.direkt or k.gescheitert or k.zeit > 12.0:
				f["art"] = "fertig"
		"steht":
			f["b"].step(dt)
			if f["b"].umgefallen or f["t"] > SICHER:
				f["ok"] = not f["b"].umgefallen
				f["art"] = "fertig"
	m.step(dt)
	if f["art"] == "fertig":
		f["dauer"] = k.zeit
		for q in m.bodies:
			q["rb"].freeze = true


func _miss(f: Dictionary, m, k, dt: float) -> void:
	if not k.direkt:
		return
	f["phi"] = maxf(f["phi"], absf(k.phi))
	f["h"] = maxf(f["h"], m.com().y - f["h0"])
	var ko := _beruehrt(m)
	if f["was"] == "rolle":
		if ko.has("hand") and k.phi < 170.0:
			f["hand"] += dt
		if ko.is_empty():
			f["frei"] += dt
		return
	for q in ko:
		if not q in ["fuss", "knoechel"]:
			if q == "unter":                                       # das untere Ende des Schienbeins streift beim Einfedern
				f["streift"] = f.get("streift", 0.0) + dt
			if q != "unter" or f["streift"] > 0.05:
				f["fremd"] = q
	if ko.is_empty():
		f["frei"] += dt
		if f["frei"] > 0.05 and f["v0"] == null:
			f["v0"] = m.com_tempo()
			f["frei0"] = f["frei"]
			f["drall0"] = k._drall()
		elif f["v0"] != null and k.art in ["luft", "strecken"]:
			f["g"] = (m.com_tempo() - f["v0"]) / maxf(f["frei"] - f["frei0"], 0.001)
			f["drall1"] = k._drall()


func _auswertung() -> void:
	var gut := {"rolle": 0, "salto": 0}
	var hand := 9.0
	var frei := 0.0
	var phi := 9999.0
	var h := 9.0
	var dreh := 9999.0
	var fremd := ""
	var gab := 0.0
	var gdet := Vector3.ZERO
	var dr := Vector2(9.0, 0.0)
	var antrieb := true
	for f in faelle:
		if f["probe"]:
			continue
		gut[f["was"]] += int(f["ok"])
		print("  %s %s  %.1f s, Drehung %.0f°, Höhe +%.2f m, ohne Boden %.2f s, Hände %.2f s  %s" % ["steht " if f["ok"] else "NICHT ", f["was"], f["dauer"], f["phi"], f["h"], f["frei"], f["hand"], f["k"].gemessen.get("misslungen", "")])
		antrieb = antrieb and f["m"].stoss == 1.0 and f["m"].stoss_kraft == 1.0
		if not f["ok"]:
			continue
		if f["was"] == "rolle":
			hand = minf(hand, f["hand"])
			frei = maxf(frei, f["frei"])
			phi = minf(phi, f["phi"])
		else:
			h = minf(h, f["h"])
			dreh = minf(dreh, f["phi"])
			fremd += f["fremd"]
			var a: Vector3 = f["g"] - Vector3(0, -9.81, 0)
			if a.length() >= gab:
				gab = a.length()
				gdet = f["g"]
			var q: float = f["drall1"] / f["drall0"]
			dr = Vector2(minf(dr.x, q), maxf(dr.y, q))
	check("Rolle: direkt auf die Füsse", gut["rolle"] >= 8, "%d von 10, danach %.0f s sicher" % [gut["rolle"], SICHER])
	check("Rolle: Hände auf, kein Sprung, einmal herum", hand > 0.1 and frei < 0.25 and phi > 340.0, "Hände mindestens %.2f s, ohne Boden höchstens %.2f s, Drehung ab %.0f°" % [hand, frei, phi])
	check("Salto: auf die Füsse", gut["salto"] >= 9, "%d von 10, danach %.0f s sicher" % [gut["salto"], SICHER])
	check("Salto: hoch, einmal herum, nur die Füsse am Boden", h > 0.45 and dreh > 300.0 and fremd == "", "mindestens +%.2f m, Drehung ab %.0f°%s" % [h, dreh, " berührt: " + fremd if fremd != "" else ""])
	check("Gegenprobe: im Flug nur Schwerkraft", gab < 0.15 and dr.y < 1.02 and dr.x > 0.8, "Beschleunigung %.3f / %.3f / %.3f m/s², Drall bleibt %.0f bis %.0f %%" % [gdet.x, gdet.y, gdet.z, dr.x * 100.0, dr.y * 100.0])
	var q := FileAccess.get_file_as_string("res://scripts/roboter_robi_kunst.gd")
	check("Gegenprobe: gibt keinem Körper Kraft oder Tempo", q != "" and not q.contains("apply_") and not q.contains("velocity =") and not q.contains("transform ="), "Quelltext")
	var la: Dictionary = faelle[-1]
	check("Gegenprobe: mit schwachen Antrieben kein Salto", not la["ok"] and la["phi"] < 250.0, "Drehung %.0f°, Höhe +%.2f m" % [la["phi"], la["h"]])
	var gr := nein.map(func(f): return f["k"].grund)
	check("er beginnt nicht, wenn es nicht geht", not nein[0]["ja"] and not nein[1]["ja"] and not nein[2]["ja"] and gr[0].contains("Power") and gr[1].contains("Platz") and gr[2].contains("Höhe"), " · ".join(gr))
	check("danach sind die Antriebe wie vorher", antrieb, "stoss, stoss_kraft")
	print("RoboterRobiKunst-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobiKunst-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
