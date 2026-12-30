extends "roboter_robi_labor_test.gd"
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi rennt und springt im Labor» (Nr. robi-3): der Einbau, im echten Labor, ohne Bild. Rennen und Sprung selbst
## prüfen roboter_robi_rennen_test.gd und roboter_robi_sprung_test.gd. Geprüft wird hier:
##   · Rennen (Nr. robi-3): rennt, Kurve, hält, wechselt zum Gehen und zurück, bremst vor einer Wand (auch in der Kurve und bei 2 ×),
##     steht nach einem Sturz im Rennen auf; Tempo je Gangart, Regler bis 2.5 m/s nur beim Rennen
##   · Sprünge: hoch, weit, über Lücke und Balken, nicht gegen eine Wand; Power-Mode im Sprung umschalten bricht ihn nicht ab
##   · Lücke und Balken, «Springt selbst» und Auto-Power aus: ohne roboter_autopower.gd bleibt er davor stehen, mit ihr geht er aussen herum
##     oder bleibt stehen; nie hinein, nie ein Sprung. Taste «Über das Hindernis» vor der Kante: hinüber. «Springt selbst» an: er springt
##   · hilft_sich_selbst() ist nur mit dem Schalter «Springt selbst» true; aus: Auto-Power gilt unverändert, auch mitten im Sprung.
##     Vorwärts gehalten während des Sprungs: er springt fertig, dann geht er weiter, Auto-Power mischt sich in der Luft nicht ein
##   · Auto-Power an (nur wenn es roboter_autopower.gd gibt, sonst sagt der Test, dass er das überspringt): Lücke und Balken quer über die
##     ganze Bahn: Power an, hinüber, Power aus, weiter bis zum Ziel, auch bei 2 ×; zu breit: er bleibt stehen
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_labor_flott_test.gd" [-- --nur Wand]
## Ende: «RoboterRobiLaborFlott-Test OK» oder «SCRIPT ERROR: RoboterRobiLaborFlott-Test: …» (Exit-Code 0 / 1).

const GEL = preload("res://scripts/roboter_gelaende.gd")


func _plan() -> void:
	name_ = "RoboterRobiLaborFlott-Test"
	_oeffnen()
	_plan_rennen()
	_plan_sprung()
	_plan_auto(1.0)
	dran("Power hoch", 7.0, func():
		neu()
		lab.control({"do": "power", "on": true})
		lab.start_ablauf("hochsprung"), func(): check("Power-Mode: Hochsprung höher", steht() and float(b.letzter_sprung.get("hoch", 0.0)) > 0.5, str(b.letzter_sprung)))
	dran("Power rennt", 7.0, func(): rennt(Vector3(0, 1, 0)), func(): check("Power-Mode: rennt, nie schneller als 2.5 m/s Soll", aufrecht() and b.zustand == "rennt" and merk.get("v", 0.0) > 2.0 and b._soll.x <= 2.5, "%.2f m/s" % merk.get("v", 0.0)), func(_dt): _tempo_max(4.0))
	dran("Power aus, Speicher", 0.5, func():
		lab.control({"do": "power", "on": false})
		b.springt_selbst = true
		b.tempo = 1.7
		lab._save_store()
		lab.control({"variante": "k4"})
		lab.control({"variante": "robi"})
		holen(), func():
		check("gespeichert: Tempo je Gangart und «Springt selbst»; beginnt mit Gehen", b.gang == "gehen" and is_equal_approx(b.tempo, 0.4) and is_equal_approx(b.tempo_renn, 1.7) and b.springt_selbst, "%.2f / %.2f" % [b.tempo, b.tempo_renn])
		b.springt_selbst = false)
	for g in [2.0, 4.0]:
		dran("Grösse %d" % int(g), 1.0, func(): lab.control({"do": "groesse", "value": g}), func(): check("%d × gebaut" % int(g), steht(), "%.0f kg" % m.masse_echt()))
		dran("Grösse %d rennt" % int(g), 7.0 * sqrt(g), func(): rennt(Vector3(0, 1, 0), -9.0), func():
			check("%d ×: rennt (bei 4 × ist der Boden zu kurz für das volle Tempo)" % int(g), aufrecht() and float(merk.get("v", 0.0)) > (1.8 if g < 3.0 else 1.3) * sqrt(g), "%.2f m/s, %s" % [merk.get("v", 0.0), str(b.werte())]), func(_dt): _tempo_max(1.4 * m.g))
		dran("Grösse %d springt" % int(g), 7.0 * sqrt(g), func():
			neu()
			lab.start_ablauf("weitsprung"), func():
			check("%d ×: Weitsprung" % int(g), steht() and weg().x > 0.85 * g and b.letzter_sprung.has("weit"), "%.2f m, %s" % [weg().x, str(b.werte())]))
		if g == 2.0:
			_plan_auto(g)


