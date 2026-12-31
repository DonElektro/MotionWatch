extends SceneTree
## CI: --fixed-fps 120
## Test «Wanderwagen: Robi zieht» (freigegeben, Nr. robi-3 Punkt 5 und robi-6; roboter_robi_zieher.gd), ohne Bild, echte Physik:
##   1. ab Werk zieht die Figur, Zahl für Zahl wie vor dem Umbau (WERK: gemessen auf dem Stand 34ed1bdf, gleicher Ablauf)
##   2. Robi steht mit angehängtem Wagen (voll, leer, am Rucksack), die Kugel hängt an ihm
##   3. geht in der Ebene (Hilfe 80 % und aus), Kurven, rückwärts, hält an · Rampe 8° und 11° hinauf und hinunter, 8° ohne Hilfe
##   4. Kraft auf den Wagen und auf Robi: gleich gross, entgegengesetzt, am gleichen Punkt; sein Impuls ändert sich genau um Deichsel +
##      Gewicht + Boden: springt der Boden weg (Lauf «Impuls»), bleiben nur Gewicht und Deichsel
##   5. Gegenprobe: ohne seine Regelung fällt er um, auch mit angehängtem Wagen
##   6. Stufe 10 cm mit voller Ladung: er bleibt stehen und sagt warum · Loslassen, Sturz: der Wagen bremst, er steht auf, geht zur
##      Deichsel und hängt sie wieder an · 2 × gross, Power-Mode
##   7. im Labor: Auswahl «Wer zieht», gespeichert, Kamera im Kopf, Modellwechsel und Schliessen räumen alle Körper weg, Texte
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_zieher_test.gd" -- --no-update --no-tour
##   Schalter: --nur <Wort im Namen> · --mal 12 (so viele Startwerte je Fall) · --saat 5 · --ohne-labor
## Ende: «RobiZieher-Test OK» oder «SCRIPT ERROR: RobiZieher-Test: …» (Exit-Code 0 / 1).

