extends SceneTree
## Bilder und Messung von Kapitel 7 (Probestück), so wie sie ein Spieler sieht (Folgekamera), ohne Grafikkarte unter Xvfb:
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render2.lock xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . \
##     --fixed-fps 20 -s "$PWD/../werkzeuge/kit_k7_bilder.gd" -- --no-update --no-tour --grafik normal --qual medium --aus <prefix_>
##     [--nur blick,wiese] [--messen 8] [--kapitel6]
## Schreibt <prefix><name>.png und druckt Rechenzeit pro Bild (CPU aller Fäden), Draw Calls, Dreiecke. --kapitel6: dieselbe
## Messung an fünf Stellen von Kapitel 6 (Vergleich).

const G = preload("res://scripts/kit_k7_gelaende.gd")
# name, figure at [s, q of the axis], looking at [s, q] - the camera is the follow camera of the game; "frei": [x, y over ground, z, to x, y, z]
const VIEWS := [
	["blick", [31.0, 0.0], [60.0, -3.0]],
	["steinbock", [61.5, 2.0], [76.0, 0.2]],
	["bach", [73.0, 1.5], [58.0, -9.0]],
	["biegung", [84.0, 2.0], [101.0, 1.0]],
	["biegung2", [118.0, 2.0], [140.0, 0.0]],
	["tal3", [168.0, 2.0], [186.0, -1.0]],
	["wiese", [196.0, 3.0], [221.0, -2.0]],
	["wiese2", [222.0, 5.0], [204.0, -6.0]],
	["nische", [0.0, 0.0], [0.0, 0.0]],
	["nische_eingang", [103.0, 3.0], [0.0, 0.0]],
	["zurueck", [50.0, 1.0], [27.0, 0.0]],
	["gang", [15.0, 0.0], [24.0, 0.0]],
	["oben", [], []]]
# the places of the chapter: name, [figure x, z], [looking at x, z] (names of kit_k7_orte.gd or numbers), hour (0 = as it is), look up (deg)
const ORTE := [
	["o_bock", [-1427.0, 921.6], [-1436.0, 925.0]], ["o_bock2", [-1423.0, 919.5], [-1432.1, 924.7]],
	["o_gischt", "stufe_unten", "stufe_oben"], ["o_gischt2", "band_1", "band_2"], ["o_kante", [-1531.0, 587.0], [-1521.0, 587.0]], ["o_kante2", [-1283.5, 73.5], [-1293.0, 74.5]], ["o_band2", [-1296.5, 77.5], [-1287.0, 72.5]],
	["o_stufe", [-1545.5, 842.0], "stufe"], ["o_stufe_oben", "stufe_oben", [-1557.0, 806.0]], ["o_stufe_zurueck", [-1557.5, 822.0], "stufe_unten"],
	["o_lichtung", [-1534.0, 780.0], [-1540.0, 752.0]], ["o_nische2", [-1504.8, 770.8], [-1498.0, 772.6]], ["o_bogen", [-1572.0, 753.5], [-1595.0, 746.0]],
	["o_steine", [-1618.2, 712.4], "steine_3"], ["o_steine2", "steine_ufer2", [-1614.0, 681.0]], ["o_nische3", [-1612.0, 583.6], [-1614.6, 578.0]],
	["o_platte1", [-1589.5, 604.0], [-1574.0, 591.0]], ["o_gabel1", [-1553.0, 597.0], [-1536.0, 584.0]], ["o_band1", [-1530.5, 588.0], [-1520.0, 587.0]],
	["o_unten1", [-1549.0, 568.0], [-1569.0, 548.0]], ["o_unten2", [-1575.0, 513.0], [-1589.0, 492.0]], ["o_aussicht1", "aussicht1", "aussicht1_blick"],
	["o_gabel1_ende", [-1579.0, 446.0], [-1586.0, 424.0]], ["o_nische4", [-1541.5, 419.5], "arve"], ["o_blumen", [-1545.0, 400.5], [-1516.0, 410.0]],
	["o_ring", [-1488.0, 402.5], [-1483.4, 392.0]], ["o_ring2", [-1486.4, 389.0], "stein_c"], ["o_durchgang5", [-1479.6, 363.0], "durchgang5"],
	["o_nische5", [-1500.5, 321.5], "geissen"], ["o_golden", [-1453.0, 303.0], [-1457.0, 283.0]], ["o_golden2", [-1476.0, 262.0], [-1470.0, 241.0]],
	["o_gabel2", [-1424.0, 235.0], [-1404.0, 238.0]], ["o_gang", [-1383.0, 243.6], "gang_ein"], ["o_gang_aus", [-1349.5, 227.0], "gang_aus"],
	["o_hoch", [-1393.0, 212.5], [-1370.0, 213.0]], ["o_durchgang6", [-1373.0, 213.4], "durchgang6"], ["o_gabel2_ende", [-1343.0, 199.0], [-1339.0, 180.0]],
	["o_wasserfall", [-1319.0, 152.0], [-1309.0, 142.0]], ["o_nische6", [-1297.6, 101.0], [-1293.0, 107.0]], ["o_band", [-1305.0, 74.0], [-1286.0, 77.0]],
	["o_band_oben", [-1280.5, 76.0], [-1300.0, 77.0]], ["o_abend", [-1238.0, 46.0], [-1224.0, 24.0], 18.8], ["o_zeichen", [-1226.0, 24.0], "zeichen", 18.8],
	["o_rast", [-1222.0, 24.0], [-1238.0, 44.0], 18.8], ["o_uralt", [-1447.0, 872.0], [-1442.8, 874.0]]]
