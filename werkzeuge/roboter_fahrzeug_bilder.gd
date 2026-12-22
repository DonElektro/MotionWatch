extends SceneTree
## Bilder der Fahrzeuge im Roboter-Labor (Quad, Mover, Wanderwagen; Besitzer 21.12.2026 Nr. 46) und Rechenzeit je Bild - mit Bild (Xvfb), nur
## das Labor (labor.tscn, ohne main.tscn: leicht und schnell):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --rendering-driver opengl3 --fixed-fps 20 \
##     --resolution 1280x720 --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_bilder.gd" -- --aus /tmp/fz_ [--lite] [--nur q4]
## Schreibt <aus><modell>_<name>.png («BILD <datei>») und «BILDER/S <modell> <gerechnete Bilder pro echte Sekunde>» (dazu der
## Vierbeiner als Vergleich).

const Quality = preload("res://scripts/quality.gd")

var lab
var aus := "/tmp/fz_"
var nur := ""


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--aus")
	if i >= 0 and i + 1 < a.size():
		aus = a[i + 1]
	i = a.find("--nur")
	if i >= 0 and i + 1 < a.size():
		nur = a[i + 1]
	if "--lite" in a:
		Quality.set_lite(true)
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func bild(name: String) -> void:
	for i in 6:
		await process_frame
	var f := aus + name + ".png"
	root.get_viewport().get_texture().get_image().save_png(f)
	print("BILD ", f)


func tempo(name: String) -> void:
	var t0 := Time.get_ticks_msec()
	for i in 40:
		await process_frame
	print("BILDER/S %s %.1f" % [name, 40000.0 / maxf(1.0, Time.get_ticks_msec() - t0)])


func _blick(yaw: float, pitch: float, dist: float, vor := 0.9) -> void:
	lab.follow = false
	lab.yaw = yaw
	lab.pitch = pitch
	lab.dist = dist
	lab.target = lab.model.com() + lab.model.body_xf().basis.x * vor + Vector3(0, 0.25, 0)


func _wagen() -> void:
	"""Wanderwagen (22.12.2026): von der Seite mit Figur, am Hang, Deckel offen, Bedienfeld «Messen»"""
	lab.control({"do": "open", "variante": "wagen"})
	await wait(0.5)
	lab.control({"do": "tab", "value": "fahren"})
	lab.control({"do": "hinstellen", "ort": "kies"})
	lab.control({"do": "fahren", "drive": 1.0})
	await wait(2.0)
	_blick(0.0, 8.0, 3.6)
	await bild("wagen_seite")
	lab.control({"do": "tab", "value": "messen"})
	lab.control({"do": "hang", "grad": 11.0, "boden": "gras"})
	lab.control({"do": "hinstellen", "ort": "hang"})
	lab.control({"do": "fahren", "drive": 1.0})
	await wait(5.6)
	_blick(-25.0, 12.0, 3.8)
	await bild("wagen_hang")
	lab.control({"do": "param", "key": "last", "value": 30.0})
	lab.control({"do": "tab", "value": "bauen"})
	await wait(1.0)
	lab.control({"do": "stop"})
	lab.control({"do": "hinstellen", "ort": "gras"})
	lab.control({"do": "deckel", "on": true})
	await wait(0.8)
	_blick(35.0, 32.0, 2.8, 0.3)
	await bild("wagen_deckel")
	lab.control({"do": "param", "key": "last", "value": 70.0})
	await wait(1.0)
	lab.control({"do": "hinstellen", "ort": "gras"})
	await wait(0.6)
	_blick(-150.0, 14.0, 3.2, 0.4)
	await bild("wagen_hinten")


func _run() -> void:
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	for v in ["q4", "mover"]:
		if nur != "" and nur != v:
			continue
		lab.control({"do": "open", "variante": v})
		await wait(0.5)
		lab.control({"do": "hinstellen", "ort": "fels"})
		lab.yaw = -55.0
		lab.dist = 2.4
		await wait(1.0)
		await bild(v + "_steht")
		lab.control({"do": "tab", "value": "bauen"})
		(lab._w["scroll"] as ScrollContainer).scroll_vertical = 520
		lab.control({"do": "fahren", "name": "auto", "drive": 0.45, "turn": 0.0})
		await tempo(v)
		await wait(2.6)
		await bild(v + "_stufe")
		lab.control({"do": "tab", "value": "messen"})
		lab.control({"do": "hang", "grad": 28.0, "boden": "gras"})
		lab.control({"do": "hinstellen", "ort": "hang_quer"})
		await wait(1.5)
		await bild(v + "_querhang")
		lab.control({"do": "tab", "value": "welt"})
		lab.control({"do": "hinstellen", "ort": "schlamm"})
		lab.control({"do": "param", "key": "asr", "value": 0.0})
		lab.control({"do": "fahren", "name": "allrad", "drive": 1.0, "turn": 0.4})
		await wait(0.8)
		lab.control({"do": "tab", "value": "messen"})
		await bild(v + "_schlamm")
		lab.control({"do": "param", "key": "asr", "value": 1.0})
		lab.control({"do": "stop"})
	if nur in ["", "wagen"]:
		await _wagen()
	if nur == "":
		lab.control({"do": "open", "variante": "k4"})
		await wait(0.5)
		lab.control({"do": "gang", "name": "trab", "drive": 1.0})
		await tempo("k4 (Vergleich)")
	quit(0)
