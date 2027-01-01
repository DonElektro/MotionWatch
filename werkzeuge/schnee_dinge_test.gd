extends SceneTree
## Test: Schnee auf Pflanzen, Zelten und festen Dingen (schnee_dinge.gd, schnee_ding.gdshader, dreizehn Pflanzen- und Zelt-Shader).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/schnee_dinge_test.gd" -- --no-update --no-inhalte
## Mit Bild (xvfb-run -a … --rendering-driver opengl3) kommt der Bildvergleich dazu: ohne Schnee ist jedes Bild gleich wie mit den
## Shadern ohne Schnee, und mit Schnee sieht eine Kamera ohne die Ebenen 128 und 1024 genau dasselbe wie ohne (höchstens 0,5 von 255).
##   --nur 0|1|2: nur dieser Ort   --nur-bild: nur der Bildvergleich   --ohne-tausch: nur die Kameras vergleichen
##   --aus <ordner>: Bilder ablegen
##   --alt <ordner>: dort liegende frühere Fassungen der Shader (<name>.gdshader) statt der ausgeschalteten von heute vergleichen
## Ende: «Schnee-Dinge-Test OK» oder «SCRIPT ERROR: …» (Exit-Code 0 / 1)

const SHADER := ["grass_wind", "gras_halme", "halme_nah", "blumen_streu", "farn", "foliage", "blatt_karten", "baum_karten", "baum_fern",
		"zeltstoff", "tent_wind", "zeltwind", "rinde"]
const LAGE := Vector4(1.0, 0.12, 0.0, 1.0)
var errs := 0
var main
var dinge
var vp: SubViewport
var cam: Camera3D


func ok(was: String, cond: bool) -> void:
	print("  ok      " if cond else "  FEHLER  ", was)
	if not cond:
		errs += 1


func _initialize() -> void:
	OS.set_environment("MW_SCHNEE", "alt")               # schnee.gd bleibt aus: hier stellt nur dieser Test den Schnee
	if DisplayServer.get_name() != "headless":
		root.disable_3d = true
		RenderingServer.render_loop_enabled = false     # gezeichnet wird nur für den Bildvergleich (_foto)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _lage(v: Vector4) -> void:
	RenderingServer.global_shader_parameter_set("schnee_lage", v)


func _stellen(mitte: Vector3) -> int:
	"""anlegen lassen, bis alles steht; gibt die Anzahl Bilder zurück"""
	dinge.stellen(1.0, mitte)
	dinge._t = 0.0
	dinge._mitte_alt = Vector3.INF
	var n := 0
	while n < 3000:
		n += 1
		await process_frame
		if dinge.fertig():
			break
	return n


func _alle() -> Array:
	return root.find_children("*", "GeometryInstance3D", true, false).filter(func(g: Node) -> bool:
			var o: Material = (g as GeometryInstance3D).material_overlay
			return o is ShaderMaterial and (o as ShaderMaterial).shader.resource_path.ends_with("schnee_ding.gdshader"))


