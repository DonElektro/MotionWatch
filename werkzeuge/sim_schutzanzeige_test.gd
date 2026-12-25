extends SceneTree
## Test «Schutz-Anzeige im Handy-Modus» (Besitzer 24.12.2026: «● Aus» lag über «Tageszeit» in der Leiste): der echte Simulator in
## Fenstern wie am Handy hoch / quer und in der geteilten Testseite der Homepage. In jeder Grösse und für jede Stufe:
##   Anzeige ganz im Bild, nicht über der Leiste, dem Steuerkreuz, dem Hinweis oben oder den runden Knöpfen; ein langer
##   Push-Hinweis wird gekürzt; Blätter liegen über der Anzeige; ohne Handy-Modus bleibt sie, wo sie war.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/sim_schutzanzeige_test.gd" -- --no-update --no-tour
##   Ende: «Schutz-Anzeige OK» (Exit 0) oder «SCRIPT ERROR: Schutz-Anzeige: …» (Exit 1).

const SIZES := [Vector2i(390, 844), Vector2i(844, 390), Vector2i(390, 355), Vector2i(390, 330), Vector2i(320, 270), Vector2i(417, 330), Vector2i(640, 480), Vector2i(1280, 800)]
const LEVELS := ["off", "watch", "full", "walk"]
var main
var n := 0
var i := 0
var wait := 0
var errs: Array = []
var checks := 0


func _initialize() -> void:
	root.size = SIZES[0]
	main = load("res://main.tscn").instantiate()
	root.add_child(main)


func fail(s: String) -> void:
	errs.append(s)
	print("  FEHLER: ", s)


func _rects() -> Dictionary:
	var h = main.handy
	var d := {"Leiste": h.bar.get_global_rect(), "Steuerkreuz": h.dpad.get_global_rect(), "Hinweis oben": h.top.get_global_rect()}
	for k in h.win_btns:
		d["Knopf " + k] = (h.win_btns[k] as Control).get_global_rect()
	for k in h.bar_btns:
		d["Eintrag " + k] = (h.bar_btns[k] as Control).get_global_rect()
	return d


func _look(tag: String, c: Control) -> void:
	checks += 1
	var r := c.get_global_rect()
	if not Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(r):
		fail("%s: nicht ganz im Bild %s" % [tag, r])
	var o := _rects()
	for k in o:
		if (o[k] as Rect2).intersects(r):
			fail("%s: liegt über «%s» (%s auf %s)" % [tag, k, r, o[k]])


func _process(_dt: float) -> bool:
	n += 1
	if n < 60:
		return false
	var a = main.net.ui_sync()
	main.mw_t = main.now()                             # MoveEye ist verbunden
	var sz: Vector2i = SIZES[i / LEVELS.size()]
	var lv: String = LEVELS[i % LEVELS.size()]
	if wait == 0:
		root.size = sz
		a.push = {"id": "t", "title": "Person beim Zelt erkannt, bitte nachsehen", "hm": "21:40", "status": "test"} if lv == "full" else {}
	a.level = {"id": lv}
	a._push_t = main.now()
	wait += 1
	var lang := 14 if i % LEVELS.size() == 0 else 2       # neue Fenstergrösse: Handy-Modus und Leiste ordnen sich neu
	if wait < lang:
		return false
	a._tick = 0.0
	a._process(0.0)
	if wait < lang + 2:                                      # die Anordnung von Godot folgt ein Bild später
		return false
	wait = 0
	var tag := "%d × %d %s" % [sz.x, sz.y, lv]
	var chip: Control = a._lv_row.get_parent()
	var neu = main.get("news")
	if neu != null:                                    # «Neu in dieser Version» offen: nichts liegt über dem Text; zu: wieder da
		for v in [true, false]:
			neu.visible = v
			if main.handy.on:
				main.waechter.big_open = v           # (waechter.gd schaut sonst alle 0.25 s, handy.gd ein Bild später)
				main.handy._layout()
			a._tick = 0.0
			a._process(0.0)
			var da: bool = chip.modulate.a > 0.5
			if main.handy.on and da == v or not main.handy.on and not da:
				fail("%s: Anzeige bei «Neu in dieser Version» %s: %s" % [tag, "offen" if v else "zu", da])
		neu.visible = false
	if a.level_text() == "" or not chip.is_visible_in_tree():
		fail(tag + ": Anzeige fehlt")
	elif main.handy.on:
		_look(tag, chip)
		if a._push_row.visible:
			_look(tag + " Push", a._push_row)
		elif lv == "full":
			fail(tag + ": Push-Hinweis fehlt")
		if a._layer.layer >= main.handy.layer.layer:
			fail(tag + ": liegt über den Blättern")
	else:
		checks += 1
		if sz.x < 1000 or a._layer.layer != 55 or absf(a._box.position.y + a._box.size.y + 120.0 - sz.y) > 2.0:
			fail("%s: ohne Handy-Modus nicht wie bisher (%s)" % [tag, a._box.get_global_rect()])
	if lv == "off":
		print("  ok: %s Handy %s, Anzeige %s" % [tag, main.handy.on, chip.get_global_rect()])
	i += 1
	if i >= SIZES.size() * LEVELS.size():
		if errs.is_empty():
			print("Schutz-Anzeige OK (%d geprüft)" % checks)
			quit(0)
		else:
			push_error("Schutz-Anzeige: " + "; ".join(errs.slice(0, 12)))
			quit(1)
	return false
