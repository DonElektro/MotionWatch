extends RefCounted
## Roboter-Labor «Robi»: Rennen mit Flugphase (roboter_robi_modell.gd, freigegeben, Nr. robi-3). Alles in Metern.
## Nur mit den Momenten der Antriebe und dem Bodenkontakt; hier wird keine Kraft auf einen Körper gegeben und kein Tempo gesetzt.
##
## Bedienen: start(bewegung), dann jeden Physik-Schritt step(dt) VOR modell.step(dt) statt bewegung.step(dt). soll_v: x vor
## (V_AUS … V_MAX m/s, 0 = zurück ins Gehen), y drehen (rad/s, + = links; bei hohem Tempo von selbst begrenzt, QUER_MAX). stopp(): er
## bremst, geht aus und bleibt stehen. «fertig»: er geht wieder; uebergib(bewegung), ab dann wieder bewegung.step(dt) (bis dahin rechnet step()
## selbst mit dem Gehen weiter). «gescheitert»: gestürzt, dann aufstehen. grund: warum er von selbst gebremst hat, sonst "".
##
## Ablauf: «läuft an» (er geht mit roboter_robi_bewegung.gd bis V_AN; mitten in einem Schritt springt er in den Lauf) -> «rennt» ->
## «bremst» (Tempo hinunter bis V_AUS, beim Aufsetzen übernimmt das Gehen) -> «geht wieder».
##
## Wie er rennt (jeden Physik-Schritt neu):
##   · Ein Fuss am Boden (Ts), beide in der Luft (Tf), der andere Fuss am Boden … Die Beinkraft folgt über den Stand einem runden Bogen
##     (_profil), so stark, dass der Schwerpunkt mit dem nötigen Tempo nach oben abhebt: das gefederte Bein, aber mit Momenten.
##   · Die Kraft zeigt ungefähr vom Fuss zum Schwerpunkt. Damit ist das Tempo am Ende des Stands eine lineare Funktion von Abstand und Tempo
##     am Anfang (_phi). Daraus rechnet er rückwärts, wohin der nächste Fuss muss (Trittstelle nach Raibert, aber vorausgerechnet),
##     und im Stand, wohin der Druckpunkt in der Sohle muss.
##   · Rumpf aufrecht: ein Moment um den Schwerpunkt aus der Neigung und dem DRALL DES GANZEN Körpers (nicht der Drehung des Beckens:
##     das kämpft gegen den Beinschwung, und er stürzt nach 10 bis 30 s; mit dem ganzen Drall 50 von 50 Läufen ohne Sturz).
##   · Schwungbein: Bahn gegen den Schwerpunkt, beim Aufsetzen so schnell nach hinten wie der Boden. Arme gegengleich.
##   · Kurve: Trittstellen weiter aussen, er lehnt sich hinein. Einmal pro Schritt schaut er so weit voraus, wie er zum Bremsen braucht:
##     den Boden (_voraus) und mit waagrechten Strahlen auf Brust- und Kniehöhe, ob dort eine Wand steht (wand).
##
## Gemessen 30.12.2026 (werkzeuge/roboter_robi_rennen_test.gd): 2.5 m/s, auch in Kurven mit 5 m Radius und mit Stössen bis 30 N·s; Momentgrenzen
## unverändert. 3.0 und 3.5 m/s gelangen nicht jedes Mal, darum V_MAX.

