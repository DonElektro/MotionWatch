extends SceneTree
## CI: --fixed-fps 120
## Test «Wanderwagen Schritt 2: Mitfahren und Zugbügel» (roboter_fahrzeug_wagen_fahren.gd, _klapprad.gd, _buegel.gd), ohne Bild, echte Physik:
##   1. Schnittstelle: Modi, Ablehnungen mit Grund, tempo_grenze, Umbau hin und zurück mit Dauer, danach zieht die Figur wie vorher
##   2. Mitfahren: Lasten im Stand = Rechnung, Tempo 5 / 15 / 25 km/h, Bremsweg, rückwärts, Loslassen
##   3. Kurven bei 5 / 15 / 25 km/h aus voller Fahrt ohne Kippen, links / rechts / Schlangenlinie; Gegenprobe ohne Kurvenbremse kippt er
##   4. Steigung hinauf und hinunter mit Laden, voller Akku, echte Rampe 11°, Querhang, Kies, Schnee
##      Hangschutz und Bremse am Klapprad: steil hinunter im Schritttempo und anhalten, hält vor zu schräg / zu steil, rückwärts weg; Gegenproben
##   5. Impuls: ohne Boden bleibt nur das Gewicht (und beim Bügel die gemessene Kraft); Bügel: Kräfte gegengleich
##   6. Zugbügel: Gehen, Joggen, Inlineskates; Kurve, Hang, Loslassen
##   7. Bild: Füsse auf den Rasten, Hände am Griff, Beine nicht im Deckel, Rad nicht in der Wanne; Grösse 2 ×, 60 Schritte / s
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_wagen_fahren_test.gd" -- --no-update --no-tour
##   Schalter: --nur <Abschnitt> · --mal 5 (Startwerte je Kurve) · --saat 5
## Ende: «WagenFahren-Test OK» oder «SCRIPT ERROR: WagenFahren-Test: …» (Exit-Code 0 / 1).

const WG = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const WB = preload("res://scripts/roboter_fahrzeug_wagen_bewegung.gd")
const GEL = preload("res://scripts/roboter_fahrzeug_gelaende.gd")
const G := 9.81

var errs := []
var n_ok := 0
var nur := ""
var mal := 2
var saat := 1
var dt := 1.0 / 120.0
var welt: Node3D
var platte: StaticBody3D
var m
var b
var rng := RandomNumberGenerator.new()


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
	Engine.max_physics_steps_per_frame = 1
	_run.call_deferred()


func boden(art: String, laengs := 0.0, quer := 0.0) -> void:
	"""eine grosse Platte, geneigt: laengs + = in Fahrtrichtung hinauf, quer + = rechts tiefer (°)"""
	if platte != null:
		platte.free()
	platte = StaticBody3D.new()
	platte.collision_layer = 1
	platte.set_meta("boden", art)
	for i in range(-3, 12):                                # tiles as big as the floors of the lab (one huge box is answered inexactly by the physics)
		for k in range(-4, 5):
			var cs := CollisionShape3D.new()
			var bs := BoxShape3D.new()
			bs.size = Vector3(20, 2, 20)
			cs.shape = bs
			cs.position = Vector3(i * 20.0, 0, k * 20.0)
			platte.add_child(cs)
	var B := Basis(Vector3(0, 0, 1), deg_to_rad(laengs)) * Basis(Vector3(1, 0, 0), deg_to_rad(quer))
	platte.transform = Transform3D(B, B * Vector3(0, -1, 0))
	root.add_child(platte)


func neu(modus: String, d := {}) -> void:
	if m != null:
		m.free()
	m = WG.new()
	m.setze_art("wagen")
	m.set_param("last", float(d.get("last", 35.0)))
	m.set_param("akku_stand", float(d.get("akku", 60.0)))
	m.set_groesse(float(d.get("g", 1.0)))
	root.add_child(m)
	m.space_rid = root.get_world_3d().space
	b = WB.new()
	b.m = m
	var xf: Transform3D = d.get("xf", Transform3D(platte.transform.basis, Vector3.ZERO) if platte != null else Transform3D())
	m.build(xf, {})
	if modus != "ziehen":
		var gr: String = m.set_modus(modus, true)
		if gr != "":
			print("  ! ", gr)
	if m.modus != modus:
		ok("Modus «%s» steht" % modus, false)
	await fahr(0.3)


var kipp := 99.0
var luft := 0.0                         # s: so lange war höchstens ein grosses Rad am Stück ohne Bodenkraft
var _luft := 0.0
var quer_a := 0.0


