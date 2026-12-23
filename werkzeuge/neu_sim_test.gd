extends SceneTree
## Test Fenster «Neu in dieser Version» im Simulator (news.gd, Sim 3.130.0; Besitzer 23.12.2026 15:24, Codewort; MoveEye: neu_fenster_test.py).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/neu_sim_test.gd" -- --no-update --no-tour
## 1. «neu_punkte» → «sim»: jede X.Y.0 ab 3.126.0 hat grosse Neuerungen mit Link (5 Sprachen, Ziel im Simulator) oder ausdrücklich
##    «keine» mit Grund; Gegenproben: ohne Link, ohne Eintrag, unbekanntes Ziel = rot
## 2. Aufbau, 44 Punkte, passt ins Bild (PC, Handy hoch und quer); «Später», Esc und daneben tippen merken nichts
## 3. JEDER Link: wirklich antippen → das Ziel ist offen, ✓ da; Ziel zu → das Fenster kommt auf der Startansicht wieder
## 4. alle ✓ / OK → kommt nicht mehr; neues Update → wieder da; Schalter unter Updates; nicht während Spiel, Geschichte, Aufnahme
## Ende: «Neu-Fenster-Test OK» oder «SCRIPT ERROR: Neu-Fenster-Test: …». Bilder (Xvfb, ohne --headless): NEU_BILD=<ordner>, NEU_NUR_BILD=1 = nur Teil 2.

const AB_VERSION := "3.126.0"
const ALT := "3.125.0"                 # zuletzt gesehen: alles ab 3.126.0 ist neu
const NEU := "3.130.0"
const SPRACHEN := ["de", "en", "fr", "it", "rm"]
const V = preload("res://scripts/versionen.gd")
const Data = preload("res://scripts/neu_data.gd")

var main
var n
var errs := []
var n_ok := 0
var bild := ""


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	bild = OS.get_environment("NEU_BILD")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func warte(f: Callable, max_s := 20.0) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(max_s * 1000.0):
		if f.call():
			return true
		await process_frame
	return bool(f.call())


# ---- 1. die Einträge -------------------------------------------------------------------------------------------------------
func voll(d) -> bool:
	if typeof(d) != TYPE_DICTIONARY:
		return false
	for l in SPRACHEN:
		if str(d.get(l, "")).strip_edges() == "" or str(d.get(l, "")).contains("ß"):
			return false
	return true


func punkte_fehler(tab: Dictionary, versionen: Array) -> Array:
	var out := []
	for v in versionen:
		var k: Array = V.key(v)
		if k[2] == 0 and not V.newer(AB_VERSION, v) and not tab.has(v):
			out.append("%s: grosse Neuerungen fehlen («punkte» mit Link oder «keine» mit Grund)" % v)
	for v in tab:
		var e: Dictionary = tab[v]
		var ps: Array = e.get("punkte", [])
		if int(V.key(v)[2]) != 0:
			out.append("%s: nur X.Y.0" % v)
		if ps.is_empty() and str(e.get("keine", "")).strip_edges().length() < 5:
			out.append("%s: keine Neuerung und kein Grund" % v)
		if e.has("klein") and not voll(e["klein"]):
			out.append("%s: «klein» nicht in 5 Sprachen" % v)
		var ids := {}
		for p in ps:
			var o := "%s:%s" % [v, p.get("id", "")]
			if ids.has(p.get("id")) or str(p.get("id", "")) == "" or str(p.get("id", "")).contains(","):
				out.append(o + ": Kennung fehlt oder doppelt")
			ids[p.get("id")] = true
			for f in ["name", "text", "link"]:
				if not voll(p.get(f)):
					out.append("%s: «%s» nicht in 5 Sprachen" % [o, f])
			var z = p.get("ziel", {})
			if not n.hat_ziel(z):
				out.append(o + ": der Link fehlt")
				continue
			var se := str(z.get("sim_einstellung", ""))
			if se != "" and not main.controls.any(func(c): return str(c.id) == se):
				out.append("%s: Einstellung %s gibt es nicht" % [o, se])
			if typeof(z.get("sim_aktion")) == TYPE_DICTIONARY:
				var a := str(z["sim_aktion"].get("action", ""))
				if not FileAccess.get_file_as_string("res://scripts/main_steuerung.gd").contains('a == "%s"' % a):
					out.append("%s: Aktion %s gibt es nicht" % [o, a])
	return out


