extends SceneTree
## CI: --fixed-fps 120
## Werkzeug (kein Test) «Roboter-Labor, Robi: Kunststücke»: misst und sucht die Werte von simulator3d/scripts/roboter_robi_kunst.gd.
## Viele Robis gleichzeitig, sie stossen nicht aneinander. Echte Physik, gleiche Evolutionsstrategie wie roboter_robi_suchlauf.gd.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_kunst_suchlauf.gd" -- <Angaben>
##   Messen: was=rolle n=24 saat=1 stoer=1 reib=1 log=0.1 wer=0 (Verlauf dieses Robis) ab=0.6 (s Stand vorher) gier=0 (Blickrichtung °, sonst zufällig) kurz=1 (Aufstehen nach dem Misslingen weglassen)
##   Suchen: suche=1 lagen=4 pop=16 gen=40 sigma=0.3 aus=/tmp/x.txt ein=/tmp/x.txt

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const MASSE = preload("res://scripts/roboter_robi_masse.gd")
const K = preload("res://scripts/roboter_robi_kunst.gd")
const GRENZE := {"hz": [-50, 50], "hx": [-10, 45], "hy": [-60, 120], "kn": [-139, 0], "fk": [-60, 50], "fn": [-35, 35], "tk": [-60, 20],
		"sk": [-120, 180], "sx": [-10, 150], "el": [0, 140], "sz": [-90, 90], "hd": [-90, 90], "ah": [-50, 40]}
var par := {"was": "rolle", "n": "24", "saat": "1", "stoer": "1", "reib": "1", "log": "0", "suche": "0", "lagen": "4", "pop": "16", "gen": "40", "sigma": "0.3",
		"aus": "", "ein": "", "power": "0", "wer": "0", "gier": "", "ab": "0.6", "g": "1", "kurz": "0"}
var robis := []
var T := 0.0
var zustand := "neu"
var vorlage                            # Werte, die gesucht werden (Folge oder Wörterbuch)
var x0 := PackedFloat64Array()
var mitte := PackedFloat64Array()
var streu := PackedFloat64Array()
var pfad_c := PackedFloat64Array()
var pfad_s := PackedFloat64Array()
var sigma := 0.3
var wurf := []
var schritte := []
var gen := 0
var top := 1e9
var _log := 0.0


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var q := a.split("=")
		if q.size() == 2:
			par[q[0]] = q[1]
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(400, 1, 400)
	cs.shape = bx
	cs.position.y = -0.5
	sb.add_child(cs)
	sb.physics_material_override = PhysicsMaterial.new()
	sb.physics_material_override.friction = float(par["reib"])
	root.add_child(sb)


func _setze(r: Dictionary, z: RandomNumberGenerator, nr: int) -> void:
	if not r.has("m"):
		r["m"] = M.new()
		root.add_child(r["m"])
	var m = r["m"]
	m.space_rid = root.get_world_3d().space
	m.set_power(par["power"] == "1")
	var g := float(par["g"])
	m.set_groesse(g)
	var st := float(par["stoer"])
	var gier := z.randf_range(-PI, PI) if par["gier"] == "" else deg_to_rad(float(par["gier"]))
	m.build(Transform3D(Basis(Vector3.UP, gier), Vector3((nr % 12) * 3.0, 0, (nr / 12) * 3.0) * g))
	for b in m.bodies:
		b["rb"].freeze = false
	var mm = m if g == 1.0 else MASSE.new(m)
	var b = B.new(mm)
	b.stell_auf()
	var k = K.new(mm)
	for q: String in par:                                       # f_h=0.5 …: Werte fürs Fangen nach der Rolle, s_…: ein Wert des Saltos
		if q.begins_with("f_"):
			k.FANG[q.substr(2)] = float(par[q])
	r.clear()
	r.merge({"m": m, "b": b, "k": k, "art": "stand", "t": 0.0, "ab": float(par["ab"]) + z.randf() * 0.3, "ok": false, "direkt": false, "nah": 9.0, "phi": 0.0, "dauer": 0.0, "kopf": 0.0,
			"stoss": Vector3(1, 0, 0).rotated(Vector3.UP, z.randf() * TAU) * z.randf() * 12.0 * st, "quer": 0.0, "halt": 0.0, "fremd": 0, "frei": 0.0, "hand": 0.0})


