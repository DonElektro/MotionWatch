extends SceneTree
## Bäume statt Kugeln (park_baeume.gd): Bilder, Bildzeit, Helligkeit und Umrisse, unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/park_baeume_bilder.gd" -- --no-update --no-tour --no-inhalte
##       --aus <prefix_> [--nur bergdorf,…] [--monat 7] [--lite] [--grafik medium|nice] [--gross 960x540]
## Je Welt zwei Ansichten: vom Standort von MoveEye zu den meisten Bäumen und von schräg oben. _alt = MW_PARKBAEUME=alt (der Knoten schaltet
## ohne Neubau um). Hellstes von vier Bildern (Software-Grafik).
## --messen N: Bildzeit mit / ohne, N Bilder je Block, --runden N (4). --hell: Mittelwerte alt / neu. --probe: jede Baumart allein,
## alt / nah / fern, mit Breite, Höhe, Unterkante der Krone. --waerme: dazu das Wärmebild (Ebene 2).
## --auge x,h,z --ziel x,h,z: eigene Ansicht «eigen» (Höhe über Boden), Name mit --name, --park: in den Koordinaten des Ferienparks
## --vier (mit --messen, --monat 1): Bäume alt / neu und Schnee alt / neu, alle vier im Wechsel: addieren sich die Kosten?

const Bib = preload("res://scripts/bib_objekte.gd")
const WELTEN := ["ferienpark", "bergdorf", "hofladen", "pfadilager", "festival"]
var main
var vp: SubViewport
var cam: Camera3D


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
	RenderingServer.render_loop_enabled = false
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _hell(im: Image) -> float:
	var s := 0.0
	var n := 0
	for y in range(0, im.get_height(), 3):
		for x in range(0, im.get_width(), 3):
			s += im.get_pixel(x, y).get_luminance()
			n += 1
	return s / n * 255.0


func _bild(n := 3, wahl := 4) -> Image:
	for l in root.find_children("*", "SpotLight3D", true, false):      # Scheinwerfer mit Stärke 0: Fehler der Software-Grafik (haeuser-1)
		if (l as SpotLight3D).light_energy <= 0.0:
			(l as SpotLight3D).visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(n):
		await RenderingServer.frame_post_draw
	var im: Image = null
	var hell := -1.0
	for i in range(wahl):
		await RenderingServer.frame_post_draw
		var b: Image = vp.get_texture().get_image()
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
		main._set_quality(_arg("--grafik", "medium"))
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
	var g := _arg("--gross", "960x540").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	if _hat("--probe") or _hat("--farben"):
		vp.own_world_3d = true
	else:
		vp.world_3d = root.world_3d
	root.add_child(vp)
	cam = Camera3D.new()
	cam.cull_mask = main.view_cam.cull_mask
	vp.add_child(cam)
	cam.current = true
	if _hat("--farben"):
		await _farben()
	elif _hat("--probe"):
		await _probe()
	else:
		for w in WELTEN:
			if _arg("--nur") == "" or w in _arg("--nur").split(","):
				await _welt(w)
	quit()


func _knoten() -> Array:
	return main.scene_parent.find_children("park_baeume", "", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())


func _orte() -> Array:
	var out := []
	for k in _knoten():
		for art in k.baeume:
			for xf: Transform3D in k.baeume[art]:
				out.append((k as Node3D).global_transform * xf.origin)
	return out


