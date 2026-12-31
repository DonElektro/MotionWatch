extends SceneTree
## Neuer Himmel (himmel.gd): Bilder vorher / nachher, Rechenzeit und Helligkeit, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/himmel_bilder.gd" -- --no-update --no-tour
##       --aus <ordner/> [--nur 01_klar,07_abendrot] [--messen N] [--vergleich] [--nur-neu] [--gross 1280x720]
## --messen N: Rechenzeit je Bild an / aus im Wechsel (3 Runden, je der ruhigste Block). --vergleich: Helligkeit von Himmel, Boden und
## Kamerabild von MoveEye an / aus (angehalten). Die Kamera hat die Maske der grossen Ansicht, ohne Bedienung.

# Name: [Szene, Wetter, Gewitter, Stunde (oder «auf» / «unter» + Sonnenhöhe), Blick: Grad von Norden oder Versatz zur Sonne, Neigung, Grafik, hoch]
const FAELLE := {
	"01_klar": ["camping", "clear", false, 14.5, 20.0, 12.0, "nice", false],
	"02_bewoelkt": ["camping", "cloudy", false, 14.5, 20.0, 14.0, "nice", false],
	"03_regen": ["camping", "rain", false, 14.5, 20.0, 12.0, "nice", false],
	"04_gewitter": ["camping", "rain", true, 16.0, 20.0, 12.0, "nice", false],
	"05_schnee": ["camping", "snow", false, 13.0, 20.0, 12.0, "nice", false],
	"06_nebel": ["camping", "fog", false, 10.0, 20.0, 12.0, "nice", false],
	"07_abendrot": ["camping", "clear", false, ["unter", 0.8], ["sonne", 14.0], 10.0, "nice", false],
	"08_blaue_stunde": ["camping", "clear", false, ["unter", -4.8], ["sonne", 14.0], 10.0, "nice", false],
	"09_morgenrot_berg": ["bergtal", "clear", false, ["auf", -0.3], 235.0, 12.0, "nice", false],
	"10_abend_berg": ["bergtal", "clear", false, ["unter", 2.2], 140.0, 9.0, "nice", false],
	"11_einfach": ["camping", "cloudy", false, 14.5, 20.0, 14.0, "simple", false],
	"12_handy": ["camping", "clear", false, 11.0, 60.0, 14.0, "lite", true],
	"13_oben": ["camping", "cloudy", false, 14.5, 20.0, 55.0, "nice", false],
	"14_gegenlicht": ["camping", "cloudy", false, 17.5, ["sonne", 20.0], 14.0, "nice", false],
	"15_nacht": ["camping", "clear", false, 0.5, 20.0, 20.0, "nice", false],
	"16_abend_bewoelkt": ["camping", "cloudy", false, ["unter", 1.0], ["sonne", 30.0], 12.0, "nice", false]}
var main
var vp: SubViewport
var cam: Camera3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	if main != null and main.get("himmel") != null and bool(main.himmel._fertig):
		RenderingServer.render_loop_enabled = false        # beim Warten nichts zeichnen (spart viel Zeit)
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _stunde(was: Variant) -> float:
	if typeof(was) != TYPE_ARRAY:
		return float(was)
	var auf: bool = str(was[0]) == "auf"
	var best := 12.0
	var fehl := 1.0e9
	var h: float = 2.0 if auf else 13.0
	while h < (11.0 if auf else 23.5):
		main.set_hour(h)
		main._sun_cache = [-1.0, Vector2.ZERO]
		var f: float = absf(float(main.sun_el()) - float(was[1]))
		if f < fehl:
			fehl = f
			best = h
		h += 0.03
	return best


func _cpu() -> float:
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ)
	var w := f.get_line().get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0


func _schalten(neu: bool) -> void:
	OS.set_environment("MW_HIMMEL", "" if neu else "alt")
	main._update_sky()
	await wait(0.8)
	main._update_sky()
	await wait(0.6)


func _mittel(im: Image, y0: float, y1: float) -> Vector3:
	var s := Vector3.ZERO
	var n := 0
	for y in range(int(y0 * im.get_height()), int(y1 * im.get_height()), 2):
		for x in range(0, im.get_width(), 2):
			var c := im.get_pixel(x, y)
			s += Vector3(c.r, c.g, c.b) * 255.0
			n += 1
	return s / maxf(1.0, n)


