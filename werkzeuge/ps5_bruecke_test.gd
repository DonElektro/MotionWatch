extends SceneTree
## Test PS5-Brücke im Simulator (scripts/ps5_bruecke.gd, docs/PS5_Bruecke_Schnittstelle.md) - ohne Bild, ohne PS5, ohne Windows:
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/ps5_bruecke_test.gd"   (absoluter Pfad nötig)
## Eine Attrappe der Brücke (Python, über MWSIM_PS5_BRUECKE) schreibt ihre Argumente in eine Datei und beantwortet /status,
## /frame.jpg, POST /einstellungen und POST /ende wie im Vertrag (Abschnitt 1). Geprüft: ab Werk aus / Bild an / 1280 × 720 /
## 10 fps / «chiaki»; ohne MoveEye kein Start; mit MoveEye Start mit genau den Argumenten des Vertrags und einem neuen
## Schlüssel (16 hex) je Start, der nie in der Einstellungs-Datei steht; world_reply «ps5» {an, bereit, port, k, fenster, fps};
## Zustand auf der Karte (fps, Pakete, Hinweis kein ViGEmBus); Bild nur, wenn MoveEye die Kopfkamera holt; Auflösung / fps
## = POST /einstellungen; Verbindung weg / Schalter aus / Simulator endet = POST /ende und Prozess weg; Einstellungen gemerkt;
## die Felder in schnittstelle.json und in main.gd / net.gd / device.gd; alle Texte in de / en / fr / it / rm.
## Linux (Sim 3.111.0): Knopf «chiaki-ng installieren» (nur leere Wunsch-Datei) / «chiaki-ng starten» (flatpak run, einmal),
## Status des Dienstes (nur bekannte Wörter), «Controller-Recht» (udev-Regel) - alles in einer Ersatz-Wurzel (MWSIM_PS5_HP_WURZEL).
## Ende: «PS5-Brücke-Test OK» oder «SCRIPT ERROR: PS5-Brücke-Test: …» (Exit-Code 0 / 1).

const T = preload("res://scripts/i18n.gd")
var errs := []
var dir := ""
var P
var jpg_bytes := PackedByteArray()

const ATTRAPPE := """import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
D = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1:]
def arg(n, d=None):
    return a[a.index(n) + 1] if n in a else d
with open(os.path.join(D, "argv_%d.json" % os.getpid()), "w") as f:
    json.dump(a, f)
with open(os.path.join(D, "argv.json"), "w") as f:
    json.dump(a, f)
port = int(arg("--port-bild", "8772"))
class H(BaseHTTPRequestHandler):
    def log_message(self, *x):
        pass
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/status":
            b = json.dumps({"v": 1, "ok": True, "fenster": True, "fps": 9.8, "bild": [int(arg("--breite")), int(arg("--hoehe"))],
                            "steuer": {"pakete": 1234, "letztes_ms": 16, "pad": "kein_vigem"}, "fehler": ""}).encode()
            self._send(200, b, "application/json")
        elif self.path == "/frame.jpg":
            with open(os.path.join(D, "frame.jpg"), "rb") as f:
                self._send(200, f.read(), "image/jpeg")
        else:
            self._send(404, b"{}", "application/json")
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        if self.path == "/einstellungen":
            with open(os.path.join(D, "einst.json"), "wb") as f:
                f.write(body)
            self._send(200, b'{"ok": true}', "application/json")
        elif self.path == "/ende":
            with open(os.path.join(D, "ende_%d" % os.getpid()), "w") as f:
                f.write("1")
            self._send(200, b'{"ok": true}', "application/json")
            threading.Thread(target=lambda: (srv.shutdown(), os._exit(0))).start()
        else:
            self._send(404, b"{}", "application/json")
srv = ThreadingHTTPServer(("127.0.0.1", port), H)
srv.serve_forever()
"""


func ok(what: String, cond: bool) -> void:
	if not cond:
		errs.append(what)


