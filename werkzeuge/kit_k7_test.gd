extends SceneTree
## Kapitel 7 ohne Bild, das ganze Tal: die Figur läuft vom Spalt bis zum Rastplatz, macht jede Station (Stufe zu dritt, Trittsteine
## hin und zurück, Ringstein-Rätsel, Efeu, Maggies Bellen, Felsband, Zeichen), beide Spuren jeder Gabelung und alle sechs Nischen
## (mit Foto). Dabei: Lia und Maggie nie im Fels, Lia bleibt nie im Bach stehen und kommt mit, die Kamera nie im Fels, niemand
## kommt über die Wände. Danach die Szenen der Geschichte bis zum Ende (Abschnitt für Abschnitt). Ohne Spielstand,
## nach dem Ende ist das Bergtal wieder da:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . --fixed-fps 30 -s "$PWD/../werkzeuge/kit_k7_test.gd" -- --no-update --no-tour
## Nur Teile: K7_NUR=stufe,steine,ring … (weg, stufe, steine, gabel1, ring, bellen, band, nischen, lia, waende, szenen, geschichte)
## CI: --fixed-fps 30
## Ende: «K7-Test OK» oder «SCRIPT ERROR: K7-Test: …».

const G = preload("res://scripts/kit_k7_gelaende.gd")
const O = preload("res://scripts/kit_k7_orte.gd")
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
	lia_alt = Vector3.INF                                    # (nobody watched)


func tal() -> Vector2:
	return k.par.tal_von(k.figur.pos())


func _bis(cond: Callable, n: int) -> bool:
	for i in range(n):
		if cond.call():
			return true
		await process_frame
	return cond.call()


func geh(p: Vector2, r := 1.0, max_f := 900) -> bool:
	"""walks to a valley point; at an edge it climbs («Hochklettern»), like a player would"""
	var w: Vector3 = k.par.W(k.par.G(p.x, p.y))
	for i in range(max_f):
		if tal().distance_to(p) < r and k.figur.zustand == "boden":
			return true
		if k.phase == "film":
			c({"do": "skip"})
		c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "s": 0.3, "aktion": k.k3.prompt() == "Hochklettern"})
		await process_frame
		_schauen()
	print("     hängt bei ", tal(), " auf dem Weg zu ", p, " D ", G.abstand(tal().x, tal().y), " ", k.figur.zustand, " Höhe ", snappedf(k.bt.V(k.figur.pos()).y, 0.1), " Ziel ", snappedf(G.hoehe(p.x, p.y), 0.1))
	return false


func setz(n, blick := Vector2.INF) -> void:
	var p: Vector2 = O.ort(n) if n is String else n
	var d := {"do": "setzen", "tal": [p.x, p.y]}
	if blick != Vector2.INF:
		d["blick"] = atan2(-(blick.x - p.x), -(blick.y - p.y))
	c(d)
	await _frames(6)
	neu_zaehlen()


func druck(sek := 0.2) -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": sek})
	await _frames(3)


func linie(L: Array, r := 1.3) -> bool:
	for p in L:
		if not await geh(p, r):
			return false
	return true


func strecke(a: String, b: String, schritt := 5) -> Array:
	"""the trail between two anchors"""
	var i0: int = k.k3.naechst_auf(G.pfad, O.ort(a))
	var i1: int = k.k3.naechst_auf(G.pfad, O.ort(b))
	var out := []
	var i := i0
	while i != i1:
		i = mini(i + schritt, i1) if i1 > i0 else maxi(i - schritt, i1)
		out.append(G.pfad[i])
	return out


func an(teil: String) -> bool:
	return nur.is_empty() or teil in nur


var nur: PackedStringArray = []
var t0 := 0
var lia_fels := 0
var lia_bach := 0
var lia_n := 0
var lia_fern := 0
var lia_max := 0.0
var lia_nah := 0
var lia_sprung := 0
var lia_alt := Vector3.INF
var lia_v := 0


