extends Node
## Kapitel 7: die Regeln des Kapitels (Schnittstelle wie kit_k6.gd). Aufgeteilt:
##   kit_k7_lia.gd     Lia als Begleiterin auf dem ganzen Weg, Filmschlüssel «lia7»
##   kit_k7_stufe.gd   Station 2: raeuberleiter → maggie_hinauf → lia_hochziehen
##   kit_k7_ring.gd    Station 5: ring_schauen (das Rätsel der drei Steine)
##   kit_k7_bellen.gd  Station 6: maggie_gang → bellen_folgen (Klangringe)
## Hier: Orte (kit_k7_orte.gd) → Aktionen, Trittsteine, Kanten (überall im Tal: «Hochklettern», wo eine Kante vor einem liegt),
## Efeu (G.sperren), Nischen-Funde (Fotografieren), Maggie bleibt im Tal, die Tageszeit je Szene, der leuchtende Punkt erst,
## wenn man lange steht (Entscheide «Führung»).
## Steuerung für Tests: {"do": "k3", "was": info | ring (seite, an) | lia (ort) | sofort (id) | kante}

const G = preload("res://scripts/kit_k7_gelaende.gd")
const O = preload("res://scripts/kit_k7_orte.gd")
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Lia = preload("res://scripts/kit_k7_lia.gd")
const Stufe = preload("res://scripts/kit_k7_stufe.gd")
const Ring = preload("res://scripts/kit_k7_ring.gd")
const Bellen = preload("res://scripts/kit_k7_bellen.gd")
const STEH_S := 20.0                   # s standing still until the glowing point helps
const KLETTERN := 2.15                 # m: higher edges need Lia
const UFER_NASS := 9.0                 # m round the ford: here the stream is deep

var kit
var par
var main
var welt = null
var lia
var stufe
var ring
var bellt                              # Station 6
var routen: Array = []                 # [PackedVector2Array …]: the trail, then the second lanes (G.SPUREN)
var fotos := {}                        # finds that were photographed
var _nischen: Array = []               # [points, half widths]
var _steh := 0.0
var _alt := Vector3.ZERO
var _pitch_alt := -1.0
var _pi := 0                           # the last index on the trail (local search)
var _klett := {}                       # an edge right in front (kante)
var _klett_t := 0.0
var _layer: CanvasLayer = null
var _root: Control = null
var _efeu := {}                        # passage -> [nodes of the ivy], pulled aside
var _trocken := Vector3.ZERO           # the last dry place at the ford
var _hund_ok := Vector3.ZERO
var _hund_ok_da := false
var _zeit_szene := ""


func _init(k) -> void:
	kit = k
	par = k.par
	main = k.main
	name = "kit_k7"
	process_priority = 98


func ort(n: String) -> Vector2:
	return O.ort(n)


func hoehe(p: Vector2) -> float:
	"""world height of what one stands on at a valley point"""
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return float(main.ground_y(w.x, w.z))


func bauen() -> void:
	welt = par.boden.welt if par.boden != null else null
	if kit.regie != null:                                   # the camera a little flatter: one sees the walls and the sky
		_pitch_alt = kit.regie.pitch
		kit.regie.pitch = 0.15
	_layer = CanvasLayer.new()
	_layer.layer = 117
	add_child(_layer)
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = UI.theme()
	_layer.add_child(_root)
	par._bedingung = func(a): return _bedingung(a)
	routen = [G.pfad]
	for S in G.SPUREN:
		var L := PackedVector2Array()
		for e in G._linie(S["p"], 1.0):
			L.append(Vector2(e[0], e[1]))
		routen.append(L)
	for N in G.NISCHEN:
		var ps := []
		for e in G._linie(N, 1.0):
			ps.append([Vector2(e[0], e[1]), float(e[2])])
		_nischen.append(ps)
	lia = Lia.new(self)
	stufe = Stufe.new(self)
	ring = Ring.new(self)
	bellt = Bellen.new(self)
	for n in [lia, stufe, ring, bellt]:
		add_child(n)
	_stufe_bauen()
	_steine_bauen()
	_ring_bauen()
	_bellen_bauen()
	_akt("zeichen_rast", ort("zeichen"), 2.8, "Den Felsen ansehen")
	_fotos_bauen()


