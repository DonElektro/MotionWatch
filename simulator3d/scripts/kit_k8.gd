extends Node
## Kapitel 8: die Regeln des Kapitels (Schnittstelle wie kit_k7.gd). Aufgeteilt:
##   kit_k8_lia.gd     Lia als Begleiterin auf dem ganzen Weg, Filmschlüssel «lia8»
##   kit_k8_ritz.gd    Station 7: ritz_1…3 lesen → ritz_tor (drei Drehsteine)
##   kit_k8_stamm.gd · _rutsche · _maggie · _griffe · _bruecke   die fünf Szenen (Stationen 3, 5, 6, 8, 9), siehe SZENEN_TEILE
## Hier: Orte (kit_k8_orte.gd) → Aktionen, Kanten («Hochklettern» überall im Tal), Nischen-Funde (Fotografieren), Stürze zurück zum
## Checkpoint, Maggie bleibt im Tal, die Lampe in der Höhle, die Tageszeit je Szene, der leuchtende Punkt erst nach langem Stehen.
##
## FÜR DIE SZENEN (extends Node, _init(regeln)); fehlt eine Datei, gilt ihre Aktion als erledigt und die Figur steht am Ende:
##   start()                 die Aktion ist da (Knopf, oder von selbst: SELBST); welche: regeln.aktion_jetzt
##   laeuft() -> bool        solange true: nur diese Szene bekommt tick, das Kit hält sich heraus (keine Kanten, kein Sturz-Schutz)
##   tick(dt, ein) -> Dictionary   jedes Bild, solange sie läuft; gibt die Eingabe zurück, die noch gilt
##   sofort()                überspringen: alles steht so, wie nach der Szene
##   zurueck()               die Figur steht nach einem Sturz wieder am Checkpoint: die Szene fängt von vorne an
##   info() · aufraeumen()
##   wahlweise: bedingung(id) -> bool · vorbereiten() (Beginn ihrer Station, noch vor dem Film) · prompt() -> String · film(e, sprung)
##   · ruhe(dt) (jedes Bild, solange KEINE Szene läuft) · nachkommen() (gleich nach der Szene: Lia und Maggie holen selbst auf)
## Was sie hier brauchen: kit, par, main, welt, lia, ort(), hoehe(), teil(name) (Knoten aus welt.teile oder null), fertig(id),
##   sturz(text) (Blende, letzter Checkpoint, dann zurueck()), schauen_nur(ein) (Eingabe ohne Bewegung), kante(), kit.kinder.
##   Lia steht beim Start auf modus «wartet»; will die Szene sie bewegen: lia.modus = "skript", lia.gehen / setzen / hochziehen,
##   Lia.gebueckt(). Nach der Szene folgt sie von selbst wieder, ausser sie ist noch auf «skript» (dann gibt die Szene
##   sie selbst frei; nach SKRIPT_S s holt kit_k8.gd sie trotzdem zurück). Ein Sturz der Szene zählt als Merker «sturz_<Szene>».
## Steuerung für Tests: {"do": "k3", "was": info | ritz (an, stein) | lia (ort) | sofort (id) | start (id)}

const G = preload("res://scripts/kit_k8_gelaende.gd")
const O = preload("res://scripts/kit_k8_orte.gd")
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Lia = preload("res://scripts/kit_k8_lia.gd")
const Ritz = preload("res://scripts/kit_k8_ritz.gd")
const STEH_S := 20.0                   # s standing still until the glowing point helps
const KLETTERN := 2.15                 # m: higher edges are the climbing scene
const STURZ_M := 3.4                   # m in the air below the last ground: back to the checkpoint
## Szene -> [Aktionen, Ort danach]
const SZENEN_TEILE := {
	"stamm": [["stamm"], "stamm_b"],
	"rutsche": [["rutsche"], "rutsch_unten"],
	"maggie": [["maggie_hinauf", "maggie_beruhigen"], "band_zu"],
	"griffe": [["griffe"], "griffe_oben"],
	"bruecke": [["bruecke"], "bruecke_b"]}