func _schauen() -> void:
	if k.phase != "spiel":
		return
	if k.regie.art == "folge" and not k.k3.ring.an:
		var v: Vector3 = k.bt.V(m.view_cam.global_position)
		cam_n += 1
		if v.y < G.hoehe(v.x, v.z) + 0.05:
			cam_fels += 1
			if cam_fels < 4:
				print("     Kamera im Fels bei ", v, " Figur ", tal(), " ", k.figur.zustand, " Blende ", k.regie._blend, " Arm ", k.regie._d)
		if m.view_cam.global_position.distance_to(k.figur.pos() + Vector3(0, 1.5, 0)) < 1.2:
			cam_eng += 1
	if k.hund != null and k.hund.hund.visible and k.hund.modus == "folgen" and not k.k3.bellt._laeuft_hin:
		var h: Vector3 = k.bt.V(k.hund.welt())
		maggie_weg = maxf(maggie_weg, Vector2(h.x, h.z).distance_to(tal()))
		if G.abstand(h.x, h.z) < -0.3:
			maggie_fels += 1
			if maggie_fels < 4:
				print("     Maggie im Fels bei ", h, " Figur ", tal())
	var L = k.k3.lia
	if L.da and L.ok():
		var p: Vector2 = L.pos()
		lia_n += 1
		if G.abstand(p.x, p.y) < 0.0:
			lia_fels += 1
			if lia_fels < 4:
				print("     Lia im Fels bei ", p, " D ", G.abstand(p.x, p.y), " Figur ", tal(), " ", L.info())
		if not L.geht and L._ausweg == Vector2.INF and not L.beschaeftigt() and L.modus == "folgen" and G.bach_bei(p).x < G.BACH_W and not L.frei(p, 0.3) and k.par.ding_bei(L.a.global_position) == "":
			lia_bach += 1
			if lia_bach % 60 == 1:
				print("     Lia steht im Bach bei ", p, " Figur ", tal(), " ", L.info())
		var e := p.distance_to(tal())
		if not L._nische and L.modus == "folgen":
			lia_max = maxf(lia_max, e)
		if e > 14.0 and not L._nische and L.modus == "folgen":
			lia_fern += 1
			if lia_fern % 150 == 1:
				print("     Lia weit weg bei ", p, " Figur ", tal(), " ", L.info())
		if e < 0.45:
			lia_nah += 1
		if lia_alt != Vector3.INF and L.versetzt == lia_v and L.a.global_position.distance_to(lia_alt) > 0.75:
			lia_sprung += 1
			if lia_sprung < 9:
				print("     Lia springt ", L.a.global_position - lia_alt, " m bei ", p, " ", L.info())
		lia_alt = L.a.global_position
		lia_v = L.versetzt


func neu_zaehlen() -> void:
	lia_alt = Vector3.INF


