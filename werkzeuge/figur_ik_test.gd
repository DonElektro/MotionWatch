extends SceneTree
## «Klettern und Hüpfen echt» (Besitzer 28.11.2026): die Spielfigur (kit_figur.gd, anim_mensch.gd, figur_paket.gd) mit dem
## Menschen-Paket auf einer kleinen Bühne, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/figur_ik_test.gd" -- --no-update --no-tour
## Prüft: Leiter - Hände und Füsse auf den Sprossen (Knochen höchstens 3 cm vom Punkt), immer nur ein Glied unterwegs, Reihenfolge
## rechter Fuss · linke Hand · linker Fuss · rechte Hand, oben über die Kante; Felsstufe - die Hände bleiben an der Kante,
## das Knie auf der Kante, oben; kleine Stufe - Füsse auf der Stufe; Sprünge (Stand, Anlauf, Trittsteine) - nie eine Sohle
## mehr als 2 cm im Boden, Ansatz vor dem Sprung, Landung abfedern; Kleider - Futter unter langen Kleidern, Schuh ohne Zehen.
## Ende: «Figur-IK-Test OK» oder «SCRIPT ERROR: Figur-IK-Test: …» (Exit-Code 0 / 1).

const KitFigur = preload("res://scripts/kit_figur.gd")

var errs: Array = []
var m: Node3D
var kit
var fig
var boxes: Array = []        # [x0, x1, z0, z1, top]
var dips: Array = []         # [x0, x1, z0, z1, y]
var plan: Array = []
var si := -1
var st := {}
var mx := {}                 # worst values: key -> float
var leiter_folge: Array = []
var leiter_zwei := 0
var ansatz_gesehen := false
var landung_gesehen := false
var stein_balance := false
var t_all := 0.0
var kette_s := -1.0
var einbein_n := 0
var schleif := 0.0


class Par extends RefCounted:
	var dinge := {}
	var aktionen: Array = []
	var gefahren: Array = []
	var bruecke = null
	var gy: Callable
	func tal_von(w: Vector3) -> Vector2: return Vector2(w.x, w.z)
	func tal(s: float, q: float) -> Vector2: return Vector2(s, q)
	func sq(c: Vector2) -> Vector2: return c
	func sq_von(w: Vector3) -> Vector2: return Vector2(w.x, w.z)
	func welt_abs(s: float, q: float, h: float) -> Vector3: return Vector3(s, h, q)
	func welt(s: float, q: float) -> Vector3: return Vector3(s, gy.call(s, q), q)
	func top_welt(id: String) -> float: return float(dinge[id]["top"])
	func yaw_achse() -> float: return -PI / 2.0
	func gefahr_bei(w: Vector3) -> Dictionary:
		for g in gefahren:
			if w.x > g[0] and w.x < g[1] and w.z > g[2] and w.z < g[3] and ding_bei(w) == "":
				return {"art": g[4]}
		return {}
	func ding_bei(w: Vector3, pad := 0.0) -> String:
		for id in dinge:
			var e: Dictionary = dinge[id]
			if e.has("deck"):
				var b: Array = e["deck"]
				if w.x > b[0] - pad and w.x < b[1] + pad and w.z > b[2] - pad and w.z < b[3] + pad:
					return str(id)
		return ""
	func kante_bei(_w: Vector3, _dir: Vector3, _reich: float) -> String: return ""      # (registered edges: kit_klettern_test.gd)
	func aktion_bei(w: Vector3, _n := true) -> Dictionary:
		var v := tal_von(w)
		var best := {}
		var bd := 1.0e9
		for a in aktionen:
			var dd: float = v.distance_to(a["p"])
			if dd < float(a["r"]) and dd < bd:
				bd = dd
				best = a
		return best


class Kit extends Node:
	var main
	var par
	var figur
	var weg := PackedVector2Array()
	var daten = null
	var uhr := 0.0
	var phase := "spiel"
	var film_move := Vector2.ZERO
	var film_run := false
	var film_hang := false
	var nach_klettern := {}
	var ein := {}
	var nass := 0
	var checkpoint := Vector3.ZERO
	func _process(dt: float) -> void:
		uhr += dt
		if figur != null and figur.ok():
			figur.vor(dt, ein)
	func ton(_a = null, _b = null) -> void: pass
	func musik(_a = null) -> void: pass
	func sag(_a = null, _b = null, _c = null) -> void: pass
	func tx(s: String) -> String: return s
	func tal_dir_welt(v: Vector2) -> Vector2: return v
	func aktion_fertig(_id) -> void: pass
	func wasser(_p) -> void: nass += 1
	func zurueck_zum_checkpoint() -> void:
		figur.setzen(checkpoint, figur.a.heading)
		figur.geh_zu("boden")


