extends SceneTree
## Vergleichsbilder «Bergtal im Stil von Kapitel 7» (bergtal_stil.gd): jede Stelle im selben Lauf mit und ohne Stil (gleiche Uhrzeit,
## gleiche Kamera), dazu die Bildrate beider Fassungen. Aufgenommen wird das Fenster des Spiels ohne Anzeigen. Auf dem HP:
## werkzeuge/bergtal_stil_hp.py. Argumente: --aus <prefix_> --qual medium|high --nur <ort,ort> --jahr sommer,herbst --vorlauf s --messen s
##   --maggie   statt der freien Orte die Regionen von Maggie (Folgekamera des Spiels)
##   --moveeye  Nachweis für die Erkennung: cams[0], cams[1] und Wärmebild ohne / mit / ohne Stil, Uhr angehalten, Punkt für Punkt
## Schreibt <prefix><ort>_<jahr>_alt.png / _neu.png, druckt «BT <ort>_<jahr>_<alt|neu> fps … draw … dreiecke …».

const Stil = preload("res://scripts/bergtal_stil.gd")

# camera (valley x, height over the ground, z) -> looks at (x, height, z), hour
const ORTE := {
	"wiese": [[-62.0, 1.8, 196.0], [-120.0, 0.5, 130.0], 10.5],
	"huette": [[26.0, 2.2, 34.0], [52.0, 1.0, 2.0], 10.5],
	"see": [[-168.0, 2.4, -322.0], [-70.0, 0.5, -390.0], 11.0],
	"hospiz": [[46.0, 2.5, 800.0], [18.0, 4.0, 790.0], 11.0],
	"hospiz4": [[-8.0, 2.4, 826.0], [18.0, 3.0, 792.0], 15.0],
	"hospiz5": [[52.0, 2.6, 812.0], [16.0, 3.5, 788.0], 10.0],
	"hospiz2": [[42.0, 4.0, 768.0], [18.0, 3.0, 792.0], 11.0],
	"hospiz3": [[66.0, 16.0, 806.0], [18.0, 3.0, 789.0], 11.0],
	"pass": [[-20.0, 2.5, 760.0], [30.0, 2.0, 800.0], 14.0],
	"moor": [[-430.0, 2.5, -230.0], [-500.0, 0.5, -290.0], 11.0],
	"gipfel": [[-790.0, 3.0, 522.0], [-300.0, 40.0, 200.0], 11.0],
	"abend": [[-62.0, 1.8, 196.0], [-120.0, 0.5, 130.0], 18.5]}
const MAGGIE := {"herbst": [[-440, -236], 1.4], "winter": [[474, 330], 0.6], "fruehling": [[-90, -245], 1.6], "sommer": [[-490, 520], 0.9]}

var m
var aus := "/tmp/bt_"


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


func _hat(k: String) -> bool:
	return k in OS.get_cmdline_user_args()


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bt():
	return m.scenes.data.get("bergtal", null)


func _stil(an: bool) -> void:
	Stil.test_aus = not an
	var st = bt().tal.get_node_or_null("bergtal_stil")
	if st == null:
		return
	st.sofort()
	if st.flora != null and is_instance_valid(st.flora):
		st.flora.alles_jetzt()


