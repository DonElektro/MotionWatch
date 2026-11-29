extends SceneTree
## Kapitel 4 «Nebel im Couloir»: die Hilfe im Nebel (Besitzer 29.11.2026: «nicht ganz klar, wo es im Nebel durchgeht»),
## mit der echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k4_nebel_test.gd" -- --no-update --no-tour
## Stufe 1 (Gelände): Steinmannli, weiss-rot-weisse Marken, Lias Trittspuren; der Nebel lichtet sich ab und zu kurz.
## Von typischen Fehlstellen aus (die Lauf-Analyse: unten aus dem Couloir hinaus zum See, seitlich an der Wand stehen):
##   A s02 bergab aus dem Couloir: Blinki meldet es nach wenigen Sekunden, das Licht kommt sofort - ihm nach findet man Lia
##   B s03 an der Wand, ohne Fortschritt: nach ~18 s Blinki mit dem Kurs in Grad, nach ~30 s führt Maggie (Spur, voraus,
##     wartet, bellt) - ihr nach kommt man zu den Felsstufen
##   C s02 im Kindermodus, Wärmebild aus: alles nach der halben Zeit (Hinweis, Maggie bellt oben bei Lia, das Licht)
##   D s05 am Stahlseil (Kindermodus): das Seil glänzt, das Auge des nächsten Ankers blinkt
## Ende: «K4-Nebel-Test OK» oder «SCRIPT ERROR: K4-Nebel-Test: …».

var errs: Array = []
var m = null
var k = null
var subs: Array = []                 # [uhr, text] of every new subtitle


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func info() -> Dictionary:
	return c({"do": "info"}).get("kit", {})


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was + "  " + JSON.stringify(k.par.sq_von(k.figur.pos()) if k != null else ""))


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		_subs()
		t += 0.1
	return cond.call()


func _subs() -> void:
	var t: String = k.hud._sub.text if k != null and k.hud != null and k.hud._sub != null else ""
	if t != "" and (subs.is_empty() or str(subs[-1][1]) != t):
		subs.append([k.uhr, t])


func gesagt_seit(t0: float, teil: String) -> float:
	"""seconds after t0 when a subtitle containing «teil» came, -1 = never"""
	for s in subs:
		if float(s[0]) >= t0 and str(s[1]).contains(teil):
			return float(s[0]) - t0
	return -1.0


func szene() -> String:
	return str(info().get("szene", ""))


func filme_weg() -> void:
	for i in range(8):
		await _warte(0.4)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func hilfe() -> Dictionary:
	return k.k3.hilfe_info()


func zur_szene(id: String, kinder: bool) -> float:
	"""jump to the scene, wait until its help starts counting; returns k.uhr at that moment"""
	k.kinder = kinder
	c({"do": "szene", "value": id})
	await filme_weg()
	await _bis(func(): return str(hilfe()["key"]).begins_with(id), 4.0)
	return k.uhr