var TS := [0.27, 0.21]                 # s: ein Fuss am Boden (bei 0 und bei V_REF)
var TF := [0.06, 0.15]                 # s: beide in der Luft (Vorgabe; gemessen rund die Hälfte bis zwei Drittel, die Sohlen kommen früher an)
var TF_KURVE := 0.03                   # s: in der Kurve fliegt er kürzer (sonst kippt er)
const V_REF := 2.5
var FORM := 0.6                        # Kraftbogen sin^FORM: flacher als ein Sinus, das Knie braucht weniger Moment
var HOEHE := [0.95, 0.94]              # m: Schwerpunkt beim Aufsetzen und Abheben
var HALB := 0.075                      # m: halber Abstand der Fussspuren
var HUB := [0.08, 0.22]                # m: so hoch hebt er den Fuss
var RATE_AUF := 0.9                    # m/s² schneller
var RATE_AB := 1.3                     # m/s² langsamer
const V_AN := 0.65                     # m/s: ab diesem Geh-Tempo springt er in den Lauf
const AN_HANG := 3.5                   # s: am Hang geht er langsamer; danach genügt …
const V_AN_HANG := 0.38                # m/s
const AN_MAX := 10.0                   # s: länger versucht er nicht, in den Lauf zu kommen
const V_AUS := 0.7                     # m/s: so langsam geht er wieder
const V_MAX := 2.5
const V_HANG := 1.4                    # so viel langsamer am Hang (× Steigung, 8°: 2.0 m/s)
const DREH_MAX := 1.0                  # rad/s
const QUER_MAX := 1.3                  # m/s²: schärfer nimmt er keine Kurve
const UNEBEN := 0.035                  # m: grössere Absätze läuft er nicht an
const STEIL := 0.985                   # Normale y: rund 10°
const WAND_H := [0.45, 1.20]           # m über dem Boden: kniehoch und Brusthöhe
const WAND_BREIT := [-0.30, -0.15, 0.0, 0.15, 0.30]    # m neben seiner Mitte (Schultern und Arme)
const WAND_ZU := 0.55                  # m: so viel Platz braucht der Rumpf vor der Wand zusätzlich zum Bremsweg

# Regler
var K_G := 500.0                       # Rumpf aufrichten: Nm je rad (nicken, rollen) …
var D_G := 16.0                        # … und je Nms Drall des ganzen Körpers
var K_GY := 150.0                      # drehen
var D_GY := 16.0
var I_Y := 2.0                         # kg·m²: Drall, den die Kurve braucht
var MO_MAX := 0.12                     # m: so weit am Schwerpunkt vorbei darf die Bodenkraft zeigen
var MO_DREH := 0.04                    # m: … und so viel Drehmoment gibt die Sohle je N
var K_P := 0.8                         # Druckpunkt: Dämpfung am Ende des Stands
var K_H := 3.0                         # Höhe: m/s je m
var LEHNE := 4.0                       # ° nach vorne bei V_REF
var LERN_N := 0.15
var KURVE := 0.7                       # Anteil der Schräglage in der Kurve
var ARM := 0.7                         # Armschwung je Grad Beinschere

var G := 9.81
var _drall := Vector3.ZERO
var m
var b = null
var fertig := false
var gescheitert := false
var phase := ""
var grund := ""
var soll_v := Vector3.ZERO
var ist_v := Vector3.ZERO
var halt := false
var art := ""                          # an | lauf | aus
var teil := ""                         # stand | flug
var schritte := 0
var t := 0.0
var yaw := 0.0
var stand_s := 1
var Ts := 0.25
var Tf := 0.07
var h_td := 0.94
var by := 0.0                          # Boden unter dem Standfuss
var bn := Vector3.UP
var schwung := {}                      # Bein -> {p (gegen Schwerpunkt, Laufrichtung), y, t, F}
var info := {}
var korr := Vector3.ZERO
var _vs := Vector3.ZERO                # Summe des Tempos über einen Doppelschritt
var _vt := 0.0
var _nick := 0.0                       # gelernt: so viel mehr lehnt er sich vor
var _ns := 0.0
var _landung := {}
var _blick_t := 0.0                    # s seit dem letzten Blick auf eine Wand (läuft an)


func _init(modell) -> void:
	m = modell


func start(bewegung) -> void:
	b = bewegung
	fertig = false
	gescheitert = false
	halt = false
	grund = ""
	art = "an"
	phase = "läuft an"
	schritte = 0
	t = 0.0
	korr = Vector3.ZERO
	_nick = 0.0


func _bremsrate(H: Basis) -> float:
	"""downhill he brakes more gently (measured: 8° down at 1.3 m/s² he fell in 2 of 12 stops)"""
	var faellt := maxf(0.0, (bn.x * H.x.x + bn.z * H.x.z) / bn.y)
	return RATE_AB * clampf(1.0 - 2.5 * faellt, 0.5, 1.0)


func _will_aus() -> bool:
	return halt or soll_v.x < V_AUS


func stopp() -> void:
	halt = true


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func sohle(s: int) -> Vector3:
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func step(dt: float) -> void:
	G = m.schwere()
	match art:
		"an":
			_anlauf(dt)
		"lauf":
			_lauf(dt)
		_:
			b.step(dt)