func aufrecht() -> bool:
	return b.zustand in ["", "rennt"] and m.body_xf().basis.y.y > 0.8


func rennt(c: Vector3, x := -9.0, tempo := 2.5, z := 0.0) -> void:
	"""anew at x (m of the small Robi, the floor of the lab is 20 m long) with the gait «Rennen»"""
	lab.stop_all()
	b.arm.blick = Vector2.ZERO
	var xf: Transform3D = lab.starts["start"]
	m.root_xf = Transform3D(xf.basis, Vector3(x, xf.origin.y, z))
	lab.reset()
	lab.start_gang("rennen")
	b.tempo = tempo
	lab.control({"do": "gang", "name": "rennen", "drive": c.y, "strafe": c.x, "turn": c.z})


func _tempo_max(ab := 3.0) -> void:
	"""merk v: mean speed (m/s) from «ab» metres on while he runs"""
	if b.zustand == "rennt" and weg().length() > ab:
		merk["n"] = int(merk.get("n", 0)) + 1
		merk["s"] = float(merk.get("s", 0.0)) + Vector2(m.com_tempo().x, m.com_tempo().z).length()
		merk["v"] = float(merk["s"]) / int(merk["n"])
		if not m.fuss_kontakt(-1) and not m.fuss_kontakt(1):
			merk["flug"] = int(merk.get("flug", 0)) + 1


func mauer(x: float, hoch := 2.5, z := 0.0, breit := 4.0) -> void:
	"""a wall across his way (its front at x)"""
	var sb := StaticBody3D.new()
	sb.name = "testmauer"
	sb.collision_layer = m.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(0.2, hoch, breit)
	cs.shape = bx
	sb.add_child(cs)
	sb.position = Vector3(x + 0.1, hoch * 0.5, z)
	m.get_parent().add_child(sb)
	merk["mauer"] = sb


func vor(k: String, ab := -0.9) -> void:
	"""he walks towards the test lane k, from «ab» (m) after its beginning"""
	neu()
	m.root_xf = Transform3D(Basis(), Vector3(GEL.lane_x(k) + ab, 0, float(GEL.SPUREN[k])))
	lab.reset()
	b.tempo = 0.4
	lab.control({"do": "gang", "name": "gehen", "drive": 1.0, "strafe": 0.0, "turn": 0.0})


