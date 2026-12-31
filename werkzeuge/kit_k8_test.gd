extends SceneTree
## Kapitel 8 ohne Bild, das ganze Tal: die Figur läuft vom Rastplatz bis zur uralten Höhle, macht jede Station, geht beide Spuren
## jeder Gabelung und in alle sieben Nischen (mit Foto). Dabei: Lia und Maggie nie im Fels, Lia kommt mit und steht nie vor der
## Kamera, die Kamera nie im Fels, niemand kommt über die Wände, ein Sturz führt zum letzten Checkpoint. Danach die Geschichte:
## Abschnitt für Abschnitt übersprungen («szenen») und wirklich gespielt («geschichte»). Ohne Spielstand, nach dem Ende ist das
## Bergtal wieder da:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . --fixed-fps 30 -s "$PWD/../werkzeuge/kit_k8_test.gd" -- --no-update --no-tour
## Nur Teile (jeder unter 10 Minuten): K8_NUR=weg,gabel1 … Namen: start, weg, gabel1, gabel2, ritz, sturz, nischen, lia, waende,
## szenen, geschichte. Ohne K8_NUR läuft hier das Tal (start bis waende), die Geschichte (szenen, geschichte) in kit_k8_geschichte_test.gd:
## Zusammen brauchten sie 13 bis 14 Minuten, unter Last mehr als die Grenze von 15 (31.12.2026).
## CI: --fixed-fps 30
## Ende: «K8-Test OK» oder «SCRIPT ERROR: K8-Test: …».
## Die Mechanik der fünf Szenen im Einzelnen (Fehler, Kindermodus, Handy) prüft kit_k8_szenen_test.gd.

const G = preload("res://scripts/kit_k8_gelaende.gd")
const O = preload("res://scripts/kit_k8_orte.gd")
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
		if k.k3.laufende() != null:                          # (a scene has begun: it has the figure)
			return true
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
	return teil in nur


var ab_werk := "start,weg,gabel1,gabel2,ritz,sturz,nischen,lia,waende"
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
var steht := 0
var lia_steht := 0
var lia_kam := 0


func _schauen() -> void:
	if k.phase != "spiel":
		return
	if k.regie.art == "folge" and not k.k3.ritz.an and k.k3.laufende() == null:
		var v: Vector3 = k.bt.V(m.view_cam.global_position)
		cam_n += 1
		if v.y < G.hoehe(v.x, v.z) + 0.05 or v.y > G.decke(v.x, v.z):   # (in the caves: nor in their roof)
			cam_fels += 1
			if cam_fels < 4:
				print("     Kamera im Fels bei ", v, " Figur ", tal(), " ", k.figur.zustand, " Blende ", k.regie._blend, " Arm ", k.regie._d)
		if m.view_cam.global_position.distance_to(k.figur.pos() + Vector3(0, 1.5, 0)) < 1.2:
			cam_eng += 1
	if k.hund != null and k.hund.hund.visible and k.hund.modus == "folgen" and k.k3.laufende() == null:
		var h: Vector3 = k.bt.V(k.hund.welt())
		maggie_weg = maxf(maggie_weg, Vector2(h.x, h.z).distance_to(tal()))
		if G.abstand(h.x, h.z) < -0.3:
			maggie_fels += 1
			if maggie_fels < 4:
				print("     Maggie im Fels bei ", h, " Figur ", tal())
	var L = k.k3.lia
	if L.da and L.ok() and L.modus == "folgen" and k.k3.laufende() == null:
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
		# (known weakness of Kapitel 7: she stood right at the camera when one stopped)
		steht = steht + 1 if float(k.figur.a.cur_speed) < 0.2 and k.regie.art == "folge" else 0
		if steht > 75:
			lia_steht += 1
			var kd: float = L.a.global_position.distance_to(m.view_cam.global_position - Vector3(0, 1.0, 0))
			if kd < 1.6:
				lia_kam += 1
				if lia_kam % 60 == 1:
					print("     Lia nah an der Kamera (%.2f m) bei " % kd, p, " Figur ", tal(), " ", L.info())
		if lia_alt != Vector3.INF and L.versetzt == lia_v and L.a.global_position.distance_to(lia_alt) > 0.75:
			lia_sprung += 1
			if lia_sprung < 9:
				print("     Lia springt ", L.a.global_position - lia_alt, " m bei ", p, " ", L.info())
		lia_alt = L.a.global_position
		lia_v = L.versetzt