func _physics_process(dt: float) -> bool:
	match zustand:
		"neu":
			zustand = "bau"
			vorlage = _lade()
			for q: String in par:
				if q.begins_with("s_"):
					vorlage = vorlage.duplicate(true)
					vorlage[q.substr(2)][0] = float(par[q])
			x0 = _zu_vektor(vorlage)
			mitte = x0.duplicate()
			sigma = float(par["sigma"])
			streu.resize(mitte.size())
			streu.fill(1.0)
			pfad_c.resize(mitte.size())
			pfad_s.resize(mitte.size())
			seed(int(par["saat"]))
		"bau":
			_baue()
			T = 0.0
			zustand = "lauf"
		"lauf":
			T += dt
			var offen := false
			for r in robis:
				if r["art"] != "fertig":
					offen = true
					_schritt(r, dt)
			if float(par["log"]) > 0.0 and robis[int(par["wer"])]["art"] != "fertig":
				_verlauf(robis[int(par["wer"])], dt)
			if not offen:
				zustand = "bau"
				if par["suche"] != "1":
					_bericht()
					return true
				return _auswerten()
	return false


func _verlauf(r: Dictionary, dt: float) -> void:
	_log -= dt
	if _log > 0.0 or r["art"] == "stand":
		return
	_log = float(par["log"])
	var m = r["k"].m
	var k = r["k"]
	var sp := []
	for b in m.bodies:
		var st := PhysicsServer3D.body_get_direct_state((b["rb"] as RigidBody3D).get_rid())
		if st.get_contact_count() > 0:
			sp.append(b["kind"] + ("" if b["side"] == 0 else ("l" if b["side"] < 0 else "r")))
	var w := {}
	for q in ["hyl", "knl", "fkl", "tk", "skl", "ell", "ah"]:
		w[q] = int(m.servos[m.servo_index(q)]["angle"])
	print("%.2f %-20s phi %4.0f h %.3f v %.2f/%.2f xi %.2f/%.2f sohlen %s%s neig %.0f  %s %s" % [k.zeit, k.phase, k.phi, m.com().y, m.com_tempo().dot(k.vorn), m.com_tempo().y, k._xi().dot(k.vorn), k._xi().dot(k.vorn.cross(Vector3.UP)), int(k.auf._sohle_auf(-1)), int(k.auf._sohle_auf(1)), k._becken_neigung(), str(w).replace("\"", ""), str(sp).replace("\"", "")])


func _baue() -> void:
	if par["suche"] != "1":
		var z := RandomNumberGenerator.new()
		z.seed = int(par["saat"])
		for i in range(int(par["n"])):
			robis.append({})
			_setze(robis[i], z, i)
			robis[i]["k"].werte(par["was"], vorlage)
		return
	_wuerfeln()
	var nr := 0
	for x in wurf:
		var f := _aus_vektor(x)
		for l in range(int(par["lagen"])):
			if robis.size() <= nr:
				robis.append({})
			var z := RandomNumberGenerator.new()
			z.seed = int(par["saat"]) * 1000 + gen * 10 + l       # alle Kandidaten einer Runde mit denselben Störungen, jede Runde neue
			_setze(robis[nr], z, nr)
			robis[nr]["k"].werte(par["was"], f[0])
			nr += 1