func _plan_rennen() -> void:
	dran("Rennen", 7.0, func(): rennt(Vector3(0, 1, 0)), func():
		var v: float = merk.get("v", 0.0)
		check("Rennen: rund 2.5 m/s mit Flugphase, das Labor sagt es", aufrecht() and b.zustand == "rennt" and v > 2.0 and int(merk.get("flug", 0)) > 40 and lab._move_text().contains("Rennen"), "%.2f m/s, %d Schritte in der Luft, %s" % [v, merk.get("flug", 0), lab._move_text()])
		var sl: HSlider = lab.pro_seiten._w["tempo"]["sl"]
		var sl2: HSlider = lab.steu._ui["s_tempo"]["sl"]
		check("Regler Tempo bis 2.5 m/s (auch in der Leiste)", is_equal_approx(sl.max_value, 2.5) and is_equal_approx(sl2.max_value, 2.5) and is_equal_approx(sl2.value, 2.5) and is_equal_approx(b.tempo, 2.5), "%.2f / %.2f" % [sl.max_value, sl2.max_value]), func(_dt): _tempo_max(4.0))
	dran("Rennen: Stopp", 6.0, func(): lab.control({"do": "stop"}), func():
		check("Rennen: Stopp, er bremst, geht aus und steht", steht() and str(b.b.phase) == "stand" and weg().x < 5.5, "%.2f m Bremsweg, %s" % [weg().x, str(b.werte())]))
	dran("Rennen: Wechsel", 11.0, func(): rennt(Vector3(0, 1, 0), -9.0, 1.8), func():
		check("Wechsel Rennen, Gehen, Rennen ohne Sturz", aufrecht() and merk.get("ging", false) and b.zustand == "rennt" and b.stuerze == int(merk["st"]), "%.2f m, %s" % [weg().x, str(b.werte())])
		check("jede Gangart behält ihr Tempo", is_equal_approx(b.tempo, 1.8) and is_equal_approx(b.tempo_geh, 0.4), "%.2f / %.2f" % [b.tempo, b.tempo_geh]), func(_dt):
		if not merk.has("st"):
			merk["st"] = b.stuerze
		if jt > 4.0 and not merk.has("w1"):
			merk["w1"] = true
			lab.steu.aktion("gang_weiter")
			check("Taste «Nächste Gangart»: Gehen", b.gang == "gehen" and is_equal_approx(b.tempo, 0.4), b.gang)
		if jt > 7.4:
			if not merk.has("w2"):
				merk["w2"] = true
				merk["ging"] = b.zustand == "" and b.laeuft() and m.com_tempo().length() < 0.8 and is_equal_approx((lab.pro_seiten._w["tempo"]["sl"] as HSlider).max_value, 0.8)
				lab.steu.aktion("gang_weiter"))
	dran("Rennen: Kurve", 7.0, func(): rennt(Vector3(0, 1, 0.4), -5.0, 2.0), func():
		check("rennt eine Kurve nach links", aufrecht() and b.zustand == "rennt" and wrapf(yaw() - yaw0, -180, 180) > 30.0, "%.0f°, %.2f m/s" % [wrapf(yaw() - yaw0, -180, 180), merk.get("v", 0.0)]), func(_dt): _tempo_max(2.0))
	dran("Rennen: zurück", 5.0, func(): rennt(Vector3(0, -1, 0), 0.0), func(): check("Gangart Rennen, rückwärts: er geht", steht() and weg().x < -0.8 and b.zustand == "", "%.2f m" % weg().x))
	dran("Rennen: Ziel", 14.0, func():
		rennt(Vector3.ZERO, -8.0, 2.5)
		lab.manual = Vector3.ZERO
		lab.control({"do": "goal", "pos": [-0.5, 0, 0.8]}), func():
		var d: Vector3 = m.body_xf().origin - Vector3(-0.5, 0, 0.8)
		check("rennt zum Ziel und bleibt dort stehen", b.goal_reached and merk.has("v") and Vector2(d.x, d.z).length() < 0.6 and steht(), "%.2f m daneben, %.2f m/s, %s" % [Vector2(d.x, d.z).length(), merk.get("v", 0.0), str(b.werte())]), func(_dt): _tempo_max(1.5))
	for q in [["gerade", Vector3(0, 1, 0), 2.5, 0.0, 2.5], ["Knie", Vector3(0, 1, 0), 2.5, 0.0, 0.6], ["schräg", Vector3(0, 1, 0.12), 2.0, -1.0, 2.5]]:
		dran("Wand " + q[0], 9.0, func():
			rennt(q[1], -9.0, q[2])
			mauer(-2.0, q[4], q[3], 7.0), func():
			var ab: float = -2.0 - m.com().x
			check("Wand voraus (%s): er bremst rechtzeitig und steht davor" % q[0], steht() and (str(b.b.phase) == "stand" or q[0] == "schräg") and merk.has("v") and ab > 0.3 and ab < 3.0 and lab.pro_seiten.zusatz_text().contains("Wand"), "%.2f m davor, %.2f m/s, %s" % [ab, merk.get("v", 0.0), lab.pro_seiten.zusatz_text()])
			merk["mauer"].free(), func(_dt): _tempo_max(2.5))
	dran("Wand weg", 5.0, func():
		rennt(Vector3(0, 1, 0), -9.0)
		mauer(-8.0), func():
		check("nahe an der Wand läuft er gar nicht erst an", steht() and weg().x < 0.6, "%.2f m, %s" % [weg().x, str(b.werte())])
		merk["mauer"].free())
	dran("Rand", 9.0, func(): rennt(Vector3(0, 1, 0), 0.0), func():
		check("vor dem Rand des Bodens bremst er", steht() and m.com().x < 9.9 and str(b.werte()["gebremst"]) + str(b.werte()["grund"]) != "", "x %.2f, %s" % [m.com().x, str(b.werte())]))
	dran("Sturz im Rennen", 45.0, func():
		rennt(Vector3(0, 1, 0), -9.0)
		b.selbst_auf = true, func():
		check("Sturz im Rennen: er steht selbst wieder auf, danach geht er", merk.has("lag") and merk.has("rannte") and steht() and b.gang == "rennen", "%.0f s, %s" % [jt, str(b.werte())]), func(_dt):
		if jt > 4.0 and not merk.has("st"):
			merk["st"] = true
			merk["rannte"] = b.zustand == "rennt"
			lab.manual = Vector3.ZERO
			lab.control({"do": "stoss", "von": "links", "kraft": 200.0})
		if b.zustand == "liegt":
			merk["lag"] = true
		if merk.has("lag") and b.zustand == "" and str(b.b.phase) == "stand" and b._ruhe > 100.5:
			job["dauer"] = minf(float(job["dauer"]), jt))


