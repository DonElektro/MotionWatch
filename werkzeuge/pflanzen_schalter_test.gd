extends SceneTree
## CI: --fixed-fps 60
## Test «Pflanzen im Spiel» (Nr. sim-37): Aus · Ruhig · Normal (scripts/pflanzen_spiel.gd), echter Simulator, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/pflanzen_schalter_test.gd" -- --no-update --no-tour
##   · ab Werk Normal; jede Stufe mit ihren Werten; ausserhalb der Spiele und bei der Patrouille mit echter Erkennung immer Normal
##   · die gemeinsame Abfrage kennt jedes Spiel (wirklich gestartet: Runde am PC, Entkomme der Kamera, Frei erkunden, Kapitel, Maggie;
##     am Zustand geprüft: alle Spielarten, Vergleich, frühere Tour, Ferienpark-Aufgaben, Hospiz)
##   · Umschalten: von Bild zu Bild nie mehr als die normale Bewegung; Wind, Zelte und Tücher bleiben gleich
##   · Pausenmenüs mit Finger und Controller, System → Grafik, gespeichert und nach dem Neustart noch da, Texte in fünf Sprachen
## Ende: «Pflanzen-Schalter-Test OK» oder «SCRIPT ERROR: Pflanzen-Schalter-Test: …» (Exit-Code 0 / 1).

const WERTE := {"aus": [0.0, 0.0, 0.0], "ruhig": [0.2, 0.25, 0.0], "normal": [1.0, 1.0, 1.0]}

var main
var P
var errs := []
var bt := []


func ok(was: String, gut: bool, info = null) -> void:
	print(("  ok   " if gut else "  FEHLER ") + was + ("" if gut or info == null else "  (%s)" % str(info)))
	if not gut:
		errs.append(was)


func _initialize() -> void:
	bt.resize(18)
	bt.fill(0.0)
	_neu()
	_run.call_deferred()


func _neu() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main


func bilder(n := 3) -> void:
	for i in n:
		await process_frame


func bis(f: Callable, n: int) -> bool:
	for i in n:
		if f.call():
			return true
		await process_frame
	return bool(f.call())


func gilt(st: String) -> bool:
	var wf = main.wind_fx
	return is_equal_approx(wf.staerke, WERTE[st][0]) and is_equal_approx(wf.tempo, WERTE[st][1]) and is_equal_approx(wf.flattern, WERTE[st][2])


func werte() -> Array:
	return [P.spiel(main), main.wind_fx.staerke, main.wind_fx.tempo, main.wind_fx.flattern]


func im_spiel(name_: String, welches: String) -> void:
	"""das Spiel läuft: erkannt, und jede Stufe gilt sofort"""
	ok("%s: wird als Spiel erkannt" % name_, P.spiel(main) == welches, werte())
	for st in WERTE:
		P.waehlen(main, st)
		await bilder(2)
		ok("%s: «%s» gilt sofort" % [name_, st], gilt(st), werte())
	P.waehlen(main, "aus")


func kein_spiel(wo: String) -> void:
	P.waehlen(main, "aus")
	await bilder(2)
	ok("%s: Pflanzen normal, auch wenn «Aus» gewählt ist" % wo, P.spiel(main) == "" and gilt("normal"), werte())


func _run() -> void:
	await create_timer(1.0, true, false, true).timeout
	main.eco_idle = false
	root.size = Vector2i(1280, 800)
	if main.mini_box != null:                              # ohne Bild gilt das Fenster als verkleinert: aus der kleinen Ansicht heraus
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	ok("Einstellung «Pflanzen im Spiel» gibt es", main.get("pflanzen_spiel") != null)
	if errs.is_empty():
		P = load("res://scripts/pflanzen_spiel.gd")
		ok("ab Werk Normal", main.pflanzen_spiel == "normal")
		await kein_spiel("normale Szene")
		await _zustaende()
		await _patrouille()
		await _grafik()
		await _runde()
		await _parcours()
		await _erkunden()
		await _kapitel()
		await _maggie()
		await _hospiz()
		await _neustart()
		_texte()
	if errs.is_empty():
		print("Pflanzen-Schalter-Test OK")
		quit(0)
		return
	for e in errs:
		printerr("SCRIPT ERROR: Pflanzen-Schalter-Test: " + str(e))
	quit(1)


