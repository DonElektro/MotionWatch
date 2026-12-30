extends SceneTree
## Werkzeug (kein Test): rechnet die Wege der Expedition (simulator3d/scripts/expedition_auftraege.gd, WEGE) auf der Landschaft
## des Bergtals - nach einer Änderung am Gelände, wenn expedition_test.gd rot ist.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/expedition_wege.gd" -- --no-update --no-tour
## Gesucht wird je Ziel der leichteste Weg von rund 400 m, sein Anfang ist der Ausstieg der Seilbahn (von der Höhle selbst gibt es
## keinen fahrbaren Weg). Ein Ziel allein: WEG=alp davor setzen; START_XZ=-700,-250: Weg von dort. Gitter 4 m, A*: für Roboter und Wagen, darum so flach wie möglich (Kosten wachsen mit dem
## Quadrat der Steigung, auch quer), keine Seen, Bäche nur zum Queren, Bäume und Gebäude möglichst mit Abstand, lieber auf Wegen.
## Ausgabe: «WEG <id> [Vector2(…), …]» (Tal-Meter), dazu Länge, steilste Stelle und Höhenmeter.

const Bt = preload("res://scripts/bergtal.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const G := 4.0
const ZIELE := {"alp": Vector2(60, 0), "hospiz": Vector2(40, 786), "see": Vector2(-190, -410), "schlucht": Vector2(40, -150),
		"zahn": Vector2(112, -414), "gletscher": Vector2(636, 424)}
const STEIL := 0.75                             # darüber gesperrt
const LANG := 400.0                             # m vom Ausstieg der Seilbahn bis zum Ziel
const GRENZE := 0.36
const FLACH := 0.13                             # so steil kostet ein Meter doppelt; über 36 % nur, wenn es sein muss

var main
var b
var _wege: Array = []
var _z := {}
var flach_ab := 1.9                             # Kosten der Zelle, auf der die Seilbahn absetzen darf


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func zelle(k: Vector2i) -> float:
	"""Kosten je Meter in dieser Zelle; INF = gesperrt"""
	if _z.has(k):
		return _z[k]
	var q := Vector2(k) * G
	var g := Vector2(Bt.H(q.x + 2.0, q.y) - Bt.H(q.x - 2.0, q.y), Bt.H(q.x, q.y + 2.0) - Bt.H(q.x, q.y - 2.0)).length() / 4.0
	var c := INF
	if g <= STEIL and absf(q.x) < 1010.0 and absf(q.y) < 1010.0:
		c = 1.0 + pow(g / FLACH, 2.0) + (60.0 if g > GRENZE else 0.0)
		var w: Vector3 = b.WG(q.x, q.y)
		var nass := str(Welt.wasser(main, w).get("art", ""))
		if nass in ["see", "flaeche"]:
			c = INF
		elif nass != "":
			c += 6.0
		if c < INF and main.keep_out(Vector2(w.x, w.z), 1.0, true, true).distance_to(Vector2(w.x, w.z)) > 0.01:
			c += 12.0
		for s in _wege:
			if Geometry2D.get_closest_point_to_segment(q, s[0], s[1]).distance_squared_to(q) < 9.0:
				c *= 0.75
				break
	_z[k] = c
	return c


func suche(a: Vector2, c: Vector2) -> Array:
	var s := Vector2i((a / G).round())
	var z := Vector2i((c / G).round())
	var kosten := {s: 0.0}
	var von := {}
	var offen := [[0.0, s]]                      # Halde
	while not offen.is_empty():
		var e: Array = _raus(offen)
		var k: Vector2i = e[1]
		if k == z:
			break
		if float(e[0]) > float(kosten[k]) + 0.75 * G * Vector2(k).distance_to(Vector2(z)) + 0.01:
			continue
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var n: Vector2i = k + d
			var cz := zelle(n)
			if n == z and cz == INF:
				cz = 5.0
			if cz == INF:
				continue
			var kn: float = float(kosten[k]) + cz * G * Vector2(d).length()
			if kn < float(kosten.get(n, INF)):
				kosten[n] = kn
				von[n] = k
				_rein(offen, [kn + 0.75 * G * Vector2(n).distance_to(Vector2(z)), n])
	if not von.has(z):
		return []
	var out := [z]
	while out[0] != s:
		out.push_front(von[out[0]])
	return out.map(func(k): return Vector2(k) * G)


func ausstieg(ziel: Vector2) -> Array:
	"""der leichteste Weg von rund LANG Metern, der am Ziel endet: von dort aus alle Wege, dann der beste flache Ausstieg"""
	var z := Vector2i((ziel / G).round())
	var kosten := {z: 0.0}
	var lang := {z: 0.0}
	var von := {}
	var offen := [[0.0, z]]
	var fertig := {}
	var best = null
	var bw := INF
	while not offen.is_empty():
		var e: Array = _raus(offen)
		var k: Vector2i = e[1]
		if fertig.has(k):
			continue
		fertig[k] = true
		if float(lang[k]) > LANG:
			if zelle(k) < flach_ab:                             # flach und frei: hier kann die Seilbahn absetzen
				var w: float = float(kosten[k]) - 0.6 * Vector2(k).distance_to(Vector2(z)) * G   # lieber weit weg als im Kreis
				if w < bw:
					bw = w
					best = k
			continue
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var n: Vector2i = k + d
			var cz := minf(zelle(n), 1.0e5)
			if cz >= 1.0e5 or fertig.has(n):
				continue
			var kn: float = float(kosten[k]) + cz * G * Vector2(d).length()
			if kn < float(kosten.get(n, INF)):
				kosten[n] = kn
				lang[n] = float(lang[k]) + G * Vector2(d).length()
				von[n] = k
				_rein(offen, [kn, n])
	if best == null:
		return []
	var out := [best]
	while out[-1] != z:
		out.append(von[out[-1]])
	return out.map(func(k): return Vector2(k) * G)


func _rein(h: Array, e: Array) -> void:
	h.append(e)
	var i := h.size() - 1
	while i > 0 and h[(i - 1) / 2][0] > h[i][0]:
		var p := (i - 1) / 2
		var t = h[p]
		h[p] = h[i]
		h[i] = t
		i = p


func _raus(h: Array) -> Array:
	var o: Array = h[0]
	var l = h.pop_back()
	if not h.is_empty():
		h[0] = l
		var i := 0
		while true:
			var m := i
			for c in [2 * i + 1, 2 * i + 2]:
				if c < h.size() and h[c][0] < h[m][0]:
					m = c
			if m == i:
				break
			var t = h[m]
			h[m] = h[i]
			h[i] = t
			i = m
	return o


func _run() -> void:
	await create_timer(2.0, true, false, true).timeout
	main.eco_idle = false
	main.bt_season = "sommer"
	main.set_scene("bergtal")
	await create_timer(3.0, true, false, true).timeout
	b = main.scenes.data["bergtal"]
	for i in range(Bt.road_pts.size() - 1):
		_wege.append([Bt.road_pts[i], Bt.road_pts[i + 1]])
	for tr in Bt.TRAILS:
		for i in range((tr[1] as Array).size() - 1):
			_wege.append([tr[1][i], tr[1][i + 1]])
	var nur := OS.get_environment("WEG")
	for id in ZIELE:
		if nur != "" and not id in nur.split(","):
			continue
		var st := OS.get_environment("START_XZ").split_floats(",")
		var w := suche(Vector2(st[0], st[1]), ZIELE[id]) if st.size() == 2 else ausstieg(ZIELE[id])
		for f in [4.0, 8.0, 20.0]:
			if w.is_empty() and st.size() != 2:
				flach_ab = f
				w = ausstieg(ZIELE[id])
		flach_ab = 1.9
		if w.is_empty():
			print("KEIN WEG ", id)
			continue
		var glatt := [w[0]]                      # jeder zweite Punkt, gemittelt: keine Treppen
		for i in range(2, w.size() - 2, 2):
			glatt.append(((w[i - 1] as Vector2) + w[i] * 2.0 + w[i + 1]) / 4.0)
		glatt.append(ZIELE[id])
		var L := 0.0
		var steil := 0.0
		var wo := Vector2.ZERO
		var auf := 0.0
		for i in range(glatt.size() - 1):
			var p: Vector2 = glatt[i]
			var q: Vector2 = glatt[i + 1]
			var dl := p.distance_to(q)
			var dh := Bt.H(q.x, q.y) - Bt.H(p.x, p.y)
			L += dl
			auf += maxf(0.0, dh)
			if absf(dh) / dl > steil:
				steil = absf(dh) / dl
				wo = p
		print("WEG ", id, " ", "[" + ", ".join(PackedStringArray(glatt.map(func(v): return "Vector2(%d, %d)" % [roundi(v.x), roundi(v.y)]))) + "]")
		print("INFO ", id, " %.0f m, %.0f m hinauf, steilste Stelle %.0f %% bei " % [L, auf, steil * 100.0], wo)
	quit(0)
