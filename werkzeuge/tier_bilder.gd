extends SceneTree
## Tiere (haeuser-3, Punkt 5): Probebilder der Tier-Modelle, unter Xvfb aus simulator3d/. Baut nichts in die Welten ein.
##   schnell, eigene kleine Wiese:  xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/tier_bilder.gd" -- --no-update --schnell
##       --datei /pfad/a.bin[,b.gltf] --aus <prefix_> [--bewegung Walk] [--zeiten 0,0.3,0.6] [--blick seite,schraeg,vorne] [--ruecken 1.49]
##   in der Welt, _alt (heutige Grundform) und _neu (Modell) aus demselben Blick: dasselbe ohne --schnell und --datei
##       --aus <prefix_> [--nur kuh,pferd] [--gross 960x640]
## Hellstes von vier Bildern (Software-Grafik).

const BLICK := {"seite": Vector3(1.0, 0.18, 0.0), "schraeg": Vector3(0.72, 0.24, 0.72), "vorne": Vector3(0.12, 0.12, 1.0), "hinten": Vector3(0.6, 0.3, -0.8), "oben": Vector3(0.05, 1.0, 0.0),
		"kopf": Vector3(0.85, 0.15, 0.6), "gesicht": Vector3(0.25, 0.1, 1.0)}
## Farbschläge (so kommen sie in Stufe 2 nach tier_modell.gd VARIANTEN): Schalter von maggie_fell.gdshader, lineare Farben
const FELL := {
	"kuh": [
		{"kante": 1.0, "weiss": Vector3(0.72, 0.69, 0.62)},                                                        # Fleckvieh, rotbraun-weiss
		{"kante": 1.0, "weiss": Vector3(0.72, 0.70, 0.66), "umfaerben": 1.0, "f_dunkel": Vector3(0.010, 0.009, 0.009),
			"f_mittel": Vector3(0.020, 0.018, 0.018), "f_hell": Vector3(0.40, 0.35, 0.31), "hell_ref": 0.36},        # schwarz-weiss
		{"kante": 1.0, "weiss": Vector3(0.21, 0.145, 0.095), "umfaerben": 1.0, "f_dunkel": Vector3(0.05, 0.035, 0.025),
			"f_mittel": Vector3(0.20, 0.137, 0.09), "f_hell": Vector3(0.28, 0.22, 0.17), "hell_ref": 0.24}],   # Braunvieh, einfarbig
	"schaf": [
		{"wolle": 1.0},                                                                             # weisses Alpenschaf
		{"wolle": 1.0, "umfaerben": 1.0, "f_dunkel": Vector3(0.012, 0.009, 0.008), "f_mittel": Vector3(0.035, 0.024, 0.018), "f_hell": Vector3(0.075, 0.05, 0.036), "hell_ref": 0.62}],   # Schwarzbraunes Bergschaf
	"luchs": [{"flecken": 6.5}],
	"pferd": [
		{},                                                                                                          # Brauner
		{"umfaerben": 1.0, "f_dunkel": Vector3(0.008, 0.007, 0.007), "f_mittel": Vector3(0.022, 0.017, 0.014), "f_hell": Vector3(0.04, 0.03, 0.025), "hell_ref": 0.2},   # Rappe
		{"umfaerben": 1.0, "f_dunkel": Vector3(0.30, 0.29, 0.28), "f_mittel": Vector3(0.55, 0.54, 0.52), "f_hell": Vector3(0.68, 0.67, 0.64), "hell_ref": 0.2},   # Schimmel
		{"umfaerben": 1.0, "f_dunkel": Vector3(0.20, 0.09, 0.03), "f_mittel": Vector3(0.34, 0.14, 0.045), "f_hell": Vector3(0.42, 0.2, 0.075), "hell_ref": 0.2}],   # Fuchs
}
var vp: SubViewport
var cam: Camera3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _hat(k: String) -> bool:
	return k in OS.get_cmdline_user_args()


func _initialize() -> void:
	_run.call_deferred()


func laden(pfad: String) -> Dictionary:
	"""GLB (auch gepackt, gzip) oder glTF lesen: {"sc", "meta"}"""
	var b := FileAccess.get_file_as_bytes(pfad)
	if b.size() > 2 and b[0] == 0x1f and b[1] == 0x8b:
		b = b.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if b.is_empty() or doc.append_from_buffer(b, "", st) != OK:
		push_error("nicht lesbar: " + pfad)
		return {}
	var meta: Dictionary = (st.json["scenes"][0] as Dictionary).get("extras", {}).get("moveeye", {})
	return {"sc": doc.generate_scene(st), "meta": meta}


