extends SceneTree
## Test «Liste und Ruhig ab Werk» (Nr. sim-61), echter Simulator, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/ruhig_start_test.gd" -- --no-update --no-tour
## Geprüft: Werte ab Werk, die drei Stufen (besuch_stufe.gd), eigene Werte ehrlich angezeigt, die Umstellung kommt genau einmal, die Wahl bleibt
## beim nächsten Start, Messungen / Geschichten / Spiele rechnen mit denselben Werten wie bis Sim 3.146.0, höchstens 4 Besucher aufs Mal und gut
## halb so viel Besuch (gezählt), der Schalter im einfachen Menü direkt unter der Szene und am Handy.
## Mit RUHIG_BILDER=<Ordner> (und Bildschirm) entstehen nur die Bilder vom Start.
## Ende: «Ruhig-Start-Test OK» oder «SCRIPT ERROR: Ruhig-Start-Test: …».

const DATEIEN := ["simulator_settings.json", "statisten.json"]
var S: GDScript
var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool, dazu = null) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was + ("" if dazu == null else " " + str(dazu)))
		print("  FEHLER ", was, "" if dazu == null else " " + str(dazu))


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func lies(datei: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string("user://" + datei))
	return d if d is Dictionary else {}


func starte(einst = null, statisten = null) -> void:
	"""ein Start des Simulators; null = Dateien bleiben, {} = ohne Datei"""
	if main != null:
		main.queue_free()
		await wait(0.5)
	for i in 2:
		var d = [einst, statisten][i]
		if d is Dictionary:
			DirAccess.remove_absolute(ProjectSettings.globalize_path("user://" + DATEIEN[i]))
			if not d.is_empty():
				var f := FileAccess.open("user://" + DATEIEN[i], FileAccess.WRITE)
				f.store_string(JSON.stringify(d))
				f.close()
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	await wait(2.0)
	main.eco_idle = false
	for _i in 200:
		if main.kids != null:
			break
		await wait(0.1)


func werte() -> Array:
	return [main.visit_rate, main._perf_orig.get("max_visitors", main.max_visitors), main.statisten.menge["frei"]]


func gueltig() -> Array:
	return [S.tempo(main), S.hoechstens(main), S.menge(main)]


func setz(id: String, v) -> void:
	main.control({"action": "set", "id": id, "value": v})


func _initialize() -> void:
	_run.call_deferred()


func _messungen() -> void:
	"""dieselben Werte wie bis Sim 3.146.0, egal welche Stufe"""
	var alt := [1.0, 12, "normal"]
	for st in ["ruhig", "belebt", "normal"]:
		S.setzen(main, st)
		main.testrun.running = true
		ok("%s: Testlauf wie bisher" % st, gueltig() == alt and S.passt(main, "bbq"), gueltig())
		main.testrun.running = false
		main.pruef.running = true
		ok("%s: Prüfstand wie bisher" % st, gueltig() == alt, gueltig())
		main.pruef.running = false
		main.dataset.busy = true
		ok("%s: Trainingsbilder wie bisher" % st, gueltig() == alt, gueltig())
		main.dataset.busy = false
		main.maggie.running = true
		ok("%s: Geschichte wie bisher" % st, gueltig() == alt, gueltig())
		main.maggie.running = false
		var rs: String = main.game.round_state
		main.game.round_state = "play"
		ok("%s: Spielrunde wie bisher" % st, gueltig() == alt, gueltig())
		main.game.round_state = rs
		main.stories.lapse = true
		ok("%s: Nacht im Zeitraffer wie bisher" % st, gueltig() == alt, gueltig())
		main.stories.lapse = false
		main.auto_visitors = false
		ok("%s: Erkennungstest von aussen (Besuch aus) wie bisher" % st, gueltig() == alt, gueltig())
		main.auto_visitors = true
	S.setzen(main, "ruhig")
	main.visit_rate = 2.5
	main.testrun.running = true
	ok("eigene Werte gelten im Testlauf wie bisher", gueltig() == [2.5, 4, "wenig"], gueltig())
	main.testrun.running = false
	S.setzen(main, "ruhig")
	# keine Stelle liest die Werte an besuch_stufe.gd vorbei
	var erlaubt := ["besuch_stufe.gd", "main_einstellungen.gd", "main_start.gd"]
	for f in DirAccess.get_files_at("res://scripts"):
		if not f.ends_with(".gd") or f in erlaubt:
			continue
		for z in FileAccess.get_file_as_string("res://scripts/" + f).split("\n"):
			var c: String = z.get_slice("#", 0)
			if ("visit_rate" in c or "max_visitors" in c) and not ("var " in c or "\"" in c or "float(vp[" in c or "int(vp[" in c):
				ok("%s liest die Werte direkt" % f, false, z.strip_edges())


