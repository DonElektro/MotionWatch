extends SceneTree
## Test «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): die Hauptszene der eigenen Web-Ausgabe (grossvater.tscn,
## grossvater_web.gd, Vorlage «Grossvater Web», Merkmal «grossvater»). Ohne Bild, ohne Export, mit der echten Welt:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/grossvater_web_test.gd" -- --no-update --no-tour
## Geprüft:
##   · die Vorlage: Web, Merkmal «grossvater», Hauptszene über run/main_scene.grossvater; sie lässt nichts weg, was
##     grossvater.tscn über preload / extends / die Szene braucht, und nichts vom Spiel (kit_*, bergtal*, abenteuer_figuren*,
##     figur*, klang, spielstand, Ton, Figuren-Modelle); weg sind Labor, Demo-MoveEye und Verbindung (web_demo / web_moveeye)
##   · die Adresse (web.gd): ?grossvater=1&kapitel=N wie bisher (im Simulator unverändert), Roboter nie zusammen mit dem Spiel
##   · grossvater.tscn: die Welt (main.gd) mit dem Knoten GrossvaterWeb; jedes Kapitel 1–4 startet über den Steuerbefehl
##     (wie Grossvater/?kapitel=N); endet das Spiel (stop, «Zurück zum Menü», ✕ im Wähler), geht der Kapitelwähler wieder auf
## Ende: «Grossvater-Web-Test OK» oder «SCRIPT ERROR: Grossvater-Web-Test: …» (Exit-Code 0 / 1).

const KA = preload("res://scripts/kit_abenteuer.gd")
const WEB = preload("res://scripts/web.gd")
const SS = preload("res://scripts/spielstand.gd")
const GW = preload("res://scripts/grossvater_web.gd")

var errs: Array = []
var m = null
var k = null


func _initialize() -> void:
	_run.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _vorlage() -> Dictionary:
	var cfg := ConfigFile.new()
	if cfg.load("res://export_presets.cfg") != OK:
		return {}
	for i in range(20):
		var sec := "preset.%d" % i
		if cfg.has_section(sec) and str(cfg.get_value(sec, "name", "")) == "Grossvater Web":
			return {"platform": str(cfg.get_value(sec, "platform", "")), "features": str(cfg.get_value(sec, "custom_features", "")),
					"filter": str(cfg.get_value(sec, "export_filter", "")),
					"exclude": str(cfg.get_value(sec, "exclude_filter", "")).split(",", false),
					"include": str(cfg.get_value(sec, "include_filter", "")).split(",", false)}
	return {}


func _weg(pfad: String, muster: PackedStringArray) -> bool:
	"""does one of the exclude patterns of the preset hit pfad (res://…)?"""
	var p := pfad.trim_prefix("res://")
	for x in muster:
		var mu := str(x).strip_edges()
		if mu != "" and (p.match(mu) or pfad.match(mu)):
			return true
	return false


func _abhaengig(start: String) -> Dictionary:
	"""every file grossvater.tscn needs without fail: preload / extends of the scripts, ext_resource of the scenes"""
	var seen := {}
	var todo := [start]
	var re := RegEx.new()
	re.compile("(?:preload\\(|extends\\s+|path=)\\s*\"(res://[^\"%]+)\"")
	while not todo.is_empty():
		var f: String = todo.pop_back()
		if seen.has(f):
			continue
		seen[f] = true
		if not (f.ends_with(".gd") or f.ends_with(".tscn") or f.ends_with(".tres")):
			continue
		var t := FileAccess.get_file_as_string(f)
		var ohne := PackedStringArray()
		for z in t.split("\n"):
			if not z.strip_edges().begins_with("#"):
				ohne.append(z)
		for mm in re.search_all("\n".join(ohne)):
			todo.append(mm.get_string(1))
	return seen