func _fake_main() -> Node:
	var s := GDScript.new()
	s.source_code = """extends Node
var verb := false
var net = null
var snap_want := [0.0, 0.0]
var fold_bodies := []
var top_cards := []
var sub_bodies := []
func now() -> float:
	return Time.get_unix_time_from_system()
func connected() -> bool:
	return verb
"""
	s.reload()
	var m := Node.new()
	m.set_script(s)
	return m


func _warte(c: Callable, s: float) -> bool:
	var bis := Time.get_ticks_msec() + int(s * 1000.0)
	while Time.get_ticks_msec() < bis:
		if c.call():
			return true
		await process_frame
	return c.call()


func _argv() -> Array:
	var p := dir + "/argv.json"
	if not FileAccess.file_exists(p):
		return []
	var a = JSON.parse_string(FileAccess.get_file_as_string(p))
	return a if typeof(a) == TYPE_ARRAY else []


func _texts(n: Node, out: PackedStringArray) -> void:
	if n is Label or n is Button or n is LineEdit:
		out.append(str(n.get("text")))
	if n is OptionButton:
		for i in range((n as OptionButton).item_count):
			out.append((n as OptionButton).get_item_text(i))
	for c in n.get_children():
		_texts(c, out)


func _initialize() -> void:
	_lauf()