func _welt(w: String) -> void:
	OS.set_environment("MW_PARKBAEUME", "")
	var t0 := Time.get_ticks_msec()
	main.set_scene(w)
	var bau := Time.get_ticks_msec() - t0
	await wait(4.0)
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
	var orte := _orte()
	var zahl := {}
	for k in _knoten():
		for art in k.baeume:
			zahl[art] = zahl.get(art, 0) + k.baeume[art].size()
	print("PARKBAEUME %s: gebaut in %d ms, %s, Stufe %s" % [w, bau, zahl, _knoten().map(func(k): return k.stufe)])
	if orte.is_empty():
		return
	var best := 0.0                                   # dorthin, wo zwischen 12 und 90 m die meisten Bäume stehen
	var hoechst := -1.0
	for i in range(36):
		var r := Vector2.from_angle(TAU * i / 36.0)
		var s := 0.0
		for o: Vector3 in orte:
			var d := Vector2(o.x, o.z)
			if d.length() > 12.0 and d.length() < 120.0 and absf(d.normalized().angle_to(r)) < 0.45:
				s += 30.0 / d.length()
		if s > hoechst:
			hoechst = s
			best = TAU * i / 36.0
	var hin := Vector3(cos(best), 0.0, sin(best))
	var sicht := {"nah": [hin * 3.0 + Vector3(0, 2.2, 0), hin * 30.0 + Vector3(0, 2.8, 0)], "weit": [hin * -20.0 + Vector3(0, 16.0, 0), hin * 40.0]}
	if _arg("--auge") != "":
		var a := _arg("--auge").split_floats(",")
		var z := _arg("--ziel").split_floats(",")
		var pa := Vector3(a[0], 0.0, a[2])
		var pz := Vector3(z[0], 0.0, z[2])
		if _hat("--park"):
			for o in main.scenes.data.values():
				if o is Object and o.has_method("H") and o.get("park") != null:
					pa = o.park.transform * o.P(a[0], a[2])
					pz = o.park.transform * o.P(z[0], z[2])
		sicht = {_arg("--name", "eigen"): [Vector3(pa.x, a[1], pa.z), Vector3(pz.x, z[1], pz.z)]}
	for s in sicht:
		if _arg("--sicht") != "" and s != _arg("--sicht"):
			continue
		var auge: Vector3 = sicht[s][0]
		var ziel: Vector3 = sicht[s][1]
		auge.y += main.ground_y(auge.x, auge.z)
		ziel.y += main.ground_y(ziel.x, ziel.z)
		cam.far = main.view_cam.far
		cam.fov = 60.0
		cam.look_at_from_position(auge, ziel)
		main.view_cam.global_transform = cam.global_transform
		await wait(4.0)
		if _hat("--teile"):
			await _teile(w + " " + s, int(_arg("--messen", "5")))
			continue
		if _hat("--vier"):
			await _vier(w + " " + s, int(_arg("--messen", "5")))
			continue
		if int(_arg("--messen", "0")) > 0:
			await _messen(w + " " + s, int(_arg("--messen")))
			continue
		var mittel := {}
		for neu: bool in [true, false]:
			OS.set_environment("MW_PARKBAEUME", "" if neu else "alt")
			await wait(1.0)
			for lage in (["", "waerme"] if _hat("--waerme") else [""]):
				cam.cull_mask = 2 if lage == "waerme" else main.view_cam.cull_mask
				var im := await _bild()
				mittel[[neu, lage]] = _hell(im)
				im.save_png("%s%s_%s%s_%s.png" % [_arg("--aus", "/tmp/pb_"), w, s, "_" + lage if lage != "" else "", "neu" if neu else "alt"])
			cam.cull_mask = main.view_cam.cull_mask
		OS.set_environment("MW_PARKBAEUME", "")
		print("PARKBAEUME HELL %s %s: %s" % [w, s, mittel])


func _messen(name: String, n: int) -> void:
	"""die Welt steht still, gezeichnet wird nur die eine Ansicht: mit und ohne im Wechsel, so ist jede Runde gleich"""
	var alle := {true: [], false: []}
	var rufe := {}
	for r in range(int(_arg("--runden", "4"))):
		for neu: bool in ([true, false] if r % 2 == 0 else [false, true]):
			OS.set_environment("MW_PARKBAEUME", "" if neu else "alt")
			await wait(1.5)
			for v in main.visitors.get_children():
				v.free()
			root.disable_3d = true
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
	OS.set_environment("MW_PARKBAEUME", "")
	for k in alle:
		alle[k].sort()
	var mn: float = alle[true][alle[true].size() / 2]
	var ma: float = alle[false][alle[false].size() / 2]
	print("PARKBAEUME MESSEN %s %s: neu %.1f alt %.1f ms (Mitte %+.1f %%, ruhigster Block %+.1f %%), Streuung neu %.0f bis %.0f, alt %.0f bis %.0f, Aufrufe / Dreiecke neu %s alt %s" % [
			name, "leicht" if _hat("--lite") else _arg("--grafik", "medium"), mn, ma, (mn / ma - 1.0) * 100.0, (alle[true][0] / alle[false][0] - 1.0) * 100.0,
			alle[true][0], alle[true][-1], alle[false][0], alle[false][-1], rufe[true], rufe[false]])


func _schnee_da() -> void:
	for i in range(150):
		if main.schnee._da and main.schnee.dinge.fertig():
			return
		await wait(0.1)
	print("PARKBAEUME Schnee nicht fertig: ", main.schnee.info())


