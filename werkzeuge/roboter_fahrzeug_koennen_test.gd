extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor: Quad und Mover, Turbo und Sprung» (Nr. sim-68, 30.12.2026; roboter_fahrzeug_sprung.gd), ohne Bild. Geprüft:
##   · Können: jeder Wert aus koennen() (hinauf, drueber mit drueber_tiefe, weit) bei 1×, 2× und 4×, je 6 leicht gestörte Läufe nebeneinander,
##     alle müssen gelingen und auf den Rädern enden
##   · mit Auto-Power auf den Bahnen im Labor: Absatz hinauf (und die Mauer quer beim Quad, der Mover fährt aus eigener Kraft darüber)
##   · von Hand: im Stand hoch, aus der Fahrt nach vorne, landet auf den Rädern; ohne Power-Mode springt er nicht
##   · nur die Federbeine: ohne Bodenkontakt wirkt nichts ausser der Schwerkraft
##   · Turbo: deutlich schneller als Power allein, geht von selbst aus, lädt nach; volle Kurve bei jeder Lenkart: er dreht und kippt nicht
##   · Bedienfeld, Tasten T / J, Controller B / X, Steuerbefehle; der Wanderwagen hat nichts davon; danach ist alles wieder wie vorher
##   · umgebautes Fahrzeug: kein Eintrag für Auto-Power (die Werte sind für das Fahrzeug ab Werk gemessen)
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_koennen_test.gd" [-- --nur q4,koennen,2]
## Ende: «FahrzeugKoennen-Test OK» oder «SCRIPT ERROR: FahrzeugKoennen-Test: …» (Exit-Code 0 / 1).

const RL = preload("res://scripts/roboter_labor.gd")
const ARTEN := ["q4", "mover"]
const TEILE := ["koennen", "auto", "hand", "turbo", "feld"]
const LAEUFE := 6
const HZ := 120.0

var lab
var errs := []
var nur := []


func _initialize() -> void:
	for f in ["user://roboter_labor.json", "user://fahrzeug_steuerung.json"]:
		var p := ProjectSettings.globalize_path(f)
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	var a := OS.get_cmdline_user_args()
	var i := a.find("--nur")
	if i >= 0 and i + 1 < a.size():
		nur = Array(a[i + 1].split(","))
	_lauf.call_deferred()


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func dran(x: String, gruppe: Array) -> bool:
	return x in nur or not gruppe.any(func(q): return q in nur)