func _plan_sprung() -> void:
	for q in [["hochsprung", KEY_J, 0.30], ["weitsprung", KEY_L, 0.85]]:
		dran("Sprung " + q[0], 6.5, func():
			neu()
			taste(q[1], true)
			taste(q[1], false), func():
			var d: Dictionary = b.letzter_sprung
			check("Taste: %s" % q[0], steht() and str(b.b.phase) == "stand" and merk.has("s") and str(d.get("art", "")) == q[0] and float(d["hoch" if q[0] == "hochsprung" else "weit"]) > q[2] and b.mode == "", str(d)), func(_dt): if b.zustand == "springt" and lab._move_text().contains("Springt"):
			merk["s"] = true)
	dran("Sprung aus dem Rennen", 11.0, func(): rennt(Vector3(0, 1, 0), -9.0, 2.0), func():
		check("Hochsprung aus dem Rennen: er hält zuerst an", steht() and merk.has("j") and str(b.letzter_sprung.get("art", "")) == "hochsprung", str(b.werte())), func(_dt): if jt > 4.0 and not merk.has("j"):
		merk["j"] = true
		b.letzter_sprung = {}
		lab.pro_seiten.aktion("hochsprung"))
	dran("Sprung ohne Hindernis", 2.0, func():
		neu()
		lab.start_ablauf("hindernis"), func(): check("kein Hindernis: er springt nicht und sagt es", steht() and b.zustand == "" and lab.pro_seiten.zusatz_text().contains("kein Hindernis"), lab.pro_seiten.zusatz_text()))
	dran("Sprung Wand", 2.0, func():
		neu()
		mauer(1.0, 2.5)
		b.letzter_sprung = {}
		lab.start_ablauf("weitsprung"), func():
		check("Wand: kein Weitsprung", steht() and b.letzter_sprung.is_empty() and lab.pro_seiten.zusatz_text().contains("Wand"), lab.pro_seiten.zusatz_text())
		merk["mauer"].free())
	dran("Power im Sprung", 7.0, func():
		neu()
		b.letzter_sprung = {}
		merk["st"] = b.stuerze
		lab.start_ablauf("weitsprung"), func():
		check("Power-Mode mitten im Sprung ein und aus: er springt fertig und steht", merk.get("n", 0) == 2 and not merk.has("auto_aus") and steht() and not lab.power and b.stuerze == int(merk["st"]) and float(b.letzter_sprung.get("weit", 0.0)) > 0.85, "%d × umgeschaltet, %s" % [merk.get("n", 0), str(b.letzter_sprung)]), func(_dt):
		_hindernis_tick()
		if b.zustand == "springt" and (int(merk.get("n", 0)) == 0 and b._akt.teil == "stoss" or int(merk.get("n", 0)) == 1 and b._akt.teil == "luft"):
			merk["n"] = int(merk.get("n", 0)) + 1
			lab.set_power(not lab.power))
	dran("Power gehalten", 9.0, func():
		vor("luecke_breit", GEL.HINDERNIS_AB - 0.33)
		lab.control({"do": "stop"})
		b.springt_selbst = false
		b.letzter_sprung = {}
		merk["st"] = b.stuerze, func():
		taste(KEY_W, false)
		check("Vorwärts gehalten während des Sprungs: er springt fertig und geht danach weiter", merk.get("w", false) and steht() and b.stuerze == int(merk["st"]) and str(b.letzter_sprung.get("art", "")) == "hindernis" and b.mode == "gang" and m.com().x > GEL.lane_x("luecke_breit") + 1.3, "x %.2f, %s, %s" % [m.com().x, b.mode, str(b.werte())])
		if auto_da():
			check("… und Auto-Power plant in der Luft nichts", merk.get("frei", true) and lab.auto.umwege == int(merk["u"]), "%d Umwege" % (lab.auto.umwege - int(merk["u"]))), func(_dt):
		if jt > 1.0 and not merk.has("j"):
			merk["j"] = true
			merk["u"] = lab.auto.umwege if auto_da() else 0
			lab.pro_seiten.aktion("hindernis")
		if b.zustand == "springt":
			if not merk.has("w"):
				merk["w"] = true
				taste(KEY_W, true)
			merk["frei"] = merk.get("frei", true) and (not auto_da() or lab.auto.zustand == "frei"))
	for k in ["luecke_breit", "balken"]:
		var kante: float = GEL.lane_x(k) + GEL.HINDERNIS_AB
		dran("Hindernis " + k, 60.0, func():
			b.springt_selbst = false
			vor(k)
			b.letzter_sprung = {}
			merk["st"] = b.stuerze, func():
			var stand: bool = b.zustand == "" and m.com().x < kante and (str(b.b.grund) != "" or auto_da() and lab.auto.zustand == "steht")
			var herum: bool = auto_da() and merk.get("herum", false) and m.com().x > kante + 0.6
			check("«%s», Schalter aus: er %s, springt nicht, fällt nicht" % [k, "geht aussen herum" if herum else "bleibt davor stehen"], (stand or herum) and steht() and b.letzter_sprung.is_empty() and not merk.has("sprang") and not lab.power
					and b.stuerze == int(merk["st"]) and merk["tief"] > 0.7 and not merk.has("auto_aus"), "x %.2f in %.0f s, Becken nie unter %.2f m, %s" % [m.com().x, jt, merk["tief"], str(b.werte())]), func(_dt):
			_hindernis_tick()
			if absf(m.com().x - kante) < 0.2 and absf(m.com().z - float(GEL.SPUREN[k])) > 0.9:
				merk["herum"] = true
			if jt > 9.0 and not auto_da() or m.com().x > kante + 1.0:
				job["dauer"] = minf(float(job["dauer"]), jt))
		dran("Taste " + k, 9.0, func():
			b.springt_selbst = false
			if auto_da():                                          # (sonst steht er schon davor, vom Weg eben: auch das muss gehen)
				vor(k, GEL.HINDERNIS_AB - 0.33)
				lab.control({"do": "stop"})
			b.letzter_sprung = {}
			merk["st"] = b.stuerze
			merk["davor"] = m.com().x < kante, func():
			check("«%s», Schalter aus: auf Tastendruck springt er hinüber" % k, merk["davor"] and steht() and b.stuerze == int(merk["st"]) and b.letzter_sprung.get("art", "") == "hindernis" and m.com().x > kante + (0.2 if k == "balken" else 0.45), "x %.2f, %s" % [m.com().x, str(b.werte())]), func(_dt): if jt > 1.0 and not merk.has("j"):
			merk["j"] = true
			lab.pro_seiten.aktion("hindernis"))
		dran("Springt selbst " + k, 16.0, func():
			vor(k)
			b.letzter_sprung = {}
			(lab.pro_seiten._w["springt_selbst"] as CheckButton).button_pressed = true, func():
			check("«%s», Schalter an: er springt selbst und geht dahinter weiter" % k, b.springt_selbst and b.hilft_sich_selbst() and steht() and str(b.letzter_sprung.get("art", "")) == "hindernis" and m.com().x > GEL.lane_x(k) + 1.4, "x %.2f, %s%s" % [m.com().x, str(b.werte()), "" if not auto_da() or not lab.auto.greift_ein() else ", Auto-Power lenkt ihn trotzdem um: roboter_autopower.gd greift_ein() fragt hilft_sich_selbst() nicht"])
			(lab.pro_seiten._w["springt_selbst"] as CheckButton).button_pressed = false)