const K6 := [["k6_urwald", [-1155, 432], [-1168, 458]], ["k6_schlucht", [-1202.5, 532.3], [-1210.8, 550.5]], ["k6_wiese", [-1292, 705], [-1330, 755]],
	["k6_talende", [-1388, 818], [-1404, 880]], ["k6_band", [-1024, 430], [-1075, 400]]]

var m
var vp: SubViewport
var cam: Camera3D
var aus := "/tmp/k7_"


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


func _ort(a) -> Vector2:
	return load("res://scripts/kit_k7_orte.gd").ort(a) if a is String else Vector2(a[0], a[1])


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
	var k6 := "--kapitel6" in OS.get_cmdline_user_args()
	c({"do": "start", "kapitel": 6 if k6 else 7, "rolle": "tochter", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	for i in range(3000):
		await process_frame
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
	c({"do": "frei", "on": true})
	for i in range(6):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await _frames(4)
	# sex and hair of the figure come by chance in the game (also for «Tochter»): here one of the possible ones that fits the role
	for i in range(30):
		var f = m.kit.figur.a
		if str(f.sex) == "f" and f.fig != null and str(f.fig.get("hair_key")) in ["lang", "dutt"]:
			break
		m.kit.figur.bauen("tochter", m.kit.figur.pos(), 0.0)
		await _frames(2)
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	print(Time.get_ticks_msec(), " K7 bereit, qualität ", m.quality, " grafik ", m.grafik_mode, " ", c({"do": "info"}).get("kit", {}).get("phase"))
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
	for v in (K6 if k6 else VIEWS + ORTE):
		var nm := str(v[0])
		if nur != "" and not nm in nur.split(","):
			continue
		var at := Vector2.ZERO
		var zu := Vector2.ZERO
		if k6:
			at = Vector2(v[1][0], v[1][1])
			zu = Vector2(v[2][0], v[2][1])
		elif nm.begins_with("nische"):
			var L: Array = G.NISCHEN[0]
			zu = Vector2(L[-1][0], L[-1][1])
			at = Vector2(L[-2][0], L[-2][1]).lerp(zu, 0.55) if nm == "nische" else G.punkt(v[1][0], v[1][1])
			if nm == "nische":
				zu += (zu - at).orthogonal().normalized() * 1.6     # the crystals beside the figure, not behind it
			else:
				zu = Vector2(L[1][0], L[1][1])
		elif nm.begins_with("o_"):
			at = _ort(v[1])
			zu = _ort(v[2])
			m.set_hour(float(v[3]) if v.size() > 3 else 9.7)
		elif nm != "oben":
			at = G.punkt(v[1][0], v[1][1])
			zu = G.punkt(v[2][0], v[2][1])
		if nm != "oben":
			var h := atan2(-(zu.x - at.x), -(zu.y - at.y))
			c({"do": "setzen", "tal": [at.x, at.y], "blick": h})
			await _frames(16)
			cam.global_transform = m.view_cam.global_transform
			cam.fov = m.view_cam.fov
			if nm.begins_with("o_"):                             # a step to the side: the figure does not hide the place
				cam.global_position += cam.global_transform.basis.x * 1.1
			cam.cull_mask = m.view_cam.cull_mask
		else:
			cam.cull_mask = 1
			cam.fov = 50.0
			cam.look_at_from_position(kit.par.W(Vector3(-1475, 900, 1010)), kit.par.W(Vector3(-1487, 680, 908)), Vector3.UP)
		if nm.begins_with("o_gischt"):                          # from above onto the foot of the little falls
			var fuss := Vector3(-1557.0, 674.6, 835.0) if nm == "o_gischt" else Vector3(-1288.3, 687.2, 84.3)
			cam.look_at_from_position(kit.par.W(fuss + (Vector3(5.5, 4.6, 3.6) if nm == "o_gischt" else Vector3(-6.0, 4.2, -4.0))), kit.par.W(fuss), Vector3.UP)
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var ms := []
		for i in range(3 + int(_arg("--messen", "0"))):
			var t0 := _cpu()
			await RenderingServer.frame_post_draw
			if i > 2:
				ms.append(_cpu() - t0)
		ms.sort()
		vp.get_texture().get_image().save_png(aus + nm + ".png")
		var bo = kit.par.boden.welt.steinbock
		if nm.begins_with("o_bock") and bo != null and is_instance_valid(bo):
			print("K7 Steinbock im Bild: ", cam.is_position_in_frustum(bo.global_position), " bei ", cam.unproject_position(bo.global_position), " Abstand ", bo.global_position.distance_to(cam.global_position))
		print("K7BILD ", nm, " ms ", ms[ms.size() / 2] if not ms.is_empty() else -1, " draw ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" dreiecke ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " sonne ", m.sun_pos())
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	quit(0)