func oberflaeche() -> Control:
	return _root


func _akt(id: String, p: Vector2, r: float, prompt_: String, extra := {}) -> void:
	"""an action of the chapter at a valley point; the words of the chapter data (kit_k7_daten.AKTIONEN) win, the place is ours"""
	var d := {"id": id, "art": id, "prompt": prompt_, "bedingung": id}
	for a in par.aktionen.duplicate():
		if str(a["id"]) == id:
			if (a["d"] as Dictionary).has("prompt"):
				d["prompt"] = a["d"]["prompt"]
			par.aktionen.erase(a)
	d.merge(extra, true)
	d["s"] = p.x
	d["q"] = p.y
	par.aktionen.append({"id": id, "art": str(d["art"]), "p": p, "r": r, "d": d})


func _stufe_bauen() -> void:
	var c := ort("stufe")
	var d := Vector2(-0.52, -0.854).normalized()
	for st in G.STUFEN:
		if str(st[0]) == "stufe":
			d = Vector2(st[4], st[5]).normalized()
	stufe.K = kante(c - d * 3.4, d, 6.5)
	if stufe.K.is_empty():
		push_error("Kapitel 7: keine Kante bei «stufe»")
		return
	_akt("raeuberleiter", stufe.fuss(1.0), 2.8, "Räuberleiter mit Lia")
	_akt("maggie_hinauf", stufe.oben(0.6), 3.6, "Maggie hinaufziehen")
	_akt("lia_hochziehen", stufe.oben(0.6), 3.6, "Lia die Hand geben")


func _steine_bauen() -> void:
	"""the stepping stones of the ford: what kit_figur.gd needs to jump from stone to stone, there and back"""
	var kette := []
	var i := 0
	for p in O.reihe("steine"):
		i += 1
		var id := "k7_stein_%d" % i
		var top: float = maxf(O.HOEHEN["steine"], 0.0)
		par.dinge[id] = {"d": {"id": id, "art": "stein", "s": p.x, "q": p.y}, "c": p, "top": top, "node": null, "decks": [par._deck(p, 0.46, 0.46, top)]}
		kette.append(id)
	var ufer := []
	for u in ["steine_ufer1", "steine_ufer2"]:              # the banks: goals of a jump too, but no stones
		var q := ort(u)
		par.dinge["k7_" + u] = {"d": {"id": "k7_" + u, "art": "ufer", "s": q.x, "q": q.y}, "c": q, "top": par._H(q.x, q.y), "node": null, "decks": []}
		ufer.append("k7_" + u)
	for u in ["steine_ufer1", "steine_ufer2"]:
		var q := ort(u)
		par.aktionen.append({"id": "k7_" + u, "art": "steine", "p": q, "r": 1.8,
			"d": {"id": "k7_" + u, "art": "steine", "kette": kette + ufer, "nach": [ort("steine_ufer2").x, ort("steine_ufer2").y]}})


func _welt_knoten(n: String) -> Node3D:
	if welt == null or not is_instance_valid(welt) or welt.holder == null:
		return null
	return welt.holder.find_child(n, true, false) as Node3D


func _ring_bauen() -> void:
	var b := _welt_knoten("stein_b")
	if b == null:
		b = _ersatz_steine()
	ring.bauen(ort("ring"), [ort("stein_a"), ort("stein_b_start"), ort("stein_c")], ort("durchgang5"), b, float(O.HOEHEN["ring_loch"]))
	_akt("ring_schauen", ort("ring_blick"), 2.2, "Durch den Ringstein schauen")
	var z := ort("durchgang5")
	_akt("efeu", z + (ort("stein_c") - z).normalized() * 1.6, 2.6, "Efeu zur Seite schieben")
	if G.SPERREN.has("durchgang5"):
		G.sperren["durchgang5"] = true
	if G.SPERREN.has("durchgang6"):
		G.sperren["durchgang6"] = true
	var z6 := ort("durchgang6")
	_akt("efeu6", z6 + (ort("hochfluh") - z6).normalized() * 1.6, 2.8, "Efeu zur Seite schieben", {"art": "efeu"})


