extends SceneTree
## Test der drei Filmszenen im Hospiz (hospiz_filme.gd, H2, 24.12.2026): echte Welt (Bergtal), ohne Bild.
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/hospiz_filme_test.gd" -- --no-update --no-tour
## Nur mit einem Test-HOME unter /tmp (legt dort ein Test-Passwort an, nie im user:// des Besitzers).
## Geprüft: jede Szene läuft durch (Kamera über dem Boden, freie Sicht, weiche Bewegung, Zelt / Hütte / Tür / Hospiz im Bild),
## danach die Karte, Ansicht, Tageszeit und Wetter wie vorher; Überspringen mit Leertaste, Esc (keine Pause), Tippen, Knopf und
## Controller; die Tür-Szene nie zu Fuss oder bei offener Karte; Pause und Beenden räumen auf; im Browser (Meta «hospiz_wie_web»)
## und mit «Bewegung reduzieren» keine Szene, die Karte sofort wie bisher.
## CI: --fixed-fps 30
## Ende: «Hospiz-Filme-Test OK» oder «SCRIPT ERROR: Hospiz-Filme-Test: …».

const PW := "test-hospiz-filme-1234"     # nur im Test-HOME

var errs: Array = []
var m = null
var h = null
var f = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func _taste(code: int) -> void:
	for p in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = p
		Input.parse_input_event(ev)
		await _warte(0.15)


func _karte() -> bool:
	return h._card != null and is_instance_valid(h._card) and h._card.is_visible_in_tree()


func _im_bild(w: Vector3) -> bool:
	"""im Bild 16:9 (headless kennt keine Bildgrösse)"""
	var c: Camera3D = m.view_cam
	var v: Vector3 = c.global_transform.affine_inverse() * w
	var th := tan(deg_to_rad(c.fov * 0.5))
	return v.z < -0.5 and absf(v.y / v.z) < th * 0.95 and absf(v.x / v.z) < th * 16.0 / 9.0 * 0.95


func _schau_zu(nm: String, ziele: Array) -> void:
	"""die Szene bis zum Ende: jedes Bild prüfen; ziele: [ab s, bis s, Welt-Punkt, Name]"""
	var boden := 99.0
	var sprung := 0.0
	var schnitte := 0
	var alt = null
	var bilder := 0
	var treffer := {}
	var zahl := {}
	while f.laeuft() and str(f.name_) == nm and bilder < 3000:
		await process_frame
		if not f.laeuft():
			break
		bilder += 1
		var p: Vector3 = m.view_cam.global_position
		boden = minf(boden, p.y - m.ground_y(p.x, p.z))
		if alt is Vector3:
			var d := (alt as Vector3).distance_to(p)
			if d > 3.0:
				schnitte += 1
			else:
				sprung = maxf(sprung, d)
		alt = p
		var t: float = f._regie.film_t
		for z in ziele:
			if t > float(z[0]) and t < float(z[1]):
				zahl[z[3]] = int(zahl.get(z[3], 0)) + 1
				if _im_bild(z[2]) and f._regie._blocker(p, z[2], 40) <= 0.0:
					treffer[z[3]] = int(treffer.get(z[3], 0)) + 1
	print("     %s: %d Bilder, Boden ab %.2f m, grösster Schritt %.2f m, %d Schnitte" % [nm, bilder, boden, sprung, schnitte])
	pruef(bilder > 60, "%s: läuft" % nm)
	pruef(boden > 0.25, "%s: Kamera immer über dem Boden (%.2f m)" % [nm, boden])
	pruef(sprung < 0.5 and schnitte <= 2, "%s: weiche Fahrt (%.2f m pro Bild, %d Schnitte)" % [nm, sprung, schnitte])
	for z in ziele:
		var n := int(zahl.get(z[3], 0))
		pruef(n > 20 and int(treffer.get(z[3], 0)) >= int(n * 0.95), "%s: %s frei im Bild (%d von %d)" % [nm, z[3], int(treffer.get(z[3], 0)), n])