func _lauf() -> void:
	nur = OS.get_environment("K7_NUR").split(",", false)
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _frames(60)
	pruef(7 in KA.kapitel_liste() and KA.naechstes_kapitel(6) == 7 and 7 in KS.KAPITEL, "Kapitel 7 im Menü, «Weiter» nach Kapitel 6")
	var stand := JSON.stringify(KS.stand())
	c({"do": "start", "kapitel": 7, "rolle": "tochter", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"], 6000)
	k = m.kit
	pruef(k.kapitel == 7 and k.par.boden != null and k.par.boden.welt != null, "Kapitel 7 startet, das Tal ist gebaut")
	print("     ", k.par.boden.welt.info(), " ", G.info())
	print("     Stufe ", k.k3.stufe.K)
	c({"do": "frei", "on": true})
	for i in range(5):
		c({"do": "skip"})
		await _frames(4)
	if not k.k3.lia.da:
		c({"do": "k3", "was": "lia", "ort": "spalt"})
	await _frames(5)
	t0 = Time.get_ticks_msec()
	if an("weg"):
		await _weg_1()
	if an("stufe"):
		await _stufe()
	if an("steine"):
		await _steine()
	if an("gabel1"):
		await _gabel1()
	if an("ring"):
		await _ring()
	if an("bellen"):
		await _bellen()
	if an("band"):
		await _band()
	if an("nischen"):
		await _nischen()
	if an("lia"):
		await _lia_test()
	pruef(maggie_fels == 0, "Maggie nie im Fels (%d Bilder), höchstens %.1f m weg" % [maggie_fels, maggie_weg])
	pruef(lia_fels == 0, "Lia nie im Fels (%d von %d Bildern)" % [lia_fels, lia_n])
	pruef(lia_bach < 10, "Lia bleibt nie im Bach stehen (%d Bilder)" % lia_bach)
	pruef(lia_sprung == 0, "Lia springt nie sichtbar von Ort zu Ort (%d)" % lia_sprung)
	pruef(lia_fern < lia_n * 0.12, "Lia kommt mit: höchstens %.1f m weg, weiter als 14 m in %d von %d Bildern, versetzt %d-mal, zu nah %d" % [lia_max, lia_fern, lia_n, k.k3.lia.versetzt, lia_nah])
	pruef(cam_fels == 0, "Kamera nie im Fels (%d von %d Bildern), näher als 1,2 m: %d" % [cam_fels, cam_n, cam_eng])
	if an("waende"):
		await _waende()
	if an("szenen"):
		await _szenen()
	if an("geschichte"):
		await _geschichte()
	pruef(JSON.stringify(KS.stand()) == stand, "Nichts im Spielstand gemerkt")
	c({"do": "stop"})
	await _frames(60)
	pruef(not Bt.aussen_fn.is_valid() and Bt.aussen_rect == Rect2(), "Nach dem Ende gilt wieder das Bergtal")
	print("     Dauer ab Start ", (Time.get_ticks_msec() - t0) / 1000, " s")
	if errs.is_empty():
		print("K7-Test OK")
	else:
		print("SCRIPT ERROR: K7-Test: ", errs)
	quit(0 if errs.is_empty() else 1)


func _zeit(n: String) -> void:
	print("     [", (Time.get_ticks_msec() - t0) / 1000, " s] ", n)


func _weg_1() -> void:
	_zeit("Weg bis zur Stufe")
	await setz("spalt", O.ort("spalt_aus"))
	pruef(await linie(strecke("spalt", "stufe_unten")), "Vom Spalt bis vor die Stufe, bei %s" % str(tal().round()))
	var kein: bool = k.k3.kein_marker()
	k.k3._steh = 25.0
	pruef(kein and not k.k3.kein_marker(), "Der leuchtende Punkt hilft erst nach langem Stehen")


func _stufe() -> void:
	_zeit("Stufe")
	neu_zaehlen()
	var S = k.k3.stufe
	if not S.unten_nah(tal()):
		await setz("stufe_unten", O.ort("stufe"))
		await _frames(20)
	# alone: nobody gets up
	await geh(O.ort("stufe_oben"), 1.0, 120)
	pruef(not S.ist_oben(tal()), "Allein kommt man die Stufe nicht hinauf")
	await geh(S.fuss(1.0), 0.8, 200)
	var ak: Dictionary = k.par.aktion_bei(k.figur.pos())
	pruef(str(ak.get("id", "")) == "raeuberleiter", "Vor der Stufe: «%s»" % str(ak.get("d", {}).get("prompt", "–")))
	await druck()
	pruef(await _warte(func(): return k.erledigt.has("raeuberleiter"), 400) and S.ist_oben(tal()), "Räuberleiter: die Figur ist oben (%s)" % k.figur.zustand)
	pruef(not S.ist_oben(k.k3.lia.pos()), "Lia ist noch unten")
	await _frames(20)
	pruef(str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "maggie_hinauf", "Oben: Maggie hinaufziehen")
	await druck()
	pruef(await _warte(func(): return k.erledigt.has("maggie_hinauf"), 400) and S.ist_oben(k.par.tal_von(k.hund.welt())), "Maggie ist oben")
	await _frames(20)
	pruef(str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "lia_hochziehen", "Oben: Lia die Hand geben")
	await druck()
	pruef(await _warte(func(): return k.erledigt.has("lia_hochziehen"), 400) and S.ist_oben(k.k3.lia.pos()), "Lia ist oben")
	pruef(k.figur.zustand == "boden" and k.k3.lia.modus == "folgen", "Danach geht es normal weiter")


func _warte(cond: Callable, n: int) -> bool:
	for i in range(n):
		if cond.call():
			return true
		await process_frame
		_schauen()
	return cond.call()


func _steine() -> void:
	_zeit("Trittsteine")
	neu_zaehlen()
	if tal().distance_to(O.ort("stufe_oben")) > 15.0:
		await setz("stufe_oben", O.ort("steine_ufer1"))
	pruef(await linie(strecke("stufe_oben", "steine_ufer1")) and await geh(O.ort("steine_ufer1"), 0.7), "Bis zur Furt")
	pruef(await _springen("steine_ufer2", O.reihe("steine")) and not k.merker.has("nass"), "Über die Trittsteine, trocken")
	var zur: Array = O.reihe("steine")
	zur.reverse()
	pruef(await _springen("steine_ufer1", zur) and not k.merker.has("nass"), "Und wieder zurück")
	pruef(await _springen("steine_ufer2", O.reihe("steine")), "Nochmals hinüber")
	await _warte(func(): return false, 120)
	pruef(k.k3.lia.pos().distance_to(tal()) < 9.0 and k.k3.lia.kern.distance_to(O.ort("steine_ufer1")) > 6.0, "Lia ist auch drüben (%.1f m)" % k.k3.lia.pos().distance_to(tal()))
	await setz("steine_ufer2", O.ort("steine_5"))
	var p: Vector2 = O.ort("steine") + Vector2(3.2, -2.0)
	var w: Vector3 = k.par.W(k.par.G(p.x, p.y))
	for i in range(150):
		c({"do": "eingabe", "ziel": [w.x, w.z], "run": false, "s": 0.2})
		await process_frame
		if k.merker.has("nass"):
			break
	await _frames(10)
	pruef(k.merker.has("nass") and G.bach_bei(tal()).x > G.BACH_W, "Daneben: nasse Füsse, zurück ans Ufer (%s)" % str(tal().round()))


func _springen(ziel: String, reihe: Array) -> bool:
	var L := reihe.duplicate()
	L.append(O.ort(ziel))
	for p in L:
		var w: Vector3 = k.par.W(k.par.G(p.x, p.y))
		var da := false
		for i in range(240):
			if tal().distance_to(p) < 0.6 and k.figur.zustand == "boden":
				da = true
				break
			c({"do": "eingabe", "ziel": [w.x, w.z], "sprung": k.figur.zustand == "boden" and i % 24 == 0, "s": 0.1})
			await process_frame
			_schauen()
		if not da:
			print("     Sprung hängt bei ", tal(), " Ziel ", p, " ", k.figur.zustand)
			return false
	return true


func _gabel1() -> void:
	_zeit("Gabelung 1")
	neu_zaehlen()
	if tal().distance_to(O.ort("steine_ufer2")) > 6.0:
		await setz("steine_ufer2", O.ort("nische3"))
	pruef(await linie(strecke("steine_ufer2", "gabel1")), "Von der Furt bis zur Gabelung")
	pruef(await linie(strecke("gabel1", "gabel1_ende")), "Unten am Bach entlang")
	await setz("gabel1", O.ort("band1_1"))
	await _frames(10)
	var ob: PackedVector2Array = k.k3.routen[1]
	var L := [O.ort("band1_1"), O.ort("band1_2"), O.ort("band1_oben")]
	var i0: int = k.k3.naechst_auf(ob, O.ort("band1_oben"))
	for i in range(i0 + 4, ob.size(), 4):
		L.append(ob[i])
	pruef(await linie(L), "Oben über das Band (klettern), am Ende bei %s" % str(tal().round()))
	pruef(tal().distance_to(O.ort("gabel1_ende")) < 8.0, "Beide Wege treffen sich")


func _ring() -> void:
	_zeit("Ringstein")
	neu_zaehlen()
	if tal().distance_to(O.ort("gabel1_ende")) > 15.0:
		await setz("gabel1_ende", G.pfad[k.k3.naechst_auf(G.pfad, O.ort("gabel1_ende")) + 5])
	pruef(await linie(strecke("gabel1_ende", "ring_blick")) and await geh(O.ort("ring_blick"), 1.2), "Bis zum Ringstein")
	# the passage is closed
	await geh(O.ort("durchgang5_aus"), 2.0, 300)
	pruef(tal().distance_to(O.ort("durchgang5_aus")) > 15.0, "Der Durchgang ist noch zu")
	pruef(await geh(O.ort("ring_blick"), 1.2), "Zurück zum Ringstein")
	await _frames(10)
	pruef(str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "ring_schauen", "Aktion am Ringstein")
	await druck()
	var R = k.k3.ring
	pruef(R.an, "Durch das Loch schauen")
	await _frames(30)
	await druck()
	pruef(not R.an and k.figur.zustand == "boden" and k.figur.a.visible, "Jederzeit zurück (Aktion)")
	await druck()
	await _frames(20)
	# wrong side first (nothing fails), then the right one, with the keys (the wish relative to the camera)
	var q0: float = R.q
	var ri: float = R.richtung()
	for i in range(240):
		c({"do": "eingabe", "mv": [0, -ri], "s": 0.2})
		await process_frame
		_schauen()
	pruef(absf(R.q) >= absf(q0) - 0.05 and R.an, "Falsche Seite: nichts geht schief (%.2f → %.2f m)" % [q0, R.q])
	var n := 0
	while R.an and n < 1500:
		n += 1
		if R.t_ein < 0.0:
			c({"do": "eingabe", "mv": [0, ri], "s": 0.2})
		await process_frame
		_schauen()
	pruef(k.erledigt.has("ring_schauen") and absf(R.q) < 0.01, "Gelöst nach %.0f s: alle drei in einer Linie" % (n / 30.0))
	pruef(k.k3.lia.modus == "folgen" and k.figur.zustand == "boden", "Danach geht es normal weiter")
	var dl: Vector2 = (O.ort("durchgang5") - O.ort("ring_blick"))
	pruef(absf(dl.normalized().angle_to(R.d)) < 0.06, "Die Linie zeigt auf den Durchgang (%.1f°)" % rad_to_deg(dl.normalized().angle_to(R.d)))
	pruef(await linie(strecke("ring", "durchgang5"), 2.6), "Bis zum Efeu")
	pruef(str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "efeu", "Aktion am Efeu")
	await druck()
	pruef(await _warte(func(): return k.erledigt.has("efeu"), 90), "Efeu zur Seite")
	pruef(await linie(strecke("durchgang5", "durchgang5_aus")), "Durch den Durchgang")


func _bellen() -> void:
	_zeit("Maggies Bellen")
	neu_zaehlen()
	if tal().distance_to(O.ort("durchgang5_aus")) > 15.0:
		await setz("durchgang5_aus", G.pfad[k.k3.naechst_auf(G.pfad, O.ort("durchgang5_aus")) + 5])
	pruef(await linie(strecke("durchgang5_aus", "gabel2")), "Bis zur zweiten Gabelung")
	# without Maggie: the terrace ends at the ivy
	pruef(await linie(strecke("gabel2", "hochfluh")), "Hinauf auf die Terrasse")
	await geh(O.ort("gabel2_ende"), 2.0, 260)
	pruef(tal().distance_to(O.ort("gabel2_ende")) > 12.0 and str(k.par.aktion_bei(k.figur.pos()).get("id", "")) != "efeu6", "Dort ist noch kein Weg zu sehen")
	pruef(await linie(strecke("hochfluh", "gabel2")), "Zurück zur Gabelung")
	var l2: PackedVector2Array = k.k3.routen[2]
	var L := []
	for i in range(4, l2.size(), 4):
		L.append(l2[i])
	pruef(await linie(L) and await geh(O.ort("gang_vor"), 1.2), "Bis vor den niedrigen Gang")
	await _frames(20)
	pruef(str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "maggie_gang", "Aktion: Maggie, such!")
	await druck()
	pruef(await _warte(func(): return k.erledigt.has("maggie_gang"), 400) and not k.hund.hund.visible, "Maggie ist im Gang")
	var B = k.k3.bellt
	await _warte(func(): return B.bellt >= 2, 200)
	pruef(B.bellt >= 2 and not B._ringe.is_empty(), "Sie bellt, mit Klangringen (%d)" % B.bellt)
	var e: Array = B.anzeige_ort(Vector2(1280, 720))
	pruef(Rect2(0, 0, 1280, 720).has_point(e[0]), "Anzeige im Bild: %s" % str(e[0]))
	var ok: bool = await _ringen_nach()
	pruef(ok, "Den Ringen nach bis zum anderen Ende")
	pruef(k.hund.hund.visible and k.par.tal_von(k.hund.welt()).distance_to(tal()) < 9.0, "Maggie ist wieder da")
	await _frames(30)
	pruef(await linie(strecke("gabel2_ende", "gabel2")), "Durch den Durchgang zurück (Weg offen)")


func _ringen_nach() -> bool:
	"""follow only the rings (like a player without sound)"""
	var B = k.k3.bellt
	for i in range(3600):
		if k.erledigt.has("bellen_folgen"):
			return true
		if str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "efeu6":
			await druck()
			await _warte(func(): return k.erledigt.has("efeu6"), 60)
		var w: Vector3 = B._letzt
		if B.bellt > 0 and tal().distance_to(k.par.tal_von(w)) > 1.5:
			c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "s": 0.2})
		await process_frame
		_schauen()
	print("     Bellen: hängt bei ", tal(), " ", B.info())
	return false