func _eintraege() -> void:
	var tab: Dictionary = n.punkte()
	var vs: Array = Data.LOG.map(func(e): return str(e[0]))
	vs.append(str(main.VERSION))
	var f := punkte_fehler(tab, vs)
	ok("Einträge vollständig %s" % [f], f.is_empty())
	var x: Dictionary = tab.duplicate(true)
	x["3.128.0"]["punkte"][0].erase("ziel")
	ok("Gegenprobe: ohne Link = rot", punkte_fehler(x, vs).size() == 1)
	x = tab.duplicate(true)
	x["3.128.0"]["punkte"][0]["ziel"] = {"sim_einstellung": "gibt_es_nicht"}
	ok("Gegenprobe: unbekanntes Ziel = rot", punkte_fehler(x, vs).size() == 1)
	ok("Gegenprobe: neue X.Y.0 ohne Eintrag = rot, X.Y.1 nicht", punkte_fehler(tab, vs + ["3.999.0", "3.999.1"]).size() == 1)


# ---- Hilfen ----------------------------------------------------------------------------------------------------------------
func neustart(seen := ALT, v := NEU) -> void:
	"""like a start of the program with this version"""
	n._zu()
	n._wartet = false
	n.ver = v
	main.news_popup = true
	main.news_links = "on"
	main.news_seen = seen
	n.check()


func da(max_s := 8.0) -> bool:
	return await warte(func(): return n.visible and n.modulate.a == 1.0, max_s if DisplayServer.get_name() == "headless" else 120.0)   # (without a graphics card a picture takes seconds)


func bleibt_weg(s := 3.5) -> bool:
	return not await warte(func(): return n.visible, s)


func tippen(p: Vector2) -> void:
	for d in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = d
		e.position = p
		e.global_position = p
		root.push_input(e, true)
		await process_frame


func taste(k: int) -> void:
	for d in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = d
		root.push_input(e, true)
		await process_frame


func knopf(name: String) -> Button:
	return n.find_child(name, true, false)


func aufklappen() -> void:
	for b in n._reihe:
		if b.has_meta("v") and not bool(n._auf.get(str(b.get_meta("v")), false)):
			(b as Button).pressed.emit()
	for i in 10:
		await process_frame


func groesse(s: Vector2i) -> void:
	root.mode = Window.MODE_WINDOWED
	root.size = s
	await wait(1.2)


func foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	await wait(0.5)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(bild.path_join(name + ".png"))
	print("  Bild ", bild.path_join(name + ".png"))


# ---- 2. Aufbau -------------------------------------------------------------------------------------------------------------
func _aufbau(was: String, s: Vector2i) -> void:
	await groesse(s)
	main.news_ticks = "%s:%s" % [NEU, n.punkte()[NEU]["punkte"][0]["id"]] if was == "PC mit Haken" else ""
	n._auf = {}
	neustart()
	ok(was + ": kommt auf der Startansicht", await da())
	if not n.visible:
		return
	await wait(0.4)
	await foto(was.replace(" ", "_"))
	var fr: Rect2 = main.waechter.free_rect().grow(1.0)
	ok("%s: passt ins Bild %s in %s, nicht verkleinert" % [was, n.get_global_rect(), fr], fr.encloses(n.get_global_rect()) and n.scale == Vector2.ONE)
	var alte: int = n._reihe.filter(func(b): return b.has_meta("v")).size()
	ok("%s: vier ältere Versionen zugeklappt (%d)" % [was, alte], alte == 4 and n._auf.is_empty())
	_zeilen_passen(was + ", zugeklappt")
	await aufklappen()
	await foto(was.replace(" ", "_") + "_offen")
	var klein: Array = n._reihe.filter(func(b): return b.size.y < 43.9 or b.size.x < 43.9).map(func(b): return str(b.name))
	ok("%s: Tippflächen mindestens 44 %s" % [was, klein], klein.is_empty())
	_zeilen_passen(was)
	var knoepfe := func(): return main.waechter.free_rect().grow(1.0).encloses(knopf("neu_ok").get_global_rect()) and main.waechter.free_rect().grow(1.0).encloses(knopf("neu_spaeter").get_global_rect())
	var gut: bool = await warte(knoepfe, 3.0)            # (under load the view changes its size a little later)
	ok("%s: OK und «Später» sichtbar %s %s in %s" % [was, knopf("neu_ok").get_global_rect(), knopf("neu_spaeter").get_global_rect(), main.waechter.free_rect()], gut)
	n.close(false)


