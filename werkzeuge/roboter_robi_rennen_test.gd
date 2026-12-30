extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi rennt» (freigegeben, Nr. robi-3), ohne Bild und ohne das Labor, echte Physik.
##   · 30 s geradeaus mit 2.5 m/s und kleinen Störungen, Kurve links und rechts, Stösse 20 N·s zu verschiedenen Zeitpunkten,
##     Anhalten in verschiedenen Augenblicken, glatterer Boden: kein Sturz, wirkliches Tempo mindestens 95 % vom Soll, am Schluss steht er
##   · Flugphase, nachgewiesen über die Bodenkontakte: bei jedem Schritt sind beide Füsse in der Luft, im Mittel mindestens 60 ms
##     (in der Kurve fliegt er mit Absicht kürzer, TF_KURVE: mindestens 45 ms; unter 2 m/s nur gemessen)
##   · Stufe, Lücke, Rampe 15°: er bremst von selbst, bleibt auf den Beinen und sagt warum
##   · Gegenprobe «keine äussere Kraft»: im Flug ändert sich das Tempo des Schwerpunkts nur mit der Schwerkraft; ohne Antrieb fällt er um
##   · nur gemessen (rot wird es davon nicht): Hang 8° auf und ab, Grösse 2 ×
## Die Roboter stossen nicht aneinander, darum laufen alle Fälle gleichzeitig.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_rennen_test.gd"
##   Zusatz «-- saat=3»: andere Stösse und Startzeiten
## Ende: «RoboterRobiRennen-Test OK» oder «SCRIPT ERROR: RoboterRobiRennen-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_labor.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const R = preload("res://scripts/roboter_robi_rennen.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")
const FAELLE := 22
const EIN := 6.0                       # s nach dem Start zählt das Tempo
var faelle := []
var T := 0.0
var errs := []
var bereit := false
var rng := RandomNumberGenerator.new()


func _boden(at: Transform3D, reibung := 1.0, breite := 60.0) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(400, 1, breite)
	cs.shape = bx
	cs.position.y = -0.5
	sb.add_child(cs)
	sb.transform = at
	sb.physics_material_override = PhysicsMaterial.new()
	sb.physics_material_override.friction = reibung
	root.add_child(sb)


func _initialize() -> void:
	rng.seed = 3012
	for a in OS.get_cmdline_user_args():
		if a.begins_with("saat="):
			rng.seed = int(a.substr(5))
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var welt := Node3D.new()
	root.add_child(welt)
	GEL.build(welt)
	_boden(Transform3D(Basis(), Vector3(0, 0, 100)), 1.0, 100.0)
	_boden(Transform3D(Basis(), Vector3(0, 0, 200)), 0.5)
	_boden(Transform3D(Basis(Vector3.BACK, deg_to_rad(8)), Vector3(0, 0, 300)))
	_boden(Transform3D(Basis(Vector3.BACK, deg_to_rad(-8)), Vector3(0, 0, 400)))


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _fall(name: String, gruppe: String, ort: Vector3, an := {}) -> void:
	var m = M.new()
	root.add_child(m)
	m.space_rid = root.get_world_3d().space
	m.set_groesse(float(an.get("groesse", 1.0)))
	m.build(Transform3D(Basis(), ort))
	var mm = m if m.g == 1.0 else m.stellvertreter()
	var b = B.new(mm)
	b.stell_auf()
	var f := {"name": name, "gruppe": gruppe, "m": m, "b": b, "r": R.new(mm), "v": 2.5, "d": 0.0, "lauf": 15.0, "start": rng.randf_range(0.5, 1.2),
			"stoss": 0.0, "stoerung": 0.0, "t": 0.0, "seit": -1.0, "aus": 0.0, "ende": false, "ok": false, "weg": 0.0, "zeit": 0.0, "kipp": 0.0,
			"summe": 0.0, "n": 0, "luft": 0, "fluege": [], "schritte": 0, "hoch": 0.0, "v0": Vector3.ZERO, "falsch": 0.0, "ab": Vector3.ZERO, "stopp": 0.0}
	f.merge(an, true)
	faelle.append(f)


