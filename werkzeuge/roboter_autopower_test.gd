extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor: Auto-Power» (Nr. sim-68, 30.12.2026), im echten Labor, ohne Bild. Geprüft:
##   · Bedienfeld: Schalter beim Power-Mode, beim Öffnen aus, drei Bahnen zum Ausprobieren
##   · Vierbeiner Pro, ein: Mauer mit Umweg → aussen herum ohne Power und wieder auf Kurs; breiter Absatz → Power an, hinauf, Power aus;
##     Mauer quer über die ganze Bahn, Fahrt zum Ziel → hinüber, Power aus, Ziel erreicht; Power-Mode von Hand → bleibt danach an
##   · misslingt der Sprung: höchstens zwei Versuche, dann steht er, sagt es, Power ist aus; viel zu hoch: er versucht es gar nicht
##   · aus: vor dem Absatz bleibt er stehen und zeigt es an, ohne Power; ohne Hindernis geht der Fahrbefehl unverändert durch
##   · 8-Segmenter: bleibt vor der Mauer quer stehen; Quad: springt darüber (Nr. sim-68, 30.12.2026) und fährt um die andere herum
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_autopower_test.gd" [-- --nur kp]
## Ende: «RoboterAutopower-Test OK» oder «SCRIPT ERROR: RoboterAutopower-Test: …» (Exit-Code 0 / 1).

const SPEICHER := "user://roboter_labor.json"

var main
var lab
var errs := []
var nur := []
var power_gesehen := false
var hoechst := 0.0


func _initialize() -> void:
	var p := ProjectSettings.globalize_path(SPEICHER)
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	var a := OS.get_cmdline_user_args()
	var i := a.find("--nur")
	if i >= 0 and i + 1 < a.size():
		nur = Array(a[i + 1].split(","))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_lauf()


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func dran(v: String) -> bool:
	return nur.is_empty() or v in nur


func warte(s: float) -> void:
	for i in int(s * 120.0):
		await physics_frame


func ort() -> Vector3:
	return lab.auto.bezug().origin


func start(bahn: String, ein: bool, hand := false, vor := 0.7) -> void:
	"""vor die Bahn (die Hindernisse liegen bei x = 0), losfahren"""
	lab.stop_all()
	lab.set_power(hand)
	lab.auto = lab.AUTOPOWER.new()
	lab.auto.lab = lab
	if ein:
		lab.set_autopower(true)
	lab.ap_hinstellen(bahn)
	lab.model.root_xf.origin.x += vor
	lab.model.place(true)
	await warte(1.0)
	power_gesehen = false
	hoechst = 0.0


func los() -> void:
	if lab.fahrzeug():
		lab.manual = Vector3(0, 1, 0)
	else:
		lab.start_gang("auto")


func bis(fertig: Callable, sek: float) -> float:
	"""läuft, bis fertig() oder die Zeit um ist; -> Sekunden"""
	var n := 0
	while n < int(sek * 120.0):
		await physics_frame
		n += 1
		power_gesehen = power_gesehen or lab.power
		hoechst = maxf(hoechst, ort().y)
		if n % 12 == 0 and fertig.call():
			break
	return n / 120.0


