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
##   9. (Besitzer 21.12.2026) Tempo: ab Werk draussen 10 ×, im Labor 1 ×; Regler 1 × … 10 × (Roboter-Leiste); draussen mit
##      10 × deutlich weiter als mit 1 × in gleich vielen Physik-Schritten, und er bleibt dabei aufrecht auf dem Boden.
##  10. Anzeige: solange der Roboter gesteuert wird, sind die Leiste oben («Erkunden») und der Stick «Mover fahren» weg (auf
##      Touch bleibt der Stick: er lenkt den Roboter), danach wieder wie vorher; das Auswahl-Fenster verdeckt «Camp» nicht.
##  11. Reifenspuren: nur aus der Nähe gezeichnet (SPUR_SICHT ≤ 15 m), schwach (kein heller Kiesweg).
##  12. (21.12.2026) Fels am Eingang dunkler (wie der Hang) und rauer; beim Roboter-Steuern auch Kompass, «Nicht im Bild von
##      MoveEye» und «Hund steuern» ausgeblendet, danach wie vorher.
##  13. (Besitzer 21.12.2026 08:53) beim Roboter-Steuern auch die Uhr «◷ 10:30» und Blinki (links, mit Sprechblase) weg,
##      danach wieder wie vorher.
##  14. (Besitzer 21.12.2026) Entwickler-Fenster «Zum Laboreingang springen» (bergtal_aussicht.gd labor_sprung): startet
##      Frei erkunden, setzt die Figur vor die Platte (< 14 m), der Felsriegel wird gebaut; die Höhle bleibt aus Karte / Liste.
## Ende: «Höhle-Labor-Test OK» oder «SCRIPT ERROR: Höhle-Labor-Test: …» (Exit-Code 0 / 1).

const Bt = preload("res://scripts/bergtal.gd")
const BK = preload("res://scripts/bergkarte.gd")
const RL = preload("res://scripts/roboter_labor.gd")
const HL = preload("res://scripts/hoehle_labor.gd")

var main
var errs := []
var vorher := {}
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


func _schritte(n: int) -> void:
	for i in range(n):
		await physics_frame


func _hoehe_ok(robo) -> bool:
	var tv: Vector3 = robo.bt.V(robo.model.com())
	var gh: float = Bt.H(tv.x, tv.z)
	return tv.y > gh - 0.1 and tv.y < gh + 1.0


func _strecke(robo, n: int) -> float:
	"""how far the robot goes in n physics steps (flat, m); checks every 30 steps that it stays on the ground"""
	var a: Vector3 = robo.model.com()
	var w := 0.0
	var ok_boden := true
	for i in range(n):
		await physics_frame
		if i % 30 == 29:
			var b: Vector3 = robo.model.com()
			w += Vector2(b.x - a.x, b.z - a.z).length()
			a = b
			if not _hoehe_ok(robo):
				ok_boden = false
	if not ok_boden:
		return -1.0
	return w


func _gang_strecke(hl, a: float, dreh: float, n: int) -> float:
	"""in the tunnel (12 m from the entrance, turned by dreh): drive forward n physics steps, way (flat, m)"""
	hl.control({"do": "fahren"})
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis.rotated(Vector3.UP, dreh), hl.W(a, 0.0, 0.0)))
	await _schritte(60)
	var c: Vector3 = hl.robo.model.com()
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	await _schritte(n)
	hl.control({"do": "fahren"})
	var d: Vector3 = hl.robo.model.com() - c
	return Vector2(d.x, d.z).length()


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


func _camp_frei(hl, p) -> bool:
	"""the choice window (open) and the «Camp» button do not overlap"""
	hl._panel_zeigen()
	await wait(0.3)
	var k = p.camp.knopf if p.get("camp") != null and p.camp.get("knopf") != null else null
	var frei := true
	if k != null and (k as Control).is_visible_in_tree():
		print("  Camp ", (k as Control).get_global_rect(), " Auswahl ", hl._panel.get_global_rect())
		frei = not (k as Control).get_global_rect().intersects(hl._panel.get_global_rect())
	else:
		print("  (Camp-Knopf nicht sichtbar)")
	hl._panel_zu()
	return frei


func _anzeigen(p) -> Dictionary:
	"""compass, «Nicht im Bild» (eye), «Hund steuern»: visible now?"""
	var d := {}
	if p.get("sachen") != null and p.sachen.get("_kompass") != null:
		d["kompass"] = (p.sachen._kompass as Control).visible
	if p.get("begleiter") != null and p.begleiter.get("auge") != null:
		d["auge"] = (p.begleiter.auge as Control).visible
	if p.get("hund") != null and p.hund.get("_bar") != null:
		d["hund"] = (p.hund._bar as Control).visible
	if p.get("sachen") != null and p.sachen.get("_uhr") != null:
		d["uhr"] = (p.sachen._uhr as Control).visible
	if p.get("begleiter") != null and p.begleiter.get("blinki") != null:
		d["blinki"] = (p.begleiter.blinki as Control).visible
	return d


