extends SceneTree
## Bilder vom Wanderwagen, Schritt 2 (Mitfahren, Zugbügel, Umbau), kleine Welt ohne Labor, echte Physik:
##   cd simulator3d && HOME=<test-home> flock /tmp/godot_render.lock xvfb-run -a -s "-screen 0 800x600x24" <godot> --rendering-driver opengl3 \
##     --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_wagen_fahren_bilder.gd" -- --aus /tmp/wagen_ [--nur sitzt,umbau]
## Gruppen: sitzt (schräg, Seite, vorne, hinten, Füsse), lenkt, hang, umbau (Bildfolge), buegel (Gehen, Joggen, Inlineskates), schritte
## (Bildfolge Joggen und Gehen)

const WG = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const WB = preload("res://scripts/roboter_fahrzeug_wagen_bewegung.gd")
const DT := 1.0 / 120.0

var vp: SubViewport
var cam: Camera3D
var welt: Node3D
var boden: StaticBody3D
var aus := "/tmp/wagen_"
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


func _bauen() -> void:
	vp = SubViewport.new()
	vp.size = Vector2i(900, 700)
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
	e.ambient_light_energy = 0.45
	we.environment = e
	welt.add_child(we)
	var li := DirectionalLight3D.new()
	li.rotation_degrees = Vector3(-48, 40, 0)
	li.light_energy = 0.7
	li.shadow_enabled = true
	li.directional_shadow_max_distance = 14.0
	welt.add_child(li)
	cam = Camera3D.new()
	vp.add_child(cam)
	cam.current = true
	boden = StaticBody3D.new()
	boden.collision_layer = 1
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("#8c8168")
	for i in range(-1, 6):
		var bs := BoxShape3D.new()
		bs.size = Vector3(20, 1, 20)
		var cs := CollisionShape3D.new()
		cs.shape = bs
		cs.position = Vector3(i * 20.0, -0.5, 0)
		boden.add_child(cs)
		var bm := BoxMesh.new()
		bm.size = bs.size
		var mi := MeshInstance3D.new()
		mi.mesh = bm
		mi.material_override = mt
		mi.position = cs.position
		boden.add_child(mi)
	welt.add_child(boden)


func neu(modus: String, last := 35.0) -> void:
	if m != null:
		m.free()
	m = WG.new()
	m.setze_art("wagen")
	m.set_param("last", last)
	welt.add_child(m)
	m.space_rid = welt.get_world_3d().space
	b = WB.new()
	b.m = m
	m.build(boden.transform, {})
	if modus != "ziehen":
		m.set_modus(modus, true)
	await fahr(0.5)


func fahr(s: float, v := 0.0, z := 0.0) -> void:
	RenderingServer.render_loop_enabled = false
	for i in int(round(s / DT)):
		await physics_frame
		b.cmd = Vector3(0, v, z)
		b.step(DT)
		m.step(DT)


func _aufnehmen(von: Vector3, ziel: Vector3, fov: float) -> Image:
	"""von / ziel im Rahmen des Wagens (Mitte, Boden)"""
	var x: Transform3D = m.body_xf()
	var o: Vector3 = x.origin - x.basis.y * m.h_mitte
	cam.fov = fov
	cam.near = 0.02
	cam.global_position = o + x.basis * von
	cam.look_at(o + x.basis * ziel)
	RenderingServer.render_loop_enabled = true
	paused = true
	PhysicsServer3D.set_active(false)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await process_frame
	var im := vp.get_texture().get_image()
	im.convert(Image.FORMAT_RGBA8)
	PhysicsServer3D.set_active(true)
	paused = false
	return im


func bild(name: String, von: Vector3, ziel: Vector3, fov := 26.0) -> void:
	(await _aufnehmen(von, ziel, fov)).save_png(aus + name + ".png")
	print("BILD ", aus + name + ".png")


func folge(name: String, zahl: int, zeile: int, je: Callable, von: Vector3, ziel: Vector3, fov := 26.0) -> void:
	vp.size = Vector2i(480, 420)
	var alle := Image.create(480 * zeile, 420 * ceili(float(zahl) / zeile), false, Image.FORMAT_RGBA8)
	for i in zahl:
		await je.call(i)
		alle.blit_rect(await _aufnehmen(von, ziel, fov), Rect2i(0, 0, 480, 420), Vector2i(480 * (i % zeile), 420 * (i / zeile)))
	alle.save_png(aus + name + ".png")
	print("BILD ", aus + name + ".png")
	vp.size = Vector2i(900, 700)


