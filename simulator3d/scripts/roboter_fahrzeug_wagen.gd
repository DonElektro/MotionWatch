extends "res://scripts/roboter_fahrzeug_modell.gd"
## Roboter-Labor: der «Wanderwagen» (Besitzer 22.12.2026, Schritt 1 von 2): motorisierter Gepäckwagen mit 2 Rädern (Ø 50 cm,
## Ballonreifen, Nabenmotoren, Scheibenbremsen), den eine gehende Figur an einer 1.5 m langen Deichsel zieht. Er hilft bergauf nach
## Hilfe-Stufe, bremst bergab mit den Motoren und lädt dabei den Akku.
##
## Physik: EIN RigidBody3D (Wanne, Deckel, Akku, Gepäck, Deichsel, Räder) + die gerechneten Räder des Quads (Federung, Haft-Anker;
## roboter_fahrzeug_modell.gd step()), statt eines Tempo-Reglers mit vorgegebenem Moment (ARTEN «moment_regler»).
##   · Deichsel: starr am Wagen (sonst kippte ein Wagen mit einer Achse um), an der Figur ein Kugelgelenk. Zwischen Kugel und Figur
##     eine Feder mit Dämpfer in drei Richtungen (Gurt, Polster, Körper geben nach). Diese Kraft ist die GEMESSENE Deichselkraft:
##     längs (+ = die Figur zieht), senkrecht zum Wagen (+ = die Figur trägt = Stützlast), quer.
##   · Figur: geht mit dem eingestellten Tempo auf dem Gelände, zieht oder hält höchstens ZUG_MAX (dann bleibt sie stehen).
##   · Regler (_antrieb_step): kennt weder Masse noch Boden. Nötige Kraft = gemessener Zug + eigene Radkraft (gefiltert), der
##     schnelle Teil aus Neigung × gewogenem Gewicht (Federn + Stützlast). Bergauf übernimmt er den Anteil der Hilfe-Stufe, bergab
##     immer BREMS_ANTEIL. Was die Motoren nicht bremsen können (voller Akku, Momentgrenze), übernehmen die Scheibenbremsen.
##   · Loslassen / Sturz (auch wenn der Wagen umkippt): Motoren aus, die Scheiben bremsen mit SANFT m/s² bis zum Halt und halten.
##   · Energie: Radleistung + Wärme in der Wicklung (VERLUST) + Leerlauf je Motor, durch die Wirkungsgrade von Regler und Akku,
##     dazu die Elektronik. Zähler und Hochrechnung auf 1000 Höhenmeter.
## Vereinfacht: die Figur ist eine geführte Bewegung (kein eigener Körper, der umfallen kann), ihre Hüfte wippt nicht; Gepäck fest verzurrt; Akku ohne Kälte und Alterung.
## Schritt 2, Modi (set_modus): «ziehen» (alles hier, ab Werk), «mitfahren» und «buegel» (Zugbügel). Die beiden rechnen
## roboter_fahrzeug_wagen_fahren.gd, _klapprad.gd und _buegel.gd; hier stehen nur Weichen «fahrt != null». Beim Ziehen ist fahrt = null.
## Gewählt und gespeichert wird in p (WAHL_W): set_param(), im Labor lab.set_shape(); einrichten() stellt es nach dem Laden wieder her.
## Schnittstelle: modus, set_modus(), modi(), modus_info(), tempo_grenze, set_gangart(), set_buegel_tempo(), blinker, bremst, rueckwaerts.
## Koordinaten: X nach vorne (zur Figur), Ursprung = Mitte des Kastens (1.00 × 0.42 × 0.60 m, Unterkante 20 cm über Boden).

const WANDERER = preload("res://scripts/roboter_fahrzeug_wanderer.gd")

const ROBI_ZIEHER = preload("res://scripts/roboter_robi_zieher.gd")   # Robi an der Deichsel (Nr. robi-6)

const FAHREN = preload("res://scripts/roboter_fahrzeug_wagen_fahren.gd")
const AUFBAU = preload("res://scripts/roboter_fahrzeug_wagen_aufbau.gd")   # Zelt, Licht, Mast

const MODI := [["ziehen", "An der Deichsel ziehen"], ["mitfahren", "Mitfahren"], ["buegel", "Vom Wagen ziehen lassen"]]
const TEMPO_GRENZE := [3.0, 25.0]       # km/h (Mitfahren)
const TEMPO_WERK := 15.0

const LAENGE := 1.00                   # m (Skizze)
const BREITE := 0.60
const FREI := 0.20                     # Bodenfreiheit
const DECKEL_H := 0.62                 # Oberkante des Deckels über Boden
const REIFEN_B := 0.10
const WANNE := Vector3(0.96, 0.26, 0.30)
const DEICHSEL_L := 1.50
const DEICHSEL_H := 0.58               # Ansatz an der Front über Boden
const KUPPLUNGEN := [["Hüftgurt", 1.00, 0.16], ["Rucksack", 1.15, 0.38]]   # [Name, Höhe der Kugel über dem Boden, hinter der Figur] m
const PUFFER := 0.06                   # m: Gummi-Kufe unter dem Bug (losgelassen setzt der Wagen dort auf), Einfederung
const PUFFER_K := 12000.0              # N/m je Seite
const PUFFER_C := 700.0                # N·s/m je Seite
const PUFFER_MU := 0.3
const M_DEICHSEL := 3.0                # kg
const M_KLAPPRAD := 2.0
const M_ELEKTRONIK := 2.67              # kg (ohne Zellen)
const WH_JE_KG := 150.0                # Akku-Pack
const WANNE_KG := 35.0                 # so viel Gepäck passt in die Wanne, der Rest liegt auf dem Deckel
const STUFEN := [["h0", "Hilfe aus"], ["h1", "Hilfe 30 %"], ["h2", "Hilfe 60 %"], ["h3", "Hilfe 80 %"], ["h4", "Hilfe 95 %"]]
const STUFEN_ANTEIL := [0.0, 0.30, 0.60, 0.80, 0.95]
const STUFE_WERK := "h3"
const BREMS_ANTEIL := 0.90             # bergab: so viel hält der Wagen selbst (immer, auch bei «Hilfe aus»)
const TAU_KRAFT := 0.15                # s: Filter der Kraftmessung
const SANFT := 1.0                     # m/s²: Loslassen - so sanft wird gebremst
const ZUG_MAX := 300.0                 # N: mehr zieht / hält die Figur nicht
const GEH_BESCHL := 0.8                # m/s²
const DREH_GEHEN := 0.8                # rad/s
const ABGRUND := [0.5, 1.0, 1.5]        # m voraus: so weit schaut die Figur draussen im Bergtal auf den Boden …
const ABGRUND_STEIL := 1.2             # … fällt er steiler als das (m je m, rund 50°), bleibt sie stehen
const KNICK_MAX := 1.31                # rad (75°): weiter dreht sich die Figur nicht gegen die Deichsel
const K_LAENGS := 3000.0               # N/m: Gurt und Körper geben nach …
const K_QUER := 3000.0
const K_HOCH := 6000.0
const C_LAENGS := 600.0                # N·s/m
const C_QUER := 300.0
const C_HOCH := 300.0
const U_WAGEN := 36.0                  # V
const EFF_REGLER := 0.95
const EFF_AKKU := 0.97
const P_ELEKTRONIK := 6.0              # W, immer an
const LEERLAUF_NM := 0.25              # N·m je Motor (Eisen, Lager, Getriebe): als Verlust gerechnet
const PROGNOSE_STEIGUNG := 0.20
const PROGNOSE_BODEN := "gras"

