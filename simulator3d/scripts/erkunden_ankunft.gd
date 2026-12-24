extends Node
## «Frei erkunden», Ankunft (E3, Freigabe des Besitzers 24.12.2026): kommt die Figur zum ersten Mal zu Fuss an einen Ort mit
## Namen im Bergtal, dreht die Kamera kurz weich zu ihm (rund 3,5 s, kit_regie.gd ausblick()), dazu steht sein Name.
##   * Nur beim ersten Besuch: main.ex_ankunft_da merkt sich die Orte (Einstellungen). Wer schon dort steht, wenn das Erkunden
##     beginnt, «kommt» nicht an – erst das Hineingehen in den Umkreis zählt.
##   * Nichts hält auf: man geht weiter, die Laufrichtung bleibt, eigenes Umschauen beendet es sofort.
##   * Abschaltbar: «Figur» → «Unterwegs» → «Kamera zeigt neue Orte beim ersten Besuch» (main.ex_ankunft, ab Werk an). Mit
##     «Bewegung reduzieren» gar nicht.
##   * Nicht in der Geschichte, nicht im Hospiz, nicht als Hund, nicht in den Ansichten «Augen» und «von oben».
## Sparsam: 3 Abfragen pro Sekunde, keine neuen Dinge in der Welt.

const T = preload("res://scripts/i18n.gd")
const Bt = preload("res://scripts/bergtal.gd")
const Orte = preload("res://scripts/bergtal_orte.gd")
const Ziele = preload("res://scripts/bergtal_ziele.gd")

const UMKREIS := 45.0                 # m um einen Ort
const NAH := 7.0                      # m: näher gibt es nichts mehr zu zeigen
const DAUER := 3.5                    # s, alles zusammen
const WINKEL := 1.35                  # rad: weiter zurück schaut sie nicht

var person                           # explore_person.gd
var main
var letzter := ""                    # der zuletzt gezeigte Ort (Tests)
var _t := 0.0
var _drin := {}                      # Orte, in deren Umkreis man schon beim Beginn stand oder ist: Name -> true = kein Ankommen
var _lief := false
var _liste: Array = []


static func orte() -> Array:
	"""[Name, Tal-Ort, Umkreis]"""
	var out := []
	for p in Bt.PLACES + Orte.PLACES + Ziele.PLACES:
		var xz := Vector2(float(p[1]), float(p[2]))
		var r := UMKREIS
		for s in Bt.LAKES:                                   # ein See: vom Ufer aus
			if (s[0] as Vector2).distance_to(xz) < 5.0:
				r = float(s[1]) + 20.0
		out.append([str(p[0]), xz, r])
	return out


func _da() -> Array:
	var a = main.get("ex_ankunft_da")
	return a if a is Array else []


func _geht() -> bool:
	if not bool(main.get("ex_ankunft")) or main.scene != "bergtal" or person == null or not person.ok():
		return false
	if not bool(person.active) or person.ex == null or not bool(person.ex.on) or person.story() != null:
		return false
	var h = main.get("horror")
	return h == null or not bool(h.running)


func _frei() -> bool:
	"""die Kamera hinter der Figur, sonst nichts offen"""
	return str(person.ex.view) == "chase" and not person.hund_steuert() and not bool(person.gestalten.offen) \
			and not bool(person.extras.foto_an) and not bool(person.sachen.fernglas) and str(person.haltung) == "stehen" \
			and str(person.wasser) == "" and str(person.figur.zustand) == "boden" and not main.spectate


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.33
	if not _geht():
		_lief = false
		return
	var vp = person.valley_pos()
	if vp == null:
		return
	if _liste.is_empty():
		_liste = orte()
	if not _lief:                                            # hier beginnt es: wo man schon steht, kommt man nicht an
		_lief = true
		_drin = {}
		for o in _liste:
			if (vp as Vector2).distance_to(o[1]) < float(o[2]):
				_drin[o[0]] = true
	var da := _da()
	var best = null
	var bd := INF
	for o in _liste:
		var d: float = (vp as Vector2).distance_to(o[1])
		if d >= float(o[2]) + 5.0:
			_drin.erase(o[0])
		elif d < float(o[2]) and d > NAH and not _drin.has(o[0]) and not str(o[0]) in da and d < bd:
			bd = d
			best = o
	if best == null or not _frei():
		return
	var b = main.scenes.data.get("bergtal", null)
	if b == null:
		return
	var z: Vector3 = b.WG((best[1] as Vector2).x, (best[1] as Vector2).y, 3.0)
	z.y = maxf(z.y, person.figur.pos().y - 2.0)              # (ein See: sein Boden liegt tief unter dem Wasser)
	if person.regie.ausblick(z, 0.0, minf(12.0, bd * 0.6), WINKEL, DAUER):
		letzter = str(best[0])
		main.ex_ankunft_da = da + [letzter]
		main._settings_dirty = true
		person.sachen.sag(T.t(letzter), DAUER)


func info() -> Dictionary:
	return {"an": bool(main.get("ex_ankunft")), "besucht": _da().size(), "letzter": letzter}
