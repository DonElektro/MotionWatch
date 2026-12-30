extends RefCounted
## Roboter-Labor «Auto-Power» (Nr. sim-68, 30.12.2026): der Roboter sieht das Gelände vor sich und hilft sich selbst.
##   EIN: geht es aussen herum, geht er aussen herum, ohne Power. Muss er hinauf oder hinüber: Power an, das Können, Power wieder aus.
##   AUS: vor einem Hindernis, das er aus eigener Kraft nicht schafft, geht er aussen herum. Geht das nicht, bleibt er stehen und zeigt es an.
## Gilt für die Vorwärtsfahrt (W, Stick, Gangart) und für die Fahrt zum angetippten Ziel. Der Power-Mode von Hand bleibt daneben:
## war er an, bleibt er an. Gelände-Test, Rund rollen, Abläufe, Ring und Gang-KI steuert diese Datei nie um.
##
## ==== SCHNITTSTELLE «KÖNNEN» ====================================================================================================
## Wer springen oder mit Power klettern kann, trägt es in SEINER Bewegung (bew: roboter_…bewegung.gd) ein. Fehlt der Eintrag, geht er nur
## aussen herum. Alle Längen in m in den Massen des kleinen Roboters (1 ×), auch bei den Fahrzeugen; Zeit wie dt in step().
##
##   func koennen() -> Dictionary                    alles freiwillig, was fehlt, kann er nicht:
##       "hinauf": h        auf einen Absatz bis h hinauf (sicher, gemessen)
##       "drueber": h       über ein Hindernis bis h hinüber …
##       "drueber_tiefe": d … wenn es höchstens d dick ist
##       "weit": w          über einen Graben bis w hinüber
##       "klettert": h      klettert mit Power bis h (Absatz und Hindernis); nur gefragt, wenn der Sprung nicht reicht
##       "versucht": x      × seine Höhe: bis dahin versucht er es (höchstens zweimal), darüber bleibt er gleich stehen (sonst 1.0)
##       "geht": h          so hohe Absätze nimmt er mit eingeschaltetem Auto-Power einfach im Gehen (sonst KOERPER «geht»)
##   func koennen_abstand(art, hindernis) -> float   so weit steht seine Mitte (bezug()) vor der Kante, wenn er beginnt
##   func koennen_start(art, hindernis) -> bool      «mach es jetzt»: Power ist schon an, er steht ausgerichtet davor. false = geht nicht
##       art = "hinauf" | "drueber" | "weit" | "klettert";   hindernis = {art, abstand, hoehe, tiefe, breite}
##   func koennen_laeuft() -> bool                   true, bis er fertig ist (gelandet, wieder auf den Beinen)
##   func koennen_bereit() -> bool                   (freiwillig) wird vor jedem Anlauf gefragt: false = er macht sich noch bereit
##                                                   (steht auf, dreht sich um …); er tut das selbst
##   func koennen_fertig(art) -> void                (freiwillig) geschafft, gleich geht er weiter
## Den Rest macht diese Datei: hinstellen, ausrichten, Power an und aus, Erfolg messen, höchstens VERSUCHE Anläufe, melden.
## Wer beim Umweg nicht selbst klettern soll, hat eine Variable «nicht_klettern» (wie roboter_pro_bewegung.gd).
## ================================================================================================================================
##
## Zustände: frei → umweg → frei | frei → power (anlauf, bereit, tun) → frei | … → versuch (noch ein Anlauf) → steht

const T = preload("res://scripts/i18n.gd")
const MASSE = preload("res://scripts/roboter_masse.gd")
const VERSUCHE := 2
# true: Umweg vor Unüberwindbarem schon ab dem Öffnen (Entscheid 30.12.2026); false: erst, wenn der Schalter einmal benutzt wurde
const AUS_AB_START := true
# Mitte bis aussen (halb), Mitte bis vorne, geht = Absatz im Gehen, schafft = aus eigener Kraft (geklettert), hinab, kriecht = drunter durch,
# lang = so viel hängt hinter seiner Mitte (Kette, Anhänger): so weit hinter dem Hindernis kommt er wieder auf den Kurs;
# selbst = er hält ohne Hilfe vor dem an, was er nicht schafft, und sagt warum
const KOERPER := {
	"seg": {"halb": 0.20, "vorn": 0.10, "geht": 0.12, "schafft": 0.12, "hinab": 0.16, "luecke": 0.35, "kriecht": 0.15, "lang": 1.2},
	"k4": {"halb": 0.20, "vorn": 0.20, "geht": 0.12, "schafft": 0.12, "hinab": 0.16, "luecke": 0.35, "kriecht": 0.15},
	"k6": {"halb": 0.20, "vorn": 0.22, "geht": 0.12, "schafft": 0.12, "hinab": 0.16, "luecke": 0.35, "kriecht": 0.15},
	"kp": {"halb": 0.24, "vorn": 0.34, "geht": 0.085, "schafft": 0.29, "hinab": 0.29, "luecke": 0.35, "kriecht": 0.155, "selbst": true},
	"q4": {"halb": 0.45, "vorn": 0.50, "geht": 0.24, "schafft": 0.24, "hinab": 0.30, "luecke": 0.35, "kriecht": 0.9},
	"mover": {"halb": 0.62, "vorn": 0.58, "geht": 0.32, "schafft": 0.32, "hinab": 0.35, "luecke": 0.35, "kriecht": 0.9},
	"wagen": {"halb": 0.80, "vorn": 0.35, "geht": 0.24, "schafft": 0.24, "hinab": 0.30, "luecke": 0.35, "kriecht": 1.9, "lang": 2.2},
	"robi": {"halb": 0.42, "vorn": 0.30, "geht": 0.12, "schafft": 0.12, "hinab": 0.12, "luecke": 0.20, "kriecht": 1.95}}
