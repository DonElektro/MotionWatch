extends SceneTree
## Werkzeug (kein Test): schiebt die Punkte der Expeditions-Wege seitlich, bis der Roboter möglichst wenig kippt (längs und quer).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/expedition_wege_glatt.gd"
## Ausgabe: «GL» = Neigungen vorher / nachher, «WEG <id> […]» zum Einsetzen in simulator3d/scripts/expedition_auftraege.gd.

const Bt = preload("res://scripts/bergtal.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const HL = preload("res://scripts/hoehle_labor.gd")
func h(p: Vector2) -> float: return HL.hoehe_netz(p.x, p.y)
func kippung(p: Vector2, d: Vector2) -> float:
	var n := d.orthogonal()
	var l := (h(p + d * 0.8) - h(p - d * 0.8)) / 1.6
	var q := (h(p + n * 0.7) - h(p - n * 0.7)) / 1.4
	return sqrt(l * l + q * q)
func _init():
	Bt.generate()
	for id in ["holz", "gletscher", "rettung"]:
		var w: Array = A.WEGE[id]
		var L := A.laenge(w)
		var P := []
		var s := 0.0
		while s < L:
			P.append(A.punkt(w, s))
			s += 2.5
		P.append(w[-1])
		var N := []
		for i in range(P.size()):
			N.append((P[mini(i + 1, P.size() - 1)] - P[maxi(i - 1, 0)]).normalized().orthogonal())
		var W := 9 if id != "rettung" else 3
		var f := 0.6
		var alt := []
		var zur := []
		for j in range(-W, W + 1): alt.append(0.0)
		for i in range(1, P.size()):
			var neu := []
			var z := []
			for j in range(-W, W + 1):
				var best := INF
				var bk := 0
				var p: Vector2 = P[i] + N[i] * j * f
				for k in range(maxi(-W, j - 2), mini(W, j + 2) + 1):
					var o: Vector2 = P[i - 1] + N[i - 1] * k * f
					var d := p - o
					if d.length() < 0.3: continue
					var m := (p + o) * 0.5
					var kp := maxf(kippung(m, d.normalized()), kippung(p, d.normalized()))
					var c: float = alt[k + W] + pow(kp / 0.3, 4.0) + 0.04 * absf(j - k) + 0.004 * absf(j) + 0.1 * d.length()
					if c < best:
						best = c
						bk = k
				neu.append(best)
				z.append(bk)
			alt = neu
			zur.append(z)
		var j := 0
		var out := [P[-1]]
		for i in range(P.size() - 1, 0, -1):
			j = zur[i - 1][j + W]
			out.push_front(P[i - 1] + N[i - 1] * j * f)
		for nam in ["vorher", "nachher"]:
			var u: Array = P if nam == "vorher" else out
			var mx := 0.0
			var txt := ""
			var ss := 0.0
			for i in range(u.size() - 1):
				var d: Vector2 = u[i + 1] - u[i]
				var k := kippung((u[i] + u[i + 1]) * 0.5, d.normalized())
				mx = maxf(mx, k)
				if k > 0.45: txt += " %d m:%.2f" % [ss, k]
				ss += d.length()
			print("GL ", id, " ", nam, " lang ", int(ss), " groesste Neigung ", snappedf(mx, 0.01), " ueber 0.45:", txt)
		print("WEG ", id, " [" + ", ".join(PackedStringArray(out.map(func(v): return "Vector2(%.1f, %.1f)" % [v.x, v.y]))) + "]")
	quit()
