extends Node
## The connection to MoveEye: a small HTTP server with the same protocol as motionwatch_sim_interface.py
## (POST /state, GET /info, /events, /cam/<n>/video.mjpg, /cam/<n>/snapshot.jpg, /thermal.bin, GET+POST /control).
## Code-Prüfung M4/K2 (31.10.2026): der Server hört im ganzen WLAN. Darum nehmen die zerstörenden Befehle (werk reset,
## dev spieltest clear, horror set_password, sicherung ausser info) und die Entwickler-Seiten /dev/… (Notizen, Kontaktbogen) nur Anfragen von
## diesem PC (127.0.0.1 / ::1) oder vom verbundenen MoveEye an (der Leiter aus POST /state, letzte 10 s), und nur ausserhalb
## des Kinder-Modus (devtool.is_owner). Fremde Geräte bekommen {"ok": false, "error": "nur_lokal"} bzw. 404.
## Für Testläufe von einem anderen Rechner: Startoption «--fernsteuerung-offen» oder Umgebungsvariable
## MWSIM_FERNSTEUERUNG_OFFEN=1 (dann gilt die Prüfung des Absenders nicht; Kinder-Modus bleibt gesperrt).
## Hospiz «Ohne Passwort starten» (horror ohne_passwort, 31.10.2026): noch strenger - nur von diesem PC (127.0.0.1 / ::1), nie
## im Kinder-Modus, auch nicht mit --fernsteuerung-offen oder vom verbundenen MoveEye (dort gilt Passwort bzw. Besitzer, 639i).

const BOUNDARY := "mwsimframe"

var main                                   # the main script (world, cameras)
var server := TCPServer.new()
var clients: Array = []                    # {peer, buf, out, stream_cam, fps, last_sent, last_frame}
var port := 8765
var listening := false
var error_text := ""


var abgleich = null                       # P2 (abgleich.gd): the view shared with the leading MoveEye + the small hints


func ui_sync():
	"""abgleich.gd, made on the first use (a child of main: it draws the hints)"""
	if abgleich == null and main != null:
		abgleich = preload("res://scripts/abgleich.gd").new()
		abgleich.name = "Abgleich"
		abgleich.main = main
		main.add_child.call_deferred(abgleich)
	return abgleich


var beacon := PacketPeerUDP.new()
var beacon_t := 0.0


func start(p: int) -> void:
	if listening and p == port and server.is_listening():
		return                                        # 3D-3.98: already sending on this port (a second start broke it: «already in use»)
	if server.is_listening():
		server.stop()
	port = p
	beacon.set_broadcast_enabled(true)
	var err := server.listen(port, "*")
	listening = err == OK
	error_text = "" if listening else "Port %d is busy (another simulator running?)" % port


func stop() -> void:
	"""sending off: no more pictures, no more "here is a simulator" messages - MoveEye does not see the simulator
	(the channels of the demo MoveEye in the browser, web_moveeye.gd, stay: they are not this server)"""
	var keep: Array = []
	for c in clients:
		if c["peer"] is StreamPeerTCP:
			c["peer"].disconnect_from_host()
		else:
			keep.append(c)
	clients = keep
	server.stop()
	listening = false
	error_text = ""


func _send_beacon() -> void:
	"""every 2 s into the network: "here is a simulator" - MoveEye finds it by itself (UDP port 8764)"""
	var nm: String = main.beacon_name() if main.has_method("beacon_name") else preload("res://scripts/versionen.gd").label(main.VERSION)
	var cp: Dictionary = main.cpu_now() if main.has_method("cpu_now") else {}
	var msg := JSON.stringify({"mwsim": 1, "name": nm, "pc_cpu": cp.get("pc"), "sim_cpu": cp.get("sim"), "port": port, "version": main.VERSION, "host": main.host_name()}).to_utf8_buffer()
	for dest in ["255.255.255.255", "127.0.0.1"]:
		beacon.set_dest_address(dest, 8764)
		beacon.put_packet(msg)


