extends SceneTree
## Funde der Spielprüfung vom 22.12.2026, Kapitel 6 «Das versteckte Tal» – der leuchtende Punkt führt den Weg entlang:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_spielpruefung_k6_test.gd" -- --no-update --no-tour
## Der Test-Spieler geht – wie der Bot der Spielprüfung – immer GERADEAUS auf den leuchtenden Punkt zu (kit.ziel_welt()):
##   Z2  Felsrippe neben dem Ersten Fall: so kommt er oben an (stand 107 s am Wandfuss)
##   Z2  Band zum Vorhang: der Punkt führt das Band hinauf bis vor den Vorhang
##   Z2  Rinne zur Talstufe: so kommt er auf die Alpwiese (stand 79 s am Fuss)
##   Z2  Lücke im Felsband: der Punkt steht zuerst an der Kante, dann drüben
##   Z1  «Maggie holt das Brett»: ein Punkt am Spalt (es gab keinen)
##   U1  Sperr-Meldungen kommen wieder, wenn man weiter anrennt (kamen nur einmal)
## Ende: «Spielprüfung-K6-Test OK» oder «SCRIPT ERROR: Spielprüfung-K6-Test: …».

const G = preload("res://scripts/kit_k6_gelaende.gd")
const SS = preload("res://scripts/spielstand.gd")

var errs: Array = []
var m = null
var k = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func info() -> Dictionary:
	return c({"do": "info"}).get("kit", {})


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was + "  " + JSON.stringify(info().get("figur", {})))


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func szene() -> String:
	return str(info().get("szene", ""))


func bis_() -> String:
	return str(k.schritt.get("bis", ""))


func filme_weg() -> void:
	for i in range(8):
		await _warte(0.4)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func sq() -> Vector2:
	return G.schlucht_sq(k.par.tal_von(k.figur.pos()))


func zum_schritt(sz_id: String, bis: String) -> bool:
	"""the scene, then straight to its step with this goal (no films)"""
	c({"do": "szene", "value": sz_id})
	await filme_weg()
	var L: Array = k.daten.SZENEN[k.szene_i]["schritte"]
	for j in range(L.size()):
		if str(L[j].get("bis", "")) == bis:
			if k.schritt_i != j or bis_() != bis:
				k.phase = "spiel"
				k.schritt_i = j - 1
				k._naechster_schritt()
			await _warte(0.4)
			return bis_() == bis
	return false


