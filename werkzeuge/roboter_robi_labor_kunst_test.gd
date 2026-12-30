extends "roboter_robi_labor_test.gd"
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi: Kunststücke im Labor» (Nr. robi-3): der Einbau, im echten Labor, ohne Bild. Rolle und Salto selbst prüft
## roboter_robi_kunst_test.gd. Geprüft wird hier:
##   · Knöpfe, Tasten (C Rolle, T Salto) und Controller (Back, L3); keine Taste ist doppelt belegt
##   · Salto ohne Power-Mode, andere Schwerkraft, Wand: er beginnt nicht und sagt warum; aus dem Gehen und Rennen hält er zuerst an
##   · Abbruch mitten drin (Neu aufstellen, Stopp, Power-Mode, Grösse, Festhalten, anderes Modell): die Antriebe sind danach nie gedrosselt
##   · dasselbe beim Aufstehen im Power-Mode (auch dort sind sie gedrosselt)
##   · ein absichtlich verpatzter Sprung und ein verpatzter Salto: er fällt und steht selbst wieder auf (Schalter aus: er bleibt liegen)
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_labor_kunst_test.gd" [-- --nur Abbruch]
## Ende: «RoboterRobiLaborKunst-Test OK» oder «SCRIPT ERROR: RoboterRobiLaborKunst-Test: …» (Exit-Code 0 / 1).


var direkt := []                       # each trick that was meant to work: straight onto the feet? (now and then one fails: then he gets up)


func _plan() -> void:
	name_ = "RoboterRobiLaborKunst-Test"
	_oeffnen()
	_plan_kunst()
	_plan_nein()
	_plan_abbruch()
	_plan_auf_abbruch()
	_plan_verpatzt()
	_plan_gross()
	dran("Quote", 0.1, func(): pass, func(): check("die meisten Kunststücke kommen ohne Aufstehen auf die Füsse", direkt.count(true) >= ceili(direkt.size() * 0.75), "%d von %d" % [direkt.count(true), direkt.size()]))


func _check_bau() -> void:
	var st = lab.steu
	check("keine Belegung doppelt", st.doppelt().is_empty(), str(st.doppelt()))
	var frei: Array = [KEY_ESCAPE, KEY_1, KEY_2, KEY_3, KEY_4, KEY_G, KEY_P, KEY_F, KEY_K, KEY_H, KEY_I]      # the keys of the lab itself
	check("die Tasten des Labors bleiben frei", RS.belegung()["tasten"].values().all(func(k): return not k in frei))
	for id in ["rolle", "salto"]:
		check("Knopf «%s» mit Skizze" % id, _knopf(id) != null and RL.SYMBOLE.textur(id, 24) != null)


func _knopf(id: String):
	for k in lab.sym_knoepfe():
		if str(k.get_meta("sym")) == id:
			return k
	return null


func antriebe_normal() -> bool:
	return is_equal_approx(m.stoss, 1.0) and is_equal_approx(m.stoss_kraft, 1.0)


func power(on: bool) -> void:
	lab.control({"do": "power", "on": on})


func fertig() -> bool:
	"""stands calmly again"""
	return b.zustand == "" and b.b != null and not b.b.umgefallen and str(b.b.phase) == "stand" and b._ruhe > 100.0


func _merke(_dt := 0.0) -> void:
	"""follows the trick: how far he turned, what the lab says"""
	if b.zustand == "kunst":
		merk["phi"] = maxf(float(merk.get("phi", 0.0)), absf(b._akt.phi))
		merk["direkt"] = b._akt.direkt
		if not merk.has("gerade"):
			merk["gerade"] = ["ell", "tz", "ay"].map(func(id): return winkel(id))
		if not merk.has("text"):
			merk["text"] = lab._move_text()
	elif merk.has("phi") and fertig():
		job["dauer"] = minf(float(job["dauer"]), jt)


func gelungen(name: String, titel: String) -> void:
	direkt.append(merk.get("direkt", false))
	check(name, steht() and float(merk.get("phi", 0.0)) > 300.0 and str(merk.get("text", "")).contains(titel) and b.mode == "" and antriebe_normal(),
			"%s%.0f° herum, %.1f s, «%s», %s" % ["" if merk.get("direkt", false) else "NICHT direkt, ", merk.get("phi", 0.0), jt, merk.get("text", ""), str(b.werte())])


