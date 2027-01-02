extends SceneTree
## Test «SpaceMouse» im Simulator (scripts/spacemouse.gd, Nr. sim-39), echte Welt, ohne Bild, ohne Gerät:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/spacemouse_test.gd" -- --no-update --no-tour
## Ein nachgeahmtes Hilfsprogramm (Python, über MWSIM_SPACEMOUSE) schickt, was in soll.json steht. Geprüft: ab Werk aus = kein Prozess
## und keine Wirkung; Ansicht fliegen (alle Achsen), Totzone, Tempo, Umkehren, FIT; MENU mit Überspringen; Kopf, Rover, Tasten 1–4;
## Person und Roboter nicht gesteuert; Labor: kreisen, verschieben, Folgen erst nach FIT, auch im Modus «Fahren»; abziehen,
## wieder einstecken, Hilfsprogramm verstummt = alles steht; kein Zugriff, Treiber blockiert, Mausrad gleichzeitig; «Werte kopieren»
## ohne Schlüssel; Controller daneben; Gruppe im Bedienfeld; Einstellungen gemerkt; Texte in fünf Sprachen; Ende beendet den Prozess.
## Mit SM_BILDER=<Ordner> (und Bildschirm) entstehen statt der Bewegungs-Prüfungen Bilder der Gruppe. Ende: «SpaceMouse-Test OK» oder «SCRIPT ERROR: SpaceMouse-Test: …».

const T = preload("res://scripts/i18n.gd")
const SM = preload("res://scripts/spacemouse.gd")
const ATTRAPPE := """import json, os, socket, sys, time
D = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1:]
port, k = int(a[a.index('--port') + 1]), a[a.index('--schluessel') + 1]
open(os.path.join(D, 'lief_%d' % os.getpid()), 'w').close()
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.connect(('127.0.0.1', port))
s.setblocking(False)
n, t0 = 0, time.time()
while time.time() - t0 < 900:
    try:
        d = json.load(open(os.path.join(D, 'soll.json')))
    except (OSError, ValueError):
        time.sleep(0.005)
        continue
    n += 1
    p = {'v': 1, 'k': k, 'n': n, 'z': 'ok', 'a': [0] * 6, 'mn': [-350] * 6, 'mx': [350] * 6, 'b': 0, 'bg': 4099, 'id': '046d:c62b', 'fw': '4.37',
         'treiber': False, 'arten': {'1': 5, '2': 5, '3': 2}, 'rep': 12, 'sys': 'Test 1', 'fassung': '1.0.0', 'fehler': ''}
    p.update(d)
    try:
        if not d.get('stumm'):
            s.send(json.dumps(p).encode())
        while True:
            if json.loads(s.recv(512)).get('op') == 'ende':
                sys.exit(0)
    except OSError:
        pass
    time.sleep(0.01)
"""

var main
var sm
var errs := []
var n_ok := 0
var dir := ""
var soll := {}


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(c: Callable, s := 5.0) -> bool:
	var e := Time.get_ticks_msec() + int(s * 1000.0)
	while Time.get_ticks_msec() < e and not c.call():
		await process_frame
	return c.call()


