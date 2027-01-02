extends SceneTree
## Kleine Objekte (Nr. haeuser-4): Bilder und Bildzeit in den echten Welten, alt und neu (dieselbe Szene, die kleinen Dinge aus- und eingeblendet).
##   cd simulator3d && xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/klein_bilder.gd" -- --no-update --no-inhalte
##       --aus <ordner/> --nur see,wiese [--jahr sommer,herbst,winter] [--lite] [--gross 1280x720] [--messen 6 --runden 6]
##       --auge x,y,z --ziel x,y,z --name probe      (eigener Blick; --park: in Park-Koordinaten, y über dem Boden)
## Name: [Szene, Standort, Auge, Ziel, Bildwinkel]; Auge und Ziel im Ferienpark und an kompakten Orten in Park-Koordinaten, y = über dem Boden. Auge null = Kamera von MoveEye
const FAELLE := {
	"park_see": ["ferienpark", "steg", Vector3(112, 1.7, -151.5), Vector3(127, 0.2, -161), 62.0],
	"park_strand": ["ferienpark", "steg", Vector3(50, 1.7, -152.0), Vector3(36, 0.0, -158), 62.0],
	"park_bungalow": ["ferienpark", "bungalow", Vector3(-45.0, 1.7, 5.2), Vector3(-50, 0.3, 10.5), 62.0],
	"park_wald": ["ferienpark", "bungalow", Vector3(13, 1.7, 121), Vector3(5, 0.0, 130), 62.0],
	"park_bei": ["ferienpark", "zelt", Vector3(0, 1.7, 0), Vector3(1, 0, 0), 62.0],
	"park_strauch": ["ferienpark", "zelt", Vector3(53.5, 1.7, 9.5), Vector3(59.0, 0.2, 14.0), 62.0],
	"park_zelt": ["ferienpark", "zelt", Vector3(-72.5, 1.7, -60.8), Vector3(-69.5, 0.3, -72), 62.0],
	"park_moveeye": ["ferienpark", "bungalow", null, null, 0.0],
	"park_moveeye_zelt": ["ferienpark", "zelt", null, null, 0.0],
	"park_moveeye_steg": ["ferienpark", "steg", null, null, 0.0],
	"camping_platz": ["camping", "", Vector3(8.2, 1.7, -5.6), Vector3(6.6, 0.1, -10.2), 62.0],
	"camping_weg": ["camping", "", Vector3(-3.0, 1.7, -15.0), Vector3(-12.0, 0.2, -20.5), 62.0],
	"camping_moveeye": ["camping", "", null, null, 0.0],
	"voll": ["camping_voll", "", Vector3(3.5, 1.7, -13.5), Vector3(11.0, 0.3, -19.0), 62.0],
	"stellplatz": ["stellplatz", "", Vector3(4.5, 1.7, -9.0), Vector3(11.0, 0.2, -16.0), 62.0],
	"seeufer": ["seeufer", "", Vector3(-11.0, 1.7, -12.0), Vector3(-19.0, 0.0, -19.0), 62.0],
	"seeufer_moveeye": ["seeufer", "", null, null, 0.0],
	"wald": ["wald", "", Vector3(3.0, 1.7, -8.5), Vector3(10.0, 0.1, -17.5), 62.0],
	"wald_moveeye": ["wald", "", null, null, 0.0],
	"pfadi": ["pfadilager", "bach", Vector3(30.0, 1.7, -14.0), Vector3(40.0, 0.0, -8.0), 62.0],
	"pfadi_rand": ["pfadilager", "feuer", Vector3(-14.0, 1.7, -24.0), Vector3(-20.0, 0.1, -32.0), 62.0],
	"bauernhof": ["bauernhof", "", Vector3(19.5, 1.7, -5.5), Vector3(13.5, 0.1, -15.5), 62.0],
	"bauernhof_moveeye": ["bauernhof", "", null, null, 0.0],
	"hofladen": ["hofladen", "hofladen", Vector3(7.5, 1.7, 12.5), Vector3(4.0, 0.4, 4.0), 62.0],
	"hof_stall": ["hofladen", "stall", Vector3(-1.5, 1.7, -3.5), Vector3(-9.0, 0.3, -11.0), 62.0],
	"dorf": ["bergdorf", "platz", Vector3(1.5, 1.7, 7.5), Vector3(8.0, 0.8, 14.5), 62.0],
	"dorf_wiese": ["bergdorf", "bruecke", Vector3(-9.0, 1.7, 21.5), Vector3(-18.0, 0.1, 14.0), 62.0],
	"dorf_moveeye": ["bergdorf", "platz", null, null, 0.0],
	"festival": ["festival", "food", Vector3(9.0, 1.7, 4.0), Vector3(0.0, 0.2, -6.5), 62.0],
	"festival_zelte": ["festival", "zeltstadt", Vector3(7.0, 1.7, 57.0), Vector3(-2.0, 0.2, 64.0), 62.0],
	"baustelle": ["baustelle", "", Vector3(1.0, 1.7, -6.5), Vector3(-5.5, 0.1, -15.0), 62.0],
	"baustelle_moveeye": ["baustelle", "", null, null, 0.0],
	"zuhause": ["zuhause", "", Vector3(-1.5, 1.7, -6.5), Vector3(-7.5, 0.5, -12.5), 62.0],
	"garten_beet": ["garten", "", Vector3(1.0, 1.7, -2.6), Vector3(7.0, 0.1, -7.2), 62.0],
	"garten_haus": ["garten", "", Vector3(-5.0, 1.7, -8.6), Vector3(-9.0, 0.7, -14.5), 62.0],
	"garten_zaun": ["garten", "", Vector3(13.5, 1.7, -19.5), Vector3(18.5, 0.3, -26), 62.0],
	"garten_baum": ["garten", "", Vector3(0.6, 1.7, -8.8), Vector3(4.2, 0.4, -12.4), 62.0],
	"garten_rasen": ["garten", "", Vector3(-3.5, 1.2, -10.0), Vector3(-1.0, 0.0, -13.0), 62.0],
	"garten_moveeye": ["garten", "", null, null, 0.0]}