func neu_zaehlen() -> void:
	lia_alt = Vector3.INF


func _starte(rolle: String) -> void:
	c({"do": "start", "kapitel": 8, "rolle": rolle, "name": "Nina", "touch": false, "kette": false, "speichern": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"], 9000)
	k = m.kit


func _lauf() -> void:
	nur = (OS.get_environment("K8_NUR") if OS.get_environment("K8_NUR") != "" else ab_werk).split(",", false)
	print("Teile: ", nur)
	if not (8 in KA.KAPITEL_PROBE or 8 in KA.KAPITEL_FERTIG):
		print("SCRIPT ERROR: K8-Test: Kapitel 8 ist in kit_abenteuer.gd weder in KAPITEL_PROBE noch in KAPITEL_FERTIG")
		quit(1)
		return
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _frames(60)
	var stand := JSON.stringify(KS.stand())
	await _starte("tochter")
	pruef(k.kapitel == 8 and k.par.boden != null and k.par.boden.welt != null, "Kapitel 8 startet, das Tal ist gebaut")
	print("     ", k.par.boden.welt.info(), " ", G.info())
	print("     Szenen da: ", k.k3.szenen.keys())
	pruef(k.k3.szenen.size() == 5, "Alle fünf Szenen sind da")
	c({"do": "frei", "on": true})
	for i in range(5):
		c({"do": "skip"})
		await _frames(4)
	if not k.k3.lia.da:
		c({"do": "k3", "was": "lia", "ort": "rast"})
	await _frames(5)
	t0 = Time.get_ticks_msec()
	if an("start"):
		await _start_test()
	if an("weg"):
		await _weg()
	if an("gabel1"):
		await _gabel(1, "gabel1", "gabel1_ende", ["Wiese / Weg", "Höhle / zweite Spur"])
	if an("gabel2"):
		await _gabel(2, "gabel2", "gabel2_ende", ["erste Spur", "zweite Spur"])
	if an("ritz"):
		await _ritz()
	if an("sturz"):
		await _sturz()
	if an("nischen"):
		await _nischen()
	if an("lia"):
		await _lia_test()
	_zaehler("Beim Laufen")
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
	pruef(G.sperren.is_empty(), "Keine Sperre bleibt zurück")
	print("     Dauer ab Start ", (Time.get_ticks_msec() - t0) / 1000, " s")
	if errs.is_empty():
		print("K8-Test OK")
	else:
		print("SCRIPT ERROR: K8-Test: ", errs)
	quit(0 if errs.is_empty() else 1)


func _zaehler(wo: String) -> void:
	"""what _schauen() has counted since the last time"""
	pruef(maggie_fels == 0, "%s: Maggie nie im Fels (%d Bilder), höchstens %.1f m weg" % [wo, maggie_fels, maggie_weg])
	pruef(lia_fels == 0, "%s: Lia nie im Fels (%d von %d Bildern)" % [wo, lia_fels, lia_n])
	pruef(lia_bach < 10, "%s: Lia bleibt nie im Bach stehen (%d Bilder)" % [wo, lia_bach])
	pruef(lia_sprung == 0, "%s: Lia springt nie sichtbar von Ort zu Ort (%d)" % [wo, lia_sprung])
	pruef(lia_fern <= lia_n * 0.12, "%s: Lia kommt mit: höchstens %.1f m weg, weiter als 14 m in %d von %d Bildern, versetzt %d-mal, zu nah %d" % [wo, lia_max, lia_fern, lia_n, k.k3.lia.versetzt, lia_nah])
	pruef(lia_kam <= lia_steht * 0.02, "%s: Lia steht nicht vor der Kamera (%d von %d Bildern im Stehen)" % [wo, lia_kam, lia_steht])
	pruef(cam_fels == 0, "%s: Kamera nie im Fels (%d von %d Bildern), näher als 1,2 m: %d" % [wo, cam_fels, cam_n, cam_eng])
	for n in ["maggie_fels", "lia_fels", "lia_bach", "lia_sprung", "lia_fern", "lia_n", "lia_kam", "lia_steht", "lia_nah", "cam_fels", "cam_n", "cam_eng"]:
		set(n, 0)
	maggie_weg = 0.0
	lia_max = 0.0


func _zeit(n: String) -> void:
	print("     [", (Time.get_ticks_msec() - t0) / 1000, " s] ", n)


func _warte(cond: Callable, n: int) -> bool:
	for i in range(n):
		if cond.call():
			return true
		await process_frame
		_schauen()
	return cond.call()


func _aktion_da(id: String) -> bool:
	return str(k.par.aktion_bei(k.figur.pos()).get("id", "")) == id


func _tun(id: String, frames := 120) -> bool:
	"""at its place: the button offers this action, press it, it is done"""
	await _frames(4)
	if not _aktion_da(id):
		print("     keine Aktion ", id, " bei ", tal(), ", dort: ", k.par.aktion_bei(k.figur.pos()).get("id", "-"), " ", k.figur.zustand)
		return false
	await druck()
	return await _warte(func(): return k.erledigt.has(id), frames)


func _start_test() -> void:
	_zeit("Anfang")
	await setz("rast", O.ort("zeichen"))
	pruef(await geh(O.ort("zeichen"), 1.2) and await _tun("zeichen_rast"), "Das Zeichen am Rastplatz angesehen")
	k.k3._steh = 0.0
	var kein: bool = k.k3.kein_marker()
	k.k3._steh = 25.0
	pruef(kein and not k.k3.kein_marker(), "Der leuchtende Punkt hilft erst nach langem Stehen")
	k.k3._steh = 0.0
	await setz("mauern", O.ort("mauer_zeichen"))
	pruef(await geh(O.ort("mauer_zeichen"), 1.2) and await _tun("mauer_zeichen"), "Das Ritzzeichen an den Mauern angesehen")
	var ids: Array = k.daten.SZENEN.map(func(s): return str(s["id"]))
	pruef(ids.all(func(i): return k.daten.ZEITEN.has(i)), "Jede Szene hat ihre Tageszeit")
	var cp_ok := true
	for id in k.daten.CHECKPOINTS:
		var p := Vector2(k.daten.CHECKPOINTS[id][0], k.daten.CHECKPOINTS[id][1])
		if G.abstand(p.x, p.y) < 0.35:
			cp_ok = false
			print("     Checkpoint im Fels: ", id, " ", p)
	pruef(cp_ok, "Alle %d Checkpoints stehen frei" % k.daten.CHECKPOINTS.size())
	var da := true
	for s in k.daten.SZENEN:
		for st in s["schritte"]:
			if st.has("checkpoint") and not k.daten.CHECKPOINTS.has(str(st["checkpoint"])):
				da = false
				print("     Checkpoint fehlt: ", st["checkpoint"])
			var b := str(st.get("bis", ""))
			if b.begins_with("aktion:") and k.par.aktion(b.substr(7)).is_empty():
				da = false
				print("     Aktion fehlt: ", b)
	pruef(da, "Jeder Schritt der Geschichte hat seinen Checkpoint / seine Aktion")


# the pieces of the trail one simply walks (the scenes lie between them)
const STRECKEN := [["rast", "stamm_a"], ["stamm_b", "gabel1"], ["gabel1_ende", "rutsch_oben"], ["rutsch_unten", "gabel2"],
	["ritz_tor_aus", "griffe_unten"], ["griffe_oben", "bruecke_a"], ["bruecke_b", "wandkarte"]]


func _weg() -> void:
	for e in STRECKEN:
		_zeit("Weg %s → %s" % e)
		var L := strecke(e[0], e[1])
		await setz(e[0], L[mini(1, L.size() - 1)])
		await _frames(20)
		var ok: bool = await linie(L) and await geh(O.ort(e[1]), 1.5)
		pruef(ok, "%s → %s, am Ende bei %s" % [e[0], e[1], str(tal().round())])
		await _warte(func(): return false, 120)               # (stop: where does Lia stand?)
		pruef(k.k3.lia.pos().distance_to(tal()) < 12.0 and k.par.tal_von(k.hund.welt()).distance_to(tal()) < 14.0,
			"   Lia (%.1f m) und Maggie (%.1f m) sind auch da" % [k.k3.lia.pos().distance_to(tal()), k.par.tal_von(k.hund.welt()).distance_to(tal())])


func _gabel(r: int, von: String, bis: String, namen: Array) -> void:
	_zeit("Gabelung %d" % r)
	var W := strecke(von, bis)
	await setz(von, W[mini(1, W.size() - 1)])
	await _frames(20)
	pruef(await linie(W) and await geh(O.ort(bis), 2.0), "Gabelung %d, %s: bis «%s»" % [r, namen[0], bis])
	var R: PackedVector2Array = k.k3.routen[r]
	var L := []
	for i in range(4, R.size(), 4):
		L.append(R[i])
	L.append(O.ort(bis))
	await setz(von, R[3])
	await _frames(20)
	var hoehle := 0
	var ok := true
	for p in L:
		ok = await geh(p, 1.4)
		if k.k3.in_hoehle(tal()):
			hoehle += 1
			if not k.lampe_an:
				hoehle -= 1000
		if not ok:
			break
	pruef(ok, "Gabelung %d, %s: bis «%s», bei %s" % [r, namen[1], bis, str(tal().round())])
	if r == 1:
		pruef(hoehle > 3, "In der Höhle geht die Lampe von selbst an (%d Punkte)" % hoehle)
		await _frames(5)
		pruef(not k.lampe_an, "Draussen ist sie wieder aus")


func _ritz_weg(spur: int) -> Array:
	"""the way from ritz_1 to the gate on one of the lanes, reading what lies there"""
	var out := []
	await setz("ritz_1", O.ort("gabel2"))
	if await geh(O.ort("ritz_1"), 1.2) and await _tun("ritz_1"):
		out.append(1)
	var L := []
	if spur == 0:
		L = strecke("gabel2", "gabel2_ende", 4)
	else:
		var R: PackedVector2Array = k.k3.routen[2]
		for i in range(4, R.size(), 4):
			L.append(R[i])
	var bei := 0
	for i in range(L.size()):
		if L[i].distance_to(O.ort("ritz_2")) < L[bei].distance_to(O.ort("ritz_2")):
			bei = i
	for i in range(L.size()):
		if not await geh(L[i], 1.4):
			return out
		if i == bei:
			if await geh(O.ort("ritz_2"), 1.3) and await _tun("ritz_2"):
				out.append(2)
			await geh(L[i], 1.4)
	if await geh(O.ort("ritz_3"), 1.3) and await _tun("ritz_3"):
		out.append(3)
	return out


func _ritz_neu() -> void:
	var R = k.k3.ritz
	R.zeigt = R.START.duplicate()
	R._stellen()
	R.geloest = false
	R.gelesen.clear()
	R._tor_offen(0.0)
	R._tor_sperre(true)
	for id in ["ritz_1", "ritz_2", "ritz_3", "ritz_tor"]:
		k.erledigt.erase(id)
		k.par.erledigt.erase(id)


func _ritz() -> void:
	for spur in [1, 0]:
		_zeit("Rätsel, Spur %d" % spur)
		_ritz_neu()
		var g: Array = await _ritz_weg(spur)
		pruef(g == [1, 2, 3] and k.k3.ritz.gelesen.size() == 3, "Spur %d der Gabelung: alle drei Zeichen gefunden %s" % [spur, str(g)])
	var R = k.k3.ritz
	pruef(await geh(R._steh, 1.0), "Bis vor die Drehsteine")
	# the gate is closed
	await geh(O.ort("ritz_tor_aus"), 2.0, 200)
	var hin: Vector3 = k.par.W(k.par.G(O.ort("ritz_tor_aus").x, O.ort("ritz_tor_aus").y))
	for i in range(150):                                      # nor by jumping or climbing
		c({"do": "eingabe", "ziel": [hin.x, hin.z], "run": true, "sprung": i % 25 == 20, "aktion": i % 40 == 30, "s": 0.2})
		await process_frame
		_schauen()
	c({"do": "eingabe", "mv": [0, 0], "s": 0.05})
	await _warte(func(): return false, 30)
	pruef(k.figur.zustand == "boden" and G.hoehe(tal().x, tal().y) - G.boden(tal().x, tal().y) < 0.55, "Vom Fuss der Wand rutscht man wieder herunter (%.2f m über dem Boden)" % (G.hoehe(tal().x, tal().y) - G.boden(tal().x, tal().y)))
	pruef(tal().distance_to(O.ort("ritz_tor_aus")) > 9.0, "Das Tor ist noch zu (%s)" % str(tal().round()))
	await geh(R._steh, 1.0)
	await _frames(6)
	pruef(_aktion_da("ritz_tor"), "Aktion an den Drehsteinen")
	await druck()
	pruef(R.an, "Vor den Steinen")
	await _frames(20)
	c({"do": "eingabe", "mv": [0, 0], "sprung": true, "s": 0.1})
	await _frames(6)
	pruef(not R.an and k.figur.zustand == "boden" and k.figur.a.visible, "Jederzeit zurück (Springen)")
	await druck()
	await _frames(20)
	pruef(R.an and not R._box.get_node("zu").visible == false, "«×» ist zu sehen")
	# with the keys: stone by stone, left / right chooses, the action turns
	var n := 0
	while R.t_ein < 0.0 and n < 60:
		n += 1
		var i := 0
		while i < 3 and R.richtig(i):
			i += 1
		if R.wahl != i:
			c({"do": "eingabe", "mv": [0, 1 if i > R.wahl else -1], "s": 0.1})
		else:
			c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.1})
		await _frames(8)
		c({"do": "eingabe", "mv": [0, 0], "s": 0.05})
		await _frames(4)
	pruef(R.geloest, "Gelöst mit Tasten nach %d Schritten: %s" % [n, str(R.zeigt)])
	pruef(await _warte(func(): return k.erledigt.has("ritz_tor"), 240) and k.figur.zustand == "boden", "Das Tor geht auf, danach geht es normal weiter")
	pruef(await linie(strecke("gabel2_ende", "ritz_tor_aus", 3)), "Durch das Tor")
	pruef(await linie(strecke("ritz_tor_aus", "gabel2_ende", 3)), "Und zurück (es bleibt offen)")
	# without any sign, with the cards on the screen (mouse, phone)
	_ritz_neu()
	await setz(R._steh, k.par.tal_von(R._mitte))
	await druck()
	await _frames(20)
	n = 0
	while R.an and R.t_ein < 0.0 and n < 12:
		n += 1
		for i in range(3):
			if not R.richtig(i):
				(R._karten[i][0] as Button).pressed.emit()
				break
		await _frames(3)
	pruef(R.geloest and n <= 6, "Auch ohne gelesene Zeichen und mit den Karten auf dem Schirm (%d-mal getippt)" % n)
	await _warte(func(): return k.erledigt.has("ritz_tor"), 240)
	# help after a while, children at once
	_ritz_neu()
	await setz(R._steh, k.par.tal_von(R._mitte))
	await druck()
	R._ohne = R.HILFE_1 + 0.1
	await _frames(3)
	var h1: int = R._hilfe
	R._ohne = R.HILFE_2 + 0.1
	await _frames(3)
	pruef(h1 == 1 and R._hilfe == 2, "Hilfe nach einer Weile (%d, %d)" % [h1, R._hilfe])
	R.ende()
	k.kinder = true
	R.start()
	var vorher: Array = R.zeigt.duplicate()
	while not R.richtig(0):
		R.drehen(0)
	R.drehen(0)
	pruef(R._hilfe == 2 and R.richtig(0), "Kindermodus: gleich mit Hilfe, was stimmt, bleibt (%s → %s)" % [str(vorher), str(R.zeigt)])
	k.kinder = false
	R.loesen()
	await _frames(5)