const START_W := {
	"rad_d": 0.50, "spur": 0.50, "radstand": 1.0, "federweg": 0.08, "achse": 0.35, "last": 70.0, "kupplung": 0.0, "zieher": 0.0,
	"masse": 12.0, "masse_rad": 6.0, "sp_hoehe": 0.0, "sp_vor": 0.0,
	"feder": 17.0, "daempfer": 600.0, "moment": 45.0, "leistung": 250.0, "bremse": 80.0, "tempo_max": 1.1,
	"lenkwinkel": 35.0, "haftung": 1.0, "allrad": 1.0, "asr": 1.0, "akku_wh": 500.0, "akku_stand": 80.0,
	# step 2, only choices (WAHL_W): mode, km/h, gait at the pull bar, light and mast; the lab saves them with the rest
	"modus": 0.0, "v_fahrt": TEMPO_WERK, "gangart": 0.0, "v_gehen": 6.0, "v_joggen": 12.0, "v_skates": 20.0,
	"licht": 0.0, "camping": 0.0, "mast": 0.0, "mastbild": 1.0,
}
const GRENZEN_W := {
	"rad_d": [0.40, 0.56], "spur": [0.40, 0.80], "radstand": [1.0, 1.0], "federweg": [0.03, 0.12], "achse": [0.25, 0.55], "last": [0.0, 70.0],
	"kupplung": [0.0, 1.0], "zieher": [0.0, 1.0], "masse": [6.0, 25.0], "masse_rad": [2.0, 9.0], "sp_hoehe": [-0.15, 0.5], "sp_vor": [-0.4, 0.4],
	"feder": [4.0, 30.0], "daempfer": [50.0, 1200.0], "moment": [5.0, 90.0], "leistung": [50.0, 750.0], "bremse": [10.0, 150.0],
	"tempo_max": [0.3, 1.8], "lenkwinkel": [10.0, 45.0], "haftung": [0.3, 1.5], "allrad": [0.0, 1.0], "asr": [0.0, 1.0],
	"akku_wh": [200.0, 1000.0], "akku_stand": [0.0, 100.0],
	"modus": [0.0, 2.0], "v_fahrt": TEMPO_GRENZE, "gangart": [0.0, 2.0], "v_gehen": [2.0, 7.0], "v_joggen": [5.0, 15.0], "v_skates": [5.0, 20.0],
	"licht": [0.0, 2.0], "camping": [0.0, 1.0], "mast": [0.0, 2.0], "mastbild": [0.0, 1.0],
}
const WAHL_W := ["modus", "v_fahrt", "gangart", "v_gehen", "v_joggen", "v_skates", "licht", "camping", "mast", "mastbild"]
const LIVE_W := ["feder", "daempfer", "moment", "leistung", "bremse", "tempo_max", "haftung", "asr", "akku_stand"]
const LADUNG_W := [["last", "Gepäck", "kg", 1.0], ["achse", "Lage der Achse (vom Heck)", "m", 0.01]]
const FORM_W := [["masse", "Masse von Wanne, Deckel und Rahmen", "kg", 0.5], ["masse_rad", "Masse je Rad (mit Nabenmotor)", "kg", 0.1]]
const ANTRIEB_W := [["moment", "Drehmoment je Motor", "N·m", 1.0], ["leistung", "Leistung je Motor", "W", 10.0],
	["bremse", "Scheibenbremse je Rad", "N·m", 1.0], ["akku_wh", "Akku", "Wh", 10.0], ["akku_stand", "Ladestand jetzt", "%", 1.0]]
const TAB_W := {"start": START_W, "achsen": ["a"], "x": [0.0], "wippen": false, "anschlaege": true, "einzeln": false, "breite_ab": 0.0,
		"laenge": 1.0, "mast": 0.0, "moment_regler": true}

var fahrt = null                       # roboter_fahrzeug_wagen_fahren.gd, solange er nicht gezogen wird (auch während des Umbaus)
var modus: String:                     # ziehen | mitfahren | buegel (während des Umbaus schon der neue)
	get:
		return "ziehen" if fahrt == null else str(fahrt.ziel)
var tempo_grenze: float:               # km/h, Mitfahren
	get:
		return float(p.get("v_fahrt", TEMPO_WERK))
	set(v):
		p["v_fahrt"] = clampf(v, TEMPO_GRENZE[0], TEMPO_GRENZE[1])
var tempo_deckel := INF                # km/h, mehr geht hier nicht (das Bergtal, hoehle_roboter.gd), beim Mitfahren und am Zugbügel
var abgrund := false                   # draussen im Bergtal: vor ihr (rückwärts: hinter dem Wagen) geht es steil hinunter, sie bleibt stehen
var blinker: int:                      # −1 links, 0 aus, +1 rechts (aus der Lenkung; beim Ziehen immer 0)
	get:
		return 0 if fahrt == null else int(fahrt.blinker())
var bremst: bool:                      # Bremslicht
	get:
		if fahrt != null:
			return fahrt.bremst()
		return feststell or not angekuppelt or motorkraft * tempo < -3.0 or scheibenkraft * tempo < -3.0
var rueckwaerts: bool:
	get:
		return tempo < -0.08
var figur: Node3D = null               # roboter_fahrzeug_wanderer.gd
var zieher = null                      # roboter_robi_zieher.gd: Robi geht an der Deichsel statt der Figur (dann ist figur null)
var robi_erlaubt := false              # das Labor (sein Bedienfeld) erlaubt es; in der Höhle und im Bergtal zieht immer die Figur
var fig_pos := Vector3.ZERO            # Füsse (Welt)
var fig_yaw := 0.0                     # Blick (um Y; 0 = +X)
var fig_v := 0.0                       # m/s
var fig_wz := 0.0
var geh_v := 0.0                       # Befehl (roboter_fahrzeug_wagen_bewegung.gd): m/s
var geh_wz := 0.0                      # rad/s, + = links
var huefte_h := 1.0                    # Höhe der Kugel an der Figur jetzt (beim Ankuppeln hebt sie die Deichsel an)
var angekuppelt := true
var feststell := false
var deckel_offen := false
var linien_an := true                  # Anzeigen: Kräfte an der Deichsel
var zug := 0.0                         # N, gemessen (geglättet für die Anzeige): + Zug, − Druck
var stuetzlast := 0.0                  # N, + = die Figur trägt
var querkraft := 0.0
var zug_roh := 0.0
var motorkraft := 0.0                  # N am Boden, + vorwärts (beide Motoren)
var scheibenkraft := 0.0               # N am Boden (beide Scheiben)
var soc := 80.0                        # %
var p_akku := 0.0                      # W, + entlädt, − lädt
var e_raus := 0.0                      # Wh aus dem Akku seit dem letzten Nullen
var e_rein := 0.0                      # Wh in den Akku
var hm_hoch := 0.0                     # m
var hm_runter := 0.0
var strecke := 0.0
var _gew := 0.0                        # N, gewogen (Federn + Stützlast)
var _rest := 0.0
var _v_los := 0.0
var _hueft_alt := Vector3.ZERO
var _fig_neu := 3                      # so viele Schritte lang wird der Boden unter der Figur neu gesucht (ein eben gebauter Hang ist erst im nächsten Schritt da)
var _y_ref := INF
var _deckel: Node3D = null
var _klapp_bild: Node3D = null         # das eingeklappte Rad
var _deichsel_bild: Array = []         # [aussen, innen]: gleiten beim Umbau unter die Ladefläche
var _deichsel_form: CollisionShape3D = null
var _gepaeck: Array = []               # Säcke in der Wanne
var _weg_bild := 0.0
var aufbau = AUFBAU.new(self)          # Zelt, Licht, Mast; ab Werk eingepackt und aus (setze(), info(), grund(), fahrbereit())


func setze_art(_a: String) -> void:
	art = "wagen"
	tab = TAB_W
	lenkung = STUFE_WERK
	p = _start_je_rad(START_W, 2)
	bp = p.duplicate(true)
	soc = float(p["akku_stand"])


static func start_werte(_a: String) -> Dictionary:
	return _start_je_rad(START_W, 2)


func grenzen() -> Dictionary:
	return GRENZEN_W


func live() -> Array:
	return LIVE_W + WAHL_W


func set_param(k: String, v) -> void:
	if k in WAHL_W:
		_waehlen(k, clampf(float(v), GRENZEN_W[k][0], GRENZEN_W[k][1]))
		return
	super.set_param(k, v)
	if k == "last" and modus == "mitfahren":           # he sits on the lid
		p["last"] = minf(float(p["last"]), WANNE_KG)
	if k == "akku_stand":
		soc = float(p["akku_stand"])
	elif k == "last" and float(p["last"]) > WANNE_KG:
		set_deckel(false)                              # luggage on the lid: it stays shut


func _waehlen(k: String, v: float) -> void:
	"""p[k] ändert sich nur, wenn es auch geht (die Setzer schreiben es selbst); warum nicht, sagen modus_frei() und aufbau.grund()"""
	match k:
		"modus":
			set_modus(MODI[int(roundf(v))][0])
		"gangart":
			set_gangart(gangarten()[int(roundf(v))][0])
		"licht":
			aufbau.setze(k, AUFBAU.LICHT.ARTEN[int(roundf(v))])
		"camping", "mast", "mastbild":
			aufbau.setze(k, int(roundf(v)))
		_:
			p[k] = v
			if modus == "buegel":
				fahrt.buegel.werte_holen()


func einrichten() -> void:
	"""Labor, vor dem ersten build(): Fahrart, Licht und Mast wie beim letzten Mal (p). Das Zelt ist immer eingepackt"""
	for k in ["licht", "camping", "mast", "mastbild"]:
		_waehlen(k, float(p[k]))
	if float(p["modus"]) >= 0.5:
		if float(p["zieher"]) >= 0.5:
			p["modus"] = 0.0
			return
		if roundf(float(p["modus"])) == 1.0:
			p["last"] = minf(float(p["last"]), WANNE_KG)
		_waehlen("modus", float(p["modus"]))


