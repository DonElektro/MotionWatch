extends SceneTree
## Test «Flüssigeres Bild für MoveEye» (Nr. sim-75, Punkt 12): /view.jpg?fps= bestimmt, wie oft das Bild für MoveEye gezeichnet wird, /info nennt
## die Grenze (view.fps), verkleinert und gepackt wird neben dem Hauptfaden (main_kamera.gd _pack_run).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/view_fps_test.gd" -- --no-update --no-tour
## Ende: «View-Fps-Test OK» oder «SCRIPT ERROR: View-Fps-Test: …» (Exit-Code 0 / 1).

const Quality := preload("res://scripts/quality.gd")
var main
var kam
var errs := []


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_lauf.call_deferred()


func ok(name: String, gut: bool, info = "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if gut else "  (%s)" % str(info)))
	if not gut:
		errs.append(name)


func warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _gezeichnet(schritte: float, fps: float) -> int:
	"""pictures begun in 10 s when the window draws schritte times per second (counted, not measured: this machine may be slow)"""
	var letzte := 0.0
	var n := 0
	for i in range(1, int(schritte * 10.0) + 1):
		var t := i / schritte
		if t - letzte >= 1.0 / fps:
			letzte = kam.naechster_takt(letzte, t, 1.0 / fps)
			n += 1
	return n


func _probebild(w: int, h: int) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in range(0, h, 8):
		for x in range(0, w, 8):
			img.fill_rect(Rect2i(x, y, 8, 8), Color(float(x) / w, float(y) / h, 0.5 + 0.5 * sin(x * 0.05)))
	return img


func _lauf() -> void:
	await warte(3.0)
	Quality.set_lite(false)
	kam = main._mod("kamera")
	ok("/info nennt 25 Bilder pro Sekunde", int(main.info()["view"].get("fps", 0)) == 25, main.info()["view"])
	Quality.set_lite(true)
	ok("Lite nennt weniger", int(main.info()["view"].get("fps", 0)) == int(Quality.VIEW_FPS), main.info()["view"])
	main.view_request({"fps": "25"})
	ok("Lite zeichnet nie mehr als seine Grenze", kam.view_fps_now() <= Quality.VIEW_FPS, kam.view_fps_now())
	Quality.set_lite(false)
	main.view_request({"fps": "900"})
	ok("mehr als 25 gibt es nicht", kam.view_fps_now() == 25.0, kam.view_fps_now())
	main.view_request({"fps": "10"})
	ok("zwei Seiten zugleich: die schnellere zählt", kam.view_fps_now() == 25.0, kam.view_fps_now())
	kam._fps_t = main.now() - 1.5
	main.view_request({"fps": "10"})
	ok("die schnellere fragt nicht mehr: 10", kam.view_fps_now() == 10.0, kam.view_fps_now())
	kam._fps_t = -100.0
	kam._fps_want = 0.0
	main.view_request({"w": "960", "fps": "abc"})
	ok("ohne fps= bleibt es wie bisher", kam.view_fps_now() == main.view_fps, [kam.view_fps_now(), main.view_fps])
	for e in [[60.0, 25.0, 250], [60.0, 10.0, 100], [60.0, 6.0, 60], [144.0, 25.0, 250], [30.0, 25.0, 250], [20.0, 25.0, 200]]:
		var n := _gezeichnet(e[0], e[1])
		ok("Fenster %d pro Sekunde, gefragt %d: %d Bilder in 10 s" % [int(e[0]), int(e[1]), int(e[2])], absi(n - int(e[2])) <= 2, n)
	kam._fps_t = -100.0                                    # der echte Weg fragt den Takt ab: ein Bild wird begonnen, solange gefragt wird
	main._view_t = -100.0
	main.view_want_t = main.now()
	main.view_request({"fps": "25"})
	main._view_capture()
	ok("ein Bild ist begonnen", main.now() - main._view_t < 1.0, main._view_t)
	main.view_request({"fmt": "webp", "fps": "25"})
	ok("viele Bilder: JPEG statt WebP", not kam.als_webp())
	kam._fps_t = -100.0
	main.view_request({"fmt": "webp", "fps": "10"})
	ok("bis 10 Bilder: WebP wie bisher", kam.als_webp())
	# packen: gleiches Ergebnis wie früher im Hauptfaden
	for webp in [false, true]:
		var bild := _probebild(1600, 900)
		var soll := bild.duplicate() as Image
		soll.resize(800, 450, Image.INTERPOLATE_BILINEAR)
		var erwartet := soll.save_webp_to_buffer(true, 0.7) if webp else soll.save_jpg_to_buffer(0.7)
		var no: int = main.view_no
		main.view_want_t = -100.0
		kam._pack = {"img": bild, "w": 800, "q": 0.7, "webp": webp}
		kam._pack_id = WorkerThreadPool.add_task(kam._pack_run.bind(kam._pack), false, "test")
		var bis := Time.get_ticks_msec() + 10000
		while kam._pack_id >= 0 and Time.get_ticks_msec() < bis:
			await process_frame
		ok("%s: neben dem Hauptfaden gepackt, gleiches Bild" % ("WebP" if webp else "JPEG"), main.view_no == no + 1 and main.view_jpg == erwartet and main.view_mime == ("image/webp" if webp else "image/jpeg"),
				[main.view_no - no, main.view_jpg.size(), erwartet.size(), main.view_mime])
	if errs.is_empty():
		print("View-Fps-Test OK")
	else:
		push_error("View-Fps-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