func _aufbau() -> void:
	for i in range(2):
		_fall("30 s geradeaus %d" % (i + 1), "gerade", Vector3(-100, 0, 60 + 3 * i), {"lauf": 30.0 + EIN, "stoerung": 60.0})
	for i in range(2):
		_fall("Kurve links" if i == 0 else "Kurve rechts", "kurve", Vector3(0, 0, 90 + 10 * i), {"d": [0.5, -0.5][i], "stoerung": 60.0})
	for i in range(4):
		_fall("Stoss 20 N·s, %d°" % (i * 90), "stoss", Vector3(-100, 0, 70 + 3 * i), {"stoss": 20.0, "winkel": i * TAU / 4.0, "ab": rng.randf_range(0.0, 0.33)})
	for i in range(6):
		_fall("Anhalten %d" % (i + 1), "halt", Vector3(-100, 0, 110 + 3 * i), {"lauf": 9.0 + 0.055 * i, "v": [2.5, 2.5, 2.5, 2.0, 1.5, 1.0][i]})
	for i in range(1):
		_fall("Boden mit Reibung 0.5", "glatt", Vector3(-100, 0, 190 + 5 * i), {"stoerung": 60.0})
	for k in ["stufe", "luecke_breit", "rampe"]:
		_fall("vor «%s»" % k, "sperre", Vector3(-6.0, 0, float(GEL.SPUREN[k])), {"ort": k})
	_fall("Gegenprobe ohne Antrieb", "lahm", Vector3(-100, 0, 130), {})
	_fall("Hang 8° aufwärts", "messung", Vector3(-20, -20 * tan(deg_to_rad(8)), 300), {})
	_fall("Hang 8° abwärts", "messung", Vector3(-20, 20 * tan(deg_to_rad(8)), 400), {})
	_fall("Grösse 2 ×", "messung", Vector3(-100, 0, 140), {"groesse": 2.0, "lauf": 20.0})


func _physics_process(dt: float) -> bool:
	if not bereit:
		bereit = true
		_aufbau()
		return false
	T += dt
	var offen := false
	for f in faelle:
		if not f["ende"]:
			offen = true
			_schritt(f, dt)
	if offen:
		return false
	_auswertung()
	return true


func _schritt(f: Dictionary, dt: float) -> void:
	var m = f["m"]
	var b = f["b"]
	var r = f["r"]
	var z: float = m.zeit()
	f["t"] += dt
	var t: float = f["t"]
	if t > f["start"] and r.art == "":
		r.start(b)
	var rumpf: RigidBody3D = m.bodies[m.rumpf]["rb"]
	if r.art == "":
		b.step(dt * z)
	else:
		r.soll_v = Vector3(f["v"], f["d"] if t > EIN else 0.0, 0)
		if t > f["lauf"] and not r.halt:
			r.stopp()
			f["stopp"] = t
		if f["gruppe"] == "stoss" and t > 6.0 and t < 15.0 and fmod(t - f["ab"], 3.0) < 0.1:
			rumpf.apply_central_force(Vector3(cos(f["winkel"]), 0, sin(f["winkel"])) * float(f["stoss"]) / 0.1)
		if float(f["stoerung"]) > 0.0:
			rumpf.apply_central_force(Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * float(f["stoerung"]))
		if r.fertig and f["aus"] == 0.0:
			f["aus"] = t
			r.uebergib(b)
			b.gehen = false
		if f["aus"] > 0.0:
			b.step(dt * z)                                     # ab hier wieder das Gehen, ohne dieses Modul
		else:
			r.step(dt * z)
	if f["gruppe"] == "lahm" and t > 6.0:
		for s in m.bein:
			m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	m.step(dt)
	if r.art == "lauf":
		_messen(f, dt)
	if r.gescheitert or b.umgefallen or (f["aus"] > 0.0 and t > float(f["aus"]) + 4.0 / z) or t > 60.0:
		f["ende"] = true
		f["ok"] = not r.gescheitert and not b.umgefallen and b.phase == "stand" and m.com_tempo().length() < 0.1 * m.g
		for k in m.bodies:
			k["rb"].freeze = true