func _ersatz_steine() -> Node3D:
	"""only while the world has no stones of its own (kit_k7_welt.gd: node «stein_b»): plain ones for the tests"""
	var out: Node3D = null
	for e in [["stein_a", 0.9, 0.42], ["stein_b_start", 1.5, 0.45], ["stein_c", 2.3, 0.5]]:
		var p := ort(e[0])
		var nd: Node3D = par.node(par.holder, Vector3(p.x, par._H(p.x, p.y), p.y))
		nd.name = "k7_ersatz_" + str(e[0])
		par.fels(par.part(nd, par.sphm(1.0, -1.0, 12), Vector3(0, float(e[1]) * 0.45, 0), Color(0.5, 0.5, 0.45), "stone", Vector3.ZERO, Vector3(e[2], float(e[1]) * 0.6, float(e[2]) * 0.8)))
		if str(e[0]) == "stein_b_start":
			out = nd
	return out


func _bellen_bauen() -> void:
	"""the way above Maggie: out of the blind lane, over the terrace, through the hidden passage, to the other end of the gang"""
	var w := PackedVector2Array()
	var l2: PackedVector2Array = routen[2]
	for i in range(l2.size() - 1, -1, -2):
		w.append(l2[i])
	var i0 := naechst_auf(G.pfad, ort("gabel2"))
	var i1 := naechst_auf(G.pfad, ort("gabel2_ende"))
	for i in range(i0, i1, 2):
		w.append(G.pfad[i])
	var l3: PackedVector2Array = routen[3]
	for i in range(0, l3.size(), 2):
		w.append(l3[i])
	w.append(ort("gang_aus"))
	bellt.bauen(ort("gang_ein"), ort("gang_aus"), w)
	_akt("maggie_gang", ort("gang_vor"), 3.2, "Maggie, such!")
	_akt("bellen_folgen", ort("gang_aus"), 0.0, "")


static func naechst_auf(L: PackedVector2Array, p: Vector2) -> int:
	var b := 0
	var bd := INF
	for i in range(L.size()):
		var d := p.distance_squared_to(L[i])
		if d < bd:
			bd = d
			b = i
	return b


func pfad_i(p: Vector2) -> int:
	"""the nearest point of the trail (near the last one first: quick)"""
	var b := _pi
	var bd := INF
	for i in range(maxi(0, _pi - 30), mini(G.pfad.size(), _pi + 31)):
		var d := p.distance_squared_to(G.pfad[i])
		if d < bd:
			bd = d
			b = i
	if bd > 144.0:
		b = naechst_auf(G.pfad, p)
	_pi = b
	return b


func in_nische(p: Vector2) -> bool:
	"""is the figure in a side place (not on the trail beside its mouth)?"""
	for ps in _nischen:
		if p.distance_to(ps[ps.size() / 2][0]) > 34.0:
			continue
		for i in range(6, ps.size()):
			if p.distance_to(ps[i][0]) < float(ps[i][1]) and G.pfad_d(p) > 5.0:
				return true
	return false


# =======================================================================================================================
# edges: where the ground jumps up 0.6 … 3 m and is flat again
# =======================================================================================================================
func kante(von: Vector2, d: Vector2, weit: float) -> Dictionary:
	"""the first edge from a valley point in the direction d: {fuss, kante_tal, ziel_tal (valley), kante, ziel (world, at the top),
	y0, y1 (world heights), h, dir} or {}"""
	var y := hoehe(von)
	var steigt := false
	var x0 := 0.0
	var y0 := y
	var i := 1
	while i * 0.1 <= weit:
		var x := i * 0.1
		i += 1
		var p := von + d * x
		var y2 := hoehe(p)
		if not steigt:
			if y2 - y > 0.11:
				steigt = true
				x0 = x - 0.1
				y0 = y
		elif y2 - y < 0.05:
			var h := y2 - y0
			if h > 0.6 and h < 6.0 and G.abstand(p.x, p.y) > 0.15 and absf(hoehe(p + d * 0.35) - y2) < 0.3:
				var xk := x
				while xk > x0 and hoehe(von + d * (xk - 0.05)) > y2 - 0.14:
					xk -= 0.05
				var zt := von + d * (xk + 0.55)
				var kt := von + d * xk
				return {"fuss": von + d * x0, "kante_tal": kt, "ziel_tal": zt, "dir": d, "h": h, "y0": y0, "y1": y2,
					"kante": _welt_y(kt, y2), "ziel": _welt_y(zt, hoehe(zt))}
			steigt = false
		if steigt and y2 - y0 > 6.0:
			return {}
		y = y2
	return {}