# ---- Modi (Schritt 2) ------------------------------------------------------------------------------------------------------
func modi() -> Array:
	"""[[Schlüssel, deutscher Name], …]"""
	return MODI


func modus_frei(name: String) -> String:
	"""warum es jetzt nicht geht, "" = es geht"""
	if not name in MODI.map(func(x): return x[0]):
		return "Diesen Modus gibt es nicht."
	if not built_ok or chassis == null or name == modus:
		return ""
	if zieher != null:
		return "Robi kann nur ziehen: zuerst die gehende Figur wählen."
	if hold:
		return "Der Wagen wird festgehalten."
	if gekippt:
		return "Der Wagen ist umgekippt: zuerst neu hinstellen."
	if fahrt != null and fahrt.umbau() or wird_angehoben():
		return "Der Wagen wird gerade umgebaut."
	if aufbau != null and not aufbau.fahrbereit():
		return aufbau.grund()
	if absf(tempo) > 0.15 or absf(fig_v) > 0.15:
		return "Nur im Stand: zuerst anhalten."
	if not angekuppelt:
		return "Zuerst wieder ankuppeln."
	if name == "mitfahren" and float(p["last"]) > WANNE_KG:
		return "Auf dem Deckel liegt Gepäck: zum Mitfahren höchstens 35 kg laden."
	return ""


func set_modus(name: String, sofort := false) -> String:
	"""Umbau beginnen (mit Dauer, siehe modus_info()); sofort = ohne Umbau, er steht nachher neu da. -> "" oder der Grund, warum nicht"""
	var grund := modus_frei(name)
	if grund != "" or name == modus:
		return grund
	if fahrt == null:
		fahrt = FAHREN.new(self)
	fahrt.umbauen(modus if fahrt.ziel != "" else "ziehen", name)
	p["modus"] = float(MODI.map(func(x): return x[0]).find(name))
	if name == "mitfahren":
		set_deckel(false)
	if built_ok:
		fahrt.bild_bauen()
		if sofort:
			place(true)
	return ""


func modus_info() -> Dictionary:
	"""für Anzeige und /control"""
	var d := {"modus": modus, "umbau": false, "fortschritt": 1.0, "tempo_kmh": snappedf(tempo * 3.6, 0.1), "haelt": angekuppelt}
	if fahrt != null:
		d = fahrt.info()
	d.merge({"tempo_grenze": tempo_grenze, "blinker": blinker, "bremst": bremst, "rueckwaerts": rueckwaerts, "gekippt": gekippt})
	for e in MODI:
		if e[0] == modus:
			d["name"] = e[1]
	return d


func gangarten() -> Array:
	"""am Zugbügel: [[Schlüssel, deutscher Name], …]"""
	return FAHREN.BUEGEL.GANGARTEN


func set_gangart(name: String) -> bool:
	"""gilt am Zugbügel (vorher gewählt: sobald er daran ist)"""
	var i := gangarten().map(func(x): return x[0]).find(name)
	if i < 0:
		return false
	p["gangart"] = float(i)
	if modus == "buegel":
		fahrt.buegel.werte_holen()
	return true


func set_buegel_tempo(kmh: float) -> void:
	"""Höchsttempo der gewählten Gangart am Zugbügel"""
	if modus == "buegel":
		set_param("v_" + str(fahrt.buegel.gangart), kmh)


func _fahrt_weg() -> void:
	"""zurück an der Deichsel: alles wie vor dem Umbau"""
	fahrt.bild_weg()
	fahrt = null
	bp["feder_rad"] = (p["feder_rad"] as Array).duplicate()
	bp["daempfer_rad"] = (p["daempfer_rad"] as Array).duplicate()
	if chassis != null:
		_massen()
	if _deichsel_form != null and is_instance_valid(_deichsel_form):
		_deichsel_form.disabled = false
	_deichsel_stellen(0.0)
	if figur != null and is_instance_valid(figur):
		if figur.get_parent() != self:
			figur.get_parent().remove_child(figur)
			add_child(figur)
		figur.kupplung_zeigen(true)
		figur.skates_zeigen(false)


func build(at: Transform3D, angles := {}) -> void:
	if fahrt != null and robi_erlaubt and float(p["zieher"]) >= 0.5:
		fahrt = null                                       # (Robi only pulls)
		p["modus"] = 0.0
	if aufbau != null:
		aufbau.vor_bau()
	super.build(at, angles)
	if aufbau != null:
		aufbau.gebaut(_bild_n)


# ---- Form ------------------------------------------------------------------------------------------------------------------
func rad_b() -> float:
	return REIFEN_B


func bodenfreiheit() -> float:
	return FREI


func rumpf_mass() -> Vector3:
	return Vector3(LAENGE, DECKEL_H - FREI, BREITE)


func pitch_len() -> float:
	return 1.6                                         # (camera of the lab: wagon and hiker)


func _rad_x() -> Array:
	return [-LAENGE * 0.5 + float(bp["achse"])]


func _mast_x() -> float:
	return 0.0


func lenkbar(_w: Dictionary) -> bool:
	return false


func lenk_servos() -> int:
	return 0


func actuator_count() -> int:
	return 2


func angetrieben(_w: Dictionary) -> bool:
	return true


func ziele_rechnen() -> void:
	pass                                               # (no speed command: _antrieb_step() gives the torque)


func h_lokal(ueber_boden: float) -> float:
	return ueber_boden - h_mitte


func kup_h() -> float:
	"""Höhe der Kupplung an der Figur (m): Hüftgurt oder Rucksack"""
	return float(KUPPLUNGEN[int(roundf(float(bp["kupplung"])))][1])


func kup_hinten() -> float:
	return float(KUPPLUNGEN[int(roundf(float(bp["kupplung"])))][2])


func kup_lokal() -> Vector3:
	"""die Kugel am Ende der Deichsel (Rumpf-Koordinaten)"""
	var dh := kup_h() - DEICHSEL_H
	return Vector3(LAENGE * 0.5 + sqrt(DEICHSEL_L * DEICHSEL_L - dh * dh), h_lokal(kup_h()), 0)


func ladung() -> Array:
	"""[kg in der Wanne, Füllhöhe, kg auf dem Deckel, Höhe der Ladung dort]"""
	var l := float(bp["last"])
	var i := minf(l, WANNE_KG)
	var o := maxf(0.0, l - WANNE_KG)
	return [i, WANNE.y * i / WANNE_KG, o, 0.34 * o / WANNE_KG]


func masse_teile() -> Array:
	"""[kg, Schwerpunkt (Rumpf-Koordinaten), Grösse für die Trägheit] je Bauteil"""
	var wy := DECKEL_H - WANNE.y
	var ax: float = _rad_x()[0]
	var kl := kup_lokal()
	var an := Vector3(LAENGE * 0.5, h_lokal(DEICHSEL_H), 0)
	var lad := ladung()
	var out := [
		[float(bp["masse"]), Vector3(0, h_lokal(0.45), 0), Vector3(LAENGE, 0.34, BREITE)],
		[M_ELEKTRONIK + float(bp["akku_wh"]) / WH_JE_KG, Vector3(-0.25, h_lokal(0.30), 0), Vector3(0.46, 0.12, 0.28)],
		[M_KLAPPRAD, Vector3(0.32, h_lokal(0.30), 0), Vector3(0.30, 0.08, 0.30)],
		[M_DEICHSEL, (kl + an) * 0.5, Vector3(DEICHSEL_L, 0.05, 0.05)],
		[float(lad[0]), Vector3(0, h_lokal(wy + float(lad[1]) * 0.5), 0), Vector3(0.9, float(lad[1]), 0.28)],
		[float(lad[2]), Vector3(0, h_lokal(DECKEL_H + float(lad[3]) * 0.5), 0), Vector3(0.8, float(lad[3]), 0.45)],
	]
	for s in [-1, 1]:
		out.append([float(bp["masse_rad"]), Vector3(ax, y_rad_ruhe(), s * float(bp["spur"]) * 0.5), Vector3(r() * 1.4, r() * 1.4, REIFEN_B)])
	if fahrt != null:
		fahrt.massen(out)
	if aufbau != null:
		out.append_array(aufbau.masse_teile())
	return out


func _massen() -> void:
	var M := 0.0
	var s := Vector3.ZERO
	var teile := masse_teile()
	for t in teile:
		M += float(t[0])
		s += (t[1] as Vector3) * float(t[0])
	var c := s / M + Vector3(float(bp["sp_vor"]), float(bp["sp_hoehe"]), 0)
	var I := Vector3.ZERO
	for t in teile:
		var m := float(t[0])
		var g: Vector3 = t[2]
		var d: Vector3 = (t[1] as Vector3) - c
		I += Vector3(g.y * g.y + g.z * g.z, g.x * g.x + g.z * g.z, g.x * g.x + g.y * g.y) * (m / 12.0)
		I += Vector3(d.y * d.y + d.z * d.z, d.x * d.x + d.z * d.z, d.x * d.x + d.y * d.y) * m
	com_lokal = c
	_massen_setzen(M, c, I)
	total_mass = M
	# at the contact far below the centre of mass the wagon gives way by rolling: less inertia there than its mass
	# (with the full mass the tyre damper was too strong for the step size - the standing wagon swayed and crept)
	var h := c.y + h_mitte
	haft_masse = 1.0 / (1.0 + M * h * h / I.x)