func _lauf() -> void:
	Engine.physics_ticks_per_second = int(HZ)
	Engine.max_physics_steps_per_frame = 8
	for i in 5:
		await process_frame
	if dran("koennen", TEILE):
		for v in ARTEN:
			if dran(v, ARTEN):
				for g in [1.0, 2.0, 4.0]:
					if dran(str(int(g)), ["1", "2", "4"]):
						await _koennen(v, g)
	RL.MODELL.raum_werte(root.find_world_3d().space, 1.0)
	if ["auto", "hand", "turbo", "feld"].any(func(x): return dran(x, TEILE)):
		var n = load("res://labor.tscn").instantiate()
		root.add_child(n)
		current_scene = n
		for i in 20:
			await process_frame
		lab = n.roboter
		for v in ARTEN:
			if not dran(v, ARTEN):
				continue
			lab.set_variante(v)
			await warte(0.5)
			for g in [1.0, 2.0, 4.0]:
				if not dran(str(int(g)), ["1", "2", "4"]):
					continue
				if dran("auto", TEILE):
					await _auto(v, g)
				if dran("hand", TEILE):
					await _hand(v, g)
				if dran("turbo", TEILE):
					await _turbo(v, g)
			lab.set_groesse(1.0)
			lab.set_power(false)
			if dran("feld", TEILE):
				await _feld(v)
		if dran("feld", TEILE) and dran("wagen", ARTEN):
			await _wagen()
	print("Dauer %.0f s" % (Time.get_ticks_msec() / 1000.0))
	if errs.is_empty():
		print("FahrzeugKoennen-Test OK")
	else:
		printerr("SCRIPT ERROR: FahrzeugKoennen-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)


# ==== das Können für Auto-Power ==================================================================================================
func platte(w: Node3D, groesse: Vector3, wo: Vector3) -> void:
	var h := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = groesse
	cs.shape = bs
	h.add_child(cs)
	h.collision_layer = 1
	h.collision_mask = 0
	var pm := PhysicsMaterial.new()
	pm.friction = 0.9
	h.physics_material_override = pm
	h.position = wo
	w.add_child(h)


func _koennen(v: String, g: float) -> void:
	"""alle Werte aus koennen() auf einmal: jeder Lauf in seiner eigenen Ebene"""
	var sp := root.find_world_3d().space
	RL.MODELL.raum_werte(sp, g)
	var L := []
	var k := 0
	for art in ["hinauf", "drueber", "weit"]:
		for j in LAEUFE:
			var w := Node3D.new()
			root.add_child(w)
			var r: Dictionary = RL.roboter_bauen(v, {}, w, null, false)
			RL.groesse_setzen(r["model"], r["bew"], r["anz"], r["ki"], g)
			r["model"].space_rid = sp
			var y := k * 60.0
			k += 1
			r["model"].set_power(true)
			r["bew"].m = r["model"]
			var kn: Dictionary = r["bew"].koennen()
			var mass := float(kn.get(art, 0.0))
			var tief := float(kn.get("drueber_tiefe", 0.0))
			if j == 0:
				ok("%s: %s ist eingetragen" % [v, art], mass > 0.0, "%.2f m" % mass)
			var h := {"art": art, "hoehe": mass, "tiefe": tief, "breite": mass, "abstand": 0.0}
			if art == "weit":
				platte(w, Vector3(20, 1, 8) * g, Vector3(-10 * g, y - 0.5 * g, 0))
				platte(w, Vector3(20, 1, 8) * g, Vector3((mass + 10) * g, y - 0.5 * g, 0))
			else:
				platte(w, Vector3(40, 1, 8) * g, Vector3(0, y - 0.5 * g, 0))
				var d := tief if art == "drueber" else 12.0
				platte(w, Vector3(d, mass, 8) * g, Vector3(d * 0.5 * g, y + mass * 0.5 * g, 0))
			# (gestört: ± 4 cm im Abstand, ± 3° in der Richtung)
			var x: float = -r["bew"].koennen_abstand(art, h) + (j - (LAEUFE - 1) * 0.5) * 0.016
			r["model"].build(Transform3D(Basis(Vector3.UP, sin(j * 2.1) * 0.05), Vector3(x * g, y, j * 0.02 * g)), {})
			r["bew"].set_power(true)
			L.append({"r": r, "w": w, "h": h, "y": y, "art": art, "oben": 1.0})
	await physics_frame
	for t in int(4.6 * HZ * sqrt(g)):
		await physics_frame
		for e in L:
			var b = e["r"]["bew"]
			b.cmd = Vector3.ZERO
			if t == int(0.6 * HZ * sqrt(g)) and not b.koennen_start(e["art"], e["h"]):
				e["nein"] = true
			b.step(1.0 / HZ)
			e["r"]["model"].step(1.0 / HZ)
			e["oben"] = minf(e["oben"], e["r"]["model"].body_xf().basis.y.y)
	for art in ["hinauf", "drueber", "weit"]:
		var gut := 0
		var was := []
		for e in L:
			if e["art"] != art:
				continue
			var m = e["r"]["model"]
			var p: Vector3 = (m.body_xf().origin - Vector3(0, e["y"], 0)) / g
			var h: Dictionary = e["h"]
			var da: bool = p.x > 0.3 and p.y > float(h["hoehe"]) + 0.15 if art == "hinauf" else (p.x > float(h["tiefe"]) + 0.3 if art == "drueber" else p.x > float(h["breite"]) and p.y > 0.0)
			if da and m.kontakte >= m.raeder.size() - 1 and float(e["oben"]) > 0.7 and not e.has("nein") and not e["r"]["bew"].koennen_laeuft():
				gut += 1
			was.append("%.2f/%.2f" % [p.x, p.y])
		ok("%s %d×: %s in %d von %d Läufen" % [v, int(g), art, gut, LAEUFE], gut == LAEUFE, " ".join(was))
	for e in L:
		e["w"].free()
	await process_frame


# ==== von Hand im Labor ==========================================================================================================
func warte(s: float) -> void:
	for i in int(s * HZ):
		await physics_frame


func hin(g: float, power := true, gang := "auto") -> void:
	lab.stop_all()
	lab.set_power(power)
	lab.set_groesse(g)
	lab.bew.gang = gang
	lab.reset()
	if lab.world.get_node_or_null("test_ebene") == null:
		platte(lab.world, Vector3(400, 1, 400), Vector3(0, 99.5, 0))      # (im Labor stehen die Bahnen im Weg)
		lab.world.get_child(-1).name = "test_ebene"
	lab.model.root_xf = Transform3D(Basis(), Vector3(0, 100, 0))
	lab.model.place(true)
	await warte(1.2 * sqrt(g))


func _auto(v: String, g: float) -> void:
	"""die Bahnen zum Ausprobieren: er fährt vorwärts, den Rest macht Auto-Power"""
	for bahn in (["ap_absatz", "ap_quer"] if v == "q4" else ["ap_absatz"]):
		await hin(g, false)
		lab.auto = lab.AUTOPOWER.new()
		lab.auto.lab = lab
		lab.set_autopower(true)
		lab.ap_hinstellen(bahn)
		await warte(0.6 * sqrt(g))
		lab.manual = Vector3(0, 1, 0)
		var mit := false
		var oben := 1.0
		for i in int(20.0 * HZ * sqrt(g)):
			await physics_frame
			mit = mit or lab.power
			oben = minf(oben, lab.model.body_xf().basis.y.y)
			if lab.auto.zustand == "steht" or (mit and lab.auto.zustand == "frei" and not lab.power and lab.auto.bezug().origin.x > 0.6):
				break
		var p: Vector3 = lab.auto.bezug().origin
		ok("%s %d×, Auto-Power «%s»: Power an, Sprung, Power aus" % [v, int(g), bahn], mit and not lab.power and p.x > 0.6 and oben > 0.7 and lab.auto.gescheitert == 0,
				"%.2v, %s, %d Versuche, am schrägsten %.0f°" % [p, lab.auto.zustand, lab.auto.versuche, rad_to_deg(acos(oben))])
		lab.set_autopower(false)
	lab.stop_all()


func _springt(v: String, g: float, vor: bool) -> void:
	await hin(g)
	var m = lab.model
	if vor:
		lab.manual = Vector3(0, 1, 0)
		await warte(1.0 * sqrt(g))
	lab.spezial()
	var S = lab.bew.sprung
	ok("%s %d×: springt ab" % [v, int(g)], S.laeuft())
	var fremd := 0.0                                           # m/s² ausser der Schwerkraft, solange kein Rad den Boden berührt
	var v0 := Vector3.ZERO
	var frei := 0
	var oben := 1.0
	for i in int(3.0 * HZ * sqrt(g)):
		await physics_frame
		var v1: Vector3 = m.chassis.linear_velocity
		frei = frei + 1 if S.teil == "luft" and m.kontakte == 0 else 0
		if frei > 3:
			fremd = maxf(fremd, ((v1 - v0) * HZ + Vector3(0, 9.81, 0)).length())
		v0 = v1
		oben = minf(oben, m.body_xf().basis.y.y)
		if not S.laeuft():
			break
	lab.manual = Vector3.ZERO
	await warte(0.8 * sqrt(g))
	ok("%s %d×: %s, landet auf den Rädern" % [v, int(g), "nach vorne" if vor else "hoch"], not S.laeuft() and S.hoch > 0.3 and (S.weit > 1.0 if vor else S.weit < 0.5) and oben > 0.7 and m.kontakte >= m.raeder.size() - 1,
			"hoch %.2f m, weit %.2f m, am schrägsten %.0f°" % [S.hoch * g, S.weit * g, rad_to_deg(acos(oben))])
	ok("%s %d×: in der Luft wirkt nur die Schwerkraft" % [v, int(g)], fremd < 0.3, "%.2f m/s²" % fremd)
	ok("%s %d×: danach sind die Federbeine wieder nur Federn" % [v, int(g)], m.bein_kraft.is_empty() and m.bein_tiefer == 0.0 and m.bein_aus == 0.0 and m.bein_brems == 1.0 and m.turbo_v == 0.0)


func _hand(v: String, g: float) -> void:
	print("== %s %d×, von Hand" % [v, int(g)])
	if g == 1.0:
		await hin(g, false)
		lab.spezial()
		lab.turbo()
		ok(v + " ohne Power-Mode: kein Sprung, kein Turbo", not lab.bew.sprung.laeuft() and lab.bew.sprung.turbo_t == 0.0)
	await _springt(v, g, false)
	await _springt(v, g, true)


func _turbo(v: String, g: float) -> void:
	print("== %s %d×, Turbo" % [v, int(g)])
	await hin(g)
	var m = lab.model
	var S = lab.bew.sprung
	lab.manual = Vector3(0, 1, 0)
	await warte(1.5 * sqrt(g))
	var v0: float = m.tempo_echt()
	lab.turbo()
	ok("%s %d×: Turbo an" % [v, int(g)], S.turbo_t > 0.0)
	var am := 0.0
	var dauer := 0.0
	while S.turbo_t > 0.0 and dauer < 4.0 * sqrt(g):
		await physics_frame
		dauer += 1.0 / HZ
		am = maxf(am, m.tempo_echt())
	ok("%s %d×: deutlich schneller als Power allein, geht von selbst aus" % [v, int(g)], am > v0 * 1.4 and dauer < 2.5 * sqrt(g), "%.1f → %.1f m/s, %.1f s" % [v0, am, dauer])
	lab.turbo()
	ok("%s %d×: lädt zuerst nach" % [v, int(g)], S.turbo_t == 0.0)
	await warte(1.2 * sqrt(g))
	ok("%s %d×: danach wieder das Tempo von vorher" % [v, int(g)], absf(m.tempo_echt() - v0) < 0.15 * v0, "%.1f m/s" % m.tempo_echt())
	for gang in (["auto"] if g == 2.0 else ["auto", "panzer", "allrad"]):
		await hin(g, true, gang)
		S.pause_t = 0.0
		lab.manual = Vector3(0, 1, 0)
		await warte(0.8 * sqrt(g))
		lab.turbo()
		await warte(0.6 * sqrt(g))
		var r0: Vector3 = m.body_xf().basis.x
		lab.manual = Vector3(0, 1, 1)
		var kipp := 90.0
		var oben := 1.0
		for i in int(0.9 * HZ * sqrt(g)):
			await physics_frame
			if m.kontakte == m.raeder.size():                       # (der Kippwinkel rechnet nur mit den Rädern am Boden)
				kipp = minf(kipp, m.kipp_winkel)
			oben = minf(oben, m.body_xf().basis.y.y)
		var dreh := rad_to_deg(r0.signed_angle_to(m.body_xf().basis.x, Vector3.UP))
		ok("%s %d×, %s: volle Kurve im Turbo, dreht und kippt nicht" % [v, int(g), gang], dreh > 20.0 and kipp > 10.0 and oben > 0.97,
				"%.0f° gedreht, Kippwinkel mindestens %.0f°, geneigt höchstens %.0f°" % [dreh, kipp, rad_to_deg(acos(oben))])
	lab.stop_all()


# ==== Bedienfeld und Tasten ========================================================================================================
func taste(k: int) -> void:
	for d in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.pressed = d
		lab._input(e)


func knopf(b: int) -> void:
	for d in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = d
		lab._input(e)


func _feld(v: String) -> void:
	print("== %s, Bedienfeld und Tasten" % v)
	await hin(1.0)
	var S = lab.bew.sprung
	var tb: Button = lab._w.get("turbo_btn")
	var sb: Button = lab._w.get("spezial_btn")
	ok(v + ": Knöpfe Turbo und Springen mit Symbol", tb != null and sb != null and tb.icon != null and sb.icon != null)
	for weg in [["Knopf", func(): lab._w["turbo_btn"].pressed.emit()], ["Taste T", func(): taste(KEY_T)], ["Controller B", func(): knopf(JOY_BUTTON_B)], ["Steuerbefehl", func(): lab.control({"do": "turbo"})]]:
		S.pause_t = 0.0
		weg[1].call()
		ok("%s: Turbo mit %s" % [v, weg[0]], S.turbo_t > 0.0)
		lab.stop_all()
		ok("%s: Stopp beendet den Turbo" % v, S.turbo_t == 0.0 and lab.model.turbo_v == 0.0)
		await hin(1.0)
	for weg in [["Knopf", func(): lab._w["spezial_btn"].pressed.emit()], ["Taste J", func(): taste(KEY_J)], ["Controller X", func(): knopf(JOY_BUTTON_X)], ["Steuerbefehl", func(): lab.control({"do": "spezial"})]]:
		weg[1].call()
		ok("%s: Springen mit %s" % [v, weg[0]], S.laeuft())
		lab.stop_all()
		ok("%s: Stopp vor dem Absprung" % v, not S.laeuft() and lab.model.bein_tiefer == 0.0)
		await hin(1.0)
	S.pause_t = 0.0
	lab.turbo()
	lab.set_power(false)
	ok(v + ": Power-Mode aus beendet den Turbo", S.turbo_t == 0.0 and lab.model.flott() == 1.0)
	var alt: float = lab.model.p["rad_d"]
	lab.model.p["rad_d"] = 0.5
	ok(v + ": umgebaut kein Eintrag für Auto-Power", (lab.bew.koennen() as Dictionary).is_empty())
	lab.model.p["rad_d"] = alt
	ok(v + ": ab Werk mit Eintrag", (lab.bew.koennen() as Dictionary).has("hinauf"))


func _wagen() -> void:
	print("== Wanderwagen bleibt, wie er ist")
	lab.set_variante("wagen")
	await warte(0.5)
	lab.set_power(true)
	taste(KEY_T)
	taste(KEY_J)
	ok("Wanderwagen: keine neuen Knöpfe, Tasten ohne Wirkung", not lab._w.has("turbo_btn") and not lab._w.has("spezial_btn") and lab.bew.sprung.turbo_t == 0.0 and not lab.bew.sprung.laeuft() and (lab.bew.koennen() as Dictionary).is_empty())
	lab.set_power(false)