func _welt_y(p: Vector2, y: float) -> Vector3:
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return Vector3(w.x, y, w.z)


func _klettern_tick(dt: float, ein: Dictionary) -> Dictionary:
	"""«Hochklettern» at every edge of the valley one can reach (the ledges of the fork and of the band)"""
	_klett_t -= dt
	var f = kit.figur
	if f.zustand != "boden" or kit.steuer_maggie:
		_klett = {}
		return ein
	if _klett_t <= 0.0:
		_klett_t = 0.12
		_klett = {}
		var vw: Vector3 = f.vorne()
		var p: Vector2 = par.tal_von(f.pos())
		var K := kante(p, Vector2(vw.x, vw.z).normalized(), 1.9)
		if not K.is_empty() and float(K["h"]) < KLETTERN and p.distance_to(K["fuss"]) < 0.8 and par.aktion_bei(f.pos()).is_empty():
			_klett = K
	if not _klett.is_empty() and (bool(ein.get("aktion", false)) or bool(ein.get("sprung", false))):
		f._hochziehen(_klett["ziel"], _klett["kante"])
		_klett = {}
		ein = ein.duplicate()
		ein["aktion"] = false
		ein["sprung"] = false
		ein["mv"] = Vector2.ZERO
	return ein


func prompt() -> String:
	if ring != null and ring.an:
		return "Zurück" if ring.t_ein < 0.0 else ""
	return "Hochklettern" if not _klett.is_empty() else ""


# =======================================================================================================================
# hooks from kit_abenteuer.gd
# =======================================================================================================================
func schritt_start(_st: Dictionary) -> void:
	_steh = 0.0


func szene() -> String:
	return str(kit.daten.SZENEN[kit.szene_i]["id"]) if kit.szene_i >= 0 and kit.szene_i < kit.daten.SZENEN.size() else ""


func ziel():
	"""the compass and the glowing point: the goal of the step when it is near, else 14 m further on along the way"""
	if kit.figur == null or not kit.figur.ok():
		return null
	if bellt != null and bellt.an:
		return bellt.ort() + Vector3(0, 1.0, 0)
	var p: Vector2 = par.tal_von(kit.figur.pos())
	var zp = kit._ziel_p
	if zp is Vector3 and par.tal_von(zp).distance_to(p) < 18.0:
		return null
	var L: PackedVector2Array = G.pfad
	var i := pfad_i(p)
	if p.distance_to(L[i]) > 9.0:                           # on the upper way of the fork: along that one
		for r in range(1, routen.size()):
			var j := naechst_auf(routen[r], p)
			if p.distance_to(routen[r][j]) < p.distance_to(L[i]) and r == 1:
				L = routen[r]
				i = j
	var vor := 1
	if zp is Vector3 and L == G.pfad and naechst_auf(L, par.tal_von(zp)) < i:
		vor = -1
	var q: Vector2 = L[clampi(i + 14 * vor, 0, L.size() - 1)]
	return kit.punkt_auf(q.x, q.y)


func kein_marker() -> bool:
	if ring != null and ring.an:
		return true
	return _steh < STEH_S