const NX := 60                          # Karte für den Umweg: Zellen nach vorne …
const NZ := 65                          # … und quer
const HINTEN := 12                      # davon hinter ihm
const LEER := -99.0
const UMWEG_MAX := 3.5                  # m (× Grösse seines Körpers): so viel länger darf ein guter Umweg sein

var lab
var an := false
var benutzt := false                    # der Schalter wurde seit dem Öffnen gebraucht
var zustand := "frei"                   # frei | umweg | power | versuch | steht
var teil := ""                          # power: anlauf | bereit | tun
var hindernis := {}                     # das letzte: {art: absatz | hindernis | graben | abgrund, abstand, hoehe, tiefe, breite}
var versuche := 0
var umwege := 0                         # so oft aussen herum, mit Power, stehen geblieben (Tests, Anzeige)
var mit_power := 0
var gescheitert := 0
var power_t := 0.0                      # s, die er den Power-Mode selbst eingeschaltet hatte
var ziel = null                         # das angetippte Ziel (kleine Masse), solange diese Datei steuert
var weg := []                           # Umweg: Punkte (kleine Masse)
var _w = null                           # eigener Stellvertreter: bei jedem Roboter und jeder Grösse kleine Masse
var _g := 1.0
var _t := 0.0                           # bis zum nächsten Blick
var _zeit := 0.0
var _kurs := 0.0                        # alter Kurs (Richtung der Fahrt)
var _wi := 0
var _best := 0.0
var _fort := 0.0                        # wann er zuletzt weitergekommen ist
var _neu_geplant := 0
var _kante := Vector3.ZERO              # Punkt an der Kante …
var _normal := Vector3.ZERO             # … und ihre Richtung (zu ihm hin, waagrecht)
var _boden0 := 0.0
var _art := ""
var _power_vorher := false
var _abbruch := false
var _plan_ab := 0.0                     # vorher sucht er keinen neuen Umweg
var _heran_p := Vector3.ZERO
var _heran_ab := 0.0
var _heran_t := -9.0
var _zurecht := 0
var _kurz := 0
var _umweg_ab := -9.0
var _rueck := 0.0                       # s: so lange setzt ein Fahrzeug noch zurück
var _dz := 0.0
var _am_ziel := false                   # steht: er war auf dem Weg zu einem angetippten Ziel


func neu() -> void:
	"""von vorne: nichts merken, der Weg ist frei"""
	_klettern_sperren(false)
	zustand = "frei"
	teil = ""
	weg = []
	ziel = null
	versuche = 0
	_am_ziel = false
	_t = 0.0
	_plan_ab = 0.0


func schalten(ein: bool) -> void:
	benutzt = true
	an = ein
	if zustand in ["umweg", "steht"]:
		var z = ziel
		neu()
		if z != null:
			lab.bew.set_goal(z * (_g if _fz() else 1.0))


func halt() -> void:
	"""Stopp, neu aufgestellt: die laufende Hilfe ist zu Ende (aus der Luft landet er zuerst)"""
	if zustand in ["power", "versuch"] and teil == "tun":
		_abbruch = true
		ziel = null
	else:
		neu()


func neues_ziel() -> void:
	if not (zustand in ["power", "versuch"] and teil == "tun"):
		neu()


func info() -> Dictionary:
	return {"an": an, "zustand": zustand, "teil": teil, "hindernis": hindernis, "versuche": versuche, "umwege": umwege, "mit_power": mit_power,
			"gescheitert": gescheitert, "text": text()}


func text() -> String:
	"""für die Statuszeile ("" = nichts Besonderes)"""
	match zustand:
		"umweg":
			return T.t("Geht aussen herum")
		"power", "versuch":
			return T.t("Nimmt Anlauf") if teil != "tun" else T.t("Mit Power hinüber") if _art in ["drueber", "weit"] else T.t("Mit Power hinauf")
		"steht":
			return T.t("Kommt nicht weiter")
	return ""


# ---- jeder Schritt -----------------------------------------------------------------------------------------------------------------
func greift_ein() -> bool:
	return (an or benutzt or AUS_AB_START) and _kennt_ihn() and lab.terrain.is_empty() and lab.rund_jobs.is_empty() and lab.rund_job.is_empty() \
			and lab.model.get("hold") != true and str(lab.bew.get("gang")) != "ki" \
			and not (lab.bew.has_method("hilft_sich_selbst") and lab.bew.hilft_sich_selbst())      # (Robi: Schalter «Springt selbst über Hindernisse»)


func _kennt_ihn() -> bool:
	"""ein Modell ohne die nötigsten Funktionen lässt er in Ruhe (der Fahrbefehl geht unverändert durch)"""
	var m = lab.model
	var b = lab.bew
	return m != null and b != null and m.has_method("strahl") and (m.has_method("body_xf") or m.has_method("segment_xf")) \
			and "g" in m and "mode" in b and "goal" in b and b.has_method("start_gang") and b.has_method("set_goal")


func tick(dz: float, c: Vector3) -> Vector3:
	"""Fahrbefehl hinein, Fahrbefehl hinaus; dz = Zeit des kleinen Roboters"""
	if not greift_ein():
		if zustand != "frei":
			_power_aus()
			neu()
		return c
	_zeit += dz
	_dz = dz
	if _w == null or _w.w != lab.model:
		_w = MASSE.new(lab.model)
	_g = float(lab.model.g)
	if zustand in ["power", "versuch"]:
		return _power_schritt(dz, c)
	var bew = lab.bew
	if bew.mode != "gang":
		if zustand != "frei":
			neu()
		return c
	if zustand == "steht":
		return _steht_schritt(dz, c)
	if c != Vector3.ZERO:
		ziel = null
	if zustand == "umweg":
		if (c == Vector3.ZERO and ziel == null) or c.y < 0.0 or absf(c.z) > 0.3 or absf(c.x) > 0.5:      # (er lenkt selbst oder lässt los)
			neu()
			return c
		return _umweg_schritt(c)
	# frei: zehnmal in der Sekunde schauen
	_t -= dz
	if _t > 0.0:
		return c
	_t = 0.1
	var r := richtung(c)
	if r == Vector3.ZERO:
		return c
	var weite := _weite()
	if c == Vector3.ZERO:                                  # zum Ziel: nur bis dorthin
		weite = minf(weite, _flach(_ziel_klein() - bezug().origin).length() + 0.05)
	var h := voraus(r, weite)
	if h.is_empty() or (not an and str(h["art"]) == "abgrund" and float(h["abstand"]) > float(koerper()["vorn"]) + (1.2 if _fz() else 0.3)):
		return c
	hindernis = h
	_kurs = atan2(-r.z, r.x)
	if c == Vector3.ZERO:
		ziel = _ziel_klein()
	return _entscheiden(c)