# ---- Auto-Power (roboter_autopower.gd, Schnittstelle «Können») --------------------------------------------------------------------------
func auto_da() -> bool:
	return lab.get("auto") != null


func _hindernis_tick() -> void:
	if b.hilft_sich_selbst() or auto_da() and not lab.auto.greift_ein():      # (Schalter aus: Auto-Power gilt immer, auch im Sprung)
		merk["auto_aus"] = true
	merk["tief"] = minf(float(merk.get("tief", 9.0)), m.body_xf().origin.y / m.g)
	if b.zustand == "springt":
		merk["sprang"] = true
		merk["ohne"] = merk.get("ohne", false) or not lab.power


func bahn(z: float, art: String, a: float, d: float) -> void:
	"""eine eigene Bahn, 3 m breit, ohne Boden daneben (kein Umweg): ein Graben a m breit oder ein Balken a m hoch, d m dick; Kante bei x = 0"""
	for q in ([[-6.0, 0.0, -0.5, 0.0], [a, 8.0, -0.5, 0.0]] if art == "weit" else [[-6.0, 8.0, -0.5, 0.0], [0.0, d, 0.0, a]]):
		var sb := StaticBody3D.new()
		sb.collision_layer = m.LAYER_GELAENDE
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(q[1] - q[0], q[3] - q[2], 3.0) * m.g
		cs.shape = bx
		sb.add_child(cs)
		sb.position = Vector3(q[0] + q[1], q[2] + q[3], 0) * 0.5 * m.g + Vector3(0, 0, z)
		m.get_parent().add_child(sb)
		merk["bahn"] = merk.get("bahn", []) + [sb]