func _kollision(rb: RigidBody3D, _rm: Vector3) -> CollisionShape3D:
	var main_cs: CollisionShape3D = null
	# [x from, x to, bottom, top (above the ground), width]: tub · lid · battery behind · folded wheel in front (between the two
	# there is the recess: the wagon gets over an edge) · luggage on the lid
	var teile := [[-0.5, 0.5, 0.34, 0.585, WANNE.z], [-0.5, 0.5, 0.585, DECKEL_H, BREITE], [-0.5, 0.05, FREI, 0.34, WANNE.z], [0.17, 0.49, FREI + PUFFER, 0.34, WANNE.z]]
	var lad := ladung()
	if float(lad[3]) > 0.02:
		teile.append([-0.39, 0.39, DECKEL_H, DECKEL_H + float(lad[3]), 0.44])
	for t in teile:
		var gr := Vector3(float(t[1]) - float(t[0]), float(t[3]) - float(t[2]), float(t[4]))
		var e := [gr, Vector3((float(t[0]) + float(t[1])) * 0.5, h_lokal((float(t[2]) + float(t[3])) * 0.5), 0)]
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = e[0]
		cs.shape = b
		cs.position = e[1]
		rb.add_child(cs)
		if main_cs == null:
			main_cs = cs
	# the drawbar hits the ground too (let go: the front goes down, the 1.5 m bar keeps the wagon from turning over)
	var a := Vector3(LAENGE * 0.5 + 0.05, h_lokal(DEICHSEL_H), 0)
	var b2 := kup_lokal()
	var ds := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.03
	cap.height = a.distance_to(b2)
	ds.shape = cap
	var y := (b2 - a).normalized()
	ds.transform = Transform3D(Basis(y.cross(Vector3(0, 0, 1)).normalized(), y, Vector3(0, 0, 1)), (a + b2) * 0.5)
	rb.add_child(ds)
	_deichsel_form = ds
	return main_cs


# ---- hinstellen --------------------------------------------------------------------------------------------------------------
func _g() -> float:
	if space_rid.is_valid():
		return maxf(0.5, float(PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY)))
	return 9.81


func stuetzlast_eben() -> float:
	"""N an der Kupplung im Stand auf ebenem Boden: m·g · (Schwerpunkt vor der Achse) / (Kupplung vor der Achse)"""
	var ax: float = _rad_x()[0]
	return total_mass * _g() * (com_lokal.x - ax) / (kup_lokal().x - ax)


func rad_last_ruhe() -> Array:
	if fahrt != null:
		var hinten := maxf(0.0, total_mass * _g() - float(fahrt.rad_last())) * 0.5
		return [hinten, hinten]
	var je := maxf(0.0, total_mass * _g() - stuetzlast_eben()) * 0.5
	return [je, je]


func _stand_xf(ein: Array) -> Transform3D:
	"""Räder am Boden, die Kugel auf der Höhe der Kupplung: der Wagen neigt sich, bis beides stimmt"""
	if fahrt != null:
		return fahrt.stand_xf(ein)
	var ax: float = _rad_x()[0]
	var nabe := Vector3(ax, y_rad_ruhe() - float(bp["federweg"]) * RUHE_ANTEIL + float(ein[0]), 0)
	var v := kup_lokal() - nabe
	var nick := asin(clampf((kup_h() - r()) / v.length(), -1.0, 1.0)) - atan2(v.y, v.x)
	var B := Basis(Vector3(0, 0, 1), nick)
	var o := Vector3(ax, r() + 0.001, 0) - B * nabe
	var xf := _root() * Transform3D(B, o)
	xf.basis = xf.basis.orthonormalized()
	return xf


func start_anpassen(ort: String, xf: Transform3D) -> Transform3D:
	"""am Fuss des Hangs: weiter hinten, damit auch die Figur (2 m vor der Mitte) noch auf dem flachen Stück steht"""
	return xf.translated(Vector3(-1.4, 0, 0)) if ort in ["fz_hang"] else xf


func place(snap_cmd := true) -> void:
	if aufbau != null and chassis != null:
		aufbau.hingestellt()
	if fahrt != null and chassis != null:
		fahrt.fertig()
		if fahrt.ziel == "ziehen":
			_fahrt_weg()
	super.place(snap_cmd)
	if chassis == null:
		return
	angekuppelt = true
	fig_v = 0.0
	fig_wz = 0.0
	geh_v = 0.0
	geh_wz = 0.0
	zug_roh = 0.0
	zug = 0.0
	motorkraft = 0.0
	scheibenkraft = 0.0
	_rest = 0.0
	_v_los = 0.0
	_y_ref = INF
	for w in raeder:
		w["tc"] = 0.0
		w["scheibe"] = 0.0
		w["asr_f"] = 1.0
	stuetzlast = stuetzlast_eben()
	_gew = total_mass * _g()
	var f := _xf().basis.x
	fig_yaw = atan2(-f.z, f.x)
	huefte_h = kup_h()
	if fahrt != null:
		fahrt.hinstellen()
		_figur_bild()
		return
	_figur_an_kugel()


func _figur_an_kugel() -> void:
	"""die Figur dorthin, wo die Kugel der Deichsel ist (die Höhe des Bodens misst der nächste Schritt)"""
	var k := _xf() * kup_lokal()
	if zieher != null:
		zieher.hinstellen(k, fig_yaw)
		zieher._melden()
		return
	fig_pos = k + _vor() * kup_hinten() - Vector3(0, huefte_h, 0)
	_hueft_alt = k
	_fig_neu = 3
	_figur_bild()


func _vor() -> Vector3:
	return Vector3(cos(fig_yaw), 0, -sin(fig_yaw))


func figur_xf() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, fig_yaw), fig_pos)


# ---- Bedienung -----------------------------------------------------------------------------------------------------------------
func hilfe_anteil() -> float:
	var i := int(lenkung.substr(1)) if lenkung.begins_with("h") else 3
	return float(STUFEN_ANTEIL[clampi(i, 0, STUFEN_ANTEIL.size() - 1)])


func loslassen() -> void:
	"""Loslassen oder Sturz: Motoren aus, die Scheibenbremsen halten den Wagen sanft an (nicht abschaltbar)"""
	if not angekuppelt:
		return
	if fahrt != null and fahrt.umbau() and not gekippt:
		return                                             # (it stands on its brakes)
	angekuppelt = false
	fig_v = 0.0
	fig_wz = 0.0
	zug_roh = 0.0
	_v_los = absf(tempo)
	if fahrt != null:
		fahrt.losgelassen()
	if zieher != null:
		zieher.losgelassen()


func ankuppeln() -> void:
	"""die Figur geht zur Deichsel und hebt sie an"""
	if angekuppelt or chassis == null or gekippt or (aufbau != null and not aufbau.fahrbereit()):
		return
	if fahrt != null:
		fahrt.ankuppeln()
		return
	if zieher != null:
		zieher.ankuppeln()
		return
	var k := _xf() * kup_lokal()
	var f := _xf().basis.x
	fig_yaw = atan2(-f.z, f.x)
	huefte_h = 0.1
	angekuppelt = true
	_rest = 0.0
	_figur_an_kugel()
	fig_pos.y = k.y - huefte_h


func wird_angehoben() -> bool:
	return angekuppelt and (fahrt == null or fahrt.deichsel_an) and absf(huefte_h - kup_h()) > 0.02


func set_feststell(on: bool) -> void:
	feststell = on or (aufbau != null and not aufbau.fahrbereit())      # (with the tent up the brake stays on)


func deckel_frei() -> bool:
	"""der Deckel geht auf, wenn kein Gepäck darauf liegt und niemand darauf sitzt"""
	return float(p["last"]) <= WANNE_KG and modus != "mitfahren"


func set_deckel(on: bool) -> void:
	deckel_offen = on and deckel_frei() and (aufbau == null or aufbau.fahrbereit())
	if _deckel != null and is_instance_valid(_deckel):
		_deckel.rotation.x = -deg_to_rad(100.0) if deckel_offen else 0.0


func zaehler_null() -> void:
	e_raus = 0.0
	e_rein = 0.0
	hm_hoch = 0.0
	hm_runter = 0.0
	strecke = 0.0
	_y_ref = INF


