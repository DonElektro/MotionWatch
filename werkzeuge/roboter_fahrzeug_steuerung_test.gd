extends SceneTree
## CI: --fixed-fps 60
## Test «Steuerung der Fahrzeuge» (Besitzer 22.12.2026 «Lenkung + Trigger»): simulierte Controller- und Tasten-Ereignisse im Labor
## (labor.tscn), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_steuerung_test.gd"
## Geprüft: linker Stick / A D lenkt bei «wie ein Auto» und Panzerlenkung (Räder in Stickrichtung, auch im Stand und rückwärts),
## bei Allradlenkung seitwärts; rechter Stick dreht; R2 Gas und L2 Bremse / rückwärts stufenlos; Steuerkreuz = Tempo-Stufe;
## R1 wechselt die Lenkart und zeigt ihren Namen; Belegung (Namen, Doppelbelegung), alte Profile werden übernommen;
## Laufroboter behalten ihre Belegung; Wanderwagen: abbiegen, gehen, anhalten.
## Ende: «Fahrzeug-Steuerungstest OK» oder «SCRIPT ERROR: Fahrzeug-Steuerungstest: …» (Exit-Code 0 / 1).

const ST = preload("res://scripts/roboter_steuerung.gd")

var lab
var errs := []
var n_ok := 0


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	for f in ["user://roboter_labor.json", "user://roboter_steuerung.json", "user://fahrzeug_steuerung.json"]:
		var p := ProjectSettings.globalize_path(f)
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	_run.call_deferred()


func sek(s: float) -> void:
	for i in int(round(s * Engine.physics_ticks_per_second)):
		await physics_frame


