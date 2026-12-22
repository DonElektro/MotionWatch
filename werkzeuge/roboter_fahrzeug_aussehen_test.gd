extends SceneTree
## CI: --fixed-fps 60
## Test «Aussehen von Quad und Mover» (Besitzer 22.12.2026, Skizze 2): nur Bild, die Physik bleibt. Ohne Labor und ohne Bild,
## die Fahrzeuge stehen allein in einer kleinen Welt (Boden, Stufe):
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_fahrzeug_aussehen_test.gd"
## Geprüft:
##   1. Masse, Schwerpunkt, Trägheit, Kollisionsformen, Kopf-Kamera = Werte von Sim 3.124.0 (vor dem neuen Aussehen, gemessen);
##      dazu der Weg einer festen Probefahrt über eine Stufe (gleiche Rechnung = gleicher Weg)
##   2. nichts ragt durch ein Rad: alle Bild-Teile gegen den Zylinder jedes Rads, Lenkeinschlag −90 … 90° (Auto: bis innen),
##      ganz ein- und ausgefedert, Mover mit gekippten Wippen; Startwerte und Grenzwerte der Regler
##   3. nichts verdeckt die Kopf-Kamera (Blick nach vorne und auf die Seiten)
##   4. Masse der Skizze: Ablage 2 cm (Quad) / 5 cm (Mover) über dem Rumpf, Kotflügel nur am Quad, Differential frei
##   5. wenige Netze (höchstens so viele wie vorher), Lite weniger Dreiecke; der Wanderwagen baut noch
## --gegenprobe: ein Punkt im Schwenkbereich, der Test muss rot werden. --messen schreibt nur die Werte von 1. (für den Vergleich vorher / nachher).
## Ende: «Fahrzeug-Aussehen-Test OK» oder «SCRIPT ERROR: Fahrzeug-Aussehen-Test: …» (Exit-Code 0 / 1).

const FM = preload("res://scripts/roboter_fahrzeug_modell.gd")
const Quality = preload("res://scripts/quality.gd")
# Sätze der Regler: Startwerte und Grenzwerte
const SAETZE := {
	"start": {},
	"klein": {"rad_d": 0.16, "spur": 0.40, "radstand": 0.40, "federweg": 0.02, "mast": 0.15},
	"gross": {"rad_d": 0.60, "spur": 1.40, "radstand": 1.60, "federweg": 0.30, "mast": 1.50},
	"schmal": {"spur": 0.40}, "breit": {"spur": 1.40}, "kurz": {"radstand": 0.40}, "lang": {"radstand": 1.60},
	"rad_klein": {"rad_d": 0.12}, "rad_gross": {"rad_d": 0.60}, "weg_kurz": {"federweg": 0.02}, "weg_lang": {"federweg": 0.30}}