# ---- Physik-Schritt --------------------------------------------------------------------------------------------------------------
func _rechnen(dt: float) -> void:
	if hold and zieher != null and built_ok:
		_figur_step(dt)                                # (the wagon is held in the air, Robi still has to keep his balance)
		_deichsel_step(dt)
	if not built_ok or chassis == null or hold:
		return
	if gekippt and angekuppelt:
		loslassen()                                    # overturned: the hiker cannot hold it - like a fall
	if aufbau != null:
		aufbau.schritt(dt)
	if fahrt != null:
		fahrt.schritt(dt)
		super._rechnen(dt)
		_messen(dt)
		if fahrt != null:
			fahrt.bild()
		_figur_bild()
		return
	_figur_step(dt)
	_deichsel_step(dt)
	_puffer_step()
	_antrieb_step(dt)
	bremsen = feststell or not angekuppelt
	super._rechnen(dt)
	_messen(dt)
	if _tick % 2 == 0:
		_figur_bild()


func _rad_geometrie(st: Strahlen, w: Dictionary, oben: Vector3, up: Vector3, h: Vector3, achse: Vector3,
		fw: float, rr: float, kfed: float, cdam: float, dt: float) -> Dictionary:
	var out := super._rad_geometrie(st, w, oben, up, h, achse, fw, rr, kfed, cdam, dt)
	if fahrt != null and out["boden"] == "" and (out["wand"] as Dictionary).is_empty():
		# (the pushed sphere sometimes misses a big flat ground for one step; at 25 km/h that makes him hop: a ray asks again)
		_ray.from = oben
		_ray.to = oben - up * (fw + rr)
		var t := st.intersect_ray(_ray)
		if not t.is_empty() and (t["normal"] as Vector3).dot(up) > 0.85:
			out["pc"] = t["position"]
			out["nrm"] = (t["normal"] as Vector3).normalized()
			out["boden"] = boden_von(instance_from_id(int(t["collider_id"])))
			out["comp"] = clampf(fw + rr - (oben - (t["position"] as Vector3)).dot(up), 0.0, fw)
	return out


func _boden_unter(q: Vector3, hoch: float) -> Variant:
	var st := _strahlen()
	if st == null:
		return null
	_ray.from = q + Vector3(0, hoch, 0)
	_ray.to = q - Vector3(0, 6.0, 0)
	var h := st.intersect_ray(_ray)
	return null if h.is_empty() else (h["position"] as Vector3).y


func knick() -> float:
	"""Winkel zwischen Deichsel und Blick der Figur (rad, + = die Figur schaut weiter nach links)"""
	var f := _xf().basis.x
	return wrapf(fig_yaw - atan2(-f.z, f.x), -PI, PI)


func _figur_step(dt: float) -> void:
	if zieher != null:
		zieher.schritt(dt)
		return
	var vt := geh_v
	var wt := geh_wz
	if not angekuppelt or wird_angehoben():
		vt = 0.0
		wt = 0.0
	if wird_angehoben():                               # she walks along under the ball while the drawbar comes up
		var z := _xf() * kup_lokal() + _vor() * kup_hinten()
		var d2 := Vector2(z.x - fig_pos.x, z.z - fig_pos.z).limit_length(1.0 * dt)
		fig_pos += Vector3(d2.x, 0, d2.y)
	# she pulls (or holds back) at most ZUG_MAX: beyond that she stops
	if vt > 0.0:
		vt *= clampf((ZUG_MAX - zug_roh) / 80.0, 0.0, 1.0)
	elif vt < 0.0:
		vt *= clampf((ZUG_MAX + zug_roh) / 80.0, 0.0, 1.0)
	var kn := knick()
	if absf(kn) > KNICK_MAX and wt * kn > 0.0:
		wt = 0.0
	if absf(kn) > KNICK_MAX and vt < 0.0:
		vt = 0.0                                       # backwards with a folded drawbar: it does not go on
	var st := _strahlen()
	if st != null and absf(vt) > 0.01:                # a wall at hip height
		var d := _vor() * signf(vt)
		_ray.from = fig_pos + Vector3(0, 0.55, 0)
		_ray.to = _ray.from + d * 0.35
		var hw := st.intersect_ray(_ray)
		if not hw.is_empty() and (hw["normal"] as Vector3).y < 0.5:
			vt = 0.0
	abgrund = tempo_deckel < INF and absf(vt) > 0.01 and _abgrund(signf(vt))
	if abgrund:
		vt = 0.0
	fig_v = move_toward(fig_v, vt, GEH_BESCHL * dt * (2.0 if absf(vt) < absf(fig_v) else 1.0))
	fig_wz = move_toward(fig_wz, wt, 3.0 * dt)
	fig_yaw = wrapf(fig_yaw + fig_wz * dt, -PI, PI)
	fig_pos += _vor() * fig_v * dt
	_weg_bild += fig_v * dt
	var y = _boden_unter(fig_pos, 0.6 if _fig_neu <= 0 else huefte_h + 0.5)
	if y != null:
		if _fig_neu > 0:
			huefte_h = clampf(huefte_h + fig_pos.y - float(y), 0.05, 6.0)   # (the ball stays where it is, the hip then goes to its height)
			fig_pos.y = float(y)
			_fig_neu -= 1
		else:
			var lim := (0.5 + absf(fig_v) * 1.3) * dt
			fig_pos.y += clampf(float(y) - fig_pos.y, -lim, lim)
	if angekuppelt:
		huefte_h = move_toward(huefte_h, kup_h(), 0.5 * dt)


func _abgrund(r: float) -> bool:
	"""fällt der Boden auf dem Weg vor ihr (r < 0: hinter dem Wagen) steil ab? Nur draussen gefragt, im Labor bleibt alles gleich"""
	var x := _xf()
	var hinten := -Vector3(x.basis.x.x, 0, x.basis.x.z).normalized()
	var d := _vor() if r > 0.0 else hinten
	var von := fig_pos if r > 0.0 else x * Vector3(-LAENGE * 0.5, h_lokal(0.0), 0)
	var alt = _boden_unter(von, 0.6)
	var weg := 0.0
	for a in ABGRUND:
		var y = _boden_unter(von + d * float(a), 1.5)
		if y == null or (alt != null and float(alt) - float(y) > ABGRUND_STEIL * (float(a) - weg)):
			return true
		alt = y
		weg = float(a)
	return false


func huefte() -> Vector3:
	"""die Kupplung an der Figur (Welt)"""
	if zieher != null:
		return zieher.haken()
	return fig_pos - _vor() * kup_hinten() + Vector3(0, huefte_h, 0)


func _deichsel_step(dt: float) -> void:
	"""Feder und Dämpfer zwischen Kugel und Figur, implizit gerechnet (stabil auch leer und mit 60 Schritten / s); -> Kraft auf
	den Wagen, gemessen in Wagen-Richtungen"""
	var hu := huefte()
	var v_hu := (hu - _hueft_alt) / dt
	_hueft_alt = hu
	if not angekuppelt:
		zug = lerpf(zug, 0.0, clampf(dt * 4.0, 0.0, 1.0))
		stuetzlast = lerpf(stuetzlast, 0.0, clampf(dt * 4.0, 0.0, 1.0))
		querkraft = 0.0
		return
	if zieher != null:
		v_hu = zieher.haken_v()
	elif v_hu.length() > 4.0:
		v_hu = Vector3.ZERO                            # (just placed)
	var xf := _xf()
	var bas := xf.basis.orthonormalized()
	var kl := kup_lokal()
	var kw := xf * kl
	var c_w := xf * com_lokal
	var v_k := _v() + _om().cross(kw - c_w)
	var d := bas.inverse() * (hu - kw)
	var dv := bas.inverse() * (v_hu - v_k)
	var rl := kl - com_lokal
	var I := traegheit()
	var F := Vector3.ZERO
	var K := Vector3(K_LAENGS, K_HOCH, K_QUER)
	var C := Vector3(C_LAENGS, C_HOCH, C_QUER)
	var im_f: float = zieher.IM_ROBI if zieher != null else 0.0      # (the figure does not give way, Robi does)
	for i in 3:
		var e := Vector3.ZERO
		e[i] = 1.0
		var q := rl.cross(e)
		var im := 1.0 / total_mass + q.x * q.x / I.x + q.y * q.y / I.y + q.z * q.z / I.z + im_f
		F[i] = (K[i] * (d[i] + dt * dv[i]) + C[i] * dv[i]) / (1.0 + im * (K[i] * dt * dt + C[i] * dt))
	F = F.limit_length(1500.0)
	_kraft(bas * F, kw - xf.origin)
	if zieher != null:
		zieher.deichsel_kraft(bas * F, kw)
	zug_roh = F.x
	var a := clampf(dt / 0.3, 0.0, 1.0)
	zug = lerpf(zug, F.x, a)
	stuetzlast = lerpf(stuetzlast, F.y, a)
	querkraft = lerpf(querkraft, F.z, a)


