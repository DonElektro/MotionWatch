extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi» (freigegeben, Nr. robi-1): stehen, gehen, Stösse, Gelände; ohne Bild und ohne das Labor, echte Physik.
##   · 26 Antriebe, rund 1.8 m hoch · steht 60 s, ohne dass die Füsse rutschen
##   · geht je rund 60 s vor, zurück, seitwärts, dreht, alles zusammen: ohne Sturz, wirkliches Tempo mindestens 85 % vom Soll, Rumpf ruhig,
##     immer ein Fuss am Boden, hält an und bleibt stehen; dauernd kleine Störungen (feste Zufallsreihe) · Tempo- und Richtungswechsel
##   · Stoss 40 N·s aus allen Richtungen im Stand und zu mehreren Zeitpunkten im Schritt: jedes Mal aufgefangen; 60 N·s: mindestens 3 von 4
##   · Prüfstrecken aus roboter_gelaende.gd, je zwei Startplätze (andere Schrittfolge an der Kante); vor Balken, dickem Rohr und breiter
##     Lücke bleibt er stehen und sagt warum
##   · uebernimm() aus der Hocke, auch schief; lehnt ab, wenn er liegt · nach einem Sturz rechnet er nichts mehr
##   · keine Kraft von aussen hält ihn: ohne seine Regelung fällt er um (Gegenprobe)
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_test.gd"       (rund 2 Minuten)
## Ende: «RoboterRobi-Test OK» oder «SCRIPT ERROR: RoboterRobi-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")
const EBENE := Vector3(0, 0, 300)      # die freie Ebene liegt weit neben den Prüfstrecken
const AN := 1.0                        # s: dann geht er los
# [Art, Name, Dauer s, Soll-Tempo (vor, drehen, seitwärts), Angaben]
var laeufe := []
var m
var b
var nr := -1
var t := 0.0
var errs := []
var w := {}                            # Messwerte des Laufs
var gruppe := {}                       # Name -> [aufgefangen, alle, Text der Stürze]
var rng := RandomNumberGenerator.new()


func _liste() -> void:
	laeufe.append(["steht", "steht 60 s", 60.0, Vector3.ZERO, {}])
	for q in [["vor 1.0", Vector3(1.0, 0, 0)], ["vor 0.4", Vector3(0.4, 0, 0)], ["zurück 0.5", Vector3(-0.5, 0, 0)],
			["rechts 0.35", Vector3(0, 0, 0.35)], ["links 0.35", Vector3(0, 0, -0.35)], ["dreht 0.8", Vector3(0, 0.8, 0)],
			["vor 0.7 in der Kurve", Vector3(0.7, -0.4, 0)], ["schräg mit Drehen", Vector3(0.5, 0.4, 0.2)]]:
		laeufe.append(["geht", q[0], 66.0, q[1], {"stoerung": 60.0}])
	laeufe.append(["wechsel", "Tempo- und Richtungswechsel", 44.0, Vector3.ZERO, {}])
	for n in [40.0, 60.0]:
		for i in range(8):
			var r: Vector2 = Vector2(1, 0).rotated(TAU * i / 8.0) * n
			laeufe.append(["stoss", "Stoss %d N·s im Stand" % int(n), 9.0, Vector3.ZERO, {"stoss": r, "ts": 2.0, "von": [1.0, 0.75][int(n > 50)]}])
			for k in range(2):                                 # verschiedene Zeitpunkte im Schritt (ein Doppelschritt dauert rund 1.3 s)
				laeufe.append(["stoss", "Stoss %d N·s im Gehen" % int(n), 12.0, Vector3(0.4, 0, 0),
						{"stoss": r, "ts": 5.0 + 0.17 * ((i * 3 + k * 4) % 8), "von": [1.0, 0.75][int(n > 50)]}])
	for q in [["rampe", 0.4, 7.0], ["stufe", 0.4, 6.0], ["stufe_hoch", 0.4, 6.0], ["treppe", 0.4, -5.0], ["kies", 0.4, 5.7], ["geroell", 0.4, -4.8],
			["graben", 0.4, 4.2], ["luecke", 0.4, -6.4]]:
		for x0 in [-0.50, -0.62]:
			laeufe.append(["strecke", "Strecke " + q[0], 40.0, Vector3(q[1], 0, 0), {"ort": q[0], "x0": x0, "bis": q[2]}])
	laeufe.append(["strecke", "Strecke rampe schnell (wird von selbst langsamer)", 40.0, Vector3(1.0, 0, 0), {"ort": "rampe", "x0": -1.5, "bis": 7.0}])
	for q in [["balken", -7.5], ["rohr_dick", -7.5], ["luecke_breit", 3.0]]:
		laeufe.append(["sperre", "bleibt vor «%s» stehen" % q[0], 16.0, Vector3(0.4, 0, 0), {"ort": q[0], "x0": -0.5, "vor": q[1]}])
	for q in [[0.10, 0.0, 0.0, 0.0], [0.25, -20.0, 60.0, 0.0], [0.12, -10.0, 30.0, 0.06]]:
		laeufe.append(["hocke", "uebernimm() aus der Hocke %d cm" % int(q[0] * 100), 12.0, Vector3(0.4, 0, 0), {"hocke": q}])
	laeufe.append(["ohne", "Gegenprobe: ohne Regelung fällt er um", 6.0, Vector3.ZERO, {"stoss": Vector2(5, 0), "ts": 2.0}])