func _zaehlen(st: String, n: int) -> Array:
	"""n Mal «es ist Zeit für Besuch» auf dem Campingplatz, der Platz ist jedes Mal leer -> [Besuche je Zeit gegenüber heute, meiste aufs Mal]"""
	S.setzen(main, st)
	main.statisten._mode = "frei"
	var kam := 0
	var meiste := 0
	for i in n:
		for v in main.visitors.get_children():
			main.visitors.remove_child(v)
			v.free()
		main.next_auto = -1.0
		main._life()
		kam += 1 if main.visitors.get_child_count() > 0 else 0
		meiste = maxi(meiste, main.visitors.get_child_count())
	return [float(kam) / n * main.visit_rate, meiste]


func _besuch() -> void:
	main.set_scene("camping")
	await wait(0.5)
	main.set_process(false)
	main.set_hour(12.0)
	var no := _zaehlen("normal", 400)
	var ru := _zaehlen("ruhig", 400)
	var be := _zaehlen("belebt", 400)
	print("    Besuche (Anteil × Tempo, meiste aufs Mal): ruhig %s · normal %s · belebt %s" % [ru, no, be])
	ok("Ruhig: gut halb so viel Besuch wie heute", ru[0] / no[0] > 0.42 and ru[0] / no[0] < 0.7, ru[0] / no[0])
	ok("Belebt: mehr Besuch als heute", be[0] / no[0] > 1.2, be[0] / no[0])
	S.setzen(main, "ruhig")
	main.clear_visitors()
	await wait(0.3)
	var meiste := 0
	for i in 150:                                          # niemand geht: es füllt sich bis zur Grenze
		main.next_auto = -1.0
		main._life()
		main.menschen._next_plan = -1.0
		main.menschen._plan_tick(main.now())
		meiste = maxi(meiste, main.visitors.get_child_count())
	ok("Ruhig: nie mehr als 4 aufs Mal, aber jemand kommt", meiste >= 3 and meiste <= 4, meiste)
	for w in ["cows", "sheep_flock", "boar_group", "m_familie", "m_gespraech"]:
		main.clear_visitors()
		await wait(0.1)
		main.visit(w)
		S.kuerzen(main, w, 0)
		ok("Ruhig: %s höchstens 4" % w, main.visitors.get_child_count() in [2, 3, 4], main.visitors.get_child_count())
	main.clear_visitors()
	main.set_process(true)
	main.set_jahrestag(200)                                # Sommer: im Bergtal wohnen dann Kühe und Murmeltiere
	for w in ["bergtal", "ferienpark"]:
		main.set_scene(w)
		await wait(4.0)
		print("    %s: %d da, davon zählen %d" % [w, main.visitors.get_child_count(), S.da(main)])
		ok("Ruhig: in %s hat Besuch Platz" % w, S.da(main) < 4, S.da(main))