class Spaet extends Node:
	var cb: Callable
	func _process(dt: float) -> void:
		cb.call(dt)


func _initialize() -> void:
	load("res://scripts/figur_paket.gd").mode = "an"
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	_setup.call_deferred()


func _fehler(s: String) -> void:
	errs.append(s)
	print("FEHLER: ", s)


func _setup() -> void:
	for i in range(60):
		await process_frame
	await create_timer(1.0).timeout
	m.process_mode = Node.PROCESS_MODE_DISABLED
	m.ob_grid = {}
	m.ground_fn = Callable(self, "gy")
	# the stage: a rock step 1.4 m, a wall 2.4 m with a ladder, a small step 0.5 m, a stone 0.45 m, a brook with stones
	boxes.append([-2.0, 0.0, -2.0, 2.0, 1.4])
	boxes.append([2.5, 4.5, -2.0, 2.0, 2.4])
	boxes.append([6.6, 7.6, -2.0, 2.0, 0.5])
	boxes.append([13.0, 13.8, -0.5, 0.5, 0.45])
	dips.append([16.0, 19.4, -3.0, 3.0, -0.35])
	for sx in [16.9, 17.9, 18.8]:
		boxes.append([sx - 0.3, sx + 0.3, -0.3, 0.3, 0.2])
	kit = Kit.new()
	kit.main = m
	var par := Par.new()
	par.gy = Callable(self, "gy")
	kit.par = par
	kit.process_priority = -20
	root.add_child(kit)
	par.dinge["fels"] = {"top": 1.4, "d": {"s": -1.0, "q": 0.0, "ls": 1.0, "lq": 2.0}, "deck": [-2.0, 0.0, -2.0, 2.0]}
	par.dinge["leiter"] = {"top": 2.4, "c": Vector2(2.5, 0.0), "sprosse0": 0.3, "sprosse_d": 0.3, "sprosse_ab": 0.28, "wand_ab": 0.38}
	par.aktionen.append({"id": "fels", "art": "kante", "p": Vector2(-2.4, 0.0), "r": 1.0, "d": {"ding": "fels"}})
	par.aktionen.append({"id": "leiter", "art": "leiter", "p": Vector2(2.0, 0.0), "r": 0.9, "d": {"ding": "leiter", "oben": [3.0, 0.0]}})
	par.gefahren.append([16.0, 19.4, -3.0, 3.0, "wasser"])
	var kette := []
	for i in range(3):
		var sx2: float = [16.9, 17.9, 18.8][i]
		par.dinge["st%d" % i] = {"top": 0.2, "c": Vector2(sx2, 0.0), "deck": [sx2 - 0.3, sx2 + 0.3, -0.3, 0.3]}
		kette.append("st%d" % i)
	par.aktionen.append({"id": "steine", "art": "steine", "p": Vector2(15.6, 0.0), "r": 0.9, "d": {"kette": kette, "nach": [20.1, 0.0]}})
	fig = KitFigur.new(kit)
	kit.figur = fig
	fig.bauen("enkelin", Vector3(-5.0, 0, 0), -PI / 2.0)
	fig.geh_zu("boden")
	kit.checkpoint = Vector3(-5.0, 0, 0)
	if fig.a.fig == null or not fig.a.fig.has_method("ik_nach"):
		_fehler("die Figur kommt nicht aus dem Menschen-Paket (%s)" % str(fig.a.fig))
		_ende()
		return
	_kleider()
	plan = [
		["geh", -2.45, 0.0, false], ["aktion"], ["pruef_y", 1.4, "Felsstufe: oben"],
		["geh", -0.35, 0.0, false], ["sprung", 1.0, 0.0], ["warte", 0.4],
		["geh", 2.08, 0.0, false], ["leiter"], ["pruef_y", 2.4, "Leiter: oben auf der Wand"],
		["geh", 4.25, 0.0, false], ["sprung", 1.0, 0.0], ["warte", 0.4],
		["geh", 7.3, 0.0, false], ["pruef_y", 0.5, "Kleine Stufe: oben"], ["geh", 8.8, 0.0, false], ["warte", 0.4],
		["geh", 10.0, 0.0, false], ["sprung", 0.0, 0.0], ["warte", 0.4],
		["geh", 12.45, 0.0, false, 0.12], ["sprung", 1.0, 0.0], ["warte", 0.5], ["sprung", 1.0, 0.0], ["warte", 0.4],
		["geh", 15.5, 0.0, false], ["warte", 0.3],
		["kette", 1.0, 0.0, 3.0], ["warte", 0.5], ["pruef_trocken"],
		["geh", 20.5, 3.8, false], ["geh", 15.3, 3.8, true], ["geh", 15.5, 0.0, false], ["warte", 0.3],
		["sprung", 1.0, 0.0], ["warte", 0.8], ["sprung", 1.0, 0.0], ["warte", 0.8], ["sprung", 1.0, 0.0], ["warte", 0.8],
		["sprung", 1.0, 0.0], ["warte", 0.8], ["pruef_trocken"],
		["geh", 20.5, 3.8, false], ["geh", 11.0, 3.8, true, 0.2], ["sprung", -1.0, 0.0], ["warte", 0.8], ["ende"]]
	var sp := Spaet.new()
	sp.process_priority = 95
	sp.cb = Callable(self, "_spaet")
	root.add_child(sp)


