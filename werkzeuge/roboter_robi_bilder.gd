extends SceneTree
## Bilder von Robi allein (Aussehen, freigegeben, Nr. robi-1), ohne Labor: kleine Welt mit Boden, eigene SubViewport, echte Physik.
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render.lock xvfb-run -a -s "-screen 0 800x600x24" <godot> --rendering-driver opengl3 \
##     --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_bilder.gd" -- --aus /tmp/robi_ [--nur vorne,geht] [--lite]
## Bildfolgen (Nr. robi-3), acht Momente nebeneinander, von der Seite: rennt, springt, rolle, salto (nur wenn in --nur genannt; allein genannt
## fallen die andern Ansichten weg).
## Ansichten: vorne, schraeg, seite, hinten, geht (läuft wirklich), dazu zur Kontrolle: kopf, fuss, auge (Blick der Roboterkamera),
## beuge (Glieder weit gebeugt, ohne Physik: klafft etwas?), rot (Kollisionsanzeige). Am Schluss: Netze, Dreiecke, Lage der Sohlen.

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const RENNEN = preload("res://scripts/roboter_robi_rennen.gd")
const SPRUNG = preload("res://scripts/roboter_robi_sprung.gd")
const KUNST = preload("res://scripts/roboter_robi_kunst.gd")
const FOLGEN := ["rennt", "springt", "rolle", "salto"]
const Quality = preload("res://scripts/quality.gd")

var vp: SubViewport
var cam: Camera3D
var welt: Node3D
var aus := "/tmp/robi_"
var m
var b


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	aus = _arg("--aus", aus)
	root.disable_3d = true
	_run.call_deferred()


func _welt_bauen() -> void:
	vp = SubViewport.new()
	vp.size = Vector2i(760, 900)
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
	li.rotation_degrees = Vector3(-42, 62, 0)
	li.light_energy = 0.55
	li.shadow_enabled = true
	li.directional_shadow_max_distance = 12.0
	welt.add_child(li)
	cam = Camera3D.new()
	vp.add_child(cam)
	cam.current = true
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(60, 1, 60)
	cs.shape = bs
	sb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bs.size
	mi.mesh = bm
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("#8c8168")
	mt.roughness = 1.0
	mi.material_override = mt
	sb.add_child(mi)
	sb.position = Vector3(0, -0.5, 0)
	welt.add_child(sb)