func _start(n: int, ohne := false) -> bool:
	h.command({"do": "start", "chapter": n, "strength": 0.0})
	return await _bis(func(): return h.running and int(h.chapter) == n and (ohne or n != 1 or f.laeuft() or _karte()), 60.0)


func _lauf() -> void:
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("Hospiz-Filme-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	DirAccess.remove_absolute(data.path_join("bergtal_horror.json"))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	h = m.horror
	f = h.filme
	m.kids_on = false
	m.reduce_motion = "aus"
	h.set_password(PW)

	# ---- 0. wie im Browser und mit «Bewegung reduzieren»: alles wie bisher ----
	Engine.set_meta("hospiz_wie_web", true)
	pruef(await _start(1), "Browser: Start Nacht 1")
	await _warte(0.3)
	pruef(not f.laeuft() and f.gezeigt.is_empty() and _karte(), "Browser: keine Szene, die Karte sofort")
	pruef(absf(m.hour() - 22.0) < 0.05 and str(m.weather) == "fog", "Browser: 22 Uhr, Nebel")
	h._night_go()
	h.chapter = 2
	h._beat([0.14, "door", {"open": true}])
	await _warte(0.2)
	pruef(not f.laeuft() and h._hud.visible, "Browser: die Tür geht auf ohne Szene")
	h.chapter = 3
	h._morning()
	await _warte(0.2)
	pruef(f.gezeigt.is_empty() and _karte() and h._ui.find_child("hospiz_film", true, false) == null, "Browser: Morgen ohne Szene, Schlusskarte")
	h.stop()
	Engine.remove_meta("hospiz_wie_web")
	m.reduce_motion = "an"
	await _start(1)
	await _warte(0.3)
	pruef(not f.laeuft() and _karte(), "«Bewegung reduzieren»: keine Szene, die Karte sofort")
	h.stop()
	m.reduce_motion = "aus"

	# ---- 1. Ankunft im Nebel ----
	pruef(await _start(1) and f.laeuft() and not _karte(), "Ankunft: läuft vor der Karte")
	var bp: Vector3 = h._bed_pos()
	var hp: Vector3 = h._hut.global_transform * Vector3(0, 1.7, 2.8)
	pruef(str(m.weather) == "fog" and m.hour() > 14.0 and m.hour() < 22.0, "Ankunft: Dämmerung (%.1f Uhr), Nebel" % m.hour())
	await _schau_zu("ankunft", [[0.3, 5.0, bp + Vector3(0, 0.9, 0), "Zelt"], [5.4, 9.8, hp, "Hütte"]])
	await _warte(0.2)
	pruef(_karte() and str(h.phase) == "intro", "Ankunft: danach die Karte der ersten Nacht")
	pruef(absf(m.hour() - 22.0) < 0.05 and str(m.weather) == "fog", "Ankunft: danach 22 Uhr, Nebel (%.2f)" % m.hour())
	for w in ["leer", "esc", "tipp", "knopf", "pad"]:
		h.stop()
		await _warte(0.2)
		var xf: Transform3D = m.view_cam.global_transform
		if not await _start(1) or not f.laeuft():
			pruef(false, "Überspringen (%s): Szene läuft nicht" % w)
			continue
		await _warte(1.0)
		match w:
			"leer":
				await _taste(KEY_SPACE)
			"esc":
				await _taste(KEY_ESCAPE)
			"tipp":
				var ev := InputEventScreenTouch.new()
				ev.pressed = true
				ev.position = Vector2(300, 300)
				f._getippt(ev)
			"knopf":
				(f._ebene.find_child("ueberspringen", true, false) as Button).pressed.emit()
			"pad":
				var WEB: int = m.padmap.WEB
				m.padmap._ev[WEB] = ["a"]
				pruef(m.padmap._geschichte([WEB]), "Controller gehört der Szene")
				m.padmap._ev.erase(WEB)
		await _warte(0.2)
		pruef(not f.laeuft() and _karte() and not h.paused, "Überspringen (%s): Karte da, keine Pause" % w)
		pruef(m.view_cam.global_position.distance_to(xf.origin) < 0.5, "Überspringen (%s): Ansicht wie vorher" % w)
	# Pause und Beenden mitten in der Szene
	h.stop()
	await _start(1)
	await _warte(0.6)
	h._set_pause(true)
	await _warte(0.2)
	pruef(not f.laeuft() and h.paused, "Pause: die Szene ist weg")
	h._set_pause(false)
	await _warte(0.2)
	pruef(_karte(), "Pause: danach die Karte")
	h.stop()
	await _start(1)
	await _warte(0.6)
	h.stop()
	await _warte(0.2)
	pruef(not f.laeuft() and not h.running and h._ui.find_child("hospiz_film", true, false) == null, "Beenden: alles weg")

	# ---- 2. die Hüttentür ----
	pruef(await _start(2), "Start Nacht 2")
	await _warte(0.3)
	pruef(not f.laeuft(), "Nacht 2 beginnt ohne Szene")
	h._beat([0.14, "door", {"open": true}])
	pruef(not f.laeuft(), "Tür: nicht bei offener Karte")
	h.command({"do": "go"})
	await _warte(0.3)
	h._door_to = 0.0
	h._hut_door.rotation.y = 0.0
	h.spiel.zu_fuss(true)
	await _warte(0.5)
	h._beat([0.14, "door", {"open": true}])
	pruef(not f.laeuft(), "Tür: nicht zu Fuss")
	h.spiel.zu_fuss(false)
	await _warte(0.5)
	h._door_to = 0.0
	h._hut_door.rotation.y = 0.0
	var t0: float = h._t
	var std: float = m.hour()
	h._beat([0.14, "door", {"open": true}])
	pruef(f.laeuft(), "Tür: läuft")
	await _warte(0.1)
	pruef(not h._hud.visible, "Tür: die Bilder von MoveEye sind solange weg")
	var tuer: Vector3 = h._hut.global_transform * Vector3(-0.4, 1.2, 2.5)
	await _schau_zu("tuer", [[0.2, 4.6, tuer, "Tür"]])
	pruef(h._hut_door.rotation.y > 1.2, "Tür: sie ist aufgegangen (%.2f)" % h._hut_door.rotation.y)
	await _warte(0.1)
	pruef(h._hud.visible and str(h.phase) == "night" and h._t > t0 + 3.0 and m.hour() > std, "Tür: die Nacht lief weiter, die Bilder sind wieder da")

	# ---- 3. Morgen am Pass ----
	h.stop()
	pruef(await _start(3), "Start Nacht 3")
	h._night_go()
	h.end_kind = "offen"
	h._morning()
	pruef(f.laeuft() and not _karte(), "Morgen: läuft vor der Schlusskarte")
	pruef(m.sun_pos().x > 8.0, "Morgen: die Sonne steht am Himmel (%.0f Grad, %.1f Uhr)" % [m.sun_pos().x, m.hour()])
	await _warte(0.2)
	pruef(f._regie.film.size() == 3, "Morgen: auch der Blick ins Tal ist frei (%s)" % str(f._regie.film.back()))
	var o: Array = f.Orte.B_HOSPICE
	var front: Vector3 = h._bt.WG(float(o[0]) + 7.4, float(o[1]), 4.0)
	var haus: Vector3 = h._bt.WG(float(o[0]), float(o[1]), 7.0)
	await _schau_zu("morgen", [[0.3, 5.4, front, "Hospiz"], [5.7, 10.3, haus, "Hospiz am Pass"]])
	pruef(_karte() and str(h.phase) == "ending", "Morgen: danach die Schlusskarte")
	pruef(absf(m.hour() - 8.2) < 0.1 and str(m.weather) == "fog", "Morgen: Tageszeit und Wetter wie vorher")
	h.stop()
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Hospiz-Filme-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Hospiz-Filme-Test: " + str(e))
		quit(1)
