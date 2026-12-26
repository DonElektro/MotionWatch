extends SceneTree
## Leere Kästchen statt Symbolen: Bilder und Zeichen-Liste von einem Rechner ohne Emoji-Schrift (HP-Testweg, kaestchen_bilder_hp.py).
##   godot --path simulator3d -s <werkzeuge/kaestchen_bilder.gd> -- --no-update --no-tour --aus <ordner/prefix_>
## «ZEICHEN OHNE SCHRIFT» = der Text-Server findet für das Zeichen weder in der Schrift des Simulators noch im System eine Form (er malt
## dann ein Kästchen mit der Nummer des Zeichens). «KASTEN» = ein solcher Text steht gerade im Baum. Das Bild entscheidet, nicht die Liste.

var main
var aus := "/tmp/kaestchen_"
var _ohne := {}


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.has("--aus"):
		aus = a[a.find("--aus") + 1]
	root.size = Vector2i(1280, 720)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func ohne_form(ch: String) -> bool:
	if not _ohne.has(ch):
		var tl := TextLine.new()
		tl.add_string(ch, ThemeDB.fallback_font, 20)
		var fehlt := false
		for g in TextServerManager.get_primary_interface().shaped_text_get_glyphs(tl.get_rid()):
			if not (g["font_rid"] as RID).is_valid() and int(g["index"]) != 0:
				fehlt = true
		_ohne[ch] = fehlt
	return _ohne[ch]


func _kaesten(t: String) -> String:
	var o := ""
	for i in range(t.length()):
		if t.unicode_at(i) > 126 and ohne_form(t[i]) and not o.contains(t[i]):
			o += t[i]
	return o


func _baum(n: Node, wo: String) -> void:
	if (n is CanvasItem or n is Node3D or n is CanvasLayer) and not n.visible:
		return
	if n is Label or n is Button or n is Label3D or n is RichTextLabel:
		var k := _kaesten(n.text)
		if k != "":
			print("KASTEN ", wo, " ", n.get_class(), " «", str(n.text).replace("\n", " / ").left(70), "» fehlt: ", k)
	for c in n.get_children():
		_baum(c, wo)


func _foto(name: String, vp: Viewport = null) -> void:
	_baum(root, name)
	await RenderingServer.frame_post_draw
	(vp if vp != null else root).get_texture().get_image().save_png(aus + name + ".png")
	print("BILD ", name)


func _zeichen() -> void:
	"""alle besonderen Zeichen aus den Skripten, jedes einmal, mit seiner Nummer"""
	var alle := {}
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd"):
			for z in FileAccess.get_file_as_string("res://scripts/" + f).split("\n"):
				for i in range(z.length()):
					if z.unicode_at(i) > 0x2000:
						alle[z[i]] = f
	var fehlt := ""
	var hat := ""
	for ch in alle:
		if ohne_form(ch):
			fehlt += ch
		else:
			hat += ch
	print("ZEICHEN OHNE SCHRIFT (", fehlt.length(), "): ", fehlt)
	print("ZEICHEN MIT SCHRIFT (", hat.length(), "): ", hat)
	var l := CanvasLayer.new()
	l.layer = 120
	root.add_child(l)
	var bg := ColorRect.new()
	bg.color = Color("#111822")
	bg.size = Vector2(1280, 720)
	l.add_child(bg)
	var x := 0
	for ch in "⌄›✋👁📍🏁⭐★☆▶⬆↖⬅↙⬇↘➡↗⟲⟳▲▼▾▸●✓✗✕↻⛶◷◻〰":
		var lb := Label.new()
		lb.text = "%s\nU+%X\n%s" % [ch, ch.unicode_at(0), "ohne" if ohne_form(ch) else "da"]
		lb.add_theme_font_size_override("font_size", 26)
		lb.position = Vector2(20 + (x % 10) * 125, 20 + (x / 10) * 170)
		bg.add_child(lb)
		x += 1
	await process_frame                                       # (der Aufräumer von symbole.gd kommt nur alle 1.5 s)
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(aus + "zeichen.png")
	l.free()


func _run() -> void:
	await wait(3.0)
	main.eco_idle = false
	main.news_popup = false
	main.set_scene("camping")
	await wait(4.0)
	if main.news != null:
		main.news.visible = false
	main.weather = "clear"
	main.set_hour(14.0)
	print("SYSTEM ", OS.get_name(), " ", RenderingServer.get_video_adapter_name())
	if "--nur-kinder" in OS.get_cmdline_user_args():
		await _kinder()
		print("BILDER FERTIG")
		quit(0)
		return
	await _zeichen()
	await _figur()
	await _kinder()
	await _signale()
	await _zweit()
	print("BILDER FERTIG")
	quit(0)


func _figur() -> void:
	var ex = main.explore
	ex.frei_erkunden()
	await wait(4.0)
	await _foto("uhr")
	ex.figur_gestalten(true)
	var g = ex.person.gestalten
	g.druecke("reiter:gesicht")
	await wait(1.0)
	await _foto("figur_zu")
	g.druecke("klapp:Regler")
	await wait(2.0)
	await _foto("figur_auf")
	ex.figur_gestalten(false)
	ex.set_on(false)
	await wait(1.0)
	await _abzeichen()


func _abzeichen() -> void:
	"""die Liste vom Schluss des Hospizes, allein auf dunklem Grund"""
	var l := CanvasLayer.new()
	l.layer = 120
	root.add_child(l)
	var bg := ColorRect.new()
	bg.color = Color("#111822")
	bg.size = Vector2(1280, 720)
	l.add_child(bg)
	var v := VBoxContainer.new()
	v.position = Vector2(40, 40)
	bg.add_child(v)
	main.horror.spiel.abzeichen_zeile(v)
	for c in v.get_children():                                # (die Breite kommt sonst vom Fenster des Hospizes)
		(c as Control).custom_minimum_size.x = 560.0
	await process_frame
	await process_frame
	await _foto("abzeichen_sofort")
	await wait(2.0)
	await _foto("abzeichen_2s")
	l.queue_free()