func _vier(name: String, n: int) -> void:
	"""Bäume und Schnee, je alt / neu: vier Fälle im Wechsel, Median aller Blöcke"""
	var faelle := [[false, false], [true, false], [false, true], [true, true]]       # [Bäume neu, Schnee neu]
	var alle := [[], [], [], []]
	for r in range(int(_arg("--runden", "4"))):
		for j in range(4):
			var f: int = (j + r) % 4 if r % 2 == 0 else 3 - (j + r) % 4
			OS.set_environment("MW_PARKBAEUME", "" if faelle[f][0] else "alt")
			OS.set_environment("MW_SCHNEE", "" if faelle[f][1] else "alt")
			await wait(2.5)
			if faelle[f][1]:
				await _schnee_da()
			for v in main.visitors.get_children():
				v.free()
			root.disable_3d = true
			paused = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(3):
				await RenderingServer.frame_post_draw
			for b in range(2):
				var t0 := Time.get_ticks_usec()
				for i in range(n):
					await RenderingServer.frame_post_draw
				alle[f].append((Time.get_ticks_usec() - t0) / 1000.0 / n)
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			paused = false
	OS.set_environment("MW_PARKBAEUME", "")
	OS.set_environment("MW_SCHNEE", "")
	var m := []
	for a: Array in alle:
		a.sort()
		m.append((a[(a.size() - 1) / 2] + a[a.size() / 2]) / 2.0)
	print("PARKBAEUME VIER %s %s: beides alt %.0f (%.0f bis %.0f) · nur Bäume %.0f (%.0f bis %.0f) %+.1f %% · nur Schnee %.0f (%.0f bis %.0f) %+.1f %% · beides neu %.0f (%.0f bis %.0f) %+.1f %% · Bäume bei Schnee %+.1f %%" % [
			name, "leicht" if _hat("--lite") else "normal", m[0], alle[0][0], alle[0][-1], m[1], alle[1][0], alle[1][-1], (m[1] / m[0] - 1.0) * 100.0,
			m[2], alle[2][0], alle[2][-1], (m[2] / m[0] - 1.0) * 100.0, m[3], alle[3][0], alle[3][-1], (m[3] / m[0] - 1.0) * 100.0, (m[3] / m[2] - 1.0) * 100.0])


func _teile(name: String, n: int) -> void:
	"""--teile: was kostet wie viel? Bildzeit, wenn ein Teil der neuen Bäume fehlt"""
	var alle := {}
	for r in range(int(_arg("--runden", "3"))):
		for was in (Array(_arg("--welche").split(",")) if _arg("--welche") != "" else ["alt", "neu", "ohne baum_karten", "ohne rinde", "ohne baum_fern", "ohne Schatten"]):
			OS.set_environment("MW_PARKBAEUME", "alt" if was == "alt" else "")
			await wait(1.0)
			for v in main.visitors.get_children():
				v.free()
			root.disable_3d = true
			paused = true
			var aus := []
			for k in _knoten():
				for g in k._schoene:
					if was == "ohne " + str(g.get_meta("flora_teil", "")):
						aus.append(g)
				if was == "ohne Schatten":
					aus.append_array(k._alte.map(func(e): return e[0]).filter(func(g): return g.visible))
			for g in aus:
				g.visible = false
			for k in _knoten():                              # Versuche: fern zuletzt gezeichnet, nur ein Bild ohne Licht aus dem Bild, nah 20 m
				for m: ShaderMaterial in k.groups[0][1]:
					var fern: bool = m.shader.resource_path.ends_with("baum_fern.gdshader")
					m.render_priority = 1 if was == "zuletzt" and fern else 0
					m.set_shader_parameter("near_d", 20.0 if was == "nah 20" else k.NAH.get(k.stufe, 0.0))
					if fern:
						m.set_shader_parameter("einfach", 1.0 if was == "einfach" else 0.0)
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			for i in range(3):
				await RenderingServer.frame_post_draw
			var t0 := Time.get_ticks_usec()
			for i in range(n):
				await RenderingServer.frame_post_draw
			alle[was] = alle.get(was, []) + [snappedf((Time.get_ticks_usec() - t0) / 1000.0 / n, 0.1)]
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			for g in aus:
				g.visible = true
			paused = false
	for was in alle:
		alle[was].sort()
		print("PARKBAEUME TEIL %s %s: %.1f ms %s" % [name, was, alle[was][alle[was].size() / 2], alle[was]])