func _puffer_step() -> void:
	"""die Gummi-Kufe unter dem Bug: trägt den losgelassenen Wagen weich, gleitet auf dem Boden"""
	var st := _strahlen()
	if st == null:
		return
	var xf := _xf()
	var c_w := xf * com_lokal
	for s in [-1.0, 1.0]:
		var o: Vector3 = xf * Vector3(LAENGE * 0.5 - 0.02, -rumpf_mass().y * 0.5 + PUFFER, s * 0.13)
		_ray.from = o
		_ray.to = o - xf.basis.y * PUFFER
		var h := st.intersect_ray(_ray)
		if h.is_empty():
			continue
		var pc: Vector3 = h["position"]
		var nrm: Vector3 = h["normal"]
		var v := _v() + _om().cross(pc - c_w)
		var n := clampf(PUFFER_K * (PUFFER - o.distance_to(pc)) - PUFFER_C * v.dot(nrm), 0.0, 3000.0)
		var vt := v - nrm * v.dot(nrm)
		_kraft(nrm * n - vt.limit_length(0.05) / 0.05 * (PUFFER_MU * n), pc - xf.origin)


func _antrieb_step(dt: float) -> void:
	"""aus Deichselkraft und Neigung das Moment der beiden Nabenmotoren und der Scheibenbremsen"""
	var tb := float(bp["bremse"])
	var rr := r()
	if feststell or not angekuppelt or wird_angehoben():
		motorkraft = 0.0
		_rest = 0.0
		if not angekuppelt:
			_v_los = maxf(0.0, _v_los - SANFT * dt)
		for w in raeder:
			w["tc"] = 0.0
			w["scheibe"] = tb
			w["scheibe_v"] = 0.0
			if not feststell and not angekuppelt and _v_los > 0.02:
				var soll := _v_los / rr                     # the discs only take the speed that is too much
				if absf(float(w["w"])) <= soll:
					w["scheibe"] = 0.0
				w["scheibe_v"] = signf(float(w["w"])) * soll
		return
	var fwd := _xf().basis.x
	var fs := 0.0
	var f_rad := 0.0
	var om := 0.0
	for w in raeder:
		fs += float(w["fs"])
		f_rad += (float(w["tc"]) + float(w["T_scheibe"])) / rr
		om += float(w["w"]) * 0.5
	_gew = lerpf(_gew, maxf(50.0, fs + stuetzlast), clampf(dt / 0.5, 0.0, 1.0))
	var hang := _gew * fwd.y
	_rest += (zug_roh + f_rad - hang - _rest) * dt / (TAU_KRAFT + dt)
	var noetig := hang + _rest                         # N that keep the wagon going (+ forwards)
	var hilfe := hilfe_anteil()
	var v_mit := om * rr * signf(noetig)               # < 0: the wagon runs against this force = it has to be braked
	var anteil := lerpf(BREMS_ANTEIL, hilfe, smoothstep(-0.12, -0.02, v_mit))
	var T := anteil * noetig * rr * 0.5                 # per wheel
	motorkraft = 0.0
	for w in raeder:
		var bremst := T * float(w["w"]) < 0.0
		var lim := _t_motor(w)
		if bremst:
			lim *= clampf(100.0 - soc, 0.0, 1.0)              # full battery: no room for the energy
		elif soc <= 0.0:
			lim = 0.0
		var tm := clampf(T, -lim, lim)
		var f := float(w.get("asr_f", 1.0))
		if float(bp["asr"]) >= 0.5 and bool(w["kontakt"]) and absf(float(w["schlupf"])) > 0.2:
			f = maxf(0.05, f * 0.9)
		else:
			f = minf(1.0, f + dt * 1.5)
		w["asr_f"] = f
		w["tc"] = tm * f
		w["scheibe_v"] = 0.0
		w["scheibe"] = minf(tb, (absf(T) - absf(tm)) * f) if bremst else 0.0
		motorkraft += tm * f / rr


func _strom(dt: float) -> void:
	"""Energie: Rad ↔ Motor ↔ Regler ↔ Akku, mit allen Verlusten"""
	leistung_jetzt = 0.0
	scheibenkraft = 0.0
	var p_el := 0.0
	for w in raeder:
		var tm := float(w["tc"])
		var om := float(w["w"])
		w["P"] = tm * om
		leistung_jetzt += maxf(0.0, tm * om)
		scheibenkraft += float(w["T_scheibe"]) / r()
		p_el += motor_leistung(tm, om)
		w["spin"] = wrapf(float(w["spin"]) + om * dt, -PI, PI)
	p_akku = akku_leistung(p_el) + (aufbau.watt() if aufbau != null else 0.0)
	if soc <= 0.0 and p_akku > 0.0:
		p_akku = 0.0                                   # empty: everything is off
	if soc >= 100.0 and p_akku < 0.0:
		p_akku = 0.0
	var wh := p_akku * dt / 3600.0
	soc = clampf(soc - wh / float(bp["akku_wh"]) * 100.0, 0.0, 100.0)
	e_raus += maxf(0.0, wh)
	e_rein += maxf(0.0, -wh)
	total_current = p_akku / U_WAGEN


func motor_leistung(tm: float, om: float) -> float:
	"""W an den Klemmen eines Motors: Radleistung + Wärme der Wicklung + Leerlauf (− = er liefert Strom)"""
	if tm == 0.0 and absf(om) < 0.01:
		return 0.0
	var a := absf(tm) / maxf(float(bp["moment"]), 0.01)
	return tm * om + VERLUST * float(bp["leistung"]) * a * a + LEERLAUF_NM * absf(om)


func akku_leistung(p_el: float) -> float:
	"""W am Akku aus der Summe der Motoren: durch Regler und Akku, dazu die Elektronik"""
	return (p_el / (EFF_REGLER * EFF_AKKU) if p_el > 0.0 else p_el * EFF_REGLER * EFF_AKKU) + P_ELEKTRONIK


func _messen(dt: float) -> void:
	var y := com().y / g
	if _y_ref == INF:
		_y_ref = y
	if absf(y - _y_ref) > 0.05:                         # (steps of 5 cm: the springs do not count)
		if y > _y_ref:
			hm_hoch += y - _y_ref
		else:
			hm_runter += _y_ref - y
		_y_ref = y
	strecke += absf(tempo) * dt


func hochrechnung(hm := 1000.0, steigung := PROGNOSE_STEIGUNG, boden := PROGNOSE_BODEN) -> Dictionary:
	"""Wh für hm Höhenmeter hinauf und zurückgewonnen hinunter, gerechnet mit den Werten von jetzt (Masse, Hilfe-Stufe, Gehtempo)
	auf einem gleichmässigen Weg; reicht = Höhenmeter mit vollem Akku"""
	var th := atan(steigung)
	var g := _g()
	var roll := float(BODEN[boden]["roll"]) * total_mass * g * cos(th)
	var weg := hm / sin(th)
	var v := float(p["tempo_max"])
	var om := v / r()
	var tmax := minf(float(bp["moment"]), float(bp["leistung"]) / maxf(om, 0.5))
	var t_auf := minf(hilfe_anteil() * (total_mass * g * sin(th) + roll) * r() * 0.5, tmax)
	var t_ab := minf(BREMS_ANTEIL * maxf(0.0, total_mass * g * sin(th) - roll) * r() * 0.5, tmax)
	var p_auf := akku_leistung(2.0 * motor_leistung(t_auf, om))
	var p_ab := akku_leistung(2.0 * motor_leistung(-t_ab, om))
	var h := weg / v / 3600.0
	var wh_auf := p_auf * h
	return {"hinauf_wh": wh_auf, "zurueck_wh": -p_ab * h, "reicht_hm": float(bp["akku_wh"]) / maxf(wh_auf, 0.01) * hm,
			"zug_n": total_mass * g * sin(th) + roll - 2.0 * t_auf / r()}