func _weite() -> float:
	var k := koerper()
	return float(k["vorn"]) + (2.6 if _fz() else 0.95)        # (Fahrzeuge sind schneller und brauchen Platz zum Lenken)


func _ziel_klein() -> Vector3:
	return (lab.bew.goal as Vector3) / (_g if _fz() else 1.0)


func richtung(c: Vector3) -> Vector3:
	"""wohin er gerade vorwärts will (waagrecht, Länge 1); null = nicht vorwärts"""
	var x := bezug()
	var fw := _flach(x.basis.x).normalized()
	if c != Vector3.ZERO:
		if c.y < 0.15 or absf(c.x) > c.y or absf(c.z) > 0.6:
			return Vector3.ZERO
		return (fw * c.y + Vector3(fw.z, 0, -fw.x) * c.x).normalized()
	if lab.bew.goal == null or lab.bew.get("goal_reached") == true:
		return Vector3.ZERO
	var z := _flach(_ziel_klein() - x.origin)
	if z.length() < 0.15 or fw.angle_to(z) > 1.0:            # (zuerst dreht er sich hin)
		return Vector3.ZERO
	return z.normalized()


func _entscheiden(c: Vector3) -> Vector3:
	"""ein Hindernis im Weg: aussen herum? sonst mit Power? sonst heran, und stehen bleiben"""
	var k := koerper()
	if _zeit >= _plan_ab:
		var eben := _planen(float(k["geht"]))
		if eben or (not an and float(k["schafft"]) > float(k["geht"]) and _planen(float(k["schafft"]))):
			_kurz = _kurz + 1 if _zeit - _umweg_ab < 2.0 else 0
			_umweg_ab = _zeit
			if _kurz >= 3:                                       # (er dreht sich im Kreis: gleich wieder dasselbe)
				_kurz = 0
				return _stehen()
			zustand = "umweg"
			umwege += 1
			_neu_geplant = 0
			_klettern_sperren(eben)
			return _umweg_schritt(c)
		_plan_ab = _zeit + 3.0                                 # (kein Weg: nicht zehnmal in der Sekunde suchen)
	if an:
		_art = passt(hindernis)
		if _art != "":
			_kante_messen()
			zustand = "power"
			teil = "anlauf"
			versuche = 0
			_boden0 = float(hindernis["boden"])
			_fort = _zeit
			_klettern_sperren(true)
			if ziel != null:
				lab.bew.goal = null
			return _power_schritt(0.0, c)
	# heran: vielleicht schafft er es doch aus eigener Kraft (der Vierbeiner Pro klettert); sonst bleibt er davor stehen
	var p := bezug().origin
	if _zeit - _heran_t > 1.0 or p.distance_to(_heran_p) > 0.1:
		_heran_p = p
		_heran_ab = _zeit
	_heran_t = _zeit
	var selbst := str(hindernis["art"]) != "abgrund" and float(hindernis["hoehe"]) <= float(k["schafft"])
	if _zeit - _heran_ab > (20.0 if selbst or (not an and k.has("selbst")) else 6.0) or (not selbst and (an or not k.has("selbst")) and float(hindernis["abstand"]) < float(k["vorn"]) + (0.6 if _fz() else 0.15)):
		return _stehen()
	ziel = null
	return c


func _stehen() -> Vector3:
	zustand = "steht"
	teil = ""
	gescheitert += 1
	_am_ziel = ziel != null or lab.bew.goal != null
	lab.bew.goal = null
	ziel = null
	_t = 0.5
	lab.melde(T.t("Er kommt hier nicht weiter.") + (" " + T.t("Mit Auto-Power versucht er es.") if not an and passt(hindernis) != "" else ""))
	return Vector3.ZERO


func _steht_schritt(dz: float, c: Vector3) -> Vector3:
	if lab.bew.goal != null or (c == Vector3.ZERO and not _am_ziel) or c.y < 0.0 or absf(c.z) > 0.3 or (c != Vector3.ZERO and _am_ziel):
		neu()                                                  # losgelassen, ein neues Ziel; drehen und zurück geht immer
		return c
	if _am_ziel or versuche >= VERSUCHE:                       # (nach zwei Versuchen erst wieder auf einen neuen Befehl)
		return Vector3.ZERO
	_t -= dz
	if _t <= 0.0:
		_t = 0.5
		var r := richtung(c)
		if r != Vector3.ZERO and voraus(r, _weite()).is_empty():
			neu()                                              # (der Weg ist wieder frei)
			return c
	return Vector3.ZERO


# ---- Körper und Boden (alles in den Massen des kleinen Roboters) ---------------------------------------------------------------------
func _fz() -> bool:
	return lab.fahrzeug()


func koerper() -> Dictionary:
	var v: String = lab.variante
	var k: Dictionary = (KOERPER[v] if KOERPER.has(v) else KOERPER["seg"]).duplicate()
	var kn := _koennen()
	if an and kn.has("geht"):
		k["geht"] = kn["geht"]
	return k