func _initialize() -> void:
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(300, 1, 300)
	cs.shape = bx
	cs.position = EBENE + Vector3(0, -0.5, 0)
	sb.add_child(cs)
	root.add_child(sb)
	var welt := Node3D.new()
	root.add_child(welt)
	GEL.build(welt)
	m = M.new()
	root.add_child(m)
	_liste()


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _neu() -> void:
	nr += 1
	t = 0.0
	if nr >= laeufe.size():
		for k in gruppe:
			var g: Array = gruppe[k]
			check(k, g[0] >= g[1] * float(g[3]), "%d von %d aufgefangen%s" % [g[0], g[1], g[2]])
		print("RoboterRobi-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobi-Test: " + "; ".join(errs))
		quit(0 if errs.is_empty() else 1)
		return
	var an: Dictionary = laeufe[nr][4]
	rng.seed = 2912 + nr
	w = {"kipp": 0.0, "summe": 0.0, "n": 0, "weg": Vector3.ZERO, "zeit": 0.0, "dreh": 0.0, "luft": 0.0, "luft_max": 0.0}
	m.space_rid = root.get_world_3d().space
	var at := Transform3D(Basis(), EBENE)
	if an.has("ort"):
		at.origin = Vector3(GEL.lane_x(an["ort"]) - 0.35 + float(an["x0"]), 0, float(GEL.SPUREN[an["ort"]]))
	m.build(at)
	b = B.new(m)
	b.stell_auf()
	if an.has("hocke"):
		_hocke(an["hocke"])
	if nr == 0:
		check("26 Antriebe", m.fk_order.size() == 26 and m.actuator_count() == 26, str(m.fk_order.size()))
		var oben: float = (m.frame_of(m.kopf_bi) * Vector3(0, 0.185, 0)).y
		check("rund 1.8 m gross", absf(oben - 1.8) < 0.05, "%.2f m, %.0f kg" % [oben, m.total_mass])


func _hocke(q: Array) -> void:
	"""another module holds him: legs in position mode, knees bent, trunk leaning, one foot a little ahead"""
	for s in [-1, 1]:
		var a: Array = m.bein_ik(s, Transform3D(Basis(), m.huefte(s) + Vector3(0.03 + s * float(q[3]), -(0.82 - float(q[0])), 0)))
		for k in range(6):
			m.set_target(m.TEILE_BEIN[k] + ("l" if s < 0 else "r"), a[k])
		m.bein[s]["art"] = "lage"
	m.set_target("tk", q[1])
	m.set_target("skl", q[2])
	m.set_target("skr", q[2])
	m.place(true)
	w["hocke"] = true


func _soll(l: Array) -> Vector3:
	if l[0] == "wechsel":
		var plan := [Vector3(1.0, 0, 0), Vector3(0.3, 0, 0), Vector3(-0.4, 0, 0), Vector3(0, 0.8, 0), Vector3(0, 0, 0.3), Vector3(0.8, -0.3, 0), Vector3.ZERO]
		return plan[clampi(int((t - AN) / 6.0), 0, plan.size() - 1)]
	return l[3]


func _physics_process(dt: float) -> bool:
	if nr < 0:
		_neu()
		return false
	if nr >= laeufe.size():
		return true
	var l: Array = laeufe[nr]
	var art: String = l[0]
	var an: Dictionary = l[4]
	t += dt
	if w.has("hocke"):
		m.step(dt)
		if t > 0.6:
			w["ok"] = b.uebernimm()
			w.erase("hocke")
			t = 0.0
		return false
	var ab: float = {"hocke": 4.0, "strecke": 1.0}.get(art, AN)
	var ende: float = float(l[2])
	var soll := _soll(l)
	b.gehen = soll != Vector3.ZERO and t > ab and (t < ende - 6.0 or an.has("ort"))
	b.soll_v = soll if b.gehen else Vector3.ZERO
	var rumpf: RigidBody3D = m.bodies[m.rumpf]["rb"]
	if an.has("stoss") and t > float(an["ts"]) and t <= float(an["ts"]) + 0.1:
		rumpf.apply_central_force(Vector3(an["stoss"].x, 0, an["stoss"].y) / 0.1)
	if an.has("stoerung"):
		rumpf.apply_central_force(Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * float(an["stoerung"]))
	b.step(dt)
	if art == "ohne":
		for s in [-1, 1]:
			m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	m.step(dt)
	_messen(dt, soll, ende)
	var x: float = m.com().x
	var da: bool = an.has("bis") and (x > float(an["bis"]) if float(an["bis"]) > 0 else x > float(an["bis"]))
	if t < ende and not b.umgefallen and not da:
		return false
	_auswerten(l, da)
	_neu()
	return false


