extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2: Umbau zwischen den Modi, Fahrantrieb und Mitfahren. Entsteht mit set_modus() des Wagens
## (roboter_fahrzeug_wagen.gd, dort «fahrt») und verschwindet, sobald er wieder an der Deichsel gezogen wird: dann rechnet alles wie vorher.
##   roboter_fahrzeug_wagen_klapprad.gd  drittes Rad: Bodenkraft, Lenkung, Bild
##   roboter_fahrzeug_wagen_buegel.gd    Zugbügel: die Figur hinter dem Wagen
##   roboter_fahrzeug_wagen_hangschutz.gd  tastet den Boden voraus ab: steil hinunter im Schritttempo, hält an, bevor er kippen würde
##
## Umbau (nur im Stand, die Scheiben halten): eine Liste von Stufen, je Stufe ein paar Werte 0 … 1 und ein Weg der Figur. Solange das Klapprad
## nicht trägt, hält die Figur den Wagen an der Deichsel (dieselbe Kraft wie beim Ziehen).
## Mitfahren: Sitz auf dem Deckel mitten über der Achse, Beine links und rechts neben dem Deckel, Füsse vorne unten auf einer Fussstange,
## Klapplenker. Fussstange, Lenker und Rad sind verbunden (halber Winkel des Rads). Fahrer = 75 kg am Sitz (Rumpf und Beine getrennt), fest auf
## dem Wagen gerechnet. Er lehnt sich (_lehnen, nur sein Rumpf verschiebt sich): bergauf und beim Anfahren
## nach vorne, sonst hebt das Klapprad ab, quer am Hang bergwärts. In die Kurve lehnt er sich nicht.
## Anfahrschutz: der Schwerpunkt liegt nur rund 10 cm vor der Achse. Der Wagen beschleunigt nur so stark, dass das Klapprad am Boden bleibt.
## Antrieb: Tempo-Regler auf die Kraft der beiden Nabenmotoren, dazu die Hangkraft aus Neigung × gewogenem Gewicht. Was die Motoren nicht
## bremsen können (Leistung, voller Akku), übernehmen die Scheiben. Im Stand halten die Scheiben.
## Bremse am Klapprad: bergab liegt das Gewicht vorne, die Hinterräder rutschen. Mehr als HINTEN der Last auf den Hinterrädern bremst darum das
## Klapprad (_vorne_bremsen); es lässt nach, wenn hinten weniger als HINTEN_REST des Gewichts bleibt, sonst kippte er nach vorne.
## Kurvenbremse: so viel Seitenkraft hält der Wagen, bis ein Hinterrad abhebt (Kante Hinterrad - Klapprad):
##   a_kipp = g · (b / h · cos φ ∓ sin φ), b = halbe Spur · (Klapprad − Schwerpunkt) / Radstand, h = Höhe des Schwerpunkts, φ = Querneigung
## Davon bleibt RESERVE des ebenen Werts immer frei. Will der Fahrer enger lenken, bremst der Wagen ab, und die Lenkung gibt den
## Einschlag erst frei, wenn das Tempo dazu passt. Es ist keine Kraft, die ihn aufrecht hält: ohne Kurvenbremse kippt er um.
## Stabilisator: ein Drehstab zwischen den Schwingen (nur mit ausgefahrenem Klapprad), sonst legt er sich mit hohem Schwerpunkt stark in die Kurve.
## Loslassen, Sturz: Motoren aus, die Scheiben bremsen sanft bis zum Halt (roboter_fahrzeug_wagen.gd _antrieb_step wie beim Ziehen).

const KLAPPRAD = preload("res://scripts/roboter_fahrzeug_wagen_klapprad.gd")
const HANG = preload("res://scripts/roboter_fahrzeug_wagen_hangschutz.gd")
const BUEGEL = preload("res://scripts/roboter_fahrzeug_wagen_buegel.gd")

const DAUER := {"rad": 2.0, "deichsel": 1.6, "lenker": 0.8, "sitz": 1.2, "buegel": 0.8}     # s
const GEHT_V := 1.5                    # m/s: so geht die Figur beim Umbau um den Wagen
const NEBEN := 0.80                    # m neben der Mitte des Wagens
const SITZ := Vector2(-0.15, 0.72)     # Hüftgelenk: x (= über der Achse, wenn sie 35 cm vom Heck liegt), Höhe über dem Boden
const M_RUMPF := 51.0                  # kg: Fahrer ohne Beine …
const M_BEINE := 24.0                  # … und die Beine
const RUECKWAERTS := 4.0               # km/h
const BESCHL := 1.0                    # m/s²
const ROLLEN := 1.0                    # m/s²: Gas weg (die Motoren bremsen und laden)
const BREMSEN := 3.0                   # m/s²: Bremse ganz gezogen
const KURVE_BREMSEN := 2.0             # m/s²: die Kurvenbremse
const HANG_BREMSEN := 2.0              # m/s²: der Hangschutz
const QUER_AB := 0.07                  # rad (4°): ab dieser Querneigung bremst er höchstens so, dass er nicht zur Seite kippt …
const QUER_BREMSEN := 0.8              # m/s²: … aber immer mindestens so
const HINTEN := 0.45                   # Bremskraft / Last der Hinterräder, darüber hilft das Klapprad
const HINTEN_REST := 0.12
const KP := 500.0                      # N je m/s
const KI := 500.0                      # N je m
const RESERVE := 0.40                  # so viel der Kippgrenze auf ebenem Boden bleibt frei
const QUER_RUCK := 3.0                 # m/s³: so schnell darf die Seitenkraft wachsen
const LENK_HAND := 80.0                # °/s: so schnell lenkt der Fahrer
const HEBEL := 0.5                     # Winkel von Fussstange und Lenker / Winkel des Rads
const STAB := 22000.0                  # N/m: Drehstab-Stabilisator zwischen den Schwingen
const DAEMPFER := 2400.0               # N·s/m je Hinterrad mit Klapprad
const VOR_MIN := 0.06                  # m: so weit soll der Schwerpunkt (mit Hang und Beschleunigung) vor der Achse bleiben, dafür lehnt er sich
const VOR_MAX := 0.22
const VOR_REST := 0.015                # m: … und so weit lässt ihn der Anfahrschutz höchstens zurück
const LEHNEN := [-0.10, 0.24]          # m: so weit bringt er seinen Rumpf nach hinten / vorne
const LEHN_QUER := 0.12                # m bergwärts
const LEHN_V := 0.4                    # m/s
const LUFT := 0.36                     # N/(m/s)²: ½ · 1.2 kg/m³ · 0.6 m²
const BLINK_AB := 0.14                 # rad (8°): gewünschter Einschlag, ab dem der Blinker geht
const KIPP_WARNUNG := 3.0              # °
const FUSS := Vector2(0.36, 0.275)     # Fussstange: x, Höhe
const FUSS_Z := 0.37
const GRIFF := Vector2(0.30, 1.02)     # Lenker: x, Höhe der Griffe
const GRIFF_Z := 0.20

