extends SceneTree
## Landschaft der Kapitel 1 und 3 (tal_optik.gd) ist NUR das Bild und nur der Blick des Spielers, ohne Bild geprüft:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/tal_optik_test.gd" -- --no-update --no-tour
## Mit und ohne Stil gleich: Bodenhöhe an 200 Punkten, Decks, Hindernisse, Aktionen, main.env. Kein Büschel in Hütte, auf Wegen und
## Funden. Sonne: am Morgen von Kapitel 1 und am Tag von Kapitel 3 frei, Boden trocken; Regen, Abend und Nacht wie bisher (Datum, Licht).
## Nach dem Ende: Datum, Nässe, Gras-Dichte und Licht wie vorher. Bei «einfach» kein neuer Stil.
## Ende: «Tal-Optik-Test OK» oder «SCRIPT ERROR: Tal-Optik-Test: …».

const Optik = preload("res://scripts/schlucht_optik.gd")
var errs: Array = []
var m = null


func _init() -> void:
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await create_timer(0.1, true, false, true).timeout
		t += 0.1
	return cond.call()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _start(n: int, szene := "") -> bool:
	c({"do": "start", "kapitel": n, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false, "szene": szene})
	var da: bool = await _bis(func(): return m.kit != null and m.kit.running and m.kit.kapitel == n and m.kit.phase in ["film", "spiel"], 150.0)
	pruef(da, "Kapitel %d gestartet" % n)
	return da


func _szene(id: String, stunde := 0.0) -> void:
	c({"do": "szene", "value": id})
	for i in range(12):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await process_frame
	if stunde > 0.0:
		m.set_hour(stunde)
	m._update_sky()
	await _warte(2.6)


func _stand() -> Dictionary:
	var par = m.kit.par
	var h := []
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var mitte: Vector2 = par.ax0
	for i in range(200):
		var t := mitte + Vector2(rng.randf_range(-60, 60), rng.randf_range(-60, 60))
		var w: Vector3 = par.W(Vector3(t.x, 0, t.y))
		h.append([snappedf(par._H(t.x, t.y), 0.0001), snappedf(float(m.ground_y(w.x, w.z)), 0.0001)])
	var tops := {}
	for id in par.dinge:
		tops[id] = par.dinge[id]["top"]
	return {"höhen": h, "decks": par._decks.duplicate(true), "hindernisse": m.obstacles.size(), "aktionen": par.aktionen.size(), "oberkanten": tops}


func _umgebung() -> Array:
	return [m.env.ambient_light_energy, m.env.ambient_light_color, m.env.fog_density, m.env.fog_light_color, m.env.tonemap_exposure, m.env.fog_sky_affect, m.sun.light_energy, m.sun.light_color]


func _gemeinsam(n: int) -> void:
	var k = m.kit
	var land = k.land
	pruef(land != null and land.wiese != null, "Kapitel %d: neuer Stil an" % n)
	if land == null or land.wiese == null:
		print("     Gründe: lite ", k.par.lite, " Lite-Merkmal ", Engine.has_meta("lite"), " Qualität ", m.quality, " Fotos ", m.foto_tex, " Stil ", OS.get_environment("MW_STIL"), " möglich ", Optik.moeglich(m))
		return
	pruef(m.view_cam.environment != null and m.view_cam.environment == land._umg, "Kapitel %d: eigenes Licht nur für den Blick des Spielers" % n)
	var licht_an := _umgebung()
	for f in land.wiese.felder.values():                     # all anew and written down (without a graphics card a MultiMesh gives no places back)
		for vi in f:
			vi.queue_free()
	land.wiese.felder.clear()
	land.wiese.merk = []
	land.wiese.alles_jetzt()
	pruef(land.wiese.n_gras > 2000, "Kapitel %d: %d Büschel, %d Blumen" % [n, land.wiese.n_gras, land.wiese.n_blumen])
	var falsch := 0
	var in_huette := 0
	var orte: Array = land.wiese.merk
	land.wiese.merk = null
	var weite := 0.0
	for p in orte:
		weite = maxf(weite, (p as Vector2).distance_to(orte[0]))
		if n == 1:
			var sq: Vector2 = k.par.sq(p)
			in_huette += 1 if absf(sq.x) < 3.75 and absf(sq.y) < 4.5 else 0
		for e in land._frei:
			if Geometry2D.get_closest_point_to_segment(p, e[0], e[1]).distance_to(p) < float(e[2]) - 0.01:
				falsch += 1
				break
	pruef(orte.size() > 2000 and weite > 20.0, "Kapitel %d: %d Orte geprüft, bis %.0f m auseinander" % [n, orte.size(), weite])
	pruef(falsch == 0 and in_huette == 0, "Kapitel %d: kein Büschel auf Weg, Fund, Hindernis (%d) oder in der Hütte (%d)" % [n, falsch, in_huette])
	var neu := _stand()
	var unsere: Array = land._mats.duplicate()
	land.abbauen()
	await process_frame
	await process_frame
	pruef(m.view_cam.environment == null, "Kapitel %d: nach dem Abbauen das gemeinsame Licht" % n)
	var alt := _stand()
	for was in neu:
		pruef(neu[was] == alt[was], "Kapitel %d: %s mit und ohne Stil gleich" % [n, was])
	var licht_aus := _umgebung()
	var gleich := true
	for i in range(licht_an.size()):
		gleich = gleich and (licht_an[i].is_equal_approx(licht_aus[i]) if licht_an[i] is Color else absf(licht_an[i] - licht_aus[i]) < 0.03)
	pruef(gleich, "Kapitel %d: Licht der MoveEye-Kameras (main.env, Sonne) mit und ohne Stil gleich" % n)
	pruef(unsere.filter(func(x): return m.ground_mats.has(x)).is_empty() and land.get_child_count() == 0, "Kapitel %d: abgebaut, nichts liegen geblieben" % n)
	var nah = k.bt.tal.get_node_or_null("boden_nah")
	pruef(nah != null and float(nah._dichte) > 1.0, "Kapitel %d: das Gras von «Frei erkunden» hat seine Dichte wieder" % n)
	land.aufbauen()
	m.quality = "simple"
	pruef(not Optik.moeglich(m), "Kapitel %d: bei «einfach» kein neuer Stil" % n)
	m.quality = "medium"


