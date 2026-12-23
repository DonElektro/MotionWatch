extends SceneTree
## Nahaufnahmen der Spielfigur (Gesicht, Haare, Kopfbedeckung), ohne Fenster unter Xvfb aus dem Quelltext:
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . -s "$PWD/../werkzeuge/figur_kopf_bilder.gd" \
##       -- --no-update --no-tour --faelle <faelle.json> --aus <ordner/prefix_>
## faelle.json: [{"name", "figur": {Felder von erkunden_figur.gd}, "ansichten": ["vorn", "schraeg", "seite", "hinten", "weit"],
##                "mimik": {Blend Shape: 0..1}, "gross": [breite, hoehe]}]
## Eigene kleine Welt nur mit der Figur (Tageslicht, weicher Schatten): die grosse Szene wird nicht gezeichnet.
## «weit» = normale Spielentfernung (4.2 m hinter / vor der Figur). Schreibt <prefix><name>_<ansicht>.png und druckt die Zahl der Dreiecke.

const EF = preload("res://scripts/erkunden_figur.gd")
var main
var out := "/tmp/kopf_"
var faelle: Array = []
var vp: SubViewport
var cam: Camera3D
var welt: Node3D


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1]
	i = args.find("--faelle")
	if i >= 0:
		faelle = JSON.parse_string(FileAccess.get_file_as_string(args[i + 1]))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _aus(n: Node) -> void:
	for v in n.find_children("*", "SubViewport", true, false):
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED


func _run() -> void:
	root.disable_3d = true
	_aus(main)
	await create_timer(0.5).timeout
	_aus(main)
	main.process_mode = Node.PROCESS_MODE_DISABLED
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.positional_shadow_atlas_size = 2048
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.32, 0.48, 0.72)
	sm.sky_horizon_color = Color(0.74, 0.8, 0.84)
	sm.ground_bottom_color = Color(0.2, 0.22, 0.16)
	sm.ground_horizon_color = Color(0.5, 0.55, 0.48)
	sky.sky_material = sm
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.5, 0.57, 0.55)
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	welt.add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-38, 148, 0)
	s.light_color = Color(1.0, 0.95, 0.87)
	s.light_energy = 0.8
	s.shadow_enabled = true
	s.directional_shadow_max_distance = 7.0
	s.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	s.shadow_blur = 1.5
	s.shadow_bias = 0.04
	s.shadow_normal_bias = 1.4
	welt.add_child(s)
	var bo := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30, 30)
	bo.mesh = pm
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color(0.3, 0.36, 0.22)
	bm.roughness = 1.0
	bo.material_override = bm
	welt.add_child(bo)
	cam = Camera3D.new()
	cam.near = 0.05
	cam.cull_mask = 1
	welt.add_child(cam)
	cam.current = true
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	for f in faelle:
		await _fall(f)
	quit(0)


func _fall(f: Dictionary) -> void:
	seed(5)
	var a = load("res://scripts/actor.gd").new()
	a.controlled = true
	a.look = EF.look(f["figur"])
	for k in f["figur"]:
		if true:                                              # auch Werte des Probestücks, die norm() noch nicht kennt
			a.look["figur"][k] = f["figur"][k]
	welt.add_child(a)
	a.setup(main, EF.art(f["figur"]), Vector3.ZERO, Vector3(0, 0, -1), 0.0)
	a.process_mode = Node.PROCESS_MODE_DISABLED
	await process_frame
	var fig = a.find_child("figur", true, false)
	if fig == null:
		printerr("KOPF keine schöne Figur")
		quit(1)
		return
	for n in range(12):
		fig.sync(0.05)
	if f.has("aktion"):                                               # Handlung aus anim_mensch.gd (klettern, haengen, winken ...)
		for n in range(40):
			a.aktion(str(f["aktion"]), 1.0)
			a._process(0.05)
			fig.sync(0.05)
	if f.has("clip"):                                                 # Haltung prüfen: Bewegung und Zeit (s)
		if str(f["clip"][0]) == "?":
			print("KOPF Clips ", fig.ap.get_animation_list())
		else:
			fig.ap.play(str(f["clip"][0]), 0.0)
			fig.ap.seek(float(f["clip"][1]), true)
			fig._nach_clip()
	if fig.has_method("mimik"):
		for k in f.get("mimik", {}):
			fig.mimik(k, float(f["mimik"][k]))
	var ko: Vector3 = fig.skel.global_transform * (fig.skel.get_bone_global_pose(fig._bi["Head"]).origin)
	var vorne: Vector3 = -a.global_transform.basis.z
	var tris := 0
	for m in a.find_children("*", "MeshInstance3D", true, false):
		if (m.layers & 1) != 0 and m.is_visible_in_tree() and m.mesh != null:
			for si in range(m.mesh.get_surface_count()):
				var ar = m.mesh.surface_get_arrays(si)
				tris += (ar[Mesh.ARRAY_INDEX].size() if ar[Mesh.ARRAY_INDEX] != null else ar[Mesh.ARRAY_VERTEX].size()) / 3
	print("KOPF %s Dreiecke %d" % [f["name"], tris])
	var mitte := ko + Vector3(0, 0.085, 0) + vorne * 0.03
	for an in f["ansichten"]:
		var g: Array = f.get("gross", [900, 1100])
		vp.size = Vector2i(int(g[0]), int(g[1]))
		var w: float = {"vorn": 0.0, "schraeg": 38.0, "seite": 90.0, "hinten": 180.0, "weit": 22.0, "augen": 12.0}.get(an, 0.0)
		var d := 1.25
		cam.fov = 22.0
		var ziel := mitte
		var h := 0.02
		if an == "weit":
			d = 4.2
			cam.fov = 40.0
			ziel = Vector3(0, 0.95, 0)
			h = 0.75
		elif an == "augen":
			cam.fov = 8.0
			ziel = ko + Vector3(0, 0.07, 0) + vorne * 0.09
		elif an.begins_with("g_"):                                    # ganze Figur, Rucksack, Schuhe
			d = 3.4
			cam.fov = 32.0
			ziel = Vector3(0, 0.95, 0)
			h = 0.3
			w = {"g_vorn": 15.0, "g_seite": 90.0, "g_hinten": 200.0, "g_schuh": 30.0, "g_sack": 205.0, "g_brust": 20.0}[an]
			if an == "g_schuh":
				d = 1.4
				cam.fov = 20.0
				ziel = Vector3(0, 0.16, 0)
				h = 0.45
			elif an in ["g_sack", "g_brust"]:
				d = 1.9
				cam.fov = 24.0
				ziel = Vector3(0, 1.3, 0)
				h = 0.15
		var dir := vorne.rotated(Vector3.UP, deg_to_rad(w))
		cam.global_position = ziel + dir * d + Vector3(0, h, 0)
		cam.look_at(ziel, Vector3.UP)
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png("%s%s_%s.png" % [out, f["name"], an])
	a.queue_free()
	await process_frame