## Aktion -> [Ort, Radius, Knopf]
const AKTIONEN := {
	"zeichen_rast": ["zeichen", 2.8, "Den Felsen ansehen"],
	"mauer_zeichen": ["mauer_zeichen", 2.6, "Das Zeichen ansehen"],
	"stamm": ["stamm_a", 2.4, "Über den Stamm"],
	"rutsche": ["rutsch_oben", 0.0, ""],
	"maggie_hinauf": ["band_auf", 2.6, "Zu Maggie hinaufklettern"],
	"maggie_beruhigen": ["band_maggie", 3.2, "Maggie beruhigen"],
	"griffe": ["griffe_unten", 2.6, "Die Wand hinauf"],
	"bruecke": ["bruecke_a", 2.8, "Auf die Felsbrücke"],
	"hoehle_zeichen": ["hoehle_zeichen", 3.0, "Die Zeichen ansehen"],
	"wandkarte": ["wandkarte", 3.2, "Die Wandkarte ansehen"]}
## startet von selbst, wenn der Schritt der Geschichte dran ist: so nah (m) am Ort; mit «nach»: erst so viele m darüber hinaus
## (wer ohne Knopf einfach auf den Stamm / die Brücke geht)
const SELBST := {"rutsche": [3.4], "stamm": [2.2, "stamm_b", 0.9], "bruecke": [4.0, "bruecke_b", 1.0]}
## Station der Geschichte -> Szene, die sich dort bereit macht
const STATION := {"s03_stamm": "stamm", "s05_rutsche": "rutsche", "s06_maggie": "maggie", "s08_griffe": "griffe", "s09_bruecke": "bruecke"}
const SKRIPT_S := 30.0

var kit
var par
var main
var welt = null
var lia
var ritz
var szenen := {}                       # name -> node of the scene (only those whose file is there)
var aktion_jetzt := ""                 # the action that started the running scene
var routen: Array = []                 # [PackedVector2Array …]: the trail, then the second lanes (G.SPUREN)
var fotos := {}                        # finds that were photographed
var stuerze := 0
var _nischen: Array = []               # [points, half widths]
var _steh := 0.0
var _alt := Vector3.ZERO
var _pitch_alt := -1.0
var _pi := 0                           # the last index on the trail (local search)
var _klett := {}                       # an edge right in front (kante)
var _klett_t := 0.0
var _layer: CanvasLayer = null
var _root: Control = null
var _hund_ok := Vector3.ZERO
var _hund_ok_da := false
var _zeit_szene := ""
var _lief = null                       # the scene that ran in the last picture
var _grund_y := 0.0                    # the last ground under the feet
var _stuerzt := false
var _frei_t := {}                      # action -> s until it may start by itself again
var _lampe_auto := false
var _station := ""
var _blick_t := 0.0                    # > 0: the camera swings to the sign one looks at
var _skript_t := 0.0
var _sz_stuerze := {}
var _lia_film := false                 # she waits only as long as the film runs
var _shot_alt = null                   # the film shot the figure has turned to


func _init(k) -> void:
	kit = k
	par = k.par
	main = k.main
	name = "kit_k8"
	process_priority = 98


func ort(n: String) -> Vector2:
	return O.ort(n)


func hoehe(p: Vector2) -> float:
	"""world height of what one stands on at a valley point"""
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return float(main.ground_y(w.x, w.z))


func punkt(n, dy := 0.0) -> Vector3:
	"""world point on the ground at an anchor or a valley point"""
	var p: Vector2 = ort(n) if n is String else n
	return par.W(par.G(p.x, p.y, dy))


func teil(n: String) -> Node3D:
	"""a moving part of the world (kit_k8_welt.gd «teile»), null = not built (then the scene builds a plain one)"""
	if welt == null or not is_instance_valid(welt):
		return null
	var t = welt.get("teile")
	if t is Dictionary and t.has(n) and is_instance_valid(t[n]):
		return t[n]
	return null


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
	add_child(lia)
	ritz = Ritz.new(self)
	add_child(ritz)
	for n in SZENEN_TEILE:
		var pf := "res://scripts/kit_k8_%s.gd" % n
		if ResourceLoader.exists(pf):
			var sk = load(pf)
			if sk == null or not sk.can_instantiate():
				push_error("Kapitel 8: %s lässt sich nicht laden" % pf)
				continue
			var s = sk.new(self)
			s.name = "szene_" + str(n)
			szenen[n] = s
			add_child(s)
	for id in AKTIONEN:
		var e: Array = AKTIONEN[id]
		_akt(id, ort(e[0]), float(e[1]), str(e[2]), {"einmal": true})
	ritz.bauen()
	_fotos_bauen()