# ---- am Zustand geprüft ----------------------------------------------------------------------------------------------------------
func _zustaende() -> void:
	var gm: String = main.game_mode
	for m in main.gamewiz.MODES.map(func(x): return x[0]).filter(func(x): return x != "escape"):
		main.game_mode = m
		for rs in ["countdown", "play"]:
			main.game.round_state = rs
			var echt: bool = m == "patrol" and main.patrol_judge == "mw"
			ok("Spielart «%s», %s: %s" % [m, rs, "immer Normal" if echt else "Stufe gilt"], P.spiel(main) == "runde" and P.stufe(main) == ("normal" if echt else "aus"), werte())
	main.game.round_state = "lobby"
	main.game_mode = gm
	main.game.cmp.state = "pause"
	ok("«Mensch gegen KI», Pause zwischen den Runden: ein Spiel", P.stufe(main) == "aus")
	main.game.cmp.state = "idle"
	var ab = main.abenteuer
	var alt := [ab.shown, ab.R, ab.step]
	ab.shown = true
	ab.R = {"id": "test"}
	for i in [4, 5, 6]:
		ab.step = i
		ok("frühere Tour, Schritt %d: ein Spiel" % i, P.spiel(main) == "tour" and P.stufe(main) == "aus")
	ab.step = 2
	ok("frühere Tour, noch beim Auswählen: kein Spiel", P.spiel(main) == "")
	ab.shown = alt[0]
	ab.R = alt[1]
	ab.step = alt[2]
	var war = main.get_node_or_null("fp_aufgaben")
	var fp = war
	if fp == null:
		fp = load("res://scripts/ferienpark_leben.gd").Aufgaben.new()
		fp.name = "fp_aufgaben"
		fp.main = main
		fp.set_process(false)
		main.add_child(fp)
	fp.what = "velo"
	ok("Ferienpark-Aufgabe: ein Spiel", P.spiel(main) == "ferienpark" and P.stufe(main) == "aus")
	fp.what = ""
	if war == null:
		main.remove_child(fp)
		fp.free()
	await kein_spiel("nach den Spielen")


func _patrouille() -> void:
	main.patrol.set_active(true)
	await bilder(3)
	ok("Patrouille ohne Spiel: Normal", gilt("normal"), werte())
	main.game_mode = "patrol"
	main.game.round_state = "play"
	await bilder(2)
	ok("Spiel «Patrouille», echte Erkennung: Normal", gilt("normal"), werte())
	var j: String = main.patrol_judge
	main.patrol_judge = "sim"
	await bilder(2)
	ok("Spiel «Patrouille», Wächter des Simulators: die Stufe gilt", gilt("aus"), werte())
	main.patrol_judge = j
	main.game.round_state = "lobby"
	main.game_mode = "mw"
	main.patrol.set_active(false)
	await kein_spiel("nach der Patrouille")


# ---- System → Grafik ---------------------------------------------------------------------------------------------------------------
func _grafik() -> void:
	var c := {}
	for x in main.controls:
		if x.id == "pflanzen_spiel":
			c = x
	ok("System → Grafik: die Wahl ist da, mit drei Stufen", str(c.get("group", "")) == "System" and str(c.extra.get("sub", "")) == "Grafik" and c.extra["options"].size() == 3, c)
	ok("… auch bei «Einfach»", main._mod("einstellungen")._simple_ok(c))
	var r: Dictionary = main.control({"action": "set", "id": "pflanzen_spiel", "value": "ruhig"})
	ok("… setzt den Wert", bool(r.get("ok", true)) and main.pflanzen_spiel == "ruhig", r)
	main.control({"action": "set", "id": "pflanzen_spiel", "value": "unsinn"})
	ok("… unbekannter Wert = Normal", main.pflanzen_spiel == "normal")


# ---- Pausenmenüs -------------------------------------------------------------------------------------------------------------------
func _tippen(b: Control) -> void:
	"""ein Finger: Berührung an der Stelle des Knopfs, durch das ganze Fenster (wer darüber liegt, bekäme sie)"""
	var p: Vector2 = root.get_final_transform() * b.get_global_transform_with_canvas() * (b.size * 0.5)
	for an in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.pressed = an
		Input.parse_input_event(e)
		await bilder(2)


func _drueber() -> String:
	"""was liegt unter dem Finger (Pfad, Texte)?"""
	var c := root.gui_get_hovered_control()
	if c == null:
		return "nichts"
	var t := ""
	for l in c.find_children("*", "Label", true, false) + c.find_children("*", "Button", true, false):
		t += str(l.text).left(40) + " | "
	return "%s %s %s" % [c.get_path(), c.get_global_rect(), t.left(300)]


func _taste(i: int) -> void:
	for an in [1.0, 0.0]:
		bt[i] = an
		for k in 6:
			main.explore.rp_ax = [0.0, 0.0, 0.0, 0.0]
			main.explore.rp_bt = bt.duplicate()
			main.explore.rp_t = main.now()
			main.explore.rp_name = "DualSense Wireless Controller"
			await process_frame