const Netz = preload("res://scripts/klein_netz.gd")
var main
var vp: SubViewport
var cam: Camera3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _hat(k: String) -> bool:
	return k in OS.get_cmdline_user_args()


func _vek(k: String) -> Vector3:
	var t := _arg(k).split(",")
	return Vector3(float(t[0]), float(t[1]), float(t[2]))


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


func _mittel(b: Image) -> float:
	var s := 0.0
	var n := 0
	for y in range(0, b.get_height(), 8):
		for x in range(0, b.get_width(), 8):
			s += b.get_pixel(x, y).get_luminance()
			n += 1
	return s / n * 255.0


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.news_popup = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("lite" if _hat("--lite") else "normal")
	if not _hat("--lite"):
		main._set_quality(_arg("--qualitaet", "medium"))
	vp = SubViewport.new()
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var g := _arg("--gross", "1280x720").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	var namen := _arg("--nur").split(",")
	var faelle := {}
	for n in namen:
		faelle[n] = FAELLE[n] if FAELLE.has(n) else []
	if _arg("--auge") != "":
		faelle = {_arg("--name", "probe"): [_arg("--welt", "ferienpark"), _arg("--ort", "zelt"), _vek("--auge"), _vek("--ziel"), 62.0]}
	var da := ""
	for name_: String in faelle:
		var name := name_
		var f: Array = faelle[name]
		if da != "%s %s" % [f[0], f[1]]:
			da = "%s %s" % [f[0], f[1]]
			if f[0] == "ferienpark":
				main.fp_spot = f[1]
			elif f[1] != "":
				main.szene_spot = "%s=%s" % [f[0], f[1]]
			seed(5)
			var erst := _arg("--jahr", "sommer").get_slice(",", 0)           # vor dem Bau: das Bergtal baut sich sonst mitten im Bild neu
			main.jahreszeiten.set_mode(erst)
			main.bt_season = erst
			main.set_scene(f[0])
			await wait(2.0)
		for jahr: String in _arg("--jahr", "sommer").split(","):
			await _stellen(f, jahr)
			var k = main.scenes.root.get_node_or_null("kleines")
			if k == null:
				print("FEHLER keine kleinen Objekte in ", f[0])
				break
			var t1 := Time.get_ticks_usec()
			if str(k._jahreszeit()) != k.jahr:
				k.neu()
			k.focus_cam = cam
			k.jetzt()
			print("KLEIN %s: Felder %.1f ms (%d)" % [name, (Time.get_ticks_usec() - t1) / 1000.0, k.felder.size()])
			if _arg("--bei") != "":                                     # das nächste Ding dieser Art suchen und hingehen
				k.merk = []
				k.neu()
				k.jetzt()
				var best := INF
				for e: Array in k.merk:
					var o: Vector3 = (e[1] as Transform3D).origin
					if e[0] == _arg("--bei") and o.length() > 5.0 and o.length() < best:
						best = o.length()
						cam.look_at_from_position(o + Vector3(-o.x, 0, -o.z).normalized().rotated(Vector3.UP, 0.5) * 3.4 + Vector3(0, 1.6, 0), o + Vector3(0, 0.3, 0))
				print("KLEIN BEI %s: %.1f m vor MoveEye" % [_arg("--bei"), best])
				k.jetzt()
				name = "%s_%s" % [f[0], _arg("--bei")]
			if _hat("--teile"):
				await _teile(name, k)
				continue
			if int(_arg("--messen", "0")) > 0:
				await _messen(name, jahr, k)
				continue
			if _hat("--dreimal"):                                      # ändert sich das Bild auch ohne uns? alt, neu, alt
				for z: bool in [false, true, false]:
					_zeigen(k, z)
					print("KLEIN DREIMAL %s: %.2f" % ["neu" if z else "alt", _mittel((await _bild()).get_region(Rect2i(0, vp.size.y * 3 / 4, vp.size.x, vp.size.y / 4)))])
				continue
			await _bild()                                                # einmal vorweg: im Bergtal färbt sich der Boden erst mit dem ersten Bild
			for neu: bool in [false, true]:
				_zeigen(k, neu)
				var b := await _bild()
				b.save_png("%s%s%s%s_%s.png" % [_arg("--aus", "/tmp/"), name, "" if jahr == "sommer" else "_" + jahr, "_lite" if _hat("--lite") else "", "neu" if neu else "alt"])
				print("KLEIN %s %s %s: Helligkeit %.1f" % [name, jahr, "neu" if neu else "alt", _mittel(b)])
			print("KLEIN %s %s: %s" % [name, jahr, k.anzahl])
			if _hat("--wo"):                                          # Dreiecke je Art vor der Kamera
				var da_ := {}
				for l: Array in k.felder.values():
					for gg: MultiMeshInstance3D in l:
						var weit: float = gg.global_position.distance_to(cam.global_position)
						if weit < gg.visibility_range_begin or weit > gg.visibility_range_end or not cam.is_position_in_frustum(gg.global_position):
							continue
						var q: String = gg.get_meta("art")
						da_[q] = int(da_.get(q, 0)) + gg.multimesh.instance_count * Netz.dreiecke(gg.multimesh.mesh)
				print("KLEIN WO ", da_)
	quit()


