extends SceneTree
## Klettern und Brücke (Gameplay G1 / G3, Besitzer 24.12.2026), mit der echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_klettern_test.gd" -- --no-update --no-tour
## Kapitel 2, G1: Springtaste an der Felsstufe klettert, im Anlauf greift man sie aus der Luft; weg von der Kante = ein normaler
##   Sprung; aus der Luft ohne Absacken, auch mit 9 Bildern/s; Riegelwand, Gatter und Felssims (nicht eingetragen) lassen sich NICHT erklettern - das Rätsel mit Maggie bleibt.
## Kapitel 2, G3: rennen und gehen ohne Halt = hinüber mit «Brücken-Sprinter», die Bretter fallen dabei hinter der Figur; stehen
##   bleiben = am Brett hängen, hochziehen, weiter (ohne Abzeichen); loslassen = Checkpoint, die Brücke steht wieder; Kindermodus:
##   die Bretter halten bis zum Film; Maggie bleibt auf Brettern, die noch hängen.
## Kapitel 4: ohne eingehängtes Seil klettert weder Aktion noch Springen noch ein Sprung im Anlauf, überall vor der Stufe.
## Ende: «Kletter-Test OK» oder «SCRIPT ERROR: Kletter-Test: …».

var errs: Array = []
var m = null
var k = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was + "  " + JSON.stringify(k.figur.info() if k != null and k.figur != null else {}))


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await process_frame
		t += root.get_process_delta_time() / maxf(Engine.time_scale, 0.01)
	return cond.call()


func sq() -> Vector2:
	return k.par.sq_von(k.figur.pos())


func zst() -> String:
	return str(k.figur.zustand)


func start(kap: int, szene: String) -> bool:
	if k != null and k.running:
		c({"do": "stop"})
		await _warte(1.0)
	c({"do": "start", "kapitel": kap, "rolle": "sohn", "name": "Test", "figur_test": true, "kette": false})
	await _bis(func(): return m.kit != null and m.kit.running and str(m.kit.phase) in ["spiel", "film"], 90.0)
	k = m.kit
	return await zu(szene)


func zu(szene: String) -> bool:
	c({"do": "szene", "value": szene})
	for i in range(8):
		await _warte(0.3)
		if k.phase == "film":
			c({"do": "skip"})
		elif k.phase == "spiel" and k.schritt.has("ziel"):
			return true
	return false


func stelle(s: float, q: float, nach: Vector2, tempo := 0.0) -> void:
	"""at [s, q], looking towards nach [s, q]"""
	c({"do": "setzen", "s": s, "q": q})
	var d: Vector3 = k.par.welt(nach.x, nach.y) - k.par.welt(s, q)
	k.figur.a.heading = atan2(-d.x, -d.z)
	k.figur.a.rotation.y = k.figur.a.heading
	await _warte(0.4)
	k.figur.a.cur_speed = tempo


func lauf(s: float, q: float, run := true, sprung := false, secs := 1.0) -> void:
	var w: Vector3 = k.par.welt(s, q)
	c({"do": "eingabe", "ziel": [w.x, w.z], "run": run, "sprung": sprung, "s": secs})


func seit(n: int) -> Array:
	"""the states since the log had n entries"""
	return k.figur.log_.slice(n).map(func(e): return str(e[1]))


func sprung(s: float, q: float, nach: Vector2, anlauf: bool) -> Array:
	"""a jump towards nach: from the stand, or with a run-up of a running figure - the states it went through"""
	await stelle(s, q, nach)
	k.figur.log_.clear()
	if anlauf:                                             # (the flight itself: the take-off does not hang on the frame rate)
		k.figur.a.cur_speed = 3.4
		k.figur._springen(Vector2.ZERO)
	else:
		c({"do": "eingabe", "sprung": true, "s": 0.15})
	await _bis(func(): return zst() != "boden", 1.0)
	await _bis(func(): return zst() == "boden", 5.0)
	await _warte(0.2)
	return seit(0)


func _lauf() -> void:
	load("res://scripts/figur_paket.gd").mode = "an"       # (the figure with its skeleton, like on the devices)
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	await _k2_kanten()
	await _k2_bruecke()
	await _k4_haken()
	_ende()


func _haende() -> Array:
	"""the height of both hands (world): the bones of the figure, without a skeleton the joints"""
	var fg = k.figur.a.fig
	var o := []
	for i in range(2):
		var b: String = fg.IK_HAND["h%d" % i][2] if fg != null and fg.get("skel") != null else ""
		if b != "" and fg._bi.has(b):
			o.append((fg.skel.global_transform * fg.skel.get_bone_global_pose(fg._bi[b]).origin).y)
	return o