func _bild(n := 4) -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik (haeuser-1)
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(n):
		await RenderingServer.frame_post_draw
	var im: Image = null                                               # hellstes von vier: in jedem vierten Zusatzbild fehlt der Software-Grafik
	var hell := -1.0                                                   # der Grunddurchgang (Sonne mit Schatten und Stärke 0, alt wie neu)
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b: Image = vp.get_texture().get_image()
		var h: float = _mittel(b, 0.6, 1.0).length()
		if h > hell:
			hell = h
			im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return im


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(1.0)
	main.eco_idle = false
	main.auto_perf = false
	if main.get("handy") != null:
		main.handy.on = false
	main.season = "7"
	main.jahreszeiten.set_mode("sommer")
	main.wind = 8.0
	main.control({"action": "set", "id": "auto", "value": false})
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	cam.fov = 58.0
	vp.add_child(cam)
	cam.current = true
	var aus := _arg("--aus", "/tmp/himmel_")
	var nur := _arg("--nur")
	var ug := OS.get_cmdline_user_args()
	var g := _arg("--gross", "1280x720").split("x")
	var szene := ""
	var grafik := ""
	for name in FAELLE:
		if nur != "" and not name in nur.split(","):
			continue
		var f: Array = FAELLE[name]
		if str(f[6]) != grafik:
			grafik = f[6]
			main.set_grafik_mode("lite" if grafik == "lite" else "normal")
			if grafik != "lite":
				main._set_quality(grafik)
		if str(f[0]) != szene:
			szene = f[0]
			main.set_scene(szene)
			await wait(float(_arg("--vorlauf", "4")))              # das Bergtal braucht länger, bis Dunst und Boden stehen
		for v in main.visitors.get_children():
			v.queue_free()
		main.white_light.visible = false            # (Fehler der Software-Grafik mit dem Scheinwerfer, siehe haeuser-1)
		main.weather = f[1]
		main.thunder = f[2]
		main.set_hour(_stunde(f[3]))
		main._sun_cache = [-1.0, Vector2.ZERO]
		main._flash_next = main.now() + 1.0e6
		vp.size = Vector2i(560, 1000) if f[7] else Vector2i(int(g[0]), int(g[1]))
		cam.far = main.view_cam.far
		if _arg("--az") != "":
			f = f.duplicate()
			f[4] = float(_arg("--az"))
		var az: float = float(main.sun_pos().y) + float(f[4][1]) if typeof(f[4]) == TYPE_ARRAY else float(f[4])
		var ort := Vector3(0.0, 4.0, 6.0)
		if szene == "bergtal":
			var bt: Object = main.scenes.data["bergtal"]
			var o := _arg("--ort", "-142,-332,30").split(",")
			ort = bt.W(bt.P(float(o[0]), float(o[1]), float(o[2])))
		cam.global_position = ort
		cam.rotation = Vector3(deg_to_rad(float(f[5])), deg_to_rad(-az), 0.0)
		main.view_cam.global_transform = cam.global_transform
		print("HIMMEL ", name, " Stunde ", snappedf(main.hour(), 0.01), " Sonne ", snappedf(main.sun_el(), 0.1), " Azimut ", snappedf(main.sun_pos().y, 1.0), " Grafik ", main.quality)
		await _schalten(true)
		while not bool(main.himmel._fertig):
			await process_frame
		await wait(1.0)
		print("HIMMEL info ", main.himmel.info())
		if "--vergleich" in ug:
			await _vergleich(name)
			continue
		if int(_arg("--messen", "0")) > 0:
			await _messen(name, int(_arg("--messen")))
			continue
		if "--rundum" in ug:
			for i in range(8):
				cam.rotation.y = deg_to_rad(-45.0 * i)
				(await _bild()).save_png("%s%s_r%d.png" % [aus, name, i * 45])
			continue
		for neu in ([true] if "--nur-neu" in ug else [true, false]):
			await _schalten(neu)
			var im := await _bild()
			im.save_png("%s%s_%s.png" % [aus, name, "neu" if neu else "alt"])
	quit()


func _messen(name: String, n: int) -> void:
	var best := {true: INF, false: INF}
	var wand := {true: INF, false: INF}
	for r in range(3):
		for neu in [true, false]:
			await _schalten(neu)
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(4):
				await RenderingServer.frame_post_draw
			for b in range(3):
				var c0 := _cpu()
				var t0 := Time.get_ticks_usec()
				for i in range(n):
					await RenderingServer.frame_post_draw
				best[neu] = minf(best[neu], (_cpu() - c0) / n)
				wand[neu] = minf(wand[neu], (Time.get_ticks_usec() - t0) / 1000.0 / n)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("MESSEN %s neu %.1f alt %.1f ms Rechenzeit (%+.1f %%), Uhr neu %.1f alt %.1f ms (%+.1f %%)" % [name, best[true], best[false],
			(best[true] / best[false] - 1.0) * 100.0, wand[true], wand[false], (wand[true] / wand[false] - 1.0) * 100.0])


func _vergleich(name: String) -> void:
	var werte := []
	var kopf: SubViewport = main.vps[0]
	main.inhalte.mode = "aus"                    # ohne Foto-Himmel vergleichen (nicht gespeichert)
	main.inhalte._update_sky()
	main._update_sky()
	await wait(1.0)
	paused = true
	for neu in [false, true, false]:
		OS.set_environment("MW_HIMMEL", "" if neu else "alt")
		main.himmel._t = 0.0
		main.himmel._process(0.0)
		var im := await _bild(6)
		kopf.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in range(4):
			await RenderingServer.frame_post_draw
		var k := kopf.get_texture().get_image()
		kopf.render_target_update_mode = SubViewport.UPDATE_DISABLED
		werte.append([_mittel(im, 0.0, 0.42), _mittel(im, 0.8, 1.0), _mittel(k, 0.0, 1.0)])
	paused = false
	var l := func(v: Vector3) -> float: return v.dot(Vector3(0.299, 0.587, 0.114))
	print("VERGLEICH %s Himmel alt %.1f neu %.1f (%+.1f %%) | Boden alt %.2f neu %.2f nochmals alt %.2f | MoveEye alt %.2f neu %.2f nochmals alt %.2f" % [name,
			l.call(werte[0][0]), l.call(werte[1][0]), (l.call(werte[1][0]) / l.call(werte[0][0]) - 1.0) * 100.0,
			l.call(werte[0][1]), l.call(werte[1][1]), l.call(werte[2][1]), l.call(werte[0][2]), l.call(werte[1][2]), l.call(werte[2][2])])