func _sturz() -> void:
	"""a jump into the gorge: back at the checkpoint, everybody there"""
	_zeit("Sturz")
	c({"do": "k3", "was": "info"})
	k.checkpoint_setzen("stamm")
	await setz("stamm_a", O.ort("stamm_b"))
	var n0: int = k.k3.stuerze
	var seite: Vector2 = (O.ort("stamm_b") - O.ort("stamm_a")).normalized().orthogonal()
	for sd in [1.0, -1.0]:                                    # beside the trunk, over the edge
		var a: Vector2 = O.ort("stamm_a") + seite * 3.0 * sd
		if G.abstand(a.x, a.y) < 0.6:
			continue
		await setz(a, a + (O.ort("stamm_b") - O.ort("stamm_a")))
		var w: Vector3 = k.par.W(k.par.G(a.x + (O.ort("stamm_b") - O.ort("stamm_a")).x, a.y + (O.ort("stamm_b") - O.ort("stamm_a")).y))
		for i in range(150):
			c({"do": "eingabe", "ziel": [w.x, w.z], "run": true, "sprung": i % 20 == 12, "s": 0.2})
			await process_frame
			if k.k3.stuerze > n0:
				break
		break
	c({"do": "eingabe", "mv": [0, 0], "s": 0.05})
	await _frames(60)
	pruef(k.k3.stuerze > n0 and tal().distance_to(O.ort("stamm_a")) < 2.0 and k.figur.zustand == "boden", "In die Schlucht gesprungen: wieder am Checkpoint (%s, %d Stürze)" % [str(tal().round()), k.k3.stuerze - n0])
	pruef(k.k3.lia.pos().distance_to(tal()) < 9.0 and G.abstand(k.k3.lia.pos().x, k.k3.lia.pos().y) > 0.0, "Lia steht auch da (%.1f m)" % k.k3.lia.pos().distance_to(tal()))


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
		if not draussen:
			print("     Lia bei ", k.k3.lia.pos(), " ", k.k3.lia.info())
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
	var i0: int = k.k3.naechst_auf(G.pfad, O.ort("gabel1_ende"))
	await setz(G.pfad[i0], G.pfad[i0 + 6])
	await linie([G.pfad[i0 + 6], G.pfad[i0 + 12], G.pfad[i0 + 18]])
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
	await setz("ritz_tor_aus")
	pruef(L.pos().distance_to(tal()) < 9.0, "Nach einem Sprung (Checkpoint) ist sie gleich wieder da (%.1f m)" % L.pos().distance_to(tal()))
	# stop and go along the trail, look round: she never fills the picture (Kapitel 7 did)
	lia_kam = 0
	lia_steht = 0
	var stops := 0
	for a in [["rast", "mauern"], ["stamm_b", "gabel1"], ["ritz_tor_aus", "griffe_unten"], ["bruecke_b", "hoehle_ein"]]:
		var S := strecke(a[0], a[1], 6)
		await setz(a[0], S[0])
		for i in range(mini(S.size(), 6)):
			if not await geh(S[i], 1.4):
				break
			stops += 1
			c({"do": "eingabe", "mv": [0, 0], "s": 0.05})
			await _warte(func(): return false, 45)
			k.regie.yaw += 0.8
			await _warte(func(): return false, 75)
	pruef(lia_kam <= lia_steht * 0.02, "Angehalten und umgeschaut (%d-mal): Lia steht nicht vor der Kamera (%d von %d Bildern)" % [stops, lia_kam, lia_steht])
	# whoever pulls somebody up stays bent down
	var tief := []
	L.modus = "wartet"
	for i in range(60):
		L.gebueckt(L.a, 1.0)
		await process_frame
		if i > 20:
			tief.append(float(L.a.torso.rotation.x))
	pruef(tief.max() < -0.6, "Beim Hinaufziehen bleibt man gebückt (Rücken %.2f … %.2f rad)" % [tief.min(), tief.max()])
	L.modus = "folgen"
	neu_zaehlen()


