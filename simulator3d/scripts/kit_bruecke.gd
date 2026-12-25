extends RefCounted
## Die Hängebrücke von Kapitel 2 stürzt ein, WÄHREND man rennt (G3, Besitzer 24.12.2026: «Bretter fallen hinter der Figur»).
## Der Schritt in kit_k2_daten.gd schaltet es ein: "einsturz": {"ab": q, …}. Ab dort fällt ein Brett nach dem anderen, immer
## hinter der Figur. Gehen ohne Halt reicht; wer trödelt, fällt mit den Brettern, hält sich am nächsten Brett fest
## (kit_figur.gd _greifen_am_absprung fragt griff()) und zieht sich hoch. Losgelassen = zurück zum Checkpoint, die Brücke steht
## wieder ganz. Am Ziel übernimmt der Film (Maggies Sprung, der Rest der Bretter und die Seile) wie bisher.
## Kindermodus: die Bretter halten bis zum Film. Keine neuen Netze, nur die Bretter von kit_parcours.gd (Lite, Handy, Browser).

const T = preload("res://scripts/i18n.gd")
const TEMPO := 1.9                    # m/s: so schnell brechen die Bretter (Gehen 1.5, Rennen 3.4)
const VORSPRUNG := 2.4                # m: beim Rennen bleiben sie höchstens so weit zurück
const ANFANG := 6.1                   # q: hier beginnt es (hinter dem ersten Brett)
const REST := 0.6                     # q: bis hier – die letzten Bretter gehören dem Film («ab_q»)
const RUHE_S := 1.6                   # s nach dem Hochziehen, bis es weitergeht
const KOPF := 5.2                     # q: ab hier steht man wieder auf dem Brückenkopf

var par                               # kit_parcours.gd
var laeuft := false
var front := ANFANG                   # q: alles dahinter ist gefallen
var stuerze := 0                      # wie oft man am Brett hing
var _ruhe := 0.0
var _hing := false
var _s := 54.0
var _ls := 0.65
var _top := 0.0


func _init(p, s_: float, ls_: float, top_: float) -> void:
	par = p
	_s = s_
	_ls = ls_
	_top = top_


func tick(kit, dt: float) -> void:
	if kit.test_frei or kit.phase in ["pause", "laden"]:
		return
	var st: Dictionary = kit.schritt
	if kit.phase != "spiel" or not st.has("einsturz"):
		_halt(kit)
		return
	if not st.has("_einsturz"):                            # der Schritt beginnt: die Brücke steht
		st["_einsturz"] = true
		_ganz()
	var f = kit.figur
	var z: String = f.zustand
	var p: Vector2 = par.sq_von(f.pos())
	var drauf: bool = absf(p.x - _s) < _ls + 0.35 and p.y < KOPF
	if kit.steuer_maggie:
		return
	if not laeuft:
		if z == "boden" and not drauf and front < ANFANG:    # zurück am Checkpoint: alles steht wieder
			_ganz()
			st["_ueber_i"] = 0
			kit._ueber_ziel()
		elif drauf and front >= ANFANG and z in ["boden", "luft"] and not kit.kinder and p.y < float(st["einsturz"]["ab"]) and p.y > REST + 0.1:
			laeuft = true
			_ruhe = 0.0
			kit.ton("einsturz")
			kit.regie.schuetteln(0.35)
			kit.musik("action")
			kit.hud.toast(T.t("Die Bretter brechen – renn!"), 2.5)
		if not laeuft:
			return
	match z:
		"haengen":
			if not _hing:
				_hing = true
				stuerze += 1
				kit.merke("bruecke_halt")                      # zu langsam: kein «Brücken-Sprinter»
			_ruhe = RUHE_S
		"klettern":
			_ruhe = RUHE_S
		"zurueck":
			_halt(kit)
			return
		"boden", "luft":
			if _hing and z == "boden":
				_hing = false
				kit.musik("action")
			if z == "boden" and not drauf:                   # zurück auf den Brückenkopf: von vorne, sonst käme man nicht mehr hinüber
				_halt(kit)
				f.zurueck()
				return
			_ruhe -= dt
			if _ruhe <= 0.0:
				front = clampf(minf(front - TEMPO * dt, p.y + VORSPRUNG), REST, front)
				for pl in par._planken:
					if pl[2] != null and float(pl[0]) > front:
						par.planke_faellt(pl)
	_maggie(kit, p, dt)


func griff(p0: Vector3) -> Dictionary:
	"""the plank to hold on to: {griff, auf} (world) when the ground at p0 (where the fall began) broke away, else {}"""
	if not laeuft or par.ding_bei(p0) != "":
		return {}
	var p: Vector2 = par.sq_von(p0)
	var r := _rand()
	if absf(p.x - _s) > _ls + 0.35 or r < -90.0:
		return {}
	var s1 := clampf(p.x, _s - _ls + 0.25, _s + _ls - 0.25)
	return {"griff": par.welt_abs(s1, r, _top), "auf": par.welt_abs(s1, r - 0.8, _top)}


func _rand() -> float:
	"""q of the broken edge: the end of the last plank that still hangs"""
	var r := -99.0
	for pl in par._planken:
		if pl[2] != null and not bool(pl[4]):
			r = maxf(r, float(pl[0]) + 0.25)
	return r


func _maggie(kit, p: Vector2, dt: float) -> void:
	"""she runs close behind the figure, always on planks that still hang"""
	var h = kit.hund
	if h == null or h.hund == null or not h.modus in ["folgen", "gesteuert"]:
		return
	h.modus = "gesteuert"                                  # (she does not follow by herself: this script moves her)
	var q := minf(p.y + 1.0, _rand() - 0.3)
	var v: Vector2 = par.tal(_s, q)
	var hier: Vector2 = par.sq(Vector2(h.ppos(h.hund).x, h.ppos(h.hund).z))
	if hier.y > _rand() or absf(hier.x - _s) > _ls:           # (not on the bridge yet / her plank is falling: a leap onto it)
		h.place(h.hund, Vector3(v.x, _top, v.y), true)
	else:
		h.walk(h.hund, Vector3(v.x, 0, v.y), 5.0, dt, _top)
	h.tempo = float(h.hund.cur_speed)


func _halt(kit) -> void:
	if not laeuft:
		return
	laeuft = false
	_hing = false
	if kit.hund != null and kit.hund.modus == "gesteuert" and not kit.steuer_maggie:
		kit.hund.modus = "folgen"


func _ganz() -> void:
	laeuft = false
	_hing = false
	front = ANFANG
	par.bruecke_ganz()