const WG = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const WB = preload("res://scripts/roboter_fahrzeug_wagen_bewegung.gd")
const GEL = preload("res://scripts/roboter_fahrzeug_gelaende.gd")
const DT := 1.0 / 120.0
# com x y z, Figur x y Blick, Zug, Stützlast, Querkraft, Akku - alle 1.5 s
const WERK := [
	[-0.512436807, 0.550071001, 40.000759125, 1.601682663, 0.000000000, 0.000000000, 47.119066452, 79.058330867, -0.026635724, 79.998940036],
	[0.905687988, 0.564148605, 40.000228882, 2.948352814, 0.184341013, 0.000000000, -14.262730388, 66.514013430, -0.025764754, 79.991203495],
	[2.591238022, 0.676744998, 39.999748230, 4.598361969, 0.505070448, 0.000000000, 96.277005355, 67.288254166, -0.000440186, 79.980590060],
	[3.873839855, 0.925884068, 39.990734100, 5.836543083, 0.745748401, 0.514708325, 52.529907007, 47.370582955, -1.342904902, 79.963274031],
	[4.261825562, 1.000955462, 39.938568115, 6.183373451, 0.813165426, 0.839999986, 54.686787610, 52.831378254, 2.559921248, 79.957468882],
	[4.461492062, 0.970597148, 39.911823273, 6.183373451, 0.813165426, 0.839999986, 0.656698168, 0.766829204, 0.000000000, 79.956250862],
	[4.302120686, 0.998367131, 39.930763245, 6.297649384, 0.835378468, 0.135356019, 1.786953763, 47.398087905, 0.742879464, 79.955750862],
	[3.707601547, 0.893776298, 40.015018463, 5.664503098, 0.712307155, 0.135356019, 34.765743850, 38.894971412, 2.199029058, 79.956859309],
	[3.577553034, 0.868709385, 40.033313751, 5.537674427, 0.687654138, 0.135356019, 36.377750645, 41.981782019, 2.466568899, 79.955012090],
	[3.577912331, 0.868736446, 40.033348083, 5.537674427, 0.687654138, 0.135356019, 38.214767229, 44.096250930, 2.552817105, 79.952861755],
]
# [Name, Zahl Startwerte, Dauer s, {ort, grad, v, w, hilfe, last, kup, g, power, stopp, los, an, sturz}, Prüfung]
const FAELLE := [
	["steht, voll", 1, 12.0, {"v": 0.0}, "steht"],
	["steht, leer am Rucksack", 1, 8.0, {"v": 0.0, "last": 0.0, "kup": 1.0}, "steht"],
	["Ebene, Hilfe 80 %", 4, 20.0, {"v": 1.0, "stopp": 10.0}, "geht"],
	["Ebene, Hilfe aus", 4, 20.0, {"v": 1.0, "hilfe": "h0", "stopp": 10.0}, "geht"],
	["Ebene, leer am Rucksack", 3, 19.0, {"v": 1.0, "last": 0.0, "kup": 1.0, "stopp": 9.0}, "geht"],
	["Kurve links", 3, 16.0, {"ort": "platz", "v": 0.7, "w": 1.0, "stopp": 11.0}, "kurve"],
	["Kurve rechts", 3, 16.0, {"ort": "platz", "v": 1.0, "w": -0.5, "stopp": 11.0}, "kurve"],
	["rückwärts", 2, 12.0, {"ort": "platz", "v": -1.0, "stopp": 7.0}, "zurueck"],
	["Rampe 8°, Hilfe 80 %", 3, 44.0, {"ort": "hang", "grad": 8.0, "v": 1.0, "bis": 17.0}, "rampe"],
	["Rampe 11°, Hilfe 80 %", 3, 44.0, {"ort": "hang", "grad": 11.0, "v": 1.0, "bis": 17.0}, "rampe"],
	["Rampe 8°, Hilfe aus", 3, 60.0, {"ort": "hang", "grad": 8.0, "v": 1.0, "hilfe": "h0", "bis": 17.0}, "rampe"],
	["Stufe 10 cm, voll: bleibt stehen", 2, 24.0, {"ort": "fels", "v": 1.0, "dx": 2.0}, "stufe"],
	["Stufe 10 cm, leer: oft hinüber, nie ein Sturz", 8, 24.0, {"ort": "fels", "v": 1.0, "dx": 2.0, "last": 0.0, "bis": 6.2}, "leer"],
	["Bodenkante: hält vorher an", 3, 20.0, {"ort": "rand", "v": 1.0}, "kante"],
	["Loslassen und wieder ankuppeln", 3, 34.0, {"v": 1.0, "stopp": 4.0, "los": 6.0, "an": 9.0}, "wieder"],
	["Sturz, steht auf, kuppelt an", 3, 90.0, {"v": 1.0, "stopp": 4.0, "sturz": 7.0, "an": 11.0}, "wieder"],
	["2 × gross, Power-Mode", 1, 14.0, {"v": 1.0, "g": 2.0, "power": true, "stopp": 8.0}, "geht"],
	["Gegenprobe: ohne Regelung fällt er um", 1, 6.0, {"v": 0.0, "ohne": 2.0}, "faellt"],
	["Impuls: ohne Boden nur Gewicht und Deichsel", 1, 2.4, {"v": 0.0, "weg": 2.0}, "impuls"],
]
var errs := []
var n_ok := 0
var nur := ""
var mal := 0
var saat := 1
var labor := true
var welt: Node3D
var st := {}
var hang_ist := -1.0
var m
var b
var fall := -2                         # −1 = die Figur (WERK)
var lauf := 0
var t := 0.0
var k := 0
var w := {}
var alle := []                         # Messwerte der Läufe dieses Falls
var rng := RandomNumberGenerator.new()
var fertig := false


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	for e in [["--nur", "nur"], ["--mal", "mal"], ["--saat", "saat"]]:
		if a.find(e[0]) >= 0:
			set(e[1], type_convert(a[a.find(e[0]) + 1], typeof(get(e[1]))))
	labor = not "--ohne-labor" in a
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, WG.LOESER)
	_gelaende(11.0)


func _gelaende(grad: float) -> void:
	if is_equal_approx(grad, hang_ist):
		return
	if welt == null:
		welt = Node3D.new()
		root.add_child(welt)
		st = GEL.build(welt, grad, "gras")
		GEL._platte(welt, Vector3(95, -0.5, -5), Vector3(107, 0, 5), GEL._farbe("gras"), "gras", "insel")
		st["fz_rand"] = Transform3D(Basis(), Vector3(100, 0, 0))
		st["fz_platz"] = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(-5, 0, 27))
	else:
		GEL.hang(welt, grad, "gras")
	hang_ist = grad