func _band() -> void:
	_zeit("Felsband und Rastplatz")
	neu_zaehlen()
	await setz("gabel2_ende", G.pfad[k.k3.naechst_auf(G.pfad, O.ort("gabel2_ende")) + 5])
	pruef(await linie(strecke("gabel2_ende", "band_1")) and await geh(O.ort("band_1"), 1.0), "Bis vor das Felsband")
	pruef(await linie([O.ort("band_2"), O.ort("band_3"), O.ort("band_oben")], 0.9), "Über die drei Kanten hinauf (%.1f m)" % k.bt.V(k.figur.pos()).y)
	pruef(await linie(strecke("band_oben", "rast")), "Bis zum Rastplatz")
	pruef(await geh(O.ort("zeichen"), 1.2) and str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == "zeichen_rast", "Aktion am Zeichen")
	await druck()
	pruef(k.erledigt.has("zeichen_rast"), "Das Zeichen angesehen")
	await _warte(func(): return false, 90)
	pruef(k.k3.lia.pos().distance_to(tal()) < 12.0 and k.par.tal_von(k.hund.welt()).distance_to(tal()) < 14.0, "Lia (%.1f m) und Maggie (%.1f m) sind auch da" % [k.k3.lia.pos().distance_to(tal()), k.par.tal_von(k.hund.welt()).distance_to(tal())])