func _lauf() -> void:
	await _frames(30)
	await _warte(2.0)
	if m.get("news") != null and m.news != null and m.news.visible:
		m.news.close(false)
	m.eco_idle = false
	m.auto_perf = false
	if m.get("handy") != null and m.handy != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	m.control({"action": "set", "id": "auto", "value": false})
	m.control({"action": "set", "id": "bt_events", "value": false})
	m.wind = 3.0
	if not _hat("--moveeye"):
		for v in m.vps:                                          # the pictures for MoveEye: not needed here
			(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("BT renderer ", RenderingServer.get_video_adapter_name(), " qualität ", m.quality, " grafik ", m.grafik_mode, " hoch ", m.hoch.active if m.hoch != null else false)
	if _hat("--maggie"):
		await _maggie()
	else:
		m._set_speed(0.0)
		for j in _arg("--jahr", "sommer").split(","):
			m.weather = _arg("--wetter", "clear")
			m.bt_spot = "huette"
			m.set_bt("bt_season", j)
			if m.scene != "bergtal":                             # (the start is another place: set_bt only builds again when it is there)
				m.set_scene("bergtal")
			for i in range(1200):
				await process_frame
				if bt() != null and bt().tal != null and is_instance_valid(bt().tal) and bt().season == j:
					break
			if bt() == null:
				print("BT Bergtal nicht geladen, Szene ", m.scene)
				quit(1)
				return
			await _warte(3.0)
			print("BT jahr ", bt().season, " stil ", bt().tal.get_node_or_null("bergtal_stil") != null)
			if _hat("--moveeye"):
				await _nachweis(j)
				continue
			var nur := _arg("--nur")
			for o in ORTE:
				if (nur == "" and o == "abend") or (nur != "" and not o in nur.split(",")):
					continue
				var e: Array = ORTE[o]
				m.set_hour(float(e[2]))
				m._sun_cache = [-1.0, Vector2.ZERO]
				m._update_sky()
				bt().orte.control({"what": "cam", "from": e[0], "to": e[1]})
				await _paar("%s_%s" % [o, j])
	print("BT fertig")
	quit(0)


func _maggie() -> void:
	var st = m.maggie
	st.control({"do": "reset"})
	st.control({"do": "start"})
	print("BT maggie start ", Time.get_ticks_msec())
	await _warte(1.0)
	var monat := {"fruehling": "5", "sommer": "7", "herbst": "10", "winter": "1"}      # (else today's sun: dark in December)
	for id in _arg("--jahr", "herbst,winter,fruehling,sommer").split(","):
		m.season = monat[id]
		m._sun_cache = [-1.0, Vector2.ZERO]
		st.control({"do": "region", "id": id})
		for i in range(600):
			await process_frame
			if st.region == id and bt() != null and bt().season == id:
				break
		print("BT maggie ", id, " da: ", st.region, " ", Time.get_ticks_msec())
		await _warte(4.0)
		print("BT maggie karten ", Time.get_ticks_msec())
		for i in range(6):                                       # the cards at the beginning
			st.control({"do": "los"})
			await _warte(0.4)
		var e: Array = MAGGIE[id]
		st.control({"do": "gehe_tal", "x": e[0][0], "z": e[0][1]})
		await _warte(1.0)
		st.control({"do": "kamera", "yaw": rad_to_deg(float(e[1])), "pitch": 0.22, "dist": 6.0})
		print("BT maggie bild ", Time.get_ticks_msec())
		await _paar("maggie_" + id)


func _paar(name: String) -> void:
	var nah = bt().tal.get_node_or_null("boden_nah")
	if nah != null:
		nah.fill_now()
	_anzeigen(false)
	print("BT ", name, " nahfeld ", Time.get_ticks_msec())
	for an in [false, true]:
		_stil(an)
		await _warte(2.0 if an else 3.0)
		await _frames(6)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s%s_%s.png" % [aus, name, "neu" if an else "alt"])
		if an:
			var st = bt().tal.get_node_or_null("bergtal_stil")
			if st == null:
				print("BT ", name, " ohne Stil (MW_STIL)")
				continue
			print("BT %s kraft %.2f eigene_umgebung %s blumen %d halme %d amb %.2f/%.2f sonne %.1f berg %.2f stunde %.1f wetter %s cam %s" % [name, st.kraft, m.view_cam.environment != null, st.flora.n_blumen if st.flora != null else 0, st.flora.n_halme if st.flora != null else 0,
					m.env.ambient_light_energy, m.view_cam.environment.ambient_light_energy if m.view_cam.environment != null else -1.0, m.sun_pos().x, m.sun_behind_hills(), m.hour(), m.weather, bt().V(m.view_cam.global_position)])
	if _hat("--probe"):
		_stil(false)
		await _probe(name)
	Engine.max_fps = 0
	await _warte(float(_arg("--vorlauf", "6")))
	var su := {false: [0, 0], true: [0, 0]}
	var info := {}
	for r in range(4):                                           # old, new, old, new: the machine gets warm
		var an := r % 2 == 1
		_stil(an)
		await _warte(2.0)
		var f0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < int(float(_arg("--messen", "3")) * 1000.0):
			await process_frame
		su[an][0] += Engine.get_frames_drawn() - f0
		su[an][1] += Time.get_ticks_msec() - t0
		info[an] = [Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)]
	for an in [false, true]:
		print("BT %s_%s fps %.1f draw %d dreiecke %d" % [name, "neu" if an else "alt", su[an][0] * 1000.0 / maxf(1.0, su[an][1]), info[an][0], info[an][1]])
	_anzeigen(true)