func _bedingung(a: Dictionary) -> bool:
	var id := str(a["id"])
	if ring.an or stufe.laeuft():
		return false
	match id:
		"raeuberleiter", "maggie_hinauf", "lia_hochziehen":
			return stufe.bedingung(id)
		"ring_schauen":
			return not ring.geloest
		"efeu":
			return ring.geloest and not kit.erledigt.has("efeu")
		"efeu6":
			return bellt.an and not kit.erledigt.has("efeu6")
		"maggie_gang":
			return kit.hund != null and not kit.erledigt.has("maggie_gang") and not bellt._laeuft_hin
		"bellen_folgen":
			return false
		"zeichen_rast":
			return not kit.erledigt.has(id)
	var b := str(a["d"].get("bedingung", ""))
	if b.begins_with("nach:"):
		return kit.erledigt.has(b.substr(5))
	if b.begins_with("foto:"):
		return not fotos.has(b.substr(5))
	return true


func tick(dt: float, ein: Dictionary) -> Dictionary:
	if not kit.running or kit.phase in ["pause", "laden"]:
		return ein
	var p: Vector3 = kit.figur.pos()
	if p.distance_to(_alt) > 0.6:
		_alt = p
		_steh = 0.0
	else:
		_steh += dt
	_zeit_tick(dt)
	if lia.da == false and (kit.szene_i > 0 or kit.szene_i < 0) and kit.phase == "spiel":
		lia.holen(lia._hinter(3.0), par.tal_von(p))           # (a jump into a later scene: she is there already)
	lia.tick(dt)
	if kit.phase != "spiel":
		return ein
	if ring.an:
		ring.tick(dt, ein)
		return _nur_schauen(ein, false)
	if stufe.laeuft():
		stufe.tick(dt)
		return _nur_schauen(ein, true)
	stufe.tick(dt)
	bellt.tick(dt)
	ein = _klettern_tick(dt, ein)
	_furt_tick()
	if ein.has("mv") and kit.figur.zustand == "boden":
		ein["mv"] = _an_der_wand(ein["mv"], par.tal_von(p))
	return ein


func _nur_schauen(ein: Dictionary, umschauen: bool) -> Dictionary:
	var o := {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0}
	if umschauen:
		o["look"] = ein.get("look", Vector2.ZERO)
		o["zoom"] = ein.get("zoom", 0.0)
	return o


func _furt_tick() -> void:
	"""the ford: beside the stones one gets wet - a splash, back to the last dry place (a bank or a stone)"""
	var f = kit.figur
	var v: Vector2 = par.tal_von(f.pos())
	if v.distance_to(ort("steine")) > UFER_NASS or f.zustand != "boden":
		return
	var auf: String = par.ding_bei(f.pos())
	if auf == "" and G.bach_bei(v).x < G.BACH_W - 0.35:
		kit.ton("platsch")
		kit.merke("nass")
		f.nass += 1
		kit.hud.blende(0.6)
		kit.sag(kit.tx("Platsch! Nasse Füsse … zurück zum letzten Punkt."), "blinki")
		f.setzen(_trocken)
		f.geh_zu("boden")
	elif auf != "" or G.bach_bei(v).x > G.BACH_W + 0.6:
		_trocken = f.pos()


func _an_der_wand(mv: Vector2, p: Vector2) -> Vector2:
	"""running into the rock at an angle: along the wall instead of standing still in front of it"""
	var l := mv.length()
	if l < 0.05:
		return mv
	var v: Vector2 = p + mv / l * 0.7                       # (valley and world: the same directions, LAGER turned by 0)
	var k := 1.0 - smoothstep(0.35, 0.75, G.abstand(v.x, v.y))
	if k <= 0.0:
		return mv
	var n := G.grad_d(p, 0.6)
	var rein := -mv.dot(n)
	if rein <= 0.0 or rein > 0.93 * l:                      # straight at it: one stops
		return mv
	return (mv + n * (rein + 0.12 * l) * k).normalized() * l


func _process(_dt: float) -> void:
	_blende_tick()
	_maggie_im_tal()


func _blende_tick() -> void:
	"""from a film back to the follow camera: never through the rock (the narrow gap) - there a cut instead of the soft way"""
	if not kit.running or kit.regie == null or kit.regie.art != "folge" or float(kit.regie._blend) <= 0.0:
		return
	var v: Vector3 = par.VL(main.view_cam.global_position)
	if G.nah(v.x, v.z) and v.y < G.hoehe(v.x, v.z) + 0.7 and G.abstand(v.x, v.z) < 0.3:
		kit.regie._blend = 0.0


