extends SceneTree
## Neue Fahrzeuge in den Welten (Nr. haeuser-3, Punkt 4): Bilder _alt / _neu und Bildzeit, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/auto_welt_bilder.gd" -- --no-update --no-tour --no-inhalte
##       --aus <prefix> --welt ferienpark [--monat 7] [--stunde 12.5] [--lite] [--fahrt] [--messen 5 --runden 4]
## Jede Fassung wird wirklich neu gebaut (MW_AUTOS=alt oder nicht), damit auch die Zahl der Netze stimmt. Der Blick geht auf die dichteste Gruppe
## von Wagen. --teile (mit --messen): was kostet wie viel, ohne neu zu bauen. --fahrt: dazu kommen Auto, Lieferwagen, Wohnmobil, Traktor, Töff und Mofa auf die Strasse. Hellstes von vier Bildern (Software-Grafik).

var main
var vp: SubViewport
var cam: Camera3D
var blick: Array = []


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


func wait(s: float) -> void:
	RenderingServer.render_loop_enabled = false            # beim Warten nichts zeichnen
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await wait(1.0)
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.news_popup = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("lite" if _hat("--lite") else "normal")
	if not _hat("--lite"):
		main._set_quality("medium")
	var monat := int(_arg("--monat", "7"))
	main.season = str(monat)
	if monat in [12, 1, 2]:
		main.jahreszeiten.set_mode("winter")
		main.jahreszeiten.snow_mode = "on"
		main.bt_season = "winter"
		main.ambient = -4.0
	vp = SubViewport.new()
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.size = Vector2i(960, 600)
	vp.world_3d = root.world_3d
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	var welt := _arg("--welt", "ferienpark")
	var n := int(_arg("--messen", "0"))
	if _hat("--teile"):
		await _teile(welt, n)
	elif n > 0:
		await _messen(welt, n)
	else:
		await _bauen(welt, true)                               # einmal vorweg: Wolken, Schnee und Schattierer sind dann für beide gleich weit
		for neu: bool in [true, false]:
			if await _bauen(welt, neu):
				(await _bild()).save_png("%s_%s.png" % [_arg("--aus", "/tmp/aw"), "neu" if neu else "alt"])
	quit()


func _bauen(welt: String, neu: bool) -> bool:
	OS.set_environment("MW_AUTOS", "" if neu else "alt")
	seed(5)
	main.set_scene(welt)
	await wait(3.0)
	if welt == "camping":                                      # der Platz hat kein eigenes Auto im Blick
		main.scenes.static_car(Vector3(7, 0, -17), 2.4, Color(0.6, 0.12, 0.1))
		main.scenes.static_car(Vector3(-4.0, 0, -18), 0.5, Color(0.2, 0.35, 0.6))
	for v in main.visitors.get_children():
		v.queue_free()
	main.weather = "clear"
	main.wind = 6.0
	main.gusts = false
	if int(_arg("--monat", "7")) in [12, 1, 2]:
		main.wetter.snow_cm = 25.0
	main.set_hour(float(_arg("--stunde", "12.5")))
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	if blick.is_empty():
		_blick_suchen()
	if blick.is_empty():
		print("AUTOWELT %s: keine Wagen" % welt)
		return false
	cam.far = main.view_cam.far
	cam.fov = 55.0
	cam.look_at_from_position(blick[0], blick[1])
	main.view_cam.global_transform = cam.global_transform
	if _hat("--fahrt"):
		_fahrt()
	await wait(4.0)
	if int(_arg("--monat", "7")) in [12, 1, 2]:
		for i in range(150):
			if main.schnee._da and main.schnee.dinge != null and main.schnee.dinge.fertig():
				break
			await wait(0.1)
	main.view_cam.global_transform = cam.global_transform
	for v in main.scene_parent.find_children("fahrzeuge_neu", "", true, false):
		v.stand(true)
	return true


func _blick_suchen() -> void:
	var orte := []
	var n := 0
	for v in main.scene_parent.find_children("fahrzeuge_neu", "", true, false):
		if v.is_queued_for_deletion():
			continue
		for e: Dictionary in v.wagen:
			orte.append([(e["node"] as Node3D).global_transform, e["form"]])
			n += 1
	var art := _arg("--art")
	var best := -1.0
	for o: Array in orte:
		if art != "" and not str(o[1]).contains(art):
			continue
		var p: Vector3 = o[0].origin
		var s := 0.0
		var mitte := Vector3.ZERO
		for q: Array in orte:
			var d: float = p.distance_to(q[0].origin)
			if d < 16.0:
				s += 1.0 - d / 20.0
				mitte += q[0].origin * (1.0 - d / 20.0)
		if s > best:
			best = s
			mitte = (mitte / s).lerp(p, 0.5)
			var vorn: Vector3 = -o[0].basis.z.normalized()
			var auge: Vector3 = p + vorn.rotated(Vector3.UP, 0.65) * float(_arg("--weit", "9"))
			auge.y = main.ground_y(auge.x, auge.z) + 2.0
			blick = [auge, mitte + Vector3(0, 0.9, 0)]
	print("AUTOWELT %s: %d Wagen, Blick %s" % [main.scene, n, blick])


