extends SceneTree
## CI: --fixed-fps 60
## Test «Pflanzen springen nicht bei Wind» (Nr. sim-37): der gemeinsame Takt der Pflanzen (scripts/wind_fx.gd _takt,
## shaders/pflanzen_wind.gdshaderinc, project.godot [shader_globals]).
##   · kein Pflanzen-Shader rechnet mehr mit TIME (TIME × Wind: jede Böe liess die Pflanzen springen, der Überlauf nach einer Stunde auch)
##   · bei gleichbleibendem Wind gleiches Tempo wie früher (Zeit, Wind × Zeit, Weg der Böen)
##   · nach langer Laufzeit: neuer Wind, neue Richtung, neue Stärke / neues Tempo - von Bild zu Bild nie mehr als die normale Bewegung
##   · der Takt beginnt unbemerkt von vorn: alle Tempi der Shader sind ganze Vielfache (aus den Dateien gelesen)
##   · «Stärke 0, Tempo 0» = ganz still
##   · mit Bild (nicht --headless): dasselbe an gezeichneten Pflanzen gemessen
##   cd simulator3d && <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/sim_pflanzen_test.gd"   (absoluter Pfad nötig)
##   mit Bild: xvfb-run -a <godot> --rendering-driver opengl3 --fixed-fps 60 --path . -s … (rund 1 Min.)
## Ende: «Pflanzen-Test OK» oder «SCRIPT ERROR: Pflanzen-Test: …» (Exit-Code 0 / 1).

const PFLANZEN := ["foliage.gdshader", "blatt_karten.gdshader", "baum_karten.gdshader", "baum_fern.gdshader", "rinde.gdshader", "baum_wind.gdshaderinc",
		"gras_halme.gdshader", "halme_nah.gdshader", "grass_wind.gdshader", "grass.gdshader", "gras_boden.gdshaderinc", "farn.gdshader", "blumen_streu.gdshader"]
const DT := 1.0 / 60.0


class Welt extends Node:
	"""so viel vom Programm, wie wind_fx.gd braucht: Wind und Uhr stellt der Test"""
	var wind := 20.0
	var boe := 1.0
	var uhr := 0.0
	var foliage_mats: Array = []
	var grass_mat = null
	var noise_tex = null
	var quality := "high"
	func gust() -> float:
		return boe
	func now() -> float:
		return uhr


var fehler := 0
var welt: Welt
var wf


func pruef(gut: bool, was: String) -> void:
	print(("ok   " if gut else "FEHL ") + was)
	if not gut:
		fehler += 1


func _initialize() -> void:
	_run.call_deferred()


func _code(name: String) -> String:
	"""der Shader ohne Kommentare"""
	var out := ""
	for z in FileAccess.get_file_as_string("res://shaders/" + name).split("\n"):
		out += z.split("//")[0] + "\n"
	return out


func _run() -> void:
	_quelle()
	welt = Welt.new()
	root.add_child(welt)
	wf = load("res://scripts/wind_fx.gd").new()
	wf.main = welt
	if not wf.has_method("_takt"):
		pruef(false, "wind_fx.gd summiert den Takt der Pflanzen auf (_takt)")
	else:
		_takt()
		_rundung()
	if DisplayServer.get_name() == "headless":
		print("ohne Bild (--headless): die Messung an gezeichneten Pflanzen läuft nur mit Bildschirm")
	else:
		await _bild()
	wf.free()
	welt.free()
	if fehler > 0:
		push_error("Pflanzen-Test: %d Fehler" % fehler)
		print("SCRIPT ERROR: Pflanzen-Test: %d Fehler" % fehler)
		quit(1)
		return
	print("Pflanzen-Test OK")
	quit(0)


func _quelle() -> void:
	var re := RegEx.create_from_string("\\bTIME\\b")
	for f in PFLANZEN:
		pruef(re.search(_code(f)) == null, "%s rechnet nicht mit TIME" % f)
	var ps := FileAccess.get_file_as_string("res://project.godot")
	for g in ["pflanzen_takt", "pflanzen_wind", "pflanzen_weg"]:
		pruef(ps.contains("\n" + g + "={"), "project.godot kennt %s" % g)


func _weiter(sek: float, dt := DT) -> void:
	for i in range(int(round(sek / dt))):
		wf._takt(dt)


func _abstand(a: float, b: float, rund: float) -> float:
	return absf(fposmod(a - b + rund * 0.5, rund) - rund * 0.5)


