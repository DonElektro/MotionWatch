extends SceneTree
## Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang» (Grossvater Phase 2, 29.11.2026) einmal ganz durchspielen, mit der
## echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k5_test.gd" -- --no-update --no-tour
## Wie ein Spieler: über den Grat (gehen, Felsstufen hochklettern), Böen (ducken / festhalten / einmal weggeweht und hoch-
## gezogen), Trittsteine im Rhythmus, die Messerschneide, der Sturm (festhalten, Lia packt zu), Steinmann (IR, Maggie holt
## das Kartenstück), Gipfelbox, sitzen und warten, Sonnenaufgang, Eintrag, Foto, Medaille, Maggie durch das Loch steuern, die
## Mauer zusammen öffnen (erst zu spät, dann beim «Jetzt!»), in die Kammer, der Gang, Abspann - bis «Ende von Kapitel 5».
## Dazu: jede Filmeinstellung, die Kamera an allen Szenenstarts, auf dem Grat und in der Kammer, Rollen (Jahr / Bezug).
## Ende: «K5-Test OK» oder «SCRIPT ERROR: K5-Test: …».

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


func filme_weg() -> void:
	for i in range(6):
		await _warte(0.4)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func geh(punkte: Array, r := 0.45, duck := false) -> bool:
	for p in punkte:
		var w: Vector3 = k.par.welt(float(p[0]), float(p[1]))
		var t := 0.0
		while t < 70.0:
			var fp: Vector3 = k.figur.pos()
			if Vector2(fp.x, fp.z).distance_to(Vector2(w.x, w.z)) < r:
				break
			if k.phase == "film":
				return true
			if k.figur.zustand == "haengen":
				c({"do": "eingabe", "sprung": true, "s": 0.1})
			else:
				c({"do": "eingabe", "ziel": [w.x, w.z], "run": not duck, "s": 0.3})
			await _warte(0.25)
			t += 0.25
		if t >= 70.0:
			print("     geh: hängt bei ", k.par.sq_von(k.figur.pos()), " (", k.figur.zustand, ") auf dem Weg zu ", p)
			return false
	return true


func _ducken() -> void:
	"""C until crouched (the gusts of the storm)"""
	for i in range(4):
		if k.halt.haltung == "geduckt":
			return
		c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
		k._hw["haltung"] = true
		await _warte(0.3)


func aktion() -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
	await _warte(0.5)


func zustand() -> String:
	return str(k.figur.zustand)


func sq() -> Vector2:
	return k.par.sq_von(k.figur.pos())


