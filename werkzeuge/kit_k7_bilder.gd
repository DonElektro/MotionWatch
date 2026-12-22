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
	for v in (K6 if k6 else VIEWS):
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
		elif nm != "oben":
			at = G.punkt(v[1][0], v[1][1])
			zu = G.punkt(v[2][0], v[2][1])
		if nm != "oben":
			var h := atan2(-(zu.x - at.x), -(zu.y - at.y))
			c({"do": "setzen", "tal": [at.x, at.y], "blick": h})
			await _frames(16)
			cam.global_transform = m.view_cam.global_transform
			cam.fov = m.view_cam.fov
			cam.cull_mask = m.view_cam.cull_mask
		else:
			cam.cull_mask = 1
			cam.fov = 50.0
			cam.look_at_from_position(kit.par.W(Vector3(-1475, 900, 1010)), kit.par.W(Vector3(-1487, 680, 908)), Vector3.UP)
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var ms := []
		for i in range(3 + int(_arg("--messen", "0"))):
			var t0 := _cpu()
			await RenderingServer.frame_post_draw
			if i > 2:
				ms.append(_cpu() - t0)
		ms.sort()
		vp.get_texture().get_image().save_png(aus + nm + ".png")
		print("K7BILD ", nm, " ms ", ms[ms.size() / 2] if not ms.is_empty() else -1, " draw ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" dreiecke ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " sonne ", m.sun_pos())
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	quit(0)
