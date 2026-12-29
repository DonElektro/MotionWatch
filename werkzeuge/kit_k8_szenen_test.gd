extends SceneTree
## Kapitel 8 ohne Bild: die fünf Action-Szenen (kit_k8_stamm / _rutsche / _maggie / _griffe / _bruecke.gd) im echten Tal. Jede wird
## einmal richtig geschafft (mit Eingaben wie ein Spieler), einmal absichtlich verpatzt (dann steht man am letzten sicheren Ort und
## schafft es im zweiten Anlauf), einmal übersprungen, mittendrin mit «Zum letzten Checkpoint» abgebrochen und im Kindermodus
## einmal vertrödelt. Dabei: die Kamera nie im Fels, Lia und Maggie am Schluss da.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . --fixed-fps 30 -s "$PWD/../werkzeuge/kit_k8_szenen_test.gd" -- --no-update --no-tour
## Nur Teile: K8_NUR=stamm,rutsche,maggie,griffe,bruecke. Braucht Kapitel 8 in KAPITEL_FERTIG oder KAPITEL_PROBE (kit_abenteuer.gd).
## K8_HANDY=1: dasselbe als Handy-Stufe (Lite, Touch).
## «Erstspieler» = jemand mit 0,4 bis 0,8 s Reaktionszeit, der ungenau abspringt: Er soll es höchstens mit einem Sturz schaffen. Wer gar
## nichts tut, soll es NICHT schaffen (sonst wäre es keine Prüfung mehr).
## CI: --fixed-fps 30
## Ende: «K8-Szenen-Test OK» oder «SCRIPT ERROR: K8-Szenen-Test: …».

const DT := 1.0 / 30.0

var O
var errs: Array = []
var m
var k
var nur: PackedStringArray = []
var cam_n := 0
var cam_fels := 0


func _initialize() -> void:
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)
		if k != null and k.k3 != null and not k.k3.szenen.is_empty():
			print("     ", tal(), " ", k.figur.zustand, " ", k.k3.szenen.values().map(func(s): return s.info()), " erledigt ", k.erledigt.keys())


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _ein(e: Dictionary) -> void:
	if e.is_empty():
		return
	var x := e.duplicate()
	x["do"] = "eingabe"
	x["s"] = 0.02
	c(x)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame
		_schauen()


func _bis(cond: Callable, sek: float, ein := {}) -> bool:
	"""plays the input until cond, at most sek of game time"""
	var t0: float = k.uhr
	while k.uhr - t0 < sek:
		if cond.call():
			return true
		_ein(ein)
		await process_frame
		_schauen()
	return cond.call()


func _spiele(sz, steuer: Callable, sek: float) -> float:
	"""plays a scene with steuer(scene) -> input until it no longer runs; the game time it took, −1 = not finished"""
	var t0: float = k.uhr
	while k.uhr - t0 < sek:
		if not sz.laeuft():
			return k.uhr - t0
		_ein(steuer.call(sz))
		await process_frame
		_schauen()
	print("     hängt nach %.0f s: " % sek, sz.info(), " Figur ", k.figur.zustand, " ", tal())
	sz.abbrechen()
	k.figur.geh_zu("boden")
	return -1.0


func _schauen() -> void:
	if k == null or not k.running or k.phase != "spiel" or k.figur == null or not k.figur.ok():
		return
	var cam: Vector3 = m.view_cam.global_position
	cam_n += 1
	if cam.y < float(m.ground_y(cam.x, cam.z)) - 0.02:
		cam_fels += 1
		if cam_fels < 8:
			var s = k.k3.laufende()
			print("     Kamera im Fels ", snappedf(float(m.ground_y(cam.x, cam.z)) - cam.y, 0.01), " m, ", s.info() if s != null else {}, " ", tal())


func spaeter(steuer: Callable, sek: float) -> Callable:
	"""the same player, but he sees everything sek later (the reaction of somebody who plays it for the first time)"""
	var warte := []
	var n := int(sek / DT)
	return func(x) -> Dictionary:
		warte.append(steuer.call(x))
		return warte.pop_front() if warte.size() > n else {"mv": [0.0, 0.0]}


