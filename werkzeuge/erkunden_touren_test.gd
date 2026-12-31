extends SceneTree
## Test «Tagestouren» (E2, Freigabe des Besitzers 24.12.2026): jede Tour von Anfang bis Ende begehbar auf der Landschaft des
## Bergtals - gerechnet (Steigung, Hindernisse, Wasser; auch im Winter und in der Sparstufe) und von der echten Figur dem
## Kompass nach abgelaufen, vom Startplatz beim Frei erkunden aus. Dazu das Menü (Seite, ×, zurück, Handy, Controller).
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/erkunden_touren_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 30
## Ohne --fixed-fps geht es auch, nur langsamer. Rot nach einer Änderung an der Landschaft: werkzeuge/erkunden_touren_wege.gd.
## Ende: «Erkunden-Touren-Test OK» oder «SCRIPT ERROR: Erkunden-Touren-Test: …».

const Touren = preload("res://scripts/erkunden_touren.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const Bt = preload("res://scripts/bergtal.gd")
const STEIL := 1.1                   # the figure walks up to 1.25 (kit_figur.STEIL)

var main
var errs := []
var teile := ["menue", "see", "kapelle"]                     # «gletscher» und «pass»: erkunden_touren_fern_test.gd (31.12.2026: zusammen 15 Min. im CI)
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func _bt():
	return main.scenes.data["bergtal"]


func _rechnen(id: String) -> Array:
	"""every 0.4 m of the way: what is in the way ([] = walkable, both directions)"""
	var b = _bt()
	var out := []
	var L: float = Touren.laenge(Touren.WEGE[id])
	var alt := INF
	var s := 0.0
	while s <= L:
		var q: Vector2 = Touren.punkt(id, s)
		var w: Vector3 = b.WG(q.x, q.y)
		var g: float = main.ground_y(w.x, w.z)
		if alt < INF and absf(g - alt) > STEIL * 0.4:
			out.append("steil %.2f bei %s" % [absf(g - alt) / 0.4, q])
		var gx: float = main.ground_y(w.x + 0.4, w.z) - main.ground_y(w.x - 0.4, w.z)
		var gz: float = main.ground_y(w.x, w.z + 0.4) - main.ground_y(w.x, w.z - 0.4)
		if Vector2(gx, gz).length() / 0.8 > STEIL:                 # (beside the way too: one step off it is no wall)
			out.append("Böschung %.2f bei %s" % [Vector2(gx, gz).length() / 0.8, q])
		if main.keep_out(Vector2(w.x, w.z), 0.35, true, true).distance_to(Vector2(w.x, w.z)) > 0.01:
			out.append("Hindernis bei %s" % q)
		var wa: Dictionary = Welt.wasser(main, w)
		if not wa.is_empty() and str(wa["art"]) != "bach":
			out.append("Wasser bei %s" % q)
		alt = g
		s += 0.4
	return out


func _laufen(p, id: String) -> void:
	"""the real figure from the start place of «Frei erkunden», always towards the arrow of the compass"""
	var b = _bt()
	var t = p.touren
	p.figur.setzen(b.WG(30.0, 24.0), 0.0)
	await wait(0.3)
	main.entdecken.reset("bergtal")
	ok("%s: beginnt" % id, t.starten(id) and t.kompass_ziel() is Vector3 and t.zeile() != "")
	var ts := 0.0                                                # game seconds
	var still := 0.0
	var alt: Vector3 = p.figur.pos()
	var weit := 0.0
	var grund := ""
	while t.aktiv == id:
		var z = t.kompass_ziel()
		var pos: Vector3 = p.figur.pos()
		if z is Vector3:
			var d := Vector2(z.x - pos.x, z.z - pos.z)
			if d.length() > 0.5:
				p.actor.heading = atan2(-d.x, -d.y)
		p.test_walk(Vector2(1, 0), 0.5, true)
		await process_frame
		var dt := root.get_process_delta_time()
		ts += dt
		still += dt
		if p.figur.pos().distance_to(alt) > 3.0:
			alt = p.figur.pos()
			still = 0.0
		if float(t.info()["rest"]) < 1.0e6 and ts > 20.0:
			weit = maxf(weit, float(t.info()["neben"]))
		if p.wasser == "schwimmen":
			grund = "schwimmt"
		elif still > 6.0:
			grund = "steckt fest"
		elif ts > 900.0:
			grund = "zu lange"
		if grund != "":
			var v: Vector3 = b.V(p.figur.pos())
			for o in main._ob_near(Vector2(p.figur.pos().x, p.figur.pos().z)):
				if float(main._ob_closest(o, Vector2(p.figur.pos().x, p.figur.pos().z))[1]) < 1.0:
					print("    Hindernis daneben: ", o)
			grund += " bei (%.1f, %.1f), %s" % [v.x, v.z, t.zeile()]
			break
	p.test_walk(Vector2.ZERO, 0.0, false)
	ok("%s: bis zum Ziel gelaufen, %d s bei 8 m/s, höchstens %.0f m neben dem Weg %s" % [id, int(ts), weit, grund], grund == "" and weit < 15.0)
	ok("%s: gemerkt als geschafft" % id, id in t.fertig)
	var fehlt := []
	for h in Touren.tour(id)[3]:
		if str(h[1]) != "" and not main.entdecken.is_found(str(h[1])):
			fehlt.append(h[1])
	ok("%s: alle %d Funde im Entdeckungsbuch %s" % [id, Touren.funde(Touren.tour(id)), fehlt], fehlt.is_empty())
	t.beenden(false)


func _menue(p) -> void:
	var sa = p.sachen
	var t = p.touren
	main.ex_rucksack = {"pack": "50", "n": {"stirnlampe": 1, "kompass": 1, "taschenuhr": 1, "essen": 2, "wasser": 1}}
	sa.menu(true)
	await wait(0.2)
	var kn := func(nm: String): return sa._menu_box.find_child(nm, true, false)
	ok("Rucksack: Knopf «Tagestouren»", kn.call("touren") is Button and not kn.call("touren").disabled)
	sa.tu("touren")
	await wait(0.2)
	for e in Touren.TOUREN:
		var b = kn.call("tour_" + str(e[0]))
		ok("Seite: Tour %s (%s)" % [e[0], b.text.replace("\n", " | ") if b != null else "-"], b is Button)
	ok("Seite hat × und ‹", kn.call("zu") is Button and kn.call("zurueck") is Button)
	# phone upright, phone across, iPad: the whole menu on the screen, the × reachable
	var gr0: Vector2i = root.size
	for gr in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(1024, 768)]:
		root.size = gr
		for pg in ["touren", ""]:
			sa.seite = pg
			sa._menu_bauen()
			await wait(0.3)
			var vs: Vector2 = root.get_visible_rect().size
			var r: Rect2 = sa._menu.get_global_rect()
			var x: Rect2 = kn.call("zu").get_global_rect()
			ok("%d × %d, Seite «%s»: Menü und × im Bild (%s)" % [int(vs.x), int(vs.y), pg, r], Rect2(Vector2.ZERO, vs).encloses(r) and r.encloses(x))
	root.size = gr0
	sa.menu(false)
	# with the controller (the browser controller of explore.gd = a controller without hardware)
	await _pad(p, "right")
	ok("Controller ✚ →: Rucksack offen", sa.menu_offen())
	for i in range(30):
		if sa._wahl == "touren":
			break
		await _pad(p, "down" if i % 9 != 8 else "right")
	ok("Controller: ✚ bis «Tagestouren»", sa._wahl == "touren")
	var lampe0: bool = sa.lampe_an()
	await _pad(p, "a")
	ok("Controller A: die Seite «Tagestouren»", sa.seite == "touren" and sa._wahl == "tour_see")
	await _pad(p, "down")
	ok("Controller ✚ ↓: nächste Tour (%s)" % sa._wahl, sa._wahl == "tour_kapelle")
	await _pad(p, "b")
	ok("Controller B: zurück zum Rucksack", sa.menu_offen() and sa.seite == "")
	await _pad(p, "a")
	await _pad(p, "a")
	ok("Controller A: Tour begonnen, Menü zu", t.aktiv == "see" and not sa.menu_offen())
	ok("… ohne Sprung, Ducken oder Lampe nebenbei", str(p.figur.zustand) == "boden" and p.haltung == "stehen" and sa.lampe_an() == lampe0)
	await _pad(p, "up")
	ok("Menü zu: ✚ ↑ ist wieder die Lampe", sa.lampe_an() != lampe0)
	sa.tu("touren")
	await wait(0.2)
	ok("laufende Tour: Knopf «Tour beenden»", kn.call("tour_ende") is Button)
	kn.call("tour_ende").pressed.emit()
	ok("Tour beendet, Menü zu, Kompass ohne Pfeil", t.aktiv == "" and not sa.menu_offen() and t.kompass_ziel() == null)
	# the own marked place stays
	sa.ort_merken()
	var z = sa.ziel
	t.starten("pass")
	ok("«Ort merken» bleibt neben der Tour", sa.ziel == z and t.kompass_ziel() is Vector3)
	t.beenden(false)
	var r0: Dictionary = main.ex_rucksack
	main.ex_rucksack = {"pack": "50", "n": {}}
	ok("ohne Kompass: keine Tour, mit Grund", not t.starten("see") and t.warum_nicht() != "")
	main.ex_rucksack = r0