func _lauf() -> void:
	P = load("res://scripts/ps5_bruecke.gd")
	dir = OS.get_environment("PS5_TEST_DIR")
	if dir == "":
		dir = "/tmp/mw_ps5_test_%d" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(dir)
	var f := FileAccess.open(dir + "/ps5_bruecke.py", FileAccess.WRITE)
	f.store_string(ATTRAPPE)
	f.close()
	var img := Image.create(64, 36, false, Image.FORMAT_RGB8)
	img.fill(Color(0.2, 0.4, 0.8))
	jpg_bytes = img.save_jpg_to_buffer(0.8)
	f = FileAccess.open(dir + "/frame.jpg", FileAccess.WRITE)
	f.store_buffer(jpg_bytes)
	f.close()
	OS.set_environment("MWSIM_PS5_BRUECKE", dir + "/ps5_bruecke.py")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(P.FILE))

	# 1. kleine Teile
	var k1: String = P.neuer_schluessel()
	var k2: String = P.neuer_schluessel()
	var hex := RegEx.new()
	hex.compile("^[0-9a-f]{16}$")
	ok("Schlüssel 16 hex: " + str(k1.length()), hex.search(k1) != null and hex.search(k2) != null and k1 != k2)
	ok("Fenstertitel: leer = chiaki", P.norm_fenster("  ") == "chiaki")
	ok("Fenstertitel: ohne Anführungszeichen / Steuerzeichen", P.norm_fenster("chi\"aki\n") == "chiaki")
	ok("Fenstertitel: höchstens 64 Zeichen", P.norm_fenster("x".repeat(100)).length() == 64)
	ok("Auflösung unbekannt = 1280 × 720", P.aufl_index(1000, 1000) == 1 and P.aufl_index(854, 480) == 0 and P.aufl_index(1920, 1080) == 2)
	var ns: Dictionary = P.norm_status({"ok": "ja", "fps": "9", "steuer": {"pakete": -5, "pad": "rm -rf"}, "fehler": 7})
	ok("Status mit falschen Typen: sicher", not ns["ok"] and ns["fps"] == 0.0 and ns["pakete"] == 0 and ns["pad"] == "aus" and ns["fehler"] == "")
	ok("Status pad kein_uinput (Linux, Sim 3.110.0) bleibt", P.norm_status({"steuer": {"pad": "kein_uinput"}})["pad"] == "kein_uinput")
	var pr: Array = P.programm()
	ok("Programm = Attrappe mit python3: " + str(pr), pr.size() == 2 and str(pr[1][0]).ends_with("ps5_bruecke.py"))

	# 2. ab Werk
	var m := _fake_main()
	root.add_child(m)
	var h = P.new()
	h.main = m
	h.port_bild = 18772 + OS.get_process_id() % 400
	h.port_steuer = h.port_bild - 1
	m.add_child(h)
	var box := VBoxContainer.new()
	root.add_child(box)
	h.build(box)
	ok("ab Werk: aus, Bild an, 1280 × 720, 10 fps, chiaki", not h.an and h.bild and h.breite == 1280 and h.hoehe == 720 and h.fps == 10 and h.fenster == "chiaki")
	ok("ab Werk: world_reply {an: false}", h.reply() == {"an": false})
	var names := PackedStringArray()
	_texts(box, names)
	var all := " | ".join(names)
	ok("Karte mit Schaltern, Auflösung, fps, Fenstertitel, Zustand: " + all, all.contains(T.t("PS5-Brücke")) and all.contains(T.t("PS5-Brücke an"))
			and all.contains(T.t("Bild von der PS5")) and all.contains("854 × 480") and all.contains("1920 × 1080") and all.contains("30")
			and all.contains(T.t("Fenstertitel")) and all.contains("chiaki") and all.contains(T.t("Brücke: aus")))
	ok("Karte in den Listen des Bedienfelds", m.fold_bodies.size() == 1 and m.top_cards.size() == 1 and m.sub_bodies.size() == 1)

	# 3. an, aber MoveEye nicht verbunden: kein Start
	h.set_an(true)
	await _warte(func(): return false, 0.5)
	ok("ohne MoveEye: nicht gestartet, wartet", not h.laeuft() and h.grund == "warten" and _argv().is_empty() and h.reply() == {"an": false})

	# 4. MoveEye verbunden: Start mit den Argumenten des Vertrags
	m.verb = true
	await _warte(func(): return h.laeuft() and not _argv().is_empty(), 5.0)
	var a := _argv()
	ok("gestartet", h.laeuft())
	var soll := ["--port-bild", str(h.port_bild), "--port-steuer", str(h.port_steuer), "--schluessel", h._k, "--breite", "1280", "--hoehe", "720",
			"--fps", "10", "--fenster", "chiaki"]
	ok("Argumente wie Vertrag 1: " + str(a.slice(0, 4)), a == soll)
	var key1: String = h._k
	ok("Schlüssel 16 hex", hex.search(key1) != null)
	await _warte(func(): return h.bereit(), 5.0)
	var r: Dictionary = h.reply()
	ok("world_reply nach Vertrag 3: " + str(r.keys()), r.get("an") == true and r.get("bereit") == true and r.get("port") == h.port_steuer
			and r.get("k") == key1 and r.get("fenster") == true and absf(float(r.get("fps", 0)) - 9.8) < 0.01
			and r.keys().size() == 6)
	var zt: String = h.zustand_text()
	ok("Zustand: läuft, Fenster, fps, Pakete, ViGEmBus: " + zt, zt.contains(T.t("Brücke: läuft")) and zt.contains(T.t("chiaki-Fenster gefunden"))
			and zt.contains("9.8") and zt.contains("1234") and zt.contains("ViGEmBus"))

	# 5. Bild nur, wenn MoveEye die Kopfkamera holt
	await _warte(func(): return false, 0.4)
	ok("ohne Bedarf kein Bild", h.jpg.is_empty() and not h.bild_aktiv())
	m.snap_want[0] = m.now()
	await _warte(func(): return h.bild_aktiv(), 4.0)
	ok("Bild der Brücke geholt", h.bild_aktiv() and h.jpg == jpg_bytes and h.bild_key() > 1000000000)
	h.set_bild(false)
	ok("Schalter «Bild von der PS5» aus: 3D-Welt", not h.bild_aktiv())
	h.set_bild(true)

	# 6. Auflösung / fps ohne Neustart
	h.set_aufl(0)
	h.set_fps(5)
	await _warte(func(): return FileAccess.file_exists(dir + "/einst.json") and str(JSON.parse_string(FileAccess.get_file_as_string(dir + "/einst.json"))).contains("854"), 4.0)
	var e = JSON.parse_string(FileAccess.get_file_as_string(dir + "/einst.json")) if FileAccess.file_exists(dir + "/einst.json") else {}
	ok("POST /einstellungen {breite, hoehe, fps}: " + str(e), typeof(e) == TYPE_DICTIONARY and int(e.get("breite", 0)) == 854
			and int(e.get("hoehe", 0)) == 480 and int(e.get("fps", 0)) in [5, 10])
	await _warte(func(): return false, 0.3)
	e = JSON.parse_string(FileAccess.get_file_as_string(dir + "/einst.json")) if FileAccess.file_exists(dir + "/einst.json") else {}
	ok("fps 5 kommt an: " + str(e), typeof(e) == TYPE_DICTIONARY and int(e.get("fps", 0)) == 5)
	ok("ohne Neustart", h._k == key1 and h.laeuft())

	# 7. Schlüssel nie in der Einstellungs-Datei
	var sf := FileAccess.get_file_as_string(ProjectSettings.globalize_path(P.FILE))
	ok("Einstellungen gespeichert, ohne Schlüssel: " + sf, sf.contains("\"an\": true") and sf.contains("854") and not sf.contains(key1))

	# 8. Verbindung weg: /ende, Prozess weg; wieder da: neuer Schlüssel
	var pid1: int = h.pid
	m.verb = false
	await _warte(func(): return not OS.is_process_running(pid1), 4.0)
	ok("Verbindung weg: gestoppt", not h.laeuft() and h.reply() == {"an": false} and h.grund == "warten")
	ok("Verbindung weg: POST /ende, Prozess beendet", not OS.is_process_running(pid1) and FileAccess.file_exists(dir + "/ende_%d" % pid1))
	m.verb = true
	await _warte(func(): return h.laeuft(), 5.0)
	await _warte(func(): return h.bereit(), 5.0)
	ok("wieder verbunden: neuer Start, neuer Schlüssel", h.laeuft() and h._k != key1 and hex.search(h._k) != null and h.reply().get("k") == h._k)
	a = _argv()
	ok("neuer Start mit 854 × 480 / 5 fps: " + str(a), a.size() == 14 and a[7] == "854" and a[9] == "480" and a[11] == "5")

	# 9. anderer Fenstertitel = Neustart
	var pid2: int = h.pid
	h.set_fenster("Remote Play")
	await _warte(func(): return h.laeuft() and h.pid != pid2, 5.0)
	await _warte(func(): return _argv().size() == 14 and str(_argv()[13]) == "Remote Play", 3.0)   # argv.json schreibt die Attrappe erst nach dem Start
	a = _argv()
	ok("Fenstertitel: Neustart mit --fenster: " + str(a), not OS.is_process_running(pid2) and a.size() == 14 and a[13] == "Remote Play")

	# 10. Schalter aus
	var pid3: int = h.pid
	h.set_an(false)
	await _warte(func(): return not OS.is_process_running(pid3), 4.0)
	ok("Schalter aus: gestoppt", not h.laeuft() and not OS.is_process_running(pid3) and h.reply() == {"an": false} and h.grund == "inaktiv")

	# 11. Simulator endet
	h.set_an(true)
	await _warte(func(): return h.laeuft(), 5.0)
	await _warte(func(): return h.bereit(), 5.0)
	var pid4: int = h.pid
	h.ende()
	ok("Simulator endet: /ende und Prozess weg", not OS.is_process_running(pid4) and FileAccess.file_exists(dir + "/ende_%d" % pid4))

	var neu_gestartet: bool = await _warte(func(): return h.laeuft(), 0.6)
	ok("nach dem Ende kein neuer Start", not neu_gestartet)
	m.verb = false

	# 12. gemerkt
	var h2 = P.new()
	m.add_child(h2)
	ok("Einstellungen gemerkt", h2.an and h2.bild and h2.breite == 854 and h2.hoehe == 480 and h2.fps == 5 and h2.fenster == "Remote Play")
	h2.queue_free()

	# 13. Schnittstelle: Liste und Quellen
	var L = JSON.parse_string(FileAccess.get_file_as_string("res://schnittstelle.json"))
	ok("schnittstelle.json world_reply «ps5»", typeof(L) == TYPE_DICTIONARY and (L.get("world_reply", {}) as Dictionary).has("ps5"))
	var mg := FileAccess.get_file_as_string("res://scripts/main.gd")
	ok("main.gd world_reply sendet «ps5»", mg.contains("r[\"ps5\"] = ps5.reply()"))
	var ng := FileAccess.get_file_as_string("res://scripts/net.gd")
	ok("net.gd: Kopfkamera aus der Brücke, Zuschauer ohne Schlüssel", ng.contains("p5.bild_aktiv()") and ng.contains("rep[\"ps5\"] = {\"an\": false}"))
	var dg := FileAccess.get_file_as_string("res://scripts/device.gd")
	ok("device.gd: Gerät 2 ohne Schlüssel", dg.contains("r[\"ps5\"] = {\"an\": false}"))
	ok("kein Schlüssel im Protokoll (print ohne _k)", not FileAccess.get_file_as_string("res://scripts/ps5_bruecke.gd").contains("_k]"))

	# 15. chiaki-ng am Simulator-PC (Linux, Sim 3.111.0): Knopf installieren / starten, Controller-Recht - in einer Ersatz-Wurzel
	var hw := dir + "/hp"
	DirAccess.make_dir_recursive_absolute(hw)
	OS.set_environment(P.ENV_WURZEL, hw)
	var h3 = P.new()
	h3.main = m
	m.add_child(h3)
	var box3 := VBoxContainer.new()
	root.add_child(box3)
	h3.build(box3)
	var bc: Button = h3._w.get("chiaki")
	ok("Linux: Knopf «chiaki-ng installieren» in der Karte", bc != null and bc.text == T.t("chiaki-ng installieren"))
	var zc: String = "\n".join(h3.chiaki_zeilen())
	ok("Controller-Recht fehlt, chiaki-ng nur am Simulator-PC: " + zc, zc.contains(T.t("Controller-Recht: fehlt – kommt mit dem nächsten Update"))
			and zc.contains(T.t("chiaki-ng: nicht installiert (der Knopf geht nur am Simulator-PC)")))
	ok("ohne Ordner des Kiosks: kein Wunsch", not h3.chiaki_installieren() and not FileAccess.file_exists(hw + P.CHIAKI_WUNSCH))
	DirAccess.make_dir_recursive_absolute(hw + "/run/moveeye-spiel")
	DirAccess.make_dir_recursive_absolute(hw + "/run/moveeye-chiaki")
	bc.pressed.emit()
	var wf := FileAccess.open(hw + P.CHIAKI_WUNSCH, FileAccess.READ)
	ok("Knopf: nur die leere Wunsch-Datei", wf != null and wf.get_length() == 0)
	wf = null
	ok("Zustand: Wunsch gesendet", "\n".join(h3.chiaki_zeilen()).contains(T.t("chiaki-ng: Wunsch gesendet – wartet auf den Dienst …")))
	var sjs := func(schritt: String, ok_: bool) -> void:
		var stf := FileAccess.open(hw + P.CHIAKI_STATUS, FileAccess.WRITE)
		stf.store_string(JSON.stringify({"schritt": schritt, "ok": ok_, "t": int(Time.get_unix_time_from_system()) + 1}))
		stf.close()
		h3._chiaki_st_t = -100.0
	sjs.call("laden", true)
	ok("Status des Dienstes: wird geladen", "\n".join(h3.chiaki_zeilen()).contains(T.t("chiaki-ng: wird geladen (einige Minuten) …")))
	sjs.call("fehler_laden", false)
	ok("Status des Dienstes: fehlgeschlagen + Protokoll", "\n".join(h3.chiaki_zeilen()).contains(T.t("chiaki-ng: Installation fehlgeschlagen – Protokoll: /var/log/moveeye-hp-update.log")))
	sjs.call("rm -rf /", true)
	ok("Status mit fremdem Wort: nicht übernommen", h3.chiaki_status().is_empty())
	DirAccess.make_dir_recursive_absolute(hw + P.UINPUT_REGEL.get_base_dir())
	var rf := FileAccess.open(hw + P.UINPUT_REGEL, FileAccess.WRITE)
	rf.close()
	ok("Controller-Recht: ok, sobald die Regel da ist", "\n".join(h3.chiaki_zeilen()).contains(T.t("Controller-Recht: ok")))
	DirAccess.make_dir_recursive_absolute(hw + P.CHIAKI_FLATPAK)
	DirAccess.make_dir_recursive_absolute(hw + "/usr/bin")
	var ff := FileAccess.open(hw + "/usr/bin/flatpak", FileAccess.WRITE)
	ff.store_string("#!/bin/sh\necho \"$@\" > \"%s/flatpak_args\"\nsleep 20\n" % dir)
	ff.close()
	OS.execute("chmod", ["755", hw + "/usr/bin/flatpak"])
	h3._tick_zustand()
	ok("installiert: derselbe Knopf heisst «chiaki-ng starten»", bc.text == T.t("chiaki-ng starten") and "\n".join(h3.chiaki_zeilen()).contains(T.t("chiaki-ng: installiert")))
	bc.pressed.emit()
	# 23.12.2026: die Shell legt die Datei leer an und schreibt erst danach: auf den Inhalt warten, nicht auf die Datei
	await _warte(func(): return FileAccess.file_exists(dir + "/flatpak_args") and FileAccess.get_file_as_string(dir + "/flatpak_args").ends_with("\n"), 4.0)
	ok("starten: flatpak run io.github.streetpea.Chiaki4deck", FileAccess.get_file_as_string(dir + "/flatpak_args").strip_edges() == "run io.github.streetpea.Chiaki4deck"
			and h3.chiaki_pid > 0 and "\n".join(h3.chiaki_zeilen()).contains(T.t("chiaki-ng: läuft")))
	var cp: int = h3.chiaki_pid
	bc.pressed.emit()
	ok("zweimal drücken: kein zweites chiaki-ng", h3.chiaki_pid == cp)
	OS.kill(cp)
	OS.set_environment(P.ENV_WURZEL, "")
	h3.queue_free()

	# 14. alle Texte in allen Sprachen
	var src := FileAccess.get_file_as_string("res://scripts/ps5_bruecke.gd")
	var rx := RegEx.new()
	rx.compile("T\\.t\\(\"((?:[^\"\\\\]|\\\\.)*)\"")
	var n := 0
	for mt in rx.search_all(src):
		var de: String = mt.get_string(1)
		n += 1
		for lg in ["en", "fr", "it", "rm"]:
			var tr_: String = T.lookup(de, lg)
			if tr_ == "" or tr_ == de:
				errs.append("Text ohne %s: %s" % [lg, de])
	ok("Texte gefunden (%d)" % n, n >= 20)

	h.ende()
	OS.execute("rm", ["-rf", dir])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(P.FILE))
	if errs.is_empty():
		print("PS5-Brücke-Test OK (%d Texte in 5 Sprachen)" % n)
		quit(0)
	else:
		printerr("SCRIPT ERROR: PS5-Brücke-Test (%d): " % errs.size() + " | ".join(errs.slice(0, 12)))
		quit(1)
