extends SceneTree
## Test «Expedition» (Nr. expedition-1, 30.12.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/expedition_test.gd" -- --no-update --no-tour
## Prüft (scripts/expedition*.gd):
##   1. Daten: drei Aufträge offen, jeder geschaffte öffnet genau einen neuen; der Weg fahrbar (Steigung), Start und Ziel stimmen.
##   2. Ladung: hält auf der Ebene und am leichten Hang, rutscht am steilen, kippt beim Umfallen, harte Stösse kosten.
##   3. Tafel in der Halle, «Losfahren», Seilbahn (nie im Boden), Ausstieg im Tal, der Roboter steht aufrecht.
##   4. Fahrt mit dem Quad nach dem Kompass bis zum Ziel, gute Stellen; Umkippen führt an die letzte gute Stelle.
##   5. Suchen, Retten, Steg: die Aufträge 3 bis 5 an ihren Enden. Geschafft: gespeichert, Auftrag 2 offen; danach ist alles weg und das freie Fahren wie vorher.
## Ende: «Expedition-Test OK» oder «SCRIPT ERROR: Expedition-Test: …» (Exit-Code 0 / 1). MODELL=robi davor: anderes Modell.

const Bt = preload("res://scripts/bergtal.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const LAST = preload("res://scripts/expedition_last.gd")
const EX = preload("res://scripts/expedition.gd")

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
	var t0 := Time.get_ticks_msec()
	while not bool(f.call()):
		if Time.get_ticks_msec() - t0 > int(max_s * 1000.0):
			return false
		await process_frame
	return true


func _ende() -> void:
	if errs.is_empty():
		print("Expedition-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Expedition-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _daten() -> void:
	Bt.generate()
	ok("sechs Aufträge, drei von Anfang an offen", A.LISTE.size() == 6 and A.LISTE.filter(func(a): return A.offen(a["id"], [])).size() == 3)
	for a in A.LISTE:
		var neu: Array = A.LISTE.filter(func(b): return A.offen(b["id"], [a["id"]]) and not A.offen(b["id"], []))
		ok("Auftrag %d öffnet %s" % [a["nr"], a["oeffnet"] if a["oeffnet"] != "" else "nichts"], neu.map(func(b): return b["id"]) == ([a["oeffnet"]] if a["oeffnet"] != "" else []))
	for id in A.WEGE:
		var w: Array = A.WEGE[id]
		var steil := 0.0
		var s := maxf(0.0, A.laenge(w) - EX.ANLAUF)
		var grenze := {"brot": 0.4, "holz": 0.45, "nebel": 0.3, "rettung": 0.65, "zahn": 0.4, "gletscher": 0.65}
		while s < A.laenge(w) - 4.0:
			var p := A.punkt(w, s)
			var q := A.punkt(w, s + 4.0)
			steil = maxf(steil, absf(Bt.H(q.x, q.y) - Bt.H(p.x, p.y)) / 4.0)
			s += 2.0
		ok("Weg %s: %.0f m, steilste Stelle %.0f %%" % [id, A.laenge(w), steil * 100.0], steil < float(grenze[id]) and A.laenge(w) > (350.0 if id != "rettung" else 85.0))
		ok("Weg %s endet am Ziel" % id, (w[-1] as Vector2).distance_to(A.auftrag(id)["ziel"]) < (12.0 if id == "zahn" else 3.0))
	ok("alle sechs gebaut, jeder mit Lohn", A.LISTE.all(func(a): return A.gebaut(a["id"]) and (a["lohn"] in A.TEILE or A.FARBEN.has(a["lohn"]))))


func _last_lauf(grad: float, s: float, stoss := 0.0) -> Object:
	var l = LAST.new()
	root.add_child(l)
	l.bauen("brot")
	var b := Basis(Vector3.RIGHT, deg_to_rad(grad))
	for i in range(int(s * 120.0)):
		l.schritt(b, Vector3(stoss if i % 60 < 30 else 0.0, 0, 0), 1.0 / 120.0)
	return l


func _ladung() -> void:
	for f in [[0.0, 4.0, 0.0, "fest"], [15.0, 6.0, 0.0, "fest"], [33.0, 0.3, 0.0, "rutscht"], [80.0, 2.0, 0.0, "gekippt"]]:
		var l = _last_lauf(f[0], f[1], f[2])
		ok("Ladung bei %.0f°: %s (%s, %.2f m)" % [f[0], f[3], l.zustand, l.v.length()], l.zustand == f[3] or (f[3] == "gekippt" and l.verloren()))
		ok("Ladung bei %.0f°: ohne Stoss bleibt sie heil" % f[0], l.heil == 1.0)
		l.free()
	var h = _last_lauf(0.0, 2.0, 5.0)
	ok("harte Stösse kosten (%.2f)" % h.heil, h.heil < 0.98)
	h.fester()
	h.neu()
	for i in range(36):
		h.schritt(Basis(Vector3.RIGHT, deg_to_rad(33.0)), Vector3.ZERO, 1.0 / 120.0)
	ok("nach einem Verlust hält sie besser", h.zustand == "fest" and h.halt > 1.3)
	h.free()


func _fahren(ex, hl, max_s: float, bis: Callable) -> bool:
	"""lenkt wie ein Spieler nach dem Pfeil, max_s Sekunden Physik"""
	var r = hl.robo
	for i in range(int(max_s * 120.0)):
		await physics_frame
		if ex.aktiv == "" or bool(bis.call()):
			hl.test_eingabe = Vector2.ZERO
			return true
		if i % 6 == 0:
			var d: Vector3 = ex.ziel_welt - r.model.com()
			var f: Vector3 = r.richtung()
			var w := wrapf(atan2(d.x, -d.z) - atan2(f.x, -f.z), -PI, PI)
			var gas := 1.0 if absf(w) < 0.6 else 0.45
			var p: Vector3 = r.tal_pos()
			if ex.phase != "suchen" and Vector2(p.x, p.z).distance_to(ex._ziel) < (1.6 if ex._ziel_h < INF else 4.5) and (ex._ziel_h == INF or p.y > ex._ziel_h - 0.6):
				gas = 0.0
			hl.test_eingabe = Vector2(gas, clampf(w * 1.6, -1.0, 1.0) if gas > 0.0 else 0.0)
		if i % 2400 == 0:
			print("    %4.0f s: %s Tempo %.2f" % [i / 120.0, ex.info(), r.speed])
	hl.test_eingabe = Vector2.ZERO
	return false


func _hin(ex, s: float) -> void:
	ex._gut = {"s": s, "xf": ex._stelle(s), "heil": 1.0}
	ex._hinstellen()


func _suchen(ex, hl) -> void:
	"""6. Nebel: im Suchgebiet geht der Pfeil aus und das Wärmebild an; wer nah ist, wird gefunden. Schlucht: alle kommen mit"""
	ok("Auftrag 3 beginnt", ex.starten("nebel") and ex.suche != null and ex.suche.leute.size() == 1)
	_hin(ex, 215.0)
	await _fahren(ex, hl, 25.0, func(): return ex.phase == "suchen")
	ok("Suchgebiet: Wärmebild an, noch kein Hinweis", ex.phase == "suchen" and ex.suche.bild_an and ex.suche.hinweis_ort() == null)
	ok("Nebel zieht auf", await _bis(func(): return main.env.fog_density > 0.02, 12.0))
	ex.suche.zeit = 999.0
	ok("nach langer Suche hilft der Pfeil", ex.suche.hinweis_ort() != null)
	var o: Vector2 = ex.suche.leute[0]["ort"]
	ok("die Wanderin ist erreichbar", ex.suche.platz_ok(A.punkt(ex._weg, A.naechster(ex._weg, o).x), o) and A.naechster(ex._weg, o).y > 5.0)
	hl.robo.versetzen(Transform3D(Basis.IDENTITY, hl.bt.WG(o.x + 2.5, o.y)))
	ok("gefunden: geschafft, Auftrag 4 offen", await _bis(func(): return ex.aktiv == "", 6.0) and A.offen("rettung", ex.fertig) and ex.suche == null)
	ok("Auftrag 4 beginnt mit zwei Leuten", ex.starten("rettung") and ex.suche.leute.size() == 2)
	_hin(ex, 38.0)
	await _fahren(ex, hl, 20.0, func(): return ex.phase == "suchen")
	for l in ex.suche.leute:
		hl.robo.versetzen(Transform3D(Basis.IDENTITY, hl.bt.WG(l["ort"].x, l["ort"].y)))
		await _bis(func(): return bool(l["da"]), 5.0)
	ok("beide gefunden, es geht zurück", ex.phase == "geleiten")
	_hin(ex, A.laenge(ex._weg) - 25.0)
	var da := await _fahren(ex, hl, 60.0, func(): return false)
	ok("zurück bei der Seilbahn", da and "rettung" in ex.fertig)
	ok("neue Farbe am Roboter", ex.farbe == "gelb")


func _steg(ex, hl) -> void:
	"""7. Gumpizahn: der Steg trägt, oben ist das Ziel, wer herunterfällt, steht wieder darauf; danach Tempo wie vorher"""
	var tempo: float = hl.robo.tempo_draussen
	ok("Auftrag 5 beginnt", ex.starten("zahn") and ex.steg != null)
	_hin(ex, A.laenge(ex._weg) - 14.0)
	for i in range(120):
		await physics_frame
	ok("steht auf dem Steg (%.0f m über dem Boden)" % (hl.robo.tal_pos().y - Bt.H(hl.robo.tal_pos().x, hl.robo.tal_pos().z)), hl.robo.tal_pos().y - Bt.H(hl.robo.tal_pos().x, hl.robo.tal_pos().z) > 15.0 and ex.aufrecht() > 0.8)
	var da := await _fahren(ex, hl, 70.0, func(): return false)
	ok("oben auf dem Gumpizahn", da and "zahn" in ex.fertig and A.offen("gletscher", ex.fertig))
	ex.beenden()
	ok("Tempo wie vorher", hl.robo.tempo_draussen == tempo)


func _run() -> void:
	_daten()
	_ladung()
	main.eco_idle = false
	main.bt_season = "sommer"
	main.set_scene("bergtal")
	ok("Bergtal geladen", await _bis(func(): return main.scene == "bergtal" and main.scenes.data.get("bergtal", null) != null, 90.0))
	await wait(1.5)
	main.explore.frei_erkunden()
	await wait(0.5)
	var b = main.scenes.data["bergtal"]
	var hl = main.explore.get_node("hoehle_labor")
	var ex = hl.get_node_or_null("expedition")
	if ex == null:                                       # noch nicht eingebaut: der Test hängt sie selbst an
		ex = EX.new()
		ex.name = "expedition"
		hl.add_child(ex)
	var vor: Vector2 = hl.tal_xz(-6.0, 0.0)
	main.explore.person.place(b.W(Vector3(vor.x, Bt.H(vor.x, vor.y), vor.y)))
	ok("Höhle gebaut", await _bis(func(): return bool(hl.info()["gebaut"]), 10.0))
	hl.hin()
	ok("Auswahl in der Halle", await _bis(func(): return str(hl.modus) == "wahl", 10.0))
	ex.laden()
	ex.fertig = []
	var modell := OS.get_environment("MODELL") if OS.get_environment("MODELL") != "" else "q4"
	hl.waehlen(modell)
	await wait(0.3)
	# 3.
	ok("Knopf «Auftragstafel»", ex.anzeige.knopf.visible)
	ex.anzeige.tafel_zeigen("holz")
	ok("Auftrag 2 noch zu", ex.anzeige.tafel.find_child("losfahren", true, false).disabled and not ex.starten("holz"))
	ex.anzeige.tafel_zeigen("brot")
	await wait(0.2)
	ok("Tafel: sechs Punkte, × und Losfahren", ex.anzeige.tafel.find_child("karte", true, false).get_child_count() == 6 and ex.anzeige.tafel.find_child("schliessen", true, false) != null)
	ex.anzeige.tafel.find_child("losfahren", true, false).pressed.emit()
	ok("mit der Seilbahn unterwegs", ex.aktiv == "brot" and ex.auf_seilbahn())
	ok("Seil immer über dem Boden (%.1f m)" % ex.bahn.frei_min(), ex.bahn.frei_min() > 5.0)
	await wait(1.0)
	ok("Roboter auf der Plattform", hl.robo.model.com().distance_to(ex.bahn.stand().origin) < 3.0)
	ok("unten angekommen", await _bis(func(): return not ex.auf_seilbahn(), 40.0))
	ok("Physik an, freies Fahren", hl.robo.aktiv and str(hl.modus) == "fahren")
	for i in range(240):
		await physics_frame
	print("  am Ausstieg: ", ex.info(), " ", hl.robo.info())
	ok("steht aufrecht, Ladung fest", ex.aufrecht() > 0.85 and ex.last != null and not ex.last.verloren() and ex.fehler == 0)
	ok("rund 400 m bis zum Ziel (%.0f)" % ex.rest, absf(ex.rest - 400.0) < 40.0)
	# 4. ein Stück ab Start, dann die letzten Meter (die ganzen Wege: Umgebung VOLL=1, dauert je Auftrag rund 5 Min.)
	var s0: float = ex._s
	var voll := OS.get_environment("VOLL") == "1"
	ok("fährt nach dem Pfeil, Ladung bleibt", await _fahren(ex, hl, 40.0, func(): return ex._s > s0 + 25.0) and ex._s > s0 + 25.0 and ex.fehler == 0)
	if not voll:
		_hin(ex, A.laenge(ex._weg) - 30.0)
	var g: float = ex._gut["s"]
	var fv: int = ex.fehler
	for i in range(180):
		await physics_frame
	ex.last.zustand = "gekippt"
	await physics_frame
	await physics_frame
	ok("gekippt: zurück an die letzte gute Stelle, Ladung fest", ex.fehler == fv + 1 and absf(ex._s - g) < 3.0 and ex.last.zustand == "fest")
	var da := await _fahren(ex, hl, 400.0 if voll else 60.0, func(): return false)
	print("  Ende: ", ex.info())
	ok("Ziel erreicht", da and ex.aktiv == "" and "brot" in ex.fertig)
	# 5.
	ok("Auftrag 2 ist offen", A.offen("holz", ex.fertig))
	ok("Ladung, Seilbahn und Leiste weg", ex.last == null and ex.bahn == null and ex.anzeige.leiste == null)
	ex._datei = ""
	ex.laden()
	ok("gespeichert", "brot" in ex.fertig)
	ok("fährt frei weiter", hl.robo.aktiv and str(hl.modus) == "fahren")
	await _suchen(ex, hl)
	await _steg(ex, hl)
	hl.zurueck()
	await wait(0.3)
	ok("zurück bei der Figur", str(hl.modus) == "" and not hl.robo.aktiv)
	_ende()
