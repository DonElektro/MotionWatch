extends SceneTree
## CI: --fixed-fps 120
## Werkzeug (kein Test) «Roboter-Labor, Robi»: misst das Aufstehen auf verschiedenen Böden und sucht die Haltungen dafür
## (FOLGEN in simulator3d/scripts/roboter_robi_aufstehen.gd). Viele Robis gleichzeitig, sie stossen nicht aneinander. Echte Physik.
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_suchlauf.gd" -- <Angaben>
##   Messen:  n=24 saat=1 boden=hang neigung=8 blick=90 lage=sturz     boden: eben | hang | rampe | kies | geroell | stufe | stufe_hoch
##            blick (°): 0 = Kopf bzw. Blick hangaufwärts, 90 = nach links gedreht, ohne Angabe zufällig, streuung=8 dazu; lage: sturz (Stoss 80–120 N·s
##            aus dem Stand) | bauch | ruecken | rechts | links
##            suche=zurueck (mit boden=kante hoehe=0.37 ab=-0.35 blick=0 lage=rechts) wertet, ob er danach auf dem Rücken liegt
##            suche=kriechen wertet den Weg in vier Runden
##            suche=drehen (mit blick=120 …) wertet statt des Aufstehens den Winkel, um den er sich zum Hang dreht
##   Suchen:  suche=bauch_auf neigung=15 blick=0 lage=bauch lagen=4 pop=14 gen=40 sigma=0.2 aus=/tmp/folge.txt
##            schreibt laufend die Mitte der Verteilung als fertige Zeilen für FOLGEN; Beginn mit der vorhandenen Folge
##            (gibt es sie noch nicht: mit «bauch»). Evolutionsstrategie mit Schrittweite je Wert (sep-CMA-ES).
##            nur=7: nur den Roboter Nr. 7 dieser Reihe laufen lassen und jede halbe Sekunde seine Lage zeigen
##            power=1: im Power-Mode
##   Kante:   boden=kante hoehe=0.10 (gerade Kante bei x = 0, oben ist x > 0), dazu ab=-0.3 (Ort des Beckens, sonst zufällig ±1 m);
##            karte=1: ein Raster aus Ort und Blick, je ein Versuch, als Tabelle (* = steht, r / s = Lage beim Ende auf Rücken / Seite, . = Bauch)
## Bewertung beim Suchen: steht er, zählt nur die Dauer; sonst wie nahe er an «Sohlen flach, Schwerpunkt darüber» kam.

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
const A = preload("res://scripts/roboter_robi_aufstehen.gd")
const BODEN = preload("res://scripts/roboter_gelaende.gd")
const GRENZE := {"hz": [-20, 50], "hx": [-10, 45], "hy": [-60, 120], "kn": [-138, 0], "fk": [-60, 50], "fn": [-35, 35], "tk": [-60, 20], "tz": [-50, 50],
		"sk": [-120, 180], "sx": [-10, 150], "el": [0, 140], "sz": [-90, 90], "hd": [-90, 90], "ah": [-50, 40], "ay": [-90, 90]}
