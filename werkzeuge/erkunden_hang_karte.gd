extends SceneTree
## Werkzeug (kein Test): wohin kommt man im Bergtal, im Ferienpark … zu Fuss, wenn über 42 Grad niemand hochkommt (Nr. sim-81)?
## Flutet ein 2-m-Gitter vom Start aus: hinauf nur bis erkunden_hang.gd HAENDE, hinunter immer. SZENE=bergtal davor setzen.
const Hang = preload("res://scripts/erkunden_hang.gd")
const G := 2.0
var main
var hs := {}
var st := {}

func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()

func h(k: Vector2i) -> float:
	if not hs.has(k):
		hs[k] = float(main.ground_y(k.x * G, k.y * G))
	return hs[k]

func weg(k: Vector2i) -> bool:
	if welt == null:
		return false
	var v: Vector3 = welt.V(Vector3(k.x * G, 0, k.y * G))
	return Hang.auf_weg(netz, Vector2(v.x, v.z))


func steil(k: Vector2i) -> bool:
	if not st.has(k):
		st[k] = Hang.steigung(main, k.x * G, k.y * G).length() > Hang.HAENDE and not weg(k)
	return st[k]

func drin(k: Vector2i, rand: float) -> bool:
	var p := Vector3(k.x * G, 0, k.y * G)
	if welt != null:
		p = welt.V(p)
	return maxf(absf(p.x), absf(p.z)) < rand


func flut(von: Vector2i, rand: float, rueck := false) -> Dictionary:
	var da := {von: true}
	var q := [von]
	while not q.is_empty():
		var k: Vector2i = q.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = k + d
			if da.has(n) or not drin(n, rand):
				continue
			var a := n if rueck else k                        # going from a to b
			var b := k if rueck else n
			var auf := h(b) - h(a)
			if auf > 0.2 and (steil(b) or steil(a) or (auf / G > Hang.HAENDE and not (weg(a) and weg(b)))):
				continue
			da[n] = true
			q.append(n)
	return da

var mitte := Vector2.ZERO
var welt = null
var netz := {}

func _k(p: Vector3) -> Vector2i:
	return Vector2i(roundi(p.x / G), roundi(p.z / G))


func _nah(da: Dictionary, k: Vector2i, r: int) -> bool:
	for j in range(-r, r + 1):
		for i in range(-r, r + 1):
			if da.has(k + Vector2i(i, j)):
				return true
	return false


const Bt = preload("res://scripts/bergtal.gd")


func _run() -> void:
	var sz := OS.get_environment("SZENE")
	sz = sz if sz != "" else "bergtal"
	for i in range(30):
		await process_frame
	main.eco_idle = false
	main.bt_season = "sommer"
	main.set_scene(sz)
	for i in range(30):
		await process_frame
	var ziele := []
	var rand := 170.0
	var start := Vector2i.ZERO
	var b = null
	if sz == "bergtal":
		b = main.scenes.data["bergtal"]
		welt = b
		netz = Hang.wege(b)
		var p0: Vector3 = b.WG(66, -4)
		start = _k(p0)
		var m0: Vector3 = b.WG(0, 0)
		mitte = Vector2(m0.x, m0.z)
		rand = 985.0
		for v in Bt.VIEWPOINTS:
			ziele.append([v[1], b.WG(v[3], v[4])])
		for v in Bt.PLACES:
			ziele.append([v[0], b.WG(v[1], v[2])])
		for v in Bt.VIGNETTES:
			ziele.append([v[2], b.WG(v[3], v[4])])
		for k in Bt.SPOTS:
			ziele.append([k, b.WG(Bt.SPOTS[k][1], Bt.SPOTS[k][2])])
	for id in main.entdecken.items:
		var it: Dictionary = main.entdecken.items[id]
		if str(it.get("kind", "ort")) in ["ort", "szene"]:
			ziele.append([id, main.entdecken._pos(it)])
	if b != null:                                             # how steep are the marked ways themselves?
		for tr in Bt.TRAILS:
			var stellen := []
			var lang := 0.0
			for i in range((tr[1] as Array).size() - 1):
				var u: Vector2 = tr[1][i]
				var w: Vector2 = tr[1][i + 1]
				var n := int(u.distance_to(w))
				for j in range(n):
					var q := u.lerp(w, float(j) / n)
					var wp: Vector3 = b.WG(q.x, q.y)
					var s := Hang.steigung(main, wp.x, wp.z).length()
					if s > Hang.HAENDE:
						lang += 1.0
						if stellen.is_empty() or (stellen[-1][0] as Vector2).distance_to(q) > 12.0:
							stellen.append([q.round(), 0, 0.0])
						stellen[-1][1] += 1
						stellen[-1][2] = maxf(stellen[-1][2], rad_to_deg(atan(s)))
			print("WEG %s: %d m zu steil, Stellen %s" % [tr[0], int(lang), stellen.map(func(e): return "%d,%d %dm %d°" % [e[0].x, e[0].y, e[1], int(e[2])])])
	var t0 := Time.get_ticks_msec()
	var da := flut(start, rand)
	print("ERREICHT ", da.size(), " Felder in ", Time.get_ticks_msec() - t0, " ms")
	var zu := flut(start, rand, true)
	var fallen := da.keys().filter(func(k): return not zu.has(k))
	print("KEIN RUECKWEG ", fallen.size())
	for z in ziele:
		var k := _k(z[1])
		var tal: Vector3 = b.V(z[1]) if b != null else z[1]
		var gut := _nah(da, k, 3)
		var rueck := not gut or _nah(zu, k, 3)
		if not gut or not rueck:
			print("%s %s  (%.0f, %.0f) h %.1f über Boden %.1f" % ["UNERREICHBAR" if not gut else "KEIN RUECKWEG", z[0], tal.x, tal.z, z[1].y, z[1].y - h(k)])
	var gr := Image.create(1000, 1000, false, Image.FORMAT_RGB8)
	for j in range(1000):
		for i in range(1000):
			var k := Vector2i(i - 500, j - 500) + Vector2i((mitte / G).round())
			var c := Color(0.15, 0.15, 0.15)
			if da.has(k):
				c = Color(0.3, 0.7, 0.3) if zu.has(k) else Color(0.9, 0.6, 0.1)
			elif st.get(k, false):
				c = Color(0.6, 0.1, 0.1)
			gr.set_pixel(i, j, c)
	for z in ziele:
		var k := _k(z[1]) - Vector2i((mitte / G).round()) + Vector2i(500, 500)
		gr.fill_rect(Rect2i(k - Vector2i(3, 3), Vector2i(6, 6)), Color(1, 1, 1) if _nah(da, _k(z[1]), 3) else Color(1, 0, 1))
	gr.save_png("/tmp/hang_%s.png" % sz)
	print("ZIELE ", ziele.size())
	quit()
