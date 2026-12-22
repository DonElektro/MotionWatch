extends SceneTree
## Baum-Studio (Grafik «Bäume nah / fern», 22.12.2026): ein paar Bäume auf einer leeren Fläche mit Sonne und Schatten – schnell
## (rund 30 s statt Minuten im Bergtal), zum Beurteilen von Licht, Rinde, Kronen, Übergang nah -> fern und Wind.
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 960x540x24" <godot> --rendering-driver opengl3 --path . \
##       -s "$PWD/../werkzeuge/baum_studio.gd" -- --no-update --grafik lite --scene schlafzimmer --aus /tmp/studio_ \
##       [--stufe normal|hoch] [--licht tag|abend|gegen] [--alt] [--set berg|szene|laub] [--wind 25] [--kam reihe,nah,rinde,fern,ueber]
##       [--saison sommer|herbst|winter] [--film N]  (N Bilder im Abstand 0.15 s je Kamera: Wind, Übergang)
## Schreibt <aus><kamera>[_<nr>].png. Die Bäume kommen aus genau dem Code des Simulators (bib_berg.gd many / scenes.tree).

var main
var out := "/tmp/studio_"


func _arg(nm: String, def: String) -> String:
	var args := OS.get_cmdline_user_args()
	var i := args.find(nm)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else def


