extends SceneTree
## Kapitel 7 (Probestück) ohne Bild: die Figur läuft den Pfad vom Spalt bis zur Blumenwiese und in die Nische, Maggie kommt mit,
## an vielen Stellen kommt niemand über oder in die Wand, die Folgekamera steckt nie im Fels; das Kapitel ist in keinem Menü, wird
## nicht gespeichert, und nach dem Ende ist das Bergtal wieder da:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . --fixed-fps 30 -s "$PWD/../werkzeuge/kit_k7_test.gd" -- --no-update --no-tour
## Ende: «K7-Test OK» oder «SCRIPT ERROR: K7-Test: …».

const G = preload("res://scripts/kit_k7_gelaende.gd")
const KA = preload("res://scripts/kit_abenteuer.gd")
const KS = preload("res://scripts/kit_stand.gd")
const Bt = preload("res://scripts/bergtal.gd")

var errs: Array = []
var m
var k
var cam_fels := 0
var cam_n := 0
var cam_eng := 0
var maggie_weg := 0.0
var maggie_fels := 0


func _initialize() -> void:
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


func tal() -> Vector2:
	return k.par.tal_von(k.figur.pos())


func _bis(cond: Callable, n: int) -> bool:
	for i in range(n):
		if cond.call():
			return true
		await process_frame
	return cond.call()


func geh(p: Vector2, r := 1.0, max_f := 900) -> bool:
	var w: Vector3 = k.par.W(k.par.G(p.x, p.y))
	for i in range(max_f):
		if tal().distance_to(p) < r:
			return true
		if k.phase == "film":
			c({"do": "skip"})
		c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "s": 0.3})
		await process_frame
		_kamera()
	print("     hängt bei ", tal(), " auf dem Weg zu ", p, " D ", G.abstand(tal().x, tal().y))
	return false


func _kamera() -> void:
	if k.phase != "spiel":
		return
	var v: Vector3 = k.bt.V(m.view_cam.global_position)
	cam_n += 1
	if v.y < G.hoehe(v.x, v.z) + 0.05:
		cam_fels += 1
	if m.view_cam.global_position.distance_to(k.figur.pos() + Vector3(0, 1.5, 0)) < 1.2:
		cam_eng += 1
	if k.hund != null:
		var h: Vector3 = k.bt.V(k.hund.welt())
		maggie_weg = maxf(maggie_weg, Vector2(h.x, h.z).distance_to(tal()))
		if G.abstand(h.x, h.z) < -0.3:
			maggie_fels += 1


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _frames(60)
	pruef(not 7 in KA.kapitel_liste() and KA.naechstes_kapitel(6) == -1 and not 7 in KS.KAPITEL, "Kapitel 7 in keinem Menü, kein «Weiter» nach Kapitel 6")
	var stand := JSON.stringify(KS.stand())
	c({"do": "start", "kapitel": 7, "rolle": "tochter", "name": "Nina", "touch": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"], 6000)
	k = m.kit
	pruef(k.kapitel == 7 and k.par.boden != null and k.par.boden.welt != null, "Start nur über den Entwickler-Aufruf")
	print("     ", k.par.boden.welt.info(), " ", G.info())
	var sichtbar := 0
	for ch in k.bt.tal.get_children():
		if ch is Node3D and ch.visible:
			sichtbar += 1
	print("     sichtbare Teile unter dem Tal: ", sichtbar)
	# 1 the way: every 4 m along the trail to the clearing and on to the end
	var ok := true
	for s in range(4, int(G.laenge()) - 5, 4):
		var i: int = G.naechst(G.punkt(float(s)))
		ok = (await geh(G.pfad[i], 1.3)) and ok
		if not ok:
			break
	pruef(ok, "Die Figur läuft den ganzen Pfad (%.0f m), am Ende bei %s" % [G.laenge(), str(tal().round())])
	pruef(maggie_weg < 12.0, "Maggie kommt mit (höchstens %.1f m weg)" % maggie_weg)
	pruef(maggie_fels == 0, "Maggie nie im Fels (%d Bilder)" % maggie_fels)
	pruef(cam_fels == 0, "Kamera nie im Fels (%d von %d Bildern), näher als 1,2 m: %d" % [cam_fels, cam_n, cam_eng])
	# 2 the side place, there and back
	var L: Array = G.NISCHEN[0]
	c({"do": "setzen", "tal": [G.pfad[G.naechst(G.punkt(106.0))].x, G.pfad[G.naechst(G.punkt(106.0))].y]})
	await _frames(5)
	ok = true
	var hin: Array = G._linie(L, 2.0)
	var rueck := hin.duplicate()
	rueck.reverse()
	for e in hin + rueck:
		ok = (await geh(Vector2(e[0], e[1]), 1.2)) and ok
	pruef(ok, "In die Nische und zurück")
	# 3 nobody gets over the walls: from many places to both sides, running, 4 s each, also with jumps
	var raus := 0
	var weit := 0.0
	for s in range(8, int(G.laenge()) - 4, 12):
		for sd in [-1.0, 1.0]:
			var p: Vector2 = G.pfad[G.naechst(G.punkt(float(s)))]
			var q: Vector2 = G.quer(G.naechst(p)) * sd
			c({"do": "setzen", "tal": [p.x, p.y]})
			await _frames(2)
			var z: Vector2 = p + q * 60.0
			var w: Vector3 = k.par.W(Vector3(z.x, 700, z.y))
			for i in range(120):
				c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "sprung": i % 25 == 20, "aktion": i % 40 == 30, "s": 0.2})
				await process_frame
			var D: float = G.abstand(tal().x, tal().y)
			weit = minf(weit, D)
			var hoch: float = k.bt.V(k.figur.pos()).y - G.boden(tal().x, tal().y)
			if D < -0.4 or hoch > 2.0:
				raus += 1
				print("     über die Wand bei s ", s, " Seite ", sd, " D ", D, " hoch ", hoch)
	pruef(raus == 0, "Niemand kommt über die Wand (%d Versuche, tiefster Punkt im Fels %.2f m)" % [2 * int((G.laenge() - 12.0) / 12.0 + 1), -weit])
	# 4 the glowing point only after standing for a long time
	c({"do": "setzen", "tal": [G.pfad[120].x, G.pfad[120].y]})
	await _frames(10)
	var kein: bool = k.k3.kein_marker()
	await _frames(650)
	pruef(kein and not k.k3.kein_marker(), "Der leuchtende Punkt hilft erst nach langem Stehen")
	pruef(JSON.stringify(KS.stand()) == stand, "Nichts im Spielstand gemerkt")
	# 5 the end: the Bergtal as before
	c({"do": "stop"})
	await _frames(60)
	pruef(not Bt.aussen_fn.is_valid() and Bt.aussen_rect == Rect2(), "Nach dem Ende gilt wieder das Bergtal")
	if errs.is_empty():
		print("K7-Test OK")
	else:
		print("SCRIPT ERROR: K7-Test: ", errs)
	quit(0 if errs.is_empty() else 1)
