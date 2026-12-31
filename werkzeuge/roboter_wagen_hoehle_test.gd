extends SceneTree
## CI: --fixed-fps 60
## Test «Wanderwagen Schritt 2 in der Höhle und draussen im Bergtal» (freigegeben, Nr. robi-4 Punkt 6; hoehle_labor.gd / hoehle_roboter.gd),
## ohne Bild, mit der echten Welt (main.tscn):
##   1. alle anderen Modelle Zahl für Zahl wie vorher: Blickrichtung, Länge, Ort der Kamera (ANDERE), ihre Leiste ohne die Zeile «Wanderwagen»
##   2. in der Halle: Zeile «Wanderwagen» mit Text, Gepäck 35 kg, Mitfahren, Licht «automatisch» leuchtet (dunkel), Mast, Kamera folgt dem
##      Wagen, nicht dem Kopf am Mast · an der Deichsel durch den Gang hinaus
##   3. draussen auf einer flachen Wiese: Mitfahren mit 25 eingestellt höchstens WAGEN_TAL_KMH, auch 2 × gross · Joggen am Zugbügel ·
##      Zelt auf und ab (Bremse und Ankuppeln von selbst) · umkippen und «Neu hinstellen»
##   4. zurück ins Labor und wieder hinaus: Zelt eingepackt, nichts klemmt
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_wagen_hoehle_test.gd" -- --no-update --no-tour
##   Schalter: --messen (nur Zahlen für ANDERE) · --bruecke (nur Bericht: was auf den Brücken passiert) ·
##     --hang (nur Bericht: 40 Fahrten geradeaus im Tal, Weg und Ausgang) · --ausgang (nur Bericht: 10-mal mitfahrend aus der Höhle; --spur = mit
##     allen Werten) · --saat 7
## Ende: «WagenHöhle-Test OK» oder «SCRIPT ERROR: WagenHöhle-Test: …» (Exit-Code 0 / 1).

const Bt = preload("res://scripts/bergtal.gd")
const HL = preload("res://scripts/hoehle_labor.gd")
# Modell -> [Blickrichtung x z, Länge, Kamera x y z] in der Halle, gemessen vor dem Umbau (Wagen: nur die Blickrichtung an der Deichsel)
const ANDERE := { "8": [-0.94, -0.342, 1.372, 20.074, 1.869, 0], "2": [-0.94, -0.342, 0.454, 18.499, 1.272, 0], "k4": [-0.94, -0.342, 0.549, 18.53, 1.334, 0], "kp": [-0.94, -0.342, 1.018, 19.072, 1.903, 0], "robi": [-0.94, -0.342, 0.648, 18.636, 2.3, 0], "q4": [-0.94, -0.342, 0.3, 18.219, 1.365, 0], "mover": [-0.94, -0.342, 0.3, 18.216, 1.366, 0], "wagen": [-0.94, -0.342] }

var main
var hl
var b
var robo
var errs := []
var n_ok := 0
var _halt_text := ""


var nur_schlucht := false              # roboter_wagen_schlucht_test.gd


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _sek(s: float) -> void:
	for i in int(s * 60.0):
		await process_frame


func warten(f: Callable, s: float) -> bool:
	for i in int(s * 60.0):
		if bool(f.call()):
			return true
		await process_frame
	return bool(f.call())


func tu(id: String, wert = null) -> bool:
	return bool(hl.control({"do": "wagen", "id": id, "value": wert})["ok"])


func knopf(id: String) -> void:
	var k: Button = hl._w["wagen_" + id]
	if not k.is_visible_in_tree():
		ok("Knopf «%s» ist zu sehen" % id, false)
	k.pressed.emit()


func text() -> String:
	return (hl._w["wagen_text"] as Label).text


func umgebaut(id: String) -> bool:
	return await warten(func(): return robo.model.modus == id and (robo.model.fahrt == null or not robo.model.fahrt.umbau()), 25.0)


