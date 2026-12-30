extends SceneTree
## Die zwei Bilder des Startbildschirms «Zwei Welten» (Nr. sim-70), aufgenommen in der Landschaft des Simulators (Bergtal):
##   abend: Abendrot, eine Figur mit Rucksack und Maggie · nacht: MoveEye wacht unter den Sternen.
##   cd simulator3d && HOME=<test-home> xvfb-run -s "-screen 0 1600x900x24" <godot> --fixed-fps 60 --resolution 1600x900 --path . \
##       -s "$PWD/../werkzeuge/startbild_bilder.gd" -- --no-update --no-tour --aus <ordner/> [--nur a1,n1] [--qual high]
## Braucht --fixed-fps 60: gezeichnet wird nur für die Aufnahme (RenderingServer.render_loop_enabled), sonst dauert es ohne Grafikkarte ewig.

# name: [figure (valley x, z), camera: distance, height, sideways, looking up by (°), sun away from the middle (°), sun height (°)]
const ABEND := {
	"a1": [[-790.0, 522.0], 4.6, 1.3, 1.3, 3.0, 12.0, 4.0],
	"a2": [[-20.0, 770.0], 4.6, 1.3, 1.3, 4.0, -12.0, 5.0],
	"a3": [[-512.0, 560.0], 4.6, 1.3, 1.3, 4.0, 10.0, 5.0],
	"a4": [[-420.0, -238.0], 4.6, 1.3, 1.3, 6.0, 12.0, 8.0],
	"a5": [[-142.0, -340.0], 4.6, 1.3, 1.3, 6.0, 12.0, 8.0],
	"a6": [[-810.0, -245.0], 4.6, 1.3, 1.3, 4.0, -12.0, 5.0],
	"a7": [[632.0, 460.0], 4.6, 1.3, 1.3, 4.0, 12.0, 5.0]}
# name: [MoveEye's place, hour, camera: distance, height, turn (°) against his view, visitor: distance, sideways]
const NACHT := {
	"n1": ["huette", 21.5, 2.6, 0.5, 150.0, 11.0, 2.0],
	"n2": ["pass", 21.5, 2.6, 0.5, 150.0, 11.0, 2.0],
	"n3": ["seeufer", 21.5, 2.6, 0.5, 150.0, 11.0, 2.0],
	"n4": ["gletschersee", 21.5, 2.6, 0.5, 150.0, 11.0, 2.0],
	"n5": ["biwak", 21.0, 2.6, 0.5, 210.0, 11.0, -2.0]}

var m
var aus := "/tmp/start_"
var nur := []
var kam: Camera3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	RenderingServer.render_loop_enabled = false
	root.canvas_cull_mask = 0                                # ohne Anzeigen, Texte und Knöpfe
	aus = _arg("--aus", aus)
	if _arg("--nur") != "":
		nur = Array(_arg("--nur").split(","))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	_lauf.call_deferred()


func _s(s: float) -> void:
	for i in int(s * 60.0):
		await process_frame


func bt():
	return m.scenes.data.get("bergtal", null)


func _foto(name: String) -> void:
	for l in root.find_children("*", "Label3D", true, false):
		l.visible = false                                    # (Namen der Gipfel, Schilder)
	RenderingServer.render_loop_enabled = true
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(aus + name + ".png")
	RenderingServer.render_loop_enabled = false
	print("BILD ", name, " ", Time.get_ticks_msec(), " sonne ", m.sun_pos(), " stunde %.2f" % m.hour())


