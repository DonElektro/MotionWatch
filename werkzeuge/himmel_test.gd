extends SceneTree
## Test (ohne Bild): neuer Himmel (himmel.gd).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/himmel_test.gd" -- --no-update --no-tour
## Zweiter Start mit «--quality medium» dahinter: der neue Himmel muss dort aus sein (Prüfstand, Erkennungstest).
## Ende: «Himmel-Test OK» oder «SCRIPT ERROR: Himmel-Test: …» (Exit-Code 0 / 1). Bilder: werkzeuge/himmel_bilder.gd

var errs: Array = []
var main
var h


func ok(was: String, cond: bool) -> void:
	if not cond:
		errs.append(was)


func _initialize() -> void:
	OS.set_environment("MW_HIMMEL", "")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _tick(an: bool) -> void:
	"""umschalten und genau einmal rechnen, ohne dass dazwischen Zeit vergeht"""
	OS.set_environment("MW_HIMMEL", "" if an else "alt")
	h._t = 0.0
	h._process(0.0)


func _stand() -> Dictionary:
	"""alles, was gleich bleiben muss: Umgebung, Sonne, Mond, Wolken, Licht, Temperaturen, alter Himmel"""
	var d := {"wolken": main.clouds(), "licht": main.light_level()}
	for o in [["env", main.env], ["sonne", main.sun], ["mond", main.moonlight]]:
		for p in (o[1] as Object).get_property_list():
			if int(p["usage"]) & PROPERTY_USAGE_STORAGE:
				var v = (o[1] as Object).get(p["name"])
				if typeof(v) != TYPE_OBJECT:
					d[o[0] + "." + str(p["name"])] = v
	for u in main.sky_mat.shader.get_shader_uniform_list():
		var v2 = main.sky_mat.get_shader_parameter(u["name"])
		if typeof(v2) != TYPE_OBJECT:
			d["himmel." + str(u["name"])] = v2
	for k in main.tmats:
		var m = main.tmats[k]
		if m is ShaderMaterial and m.shader != null:
			for u in m.shader.get_shader_uniform_list():
				var v3 = m.get_shader_parameter(u["name"])
				if typeof(v3) != TYPE_OBJECT:
					d["waerme.%s.%s" % [k, u["name"]]] = v3
	return d


func _anders(a: Dictionary, b: Dictionary) -> Array:
	return a.keys().filter(func(k): return a[k] != b.get(k))


func _kameras() -> Array:
	var out: Array = []
	for v in main.vps:
		out += (v as Node).find_children("*", "Camera3D", true, false)
	return out