func _bauen(e: Dictionary, robi: bool) -> void:
	if m != null:
		m.free()
	m = WG.new()
	m.setze_art("wagen")
	m.robi_erlaubt = true
	m.set_param("zieher", 1.0 if robi else 0.0)
	m.set_param("last", float(e.get("last", 70.0)))
	m.set_param("kupplung", float(e.get("kup", 0.0)))
	m.set_groesse(float(e.get("g", 1.0)))
	root.add_child(m)
	m.set_power(bool(e.get("power", false)))
	b = WB.new()
	b.m = m
	b.gang = str(e.get("hilfe", "h3"))
	m.space_rid = root.get_world_3d().space
	var ort := "fz_" + str(e.get("ort", "gras"))
	var o: Transform3D = m.start_anpassen(ort, st[ort])
	o.origin += Vector3(rng.randf_range(-0.3, 0.3) + float(e.get("dx", 0.0)), 0, rng.randf_range(-0.3, 0.3))
	m.build(o, {})


func _physics_process(dt: float) -> bool:
	if fertig:
		return false
	if fall == -2:
		fall = -1
		if nur == "":
			m = WG.new()
			m.setze_art("wagen")
			root.add_child(m)
			b = WB.new()
			b.m = m
			m.space_rid = root.get_world_3d().space
			m.build(m.start_anpassen("fz_hang", st["fz_hang"]), {})
			ok("ab Werk zieht die Figur", m.zieher == null and m.figur != null and float(m.p["zieher"]) == 0.0)
			return false
		_weiter()
		return false
	if fall == -1:
		_werk(dt)
		return false
	t += dt
	var e: Dictionary = FAELLE[fall][3]
	var an: float = 1.2 + float(w["spaet"])
	var faehrt: bool = t > an and t < an + float(e.get("stopp", 999.0))
	b.cmd = Vector3(0, float(e.get("v", 0.0)), float(e.get("w", 0.0))) if faehrt else Vector3.ZERO
	if e.has("los") and t >= float(e["los"]) and t - dt < float(e["los"]):
		m.loslassen()
	if e.has("an") and t >= float(e["an"]) and t - dt < float(e["an"]):
		m.ankuppeln()
	if e.has("sturz") and t >= float(e["sturz"]) and t < float(e["sturz"]) + 0.1:
		m.zieher.m.kraft_auf(m.zieher.m.rumpf, Vector3(0, 0, 1600.0 if lauf % 2 == 0 else -1600.0))
	if e.has("weg") and t >= float(e["weg"]) and t - dt < float(e["weg"]):
		for q in welt.get_children():                          # the ground does not hold anybody any more
			if q is StaticBody3D:
				(q as StaticBody3D).collision_layer = 0
	b.step(dt)
	m.step(dt)
	if e.has("ohne") and t > float(e["ohne"]):
		for s in [-1, 1]:
			for q in range(6):                                 # (the model has already used them: take them back before the solver)
				m.zieher.m.bein[s]["tau"][q] = 0.0
			m.zieher.m.bein[s]["art"] = "moment"
		m.zieher.gang.umgefallen = false
		m.zieher.zustand = "aus"                               # nobody reckons for him any more
	_messen(faehrt, t - an)
	if t >= float(FAELLE[fall][2]) or m.com().x > float(e.get("bis", 1e9)) or m.zieher != null and m.zieher.stuerze > int(e.has("sturz")):
		_auswerten()
	return false


func _werk(dt: float) -> void:
	"""der gleiche Ablauf wie damals: gehen, Kurve, loslassen, ankuppeln, rückwärts, am Hang 11°"""
	k += 1
	var z := k * DT
	b.cmd = Vector3(0, 1, 0) if z > 1 and z < 5 else Vector3(0, 0.6, 0.7) if z >= 5 and z < 6.5 else Vector3(0, -0.8, 0) if z >= 10 and z < 12 else Vector3.ZERO
	if k == 960:
		m.loslassen()
	if k == 1110:
		m.ankuppeln()
	b.step(dt)
	m.step(dt)
	if k % 180 == 0:
		var c: Vector3 = m.com()
		var ist := [c.x, c.y, c.z, m.fig_pos.x, m.fig_pos.y, m.fig_yaw, m.zug, m.stuetzlast, m.querkraft, m.soc]
		var ab := 0.0
		for i in ist.size():
			ab = maxf(ab, absf(float(ist[i]) - float(WERK[k / 180 - 1][i])))
		w["ab"] = maxf(w.get("ab", 0.0), ab)
	if k == 1800:
		ok("die Figur verhält sich Zahl für Zahl wie vorher (10 × 10 Werte in 15 s)", float(w["ab"]) < 2e-6, "grösste Abweichung %.9f" % float(w["ab"]))
		_weiter()