func fahr(s: float, v := 0.0, z := 0.0, br := 0.0) -> void:
	"""s Sekunden mit diesem Befehl"""
	for i in int(round(s / dt)):
		await physics_frame
		b.cmd = Vector3(0, v, z)
		b.bremse = br
		b.step(dt)
		m.step(dt)
		kipp = minf(kipp, m.kipp_winkel)
		_luft = _luft + dt if m.kontakte < 2 else 0.0
		luft = maxf(luft, _luft)


func kmh() -> float:
	return m.tempo * 3.6


func neig_quer() -> float:
	return rad_to_deg(asin(clampf(m._xf().basis.z.y, -1.0, 1.0)))


func _run() -> void:
	Engine.physics_ticks_per_second = 120
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, WG.LOESER)
	rng.seed = saat
	boden("gras")
	for e in [["modi", _modi], ["fahren", _fahren], ["kurven", _kurven], ["hang", _hang], ["schutz", _schutz], ["impuls", _impuls], ["buegel", _buegel], ["bild", _bild]]:
		if nur == "" or nur == e[0]:
			print("== ", e[0], "  ", Time.get_ticks_msec() / 1000, " s")
			await (e[1] as Callable).call()
	if m != null:
		m.free()
	print("Dauer %d s" % (Time.get_ticks_msec() / 1000))
	if n_ok + errs.size() < (55 if nur == "" else 1):
		errs.append("nur %d Prüfungen gelaufen" % n_ok)
	if errs.is_empty():
		print("WagenFahren-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: WagenFahren-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func umbauen(name: String) -> float:
	"""-> Dauer (s), −1 = nicht fertig geworden"""
	var g: String = m.set_modus(name)
	if g != "":
		print("  ! ", g)
		return -1.0
	var t := 0.0
	while m.fahrt != null and m.fahrt.umbau() and t < 20.0:
		await fahr(0.05)
		t += 0.05
	if t >= 20.0:
		print("  hängt: ", m.fahrt.stufen, m.fahrt.werte, m.fahrt._pfad, m._xf().affine_inverse() * m.fig_pos, " ", m.fig_yaw, " ", m.huefte_h)
	return t if t < 20.0 else -1.0


func _modi() -> void:
	await neu("ziehen", {"last": 70.0})
	await fahr(1.0)
	ok("ab Werk «ziehen», 3 Modi, 15 km/h", m.modus == "ziehen" and m.modi().size() == 3 and m.tempo_grenze == 15.0 and m.fahrt == null and m.blinker == 0)
	m.tempo_grenze = 99.0
	var o: float = m.tempo_grenze
	m.tempo_grenze = 0.0
	ok("tempo_grenze 3 … 25 km/h", o == 25.0 and m.tempo_grenze == 3.0)
	m.tempo_grenze = 15.0
	ok("Gepäck auf dem Deckel: kein Mitfahren, mit Grund", "35 kg" in m.set_modus("mitfahren") and m.modus == "ziehen", m.modus_frei("mitfahren"))
	await fahr(2.0, 1.0)
	ok("in Fahrt abgelehnt, mit Grund", "Stand" in m.set_modus("buegel") and m.modus == "ziehen", m.modus_frei("buegel"))
	# what pulling does: numbers before and after a round through both modes, same start
	var werte := []
	var grund := []
	for runde in 2:
		await neu("ziehen")
		var teile: int = m._bild_n.get_child_count()
		if runde == 1:
			for q in ["mitfahren", "buegel", "mitfahren", "ziehen"]:
				var p0: Vector3 = m.com()
				var t: float = await umbauen(q)
				var kl := 0.0 if m.modus != "ziehen" else 0.4
				ok("Umbau zu «%s» in %.1f s, er bleibt stehen" % [q, t], t > 2.0 and t < 9.0 and m.modus == q and m.angekuppelt and absf(m.com().x - p0.x) < 0.30 + kl and absf(m.com().z - p0.z) < 0.02 and absf(m.tempo) < 0.03,
						"%.3f m, %.3f m/s" % [m.com().x - p0.x, m.tempo])
			await process_frame
			ok("… und kein Bildteil bleibt stehen (%d → %d)" % [teile, m._bild_n.get_child_count()], m._bild_n.get_child_count() == teile)
			ok("wieder an der Deichsel: nichts vom Umbau übrig", m.fahrt == null and m.raeder[0]["i"] == 0 and m.bp["feder_rad"] == m.p["feder_rad"] and m.kup_lokal().distance_to(m._xf().affine_inverse() * m.huefte()) < 0.05)
		else:
			await fahr(6.0)
		m.place(true)
		grund.append([m.bp, m.com_lokal, m.traegheit(), m._xf(), m.lenkung, m._deichsel_form.disabled, m.haft_masse, m.fig_pos])
		await fahr(0.3)
		await fahr(2.0, 1.0)
		await fahr(1.0, 1.0, 0.7)
		werte.append([m.com(), m.fig_pos, m.zug, m.stuetzlast])
	var ab: float = (werte[0][0] - werte[1][0]).length() + (werte[0][1] - werte[1][1]).length() + absf(werte[0][2] - werte[1][2]) + absf(werte[0][3] - werte[1][3])
	ok("ziehen nach dem Umbau wie ohne (Abweichung %.3f; zwei Läufe ohne Umbau: bis rund 0.15, weil die Kugel-Abfrage der Physik rauscht), Figur gleich" % ab, ab < 0.4 and werte[0][1] == werte[1][1])
	ok("Massen, Federn, Lage und Figur danach genau gleich", grund[0] == grund[1])
	await neu("mitfahren")
	m.set_param("last", 70.0)
	ok("beim Mitfahren höchstens 35 kg Gepäck, Deckel zu", float(m.p["last"]) == 35.0 and not m.deckel_frei())


func _fahren() -> void:
	await neu("mitfahren")
	await fahr(2.0)
	var W: float = m.total_mass * G
	var hi: float = (m.raeder[0]["pc"].x + m.raeder[1]["pc"].x) * 0.5
	var soll: float = W * (m.com().x - hi) / (m.fahrt.rad.pc.x - hi)
	ok("im Stand: %.0f kg mit Fahrer, Schwerpunkt %.0f cm hoch, Klapprad trägt %.0f N (Rechnung %.0f)" % [m.total_mass, (m.com_lokal.y + m.h_mitte) * 100.0, m.fahrt.rad.fn, soll],
			absf(m.total_mass - 145.0) < 0.5 and absf(m.fahrt.rad.fn - soll) < 12.0 and absf(m.neigung.x) < 3.0, "Nicken %.1f°" % m.neigung.x)
	var p0: Vector3 = m.com()
	await fahr(4.0)
	ok("steht still (%.1f mm)" % (m.com().distance_to(p0) * 1000.0), m.com().distance_to(p0) < 0.005)
	boden("fels")
	for v in [5.0, 15.0, 25.0]:
		await neu("mitfahren")
		m.tempo_grenze = v
		await fahr(12.0, 1.0)
		var ist := kmh()
		var gerade: float = absf(m.com().z)
		var x0: float = m.com().x
		var v0: float = m.tempo
		var t := 0.0
		var hell := false
		while absf(m.tempo) > 0.05 and t < 10.0:
			await fahr(0.05, 0.0, 0.0, 1.0)
			hell = hell or m.bremst
			t += 0.05
		var weg: float = m.com().x - x0
		ok("%.0f km/h: fährt %.1f, Bremsweg %.1f m (Rechnung bei 3 m/s²: %.1f), %.1f s" % [v, ist, weg, v0 * v0 / 6.0, t], absf(ist - v) < 0.6 and gerade < 0.3 and weg < v0 * v0 / 6.0 * 1.35 + 0.4 and hell and not m.gekippt)
	var x1: float = m.com().x
	await fahr(5.0, -1.0)
	ok("rückwärts %.1f km/h" % kmh(), absf(kmh() + 4.0) < 0.4 and m.rueckwaerts and m.com().x < x1 - 2.0)
	# let go at full speed
	await neu("mitfahren")
	m.tempo_grenze = 25.0
	await fahr(12.0, 1.0)
	var v1: float = m.tempo
	var x2: float = m.com().x
	m.loslassen()
	var motor := 0.0
	var a_max := 0.0
	var t2 := 0.0
	while absf(m.tempo) > 0.05 and t2 < 20.0:
		var vv: float = m.tempo
		await fahr(0.2, 1.0, 1.0)
		t2 += 0.2
		motor = maxf(motor, absf(m.motorkraft))
		a_max = maxf(a_max, (vv - m.tempo) / 0.2)
	ok("Loslassen bei %.0f km/h: Motoren aus, steht nach %.1f s und %.1f m, höchstens %.1f m/s²" % [v1 * 3.6, t2, m.com().x - x2, a_max], motor == 0.0 and t2 > 4.0 and t2 < 9.0 and a_max < 2.0 and not m.gekippt and m.bremst)
	await fahr(1.0, 1.0)
	ok("… bleibt stehen, bis er wieder festhält", absf(m.tempo) < 0.01)
	m.ankuppeln()
	await fahr(3.0, 1.0)
	ok("… dann fährt er weiter", m.tempo > 1.5)


func _kurven() -> void:
	boden("labor")
	for v in [5.0, 15.0, 25.0]:
		var schl := 99.0
		var roll := 0.0
		var gier := 0.0
		var gek := 0
		var abheb := 0.0
		var rmin := 99.0
		var ende := 0.0
		for lauf in mal * 2 + 1:
			await neu("mitfahren", {"last": 35.0 if lauf % 2 == 0 else 0.0})
			m.tempo_grenze = v
			await fahr(9.0 + rng.randf_range(0.0, 0.5), 1.0)
			kipp = 99.0
			luft = 0.0
			var dreh := 0.0
			var seite := 1.0 if lauf % 2 == 0 else -1.0
			var t := 0.0
			while t < 5.0:
				var lk := seite
				if lauf == mal * 2:                          # the last one: slalom with full lock
					lk = 1.0 if fmod(t, 2.2) < 1.1 else -1.0
				await fahr(0.05, 1.0, lk)
				t += 0.05
				dreh += m._om().y * 0.05
				roll = maxf(roll, absf(neig_quer()))
				if absf(m._om().y) > 0.2:
					rmin = minf(rmin, absf(m.tempo / m._om().y))
			schl = minf(schl, kipp)
			abheb = maxf(abheb, luft)
			gek += int(m.gekippt)
			if lauf < mal * 2:
				gier += absf(dreh) / (mal * 2)
			ende = kmh()
		ok("voller Einschlag aus %.0f km/h: kippt nie (%d Läufe), dreht %.0f° in 5 s, kleinster Radius %.1f m, danach %.1f km/h" % [v, mal * 2 + 1, rad_to_deg(gier), rmin, ende],
				gek == 0 and abheb < 0.03 and schl > 1.5 and gier > 1.6, "Reserve mindestens %.1f°, Neigung höchstens %.1f°, ein Rad ohne Last höchstens %.3f s" % [schl, roll, abheb])
	# the same without the curve brake
	var k15 := 0
	for lauf in 2:
		await neu("mitfahren")
		m.tempo_grenze = 15.0 if lauf == 0 else 25.0
		m.fahrt.kurvenbremse = false
		await fahr(9.0, 1.0)
		for i in 60:
			await fahr(0.05, 1.0, 1.0)
			if m.gekippt:
				break
		await fahr(0.3)
		k15 += int(m.gekippt)
	ok("Gegenprobe ohne Kurvenbremse: er kippt um (%d von 2)" % k15, k15 == 2 and not m.angekuppelt and m.fahrt.gestuerzt and m.fahrt.fahrer_kg() == 0.0)
	# steady curve: at which radius
	await neu("mitfahren")
	m.tempo_grenze = 25.0
	await fahr(9.0, 1.0)
	await fahr(6.0, 1.0, atan(0.77 / 25.0) / deg_to_rad(35.0))
	var R: float = m.tempo / maxf(m._om().y, 0.001)
	ok("sanfte Kurve: %.0f km/h bei Radius %.0f m, Kippgrenze %.2f m/s², zugelassen %.2f" % [kmh(), R, m.fahrt.a_kipp(true), m.fahrt.a_zul(true)], kmh() > 20.0 and R > 15.0 and R < 40.0 and m.blinker == 0)
	await fahr(0.6, 1.0, -1.0)
	ok("Blinker rechts, Bremslicht vor der engen Kurve", m.blinker == 1 and m.bremst)


func _hang() -> void:
	for g in [4.0, 11.0]:
		boden("gras", g)
		await neu("mitfahren")
		var y0: float = m.com().y
		await fahr(10.0, 1.0)
		var hoch := kmh()
		var auf: float = m.e_raus
		var da: bool = m.com().y > y0 + 0.5
		m.zaehler_null()
		platte.free()
		boden("gras", -g)
		await neu("mitfahren")
		await fahr(12.0, 1.0)
		var runter := kmh()
		ok("%.0f°: hinauf %.1f km/h (%.1f Wh), hinunter %.1f km/h, Akku lädt mit %.0f W (%.2f Wh)" % [g, hoch, auf, runter, -m.p_akku, m.e_rein], da and hoch > (4.0 if g > 5.0 else 9.0) and absf(runter - 15.0) < 1.0 and m.p_akku < -20.0 and m.e_rein > 0.1)
		if g > 5.0:
			await fahr(4.0, 0.0, 0.0, 1.0)
			var p: Vector3 = m.com()
			await fahr(4.0)
			ok("… hält am Hang an und bleibt stehen (%.1f mm)" % (m.com().distance_to(p) * 1000.0), m.com().distance_to(p) < 0.01)
			await neu("mitfahren", {"akku": 100.0})
			await fahr(10.0, 1.0)
			ok("… voller Akku: die Scheiben bremsen (%.1f km/h, %.0f N)" % [kmh(), m.scheibenkraft], absf(kmh() - 15.0) < 1.2 and m.scheibenkraft < -100.0 and m.soc <= 100.0)
	# across the slope, full lock both ways
	for q in [8.0, -8.0, 14.0]:
		boden("gras", 0.0, q)
		await neu("mitfahren")
		kipp = 99.0
		await fahr(5.0, 1.0)
		var v0 := kmh()
		await fahr(3.0, 1.0, 1.0 if q > 0.0 else -1.0)       # uphill: the centrifugal force points downhill
		ok("quer am Hang %.0f°: %.1f km/h, dann bergwärts gelenkt, kippt nicht (Reserve %.1f°)" % [q, v0, kipp], not m.gekippt and kipp > 0.5 and v0 > 1.5)
	boden("gras", 0.0, 24.0)
	await neu("mitfahren")
	await fahr(3.0)
	ok("quer am Hang 24° kippt er um: nichts hält ihn aufrecht", m.gekippt and not m.angekuppelt)
	for a in ["kies", "schnee"]:
		boden(a)
		await neu("mitfahren")
		await fahr(8.0, 1.0)
		var v0 := kmh()
		await fahr(4.0, 1.0, 1.0)
		var gk: bool = m.gekippt
		await fahr(4.0, 0.0, 0.0, 1.0)
		ok("%s: %.1f km/h, enge Kurve, anhalten" % [a, v0], v0 > 11.0 and not gk and not m.gekippt and absf(m.tempo) < 0.05)
	# a real ramp with its edges, up and down
	boden("gras")
	welt = Node3D.new()
	root.add_child(welt)
	GEL.hang(welt, 11.0, "gras")
	await neu("mitfahren", {"xf": Transform3D(Basis(), Vector3(-3.0, 0, 40.0))})
	m.tempo_grenze = 8.0
	var hoch2 := 0.0
	kipp = 99.0
	for i in 300:
		await fahr(0.05, 1.0)
		hoch2 = maxf(hoch2, m.com().y)
		if m.com().x > 20.0:
			break
	ok("über die Rampe 11° mit ihren Kanten (%.2f m hoch)" % hoch2, hoch2 > 1.6 and m.com().x > 19.0 and not m.gekippt, "Reserve mindestens %.1f°" % kipp)
	boden("gras", 18.0)
	await neu("mitfahren")
	await fahr(5.0, 1.0)
	ok("18° hinauf: zu steil zum Mitfahren (Klapprad hebt ab), gemeldet oder gekippt, nie schöngerechnet", m.gekippt or m.modus_info()["zu_steil"], "gekippt %s" % m.gekippt)
	boden("gras")
	welt.free()


func gelaende(h: Callable) -> void:
	"""Wiese mit der Höhe h(x, z), Raster 1 m wie im Bergtal"""
	if platte != null:
		platte.free()
	platte = StaticBody3D.new()
	platte.collision_layer = 1
	platte.set_meta("boden", "gras")
	var sh := HeightMapShape3D.new()
	sh.map_width = 81
	sh.map_depth = 81
	var d := PackedFloat32Array()
	for j in 81:
		for i in 81:
			d.append(h.call(float(i - 40), float(j - 40)))
	sh.map_data = d
	var cs := CollisionShape3D.new()
	cs.shape = sh
	platte.add_child(cs)
	root.add_child(platte)


func _schutz() -> void:
	# standing still in the middle of a steep slope: only with the brake on the front wheel
	var rutscht := []
	for mit in [true, false]:
		boden("gras", -24.0)
		await neu("mitfahren")
		m.fahrt.vorne_bremse = mit
		m.fahrt.hangschutz = mit
		m.tempo_grenze = 4.0
		await fahr(3.0, 1.0)
		var x0: float = m.com().x
		await fahr(5.0, 0.0, 0.0, 1.0)
		rutscht.append([m.com().x - x0, absf(m.tempo), m.gekippt])
	ok("24° hinunter, Bremse ganz gezogen: steht nach %.1f m; ohne die Bremse am Klapprad rutscht er %.1f m" % [rutscht[0][0], rutscht[1][0]],
			rutscht[0][0] < 2.0 and rutscht[0][1] < 0.03 and not rutscht[0][2] and (rutscht[1][0] > 2.0 * rutscht[0][0] + 0.5 or rutscht[1][2]), "%s" % [rutscht])
	var steil := func(x: float, _z: float) -> float: return -tan(deg_to_rad(24.0)) * clampf(x - 10.0, 0.0, 8.0)
	gelaende(steil)
	await neu("mitfahren", {"xf": Transform3D(Basis(), Vector3(-5, 0, 0))})
	var v_kante := 0.0
	var v_hang := 0.0
	for i in 500:
		await fahr(0.05, 1.0)
		if absf(m.com().x - 10.0) < 0.2:
			v_kante = maxf(v_kante, kmh())
		if m.com().x > 11.5 and m.com().x < 16.5:
			v_hang = maxf(v_hang, kmh())
		if m.com().x > 22.0:
			break
	ok("mit 15 km/h auf eine Kante zu, dahinter 8 m weit 24° hinunter: an der Kante %.1f, am Hang höchstens %.1f km/h, unten ohne Kippen" % [v_kante, v_hang],
			m.com().x > 22.0 and not m.gekippt and v_kante < 7.0 and v_hang < 6.5 and v_hang > 1.0)
	# places where he would tip over: [name, reason, ground]
	for e in [["quer 22°", "quer", func(x: float, z: float) -> float: return -tan(deg_to_rad(22.0)) * smoothstep(9.0, 14.0, x) * z],
			["45° hinunter", "runter", func(x: float, _z: float) -> float: return -clampf(x - 10.0, 0.0, 6.0)],
			["25° hinauf", "hinauf", func(x: float, _z: float) -> float: return tan(deg_to_rad(25.0)) * clampf(x - 10.0, 0.0, 8.0)]]:
		gelaende(e[2])
		await neu("mitfahren", {"xf": Transform3D(Basis(), Vector3(-5, 0, 0))})
		await fahr(12.0, 1.0)
		var h: String = m.modus_info()["hang_halt"]
		var p0: Vector3 = m.com()
		await fahr(4.0, 1.0)
		var ruhig: float = m.com().distance_to(p0)
		var gk: bool = m.gekippt
		await fahr(4.0, -1.0)
		ok("%s voraus: hält bei x = %.1f m an («%s»), steht (%.1f mm), rückwärts fährt er weg" % [e[0], p0.x, h, ruhig * 1000.0],
				not gk and h == e[1] and p0.x > 6.0 and p0.x < 13.0 and ruhig < 0.01 and not m.gekippt and m.com().x < p0.x - 1.5)
		await neu("mitfahren", {"xf": Transform3D(Basis(), Vector3(-5, 0, 0))})
		m.fahrt.hangschutz = false
		var v_max := 0.0
		for i in 280:
			await fahr(0.05, 1.0)
			v_max = maxf(v_max, kmh())
		ok("… Gegenprobe ohne Hangschutz: %s" % ("er kippt um" if m.gekippt else "er schiesst mit %.0f km/h hinunter" % v_max), m.gekippt or e[1] == "runter" and v_max > 20.0, "x = %.1f m" % m.com().x)
	boden("gras")


func _impuls() -> void:
	"""ohne Boden: der Impuls ändert sich genau um das Gewicht (und die Kraft am Bügel), der Drehimpuls gar nicht"""
	boden("labor")
	for q in ["mitfahren", "buegel"]:
		await neu(q)
		await fahr(3.0, 1.0)
		platte.collision_layer = 0
		await fahr(0.1, 1.0)
		var n := 0
		var rest := Vector3.ZERO
		var paar := 0.0
		var alt: Vector3 = m._v() * m.total_mass
		var L0: Vector3 = m._om()
		for i in 20:
			var F := Vector3(0, -G * m.total_mass, 0)
			b.cmd = Vector3(0, 1, 0)
			b.step(dt)
			m.step(dt)
			F += m.fahrt.buegel.f_wagen
			if q == "mitfahren":
				var vx: float = m.tempo                        # (the head wind)
				F -= m._xf().basis.x * 0.36 * vx * absf(vx)
			paar = maxf(paar, (m.fahrt.buegel.f_wagen + m.fahrt.buegel.f_figur).length())
			await physics_frame
			await process_frame
			var P: Vector3 = m._v() * m.total_mass
			rest += (P - alt) / dt - F
			alt = P
			n += 1
		ok("%s ohne Boden: es bleiben %.2f N (Gewicht %.0f N), Bügelpaar %.6f N" % [q, rest.length() / n, m.total_mass * G, paar], rest.length() / n < 3.0 and paar < 0.001, "Drehung %s → %s" % [L0, m._om()])
		platte.collision_layer = 1


func _buegel() -> void:
	boden("labor")
	for e in [["gehen", 6.0], ["joggen", 12.0], ["skates", 20.0]]:
		await neu("buegel", {"last": 70.0})
		m.set_gangart(e[0])
		await fahr(12.0, 1.0)
		var v := kmh()
		var vf: float = m.fig_v * 3.6
		var z: float = m.fahrt.buegel.zug
		var d: float = (m._xf() * m.fahrt.buegel.griff_lokal() - m.fig_pos).length()
		await fahr(4.0, 1.0, 0.6)
		var kurve: float = rad_to_deg(absf(wrapf(m.fig_yaw - m.fahrt._yaw(), -PI, PI)))
		var hielt: bool = m.angekuppelt
		await fahr(5.0, 1.0)
		m.loslassen()
		var x0: Vector3 = m.com()
		var v0: float = m.tempo
		var t := 0.0
		var motor := 0.0
		while absf(m.tempo) > 0.05 and t < 12.0:
			await fahr(0.1, 1.0)
			t += 0.1
			motor = maxf(motor, absf(m.motorkraft))
		ok("%s: Wagen %.1f, Figur %.1f km/h, er zieht mit %.0f N; Kurve (Knick %.0f°); losgelassen steht er nach %.1f s und %.1f m" % [e[0], v, vf, z, kurve, t, m.com().distance_to(x0)],
				absf(v - e[1]) < 0.5 and absf(vf - v) < 0.4 and z > 10.0 and z < 80.0 and hielt and kurve < 50.0 and motor == 0.0 and t < v0 * 1.4 + 1.0 and not m.gekippt)
		await fahr(2.0)
		m.ankuppeln()
		await fahr(14.0)
		var wieder: bool = m.angekuppelt and not m.fahrt.umbau()
		await fahr(4.0, 1.0)
		ok("… sie geht wieder hin und fasst den Bügel", wieder and m.angekuppelt and m.tempo > 1.0, "%.1f km/h" % kmh())
	await fahr(4.0, 0.0, 0.0, 1.0)
	await fahr(3.0, 0.0)
	var ruhe: float = absf(m.fahrt.buegel.zug_roh)
	m.set_gangart("gehen")
	await fahr(3.0, -1.0)
	ok("im Stand keine Kraft (%.1f N), langsam rückwärts (%.1f km/h)" % [ruhe, kmh()], ruhe < 5.0 and kmh() < -1.0 and m.angekuppelt)
	boden("gras", 9.0)
	await neu("buegel")
	m.set_gangart("skates")
	await fahr(8.0, 1.0)
	ok("Inlineskates 9° hinauf: er merkt, dass das Klapprad abheben würde, und bleibt stehen", m.modus_info()["zu_steil"] and m.angekuppelt and not m.gekippt and absf(m.tempo) < 0.3, "%.2f m/s" % m.tempo)
	for e in [[8.0, "gehen"], [3.0, "skates"], [-8.0, "gehen"], [-8.0, "skates"]]:
		for a in [e[1]]:
			var g: float = e[0]
			boden("gras", g)
			await neu("buegel")
			m.set_gangart(a)
			await fahr(9.0, 0.7)
			var S: float = 75.0 * G * sin(deg_to_rad(g))
			ok("Hang %.0f° %s: %.1f km/h, Kraft am Bügel %.0f N (Gewicht am Hang %.0f)" % [g, a, kmh(), m.fahrt.buegel.zug, S], m.angekuppelt and not m.gekippt and (absf(m.fahrt.buegel.zug - S) < 40.0 if a == "skates" else true) and kmh() > 2.0)
	boden("labor")
	await neu("buegel", {"last": 70.0})
	m.set_gangart("skates")
	await fahr(10.0, 1.0)
	kipp = 99.0
	await fahr(5.0, 1.0, 1.0)
	ok("Inlineskates 20 km/h, voller Einschlag: kippt nicht, sie hält sich (Reserve %.1f°)" % kipp, not m.gekippt and m.angekuppelt and kipp > 1.0)


func _bild() -> void:
	boden("labor")
	await neu("mitfahren")
	var fig = m.figur
	var hand := 0.0
	var fuss := 0.0
	var bein := 9.0
	for lk in [0.0, 1.0, -1.0]:
		await fahr(2.0, 0.15, lk)
		m.fahrt.bild()
		m._figur_bild()
		var iv: Transform3D = m._xf().affine_inverse()
		for i in 2:
			var s := -1 if i == 0 else 1
			hand = maxf(hand, (iv * (fig._arm2[i][1].global_transform * Vector3(0, -fig.UNTERARM, 0))).distance_to(m.fahrt._griff(s)))
			fuss = maxf(fuss, absf((iv * (fig._bein[i][1].global_transform * Vector3(0, -fig.UNTERSCHENKEL, 0))).distance_to(m.fahrt._fuss(s)) - Vector2(0.05, 0.09).length()))
			for q in 21:                                     # thigh and shank against the lid (a box 1.00 × 0.60, top at 62 cm)
				for t in [[fig._bein[i][0], 0.43, 0.075], [fig._bein[i][1], 0.40, 0.055]]:
					var p: Vector3 = iv * (t[0].global_transform * Vector3(0, -float(t[1]) * q / 20.0, 0))
					var d := Vector3(absf(p.x) - 0.5, absf(p.y - m.h_lokal(0.60)) - 0.02, absf(p.z) - 0.30)
					bein = minf(bein, Vector3(maxf(d.x, 0), maxf(d.y, 0), maxf(d.z, 0)).length() - float(t[2]))
	ok("sitzt: Hände am Lenker (%.0f mm daneben), Füsse auf den Rasten (%.0f mm), Beine %.0f mm vom Deckel" % [hand * 1000.0, fuss * 1000.0, bein * 1000.0], hand < 0.012 and fuss < 0.025 and bein > -0.012)
	ok("sie hängt am Wagen selbst, nichts hinkt nach", fig.get_parent() == m._bild_n)
	# the wheel on its way out: never in the tub, never in the ground, not through the skids
	var r = m.fahrt.rad
	var frei := 9.0
	for i in 101:
		r.f = i / 100.0
		var s: Array = r.stellung()
		var t := float(s[2]) * PI * 0.5
		var hoehe: float = 0.12 * sin(t) + 0.03
		if float(s[0]) < 0.48 + 0.15 and i < 60:
			frei = minf(frei, 0.342 - (float(s[1]) + hoehe))
		frei = minf(frei, float(s[1]) + 0.03 - hoehe)
	r.f = 1.0
	ok("Klapprad beim Ausfahren frei (%.0f mm)" % (frei * 1000.0), frei > -0.002)
	for a in ["gehen", "joggen", "skates"]:
		await neu("buegel")
		m.set_gangart(a)
		await fahr(8.0, 1.0)
		hand = 0.0
		var tief := 9.0
		var hoch := -9.0
		for k in 120:
			await fahr(dt * 1.01, 1.0)
			var fx: Transform3D = m.figur_xf()
			for i in 2:
				var s := -1 if i == 0 else 1
				var gx: Transform3D = m._xf()
				gx.origin += m._v() * dt
				hand = maxf(hand, (fig_arm(i)).distance_to(gx * m.fahrt.buegel._hand(s)))
				var unten := 9.0
				for x in [-0.08, 0.05, 0.18]:
					var p: Vector3 = m.figur._fuss[i].global_transform * Vector3(x, -0.09 - (0.075 if a == "skates" else 0.0), 0)
					unten = minf(unten, p.y)
				tief = minf(tief, unten)
				hoch = maxf(hoch, unten)
		ok("%s: Hände am Bügel (%.0f mm), Füsse höchstens %.0f mm im Boden" % [a, hand * 1000.0, -tief * 1000.0], hand < 0.03 and tief > -0.012 and (hoch < 0.01 if a == "skates" else hoch > 0.05), "gehoben bis %.0f mm" % (hoch * 1000.0))
	# 2 × as big, and 60 steps / s
	await neu("mitfahren", {"g": 2.0, "xf": Transform3D(Basis(), Vector3.ZERO)})
	await fahr(14.0, 1.0)
	await fahr(4.0, 1.0, 1.0)
	ok("2 × gross: fährt und kippt nicht", not m.gekippt and m.angekuppelt and m.tempo > 0.8, "%.2f m/s" % m.tempo)
	Engine.physics_ticks_per_second = 60
	dt = 1.0 / 60.0
	await neu("mitfahren")
	m.tempo_grenze = 25.0
	await fahr(10.0, 1.0)
	var v := kmh()
	await fahr(5.0, 1.0, 1.0)
	ok("60 Schritte / s: %.1f km/h, enge Kurve ohne Kippen" % v, v > 23.0 and not m.gekippt)
	Engine.physics_ticks_per_second = 120
	dt = 1.0 / 120.0


func fig_arm(i: int) -> Vector3:
	return m.figur._arm2[i][1].global_transform * Vector3(0, -m.figur.UNTERARM, 0)