func _anlauf(dt: float) -> void:
	b.gehen = true
	b.soll_v = Vector3(1.0, soll_v.y, 0)
	b.step(dt)
	if b.umgefallen:
		_sturz()
		return
	t += dt
	_blick_t += dt
	if not halt and _blick_t > 0.2:                            # zu nahe an einer Wand läuft er gar nicht erst los
		_blick_t = 0.0
		var W := Basis(Vector3.UP, b.yaw)
		var ab := wand((sohle(-1) + sohle(1)) * 0.5, W.x, b._bn[b.stand_s], 0.6 + WAND_ZU + maxf(b.ist_v.x, 0.0))
		if ab < INF:
			_bremse("Wand voraus")
	if not halt and b.grund != "":
		_bremse(b.grund)
	elif not halt and t > AN_MAX:
		_bremse("Kommt hier nicht in Schwung")
	if halt or soll_v.x < V_AUS:
		b.gehen = not halt
		b.soll_v = Vector3.ZERO
		_aus()
		return
	if b.phase == "ss" and b.t > b.T_ss * 0.45 and b.ist_v.x > (V_AN if t < AN_HANG else V_AN_HANG) and b._eilt < 0.3:
		art = "lauf"
		phase = "rennt"
		teil = "stand"
		stand_s = b.stand_s
		yaw = b.yaw
		ist_v = Vector3(b.ist_v.x, b.ist_v.y, 0)
		_takt()
		by = b._by[stand_s]
		bn = b._bn[stand_s]
		_voraus(Basis(Vector3.UP, yaw))
		if halt:                                               # vorne ist kein Platz zum Rennen: er geht weiter
			b.gehen = false
			_aus()
			return
		t = Ts * 0.35
		schwung = {}
		_hebt(-stand_s)
		schwung[-stand_s]["t"] = 0.12


func _aus() -> void:
	art = "aus"
	phase = "geht wieder"
	fertig = true


func _sturz() -> void:
	gescheitert = true
	phase = "gestürzt"
	art = "aus"
	b.umgefallen = true
	for s in m.bein:
		m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


func uebergib(_bewegung) -> bool:
	return fertig and not gescheitert


func _takt() -> void:
	var q := clampf(absf(ist_v.x) / V_REF, 0.0, 1.2)
	Ts = lerpf(TS[0], TS[1], q)
	Tf = lerpf(TF[0], TF[1], q) - TF_KURVE * clampf(absf(ist_v.x * ist_v.y) / QUER_MAX, 0.0, 1.0)
	h_td = lerpf(HOEHE[0], HOEHE[1], q)


func _hebt(s: int) -> void:
	var H := Basis(Vector3.UP, yaw)
	var F: Transform3D = m.fuss_xf(s)
	var so := sohle(s)
	var c: Vector3 = m.com()
	schwung[s] = {"p": H.inverse() * flach(so - c), "y": so.y, "t": 0.0, "F": H.inverse() * F.basis.orthonormalized()}
	m.bein[s]["art"] = "lage"


func _profil(x: float) -> float:
	return pow(sin(PI * clampf(x, 0.0, 1.0)), FORM)


func _phi(t0: float, A: float, h: float) -> Vector4:
	"""linear map of (distance from the foot, speed) over the rest of the stance: x'' = F(t) / (M h) · x"""
	var n := 10
	var d := (Ts - t0) / n
	var x1 := 1.0
	var v1 := 0.0
	var x2 := 0.0
	var v2 := 1.0
	for i in range(n):
		var a := A * _profil((t0 + (i + 0.5) * d) / Ts) / h
		x1 += v1 * d * 0.5
		x2 += v2 * d * 0.5
		v1 += a * x1 * d
		v2 += a * x2 * d
		x1 += v1 * d * 0.5
		x2 += v2 * d * 0.5
	return Vector4(x1, x2, v1, v2)


func _schub(t0: float, vy: float, ziel_vy: float) -> float:
	"""amplitude (m/s²) of the half sine so that the mass leaves the ground with ziel_vy"""
	var rest := Ts - t0
	var flaeche := 0.0
	for i in range(12):
		flaeche += _profil((t0 + (i + 0.5) * rest / 12.0) / Ts) * rest / 12.0
	return (ziel_vy - vy + G * rest) / maxf(flaeche, 0.02)