func _plan_kunst() -> void:
	dran("Rolle Taste", 40.0, func():
		neu()
		taste(KEY_C, true)
		taste(KEY_C, false), func(): gelungen("Taste C: Rolle vorwärts, er steht wieder", "Rolle"), _merke)
	dran("Rolle verstellt", 40.0, func():
		neu()
		lab._sl["ell"]["sl"].value = 90.0
		lab._sl["tz"]["sl"].value = 40.0
		lab._sl["ay"]["sl"].value = -80.0, func():
		gelungen("Arm, Taille und Kopf von Hand verstellt: er rollt trotzdem", "Rolle")
		var w: Array = merk.get("gerade", [0.0, 0.0, 0.0])
		check("… er stellt sich zuerst gerade hin", absf(w[0] - 18.0) < 3.0 and absf(w[1]) < 3.0 and absf(w[2]) < 3.0, "Ellbogen %.0f°, Taille %.0f°, Kopf %.0f°" % w), func(_dt):
		if jt > 1.5 and not merk.has("los"):
			merk["los"] = true
			lab.pro_seiten.aktion("rolle")
		_merke())
	for g in ["gehen", "rennen"]:
		dran("Rolle aus " + g, 50.0, func():
			neu()
			m.root_xf = Transform3D(Basis(), Vector3(-9.0, 0, 0))
			lab.reset()
			lab.start_gang(g)
			b.tempo = 0.5 if g == "gehen" else 1.8
			lab.control({"do": "gang", "name": g, "drive": 1.0, "strafe": 0.0, "turn": 0.0}), func():
			gelungen("Rolle beim %s bestellt: er hält zuerst an" % ("Gehen" if g == "gehen" else "Rennen"), "Rolle")
			b.start_gang("gehen")
			lab.stop_all(), func(_dt):
			if jt > 3.5 and not merk.has("los"):
				merk["los"] = true
				merk["v"] = m.com_tempo().length()
				lab.pro_seiten.aktion("rolle")
			_merke())
	dran("Salto Controller", 40.0, func():
		neu()
		power(true)
		knopf(JOY_BUTTON_LEFT_STICK, true)
		knopf(JOY_BUTTON_LEFT_STICK, false), func(): gelungen("Power-Mode, L3: Salto, er steht wieder", "Salto"), _merke)
	dran("Rolle Power Controller", 40.0, func():
		neu()
		knopf(JOY_BUTTON_BACK, true)
		knopf(JOY_BUTTON_BACK, false), func():
		gelungen("Power-Mode, Back: Rolle, danach wieder volle Kraft", "Rolle")
		check("während der Rolle waren die Antriebe gedrosselt", merk.get("leise", false)), func(_dt):
		if b.zustand == "kunst" and not antriebe_normal():
			merk["leise"] = true
		_merke())
	dran("Anderes Kunststück", 40.0, func():
		neu()
		_knopf("rolle").pressed.emit(), func():
		gelungen("Knopf: Rolle; ein anderes Kunststück mittendrin ändert nichts", "Rolle")
		power(false), func(_dt):
		if b.zustand == "kunst" and b._akt.zeit > 0.8 and not merk.has("los"):
			merk["los"] = true
			_knopf("salto").pressed.emit()
			lab.start_ablauf("hochsprung")
		_merke())


func _nein(name: String, wort: String) -> void:
	check(name, steht() and b.zustand == "" and not merk.has("phi") and antriebe_normal() and lab.pro_seiten.zusatz_text().contains(wort) and not lab.pro_seiten.zusatz_text().contains("Springt nicht"), lab.pro_seiten.zusatz_text())


