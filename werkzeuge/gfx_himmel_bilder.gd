extends SceneTree
## Vorher-/Nachher-Bilder «Grafik Wasser / Himmel / Ultra» (Bergtal, Sommer): gleiche Stellen, gleiche Zeiten, nur die 3D-Ansicht
## (Bedienung ausgeblendet). Unter Xvfb, Normal (OpenGL) oder Hoch / Ultra (Forward+, Vulkan – headless mit lavapipe):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> [--rendering-method forward_plus] --path . \
##       -s "$PWD/../werkzeuge/gfx_himmel_bilder.gd" -- --no-update --no-tour --aus <ordner/prefix_> [--stufe normal|hoch|ultra]
##       [--nur bach,fall,tuff,gumpi,see,morgen,abend,dunst] [--perf]
## --perf: je Stelle zusätzlich 3 s die Bildzeit messen (ms pro Bild, Mittel) und als «PERF <stelle> <ms>» ausgeben.

var main
var out := "/tmp/gfx/"
var nur := []
var perf := false
var stufe := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1]
	i = args.find("--nur")
	if i >= 0:
		nur = Array(args[i + 1].split(","))
	i = args.find("--stufe")
	if i >= 0:
		stufe = args[i + 1]
	perf = "--perf" in args
	var ws := args.find("--gross")
	DisplayServer.window_set_size(Vector2i(int(args[ws + 1].get_slice("x", 0)), int(args[ws + 1].get_slice("x", 1))) if ws >= 0 else Vector2i(1280, 720))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


var _cam_t := Transform3D()


func _hold(_dt := 0.0) -> void:
	main.view_cam.global_transform = _cam_t


func _ui_off() -> void:
	for n in main.find_children("*", "CanvasLayer", true, false):
		(n as CanvasLayer).visible = false
	for n in main.get_children():
		if n is Control:
			(n as Control).visible = false


func _bild(name: String) -> void:
	_ui_off()
	for k in range(3):
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(out + name + ".png")
	print("BILD ", out + name + ".png")
	if perf:
		var t0 := Time.get_ticks_usec()
		var n := 0
		while Time.get_ticks_usec() - t0 < 3000000:
			await process_frame
			n += 1
		print("PERF %s %.1f ms" % [name, (Time.get_ticks_usec() - t0) / 1000.0 / n])


func _look(bt, eye: Vector3, at: Vector3) -> void:
	var e: Vector3 = bt.W(eye)
	var a: Vector3 = bt.W(at)
	_cam_t = Transform3D(Basis(), e).looking_at(a, Vector3.UP)
	main.set_view(0)
	main.view_cam.global_transform = _cam_t


func _sun_dir() -> Vector3:
	var d: Vector3 = main.sun.global_transform.basis.z
	d.y = 0.0
	return d.normalized()


func _run() -> void:
	await wait(3.0)
	main.eco_idle = false
	main.news_popup = false
	if stufe != "" and main.hoch != null and main.hoch.has_method("set_stufe_test"):
		main.hoch.set_stufe_test(stufe)
	var qi := OS.get_cmdline_user_args().find("--qualitaet")
	if qi >= 0:
		main._set_quality(OS.get_cmdline_user_args()[qi + 1])     # (llvmpipe: sonst «einfach»)
	main.jahreszeiten.set_mode("sommer")
	main.weather = "clear"
	main.wind = 8.0
	main.set_hour(10.0)
	main.set_scene("bergtal")
	await wait(6.0)
	if main.news != null and main.news.visible:
		main.news.visible = false
	var bt = main.scenes.data["bergtal"]
	if "--ohne-kameras" in OS.get_cmdline_user_args():
		for vp in main.find_children("*", "SubViewport", true, false):
			(vp as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	process_frame.connect(_hold)
	var want := func(k): return nur.is_empty() or k in nur
	print("GRAFIK ", main.hoch.state_text() if main.hoch != null else "-", " / ", load("res://scripts/quality.gd").renderer(), " / quality ", main.quality, " / natur ", main.natur.info() if main.natur != null else "-")
	# 1. der Bach auf der Alp (Tschuggenbach zwischen (200, 220) und (120, 110)), von der Seite, bachaufwärts
	if want.call("bach"):
		main.set_hour(11.0)
		var a := Vector2(150, 151)
		var dd := (Vector2(120, 110) - Vector2(200, 220)).normalized()     # bachab
		var nn := Vector2(dd.y, -dd.x)
		var e2 := a + nn * 3.5
		_look(bt, bt.P(e2.x, e2.y, 1.6), bt.P(a.x + dd.x * 9.0, a.y + dd.y * 9.0, 0.0))
		await wait(2.0)
		await _bild("bach")
	# 2. der Wasserfall am Kopf der Schlucht (Tüfelsschlund), von unten in der Schlucht
	if want.call("fall"):
		main.set_hour(13.0)
		var top: float = bt._bed_at(0, -92.0 + 16.0)
		var bot: float = bt._bed_at(0, -92.0 - 16.0)
		var b2: float = bt._bed_at(0, -122.0)
		_look(bt, Vector3(39.0, b2 + 7.0, -122.0), Vector3(42.0, (top + bot) * 0.5 - 2.0, -92.0))
		await wait(2.0)
		await _bild("fall")
	# 2b. der Tuffwasserfall im Schattwald, 2c. der Gumpifall am See (nah)
	if want.call("tuff"):
		main.set_hour(13.0)
		_look(bt, bt.P(-184.0, -606.0, 2.0), bt.P(-203.0, -600.0, 6.0))
		await wait(2.0)
		await _bild("tuff")
	if want.call("gumpi"):
		main.set_hour(14.0)
		_look(bt, bt.P(190.0, -322.0, 2.0), bt.P(214.0, -330.0, 5.0))
		await wait(2.0)
		await _bild("gumpi")
	# 3. der Gumpisee vom Ufer, mit dem Wasserfall in der Ostwand
	if want.call("see"):
		main.set_hour(15.0)
		_look(bt, bt.P(-142.0, -332.0, 1.7), bt.P(60.0, -380.0, 10.0))
		await wait(2.0)
		await _bild("see")
	# 4. Himmel am Morgen / Abend: Blick seitlich an der Sonne vorbei, leicht nach oben; 5. Talblick mit Dunst
	for k in [["morgen", 6.1], ["abend", 21.05], ["dunst", 8.0]]:
		if not want.call(k[0]):
			continue
		main.set_hour(float(k[1]))
		main._update_sky()
		await wait(1.5)
		var eye: Vector3 = bt.P(60.0, 0.0, 6.0)
		var d := _sun_dir().rotated(Vector3.UP, deg_to_rad(18.0))
		if k[0] == "dunst":
			eye = bt.P(-255.0, 262.0, 4.0)                    # Felsnische: über das Tal Richtung See
			var to: Vector3 = bt.P(-60.0, -390.0, 0.0) - eye
			to.y = 0.0
			d = to.normalized()
			_look(bt, eye, eye + d * 100.0 + Vector3(0, -8.0, 0))
		else:
			var vl: Vector3 = (bt.tal.transform.basis.inverse() * d)
			_look(bt, eye, eye + vl * 100.0 + Vector3(0, 38.0, 0))
		await wait(2.0)
		await _bild(k[0])
	quit(0)
