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
##   8. Belegung (erkunden_tasten.gd, 29.11.2026): Standard ohne Doppelbelegung; echte Tastendrücke: F2 = Bedienfeld,
##      F3 = TV-Modus (die früheren H / T), H = Person ⇄ Hund, T kurz = Hund-Leiste, T halten = Trick-Rad; neu belegen legt
##      ein eigenes Profil an (H frei, Y wirkt), gespeichert und neu geladen gleich; doppelt belegt wird angezeigt;
##      «Standard wiederherstellen», Profil löschen; das Fenster «Belegung» geht auf und zu.
##   9. Neue Beissziele (hund_beissziele.gd): Äste / Stöcke / Wanderstöcke liegen in der Welt; kurzer Stock = getragen (über
##      dem Boden, an der Schnauze), Ast / Wanderstock = geschleift (kommt mit, ein Ende am Boden); getragener Rucksack: am
##      Riemen, die Person lehnt sich und wird ein wenig gezogen; Ärmel nur, wenn die Person sitzt; Rucksack im Camp
##      geschleift, das Camp merkt sich den neuen Platz.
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


func _bis(f: Callable, max_s: float) -> bool:
	"""auf den Zustand warten (höchstens max_s Sekunden), statt eine feste Zeit"""
	var ende := Time.get_ticks_msec() + int(max_s * 1000.0)
	while not bool(f.call()) and Time.get_ticks_msec() < ende:
		await process_frame
	return bool(f.call())


func _ctl(d: Dictionary) -> Dictionary:
	return main._control(d)


func _hund(d: Dictionary) -> Dictionary:
	return main.explore.person.hund.control(d)


var _pf_min := 0.0
var _pf_gl := 0.0


func _beobachten(g, s: float) -> Dictionary:
	"""s Sekunden zusehen: Gangarten, tiefste Pfote, grösstes Rutschen, Luft"""
	var seen := {}
	g.messung_neu()
	# 23.12.2026: s Sekunden des Hundes (g.uhr, höchstens 0,4 s je Bild), nicht der Uhr
	var u0: float = g.uhr
	var ende := Time.get_ticks_msec() + 60000
	while g.uhr - u0 < s and Time.get_ticks_msec() < ende:
		await wait(0.1)
		seen[str(g.gang) if float(g.tempo) > 0.1 else "steht"] = true
		if g.in_luft():
			seen["luft"] = true
	_pf_min = minf(_pf_min, float(g.min_boden))
	_pf_gl = maxf(_pf_gl, float(g.max_gleiten))
	return seen


func _taste(code: int, druck: bool) -> void:
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.physical_keycode = code
	ev.pressed = druck
	root.push_input(ev)


func _tippen(code: int, halten := 0.05) -> void:
	_taste(code, true)
	await wait(halten)
	_taste(code, false)
	await wait(0.15)


func _antippen(code: int) -> void:
	"""drücken und gleich loslassen (die Belegung hört auf die Ereignisse). 23.12.2026: «T kurz» heisst unter 0,3 s; mit einer Wartezeit
	dazwischen wurde daraus auf einem vollen Rechner «T halten»"""
	_taste(code, true)
	_taste(code, false)
	await wait(0.15)


