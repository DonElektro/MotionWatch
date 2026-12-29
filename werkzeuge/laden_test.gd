extends SceneTree
## Test «Szene laden mit Herzschlag» (Nr. sim-59), echte Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/laden_test.gd" -- --no-update --no-tour
## Geprüft: die Anzeige kommt sofort und geht nach dem Laden weg, die Szene ist beim Zurückkehren fertig, während des Aufbaus schlägt das Herz
## weiter (längste Pause), das Bedienfeld schliesst nur nach einer Wahl am PC und nur mit dem Haken, Geschichten (set_scene) ohne Anzeige.
## Mit LADEN_BILDER=<Ordner> (und Bildschirm) entstehen zusätzlich Bilder: während des Ladens und danach.
## Ende: «Laden-Test OK» oder «SCRIPT ERROR: Laden-Test: …».

const PAUSE_MS := 2500                    # so lange darf das Herz höchstens stillstehen (GitHub-Rechner sind langsam)
var main
var errs := []
var n_ok := 0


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


func waehle(id: String) -> void:
	"""wie ein Klick in der Auswahl «Szene»"""
	var ob: OptionButton = main.ui_rows["scene"]
	for i in range(ob.item_count):
		if str(ob.get_item_metadata(i)) == id:
			ob.select(i)
			ob.item_selected.emit(i)
			return
	ok("Testaufbau: Szene %s in der Auswahl" % id, false)


func _initialize() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://simulator_settings.json"))
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bild(n: String) -> void:
	var o := OS.get_environment("LADEN_BILDER")
	if o != "":
		root.get_texture().get_image().save_png("%s/%s.png" % [o, n])


func _run() -> void:
	RenderingServer.render_loop_enabled = OS.get_environment("LADEN_BILDER") != ""
	await wait(2.0)
	main.eco_idle = false
	if main.mini_box != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	root.size = Vector2i(1440, 860)
	await wait(1.0)
	var l = main.laden
	main.set_scene("camping")
	ok("Geschichten und Spiele (set_scene): keine Anzeige", not l.an)
	await wait(0.5)
	main.show_panel(true)
	var alt3d: bool = root.disable_3d
	for id in ["ferienpark", "bergtal"]:
		waehle(id)
		ok("%s: sofort fertig gebaut, die Anzeige ist noch da" % id, main.scenes.data != null and main.scene != "camping" and l.an)
		_bild(id + "_laden")
		print("    %s: %d Bilder beim Aufbau, längste Pause %d ms" % [l.name_, l.bilder, l.luecke])
		ok("%s: das Herz schlägt beim Aufbau weiter" % id, l.bilder >= 5 and l.luecke < PAUSE_MS)
		ok("%s: die Anzeige geht weg, das Bedienfeld schliesst" % id, await bis(func(): return not l.an and not main.ui_root.visible, 20.0))
		await wait(0.5)
		_bild(id + "_danach")
		main.show_panel(true)
	ok("danach zeichnet das Fenster wieder in 3D", root.disable_3d == alt3d and l._rid.is_empty() and l._vps.is_empty())
	main.laden_zu = false
	waehle("ferienpark")
	await bis(func(): return not l.an, 20.0)
	await wait(0.2)
	ok("Haken aus: das Bedienfeld bleibt offen", main.ui_root.visible)
	main.laden_zu = true
	main._control({"action": "scenario", "id": "camping"}) if main.has_method("_control") else main.control({"action": "scenario", "id": "camping"})
	ok("vom Handy oder aus MoveEye: Anzeige ja", l.an)
	await bis(func(): return not l.an, 20.0)
	await wait(0.2)
	ok("… das Bedienfeld am PC bleibt, wie es ist", main.ui_root.visible and main.scene == "camping")
	ok("der Haken wird gespeichert und steht unter der Szene", "laden_zu" in main.KEEP and "laden_zu" in main.SIMPLE_IDS)
	var g := [l.schlag(0.0), l.schlag(l.SCHLAG_S * 0.12), l.schlag(l.SCHLAG_S * 0.8)]
	ok("Herzschlag: kräftig, dann Ruhe (%s)" % str(g), g[1] > 1.15 and g[2] < 1.01)
	if errs.is_empty():
		print("Laden-Test OK (%d)" % n_ok)
	else:
		print("SCRIPT ERROR: Laden-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
