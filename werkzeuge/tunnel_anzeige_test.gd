extends SceneTree
## Sim 3.118.1: Karte «Verbindung» sagt beim Tunnel erst «verbunden», wenn MoveEye wirklich Kopf-Daten schickt (Besitzer 22.12.2026).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/tunnel_anzeige_test.gd" -- --no-update
## Ein Ersatz-MoveEye auf 127.0.0.1:8766 antwortet zuerst «OK», dann «NO OLD», dann «NO».
## Ende: «Tunnel-Anzeige OK» oder «SCRIPT ERROR: Tunnel-Anzeige: …» (Exit 0 / 1).

var main
var errs := []
var srv := TCPServer.new()
var antwort := "OK"
var offen := []


func ok(what: String, cond: bool) -> void:
	if not cond:
		errs.append(what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bedienen() -> void:
	while srv.is_connection_available():
		offen.append([srv.take_connection(), false])
	for c in offen:
		c[0].poll()
		if not c[1] and c[0].get_available_bytes() > 0:
			c[0].get_partial_data(200)
			c[0].put_data((antwort + "\n").to_utf8_buffer())
			c[1] = true


func _bis(f: Callable, s := 25.0) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		_bedienen()
		if f.call():
			return true
		await process_frame
	return false


func _run() -> void:
	for _i in 30:
		await process_frame
	var tn = main.tunnel
	ok("Port 8766 frei", srv.listen(8766, "127.0.0.1") == OK)
	tn.host = "127.0.0.1"
	tn.code = "123456"
	main.mw_t = -100.0
	tn.set_on(true)
	ok("Tunnel angenommen", await _bis(func(): return str(tn.msg).begins_with("verbunden")))
	var st: Dictionary = tn.state()
	ok("ohne Kopf-Daten nicht «verbunden»: " + str(st["msg"]), not bool(st["ok"]) and str(st["msg"]).begins_with("Tunnel offen, aber"))
	main.mw_t = main.now()
	st = tn.state()
	ok("mit Kopf-Daten «verbunden»: " + str(st["msg"]), bool(st["ok"]) and str(st["msg"]).begins_with("verbunden mit MoveEye"))
	main.mw_t = main.now() - 6.0
	ok("nach 6 s ohne Kopf-Daten wieder nicht", not bool(tn.state()["ok"]))
	tn.set_on(false)
	ok("aus: Text «aus»", str(tn.state()["msg"]) == "aus")
	antwort = "NO OLD"
	tn.set_on(true)
	ok("«NO OLD»: neueres Fenster gemeldet, nicht «Code falsch»", await _bis(func(): return str(tn.state()["msg"]) == tn.ALT))
	tn.set_on(false)
	antwort = "NO"
	tn.set_on(true)
	ok("«NO»: weiter «Code falsch»", await _bis(func(): return str(tn.state()["msg"]).begins_with("Code falsch")))
	tn.set_on(false)
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in [tn.ALT, "Tunnel offen, aber MoveEye steuert diesen Simulator nicht – in MoveEye die Simulation einschalten und diesen Simulator wählen"]:
		for l in ["en", "fr", "it", "rm"]:
			ok("Übersetzung %s: %s" % [l, k.left(30)], tx is Dictionary and str((tx.get("texte", tx) as Dictionary).get(k, {}).get(l, "")) != "")
	srv.stop()
	if errs.is_empty():
		print("Tunnel-Anzeige OK")
	else:
		printerr("SCRIPT ERROR: Tunnel-Anzeige: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
