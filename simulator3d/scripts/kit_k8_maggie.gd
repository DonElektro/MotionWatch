extends "res://scripts/kit_k8_szene.gd"
## Kapitel 8, Station 6: Maggie sitzt auf einem Felsband fest. Über drei Kanten hinauf (gehen, Aktion oder Springen an der Kante,
## wie überall im Tal), oben LANGSAM zu ihr: Rennen (Umschalt, Stick ganz durchgedrückt) erschreckt sie, dann weicht sie einen
## Schritt zurück und man wartet, bis sie wieder ruhig ist. Sie fällt nie: höchstens SCHRITTE Schritte, und dort ist überall Fels.
## Nah bei ihr: Aktion = beruhigen, dann springt sie Lia in die Arme. Kindermodus: man schleicht von selbst.

const SCHLEICHEN := 1.15               # m/s: that is quiet enough
const RENNEN := 2.9                    # m/s: too fast
const SCHRECK_AB := 1.7                # m/s: from here on she hears it …
const SCHRECK_S := 0.3                 # … when it lasts this long
const HOERT := 7.0                     # m: so near she hears it
const NAH := 1.35                      # m: now one can calm her
const SCHRITTE := 3                    # at most so many steps back
const SCHRITT_M := 0.45
const PAUSE_S := 1.1                   # s one stands still after a fright
const RUHIG_S := 2.6                   # s of calming
const WEG_M := 16.0                    # m away: the scene waits again

var _band := Vector3.ZERO              # band_zu
var _sitz := Vector3.ZERO              # where she sits
var _d := Vector3.FORWARD              # along the ledge, to her
var _L := 10.0
var u := 0.0                           # m along the ledge
var _quer := 0.0
var zurueckgewichen := 0
var schrecke := 0
var _hund_u := 0.0                     # m along the ledge
var _hund_ziel := 0.0
var _laut := 0.0
var _pause := 0.0
var _von := Vector3.ZERO
var _lia_da := false
var _winsel := 4.0
var _schon_t := 0.0


func _init(regeln) -> void:
	super(regeln)
	id = "maggie"


func bedingung(was: String) -> bool:
	if was == "maggie_beruhigen":                            # (up there the scene goes on by itself)
		return not an and kit.erledigt.has("maggie_hinauf")
	return not an


func _masse() -> void:
	_band = w3(r.ort("band_zu"))
	_sitz = w3(r.ort("band_maggie"))
	_d = flach(_sitz - _band).normalized()
	_L = flach(_sitz - _band).length()


func _auf_band() -> void:
	"""she sits there, whatever else happens (nobody makes her follow)"""
	_masse()
	_hund_ziel = _L + zurueckgewichen * SCHRITT_M
	if _hund_u <= 0.0:
		_hund_u = _hund_ziel
	_hund_setzen(0.0)


func _linie(m: float, quer := 0.0) -> Vector3:
	var w := _band + _d * m + rechts(_d) * quer
	w.y = boden(w)
	if absf(w.y - _sitz.y) > 0.6:                            # (never over the edge)
		w.y = _sitz.y
	return w


func _hund_setzen(dt: float) -> void:
	var war := _hund_u
	_hund_u = move_toward(_hund_u, _hund_ziel, 1.4 * dt)
	maggie_an(_linie(_hund_u), -_d, absf(_hund_u - war) / maxf(dt, 0.001) if dt > 0.0 else 0.0, maxf(dt, 0.02))


func vorbereiten() -> void:
	_auf_band()


func ruhe(dt: float) -> void:
	"""kit_k8.gd, every picture while the scene does not run: from the slide on Maggie is up there"""
	if kit.erledigt.has("maggie_beruhigen") or not hund_da() or kit.steuer_maggie:
		return
	var sz := str(r.szene())
	if not (sz == "s06_maggie" or sz == "s05_rutsche" and kit.erledigt.has("rutsche")):
		return
	_auf_band()
	_winseln(dt, 7.0)


func _winseln(dt: float, alle: float) -> void:
	_winsel -= dt
	if _winsel <= 0.0:
		_winsel = alle * randf_range(0.8, 1.3)
		bellen(1)


func start() -> void:
	if an:
		return
	_auf_band()
	an = true
	versuche += 1
	schrecke = 0
	_laut = 0.0
	_pause = 0.0
	_lia_hin()
	if kit.erledigt.has("maggie_hinauf") and absf(kit.figur.pos().y - _band.y) < 0.8:
		_oben()
		return
	frei = true
	_phase("hinauf")
	kit.musik("spannung")


func _lia_hin() -> void:
	"""below the ledge, the arms ready"""
	_lia_da = false
	if not lia_skript():
		return
	var von: Vector2 = r.lia.pos()
	var nach: Vector2 = r.ort("band_lia")
	if von.distance_to(nach) < 0.5:
		_lia_unten()
		return
	var pts := PackedVector3Array()
	var n := maxi(1, int(ceil(von.distance_to(nach))))
	for i in range(1, n + 1):
		pts.append(w3(von.lerp(nach, float(i) / n)))
	var ok := pts[0].y < _sitz.y - 2.0
	for i in range(1, pts.size()):
		ok = ok and absf(pts[i].y - pts[i - 1].y) < 0.6
	if not ok or von.distance_to(nach) > 24.0:
		r.lia.setzen(nach)
		_lia_unten()
		return
	zug_start("lia", pts, 2.2, "", func(): _lia_unten())