func oberflaeche() -> Control:
	return _root


func _akt(id: String, p: Vector2, r: float, prompt_: String, extra := {}) -> void:
	"""an action of the chapter at a valley point; the words of the chapter data (kit_k8_daten.AKTIONEN) win, the place is ours"""
	var d := {"id": id, "art": id, "bedingung": id}
	if prompt_ != "":
		d["prompt"] = prompt_
	for a in par.aktionen.duplicate():
		if str(a["id"]) == id:
			if (a["d"] as Dictionary).has("prompt"):
				d["prompt"] = a["d"]["prompt"]
			par.aktionen.erase(a)
	d.merge(extra, true)
	d["s"] = p.x
	d["q"] = p.y
	par.aktionen.append({"id": id, "art": str(d["art"]), "p": p, "r": r, "d": d})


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


func weg_d(p: Vector2) -> float:
	"""distance to the trail (G.pfad_d also counts the paths into the side places)"""
	return p.distance_to(G.pfad[pfad_i(p)])


func in_nische(p: Vector2) -> bool:
	"""is the figure in a side place (not on the trail beside its mouth)?"""
	for ps in _nischen:
		if p.distance_to(ps[ps.size() / 2][0]) > 34.0:
			continue
		for i in range(6, ps.size()):
			if p.distance_to(ps[i][0]) < float(ps[i][1]) and p.distance_to(G.pfad[naechst_auf(G.pfad, p)]) > 5.0:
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
	if ritz != null and ritz.an:
		return ritz.prompt()
	var s = laufende()
	if s != null:
		return str(s.prompt()) if s.has_method("prompt") else ""
	return "Hochklettern" if not _klett.is_empty() else ""


# =======================================================================================================================
# the five scenes
# =======================================================================================================================
func zuruf(id: String) -> void:
	"""a short call of the chapter data (ZURUFE), the game goes on"""
	var Z: Dictionary = kit.daten.get_script_constant_map().get("ZURUFE", {})
	if Z.has(id):
		kit.sag(kit.tx(str(Z[id][0])), str(Z[id][1]))


func szene_zu(id: String) -> String:
	"""the name of the scene that does this action"""
	for n in SZENEN_TEILE:
		if id in SZENEN_TEILE[n][0]:
			return n
	return ""


func laufende():
	for n in szenen:
		if szenen[n].laeuft():
			return szenen[n]
	return null


func dran(id: String) -> bool:
	"""is this action the goal of the step now?"""
	return str(kit.schritt.get("bis", "")) == "aktion:" + id


func _szene_start(id: String) -> void:
	var n := szene_zu(id)
	aktion_jetzt = id
	_klett = {}
	if not szenen.has(n):
		_ersatz_ende(id)
		return
	if szenen[n].laeuft():                                  # (a second action inside the running scene: Maggie)
		szenen[n].start()
		return
	if not lia.da or not lia.ok():
		lia.holen(lia._hinter(2.6))
	lia._abbrechen()
	lia.modus = "wartet"
	kit._person_ziel.erase("lia")
	szenen[n].start()


func _ersatz_ende(id: String) -> void:
	"""no file for this scene yet: done, the figure stands where it ends"""
	var o: String = SZENEN_TEILE[szene_zu(id)][1]
	if id != "maggie_hinauf":
		kit.figur.setzen(punkt(o))
		kit.figur.geh_zu("boden")
	fertig(id)


func _selbst_tick(dt: float) -> void:
	"""the slide and the bridge begin by themselves: one walks on, and it happens"""
	if _stuerzt or kit.figur.zustand != "boden":
		return
	var p: Vector2 = par.tal_von(kit.figur.pos())
	for id in SELBST:
		_frei_t[id] = maxf(0.0, float(_frei_t.get(id, 0.0)) - dt)
		if kit.erledigt.has(id) or float(_frei_t[id]) > 0.0 or not dran(id):
			continue
		var e: Array = SELBST[id]
		var a := ort(AKTIONEN[id][0])
		if p.distance_to(a) > float(e[0]):
			continue
		if e.size() > 1 and (p - a).dot((ort(e[1]) - a).normalized()) < float(e[2]):
			continue
		_szene_start(id)
		return