func _lauf(dt: float) -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	if P.basis.y.y < 0.6 or c.y - by < 0.62:
		_sturz()
		return
	t += dt
	_drall_ganz(c, v)
	var sv := Vector3.ZERO if _will_aus() else Vector3(minf(soll_v.x, V_MAX * (1.0 - V_HANG * sqrt(1.0 - bn.y * bn.y) / bn.y)), 0, 0)
	sv.y = clampf(soll_v.y, -DREH_MAX, DREH_MAX)
	sv.y = clampf(sv.y, -QUER_MAX / maxf(ist_v.x, 0.5), QUER_MAX / maxf(ist_v.x, 0.5))
	var H0 := Basis(Vector3.UP, yaw)
	ist_v.x = move_toward(ist_v.x, sv.x, (RATE_AUF if sv.x > ist_v.x else _bremsrate(H0)) * dt)
	ist_v.y = move_toward(ist_v.y, sv.y, 1.5 * dt)
	yaw += ist_v.y * dt
	phase = "bremst" if _will_aus() else "rennt"
	_takt()
	var H := Basis(Vector3.UP, yaw)
	_vs += H.inverse() * flach(v) * dt
	_vt += dt
	_ns += (asin(clampf(-(H.inverse() * P.basis.y).x, -1.0, 1.0)) + deg_to_rad(LEHNE) * clampf(ist_v.x / V_REF, 0.0, 1.0)) * dt
	# der Boden als schiefe Ebene durch den Standfuss: Höhe und Steigen zählen gegen sie
	var unten := sohle(stand_s) if teil == "stand" else c
	var bh := by - (bn.x * (c.x - unten.x) + bn.z * (c.z - unten.z)) / bn.y
	var steigt := -(bn.x * v.x + bn.z * v.z) / bn.y
	var h := maxf(c.y - bh, 0.5)
	var vyb := v.y - steigt
	var vy_ab := G * Tf * 0.5
	var A0 := _schub(0.0, -vy_ab, vy_ab)
	var ph0 := _phi(0.0, A0, h_td - 0.02)
	var vl := HALB * ph0.z / (1.0 + ph0.w)                     # seitwärts pendelt er mit diesem Tempo
	var rest_td := 0.0                                         # Zeit bis zum nächsten Aufsetzen
	var c_td := c                                              # dort ist der Schwerpunkt dann
	var v_td := v
	if teil == "stand":
		var rest := maxf(Ts - t, 0.0)
		var vy_ziel := clampf(vy_ab + (h_td - h - (vyb + vy_ab) * rest * 0.5) * K_H, 0.1, 0.9)
		var A := clampf(_schub(t, vyb, vy_ziel), 0.0, 3.2 * G)
		var ph := _phi(t, A, h)
		var ve := Basis(Vector3.UP, yaw + ist_v.y * (rest + Tf * 0.5)) * Vector3(ist_v.x + korr.x, 0, -stand_s * vl)
		var p0 := flach(sohle(stand_s))
		var wird := flach(c - p0) * ph.z + flach(v) * ph.w
		var p := p0 - (ve - wird) * (ph.z / (ph.z * ph.z + K_P))
		_standbein(c, P, H, p, A * _profil(t / Ts) * m.total_mass)
		var ab := flach(c - p0) * ph.x + flach(v) * ph.y + p0
		rest_td = rest + Tf
		v_td = wird
		c_td = ab + v_td * Tf
		if t >= Ts or (t > Ts * 0.7 and not m.fuss_kontakt(stand_s)):
			teil = "flug"
			t = 0.0
			_hebt(stand_s)
			stand_s = -stand_s                                 # der nächste
			info["ab_v"] = v
			info["ab_h"] = h
	if teil == "flug":
		var y0 := (float(_landung.get("y", by)) + h_td)
		var fall := v.y * v.y + 2.0 * G * (c.y - y0)
		rest_td = (v.y + sqrt(maxf(fall, 0.0))) / G if fall > 0.0 else 0.0
		c_td = flach(c) + flach(v) * rest_td
		v_td = flach(v)
	# Trittstelle des nächsten Fusses: so, dass er am Ende des Stands das gewünschte Tempo hat
	var s := stand_s if teil == "flug" else -stand_s
	var H1 := Basis(Vector3.UP, yaw + ist_v.y * rest_td)
	var ve1 := Basis(Vector3.UP, yaw + ist_v.y * (rest_td + Ts + Tf * 0.5)) * Vector3(ist_v.x + korr.x, 0, -s * vl)
	var d := (ve1 - flach(v_td) * ph0.w) / ph0.z               # Schwerpunkt gegen Fuss
	var r := H1.inverse() * -d
	r.x = clampf(r.x, -0.35, 0.5)
	var zo := ist_v.x * ist_v.y / G * h_td                     # in der Kurve treten beide Füsse weiter aussen auf
	r.z = zo + s * clampf(s * (r.z - zo), -0.02, 0.35)
	_boden(flach(c_td) + H1 * r)
	info["r"] = r
	_schwung(s, r, rest_td, c, v, P, H, H1, dt)
	# das andere Bein (nur im Flug: gerade abgehoben) zielt auf den übernächsten Tritt
	if teil == "flug":
		_schwung(-s, Vector3(ist_v.x * Ts * 0.5, 0, zo - s * HALB), rest_td + Ts + Tf, c, v, P, H, H1, dt)
		if m.fuss_kontakt(s) and (rest_td < 0.05 or t > Tf * 0.5) or t > 0.4:
			_landet(s, H, v)
	_arme(dt)