func _waende() -> void:
	_zeit("Wände")
	var tor: bool = G.sperren.get("ritz_tor", false)
	G.sperren["ritz_tor"] = false                            # (else it would set the figure onto the closed gate; the closed gate: _ritz)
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
			if k.k3.laufende() != null:
				c({"do": "k3", "was": "sofort", "id": k.k3.aktion_jetzt})
			if k.phase == "film":
				c({"do": "skip"})
			if k.figur.zustand != "boden":
				k.figur.geh_zu("boden")
	G.sperren["ritz_tor"] = tor
	pruef(raus == 0, "Niemand kommt über die Wand (%d Versuche, tiefster Punkt im Fels %.2f m)" % [n, -weit])


var _rueckweg := []                                        # from the goal of _reise() back to the trail


func _reise(ziel: Vector2) -> bool:
	"""along the trail to a goal of the story, like a player; ends when the step is done"""
	var hier := [k.szene_i, k.schritt_i]
	var i0: int = k.k3.naechst_auf(G.pfad, tal())
	var i1: int = k.k3.naechst_auf(G.pfad, ziel)
	var L2 := []                                             # a goal in the passage between the lanes: in at its mouth
	var R: PackedVector2Array = k.k3.routen[3]
	var j: int = k.k3.naechst_auf(R, ziel)
	if j > 3 and ziel.distance_to(R[j]) + 1.0 < ziel.distance_to(G.pfad[i1]):
		i1 = k.k3.naechst_auf(G.pfad, R[0])
		for q in range(3, j, 3):
			L2.append(R[q])
	var i := i0
	while i != i1:
		i = mini(i + 4, i1) if i1 > i else maxi(i - 4, i1)
		if G.pfad[i].distance_to(ziel) < 2.0:
			break
		if not await geh(G.pfad[i], 1.4):
			return [k.szene_i, k.schritt_i] != hier
		if [k.szene_i, k.schritt_i] != hier or k.k3.laufende() != null:
			return true
	_rueckweg = L2.duplicate()
	_rueckweg.reverse()
	_rueckweg.append(G.pfad[i1])
	return await linie(L2) and await geh(ziel, 1.0)