func _maggie_im_tal() -> void:
	"""Maggie steered freely stays in the valley (kit.maggie_boden_frei does not know the walls of Kapitel 7)"""
	if not kit.running or kit.hund == null or kit.hund.hund == null or not is_instance_valid(kit.hund.hund):
		return
	var w: Vector3 = kit.hund.welt()
	var v: Vector2 = par.tal_von(w)
	if not kit.maggie_gesteuert:
		_hund_ok_da = false
		if kit.hund.modus == "folgen" and str(kit.hund.zustand_hund) == "folgen" and G.abstand(v.x, v.y) < -0.1 and kit.hund.hund.visible:
			var q: Vector2 = lia._hinter(1.3)                 # (the start and the checkpoints put her 1.9 m beside: in the gap that is rock)
			kit.hund.setzen_welt(par.W(par.G(q.x, q.y)))
		return
	if _hund_ok_da and _hund_ok.distance_to(w) < 6.0 and (G.abstand(v.x, v.y) < 0.35 or absf(w.y - _hund_ok.y) > 0.5):
		kit.hund.place(kit.hund.hund, kit.hund.VL(_hund_ok) * Vector3(1, 0, 1))
		kit.hund.hund.cur_speed = 0.0
	else:
		_hund_ok = w
		_hund_ok_da = true


func maggie_sperre() -> String:
	if bellt.an or bellt._laeuft_hin or stufe.laeuft() or ring.an:
		return "Maggie gehört gerade zur Geschichte"
	return ""


func maggie_frei(a: Vector2, b: Vector2) -> bool:
	"""can she run straight there: never through the rock, no step she cannot jump"""
	var n := maxi(1, int(ceil(a.distance_to(b) / 0.5)))
	var h := hoehe(a)
	for i in range(n + 1):
		var q := a.lerp(b, float(i) / n)
		if G.abstand(q.x, q.y) < 0.1:
			return false
		var h2 := hoehe(q)
		if absf(h2 - h) > 0.75:
			return false
		h = h2
	return true


func maggie_boden(von: Vector2, nach: Vector2, _y := 0.0):
	"""steering Maggie: anywhere in the valley, never into the rock"""
	return null if G.abstand(nach.x, nach.y) > 0.35 and absf(hoehe(nach) - hoehe(von)) < 0.5 else false


func bellen(w: Vector3, n := 2) -> void:
	"""a bark at a world point, a bit louder: she is under the rock, not to be seen (maggie_hund.bellen barks from Maggie herself)"""
	if kit.hund == null:
		return
	var notes := []
	for i in range(n):
		notes.append([i * 0.28, 0.16, 720.0, 520.0, 1.0])
	kit.hund.bell_ms = Time.get_ticks_msec()
	kit.hund.sound(kit.hund.VL(w), "bark", notes, 2.0, -8.0)


func kugeln_welt() -> Array:
	return welt.kugeln_welt() if welt != null and is_instance_valid(welt) else []


func haltung_erlaubt() -> bool:
	return not ring.an and not stufe.laeuft()


func film(e: Dictionary, sprung: bool) -> void:
	match str(e.get("k", "")):
		"lia7":
			if bool(e.get("weg", false)):
				lia.weg_()
				return
			var o := str(e.get("ort", "spalt"))
			if o == "spalt" and O.ANKER.has("spalt_lia"):
				o = "spalt_lia"
			var p := ort(o)
			var b: Vector2 = ort(str(e["blick"])) if e.has("blick") else par.tal_von(kit.figur.pos())
			if p.distance_to(b) < 0.8 and not e.has("blick"):   # (the figure stands on the anchor: beside it)
				p = lia_neben(p)
			lia.holen(p, b)
			if lia.modus == "wartet" and not stufe.laeuft() and (stufe.fertig_alles() or not kit.erledigt.has("raeuberleiter")):
				lia.modus = "folgen"
		"efeu7":
			_efeu_auf(str(e.get("ort", "durchgang5")), sprung)