func _koennen() -> Dictionary:
	return lab.bew.koennen() if ["koennen", "koennen_start", "koennen_laeuft"].all(func(f): return lab.bew.has_method(f)) else {}


func bezug() -> Transform3D:
	"""seine Mitte; bei den Segment-Robotern der Kopf, beim Wanderwagen die Figur an der Deichsel"""
	if lab.model.has_method("figur_xf"):
		return lab.model.figur_xf()
	return _w.body_xf() if (_fz() or lab.klassisch() or not lab.model.has_method("segment_xf")) and lab.model.has_method("body_xf") else _w.segment_xf(0)


func _flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)


func _treffer(p: Vector3, alt: float, frei_ab: float) -> Array:
	"""[Höhe des Bodens, Steigung (tan)] unter p; unter einem hohen Balken der Boden darunter; LEER = keiner"""
	var h: Dictionary = _w.strahl(Vector3(p.x, alt + 1.6, p.z), Vector3(p.x, alt - 1.6, p.z))
	if h.is_empty():
		return [LEER, 0.0]
	var y: float = (h["position"] as Vector3).y
	if y - alt > 0.08:
		var u: Dictionary = _w.strahl(Vector3(p.x, y - 0.004, p.z), Vector3(p.x, alt - 0.6, p.z))
		if not u.is_empty():
			var y2: float = (u["position"] as Vector3).y
			var o: Dictionary = _w.strahl(Vector3(p.x, y2 + 0.004, p.z), Vector3(p.x, y, p.z))
			if not o.is_empty() and (o["position"] as Vector3).y - y2 > frei_ab:
				h = u
				y = y2
	var ny := clampf((h["normal"] as Vector3).y, 0.2, 1.0)
	return [y, sqrt(1.0 - ny * ny) / ny]


func _hoehe_bei(p: Vector3, alt: float) -> float:
	return float(_treffer(p, alt, 0.15)[0])


func _boden_hier() -> float:
	var p := bezug().origin
	var g := _hoehe_bei(p, p.y - 0.1)
	return g if g > LEER + 1.0 else p.y - 0.4


func voraus(r: Vector3, weite: float) -> Dictionary:
	"""das nächste, was er nicht von selbst nimmt: {art, abstand (von seiner Mitte), hoehe, tiefe, breite}; leer = der Weg ist frei"""
	var k := koerper()
	var grenze: float = k["geht"] if an else k["schafft"]
	var p := bezug().origin
	var q := Vector3(-r.z, 0, r.x)
	var da := 0.04 if float(k["halb"]) < 0.3 else 0.08
	var ab := INF
	var spur := 0.0
	var auf := true
	var stufig := false                                    # viele kleine Stufen übereinander: ein Fels
	var g0 := _boden_hier()
	for zs in [-0.8, 0.0, 0.8]:
		var z: float = zs * float(k["halb"])
		var a: float = float(k["vorn"]) * 0.7 + 0.0037       # (nie genau auf einer Fläche messen)
		var vor := _treffer(p + r * a + q * z, g0, k["kriecht"])
		if float(vor[0]) <= LEER + 1.0:
			vor = [g0, 0.0]
		var alt: float = vor[0]
		var rand := maxf(_hoehe_bei(p - r * 0.15 + q * z, g0), _hoehe_bei(p - r * 0.3 + q * z, g0))                                      # Höhe und Ort der letzten Kante hinab: ein flacher Graben zählt nicht als Absatz
		var rand_a := float(k["vorn"]) * 0.7                   # (vielleicht steht er schon darin)
		var stufen := []                                       # [Ort, Höhe davor, Sprung] der Stufen auf der Länge seines Körpers
		while a < weite and a <= ab:
			a += da
			var t := _treffer(p + r * a + q * z, alt, k["kriecht"])
			var hier: float = t[0]
			var luft := maxf(float(t[1]), float(vor[1])) * da * 1.3
			if hier <= LEER + 1.0 or alt - hier - luft > float(k["hinab"]):        # hinab oder kein Boden: kommt er bald wieder?
				var b := a
				var wieder := false
				while b - a <= float(k["luecke"]) and not wieder:
					b += da
					wieder = _hoehe_bei(p + r * b + q * z, alt) > alt - float(k["hinab"])
				if not wieder:
					if a < ab:
						ab = a
						spur = z
						auf = false
					break
				a = b
				t = _treffer(p + r * a + q * z, alt, k["kriecht"])
				hier = t[0]
			if alt - hier - luft > 0.05:
				rand = maxf(alt, rand) if a - rand_a <= float(k["luecke"]) else alt
				rand_a = a
			if hier - alt - luft > grenze and not (hier <= rand + 0.02 and a - rand_a <= float(k["luecke"]) + da):
				if a < ab:
					ab = a
					spur = z
					auf = true
					stufig = false
				break
			if hier - alt - luft > 0.02:                           # jede Stufe ginge, alle zusammen sind zu steil?
				stufen.append([a, alt, hier - alt - luft])
				while a - float(stufen[0][0]) > 2.0 * float(k["vorn"]):
					stufen.pop_front()
				if minf(hier - float(stufen[0][1]), stufen.reduce(func(s2, e2): return s2 + float(e2[2]), 0.0)) > grenze + 0.04:
					if float(stufen[0][0]) < ab:
						ab = stufen[0][0]
						spur = z
						auf = true
						stufig = true
					break
			alt = hier
			vor = t
	# eine dünne Wand zwischen zwei Messpunkten: waagrecht schauen
	for zs in [-0.8, 0.0, 0.8]:
		var o: Vector3 = Vector3(p.x, g0 + grenze + 0.02, p.z) + q * (float(zs) * float(k["halb"]))
		var h: Dictionary = _w.strahl(o, o + r * minf(weite, ab))
		if not h.is_empty() and absf((h["normal"] as Vector3).y) < 0.3:
			var a2 := _flach((h["position"] as Vector3) - o).length()
			var davor := _hoehe_bei(o + r * (a2 - da), g0)         # (bei einer Treppe zählt nur die eine Stufe)
			if a2 < ab - da * 1.5 and davor > LEER + 1.0 and _hoehe_bei(o + r * (a2 + 0.005), g0) - davor > grenze \
					and (a2 > float(k["luecke"]) or _hoehe_bei(o + r * (a2 + 0.005), g0) > maxf(_hoehe_bei(o - r * 0.15, g0), _hoehe_bei(o - r * 0.3, g0)) + 0.02):
				ab = a2
				spur = zs * float(k["halb"])
				auf = true
				stufig = false
	if ab == INF:
		return {}
	var out := _einordnen(p + q * spur, r, ab, auf, da, k, grenze)
	if stufig:
		out["stufig"] = true
		out["art"] = "absatz"
		var a3 := ab
		while a3 < ab + 0.5:                                    # (so hoch ist er auf dem ersten halben Meter)
			a3 += da * 0.5
			out["hoehe"] = maxf(out["hoehe"], float(_treffer(p + q * spur + r * a3, float(out["boden"]) + float(out["hoehe"]), k["kriecht"])[0]) - float(out["boden"]))
	return out