func _run() -> void:
	main.eco_idle = false                                # ohne Fenster und mit leerem HOME ruht der Simulator sonst
	main._check_active()
	for i in range(10):
		await process_frame
	h = main.himmel
	ok("himmel.gd eingebaut", h != null)
	if "--quality" in OS.get_cmdline_user_args() or "--quality" in OS.get_cmdline_args():
		_tick(true)
		ok("mit --quality aus", not h.an() and not h._an and h.flaeche == null)
		_ende()
		return
	main.set_process(false)                              # die Uhr steht: nur der Himmel ändert etwas
	h.set_process(false)
	main.season = "7"
	_tick(true)
	_tick(true)
	ok("läuft (%s)" % h.info(), h.an() and h.flaeche != null and h.flaeche.visible)
	# 1. nur Fenster und Fotos: keine Kamera von MoveEye, keine Wärmebild-Kamera
	var ebenen: int = h.flaeche.layers
	ok("Ebenen der Fläche", ebenen == (int(main.HELPER_LAYER) | int(main.FOTO_LAYER)) and ebenen == 1152)
	var ks := _kameras()
	ok("Kameras gefunden", ks.size() >= 3)
	for c in ks:
		ok("Kamera sieht den neuen Himmel nicht (%s)" % c.get_path(), ((c as Camera3D).cull_mask & ebenen) == 0)
	ok("die grosse Ansicht sieht ihn", (main.view_cam.cull_mask & ebenen) != 0)
	ok("Mitspieler sehen ihn", FileAccess.get_file_as_string("res://scripts/game.gd").contains("main.CASE_LAYERS | main.FOTO_LAYER"))
	ok("Filme zeigen ihn", FileAccess.get_file_as_string("res://scripts/trailer.gd").contains("~int(Welt.HELPER_LAYER)) | main.FOTO_LAYER"))
	# 2. fünf Wetter × sechs Uhrzeiten: am Tag alles genau gleich, nach dem Ausschalten immer alles wie vorher
	var tage := 0
	var gefaerbt := 0
	for w in ["clear", "cloudy", "rain", "snow", "fog"]:
		for st in [0.5, 5.7, 9.0, 12.5, 21.1, 22.0]:
			main.weather = w
			main.set_hour(st)
			main._sun_cache = [-1.0, Vector2.ZERO]
			_tick(false)
			main._update_sky()
			main._update_temps()
			var vor := _stand()
			_tick(true)
			var mit := _stand()
			var el: float = main.sun_el()
			var wo := "%s %.1f Uhr (Sonne %.1f°)" % [w, st, el]
			var neu := _anders(vor, mit)
			if el > 7.0 or w in ["rain", "snow", "fog"]:
				tage += 1
				ok("%s gleich: %s" % [wo, neu], neu.is_empty())
			else:
				var fremd := neu.filter(func(k): return not k in ["sonne.light_color", "sonne.light_energy", "sonne.directional_shadow_max_distance"])
				ok("%s nur die Sonne anders: %s" % [wo, fremd], fremd.is_empty())
				if "sonne.light_color" in neu:
					gefaerbt += 1
			if w in ["rain", "snow", "fog"]:
				ok("%s kein Abendrot" % wo, h.abendrot == 0.0 and (h.glut == null or not h.glut.visible))
			_tick(true)                                      # zweimal rechnen darf nichts aufschaukeln
			ok("%s bleibt stehen" % wo, _anders(mit, _stand()).is_empty())
			_tick(false)
			ok("%s zurück: %s" % [wo, _anders(vor, _stand())], _anders(vor, _stand()).is_empty())
			ok("%s aus = unsichtbar" % wo, not h.flaeche.visible and (h.glut == null or not h.glut.visible))
	ok("Tag und Dämmerung geprüft (%d / %d)" % [tage, gefaerbt], tage >= 20 and gefaerbt >= 2)
	# 3. Abendrot da, bei Wolken schwächer
	main.set_hour(21.1)
	main._sun_cache = [-1.0, Vector2.ZERO]
	main.weather = "clear"
	_tick(true)
	var klar: float = h.abendrot
	main.weather = "cloudy"
	_tick(true)
	ok("Abendrot klar %.2f > bewölkt %.2f > 0" % [klar, h.abendrot], klar > h.abendrot and h.abendrot > 0.0 and klar > 0.5)
	# 4. jedes Wetter hat sein Aussehen
	main.weather = "rain"
	main.thunder = true
	ok("Gewitter", h.wetter_art() == "thunder" and float(h.WETTER["thunder"][7]) == 1.0)
	main.thunder = false
	ok("Regen ohne Türme", h.wetter_art() == "rain" and float(h.WETTER["rain"][7]) == 0.0)
	for w in h.WETTER:
		ok("Werte " + w, (h.WETTER[w] as Array).size() == h.FELDER.size())
	var namen: Array = h.mat.shader.get_shader_uniform_list().map(func(u): return str(u["name"]))
	for k in h.FELDER + h.GLEICH + ["top_color", "horizon_color", "sonne_licht", "weg", "blitz", "rot", "blau", "glut", "ausgleich"]:
		ok("Shader kennt " + k, k in namen)
	# 5. aus bei Testlauf und Prüfstand
	if main.testrun != null:
		main.testrun.running = true
		ok("aus im Testlauf", not h.an())
		main.testrun.running = false
	if main.pruef != null:
		main.pruef.running = true
		ok("aus im Prüfstand", not h.an())
		main.pruef.running = false
	# 6. leichte Fassung: keine 3D-Textur, kein Tiefenbild
	for f in ["himmel.gdshader", "himmel_teile.gdshaderinc", "himmel_backen.gdshader"]:
		var tx: String = FileAccess.get_file_as_string("res://shaders/" + f)
		ok(f + " bleibt leicht", tx != "" and not tx.contains("sampler3D") and not tx.contains("hint_depth_texture") and not tx.contains("hint_screen_texture"))
	_ende()


func _ende() -> void:
	OS.set_environment("MW_HIMMEL", "")
	if errs.is_empty():
		print("Himmel-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Himmel-Test: " + " | ".join(errs))
		quit(1)