func _run() -> void:
	_bauen()
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	await physics_frame
	var nur := Array(_arg("--nur").split(",", false))
	var will := func(k: String) -> bool: return nur.is_empty() or k in nur
	if will.call("sitzt"):
		await neu("mitfahren")
		await fahr(4.0, 1.0)
		await bild("sitzt", Vector3(3.6, 1.7, 3.4), Vector3(0.1, 0.75, 0))
		await bild("seite", Vector3(0.1, 0.9, 5.0), Vector3(0.1, 0.8, 0))
		await bild("vorne", Vector3(5.0, 1.2, 0), Vector3(0, 0.75, 0))
		await bild("hinten", Vector3(-3.8, 1.8, 2.6), Vector3(0, 0.75, 0))
		await bild("fuss", Vector3(1.9, 0.75, 1.5), Vector3(0.45, 0.35, 0.1), 30.0)
		await bild("scheibe", Vector3(1.15, 0.35, -0.75), Vector3(0.6, 0.18, 0), 30.0)
		await bild("unten", Vector3(1.6, 0.06, 1.3), Vector3(0.4, 0.3, 0), 36.0)
	if will.call("lenkt"):
		await neu("mitfahren")
		await fahr(2.0, 0.2, 1.0)
		await bild("lenkt_oben", Vector3(1.2, 4.4, 0.6), Vector3(0.2, 0.5, 0))
		await bild("lenkt", Vector3(3.4, 1.4, 2.6), Vector3(0.15, 0.7, 0))
	if will.call("hang"):
		boden.rotation_degrees = Vector3(0, 0, 11.0)
		await neu("mitfahren")
		await fahr(3.0, 1.0)
		await bild("hang", Vector3(0.1, 0.9, 5.2), Vector3(0.1, 0.85, 0))
		boden.rotation_degrees = Vector3.ZERO
	if will.call("umbau"):
		await neu("ziehen")
		m.set_modus("mitfahren")
		await folge("umbau", 16, 4, func(i): await fahr(0.42 if i > 0 else 0.1), Vector3(3.6, 1.5, 4.6), Vector3(0.6, 0.7, 0.2), 32.0)
		await fahr(1.0)
		m.set_modus("buegel")
		await folge("umbau2", 12, 4, func(_i): await fahr(0.40), Vector3(-3.4, 1.5, 4.8), Vector3(-0.4, 0.7, 0.2), 32.0)
	if will.call("aufsteigen"):
		await neu("ziehen")
		m.set_modus("mitfahren")
		while m.fahrt.stufen.size() > 2:
			await fahr(DT * 1.01)
		await folge("aufsteigen", 8, 4, func(_i): await fahr(0.15), Vector3(4.0, 1.4, 3.4), Vector3(0.0, 0.8, 0.1), 24.0)
	if will.call("buegel"):
		for e in [["gehen", 6.0], ["joggen", 8.0], ["skates", 10.0]]:
			await neu("buegel", 70.0)
			m.set_gangart(e[0])
			await fahr(e[1], 1.0)
			await bild("buegel_" + e[0], Vector3(1.6, 1.5, 5.0), Vector3(-0.6, 0.85, 0), 30.0)
			if e[0] == "skates":
				await fahr(2.0, 1.0, 0.7)
				await bild("buegel_kurve", Vector3(-3.6, 2.4, 3.6), Vector3(-0.6, 0.7, 0), 30.0)
	if will.call("schritte"):
		for e in [["gehen", 5.0, 0.11], ["joggen", 7.0, 0.09]]:
			await neu("buegel")
			m.set_gangart(e[0])
			await fahr(e[1], 1.0)
			await folge("schritte_" + e[0], 8, 4, func(_i): await fahr(e[2], 1.0), Vector3(-1.0, 0.9, 4.6), Vector3(-1.1, 0.85, 0), 28.0)
	m.free()
	quit(0)
