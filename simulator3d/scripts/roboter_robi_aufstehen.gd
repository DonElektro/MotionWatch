extends RefCounted
## Roboter-Labor «Robi»: nach einem Sturz selbst aufstehen (roboter_robi_modell.gd, freigegeben, Nr. robi-1).
## Nur mit den Antrieben und dem Bodenkontakt; hier wird keine Kraft auf einen Körper gegeben, nur Winkel-Ziele und Bein-Momente.
##
## Zustandsfolge (phase = kurzer Text für die Anzeige):
##   «schützt sich»  alle Beine «lage», Arme und Knie angezogen, bis er ruhig liegt
##   «dreht sich auf den Bauch» aus Rücken- oder Seitenlage auf den Bauch: oberes Bein und oberer Arm schwingen hinüber (FOLGEN ruecken / seite)
##   «macht die Arme frei» … «geht in die Hocke»: Bauch -> Arme nach vorne -> Knie unter den Rumpf, Hände stemmen -> Gewicht nach hinten über die Zehen -> Hocke (FOLGE bauch)
##   «dreht sich zum Hang» am Hang: liegt der Kopf quer oder abwärts, schiebt er sich mit den Armen herum, bis er hangaufwärts zeigt
##   «richtet sich auf» sobald beide Sohlen flach stehen und der Schwerpunkt darüber liegt (_bereit): die Beine geben Momente wie im
##                   Stand (gleiche Rechnung wie roboter_robi_bewegung.gd), der Schwerpunkt steigt langsam auf Stehhöhe
##   «schiebt sich weg», «dreht sich von der Kante weg»: ist der Platz, den er zum Aufstehen braucht (rund 1.9 × 0.7 m), keine Ebene,
##                   sucht er in einer Höhenkarte (m.strahl) den günstigsten Platz und kriecht dorthin, vorwärts oder rückwärts, oder
##                   dreht sich (_zug_beginne, _zug_weiter, FOLGEN kriechen / kriechen_rueck / drehen). Bringt ein Zug nichts, kommt ein anderer.
##   «drückt sich weg», «dreht sich auf den Rücken»: steht vor dem Bauch eine Wand (oder ging es so schon schief), drückt er sich
##                   aus der Seitenlage auf den Rücken und rollt auf die freie Seite (FOLGE zurueck)
##   Gemessen 30.12.2026 mit je 120 zufälligen Stürzen (80–120 N·s; roboter_robi_suchlauf.gd n=40, saat 1, 77 und 555), vorher -> jetzt:
##   eben 120 -> 120, Hang 8° 113 -> 118, Hang 15° 120 -> 120, Kies 98 -> 112, Geröll 110 -> 117, Stufe 6 cm 94 -> 119,
##   Stufe 10 cm 101 -> 115, Rampe (Seitenkante bis 37 cm) 94 -> 115. Dauer meist 14–26 s, mit Fehlversuchen bis 112 s.
##   Im Power-Mode steht er mit den Kräften ohne Power auf (_drosseln), danach sind die Antriebe wieder voll da.
##   Misslingt ein Schritt (falsche Lage, umgekippt, Zeit um), beginnt er von vorn, höchstens VERSUCHE mal, dann «gescheitert». Nach
##   dem ersten Fehlversuch nimmt er es mit dem Platz genauer (auch Steine zählen).
## Benutzung: start(), dann jeden Physik-Schritt step(dt) statt bewegung.step(dt), danach modell.step(dt); wenn «fertig»:
## uebergib(bewegung), ab dann wieder bewegung.step(dt).
##
## FOLGEN: Haltungen als Winkel-Ziele (°): [Name, Dauer s, Pause s, darf früher aufrichten, Ziele]. Gefunden mit einem Suchlauf in der
## gleichen Physik (Evolutionsstrategie), nicht aus einer fremden Bewegung. Kennungen ohne Seite gelten für beide Seiten gespiegelt
## (+ = nach aussen bei hz, hx, fn, sz, hd); «+» = Seite, zu der er rollt (richt), «-» = die andere.