var w                                  # roboter_fahrzeug_wagen.gd
var rad                                # KLAPPRAD
var buegel                             # BUEGEL
var ziel := ""                         # der Modus, in dem er ist oder zu dem er umbaut
var werte := {"rad": 0.0, "deichsel": 0.0, "lenker": 0.0, "sitz": 0.0, "buegel": 0.0}
var stufen: Array = []                 # noch zu tun
var stufen_zahl := 1
var deichsel_an := true                # die Figur hält noch / wieder die Deichsel
var gestuerzt := false
var hang                               # HANG
var hangschutz := true                 # (nur für die Gegenprobe im Test)
var vorne_bremse := true               # (ebenso)
var kurvenbremse := true               # (nur für die Gegenprobe im Test)
var gas := 0.0                         # Befehl −1 … 1 (roboter_fahrzeug_wagen_bewegung.gd)
var lenken := 0.0                      # −1 … 1, + = links
var bremse := 0.0                      # 0 … 1
var v_soll := 0.0
var lenk_wunsch := 0.0                 # rad, + = links: was der Fahrer will
var v_kurve := INF                     # m/s: so schnell darf er mit diesem Wunsch
var zu_steil := false                  # er fährt nicht weiter hinauf, weil das Klapprad abheben würde
var steht := true                      # die Scheiben halten ihn im Stand
var lehnt := 0.0                       # m, + = Rumpf nach vorne
var lehnt_z := 0.0                     # m, + = nach rechts
var _lehnt_m := Vector2.ZERO                  # damit sind die Massen gerechnet
var _a := 0.0                          # m/s², jetzt verlangt (+ = schneller vorwärts)
var _i := 0.0
var _hang := 0.0                       # rad, geglättet: Querneigung, + = rechts tiefer
var _leer := 0.0                       # s: so lange ist das Klapprad schon in der Luft
var _verz := 0.0                       # m/s², jetzt verlangte Verzögerung
var _pfad: Array = []
var _seite := 1.0
var _nr := 0
var _teile := {}


func _init(wagen) -> void:
	w = wagen
	rad = KLAPPRAD.new(w)
	buegel = BUEGEL.new(w, self)
	hang = HANG.new(w, self)


# ---- Umbau --------------------------------------------------------------------------------------------------------------------
func umbauen(von: String, nach: String) -> void:
	stufen = []
	gestuerzt = false
	match von:
		"ziehen":
			stufen += [{"rad": 1.0}, {"los": true}, {"deichsel": 1.0, "geht": "seite" if nach == "mitfahren" else "hinten"}]
		"mitfahren":
			stufen += [{"sitz": 0.0}, {"lenker": 0.0}]
		"buegel":
			stufen += [{"buegel": 0.0}]
	match nach:
		"ziehen":
			stufen += [{"deichsel": 0.0, "geht": "vorne"}, {"haelt": true}, {"rad": 0.0}]
		"mitfahren":
			stufen += [{"geht": "seite"}, {"lenker": 1.0}, {"sitz": 1.0}]
		"buegel":
			stufen += [{"geht": "hinten"}, {"buegel": 1.0}]
	stufen.append({"fasst": true})
	stufen_zahl = stufen.size()
	ziel = nach
	v_soll = 0.0
	_i = 0.0
	steht = true


func umbau() -> bool:
	return not stufen.is_empty()


func fortschritt() -> float:
	return 1.0 - float(stufen.size()) / float(stufen_zahl)


func fertig() -> void:
	"""sofort am Ende des Umbaus (neu hingestellt)"""
	stufen = []
	gestuerzt = false
	lehnt = 0.0
	lehnt_z = 0.0
	_lehnt_m = Vector2.ZERO
	if ziel == "ziehen":
		return
	deichsel_an = false
	rad.f = 1.0
	werte = {"rad": 1.0, "deichsel": 1.0, "lenker": 1.0 if ziel == "mitfahren" else 0.0, "sitz": 1.0 if ziel == "mitfahren" else 0.0, "buegel": 1.0 if ziel == "buegel" else 0.0}
	w._massen()


