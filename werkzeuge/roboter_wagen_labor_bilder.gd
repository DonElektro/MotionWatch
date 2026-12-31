extends SceneTree
## Bilder vom Wanderwagen im echten Labor (Nr. robi-4): Bedienfeld in Handy- und Laptop-Breite, zwei Fahrten. Nur das Labor (labor.tscn):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1400x900x24" <godot> --rendering-driver opengl3 --fixed-fps 30 \
##     --path . -s "$PWD/../werkzeuge/roboter_wagen_labor_bilder.gd" -- --aus /tmp/wl_ [--nur handy,laptop,fahrt] [--sprache fr]

const T = preload("res://scripts/i18n.gd")

var lab
var aus := "/tmp/wl_"


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	aus = _arg("--aus", aus)
	_run.call_deferred()


func wait(s: float) -> void:
	RenderingServer.render_loop_enabled = false              # (needs --fixed-fps: only the frames before a picture are drawn)
	await create_timer(s).timeout
	RenderingServer.render_loop_enabled = true


func bild(name: String) -> void:
	for i in 6:
		await process_frame
	root.get_viewport().get_texture().get_image().save_png(aus + name + ".png")
	print("BILD ", name)


func oeffnen(gr: Vector2i, finger: bool) -> void:
	root.size = gr
	lab.control({"do": "open", "variante": "wagen"})
	lab.touch = finger
	lab.menue.finger(lab.win)
	await wait(0.6)
	lab.set_panel(true)


func seiten(k: String) -> void:
	lab.set_tab("fahren")
	await wait(0.3)
	await bild(k + "_1_start")
	lab.set_tab("fz_modus")
	lab.fz_seiten.modus_waehlen("mitfahren")
	await wait(0.3)
	await bild(k + "_2_abgelehnt")
	lab.fz_seiten._helfen("modus")
	await wait(0.8)
	lab.fz_seiten.modus_waehlen("mitfahren")
	await wait(9.0)
	await bild(k + "_3_mitfahren")
	lab.fz_seiten.modus_waehlen("buegel")
	await wait(10.0)
	lab.set_shape("gangart", 1.0)
	await wait(0.3)
	await bild(k + "_4_buegel")
	lab.fz_seiten.modus_waehlen("ziehen")
	await wait(9.0)
	lab.set_tab("fz_aufbau")
	lab.fz_seiten.zelt_um()
	await wait(0.3)
	await bild(k + "_5_zelt_abgelehnt")
	lab.fz_seiten._helfen("zelt")
	lab.fz_seiten.zelt_um()
	lab.fz_seiten.mast_waehlen(1)
	lab.set_shape("camping", 1.0)
	lab.set_shape("licht", 2.0)
	await wait(12.0)
	await bild(k + "_6_zelt_mast")
	lab.menue.info_um()
	await bild(k + "_7_info")
	lab.menue.info_um()
	lab.set_panel(false)
	await wait(0.3)
	await bild(k + "_8_welt")
	lab.model.aufbau.setze("zelt", 0)
	lab.set_panel(true)


func _run() -> void:
	if _arg("--sprache") != "":
		T.set_lang(_arg("--sprache"))
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	var nur := _arg("--nur", "handy,laptop,fahrt").split(",")
	if "handy" in nur:
		await oeffnen(Vector2i(390, 844), true)
		await seiten("handy")
	if "laptop" in nur:
		lab.control({"do": "close"})
		DirAccess.remove_absolute(ProjectSettings.globalize_path("user://roboter_labor.json"))
		lab._store = {}
		await oeffnen(Vector2i(1280, 720), false)
		await seiten("laptop")
	if "fahrt" in nur:
		await oeffnen(Vector2i(1280, 720), false)
		lab.model.aufbau.setze("zelt", 0)
		lab.set_shape("last", 20.0)
		lab.set_shape("mast", 0.0)
		await wait(1.0)
		lab.model.place(true)
		lab.model.set_feststell(false)
		lab.set_shape("licht", 2.0)
		lab.set_tab("fz_modus")
		for e in [["mitfahren", "gras"], ["buegel", "kies"]]:
			print(lab.model.set_modus(e[0], true))
			lab.set_shape("gangart", 1.0)
			lab.control({"do": "hinstellen", "ort": e[1]})
			await wait(0.5)
			lab.yaw = -40.0 if e[0] == "mitfahren" else -70.0
			lab.pitch = 12.0
			lab.dist = 3.0 if e[0] == "mitfahren" else 4.2
			lab.control({"do": "fahren", "drive": 1.0})
			await wait(5.0)
			await bild("fahrt_" + str(e[0]))
			lab.control({"do": "stop"})
			await wait(6.0)
	quit()