func lia_neben(p: Vector2) -> Vector2:
	for r in [1.4, 1.1]:
		for k in range(8):
			var q: Vector2 = p + Vector2(r, 0).rotated(TAU * k / 8.0)
			if Lia.frei(q, 0.4) and absf(hoehe(q) - hoehe(p)) < 0.5:
				return q
	return p


# =======================================================================================================================
# actions
# =======================================================================================================================
var _fertig_jetzt := {}


func fertig(id: String) -> void:
	"""an action that takes a while is really done now (kit.aktion_fertig calls aktion() again)"""
	_fertig_jetzt[id] = true
	kit.aktion_fertig(id)
	_fertig_jetzt.erase(id)


func _nicht_erledigt(id: String) -> void:
	kit.erledigt.erase(id)
	par.erledigt.erase(id)


func aktion(art: String, ak: Dictionary) -> void:
	var id := str(ak.get("id", ""))
	if _fertig_jetzt.has(id):
		return
	match art:
		"raeuberleiter", "maggie_hinauf", "lia_hochziehen":
			_nicht_erledigt(id)
			stufe.start(id)
		"ring_schauen":
			_nicht_erledigt(id)
			ring.start()
		"efeu":
			var o := "durchgang5" if id == "efeu" else "durchgang6"
			_nicht_erledigt(id)
			var z: Vector2 = ort(o) - par.tal_von(kit.figur.pos())
			kit.figur.a.heading = atan2(-z.x, -z.y)
			kit.figur.a.rotation.y = kit.figur.a.heading
			kit.figur.a.aktion("hebel", 1.6)
			kit.ton("klettern")
			get_tree().create_timer(0.7).timeout.connect(func():
				if kit.running:
					_efeu_auf(o, false)
					fertig(id))
		"maggie_gang":
			_nicht_erledigt(id)
			bellt.hinein()
		"zeichen_rast":
			kit.figur.a.aktion("zeigen", 1.6)
			kit.ton("fund")
		"foto_fund":
			_foto_fund(str(ak["d"].get("foto", "")))


func abschnitt_fertig(id: String) -> bool:
	"""«Zum nächsten Abschnitt springen»: the puzzle really ends"""
	match id:
		"raeuberleiter", "maggie_hinauf", "lia_hochziehen":
			stufe.sofort(id)
		"ring_schauen":
			ring.loesen()
		"efeu", "efeu6":
			_efeu_auf("durchgang5" if id == "efeu" else "durchgang6", true)
			fertig(id)
		"maggie_gang":
			bellt._laeuft_hin = true
			bellt._drin()
		"bellen_folgen":
			_efeu_auf("durchgang6", true)
			var p := lia_neben(ort("gang_aus"))
			kit.figur.setzen(par.W(par.G(p.x, p.y)))
			kit.figur.geh_zu("boden")
			bellt.fertig()
		_:
			return false
	return true


func _efeu_auf(o: String, sofort: bool) -> void:
	"""the ivy goes aside: the passage is open (kit_k7_gelaende.sperren), the plants swing away"""
	if o == "durchgang5":
		ring.strich_weg()
	if welt != null and is_instance_valid(welt) and welt.has_method("efeu_auf"):
		welt.efeu_auf(o, 0.0 if sofort else 1.8)
		G.sperren[o] = false
		return
	G.sperren[o] = false
	var n := _welt_knoten("efeu_" + o)
	if n == null:
		return
	if sofort or not n.is_inside_tree():
		n.visible = false
		return
	var tw := n.create_tween().set_parallel(true)
	var i := 0
	for c in n.get_children():
		if c is Node3D:
			var sd := 1.0 if i % 2 == 0 else -1.0
			tw.tween_property(c, "position", (c as Node3D).position + Vector3(0.9 * sd, -0.25, 0), 1.1).set_trans(Tween.TRANS_SINE)
			tw.tween_property(c, "scale", (c as Node3D).scale * Vector3(0.25, 1.0, 1.0), 1.1).set_trans(Tween.TRANS_SINE)
			i += 1
	if i == 0:
		tw.tween_property(n, "scale", Vector3(0.05, 1.0, 0.05), 1.1)
	tw.chain().tween_callback(func(): n.visible = false)