func _umbau_step(dt: float) -> void:
	if stufen.is_empty():
		return
	var s: Dictionary = stufen[0]
	var da := true
	for k in s:
		match k:
			"geht":
				da = _geht(str(s[k]), dt) and da
			"los":
				deichsel_an = false
				w.fig_v = 0.0
			"haelt":                                       # she takes the ball where it is and holds the wagon up
				if not deichsel_an:
					deichsel_an = true
					w.fig_yaw = _yaw()
					w._fig_neu = 0
					w.huefte_h = w.kup_h()
					var kugel: Vector3 = w._xf() * w.kup_lokal()
					var y = w._boden_unter(kugel + w._vor() * w.kup_hinten(), 0.2)
					w._figur_an_kugel()
					w._fig_neu = 0
					if y != null:
						w.fig_pos.y = float(y)
						w.huefte_h = kugel.y - float(y)
					w._hueft_alt = w.huefte()
				da = not w.wird_angehoben()
			"fasst":
				w.angekuppelt = true
				buegel.fassen()
			_:
				werte[k] = move_toward(float(werte[k]), float(s[k]), dt / float(DAUER[k]))
				if is_equal_approx(float(werte[k]), float(s[k])):
					werte[k] = float(s[k])
				else:
					da = false
	rad.f = werte["rad"]
	if w._deichsel_form != null:
		(w._deichsel_form as CollisionShape3D).disabled = float(werte["deichsel"]) > 0.02
	_nr += 1
	if _nr % 6 == 0 or da:
		w._massen()
	if da:
		stufen.pop_front()
		_pfad = []
		_seite = 1.0 if (w._xf().affine_inverse() * (w.fig_pos as Vector3)).z >= -0.05 else -1.0
		if stufen.is_empty() and ziel == "ziehen":
			w._fahrt_weg()


func _yaw() -> float:
	var f: Vector3 = w._xf().basis.x
	return atan2(-f.z, f.x)


func _ort(name: String) -> Vector2:
	"""wo die Figur steht (x, z im Rahmen des Wagens)"""
	match name:
		"vorne":
			return Vector2(w.kup_lokal().x + w.kup_hinten(), 0)
		"seite":
			return Vector2(SITZ.x, _seite * NEBEN)
	return Vector2(BUEGEL.GRIFF.x - BUEGEL.ARM, 0)


func _geht(name: String, dt: float) -> bool:
	"""zu Fuss um den Wagen; -> da"""
	var xf: Transform3D = w._xf()
	var l3: Vector3 = xf.affine_inverse() * (w.fig_pos as Vector3)
	var p := Vector2(l3.x, l3.z)
	if _pfad.is_empty():
		var z := _ort(name)
		if p.distance_to(z) > 0.05:
			if absf(p.y) < NEBEN - 0.05 and (absf(z.y) > 0.1 or signf(p.x) != signf(z.x)):
				_pfad.append(Vector2(p.x, _seite * NEBEN))
			if absf(z.y) < 0.1 and absf(p.x - z.x) > 0.3:
				_pfad.append(Vector2(z.x, _seite * NEBEN))
		_pfad.append(z)
	var weg := GEHT_V * dt
	var blick := _yaw()
	w.fig_v = 0.0
	var da := false
	while weg > 0.0 and not da:
		var d: Vector2 = (_pfad[0] as Vector2) - p
		if d.length() > weg:
			p += d.normalized() * weg
			w.fig_v = GEHT_V
			var dw: Vector3 = xf.basis * Vector3(d.x, 0, d.y)
			blick = atan2(-dw.z, dw.x)
			w._weg_bild += weg
			break
		weg -= d.length()
		p = _pfad[0]
		if _pfad.size() > 1:
			_pfad.pop_front()
		else:
			da = true
	var q: Vector3 = xf * Vector3(p.x, l3.y, p.y)
	var y = w._boden_unter(q, 0.6)
	if y != null:
		q.y = move_toward(q.y, float(y), 2.0 * dt)
	w.fig_pos = q
	w.fig_yaw = rotate_toward(w.fig_yaw, blick, 6.0 * dt)
	return da and absf(wrapf(w.fig_yaw - _yaw(), -PI, PI)) < 0.05


func massen(teile: Array) -> void:
	"""was sich gegen das Ziehen verschiebt (Liste aus masse_teile() des Wagens): Klapprad, Deichsel, der Fahrer am Sitz"""
	teile[2][1] = rad.nabe_lokal()
	teile[3][1] = (teile[3][1] as Vector3).lerp(Vector3(0.08, w.h_lokal(0.57), 0), float(werte["deichsel"]))
	teile[3][2] = Vector3(lerpf(w.DEICHSEL_L, 0.8, float(werte["deichsel"])), 0.05, 0.05)
	var s := smoothstep(0.3, 1.0, float(werte["sitz"]))
	if s > 0.0:
		teile.append([M_RUMPF * s, Vector3(SITZ.x - 0.01 + lehnt, w.h_lokal(SITZ.y + 0.30 - 1.2 * (lehnt * lehnt + lehnt_z * lehnt_z)), lehnt_z), Vector3(0.25, 0.80, 0.42)])
		teile.append([M_BEINE * s, Vector3(0.12, w.h_lokal(0.60), 0), Vector3(0.60, 0.25, 0.65)])


func _vor() -> float:
	"""m: Schwerpunkt vor der Achse, waagrecht gemessen (Hang eingerechnet)"""
	return w.com_lokal.x - float(w._rad_x()[0]) - (w.com_lokal.y + w.h_mitte) * w._xf().basis.x.y


