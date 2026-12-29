extends SceneTree
## Fundbuch und freiwillige Funde («Die Karte des Grossvaters», Besitzer 24.12.2026), mit der echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_fundbuch_test.gd" -- --no-update --no-tour
## 1  Spielstand: alte und kaputte Einträge laden, ein Fund ist sofort gemerkt und geht nie verloren
## 2  Freiwillig: kein Schritt, kein Abzeichen und kein Hinweis nennt die neuen Funde der Kapitel 3 bis 5
## 3  Weg: zu jedem neuen Fund geht die echte Figur vom Weg aus zu Fuss (höchstens 5 m daneben), hebt ihn mit der Aktion auf und geht
##    zum Weg zurück – ohne Sturz, ohne nasse Füsse, der Schritt der Geschichte bleibt derselbe
## 4  Fundbuch im Pausenmenü: Gefundenes mit Text, der Rest ohne Namen, «×» / Esc / B am Controller zurück ins Menü, nur ein Fenster, Pfeile blättern,
##    passt ins Bild (Handy hoch und quer, iPad, PC), jeder Eintrag ganz sichtbar
## Ende: «Fundbuch-Test OK» oder «SCRIPT ERROR: Fundbuch-Test: …».

const SS = preload("res://scripts/spielstand.gd")
const KS = preload("res://scripts/kit_stand.gd")
# chapter -> [find, scene, on the way (start), … the way to it, back on the way]
const NEU := {
	3: [["tasse", "s01_zelt", [7.4, -289.0], [8.6, -284.5]], ["nest", "s04_floss", [6.5, 1.0], [9.0, 3.4]], ["koeder", "s04_floss", [4.0, 1.0], [3.0, 2.0]]],
	4: [["felshaken", "s03_peilung", [16.0, 0.3], [19.0, 0.3]], ["feldflasche", "s07_rucksack", [42.4, 0.0], [47.0, 0.6]],
		["gamasche", "s08_biwak", [49.6, 0.6], [50.0, 1.0]]],
	5: [["zuendhoelzer", "s07_gipfel", [82.0, 0.0], [88.0, 0.0]], ["bergstock", "s07_gipfel", [115.0, 0.0], [124.0, 0.3]],
		["fuenfliber", "s10_kluft", [135.0, -1.5], [141.0, -7.0]]]}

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


func _pad_b() -> void:
	"""B on a controller in the browser (padmap.gd WEB): not pressed, pressed, not pressed"""
	var ex = m.explore
	for an in [0.0, 1.0, 0.0]:
		for i in range(5):
			ex.rp_t = m.now()
			ex.rp_ax = [0.0, 0.0, 0.0, 0.0]
			ex.rp_bt = []
			for j in range(17):
				ex.rp_bt.append(an if j == int(m.padmap.WB["b"]) else 0.0)
			await process_frame
	await _warte(0.2)


func filme_weg() -> void:
	for i in range(8):
		await _warte(0.4)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func geh(p: Array, r := 0.5) -> bool:
	var w: Vector3 = k.par.welt(float(p[0]), float(p[1]))
	var t := 0.0
	while t < 30.0:
		var fp: Vector3 = k.figur.pos()
		if Vector2(fp.x, fp.z).distance_to(Vector2(w.x, w.z)) < r:
			return true
		c({"do": "eingabe", "ziel": [w.x, w.z], "run": false, "s": 0.3})
		await _warte(0.2)
		t += 0.2
	print("     geh: hängt bei ", k.par.sq_von(k.figur.pos()), " auf dem Weg zu ", p)
	return false