func _boden(o: Vector3) -> void:
	var q: Dictionary = m.strahl(Vector3(o.x, by + 0.6, o.z), Vector3(o.x, by - 0.6, o.z))
	if q.is_empty():
		_landung = {"y": by, "n": Vector3.UP}
	else:
		_landung = {"y": q["position"].y, "n": q["normal"]}


func _voraus(H: Basis) -> void:
	"""once per step: is the ground on his way (the arc he runs) fit for running, as far as he needs to stop?"""
	if halt:
		return
	var weit := ist_v.x * ist_v.x / (2.0 * _bremsrate(H)) + ist_v.x * 0.6 + 0.5
	var p := sohle(stand_s)
	var r := H.x
	if wand(p - H.z * (stand_s * HALB), r, bn, weit + WAND_ZU, ist_v.y / maxf(ist_v.x, 0.5)) < INF:
		_bremse("Wand voraus")
		return
	var y := by
	var n0 := bn
	for i in range(int(weit / 0.12)):
		p += r * 0.12
		r = r.rotated(Vector3.UP, ist_v.y * 0.12 / maxf(ist_v.x, 0.5))
		var q: Dictionary = m.strahl(Vector3(p.x, y + 0.7, p.z), Vector3(p.x, y - 0.7, p.z))
		if q.is_empty():
			_bremse("Lücke voraus")
			return
		var n: Vector3 = q["normal"]
		var soll := -(n0.x * r.x + n0.z * r.z) / n0.y * 0.12
		var knick := -(n.x * r.x + n.z * r.z) / maxf(n.y, 0.2) * 0.12
		var dy: float = q["position"].y - y
		if dy > maxf(maxf(soll, knick), 0.0) + UNEBEN or dy < minf(minf(soll, knick), 0.0) - UNEBEN:
			_bremse("Boden voraus zu uneben zum Rennen")
			return
		if n.y < STEIL:
			_bremse("Boden voraus zu steil zum Rennen")
			return
		y = q["position"].y
		n0 = n


