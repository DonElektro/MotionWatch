extends SceneTree
## CI: --fixed-fps 60
## Test «Roboter-Labor, Wanderwagen» (Besitzer 22.12.2026, Schritt 1): Gepäckwagen mit 2 Rädern, den eine Figur an der Deichsel
## zieht (roboter_fahrzeug_wagen*.gd). Nur das Labor (labor.tscn), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_wagen_test.gd" -- --no-update --no-tour
## Geprüft gegen Handrechnung (nicht gegen frühere Messwerte):
##   1. Masse und Masse der Skizze (105 kg, Schwerpunkt ~55 cm, Achse 35 cm vom Heck …), Gruppen in 5 Reitern
##   2. steht ruhig, ohne Sprung; Gewicht an der Deichsel in der Ebene
##   3. Hang 11° (19.4 %) hinauf: Zug je Hilfe-Stufe = (1 − Anteil) · (m·g·sin + Rollwiderstand), Gewicht an der Deichsel
##   4. hinunter: der Wagen bremst selbst, lädt; voller Akku: Scheibenbremsen; Verbrauch je Höhenmeter = Rechnung
##   5. Loslassen am Hang (hinauf und hinunter): Motoren aus, sanft bis Halt, bleibt stehen; wieder ankuppeln
##   6. Feststellbremse hält am Hang, die Figur bekommt den Wagen nicht weg
##   7. enge Kurve im Schritttempo ohne Umkippen; quer am Hang: 10° steht, 30° kippt mit Warnung; Kipp-Reserve = Rechnung
##   8. Lage der Achse: weiter vorne = leichter in der Ebene, am steilen Hang hebt die Deichsel
##   9. Deckel, Kupplung am Rucksack, leer, Lite (60 Schritte / s), Stufe 10 cm, Texte in 5 Sprachen
## Ende: «Wagen-Test OK» oder «SCRIPT ERROR: Wagen-Test: …» (Exit-Code 0 / 1).

const Quality = preload("res://scripts/quality.gd")
const G := 9.81
const HANG := 11.0                     # ° (tan = 19.4 %)

var lab
var errs := []
var n_ok := 0
var nur := ""


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	var f := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(f):
		DirAccess.remove_absolute(f)
	var a := OS.get_cmdline_user_args()
	if a.find("--nur") >= 0:
		nur = a[a.find("--nur") + 1]
	_run.call_deferred()


func _sek(s: float) -> void:
	for i in range(int(round(s * Engine.physics_ticks_per_second))):
		await physics_frame


func m():
	return lab.model


func do(d: Dictionary) -> Dictionary:
	return lab.control(d)


func par(k: String, v: float) -> void:
	do({"do": "param", "key": k, "value": v})
	if m().braucht_neubau(k):
		await _sek(0.7)


func hin(ort: String) -> void:
	do({"do": "stop"})
	m().set_feststell(false)
	do({"do": "hinstellen", "ort": ort})
	await _sek(1.0)


func rad_x() -> float:
	return (m().raeder[0]["mitte"].x + m().raeder[1]["mitte"].x) * 0.5


func achs_v() -> float:
	"""speed of the middle of the axle along the wagon (m/s)"""
	var c: RigidBody3D = m().chassis
	var p: Vector3 = (m().raeder[0]["mitte"] + m().raeder[1]["mitte"]) * 0.5
	return (c.linear_velocity + c.angular_velocity.cross(p - m().com())).dot(c.global_transform.basis.x)