# gemessen mit Sim 3.124.0 (altes Aussehen): Masse | Schwerpunkt | Trägheit | Kopf-Kamera | Kollisionsformen; «fahrt» = Endpunkt
const SOLL := {
	"mover/breit": "18.90000|0.01806,-0.00103,0.00000|4.31437,5.21178,1.75216|0.27360,0.75730,0.00000|4237777231",
	"mover/fahrt": "3.3375,0.3800,-0.4733",
	"mover/gross": "18.90000|0.03411,0.04421,0.00000|5.96381,8.47258,7.19210|0.45300,1.75730,0.00000|659653983",
	"mover/klein": "18.90000|0.00942,-0.01520,0.00000|0.38412,0.58863,0.48102|0.17700,0.40730,0.00000|319998812",
	"mover/kurz": "18.90000|0.00942,-0.00103,0.00000|1.68685,1.60224,0.77014|0.17700,0.75730,0.00000|1041807120",
	"mover/lang": "18.90000|0.03411,-0.00103,0.00000|1.68685,6.10991,5.27781|0.45300,0.75730,0.00000|1381465715",
	"mover/rad_gross": "18.90000|0.01806,-0.01532,0.00000|1.64241,2.46052,1.83144|0.27360,0.75730,0.00000|1544492982",
	"mover/rad_klein": "18.90000|0.01806,0.00754,0.00000|1.73802,2.67374,1.71384|0.27360,0.75730,0.00000|2179350895",
	"mover/schmal": "18.90000|0.01806,-0.00103,0.00000|0.66898,1.56638,1.75216|0.27360,0.75730,0.00000|1500859775",
	"mover/start": "18.90000|0.01806,-0.00103,0.00000|1.68685,2.58426,1.75216|0.27360,0.75730,0.00000|2997804118",
	"mover/weg_kurz": "18.90000|0.01806,-0.00103,0.00000|1.68685,2.58426,1.75216|0.27360,0.75730,0.00000|2997804118",
	"mover/weg_lang": "18.90000|0.01806,-0.00103,0.00000|1.68685,2.58426,1.75216|0.27360,0.75730,0.00000|2997804118",
	"q4/breit": "19.10000|0.01543,0.01406,0.00000|3.83946,4.45012,1.37914|0.26650,0.75730,0.00000|2889790140",
	"q4/fahrt": "4.3396,0.3648,-0.8442",
	"q4/gross": "19.10000|0.03346,0.06165,0.00000|5.36533,8.02707,7.15287|0.49600,1.75730,0.00000|2774929408",
	"q4/klein": "19.10000|0.00942,0.00098,0.00000|0.33026,0.57514,0.45625|0.19000,0.40730,0.00000|2890703133",
	"q4/kurz": "19.10000|0.00942,0.01406,0.00000|1.12159,1.08792,0.73481|0.19000,0.75730,0.00000|1283941836",
	"q4/lang": "19.10000|0.03346,0.01406,0.00000|1.12159,5.64465,5.29154|0.49600,0.75730,0.00000|595102800",
	"q4/rad_gross": "19.10000|0.01543,0.02819,0.00000|0.93868,1.60260,1.32588|0.26650,0.75730,0.00000|1744865115",
	"q4/rad_klein": "19.10000|0.01543,0.00558,0.00000|1.26490,1.82782,1.42687|0.26650,0.75730,0.00000|538537796",
	"q4/schmal": "19.10000|0.01543,0.01406,0.00000|0.57679,1.18745,1.37914|0.26650,0.75730,0.00000|855873031",
	"q4/start": "19.10000|0.01543,0.01406,0.00000|1.12159,1.73225,1.37914|0.26650,0.75730,0.00000|54837570",
	"q4/weg_kurz": "19.10000|0.01543,0.02819,0.00000|1.06833,1.73225,1.32588|0.26650,0.75730,0.00000|273215262",
	"q4/weg_lang": "19.10000|0.01543,-0.01139,0.00000|1.30028,1.73225,1.55783|0.26650,0.75730,0.00000|21768770",
}

var errs := []
var n_ok := 0
var welt: Node3D


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	_run.call_deferred()