func folgen(wem: Callable, bis_szene_weg: String, secs: float) -> bool:
	"""walk towards the point wem() gives (the light / Maggie) until the scene is done"""
	var t := 0.0
	while t < secs:
		if szene() != bis_szene_weg or k.phase == "film":
			return true
		var p = wem.call()
		if p is Vector3:
			c({"do": "eingabe", "ziel": [p.x, p.z], "s": 0.3})
		await _warte(0.25)
		_subs()
		t += 0.25
	return szene() != bis_szene_weg or k.phase == "film"


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	c({"do": "start", "kapitel": 4, "rolle": "enkel", "name": "Test", "touch": false, "kette": false})
	var ok: bool = await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 60.0)
	pruef(ok, "Start Kapitel 4")
	if not ok:
		_ende()
		return
	k = m.kit
	pruef(k.k3 != null and k.k3.has_method("hilfe_info"), "Kapitel 4 mit der Nebel-Hilfe")
	# stage 1: the terrain
	pruef(k.k3.zeichen_zahl("steinmannli") >= 5 and k.k3.zeichen_zahl("marke") >= 4 and k.k3.zeichen_zahl("spur") >= 20,
			"Stufe 1: Steinmannli %d, Marken %d, Trittspuren %d" % [k.k3.zeichen_zahl("steinmannli"), k.k3.zeichen_zahl("marke"), k.k3.zeichen_zahl("spur")])
	await filme_weg()
	var dmin := 1.0
	var dmax := 0.0
	for i in range(150):                                   # the fog breathes (s01, no thermal picture yet): 15 s
		await _warte(0.1)
		if k.k3.nebel_an and not k.k3.waerme_an:
			dmin = minf(dmin, float(m.env.fog_density))
			dmax = maxf(dmax, float(m.env.fog_density))
	pruef(dmax > 0.07 and dmin < 0.063 and dmin > 0.05, "der Nebel lichtet sich kurz (Dichte %.3f … %.3f)" % [dmin, dmax])

	# A: s02, down out of the couloir towards the lake - Blinki says so, the light leads back and up to Lia
	var t0: float = await zur_szene("s02_waerme", false)
	k.k3.waerme_schalten(true)
	var mw: Vector2 = k.par.sq_von(k.hund.W(k.hund.ppos(k.hund.hund)))
	pruef(mw.distance_to(Vector2(14.6, -0.8)) < 2.0 and k.hund.modus == "warten", "s02: Maggie wartet oben bei Lia (%.1f, %.1f)" % [mw.x, mw.y])
	c({"do": "setzen", "s": -3.0, "q": 3.0})
	var ta: float = k.uhr
	ok = await _bis(func(): return "aus" in hilfe()["stufen"], 9.0)
	var dt_aus: float = gesagt_seit(ta, "aus dem Couloir")
	pruef(ok and dt_aus >= 0.0 and dt_aus < 7.0, "A bergab: Blinki «aus dem Couloir hinaus» nach %.1f s" % dt_aus)
	ok = await _bis(func(): return bool(hilfe()["licht"]), 2.0)
	pruef(ok, "A: das kleine Licht ist da")
	ok = await folgen(func(): return k.k3._licht.global_position if k.k3._licht != null and is_instance_valid(k.k3._licht) else null, "s02_waerme", 70.0)
	pruef(ok, "A: dem Licht nach zu Lia und Maggie (%.0f s)" % (k.uhr - ta))

	# B: s03, standing at the wall - Blinki with the course in degrees, then Maggie leads
	t0 = await zur_szene("s03_peilung", false)
	c({"do": "setzen", "s": 12.5, "q": -3.2})
	ok = await _bis(func(): return "hinweis" in hilfe()["stufen"], 26.0)
	var grad := int(k.k3.peilung.get("grad", -1))
	var dt_h: float = gesagt_seit(t0, "Kurs %d°" % grad)
	pruef(ok and dt_h > 15.0 and dt_h < 22.0, "B an der Wand: Blinki «Kompass: Kurs %d°» nach %.1f s" % [grad, dt_h])
	ok = await _bis(func(): return "maggie" in hilfe()["stufen"], 16.0)
	var dt_m: float = gesagt_seit(t0, "Maggie hat die Spur")
	pruef(ok and dt_m > 27.0 and dt_m < 34.0, "B: Maggie hat die Spur (Lia) nach %.1f s" % dt_m)
	await _warte(1.5)
	pruef(int(hilfe()["fuehr"]) >= 0 and (k.hund._pfoten as Array).size() > 0, "B: Maggie legt eine Spur (%d Pfoten)" % (k.hund._pfoten as Array).size())
	var vorn := func(): return k.par.sq_von(k.hund.W(k.hund.ppos(k.hund.hund))).x - k.par.sq_von(k.figur.pos()).x
	ok = await _bis(func(): return float(vorn.call()) > 3.0, 6.0)
	pruef(ok, "B: Maggie läuft voraus und wartet (%.1f m weiter oben)" % float(vorn.call()))
	var fuehr := [0]
	var ziel_m := func():
		fuehr[0] = maxi(int(fuehr[0]), int(k.k3.hilfe.get("fuehr_i", -1)) + 1)
		return k.hund.W(k.hund.ppos(k.hund.hund))
	ok = await folgen(ziel_m, "s03_peilung", 80.0)
	pruef(ok and int(fuehr[0]) >= 2, "B: Maggie nach zu den Felsstufen (sie lief %d Mal voraus)" % int(fuehr[0]))

	# C: s02 in the children's mode, thermal picture off: everything after half the time
	subs.clear()
	t0 = await zur_szene("s02_waerme", true)
	k.k3.waerme_schalten(false)
	c({"do": "setzen", "s": 3.0, "q": -2.0})
	ok = await _bis(func(): return bool(hilfe()["licht"]), 30.0)
	var c_h: float = gesagt_seit(t0, "Ohne Wärmebild")
	var c_w: float = gesagt_seit(t0, "Wuff")
	var c_m: float = gesagt_seit(t0, "Das war Maggie")
	var c_l: float = gesagt_seit(t0, "kleinen Licht")
	pruef(c_h > 7.0 and c_h < 12.0, "C Kinder: Hinweis «Ohne Wärmebild …» nach %.1f s" % c_h)
	pruef(c_w > 13.0 and c_w < 18.0 and c_m > c_w, "C: Maggie bellt oben bei Lia nach %.1f s, Blinki nach %.1f s" % [c_w, c_m])
	pruef(ok and c_l > 21.0 and c_l < 27.0, "C: das Licht nach %.1f s" % c_l)
	ok = await folgen(func(): return k.k3._licht.global_position if k.k3._licht != null and is_instance_valid(k.k3._licht) else null, "s02_waerme", 60.0)
	pruef(ok, "C: dem Licht nach zu Lia")

	# progress resets the clock: walking up on the path brings no hint
	subs.clear()
	t0 = await zur_szene("s03_peilung", false)
	ok = await folgen(func(): return k.par.welt(21.5, 0.4), "s03_peilung", 40.0)
	pruef(ok and gesagt_seit(t0, "Kurs ") < 0.0 and gesagt_seit(t0, "Maggie hat") < 0.0, "wer vorankommt, bekommt keinen Hinweis (%.0f s)" % (k.uhr - t0))

	# D: s05 on the cable (children's mode): the cable gleams, the next anchor blinks
	t0 = await zur_szene("s05_querung", true)
	c({"do": "setzen", "s": 33.6, "q": -2.4})
	ok = await _bis(func(): return "licht" in hilfe()["stufen"], 22.0)
	await _warte(0.3)
	var auge: StandardMaterial3D = k.k3._anker_augen.get("anker1", null)
	pruef(ok and k.uhr - t0 < 19.0 and k.k3._seil_glanz.emission_energy_multiplier > 0.0 and auge != null and auge.emission_energy_multiplier > 0.0,
			"D Stahlseil: Glanz und Anker-Auge nach %.1f s" % (k.uhr - t0))
	k.kinder = false
	_ende()


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("K4-Nebel-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("K4-Nebel-Test: " + str(e))
		quit(1)