func _lauf() -> void:
	for i in 30:
		await process_frame
	lab = main.roboter
	lab.open()
	await warte(0.5)
	if dran("feld"):
		await _feld()
	if dran("kp"):
		await _pro_ein()
		await _pro_misslingt()
		await _pro_aus()
	if dran("andere"):
		await _andere()
	if errs.is_empty():
		print("RoboterAutopower-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterAutopower-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)


func _feld() -> void:
	print("== Bedienfeld")
	for v in ["8", "kp", "q4"]:
		lab.set_variante(v)
		await warte(0.3)
		var b: Button = lab._w.get("autopower_btn")
		ok(v + ": Schalter da, beim Öffnen aus", b != null and not lab.auto.an and lab._w["page_fahren"].is_ancestor_of(b) and lab._w["page_fahren"].is_ancestor_of(lab._w["power_btn"]))
		b.pressed.emit()
		ok(v + ": ein", lab.auto.an and bool(lab.info()["autopower"]["an"]) and not lab.power)
		b.pressed.emit()
		ok(v + ": wieder aus", not lab.auto.an)
		(lab._w["ap_quer_btn"] as Button).pressed.emit()
		await warte(0.2)
		ok(v + ": steht vor der Bahn «Mauer ganz quer»", absf(ort().z - lab.starts["ap_quer"].origin.z) < 0.3 and ort().x < -0.8, "%.2v" % ort())
	lab.set_autopower(true)
	lab.close()
	await process_frame
	lab.open()
	await warte(0.3)
	ok("neu geöffnet: Auto-Power aus", not lab.auto.an)
	lab.set_variante("8")
	await warte(0.3)
	lab.set_groesse(4.0)
	ok("4 ×: die Bahnen sind viermal so gross", is_equal_approx(lab.starts["ap_absatz"].origin.x, -8.0))
	lab.set_groesse(1.0)


func _pro_ein() -> void:
	print("== Vierbeiner Pro, Auto-Power ein")
	lab.set_variante("kp")
	await start("ap_mauer", true)
	var u0: int = lab.bew.umgefallen
	var z0: float = lab.starts["ap_mauer"].origin.z
	los()
	var t := await bis(func(): return lab.auto.zustand == "frei" and ort().x > 0.6, 70.0)
	var f: Vector3 = lab.auto.bezug().basis.x
	ok("Mauer mit Umweg: aussen herum, ohne Power, wieder auf Kurs", ort().x > 0.6 and absf(ort().z - z0) < 0.4 and f.x > 0.97 and lab.auto.umwege == 1 and not power_gesehen and lab.bew.umgefallen == u0,
			"%.0f s, %.2v, %s" % [t, ort(), lab.auto.zustand])
	await start("ap_absatz", true)
	los()
	t = await bis(func(): return lab.auto.zustand in ["frei", "steht"] and lab.auto.mit_power > 0, 60.0)
	ok("breiter Absatz: Power an, hinauf, Power wieder aus", power_gesehen and not lab.power and ort().x > 0.0 and ort().y > 0.35 + 0.25 and lab.auto.zustand == "frei" and lab.auto.umwege == 0,
			"%.0f s, %.2v, %d Versuche" % [t, ort(), lab.auto.mit_power])
	var x0 := ort().x
	await bis(func(): return ort().x > x0 + 0.3, 20.0)
	ok("danach geht er oben von selbst weiter", ort().x > x0 + 0.25, "%.2f m" % (ort().x - x0))
	await start("ap_quer", true)
	var z := Vector3(1.9, 0.0, lab.starts["ap_quer"].origin.z)
	lab.set_goal(z)
	t = await bis(func(): return lab.bew.goal_reached or lab.auto.zustand == "steht", 80.0)
	ok("Mauer quer, Ziel dahinter: mit Power hinüber, Power aus, am Ziel", power_gesehen and not lab.power and hoechst > 0.8 and Vector2(ort().x - z.x, ort().z - z.z).length() < 0.6 and lab.bew.goal_reached,
			"%.0f s, %.2v" % [t, ort()])
	await start("ap_absatz", true, true)
	los()
	await bis(func(): return lab.auto.zustand in ["frei", "steht"] and lab.auto.mit_power > 0, 60.0)
	ok("Power-Mode von Hand an: bleibt nach dem Sprung an", lab.power and lab.auto.mit_power >= 1 and ort().y > 0.6, "%.2v" % ort())
	lab.set_power(false)


func _pro_misslingt() -> void:
	print("== Vierbeiner Pro, es gelingt nicht")
	await start("ap_quer", true)
	var hoch := _mauer(Vector3(0.06, 0.6, lab.starts["ap_quer"].origin.z), Vector3(0.12, 1.2, 3.0))
	hoch.collision_layer = 0
	los()
	var t := await bis(func():                                 # nur während des Sprungs ist die Mauer viel höher, als er sah
		hoch.collision_layer = 1 if lab.auto.teil == "tun" else 0
		return lab.auto.zustand == "steht", 100.0)
	hoch.collision_layer = 1
	ok("misslungener Sprung: genau zwei Versuche, dann steht er, Power ist aus", lab.auto.zustand == "steht" and lab.auto.mit_power == 2 and not lab.power, "%.0f s, %d Versuche, %s" % [t, lab.auto.mit_power, lab.auto.zustand])
	ok("und zeigt es an", str(lab._move_text()).begins_with(lab.auto.text()) and lab.auto.text() != "")
	await warte(5.0)                                           # (nach dem Sturz steht er zuerst fertig auf)
	var p := ort()
	await warte(3.0)
	ok("er bleibt wirklich stehen", ort().distance_to(p) < 0.1 and lab.auto.mit_power == 2 and lab.auto.zustand == "steht", "%.2f m, %s, oben %.2f, %.2v" % [ort().distance_to(p), lab.auto.zustand, lab.auto.bezug().basis.y.y, ort()])
	await start("ap_quer", true)
	los()
	await bis(func(): return lab.auto.zustand == "steht", 40.0)
	ok("viel zu hoch: er versucht es nicht, bleibt stehen", lab.auto.zustand == "steht" and lab.auto.mit_power == 0 and not power_gesehen and ort().x < 0.0, "%.2v" % ort())
	hoch.queue_free()
	await physics_frame


func _pro_aus() -> void:
	print("== Vierbeiner Pro, Auto-Power aus")
	await start("ap_absatz", false)
	los()
	await bis(func(): return lab.auto.zustand == "steht", 40.0)
	var schild := ""
	var s: Control = lab.steu._ui.get("schild")
	if s != null and s.visible and str((s.get_child(0) as Label).text).begins_with(lab.T.t("Er kommt hier nicht weiter.")):
		schild = (s.get_child(0) as Label).text
	ok("Absatz ohne Umweg: bleibt stehen, ohne Power, mit Hinweis am Bildschirm", lab.auto.zustand == "steht" and not power_gesehen and ort().x < 0.0 and schild != "", "%.2v «%s»" % [ort(), schild])
	lab.stop_all()
	await warte(0.1)
	ok("Stopp: der Zustand ist wieder frei", lab.auto.zustand == "frei")
	lab.ap_hinstellen("ap_quer")
	lab.model.root_xf = lab.starts["start"]
	lab.model.place(true)
	await warte(0.5)
	lab.start_gang("auto")
	var gleich := true
	for i in 240:
		await physics_frame
		gleich = gleich and lab.bew.cmd == Vector3(0, 1, 0)
	ok("ohne Hindernis: der Fahrbefehl geht unverändert durch", gleich and lab.auto.zustand == "frei")


func _andere() -> void:
	print("== andere Roboter")
	lab.set_variante("8")
	await start("ap_quer", true, false, 1.2)
	los()
	var t8 := await bis(func(): return lab.auto.zustand == "steht" or (lab.auto.zustand == "frei" and ort().x > 0.6), 70.0)
	ok("8-Segmenter vor der Mauer quer: klettert mit Power darüber, Power wieder aus", ort().x > 0.6 and power_gesehen and not lab.power and lab.auto.zustand == "frei", "%.0f s, %.2v, %s" % [t8, ort(), lab.auto.zustand])
	lab.set_variante("2")                        # ohne Können: nur aussen herum
	await start("ap_quer", true, false, 1.2)
	los()
	await bis(func(): return lab.auto.zustand == "steht", 40.0)
	ok("2 Segmente vor der Mauer quer: bleibt stehen, ohne Power", lab.auto.zustand == "steht" and not power_gesehen and ort().x < 0.05, "%.2v" % ort())
	lab.set_variante("robi")                     # ohne Können: nur aussen herum
	await start("ap_mauer", true, false, 0.0)
	los()
	var tr := await bis(func(): return lab.auto.zustand == "steht" or (lab.auto.zustand == "frei" and ort().x > 0.8), 45.0)
	ok("Robi: geht um die Mauer herum, ohne Power", ort().x > 0.8 and not power_gesehen and lab.auto.umwege >= 1 and lab.model.body_xf().basis.y.y > 0.8, "%.0f s, %.2v" % [tr, ort()])
	await start("ap_quer", true, false, 0.0)
	los()
	await bis(func(): return lab.auto.zustand == "steht", 15.0)
	ok("Robi vor der Mauer quer: bleibt stehen, ohne Power", lab.auto.zustand == "steht" and not power_gesehen and ort().x < 0.0, "%.2v" % ort())
	lab.set_variante("q4")
	await start("ap_mauer", false, false, 0.0)
	los()
	var t := await bis(func(): return lab.auto.zustand == "steht" or (lab.auto.zustand == "frei" and ort().x > 0.8), 40.0)
	ok("Quad: fährt um die Mauer herum", ort().x > 0.8 and not power_gesehen and lab.auto.umwege >= 1 and lab.model.body_xf().basis.y.y > 0.8, "%.0f s, %.2v" % [t, ort()])
	await start("ap_quer", true, false, 0.0)
	los()
	await bis(func(): return lab.auto.zustand == "steht" or (lab.auto.zustand == "frei" and ort().x > 0.6), 20.0)
	ok("Quad vor der Mauer quer: springt mit Power darüber, Power wieder aus", ort().x > 0.6 and power_gesehen and not lab.power and lab.model.body_xf().basis.y.y > 0.8, "%.2v" % ort())


func _mauer(mitte: Vector3, gr: Vector3) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = gr
	cs.shape = bx
	sb.add_child(cs)
	lab.world.add_child(sb)
	sb.global_position = mitte
	return sb