func _lehnen(dt: float) -> void:
	"""der Fahrer lehnt sich so weit vor oder zurück, dass das Klapprad gut belastet bleibt"""
	if float(werte["sitz"]) < 0.35:
		lehnt = move_toward(lehnt, 0.0, LEHN_V * dt)
		lehnt_z = move_toward(lehnt_z, 0.0, LEHN_V * dt)
		return
	var v: float = _vor() - (w.com_lokal.y + w.h_mitte) * maxf(_a, 0.0) / w._g()      # (slowing down uphill he stays in front)
	var fehlt := maxf(0.0, VOR_MIN - v) - maxf(0.0, v - VOR_MAX)
	if fehlt == 0.0:                                        # room to spare: upright again
		fehlt = clampf(-lehnt * M_RUMPF / w.total_mass, minf(0.0, VOR_MIN + 0.01 - v), maxf(0.0, VOR_MAX - 0.01 - v))
	lehnt = move_toward(lehnt, clampf(lehnt + fehlt * w.total_mass / M_RUMPF, LEHNEN[0], LEHNEN[1]), LEHN_V * dt)
	lehnt_z = move_toward(lehnt_z, clampf(-0.6 * tan(_hang), -LEHN_QUER, LEHN_QUER) if absf(_hang) > 0.05 else 0.0, 0.5 * LEHN_V * dt)
	if _lehnt_m.distance_to(Vector2(lehnt, lehnt_z)) > 0.004:
		_lehnt_m = Vector2(lehnt, lehnt_z)
		w._massen()


func a_anfahren(vorgelehnt := 0.0) -> float:
	"""m/s²: stärker beschleunigt er nicht, sonst hebt das Klapprad ab (am Zugbügel zieht die Figur 1 m über dem Boden nach hinten). < 0: zu steil.
	vorgelehnt = m, um die der Schwerpunkt noch weiter nach vorne käme"""
	var vor := _vor() + vorgelehnt
	var h: float = w.com_lokal.y + w.h_mitte
	var M: float = w.total_mass
	if ziel == "buegel":
		return minf(BESCHL, (M * w._g() * (vor - VOR_REST) - float(buegel.zug_erwartet()) * BUEGEL.GRIFF.y) / (M * h + BUEGEL.MASSE * BUEGEL.GRIFF.y))
	return minf(BESCHL, (vor - VOR_REST) / h * w._g())


func kipp_hinten() -> float:
	"""° bis er über die Achse nach hinten kippt"""
	return rad_to_deg(atan2(w.com_lokal.x - float(w._rad_x()[0]), w.com_lokal.y + w.h_mitte) - asin(clampf(w._xf().basis.x.y, -1.0, 1.0)) - atan(maxf(0.0, _a) / w._g()))


func fahrer_kg() -> float:
	return (M_RUMPF + M_BEINE) * smoothstep(0.3, 1.0, float(werte["sitz"]))


# ---- hinstellen -----------------------------------------------------------------------------------------------------------------
func rad_last() -> float:
	"""N auf dem Klapprad im Stand auf ebenem Boden"""
	var ax: float = w._rad_x()[0]
	return maxf(0.0, w.total_mass * w._g() * (w.com_lokal.x - ax) / (KLAPPRAD.X_VORN - ax))


func stand_xf(ein: Array) -> Transform3D:
	var ax: float = w._rad_x()[0]
	var nabe := Vector3(ax, w.y_rad_ruhe() - float(w.bp["federweg"]) * w.RUHE_ANTEIL + float(ein[0]), 0)
	rad.null_stellen()
	rad._d["comp"] = clampf(rad_last() / KLAPPRAD.FEDER, 0.0, KLAPPRAD.FEDERWEG)
	rad.kontakt = true
	var v: Vector3 = rad.nabe_lokal() - nabe
	var nick := asin(clampf((KLAPPRAD.R - w.r()) / v.length(), -1.0, 1.0)) - atan2(v.y, v.x)
	var B := Basis(Vector3(0, 0, 1), nick)
	var xf: Transform3D = w._root() * Transform3D(B, Vector3(ax, w.r() + 0.001, 0) - B * nabe)
	xf.basis = xf.basis.orthonormalized()
	return xf


func hinstellen() -> void:
	rad.hinstellen(rad_last())
	hang.null_stellen()
	v_soll = 0.0
	lenk_wunsch = 0.0
	v_kurve = INF
	gas = 0.0
	lenken = 0.0
	bremse = 0.0
	_i = 0.0
	_verz = 0.0
	_a = 0.0
	_hang = asin(clampf(-w._xf().basis.z.y, -1.0, 1.0))
	steht = true
	w.stuetzlast = 0.0
	for i in 4:                                            # already leaning as the slope wants it
		_lehnen(1.0)
	if w._deichsel_form != null:
		(w._deichsel_form as CollisionShape3D).disabled = true
	buegel.hinstellen()
	_fig_am_sitz()
	bild()


func _fig_am_sitz() -> void:
	if float(werte["sitz"]) > 0.0:
		w.fig_pos = w._xf() * Vector3(SITZ.x, w.h_lokal(0.0), _seite * NEBEN * (1.0 - smoothstep(0.0, 1.0, float(werte["sitz"]))))
		w.fig_yaw = _yaw()
		w.fig_v = w.tempo


# ---- loslassen, wieder aufsteigen -------------------------------------------------------------------------------------------------
func losgelassen() -> void:
	"""(w.loslassen() hat schon Motoren aus / Bremsen sanft gesetzt)"""
	v_soll = 0.0
	_i = 0.0
	buegel.losgelassen()
	if w.gekippt:
		stufen = []
		gestuerzt = true
		deichsel_an = false
		if float(werte["sitz"]) > 0.0:
			werte["sitz"] = 0.0                                # he is off the wagon: his weight too
			w._massen()
			var hin: Vector3 = w._xf().basis.y                   # he lands on the side it falls to
			hin.y = 0.0
			w.fig_pos = w._xf().origin + (hin.normalized() if hin.length() > 0.05 else Vector3(0, 0, 1)) * 1.6
			var y = w._boden_unter(w.fig_pos, 1.0)
			if y != null:
				w.fig_pos.y = float(y)
		w.fig_v = 0.0