func _boden(pos: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = FM.LAYER_GELAENDE
	sb.set_meta("boden", "fels")
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	sb.position = pos
	welt.add_child(sb)


func bauen(art: String, satz: Dictionary, lite := false):
	Quality.set_lite(lite)
	var m = (load("res://scripts/roboter_fahrzeug_wagen.gd") if art == "wagen" else FM).new()
	m.setze_art(art)
	for k in satz:
		m.set_param(k, satz[k])
	welt.add_child(m)
	m.space_rid = welt.get_world_3d().space
	m.build(Transform3D(), {})
	Quality.set_lite(false)
	return m


func formen(m) -> String:
	var out := []
	for c in m.chassis.get_children():
		if c is CollisionShape3D:
			var sh: Shape3D = c.shape
			out.append("%s@%s" % [str(sh.size.snapped(Vector3.ONE * 1e-4)) if sh is BoxShape3D else "%.4f" % (sh as SphereShape3D).radius, str(c.position.snapped(Vector3.ONE * 1e-4))])
	return " ".join(PackedStringArray(out))


func werte(m) -> String:
	var c: Vector3 = m.chassis.center_of_mass
	var i: Vector3 = m.chassis.inertia
	var k: Transform3D = m.chassis.global_transform.affine_inverse() * m.robot_cam.global_transform
	return "%.5f|%.5f,%.5f,%.5f|%.5f,%.5f,%.5f|%.5f,%.5f,%.5f|%d" % [m.chassis.mass, c.x, c.y, c.z, i.x, i.y, i.z, k.origin.x, k.origin.y, k.origin.z, formen(m).hash()]


func fahrt(m) -> String:
	"""fixed test drive: straight over a 10 cm step, then a curve, brake; where it ends"""
	var bew = load("res://scripts/roboter_fahrzeug_bewegung.gd").new()
	bew.m = m
	for ph in [["auto", Vector3(0, 1, 0), 240], ["allrad", Vector3(0, 0.6, 0.6), 120], ["allrad", Vector3.ZERO, 60]]:
		bew.gang = ph[0]
		bew.cmd = ph[1]
		for i in int(ph[2]):
			await physics_frame
			bew.step(1.0 / Engine.physics_ticks_per_second)
			m.step(1.0 / Engine.physics_ticks_per_second)
	var o: Vector3 = m.chassis.global_position
	return "%.4f,%.4f,%.4f" % [o.x, o.y, o.z]


func _run() -> void:
	welt = Node3D.new()
	root.add_child(welt)
	Engine.physics_ticks_per_second = 120
	_boden(Vector3(0, -0.5, 0), Vector3(60, 1, 60))
	_boden(Vector3(4.0, 0.0, 0), Vector3(4, 0.2, 20))
	await physics_frame
	await physics_frame
	var ist := {}
	for art in ["q4", "mover"]:
		for s in SAETZE:
			var m = bauen(art, SAETZE[s])
			ist[art + "/" + s] = werte(m)
			if s == "start":
				ist[art + "/fahrt"] = await fahrt(m)
			m.free()
	if "--messen" in OS.get_cmdline_user_args():
		print("MESSEN ", JSON.stringify(ist))
		quit(0)
		return
	for k in SOLL:
		if not k.ends_with("fahrt"):
			ok("Physik wie vorher: " + k, str(ist[k]) == SOLL[k], "" if str(ist[k]) == SOLL[k] else "%s statt %s" % [ist[k], SOLL[k]])
			continue
		var a := Array(str(ist[k]).split(",")).map(func(x): return float(x))
		var b := Array(str(SOLL[k]).split(",")).map(func(x): return float(x))
		var ab := Vector3(a[0] - b[0], a[1] - b[1], a[2] - b[2]).length()
		ok("Probefahrt endet am gleichen Ort: %s (%.1f mm)" % [k, ab * 1000.0], ab < 0.002)
	for art in ["q4", "mover"]:
		for s in SAETZE:
			_durchdringung(art, s)
		_kamera(art)
		_skizze(art)
	_netze()
	if errs.is_empty():
		print("Fahrzeug-Aussehen-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Fahrzeug-Aussehen-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func punkte(n: Node3D, bis: Node3D, ohne := []) -> PackedVector3Array:
	"""points on all nets below n (in the frame of bis), every 1.5 cm"""
	var out := PackedVector3Array()
	for mi in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
		var xf := Transform3D()
		var k: Node = mi
		var weg := false
		while k != bis:
			weg = weg or k in ohne
			xf = (k as Node3D).transform * xf
			k = k.get_parent()
		if weg:
			continue
		var f: PackedVector3Array = (mi as MeshInstance3D).mesh.get_faces()
		for i in range(0, f.size(), 3):
			var a := xf * f[i]
			var u := xf * f[i + 1] - a
			var v := xf * f[i + 2] - a
			var t := clampi(int(ceil(maxf(maxf(u.length(), v.length()), (u - v).length()) / 0.015)), 1, 60)
			for p in t + 1:
				for q in t + 1 - p:
					out.append(a + u * (float(p) / t) + v * (float(q) / t))
	return out


func _durchdringung(art: String, satz: String) -> void:
	"""every fixed or moving part against the room each wheel needs (turned to any angle), at the ends of the suspension"""
	var m = bauen(art, SAETZE[satz])
	var g: Dictionary = m.BILD.masse(m)
	var platz: bool = g["platz"]
	var r: float = g["r"]
	var hb := float(g["b"]) * 0.5
	var xs: Array = m._rad_x()
	var eng := false                                   # (the wheels already overlap each other: small wheelbase, big wheels)
	for i in xs.size() - 1:
		eng = eng or float(xs[i]) - float(xs[i + 1]) < 2.0 * r
	var tief := 0.0                                    # deepest point in a wheel (m)
	var wo := ""
	var fest := punkte(m.chassis.get_node("karosserie"), m.chassis)
	var lagen := [[0.0, 0.0, 0.0], [m.RUHE_ANTEIL, 0.0, 0.0], [1.0, 0.0, 0.0]]
	if art == "mover":
		lagen += [[0.5, 0.45, 0.6], [0.5, -0.45, -0.6], [0.5, 0.2, -0.6]]
	for lage in lagen:
		m.wippe = lage[1]
		m.bogie = [lage[2], -lage[2]]
		for w in m.raeder:
			w["comp"] = float(m.bp["federweg"]) * float(lage[0])
			w["kontakt"] = true
			w["boden"] = "fels"
			w["phi"] = 0.0
		m._bild_raeder()
		var teile := [["Karosserie", fest]]
		if "--gegenprobe" in OS.get_cmdline_user_args():   # (must fail: a bar where the wheel turns)
			teile.append(["Gegenprobe", PackedVector3Array([Vector3(float(g["hx"]), m.y_rad_ruhe(), float(g["hs"]) - r * 0.9)])])
		for nm in ["schwinge_*", "federbein_*", "wippe_*", "bogie_*", "buegel"]:
			for mi in m.chassis.find_children(nm, "MeshInstance3D", true, false):
				teile.append([str(mi.name) + "/" + str(mi.get_parent().name), punkte(mi, m.chassis)])
		for w in m.raeder:
			var nabe: Vector3 = (w["knoten"] as Node3D).position
			for t in teile:
				if eng and str(t[0]).begins_with("buegel"):
					continue
				for p in t[1]:
					var d: Vector3 = p - nabe
					var rho := Vector2(d.x, d.z).length()
					var in_rad := 0.0
					if platz:                          # any steering angle: turn the wheel so that it comes as near as it can
						in_rad = r - Vector2(sqrt(maxf(0.0, rho * rho - pow(minf(rho, hb), 2.0))), d.y).length()
						if art == "q4" and d.y > r * 0.33:   # the fender turns with it
							var hw: float = g["hw"]
							var nah := Vector2(sqrt(maxf(0.0, rho * rho - pow(minf(rho, hw), 2.0))), d.y).length()
							if nah < r * 1.17 and Vector2(rho, d.y).length() > r * 1.06 and not str(t[0]).begins_with("buegel"):
								in_rad = maxf(in_rad, r * 1.17 - nah)
					elif absf(d.z) < hb:
						in_rad = r - Vector2(d.x, d.y).length()
					if in_rad > tief:
						tief = in_rad
						wo = "%s in %s, Lage %s" % [t[0], w["key"], str(lage)]
	ok("%s / %s: kein Teil in einem Rad%s" % [art, satz, "" if platz else " (Räder gerade: für 90° ist die Spur zu schmal)"], tief < 0.001, "" if tief < 0.001 else "%.1f mm: %s" % [tief * 1000.0, wo])
	# what turns with the wheel keeps clear of the tyre
	var tr: Array = m.chassis.find_children("traeger", "MeshInstance3D", true, false)
	var schlimm := 0.0
	for p in punkte(tr[0], tr[0].get_parent()):
		var rad := Vector2(p.x, p.y).length()
		if absf(p.z) < hb and rad > r * 0.52:
			schlimm = maxf(schlimm, r - rad)
	ok("%s / %s: Radträger und Kotflügel streifen den Reifen nicht" % [art, satz], schlimm < 0.0005, "" if schlimm < 0.0005 else "%.1f mm" % (schlimm * 1000.0))
	m.free()


func _kamera(art: String) -> void:
	"""the camera of the head looks over everything: to the front and to the sides nothing in 70° up / down x 90° across"""
	for satz in ["start", "klein"]:
		var m = bauen(art, SAETZE[satz])
		var alle := punkte(m.chassis, m.chassis, [m.cam_head])
		for grad in [0.0, 60.0, -60.0]:
			m.set_target("pan", grad)
			var inv: Transform3D = (m.chassis.global_transform.affine_inverse() * m.robot_cam.global_transform).affine_inverse()
			var k := 0
			for p in alle:
				var q: Vector3 = inv * p
				if q.z < -0.01 and absf(q.y / q.z) < tan(deg_to_rad(35.0)) and absf(q.x / q.z) < 1.0:
					k += 1
			ok("%s / %s: Kopf-Kamera %.0f°: nichts im Bild" % [art, satz, grad], k == 0, "" if k == 0 else "%d Punkte" % k)
		m.free()


func _skizze(art: String) -> void:
	"""the numbers of sketch 2 at the start values (m, frame of the body: top of the body = +0.08)"""
	var m = bauen(art, {})
	var F: Dictionary = m.BILD.FORM[art]
	var h: float = float(F["ablage"]) + float(m.BILD.PLATTE)
	ok("%s: Gepäckablage %.1f cm über dem Rumpf (Skizze %d cm)" % [art, h * 100.0, 2 if art == "q4" else 5], absf(h - (0.02 if art == "q4" else 0.05)) < 0.005)
	var hoch := 0.0
	var unter := 0
	for p in punkte(m.chassis.get_node("karosserie"), m.chassis):
		hoch = maxf(hoch, p.y)
		if art == "mover" and absf(p.x + 0.12) < 0.017 and absf(p.z) < 0.15 and p.y > 0.109 and p.y < 0.112:
			unter += 1
	ok("%s: höchster Punkt des Gepäcks %.1f cm über dem Rumpf" % [art, (hoch - 0.08) * 100.0], hoch - 0.08 < (0.15 if art == "q4" else 0.19))
	if art == "mover":
		ok("mover: Luft zwischen Querstange und Ablage", unter == 0, str(unter))
	var kf := 0
	for p in punkte(m.chassis.find_children("traeger", "MeshInstance3D", true, false)[0], m.chassis.find_children("traeger", "MeshInstance3D", true, false)[0].get_parent()):
		if absf(p.x) > m.r() * 0.9:
			kf += 1
	ok("%s: %s" % [art, "Kotflügel" if art == "q4" else "keine Kotflügel"], (kf > 0) == (art == "q4"))
	m.free()


func _netze() -> void:
	for e in [["q4", 26], ["mover", 24]]:
		var zahl := []
		for lite in [false, true]:
			var m = bauen(e[0], {}, lite)
			var n := 0
			var d := 0
			for mi in m.chassis.find_children("*", "MeshInstance3D", true, false):
				if m.cam_head.is_ancestor_of(mi):
					continue
				n += 1
				d += (mi as MeshInstance3D).mesh.get_faces().size() / 3
			zahl += [n, d]
			m.free()
		ok("%s: %d Netze, %d Dreiecke · Lite %d Netze, %d Dreiecke" % [e[0], zahl[0], zahl[1], zahl[2], zahl[3]], zahl[0] <= int(e[1]) and zahl[3] < zahl[1] * 0.4)
	var w = bauen("wagen", {})
	ok("Wanderwagen baut mit seinem eigenen Aussehen", w.built_ok and w.chassis.get_node_or_null("karosserie") == null and w.chassis.get_node_or_null("deckel") != null)
	w.free()