const WINKEL := 25.0                   # so viele ° gelten als eine Einheit
const KARTE_BLICK := [0, 30, 60, 90, 120, 150, 180]
const DAUER := 0.4                     # so viele s ebenso
var par := {"n": "16", "saat": "1", "boden": "eben", "neigung": "0", "lage": "sturz", "suche": "", "lagen": "4", "pop": "14", "gen": "40", "sigma": "0.2", "aus": "", "zeit": "70", "streuung": "8"}
var normal := Vector3.UP
var robis := []
var T := 0.0
var zustand := "neu"
# Suche
var schema := []
var mitte := PackedFloat64Array()
var streu := PackedFloat64Array()
var pfad_c := PackedFloat64Array()
var pfad_s := PackedFloat64Array()
var sigma := 0.2
var wurf := []
var schritte := []
var gen := 0
var bestes := 1e9


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var q := a.split("=")
		if q.size() == 2:
			par[q[0]] = q[1]
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	if par["boden"] == "kante":
		var ho := float(par.get("hoehe", "0.10"))
		var w := Node3D.new()
		root.add_child(w)
		for q in [[Vector3(-20, -1, -20), Vector3(20, 0, 20)], [Vector3(0, -1, -20), Vector3(20, ho, 20)]]:
			BODEN._box(w, q[0], q[1], StandardMaterial3D.new(), 1.0, "kante")
	elif par["boden"] in ["eben", "hang"]:
		var sb := StaticBody3D.new()
		sb.collision_layer = M.LAYER_GELAENDE
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(200, 1, 200)
		cs.shape = bx
		cs.position.y = -0.5
		sb.add_child(cs)
		sb.rotation.z = deg_to_rad(float(par["neigung"]))
		normal = sb.basis.y
		root.add_child(sb)
	else:
		var w := Node3D.new()
		root.add_child(w)
		BODEN.build(w)
		for q in [Vector3(0, -0.5, 60), Vector3(0, -0.5, -60), Vector3(60, -0.5, 0), Vector3(-60, -0.5, 0)]:    # die Welt endet sonst bei ±10 m
			var sb := StaticBody3D.new()
			sb.collision_layer = M.LAYER_GELAENDE
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(220, 1, 100) if q.x == 0 else Vector3(100, 1, 20)
			cs.shape = bx
			sb.add_child(cs)
			sb.position = q
			root.add_child(sb)


func _setze(r: Dictionary, z: RandomNumberGenerator) -> void:
	"""puts one robot down"""
	if not r.has("m"):
		r["m"] = M.new()
		root.add_child(r["m"])
	var m = r["m"]
	m.space_rid = root.get_world_3d().space
	m.power = par.has("power")
	var art: String = par["lage"]
	var blick := deg_to_rad(float(par["blick"]) + z.randf_range(-1, 1) * float(par["streuung"])) if par.has("blick") else z.randf() * TAU
	var kipp: Basis = {"sturz": Basis(), "bauch": Basis(Vector3.BACK, deg_to_rad(-88)), "ruecken": Basis(Vector3.BACK, deg_to_rad(85)),
			"rechts": Basis(Vector3.RIGHT, deg_to_rad(88)), "links": Basis(Vector3.RIGHT, deg_to_rad(-88))}[art]
	var boden := Basis(Vector3.BACK.cross(normal) * -1.0, normal, Vector3.BACK).orthonormalized() if normal != Vector3.UP else Basis()
	var ort := Vector3.ZERO
	var k: String = par["boden"]
	if k == "kante":
		ort.x = float(par["ab"]) + z.randf_range(-0.08, 0.08) if par.has("ab") else z.randf_range(-1.0, 1.0)
	elif not k in ["eben", "hang"]:
		ort = Vector3(BODEN.lane_x(k), 0, float(BODEN.SPUREN[k]))
		ort.x += {"rampe": z.randf_range(0.4, 1.0), "stufe": z.randf_range(-0.8, 0.8), "stufe_hoch": z.randf_range(-0.8, 0.8)}.get(k, z.randf_range(0.7, 1.8))
		ort.z += z.randf_range(-0.2, 0.2)
	var w := {}
	for s in ["l", "r"]:
		for q in [["hy", 20.0], ["kn", -38.0], ["fk", 18.0], ["sk", 10.0], ["el", 30.0], ["sx", 12.0]]:
			w[q[0] + s] = q[1] + (0.0 if art == "sturz" else z.randf_range(-15, 15))
	var dreh := Basis(Vector3.UP, blick) * kipp
	m.build(Transform3D(dreh if art == "sturz" else boden * dreh, ort), w)
	# auf den Boden heben, der tiefste Punkt berührt ihn
	var luft := 1e9
	for bi in range(m.bodies.size()):
		for q in m._low_points(bi):
			var p: Vector3 = m.bodies[bi]["rb"].global_transform * q
			var d := PhysicsRayQueryParameters3D.create(Vector3(p.x, 3, p.z), Vector3(p.x, -40, p.z), M.LAYER_GELAENDE)
			var h := root.get_world_3d().direct_space_state.intersect_ray(d)
			if not h.is_empty():
				luft = minf(luft, p.y - h["position"].y)
	for b in m.bodies:
		b["rb"].global_position.y += 0.003 - luft
		b["rb"].freeze = false
	var a = A.new(m)
	r.merge({"a": a, "b": B.new(m), "art": "auf", "t": 0.0, "ok": false, "nah": 9.0, "dauer": 0.0, "stoss": Vector3.ZERO}, true)
	if art == "sturz":
		r["stoss"] = Vector3(1, 0, 0).rotated(Vector3.UP, z.randf() * TAU) * z.randf_range(80, 120)
	a.start()


