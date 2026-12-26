extends SceneTree
# Film «Pflanzen im Wind» (sim-37). --aus <prefix> --modus suche|film --groesse 540x960 --qual medium --von x,h,z --nach x,h,z
#   film: --name heute --alter 1200 --staerke 1 --tempo 1 --flattern 1 --sek 9 --fps 30 --wind 22 --boe <Sek. im Böenverlauf>
var m
func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args(); var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d
func _vec(s: String) -> Array:
	return Array(s.split_floats(","))
func _frames(n: int): 
	for i in range(n): await process_frame
func _warte(s: float): await create_timer(s, true, false, true).timeout
func bt(): return m.scenes.data.get("bergtal", null)
func _initialize():
	seed(7)
	var g := _arg("--groesse", "540x960").split("x")
	DisplayServer.window_set_size(Vector2i(int(g[0]), int(g[1])))
	root.size = Vector2i(int(g[0]), int(g[1]))
	m = load("res://main.tscn").instantiate()
	m.set_script(load("/tmp/pf/uhr_main.gd"))
	root.add_child(m); current_scene = m
	_lauf.call_deferred()
func _bild(p: String):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(p, 0.93)
func _hud(an: bool):
	for n in root.find_children("*", "CanvasLayer", true, false): n.visible = an
	for l in root.find_children("*", "Label3D", true, false): l.visible = an
	for c in m.get_children(): 
		if c is Control: c.visible = an