func _menue() -> void:
	var ids: Array = main.controls.map(func(c): return c.id)
	var i := ids.find("besuch_stufe")
	ok("der Schalter steht direkt nach der Szene", i == ids.find("scene") + 1 and main.controls[i].group == "Szene", i)
	ok("… auch im einfachen Menü", "besuch_stufe" in main.SIMPLE_IDS)
	main.show_panel(true)
	main.ui_simple = true
	main._apply_simple()
	var ob: OptionButton = main.ui_rows["besuch_stufe"]
	ok("… im Bedienfeld", ob != null and ob.item_count == 4)
	setz("besuch_stufe", "belebt")
	main._sync_ui()
	ok("… zeigt Belebt", ob.get_item_metadata(ob.selected) == "belebt")
	setz("besuch_stufe", "eigen")
	ok("«eigene Werte» wählen ändert nichts", werte() == [1.5, 18, "belebt"], werte())
	setz("visit_rate", 2.0)
	main._sync_ui()
	ok("einzeln verstellt: «eigene Werte», nichts überschrieben", ob.get_item_metadata(ob.selected) == "eigen" and werte() == [2.0, 18, "belebt"], werte())
	setz("besuch_stufe", "normal")
	setz("auto", false)
	ok("Besuch von selbst aus: «eigene Werte»", S.anzeige(main) == "eigen")
	setz("besuch_stufe", "normal")
	ok("Normal = genau die alten Werte, Besuch wieder an", werte() == [1.0, 12, "normal"] and main.auto_visitors, werte())
	var h: float = main.hour()
	setz("besuch_stufe", "ruhig")
	main._sync_ui()
	ok("der Regler «Wie oft» zeigt Ruhig genau und verstellt nichts", is_equal_approx(main.ui_rows["visit_rate"].value, 0.6) and S.anzeige(main) == "ruhig", main.ui_rows["visit_rate"].value)
	ok("die Uhr bleibt", absf(main.hour() - h) < 0.05)
	main._lite_apply(true)
	ok("Lite: Ruhig bleibt Ruhig", S.anzeige(main) == "ruhig" and S.hoechstens(main) == 4)
	setz("besuch_stufe", "belebt")
	ok("Lite: Belebt gewählt, höchstens 6 aufs Mal", S.anzeige(main) == "belebt" and S.hoechstens(main) == 6 and main.max_visitors == 6, [S.anzeige(main), S.hoechstens(main)])
	main._lite_apply(false)
	ok("nach Lite gilt die Wahl", werte() == [1.5, 18, "belebt"] and main.max_visitors == 18, werte())


func _handy() -> void:
	root.size = Vector2i(390, 844)
	await wait(1.0)
	ok("Handy-Ansicht", main.handy != null and main.handy.on)
	for stil in ["apple", "kacheln", "classic"]:
		main.set_stil(stil)
		S.setzen(main, "normal")
		await wait(0.3)
		main.handy._sheet("scene")
		await wait(0.3)
		var g: Control = main.handy.sheet_body.find_child("besuch_stufe", true, false)
		var b: Array = g.find_children("*", "BaseButton", true, false) if g != null else []
		ok("Handy %s: drei Knöpfe bei der Szenen-Wahl" % stil, b.size() == 3, b.size())
		if b.size() == 3:
			b[0].pressed.emit()
			ok("Handy %s: Ruhig getippt" % stil, S.anzeige(main) == "ruhig")
	main.handy.close()


func _bilder(o: String) -> void:
	DirAccess.make_dir_recursive_absolute(o)
	await starte({}, {})
	for g in [["pc", Vector2i(1600, 900)], ["handy", Vector2i(390, 844)]]:
		root.size = g[1]
		await wait(1.5)
		if g[0] == "pc":
			main.show_panel(true)
			for c in main.controls:
				if c.id == "besuch_stufe":
					var n: Node = main.ui_rows[c.id]
					while n != null and n != main.ui_root:
						if n is Control and n.has_meta("card"):
							main.UI.set_open(n, true)
						n = n.get_parent()
			await wait(0.5)
		await _foto("%s/start_%s.png" % [o, g[0]])
		if g[0] == "pc":
			var sc: Node = main.ui_rows["jahr_tag"]
			while not sc is ScrollContainer:
				sc = sc.get_parent()
			sc.ensure_control_visible(main.ui_rows["jahr_tag"])
			await _foto(o + "/start_pc_szene.png")
		if g[0] == "handy":
			main.handy._sheet("scene")
			await _foto(o + "/start_handy_szene.png")