func _physics_process(dt: float) -> bool:
	match zustand:
		"neu":                                                 # der Raum ist erst nach dem ersten Schritt abfragbar
			zustand = "bau"
			if par["suche"] != "":
				_suche_start()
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
			if not offen or T > float(par["zeit"]):
				zustand = "bau"
				if par["suche"] == "":
					_bericht()
					return true
				return _auswerten()
	return false


func _baue() -> void:
	if par.has("karte"):
		for wi in KARTE_BLICK:
			for ab in range(-6, 7):
				par["ab"] = str(ab * 0.2)
				par["blick"] = str(wi)
				var z := RandomNumberGenerator.new()
				z.seed = int(par["saat"]) * 100 + robis.size()
				var r := {}
				_setze(r, z)
				r["a"].versuch = A.VERSUCHE - 1
				robis.append(r)
		return
	if par["suche"] == "":
		var z := RandomNumberGenerator.new()
		z.seed = int(par["saat"])
		for i in range(int(par["n"])):
			var r := {}
			_setze(r, z)
			robis.append(r)
			if par.has("nur") and i != int(par["nur"]):       # die anderen stehen still
				r["art"] = "fertig"
				for b in r["m"].bodies:
					b["rb"].freeze = true
		return
	_wuerfeln()
	var nr := 0
	for x in wurf:
		var f := _aus_vektor(x)
		for l in range(int(par["lagen"])):
			if robis.size() <= nr:
				robis.append({})
			var z := RandomNumberGenerator.new()
			z.seed = int(par["saat"]) * 100 + l                 # alle Kandidaten mit denselben Lagen
			var r: Dictionary = robis[nr]
			_setze(r, z)
			var a = r["a"]
			a.folgen = A.FOLGEN.duplicate()
			a.folgen[par["suche"]] = f[0]
			a.versuch = A.VERSUCHE - 1                          # nur ein Versuch
			if par["suche"].begins_with("kriechen") or par["suche"] == "zurueck":
				a.immer = par["suche"]
			r["yaw"] = NAN
			nr += 1