var G := 9.81                          # Schwerkraft (Regler im Labor)
const MODELL = preload("res://scripts/roboter_modell.gd")
const VERSUCHE := 6
const RUNDEN := 9                      # so oft schiebt er sich beim Drehen zum Hang höchstens weiter (je Versuch)
const RUNDEN_KANTE := 10               # … und so oft dreht oder schiebt er sich von einer Kante weg
const KANTE := 0.008                   # m: so weit (Mittel) darf der Boden, den er zum Aufstehen braucht, von einer Ebene abweichen
const RASTER := 0.08                   # m: Höhenkarte um ihn herum
const KARTE_N := 26                    # … so viele Felder in jede Richtung
const KARTE_B := KARTE_N * 2 + 1
const PLATZ_X := 13                    # Länge des Platzes (× 15 cm), Breite 72 cm
const PLATZ_MITTE := -0.10             # m: seine Mitte vor dem Becken
const GRAD_RUNDE := 22.0               # ° je Runde «dreht sich»
const JE_SCHRITT := 6                  # so viele Plätze prüft er je Physik-Schritt (sonst ruckelt es), rund 0.2 s im Ganzen
const WEG_RUNDE := 0.42                # m je Runde «schiebt sich weg»
const FOLGEN := {
	"ruecken": [
		["dreht sich auf den Bauch", 0.60, 0.40, false, {"el": 30.0, "fk": 0.0, "hx": 0.0, "hy": 40.0, "hz": 0.0, "kn": -60.0, "sk": 20.0, "sx": 10.0, "sz": 0.0, "tk": 0.0, "tz": 0.0}],
		["dreht sich auf den Bauch", 0.86, 0.00, false, {"el-": 59.1, "hx-": 42.1, "hy+": 22.6, "hy-": 67.2, "hz-": -7.2, "kn+": -60.1, "kn-": -49.1, "sk+": 13.1, "sk-": -45.5, "sx+": 107.3, "sx-": 53.0, "tk": -40.0, "tz": -3.6}],
		["dreht sich auf den Bauch", 0.86, 0.10, false, {"el-": 1.8, "hx-": 24.7, "hy+": -45.7, "hy-": 76.3, "hz-": -8.2, "kn+": -51.5, "kn-": -18.6, "sk-": 96.0, "sx-": -0.0, "tk": -18.3, "tz": 41.2}],
		["dreht sich auf den Bauch", 0.38, 0.20, false, {"el-": 41.7, "hx-": 16.0, "hy+": -48.1, "hy-": 38.0, "hz-": 2.7, "kn+": -103.7, "kn-": -53.9, "sk-": 95.4, "sx-": 23.4, "tk": 1.1, "tz": 42.4}],
		["dreht sich auf den Bauch", 0.60, 0.60, false, {"el": 20.0, "fk": -30.0, "hx": 0.0, "hy": 0.0, "hz": 0.0, "kn": -20.0, "sk": 0.0, "sx": 145.0, "tk": 0.0, "tz": 0.0}],
	],
	"bauch": [
		["macht die Arme frei", 0.50, 0.10, false, {"el": 0.0, "fk": -30.0, "hy": 0.0, "kn": -20.0, "sk": -40.0, "sx": 60.0, "tk": 15.0}],
		["legt sich zurecht", 0.80, 0.20, false, {"ah": 30.0, "el": 20.0, "fk": -30.0, "hx": 0.0, "hy": 0.0, "hz": 0.0, "kn": -20.0, "sk": 0.0, "sx": 145.0, "sz": 0.0, "tk": 0.0, "tz": 0.0}],
		["zieht die Knie an", 1.91, 0.20, false, {"el": 66.6, "fk": -9.4, "fn": -8.0, "hx": 8.0, "hy": 113.9, "kn": -95.0, "sk": -16.9, "tk": -42.8}],
		["stützt sich auf", 1.42, 0.30, true, {"el": 71.4, "fk": 19.1, "fn": -8.0, "hx": 8.0, "hy": 71.6, "kn": -131.0, "sk": -48.2, "tk": -41.1}],
		["drückt sich zurück", 1.29, 0.10, true, {"el": 25.3, "fk": 37.1, "fn": -8.0, "hx": 8.0, "hy": 117.4, "kn": -108.0, "sk": -39.3, "tk": -55.6}],
		["geht in die Hocke", 1.75, 0.10, true, {"el": 64.4, "fk": 34.4, "fn": -8.0, "hx": 8.0, "hy": 56.9, "kn": -110.3, "sk": 25.6, "sx": 121.3, "tk": -52.5}],
		["geht in die Hocke", 0.68, 0.00, true, {"el": 8.0, "fk": 35.4, "fn": -8.0, "hx": 8.0, "hy": 105.4, "kn": -134.0, "sk": 70.1, "sx": 132.2, "tk": -54.7}],
	],
	"seite": [
		["dreht sich auf den Bauch", 0.36, 0.00, false, {"el+": 24.0, "el-": 71.3, "hx-": 8.9, "hy+": 59.6, "hy-": 96.9, "hz-": 21.4, "kn+": -62.5, "kn-": -95.7, "sk+": 10.5, "sk-": 103.8, "sx+": 46.8, "sx-": 2.1, "tk": -23.2, "tz": 24.7}],
		["dreht sich auf den Bauch", 1.02, 0.10, false, {"el+": 46.9, "el-": 41.3, "hx-": 20.9, "hy+": -45.8, "hy-": 34.2, "hz-": -2.5, "kn+": -54.9, "kn-": -60.8, "sk+": -23.2, "sk-": 77.9, "sx+": 89.1, "sx-": 76.6, "tk": -24.8, "tz": -21.8}],
		["dreht sich auf den Bauch", 0.60, 0.50, false, {"el": 20.0, "fk": -30.0, "hx": 0.0, "hy": 0.0, "hz": 0.0, "kn": -20.0, "sk": 0.0, "sx": 145.0, "sz": 0.0, "tk": 0.0, "tz": 0.0}],
	],
	"bauch_auf": [
		["macht die Arme frei", 0.37, 0.10, false, {"el": 6.1, "fk": -11.7, "hy": -9.9, "kn": -18.2, "sk": -41.3, "sx": 36.9, "tk": 19.9}],
		["legt sich zurecht", 0.67, 0.20, false, {"ah": 27.0, "el": 27.0, "fk": -4.8, "hx": 5.7, "hy": 13.0, "hz": 28.7, "kn": -24.1, "sk": -12.4, "sx": 143.8, "sz": -5.3, "tk": -17.0, "tz": 9.0}],
		["zieht die Knie an", 1.81, 0.20, false, {"el": 70.5, "fk": -17.5, "fn": 20.8, "hx": 37.4, "hy": 89.7, "kn": -79.8, "sk": 2.5, "tk": -22.2}],
		["stützt sich auf", 1.42, 0.30, true, {"el": 67.1, "fk": -9.8, "fn": -8.2, "hx": 4.1, "hy": 58.0, "kn": -130.3, "sk": -19.9, "tk": -51.0}],
		["drückt sich zurück", 1.28, 0.10, true, {"el": 40.4, "fk": 48.5, "fn": -16.1, "hx": -7.4, "hy": 116.5, "kn": -122.5, "sk": -51.9, "tk": -54.2}],
		["geht in die Hocke", 1.86, 0.10, true, {"el": 70.0, "fk": 24.0, "fn": -10.7, "hx": 21.5, "hy": 37.1, "kn": -137.1, "sk": 27.0, "sx": 131.4, "tk": -56.4}],
		["geht in die Hocke", 0.51, 0.00, true, {"el": 4.5, "fk": 43.4, "fn": -18.0, "hx": -2.1, "hy": 87.1, "kn": -123.8, "sk": 62.2, "sx": 113.8, "tk": -51.2}],
	],
	"kriechen": [
		["schiebt sich weg", 0.74, 0.00, false, {"sx": 136.5, "sk": -7.4, "el": 9.8, "hy": 43.4, "kn": -85.8, "hx": 25.7, "hz": 17.4, "tk": 5.6, "fk": -0.1}],
		["schiebt sich weg", 0.86, 0.00, false, {"sx": 135.4, "sk": 43.9, "el": 5.9, "hy": 48.8, "kn": -108.5, "hx": 37.0, "hz": 8.2, "tk": -0.5, "fk": 13.2}],
		["schiebt sich weg", 0.78, 0.00, false, {"sx": 108.6, "sk": 37.0, "el": 48.9, "hy": 42.3, "kn": -8.6, "hx": 36.7, "hz": -0.1, "tk": -7.2, "fk": 19.4}],
		["schiebt sich weg", 0.51, 0.00, false, {"sx": 72.8, "sk": -26.5, "el": 59.1, "hy": 15.0, "kn": -21.8, "hx": 15.0, "hz": 1.7, "tk": -1.6, "fk": -28.4}],
	],
	"kriechen_rueck": [
		["schiebt sich weg", 0.59, 0.00, false, {"sx": 75.9, "sk": -34.9, "el": 53.6, "hy": -15.9, "kn": -30.7, "hx": 19.6, "hz": 1.7, "tk": 15.0, "fk": -27.7}],
		["schiebt sich weg", 0.94, 0.00, false, {"sx": 131.1, "sk": 31.7, "el": 60.8, "hy": 50.1, "kn": -12.1, "hx": 43.8, "hz": -20.0, "tk": -13.3, "fk": 22.3}],
		["schiebt sich weg", 0.68, 0.00, false, {"sx": 137.7, "sk": 51.9, "el": 4.7, "hy": 42.4, "kn": -102.0, "hx": 44.9, "hz": -0.3, "tk": 14.6, "fk": 41.3}],
		["schiebt sich weg", 0.82, 0.00, false, {"sx": 127.8, "sk": -5.8, "el": 8.2, "hy": 28.1, "kn": -91.1, "hx": 33.1, "hz": 38.8, "tk": 14.5, "fk": 8.4}],
	],
	"zurueck": [
		["drückt sich weg", 0.83, 0.00, false, {"hy+": 107.2, "hy-": 63.1, "kn+": -121.9, "kn-": -132.7, "fk": -17.6, "sk+": 89.1, "sk-": 89.4, "sx+": 16.3, "sx-": 30.8, "el+": 103.1, "el-": 125.2, "tk": -25.8, "tz": -1.4}],
		["drückt sich weg", 0.43, 0.00, false, {"hy+": 105.1, "hy-": 88.9, "kn+": -61.5, "kn-": -31.3, "fk": 20.0, "sk+": 46.9, "sk-": 86.2, "sx+": 13.9, "sx-": 11.5, "el+": 24.0, "el-": 34.7, "tk": -11.5, "tz": 30.4}],
		["dreht sich auf den Rücken", 0.33, 0.40, false, {"hy+": 89.9, "hy-": -4.7, "kn+": -84.0, "kn-": -76.8, "fk": -12.0, "sk+": -19.4, "sk-": -73.8, "sx+": 40.6, "sx-": 86.8, "el+": 38.9, "el-": 12.1, "tk": 8.3, "tz": 44.6}],
	],
	"drehen": [
		["dreht sich zum Hang", 0.70, 0.00, false, {"sx+": 53.2, "sk+": -51.0, "el+": 19.7, "sx-": 109.4, "sk-": -55.1, "el-": 23.5, "hy+": 22.6, "hy-": -10.5, "kn+": -58.2, "kn-": -54.3, "hx+": 5.0, "hx-": 10.5, "tz": -1.4, "tk": -20.4, "fk": -12.9}],
		["dreht sich zum Hang", 0.52, 0.00, false, {"sx+": 30.3, "sk+": 7.0, "el+": 16.4, "sx-": 129.7, "sk-": 4.5, "el-": 23.0, "hy+": 9.4, "hy-": -14.6, "kn+": -71.9, "kn-": -59.3, "hx+": 8.8, "hx-": 3.8, "tz": 26.2, "tk": 6.8, "fk": -19.2}],
		["dreht sich zum Hang", 0.89, 0.00, false, {"sx+": 133.0, "sk+": 43.6, "el+": 5.6, "sx-": 30.6, "sk-": 26.8, "el-": 21.6, "hy+": 16.7, "hy-": 2.8, "kn+": -48.0, "kn-": -28.8, "hx+": 3.4, "hx-": 3.8, "tz": 35.3, "tk": -2.2, "fk": -38.6}],
	],
}
const SCHUTZ := {"hy": 50.0, "kn": -75.0, "hz": 0.0, "hx": 5.0, "fk": 0.0, "fn": 0.0, "tz": 0.0, "tk": -20.0, "sk": 35.0, "sx": 15.0,
		"sz": 0.0, "el": 70.0, "hd": 0.0, "ay": 0.0, "ah": 0.0}