func _weiter() -> void:
	fall += 1
	while fall < FAELLE.size() and nur != "" and not nur in str(FAELLE[fall][0]):
		fall += 1
	lauf = 0
	alle = []
	if fall >= FAELLE.size():
		if m != null:
			m.free()
			m = null
		fertig = true
		_schluss.call_deferred()
		return
	_lauf()


func _zahl() -> int:
	return maxi(int(FAELLE[fall][1]), mal) if int(FAELLE[fall][1]) > 1 else 1


func _lauf() -> void:
	"""ein Lauf mit seinen Startwerten"""
	t = 0.0
	rng.seed = saat * 1000 + lauf
	_gelaende(float(FAELLE[fall][3].get("grad", hang_ist)))
	_bauen(FAELLE[fall][3], true)
	w = {"spaet": rng.randf_range(0.0, 0.7), "n": 0, "zug": 0.0, "last": 0.0, "v": 0.0, "kipp": 0.0, "paar": 0.0, "gier": 0.0, "min": 1e9, "p0": Vector3.ZERO, "moment": 0.0}


func _messen(faehrt: bool, seit: float) -> void:
	var z = m.zieher
	w["paar"] = maxf(w["paar"], (z.f_robi + z.f_wagen).length())
	if m.angekuppelt and not m.wird_angehoben():
		w["kipp"] = maxf(w["kipp"], rad_to_deg(z.sicht.frame_of(z.m.rumpf).basis.y.angle_to(Vector3.UP)))
		w["ab"] = maxf(w.get("ab", 0.0), (m._xf() * m.kup_lokal()).distance_to(z.kupplung()))
	if t > 1.0 and w["p0"] == Vector3.ZERO:
		w["p0"] = m.fig_pos
	if faehrt and seit > 2.0:
		w["n"] += 1
		w["zug"] += m.zug_roh
		w["last"] += m.stuetzlast
		w["v"] += m.tempo
		w["gier"] += m.fig_wz * DT
	if z.haengt != 0.0:
		w["hing"] = true
	if m.angekuppelt == false:
		w["los"] = true
		w["v_los"] = m.tempo
	if FAELLE[fall][4] == "impuls":
		_impuls(z)


func _impuls(z) -> void:
	"""change of his momentum per step without ground = weight + force of the drawbar, nothing else"""
	var P: Vector3 = z.m.com_tempo() * z.m.total_mass
	if t > float(FAELLE[fall][3]["weg"]) + 0.1 and w.has("P"):
		var soll: Vector3 = Vector3(0, -9.81 * z.m.total_mass, 0) + (w["F"] as Vector3)
		w["rest"] = (w.get("rest", Vector3.ZERO) as Vector3) + ((P - w["P"]) / DT - soll)
		w["rn"] = int(w.get("rn", 0)) + 1
	w["P"] = P
	w["F"] = z.f_robi


func _auswerten() -> void:
	var n := maxf(1.0, w["n"])
	for q in ["zug", "last", "v"]:
		w[q] /= n
	w["stuerze"] = m.zieher.stuerze
	w["angek"] = m.angekuppelt
	w["steht"] = m.zieher.gang.phase == "stand" and not m.zieher.gang.umgefallen
	w["grund"] = m.zieher.grund()
	w["weg"] = Vector2(m.fig_pos.x - w["p0"].x, m.fig_pos.z - w["p0"].z).length()
	w["x"] = m.com().x
	w["zustand"] = m.zieher.zustand
	alle.append(w)
	lauf += 1
	if lauf < _zahl():
		_lauf()
		return
	_pruefen()
	_weiter()