func hochziehen() -> void:
	for i in range(40):
		if zustand() != "haengen":
			break
		c({"do": "eingabe", "sprung": true, "s": 0.08})
		await _warte(0.15)
	await _bis(func(): return zustand() == "boden", 4.0)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	c({"do": "start", "kapitel": 5, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	var ok: bool = await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 60.0)
	pruef(ok, "Start Kapitel 5")
	if not ok:
		_ende()
		return
	k = m.kit
	pruef(k.kapitel == 5 and str(k.daten.TITEL) == "Das Versprechen" and k.k3 != null and k.k3.name == "kit_k5", "Kapitel 5: Daten, Modul kit_k5 geladen")
	# the ridge: the crest over the hollows of the flanks
	var sch = k.par.schlucht
	var tiefst := 0.0
	for sv in [20.0, 50.0, 80.0]:
		var oben: float = sch.boden_sq(sv, 0.0)
		var unten: float = sch.boden_sq(sv, 6.0)
		tiefst = maxf(tiefst, oben - unten)
		pruef(oben - unten > 6.0 and oben - sch.boden_sq(sv, -6.0) > 6.0, "Grat bei s %.0f: die Flanken fallen %.1f m ab" % [sv, oben - unten])
	pruef(absf(sch.boden_sq(150.0, -22.0) - 745.0) < 0.05, "Kammer: der Platz ist eben (%.2f)" % sch.boden_sq(150.0, -22.0))
	await filme_weg()
	pruef(szene() == "s01_aufbruch", "Szene 1: Nachtaufstieg")
	await _warte(0.4)
	var sm: ShaderMaterial = m.sky_mat
	pruef(k.k3.nacht and float(sm.get_shader_parameter("star_vis")) >= 1.0 and k.lampe_an, "Nacht mit Sternen, Stirnlampe an")
	var lia = k.personen.get("lia", null)
	pruef(lia != null and lia.lamp != null, "Lia mit Stirnlampe")
	ok = await geh([[5.0, 0.0], [8.2, 0.0]], 0.5)
	pruef(ok, "über den Grat zur ersten Felsstufe")
	var y0: float = k.figur.pos().y
	await aktion()
	ok = await _bis(func(): return zustand() == "klettern", 1.5)
	await _bis(func(): return zustand() == "boden", 4.0)
	pruef(ok and k.figur.pos().y - y0 > 1.2, "Felsstufe hochgeklettert (%.1f m)" % (k.figur.pos().y - y0))
	ok = await geh([[11.8, 0.0]], 0.6)
	ok = await _bis(func(): return szene() == "s02_wind", 6.0)
	pruef(ok, "Szene 2: Grat im Wind")
	await filme_weg()
	await _bis(func(): return bool(k.k3.schritt5.get("wind", false)), 4.0)
	pruef(k.k3.wind_an, "Wind an")
	# a gust, crouched: safe
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	k._hw["haltung"] = true
	await _warte(0.3)
	pruef(k.halt.haltung == "geduckt", "geduckt (C)")
	var g0: int = k.k3.gehalten
	c({"do": "k3", "was": "boe", "seite": 1.0})
	await _bis(func(): return k.k3.boe["phase"] == "ruhe", 4.0)
	pruef(k.k3.gehalten == g0 + 1 and zustand() == "boden", "Böe geduckt überstanden")
	k._hw["haltung"] = true
	await _warte(0.2)
	k._hw["haltung"] = true
	await _warte(0.2)
	pruef(k.halt.haltung == "stehen", "wieder aufgestanden (%s)" % k.halt.haltung)
	# a gust, holding on with the action
	g0 = k.k3.gehalten
	c({"do": "k3", "was": "boe", "seite": -1.0})
	k.k3.boe["t"] = 0.6
	await _warte(0.02)
	# 23.12.2026: bis zum Entscheid der Böe vergehen von hier 1,35 s (1,0 s Warnung + 0,35 s); gewartet wurden feste 1,2 s, das ging nur
	# gut, wenn die Bilder zufällig etwas länger dauerten. Jetzt: warten, bis die Böe entschieden hat.
	var w0: int = k.k3.weggeweht
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.3})
	await _bis(func(): return k.k3.gehalten > g0 or k.k3.weggeweht > w0, 4.0)
	pruef(k.k3.gehalten == g0 + 1 and zustand() == "boden", "Böe mit Festhalten (Aktion) überstanden")
	# a gust, standing: over the edge - hanging, then pull up
	c({"do": "k3", "was": "boe", "seite": 1.0})
	ok = await _bis(func(): return zustand() == "haengen", 2.0)
	pruef(ok and k.k3.weggeweht == 1 and k.merker.has("weggeweht"), "stehend: die Böe reisst die Figur über die Kante – sie hängt am Rand")
	await hochziehen()
	pruef(zustand() == "boden" and absf(sq().y) < 1.6, "hochgezogen, wieder auf dem Grat (q %.2f)" % sq().y)
	k.merker.erase("weggeweht")                       # (for the badge test further on)
	await _ducken()
	ok = await geh([[25.0, 0.0], [38.2, 0.0]], 0.5, true)
	pruef(ok and absf(sq().y) < 1.5, "über den Grat im Wind bis zur Scharte")
	ok = await _bis(func(): return k.schritt.has("ziel") and str(k.schritt.get("bis", "")).begins_with("ort:48.4"), 6.0)
	pruef(ok, "Schritt: Felszähne")
	# the stepping stones in the rhythm
	ok = await geh([[38.9, 0.0]], 0.3, true)
	var wz: Vector3 = k.par.welt(47.9, 0.0)
	var t := 0.0
	var max_luft := 0
	while t < 20.0 and sq().x < 47.4:
		if zustand() == "haengen":
			await hochziehen()
		var st2: Array = _stick(wz)
		c({"do": "eingabe", "mv": [st2[0], st2[1]], "sprung": zustand() == "boden", "s": 0.12})
		await _warte(0.35)
		t += 0.35
	pruef(sq().x > 47.3 and sq().y > -1.5, "über die vier Felszähne gesprungen (s %.1f, %.0f s)" % [sq().x, t])
	ok = await geh([[48.4, 0.0]], 0.6)
	ok = await _bis(func(): return str(k.schritt.get("bis", "")).begins_with("ort:60.8"), 6.0)
	await _ducken()
	ok = await geh([[55.0, 0.0], [60.8, 0.0]], 0.5, true)
	pruef(ok, "weiter im Wind bis zur Messerschneide")
	ok = await _bis(func(): return str(k.schritt.get("bis", "")).begins_with("ort:69.0"), 6.0)
	ok = await geh([[61.6, 0.0]], 0.35)
	await aktion()
	ok = await _bis(func(): return zustand() == "balance", 2.0)
	pruef(ok, "Messerschneide: balancieren")
	t = 0.0
	while t < 25.0 and zustand() in ["balance", "haengen", "klettern"]:
		if zustand() == "haengen":
			c({"do": "eingabe", "sprung": true, "s": 0.08})
		else:
			var bal: float = float(k.figur.balance)
			c({"do": "eingabe", "mv": [0.6 if absf(bal) < 0.4 else 0.15, clampf(bal * 4.0, -1.0, 1.0)], "s": 0.1})
		await _warte(0.08)
		t += 0.08
	pruef(zustand() == "boden" and sq().x > 67.6, "über die Messerschneide (s %.1f)" % sq().x)
	ok = await _bis(func(): return k.abzeichen.has("sturmfest"), 6.0)
	pruef(ok, "Abzeichen «Sturmfest»")
	await _ducken()
	ok = await geh([[69.2, 0.0], [71.4, 0.0]], 0.6, true)
	ok = await _bis(func(): return szene() == "s03_sturm", 6.0)
	pruef(ok, "Szene 3: der Sturm")
	await filme_weg()
	pruef(k.k3.sturm and m.weather == "rain", "Sturm: Regen, Blitze")
	pruef(zustand() == "haengen", "an einer Hand am Rand")
	for i in range(40):
		c({"do": "eingabe", "sprung": true, "s": 0.08})
		await _warte(0.12)
		if szene() != "s03_sturm":
			break
	pruef(float(k.figur.hoch) <= 1.0, "allein kommt man nicht hoch (hoch %.2f)" % float(k.figur.hoch))
	ok = await _bis(func(): return szene() == "s04_hand", 6.0)
	pruef(ok, "Szene 4: Lia packt zu")
	ok = await _bis(func(): return not k.qte.is_empty(), 4.0)
	c({"do": "eingabe", "sprung": true, "s": 0.2})
	ok = await _bis(func(): return k.merker.has("lia_hand"), 3.0)
	pruef(ok, "QTE: Lias Hand gegriffen")
	await filme_weg()
	pruef(zustand() == "boden" and absf(sq().y) < 1.2 and k.merker.has("lia_packt_zu"), "Lia hat die Figur hochgezogen")
	ok = await _bis(func(): return szene() == "s05_steinmann", 6.0)
	await _ducken()
	ok = await geh([[75.0, 0.0], [79.6, 0.0]], 0.6, true)
	pruef(ok, "geduckt zum Steinmann")
	await filme_weg()
	ok = await _bis(func(): return szene() == "s06_kartenstueck", 8.0)
	await filme_weg()
	pruef(ok and not k.k3.sturm, "Szene 6: nach der Rückblende ist der Sturm vorbei")
	ok = await geh([[80.6, 0.2]], 0.5)
	await aktion()
	pruef(k.ir_an and k.erledigt.has("ir5"), "IR-Licht an (Aktion beim Steinmann)")
	ok = await geh([[81.0, -0.3]], 0.4)
	await aktion()
	ok = await _bis(func(): return k.funde.has("zeichen5"), 3.0)
	pruef(ok, "das Zeichen im Infrarot")
	ok = await geh([[81.0, 0.0]], 0.4)
	await aktion()
	ok = await _bis(func(): return k.funde.has("kartenstueck"), 15.0)
	pruef(ok, "Maggie holt das dritte Kartenstück")
	await _bis(func(): return k.phase == "film", 3.0)
	await _warte(0.6)
	pruef(k.hud._kb != null and k.hud._kb.visible and k.hud._kb_teil == "drei", "die ganze Karte (drei Stücke)")
	await filme_weg()
	pruef(not k.ir_an, "IR wieder aus")
	ok = await _bis(func(): return szene() == "s07_gipfel", 6.0)
	ok = await geh([[90.0, 0.0], [99.0, 0.0]], 0.5)
	await aktion()
	await _bis(func(): return zustand() == "boden" and sq().x > 99.6, 5.0)
	ok = await geh([[109.0, 0.0]], 0.5)
	await aktion()
	await _bis(func(): return zustand() == "boden" and sq().x > 109.6, 5.0)
	pruef(sq().x > 109.6, "zwei Felsstufen am Gipfelaufschwung")
	ok = await geh([[120.0, 0.0], [131.0, 1.0]], 0.8)
	pruef(ok, "auf dem Gipfel")
	await filme_weg()
	ok = await geh([[133.0, 0.6]], 0.5)
	await aktion()
	ok = await _bis(func(): return k.funde.has("brief"), 3.0)
	pruef(ok, "Gipfelbox geöffnet")
	await _bis(func(): return k.phase == "film", 3.0)
	await _warte(0.8)
	var karte_txt := _karte_text()
	pruef(karte_txt.contains("1974") and karte_txt.contains("zurückgelassen"), "Brief-Karte (1974): %s" % karte_txt.substr(0, 60))
	await filme_weg()
	ok = await _bis(func(): return szene() == "s08_licht", 8.0)
	await filme_weg()
	pruef(not k.k3.nacht and not k.lampe_an, "Dämmerung: keine Nacht mehr, Lampe aus")
	ok = await geh([[132.4, -0.4]], 0.6)
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	await _warte(0.3)
	k._hw["sitzen"] = true
	ok = await _bis(func(): return k.erledigt.has("sitzen"), 3.0)
	pruef(ok, "neben Lia hingesetzt")
	ok = await _bis(func(): return szene() == "s09_sonnenaufgang", 12.0)
	await _warte(4.0)
	var h_mitte: float = m.hour()
	await filme_weg()
	var h_auf: float = k.k3.aufgang_stunde()
	pruef(m.hour() > h_auf + 0.3 and h_mitte > h_auf - 0.4, "Sonnenaufgang (%.2f): die Zeit läuft (%.2f → %.2f)" % [h_auf, h_mitte, m.hour()])
	pruef(float(m.sun.light_energy) > 0.05, "die Sonne ist da (%.2f)" % float(m.sun.light_energy))
	await _sonne_jahr()
	var sp: Dictionary = m.get("ex_startpunkte") if m.get("ex_startpunkte") is Dictionary else {}
	pruef(sp.has("grossvater_grat"), "Frei erkunden: Startpunkt «Grat beim Sonnenaufgang»")
	ok = await geh([[133.0, 0.6]], 0.5)
	await aktion()
	ok = await _bis(func(): return k.phase == "film", 3.0)
	await _warte(0.6)
	karte_txt = _karte_text()
	pruef(karte_txt.contains("G+T 74") and karte_txt.contains("L+Test"), "Eintrag im Gipfelbuch: %s" % karte_txt.substr(0, 80))
	await filme_weg()
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	k._foto_wunsch = true
	ok = await _bis(func(): return k.erledigt.has("foto"), 3.0)
	pruef(ok, "Gipfelfoto")
	await _bis(func(): return k.phase == "film", 3.0)
	await filme_weg()
	pruef(k.k3._medaille != null and is_instance_valid(k.k3._medaille), "Maggies Medaille")
	ok = await _bis(func(): return szene() == "s10_kluft", 6.0)
	ok = await geh([[138.0, -4.0], [146.0, -12.0], [148.0, -13.6]], 0.7)
	pruef(ok, "in die Westflanke zur Felsrippe")
	await filme_weg()
	ok = await _bis(func(): return k.steuer_maggie, 3.0)
	pruef(ok, "Maggie steuern")
	t = 0.0
	while t < 30.0 and not k.erledigt.has("maggie_k5"):
		var zw = k.maggie_ziel()
		if zw is Vector3:
			var hp: Vector3 = k.hund.welt()
			var to: Vector3 = (zw as Vector3) - hp
			var st3: Array = _stick_von(hp, zw)
			c({"do": "eingabe", "mv": [st3[0], st3[1]], "s": 0.15})
		await _warte(0.15)
		t += 0.15
	pruef(k.erledigt.has("maggie_k5") and k.k3.maggie_drin, "Maggie durch das Loch in die Kluft (%.0f s)" % t)
	await filme_weg()
	ok = await _bis(func(): return k.k3.schritt5.get("mauer", false), 4.0)
	# the figure cannot pass the wall
	var w_in: Vector3 = k.par.welt(150.0, -20.0)
	ok = await geh([[150.0, -16.0]], 0.4)
	for i in range(8):
		c({"do": "eingabe", "ziel": [w_in.x, w_in.z], "s": 0.3})
		await _warte(0.25)
	pruef(sq().y > -17.0, "die Mauer hält die Figur auf (q %.2f)" % sq().y)
	ok = await geh([[150.0, -16.2]], 0.5)
	await aktion()
	pruef(str(k.k3.mauer["phase"]) == "zaehlen", "Lia zählt: eins, zwei, drei")
	ok = await _bis(func(): return str(k.k3.mauer["phase"]) == "", 8.0)
	pruef(ok and not k.erledigt.has("mauer"), "zu spät gedrückt: nochmal")
	await aktion()
	ok = await _bis(func(): return str(k.k3.mauer["phase"]) == "fenster", 6.0)
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.1})
	ok = await _bis(func(): return k.erledigt.has("mauer"), 2.0)
	pruef(ok, "beim «Jetzt!»: die Mauer geht auf")
	await filme_weg()
	pruef(k.k3.mauer_offen and k.abzeichen.has("versprechen"), "Mauer offen, Abzeichen «Das Versprechen»")
	ok = await _bis(func(): return szene() == "s11_schatz", 6.0)
	ok = await geh([[150.0, -17.6], [150.0, -21.4]], 0.5)
	pruef(ok and sq().y < -19.0, "in der Kristallkluft")
	ok = await _bis(func(): return k.phase == "film", 4.0)
	await _warte(5.0)
	karte_txt = _karte_text()
	pruef(karte_txt.contains("Nehmt nichts mit"), "die Notiz in der Kluft")
	await filme_weg()
	for i in range(8):
		await filme_weg()
		if k.phase == "ende":
			break
	ok = await _bis(func(): return k.phase == "ende", 30.0)
	pruef(ok and k.hud._ende != null, "Ende von Kapitel 5")
	pruef((k.k3.kammer._gang_licht[1] as OmniLight3D).light_energy > 1.0 and k.k3.kammer._zug_pt.emitting, "der Gang: Lichtschein und Zugluft")
	# the passage: the figure stops a little way in
	k.phase = "spiel"
	c({"do": "setzen", "s": 150.3, "q": -24.6})
	var wg: Vector3 = k.par.welt(150.3, -32.0)
	for i in range(14):
		c({"do": "eingabe", "ziel": [wg.x, wg.z], "s": 0.3})
		await _warte(0.25)
	pruef(sq().y > -27.2, "der Gang bleibt für Kapitel 6 (q %.2f)" % sq().y)
	# Kapitel 6 builds the chamber too - without the end of the passage, the stop and the wall (kit_kammer.gd)
	var vorher: int = k.par.holder.get_child_count()
	var k6 = load("res://scripts/kit_kammer.gd").new()
	k6.bauen(k.par, m, {"gang_ende": false, "sperre": false, "mauer": false})
	var neu = k.par.holder.get_child(k.par.holder.get_child_count() - 1)
	pruef(k.par.holder.get_child_count() == vorher + 1 and (neu.get_node("kit_mauer") as Node3D).get_child_count() == 0 and k6._sonne_licht != null,
			"kit_kammer.gd für Kapitel 6: ohne Mauer, ohne Gangende")
	neu.queue_free()
	await _film_shots()
	await _kameras()
	await _rollen()
	_ende()


