extends SceneTree
## Test «Besucher mit den neuen Figuren» (Nr. sim-77, besucher_schoen.gd): bunt gemischt, höchstens 10, Testläufe wie früher, ohne Paket wie früher.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/besucher_schoen_test.gd" -- --no-update --no-tour
## Ende: «Besucher-Schön-Test OK» oder «SCRIPT ERROR: Besucher-Schön-Test: …».

const S = preload("res://scripts/besucher_schoen.gd")
const EF = preload("res://scripts/erkunden_figur.gd")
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


func _weg() -> void:
	for v in main.visitors.get_children():
		v.free()


func _neu(v) -> bool:
	var f = v.find_child("figur", true, false)
	return f != null and f.get("kopf_neu") != null


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.set_scene("camping")
	main.quality = "nice"
	main.auto_visitors = false
	main.weather = "clear"
	main.season = "7"
	main.ambient = 18.0
	await wait(1.0)
	_weg()
	ok("Pakete da, erlaubt", S.erlaubt(main) and main.menschen.real())
	# die Auswahl allein: gültige Werte, bunt
	var viele := {"gesicht": {}, "haar": {}, "haut": {}, "hut": {}, "oben": {}, "sex": {}}
	var gut := true
	for i in range(240):
		var kind: String = S.ARTEN[i % S.ARTEN.size()]
		var nl := {}
		S.waehlen(main, kind, nl)
		var f: Dictionary = nl.get("figur", {})
		var norm: Dictionary = EF.norm(f)
		for k in ["sex", "alter", "bau", "haar", "gesicht", "hut", "oben", "brille", "hose_art", "stufe"]:
			if str(norm[k]) != str(f.get(k, "?")):
				gut = false
				print("  ungültig: ", kind, " ", k, " ", f.get(k))
		if kind == "child" and (bool(f.get("bart", false)) or f["haar"] in ["glatze", "kranz"]) or f["sex"] == "f" and bool(f.get("bart", false)):
			gut = false
		for k in viele:
			viele[k][str(f[k])] = true
	ok("240 Besucher: alle Werte gültig, Kinder und Frauen ohne Bart", gut)
	ok("bunt gemischt (%s)" % [viele.keys().map(func(k): return "%s %d" % [k, viele[k].size()])], viele["gesicht"].size() == 8 and viele["haar"].size() == 7 and viele["haut"].size() == 5
			and viele["hut"].size() >= 5 and viele["oben"].size() >= 4 and viele["sex"].size() == 2)
	main.weather = "rain"
	var regen := 0
	for i in range(40):
		var nl := {}
		S.waehlen(main, "person", nl)
		regen += 1 if nl["figur"]["oben"] == "regen" else 0
	ok("bei Regen meist Regenjacken (%d von 40)" % regen, regen > 22)
	main.weather = "clear"
	# gebaut: jede Art, dann die Grenze
	for kind in ["person", "child", "elderly", "jogger", "burglar"]:
		var v = main.spawn(kind)
		await process_frame
		ok("%s: neues Gesicht" % kind, _neu(v) and v.is_in_group("besucher_schoen"))
		if kind == "child":
			ok("ein Kind bleibt klein (%.2f)" % v.body_root.scale.y, v.body_root.scale.y < 0.9)
	for kind in ["police", "courier"]:
		ok("%s: Uniform wie früher" % kind, not _neu(main.spawn(kind)))
	for i in range(9):
		main.spawn("person")
	ok("höchstens %d schöne Figuren (%d)" % [S.MAX, S.zahl(main)], S.zahl(main) == S.MAX)
	ok("der Rest wie früher, aber da (%d)" % main.visitors.get_child_count(), main.visitors.get_child_count() >= 16)
	_weg()
	ok("gehen sie, ist wieder Platz", S.zahl(main) == 0 and S.erlaubt(main))
	# das neue Gesicht lebt: es blinzelt von selbst und der Mund bewegt sich beim Sprechen
	_weg()
	var sp = main.spawn("person", main.head.global_position * Vector3(1, 0, 1) + Vector3(0, 0, -3.0))
	await wait(0.5)
	var kopf = sp.find_child("figur", true, false).get("kopf_neu")
	var lid := 0.0
	var mund := 0.0
	var bis_t := Time.get_ticks_msec() + 15000                    # (alle 2 bis 6 s ein Blinzeln)
	while Time.get_ticks_msec() < bis_t and (lid < 0.5 or mund < 0.1):
		if sp.anim != null and mund < 0.1:
			sp.sprechen(2.0)
		await process_frame
		for n in kopf.netze:
			var i: int = n.find_blend_shape_by_name("blinzeln_l")
			if i >= 0:
				lid = maxf(lid, n.get_blend_shape_value(i))
			i = n.find_blend_shape_by_name("mund_auf")
			if i >= 0:
				mund = maxf(mund, n.get_blend_shape_value(i))
	ok("neues Gesicht: blinzelt (%.2f) und spricht (%.2f)" % [lid, mund], lid >= 0.5 and mund >= 0.1)
	_weg()
	# Messungen bleiben vergleichbar
	main.pruef.running = true
	ok("Prüfstand: Figuren wie früher", not _neu(main.spawn("person")))
	main.pruef.running = false
	_weg()
	# leichte Geräte: nur mit genug Bildern pro Sekunde
	main.quality = "simple"
	ok("Grafik «einfach»: nur mit genug Bildern (%d)" % Engine.get_frames_per_second(), S.erlaubt(main) == (Engine.get_frames_per_second() >= S.FPS_MIN))
	main.quality = "nice"
	S.FigurKopf.test_ohne = true
	ok("ohne Paket: wie früher", not S.erlaubt(main) and not _neu(main.spawn("person")))
	S.FigurKopf.test_ohne = false
	print("Besucher-Schön-Test: %d geprüft, %d Fehler" % [n_ok + errs.size(), errs.size()])
	if errs.is_empty():
		print("Besucher-Schön-Test OK")
	else:
		print("SCRIPT ERROR: Besucher-Schön-Test: ", "; ".join(PackedStringArray(errs)))
	quit(0 if errs.is_empty() else 1)