func _lia_unten() -> void:
	_lia_da = true
	if lia_ok():
		r.lia.modus = "skript"
		r.lia.schauen(tal(_sitz))


func prompt() -> String:
	match ph:
		"hinauf":
			return "Hochklettern" if _kante_da() else ""
		"naehern":
			return "Maggie beruhigen" if _nah() else ""
	return ""


func _kante_da() -> bool:
	return not (r._klett as Dictionary).is_empty()


func _nah() -> bool:
	return _hund_u - u < NAH + 0.05 and _pause <= 0.0


func _tick(dt: float, ein: Dictionary) -> Dictionary:
	var f = kit.figur
	match ph:
		"hinauf":                                            # the player climbs as everywhere in the valley
			_hund_setzen(dt)
			_winseln(dt, 6.0)
			var p: Vector3 = f.pos()
			if str(f.zustand) == "boden" and p.y > _band.y - 0.5 and flach(p - _band).length() < 4.5:
				_oben()
				return nur_schauen(ein)
			if flach(p - w3(r.ort("band_auf"))).length() > WEG_M:   # gone away: later
				an = false
				frei = false
				return ein
			return r._klettern_tick(dt, ein)
		"naehern":
			_naehern(dt, ein)
			if _nah() and (bool(ein.get("aktion", false)) or kit.kinder and stick(ein, _d).length() < 0.1 and t > 1.0):
				_phase("beruhigen")
				ruf("maggie_ruhig")
				if hund_da():
					kit.hund.idle(kit.hund.hund, "sit", RUHIG_S)
		"beruhigen":
			var ziel := _linie(_hund_u - 0.75, _quer)
			figur_an(f.pos().move_toward(ziel, 0.8 * dt), _d, 0.0, dt)
			u = move_toward(u, _hund_u - 0.75, 0.8 * dt)
			_hund_setzen(dt)
			_kam_streicheln()
			_buecken(smoothstep(0.1, 0.8, t) * (1.0 - smoothstep(RUHIG_S - 0.5, RUHIG_S, t)))
			var m: Vector3 = kit.hund.welt() if hund_da() else _sitz
			_ik = {"h1": m + Vector3(0, 0.3, 0) + rechts(_d) * 0.06 + _d * 0.06 * sin(t * 5.0)}
			if t > RUHIG_S:
				_ik = {}
				if hund_da():
					kit.hund.freuen(2.0)
				_phase("ruf")
				ruf("maggie_sprung")
				if lia_ok():
					if not _lia_da:
						r.lia.setzen(r.ort("band_lia"))
						_lia_unten()
					r.lia.a.aktion("heben", 2.6)
		"ruf":
			_kam_springen()
			figur_an(_linie(u, _quer), _d, 0.0, dt)
			if t > 1.0:
				_phase("sprung")
				_von = kit.hund.welt() if hund_da() else _sitz
				bellen(1)
		"sprung":                                            # an arc, straight into Lia's arms
			_kam_springen()
			var x := clampf(t / 0.95, 0.0, 1.0)
			var arme := _arme()
			var p3 := _von.lerp(arme, x)
			p3.y = lerpf(_von.y, arme.y, x * x) + 0.7 * sin(x * PI) * (1.0 - x * 0.5)
			maggie_an(p3, arme - _von, 3.0, dt)
			if x >= 1.0:
				_phase("gefangen")
				ruf("maggie_gefangen")
				kit.ton("landen")
				staub(w3(r.ort("band_lia")), 0.5)
				kit.musik("entdeckung")
		"gefangen":
			_kam_springen()
			maggie_an(_arme(), rechts(_d), 0.0, dt)
			if lia_ok():
				r.lia.a.aktion("heben", 0.4)
			if t > 1.6:
				_ende()
	return nur_schauen(ein)


func _oben() -> void:
	r._klett = {}
	r.fertig("maggie_hinauf")
	_nehmen()
	var v: Vector3 = kit.figur.pos() - _band
	u = clampf(v.dot(_d), 0.0, _L - 3.0)
	_quer = clampf(v.dot(rechts(_d)), -0.5, 0.5)
	_von = kit.figur.pos()
	_schon_t = 0.0
	_phase("naehern")
	ruf("maggie_langsam")