func _menue(name_: String, fenster: Callable, pad: bool) -> void:
	await bilder(6)
	var w: Control = fenster.call()
	if w != null and w.has_method("zeige"):                  # Nr. sim-62: Pause › Optionen › Bild
		w.zeige("bild")
		await bilder(4)
	var z: Control = w.find_child("pflanzen_spiel", true, false) if w != null else null
	ok("Pausenmenü %s: «Pflanzen im Spiel» ist da" % name_, z != null and z.is_visible_in_tree())
	if z == null:
		return
	var b := {}
	for st in WERTE:
		b[st] = z.find_child("pflanzen_" + st, true, false)
		ok("Pausenmenü %s: «%s» mindestens 44 px hoch" % [name_, st], b[st].size.y >= 44.0 and b[st].size.x >= 44.0, b[st].size)
	for st in ["ruhig", "aus", "normal", "ruhig"]:
		await _tippen(b[st])
		ok("Pausenmenü %s: Finger auf «%s»" % [name_, st], main.pflanzen_spiel == st and b[st].button_pressed and gilt(st), [werte(), b[st].get_global_rect(), _drueber(), root.size])
	if not pad:
		return
	b["ruhig"].grab_focus()
	await _taste(15)
	ok("Pausenmenü %s: Controller ✚ → geht auf «Normal»" % name_, root.gui_get_focus_owner() == b["normal"], root.gui_get_focus_owner())
	await _taste(0)
	ok("Pausenmenü %s: Controller A wählt «Normal»" % name_, main.pflanzen_spiel == "normal" and gilt("normal"), werte())
	await _taste(14)
	await _taste(14)
	await _taste(0)
	ok("Pausenmenü %s: Controller ✚ ← ← A wählt «Aus»" % name_, main.pflanzen_spiel == "aus" and gilt("aus"), werte())
	# von oben her erreichbar: vom ersten Knopf des Menüs nur mit ✚ ↓
	main.padmap.focus_first(fenster.call())
	var da: bool = root.gui_get_focus_owner() != null and z.is_ancestor_of(root.gui_get_focus_owner())   # (sim-62: auf der Seite «Bild» zuoberst)
	for i in 14:
		await _taste(13)
		var fo := root.gui_get_focus_owner()
		if fo != null and z.is_ancestor_of(fo):
			da = true
			break
	ok("Pausenmenü %s: mit ✚ ↓ erreichbar" % name_, da, root.gui_get_focus_owner())


# ---- wirklich gestartet --------------------------------------------------------------------------------------------------------------
func _runde() -> void:
	main.gamewiz.apply_preset("kids_pc")
	main.game.set_bots(2)
	main.localplay.start("runner")
	await bilder(20)
	await im_spiel("Spiel am PC", "runde")
	await _sprung()
	main.localplay._open_menu()
	await _menue("Spiel am PC", func(): return main.localplay.menu_box, false)
	main.localplay._close_menu()
	var gm: String = main.game_mode
	main.game_mode = "patrol"
	main.localplay._open_menu()
	main.localplay.menu_box.zeige("bild")
	await bilder(3)
	ok("Pausenmenü bei der Patrouille: sagt, dass die Pflanzen normal bleiben", main.localplay.menu_box.find_child("pflanzen_hinweis", true, false).visible)
	main.localplay._close_menu()
	main.game_mode = gm
	main.localplay.stop()
	if main.game.round_state in ["countdown", "play"]:
		main.game.end_round()
	await bilder(5)
	await kein_spiel("nach dem Spiel am PC")


func _sprung() -> void:
	"""mitten im Spiel umschalten: von Bild zu Bild nie mehr als die normale Bewegung, der Rest der Welt merkt nichts"""
	var wf = main.wind_fx
	main.gusts = false
	main.wind = 30.0
	P.waehlen(main, "normal")
	await bilder(300)
	var zelt := ShaderMaterial.new()
	zelt.shader = load("res://shaders/tent_wind.gdshader")
	wf.tent_mats.append(zelt)
	for st in ["aus", "normal", "ruhig", "aus", "ruhig", "normal"]:
		var vor := [wf.takt.duplicate(), wf._ist, wf._tempo_ist]
		P.waehlen(main, st)
		var ds := 0.0
		var dt := 0.0
		var dw := 0.0
		for i in 240:
			await process_frame
			ds = maxf(ds, maxf(absf(wf._ist.z - vor[1].z), absf(wf._ist.w - vor[1].w)))
			dt = maxf(dt, wf.takt[0] - vor[0][0])
			dw = maxf(dw, wf.takt[1] - vor[0][1])
			vor = [wf.takt.duplicate(), wf._ist, wf._tempo_ist]
		ok("umschalten auf «%s»: kein Sprung (Stärke %.3f, Takt %.4f s, Wind × Zeit %.2f je Bild)" % [st, ds, dt, dw], ds < 0.06 and dt <= 1.01 / 60.0 and dw <= 30.6 / 60.0)
		ok("… nach 4 s ganz auf «%s»" % st, absf(wf._ist.z - WERTE[st][0]) < 0.01 and absf(wf._tempo_ist - WERTE[st][1]) < 0.01 and absf(wf._ist.w - WERTE[st][2]) < 0.01, [wf._ist, wf._tempo_ist])
		ok("… Wind der Welt und Zelte unverändert", is_equal_approx(main.wind, 30.0) and is_equal_approx(wf._ist.x, 30.0) and is_equal_approx(float(zelt.get_shader_parameter("wind")), 30.0),
				[main.wind, wf._ist.x, zelt.get_shader_parameter("wind")])
	wf.tent_mats.erase(zelt)