func gy(x: float, z: float) -> float:
	var h := 0.0
	for d in dips:
		if x > d[0] and x < d[1] and z > d[2] and z < d[3]:
			h = minf(h, d[4])
	for b in boxes:
		if x > b[0] and x < b[1] and z > b[2] and z < b[3]:
			h = maxf(h, b[4])
	return h


func _kleider() -> void:
	"""the lining under long clothes (gaps of the pack) and the shoe without toes"""
	var FM = load("res://scripts/figur_mensch.gd")
	var fg = fig.a.fig
	if not fg.has_method("hood"):
		return                                            # (Quaternius pack: nothing to check)
	var parts: Dictionary = FM._ms["bodies"][fg.body_key]["parts"]
	var mesh: Mesh = fg.mi.mesh
	for si2 in range(mesh.get_surface_count()):
		var nm := str(mesh.surface_get_material(si2).resource_name) if mesh.surface_get_material(si2) != null else ""
		var n: int = (mesh.surface_get_arrays(si2)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		if nm == "hose" and not fg._short[0]:
			var n0: int = (parts["hose"][Mesh.ARRAY_VERTEX] as PackedVector3Array).size() + (parts["hosenbein"][Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
			if n <= n0:
				_fehler("Kleider: kein Futter unter der langen Hose (%d Punkte, Teile %d)" % [n, n0])
		if nm == "schuh":
			var V0: PackedVector3Array = parts["schuh"][Mesh.ARRAY_VERTEX]
			var V1: PackedVector3Array = mesh.surface_get_arrays(si2)[Mesh.ARRAY_VERTEX]
			var moved := 0
			for i in range(mini(V0.size(), V1.size())):
				if V0[i].distance_to(V1[i]) > 0.0015:
					moved += 1
			if moved < V0.size() / 4:
				_fehler("Kleider: der Schuh hat noch die Form des Fusses (%d von %d Punkten geglättet)" % [moved, V0.size()])


func _spaet(dt: float) -> void:
	if fig == null or not fig.ok():
		return
	fig.nach(dt, kit.ein)
	t_all += dt
	_messen()
	_regie(dt)
	if t_all > 150.0:
		_fehler("Zeit abgelaufen bei Schritt %d %s (Zustand %s)" % [si, str(plan[si]) if si < plan.size() else "", fig.zustand])
		_ende()


func _max(k: String, v: float) -> void:
	mx[k] = maxf(float(mx.get(k, -1.0)), v)


func _messen() -> void:
	var fg = fig.a.fig
	var A = fig.a.anim
	for i in range(2):                                    # no sole under the ground
		var fw = fg.fuss_welt(i)
		if fw is Vector3:
			_max("unter", gy(fw.x, fw.z) - fw.y)
	for k in fg.ik_fehler:                                # bone -> its point, when the point counts fully
		_max("ik_" + str(k).substr(0, 1) + "_" + fig.zustand, float(fg.ik_fehler[k]))
		if float(fg.ik_fehler[k]) > 0.03 and OS.get_environment("IK_DEBUG") != "":
			print("IKDBG %s %.3f %s %s f=%.2f" % [k, float(fg.ik_fehler[k]), fig.zustand, str(fig.akt.get("art", "")), fig.t / maxf(float(fig.akt.get("dauer", 1.0)), 0.01)])
	if A.akt == "ansatz":
		ansatz_gesehen = true
	if A.akt == "landung":
		landung_gesehen = true
		if fig._land.get("einbein", false) and fig.t < 0.05:
			einbein_n += 1
	if fig.zustand in ["boden", "luft"] and (fig._land.get("einbein", false) or fig._ansatz.get("kette", false) or fig._flug.get("stein", false)):
		var lb: int = int(fig._land.get("bein", fig._ansatz.get("stand", -1)))
		if fig.zustand == "luft" and float(kit.uhr) - float(fig._flug.get("t0", 0.0)) < 0.12:
			lb = 1 - int(fig._flug.get("bein", 0))
		if lb >= 0 and fig._puffer > 0.0:                 # in the rhythm: the free foot never scrapes the stone
			var ff = fg.fuss_welt(1 - lb)
			if ff is Vector3 and fig.par.ding_bei(ff) != "":
				schleif = minf(schleif if schleif != 0.0 else 9.0, ff.y - gy(ff.x, ff.z))
		if fig._land.get("klein", false):
			stein_balance = true
	if fig.zustand == "leiter" and fig.t > 0.4:
		var p: float = fig.akt["p"]
		var unterwegs := []
		for j in range(4):
			var gl: Vector2 = fig._leiter_glied(j, p)
			if gl.y > 0.02:
				unterwegs.append(j)
			else:                                         # a limb that holds: exactly on its rung
				var pt: Vector3 = fig._leiter_punkt(j, gl.x, 0.0)
				var b: Vector3 = fig.akt["base"]
				var hh: float = pt.y - b.y
				if hh > 0.05:
					var rung: float = float(fig.akt["r0"]) + round((hh - 0.02 - float(fig.akt["r0"])) / float(fig.akt["dd"])) * float(fig.akt["dd"])
					_max("sprosse", absf(hh - 0.02 - rung))
		if unterwegs.size() > 1:
			leiter_zwei += 1
		if unterwegs.size() == 1 and (leiter_folge.is_empty() or leiter_folge[-1] != unterwegs[0]):
			leiter_folge.append(unterwegs[0])


func _regie(dt: float) -> void:
	var ein := {}
	if si < 0 or bool(st.get("fertig", false)):
		si += 1
		st = {"t": 0.0}
		if si >= plan.size():
			_ende()
			return
	var s: Array = plan[si]
	st["t"] = float(st["t"]) + dt
	var tt: float = st["t"]
	var z: String = fig.zustand
	match str(s[0]):
		"warte":
			st["fertig"] = tt >= float(s[1])
		"geh":
			var p: Vector3 = fig.pos()
			var d := Vector2(float(s[1]) - p.x, float(s[2]) - p.z)
			var tol: float = float(s[4]) if s.size() > 4 else 0.25
			if d.length() < tol or tt > 12.0:
				st["fertig"] = true
			elif z == "boden":
				ein["mv"] = d.normalized()
				ein["run"] = bool(s[3])
		"aktion", "leiter":
			if not st.has("los"):
				ein["aktion"] = true
				st["los"] = true
			elif z != "boden":
				st["weg"] = true
				if str(s[0]) == "leiter":
					ein["vor"] = 1.0
			elif st.has("weg") or tt > 2.0:
				st["fertig"] = true
		"sprung":
			if not st.has("los"):
				ein["sprung"] = true
				ein["mv"] = Vector2(float(s[1]), float(s[2]))
				ein["run"] = fig.a.ctl_run
				st["los"] = true
			elif z != "boden":
				st["weg"] = true
			elif st.has("weg") or tt > 3.0:
				st["fertig"] = true
		"kette":                                          # the button held: stone after stone without a stop
			if not st.has("t0"):
				st["t0"] = t_all
			ein["sprung"] = tt < float(s[3])
			ein["mv"] = Vector2(float(s[1]), float(s[2]))
			if fig.pos().x > 19.5 and z == "boden" and not st.has("drueben"):
				st["drueben"] = true
				kette_s = t_all - float(st["t0"])
			st["fertig"] = tt >= float(s[3]) and z == "boden"
		"pruef_y":
			if absf(fig.pos().y - float(s[1])) > 0.12:
				_fehler("%s (y %.2f statt %.2f)" % [s[2], fig.pos().y, float(s[1])])
			st["fertig"] = true
		"pruef_trocken":
			if kit.nass > 0 or fig.pos().x < 19.5:
				_fehler("Trittsteine: nicht trocken hinüber (nass %d, x %.2f)" % [kit.nass, fig.pos().x])
			st["fertig"] = true
		"ende":
			_ende()
			return
	kit.ein = ein


var _fertig := false

func _ende() -> void:
	if _fertig:
		return
	_fertig = true
	var tx := []
	for k in mx:
		tx.append("%s %.3f" % [k, float(mx[k])])
	print("Messung: ", ", ".join(tx))
	print("Leiter: Reihenfolge ", leiter_folge.slice(0, 12), ", Bilder mit zwei Gliedern unterwegs: ", leiter_zwei)
	if float(mx.get("unter", 0.0)) > 0.02:
		_fehler("eine Sohle %.1f cm im Boden (höchstens 2 cm)" % (float(mx["unter"]) * 100.0))
	for k in mx:
		var tol := 0.05 if str(k).begins_with("ik_h") else 0.03   # hands: the arm may just reach (pack bodies differ)
		if str(k).begins_with("ik_") and float(mx[k]) > tol:
			_fehler("%s: Knochen %.1f cm vom Punkt (höchstens %.0f cm)" % [k, float(mx[k]) * 100.0, tol * 100.0])
	for k2 in ["ik_h_leiter", "ik_f_leiter", "ik_h_klettern", "ik_f_klettern", "ik_k_klettern", "ik_f_boden"]:
		if not mx.has(k2):
			_fehler("nicht gemessen: %s (Hände / Füsse nie ganz auf ihren Punkten)" % k2)
	if float(mx.get("sprosse", 1.0)) > 0.005:
		_fehler("Leiter: ein Glied neben der Sprosse (%.3f m)" % float(mx.get("sprosse", 1.0)))
	if leiter_zwei > 0:
		_fehler("Leiter: %d Bilder mit zwei Gliedern zugleich unterwegs" % leiter_zwei)
	var soll := [1, 2, 0, 3]                               # right foot, left hand, left foot, right hand
	if leiter_folge.size() < 6:
		_fehler("Leiter: zu wenige Schritte (%s)" % str(leiter_folge))
	else:
		var i0: int = soll.find(int(leiter_folge[0]))
		for i in range(leiter_folge.size()):
			if int(leiter_folge[i]) != soll[(i0 + i) % 4]:
				_fehler("Leiter: Reihenfolge %s (gegengleich: rechter Fuss, linke Hand, linker Fuss, rechte Hand)" % str(leiter_folge))
				break
	if not ansatz_gesehen:
		_fehler("Sprung: kein Ansatz (in die Knie) vor dem Absprung")
	if not landung_gesehen:
		_fehler("Sprung: keine Landung (abfedern)")
	if kette_s < 0.0 or kette_s > 3.5:
		_fehler("Trittsteine im Rhythmus: 3 Steine + Ufer in %.2f s (höchstens 3.5 s mit dem Anlauf, ohne Halt)" % kette_s)
	if einbein_n < 3:
		_fehler("Trittsteine: Landung auf einem Fuss nur %d Mal" % einbein_n)
	if schleif != 0.0 and schleif < 0.05:
		_fehler("Trittsteine: der freie Fuss streift den Stein (%.3f m)" % schleif)
	print("Trittsteine: Kette %.2f s, Landungen auf einem Fuss %d, freier Fuss mindestens %.2f m über dem Stein" % [kette_s, einbein_n, schleif])
	if not stein_balance:
		_fehler("Trittsteine: kein Ausbalancieren auf dem Stein")
	if errs.is_empty():
		print("Figur-IK-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Figur-IK-Test: " + "; ".join(errs))
		quit(1)
