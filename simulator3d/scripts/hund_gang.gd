extends Node
## Hund-Gang (Besitzer 29.11.2026, Fragebogen «Hund steuern»): bewegt Maggie (actor.gd «dog» mit dem Körper aus
## maggie_hund.gd: Modell mit Skelett ab «mittel», Grundformen in Lite) selbst - Schritt, Trab, Galopp mit Flugphase,
## Sprünge, Schwimmen und die Posen der Tricks (hund_tricks.gd). Der Actor steht dafür auf «puppet» (nur noch Augen,
## Kontaktschatten, Wärmebild); dieser Knoten setzt jedes Bild Ort, Richtung, Körper, Kopf, Schwanz und die Gelenke.
##
## Biomechanik (Jack-Russell-gross, Schulterhöhe ≈ 31 cm):
##   * Gangart nach Tempo mit Hysterese, Grenzen nach der Froude-Zahl Fr = v² / (g · h) (Alexander & Jayes 1983):
##     Schritt bis ≈ 1.1 m/s (Fr ≈ 0.4), Trab bis ≈ 2.8 m/s (Fr ≈ 2.6), darüber Galopp. Zurück je etwas tiefer.
##   * Fussfolge (Zeitpunkt des Aufsetzens im Zyklus, 0 = hinten links): Schritt lateral (HL 0, VL .25, HR .5, VR .75,
##     Stützdauer 64 %), Trab diagonal (VL+HR, VR+HL, 42 %), Rotationsgalopp (HL 0, HR .1, VR .38, VL .48, 27 %) mit einer
##     Flugphase nach den Vorderbeinen (gesammelte Schwebe ≈ 24 % des Zyklus). Übergänge: die Phasen gleiten in 0.35 s.
##   * Schrittfrequenz steigt mit dem Tempo (Schritt ≈ 1.6–2.3 Hz, Trab ≈ 2.8–3.8 Hz, Galopp ≈ 3.3–4.2 Hz) und ist nie so
##     tief, dass ein Bein zu weit greifen müsste (Reichweite der Beine aus dem Modell).
##   * Pfoten: im Stand fest an ihrem Platz (Welt), kein Gleiten; in der Schwungphase ein Bogen vom Abheben zum
##     vorausberechneten Aufsetzpunkt (wo die Hüfte beim Aufsetzen sein wird, plus halbe Stützstrecke). Zwei Gelenke pro
##     Bein (Schulter/Hüfte, Hand-/Sprunggelenk) über analytische 2-Gelenk-IK in der Beinebene, dazu ein wenig Abspreizen.
##     Im Stand steht sie still; liegt eine Pfote zu weit weg (gedreht, angehalten), setzt sie einen Schritt nach.
##   * Körper: Höhe und Neigung aus den Pfoten (Treppen, Steine, Hang), dazu pro Gangart das Wippen (Trab zweimal pro
##     Zyklus, Galopp: hinten und vorne versetzt = Schaukeln mit Strecken / Beugen des Rückens), Seitwärts-Neigen in Kurven.
##   * Sprung: Ausholen (ducken), Absprung, ballistischer Flug (Beine vorne angezogen, hinten gestreckt), Landung vorne
##     zuerst mit Abfedern. Hochsprung aus dem Stand (≈ 0.6 m), Weitsprung aus dem Lauf, auf Kanten bis 0.9 m, kleine
##     Stufen (0.1–0.45 m) im Lauf von selbst. Nie durch eine Wand (main.keep_out in Schritten).
## Lite: dieselbe Rechnung (ein Hund, wenige Vektoren), keine Pfotenspuren.