func wand(o: Vector3, r: Vector3, n: Vector3, weit: float, bogen := 0.0) -> float:
	"""m from the point o on the ground to the first wall in the direction r (INF: free for «weit» m). Level rays at the height of
	knee and chest, over the width of his shoulders, along the arc (bogen: rad per m) and with the slope of the ground"""
	const STUECK := 0.4
	var q := o
	var steigung := -(n.x * r.x + n.z * r.z) / maxf(n.y, 0.2)
	var s := 0.0
	while s < weit:
		var l := minf(STUECK, weit - s)
		var z := r.cross(Vector3.UP)
		var e := q + r * l + Vector3(0, steigung * l, 0)
		for h in WAND_H:
			for k in WAND_BREIT:
				var von: Vector3 = q + z * k + Vector3(0, h, 0)
				var hit: Dictionary = m.strahl(von, e + z * k + Vector3(0, h, 0))
				if not hit.is_empty() and absf((hit["normal"] as Vector3).y) < 0.7:      # (steiler Boden: _voraus)
					return s + flach((hit["position"] as Vector3) - von).length()
		var b0: Dictionary = m.strahl(e + Vector3(0, 0.4, 0), e - Vector3(0, 0.4, 0))
		if not b0.is_empty():
			var nn: Vector3 = b0["normal"]
			e.y = (b0["position"] as Vector3).y
			steigung = -(nn.x * r.x + nn.z * r.z) / nn.y if nn.y > 0.9 else 0.0
		q = e
		s += l
		r = r.rotated(Vector3.UP, bogen * l)
	return INF


func _bremse(why: String) -> void:
	grund = why
	halt = true


func _landet(s: int, H: Basis, v: Vector3) -> void:
	teil = "stand"
	info["flug"] = t
	info["td_v"] = v
	t = 0.0
	stand_s = s
	by = _landung["y"]
	bn = _landung["n"]
	schwung.erase(s)
	m.bein[s]["art"] = "moment"
	m.bein[s]["reib"] = 3.0
	schritte += 1
	if schritte % 2 == 0:
		if _vt > 0.2:
			var f := ist_v.x - _vs.x / _vt
			if absf(f) < 0.5:
				korr.x = clampf(korr.x + f * 0.15, -0.3, 0.3)
			info["v"] = _vs / _vt
			_nick = clampf(_nick - _ns / _vt * LERN_N, -0.25, 0.25)
		_vs = Vector3.ZERO
		_vt = 0.0
		_ns = 0.0
	_voraus(H)
	if _will_aus() and ist_v.x <= V_AUS and (H.inverse() * v).x < V_AUS + 0.25:
		_ins_gehen(s)


func _ins_gehen(s: int) -> void:
	"""hands over in the moment a foot has landed: the walk goes on in single support on it"""
	b._stand()
	b.phase = "ss"
	b.t = 0.0
	b.stand_s = s
	b.yaw = yaw
	b.gehen = not halt
	b.soll_v = Vector3(0.4, 0, 0) if b.gehen else Vector3.ZERO
	b.ist_v = Vector3(ist_v.x, ist_v.y, 0)
	b.T_ss = b.SS[0]
	b.T_ds = b.DS[0]
	b._b = by
	b._by = {-1: by, 1: by}
	b._h = m.com().y - by
	b.schwung = {"p": sohle(-s), "F": m.fuss_xf(-s), "tick": 0}
	m.bein[-s]["art"] = "lage"
	_aus()


func _drall_ganz(c: Vector3, v: Vector3) -> void:
	"""angular momentum of the whole body about its centre of mass"""
	_drall = Vector3.ZERO
	for i in range(m.bodies.size()):
		_drall += (m.mitte_von(i) - c).cross(m.tempo_von(i) - v) * m.masse_von(i) + m.drall_von(i)


func _in_sohle(s: int, q: Vector3) -> Vector3:
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := flach(q - o)
	var rand := 0.012 + clampf((1.0 - F.basis.y.dot(bn)) * 4.0, 0.0, 0.03)
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + F.basis.x * clampf(d.dot(x), -lx, lx) + F.basis.z * clampf(d.dot(z), -lz, lz)


