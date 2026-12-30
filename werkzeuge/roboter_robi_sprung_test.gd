extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi springt aus dem Stand» (freigegeben, Nr. robi-3), ohne Bild und ohne das Labor, echte Physik.
##   · Prüfstrecken aus roboter_gelaende.gd: er geht mit verschiedenem Anlauf auf die Lücke (30 cm, ohne Boden), den Balken (Oberkante
##     20 cm) und das dicke Rohr zu, bleibt wie immer davor stehen, misst mit miss(), springt hinüber und geht dahinter weiter
##   · auf der Ebene: 24 Sprünge hoch und weit, jeder mit anderer Blickrichtung und einem kleinen Stoss kurz vor dem Start
##   · Power-Mode (höher, weiter) und Grösse 2 ×
##   · miss() und start() lehnen ehrlich ab: zu hoch, zu weit, kein Boden am Ziel
##   · Gegenprobe «keine Kraft von aussen»: im Flug fällt der Schwerpunkt genau mit der Schwerkraft und wird nicht schneller; im Quelltext
##     steht keine Kraft und kein gesetztes Tempo; ohne Drehmoment der Antriebe springt er nicht
## Die Roboter stossen nicht aneinander, darum laufen alle gleichzeitig.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_sprung_test.gd"
##   Zusatz «-- saat=3 reibung=0.7»: andere Startlagen, glatterer Boden auf der Ebene (nur zum Messen)
## Ende: «RoboterRobiSprung-Test OK» oder «SCRIPT ERROR: RoboterRobiSprung-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_modell.gd")
const MM = preload("res://scripts/roboter_robi_masse.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const S = preload("res://scripts/roboter_robi_sprung.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")
const EBENE := Vector3(0, 0, 400)
# auf der Ebene: [Gruppe, Anzahl, Weite, Sohlenhöhe, Grösse, Power, mindestens]
const FLACH := [["hoch 0.40", 8, 0.0, 0.40, 1.0, false, 7], ["weit 0.60", 8, 0.6, 0.15, 1.0, false, 7], ["weit 1.00", 8, 1.0, 0.15, 1.0, false, 7],
		["Power-Mode hoch 0.60", 4, 0.0, 0.60, 1.0, true, 3], ["Power-Mode weit 1.20", 4, 1.2, 0.15, 1.0, true, 3],
		["Grösse 2 × weit 1.00", 4, 1.0, 0.15, 2.0, false, 3], ["Grösse 2 × hoch 0.40", 4, 0.0, 0.40, 2.0, false, 3]]
const STRECKEN := [["luecke_breit", 16, 15], ["balken", 16, 15], ["rohr_dick", 4, 3]]
var faelle := []
var sperren := []
var bereit := false
var T := 0.0
var errs := []
var par := {"saat": "1", "reibung": "1.0"}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var q := a.split("=")
		if q.size() == 2:
			par[q[0]] = q[1]
	seed(int(par["saat"]))
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var welt := Node3D.new()
	root.add_child(welt)
	GEL.build(welt)
	_kiste(EBENE + Vector3(-150, -1, -150), EBENE + Vector3(150, 0, 150))
	# Hindernisse, die er ablehnt: Mauer 60 cm, Lücke 1 m, Ende der Welt
	_kiste(Vector3(0.3, 0, 100), Vector3(0.4, 0.6, 104))
	_kiste(Vector3(-5, -1, 100), Vector3(5, 0, 104))
	_kiste(Vector3(-5, -1, 110), Vector3(0.3, 0, 114))
	_kiste(Vector3(1.3, -1, 110), Vector3(5, 0, 114))
	_kiste(Vector3(-5, -1, 120), Vector3(0.3, 0, 124))


func _kiste(a: Vector3, e: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = e - a
	cs.shape = bx
	sb.add_child(cs)
	sb.position = (a + e) * 0.5
	sb.physics_material_override = PhysicsMaterial.new()
	sb.physics_material_override.friction = float(par["reibung"])
	root.add_child(sb)


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _robi(at: Transform3D, gross := 1.0, power := false) -> Dictionary:
	var modell = M.new()
	root.add_child(modell)
	modell.space_rid = root.get_world_3d().space
	modell.set_groesse(gross)
	modell.build(at)
	var m = modell if gross == 1.0 else MM.new(modell)
	var b = B.new(m)
	b.stell_auf()
	modell.set_power(power)
	return {"modell": modell, "m": m, "b": b, "s": S.new(m), "art": "stand", "t": 0.0, "ok": false, "warum": "", "steht": 0.0, "ab": randf_range(1.0, 1.8),
			"stoss": Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 60.0}


func _aufbau() -> void:
	for q in STRECKEN:
		for i in range(q[1]):
			var f := _robi(Transform3D(Basis(Vector3.UP, randf_range(-0.03, 0.03)),
					Vector3(GEL.lane_x(q[0]) - 0.75 - randf_range(0.0, 0.4), 0, float(GEL.SPUREN[q[0]]) + randf_range(-0.2, 0.2))))
			f.merge({"gruppe": q[0], "strecke": true, "art": "geht", "tempo": randf_range(0.3, 0.5)}, true)
			faelle.append(f)
	var z := -120.0
	for q in FLACH:
		for i in range(q[1]):
			var f := _robi(Transform3D(Basis(Vector3.UP, randf() * TAU), EBENE + Vector3(0, 0, z)), q[4], q[5])
			f.merge({"gruppe": q[0], "strecke": false, "weite": q[2], "hoehe": q[3]})
			faelle.append(f)
			z += 6.0
	for q in [["zu hoch (60 cm)", 102.0], ["zu weit (", 112.0], ["zu weit: kein Boden", 122.0]]:
		sperren.append([q[0], _robi(Transform3D(Basis(), Vector3(0, 0, q[1])))])
	var lahm := _robi(Transform3D(Basis(), EBENE + Vector3(40, 0, 0)))
	lahm.merge({"gruppe": "lahm", "strecke": false, "weite": 0.5, "hoehe": 0.15})
	faelle.append(lahm)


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
	if T < 1.5:
		for q in sperren:
			q[1]["b"].step(dt)
			q[1]["modell"].step(dt)
	elif not sperren.is_empty():
		_ablehnen()
	if offen and T < 60.0:
		return false
	_auswertung()
	return true


func _ablehnen() -> void:
	for q in sperren:
		var s = q[1]["s"]
		var d: Dictionary = s.miss()
		check("lehnt ab: «%s…»" % q[0], str(d["grund"]).begins_with(q[0]), "«%s», Beginn %.2f m" % [d["grund"], d["ab"]])
	var s = sperren[2][1]["s"]
	check("start() ins Leere: springt nicht", not s.start(0.9, 0.15) and s.grund == "kein Boden am Ziel" and s.phase == "", s.grund)
	check("start() zu weit: springt nicht", not s.start(2.0, 0.15) and s.grund == "zu weit (200 cm)", s.grund)
	check("start() zu hoch: springt nicht", not s.start(0.5, 0.9) and s.grund == "zu hoch (90 cm)", s.grund)
	for q in sperren:
		q[1]["modell"].queue_free()
	sperren = []


func _fall(f: Dictionary, dt: float) -> void:
	var m = f["m"]
	var b = f["b"]
	var s = f["s"]
	var dz: float = dt * f["modell"].zeit()                    # (grosse Roboter: ihre Uhr geht langsamer)
	f["t"] += dz
	match f["art"]:
		"geht":                                                # bis zum Hindernis, dort bleibt er von selbst stehen
			b.gehen = f["t"] > 0.5
			b.soll_v = Vector3(f["tempo"], 0, 0) if b.gehen else Vector3.ZERO
			b.step(dz)
			if b.grund != "" and b.phase == "stand":
				f["art"] = "stand"
				f["t"] = 0.0
			elif b.umgefallen or f["t"] > 15.0:
				_ende(f, "nicht bis zum Hindernis gekommen")
		"stand":
			b.gehen = false
			if f["t"] > f["ab"] - 0.25 and f["t"] < f["ab"]:
				m.kraft_auf(m.rumpf, f["stoss"])
			b.step(dz)
			if f["t"] >= f["ab"]:
				if f["strecke"]:
					var d: Dictionary = s.miss()
					f["miss"] = d
					if d["grund"] != "" or d["art"] == "frei":
						_ende(f, "miss: %s %s" % [d["art"], d["grund"]])
						return
					f["weite"] = d["weite"]
					f["hoehe"] = d["hoehe"]
				if f["gruppe"] == "lahm":
					for k in ["moment_huefte", "moment_knie", "moment_fuss", "moment_taille"]:
						f["modell"].p[k] = 0.001
				if s.start(f["weite"], f["hoehe"]):
					f["art"] = "springt"
					f["t"] = 0.0
				elif f["t"] > f["ab"] + 3.0:
					_ende(f, "start: " + s.grund)
		"springt":
			s.step(dz)
			_flug(f)
			if s.fertig:
				if s.uebergib(b):
					f["dauer"] = f["t"]
					f["art"] = "danach"
					f["t"] = 0.0
			elif s.gescheitert:
				_ende(f, "gestürzt")
		"danach":                                              # steht sicher, geht weiter, bleibt stehen
			b.gehen = f["t"] > 1.0 and f["t"] < 3.0
			b.soll_v = Vector3(0.3, 0, 0) if b.gehen else Vector3.ZERO
			b.step(dz)
			if b.umgefallen:
				_ende(f, "danach umgefallen")
			elif f["t"] > 5.0:
				var drueben: bool = not f["strecke"] or minf(b.sohle(-1).x, b.sohle(1).x) - 0.13 > GEL.lane_x(f["gruppe"]) + 0.5 + float(f["miss"]["breite"]) - 0.04
				f["ok"] = drueben
				_ende(f, "" if drueben else "nicht drüben")
	f["modell"].step(dt)


func _ende(f: Dictionary, warum: String) -> void:
	f["art"] = "fertig"
	f["warum"] = warum
	for k in f["modell"].bodies:
		k["rb"].freeze = true


func _flug(f: Dictionary) -> void:
	"""im Flug (kein Fuss am Boden): Beschleunigung des Schwerpunkts, echte Masse"""
	var frei: bool = f["s"].teil == "luft" and f["s"].luft_t > 0.08 and not f["m"].fuss_kontakt(-1) and not f["m"].fuss_kontakt(1)
	if frei and f["gruppe"] != "luecke_breit" and f["gruppe"] != "balken" and f["gruppe"] != "rohr_dick":
		var v: Vector3 = f["modell"].com_tempo()
		if not f.has("v0"):
			f["v0"] = v
			f["n"] = 0
		else:
			f["n"] += 1
			if f["n"] >= 12:
				f["a"] = (v - f["v0"]) * 120.0 / f["n"]


func _auswertung() -> void:
	var gr := {}
	var g_max := 0.0
	var n_flug := 0
	for f in faelle:
		if f["gruppe"] == "lahm":
			check("Gegenprobe: ohne Antrieb springt er nicht", not f["ok"] and f["s"].hub <= 0.0, "Schwerpunkt höchstens %.2f m über dem Stand" % f["s"].hub)
			continue
		if not gr.has(f["gruppe"]):
			gr[f["gruppe"]] = []
		gr[f["gruppe"]].append(f)
		if f.has("a"):
			n_flug += 1
			g_max = maxf(g_max, (f["a"] - Vector3(0, -9.81, 0)).length())
	for q in STRECKEN + FLACH:
		var li: Array = gr[q[0]]
		var gut := li.filter(func(f): return f["ok"])
		var mi := func(k): return gut.reduce(func(a, f): return a + float(f["s"].get(k)), 0.0) / maxf(1.0, gut.size())
		var we: Array = gut.map(func(f): return float(f["s"].weit))
		var aus := ", ".join(li.filter(func(f): return not f["ok"]).map(func(f): return f["warum"]))
		check(q[0], gut.size() >= int(q[-1]), "%d von %d, weit %.2f … %.2f m, Sohlen %.2f m, Schwerpunkt +%.2f m, Flug %.2f s%s" % [gut.size(), li.size(),
				we.min() if we.size() > 0 else 0.0, we.max() if we.size() > 0 else 0.0, mi.call("hoch"), mi.call("hub"), mi.call("luft_t"), "" if aus == "" else " · nicht: " + aus])
	check("Gegenprobe: im Flug nur Schwerkraft", n_flug >= 30 and g_max < 0.15, "%d Flüge, grösste Abweichung %.3f m/s²" % [n_flug, g_max])
	var q := FileAccess.get_file_as_string("res://scripts/roboter_robi_sprung.gd")
	check("Gegenprobe: gibt keinem Körper Kraft oder Tempo", q != "" and not q.contains("apply_") and not q.contains("kraft_auf") and not q.contains("velocity =") and not q.contains("transform ="), "Quelltext")
	print("RoboterRobiSprung-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobiSprung-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