func _schritt(r: Dictionary, dt: float) -> void:
	var m = r["m"]
	var a = r["a"]
	r["t"] += dt
	if par.has("nur") and Engine.get_physics_frames() % 60 == 0:
		var R: Basis = m.frame_of(m.rumpf).basis
		print("%5.1f s  %s %s  Becken %s Rumpf %s  Kopf zu %s Bauch zu %s  %s" % [r["t"], a.art, a.phase, m.frame_of(m.becken).origin.snappedf(0.01), m.frame_of(m.rumpf).origin.snappedf(0.01),
				R.y.snappedf(0.1), R.x.snappedf(0.1), " · ".join(a.meldungen.slice(-2))])
	if r["art"] == "auf":
		if r["t"] <= 0.1 and r["stoss"] != Vector3.ZERO:
			m.bodies[m.rumpf]["rb"].apply_central_force(r["stoss"] / 0.1)
		a.step(dt)
		if par["suche"].begins_with("bauch") and a.art == "folge" and Engine.get_physics_frames() % 6 == 0:
			r["nah"] = minf(r["nah"], _abstand(m))
		if a.fertig:
			r["dauer"] = r["t"]
			if a.uebergib(r["b"]):
				r["art"] = "steht"
				r["t"] = 0.0
		elif a.gescheitert:
			r["dauer"] = r["t"]
			r["art"] = "fertig"
		if par["suche"] == "zurueck" and a.folge.size() > 0:     # von der Seite auf den Rücken, weg von einer Wand vor dem Bauch
			if a.art != "folge" or a.i >= a.folge.size() - 1 and a.t > a.folge[-1][1] + a.folge[-1][2] - 0.02:
				var R: Basis = m.frame_of(m.rumpf).basis
				r["ok"] = R.x.y > 0.75
				r["nah"] = 1.0 - R.x.y
				r["dauer"] = r["t"]
				r["art"] = "fertig"
		elif par["suche"].begins_with("kriechen"):             # vier Runden, gezählt wird der Weg in Richtung Kopf (… _rueck: zu den Füssen)
			if a.runden == 1 and is_nan(r["yaw"]):
				r["yaw"] = _kopf(m)
				r["c0"] = m.com()
			elif a.runden > 4 or a.art != "folge" and a.runden > 0:
				var weg: Vector3 = (m.com() - r["c0"]).rotated(Vector3.UP, -r["yaw"])
				r["weg"] = weg.x * (-1.0 if par["suche"].ends_with("rueck") else 1.0)
				r["nah"] = 1.0 - r["weg"] + 0.5 * absf(weg.z) + 0.4 * absf(wrapf(_kopf(m) - r["yaw"], -PI, PI)) + (0.0 if a.runden > 4 else 0.5)
				r["art"] = "fertig"
		elif par["suche"] == "drehen":                         # zwei Runden, gezählt wird der Winkel zur Hangseite
			if a.runden == 1 and is_nan(r["yaw"]):
				r["yaw"] = _kopf(m)
				r["seite"] = a.richt
			elif a.art != "folge" and a.runden > 0 or a.runden > 2 or a.ist_bauch:
				r["nah"] = 1.0 - wrapf(r["yaw"] - _kopf(m), -PI, PI) * r["seite"] / PI + (0.0 if a.lage() == "bauch" else 0.5)
				r["art"] = "fertig"
		elif par["suche"] != "" and a.fertig:
			r["ok"] = true
			r["art"] = "fertig"
	else:
		r["b"].step(dt)
		if r["b"].umgefallen or r["t"] > 5.0:
			r["ok"] = not r["b"].umgefallen
			r["art"] = "fertig"
	m.step(dt)
	if r["art"] == "fertig":
		for b in m.bodies:
			b["rb"].freeze = true


func _kopf(m) -> float:
	"""direction of the head seen from above (rad, + = left)"""
	var y: Vector3 = m.frame_of(m.rumpf).basis.y
	return atan2(-y.z, y.x)


func _abstand(m) -> float:
	"""how far from «both soles flat, centre of mass above them» (0 = there)"""
	var so := []
	var kipp := 2.0
	for s in [-1, 1]:
		var F: Transform3D = m.fuss_xf(s)
		so.append(F * Vector3(0.04, -m.u("fuss_hoehe"), 0))
		kipp -= F.basis.y.dot(normal)
	var mi: Vector3 = (so[0] + so[1]) * 0.5
	var xi: Vector3 = m.com() + m.com_tempo() / 5.0 - mi
	return Vector2(xi.x, xi.z).length() + maxf(kipp, 0.0) + 2.0 * (maxf(0, so[0].dot(normal)) + maxf(0, so[1].dot(normal)))


func _bericht() -> void:
	var ok := 0
	if par.has("karte"):
		print("Karte %s %s m, Ort des Beckens −1.2 … 1.2 m, je Zeile ein Blick" % [par["lage"], par.get("hoehe", "0.10")])
		for j in range(KARTE_BLICK.size()):
			var zl := ""
			for k in range(13):
				var r: Dictionary = robis[j * 13 + k]
				zl += " *" if r["ok"] else {"bauch": " .", "ruecken": " r", "seite": " s"}[r["a"].lage()]
				ok += int(r["ok"])
			print("  %4d° %s" % [KARTE_BLICK[j], zl])
		print("  %d von %d" % [ok, robis.size()])
		quit(0)
		return
	var zeiten := []
	for r in robis:
		if r["ok"]:
			ok += 1
			zeiten.append(r["dauer"])
		else:
			print("  NICHT  Nr. %d Ort %s Hang %s  %s%s" % [robis.find(r), r["m"].com().snappedf(0.1), r["a"].hang.round(), " · ".join(r["a"].meldungen), "  danach umgefallen" if r["a"].fertig else ""])
	zeiten.sort()
	print("Aufstehen %s %s° blick %s lage %s: %d von %d (%.0f %%), Dauer Mitte %.1f s, längste %.1f s" % [par["boden"], par["neigung"], par.get("blick", "zufällig"),
			par["lage"], ok, robis.size(), 100.0 * ok / robis.size(), zeiten[zeiten.size() / 2] if ok > 0 else 0.0, zeiten[-1] if ok > 0 else 0.0])
	quit(0)