func _zeilen_passen(was: String) -> void:
	"""every row as wide as the list, name / text / link inside the row"""
	var eng := []
	for e in n._hoch:
		var b: Control = e[0]
		if not b.is_visible_in_tree():
			continue
		if b.size.x < n._scroll.size.x - 20.0:
			eng.append("%s schmal %d" % [b.get_meta("id"), b.size.x])
		for l in b.find_children("*", "Label", true, false):
			if not b.get_global_rect().grow(0.5).encloses(l.get_global_rect()):
				eng.append("%s: %s" % [b.get_meta("id"), l.text])
	ok("%s: jede Zeile so breit wie das Fenster, der Text darin %s" % [was, eng], eng.is_empty())


# ---- 3. die Links ----------------------------------------------------------------------------------------------------------
func ziel_offen(id: String, z: Dictionary) -> bool:
	match id:
		"3.128.0:figur":
			return main.explore.person != null and main.explore.person.gestalten != null and main.explore.person.gestalten.offen
		"3.127.0:kapitel7":
			return main.kit != null and (main.kit._start_karte_offen or main.kit.waehler_offen())
		"3.126.0:quad":
			return main.roboter.is_open() and main.roboter.fahrzeug()
	if z.has("sim_einstellung"):
		for it in main.ui_items:
			for c in main.controls:
				if str(c.id) == str(z["sim_einstellung"]) and str(it[1]) == str(c.label):
					return (it[0] as Control).is_visible_in_tree()
		return false
	return not n.startansicht()                         # (a new target without its own line above)


func ziel_zu(id: String) -> void:
	match id:
		"3.128.0:figur":
			main.explore.person.gestalten.zeigen(false)
			main.explore.set_on(false)
		"3.127.0:kapitel7":
			if main.kit._start_karte_offen:
				var x: Button = null
				for b in main.kit._sk_layer.find_children("*", "Button", true, false):
					if str(b.text) in ["✕", "×"] or str(b.tooltip_text).contains("chliess"):
						x = b
				if x != null:
					x.pressed.emit()
			main.kit.waehler_zu()
		"3.126.0:quad":
			main.roboter.close()


func _links() -> void:
	n._auf = {}
	main.news_ticks = ""
	neustart()
	if not ok_da(await da()):
		return
	var alle := []
	for g in n.offen():
		for r in g["rows"]:
			alle.append([r["id"], r["ziel"]])
	ok("Zeilen: %d" % alle.size(), alle.size() >= 4)
	for i in alle.size():
		var id: String = alle[i][0]
		var z: Dictionary = alle[i][1]
		if not n.visible:
			n.check()
			await da()
		await aufklappen()
		var b: Button = n._zeilen.get(id)
		if b == null:
			ok(id + ": Zeile da", false)
			continue
		n._scroll.ensure_control_visible(b)
		await process_frame
		await process_frame
		await tippen(b.get_global_rect().get_center())
		ok("%s: angetippt, das Fenster ist zu" % id, not n.visible)
		ok("%s: das Ziel ist offen" % id, await warte(func(): return ziel_offen(id, z), 60.0))
		await foto("ziel_" + id.replace(":", "_"))
		if i < alle.size() - 1:
			ok("%s: ✓ gemerkt, noch nicht erledigt" % id, id in n._ticks() and str(main.news_seen) == ALT)
			if z.has("sim_aktion"):
				ok("%s: solange es offen ist, kommt das Fenster nicht" % id, not n.startansicht() and await bleibt_weg())
				ziel_zu(id)
				ok("%s: danach kommt das Fenster von selbst wieder" % id, await da(20.0))
				await aufklappen()
				ok("%s: die Zeile hat ein ✓" % id, n._kreise.has(id) and bool(n._kreise[id].get_meta("ok")))
		else:
			ok("letzte Zeile: alles gesehen, Version erledigt", str(main.news_seen) == NEU and main.news_ticks == "")
			ziel_zu(id)
			ok("alle ✓: kommt nicht mehr", await bleibt_weg(5.0))
			neustart(str(main.news_seen))
			ok("alle ✓: auch nach dem nächsten Start nicht", await bleibt_weg())


func ok_da(d: bool) -> bool:
	ok("Fenster da", d)
	return d


