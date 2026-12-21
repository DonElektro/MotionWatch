extends SceneTree
## Sim 3.118.0: Stil «Klassisch / Apple» im Simulator (wie MoveEye Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_stil_test.gd" -- --no-update
##   Bilder (nicht headless): HOME=<test-home> xvfb-run -s "-screen 0 1280x800x24" <godot> --rendering-driver opengl3 --path . \
##       -s "$PWD/../werkzeuge/sim_stil_test.gd" -- --no-update --bilder /tmp/stil_apple
## Prüft: ab Werk Klassisch (Werte wie bisher), Wahl «Stil» unter System › Grafik gleich nach Hell / Dunkel / Rotlicht, im Einfach-
## Modus sichtbar; Apple: Theme (Knöpfe grau ohne Rahmen, Schrift Systemschrift, Schalter grün), Karten ohne Rahmen / rund 12,
## halbtransparentes Bedienfeld, Pfeil «›»; zurück auf Klassisch = genau die alten Werte; gespeichert (ui_stil); Texte in 5 Sprachen.
## Ende: «Stiltest OK» oder «SCRIPT ERROR: Stiltest: …» (Exit 0 / 1).

var main
var errs := []
var UI = preload("res://scripts/ui_style.gd")


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func ok(what: String, cond: bool) -> void:
	if not cond:
		errs.append(what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s).timeout


func _arg(k: String, d: String) -> String:
	var args := OS.get_cmdline_user_args()
	var i := args.find(k)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else d


func _card_box() -> StyleBoxFlat:
	"""the frame of the card «Verbindung» (fold_card with a symbol)"""
	var card: PanelContainer = main.conn_body.get_meta("card")
	return card.get_theme_stylebox("panel") as StyleBoxFlat


func _shot(name: String) -> void:
	var dir := _arg("--bilder", "")
	if dir == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(dir)
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(dir.path_join(name + ".png"))
	print("Bild: ", dir.path_join(name + ".png"))


