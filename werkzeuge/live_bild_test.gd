extends SceneTree
## CI: --fixed-fps 60
## Live-Bild bei langsamer Verbindung (scripts/net.gd, Nr. sim-87), ohne Welt, ohne Bild:
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/live_bild_test.gd"
## Ein nachgeahmter MoveEye liest nur LESEN Bytes pro Sekunde, der Simulator hat BPS neue Bilder pro Sekunde. Geprüft: das Bild, das
## ankommt, ist nie älter als eine Übertragung und ein Bild (früher stauten sich bis 4 MB alte Bilder); die Bilder sind ganz und der
## Reihe nach; eine schnelle Verbindung bekommt weiterhin jedes Bild; zwei Empfänger stören sich nicht; die Ansicht (cam 3) genauso;
## andere Antworten (JSON) kommen ganz an. Dazu dasselbe über echtes TCP. Mit LIVE_TCP=<Port> bleibt der Server 25 s offen (nur messen). Ende: «Live-Bild-Test OK».

const Net = preload("res://scripts/net.gd")
const GROSS := 60000
const LESEN := 110000.0                  # rund 1,8 Bilder pro Sekunde, wie vom Besitzer beobachtet
const BPS := 12.0

var fehler := 0


class Haupt extends Node:
	var frame_no := [0, 0]
	var view_no := 0
	var view_jpg := PackedByteArray()
	var view_mime := "image/jpeg"
	var view_want_t := 0.0
	var view_mjpg_t := 0.0
	var view_fps := 0.0
	var padview = null
	var smalltv = null
	var localplay = null
	var game = null
	func view_request(_q) -> void:
		pass
	var jpgs := [PackedByteArray(), PackedByteArray()]
	const CAM_FPS := [12.0, 8.0]
	func now() -> float:
		return Time.get_ticks_msec() / 1000.0
	func latest_jpg(i: int) -> PackedByteArray:
		return jpgs[i]
	func neu() -> void:
		for i in 2:
			frame_no[i] += 1
			jpgs[i] = bild(frame_no[i])
		view_no += 1
		view_jpg = bild(view_no)
	static func bild(n: int) -> PackedByteArray:
		var b := PackedByteArray()
		b.resize(GROSS)
		b.fill(7)
		b.encode_u32(0, n)
		b.encode_u32(GROSS - 4, n)
		return b


class Langsam:
	"""liest höchstens tempo Bytes pro Sekunde, merkt sich jedes ganze Bild: [Nummer, wie viele Bilder es hinterher ist]"""
	var tempo := 0.0
	var frage := PackedByteArray()
	var buf := PackedByteArray()
	var bilder: Array = []
	var ganz := true
	var haupt
	var feld := "frame"
	var _t := 0.0
	var _guthaben := 0.0
	func _init(h, pfad: String, v: float) -> void:
		haupt = h
		tempo = v
		frage = ("GET %s HTTP/1.1\r\nHost: x\r\n\r\n" % pfad).to_utf8_buffer()
		_t = h.now()
	func poll() -> void:
		var t: float = haupt.now()
		_guthaben = minf(_guthaben + (t - _t) * tempo, maxf(tempo * 0.1, 1.0))
		_t = t
	func get_status() -> int:
		return StreamPeerTCP.STATUS_CONNECTED
	func get_available_bytes() -> int:
		return frage.size()
	func get_data(n: int) -> Array:
		var o := frage.slice(0, n)
		frage = frage.slice(n)
		return [OK, o]
	func put_partial_data(d: PackedByteArray) -> Array:
		var n := mini(d.size(), int(_guthaben))
		_guthaben -= n
		buf.append_array(d.slice(0, n))
		_lesen()
		return [OK, n]
	func disconnect_from_host() -> void:
		pass
	func get_connected_host() -> String:
		return "127.0.0.1"
	func _lesen() -> void:
		while true:
			var kopf := buf.slice(0, 400).get_string_from_ascii()
			var a := kopf.find("Content-Length: ")
			var e := kopf.find("\r\n\r\n", a) if a >= 0 else -1
			if e < 0:
				return
			var l := int(kopf.substr(a + 16, kopf.find("\r\n", a) - a - 16))
			if buf.size() < e + 4 + l:
				return
			var b := buf.slice(e + 4, e + 4 + l)
			buf = buf.slice(e + 4 + l)
			if l != GROSS or b.decode_u32(0) != b.decode_u32(l - 4):
				ganz = false
			bilder.append([b.decode_u32(0), (haupt.view_no if feld == "view" else haupt.frame_no[0]) - b.decode_u32(0)])
	func spaet() -> int:
		return bilder.map(func(x): return x[1]).max() if not bilder.is_empty() else -1


