extends SceneTree
## Vorher-/Nachher-Bilder «Grafik Wasser / Himmel / Ultra» (Bergtal, Sommer): gleiche Stellen, gleiche Zeiten, nur die 3D-Ansicht
## (Bedienung ausgeblendet). Unter Xvfb, Normal (OpenGL) oder Hoch / Ultra (Forward+, Vulkan – headless mit lavapipe). Das
## Werkzeug läuft auch gegen einen älteren Stand (--path dorthin): es fasst nur an, was es dort gibt.
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> [--rendering-method forward_plus] --path . \
##       -s "$PWD/../werkzeuge/gfx_himmel_bilder.gd" -- --no-update --no-tour --aus <ordner/prefix_> [--grafik lite|normal|hoch|ultra]
##       [--qualitaet nice] [--gross 800x450] [--nur bach,see,…] [--perf 4] [--natur-stufe 2] [--dunst-ab 1] [--ohne-kameras]
## Stellen: bach bach2 bach3 fall tuff gumpi see see2 see3 mittag wolkig morgen abend dunst regen nebel nacht kamera
## --perf S: je Stelle zusätzlich S Sekunden die Bildzeit messen und als «PERF <stelle> <ms pro Bild>» ausgeben.
## --natur-stufe N: Wasser / Himmel der Stufe N (2 = Hoch, 3 = Ultra) auch unter OpenGL ansehen (nur der Anteil von grafik_natur.gd).
## kamera: derselbe Blick auf den See wie eine Kamera von MoveEye (ohne Helfer-Ebene), zweimal im Abstand von 1,5 s:
##   «KAMERA diff <mittlere Abweichung 0 … 255>» – das Wasser muss dort still stehen.

var main
var out := "/tmp/gfx/"
var nur := []
var perf := 0.0
var args := []


func _arg(k: String, d := "") -> String:
	var i := args.find(k)
	return str(args[i + 1]) if i >= 0 and i + 1 < args.size() else d


func _initialize() -> void:
	args = Array(OS.get_cmdline_user_args())
	out = _arg("--aus", out)
	if _arg("--nur") != "":
		nur = Array(_arg("--nur").split(","))
	perf = float(_arg("--perf", "0"))
	var g := _arg("--gross", "1280x720")
	DisplayServer.window_set_size(Vector2i(int(g.get_slice("x", 0)), int(g.get_slice("x", 1))))
	if ResourceLoader.exists("res://scripts/grafik_natur.gd"):
		var N = load("res://scripts/grafik_natur.gd")
		if _arg("--natur-stufe") != "":
			N.test_stufe = int(_arg("--natur-stufe"))
		if _arg("--dunst-ab") != "":
			N.dunst_ab = int(_arg("--dunst-ab"))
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
	if perf > 0.0:
		var t0 := Time.get_ticks_usec()
		var n := 0
		while Time.get_ticks_usec() - t0 < int(perf * 1.0e6) or n < 3:
			await RenderingServer.frame_post_draw
			n += 1
		print("PERF %s %.1f ms (%d Bilder)" % [name, (Time.get_ticks_usec() - t0) / 1000.0 / n, n])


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


func _bach(bt, a: Vector2, b: Vector2, t: float, seite: float, h: float, vor: float) -> void:
	"""am Bach zwischen a und b (Anteil t), seite m daneben, h m über dem Boden, Blick vor m den Bach entlang (negativ = bachauf)"""
	var c := a.lerp(b, t)
	var dd := (b - a).normalized()
	var nn := Vector2(dd.y, -dd.x)
	var e2 := c + nn * seite
	_look(bt, bt.P(e2.x, e2.y, h), bt.P(c.x + dd.x * vor, c.y + dd.y * vor, 0.0))


func _wetter(w: String, h: float) -> void:
	main.weather = w
	main.set_hour(h)
	main._update_sky()