func _szene_vorbei(s) -> void:
	"""the scene is over: Lia and Maggie come along again"""
	if kit.figur.zustand == "steuern":
		kit.figur.geh_zu("boden")
	_grund_y = kit.figur.pos().y
	if _stuerzt:
		return
	if s.has_method("nachkommen"):
		s.nachkommen()
	var zug: Array = s.get("_zug") if s.get("_zug") is Array else []
	if lia.modus != "folgen" and not zug.any(func(z): return str(z["wer"]) == "lia"):
		lia.weiter()
	if kit.hund != null and kit.hund.modus == "warten" and not kit.maggie_gesteuert:
		kit.hund.modus = "folgen"


func _station_tick(dt: float) -> void:
	"""the scene of the station gets ready; falls inside a scene count; nobody stays behind on «skript»"""
	var st := szene()
	if st != _station:
		_station = st
		var n := str(STATION.get(st, ""))
		if szenen.has(n) and szenen[n].has_method("vorbereiten"):
			szenen[n].vorbereiten()
	for n in szenen:
		var z = szenen[n].get("stuerze")
		if z != null and int(z) > int(_sz_stuerze.get(n, 0)):
			stuerze += int(z) - int(_sz_stuerze.get(n, 0))
			kit.merke("sturz")
			kit.merke("sturz_" + str(n))
		_sz_stuerze[n] = int(z) if z != null else 0
	_skript_t = _skript_t + dt if lia.modus != "folgen" and laufende() == null and not ritz.an and kit.phase == "spiel" else 0.0
	if _skript_t > SKRIPT_S:
		_skript_t = 0.0
		lia.weiter()


func sturz(text := "") -> void:
	"""nobody gets hurt: a short fade, back at the last checkpoint, the scene starts again"""
	if _stuerzt:
		return
	_stuerzt = true
	stuerze += 1
	kit.merke("sturz")
	var s = laufende()
	if s != null:
		kit.merke("sturz_" + str(s.name).trim_prefix("szene_"))
	if text != "":
		kit.sag(kit.tx(text), "blinki")
	kit.figur.zurueck()
	get_tree().create_timer(0.6, true, false, true).timeout.connect(func():
		if not kit.running or kit.figur == null or not kit.figur.ok():
			return
		var p: Vector2 = par.tal_von(kit.figur.pos())
		var i := pfad_i(p)
		var v: Vector2 = G.pfad[mini(i + 6, G.pfad.size() - 1)] - p   # (looking along the way, not at the wall)
		if v.length() > 0.5:
			kit.figur.a.heading = atan2(-v.x, -v.y)
			kit.figur.a.rotation.y = kit.figur.a.heading
			kit.regie.hinter_figur()
		_grund_y = kit.figur.pos().y
		for id in SELBST:
			_frei_t[id] = 1.5
		if s != null:
			s.zurueck()
		if laufende() == null:
			lia.modus = "folgen"
			lia.setzen(lia._hinter(2.6))
		_stuerzt = false)


func _sturz_tick() -> void:
	var f = kit.figur
	if f.zustand == "luft":
		if f.pos().y < _grund_y - STURZ_M:
			sturz("Hoppla. Weich gelandet. Nochmals von vorne.")
	elif f.zustand != "zurueck":
		_grund_y = f.pos().y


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
	var p: Vector2 = par.tal_von(kit.figur.pos())
	var zp = kit._ziel_p
	if zp is Vector3 and par.tal_von(zp).distance_to(p) < 18.0:
		return null
	var L: PackedVector2Array = G.pfad
	var i := pfad_i(p)
	if p.distance_to(L[i]) > 4.0:                           # on the second lane of a fork: along that one
		for r in range(1, routen.size()):
			var j := naechst_auf(routen[r], p)
			if p.distance_to(routen[r][j]) < p.distance_to(L[i]):
				L = routen[r]
				i = j
	var vor := 1
	if zp is Vector3 and L == G.pfad and naechst_auf(L, par.tal_von(zp)) < i:
		vor = -1
	var n := i + 14 * vor
	if L != G.pfad and n >= L.size():                       # the lane ends: on along the trail
		i = naechst_auf(G.pfad, L[-1])
		n = i + n - L.size()
		L = G.pfad
	var q: Vector2 = L[clampi(n, 0, L.size() - 1)]
	return kit.punkt_auf(q.x, q.y)