func _plan_nein() -> void:
	dran("Nein Salto", 7.0, func():
		lauf(Vector3(0, 1, 0)), func():
		_nein("Salto ohne Power-Mode: er geht weiter und sagt warum", "Power-Mode")
		check("… und geht wirklich weiter", b.mode == "gang" and b.laeuft() and weg().x > 1.2, "%.2f m" % weg().x), func(_dt):
		if jt > 1.0 and not merk.has("los"):
			merk["los"] = true
			taste(KEY_T, true)
			taste(KEY_T, false)
		_merke())
	dran("Nein Schwerkraft", 3.0, func():
		neu()
		power(true)
		lab.set_gravity(3.7), func():
		_nein("andere Schwerkraft: keine Rolle", "Schwerkraft")
		b._hinweis = ""
		lab.start_ablauf("salto")
		_nein("andere Schwerkraft: kein Salto", "Schwerkraft")
		lab.set_gravity(9.8), func(_dt):
		if jt > 1.0 and not merk.has("los"):
			merk["los"] = true
			lab.start_ablauf("rolle")
		_merke())
	dran("Schwerkraft wieder normal", 40.0, func():
		neu()
		lab.start_ablauf("rolle"), func():
		gelungen("Regler zurück auf 9.8: er rollt wieder", "Rolle")
		lab.set_gravity(9.81)
		power(false), _merke)
	dran("Nein Wand", 3.0, func():
		neu()
		var sb := StaticBody3D.new()
		sb.collision_layer = m.LAYER_GELAENDE
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(0.2, 2.5, 4.0)
		cs.shape = bx
		sb.add_child(cs)
		sb.position = m.root_xf.origin + Vector3(1.6, 1.25, 0)
		m.get_parent().add_child(sb)
		merk["mauer"] = sb
		lab.start_ablauf("rolle"), func():
		_nein("vor einer Wand keine Rolle", "Platz")
		merk["mauer"].free(), _merke)


func _abbruch(name: String, was: String, ab: float, tun: Callable, liegt: bool) -> void:
	"""in the Power-Mode, «ab» seconds into the trick: tun; right after that the drives are as usual, later he stands"""
	dran("Abbruch %s %s" % [was, name], 60.0, func():
		holen()
		neu()
		power(true)
		b.selbst_auf = true
		lab.start_ablauf(was), func():
		check("%s, Abbruch «%s»: Antriebe sofort wieder normal, er steht am Schluss" % [was, name], merk.get("normal", false) and (was == "salto" or merk.get("vorher", false)) and steht() and antriebe_normal() and merk.get("lag", false) == liegt,
				"%s, %.0f s, %s" % [str(merk), jt, str(b.werte())])
		if not is_equal_approx(m.g, 1.0):
			lab.control({"do": "groesse", "value": 1.0})
			holen()
		power(false), func(_dt):
		if b.zustand == "kunst" and b._akt.zeit > ab and not merk.has("los"):
			merk["los"] = jt
			merk["vorher"] = m.stoss < 0.99 and m.stoss_kraft < 0.99
			tun.call()
			holen()
		elif merk.has("los"):
			if b.zustand == "liegt":
				merk["lag"] = true
			if not merk.has("normal"):
				merk["normal"] = antriebe_normal() and b.zustand != "kunst"
			if jt > float(merk["los"]) + 1.5 and fertig():
				job["dauer"] = minf(float(job["dauer"]), jt))


func _plan_abbruch() -> void:
	_abbruch("Neu aufstellen", "rolle", 1.0, func(): lab.steu.aktion("neu"), false)
	_abbruch("Stopp", "rolle", 1.2, func(): lab.steu.aktion("stopp"), true)
	_abbruch("Power-Mode aus", "rolle", 0.7, func(): power(false), true)
	_abbruch("Power-Mode aus", "salto", 1.0, func(): power(false), true)
	_abbruch("Grösse 2 ×", "rolle", 1.0, func(): lab.control({"do": "groesse", "value": 2.0}), false)
	_abbruch("Modellwechsel", "rolle", 1.0, func():
		lab.control({"variante": "k4"})
		lab.control({"variante": "robi"}), false)
	_abbruch("Festhalten", "rolle", 1.0, func():
		lab.control({"do": "hold", "on": true})
		b.step(1.0 / 120.0)
		merk["normal"] = antriebe_normal()
		lab.control({"do": "hold", "on": false}), false)