# ---- 4. Merken -------------------------------------------------------------------------------------------------------------
func _merken() -> void:
	main.news_ticks = ""
	neustart()
	await da()
	knopf("neu_spaeter").pressed.emit()
	ok("«Später»: zu, nichts gesehen", not n.visible and str(main.news_seen) == ALT and main.news_ticks == "")
	ok("«Später»: in diesem Lauf nicht mehr", await bleibt_weg())
	neustart()
	ok("«Später»: beim nächsten Start wieder da", await da())
	await taste(KEY_ESCAPE)
	ok("Esc = «Später»", not n.visible and str(main.news_seen) == ALT)
	neustart()
	await da()
	await wait(0.3)
	await tippen(n.get_global_rect().position - Vector2(6, 6))
	ok("daneben tippen = «Später»", not n.visible and str(main.news_seen) == ALT and main.news_ticks == "")
	neustart()
	await da()
	await wait(0.3)
	await taste(KEY_DOWN)
	ok("Tastatur: die Pfeiltaste wählt die erste Zeile", root.gui_get_focus_owner() == n._reihe[0])
	for i in 30:
		await taste(KEY_DOWN)
	ok("Tastatur: unten ist «Später», die Auswahl bleibt im Fenster", root.gui_get_focus_owner() == knopf("neu_spaeter"))
	ok("Controller: das Fenster ist der Dialog, B findet «Später»", main.padmap._dialog() == n and main.padmap._find_close(n) == knopf("neu_spaeter"))
	await taste(KEY_UP)
	await taste(KEY_ENTER)
	ok("Enter auf OK: erledigt", not n.visible and str(main.news_seen) == NEU)
	neustart(NEU)
	ok("OK: kommt nicht mehr", await bleibt_weg())
	neustart(NEU, "3.131.0")
	ok("neues Update: wieder da" if n.punkte().has("3.131.0") else "Update ohne Eintrag und Text: kein leeres Fenster", (await da(4.0)) == n.punkte().has("3.131.0"))
	neustart("3.129.0")
	ok("nächste Version nach einem OK: wieder da, nur diese", await da() and n.offen().size() == 1)
	n.close(false)
	main.news_links = "off"
	n.show_news(n.pick([NEU, "3.128.0"]))
	ok("Links aus: Texte ohne Link und ohne Kreis", n._zeilen.is_empty() and n._kreise.is_empty())
	n.close(false)
	neustart()
	n.close(false)
	main.news_popup = false
	n.check()
	ok("Schalter unter Updates aus: kein Fenster", await bleibt_weg())
	main.recorder.start_rec()
	neustart()
	ok("Aufnahme: kommt nicht", await bleibt_weg())
	main.recorder.stop_rec()
	ok("nach der Aufnahme: kommt", await da())
	n.close(false)
	var r: Dictionary = main.news.goto_setting("news_popup")
	ok("Schalter in den Einstellungen erreichbar %s" % [r], bool(r.get("ok", false)) and bool(r.get("visible", false)))
	ok("wird gespeichert", "news_seen" in main.KEEP and "news_ticks" in main.KEEP and "news_popup" in main.KEEP)


func _sprachen() -> void:
	var T = load("res://scripts/i18n.gd")
	var alt: String = T.choice()
	for l in SPRACHEN:
		T.set_lang(l)
		main.news_ticks = ""
		neustart()
		await da()
		await wait(0.3)
		var want := str(n.punkte()[NEU]["punkte"][0]["name"][l])
		var hat: bool = n.find_children("*", "Label", true, false).any(func(x): return x.text == want)
		ok("%s: Text da, passt ins Bild" % l, hat and main.waechter.free_rect().grow(1.0).encloses(n.get_global_rect()))
		n.close(false)
	T.set_lang(alt if alt != "" else "auto")


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.tour_auto = false
	var mb = main.mini_box
	if mb != null:
		mb.auto = false
		if mb.mini:
			mb.leave()
	n = main.news
	await groesse(Vector2i(1280, 720))
	if not await warte(func(): return n.startansicht() or n.visible, 60.0):
		ok("Startansicht frei %s" % [main.busy_with()], false)
	_eintraege()
	await _aufbau("PC", Vector2i(1280, 720))
	await _aufbau("PC mit Haken", Vector2i(1280, 720))
	await _aufbau("Handy hoch", Vector2i(390, 844))
	await _aufbau("Handy quer", Vector2i(844, 390))
	if OS.get_environment("NEU_NUR_BILD") == "1":        # only the pictures of the window (a slow computer without a graphics card)
		print("Neu-Fenster-Bilder fertig (%d Prüfungen, Fehler: %s)" % [n_ok, errs])
		quit(0 if errs.is_empty() else 1)
		return
	await groesse(Vector2i(390, 844))
	await _sprachen()
	await groesse(Vector2i(1280, 720))
	await _merken()
	await _links()
	if errs.is_empty():
		print("Neu-Fenster-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		push_error("Neu-Fenster-Test: " + "; ".join(PackedStringArray(errs)))
		print("SCRIPT ERROR: Neu-Fenster-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