func erstspieler(s, id: String, a: String, b: String, steuer: Callable, laeufe := 3) -> void:
	"""a few runs with slow reactions: at most one fall each, never none of it noticed"""
	var L := []
	for i in range(laeufe):
		var re: float = [0.4, 0.6, 0.8][i % 3]
		var v0: int = s.stuerze
		await neu([id], a, b, id)
		var z := await _spiele(s, spaeter(steuer, re), 120.0)
		L.append([re, snappedf(z, 0.1), s.stuerze - v0])
	pruef(L.all(func(e): return e[1] > 0.0 and e[2] <= 1), "Erstspieler schafft es: [Reaktion, Sekunden, Stürze] %s" % str(L))


func tal() -> Vector2:
	return k.par.tal_von(k.figur.pos())


func bei(n: String, r: float) -> bool:
	return tal().distance_to(O.ort(n)) < r and absf(k.figur.pos().y - k.k3.punkt(n).y) < 1.0


func setz(n: String, blick: String) -> void:
	var p: Vector2 = O.ort(n)
	var b: Vector2 = O.ort(blick)
	c({"do": "setzen", "tal": [p.x, p.y], "blick": atan2(-(b.x - p.x), -(b.y - p.y))})
	await _frames(20)


func neu(ids: Array, n: String, blick: String, starten := "") -> void:
	"""once more: the actions are open again, the figure stands at n"""
	var frei_: bool = k.test_frei
	k.test_frei = false                                      # (nothing starts by itself meanwhile)
	for id in ids:
		k.erledigt.erase(id)
		k.par.erledigt.erase(id)
	await setz(n, blick)
	k.test_frei = frei_
	if starten != "" and k.k3.laufende() == null:
		k.k3._szene_start(starten)


func druck() -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.1})
	await _frames(4)


func hat_knopf(id: String) -> bool:
	return str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == id


func an(teil: String) -> bool:
	return nur.is_empty() or teil in nur


func danach(was: String) -> void:
	"""after a scene: the game goes on normally"""
	await _frames(45)
	var h: Vector2 = k.par.tal_von(k.hund.welt())
	var br: Node3D = k.figur.a.body_root
	pruef(k.k3.laufende() == null and k.figur.zustand == "boden" and k.regie._zl_bis < 0.0 and k.k3.lia.ok()
			and absf(br.rotation.z) < 0.2 and absf(br.rotation.x) < 0.2,
			"%s: danach geht es normal weiter (%s, Lia %.1f m, Maggie %.1f m)" % [was, k.figur.zustand, k.k3.lia.pos().distance_to(tal()), h.distance_to(tal())])


func abbruch(sz, n: String) -> void:
	"""«Zum letzten Checkpoint» in the middle of the scene"""
	pruef(sz.laeuft(), "%s läuft (vor dem Abbruch)" % sz.id)
	k.test_frei = false
	k.checkpoint = k.k3.punkt(n)
	k.figur.zurueck()
	await _frames(40)
	pruef(not sz.laeuft() and k.figur.zustand == "boden", "%s: «Zum letzten Checkpoint» mittendrin bricht sauber ab" % sz.id)
	k.test_frei = true


func sofort(id: String) -> void:
	c({"do": "k3", "was": "sofort", "id": id})
	await _frames(3)


func _lauf() -> void:
	nur = OS.get_environment("K8_NUR").split(",", false)
	O = load("res://scripts/kit_k8_orte.gd")
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	for i in range(60):
		await process_frame
	var handy := OS.get_environment("K8_HANDY") == "1"
	if handy:
		load("res://scripts/quality.gd").set_lite(true)
	c({"do": "start", "kapitel": 8, "rolle": "tochter", "name": "Nina", "touch": handy, "kette": false, "speichern": false})
	for i in range(6000):
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
		await process_frame
	k = m.kit
	pruef(k != null and k.running and k.kapitel == 8 and k.k3 != null, "Kapitel 8 startet")
	if not errs.is_empty():
		_schluss()
		return
	var w = k.k3.welt
	print("     Teile der Welt: ", w.teile.keys() if w != null and w.get("teile") != null else "keine")
	pruef(k.k3.szenen.size() == 5, "Alle fünf Szenen sind geladen: %s" % str(k.k3.szenen.keys()))
	pruef(k.k3.szenen["stamm"].handy() == handy, "Handy-Stufe: %s" % handy)
	c({"do": "frei", "on": true})
	for i in range(5):
		c({"do": "skip"})
		await _frames(4)
	if an("stamm"):
		await _stamm()
	if an("rutsche"):
		await _rutsche()
	if an("maggie"):
		await _maggie()
	if an("griffe"):
		await _griffe()
	if an("bruecke"):
		await _bruecke()
	pruef(cam_fels == 0, "Kamera nie im Fels (%d von %d Bildern)" % [cam_fels, cam_n])
	c({"do": "stop"})
	for i in range(30):
		await process_frame
	pruef(Engine.time_scale == 1.0, "Keine Zeitlupe bleibt stehen")
	_schluss()