func ax(a: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	lab._input(e)


func knopf(b: int) -> void:
	for d in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = d
		lab._input(e)


func taste(k: int, d: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = d
	lab._input(e)


func los() -> void:
	for a in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_X, JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		ax(a, 0.0)


func hin() -> void:
	los()
	lab.control({"do": "stop"})
	lab.control({"do": "hinstellen", "ort": "kies"})
	await sek(0.8)


func phi_v() -> float:
	"""mean angle of the front wheels (°, + = left)"""
	return rad_to_deg(float(lab.model.raeder[0]["phi"]) + float(lab.model.raeder[1]["phi"])) * 0.5


func yaw() -> float:
	var x: Vector3 = lab.model.body_xf().basis.x
	return rad_to_deg(atan2(-x.z, x.x))


func quer(p0: Vector3) -> float:
	"""way to the left since p0 (m)"""
	return (lab.model.com() - p0).dot(-lab.model.body_xf().basis.z)


func _run() -> void:
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	_alte_profile()
	for v in ["q4", "mover"]:
		await _fahrzeug(v)
	await _wagen()
	lab.set_variante("8")
	await sek(0.3)
	ok("Laufroboter: eigene Belegung unverändert (R2 = schneller, Stick X = seitwärts)", not lab.steu.fz and lab.steu.std_prof() == ST.standard()
			and lab.steu.prof()["pad"]["schneller"] == {"t": "achse", "i": JOY_AXIS_TRIGGER_RIGHT, "d": 1} and lab.steu.akt_liste == ST.AKTIONEN)
	ax(JOY_AXIS_LEFT_X, -1.0)
	await sek(0.8)
	ok("Laufroboter: linker Stick links = seitwärts", lab.steu.out.x > 0.9 and absf(lab.steu.out.z) < 0.01, str(lab.steu.out))
	los()
	lab.close()
	if errs.is_empty():
		print("Fahrzeug-Steuerungstest OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Fahrzeug-Steuerungstest: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _alte_profile() -> void:
	"""an own profile of before (for all robots together) → vehicles"""
	var s = ST.new()
	s.neues_profil("Mein Pad")
	s.belege("stopp", "pad", {"t": "knopf", "i": JOY_BUTTON_DPAD_UP})      # own: stop on the d-pad
	s.belege("vor", "taste", KEY_I)
	s.belege("neu", "pad", {})                                            # emptied on purpose
	s.set_totzone(0.2)
	var f = ST.new()
	f.fahrzeug_belegung()
	f.laden()
	var p: Dictionary = f.prof()
	ok("altes Profil übernommen: eigene Änderungen bleiben (I = vorwärts, Totzone 20 %)", f.aktiv == "Mein Pad" and int(p["tasten"]["vor"]) == KEY_I
			and is_equal_approx(float(p["totzone"]), 0.2) and p["pad"]["stopp"] == {"t": "knopf", "i": JOY_BUTTON_DPAD_UP}, str(p))
	ok("altes Profil: Rest = neuer Standard (R2 Gas, L2 Bremse), nichts doppelt, Geleertes bleibt leer", p["pad"]["gas"]["i"] == JOY_AXIS_TRIGGER_RIGHT
			and p["pad"]["bremse"]["i"] == JOY_AXIS_TRIGGER_LEFT and not p["pad"].has("tempo_hoch") and p["pad"].has("tempo_tief")
			and not p["pad"].has("neu") and not p["pad"].has("schneller") and f.doppelt().is_empty(), str(f.doppelt()))
	var g = ST.new()
	g.laden()
	ok("die Profile der Laufroboter bleiben, wie sie sind", g.prof()["pad"]["schneller"]["i"] == JOY_AXIS_TRIGGER_RIGHT and int(g.prof()["tasten"]["vor"]) == KEY_I)
	f.waehle("Standard")


func _fahrzeug(v: String) -> void:
	var nm := "Quad" if v == "q4" else "Mover"
	lab.set_variante(v)
	await sek(0.5)
	var st = lab.steu
	var m = lab.model
	ok(nm + ": Standard ohne Doppelbelegung", st.aktiv == "Standard" and st.doppelt().is_empty(), str(st.doppelt()))
	st.open_map()
	var texte := []
	for b in (st._ui["map_body"] as Control).find_children("*", "Button", true, false):
		texte.append((b as Button).text)
	ok(nm + ": Seite «Belegung» zeigt RT, LT, Steuerkreuz", texte.has("RT") and texte.has("LT") and texte.has("D-Up") and texte.has("D-Down"))
	ok(nm + ": Namen für PlayStation R2 / L2", ST.pad_text(st.prof()["pad"]["gas"], true) == "R2" and ST.pad_text(st.prof()["pad"]["bremse"], true) == "L2")
	st.close_map()
	# wie ein Auto
	st.set_gang("auto")
	await hin()
	ax(JOY_AXIS_LEFT_X, -1.0)
	await sek(1.0)
	ok(nm + " Auto: linker Stick links, im Stand: Räder schlagen links ein, es bleibt stehen", phi_v() > 25.0 and absf(m.tempo) < 0.03, "%.0f°, %.3f m/s" % [phi_v(), m.tempo])
	ax(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	var y0 := yaw()
	await sek(1.5)
	ok(nm + " Auto: Stick links + R2: Kurve nach links", wrapf(yaw() - y0, -180, 180) > 20.0 and m.tempo > 0.3, "%.0f°" % wrapf(yaw() - y0, -180, 180))
	await hin()
	ax(JOY_AXIS_LEFT_X, 1.0)
	ax(JOY_AXIS_TRIGGER_LEFT, 1.0)
	y0 = yaw()
	await sek(1.5)
	ok(nm + " Auto rückwärts, Stick rechts: Räder rechts, das Heck geht nach rechts (Drehung links)", phi_v() < -25.0 and m.tempo < -0.3
			and wrapf(yaw() - y0, -180, 180) > 15.0, "%.0f°, %.2f m/s, dreht %.0f°" % [phi_v(), m.tempo, wrapf(yaw() - y0, -180, 180)])
	# Trigger stufenlos
	await hin()
	ax(JOY_AXIS_TRIGGER_RIGHT, 0.5)
	await sek(2.0)
	var halb: float = m.tempo
	ax(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await sek(2.0)
	var voll: float = m.tempo
	ok(nm + ": R2 stufenlos (halb %.2f, ganz %.2f m/s)" % [halb, voll], halb > 0.25 * voll and halb < 0.6 * voll and voll > 0.85 * m.p["tempo_max"])
	var weg := []
	for b in [0.3, 1.0]:
		await hin()
		ax(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		await sek(2.0)
		ax(JOY_AXIS_TRIGGER_RIGHT, 0.0)
		ax(JOY_AXIS_TRIGGER_LEFT, b)
		var p0: Vector3 = m.com()
		var t := 0.0
		while m.tempo > 0.12 and t < 6.0:
			await physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
		weg.append(m.com().distance_to(p0))
		await sek(1.5)
		ok(nm + ": L2 %d %%: bremst (%.2f m), steht, dann rückwärts (%.2f m/s)" % [b * 100, weg[-1], m.tempo], m.tempo < -0.05 and t < 6.0)
	ok(nm + ": L2 stufenlos: leicht gedrückt = längerer Bremsweg (%.2f / %.2f m)" % weg, weg[0] > weg[1] * 1.15)
	await hin()
	ax(JOY_AXIS_LEFT_Y, -1.0)
	await sek(1.5)
	ok(nm + ": linker Stick hoch gibt weiterhin Gas", m.tempo > 0.8, "%.2f" % m.tempo)
	# Tastatur
	await hin()
	taste(KEY_A, true)
	await sek(0.8)
	ok(nm + ": Taste A lenkt links", phi_v() > 25.0, "%.0f°" % phi_v())
	taste(KEY_A, false)
	await sek(0.8)
	ok(nm + ": losgelassen: Räder wieder gerade", absf(phi_v()) < 1.0, "%.1f°" % phi_v())
	# Panzer
	st.set_gang("panzer")
	for a in [JOY_AXIS_LEFT_X, JOY_AXIS_RIGHT_X]:
		await hin()
		y0 = yaw()
		ax(a, -1.0)
		await sek(1.5)
		ok(nm + " Panzer: %s Stick links dreht links" % ("linker" if a == JOY_AXIS_LEFT_X else "rechter"), wrapf(yaw() - y0, -180, 180) > 20.0, "%.0f°" % wrapf(yaw() - y0, -180, 180))
	# Allrad
	st.set_gang("allrad")
	await hin()
	y0 = yaw()
	var q0: Vector3 = m.com()
	ax(JOY_AXIS_LEFT_X, -1.0)
	await sek(1.5)
	ok(nm + " Allrad: linker Stick links fährt seitwärts links, ohne zu drehen", quer(q0) > 0.5 and absf(wrapf(yaw() - y0, -180, 180)) < 8.0, "%.2f m" % quer(q0))
	await hin()
	y0 = yaw()
	ax(JOY_AXIS_RIGHT_X, -1.0)
	await sek(0.8)
	ok(nm + " Allrad: rechter Stick dreht", wrapf(yaw() - y0, -180, 180) > 20.0)
	await hin()
	# Lenkart wechseln + Name, Tempo-Stufe
	knopf(JOY_BUTTON_RIGHT_SHOULDER)
	var sch: Control = st._ui["schild"]
	ok(nm + ": R1 wechselt die Lenkart und zeigt den Namen", lab.bew.gang == "panzer" and sch.visible and (sch.get_child(0) as Label).text != "", (sch.get_child(0) as Label).text)
	await create_timer(2.2).timeout
	ok(nm + ": der Name verschwindet wieder", not sch.visible)
	knopf(JOY_BUTTON_LEFT_SHOULDER)
	ok(nm + ": L1 zurück", lab.bew.gang == "allrad")
	var t0: float = lab.bew.tempo
	knopf(JOY_BUTTON_DPAD_UP)
	var t1: float = lab.bew.tempo
	knopf(JOY_BUTTON_DPAD_DOWN)
	ok(nm + ": Steuerkreuz hoch / runter: Tempo-Stufe (%.1f → %.1f → %.1f m/s)" % [t0, t1, lab.bew.tempo], is_equal_approx(t1, t0 + 0.5) and is_equal_approx(lab.bew.tempo, t0))
	for i in 20:
		knopf(JOY_BUTTON_DPAD_DOWN)
	ok(nm + ": Tempo-Stufe bleibt in den Grenzen", lab.bew.tempo >= 0.2 and lab.bew.tempo <= 0.5, "%.2f" % lab.bew.tempo)
	lab.bew.tempo = t0
	st.set_gang("auto")
	await hin()


func _wagen() -> void:
	lab.set_variante("wagen")
	await sek(1.0)
	var m = lab.model
	var f0: Transform3D = m.figur_xf()
	ax(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	ax(JOY_AXIS_LEFT_X, -0.6)
	await sek(1.5)
	var d := rad_to_deg(f0.basis.x.signed_angle_to(m.figur_xf().basis.x, Vector3.UP))
	ok("Wanderwagen: R2 geht, linker Stick biegt ab (%.2f m/s, %.0f°)" % [m.fig_v, d], m.fig_v > 0.5 and d > 10.0)
	los()
	ax(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await sek(0.35)
	ok("Wanderwagen: L2 hält zuerst an", m.fig_v < 0.9)
	await sek(2.0)
	ok("Wanderwagen: L2 aus dem Stand rückwärts", m.fig_v < -0.1, "%.2f" % m.fig_v)
	los()
	var t0: float = lab.bew.tempo
	knopf(JOY_BUTTON_DPAD_UP)
	ok("Wanderwagen: Steuerkreuz = Gehtempo", is_equal_approx(lab.bew.tempo, t0 + 0.1), "%.2f → %.2f" % [t0, lab.bew.tempo])
	lab.bew.tempo = t0
	await sek(0.5)
