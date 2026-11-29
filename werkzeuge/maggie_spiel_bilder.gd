extends SceneTree
## Bilder «Maggie und der Bergkristall» wie das erste Spiel (Besitzer 29.11.2026): Region Herbst, schlanker Bildschirm,
## Maggie steuern, Hilfe ohne Fortschritt. Unter Xvfb:
##   cd simulator3d && HOME=<test-home> xvfb-run -s "-screen 0 1920x1920x24" <godot> --path . -s "$PWD/../werkzeuge/maggie_spiel_bilder.gd" \
##       -- --no-update --no-tour --aus <ordner/prefix_> [--handy]
## --handy: 390 × 844 Punkte mit Faktor 2 (780 × 1688 Pixel), sonst PC 1280 × 720.

var main
var out := "/tmp/maggie_"
var handy := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1]
	handy = "--handy" in args
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bild(name: String) -> void:
	await process_frame
	await process_frame
	var img := root.get_texture().get_image()
	img.save_png(out + name + ".png")
	print("BILD ", out + name + ".png ", img.get_size())


func _knopf(n: Node, text: String) -> Button:
	if n is Button and (n as Button).text == text:
		return n
	for c in n.get_children():
		var b := _knopf(c, text)
		if b != null:
			return b
	return null


func _lauf() -> void:
	if handy:
		DisplayServer.window_set_size(Vector2i(780, 1688))
		root.content_scale_factor = 2.0
	else:
		DisplayServer.window_set_size(Vector2i(1280, 720))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	for i in range(90):
		await process_frame
	await _warte(1.5)
	if main.news != null and main.news.visible:
		main.news.close(false)
	await _bild("start")
	var st = main.maggie
	st.control({"do": "reset"})
	st.control({"do": "region", "id": "herbst"})
	var t0 := Time.get_ticks_msec()
	while str(st.phase) != "region" and Time.get_ticks_msec() - t0 < 120000:
		await _warte(0.25)
	await _warte(2.0)
	for i in range(3):                                     # die Karte zur Etappe: «Los!»
		var los := _knopf(st._card, load("res://scripts/i18n.gd").t("Los!")) if st._card != null and is_instance_valid(st._card) else null
		if los == null:
			break
		los.pressed.emit()
		await _warte(12.0)
	await _warte(2.0)
	st.control({"do": "kamera", "yaw": 200.0, "pitch": 0.35, "dist": 6.5})
	await _warte(1.0)
	await _bild("region")
	var sp = st.get_node_or_null("maggie_spiel")
	if sp != null:
		var t1 := Time.get_ticks_msec()
		while not (str(st.phase) == "region" and st._hud.visible) and Time.get_ticks_msec() - t1 < 60000:
			await _warte(0.25)
		print("WECHSEL ", sp.wechsel(true), " ", sp.log_.slice(-2))
		for k in range(40):
			sp.test_mv = Vector2(1, 0)
			await _warte(0.05)
		sp.test_mv = Vector2.ZERO
		await _warte(1.0)
		await _bild("maggie_gesteuert")
		sp.wechsel(false)
		sp.hilfe_jetzt(1)
		await _warte(0.6)
		await _bild("hilfe")
		st.control({"do": "pause"})
		await _warte(0.5)
		await _bild("pause")
	st.control({"do": "stop"})
	await _warte(1.0)
	quit(0)