func _run() -> void:
	main.set_scene("bergtal")
	ok("Bergtal geladen", await warten(func(): return main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null, 300.0))
	await _sek(1.5)
	b = main.scenes.data.get("bergtal", null)
	hl = main.explore.get_node_or_null("hoehle_labor")
	main.explore.frei_erkunden()
	await _sek(0.5)
	var vor := HL.tal_xz(-6.0, 0.0)
	main.explore.person.place(b.W(Vector3(vor.x, Bt.H(vor.x, vor.y), vor.y)))
	ok("Höhle gebaut", await warten(func(): return bool(hl.info()["gebaut"]), 60.0))
	hl.control({"do": "hin"})
	ok("im Labor der Höhle (Auswahl)", await warten(func(): return str(hl.modus) == "wahl", 60.0))
	robo = hl.robo
	var a := OS.get_cmdline_user_args()
	if "--hang" in a:
		await _streifzug()
		quit(0)
		return
	if "--ausgang" in a:
		hl.control({"do": "wahl", "modell": "wagen", "gang": "h3"})
		hl.control({"do": "los"})
		await _sek(0.5)
		tu("gepaeck", 35)
		tu("fahrart", "mitfahren")
		await umgebaut("mitfahren")
		print("Höhlenausgang: ", await _ausgang(10))
		quit(0)
		return
	if nur_schlucht:
		await _los_mit(35)
		await _schlucht()
		if errs.is_empty():
			print("WagenSchlucht-Test OK (%d Prüfungen)" % n_ok)
		else:
			printerr("SCRIPT ERROR: WagenSchlucht-Test: ", "; ".join(PackedStringArray(errs)))
		quit(0 if errs.is_empty() else 1)
		return
	if "--bruecke" in a:
		await _bruecke()
		quit(0)
		return
	await _andere("--messen" in a)
	if not "--messen" in a:
		for t in [_halle, _tal, _zurueck]:
			print("== ", t.get_method(), "  ", Time.get_ticks_msec() / 1000, " s")
			await (t as Callable).call()
	print("Dauer %d s" % (Time.get_ticks_msec() / 1000))
	if errs.is_empty():
		print("WagenHöhle-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: WagenHöhle-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _andere(messen: bool) -> void:
	var cam := Camera3D.new()
	root.add_child(cam)
	var alle := {}
	for v in ["8", "2", "k4", "kp", "robi", "q4", "mover", "wagen"]:
		hl.control({"do": "wahl", "modell": v, "gang": "auto"})
		await _sek(0.1)
		var r: Vector3 = robo.richtung()
		robo._cam_dist = 0.0
		robo._cam_ok = false
		robo.kamera(cam, 0.01, 0.0, 0.0, 0.0, 0.42, Callable())
		var k: Vector3 = hl.lokal(cam.global_position)
		alle[v] = [snappedf(r.x, 0.001), snappedf(r.z, 0.001)] + ([] if v == "wagen" else [snappedf(robo.laenge(), 0.001), snappedf(k.x, 0.001), snappedf(k.y, 0.001), snappedf(k.z, 0.001)])
		robo._cam_dist = 0.0
		robo._cam_ok = false
	cam.free()
	if messen:
		print("MESSEN ", alle)
		return
	for v in alle:
		var gleich: bool = ANDERE.has(v) and ANDERE[v].size() == alle[v].size()
		for i in alle[v].size():
			gleich = gleich and absf(float(ANDERE[v][i]) - float(alle[v][i])) < 0.003
		ok("%s: Blickrichtung%s wie vor dem Umbau" % [v, "" if v == "wagen" else ", Länge und Kamera"], gleich, "%s / %s" % [ANDERE.get(v), alle[v]])
	for v in ["kp", "q4"]:
		hl.control({"do": "wahl", "modell": v, "gang": "auto"})
		hl.control({"do": "los"})
		await _sek(0.3)
		ok("%s: keine Zeile «Wanderwagen», /control «wagen» ohne Wirkung" % v, not (hl._w["wagen"] as Control).visible and not tu("licht") and (hl._w["pro"] as Control).visible == (v == "kp"))
		robo.ins_labor()
		hl.modus = "wahl"


func _halle() -> void:
	hl.control({"do": "wahl", "modell": "wagen", "gang": "h3"})
	hl.control({"do": "los"})
	await _sek(0.6)
	var m = robo.model
	ok("beginnt an der Deichsel mit 70 kg, Zeile «Wanderwagen» da", m.modus == "ziehen" and float(m.p["last"]) == 70.0 and (hl._w["wagen"] as Control).is_visible_in_tree()
			and not (hl._w["wagen_gangart"] as Control).visible, text())
	var offen: bool = hl._w["wagen_knoepfe"].visible
	ok("auf kleinen Bildschirmen beginnt das Feld eingeklappt, sonst offen", offen != hl._klein())
	knopf("zeile")
	ok("die Zeile «Wanderwagen» klappt die Knöpfe ein und aus", hl._w["wagen_knoepfe"].visible != offen)
	if offen:
		knopf("zeile")
	knopf("fahrart")
	await _sek(0.1)
	ok("Mitfahren mit 70 kg: abgelehnt, der Grund steht da", m.modus == "ziehen" and text().contains("höchstens 35 kg"), text())
	knopf("gepaeck")
	await _sek(0.5)
	m = robo.model
	ok("Gepäck 35 kg, er steht am gleichen Ort", float(m.bp["last"]) == 35.0 and (hl._w["wagen_gepaeck"] as Button).text.contains("35 kg") and robo.tal_pos().distance_to(b.V(robo.start_xf.origin)) < 1.5,
			"%.2f m" % robo.tal_pos().distance_to(b.V(robo.start_xf.origin)))
	knopf("licht")
	await _sek(0.3)
	ok("Licht «automatisch»: in der Höhle ist es dunkel, es leuchtet im Stand", m.aufbau.licht.modus == "auto" and m.aufbau.licht.dunkel and m.aufbau.licht.an)
	knopf("mast")
	await _sek(0.2)
	ok("Mast niedrig", m.aufbau.mast.stufe == 1 and (hl._w["wagen_mast"] as Button).text.contains("1,45 m"), (hl._w["wagen_mast"] as Button).text)
	var r0: Vector3 = robo.richtung()
	tu("schwenk", 120)
	ok("Kopf am Mast geschwenkt: Blickrichtung und Kamera bleiben", robo.richtung().dot(r0) > 0.999 and m.robot_cam == m.aufbau.mast.kamera)
	knopf("fahrart")
	ok("Umbau zum Mitfahren", await umgebaut("mitfahren"))
	await _sek(0.3)
	ok("Text: Mitfahren", text().contains("Mitfahren · 0 von 15 km/h"), text())
	lenken_zu(hl.W(0.0, 0.0, 0.0), 0.4)
	await _sek(2.0)
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	ok("in der Halle: er fährt", m.tempo * 3.6 > 4.0 and not m.gekippt, "%.1f km/h" % (m.tempo * 3.6))
	await warten(func(): return absf(m.tempo) < 0.03 and hl.platte_offen(), 60.0)
	# (right behind the plate the ground falls by 30° and then lies across: riding he would tip over there, so he stops at the top)
	var z := await _ausgang(2)
	ok("mitfahrend hinaus: er kippt nicht, sondern hält am Ausgang an und sagt warum", int(z.get("hält an", 0)) == 2 and _halt_text.contains("er hält an"), "%s, %s" % [z, _halt_text])
	var x0: float = hl.lokal(m.com()).x
	hl.control({"do": "fahren", "v": -0.6, "r": 0.0})
	await _sek(3.0)
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	ok("… und rückwärts kommt er wieder weg", hl.lokal(m.com()).x > x0 + 1.0 and not m.gekippt, "%.1f m" % (hl.lokal(m.com()).x - x0))
	await warten(func(): return absf(m.tempo) < 0.03 and hl.platte_offen(), 60.0)
	ok("Umbau zur Deichsel", tu("fahrart", "ziehen") and await umgebaut("ziehen"))
	ok("hinaus durch den Gang", await _hinaus(), "%s, gekippt %s" % [hl.lokal(m.com()), m.gekippt])


func lenken_zu(ziel: Vector3, v: float) -> void:
	var d: Vector3 = ziel - robo.model.com()
	d.y = 0.0
	hl.control({"do": "fahren", "v": v, "r": clampf(-robo.richtung().signed_angle_to(d.normalized(), Vector3.UP) * 2.0, -1.0, 1.0)})


func _hinaus() -> bool:
	for i in 700:
		var q: Vector3 = hl.lokal(robo.model.com())
		if q.x < -9.0:
			break
		lenken_zu(hl.W(q.x - 3.0, q.y, 0.0), 0.7)
		await _sek(0.1)
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	await _sek(3.0)
	return hl.lokal(robo.model.com()).x < -6.0 and not robo.model.gekippt and not robo.innen


static func _flach() -> Array:
	"""[Start (Tal x, z), Richtung]: das flachste gerade Stück von 70 m Länge auf Wiese"""
	var best := [Vector2.ZERO, Vector2.RIGHT]
	var bw := INF
	for x in range(-600, 601, 40):
		for z in range(-600, 601, 40):
			if Bt.zone(x, z) != "meadow":
				continue
			for k in 4:
				var d := Vector2.from_angle(TAU * k / 8.0)
				var s := 0.0
				var alt := Bt.H(x, z)
				for i in range(1, 19):
					var p := Vector2(x, z) + d * 4.0 * i
					var h := Bt.H(p.x, p.y)
					var q := p + d.orthogonal() * 2.0
					s = maxf(s, maxf(absf(h - alt), absf(Bt.H(q.x, q.y) - h)))
					alt = h
				if s < bw:
					bw = s
					best = [Vector2(x, z), d]
	print("  flachste Strecke: %s Richtung %s, höchstens %.0f cm auf 4 m" % [best[0], best[1], bw * 100.0])
	return best


func stellen(p: Vector2, d: Vector2) -> void:
	var w3: Vector3 = b.W(Vector3(p.x, Bt.H(p.x, p.y), p.y))
	var r: Vector3 = b.W(Vector3(p.x + d.x, 0, p.y + d.y)) - b.W(Vector3(p.x, 0, p.y))
	robo._wagen_stellen(w3, r.normalized())


func _fahrt(s: float) -> float:
	"""Vollgas geradeaus; -> höchstes Tempo (km/h, echt)"""
	var mx := 0.0
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	for i in int(s * 60.0):
		await process_frame
		mx = maxf(mx, absf(float(robo.model.tempo_echt())) * 3.6)
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	return mx


func _tal() -> void:
	var m = robo.model
	var fl := _flach()
	stellen(fl[0], fl[1])
	ok("Umbau zum Mitfahren", tu("fahrart", "mitfahren") and await umgebaut("mitfahren"))
	ok("auf der Wiese, er sitzt, draussen ist das Tempo begrenzt", not m.gekippt and m.modus == "mitfahren" and m.tempo_deckel == robo.WAGEN_TAL_KMH)
	tu("tempo", 25)
	var v := await _fahrt(13.0)
	ok("Mitfahren, 25 km/h eingestellt: draussen höchstens %.0f" % robo.WAGEN_TAL_KMH, v > robo.WAGEN_TAL_KMH - 2.0 and v < robo.WAGEN_TAL_KMH + 1.0 and not m.gekippt and m.tempo_grenze == 25.0, "%.1f km/h" % v)
	ok("steht", await warten(func(): return absf(m.tempo) < 0.03, 12.0))
	ok("Umbau zum Zugbügel", tu("fahrart", "buegel") and await umgebaut("buegel"))
	await _sek(0.2)
	knopf("gangart")
	await _sek(0.2)
	ok("Joggen", (hl._w["wagen_gangart"] as Button).text == "Joggen" and m.fahrt.buegel.gangart == "joggen")
	stellen(fl[0], fl[1])
	v = await _fahrt(9.0)
	ok("sie joggt hinter dem Wagen", v > 9.0 and m.angekuppelt and not m.gekippt, "%.1f km/h, %s" % [v, text()])
	await warten(func(): return absf(m.tempo) < 0.03, 12.0)
	ok("Umbau zur Deichsel", tu("fahrart", "ziehen") and await umgebaut("ziehen"))
	stellen(fl[0], fl[1])
	await _sek(1.0)
	knopf("zelt")
	ok("Zelt steht auf der Wiese", await warten(func(): return m.aufbau.zelt.steht(), 30.0), text())
	await _sek(0.2)
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	await _sek(1.5)
	ok("mit offenem Zelt fährt er nicht", absf(m.tempo) < 0.05 and text().contains("Zelt"), text())
	hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
	ok("Mitfahren mit offenem Zelt: abgelehnt", not tu("fahrart", "mitfahren") and robo.wagen_grund.contains("Zelt"), robo.wagen_grund)
	await _sek(9.0)
	ok("… der Grund verschwindet nach ein paar Sekunden", robo.wagen_grund == "" and text().contains("Das Zelt steht"), text())
	knopf("zelt")
	ok("abgebaut, Bremse los, wieder angekuppelt", await warten(func(): return m.aufbau.zelt.zu() and not m.feststell and m.angekuppelt and not m.wird_angehoben(), 30.0))
	v = await _fahrt(4.0)
	ok("und zieht weiter", v > 2.0, "%.1f km/h" % v)
	await _sek(3.0)
	tu("fahrart", "mitfahren")
	await umgebaut("mitfahren")
	m.chassis.angular_velocity = m.body_xf().basis.x * 7.0
	ok("umgekippt: Knopf «Neu hinstellen»", await warten(func(): return m.gekippt, 8.0))
	await _sek(1.0)
	ok("… und Text", (hl._w["wagen_los"] as Button).text == "Neu hinstellen" and text().contains("UMGEKIPPT"), text())
	knopf("los")
	await _sek(1.0)
	ok("steht wieder, er sitzt", not m.gekippt and m.angekuppelt and m.fahrt.werte["sitz"] == 1.0 and absf(m.tempo) < 0.1)


func _los_mit(kg: int) -> void:
	hl.control({"do": "wahl", "modell": "wagen", "gang": "h3"})
	hl.control({"do": "los"})
	await _sek(0.5)
	tu("gepaeck", kg)


func _schlucht() -> void:
	"""an der Hängebrücke Tüfelsschlund (20 m tief, der Belag trägt nur Figuren) stürzt er in keiner Fahrart hinunter"""
	var c: Vector2 = Bt.GORGE_BRIDGE
	var m = robo.model
	for art in ["ziehen", "mitfahren", "buegel"]:
		stellen(Vector2(c.x - 60.0, c.y), Vector2.RIGHT)
		await _sek(1.0)
		if m.modus != art:
			tu("fahrart", art)
			await umgebaut(art)
		stellen(Vector2(c.x - 16.0, c.y), Vector2.RIGHT)
		await _sek(1.0)
		var t := ""
		for i in 40:
			var p: Vector3 = robo.tal_pos()
			lenken_zu(b.W(Vector3(p.x + 4.0, p.y, c.y)), 0.6)
			await _sek(0.5)
			if text().contains("Kante") or text().contains("er hält an"):
				t = text()
		var q: Vector3 = robo.tal_pos()
		hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
		ok("Schlucht, %s: bleibt oben und sagt warum" % art, not m.gekippt and m.angekuppelt and q.y > 95.0 and q.x < c.x - 7.0 and t != "", "x %+.1f m, Höhe %.1f, %s" % [q.x - c.x, q.y, t])
		if art == "ziehen":
			hl.control({"do": "fahren", "v": -1.0, "r": 0.0})
			await _sek(4.0)
			hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
			ok("… und rückwärts kommt er wieder weg", robo.tal_pos().x < q.x - 0.8 and not m.gekippt, "%.1f m" % (q.x - robo.tal_pos().x))


func _zurueck() -> void:
	var m = robo.model
	robo.ins_labor()
	hl.modus = "wahl"
	hl.control({"do": "los"})
	await _sek(1.0)
	ok("zurück im Labor und wieder los: er sitzt, das Tempo ist drinnen frei", robo.model.modus == "mitfahren" and not robo.model.gekippt and robo.model.tempo_deckel == INF)
	m = robo.model
	tu("fahrart", "ziehen")
	await umgebaut("ziehen")
	knopf("zelt")
	await _sek(4.0)
	robo.ins_labor()
	hl.modus = "wahl"
	hl.control({"do": "los"})
	await _sek(1.0)
	ok("mit halbem Zelt zurück und wieder los: eingepackt, Bremse los, angekuppelt", m.aufbau.zelt.zu() and not m.feststell and m.angekuppelt)
	hl.control({"do": "zurueck"})
	await _sek(0.3)
	ok("bei der Figur ist das Feld weg", not (hl._w["wagen"] as Control).is_visible_in_tree())
	robo.set_groesse(2.0, false)
	hl.control({"do": "hin"})
	await warten(func(): return str(hl.modus) == "wahl", 30.0)
	hl.control({"do": "los"})
	await _sek(0.5)
	m = robo.model
	tu("gepaeck", 20)
	tu("fahrart", "mitfahren")
	await umgebaut("mitfahren")
	tu("tempo", 25)
	var fl := _flach()
	stellen(fl[0], fl[1])
	var v := await _fahrt(12.0)
	ok("2 × gross: draussen auch höchstens %.0f km/h (echt)" % robo.WAGEN_TAL_KMH, m.g == 2.0 and v > robo.WAGEN_TAL_KMH - 3.0 and v < robo.WAGEN_TAL_KMH + 1.0, "%.1f km/h" % v)
	robo.set_groesse(1.0, false)
	hl.control({"do": "zurueck"})


func _bruecke() -> void:
	"""Bericht: über die Hängebrücke Tüfelsschlund, Mitfahren und an der Deichsel"""
	for d in b.decks:
		print("Brücke bei %s, %.0f × %.1f m: Belag %.1f, Boden darunter %.1f" % [d[0], (d[1] as Vector2).x * 2.0, (d[1] as Vector2).y * 2.0, float(d[3]), Bt.H((d[0] as Vector2).x, (d[0] as Vector2).y)])
	var c: Vector2 = Bt.GORGE_BRIDGE
	for x in range(-20, 21, 2):
		print("  x %+d m: Boden %.1f, begehbar (Figur) %.1f" % [x, Bt.H(c.x + x, c.y), b.gy(b.W(Vector3(c.x + x, 0, c.y)).x, b.W(Vector3(c.x + x, 0, c.y)).z) + b.h0])
	hl.control({"do": "wahl", "modell": "wagen", "gang": "h3"})
	hl.control({"do": "los"})
	await _sek(0.5)
	tu("gepaeck", 35)
	tu("fahrart", "mitfahren")
	await umgebaut("mitfahren")
	for d in b.decks:                                       # every bridge along its longer side, riding, 7 m before … 7 m behind
		var h: Vector2 = d[1]
		var laengs := (Vector2.RIGHT if h.x >= h.y else Vector2.DOWN).rotated(float(d[2]))
		stellen((d[0] as Vector2) - laengs * (maxf(h.x, h.y) + 7.0), laengs)
		await _sek(0.6)
		var tief := INF
		var aus := "kommt nicht bis zur Brücke"
		for i in 100:
			var p: Vector3 = robo.tal_pos()
			var q: Vector2 = Vector2(p.x, p.z) + laengs * 4.0
			var quer: Vector2 = q - (d[0] as Vector2)
			q -= laengs.orthogonal() * quer.dot(laengs.orthogonal())
			lenken_zu(b.W(Vector3(q.x, p.y, q.y)), 0.5)
			await _sek(0.1)
			var l := (Vector2(p.x, p.z) - (d[0] as Vector2)).dot(laengs)
			if absf(l) < maxf(h.x, h.y):
				tief = minf(tief, p.y - 0.55 - float(d[3]))
				aus = "auf der Brücke"
			if l > maxf(h.x, h.y):
				aus = "drüben"
			if robo.model.gekippt:
				aus += ", gekippt"
				break
		print("Fahrt %s: %s, Räder tiefstens %.1f m gegenüber dem Belag" % [d[0], aus, tief])
	stellen(Vector2(c.x - 60.0, c.y), Vector2.RIGHT)
	tu("fahrart", "ziehen")
	await umgebaut("ziehen")
	for art in ["ziehen", "mitfahren", "buegel"]:
		stellen(Vector2(c.x - 60.0, c.y), Vector2.RIGHT)
		await _sek(1.0)
		tu("fahrart", art)
		await umgebaut(art)
		stellen(Vector2(c.x - 16.0, c.y), Vector2.RIGHT)
		await _sek(1.0)
		print("== ", art, " ", robo.model.modus, " ", robo.wagen_grund)
		for i in (60 if art == "ziehen" else 40):
			var p: Vector3 = robo.tal_pos()
			lenken_zu(b.W(Vector3(p.x + 4.0, p.y, c.y)), 0.6)
			if i % 2 == 0:
				print("  %4.1f s  x %+6.1f  z %+5.1f  y %.1f  Boden %.1f  Belag %.1f  %.1f km/h  gekippt %s angekuppelt %s  %s" % [i * 0.5, p.x - c.x, p.z - c.y, p.y, Bt.H(p.x, p.z), float(b.decks[0][3]), robo.model.tempo * 3.6, robo.model.gekippt, robo.model.angekuppelt, text()])
			await _sek(0.5)
		hl.control({"do": "fahren", "v": 0.0, "r": 0.0})


func _streifzug() -> void:
	"""Bericht: Mitfahren geradeaus mit halbem Gas an zufälligen Orten, 15 s; wie es ausgeht nach der steilsten Stelle"""
	hl.control({"do": "wahl", "modell": "wagen", "gang": "h3"})
	hl.control({"do": "los"})
	await _sek(0.5)
	tu("gepaeck", 20)
	tu("fahrart", "mitfahren")
	await umgebaut("mitfahren")
	var rng := RandomNumberGenerator.new()
	rng.seed = _zahl("--saat", 7)
	var z := {}
	var summe := 0.0
	for k in 40:
		var p := Vector2.ZERO
		var n := 99.0
		while n > 8.0:                                     # (starts on ground not steeper than 8°)
			p = Vector2(rng.randf_range(-600, 600), rng.randf_range(-600, 600))
			n = rad_to_deg(atan(Vector2(Bt.H(p.x + 1, p.y) - Bt.H(p.x - 1, p.y), Bt.H(p.x, p.y + 1) - Bt.H(p.x, p.y - 1)).length() * 0.5)) if Bt.zone(p.x, p.y) in ["meadow", "road", "pass", "forest"] else 99.0
		stellen(p, Vector2.from_angle(rng.randf() * TAU))
		var steil := 0.0
		var weg := 0.0
		var alt: Vector3 = robo.tal_pos()
		hl.control({"do": "fahren", "v": 0.5, "r": 0.0})
		var aus := "fährt"
		var spur := []
		for i in 150:
			await _sek(0.1)
			var mm = robo.model
			spur.append("%.1f/%.0f/%.0f" % [mm.tempo * 3.6, mm.neigung.x, mm.neigung.y])
			steil = maxf(steil, maxf(absf(robo.model.neigung.x), absf(robo.model.neigung.y)))
			weg += robo.tal_pos().distance_to(alt)
			alt = robo.tal_pos()
			if robo.model.gekippt:
				aus = "gekippt"
				break
			if robo.model.modus_info()["zu_steil"]:
				aus = "zu steil, steht"
		z[aus] = int(z.get(aus, 0)) + 1
		summe += weg
		print("  %2d %-16s Weg %5.1f m, steilste Neigung %.0f°, %s" % [k, aus, weg, steil, robo.untergrund])
		if aus == "gekippt":
			print("     km/h / Nicken / Rollen: ", " ".join(PackedStringArray(spur.slice(-14))))
	print("Streifzug, Saat %d: %s, zusammen %.0f m" % [rng.seed, z, summe])


func _zahl(schalter: String, ab_werk: int) -> int:
	var a := OS.get_cmdline_user_args()
	return int(a[a.find(schalter) + 1]) if a.find(schalter) >= 0 and a.find(schalter) + 1 < a.size() else ab_werk


func _ausgang(n: int) -> Dictionary:
	"""n-mal mitfahrend aus der Halle durch den Gang ins Tal, mit verschiedenem Gas und etwas neben der Mitte; -> {Ausgang: Anzahl}"""
	var z := {}
	var rng := RandomNumberGenerator.new()
	rng.seed = _zahl("--saat", 7)
	for k in n:
		var gas := rng.randf_range(0.4, 1.0)
		var quer := rng.randf_range(-0.3, 0.3)
		robo._wagen_stellen(hl.W(5.0, 0.0, quer), (hl.W(0.0, 0.0, quer) - hl.W(5.0, 0.0, quer)).normalized())
		await warten(func(): return hl.platte_offen(), 30.0)
		var aus := "kommt nicht hinaus"
		var spur := []
		var still := 0.0
		var pause := 4.0
		for i in 600:
			var q: Vector3 = hl.lokal(robo.model.com())
			if robo.model.gekippt:
				aus = "gekippt"
				break
			if q.x < -14.0:
				aus = "draussen"
				break
			if k % 2 == 1 and q.x < -8.0 and pause > 0.0:       # every second time he lets go of the throttle in the middle of the slope
				pause -= 0.1
				hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
			else:
				lenken_zu(hl.W(q.x - 3.0, q.y, quer), gas)
			await _sek(0.1)
			var mm = robo.model
			spur.append("%.1f:%.1f/%.0f/%.0f%s" % [q.x, mm.tempo * 3.6, mm.neigung.x, mm.neigung.y, str(mm.modus_info().get("hang_halt", "")).left(2)])
			still = still + 0.1 if absf(mm.tempo) < 0.03 and q.x < 1.0 else 0.0
			if still > 6.0:
				aus = "hält an"
				break
		var grund := text()
		_halt_text = grund
		hl.control({"do": "fahren", "v": 0.0, "r": 0.0})
		await _sek(4.0)                                    # … and stops there without tipping over
		if robo.model.gekippt:
			aus = "gekippt"
		var q2: Vector3 = hl.lokal(robo.model.com())
		z[aus] = int(z.get(aus, 0)) + 1
		print("  Ausgang %d: %s bei x %.1f, Höhe %.1f, Gas %.1f, %.0f s, %s" % [k, aus, q2.x, q2.y, gas, spur.size() * 0.1, grund])
		if "--spur" in OS.get_cmdline_user_args() or aus == "gekippt":
			print("     x : km/h / Nicken / Rollen: ", " ".join(PackedStringArray(spur.slice(-40))))
	return z