func _zeigen(k, neu: bool) -> void:
	k.visible = neu
	for e: Array in k.orte.alte:
		(e[0] as MeshInstance3D).layers = 0 if neu else e[1]


func _stellen(f: Array, jahr: String) -> void:
	main.weather = "clear"
	main.wind = 6.0
	main.gusts = false
	main.jahreszeiten.set_mode(jahr)
	main.bt_season = jahr
	main.jahreszeiten.snow_mode = "on" if jahr == "winter" else "off"
	main.jahreszeiten.update()
	if jahr == "winter":
		main.ambient = -4.0
		main.wetter.snow_cm = 12.0
	main.set_hour(float(_arg("--stunde", "12.5")))
	main._sun_cache = [-1.0, Vector2.ZERO]
	for v in main.visitors.get_children():
		v.queue_free()
	main.white_light.visible = false
	cam.far = main.view_cam.far
	if f[2] == null:                                              # was MoveEye sieht
		var me: Camera3D = main.cam if main.get("cam") is Camera3D else main.vps[0].get_camera_3d()
		cam.global_transform = me.global_transform
		cam.fov = me.fov
		cam.cull_mask = 1                                         # ohne die Scheibe mit dem Nachtbild davor
	else:
		cam.fov = f[4]
		cam.cull_mask = main.view_cam.cull_mask
		cam.look_at_from_position(_ort(f[2]), _ort(f[3]))
	main.view_cam.global_transform = cam.global_transform
	main._update_sky()
	await wait(6.0 if jahr == "winter" else 1.5)
	main.view_cam.global_transform = cam.global_transform


func _ort(p: Vector3) -> Vector3:
	var fp = main.scenes.data.get("kompakt", main.scenes.data.get("ferienpark") if main.scene == "ferienpark" else null)      # sonst: MoveEye = Nullpunkt
	var w: Vector3 = fp.park.transform * Vector3(p.x, 0, p.z) if fp != null else p
	return Vector3(w.x, float(main.ground_y(w.x, w.z)) + p.y, w.z)