func _schluss() -> void:
	if errs.is_empty():
		print("K8-Szenen-Test OK")
	else:
		print("SCRIPT ERROR: K8-Szenen-Test: ", errs)
	quit(0 if errs.is_empty() else 1)


# ---- 3 the trunk ----------------------------------------------------------------------------------------------------------------
func _st_stamm(s) -> Dictionary:
	"""forward; when it turns: hold against it"""
	if s.ph == "dreht":
		return {"mv": [0.0, -signf(s.kipp) if absf(s.kipp) > 0.1 else 0.0]}
	if s.ph == "haengt":
		return {"halten": true}
	return {"mv": [1.0, 0.0]}


func _stamm() -> void:
	print("--- Stamm")
	var s = k.k3.szenen["stamm"]
	await setz("stamm_a", "stamm_b")
	pruef(hat_knopf("stamm"), "Vor dem Stamm gibt es den Knopf")
	await druck()
	pruef(s.laeuft(), "Aktion: die Szene läuft")
	var hoch := [0.0]
	var z := await _spiele(s, func(x):
		if x.ph in ["gehen", "dreht"]:
			hoch[0] = maxf(hoch[0], absf(k.figur.pos().y - x.a0.y))
		return _st_stamm(x), 60.0)
	pruef(z > 0.0 and k.erledigt.has("stamm") and bei("stamm_b", 2.5) and s.stuerze == 0, "Stamm geschafft in %.1f s" % z)
	pruef(s.gedreht == 2 and hoch[0] < 0.03, "Er hat sich zweimal gedreht, die Füsse immer auf dem Stamm (%.2f m)" % hoch[0])
	await danach("Stamm")
	pruef(await _bis(func(): return k.k3.lia.pos().distance_to(O.ort("stamm_b")) < 3.0, 2.5), "Lia kommt rasch nach (%.1f m)" % k.k3.lia.pos().distance_to(O.ort("stamm_b")))
	pruef(await _bis(func(): return k.par.tal_von(k.hund.welt()).distance_to(O.ort("stamm_b")) < 5.0, 5.0), "Maggie auch")
	await neu(["stamm"], "stamm_a", "stamm_b", "stamm")
	var hing := [false]
	z = await _spiele(s, func(x):
		if x.ph == "haengt":
			hing[0] = true
		return {} if x.ph == "dreht" and not hing[0] else _st_stamm(x), 60.0)
	pruef(z > 0.0 and hing[0] and s.stuerze == 0 and k.erledigt.has("stamm"), "Gekippt, festgehalten, hochgezogen, weiter")
	await erstspieler(s, "stamm", "stamm_a", "stamm_b", _st_stamm)
	k.merker.erase("sturz_stamm")
	await neu(["stamm"], "stamm_a", "stamm_b", "stamm")
	z = await _spiele(s, func(x): return {"mv": [1.0, 0.0]} if x.ph == "gehen" else {}, 60.0)
	pruef(z > 0.0 and s.stuerze > 0 and not k.erledigt.has("stamm") and k.merker.has("sturz_stamm") and bei("stamm_a", 2.5), "Losgelassen: nach der Blende wieder am Anfang")
	pruef(s._stamm.global_transform.is_equal_approx(s._tr0), "Der Stamm liegt wieder wie zuvor")
	k.k3._szene_start("stamm")
	z = await _spiele(s, _st_stamm, 60.0)
	pruef(z > 0.0 and k.erledigt.has("stamm"), "Im zweiten Anlauf geschafft")
	await neu(["stamm"], "stamm_a", "stamm_b", "stamm")
	await _bis(func(): return s.u > 2.0, 10.0, {"mv": [1.0, 0.0]})
	await abbruch(s, "stamm_a")
	await sofort("stamm")
	pruef(k.erledigt.has("stamm") and bei("stamm_b", 2.5), "Stamm übersprungen")
	k.kinder = true
	var st0: int = s.stuerze
	await neu(["stamm"], "stamm_a", "stamm_b", "stamm")
	z = await _spiele(s, func(x): return {"mv": [1.0, 0.0]} if x.ph == "gehen" and fmod(k.uhr, 4.0) > 2.0 else {}, 120.0)
	pruef(z > 0.0 and s.stuerze == st0 and k.erledigt.has("stamm"), "Kindermodus: getrödelt und nie gegengehalten, trotzdem drüben (%.0f s)" % z)
	k.kinder = false