func _naehern(dt: float, ein: Dictionary) -> void:
	var f = kit.figur
	kamera(_d, dt, 3.8, 0.42)
	var e := stick(ein, _d)
	_pause -= dt
	_schon_t += dt
	var rennt: bool = bool(ein.get("run", false)) and not kit.kinder
	var v := clampf(e.y, -1.0, 1.0) * (RENNEN if rennt else SCHLEICHEN)
	if _pause > 0.0:
		v = 0.0
	if _nah():
		v = minf(v, 0.0)
	u = clampf(u + v * dt, 0.0, _hund_u - NAH)
	_quer = clampf(_quer + e.x * 0.7 * dt, -0.45, 0.45)
	var w := _linie(u, _quer)
	if _schon_t < 0.7:                                       # softly from where one came up
		w = _von.lerp(w, smoothstep(0.0, 0.7, _schon_t))
	var blick := _d if v >= -0.05 else -_d
	if e.length() > 0.2 and absf(e.x) > absf(e.y) * 1.5 and v >= 0.0:
		blick = _d + rechts(_d) * signf(e.x) * 0.6
	figur_an(w, blick, absf(v), dt)
	_hund_setzen(dt)
	if absf(v) > SCHRECK_AB and _hund_u - u < HOERT:
		_laut += dt
	else:
		_laut = maxf(0.0, _laut - dt * 0.5)
	if _laut > SCHRECK_S:
		_erschrocken()
	if _pause <= 0.0:
		_winseln(dt, 9.0)


func _erschrocken() -> void:
	_laut = 0.0
	schrecke += 1
	_pause = PAUSE_S
	kit.figur.a.aktion("schreck", 0.6)
	bellen(2)
	if schrecke % 2 == 1:
		ruf("maggie_zu_schnell")
	if zurueckgewichen < SCHRITTE:
		var neu := _band + _d * (_L + (zurueckgewichen + 1) * SCHRITT_M)
		if absf(boden(neu + _d * 0.5) - _sitz.y) < 0.5:      # only where there is rock under her
			zurueckgewichen += 1
			_hund_ziel = _L + zurueckgewichen * SCHRITT_M
	else:                                                    # as far back as she goes: a step back oneself
		u = maxf(0.0, u - 0.4)


func _arme() -> Vector3:
	if lia_ok():
		var a = r.lia.a
		var h := float(a.heading)
		return (a as Node3D).global_position + Vector3(-sin(h), 0, -cos(h)) * 0.35 + Vector3(0, 1.05, 0)
	return w3(r.ort("band_lia"), 1.0)


func _buecken(k: float) -> void:
	"""down on her knees beside Maggie, as long as it takes (kit_k8_lia.gd gebueckt)"""
	var L = r.get("lia")
	if L != null and is_instance_valid(L) and L.has_method("gebueckt"):
		L.gebueckt(kit.figur.a, k)


func _kam_streicheln() -> void:
	"""from beside the ledge, near: the hand on Maggie's back"""
	var mitte := _linie(_hund_u - 0.4)
	var aus := flach(w3(r.ort("band_lia")) - _sitz).normalized()
	kam_zu(mitte + aus * 2.5 - _d * 1.2 + Vector3(0, 1.35, 0), mitte + Vector3(0, 0.55, 0), 0.8, 52.0)


func _kam_springen() -> void:
	"""from beside, both in the picture: Maggie above, Lia below"""
	var l := w3(r.ort("band_lia"))
	var weg := flach(l - _sitz).normalized()
	kam_zu(l + weg * 3.6 - _d * 2.8 + Vector3(0, 2.6, 0), (l + _sitz) * 0.5 + Vector3(0, 0.6, 0), 0.9, 60.0)


func _ende() -> void:
	an = false
	_regie_zurueck()
	_lassen(_linie(u, _quer), _d)
	zurueckgewichen = 0
	_hund_u = 0.0
	if lia_ok():
		lia_frei(r.ort("band_lia"))
	maggie_frei(neben(w3(r.ort("band_lia")), 0.9))
	r.fertig("maggie_beruhigen")


func sofort() -> void:
	"""which part: kit_k8.gd aktion_jetzt (first only up to her, then all of it)"""
	_masse()
	var was := str(r.get("aktion_jetzt"))
	_haltung_weg()
	_regie_zurueck()
	_blende = -1.0
	frei = false
	an = false
	if was == "maggie_hinauf":
		_lassen(_linie(0.0), _d)
		_auf_band()
		return
	r.fertig("maggie_hinauf")
	zurueckgewichen = 0
	_hund_u = 0.0
	_lassen(_linie(maxf(0.0, _L - 1.2)), _d)
	maggie_frei(neben(w3(r.ort("band_lia")), 0.9))
	kit.musik("explore")


func zurueck() -> void:
	"""(nobody falls here: only for a checkpoint of the kit)"""
	_haltung_weg()
	_regie_zurueck()
	_blende = -1.0
	an = false
	frei = false
	zurueckgewichen = 0
	_hund_u = 0.0
	_auf_band()


func abbrechen() -> void:
	super()
	frei = false
	if not kit.erledigt.has("maggie_beruhigen"):
		_auf_band()


func info() -> Dictionary:
	var o := super()
	o.merge({"u": snappedf(u, 0.01), "hund": snappedf(_hund_u, 0.01), "schrecke": schrecke, "zurueck": zurueckgewichen})
	return o