func setz(d: Dictionary) -> void:
	"""was das nachgeahmte Gerät ab jetzt meldet; wartet, bis es im Simulator ist"""
	soll = d
	var f := FileAccess.open(dir + "/soll.neu", FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()
	DirAccess.rename_absolute(dir + "/soll.neu", dir + "/soll.json")
	if d.get("stumm", false):
		return
	await bis(func(): return _da(d))


func _da(d: Dictionary) -> bool:
	if sm.p.is_empty():
		return false
	var a: Array = d.get("a", [0, 0, 0, 0, 0, 0])
	return sm.p["z"] == d.get("z", "ok") and sm.p["b"] == int(d.get("b", 0)) and sm.p["rep"] == int(d.get("rep", 12)) and sm.p["treiber"] == d.get("treiber", false) \
			and range(6).all(func(i): return sm.p["a"][i] == int(a[i]))


func kappe(i: int, v: int, s := 0.4) -> void:
	var a := [0, 0, 0, 0, 0, 0]
	a[i] = v
	await setz({"a": a})
	await wait(s)
	await setz({})


func druck(bit: int, s := 0.0) -> void:
	await setz({"b": 1 << bit})
	if s > 0.0:
		await wait(s)
	await setz({})


func _initialize() -> void:
	dir = "/tmp/mw_spacemouse_test_%d" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(dir)
	var f := FileAccess.open(dir + "/helfer.py", FileAccess.WRITE)
	f.store_string(ATTRAPPE)
	f.close()
	OS.set_environment("MWSIM_SPACEMOUSE", dir + "/helfer.py")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://simulator_settings.json"))      # ab Werk
	main = load("res://main.tscn").instantiate()
	main.news_popup = false                                     # ein offenes grosses Fenster hält die SpaceMouse an (unten geprüft)
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func liefen() -> int:
	return Array(DirAccess.get_files_at(dir)).filter(func(x): return str(x).begins_with("lief_")).size()


func _kleine_teile() -> void:
	ok("Totzone: innen 0, Rand weich, Anschlag 1", SM.kurve(34, 0.1) == 0.0 and SM.kurve(40, 0.1) > 0.0 and SM.kurve(40, 0.1) < 0.05
			and SM.kurve(350, 0.1) == 1.0 and SM.kurve(-900, 0.3) == -1.0)
	ok("kaputte Pakete werden abgelehnt", SM.norm(null).is_empty() and SM.norm({"v": 1, "z": "ok", "a": [1, 2]}).is_empty()
			and SM.norm({"v": 2, "z": "ok"}).is_empty() and SM.norm({"v": 1, "z": "böse"}).is_empty())
	ok("SpaceMouse als Joypad erkannt, DualSense nicht", SM.ist_guid("030000006D0400002BC6000000000000") and not SM.ist_guid("030000004c050000e60c000000000000"))


func _ansicht() -> void:
	var cam: Camera3D = main.view_cam
	main.set_view(0)
	main._view_preset("free")
	await bis(func(): return not main.fly_tw.is_running())
	var B := cam.global_transform.basis
	for e in [[0, 350, B.x, "rechts"], [0, -350, -B.x, "links"], [1, -350, -B.z, "vor"], [1, 350, B.z, "zurück"], [2, -350, B.y, "hoch"]]:
		var p0 := cam.global_position
		await kappe(e[0], e[1], 0.3)
		var d := cam.global_position - p0
		ok("Ansicht: Kappe %s bewegt die Ansicht %s (%.2f m)" % [e[3], e[3], d.length()], d.length() > 0.3 and d.normalized().dot(e[2]) > 0.95)
	main._view_preset("free")
	await bis(func(): return not main.fly_tw.is_running())
	var r0 := cam.rotation
	await kappe(5, 350, 0.3)
	ok("drehen im Uhrzeigersinn: Blick nach rechts", wrapf(cam.rotation.y - r0.y, -PI, PI) < -0.1)
	r0 = cam.rotation
	await kappe(3, -350, 0.3)
	var runter := cam.rotation.x - r0.x
	ok("nach vorn kippen: Blick nach unten (%.2f)" % runter, runter < -0.05)
	main.sm_ansicht_um = true
	r0 = cam.rotation
	await kappe(3, -350, 0.3)
	ok("umgekehrt: Blick nach oben", cam.rotation.x - r0.x > 0.05)
	main.sm_ansicht_um = false
	var t0 := cam.global_transform
	await kappe(4, 350, 0.3)
	await kappe(0, 30, 0.3)
	ok("seitlich kippen und Bewegung in der Totzone: nichts", cam.global_transform.is_equal_approx(t0))
	main.sm_ansicht_tot = 0.02
	await kappe(0, 30, 0.3)
	ok("kleinere Totzone: jetzt bewegt es sich", not cam.global_transform.is_equal_approx(t0))
	main.sm_ansicht_tot = 0.1
	sm.p = sm.p.merged({"a": [350, 0, 0, 0, 0, 0]}, true)
	sm.p_t = SM.uhr()
	sm.pid = maxi(sm.pid, 1)
	var weg := []
	for k in [0.5, 2.0]:                                      # Tempo genau: zwei gleich lange Schritte
		main.sm_ansicht_tempo = k
		var p1 := cam.global_position
		sm._ansicht(0.05)
		weg.append(cam.global_position.distance_to(p1))
	main.sm_ansicht_tempo = 1.0
	ok("Tempo wirkt (%.3f / %.3f m)" % weg, absf(weg[1] / maxf(weg[0], 0.0001) - 4.0) < 0.05)
	await setz({})
	await druck(1)
	await bis(func(): return main.fly_tw.is_valid() and not main.fly_tw.is_running())
	ok("FIT: Ansicht zurück", cam.global_position.distance_to(Vector3(0.0, main.ground_y(0, 4) + 3.2, 5.0)) < 0.2)
	var ex = main.explore
	ex.set_on(true)
	await wait(0.3)
	var o0: float = ex.orbit
	await kappe(5, 350, 0.3)
	ok("beim Erkunden: kreist um den Mover", absf(ex.orbit - o0) > 0.1)
	await kappe(1, -350, 0.3)
	ok("beim Erkunden: vor = näher", ex.dist < 6.0)
	await druck(1)
	ok("beim Erkunden: FIT", ex.orbit == 0.0 and ex.dist == 6.0)
	ex.set_on(false)


func _menu_und_kopf() -> void:
	main.sm_kopf_an = false
	await druck(0)
	ok("MENU: Ausgeschaltetes wird übersprungen", sm.aktiv() == "ansicht" and sm._hinweis.visible)
	main.sm_kopf_an = true
	await druck(0)
	ok("MENU: Fahren, kurz angezeigt", sm.aktiv() == "kopf" and sm._hinweis.visible and sm._hinweis_l.text == "SpaceMouse: " + T.t("Fahren"))
	await wait(2.4)
	ok("die Anzeige geht wieder weg", not sm._hinweis.visible)
	main.sm_ansicht_an = false
	await druck(0)
	ok("MENU ohne «Ansicht»: bleibt", sm.aktiv() == "kopf")
	main.sm_ansicht_an = true
	main.kopf_selbst = null                                     # die Schritte sollen an MoveEye gehen (mw_cmd)
	var t0: Transform3D = main.view_cam.global_transform
	main.set_mover(false)                                       # Nr. sim-60: ohne Mover sagt sie, was fehlt
	sm._tipp_t = -100.0
	await kappe(1, -350, 0.3)
	ok("«Fahren» ohne Mover: Hinweis", sm._hinweis.visible and sm._hinweis_l.text == T.t("Zum Fahren zuerst den Mover einschalten."))
	main.set_mover(true)
	for e in [[5, 350], [5, -350], [3, 350], [3, -350]]:        # Nr. sim-60: bei «Fahren» bewegt die Kappe den Kopf nie
		main.mw_cmd = {}
		await kappe(e[0], e[1], 0.25)
		ok("«Fahren»: der Kopf bleibt (Achse %d, %d)" % e, main.mw_cmd.is_empty())
	await _ruhig()
	sm.modus = "ansicht"
	sm._tipp_t = -100.0
	var ts: Transform3D = main.view_cam.global_transform
	await halte([24], [0, 0, 0, 0, 0, 350], 0.3)
	ok("SHIFT draussen: die Ansicht bewegt sich wie bisher", not main.view_cam.global_transform.is_equal_approx(ts))
	main.view_cam.global_transform = ts
	sm.modus = "kopf"
	ok("SHIFT draussen: Hinweis CTRL", sm._hinweis.visible and sm._hinweis_l.text == T.t("Zum Fahren CTRL halten."))
	for e in [[5, 350, "right"], [5, -350, "left"], [3, 350, "up"], [3, -350, "down"]]:
		main.mw_cmd = {}
		await halte([23], [0, 0, 0, e[1] if e[0] == 3 else 0, 0, e[1] if e[0] == 5 else 0], 0.25)
		ok("Kopf mit ALT: %s" % e[2], str(main.mw_cmd.get("op", "")) == "look" and str(main.mw_cmd.get("dir", "")) == e[2])
	main.sm_kopf_um = true
	await halte([23], [0, 0, 0, 350, 0, 0], 0.25)
	ok("Kopf umgekehrt: runter", str(main.mw_cmd.get("dir", "")) == "down")
	main.sm_kopf_um = false
	ok("dabei bleibt die Ansicht stehen", main.view_cam.global_transform.is_equal_approx(t0))
	main.set_mover(true)
	await wait(0.2)
	var p0: Vector3 = main.rig.global_position
	var vor: Vector3 = Vector3(-sin(main.rig.rotation.y), 0, -cos(main.rig.rotation.y))
	await kappe(1, -350, 1.0)
	var d: Vector3 = main.rig.global_position - p0
	ok("Rover: vor (%.2f m)" % d.length(), Vector2(d.x, d.z).dot(Vector2(vor.x, vor.z)) > 0.1)
	await wait(0.6)
	var y0: float = main.rig.rotation.y
	await kappe(0, 350, 0.6)
	ok("Rover: seitlich = nach rechts drehen", wrapf(main.rig.rotation.y - y0, -PI, PI) < -0.05)
	await wait(0.6)
	y0 = main.rig.rotation.y
	await kappe(5, 350, 0.6)
	ok("Rover: Kappe nach rechts drehen = der Mover dreht nach rechts (Nr. sim-60)", wrapf(main.rig.rotation.y - y0, -PI, PI) < -0.05)
	sm.modus = "ansicht"                                        # Nr. sim-55: 1–4 gehen immer, nicht nur bei «Kopf»
	for e in [[12, "Licht"], [13, "IR"], [14, "Foto"], [15, "Folgen"]]:
		var l0: bool = main.padmap.light_on
		var i0: bool = main.padmap.ir_on
		main.mw_cmd = {}
		main.padmap.info = ""
		await druck(e[0])
		await process_frame
		var gut: bool = {"Licht": main.padmap.light_on != l0, "IR": main.padmap.ir_on != i0, "Foto": "Foto" in main.padmap.info,
				"Folgen": str(main.mw_cmd.get("op", "")) == "track"}[e[1]]
		ok("Taste %d: %s" % [int(e[0]) - 11, e[1]], gut)
	sm.modus = "kopf"
	main.explore.set_person(true)
	await wait(0.3)
	if main.explore.person_on():
		var f = main.explore.person                             # Nr. sim-57: als Figur von selbst die Belegung «Spiel»
		var q0: Vector3 = f.figur.pos()
		await setz({"a": [0, -350, 0, 0, 0, 0]})
		await wait(1.0)
		ok("als Figur: Belegung «Spiel», schieben = gehen (%.2f m)" % f.figur.pos().distance_to(q0), sm.belegung() == "spiel" and main.rover_pad.command().x > 0.8 and f.figur.pos().distance_to(q0) > 0.3)
		await setz({})
		await wait(0.5)
		ok("als Figur: das Bild der Maus ist da", sm.bild.is_visible_in_tree() and sm.bild.text_von("4") == T.t("Springen"))
		var g0: float = f.regie.yaw
		await setz({"a": [0, 0, 0, 0, 0, 350]})
		await wait(0.4)
		ok("als Figur: drehen = umschauen, sie bleibt stehen", absf(wrapf(f.regie.yaw - g0, -PI, PI)) > 0.1 and main.rover_pad.command() == Vector2.ZERO)
		await setz({})
		var akt0: String = f.tasten.letzte
		await druck(15)
		ok("als Figur: 4 = springen, kein Licht am MoveEye", f.tasten.letzte == "sprung" and akt0 != "sprung")
		await druck(14)
		ok("als Figur: 3 = Aktion", f.tasten.letzte == "klettern")
		f.sachen.menu(true)
		await wait(0.2)
		var w0: String = f.sachen._wahl
		await setz({"a": [0, 350, 0, 0, 0, 0]})
		await wait(0.3)
		ok("Rucksack offen: schieben wählt, sie geht nicht", (f.sachen._wahl != w0) and main.rover_pad.command() == Vector2.ZERO)
		await setz({})
		await setz({"b": 1 << 22})
		await wait(0.2)
		await setz({})
		ok("Rucksack: ESC = zurück", not f.sachen.menu_offen() and main.explore.on)
		if f.camp.knopf.visible:
			await druck(14, 0.8)
			await wait(0.2)
			ok("als Figur: 3 lang = Camp, mit dem Zeiger", f.camp._panel.visible and sm.spiel.zeiger)
			await druck(22)
			await wait(0.1)
			ok("Camp: ESC = zu", not f.camp._panel.visible and main.explore.on)
			f.camp.vorschau_an("zelt") if f.camp.has_method("vorschau_an") else null
		else:
			print("  (hier kein Camp möglich)")
		await druck(22)
		await wait(0.2)
		ok("als Figur: ESC beendet das Erkunden", not main.explore.on)
	else:
		ok("Testaufbau: als Person unterwegs", false)
	main.explore.set_on(false)
	main.set_mover(true)


func _gross() -> void:
	"""ohne Bildschirm gilt das Fenster als minimiert: aus dem kleinen Fenster heraus, sonst füllt das Bild der Maus alles"""
	if main.mini_box != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	root.size = Vector2i(1280, 800)


func _foto_g(name: String) -> void:
	"""nur von Hand: SM_FOTO=<ordner> mit xvfb-run"""
	var o := OS.get_environment("SM_FOTO")
	if o == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(o)
	RenderingServer.render_loop_enabled = true
	for i in range(6):
		await process_frame
	root.get_texture().get_image().save_png(o + "/" + name + ".png")
	RenderingServer.render_loop_enabled = false


func _geschichten() -> void:
	"""Nr. sim-66: in den Geschichten bleibt das Bild der Maus da, MENU lang schaltet es, ESC öffnet die Pause, wenn es nichts zum Zurückgehen gibt"""
	_gross()
	main.sm_bild_an = true
	main.gamen.waehlen("gamen")                                  # so spielt der Besitzer: der Rahmen des Simulators ist weg
	main.spiel_anzeigen = "auto"
	await wait(0.5)
	# Grossvater, Kapitel 1
	var kit = load("res://scripts/kit_abenteuer.gd").ensure(main)
	kit.start({"kapitel": 1, "name": "Test"})
	ok("Grossvater läuft", await bis(func(): return kit.running and kit.phase != "laden", 120.0))
	for i in range(40):                                          # Filme überspringen, bis man selbst spielt
		if kit.phase == "spiel":
			break
		if kit.phase == "film":
			kit.ueberspringen()
		await wait(0.5)
	await wait(1.0)
	ok("Grossvater: man spielt (%s)" % kit.phase, kit.phase == "spiel")
	ok("Grossvater: das Bild der Maus ist da, unter den Anzeigen", sm.bild.is_visible_in_tree() and (sm.bild.get_parent() as CanvasLayer).visible and (sm.bild.get_parent() as CanvasLayer).layer < kit.hud.layer)
	ok("Grossvater: auf ESC steht «Pause»", sm.spiel.text("ESC") == T.t("Pause") and sm.bild._stand.ends_with("|" + T.t("Pause")))
	await _foto_g("grossvater")
	ok("Grossvater: 1 bis 4 = Rennen, Ducken, Aktion, Springen", sm.spiel.rolle() == "kit" and sm.spiel.text("1").begins_with(T.t("Rennen ein")) and sm.spiel.text("2").begins_with(T.t("Ducken"))
			and sm.spiel.text("3") == T.t("Aktion") and sm.spiel.text("4") == T.t("Springen"))
	await setz({"a": [0, -220, 0, 0, 0, 340]})
	await wait(0.6)
	var G: int = SM.Spiel.GERAET
	ok("Grossvater: laufen und lenken gleichzeitig (%.2f, %.2f)" % [Input.get_joy_axis(G, JOY_AXIS_LEFT_Y), Input.get_joy_axis(G, JOY_AXIS_RIGHT_X)],
			Input.get_joy_axis(G, JOY_AXIS_LEFT_Y) < -0.4 and Input.get_joy_axis(G, JOY_AXIS_RIGHT_X) > 0.1)
	await setz({"a": [0, -350, 0, 0, 0, 0]})
	await wait(0.3)
	var geht := Input.get_joy_axis(G, JOY_AXIS_LEFT_Y)
	await setz({"a": [0, -350, 0, 0, 0, 0], "b": 1 << 12})
	await setz({"a": [0, -350, 0, 0, 0, 0]})
	await wait(0.3)
	ok("Grossvater: gerannt wird nur mit 1 (%.2f, %.2f)" % [geht, Input.get_joy_axis(G, JOY_AXIS_LEFT_Y)], geht > -0.96 and Input.get_joy_axis(G, JOY_AXIS_LEFT_Y) < -0.98)
	await setz({"b": 1 << 15})
	ok("Grossvater: 4 gehalten = A gehalten (Springen)", await bis(func(): return main.padmap.raw_btn("a", G), 2.0))
	await setz({})
	await wait(1.5)
	await druck(14)
	ok("Grossvater: 3 = X (Aktion)", await bis(func(): return main.padmap.raw_btn("x", G), 1.0))
	kit.eingabe_geraet = "pad"
	ok("Grossvater: die Hinweise nennen die Tasten der Maus (%s, %s)" % [kit.taste_text("aktion"), kit.taste_text("sprung")], kit.taste_text("aktion") == "3" and kit.taste_text("sprung") == "4"
			and kit.hud._hilfe_text() == T.t(sm.spiel.hilfe("kit")))
	load("res://scripts/pads.gd").maus_vorn = false
	ok("Grossvater: mit dem Controller wie bisher (%s, %s)" % [kit.taste_text("aktion"), kit.taste_text("sprung")], kit.taste_text("aktion") in ["X", "□"] and kit.taste_text("sprung") in ["A", "✕"])
	await wait(0.5)
	main.sm_bild_alles = true                                    # (vier Tasten → alle → aus)
	await setz({"b": 1})                                         # (halten, bis es wirkt: feste Zeiten sind unter Last zu kurz)
	var aus: bool = await bis(func(): return not main.sm_bild_an, 6.0)
	var hinweis: bool = await bis(func(): return sm._hinweis != null and sm._hinweis.is_visible_in_tree() and (sm._hinweis.get_parent() as CanvasLayer).visible, 1.5)
	await setz({})
	await wait(0.3)
	ok("Grossvater: MENU lang = Bild aus, mit Hinweis, keine Pause (%s, %s, %s)" % [aus, hinweis, kit.phase], aus and hinweis and not sm.bild.visible and kit.phase == "spiel")
	await setz({"b": 1})
	await bis(func(): return main.sm_bild_an, 6.0)
	await setz({})
	ok("Grossvater: MENU lang = Bild wieder da", await bis(func(): return sm.bild.is_visible_in_tree() and main.sm_bild_an, 2.0))
	await druck(22)
	ok("Grossvater: ESC = Pause (%s)" % kit.phase, await bis(func(): return kit.phase == "pause", 3.0))
	await wait(0.5)
	await _foto_g("grossvater_pause")
	await druck(22)
	ok("Grossvater: ESC in der Pause = zurück ins Spiel (%s)" % kit.phase, await bis(func(): return kit.phase == "spiel", 3.0))
	await wait(0.4)
	await _escape()
	ok("Grossvater: Taste ESC der Tastatur = Pause", await bis(func(): return kit.phase == "pause", 3.0))
	await _escape()
	ok("Grossvater: Taste ESC nochmals = weiter", await bis(func(): return kit.phase == "spiel", 3.0))
	kit.stop()
	await bis(func(): return not kit.running, 20.0)
	await wait(1.0)
	# Maggie
	var st = main.maggie
	st.control({"do": "reset"})
	st.control({"do": "region", "id": "herbst"})
	ok("Maggie läuft (%s)" % st.phase, await bis(func(): return str(st.phase) == "region" and st.spieler() != null, 200.0))
	await wait(1.5)
	for i in range(40):                                          # Film überspringen, «Los!» wie der Spieler
		if str(st.phase) == "film":
			st._film_skip()
		elif st._card_open():
			for b in st._card.find_children("*", "Button", true, false):
				if b.text == T.t("Los!"):
					b.pressed.emit()
					break
		elif str(st.phase) in st.WALK and i > 4:
			break
		await wait(0.5)
	st._safe_until = main.now() + 100000.0
	ok("Maggie: man spielt (%s)" % st.phase, str(st.phase) in st.WALK and not st._card_open())
	ok("Maggie: das Bild der Maus ist da, unter den Anzeigen", sm.bild.is_visible_in_tree() and (sm.bild.get_parent() as CanvasLayer).visible and (sm.bild.get_parent() as CanvasLayer).layer < 60)
	ok("Maggie: Belegung «Spiel», auf ESC steht «Pause»", sm.belegung() == "spiel" and sm.bild._stand.begins_with("spiel|") and sm.bild._stand.ends_with("|" + T.t("Pause")))
	await _foto_g("maggie")
	await druck(22)
	ok("Maggie: ESC = Pause (%s)" % st.phase, await bis(func(): return str(st.phase) == "pause", 3.0))
	await wait(0.5)
	await druck(22)
	ok("Maggie: ESC in der Pause = zurück ins Spiel (%s)" % st.phase, await bis(func(): return str(st.phase) in st.WALK, 3.0))
	st.stop()
	await wait(1.0)
	main.gamen.waehlen("testen")
	await wait(0.5)
	ok("danach steht das Bild wieder auf seiner alten Ebene", (sm.bild.get_parent() as CanvasLayer).layer == 69 or not sm.bild.visible)


func _anzeige() -> void:
	"""Nr. sim-76: oben in der Mitte steht, was die Kappe bewegt; antippen wechselt wie MENU"""
	main.sm_ansicht_an = true
	main.sm_kopf_an = true
	main.set_mover(true)
	sm.modus = "ansicht"
	await wait(0.2)
	var a = sm.anzeige
	ok("Anzeige: Ansicht leuchtet, Fahren und Kopf stehen daneben (%s, %s)" % [a.aktiv_jetzt, a.liste()], a.is_visible_in_tree() and a.aktiv_jetzt == "ansicht" and a.liste() == ["fahren", "ansicht", "nur_kopf"])
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	a._gui_input(ev)
	await wait(0.1)
	ok("Anzeige angetippt: wie MENU, jetzt Fahren", sm.modus == "kopf" and a.aktiv_jetzt == "fahren")
	a._gui_input(ev)
	await setz({"b": 1 << 23})
	await wait(0.1)
	ok("ALT gehalten: der Kopf leuchtet", a.aktiv_jetzt == "nur_kopf")
	await setz({"b": 1 << 23, "a": [0, 0, 0, 0, 0, 200]})
	await setz({})
	main.padmap.set_menu(true)
	await wait(0.2)
	ok("Menü offen: keine Anzeige", not a.visible)
	main.padmap.set_menu(false)
	await wait(0.2)


func _lenken_teile() -> void:
	"""Nr. sim-76: beim Laufen lenken, weich bis direkt, bei hohem Tempo weitere Kurven"""
	var S = SM.Spiel
	ok("Lenken: in der Totzone nichts, links und rechts gleich", S.lenken(0.05, 2.0, 0.5) == 0.0 and is_equal_approx(S.lenken(0.8, 2.0, 0.5), -S.lenken(-0.8, 2.0, 0.5)))
	ok("Lenken: direkt dreht stärker als weich", S.lenken(0.6, 2.0, 1.0) > S.lenken(0.6, 2.0, 0.5) and S.lenken(0.6, 2.0, 0.5) > S.lenken(0.6, 2.0, 0.0) and S.lenken(0.6, 2.0, 0.0) > 0.0)
	var AC = load("res://scripts/actor.gd")
	ok("Neigung: in die Kurve, höchstens 10°, im Stehen keine", AC.kurve_neigung(5.0, 2.0) > 0.0 and is_equal_approx(AC.kurve_neigung(5.0, 2.0), -AC.kurve_neigung(5.0, -2.0))
			and AC.kurve_neigung(40.0, 9.0) <= deg_to_rad(10.01) and AC.kurve_neigung(0.2, 9.0) == 0.0)
	ok("Lenken: je schneller, desto weiter die Kurve", S.lenken(1.0, 10.0, 0.5) < S.lenken(1.0, 2.0, 0.5) * 0.7)


func _figur() -> void:
	"""Nr. sim-76: als Figur laufen und drehen gleichzeitig, 1 bis 4 = Rennen, Ducken, Aktion, Springen"""
	_lenken_teile()
	main.set_mover(true)
	main.explore.set_on(true)
	main.explore.set_person(true)
	ok("Testaufbau: als Figur unterwegs", await bis(func(): return sm.spiel.figur() != null and sm.spiel.figur().ok(), 20.0))
	await wait(1.0)
	var f = sm.spiel.figur()
	ok("Belegung der Figur", sm.spiel.rolle() == "frei" and sm.spiel.text("1") == T.t("Rennen ein") and sm.spiel.text("2") == T.t("Ducken")
			and sm.spiel.text("3").begins_with(T.t("Aktion")) and sm.spiel.text("4") == T.t("Springen") and sm.spiel.text("FIT") == T.t("Ansicht zurück"))
	var p0: Vector3 = f.figur.pos()
	var y0: float = f.regie.yaw
	await setz({"a": [0, 0, 0, 0, 0, 300]})
	await wait(1.0)
	ok("nur drehen: umschauen, sie steht (%.2f m)" % f.figur.pos().distance_to(p0), f.figur.pos().distance_to(p0) < 0.15 and absf(angle_difference(f.regie.yaw, y0)) > 0.3)
	await setz({"a": [0, -300, 0, 0, 0, 0]})
	await wait(1.0)
	y0 = f.regie.yaw
	p0 = f.figur.pos()
	await setz({"a": [0, -220, 0, 0, 0, 340]})               # stärker gedreht als geschoben: früher blieb sie stehen
	await wait(0.5)
	var p1: Vector3 = f.figur.pos()
	await wait(1.0)
	ok("laufen und drehen: sie läuft weiter (%.2f m) und die Richtung dreht (%.2f)" % [f.figur.pos().distance_to(p1), angle_difference(f.regie.yaw, y0)],
			f.figur.pos().distance_to(p1) > 0.3 and angle_difference(y0, f.regie.yaw) < -0.3)
	ok("Anzeige als Figur: Gehen leuchtet", sm.anzeige.is_visible_in_tree() and sm.anzeige.aktiv_jetzt == "gehen")
	await setz({"a": [0, -300, 0, 0, 0, 0]})
	await setz({"a": [0, -300, 0, 0, 0, 0], "b": 1 << 12})
	await setz({"a": [0, -300, 0, 0, 0, 350]})
	await wait(1.2)
	ok("rennen und nach rechts drehen: sie neigt sich nach rechts (%.1f°)" % rad_to_deg(f.actor.body_root.rotation.z), f.actor.body_root.rotation.z < -0.01 and f.actor.body_root.rotation.z > -0.18)
	await setz({"a": [0, -300, 0, 0, 0, 0]})
	await wait(1.0)
	ok("geradeaus: wieder aufrecht (%.1f°)" % rad_to_deg(f.actor.body_root.rotation.z), absf(f.actor.body_root.rotation.z) < 0.02)
	var schnell: float = f.speed_now()
	ok("1: sie rennt (%.1f m/s)" % schnell, sm.spiel.rennt() and f.run and schnell > 2.2 and sm.spiel.text("1") == T.t("Rennen aus"))
	await setz({"a": [0, -300, 0, 0, 0, 0], "b": 1 << 12})
	await setz({"a": [0, -300, 0, 0, 0, 0]})
	await wait(1.0)
	ok("1 nochmals: wieder gehen (%.1f m/s)" % f.speed_now(), not sm.spiel.rennt() and f.speed_now() < schnell)
	await setz({"a": [0, -300, 0, 0, 0, 0], "b": 1 << 12})
	await setz({})
	ok("angehalten: das Rennen ist aus", await bis(func(): return not sm.spiel.rennt(), 3.0))
	await druck(13)
	await wait(0.2)
	ok("2: geduckt (%s)" % f.haltung, f.haltung == "geduckt")
	await druck(13)
	await druck(13)
	await wait(0.3)
	var kl: Array = []
	f.tasten.aktion_haken.append(func(id): kl.append(id); return false)
	await druck(14)
	await druck(15)
	f.tasten.aktion_haken.pop_back()
	ok("3 = Aktion, 4 = Springen %s" % str(kl), kl == ["klettern", "sprung"])
	await wait(1.0)
	await kappe(5, 300, 0.6)
	await druck(1)
	await wait(0.4)
	ok("FIT: die Ansicht wieder hinter der Figur", absf(angle_difference(f.regie.yaw, float(f.actor.heading))) < 0.3)
	main.explore.set_person(false)
	main.explore.set_on(false)
	await wait(0.3)


func _escape() -> void:
	for an in [true, false]:
		var e := InputEventKey.new()
		e.keycode = KEY_ESCAPE
		e.physical_keycode = KEY_ESCAPE
		e.pressed = an
		Input.parse_input_event(e)
		await process_frame
		await process_frame


func _flackern() -> void:
	"""Nr. sim-60: als Figur blendete der ruhige Bildschirm (erkunden_ruhe.gd) das Bild der Maus alle 0,25 s für ein Bild aus. Gezählt wird
	nach allen anderen Teilen, was in jedem Bild wirklich gezeichnet würde: ab dem Wechsel zur Figur, mit und ohne Bewegung"""
	_gross()
	await wait(0.3)
	var z := Zaehler.new()
	z.sm = sm
	z.process_priority = 5000
	root.add_child(z)
	main.explore.set_person(false)
	await wait(0.5)
	main.explore.set_person(true)
	await bis(func(): return sm.spiel.figur() != null)
	z.an = true
	sm.zeigen("Test", 6.0)
	await wait(1.5)
	await kappe(5, 200, 1.5)
	z.an = false
	var vb: Vector2 = root.get_visible_rect().size
	ok("Testaufbau: der ruhige Bildschirm ist an, das Fenster gross (%d × %d)" % [vb.x, vb.y], main.explore.person.ruhe.an and vb.x > 1000.0)
	ok("Wechsel zur Figur: das Bild der Maus flackert nicht (%d von %d Bildern weg)" % [z.weg, z.n], z.n > 5 and z.weg == 0)
	ok("ebenso der Hinweis (%d weg)" % z.hinweis_weg, z.hinweis_weg == 0)
	z.queue_free()
	main.explore.set_person(false)
	main.explore.set_on(false)


class Zaehler extends Node:
	var sm
	var an := false
	var n := 0
	var weg := 0
	var hinweis_weg := 0

	func _process(_dt: float) -> void:
		if an and sm.da():
			n += 1
			weg += 0 if sm.bild.is_visible_in_tree() else 1
			hinweis_weg += 0 if sm._hinweis.is_visible_in_tree() else 1


func _controller() -> void:
	"""der Controller (hier: im Browser) geht daneben weiter"""
	var ex = main.explore
	var bt := []
	bt.resize(18)
	bt.fill(0.0)
	var e := Time.get_ticks_msec() + 500
	while Time.get_ticks_msec() < e:
		ex.rp_ax = [0.0, 0.0, 0.0, -1.0]
		ex.rp_bt = bt
		ex.rp_t = main.now()
		await process_frame
	ok("Controller daneben: der rechte Stick fährt weiter", main.padmap.drive_cmd().x > 0.8 and main.rover_pad.command().x > 0.8)
	ex.rp_t = -100.0
	ex.rp_ax = []
	await process_frame


func _ruhe() -> void:
	"""Nr. sim-87: eingesteckt und in Ruhe (auch mit Ruhewerten) bekommt MoveEye keinen Auftrag für den Kopf, auch nicht auf dem Weg
	über den Browser: dort meldet sich die SpaceMouse als Controller, und MoveEye schickte ihre Ruhewerte als Stick"""
	var ks = main.kopf_selbst
	main.kopf_selbst = null
	main.mw_cmd = {}
	await setz({"a": [60, -60, 50, 60, 50, -60]})
	await wait(0.8)
	ok("in Ruhe mit Ruhewerten: kein Auftrag an den Kopf", main.mw_cmd.is_empty())
	await setz({})
	var bt := []
	bt.resize(17)
	bt.fill(0.0)
	for e in [["3Dconnexion SpaceMouse Pro", true], ["046d-c62b-SpaceMouse Pro", true], ["DualSense Wireless Controller", false]]:
		main.mw_cmd = {}
		main.explore.rp_t = -100.0
		var ende := Time.get_ticks_msec() + 800
		while Time.get_ticks_msec() < ende:
			main.control({"action": "pad", "ax": [0.45, 0.0, 0.0, 0.0], "bt": bt, "name": e[0]})
			await process_frame
		ok("Browser meldet «%s»: %s" % [e[0], "zählt nicht als Stick" if e[1] else "dreht den Kopf wie bisher"],
				main.mw_cmd.is_empty() == e[1] and main.padmap.rp_on() != e[1])
	main.explore.rp_t = -100.0
	main.explore.rp_ax = []
	main.mw_cmd = {}
	main.kopf_selbst = ks
	await process_frame


func _labor() -> void:
	main.roboter.open()
	await wait(0.6)
	var l = main.roboter
	ok("Labor: immer die Ansicht, auch wenn «Fahren» gewählt ist", sm.modus == "kopf" and sm.aktiv() == "ansicht")
	await kappe(1, -350, 0.3)
	ok("Labor: die Kappe fährt ohne Taste", sm.belegung() == "laufroboter")
	await druck(0)
	ok("Labor: MENU wechselt zwischen Roboter und Ansicht", sm.modus == "kopf" and sm.belegung() == "ansicht" and sm.stick() == "ansicht")
	var y0: float = l.yaw
	await kappe(5, 350, 0.3)
	ok("Labor: drehen = kreisen, die Kamera folgt weiter", absf(l.yaw - y0) > 3.0 and l.follow)
	var z0: Vector3 = l.target
	await kappe(0, 350, 0.3)
	ok("Labor: schieben = verschieben, die Kamera folgt nicht mehr", l.target.distance_to(z0) > 0.05 and not l.follow)
	var d0: float = l.dist
	await kappe(1, -350, 0.3)
	ok("Labor: vor = näher", l.dist < d0)
	await setz({"a": [350, -350, -350, 350, 350, 350]})
	await wait(0.3)
	ok("Labor: mit MENU auf «Ansicht» wird der Roboter nicht gesteuert", l.manual == Vector3.ZERO and l.steu.out == Vector3.ZERO and not l.steu.koerper)
	await setz({})
	await druck(0)
	ok("Labor: MENU nochmals: wieder Laufroboter", sm.belegung() == "laufroboter" and sm.stick() == "fahren")
	var kopf: bool = main.sm_kopf_an
	main.sm_kopf_an = false
	await kappe(1, -350, 0.3)
	ok("Labor ohne «Steuern»: die Kappe bewegt nur die Ansicht", sm.stick() == "ansicht" and l.steu.out == Vector3.ZERO)
	main.sm_kopf_an = kopf
	await druck(1)
	ok("Labor: FIT, die Kamera folgt wieder", l.follow and l.yaw == -35.0 and l.pitch == 22.0)
	main.sm_ansicht_an = false
	y0 = l.yaw
	await kappe(5, 350, 0.2)
	ok("Labor mit «Ansicht» aus: nichts", l.yaw == y0)
	main.sm_ansicht_an = true
	l.close()
	await wait(0.2)


func halte(bits: Array, a: Array, s: float) -> void:
	"""Tasten halten und dazu die Kappe bewegen, danach alles loslassen"""
	var b := 0
	for i in bits:
		b |= 1 << i
	await setz({"b": b})
	await setz({"b": b, "a": a})
	await wait(s)
	await setz({})


func lang(bit: int) -> void:
	await setz({"b": 1 << bit})
	await wait(0.7)
	await setz({})


func _ruhig() -> void:
	await bis(func(): return main.fly_tw == null or not main.fly_tw.is_valid() or not main.fly_tw.is_running(), 3.0)


func _von() -> Vector2:
	"""wo die Ansicht steht, vom Mover aus: (nach rechts, nach vorn), Länge 1"""
	var d: Vector3 = main.view_cam.global_position - main.rig.global_position
	var g: float = main.rig.rotation.y
	return Vector2(Vector3(cos(g), 0, -sin(g)).dot(d), Vector3(-sin(g), 0, -cos(g)).dot(d)).normalized()


func _belegung_ansicht() -> void:
	"""Nr. sim-55: T, F, R, ROLL, ROT, ALT, CTRL, ESC, MENU lang, Unterbruch"""
	sm.modus = "ansicht"
	main.explore.set_on(false)
	main.set_mover(true)
	main.set_view(0)
	await wait(0.3)
	var cam: Camera3D = main.view_cam
	for e in [[5, false, Vector2(0, 1), "F: von vorne"], [5, true, Vector2(0, -1), "F lang: von hinten"], [4, false, Vector2(1, 0), "R: von rechts"], [4, true, Vector2(-1, 0), "R lang: von links"]]:
		if e[1]:
			await lang(e[0])
		else:
			await druck(e[0])
		await _ruhig()
		var blick: Vector3 = (main.rig.global_position - cam.global_position).normalized()
		ok("%s (%s)" % [e[3], _von()], _von().dot(e[2]) > 0.99 and (-cam.global_transform.basis.z).dot(blick) > 0.9)
	await druck(8)
	await _ruhig()
	ok("ROLL: 90° weiter (%s)" % _von(), absf(_von().y) > 0.95)
	await druck(2)
	await _ruhig()
	ok("T: von oben", (-cam.global_transform.basis.z).y < -0.98)
	await druck(1)
	await _ruhig()
	await druck(26)
	var r0 := cam.rotation
	await kappe(5, 350, 0.3)
	ok("ROT: Drehen gesperrt", sm.sperre and cam.rotation.is_equal_approx(r0))
	var p0 := cam.global_position
	await kappe(0, 350, 0.3)
	ok("ROT: schieben geht weiter", cam.global_position.distance_to(p0) > 0.2)
	await druck(26)
	ok("ROT nochmals: wieder frei", not sm.sperre)
	await druck(23)
	ok("ALT kurz: Kopfkamera", main.view_mode == 1)
	await druck(23)
	ok("ALT nochmals: freie Ansicht", main.view_mode == 0)
	main.kopf_selbst = null
	main.mw_cmd = {}
	var h0: float = main.mast_h
	var t0 := cam.global_transform
	await halte([23], [0, 0, 0, 0, 0, 350], 0.3)
	ok("ALT halten: der Kopf dreht, die Ansicht bleibt, kein Wechsel der Kamera", str(main.mw_cmd.get("dir", "")) == "right" and cam.global_transform.is_equal_approx(t0) and main.view_mode == 0 and main.mast_h == h0)
	await halte([23], [0, 0, 120, 0, 0, 0], 0.4)
	ok("ALT und leichtes Drücken: die Stange bleibt", main.mast_h == h0)
	main.set_mast(1.5)
	await halte([23], [0, 0, -350, 0, 0, 0], 0.5)
	var h1: float = main.mast_h
	ok("ALT und hochziehen: Stange höher (%.2f m)" % h1, h1 > 1.6)
	await halte([23], [0, 0, 350, 0, 0, 0], 0.5)
	ok("ALT und runterdrücken: Stange tiefer (%.2f m)" % main.mast_h, main.mast_h < h1 - 0.1)
	main.set_mast(h0)
	p0 = main.rig.global_position
	t0 = cam.global_transform
	await setz({"b": 1 << 25})
	await setz({"b": 1 << 25, "a": [0, -350, 0, 0, 0, 0]})
	await wait(0.6)
	ok("CTRL halten: der Mover fährt, die Ansicht bleibt", main.rig.global_position.distance_to(p0) > 0.05 and cam.global_transform.is_equal_approx(t0) and sm.stick_name() == T.t("Fahren"))
	await setz({"a": [0, -350, 0, 0, 0, 0]})
	ok("CTRL losgelassen, Kappe noch vorn: er steht, die Ansicht fliegt", sm.fahren() == Vector2.ZERO and sm.stick() == "ansicht")
	await setz({})
	await halte([25], [0, 0, 0, 0, 0, 0], 0.1)
	await setz({"b": 1 << 25, "a": [0, -350, 0, 0, 0, 0]})
	await setz({"stumm": true})
	await wait(0.8)
	ok("CTRL gehalten und das Hilfsprogramm verstummt: steht", sm.fahren() == Vector2.ZERO and sm._seit.is_empty())
	await setz({"b": 1 << 25, "a": [0, -350, 0, 0, 0, 0]})
	ok("… und wieder da: CTRL zählt erst neu gedrückt", sm.fahren() == Vector2.ZERO)
	await setz({})
	main.sm_kopf_an = false
	await halte([25], [0, -350, 0, 0, 0, 0], 0.3)
	ok("CTRL ohne den Schalter: Hinweis, nichts fährt", sm._hinweis.visible and "einschalten" in sm._hinweis_l.text)
	main.sm_kopf_an = true
	main.explore.set_on(true)
	await wait(0.2)
	await druck(5)
	ok("beim Erkunden: F = von vorne", absf(absf(main.explore.orbit) - PI) < 0.1)
	await druck(2)
	ok("beim Erkunden: T = von oben", main.explore.view == "top")
	await druck(1)
	ok("beim Erkunden: FIT = wieder dahinter", main.explore.view == "chase" and main.explore.orbit == 0.0)
	await druck(22)
	ok("ESC: Erkunden beendet", not main.explore.on)
	await druck(22)
	await wait(0.2)
	ok("ESC, wenn nichts zu beenden ist: das Menü", main.padmap.menu and sm.belegung() == "spiel")
	await setz({"b": 1 << 22})
	await wait(0.2)
	await setz({})
	ok("ESC im Menü: zu", await bis(func(): return not main.padmap.menu, 2.0))
	main.mehr.tour.start()
	await wait(0.3)
	if main.mehr.tour.active:
		var s0: int = main.mehr.tour.i
		await druck(1)
		ok("Rundgang: FIT = weiter", main.mehr.tour.i == s0 + 1)
		await druck(22)
		await wait(0.1)
		ok("Rundgang: ESC = später", not main.mehr.tour.active)
	else:
		ok("Testaufbau: Rundgang läuft", false)
	ok("Bild der Maus: sichtbar ab Werk, zuerst nur vier Tasten und die Kappe", sm.bild.visible and sm.bild.klein() and sm.bild.size.y < 0.5 * SM.Bild.GR.y * sm.bild.k)
	await lang(0)
	await process_frame
	ok("MENU lang: alle Tasten", sm.bild.visible and main.sm_bild_alles and not sm.bild.klein() and "sm_bild_alles" in main.KEEP)
	await lang(0)
	ok("MENU lang: Bild aus, gemerkt, kein Wechsel", not sm.bild.visible and not main.sm_bild_an and sm.modus == "ansicht" and "sm_bild_an" in main.KEEP)
	await lang(0)
	ok("MENU lang: Bild wieder an, vier Tasten", sm.bild.visible and sm.bild.klein())
	var ohne := SM.TASTEN.values().filter(func(n): return SM.Bild.gruppe(n) == "")
	ok("jede Taste gehört zu einer Gruppe mit Farbe %s" % str(ohne), ohne.is_empty() and SM.Bild.GRUPPEN.keys().all(func(g): return SM.Bild.FARBEN.has(g)))
	await _anzeige()


func _eigene() -> void:
	var f = sm.fenster
	sm._w["belegung"].pressed.emit()
	await wait(0.2)
	ok("Fenster «Eigene Belegung» offen", f.offen() and f.bel == "ansicht")
	var t0: Transform3D = main.view_cam.global_transform
	var l0: bool = main.padmap.light_on
	await druck(13)
	await kappe(0, 350, 0.2)
	ok("Fenster offen: die Taste wählt nur ihren Platz, die Kappe bewegt nichts", f.platz == "2" and main.padmap.light_on == l0 and main.view_cam.global_transform.is_equal_approx(t0))
	f.setze("stange_hoch")
	ok("Funktion gewählt, gespeichert", main.sm_tasten == {"ansicht": {"2": "stange_hoch"}} and "sm_tasten" in main.KEEP and sm.bel.funktion("laufroboter", "2") == "gang")
	f.waehle("MENU")
	ok("MENU ist fest", f._w["liste"].get_child_count() == 0)
	f.waehle("R")
	f.platz = "R_lang"
	f.setze("")
	ok("lang auf «nichts»: die Taste wirkt sofort", not sm.bel.hat_lang("ansicht", "R"))
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.position = f.maus.mitte_von("FIT") * f.maus.k
	f.maus._gui_input(ev)
	ok("Taste im Bild angetippt", f.platz == "FIT")
	f.close()
	await wait(0.1)
	main.set_mast(1.0)
	await setz({"b": 1 << 13})
	await wait(0.4)
	await setz({})
	ok("eigene Belegung wirkt: Stange höher, solange gedrückt (%.2f m)" % main.mast_h, main.mast_h > 1.15)
	main.sm_tasten = {"ansicht": {"2": "quatsch"}}
	ok("Unbekanntes in den Einstellungen: Standard", sm.bel.funktion("ansicht", "2") == "ir")
	f.open()
	f.setze("foto")
	f._w["standard"].pressed.emit()
	ok("Zurück auf Standard", main.sm_tasten.is_empty())
	f.close()
	await wait(0.1)
	var fehlt := []
	for b in sm.bel.STANDARD:
		for p in sm.bel.STANDARD[b]:
			if not p in sm.bel.PLAETZE or not sm.bel.gibt_es(b, sm.bel.STANDARD[b][p]):
				fehlt.append(b + " " + p)
	ok("jede Standard-Funktion steht in der Liste %s" % str(fehlt), fehlt.is_empty())


func _spiel() -> void:
	"""Nr. sim-56: in Menüs, Spielen und Geschichten wie ein normaler Controller"""
	var G: int = SM.Spiel.GERAET
	sm.modus = "ansicht"
	main.set_mover(true)
	await setz({})
	ok("ohne Spiel: kein gedachter Controller", not sm.spiel.aktiv() and not G in SM.Pads.geraete())
	main.padmap.set_menu(true)
	await wait(0.2)
	ok("Menü offen: Belegung «Spiel», der Controller erscheint noch nicht von selbst", sm.belegung() == "spiel" and not G in SM.Pads.geraete())
	var f0 := root.gui_get_focus_owner()
	await setz({"a": [0, 350, 0, 0, 0, 0]})
	await wait(0.3)
	ok("Kappe schieben: wählt im Menü", G in SM.Pads.geraete() and root.gui_get_focus_owner() != null and root.gui_get_focus_owner() != f0)
	await setz({"a": [0, 350, 0, 0, 0, 200]})
	await wait(0.1)
	ok("schieben und etwas drehen: nur der linke Stick", Input.get_joy_axis(G, JOY_AXIS_LEFT_Y) > 0.5 and Input.get_joy_axis(G, JOY_AXIS_RIGHT_X) == 0.0)
	await setz({"a": [0, 0, 0, 0, 0, 350]})
	await wait(0.1)
	ok("drehen: nur der rechte Stick, nach rechts", Input.get_joy_axis(G, JOY_AXIS_RIGHT_X) > 0.5 and Input.get_joy_axis(G, JOY_AXIS_LEFT_Y) == 0.0)
	await setz({"b": 1 << 14})
	await wait(0.1)
	ok("3 = L2", main.padmap.raw_btn("l2", G))
	await setz({})
	await wait(0.1)
	var kb := Button.new()                                     # FIT drückt den gewählten Knopf
	kb.text = "x"
	var zahl := [0, 0, 0]
	kb.pressed.connect(func(): zahl[0] += 1)
	main.ui_root.add_child(kb)
	await wait(0.1)
	kb.grab_focus()
	await setz({"b": 1 << 1})
	await wait(0.2)
	await setz({})
	ok("FIT = OK: der gewählte Knopf wird genau einmal gedrückt", zahl[0] == 1)
	kb.queue_free()
	var karte := VBoxContainer.new()                           # eine Karte mit zwei Antworten
	for i in [1, 2]:
		var b := Button.new()
		b.text = "Antwort"
		b.pressed.connect(func(): zahl[i] += 1)
		karte.add_child(b)
	main.ui_layer.add_child(karte)
	var zeigt := func(): main.padmap.karten_tick(karte, [], Callable())
	process_frame.connect(zeigt)
	await wait(0.2)
	await setz({"b": 1 << 13})
	await wait(0.2)
	ok("bei einer Entscheidung: 2 = Antwort 2, nicht auch noch Y", zahl == [1, 0, 1] and not main.padmap.raw_btn("y", G))
	await setz({})
	process_frame.disconnect(zeigt)
	karte.queue_free()
	await wait(0.2)
	await setz({"b": 1 << 13})
	await wait(0.1)
	ok("ohne Karte: 2 = Y", main.padmap.raw_btn("y", G))
	await setz({"stumm": true})
	await bis(func(): return not sm.da(), 5.0)
	await wait(0.1)
	ok("Unterbruch: alles losgelassen, der Controller ist weg", not Input.is_joy_button_pressed(G, JOY_BUTTON_Y) and not G in SM.Pads.geraete())
	await setz({})
	await druck(22)
	await wait(0.2)
	if main.padmap.menu:
		await setz({"b": 1 << 22})
		await wait(0.2)
		await setz({})
	_gross()
	await wait(0.3)
	main.open_map()
	await wait(0.4)
	ok("Karte offen: die Kappe bewegt einen Zeiger", sm.spiel.zeiger_noetig() and sm.spiel.zeiger and not G in SM.Pads.geraete() and not main.padmap.menu)
	var o0: Vector2 = sm.spiel.ort
	await kappe(0, 350, 0.2)
	ok("Zeiger nach rechts", sm.spiel.ort.x > o0.x + 40.0 and absf(sm.spiel.ort.y - o0.y) < 1.0)
	var kx: Button = null                                      # auf das × der Karte zeigen und klicken
	for b in main.karte.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and str(b.text) in ["×", "✕"]:
			kx = b
	ok("Testaufbau: die Karte hat ein ×", kx != null)
	if kx != null:
		sm.spiel.ort = kx.get_global_rect().get_center() - Vector2(6, 0)
		await kappe(0, 60, 0.05)
		await setz({"b": 1 << 1})
		await wait(0.1)
		await setz({})
		await wait(0.1)
	ok("FIT klickt dort, wo der Zeiger steht", not main.karte.visible and not sm.spiel.zeiger)
	main.open_map()
	await wait(0.2)
	await druck(22)
	await wait(0.2)
	ok("ESC schliesst die Karte", not main.karte.visible)
	main.patrol.edit = "points"
	await wait(0.1)
	var n0: int = main.patrol.points.size()
	main._view_preset("top")
	await _ruhig()
	sm.spiel.ort = Vector2(500, 400)
	await setz({"b": 1 << 1})
	await wait(0.1)
	await setz({})
	await wait(0.2)
	ok("Patrouille: FIT setzt einen Punkt (%d → %d)" % [n0, main.patrol.points.size()], main.patrol.points.size() == n0 + 1)
	await druck(22)
	ok("Patrouille: ESC beendet das Setzen", main.patrol.edit == "")
	main.patrol.points.resize(n0)
	ok("ESC = zurück: Menü zu, danach wieder die Ansicht", await bis(func(): return not main.padmap.menu) and sm.belegung() == "ansicht" and not G in SM.Pads.geraete())


func _roboter() -> void:
	"""Nr. sim-55: Laufroboter, Vierbeiner Pro und Fahrzeug im Labor"""
	main.roboter.open()
	var l = main.roboter
	l.set_variante("k4")
	await wait(1.5)
	ok("Laufroboter: Belegung von selbst", sm.belegung() == "laufroboter")
	await druck(12)
	await wait(0.5)
	ok("1: Gehen ein", l.bew.mode == "gang" and l.manual.y > 0.0)
	await druck(12)
	ok("1 nochmals: Gehen aus", l.bew.mode != "gang" and l.manual == Vector3.ZERO)
	await druck(15)
	ok("4: Power-Mode ein", l.power and l.model.power)
	await druck(15)
	ok("4: Power-Mode aus", not l.power and not l.model.power)
	var g0: String = l.bew.gang
	await druck(13)
	ok("2: nächste Gangart", l.bew.gang != g0)
	await druck(13, 0.8)
	ok("2 lang: vorherige Gangart", l.bew.gang == g0)
	await druck(14)
	ok("3: kein Spezialkönnen beim Vierbeiner, nichts geschieht", l.bew.mode == "")
	await druck(15, 0.8)
	await wait(0.5)
	ok("4 lang: Grösse 2 ×", l.groesse == 2.0 and l.model.g == 2.0)
	await druck(15, 0.8)
	await druck(15, 0.8)
	await wait(0.5)
	ok("4 lang: nach 4 × wieder 1 ×", l.groesse == 1.0 and l.model.g == 1.0)
	for e in [[2, "oben"], [4, "seite"], [5, "frei"], [8, "roboter"], [8, "frei"]]:
		await druck(e[0])
		ok("Ansicht «%s»" % e[1], l.view == e[1])
	await druck(23)
	ok("ALT kurz: Pause", l.paused)
	await druck(23)
	ok("ALT nochmals: weiter", not l.paused)
	await druck(12, 0.8)
	await wait(1.0)
	var c0: Vector3 = l.model.com()
	await setz({"a": [0, -350, 0, 0, 0, 0]})
	await wait(2.5)
	ok("Kappe ohne Taste: er läuft vor (%.2f m)" % l.model.com().distance_to(c0), l.steu.out.y > 0.5 and l.bew.mode == "gang" and l.model.com().distance_to(c0) > 0.05 and sm.stick() == "fahren")
	await setz({"b": 1 << 23})
	var ay: float = l.yaw
	await setz({"b": 1 << 23, "a": [0, 0, 0, 0, 0, 350]})
	await wait(1.0)
	ok("ALT gehalten: umschauen, er steht", l.steu.out == Vector3.ZERO and l.bew.mode != "gang" and sm.stick() == "ansicht" and absf(l.yaw - ay) > 3.0 and not l.paused)
	await setz({})
	await wait(0.3)
	ok("ALT losgelassen: keine Pause", not l.paused)
	await setz({"b": 1 << 24})
	await setz({"b": 1 << 24, "a": [0, 0, -350, 0, 0, 0]})
	await wait(2.0)
	ok("SHIFT: der Körper hebt sich (%s)" % l.steu.k_off, l.steu.koerper and l.steu.k_off.y > 0.005)
	await setz({"b": 1 << 24, "a": [0, 0, 0, 350, 0, 0]})
	await wait(1.0)
	ok("SHIFT und kippen: der Körper neigt sich (%s)" % l.steu.k_rot, l.steu.k_rot.y < -1.0)
	await setz({})
	ok("SHIFT losgelassen: zurück zur Mitte und aus", await bis(func(): return not l.steu.koerper, 6.0))
	l.steu.aktion("koerper")
	ok("Körper verschieben ein (aus dem Menü)", l.steu.koerper)
	await druck(22)
	ok("ESC: Stopp", await bis(func(): return not l.steu.koerper, 6.0))
	l.set_variante("kp")
	await wait(2.0)
	var arm = l.bew.arm
	var b0: Vector2 = arm.blick
	await halte([25], [0, 0, 0, 0, 0, -350], 0.5)
	ok("Vierbeiner Pro, CTRL: Blick nach links (%s)" % arm.blick, arm.blick.x > b0.x + 5.0 and not l.paused)
	var ah0: float = float(arm._sv("ah")["cmd"])
	await halte([25], [0, 0, -350, 0, 0, 0], 0.8)
	ok("Vierbeiner Pro, CTRL und hochziehen: Arm höher (%.0f° → %.0f°)" % [ah0, float(arm._sv("ah")["cmd"])], float(arm._sv("ah")["cmd"]) > ah0 + 10.0)
	l.set_variante("q4")
	await wait(1.5)
	ok("Fahrzeug: Belegung von selbst", sm.belegung() == "fahrzeug")
	g0 = l.bew.gang
	await druck(14)
	ok("3: nächste Lenkart", l.bew.gang != g0)
	await druck(13, 0.8)
	ok("2 lang: vorherige Lenkart", l.bew.gang == g0)
	var v0: float = l.bew.tempo
	await druck(13)
	var v1: float = l.bew.tempo
	await druck(12)
	ok("2 und 1: Tempo höher und tiefer (%.2f, %.2f, %.2f)" % [v0, v1, l.bew.tempo], v1 > v0 and l.bew.tempo < v1)
	c0 = l.model.com()
	await halte([], [0, -350, 0, 0, 0, 0], 1.5)
	ok("Kappe ohne Taste: das Fahrzeug fährt (%.2f m)" % l.model.com().distance_to(c0), l.model.com().distance_to(c0) > 0.2)
	await wait(1.5)
	c0 = l.model.com()
	await wait(0.5)
	ok("losgelassen: es steht (%.3f m)" % l.model.com().distance_to(c0), l.model.com().distance_to(c0) < 0.02)
	await druck(12, 0.8)
	await wait(0.3)
	ok("1 lang: neu hingestellt", l.model.com().distance_to(c0) > 0.1)
	l.set_variante("8")
	await wait(1.0)
	l.close()
	await wait(0.2)


func _stoerungen() -> void:
	sm.modus = "ansicht"
	var cam: Camera3D = main.view_cam
	main.set_mover(false)
	main.set_view(0)
	await setz({"a": [350, 0, 0, 0, 0, 0]})
	await wait(0.2)
	await setz({"z": "kein_geraet"})
	await process_frame
	var t0 := cam.global_transform
	await wait(0.4)
	ok("abgezogen: nichts läuft weiter", cam.global_transform.is_equal_approx(t0) and sm.zeile().begins_with(T.t("Keine SpaceMouse Pro gefunden.").left(8)))
	main.open_map()
	await setz({"a": [350, 0, 0, 0, 0, 0]})
	t0 = cam.global_transform
	await wait(0.3)
	ok("unter einem grossen Fenster (Karte) bewegt sich nichts", main.karte.visible and cam.global_transform.is_equal_approx(t0))
	main.karte.visible = false
	await kappe(0, 350, 0.2)
	ok("wieder eingesteckt: geht weiter", not cam.global_transform.is_equal_approx(t0))
	await setz({"a": [350, 0, 0, 0, 0, 0]})
	await setz({"stumm": true})
	await bis(func(): return SM.uhr() - sm.p_t > SM.FRISCH_S, 5.0)      # ab dem letzten Paket gemessen: nach einem Ruckler liegt noch eines bereit
	await process_frame
	t0 = cam.global_transform
	await wait(0.3)
	ok("Hilfsprogramm verstummt: nach 0,5 s steht alles", cam.global_transform.is_equal_approx(t0) and not sm.da())
	await setz({"rep": 0, "treiber": true})
	ok("Treiber blockiert: Meldung mit Abhilfe", "blockiert der Treiber" in sm.warnung() and "3Dx" in sm.warnung())
	await setz({"rep": 0})
	ok("noch nichts gekommen, kein Treiber: nur «Kappe bewegen»", sm.warnung() == T.t("Bitte Kappe bewegen."))
	await setz({"z": "kein_zugriff"})
	await process_frame
	ok("kein Zugriff: Meldung, auch kurz auf dem Bildschirm", sm.warnung() != "" and sm._hinweis.visible)
	await setz({})
	await _einrichten()
	_rad(4)
	await process_frame
	ok("Mausrad allein: gezählt, keine Meldung", sm.rad_n == 4 and sm.rad_mit == 0 and sm.warnung() == "")
	await setz({"a": [0, 0, 0, 200, 0, 0]})
	for i in range(4):
		_rad(1)
		await process_frame
	ok("Mausrad gleichzeitig mit der Kappe: Meldung", sm.rad_mit >= 3 and "Mausrad" in sm.warnung())
	await setz({"a": [12, -34, 0, 0, 0, 0], "b": 4097, "bg": 4099, "treiber": true})
	var k: String = sm.kopie()
	ok("Werte kopieren: Kennung, Achsen mit Bereich, Tasten, Treiber, Mausrad, Paketarten, Fassung, System", ["046d:c62b", "X=12 min=-350 max=350", "RZ=0",
			"T=MENU, 1", "T_alle=MENU, FIT, 1", "3Dx=ja", "Rad=8 Rad_mit_Kappe=4", "\"3\":2", "Hilfe=1.0.0", "FW=4.37", "Test 1", str(main.VERSION)].all(func(x): return x in k))
	ok("… ohne Schlüssel und Rechnername", not sm._k in k and (OS.get_environment("HOSTNAME") == "" or not OS.get_environment("HOSTNAME") in k))
	await setz({})


func _knopf(text: String) -> Button:
	var e = sm.einr
	for b in e.win.find_children("*", "Button", true, false) if e.win != null else []:
		if b.text == T.t(text):
			return b
	return null


func _neu(regel := "") -> void:
	"""von vorn: keine Regel (oder diese), noch nicht gefragt"""
	var e = sm.einr
	e.close()
	e.gefragt = false
	e._offen = false
	e._stand_t = -100.0
	DirAccess.remove_absolute(e.datei)
	if regel != "":
		var f := FileAccess.open(e.datei, FileAccess.WRITE)
		f.store_string(regel)
		f.close()


func _einrichten() -> void:
	"""Linux ohne Leserecht (Nr. sim-48): ein Ersatz für pkexec schreibt nur auf, was verlangt wurde"""
	var e = sm.einr
	e.linux = true
	e.datei = dir + "/regel"
	e.pkexec = dir + "/pkexec"
	e.projekt_pc = dir + "/gibt_es_nicht"
	var gut := "# x\n" + "\n".join(PackedStringArray(e.REGEL)) + "\n"
	var f := FileAccess.open(e.pkexec, FileAccess.WRITE)
	f.store_string("#!/bin/sh\nd=%s\nprintf '%%s\\n' \"$#\" \"$1\" \"$2\" > $d/arg\nprintf '%%s' \"$3\" > $d/befehl\nread c < $d/code\nif [ $c = 0 ]; then cp $d/gut $d/regel; fi\nexit $c\n" % dir)
	f.close()
	OS.execute("chmod", ["755", e.pkexec])
	f = FileAccess.open(dir + "/gut", FileAccess.WRITE)
	f.store_string(gut)
	f.close()
	var code := func(c: int):
		var g := FileAccess.open(dir + "/code", FileAccess.WRITE)
		g.store_string("%d\n" % c)
		g.close()
	_neu()
	await setz({"z": "kein_zugriff"})
	ok("Einrichten: das Fenster fragt von selbst", await bis(func(): return e.win_id == "frage") and _knopf("Einrichten") != null and _knopf("Später") != null and _knopf("×") != null)
	ok("Einrichten: ohne Klick passiert nichts", not FileAccess.file_exists(dir + "/arg") and e.pid < 0)
	ok("Einrichten: die falsche Meldung «nächstes Update» ist weg", await bis(func(): return sm.warnung() != "") and not "Update" in sm.warnung() and "einrichten" in sm.warnung())
	_knopf("Später").pressed.emit()
	await setz({})
	await setz({"z": "kein_zugriff"})
	await wait(0.3)
	ok("Später: Fenster zu, fragt in diesem Start nicht nochmals, der Knopf in der Gruppe bleibt", e.win_id == "" and not FileAccess.file_exists(dir + "/arg") and e.noetig())
	sm._malen(true)
	ok("Knopf «SpaceMouse einrichten» in der Gruppe", sm._w["einrichten"].visible)
	code.call(126)
	sm._w["einrichten"].pressed.emit()
	_knopf("Einrichten").pressed.emit()
	ok("abgebrochen: Meldung, nichts geändert", await bis(func(): return e.win_id == "ergebnis" and e.noetig()) and not FileAccess.file_exists(e.datei))
	var arg := FileAccess.get_file_as_string(dir + "/arg").split("\n")
	ok("verlangt wird genau der feste Befehl", arg[0] == "3" and arg[1] == "/bin/sh" and arg[2] == "-c" and FileAccess.get_file_as_string(dir + "/befehl") == e.befehl())
	var ziel := dir + "/rules.d"                                 # der feste Befehl wirklich ausgeführt, nur an einem anderen Ort
	DirAccess.make_dir_recursive_absolute(dir + "/bin")
	f = FileAccess.open(dir + "/bin/udevadm", FileAccess.WRITE)
	f.store_string("#!/bin/sh\necho \"$*\" >> %s/udev\n" % dir)
	f.close()
	OS.execute("chmod", ["755", dir + "/bin/udevadm"])
	var bf: String = e.befehl().replace("/etc/udev/rules.d", ziel)
	var aus := []
	f = FileAccess.open(dir + "/befehl.sh", FileAccess.WRITE)      # (OS.execute geht über eine Shell und würde $ ersetzen, create_process nicht)
	f.store_string("PATH=%s/bin:$PATH\n%s" % [dir, bf])
	f.close()
	var rc := OS.execute("/bin/sh", [dir + "/befehl.sh"], aus, true)
	ok("der Befehl läuft durch (%d %s)" % [rc, " ".join(PackedStringArray(aus))], bf != e.befehl() and rc == 0)
	e.datei = ziel + "/70-moveeye-spacemouse.rules"
	e._stand_t = -100.0
	aus = []
	OS.execute("stat", ["-c", "%a", e.datei], aus)
	ok("er schreibt genau eine Datei mit der richtigen Regel (644) und meldet nur die SpaceMouse neu", e.stand() == "gut" and DirAccess.get_files_at(ziel).size() == 1
			and str(aus[0]).strip_edges() == "644" and FileAccess.get_file_as_string(dir + "/udev") == "control --reload-rules\ntrigger --subsystem-match=hidraw\ntrigger --subsystem-match=input --property-match=ID_MODEL_ID=c62b\n")
	OS.execute("rm", ["-r", "--", ziel, dir + "/bin"])
	e.datei = dir + "/regel"
	_neu()
	code.call(1)
	e.fragen()
	_knopf("Einrichten").pressed.emit()
	await wait(0.1)
	ok("misslungen: Meldung", await bis(func(): return e.win_id == "ergebnis" and e.noetig()))
	code.call(0)
	await bis(func(): return sm.frisch())                        # (der Rechner von GitHub stockt manchmal länger als 0,5 s)
	e.fragen()
	_knopf("Einrichten").pressed.emit()
	ok("während Linux fragt: Hinweis aufs Passwort-Fenster", e.win_id == "laeuft")
	await bis(func(): return e._fertig_t > 0.0)
	await setz({})
	ok("eingerichtet: die SpaceMouse geht, Knopf weg", await bis(func(): return e.win_id == "ergebnis") and not e.noetig() and sm.warnung() == "")
	_neu(gut)
	await setz({"z": "kein_zugriff"})
	await wait(0.3)
	ok("eingerichtet, noch kein Recht: nur neu einstecken, kein Fenster", e.win_id == "" and "einstecken" in sm.warnung() and not e.noetig())
	_neu(e.REGEL[0])
	await setz({})
	await wait(0.3)
	ok("alte Regel von Hand: Knopf für den Mauszeiger, kein Fenster von selbst", e.noetig() and e.win_id == "" and "Mauszeiger" in sm.warnung())
	_neu()
	e.projekt_pc = e.pkexec
	await setz({"z": "kein_zugriff"})
	await wait(0.3)
	ok("Simulator-PC des Projekts: kein Fenster, es kommt mit dem Update", e.win_id == "" and not e.noetig() and "Update" in sm.warnung())
	await setz({})
	_neu()
	e.projekt_pc = dir + "/gibt_es_nicht"
	e.pkexec = dir + "/fehlt"
	await setz({"z": "kein_zugriff"})
	await wait(0.3)
	ok("ohne pkexec: kein Fenster, Verweis auf die Anleitung", e.win_id == "" and "LIESMICH" in sm.warnung())
	await setz({})
	_neu()
	e.linux = false
	await setz({"z": "kein_zugriff"})
	await wait(0.3)
	ok("Windows: wie bisher", e.win_id == "" and "3Dconnexion" in sm.warnung() and not sm._w["einrichten"].is_visible_in_tree())
	await setz({})


func _rad(n: int) -> void:
	for i in range(n):
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_WHEEL_UP
		ev.pressed = true
		sm._input(ev)


func _einstellungen() -> void:
	var ids := ["sm_ansicht_an", "sm_ansicht_tempo", "sm_ansicht_tot", "sm_ansicht_um", "sm_kopf_an", "sm_kopf_tempo", "sm_kopf_tot", "sm_kopf_um", "sm_bild_an"]
	var C: Array = main.controls.filter(func(c): return c.id in ids)
	ok("neun Regler in Mover › Controller › SpaceMouse", C.size() == 9 and C.all(func(c): return c.group == "Mover" and c.extra["sub"] == "Controller" and c.extra["usub"] == "SpaceMouse"))
	ok("die drei Schalter stehen zuoberst und nicht in «Feineinstellungen»", C.slice(0, 3).map(func(c): return c.id) == ["sm_ansicht_an", "sm_kopf_an", "sm_bild_an"]
			and C.slice(0, 3).all(func(c): return not c.extra.get("expert", false)))
	ok("alle werden gespeichert", ids.all(func(i): return i in main.KEEP))
	var z: Label = sm._w["zeile"]
	var gleich := true
	for e in main.ui_items:
		if e[1] in ["Ansicht: Tempo", "Kopf und Rover: Totzone"]:
			gleich = gleich and e[-1] == z.get_parent()
	ok("Zeile «Gerät erkannt» und «Werte kopieren» stehen in derselben Gruppe", gleich and sm._w["knopf"].get_parent() == z.get_parent())
	var texte := ["Aus: Schalte oben eine Funktion ein.", "Das Hilfsprogramm für die SpaceMouse fehlt im Simulator-Ordner.", "Hilfsprogramm startet …",
			"Das Hilfsprogramm startet nicht, neuer Versuch folgt.", "Keine SpaceMouse Pro gefunden. Bitte mit dem USB-Kabel anschliessen.", "Gerät erkannt: %s",
			"Schieben", "Drehen", "Tasten:", "Aktiv: %s", "Ansicht", "Fahren", "Zum Fahren CTRL halten.", "Zum Fahren zuerst den Mover einschalten.", "Bitte Kappe bewegen.",
			"Bitte Kappe bewegen. Bleibt alles auf 0, blockiert der Treiber.", "Werte kopieren", "Kopiert"]
	for dat in ["spacemouse_einrichten", "spacemouse_belegung", "spacemouse_bild", "spacemouse_fenster", "spacemouse_spiel"]:
		for tx in FileAccess.get_file_as_string("res://scripts/%s.gd" % dat).split("T.t(\"").slice(1):
			texte.append(tx.get_slice("\"", 0))
	for b in sm.bel.FUNKTIONEN:
		texte.append_array(sm.bel.FUNKTIONEN[b].map(func(x): return x[1]))
	texte.append_array(C.map(func(c): return c.label))
	for lng in ["fr", "it", "rm", "en"]:
		var fehlt := texte.filter(func(x): return T.lookup(x, lng) == "" or (T.lookup(x, lng) == x and x.length() > 12))
		ok("Texte %s: %s" % [lng, str(fehlt)], fehlt.is_empty())


func _bilder() -> void:
	var o := OS.get_environment("SM_BILDER")
	DirAccess.make_dir_recursive_absolute(o)
	main._apply_simple()
	await setz({"a": [12, -180, 0, 0, 40, 210], "b": 4096, "treiber": true})
	RenderingServer.render_loop_enabled = false                  # nur die Bilder selbst zeichnen (mit --fixed-fps 60)
	main.set_hour(12.0) if main.has_method("set_hour") else null
	await wait(0.5)
	if OS.get_environment("SM_NUR") == "spiel":
		await _bilder_spiel(o)
		return
	if OS.get_environment("SM_NUR") == "maus":
		await _bilder_maus(o)
		return
	_rad(4)
	var z: Label = sm._w["zeile"]
	for g in [["pc", Vector2i(1600, 900)], ["handy", Vector2i(390, 844)]]:
		root.size = g[1]
		for stil in ["classic", "apple", "kacheln"]:
			main.set_stil(stil)
			await wait(0.4)
			if g[0] == "handy":
				main.handy._panel(true)                       # Mehr › Alle Einstellungen
			else:
				main.show_panel(true)
			await wait(0.4)
			var zu: Array = []                                    # Karte, Teil und Gruppe darüber aufklappen, von aussen nach innen
			var n: Node = z
			while n != null and n != main.ui_root:
				if n is Control and not n.visible:
					zu.push_front(n)
				n = n.get_parent()
			for x in zu:
				var kn: Array = x.get_parent().get_children().filter(func(c): return c is Button)
				if not x.visible and not kn.is_empty():
					kn[0].pressed.emit()
				x.visible = true
				await wait(0.2)
			await wait(0.8)
			n = z
			while n != null:
				if n is ScrollContainer:
					n.ensure_control_visible(sm._w["knopf"])
				n = n.get_parent()
			sm.zeigen("SpaceMouse: " + sm.name_von("kopf"), 5.0)
			await wait(0.6)
			RenderingServer.render_loop_enabled = true
			for i in range(5):
				await process_frame
			root.get_texture().get_image().save_png("%s/%s_%s.png" % [o, g[0], stil])
			RenderingServer.render_loop_enabled = false
			print("  Bild ", g[0], " ", stil)
	await setz({})
	await _bilder_maus(o)


func _bilder_spiel(o: String) -> void:
	"""Nr. sim-56 und sim-57: die Belegung «Spiel» im Menü und als Figur, der Zeiger auf der Karte"""
	root.size = Vector2i(1600, 900)
	main.set_stil("kacheln")
	await wait(1.0)
	main.padmap.set_menu(true)
	await _foto(o + "/spiel_menue.png")
	main.padmap.set_menu(false)
	main.explore.set_person(true)
	await wait(1.0)
	await _foto(o + "/spiel_figur.png")
	main.sm_bild_alles = true
	await _foto(o + "/spiel_figur_alles.png")
	main.sm_bild_alles = false
	await setz({"a": [0, -300, 0, 0, 0, 0], "b": 1 << 12})
	await setz({"a": [0, -300, 0, 0, 0, 320]})
	RenderingServer.render_loop_enabled = false
	await wait(1.5)
	RenderingServer.render_loop_enabled = true
	for i in range(3):
		await process_frame
	root.get_texture().get_image().save_png(o + "/spiel_kurve.png")
	RenderingServer.render_loop_enabled = false
	await setz({})
	main.explore.set_on(false)
	main.sm_kopf_an = true
	main.set_mover(true)
	await _foto(o + "/welt.png")
	main.gamen.waehlen("gamen")                                 # so spielt der Besitzer
	main.explore.set_on(true)
	main.explore.set_person(true)
	await wait(1.5)
	await _foto(o + "/gamen_figur.png")
	main.explore.set_person(false)
	main.explore.set_on(false)
	main.gamen.waehlen("testen")
	main.roboter.open()
	await wait(1.0)
	await _foto(o + "/labor.png")
	main.roboter.close()
	main.open_map()
	await wait(0.6)
	await kappe(0, 200, 0.3)
	await _foto(o + "/spiel_karte.png")
	main.karte.visible = false


func _foto(datei: String) -> void:
	await wait(0.5)
	RenderingServer.render_loop_enabled = true
	for i in range(5):
		await process_frame
	root.get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false
	print("  Bild ", datei.get_file())


func _bilder_maus(o: String) -> void:
	"""Nr. sim-55: das Bild der Maus über der Ansicht und im Labor, das Fenster «Eigene Belegung»"""
	main.sm_kopf_an = true
	sm._hinweis_bis = 0.0
	sm.rad_t = -100.0
	for g in [["pc", Vector2i(1600, 900)], ["klein", Vector2i(1024, 700)], ["handy", Vector2i(390, 844)]]:
		root.size = g[1]
		main.set_stil("kacheln")
		if main.handy != null and main.handy.has_method("_panel"):
			main.handy._panel(false)
		await wait(1.0)
		await _foto("%s/maus_%s.png" % [o, g[0]])
		sm.fenster.open()
		sm.fenster.waehle("R")
		await _foto("%s/fenster_%s.png" % [o, g[0]])
		sm.fenster.close()
		await wait(0.2)
		main.roboter.open()
		await wait(0.8)
		await setz({"b": 1 << 25})
		await _foto("%s/labor_%s.png" % [o, g[0]])
		await setz({})
		main.roboter.close()
		await wait(0.3)


func _run() -> void:
	setz({"stumm": true})
	RenderingServer.render_loop_enabled = OS.get_environment("SM_BILDER") == ""
	root.size = Vector2i(1280, 800)
	await wait(2.0)
	main.eco_idle = false
	await bis(func(): return main.spacemouse != null, 60.0)
	sm = main.spacemouse
	main.set_scene("camping")
	await wait(2.0)
	main.clear_obstacles()
	_kleine_teile()
	ok("ab Werk: beide aus, kein Hilfsprogramm, keine Wirkung", not main.sm_ansicht_an and not main.sm_kopf_an and liefen() == 0 and not sm.laeuft()
			and sm.fahren() == Vector2.ZERO and sm.aktiv() == "")
	_einstellungen()
	main.sm_ansicht_an = true
	await setz({})
	ok("eingeschaltet: Hilfsprogramm läuft, Gerät erkannt", await bis(func(): return sm.da(), 15.0) and "046d:c62b" in sm.zeile())
	if OS.get_environment("SM_BILDER") != "":                    # nur Bilder (von Hand, mit Bildschirm)
		await _bilder()
	elif OS.get_environment("SM_NUR") == "ruhe":
		main.sm_kopf_an = true
		await _ruhe()
	elif OS.get_environment("SM_NUR") == "figur":
		await _ansicht()
		await _figur()
		await _roboter()
	elif OS.get_environment("SM_NUR") == "geschichten":
		await _geschichten()
	else:
		await _ansicht()
		await _menu_und_kopf()
		await _controller()
		await _ruhe()
		await _labor()
		await _belegung_ansicht()
		await _eigene()
		await _roboter()
		await _spiel()
		await _figur()
		await _flackern()
		await _geschichten()
		await _stoerungen()
	var pid: int = sm.pid
	main.sm_ansicht_an = false
	main.sm_kopf_an = false
	ok("beide aus: Hilfsprogramm beendet", await bis(func(): return not OS.is_process_running(pid) and not sm.laeuft(), 4.0))
	main.sm_kopf_an = true
	sm._retry_t = -100.0
	await bis(func(): return sm.da(), 15.0)
	pid = sm.pid
	sm.ende()
	ok("der Simulator endet: Hilfsprogramm beendet, kein neuer Start", await bis(func(): return not OS.is_process_running(pid), 3.0) and not sm.gewollt())
	for f in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir + "/" + f)
	DirAccess.remove_absolute(dir)
	if errs.is_empty():
		print("SpaceMouse-Test OK (%d)" % n_ok)
	else:
		print("SCRIPT ERROR: SpaceMouse-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
