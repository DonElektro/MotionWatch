extends SceneTree
## Sieht MoveEye die Tiere von haeuser-3 nachts mit Infrarot so hell wie die Grundformen? Misst je Art und Farbschlag die mittlere
## Helligkeit (linear) aller Bildpunkte des Tiers, alt und neu, im selben Licht neben der Kamera, aus vier Richtungen. Unter Xvfb aus simulator3d/:
##   xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/tier_ir_bilder.gd" -- --no-update --no-tour --no-inhalte [--aus <prefix_>]
## Grenze: je Art ±10 %. Dazu: im Fenster des Spielers und ohne Infrarot ändert der Schalter keinen Bildpunkt. Exit 1 bei Fehlern.

const TierModell = preload("res://scripts/tier_modell.gd")
const Bib = preload("res://scripts/bib_objekte.gd")
const GRUND := Color(1, 0, 1)
const KOPF := 1 | 512                # Ebenen der Kopf-Kamera (main_kamera.gd)
const FENSTER := 1 | 128 | 256 | 512 # Ebenen des Fensters (main.gd view_cam)
var main
var vp: SubViewport
var cam: Camera3D
var li: SpotLight3D
var errs := 0


func _initialize() -> void:
	root.disable_3d = true
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bild() -> Image:
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(3):
		await RenderingServer.frame_post_draw
	var b := vp.get_texture().get_image()
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	return b


func _mittel(im: Image) -> Vector2:
	"""[Summe, Zahl] der Helligkeit (linear) aller Bildpunkte des Tiers"""
	var s := 0.0
	var n := 0
	for y in range(im.get_height()):
		for x in range(im.get_width()):
			var c := im.get_pixel(x, y)
			if c.r > 0.9 and c.b > 0.9 and c.g < 0.1:
				continue
			s += c.srgb_to_linear().get_luminance()
			n += 1
	return Vector2(s, n)


func _messen(hoehe: float, maske: int, name := "") -> float:
	cam.cull_mask = maske
	var g := Vector2.ZERO
	for r in range(4):
		var a := TAU * r / 4.0 + 0.5
		cam.look_at_from_position(Vector3(sin(a) * 8.0, 1.2, cos(a) * 8.0), Vector3(0, hoehe * 0.6, 0))
		li.global_transform = cam.global_transform
		var b := await _bild()
		g += _mittel(b)
		if r == 0 and name != "":
			b.save_png(name)
	return g.x / maxf(1.0, g.y)


func _run() -> void:
	await process_frame
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.auto_visitors = false
	main.set_grafik_mode("normal")
	load("res://scripts/flora.gd").modus = "normal"
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.size = Vector2i(320, 240)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = GRUND
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	vp.add_child(env)
	li = SpotLight3D.new()
	li.spot_range = 40.0
	li.spot_angle = 40.0
	li.spot_attenuation = 0.0
	li.light_energy = 1.0
	vp.add_child(li)
	cam = Camera3D.new()
	cam.fov = 24.0
	vp.add_child(cam)
	cam.current = true
	paused = true                                            # die Welt steht, gezeichnet wird nur das eine Bild
	for e in [["cow", 3], ["horse", 4], ["sheep", 2], ["ibex", 1], ["chamois", 1], ["lynx", 1], ["goat", 1], ["ibex weiss", 1]]:
		var k: String = (e[0] as String).split(" ")[0]
		var offen := range(e[1])
		for versuch in range(80):
			if offen.is_empty():
				break
			var v = main.spawn("sheep" if k == "goat" else k, Vector3(6, 0, -9), Vector3(6, 0, 30))
			v.set_process(false)
			var i: int = TierModell._variante(v, k) if e[1] > 1 else 0
			if not i in offen:
				v.free()
				continue
			offen.erase(i)
			var tm = v.get_node("tier_modell")
			if k == "goat":
				_anstrich(v, tm, Color(0.55, 0.42, 0.3))
				tm = TierModell.als(v, "goat")
			elif e[0] != k:
				_anstrich(v, tm, Color(0.96, 0.95, 0.91))
			tm.set_process(false)
			v.get_parent().remove_child(v)
			vp.add_child(v)
			v.global_transform = Transform3D.IDENTITY
			v.body_root.scale = Vector3.ONE
			tm._alt_stellen(true)
			var alt := await _messen(v.body_h, KOPF, _name(e[0], i, "alt"))
			tm._alt_stellen(false)
			await _pruefen("%s %d" % [e[0], i], alt, v.body_h, func(an: bool) -> void:
				tm._ir = an
				tm._ir_stellen(), _name(e[0], i, "neu"))
			v.free()
	for e in [["cow", "f2f0ea"], ["cow", "8a5a3a"], ["cow", "6a4a2a"], ["cow", "2a2420"], ["goat", ""], ["sheep", ""]]:
		var h := Node3D.new()
		main.add_child(h)
		var b = Bib.new(main, main.scenes, h)
		b.add(e[0], Vector3.ZERO, 0.0, {"col": e[1]} if e[1] != "" else {})
		main.remove_child(h)
		vp.add_child(h)
		var s = h.find_children("tier_stehend", "", true, false)[0]
		s.set_process(false)
		s._alt_stellen(true)
		var alt := await _messen(s.RUECKEN[e[0]], KOPF)
		s._alt_stellen(false)
		await _pruefen("Hof %s %s" % [e[0], e[1]], alt, s.RUECKEN[e[0]], func(an: bool) -> void: s._ir_stellen(an))
		h.free()
	print("TIERIR fertig: %d Fehler" % errs)
	quit(1 if errs > 0 else 0)


func _name(k: String, i: int, was: String) -> String:
	var a := OS.get_cmdline_user_args()
	var j := a.find("--aus")
	return "%s%s%d_%s.png" % [a[j + 1], k.replace(" ", "_"), i, was] if j >= 0 else ""


func _anstrich(v, tm, col: Color) -> void:
	"""wie bergtal.gd _recolor"""
	tm.faerben(col)
	for n in v.find_children("*", "MeshInstance3D", true, false):
		if n.layers == 1 and not tm.gehoert(n) and n.material_override is StandardMaterial3D:
			var o: Color = n.material_override.albedo_color
			var l := (o.r + o.g + o.b) / 3.0
			if l > 0.04:
				n.material_override = main.mat(col * clampf(0.6 + l, 0.6, 1.4))


func _pruefen(was: String, alt: float, hoehe: float, schalter: Callable, datei := "") -> void:
	var vorher := await _messen(hoehe, KOPF)
	cam.cull_mask = FENSTER
	var f0 := await _bild()
	schalter.call(true)
	var neu := await _messen(hoehe, KOPF, datei)
	cam.cull_mask = FENSTER
	var f1 := await _bild()
	schalter.call(false)
	cam.cull_mask = KOPF
	var gut := absf(neu / alt - 1.0) <= 0.10
	var fenster := f0.get_data() == f1.get_data()
	if not gut or not fenster:
		errs += 1
	print("TIERIR %s %s: alt %.3f, bisher neu %.3f (%+.0f %%), jetzt %.3f (%+.0f %%), Fenster %s" % ["ok" if gut and fenster else "FEHLER", was, alt,
			vorher, (vorher / alt - 1.0) * 100.0, neu, (neu / alt - 1.0) * 100.0, "gleich" if fenster else "ANDERS"])
