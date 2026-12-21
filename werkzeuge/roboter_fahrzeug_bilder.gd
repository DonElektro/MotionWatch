extends SceneTree
## Bilder der Fahrzeuge im Roboter-Labor (Quad, Mover; Besitzer 21.12.2026 Nr. 46) und Bilder / s - mit Bild (Xvfb):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --resolution 1280x720 \
##     -s "$PWD/../werkzeuge/roboter_fahrzeug_bilder.gd" -- --no-update --no-tour --aus /tmp/fz_ [--lite]
## Schreibt <aus><name>.png, meldet «BILD <datei>» und «FPS <name> <Bilder/s>».

const Quality = preload("res://scripts/quality.gd")

var main
var lab
var aus := "/tmp/fz_"


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--aus")
	if i >= 0 and i + 1 < a.size():
		aus = a[i + 1]
	if "--lite" in a:
		Quality.set_lite(true)
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bild(name: String) -> void:
	await process_frame
	await process_frame
	var img := root.get_viewport().get_texture().get_image()
	var f := aus + name + ".png"
	img.save_png(f)
	print("BILD ", f)


func fps(name: String, s: float) -> void:
	var f0 := Engine.get_frames_drawn()
	var t0 := Time.get_ticks_msec()
	await wait(s)
	var r := float(Engine.get_frames_drawn() - f0) / ((Time.get_ticks_msec() - t0) / 1000.0)
	print("FPS %s %.1f" % [name, r])


func _run() -> void:
	await wait(3.0)
	for v in ["q4", "mover"]:
		main.control({"action": "roboter", "do": "open", "variante": v})
		lab = main.roboter
		await wait(1.5)
		lab.control({"do": "hinstellen", "ort": "fels"})
		lab.yaw = -55.0
		lab.pitch = 18.0
		lab.dist = 2.6
		await wait(1.0)
		await bild(v + "_steht")
		lab.control({"do": "tab", "value": "bauen"})
		await wait(0.4)
		await bild(v + "_bauen")
		lab.control({"do": "tab", "value": "messen"})
		lab.control({"do": "fahren", "name": "auto", "drive": 0.45})
		await fps(v + "_fahren", 4.0)
		await wait(4.0)
		await bild(v + "_stufe")
		lab.control({"do": "stop"})
		lab.control({"do": "hang", "grad": 25.0, "boden": "gras"})
		lab.control({"do": "hinstellen", "ort": "hang_quer"})
		lab.yaw = 20.0
		lab.dist = 4.0
		await wait(2.0)
		await bild(v + "_querhang")
		lab.control({"do": "tab", "value": "welt"})
		lab.control({"do": "hinstellen", "ort": "schlamm"})
		lab.control({"do": "param", "key": "asr", "value": 0.0})
		lab.control({"do": "fahren", "name": "allrad", "drive": 1.0, "turn": 0.4})
		await wait(1.2)
		await bild(v + "_schlamm")
		lab.control({"do": "param", "key": "asr", "value": 1.0})
		lab.control({"do": "stop"})
		lab.control({"do": "tab", "value": "fahren"})
		lab.control({"do": "view", "value": "oben"})
		await wait(0.5)
		await bild(v + "_oben")
		lab.control({"do": "view", "value": "frei"})
		lab.control({"do": "close"})
		await wait(0.5)
	quit(0)