func _neues_auto(neues: Node3D) -> void:
	"""dasselbe wie bei den Kisten: Schnee auf dem Blech, keiner auf den Scheiben, und er geht wieder"""
	var v: Node = main.scenes.root.get_node("fahrzeuge_neu")
	var vorher = main.schnee.dinge
	main.schnee.dinge = dinge
	v.stand(true)
	var blech: MeshInstance3D = neues.get_node("blech")
	var glas: MeshInstance3D = neues.get_node("glas")
	var decke: MeshInstance3D = neues.get_node("schnee")
	ok("neues Auto trägt Schnee (gleicher Schattierer, %d Dreiecke)" % (decke.mesh.get_faces().size() / 3), blech.is_visible_in_tree() and decke.is_visible_in_tree()
			and decke.mesh.get_faces().size() > 300 and (decke.material_override as ShaderMaterial).shader == load("res://shaders/schnee_ding.gdshader")
			and decke.mesh.get_aabb().end.y > 1.3 and not dinge.an.has(blech.get_instance_id()))
	ok("neues Auto: Schnee nur auf den Ebenen des Fensters, ohne Schatten", decke.layers == 1152 and decke.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	ok("neues Auto: keiner auf den Scheiben, keiner im Innenraum", glas.mesh != null and glas.material_overlay == null
			and int((decke.material_override as ShaderMaterial).get_shader_parameter("raeume")) == 1)
	dinge._soll = false
	v.stand(true)
	ok("neues Auto: geht wieder weg", not decke.visible)
	dinge._soll = true
	main.schnee.dinge = vorher


func _run() -> void:
	main.eco_idle = false                                # ohne Fenster und mit leerem HOME ruht der Simulator sonst
	main._check_active()
	main.auto_perf = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	main._set_quality("nice")
	for i in range(10):
		await process_frame
	main.set_scene("camping")
	for i in range(30):
		await process_frame
	dinge = load("res://scripts/schnee_dinge.gd").new()
	dinge.main = main
	if "--nur-bild" in OS.get_cmdline_user_args():
		main.add_child(dinge)
		await _bilder()
		_ende()
		return
	var boden: Array = []
	for i in range(200):
		boden.append(main.ground_y(-30.0 + i * 0.3, 20.0 - i * 0.37))
	# 1. feste Dinge
	OS.set_environment("MW_AUTOS", "alt")                # das alte Auto aus Kisten: trägt Schnee von schnee_dinge.gd
	main.scenes.static_car(Vector3(6.0, 0.0, -9.0), 0.5, Color(0.6, 0.1, 0.1))
	var auto: Node3D = main.scenes.root.get_child(main.scenes.root.get_child_count() - 1)
	OS.set_environment("MW_AUTOS", "")
	main.scenes.static_car(Vector3(14.0, 0.0, -9.0), 0.5, Color(0.6, 0.1, 0.1))
	var neues: Node3D = main.scenes.root.find_child("auto_neu", true, false)      # das schöne Auto: auto_einbau.gd legt dieselbe Schicht auf
	main.scenes._fence(Vector3(0, 0, -13), Vector3(10, 0, -13))
	var karussell := MeshInstance3D.new()                # bewegt sich
	karussell.mesh = BoxMesh.new()
	karussell.material_override = StandardMaterial3D.new()
	main.scene_parent.add_child(karussell)
	karussell.position = Vector3(2, 1, -3)
	var fremd := MeshInstance3D.new()                    # trägt schon eine andere zweite Schicht
	fremd.mesh = BoxMesh.new()
	fremd.material_override = StandardMaterial3D.new()
	fremd.material_overlay = StandardMaterial3D.new()
	main.scene_parent.add_child(fremd)
	fremd.position = Vector3(3, 1, -3)
	_lage(LAGE)
	dinge.stellen(1.0, Vector3(0, 2, 0))
	ok("hängt sich selbst ein", dinge.is_inside_tree())
	var bilder := await _stellen(Vector3(0, 2, 0))
	var da := _alle()
	ok("angelegt: %d Schichten in %d Bildern (verteilt)" % [da.size(), bilder], da.size() >= 20 and da.size() <= 150 and bilder >= 10)
	ok("Buchführung stimmt", da.size() == dinge.an.size())
	var autoteile := auto.get_children().filter(func(c: Node) -> bool: return c in da).size()
	ok("Auto trägt Schnee (%d Teile)" % autoteile, autoteile >= 3)
	_neues_auto(neues)
	var falsch: Array = []
	for g in da:
		var x := g as GeometryInstance3D
		var mo: Material = x.material_override
		if not main.scene_parent.is_ancestor_of(x) or main.visitors.is_ancestor_of(x) or (x.layers & 1) == 0:
			falsch.append(["Ort", x])
		if mo is BaseMaterial3D and ((mo as BaseMaterial3D).albedo_color.is_equal_approx(Color(0.15, 0.2, 0.25)) or (mo as BaseMaterial3D).emission_enabled \
				or (mo as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED):
			falsch.append(["Glas oder Licht", x])
		if mo is ShaderMaterial or mo == main.window_mat:
			falsch.append(["Stoff", x])
	ok("nichts auf Menschen, Tieren, Glas, Leuchten, Stoff %s" % [falsch], falsch.is_empty())
	ok("fremde zweite Schicht bleibt", fremd.material_overlay is StandardMaterial3D)
	ok("Karussell trägt Schnee, solange es steht", karussell in da)
	karussell.rotation.y = 0.4
	await _stellen(Vector3(0, 2, 0))
	ok("was sich bewegt, verliert ihn", karussell.material_overlay == null)
	await _stellen(Vector3(0, 2, 0))
	ok("und bekommt ihn nicht wieder", karussell.material_overlay == null)
	var h: Array = dinge.hauben.values()
	ok("Hecken tragen eine Haube (%d), nur auf den Ebenen des Fensters und ohne Schatten" % h.size(), h.size() >= 2 and h.all(func(x: Array) -> bool:
			var g := x[1] as GeometryInstance3D
			return g.layers == 1152 and g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF))
	# 2. Boden, Hindernisse
	var gleich := true
	for i in range(200):
		gleich = gleich and boden[i] == main.ground_y(-30.0 + i * 0.3, 20.0 - i * 0.37)
	ok("ground_y unverändert", gleich)
	# 3. abräumen
	dinge.stellen(0.0, Vector3.ZERO)
	ok("Deckung 0: alles weg", _alle().is_empty() and dinge.an.is_empty())
	ok("fremde Schicht bleibt auch jetzt", fremd.material_overlay is StandardMaterial3D)
	await _stellen(Vector3(0, 2, 0))
	ok("wieder da", not _alle().is_empty())
	dinge.weg()
	ok("weg(): alles weg", _alle().is_empty() and dinge.hauben.is_empty() and dinge.get_child_count() == 0)
	for i in range(20):
		await process_frame
	ok("weg() bleibt weg", _alle().is_empty())
	# 4. Lite: höchstens 30 bis 25 m
	Engine.set_meta("lite", true)
	await _stellen(Vector3(0, 2, 0))
	ok("Lite: %d Schichten" % _alle().size(), _alle().size() > 0 and _alle().size() <= 30)
	Engine.set_meta("lite", false)
	# 5. die Shader haben ihren Schalter
	for n in SHADER + ["schnee_ding"]:
		var code: String = (load("res://shaders/%s.gdshader" % n) as Shader).code
		ok("%s fragt die Ebenen der Kamera" % n, code.count("schnee_deckung(CAMERA_VISIBLE_LAYERS)") == 1 and code.contains("schnee_teile.gdshaderinc"))
	ok("Schicht wirft keinen Schatten (durchsichtig gezeichnet)", (load("res://shaders/schnee_ding.gdshader") as Shader).code.contains("depth_draw_never"))
	if DisplayServer.get_name() == "headless":
		print("  (ohne Bild: Bildvergleich ausgelassen)")
	else:
		await _bilder()
	# 6. Szene wechseln, während Schichten liegen und gesucht wird
	_lage(LAGE)
	await _stellen(Vector3(0, 2, 0))
	dinge._t = 0.0
	await process_frame
	main.set_scene("bauernhof")
	for i in range(20):
		await process_frame
	await _stellen(Vector3(0, 2, 0))
	ok("Bauernhof: %d Schichten" % _alle().size(), _alle().size() >= 10 and _alle().size() == dinge.an.size())
	dinge.queue_free()
	await process_frame
	await process_frame
	ok("Knoten weg: alles weg", _alle().is_empty())
	_lage(Vector4.ZERO)
	_ende()


func _ende() -> void:
	print("Schnee-Dinge-Test OK" if errs == 0 else "SCRIPT ERROR: Schnee-Dinge-Test: %d Fehler" % errs)
	quit(0 if errs == 0 else 1)


# ---- Bildvergleich --------------------------------------------------------------------------------------------------------
func _foto(v: SubViewport) -> Image:
	RenderingServer.render_loop_enabled = true
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await RenderingServer.frame_post_draw
	var im: Image = null                                 # hellstes von vier (Zeichenfehler der Software-Grafik)
	var hell := -1.0
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b := v.get_texture().get_image()
		b.convert(Image.FORMAT_RGB8)
		var s := 0
		for x in b.get_data():
			s += x
		if s > hell:
			hell = s
			im = b
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	RenderingServer.render_loop_enabled = false
	return im


func _anders(a: Image, b: Image) -> Array:
	"""[mittlere, grösste Abweichung] von 255"""
	var x := a.get_data()
	var y := b.get_data()
	var s := 0
	var g := 0
	for i in range(x.size()):
		var d := absi(x[i] - y[i])
		s += d
		g = maxi(g, d)
	return [float(s) / x.size(), g]


func _bilder() -> void:
	var a := OS.get_cmdline_user_args()
	var alt := a[a.find("--alt") + 1] if "--alt" in a else ""
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.white_light.visible = false
	for l in root.find_children("*", "SpotLight3D", true, false):
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.size = Vector2i(400, 225)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.process_mode = Node.PROCESS_MODE_ALWAYS
	root.add_child(vp)
	cam = Camera3D.new()
	cam.fov = 62.0
	vp.add_child(cam)
	cam.current = true
	dinge.process_mode = Node.PROCESS_MODE_ALWAYS
	var orte := [["camping", Vector3(5.6, 1.9, -3.4), Vector3(1.4, 0.6, -8.2)], ["camping", Vector3(-3, 2.2, -14), Vector3(10, 2.8, -34)],
			["bergtal", Vector3(7.0, 2.2, 9.0), Vector3(-3.0, 1.2, -6.0)]]
	if "--nur" in a:                                          # 0, 1 oder 2: nur dieser Ort (jeder braucht mit der Software-Grafik Minuten)
		orte = [orte[int(a[a.find("--nur") + 1])]]
	for ort in orte:
		dinge.weg()
		_lage(Vector4.ZERO)
		if main.scene != ort[0]:
			main.bt_season = "sommer"
			main.jahreszeiten.set_mode("sommer")                  # (Bergtal-Winter: dort liegt der Schnee schon für alle Kameras)
			main.set_scene(ort[0])
			await create_timer(8.0).timeout
		main.set_hour(12.5)
		main._sun_cache = [-1.0, Vector2.ZERO]
		main._update_sky()
		await create_timer(1.0).timeout
		var p: Vector3 = ort[1]
		var z: Vector3 = ort[2]
		p.y += main.ground_y(p.x, p.z)
		z.y += main.ground_y(z.x, z.z)
		cam.look_at_from_position(p, z)
		cam.far = main.view_cam.far
		main.view_cam.global_transform = cam.global_transform
		await create_timer(1.0).timeout
		paused = true
		Engine.time_scale = 0.0                               # auch die Uhr der Shader steht
		var fenster: int = main.view_cam.cull_mask
		cam.cull_mask = fenster
		var ohne := await _foto(vp)
		var frueher := ohne
		var d: Array = []
		if not "--ohne-tausch" in a:
			var nochmals := await _foto(vp)
			var rauschen := _anders(ohne, nochmals)
			var merk := {}
			for n in SHADER:                                      # dieselben Materialien mit den Shadern ohne Schnee
				var sh := load("res://shaders/%s.gdshader" % n) as Shader
				merk[sh] = sh.code
				sh.code = FileAccess.get_file_as_string(alt.path_join(n + ".gdshader")) if alt != "" \
						else sh.code.replace("schnee_deckung(CAMERA_VISIBLE_LAYERS)", "0.0")
			frueher = await _foto(vp)
			for sh in merk:                                       # Gegenprobe: der Tausch der Shader wirkt wirklich
				(sh as Shader).code = str(merk[sh]).replace("schnee_deckung(CAMERA_VISIBLE_LAYERS)", "1.0")
			var gegen := _anders(ohne, await _foto(vp))
			ok("%s: Gegenprobe, eingeschaltete Shader ändern das Bild (%.2f)" % [ort[0], gegen[0]], gegen[0] > 0.3)
			for sh in merk:
				(sh as Shader).code = merk[sh]
			d = _anders(ohne, frueher)
			ok("%s: ohne Schnee wie früher, Abweichung %.3f, grösste %d (Rauschen %.3f / %d)%s" % [ort[0], d[0], d[1], rauschen[0], rauschen[1],
					" gegen frühere Shader" if alt != "" else ""], d[0] <= 0.5)
		cam.cull_mask = fenster & ~1152
		var kam_ohne := await _foto(vp)
		var kopf: SubViewport = main.vps[0]
		var kopf_ohne := await _foto(kopf)
		_lage(LAGE)
		await _stellen(cam.global_position)
		var kam_mit := await _foto(vp)
		var kopf_mit := await _foto(kopf)
		cam.cull_mask = fenster
		var mit := await _foto(vp)
		d = _anders(kam_ohne, kam_mit)
		ok("%s: Kamera ohne die Ebenen 128 und 1024 sieht keinen Schnee, Abweichung %.3f, grösste %d, %d Schichten" % [ort[0], d[0], d[1], dinge.an.size()], d[0] <= 0.5)
		d = _anders(kopf_ohne, kopf_mit)
		ok("%s: Kopf-Kamera von MoveEye gleich, Abweichung %.3f, grösste %d" % [ort[0], d[0], d[1]], d[0] <= 0.5)
		d = _anders(ohne, mit)
		ok("%s: das Fenster sieht ihn, Abweichung %.1f" % [ort[0], d[0]], d[0] > 1.0)
		if "--aus" in a:
			var o := a[a.find("--aus") + 1]
			for e in [["ohne", ohne], ["frueher", frueher], ["mit", mit], ["kam_ohne", kam_ohne], ["kam_mit", kam_mit]]:
				(e[1] as Image).save_png("%s/%s%d_%s.png" % [o, ort[0], int(p.x), e[0]])
		Engine.time_scale = 1.0
		paused = false
	dinge.weg()
	_lage(Vector4.ZERO)
