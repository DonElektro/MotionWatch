extends SceneTree
## Vergleichsbilder der Landschaft: die Kapitel 1 bis 7 der Grossvater-Geschichte, so wie sie ein Spieler sieht (Folgekamera),
## alle gleich gross und in der gleichen Qualitätsstufe. Dazu die Bildrate jeder Stelle (nur dieses Bild, ohne VSync).
##   cd simulator3d && HOME=<test-home> <godot> --path . --disable-vsync -s "$PWD/../werkzeuge/kit_land_bilder.gd" -- \
##     --no-update --no-tour --grafik normal --qual medium --kapitel 6 --aus <prefix_> [--nur wiese,urwald] [--messen 4] [--vergleich alt,neu,neu30] [--groesse 1280x720]
## Aufgenommen wird das FENSTER des Spiels (ohne Anzeigen). Ein eigener Viewport zeigte Falsches (belegt 24.12.2026, --probe): ohne 3D im
## Fenster rechnet Godot das Himmelslicht nicht nach (Boden grau wie Schnee), und der Taldunst liest mit MSAA eine falsche Tiefe (See
## flach blau).
## Schreibt <prefix>k<N>_<name>.png und druckt «LAND k6_wiese fps … draw … dreiecke …». Auf dem HP: werkzeuge/land_bilder_hp.py.

# (weather at the end: a jump to a scene leaves out the films before it, and they change the weather - without it Kapitel 1 stays in the
# rain of its first scene, Kapitel 4 in the fog)
# name, start scene, figure at [s, q] or "tal": [x, z], looking at the same way, hour (0 = as the chapter has it)
const ORTE := {
	1: [["ankunft", "s01_ankunft", [-16.0, -1.5], [0.0, 0.0], 15.5, "rain"], ["stube", "s02_ofen", [-1.0, 1.0], [2.6, 3.0], 17.0, "cloudy"],
		["abend", "s06_moveeye", [-8.0, 3.0], [0.0, 1.0], 19.6, "clear"], ["nacht", "s08_holzstapel", [-9.0, 7.0], [0.0, 3.0], 20.3, "clear"],
		["huette", "s10_morgen", [-15.0, -3.5], [0.0, 0.0], 10.0, "clear"], ["wiese", "s10_morgen", [-9.0, 6.0], [-30.0, 14.0], 10.0, "clear"],
		["schopf", "s10_morgen", [-3.0, 7.5], [1.0, 5.5], 10.0, "clear"]],
	2: [["schlucht", "s02_schlucht", [8.0, 0.0], [26.0, 0.0], 0.0], ["riegelwand", "s03_maggie_riegel", [29.0, 0.6], [37.0, 0.4], 0.0]],
	3: [["see", "s04_floss", [1.0, 2.0], [28.0, 26.5], 11.6], ["spur", "s02_duft", [64.0, -2.0], [46.0, -9.0], 11.6], ["bach", "s03_blockfeld", [28.5, -7.2], [12.0, -6.0], 11.6],
		["strand", "s04_floss", [14.0, 1.0], [4.0, 1.0], 11.6], ["ufer", "s02_duft", [66.0, 0.5], [80.0, 9.0], 11.6], ["seeblock", "s07_kiste", [42.0, 34.6], [42.0, 38.0], 11.6],
		["feuer", "s11_feuer", [4.5, 0.2], [2.0, -2.0], 19.7]],
	4: [["fels", "s03_peilung", [18.0, 0.0], [25.0, 0.0], 0.0], ["klar", "s03_peilung", [18.0, 0.0], [25.0, 0.0], 11.0, "clear"],
		["querung", "s05_querung", [33.8, -2.6], [40.0, -3.6], 10.5, "clear"]],
	5: [["nacht", "s02_wind", [35.0, 0.0], [44.0, 0.0], 0.0], ["nacht2", "s02_wind", [30.0, 0.0], [40.0, 0.0], 0.0], ["grat", "s07_gipfel", [84.0, 0.0], [99.0, 0.0], 9.0, "clear"], ["gipfel", "s09_sonnenaufgang", [126.0, 0.4], [134.0, 1.0], 8.4, "clear"]],
	6: [["wiese", "", {"tal": [-1292, 705]}, {"tal": [-1330, 755]}, 9.7], ["urwald", "", {"tal": [-1155, 432]}, {"tal": [-1168, 458]}, 9.7],
		["talende", "", {"tal": [-1388, 818]}, {"tal": [-1404, 880]}, 9.7], ["bach", "", {"tal": [-1268, 668]}, {"tal": [-1290, 700]}, 9.7],
		["schlucht", "", {"tal": [-1202.5, 532.3]}, {"tal": [-1210.8, 550.5]}, 12.5], ["band", "", {"tal": [-905, 488]}, {"tal": [-1024, 430]}, 9.7],
		["zurueck", "", {"tal": [-935, 474]}, {"tal": [-884, 495]}, 9.7]],
	7: [["wiese", "", {"k7": [196.0, 3.0]}, {"k7": [221.0, -2.0]}, 9.7], ["golden", "", {"tal": [-1453.0, 303.0]}, {"tal": [-1457.0, 283.0]}, 9.7],
		["steine", "", {"tal": [-1618.2, 712.4]}, {"ort": "steine_3"}, 9.7]]}

