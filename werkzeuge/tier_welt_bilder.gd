extends SceneTree
## Tiere von haeuser-3 in den echten Welten: Bilder _alt / _neu (MW_HOFTIERE=alt) und Bildzeit, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/tier_welt_bilder.gd" -- --no-update --no-tour --no-inhalte
##       --aus <prefix_> [--nur hof,hofladen,herde,dorf,berg,liegt,nacht,winter,waerme] [--lite] [--messen N [--runden 4]] [--gross 960x540]
## hof = Bauernhof des Ferienparks (vom Hofladen aus geladen), hofladen = Weide des Hofladens, herde = Bergtal mit 10 Schafen und 4 Kühen, dorf = Bergdorf mit 4 Kühen und 2 Pferden,
## berg = Steinbock, Gämse, Luchs, Ziege der Aufgabe. Hellstes von vier Bildern (Software-Grafik).

const TierModell = preload("res://scripts/tier_modell.gd")
const ORTE := {"hof": "hofladen", "hofladen": "hofladen", "herde": "bergtal", "dorf": "bergdorf", "berg": "bergtal", "liegt": "bergtal", "nacht": "bergtal",
		"winter": "bergtal", "waerme": "bergtal"}
const HERDE := [["sheep", 10, 7.0, 15.0], ["cow", 4, 12.0, 22.0]]
var main
var vp: SubViewport
var cam: Camera3D
var _kopf := false


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _hat(k: String) -> bool:
	return k in OS.get_cmdline_user_args()