const SPIEGEL := ["hz", "hx", "fn", "sz", "hd"]                 # Achsen, die links und rechts umgekehrt drehen
const BEIDE := ["hz", "hx", "hy", "kn", "fk", "fn", "sk", "sx", "sz", "el", "hd"]

var m                                  # roboter_robi_modell.gd
var fertig := false
var gescheitert := false
var phase := ""
var versuch := 0
var lage_start := ""                   # erkannte Lage beim letzten Versuch
var art := ""                          # schutz | suche | folge | richten
var folgen := FOLGEN                   # austauschbar für den Suchlauf
var folge: Array = []
var ist_bauch := false
var hang := Vector2.ZERO             # Neigung des Bodens (°): längs (+ = steigt zum Kopf) und quer (+ = steigt nach rechts)
var runden := 0
var kante := 0.0                      # wie uneben der Platz ist (m)
var grenze := KANTE
var fehl := 0                          # so oft kam er vom Bauch aus nicht hoch
var grund := ""                        # warum der letzte Versuch misslang
var zug_alt := ""                      # letzter Zug an der Kante, wo und wie herum er vorher lag, welcher Zug nichts bringt
var zug_x := Vector3.ZERO
var zug_p := Vector3.ZERO
var zug_hin := Vector3.ZERO            # dorthin will er
var gesperrt := ""
var offen: Array = []                  # [Richtung i, Weg k]: Plätze, die er noch prüfen muss (_zug_weiter)
var zug_w := 1e9                       # der beste bisher
var zug_neu := ""
var zug_neu_hin := Vector3.ZERO
var nutzlos := 0
var k_ort := Vector2i.ZERO
var k_mitte := 0.0
var k_roh := PackedFloat32Array()
var k_hoch := PackedFloat32Array()
var gedrosselt := false                # Power-Mode an: so stark wie ohne (_drosseln)
var immer := ""                        # nur für den Suchlauf: diese Folge auf dem Bauch immer wiederholen
var i := 0
var t := 0.0
var ruhig := 0.0
var richt := 1                         # Seite, zu der er rollt (1 = rechts)
var von := {}                          # Winkel-Ziele am Anfang des Schritts
var yaw := 0.0
var hoehe := 0.4
var h_voll := 0.98                     # Schwerpunkt im Stand
var tempo := 0.30                      # m/s beim Aufrichten
var info := {}
var meldungen := []                    # Verlauf für Test und Fehlersuche


