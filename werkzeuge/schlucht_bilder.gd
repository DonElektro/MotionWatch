extends SceneTree
## Vergleichsbilder Kapitel 2, 4 und 5 (schlucht_optik.gd): jede Stelle «vorher» und «nachher» im gleichen Lauf (die Optik wird ab- und
## wieder aufgebaut), mit der Folgekamera des Spiels oder einem festen Blick. Dazu die Bildrate beider Fassungen.
##   cd simulator3d && HOME=<test-home> <godot> --path . --disable-vsync -s "$PWD/../werkzeuge/schlucht_bilder.gd" -- --no-update --no-tour \
##     --grafik normal --qual medium --kapitel 2 --aus <prefix_> [--nur a,b] [--messen 3] [--groesse 1280x720] [--ohne-vorher] [--wer] [--warte DATEI]
## --warte: danach auf Aufträge warten (Datei mit einer Zeile «neu [namen]» = Skripte und Shader neu laden, aufbauen, Bilder; «ende»).
## Auf dem HP: werkzeuge/schlucht_bilder_hp.py.

# name, scene, figure [s, q], looking at [s, q], hour (0 = the chapter's), weather ("" = the chapter's), {kamera: [s, q, over the ground], blick: [s, q, over the ground], lampe}
const ORTE := {
	2: [["schlucht", "s02_schlucht", [8.0, 0.0], [26.0, 0.0], 0.0, "clear", {}], ["stufe", "s02_schlucht", [22.3, -1.2], [27.0, -0.6], 0.0, "clear", {}],
		["riegelwand", "s03_maggie_riegel", [29.0, -1.0], [37.0, -1.4], 0.0, "clear", {}], ["wasserfall", "s04_wasserfall", [38.6, -1.6], [44.5, 0.3], 0.0, "clear", {}],
		["regen", "s02_schlucht", [8.0, 0.0], [26.0, 0.0], 0.0, "rain", {}], ["rueckblick", "s02_schlucht", [12.0, -3.0], [2.0, 1.0], 0.0, "clear", {}],
		["ueberblick", "s02_schlucht", [20.5, -2.0], [30.0, 0.0], 0.0, "clear", {"kamera": [2.0, -4.5, 5.0], "blick": [30.0, 1.0, 3.0]}],
		["gumpe", "s02_schlucht", [11.5, -2.0], [17.0, 1.0], 0.0, "clear", {"kamera": [9.5, -4.0, 2.2], "blick": [17.0, 1.0, 0.0]}]],
	4: [["fels", "s03_peilung", [18.0, 0.0], [25.0, 0.0], 0.0, "", {}], ["fels_klar", "s03_peilung", [18.0, 0.0], [25.0, 0.0], 10.5, "clear", {}],
		["querung_klar", "s05_querung", [33.8, -2.6], [40.0, -3.6], 10.5, "clear", {}], ["biwak", "s08_biwak", [46.5, 0.2], [54.0, 1.8], 16.0, "cloudy", {}],
		["biwak_klar", "s08_biwak", [46.5, 0.2], [54.0, 1.8], 10.5, "clear", {}]],
	5: [["nacht", "s02_wind", [35.0, 0.0], [44.0, 0.0], 0.0, "", {}], ["nacht2", "s02_wind", [30.0, 0.0], [40.0, 0.0], 0.0, "", {}], ["grat", "s07_gipfel", [84.0, 0.0], [99.0, 0.0], 9.0, "clear", {}],
		["scharte", "s07_gipfel", [36.0, 0.0], [45.0, 0.0], 9.0, "clear", {}], ["gipfel", "s09_sonnenaufgang", [126.0, 0.4], [134.0, 1.0], 8.4, "clear", {}],
		["aufgang", "s09_sonnenaufgang", [120.0, 0.0], [134.0, 1.0], 0.0, "", {}], ["kammer", "s11_schatz", [150.0, -19.5], [150.0, -24.0], 0.0, "", {}]]}

var m
var vp: SubViewport
var cam: Camera3D
var aus := "/tmp/schlucht_"
var Optik: Script


