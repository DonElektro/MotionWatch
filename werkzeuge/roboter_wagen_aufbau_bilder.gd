extends SceneTree
## Bilder «Wanderwagen: Zelt, Licht, Mast» (Nr. robi-4, Punkte 3 bis 5), mit Bild (Xvfb), eigene kleine Welt ohne Labor-Fenster:
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 800x600x24" <godot> --rendering-driver opengl3 --fixed-fps 60 --path . \
##     -s "$PWD/../werkzeuge/roboter_wagen_aufbau_bilder.gd" -- --aus /tmp/aufbau_ [--nur zu,ablauf,zelt_tag] [--lite]
## Ansichten: zu (eingepackt), ablauf (acht Momente des Aufbaus), zelt_tag, zelt_hinten, zelt_eingang, stuetze, hang, zelt_nacht, licht_vorne, licht_hinten,
## licht_rueck, licht_brems, mast1, mast2 (mit Kamerabild im Bild), mast_zelt, mast_kopf, mitfahren, buegel. Die gehende Figur (1.75 m) steht als Massstab daneben.

const WAGEN = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const WANDERER = preload("res://scripts/roboter_fahrzeug_wanderer.gd")
const Quality = preload("res://scripts/quality.gd")

var vp: SubViewport
var cam: Camera3D
var welt: Node3D
var env: Environment
var sonne: DirectionalLight3D
var m
var figur: Node3D
var aus := "/tmp/aufbau_"
var nur := []


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	aus = _arg("--aus", aus)
	nur = Array(_arg("--nur").split(",", false))
	Quality.set_lite("--lite" in OS.get_cmdline_user_args())
	root.disable_3d = true
	_run.call_deferred()


func will(n: String) -> bool:
	return nur.is_empty() or n in nur


func _welt_bauen() -> void:
	vp = SubViewport.new()
	vp.size = Vector2i(1100, 760)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.positional_shadow_atlas_size = 2048
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	welt.add_child(we)
	sonne = DirectionalLight3D.new()
	sonne.rotation_degrees = Vector3(-48, 40, 0)
	sonne.shadow_enabled = true
	sonne.directional_shadow_max_distance = 14.0
	welt.add_child(sonne)
	cam = Camera3D.new()
	cam.fov = 42.0
	vp.add_child(cam)
	cam.current = true
	_platte(Vector3(60, 1, 60), Transform3D(Basis(), Vector3(0, -0.5, 0)))
	for e in [Vector3(7.0, 0.5, -3.0), Vector3(9.0, 0.4, 2.5), Vector3(-6.0, 0.6, -5.0), Vector3(5.0, 0.35, 4.0)]:      # something for the lamps and the camera
		_platte(Vector3(0.9, e.y * 2.0, 0.9), Transform3D(Basis(Vector3.UP, e.x), Vector3(e.x, e.y * 0.6, e.z)), Color("#8f8a80"))


func _platte(gr: Vector3, xf: Transform3D, col := Color("#6f7d4f")) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = gr
	cs.shape = bs
	sb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = gr
	mi.mesh = bm
	var mt := StandardMaterial3D.new()
	mt.albedo_color = col
	mt.roughness = 1.0
	mi.material_override = mt
	sb.add_child(mi)
	sb.transform = xf
	sb.set_meta("boden", "gras")
	welt.add_child(sb)
	return sb


func tag(on: bool) -> void:
	if m != null:
		m.aufbau.setze("dunkel", 0 if on else 1)
	env.background_color = Color("#cfdce6") if on else Color("#0a0e16")
	env.ambient_light_color = Color("#cfdbe6") if on else Color("#5a6a90")
	env.ambient_light_energy = 0.35 if on else 0.10
	sonne.light_energy = 0.5 if on else 0.05
	sonne.light_color = Color("#fff4e2") if on else Color("#9db4e8")


func sek(s: float) -> void:
	for i in int(s * 120.0):
		await physics_frame
		m.step(1.0 / 120.0)


func bild(name: String, von: Vector3, nach: Vector3, klein := false) -> void:
	cam.look_at_from_position(von, nach, Vector3.UP)
	var tr: TextureRect = null
	if klein:
		tr = TextureRect.new()
		vp.add_child(tr)
		tr.position = Vector2(760, 560)
		tr.texture = m.aufbau.mast.bild(tr)
		await sek(0.2)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await RenderingServer.frame_post_draw
	if tr != null:                                         # (the small picture is drawn into the big one a frame later)
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(aus + name + ".png")
	print("BILD ", aus, name, ".png")
	if tr != null:
		tr.free()
		m.aufbau.mast.bild_weg()


func neu(xf := Transform3D()) -> void:
	m.root_xf = xf
	m.place(true)
	m.set_feststell(true)
	await sek(1.0)


func stelle(name: String, w) -> void:
	if not m.aufbau.setze(name, w):
		print("ABGELEHNT ", name, ": ", m.aufbau.grund())


func zelt_auf() -> void:
	stelle("zelt", 1)
	for i in 100:
		await sek(0.1)
		if m.aufbau.zelt.steht():
			break
	if m.figur != null:                                    # the hiker steps aside: the scale
		m.fig_pos = Vector3(-0.2, 0, 1.35)
		m.fig_yaw = 0.3
		m._figur_bild()