func _karte_text() -> String:
	var texte: Array = []
	if k.k3._karte != null and is_instance_valid(k.k3._karte):
		for l in k.k3._karte.find_children("*", "Label", true, false):
			texte.append((l as Label).text)
	return " | ".join(texte)


func _stick(w: Vector3) -> Array:
	return _stick_von(k.figur.pos(), w)


func _stick_von(von: Vector3, w: Vector3) -> Array:
	var cam: Camera3D = m.view_cam
	var fw := -cam.global_transform.basis.z
	fw.y = 0.0
	fw = fw.normalized()
	var rt := fw.cross(Vector3.UP).normalized()
	var to := Vector3(w.x - von.x, 0, w.z - von.z).normalized()
	return [clampf(to.dot(fw), -1.0, 1.0), clampf(to.dot(rt), -1.0, 1.0)]


func _rollen() -> void:
	"""Tochter / Sohn: 2000 and «Vater»; Enkelin / Enkel: 1974 and «Grossvater» - the letter card, the flashback, the voice"""
	var karte: Dictionary = {}
	if FileAccess.file_exists("res://klang/stimmen/stimmen.json"):
		karte = JSON.parse_string(FileAccess.get_file_as_string("res://klang/stimmen/stimmen.json")).get("zeilen", {})
	for r in [["tochter", "2000", "1974", "Vater"], ["enkel", "1974", "2000", "Grossvater"]]:
		k.rolle = str(r[0])
		c({"do": "eintrag", "e": {"k": "brief_zeigen", "was": "brief"}})
		var tx: String = _karte_text()
		pruef(tx.contains("Gipfelbox · " + str(r[1])) and not tx.contains(str(r[2])), "Rolle %s: Brief-Karte nennt %s" % [r[0], r[1]])
		c({"do": "eintrag", "e": {"k": "brief_zeigen", "was": ""}})
		var zeile: String = k.tx("{jahr}. Am Morgen nach dem Sturm.")
		pruef(zeile.begins_with(str(r[1])), "Rolle %s: Rückblende «%s»" % [r[0], zeile])
		pruef(karte.has(zeile) and karte.has(k.tx("Hier sind sie hinauf, dein {bezug} und Toni. Im Sturm.")), "Rolle %s: Stimmen für %s / %s da" % [r[0], r[1], r[3]])
		pruef(k.tx("{bezug}") == str(r[3]), "Rolle %s: Bezug «%s»" % [r[0], k.tx("{bezug}")])