func add_peer(peer) -> void:
	"""a connection from MoveEye: a StreamPeerTCP of the server, or (browser, web_moveeye.gd) one channel of the WebSocket
	to the demo MoveEye at the host - same methods (poll, get_status, get_available_bytes, get_data, put_partial_data,
	disconnect_from_host, get_connected_host)"""
	clients.append({"peer": peer, "buf": PackedByteArray(), "out": PackedByteArray(), "stream_cam": -1, "fps": 0.0,
			"last_sent": 0.0, "last_frame": -1, "close_after": false, "t0": Time.get_ticks_msec()})


func _process(_dt: float) -> void:
	if not listening and clients.is_empty():
		return
	if listening:
		var tnow := Time.get_ticks_msec() / 1000.0
		if tnow - beacon_t > 2.0:
			beacon_t = tnow
			_send_beacon()
		while server.is_connection_available():
			var tp: StreamPeerTCP = server.take_connection()
			tp.set_no_delay(true)
			add_peer(tp)
	var keep: Array = []
	for c in clients:
		var peer = c["peer"]                     # StreamPeerTCP or a channel of web_moveeye.gd (duck typed)
		peer.poll()
		var st: int = peer.get_status()
		if st != StreamPeerTCP.STATUS_CONNECTED and st != StreamPeerTCP.STATUS_CONNECTING:
			continue
		if c["stream_cam"] < 0:
			var n: int = peer.get_available_bytes()
			if n > 0:
				var r: Array = peer.get_data(n)
				if r[0] == OK:
					var bb: PackedByteArray = c["buf"]
					bb.append_array(r[1])
					c["buf"] = bb
			if c["out"].size() == 0 and not c["close_after"]:
				_try_request(c)
			elif c["out"].size() == 0 and c["close_after"] and Time.get_ticks_msec() - c["t0"] > 20000:
				continue
		else:
			_stream_tick(c)
		_flush(c)
		if c["close_after"] and c["out"].size() == 0:
			peer.disconnect_from_host()
			continue
		if c["stream_cam"] < 0 and c["out"].size() == 0 and Time.get_ticks_msec() - c["t0"] > 30000:
			peer.disconnect_from_host()          # idle connection
			continue
		keep.append(c)
	clients = keep


func stream_demand() -> Dictionary:
	"""pictures per second wanted per camera by the streams that are open (cam -> fps)"""
	var d := {}
	for c in clients:
		if c["stream_cam"] >= 0:
			d[c["stream_cam"]] = max(float(d.get(c["stream_cam"], 0.0)), float(c["fps"]))
	return d


func _flush(c: Dictionary) -> void:
	if c["out"].size() == 0:
		return
	var o: PackedByteArray = c["out"]
	var r: Array = c["peer"].put_partial_data(o)
	if r[0] == OK and int(r[1]) > 0:
		c["out"] = o.slice(int(r[1]))


func _try_request(c: Dictionary) -> void:
	var buf: PackedByteArray = c["buf"]
	var end := _find(buf, "\r\n\r\n".to_utf8_buffer())
	if end < 0:
		return
	var head := buf.slice(0, end).get_string_from_utf8()
	var lines := head.split("\r\n")
	var first := lines[0].split(" ")
	if first.size() < 2:
		c["close_after"] = true
		return
	var method := first[0]
	var target := first[1]
	var headers := {}
	for i in range(1, lines.size()):
		var p := lines[i].find(":")
		if p > 0:
			headers[lines[i].substr(0, p).strip_edges().to_lower()] = lines[i].substr(p + 1).strip_edges()
	var length := int(headers.get("content-length", "0"))
	if buf.size() < end + 4 + length:
		return                                   # body not complete yet
	var body := buf.slice(end + 4, end + 4 + length)
	c["buf"] = buf.slice(end + 4 + length)
	c["t0"] = Time.get_ticks_msec()
	var path := target
	var query := {}
	var q := target.find("?")
	if q >= 0:
		path = target.substr(0, q)
		for kv in target.substr(q + 1).split("&"):
			var e := kv.find("=")
			if e > 0:
				query[kv.substr(0, e)] = kv.substr(e + 1).uri_decode()
	_handle(c, method, path, query, body, c["peer"].get_connected_host())


