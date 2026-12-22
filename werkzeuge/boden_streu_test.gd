extends SceneTree
## Test Grafik Schritt 3 «Boden» + Schritt 4 «Streuobjekte» im Bergtal (Besitzer 21.12.2026), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/boden_streu_test.gd" -- --no-update --no-inhalte
## Prüft:
##   1. Qualität «mittel», Foto-Texturen an: der Boden hat relief = 1 und alle Relief-Texturen (Farbe + Normale/Höhe)
##   2. Felsblöcke / Kalkblöcke als echte Felsformen (fels_objekt.gdshader) mit Wärme-Zwilling; gleich viele Hindernisse wie ohne
##   3. Geröll und Totholz da (Sommer), mit Sichtweite; Nahfeld (boden_nah.gd): Grasbüschel und Blumen um den Lagerplatz und um
##      die Kamera, wandert mit (ferne Felder werden frei), im Winter keines
##   4. Netze: jedes Dreieck zeigt mit der Vorderseite (im Uhrzeigersinn) nach aussen (sonst wären die Felsen unsichtbar)
##   5. Qualität «einfach» und Lite: relief = 0, keine Streuobjekte, Felsblöcke wie vorher (alte Formen)
## Ende: «Boden-Streu-Test OK» oder «SCRIPT ERROR: Boden-Streu-Test: …» (Exit-Code 0 / 1).

const Streu = preload("res://scripts/boden_streu.gd")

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


func _count(shader_end: String) -> Array:
	"""[MultiMeshInstance3D with a material whose shader ends with shader_end, instances]"""
	var bt = main.scenes.data.get("bergtal", null)
	var n := 0
	var inst := 0
	var vis_ok := true
	for c in bt.tal.find_children("*", "MultiMeshInstance3D", true, false):
		var mt = (c as MultiMeshInstance3D).material_override
		if mt is ShaderMaterial and (mt as ShaderMaterial).shader != null and (mt as ShaderMaterial).shader.resource_path.ends_with(shader_end):
			n += 1
			inst += (c as MultiMeshInstance3D).multimesh.instance_count
			if (c as MultiMeshInstance3D).visibility_range_end <= 0.0:
				vis_ok = false
	return [n, inst, vis_ok]


func _winding(mesh: ArrayMesh) -> int:
	"""triangles whose clockwise front does not face along their normals"""
	var bad := 0
	var a: Array = mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var nr: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	var n := idx.size() if idx.size() > 0 else v.size()
	for t in range(0, n, 3):
		var i0 := idx[t] if idx.size() > 0 else t
		var i1 := idx[t + 1] if idx.size() > 0 else t + 1
		var i2 := idx[t + 2] if idx.size() > 0 else t + 2
		var fn := (v[i1] - v[i0]).cross(v[i2] - v[i0])
		if fn.length() < 1e-9:
			continue
		var nn := nr[i0] + nr[i1] + nr[i2]
		if fn.dot(nn) > 0.0:                     # counter-clockwise seen from the normal = back face in Godot
			bad += 1
	return bad


func _f(v) -> float:
	return 0.0 if v == null else float(v)


func _scene(season: String) -> void:
	main.bt_season = season
	main.bt_spot = "felsnische"
	main.set_scene("bergtal")
	await wait(1.0)