func _parcours() -> void:
	main.set_scene("parcours")
	await bilder(30)
	main.parcours.set_process(false)                       # (nur der Zustand, ohne Lektion)
	main.parcours.running = true
	await kein_spiel("Verfolgungs-Parcours, Messung")
	main.parcours.running = false
	main.parcours.set_process(true)
	main.parcours.game_start("Test")
	await bilder(3)
	await im_spiel("Entkomme der Kamera", "parcours")
	main.parcours.game["t0"] = main.now() - 1000.0
	await bis(func(): return not bool(main.parcours.game.get("on", false)), 200)
	await kein_spiel("nach «Entkomme der Kamera»")


func _erkunden() -> void:
	main.set_scene("bergtal")
	await bilder(30)
	await kein_spiel("Bergtal ohne Spiel")
	main.explore.set_on(true)
	await bilder(3)
	await kein_spiel("Erkunden mit dem Mover")
	main.explore.frei_erkunden()
	await bis(func(): return main.explore.person_on(), 600)
	await im_spiel("Frei erkunden", "erkunden")
	main.explore.set_on(false)
	await bilder(3)
	await kein_spiel("nach «Frei erkunden»")


func _kapitel() -> void:
	main.control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	for i in 3000:
		await process_frame
		if main.kit != null and main.kit.running and main.kit.phase == "film":
			main.kit.ueberspringen()
		if main.kit != null and main.kit.running and main.kit.phase == "spiel":
			break
	ok("Kapitel 1 läuft", main.kit != null and main.kit.running and main.kit.phase == "spiel")
	await im_spiel("Die Karte des Grossvaters", "kit")
	main.kit.pause(true)
	await _menue("Kapitel", func(): return main.kit.hud._menu, true)
	main.kit.pause(false)
	P.waehlen(main, "ruhig")
	main.kit.pause(true)
	await bilder(3)
	ok("Pausenmenü Kapitel: zeigt beim nächsten Öffnen, was gilt", main.kit.hud._menu.find_child("pflanzen_ruhig", true, false).button_pressed)
	main.kit.pause(false)
	main.kit.stop()
	await bilder(20)
	await kein_spiel("nach dem Kapitel")


func _maggie() -> void:
	main.maggie.control({"do": "reset"})
	main.maggie.control({"do": "region", "id": "herbst"})
	ok("Maggie läuft", await bis(func(): return main.maggie.running and str(main.maggie.phase) in main.maggie.WALK, 6000), main.maggie.phase)
	await im_spiel("Maggie und der Bergkristall", "maggie")
	main.maggie._pause()
	await _menue("Maggie", func(): return main.maggie._card, true)
	main.maggie._unpause()
	main.maggie.stop()
	await bilder(20)
	await kein_spiel("nach Maggie")


func _hospiz() -> void:
	"""nur die Pause-Karte (wie ein_fenster_test.gd): die Nacht selbst prüfen die Hospiz-Tests"""
	var h = main.horror
	h._ensure_ui() if h.has_method("_ensure_ui") else null
	h.running = true
	ok("Das Hospiz: wird als Spiel erkannt", P.spiel(main) == "horror")
	h._set_pause(true)
	await _menue("Hospiz", func(): return h._card, true)
	h._set_pause(false)
	h._clear_card()
	h.phase = ""
	h.running = false
	await kein_spiel("nach dem Hospiz")


# ---- gespeichert, Texte ------------------------------------------------------------------------------------------------------------
func _neustart() -> void:
	P.waehlen(main, "ruhig")
	ok("die Wahl wird gespeichert", main._settings_dirty)
	main._save_settings()
	current_scene = null
	main.queue_free()
	await bilder(5)
	_neu()
	await bilder(60)
	ok("nach dem Neustart noch «Ruhig»", main.pflanzen_spiel == "ruhig", main.pflanzen_spiel)
	ok("… und ausserhalb der Spiele normal", gilt("normal"), werte())


func _texte() -> void:
	var tx: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in [P.NAME, P.TIPP, P.PATROUILLE, "Aus", "Ruhig", "Normal"]:
		for l in ["en", "fr", "it", "rm"]:
			ok("Text «%s» auf %s" % [str(k).left(30), l], str(tx.get(k, {}).get(l, "")) != "")