# ---- 5 the slide ------------------------------------------------------------------------------------------------------------------
func _st_rutsche(s) -> Dictionary:
	"""a player who looks ahead and steers to the free side"""
	if s.ph != "rutscht":
		return {}
	return {"mv": [0.0, clampf((s.sicher(s.s, s.q, 1.7) - s.q) * 2.5, -1.0, 1.0)]}


func _st_dagegen(s) -> Dictionary:
	"""straight at every rock"""
	if s.ph == "rutscht":
		for f in s.felsen:
			if float(f[0]) > s.s + 0.3:
				return {"mv": [0.0, clampf((float(f[1]) - s.q) * 2.5, -1.0, 1.0)]}
	return {}


func _rutsche() -> void:
	print("--- Rutsche")
	var s = k.k3.szenen["rutsche"]
	s._masse()
	print("     Weg ", snappedf(s.L, 0.1), " m, Höhe ", snappedf(s.pts[0].y - s.pts[-1].y, 0.1), " m, Felsen ", s.felsen.map(func(f): return [snappedf(f[0], 0.1), snappedf(f[1], 0.1)]))
	var platz_ := true
	for f in s.felsen:
		platz_ = platz_ and absf(float(f[1])) < s.BREIT + 0.6 and absf(s.sicher(float(f[0]), 0.0) - float(f[1])) > s.FELS_R + 0.1
	pruef(platz_, "Jeder Felsen liegt im Weg, und neben jedem ist Platz")
	await setz("rutsch_oben", "rutsch_unten")
	pruef(not s.laeuft(), "Vor dem Schritt der Geschichte beginnt nichts")
	var schritt: Dictionary = k.schritt
	k.schritt = {"bis": "aktion:rutsche"}                    # (now it is the turn of the slide)
	pruef(await _bis(func(): return s.laeuft(), 3.0), "Dann beginnt sie von selbst am Rand")
	k.schritt = schritt
	var tiefst := [0.0]
	var z := await _spiele(s, func(x):
		var p: Vector3 = k.figur.pos()
		if x.ph == "rutscht":
			tiefst[0] = maxf(tiefst[0], float(m.ground_y(p.x, p.z)) - p.y)
		return _st_rutsche(x), 60.0)
	pruef(z > 14.0 and z < 21.5 and k.erledigt.has("rutsche") and bei("rutsch_unten", 5.0), "Unten in %.1f s (mit dem Bruch)" % z)
	pruef(s.stoss == 0, "Wer ausweicht, wird nicht getroffen (%d)" % s.stoss)
	pruef(tiefst[0] < s.SITZ + 0.1, "Nie im Boden (%.2f m, sitzend %.2f)" % [tiefst[0], s.SITZ])
	pruef(k.k3.lia.pos().distance_to(tal()) < 6.0, "Lia ist auch unten")
	await danach("Rutsche")
	await neu(["rutsche"], "rutsch_oben", "rutsch_unten", "rutsche")
	var sv: int = s.stuerze
	z = await _spiele(s, func(x): return {} if x.stuerze == sv else _st_rutsche(x), 90.0)
	pruef(z > 0.0 and s.stuerze == sv + 1, "Ohne zu lenken kommt man nicht hinunter")
	await erstspieler(s, "rutsche", "rutsch_oben", "rutsch_unten", _st_rutsche)
	k.merker.erase("sturz")
	var vorher: int = s.stuerze
	await neu(["rutsche"], "rutsch_oben", "rutsch_unten", "rutsche")
	var oben := [false]
	z = await _spiele(s, func(x):
		if x.stuerze > vorher:
			oben[0] = oben[0] or x.ph == "bruch" and tal().distance_to(O.ort("rutsch_oben")) < 3.0
			return _st_rutsche(x)
		return _st_dagegen(x), 90.0)
	pruef(s.stuerze == vorher + 1 and oben[0] and k.merker.has("sturz") and z > 0.0 and k.erledigt.has("rutsche"), "Dreimal angestossen: zurück nach oben, dann geschafft (%.1f s)" % z)
	await neu(["rutsche"], "rutsch_oben", "rutsch_unten", "rutsche")
	await _bis(func(): return s.s > 12.0, 10.0)
	await abbruch(s, "gabel1_ende")
	await sofort("rutsche")
	pruef(k.erledigt.has("rutsche") and bei("rutsch_unten", 5.0) and not s.laeuft(), "Rutsche übersprungen")
	k.kinder = true
	vorher = s.stuerze
	await neu(["rutsche"], "rutsch_oben", "rutsch_unten", "rutsche")
	z = await _spiele(s, func(_x): return {}, 60.0)
	pruef(z > 0.0 and s.stoss == 0 and s.stuerze == vorher and k.erledigt.has("rutsche"), "Kindermodus: ohne zu lenken heil unten (%.1f s)" % z)
	k.kinder = false


