extends SceneTree
## Test «Feedback im Roboter-Labor» (Besitzer 29.11.2026, roboter_feedback.gd): die eigene Labor-Seite (labor.tscn) mit dem
## Knopf «Feedback», das Formular und das Senden an einen nachgestellten Server (eigener TCPServer auf 127.0.0.1 statt der
## MoveEye beim Host). Ohne Bild, ohne Export. Geprüft:
##   · Knopf «Feedback» im Kopf (nur auf der eigenen Seite: feedback_on), öffnet das Formular über dem Labor
##   · solange das Formular offen ist, gehören die Tasten ihm (P hält das Labor nicht an)
##   · Senden: POST an die Adresse, JSON mit Art, Sternen, Text, Kontakt, Bild (JPEG, base64, klein), Modell, Sim, Sprache
##   · Antworten: ok -> Dank, rate -> «zu viele», kein Server -> «später nochmals versuchen», zu kurz -> ohne Anfrage
##   · ohne Browser und ohne Test-Adresse: keine Adresse (die Seite kennt keine feste Adresse, keine Push-Adresse)
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/roboter_feedback_test.gd"   (absoluter Pfad nötig)
##   --bild DATEI (ohne --headless, z. B. unter xvfb-run): Bildschirmfoto des Formulars als PNG; --breite 390 --hoehe 844
## Ende: «Roboter-Feedback-Test OK» oder «SCRIPT ERROR: Roboter-Feedback-Test: …» (Exit-Code 0 / 1).

const FB = preload("res://scripts/roboter_feedback.gd")

var srv := TCPServer.new()
var port := 0
var antwort := [200, "{\"ok\": true, \"code\": \"ok\"}"]
var anfragen := []                    # [{method, path, headers, body}]
var _peers := []


func _fail(msg: String) -> void:
	push_error("Roboter-Feedback-Test: " + msg)
	srv.stop()
	quit(1)


func _initialize() -> void:
	_run.call_deferred()


func _arg(name: String, dflt: String) -> String:
	var a := OS.get_cmdline_user_args() + OS.get_cmdline_args()
	var i := a.find(name)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else dflt


func _serve() -> void:
	"""a very small HTTP server: one request per connection, the answer from «antwort»"""
	while srv.is_connection_available():
		var p := srv.take_connection()
		_peers.append({"p": p, "buf": PackedByteArray()})
	for e in _peers.duplicate():
		var p: StreamPeerTCP = e["p"]
		p.poll()
		if p.get_status() != StreamPeerTCP.STATUS_CONNECTED:
			_peers.erase(e)
			continue
		var n := p.get_available_bytes()
		if n > 0:
			e["buf"].append_array(p.get_data(n)[1])
		var s: String = e["buf"].get_string_from_utf8()
		var he := s.find("\r\n\r\n")
		if he < 0:
			continue
		var head := s.substr(0, he)
		var cl := 0
		var hdrs := {}
		for line in head.split("\r\n").slice(1):
			var k := line.get_slice(":", 0).strip_edges().to_lower()
			hdrs[k] = line.substr(line.find(":") + 1).strip_edges()
		cl = int(hdrs.get("content-length", "0"))
		var body_b: PackedByteArray = e["buf"].slice(he + 4)
		if body_b.size() < cl:
			continue
		var first := head.get_slice("\r\n", 0)
		anfragen.append({"method": first.get_slice(" ", 0), "path": first.get_slice(" ", 1), "headers": hdrs,
				"body": body_b.get_string_from_utf8()})
		var b: String = antwort[1]
		var out := "HTTP/1.1 %d X\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n%s" % [antwort[0], b.to_utf8_buffer().size(), b]
		p.put_data(out.to_utf8_buffer())
		p.disconnect_from_host()
		_peers.erase(e)


func _warte_auf(dlg, ms := 8000) -> void:
	var t0 := Time.get_ticks_msec()
	await process_frame
	while dlg.busy and Time.get_ticks_msec() - t0 < ms:
		_serve()
		await process_frame


