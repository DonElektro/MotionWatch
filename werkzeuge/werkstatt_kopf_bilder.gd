extends SceneTree
## Kontrollbilder «Kopf bewegen» in «Bauen» (real-sim-werkstatt-kopf), ohne Fenster unter Xvfb:
##   cd simulator3d && HOME=<test-home> xvfb-run -s "-screen 0 1280x800x24" <godot> --path . -s "$PWD/../werkzeuge/werkstatt_kopf_bilder.gd" \
##       -- --aus <ordner/prefix_> [--sprache de]
## Schreibt <prefix>1_geschwenkt_geneigt.png (Pan +45°, Tilt +30°), 2_unten_links.png (Pan −60°, Tilt −50°), 3_haube_rot.png
## (Haube ein, Pan +12° = stösst an), 3b_… (dasselbe durchsichtig), 3c_schieber.png (Seitenleiste bei «Kopf bewegen»),
## 4_grundstellung.png (Haube ein, 0° / 0°).

var main
var out := "/tmp/werkstatt_kopf_"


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
	wk({"do": "case", "value": "v6"})
	wk({"do": "tab", "name": "uebersicht"})
	wk({"do": "view", "yaw": 150.0, "pitch": 18.0, "dist": 0.5})
	wk({"do": "kopf", "pan": 45, "tilt": 30})
	await shot("1_geschwenkt_geneigt")
	wk({"do": "kopf", "pan": -60, "tilt": -50})
	await shot("2_unten_links")
	wk({"do": "kopf_grund"})
	wk({"do": "haube", "id": "haube", "on": true})
	wk({"do": "kopf", "pan": 12, "tilt": 0})
	await shot("3_haube_rot")
	wk({"do": "xray", "on": true})
	await shot("3b_haube_rot_durchsichtig")
	wk({"do": "xray", "on": false})
	var box: Control = main.werkstatt.v6.kopf._ui["box"]          # the panel: scroll to «Kopf bewegen»
	var sc := box.get_parent().get_parent() as ScrollContainer
	if sc != null:
		sc.scroll_vertical = int(box.position.y) - 40
	await shot("3c_schieber")
	wk({"do": "kopf_grund"})
	await shot("4_grundstellung")
	wk({"do": "haube", "id": "haube", "on": false})
	wk({"do": "close"})
	quit(0)