func _messen(f: Dictionary, dt: float) -> void:
	var m = f["m"]
	var r = f["r"]
	var v: Vector3 = m.com_tempo()
	var frei: bool = not m.fuss_kontakt(-1) and not m.fuss_kontakt(1)
	if frei:
		f["luft"] += 1
		f["hoch"] = maxf(f["hoch"], minf(r.sohle(-1).y, r.sohle(1).y) - r.by)
		if f["luft"] == 2:
			f["v0"] = v
		elif f["luft"] > 3 and f["stoerung"] == 0.0 and f["stoss"] == 0.0:
			var soll: Vector3 = f["v0"] + Vector3(0, -9.81 * dt * (f["luft"] - 2), 0)
			f["falsch"] = maxf(f["falsch"], (v - soll).length())
	else:
		if f["luft"] > 0 and f["t"] > EIN and f["stopp"] == 0.0:
			f["fluege"].append(f["luft"] * dt * 1000.0)
		f["luft"] = 0
	if f["t"] > EIN and f["stopp"] == 0.0:
		f["schritte"] += int(r.schritte != f.get("alt", r.schritte))
		f["weg"] += Vector2(v.x, v.z).length() * dt
		f["zeit"] += dt
		var k := rad_to_deg(m.frame_of(m.rumpf).basis.y.angle_to(Vector3.UP))
		f["kipp"] = maxf(f["kipp"], k)
		f["summe"] += k
		f["n"] += 1
	f["alt"] = r.schritte


func _flug(f: Dictionary) -> float:
	var s := 0.0
	for x in f["fluege"]:
		s += x
	return s / maxf(1.0, f["fluege"].size())


func _auswertung() -> void:
	var falsch := 0.0
	for f in faelle:
		var tempo: float = f["weg"] / maxf(0.1, f["zeit"])
		var fl := _flug(f)
		falsch = maxf(falsch, f["falsch"])
		var d := "%.2f m/s, Rumpf mittel %.1f° max %.1f°, %d Schritte, Flug im Mittel %.0f ms, beide Sohlen bis %.1f cm hoch%s" % [tempo,
				f["summe"] / maxf(1.0, f["n"]), f["kipp"], f["schritte"], fl, f["hoch"] * 100.0, ", «%s»" % f["r"].grund if f["r"].grund != "" else ""]
		if f["stopp"] > 0.0 and f["aus"] > 0.0:
			d += ", nach %.1f s wieder im Gehen" % (f["aus"] - f["stopp"])
		if f["gruppe"] == "messung":
			print("  Messung %s: %s (%s)" % [f["name"], "steht am Schluss" if f["ok"] else "GESTÜRZT nach %.1f s" % f["t"], d])
		elif f["gruppe"] == "lahm":
			check(f["name"], f["r"].gescheitert, "fällt um" if f["r"].gescheitert else "steht noch")
		elif f["gruppe"] == "sperre":
			check("bremst " + f["name"], f["ok"] and f["r"].grund != "" and f["m"].com().x < 2.6 + 0.5 * int(f["ort"] == "luecke_breit"), d + ", x %.2f" % f["m"].com().x)
		else:
			var rand := 0.95 * float(f["v"])
			check(f["name"], f["ok"] and tempo > rand and f["fluege"].size() >= f["schritte"] - 1 and f["schritte"] > 4 and (fl > (45.0 if f["gruppe"] == "kurve" else 60.0) or f["v"] < 2.0) and f["kipp"] < 35.0, d)
	var fluege := 0
	for f in faelle:
		fluege += f["fluege"].size()
	check("alle Fälle gerechnet", faelle.size() == FAELLE and fluege > 500, "%d Fälle, %d Flugphasen" % [faelle.size(), fluege])
	check("Gegenprobe: im Flug ändert nur die Schwerkraft sein Tempo", falsch < 0.05, "Abweichung höchstens %.3f m/s" % falsch)
	var q := FileAccess.get_file_as_string("res://scripts/roboter_robi_rennen.gd")
	check("Gegenprobe: gibt keinem Körper Kraft oder Tempo", q != "" and not q.contains("apply_") and not q.contains("velocity") and not q.contains("transform =")
			and not q.contains("kraft_auf"), "Quelltext")
	print("RoboterRobiRennen-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobiRennen-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