func _schritt(r: Dictionary, dt: float) -> void:
	var m = r["m"]
	var k = r["k"]
	var dt_w := dt
	dt *= m.zeit()                                             # die Steuerungen rechnen in der Zeit des kleinen
	r["t"] += dt
	match r["art"]:
		"stand":
			if r["t"] > 0.4 and r["t"] <= 0.5:
				m.bodies[m.rumpf]["rb"].apply_central_force(r["stoss"] / 0.1 * pow(m.g, 3.0))
			r["b"].step(dt)
			if r["t"] > r["ab"]:
				r["x0"] = k.m.com()
				if not k.start(par["was"]):
					print("nicht begonnen: ", k.grund)
				r["art"] = "kunst"
				r["t"] = 0.0
		"kunst":
			k.step(dt)
			if k.gescheitert or k.zeit > (6.0 if par["suche"] == "1" else 45.0) or ((par["suche"] == "1" or par["kurz"] == "1") and not k.direkt):
				r["art"] = "fertig"
				r["dauer"] = k.zeit
			elif k.fertig and k.uebergib(r["b"]):
				r["direkt"] = k.direkt
				r["weg"] = (k.m.com() - r["x0"]).dot(k.vorn)
				r["art"] = "steht"
				r["dauer"] = k.zeit
				r["t"] = 0.0
				if par["suche"] == "1":
					r["ok"] = true
					r["art"] = "fertig"
			_miss(r, k, k.m)
			if par["suche"] == "1" and r["art"] == "kunst" and k.art == "folge":      # aussichtslos: nicht weiter rechnen
				r["still"] = r.get("still", 0.0) + dt if m.com_tempo().length() < 0.08 else 0.0
				if r["still"] > 0.25 and k.zeit > 1.0 or k.zeit > 2.2 and k.phi < 120.0 and par["was"] == "rolle" or k.phi < r["phi"] - 40.0 and par["was"] == "rolle":
					r["art"] = "fertig"
					r["dauer"] = k.zeit
		"steht":
			r["b"].step(dt)
			if r["b"].umgefallen or r["t"] > 5.0:
				r["ok"] = not r["b"].umgefallen
				r["art"] = "fertig"
	m.step(dt_w)
	if r["art"] == "fertig":
		for b in m.bodies:
			b["rb"].freeze = true


func _miss(r: Dictionary, k, m) -> void:
	if par["was"] == "salto":
		if k.art == "feder" or k.art == "hoch":
			r["halt"] += 1.0 / 120.0
		if r["fremd"] == 0 and k.direkt:                       # nur die Füsse dürfen den Boden berühren
			for b in m.bodies:
				if not b["kind"] in ["fuss", "knoechel"] and PhysicsServer3D.body_get_direct_state((b["rb"] as RigidBody3D).get_rid()).get_contact_count() > 0:
					r["fremd"] = 1
	r["phi"] = maxf(r["phi"], k.phi)
	r["quer"] = maxf(r["quer"], absf(m.frame_of(m.rumpf).basis.z.y))
	if k.phi < 300.0 and k.direkt:                             # eine Rolle, kein Sprung: Hände auf, immer Bodenkontakt
		var ko := {}
		for b in m.bodies:
			if PhysicsServer3D.body_get_direct_state((b["rb"] as RigidBody3D).get_rid()).get_contact_count() > 0:
				ko[b["kind"]] = true
		if ko.is_empty():
			r["frei"] += 1.0 / 120.0
		if ko.has("hand") and k.phi < 170.0:
			r["hand"] += 1.0 / 120.0
	if k.phi > 270.0 and k.direkt:
		var so := []
		var kipp := 2.0
		for s in [-1, 1]:
			var F: Transform3D = m.fuss_xf(s)
			so.append(F * Vector3(0.04, -m.u("fuss_hoehe"), 0))
			kipp -= F.basis.y.y
		var xi: Vector3 = m.com() + m.com_tempo() / 5.0 - (so[0] + so[1]) * 0.5
		r["nah"] = minf(r["nah"], Vector2(xi.x, xi.z).length() + maxf(kipp, 0.0) + 2.0 * (maxf(0, so[0].y) + maxf(0, so[1].y)))