func _griff_ohne_sacken(ms: int) -> void:
	"""grabbed in the air and pulled up at once: from the last picture in the air to the top the feet-point, the hips and the
	hands never sink (the hands may come down onto the edge); ms = extra time per picture"""
	await stelle(23.2, 1.0, Vector2(26.0, 1.0))
	var f = k.figur
	f.log_.clear()
	f.a.cur_speed = 3.4
	f._springen(Vector2.ZERO)
	var kante: float = k.par.top_welt("stufe")
	var luft := []                                         # the last picture in the air: [feet, hips, hands]
	var sack := [0.0, 0.0, 0.0]                             # how far below that they came
	var gegriffen := -1.0                                  # s until both hands hold the edge
	var bilder := 0
	var t := 0.0
	while t < 6.0:
		await process_frame
		t += root.get_process_delta_time()
		if ms > 0:
			OS.delay_msec(ms)
		var h := _haende()
		var jetzt := [f.pos().y, (f.a.hips as Node3D).global_position.y, h.min() if not h.is_empty() else 0.0]
		if zst() == "luft":
			luft = jetzt
		elif zst() == "klettern" and not luft.is_empty():
			bilder += 1
			if gegriffen < 0.0 and h.size() == 2 and absf(h[0] - kante) < 0.12 and absf(h[1] - kante) < 0.12:
				gegriffen = float(f.t)
			if gegriffen >= 0.0 and float(f.t) < float(f.akt["dauer"]) * 0.5:   # (the bone is the wrist, a little under the palm)
				sack[2] = maxf(sack[2], kante - 0.06 - float(jetzt[2]))
			for i in range(2):
				sack[i] = maxf(sack[i], float(luft[i]) - float(jetzt[i]))
			if float(f.t) < float(f.akt["dauer"]) * 0.5:
				sack[2] = maxf(sack[2], minf(float(luft[2]), kante) - float(jetzt[2]))
		elif zst() == "boden" and t > 0.3:
			break
	var wie := "%d Bilder, tiefer: Füsse %.2f, Hüfte %.2f, Hände %.2f m, Hände an der Kante nach %.2f s" % [bilder, sack[0], sack[1], sack[2], gegriffen]
	pruef(bilder > 2 and _haende().size() == 2, "Luftgriff (+%d ms je Bild): mit Skelett gemessen" % ms)
	pruef(sack[0] < 0.03 and sack[1] < 0.06 and sack[2] < 0.08, "Luftgriff (+%d ms je Bild): sackt nicht ab (%s)" % [ms, wie])
	pruef(gegriffen >= 0.0 and gegriffen < 0.3, "Luftgriff (+%d ms je Bild): die Hände halten gleich die Kante (%s)" % [ms, wie])
	pruef(absf(f.pos().y - kante) < 0.05, "Luftgriff (+%d ms je Bild): oben" % ms)


func _k2_kanten() -> void:
	pruef(await start(2, "s02_schlucht"), "Kapitel 2 läuft")
	c({"do": "frei", "on": true})
	var oben: float = k.par.top_welt("stufe")
	# part 1: the jump button right at the edge
	var z := await sprung(24.4, 0.0, Vector2(26.0, 0.0), false)
	pruef("klettern" in z and not "luft" in z and absf(k.figur.pos().y - oben) < 0.2, "Felsstufe: Springtaste klettert (%s)" % str(z))
	# part 2: with a run-up the hands grab it in the air
	z = await sprung(23.2, 1.0, Vector2(26.0, 1.0), true)
	pruef("luft" in z and "klettern" in z and absf(k.figur.pos().y - oben) < 0.2, "Felsstufe: im Anlauf aus der Luft gegriffen (%s)" % str(z))
	for ms in [0, 110]:                                    # (110 ms a frame: the pictures of the HP, 25.12.2026)
		await _griff_ohne_sacken(ms)
	# away from it / from further away: a normal jump
	z = await sprung(24.4, 0.0, Vector2(22.0, 0.0), false)
	pruef("luft" in z and not "klettern" in z, "Felsstufe im Rücken: normaler Sprung (%s)" % str(z))
	z = await sprung(22.6, 0.0, Vector2(26.0, 0.0), false)
	pruef("luft" in z and not "klettern" in z, "2,4 m vor der Felsstufe: normaler Sprung (%s)" % str(z))
	# not registered: wall, gate, ledge - no way past the puzzle
	for w in [[36.2, 3.0, 37.0, 3.0, "Riegelwand"], [36.2, -2.5, 37.0, -2.5, "Riegelwand links"], [36.4, 0.8, 37.0, 0.8, "Gatter"],
			[34.2, -5.6, 35.6, -5.6, "Felssims"], [35.65, -4.2, 35.65, -5.6, "Felssims von der Seite"]]:
		for anlauf in [false, true]:
			var von := Vector2(float(w[0]), float(w[1]))
			var nach := Vector2(float(w[2]), float(w[3]))
			if anlauf:
				von -= (nach - von).normalized() * 0.6
			z = await sprung(von.x, von.y, nach, anlauf)
			var hoch: float = k.figur.pos().y - k.par.welt(von.x, von.y).y
			pruef(not "klettern" in z and sq().x < 36.9 and hoch < 0.7, "%s%s: nicht zu erklettern (%s, s %.2f, %.2f m höher)" % [w[4], " mit Anlauf" if anlauf else "", str(z), sq().x, hoch])
	c({"do": "frei", "on": false})