func _richtung(d: Vector3, vor: float, rechts := 0.0) -> Dictionary:
	"""the stick: forward along d, + rechts to its right (as a point in the world)"""
	var p: Vector3 = k.figur.pos() + d * vor * 10.0 + d.cross(Vector3.UP).normalized() * rechts * 10.0
	return {"ziel": [p.x, p.z]} if absf(vor) + absf(rechts) > 0.01 else {"mv": [0, 0]}


func _spieler(n: String, s) -> Dictionary:
	"""what a good player does in the scene n just now"""
	match n:
		"stamm":
			var e := _richtung(s.d, 1.0, clampf(-s.kipp * 3.0, -1.0, 1.0) if absf(s.kipp) > 0.12 else 0.0)
			e["sprung"] = s.ph == "haengt"
			return e
		"rutsche":
			if s.ph != "rutscht":
				return {"mv": [0, 0]}
			return _richtung(s._bei(s.s + 5.0)[1], 0.3, clampf((s.sicher(s.s, s.q, 2.0) - s.q) * 2.0, -1.0, 1.0))
		"maggie":
			if s.ph == "hinauf":
				var oben: bool = k.figur.pos().y > s._band.y - 2.0
				var e := _richtung(((s._band - k.figur.pos()) * Vector3(1, 0, 1)).normalized() if oben else Vector3(1, 0, 0), 1.0)
				e["aktion"] = s.prompt() == "Hochklettern"
				return e
			var e2 := _richtung(s._d, 1.0) if s.ph == "naehern" and s.prompt() == "" else {"mv": [0, 0]}
			e2["aktion"] = s.prompt() == "Maggie beruhigen"
			return e2
		"griffe":
			return _richtung(s.d, 1.0)
		"bruecke":
			var e := _richtung(s.d, 1.0, clampf(-s.q, -0.3, 0.3))
			e["run"] = true
			var bis: float = s.ende_ab(s.s - 0.4) - s.s
			e["sprung"] = s.ph == "haengt" or s.ph == "rennt" and bis < 1.6
			return e
	return {"mv": [0, 0]}


