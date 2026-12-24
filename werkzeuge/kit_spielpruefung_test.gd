extends SceneTree
## Funde der Spielprüfung vom 22.12.2026 («Die Karte des Grossvaters», Kapitel 1, 2, 3 und 5) – je Fund eine Prüfung, die vorher
## rot gewesen wäre; mit der echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_spielpruefung_test.gd" -- --no-update --no-tour
##   B1  Kapitel 2: nach dem Baumstamm steht die Figur UNTEN vor der Wasserfall-Wand, der Schritt hakt ab (stand oben auf der Wand)
##   S1  Kapitel 5: «Setz dich zu Lia» – «Aktion» neben Lia zählt (Touch hatte keinen Knopf zum Sitzen); der Zieltext nennt den
##       Knopf des benutzten Geräts
##   R1  Kapitel 1: «Maggie, such!» nicht mehr in der Stube (durch die Wand), erst ab Szene 8 und draussen
##   Z1  leuchtender Punkt: Leiter (Kapitel 1), Stämme und Zeichen (Kapitel 3)
##   A1  «Zum nächsten Abschnitt springen» setzt bei der Leiter auf den Dachboden
##   T1  kein Abzeichen mit rohem Namen «alle_funde» in Kapitel 1
## (Kapitel 6: kit_spielpruefung_k6_test.gd, Speichern: kit_stand_test.gd, Maggie-Zaun: maggie_zaun_test.gd)
## Ende: «Spielprüfung-Test OK» oder «SCRIPT ERROR: Spielprüfung-Test: …».

const T = preload("res://scripts/i18n.gd")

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
	"""skip the films until the game waits for the player"""
	for i in range(8):
		await _warte(0.4)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func geh(punkte: Array, r := 0.45) -> bool:
	"""walk like a player over [s, q] points (stick towards the next one)"""
	for p in punkte:
		var w: Vector3 = k.par.welt(float(p[0]), float(p[1]))
		var t := 0.0
		while t < 25.0:
			var fp: Vector3 = k.figur.pos()
			if Vector2(fp.x, fp.z).distance_to(Vector2(w.x, w.z)) < r:
				break
			if k.phase == "film":
				return true
			c({"do": "eingabe", "ziel": [w.x, w.z], "s": 0.3})
			await _warte(0.25)
			t += 0.25
		if t >= 25.0:
			print("     geh: hängt bei ", k.par.sq_von(k.figur.pos()), " auf dem Weg zu ", p)
			return false
	return true


func aktion() -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
	await _warte(0.5)