func _kamerabild(i: int) -> Image:
	m.vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	m.vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return m.vps[i].get_texture().get_image()


func _nachweis(j: String) -> void:
	"""the pictures of MoveEye without, with, without the style: the world stands still (time, wind, clouds)"""
	m.set_hour(11.0)
	m._sun_cache = [-1.0, Vector2.ZERO]
	m.wind = 0.0
	m._update_sky()
	for v in m.visitors.get_children():
		v.visible = false
	var p: Vector2 = bt().spot_xz
	var v0: Vector3 = bt().V(m.cams[0].global_position)          # the window stands 45 m in front of MoveEye: the new plants grow in ITS view
	var v1: Vector3 = bt().V(m.cams[0].global_position - m.cams[0].global_transform.basis.z * 45.0)
	var hin := Vector2(v1.x - v0.x, v1.z - v0.z).normalized()
	bt().orte.control({"what": "cam", "from": [p.x + hin.x * 45.0, 2.0, p.y + hin.y * 45.0], "to": [p.x + hin.x * 70.0, 0.5, p.y + hin.y * 70.0]})
	await _warte(6.0)
	m.process_mode = Node.PROCESS_MODE_DISABLED                 # main and everything in it stands still, also the hands of MoveEye
	Engine.time_scale = 0.0
	await _frames(20)
	var b := {}
	for r in [["alt", false], ["neu", true], ["ohneflora", true], ["alt2", false]]:
		_stil(r[1])
		if r[0] == "ohneflora" and bt().tal.get_node("bergtal_stil").flora != null:
			bt().tal.get_node("bergtal_stil").flora.visible = false
		await _frames(6)
		var fl = bt().tal.get_node("bergtal_stil").flora
		if fl != null and r[0] == "neu":
			var im := 0
			for vi in fl.get_children():
				if vi is MultiMeshInstance3D and m.cams[0].is_position_in_frustum(vi.global_transform * vi.get_aabb().get_center()):
					im += vi.multimesh.instance_count
			print("BT nachweis ", j, " neue Pflanzen im Blick der Kopfkamera: ", im, " von ", fl.n_blumen + fl.n_halme)
		print("BT nachweis %s %s fenster eigen %s umgebung cams %s %s" % [j, r[0], m.view_cam.environment != null, m.cams[0].environment, m.cams[1].environment])
		for i in range(3):
			b["%s%d" % [r[0], i]] = await _kamerabild(i)
		await RenderingServer.frame_post_draw
		b[r[0] + "F"] = root.get_texture().get_image()
	for i in ["0", "1", "2", "F"]:
		for r in ["alt2", "neu", "ohneflora"]:
			var a: Image = b["alt" + i]
			var c: Image = b[r + i]
			a.convert(Image.FORMAT_RGB8)
			c.convert(Image.FORMAT_RGB8)
			var da := a.get_data()
			var dc := c.get_data()
			var n := 0
			var mx := 0
			var wo := []
			for q in range(mini(da.size(), dc.size())):
				var d := absi(da[q] - dc[q])
				if d > 0:
					n += 1
					mx = maxi(mx, d)
					if wo.size() < 9:
						wo.append([(q / 3) % a.get_width(), q / 3 / a.get_width(), da[q], dc[q]])
			print("BT nachweis %s kamera %s alt gegen %s: %d von %d Werten verschieden, groesster Unterschied %d" % [j, i, r, n, da.size(), mx], " ", wo if i != "F" else [])
	for k in ["alt0", "neu0", "alt1", "neu1", "altF", "neuF"]:
		(b[k] as Image).save_png("%snachweis_%s_%s.png" % [aus, j, k])
	Engine.time_scale = 1.0
	m.process_mode = Node.PROCESS_MODE_INHERIT