func _find(hay: PackedByteArray, needle: PackedByteArray) -> int:
	if hay.size() < needle.size():
		return -1
	for i in range(hay.size() - needle.size() + 1):
		if hay[i] == needle[0]:
			var ok := true
			for j in range(1, needle.size()):
				if hay[i + j] != needle[j]:
					ok = false
					break
			if ok:
				return i
	return -1


func _send(c: Dictionary, code: int, body: PackedByteArray, ctype := "application/json", extra := {}) -> void:
	var reason: String = {200: "OK", 400: "Bad Request", 404: "Not Found", 500: "Error"}.get(code, "OK")
	var h := "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %d\r\nCache-Control: no-store\r\nConnection: keep-alive\r\n" % [code, reason, ctype, body.size()]
	for k in extra:
		h += "%s: %s\r\n" % [k, str(extra[k])]
	h += "\r\n"
	var o: PackedByteArray = c["out"]
	o.append_array(h.to_utf8_buffer())
	o.append_array(body)
	c["out"] = o


func _json(c: Dictionary, obj, code := 200) -> void:
	_send(c, code, JSON.stringify(obj).to_utf8_buffer())


static func ctl_open() -> bool:
	"""tests from another computer: --fernsteuerung-offen (after «--») or MWSIM_FERNSTEUERUNG_OFFEN=1"""
	return "--fernsteuerung-offen" in OS.get_cmdline_user_args() or OS.get_environment("MWSIM_FERNSTEUERUNG_OFFEN") == "1"


static func _local(host: String) -> bool:
	return host in ["::1", "::ffff:127.0.0.1", "localhost"] or host.begins_with("127.")


func trusted(host: String) -> bool:
	"""this PC, or the MoveEye that is connected now (leads the simulator) - and the owner (not the children's mode)"""
	if main == null or bool(main.get("kids_on")):
		return false
	if ctl_open() or _local(host):
		return true
	var mw_addr = main.get("mw_addr")
	var mw_t = main.get("mw_t")
	return mw_addr != null and str(mw_addr) == host and host != "" and mw_t != null and main.now() - float(mw_t) < 10.0


static func dangerous(d: Dictionary) -> bool:
	"""/control commands that delete or lock (Code-Prüfung M4)"""
	var a := str(d.get("action", ""))
	var w := str(d.get("do", ""))
	return (a == "werk" and w == "reset") or (a == "fehler" and w == "fix") or (a == "dev" and w == "spieltest" and str(d.get("what", "")) == "clear") \
			or (a == "horror" and w == "set_password") \
			or (a == "vorfuehrung" and w != "info") \
			or (a in ["press", "set"] and str(d.get("id", "")).begins_with("vorfuehrung_")) \
			or (a == "sicherung" and str(d.get("do", "info")) != "info") \
			or (a in ["press", "set"] and str(d.get("id", "")).begins_with("sicherung_"))   # Sicherung: ZIP with the horror hash, restore