func kein_marker() -> bool:
	if ritz != null and ritz.an or laufende() != null:
		return true
	return _steh < STEH_S


func _bedingung(a: Dictionary) -> bool:
	var id := str(a["id"])
	if ritz.an or _stuerzt:
		return false
	if id.begins_with("ritz_"):
		return laufende() == null and ritz.bedingung(id)
	var n := szene_zu(id)
	var s = laufende()
	if s != null and (n == "" or szenen.get(n) != s):
		return false
	if n != "":
		if kit.erledigt.has(id):
			return false
		if szenen.has(n) and szenen[n].has_method("bedingung"):
			return bool(szenen[n].bedingung(id))
		return id != "maggie_beruhigen" or kit.erledigt.has("maggie_hinauf")
	if id == "wandkarte":
		return kit.erledigt.has("hoehle_zeichen") and not kit.erledigt.has(id)
	if AKTIONEN.has(id):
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
	_station_tick(dt)
	_dach_tick()
	if lia.da == false and kit.szene_i != 0 and kit.phase == "spiel":
		lia.holen(lia._hinter(3.0), par.tal_von(p))           # (a jump into a later scene: she is there already)
	lia.tick(dt)
	if kit.phase == "film":
		_film_blick()
	elif _lia_film and kit.phase == "spiel":
		_lia_film = false
		if lia.modus == "wartet" and laufende() == null and not ritz.an:
			lia.weiter()
	if kit.phase != "spiel":
		return ein
	if ritz.an:
		ritz.tick(dt, ein)
		return schauen_nur(ein, false)
	var s = laufende()
	if s == null and _lief != null and is_instance_valid(_lief):
		_szene_vorbei(_lief)
	_lief = s
	if _stuerzt:
		return schauen_nur(ein)
	if s != null:
		_steh = 0.0
		return s.tick(dt, ein)
	for n in szenen:
		if szenen[n].has_method("ruhe"):
			szenen[n].ruhe(dt)
	_blick_tick(dt, ein)
	_sturz_tick()
	_selbst_tick(dt)
	_lampe_tick()
	if laufende() != null:
		return schauen_nur(ein)
	_vom_fels()
	ein = _klettern_tick(dt, ein)
	if ein.has("mv") and kit.figur.zustand == "boden":
		ein["mv"] = _an_der_wand(ein["mv"], par.tal_von(p))
	return ein


func _film_blick() -> void:
	"""a shot over the shoulder stands behind the figure: she turns to what it shows (however she came), else to Lia at the quiet places,
	else along the way - before that the camera could look out of the rock, and the figure was not in the picture"""
	var sh = kit.regie._shot
	if not (sh is Dictionary) or is_same(sh, _shot_alt):
		return
	_shot_alt = sh
	var zu_lia := false                                     # she has just been put there (the quiet places)
	if not sh.has("blick"):
		for e in kit.regie.film:
			zu_lia = zu_lia or str(e.get("k", "")) == "lia8" and absf(float(e.get("t", 0.0)) - float(kit.regie.film_t)) < 0.5
	if str(kit.regie.art) != "shot" or str(kit.figur.zustand) != "film" or str(sh.get("art", "")) != "schulter" and not zu_lia:
		return
	var p: Vector3 = kit.figur.pos()
	var v := Vector3.ZERO
	if sh.has("blick"):
		v = kit.regie._blick(sh) - p
	elif zu_lia and lia.da and lia.ok():
		v = lia.a.global_position - p
	else:
		var i := pfad_i(par.tal_von(p))
		v = punkt(G.pfad[mini(i + 8, G.pfad.size() - 1)]) - p
	if Vector2(v.x, v.z).length() > 0.5:
		kit.figur.a.heading = atan2(-v.x, -v.z)
		kit.figur.a.rotation.y = kit.figur.a.heading


func schauen_nur(ein: Dictionary, umschauen := true) -> Dictionary:
	"""the input without any movement (looking round stays)"""
	return _nur_schauen(ein, umschauen)