func _init(modell) -> void:
	m = modell


func start() -> void:
	fertig = false
	gescheitert = false
	versuch = 0
	fehl = 0
	grund = ""
	meldungen = []
	_schutz()


func _drosseln(an: bool) -> void:
	"""Power-Mode: the poses were found with the normal drives, so he gets up with those; afterwards everything is as before"""
	if an != gedrosselt:
		gedrosselt = an
		m.stoss = 1.0 / MODELL.POWER_TEMPO if an else 1.0
		m.stoss_kraft = 1.0 / MODELL.POWER_MOMENT if an else 1.0


func _notification(was: int) -> void:
	# «Neu aufstellen» mitten im Aufstehen: dieses Objekt verschwindet, die Antriebe müssen wieder voll da sein
	if was == NOTIFICATION_PREDELETE and gedrosselt and m != null and is_instance_valid(m):
		m.stoss = 1.0
		m.stoss_kraft = 1.0


func lage() -> String:
	"""bauch | ruecken | seite (from the trunk)"""
	var R: Basis = m.frame_of(m.rumpf).basis
	if absf(R.z.y) > 0.72 or (R.x.y < 0.0 and R.x.y > -0.85):   # auch schräg auf dem Bauch: zuerst fertig drehen
		return "seite"
	return "ruecken" if R.x.y > 0.0 else "bauch"


func step(dt: float) -> void:
	G = m.schwere()
	if fertig or gescheitert:
		return
	_drosseln(m.power)
	t += dt
	match art:
		"schutz":
			_ziele(SCHUTZ, clampf(t / 0.35, 0.0, 1.0))
			ruhig = ruhig + dt if m.com_tempo().length() < 0.12 else 0.0
			if (ruhig > 0.25 and t > 0.5) or t > 3.0:
				_beginne()
		"suche":
			_zug_weiter()
		"folge":
			_folge()
		"richten":
			_richten(dt)