func _szene_spielen(id: String) -> bool:
	"""one of the five scenes with the input of a good player"""
	var n: String = k.k3.szene_zu(id)
	var s = k.k3.szenen.get(n, null)
	if s == null:
		return k.erledigt.has(id)
	for i in range(3600):
		if k.erledigt.has(id):
			return true
		if s.laeuft():
			var e := _spieler(n, s)
			e["do"] = "eingabe"
			e["s"] = 0.05
			c(e)
		elif _aktion_da(id) and i % 20 == 5:
			c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.1})
		await process_frame
		_schauen()
		if k.figur.zustand != "zurueck" and not s.laeuft() and k.figur.zustand == "boden" and i % 60 == 59 and not _aktion_da(id):
			await geh(k.par.aktion(id)["p"], 1.0, 200)          # (after a fall)
	print("     Szene hängt: ", id, " ", s.info(), " ", tal(), " ", k.figur.zustand)
	return false


func _geschichte() -> void:
	"""the story really played: every goal walked to, every scene and action done, only the films are skipped"""
	_zeit("Geschichte, wirklich gespielt")
	c({"do": "frei", "on": false})
	c({"do": "stop"})
	await _frames(30)
	await _starte("enkelin")
	var n := 0
	var ok := true
	var h_alt := 0.0
	while k.phase != "ende" and n < 200 and ok:
		n += 1
		if k.phase == "film":
			await _frames(6)
			c({"do": "skip"})
			await _frames(4)
			continue
		var hier := [k.szene_i, k.schritt_i]
		var b := str(k.schritt.get("bis", ""))
		if m.hour() < h_alt - 0.01:
			pruef(false, "Die Uhr geht zurück: %.2f → %.2f" % [h_alt, m.hour()])
		h_alt = m.hour()
		if b.begins_with("ort:"):
			var t := b.substr(4).split(",")
			ok = await _reise(Vector2(float(t[0]), float(t[1])))
			await _warte(func(): return [k.szene_i, k.schritt_i] != hier or k.phase == "film", 60)
		elif b == "aktion:ritz_tor":
			for z in ["ritz_1", "ritz_2", "ritz_3"]:
				ok = ok and await _reise(O.ort(z)) and await _tun(z) and await linie(_rueckweg)
			ok = ok and await _reise(k.k3.ritz._steh)
			await _frames(4)
			await druck()
			await _frames(15)
			for i in range(3):
				while not k.k3.ritz.richtig(i):
					k.k3.ritz.drehen(i)
					await _frames(4)
			ok = ok and await _warte(func(): return k.erledigt.has("ritz_tor"), 300)
		elif b.begins_with("aktion:"):
			var id := b.substr(7)
			var ak: Dictionary = k.par.aktion(id)
			if k.k3.laufende() == null and not k.k3.szene_zu(id) in ["maggie"] or id == "maggie_hinauf":
				await _reise(ak["p"])
			if k.k3.szene_zu(id) != "":
				ok = await _szene_spielen(id)
			else:
				ok = k.erledigt.has(id) or await _tun(id)
		await _frames(4)
		if [k.szene_i, k.schritt_i] == hier and k.phase == "spiel":
			ok = false
	pruef(k.phase == "ende" and ok, "Das ganze Kapitel gespielt bis zum Ende (%s Schritt %d %s bei %s)" % [k.k3.szene(), k.schritt_i, str(k.schritt.get("bis", "")), str(tal().round())])
	_zaehler("In der Geschichte")
	for sz in k.k3.szenen:
		print("     ", sz, " ", k.k3.szenen[sz].info())
	pruef(k.k3.stuerze <= 2, "Mit guter Eingabe kaum Stürze (%d)" % k.k3.stuerze)
	print("     Uhr am Ende %.2f, Stürze %d, Abzeichen %s" % [m.hour(), k.k3.stuerze, str(k.abzeichen.keys())])
	pruef(k.abzeichen.has("hirtenschrift"), "Mit den drei Zeichen gibt es «hirtenschrift»")
	pruef(not k.abzeichen.has("spurenleser"), "Ohne die Nischen gibt es deren Abzeichen nicht")