func fell(meta: Dictionary, einheit: float, v: Dictionary) -> ShaderMaterial:
	var fm := ShaderMaterial.new()
	fm.shader = load("res://shaders/tier_fell.gdshader" if meta.get("art", "") in ["schaf", "luchs"] else "res://shaders/maggie_fell.gdshader")
	fm.set_shader_parameter("haar", 370.0 * einheit)
	fm.set_shader_parameter("rand", 0.3)
	fm.set_shader_parameter("bein_y", float(meta.get("bein_y", 1.35)))
	var art: Array = FELL.get(meta.get("art", ""), [{}])
	var f: Dictionary = (art[int(v.get("farbe", 0)) % art.size()] as Dictionary).duplicate()
	f.merge(v.get("fell", {}), true)
	v = {"fell": f}
	for k: String in v.get("fell", {}):
		fm.set_shader_parameter(k, v["fell"][k])
	return fm


func _aabb(sk: Skeleton3D) -> AABB:
	var b := AABB(sk.global_transform * sk.get_bone_global_pose(0).origin, Vector3.ZERO)
	for i in range(sk.get_bone_count()):
		if not sk.get_bone_name(i).begins_with("Pole"):
			b = b.expand(sk.global_transform * sk.get_bone_global_pose(i).origin)
	return b


func _hell(im: Image) -> float:
	var s := 0.0
	for y in range(0, im.get_height(), 4):
		for x in range(0, im.get_width(), 4):
			s += im.get_pixel(x, y).get_luminance()
	return s


func _bild() -> Image:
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
	im.convert(Image.FORMAT_RGB8)
	return im


func _run() -> void:
	await process_frame
	vp = SubViewport.new()
	vp.msaa_3d = Viewport.MSAA_4X if _hat("--schnell") else Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var g := _arg("--gross", "640x480").split("x")
	vp.size = Vector2i(int(g[0]), int(g[1]))
	cam = Camera3D.new()
	cam.fov = 30.0
	if _hat("--schnell"):
		vp.own_world_3d = true
		root.add_child(vp)
		vp.add_child(cam)
		await _schnell()
	else:
		await _welt()
	quit()


# Art: [Datei, Art der Grundform (actor.gd), Rückenhöhe wie die Grundform (m), Farbschläge [Nummer, Farbe der Grundform oder null], stehende Figur (bib_objekte.gd), Augen-Radius (m)]
const ARTEN := {
	"kuh": ["cow", 1.49, [1, 0, 2], "cow", 0.022],
	"pferd": ["horse", 1.65, [0, 1, 2, 3], "", 0.021],
	"schaf": ["sheep", 0.781, [0, 1], "sheep", 0.012],
	"ziege": ["", 0.82, [0], "goat", 0.013],
	"steinbock": ["ibex", 1.056, [0], "", 0.015],
	"luchs": ["lynx", 0.726, [0], "", 0.009],
}
const ALT_FARBE := {"cow": [1, 0, 2], "horse": [0, 1, 2, 3]}


func _augen(sk: Skeleton3D, meta: Dictionary, r: float) -> void:
	"""dieselben Augenkugeln wie tier_modell.gd _augen()"""
	var ba := BoneAttachment3D.new()
	ba.bone_name = "Head"
	sk.add_child(ba)
	var inv := sk.get_bone_global_rest(sk.find_bone("Head")).affine_inverse()
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 1.5
	var em := StandardMaterial3D.new()
	em.albedo_color = Color(0.03, 0.025, 0.02)
	em.roughness = 0.1
	var p: Array = meta["augen"]
	for s in [-1.0, 1.0]:
		var e := MeshInstance3D.new()
		e.mesh = m
		e.material_override = em
		e.position = inv * Vector3(float(p[0]) * s, float(p[1]), float(p[2]) + r * 0.4)
		ba.add_child(e)


