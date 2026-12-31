extends SceneTree
## CI: --fixed-fps 60
## Test «Wanderwagen: Zelt, Licht, Mast» (Nr. robi-4, Punkte 3 bis 5; roboter_fahrzeug_wagen_aufbau.gd und _zelt, _licht, _mast). Nur das Labor, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_wagen_aufbau_test.gd" -- --no-update --no-tour
##   [--nur gleich|zelt|schraeg|klein|nein|licht|mast|modi]   Kamerabild am Mast: nur mit Bild (xvfb-run, --rendering-driver opengl3), ohne Bild wird es übersprungen und gemeldet.
## Geprüft:
##   gleich   mit eingepacktem Aufbau fährt der Wagen Zahl für Zahl wie ganz ohne (Lage, Tempo, Akku, jeder Schritt)
##   zelt     Auf- und Abbau aus beiden Lagen (angekuppelt, losgelassen); Liegefläche waagrecht; 75 kg vorne / hinten / Mitte: steht, kippt nicht, Kräfte = Gewicht;
##            Gegenprobe ohne Stützen kippt er; danach wieder wie vorher (Masse, Schwerpunkt), Ziehen geht
##   schraeg  auf der Rampe (längs 6° und 10°, quer 5°), Stufe unter einer Stütze
##   klein    mit 60 Schritten / s (schwache Geräte), Grösse 2×
##   nein     jede Ablehnung mit Grund; offen: keine Bremse lösen, nicht ankuppeln, Deckel zu
##   licht    aus / auto / ein, vorwärts / rückwärts, Bremslicht, Blinker 1.5 Hz, Camping, Watt im Akku, Lite ohne Lichtquellen
##   mast     Masse und Schwerpunkt = Rechnung, zwei Höhen, Kamera (Ort, Schwenken, Neigen), kippt früher am Querhang, Ablehnung während der Fahrt
##   modi     Mitfahren und Zugbügel: kein Zelt, Mast und Licht fahren mit; mit offenem Zelt kein Umstellen
## Ende: «Wagen-Aufbau-Test OK» oder «SCRIPT ERROR: …» (Exit-Code 0 / 1).

const Quality = preload("res://scripts/quality.gd")
const G := 9.81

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


func auf():
	return lab.model.aufbau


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


func neig() -> Vector2:
	"""pitch and roll of the lid in °"""
	var b: Basis = m().chassis.global_transform.basis
	return Vector2(rad_to_deg(asin(b.x.y)), rad_to_deg(asin(b.z.y)))


func warte(cond: Callable, max_s: float) -> float:
	var t := 0.0
	while t < max_s and not cond.call():
		await physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	return t


func aufstellen() -> float:
	if not auf().setze("zelt", 1):
		return -1.0
	return await warte(func(): return auf().zelt.steht(), 20.0)


func abbauen() -> float:
	auf().setze("zelt", 0)
	return await warte(func(): return auf().fahrbereit(), 20.0)


func n_summe() -> float:
	var s := 0.0
	for x in auf().zelt.stuetzen:
		s += float(x["n"])
	for r in m().raeder:
		s += float(r["fn"])
	return s