func _film_shots() -> void:
	for sz in k.daten.SZENEN:
		for st in sz["schritte"]:
			for e in st.get("film", []):
				if str(e.get("k", "")) != "shot":
					continue
				var r: Dictionary = k.regie.pruef_shot(e)
				if r.get("folge", false):
					continue
				var at: Vector3 = k.regie._p(e)
				var lk: Vector3 = k.regie._blick(e)
				var neig: float = rad_to_deg(asin(clampf((lk - at).normalized().y, -1.0, 1.0)))
				pruef(absf(neig) < 22.0, "Film-Einstellung %s: Neigung %.0f°" % [sz["id"], neig])
				pruef(bool(r["ok"]), "Film-Einstellung %s %s: Anteil %.2f, im Bild %s, frei %s, Abstand %.1f m" % [sz["id"], str(e.get("art", "")), float(r["anteil"]), str(r["im_bild"]), str(r["frei"]), float(r["abstand"])])


func _kameras() -> void:
	"""the follow camera: scene starts, on the ridge, at the notches, at the summit, in the chamber"""
	k.phase = "spiel"
	var orte := []
	for sz in k.daten.SZENEN:
		if (sz["start"] as Array).size() >= 2:
			orte.append([str(sz["id"]), float(sz["start"][0]), float(sz["start"][1])])
	orte.append(["grat_eng", 37.0, 0.0])
	orte.append(["schneide_vor", 61.0, 0.0])
	orte.append(["steinmann", 80.0, 0.0])
	orte.append(["kammer_mitte", 150.0, -22.0])
	orte.append(["kammer_eingang", 150.0, -18.8])
	orte.append(["kammer_gang", 150.3, -25.2])
	for o in orte:
		for i in range(8):
			var blick := TAU * i / 8.0
			c({"do": "setzen", "s": o[1], "q": o[2]})
			k.figur.a.heading = k.par.yaw_achse() + blick
			k.regie.hinter_figur()
			await _warte(0.6)
			var cam: Camera3D = m.view_cam
			var cp: Vector3 = cam.global_position
			var kopf_p: Vector3 = k.figur.pos() + Vector3(0, 1.45, 0)
			var bauch: Vector3 = k.figur.pos() + Vector3(0, 0.9, 0)
			var ueber_boden: bool = cp.y > float(m.ground_y(cp.x, cp.z)) + 0.25
			var drin: bool = k.decke_bei(k.figur.pos(), k.figur.pos().y) < INF      # (only with the figure inside the chamber)
			var unter_decke: bool = not drin or cp.y < k.decke_bei(cp, k.figur.pos().y) - 0.1
			var im_bild: bool = cam.is_position_in_frustum(kopf_p) and cam.is_position_in_frustum(bauch)
			var bl: float = k.regie._blocker(cp, kopf_p, 24)
			var l1: Dictionary = m.line_blocker(cp, kopf_p)
			var l2: Dictionary = m.line_blocker(kopf_p, cp)
			var frei: bool = bl < 0.0 and l1.is_empty() and l2.is_empty()
			var gut: bool = ueber_boden and unter_decke and im_bild and frei
			if not gut or i % 4 == 0:
				pruef(gut, "Kamera %s Blick %d/8: Boden %s, Decke %s, Figur im Bild %s, Sicht frei %s %s" % [o[0], i, ueber_boden, unter_decke, im_bild, frei,
						"" if frei else "(Boden/Fels %.2f, Hindernis %s / %s)" % [bl, str(l1.get("id", "")), str(l2.get("id", ""))]])