func _einordnen(p: Vector3, r: Vector3, ab: float, auf: bool, da: float, k: Dictionary, grenze: float) -> Dictionary:
	var g := _hoehe_bei(p + r * (ab - da * 1.5), p.y - 0.1)
	if g <= LEER + 1.0:
		g = p.y - 0.4
	var out := {"art": "absatz" if auf else "abgrund", "abstand": ab, "hoehe": 0.0, "tiefe": INF, "breite": INF, "boden": g}
	var hoch := g
	var a := ab + 0.01
	while a < ab + 2.2:
		var h := float(_treffer(p + r * a, g, k["kriecht"])[0])
		if auf:
			if a < ab + 0.5:
				hoch = maxf(hoch, h)
			if h < g + grenze:
				if h > LEER + 1.0:
					out["art"] = "hindernis"
					out["tiefe"] = a - ab
				break
		elif h > g - float(k["hinab"]):
			out["art"] = "graben"
			out["breite"] = a - ab
			break
		a += da * 0.5
	out["hoehe"] = hoch - g
	return out


# ---- der Umweg: eine kleine Höhenkarte und der kürzeste Weg darin ------------------------------------------------------------------------
func _planen(grenze: float) -> bool:
	"""sucht den Weg am Hindernis vorbei, zurück auf den alten Kurs (oder zum Ziel); false = es gibt keinen guten"""
	var k := koerper()
	var z := clampf(float(k["halb"]) * 0.42, 0.08, 0.22)
	var p := bezug().origin
	var fw := Vector3(cos(_kurs), 0, -sin(_kurs))
	var q := Vector3(-fw.z, 0, fw.x)
	var g0 := _boden_hier()
	var mz := NZ / 2
	var ho := PackedFloat32Array()
	var st := PackedFloat32Array()
	ho.resize(NX * NZ)
	st.resize(NX * NZ)
	for i in range(NX):
		for j in range(NZ):
			var t := _treffer(p + fw * ((i - HINTEN) * z) + q * ((j - mz) * z), g0, k["kriecht"])
			ho[i * NZ + j] = t[0]
			st[i * NZ + j] = t[1]
	var fest := PackedByteArray()
	fest.resize(NX * NZ)
	for i in range(NX):
		for j in range(NZ):
			var c0 := i * NZ + j
			if ho[c0] <= LEER + 1.0:
				fest[c0] = 1
				continue
			for m2 in [c0 + 1 if j < NZ - 1 else -1, c0 + NZ if i < NX - 1 else -1]:
				if m2 >= 0 and ho[m2] > LEER + 1.0 and absf(ho[c0] - ho[m2]) - maxf(st[c0], st[m2]) * z * 1.3 > grenze:
					fest[c0 if ho[c0] > ho[m2] else m2] = 1            # (die höhere Zelle: dort ist die Wand)
	# viele kleine Stufen übereinander (Fels): jede ginge, alle zusammen sind auf der Länge seines Körpers zu steil
	var wl := maxi(2, int(ceil(2.0 * float(k["vorn"]) / z)))
	for i in range(NX):
		for j in range(NZ):
			var c0 := i * NZ + j
			if ho[c0] <= LEER + 1.0:
				continue
			for m2 in [c0 + wl if j + wl < NZ else -1, c0 + wl * NZ if i + wl < NX else -1]:
				if m2 >= 0 and ho[m2] > LEER + 1.0 and absf(ho[c0] - ho[m2]) - maxf(st[c0], st[m2]) * wl * z * 1.3 > grenze + 0.04:
					fest[c0 if ho[c0] > ho[m2] else m2] = 1
	# dünne Wände, die zwischen zwei Zellen liegen: von allen vier Seiten waagrecht schauen
	var y := g0 + grenze + 0.02
	for i in range(NX):
		var a := p + fw * ((i - HINTEN) * z)
		_wand(fest, a - q * (mz * z), a + q * (mz * z), y, p, fw, q, z, mz)
		_wand(fest, a + q * (mz * z), a - q * (mz * z), y, p, fw, q, z, mz)
	for j in range(NZ):
		var a := p + q * ((j - mz) * z)
		_wand(fest, a - fw * (HINTEN * z), a + fw * ((NX - HINTEN) * z), y, p, fw, q, z, mz)
		_wand(fest, a + fw * ((NX - HINTEN) * z), a - fw * (HINTEN * z), y, p, fw, q, z, mz)
	var netz := AStarGrid2D.new()
	netz.region = Rect2i(0, 0, NX, NZ)
	netz.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	netz.update()
	var rad := float(k["halb"]) * 1.15 + 0.05
	var n := int(ceil(rad / z))
	for i in range(NX):
		for j in range(NZ):
			if fest[i * NZ + j] == 0:
				continue
			for di in range(-n, n + 1):
				for dj in range(-n, n + 1):
					var c := Vector2i(i + di, j + dj)
					if Vector2(di, dj).length() * z > rad or c.x < 0 or c.y < 0 or c.x >= NX or c.y >= NZ:
						continue
					if (di != 0 or dj != 0) and Vector2(c.x - HINTEN, c.y - mz).length() * z < rad:      # (wo er steht, kann er weg)
						continue
					netz.set_point_solid(c, true)
	var start := Vector2i(HINTEN, mz)
	netz.set_point_solid(start, false)
	# wohin? zum Ziel, sonst die erste freie Stelle auf dem alten Kurs hinter dem Hindernis
	var enden := range(HINTEN + int(float(hindernis["abstand"]) / z) + 1, NX).map(func(x): return Vector2i(x, mz))
	if ziel == null and k.has("lang"):
		var ab := mini(enden.size() - 1, int((float(k["lang"]) + minf(float(hindernis["tiefe"]), 0.5)) / z))
		enden = enden.slice(ab) + enden.slice(0, ab)
	if ziel != null:
		var v: Vector3 = _flach(ziel - p)
		var e := Vector2i(HINTEN + int(round(v.dot(fw) / z)), mz + int(round(v.dot(q) / z)))
		if Rect2i(1, 1, NX - 2, NZ - 2).has_point(e):
			enden = []
			var gut := INF                                       # (zu nahe an einer Wand: die nächste freie Stelle dort)
			for di in range(-n, n + 1):
				for dj in range(-n, n + 1):
					var c := e + Vector2i(di, dj)
					var weit := Vector2(di, dj).length()
					if weit < gut and Rect2i(0, 0, NX, NZ).has_point(c) and not netz.is_point_solid(c) and absf(ho[c.x * NZ + c.y] - float(ziel.y)) < grenze:
						gut = weit
						enden = [c]
	weg = []
	for e in enden:
		if netz.is_point_solid(e):
			continue
		var pfad := netz.get_id_path(start, e)
		if pfad.is_empty():
			continue
		if ziel == null and k.has("lang"):
			pfad = _nachzug(netz, pfad, mz, HINTEN + int((float(hindernis["abstand"]) + minf(float(hindernis["tiefe"]), 0.5) + float(k["lang"])) / z))
		var lang := 0.0
		for i in range(1, pfad.size()):
			lang += Vector2(pfad[i] - pfad[i - 1]).length() * z
		if an and not _koennen().is_empty() and lang > Vector2(e - start).length() * z + UMWEG_MAX * maxf(1.0, float(k["halb"]) / 0.24):
			return false                                         # (zu weit herum: kein guter Umweg)
		for c in pfad:
			var u := p + fw * ((c.x - HINTEN) * z) + q * ((c.y - mz) * z)
			u.y = ho[c.x * NZ + c.y]
			weg.append(u)
		_wi = 0
		_best = INF
		_fort = _zeit
		return true
	return false