func _mittel(im: Image) -> Vector3:
	"""mittlere Farbe (linear) der Krone vor einfarbigem Grund: alles über der Unterkante, ohne den Stamm"""
	var g := im.get_pixel(0, 0)
	var s := Vector3.ZERO
	var n := 0
	for y in range(im.get_height()):
		for x in range(im.get_width()):
			var c := im.get_pixel(x, y)
			if absf(c.r - g.r) + absf(c.g - g.g) + absf(c.b - g.b) > 0.35 and (im.get_height() - y) * 12.0 / im.get_height() - 0.5 > _ab:
				var l := c.srgb_to_linear()
				s += Vector3(l.r, l.g, l.b)
				n += 1
	return s / maxf(1.0, n)


var _ab := 2.6


func _farben() -> void:
	"""--farben: im Licht des Ferienparks um 12.30 Uhr je Art nah und fern dieselbe mittlere Farbe suchen (park_baeume.gd FARBE_NAH)"""
	main.set_scene("ferienpark")
	await wait(3.0)
	main.weather = "clear"
	main.set_hour(12.5)
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	await wait(1.0)
	var env := WorldEnvironment.new()
	env.environment = main.env.duplicate()
	print("PARKBAEUME Umgebung: Licht ", env.environment.ambient_light_source, ", Spiegel ", env.environment.reflected_light_source)
	if env.environment.ambient_light_source == Environment.AMBIENT_SOURCE_BG:
		env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	if env.environment.reflected_light_source == Environment.REFLECTION_SOURCE_BG:
		env.environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(1, 0, 1)
	env.environment.fog_enabled = false
	env.environment.glow_enabled = false
	vp.add_child(env)
	var li: DirectionalLight3D = (main.sun as DirectionalLight3D).duplicate()
	vp.add_child(li)
	li.global_transform = main.sun.global_transform
	vp.size = Vector2i(200, 200)
	vp.msaa_3d = Viewport.MSAA_DISABLED                    # sonst mischt sich der Grund in die Ränder der Blätter
	paused = true
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 12.0
	cam.cull_mask = 1
	for e in [["conifer", "tanne", 1.4], ["tree", "buche", 2.6], ["tree", "ahorn", 2.6], ["tree", "esche", 2.6], ["orchard_tree", "obst", 1.6]]:
		_ab = e[2]
		var h := Node3D.new()
		vp.add_child(h)
		var bib = Bib.new(main, main.scenes, h)
		load("res://scripts/baeume.gd").force = e[1] if e[0] == "tree" else ""
		var liste := []                                   # fünf Bäume an fünf Orten: jeder hat sein eigenes Grün (hue)
		for i in range(5):
			liste.append([Vector3(i * 40.0 + 7.3, 0, i * 13.1), i * 1.3])
		bib.many(e[0], liste)
		load("res://scripts/baeume.gd").force = ""
		await process_frame
		var k = h.get_node("park_baeume")
		main.colors._tag = -1                              # Farbe der Jahreszeit (--monat)
		main._update_sky()
		k._stand()
		var f := Vector3.ONE
		var karten: ShaderMaterial = null
		for m: ShaderMaterial in k.groups[0][1]:
			if m.shader.resource_path.ends_with("baum_karten.gdshader"):
				karten = m
		var basis: Color = karten.get_shader_parameter("foto_ref").srgb_to_linear()
		for runde in range(5):
			var mi := [Vector3.ZERO, Vector3.ZERO]
			for fern in range(2):
				for m: ShaderMaterial in k.groups[0][1]:
					m.set_shader_parameter("near_d", 0.0 if fern == 1 else 500.0)
				for i in range(5):
					var a := i * 1.256
					var p: Vector3 = liste[i][0]
					cam.look_at_from_position(p + Vector3(sin(a) * 28.0, 5.5, cos(a) * 28.0), p + Vector3(0, 5.5, 0))
					mi[fern] += _mittel(await _bild(1, 1)) / 5.0
			print("PARKBAEUME FARBE %s Runde %d: nah %s fern %s, Faktor bisher %s" % [e[1], runde, mi[0].snapped(Vector3.ONE * 0.001), mi[1].snapped(Vector3.ONE * 0.001), f.snapped(Vector3.ONE * 0.01)])
			if runde < 4:
				f *= (mi[0] / mi[1]).clamp(Vector3.ONE * 0.5, Vector3.ONE * 2.0)
				f = f.clamp(Vector3.ONE * 0.4, Vector3.ONE * 3.0)
				karten.set_shader_parameter("foto_ref", Color(basis.r * f.x, basis.g * f.y, basis.b * f.z).linear_to_srgb())
		h.free()