func start(kap: int, sz: String, mehr := {}) -> bool:
	if k != null and k.running:
		c({"do": "stop"})
		await _warte(1.5)
	var o := {"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "szene": sz}
	o.merge(mehr, true)
	c(o)
	var ok: bool = await _bis(func(): return str(info().get("phase", "")) in ["film", "spiel"], 90.0)
	k = m.kit
	pruef(ok and k.kapitel == kap, "Start Kapitel %d, Szene %s" % [kap, sz])
	if ok:
		await filme_weg()
	return ok


func punkt_sq():
	"""where the glowing marker stands, in [s, q] (null = no marker)"""
	var zp = k.ziel_welt()
	return k.par.sq_von(zp) if zp is Vector3 else null


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	var nur := OS.get_environment("TEST_SP_NUR")            # local: only these chapters (e.g. 2 or 1,3)
	for n in [2, 5, 1, 3]:
		if nur == "" or str(n) in nur.split(","):
			await call("_kapitel%d" % n)
	_ende()


# ---- B1 (+ W1): the log of chapter 2 ------------------------------------------------------------------------------------------
func _kapitel2() -> void:
	if not await start(2, "s04_wasserfall", {"kinder": true}):   # (Kindermodus: the balance holds by itself - the test is the way off)
		return
	var ok: bool = await _bis(func(): return str(k.schritt.get("bis", "")) == "ort:43.4,2.4,1.6", 8.0)
	pruef(ok, "Kapitel 2: Schritt «Balanciere über den Baumstamm»")
	var ps = punkt_sq()
	pruef(ps is Vector2 and (ps as Vector2).distance_to(Vector2(39.4, 2.4)) < 0.3, "W1: der Punkt steht zuerst am Stamm-Anfang (%s)" % str(ps))
	ok = await geh([[39.4, 2.4]], 0.9)
	pruef(ok, "zum Stamm gegangen")
	await aktion()
	pruef(k.figur.zustand == "balance", "auf dem Stamm (%s)" % k.figur.zustand)
	var drueben: Vector3 = k.par.welt(47.0, 2.4)            # (the stick straight along the log: no push to the side)
	c({"do": "eingabe", "ziel": [drueben.x, drueben.z], "s": 25.0})
	ok = await _bis(func(): return k.figur.zustand == "boden", 26.0)
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	var sq: Vector2 = k.par.sq_von(k.figur.pos())
	var wand_top: float = k.par.top_welt("fallwand")
	pruef(ok and sq.x < 44.4, "B1: nach dem Stamm steht die Figur VOR der Wand (s %.2f < 44.4)" % sq.x)
	pruef(wand_top - k.figur.pos().y > 2.5, "B1: … und unten, nicht oben auf der Wand (%.1f m unter der Wandkrone)" % (wand_top - k.figur.pos().y))
	ok = await _bis(func(): return str(k.checkpoint_id) == "wand" and str(k.schritt.get("bis", "")) == "ort:45.6,-4.6,1.8", 3.0)
	pruef(ok, "B1: der Schritt ist abgehakt, weiter mit «Klettere über den Absatz …» (%s)" % str(k.schritt.get("bis", "")))


# ---- S1: sitting beside Lia with «Aktion» -------------------------------------------------------------------------------------
func _kapitel5() -> void:
	if not await start(5, "s08_licht", {"touch": true}):
		return
	var ok: bool = await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:sitzen", 8.0)
	pruef(ok, "Kapitel 5: Schritt «Setz dich zu Lia»")
	await _warte(0.3)
	pruef(not k.ziel_text.contains("{") and k.ziel_text.contains("(" + T.t("Aktion") + ")"), "S1: Zieltext mit Touch nennt «Aktion» (%s)" % k.ziel_text)
	pruef(str(k.prompt_extra()) == "Hinsetzen", "S1: neben Lia bietet «Aktion» das Hinsetzen an (%s)" % str(k.prompt_extra()))
	c({"do": "touch", "on": false})
	k.eingabe_geraet = "pad"
	await _warte(0.3)
	pruef(k.ziel_text.contains("✚ ←"), "Zieltext am Controller: ✚ ← (%s)" % k.ziel_text)
	k.eingabe_geraet = "tasten"
	await _warte(0.3)
	pruef(k.ziel_text.contains("/ X)"), "Zieltext an der Tastatur: X (%s)" % k.ziel_text)
	pruef(str(k.taste_text("aktion")) == "E" and str(k.taste_text("sprung")) == T.t("Leertaste"), "Aktions-Zeile an der Tastatur: E / Leertaste")
	k.eingabe_geraet = "pad"
	pruef(str(k.taste_text("aktion")) in ["X", "□"] and str(k.taste_text("sprung")) in ["A", "✕"], "Aktions-Zeile am Controller: Knopf des Controllers")
	c({"do": "touch", "on": true})
	await _warte(0.3)
	pruef(not k.erledigt.has("sitzen"), "noch nicht gesessen")
	await aktion()
	ok = await _bis(func(): return k.erledigt.has("sitzen"), 3.0)
	pruef(ok, "S1: «Aktion» neben Lia zählt als Hinsetzen (Touch)")
	ok = await _bis(func(): return str(k.schritt.get("bis", "")) != "aktion:sitzen", 3.0)
	pruef(ok, "S1: der Schritt ist abgehakt")


# ---- R1, Z1 (ladder), A1, T1: chapter 1 ----------------------------------------------------------------------------------------
func _such_bei(sv: float, qv: float) -> String:
	c({"do": "setzen", "s": sv, "q": qv})
	await _warte(0.25)
	return str(k.par.aktion_bei(k.figur.pos()).get("id", ""))


func _kapitel1() -> void:
	if not await start(1, "s02_ofen"):
		return
	for p in [[0.3, 2.6], [0.6, 3.0], [0.0, 2.7], [0.3, 2.45]]:
		var id: String = await _such_bei(float(p[0]), float(p[1]))
		pruef(id != "maggie_such", "R1: in der Stube bei s %.1f / q %.2f kein «Maggie, such!» (%s)" % [float(p[0]), float(p[1]), id])
	await _such_bei(0.3, 2.6)
	await aktion()
	pruef(not k.erledigt.has("maggie_such") and not k.funde.has("kartenecke"), "R1: «Aktion» in der Stube schickt Maggie nicht los")
	# the ladder: a marker, and the way out «Abschnitt springen» puts the figure on the attic
	c({"do": "szene", "value": "s03_dachboden"})
	var ok: bool = await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:dach_hoch_oben", 5.0)
	pruef(ok, "Kapitel 1: Schritt «Steig die Leiter auf den Dachboden»")
	var ps = punkt_sq()
	pruef(ps is Vector2 and (ps as Vector2).distance_to(Vector2(-0.15, 3.6)) < 0.3, "Z1: leuchtender Punkt am Fuss der Leiter (%s)" % str(ps))
	var stube_y: float = m.ground_y(k.par.welt(-6.0, 0.0).x, k.par.welt(-6.0, 0.0).z)
	c({"do": "abschnitt"})
	ok = await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:lampe", 4.0)
	pruef(ok and k.erledigt.has("dach_hoch_oben"), "A1: «Abschnitt springen» hakt die Leiter ab")
	pruef(bool(k.par.ebene_an.get("dach", false)) and k.figur.pos().y > stube_y + 1.8, "A1: … und die Figur steht oben auf dem Dachboden (%.1f m über der Stube)" % (k.figur.pos().y - stube_y))
	# all three finds of the attic: «Stöberer», never a badge with the raw name
	c({"do": "aktion", "id": "lampe"})
	ok = await _bis(func(): return str(k.schritt.get("bis", "")) == "fund:dose", 3.0)
	pruef(ok, "Stirnlampe an, Schritt «Such … nach der Blechdose»")
	for f in ["skischuh", "maeusenest", "dose"]:
		k.fund(f)
	await _warte(0.5)
	pruef(not k.abzeichen.has("alle_funde"), "T1: kein Abzeichen «alle_funde» in Kapitel 1 (%s)" % str(k.abzeichen.keys()))
	ok = await _bis(func(): return k.abzeichen.has("stoeberer"), 3.0)
	pruef(ok, "T1: das richtige Abzeichen «Stöberer»")
	# scene 8: now, and outside, Maggie searches
	await filme_weg()
	c({"do": "ebene", "id": "dach", "an": false})
	c({"do": "szene", "value": "s08_holzstapel"})
	ok = await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:maggie_such", 5.0)
	pruef(ok and not k.erledigt.has("maggie_such"), "R1: Szene 8 «Geh mit Maggie zum Holzstapel» ist noch offen")
	var id2: String = await _such_bei(0.3, 2.6)
	pruef(id2 != "maggie_such", "R1: auch in Szene 8 nicht durch die Wand (%s)" % id2)
	id2 = await _such_bei(0.2, 5.2)
	pruef(id2 == "maggie_such", "R1: draussen am Holzstapel bietet «Aktion» «Maggie, such!» an (%s)" % id2)
	await aktion()
	ok = await _bis(func(): return k.erledigt.has("maggie_such"), 3.0)
	pruef(ok, "R1: Maggie sucht")
	ok = await _bis(func(): return k.funde.has("kartenecke") or k.phase == "film", 25.0)
	pruef(ok and k.funde.has("kartenecke"), "R1: Maggie bringt die Kartenecke")


# ---- Z1: the logs and the marks of chapter 3 ------------------------------------------------------------------------------------
func _naechster(ids: Array, art: String) -> String:
	"""the id of the thing / action the marker stands at ("" = none)"""
	var zp = k.ziel_welt()
	if not (zp is Vector3):
		return ""
	for id in ids:
		var p = k._bis_ort(art + ":" + str(id))
		if p is Vector3 and Vector2(p.x - zp.x, p.z - zp.z).length() < 0.4:
			return str(id)
	return ""


func _kapitel3() -> void:
	if not await start(3, "s04_floss"):
		return
	var ok: bool = await _bis(func(): return str(k.schritt.get("bis", "")) == "aktion:staemme", 8.0)
	pruef(ok, "Kapitel 3: Schritt «Sammle drei Stämme Treibholz»")
	var staemme := ["stamm1", "stamm2", "stamm3"]
	var gesehen := []
	for i in range(3):
		await _warte(0.3)
		var id := _naechster(staemme, "fund")
		pruef(id != "" and not id in gesehen and not k.funde.has(id), "Z1: leuchtender Punkt am nächsten offenen Stamm (%d: %s)" % [i + 1, id])
		if id == "":
			break
		gesehen.append(id)
		k.fund(id)
	ok = await _bis(func(): return k.erledigt.has("staemme"), 3.0)
	pruef(ok, "drei Stämme gesammelt")
	# the marks on the Seeblock
	var sz_id := ""
	var st_i := -1
	for sz in k.daten.SZENEN:
		for j in range((sz["schritte"] as Array).size()):
			if str(sz["schritte"][j].get("bis", "")) == "aktion:marken":
				sz_id = str(sz["id"])
				st_i = j
	c({"do": "szene", "value": sz_id})
	await filme_weg()
	k.schritt_i = st_i - 1                                 # (straight to the step of the marks)
	k._naechster_schritt()
	await _warte(0.4)
	pruef(str(k.schritt.get("bis", "")) == "aktion:marken", "Kapitel 3: Schritt «Lies die drei Zeichen» (%s)" % sz_id)
	var marken := ["marke1", "marke2", "marke3"]
	var id3 := _naechster(marken, "aktion")
	pruef(id3 != "", "Z1: leuchtender Punkt an einem der drei Zeichen (%s)" % id3)
	if id3 != "":
		c({"do": "aktion", "id": id3})
		await _warte(0.4)
		var id4 := _naechster(marken, "aktion")
		pruef(id4 != "" and id4 != id3, "Z1: nach dem ersten Zeichen zeigt der Punkt das nächste (%s → %s)" % [id3, id4])


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("Spielprüfung-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Spielprüfung-Test: " + str(e))
		print("SCRIPT ERROR: Spielprüfung-Test: %d Fehler" % errs.size())
		quit(1)
# Vorlauf Sim 3.134.0: ausdruecklich mitlaufen lassen (nur auf vor-sim-3134)
