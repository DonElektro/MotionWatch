extends SceneTree
## Kapitel 6 «Das versteckte Tal» (Grossvater, 29.11.2026) einmal ganz durchspielen, mit der echten Welt (kit_k6_welt.gd von
## H6W), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k6_test.gd" -- --no-update --no-tour
## Wie ein Spieler: Riss mit Wärmebild / IR, Maggie selbst steuern (H) und die Dose holen lassen, durch den Gang kriechen,
## durchzwängen, Steinmannli wählen, Maggie die Stufe hinunterheben, Spur, über die Lücke springen, balancieren, Arven umarmen,
## Maggie gräbt, das Brett am Seil (Maggie springt und zieht), Maggie über den Steg tragen, helle Steine, die Rampen der
## Schlucht, geduckt hinter den Vorhang, die Skizze ausrichten, die Steinbank, warten bis zum Streiflicht – bis «Ende von
## Kapitel 6». Dazu: die Spielzeit (geschätzt: Filme + Wege + Rätsel) und das Tal frei im Spielstand.
## Ende: «K6-Test OK» oder «SCRIPT ERROR: K6-Test: …».

const SS = preload("res://scripts/spielstand.gd")
const G = preload("res://scripts/kit_k6_gelaende.gd")

var errs: Array = []
var m = null
var k = null
var film_s := 0.0                     # the films (their length, not skipped time)
var weg_m := 0.0                      # metres walked
var raetsel := 0                       # goals that are puzzles (not just walking)
var t_start := 0
var von := 1                          # the sections this file plays (see _lauf)
var bis := 2
var ausweichen := 0                   # side steps in geh() (stuck at something)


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
		errs.append(was + "  szene " + szene() + " schritt " + str(k.schritt_i if k != null else -1) + " " + JSON.stringify(info().get("figur", {}).get("log", [])))
		if OS.get_environment("TEST_K6_LOG") != "" and k != null:
			var fp: Vector3 = k.figur.pos()
			print("     ", errs[-1], "\n     bis ", k.schritt.get("bis", ""), " bei ", k.par.tal_von(fp), " y ", fp.y, " boden ", m.ground_y(fp.x, fp.z), " zustand ", k.figur.zustand, " phase ", k.phase)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func szene() -> String:
	return str(info().get("szene", "")) if m != null else ""


func filme_weg() -> void:
	for i in range(10):
		await _warte(0.3)
		if k.phase == "film":
			film_s += float(k.regie.film_dauer())
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func tal(x: float, z: float) -> Vector3:
	return k.par.W(k.par.G(x, z))


func geh(punkte: Array, r := 0.5, rennen := true, max_s := 60.0) -> bool:
	for p in punkte:
		var w: Vector3 = tal(float(p[0]), float(p[1]))
		var t := 0.0
		var alt: Vector3 = k.figur.pos()
		var prog_p: Vector3 = alt
		var prog_t := 0.0
		var seite := 1.0
		while t < max_s:
			var fp: Vector3 = k.figur.pos()
			if Vector2(fp.x, fp.z).distance_to(Vector2(w.x, w.z)) < r:
				break
			if k.phase == "film":
				await filme_weg()
			if fp.distance_to(prog_p) > 0.5:
				prog_p = fp
				prog_t = t
			elif t - prog_t > 3.0 and t < 40.0:              # stuck at something: a step to the side, like a player (round a tree)
				ausweichen += 1
				var to := Vector3(w.x - fp.x, 0, w.z - fp.z).normalized()
				var sw: Vector3 = fp + to.cross(Vector3.UP) * 2.0 * seite - to * 0.5
				c({"do": "eingabe", "ziel": [sw.x, sw.z], "run": false, "s": 1.0})
				await _warte(1.0)
				seite = -seite
				prog_t = t
				prog_p = k.figur.pos()
			c({"do": "eingabe", "ziel": [w.x, w.z], "run": rennen, "s": 0.3})
			await _warte(0.25)
			t += 0.25
		weg_m += alt.distance_to(k.figur.pos())
		if t >= max_s:
			print("     geh: hängt bei ", k.par.tal_von(k.figur.pos()), " auf dem Weg zu ", p, " zustand ", k.figur.zustand)
			return false
	return true


