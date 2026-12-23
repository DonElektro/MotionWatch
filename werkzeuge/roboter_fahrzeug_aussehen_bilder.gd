extends SceneTree
## Bilder von Quad und Mover allein (Aussehen, Besitzer 22.12.2026), ohne Labor: kleine Welt mit Boden und Fels, eigene SubViewport.
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render.lock xvfb-run -a -s "-screen 0 800x600x24" <godot> --rendering-driver opengl3 \
##     --fixed-fps 20 --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_aussehen_bilder.gd" -- --aus /tmp/fz_ [--art q4] [--nur seite,schraeg] [--lite] [--messen]
## «seite» hat genau den Massstab der Skizze 2 (760 Punkte breit, 4,8 Punkte = 1 cm, Boden bei y 548). --messen: ms je Bild, Netze,
## Dreiecke (auch mit dem Stand von vorher vergleichbar). --satz '{"spur":0.4}': andere Reglerwerte.

const FM = preload("res://scripts/roboter_fahrzeug_modell.gd")
const Quality = preload("res://scripts/quality.gd")

var vp: SubViewport
var cam: Camera3D
var welt: Node3D
var aus := "/tmp/fz_"
var m
var bew


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	aus = _arg("--aus", aus)
	root.disable_3d = true
	_run.call_deferred()


func _block(pos: Vector3, size: Vector3, col: Color, rot := Vector3.ZERO) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = FM.LAYER_GELAENDE
	sb.set_meta("boden", "fels")
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var mt := StandardMaterial3D.new()
	mt.albedo_color = col
	mt.roughness = 1.0
	mi.material_override = mt
	sb.add_child(mi)
	sb.position = pos
	sb.rotation = rot
	welt.add_child(sb)


func _run() -> void:
	vp = SubViewport.new()
	vp.size = Vector2i(760, 600)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("#dfe6ea")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#cfdbe6")
	e.ambient_light_energy = 0.35
	we.environment = e
	welt.add_child(we)
	var li := DirectionalLight3D.new()
	li.rotation_degrees = Vector3(-48, 28, 0)
	li.light_energy = 0.55
	li.shadow_enabled = true
	li.directional_shadow_max_distance = 12.0
	welt.add_child(li)
	cam = Camera3D.new()
	vp.add_child(cam)
	cam.current = true
	_block(Vector3(0, -0.5, 0), Vector3(40, 1, 40), Color("#8c8168"))
	for b in [[4.0, 0.10, -0.42, 0.5, 0.2, 0.5], [4.75, 0.06, 0.45, 0.6, 0.12, 0.5], [3.35, 0.05, 0.4, 0.4, 0.1, 0.5], [5.3, 0.08, -0.35, 0.5, 0.16, 0.6]]:
		_block(Vector3(b[0], b[1] - 0.02, b[2]), Vector3(b[3], b[4], b[5]), Color("#7d7a74"), Vector3(0.12, 0.4, -0.1))
	Engine.physics_ticks_per_second = 60
	Quality.set_lite("--lite" in OS.get_cmdline_user_args())
	await physics_frame
	for art in (_arg("--art", "q4,mover")).split(","):
		m = FM.new()
		m.setze_art(art)
		var satz = JSON.parse_string(_arg("--satz", "{}"))
		for k in satz:
			m.set_param(k, satz[k])
		welt.add_child(m)
		m.space_rid = vp.world_3d.space if vp.world_3d != null else welt.get_world_3d().space
		m.build(Transform3D(), {})
		bew = load("res://scripts/roboter_fahrzeug_bewegung.gd").new()
		bew.m = m
		await fahren("auto", Vector3.ZERO, 40)
		if "--messen" in OS.get_cmdline_user_args():
			await messen(art)
		else:
			await bilder(art)
		m.free()
	quit(0)


func fahren(g: String, c: Vector3, n: int) -> void:
	bew.gang = g
	bew.cmd = c
	for i in n:
		await physics_frame
		bew.step(1.0 / Engine.physics_ticks_per_second)
		m.step(1.0 / Engine.physics_ticks_per_second)