func uebergib(b) -> bool:
	"""hands over to the balance (roboter_robi_bewegung.gd) - with its own method when it has one.
	false = it does not take over yet: then «fertig» is false again, just go on with step() and try later"""
	if b.has_method("uebernimm"):
		if b.uebernimm() == false:
			fertig = false
			ruhig = 0.0
			return false
		_drosseln(false)
		return true
	# --- eigene kleine Übergabe, bis bewegung.uebernimm() da ist ---
	b.phase = "stand"
	b.t = 0.0
	b.gehen = false
	b.soll_v = Vector3.ZERO
	b.umgefallen = false
	b.yaw = yaw
	_drosseln(false)
	return true


# ---- Ablauf -----------------------------------------------------------------------------------------------------------------
func _merke_ziele(ist := false) -> void:
	von = {}
	for sv in m.servos:
		von[sv["id"]] = float(sv["angle"] if ist else sv["target"])


func _schutz() -> void:
	art = "schutz"
	phase = "schützt sich"
	t = 0.0
	ruhig = 0.0
	for s in m.bein:
		m.bein[s]["art"] = "lage"
	m.read_angles()
	_merke_ziele(true)


func _misslungen(warum: String) -> void:
	meldungen.append("%d: %s" % [versuch, warum])
	grund = warum
	if warum != "nicht_auf_bauch":
		fehl += 1
	if versuch >= VERSUCHE:
		gescheitert = true
		_drosseln(false)
		phase = "kommt nicht hoch"
		return
	_schutz()


func _beginne(weiter := false) -> void:
	"""he lies still: which way up? (weiter: still the same attempt)"""
	if not weiter:
		versuch += 1
	runden = 0
	zug_alt = ""
	gesperrt = ""
	nutzlos = 0
	lage_start = lage()
	meldungen.append("%d: %s" % [versuch, lage_start])
	var z: float = m.frame_of(m.rumpf).basis.z.y
	richt = 1 if z < 0.0 else -1                               # zur tieferen Seite
	if lage_start == "ruecken" and versuch % 2 == 0 and absf(z) < 0.3:
		richt = -richt                                         # zweiter Versuch: andere Seite
	if lage_start == "ruecken":
		var d := _hoch_neben(m.frame_of(m.rumpf).basis.z)
		if absf(d) > 0.10:                                     # neben ihm steht etwas: auf die freie Seite drehen
			richt = -1 if d > 0.0 else 1
	elif lage_start == "seite" and not weiter and (grund == "nicht_auf_bauch" and versuch % 2 == 0 or _hoch_neben(m.frame_of(m.rumpf).basis.x) > 0.10):
		meldungen.append("zurueck")
		_starte_folge("zurueck")
		return
	if immer == "zurueck":
		_starte_folge(immer)
		return
	_starte_folge(lage_start if folgen.has(lage_start) else "ruecken")


func _hoch_neben(d: Vector3) -> float:
	"""+ : something stands on his side towards d, − : on the other side (m; an even slope gives 0)"""
	var c: Vector3 = m.com()
	d = flach(d).normalized() * 0.42
	var l := d.cross(Vector3.UP).normalized()
	var best := 0.0
	for k in [-0.35, 0.0, 0.35]:
		var a := _boden_y(c + d + l * k)
		var b := _boden_y(c - d + l * k)
		var h := _boden_y(c + l * k)
		if is_nan(a) or is_nan(b) or is_nan(h):
			continue
		a -= h
		b -= h
		var w := maxf(a, 0.0) - maxf(b, 0.0)
		if a * b < 0.0:                                        # der gleichmässige Teil ist nur Hang
			w -= signf(a) * minf(absf(a), absf(b))
		if absf(w) > absf(best):
			best = w
	return best


func _starte_folge(welche: String) -> void:
	art = "folge"
	ist_bauch = welche == "bauch"
	if ist_bauch and immer != "":
		welche = immer
		ist_bauch = false
		runden += 1
	elif ist_bauch:
		_miss_hang()
		if _zug_beginne():
			art = "suche"                                      # (he lies still while he looks for a better place)
		else:
			_nach_zug("")
		return
	_folge_los(welche)


func _nach_zug(zug: String) -> void:
	"""on his front, the place is known: get up here («») or first the move away from the edge"""
	art = "folge"
	var welche := "bauch"
	if zug != "":
		welche = zug
		ist_bauch = false
		runden += 1
		meldungen.append("%s%s %.0f" % ["rk" if zug == "kriechen_rueck" else zug.left(2), "+" if richt > 0 else "-", kante * 1000.0])
	elif kante < grenze and _muss_drehen():
		welche = "drehen"
		ist_bauch = false
		runden += 1
		richt = 1 if hang.y > 0.0 else -1
	_folge_los(welche)


func _folge_los(welche: String) -> void:
	folge = _fuer_hang() if ist_bauch else folgen[welche]
	if welche == "drehen" and kante >= grenze:
		folge = folge.map(func(q): return ["dreht sich von der Kante weg"] + (q as Array).slice(1))
	i = 0
	t = 0.0
	phase = folge[0][0]
	_merke_ziele()


func _muss_drehen() -> bool:
	"""on a slope he gets up best with his head uphill"""
	if runden >= RUNDEN or not folgen.has("drehen") or hang.length() < 5.0:
		return false
	return rad_to_deg(absf(atan2(hang.y, hang.x))) > (100.0 if hang.length() < 10.0 else 22.0)