func _takt() -> void:
	# gleichbleibender Wind: 1200 s mit 20 km/h - wie früher TIME, TIME × Wind, dir × TIME × (0.6 + 0.03 × Wind)
	welt.wind = 20.0
	_weiter(1200.0)
	pruef(_abstand(wf.takt[0], 1200.0, wf.RUND_T) < 0.01, "gleicher Wind: Zeit läuft wie TIME (%.2f)" % wf.takt[0])
	pruef(_abstand(wf.takt[1], 24000.0, wf.RUND_W) < 0.1, "gleicher Wind: Wind × Zeit wie früher (%.1f)" % wf.takt[1])
	pruef(_abstand(wf.takt[2], 24000.0, wf.RUND_W) < 1.0, "gleicher Wind: Wiese ebenso (%.1f)" % wf.takt[2])
	var d := Vector2(cos(wf.dir_a), sin(wf.dir_a))
	var soll := d * 1200.0 * 1.2
	pruef(_abstand(wf.weg[0], soll.x, 200.0) < 0.1 and _abstand(wf.weg[1], soll.y, 200.0) < 0.1, "gleicher Wind: Weg der Böen wie früher (%s)" % str(wf.weg))
	pruef(is_equal_approx(wf._ist.x, 20.0) and is_equal_approx(wf._ist.z, 1.0) and is_equal_approx(wf._ist.w, 1.0), "gleicher Wind: gleiche Stärke wie früher (%s)" % str(wf._ist))
	# nach langer Laufzeit: Böen, Sturm, Windstille, Richtung, Stärke, Tempo
	for fall in [["Böe", func(): welt.boe = 1.5], ["Böe vorbei", func(): welt.boe = 0.6], ["Sturm 75 km/h", func(): welt.wind = 75.0], ["Richtung", func(): wf.dir_a += 0.35],
			["Windstille", func(): welt.wind = 0.0], ["120 km/h", func(): welt.wind = 120.0], ["kleiner und langsamer", func(): wf.staerke = 0.3; wf.tempo = 0.4; wf.flattern = 0.0],
			["wieder normal", func(): wf.staerke = 1.0; wf.tempo = 1.0; wf.flattern = 1.0], ["zurück", func(): welt.wind = 20.0; welt.boe = 1.0]]:
		_weiter(20.0)
		(fall[1] as Callable).call()
		var t := 0.0
		var w := 0.0
		var g := 0.0
		var s := 0.0
		for i in range(240):
			var vt: Array = wf.takt.duplicate()
			var vg: Array = wf.weg.duplicate()
			var vi: Vector4 = wf._ist
			wf._takt(DT)
			t = maxf(t, _abstand(wf.takt[0], vt[0], wf.RUND_T))
			w = maxf(w, maxf(_abstand(wf.takt[1], vt[1], wf.RUND_W), _abstand(wf.takt[2], vt[2], wf.RUND_W)))
			g = maxf(g, Vector2(_abstand(wf.weg[0], vg[0], 200.0), _abstand(wf.weg[1], vg[1], 200.0)).length())
			s = maxf(s, maxf(absf(wf._ist.x - vi.x) / 180.0, absf(wf._ist.z - vi.z)))
		pruef(t <= DT * 1.01 and w <= 180.0 * DT * 1.01 and g <= (0.6 + 0.03 * 180.0) * DT * 1.01 and s < 0.05,
				"%s: kein Sprung (Takt %.4f s, Wind × Zeit %.2f, Weg %.3f m, Stärke %.3f je Bild)" % [fall[0], t, w, g, s])
	wf.staerke = 0.0
	wf.tempo = 0.0
	wf.flattern = 0.0
	_weiter(10.0)
	var v: Array = wf.takt.duplicate()
	_weiter(5.0)
	pruef(wf._ist.z < 0.001 and wf._ist.w < 0.001 and absf(wf.takt[0] - v[0]) < 0.001 and absf(wf.takt[1] - v[1]) < 0.01, "Stärke 0, Tempo 0: ganz still")
	wf.staerke = 1.0
	wf.tempo = 1.0
	wf.flattern = 1.0
	_weiter(5.0)