func _standbein(c: Vector3, P: Transform3D, H: Basis, p: Vector3, fz: float) -> void:
	var q := (H * Basis(Vector3.RIGHT, -atan(ist_v.x * ist_v.y / G) * KURVE) * Basis(Vector3.BACK, _nick - deg_to_rad(LEHNE) * clampf(ist_v.x / V_REF, 0.0, 1.0)) * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var Mo := e * K_G - _drall * D_G
	Mo.y = e.y * K_GY - (_drall.y - I_Y * ist_v.y) * D_GY
	var g := fz * MO_MAX                                     # mehr als so weit am Schwerpunkt vorbei drückt er nicht
	Mo = Vector3(clampf(Mo.x, -g, g), clampf(Mo.y, -fz * MO_DREH, fz * MO_DREH), clampf(Mo.z, -g, g))
	var pp := _in_sohle(stand_s, p)
	var h := maxf(c.y - pp.y, 0.4)
	var f := flach(c - pp) * (fz / h) + Vector3(Mo.z, 0, -Mo.x) / h
	f = f.limit_length(fz * 0.7)
	f.y = fz
	info["p"] = pp
	info["fz"] = fz
	info["Mo"] = Mo
	_momente(stand_s, f, pp, Mo.y)


func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
	var L: Dictionary = m.bein[s]
	var kr := f
	var mo := wo.cross(f) + Vector3(0, my, 0)
	for k in range(5, -1, -1):
		var bi: int = L["bi"][k]
		var sv: Dictionary = m.servos[L["si"][k]]
		var g := Vector3(0, -G * m.masse_von(bi), 0)
		kr += g
		mo += m.mitte_von(bi).cross(g)
		var pa: Transform3D = m.frame_of(sv["parent"])
		var ax: Vector3 = pa.basis * (sv["axis"] as Vector3)
		var o: Vector3 = m.frame_of(bi).origin
		var tau := -(mo - o.cross(kr)).dot(ax)
		var rel: float = (m.dreh_von(bi) - m.dreh_von(sv["parent"])).dot(ax)
		tau -= rel * 1.0
		if k == 3 and float(sv["angle"]) > -4.0:
			tau -= (float(sv["angle"]) + 4.0) * 12.0
		L["tau"][k] = tau


func _schwung(s: int, r: Vector3, rest: float, c: Vector3, v: Vector3, P: Transform3D, H: Basis, H1: Basis, dt: float) -> void:
	if not schwung.has(s):
		return
	var S: Dictionary = schwung[s]
	S["t"] += dt
	var T: float = S["t"] + rest
	var a := clampf(float(S["t"]) / maxf(T, 0.01), 0.0, 1.0)
	var vr := H.inverse() * flach(v)
	var a2 := a * a
	var a3 := a2 * a
	var p0: Vector3 = S["p"]
	var o := p0 * (2 * a3 - 3 * a2 + 1) + (-vr * T) * (a3 - 2 * a2 + a) + r * (3 * a2 - 2 * a3) + (-vr * T * 0.9) * (a3 - a2)
	var auf := pow(sin(PI * pow(a, 0.8)), 2.0)
	var q := flach(c) + H * o
	var bod: float = _landung.get("y", by)
	q.y = lerpf(S["y"], bod - 0.012, a2 * (3.0 - 2.0 * a)) + lerpf(HUB[0], HUB[1], clampf(ist_v.x / V_REF, 0, 1)) * auf
	var n: Vector3 = _landung.get("n", Vector3.UP)
	var x := (H1.x - n * H1.x.dot(n)).normalized()
	var R := Basis(x, n, x.cross(n)) * Basis(Vector3.BACK, deg_to_rad(-35.0 * auf * clampf(ist_v.x / V_REF, 0, 1)))
	R = (H * (S["F"] as Basis)).orthonormalized().slerp(R.orthonormalized(), clampf(a / 0.5, 0.0, 1.0))
	var F := Transform3D(R, q + R * Vector3(-(m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, m.u("fuss_hoehe"), 0))
	var w: Array = m.bein_ik(s, P.affine_inverse() * F)
	for k in range(6):
		m.servos[m.bein[s]["si"][k]]["target"] = w[k]


func _arme(dt: float) -> void:
	var q := clampf(ist_v.x / V_REF, 0.0, 1.0)
	var d: float = float(m.servos[m.bein[1]["si"][2]]["angle"]) - float(m.servos[m.bein[-1]["si"][2]]["angle"])
	var zi := {"skl": ARM * d, "skr": -ARM * d, "sxl": 10.0, "sxr": 10.0, "szl": 0.0, "szr": 0.0, "ell": lerpf(40, 85, q), "elr": lerpf(40, 85, q),
			"hdl": 0.0, "hdr": 0.0, "tz": 0.0, "tk": -6.0 * q, "ay": 0.0, "ah": 3.0 * q}
	for k in zi:
		var sv: Dictionary = m.servos[m.servo_index(k)]
		var x := float(sv["target"])
		sv["target"] = x + clampf((zi[k] - x) * minf(1.0, dt * 20.0), -450.0 * dt, 450.0 * dt)
