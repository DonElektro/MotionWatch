extends SceneTree
## Test «Geheime Höhle mit Roboter-Labor im Bergtal» (Idee 48, Besitzer 20.12.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/hoehle_labor_test.gd" -- --no-update --no-tour
## Prüft (scripts/hoehle_labor.gd, hoehle_roboter.gd):
##   1. Der Ort: auf der Geländestufe unter dem Gipfelplateau (über 2100 m, flacher Vorplatz, nicht im Wasser), höchstens 30 m
##      von der Markierung des Besitzers; Gang und Halle ganz im Fels (Deckung); NIE auf der Karte / in der Suche / im
##      Kartenpaket (bergkarte.gd places() + secrets(), all_places, keine Erwähnung in bergkarte.gd / export.gd).
##   2. Nur im «Frei erkunden»: ohne Erkunden nichts gebaut; mit Erkunden als Figur in der Nähe: Felsriegel, Platte zu, Stein.
##   3. Die geschlossene Platte hält die Figur draussen; «Stein drücken» (Aktion «klettern» = E / □ der Belegung, nur direkt
##      beim Stein) öffnet sie (klappt hoch).
##   4. Die Figur geht hinein und bleibt im Eingang stehen; die Kamera fliegt zum Roboter in der Halle (Auswahl offen).
##   5. Alle Modelle der Liste des Roboter-Labors (roboter_labor.gd modell_liste() = MODELLE) sind wählbar und werden gebaut.
##   6. Losfahren: Physik an (120 Schritte/s), der Roboter fährt (Gang-KI); draussen im Tal steht er auf dem Boden (Höhenkarte
##      unter ihm) und fährt weiter.
##   7. Dieselbe Taste wie Figur ⇄ Maggie (Aktion «wechsel», H) = zurück zur Figur: der Roboter steht wieder im Labor
##      (Platz, eingefroren), Physik wie vorher, Maggie wird nicht gesteuert, die Figur geht wieder.
##   8. Figur geht hinaus: die Böden / Wände der Höhle sind wieder weg; Erkunden aus: nichts mehr da.
## Ende: «Höhle-Labor-Test OK» oder «SCRIPT ERROR: Höhle-Labor-Test: …» (Exit-Code 0 / 1).

const Bt = preload("res://scripts/bergtal.gd")
const BK = preload("res://scripts/bergkarte.gd")
const RL = preload("res://scripts/roboter_labor.gd")
const HL = preload("res://scripts/hoehle_labor.gd")

var main
var errs := []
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
	await create_timer(s, true, false, true).timeout