func _nischen() -> void:
	_zeit("Nischen")
	for i in range(G.NISCHEN.size()):
		neu_zaehlen()
		var id := "nische%d" % (i + 1)
		var hin := []
		for e in G._linie(G.NISCHEN[i], 2.0):
			hin.append(Vector2(e[0], e[1]))
		hin = hin.filter(func(q): return G.abstand(q.x, q.y) > 0.6 and G.bach_bei(q).x > 1.0)
		await setz(hin[0], hin[1])
		await _frames(15)
		var ok: bool = await linie(hin, 1.5) and await geh(O.ort(id), 1.6)
		c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
		await _warte(func(): return false, 45)
		var draussen: bool = k.k3.lia.pos().distance_to(tal()) > 10.0 and not k.k3.in_nische(k.k3.lia.pos())
		var ak: Dictionary = k.par.aktion_bei(k.figur.pos())
		if str(ak.get("art", "")) == "foto_fund":
			await druck()
		else:
			print("     keine Foto-Aktion bei ", tal(), " ", k.figur.zustand, " ", ak.get("id", "-"), " ", k.k3.info()["klettern"])
		var rueck := hin.duplicate()
		rueck.reverse()
		pruef(ok and await linie(rueck, 1.5) and k.funde.has(id) and draussen, "%s: hinein, Foto, zurück; Lia wartet draussen: %s" % [id, "ja" if draussen else "NEIN"])