func geh_weg(x: float, z: float, r := 0.6) -> bool:
	"""like a player who keeps to the way: along kit_k6_gelaende.weg_genau to the point nearest the goal, then straight there"""
	var W: PackedVector2Array = G.weg_genau()
	var me: Vector2 = k.par.tal_von(k.figur.pos())
	var i0 := 0
	var i1 := 0
	for i in range(W.size()):
		if W[i].distance_to(me) < W[i0].distance_to(me):
			i0 = i
		if W[i].distance_to(Vector2(x, z)) < W[i1].distance_to(Vector2(x, z)):
			i1 = i
	var pts: Array = []
	var st := 1 if i1 >= i0 else -1
	var i := i0
	while i != i1 + st:
		pts.append([W[i].x, W[i].y])
		i += st
	pts.append([x, z])
	return await geh(pts, r)


func gs(sv: float, qv: float) -> Array:
	var v: Vector2 = G.schlucht_tal(sv, qv)
	return [v.x, v.y]


func aktion() -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
	await _warte(0.6)


func aktion_bei(x: float, z: float) -> void:
	await geh([[x, z]], 0.35, false)
	await aktion()
	if OS.get_environment("TEST_K6_LOG") != "":
		print("     aktion bei ", k.par.tal_von(k.figur.pos()), " → ", k.par.aktion_bei(k.figur.pos(), false).get("id", "-"), " erledigt ", k.erledigt.keys().slice(-3))


func springen_nach(x: float, z: float) -> void:
	"""a jump towards a valley point (run up, jump)"""
	var w: Vector3 = tal(x, z)
	c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "sprung": true, "s": 0.6})
	await _warte(1.2)
	await _bis(func(): return k.figur.zustand == "boden", 3.0)
	if OS.get_environment("TEST_K6_LOG") != "":
		print("     sprung → ", k.par.tal_von(k.figur.pos()), " ", k.figur.zustand, " ", k.figur.log_.slice(-5))


func anlauf_sprung(x: float, z: float, ab_m: float) -> void:
	"""a run-up towards a valley point, the jump when it is ab_m metres away (like a player at an edge)"""
	var w: Vector3 = tal(x, z)
	var t := 0.0
	while t < 6.0 and Vector2(k.figur.pos().x, k.figur.pos().z).distance_to(Vector2(w.x, w.z)) > ab_m:
		c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "s": 0.1})
		await _warte(0.04)
		t += 0.04
	c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "sprung": true, "s": 0.5})
	await _warte(1.0)
	await _bis(func(): return k.figur.zustand == "boden", 3.0)
	if OS.get_environment("TEST_K6_LOG") != "":
		print("     anlauf → ", k.par.tal_von(k.figur.pos()), " ", k.figur.zustand, " ", k.figur.log_.slice(-4))


func arve_stand(id: String) -> Vector2:
	"""where one stands to hug a stone pine: beside its trunk, on the side of the way"""
	var a: Array = k.k3.ARVEN[id]
	var c := Vector2(float(a[0]), float(a[1]))
	var r := float(a[2]) * 1.6 / TAU
	var best := c
	var bd := 1.0e9
	for p in G.weg_genau():
		if p.distance_to(c) < bd:
			bd = p.distance_to(c)
			best = p
	return c + (best - c).normalized() * (r + 0.7)


var gesetzt: Array = []


func zur_arve(id: String) -> void:
	var sp: Vector2 = arve_stand(id)
	var a0 := ausweichen
	var ok: bool = await geh_weg(sp.x, sp.y)
	if OS.get_environment("TEST_K6_LOG") != "":
		print("     zur ", id, ": ", "ok" if ok else "NICHT erreicht", ", ausgewichen ", ausweichen - a0, "x")
	if not ok:
		gesetzt.append(id)                                     # (not reached on foot: noted, the puzzle is tested from there)
		c({"do": "setzen", "tal": [sp.x, sp.y]})
		await _warte(0.5)