func _plan_auf_abbruch() -> void:
	"""getting up in the Power-Mode also slows the drives down: broken off there they must be free again too"""
	for q in [["Neu aufstellen", func(): lab.steu.aktion("neu")], ["Grösse 2 ×", func(): lab.control({"do": "groesse", "value": 2.0})], ["Power-Mode aus", func(): power(false)]]:
		dran("Aufstehen, Abbruch " + q[0], 60.0, func():
			neu()
			power(true)
			b.selbst_auf = true
			lab.control({"do": "stoss", "von": "links", "kraft": 200.0}), func():
			check("Aufstehen im Power-Mode, Abbruch «%s»: Antriebe wieder normal, er steht" % q[0], merk.get("leise", false) and merk.get("normal", false) and steht() and antriebe_normal(), "%s, %.0f s, %s" % [str(merk), jt, str(b.werte())])
			if not is_equal_approx(m.g, 1.0):
				lab.control({"do": "groesse", "value": 1.0})
			power(false), func(_dt):
			if merk.has("los"):
				merk["normal"] = merk.get("normal", true) and antriebe_normal() if merk.get("n", 0) > 0 else true
				merk["n"] = 1
				if jt > float(merk["los"]) + 1.5 and fertig():
					job["dauer"] = minf(float(job["dauer"]), jt)
			elif b.zustand == "steht_auf" and not antriebe_normal() and b._auf.t > 0.3:
				merk["leise"] = true
				merk["los"] = jt
				q[1].call())


func _plan_verpatzt() -> void:
	for q in [["hochsprung", false], ["weitsprung", false], ["salto", true]]:
		dran("Verpatzt " + q[0], 60.0, func():
			neu()
			power(q[1])
			b.selbst_auf = true
			b.letzter_sprung = {}
			merk["n"] = b.stuerze
			lab.start_ablauf(q[0]), func():
			check("verpatzter %s (Stoss in der Luft): er fällt, das Labor sagt es, er steht selbst auf" % q[0], merk.get("stoss", false) and merk.get("lag", false) and steht() and b.stuerze == int(merk["n"]) + 1 and b.letzter_sprung.is_empty() and antriebe_normal(),
					"%.0f s, «%s», %s" % [jt, merk.get("text", ""), str(b.werte())]), func(_dt):
			_patzer()
			if merk.has("lag") and fertig():
				job["dauer"] = minf(float(job["dauer"]), jt))
		dran("Verpatzt danach " + q[0], 5.0, func(): lab.control({"do": "gang", "name": "gehen", "drive": 1.0, "strafe": 0.0, "turn": 0.0}), func():
			check("… und geht danach wieder", steht() and weg().length() > 0.8, "%.2f m" % weg().length()))
	dran("Verpatzt liegen", 9.0, func():
		neu()
		power(true)
		b.selbst_auf = false
		lab.start_ablauf("salto"), func():
		check("verpatzter Salto, Schalter «Steht selbst wieder auf» aus: er bleibt liegen, Antriebe normal", merk.get("stoss", false) and b.zustand == "liegt" and antriebe_normal() and lab._move_text().contains("Umgefallen"), str(b.werte()))
		b.selbst_auf = true
		neu(), func(_dt): _patzer())


func _patzer() -> void:
	"""a strong push from the side as soon as he is in the air"""
	if b.zustand in ["springt", "kunst"]:
		if not merk.has("stoss") and not m.fuss_kontakt(-1) and not m.fuss_kontakt(1):
			merk["stoss"] = true
			lab.control({"do": "stoss", "von": "links", "kraft": 150.0})
		elif b.zustand == "kunst" and not b._akt.direkt:
			merk["lag"] = true
	elif b.zustand in ["liegt", "steht_auf"]:
		merk["lag"] = true
	if merk.has("lag") and not merk.has("text"):
		merk["text"] = lab._move_text()


func _plan_gross() -> void:
	for q in [[2.0, "rolle", 300.0], [4.0, "salto", 300.0]]:
		dran("Grösse %d" % int(q[0]), 40.0 * sqrt(q[0]), func():
			lab.control({"do": "groesse", "value": q[0]})
			holen()
			neu()
			power(true)
			lab.start_ablauf(q[1]), func(): gelungen("%d ×: %s" % [int(q[0]), q[1]], "Rolle" if q[1] == "rolle" else "Salto"), _merke)