func _belegung(ex, p, H) -> void:
	var TB = p.tasten
	var Steu = load("res://scripts/roboter_steuerung.gd")
	TB.control({"profil": "Standard"})
	var i0: Dictionary = TB.info()
	ok("Belegung: Profil Standard, H / T / F2 / F3", str(i0["profil"]) == "Standard" and int(i0["tasten"]["wechsel"]) == KEY_H
			and int(i0["tasten"]["rad"]) == KEY_T and int(i0["tasten"]["panel"]) == KEY_F2 and int(i0["tasten"]["tv"]) == KEY_F3)
	ok("Belegung: Standard ohne Doppelbelegung (%s)" % str(i0["doppelt"]), (i0["doppelt"] as Array).is_empty())
	var pan0: bool = main.ui_root.visible
	await _tippen(KEY_F2)
	ok("F2 = Bedienfeld ein / aus (früher H)", main.ui_root.visible != pan0)
	await _tippen(KEY_F2)
	ok("F2 nochmals = wie vorher", main.ui_root.visible == pan0)
	var tv0: bool = main.tv.on
	await _tippen(KEY_F3)
	ok("F3 = TV-Modus (früher T)", main.tv.on != tv0)
	await _tippen(KEY_F3)
	ok("F3 nochmals = TV-Modus wie vorher", main.tv.on == tv0)
	var st0: bool = H.steuert
	await _tippen(KEY_H)
	await wait(0.4)
	ok("H = Person ⇄ Hund (echte Taste)", H.steuert != st0)
	var zu0 := bool(H._bar.get_meta("zu", false))
	await _antippen(KEY_T)
	ok("T kurz = Hund-Leiste ein / aus", bool(H._bar.get_meta("zu", false)) != zu0 and not H._rad.visible)
	await _antippen(KEY_T)
	_taste(KEY_T, true)
	await _bis(func(): return H._rad.visible, 6.0)      # (ab 0,3 s; auf den Zustand warten)
	ok("T halten = Trick-Rad offen", H._rad.visible)
	_taste(KEY_T, false)
	await wait(0.15)
	ok("T loslassen = Rad zu", not H._rad.visible)
	await _tippen(KEY_G)
	await wait(0.1)
	ok("G = Festbeissen (echte Taste, %s)" % TB.letzte, TB.letzte in ["p_beissen", "h_beissen"] and str(H.info()["beissen"]) != "")
	H.loslassen()
	await wait(0.5)
	# neu belegen: Person ⇄ Hund auf Y
	var st1: bool = H.steuert
	TB.control({"belege": ["wechsel", "taste", KEY_Y]})
	var i1: Dictionary = TB.info()
	ok("neu belegen: eigenes Profil angelegt (%s)" % str(i1["profil"]), str(i1["profil"]) != "Standard" and int(i1["tasten"]["wechsel"]) == KEY_Y)
	await _tippen(KEY_H)
	await wait(0.3)
	ok("H ist jetzt frei (kein Wechsel)", H.steuert == st1)
	await _tippen(KEY_Y)
	await wait(0.3)
	ok("Y = Person ⇄ Hund", H.steuert != st1)
	ok("gespeichert: user://erkunden_tasten.json", FileAccess.file_exists("user://erkunden_tasten.json"))
	var s2 = Steu.new()
	s2.akt_liste = TB.AKTIONEN
	s2.datei = TB.DATEI
	s2.std_cb = TB.standard
	s2.laden()
	ok("neu geladen: gleiches Profil, Y (%s)" % s2.aktiv, s2.aktiv == str(i1["profil"]) and int(s2.prof()["tasten"]["wechsel"]) == KEY_Y)
	TB.control({"belege": ["panel", "taste", KEY_Y]})
	var dp: Array = TB.info()["doppelt"]
	ok("doppelt belegt wird angezeigt (%s)" % str(dp), "panel" in dp and "wechsel" in dp)
	TB.control({"fenster": true})
	await wait(0.2)
	ok("Fenster «Belegung» offen", bool(TB.info()["fenster"]) and TB.steu._map != null and TB.steu._map.is_visible_in_tree())
	TB.steu.start_capture("lampe", "taste")
	await _tippen(KEY_K)
	ok("«Taste drücken …»: K für die Stirnlampe", TB.taste_von("lampe") == KEY_K and TB.steu.capture.is_empty())
	TB.steu.start_capture("lampe", "pad")
	var jb := InputEventJoypadButton.new()
	jb.button_index = JOY_BUTTON_Y
	jb.pressed = true
	root.push_input(jb)
	await wait(0.15)
	var pb: Dictionary = TB.prof()["pad"].get("lampe", {})
	ok("«Knopf drücken …»: Controller Y für die Stirnlampe (%s)" % str(pb), str(pb.get("t", "")) == "knopf" and int(pb.get("i", -1)) == JOY_BUTTON_Y and TB.steu.capture.is_empty())
	_taste(KEY_ESCAPE, true)
	await wait(0.1)
	_taste(KEY_ESCAPE, false)
	await wait(0.1)
	ok("Esc schliesst das Fenster (Erkunden bleibt an)", not bool(TB.info()["fenster"]) and ex.on and ex.person_on())
	TB.control({"standard": true})
	var i2: Dictionary = TB.info()
	ok("Standard wiederherstellen: H, keine Doppelbelegung", int(i2["tasten"]["wechsel"]) == KEY_H and (i2["doppelt"] as Array).is_empty())
	TB.control({"loeschen": true})
	ok("Profil löschen: zurück auf Standard", str(TB.info()["profil"]) == "Standard")
	ok("PS5-Standard: Kamera auf dem rechten Stick, Gehen links", TB.kamera_auf_stick(1) and not TB.kamera_auf_stick(0) and TB.ps5())
	TB.kamera_links()
	ok("Vorlage «Kamera links»: eigenes Profil, linker Stick = Kamera (%s)" % TB.steu.aktiv, TB.steu.aktiv != "Standard" and TB.kamera_auf_stick(0)
			and str(TB.prof()["pad"]["kam_hoch"]["t"]) == "achse")
	var o0: float = ex.orbit
	TB.steu.loeschen()
	if H.steuert:
		_hund({"steuern": false})
	await wait(0.3)