func _run() -> void:
	# 1 the preset
	var v := _vorlage()
	pruef(v.get("platform", "") == "Web" and v.get("features", "") == "grossvater" and v.get("filter", "") == "all_resources",
			"Vorlage «Grossvater Web»: Web, Merkmal «grossvater», alle Ressourcen ausser der Liste (%s)" % str(v.get("features", "?")))
	pruef(str(ProjectSettings.get_setting("application/run/main_scene.grossvater", "")) == "res://grossvater.tscn",
			"project.godot: run/main_scene.grossvater = grossvater.tscn")
	var ex: PackedStringArray = v.get("exclude", PackedStringArray())
	var fehlt := []
	for f in _abhaengig("res://grossvater.tscn"):
		if _weg(f, ex):
			fehlt.append(f)
	pruef(fehlt.is_empty(), "nichts weggelassen, was grossvater.tscn über preload / Szene braucht %s" % str(fehlt))
	var spiel := []
	var d := DirAccess.open("res://scripts")
	for f in d.get_files():
		if f.ends_with(".gd") and (f.begins_with("kit_") or f.begins_with("bergtal") or f.begins_with("abenteuer_figuren") \
				or f.begins_with("figur") or f in ["klang.gd", "spielstand.gd", "grossvater_web.gd", "web.gd", "web_bruecke.gd", "i18n.gd"]):
			if _weg("res://scripts/" + f, ex):
				spiel.append(f)
	for f in ["res://modelle/maggie_hund_glb.bin", "res://klang/sp_kit_explore.ogg", "res://klang/sp_kit_action.ogg", "res://i18n/texte.json",
			"res://schrift/symbole.ttf", "res://grossvater.tscn"]:
		if _weg(f, ex):
			spiel.append(f)
	pruef(spiel.is_empty(), "kein Teil des Spiels weggelassen %s" % str(spiel))
	var drin := []
	for f in ["res://scripts/roboter_labor.gd", "res://scripts/web_demo.gd", "res://scripts/web_moveeye.gd", "res://labor.tscn", "res://pakete/x"]:
		if not _weg(f, ex):
			drin.append(f)
	pruef(drin.is_empty(), "weg: Roboter-Labor, Demo-MoveEye, Verbindung, Pakete %s" % str(drin))
	pruef(not GW.aktiv() and not WEB.grossvater_web(), "ausserhalb der Vorlage (Merkmal «grossvater» fehlt) ist nichts anders")

	# 2 the address
	pruef(Array(WEB.grossvater_args({"grossvater": "1", "kapitel": "3"})) == ["--grossvater-neu", "--grossvater-kapitel=3"]
			and Array(WEB.grossvater_args({"kapitel": "3"})).is_empty() and Array(WEB.grossvater_args({"grossvater": "k2"})) == ["--grossvater-neu", "--grossvater-kapitel=2"],
			"web.gd: ?grossvater=1&kapitel=N wie bisher (Sim/), ohne ?grossvater nichts")
	pruef(Array(WEB.roboter_args({"roboter": "4", "grossvater": "1"})).is_empty() and Array(WEB.roboter_args({"roboter": "4"})) == ["--roboter=4"],
			"web.gd: ?roboter=4 wie bisher, nie zusammen mit dem Spiel")

	# 3 the scene with the world
	m = load("res://grossvater.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	pruef(m.get_script() != null and str(m.get_script().resource_path) == "res://scripts/main.gd" and m.get_node_or_null("GrossvaterWeb") != null,
			"grossvater.tscn: die Welt (main.gd) mit dem Knoten GrossvaterWeb")
	pruef(m.get("web_demo") == null, "kein Demo-MoveEye")
	var gw = m.get_node("GrossvaterWeb")
	SS.set_setting("k_held", {"rolle": "enkelin", "name": "Nina"})
	k = KA.ensure(m)
	for n in KA.KAPITEL_FERTIG:
		m.control({"action": "kit", "do": "grossvater", "kapitel": n})
		var ok: bool = await _bis(func(): return k.running and k.kapitel == int(n) and k.phase in ["film", "spiel"], 60.0)
		pruef(ok and k.name_ == "Nina" and not k._start_karte_offen, "Kapitel %d startet direkt (wie Grossvater/?kapitel=%d)" % [n, n])
		await process_frame
		pruef(not gw.decke_an(), "Kapitel %d: der dunkle Hintergrund ist weg (die Welt ist zu sehen)" % n)
	m.control({"action": "kit", "do": "stop"})
	var ok2: bool = await _bis(func(): return k.waehler_offen(), GW.NOCHMAL_S + 3.0)
	pruef(ok2 and not k.running, "nach dem Ende: der Kapitelwähler geht von selbst wieder auf")
	pruef(gw.decke_an(), "im Wähler deckt der dunkle Hintergrund den Simulator zu")
	m.control({"action": "kit", "do": "waehler", "wahl": "zu"})
	await _warte(0.3)
	pruef(not k.waehler_offen(), "✕ im Wähler schliesst")
	ok2 = await _bis(func(): return k.waehler_offen(), GW.NOCHMAL_S + 3.0)
	pruef(ok2, "… und er geht wieder auf (das Spiel ist die ganze Seite)")
	k.zum_menue()
	ok2 = await _bis(func(): return k.waehler_offen() and not (m.spielbereich != null and m.spielbereich.is_open()), GW.NOCHMAL_S + 5.0)
	pruef(ok2, "«Zurück zum Menü»: der Kapitelwähler statt des Menüs «Spielen» des Simulators")
	k.waehler_zu()
	m.queue_free()
	await process_frame
	if errs.is_empty():
		print("Grossvater-Web-Test OK")
		quit(0)
	else:
		push_error("Grossvater-Web-Test: " + "; ".join(errs))
		quit(1)
