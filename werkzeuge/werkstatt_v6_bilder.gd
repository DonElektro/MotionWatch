extends SceneTree
## Bilder «Bauen» mit Gehäuse v6 Beta im Simulator (mw-werkstatt-v6-beta), ohne Fenster unter Xvfb:
##   cd simulator3d && HOME=<test-home> xvfb-run -s "-screen 0 1280x800x24" <godot> --path . -s "$PWD/../werkzeuge/werkstatt_v6_bilder.gd" \
##       -- --aus <ordner/prefix_> [--sprache de]
## Schreibt <prefix>1_standard_5-4.png, 2_v6_beta.png, 3_teil.png, 4_montage.png, 5_drucken.png, 6_einkauf.png.

var main
var out := "/tmp/werkstatt_v6_"


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1]
	i = args.find("--sprache")
	if i >= 0:
		load("res://scripts/i18n.gd").set_lang(args[i + 1])
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func shot(name: String) -> void:
	await wait(0.8)
	await process_frame
	await process_frame
	var img := root.get_viewport().get_texture().get_image()
	img.save_png(out + name + ".png")
	print("Bild: ", out + name + ".png")


func wk(d: Dictionary) -> Dictionary:
	d["action"] = "werkstatt"
	return main.control(d)


func _run() -> void:
	await wait(4.0)
	wk({"do": "case", "value": "v5"})
	wk({"do": "tab", "name": "uebersicht"})
	await shot("1_standard_5-4")
	wk({"do": "case", "value": "v6"})
	await shot("2_v6_beta")
	wk({"do": "pick", "id": "head"})
	await shot("3_teil")
	wk({"do": "tab", "name": "montage"})
	wk({"do": "step", "n": 7})
	await shot("4_montage")
	wk({"do": "tab", "name": "drucken"})
	await shot("5_drucken")
	wk({"do": "tab", "name": "einkauf"})
	await shot("6_einkauf")
	wk({"do": "case", "value": "v5"})
	wk({"do": "close"})
	quit(0)