func _vom_fels() -> void:
	"""jumped onto the foot of a wall: kit_figur.gd takes the way down for an edge («only with a jump») and one stood there, stuck
	(29.12.2026, beside the gate) - the rock does not carry, one slides off to the side of the valley"""
	var f = kit.figur
	if f.zustand != "boden":
		return
	var p: Vector2 = par.tal_von(f.pos())
	if G.abstand(p.x, p.y) >= 0.25 or G.hoehe(p.x, p.y) - G.boden(p.x, p.y) < 0.5:
		return
	var n := G.grad_d(p, 0.6)
	f._absprung = {"p": f.pos(), "top": f.y, "ding": ""}
	f._ansatz = {}
	f._flug = {}
	f.vh = Vector3(n.x, 0, n.y) * 1.8
	f.vy = 0.0
	f.geh_zu("luft")


func _nur_schauen(ein: Dictionary, umschauen: bool) -> Dictionary:
	var o := {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0}
	if umschauen:
		o["look"] = ein.get("look", Vector2.ZERO)
		o["zoom"] = ein.get("zoom", 0.0)
	return o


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


# ---- under a roof: the lamp goes on by itself (who switches it by hand decides), the camera knows the roof ----------------
func in_hoehle(p: Vector2) -> bool:
	var h: Vector2 = G.hoehle(p)
	return h.y >= 0.0 and h.x > 2.5 and str(G.HOEHLEN[int(h.y)]["name"]) != "hoehle"   # (the last cave has its own light)


func _lampe_tick() -> void:
	var p: Vector2 = par.tal_von(kit.figur.pos())
	var drin := in_hoehle(p)
	if drin and not _lampe_auto:
		_lampe_auto = true
		if not kit.lampe_an:
			kit.lampe_schalten(true)
	elif not drin and _lampe_auto and G.hoehle(p).x < 1.0:
		_lampe_auto = false
		if kit.lampe_an:
			kit.lampe_schalten(false)


func _dach_tick() -> void:
	"""kit_regie.gd asks for the roof only where there is a «room» (DECKEN): near a cave one round the figure, far larger than
	the arm, its height comes from gang_decke_welt()"""
	var h: Vector2 = G.hoehle(par.tal_von(kit.figur.pos()))
	var nah := h.y >= 0.0 and h.x > -6.0
	kit.regie._decken_ok = true
	if not nah:
		if not kit.regie._decken.is_empty():
			kit.regie._decken = []
		return
	var s: Vector2 = par.sq_von(kit.figur.pos())
	kit.regie._decken = [{"s": s.x, "q": s.y, "ls": 40.0, "lq": 40.0, "unten": 60.0, "oben": 60.0, "trenn": 99.0}]


func gang_decke_welt(v: Vector2) -> float:
	"""kit_regie.gd: the roof over a valley point (world height), INF = open sky"""
	var h: float = G.decke(v.x, v.y) if G.nah(v.x, v.y) else INF
	return par.y_welt(h) if h < INF else INF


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
	if laufende() != null or ritz.an or _stuerzt:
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
	return not ritz.an and laufende() == null and not _stuerzt


func film(e: Dictionary, sprung: bool) -> void:
	match str(e.get("k", "")):
		"lia8":
			if bool(e.get("weg", false)):
				lia.weg_()
				return
			var p := ort(str(e.get("ort", "rast")))
			var b: Vector2 = ort(str(e["blick"])) if e.has("blick") else par.tal_von(kit.figur.pos())
			if p.distance_to(par.tal_von(kit.figur.pos())) < 0.8:   # (the figure stands on the anchor: beside it)
				p = lia_neben(p)
			lia.holen(p, b)
			if laufende() == null:
				lia.modus = "folgen" if sprung else "wartet"     # (in the film she stays where she talks)
				_lia_film = not sprung
		_:
			for n in szenen:                                # keys of the scenes themselves
				if szenen[n].has_method("film"):
					szenen[n].film(e, sprung)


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
	if kit.erledigt.has(id):
		return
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
	if szene_zu(id) != "":
		_nicht_erledigt(id)
		_szene_start(id)
		return
	match art:
		"ritz_1", "ritz_2", "ritz_3":
			_zeigen(ak["p"], id)
			ritz.lesen(int(id.substr(5, 1)))
		"ritz_tor":
			_nicht_erledigt(id)
			ritz.start()
		"zeichen_rast", "mauer_zeichen", "hoehle_zeichen", "wandkarte":
			_zeigen(ak["p"], "zeichen" if id == "zeichen_rast" else id)
			kit.ton("fund")
		"foto_fund":
			_foto_fund(str(ak["d"].get("foto", "")))


