extends SceneTree
## Fahrzeuge (Nr. haeuser-3, Punkt 4): prüft auto_einbau.gd, auto_fahrend.gd und auto_lager.gd im echten Simulator, ohne Bild:
##   cd simulator3d && HOME=<leer> <godot> --headless --path . -s "$PWD/../werkzeuge/auto_einbau_test.gd" -- --no-update --no-inhalte
## Baut zuerst mit MW_AUTOS=alt (alles wie früher) und ruft dann die Einbaustellen selbst auf: so steht vorher und nachher nebeneinander.
## Dazu die echten Aufrufe in scenes.gd, bib_objekte.gd, actor.gd und fahrzeuge.gd, und drei Welten alt / neu: Wärmebild, Hindernisse, Zufall.
## Geprüft: Hindernisse, Wärmebild und Zufall unberührt · Türen, Lampen, Räder · Kombi und Mofa fest · Testlauf alt und zurück · Stufen nach
## Abstand · leichte Fassung · MW_AUTOS=alt · Schnee · Aufräumen.

const Einbau = preload("res://scripts/auto_einbau.gd")
const Lager = preload("res://scripts/auto_lager.gd")
const Bib = preload("res://scripts/bib_objekte.gd")
const Quality = preload("res://scripts/quality.gd")
const Actor = preload("res://scripts/actor.gd")
var main
var fehler := 0


func ok(was: String, gut: bool) -> void:
	print("  ok   " if gut else "  FEHLER ", was)
	if not gut:
		fehler += 1


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bilder(n: int) -> void:
	for i in range(n):
		await process_frame


func _waerme(n: Node) -> Array:
	"""alles auf Ebene 2 unter n: Netz, Lage, Material"""
	var out := []
	for c in n.find_children("*", "MeshInstance3D", true, false):
		if c.layers == 2:
			out.append([c.mesh, c.global_transform, c.material_override, c.visible])
	return out


func _sichtbar(n: Node) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false).filter(func(c): return c.layers == 1 and c.is_visible_in_tree() and c.mesh != null)


func _run() -> void:
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("nice")
	await _bilder(10)
	main.set_scene("camping")
	await _bilder(30)
	ok("eingeschaltet", Einbau.an(main) and not Einbau.leicht(main) and not Einbau.soll_alt(main))
	await _parkiert()
	await _bibliothek()
	await _fahrend()
	await _eingebaut()
	await _leicht()
	await _welten()
	var wurzel: Node = main.scenes.root
	main.set_scene("camping")
	await _bilder(20)
	ok("Szenenwechsel räumt auf", not is_instance_valid(wurzel) or wurzel.get_node_or_null("fahrzeuge_neu") == null)
	Lager.ende()
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