func _rundung() -> void:
	"""alle Zahlen vor pf_t() / pf_w() / aw in den Shadern: ganze Umläufe, wenn der Takt von vorn beginnt"""
	var schlecht := []
	var n := 0
	var zt := RegEx.create_from_string("([0-9.]+) \\* pf_t\\(\\)")
	for f in PFLANZEN:
		var c := _code(f)
		for x in zt.search_all(c):
			var faktoren := [1.0, 1.37, 0.83] if f == "baum_karten.gdshader" and x.get_string(1) == "5.5" else [1.0]
			for k in faktoren:
				n += 1
				var u: float = float(x.get_string(1)) * k * wf.RUND_T / TAU
				if absf(u - round(u)) > 0.001:
					schlecht.append([f, x.get_string(1), k])
	for k in [1.0 / 60.0, 0.25 / 60.0, 6.0 / 60.0, 1.5 / 60.0, 7.0 / 60.0, 7.0 * 1.37 / 60.0, 7.0 * 0.83 / 60.0, 1.75 / 60.0, 1.75 * 1.37 / 60.0, 1.75 * 0.83 / 60.0, 1.0 / 30.0, 0.04, 0.08]:
		n += 1
		var u: float = k * wf.RUND_W / TAU
		if absf(u - round(u)) > 0.001:
			schlecht.append(["Wind", k])
	pruef(n > 25 and schlecht.is_empty(), "der Takt beginnt ohne Sprung von vorn (%d Tempi, daneben: %s)" % [n, schlecht])
	pruef(is_equal_approx(fmod(wf.RUND_WEG * 0.02, 1.0), 0.0) and absf(wf.RUND_WEG * 0.035 - 7.0) < 0.0001, "der Weg der Böen ebenso (ganze Kacheln)")


# ---- mit Bild ----------------------------------------------------------------------------------------------------------------
func _aufnahme() -> Image:
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


static func _anders(a: Image, b: Image) -> float:
	"""mittlerer Unterschied je Pixel (Stufen von 255, alle drei Farben)"""
	var x := a.get_data()
	var y := b.get_data()
	var s := 0
	for i in range(0, x.size()):
		s += absi(x[i] - y[i])
	return float(s) / (x.size() / 3.0)


func _wind_setzen(ms: Array, w: float) -> void:
	"""wie main.gd / gelaende.gd: der Wert am Material, dazu der Wind der Welt"""
	welt.wind = w
	for m in ms:
		m.set_shader_parameter("wind", maxf(w, 0.01))


func _bild() -> void:
	root.size = Vector2i(320, 240)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.position = Vector3(0, 1.0, 4.2)
	var li := DirectionalLight3D.new()
	li.rotation = Vector3(-0.8, 0.5, 0)
	root.add_child(li)
	var nt := NoiseTexture2D.new()
	nt.seamless = true
	nt.width = 128
	nt.height = 128
	nt.noise = FastNoiseLite.new()
	await nt.changed
	var ms := []
	var x := -2.4
	for f in ["foliage.gdshader", "gras_halme.gdshader", "halme_nah.gdshader", "grass_wind.gdshader", "blumen_streu.gdshader"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/" + f)
		m.set_shader_parameter("noise_tex", nt)
		m.set_shader_parameter("gust_amt", 1.0)
		m.set_shader_parameter("blade_h", 2.0)
		m.set_shader_parameter("tal_inv", Projection.IDENTITY)
		var mi := MeshInstance3D.new()
		mi.mesh = SphereMesh.new()
		mi.scale = Vector3.ONE * 0.6
		mi.material_override = m
		mi.position = Vector3(x, 1.0, 0)
		root.add_child(mi)
		ms.append(m)
		x += 1.2
	_wind_setzen(ms, 20.0)
	welt.add_child(wf)                                       # ab hier läuft _process von selbst
	var mass := {}
	for lauf in ["Start", "20 Min."]:
		if lauf == "20 Min.":                                 # TIME läuft nur mit gezeichneten Bildern: 20 Min. in 40 Bildern
			Engine.time_scale = 1800.0
			for i in range(40):
				await process_frame
			Engine.time_scale = 1.0
		for i in range(60):
			await process_frame
		var a: Image = await _aufnahme()
		var ruhig := 0.0
		for i in range(40):
			var b: Image = await _aufnahme()
			ruhig = maxf(ruhig, _anders(a, b))
			a = b
		var sprung := 0.0
		for dw in [1.0, -1.0, 2.0, -1.5, 3.0]:
			_wind_setzen(ms, 20.0 + dw)
			for i in range(4):
				var b: Image = await _aufnahme()
				sprung = maxf(sprung, _anders(a, b))
				a = b
		_wind_setzen(ms, 20.0)
		mass[lauf] = [ruhig, sprung]
		print("%s: Bild zu Bild höchstens %.3f, bei neuem Wind %.3f" % [lauf, ruhig, sprung])
		pruef(ruhig > 0.01, "%s: die Pflanzen bewegen sich" % lauf)
		pruef(sprung < ruhig * 2.0, "%s: neuer Wind, kein Sprung im Bild" % lauf)
	welt.remove_child(wf)
	Engine.time_scale = 1.0