func _run() -> void:
	_welt_bauen()
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	Quality.set_lite("--lite" in OS.get_cmdline_user_args())
	await physics_frame
	var space: RID = welt.get_world_3d().space
	PhysicsServer3D.space_set_param(space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var nur := Array(_arg("--nur").split(",", false))
	for f in FOLGEN:
		if f in nur:
			await folge(f, space)
	if not nur.is_empty() and nur.all(func(q): return q in FOLGEN):
		quit(0)
		return
	m = M.new()
	welt.add_child(m)
	m.space_rid = space
	m.build(Transform3D())
	b = B.new(m)
	b.stell_auf()
	await laufen(Vector3.ZERO, 6.0)
	for s in [-1, 1]:                                          # the four corners of each sole
		var ecken := []
		for x in [m.u("fuss_vorne"), -m.u("fuss_hinten")]:
			for z in [-0.5, 0.5]:
				ecken.append("%.1f" % ((m.fuss_xf(s) * Vector3(x, -m.u("fuss_hoehe"), z * m.u("fuss_breite"))).y * 1000.0))
		print("SOHLE %s im Stand, Ecken der Kollisionsform über dem Boden (mm; das Bild liegt SOHLE_TIEF höher): %s" % ["links" if s < 0 else "rechts", ", ".join(ecken)])
	var o := _ort()
	await bild("vorne", o + Vector3(5.2, 1.0, 0), o + Vector3(0, 0.92, 0))
	await bild("schraeg", o + Vector3(4.0, 1.55, 3.0), o + Vector3(0, 0.90, 0))
	await bild("seite", o + Vector3(0, 1.0, 5.2), o + Vector3(0, 0.92, 0))
	await bild("hinten", o + Vector3(-4.2, 1.55, 2.7), o + Vector3(0, 0.90, 0))
	await bild("kopf", o + Vector3(1.5, 1.75, 0.75), o + Vector3(0, 1.45, 0))
	await bild("fuss", o + Vector3(1.0, 0.22, 0.9), o + Vector3(0, 0.16, 0))
	var k: Transform3D = m.robot_cam.global_transform
	await bild("auge", k.origin, k.origin - k.basis.z, 70.0)
	var dc := RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var tri := 0
	var nn: Array = m.find_children("*", "MeshInstance3D", true, false)
	for q in nn:
		tri += (q as MeshInstance3D).mesh.get_faces().size() / 3
	print("NETZE %d, Dreiecke %d%s (im Blick der Roboterkamera %d gezeichnet)" % [nn.size(), tri, " lite" if Quality.lite() else "", dc])
	await laufen(Vector3(0.45, 0, 0), 4.0)
	var n := 0
	while not (b.phase == "ss" and b.t > 0.44 and b.stand_s == -1) and n < 400:      # the near leg swung far forward
		await laufen(Vector3(0.45, 0, 0), 0.0)
		n += 1
	o = _ort()
	print("GEHT: Weg %.2f m, umgefallen %s" % [o.x, b.umgefallen])
	await bild("geht", o + Vector3(2.7, 1.30, 4.2), o + Vector3(0.05, 0.90, 0))
	# far bent, the picture only (all bodies placed by hand)
	for s in ["l", "r"]:
		for e in [["hy", 95.0 if s == "r" else 20.0], ["kn", -120.0 if s == "r" else -70.0], ["fk", 20.0], ["hx", 15.0], ["el", 120.0 if s == "r" else 60.0], ["sk", 70.0 if s == "r" else -30.0], ["sx", 35.0]]:
			m.set_target(str(e[0]) + s, float(e[1]))
	m.set_target("tk", -45.0)
	m.set_target("tz", 25.0)
	m.set_target("ah", 30.0)
	m.set_target("ay", -35.0)
	m.place(true)
	o = _ort()
	await bild("beuge", o + Vector3(3.2, 1.3, 3.4), o + Vector3(0.1, 0.70, 0))
	await bild("beuge2", o + Vector3(-3.0, 1.0, 3.6), o + Vector3(0.1, 0.70, 0))
	m.collide = {m.rumpf: true, m.bein[1]["bi"][2]: true}
	m._paint()
	await bild("rot", o + Vector3(3.2, 1.3, 3.4), o + Vector3(0.1, 0.70, 0))
	m.free()
	quit(0)


func _ort() -> Vector3:
	var o: Vector3 = m.frame_of(m.becken).origin
	return Vector3(o.x, 0, o.z)


func laufen(v: Vector3, sek: float) -> void:
	"""real physics; v = forward, turning, sideways"""
	RenderingServer.render_loop_enabled = false                # (nothing is drawn while he walks: much faster; needs --fixed-fps)
	for i in maxi(1, int(sek * 120.0)):
		await physics_frame
		b.gehen = v != Vector3.ZERO
		b.soll_v = (b.soll_v as Vector3).move_toward(v, 0.5 / 120.0)
		b.step(1.0 / 120.0)
		m.step(1.0 / 120.0)


func folge(name: String, space: RID) -> void:
	"""real physics; pictures at these moments (s after the start; running: after 4 s, about one double step)"""
	var zeiten: Array = {"rennt": [4.0, 4.07, 4.14, 4.21, 4.28, 4.35, 4.42, 4.49], "springt": [0.9, 1.25, 1.38, 1.48, 1.6, 1.72, 1.9, 2.6], "rolle": [0.5, 0.9, 1.15, 1.45, 1.75, 2.1, 2.6, 4.5],
			"salto": [0.75, 1.0, 1.15, 1.35, 1.55, 1.75, 1.95, 3.5]}[name]
	m = M.new()
	welt.add_child(m)
	m.space_rid = space
	m.set_power(name == "salto")
	m.build(Transform3D())
	b = B.new(m)
	b.stell_auf()
	await laufen(Vector3.ZERO, 1.0)
	var a = RENNEN.new(m) if name == "rennt" else SPRUNG.new(m) if name == "springt" else KUNST.new(m)
	var ok = true
	if name == "rennt":
		a.start(b)
		a.soll_v = Vector3(2.5, 0, 0)
	elif name == "springt":
		ok = a.start(1.0, 0.15)
	else:
		ok = a.start(name)
	if not ok:
		print("FEHLER: %s beginnt nicht: %s" % [name, a.grund])
	var alle := Image.create(380 * zeiten.size(), 560, false, Image.FORMAT_RGBA8)
	vp.size = Vector2i(380, 560)
	var t := 0.0
	var i := 0
	var neig := []
	while i < zeiten.size():
		RenderingServer.render_loop_enabled = false
		await physics_frame
		a.step(1.0 / 120.0)
		m.step(1.0 / 120.0)
		t += 1.0 / 120.0
		if name == "rennt" and t > 3.0:
			var x: Vector3 = m.frame_of(m.rumpf).basis.y
			neig.append(rad_to_deg(atan2(x.x, x.y)))
		if t < zeiten[i]:
			continue
		var c: Vector3 = m.com()
		cam.fov = 36.0 if name == "salto" else 30.0
		cam.global_position = Vector3(c.x, 1.15, 5.0)
		cam.look_at(Vector3(c.x, 1.05, 0))
		RenderingServer.render_loop_enabled = true
		paused = true
		PhysicsServer3D.set_active(false)
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await process_frame
		var q := vp.get_texture().get_image()
		q.convert(Image.FORMAT_RGBA8)
		alle.blit_rect(q, Rect2i(0, 0, 380, 560), Vector2i(380 * i, 0))
		PhysicsServer3D.set_active(true)
		paused = false
		print("  %s %.2f s: %s, Schwerpunkt %.2f m, Boden %s / %s" % [name, t, a.phase, c.y, m.fuss_kontakt(-1), m.fuss_kontakt(1)])
		i += 1
	if not neig.is_empty():
		print("  Rumpf beim Rennen: %.0f bis %.0f° nach vorne" % [neig.min(), neig.max()])
	alle.save_png(aus + name + ".png")
	print("BILD ", aus + name + ".png")
	vp.size = Vector2i(760, 900)
	m.free()


func bild(name: String, von: Vector3, ziel: Vector3, fov := 24.0) -> void:
	var nur := _arg("--nur")
	if nur != "" and not name in nur.split(","):
		return
	cam.fov = fov
	cam.near = 0.02
	cam.global_position = von
	cam.look_at(ziel)
	# the picture must not cost a physics step (he would not be balanced in it)
	RenderingServer.render_loop_enabled = true
	paused = true
	PhysicsServer3D.set_active(false)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await process_frame
	vp.get_texture().get_image().save_png(aus + name + ".png")
	print("BILD ", aus + name + ".png")
	PhysicsServer3D.set_active(true)
	paused = false