func ankuppeln() -> void:
	"""wieder festhalten (sitzt er noch: sofort), sonst zuerst zum Wagen gehen"""
	if umbau():
		return
	if ziel == "mitfahren" and float(werte["sitz"]) >= 1.0:
		w.angekuppelt = true
		return
	gestuerzt = false
	_pfad = []
	_seite = 1.0 if (w._xf().affine_inverse() * (w.fig_pos as Vector3)).z >= 0.0 else -1.0
	stufen = [{"geht": "seite"}, {"sitz": 1.0}, {"fasst": true}] if ziel == "mitfahren" else [{"geht": "hinten"}, {"fasst": true}]
	stufen_zahl = stufen.size()


# ---- jeden Physik-Schritt -----------------------------------------------------------------------------------------------------------
func schritt(dt: float) -> void:
	"""vor der Rechnung der beiden grossen Räder: alle Kräfte, die es beim Ziehen nicht gibt"""
	_umbau_step(dt)
	if w.fahrt == null:                                    # just now back at the drawbar
		w._figur_step(dt)
		w._deichsel_step(dt)
		w._puffer_step()
		w._antrieb_step(dt)
		return
	if deichsel_an:
		w.geh_v = 0.0
		w.geh_wz = 0.0
		w._figur_step(dt)
		w._deichsel_step(dt)
	else:
		w.zug_roh = 0.0
		w.zug = 0.0
		w.stuetzlast = 0.0
		w.querkraft = 0.0
	_federung()
	w._puffer_step()
	rad.schritt(dt)
	buegel.schritt(dt)
	_lehnen(dt)
	_lenkung(dt)
	var alt := v_soll
	_antrieb(dt)
	_a = lerpf(_a, (v_soll - alt) / dt if w.angekuppelt and not umbau() else 0.0, clampf(dt / 0.15, 0.0, 1.0))
	if float(werte["sitz"]) > 0.0:
		var xf: Transform3D = w._xf()                         # head wind on the rider (nothing sideways, nothing upwards)
		var vx: float = w._v().dot(xf.basis.x)
		w._kraft(-xf.basis.x * (LUFT * vx * absf(vx)), xf.basis * Vector3(SITZ.x, w.h_lokal(SITZ.y + 0.25), 0))
		_fig_am_sitz()


func _federung() -> void:
	"""Drehstab: F = STAB · (Einfederung hier − Einfederung drüben), als Federrate je Rad eingesetzt"""
	var an: bool = rad.traegt()
	var c := [float(w.raeder[0]["comp"]), float(w.raeder[1]["comp"])]
	for i in 2:
		var k := float(w.p["feder_rad"][i]) * 1000.0
		if an and float(c[i]) > 0.002:
			k = maxf(0.0, k + STAB * (1.0 - float(c[1 - i]) / float(c[i])))
		w.bp["feder_rad"][i] = k / 1000.0
		w.bp["daempfer_rad"][i] = maxf(float(w.p["daempfer_rad"][i]), DAEMPFER) if an else float(w.p["daempfer_rad"][i])


func radstand() -> float:
	return KLAPPRAD.X_VORN - float(w._rad_x()[0])


func a_kipp(links: bool, verz := 0.0) -> float:
	"""m/s² Seitenbeschleunigung in einer Links- / Rechtskurve, bei der er an der Kippgrenze ist (jetzige Quer- und Längsneigung)"""
	var h: float = w.com_lokal.y + w.h_mitte
	var gl: float = w._g()
	var vor: float = w.com_lokal.x - float(w._rad_x()[0]) + h * (verz / gl - w._xf().basis.x.y)
	var b := float(w.bp["spur"]) * 0.5 * clampf((radstand() - vor) / radstand(), 0.05, 1.0)
	b += -w.com_lokal.z if links else w.com_lokal.z
	return gl * (b / h * cos(_hang) - (sin(_hang) if links else -sin(_hang)))


func a_zul(links: bool) -> float:
	"""so viel Seitenbeschleunigung lässt die Kurvenbremse zu"""
	var h: float = w.com_lokal.y + w.h_mitte
	var frei: float = RESERVE * w._g() * float(w.bp["spur"]) * 0.5 * (1.0 - (w.com_lokal.x - float(w._rad_x()[0])) / radstand()) / h
	return maxf(0.15, a_kipp(links, _verz) - frei)


func hoechst() -> float:
	"""m/s, eingestellt"""
	return minf(float(w.tempo_grenze) if ziel == "mitfahren" else float(buegel.grenze()), float(w.tempo_deckel) / sqrt(float(w.g))) / 3.6


func lenk_max() -> float:
	return deg_to_rad(float(w.bp["lenkwinkel"]) if ziel == "mitfahren" else minf(float(w.bp["lenkwinkel"]), BUEGEL.LENK_MAX))


func _lenkung(dt: float) -> void:
	var fest: bool = w.angekuppelt and not umbau()
	lenk_wunsch = move_toward(lenk_wunsch, clampf(lenken, -1.0, 1.0) * lenk_max() if fest else 0.0, deg_to_rad(LENK_HAND) * dt)
	_hang = lerpf(_hang, asin(clampf(-w._xf().basis.z.y, -1.0, 1.0)), clampf(dt / 0.25, 0.0, 1.0))
	v_kurve = INF
	if not kurvenbremse:
		rad.phi_t = lenk_wunsch
		return
	var v := maxf(absf(w.tempo), 0.3)
	var L := radstand()
	var al := a_zul(true)
	var ar := a_zul(false)
	if absf(lenk_wunsch) > 0.002:
		v_kurve = sqrt((al if lenk_wunsch > 0.0 else ar) * L / tan(absf(lenk_wunsch)))
	var gibt := clampf(lenk_wunsch, -atan(L * ar / (v * v)), atan(L * al / (v * v)))
	rad.phi_t = move_toward(rad.phi_t, gibt, minf(deg_to_rad(LENK_HAND), L * QUER_RUCK / (v * v)) * dt)