# ---- jede Art allein ----------------------------------------------------------------------------------------------------
func _umriss(im: Image, m_je_px: float) -> Array:
	"""[Breite, Oberkante, Unterkante der Krone, Deckung] in m aus dem Bild vor magentafarbenem Grund (y = 0 unten bei 0.5 m)"""
	var w := im.get_width()
	var h := im.get_height()
	var x0 := w
	var x1 := -1
	var y0 := -1
	var y1 := 0
	var voll := 0
	var flaeche := 0
	for y in range(h):
		var a := w
		var b := -1
		var n := 0
		for x in range(w):
			var c := im.get_pixel(x, y)
			if not (c.r > 0.85 and c.b > 0.85 and c.g < 0.2):
				a = mini(a, x)
				b = maxi(b, x)
				n += 1
		if n < 2:
			continue
		if y0 < 0:
			y0 = y
		if (b - a) * m_je_px > 1.1:
			y1 = y
			voll += n
			flaeche += b - a + 1
		x0 = mini(x0, a)
		x1 = maxi(x1, b)
	return [(x1 - x0 + 1) * m_je_px, (h - y0) * m_je_px - 0.5, (h - y1) * m_je_px - 0.5, float(voll) / maxi(1, flaeche)]


func _probe() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(1, 0, 1)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.7, 0.8, 1.0)
	env.environment.ambient_light_energy = 0.5
	vp.add_child(env)
	var li := DirectionalLight3D.new()
	li.rotation_degrees = Vector3(-50, 35, 0)
	li.shadow_enabled = true
	li.light_energy = 1.2
	vp.add_child(li)
	vp.size = Vector2i(300, 300)
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	paused = true
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 12.0
	cam.cull_mask = 1
	var alle := Image.create(300 * 3, 300 * 7, false, Image.FORMAT_RGB8)
	var zeile := 0
	for e in [["conifer", 0.0], ["tree", 0.0], ["tree", 50.0], ["tree", 90.0], ["orchard_tree", 0.0], ["knothole_tree", 0.0], ["tree_house", 0.0]]:
		var h := Node3D.new()
		vp.add_child(h)
		var bib = Bib.new(main, main.scenes, h)
		var p := Vector3(e[1], 0, 0)
		if e[0] in ["knothole_tree", "tree_house"]:
			bib.add(e[0], p, 0.0)
		else:
			bib.many(e[0], [[p, 0.0]])
		bib.finish()
		await process_frame
		var k = h.get_node("park_baeume")
		var z := []
		print("PARKBAEUME PROBE bei ", Time.get_ticks_msec() / 1000, " s")
		for was in ["alt", "nah", "fern"]:
			OS.set_environment("MW_PARKBAEUME", "alt" if was == "alt" else "")
			k._stand()
			for m: ShaderMaterial in k.groups[0][1]:
				m.set_shader_parameter("near_d", 500.0 if was == "nah" else 0.0)
			var u := [0.0, 0.0, 0.0, 0.0]
			var im: Image
			for r in range(4):
				var a := TAU * r / 4.0 + 0.3
				cam.look_at_from_position(p + Vector3(sin(a) * 30.0, 5.5, cos(a) * 30.0), p + Vector3(0, 5.5, 0))
				var b := await _bild(1, 1)
				var ub := _umriss(b, 12.0 / 300.0)
				for q in range(4):
					u[q] += ub[q] / 4.0
				if r == 0:
					im = b
			im.convert(Image.FORMAT_RGB8)
			alle.blit_rect(im, Rect2i(0, 0, 300, 300), Vector2i(z.size() * 300, zeile * 300))
			z.append("%s breit %.2f oben %.2f Krone ab %.2f Deckung %.2f" % [was, u[0], u[1], u[2], u[3]])
		print("PARKBAEUME PROBE %s %s: %s" % [e[0], k.baeume.keys(), " · ".join(z)])
		zeile += 1
		h.free()
	alle.save_png(_arg("--aus", "/tmp/pb_") + "probe.png")