func balancieren() -> bool:
	var t := 0.0
	while t < 25.0 and k.figur.zustand == "balance":
		c({"do": "eingabe", "mv": [1, 0], "s": 0.25})
		k.figur.balance = 0.0                               # (the test keeps the balance: we test the way, not the thumbs)
		await _warte(0.2)
		t += 0.2
	return await _bis(func(): return k.figur.zustand in ["boden", "film"], 3.0)   # (across: a film may start at once)


func k3(d: Dictionary) -> Dictionary:
	d["do"] = "k3"
	return c(d)


func haltung(h: String) -> void:
	c({"do": "haltung", "setzen": h})
	await _warte(0.3)


func ziel_fertig(bis: String, secs := 8.0) -> bool:
	return await _bis(func(): return str(k.schritt.get("bis", "")) != bis or k.phase == "film", secs)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false                     # (no window here: else the simulator «rests» at 5 pictures/s - physics slower than play)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	SS.set_setting("k6_tal_frei", false)
	t_start = Time.get_ticks_msec()
	c({"do": "start", "kapitel": 6, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	var ok: bool = await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 90.0)
	pruef(ok, "Start Kapitel 6")
	if not ok:
		_ende()
		return
	k = m.kit
	pruef(k.kapitel == 6 and str(k.daten.TITEL) == "Das versteckte Tal" and k.k3 != null and k.k3.name == "kit_k6", "Kapitel 6: Daten, Modul kit_k6 geladen")
	pruef(k.k3.welt != null, "die Welt des Tals (kit_k6_welt.gd, H6W) steht")
	pruef(6 in k.kapitel_liste(), "Kapitel 6 im Kapitelwähler")
	# which sections: in the CI four files (one file would take longer than a CI job may: the walking is real time) -
	# kit_k6_test.gd 1–2, kit_k6b_test.gd 3, kit_k6c_test.gd 4, kit_k6d_test.gd 5–6. Whole run: TEST_K6_GANZ=1; TEST_K6_AB=N
	# from N on, TEST_K6_NUR=N only N (local tests).
	if OS.get_environment("TEST_K6_GANZ") != "":
		von = 1
		bis = 6
	if OS.get_environment("TEST_K6_AB") != "":
		von = int(OS.get_environment("TEST_K6_AB"))
		bis = 6
	if OS.get_environment("TEST_K6_NUR") != "":
		von = int(OS.get_environment("TEST_K6_NUR"))
		bis = von
	print("     Abschnitte %d bis %d" % [von, bis])
	for n in range(von, bis + 1):
		var t0 := Time.get_ticks_msec()
		await call("_teil%d" % n, n == von and n > 1)
		print("     Abschnitt %d: %.0f s" % [n, (Time.get_ticks_msec() - t0) / 1000.0])
	# the time of a player: the films, walking (1.5 m/s on average) and the puzzles (about 45 s each, with the hints)
	var min_ := (film_s + weg_m / 1.5 + raetsel * 45.0) / 60.0
	print("     Spielzeit geschätzt: %.1f Min. (Filme %.1f Min., Weg %.0f m, %d Rätsel)" % [min_, film_s / 60.0, weg_m, raetsel])
	if von == 1 and bis == 6:
		pruef(min_ >= 18.0 and min_ <= 34.0, "Spielzeit im Rahmen 20–30 Min. (%.1f)" % min_)
	_ende()


func _sq() -> Vector2:
	return G.schlucht_sq(k.par.tal_von(k.figur.pos()))


func _ende() -> void:
	if m != null and m.kit != null:
		m.kit.stop()
	if errs.is_empty():
		print("K6-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("K6-Test: " + str(e))
		print("SCRIPT ERROR: K6-Test: %d Fehler" % errs.size())
		quit(1)



func _teil1(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 1 > 1:
		c({"do": "szene", "value": "s01_kluft"})
		await _warte(1.0)
	# ---- 1 the chamber -------------------------------------------------------------------------------------------------
	await filme_weg()
	ok = await _bis(func(): return szene() == "s02_risse", 6.0)
	pruef(ok, "Szene 2: die drei Risse")
	k3({"was": "waerme", "an": true})
	await _warte(0.3)
	pruef(k.k3.waerme_an and k.k3._nur_waerme.size() > 0 and (k.k3._nur_waerme[0] as Node3D).visible, "Wärmebild: die kalte Luft aus dem linken Riss")
	k3({"was": "waerme", "an": false})
	if not k.ir_an:
		k.ir_umschalten()
	await _warte(0.2)
	pruef(k.ir_an, "IR-Licht: das Zeichen über dem Riss")
	k.ir_umschalten()
	await aktion_bei(-855.0, 488.2)
	pruef(not k.erledigt.has("riss_eng") and szene() == "s02_risse", "der rechte Riss: zu eng (noch nicht gelöst)")
	await aktion_bei(-855.0, 489.7)
	raetsel += 1
	await filme_weg()
	ok = await _bis(func(): return szene() == "s03_maggie", 6.0)
	pruef(ok, "Szene 3: Maggie zuerst")
	# Maggie steered by the player (H) into the crevice, Aktion = she brings the tin
	k3({"was": "hund", "an": true})
	await _warte(0.4)
	pruef(k.k3.hund_an and k.steuer_maggie, "Wechsel: jetzt steuert man Maggie (die Figur folgt)")
	var rz: Vector2 = G.anker_xz("gang_ritze")
	var hz := tal(rz.x, rz.y)
	t = 0.0
	var gw: PackedVector2Array = k.k3.gang_weg()
	gw.resize(gw.size() - 1)
	gw.append(rz)
	for gi in range(gw.size()):
		var z3 := tal(gw[gi].x, gw[gi].y)
		var t1 := 0.0
		while t1 < 20.0 and Vector2(k.hund.welt().x, k.hund.welt().z).distance_to(Vector2(z3.x, z3.z)) > 0.5:
			var hp: Vector3 = k.hund.welt()
			var d := Vector3(z3.x - hp.x, 0, z3.z - hp.z).normalized()
			k.hund.steuern(Vector2(d.x, d.z), 0.05)            # (the kit gives the stick like this every frame)
			await _warte(0.03)
			t1 += 0.03
	pruef(k.hund.welt().distance_to(hz) <= 1.2, "Maggie durch den engen Riss bis zur Dose gesteuert (%.1f m)" % k.hund.welt().distance_to(hz))
	k3({"was": "hund_aktion", "art": "aktion"})
	ok = await _bis(func(): return k.funde.has("seite1"), 8.0)
	pruef(ok, "Maggie holt die Dose: Tagebuchseite 1")
	k3({"was": "hund", "an": false})
	await _warte(0.3)
	pruef(not k.k3.hund_an and not k.steuer_maggie, "zurück zur Figur, Maggie folgt")
	await filme_weg()
	ok = await _bis(func(): return szene() == "s04_gang", 6.0)
	pruef(ok, "Szene 4: der Gang")
	k.lampe_schalten(true)
	var gp: Array = []
	for p in k.k3.gang_weg():
		gp.append([p.x, p.y])
	await geh(gp.slice(0, 4), 0.4, false)
	await geh([gp[4]], 0.4, false, 12.0)                     # (must stop at the low place)
	var vx: float = k.par.tal_von(k.figur.pos()).x
	pruef(vx > float(gp[4][0]) + 0.5, "aufrecht: an der niedrigen Stelle ist Schluss (%.1f)" % vx)
	await haltung("geduckt")
	await haltung("kriechen")
	ok = await geh(gp.slice(4, 9), 0.45, false)
	pruef(ok, "gekrochen durch den Gang (Haltung %s)" % k.halt.haltung)
	await haltung("stehen")
	await aktion_bei(-882.0, 494.6)
	raetsel += 1
	ok = await _bis(func(): return szene() == "s05_nebel" or k.phase == "film", 5.0)
	pruef(ok, "seitwärts durchgezwängt: draussen")
	await filme_weg()
	# 02.12.2026 (Besitzer): no fog after the passage - a clear day, the valley in sight
	pruef(not k.k3.nebel_an and k.k3.welt != null and float(k.k3.welt.nebel) < 0.01 and str(m.weather) == "clear",
			"draussen: kein Nebel, klarer Tag (nebel %s, Wetter %s)" % [k.k3.welt.nebel if k.k3.welt != null else -1, m.weather])
	k.lampe_schalten(false)


func _teil2(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 2 > 1:
		c({"do": "szene", "value": "s05_nebel"})
		await _warte(1.0)
	# ---- 2 the band ---------------------------------------------------------------------------------------------------------
	ok = await geh([[-905.0, 488.0], [-935.0, 474.0], [-955.0, 463.6]], 0.7)
	await filme_weg()
	pruef(ok and szene() == "s06_gabelung", "Felsband bis zur Gabelung")
	await aktion_bei(-959.0, 462.0)
	pruef(not k.erledigt.has("sm_b"), "ein runder Haufen: nur Schutt")
	await aktion_bei(-962.0, 457.2)
	raetsel += 1
	ok = await ziel_fertig("aktion:sm_a")
	pruef(ok and k.erledigt.has("sm_a"), "Rätsel 2: das Steinmannli mit dem Zeiger")
	ok = await geh([[-994.0, 444.0], [-1020.0, 432.0]], 0.7)
	await filme_weg()
	pruef(ok and szene() == "s07_kanzel", "die Kanzel: der erste Blick")
	pruef(k.k3.welt == null or float(k.k3.welt.nebel) < 0.01, "der erste Blick: kein Nebel, das Tal klar")
	pruef(k.k3.album.has("steinbock"), "der weisse Steinbock (Blinki macht das Foto)")
	await aktion_bei(-1023.2, 435.0)
	ok = await _bis(func(): return k.funde.has("seite2"), 4.0)
	pruef(ok, "Tagebuchseite 2 unter dem Steinmannli")
	await filme_weg()
	ok = await _bis(func(): return szene() == "s08_stufen", 6.0)
	ok = ok and await geh([[-1036.0, 424.6], [-1040.4, 421.0]], 0.45, false)
	pruef(ok, "oben auf der hohen Stufe")
	await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:maggie_runter", 4.0)
	pruef(not k.k3.maggie_frei(Vector2(-1040.0, 421.0), Vector2(-1044.0, 420.0)), "Maggie kommt allein nicht hinunter")
	await aktion()
	raetsel += 1
	ok = await _bis(func(): return k.erledigt.has("maggie_runter"), 3.0)
	pruef(ok, "Maggie hinuntergehoben")
	await geh([[-1041.7, 420.4]], 0.3, false)              # to the edge, then jump down
	for i in range(3):
		await springen_nach(-1045.0, 418.6)
		if k.par.tal_von(k.figur.pos()).x < -1042.4:
			break
	ok = await geh([[-1046.0, 418.0]], 0.8)
	await _bis(func(): return szene() == "s09_gemsband", 6.0)
	await filme_weg()
	pruef(szene() == "s09_gemsband", "Szene 9: das Gemsband")
	await aktion_bei(-1063.0, 407.8)
	raetsel += 1
	ok = await _bis(func(): return k.erledigt.has("spur"), 3.0)
	pruef(ok, "Maggie schnüffelt die Spur des Steinbocks")
	var B: Dictionary = k.daten.BRUCH
	var vor: Vector2 = (B["c"] as Vector2) - (B["richtung"] as Vector2) * 1.1
	var nach: Vector2 = (B["c"] as Vector2) + (B["richtung"] as Vector2) * 1.4
	await geh([[vor.x, vor.y]], 0.35, false)
	await geh([[nach.x, nach.y]], 0.35, false, 12.0)         # (must stop at the gap: no need to push for a minute)
	var nv: Vector2 = k.par.tal_von(k.figur.pos())
	pruef((nv - (B["c"] as Vector2)).dot(B["richtung"]) < 0.0, "zu Fuss nicht über die Lücke")
	for i in range(3):
		var weit: Vector2 = (B["c"] as Vector2) - (B["richtung"] as Vector2) * 3.5
		await geh([[weit.x, weit.y]], 0.4, false)
		await anlauf_sprung(nach.x, nach.y, 2.1)
		if (k.par.tal_von(k.figur.pos()) - (B["c"] as Vector2)).dot(B["richtung"]) > 0.4:
			break
		await _bis(func(): return k.figur.zustand == "boden", 4.0)
	pruef((k.par.tal_von(k.figur.pos()) - (B["c"] as Vector2)).dot(B["richtung"]) > 0.4, "über die Lücke gesprungen")
	ok = await geh([[-1078.0, 400.0], [-1095.0, 392.0]], 0.8)
	await filme_weg()
	pruef(ok and szene() == "s10_urwald", "hinunter in den Urwald")


func _teil3(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 3 > 1:
		c({"do": "szene", "value": "s10_urwald"})
		await _warte(1.0)
	# ---- 3 the forest ---------------------------------------------------------------------------------------------------------
	await aktion_bei(-1124.6, 403.0)
	pruef(k.figur.zustand == "balance", "über den liegenden Stamm: balancieren")
	ok = await balancieren()
	pruef(ok, "balanciert")
	await geh([[-1132.2, 403.0]], 0.8)
	for id in ["arve1", "arve2", "arve3", "arve4"]:
		await zur_arve(id)
		await aktion()
	pruef(k.merker.has("umarmt_arve3") and not k.erledigt.has("arve4"), "Arven umarmt und gemessen (2 … 3½ Armlängen)")
	await zur_arve("arve5")
	pruef(gesetzt.is_empty(), "alle Arven zu Fuss erreicht, ohne Hängenbleiben (gesetzt: %s)" % [gesetzt])
	await aktion()
	raetsel += 1
	ok = await _bis(func(): return k.erledigt.has("arve5"), 3.0)
	pruef(ok, "Rätsel 3: die dickste Arve (4 Armlängen) – sein Zeichen")
	await _warte(0.6)
	var mg: Vector2 = k.par.aktion("maggie_grab")["p"]
	await aktion_bei(mg.x + 1.0, mg.y - 1.0)
	ok = await _bis(func(): return k.funde.has("seite3"), 30.0)
	pruef(ok, "Maggie gräbt die Dose aus: Tagebuchseite 3")
	await filme_weg()
	ok = await geh([[-1180.0, 482.0], [-1186.0, 497.0]], 0.8)
	await filme_weg()
	pruef(ok and szene() == "s12_spalt", "am Waldrand, in die Schlucht")


func _teil4(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 4 > 1:
		c({"do": "szene", "value": "s12_spalt"})
		await _warte(1.0)
	# ---- 4 the gorge -------------------------------------------------------------------------------------------------------
	await geh([gs(2.0, 0.0), gs(3.0, 0.4)], 0.4, false)
	await geh([gs(6.4, 0.4)], 0.4, false, 12.0)
	pruef(_sq().x < 4.4, "zu Fuss nicht über den Spalt")
	await geh([gs(3.2, 0.5)], 0.4, false)
	await aktion()
	raetsel += 1
	ok = await _bis(func(): return k.erledigt.has("brett"), 16.0)
	pruef(ok and k.k3.brett and k.merker.has("festgebissen"), "Maggie springt hinüber, beisst sich am Seil fest und zieht das Brett")
	ok = await geh([gs(6.8, 0.5), gs(7.6, 1.6)], 0.45, false)
	await _bis(func(): return szene() == "s13_steg", 4.0)
	pruef(ok and szene() == "s13_steg", "über das Brett")
	pruef(not k.k3.maggie_frei(G.schlucht_tal(7.5, 1.0), G.schlucht_tal(11.0, 1.0)), "Maggie traut sich nicht über die Gumpe")
	var tp: Vector2 = k.par.aktion("tragen")["p"]
	await aktion_bei(tp.x, tp.y)
	pruef(k.k3.tragen, "Maggie auf dem Arm")
	await geh([gs(7.9, 2.9)], 0.35, false)                  # like a player: along the dry edge to the plank (straight = the pool)
	await aktion()
	pruef(k.figur.zustand == "balance", "mit Maggie über den Steg")
	ok = await balancieren()
	await _bis(func(): return szene() == "s14_gumpe", 6.0)
	await filme_weg()
	pruef(ok and szene() == "s14_gumpe" and not k.k3.tragen, "drüben, Maggie wieder auf den eigenen Pfoten (%s, %s, %s)" % [ok, szene(), k.k3.tragen])
	var S: Dictionary = k.daten.GORGE
	await geh([gs(14.1, 0.4)], 0.35, false)
	var nass0: int = k.figur.nass
	for st in S["hell"]:
		var sv: Vector2 = G.schlucht_tal(float(st[0]), float(st[1]))
		await springen_nach(sv.x, sv.y)
	await springen_nach(G.schlucht_tal(21.3, 0.0).x, G.schlucht_tal(21.3, 0.0).y)
	raetsel += 1
	ok = await geh([gs(21.0, -2.8)], 0.6)
	await _bis(func(): return szene() == "s15_fall1", 6.0)
	pruef(ok and szene() == "s15_fall1", "über die hellen Steine (nass: %d)" % (k.figur.nass - nass0))
	var wp: Array = []
	for w in G.WEG_SCHLUCHT:
		if float(w[0]) > 21.0:
			wp.append(gs(float(w[0]), float(w[1])))
	ok = await geh(wp.slice(0, 2), 0.6)
	pruef(ok, "das Band an der Felsrippe hinauf, neben dem Ersten Fall")
	ok = await geh([gs(70.0, 0.0), gs(100.0, 0.5)], 0.8)
	await _bis(func(): return szene() == "s16_vorhang", 6.0)
	await filme_weg()
	pruef(ok and szene() == "s16_vorhang", "Szene 16: der Vorhang")
	k3({"was": "waerme", "an": true})
	raetsel += 1
	ok = await geh([gs(104.5, 2.9), gs(124.0, 2.9)], 0.5, false)
	pruef(ok, "das Band rechts hinauf bis zum Vorhang")
	await geh([gs(125.0, 2.4)], 0.4, false)
	pruef(_sq().x < 124.6, "aufrecht nicht hinter den Vorhang")
	await haltung("geduckt")
	ok = await geh([gs(125.0, 2.4), gs(125.6, 1.5), gs(125.7, -1.0)], 0.4, false)
	await filme_weg()
	pruef(ok and not k.merker.has("nass_vorhang"), "geduckt hinter den Vorhang, trocken")
	await aktion()
	ok = await _bis(func(): return k.funde.has("seite4"), 4.0)
	pruef(ok, "Tagebuchseite 4 in der Nische")
	await filme_weg()
	await haltung("stehen")
	pruef(k.abzeichen.has("hinter_dem_vorhang"), "Abzeichen «Hinter dem Vorhang»")
	ok = await geh([gs(125.9, -3.0), gs(127.5, -3.0), gs(139.5, -3.0), gs(143.0, -1.0), gs(149.0, 0.0)], 0.6)
	await _bis(func(): return szene() == "s17_wiese", 6.0)
	await filme_weg()
	pruef(ok and szene() == "s17_wiese", "die Rinne hinauf: die Alpwiese")


func _teil5(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 5 > 1:
		c({"do": "szene", "value": "s17_wiese"})
		await _warte(1.0)
		k.funde["seite4"] = true
	# ---- 5 the meadow --------------------------------------------------------------------------------------------------------
	ok = await geh_weg(-1302.0, 690.0, 0.8)
	pruef(ok, "zum Platz der Skizze")
	await aktion()
	pruef(k.k3.skizze_an, "die Skizze über der Landschaft")
	var gut := false
	for i in range(72):
		k.regie.yaw = i * TAU / 72.0
		k.regie.drag_t = k.uhr + 100.0
		await _warte(0.15)
		if OS.get_environment("TEST_K6_LOG") != "" and i % 6 == 0:
			var fw: Vector3 = k.bt.tal.global_transform.basis.inverse() * (-m.view_cam.global_transform.basis.z)
			print("     skizze yaw %.2f → blick %.0f°, gut %.2f, an %s, art %s, bis %s, nah %.1f, phase %s" % [k.regie.yaw, rad_to_deg(atan2(fw.x, -fw.z)), float(k.k3._skizze_gut), k.k3.skizze_an, k.regie.art,
					str(k.schritt.get("bis", "")), k.par.tal_von(k.figur.pos()).distance_to(k.daten.ANKER_K6["skizzen_platz"]), k.phase])
		if float(k.k3._skizze_gut) > 0.05:
			await _warte(1.6)                                   # (it fits: hold still a moment)
		if k.erledigt.has("skizze"):
			gut = true
			break
	raetsel += 1
	pruef(gut, "Rätsel 5: die Skizze passt (Blick nach 205°)")
	ok = await geh_weg(-1314.0, 708.0, 0.8)
	await filme_weg()
	pruef(ok and szene() == "s18_rastplatz", "der Rastplatz")
	await geh([[-1318.0, 705.6]], 0.35, false)
	await aktion()
	ok = await _bis(func(): return k.funde.has("seite5"), 4.0)
	pruef(ok, "die letzte Tagebuchseite")
	await filme_weg()
	await filme_weg()
	var bk: Vector2 = k.par.aktion("bank")["p"]
	await aktion_bei(bk.x, bk.y)
	ok = await _bis(func(): return szene() == "s19_talende", 6.0)
	pruef(ok, "auf der Steinbank: Zeitsprung zum Abend")


func _teil6(als_start := false) -> void:
	var ok := true
	var t := 0.0
	if als_start and 6 > 1:
		c({"do": "szene", "value": "s19_talende"})
		await _warte(1.0)
	# ---- 6 the valley head -----------------------------------------------------------------------------------------------------
	ok = await geh([[-1350.0, 776.0], [-1370.0, 796.0], [-1388.0, 818.0], [-1398.0, 838.0]], 0.8)
	pruef(ok, "über den Blockschutt zum letzten Steinmannli")
	await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:sonne", 4.0)
	var wa: Vector2 = k.par.aktion("wand")["p"]
	await aktion()
	raetsel += 1
	pruef(k.k3.warten_an, "warten: die Zeit läuft schneller")
	ok = await _bis(func(): return szene() == "s20_zeichen" or k.phase == "film", 70.0)
	pruef(ok and float(m.hour()) >= 19.6, "die Sonne berührt den Riedspitz (%.2f h)" % float(m.hour()))
	await _warte(4.0)
	pruef(float(k.k3._zeichen_k) > 0.2, "das fremde Zeichen erscheint im Streiflicht (%.2f)" % float(k.k3._zeichen_k))
	await filme_weg()
	ok = await _bis(func(): return k.phase == "ende", 6.0)
	pruef(ok and k.hud._ende != null, "Ende von Kapitel 6 – Fortsetzung folgt")
	pruef(bool(SS.setting("k6_tal_frei", false)), "das Tal ist im «Frei erkunden» freigeschaltet (nur über die Kammer)")
	pruef(k.abzeichen.has("talhueter"), "Abzeichen «Talhüter»")
	if not gesetzt.is_empty():
		print("     WARNUNG: zu Fuss nicht erreicht (gesetzt): ", gesetzt)
	print("     Abzeichen: ", k.abzeichen.keys(), " · Steinmannli: ", k.k3.steinmannli.size(), " / 12 · Album: ", k.k3.album.keys())