func _run() -> void:
	_welt_bauen()
	tag(true)
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	await physics_frame
	m = WAGEN.new()
	m.setze_art("wagen")
	m.set_param("last", 35.0)
	welt.add_child(m)
	m.space_rid = welt.get_world_3d().space
	m.build(Transform3D())
	await neu()
	var vorne := Vector3(3.6, 1.9, 3.6)
	var o := Vector3(0, 0.75, 0)
	if will("zu"):
		await bild("zu", vorne, Vector3(0.7, 0.75, 0))
	if will("ablauf"):
		var teile := []
		stelle("zelt", 1)
		vp.size = Vector2i(560, 420)
		for i in 8:
			await sek([0.75, 0.55, 0.75, 0.75, 1.1, 1.4, 0.75, 1.6][i])
			await bild("ablauf_%d" % i, Vector3(1.6, 1.7, 3.9), Vector3(0.4, 0.7, 0))
			teile.append(Image.load_from_file(aus + "ablauf_%d.png" % i))
			DirAccess.remove_absolute(aus + "ablauf_%d.png" % i)
		var ganz := Image.create(560 * 4, 840, false, teile[0].get_format())
		for i in 8:
			ganz.blit_rect(teile[i], Rect2i(0, 0, 560, 420), Vector2i(560 * (i % 4), 420 * (i / 4)))
		ganz.save_png(aus + "ablauf.png")
		vp.size = Vector2i(1100, 760)
		await neu()
	await zelt_auf()
	for e in [["zelt_tag", vorne, o], ["zelt_seite", Vector3(0, 1.1, 5.0), o], ["zelt_hinten", Vector3(-3.4, 1.7, -3.2), o], ["zelt_eingang", Vector3(0.5, 1.5, 2.3), Vector3(0.1, 0.95, 0)], ["stuetze", Vector3(1.9, 0.75, 1.3), Vector3(0.85, 0.35, 0.1)]]:
		if will(e[0]):
			await bild(e[0], e[1], e[2])
	if will("zelt_nacht"):
		tag(false)
		stelle("camping", 1)
		await sek(0.1)
		await bild("zelt_nacht", vorne, o)
		stelle("camping", 0)
		tag(true)
	if will("mast_zelt"):
		stelle("mast", 2)
		await sek(0.5)
		await bild("mast_zelt", Vector3(3.8, 2.0, 4.0), Vector3(0, 1.15, 0), true)
		stelle("mast", 0)
	if will("hang"):
		var B := Basis(Vector3.BACK, deg_to_rad(8.0)) * Basis(Vector3.RIGHT, deg_to_rad(4.0))
		var pl := _platte(Vector3(7, 0.2, 5), Transform3D(B, Vector3(0, 0.55, 0)))
		await neu(Transform3D(B, Vector3(0, 0.55, 0) + B.y * 0.1))
		stelle("zelt", 1)
		await sek(9.5)
		await bild("hang", Vector3(1.2, 1.5, 5.2), Vector3(0, 1.1, 0))
		pl.free()
	await neu()
	m.aufbau.zelt.einpacken()
	await neu()
	tag(false)
	stelle("licht", "ein")
	for e in [["licht_vorne", Vector3(3.4, 1.5, 2.6), 1, false], ["licht_hinten", Vector3(-3.0, 1.4, 2.6), 1, false], ["licht_rueck", Vector3(-3.4, 1.5, 2.6), -1, false], ["licht_brems", Vector3(-3.0, 1.4, 2.6), 1, true]]:
		if will(e[0]):
			await sek(0.1)
			var li = m.aufbau.licht
			li.vorne = e[2]
			li.brems = e[3]
			if e[3]:
				li.blink = 1
				li.blink_hell = true
			li.bild()
			await bild(e[0], e[1], Vector3(0.4, 0.6, 0))
			li.vorne = 1
			li.blink = 0
	tag(true)
	stelle("licht", "aus")
	for s in [1, 2]:
		if will("mast%d" % s):
			stelle("mast", s)
			await sek(0.3)
			await bild("mast%d" % s, Vector3(3.6, 2.0, 4.2), Vector3(0.6, 1.1, 0), true)
	if will("mast_kopf"):
		stelle("mast", 1)
		stelle("neige", -20)
		stelle("schwenk", -40)
		await sek(0.2)
		await bild("mast_kopf", Vector3(0.35, 1.85, 1.1), Vector3(-0.46, 1.5, 0.33))
	for mo in ["mitfahren", "buegel"]:                     # with the other two ways to move
		if will(mo):
			stelle("mast", 1)
			stelle("licht", "ein")
			m.set_feststell(false)
			print(mo, " ", m.set_modus(mo, true))
			m.set_feststell(true)
			await sek(1.0)
			await bild(mo, Vector3(3.4, 1.9, 3.8), Vector3(-0.1, 0.9, 0))
			await bild(mo + "_hinten", Vector3(-3.4, 1.6, 2.6), Vector3(0, 0.8, 0))
			m.set_modus("ziehen", true)
	quit(0)