# ---- Kippen ------------------------------------------------------------------------------------------------------------------------
func _kippen(c_w: Vector3, g: Vector3) -> void:
	"""Der Wagen steht auf zwei Rädern und an der Kupplung (losgelassen: auf dem Bug). Er kippt über die Linie Rad - Kupplung; die
	Kugel hält ihn dabei nicht. Winkel = so viel darf sich die Schwerkraft (minus Beschleunigung) noch drehen."""
	if aufbau != null and aufbau.kippen(c_w):
		return
	var xf := _xf()
	var rad := []
	for w in raeder:
		var q: Vector3 = w["pc"]
		if not bool(w["kontakt"]):
			q = (w["mitte"] as Vector3) - xf.basis.y * r()
		rad.append(q)
	var vorn: Vector3 = xf * (kup_lokal() if angekuppelt else Vector3(LAENGE * 0.5, -rumpf_mass().y * 0.5, 0))
	var dreirad: bool = fahrt != null and not fahrt.deichsel_an
	if dreirad:
		vorn = fahrt.rad.pc if fahrt.rad.kontakt else xf * (fahrt.rad.nabe_lokal() - Vector3(0, FAHREN.KLAPPRAD.R, 0))
	var d := g - _acc
	if d.y > -0.5:
		d.y = -0.5
	var dn := d.normalized()
	var win := INF
	var res := INF
	for i in 2:
		var a: Vector3 = rad[i]
		var ax := (vorn - a).normalized()
		var rp := (c_w - a) - ax * ax.dot(c_w - a)
		var dp := dn - ax * ax.dot(dn)
		var mp := ((rad[1 - i] as Vector3) - a) - ax * ax.dot((rad[1 - i] as Vector3) - a)
		var np := ax.cross(dp)
		var ang := (-rp).angle_to(dp)
		var innen := rp.dot(np) * mp.dot(np) > 0.0
		win = minf(win, ang if innen else -ang)
		var ab := absf(rp.dot(np.normalized()))
		res = minf(res, ab if innen else -ab)
	if dreirad:
		win = minf(win, deg_to_rad(fahrt.kipp_hinten()))
	kipp_winkel = rad_to_deg(win)
	kipp_reserve = res
	var mid: Vector3 = ((rad[0] as Vector3) + (rad[1] as Vector3)) * 0.5
	lot = c_w + d * ((mid.y - c_w.y) / d.y)
	stuetz = PackedVector2Array([Vector2(rad[0].x, rad[0].z), Vector2(rad[1].x, rad[1].z), Vector2(vorn.x, vorn.z), Vector2(rad[0].x, rad[0].z)])
	kipp_warnung = not hold and (kipp_winkel < (FAHREN.KIPP_WARNUNG if dreirad else KIPP_WARNUNG) or kontakte < 2 or hebt())


func hebt() -> bool:
	"""die Deichsel zieht die Figur nach oben (zu viel Gewicht hinter der Achse)"""
	return angekuppelt and stuetzlast < -5.0


# ---- Bild ---------------------------------------------------------------------------------------------------------------------------
func _kasten(par: Node3D, gr: Vector3, pos: Vector3, mat: Material) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = gr
	return _mi(par, b, Transform3D(Basis(), pos), mat)


func _zyl(par: Node3D, rad: float, h: float, xf: Transform3D, mat: Material) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = rad
	c.bottom_radius = rad
	c.height = h
	c.radial_segments = 16 if vereinfacht else 28
	c.rings = 1
	return _mi(par, c, xf, mat)


func _torus(par: Node3D, innen: float, aussen: float, xf: Transform3D, mat: Material) -> MeshInstance3D:
	var t := TorusMesh.new()
	t.inner_radius = innen
	t.outer_radius = aussen
	t.rings = 24 if vereinfacht else 40
	t.ring_segments = 10 if vereinfacht else 16
	return _mi(par, t, xf, mat)


func _bild_rumpf(rb: Node3D, rm: Vector3) -> void:
	var alu := _mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	var schale := _mat(Color(0.25, 0.27, 0.22))
	var dunkel := _mat(Color(0.12, 0.13, 0.13))
	var orange := _mat(Color(0.9, 0.55, 0.1))
	var y0 := h_lokal(DECKEL_H - 0.02 - WANNE.y)                       # floor of the tub
	var d := 0.008
	# the tub: open at the top, one sees into it when the lid is open
	_kasten(rb, Vector3(WANNE.x, d, WANNE.z), Vector3(0, y0, 0), schale)
	for s in [-1, 1]:
		_kasten(rb, Vector3(WANNE.x, WANNE.y, d), Vector3(0, y0 + WANNE.y * 0.5, s * WANNE.z * 0.5), schale)
		_kasten(rb, Vector3(d, WANNE.y, WANNE.z), Vector3(s * WANNE.x * 0.5, y0 + WANNE.y * 0.5, 0), schale)
		# frame and the area above the wheels
		_kasten(rb, Vector3(LAENGE, 0.03, 0.03), Vector3(0, y0 + 0.02, s * (WANNE.z * 0.5 + 0.012)), alu)
		_kasten(rb, Vector3(LAENGE, 0.012, (BREITE - WANNE.z) * 0.5), Vector3(0, h_lokal(DECKEL_H - 0.028), s * (WANNE.z + BREITE) * 0.25), alu)
	# battery and electronics below, at the back; in front the recess with the folded wheel (step 2)
	_kasten(rb, Vector3(0.52, 0.12, 0.28), Vector3(-0.22, h_lokal(0.27), 0), dunkel)
	_kasten(rb, Vector3(0.012, 0.03, 0.12), Vector3(-0.485, h_lokal(0.27), 0), orange)
	_klapp_bild = Node3D.new()
	_klapp_bild.position = Vector3(0.32, h_lokal(0.31), 0)
	rb.add_child(_klapp_bild)
	_torus(_klapp_bild, 0.09, 0.15, Transform3D(), _mat(Color(0.08, 0.08, 0.08), 0.95))
	_zyl(_klapp_bild, 0.095, 0.03, Transform3D(), alu)
	_kasten(rb, Vector3(0.03, 0.08, 0.05), Vector3(0.485, h_lokal(0.31), 0), alu)
	for s in [-1, 1]:                                  # rubber skids under the front
		_kasten(rb, Vector3(0.06, PUFFER, 0.04), Vector3(LAENGE * 0.5 - 0.03, h_lokal(FREI + PUFFER * 0.5), s * 0.13), dunkel)
		_kasten(rb, Vector3(0.03, 0.10, 0.025), Vector3(LAENGE * 0.5 - 0.03, h_lokal(FREI + PUFFER + 0.045), s * 0.13), alu)
	# luggage in the tub and on the lid
	var lad := ladung()
	var farben := [Color("#b5462f"), Color("#3f6b8c"), Color("#7a8f3a")]
	_gepaeck = []
	if float(lad[1]) > 0.02:
		for i in 3:
			_gepaeck.append(_kasten(rb, Vector3(0.28, float(lad[1]) * (0.92 - 0.1 * (i % 2)), 0.25), Vector3(-0.31 + 0.31 * i, y0 + d + float(lad[1]) * 0.46, 0), _mat(farben[i])))
	# the lid: 100 × 60 cm, hinged on the left side
	_deckel = Node3D.new()
	_deckel.name = "deckel"
	_deckel.position = Vector3(0, h_lokal(DECKEL_H - 0.02), -BREITE * 0.5)
	rb.add_child(_deckel)
	_kasten(_deckel, Vector3(LAENGE, 0.02, BREITE), Vector3(0, 0.01, BREITE * 0.5), schale)
	_kasten(_deckel, Vector3(LAENGE * 0.92, 0.004, BREITE * 0.86), Vector3(0, 0.021, BREITE * 0.5), _mat(Color(0.18, 0.19, 0.17)))
	_kasten(_deckel, Vector3(0.14, 0.02, 0.02), Vector3(0, 0.008, BREITE + 0.008), orange)
	if float(lad[3]) > 0.01:
		var h := float(lad[3])
		_kasten(_deckel, Vector3(0.78, h, 0.44), Vector3(0, 0.02 + h * 0.5, BREITE * 0.5), _mat(Color("#8a6d3b")))
		for x in [-0.22, 0.22]:
			_kasten(_deckel, Vector3(0.035, h + 0.008, 0.45), Vector3(x, 0.02 + h * 0.5, BREITE * 0.5), dunkel)
	set_deckel(deckel_offen)
	# the drawbar in two parts, force sensor in front of the ball
	var an := Vector3(LAENGE * 0.5 - 0.02, h_lokal(DEICHSEL_H), 0)
	var ku := kup_lokal()
	_kasten(rb, Vector3(0.05, 0.09, 0.12), an, alu)
	_deichsel_bild = [Node3D.new(), Node3D.new()]
	for k in _deichsel_bild:
		rb.add_child(k)
	_rohr(_deichsel_bild[0], an, an.lerp(ku, 0.54), 0.022, alu)
	_rohr(_deichsel_bild[0], an.lerp(ku, 0.50), an.lerp(ku, 0.54), 0.028, orange)
	_rohr(_deichsel_bild[1], an.lerp(ku, 0.5), ku, 0.016, _mat(Color(0.35, 0.36, 0.38), 0.4, 0.5))
	_rohr(_deichsel_bild[1], an.lerp(ku, 0.88), an.lerp(ku, 0.95), 0.03, orange)
	var kg := SphereMesh.new()
	kg.radius = 0.034
	kg.height = 0.068
	_mi(_deichsel_bild[1], kg, Transform3D(Basis(), ku), dunkel)