func _kosten(r: Dictionary) -> float:
	if par["was"] == "salto":
		var g: Dictionary = r["k"].gemessen
		var aus: float = 0.1 * r["quer"] + 0.5 * float(r["fremd"])
		if r["ok"]:
			return 0.05 * r["dauer"] + aus
		if not g.has("dreh_auf"):
			return 4.0 - clampf(float(g.get("v_ab", 0.0)), 0.0, 4.0) * 0.2
		var d := absf(float(g["dreh_auf"]) - 340.0)
		return 1.0 + minf(d, 360.0) / 180.0 + (1.0 - minf(r["halt"] / 1.5, 1.0)) + aus
	var form: float = minf(3.0 * maxf(0.0, r["frei"] - 0.02), 0.6) + 1.5 * maxf(0.0, 0.2 - r["hand"])
	if r["ok"]:
		return 0.05 * r["dauer"] + 0.1 * r["quer"] + form
	if r["nah"] < 9.0:
		return 1.0 + minf(r["nah"], 3.0) * 0.4 + form
	return 2.4 + form + clampf(1.0 - r["phi"] / 300.0, 0.0, 1.0) * 2.0


func _bericht() -> void:
	var ok := 0
	var di := 0
	var zeiten := []
	for r in robis:
		ok += int(r["ok"])
		di += int(r["ok"] and r["direkt"])
		if r["ok"]:
			zeiten.append(r["dauer"])
		print("  %s phi %.0f nah %.2f Dauer %.1f  quer %.2f  %s" % ["direkt " if r["ok"] and r["direkt"] else ("steht  " if r["ok"] else "NICHT  "), r["phi"], r["nah"], r["dauer"], r["quer"], " · ".join(r["k"].auf.meldungen) + " " + str(r["k"].gemessen) + (" fremd" if r["fremd"] else "") + " frei %.2f hand %.2f Weg %.2f" % [r["frei"], r["hand"], r.get("weg", 0.0)]])
	zeiten.sort()
	print("%s: %d von %d stehen, davon %d direkt; Dauer Mitte %.1f s, längste %.1f s" % [par["was"], ok, robis.size(), di, zeiten[zeiten.size() / 2] if ok > 0 else 0.0, zeiten[-1] if ok > 0 else 0.0])
	quit(0)


# ---- Werte <-> Vektor --------------------------------------------------------------------------------------------------------
func _lade():
	if par["ein"] != "":
		return str_to_var(FileAccess.get_file_as_string(par["ein"]))
	return K.new_werte(par["was"])


func _zu_vektor(v) -> PackedFloat64Array:
	var x := PackedFloat64Array()
	if v is Array:
		for q in v:
			x.append(q[1] / 0.3)
			x.append(q[2] / 40.0)
			x.append(q[3] / 0.4)
			for k in q[4]:
				x.append(q[4][k] / 25.0)
	else:
		for k in v:
			x.append(v[k][0] / v[k][1])
	return x


func _aus_vektor(x: PackedFloat64Array) -> Array:
	var strafe := 0.0
	var i := 0
	if vorlage is Array:
		var out := []
		for q in vorlage:
			var d := clampf(x[i] * 0.3, 0.12, 1.2)
			var ph := clampf(x[i + 1] * 40.0, 20.0, 400.0) if q[2] > 0.0 else 0.0
			var tm := clampf(x[i + 2] * 0.4, 0.15, 2.0)
			strafe += absf(x[i] * 0.3 - d) + absf(x[i + 2] * 0.4 - tm)
			i += 3
			var p := {}
			for k in q[4]:
				var g: Array = GRENZE[k]
				p[k] = clampf(x[i] * 25.0, g[0], g[1])
				strafe += absf(x[i] * 25.0 - p[k]) / 100.0
				i += 1
			out.append([q[0], d, ph, tm, p])
		return [out, strafe]
	var o := {}
	for k in vorlage:
		var v: Array = vorlage[k]
		var w := clampf(x[i] * v[1], v[2], v[3])
		strafe += absf(x[i] - w / v[1]) * 0.2
		o[k] = [w, v[1], v[2], v[3]]
		i += 1
	return [o, strafe]