func _hund_vor(H, g, p_ziel: Vector3, abst := 0.45) -> void:
	"""den Hund so hinstellen, dass die Schnauze nah am Ziel ist (er schaut hin)"""
	var w := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
	var hp := p_ziel + w * abst
	g.setzen(Vector3(hp.x, 0, hp.z), atan2(w.x, w.z))
	await wait(0.4)


func _beissziele(ex, p, H) -> void:
	_hund({"steuern": true})
	await wait(0.6)
	var g = H.gang
	var zs: Array = H.ziele()
	ok("Beissziele in der Welt: %d Äste / Stöcke / Wanderstöcke" % zs.size(), zs.size() >= 7)
	var arten := {}
	for z in zs:
		arten[str(z.get_meta("beiss_was", ""))] = z
	ok("dabei Stock, Ast und Wanderstock (%s)" % str(arten.keys()), arten.has("Stock") and arten.has("Ast") and arten.has("Wanderstock"))
	for was in ["Stock", "Ast", "Wanderstock"]:
		if not arten.has(was):
			continue
		var nd: Node3D = arten[was]
		var pp: Vector3 = p.figur.pos()                      # (nahe zur Person legen: die Welt ist dort frei)
		var q: Vector3 = pp + Vector3(2.5, 0, 2.5)
		nd.global_position = Vector3(q.x, main.ground_y(q.x, q.z), q.z)
		nd.rotation = Vector3(0, 0.3, 0)
		var gp: Vector3 = nd.global_transform * (nd.get_meta("beiss_griff") as Vector3)
		await _hund_vor(H, g, gp)
		_hund({"beissen": true})
		await _bis(func(): return str(H.info()["beissen"]) != "hin", 12.0)     # 23.12.2026: bis er zupackt (vorher fest 2,6 s)
		await wait(0.6)
		var ib: Dictionary = H.info()
		var art := "tragen" if was == "Stock" else "ziehen"
		ok("%s: gepackt (%s / %s)" % [was, ib["beissen"], ib["beissen_art"]], str(ib["beissen"]) == "fest" and str(ib["beissen_art"]) == art)
		var p0 := nd.global_position
		H.test_lauf(Vector2(0.6, 0.0), 2.5, false)
		await wait(2.8)
		var gp2: Vector3 = nd.global_transform * (nd.get_meta("beiss_griff") as Vector3)
		var weg := Vector2(nd.global_position.x - p0.x, nd.global_position.z - p0.z).length()
		ok("%s: kommt mit (%.2f m), Griff an der Schnauze (%.2f m)" % [was, weg, gp2.distance_to(g.schnauze())], weg > 0.6 and gp2.distance_to(g.schnauze()) < 0.12)
		if art == "tragen":
			ok("Stock: getragen, über dem Boden (%.2f m)" % (gp2.y - main.ground_y(gp2.x, gp2.z)), gp2.y - main.ground_y(gp2.x, gp2.z) > 0.15)
		else:
			var l := float(nd.get_meta("beiss_laenge"))
			var e2: Vector3 = nd.global_transform * Vector3(l * 0.5, 0, 0)
			ok("%s: geschleift, das andere Ende am Boden (%.2f m)" % [was, e2.y - main.ground_y(e2.x, e2.z)], absf(e2.y - main.ground_y(e2.x, e2.z)) < 0.08)
		_hund({"beissen": true})
		await wait(0.4)
		ok("%s: losgelassen, liegt am Boden" % was, str(H.info()["beissen"]) == "" and absf(nd.global_position.y - main.ground_y(nd.global_position.x, nd.global_position.z)) < 0.02)
	# ---- der getragene Rucksack ----
	_ctl({"action": "explore", "figur": {"rucksack": true}})
	await wait(0.8)
	await wait(0.3)
	ok("Rucksack getragen: der Riemen hängt", bool(H.info()["riemen"]))
	var pa: Node3D = p.actor
	var hinten: Vector3 = pa.global_transform.basis * Vector3(0, 0, 1)
	var pp2: Vector3 = p.figur.pos()
	var hp: Vector3 = pp2 + Vector3(hinten.x, 0, hinten.z).normalized() * 0.5
	g.setzen(hp, atan2(-(pp2.x - hp.x), -(pp2.z - hp.z)))
	await wait(0.1)
	var z_r: Dictionary = H.greifbar()
	print("    Riemen-Ziel: ", z_r.get("was", ""), " hinten ", (pa.global_transform.basis.inverse() * (g.pos - p.figur.pos())).z)
	_hund({"beissen": true})
	await wait(1.0)
	var lehnt := 0.0
	for i in range(12):
		await wait(0.2)
		lehnt = maxf(lehnt, absf(pa.rotation.x) + absf(pa.rotation.z))
	await _bis(func(): return H._zug.length() > 0.03, 12.0)       # (23.12.2026: bei wenigen Bildern dauert der Ruck länger als 3,4 s)
	var ir: Dictionary = H.info()
	ok("Rucksack-Riemen: gepackt (%s / %s), hängt dran (%s)" % [ir["beissen"], ir["beissen_art"], g.trick], str(ir["beissen"]) == "fest" and str(ir["beissen_art"]) == "rucksack" and g.trick == "beissen_hoch")
	var zug: float = H._zug.length()
	ok("Rucksack: die Person lehnt sich (%.3f) und wird gezogen (%.2f m)" % [lehnt, zug], lehnt > 0.02 and zug > 0.03 and zug <= 0.51)
	ok("der Riemen geht zur Schnauze (%.2f m)" % H.riemen_ende().distance_to(g.schnauze()), H.riemen_ende().distance_to(g.schnauze()) < 0.05)
	_hund({"beissen": true})
	await wait(0.4)
	ok("losgelassen: die Person steht wieder gerade", absf(pa.rotation.x) < 0.001 and absf(pa.rotation.z) < 0.001)
	_ctl({"action": "explore", "figur": {"rucksack": false}})
	await wait(0.6)
	pa = p.actor                                          # (die Figur ist neu gebaut)
	# ---- der Ärmel: nur sitzend / geduckt ----
	var pp3: Vector3 = p.figur.pos()
	var rechts: Vector3 = pa.global_transform.basis * Vector3(1, 0, 0)
	var hp3: Vector3 = pp3 + Vector3(rechts.x, 0, rechts.z).normalized() * 0.45
	g.setzen(hp3, atan2(-(pp3.x - hp3.x), -(pp3.z - hp3.z)))
	await wait(0.4)
	var z0: Dictionary = H.greifbar()
	ok("Person steht: kein Ärmel (%s)" % str(z0.get("was", "")), str(z0.get("art", "")) != "aermel")
	_ctl({"action": "explore", "haltung": "geduckt"})
	await wait(1.2)
	g.setzen(hp3, atan2(-(pp3.x - hp3.x), -(pp3.z - hp3.z)))
	await wait(0.3)
	var ap: Vector3 = load("res://scripts/hund_beissziele.gd").aermel_punkt(pa, g.schnauze())
	var w3 := Vector3(ap.x - pp3.x, 0, ap.z - pp3.z).normalized()
	var hp4: Vector3 = ap + w3 * 0.42
	g.setzen(Vector3(hp4.x, 0, hp4.z), atan2(w3.x, w3.z))
	await wait(0.4)
	_hund({"beissen": true})
	await wait(2.6)
	var ia: Dictionary = H.info()
	ok("Person geduckt: Ärmel gepackt (%s / %s)" % [ia["beissen"], ia["beissen_art"]], str(ia["beissen"]) == "fest" and str(ia["beissen_art"]) == "aermel")
	_hund({"beissen": true})
	await wait(0.3)
	_ctl({"action": "explore", "haltung": "stehen"})
	await wait(1.0)
	# ---- der Rucksack am Boden (Camp) ----
	var c = p.camp
	var pp5: Vector3 = p.figur.pos() + Vector3(-2.0, 0, 1.5)
	var gesetzt: bool = c.setzen("rucksack", pp5, 0.0)
	await wait(0.3)
	var rn: Node3D = null
	for e in c.stehen:
		if str(e["id"]) == "rucksack":
			rn = e["node"]
	ok("Camp: Rucksack steht (%s), ist ein Beissziel" % gesetzt, rn != null and rn.is_in_group("hund_greifbar"))
	if rn != null:
		var gp5: Vector3 = rn.global_transform * (rn.get_meta("beiss_griff") as Vector3)
		await _hund_vor(H, g, gp5, 0.5)
		_hund({"beissen": true})
		await _bis(func(): return str(H.info()["beissen"]) != "hin", 12.0)     # 23.12.2026: bis er zupackt (vorher fest 2,6 s)
		await wait(0.6)
		ok("Rucksack am Boden: gepackt (%s)" % H.info()["beissen_art"], str(H.info()["beissen_art"]) == "rucksack_boden" and str(H.info()["beissen"]) == "fest")
		var r0 := rn.global_position
		H.test_lauf(Vector2(0.6, 0.0), 2.5, false)
		await wait(2.8)
		var rw := Vector2(rn.global_position.x - r0.x, rn.global_position.z - r0.z).length()
		ok("Rucksack geschleift (%.2f m)" % rw, rw > 0.6)
		_hund({"beissen": true})
		await wait(0.4)
		var e5 := {}
		for e in c.stehen:
			if str(e["id"]) == "rucksack":
				e5 = e
		ok("das Camp merkt sich den neuen Platz", not e5.is_empty() and Vector2(float(e5["x"]) - rn.global_position.x, float(e5["z"]) - rn.global_position.z).length() < 0.05)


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
		var halten: bool = bool(Tricks.POSEN[id].get("halten", false))
		# 23.12.2026: der Hund rechnete höchstens 0,05 s je Bild; unter 20 Bildern/s dauerte ein Trick darum länger als nach der Uhr
		# («Trick graben läuft und endet» wurde rot, graben ist mit 3,9 s der längste). Gemessen wird die Zeit des Hundes.
		var tz := 0.0
		if halten:
			await wait(minf(Tricks.dauer(id), 4.0) + 0.4)
		else:
			var ende := Time.get_ticks_msec() + 30000
			while g.trick == id and Time.get_ticks_msec() < ende:
				tz = maxf(tz, g.trick_t)
				await process_frame
		if halten:
			ok("Trick %s läuft und hält" % id, ok_start and g.trick == id)
			_hund({"lauf": [0.6, 0.0, 0.6, false]})
			await wait(0.9)
			if g.trick == id:
				g.trick_ende()
		else:
			ok("Trick %s läuft und endet" % id, ok_start and g.trick == "" and tz > Tricks.dauer(id) - 0.4 and tz < Tricks.dauer(id) + 0.4)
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
	# 24.12.2026: auch bei sehr wenigen Bildern (3 je Sekunde) kommt der Ball zur Ruhe (vorher hüpfte er endlos)
	_hund({"werfen": "ball"})
	for i in range(60):
		if str(H.spielzeug.get("zustand", "")) == "fliegt":
			H._spielzeug_tick(0.3)
	ok("Ball kommt auch bei 3 Bildern/s zur Ruhe", str(H.spielzeug.get("zustand", "")) != "fliegt")
	_hund({"befehl": "komm"})
	await wait(1.0)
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
	p.begleiter.hund_weg()
	p.begleiter._mh._nur_einfach = false
	await _belegung(ex, p, H)
	await _beissziele(ex, p, H)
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