func _lia_test() -> void:
	_zeit("Lia")
	# somebody walks straight at her: she steps aside
	await setz(G.pfad[150], G.pfad[156])
	await linie([G.pfad[156], G.pfad[162], G.pfad[168]])
	await _warte(func(): return false, 60)
	var L = k.k3.lia
	var eng := INF
	var w: Vector3 = L.a.global_position                     # (straight on over the place where she stands, 4 m further)
	w += (w - k.figur.pos()).normalized() * 4.0
	for i in range(90):
		c({"do": "eingabe", "ziel": [w.x, w.z], "s": 0.1})
		await process_frame
		_schauen()
		eng = minf(eng, L.pos().distance_to(tal()))
	pruef(eng > 0.45, "Geht man auf Lia zu, tritt sie zur Seite (kleinster Abstand %.2f m)" % eng)
	c({"do": "setzen", "tal": [G.pfad[700].x, G.pfad[700].y]})
	await _frames(4)
	pruef(L.pos().distance_to(tal()) < 9.0, "Nach einem Sprung (Checkpoint) ist sie gleich wieder da (%.1f m)" % L.pos().distance_to(tal()))
	neu_zaehlen()


func _waende() -> void:
	_zeit("Wände")
	G.sperren.clear()
	var raus := 0
	var weit := 0.0
	var n := 0
	for s in range(8, int(G.laenge()) - 4, 34):
		for sd in [-1.0, 1.0]:
			var p: Vector2 = G.pfad[G.naechst(G.punkt(float(s)))]
			var q: Vector2 = G.quer(G.naechst(p)) * sd
			c({"do": "setzen", "tal": [p.x, p.y]})
			await _frames(2)
			var z: Vector2 = p + q * 60.0
			var w: Vector3 = k.par.W(Vector3(z.x, 700, z.y))
			n += 1
			for i in range(110):
				c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "sprung": i % 25 == 20, "aktion": i % 40 == 30, "s": 0.2})
				await process_frame
			var D: float = G.abstand(tal().x, tal().y)
			weit = minf(weit, D)
			var hoch: float = k.bt.V(k.figur.pos()).y - G.boden(tal().x, tal().y)
			if D < -0.4 or hoch > 2.0:
				raus += 1
				print("     über die Wand bei s ", s, " Seite ", sd, " D ", D, " hoch ", hoch)
			if k.phase == "film":
				c({"do": "skip"})
			if k.figur.zustand != "boden":
				k.figur.geh_zu("boden")
	pruef(raus == 0, "Niemand kommt über die Wand (%d Versuche, tiefster Punkt im Fels %.2f m)" % [n, -weit])