func _antrieb(dt: float) -> void:
	"""Tempo-Regler -> Moment der Nabenmotoren und der Scheiben"""
	if not w.angekuppelt or w.feststell or umbau():
		w._antrieb_step(dt)                                  # let go / parking brake: exactly as with the drawbar
		_vorne_mit()
		zu_steil = false
		hang.null_stellen()
		if umbau() and w.angekuppelt and not w.feststell:
			_halten()
		v_soll = w.tempo
		_i = 0.0
		_verz = 0.0
		return
	var rr: float = w.r()
	var om := 0.0
	var fs: float = rad.fn
	for q in w.raeder:
		om += float(q["w"]) * 0.5
		fs += float(q["fs"])
	var v := om * rr
	w._gew = lerpf(w._gew, maxf(50.0, fs), clampf(dt / 0.5, 0.0, 1.0))
	# what he wants, and what the wagon allows
	var rueck := RUECKWAERTS if ziel == "mitfahren" else BUEGEL.RUECKWAERTS
	var vt := gas * hoechst() if gas >= 0.0 else gas * rueck / 3.6
	if v * vt < 0.0 and absf(v) > 0.15:
		vt = 0.0                                               # first stop, then the other way
	var ab := ROLLEN
	if bremse > 0.02 and v > 0.1:
		vt = 0.0
		ab = lerpf(ROLLEN, BREMSEN, bremse)
	if kurvenbremse:
		var schraeg := clampf(minf(a_kipp(true), a_kipp(false)), 0.0, 2.0) * 0.5        # across a steep slope: slower
		var vk := minf(v_kurve, maxf(0.8, hoechst() * schraeg) if schraeg < 1.0 else INF)
		if absf(vt) > vk:
			vt = signf(vt) * vk
		if absf(v) > vk + 0.05:
			ab = maxf(ab, KURVE_BREMSEN)
	var a_an := a_anfahren()
	var geht := a_anfahren((LEHNEN[1] - lehnt) * M_RUMPF / w.total_mass if ziel == "mitfahren" else 0.0)     # … once he has leaned forward
	zu_steil = vt > 0.0 and (geht < -0.05 or zu_steil and geht < 0.03)
	hang.schritt(vt if hangschutz else 0.0)
	if hang.v_max < INF:
		vt = signf(vt) * minf(absf(vt), hang.v_max)
		if absf(v) > hang.v_max + 0.05:
			ab = maxf(ab, HANG_BREMSEN)
	if hangschutz and v > 0.0 and absf(_hang) > QUER_AB:
		ab = minf(ab, _quer_bremsen())
	if zu_steil:                                           # going on would lift the front wheel: he stops
		vt = 0.0
	a_an = maxf(a_an, 0.08)
	steht = vt == 0.0 and absf(v) < 0.08 and absf(v_soll) < 0.08
	if steht:
		_halten()
		v_soll = 0.0
		_i = 0.0
		_verz = 0.0
		return
	var a_soll := (a_an if vt > 0.0 else 0.6) if absf(vt) > absf(v_soll) and vt * v_soll >= 0.0 else ab
	if vt == 0.0 and v < 0.0 or v < 0.0 and absf(vt) < absf(v_soll):
		a_soll = minf(a_soll, maxf(0.25, a_an))        # braking backwards lifts the front wheel too
	var alt := v_soll
	v_soll = move_toward(v_soll, vt, a_soll * dt)
	v_soll = clampf(v_soll, v - 0.6, v + 0.6)
	_verz = lerpf(_verz, maxf(0.0, (absf(alt) - absf(v_soll)) / dt), clampf(dt / 0.1, 0.0, 1.0))
	var fehl := v_soll - v
	_i = clampf(_i + KI * fehl * dt, -400.0, 400.0)
	var hang: float = w._gew * w._xf().basis.x.y
	var kraft: float = hang + w._gew / w._g() * clampf((v_soll - alt) / dt, -BREMSEN, BREMSEN) + KP * fehl + _i
	_leer = _leer + dt if not rad.kontakt else 0.0
	if _leer > 0.05 and kraft > 0.0 and gas > 0.0:         # the front wheel is off the ground: pushing on would lift it further
		kraft = 0.0
		_i = minf(_i, 0.0)
	kraft -= _vorne_bremsen(kraft, v)
	var T: float = kraft * rr * 0.5
	var voll := true
	w.motorkraft = 0.0
	for q in w.raeder:
		var bremst: bool = T * float(q["w"]) < 0.0
		var lim: float = w._t_motor(q)
		if bremst:
			lim *= clampf(100.0 - w.soc, 0.0, 1.0)
		elif w.soc <= 0.0:
			lim = 0.0
		var Tq := T
		if bremst and vorne_bremse:                          # ABS on the rear wheels
			q["abs_f"] = rad.abs_neu(float(q.get("abs_f", 1.0)), absf(float(q["w"]) * rr - w.tempo), dt)
			var mu := float((w.BODEN.get(str(q["boden"]), w.BODEN["labor"]) as Dictionary)["mu"]) * float(w.bp["haftung"])
			var hoechstens: float = rad.BREMS_HAFT * float(q["abs_f"]) * mu * maxf(float(q["fn"]), 20.0) * rr
			Tq = clampf(T, -hoechstens, hoechstens)
		var tm := clampf(Tq, -lim, lim)
		voll = voll and absf(T) > lim and not bremst
		var fa := float(q.get("asr_f", 1.0))
		if bremst and vorne_bremse:
			fa = 1.0
		elif float(w.bp["asr"]) >= 0.5 and bool(q["kontakt"]) and absf(float(q["schlupf"])) > 0.2 and absf(v) > 0.3:
			fa = maxf(0.05, fa * 0.9)
		else:
			fa = minf(1.0, fa + dt * 1.5)
		q["asr_f"] = fa
		q["tc"] = tm * fa
		q["scheibe_v"] = 0.0
		q["scheibe"] = minf(float(w.bp["bremse"]), (absf(Tq) - absf(tm)) * fa) if bremst else 0.0
		w.motorkraft += tm * fa / rr
	if voll:                                               # the motors are at their limit: the integral must not run away
		_i -= KI * fehl * dt


