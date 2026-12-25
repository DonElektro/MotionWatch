extends SceneTree
## Bilder Hospiz (H1 bis H4): Filmszenen, Wege, zu Fuss auf dem Handy - nur für den HP-Testweg (gp4_bilder_hp.py).
## Legt ein Test-Passwort an: läuft darum nur mit einem HOME im Ordner für Temporäres (gp4_bilder_hp.py).
const PW := "test-hospiz-bilder-1234"
const PC := Vector2i(1280, 720)
const HOCH := Vector2i(390, 844)
const QUER := Vector2i(844, 390)
var main
var h
var w
var n_ok := 0
var fehlt: Array = []


func _initialize() -> void:
	var tmp := OS.get_environment("TMPDIR") if OS.get_environment("TMPDIR") != "" else "/tmp"
	if not (OS.get_environment("HOME").begins_with(tmp) or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("gp4_bilder: nur mit einem Test-HOME")
		quit(1)
		return
	DirAccess.remove_absolute(OS.get_user_data_dir().path_join("bergtal_horror.json"))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(cond: Callable, secs: float, was: String) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await process_frame
		t += root.get_process_delta_time()
	fehlt.append(was)
	print("NICHT DA: ", was)
	return false


func _groesse(g: Vector2i) -> void:
	main.explore.person.touch.forced = 1 if g != PC else -1
	if root.size != g:                                       # (DisplayServer.window_set_size änderte auf dem HP nichts)
		var t0 := Time.get_ticks_msec()
		var b0 := Engine.get_process_frames()
		root.size = g
		if h != null and h.spiel._geht():                     # wie lange, bis die Anzeige wieder da ist?
			while float(h.spiel._bar.modulate.a) < 0.05 or Engine.get_process_frames() - b0 < 2:
				await process_frame
				if Time.get_ticks_msec() - t0 > 20000:
					fehlt.append("Anzeige nach dem Drehen auf %s" % g)
					break
			print("GEDREHT ", g, " wieder da nach ", Engine.get_process_frames() - b0, " Bildern, ", Time.get_ticks_msec() - t0, " ms")
		await wait(1.2)
		print("GEDREHT ", g, " Bild nach ", Engine.get_process_frames() - b0, " Bildern, ", Time.get_ticks_msec() - t0, " ms")


func _foto(n: String, gr := [PC]) -> void:
	var args := OS.get_cmdline_user_args()
	for g in gr:
		if gr.size() > 1:
			await _groesse(g)
		if DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(args[args.find("--aus") + 1] + "%s_%d.png" % [n, g.x])
		n_ok += 1
		print("BILD ", n, " ", g.x, " ", root.get_visible_rect().size, " phase ", h.phase, " wege ", w.info())
	if gr.size() > 1:
		await _groesse(PC)


func _film(nm: String, zeiten: Array) -> void:
	"""zwei Zeitpunkte (Filmsekunden), dann überspringen"""
	if not await bis(func(): return h.filme.laeuft() and str(h.filme.name_) == nm, 60.0, "Film " + nm):
		return
	for t in zeiten:
		if await bis(func(): return not h.filme.laeuft() or float(h.filme._regie.film_t) >= float(t), 20.0, "Film %s %.1f s" % [nm, t]) and h.filme.laeuft():
			await _foto("film_%s_%d" % [nm, int(float(t) * 10.0)])
		else:
			fehlt.append("Film %s endete vor %.1f s" % [nm, t])
	h.filme.ueberspringen()


func _gehe(lx: float, lz: float, secs := 12.0) -> void:
	"""im Hospiz zu einem Punkt des Hauses laufen"""
	var p = main.explore.person
	var z: Vector3 = w._haus * Vector3(lx, 0, lz)
	var t := 0.0
	while t < secs and str(w.modus) == "hospiz":
		var q: Vector3 = p.figur.pos()
		if Vector2(z.x - q.x, z.z - q.z).length() < 0.4:
			break
		p.actor.heading = rotate_toward(float(p.actor.heading), atan2(-(z.x - q.x), -(z.z - q.z)), 0.15)
		p.test_walk(Vector2(1, 0), 0.3, false)
		await process_frame
		t += root.get_process_delta_time()
	p.test_walk(Vector2.ZERO, 0.0, false)


func _run() -> void:
	await wait(3.0)
	var alle := [PC, HOCH, QUER]
	main.eco_idle = false
	main.kids_on = false
	main.reduce_motion = "aus"
	main.bt_season = "sommer"
	h = main.horror
	w = h.wege
	print("PASSWORT ", bool(h.set_password(PW)["ok"]), " erlaubt ", h.may_play())
	h.command({"do": "start", "chapter": 1, "strength": 0.0, "end": "gut"})
	await _film("ankunft", [2.5, 7.5])
	await wait(0.5)
	# nachts zu Fuss, mit den zwei Bildern von MoveEye oben rechts
	h._night_go()
	await wait(1.0)
	h.spiel.zu_fuss(true)
	await process_frame
	for i in range(3):                                       # die ersten Bilder nach dem Losgehen
		await _foto("los_%d" % (i + 1))
		await process_frame
		await process_frame
	await bis(func(): return h.spiel._geht(), 8.0, "nachts zu Fuss")
	await wait(3.0)
	await _foto("nacht_zu_fuss", alle)
	h.spiel.zu_fuss(false)
	await wait(0.5)
	# H3 der Spur folgen
	h._morning()
	h.raetsel._found()
	h.raetsel._done()
	h._choose("d1", "follow")
	await bis(func(): return str(w.modus) == "spur" and h.spiel._geht(), 8.0, "Spur")
	await wait(4.0)
	await _foto("spur", alle)
	w.direkt()
	await bis(func(): return h._card != null, 8.0, "Karte an der Hütte")
	await wait(0.5)
	await _foto("huette")
	# die Hüttentür in der zweiten Nacht
	h.begin(2)
	await wait(1.0)
	h._night_go()
	await wait(0.5)
	h._door_to = 0.0
	h._hut_door.rotation.y = 0.0
	h._beat([0.14, "door", {"open": true}])
	await _film("tuer", [1.5, 4.0])
	# H4 der Wandkasten
	h._morning()
	await bis(func(): return str(w.modus) == "kasten", 8.0, "Kasten")
	await wait(1.0)
	w.stellen(0, 4)
	w.stellen(1, 2)
	await wait(0.5)
	await _foto("kasten", alle)
	var code: String = h.raetsel._solution("k2")
	for i in range(4):
		w.stellen(i, int(code[i]))
	w.oeffnen()
	await wait(0.9)
	await _foto("kasten_offen")
	await bis(func(): return h.raetsel.geloest("k2") and h._card != null, 5.0, "Kasten gelöst")
	h.raetsel._done()
	# H1 ins Hospiz
	h._choose("d2", "back")
	await bis(func(): return str(h.raetsel.active) == "k3" and h._card != null, 8.0, "Schloss am Hospiz")
	h.raetsel._try("k3", h.raetsel._solution("k3"))
	await wait(0.4)
	await _foto("hospiz_karte")
	w.hospiz_start()
	await process_frame
	for i in range(3):
		await _foto("hospiz_los_%d" % (i + 1))
		await process_frame
		await process_frame
	await bis(func(): return str(w.modus) == "hospiz" and h.spiel._geht(), 8.0, "Hospiz")
	await wait(4.0)
	await _foto("halle", alle)
	w._hinstellen(Vector3(0.0, 0, 2.2), Vector3(0, 0, -1))
	await wait(1.5)
	await _foto("treppe")
	w._hinstellen(Vector3(0.0, 0, 4.95), Vector3(0, 0, -1))      # mit dem Rücken an der Haustür
	await wait(1.5)
	await _foto("haustuer_rueckwaerts", alle)
	w._hinstellen(w.START, Vector3(0, 0, -1))
	await wait(0.5)
	await _gehe(0.0, 2.7)
	await _gehe(-1.0, 2.6)
	await _foto("tuer_gaststube")
	await _gehe(-3.4, 2.5)
	await wait(0.5)
	await _foto("gaststube", alle)
	await _gehe(-7.3, 2.45)
	await wait(0.3)
	await _foto("haken")
	w.direkt()
	await bis(func(): return h._card != null, 8.0, "Karte Haken")
	await _foto("haken_karte")
	h.raetsel._done()
	await wait(0.5)
	# der Morgen am Pass
	h._night_go()
	await wait(0.5)
	h._morning()
	await _film("morgen", [2.5, 8.0])
	await wait(0.5)
	await _foto("schluss")
	h.stop()
	DirAccess.remove_absolute(OS.get_user_data_dir().path_join("bergtal_horror.json"))
	print("BILDER FERTIG ", n_ok, " fehlt ", fehlt)
	quit(0 if fehlt.is_empty() else 1)