var m
var aus := "/tmp/land_"


func _initialize() -> void:
	aus = _arg("--aus", aus)
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	_lauf.call_deferred()


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


func _punkt(e) -> Vector2:
	if e is Dictionary:
		if e.has("k7"):
			return load("res://scripts/kit_k7_gelaende.gd").punkt(e["k7"][0], e["k7"][1])
		if e.has("ort"):
			return load("res://scripts/kit_k7_orte.gd").ort(e["ort"])
		return Vector2(e["tal"][0], e["tal"][1])
	return m.kit.par.tal(float(e[0]), float(e[1]))


func _bereit() -> void:
	for i in range(4000):
		await process_frame
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
	c({"do": "frei", "on": true})
	for i in range(8):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await _frames(4)


func _lauf() -> void:
	await _frames(20)
	for v in m.vps:                                          # the pictures of the cameras for MoveEye: not needed here
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m.eco_idle = false
	m.auto_perf = false
	if m.get("handy") != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	var kap := int(_arg("--kapitel", "6"))
	c({"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	await _bereit()
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	print("LAND bereit k", kap, " qualität ", m.quality, " grafik ", m.grafik_mode, " ms ", Time.get_ticks_msec())
	print("LAND fenster ", root.size, " msaa ", root.msaa_3d)
	var nur := _arg("--nur")
	for v in ORTE[kap]:
		if nur != "" and not str(v[0]) in nur.split(","):
			continue
		if str(v[1]) != "":
			c({"do": "szene", "value": v[1]})
			await _bereit()
		if float(v[4]) > 0.0:
			m.set_hour(float(v[4]))
		if v.size() > 5:
			m.weather = str(v[5])
			for w in ["nebel_an", "sturm"]:
				if m.kit.k3 != null and m.kit.k3.get(w) != null:
					m.kit.k3.set(w, false)
			if m.kit.k3 != null and m.kit.k3.has_method("nacht_setzen"):
				m.kit.k3.nacht_setzen(false)
		if "--trocken" in OS.get_cmdline_user_args():       # to compare: the ground dried after the rain
			m.colors.wetness = 0.0
			m.colors.puddle = 0.0
		m._update_sky()
		var at := _punkt(v[2])
		var zu := _punkt(v[3])
		c({"do": "setzen", "tal": [at.x, at.y], "blick": atan2(-(zu.x - at.x), -(zu.y - at.y))})
		await create_timer(2.5).timeout                      # (light, camera and near field settle - in real time, whatever the frame rate is)
		await _frames(16)
		_anzeigen(false)
		await _frames(4)
		await RenderingServer.frame_post_draw
		var bild := root.get_texture().get_image()
		print("LAND Fenster hat ", bild.get_size())
		bild.save_png("%sk%d_%s.png" % [aus, kap, v[0]])
		if "--farnprobe" in OS.get_cmdline_user_args():
			await _farnprobe("%sk%d_%s" % [aus, kap, v[0]])
		if _arg("--vergleich") != "":
			await _vergleich(kap, v, _arg("--vergleich").split(","))
			_anzeigen(true)
			continue
		Engine.max_fps = 0
		var ms := int(float(_arg("--messen", "4")) * 1000.0)
		await create_timer(float(_arg("--vorlauf", "12"))).timeout      # (shaders and textures of the first view still load: 0.3 instead of 3 pictures/s)
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < ms:
			await process_frame
		print("LAND k%d_%s fps %.1f draw %d dreiecke %d stunde %.1f grenze %d" % [kap, v[0], (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0),
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), m.hour(), Engine.max_fps])
		_anzeigen(true)
		var gm = m.ground_mats[0] if not m.ground_mats.is_empty() else null
		var bt = m.scenes.data.get("bergtal")
		print("LAND k%d_%s boden: wetter %s temperatur %.1f schnee_cm %.1f nass %.2f jahreszeit %s bergtal %s sonne_hoch %.1f berg %.2f" % [kap, v[0], m.weather, float(m.ambient),
				m.wetter.snow_cm if m.wetter != null else -1.0, m.colors.wetness, m.jahreszeiten.season(), bt.season if bt != null else "-", m.sun_pos().x, m.sun_behind_hills()],
				" shader ", ["snow_amount", "snow_cover", "snow_line", "wet", "puddle", "photo", "relief", "p2"].map(func(k): return [k, gm.get_shader_parameter(k)]) if gm != null else [])
	print("LAND fertig k", kap)
	quit(0)


func _vergleich(kap: int, v: Array, arten: PackedStringArray) -> void:
	"""Kapitel 1 and 3: the looks one after the other and back again in the same run (between two runs the HP differs by 10 % and more).
	alt = without tal_optik, same sun; altmain = also the day and hour as before; neu = as it is; neu30 = grass up to 30 m,
	neu30d3 = and 3 tufts per m²; neuwiese0 / neulicht0 = without the meadow / the light (what costs how much)"""
	var L = m.kit.land
	var h: float = m.hour()
	var summe := {}
	var weit0: float = L.wiese.weit
	var je0: float = L.wiese.je_m2
	Engine.max_fps = 0
	await create_timer(float(_arg("--vorlauf", "12"))).timeout
	var folge := Array(arten)
	var zurueck := folge.duplicate()
	zurueck.reverse()
	for runde in range(2):
		for art in (folge if runde == 0 else zurueck):
			var alt := str(art).begins_with("alt")
			if alt and L.an_ist:
				L.abbauen()
			elif not alt:
				if not L.an_ist:
					L.aufbauen()
					L._licht_k = 1.0
				var zahl := str(art).trim_prefix("neu").split("d")
				var w: float = float(zahl[0]) if zahl[0].is_valid_float() else weit0
				L.wiese.je_m2 = float(zahl[1]) if zahl.size() > 1 else je0
				L.wiese.visible = str(art) != "neuwiese0"
				L.set_process(str(art) != "neulicht0")
				if str(art) == "neulicht0":
					L._licht_aus()
				L.wiese.weit = w
				for mt in [L.wiese._mat, load("res://scripts/boden_streu.gd").flower_mat(m), L.wiese.farn_mat]:
					mt.set_shader_parameter("fade_far", w)
				for k in L.wiese.felder:
					for n in L.wiese.felder[k]:
						n.queue_free()
				L.wiese.felder.clear()
				L.wiese.alles_jetzt()
			if str(art) == "altmain":
				m.set_story_datum(m.kit.STORY_DATUM)
				m.set_hour(9.0 if kap == 1 else 10.2)
			else:
				m.set_story_datum(m.kit.story_datum())
				m.set_hour(h)
			m._update_sky()
			await create_timer(9.0).timeout
			if runde == 0:
				_anzeigen(false)
				await _frames(3)
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("%sk%d_%s_%s.png" % [aus, kap, v[0], art])
			var f0 := Engine.get_frames_drawn()
			var t0 := Time.get_ticks_msec()
			while Time.get_ticks_msec() - t0 < int(float(_arg("--messen", "4")) * 1000.0):
				await process_frame
			var fps := (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0)
			summe[art] = float(summe.get(art, 0.0)) + fps * 0.5
			print("LAND vergleich k%d_%s %s runde %d fps %.2f draw %d dreiecke %d" % [kap, v[0], art, runde, fps,
					Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	print("LAND mittel k%d_%s %s" % [kap, v[0], summe])
	if not L.an_ist:
		L.aufbauen()


func _farnprobe(pf: String) -> void:
	"""why are plants flat dark blue: the ferns with other shaders, one picture each; what the graphics card is told"""
	var L = m.kit.land
	print("LAND probe sonne ", m.sun.light_energy, " ", m.sun.visible, " schatten ", m.sun.shadow_enabled, " nebel ", m.env.fog_density, " ", m.env.fog_light_color, " ap ", m.env.fog_aerial_perspective,
			" sky ", m.env.fog_sky_affect, " amb ", m.env.ambient_light_color, " ", m.env.ambient_light_energy, " maske ", m.view_cam.cull_mask)
	if L == null or L.get("_farn_mt") == null:
		return
	var mt: ShaderMaterial = L._farn_mt
	for u in mt.shader.get_shader_uniform_list():
		print("LAND probe ", u["name"], " = ", mt.get_shader_parameter(u["name"]))
	# (first probe: the same ferns were right with one freshly made shader and flat blue with another, every time the same ones)
	var alt: Shader = mt.shader
	var ohne := alt.code.replace("	BACKLIGHT = c * 0.5;", "")
	var farne := []
	for n in L.get_children():
		if n is MultiMeshInstance3D and (n as MultiMeshInstance3D).material_override == mt:
			farne.append(n)
	print("LAND probe farn-felder ", farne.size(), " farben ", farne.map(func(n): return n.multimesh.use_colors))
	for v in [["ohne_1s", ohne, 1.5, 0], ["ohne_10s", "", 9.0, 0], ["ohne_farben", "", 1.5, 1], ["ohne_farben_weg", "", 1.5, 2], ["ohne_max", ohne.replace("pow(COLOR.rgb", "pow(max(COLOR.rgb, vec3(0.0))"), 1.5, 0],
			["ohne_grund", ohne.replace("pow(COLOR.rgb, vec3(2.2))", "vec3(0.1, 0.2, 0.03)"), 1.5, 0], ["alt", alt.code, 1.5, 0]]:
		if v[1] != "":
			var sh := Shader.new()
			sh.code = v[1]
			mt.shader = sh
		if v[3] > 0:
			for n in farne:
				var o: MultiMesh = n.multimesh
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_colors = v[3] == 1
				mm.mesh = o.mesh
				mm.instance_count = o.instance_count
				for i in range(o.instance_count):
					mm.set_instance_transform(i, o.get_instance_transform(i))
					if v[3] == 1:
						mm.set_instance_color(i, Color.WHITE)
				n.multimesh = mm
		await create_timer(v[2]).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%s.png" % [pf, v[0]])
	mt.shader = alt


func _anzeigen(on: bool) -> void:
	"""texts, compass, buttons and the goal marker on / off: only the landscape on the picture"""
	for n in root.find_children("*", "CanvasLayer", true, false):
		if on and n.has_meta("land_aus"):
			n.visible = true
			n.remove_meta("land_aus")
		elif not on and n.visible:
			n.visible = false
			n.set_meta("land_aus", true)
	if m.kit != null and m.kit._marker != null and is_instance_valid(m.kit._marker):
		m.kit._marker.scale = Vector3.ONE if on else Vector3.ONE * 0.0001