func _reise(ziel: Vector2) -> bool:
	"""along the trail to a goal of the story, over the ford and the ledge like a player; ends when the step is done"""
	var hier := [k.szene_i, k.schritt_i]
	var i0: int = k.k3.naechst_auf(G.pfad, tal())
	var i1: int = k.k3.naechst_auf(G.pfad, ziel)
	var L2 := []                                             # a goal in the second lane of the fork: in at its mouth
	for l in [2, 3]:
		var R: PackedVector2Array = k.k3.routen[l]
		var j: int = k.k3.naechst_auf(R, ziel)
		if j > 6 and ziel.distance_to(R[j]) + 3.0 < ziel.distance_to(G.pfad[i1]):
			i1 = k.k3.naechst_auf(G.pfad, R[0])
			for q in range(4, j, 4):
				L2.append(R[q])
			if k.k3.naechst_auf(R, tal()) > 6 and tal().distance_to(R[k.k3.naechst_auf(R, tal())]) < 5.0:
				return await geh(ziel, 1.0)
			break
	var furt: int = k.k3.naechst_auf(G.pfad, O.ort("steine_ufer1"))
	var band: int = k.k3.naechst_auf(G.pfad, O.ort("band_1"))
	var i := i0
	while i < i1:
		var vor := i
		i = mini(i + 5, i1)
		if vor <= furt and i >= furt and k.bt.V(k.figur.pos()).y > 0.0 and tal().distance_to(O.ort("steine_ufer1")) < 12.0:
			if not (await geh(O.ort("steine_ufer1"), 0.7) and await _springen("steine_ufer2", O.reihe("steine"))):
				return false
			i = k.k3.naechst_auf(G.pfad, O.ort("steine_ufer2")) + 3
		elif vor <= band and i >= band and i1 > band + 8:
			for n in ["band_1", "band_2", "band_3", "band_oben"]:
				if not await geh(O.ort(n), 0.9):
					return false
			i = k.k3.naechst_auf(G.pfad, O.ort("band_oben")) + 2
		elif not await geh(G.pfad[i], 1.4):
			return false
		if [k.szene_i, k.schritt_i] != hier:
			return true
	return await linie(L2) and await geh(ziel, 1.0)