func _lauf() -> void:
	# ---- 1 the store ----------------------------------------------------------------------------------------------------------
	pruef(KS.alle_funde() == {}, "ohne Spielstand: nichts gefunden")
	SS.set_setting("k_stand", [{"fertig": [1.0], "funde": {"1": ["dose"]}, "lauf": {"kapitel": 3.0, "szene": "s04_floss", "funde": ["stamm1"]}}])
	pruef(KS.alle_funde() == {"1": ["dose"], "3": ["stamm1"]}, "alter Spielstand: fertige Kapitel und der laufende Abschnitt zählen")
	SS.set_setting("k_stand", [{"fertig": [1], "lauf": {"kapitel": 2, "szene": ""}}])
	pruef(KS.alle_funde() == {}, "alter Spielstand ganz ohne Funde lädt")
	SS.set_setting("k_stand", [{"funde": "kaputt"}, 3])
	pruef(KS.alle_funde() == {}, "kaputter Eintrag gilt als leer")
	SS.set_setting("k_stand", [{"fertig": [1], "funde": {"1": ["dose"]}}])

	# ---- 2 optional -------------------------------------------------------------------------------------------------------------
	for n in NEU:
		var D = load("res://scripts/kit_k%d_daten.gd" % n)
		var rest := JSON.stringify(D.SZENEN) + JSON.stringify(D.ABZEICHEN) + JSON.stringify(D.FUNDE_ALLE)
		for f in NEU[n]:
			pruef(D.FUNDE.has(f[0]) and not rest.contains(str(f[0])), "Kapitel %d «%s»: hat einen Text, nichts in der Geschichte wartet darauf" % [n, f[0]])

	# ---- 3 the way to each ----------------------------------------------------------------------------------------------------------
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	for n in NEU:
		c({"do": "start", "kapitel": n, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
		var ok: bool = await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["film", "spiel"], 120.0)
		pruef(ok, "Start Kapitel %d" % n)
		if not ok:
			continue
		k = m.kit
		var sz := ""
		for f in NEU[n]:
			var id := str(f[0])
			if sz != str(f[1]):
				sz = str(f[1])
				c({"do": "szene", "value": sz})
				await filme_weg()
			c({"do": "setzen", "s": float(f[2][0]), "q": float(f[2][1])})
			await _warte(0.6)
			var ak: Dictionary = k.par.aktion(id + "_nehmen")
			var a: Vector2 = k.par.sq(ak["p"])
			var d := Geometry2D.get_closest_point_to_segment(a, Vector2(f[2][0], f[2][1]), Vector2(f[3][0], f[3][1])).distance_to(a)
			var st0: String = JSON.stringify(k.schritt)
			var nass0 := int(k.figur.nass)
			var y0: float = k.par.dinge[id]["node"].global_position.y - k.par.welt(a.x, a.y).y
			pruef(y0 > 0.04 and y0 < 0.32 and d > 1.4 and d <= 5.5, "Kapitel %d «%s»: liegt am Boden (%.2f m), %.1f m neben dem Weg" % [n, id, y0, d])
			ok = await geh([a.x, a.y], 0.9)
			pruef(ok, "Kapitel %d «%s»: zu Fuss vom Weg aus erreicht" % [n, id])
			pruef(k.figur.prompt() == "Aufheben" and str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == id + "_nehmen", "Kapitel %d «%s»: die Aktion heisst «Aufheben»" % [n, id])
			c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
			await _bis(func(): return k.funde.has(id), 2.0)
			await _warte(0.3)
			pruef(k.funde.has(id) and not (k.par.dinge[id]["node"] as Node3D).visible, "Kapitel %d «%s»: aufgehoben" % [n, id])
			pruef(id in KS.stand()["funde"].get(str(n), []), "Kapitel %d «%s»: sofort gemerkt" % [n, id])
			await _warte(1.5)
			ok = await geh(f[3])
			pruef(ok and k.figur.zustand == "boden" and int(k.figur.nass) == nass0, "Kapitel %d «%s»: zurück auf dem Weg, kein Sturz" % [n, id])
			pruef(k.phase != "spiel" or JSON.stringify(k.schritt) == st0 or n == 5, "Kapitel %d «%s»: der Schritt der Geschichte ist derselbe" % [n, id])
		if n == 5:
			await _buch()
		c({"do": "stop"})
		await _bis(func(): return not k.running, 5.0)
		await _warte(1.5)
	pruef(KS.alle_funde()["3"].has("koeder") and KS.alle_funde()["1"] == ["dose"], "Funde früherer Kapitel bleiben nach dem Beenden")
	_ende()


func _taste(kc: int) -> void:
	for an in [true, false]:
		var e := InputEventKey.new()
		e.keycode = kc
		e.physical_keycode = kc
		e.pressed = an
		root.push_input(e)
		await process_frame


func _buch() -> void:
	# ---- 4 the book -----------------------------------------------------------------------------------------------------------------
	var h = k.hud
	k.pause(true)
	await _warte(0.3)
	h.hilfe_zeigen(true)
	(h._menu.find_child("fundbuch_auf", true, false) as Button).pressed.emit()
	await _warte(0.3)
	var b = h._fundbuch
	pruef(b != null and b.is_visible_in_tree() and not h._menu_inhalt.visible and not h.hilfe_panel.visible, "Pausenmenü › Fundbuch: offen, Menü und Steuerung sind weg")
	var alles := ""
	for l in b.find_children("*", "Label", true, false):
		alles += (l as Label).text + "\n"
	pruef(b.gefunden == 10 and b.gesamt > 30, "10 Funde aus vier Kapiteln (%d von %d)" % [b.gefunden, b.gesamt])
	pruef(alles.contains("eine halbe Karte") and alles.contains("«G+T 74» eingeritzt") and alles.contains("Ich war zuerst oben"), "Gefundenes steht mit seinem Text da, auch aus früheren Kapiteln")
	pruef(not "{" in alles, "keine Platzhalter im Text")
	var geheim := true
	for n in KS.KAPITEL:
		var F: Dictionary = load("res://scripts/kit_k%d_daten.gd" % n).FUNDE
		for id in F:
			if not id in KS.alle_funde(k).get(str(n), []) and (alles.contains(str(F[id][1])) or alles.contains(k.tx(str(F[id][0])) + "\n")):
				geheim = false
				print("     verraten: ", id)
	pruef(geheim and alles.count(preload("res://scripts/i18n.gd").t("Noch nicht gefunden")) == b.gesamt - b.gefunden, "Fehlendes heisst nur «Noch nicht gefunden»")
	pruef(root.gui_get_focus_owner() == b.zu_btn, "«×» hat den Fokus (Enter / A schliesst)")
	for i in range(12):
		await _taste(KEY_DOWN)
	await _warte(0.2)
	var fo := root.gui_get_focus_owner()
	pruef(fo != null and b.liste.is_ancestor_of(fo) and b.rolle.scroll_vertical > 0 and b.rolle.get_global_rect().grow(2.0).encloses(fo.get_global_rect()), "Pfeil runter blättert, der gewählte Eintrag ist sichtbar")
	# alles gefunden (die längsten Texte) in allen Grössen
	var g0: Vector2i = root.size
	var alt: Dictionary = KS.stand().duplicate(true)
	var voll: Dictionary = alt.duplicate(true)
	for n in KS.KAPITEL:
		voll["funde"][str(n)] = (load("res://scripts/kit_k%d_daten.gd" % n).FUNDE as Dictionary).keys()
	KS._schreiben(voll)
	for g in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(820, 1180), Vector2i(1280, 720)]:
		root.size = g
		h.fundbuch(false)
		k.abschnitt_angebot = true                             # (the longest menu: stuck in a step)
		h._menu.auffrischen()
		h._menu_ort()
		await _warte(0.3)
		h._menu_ort()
		var vs: Vector2 = h._vs()
		var bild := Rect2(Vector2.ZERO, vs)
		pruef(bild.encloses(h._menu.get_global_rect()), "%s: Pausenmenü mit dem neuen Knopf passt ins Bild (%s)" % [str(vs), str(h._menu.get_global_rect())])
		h.fundbuch(true)
		await _warte(0.3)
		b = h._fundbuch
		var hoch := 0.0
		var breit := 0.0
		for p in b.liste.find_children("*", "Label", true, false):
			hoch = maxf(hoch, p.size.y)
			breit = maxf(breit, p.get_global_rect().end.x - b.liste.global_position.x)
		pruef(bild.encloses(h._menu.get_global_rect()) and bild.encloses(b.zu_btn.get_global_rect()) and b.zu_btn.size.x >= 44.0 and b.zu_btn.size.y >= 44.0, "%s: Fundbuch und «×» ganz im Bild (%s)" % [str(vs), str(h._menu.get_global_rect())])
		pruef(b.gefunden == b.gesamt and hoch <= b.rolle.size.y and breit <= b.rolle.size.x, "%s: der längste Absatz (%.0f) passt in die Seite (%.0f), nichts ragt hinaus" % [str(vs), hoch, b.rolle.size.y])
	KS._schreiben(alt)
	root.size = g0
	await _warte(0.2)
	await _taste(KEY_ESCAPE)
	await _warte(0.2)
	pruef(h._fundbuch == null and h._menu.visible and h._menu_inhalt.visible and k.phase == "pause", "Esc: zurück ins Pausenmenü")
	h.fundbuch(true)
	await _warte(0.2)
	await _taste(KEY_ENTER)
	await _warte(0.2)
	pruef(h._fundbuch == null and k.phase == "pause", "Enter auf «×»: zurück ins Pausenmenü")
	h.fundbuch(true)
	await _warte(0.2)
	await _pad_b()
	pruef(h._fundbuch == null and h._menu.visible and h._menu_inhalt.visible and k.phase == "pause", "Controller, B im Fundbuch: zurück ins Pausenmenü")
	await _pad_b()
	pruef(not h._menu.visible and k.phase != "pause", "Controller, B im Pausenmenü: weiterspielen")
	k.pause(true)
	await _warte(0.2)
	h.fundbuch(true)
	k.pause(false)
	await _warte(0.2)
	pruef(h._fundbuch == null and not h._menu.visible and k.phase != "pause", "Weiterspielen (Start am Controller): alles zu")
	k.pause(true)
	await _warte(0.2)
	pruef(h._menu.visible and h._menu_inhalt.visible, "die nächste Pause zeigt wieder das Menü")
	k.pause(false)


func _ende() -> void:
	if errs.is_empty():
		print("Fundbuch-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Fundbuch-Test: " + str(e))
		quit(1)