func _lauf():
	RenderingServer.render_loop_enabled = false    # nur mit --fixed-fps; Bilder erst am Ziel zeichnen
	await _frames(120)
	if m.news != null and m.news.visible: m.news.close(false)
	m.eco_idle = false; m.auto_perf = false
	m._set_quality(_arg("--qual", "medium"))
	m.control({"action": "set", "id": "auto", "value": false}); m.control({"action": "set", "id": "bt_events", "value": false})
	for v in m.vps: (v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m._set_speed(0.0); m.weather = "clear"; m.wind = float(_arg("--wind", "22")); m.bt_spot = "huette"
	m.set_bt("bt_season", "sommer")
	if m.scene != "bergtal": m.set_scene("bergtal")
	for i in range(3000):
		await process_frame
		if bt() != null and bt().tal != null and is_instance_valid(bt().tal) and bt().season == "sommer": break
	m.set_hour(float(_arg("--stunde", "10.5"))); m._sun_cache = [-1.0, Vector2.ZERO]; m._update_sky()
	await _frames(200)
	print("PF scene ", m.scene, " qual ", m.quality, " flora ", load("res://scripts/flora.gd").stufe(m), " ", Time.get_ticks_msec())
	if _arg("--modus") == "liste":
		var aus := {}
		var bk = bt().tal.get_node_or_null("bergtal_stil")
		for n in root.find_children("*", "MultiMeshInstance3D", true, false):
			var mt = n.material_override if n.material_override != null else (n.multimesh.mesh.surface_get_material(0) if n.multimesh != null and n.multimesh.mesh != null and n.multimesh.mesh.get_surface_count() > 0 else null)
			if not mt is ShaderMaterial or mt.shader == null: continue
			var pf: String = mt.shader.resource_path.get_file()
			var art := ""
			for k in ["foto_tex", "imp_tex", "leaf_tex"]:
				var t = mt.get_shader_parameter(k)
				if t is Texture2D: art = t.resource_path.get_file(); break
			var key := pf + "|" + art
			if not aus.has(key): aus[key] = []
			if pf.begins_with("baum_fern") or (pf.begins_with("baum_karten") and n.multimesh.instance_count < 400):
				for i in range(n.multimesh.instance_count):
					var q: Vector3 = bt().V(n.global_transform * n.multimesh.get_instance_transform(i).origin)
					aus[key].append([snappedf(q.x, 0.1), snappedf(q.z, 0.1)])
			else: aus[key].append(n.multimesh.instance_count)
		FileAccess.open("/tmp/pf/baeume.json", FileAccess.WRITE).store_string(JSON.stringify(aus))
		for k in aus: print("PF art ", k, " ", aus[k].size())
		quit(0); return
	if _arg("--modus", "suche") == "suche":
		var n := 0
		for o in _arg("--orte").split(";"):
			var t := o.split(":")
			await _hin(_vec(t[0]), _vec(t[1]))
			var t0 := Time.get_ticks_msec()
			await _bild("%s%d.jpg" % [_arg("--aus"), n]); print("PF ort ", n, " ", o, " ms ", Time.get_ticks_msec() - t0); n += 1
		quit(0); return
	await _hin(_vec(_arg("--von")), _vec(_arg("--nach")))
	await _film()
	quit(0)
func _hin(v: Array, n: Array):
	if "--figur" in OS.get_cmdline_user_args():                # wie der Spieler: «Frei erkunden», Kamera hinter der Figur
		var ex = m.explore
		if not ex.person_on(): print("PF frei ", ex.frei_erkunden(), " ", m.start_info)
		await _frames(30)
		var p = ex.person
		var w: Vector3 = bt().tal.global_transform * Vector3(v[0], 0, v[2])
		var z: Vector3 = bt().tal.global_transform * Vector3(n[0], 0, n[2])
		p.place(w)
		p.figur.setzen(p.figur.pos(), atan2(z.x - w.x, z.z - w.z))
		await _frames(30)
		p.regie.hinter_figur()
		p.regie.pitch = float(_arg("--pitch", "0.12"))
		p.regie.drag_t = p.uhr + 1000.0
		print("PF figur ", bt().V(p.figur.pos()))
	else:
		bt().orte.control({"what": "cam", "from": v, "to": n})
	RenderingServer.render_loop_enabled = false
	await _frames(60)
	var nah = bt().tal.get_node_or_null("boden_nah")
	if nah != null: nah.fill_now()
	var st = bt().tal.get_node_or_null("bergtal_stil")
	if st != null:
		st.sofort()
		if st.flora != null and is_instance_valid(st.flora): st.flora.alles_jetzt()
	await _frames(120)
	_hud(false)
	RenderingServer.render_loop_enabled = true
	await _frames(4)
func _film():
	var fps := int(_arg("--fps", "30")); var alter := float(_arg("--alter", "0")); var basis: float = m.clock0 + float(_arg("--boe", "0"))
	var neu: bool = m.wind_fx.has_method("_takt")
	# die Uhr: main.now() = clock0 + Böenzeit; vorher TIME auf das Alter bringen (nur gezeichnete Bilder zählen)
	m.film_uhr = basis - 4.0
	if alter > 0.0:
		m.process_mode = Node.PROCESS_MODE_DISABLED
		Engine.time_scale = alter * fps / 40.0
		await _frames(40)
		Engine.time_scale = 1.0; m.process_mode = Node.PROCESS_MODE_INHERIT
	if neu:
		m.wind_fx.staerke = float(_arg("--staerke", "1")); m.wind_fx.tempo = float(_arg("--tempo", "1")); m.wind_fx.flattern = float(_arg("--flattern", "1"))
		m.wind_fx._ist.x = -1.0
	var vor := 4 * fps
	RenderingServer.render_loop_enabled = false
	for i in range(vor):                                    # Vorlauf 4 s, letzte paar Bilder gezeichnet
		m.film_uhr += 1.0 / fps
		if i == vor - 4: RenderingServer.render_loop_enabled = true
		await process_frame
	var t0 := Time.get_ticks_msec(); var n := int(float(_arg("--sek", "9")) * fps)
	# Nachdreh einzelner Bilder (--nur 10,12,…): alle anderen nur ohne 3D zeichnen (TIME läuft weiter); Dunst wie im Bild davor
	var nur := Array(_arg("--nur").split(",", false)).map(func(x): return int(x))
	var env = func(): return m.view_cam.environment if m.view_cam.environment != null else m.env
	var P := ["fog_enabled", "fog_density", "fog_light_color", "fog_light_energy", "fog_sky_affect", "fog_aerial_perspective", "fog_sun_scatter", "ambient_light_energy", "ambient_light_color"]
	var st := {"alt": {}, "i": -1}
	RenderingServer.frame_pre_draw.connect(func():
		var e: Environment = env.call()
		var jetzt := {}
		for k in P: jetzt[k] = e.get(k)
		if "--log" in OS.get_cmdline_user_args() and st["alt"] != {}:
			for k in P:
				if jetzt[k] != st["alt"][k]: print("PF dunst ", st["i"], " ", k, " ", st["alt"][k], " -> ", jetzt[k], " eigen ", m.view_cam.environment != null)
		if st["i"] in nur:
			for k in P: e.set(k, st["alt"][k])
		else: st["alt"] = jetzt)
	for i in range(n):
		m.film_uhr += 1.0 / fps
		if not nur.is_empty():
			st["i"] = i
			root.disable_3d = not i in nur
			await RenderingServer.frame_post_draw
			if i in nur:                                       # der Himmel wurde neu gerechnet (Dunst einen Moment falsch): dasselbe Bild nochmals, Zeit steht
				RenderingServer.force_draw(false, 0.0)
				RenderingServer.force_draw(false, 0.0)
				root.get_texture().get_image().save_jpg("%s%s_n%04d.jpg" % [_arg("--aus"), _arg("--name", "x"), i], 0.93)
			continue
		await _bild("%s%s_%04d.jpg" % [_arg("--aus"), _arg("--name", "x"), i])
		if i % 30 == 0: print("PF bild ", i, " boe ", snappedf(m.gust(), 0.01), " ms ", Time.get_ticks_msec() - t0)
	print("PF fertig ", n, " Bilder ", Time.get_ticks_msec() - t0, " ms")