func _quer_bremsen() -> float:
	"""m/s²: Bremsen bringt Gewicht aufs Klapprad, dort hat er seitlich keinen Halt. Quer am Hang bremst er darum nur so stark, dass Reserve bleibt"""
	var h: float = w.com_lokal.y + w.h_mitte
	var L := radstand()
	var braucht := h * (tan(absf(_hang)) + 0.05) - absf(w.com_lokal.z)
	var vor: float = w.com_lokal.x - float(w._rad_x()[0]) - h * w._xf().basis.x.y
	return maxf(QUER_BREMSEN, (L - vor - braucht * 2.0 * L / float(w.bp["spur"])) * w._g() / h)


func _vorne_bremsen(kraft: float, v: float) -> float:
	"""N (mit Vorzeichen): so viel der verlangten Bremskraft übernimmt das Klapprad"""
	rad.bremse = 0.0
	rad.bremse_v = 0.0
	if not vorne_bremse or kraft * v >= 0.0 or absf(v) < 0.02:
		return 0.0
	var hinten := 0.0
	var kann := 0.0
	for q in w.raeder:
		hinten += float(q["fn"])
		kann += minf(absf(kraft) * 0.5, HINTEN * float(q["fn"]))
	var kippt := clampf((hinten / maxf(w._gew, 1.0) - HINTEN_REST) / 0.08, 0.0, 1.0)
	var f := minf((absf(kraft) - kann), rad.BREMSE / rad.R) * kippt
	rad.bremse = f * rad.R
	return signf(kraft) * float(rad.bremskraft) if f > 0.0 else 0.0


func _vorne_mit() -> void:
	"""losgelassen oder Feststellbremse: das Klapprad bremst wie die Scheiben hinten"""
	var q: Dictionary = w.raeder[0]
	rad.bremse = rad.BREMSE if vorne_bremse and float(q["scheibe"]) > 0.0 else 0.0
	rad.bremse_v = absf(float(q["scheibe_v"])) * w.r()


func _halten() -> void:
	w.motorkraft = 0.0
	rad.bremse = rad.BREMSE if vorne_bremse else 0.0
	rad.bremse_v = 0.0
	for q in w.raeder:
		q["tc"] = 0.0
		q["scheibe"] = float(w.bp["bremse"])
		q["scheibe_v"] = 0.0


# ---- was Licht und Anzeige wissen wollen ----------------------------------------------------------------------------------------
func blinker() -> int:
	return 0 if absf(lenk_wunsch) < BLINK_AB or umbau() else (-1 if lenk_wunsch > 0.0 else 1)


func bremst() -> bool:
	"""er wird langsamer, weil Fahrer oder Wagen bremsen, oder er wird festgehalten (Feststellbremse, losgelassen)"""
	if w.feststell or not w.angekuppelt:
		return true
	return not steht and (_verz > 0.3 or bremse > 0.02 and absf(w.tempo) > 0.1)


func info() -> Dictionary:
	return {"modus": ziel, "umbau": umbau(), "fortschritt": snappedf(fortschritt(), 0.01), "tempo_kmh": snappedf(w.tempo * 3.6, 0.1),
			"grenze_kmh": snappedf(hoechst() * 3.6, 0.1), "kurve_kmh": snappedf(minf(v_kurve, 99.0) * 3.6, 0.1) if v_kurve < 27.0 else -1.0,
			"kurve_bremst": kurvenbremse and v_kurve < absf(w.tempo) - 0.05, "lenkung": snappedf(rad_to_deg(rad.phi), 0.1),
			"lenk_wunsch": snappedf(rad_to_deg(lenk_wunsch), 0.1), "rad_last": snappedf(rad.fn, 0.1), "fahrer_kg": snappedf(fahrer_kg(), 0.1),
			"haelt": w.angekuppelt, "gestuerzt": gestuerzt, "zu_steil": zu_steil or hang.halt == "hinauf", "hang_halt": hang.halt,
			"hang_langsam": hang.langsam and absf(float(hang.v_max)) < absf(w.tempo) + 0.4, "gangart": buegel.gangart, "buegel_n": snappedf(buegel.zug, 0.1),
			"lehnt": snappedf(lehnt, 0.01), "kipp_a": snappedf(minf(a_kipp(true), a_kipp(false)), 0.01)}


func kraft_linien() -> Array:
	"""Zugbügel: die Kraft am Griff (blau = der Wagen zieht die Figur, orange = sie stösst ihn), 100 N = 25 cm"""
	if ziel != "buegel" or umbau():
		return []
	var k: Vector3 = w._xf() * buegel.griff_lokal()
	var out := []
	for o in [-0.008, 0.0, 0.008]:
		var v := Vector3(0, o, o)
		out.append([k + v, k + v + w._xf().basis.x * (float(buegel.zug) * 0.0025), Color("#3b8cff") if buegel.zug >= 0.0 else Color("#f59a4a")])
	return out


