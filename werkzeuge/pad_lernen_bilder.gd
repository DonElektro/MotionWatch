extends SceneTree
## Bilder von «Controller anlernen» und dem Testfenster (Nr. sim-71) unter Xvfb nach /tmp/pl_<name>.png.
const Pads = preload("res://scripts/pads.gd")
var main
func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()
func foto(n: String) -> void:
	RenderingServer.render_loop_enabled = true   # (needs --fixed-fps)
	for i in range(6):
		await process_frame
	root.get_texture().get_image().save_png("/tmp/pl_%s.png" % n)
	RenderingServer.render_loop_enabled = false
func _run() -> void:
	RenderingServer.render_loop_enabled = false
	main.news_popup = false
	await create_timer(3.0).timeout
	if main.news != null and main.news.visible:
		main.news.close(false)
	main.show_panel(false)
	Pads.probe = {3: {"guid": "05000000c20e00004011000001000000", "name": "Gamepad"}}
	main.padlernen.oeffnen()
	await foto("1")
	var f = main.padlernen.fenster
	f.beginne(3)
	await foto("2")
	for i in range(11):
		f.karte[["a", "b", "x", "y", "l1", "r1", "l2", "r2", "start", "lx", "ly"][i]] = {"t": "b", "i": i}
	f.schritt = f.SCHRITTE.size() - 1
	f._weiter()
	await foto("3")
	f.schliessen()
	main._pad_test()
	for b in [2, 5]:
		var e := InputEventJoypadButton.new()
		e.device = 3
		e.button_index = b
		e.pressed = true
		Input.parse_input_event(e)
	await foto("4")
	main.pad_gelernt = {}
	quit()