func _pad(p, k: String) -> void:
	"""press and release one button of the browser controller"""
	var pm = main.padmap
	var ex = main.explore
	for an in [1.0, 0.0]:
		ex.rp_t = main.now()
		var bt := []
		bt.resize(18)
		bt.fill(0.0)
		bt[int(pm.WB[k])] = an
		ex.rp_bt = bt
		ex.rp_ax = [0.0, 0.0, 0.0, 0.0]
		for i in 3:
			ex.rp_t = main.now()
			await process_frame
	await wait(0.1)


func _szene() -> void:
	main.set_scene("bergtal")
	await wait(3.0)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_hour(11.0)
	await _szene()
	ok("vier Touren, jede mit Weg und 2 bis 3 Funden", Touren.TOUREN.size() == 4 and Touren.TOUREN.all(func(e): return Touren.WEGE.has(e[0]) and Touren.funde(e) in [2, 3]))
	var ed = main.entdecken
	for e in Touren.TOUREN:
		for h in e[3]:
			if str(h[1]) != "":
				var it: Dictionary = ed.items.get(str(h[1]), {})
				var v: Vector3 = _bt().V(ed._pos(it)) if not it.is_empty() else Vector3.INF
				ok("Fund %s steht im Entdeckungsbuch, %.0f m vom Halt" % [h[1], Vector2(v.x, v.z).distance_to(h[0])], Vector2(v.x, v.z).distance_to(h[0]) < 17.0)
		var zone := {}
		for q in Touren.WEGE[e[0]]:
			var wz: Dictionary = Bt.wrz_at(q.x, q.y)
			if not wz.is_empty() and str(wz["s"]) == "v":
				zone = wz
		ok("%s: durch keine verbindliche Wildruhezone %s" % [e[0], zone], zone.is_empty())
	for id in Touren.WEGE:
		var f := _rechnen(id)
		ok("Sommer, %s: %d m begehbar %s" % [id, int(Touren.laenge(Touren.WEGE[id])), f.slice(0, 4)], f.is_empty())
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(1.0)
	var p = main.explore.person
	ok("Frei erkunden im Bergtal, Touren möglich", main.explore.person_on() and p.touren.warum_nicht() == "")
	ok("ohne Tour: kein Pfeil, keine Zeile", p.touren.kompass_ziel() == null and p.touren.zeile() == "")
	if "menue" in teile:
		await _menue(p)
	main.ex_schnell = true
	p.set_tempo(8.0)
	for id in Touren.WEGE:
		if not id in teile:
			continue                                          # (steht im anderen Teil)
		if OS.get_environment("TOUREN") == "" or id in OS.get_environment("TOUREN").split(","):   # (by hand: only these)
			await _laufen(p, id)
	main.ex_schnell = false
	if not "menue" in teile:                                   # the rest is in the first part
		_schluss()
		return
	# ---- winter and the saving level: other trees, stones and snow ----
	main.bt_season = "winter"
	await _szene()
	for id in Touren.WEGE:
		var f := _rechnen(id)
		ok("Winter, %s begehbar %s" % [id, f.slice(0, 4)], f.is_empty())
	main.bt_season = "sommer"
	main.quality = "simple"
	await _szene()
	for id in Touren.WEGE:
		var f := _rechnen(id)
		ok("Sparstufe, %s begehbar %s" % [id, f.slice(0, 4)], f.is_empty())
	main.set_scene("camping")
	await wait(2.0)
	ok("andere Welt: keine Tagestouren, mit Grund", p.touren.warum_nicht() != "" and p.touren.aktiv == "")
	_schluss()


func _schluss() -> void:
	if errs.is_empty():
		print("Erkunden-Touren-Test OK (%d)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Erkunden-Touren-Test: ", e)
	quit(0 if errs.is_empty() else 1)