# ---- Kante: wo und wie herum liegt er besser? -----------------------------------------------------------------------------------------
func _karte() -> void:
	"""starts a map of the heights around him, on a grid that lies still in the world; _feld() fills in what is asked for"""
	var c: Vector3 = m.com()
	k_mitte = c.y
	k_ort = Vector2i(roundi(c.x / RASTER) - KARTE_N, roundi(c.z / RASTER) - KARTE_N)
	k_roh.resize(KARTE_B * KARTE_B)
	k_roh.fill(INF)
	k_hoch.resize(KARTE_B * KARTE_B)
	k_hoch.fill(INF)


func _strahl_feld(o: int) -> float:
	if k_roh[o] == INF:
		var h := _boden_y(Vector3((k_ort.x + o / KARTE_B) * RASTER, k_mitte, (k_ort.y + o % KARTE_B) * RASTER))
		k_roh[o] = k_mitte - 1.0 if is_nan(h) else h
	return k_roh[o]


func _feld(o: int) -> float:
	"""height of one field; small stones are smoothed away (middle value of 3 × 3) - after a failed attempt they count too"""
	if k_hoch[o] == INF:
		var a := o / KARTE_B
		var b := o % KARTE_B
		if fehl > 0 or a == 0 or b == 0 or a == KARTE_B - 1 or b == KARTE_B - 1:
			k_hoch[o] = _strahl_feld(o)
		else:
			var q := []
			for d in [o - KARTE_B, o, o + KARTE_B]:
				q.append(_strahl_feld(d - 1))
				q.append(_strahl_feld(d))
				q.append(_strahl_feld(d + 1))
			q.sort()
			k_hoch[o] = q[4]
	return k_hoch[o]


func _platz(p: Vector3, x: Vector3) -> Vector3:
	"""the place he needs for getting up, pelvis at p, head towards x: (how far it is from a plane in m, slope along, slope across)"""
	var z := x.cross(Vector3.UP)
	var n := KARTE_B
	var hs := PackedFloat32Array()
	var su := 0.0
	var sx := 0.0
	var sz := 0.0
	var xx := 0.0
	var zz := 0.0
	for i in range(PLATZ_X):
		var u := (i - (PLATZ_X - 1) * 0.5) * 0.15
		for j in range(-2, 3):
			var w := j * 0.18
			var q := p + x * (PLATZ_MITTE + u) + z * w
			var fa := clampf(q.x / RASTER - k_ort.x, 0.0, n - 1.001)   # zwischen vier Feldern, damit ein Hang eben bleibt
			var fb := clampf(q.z / RASTER - k_ort.y, 0.0, n - 1.001)
			var a := int(fa)
			var b := int(fb)
			fa -= a
			fb -= b
			var o := a * n + b
			var h := lerpf(lerpf(_feld(o), _feld(o + 1), fb), lerpf(_feld(o + n), _feld(o + n + 1), fb), fa)
			hs.append(h)
			su += h
			sx += h * u
			sz += h * w
			xx += u * u
			zz += w * w
	su /= hs.size()
	sx /= xx
	sz /= zz
	var r := 0.0
	var k := 0
	for i in range(PLATZ_X):
		for j in range(-2, 3):
			var d := hs[k] - su - sx * (i - (PLATZ_X - 1) * 0.5) * 0.15 - sz * j * 0.18
			r += d * d
			k += 1
	return Vector3(sqrt(r / k), sx, sz)


func _zug_beginne() -> bool:
	"""is there enough even ground here? false = yes (or nothing helps): get up here; true = _zug_weiter() looks for the next move"""
	var x := flach(m.frame_of(m.rumpf).basis.y).normalized()
	var p: Vector3 = m.frame_of(m.becken).origin
	_karte()
	kante = _platz(p, x).x
	grenze = KANTE / (1.0 + minf(fehl, 2.0))
	if kante < grenze or runden >= RUNDEN_KANTE:
		return false
	# hat der letzte Zug nichts gebracht (er hängt fest), kommt jetzt der andere
	if zug_alt != "":
		gesperrt = "" if (rad_to_deg(x.angle_to(zug_x)) > 14.0 if zug_alt == "drehen" else flach(p - zug_p).length() > 0.15) else zug_alt
		nutzlos += int(gesperrt != "")
		if nutzlos > 2:                                        # kommt nicht vom Fleck: es hier versuchen
			return false
	zug_x = x
	zug_p = p
	zug_w = 1e9
	zug_neu = ""
	zug_neu_hin = Vector3.ZERO
	offen = []
	for i in range(-6, 7):
		for k in range(-8 if i == 0 else 0, 9):                # k < 0: rückwärts, zu den Füssen hin
			var art_k := _art_zug(i, k)
			if gesperrt == "" or art_k != gesperrt and art_k != "":
				offen.append([i, k])
	return true


func _art_zug(i: int, k: int) -> String:
	return "drehen" if i != 0 else ("kriechen" if k > 0 else ("kriechen_rueck" if k < 0 else ""))