func _lauf() -> void:
	await _s(3.0)
	m.eco_idle = false
	m.auto_perf = false
	m.news_popup = false
	if m.get("handy") != null and m.handy != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	m.control({"action": "set", "id": "auto", "value": false})
	m.control({"action": "set", "id": "bt_events", "value": false})
	for v in m.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m._set_speed(0.0)
	m.weather = "clear"
	m.season = "9"
	m.bt_spot = "huette"
	m.set_bt("bt_season", "herbst")
	m.set_scene("bergtal")
	for i in range(3000):
		await process_frame
		if bt() != null and bt().tal != null and is_instance_valid(bt().tal):
			break
	await _s(3.0)
	print("BEREIT ", Time.get_ticks_msec())
	kam = Camera3D.new()
	kam.far = m.view_cam.far
	kam.near = 0.05
	kam.fov = 55.0
	root.add_child(kam)
	m.explore.frei_erkunden()
	await _s(1.0)
	for k in ABEND:
		if nur.is_empty() or k in nur:
			await _abend(k, ABEND[k])
	for k in NACHT:
		if nur.is_empty() or k in nur:
			await _nacht(k, NACHT[k])
	print("FERTIG")
	quit(0)


func _sonne(hoehe: float) -> Vector3:
	"""the hour in the evening with the sun that high; -> the direction to it (flat)"""
	var h := 16.0
	while h < 22.0:
		m.set_hour(h)
		m._sun_cache = [-1.0, Vector2.ZERO]
		if m.sun_pos().x <= hoehe:
			break
		h += 0.05
	m._update_sky()
	var a := deg_to_rad(m.sun_pos().y)
	return Vector3(sin(a), 0, -cos(a))


func _abend(name: String, e: Array) -> void:
	var zur: Vector3 = _sonne(e[6]).rotated(Vector3.UP, deg_to_rad(float(e[5])))
	var p = m.explore.person
	var at: Vector3 = bt().WG(e[0][0], e[0][1])
	p.place(at)
	p.figur.setzen(at, atan2(-zur.x, -zur.z))
	p.hund.control({"befehl": "fuss"}) if p.get("hund") != null else null
	await _s(4.0)
	p.figur.setzen(p.figur.pos(), atan2(-zur.x, -zur.z))
	await _s(1.5)
	at = p.figur.pos()
	var quer := zur.cross(Vector3.UP)
	kam.global_position = at - zur * float(e[1]) + quer * float(e[3]) + Vector3.UP * float(e[2])
	kam.look_at(kam.global_position + zur + Vector3.UP * tan(deg_to_rad(float(e[4]))))
	if m.view_cam.environment != null:
		kam.environment = m.view_cam.environment
	kam.current = true
	var nah = bt().tal.get_node_or_null("boden_nah")
	if nah != null:
		nah.fill_now()
	await _s(1.0)
	kam.current = true
	await _foto(name)


func _nacht(name: String, e: Array) -> void:
	m.explore.stop() if m.explore.has_method("stop") else null
	if m.bt_spot != e[0]:
		m.set_scene_spot(e[0])
		await _s(4.0)
	m.set_hour(float(e[1]))
	m._sun_cache = [-1.0, Vector2.ZERO]
	m._update_sky()
	m.explore.frei_erkunden()
	await _s(1.0)
	var hd: Node3D = m.head
	var cam0: Camera3D = m.cams[0]
	var fw := -cam0.global_transform.basis.z
	fw.y = 0.0
	fw = fw.normalized()
	var q := fw.cross(Vector3.UP)
	var kopf := cam0.global_position
	var p = m.explore.person
	var at := kopf + fw * float(e[5]) + q * float(e[6])
	at.y = m.ground_y(at.x, at.z)
	p.place(at)
	p.figur.setzen(at, atan2(fw.x, fw.z) + 0.6)
	await _s(1.5)
	var von := fw.rotated(Vector3.UP, deg_to_rad(float(e[4])))
	kam.global_position = kopf + von * float(e[2]) + Vector3.UP * float(e[3])
	kam.look_at(kopf + fw * 3.0 + Vector3.UP * 0.5)
	if m.view_cam.environment != null:
		kam.environment = m.view_cam.environment
	kam.current = true
	print("KOPF ", hd.global_position, " kamera ", kopf, " figur ", at)
	await _s(0.5)
	kam.current = true
	await _foto(name)
