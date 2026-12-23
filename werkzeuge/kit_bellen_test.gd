extends SceneTree
## Maggies Bellen kommt von Maggie selbst (Sim 3.127.0; vorher lag der Ton auf Talhöhe 0, Hunderte Meter unter ihr), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_bellen_test.gd" -- --no-update --no-tour
## Je Kapitel 1–7: ein Bellen = genau EIN Ton, gleich laut wie bisher eingestellt, höchstens 0,5 m von Maggie; dasselbe im
## Schritt «bark» einer Abfolge und wenn der Aufrufer Weltkoordinaten gibt (Kapitel 6). Beim «Frei erkunden» (eigener Weg,
## erkunden_hund.gd): ein Bellen = ein Kommando «Bellen» = genau ein Ton an der Schnauze.
## Ebenso das Knurren (Sim 3.128.0): ein Ton, gleich laut wie bisher eingestellt, von Maggie selbst.
## Ende: «Bellen-Test OK» oder «SCRIPT ERROR: Bellen-Test: …».

const KA = preload("res://scripts/kit_abenteuer.gd")
const NAH := 0.5                       # m zwischen Ton und Maggie
var errs: Array = []
var m = null
var k = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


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


func _neu(h, art := "bark") -> Array:
	"""the barks (growls) waiting to be played: [world point, volume, level at 1 m]"""
	return h._pending.filter(func(e): return str(e[2]) == art).map(func(e): return [h.W(e[1]), float(e[4]), float(e[5])])


func _da(n: int) -> bool:
	return m.kit != null and m.kit.running and m.kit.kapitel == n and m.kit.phase in ["film", "spiel"] \
			and m.kit.hund != null and m.kit.hund.hund != null and is_instance_valid(m.kit.hund.hund)


func _kapitel(n: int) -> void:
	m.control({"action": "kit", "do": "start", "kapitel": n, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	var da: bool = await _bis(func(): return _da(n), 120.0)
	pruef(da, "Kapitel %d gestartet, Maggie ist da" % n)
	if not da:
		return
	k = m.kit
	var h = k.hund
	var wo: Vector3 = h.hund.global_position
	for fall in [["ppos", h.ppos(h.hund)], ["Weltkoordinaten", h.welt()]]:
		h._pending.clear()
		h.bellen(fall[1], 2)
		var L := _neu(h)
		var d: float = (L[0][0] as Vector3).distance_to(wo) if L.size() == 1 else -1.0
		pruef(L.size() == 1 and d < NAH, "Kapitel %d, %s: ein Ton, %.2f m von Maggie (Talhöhe %.0f m)" % [n, fall[0], d, h.VL(wo).y])
		pruef(L.size() == 1 and L[0][1] == -2.0 and L[0][2] == -8.0, "Kapitel %d, %s: Lautstärke wie bisher eingestellt" % [n, fall[0]])
	h._pending.clear()
	h._q_tick({"a": h.hund, "q": [{"t": "bark", "n": 1}], "t": 0.0}, 0.01)
	var S := _neu(h)
	pruef(S.size() == 1 and (S[0][0] as Vector3).distance_to(h.hund.global_position) < NAH, "Kapitel %d: Schritt «bark»: ein Ton bei Maggie" % n)
	for fall in [["ppos", h.ppos(h.hund)], ["Weltkoordinaten", h.welt()]]:
		h._pending.clear()
		h.knurren(fall[1])
		var G := _neu(h, "growl")
		var dg: float = (G[0][0] as Vector3).distance_to(h.hund.global_position) if G.size() == 1 else -1.0
		pruef(G.size() == 1 and dg < NAH, "Kapitel %d, %s: Knurren ein Ton, %.2f m von Maggie" % [n, fall[0], dg])
		pruef(G.size() == 1 and G[0][1] == -4.0 and G[0][2] == -22.0, "Kapitel %d, %s: Knurren so laut wie bisher eingestellt" % [n, fall[0]])
	h._pending.clear()
	m.control({"action": "kit", "do": "stop"})
	await _bis(func(): return not k.running, 5.0)
	await _warte(0.5)


func _frei() -> void:
	m.set_scene("camping")
	await _warte(2.0)
	m.control({"action": "spielbereich", "do": "frei"})
	var da: bool = await _bis(func(): return m.explore.on and m.explore.person_on() and m.explore.person.hund != null, 30.0)
	pruef(da, "«Frei erkunden» läuft")
	if not da:
		return
	var H = m.explore.person.hund
	H.control({"steuern": true})                             # (Maggie appears, also with «Maggie» off)
	await _warte(1.0)
	if not H.bereit():
		pruef(false, "Frei erkunden: Maggie ist da")
		return
	m.sounds.clear()
	pruef(H.trick("bellen"), "Frei erkunden: Kommando «Bellen»")
	var orte := {}
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 1600:
		for s in m.sounds:
			if float(s[0]) == -8.0 and not orte.has(s[2]):
				orte[s[2]] = (s[1] as Vector3).distance_to(H.gang.schnauze())
		await process_frame
	pruef(orte.size() == 1 and float(orte.values()[0]) < NAH, "Frei erkunden: genau ein Ton, von der Schnauze (%s m)" % str(orte.values()))


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	for n in KA.KAPITEL_FERTIG:
		await _kapitel(int(n))
	await _frei()
	if errs.is_empty():
		print("Bellen-Test OK")
		quit(0)
	else:
		print("SCRIPT ERROR: Bellen-Test: ", errs)
		quit(1)