func _parkiert() -> void:
	var sc = main.scenes
	var n0: int = main.obstacles.size()
	OS.set_environment("MW_AUTOS", "alt")
	sc.static_car(Vector3(6, 0, -9), 0.5, Color(0.6, 0.1, 0.1))
	OS.set_environment("MW_AUTOS", "")
	var c: Node3D = null
	for x in sc.root.get_children():
		if x is Node3D and x.position.is_equal_approx(Vector3(6, 0, -9)):
			c = x
	var vor := _waerme(c)
	var hind: int = main.obstacles.size()
	seed(3)
	var z := randi()
	var st: int = sc.rng.state
	seed(3)
	Einbau.parkiert(sc, c, Color(0.6, 0.1, 0.1))
	ok("parkiert: Zufall unberührt", randi() == z and sc.rng.state == st)
	ok("parkiert: Hindernisse gleich (%d neu durch static_car)" % (hind - n0), main.obstacles.size() == hind)
	ok("parkiert: Wärmebild gleich (%d Teile)" % vor.size(), vor.size() >= 10 and _waerme(c) == vor)
	var v = sc.root.get_node("fahrzeuge_neu")
	var e: Dictionary = v.wagen.filter(func(x: Dictionary) -> bool: return x["node"].get_parent() == c)[0]
	ok("parkiert: Kisten weg, neues Auto da (%s)" % e["form"], e["alte"].size() >= 10 and not e["alte"][0].visible and e["blech"].mesh != null)
	ok("parkiert: Kennzeichen und Rückstrahler bleiben", c.get_children().filter(func(x): return x is MeshInstance3D and x.mesh is QuadMesh and x.visible).size() == 4)
	Einbau.parkiert(sc, c, Color.RED)
	ok("parkiert: zweiter Aufruf tut nichts", v.wagen.filter(func(x: Dictionary) -> bool: return x["node"].get_parent() == c).size() == 1)
	# Stufen nach Abstand
	v.stand(true)
	ok("parkiert: nah oder mittel in %.0f m (Stufe %d)" % [c.global_position.length(), e["stufe"]], int(e["stufe"]) >= 1)
	var ort := c.position
	c.position = Vector3(200, 0, 0)
	v.stand(true)
	ok("parkiert: weit weg leicht, ohne Scheiben-Netz", int(e["stufe"]) == 0 and e["glas"].mesh == null)
	c.position = ort
	# im Hintergrund bauen
	Lager.ende()
	for k: String in Lager.netze.keys():
		if not k.ends_with("#0"):
			Lager.netze.erase(k)
	v.stand()
	ok("Faden: bis dahin die leichte Fassung", int(e["stufe"]) == 0)
	var t0 := Time.get_ticks_msec()
	while int(e["stufe"]) == 0 and Time.get_ticks_msec() - t0 < 15000:
		await process_frame
	ok("Faden: fertig nach %d ms" % (Time.get_ticks_msec() - t0), int(e["stufe"]) >= 1)
	# zweite Farbe: kein neues Netz
	sc.static_car(ort + Vector3(0.0, 0, -6.0), 0.5, Color(0.2, 0.35, 0.6))
	var anz := Lager.gebaut
	v._dazu(sc.root, Transform3D(Basis(), Vector3(20, 0, 20)), e["form"], Color(0.9, 0.8, 0.1))
	ok("zweite Farbe ohne neues Netz", Lager.gebaut == anz)
	# Testlauf
	main.testrun.running = true
	v.stand()
	ok("Testlauf: alte Kisten", e["alte"][0].visible and not e["node"].visible)
	main.testrun.running = false
	v.stand()
	ok("nach dem Testlauf: neu", not e["alte"][0].visible and e["node"].visible)
	# Schnee wie schnee_dinge.gd
	var d = load("res://scripts/schnee_dinge.gd").new()
	d.main = main
	var davor = main.schnee.dinge
	main.schnee.dinge = d
	d.stellen(1.0, Vector3(0, 2, 0))
	v.stand()
	ok("Schnee liegt auf dem Blech, nicht auf den Scheiben", e["schnee"].visible and e["schnee"].mesh != null and e["schnee"].layers & 1 == 0 and e["blech"].material_overlay == null and e["glas"].material_overlay == null)
	d.weg()
	v.stand()
	ok("Schnee weg", not e["schnee"].visible)
	main.schnee.dinge = davor
	d.queue_free()


func _bibliothek() -> void:
	var w := Node3D.new()
	main.scene_parent.add_child(w)
	var b = Bib.new(main, main.scenes, w)
	var i := 0
	for e in [["car", {"style": "sedan", "col": "a01818"}], ["car", {"style": "hatch"}], ["car", {"style": "suv"}], ["car", {"style": "van"}], ["tractor", {}], ["motorhome", {"len": 6.8}], ["motorhome", {"len": 7.2, "style": "integrated"}]]:
		var p := Vector3(-20.0 + 8.0 * i, 0, 40)
		i += 1
		var d: Dictionary = b.make(e[0], e[1])
		var ob: Array = d["ob"][0]
		if w.get_node_or_null("fahrzeuge_neu") == null or w.get_node("fahrzeuge_neu").wagen.size() < i:
			Einbau.stelle(b, e[0], e[1], Transform3D(Basis(), p))
		var x: Dictionary = w.get_node("fahrzeuge_neu").wagen[i - 1]
		var box: AABB = (x["node"].transform * x["blech"].mesh.get_aabb())
		var soll := Rect2(p.x + ob[1] - ob[3] / 2.0, p.z + ob[2] - ob[4] / 2.0, ob[3], ob[4]).grow(0.13)
		ok("Bibliothek %s: %.2f × %.2f × %.2f m im Hindernis %.1f × %.1f × %.1f" % [x["form"], box.size.x, box.size.y, box.size.z, ob[3], ob[4], ob[5]],
				soll.encloses(Rect2(box.position.x, box.position.z, box.size.x, box.size.z)) and absf(box.end.y - _hoch(d)) < 0.17)
	ok("Fenster des Wohnmobils bleiben, Kisten nicht", not Einbau.weg(b.make("motorhome", {})["p"][5]) and Einbau.weg(b.make("motorhome", {})["p"][0]))
	ok("Imbisswagen bleibt", not Einbau.hat("food_truck"))
	var v = w.get_node("fahrzeuge_neu")
	main.testrun.running = true
	v.stand()
	ok("Bibliothek, Testlauf: Kisten da (%d Netze)" % v.wagen[0]["alte"].size(), v.wagen[0]["alte"].size() >= 2 and v.wagen[0]["alte"][0].visible and not v.wagen[0]["node"].visible)
	main.testrun.running = false
	v.stand()
	ok("danach wieder weg", not v.wagen[0]["alte"][0].visible and v.wagen[0]["node"].visible)
	var f := {}
	for k in range(60):
		f[Einbau.form_bib("car", {"style": "sedan"}, Vector3(k * 2.7, 0, 5))] = true
	ok("ein Teil der Autos ist ein Kombi", f.size() == 2)
	w.queue_free()
	await process_frame