func _fahrt() -> void:
	"""Wagen, die vor der Kamera vorbeifahren (die Farbe über den Startwert des Zufalls)"""
	var hin: Vector3 = (blick[1] - blick[0]) * Vector3(1, 0, 1)
	hin = hin.normalized()
	var quer := hin.cross(Vector3.UP)
	var i := 0
	for e in [["car", 3, 9.0, -5.0], ["van", 2, 13.5, 0.0], ["camper", 1, 19.0, -5.0], ["tractor", 1, 14.0, 7.5], ["moto", 2, 7.5, 1.8], ["moto", 9, 8.5, 5.0]]:
		for s in range(200):
			seed(s)
			var p: Vector3 = blick[0] * Vector3(1, 0, 1) + hin * float(e[2]) + quer * float(e[3])
			var v = main.spawn(e[0], p, p + quer * 60.0)
			var c: Color = load("res://scripts/auto_einbau.gd").lack(v.body_root)
			var gut: bool = {0: c.b > 0.5 and c.r < 0.2, 4: c.r > 0.7 and c.g < 0.2, 5: c.g > 0.5 and c.r > 0.8}.get(i, true)
			if gut:
				v.set_process(false)
				break
			v.free()
		i += 1
	main.scenes.rng.seed = 5


func _hell(im: Image) -> float:
	var s := 0.0
	for y in range(0, im.get_height(), 12):
		for x in range(0, im.get_width(), 12):
			s += im.get_pixel(x, y).get_luminance()
	return s


func _bild() -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var im: Image = null
	for i in range(7):
		await RenderingServer.frame_post_draw
		if i > 2:
			var b := vp.get_texture().get_image()
			if im == null or _hell(b) > _hell(im):
				im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var st := {}
	for v in main.scene_parent.find_children("fahrzeuge_neu", "", true, false):
		for e: Dictionary in v.wagen:
			st[e["stufe"]] = int(st.get(e["stufe"], 0)) + 1
	print("AUTOWELT Stufen im Bild: ", st, " Auge ", main.view_cam.global_position, " ", cam.global_position)
	return im


func _messen(welt: String, n: int) -> void:
	"""neu, alt, alt, neu …: je Runde frisch gebaut, die Welt steht still, gezeichnet wird nur diese Ansicht"""
	var alle := {true: [], false: []}
	var rufe := {}
	await _bauen(welt, true)                                   # einmal vorweg, zählt nicht
	var folge := [true, false, false, true, true, false, false, true]
	for r in range(int(_arg("--runden", "4"))):
		var neu: bool = folge[r % 8]
		if not await _bauen(welt, neu):
			return
		for v in main.visitors.get_children():
			if not _hat("--fahrt"):
				v.free()
		root.disable_3d = true
		paused = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in range(3):
			await RenderingServer.frame_post_draw
		for b in range(3):
			var t0 := Time.get_ticks_usec()
			for i in range(n):
				await RenderingServer.frame_post_draw
			alle[neu].append((Time.get_ticks_usec() - t0) / 1000.0 / n)
		var ri := vp.get_viewport_rid()
		rufe[neu] = [RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
				RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)]
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		paused = false
	for k in alle:
		alle[k].sort()
	var mn: float = (alle[true][(alle[true].size() - 1) / 2] + alle[true][alle[true].size() / 2]) / 2.0
	var ma: float = (alle[false][(alle[false].size() - 1) / 2] + alle[false][alle[false].size() / 2]) / 2.0
	print("AUTOWELT MESSEN %s %s %s: neu %.1f alt %.1f ms (Mitte %+.1f %%, ruhigster Block %+.1f %%), Streuung neu %.0f bis %.0f, alt %.0f bis %.0f, Aufrufe / Dreiecke neu %s alt %s" % [welt,
			"Winter" if int(_arg("--monat", "7")) in [12, 1, 2] else "Sommer", "leicht" if _hat("--lite") else "normal", mn, ma, (mn / ma - 1.0) * 100.0, (alle[true][0] / alle[false][0] - 1.0) * 100.0,
			alle[true][0], alle[true][-1], alle[false][0], alle[false][-1], rufe[true], rufe[false]])


func _teile(welt: String, n: int) -> void:
	"""Bildzeit, wenn ein Teil der neuen Wagen fehlt oder einfacher ist"""
	await _bauen(welt, true)
	for v in main.visitors.get_children():
		v.free()
	var alle := {}
	var wagen := []
	for v in main.scene_parent.find_children("fahrzeuge_neu", "", true, false):
		v.set_process(false)
		wagen.append_array(v.wagen)
	var Lager: GDScript = load("res://scripts/auto_lager.gd")
	root.disable_3d = true
	paused = true
	for r in range(int(_arg("--runden", "4"))):
		for was in ["neu", "ohne Wagen", "ohne Schatten", "ohne Scheiben", "alles leicht", "höchstens mittel"]:
			for e: Dictionary in wagen:
				var d: Dictionary = Lager.hole(e["form"], 0 if was == "alles leicht" else (mini(e["stufe"], 1) if was == "höchstens mittel" else int(e["stufe"])), true)
				(e["blech"] as MeshInstance3D).mesh = d["haupt"]
				(e["glas"] as MeshInstance3D).mesh = d.get("glas")
				(e["node"] as Node3D).visible = was != "ohne Wagen"
				(e["glas"] as Node3D).visible = was != "ohne Scheiben"
				(e["schatten"] as Node3D).visible = was != "ohne Schatten" and not _hat("--lite")
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(3):
				await RenderingServer.frame_post_draw
			var t0 := Time.get_ticks_usec()
			for i in range(n):
				await RenderingServer.frame_post_draw
			alle[was] = alle.get(was, []) + [snappedf((Time.get_ticks_usec() - t0) / 1000.0 / n, 0.1)]
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for was in alle:
		alle[was].sort()
		print("AUTOWELT MESSEN TEIL %s %s: %.1f ms %s" % [welt, was, alle[was][alle[was].size() / 2], alle[was]])