func _gefallen() -> int:
	return k.par._planken.filter(func(p): return p[2] != null and bool(p[4])).size()


func _an_bruecke() -> void:
	k.merker.clear()
	k.abzeichen.clear()
	pruef(await zu("s06_bruecke") and _gefallen() == 0, "Hängebrücke: steht ganz (%d Bretter)" % k.par._planken.size())
	await stelle(54.0, 6.4, Vector2(54.0, 0.0))


func _hinueber(run: bool) -> Dictionary:
	"""across without stopping; what was seen on the way"""
	await _an_bruecke()
	k.figur.log_.clear()
	var o := {"gefallen": 0, "vorn": 0, "maggie": true, "abstand": 99.0}
	var t := 0.0
	while k.phase == "spiel" and t < 12.0:
		lauf(54.0, -2.0, run, false, 0.5)
		await process_frame
		t += root.get_process_delta_time()
		if k.phase != "spiel":
			break                                          # (the film lets the rest fall)
		o["gefallen"] = _gefallen()
		for p in k.par._planken:
			if p[2] != null and bool(p[4]):
				o["abstand"] = minf(float(o["abstand"]), float(p[0]) - sq().y)
				if float(p[0]) < sq().y:
					o["vorn"] += 1
		if k.par.bruecke.laeuft and k.hund != null and k.hund.hund != null:
			if absf(k.hund.VL(k.hund.hund.global_position).y - float(k.par.dinge["bruecke"]["top"])) > 0.1:
				o["maggie"] = false
	o["film"] = k.phase == "film"
	o["log"] = seit(0)
	return o