func _sonne_jahr() -> void:
	"""02.12.2026: the story has a fixed summer day - the sunrise is the same on 21.6., 21.12. and 21.3. (before: the real
	date, and in December the sun stood behind the mountain, light 0.01); without the story the real date counts again"""
	var alt: Dictionary = m.test_heute
	var h_alt: float = m.hour()
	var stunden := []
	pruef(not (m.story_datum as Dictionary).is_empty(), "die Geschichte hat ein festes Datum (%s)" % str(m.story_datum))
	for d in [[6, 21], [12, 21], [3, 21]]:
		m.test_heute = {"month": d[0], "day": d[1]}
		m._sun_cache = [-1.0, Vector2.ZERO]
		var h_auf: float = k.k3.aufgang_stunde()
		stunden.append(h_auf)
		m.set_hour(h_auf + 0.6)
		m._update_sky()
		await _warte(0.3)
		pruef(float(m.sun.light_energy) > 0.05 and m.sun_behind_hills() < 0.5, "Sonnenaufgang am %d.%d.: die Sonne ist da (Licht %.2f, hinter dem Berg %.2f, %.2f Uhr)" % [
				d[1], d[0], float(m.sun.light_energy), m.sun_behind_hills(), h_auf + 0.6])
		var sd: Dictionary = m.story_datum
		m.story_datum = {}
		var cum := [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
		pruef(m.season != "today" or m.day_of_year() == int(cum[d[0] - 1]) + d[1], "ohne Geschichte (Frei erkunden) das echte Datum: Tag %d" % m.day_of_year())
		m.story_datum = sd
	pruef(absf(float(stunden[0]) - float(stunden[1])) < 0.01 and absf(float(stunden[0]) - float(stunden[2])) < 0.01, "Aufgang immer gleich: %s" % str(stunden))
	m.test_heute = alt
	m._sun_cache = [-1.0, Vector2.ZERO]
	m.set_hour(h_alt)
	m._update_sky()


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("K5-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("K5-Test: " + str(e))
		quit(1)