func _nachzug(netz: AStarGrid2D, pfad: Array[Vector2i], mz: int, bis: int) -> Array[Vector2i]:
	"""mit etwas im Schlepp erst zurück auf den Kurs, wenn auch das Hinterste am Hindernis vorbei ist (sonst schneidet es die Ecke)"""
	var q := mz
	var n := 0
	for i in range(pfad.size()):
		if absi(pfad[i].y - mz) >= absi(q - mz):
			q = pfad[i].y
			n = i
	var out: Array[Vector2i] = pfad.slice(0, n + 1)
	var c := pfad[n]
	while c.x < mini(bis, NX - 2):
		c.x += 1
		if netz.is_point_solid(c):
			return pfad
		out.append(c)
	var rest := netz.get_id_path(c, Vector2i(maxi(pfad[pfad.size() - 1].x, mini(c.x + 8, NX - 1)), mz))
	if q == mz or rest.is_empty():
		return pfad
	out.append_array(rest.slice(1))
	return out


func _wand(fest: PackedByteArray, a: Vector3, b: Vector3, y: float, p: Vector3, fw: Vector3, q: Vector3, z: float, mz: int) -> void:
	a.y = y
	b.y = y
	var h: Dictionary = _w.strahl(a, b)
	if h.is_empty() or absf((h["normal"] as Vector3).y) > 0.3:
		return
	var v := _flach((h["position"] as Vector3) - (h["normal"] as Vector3) * 0.01 - p)
	var i := HINTEN + int(round(v.dot(fw) / z))
	var j := mz + int(round(v.dot(q) / z))
	if i < 0 or j < 0 or i >= NX or j >= NZ:
		return
	var davor := _hoehe_bei(p + v + _flach(h["normal"]).normalized() * z * 0.5, y - 0.02)
	if davor > LEER + 1.0 and float(_treffer(p + v, y - 0.02, koerper()["kriecht"])[0]) - davor > y - 0.02 - _boden_hier():      # (kein Balken, keine Stufe)
		fest[i * NZ + j] = 1


func _lenken(zu: Vector3, tempo: float) -> Vector3:
	"""Fahrbefehl zu diesem Punkt (seitwärts, vor, drehen)"""
	var x := bezug()
	var fw := _flach(x.basis.x).normalized()
	var v := _flach(zu - x.origin)
	var err := fw.signed_angle_to(v.normalized(), Vector3.UP) if v.length() > 0.02 else 0.0
	if _fz():
		return _lenken_fz(fw, err, tempo)
	if absf(err) > 0.9:
		return Vector3(0, 0, signf(err))
	var dreh := clampf(err / 0.5, -1.0, 1.0)
	return Vector3(0, tempo * (1.0 - 0.5 * absf(dreh)), dreh)