func _zug_weiter() -> void:
	"""looks at the next few places; when all are done he makes the best move: «» = get up here, «drehen» (richt = side), «kriechen», «kriechen_rueck»"""
	for q0 in offen.slice(0, JE_SCHRITT):
		var i: int = q0[0]
		var k: int = q0[1]
		var y := zug_x.rotated(Vector3.UP, i * PI / 6.0)
		var wohin := -y if k < 0 else y
		var q := _platz(zug_p + y * k * 0.21, y)
		var schief := 0.0
		if Vector2(q.y, q.z).length() > 0.09:                  # Hang: Kopf lieber hangaufwärts
			schief = absf(atan2(q.z, q.y)) / PI
		var w := minf(q.x / grenze, 4.0) * 12.0 + schief * 10.0 + absf(i) * 30.0 / GRAD_RUNDE * 2.1 + absf(k) * 0.21 / WEG_RUNDE * 2.9
		if zug_alt != "" and wohin.dot(zug_hin) < 0.75:        # nicht hin und her: beim gewählten Weg bleiben
			w += 12.0
		if w < zug_w:
			zug_w = w
			zug_neu_hin = wohin
			zug_neu = _art_zug(i, k)
			richt = -1 if i > 0 else 1
	offen = offen.slice(JE_SCHRITT)
	if offen.is_empty():
		zug_alt = zug_neu
		zug_hin = zug_neu_hin
		_nach_zug(zug_neu)


func _fuer_hang() -> Array:
	"""the sequence for the slope along the body: between the ones for the flat ground and for 15° up or down"""
	var w: String = "bauch_auf" if hang.x > 0.0 else "bauch_ab"
	var a := clampf(absf(hang.x) / 15.0, 0.0, 1.0)
	if not folgen.has(w) or a < 0.12:
		return folgen["bauch"]
	var out := []
	for k in range(folgen["bauch"].size()):
		var A: Array = folgen["bauch"][k]
		var E: Array = folgen[w][k]
		var p := {}
		for q in A[4]:
			p[q] = lerpf(float(A[4][q]), float(E[4][q]), a)
		out.append([A[0], lerpf(A[1], E[1], a), lerpf(A[2], E[2], a), A[3], p])
	return out


func _folge() -> void:
	var q: Array = folge[i]
	if ist_bauch and i > 0 and lage() != "bauch" and absf(m.frame_of(m.rumpf).basis.z.y) > 0.8:
		_misslungen("seite_gekippt")
		return
	_ziele(q[4], clampf(t / float(q[1]), 0.0, 1.0))
	if q[3] and _bereit():
		_beginne_richten()
		return
	if t < float(q[1]) + float(q[2]):
		return
	i += 1
	t = 0.0
	_merke_ziele()
	if i < folge.size():
		phase = folge[i][0]
	elif folge == folgen.get("zurueck"):
		_beginne(true)
	elif ist_bauch:
		_misslungen("hocke_nicht_erreicht")
	elif m.frame_of(m.rumpf).basis.x.y < -0.7:                 # genügt: «macht die Arme frei» legt ihn flach
		_starte_folge("bauch")
	else:
		_misslungen("nicht_auf_bauch")


func _ziele(p: Dictionary, a: float) -> void:
	a = a * a * (3.0 - 2.0 * a)
	for k in p:
		var w := float(p[k])
		var kk: String = k
		var seiten := [-1, 1]
		if kk.ends_with("+") or kk.ends_with("-"):
			seiten = [richt if kk.ends_with("+") else -richt]
			kk = kk.left(-1)
		if kk in BEIDE:
			for s in seiten:
				_z(kk + ("l" if s < 0 else "r"), w * (-s if kk in SPIEGEL else 1), a)
		else:
			_z(kk, w * (richt if kk in ["tz", "ay"] else 1), a)


func _z(id: String, w: float, a: float) -> void:
	m.set_target(id, lerpf(von[id], w, a))


func _boden_y(p: Vector3) -> float:
	"""height of the ground under p (NAN: none within reach)"""
	var d: Dictionary = m.strahl(p + Vector3(0, 0.8, 0), p + Vector3(0, -1.5, 0))
	return d["position"].y if not d.is_empty() else NAN


func _miss_hang() -> void:
	"""slope of the ground (°) along the body (+ = rises towards the head) and across (+ = rises to the right)"""
	var x := flach(m.frame_of(m.rumpf).basis.y + m.frame_of(m.becken).basis.y).normalized()
	var z := x.cross(Vector3.UP)
	var c: Vector3 = m.com()
	hang = Vector2.ZERO
	for k in range(2):
		var d: Vector3 = [x * 0.6, z * 0.4][k]
		var h := _boden_y(c + d) - _boden_y(c - d)
		if not is_nan(h):
			hang[k] = clampf(rad_to_deg(atan2(h, d.length() * 2.0)), -20.0, 20.0)


func _sohle_auf(s: int) -> bool:
	"""the whole sole lies on the ground - whatever its slope"""
	if not m.fuss_kontakt(s) or m.fuss_xf(s).basis.y.y < 0.85:
		return false
	var tief := 1.0
	var hoch := -1.0
	for x in [-m.u("fuss_hinten") + 0.01, m.u("fuss_vorne") - 0.01]:
		for z in [-0.05, 0.05]:
			var p: Vector3 = m.fuss_xf(s) * Vector3(x, -m.u("fuss_hoehe"), z)
			var y := _boden_y(p)
			if is_nan(y):
				return false
			tief = minf(tief, p.y - y)
			hoch = maxf(hoch, p.y - y)
	return hoch < 0.032 or (hoch < 0.07 and hoch - tief < 0.04)   # auf Steinen liegt sie höher


func _bereit() -> bool:
	"""both soles flat on the ground and the capture point over them"""
	if not (_sohle_auf(-1) and _sohle_auf(1)):
		return false
	var o := [sohle(-1), sohle(1)]
	var c: Vector3 = m.com()
	var h: float = c.y - (o[0].y + o[1].y) * 0.5
	var xi := flach(c) + flach(m.com_tempo()) / sqrt(G / maxf(h, 0.3)) - flach(o[0] + o[1]) * 0.5
	return h > 0.35 and xi.length() < 0.08