# ---- 6 Maggie ------------------------------------------------------------------------------------------------------------------------
func _st_maggie(s, rennen := false) -> Dictionary:
	if s.ph == "hinauf":
		var auf: Vector2 = O.ort("band_auf")
		var zu: Vector2 = O.ort("band_zu")
		var zp := Vector2(zu.x + 0.6, auf.y) if tal().x < zu.x - 0.2 else zu   # straight over the three edges, then along
		var w: Vector3 = k.k3.punkt(zp)
		return {"ziel": [w.x, w.z], "aktion": s.prompt() == "Hochklettern"}
	if s.ph == "naehern":
		return {"aktion": true} if s.prompt() == "Maggie beruhigen" else {"mv": [1.0, 0.0], "run": rennen}
	return {}


func _maggie() -> void:
	print("--- Maggie")
	var s = k.k3.szenen["maggie"]
	var ids := ["maggie_hinauf", "maggie_beruhigen"]
	s.vorbereiten()
	var sitz: Vector3 = k.hund.welt()
	pruef(k.par.tal_von(sitz).distance_to(O.ort("band_maggie")) < 0.5 and sitz.y > k.k3.punkt("band_auf").y + 3.5, "Maggie sitzt oben auf dem Band (%.1f m über dem Weg)" % (sitz.y - k.k3.punkt("band_auf").y))
	await setz("band_auf", "band_zu")
	pruef(hat_knopf("maggie_hinauf"), "Unten gibt es den Knopf")
	await druck()
	pruef(s.laeuft() and s.ph == "hinauf", "Aktion: die Szene läuft")
	var tiefst := [0.0]
	var hoehe := func(x):
		if x.ph in ["hinauf", "naehern", "beruhigen"]:
			tiefst[0] = minf(tiefst[0], k.hund.welt().y - sitz.y)
	var z := await _spiele(s, func(x):
		hoehe.call(x)
		return _st_maggie(x), 90.0)
	pruef(z > 0.0 and k.erledigt.has("maggie_hinauf") and k.erledigt.has("maggie_beruhigen") and s.schrecke == 0, "Hinauf, leise genähert, beruhigt, gefangen (%.1f s)" % z)
	pruef(k.par.tal_von(k.hund.welt()).distance_to(O.ort("band_lia")) < 3.5 and k.hund.welt().y < sitz.y - 3.0 and k.k3.lia.pos().distance_to(O.ort("band_lia")) < 4.0, "Maggie ist unten bei Lia")
	await danach("Maggie")
	await neu(ids, "band_auf", "band_zu", "maggie_hinauf")
	var weit := [0]
	var t_ := [0.0]
	z = await _spiele(s, func(x):
		hoehe.call(x)
		weit[0] = maxi(weit[0], x.zurueckgewichen)
		if x.ph == "naehern":
			t_[0] += DT
		return _st_maggie(x, t_[0] < 16.0), 120.0)
	pruef(z > 0.0 and s.schrecke >= 2 and weit[0] >= 1 and k.erledigt.has("maggie_beruhigen"), "Gerannt: %d-mal erschrocken, %d Schritte zurück, danach leise geschafft" % [s.schrecke, weit[0]])
	pruef(tiefst[0] > -0.3, "Maggie fällt nie (tiefster Stand %.2f m)" % tiefst[0])
	await neu(ids, "band_auf", "band_zu", "maggie_hinauf")
	var t0: float = k.uhr
	while k.uhr - t0 < 40.0 and not (s.ph == "naehern" and s.u > 2.0):
		_ein(_st_maggie(s))
		await process_frame
		_schauen()
	await abbruch(s, "band_auf")
	pruef(absf(k.hund.welt().y - sitz.y) < 0.4, "Maggie sitzt noch oben")
	await neu(ids, "band_auf", "band_zu")
	await sofort("maggie_hinauf")
	pruef(k.erledigt.has("maggie_hinauf") and not k.erledigt.has("maggie_beruhigen") and bei("band_zu", 2.0), "Hinaufklettern übersprungen")
	await sofort("maggie_beruhigen")
	pruef(k.erledigt.has("maggie_beruhigen") and k.hund.welt().y < sitz.y - 3.0, "Beruhigen übersprungen")
	k.kinder = true
	await neu(ids, "band_auf", "band_zu", "maggie_hinauf")
	z = await _spiele(s, func(x): return {} if fmod(k.uhr, 5.0) < 2.5 else _st_maggie(x, true), 150.0)
	pruef(z > 0.0 and s.schrecke == 0 and k.erledigt.has("maggie_beruhigen"), "Kindermodus: getrödelt und gerannt, sie erschrickt nicht (%.0f s)" % z)
	k.kinder = false