func _lenken_fz(fw: Vector3, err: float, tempo: float) -> Vector3:
	"""Fahrzeuge: langsamer; stösst es vorne an oder reicht der Lenkeinschlag nicht, setzt es ein Stück zurück"""
	_t -= _dz
	var frei := true
	if _t <= 0.0:
		_t = 0.1
		frei = _platz(fw)
	if _rueck <= 0.0 and (not frei or (_wie_auto() and absf(err) > 1.0)) and _platz(-fw):
		_rueck = 1.2
	if _rueck > 0.0:
		_rueck -= _dz
		return Vector3(0, -0.4, -signf(err) if _wie_auto() else 0.0)
	if absf(err) > 0.5 and not _wie_auto():
		return Vector3(0, 0, clampf(err, -0.6, 0.6))
	var dreh := clampf(err / 0.4, -1.0, 1.0)
	return Vector3(0, minf(tempo, 0.4) * (1.0 - 0.4 * absf(dreh)), dreh)


func _platz(r: Vector3) -> bool:
	"""dicht vor (hinter) dem Rumpf ist nichts im Weg und Boden da"""
	var k := koerper()
	var p := bezug().origin
	var g := _boden_hier()
	var q := Vector3(-r.z, 0, r.x) * float(k["halb"])
	for s in [-0.95, 0.0, 0.95]:
		var h := _hoehe_bei(p + r * (float(k["vorn"]) + 0.2) + q * float(s), g)
		if h > g + float(k["geht"]) + 0.02 or h < g - float(k["hinab"]):
			return false
	return true


func _wie_auto() -> bool:
	"""kann nicht an Ort drehen"""
	return _fz() and str(lab.bew.get("gang")) == "auto"


func _umweg_schritt(c: Vector3) -> Vector3:
	var p := bezug().origin
	var nah := maxf(0.34, float(koerper()["halb"]) * 1.4)
	while _wi < weg.size() - 1 and _flach((weg[_wi] as Vector3) - p).length() < nah:
		_wi += 1
	var rest := _flach((weg[weg.size() - 1] as Vector3) - p).length()
	if _wi >= weg.size() - 1 and rest < nah + 0.01:
		if ziel != null:
			_klettern_sperren(false)
			zustand = "frei"
			return c
		var f := _flach(bezug().basis.x).normalized()           # wieder auf dem alten Kurs: noch hindrehen
		var err := f.signed_angle_to(Vector3(cos(_kurs), 0, -sin(_kurs)), Vector3.UP)
		if absf(err) < 0.06 or _zeit - _fort > 12.0:
			neu()
			return c
		if _wie_auto():
			return Vector3(0, 0.5, clampf(err / 0.4, -1.0, 1.0))
		return Vector3(0, 0, clampf(err / 0.4, -1.0, 1.0)) if absf(err) > 0.12 else Vector3(0, 0.3, clampf(err / 0.4, -0.3, 0.3))
	var noch := float(weg.size() - _wi) + _flach((weg[_wi] as Vector3) - p).length()
	if noch < _best - 0.05:
		_best = noch
		_fort = _zeit
	elif _zeit - _fort > 8.0:                                  # er kommt nicht voran: neu planen, dann stehen bleiben
		_neu_geplant += 1
		if _neu_geplant > 2 or not _planen(float(koerper()["geht"])):
			return _stehen()
	return _lenken(weg[_wi], maxf(c.y, 0.3) if c.y > 0.0 else 1.0)


# ---- mit Power hinauf oder hinüber --------------------------------------------------------------------------------------------------------
func passt(h: Dictionary) -> String:
	"""welches Können hilft hier? "" = keines"""
	var k := _koennen()
	if k.is_empty() or h.is_empty():
		return ""
	var hoch := float(h["hoehe"])
	if h.has("stufig"):                                       # ein Fels aus Stufen: hinaufspringen geht nicht, nur klettern
		return "klettert" if hoch <= float(k.get("klettert", 0.0)) * float(k.get("versucht", 1.0)) else ""
	var duenn := float(h["tiefe"]) <= float(k.get("drueber_tiefe", 0.0))
	for mehr in [1.0, float(k.get("versucht", 1.0))]:         # zuerst, was sicher geht; dann, was er wenigstens versucht
		match str(h["art"]):
			"absatz":
				if hoch <= float(k.get("hinauf", 0.0)) * mehr:
					return "hinauf"
				if hoch <= float(k.get("klettert", 0.0)) * mehr:
					return "klettert"
			"hindernis":
				if duenn and hoch <= float(k.get("drueber", 0.0)) * mehr:
					return "drueber"
				if hoch <= float(k.get("klettert", 0.0)) * mehr:
					return "klettert"
				if float(h["tiefe"]) > 0.8 and hoch <= float(k.get("hinauf", 0.0)) * mehr:      # breit genug, um darauf zu stehen
					return "hinauf"
			"graben":
				if float(h["breite"]) <= float(k.get("weit", 0.0)):
					return "weit"
	return ""


func _kante_messen() -> void:
	"""wo ist die Kante, und wie liegt sie zu ihm? (drei waagrechte Strahlen)"""
	var r := Vector3(cos(_kurs), 0, -sin(_kurs))
	var p := bezug().origin
	_normal = -r
	_kante = p + r * float(hindernis["abstand"])
	if str(hindernis["art"]) == "graben":
		return
	var y := float(hindernis["boden"]) + (0.03 if hindernis.has("stufig") else float(hindernis["hoehe"]) * 0.6)      # (Fels: der Fuss zählt)
	var q := Vector3(-r.z, 0, r.x) * float(koerper()["halb"]) * 0.6
	var n := Vector3.ZERO
	var tr := []
	for s in [-1.0, 0.0, 1.0]:
		var o: Vector3 = Vector3(p.x, y, p.z) + q * s
		var h: Dictionary = _w.strahl(o, o + r * (float(hindernis["abstand"]) + 0.5))
		if not h.is_empty() and absf((h["normal"] as Vector3).y) < 0.5:
			n += _flach(h["normal"])
			tr.append(h["position"])
	if tr.is_empty() or n.length() < 0.2 or n.normalized().dot(-r) < 0.7:
		return
	_normal = n.normalized()
	var nah := INF
	for t in tr:                                               # die Ebene, die ihm am nächsten ist
		nah = minf(nah, -_flach((t as Vector3) - p).dot(_normal))
	_kante = p - _normal * nah