func _sonnenzeiten(was: String) -> void:
	"""from when to when the sun stands over the mountains on that day (for the hours of the scenes)"""
	var h0: float = m.hour()
	var frei := []
	for i in range(32, 80):
		m.set_hour(i * 0.25)
		m._sun_cache = [-1.0, Vector2.ZERO]
		if m.sun_behind_hills() < 0.01 and m.sun_pos().x > 0.0:
			frei.append(i * 0.25)
	print("     Sonne frei ", was, ": ", frei)
	m.set_hour(h0)


func _sonne(was: String) -> void:
	_sonnenzeiten(was)
	print("     Sonne %.1f° hoch, Richtung %.0f°, hinter dem Berg %.2f, Stunde %.1f" % [m.sun_pos().x, m.sun_pos().y, m.sun_behind_hills(), m.hour()])
	pruef(m.weather == "clear" and m.sun_behind_hills() < 0.01 and m.sun.light_energy > 0.5, was + ": die Sonne scheint")
	pruef(m.colors.wetness == 0.0 and m.colors.puddle == 0.0, was + ": der Boden ist trocken")


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _bis(func(): return m.scenes != null and m.kit != null or m.get_child_count() > 20, 30.0)
	for i in range(10):
		await process_frame
	m.auto_perf = false
	m.set_grafik_mode("normal")                                 # (without a graphics card it starts in Lite: no style there)
	m._set_quality("medium")
	m.colors.wetness = 0.37                                     # (something to give back)
	var datum0: Dictionary = m.story_datum.duplicate()
	if await _start(1):
		await _warte(1.5)
		m._update_sky()
		pruef(m.weather == "rain" and m.colors.wetness > 0.9, "Kapitel 1: Ankunft im Regen, nass")
		pruef(m.view_cam.environment == null, "Kapitel 1: im Regen das bisherige Licht")
		await _szene("s06_moveeye", 19.6)
		pruef(m.kit.story_datum()["month"] == 11 and m.sun_pos().x < -10.0 and m.view_cam.environment == null, "Kapitel 1: der Abend (19:36) ist dunkel wie bisher (Sonne %.1f°)" % m.sun_pos().x)
		await _szene("s08_holzstapel", 20.3)
		pruef(m.kit.story_datum()["month"] == 11 and m.sun_pos().x < -10.0 and m.view_cam.environment == null, "Kapitel 1: die Nacht (20:18) wie bisher")
		m.kit.stop()
		await _bis(func(): return not m.kit.running, 20.0)
		pruef(m.story_datum == datum0, "nach dem Ende wieder das echte Datum")
		pruef(absf(m.colors.wetness - 0.37) < 0.05, "nach dem Ende die Nässe von vorher (%.2f)" % m.colors.wetness)
	if await _start(1, "s10_morgen"):                            # «Weiterspielen» at the morning
		await _szene("s10_morgen", 10.0)
		_sonne("Kapitel 1, Morgen")
		await _gemeinsam(1)
		c({"do": "setzen", "tal": [51.0, 3.0], "blick": 0.0})
		await _warte(2.6)
		pruef(m.view_cam.environment == null, "Kapitel 1: in der Stube das bisherige Licht")
		m.kit.stop()
		await _bis(func(): return not m.kit.running, 20.0)
		pruef(m.view_cam.environment == null, "Kapitel 1: nach dem Ende das gemeinsame Licht")
	if await _start(3):
		for s in [["s02_duft", 0.0], ["s07_kiste", 0.0]]:
			await _szene(s[0], s[1])
			_sonne("Kapitel 3, " + s[0])
		await _gemeinsam(3)
		await _szene("s11_feuer", 19.7)
		pruef(m.kit.story_datum()["month"] == 11 and m.sun_pos().x < -10.0 and m.view_cam.environment == null, "Kapitel 3: der Feuerabend (19:42) ist dunkel wie bisher")
		m.kit.stop()
		await _bis(func(): return not m.kit.running, 20.0)
	if errs.is_empty():
		print("Tal-Optik-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Tal-Optik-Test: ", e)
		quit(1)