func strecke(x0: float, x1: float, max_s := 25.0) -> Dictionary:
	"""the hiker walks straight on (+X); means while the axle is between x0 and x1 -> zug, last, motor, scheibe (N), v, wh, hm"""
	do({"do": "fahren", "drive": 1.0})
	var k := 0
	var s := {"zug": 0.0, "last": 0.0, "motor": 0.0, "scheibe": 0.0, "v": 0.0}
	var wh0 := 0.0
	var y0 := 0.0
	var t := 0.0
	while t < max_s and rad_x() < x1:
		await physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		if rad_x() < x0:
			wh0 = m().e_raus - m().e_rein
			y0 = m().com().y
			continue
		k += 1
		s["zug"] += m().zug
		s["last"] += m().stuetzlast
		s["motor"] += m().motorkraft
		s["scheibe"] += m().scheibenkraft
		s["v"] += m().tempo
	for e in s:
		s[e] /= maxf(1.0, k)
	s["wh"] = m().e_raus - m().e_rein - wh0
	s["hm"] = m().com().y - y0
	s["da"] = rad_x() >= x1
	return s


func last_rechnung(grad: float, zug: float) -> float:
	"""N square to the wagon that the hiker carries: moments about the wheel contact. (com − axle) · cos − height · sin, plus the pull
	at the height of the coupling (it presses the front down)"""
	var th := deg_to_rad(grad)
	var c: Vector3 = m().com_lokal
	var ax: float = m()._rad_x()[0]
	var a := c.x - ax
	var h: float = c.y + m().h_mitte
	var L: float = m().kup_lokal().x - ax
	return (m().total_mass * G * (a * cos(th) - h * sin(th)) + zug * m().kup_h()) / L