func _szenen() -> void:
	"""the story from the start to the end card: every step done by «next section»"""
	_zeit("Szenen")
	c({"do": "frei", "on": false})
	c({"do": "stop"})
	await _frames(30)
	await _starte("sohn")
	for f in k.daten.FUNDE_ALLE:                             # (the badge of the side places)
		k.funde[f] = true
	var n := 0
	var letzte := ""
	while k.phase != "ende" and n < 500:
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
			await _frames(2)
			var D: float = G.abstand(tal().x, tal().y)
			if D < 0.1 and k.phase == "spiel":
				pruef(false, "Nach dem Überspringen im Fels: %s bei %s (D %.2f)" % [hier, str(tal()), D])
		await _frames(4)
	pruef(k.phase == "ende", "Die Geschichte erreicht das Ende (%d Schritte, zuletzt %s)" % [n, letzte])
	for a in k.daten.AKTIONEN:
		var id := str(a["id"])
		if not k.erledigt.has(id) and not id in ["ritz_1", "ritz_2", "ritz_3"]:
			pruef(false, "Aktion der Geschichte erledigt: " + id)
	var fehlt: Array = k.daten.ABZEICHEN.keys().filter(func(a): return not k.abzeichen.has(a))
	pruef(fehlt == ["hirtenschrift"], "Abzeichen: alle ausser «hirtenschrift» (dafür muss man die drei Zeichen lesen): %s" % str(k.abzeichen.keys()))