func _kinder() -> void:
	for i in range(1200):                                     # (die Kinder-Leiste entsteht erst nach den kleinen Vorschaubildern)
		if main.kids != null:
			break
		await process_frame
	if main.kids == null:
		print("FEHLT Kinder-Leiste")
		return
	main.kids_on = true
	main._apply_kids()
	await wait(1.0)
	(main.ui_box.get_parent() as ScrollContainer).scroll_vertical = 0
	main.kids._won("Geschafft! Der Mover steht beim Velo.", main.kids)
	await process_frame
	await process_frame
	await _foto("kinder_murmli_sofort")
	main.kids._won("Geschafft! Der Mover steht beim Velo.", main.kids)
	await _zu_titel()
	await _foto("kinder_leiste_sofort")
	await wait(2.0)
	await _zu_titel()
	await _foto("kinder_leiste_2s")
	main.kids_on = false
	main._apply_kids()
	await wait(1.0)
	main.kids._won("Geschafft! Der Mover steht beim Velo.", main.kids)
	await wait(0.4)
	await _foto("kinder_welt")
	await wait(2.0)


func _zu_titel() -> void:
	"""den Titel «Missionen ⭐» ins Bild rollen"""
	var sc = main.ui_box.get_parent()
	if sc is ScrollContainer and main.kids._mtitle != null:
		(sc as ScrollContainer).ensure_control_visible(main.kids._mtitle)
	await process_frame


func _signale() -> void:
	"""was ein zweiter Spieler sieht (sein eigenes Bild, wie es an sein Handy geht)"""
	var g = main.game
	for k in ["wait", "go", "cam", "here"]:
		for i in range(2):
			if g.players[i] == null:
				g.players[i] = g._new_player(i, "t%d" % i, ["Anna", "Beni"][i])
		var a = g.players[0]
		var b = g.players[1]
		b["actor"].position = a["actor"].position + Vector3(0, 0, 2.5)
		b["yaw"] = 0.0
		b["pitch"] = deg_to_rad(4.0)
		b["vp"].size = Vector2i(960, 540)
		b["vp"].render_target_update_mode = SubViewport.UPDATE_ALWAYS
		b["cam"].current = true
		b["cam"].global_position = a["actor"].global_position + Vector3(0, 2.3, 4.2)
		b["cam"].global_rotation = Vector3(0, 0, 0)
		a["sig_t"] = 0.0
		g._signal(a, k)
		await process_frame
		await process_frame
		await _foto("signal_" + k, b["vp"])
		for l in a["actor"].get_children():
			if l is Label3D and l != a["actor"].tag_lb:
				l.free()
	g._remove(0)
	g._remove(1)


func _zweit() -> void:
	var ab = main.abenteuer
	main.set_scene("bergtal")
	for i in range(900):
		await process_frame
		if ab.bt() != null:
			break
	await wait(5.0)
	var z = ab.zweit
	ab.op({"do": "zweit", "k": "names", "value": ["Anna", "Beni"]})
	ab.op({"do": "zweit", "k": "mode", "value": "gemeinsam"})
	print("START ", ab.op({"do": "start", "chapter": 1, "seed": 5}).get("ok"))
	await wait(2.0)
	ab.op({"do": "intro_skip"})
	await wait(3.0)
	ab.op({"do": "close"})
	main.set_hour(12.0)
	for c in main.get_children():                            # nur die Ansicht zu zweit, ohne die Fenster darüber
		if c is CanvasLayer and c != z._layer:
			c.visible = false
	await wait(1.0)
	print("ZWEIT an ", z.on, " schritt ", ab.step)
	var q: Vector2 = z.pl[0]["pos"]
	var blick: Vector3 = -(z.pl[0]["cam"] as Camera3D).global_transform.basis.z
	var vor := Vector2(blick.x, blick.z).normalized()
	z.add_pin(q.x + vor.x * 40.0, q.y + vor.y * 40.0, "Oma")
	await process_frame
	await _foto("zweit_tipp_sofort")
	await wait(2.0)
	await _foto("zweit_tipp_2s")
	await _nah("zweit_stange_tipp", z.pins[0]["node"])
	for p in z.pins:
		p["node"].queue_free()
	z.pins.clear()
	z.mode = "wettrennen"
	z.pl[0]["yaw"] = atan2(-vor.x, -vor.y)
	z.on_leg({"i": 0, "pts": [q, q + vor * 45.0]})
	await process_frame
	await _foto("zweit_rennen_sofort")
	await wait(2.0)
	await _foto("zweit_rennen_2s")
	await _nah("zweit_stange_ziel", z._flag)


func _nah(name: String, stange: Node3D) -> void:
	"""die Schrift oben an der Stange aus der Nähe (gleiche Ebenen wie die Ansichten zu zweit)"""
	var vp := SubViewport.new()
	vp.size = Vector2i(640, 360)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	main.add_child(vp)
	var cam := Camera3D.new()
	cam.cull_mask = 1 | 128
	vp.add_child(cam)
	cam.current = true
	for c in stange.get_children():
		if c is Label3D:
			cam.look_at_from_position(c.global_position + Vector3(0, 0.5, 5.0), c.global_position + Vector3(0, -0.5, 0))
	await wait(0.5)
	await _foto(name, vp)
	vp.queue_free()