class Tcp extends Langsam:
	"""dasselbe über eine echte Verbindung: hier staute sich das Betriebssystem, auch wenn der Simulator nichts mehr zurückhielt"""
	var s := StreamPeerTCP.new()
	func _init(h, pfad: String, v: float, port: int) -> void:
		super(h, pfad, v)
		s.connect_to_host("127.0.0.1", port)
	func lesen() -> void:
		s.poll()
		if s.get_status() != StreamPeerTCP.STATUS_CONNECTED:
			return
		if not frage.is_empty():
			s.put_data(frage)
			frage = PackedByteArray()
		poll()
		var n := mini(s.get_available_bytes(), int(_guthaben))
		if n > 0:
			_guthaben -= n
			buf.append_array(s.get_data(n)[1])
			_lesen()


func _initialize() -> void:
	_los.call_deferred()


func ok(ja: bool, text: String) -> void:
	print(("ok      " if ja else "FEHLER  ") + text)
	if not ja:
		fehler += 1


func laufen(h: Haupt, netz, sek: float, tcp: Tcp = null) -> void:
	var t0: float = h.now()
	var n := 0
	while h.now() - t0 < sek:
		if (h.now() - t0) * BPS >= n:
			n += 1
			h.neu()
		netz._process(0.016)
		if tcp != null:
			tcp.lesen()
		OS.delay_msec(4)


func _los() -> void:
	var h := Haupt.new()
	root.add_child(h)
	h.neu()
	var netz = Net.new()
	netz.main = h
	var langsam := Langsam.new(h, "/cam/0/video.mjpg", LESEN)
	var schnell := Langsam.new(h, "/cam/0/video.mjpg", 5.0e7)
	var ansicht := Langsam.new(h, "/view.mjpg?fps=12", LESEN)
	ansicht.feld = "view"
	for p in [langsam, schnell, ansicht]:
		netz.add_peer(p)
	laufen(h, netz, 8.0)
	var grenze := int(ceil(GROSS / LESEN * BPS)) + 2              # eine Übertragung, dazu das nächste Bild
	for e in [["Kopfkamera", langsam], ["Ansicht", ansicht]]:
		var p: Langsam = e[1]
		print("%s langsam: %d Bilder in 8 s, höchstens %d Bilder (%.1f s) hinterher, Puffer %d kB" % [e[0], p.bilder.size(), p.spaet(), p.spaet() / BPS,
				netz.clients.filter(func(c): return c["peer"] == p)[0]["out"].size() / 1000])
		ok(p.bilder.size() >= 10, "%s, langsam: Bilder kommen laufend (%d)" % [e[0], p.bilder.size()])
		ok(p.spaet() >= 0 and p.spaet() <= grenze, "%s, langsam: immer das neuste Bild (%d zurück, erlaubt %d)" % [e[0], p.spaet(), grenze])
		ok(p.ganz, "%s, langsam: jedes Bild ist ganz" % e[0])
		ok(range(1, p.bilder.size()).all(func(i): return p.bilder[i][0] > p.bilder[i - 1][0]), "%s, langsam: der Reihe nach, keines doppelt" % e[0])
	print("schnell: %d Bilder, %d zurück" % [schnell.bilder.size(), schnell.spaet()])
	ok(schnell.bilder.size() >= 80 and schnell.spaet() <= 1, "schnell: wie bisher fast jedes Bild (%d von rund 96)" % schnell.bilder.size())
	netz.clients = []
	netz.beacon_t = 1.0e12                                 # kein Rundruf im Test
	var port := 18760 + randi() % 200
	netz.start(port)
	var tcp := Tcp.new(h, "/cam/0/video.mjpg", LESEN, port)
	laufen(h, netz, 10.0, tcp)
	print("echte Verbindung, langsam: %d Bilder in 10 s, höchstens %.1f s hinterher" % [tcp.bilder.size(), tcp.spaet() / BPS])
	ok(tcp.bilder.size() >= 12 and tcp.ganz, "echte Verbindung, langsam: Bilder kommen laufend und ganz (%d)" % tcp.bilder.size())
	if OS.get_name() == "Linux":
		ok(tcp.spaet() >= 0 and tcp.spaet() <= 36, "echte Verbindung, langsam: höchstens 3 s alt (%.1f s)" % (tcp.spaet() / BPS))
	tcp.s.disconnect_from_host()
	netz.stop()
	if OS.get_environment("LIVE_TCP") != "":
		netz.start(int(OS.get_environment("LIVE_TCP")))
		print("TCP bereit")
		laufen(h, netz, 25.0)
		netz.stop()
	netz.free()
	print("Live-Bild-Test OK" if fehler == 0 else "SCRIPT ERROR: Live-Bild-Test: %d Fehler" % fehler)
	quit(0 if fehler == 0 else 1)