func _messen(dt: float, soll: Vector3, ende: float) -> void:
	var k := rad_to_deg(m.frame_of(m.rumpf).basis.y.angle_to(Vector3.UP))
	w["kipp"] = maxf(w["kipp"], k)
	w["summe"] += k
	w["n"] += 1
	w["luft"] = 0.0 if m.fuss_kontakt(-1) or m.fuss_kontakt(1) else float(w["luft"]) + dt
	w["luft_max"] = maxf(w["luft_max"], w["luft"])
	if t > 6.0 and t < ende - 6.0:                             # eingeschwungen
		var bx: Vector3 = m.frame_of(m.becken).basis.x
		var gier := atan2(-bx.z, bx.x)
		w["weg"] += Basis(Vector3.UP, -gier) * m.com_tempo() * dt
		w["dreh"] += wrapf(gier - float(w.get("gier", gier)), -PI, PI)
		w["gier"] = gier
		w["zeit"] += dt
	if t > 2.0 and not w.has("fuesse"):
		w["fuesse"] = [b.sohle(-1), b.sohle(1)]


func _auswerten(l: Array, da: bool) -> void:
	var an: Dictionary = l[4]
	var mittel: float = float(w["summe"]) / maxf(1.0, w["n"])
	var detail := "%.1f s, %d Schritte, Rumpf max %.1f° mittel %.1f°" % [t, b.schritte, w["kipp"], mittel]
	var steht: bool = not b.umgefallen and b.phase == "stand"
	match l[0]:
		"steht":
			var weg := maxf(b.sohle(-1).distance_to(w["fuesse"][0]), b.sohle(1).distance_to(w["fuesse"][1]))
			check(l[1], steht and b.schritte == 0 and weg < 0.05 and float(w["kipp"]) < 3.0, detail + ", Füsse gerutscht %.1f cm" % (weg * 100))
		"geht":
			var ist: Vector3 = w["weg"] / maxf(0.1, w["zeit"])
			ist.y = float(w["dreh"]) / maxf(0.1, w["zeit"])
			var s: Vector3 = l[3]
			var genug := true
			for i in range(3):
				if absf(s[i]) > 0.01:
					genug = genug and ist[i] / s[i] > 0.85
			check(l[1], steht and genug and float(w["kipp"]) < 15.0 and mittel < 5.0 and float(w["luft_max"]) < 0.03,
					detail + ", Tempo %.2f / %.2f / %.2f, ohne Bodenkontakt höchstens %.0f ms" % [ist.x, ist.y, ist.z, float(w["luft_max"]) * 1000])
		"wechsel":
			check(l[1], steht and float(w["kipp"]) < 20.0, detail)
		"stoss":
			if not gruppe.has(l[1]):
				gruppe[l[1]] = [0, 0, "", an["von"]]
			gruppe[l[1]][1] += 1
			if steht:
				gruppe[l[1]][0] += 1
			else:
				gruppe[l[1]][2] += ", nicht: %.0f/%.0f bei %.2f s" % [an["stoss"].x, an["stoss"].y, an["ts"]]
		"strecke":
			check(l[1] + " ab %.2f" % an["x0"], da and not b.umgefallen, detail + ", x %.2f %s" % [m.com().x, b.grund])
		"sperre":
			check(l[1], steht and b.grund != "" and m.com().x < float(an["vor"]), detail + ", «%s», x %.2f" % [b.grund, m.com().x])
		"hocke":
			check(l[1], w.get("ok", false) and steht and b.schritte > 4 and absf(m.com().y - b.hoehe) < 0.05, detail + ", Schwerpunkt %.2f m" % m.com().y)
		"ohne":
			var vor: int = b.schritte
			b.gehen = true
			b.step(1.0 / 120.0)
			check(l[1], b.umgefallen, detail)
			check("nach dem Sturz: rechnet nichts mehr, uebernimm() lehnt ab", b.umgefallen and b.schritte == vor and not b.uebernimm() and b.umgefallen)
