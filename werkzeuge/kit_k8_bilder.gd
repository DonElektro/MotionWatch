extends SceneTree
## Bilder und Messung von Kapitel 8, so wie sie ein Spieler sieht (Folgekamera), ohne Grafikkarte unter Xvfb:
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render2.lock xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . \
##     --fixed-fps 20 -s "$PWD/../werkzeuge/kit_k8_bilder.gd" -- --no-update --no-tour --grafik normal --qual medium --aus <prefix_>
##     [--nur wiese,bruecke] [--messen 8]
## Schreibt <prefix><name>.png und druckt Rechenzeit pro Bild (CPU aller Fäden), Draw Calls, Dreiecke. 

const G = preload("res://scripts/kit_k8_gelaende.gd")
# the places of the chapter: name, [figure x, z], [looking at x, z] (names of kit_k8_orte.gd or numbers), hour (0 = 9.2)
const ORTE := [
	["rast", [-1229.0, 38.0], "zeichen", 8.2], ["durchgang", [-1220.5, 25.5], [-1213.0, 14.0], 8.3], ["huette", [-1213.0, -29.0], [-1200.0, -34.6]],
	["mauern", [-1235.0, -45.0], [-1247.0, -49.5]], ["mauer_zeichen", [-1257.0, -65.0], [-1249.0, -73.0]], ["pferch", [-1254.0, -80.0], "pferch"], ["murmel", [-1192.0, -106.0], [-1181.0, -104.0]],
	["stamm", [-1187.5, -153.0], [-1176.5, -165.0]], ["stamm_nah", [-1180.5, -160.0], "stamm_b"], ["wald", [-1142.0, -213.0], [-1158.0, -219.0]],
	["nische3", [-1148.0, -249.0], [-1150.5, -260.0]], ["gabel1", [-1196.0, -256.0], [-1208.0, -270.0]], ["kristalle", [-1186.0, -296.0], [-1193.0, -303.0]], ["kristalle_aus", [-1160.0, -336.0], [-1163.0, -349.0]],
	["wiese", [-1230.0, -278.0], [-1240.0, -298.0]], ["horst", [-1116.0, -351.5], "horst"], ["rutsch_oben", [-1137.5, -411.0], [-1150.0, -424.0]], ["rutsche", [-1146.0, -418.5], [-1160.0, -442.0]], ["rutsch_unten", "rutsch_unten", "rutsch_fels_3"],
	["salamander", "nische5", [-1151.5, -524.5]], ["band", [-1208.0, -536.0], [-1194.0, -546.0]], ["band_oben", "band_zu", "band_maggie"], ["nische6", [-1114.5, -545.5], [-1116.0, -536.0]],
	["ritz_1", [-1109.0, -582.0], "ritz_1"], ["gabel2", [-1103.0, -588.0], [-1097.0, -605.0]], ["pfad2", [-1079.0, -622.0], [-1086.0, -640.0]], ["bach", [-1120.0, -624.0], [-1117.0, -640.0]], ["ritz_2", [-1100.0, -693.0], [-1090.0, -693.5]],
	["tor", [-1080.0, -735.5], "ritz_tor"], ["drehsteine", [-1072.5, -734.5], "drehstein_2"], ["griffe", [-1016.0, -731.0], "griffe_oben"], ["griffe_nah", [-1004.5, -734.0], "griffe_3"], ["griffe_oben", [-994.0, -737.5], [-978.0, -748.0]],
	["regenbogen", [-908.0, -739.0], [-898.0, -737.0]], ["bruecke", [-931.0, -808.0], "bruecke_unten"], ["bruecke_mitte", [-917.0, -823.0], "bruecke_b"], ["bruecke_seite", [-928.0, -820.0], [-906.0, -833.0]],
	["hoehle", [-765.0, -813.0], [-748.0, -823.0]], ["hoehle_innen", [-737.0, -829.0], "wandkarte"], ["hoehle_zeichen", [-728.0, -831.0], "hoehle_zeichen"], ["oben_bruecke", [], []], ["oben_tor", [], []], ["oben_hoehle", [], []]]
# seen from the air: [from x, over the ground, z, to x, y over the ground, z]
const OBEN := {"oben_bruecke": [-955.0, 34.0, -800.0, -908.0, 0.0, -832.0], "oben_hoehle": [-790.0, 34.0, -780.0, -745.0, 0.0, -826.0], "oben_tor": [-1100.0, 40.0, -770.0, -1062.0, 0.0, -735.0]}

var m
var vp: SubViewport
var cam: Camera3D
var aus := "/tmp/k8_"


func _initialize() -> void:
	aus = _arg("--aus", aus)
	RenderingServer.render_loop_enabled = false              # draw only the frames we keep (needs --fixed-fps)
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


func kit_holder() -> Node:
	return m.kit.par.boden.welt.holder


func _stunde(v: Array) -> float:
	"""the hour the chapter has there (kit_k8_daten.ZEITEN)"""
	if v.size() > 3:
		return float(v[3])
	var s: float = G.s_bei(_ort(v[1])) if v[1] is String or not (v[1] as Array).is_empty() else 1500.0
	for e in [[60.0, 8.2], [180.0, 8.9], [420.0, 9.6], [740.0, 10.2], [880.0, 11.4], [1060.0, 12.0], [1340.0, 13.0], [1500.0, 14.0], [1630.0, 14.9]]:
		if s < float(e[0]):
			return e[1]
	return 15.6