func _handle(c: Dictionary, method: String, path: String, query: Dictionary, body: PackedByteArray, host: String) -> void:
	if main.smalltv != null and main.smalltv.wants(path):      # 3D-4.19: virtueller SmallTV (smalltv.gd), gleiche Schnittstelle wie das Gerät
		main.smalltv.handle(self, c, method, path, query, body, host)
		return
	if method == "POST" and path == "/state":
		var d = JSON.parse_string(body.get_string_from_utf8())
		if typeof(d) != TYPE_DICTIONARY:
			_json(c, {"ok": false, "error": "bad state"}, 400)
			return
		var lead: bool = main.on_state(d, host)
		var ab = ui_sync()
		if ab != null:
			ab.on_state(d, lead)                       # P2: the view of MoveEye (only the leader), level, lock, push, diag
		var rep: Dictionary = main.world_reply()
		if main.get("simint") != null:
			rep.merge(main.simint.reply(), true)       # 30.10.2026: servo faults, 5 V, thermal model, warm hand (simint.gd)
		if not lead:                                   # 3D-4.9: another MoveEye steers the simulator - this one only watches
			rep["follower"] = true
			rep["leader"] = main.mw_owner_name
			rep["mw_cmd"] = null
			if rep.get("ps5") != null:
				rep["ps5"] = {"an": false}            # PS5-Brücke: Port und Schlüssel nur an das führende MoveEye
		elif ab != null:
			var u: Dictionary = ab.reply()
			if not u.is_empty():
				rep["ui"] = u                          # P2: own view changes, the PIN of the operator mode, «update MoveEye»
		_json(c, rep)
		return
	if method == "POST" and path == "/control":
		var d2 = JSON.parse_string(body.get_string_from_utf8())
		var dc: Dictionary = d2 if typeof(d2) == TYPE_DICTIONARY else {}
		if dangerous(dc) and not trusted(host):
			_json(c, {"ok": false, "error": "nur_lokal", "msg": "only from this PC or the connected MoveEye (owner)"})
			return
		dc.erase("_von_lokal")                         # Hospiz «Ohne Passwort starten»: only this PC (not even the connected
		if _local(host) and not bool(main.get("kids_on")):   # MoveEye or --fernsteuerung-offen) - bergtal_horror.gd command
			dc["_von_lokal"] = true
		_json(c, main.control(dc))
		return
	if method == "POST" and path == "/speech":         # MoveEye 3.61+: die Ansage als WAV (simint.gd speech_in), nur vom verbundenen MoveEye
		if not trusted(host) or main.get("simint") == null:
			_json(c, {"ok": false, "error": "nur_lokal"}, 403)
			return
		_json(c, {"ok": main.simint.speech_in(body)})
		return
	if method == "POST" and path == "/upload":
		_json(c, {"ok": false, "error": "not supported"})
		return
	if method != "GET" and method != "HEAD":
		_json(c, {"ok": false, "error": "unknown path"}, 404)
		return
	if path.begins_with("/dataset/") and path.ends_with(".jpg"):          # Trainingsbilder (3D-3.44)
		var i := int(path.get_file().get_basename())
		var b: PackedByteArray = main.dataset.jpg(i)
		if b.is_empty():
			_json(c, {"ok": false, "error": "no such picture"}, 404)
		else:
			_send(c, 200, b, "image/jpeg")
		return
	if path.begins_with("/dev/"):                      # Entwicklertool 3: Kontaktbogen- und Notizen-Bilder (devtool_extra.gd http_get)
		if not trusted(host):                          # K2: the notes and the contact sheet are not for the whole WLAN
			_json(c, {"ok": false, "error": "not found"}, 404)
			return
		var dx = main.mehr.dev.extra if main.mehr != null and main.mehr.dev != null else null
		var fr: Array = dx.http_get(path) if dx != null else []
		if fr.is_empty():
			_json(c, {"ok": false, "error": "not found"}, 404)
		else:
			_send(c, 200, fr[0], fr[1])
		return
	match path:
		"/info":
			_json(c, main.info())
		"/control":
			_json(c, main.control_info())
		"/events":
			_json(c, {"v": 1, "events": main.events_since(int(query.get("since", "0")))})
		"/thermal.bin":
			var a: PackedFloat32Array = main.thermal_values()
			if a.size() == 0:
				_json(c, {"ok": false, "error": "no thermal picture yet"}, 404)
			else:
				_send(c, 200, a.to_byte_array(), "application/octet-stream", {"X-Width": main.TH_W, "X-Height": main.TH_H, "X-Unit": "C"})
		"/thermal.json":
			var a2: PackedFloat32Array = main.thermal_values()
			var arr := []
			for v in a2:
				arr.append(snappedf(v, 0.01))
			_json(c, {"v": 1, "w": main.TH_W, "h": main.TH_H, "unit": "C", "data": arr})
		"/game_qr.png":                                  # the QR code of the game (for the page of MoveEye) - 3D-3.20
			if main.game == null or not main.game.open:
				_json(c, {"ok": false, "error": "game not open"}, 404)
			else:
				var tq: ImageTexture = main.game.Qr.texture(main.game.address(), 8)
				_send(c, 200, tq.get_image().save_png_to_buffer() if tq != null else PackedByteArray(), "image/png")
		"/view.jpg":                                     # the simulator window (3D view with map, compass, buttons) - 3D-3.18
			main.view_want_t = main.now()
			main.view_request(query)                     # 3D-3.58: size, quality, WebP of the next pictures
			_send(c, 200, main.view_jpg, main.view_mime)
		"/view.mjpg":
			main.view_want_t = main.now()
			var fv := float(query.get("fps", "6"))
			c["fps"] = clampf(fv, 1.0, 12.0)
			main.view_fps = c["fps"]
			c["stream_cam"] = 3
			c["dock"] = str(query.get("dock", "")) == "1"   # 3D-4.x: MoveEye's simulator page: only the 3D view and the dock (padview.gd)
			var hv := "HTTP/1.1 200 OK\r\nContent-Type: multipart/x-mixed-replace; boundary=%s\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n" % BOUNDARY
			var ov: PackedByteArray = c["out"]
			ov.append_array(hv.to_utf8_buffer())
			c["out"] = ov
		_:
			var parts := path.strip_edges().trim_prefix("/").split("/")
			if parts.size() == 2 and parts[0] == "shut_pic":    # 3D-4.x: the photo of an «Auslöser» hit (for MoveEye's test inbox)
				var sj: PackedByteArray = main.game.shut.pic(int(parts[1].get_basename())) if main.game != null and main.game.shut != null else PackedByteArray()
				if sj.is_empty():
					_json(c, {"ok": false, "error": "no picture"}, 404)
				else:
					_send(c, 200, sj, "image/jpeg")
				return
			if parts.size() == 2 and parts[0] == "trailer_ton":  # Trailer im Browser (MoveEye 639n): ein Klang, MP3 aus klang/web/ oder WAV (trailer.gd wav_bytes)
				var tw: PackedByteArray = preload("res://scripts/trailer.gd").wav_bytes(parts[1].get_basename())
				if tw.is_empty():
					_json(c, {"ok": false, "error": "no such sound"}, 404)
				else:
					_send(c, 200, tw, "audio/wav" if tw.slice(0, 4).get_string_from_ascii() == "RIFF" else "audio/mpeg")
				return
			if parts.size() == 2 and parts[0] == "disc_pic":    # Erlebniswelt 20–23: the picture of entry <i> of the Entdeckungsbuch (this scene)
				var dj: PackedByteArray = main.entdecken.pic_bytes(str(query.get("scene", "")), int(parts[1].get_basename())) if main.entdecken != null else PackedByteArray()
				if dj.is_empty():
					_json(c, {"ok": false, "error": "no picture"}, 404)
				else:
					_send(c, 200, dj, "image/jpeg")
			if parts.size() == 2 and parts[0] == "story_pic":   # Geschichten-Menü: the picture of a story card (MoveEye 639i)
				var sp: PackedByteArray = main.spielbereich.regal.pic_bytes(parts[1].get_basename()) if main.spielbereich != null and main.spielbereich.regal != null else PackedByteArray()
				if sp.is_empty():
					_json(c, {"ok": false, "error": "no picture"}, 404)
				else:
					_send(c, 200, sp, "image/jpeg")
				return
			if parts.size() == 2 and parts[0] == "horror_pic":  # Horror-Modus: the picture of a «recording» (MoveEye 539a -> Verlauf)
				var hj: PackedByteArray = main.horror.pic(int(parts[1].get_basename())) if main.horror != null else PackedByteArray()
				if hj.is_empty():
					_json(c, {"ok": false, "error": "no picture"}, 404)
				else:
					_send(c, 200, hj, "image/jpeg")
				return
			if parts.size() == 2 and parts[0] == "game_pic":    # the «caught» photos (3D-3.25)
				var gj: PackedByteArray = main.game.gallery_jpg(int(parts[1].get_basename())) if main.game != null else PackedByteArray()
				if gj.is_empty():
					_json(c, {"ok": false, "error": "no picture"}, 404)
				else:
					_send(c, 200, gj, "image/jpeg")
				return
			if parts.size() == 3 and parts[0] == "cam" and parts[1].is_valid_int():
				var cam := int(parts[1])
				if cam < 0 or cam > 1:
					_json(c, {"ok": false, "error": "no such camera"}, 404)
					return
				var wt = main.get("weit")                    # (the second device, device.gd, has no wide camera object)
				if cam == 1 and wt != null and not wt.installed():
					_json(c, {"ok": false, "error": "wide camera not installed (blind cover)"}, 404)   # P9
					return
				var p5 = main.get("ps5") if cam == 0 else null   # PS5-Brücke («Bild von der PS5»): die Kopfkamera = Bild der Brücke
				if parts[2] == "snapshot.jpg":
					main.want_snapshot(cam)
					_send(c, 200, p5.jpg if p5 != null and p5.bild_aktiv() else main.latest_jpg(cam), "image/jpeg")
					return
				if parts[2] == "video.mjpg":
					var top: float = main.CAM_FPS[cam]
					if p5 != null and p5.bild_aktiv():
						top = maxf(top, float(p5.fps))          # PS5-Brücke: bis zu den fps der Karte (15 / 30)
					var f := float(query.get("fps", "0"))
					c["fps"] = min(top, max(1.0, f)) if f > 0 else top
					c["stream_cam"] = cam
					var h := "HTTP/1.1 200 OK\r\nContent-Type: multipart/x-mixed-replace; boundary=%s\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n" % BOUNDARY
					var o: PackedByteArray = c["out"]
					o.append_array(h.to_utf8_buffer())
					c["out"] = o
					return
			_json(c, {"ok": false, "error": "unknown path"}, 404)