func _geschichte() -> void:
	"""the story really played: every goal walked to, every action done, only the films are skipped"""
	_zeit("Geschichte, wirklich gespielt")
	c({"do": "frei", "on": false})
	c({"do": "stop"})
	await _frames(30)
	c({"do": "start", "kapitel": 7, "rolle": "enkelin", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"], 6000)
	k = m.kit
	cam_fels = 0
	lia_fels = 0
	maggie_fels = 0
	lia_bach = 0
	var n := 0
	var ok := true
	while k.phase != "ende" and n < 200 and ok:
		n += 1
		if k.phase == "film":
			await _frames(6)
			c({"do": "skip"})
			await _frames(4)
			continue
		var hier := [k.szene_i, k.schritt_i]
		var b := str(k.schritt.get("bis", ""))
		if b.begins_with("ort:"):
			var t := b.substr(4).split(",")
			ok = await _reise(Vector2(float(t[0]), float(t[1])))
			await _warte(func(): return [k.szene_i, k.schritt_i] != hier or k.phase == "film", 60)
		elif b == "aktion:bellen_folgen":
			ok = await _ringen_nach()
		elif b.begins_with("aktion:"):
			var id := b.substr(7)
			var ak: Dictionary = k.par.aktion(id)
			await _reise(ak["p"])
			await _frames(4)
			if str(k.par.aktion_bei(k.figur.pos()).get("id", "")) != id:
				print("     keine Aktion ", id, " bei ", tal(), ", dort: ", k.par.aktion_bei(k.figur.pos()).get("id", "-"))
				ok = false
				break
			await druck()
			for j in range(900):
				if k.k3.ring.an and k.k3.ring.t_ein < 0.0:
					c({"do": "eingabe", "mv": [0, k.k3.ring.richtung()], "s": 0.2})
				if k.erledigt.has(id):
					break
				await process_frame
				_schauen()
			ok = k.erledigt.has(id)
		await _frames(4)
		if [k.szene_i, k.schritt_i] == hier and k.phase == "spiel":
			ok = false
	pruef(k.phase == "ende" and ok, "Das ganze Kapitel gespielt bis zum Ende (%s Schritt %d %s bei %s)" % [k.k3.szene(), k.schritt_i, str(k.schritt.get("bis", "")), str(tal().round())])
	print("     Geschichte: Kamera im Fels ", cam_fels, " Lia im Fels ", lia_fels, " Maggie im Fels ", maggie_fels, " Lia im Bach ", lia_bach)
	pruef(cam_fels <= 3 and lia_fels == 0 and maggie_fels == 0, "In der Geschichte niemand im Fels")
	pruef(not k.merker.has("nass"), "Trockene Füsse, Abzeichen: %s" % str(k.abzeichen.keys()))


func _szenen() -> void:
	"""the story from the start to the end card: every step done by «next section»"""
	_zeit("Szenen")
	c({"do": "frei", "on": false})
	c({"do": "stop"})
	await _frames(30)
	c({"do": "start", "kapitel": 7, "rolle": "sohn", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"], 6000)
	k = m.kit
	var n := 0
	var letzte := ""
	while k.phase != "ende" and n < 400:
		n += 1
		if k.phase == "film":
			await _frames(3)
			c({"do": "skip"})
		elif k.phase == "spiel":
			var hier := "%s/%d" % [k.k3.szene(), k.schritt_i]
			if hier == letzte:
				await _frames(10)
			letzte = hier
			c({"do": "abschnitt"})
		await _frames(4)
	pruef(k.phase == "ende", "Die Geschichte erreicht das Ende (%d Schritte, zuletzt %s)" % [n, letzte])
	for id in ["raeuberleiter", "maggie_hinauf", "lia_hochziehen", "ring_schauen", "efeu", "maggie_gang", "bellen_folgen", "zeichen_rast"]:
		if not k.erledigt.has(id):
			pruef(false, "Aktion der Geschichte erledigt: " + id)