# ---- Bild -----------------------------------------------------------------------------------------------------------------------
func bild_bauen() -> void:
	"""nach dem Aufbau des Wagens (seine Knoten sind neu)"""
	bild_weg()                                             # (after another mode the old parts are still there)
	var bei: Node3D = w._bild_n
	rad.bild_bauen(bei)
	var alu: Material = w._mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	var dunkel: Material = w._mat(Color(0.12, 0.13, 0.13))
	_teile = {}
	for k in ["fuss", "saeule", "stange", "lenker"]:
		_teile[k] = w._zyl(bei, 0.0125 if k != "saeule" else 0.017, 1.0, Transform3D(), alu)
	for k in ["schub-1", "schub1", "schub0"]:
		_teile[k] = w._zyl(bei, 0.006, 1.0, Transform3D(), w._mat(Color(0.9, 0.55, 0.1)))
	for k in ["griff-1", "griff1", "raste-1", "raste1"]:
		_teile[k] = w._zyl(bei, 0.018 if k.begins_with("griff") else 0.02, 0.12, Transform3D(), dunkel)
	_teile["kissen"] = w._kasten(bei, Vector3(0.34, 0.036, 0.34), Vector3(SITZ.x - 0.01, w.h_lokal(0.642), 0), dunkel)
	_teile["querhebel"] = w._kasten(bei, Vector3(0.02, 0.012, 0.22), Vector3.ZERO, dunkel)
	_teile["bock"] = w._kasten(bei, Vector3(0.05, 0.05, 0.06), Vector3(0.515, w.h_lokal(0.40), 0), alu)
	buegel.bild_bauen(bei)
	bild()


func bild_weg() -> void:
	rad.weg()
	for t in _teile.values():
		if is_instance_valid(t):
			(t as Node).queue_free()
	_teile = {}
	buegel.bild_weg()


func _fuss(s: int) -> Vector3:
	return Vector3(FUSS.x, w.h_lokal(FUSS.y), 0) + Basis(Vector3.UP, rad.phi * HEBEL) * Vector3(0, 0, s * FUSS_Z)


func _griff(s: int) -> Vector3:
	return Vector3(GRIFF.x, w.h_lokal(GRIFF.y), 0) + Basis(Vector3.UP, rad.phi * HEBEL) * Vector3(0, 0, s * GRIFF_Z)


func bild() -> void:
	if _teile.is_empty():
		return
	rad.bild()
	w._deichsel_stellen(float(werte["deichsel"]))
	var f := float(werte["lenker"])
	for k in _teile:
		(_teile[k] as Node3D).visible = f > 0.01
	if f > 0.01:
		(_teile["kissen"] as Node3D).scale = Vector3(f, 1, f)
		var q := Basis(Vector3.UP, rad.phi * HEBEL)
		var quer := Basis(Vector3.RIGHT, PI * 0.5)
		var m0 := Vector3(FUSS.x, w.h_lokal(FUSS.y), 0)
		rad.stab(_teile["fuss"], m0 - q.z * (FUSS_Z * f), m0 + q.z * (FUSS_Z * f))
		for s in [-1, 1]:
			(_teile["raste%d" % s] as Node3D).transform = Transform3D(q * quer, m0 + q.z * (s * FUSS_Z * f))
		var kn := Vector3(0.53, w.h_lokal(lerpf(0.40, 0.67, clampf(f * 2.0, 0.0, 1.0))), 0)
		var go := kn.lerp(Vector3(GRIFF.x, w.h_lokal(GRIFF.y), 0), clampf(f * 2.0 - 1.0, 0.0, 1.0))
		rad.stab(_teile["saeule"], Vector3(0.53, w.h_lokal(0.39), 0), kn)
		rad.stab(_teile["stange"], kn, go)
		rad.stab(_teile["lenker"], go - q.z * (GRIFF_Z * f), go + q.z * (GRIFF_Z * f))
		for s in [-1, 1]:
			(_teile["griff%d" % s] as Node3D).transform = Transform3D(q * quer, go + q.z * (s * GRIFF_Z * f))
		# foot bar - rods - lever on the fork of the wheel; the handlebar column hangs on the same lever
		var kopf := Vector3(KLAPPRAD.X_VORN, w.h_lokal(KLAPPRAD.JOCH_H - 0.026), 0)
		var hr := Basis(Vector3.UP, rad.phi)
		(_teile["querhebel"] as Node3D).transform = Transform3D(hr, kopf)
		for s in [-1, 1]:
			rad.stab(_teile["schub%d" % s], m0 + q.z * (s * 0.10 * f), kopf + hr.z * (s * 0.10))
		rad.stab(_teile["schub0"], Vector3(0.53, w.h_lokal(0.39), 0), kopf + hr.z * 0.03)
	buegel.bild()


func figur_bild() -> bool:
	"""die Figur dieses Modus stellen; -> false: sie steht oder geht wie beim Ziehen (roboter_fahrzeug_wagen.gd _figur_bild)"""
	var fig = w.figur
	var t := float(werte["sitz"])
	var bei: Node = w._bild_n if t > 0.0 else w
	if fig.get_parent() != bei:                              # sitting: she hangs on the wagon itself, nothing can lag behind
		fig.get_parent().remove_child(fig)
		bei.add_child(fig)
	fig.kupplung_zeigen(deichsel_an)
	if t <= 0.0:
		fig.skates_zeigen(ziel == "buegel" and buegel.gangart == "skates" and not umbau())
		return buegel.figur_bild()
	fig.skates_zeigen(false)
	var a := smoothstep(0.0, 1.0, t)
	var wo := Vector3(SITZ.x, w.h_lokal(0.0) + (SITZ.y - fig.HUEFTE) * a + 0.10 * sin(PI * a), _seite * NEBEN * (1.0 - a))
	fig.transform = Transform3D(Basis(), wo)
	var haelt: bool = w.angekuppelt
	fig.sitzen(a, asin(clampf(lehnt / 0.34, -0.6, 0.8)), asin(clampf(lehnt_z / 0.34, -0.5, 0.5)), _seite,
			wo - Vector3(SITZ.x, w.h_lokal(0.0), _seite * NEBEN), [_fuss(-1) - wo, _fuss(1) - wo], [_griff(-1) - wo, _griff(1) - wo], haelt or umbau())
	return true