func _run() -> void:
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	do({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	if not ("aufbau" in m()) or m().aufbau == null:
		printerr("SCRIPT ERROR: Wagen-Aufbau-Test: der Aufbau ist im Wagen nicht eingehängt (EINBAU4_aufbau.patch)")
		quit(1)
		return
	for e in [["gleich", _gleich], ["zelt", _zelt], ["schraeg", _schraeg], ["klein", _klein_gross], ["nein", _nein], ["licht", _licht], ["mast", _mast], ["modi", _modi]]:
		if nur == "" or nur == e[0]:
			var t0 := Time.get_ticks_msec()
			print("== ", e[0])
			await (e[1] as Callable).call()
			print("   %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
	Quality.set_lite(false)
	if errs.is_empty():
		print("Wagen-Aufbau-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Wagen-Aufbau-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


# ---- gleich --------------------------------------------------------------------------------------------------------------------
func _fahrt(ohne: bool) -> Array:
	"""a new lab, walk up the lane with the two steps, a bend, let go - every step: position, attitude, speed, battery"""
	do({"do": "open", "variante": "q4"})
	await _sek(0.2)
	do({"do": "open", "variante": "wagen"})
	await _sek(0.5)
	if ohne:
		m().aufbau = null
	lab.reset()
	do({"do": "hinstellen", "ort": "fels"})
	m().soc = 80.0
	m().zaehler_null()
	var tk := Engine.physics_ticks_per_second
	var out := []
	for i in 7 * tk:
		if i == tk:
			do({"do": "fahren", "drive": 1.0})
		if i == int(4.5 * tk):
			do({"do": "fahren", "drive": 0.8, "turn": 0.5})
		if i == int(6.0 * tk):
			do({"do": "loslassen"})
		await physics_frame
		var c: RigidBody3D = m().chassis
		out.append([c.global_transform, c.linear_velocity, m().soc, m().zug_roh, m().kipp_winkel])
	do({"do": "stop"})
	return out


func _erste(a: Array, b: Array) -> int:
	for i in a.size():
		if a[i] != b[i]:
			return i
	return -1


func _gleich() -> void:
	var mit := await _fahrt(false)
	var a = m().aufbau
	ok("gleich: 0 W, keine Masse", a.watt() == 0.0 and a.masse_teile().is_empty())
	var ohne := await _fahrt(true)
	var mit2 := await _fahrt(false)
	ok("gleich: der Lauf selbst ist wiederholbar", _erste(mit, mit2) < 0, "erste Abweichung %d" % _erste(mit, mit2))
	ok("gleich: mit eingepacktem Aufbau Zahl für Zahl wie ohne", _erste(mit, ohne) < 0, "%d Schritte, erste Abweichung %d" % [mit.size(), _erste(mit, ohne)])
	ok("gleich: der Lauf bewegt sich wirklich", (mit[-1][0].origin - mit[0][0].origin).length() > 3.0, "%.2f m" % (mit[-1][0].origin - mit[0][0].origin).length())


# ---- Zelt ----------------------------------------------------------------------------------------------------------------------
func _last(kg: float, x: float, s: float) -> Dictionary:
	"""kg at x for s seconds -> the largest inclination and the drift"""
	auf().zelt.person(kg, x)
	var o: Vector3 = m().chassis.global_position
	var g := 0.0
	var v := 0.0
	for i in int(s * Engine.physics_ticks_per_second):
		await physics_frame
		g = maxf(g, maxf(absf(neig().x), absf(neig().y)))
		if i > int((s - 0.5) * Engine.physics_ticks_per_second):
			v = maxf(v, m().chassis.linear_velocity.length())
	return {"grad": g, "weg": (m().chassis.global_position - o).length(), "v": v, "n": n_summe(), "win": m().kipp_winkel, "warn": m().kipp_warnung}


func _zelt() -> void:
	await par("last", 35.0)
	await hin("gras")
	var m0: float = m().total_mass
	var c0: Vector3 = m().com_lokal
	m().set_feststell(true)
	await _sek(0.3)
	var t := await aufstellen()
	ok("Zelt: aufgebaut aus dem angekuppelten Stand", auf().zelt.steht(), "%.1f s, Grund «%s»" % [t, auf().grund()])
	ok("Zelt: der Aufbau dauert 5 … 12 s", t > 5.0 and t < 12.0, "%.1f s" % t)
	await _sek(1.0)
	ok("Zelt: Liegefläche waagrecht", neig().length() < 0.5, "%.2f° / %.2f°" % [neig().x, neig().y])
	ok("Zelt: alle vier Stützen tragen", auf().zelt.stuetzen.all(func(s): return float(s["n"]) > 5.0), str(auf().zelt.info()["stuetzen_n"]))
	ok("Zelt: gleiche Masse", absf(m().total_mass - m0) < 1e-4, "%.3f kg" % m().total_mass)
	ok("Zelt: Kräfte am Boden = Gewicht", absf(n_summe() - m().total_mass * G) < 0.02 * m().total_mass * G, "%.0f N / %.0f N" % [n_summe(), m().total_mass * G])
	for x in [0.95, -0.95, 0.0]:
		var r := await _last(75.0, x, 2.0)
		ok("Zelt: 75 kg bei x = %.2f: steht, kippt nicht" % x, r["grad"] < 1.5 and r["weg"] < 0.02 and r["v"] < 0.01 and not r["warn"], "Neigung bis %.2f°, %.1f mm, %.4f m/s, Kipp-Winkel %.1f°, Stützen %s N" % [r["grad"], r["weg"] * 1000.0, r["v"], r["win"], str(auf().zelt.info()["stuetzen_n"])])
		ok("Zelt: 75 kg bei x = %.2f: Kräfte = Gewicht" % x, absf(r["n"] - (m().total_mass + 75.0) * G) < 0.02 * (m().total_mass + 75.0) * G, "%.0f N" % r["n"])
	# moments by hand: with the person at the front end, about the rear feet
	await _last(75.0, 0.95, 1.5)
	var s: Array = auf().zelt.stuetzen
	var mo: float = 0.0
	var cx: float = m().com_lokal.x
	for q in s:
		mo += float(q["n"]) * float(q["x"])
	for q in m().raeder:
		mo += float(q["fn"]) * float(m()._rad_x()[0])
	var soll: float = m().total_mass * G * cx + 75.0 * G * 0.95
	ok("Zelt: Momente längs im Gleichgewicht (Handrechnung)", absf(mo - soll) < 0.04 * soll, "%.0f N·m / %.0f N·m" % [mo, soll])
	# without the legs the same load turns the wagon over: it is really them that carry
	auf().zelt.person(75.0, -0.95)
	auf().zelt.beine = 0.999
	auf().zelt.auf = true
	auf().zelt.set("fest", false)
	var gr := 0.0
	for i in int(0.6 * Engine.physics_ticks_per_second):
		auf().zelt.beine = 0.5
		await physics_frame
		gr = maxf(gr, absf(neig().x))
	ok("Zelt: Gegenprobe ohne Stützen: der Wagen kippt nach hinten", gr > 10.0, "%.1f°" % gr)
	# pitched again from the let-go position (front on its skids), then packed up
	await hin("gras")
	ok("Zelt: neu hingestellt ist es eingepackt", auf().fahrbereit() and m().com_lokal.is_equal_approx(c0))
	do({"do": "loslassen"})
	m().set_feststell(true)
	await _sek(1.5)
	var bug := neig().x
	t = await aufstellen()
	await _sek(0.5)
	ok("Zelt: aus der losgelassenen Lage heben die Stützen den Bug an", bug < -5.0 and neig().length() < 0.5, "%.1f° -> %.2f°, %.1f s" % [bug, neig().x, t])
	t = await abbauen()
	ok("Zelt: abgebaut", auf().fahrbereit() and t < 12.0, "%.1f s" % t)
	await _sek(1.0)
	ok("Zelt: danach Masse und Schwerpunkt wie vorher", absf(m().total_mass - m0) < 1e-4 and m().com_lokal.is_equal_approx(c0))
	ok("Zelt: danach steht er wieder auf dem Bug", absf(neig().x - bug) < 1.0, "%.1f°" % neig().x)
	m().set_feststell(false)
	do({"do": "ankuppeln"})
	await _sek(3.0)
	var x0: float = m().chassis.global_position.x
	do({"do": "fahren", "drive": 1.0})
	await _sek(3.0)
	do({"do": "stop"})
	ok("Zelt: danach lässt er sich ziehen", m().angekuppelt and m().chassis.global_position.x - x0 > 1.0, "%.2f m" % (m().chassis.global_position.x - x0))


func _koerper(gr: Vector3, xf: Transform3D) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = gr
	cs.shape = bs
	b.add_child(cs)
	b.transform = xf
	lab.world.add_child(b)
	return b


func _auf_platte(name: String, laengs: float, quer: float, klotz := 0.0) -> void:
	"""a tilted plate on the gravel lane, the wagon on it; both ends loaded one after the other"""
	var B := Basis(Vector3.BACK, deg_to_rad(laengs)) * Basis(Vector3.RIGHT, -deg_to_rad(quer))
	var mitte := Vector3(8.0, 1.2, 34.0)
	var pl := _koerper(Vector3(7.0, 0.2, 3.0), Transform3D(B, mitte - B.y * 0.1))
	var kl = _koerper(Vector3(0.3, klotz * 2.0, 0.3), Transform3D(B, mitte + B * Vector3(0.96, 0, 0.285))) if klotz > 0.0 else null
	do({"do": "stop"})
	m().set_feststell(true)
	m().root_xf = Transform3D(B, mitte)
	m().place(true)
	await _sek(1.5)
	var t := await aufstellen()
	await _sek(0.5)
	ok("schräg: %s: aufgebaut" % name, auf().zelt.steht(), "%.1f s, «%s», Stützen %s m" % [t, auf().grund(), str(auf().zelt.info()["stuetzen_m"])])
	ok("schräg: %s: Liegefläche waagrecht" % name, neig().length() < 1.0, "%.2f° / %.2f°" % [neig().x, neig().y])
	for x in [0.95, -0.95]:
		var r := await _last(75.0, x, 2.0)
		ok("schräg: %s: 75 kg bei x = %.2f" % [name, x], r["grad"] < 2.0 and r["weg"] < 0.03 and r["v"] < 0.01 and not r["warn"], "bis %.2f°, %.1f mm, %.4f m/s, Kipp-Winkel %.1f°" % [r["grad"], r["weg"] * 1000.0, r["v"], r["win"]])
	await hin("gras")
	pl.free()
	if kl != null:
		kl.free()


func _schraeg() -> void:
	await par("last", 35.0)
	await _auf_platte("6° bergauf", 6.0, 0.0)
	await _auf_platte("10° bergab", -10.0, 0.0)
	await _auf_platte("3° längs, 4° quer", 3.0, 4.0)
	await _auf_platte("Klotz 12 cm unter einer Stütze", 0.0, 0.0, 0.12)


func _klein_gross() -> void:
	await par("last", 35.0)
	Quality.set_lite(true)                                # 60 steps / s as on weak devices
	var tk := Engine.physics_ticks_per_second
	Engine.physics_ticks_per_second = 60
	await _auf_platte("5° bergauf, 60 Schritte / s", 5.0, 0.0)
	Engine.physics_ticks_per_second = tk
	Quality.set_lite(false)
	do({"do": "groesse", "value": 2})                      # twice as big: four times √ as slow, eight times as heavy
	await _sek(1.0)
	await hin("gras")
	await _sek(1.0)
	m().set_feststell(true)
	await _sek(0.5)
	var t := await aufstellen()
	var r := await _last(75.0, 0.95, 3.0)
	ok("schräg: Grösse 2×: aufgebaut, 75 kg vorne", auf().zelt.steht() and r["grad"] < 1.5 and not r["warn"] and r["v"] < 0.02, "g %.0f, %.1f s, «%s», %.2f°, %.4f m/s, Stützen %s" % [m().g, t, auf().grund(), r["grad"], r["v"], str(auf().zelt.info()["stuetzen_n"])])
	do({"do": "groesse", "value": 1})
	await _sek(1.0)


# ---- Ablehnungen ---------------------------------------------------------------------------------------------------------------
func _ablehnung(was: String, teil: String) -> void:
	var g: bool = auf().setze("zelt", 1)
	ok("nein: " + was, not g and teil in auf().grund() and auf().fahrbereit(), "«%s»" % auf().grund())
	auf().setze("zelt", 0)


func _nein() -> void:
	await par("last", 70.0)
	await hin("gras")
	_ablehnung("ohne Feststellbremse", "Feststellbremse")
	m().set_feststell(true)
	_ablehnung("Gepäck auf dem Deckel", "Gepäck")
	await par("last", 30.0)
	await hin("gras")
	m().set_feststell(true)
	m().set_deckel(true)
	_ablehnung("Deckel offen", "Deckel")
	m().set_deckel(false)
	m().set_feststell(false)
	do({"do": "fahren", "drive": 1.0})
	await _sek(2.0)
	_ablehnung("während der Fahrt", "anhalten")
	ok("nein: Mast während der Fahrt", not auf().setze("mast", 1) and "anhalten" in auf().grund())
	await hin("gras")
	var wand := _koerper(Vector3(0.2, 2.0, 2.0), Transform3D(Basis(), m().chassis.global_position + Vector3(-0.85, 0.9, 0)))
	m().set_feststell(true)
	await _sek(0.1)
	_ablehnung("Wand dahinter", "Platz")
	wand.free()
	do({"do": "hang", "grad": 20})
	await hin("hang_quer")
	m().set_feststell(true)
	await _sek(0.5)
	_ablehnung("am steilen Hang", "steil")
	await hin("gras")
	m().set_feststell(true)
	await _sek(0.3)
	await aufstellen()
	m().set_feststell(false)
	ok("nein: offen löst die Feststellbremse nicht", m().feststell)
	do({"do": "ankuppeln"})
	ok("nein: offen kuppelt niemand an", not m().angekuppelt and not auf().fahrbereit() and "abbauen" in auf().grund(), auf().grund())
	m().set_deckel(true)
	ok("nein: offen bleibt der Deckel zu", not m().deckel_offen)
	var x0: Vector3 = m().chassis.global_position
	do({"do": "fahren", "drive": 1.0})
	await _sek(2.0)
	do({"do": "stop"})
	ok("nein: offen fährt er nicht", (m().chassis.global_position - x0).length() < 0.005)
	ok("nein: unbekannter Name", not auf().setze("flügel", 1) and auf().grund() != "")
	await hin("gras")


# ---- Licht ---------------------------------------------------------------------------------------------------------------------
func L() -> Dictionary:
	return auf().licht.leuchten()


func _lichter(n: Node, out: Array) -> Array:
	if n is Light3D:
		out.append(n)
	for c in n.get_children():
		_lichter(c, out)
	return out


func _licht() -> void:
	await par("last", 35.0)
	await hin("gras")
	auf().setze("licht", "aus")
	await _sek(0.1)
	ok("Licht: aus ist dunkel, 0 W", L().values().all(func(x): return float(x) == 0.0) and auf().watt() == 0.0)
	auf().setze("licht", "ein")
	await _sek(0.1)
	ok("Licht: ein im Stand: vorne weiss, hinten rot", L()["vorne_weiss"] == 1.0 and L()["hinten_rot"] > 0.0 and L()["hinten_weiss"] == 0.0 and L()["vorne_rot"] == 0.0, str(L()))
	ok("Licht: 11 W", absf(auf().watt() - 11.0) < 0.01 and absf(m().p_akku - 17.0) < 0.5, "%.1f W, Akku %.1f W (mit 6 W Elektronik)" % [auf().watt(), m().p_akku])
	var sp: SpotLight3D = auf().licht._spot
	ok("Licht: Scheinwerfer strahlt nach vorne", sp.visible and -sp.global_transform.basis.z.dot(m().chassis.global_transform.basis.x) > 0.95)
	var tags := sp.light_energy
	auf().setze("dunkel", 1)
	await _sek(0.1)
	ok("Licht: am Tag stark gedämpft", tags < 0.15 * sp.light_energy, "%.2f / %.2f" % [tags, sp.light_energy])
	auf().setze("dunkel", 0)
	auf().setze("licht", "auto")
	auf().licht._seit = 999.0
	await _sek(0.1)
	ok("Licht: automatisch im Stand aus", L()["vorne_weiss"] == 0.0)
	auf().setze("dunkel", 1)
	await _sek(0.1)
	ok("Licht: automatisch im Dunkeln an", L()["vorne_weiss"] == 1.0)
	auf().setze("dunkel", 0)
	do({"do": "fahren", "drive": 1.0})
	await _sek(2.0)
	ok("Licht: automatisch beim Gehen an", L()["vorne_weiss"] == 1.0 and L()["hinten_rot"] > 0.0)
	do({"do": "loslassen"})
	await _sek(0.3)
	ok("Licht: Bremslicht heller als das Schlusslicht", L()["hinten_rot"] == 1.0, str(L()))
	await _sek(3.0)
	ok("Licht: im Stand kein Bremslicht mehr", L()["hinten_rot"] < 0.5)
	await hin("gras")
	do({"do": "fahren", "drive": -1.0})
	await _sek(2.5)
	ok("Licht: rückwärts tauschen Weiss und Rot", L()["hinten_weiss"] == 1.0 and L()["vorne_rot"] > 0.0 and L()["vorne_weiss"] == 0.0 and L()["hinten_rot"] == 0.0, "%.2f m/s %s" % [m().tempo, str(L())])
	ok("Licht: Scheinwerfer strahlt nach hinten", -sp.global_transform.basis.z.dot(m().chassis.global_transform.basis.x) < -0.95)
	do({"do": "stop"})
	# the indicators: their field comes from the steering of the wagon, here a lamp that is told
	var li := _Blinkt.new(m())
	li._mat = {}
	for s in [-1, 1]:
		li.soll = s
		var wechsel := 0
		var alt := false
		var falsch := false
		for i in int(4.0 * Engine.physics_ticks_per_second):
			li.schritt(1.0 / Engine.physics_ticks_per_second)
			await physics_frame
			var d: Dictionary = li.leuchten()
			var h: bool = d["blinker_links" if s < 0 else "blinker_rechts"] > 0.0
			falsch = falsch or d["blinker_rechts" if s < 0 else "blinker_links"] > 0.0
			wechsel += 1 if h and not alt else 0
			alt = h
		ok("Licht: Blinker %s 1.5 Hz" % ("links" if s < 0 else "rechts"), absf(wechsel - 6.0) <= 1.0 and not falsch, "%d mal in 4 s" % wechsel)
	auf().setze("licht", "aus")
	auf().setze("camping", 1)
	await _sek(0.1)
	ok("Licht: Campinglicht allein, 2 W", L()["camping"] == 1.0 and auf().watt() == 2.0 and L()["vorne_weiss"] == 0.0)
	m().soc = 0.0
	await _sek(0.1)
	ok("Licht: Akku leer = dunkel", L()["camping"] == 0.0 and auf().watt() == 0.0)
	m().soc = 80.0
	ok("Licht: falsche Betriebsart abgelehnt", not auf().setze("licht", "hell"))
	auf().setze("camping", 0)
	ok("Licht: höchstens drei Lichtquellen", _lichter(m(), []).size() == 3)
	Quality.set_lite(true)
	await par("last", 34.0)
	auf().setze("licht", "ein")
	await _sek(0.1)
	ok("Licht: Lite ohne echte Lichtquellen, die Flächen leuchten", _lichter(m(), []).is_empty() and auf().licht._mat["weiss1"].emission_energy_multiplier > 1.0)
	Quality.set_lite(false)
	auf().setze("licht", "aus")
	await par("last", 35.0)


class _Blinkt extends "res://scripts/roboter_fahrzeug_wagen_licht.gd":
	var soll := 0

	func _feld(k: String) -> Variant:
		return soll if k == "blinker" else w.get(k)


# ---- zusammen mit Mitfahren und Zugbügel -------------------------------------------------------------------------------------------
func _modi() -> void:
	await par("last", 35.0)
	for mo in ["mitfahren", "buegel"]:
		await hin("gras")
		m().set_feststell(true)
		ok("Modi: %s: umgestellt" % mo, m().set_modus(mo) == "")
		await warte(func(): return not m().modus_info()["umbau"], 15.0)
		await _sek(1.0)
		var gz: bool = auf().setze("zelt", 1)
		ok("Modi: %s: kein Zelt, mit Grund" % mo, not gz and auf().fahrbereit(), auf().grund())
		ok("Modi: %s: Mast geht" % mo, auf().setze("mast", 2), auf().grund())
		auf().setze("licht", "auto")
		m().set_feststell(false)
		do({"do": "fahren", "drive": 0.5})
		await _sek(2.5)
		var v: float = m().tempo
		ok("Modi: %s: fährt mit Mast und Licht, kippt nicht" % mo, v > 0.5 and not m().gekippt and L()["vorne_weiss"] == 1.0 and L()["hinten_rot"] > 0.0, "%.2f m/s, Kipp-Winkel %.1f°, Schwerpunkt %.2f m" % [v, m().kipp_winkel, m().com_lokal.y + m().h_mitte])
		do({"do": "stop"})
		await _sek(3.0)
		m().set_modus("ziehen", true)
		auf().setze("mast", 0)
		auf().setze("licht", "aus")
	await hin("gras")
	m().set_feststell(true)
	await _sek(0.3)
	auf().setze("zelt", 1)
	await _sek(1.0)
	ok("Modi: mit offenem Zelt kein Mitfahren", "Zelt" in m().set_modus("mitfahren") and m().modus == "ziehen", m().modus_frei("mitfahren"))
	await hin("gras")


# ---- Mast ----------------------------------------------------------------------------------------------------------------------
func _kippt_bei() -> float:
	"""° across the slope at which the reserve says zero (still standing on the flat: angle to tip)"""
	return m().kipp_winkel


func _mast() -> void:
	await par("last", 35.0)
	await hin("gras")
	await _sek(0.5)
	var m0: float = m().total_mass
	var c0: Vector3 = m().com_lokal
	var cam0 = m().robot_cam
	var k0 := _kippt_bei()
	var win := [k0]
	for s in [1, 2]:
		ok("Mast: Stufe %d aufgesteckt" % s, auf().setze("mast", s), auf().grund())
		var teile: Array = auf().mast.masse_teile()
		var M := m0
		var c := c0 * m0
		for t in teile:
			M += float(t[0])
			c += (t[1] as Vector3) * float(t[0])
		c /= M
		ok("Mast: Stufe %d Masse und Schwerpunkt = Rechnung" % s, absf(m().total_mass - M) < 1e-3 and absf(m().chassis.mass - M) < 1e-3 and m().com_lokal.distance_to(c) < 1e-4, "%.2f kg (+%.2f), Schwerpunkt %+.1f mm hoch, %+.1f mm rechts" % [M, M - m0, (c.y - c0.y) * 1000.0, c.z * 1000.0])
		await _sek(1.0)
		win.append(_kippt_bei())
		var hk: float = m().robot_cam.global_position.y
		ok("Mast: Stufe %d Kamera auf der Höhe" % s, absf(hk - [0.0, 1.45, 2.10][s] - 0.18) < 0.08, "%.2f m" % hk)
	ok("Mast: höher = kippt früher", win[0] > win[1] and win[1] > win[2], "%.1f° / %.1f° / %.1f°" % win)
	ok("Mast: 7 W", absf(auf().watt() - 7.0) < 0.01)
	var cam: Node3D = m().robot_cam
	ok("Mast: Kamera schaut nach vorne", -cam.global_transform.basis.z.dot(m().chassis.global_transform.basis.x) > 0.99)
	auf().setze("schwenk", 90)
	auf().setze("neige", 20)
	var b := -cam.global_transform.basis.z
	ok("Mast: 90° nach links geschwenkt, 20° hinauf", b.dot(-m().chassis.global_transform.basis.z) > 0.9 and absf(rad_to_deg(asin(b.y)) - 20.0) < 3.0, str(b))
	auf().setze("neige", -90)
	ok("Mast: Neigen begrenzt", auf().mast.neige == -35.0)
	m().set_target("pan", 0.0)
	ok("Mast: Schwenken auch wie bei den andern (set_target)", -cam.global_transform.basis.z.dot(m().chassis.global_transform.basis.x) > 0.7)
	auf().setze("schwenk", 0)
	auf().setze("neige", 0)
	auf().setze("mastbild", 0)
	ok("Mast: ohne Mastbild wieder der Blick der Figur", m().robot_cam == cam0)
	auf().setze("mastbild", 1)
	if DisplayServer.get_name() == "headless":
		print("  UNGEPRÜFT ohne Bild: Kamerabild am Mast nicht leer (dafür: xvfb-run … --rendering-driver opengl3 … --nur mast)")
	else:
		lab.set_pip(true)
		var tr := TextureRect.new()
		root.add_child(tr)
		tr.texture = auf().mast.bild(tr)
		for i in 20:
			await process_frame
		for e in [["Roboter-Kamera des Labors", lab.pip_vp.get_texture()], ["eigenes kleines Bild", tr.texture]]:
			var img: Image = e[1].get_image()
			var farben := {}
			for x in range(0, img.get_width(), 8):
				for y in range(0, img.get_height(), 8):
					farben[img.get_pixel(x, y).to_html()] = true
			ok("Mast: Bild nicht leer: " + str(e[0]), farben.size() > 20, "%d × %d, %d Farben" % [img.get_width(), img.get_height(), farben.size()])
		tr.free()
		auf().mast.bild_weg()
	await par("last", 30.0)
	ok("Mast: bleibt nach dem Umbau stehen", auf().mast.stufe == 2 and m().robot_cam != null and m().robot_cam.global_position.y > 2.0)
	await par("last", 35.0)
	do({"do": "fahren", "drive": 1.0})
	await _sek(3.0)
	do({"do": "stop"})
	ok("Mast: Ziehen geht mit hohem Mast", m().tempo > 0.5 and not m().gekippt, "%.2f m/s" % m().tempo)
	await hin("gras")
	var dach := _koerper(Vector3(3, 0.1, 3), Transform3D(Basis(), m().chassis.global_position + Vector3(0, 1.5, 0)))
	auf().setze("mast", 0)
	await _sek(0.1)
	ok("Mast: zu niedrig für hoch, Grund", not auf().setze("mast", 2) and "niedrig" in auf().grund(), auf().grund())
	dach.free()
	ok("Mast: abgenommen = wie vorher", absf(m().total_mass - m0) < 1e-4 and m().com_lokal.is_equal_approx(c0) and m().robot_cam == m().figur.kopf.get_node("roboterkamera") and auf().watt() == 0.0)