func _k2_bruecke() -> void:
	for run in [true, false]:
		var wie := "rennen" if run else "gehen"
		var o := await _hinueber(run)
		pruef(bool(o["film"]) and not "haengen" in o["log"], "Brücke, %s: hinüber ohne Sturz, dann der Film (%s)" % [wie, str(o)])
		pruef(int(o["gefallen"]) >= 3 and int(o["vorn"]) == 0, "Brücke, %s: %d Bretter fallen, alle hinter der Figur (nächstes %.1f m)" % [wie, int(o["gefallen"]), float(o["abstand"])])
		pruef(bool(o["maggie"]), "Brücke, %s: Maggie bleibt auf den Brettern" % wie)
		var ok: bool = await _bis(func(): return not k.qte.is_empty(), 6.0)
		pruef(ok and str(k.hund.modus) in ["getragen", "oben"], "Brücke, %s: Film mit Maggies Sprung und Greifen" % wie)
		c({"do": "skip"})
		await _bis(func(): return k.phase == "spiel", 4.0)
		await _warte(0.3)
		pruef(k.abzeichen.has("bruecken_sprinter") and str(k.checkpoint_id) == "steinmann", "Brücke, %s: «Brücken-Sprinter» und Checkpoint" % wie)
	# too slow: stopping on the bridge
	await _an_bruecke()
	k.figur.log_.clear()
	while sq().y > 3.4 and k.phase == "spiel":
		lauf(54.0, -2.0, true, false, 0.3)
		await process_frame
	c({"do": "eingabe", "mv": [0, 0], "s": 9.0})
	var ok2: bool = await _bis(func(): return zst() == "haengen", 6.0)
	pruef(ok2, "Brücke, stehen geblieben: hängt am Brett")
	await _bis(func(): return float(k.figur.t) > 0.3, 1.0)
	var q0 := sq().y
	for i in range(8):
		if zst() != "haengen":
			break
		c({"do": "eingabe", "sprung": true, "s": 0.08})
		await _warte(0.12)
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	ok2 = await _bis(func(): return zst() == "boden", 4.0)
	await _warte(0.2)
	pruef(ok2 and k.par.ding_bei(k.figur.pos()) == "bruecke" and sq().y < q0, "Brücke: hochgezogen, steht auf dem nächsten Brett (q %.2f, hing bei %.2f)" % [sq().y, q0])
	var t := 0.0
	while k.phase == "spiel" and t < 8.0:
		lauf(54.0, -2.0, true, false, 0.5)
		await process_frame
		t += root.get_process_delta_time()
	pruef(k.phase == "film" and k.par.bruecke.stuerze == 1, "Brücke: danach weiter hinüber (%d× gehangen)" % k.par.bruecke.stuerze)
	c({"do": "skip"})
	await _bis(func(): return k.phase == "spiel", 4.0)
	pruef(not k.abzeichen.has("bruecken_sprinter"), "Brücke: gehangen = kein «Brücken-Sprinter»")
	# letting go: back to the checkpoint, the bridge whole again
	await _an_bruecke()
	k.checkpoint_setzen("fund")
	while sq().y > 3.4 and k.phase == "spiel":
		lauf(54.0, -2.0, true, false, 0.3)
		await process_frame
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	await _bis(func(): return zst() == "haengen", 6.0)
	ok2 = await _bis(func(): return zst() == "boden" and sq().distance_to(Vector2(46.2, 5.0)) < 1.0, 9.0)
	await _warte(0.3)
	pruef(ok2 and _gefallen() == 0 and not k.par.bruecke.laeuft, "Brücke, losgelassen: am Checkpoint, die Brücke steht wieder ganz")
	pruef(str(k.hund.modus) == "folgen", "Maggie folgt wieder")
	# children's mode: the planks hold until the film
	k.kinder = true
	k.figur.kinder = true
	var o2 := await _hinueber(false)
	pruef(bool(o2["film"]) and int(o2["gefallen"]) == 0, "Brücke, Kindermodus: die Bretter halten bis zum Film")
	k.kinder = false
	k.figur.kinder = false


func _k4_haken() -> void:
	pruef(await start(4, "s04_seil"), "Kapitel 4 läuft, am Seil")
	c({"do": "frei", "on": true})
	for i in range(3):
		var vorn := 23.6 + 4.0 * i                         # the front of the step
		var st := "stufe%d" % (i + 1)
		var oben: float = k.par.top_welt(st)
		for s in [vorn - 1.0, vorn - 0.6, vorn - 0.35, vorn - 0.31]:
			for q in [0.0, 1.0, -1.3]:
				var w: Vector3 = k.par.welt(s, q)
				var art := str(k.par.aktion_bei(w).get("art", ""))
				if art == "kante" or k.par.kante_bei(w, k.par.welt(s + 1.0, q) - w, 0.9) != "":
					pruef(false, "%s: ohne Seil zu erklettern bei s %.2f q %.1f" % [st, s, q])
		var z := await sprung(vorn - 0.35, 0.0, Vector2(vorn + 1.0, 0.0), false)
		pruef(not "klettern" in z and k.figur.pos().y < oben - 0.8, "%s ohne Seil: Springtaste klettert nicht (%s)" % [st, str(z)])
		z = await sprung(vorn - 1.0, 0.0, Vector2(vorn + 1.0, 0.0), true)
		pruef(not "klettern" in z and k.figur.pos().y < oben - 0.8, "%s ohne Seil: auch im Anlauf nicht (%s)" % [st, str(z)])
		await stelle(vorn - 0.32, 0.0, Vector2(vorn + 1.0, 0.0))
		c({"do": "eingabe", "aktion": true, "s": 0.15})
		await _warte(0.4)
		pruef(zst() == "boden" and k.erledigt.has("haken%d" % (i + 1)), "%s: Aktion direkt an der Kante hängt zuerst ein" % st)
		if i == 1:
			z = await sprung(vorn - 1.0, 0.0, Vector2(vorn + 1.0, 0.0), true)
		else:
			z = await sprung(vorn - 0.35, 0.0, Vector2(vorn + 1.0, 0.0), false)
		pruef("klettern" in z and absf(k.figur.pos().y - oben) < 0.2, "%s eingehängt: hochgeklettert (%s)" % [st, str(z)])


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("Kletter-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Kletter-Test: " + str(e))
		quit(1)