func _zeigen(p: Vector2, name_teil: String) -> void:
	"""turned to the sign (the slab of the world, else the place), the arm points at it, the camera swings behind her: a little beside, so that
	she does not stand before it"""
	var nd := teil(name_teil)
	var w: Vector3 = nd.global_position if nd != null else punkt(p)
	var v: Vector3 = w - kit.figur.pos()
	if Vector2(v.x, v.z).length() > 0.4:
		kit.figur.a.heading = atan2(-v.x, -v.z)
		kit.figur.a.rotation.y = kit.figur.a.heading
	kit.figur.a.aktion("zeigen", 1.6)
	_blick_t = 1.6


func _blick_tick(dt: float, ein: Dictionary) -> void:
	if _blick_t <= 0.0:
		return
	_blick_t -= dt
	if (ein.get("look", Vector2.ZERO) as Vector2).length() > 0.001 or (ein.get("mv", Vector2.ZERO) as Vector2).length() > 0.1:
		_blick_t = 0.0                                       # the player goes first
		return
	kit.regie.yaw = rotate_toward(float(kit.regie.yaw), float(kit.figur.a.heading) + 0.5, dt * 2.6)
	kit.regie.drag_t = kit.uhr


func abschnitt_fertig(id: String) -> bool:
	"""«Zum nächsten Abschnitt springen»: the scene / the puzzle really ends"""
	var n := szene_zu(id)
	if n != "":
		aktion_jetzt = id
		if szenen.has(n):
			szenen[n].sofort()
			if kit.figur.zustand != "boden":
				kit.figur.geh_zu("boden")
			_grund_y = kit.figur.pos().y
			_lief = null
			lia.modus = "folgen"
			if lia.da and lia.ok():
				lia.setzen(lia._hinter(2.6))
			fertig(id)
		else:
			_ersatz_ende(id)
		return true
	if id == "ritz_tor":
		ritz.loesen()
		return true
	if id.begins_with("ritz_"):
		ritz.lesen(int(id.substr(5, 1)))
		fertig(id)
		return true
	if AKTIONEN.has(id):                                    # a sign, the map: the film after it shows it from there
		kit.figur.setzen(punkt(ort(AKTIONEN[id][0])))
		_zeigen(ort(AKTIONEN[id][0]), "zeichen" if id == "zeichen_rast" else id)
		if lia.da and lia.ok():
			lia.setzen(lia._hinter(2.6))
	return false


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
		"ritz":                                             # tests, pictures: {an, dreh: stone 0…2}
			if d.has("an") and bool(d["an"]) != ritz.an:
				if bool(d["an"]):
					ritz.start()
				else:
					ritz.ende()
			if d.has("dreh"):
				ritz.drehen(int(d["dreh"]))
		"lia":
			film({"k": "lia8", "ort": str(d.get("ort", "rast"))}, true)
		"start":
			_szene_start(str(d.get("id", "")))
		"sofort":
			return {"ok": abschnitt_fertig(str(d.get("id", ""))), "info": info()}
	return {"ok": true, "info": info()}


func info() -> Dictionary:
	var sz := {}
	for n in szenen:
		sz[n] = szenen[n].info()
	return {"steh": snappedf(_steh, 0.1), "welt": welt.info() if welt != null and is_instance_valid(welt) else {}, "lia": lia.info(),
		"ritz": ritz.info(), "szenen": sz, "aktion": aktion_jetzt, "stuerze": stuerze, "fotos": fotos.keys(), "klettern": not _klett.is_empty()}


func aufraeumen() -> void:
	for n in szenen:
		szenen[n].aufraeumen()
	if ritz != null:
		ritz.aufraeumen()
	if _lampe_auto and kit != null and kit.lampe_an:
		kit.lampe_schalten(false)
	if kit != null and kit.get("regie") != null and _pitch_alt >= 0.0:
		kit.regie.pitch = _pitch_alt
	if kit != null and kit.figur != null and kit.figur.ok():
		kit.figur.a.visible = true
	G.sperren.clear()
	if _layer != null and is_instance_valid(_layer):
		_layer.queue_free()
	if par != null:
		par._bedingung = Callable()