func _initialize() -> void:
	out = _arg("--aus", out)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _run() -> void:
	await create_timer(3.0).timeout
	var args := OS.get_cmdline_user_args()
	var Flora = load("res://scripts/flora.gd")
	var Baeume = load("res://scripts/baeume.gd")
	var Veg = load("res://scripts/vegetation.gd")
	var BibBerg = load("res://scripts/bib_berg.gd")
	var stufe := _arg("--stufe", "normal")
	Flora.modus = stufe
	if "--alt" in args:
		Flora.modus = "alt" if "--ganz-alt" in args else stufe
		if Baeume.get("gfx") != null:
			Baeume.gfx = false
	load("res://scripts/quality.gd").set_lite(false)
	main.quality = "nice" if stufe == "hoch" else "medium"      # bib: not «simple» (no shadows, fewer parts)
	var licht := _arg("--licht", "tag")
	var saison := _arg("--saison", "sommer")
	var wind := float(_arg("--wind", "8"))
	main.wind = wind
	var vp := SubViewport.new()
	vp.size = Vector2i(int(_arg("--breite", "960")), int(_arg("--breite", "960")) * 9 / 16)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = not "--ohne-schatten" in args
	sun.directional_shadow_max_distance = 80.0 if stufe == "hoch" else 60.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	if licht == "abend":
		env.background_color = Color(0.62, 0.55, 0.6)
		env.ambient_light_color = Color(0.5, 0.52, 0.68)
		env.ambient_light_energy = 0.55
		sun.light_color = Color(1.0, 0.72, 0.48)
		sun.light_energy = 1.0
		sun.rotation = Vector3(deg_to_rad(-12.0), deg_to_rad(-65.0), 0)
	elif licht == "gegen":
		env.background_color = Color(0.5, 0.66, 0.9)
		env.ambient_light_color = Color(0.6, 0.7, 0.9)
		env.ambient_light_energy = 0.6
		sun.light_energy = 1.25
		sun.rotation = Vector3(deg_to_rad(-35.0), deg_to_rad(160.0), 0)
	else:
		env.background_color = Color(0.5, 0.66, 0.9)
		env.ambient_light_color = Color(0.6, 0.7, 0.9)
		env.ambient_light_energy = 0.6
		sun.light_energy = 1.25
		sun.rotation = Vector3(deg_to_rad(-52.0), deg_to_rad(-40.0), 0)
	we.environment = env
	vp.add_child(we)
	vp.add_child(sun)
	var gm := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(600, 600)
	gm.mesh = pm
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color(0.13, 0.2, 0.08) if saison != "winter" else Color(0.6, 0.62, 0.66)
	gmat.roughness = 1.0
	gm.material_override = gmat
	vp.add_child(gm)
	var holder := Node3D.new()
	vp.add_child(holder)
	var sc = main.scenes
	var old_root: Node3D = sc.root
	sc.root = holder
	var satz := _arg("--set", "berg")
	var foot_nah := Vector3(0, 0, -7)
	if satz == "berg":
		var bib = BibBerg.new(main, sc, holder, Transform3D())
		var q := {"season": saison}
		var r := RandomNumberGenerator.new()
		r.seed = 11
		var sp := [[Vector3(0, 0, -7), 0.3, 1.0], [Vector3(7, 0, -16), 1.2, 0.85], [Vector3(-9, 0, -24), 2.0, 1.1], [Vector3(3, 0, -34), 0.7, 0.95]]
		var la := [[Vector3(-6, 0, -11), 0.5, 1.0], [Vector3(12, 0, -30), 2.2, 1.0]]
		var ar := [[Vector3(6, 0, -8), 1.0, 1.0], [Vector3(-14, 0, -36), 0.2, 1.1]]
		var ls := [[Vector3(-3.5, 0, -5), 0.0, 1.0]]
		for i in range(70):                                       # the forest behind: 40 .. 260 m (near -> far switch inside)
			var p := Vector3(r.randf_range(-70, 70), 0, -r.randf_range(40, 260))
			var e := [p, r.randf() * TAU, r.randf_range(0.8, 1.25)]
			var w := r.randf()
			if w < 0.6:
				sp.append(e)
			elif w < 0.85:
				la.append(e)
			else:
				ar.append(e)
		bib.many("spruce", sp, q)
		bib.many("larch", la, q)
		bib.many("arve", ar, q)
		bib.many("pine_shrub", ls, q)
		bib.finish()
	else:
		var liste: Array = ["fichte", "tanne", "laerche", "kiefer", "birke"] if satz == "szene" else ["buche", "ahorn", "esche", "eiche", "obst", "hasel", "holunder", "birke"]
		var xi := 0
		for dist in [7.0, 60.0]:                                  # one row near, the same again beyond the near / far switch
			xi = 0
			for art: String in liste:
				var p := Vector3((xi - (liste.size() - 1) * 0.5) * (5.5 if dist < 20.0 else 8.0), 0, -dist - (xi % 2) * 3.0)
				sc.rng.seed = 7 + xi
				Baeume.force = art
				match art:
					"fichte", "tanne", "laerche":
						sc.tree(holder, p, 1.0, 1)
					"buche", "ahorn", "esche":
						sc.tree(holder, p, 1.0, 0)
					"hasel":
						Veg.bush(sc, holder, p, "hasel", 1.0)
					"holunder":
						Veg.bush(sc, holder, p, "beeren", 1.0)
					_:
						Veg.tree(sc, holder, p, art, 1.0)
				Baeume.force = ""
				xi += 1
		foot_nah = Vector3(-(liste.size() - 1) * 0.5 * 5.5, 0, -7)
	for k in range(4):
		await process_frame
	for fm in main.foliage_mats:
		fm.set_shader_parameter("wind", wind)
	if Baeume.has_method("sync_group"):
		for n in main.find_children("*", "Node", true, false):
			if n.get("groups") is Array:
				for g in n.groups:
					if g is Array and g.size() == 2:
						Baeume.sync_group(g)
	var cam := Camera3D.new()
	cam.cull_mask = 1
	cam.far = 1500.0
	cam.fov = 60.0
	vp.add_child(cam)
	cam.current = true
	var kams := {
		"reihe": [Vector3(0, 1.7, 3), Vector3(0, 4.5, -30)],
		"nah": [foot_nah + Vector3(1.5, 1.7, 6.0), foot_nah + Vector3(0, 3.4, 0)],
		"rinde": [foot_nah + Vector3(0.6, 1.5, 2.2), foot_nah + Vector3(0, 1.9, 0)],
		"fern": [Vector3(0, 1.7, -30), Vector3(0, 6, -120)],
		"ueber": [Vector3(0, 45, 10), Vector3(0, 0, -90)],
		"wechsel": [Vector3(30, 1.7, 12), Vector3(18, 5, -70)],     # a path free of trees; the forest crosses the switch
		"arve": [Vector3(9.5, 3.0, 0.5), Vector3(6, 3.6, -8)],
	}
	var nur := _arg("--kam", "reihe,nah,fern").split(",")
	var film := int(_arg("--film", "1"))
	for nm in nur:
		if not kams.has(nm):
			continue
		cam.fov = 60.0
		for fi in range(film):
			var pos: Vector3 = kams[nm][0]
			if nm == "wechsel":
				pos.z -= fi * 2.0                                  # walking forward: trees cross the near / far switch
				cam.fov = 40.0
			cam.look_at_from_position(pos, kams[nm][1], Vector3.UP)
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png(out + nm + ("_%d" % fi if film > 1 else "") + ".png")
			if film > 1:
				await create_timer(0.15).timeout
	print("STUDIO fertig dc=", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	sc.root = old_root
	quit(0)