func _run() -> void:
	for _i in 600:
		if main.get("ui_root") != null and main.get("conn_body") != null and main.get("mehr") != null:
			break
		await wait(0.1)
	await wait(4.0)
	main.eco_idle = false
	# 1. ab Werk Klassisch, genau die alten Werte
	eq("ab Werk", main.ui_stil, "classic")
	eq("UI.apple ab Werk", UI.apple, false)
	var th: Theme = main.ui_root.theme
	var bn := th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("Klassisch: Knopf", bn.bg_color.to_html(), UI.BTN2.to_html())
	eq("Klassisch: Knopf-Rahmen", bn.border_width_left, 1)
	var cb := _card_box()
	eq("Klassisch: Karte Rahmen", cb.border_width_left, 2 if main.conn_body.visible else 1)
	eq("Klassisch: Karte rund", cb.corner_radius_top_left, 14)
	var pb := main.ui_root.get_theme_stylebox("panel") as StyleBoxFlat
	var pb_cl := pb.bg_color
	ok("Klassisch: Bedienfeld fast deckend", pb_cl.a > 0.95)
	# 2. die Wahl: System › Grafik, gleich nach Hell / Dunkel / Rotlicht, auch in «Einfach»
	var ids: Array = main.controls.map(func(c): return c.id)
	var i_st := ids.find("ui_stil")
	ok("Wahl «ui_stil» fehlt", i_st >= 0)
	eq("Stil nach Hell / Dunkel", i_st - ids.find("ui_theme"), 1)
	if i_st >= 0:
		var c: Dictionary = main.controls[i_st]
		eq("Gruppe", c.group, "System")
		eq("Teil", c.extra.get("sub"), "Grafik")
		eq("Wahlen", JSON.stringify(c.extra.get("options")), JSON.stringify([["classic", "Klassisch"], ["apple", "Apple"]]))
	ok("Stil im Einfach-Modus", preload("res://scripts/main_einstellungen.gd").SIMPLE_MORE.has("ui_stil"))
	await _shot("klassisch")
	# 3. Apple (über /control wie MoveEye)
	var r: Dictionary = main.control({"action": "set", "id": "ui_stil", "value": "apple"})
	ok("set ui_stil: " + str(r), bool(r.get("ok", true)))
	await wait(0.5)
	eq("Apple: Wert", main.ui_stil, "apple")
	eq("Apple: UI.apple", UI.apple, true)
	bn = th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("Apple: Knopf grau", bn.bg_color.to_html(), Color(UI.AP["fill"]).to_html())
	eq("Apple: Knopf ohne Rahmen", bn.border_width_left, 0)
	ok("Apple: Systemschrift", th.default_font is SystemFont)
	var sw: Texture2D = th.get_icon("checked", "CheckButton")
	eq("Apple: Schalter iPhone-Grösse", sw.get_size(), Vector2(46, 28))
	var px: Color = sw.get_image().get_pixel(8, 14)
	ok("Apple: Schalter grün (%s)" % px.to_html(), px.g > 0.7 and px.r < 0.35)
	cb = _card_box()
	eq("Apple: Karte ohne Rahmen", cb.border_width_left, 0)
	eq("Apple: Karte rund 12", cb.corner_radius_top_left, 12)
	ok("Apple: Karte halbtransparent", cb.bg_color.a < 0.99 and cb.bg_color.a > 0.8)
	ok("Apple: Bedienfeld halbtransparent (%s)" % pb.bg_color.a, pb.bg_color.a < 0.9)
	var head: Control = main.conn_body.get_meta("head")
	var row: Node = head.get_parent().get_parent()
	var arrow: Label = row.get_child(row.get_child_count() - 1) as Label
	ok("Apple: Pfeil gezeichnet (› / ⌄)", arrow != null and arrow.text == "" and str(arrow.get_meta("chev", "")) == ("d" if main.conn_body.visible else "r"))
	# a window built while Apple is on: same look
	var nb := UI.box(UI.PANEL2, UI.LINE, 14, 10)
	eq("Apple: neue Karte ohne Rahmen", nb.border_width_left, 0)
	main._fold_all("groups", true)
	await wait(0.3)
	UI.set_open(main.conn_body, true)
	await _shot("apple")
	# 4. zurück auf Klassisch: genau die alten Werte
	main.set_stil("classic")
	await wait(0.3)
	eq("zurück: UI.apple", UI.apple, false)
	bn = th.get_stylebox("normal", "Button") as StyleBoxFlat
	eq("zurück: Knopf", bn.bg_color.to_html(), UI.BTN2.to_html())
	eq("zurück: Knopf-Rahmen", bn.border_width_left, 1)
	ok("zurück: keine Systemschrift", th.default_font == null)
	cb = _card_box()
	eq("zurück: Karte rund", cb.corner_radius_top_left, 14)
	ok("zurück: Karte mit Rahmen", cb.border_width_left >= 1)
	eq("zurück: Bedienfeld", pb.bg_color.to_html(), pb_cl.to_html())
	eq("zurück: Pfeil", arrow.text if arrow != null else "", "▾" if main.conn_body.visible else "▸")
	eq("zurück: kein gezeichneter Pfeil", str(arrow.get_meta("chev", "")) if arrow != null else "?", "")
	await _shot("klassisch_zurueck")
	# 5. gespeichert
	main.set_stil("apple")
	main._save_settings()
	var d = JSON.parse_string(FileAccess.get_file_as_string(main.SETTINGS_FILE))
	eq("gespeichert", (d as Dictionary).get("ui_stil") if typeof(d) == TYPE_DICTIONARY else null, "apple")
	main.set_stil("nonsense")
	eq("unbekannter Wert = Klassisch", main.ui_stil, "classic")
	main._save_settings()
	# 6. Texte in 5 Sprachen
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Stil", "Klassisch", "Apple"]:
		var e: Dictionary = tx.get(k, {}) if typeof(tx) == TYPE_DICTIONARY else {}
		for l in ["en", "fr", "it", "rm"]:
			ok("Text «%s» %s fehlt" % [k, l], str(e.get(l, "")) != "")
	var tip := ""
	for c in main.controls:
		if c.id == "ui_stil":
			tip = str(c.extra.get("tip", ""))
	var te: Dictionary = tx.get(tip, {}) if typeof(tx) == TYPE_DICTIONARY else {}
	for l in ["en", "fr", "it", "rm"]:
		ok("Tipp %s fehlt" % l, str(te.get(l, "")) != "")
	if errs.is_empty():
		print("Stiltest OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Stiltest: " + str(e))
		quit(1)