func _bild() -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var im: Image = null
	for i in range(4):
		await RenderingServer.frame_post_draw
		if i > 0:
			var b := vp.get_texture().get_image()
			if im == null or _mittel(b) > _mittel(im):
				im = b
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return im


func _teile(name: String, k) -> void:
	"""was kostet wie viel? Immer dieselbe Ansicht, je Fassung mehrmals, der Reihe nach"""
	var n := int(_arg("--messen", "4"))
	var einfach := StandardMaterial3D.new()
	einfach.vertex_color_use_as_albedo = true
	einfach.cull_mode = BaseMaterial3D.CULL_DISABLED
	var teile := []
	for l: Array in k.felder.values():
		teile.append_array(l)
	var mats := teile.map(func(g) -> Material: return g.material_override)
	var fest := ["moos", "kiste", "becher", "brett", "holzstapel", "steine", "rund", "kiesel", "treibholz", "randstein", "erde", "strunk", "stamm", "aeste", "zapfen", "topf", "kanne", "pilz"]
	var alle := {}
	paused = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for r in range(int(_arg("--runden", "4")) + 1):
		for was: String in ["alt", "neu", "einfaches Material", "ohne Schatten", "nur Festes", "ohne Schilf", "nur grob", "nur nah (12 m)"]:
			_zeigen(k, was != "alt")
			for i in range(teile.size()):
				var g: MultiMeshInstance3D = teile[i]
				var f: bool = str(g.get_meta("art")) in fest
				g.visible = not ((was == "nur Festes" and not f) or (was == "ohne Schilf" and g.get_meta("art") == "schilf") or (was == "nur grob" and g.visibility_range_begin == 0.0 and g.visibility_range_end < 16.0) or (was == "nur nah (12 m)" and g.global_position.distance_to(cam.global_position) > 12.0))
				g.material_override = einfach if was == "einfaches Material" else mats[i]
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if was == "ohne Schatten" else (GeometryInstance3D.SHADOW_CASTING_SETTING_ON if Netz.ARTEN[g.get_meta("art")][3] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
			for i in range(2):
				await RenderingServer.frame_post_draw
			var t0 := Time.get_ticks_usec()
			for i in range(n):
				await RenderingServer.frame_post_draw
			if r > 0:
				alle[was] = alle.get(was, []) + [(Time.get_ticks_usec() - t0) / 1000.0 / n]
	for was: String in alle:
		alle[was].sort()
		print("KLEIN TEIL MESSEN %s %s: %.1f ms (%.1f bis %.1f)" % [name, was, alle[was][alle[was].size() / 2], alle[was][0], alle[was][-1]])
	paused = false


func _messen(name: String, jahr: String, k) -> void:
	"""neu, alt, alt, neu …: die Welt steht still, gezeichnet wird nur diese Ansicht"""
	var n := int(_arg("--messen"))
	var alle := {true: [], false: []}
	var rufe := {}
	paused = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for r in range(int(_arg("--runden", "6")) + 1):
		for neu: bool in ([true, false] if r % 2 == 0 else [false, true]):
			_zeigen(k, neu)
			for i in range(2):
				await RenderingServer.frame_post_draw
			var t0 := Time.get_ticks_usec()
			for i in range(n):
				await RenderingServer.frame_post_draw
			if r > 0:
				alle[neu].append((Time.get_ticks_usec() - t0) / 1000.0 / n)
			var ri := vp.get_viewport_rid()
			rufe[neu] = [RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
					RenderingServer.viewport_get_render_info(ri, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)]
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	paused = false
	for a in alle:
		alle[a].sort()
	var mn: float = alle[true][alle[true].size() / 2]
	var ma: float = alle[false][alle[false].size() / 2]
	print("KLEIN MESSEN %s %s %s: neu %.1f alt %.1f ms (%+.1f %%), Streuung neu %.1f bis %.1f, alt %.1f bis %.1f, Aufrufe / Dreiecke neu %s alt %s" % [name, jahr,
			"leicht" if _hat("--lite") else "normal", mn, ma, (mn / ma - 1.0) * 100.0, alle[true][0], alle[true][-1], alle[false][0], alle[false][-1], rufe[true], rufe[false]])