func bild(name: String, von: Vector3, ziel: Vector3, fov := 32.0, ortho := 0.0) -> void:
	var nur := _arg("--nur")
	if nur != "" and not name.get_slice("_", 1) in nur.split(","):
		return
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL if ortho > 0.0 else Camera3D.PROJECTION_PERSPECTIVE
	cam.size = maxf(ortho, 0.1)
	cam.fov = fov
	cam.near = 0.05
	cam.global_position = von
	cam.look_at(ziel, Vector3.UP if absf((ziel - von).normalized().y) < 0.99 else Vector3.RIGHT)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await process_frame
	vp.get_texture().get_image().save_png(aus + name + ".png")
	print("BILD ", aus + name + ".png")


func bilder(art: String) -> void:
	var o: Vector3 = m.chassis.global_position
	o.y = 0.0
	await bild(art + "_seite", o + Vector3(0, 0.5167, 5), o + Vector3(0, 0.5167, 0), 32.0, 1.25)
	await bild(art + "_schraeg", o + Vector3(1.9, 1.15, 1.7), o + Vector3(0, 0.38, 0))
	await bild(art + "_hinten", o + Vector3(-1.9, 1.1, 1.5), o + Vector3(0, 0.36, 0))
	await bild(art + "_oben", o + Vector3(0, 4.0, 0), o, 32.0, 1.5)
	await bild(art + "_vorne", o + Vector3(2.8, 0.45, 0.0), o + Vector3(0, 0.4, 0))
	await fahren("auto", Vector3(0, 0, 1), 40)
	await bild(art + "_einschlag", o + Vector3(1.6, 1.2, 1.7), o + Vector3(0, 0.3, 0))
	await fahren("allrad", Vector3(1, 0, 0), 14)
	o = m.chassis.global_position
	o.y = 0.0
	await bild(art + "_seitwaerts", o + Vector3(1.6, 1.3, 1.7), o + Vector3(0, 0.3, 0))
	await bild(art + "_nah", o + Vector3(0.9, 0.55, 1.1), o + Vector3(0.25, 0.25, 0.2))
	m.root_xf = Transform3D(Basis(), Vector3(2.4, 0, 0))
	m.place(true)
	await fahren("auto", Vector3(0, 0.5, 0), 150)
	o = m.chassis.global_position
	o.y = 0.0
	await bild(art + "_fels", o + Vector3(1.3, 0.9, 2.1), o + Vector3(0, 0.35, 0))
	await bild(art + "_felsseite", o + Vector3(0, 0.4, 5), o + Vector3(0, 0.4, 0), 32.0, 1.25)


func _cpu() -> float:
	"""ms of CPU time of this process (Linux): does not depend on what else runs on the machine"""
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ)
	if f == null:
		return 0.0
	var a := f.get_line().get_slice(") ", 1).split(" ")
	return (float(a[11]) + float(a[12])) * 10.0


func messen(art: String) -> void:
	"""ms per picture (software renderer: only for comparing), nets, triangles, and ms per step of the picture part"""
	vp.size = Vector2i(1280, 720)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	cam.global_position = Vector3(1.5, 1.0, 1.4)
	cam.look_at(Vector3(0, 0.35, 0))
	cam.fov = 40.0
	for i in 5:
		await process_frame
	var zeiten := []
	var cpu := _cpu()
	for i in 20:
		var t0 := Time.get_ticks_usec()
		await process_frame
		zeiten.append((Time.get_ticks_usec() - t0) / 1000.0)
	cpu = (_cpu() - cpu) / 20.0
	zeiten.sort()
	var dc := RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var tr := RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
	var t1 := Time.get_ticks_usec()
	for i in 500:
		m._bild_raeder()
	var tb := (Time.get_ticks_usec() - t1) / 500.0
	t1 = Time.get_ticks_usec()
	for i in 10:
		m.build(Transform3D(), {})
	print("MESSEN %s%s: %.0f ms Rechenzeit (CPU) je Bild, %.0f ms Uhr (Median), Draw Calls %d, Dreiecke %d, Netze %d, Rad-Bild %.0f µs je Schritt, Aufbau %.0f ms" % [art, " lite" if Quality.lite() else "", cpu, zeiten[10], dc, tr,
			m.find_children("*", "MeshInstance3D", true, false).size(), tb, (Time.get_ticks_usec() - t1) / 10000.0])
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.size = Vector2i(760, 600)