func _run() -> void:
	await wait(2.0)
	main.foto_tex = true
	main._set_quality("medium")
	await _scene("sommer")
	var bt = main.scenes.data.get("bergtal", null)
	ok("Bergtal geladen", bt != null)
	if bt == null:
		_end()
		return
	# 1
	var gm: ShaderMaterial = bt._gm
	ok("Boden: photo = 1", float(gm.get_shader_parameter("photo")) > 0.5)
	ok("Boden: relief = 1 (mittel), Shader-Variante mit RELIEF", _f(gm.get_shader_parameter("relief")) > 0.5 and gm.shader.code.contains("#define RELIEF"))
	for k in ["kalk", "schutt", "erde", "rasen"]:
		ok("Boden: Textur %s + Normale" % k, gm.get_shader_parameter("t_" + k) is Texture2D and gm.get_shader_parameter("t_" + k + "_nh") is Texture2D)
	# 2
	var r := _count("fels_objekt.gdshader")
	ok("echte Felsformen: %d Gruppen, %d Steine/Blöcke/Geröll" % [r[0], r[1]], int(r[0]) > 10 and int(r[1]) > 500)
	ok("Felsblöcke haben Wärme-Zwilling", bt.tal.find_children("*", "MultiMeshInstance3D", true, false).any(
			func(c): return c.layers == 2 and c.multimesh.mesh == Streu.rock_mesh("round")))
	ok("Hindernisse da (%d)" % main.obstacles.size(), main.obstacles.size() > 20)
	var obst_med: int = main.obstacles.size()
	Streu.test_aus = true
	await _scene("sommer")
	var obst_alt: int = main.obstacles.size()
	Streu.test_aus = false
	ok("gleich viele Hindernisse wie mit den alten Formen (%d / %d)" % [obst_med, obst_alt], obst_med == obst_alt)
	await _scene("sommer")
	bt = main.scenes.data.get("bergtal", null)
	# 3
	ok("Streu: Geröll %s, Totholz %s" % [bt.info.get("geroell"), bt.info.get("totholz")],
			int(bt.info.get("geroell", 0)) > 1000 and int(bt.info.get("totholz", 0)) > 200)
	var w := _count("totholz.gdshader")
	ok("Totholz mit Sichtweite", int(w[0]) > 0 and bool(w[2]))
	print("  Listen: %s ms" % bt.info.get("streu_ms"))
	# Nahfeld: Grasbüschel und Blumen um die Kamera (auf der Blumenmatte), wandert mit
	var nah = bt.tal.get_node_or_null("boden_nah")
	ok("Nahfeld da", nah != null)
	if nah != null:
		var BT = bt.get_script()
		var fl: Vector2 = BT.FLOWERS
		main.view_cam.global_position = bt.WG(fl.x, fl.y, 1.7)
		var t0 := Time.get_ticks_msec()
		nah.fill_now()
		var ms := Time.get_ticks_msec() - t0
		var g := _count("halme_nah.gdshader")
		var f := _count("blumen_streu.gdshader")
		var n1: int = nah.cells.size()
		print("  Nahfeld: %d Felder, %d Büschel, %d Blumen-Gruppen, %d ms (%.1f ms je Feld)" % [n1, g[1], f[1], ms, ms / maxf(1.0, n1)])
		ok("Nahfeld: Grasbüschel (%d) und Blumen (%d) um die Kamera, mit Sichtweite" % [g[1], f[1]],
				int(g[1]) > 3000 and int(f[1]) > 100 and bool(g[2]) and bool(f[2]))
		print("  Nahfeld Blumenmatte, Gründe: ", nah.stat)
		var dmax := 0.0
		var dsum := 0.0
		var gmax := 0.0
		for qi in range(400):                                # Höhe des Nahfelds gegen H() (bilinear) und main.ground_y
			var qx := -44.0 + (qi % 20) * 1.37
			var qz := 91.0 + (qi / 20) * 1.37
			var dd: float = absf(nah._h(qx, qz) - BT.H(qx, qz))
			dmax = maxf(dmax, dd)
			dsum += dd
			var wp: Vector3 = bt.WG(qx, qz)
			gmax = maxf(gmax, absf(float(main.ground_y(wp.x, wp.z)) - wp.y))
		print("  Höhe Nahfeld gegen H(): max %.3f m, Mittel %.3f m; main.ground_y gegen H(): max %.3f m" % [dmax, dsum / 400.0, gmax])
		nah.stat = {}
		for k in nah._wanted(Vector2(-30, 105), 14.0):       # (die Wiese der Ansicht nah_wiese)
			if not nah.cells.has(k):
				nah._build(k)
		print("  Nahfeld Wiese (-30, 105), Gründe: ", nah.stat, " Zone ", BT.zone(-30.0, 105.0), " Wald ", snappedf(bt.forest_k(-30.0, 105.0, BT.H(-30.0, 105.0)), 0.01),
				" Farbe ", nah._col(-30.0, 105.0), " Hütte ", snappedf(Vector2(-30, 105).distance_to(BT.HUT), 1.0), " m")
		main.view_cam.global_position = bt.WG(fl.x + 300.0, fl.y, 1.7)
		nah.fill_now()
		await wait(0.3)
		var mid := Vector2i(int(floor(fl.x / nah.CELL)), int(floor(fl.y / nah.CELL)))
		ok("Nahfeld wandert mit: das alte Feld ist frei, nicht mehr Felder als vorher (%d / %d)" % [nah.cells.size(), n1],
				not nah.cells.has(mid) and nah.cells.size() <= n1 + 30)
	# 4
	var bad := 0
	for k in ["round", "slab", "block", "karst0", "karst1", "karst2", "karst3"]:
		bad += _winding(Streu.rock_mesh(k))
	for v in range(3):
		bad += _winding(Streu.stones_mesh(v))
	for k in ["log0", "log1", "stump", "sticks"]:
		bad += _winding(Streu.wood_mesh(k))
	ok("alle Dreiecke zeigen nach aussen (falsch: %d)" % bad, bad == 0)
	# winter: no flowers, rocks with snow
	await _scene("winter")
	bt = main.scenes.data.get("bergtal", null)
	ok("Winter: kein Nahfeld (keine Büschel, keine Blumen)", bt.tal.get_node_or_null("boden_nah") == null
			and int(_count("blumen_streu.gdshader")[0]) == 0 and int(_count("halme_nah.gdshader")[0]) == 0)
	# 5
	main._set_quality("simple")
	await _scene("sommer")
	bt = main.scenes.data.get("bergtal", null)
	ok("«einfach»: relief = 0, Shader ohne RELIEF (keine zusätzlichen Texturen)", _f(bt._gm.get_shader_parameter("relief")) < 0.5 and not bt._gm.shader.code.contains("#define RELIEF"))
	ok("«einfach»: keine Streuobjekte, alte Felsformen, kein Nahfeld", int(_count("fels_objekt.gdshader")[0]) == 0 and not bt.info.has("geroell")
			and bt.tal.get_node_or_null("boden_nah") == null)
	main._set_quality("medium")
	await wait(0.2)
	ok("Wechsel auf «mittel» schaltet das Relief ein", _f(bt._gm.get_shader_parameter("relief")) > 0.5 and bt._gm.shader.code.contains("#define RELIEF"))
	main.set_grafik_mode("lite")
	await wait(0.5)
	await _scene("sommer")
	bt = main.scenes.data.get("bergtal", null)
	ok("Lite: photo = 0, relief = 0, Shader ohne RELIEF", _f(bt._gm.get_shader_parameter("photo")) < 0.5 and _f(bt._gm.get_shader_parameter("relief")) < 0.5
			and not bt._gm.shader.code.contains("#define RELIEF"))
	ok("Lite: keine Streuobjekte, kein Nahfeld", int(_count("fels_objekt.gdshader")[0]) == 0 and not bt.info.has("geroell")
			and bt.tal.get_node_or_null("boden_nah") == null)
	main.set_grafik_mode("normal")
	var T = load("res://scripts/bergtal_texturen.gd")
	ok("Browser und ANGLE (nur 16 Textur-Plätze): kein Relief, sonst schon", T.plaetze_knapp(true, "WebKit WebGL")
			and T.plaetze_knapp(false, "ANGLE (VMware, Direct3D11)") and not T.plaetze_knapp(false, "Mesa Intel(R) HD Graphics 4600 (HSW GT2)"))
	_end()


func _end() -> void:
	if errs.is_empty():
		print("Boden-Streu-Test OK (%d Punkte)" % n_ok)
		quit(0)
	else:
		push_error("Boden-Streu-Test: " + ", ".join(errs))
		print("SCRIPT ERROR: Boden-Streu-Test: ", ", ".join(errs))
		quit(1)