func _probe(name: String) -> void:
	"""why is ground pure white or black (pass at the Hospiz): the same view with one thing changed each time"""
	var mt: ShaderMaterial = bt()._gm
	var q: Vector3 = bt().V(m.view_cam.global_position + -m.view_cam.global_transform.basis.z * 14.0)
	print("BT probe zone ", bt().zone(q.x, q.z), " farbe ", bt().tal.get_node("boden_nah")._col(q.x, q.z), " sonne ", m.sun.light_energy, " ", m.sun.visible, " nass ", mt.get_shader_parameter("wet"), " schnee ", mt.get_shader_parameter("snow_amount"),
			" linie ", mt.get_shader_parameter("snow_line"), " puddle ", mt.get_shader_parameter("puddle"))
	for n in bt().tal.find_children("*", "MeshInstance3D", true, false):      # which big flat thing lies there
		var mi := n as MeshInstance3D
		if mi.mesh == null or not mi.visible or (mi.layers & 1) == 0:
			continue
		var ab: AABB = (bt().tal.global_transform.affine_inverse() * mi.global_transform) * mi.mesh.get_aabb()
		if ab.size.x > 8.0 and ab.size.z > 8.0 and ab.grow(0.5).intersects(AABB(Vector3(q.x - 1.0, bt().H(q.x, q.z) - 3.0, q.z - 1.0), Vector3(2.0, 8.0, 2.0))):
			var mo = mi.material_override
			print("BT probe flaeche ", mi.get_path(), " ", ab, " ", mo.shader.resource_path if mo is ShaderMaterial and mo.shader != null else mo, " ecken ", mi.mesh.surface_get_array_len(0) if mi.mesh is ArrayMesh else -1,
					" bis ", mi.visibility_range_end)
	var alle: Array = root.find_children("*", "GeometryInstance3D", true, false).filter(func(n): return n.is_visible_in_tree())
	var hell := func() -> float:
		await _frames(3)
		await RenderingServer.frame_post_draw
		return root.get_texture().get_image().get_pixel(640, 600).get_luminance()
	var h0: float = await hell.call()
	print("BT probe suche unter ", alle.size(), " Teilen, Helligkeit ", h0)
	while alle.size() > 1 and h0 > 0.9:
		alle = alle.filter(func(n): return is_instance_valid(n))
		var teil := alle.slice(0, alle.size() / 2)
		for n in teil:
			n.visible = false
		var h: float = await hell.call()
		for n in teil:
			if is_instance_valid(n):                                 # (birds and visitors may be gone meanwhile)
				n.visible = true
		alle = teil if h < h0 - 0.05 else alle.slice(alle.size() / 2)
	if alle.size() == 1:
		var g: GeometryInstance3D = alle[0]
		g.visible = false
		var h1: float = await hell.call()
		g.visible = true
		print("BT probe gefunden ", g.get_class(), " ", g.get_path(), " ohne: ", h1, " ebene ", g.layers, " ", (bt().tal.global_transform.affine_inverse() * g.global_transform) * g.get_aabb(), " material ", g.material_override,
				" ", g.material_override.shader.resource_path if g.material_override is ShaderMaterial else "", " ", g.material_override.albedo_color if g.material_override is StandardMaterial3D else "", " vorher ", g.get_parent().get_child(maxi(0, g.get_index() - 1)), " bis ", g.visibility_range_end)
	for v in ["normal"]:
		var c0 := {}
		var s0 = m.sun.shadow_enabled
		var g0 = m.env.glow_enabled
		match v:
			"ohne_schatten":
				m.sun.shadow_enabled = false
			"ohne_sonne":
				m.sun.visible = false
			"ohne_relief":
				c0["relief"] = mt.get_shader_parameter("relief")
			"ohne_foto":
				c0["photo"] = mt.get_shader_parameter("photo")
			"ohne_glanz":
				m.env.glow_enabled = false
			"ohne_boden":
				for c in bt()._chunk_mi:
					bt()._chunk_mi[c][0].visible = false
		for k in c0:
			mt.set_shader_parameter(k, 0.0)
		await _warte(1.5)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s%s_probe_%s.png" % [aus, name, v])
		for k in c0:
			mt.set_shader_parameter(k, c0[k])
		m.sun.shadow_enabled = s0
		m.sun.visible = true
		m.env.glow_enabled = g0
	for c in bt()._chunk_mi:
		bt()._chunk_mi[c][0].visible = true


func _anzeigen(on: bool) -> void:
	for n in root.find_children("*", "Label3D", true, false):    # names of the places
		if not on:
			n.transparency = 1.0
	for n in root.find_children("*", "CanvasLayer", true, false):
		if on and n.has_meta("bt_aus"):
			n.visible = true
			n.remove_meta("bt_aus")
		elif not on and n.visible:
			n.visible = false
			n.set_meta("bt_aus", true)
