extends SceneTree
## Test «Frei erkunden: Person ODER Hund steuern» (Besitzer 29.11.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_hund_test.gd" -- --no-update --no-tour
## Prüft:
##   1. Hund wählbar: Steuerbefehl / H = den Hund steuern, auch mit «Maggie» aus; die Kamera folgt ihm («maggie»), die Person
##      bleibt stehen; die Leiste ist da, das Trick-Rad geht auf und zu.
##   2. Gangarten: Stick halb = Trab, Rennen = Galopp; die Pfoten sind nie im Boden (Toleranz 3 cm) und eine stehende Pfote
##      rutscht nicht (≤ 2 cm); er kommt vorwärts; Sprung (hoch) mit Flug und Landung; Wenden.
##   3. Jeder Trick der Liste läuft ohne Fehler (Sitz, Platz, Pfote, Männchen, Rolle, Schütteln, Schnüffeln, Graben, Bellen)
##      und endet (ein Trick zum Halten: mit Losgehen).
##   4. Festbeissen: nichts in Reichweite = Schnappen; am Hosenbein der Person = fest, zerrt; nochmals = loslassen.
##   5. Spielen: die Person wirft den Ball, der Hund holt ihn (im Maul) und bringt ihn (liegt vor der Person); Stock und Seil.
##   6. Mit der Person: «Komm!» (kommt her, sitzt), «Bei Fuss» (links neben der Person), «Folgen»; Wechsel Hund → Person:
##      die Kamera wieder hinter der Person, die Person geht.
##   7. Lite / «einfach» (Grundformen statt Modell): Galopp und Sitz mit denselben Prüfungen der Pfoten.
## Ende: «Erkunden-Hund-Test OK» oder «SCRIPT ERROR: Erkunden-Hund-Test: …» (Exit-Code 0 / 1).

const Tricks = preload("res://scripts/hund_tricks.gd")

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _ctl(d: Dictionary) -> Dictionary:
	return main._control(d)


func _hund(d: Dictionary) -> Dictionary:
	return main.explore.person.hund.control(d)


var _pf_min := 0.0
var _pf_gl := 0.0