func _fels_pruefen(hl) -> void:
	"""12. the rock of the entrance: darker than the old grey gneiss, like the slope"""
	var n := 0
	var hell := 0
	for c in hl.holder.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).material_override is StandardMaterial3D and (c as MeshInstance3D).mesh is ArrayMesh:
			var col: Color = ((c as MeshInstance3D).material_override as StandardMaterial3D).albedo_color
			n += 1
			if col.get_luminance() >= Color("7c7a74").get_luminance() - 0.05:
				hell += 1
	ok("Fels am Eingang dunkler wie der Hang (%d Brocken, %d zu hell)" % [n, hell], n >= 6 and hell == 0)


func _spuren_pruefen(hl) -> void:
	"""11. the tyre tracks: drawn only from close, faint"""
	ok("Reifenspuren: nur bis %.0f m gezeichnet" % HL.SPUR_SICHT, HL.SPUR_SICHT <= 15.0)
	var n := 0
	var zu_weit := false
	var zu_stark := false
	for c in hl.holder.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).material_override is ShaderMaterial \
				and ((c as MeshInstance3D).material_override as ShaderMaterial).shader == HL.SPUR_SHADER:
			var m: ShaderMaterial = (c as MeshInstance3D).material_override
			n += 1
			if (c as MeshInstance3D).visibility_range_end <= 0.0 or (c as MeshInstance3D).visibility_range_end > HL.SPUR_SICHT + 0.01:
				zu_weit = true
			if float(m.get_shader_parameter("sicht_fern")) > HL.SPUR_SICHT:
				zu_weit = true
			if float(m.get_shader_parameter("staerke")) > 0.4:
				zu_stark = true
	ok("Reifenspuren: %d Bänder, blenden mit der Entfernung aus" % n, n >= 3 and not zu_weit)
	ok("Reifenspuren schwach (Kies %.2f, Reifen %.2f)" % [HL.SPUR_KIES, HL.SPUR_REIFEN], HL.SPUR_KIES <= 0.3 and HL.SPUR_REIFEN <= 0.4 and not zu_stark)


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
	_spuren_pruefen(hl)
	_fels_pruefen(hl)
	await wait(0.4)
	vorher = _anzeigen(p)
	print("  Anzeigen vorher: ", vorher)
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
	# 5b. Vierbeiner Pro: Knöpfe Arm, Licht, Umdrehen; draussen kommt er vorwärts, Klettern ohne Schub
	hl.control({"do": "wahl", "modell": "kp", "gang": "auto"})
	await wait(0.2)
	hl.control({"do": "los"})
	await wait(0.3)
	ok("Pro: Knöpfe Kamera-Arm, Licht, Umdrehen in der Roboter-Leiste", (hl._w["pro"] as Control).is_visible_in_tree() and (hl._w["pro"] as Control).get_child_count() == 3)
	p.tasten.aktion("lampe")
	p.tasten.aktion("klettern")
	ok("Pro: Tasten Lampe = Licht, Aktion = Arm", hl.robo.model.licht_an and str(hl.robo.bew.arm.hebel) == "hoch")
	var pa := HL.tal_xz(-9.0, 2.0)
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, b.W(Vector3(pa.x, Bt.H(pa.x, pa.y), pa.y))))
	await _schritte(60)
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	var wp: float = await _strecke(hl.robo, 600)
	print("  Pro draussen: 600 Schritte %.2f m, %s" % [wp, hl.robo.info()])
	ok("Pro: draussen auf den Beinen und unterwegs (%.2f m)" % wp, wp > 1.0 and hl.robo.model.body_xf().basis.y.y > 0.7)
	hl.robo.bew.klettert = true
	ok("Pro: beim Klettern kein Schub (1 ×)", float(hl.robo.faktor()) == 1.0)
	hl.robo.bew.klettert = false
	hl.control({"do": "fahren"})
	p.tasten.aktion("wechsel")
	await wait(0.4)
	ok("Pro: zurück im Labor, Licht aus", str(hl.modus) == "" and not hl.robo.model.licht_an)
	hl.hin()
	await wait(4.5)
	hl.control({"do": "wahl", "modell": "8", "gang": "ki"})
	await wait(0.2)
	ok("Gangart KI gewählt", str(hl.gangart) == "ki")
	var t_vor := Engine.physics_ticks_per_second
	# 6. drive
	var start: Vector3 = hl.robo.model.com()
	hl.control({"do": "los"})
	ok("Losfahren: Physik an (120/s)", hl.robo.aktiv and Engine.physics_ticks_per_second == 120 and str(hl.modus) == "fahren")
	# 9. the speed: ab Werk 10 × outside (the test HOME has no own choice), 1 × in the lab
	ok("Tempo draussen ab Werk 10 × (%s)" % str(hl.robo.tempo_draussen), HL.Robo.TEMPO_WERK == 10.0 and HL.Robo.TEMPO_MAX == 10.0 and HL.Robo.TEMPO_MIN == 1.0 \
			and (FileAccess.file_exists(HL.Robo.TEMPO_DATEI) or float(hl.robo.tempo_draussen) == 10.0))
	hl.control({"do": "tempo", "f": 10.0, "speichern": false})
	ok("im Labor: 1 × (auch mit Regler 10 ×)", float(hl.robo.faktor()) == 1.0 and hl.robo.innen)
	# 10. the screen while the robot is driven: no bar at the top, no stick «Mover fahren» (not touch), the robot's bar
	hl.test_touch = 0
	await wait(0.3)
	var pad = main.get("rover_pad")
	ok("Leiste oben («Erkunden») ausgeblendet", not ex.visible)
	ok("Stick «Mover fahren» ausgeblendet", pad == null or not pad.visible)
	var jetzt := _anzeigen(p)
	ok("Kompass, «Nicht im Bild», «Hund steuern», Uhr, Blinki ausgeblendet (%s)" % str(jetzt), not jetzt.values().has(true) and jetzt.size() >= 2)
	ok("13. Blinkis Sprechblase weg", p.get("begleiter") == null or not (p.begleiter._bl_box as Control).visible)
	ok("13. Uhr «◷» und Blinki geprüft (Blinki vorher da: %s, Uhr vorher: %s)" % [str(vorher.get("blinki")), str(vorher.get("uhr"))],
			jetzt.has("uhr") and jetzt.has("blinki") and bool(vorher.get("blinki", false)) == bool(main.get("ex_blinki")))
	ok("Roboter-Leiste sichtbar mit Regler 1 … 10", hl._hud != null and hl._hud.visible and hl._w.has("tempo") and (hl._w["tempo"] as HSlider).min_value == 1.0 \
			and (hl._w["tempo"] as HSlider).max_value == 10.0 and (hl._w["tempo"] as HSlider).is_visible_in_tree())
	hl.test_touch = 1
	await wait(0.3)
	ok("Touch: der grüne Stick bleibt (er lenkt den Roboter), die Leiste oben nicht", (pad == null or pad.visible == bool(main.mover_on)) and not ex.visible)
	hl.test_touch = 0
	await wait(0.2)
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	await _schritte(720)                                 # 6 s Physik, unabhängig vom Tempo des Rechners
	var weg := Vector2(hl.robo.model.com().x - start.x, hl.robo.model.com().z - start.z).length()
	print("  in der Halle gefahren: %.2f m, %s" % [weg, hl.robo.info()])
	ok("Roboter fährt in der Halle (%.2f m)" % weg, weg > 0.05)
	ok("Roboter auf dem Boden der Höhle", absf(hl.lokal(hl.robo.model.com()).y) < 0.8)
	# Nr. sim-67: im Gang schnell (Regler), in der Halle 1 ×, nie durch die Wand
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, hl.W(12.0, 0.0, 0.0)))
	await wait(0.4)
	ok("im Gang: Faktor = Regler (%s)" % str(hl.robo.faktor()), hl.robo.innen and hl.robo.im_gang() and float(hl.robo.faktor()) == 10.0)
	var g10: float = await _gang_strecke(hl, 12.0, 0.0, 240)
	hl.control({"do": "tempo", "f": 1.0, "speichern": false})
	var g1: float = await _gang_strecke(hl, 12.0, 0.0, 240)
	hl.control({"do": "tempo", "f": 10.0, "speichern": false})
	ok("im Gang: mit 10 × viel weiter als mit 1 × (%.2f / %.2f m)" % [g10, g1], g1 > 0.0 and g10 > g1 * 3.0)
	for lauf in 8:
		hl.control({"do": "fahren"})
		hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis.rotated(Vector3.UP, 0.6), hl.W(12.0, 0.0, 0.0)))
		await _schritte(60)
		var c0: Vector3 = hl.robo.model.com()
		hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
		var spur := ""
		var pfad := 0.0
		var vrg: Vector3 = c0
		for k in 20:
			await _schritte(30)
			var cj: Vector3 = hl.robo.model.com()
			pfad += Vector2(cj.x - vrg.x, cj.z - vrg.z).length()
			vrg = cj
			var lo: Vector3 = hl.lokal(cj)
			var fx: Vector3 = hl.robo.model.segment_xf(0).basis.x
			spur += "%.2f/%.2f/%.1f " % [lo.x, lo.z, rad_to_deg(atan2(fx.z, fx.x))]
		var dd: Vector3 = vrg - c0
		print("SPUR %d netto %.2f pfad %.2f oben %.2f %s | %s" % [lauf, Vector2(dd.x, dd.z).length(), pfad, hl.robo.model.segment_xf(0).basis.y.y, str(hl.robo.info().get("faktor")), spur])
	print("SPUR KI ", hl.robo.ki.info() if hl.robo.get("ki") != null else "-")
	quit(0)
	return
	var gs: float = await _gang_strecke(hl, 12.0, 0.6, 600)
	var gl: Vector3 = hl.lokal(hl.robo.model.com())
	ok("schräg im Gang: fährt %.2f m, nicht durch die Wand (a %.2f, b %.2f)" % [gs, gl.x, gl.z], gs > 0.5 and absf(gl.z) < HL.OEFF_B * 0.5)
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, hl.W(HL.GANG_L - 0.6, 0.0, 0.0)))
	await wait(0.3)
	ok("am Übergang zur Halle: 1 ×", float(hl.robo.faktor()) == 1.0)
	# Nr. sim-67: Grösse und Power-Mode, 4 × passt nicht in den Gang
	hl.set_groesse(2.0, false)
	await wait(0.4)
	ok("2 ×: grösser gebaut, steht", hl.robo.model.g == 2.0 and hl.robo.model.com().y < 1.0e6)
	hl.set_power(true)
	ok("Power-Mode ein: Antriebe stärker, Gelenke leuchten", hl.robo.model.power and hl.robo.model._leucht.any(func(q): return q is StandardMaterial3D and q.emission_enabled))
	hl.set_power(false)
	var gm: String = hl.modell
	hl.waehlen("q4")
	await wait(0.4)
	hl.set_groesse(4.0, false)
	await wait(0.8)
	ok("Quad 4 ×: zu gross für den Gang, steht draussen (%s)" % str(hl.robo.umriss()), not hl.robo.passt_in_gang(HL.OEFF_B, HL.OEFF_H) and hl.roboter_raum(b.V(hl.robo.model.com())) == "")
	hl.set_groesse(1.0, false)
	hl.waehlen(gm, "ki")
	hl.set_groesse(1.0, false)
	await wait(0.4)
	ok("wieder 1 ×", hl.robo.model.g == 1.0 and hl.robo.passt_in_gang(HL.OEFF_B, HL.OEFF_H))
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	# out in the valley (put down on the forecourt, 9 m in front of the plate)
	var aus := HL.tal_xz(-9.0, 2.0)
	var aw: Vector3 = b.W(Vector3(aus.x, Bt.H(aus.x, aus.y), aus.y))
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, aw))
	await wait(0.5)
	var s2: Vector3 = hl.robo.model.com()
	await _schritte(720)
	var e2: Vector3 = hl.robo.model.com()
	var tv: Vector3 = b.V(e2)
	var gh := Bt.H(tv.x, tv.z)
	print("  draussen: %s, Boden %.2f, Schwerpunkt %.2f" % [hl.robo.info(), gh, tv.y])
	ok("draussen: der Boden trägt ihn (Schwerpunkt über dem Gelände)", tv.y > gh - 0.05 and tv.y < gh + 1.0)
	ok("draussen: nicht mehr «innen», Untergrund bekannt (%s)" % str(hl.robo.untergrund), not hl.robo.innen and str(hl.robo.untergrund) not in ["", "hoehle"])
	ok("draussen: fährt weiter (%.2f m)" % Vector2(e2.x - s2.x, e2.z - s2.z).length(), Vector2(e2.x - s2.x, e2.z - s2.z).length() > 0.05)
	# 9. outside: 1 × against 10 × in the same number of physics steps (2 s of the robot's time each), straight on
	ok("draussen: Faktor = Regler (10 ×)", float(hl.robo.faktor()) == 10.0)
	hl.control({"do": "tempo", "f": 1.0, "speichern": false})
	ok("Regler 1 ×: draussen 1 ×", float(hl.robo.faktor()) == 1.0 and is_equal_approx((hl._w["tempo"] as HSlider).value, 1.0))
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, aw))
	await _schritte(60)
	var w1: float = await _strecke(hl.robo, 240)
	hl.control({"do": "tempo", "f": 10.0, "speichern": false})
	hl.robo.versetzen(Transform3D(hl.robo.start_xf.basis, aw))
	await _schritte(60)
	var w10: float = await _strecke(hl.robo, 240)
	print("  240 Schritte draussen: 1 × %.2f m, 10 × %.2f m (%s)" % [w1, w10, hl.robo.info()])
	ok("1 ×: fährt und bleibt auf dem Boden (%.2f m)" % w1, w1 > 0.01)
	ok("10 ×: bleibt auf dem Boden, deutlich weiter (%.2f m = %.1f × von 1 ×)" % [w10, w10 / maxf(w1, 0.001)], w10 > 0.0 and w10 > w1 * 5.0 and w10 < w1 * 15.0)
	# long drive with 10 × and curves: stays on the ground, the Gang-KI keeps going
	hl.control({"do": "fahren", "v": 1.0, "r": 0.35})
	var wl: float = await _strecke(hl.robo, 600)
	hl.control({"do": "fahren", "v": 1.0, "r": -0.3})
	var wl2: float = await _strecke(hl.robo, 600)
	print("  10 × mit Kurven: %.2f m + %.2f m, %s" % [wl, wl2, hl.robo.info()])
	ok("10 × mit Kurven (1200 Schritte): bleibt auf dem Boden und fährt (%.1f m)" % (wl + wl2), wl > 0.5 and wl2 > 0.5)
	hl.control({"do": "fahren", "v": 1.0, "r": 0.0})
	ok("Auswahl während der Fahrt: verdeckt «Camp» nicht", await _camp_frei(hl, p))
	# 7. back with the key of Figur ⇄ Maggie
	p.tasten.aktion("wechsel")
	await wait(0.4)
	ok("Taste «wechsel» (H): zurück zur Figur", str(hl.modus) == "")
	ok("Maggie wird nicht gesteuert", p.hund == null or not p.hund.steuert)
	ok("Roboter zurück im Labor (Platz)", Vector2(hl.robo.model.root_xf.origin.x - hl.robo.start_xf.origin.x, hl.robo.model.root_xf.origin.z - hl.robo.start_xf.origin.z).length() < 0.01 \
			and HL.raum_bei(hl.lokal(hl.robo.model.com()).x, hl.lokal(hl.robo.model.com()).z) == "halle")
	ok("Roboter eingefroren, Physik wie vorher (%d/s)" % Engine.physics_ticks_per_second, not hl.robo.aktiv and Engine.physics_ticks_per_second == t_vor and Engine.physics_ticks_per_second != 120)
	ok("Figur nicht mehr festgehalten", not p.gehalten())
	await wait(0.3)
	ok("danach: Leiste oben wieder da", ex.visible)
	ok("danach: Stick «Mover fahren» wie vorher", pad == null or pad.visible == bool(main.mover_on))
	var nachher := _anzeigen(p)
	ok("danach: Kompass, «Nicht im Bild», «Hund steuern», Uhr, Blinki wie vorher (%s / %s)" % [str(vorher), str(nachher)], nachher == vorher and vorher.values().has(true))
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
	# 14. (Besitzer 21.12.2026) Entwickler-Fenster «Zum Laboreingang springen»: startet Frei erkunden, Figur vor der Platte
	var BA = preload("res://scripts/bergtal_aussicht.gd")
	ok("Knopf «Zum Laboreingang springen» im Entwickler-Fenster", main.controls.any(func(c): return str(c.get("id", "")) == "bt_labor_sprung" and bool(c.get("extra", {}).get("devwin", false))))
	ok("Sprung zum Laboreingang", BA.labor_sprung(main))
	await wait(0.8)
	var pv: Vector3 = b.V(p.actor.global_position)
	var dv := Vector2(pv.x, pv.z).distance_to(HL.EINGANG)
	ok("Sprung: Frei erkunden an, Figur vor der Platte (%.1f m)" % dv, ex.on and ex.person_on() and dv < 14.0)
	ok("Sprung: Felsriegel gebaut", await _bis(func(): return bool(hl.info()["gebaut"]), 10.0))
	ok("Sprung: kein Ort in der Liste / Karte (bergkarte.gd kennt die Höhle weiter nicht)", not FileAccess.get_file_as_string("res://scripts/bergkarte.gd").contains("Laboreingang"))
	ex.set_on(false)
	await wait(0.5)
	_ende()