# ---- Suche ------------------------------------------------------------------------------------------------------------------
func _suche_start() -> void:
	schema = A.FOLGEN[par["suche"] if A.FOLGEN.has(par["suche"]) else "bauch"]
	for q in schema:
		mitte.append(float(q[1]) / DAUER)
		for k in q[4]:
			mitte.append(float(q[4][k]) / WINKEL)
	sigma = float(par["sigma"])
	streu.resize(mitte.size())
	streu.fill(1.0)
	pfad_c.resize(mitte.size())
	pfad_s.resize(mitte.size())
	seed(int(par["saat"]))


func _aus_vektor(x: PackedFloat64Array) -> Array:
	"""[sequence, penalty for values outside the limits]"""
	var out := []
	var strafe := 0.0
	var i := 0
	for q in schema:
		var t := clampf(x[i] * DAUER, 0.25, 2.2)
		strafe += absf(x[i] * DAUER - t)
		i += 1
		var p := {}
		for k in q[4]:
			var g: Array = GRENZE[(k as String).rstrip("+-")]
			var w := clampf(x[i] * WINKEL, g[0], g[1])
			strafe += absf(x[i] * WINKEL - w) / 50.0
			p[k] = w
			i += 1
		out.append([q[0], t, q[2], q[3], p])
	return [out, strafe]


func _wuerfeln() -> void:
	wurf = []
	schritte = []
	for j in range(int(par["pop"])):
		var y := PackedFloat64Array()
		var x := PackedFloat64Array()
		for i in range(mitte.size()):
			y.append(randfn(0.0, 1.0) * sqrt(streu[i]))
			x.append(mitte[i] + sigma * y[i])
		schritte.append(y)
		wurf.append(x)


func _auswerten() -> bool:
	var L := int(par["lagen"])
	var K := []
	var gut := 0
	for j in range(wurf.size()):
		var su := 0.0
		var mx := 0.0
		for l in range(L):
			var r: Dictionary = robis[j * L + l]
			var k: float = 0.02 * r["dauer"] if r["ok"] else 1.0 + minf(r["nah"], 3.0)
			gut += int(r["ok"])
			su += k / L
			mx = maxf(mx, k)
		K.append([0.7 * su + 0.3 * mx + _aus_vektor(wurf[j])[1], j])
	K.sort_custom(func(a, b): return a[0] < b[0])
	bestes = minf(bestes, K[0][0])
	_lernen(K.map(func(q): return q[1]))
	gen += 1
	if par["suche"].begins_with("kriechen"):
		var wege: Array = robis.map(func(r): return float(r.get("weg", 0.0)))
		wege.sort()
		print("   Weg in vier Runden: Mitte %.2f m, bester %.2f m" % [wege[wege.size() / 2], wege[-1]])
	print("%d  steht %d von %d, bestes %.3f, Mitte %.3f, sigma %.3f" % [gen, gut, robis.size(), K[0][0], K[K.size() / 2][0], sigma])
	_schreibe(_aus_vektor(mitte)[0])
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


func _schreibe(f: Array) -> void:
	if par["aus"] == "":
		return
	var z := "\t\"%s\": [\n" % par["suche"]
	for q in f:
		var p := []
		for k in q[4]:
			p.append("\"%s\": %.1f" % [k, q[4][k]])
		z += "\t\t[\"%s\", %.2f, %.2f, %s, {%s}],\n" % [q[0], q[1], q[2], str(q[3]), ", ".join(p)]
	var d := FileAccess.open(par["aus"], FileAccess.WRITE)
	d.store_string(z + "\t],\n")
