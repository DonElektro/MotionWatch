extends SceneTree
## Fortschritt der 8 Kapitel von «Die Karte des Grossvaters» (kit_stand.gd, Spielprüfung 22.12.2026, Fund P1):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_stand_test.gd" -- --no-update --no-tour
## Geprüft, je Kapitel 1–8: mitten im Kapitel abbrechen → die Geschichten-Karte zeigt «Kapitel N» und mehr als vorher,
## «Weiterspielen» setzt im selben Kapitel und Abschnitt fort (Gemerktes ist wieder da, die Figur steht am Abschnitts-Start),
## das Ende des Kapitels zählt (fertig, Abzeichen behalten, weiter mit dem nächsten). Dazu: alte / kaputte Spielstände gehen
## nicht kaputt (Umzug), andere Spielstand-Plätze bleiben getrennt, der alte Ablauf bleibt erreichbar, das Abzeichen «Beide
## Geschichten geschafft» ist mit den Kapiteln 1–6 erreichbar, wer Kapitel 6 vor 3.127.0 fertig hatte, spielt mit 7 weiter, Kapitelwähler mit «Weiterspielen».
## Lokal nur ein Teil der Kapitel: TEST_STAND_KAPITEL=1,6. Ende: «Stand-Test OK» oder «SCRIPT ERROR: Stand-Test: …».

const SS = preload("res://scripts/spielstand.gd")
const KS = preload("res://scripts/kit_stand.gd")
const KA = preload("res://scripts/kit_abenteuer.gd")
const Faden = preload("res://scripts/geschichten_faden.gd")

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
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func _laeuft() -> bool:
	return await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 120.0)


func _stop() -> void:
	c({"do": "stop"})
	await _bis(func(): return not k.running, 5.0)
	await _warte(1.5)


func karte() -> Dictionary:
	"""the card «Die Karte des Grossvaters» as the menu «Spielen» shows it"""
	return m.spielbereich.regal.progress("grossvater")


func mitte(n: int) -> String:
	"""a scene in the middle of chapter n that has a start point of its own"""
	var S: Array = load("res://scripts/kit_k%d_daten.gd" % n).SZENEN
	var i := int(S.size() / 2)
	while i > 1 and not (S[i].get("start") is Array and (S[i]["start"] as Array).size() >= 2):
		i -= 1
	return str(S[i]["id"])


