extends SceneTree
## Test «Ton hörbar» (Nr. sim-61), ohne Bild und ohne Soundkarte (der Ersatz-Treiber mischt mit, gemessen wird auf «Master»):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/ton_ausgang_test.gd" -- --no-update --no-tour
## 1. Kein Skript hängt einen Bus mit add_bus() an (Godot 4.3 im Browser: Busse im Kreis, alles stumm); Busse → Master.
## 2. Pegel der normalen Szene, bei Regen und bei «Frei erkunden»: hörbar (alt -61 / -49 dBFS), nicht übersteuert; Regler 0 = still.
## 3. Der Regler bleibt, wie er gespeichert ist; was MoveEye als Mikrofon-Pegel bekommt, hängt nicht am Regler.
## 4. Die Zeile «Kein Ton-Ausgang gefunden» steht im Menü unter Lautsprecher und erscheint nur ohne Ausgang.
## Ende: «Ton-Ausgang-Test OK» oder «SCRIPT ERROR: Ton-Ausgang-Test: …» (Exit-Code 0 / 1).

var errs := []
var m = null
var cap: AudioEffectCapture


func _init() -> void:
	_start.call_deferred()


func _ok(was: String, gut: bool) -> void:
	print(("ok   " if gut else "ROT  ") + was)
	if not gut:
		errs.append(was)


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _pegel(s: float) -> Array:
	"""[Effektivwert, Spitze] in dBFS auf Master über s Sekunden"""
	cap.clear_buffer()
	var sum := 0.0
	var n := 0
	var sp := 0.0
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		await process_frame
		for v in cap.get_buffer(cap.get_frames_available()):
			sum += 0.5 * (v.x * v.x + v.y * v.y)
			sp = maxf(sp, maxf(absf(v.x), absf(v.y)))
			n += 1
	return [linear_to_db(sqrt(sum / maxi(1, n)) + 1e-9), linear_to_db(sp + 1e-9)]


func _start() -> void:
	# 1. Busse
	var re := RegEx.create_from_string("(?m)^[^#\"\\n]*\\badd_bus\\s*\\(")
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd") and re.search(FileAccess.get_file_as_string("res://scripts/" + f)) != null:
			_ok("%s: Bus mit add_bus() angehängt, im Browser wäre alles stumm" % f, false)
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(60):
		await process_frame
	load("res://scripts/trailer.gd").bus()
	for b in ["Musik", "Effekte", "Umgebung", "UI", load("res://scripts/trailer.gd").BUS]:
		var i := AudioServer.get_bus_index(b)
		_ok("Bus %s → Master" % b, i > 0 and AudioServer.get_bus_send(i) == AudioServer.get_bus_name(0))
	# 2. Pegel
	m.eco_idle = false                                    # ohne Fenster gilt der Simulator sonst als «niemand schaut»
	cap = AudioEffectCapture.new()
	cap.buffer_length = 3.0
	AudioServer.add_bus_effect(0, cap)
	m.mikro.f_menschen = true
	m.weather = "clear"
	await _warte(6.0)
	var p: Array = await _pegel(6.0)
	_ok("normale Szene: %.1f dBFS (Spitze %.1f), hörbar ab -50" % p, p[0] > -50.0 and p[1] < -3.0)
	m.explore.set_on(true)
	await _warte(3.0)
	p = await _pegel(5.0)
	_ok("Frei erkunden: %.1f dBFS (Spitze %.1f)" % p, p[0] > -50.0 and p[1] < -3.0)
	m.explore.set_on(false)
	m.weather = "rain"
	await _warte(4.0)
	p = await _pegel(4.0)
	_ok("Regen: %.1f dBFS (Spitze %.1f)" % p, p[0] > -42.0 and p[1] < -3.0)
	# 3. Regler und Mikrofon
	_ok("Regler ab Werk unverändert 40 %", is_equal_approx(m.mikro.pc_vol, 40.0))
	var hoert := []
	for v in [0.0, 100.0]:
		m.mikro.pc_vol = v
		await _warte(0.5)
		var a: Array = m.mikro.at_mic(-13.0, Vector3(0, 1.5, -5.0), "clap")
		hoert.append(snappedf(float(a[0]), 0.01))
		if v == 0.0:
			p = await _pegel(2.0)
			_ok("Regler 0: still (%.1f dBFS)" % p[0], p[0] < -85.0)
	_ok("Mikrofon von MoveEye hängt nicht am Regler (%s)" % str(hoert), hoert[0] == hoert[1])
	m.mikro.pc_vol = 40.0
	# 4. die Zeile im Menü
	if not ResourceLoader.exists("res://scripts/ton_ausgang.gd"):
		_ok("scripts/ton_ausgang.gd fehlt", false)
	else:
		var A = load("res://scripts/ton_ausgang.gd")
		_ok("nur «Default» = kein Ausgang", A.fehlt(PackedStringArray(["Default"])))
		_ok("Platzhalter ohne Soundkarte = kein Ausgang", A.fehlt(PackedStringArray(["Default", "auto_null"])))
		_ok("mit Ausgang", not A.fehlt(PackedStringArray(["Default", "alsa_output.analog-stereo"])))
		var l = m.find_child("ton_ausgang", true, false)
		_ok("Zeile im Menü, ohne Befund versteckt", l != null and not l.visible)
		if l != null:
			l.pruefen(true)
			_ok("ohne Ausgang sichtbar: «%s»" % l.text, l.visible and l.text != "")
	if errs.is_empty():
		print("Ton-Ausgang-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Ton-Ausgang-Test: " + str(e))
		quit(1)