func _run() -> void:
	var bild := _arg("--bild", "")
	if bild != "":
		root.size = Vector2i(int(_arg("--breite", "390")), int(_arg("--hoehe", "844")))
		await process_frame
	for p_ in range(18990, 19090):
		if srv.listen(p_, "127.0.0.1") == OK:
			port = p_
			break
	if port == 0:
		return _fail("kein freier Port")
	var sc: PackedScene = load("res://labor.tscn")
	var n = sc.instantiate()
	root.add_child(n)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 5000 and not (n.roboter != null and n.roboter.is_open()):
		await process_frame
	var r = n.roboter
	if r == null or not r.is_open():
		return _fail("das Labor ist nach dem Start nicht offen")
	if not r.feedback_on or not r._w.has("feedback"):
		return _fail("Knopf «Feedback» fehlt im Kopf der Labor-Seite")
	for i in range(10):                                  # the lab has drawn a few pictures (as when someone clicks)
		await process_frame
	(r._w["feedback"] as Button).pressed.emit()
	await process_frame
	var dlg = r.feedback_dlg
	if dlg == null or not dlg.visible:
		return _fail("der Knopf öffnet das Formular nicht")
	if dlg.get_script() != FB:
		return _fail("falsches Formular")
	# the keys belong to the form
	var was: bool = r.paused
	var ev := InputEventKey.new()
	ev.keycode = KEY_P
	ev.pressed = true
	r._input(ev)
	if r.paused != was:
		return _fail("Taste P ging ans Labor, obwohl das Formular offen ist")
	# the check box «Bildschirmfoto» is clearly visible (own drawn box with a frame, Besitzer 29.11.2026)
	var cb: CheckBox = dlg._shot
	var ti := cb.get_theme_icon("unchecked")
	if ti == null or ti.get_width() < 20 or ti.get_image().get_pixel(1, 10).get_luminance() < 0.6 or not cb.has_theme_stylebox_override("normal"):
		return _fail("Checkbox «Bildschirmfoto» nicht deutlich sichtbar (Symbol / Rahmen)")
	if cb.get_theme_icon("checked").get_image().get_pixel(11, 11).is_equal_approx(ti.get_image().get_pixel(11, 11)):
		return _fail("Checkbox: an und aus sehen gleich aus")
	# without a browser and without a test address: no address
	if dlg.test_url == "" and dlg.adresse() != "":
		return _fail("ausserhalb des Browsers eine Adresse: " + dlg.adresse())
	if bild != "":                                       # picture of the form (filled), then end
		dlg.fill({"kind": "bug", "stars": 4, "text": "Beim Drehen an Ort kippt der 4er nach links.", "contact": "",
				"shot": _arg("--foto", "") == "an"})
		for i in range(30):
			await process_frame
		if dlg._img != null:
			print("Labor-Ansicht: ", dlg._img.get_size(), " Mitte ", dlg._img.get_pixel(dlg._img.get_width() / 2, dlg._img.get_height() / 2))
		var im := root.get_texture().get_image()
		im.save_png(bild)
		print("Bild: ", bild, " ", im.get_size())
		srv.stop()
		quit(0)
		return
	dlg.test_url = "http://127.0.0.1:%d/demo/api/labor/feedback" % port
	if dlg.adresse() != dlg.test_url:
		return _fail("Test-Adresse nicht genommen")
	# too short: no request
	dlg.fill({"kind": "idea", "text": "ab"})
	dlg.send()
	await _warte_auf(dlg)
	if dlg.last.get("code") != "short" or not anfragen.is_empty():
		return _fail("zu kurzer Text: %s, %d Anfragen" % [dlg.last, anfragen.size()])
	# a good one with a picture
	var img := Image.create(1200, 800, false, Image.FORMAT_RGB8)
	img.fill(Color(0.2, 0.4, 0.6))
	dlg._img = img
	dlg.fill({"kind": "bug", "stars": 3, "text": "Der Roboter kippt beim Drehen.", "contact": "test@example.org", "shot": true})
	dlg.send()
	await _warte_auf(dlg)
	if anfragen.size() != 1:
		return _fail("keine Anfrage am Server (%d)" % anfragen.size())
	var q: Dictionary = anfragen[0]
	if q["method"] != "POST" or q["path"] != "/demo/api/labor/feedback" or not str(q["headers"].get("content-type", "")).begins_with("application/json"):
		return _fail("Anfrage: %s %s %s" % [q["method"], q["path"], q["headers"]])
	var d = JSON.parse_string(q["body"])
	if typeof(d) != TYPE_DICTIONARY:
		return _fail("kein JSON: " + str(q["body"]).left(80))
	if d.get("kind") != "bug" or int(d.get("stars", 0)) != 3 or d.get("text") != "Der Roboter kippt beim Drehen." \
			or d.get("contact") != "test@example.org" or str(d.get("modell", "")) == "" or not d.has("sim") or str(d.get("lang", "")) == "":
		return _fail("Felder: %s" % [d.keys()])
	var jpg := Marshalls.base64_to_raw(str(d.get("shot", "")))
	if jpg.size() < 100 or jpg.size() > FB.SHOT_MAX or jpg[0] != 0xFF or jpg[1] != 0xD8:
		return _fail("Bild: %d Bytes" % jpg.size())
	var im2 := Image.new()
	if im2.load_jpg_from_buffer(jpg) != OK or im2.get_width() != FB.SHOT_W:
		return _fail("Bild nicht %d px breit" % FB.SHOT_W)
	if q["body"].to_lower().contains("ntfy"):
		return _fail("Push-Adresse in der Anfrage")
	if dlg.last.get("code") != "ok" or dlg._status.text != T_t("Danke! Die Nachricht ist unterwegs."):
		return _fail("Antwort ok nicht gezeigt: %s / %s" % [dlg.last, dlg._status.text])
	if dlg._text.text != "":
		return _fail("nach dem Senden bleibt der Text stehen")
	# too many
	antwort = [429, "{\"ok\": false, \"code\": \"rate\"}"]
	dlg.fill({"kind": "praise", "text": "Noch eine Nachricht"})
	dlg.send()
	await _warte_auf(dlg)
	if dlg.last.get("code") != "rate" or anfragen.size() != 2:
		return _fail("Antwort rate: %s" % [dlg.last])
	var d2 = JSON.parse_string(anfragen[1]["body"])
	if d2.has("shot"):
		return _fail("ohne Haken trotzdem ein Bild")
	# refused origin (MoveEye says «origin») and no server: «later»
	antwort = [403, "{\"ok\": false, \"code\": \"origin\"}"]
	dlg.send()
	await _warte_auf(dlg)
	if dlg.last.get("code") != "weg":
		return _fail("Antwort origin -> «später»: %s" % [dlg.last])
	srv.stop()
	dlg.send()
	await _warte_auf(dlg, 30000)
	if dlg.last.get("code") != "weg" or dlg._status.text != T_t("MoveEye ist gerade nicht erreichbar – bitte später nochmals versuchen."):
		return _fail("ohne Server: %s / %s" % [dlg.last, dlg._status.text])
	# Esc closes the form, the lab stays open
	dlg.close()
	if dlg.visible or not r.is_open():
		return _fail("Schliessen")
	n.queue_free()
	await process_frame
	print("Roboter-Feedback-Test OK")
	quit(0)


func T_t(s: String) -> String:
	return preload("res://scripts/i18n.gd").t(s)