func _ende() -> void:
	Quality.set_lite(false)
	if errs.is_empty():
		print("Wagen-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Wagen-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _run() -> void:
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	do({"do": "open", "variante": "wagen"})
	await _sek(1.5)
	for e in [["form", _form], ["hoch", _hoch], ["runter", _runter], ["los", _los], ["fest", _fest], ["kurve", _kurve], ["achse", _achse], ["rest", _rest]]:
		if nur == "" or nur == e[0]:
			print("== ", e[0])
			await (e[1] as Callable).call()
	_ende()


func _form() -> void:
	var fz: Dictionary = lab.info().get("fahrzeug", {})
	ok("offen als Wanderwagen, 2 Räder", str(lab.info().get("variante")) == "wagen" and int(fz.get("raeder", 0)) == 2)
	var h := float(fz["schwerpunkt_hoehe"])
	ok("Masse 105 kg, Schwerpunkt 55 cm hoch und in der Mitte", absf(float(fz["masse"]) - 105.0) < 0.5 and absf(h - 0.55) < 0.03 and absf(m().com_lokal.x) < 0.03,
			"%.1f kg, %.1f cm hoch, %.1f cm vor der Mitte" % [fz["masse"], h * 100.0, m().com_lokal.x * 100.0])
	var kl: Vector3 = m().kup_lokal()
	var an := Vector3(0.5, 0.58 - m().h_mitte, 0)
	ok("Masse der Skizze: 100 × 60 cm, Deckel 62, Bodenfreiheit 20, Rad Ø 50 × 10, Achse 35 vom Heck, Deichsel 150, Kupplung 100 cm",
			is_equal_approx(m().rumpf_mass().x, 1.0) and is_equal_approx(m().rumpf_mass().z, 0.6) and is_equal_approx(m().bodenfreiheit() + m().rumpf_mass().y, 0.62)
			and is_equal_approx(m().r() * 2.0, 0.5) and is_equal_approx(m().rad_b(), 0.1) and is_equal_approx(float(m()._rad_x()[0]) + 0.5, 0.35)
			and absf(kl.distance_to(an) - 1.5) < 0.001 and is_equal_approx(m().kup_h(), 1.0))
	var reiter := {}
	for id in lab._gruppen.keys():
		reiter[lab.gruppe_reiter(id)] = true
	ok("Gruppen in allen 5 Reitern, Regler Gepäck / Achse / Hilfe-Stufe da", reiter.size() == 5 and lab._w.has("form_last") and lab._w.has("form_achse") and lab._w.has("gang_h4"))
	await hin("gras")
	# placed without a jump, then calm
	do({"do": "hinstellen", "ort": "gras"})
	var lo := INF
	var hi := -INF
	for i in 240:
		await physics_frame
		var y: float = m().com().y
		lo = minf(lo, y)
		hi = maxf(hi, y)
	ok("hinstellen ohne Sprung (%.1f mm)" % ((hi - lo) * 1000.0), hi - lo < 0.006)
	var p0: Vector3 = m().com()
	await _sek(5.0)
	ok("steht (%.1f mm in 5 s), 2 Räder am Boden, keine Kippwarnung" % (m().com().distance_to(p0) * 1000.0), m().com().distance_to(p0) < 0.01 and m().kontakte == 2 and not m().kipp_warnung)
	var soll := last_rechnung(0.0, m().zug)
	print("  SOLL eben: %.2f kg gerechnet, %.2f kg gemessen (Zug %.1f N)" % [soll / G, m().stuetzlast / G, m().zug])
	ok("Gewicht an der Deichsel eben %.1f kg (Rechnung %.1f)" % [m().stuetzlast / G, soll / G], absf(m().stuetzlast - soll) < 5.0 and m().stuetzlast / G > 6.0 and m().stuetzlast / G < 9.0)
	var kw := _kipp_rechnung()
	ok("Kipp-Reserve eben %.1f° (Rechnung %.1f°)" % [m().kipp_winkel, kw], absf(m().kipp_winkel - kw) < 1.0)
	do({"do": "fahren", "drive": 1.0})
	await _sek(5.0)
	var fig: Vector3 = m().fig_pos
	ok("Figur geht, Wagen folgt (%.2f m/s)" % m().tempo, absf(m().tempo - 1.1) < 0.05 and fig.x - m().com().x > 1.6)
	do({"do": "stop"})


func _kipp_rechnung() -> float:
	"""flat ground: angle of the plane (wheel contact, coupling) through the centre of mass against the vertical, by hand"""
	var c: Vector3 = m().com_lokal
	var ax: float = m()._rad_x()[0]
	var s := float(m().p["spur"]) * 0.5
	var L: float = m().kup_lokal().x - ax
	var a := Vector3(0, 0, s)
	var k := Vector3(L, m().kup_h(), 0)
	var q := Vector3(c.x - ax, c.y + m().h_mitte, 0)
	var e := (k - a).normalized()
	var u := (q - a) - e * e.dot(q - a)
	var g := Vector3.UP - e * e.dot(Vector3.UP)
	return rad_to_deg(u.angle_to(g))


func _hoch() -> void:
	do({"do": "hang", "grad": HANG, "boden": "gras"})
	var W: float = m().total_mass * G
	var th := deg_to_rad(HANG)
	for i in 5:
		await hin("hang")
		do({"do": "lenkung", "name": "h%d" % i})
		var s := await strecke(4.0, 5.6)
		var brutto: float = W * sin(th) + 0.045 * (W * cos(th) - s["last"])
		var soll: float = (1.0 - m().hilfe_anteil()) * brutto
		var ls := last_rechnung(HANG, s["zug"])
		print("  SOLL hinauf 19.4 %%, Hilfe %.0f %%: Zug %.1f N gerechnet, %.1f gemessen · Deichsellast %.2f kg gerechnet, %.2f gemessen (ohne Zug %.2f) · Motoren %.0f N · %.2f m/s" % [
				m().hilfe_anteil() * 100.0, soll, s["zug"], ls / G, s["last"] / G, last_rechnung(HANG, 0.0) / G, s["motor"], s["v"]])
		ok("Hilfe %.0f %% hinauf: Zug %.0f N (Rechnung %.0f)" % [m().hilfe_anteil() * 100.0, s["zug"], soll], bool(s["da"]) and absf(s["zug"] - soll) < 8.0 + 0.06 * soll)
		ok("… Gewicht an der Deichsel %.1f kg (Rechnung %.1f)" % [s["last"] / G, ls / G], absf(s["last"] - ls) < 8.0)
		if i == 3:
			var wh: float = s["wh"] / s["hm"] * 1000.0
			var h: Dictionary = m().hochrechnung(1000.0, tan(th))
			print("  SOLL 1000 Höhenmeter: %.0f Wh gemessen (hochgerechnet), %.0f Wh gerechnet; 20 %%: %s" % [wh, h["hinauf_wh"], str(m().hochrechnung())])
			ok("Verbrauch je 1000 Höhenmeter %.0f Wh (Rechnung %.0f)" % [wh, h["hinauf_wh"]], absf(wh - h["hinauf_wh"]) < 0.12 * h["hinauf_wh"])
	do({"do": "lenkung", "name": "h3"})


func _runter() -> void:
	var W: float = m().total_mass * G
	var th := deg_to_rad(HANG)
	for voll in [false, true]:
		await par("akku_stand", 50.0)
		do({"do": "hang", "grad": HANG, "boden": "gras"})
		await hin("hang")
		await strecke(9.0, 9.2)
		if voll:
			await par("akku_stand", 100.0)
		var soc0: float = m().soc
		var s := await strecke(12.6, 14.3)
		var brutto: float = W * sin(th) - 0.045 * (W * cos(th) - s["last"])
		var ls := last_rechnung(-HANG, s["zug"])
		print("  SOLL hinunter 19.4 %% (%s): Druck %.1f N gerechnet, %.1f gemessen · Deichsellast %.2f kg gerechnet, %.2f gemessen (ohne Druck %.2f) · Motoren %.0f N, Scheiben %.0f N · %.2f m/s · Akku %.3f → %.3f %%" % [
				"voller Akku" if voll else "50 %", 0.1 * brutto, -s["zug"], ls / G, s["last"] / G, last_rechnung(-HANG, 0.0) / G, s["motor"], s["scheibe"], s["v"], soc0, m().soc])
		ok("hinunter (%s): der Wagen bremst selbst, Druck nur %.0f N (Rechnung %.0f)" % ["voll" if voll else "50 %", -s["zug"], 0.1 * brutto], bool(s["da"]) and absf(-s["zug"] - 0.1 * brutto) < 12.0 and absf(s["v"] - 1.1) < 0.06)
		ok("… Gewicht an der Deichsel %.1f kg (Rechnung %.1f)" % [s["last"] / G, ls / G], absf(s["last"] - ls) < 8.0)
		if voll:
			ok("voller Akku: Scheibenbremsen übernehmen (%.0f N, Motoren %.0f N)" % [s["scheibe"], s["motor"]], s["scheibe"] < -100.0 and absf(s["motor"]) < 15.0 and m().soc <= 100.0)
		else:
			var h: Dictionary = m().hochrechnung(1000.0, tan(th))
			var wh: float = s["wh"] / s["hm"] * 1000.0        # both negative: Wh back per 1000 m down
			ok("Motoren bremsen und laden: %.0f Wh je 1000 m hinunter (Rechnung %.0f)" % [wh, h["zurueck_wh"]], s["motor"] < -100.0 and absf(wh - h["zurueck_wh"]) < 0.15 * h["zurueck_wh"] and absf(s["scheibe"]) < 5.0)
	await par("akku_stand", 80.0)


func _los() -> void:
	do({"do": "hang", "grad": HANG, "boden": "gras"})
	for ab in [false, true]:
		await hin("hang")
		await strecke(0.0, 12.6 if ab else 3.8)
		var v0: float = m().tempo
		var p0: Vector3 = m().com()
		do({"do": "loslassen"})
		var a_max := 0.0
		var motor := 0.0
		var t := 0.0
		var v_alt := achs_v()
		while t < 6.0 and absf(m().tempo) > 0.03:
			await _sek(0.1)
			t += 0.1
			a_max = maxf(a_max, absf(achs_v() - v_alt) / 0.1)   # (the axle: the body also turns nose down)
			v_alt = achs_v()
			motor = maxf(motor, absf(m().motorkraft))
		var weg: float = m().com().distance_to(p0)
		await _sek(1.5)
		var p1: Vector3 = m().com()
		await _sek(8.0)
		var kriecht: float = m().com().distance_to(p1)
		var nm := "hinunter" if ab else "hinauf"
		print("  Loslassen %s bei %.2f m/s: steht nach %.1f s und %.2f m, im Mittel %.2f m/s² gebremst, Ruck beim Aufsetzen des Bugs %.1f m/s² (0.1 s), danach %.1f mm in 8 s, Neigung %.1f°" % [nm, v0, t, weg, v0 / t, a_max, kriecht * 1000.0, m().neigung.x])
		ok("Loslassen %s: Motoren aus, steht nach %.1f s / %.2f m" % [nm, t, weg], motor == 0.0 and t < 3.0 and weg < 1.5 and not m().gekippt)
		# two things: the brake itself is gentle (SANFT = 1 m/s²); when the front comes down on its skids there is a short jolt
		ok("… bremst sanft (im Mittel %.2f m/s², Vorgabe 1) und bleibt stehen (%.1f mm)" % [v0 / t, kriecht * 1000.0], v0 / t < 1.3 and kriecht < 0.01)
		ok("… Ruck beim Aufsetzen begrenzt (%.1f m/s²), Räder am Boden (%d)" % [a_max, m().kontakte], a_max < 10.0 and m().kontakte == 2)
	do({"do": "ankuppeln"})
	await _sek(4.0)
	ok("wieder ankuppeln: die Figur hebt die Deichsel an", m().angekuppelt and not m().wird_angehoben() and m().stuetzlast > 20.0, "%.1f kg" % (m().stuetzlast / G))
	var s := await strecke(14.0, 14.8, 8.0)
	ok("… und geht weiter", bool(s["da"]))


func _fest() -> void:
	do({"do": "hang", "grad": 20.0, "boden": "gras"})
	await hin("hang")
	await strecke(3.5, 3.9)
	do({"do": "stop"})
	await _sek(1.5)
	do({"do": "feststellbremse", "on": true})
	await _sek(1.5)
	var p0: Vector3 = m().com()
	await _sek(8.0)
	ok("Feststellbremse hält am Hang 20° (%.1f mm in 8 s), Motoren aus" % (m().com().distance_to(p0) * 1000.0), m().com().distance_to(p0) < 0.01 and m().motorkraft == 0.0)
	do({"do": "fahren", "drive": 1.0})
	await _sek(3.0)
	ok("die Figur bekommt ihn mit Bremse nicht weg (Zug %.0f N, höchstens 300)" % m().zug, m().com().distance_to(p0) < 0.12 and m().zug > 150.0 and m().zug < 320.0)
	do({"do": "stop"})
	m().set_feststell(false)


func _kurve() -> void:
	await hin("kies")
	do({"do": "fahren", "drive": 1.0, "turn": 1.0})
	var kmin := 99.0
	var gier := 0.0
	var f0: Vector3 = m().body_xf().basis.x
	for i in range(170):
		await _sek(0.1)
		if i > 10:
			kmin = minf(kmin, m().kipp_winkel)
		var f1: Vector3 = m().body_xf().basis.x
		gier += rad_to_deg(Vector2(f0.x, -f0.z).angle_to(Vector2(f1.x, -f1.z)))
		f0 = f1
	ok("enge Kurve im Gehtempo: %.0f° gedreht, kippt nicht (kleinste Kipp-Reserve %.0f°)" % [gier, kmin], gier > 360.0 and kmin > 10.0 and not m().gekippt)
	await hin("kies")
	do({"do": "fahren", "drive": -1.0})
	await _sek(3.0)
	ok("gerade rückwärts stossen (%.2f m/s, Knick %.0f°), nichts kippt" % [m().tempo, rad_to_deg(m().knick())], not m().gekippt and m().tempo < -0.4)
	do({"do": "hang", "grad": 10.0, "boden": "gras"})
	await hin("hang_quer")
	await _sek(3.0)
	var roll := absf(m().neigung.y)
	print("  quer 10°: Rollen %.1f°, Kipp-Reserve %.1f° (eben gerechnet %.1f°)" % [roll, m().kipp_winkel, _kipp_rechnung()])
	ok("quer am Hang 10° steht er (Reserve %.0f°, Rechnung %.0f°)" % [m().kipp_winkel, _kipp_rechnung() - roll], not m().gekippt and absf(m().kipp_winkel - (_kipp_rechnung() - roll)) < 2.5)
	ok("… und der Wagen liegt dabei nicht schief nach vorne (nicken %.1f°)" % m().neigung.x, absf(m().neigung.x) < 4.0)
	do({"do": "hang", "grad": 20.0, "boden": "gras"})
	await hin("hang_quer")
	await _sek(3.0)
	print("  quer 20°: Rollen %.1f°, Kipp-Reserve %.1f°, gekippt %s, Warnung %s" % [m().neigung.y, m().kipp_winkel, m().gekippt, m().kipp_warnung])
	do({"do": "hang", "grad": 30.0, "boden": "gras"})
	do({"do": "stop"})
	do({"do": "hinstellen", "ort": "hang_quer"})
	var warn := false
	var kipp := false
	for i in 40:
		await _sek(0.1)
		warn = warn or m().kipp_warnung
		kipp = kipp or m().gekippt                       # (it can roll on down the slope and end up on its wheels again)
	ok("quer am Hang 30° mit 70 kg kippt er um, mit Warnung; die Figur lässt los", kipp and warn and not m().angekuppelt)


func _achse() -> void:
	var werte := []
	for a in [0.25, 0.35, 0.50]:
		await par("achse", a)
		await hin("kies")
		await _sek(1.0)
		var soll := last_rechnung(0.0, m().zug)
		werte.append(m().stuetzlast / G)
		ok("Achse %.0f cm vom Heck: %.1f kg an der Deichsel (Rechnung %.1f)" % [a * 100.0, werte[-1], soll / G], absf(m().stuetzlast - soll) < 5.0)
	ok("Achse weiter vorne = leichter (%.1f / %.1f / %.1f kg)" % werte, werte[0] > werte[1] + 2.0 and werte[1] > werte[2] + 2.0)
	do({"do": "hang", "grad": 15.0, "boden": "gras"})
	await hin("hang")
	do({"do": "fahren", "drive": 1.0})
	var hebt := false
	for i in 60:
		await _sek(0.1)
		hebt = hebt or m().hebt()
	ok("Achse in der Mitte, Hang 15° hinauf: die Deichsel zieht nach oben (Warnung)", hebt and not m().gekippt)
	do({"do": "stop"})
	await par("achse", 0.35)


func _rest() -> void:
	# step 10 cm on the rock lane
	await hin("fels")
	var s := await strecke(3.0, 6.5, 15.0)
	ok("über die Stufe 10 cm (Zug im Mittel %.0f N)" % s["zug"], bool(s["da"]) and not m().gekippt)
	do({"do": "stop"})
	# goal by a click
	await hin("kies")
	do({"do": "goal", "pos": [6.0, 0.0, 35.0]})
	await _sek(7.0)
	ok("Ziel: die Figur geht dorthin", lab.bew.goal_reached and m().fig_pos.distance_to(Vector3(6.0, 0.0, 35.0)) < 0.5, str(m().fig_pos))
	# lid
	do({"do": "deckel", "on": true})
	ok("Deckel bleibt zu, solange Gepäck darauf liegt (70 kg)", not m().deckel_offen)
	await par("last", 30.0)
	do({"do": "deckel", "on": true})
	ok("Deckel geht mit 30 kg auf", m().deckel_offen and absf(m()._deckel.rotation.x) > 1.5)
	await par("last", 60.0)
	ok("Deckel zu, sobald wieder Gepäck darauf liegt", not m().deckel_offen)
	# empty wagon, rucksack
	await par("last", 0.0)
	await par("kupplung", 1.0)
	await hin("gras")
	s = await strecke(2.0, 5.0)
	ok("leer, am Rucksack: läuft ruhig (Zug %.0f N, %.1f kg an der Deichsel, %.2f m/s)" % [s["zug"], s["last"] / G, s["v"]], bool(s["da"]) and absf(s["v"] - 1.1) < 0.05
			and absf(s["last"] - last_rechnung(0.0, s["zug"])) < 6.0 and is_equal_approx(m().kup_h(), 1.15))
	await par("kupplung", 0.0)
	await par("last", 70.0)
	# extreme sliders
	for e in [{"last": 0.0, "masse": 6.0, "masse_rad": 2.0, "feder": 30.0, "daempfer": 1200.0}, {"last": 70.0, "feder": 4.0, "daempfer": 50.0, "moment": 90.0, "leistung": 750.0, "tempo_max": 1.8}]:
		for k in e:
			do({"do": "param", "key": k, "value": e[k]})
		await _sek(0.7)
		await hin("fels")
		do({"do": "fahren", "drive": 1.0, "turn": 0.1})
		var vm := 0.0
		for i in 60:
			await _sek(0.1)
			vm = maxf(vm, m().chassis.linear_velocity.length())
		ok("stabil mit %s (max. %.1f m/s)" % [str(e), vm], is_finite(vm) and vm < 3.0)
	var sw: Dictionary = m().start_werte("wagen")
	for k in sw:
		if not (sw[k] is Array):
			do({"do": "param", "key": k, "value": sw[k]})
	await _sek(0.7)
	# stage is kept
	do({"do": "lenkung", "name": "h1"})
	do({"do": "close"})
	do({"do": "open", "variante": "wagen"})
	await _sek(0.5)
	ok("Hilfe-Stufe bleibt gespeichert", m().lenkung == "h1" and lab.bew.gang == "h1")
	do({"do": "lenkung", "name": "h3"})
	do({"do": "close"})
	# Lite: 60 steps / s
	Quality.set_lite(true)
	do({"do": "open", "variante": "wagen"})
	await _sek(0.5)
	do({"do": "hang", "grad": HANG, "boden": "gras"})
	await hin("hang")
	s = await strecke(4.0, 5.6)
	var W: float = m().total_mass * G
	var soll: float = 0.2 * (W * sin(deg_to_rad(HANG)) + 0.045 * W * cos(deg_to_rad(HANG)))
	ok("Lite (%d Schritte / s): Hang hinauf, Zug %.0f N (Rechnung %.0f)" % [Engine.physics_ticks_per_second, s["zug"], soll], Engine.physics_ticks_per_second == 60 and bool(s["da"]) and absf(s["zug"] - soll) < 15.0)
	do({"do": "close"})
	Quality.set_lite(false)
	_texte()


func _texte() -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var texte := []
	var re := RegEx.new()
	re.compile("T\\.t\\(\"([^\"]+)\"")
	for f in ["res://scripts/roboter_fahrzeug_wagen_seiten.gd", "res://scripts/roboter_fahrzeug_wagen.gd"]:
		for mt in re.search_all(FileAccess.get_file_as_string(f)):
			texte.append(mt.get_string(1))
	var WG = load("res://scripts/roboter_fahrzeug_wagen.gd")
	var WS = load("res://scripts/roboter_fahrzeug_wagen_seiten.gd")
	texte += WS.ANLEITUNG_W + WS.GRUPPEN_W.map(func(e): return e[1]) + WG.STUFEN.map(func(e): return e[1]) + WG.KUPPLUNGEN.map(func(e): return e[0]) + ["Wanderwagen"]
	texte += (WG.LADUNG_W + WG.FORM_W + WG.ANTRIEB_W).map(func(e): return e[1])
	var fehlt := []
	for k in texte:
		for l in ["en", "fr", "it", "rm"]:
			if not d.has(k) or str(d[k].get(l, "")) == "":
				fehlt.append(k + " [" + l + "]")
	ok("%d Texte in 5 Sprachen" % texte.size(), fehlt.is_empty(), ", ".join(PackedStringArray(fehlt.slice(0, 6))))