func _plan_auto(g: float) -> void:
	# [Art, Breite oder Höhe, Dicke, mit Ziel, springt er?]
	for q in [["weit", 0.50, 0.0, false, true], ["drueber", 0.24, 0.12, true, true], ["weit", 0.80, 0.0, false, false]]:
		var was: String = "%d ×, %s" % [int(g), "Lücke %d cm" % int(q[1] * 100) if q[0] == "weit" else "Balken %d cm" % int(q[1] * 100)]
		dran("Auto-Power " + was, 40.0 * sqrt(g), func():
			if not auto_da():
				print("  --   übersprungen, roboter_autopower.gd fehlt hier: Auto-Power, " + was)
				job["dauer"] = 0.0
				return
			b.springt_selbst = false
			lab.stop_all()
			lab.set_power(false)
			bahn(60.0, q[0], q[1], q[2])
			lab.set_autopower(true)
			m.root_xf = Transform3D(Basis(Vector3.UP, 0.08), Vector3(-1.4 * g, 0, 60.0))
			lab.reset()
			b.tempo = 0.4
			b.letzter_sprung = {}
			merk["st"] = b.stuerze
			merk["n"] = lab.auto.mit_power
			if q[3]:
				lab.control({"do": "goal", "pos": [1.8 * g, 0, 60.0]})
			else:
				lab.control({"do": "gang", "name": "gehen", "drive": 1.0, "strafe": 0.0, "turn": 0.0}), func():
			if not auto_da():
				return
			var x: float = m.com().x / g
			var info := "x %.2f in %.0f s, %d × Power, Becken nie unter %.2f m, %s, %s" % [x, jt, lab.auto.mit_power - int(merk["n"]), merk["tief"], lab.auto.zustand, str(b.werte())]
			if q[4]:
				check("Auto-Power an, %s ganz quer: mit Power hinüber, Power aus, weiter" % was, x > 1.4 and steht() and merk.get("sprang", false) and not merk["ohne"] and not merk.has("auto_aus") and not lab.power and lab.auto.mit_power == int(merk["n"]) + 1 and b.stuerze == int(merk["st"])
						and str(b.letzter_sprung.get("art", "")) == "hindernis" and lab.auto.zustand == "frei" and (not q[3] or b.goal_reached), info)
			else:
				check("Auto-Power an, %s ganz quer, zu viel für ihn: er bleibt davor stehen und sagt es" % was, x < 0.0 and steht() and not merk.has("sprang") and not lab.power and lab.auto.zustand == "steht" and lab._move_text().contains(lab.auto.text()) and b.stuerze == int(merk["st"]), info)
			lab.set_autopower(false)
			lab.stop_all()
			for k in merk["bahn"]:
				k.free()
			m.root_xf = lab.starts["start"]
			lab.reset(), func(_dt):
			if not auto_da():
				return
			_hindernis_tick()
			if (b.goal_reached if q[3] else m.com().x > 1.5 * g) or lab.auto.zustand == "steht":
				merk["da"] = float(merk.get("da", jt))
				job["dauer"] = minf(float(job["dauer"]), float(merk["da"]) + 0.5))
