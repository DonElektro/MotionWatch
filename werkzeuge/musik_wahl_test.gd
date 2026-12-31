extends SceneTree
## Test «Musik wählen, mit Radio» (Nr. sim-78, musik_wahl.gd): nie mit dem echten Internet, das Radio ist nachgestellt.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/musik_wahl_test.gd" -- --no-update --no-tour
## Ende: «Musik-Wahl-Test OK» oder «SCRIPT ERROR: Musik-Wahl-Test: …».

const W = preload("res://scripts/musik_wahl.gd")
var main
var K
var w
var errs := []
var n_ok := 0
var R := {"an": false, "st": "aus", "me": false, "starts": 0}


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	W.test_radio = {"start": func(): R["an"] = true; R["st"] = "spielt"; R["starts"] += 1, "stop": func(): R["an"] = false; R["st"] = "aus",
			"stand": func(): return R["st"], "moveeye": func(): return R["me"]}
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(f: Callable, s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		if f.call():
			return true
		await process_frame
	return f.call()


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	K = main.klang
	w = K.wahl_
	main.mikro.pc_on = true
	# die Dateien im Projekt: Grösse, Prüfsumme, spielbar
	for k in W.STUECKE:
		var p := ProjectSettings.globalize_path("res://").path_join("pakete/musik/" + k + ".ogg")
		var b := FileAccess.get_file_as_bytes(p)
		var o := AudioStreamOggVorbis.load_from_buffer(b) if b.size() > 0 else null
		ok("%s: Datei passt zur Prüfsumme und spielt (%.0f s, %d KB)" % [W.STUECKE[k][0], o.get_length() if o != null else 0.0, b.size() / 1024],
				o != null and o.get_length() > 60.0 and W.ablegen(k, b) and b.size() < 2600000)
	ok("falsche Daten werden nicht abgelegt", not W.ablegen("wahl_teller", PackedByteArray([1, 2, 3])))
	# die Auswahl im Menü
	var c: Dictionary = main.controls.filter(func(x): return x["id"] == "st_wahl")[0]
	ok("Menü: sechs Möglichkeiten (%s)" % [c["extra"]["options"].map(func(e): return e[1])], c["extra"]["options"].size() == 6 and c["get"].call() == "")
	W.test_radio = null
	ok("ohne Browser: kein Radio in der Liste", w.optionen().size() == 5)
	W.test_radio = {"start": func(): R["an"] = true; R["st"] = "spielt"; R["starts"] += 1, "stop": func(): R["an"] = false; R["st"] = "aus",
			"stand": func(): return R["st"], "moveeye": func(): return R["me"]}
	# Stücke ersetzen nur die ruhige Musik
	c["set"].call("wahl_pippin")
	ok("Pippin statt Wandermusik", w.ersetze("musik_sommer") == "wahl_pippin" and w.ersetze("kit_explore") == "wahl_pippin")
	ok("Spannung, Action, Entdeckung behalten ihre Musik", ["kit_spannung", "kit_action", "kit_entdeckung", "pad_dunkel", ""].all(func(x): return w.ersetze(x) == x))
	var d = JSON.parse_string(FileAccess.get_file_as_string("user://spielton.json"))
	ok("die Wahl ist gespeichert", d is Dictionary and d.get("wahl") == "wahl_pippin")
	K.control({"do": "erleben", "id": str(main.scene)})
	ok("im Spiel läuft das Stück", await _bis(func(): return K._mus_nm[K._mus_i] == "wahl_pippin" and K._mus[K._mus_i].playing, 5.0))
	# abwechselnd
	c["set"].call("abwechselnd")
	var gehoert := {}
	for i in range(3):
		gehoert[w.ersetze("musik_herbst")] = true
		w._bis = 0.0
	ok("Abwechselnd: alle drei nacheinander (%s)" % [gehoert.keys()], gehoert.size() == 3)
	# nicht ladbar: Hinweis, dann Ruhig
	W.test_ordner = "/gibt/es/nicht"
	c["set"].call("wahl_fiddles")
	ok("Stück nicht ladbar: Hinweis, dann «Ruhig», die Wahl bleibt", w.ruhe and w.wahl == "wahl_fiddles" and w.ersetze("musik_sommer") == "musik_sommer" and str(main.start_info).contains("Ruhig"))
	W.test_ordner = ""
	# Radio
	c["set"].call("radio")
	ok("Radio: spielt im Spiel, andere Musik schweigt", await _bis(func(): return R["an"] and K._mus_nm[K._mus_i] == "", 4.0) and w.ersetze("kit_action") == "")
	K.musik_an = false
	ok("Begleitmusik aus: auch das Radio aus", await _bis(func(): return not R["an"], 3.0))
	K.musik_an = true
	ok("… und wieder an", await _bis(func(): return R["an"], 3.0))
	main.pruef.running = true
	ok("Prüfstand: still", await _bis(func(): return not R["an"], 3.0))
	main.pruef.running = false
	K._erleben = ""
	await wait(0.8)
	ok("Überwachung: still", not R["an"] and K.kontext == "")
	main.explore.frei_erkunden()
	ok("beim freien Wandern läuft es", await _bis(func(): return R["an"], 6.0))
	R["me"] = true
	ok("MoveEye spielt schon Radio: hier aus, mit Hinweis", await _bis(func(): return not R["an"], 4.0) and str(main.start_info).contains("MoveEye"))
	R["me"] = false
	ok("… danach wieder hier", await _bis(func(): return R["an"], 4.0))
	R["st"] = "tippen"
	ok("nach dem Laden: Hinweis «einmal tippen»", await _bis(func(): return str(main.start_info).contains("tippen"), 4.0) and w.radio_an)
	R["st"] = "fehlt"
	ok("Sender weg: Hinweis, dann «Ruhig», die Wahl bleibt", await _bis(func(): return w.ruhe, 4.0) and not R["an"] and w.wahl == "radio" and str(main.start_info).contains("Ruhig"))
	var n: int = R["starts"]
	await wait(1.0)
	ok("… und versucht es nicht dauernd wieder", R["starts"] == n)
	c["set"].call("")
	ok("zurück auf «Ruhig»", w.ersetze("musik_winter") == "musik_winter" and not w.ruhe)
	W.test_radio = null
	print("Musik-Wahl-Test: %d geprüft, %d Fehler" % [n_ok + errs.size(), errs.size()])
	if errs.is_empty():
		print("Musik-Wahl-Test OK")
	else:
		print("SCRIPT ERROR: Musik-Wahl-Test: ", "; ".join(PackedStringArray(errs)))
	quit(0 if errs.is_empty() else 1)