func _initialize() -> void:
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(320, 180))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _warte(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _hell(im: Image) -> float:
	var s := 0.0
	for y in range(0, im.get_height(), 4):
		for x in range(0, im.get_width(), 4):
			s += im.get_pixel(x, y).get_luminance()
	return s


func _bild() -> Image:
	if _kopf:                                                # Nacht: das Bild der Kopf-Kamera von MoveEye mit Infrarot-Licht
		var v: SubViewport = main.vps[0]
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in range(5):
			await RenderingServer.frame_post_draw
		var b := v.get_texture().get_image()
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
		b.convert(Image.FORMAT_RGB8)
		return b
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await RenderingServer.frame_post_draw
	var im: Image = null
	var hell := -1.0
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b := vp.get_texture().get_image()
		var h := _hell(b)
		if h > hell:
			hell = h
			im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return im


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await _warte(1.0)
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.news_popup = false
	main.auto_visitors = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("lite" if _hat("--lite") else "normal")
	if not _hat("--lite"):
		main._set_quality("medium")
	vp = SubViewport.new()
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var g := _arg("--gross", "960x540").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	vp.world_3d = root.world_3d
	root.add_child(vp)
	cam = Camera3D.new()
	vp.add_child(cam)
	cam.current = true
	cam.fov = 55.0
	var szene := ""
	for o: String in ORTE:
		if _arg("--nur") != "" and not o in _arg("--nur").split(","):
			continue
		main.season = "1" if o == "winter" else "7"
		if o == "winter":
			main.jahreszeiten.set_mode("winter")
			main.jahreszeiten.snow_mode = "on"
			main.bt_season = "winter"
			main.ambient = -4.0
		if szene != ORTE[o] or o == "winter":
			main.set_scene(ORTE[o])
			szene = ORTE[o]
			await _warte(4.0)
		await _ort(o)
	quit()


func _weg() -> void:
	for v in main.visitors.get_children():
		v.free()


func _setzen(k: String, p: Vector3, blick: float, idle := ""):
	p.y = main.ground_y(p.x, p.z)
	var v = main.spawn(k, p, p + Vector3(sin(blick), 0, cos(blick)) * 20.0)
	v.puppet = true
	v.global_position = p
	v.heading = blick + PI
	v.rotation.y = v.heading
	v.cur_speed = 0.0
	if idle != "":
		v.idle_kind = idle
		v.idle_until = v.now_s() + 1.0e5
	return v


func _ort(o: String) -> void:
	_weg()
	seed(12)
	_kopf = o == "nacht"
	main.mw["lights"]["ir"] = _kopf
	main.weather = "clear"
	main.set_hour(23.5 if o == "nacht" else 12.5)
	if o == "winter":
		main.wetter.snow_cm = 25.0
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	var auge := Vector3.ZERO
	var ziel := Vector3.ZERO
	var hin: Vector3 = main.pos_of(0.0, 10.0).normalized()
	var quer := Vector3(-hin.z, 0, hin.x)
	var tiere := []
	if o in ["hof", "hofladen"]:
		var st: Array = main.find_children("tier_stehend", "", true, false).map(func(n): return n.get_parent())
		var kern: Node3D = null                              # hof: um eine Ziege, hofladen: um die Kuh, die MoveEye am nächsten ist
		for n: Node3D in st:
			if (o == "hof" and n.get_node("tier_stehend").art == "goat") or (o == "hofladen" and (kern == null or n.global_position.length() < kern.global_position.length())):
				kern = n
		if kern != null:
			st = st.filter(func(n): return n.global_position.distance_to(kern.global_position) < 15.0)
		if st.is_empty():
			print("TIERWELT ", o, ": keine stehenden Modelle")
			auge = hin * -4.0 + Vector3(0, 2, 0)
			ziel = hin * 20.0
		for n: Node3D in st:
			ziel += n.global_position / st.size()
		if not st.is_empty():
			var weit := 0.0
			for n: Node3D in st:
				weit = maxf(weit, n.global_position.distance_to(ziel))
			auge = ziel + (Vector3(-ziel.x, 0, -ziel.z).normalized()) * (weit + 3.0) + Vector3(0, 2.0, 0)
			print("TIERWELT ", o, ": ", st.size(), " stehende Modelle, Abstand von MoveEye %.0f m" % Vector2(ziel.x, ziel.z).length())
	else:
		var liste := []
		match o:
			"herde", "winter", "waerme":
				liste = HERDE
			"dorf":
				liste = [["cow", 4, 9.0, 18.0], ["horse", 2, 8.0, 14.0]]
			"berg", "nacht":
				liste = [["ibex", 1, 7.0, 7.0], ["chamois", 1, 7.5, 7.5], ["lynx", 1, 6.0, 6.0], ["sheep", 1, 6.5, 6.5]]
			"liegt":
				liste = [["cow", 1, 9.0, 9.0], ["ibex", 1, 7.5, 7.5], ["sheep", 2, 7.0, 9.0], ["chamois", 1, 7.0, 7.0]]
		var n := 0
		var ges := 0
		for e in liste:
			ges += int(e[1])
		for e in liste:
			for i in range(int(e[1])):
				var d := randf_range(e[2], e[3])
				var s := (float(n) / maxf(1.0, ges - 1) - 0.5) * 1.5 if o in ["berg", "nacht", "liegt"] else randf_range(-0.42, 0.42)
				var p: Vector3 = (hin + quer * s * 0.9).normalized() * d
				var idle: String = "lie" if o == "liegt" else ["graze", "", "graze", "look"][n % 4]
				var v = _setzen(e[0], p, atan2(-p.x, -p.z) + [0.9, -1.1, 1.4, -0.5][n % 4], idle)
				tiere.append(v)
				if e[0] == "sheep" and o in ["berg", "nacht"]:
					TierModell.als(v, "goat")
				n += 1
		auge = Vector3(0, 1.7, 0)
		auge.y += main.ground_y(0.0, 0.0)
		ziel = hin * (9.0 if o in ["berg", "nacht", "liegt"] else 13.0)
		ziel.y = main.ground_y(ziel.x, ziel.z) + 0.6
	if o in ["hof", "hofladen"]:
		auge.y = maxf(auge.y, main.ground_y(auge.x, auge.z) + 2.4)
		ziel.y += 0.7
	cam.far = main.view_cam.far
	cam.look_at_from_position(auge, ziel)
	main.view_cam.global_transform = cam.global_transform
	if int(_arg("--messen", "0")) > 0:
		await _messen(o, int(_arg("--messen")))
		return
	for neu: bool in [true, false]:
		OS.set_environment("MW_HOFTIERE", "" if neu else "alt")
		await _warte(3.0 if neu else 1.5)
		cam.cull_mask = 2 if o == "waerme" else main.view_cam.cull_mask
		(await _bild()).save_png("%s%s%s_%s.png" % [_arg("--aus", "/tmp/tw_"), o, "_leicht" if _hat("--lite") else "", "neu" if neu else "alt"])
	OS.set_environment("MW_HOFTIERE", "")
	print("BILD ", o)


func _messen(o: String, n: int) -> void:
	"""die Welt steht still: alt und neu im Wechsel; dazu die Rechenzeit der Bewegung je Bild"""
	var alle := {true: [], false: []}
	var rufe := {}
	await _warte(3.0)
	for r in range(int(_arg("--runden", "4"))):
		for neu: bool in ([true, false] if r % 2 == 0 else [false, true]):
			OS.set_environment("MW_HOFTIERE", "" if neu else "alt")
			await _warte(1.5)
			paused = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(3):
				await RenderingServer.frame_post_draw
			for b in range(2):
				var t0 := Time.get_ticks_usec()
				for i in range(n):
					await RenderingServer.frame_post_draw
				alle[neu].append((Time.get_ticks_usec() - t0) / 1000.0 / n)
			var ri := vp.get_viewport_rid()
			rufe[neu] = [RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
					RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)]
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			paused = false
	OS.set_environment("MW_HOFTIERE", "")
	await _warte(0.5)
	var kn: Array = main.find_children("tier_modell", "", true, false) + main.find_children("tier_stehend", "", true, false)
	var t1 := Time.get_ticks_usec()
	for i in range(60):
		for k in kn:
			k._process(0.033)
	var ms := (Time.get_ticks_usec() - t1) / 1000.0 / 60.0
	for k in alle:
		alle[k].sort()
	var mi := func(a: Array) -> float: return (a[(a.size() - 1) / 2] + a[a.size() / 2]) / 2.0
	var mn: float = mi.call(alle[true])
	var ma: float = mi.call(alle[false])
	print("TIERWELT MESSEN %s %s: neu %.1f alt %.1f ms (Mitte %+.1f %%, ruhigster Block %+.1f %%), Streuung neu %.0f bis %.0f, alt %.0f bis %.0f, Aufrufe / Dreiecke neu %s alt %s, Bewegung %d Tiere %.2f ms je Bild" % [
			o, "leicht" if _hat("--lite") else "normal", mn, ma, (mn / ma - 1.0) * 100.0, (alle[true][0] / alle[false][0] - 1.0) * 100.0,
			alle[true][0], alle[true][-1], alle[false][0], alle[false][-1], rufe[true], rufe[false], kn.size(), ms])