func _warte(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	await create_timer(s, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _welt() -> void:
	"""_alt und _neu am selben Ort auf der Wiese, stehend, gehend und fressend, seitlich und schräg von vorne, 12.30 Uhr im Juli"""
	root.disable_3d = true
	var main: Node = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	await _warte(1.0)
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.news_popup = false
	if main.get("handy") != null:
		main.handy.on = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	main._set_quality("medium")
	main.season = "7"
	main.set_scene(_arg("--szene", "camping"))
	await _warte(3.0)
	for v in main.visitors.get_children():
		v.queue_free()
	main.weather = "clear"
	main.set_hour(12.5)
	main._sun_cache = [-1.0, Vector2.ZERO]
	main._update_sky()
	vp.world_3d = root.world_3d
	root.add_child(vp)
	vp.add_child(cam)
	cam.cull_mask = 1
	cam.far = 400.0
	cam.current = true
	var w := _arg("--ort", "6,-9").split_floats(",")
	var ort := Vector3(w[0], 0.0, w[1])
	ort.y = main.ground_y(ort.x, ort.z)
	var dreh := deg_to_rad(float(_arg("--dreh", "0")))             # wohin das Tier schaut
	var bib: GDScript = load("res://scripts/bib_objekte.gd")
	var dir := _arg("--modelle", ProjectSettings.globalize_path("res://modelle"))
	for art: String in ARTEN:
		if _arg("--nur") != "" and not art in _arg("--nur").split(","):
			continue
		var a: Array = ARTEN[art]
		for fi in range((a[2] as Array).size()):
			var nm := art + ("" if fi == 0 else "_farbe%d" % (fi + 1))
			for neu: bool in ([false, true] if fi == 0 and not _hat("--nur-neu") else [true]):
				var h := Node3D.new()
				main.add_child(h)
				h.position = ort
				h.rotation.y = dreh
				var ap: AnimationPlayer = null
				var act: Node3D = null
				if neu:
					var e := laden("%s/%s_glb.bin" % [dir, art])
					var ein := float(a[1]) / float(e["meta"]["ruecken"])
					var sc: Node3D = e["sc"]
					sc.scale = Vector3.ONE * ein
					h.add_child(sc)
					_augen(sc.find_children("*", "Skeleton3D", true, false)[0], e["meta"], float(a[4]) / ein)
					for m in sc.find_children("*", "MeshInstance3D", true, false):
						(m as MeshInstance3D).set_surface_override_material(0, fell(e["meta"], ein, {"farbe": a[2][fi]}))
					ap = sc.find_children("*", "AnimationPlayer", true, false)[0]
				elif str(a[0]) != "":
					for versuch in range(60):                          # die Grundform würfelt ihre Farbe: bis es die gesuchte ist
						act = main.spawn(a[0], ort, ort + Vector3(sin(dreh), 0, cos(dreh)) * 30.0)
						if not ALT_FARBE.has(a[0]) or _alt_farbe(act) == int(ALT_FARBE[a[0]][0] if fi >= 4 else fi):
							break
						act.free()
						act = null
					if act != null:
						act.process_mode = Node.PROCESS_MODE_DISABLED
						act.global_position = ort
						act.rotation.y = dreh + PI
						act.body_root.scale = Vector3.ONE
				else:
					var b = bib.new(main, main.scenes, h)
					b.add(str(a[3]), Vector3.ZERO, -PI / 2.0)
					b.finish()
				for bw: Array in [["steht", "Idle_2", 0.6], ["geht", "Walk", 0.3], ["frisst", "Eating", 2.2]]:
					if ap != null:
						ap.play(bw[1])
						ap.seek(float(bw[2]), true)
						ap.pause()
					elif act != null and bw[0] == "geht":
						for l: Array in act.legs:
							(l[0] as Node3D).rotation.x = 0.35 * float(l[1])
					elif bw[0] != "steht":
						continue
					if bw[0] == "frisst" and ap == null or fi > 0 and (bw[0] != "steht" or not neu):
						continue                                     # weitere Farbschläge: nur ein Bild
					await _warte(0.3)
					for bl: String in (["schraeg"] if fi > 0 or bw[0] == "frisst" else ["seite", "schraeg"]):
						var r: Vector3 = (BLICK[bl] as Vector3).rotated(Vector3.UP, dreh).normalized()
						var ziel := ort + Vector3(0, float(a[1]) * 0.62, 0) + Vector3(sin(dreh), 0, cos(dreh)) * float(a[1]) * 0.12
						cam.fov = 32.0
						cam.look_at_from_position(ziel + r * float(a[1]) * 3.7, ziel)
						(await _bild()).save_png("%s%s_%s_%s_%s.png" % [_arg("--aus", "/tmp/t_"), nm, bw[0], bl, "neu" if neu else "alt"])
				print("BILD ", nm, " neu" if neu else " alt")
				h.free()
				if act != null:
					act.free()


func _alt_farbe(act: Node3D) -> int:
	"""Nummer der Grundfarbe einer Kuh / eines Pferds von actor.gd"""
	var pal: Array = {"cow": [Color(0.95, 0.93, 0.9), Color(0.55, 0.36, 0.2), Color(0.7, 0.55, 0.4)],
			"horse": [Color(0.45, 0.28, 0.15), Color(0.2, 0.14, 0.1), Color(0.75, 0.72, 0.68), Color(0.6, 0.42, 0.25)]}[act.kind]
	for n in act.body_root.get_children():
		if n is MeshInstance3D and (n as MeshInstance3D).layers == 1 and (n as MeshInstance3D).material_override is StandardMaterial3D:
			var c := ((n as MeshInstance3D).material_override as StandardMaterial3D).albedo_color
			var best := 0
			for i in range(pal.size()):
				var d := func(k: int) -> float: return Vector3(c.r - pal[k].r, c.g - pal[k].g, c.b - pal[k].b).length()
				if d.call(i) < d.call(best):
					best = i
			return best
	return -1


func _schnell() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.74, 0.86)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.82, 1.0)
	env.environment.ambient_light_energy = 0.55
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	vp.add_child(env)
	var li := DirectionalLight3D.new()
	li.rotation_degrees = Vector3(-48, 50, 0)
	li.shadow_enabled = true
	li.light_energy = 0.9
	vp.add_child(li)
	var bo := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	bo.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.33, 0.45, 0.2)
	bo.material_override = gm
	vp.add_child(bo)
	for pfad in _arg("--datei").split(",", false):
		var e := laden(pfad)
		if e.is_empty():
			continue
		var meta: Dictionary = e["meta"]
		var sc: Node3D = e["sc"]
		var h := Node3D.new()
		vp.add_child(h)
		var ein := float(_arg("--ruecken", "1.4")) / float(meta.get("ruecken", 3.5))
		h.scale = Vector3.ONE * ein
		h.add_child(sc)
		var sk: Skeleton3D = sc.find_children("*", "Skeleton3D", true, false)[0]
		var ap: AnimationPlayer = sc.find_children("*", "AnimationPlayer", true, false)[0]
		if not meta.is_empty():
			var v := {"farbe": int(_arg("--farbe", "0"))}
			if _arg("--fell") != "":
				v["fell"] = str_to_var(_arg("--fell"))
			for m in sc.find_children("*", "MeshInstance3D", true, false):
				(m as MeshInstance3D).set_surface_override_material(0, fell(meta, ein, v))
			if ARTEN.has(meta["art"]):
				_augen(sk, meta, float(ARTEN[meta["art"]][4]) / float(ARTEN[meta["art"]][1]) * float(meta["ruecken"]))
		var zeilen := _arg("--bewegung", "Idle_2").split(",")
		var blicke := _arg("--blick", "seite,schraeg").split(",")
		var zeiten := _arg("--zeiten", "0").split_floats(",")
		var alle := Image.create(vp.size.x * blicke.size(), vp.size.y * zeilen.size() * zeiten.size(), false, Image.FORMAT_RGB8)
		var y := 0
		for bw in zeilen:
			for z in zeiten:
				if bw == "Ruhe":
					sk.reset_bone_poses()
				else:
					ap.play(bw)
					ap.seek(z, true)
					ap.pause()
				await process_frame
				if bw == "Ruhe":
					ap.stop()
					sk.reset_bone_poses()
				var bb := _aabb(sk)
				var mi := bb.get_center()
				var d := maxf(bb.size.z, bb.size.y * 1.4) * 2.35
				for i in range(blicke.size()):
					var r: Vector3 = BLICK[blicke[i]]
					var ziel := mi
					var ab := d
					if blicke[i] in ["kopf", "gesicht"]:
						ziel = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Head")).origin + sk.global_transform.basis * Vector3(0, 0, 0.25)
						ab = d * 0.42
					cam.look_at_from_position(ziel + r.normalized() * ab, ziel, Vector3.UP if blicke[i] != "oben" else Vector3.FORWARD)
					cam.current = true
					alle.blit_rect(await _bild(), Rect2i(Vector2i.ZERO, vp.size), Vector2i(vp.size.x * i, vp.size.y * y))
				y += 1
		var nm := _arg("--aus", "/tmp/t_") + pfad.get_file().get_basename() + ".png"
		alle.save_png(nm)
		print("BILD ", nm, " ", meta.get("art", ""))
		h.free()