# ---- 8 the wall ------------------------------------------------------------------------------------------------------------------------
func _griffe() -> void:
	print("--- Griffe")
	var s = k.k3.szenen["griffe"]
	await setz("griffe_unten", "griffe_oben")
	pruef(hat_knopf("griffe"), "Unten gibt es den Knopf")
	await druck()
	pruef(s.laeuft(), "Aktion: die Szene läuft")
	var fuss := [0.0, 0.0, 0]
	var z := await _spiele(s, func(x):
		if x.ph == "wand" and x.x >= 1.0 and x._ik.has("f0"):
			for i in range(2):
				var f: Vector3 = x._ik["f%d" % i]
				if not x.sicher() and f.y > x._fuss.y + 0.05:
					fuss[0] = maxf(fuss[0], x._wand_ab(f + Vector3(0, 0.02, 0)))
				fuss[1] = maxf(fuss[1], (k.figur.a.legs[i][0] as Node3D).global_position.distance_to(f))
			fuss[2] += 1
		return {"mv": [1.0, 0.0]}, 60.0)
	pruef(s.gerutscht == 2, "Zwei Griffe trügen: abgerutscht und nachgefasst")
	pruef(z > 0.0 and k.erledigt.has("griffe") and bei("griffe_oben", 2.5) and s.stuerze == 0, "Wand geschafft in %.1f s" % z)
	pruef(fuss[2] > 5 and fuss[0] < 0.25 and fuss[1] < 1.0, "Die Füsse immer an der Wand (Abstand %.2f m, Bein %.2f m)" % [fuss[0], fuss[1]])
	await danach("Griffe")
	await neu(["griffe"], "griffe_unten", "griffe_oben", "griffe")
	var w := [0.0]
	z = await _spiele(s, func(x):
		w[0] = w[0] + DT if x.x >= 1.0 else 0.0
		return {"mv": [1.0, 0.0]} if w[0] > 1.0 or not x.ph in ["wand", "rutscht"] or x.ph == "rutscht" and x.t > 0.6 else {}, 90.0)
	pruef(z > 0.0 and s.stuerze == 0 and k.erledigt.has("griffe"), "Mit 1 s Bedenkzeit an jedem Griff auch (%.1f s)" % z)
	await neu(["griffe"], "griffe_unten", "griffe_oben", "griffe")
	z = await _spiele(s, func(_x): return {}, 30.0)
	pruef(z > 0.0 and s.stuerze == 1 and s.rast == 0 and bei("griffe_unten", 2.0) and k.merker.has("sturz_griffe"), "Am ersten Griff gewartet: zurück an den Fuss der Wand")
	k.k3._szene_start("griffe")
	var stand := [0]
	z = await _spiele(s, func(x):
		if x.stuerze == 2 and x._blende < 0.0 and stand[0] == 0:
			stand[0] = x.i
		return {} if stand[0] == 0 and x.i == 5 else {"mv": [1.0, 0.0]}, 90.0)
	pruef(z > 0.0 and s.stuerze == 2 and stand[0] == 3 and k.erledigt.has("griffe"), "Am fünften gewartet: weiter vom ersten Absatz (Griff %d), dann geschafft" % stand[0])
	await neu(["griffe"], "griffe_unten", "griffe_oben", "griffe")
	await _bis(func(): return s.i == 3 and s.x > 0.3, 15.0, {"mv": [1.0, 0.0]})
	await _bis(func(): return false, 8.0)
	pruef(s.laeuft() and s.i == 3 and s.ph == "wand", "Auf dem Absatz hält es, so lange man will")
	await abbruch(s, "griffe_unten")
	await sofort("griffe")
	pruef(k.erledigt.has("griffe") and bei("griffe_oben", 2.0), "Griffe übersprungen")
	k.kinder = true
	var st0: int = s.stuerze
	await neu(["griffe"], "griffe_unten", "griffe_oben", "griffe")
	z = await _spiele(s, func(_x): return {"sprung": true} if fmod(k.uhr, 5.0) > 4.9 else {}, 150.0)
	pruef(z > 0.0 and s.stuerze == st0 and k.erledigt.has("griffe"), "Kindermodus: 5 s Pause an jedem Griff, trotzdem oben (%.0f s)" % z)
	k.kinder = false