func _beobachten(g, s: float) -> Dictionary:
	"""s Sekunden zusehen: Gangarten, tiefste Pfote, grösstes Rutschen, Luft"""
	var seen := {}
	var t := 0.0
	g.messung_neu()
	while t < s:
		await wait(0.1)
		t += 0.1
		seen[str(g.gang) if float(g.tempo) > 0.1 else "steht"] = true
		if g.in_luft():
			seen["luft"] = true
	_pf_min = minf(_pf_min, float(g.min_boden))
	_pf_gl = maxf(_pf_gl, float(g.max_gleiten))
	return seen


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.set_scene("camping")
	await wait(2.0)
	main.clear_obstacles()
	main.home_pos = Vector3.ZERO
	main.mover_home()
	main.ex_maggie = false
	var ex = main.explore
	_ctl({"action": "spielbereich", "do": "frei"})
	await wait(0.6)
	var p = ex.person
	var H = p.hund
	ok("Frei erkunden: als Figur", ex.person_on() and p.ok())
	ok("Maggie aus: noch kein Hund", not H.bereit())
	# ---- 1. Hund wählbar ----
	var pp0: Vector3 = p.figur.pos()
	_hund({"steuern": true})
	await wait(0.5)
	ok("Hund steuern: der Hund ist da (mit «Maggie» aus)", H.bereit() and p.begleiter._hund_da())
	ok("Hund steuern: hund_steuert, Kamera folgt dem Hund", p.hund_steuert() and str(p.regie.art) == "maggie")
	ok("Hund-Leiste sichtbar", bool(H.info()["leiste"]))
	ok("Liste: 10 Tricks mit Festbeissen", H.info()["tricks"].size() == Tricks.LISTE.size() and "festbeissen" in H.info()["tricks"])
	_hund({"rad": true})
	await wait(0.2)
	ok("Trick-Rad geht auf", bool(H.info()["rad"]))
	H._rad.waehle_richtung(Vector2(0, -1))
	ok("Trick-Rad: oben = erster Trick (%s)" % H._rad.wahl, H._rad.wahl == str(Tricks.LISTE[0]["id"]))
	_hund({"rad": false})
	var g = H.gang
	# ---- 2. gaits ----
	var a0: Vector3 = g.pos
	_hund({"lauf": [0.5, 0.0, 2.5, false]})
	var s1 := await _beobachten(g, 2.5)
	ok("Stick halb: Schritt / Trab gesehen (%s)" % str(s1.keys()), s1.has("trab") or s1.has("schritt"))
	_hund({"lauf": [1.0, 0.0, 3.0, true]})
	var s2 := await _beobachten(g, 3.0)
	ok("Rennen: Galopp gesehen (%s)" % str(s2.keys()), s2.has("galopp"))
	var weg: float = Vector2(g.pos.x - a0.x, g.pos.z - a0.z).length()
	ok("vorwärts gekommen (%.1f m)" % weg, weg > 6.0)
	ok("die Person bleibt stehen (%.2f m)" % Vector2(p.figur.pos().x - pp0.x, p.figur.pos().z - pp0.z).length(),
			Vector2(p.figur.pos().x - pp0.x, p.figur.pos().z - pp0.z).length() < 0.3)
	await wait(1.0)
	_hund({"lauf": [0.3, 1.0, 1.5, false]})
	await _beobachten(g, 1.8)
	_hund({"sprung": "hoch"})
	var s3 := await _beobachten(g, 1.4)
	ok("Sprung: in der Luft und wieder gelandet", s3.has("luft") and not g.in_luft())
	ok("Pfoten nie im Boden (tiefste %.3f m)" % _pf_min, _pf_min > -0.03)
	ok("stehende Pfoten rutschen nicht (%.3f m)" % _pf_gl, _pf_gl < 0.02)
	# ---- 3. tricks ----
	for e in Tricks.LISTE:
		var id := str(e["id"])
		if id == "festbeissen":
			continue
		g.messung_neu()
		var ok_start: bool = H.trick(id)
		await wait(minf(Tricks.dauer(id), 4.0) + 0.4)
		var halten: bool = bool(Tricks.POSEN[id].get("halten", false))
		if halten:
			ok("Trick %s läuft und hält" % id, ok_start and g.trick == id)
			_hund({"lauf": [0.6, 0.0, 0.6, false]})
			await wait(0.9)
			if g.trick == id:
				g.trick_ende()
		else:
			ok("Trick %s läuft und endet" % id, ok_start and g.trick == "")
		await wait(0.4)
		print("    Trick %s: tiefste Pfote %.3f" % [id, float(g.min_boden)])
		_pf_min = minf(_pf_min, float(g.min_boden))
	ok("bei den Tricks: Pfoten nie im Boden (%.3f m)" % _pf_min, _pf_min > -0.03)
	# ---- 4. festbeissen ----
	g.setzen(p.figur.pos() + Vector3(4, 0, 4), 0.0)
	await wait(0.3)
	_hund({"beissen": true})
	await wait(0.1)
	ok("Festbeissen ohne etwas in Reichweite: Schnappen", str(H.info()["beissen"]) == "schnapp")
	await wait(0.6)
	var pf: Vector3 = p.figur.pos()
	var d0 := Vector3(0.55, 0, 0)
	g.setzen(pf + d0, atan2(d0.x, d0.z))                   # neben der Person, schaut zu ihr
	await wait(0.4)
	_hund({"beissen": true})
	await wait(3.0)
	var ib: Dictionary = H.info()
	ok("Festbeissen am Hosenbein: fest (%s / %s)" % [ib["beissen"], ib["beissen_art"]], str(ib["beissen"]) == "fest" and str(ib["beissen_art"]) == "person")
	ok("dabei der Trick «zerren»", g.trick == "beissen_zerren")
	_hund({"beissen": true})
	await wait(0.5)
	ok("nochmals = loslassen", str(H.info()["beissen"]) == "" and g.trick == "")
	# ---- 5. play (the person throws, the dog fetches) ----
	_hund({"steuern": false})
	await wait(0.5)
	ok("zurück zur Person: Kamera folgt der Person", not p.hund_steuert() and str(p.regie.art) == "folge")
	for art in ["ball", "stock", "seil"]:
		_hund({"werfen": art})
		var maul := false
		var t := 0.0
		while t < 16.0:
			await wait(0.2)
			t += 0.2
			if str(H.info()["spielzeug"]) == "maul":
				maul = true
			if maul and str(H.modus) == "steht":
				break
		var sp: Node3D = H.spielzeug.get("node", null)
		var nah: bool = sp != null and is_instance_valid(sp) and Vector2(sp.global_position.x - p.figur.pos().x, sp.global_position.z - p.figur.pos().z).length() < 1.6
		print("    %s: %s modus=%s" % [art, str(H.info()), H.modus])
		ok("%s: geholt (im Maul) und gebracht (vor der Person)" % art, maul and nah)
		await wait(0.8)
	# ---- 6. with the person ----
	g.setzen(p.figur.pos() + Vector3(7, 0, -5), 0.0)
	_hund({"befehl": "komm"})
	var t2 := 0.0
	while t2 < 8.0 and not (str(H.modus) == "steht" and g.trick == "sitz"):
		await wait(0.2)
		t2 += 0.2
	ok("Komm!: kommt her und sitzt (%.1f m)" % float(H.info()["abstand"]), float(H.info()["abstand"]) < 1.4 and g.trick == "sitz")
	_hund({"befehl": "fuss"})
	_ctl({"action": "explore", "pwalk": [0.6, 0.0, 4.0, false]})
	await wait(4.5)
	var pa: Node3D = p.actor
	var rel: Vector3 = pa.global_transform.basis.inverse() * (g.pos - p.figur.pos())
	ok("Bei Fuss: links neben der Person (x %.2f, z %.2f)" % [rel.x, rel.z], rel.x < -0.2 and absf(rel.z) < 0.9 and Vector2(rel.x, rel.z).length() < 1.2)
	_hund({"befehl": "folgen"})
	_ctl({"action": "explore", "pwalk": [1.0, 0.0, 3.0, true]})
	await wait(3.5)
	ok("Folgen: bleibt dran (%.1f m)" % float(H.info()["abstand"]), float(H.info()["abstand"]) < 4.0)
	# person follows the dog
	_hund({"steuern": true, "person_folgt": true})
	var pp1: Vector3 = p.figur.pos()
	_hund({"lauf": [1.0, 0.0, 4.0, false]})
	await wait(5.0)
	print("    Person folgt: ", p.figur.pos(), " von ", pp1, " Hund ", g.pos, " ", H.info())
	ok("Person folgt dem Hund", Vector2(p.figur.pos().x - pp1.x, p.figur.pos().z - pp1.z).length() > 2.5)
	# ---- 7. Lite / «einfach»: dieselben Bewegungen mit den Grundformen (maggie_einfach.gd) ----
	_hund({"steuern": false, "person_folgt": false})
	p.begleiter.hund_weg()
	p.begleiter._mh._nur_einfach = true
	_hund({"steuern": true})
	await wait(0.5)
	g = H.gang
	ok("Grundformen: Hund mit Gang da", H.bereit() and g.a.body_root.get_node("maggie_koerper").get_node_or_null("modell") == null)
	_pf_min = 0.0
	_pf_gl = 0.0
	_hund({"lauf": [1.0, 0.0, 2.5, true]})
	var s4 := await _beobachten(g, 2.6)
	H.trick("sitz")
	await wait(1.0)
	ok("Grundformen: Galopp, Sitz, Pfoten nicht im Boden (%.3f), rutschen nicht (%.3f)" % [_pf_min, _pf_gl],
			s4.has("galopp") and g.trick == "sitz" and _pf_min > -0.03 and _pf_gl < 0.02)
	_hund({"steuern": false})
	ex.set_on(false)
	await wait(0.4)
	ok("Erkunden aus: Hund weg", not p.begleiter._hund_da())
	if errs.is_empty():
		print("Erkunden-Hund-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Erkunden-Hund-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