func _hoch(d: Dictionary) -> float:
	"""Oberkante der alten Kisten (ohne den dünnen Auspuff des Traktors)"""
	var h := 0.0
	for p: Array in d["p"]:
		if str(p[0]) == "b":
			h = maxf(h, float(p[5]) + float(p[2]) / 2.0)
	return h


func _bauen(art: String, farbe = null) -> Node3D:
	"""ein Besucher-Fahrzeug, wenn gewünscht in dieser Farbe"""
	var v = null
	for z in range(200):
		seed(z)
		OS.set_environment("MW_AUTOS", "alt")
		v = main.spawn(art, Vector3(-30, 0, 30), Vector3(60, 0, 30))
		OS.set_environment("MW_AUTOS", "")
		if farbe == null or Einbau.lack(v.body_root).is_equal_approx(farbe):
			return v
		v.queue_free()
	return v


func _fahrend() -> void:
	var fz = main.fahrzeuge
	for e in [["car", Color(0.1, 0.25, 0.55), "f_auto", 4, 2], ["car", Color(0.25, 0.35, 0.25), "f_kombi", 4, 2], ["van", null, "f_van", 4, 2], ["camper", null, "f_camper", 4, 2], ["tractor", null, "f_traktor", 4, 0],
			["moto", Color(0.8, 0.1, 0.1), "f_toeff", 2, 0], ["moto", Color(0.9, 0.55, 0.1), "f_mofa", 2, 0]]:
		var a = _bauen(e[0], e[1])
		var vor := _waerme(a)
		Einbau.fahrend(a)
		var s = fz._st(a)
		Einbau.anbauten(s)
		var n = a.body_root.get_node("auto_neu")
		var warm_gleich: bool = _waerme(a) == vor
		var t0 := Time.get_ticks_msec()                               # rechnet der Faden gerade, stehen bis dahin die alten Kisten da
		ok("%s: bis das neue Bild fertig ist, steht das alte da" % e[2], n.stufe >= 0 or (n.alte[0].visible and not n.visible))
		while n.stufe < 0 and Time.get_ticks_msec() - t0 < 15000:
			await process_frame
		ok("%s: Form, Wärmebild gleich (%d Teile)" % [e[2], vor.size()], n.form == e[2] and warm_gleich)
		ok("%s: %d Räder, %d Türen" % [e[2], n._raeder.size(), s["doors"].size()], n._raeder.size() == e[3] and s["doors"].size() == e[4])
		var alte_da: int = _sichtbar(a).filter(func(c): return c in n.alte).size()
		ok("%s: keine alte Kiste zu sehen (%d verborgen)" % [e[2], n.alte.size()], alte_da == 0 and n.alte.size() > 8)
		ok("%s: Lampen an den Materialien von fahrzeuge.gd" % e[2], n.teile["licht"].material_override == s["heads"][0] and n.teile["schluss"].material_override == s["tails"][0]
				and n.teile["blink_l"].material_override != n.teile["blink_r"].material_override and n.teile["licht"].mesh != null and n.teile["schluss"].mesh != null and n.teile["blink_r"].mesh != null)
		for d: Dictionary in s["doors"]:                              # Tür auf: das Blatt geht mit
			var t: MeshInstance3D = n.teile["tuer_l" if int(d["side"]) < 0 else "tuer_r"]
			var zu: Vector3 = t.global_transform * t.mesh.get_aabb().get_center()
			d["n"].rotation.y = float(d["side"]) * 1.15
			var auf: Vector3 = t.global_transform * t.mesh.get_aabb().get_center()
			d["n"].rotation.y = 0.0
			var q: Vector3 = a.body_root.global_transform.affine_inverse() * auf - a.body_root.global_transform.affine_inverse() * zu
			ok("%s: Tür %d öffnet nach aussen (%.2f m)" % [e[2], d["side"], q.x], q.x * float(d["side"]) > 0.2)
		if e[2] == "f_mofa":
			ok("Mofa fährt 30 km/h", absf(a.speed * 3.6 - 30.0) < 0.1)
		elif e[2] == "f_toeff":
			ok("Töff fährt wie bisher (%.0f km/h)" % (a.speed * 3.6), a.speed * 3.6 > 45.0)
		# Räder: 1 m fahren, der Auflagepunkt steht still
		a.set_process(false)
		n.set_process(false)
		n._bekannt = false
		n._rollen(0.02)
		var r: Array = n._raeder[0]
		var b0: Basis = r[0].transform.basis
		a.global_position += -a.global_transform.basis.z * 0.1
		n._rollen(0.02)
		var dreh: Basis = r[0].transform.basis * b0.inverse()
		var unten: Vector3 = dreh * Vector3(0, -float(r[1]), 0)
		ok("%s: Rad rollt (%.3f m)" % [e[2], unten.z], absf(unten.z - 0.1) < 0.01)                       # unten bleibt zurück: +z
		main.testrun.running = true
		n._t = 0.0
		n._process(0.01)
		var zeigt: bool = n.alte[0].visible and not n.visible
		main.testrun.running = false
		n._t = 0.0
		n._process(0.01)
		ok("%s: Testlauf alt, danach neu" % e[2], zeigt and not n.alte[0].visible and n.visible)
		a.queue_free()
		await process_frame