func _unterwegs(c: Dictionary) -> int:
	"""Nr. sim-87: so viele Bytes dieser Verbindung hält Linux noch zurück (/proc/net/tcp6, tcp). Linux nimmt bei langsamer Verbindung
	mehrere MB an, put_partial_data meldet alles als gesendet, und die Bilder kämen viele Sekunden zu spät an. Andere Systeme: 0"""
	if OS.get_name() != "Linux" or not c["peer"] is StreamPeerTCP:
		return 0
	var ende := ":%04X" % c["peer"].get_connected_port()
	var hier := ":%04X" % c["peer"].get_local_port()
	for datei in ["/proc/net/tcp6", "/proc/net/tcp"]:
		var f := FileAccess.open(datei, FileAccess.READ)
		while f != null and not f.eof_reached():
			var z := f.get_line().split(" ", false)              # Nr, hier, dort, Zustand, ungesendet:ungelesen, …
			if z.size() > 4 and z[1].ends_with(hier) and z[2].ends_with(ende):
				return z[4].get_slice(":", 0).hex_to_int()
	return 0


func _stream_tick(c: Dictionary) -> void:
	var cam: int = c["stream_cam"]
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(c["last_sent"]) < 1.0 / max(1.0, float(c["fps"])) * 0.95:
		return
	if cam == 3:
		main.view_want_t = main.now()
		if bool(c.get("dock", false)) and main.padview != null:
			main.padview.dock_t = main.now()
	var p5 = main.get("ps5") if cam == 0 else null          # PS5-Brücke: Bild und Nummer der Brücke statt der 3D-Kopfkamera
	var von_ps5: bool = p5 != null and p5.bild_aktiv()
	var n: int = main.view_no if cam == 3 else (p5.bild_key() if von_ps5 else main.frame_no[cam])
	if n == c["last_frame"]:
		return
	if c["out"].size() > 0 or _unterwegs(c) > int(c.get("bild", 0)) / 2:
		return                                   # Nr. sim-87: das letzte Bild ist noch nicht weg - danach kommt gleich das neuste, alte stauen sich nicht
	if cam == 3:
		main.view_mjpg_t = main.now()
		if main.view_mime != "image/jpeg":
			return                                   # the next picture comes as JPEG
	var jpg: PackedByteArray = main.view_jpg if cam == 3 else (p5.jpg if von_ps5 else main.latest_jpg(cam))
	if jpg.size() == 0:
		return
	var h := "--%s\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % [BOUNDARY, jpg.size()]
	var o: PackedByteArray = c["out"]
	o.append_array(h.to_utf8_buffer())
	o.append_array(jpg)
	o.append_array("\r\n".to_utf8_buffer())
	c["out"] = o
	c["last_sent"] = now
	c["last_frame"] = n
	c["bild"] = jpg.size()