func _foto(datei: String) -> void:
	await wait(0.6)
	RenderingServer.render_loop_enabled = true
	for i in 6:
		await process_frame
	root.get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false
	print("  Bild ", datei.get_file())


func _run() -> void:
	RenderingServer.render_loop_enabled = false
	root.size = Vector2i(1440, 860)
	if not ResourceLoader.exists("res://scripts/besuch_stufe.gd"):
		print("SCRIPT ERROR: Ruhig-Start-Test: besuch_stufe.gd fehlt")
		quit(1)
		return
	S = load("res://scripts/besuch_stufe.gd")
	if OS.get_environment("RUHIG_BILDER") != "":
		await _bilder(OS.get_environment("RUHIG_BILDER"))
		quit(0)
		return
	# 1. neues Gerät
	await starte({}, {})
	ok("neu: Liste", main.ui_stil == "apple" and main.UI.apple and not main.UI.kacheln, main.ui_stil)
	ok("neu: Ruhig (0.6 ×, höchstens 4, wenige im Hintergrund)", S.anzeige(main) == "ruhig" and werte() == [0.6, 4, "wenig"], werte())
	ok("neu: es ist Tag", absf(main.hour() - 12.0) < 0.5 and not main.is_dark(), main.hour())
	_messungen()
	_menue()
	await _handy()
	root.size = Vector2i(1440, 860)
	await wait(0.5)
	await _besuch()
	# 2. altes Gerät mit gespeichertem Klassisch und den alten Werten: einmal Liste und Ruhig
	await starte({"ui_stil": "classic", "visit_rate": 1.0, "max_visitors": 12, "auto_visitors": true, "map_size": 260.0, "ui_icons_pick": true},
			{"menge": {"frei": "normal", "spiel": "wenig"}})
	ok("altes Gerät: Liste und Ruhig", main.ui_stil == "apple" and S.anzeige(main) == "ruhig", [main.ui_stil, werte()])
	ok("altes Gerät: alles andere bleibt", main.map_size == 260.0 and main.statisten.menge["spiel"] == "wenig")
	ok("altes Gerät: auch die Datei der Statisten", lies("statisten.json").get("menge", {}).get("frei") == "wenig")
	main._save_settings()
	ok("der Merker ist gespeichert", lies("simulator_settings.json").has("ruhig_start_werk"))
	# 3. danach zählt die Wahl
	setz("ui_stil", "classic")
	setz("besuch_stufe", "normal")
	main._save_settings()
	await starte()
	ok("nächster Start: Klassisch und Normal bleiben", main.ui_stil == "classic" and S.anzeige(main) == "normal" and werte() == [1.0, 12, "normal"], [main.ui_stil, werte()])
	setz("ui_stil", "kacheln")
	setz("visit_rate", 3.0)
	main._save_settings()
	await starte()
	ok("nächster Start: Kacheln und eigene Werte bleiben", main.ui_stil == "kacheln" and S.anzeige(main) == "eigen" and werte() == [3.0, 12, "normal"], [main.ui_stil, werte()])
	# 4. altes Gerät ohne «Besuch von selbst»: das bleibt aus, eingeschaltet gilt «Ruhig»
	await starte({"ui_stil": "classic", "visit_rate": 1.0, "max_visitors": 12, "auto_visitors": false, "ui_icons_pick": true},
			{"menge": {"frei": "normal", "spiel": "normal"}})
	ok("Besuch von selbst war aus: bleibt aus", main.ui_stil == "apple" and not main.auto_visitors and werte() == [0.6, 4, "wenig"], [main.auto_visitors, werte()])
	setz("auto", true)
	ok("wieder eingeschaltet: Ruhig", S.anzeige(main) == "ruhig", werte())
	if errs.is_empty():
		print("Ruhig-Start-Test OK (%d)" % n_ok)
	else:
		print("SCRIPT ERROR: Ruhig-Start-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