func _initialize() -> void:
	aus = _arg("--aus", aus)
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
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
	for v in m.vps:
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m.eco_idle = false
	m.auto_perf = false
	if m.get("handy") != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	var kap := int(_arg("--kapitel", "2"))
	c({"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	await _bereit()
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	print("SCHLUCHT bereit k", kap, " qualität ", m.quality, " grafik ", m.grafik_mode, " optik ", m.kit.land != null, " ms ", Time.get_ticks_msec())
	vp = SubViewport.new()
	var g := _arg("--groesse", "1280x720")
	vp.size = Vector2i(int(g.get_slice("x", 0)), int(g.get_slice("x", 1)))
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.far = 9000.0
	vp.add_child(cam)
	cam.current = true
	if float(_arg("--messen", "0")) > 0.0:                     # (the first view still loads textures and shaders: not measured)
		await create_timer(15.0).timeout
	await _alle(kap, _arg("--nur"), not "--ohne-vorher" in OS.get_cmdline_user_args())
	var w := _arg("--warte")
	while w != "":
		await create_timer(0.5).timeout
		if not FileAccess.file_exists(w):
			continue
		var z := FileAccess.get_file_as_string(w).strip_edges()
		DirAccess.remove_absolute(w)
		if z == "ende":
			break
		_neu_laden(kap)
		await _alle(kap, z.get_slice(" ", 1) if z.contains(" ") else "", false)
		print("SCHLUCHT warte")
	print("SCHLUCHT fertig k", kap)
	quit(0)


func _neu_laden(kap: int) -> void:
	"""tools: the scripts and the shader from the disk again, the look built anew"""
	if m.kit.land != null:
		m.kit.land.abbauen()
		m.kit.land.free()
		m.kit.land = null
	var sh: Shader = load("res://shaders/stil_schlucht.gdshader")
	sh.code = FileAccess.get_file_as_string("res://shaders/stil_schlucht.gdshader")
	for p in ["schlucht_optik", "k%d_optik" % kap]:
		var s: GDScript = load("res://scripts/%s.gd" % p)
		s.source_code = FileAccess.get_file_as_string("res://scripts/%s.gd" % p)
		print("SCHLUCHT neu ", p, " ", s.reload(true))
	m.kit.land = load("res://scripts/schlucht_optik.gd").einbauen(m.kit)


func _alle(kap: int, nur: String, vorher: bool) -> void:
	for v in ORTE[kap]:
		if nur != "" and not str(v[0]) in nur.split(","):
			continue
		c({"do": "szene", "value": v[1]})
		await _bereit()
		if float(v[4]) > 0.0:
			m.set_hour(float(v[4]))
		if str(v[5]) != "":
			m.weather = str(v[5])
			if m.kit.k3 != null:
				for w in ["nebel_an", "sturm", "nacht"]:
					if m.kit.k3.get(w) != null:
						m.kit.k3.set(w, false)
				if m.kit.k3.has_method("nacht_setzen"):
					m.kit.k3.nacht_setzen(false)
		m._update_sky()
		var at: Vector2 = m.kit.par.tal(float(v[2][0]), float(v[2][1]))
		var zu: Vector2 = m.kit.par.tal(float(v[3][0]), float(v[3][1]))
		c({"do": "setzen", "tal": [at.x, at.y], "blick": atan2(-(zu.x - at.x), -(zu.y - at.y))})
		await _windstill(float(_arg("--ruhe", "3.5")))
		await _frames(12)
		if "--wer" in OS.get_cmdline_user_args():
			_wer(v)
		var o: Dictionary = v[6]
		if o.has("kamera"):
			cam.global_position = m.kit.par.welt(o["kamera"][0], o["kamera"][1], o["kamera"][2])
			cam.look_at(m.kit.par.welt(o["blick"][0], o["blick"][1], o["blick"][2]))
			cam.fov = 62.0
		else:
			cam.global_transform = m.view_cam.global_transform
			cam.fov = m.view_cam.fov
			cam.global_position += cam.global_transform.basis.x * 0.9
		cam.cull_mask = m.view_cam.cull_mask
		await _bild(kap, v, "nachher" if m.kit.land != null else "vorher")
		if vorher and m.kit.land != null:
			m.kit.land.abbauen()
			await create_timer(0.6).timeout
			m._update_sky()
			await _bild(kap, v, "vorher")
			m.kit.land.aufbauen()
			m.kit.land._licht_k = 1.0
			await _frames(4)


func _windstill(s: float) -> void:
	"""Kapitel 5: no gust while the picture is taken. One of them took the figure over the edge, after 4 s it stood at the checkpoint (16, 0)
	again and the picture of (35, 0) was empty (24.12.2026)"""
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		if m.kit.k3 != null and m.kit.k3.get("boe") is Dictionary:
			m.kit.k3.boe = {"phase": "ruhe", "t": 0.0, "next": 1.0e9, "seite": 1.0, "gehalten": false}
		await process_frame


func _wer(v: Array) -> void:
	"""what hangs in the air there: everything drawn within 14 m of the figure whose underside is more than 0.6 m above the ground"""
	var sch = m.kit.par.schlucht
	var inv: Transform3D = m.kit.bt.tal.global_transform.affine_inverse()
	var fp: Vector3 = inv * m.kit.figur.pos()
	for n in root.find_children("*", "GeometryInstance3D", true, false):
		if not (n as Node3D).is_visible_in_tree():
			continue
		var L := []
		var mesh: Mesh = null
		if n is MultiMeshInstance3D and n.multimesh != null and n.multimesh.transform_format == MultiMesh.TRANSFORM_3D:
			mesh = n.multimesh.mesh
			for i in range(n.multimesh.instance_count):
				L.append(n.global_transform * n.multimesh.get_instance_transform(i))
		elif n is MeshInstance3D:
			mesh = n.mesh
			L.append(n.global_transform)
		if mesh == null:
			continue
		for i in range(L.size()):
			var bb: AABB = inv * (L[i] as Transform3D) * mesh.get_aabb()
			var c := bb.get_center()
			if Vector2(c.x - fp.x, c.z - fp.z).length() > 14.0 or bb.size.length() < 0.5 or bb.size.length() > 14.0:
				continue
			var luft: float = bb.position.y - float(sch.boden(c.x, c.z)) if sch != null else 0.0
			if luft > 0.6 and luft < 12.0:
				print("SCHLUCHT wer %s luft %.1f groesse %s sq %s nr %d mesh %s pfad %s" % [v[0], luft, bb.size.snapped(Vector3.ONE * 0.1), sch.sq(Vector2(c.x, c.z)).snapped(Vector2.ONE * 0.1), i, mesh.get_class(), str(n.get_path()).right(110)])


func _bild(kap: int, v: Array, name: String) -> void:
	vp.use_occlusion_culling = root.use_occlusion_culling      # like the window of the player
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await _frames(5)
	await RenderingServer.frame_post_draw
	var bild := vp.get_texture().get_image()
	bild.save_png("%s%s_k%d_%s.png" % [aus, name, kap, v[0]])
	var alt_n = m.kit.par.schlucht.mesh_mi
	var neu_n = m.kit.land.get_node_or_null("schlucht_netz") if m.kit.land != null else null
	var auge: Vector3 = m.kit.bt.V(cam.global_position)
	print("SCHLUCHT zustand k%d_%s %s altes_netz %s neues_netz %s verdeckung %s sonne %.3f schatten %s auge_ueber_boden %.2f figur %s %s lampe %s phase %s" % [kap, v[0], name,
			alt_n != null and alt_n.is_visible_in_tree(), neu_n != null and neu_n.is_visible_in_tree(), vp.use_occlusion_culling, m.sun.light_energy, m.sun.shadow_enabled,
			auge.y - m.kit.par._H(auge.x, auge.z), m.kit.par.sq_von(m.kit.figur.pos()), m.kit.figur.zustand, m.kit.lampe_an, m.kit.phase])
	var ms := int(float(_arg("--messen", "0")) * 1000.0)
	if ms > 0:
		Engine.max_fps = 0
		await create_timer(float(_arg("--vorlauf", "3"))).timeout
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < ms:
			await process_frame
		print("SCHLUCHT k%d_%s %s fps %.2f draw %d dreiecke %d" % [kap, v[0], name, (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0),
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
		if name == "nachher" and "--teile" in OS.get_cmdline_user_args():
			await _teile(kap, v, ms)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED


func _teile(kap: int, v: Array, ms: int) -> void:
	"""what costs how much: the same view without the plants / the ground net / the rest of ours / the hiding surface"""
	var land = m.kit.land
	var g := {"ohne_pflanzen": [], "ohne_netz": [], "ohne_rest": []}
	for x in land.find_children("*", "GeometryInstance3D", true, false):
		var mt = (x as GeometryInstance3D).material_override
		g["ohne_netz" if x.name == "schlucht_netz" else ("ohne_pflanzen" if mt in [land._gras_mt, land._farn_mt] else "ohne_rest")].append(x)
	for art in g.keys() + ["ohne_verdecker", "alles"]:
		for x in g.get(art, []):
			x.visible = false
		vp.use_occlusion_culling = art != "ohne_verdecker"
		await create_timer(2.0).timeout
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < ms * 1.5:
			await process_frame
		print("SCHLUCHT k%d_%s %s fps %.2f" % [kap, v[0], art, (Engine.get_frames_drawn() - f0) * 1000.0 / maxf(1.0, Time.get_ticks_msec() - t0)])
		for x in g.get(art, []):
			x.visible = true
	vp.use_occlusion_culling = root.use_occlusion_culling