const Tricks = preload("res://scripts/hund_tricks.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const Spuren = preload("res://scripts/anim_spuren.gd")
const Quality = preload("res://scripts/quality.gd")

const PF_H := 0.0112                 # m: die Marke der Pfote liegt so hoch über der Sohle (maggie_modell.gd)
const GRAV := 9.81
const GAITS := {
	"schritt": {"off": [0.75, 0.25, 0.5, 0.0], "duty": 0.64, "hub": 0.03, "dv": 0.022, "dh": 0.012},
	"trab": {"off": [0.5, 0.0, 0.0, 0.5], "duty": 0.42, "hub": 0.045, "dv": 0.036, "dh": 0.022},
	"galopp": {"off": [0.38, 0.48, 0.1, 0.0], "duty": 0.27, "hub": 0.11, "dv": 0.045, "dh": 0.03},
	"paddeln": {"off": [0.5, 0.0, 0.25, 0.75], "duty": 0.0, "hub": 0.0, "dv": 0.0, "dh": 0.0},
}
const SCHULTER := 0.05               # m: so weit gleitet die Schulter mit dem Schulterblatt vor / zurück
const BECKEN := 0.025                # m: das Becken hinten
const V_TRAB := 1.1
const V_TRAB_ZURUECK := 0.9
const V_GALOPP := 2.8
const V_GALOPP_ZURUECK := 2.4
const V_MAX := 9.0
const V_SCHWIMM := 0.85
const KANTE_HUND := 0.9              # m: so hoch springt sie auf eine Kante
const STUFE_SELBST := 0.45           # m: kleinere Stufen nimmt sie im Lauf mit einem kleinen Hüpfer

var a                                # actor.gd (dog)
var main
var k: Node3D                        # maggie_koerper (Raum in Metern = Raum des Actors in Ruhe)
var beine: Array = []                # pro Bein ein Dictionary (siehe _bein())
var ok_ := false
var pos := Vector3.ZERO              # Bodenpunkt unter der Mitte (im Flug: die Höhe des Bodenpunkts)
var heading := 0.0
var tempo := 0.0                     # m/s entlang der Richtung
var want := Vector3.ZERO             # gewünschte Geschwindigkeit (Welt, waagrecht)
var max_v := V_MAX
var gang := "schritt"
var phi := 0.0                       # Phase des Zyklus 0..1
var f := 0.0                         # Zyklen pro Sekunde
var _off: Array = [0.75, 0.25, 0.5, 0.0]
var _duty := 0.64
var _hub := 0.03
var _gk := 0.0                       # 0..1: wie sehr sie gerade in der Gangart läuft (0 = steht)
var yaw_rate := 0.0
var luft := {}                       # Sprung: {stufe: ausholen | flug | landen, t, v (Welt), …}
var wasser := ""                     # "" | waten | schwimmen
var spiegel := 0.0
var _w_t := 0.0
var uhr := 0.0
var pose = null                      # Trick-Pose (hund_tricks.gd) oder null
var pose_k := 0.0                    # 0..1 wie sehr die Pose gilt (weich hinein und hinaus)
var _pose_alt = null                 # die letzte Pose (beim Hinausblenden)
var kopf_ziel = null                 # Welt-Punkt: der Kopf (die Schnauze) richtet sich darauf (Festbeissen, Ball)
var kopf_extra := Vector3.ZERO       # Zusatz: Neigen, Drehen, Kippen (Schütteln beim Zerren, Schnappen)
var blick = null                     # Welt-Punkt zum Anschauen (die Person), schwächer als kopf_ziel
var wedeln := 0.25                   # 0..1 Schwanz
var _hd := Vector3.ZERO              # Kopf jetzt (geglättet)
var _tail := Vector2.ZERO
var _land := 0.0                     # Abfedern nach der Landung (m)
var _land_v := 0.0
var _hp_mitte_v := 0.0
var _hp_mitte_h := 0.0
var _hh := 0.24                      # Hüfthöhe in Ruhe
var _lfb := 0.23                     # Abstand Schulter - Hüfte (z)
var _drop := 0.02                    # wie tief der Körper beim Laufen geht (Mitte), vorne mehr als hinten (_dv, _dh)
var _dv := 0.02
var _dh := 0.012
var _body_y := 0.0                   # geglättete Höhe des Körpers über der Bodenmitte
var _pitch := 0.0
var _roll := 0.0
var _mund := Vector3(0, 0.06, -0.19) # Schnauzenspitze im Raum des Kopf-Gelenks (Meter)
var schritte_n := 0                  # gezählte Tritte (Tests)
var max_gleiten := 0.0               # Tests: die grösste Strecke, die eine stehende Pfote verrutscht ist (m)
var min_boden := 0.0                 # Tests: die tiefste Pfote unter dem Boden (m, negativ = im Boden)
var halt := false                    # Tests / Pause: nichts bewegen


static func neu(m, actor) -> Node:
	var g = load("res://scripts/hund_gang.gd").new()
	g.name = "hund_gang"
	if not g.init(m, actor):
		g.free()
		return null
	return g


func init(m, actor) -> bool:
	main = m
	a = actor
	if a == null or a.legs.size() < 4 or a.body_root == null:
		return false
	k = a.body_root.get_node_or_null("maggie_koerper")
	if k == null:
		return false
	var pf: Array = k.get_meta("pfoten", [])
	if pf.size() < 4:
		return false
	a.puppet = true
	a.anim = null                                      # anim_tier.gd nicht mehr: dieser Knoten macht alle Gelenke
	a.leader = null
	a.add_to_group("anim_figur")                       # (Vögel fliegen vor ihr auf, wie vor anderen Figuren)
	a.body_root.position = Vector3.ZERO
	a.body_root.rotation = Vector3.ZERO
	if a.has_meta("hund_knick") == false:
		a.set_meta("hund_knick", 0.0)
	for i in range(4):
		var l: Array = a.legs[i]
		var hp: Node3D = l[0]
		var kn: Node3D = l[2]
		hp.rotation = Vector3.ZERO
		kn.rotation = Vector3(0, PI if i < 2 else 0.0, 0)
	for i in range(4):
		beine.append(_bein(i, pf[i]))
	_hh = (beine[0]["hp"].y + beine[2]["hp"].y) * 0.5
	_lfb = absf(beine[2]["hp"].z - beine[0]["hp"].z)
	heading = float(a.heading)
	pos = a.global_position
	pos.y = main.ground_y(pos.x, pos.z)
	for b in beine:
		var w := _neutral_welt(b)
		b["fuss"] = w
		b["plant"] = w
	_body_y = 0.0
	process_priority = 90                              # nach actor.gd (0), vor der Kamera (95) und dem Modell (200)
	ok_ = true
	return true


func _bein(i: int, pf: Node3D) -> Dictionary:
	var l: Array = a.legs[i]
	var hp: Node3D = l[0]
	var kn: Node3D = l[2]
	var vorn := i < 2
	var A: Vector3 = kn.position
	var pl: Vector3 = pf.position
	var kb0 := _kb(vorn, 0.0)
	var kb1 := _kb(vorn, 0.1)
	var b0: Vector3 = kb0 * pl
	var b1: Vector3 = kb1 * pl
	var th0 := wrapf(_ang(b0) - _ang(A), -PI, PI)
	var th1 := wrapf(_ang(b1) - _ang(A), -PI, PI)
	var paw_k: Vector3 = k.to_local(pf.global_position)
	var L1 := Vector2(A.y, A.z).length()
	var L2 := Vector2(b0.y, b0.z).length()
	return {"i": i, "vorn": vorn, "h": hp, "kn": kn, "pf": pf, "hp": hp.position, "A": A, "pl": pl, "L1": L1, "L2": L2,
			"th0": th0, "s": 1.0 if th1 > th0 else -1.0, "dmax": (L1 + L2) * 0.985, "dmin": absf(L1 - L2) + 0.01,
			"n": Vector3(paw_k.x, PF_H, paw_k.z), "dx0": paw_k.x - hp.position.x,
			"st": "stand", "sw": {}, "fuss": Vector3.ZERO, "plant": Vector3.ZERO, "seite": 1.0 if i % 2 == 0 else -1.0}


static func _kb(vorn: bool, rk: float) -> Basis:
	return (Basis(Vector3.UP, PI) if vorn else Basis()) * Basis(Vector3.RIGHT, rk)


static func _ang(v: Vector3) -> float:
	return atan2(v.z, v.y)


# ---- Hilfen --------------------------------------------------------------------------------------------------------------
func fwd() -> Vector3:
	return Vector3(-sin(heading), 0, -cos(heading))


func _basis_h(h := heading) -> Basis:
	return Basis(Vector3.UP, h)


func _neutral_welt(b: Dictionary, p := pos, h := heading) -> Vector3:
	var n: Vector3 = b["n"]
	var w: Vector3 = p + _basis_h(h) * Vector3(n.x, 0, n.z)
	w.y = _boden(w.x, w.z) + PF_H
	return w


func _boden(x: float, z: float) -> float:
	return float(main.ground_y(x, z))


func setzen(p: Vector3, h: float) -> void:
	"""an einen Ort stellen (alle Pfoten neu, kein Sprung)"""
	pos = Vector3(p.x, _boden(p.x, p.z), p.z)
	heading = h
	tempo = 0.0
	want = Vector3.ZERO
	luft = {}
	_alt_plant = {}
	for b in beine:
		var w := _neutral_welt(b)
		b["fuss"] = w
		b["plant"] = w
		b["st"] = "stand"
		b["sw"] = {}
	_schreiben()


func in_luft() -> bool:
	return not luft.is_empty()


func schnauze() -> Vector3:
	"""die Schnauzenspitze (Welt)"""
	if a.head == null:
		return a.global_position + fwd() * 0.3 + Vector3(0, 0.3, 0)
	return (a.head as Node3D).global_transform * _mund


func kopf_gelenk() -> Vector3:
	return (a.head as Node3D).global_position if a.head != null else a.global_position + Vector3(0, 0.28, 0)


# ---- Befehle ------------------------------------------------------------------------------------------------------------
var _dreh = null


func drehen_zu(p: Vector3) -> void:
	"""im Stand zu einem Punkt drehen"""
	if Vector2(p.x - pos.x, p.z - pos.z).length() > 0.05:
		_dreh = p


func bewegen(v_welt: Vector3) -> void:
	"""die gewünschte Geschwindigkeit (Welt, m/s, waagrecht)"""
	want = Vector3(v_welt.x, 0, v_welt.z)


func springen(art := "auto") -> bool:
	"""Sprung: auto (aus dem Stand hoch, aus dem Lauf weit, vor einer Kante hinauf, über einen Graben / zum nächsten
	Trittstein), hoch, weit; im Wasser keiner. Gibt false, wenn gerade nicht (in der Luft, im Wasser, in einer Pose)."""
	if in_luft() or wasser == "schwimmen" or (pose != null and not bool(pose.get("beweglich", false))):
		return false
	var p0 := pos
	var dir := fwd()
	var v := tempo
	var ziel = null
	var hoehe := 0.0
	if art in ["auto", "weit"]:
		ziel = _landeplatz(p0, dir, v)
	if ziel == null and art in ["auto", "hoch"] and v < 0.5:
		hoehe = 0.6                                        # Hochsprung aus dem Stand
	if ziel == null and hoehe == 0.0:
		var weit := clampf(maxf(v, 1.2) * 0.5, 0.5, 3.4)  # weit: so weit, wie das Tempo trägt (bei 6 m/s ≈ 3 m)
		var q := p0 + dir * weit
		var gq := _wand_frei(p0, q)
		ziel = Vector3(gq.x, _boden(gq.x, gq.z), gq.z)
	var aus := 0.16 if v < 2.0 else 0.08                   # ausholen: im Lauf kürzer
	luft = {"stufe": "ausholen", "t": 0.0, "aus": aus, "ziel": ziel, "hoch": hoehe, "v0": v}
	return true


func _landeplatz(p0: Vector3, dir: Vector3, v: float):
	"""wohin der Sprung geht: auf eine Kante (bis 0.9 m), auf den nächsten Stein (höher als der Grund davor) oder über einen
	Graben / ein Wasser - sonst null (dann ein gewöhnlicher Sprung nach dem Tempo)"""
	var g0 := p0.y
	var tief_davor := false
	var best = null
	for i in range(1, 15):
		var dd := 0.2 * i
		if dd > maxf(1.4, v * 0.55 + 1.0) or dd > 3.2:
			break
		var q := p0 + dir * dd
		var g := _boden(q.x, q.z)
		var nass := _nass(q)
		if g < g0 - 0.15 or nass:
			tief_davor = true
			continue
		if g - g0 > KANTE_HUND:
			return null                                     # zu hoch (eine Wand)
		var q2 := q + dir * 0.25
		var flach: bool = absf(_boden(q2.x, q2.z) - g) < 0.12
		if g - g0 > 0.08 and flach:                         # eine Kante oder ein Stein: hinauf (die Mitte drauf)
			var e0 := q
			for k4 in range(1, 8):
				var q5 := q + dir * (0.08 * k4)
				if absf(_boden(q5.x, q5.z) - g) > 0.06:
					break
				e0 = q5
			var m := q.lerp(e0, 0.5) if e0.distance_to(q) < 0.5 else q + dir * 0.25
			return Vector3(m.x, _boden(m.x, m.z), m.z)
		if tief_davor and flach and not nass:               # nach dem Graben / dem Wasser: trockener Grund - mitten drauf
			var e := q
			for k3 in range(1, 8):
				var q4 := q + dir * (0.08 * k3)
				if absf(_boden(q4.x, q4.z) - g) > 0.06:
					break
				e = q4
			var m2 := q.lerp(e, 0.5) if e.distance_to(q) < 0.5 else q + dir * 0.25
			best = Vector3(m2.x, _boden(m2.x, m2.z), m2.z)
			break
	return best


func _nass(q: Vector3) -> bool:
	var w: Dictionary = Welt.wasser(main, q)
	return not w.is_empty() and float(w.get("tiefe", 0.0)) > 0.08


func _wand_frei(von: Vector3, nach: Vector3) -> Vector3:
	var p := Vector2(von.x, von.z)
	var d := Vector2(nach.x - von.x, nach.z - von.z)
	var n := maxi(1, int(ceil(d.length() / 0.2)))
	for i in range(n):
		p = main.keep_out(p + d / float(n), 0.18, true, true)
	return Vector3(p.x, nach.y, p.y)


# ---- Tricks (hund_tricks.gd) ----------------------------------------------------------------------------------------------
signal ereignis(was: String)         # «bellen», «graben», «trick_ende:<id>»

var trick := ""
var trick_t := 0.0


func trick_start(id: String) -> bool:
	"""einen Trick beginnen (ein laufender endet); false = geht gerade nicht (in der Luft, schwimmend, unbekannt)"""
	if not Tricks.POSEN.has(id) or in_luft() or wasser == "schwimmen":
		return false
	if trick != "":
		_pose_alt = pose
	trick = id
	trick_t = 0.0
	var P: Dictionary = Tricks.POSEN[id]
	if not bool(P.get("beweglich", false)):
		tempo = 0.0
	if P.has("idle"):
		a.idle_kind = str(P["idle"])
		a.idle_until = a.now_s() + Tricks.dauer(id)
	if bool(P.get("bellen", false)):
		ereignis.emit("bellen")
	return true


func trick_ende() -> void:
	if trick == "":
		return
	var alt := trick
	_pose_alt = pose
	trick = ""
	pose = null
	if str(a.idle_kind) == "schuetteln":
		a.idle_until = 0.0
	ereignis.emit("trick_ende:" + alt)


func _trick_tick(dt: float) -> void:
	if trick == "":
		pose_k = move_toward(pose_k, 0.0, dt / 0.3)
		if pose_k <= 0.0:
			_pose_alt = null
		return
	trick_t += dt
	var P: Dictionary = Tricks.POSEN[trick]
	var d := Tricks.dauer(trick)
	var halten := bool(P.get("halten", false))
	var t := minf(trick_t, d) if halten else trick_t
	var po: Dictionary = Tricks.pose_bei(trick, t)
	if bool(P.get("schuetteln", false)):                   # vom Kopf zum Schwanz, schnell (≈ 4.5 Hz), abklingend
		var env := clampf(trick_t / 0.15, 0.0, 1.0) * clampf((d - 0.2 - trick_t) / 0.4, 0.0, 1.0)
		po["roll"] = 0.36 * sin(uhr * 28.0) * env
		po["kopf"] = Vector3(0.1, 0.0, 0.55 * sin(uhr * 28.0 - 0.7) * env)
		po["pivot"] = "mitte"
		wedeln = 0.0
	if bool(P.get("graben", false)):                       # die Vorderpfoten scharren abwechselnd (≈ 4 Hz)
		var bl: Array = (po.get("beine", [null, null, null, null]) as Array).duplicate()
		var w := clampf((trick_t - 0.3) / 0.2, 0.0, 1.0) * clampf((d - 0.4 - trick_t) / 0.2, 0.0, 1.0)
		for i in range(2):
			var ph := uhr * TAU * 4.0 + PI * i
			bl[i] = {"art": "koerper", "v": Vector3(0, -0.15 + 0.045 * maxf(0.0, sin(ph)) * w + (1.0 - w) * 0.0, -0.06 + 0.07 * cos(ph) * w)}
		po["beine"] = bl
		if w > 0.5 and fposmod(trick_t, 0.25) < dt:
			ereignis.emit("graben")
	pose = po
	pose_k = move_toward(pose_k, 1.0, dt / 0.22)
	if not halten and trick_t >= d:
		trick_ende()
	elif halten and not bool(P.get("beweglich", false)) and want.length() > 0.3 and trick_t > 0.3:
		trick_ende()                                       # losgehen = aufstehen


# ---- jedes Bild -----------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if not ok_ or a == null or not is_instance_valid(a) or halt:
		return
	# 23.12.2026: Schritte von höchstens 0,05 s, bei wenigen Bildern mehrere je Bild. Vorher wurde der Rest weggeworfen: unter 20 Bildern/s
	# lief der Hund langsamer als die Person, blieb beim «Folgen» zurück und Tricks dauerten länger
	dt = clampf(dt, 0.0, 0.4)
	var n := maxi(1, ceili(dt / 0.05 - 0.001))
	for i in range(n):
		_schritt(dt / n)


func _schritt(dt: float) -> void:
	uhr += dt
	_wasser_tick(dt)
	_trick_tick(dt)
	_bewegen(dt)
	_gang(dt)
	_schreiben()
	_messen()


func _wasser_tick(dt: float) -> void:
	_w_t -= dt
	if _w_t > 0.0:
		return
	_w_t = 0.2
	var w: Dictionary = Welt.wasser(main, pos)
	var t := float(w.get("tiefe", 0.0))
	var alt := wasser
	if w.is_empty() or t < 0.1:
		wasser = ""
	elif t < 0.3:
		wasser = "waten"
	else:
		wasser = "schwimmen"
		spiegel = float(w["spiegel"])
	if alt == "schwimmen" and wasser != "schwimmen" and has_meta("nass_cb"):
		(get_meta("nass_cb") as Callable).call()            # aus dem Wasser: schütteln


func _bewegen(dt: float) -> void:
	var fixiert: bool = pose != null and not bool(pose.get("beweglich", false))
	var w := want
	if fixiert:
		w = Vector3.ZERO
	var vmax := max_v
	if wasser == "schwimmen":
		vmax = V_SCHWIMM
	elif wasser == "waten":
		vmax = minf(vmax, 1.4)
	if pose != null and bool(pose.get("beweglich", false)):
		vmax = minf(vmax, float(pose.get("v_max", 0.6)))
	var wl := minf(w.length(), vmax)
	if not luft.is_empty():
		_sprung(dt)
		return
	# Richtung: dreht zur gewünschten Richtung, schneller wenn langsam (Hunde wenden eng), im Galopp in weitem Bogen
	var h0 := heading
	if wl <= 0.05 and _dreh != null and not fixiert:          # auf der Stelle drehen (die Pfoten treten nach)
		var dz: Vector3 = (_dreh as Vector3) - pos
		var hz0 := atan2(-dz.x, -dz.z)
		heading = rotate_toward(heading, hz0, 3.0 * dt)
		if absf(wrapf(hz0 - heading, -PI, PI)) < 0.03:
			_dreh = null
	if wl > 0.05:
		_dreh = null
		var hz := atan2(-w.x, -w.z)
		var rate := lerpf(7.0, 3.2, clampf(tempo / 6.0, 0.0, 1.0))
		heading = rotate_toward(heading, hz, rate * dt)
		var diff := absf(wrapf(hz - heading, -PI, PI))
		wl *= clampf(cos(diff) * 1.2, 0.0, 1.0)            # erst drehen, dann los (kein Krebsgang)
	yaw_rate = lerpf(yaw_rate, wrapf(heading - h0, -PI, PI) / maxf(dt, 0.001), clampf(dt * 10.0, 0.0, 1.0))
	var acc := 7.0 if wl > tempo else 10.0                # Hunde beschleunigen und bremsen kräftig
	tempo = move_toward(tempo, wl, acc * dt)
	if tempo < 0.001:
		tempo = 0.0
	var p := pos + fwd() * tempo * dt
	# Stufe voraus? klein: hüpfen; zu hoch: stehen bleiben
	if tempo > 0.2:
		var vq := pos + fwd() * 0.32
		var dh := _boden(vq.x, vq.z) - pos.y
		var vq2 := pos + fwd() * 0.3
		var ab := _boden(vq2.x, vq2.z) - pos.y
		if dh > STUFE_SELBST:
			tempo = 0.0
			p = pos
		elif ab < -0.3 and not _nass(vq2):                    # eine Kante hinunter: im Lauf springen, langsam an der Kante stehen
			if tempo > 1.5:
				var m3 := pos + fwd() * clampf(tempo * 0.35, 0.6, 1.6)
				luft = {"stufe": "ausholen", "t": 0.0, "aus": 0.06, "ziel": Vector3(m3.x, _boden(m3.x, m3.z), m3.z), "hoch": 0.0, "v0": tempo}
			else:
				tempo = 0.0
				p = pos
		elif dh > 0.12:
			var m := pos + fwd() * 0.5
			luft = {"stufe": "ausholen", "t": 0.0, "aus": 0.06, "ziel": Vector3(m.x, _boden(m.x, m.z), m.z), "hoch": 0.0, "v0": tempo}
	var q: Vector2 = main.keep_out(Vector2(p.x, p.z), 0.18, true, true)
	if Vector2(q.x - p.x, q.y - p.z).length() > 0.0005 and tempo > 0.0:
		tempo = minf(tempo, Vector2(q.x - pos.x, q.y - pos.z).length() / maxf(dt, 0.001))
	pos = Vector3(q.x, _boden(q.x, q.y), q.y)


func _sprung(dt: float) -> void:
	var L := luft
	L["t"] = float(L["t"]) + dt
	match str(L["stufe"]):
		"ausholen":                                          # tief gehen, das Gewicht nach hinten
			tempo = move_toward(tempo, float(L["v0"]) * 0.7, 6.0 * dt)
			pos += fwd() * tempo * dt
			pos.y = _boden(pos.x, pos.z)
			if float(L["t"]) >= float(L["aus"]):
				var v := Vector3.ZERO
				var ziel = L["ziel"]
				if ziel is Vector3:
					var d: Vector3 = (ziel as Vector3) - pos
					var dh := d.y
					d.y = 0.0
					var hor := d.length()
					var hoechst := 0.0                         # was liegt dazwischen (ein Stamm, ein Stein): darüber
					for k2 in range(1, 12):
						var q3: Vector3 = pos + d * (float(k2) / 12.0)
						hoechst = maxf(hoechst, _boden(q3.x, q3.z) - pos.y)
					var apex := maxf(maxf(0.12, dh + 0.12 + hor * 0.12), hoechst + 0.16)
					var vy := sqrt(2.0 * GRAV * apex)
					var t_auf := vy / GRAV
					var t_ab := sqrt(2.0 * maxf(0.02, apex - dh) / GRAV)
					var tf := t_auf + t_ab
					v = d / maxf(tf, 0.05) + Vector3(0, vy, 0)
					if hor > 0.05:
						heading = atan2(-d.x, -d.z)
				else:
					v = Vector3(0, sqrt(2.0 * GRAV * maxf(0.05, float(L["hoch"]))), 0) + fwd() * minf(tempo, 0.6)
				L["v"] = v
				L["y"] = pos.y
				L["stufe"] = "flug"
				L["t"] = 0.0
				L["tf"] = 2.0 * v.y / GRAV
				for b in beine:
					b["st"] = "luft"
					b["sw"] = {}
		"flug":
			var v: Vector3 = L["v"]
			v.y -= GRAV * dt
			L["v"] = v
			var von := pos
			var y := float(L["y"]) + v.y * dt
			var p := pos + Vector3(v.x, 0, v.z) * dt
			var q: Vector2 = main.keep_out(Vector2(p.x, p.z), 0.18, true, true)
			if Vector2(q.x - p.x, q.y - p.z).length() > 0.001:
				L["v"] = Vector3(0, v.y, 0)                  # an der Wand: gerade hinunter
			pos = Vector3(q.x, y, q.y)
			L["y"] = y
			var g := _boden(pos.x, pos.z)
			tempo = Vector2(v.x, v.z).length()
			if v.y < 0.0 and y <= g:
				pos.y = g
				_land_v = -v.y
				_land = 0.0
				L["stufe"] = "landen"
				L["t"] = 0.0
				for b in beine:
					var w := _neutral_welt(b, pos, heading)
					w += fwd() * (0.03 if b["vorn"] else -0.02)
					b["st"] = "stand"
					b["plant"] = w
					b["fuss"] = w
					b["sw"] = {}
				tempo = clampf(tempo, 0.0, max_v) * (0.75 if want.length() > 0.5 else 0.3)   # (auf einem Stein: stehen bleiben)
			elif von.distance_to(pos) < 0.0001 and v.y < -1.0 and y < g + 0.02:
				pos.y = g
		"landen":                                            # abfedern
			tempo = move_toward(tempo, minf(want.length(), max_v), (6.0 if want.length() > 0.5 else 14.0) * dt)
			pos += fwd() * tempo * dt
			var q2: Vector2 = main.keep_out(Vector2(pos.x, pos.z), 0.18, true, true)
			pos = Vector3(q2.x, _boden(q2.x, q2.y), q2.y)
			if float(L["t"]) > 0.16:
				luft = {}


# ---- Gangart und Pfoten ------------------------------------------------------------------------------------------------------
func _gangart() -> String:
	if wasser == "schwimmen":
		return "paddeln"
	match gang:
		"schritt":
			if tempo > V_TRAB:
				return "trab"
		"trab":
			if tempo > V_GALOPP:
				return "galopp"
			if tempo < V_TRAB_ZURUECK:
				return "schritt"
		"galopp":
			if tempo < V_GALOPP_ZURUECK:
				return "trab"
		_:
			return "schritt" if tempo < V_TRAB else "trab"
	return gang


func _frequenz(v: float) -> float:
	var fq := 0.0
	match gang:
		"schritt":                                           # Referenz kleine Hunde: ≈ 1.5–1.9 Hz, Schritt ≈ 1.6–1.8 × Widerrist
			fq = 1.0 + 0.8 * v
		"trab":                                              # ≈ 2.5–3 Hz, Schritt ≈ 2.3–2.5 × Widerrist (0.7–0.8 m)
			fq = 1.9 + 0.4 * v
		"galopp":                                            # ≈ 3.5–4 Hz, Sprung ≈ 4–5 × Widerrist (1.3–1.6 m)
			fq = 3.0 + 0.15 * v
		"paddeln":
			fq = 2.2
	var reich := _reichweite()
	if _duty > 0.05:
		fq = maxf(fq, v * _duty / maxf(0.04, 2.0 * reich) * 1.05)
	return clampf(fq, 0.8, 4.8)


func _reichweite() -> float:
	"""halbe Stützstrecke, die die Beine bei der jetzigen Körperhöhe hergeben (m): vorne ist das Bein fast gestreckt, dafür
	geht der Widerrist beim Laufen etwas tiefer (_dv)"""
	var r := 1.0
	for b in beine:
		var hb: float = float(b["hp"].y) - (_dv if b["vorn"] else _dh) - PF_H
		if gang == "galopp" and b["vorn"]:
			hb -= 0.02                                       # (in der Stützphase vorne zusätzlich tief, siehe _schreiben)
		r = minf(r, sqrt(maxf(0.0, pow(float(b["dmax"]) * 0.98, 2.0) - hb * hb)) + (SCHULTER if b["vorn"] else BECKEN) * 0.85)
	return maxf(0.03, r * 0.95)


func _gang(dt: float) -> void:
	var g := _gangart()
	gang = g
	var soll: Dictionary = GAITS[g]
	var kg := clampf(dt / 0.35, 0.0, 1.0)
	for i in range(4):
		_off[i] = fposmod(float(_off[i]) + wrapf(float(soll["off"][i]) - float(_off[i]), -0.5, 0.5) * kg, 1.0)
	var duty_soll := float(soll["duty"]) if g != "paddeln" else 0.5
	if g == "galopp":
		duty_soll = lerpf(0.28, 0.18, clampf((tempo - V_GALOPP) / 4.0, 0.0, 1.0))   # schneller = kürzer am Boden
	elif g == "trab":
		duty_soll = lerpf(0.45, 0.34, clampf((tempo - V_TRAB) / 1.7, 0.0, 1.0))      # schneller Trab: kurze Schwebe
	_duty = lerpf(_duty, duty_soll, kg)
	_dv = lerpf(_dv, float(soll["dv"]) * (1.0 if g != "paddeln" else 0.0), kg)
	_dh = lerpf(_dh, float(soll["dh"]), kg)
	_hub = lerpf(_hub, float(soll["hub"]), kg)
	_drop = (_dv + _dh) * 0.5 + (0.01 if wasser == "waten" else 0.0)
	var lauf := tempo > 0.06 or absf(yaw_rate) > 2.5
	if not luft.is_empty():
		_gk = 0.0
		return
	if wasser == "schwimmen":
		phi = fposmod(phi + 2.2 * dt, 1.0)
		_gk = 1.0
		return
	f = _frequenz(tempo)
	var lauft_noch := false
	for b in beine:
		if str(b["st"]) == "swing" and bool(b["sw"].get("gang", false)):
			lauft_noch = true
	if lauf or lauft_noch:
		_gk = move_toward(_gk, 1.0, dt * 4.0)
		phi = fposmod(phi + f * dt, 1.0)
	else:
		_gk = move_toward(_gk, 0.0, dt * 4.0)
	var fix: bool = pose != null and not bool(pose.get("beweglich", false))
	var einer_schwingt := false
	for b in beine:
		if str(b["st"]) == "swing":
			einer_schwingt = true
	for b in beine:
		var i: int = b["i"]
		if fix and pose_k > 0.5 and _pose_bein(i) != null:
			continue                                        # die Pose hält dieses Bein selbst
		if str(b["st"]) == "luft":
			b["st"] = "stand"
			b["plant"] = b["fuss"]
		var p := fposmod(phi - float(_off[i]), 1.0)
		var stuetz := p < _duty
		if str(b["st"]) == "stand":
			var hpw := _hip_welt(b)
			var zu_weit: bool = hpw.distance_to(b["plant"]) > float(b["dmax"]) * 1.01
			if (lauf and not stuetz) or (lauf and zu_weit):
				var rest := (1.0 - (p - _duty) / maxf(0.01, 1.0 - _duty)) * (1.0 - _duty) / maxf(f, 0.5)
				if zu_weit and stuetz:
					rest = 0.12
				_schwung_start(b, maxf(0.06, rest), _hub, true)
			elif not lauf and not einer_schwingt and not fix:
				var nw := _neutral_welt(b)
				var e := Vector2(nw.x - b["plant"].x, nw.z - b["plant"].z).length()
				if e > 0.045 or absf((b["plant"] as Vector3).y - nw.y) > 0.04:
					_schwung_start(b, 0.2, 0.028, false)
					einer_schwingt = true
		if str(b["st"]) == "swing":
			_schwung(b, dt)


func _schwung_start(b: Dictionary, dauer: float, hub: float, gang_: bool) -> void:
	b["st"] = "swing"
	b["sw"] = {"von": b["fuss"], "t": 0.0, "dauer": dauer, "hub": hub, "gang": gang_, "nach": b["fuss"]}


func _ziel(b: Dictionary, t_rest: float, gang_: bool) -> Vector3:
	if not gang_:
		return _neutral_welt(b)
	var hp := pos + fwd() * tempo * t_rest
	var hd := heading + yaw_rate * t_rest
	var w := _neutral_welt(b, hp, hd)
	var halb := tempo * _duty / maxf(f, 0.5) * 0.5
	var fw := Vector3(-sin(hd), 0, -cos(hd))
	var z := w + fw * halb
	z.y = _boden(z.x, z.z) + PF_H
	if z.y < pos.y - 0.15:                                   # dahinter geht es hinunter (Kante, Bach): nicht ins Leere treten
		z = _neutral_welt(b)
		if z.y < pos.y - 0.15:
			z = (b["fuss"] as Vector3)
	return z


func _schwung(b: Dictionary, dt: float) -> void:
	var s: Dictionary = b["sw"]
	s["t"] = float(s["t"]) + dt
	var dauer := float(s["dauer"])
	var t_rest := maxf(0.0, dauer - float(s["t"]))
	var u := clampf(float(s["t"]) / dauer, 0.0, 1.0)
	if u < 0.8:
		s["nach"] = _ziel(b, t_rest, bool(s["gang"]))
	var von: Vector3 = s["von"]
	var nach: Vector3 = s["nach"]
	var e := 0.5 - 0.5 * cos(PI * u)
	var p := von.lerp(nach, e)
	var hub := float(s["hub"]) * (0.6 + 0.4 * clampf(tempo / 2.0, 0.0, 1.0)) if bool(s["gang"]) else float(s["hub"])
	p.y += hub * sin(PI * pow(u, 0.75))
	p.y = maxf(p.y, _boden(p.x, p.z) + PF_H + 0.01 * sin(PI * u))   # über Stufen und Kanten hinweg (nie hindurch)
	b["fuss"] = p
	if u >= 1.0:
		b["st"] = "stand"
		b["plant"] = nach
		b["fuss"] = nach
		b["sw"] = {}
		schritte_n += 1
		if bool(s["gang"]) and not Quality.lite() and tempo > 0.3 and b["vorn"]:
			Spuren.tritt(main, nach - Vector3(0, PF_H, 0), heading, true, tempo)


func _hip_welt(b: Dictionary) -> Vector3:
	return k.to_global(b["hp"])


# ---- Körper, Kopf, Schwanz, Gelenke ----------------------------------------------------------------------------------------
func _pose_bein(i: int):
	if pose == null:
		return null
	var bl = pose.get("beine", null)
	if bl == null:
		return null
	return bl[i]


func _schreiben() -> void:
	var fl := not luft.is_empty()
	var st := str(luft.get("stufe", ""))
	# Höhe und Neigung aus den Pfoten (vorne / hinten), im Flug aus dem Sprung
	var yv := 0.0
	var yh := 0.0
	for b in beine:
		var py: float = (b["plant"] if str(b["st"]) == "stand" else b["sw"].get("nach", b["fuss"])).y if not fl else pos.y + PF_H
		if b["vorn"]:
			yv += py * 0.5
		else:
			yh += py * 0.5
	var base_y := (yv + yh) * 0.5 - PF_H
	if wasser == "schwimmen":
		base_y = spiegel - 0.2
		yv = base_y
		yh = base_y
	var pitch_boden := atan2(yv - yh, maxf(0.1, _lfb))
	var dtt := get_process_delta_time()
	# Wippen pro Gangart
	var y_osc := 0.0
	var p_osc := 0.0
	var roll := 0.0
	var ruecken := 0.0
	var tau := TAU * phi
	var gk := _gk
	match gang:
		"schritt":
			y_osc = -0.004 * cos(2.0 * tau)
			roll = 0.025 * sin(tau) * gk
			p_osc = 0.012 * sin(2.0 * tau)
		"trab":
			y_osc = -0.01 * cos(2.0 * (tau - TAU * 0.21))
			roll = 0.012 * sin(tau) * gk
		"galopp":
			var yr := -0.045 * cos(tau - TAU * 0.19)          # in der Schwebe (nach den Vorderbeinen) am höchsten
			var yf := -0.05 * cos(tau - TAU * 0.57)
			y_osc = (yr + yf) * 0.5
			p_osc = (yf - yr) / maxf(0.1, _lfb) * 0.6
			ruecken = -0.22 * cos(tau - TAU * 0.95)          # gebeugt vor dem Aufsetzen hinten, gestreckt nach dem Abstossen
		"paddeln":
			y_osc = 0.008 * sin(2.0 * tau)
			p_osc = 0.12
	y_osc *= gk
	p_osc *= gk
	ruecken *= gk
	roll += clampf(-yaw_rate * tempo * 0.04, -0.2, 0.2)
	# Sprung: ducken vor dem Absprung, im Flug nach dem Bogen geneigt, Abfedern nach der Landung
	var y_spr := 0.0
	var p_spr := 0.0
	if fl:
		match st:
			"ausholen":
				var u := clampf(float(luft["t"]) / float(luft["aus"]), 0.0, 1.0)
				y_spr = -0.06 * sin(u * PI * 0.5)
				p_spr = 0.06 * u
				ruecken = -0.25 * u
			"flug":
				var v: Vector3 = luft["v"]
				base_y = float(luft["y"])
				var hv := Vector2(v.x, v.z).length()
				p_spr = clampf(atan2(v.y, maxf(hv, 1.5)) * 0.8, -0.5, 0.6)
				ruecken = 0.2 * clampf(v.y / 3.0, -1.0, 1.0)
			"landen":
				var u2 := clampf(float(luft["t"]) / 0.16, 0.0, 1.0)
				y_spr = -clampf(_land_v * 0.02, 0.01, 0.06) * sin(u2 * PI)
				p_spr = -0.1 * sin(u2 * PI)
	_body_y = lerpf(_body_y, y_osc + y_spr - _drop, clampf(dtt * 18.0, 0.0, 1.0)) if not fl or st != "flug" else y_osc - _drop * 0.5
	var pitch := pitch_boden + p_osc + p_spr - (_dv - _dh) / maxf(0.1, _lfb) * (1.0 if not fl or st != "flug" else 0.3)
	_pitch = lerpf(_pitch, pitch, clampf(dtt * 14.0, 0.0, 1.0)) if st != "flug" else pitch
	_roll = lerpf(_roll, roll, clampf(dtt * 8.0, 0.0, 1.0))
	# Pose der Tricks (weich hinein und hinaus)
	var pz := 0.0
	var py := 0.0
	var pp := 0.0
	var pr := 0.0
	var pivot := Vector3(0, _hh * 0.85, 0)
	var pk := pose_k
	var P = pose if pose != null else _pose_alt
	if P != null and pk > 0.0:
		py = float(P.get("y", 0.0)) * pk
		pz = float(P.get("z", 0.0)) * pk
		pp = float(P.get("pitch", 0.0)) * pk
		pr = float(P.get("roll", 0.0)) * pk
		pivot = _pivot(str(P.get("pivot", "mitte")))
	var R := Basis(Vector3.RIGHT, _pitch * (1.0 - pk * 0.7) + pp) * Basis(Vector3.BACK, pr + _roll * (1.0 - pk))
	a.position = Vector3(pos.x, base_y, pos.z)
	a.rotation = Vector3(0, heading, 0)
	a.heading = heading
	a.cur_speed = tempo
	a.phase = phi * TAU
	a.body_root.basis = R
	a.body_root.position = pivot - R * pivot + Vector3(0, _body_y * (1.0 - pk) + py, pz)
	a.set_meta("hund_ruecken", ruecken * (1.0 - pk))
	# Gelenke
	for b in beine:
		_bein_setzen(b, fl, st)
	_kopf(dtt)
	_schwanz(dtt)


func _pivot(n: String) -> Vector3:
	match n:
		"hinten":
			return Vector3(0, PF_H + 0.06, beine[2]["hp"].z + 0.03)
		"vorne":
			return Vector3(0, PF_H, beine[0]["hp"].z)
		"boden":
			return Vector3(0, 0.0, 0.0)
	return Vector3(0, _hh, (beine[0]["hp"].z + beine[2]["hp"].z) * 0.5)   # Mitte des Rumpfs (Rollen, Schütteln)


func _bein_setzen(b: Dictionary, fl: bool, st: String) -> void:
	var i: int = b["i"]
	var ziel: Vector3 = b["fuss"]
	var spec = _pose_bein(i) if pose != null else (_pose_alt.get("beine", [null, null, null, null])[i] if _pose_alt != null else null)
	if fl and st == "flug":                                  # im Flug: vorne angezogen, hinten gestreckt (dann zum Landen vor)
		var v: Vector3 = luft["v"]
		var up := clampf(v.y / 3.0, -1.0, 1.0)
		var hp: Vector3 = b["hp"]
		var lk: Vector3
		if b["vorn"]:
			lk = hp + Vector3(0, -0.13 - 0.06 * (1.0 - up), -0.06 - 0.05 * (1.0 - up))
		else:
			lk = hp + Vector3(0, -0.15 - 0.05 * (1.0 - up), 0.11 * up + 0.02)
		ziel = k.to_global(lk)
		b["fuss"] = ziel
	if wasser == "schwimmen":                                # paddeln: vorne Kreise, hinten kleiner
		var hp2: Vector3 = b["hp"]
		var ph := TAU * (phi - float(_off[i]))
		var r := 0.05 if b["vorn"] else 0.035
		var lk2 := hp2 + Vector3(0, -0.15 + r * sin(ph), -0.02 + r * 1.3 * cos(ph))
		ziel = k.to_global(lk2)
		b["fuss"] = ziel
	if spec != null and pose_k > 0.0:
		var pz := _pose_ziel(b, spec)
		ziel = ziel.lerp(pz, pose_k)
		if pose_k > 0.5 and str(b["st"]) != "swing":
			b["fuss"] = pz
			b["plant"] = pz if str(spec.get("art", "")) == "boden" else b["plant"]
	if wasser != "schwimmen":
		ziel.y = maxf(ziel.y, _boden(ziel.x, ziel.z) + PF_H)   # nie unter den Boden (auch nicht in einer Pose)
	_ik(b, k.to_local(ziel))


func _pose_ziel(b: Dictionary, spec: Dictionary) -> Vector3:
	"""ein Ziel der Pose: «boden» = auf dem Boden, gegenüber dem Ruheplatz verschoben (Raum des Hundes); «koerper» =
	gegenüber der Hüfte im Raum des Körpers (angezogen, gehoben); «welt» = ein Punkt (Pfote geben)"""
	if spec.has("misch"):
		var m: Array = spec["misch"]
		return _pose_ziel(b, m[0]).lerp(_pose_ziel(b, m[1]), float(m[2]))
	var art := str(spec.get("art", "boden"))
	var v: Vector3 = spec.get("v", Vector3.ZERO)
	var wav := float(spec.get("wink", 0.0))
	if wav != 0.0:
		v += Vector3(0, wav * sin(uhr * float(spec.get("wink_f", 7.0))), 0)
	match art:
		"koerper":
			return k.to_global((b["hp"] as Vector3) + v)
		"welt":
			return v
	var n: Vector3 = b["n"]
	var w := pos + _basis_h() * Vector3(n.x + v.x, 0, n.z + v.z)
	w.y = _boden(w.x, w.z) + PF_H + v.y
	return w


func _ik(b: Dictionary, t: Vector3) -> void:
	var hp: Node3D = b["h"]
	var kn: Node3D = b["kn"]
	# Schulterblatt (vorne) / Becken (hinten): greift die Pfote weit vor oder zurück, gleitet der Ansatz des Beins mit
	# (Drehung um einen Punkt oben am Rumpf: vor / zurück und dabei etwas hoch) - so werden die Schritte lang wie beim echten Hund
	var amp: float = SCHULTER if b["vorn"] else BECKEN
	var ga := clampf(((b["n"] as Vector3).z - t.z) / 0.14, -1.0, 1.0)
	var off := Vector3(0, amp * 0.35 * ga * ga, -amp * ga)
	hp.position = (b["hp"] as Vector3) + off
	var d: Vector3 = t - hp.position
	var az := clampf(atan2(d.x - float(b["dx0"]), maxf(0.05, -d.y)), -0.4, 0.4)
	var rz := Basis(Vector3.BACK, az)
	var dl: Vector3 = rz.inverse() * d
	var L1: float = b["L1"]
	var L2: float = b["L2"]
	var D := clampf(Vector2(dl.y, dl.z).length(), float(b["dmin"]), float(b["dmax"]))
	var c := clampf((D * D - L1 * L1 - L2 * L2) / (2.0 * L1 * L2), -1.0, 1.0)
	var th0 := float(b["th0"])
	var th := clampf(acos(c), 0.02, 2.7) * (1.0 if th0 >= 0.0 else -1.0)   # in die Richtung beugen wie in Ruhe (nie verkehrt)
	var rk := wrapf((th - th0) / float(b["s"]), -PI, PI)
	var kb := _kb(b["vorn"], rk)
	var w: Vector3 = (b["A"] as Vector3) + kb * (b["pl"] as Vector3)
	var rh := wrapf(_ang(dl) - _ang(w), -PI, PI)
	hp.basis = rz * Basis(Vector3.RIGHT, rh)
	kn.basis = kb


func _kopf(dt: float) -> void:
	if a.head == null:
		return
	var hd := Vector3.ZERO                                  # (neigen, drehen, kippen): + neigen = Kopf hoch
	match gang:
		"trab":
			hd.x = -0.08 * _gk
		"galopp":
			hd.x = -0.16 * _gk + 0.06 * sin(TAU * phi)
		"schritt":
			hd.x = 0.03 * sin(2.0 * TAU * phi) * _gk
		"paddeln":
			hd.x = 0.35
	hd.y = clampf(yaw_rate * 0.12, -0.5, 0.5)
	if not luft.is_empty() and str(luft["stufe"]) == "flug":
		hd.x = 0.15
	var P = pose if pose != null else _pose_alt
	if P != null and pose_k > 0.0 and P.has("kopf"):
		var pk: Vector3 = P["kopf"]
		hd = hd.lerp(pk, pose_k)
		if P.has("kopf_wackel"):
			var kw: Vector3 = P["kopf_wackel"]
			hd += Vector3(kw.x * sin(uhr * 13.0), kw.y * sin(uhr * 2.3), kw.z * sin(uhr * 30.0 - 0.6)) * pose_k
	var ziel = kopf_ziel if kopf_ziel != null else blick
	if ziel is Vector3:
		var hn := a.head as Node3D
		var par := hn.get_parent() as Node3D
		var d: Vector3 = par.global_transform.basis.inverse() * ((ziel as Vector3) - hn.global_position)
		var yaw := atan2(-d.x, -d.z)
		var hor := Vector2(d.x, d.z).length()
		var nick := atan2(d.y - (_mund.y if kopf_ziel != null else 0.0), maxf(0.02, hor))
		var gew := 1.0 if kopf_ziel != null else 0.6
		var zz := Vector3(clampf(nick, -1.3, 0.9), clampf(yaw, -1.3, 1.3), hd.z)
		hd = hd.lerp(zz, gew)
	hd += kopf_extra
	_hd = _hd.lerp(hd, clampf(dt * (14.0 if kopf_ziel != null else 8.0), 0.0, 1.0))
	(a.head as Node3D).rotation = _hd


func _schwanz(dt: float) -> void:
	if a.tail == null:
		return
	var hoch := 0.0
	var wd := wedeln
	if gang == "galopp":
		hoch = -0.35 * _gk
		wd *= 0.4
	var P = pose if pose != null else _pose_alt
	if P != null and P.has("schwanz"):
		hoch = lerpf(hoch, float(P["schwanz"]), pose_k)
	_tail = _tail.lerp(Vector2(hoch, sin(uhr * 11.0) * wd * 0.6), clampf(dt * 10.0, 0.0, 1.0))
	(a.tail as Node3D).rotation = Vector3(_tail.x, _tail.y, 0)


# ---- Tests: Pfoten im Boden, Gleiten ---------------------------------------------------------------------------------------
var _alt_plant := {}


func _messen() -> void:
	for b in beine:
		var pw: Vector3 = (b["pf"] as Node3D).global_position
		var g := _boden(pw.x, pw.z)
		if wasser == "" and luft.is_empty():
			if pw.y - PF_H - g < min_boden - 0.02 and OS.has_environment("HUND_DEBUG"):
				print("HUND_DEBUG bein ", b["i"], " paw ", pw, " boden ", g, " st ", b["st"], " fuss ", b["fuss"], " pos ", pos)
			min_boden = minf(min_boden, pw.y - PF_H - g)
		var i: int = b["i"]
		if str(b["st"]) == "stand" and pose == null and luft.is_empty():
			if _alt_plant.has(i):
				var e: Vector3 = _alt_plant[i]
				max_gleiten = maxf(max_gleiten, Vector2(pw.x - e.x, pw.z - e.z).length())
			else:
				_alt_plant[i] = pw
		else:
			_alt_plant.erase(i)


func messung_neu() -> void:
	max_gleiten = 0.0
	min_boden = 0.0
	_alt_plant = {}


func info() -> Dictionary:
	var pf := []
	for b in beine:
		var pw: Vector3 = (b["pf"] as Node3D).global_position
		pf.append(snappedf(pw.y - PF_H - _boden(pw.x, pw.z), 0.001))
	return {"gang": gang, "tempo": snappedf(tempo, 0.01), "f": snappedf(f, 0.01), "luft": str(luft.get("stufe", "")),
			"wasser": wasser, "pfoten_y": pf, "gleiten": snappedf(max_gleiten, 0.001), "im_boden": snappedf(min_boden, 0.001),
			"schritte": schritte_n, "x": snappedf(pos.x, 0.01), "z": snappedf(pos.z, 0.01), "heading": snappedf(heading, 0.01)}
