extends SceneTree
## Test (ohne Bild): «Grafik Wasser / Himmel / Ultra» (grafik_natur.gd, grafik_ultra.gd, Stufe «Ultra» in quality.gd / grafik_hoch.gd).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/grafik_natur_test.gd"
## Ende: «Grafik-Natur-Test OK» oder «SCRIPT ERROR: Grafik-Natur-Test: …» (Exit-Code 0 / 1).
## Bilder vorher / nachher: werkzeuge/gfx_himmel_bilder.gd (unter Xvfb, Normal / Hoch / Ultra).

var errs := []


func ok(what: String, cond: bool) -> void:
	if not cond:
		errs.append(what)


func _init() -> void:
	var Q = load("res://scripts/quality.gd")
	var H = load("res://scripts/grafik_hoch.gd")
	var N = load("res://scripts/grafik_natur.gd")
	var U = load("res://scripts/grafik_ultra.gd")
	ok("Ultra ist geladen", U != null)
	# 1. Stufe «Ultra» im Menü, nie automatisch
	ok("Ultra in MODES", Q.MODES.any(func(m): return m[0] == "ultra"))
	ok("mode_id ultra", Q.mode_id("ultra") == "ultra")
	ok("mode_name Ultra", Q.mode_name("ultra") == "Ultra")
	ok("auto bleibt auto", Q.mode_id("auto") == "auto")
	ok("Ultra nach Hoch", Q.MODES.map(func(m): return m[0]).find("ultra") > Q.MODES.map(func(m): return m[0]).find("hoch"))
	# 2. Befehlszeile und Menü-Liste
	ok("--grafik ultra", H._arg_stufe(["--grafik", "ultra"]) == "ultra")
	ok("--ultra", H._arg_stufe(["--ultra"]) == "ultra")
	ok("--hoch", H._arg_stufe(["--hoch"]) == "hoch")
	ok("--grafik normal", H._arg_stufe(["--grafik", "normal"]) == "")
	ok("_arg_hoch ultra", H._arg_hoch(["--grafik", "ultra"]))
	ok("modes() mit Ultra", H.modes().any(func(m): return m[0] == "ultra"))
	ok("FWD_STUFEN", "ultra" in H.FWD_STUFEN and "hoch" in H.FWD_STUFEN)
	# 3. Stufe der Natur: ohne main = 0 (wie bisher)
	ok("stufe(null) = 0", N.stufe(null) == 0)
	# 4. Farbe der Sonne in Wolkenhöhe: mittags fast weiss, am Horizont rot, deutlich darunter dunkel
	var noon: Color = N.sonne_farbe(60.0)
	var low: Color = N.sonne_farbe(1.0)
	var under: Color = N.sonne_farbe(-6.0)
	ok("Mittag hell (%s)" % noon, noon.r > 0.9 and noon.b > 0.8)
	ok("Abend rot (%s)" % low, low.r > low.g * 1.8 and low.g > low.b and low.b < 0.2)
	ok("unter dem Horizont dunkel (%s)" % under, under.r < 0.01)
	ok("1° noch Licht", low.r > 0.2)
	# 5. Rauschen
	ok("Wolken 3D", N.tex("wolken3d") is NoiseTexture3D)
	ok("Wolkenkarte", N.tex("wolkenkarte") is NoiseTexture2D)
	ok("Wellen (Normalkarte)", N.tex("wellen") is NoiseTexture2D and (N.tex("wellen") as NoiseTexture2D).as_normal_map)
	ok("Tropfen", N.tex("tropfen") is GradientTexture2D)
	ok("einmal pro Sitzung", N.tex("wellen") == N.tex("wellen"))
	# 6. Shader: alte Werte = wie bisher (0), neue Dateien laden
	var sky: String = FileAccess.get_file_as_string("res://shaders/sky.gdshader")
	for u in ["uniform float atmo = 0.0;", "uniform float wolken_q = 0.0;", "if (wolken_q <= 0.5) {", "AT_CUBEMAP_PASS"]:
		ok("sky.gdshader: " + u, sky.contains(u))
	var see: String = FileAccess.get_file_as_string("res://shaders/bergsee.gdshader")
	ok("bergsee: wellen_k = 0 still", see.contains("uniform float wellen_k = 0.0;"))
	for f in ["res://shaders/bach.gdshader", "res://shaders/wasserfall.gdshader"]:
		var sh = load(f)
		ok(f + " lädt", sh is Shader and (sh as Shader).code.contains("shader_type spatial"))
	# 6b. Stufen: Normal = eine Wolkenschicht (billig), echte Wolken erst ab Hoch; Dunst über dem Tal ab Normal; die Schalter
	# der Bild-Werkzeuge stehen ab Werk auf «aus»; See und Bach stehen für die Kameras von MoveEye still (Helfer-Ebene)
	ok("test_stufe ab Werk aus", N.test_stufe == -1)
	ok("Dunst über dem Tal ab Normal, nicht unter MSAA 2× (Forward+)", N.dunst_ab == 1 and N.dunst_msaa2 == false)
	ok("sky: eine Schicht für Normal", sky.contains("vec4 wolken_flach(") and sky.contains("wolken_q < 1.5"))
	var bach: String = FileAccess.get_file_as_string("res://shaders/bach.gdshader")
	for t in [see, bach]:
		ok("Wasser still für MoveEye", t.contains("CAMERA_VISIBLE_LAYERS") and t.contains("uniform int helfer_ebene = 128;"))
	ok("See ohne Bild- / Tiefen-Textur (Normal bleibt billig)", not see.contains("hint_screen_texture") and not see.contains("hint_depth_texture"))
	ok("Bach ohne Bild- / Tiefen-Textur", not bach.contains("hint_screen_texture") and not bach.contains("hint_depth_texture"))
	ok("Helfer-Ebene = 128", int(load("res://scripts/main.gd").HELPER_LAYER) == 128)
	# 6c. Belichtungs-Automatik von Hoch / Ultra: nur in der Dämmerung begrenzt, Tag und Nacht wie bisher
	ok("Belichtung Tag unverändert", is_zero_approx(H.belichtung_daemmerung(40.0)) and is_zero_approx(H.belichtung_daemmerung(14.0)))
	ok("Belichtung Nacht unverändert", is_zero_approx(H.belichtung_daemmerung(-20.0)))
	ok("Belichtung Dämmerung begrenzt", H.belichtung_daemmerung(2.0) > 0.99 and H.DAEMMER_ISO < 400.0)
	ok("feine Wellen", N.tex("wellen_fein") is NoiseTexture2D)
	ok("See: Land-Bild für den Spiegel", see.contains("uniform sampler2D horizon2"))
	# 7. Gischt: weiche Teilchen, kein Schatten
	var gi: CPUParticles3D = N.gischt(20, Vector3.ONE, 2.0)
	ok("Gischt", gi.amount == 20 and gi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and gi.mesh is QuadMesh)
	gi.free()
	# 8. Sichtweite Ultra: Anfang / Ende × WEIT, zurück wie vorher
	var host := Node3D.new()
	var a := MeshInstance3D.new()
	a.visibility_range_end = 100.0
	var b := MeshInstance3D.new()
	b.visibility_range_begin = 80.0
	host.add_child(a)
	host.add_child(b)
	U._vis.clear()
	for g in [a, b]:
		U._vis[g.get_instance_id()] = [weakref(g), g.visibility_range_begin, g.visibility_range_end]
		g.visibility_range_begin *= U.WEIT
		g.visibility_range_end *= U.WEIT
	ok("weiter", is_equal_approx(a.visibility_range_end, 160.0) and is_equal_approx(b.visibility_range_begin, 128.0))
	U._zurueck()
	ok("zurück", is_equal_approx(a.visibility_range_end, 100.0) and is_equal_approx(b.visibility_range_begin, 80.0))
	host.free()
	# 9. Texte in allen Sprachen
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Ultra (globale Beleuchtung, beste Schatten, Volumen-Nebel, weite Sicht – nur für starke PCs)",
			"Ultra – auf diesem Rechner nicht möglich (keine Grafikkarte mit Vulkan)", "Ultra aktiv (Forward+ / Vulkan)",
			"Ultra gewählt, aber aus: ", "Grafik «Ultra» geht nicht zusammen mit «Lite».",
			"Grafik «Ultra»: der Simulator startet jetzt mit Vulkan neu (braucht eine sehr gute Grafikkarte) …"]:
		var e = tx.get(k, {})
		ok("Text «%s» in en / fr / it / rm" % k, typeof(e) == TYPE_DICTIONARY and e.has("en") and e.has("fr") and e.has("it") and e.has("rm"))
	if errs.is_empty():
		print("Grafik-Natur-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Grafik-Natur-Test: " + " | ".join(errs))
		quit(1)