func _power_an() -> void:
	_power_vorher = lab.power
	if not lab.power:
		lab.set_power(true)
	mit_power += 1


func _power_aus() -> void:
	"""nur, was er selbst eingeschaltet hat"""
	if teil == "tun":
		teil = "anlauf"
		if not _power_vorher and lab.power:
			lab.set_power(false)


func _power_schritt(dz: float, c: Vector3) -> Vector3:
	var bew = lab.bew
	if teil == "tun":
		power_t += dz
		if bew.koennen_laeuft():
			return c if c.y > 0.0 and not _abbruch else Vector3.ZERO
		return _danach(c)
	if (c == Vector3.ZERO and ziel == null) or c.y < 0.0 or absf(c.z) > 0.3 or (c != Vector3.ZERO and ziel != null):       # losgelassen, er lenkt selbst
		neu()
		return c
	if _zeit - _fort > 30.0:
		return _stehen()
	if bew.has_method("koennen_bereit") and not bew.koennen_bereit():
		_fort += dz * 0.6                                       # (aufstehen und umdrehen dauert)
		return Vector3.ZERO
	if zustand == "versuch" and _drueben():                    # (gestürzt, aber drüben: er ist aufgestanden und geht weiter)
		return _weiter(c)
	if bew.mode != "gang":
		bew.start_gang(bew.gang)
	# hinstellen: so weit vor die Kante, gerade davor
	var x := bezug()
	var err := _flach(x.basis.x).normalized().signed_angle_to(-_normal, Vector3.UP)
	var ab := _flach(x.origin - _kante).dot(_normal)
	var soll: float = bew.koennen_abstand(_art, hindernis) if bew.has_method("koennen_abstand") else float(koerper()["vorn"]) + 0.1
	if teil == "anlauf":
		if absf(ab - soll) < 0.03 and absf(err) < 0.05:
			teil = "bereit"
			_t = 1.2                                               # (die Füsse zur Ruhe kommen lassen)
			return Vector3.ZERO
		var v := clampf((ab - soll) / 0.12, -0.6, 1.0)
		if absf(v) < 0.25:
			v = signf(v) * 0.25
		return Vector3(0, v if absf(err) < 0.5 and absf(ab - soll) >= 0.02 else 0.0, clampf(err / 0.25, -1.0, 1.0) if absf(err) > 0.02 else 0.0)
	_t -= dz
	if _t > 0.0:
		return Vector3.ZERO
	if _zurecht < 2 and (absf(ab - soll) > 0.045 or absf(err) > 0.07):      # (beim Ausschwingen verrutscht: nochmals hinstellen)
		_zurecht += 1
		teil = "anlauf"
		return Vector3.ZERO
	_zurecht = 0
	teil = "tun"
	_abbruch = false
	_power_an()
	versuche += 1
	return c if bew.koennen_start(_art, hindernis) else _danach(c)


func _danach(c: Vector3) -> Vector3:
	"""fertig: Power aus, hat es geklappt?"""
	_power_aus()
	var p := bezug().origin
	var drin := -_flach(p - _kante).dot(_normal)              # so weit ist seine Mitte hinter der Kante
	var gut := false
	match _art:
		"drueber", "weit":
			gut = drin > float(hindernis["tiefe" if _art == "drueber" else "breite"])
		_:
			gut = drin > 0.0 and _boden_hier() > _boden0 + 0.6 * float(hindernis["hoehe"])
	if bezug().basis.y.y < (0.9 if hindernis.has("stufig") else 0.5):      # (umgefallen, oder noch mitten im Fels)
		gut = false
	if _abbruch or (c == Vector3.ZERO and ziel == null):
		_abbruch = false
		neu()
		return c
	if gut:
		return _weiter(c)
	if versuche >= VERSUCHE and not _drueben():
		if lab.bew.mode != "gang":
			lab.bew.start_gang(lab.bew.gang)                    # (er steht im Gang und wartet)
		return _stehen()
	zustand = "versuch"
	if hindernis.has("stufig") and drin > -0.1 and bezug().basis.y.y > 0.3:      # mitten im Fels steckengeblieben: von dort aus weiter,
		teil = "tun"                                              # nicht rückwärts und ohne Power hinab
		_power_an()
		versuche += 1
		if lab.bew.koennen_start(_art, hindernis):
			return c
	teil = "anlauf"
	_fort = _zeit
	return Vector3.ZERO


func _weiter(c: Vector3) -> Vector3:
	"""geschafft: weiter auf dem alten Weg"""
	var z = ziel
	neu()
	if z != null:
		lab.bew.set_goal(z * (_g if _fz() else 1.0))
	else:
		lab.bew.start_gang(lab.bew.gang)
	if lab.bew.has_method("koennen_fertig"):
		lab.bew.koennen_fertig(_art)
	return c


func _drueben() -> bool:
	"""gestürzt, aber schon hinter dem Hindernis"""
	return str(hindernis["art"]) == "hindernis" and -_flach(bezug().origin - _kante).dot(_normal) > float(hindernis["tiefe"]) + 0.1


func _klettern_sperren(on: bool) -> void:
	if lab != null and lab.bew != null and "nicht_klettern" in lab.bew:
		lab.bew.nicht_klettern = on