func folge_punkt(secs: float, fertig: Callable) -> Dictionary:
	"""the bot of the Spielprüfung: always straight towards the glowing marker. {ok, t, ohne (frames without a marker)}"""
	var t := 0.0
	var ohne := 0
	while t < secs:
		if fertig.call():
			return {"ok": true, "t": t, "ohne": ohne}
		var zp = k.ziel_welt()
		if zp is Vector3 and k.phase == "spiel":
			c({"do": "eingabe", "ziel": [zp.x, zp.z], "run": false, "s": 0.3})
		elif k.phase == "spiel":
			ohne += 1
		await _warte(0.25)
		t += 0.25
	return {"ok": fertig.call(), "t": t, "ohne": ohne}


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	SS.set_setting("k6_tal_frei", false)
	c({"do": "start", "kapitel": 6, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "szene": "s15_fall1"})
	var ok: bool = await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 120.0)
	pruef(ok, "Start Kapitel 6, Szene 15")
	if not ok:
		_ende()
		return
	k = m.kit
	await filme_weg()

	# ---- Z2: the rib beside the first fall --------------------------------------------------------------------------------
	var b1 := "ort:-1211.2,553.6,2.0"
	ok = await _bis(func(): return bis_() == b1, 6.0)
	var U: Array = k.schritt.get("ueber", [])
	pruef(ok and U.size() >= 5, "Felsrippe: der Schritt hat Zwischenziele entlang des Bands (%d)" % U.size())
	var y0: float = k.figur.pos().y
	var r: Dictionary = await folge_punkt(100.0, func(): return bis_() != b1)
	pruef(bool(r["ok"]) and int(r["ohne"]) == 0, "Z2: geradeaus dem Punkt nach kommt man die Felsrippe hinauf (%.0f s, s %.1f)" % [float(r["t"]), sq().x])
	pruef(k.figur.pos().y - y0 > 12.0, "… und ist oben (%.1f m höher)" % (k.figur.pos().y - y0))

	# ---- Z2: the ledge up to the curtain -----------------------------------------------------------------------------------
	var b2 := "ort:-1241.6,619.6,1.0"
	ok = await zum_schritt("s16_vorhang", b2)
	U = k.schritt.get("ueber", [])
	pruef(ok and U.size() >= 4, "Vorhang: Zwischenziele das Band hinauf (%d)" % U.size())
	var n2 := U.size()
	r = await folge_punkt(90.0, func(): return int(k.schritt.get("_ueber_i", 0)) >= n2 or bis_() != b2)
	pruef(bool(r["ok"]) and sq().x > 121.0 and sq().y > 1.5, "Z2: dem Punkt nach das Band hinauf bis vor den Vorhang (%.0f s, s %.1f / q %.1f)" % [float(r["t"]), sq().x, sq().y])
	var zp = k.ziel_welt()
	pruef(zp is Vector3 and G.schlucht_sq(k.par.tal_von(zp)).distance_to(Vector2(125.7, -0.9)) < 0.6, "danach zeigt der Punkt das Ziel hinter dem Vorhang")

	# ---- Z2: the gully up to the meadow ------------------------------------------------------------------------------------
	var b3 := "ort:-1252.2,640.4,2.6"
	c({"do": "setzen", "tal": [-1241.6, 619.6]})
	ok = await zum_schritt("s16_vorhang", b3)
	c({"do": "setzen", "tal": [-1241.6, 619.6]})
	await _warte(0.3)
	U = k.schritt.get("ueber", [])
	pruef(ok and U.size() >= 4, "Rinne: Zwischenziele die Rinne hinauf (%d)" % U.size())
	y0 = k.figur.pos().y
	r = await folge_punkt(110.0, func(): return bis_() != b3 or szene() != "s16_vorhang")
	pruef(bool(r["ok"]) and int(r["ohne"]) == 0, "Z2: dem Punkt nach durch die Rinne auf die Talstufe (%.0f s, %.1f m höher, s %.1f / q %.1f)" % [float(r["t"]), k.figur.pos().y - y0, sq().x, sq().y])

	# ---- Z1: the board at the gap ------------------------------------------------------------------------------------------
	ok = await zum_schritt("s12_spalt", "aktion:brett")
	zp = k.ziel_welt()
	var hier: Vector2 = G.schlucht_tal(float(k.daten.GORGE["brett_hier"][0]), float(k.daten.GORGE["brett_hier"][1]))
	pruef(ok and zp is Vector3 and k.par.tal_von(zp).distance_to(hier) < 0.5, "Z1: «Maggie holt das Brett» hat einen leuchtenden Punkt am Spalt")

	# ---- Z2 + U1: the gap of the band ---------------------------------------------------------------------------------------
	var b4 := "ort:-1078.0,400.0,2.4"
	ok = await zum_schritt("s09_gemsband", b4)
	var B: Dictionary = k.daten.BRUCH
	U = k.schritt.get("ueber", [])
	zp = k.ziel_welt()
	var kante: Vector2 = (B["c"] as Vector2) - (B["richtung"] as Vector2) * (float(B["halb"]) + 0.9)
	pruef(ok and U.size() == 2 and zp is Vector3 and k.par.tal_von(zp).distance_to(kante) < 0.3, "Lücke: der Punkt steht zuerst an der Kante vor der Lücke")
	r = await folge_punkt(40.0, func(): return int(k.schritt.get("_ueber_i", 0)) >= 1)
	zp = k.ziel_welt()
	pruef(bool(r["ok"]) and zp is Vector3 and (k.par.tal_von(zp) - (B["c"] as Vector2)).dot(B["richtung"]) > 0.5, "Z2: an der Kante zeigt der Punkt hinüber (Sprung)")
	# keep pushing into the gap: the message comes again
	var txt := "Eine Lücke! Nur mit einem Sprung (Leertaste)."
	var drueben: Vector2 = (B["c"] as Vector2) + (B["richtung"] as Vector2) * 1.6
	var dw: Vector3 = k.par.W(k.par.G(drueben.x, drueben.y))
	c({"do": "eingabe", "ziel": [dw.x, dw.z], "run": false, "s": 3.0})
	ok = await _bis(func(): return k.k3._riss_meldung.has(txt), 6.0)
	var t1: float = float(k.k3._riss_meldung.get(txt, -1.0))
	pruef(ok and (k.par.tal_von(k.figur.pos()) - (B["c"] as Vector2)).dot(B["richtung"]) < 0.0, "zu Fuss nicht über die Lücke, Blinki sagt warum")
	c({"do": "eingabe", "ziel": [dw.x, dw.z], "run": false, "s": 10.0})
	ok = await _bis(func(): return float(k.k3._riss_meldung.get(txt, -1.0)) > t1 + 5.0, 10.0)
	pruef(ok, "U1: wer weiter anrennt, hört die Sperr-Meldung nach ein paar Sekunden wieder")
	_ende()


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("Spielprüfung-K6-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Spielprüfung-K6-Test: " + str(e))
		print("SCRIPT ERROR: Spielprüfung-K6-Test: %d Fehler" % errs.size())
		quit(1)
# Vorlauf Sim 3.134.0: ausdruecklich mitlaufen lassen (nur auf vor-sim-3134)
