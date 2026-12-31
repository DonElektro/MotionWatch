extends SceneTree
## Bilder der Maschinen (Nr. sim-74) im Studio, unter Xvfb nach /tmp/ma_<art>.png:  … -s maschinen_bilder.gd -- art art2
const Ma = preload("res://scripts/maschinen.gd")
func _initialize() -> void:
	if (load("res://scripts/maschinen.gd") as GDScript).can_instantiate():
		_run.call_deferred()
	else:
		quit(1)
func _run() -> void:
	root.size = Vector2i(1100, 700)
	root.msaa_3d = Viewport.MSAA_4X
	var w := Node3D.new()
	root.add_child(w)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.74, 0.86)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.82, 0.92)
	env.environment.ambient_light_energy = 0.7
	w.add_child(env)
	var so := DirectionalLight3D.new()
	so.rotation = Vector3(-0.85, 0.7, 0)
	so.light_energy = 1.2
	so.shadow_enabled = true
	w.add_child(so)
	var bo := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	bo.mesh = pm
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color(0.36, 0.47, 0.22)
	bm.roughness = 1.0
	bo.material_override = bm
	w.add_child(bo)
	var cam := Camera3D.new()
	cam.fov = 34
	w.add_child(cam)
	cam.current = true
	var L := Array(OS.get_cmdline_user_args()).filter(func(a): return Ma.ARTEN.has(a))
	for art in (L if not L.is_empty() else Ma.ARTEN.keys()):
		var t0 := Time.get_ticks_msec()
		var netz: ArrayMesh = Ma.netz(art)
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		w.add_child(mi)
		var b := netz.get_aabb()
		var dr := 0
		for s in range(netz.get_surface_count()):
			dr += netz.surface_get_array_len(s) / 3
		print("MA %s %s Dreiecke %d, leicht %d, %d ms" % [art, b, dr, Ma.netz(art, 0).surface_get_array_len(0) / 3, Time.get_ticks_msec() - t0])
		var g := b.size.length()
		var mitte := b.get_center()
		cam.position = mitte + Vector3(0.95, 0.55, 1.15).normalized() * (g * 1.35 + 0.25)
		cam.look_at(mitte)
		for i in range(4):
			await process_frame
		root.get_texture().get_image().save_png("/tmp/ma_%s.png" % art)
		cam.position = mitte + Vector3(-1.1, 0.35, -0.55).normalized() * (g * 1.35 + 0.25)
		cam.look_at(mitte)
		for i in range(4):
			await process_frame
		root.get_texture().get_image().save_png("/tmp/ma_%s_b.png" % art)
		mi.queue_free()
	quit()