# ---- Suche (CMA-ES mit Schrittweite je Wert) -----------------------------------------------------------------------------------
func _wuerfeln() -> void:
	wurf = []
	schritte = []
	for j in range(int(par["pop"])):
		var y := PackedFloat64Array()
		var x := PackedFloat64Array()
		for i in range(mitte.size()):
			y.append(randfn(0.0, 1.0) * sqrt(streu[i]) if j > 0 or gen > 0 else 0.0)
			x.append(mitte[i] + sigma * y[i])
		schritte.append(y)
		wurf.append(x)


func _auswerten() -> bool:
	var L := int(par["lagen"])
	var li := []
	var gut := 0
	for j in range(wurf.size()):
		var su := 0.0
		var mx := 0.0
		for l in range(L):
			var c := _kosten(robis[j * L + l])
			gut += int(robis[j * L + l]["ok"])
			su += c / L
			mx = maxf(mx, c)
		li.append([0.7 * su + 0.3 * mx + _aus_vektor(wurf[j])[1], j])
	li.sort_custom(func(a, b): return a[0] < b[0])
	var bester: PackedFloat64Array = wurf[li[0][1]]
	_lernen(li.map(func(q): return q[1]))
	gen += 1
	print("%d  steht %d von %d, bestes %.3f, Mitte %.3f, sigma %.3f" % [gen, gut, robis.size(), li[0][0], li[li.size() / 2][0], sigma])
	if par["aus"] != "":
		var li2 := [[par["aus"], mitte], [par["aus"] + ".best", bester]]
		if li[0][0] < top:
			top = li[0][0]
			li2.append([par["aus"] + ".top", bester])
		for w in li2:
			var d := FileAccess.open(w[0], FileAccess.WRITE)
			d.store_string(var_to_str(_aus_vektor(w[1])[0]))
	if gen >= int(par["gen"]):
		quit(0)
		return true
	return false


func _lernen(folge: Array) -> void:
	var n := float(mitte.size())
	var mu := folge.size() / 2
	var w := []
	var su := 0.0
	for i in range(mu):
		w.append(log(mu + 0.5) - log(i + 1.0))
		su += w[i]
	var me := 0.0
	for i in range(mu):
		w[i] /= su
		me += w[i] * w[i]
	me = 1.0 / me
	var cs := (me + 2.0) / (n + me + 5.0)
	var cc := 4.0 / (n + 4.0)
	var c1 := minf(0.5, 2.0 / ((n + 1.3) * (n + 1.3) + me) * (n + 2.0) / 3.0)
	var cm := minf(1.0 - c1, 2.0 * (me - 2.0 + 1.0 / me) / ((n + 2.0) * (n + 2.0) + me) * (n + 2.0) / 3.0)
	var ds := 1.0 + cs + 2.0 * maxf(0.0, sqrt((me - 1.0) / (n + 1.0)) - 1.0)
	var lang := 0.0
	for i in range(mitte.size()):
		var y := 0.0
		var y2 := 0.0
		for j in range(mu):
			var q: float = schritte[folge[j]][i]
			y += w[j] * q
			y2 += w[j] * q * q
		mitte[i] += sigma * y
		pfad_s[i] = (1.0 - cs) * pfad_s[i] + sqrt(cs * (2.0 - cs) * me) * y / sqrt(streu[i])
		pfad_c[i] = (1.0 - cc) * pfad_c[i] + sqrt(cc * (2.0 - cc) * me) * y
		streu[i] = (1.0 - c1 - cm) * streu[i] + c1 * pfad_c[i] * pfad_c[i] + cm * y2
		lang += pfad_s[i] * pfad_s[i]
	sigma *= exp(cs / ds * (sqrt(lang) / (sqrt(n) * (1.0 - 1.0 / (4.0 * n))) - 1.0))