func _pruefen() -> void:
	var F: Array = FAELLE[fall]
	var g := func(q: String) -> Array: return alle.map(func(x): return float(x[q]))
	var mi := func(q: String) -> float: return (g.call(q) as Array).reduce(func(x, y): return x + y, 0.0) / alle.size()
	var ste := int((g.call("stuerze") as Array).reduce(func(x, y): return x + y, 0.0))
	var text := "%d Läufe, %d Stürze, %.2f m/s, Zug %.0f N, Stützlast %.0f N, Rumpf höchstens %.0f°" % [alle.size(), ste, mi.call("v"), mi.call("zug"), mi.call("last"), (g.call("kipp") as Array).max()]
	var gut := ste == 0
	var alle_so := func(f: Callable) -> bool: return alle.all(f)
	match F[4]:
		"steht":
			gut = gut and alle_so.call(func(x): return x["steht"] and x["angek"] and float(x["weg"]) < 0.05 and float(x["kipp"]) < 5.0 and float(x["ab"]) < 0.05)
			text = "%.1f cm gewandert, Rumpf höchstens %.1f°, Kugel höchstens %.1f cm von der Kupplung" % [float(alle[0]["weg"]) * 100.0, alle[0]["kipp"], float(alle[0]["ab"]) * 100.0]
		"geht":
			gut = gut and mi.call("v") > (0.70 if float(F[3].get("g", 1.0)) == 1.0 else 0.6) and alle_so.call(func(x): return x["steht"] and x["angek"] and float(x["kipp"]) < 25.0)
		"kurve":
			gut = gut and alle_so.call(func(x): return x["steht"] and x["angek"] and absf(float(x["gier"])) > 1.4)
			text += ", gedreht %.0f°" % rad_to_deg(mi.call("gier"))
		"zurueck":
			gut = gut and mi.call("v") < -0.35 and alle_so.call(func(x): return x["steht"] and x["angek"])
		"rampe":
			gut = gut and alle_so.call(func(x): return float(x["x"]) > float(F[3]["bis"]) - 0.05)
		"stufe":
			gut = alle_so.call(func(x): return x.has("hing") or int(x["stuerze"]) > 0) and ste <= alle.size() / 2
			text += ", «%s»" % alle[-1]["grund"]
		"kante":
			gut = gut and alle_so.call(func(x): return x["steht"] and x["angek"] and str(x["grund"]).begins_with("Kante"))
		"leer":
			var da := alle.filter(func(x): return float(x["x"]) > float(F[3]["bis"]) - 0.05).size()
			gut = gut and da * 8 >= alle.size() * 3  # gemessen rund 2 von 3 (17 von 24), mit Reserve für den Zufall
			text += ", %d von %d darüber" % [da, alle.size()]
		"wieder":
			gut = alle_so.call(func(x): return x["angek"] and x["steht"] and x.has("los") and absf(float(x["v_los"])) < 0.05)
			gut = gut and ste == (alle.size() if F[3].has("sturz") else 0)
		"faellt":
			gut = float(alle[0]["kipp"]) > 40.0 or m.zieher.sicht.com().y < 0.6
			text = "Schwerpunkt am Schluss %.2f m über dem Boden" % m.zieher.sicht.com().y
		"impuls":
			var r: Vector3 = alle[0]["rest"] / maxf(1.0, int(alle[0]["rn"]))
			gut = r.length() < 8.0
			text = "im Mittel bleiben %.1f N (Gewicht %.0f N)" % [r.length(), m.zieher.m.total_mass * 9.81]
			for q in welt.get_children():
				if q is StaticBody3D:
					(q as StaticBody3D).collision_layer = 1
	gut = gut and (g.call("paar") as Array).max() < 0.001
	ok(F[0], gut, text)


# ---- im Labor -----------------------------------------------------------------------------------------------------------------------
func _koerper(n: Node) -> int:
	return n.find_children("*", "RigidBody3D", true, false).size()


func _sek(s: float) -> void:
	for i in range(int(s * 120)):
		await physics_frame


func _schluss() -> void:
	if labor and nur == "" or nur == "Labor":
		await _labor()
	print("RobiZieher-Test OK (%d Prüfungen)" % n_ok if errs.is_empty() else "SCRIPT ERROR: RobiZieher-Test: " + "; ".join(PackedStringArray(errs)))
	quit(0 if errs.is_empty() else 1)