func _ort(a) -> Vector2:
	return load("res://scripts/kit_k8_orte.gd").ort(a) if a is String else Vector2(a[0], a[1])


func _cpu() -> float:
	var t := FileAccess.open("/proc/self/stat", FileAccess.READ).get_line()
	var w := t.get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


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
	c({"do": "start", "kapitel": 8, "rolle": "tochter", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	for i in range(3000):
		await process_frame
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
	c({"do": "frei", "on": true})
	for i in range(6):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await _frames(4)
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	if "--fremd" in OS.get_cmdline_user_args():                # what else is drawn: the biggest visible meshes that are not ours
		var L := {}
		for n in root.find_children("*", "GeometryInstance3D", true, false):
			if not (n as Node3D).is_visible_in_tree() or kit_holder().is_ancestor_of(n):
				continue
			var ab: AABB = n.global_transform * n.get_aabb()
			if n is MeshInstance3D and ab.size.length() > 25.0:
				print("K8GROSS ", n.get_path(), " ", n.name, " Mitte ", m.kit.par.boden.bt.V(ab.get_center()).round(), " Grösse ", ab.size.round(), " Ebenen ", n.layers)
			var t := 0
			if n is MeshInstance3D and n.mesh != null:
				t = n.mesh.get_faces().size() / 3
			elif n is MultiMeshInstance3D and n.multimesh != null and n.multimesh.mesh != null:
				t = n.multimesh.mesh.get_faces().size() / 3 * n.multimesh.instance_count
			var k := str(n.get_path()).get_slice("/", 3) + "/" + str(n.get_path()).get_slice("/", 4) + "/" + str(n.get_path()).get_slice("/", 5) + " " + n.get_class() + " weit %d Ebenen %d" % [int(n.visibility_range_end), n.layers]
			if not L.has(k):
				L[k] = [0, 0, ""]
			L[k][0] += t
			L[k][1] += 1
			L[k][2] = str(m.kit.par.boden.bt.V(n.global_position).round())
		var ks := L.keys()
		ks.sort_custom(func(a, b): return L[a][0] > L[b][0])
		for k in ks.slice(0, 40):
			print("K8FREMD ", k, " ", L[k])
	print("K8INFO ", m.kit.par.boden.welt.info())
	print(Time.get_ticks_msec(), " K8 bereit, qualität ", m.quality, " grafik ", m.grafik_mode, " ", c({"do": "info"}).get("kit", {}).get("phase"))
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
	# ohne «flora_licht» (Farbstimmung): deren Ebene liest das Bild im eigenen SubViewport hier als schwarz; sie ändert nur ~3 % Farbton
	var nur := _arg("--nur")
	var kit = m.kit
	for v in ORTE:
		var nm := str(v[0])
		if nur != "" and not nm in nur.split(","):
			continue
		m.set_hour(_stunde(v))
		if OBEN.has(nm):
			var e: Array = OBEN[nm]
			cam.cull_mask = 1
			cam.fov = 60.0
			c({"do": "setzen", "tal": [e[3] - 14.0, e[5] + 14.0], "blick": 0.0})
			await _frames(6)
			cam.look_at_from_position(kit.par.W(Vector3(e[0], 697.0 + e[1], e[2])), kit.par.W(Vector3(e[3], 697.0 + e[4], e[5])), Vector3.UP)
		else:
			var at := _ort(v[1])
			var zu := _ort(v[2])
			c({"do": "setzen", "tal": [at.x, at.y], "blick": atan2(-(zu.x - at.x), -(zu.y - at.y))})
			await _frames(16)
			cam.global_transform = m.view_cam.global_transform
			cam.fov = m.view_cam.fov
			cam.global_position += cam.global_transform.basis.x * 0.9    # a step to the side: the figure does not hide the place
			cam.cull_mask = m.view_cam.cull_mask
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		RenderingServer.render_loop_enabled = true
		var ms := []
		for i in range(3 + int(_arg("--messen", "0"))):
			var t0 := _cpu()
			await RenderingServer.frame_post_draw
			if i > 2:
				ms.append(_cpu() - t0)
		ms.sort()
		vp.get_texture().get_image().save_png(aus + nm + ".png")
		print("K8BILD ", nm, " tiere ", kit.par.boden.welt.tiere.size(), " ms ", ms[ms.size() / 2] if not ms.is_empty() else -1, " draw ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" dreiecke ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " sonne ", m.sun_pos())
		if "--teile" in OS.get_cmdline_user_args():             # what costs how much: without the valley, then without each kind of mesh
			for was in ["alles", "MultiMeshInstance3D", "MeshInstance3D"]:
				var weg := []
				for n in kit.par.boden.welt.holder.find_children("*", "" if was == "alles" else was, true, false):
					if n is Node3D and (n as Node3D).visible:
						weg.append(n)
						(n as Node3D).visible = false
				for i in range(3):
					await RenderingServer.frame_post_draw
				print("K8TEIL ohne ", was, ": ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
				for n in weg:
					(n as Node3D).visible = true
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		for i in range(2):
			await RenderingServer.frame_post_draw
		if "--teile" in OS.get_cmdline_user_args():
			print("K8TEIL andere Fenster: ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		RenderingServer.render_loop_enabled = false
	quit(0)