# ---- Aufrichten ---------------------------------------------------------------------------------------------------------------
func _beginne_richten() -> void:
	art = "richten"
	phase = "richtet sich auf"
	t = 0.0
	ruhig = 0.0
	for s in [-1, 1]:
		m.bein[s]["art"] = "moment"
	var x: Vector3 = flach(m.frame_of(m.becken).basis.x)
	yaw = atan2(-x.z, x.x)
	hoehe = m.com().y - (sohle(-1).y + sohle(1).y) * 0.5
	for s in [-1, 1]:
		m.bein[s]["reib"] = 0.0
	_merke_ziele()


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func sohle(s: int) -> Vector3:
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func _in_sohle(s: int, q: Vector3, rand := 0.012) -> Vector3:
	"""the nearest point to q inside the sole of foot s (in its plane, also on a slope)"""
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := flach(q - o)
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + F.basis.x * clampf(d.dot(x), -lx, lx) + F.basis.z * clampf(d.dot(z), -lz, lz)


func _richten(dt: float) -> void:
	"""the legs give torques (balance as in the stand); the centre of mass rises to the standing height"""
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	var H := Basis(Vector3.UP, yaw)
	var boden := (sohle(-1).y + sohle(1).y) * 0.5
	var A := flach(sohle(-1))
	var B := flach(sohle(1))
	var mitte := (A + B) * 0.5
	var h := c.y - boden
	var w := sqrt(G / maxf(h, 0.3))
	var xi := flach(c) + flach(v) / w
	if (xi - mitte).length() < 0.10 and t > 0.2:
		hoehe = minf(h_voll, minf(hoehe + tempo * dt, h + 0.12))
	var auf := clampf((h - 0.45) / (h_voll - 0.45), 0.0, 1.0)
	for k in ["tz", "ay", "ah", "tk"]:
		_z(k, -25.0 * (1.0 - auf) if k == "tk" else 0.0, clampf(t / 0.8, 0, 1))
	for q in ["l", "r"]:
		_z("sk" + q, 60.0 * (1.0 - auf), clampf(t / 0.8, 0, 1))
		_z("sx" + q, 8.0, clampf(t / 0.8, 0, 1))
		_z("el" + q, 18.0, clampf(t / 0.8, 0, 1))
		_z("sz" + q, 0.0, clampf(t / 0.8, 0, 1))
	var neig := deg_to_rad(-45.0 * (1.0 - auf))
	var M: float = m.total_mass
	var fz := M * clampf(G + 60.0 * (hoehe - h) - 14.0 * v.y, 0.3 * G, 2.0 * G)
	var q := (H * Basis(Vector3.BACK, neig) * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = m.dreh_von(m.becken)
	var Mo := e * 700.0 - om * 70.0
	Mo = Vector3(clampf(Mo.x, -120, 120), clampf(e.y * 200.0 - om.y * 25.0, -30.0, 30.0), clampf(Mo.z, -120, 120))
	var pc := mitte + (xi - mitte) * 1.9
	var schub := Vector3(Mo.z, 0, -Mo.x) / fz
	var pt := pc + schub
	# Last nach der Lage des Punktes zwischen den Füssen
	var l := clampf((pt - A).dot(B - A) / maxf((B - A).length_squared(), 0.001), 0.02, 0.98)
	var last := {-1: 1.0 - l, 1: l}
	var ab := pt - (A * (1.0 - l) + B * l)
	var pf := {}
	var pi := Vector3.ZERO
	for s in [-1, 1]:
		pf[s] = _in_sohle(s, flach(sohle(s)) + ab)
		pi += flach(pf[s]) * float(last[s])
	var zuviel := pt - pi
	if zuviel.length() > 0.001:                       # Sohle zu kurz: zuerst Schwerpunkt fangen, der Rumpf gibt nach
		schub -= zuviel.limit_length(schub.length()) * 0.7
	var f := (flach(c) - (pi - schub)) * (fz / maxf(h, 0.3))
	f = f.limit_length(fz * 0.6)
	f.y = fz
	for s in [-1, 1]:
		_momente(s, f * float(last[s]), pf[s], Mo.y * float(last[s]))
	if h < 0.33 or (xi - mitte).length() > 0.45 or P.basis.y.y < 0.2 or t > 9.0:
		_misslungen("aufrichten_gekippt" if t <= 9.0 else "aufrichten_zu_lang")
		return
	ruhig = ruhig + dt if h > h_voll - 0.03 and v.length() < 0.06 and P.basis.y.y > 0.98 else 0.0
	if ruhig > 0.4:
		fertig = true
		phase = "steht"
		meldungen.append(str(versuch) + ":steht")
	info = {"xi": xi - mitte, "h": h, "neig": rad_to_deg(asin(clampf(P.basis.x.y, -1, 1)))}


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
		tau -= rel * 2.0
		var a := float(sv["angle"])                    # weicher Anschlag an den Gelenkgrenzen
		var o1 := float(sv["max"]) - (4.0 if k == 3 else 0.0)
		if a > o1:
			tau -= (a - o1) * 12.0
		elif a < float(sv["min"]):
			tau += (float(sv["min"]) - a) * 12.0
		L["tau"][k] = tau