func _labor() -> void:
	var f := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(f):
		DirAccess.remove_absolute(f)
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	var lab = n.roboter
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	ok("Labor: ab Werk die Figur, ein Körper", lab.model.zieher == null and lab.model.figur != null and _koerper(lab.model) == 1)
	(lab.fz_seiten.w["wer_1"] as Button).pressed.emit()
	await _sek(1.0)
	var z = lab.model.zieher
	ok("Knopf «Robi»: er steht an der Deichsel, Kamera in seinem Kopf", z != null and lab.model.figur == null and _koerper(lab.model) == 1 + z.m.bodies.size()
			and lab.model.robot_cam == z.m.robot_cam and z.m.is_ancestor_of(lab.model.robot_cam), "%d Körper" % _koerper(lab.model))
	lab.control({"do": "hinstellen", "ort": "gras"})
	await _sek(1.0)
	lab.control({"do": "fahren", "drive": 1.0})
	await _sek(7.0)
	var d: Dictionary = lab.info()["fahrzeug"]
	ok("Fahrbefehl des Labors: er geht und zieht", d["zieher"] == "robi" and int(d["robi"]["stuerze"]) == 0 and lab.model.tempo > 0.5, "%.2f m/s" % lab.model.tempo)
	lab.control({"do": "stop"})
	await _sek(1.0)
	lab.control({"do": "loslassen"})
	await _sek(2.0)
	lab.fz_seiten.auffrischen()
	ok("Loslassen: der Wagen steht, Robi auch", not lab.model.angekuppelt and absf(lab.model.tempo) < 0.05 and z.stuerze == 0)
	lab.model.set_hold(true)
	await _sek(2.0)
	lab.model.set_hold(false)
	ok("Festhalten: er bleibt dabei im Gleichgewicht", z.stuerze == 0)
	lab.control({"do": "reset"})
	await _sek(1.5)
	ok("Neu hinstellen: wieder an der Deichsel, gleich viele Körper", lab.model.angekuppelt and _koerper(lab.model) == 1 + lab.model.zieher.m.bodies.size() and lab.model.zieher.zustand == "steht")
	var alte: Array = lab.model.find_children("*", "RigidBody3D", true, false)
	var gelenke: Array = lab.model.find_children("*", "HingeJoint3D", true, false)
	lab.control({"do": "close"})
	await _sek(0.5)
	var rest := (alte + gelenke).filter(func(x): return is_instance_valid(x)).size()
	ok("Schliessen räumt alle Körper und Gelenke weg", rest == 0, "%d von %d übrig" % [rest, alte.size() + gelenke.size()])
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	ok("die Wahl bleibt gespeichert", lab.model.zieher != null and float(lab.model.p["zieher"]) == 1.0)
	lab.control({"do": "open", "variante": "q4"})
	await _sek(1.0)
	ok("Modellwechsel zum Quad: kein Rest von Robi", _koerper(root) == 1, "%d Körper" % _koerper(root))
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(0.5)
	lab.control({"do": "param", "key": "zieher", "value": 0})
	await _sek(1.0)
	ok("zurück auf die Figur", lab.model.zieher == null and lab.model.figur != null and _koerper(lab.model) == 1)
	lab.control({"do": "close"})
	var frei = WG.new()                                        # as the cave builds it: nobody allows Robi
	frei.setze_art("wagen")
	frei.p["zieher"] = 1.0
	frei.space_rid = root.get_world_3d().space
	root.add_child(frei)
	frei.build(Transform3D(), {})
	ok("ausserhalb des Labors (Höhle, Bergtal) zieht die Figur", frei.zieher == null and frei.figur != null)
	frei.free()
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var S = load("res://scripts/roboter_fahrzeug_wagen_seiten.gd")
	var texte: Array = S.WER.map(func(x): return x[1]) + S.ZUSTAND_R.values() + ["Wer zieht", "Robi zieht die Deichsel herauf", "Er kommt nicht zur Deichsel", "Wand voraus", "Kante: weiter geht es mit dem Wagen nicht", "Der Wagen hängt fest oder ist zu schwer"]
	var fehlt := []
	for q in texte:
		for l in ["en", "fr", "it", "rm"]:
			if not tx.has(q) or str(tx[q].get(l, "")) == "":
				fehlt.append(q + " [" + l + "]")
	ok("%d Texte in 5 Sprachen" % texte.size(), fehlt.is_empty(), ", ".join(PackedStringArray(fehlt)))