func _run() -> void:
	await wait(3.0)
	main.eco_idle = false
	main.news_popup = false
	if _arg("--qualitaet") != "":
		main._set_quality(_arg("--qualitaet"))                 # (llvmpipe: sonst «einfach»)
	main.jahreszeiten.set_mode("sommer")
	main.weather = "clear"
	main.wind = 8.0
	main.set_hour(10.0)
	main.set_scene("bergtal")
	await wait(6.0)
	if main.news != null and main.news.visible:
		main.news.visible = false
	var bt = main.scenes.data["bergtal"]
	if "--ohne-kameras" in args:
		for vp in main.find_children("*", "SubViewport", true, false):
			(vp as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	process_frame.connect(_hold)
	var want := func(k): return nur.is_empty() or k in nur
	var nat = main.get("natur")
	print("GRAFIK ", main.hoch.state_text() if main.hoch != null else "-", " / ", load("res://scripts/quality.gd").renderer(), " / quality ", main.quality,
			" / lite ", load("res://scripts/quality.gd").lite(), " / natur ", nat.info() if nat != null else "-")
	# 1. Bäche: Tschuggenbach auf der Alp (von der Seite, bachab), Moorbach (tief, bachab), oberer Tschuggenbach (bachauf)
	if want.call("bach"):
		_wetter("clear", 11.0)
		_bach(bt, Vector2(200, 220), Vector2(120, 110), 0.627, 3.5, 1.6, 9.0)
		await wait(2.0)
		await _bild("bach")
	if want.call("bach2"):
		_wetter("clear", 11.0)
		_bach(bt, Vector2(-470, -265), Vector2(-300, -300), 0.5, 2.2, 1.1, 8.0)
		await wait(2.0)
		await _bild("bach2")
	if want.call("bach3"):
		_wetter("clear", 11.0)
		_bach(bt, Vector2(330, 290), Vector2(200, 220), 0.5, 2.0, 1.3, -10.0)
		await wait(2.0)
		await _bild("bach3")
	# 2. der Wasserfall am Kopf der Schlucht (Tüfelsschlund), von unten in der Schlucht
	if want.call("fall"):
		_wetter("clear", 13.0)
		var top: float = bt._bed_at(0, -92.0 + 16.0)
		var bot: float = bt._bed_at(0, -92.0 - 16.0)
		var b2: float = bt._bed_at(0, -122.0)
		_look(bt, Vector3(39.0, b2 + 7.0, -122.0), Vector3(42.0, (top + bot) * 0.5 - 2.0, -92.0))
		await wait(2.0)
		await _bild("fall")
	# 2b. der Tuffwasserfall im Schattwald, 2c. der Gumpifall am See (nah)
	if want.call("tuff"):
		_wetter("clear", 13.0)
		_look(bt, bt.P(-188.0, -601.0, 2.0), bt.P(-203.0, -600.0, 6.0))
		await wait(2.0)
		await _bild("tuff")
	if want.call("gumpi"):
		_wetter("clear", 14.0)
		_look(bt, bt.P(190.0, -322.0, 2.0), bt.P(214.0, -330.0, 5.0))
		await wait(2.0)
		await _bild("gumpi")
	# 3. der Gumpisee: vom Ufer mit dem Wasserfall in der Ostwand; flach über das Wasser (Spiegelung); von oben (Tiefe, Ufer)
	if want.call("see"):
		_wetter("clear", 15.0)
		_look(bt, bt.P(-142.0, -332.0, 1.7), bt.P(60.0, -380.0, 10.0))
		await wait(2.0)
		await _bild("see")
	if want.call("see2"):
		_wetter("clear", 15.0)
		_look(bt, bt.P(-190.0, -392.0, 9.0), bt.P(70.0, -350.0, 12.0))
		await wait(2.0)
		await _bild("see2")
	if want.call("see3"):
		_wetter("clear", 10.0)
		_look(bt, bt.P(-215.0, -330.0, 38.0), bt.P(-60.0, -390.0, 0.0))
		await wait(2.0)
		await _bild("see3")
	# 4. Himmel: Mittag (Wolken), bewölkt, Morgen / Abend (seitlich an der Sonne vorbei); 5. Talblick mit Dunst; Wetter und Nacht
	for k in [["mittag", 12.5, "clear"], ["wolkig", 12.5, "cloudy"], ["morgen", 6.4, "clear"], ["abend", 20.9, "clear"], ["dunst", 8.0, "clear"],
			["regen", 14.0, "rain"], ["nebel", 9.0, "fog"], ["nacht", 23.5, "clear"]]:
		if not want.call(k[0]):
			continue
		_wetter(str(k[2]), float(k[1]))
		await wait(1.5)
		main._update_sky()
		var eye: Vector3 = bt.P(60.0, 0.0, 6.0)
		var d := _sun_dir().rotated(Vector3.UP, deg_to_rad(18.0))
		if k[0] in ["dunst", "regen", "nebel", "nacht"]:
			eye = bt.P(-255.0, 262.0, 4.0)                    # Felsnische: über das Tal Richtung See
			var to: Vector3 = bt.P(-60.0, -390.0, 0.0) - eye
			to.y = 0.0
			d = to.normalized()
			_look(bt, eye, eye + d * 100.0 + Vector3(0, -8.0 if k[0] != "nacht" else 12.0, 0))
		elif k[0] in ["mittag", "wolkig"]:
			eye = bt.P(-142.0, -332.0, 1.7)                   # vom Seeufer talauswärts, Blick nach oben
			var to2: Vector3 = bt.P(60.0, -380.0, 0.0) - eye
			to2.y = 0.0
			_look(bt, eye, eye + to2.normalized() * 100.0 + Vector3(0, 42.0, 0))
		else:
			var vl: Vector3 = (bt.tal.transform.basis.inverse() * d)
			_look(bt, eye, eye + vl * 100.0 + Vector3(0, 38.0, 0))
		await wait(2.5 if k[2] != "clear" else 2.0)
		await _bild(k[0])
	# 6. wie eine Kamera von MoveEye (sieht die Helfer-Ebene nicht): der See zweimal, das Wasser muss still stehen
	if want.call("kamera"):
		_wetter("clear", 15.0)
		_look(bt, bt.P(-142.0, -332.0, 1.7), bt.P(60.0, -380.0, 10.0))
		var vp := SubViewport.new()
		vp.size = Vector2i(640, 360)
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		main.add_child(vp)
		var cam := Camera3D.new()
		cam.cull_mask = 1
		cam.far = 2000.0
		vp.add_child(cam)
		cam.global_transform = _cam_t
		await wait(2.0)
		await RenderingServer.frame_post_draw
		var i1 := vp.get_texture().get_image()
		await wait(1.5)
		await RenderingServer.frame_post_draw
		var i2 := vp.get_texture().get_image()
		i1.save_png(out + "kamera.png")
		print("BILD ", out + "kamera.png")
		var sum := 0.0
		var cnt := 0
		for y in range(210, 360, 3):                         # unten: See und Ufer (oben ziehen die Wolken)
			for x in range(0, 640, 3):
				var a := i1.get_pixel(x, y)
				var b := i2.get_pixel(x, y)
				sum += absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b)
				cnt += 3
		print("KAMERA diff %.3f" % (sum / cnt * 255.0))
		vp.queue_free()
	quit(0)