func _deichsel_stellen(f: float) -> void:
	"""0 = draussen (ziehen), 1 = zusammengeschoben unter der Ladefläche. Zuerst waagrecht, dann ineinander, dann hinein; dazu das Klapprad"""
	if _deichsel_bild.is_empty() or not is_instance_valid(_deichsel_bild[0]):
		return
	var an := Vector3(LAENGE * 0.5 - 0.02, h_lokal(DEICHSEL_H), 0)
	var ku := kup_lokal()
	var L := an.distance_to(ku)
	var a := smoothstep(0.0, 0.25, f)
	var nick := atan2(ku.y - an.y, ku.x - an.x)
	var hin := (ku - an) / L
	var B := Basis(Vector3(0, 0, 1), -nick * a)
	var innen := L * 0.46 * smoothstep(0.2, 0.6, f)
	var rein := Vector3(-(L * 0.54 + 0.045), -0.006, 0) * smoothstep(0.55, 1.0, f)
	(_deichsel_bild[0] as Node3D).transform = Transform3D(B, an - B * an + rein)
	(_deichsel_bild[1] as Node3D).transform = Transform3D(B, an - B * (an + hin * innen) + rein)
	_klapp_bild.visible = fahrt == null
	var y0 := h_lokal(DECKEL_H - 0.02 - WANNE.y) + 0.008
	for k in _gepaeck:                                 # the soft bags give way under the pushed in drawbar
		var h: float = ((k as MeshInstance3D).mesh as BoxMesh).size.y
		var frei := minf(1.0, (h_lokal(0.546) - y0) / h) if f > 0.5 else 1.0
		(k as MeshInstance3D).scale.y = frei
		(k as MeshInstance3D).position.y = y0 + float(ladung()[1]) * 0.46 * frei


func _rohr(par: Node3D, a: Vector3, b: Vector3, rad: float, mat: Material) -> void:
	var y := (b - a).normalized()
	var z := Vector3(0, 0, 1)
	_zyl(par, rad, a.distance_to(b), Transform3D(Basis(y.cross(z).normalized(), y, z), (a + b) * 0.5), mat)


func _bild_rad(rb: Node3D, i: int) -> void:
	var w: Dictionary = raeder[i]
	var rr := r()
	var s := float(w["s"])
	var k := Node3D.new()
	k.name = "rad_" + str(w["key"])
	rb.add_child(k)
	var lenk := Node3D.new()
	k.add_child(lenk)
	var dreh := Node3D.new()
	lenk.add_child(dreh)
	var quer := Basis(Vector3.RIGHT, PI * 0.5)
	var alu := _mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	_torus(dreh, rr - REIFEN_B, rr, Transform3D(quer, Vector3.ZERO), _mat(Color(0.08, 0.08, 0.08), 0.95))   # balloon tyre
	_torus(dreh, rr - REIFEN_B - 0.012, rr - REIFEN_B + 0.012, Transform3D(quer, Vector3.ZERO), alu)
	_zyl(dreh, 0.075, 0.09, Transform3D(quer, Vector3.ZERO), _mat(Color(0.2, 0.21, 0.23), 0.5, 0.4))          # hub motor
	for j in 6:
		var a := TAU * j / 6.0
		var sp := BoxMesh.new()
		sp.size = Vector3(rr - REIFEN_B - 0.07, 0.022, 0.03)
		_mi(dreh, sp, Transform3D(Basis(Vector3.BACK, a), Vector3(cos(a), sin(a), 0) * (rr - REIFEN_B + 0.07) * 0.5),
				_mat(Color(0.9, 0.55, 0.1)) if j == 0 else alu)
	if not vereinfacht:                                 # tread: one sees it turn
		for j in 24:
			var a2 := TAU * j / 24.0
			var st := BoxMesh.new()
			st.size = Vector3(0.016, 0.01, 0.06)
			_mi(dreh, st, Transform3D(Basis(Vector3.BACK, a2), Vector3(-sin(a2), cos(a2), 0) * (rr - 0.003)), _mat(Color(0.14, 0.14, 0.14), 0.95))
	_zyl(dreh, 0.09, 0.004, Transform3D(quer, Vector3(0, 0, -s * 0.054)), _mat(Color(0.75, 0.76, 0.78), 0.25, 0.8))   # brake disc
	_kasten(k, Vector3(0.05, 0.05, 0.026), Vector3(-0.075, 0.03, -s * 0.054), _mat(Color(0.75, 0.15, 0.1)))            # caliper (does not turn)
	w["knoten"] = k
	w["lenk"] = lenk
	w["dreh"] = dreh


func _bild_kopf(_rb: Node3D) -> void:
	"""kein MoveEye-Kopf (Schritt 2: abnehmbarer Mast); dafür die Figur, die «Roboter-Kamera» ist ihr Blick"""
	cam_head = null
	figur = null
	zieher = null
	if robi_erlaubt and float(bp["zieher"]) >= 0.5:
		zieher = ROBI_ZIEHER.new(self)
		zieher.bauen()
		robot_cam = zieher.m.robot_cam
		return
	figur = WANDERER.new()
	figur.name = "figur"
	add_child(figur)
	figur.bauen(kup_h(), kup_hinten(), float(bp["kupplung"]) >= 0.5)
	robot_cam = Node3D.new()
	robot_cam.name = "roboterkamera"
	robot_cam.position = Vector3(0.16, 0.02, 0)
	robot_cam.rotation = Vector3(0, -PI * 0.5, 0)
	figur.kopf.add_child(robot_cam)
	if fahrt != null:
		fahrt.bild_bauen()


func _figur_bild() -> void:
	if figur == null or not is_instance_valid(figur):
		return
	if fahrt != null and fahrt.figur_bild():
		return
	var fx := figur_xf()
	fx = Transform3D(fx.basis * g, fx.origin * g)         # (a bigger wagon has a bigger hiker)
	if figur.is_inside_tree():
		figur.global_transform = fx
	else:
		figur.transform = fx
	figur.gehen(_weg_bild, fig_v)
	_weg_bild = 0.0


func _bild_raeder() -> void:
	super._bild_raeder()
	if chassis == null:
		return
	for w in raeder:                                    # two single suspensions: arm from the frame to the hub, spring to the wing
		var s := float(w["s"])
		var nabe: Vector3 = (w["knoten"] as Node3D).position
		var innen := s * (WANNE.z * 0.5 + 0.022)
		var dreh := Vector3(nabe.x + 0.27, h_lokal(0.36), innen)
		var ende := Vector3(nabe.x, nabe.y, innen)
		_balken("schwinge%d_a" % int(s), dreh, ende, 0.032)
		_balken("schwinge%d_b" % int(s), ende, Vector3(nabe.x, nabe.y, nabe.z), 0.026)
		_balken("feder%d_c" % int(s), dreh.lerp(ende, 0.55), Vector3(nabe.x + 0.17, h_lokal(DECKEL_H - 0.04), innen), 0.03)


# ---- Anzeige, Tests und /control -----------------------------------------------------------------------------------------------------
func kraft_linien() -> Array:
	"""an der Kupplung: Zug (blau) / Druck (orange) längs und die Stützlast (gelb) - 100 N = 25 cm"""
	if not angekuppelt or not linien_an or chassis == null:
		return []
	if fahrt != null and not fahrt.deichsel_an:
		return fahrt.kraft_linien()
	var xf := _xf()
	var k := xf * kup_lokal()
	var out := []
	for o in [-0.008, 0.0, 0.008]:
		var v := Vector3(0, o, o)
		out.append([k + v, k + v + xf.basis.x * (zug * 0.0025), Color("#3b8cff") if zug >= 0.0 else Color("#f59a4a")])
		out.append([k + v, k + v - xf.basis.y * (stuetzlast * 0.0025), Color("#ffd43b")])
	return out


func info_fz() -> Dictionary:
	var d := super.info_fz()
	d.merge({"zug": snappedf(zug, 0.1), "stuetzlast": snappedf(stuetzlast, 0.1), "querkraft": snappedf(querkraft, 0.1), "motorkraft": snappedf(motorkraft, 0.1),
			"scheibenkraft": snappedf(scheibenkraft, 0.1), "hilfe": hilfe_anteil(), "angekuppelt": angekuppelt, "feststell": feststell,
			"deckel_offen": deckel_offen, "akku": snappedf(soc, 0.01), "akku_w": snappedf(p_akku, 0.1), "e_raus": e_raus, "e_rein": e_rein,
			"hm_hoch": hm_hoch, "hm_runter": hm_runter, "strecke": strecke, "figur": [fig_pos.x, fig_pos.y, fig_pos.z], "zieher": "robi" if zieher != null else "figur", "hochrechnung": hochrechnung()}, true)
	if zieher != null:
		d["robi"] = zieher.info()
	d["modus"] = modus_info()
	if aufbau != null:
		d["aufbau"] = aufbau.info()
	return d