# ---- 9 the bridge ------------------------------------------------------------------------------------------------------------------------
func _st_bruecke(s, ab := 1.0) -> Dictionary:
	"""runs, jumps ab m before each gap, pulls up"""
	if s.ph == "haengt":
		return {"halten": true}
	var e := {"mv": [1.0, 0.0], "run": true}
	if s.ph == "rennt" and s.ende_ab(s.s - 0.4) - s.s < ab:
		e["sprung"] = true
	return e


func _bruecke() -> void:
	print("--- Brücke")
	var s = k.k3.szenen["bruecke"]
	await setz("bruecke_a", "bruecke_b")
	pruef(hat_knopf("bruecke"), "Vor der Brücke gibt es den Knopf")
	await druck()
	pruef(s.laeuft() and s._lia_ist_da(), "Sie beginnt, Lia und Maggie stehen schon drüben")
	print("     Länge ", snappedf(s.L, 0.1), " m, Kante drüben bei ", snappedf(s.s_griff, 0.1), " m, Segment ", snappedf(s.seg, 0.01), " m")
	var e := [INF, 0.0, false, 0]                            # nearest / farthest the breaking was, Lia has the hand, jumps
	var phasen := {}
	var z := await _spiele(s, func(x):
		phasen[x.ph] = true
		if x.ph in ["rennt", "luft"]:
			e[0] = minf(e[0], x.s - x.front)
			e[1] = maxf(e[1], x.s - x.front)
		if x.ph == "haengt":
			e[2] = e[2] or x._hand >= 1.0
		e[3] = maxi(e[3], x._gesprungen)
		return _st_bruecke(x), 60.0)
	pruef(z > 0.0 and k.erledigt.has("bruecke") and s.stuerze == 0 and bei("bruecke_griff", 2.5), "Brücke geschafft in %.1f s, der Einsturz war %.1f bis %.1f m hinter einem" % [z, e[0], e[1]])
	pruef(e[3] == 3 and phasen.has("letzter") and phasen.has("haengt") and e[2], "Zwei Lücken, der letzte Sprung reicht nicht, Lia hat die Hand")
	pruef(s.hat.count(true) == 0, "Die ganze Brücke ist weg")
	pruef(k.k3.lia.pos().distance_to(tal()) < 5.0, "Lia steht drüben (%.1f m)" % k.k3.lia.pos().distance_to(tal()))
	await danach("Brücke")
	var L := []
	for re in [0.4, 0.6, 0.8]:                               # he knows his reaction, but is up to 0.2 s off; and presses twice
		var v1: int = s.stuerze
		var ab := []
		for i in range(60):
			ab.append(re * s.TEMPO + 1.0 + randf_range(-0.9, 0.9))
		await neu(["bruecke"], "bruecke_a", "bruecke_b", "bruecke")
		z = await _spiele(s, spaeter(func(x): return _st_bruecke(x, ab[(x._gesprungen + 4 * x.stuerze) % 60]), re), 120.0)
		L.append([re, snappedf(z, 0.1), s.stuerze - v1])
	pruef(L.all(func(e2): return e2[1] > 0.0 and e2[2] <= 1), "Erstspieler schafft es: [Reaktion, Sekunden, Stürze] %s" % str(L))
	for ab in [2.2, 0.15]:
		var vor0: int = s.stuerze
		await neu(["bruecke"], "bruecke_a", "bruecke_b", "bruecke")
		z = await _spiele(s, func(x): return _st_bruecke(x, ab), 60.0)
		pruef(z > 0.0 and s.stuerze == vor0 and k.erledigt.has("bruecke"), "Absprung %.2f m vor der Lücke reicht auch" % ab)
	k.merker.erase("sturz_bruecke")
	var v0: int = s.stuerze
	await neu(["bruecke"], "bruecke_a", "bruecke_b", "bruecke")
	var ganz := [0]
	z = await _spiele(s, func(x):
		if x._blende < 0.0 and x.ph == "hinaus" and x.stuerze == v0 + ganz[0] + 1 and x.s < 0.5 and x.hat.count(true) == x.n:
			ganz[0] += 1
		if x.stuerze == v0:                                   # stops as soon as it breaks
			return {"mv": [1.0, 0.0], "run": true} if x.ph == "hinaus" else {}
		if x.stuerze == v0 + 1:                               # runs, never jumps
			return {"mv": [1.0, 0.0], "run": true}
		return _st_bruecke(x), 90.0)
	pruef(s.stuerze == v0 + 2 and ganz[0] == 2 and k.merker.has("sturz_bruecke"), "Stehen geblieben, dann nicht gesprungen: beide Male zurück vor die ganze Brücke (%d, %d)" % [s.stuerze - v0, ganz[0]])
	pruef(z > 0.0 and k.erledigt.has("bruecke"), "Danach geschafft")
	await neu(["bruecke"], "bruecke_a", "bruecke_b", "bruecke")
	await _bis(func(): return s.ph == "rennt" and s.s > 8.0, 15.0, {"mv": [1.0, 0.0], "run": true})
	await abbruch(s, "griffe_oben")
	pruef(s.hat.count(true) == s.n, "Nach dem Abbruch steht die Brücke wieder")
	await sofort("bruecke")
	pruef(k.erledigt.has("bruecke") and bei("bruecke_b", 2.5), "Brücke übersprungen")
	k.kinder = true
	v0 = s.stuerze
	await neu(["bruecke"], "bruecke_a", "bruecke_b", "bruecke")
	z = await _spiele(s, func(x): return {"mv": [1.0, 0.0]} if fmod(k.uhr, 4.0) > 2.0 and x.ph != "haengt" else {}, 150.0)
	pruef(z > 0.0 and s.stuerze == v0 and k.erledigt.has("bruecke"), "Kindermodus: immer wieder stehen geblieben, nie gesprungen, trotzdem drüben (%.0f s)" % z)
	k.kinder = false