func _bis(f: Callable, max_s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while not bool(f.call()):
		if Time.get_ticks_msec() - t0 > int(max_s * 1000.0):
			return false
		await process_frame
	return true


func _ende() -> void:
	if errs.is_empty():
		print("Höhle-Labor-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Höhle-Labor-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _ort() -> void:
	"""1. the place - without a scene"""
	Bt.generate()
	var y := HL.boden_y()
	print("  Eingang (Tal-Meter): ", HL.EINGANG, " Boden ", snappedf(Bt.ALT0 + y, 0.1), " m ü. M., Markierung ", HL.MARKE)
	ok("Eingang über 2100 m ü. M. (%.0f)" % (Bt.ALT0 + y), Bt.ALT0 + y > 2100.0)
	ok("höchstens 30 m von der Markierung des Besitzers (%.1f m)" % HL.EINGANG.distance_to(HL.MARKE), HL.EINGANG.distance_to(HL.MARKE) <= 30.0)
	var steil := 0.0
	for a in [-2.0, -5.0, -8.0]:
		var v := HL.tal_xz(a, 0.0)
		steil = maxf(steil, Bt.slope_deg(v.x, v.y, 2.0))
	ok("Vorplatz nicht im Steilhang (%.0f°)" % steil, steil < 26.0)
	var wasser := false
	for lk in Bt.LAKES:
		if Bt._ell(HL.EINGANG, lk) < 1.6:
			wasser = true
	ok("nicht im Wasser", not wasser)
	var dk: Dictionary = HL.deckung()
	print("  Deckung über Gang / Halle: ", dk)
	ok("Gang und Halle ganz im Fels (Deckung %.2f m)" % float(dk["min"]), float(dk["min"]) > 0.2)
	# never on the map / in the search / in the package
	var nah := []
	for p in BK.places() + BK.secrets():
		if Vector2(float(p["x"]), float(p["z"])).distance_to(HL.EINGANG) < 120.0 or "labor" in str(p["name"]).to_lower():
			nah.append(p["name"])
	for p in Bt.all_places():
		if Vector2(float(p[1]), float(p[2])).distance_to(HL.EINGANG) < 120.0:
			nah.append(p[0])
	ok("nicht auf der Karte / in der Suche (keine Orte nah: %s)" % str(nah), nah.is_empty())
	var quellen := ["res://scripts/bergkarte.gd", "res://../werkzeuge/bergkarte/export.gd"]
	var erw := false
	for q in quellen:
		var pfad := ProjectSettings.globalize_path(q) if q.begins_with("res://scripts") else ProjectSettings.globalize_path("res://").path_join("../werkzeuge/bergkarte/export.gd")
		if FileAccess.file_exists(pfad):
			var t := FileAccess.get_file_as_string(pfad)
			if "hoehle_labor" in t or "Laboreingang" in t:
				erw = true
	ok("Kartenpaket (bergkarte.gd / export.gd) kennt die Höhle nicht", not erw)


func _run() -> void:
	_ort()
	main.set_scene("bergtal")
	ok("Bergtal geladen", await _bis(func(): return main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null, 90.0))
	await wait(1.5)
	var b = main.scenes.data.get("bergtal", null)
	var ex = main.explore
	var hl = ex.get_node_or_null("hoehle_labor")
	ok("Knoten hoehle_labor unter Erkunden", hl != null)
	if b == null or hl == null:
		_ende()
		return
	await wait(1.0)
	ok("ohne Erkunden: nichts gebaut", not bool(hl.info()["gebaut"]))
	# 2. Frei erkunden, near the place
	ex.frei_erkunden()
	await wait(0.5)
	var p = ex.person
	ok("Frei erkunden als Figur", ex.person_on())
	var y0 := HL.boden_y()
	var vor := HL.tal_xz(-6.0, 0.0)
	p.place(b.W(Vector3(vor.x, Bt.H(vor.x, vor.y), vor.y)))
	ok("nah: Felsriegel gebaut", await _bis(func(): return bool(hl.info()["gebaut"]), 10.0))
	ok("Platte zu, Figur draussen", float(hl.platte) == 0.0 and not hl.figur_drin)
	# heading into the hill
	var into: Vector3 = b.W(Vector3(HL.EINGANG.x + HL.RICHTUNG.x, y0, HL.EINGANG.y + HL.RICHTUNG.y)) - b.W(Vector3(HL.EINGANG.x, y0, HL.EINGANG.y))
	var hd := atan2(-into.x, -into.z)
	p.actor.heading = hd
	p.actor.rotation.y = hd
	# 3. the closed plate holds the figure out
	p.test_walk(Vector2(1, 0), 4.0, false)
	await _bis(func(): return not p.test_laeuft(), 12.0)
	var lp: Vector3 = hl.lokal(p.actor.global_position)
	print("  vor der geschlossenen Platte: ", lp)
	ok("geschlossene Platte: Figur kommt nicht hinein (a = %.2f)" % lp.x, lp.x < -0.1 and not hl.figur_drin)
	# the action key far from the stone does nothing to the plate
	p.tasten.aktion("klettern")
	await wait(0.3)
	ok("weit weg vom Stein: «Klettern» öffnet nichts", float(hl.platte_ziel) == 0.0)
	var st := HL.tal_xz(HL.STEIN.x - 1.0, HL.STEIN.y)
	p.place(b.W(Vector3(st.x, Bt.H(st.x, st.y), st.y)))
	await wait(0.4)
	ok("beim Stein: Knopf «Stein untersuchen» sichtbar", hl.am_stein() and hl._stein_btn != null and hl._stein_btn.visible)
	p.tasten.aktion("klettern")
	ok("Stein drücken: die Platte klappt hoch", await _bis(func(): return hl.platte_offen(), 8.0))
	ok("Platte oben (Drehung %.0f°)" % rad_to_deg(hl._pivot.rotation.z), absf(rad_to_deg(hl._pivot.rotation.z)) > 80.0)
	# 4. in: the figure stops in the entrance, the camera to the robot
	var ein := HL.tal_xz(-1.6, 0.0)
	p.place(b.W(Vector3(ein.x, Bt.H(ein.x, ein.y), ein.y)))
	p.actor.heading = hd
	p.actor.rotation.y = hd
	await wait(0.2)
	p.test_walk(Vector2(1, 0), 6.0, false)
	ok("Figur geht hinein: im Eingang angehalten", await _bis(func(): return str(hl.modus) != "", 12.0))
	ok("Figur in der Höhle (Böden der Höhle aktiv)", hl.figur_drin)
	var fp0: Vector3 = p.actor.global_position
	ok("Kamera beim Roboter (Auswahl offen)", await _bis(func(): return str(hl.modus) == "wahl", 10.0))
	await wait(1.0)
	var fl: Vector3 = hl.lokal(p.actor.global_position)
	print("  Figur steht bei a = %.2f (Eingang %.1f … %.1f)" % [fl.x, HL.AUSLOESER.x, HL.AUSLOESER.y])
	ok("Figur bleibt im Eingang stehen", p.actor.global_position.distance_to(fp0) < 0.25 and fl.x >= HL.AUSLOESER.x - 0.6 and fl.x <= HL.AUSLOESER.y + 0.6)
	var cam: Camera3D = main.view_cam
	var rc: Vector3 = hl.robo.model.com()
	print("  Kamera %.1f m vom Roboter, %.1f m von der Figur" % [cam.global_position.distance_to(rc), cam.global_position.distance_to(p.actor.global_position)])
	ok("Kamera beim Roboter (≤ 6 m)", cam.global_position.distance_to(rc) < 6.0)
	ok("Roboter steht in der Halle", HL.raum_bei(hl.lokal(rc).x, hl.lokal(rc).z) == "halle")
	ok("Auswahl-Fenster mit ×", hl._panel != null and hl._panel.visible and hl._panel.find_child("schliessen", true, false) != null)
	# 5. every model of the lab's list
	var liste: Array = RL.modell_liste()
	ok("Liste = MODELLE des Labors (%d)" % liste.size(), liste.size() >= RL.MODELLE.size() and liste.slice(0, RL.MODELLE.size()).map(func(e): return e[0]) == RL.MODELLE.map(func(e): return e[0]))
	var gebaut := []
	for e in liste:
		if not bool(e[2]):
			continue
		hl.control({"do": "wahl", "modell": str(e[0])})
		await wait(0.2)
		if hl.robo.gebaut() and str(hl.robo.variante) == str(e[0]) and hl._panel.find_child("m_" + str(e[0]), true, false) != null:
			gebaut.append(e[0])
	print("  gebaut: ", gebaut)
	ok("alle Modelle wählbar und gebaut (%d)" % gebaut.size(), gebaut.size() == liste.filter(func(e): return bool(e[2])).size() and gebaut.size() >= 7)
	hl.control({"do": "wahl", "modell": "8", "gang": "ki"})
	await wait(0.2)
	ok("Gangart KI gewählt", str(hl.gangart) == "ki")
	var t_vor := Engine.physics_ticks_per_second
	# 6. drive
	var start: Vector3 = hl.robo.model.com()
	hl.control({"do": "los"})
	ok("Losfahren: Physik an (120/s)", hl.robo.aktiv and Engine.physics_ticks_per_second == 120 and str(hl.modus) == "fahren")
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	await wait(6.0)
	var weg := Vector2(hl.robo.model.com().x - start.x, hl.robo.model.com().z - start.z).length()
	print("  in der Halle gefahren: %.2f m, %s" % [weg, hl.robo.info()])
	ok("Roboter fährt in der Halle (%.2f m)" % weg, weg > 0.15)
	ok("Roboter auf dem Boden der Höhle", absf(hl.lokal(hl.robo.model.com()).y) < 0.8)
	# out in the valley (put down on the forecourt, 9 m in front of the plate)
	var aus := HL.tal_xz(-9.0, 2.0)
	var aw: Vector3 = b.W(Vector3(aus.x, Bt.H(aus.x, aus.y), aus.y))
	hl.robo.model.root_xf = Transform3D(hl.robo.start_xf.basis, aw)
	hl.robo.model.place(true)
	await wait(0.5)
	var s2: Vector3 = hl.robo.model.com()
	await wait(6.0)
	var e2: Vector3 = hl.robo.model.com()
	var tv: Vector3 = b.V(e2)
	var gh := Bt.H(tv.x, tv.z)
	print("  draussen: %s, Boden %.2f, Schwerpunkt %.2f" % [hl.robo.info(), gh, tv.y])
	ok("draussen: der Boden trägt ihn (Schwerpunkt über dem Gelände)", tv.y > gh - 0.05 and tv.y < gh + 1.0)
	ok("draussen: nicht mehr «innen», Untergrund bekannt (%s)" % str(hl.robo.untergrund), not hl.robo.innen and str(hl.robo.untergrund) not in ["", "hoehle"])
	ok("draussen: fährt weiter (%.2f m)" % Vector2(e2.x - s2.x, e2.z - s2.z).length(), Vector2(e2.x - s2.x, e2.z - s2.z).length() > 0.15)
	# 7. back with the key of Figur ⇄ Maggie
	p.tasten.aktion("wechsel")
	await wait(0.4)
	ok("Taste «wechsel» (H): zurück zur Figur", str(hl.modus) == "")
	ok("Maggie wird nicht gesteuert", p.hund == null or not p.hund.steuert)
	ok("Roboter zurück im Labor (Platz)", Vector2(hl.robo.model.root_xf.origin.x - hl.robo.start_xf.origin.x, hl.robo.model.root_xf.origin.z - hl.robo.start_xf.origin.z).length() < 0.01 \
			and HL.raum_bei(hl.lokal(hl.robo.model.com()).x, hl.lokal(hl.robo.model.com()).z) == "halle")
	ok("Roboter eingefroren, Physik wie vorher (%d/s)" % Engine.physics_ticks_per_second, not hl.robo.aktiv and Engine.physics_ticks_per_second == t_vor and Engine.physics_ticks_per_second != 120)
	ok("Figur nicht mehr festgehalten", not p.gehalten())
	await wait(1.0)
	ok("Kamera wieder bei der Figur (%.1f m)" % cam.global_position.distance_to(p.actor.global_position), cam.global_position.distance_to(p.actor.global_position) < 12.0)
	# 8. out again
	var aussen := HL.tal_xz(-5.0, 0.0)
	p.place(b.W(Vector3(aussen.x, Bt.H(aussen.x, aussen.y), aussen.y)))
	await wait(0.6)
	ok("draussen: Böden / Wände der Höhle weg", not hl.figur_drin and hl._decks.is_empty())
	ex.set_on(false)
	await wait(0.8)
	ok("Erkunden aus: nichts mehr gebaut", not bool(hl.info()["gebaut"]) and hl.robo == null)
	_ende()