# ---- the side places: photographed, nothing taken ----------------------------------------------------------------------
func _fotos_bauen() -> void:
	for f in kit.daten.get_script_constant_map().get("FOTOS", []):
		var id := str(f[0])
		var p := ort(id) if O.ANKER.has(id) else Vector2(float(f[1]), float(f[2]))
		par.aktionen.append({"id": "foto_" + id, "art": "foto_fund", "p": p, "r": maxf(3.2, float(f[7])) if f.size() > 7 else 3.2,
			"d": {"id": "foto_" + id, "art": "foto_fund", "prompt": "Fotografieren", "einmal": true, "bedingung": "foto:" + id, "foto": id}})


func _foto_fund(id: String) -> void:
	fotos[id] = true
	kit.funde[id] = true
	kit.foto()
	for f in kit.daten.FOTOS:
		if str(f[0]) == id:
			kit.hud.toast(T.t("Foto: %s") % T.t(str(f[4])), 3.0)
			kit.sag(kit.tx(str(f[5])), "blinki")
	kit.ton("fund")


func foto() -> void:
	"""a photo (P / «Foto»): beside a find it counts like «Fotografieren»"""
	var v: Vector2 = par.tal_von(kit.figur.pos())
	for a in par.aktionen:
		if str(a["art"]) == "foto_fund" and not fotos.has(str(a["d"]["foto"])) and v.distance_to(a["p"]) < float(a["r"]):
			kit.erledigt["foto_" + str(a["d"]["foto"])] = true
			par.erledigt["foto_" + str(a["d"]["foto"])] = true
			_foto_fund(str(a["d"]["foto"]))
			return
	kit.hud.toast(kit.tx("Foto im Rucksack (Tagebuch)"), 2.5)


# ---- the hour ------------------------------------------------------------------------------------------------------------
func _zeit_tick(dt: float) -> void:
	"""like Kapitel 6: the day runs on slowly towards the hour of the scene; after a jump at least halfway from the scene before"""
	var Z: Dictionary = kit.daten.get_script_constant_map().get("ZEITEN", {})
	if Z.is_empty():
		return
	var sz := szene()
	var z := float(Z.get(sz, -1.0))
	var h: float = main.hour()
	if sz != _zeit_szene:
		_zeit_szene = sz
		var ids: Array = Z.keys()
		var i := ids.find(sz)
		if i > 0 and z >= 0.0 and h < float(Z[ids[i - 1]]):
			h = lerpf(float(Z[ids[i - 1]]), z, 0.5)
			main.set_hour(h)
	if z >= 0.0 and h < z:
		main.set_hour(minf(z, h + dt * 0.004))


# =======================================================================================================================
# remote control, state, cleaning up
# =======================================================================================================================
func control(d: Dictionary) -> Dictionary:
	match str(d.get("was", "info")):
		"ring":                                             # tests, pictures: {an, seite}
			if d.has("an") and bool(d["an"]) != ring.an:
				if bool(d["an"]):
					ring.start()
				else:
					ring.ende()
			ring._knopf = float(d.get("seite", 0.0))
		"lia":
			film({"k": "lia7", "ort": str(d.get("ort", "spalt"))}, true)
		"sofort":
			return {"ok": abschnitt_fertig(str(d.get("id", ""))), "info": info()}
	return {"ok": true, "info": info()}


func info() -> Dictionary:
	return {"steh": snappedf(_steh, 0.1), "welt": welt.info() if welt != null and is_instance_valid(welt) else {}, "lia": lia.info(),
		"stufe": stufe.ablauf, "ring": ring.info(), "bellen": bellt.info(), "fotos": fotos.keys(), "klettern": not _klett.is_empty(),
		"sperren": G.sperren.duplicate()}


func aufraeumen() -> void:
	if kit != null and kit.get("regie") != null and _pitch_alt >= 0.0:
		kit.regie.pitch = _pitch_alt
	if kit != null and kit.figur != null and kit.figur.ok():
		kit.figur.a.visible = true
	G.sperren.clear()
	if _layer != null and is_instance_valid(_layer):
		_layer.queue_free()
	if par != null:
		par._bedingung = Callable()