func _eingebaut() -> void:
	"""die sechs Einbaustellen wirken, und mit MW_AUTOS=alt wirken sie nicht"""
	var warm := []
	for alt: bool in [true, false]:
		OS.set_environment("MW_AUTOS", "alt" if alt else "")
		var wer := "alt" if alt else "neu"
		main.scenes.static_car(Vector3(30 if alt else 38, 0, 30), 0.0, Color(0.2, 0.3, 0.5))
		var c: Node3D = null
		for x in main.scenes.root.get_children():
			if x is Node3D and x.position.is_equal_approx(Vector3(30 if alt else 38, 0, 30)):
				c = x
		ok("static_car %s" % wer, (c.get_node_or_null("auto_neu") == null) == alt)
		var a = main.spawn("van", Vector3(-30, 0, 30), Vector3(60, 0, 30))
		var s = main.fahrzeuge._st(a)
		ok("spawn %s: Türen von fahrzeuge.gd tragen das %s Blatt" % [wer, wer], (a.body_root.get_node_or_null("auto_neu") == null) == alt
				and (s["doors"][0]["n"] as Node).get_children().any(func(x: Node) -> bool: return str(x.name).begins_with("tuer_")) != alt)
		a.queue_free()
		var w := Node3D.new()
		main.scene_parent.add_child(w)
		var b = Bib.new(main, main.scenes, w)
		b.add("car", Vector3(0, 0, 60), 0.0, {"col": "a01818"})
		b.add("food_truck", Vector3(10, 0, 60), 0.0, {})
		var k: Node3D = b._node_thing(b.make("car", {}), Transform3D.IDENTITY, "car")
		var i := 0
		for e in [["car", {"style": "suv"}], ["car", {"style": "van"}], ["car", {"style": "hatch"}], ["tractor", {}], ["motorhome", {"len": 6.8}], ["motorhome", {"len": 7.2, "style": "integrated"}]]:
			b.add(e[0], Vector3(20.0 + 9.0 * i, 0, 60), 0.3 * i, e[1])
			i += 1
		b.finish()
		var ecken := []
		for g in w.find_children("*", "MeshInstance3D", true, false):
			if g.layers == 2:
				for v: Vector3 in g.global_transform * (g.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
					ecken.append("%s %d" % [v.snapped(Vector3.ONE * 0.001), (g.material_override as Material).get_instance_id()])
		ecken.sort()
		warm.append(ecken)
		ok("Bibliothek %s" % wer, (w.get_node_or_null("fahrzeuge_neu") == null) == alt and (k.get_node_or_null("auto_neu") == null) == alt)
		w.queue_free()
		await process_frame
	ok("Bibliothek: Wärmebild Ecke für Ecke und Temperatur gleich (%d)" % warm[0].size(), warm[0].size() > 1000 and warm[0] == warm[1])


func _abdruck() -> Dictionary:
	"""Wärmebild (jede Ecke aller Netze auf Ebene 2, gleich in welchem Netz sie steckt), Hindernisse und der Zufall der Szene"""
	var ecken := {}
	var zahl := 0
	for c in main.scene_parent.find_children("*", "MeshInstance3D", true, false):
		if c.layers != 2 or c.mesh == null or not c.is_visible_in_tree():
			continue
		var t: Transform3D = c.global_transform
		for i in range(c.mesh.get_surface_count()):
			for v: Vector3 in t * (c.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				var k := Vector3i((v * 50.0).round())
				ecken[k] = int(ecken.get(k, 0)) + 1
				zahl += 1
	var o := []
	for x in main.obstacles:
		o.append("%s %s %s" % [x.get("c"), x.get("h"), x.get("ht")])
	return {"ecken": ecken, "Zahl der Ecken im Wärmebild": zahl, "Hindernisse": o, "Zufall": main.scenes.rng.state}


func _nahe(ecken: Dictionary, orte: Array) -> Dictionary:
	var felder := {}
	for o: Vector3 in orte:
		for x in range(-4, 5):
			for z in range(-4, 5):
				if x * x + z * z <= 16:
					felder[Vector2i(floori(o.x) + x, floori(o.z) + z)] = o.y
	var out := {}
	for k: Vector3i in ecken:
		var f := Vector2i(floori(k.x / 50.0), floori(k.z / 50.0))
		if felder.has(f) and absf(k.y / 50.0 - float(felder[f]) - 1.5) < 2.0:
			out[k] = ecken[k]
	return out


func _anders(a: Dictionary, b: Dictionary) -> int:
	var n := 0
	for k in b:
		n += maxi(0, int(b[k]) - int(a.get(k, 0)))
	return n


func _welten() -> void:
	var orte := []
	for welt in ["parkplatz", "hofladen", "bergdorf"]:
		var d := []
		for alt: bool in [true, true, false]:                         # zweimal alt: so viel schwankt von selbst
			OS.set_environment("MW_AUTOS", "alt" if alt else "")
			seed(11)
			main.set_scene(welt)
			await _bilder(25)
			d.append(_abdruck())
			if not alt:
				var n := 0
				orte = []
				for v in main.scene_parent.find_children("fahrzeuge_neu", "", true, false):
					n += v.wagen.size()
					for e: Dictionary in v.wagen:
						orte.append((e["node"] as Node3D).global_position)
				ok("%s: %d neue Wagen" % [welt, n], n > 0)
		# rund um jeden Wagen (4 m, bis 3,5 m hoch) muss jede Ecke gleich sein; anderswo bewegen sich Tiere, Wolken und Fahnen von selbst
		var e1 := _nahe(d[1]["ecken"], orte)
		var e2 := _nahe(d[2]["ecken"], orte)
		if _nahe(d[0]["ecken"], orte) == e1:
			ok("%s: Wärmebild rund um %d Wagen gleich (%d Ecken, anders: %d)" % [welt, orte.size(), e1.size(), _anders(e1, e2) + _anders(e2, e1)], e1.size() > orte.size() * 50 and e1 == e2)
		else:
			print("       %s liegt schon zweimal alt nicht gleich da (Gelände): dort zählen die Zahl der Ecken und der Vergleich in _eingebaut()" % welt)
		for a: Dictionary in d:
			a.erase("ecken")
		for k: String in d[0]:
			print("       alt ", str(d[0][k]).left(60), " · alt ", str(d[1][k]).left(60), " · neu ", str(d[2][k]).left(60))
			ok("%s: %s gleich" % [welt, k], d[1][k] == d[2][k])


func _leicht() -> void:
	var v = main.scenes.root.get_node("fahrzeuge_neu")
	Quality.set_lite(true)
	v.stand(true)
	ok("leichte Fassung: alles Stufe 0", v.wagen.all(func(e: Dictionary) -> bool: return int(e["stufe"]) == 0) and Einbau.stufe_fuer(main, Vector3.ZERO, 2) == 0)
	Quality.set_lite(false)
	OS.set_environment("MW_AUTOS", "alt")
	ok("MW_AUTOS=alt schaltet aus", not Einbau.an(main) and Einbau.soll_alt(main))
	OS.set_environment("MW_AUTOS", "")
	var fl = load("res://scripts/flora.gd")
	fl.modus = "alt"
	ok("--quality schaltet aus", not Einbau.an(main))
	fl.modus = ""