func _lauf() -> void:
	# ---- without the world: the store itself ---------------------------------------------------------------------------------
	pruef(KS.KAPITEL == KA.KAPITEL_FERTIG, "kit_stand.gd kennt dieselben Kapitel wie kit_abenteuer.gd")
	pruef(not KS.begonnen() and KS.weiter_optionen().is_empty() and int(KS.fortschritt()["pct"]) == 0 and not bool(KS.fortschritt()["started"]),
			"alter Spielstand ohne «k_stand»: nichts begonnen, nichts kaputt")
	for kaputt in ["kaputt", 7, [1, "x"], [{"fertig": "nein", "lauf": {"kapitel": 99}}, null, {"lauf": []}]]:
		SS.set_setting("k_stand", kaputt)
		pruef(not KS.begonnen() and KS.stand()["fertig"] == [] and KS.weiter_optionen().is_empty(), "kaputter Eintrag %s: gilt als leer" % str(kaputt))
	SS.set_setting("k_stand", [{"fertig": [2.0, 1.0, 1.0, 9.0], "abzeichen": {"1": ["stoeberer"]}, "lauf": {"kapitel": 3.0, "szene": "s04_floss", "funde": ["stamm1"]}}])
	var d: Dictionary = KS.stand()
	pruef(d["fertig"] == [1, 2] and int(d["lauf"]["kapitel"]) == 3 and d["lauf"]["funde"] == ["stamm1"] and d["lauf"]["erledigt"] == [],
			"Eintrag aus der Datei (Kommazahlen, doppelt, fremdes Kapitel) wird sauber gelesen")
	var f: Dictionary = KS.fortschritt()
	pruef(int(f["pct"]) > 25 and int(f["pct"]) < 50 and bool(f["started"]) and not bool(f["done"]) and str(f["where"]).contains("3"),
			"Fortschritt: 2 von 8 fertig + ein Stück von Kapitel 3 = %d %%, «%s»" % [int(f["pct"]), str(f["where"])])
	pruef(KS.weiter_optionen() == {"kapitel": 3, "szene": "s04_floss", "weiter": true}, "«Weiterspielen» = Kapitel 3, Abschnitt s04_floss")
	pruef(not KS.begonnen(2) and not KS.begonnen(3), "die anderen Spielstand-Plätze bleiben leer")
	KS.loeschen()
	pruef(not KS.begonnen(), "leeren")

	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	SS.set_setting("k_held", {"rolle": "enkelin", "name": "Test"})
	SS.set_setting("k6_tal_frei", false)
	k = KA.ensure(m)
	pruef(m.abenteuer.neu_modus_an(), "neuer Modus ab Werk an")
	var k0: Dictionary = karte()
	pruef(not bool(k0["started"]) and int(k0["pct"]) == 0, "Karte vor dem ersten Spiel: nicht begonnen")
	pruef(not Faden.karte_begonnen(m) and not Faden.karte_fertig(m), "roter Faden: Karte nicht begonnen")

	var kapitel: Array = KA.KAPITEL_FERTIG.duplicate()
	if OS.get_environment("TEST_STAND_KAPITEL") != "":
		kapitel = Array(OS.get_environment("TEST_STAND_KAPITEL").split(",")).map(func(x): return int(x))
	var pct_alt := 0
	for n in kapitel:
		var sz := mitte(n)
		# 1 play into the middle of the chapter, note something, stop
		c({"do": "start", "kapitel": n, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "szene": sz})
		var ok: bool = await _laeuft()
		k = m.kit
		pruef(ok and k.kapitel == n, "Kapitel %d: Start im Abschnitt %s" % [n, sz])
		if not ok:
			continue
		k.merke("probe_merker")
		k.abzeichen["probe_abzeichen"] = true
		c({"do": "szene", "value": sz})                         # (the scene starts: this is what gets saved)
		await _warte(0.5)
		var l: Dictionary = KS.stand()["lauf"]
		pruef(int(l.get("kapitel", 0)) == n and str(l.get("szene", "")) == sz and "probe_merker" in l.get("merker", []),
				"Kapitel %d: gespeichert beim Start des Abschnitts (%s)" % [n, str(l.get("szene", ""))])
		await _stop()
		# 2 the card shows the real state
		var kk: Dictionary = karte()
		pruef(bool(kk["started"]) and not bool(kk["done"]) and str(kk["where"]).contains(str(n)) and int(kk["pct"]) > pct_alt,
				"Kapitel %d: nach dem Abbruch zeigt die Karte «%s», %d %% (vorher %d %%)" % [n, str(kk["where"]), int(kk["pct"]), pct_alt])
		pct_alt = int(kk["pct"])
		pruef(Faden.karte_begonnen(m), "roter Faden: Karte begonnen")
		# 3 «Weiterspielen» on the card: the same chapter, the same scene, what was noted is back
		var r: Dictionary = m.spielbereich.regal.weiter("grossvater")
		ok = await _laeuft()
		k = m.kit
		pruef(ok and bool(r.get("ok", false)) and int(r.get("kapitel", 0)) == n and k.running and k.kapitel == n,
				"Kapitel %d: «Weiterspielen» startet Kapitel %d (nicht den alten Ablauf)" % [n, n])
		if not ok:
			continue
		pruef(str(info().get("szene", "")) == sz, "Kapitel %d: … im Abschnitt %s (%s)" % [n, sz, str(info().get("szene", ""))])
		pruef(k.merker.has("probe_merker") and k.abzeichen.has("probe_abzeichen"), "Kapitel %d: Gemerktes und Abzeichen sind wieder da" % n)
		pruef(m.abenteuer == null or not bool(m.abenteuer.shown), "der alte Ablauf ist nicht offen")
		var S: Array = k.daten.SZENEN
		var st: Array = S[k.szene_i]["start"]
		var wo: Vector3 = k.par.welt(float(st[0]), float(st[1]))
		if k.phase == "spiel":
			pruef(Vector2(wo.x - k.figur.pos().x, wo.z - k.figur.pos().z).length() < 8.5 and k.figur.zustand in ["boden", "haengen", "steuern"],
					"Kapitel %d: die Figur steht am Start des Abschnitts (%s)" % [n, k.figur.zustand])
		# 4 the end of the chapter counts
		c({"do": "eintrag", "e": {"k": "ende", "text": "Ende"}})
		await _warte(0.5)
		d = KS.stand()
		var nx: int = KA.naechstes_kapitel(n)
		pruef(n in d["fertig"] and "probe_abzeichen" in d["abzeichen"].get(str(n), []), "Kapitel %d: am Ende als fertig gemerkt, Abzeichen behalten" % n)
		pruef((nx > 0 and int(d["lauf"].get("kapitel", 0)) == nx and str(d["lauf"]["szene"]) == "") or (nx < 0 and (d["lauf"] as Dictionary).is_empty()),
				"Kapitel %d: «Weiterspielen» zeigt danach auf %s" % [n, ("Kapitel %d" % nx) if nx > 0 else "nichts mehr (alles gespielt)"])
		await _stop()

	# ---- the chooser and the old flow ----------------------------------------------------------------------------------------
	KS.loeschen()
	SS.set_setting("k_stand", [{"fertig": [1], "lauf": {"kapitel": 2, "szene": "s04_wasserfall"}}])
	c({"do": "grossvater"})
	var okw: bool = await _bis(func(): return k.waehler_offen(), 5.0)
	var kn: Array = c({"do": "waehler"}).get("knoepfe", [])
	pruef(okw and kn.size() > 0 and str(kn[0]) == "weiter" and "ganz" in kn and "kapitel7" in kn, "Kapitelwähler: zuoberst «Weiterspielen», alle Kapitel bleiben (%s)" % str(kn))
	if okw:
		var b1 = k._wahl_layer.find_child("kapitel1", true, false)
		var b2 = k._wahl_layer.find_child("kapitel2", true, false)
		pruef(b1 is Button and (b1 as Button).text.begins_with("✓") and b2 is Button and not (b2 as Button).text.begins_with("✓"), "Kapitelwähler: Haken beim fertigen Kapitel 1")
		c({"do": "waehler", "wahl": "zu"})
	await _warte(0.3)
	m.abenteuer.P["chapter"] = 2                               # the old flow has progress too: it stays reachable
	pruef(bool(m.abenteuer.fortschritt()["started"]), "alter Ablauf: begonnen (Kapitel 2)")
	pruef(str(karte()["where"]).contains("2") and int(karte()["pct"]) >= 14, "Karte zeigt den Stand der Kapitel (%s, %d %%)" % [str(karte()["where"]), int(karte()["pct"])])
	var liste: Array = m.spielbereich.regal.stories()
	var gv := {}
	for s0 in liste:
		if str(s0["id"]) == "grossvater":
			gv = s0
	var crd: Control = m.spielbereich.regal.card(gv, 330.0) if not gv.is_empty() else null
	pruef(crd != null and crd.find_child("weiter", true, false) is Button and not (crd.find_child("weiter", true, false) as Button).disabled,
			"Karte: Knopf «Weiterspielen» aktiv")
	pruef(crd != null and crd.find_child("weiter_alt", true, false) is Button, "Karte: der alte Ablauf hat einen eigenen Knopf (nichts entfernt)")
	if crd != null:
		crd.free()
	KS.loeschen()
	pruef(bool(karte()["started"]) and str(karte()["where"]).contains("2"), "ohne Stand der 6 Kapitel zeigt die Karte wie bisher den alten Ablauf")
	m.abenteuer.P["chapter"] = 1

	# ---- the badge «Beide Geschichten geschafft» -------------------------------------------------------------------------------
	SS.set_setting("k_stand", [{"fertig": [1, 2, 3, 4, 5]}])
	pruef(not Faden.karte_fertig(m), "5 von 6 Kapiteln: Karte noch nicht geschafft")
	SS.set_setting("k_stand", [{"fertig": [1, 2, 3, 4, 5, 6]}])
	pruef(Faden.karte_fertig(m) and not bool(karte()["done"]) and int(karte()["pct"]) == 75, "Kapitel 1–6: das Abzeichen bleibt, Karte %d %%" % int(karte()["pct"]))
	pruef(KS.weiter_optionen() == {"kapitel": 7, "szene": "", "weiter": true} and str(karte()["where"]).contains("7"), "alter Spielstand mit Kapitel 6 fertig: «Weiterspielen» = Kapitel 7")
	Faden._merken("maggie_fertig")
	var abz: Array = Faden.abzeichen(m)
	pruef(abz.size() == 1 and int(abz[0]["n"]) == 1, "Abzeichen «Beide Geschichten geschafft» mit den 6 Kapiteln + Maggie erreichbar")
	SS.set_setting("k_stand", [{"fertig": [1, 2, 3, 4, 5, 6, 7]}])
	pruef(Faden.karte_fertig(m) and not bool(karte()["done"]) and KS.weiter_optionen() == {"kapitel": 8, "szene": "", "weiter": true}, "alter Spielstand mit Kapitel 7 fertig: «Weiterspielen» = Kapitel 8")
	SS.set_setting("k_stand", [{"fertig": [1, 2, 3, 4, 5, 6, 7, 8]}])
	pruef(bool(karte()["done"]) and int(karte()["pct"]) == 100 and KS.weiter_optionen().is_empty(), "alle 8 Kapitel: 100 %, nichts mehr weiterzuspielen")
	_ende()


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("Stand-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Stand-Test: " + str(e))
		print("SCRIPT ERROR: Stand-Test: %d Fehler" % errs.size())
		quit(1)
