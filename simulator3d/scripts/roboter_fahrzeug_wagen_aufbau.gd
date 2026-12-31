extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkte 3 bis 5): die Hülle für alles, was auf den Wagen kommt - Zelt (…_wagen_zelt.gd), Licht
## (…_wagen_licht.gd) und MoveEye auf dem Mast (…_wagen_mast.gd). Der Wagen hängt sie mit wenigen Zeilen ein (roboter_fahrzeug_wagen.gd):
##   var aufbau = AUFBAU.new(self) · vor_bau() / gebaut(bild) um build() · hingestellt() in place() · masse_teile() · schritt(dt) vor dem
##   Rechnen der Räder · watt() beim Strom · kippen() · fahrbereit() vor Ankuppeln, Feststellbremse lösen, Losfahren.
## Ab Werk ist alles aus und eingepackt: dann kommt keine Masse, keine Kraft und kein Watt dazu, der Wagen rechnet Zahl für Zahl wie vorher.
##
## Bedienfeld und /control: setze(name, wert) -> bool (false = abgelehnt, grund() sagt warum):
##   "zelt" 0 / 1 · "licht" aus / auto / ein · "camping" 0 / 1 · "mast" 0 / 1 (1.45 m) / 2 (2.10 m) · "mastbild" 0 / 1 ·
##   "schwenk" / "neige" (Grad) · "dunkel" 0 / 1 (Höhle, Nacht: für «auto»)
## Licht, Campinglicht, Mast und Mastbild stehen dazu in w.p (das Labor speichert sie), das Zelt nie.
## info() = alles auf einen Blick, grund() = der letzte Grund (deutscher Text, geht durch T.t; "" = keiner), fahrbereit() = nichts steht im Weg.

const ZELT = preload("res://scripts/roboter_fahrzeug_wagen_zelt.gd")
const LICHT = preload("res://scripts/roboter_fahrzeug_wagen_licht.gd")
const MAST = preload("res://scripts/roboter_fahrzeug_wagen_mast.gd")

const GRUENDE := {
	"mast_faehrt": "Mast: Zuerst anhalten.",
	"mast_kippt": "Mast: Der Wagen ist umgekippt.",
	"mast_platz": "Mast: Hier ist es zu niedrig.",
	"offen": "Das Zelt ist offen: Zuerst abbauen.",
	"unbekannt": "Das gibt es am Wagen nicht.",
}

var w
var zelt
var licht
var mast
var _grund := ""


func _init(wagen) -> void:
	w = wagen
	zelt = ZELT.new(wagen)
	licht = LICHT.new(wagen)
	mast = MAST.new(wagen)


# ---- Bedienung -----------------------------------------------------------------------------------------------------------------
func setze(name: String, wert) -> bool:
	_grund = ""
	match name:
		"zelt":
			var on := _an(wert)
			if on and not zelt.auf:
				var warum: String = zelt.pruefen()
				if warum != "":
					_grund = zelt.GRUENDE[warum]
					return false
			zelt.befehl(on)
		"licht":
			if not licht.setze(str(wert)):
				return _nein("unbekannt")
			w.p["licht"] = float(LICHT.ARTEN.find(licht.modus))
		"camping":
			licht.camping = _an(wert)
			w.p["camping"] = float(licht.camping)
		"dunkel":
			licht.dunkel = _an(wert)
		"mast":
			var s := clampi(int(str(wert).to_float()), 0, MAST.STUFEN.size() - 1)
			_grund = mast_frei(s)
			if _grund != "":
				return false
			if s != mast.stufe:
				mast.setze(s)
			w.p["mast"] = float(s)
		"mastbild":
			mast.bild_an = _an(wert)
			w.p["mastbild"] = float(mast.bild_an)
			mast.kamera_waehlen()
		"schwenk":
			mast.richten(str(wert).to_float(), mast.neige)
		"neige":
			mast.richten(mast.schwenk, str(wert).to_float())
		_:
			return _nein("unbekannt")
	return true


func mast_frei(s: int) -> String:
	"""warum der Mast jetzt nicht auf diese Stufe geht, "" = es geht"""
	if s == mast.stufe:
		return ""
	if w.gekippt:
		return GRUENDE["mast_kippt"]
	if absf(w.tempo) > 0.03 or absf(w.fig_v) > 0.03:
		return GRUENDE["mast_faehrt"]
	if s > 0 and w.chassis != null and not mast.hoch_genug(s):
		return GRUENDE["mast_platz"]
	return ""


static func _an(v) -> bool:
	return str(v).to_lower() in ["1", "1.0", "true", "ein", "an", "on"]


func _nein(k: String) -> bool:
	_grund = GRUENDE[k]
	return false


func grund() -> String:
	return _grund


func fahrbereit() -> bool:
	"""false, solange das Zelt nicht ganz eingepackt ist"""
	if zelt.zu():
		return true
	_grund = GRUENDE["offen"]
	return false


# ---- vom Wagen gerufen -----------------------------------------------------------------------------------------------------------
func vor_bau() -> void:
	zelt.einpacken()


func gebaut(bild: Node3D) -> void:
	zelt.bauen(w._deckel, bild)
	licht.bauen(bild)
	mast.gebaut(bild)
	_zeigen()


func hingestellt() -> void:
	"""neu hingestellt: das Zelt ist eingepackt (gerufen, bevor der Wagen gestellt wird: die Masse muss stimmen)"""
	licht.steht_neu()
	if zelt.zu():
		return
	zelt.einpacken()
	zelt._umbau()
	zelt.bild()


func masse_teile() -> Array:
	return zelt.masse_teile() + mast.masse_teile()


func schritt(dt: float) -> void:
	zelt.schritt(dt)
	licht.schritt(dt)
	mast.schritt(dt)
	_zeigen()


func _zeigen() -> void:
	licht.im_zelt = zelt.zelt > 0.6
	zelt.leuchtet(licht.camping_an())


func watt() -> float:
	return licht.watt() + mast.watt()


func kippen(c_w: Vector3) -> bool:
	"""true = die Stützen tragen mit, die Kipp-Reserve ist hier gerechnet"""
	if not zelt.traegt():
		return false
	zelt.kippen(c_w)
	return true


func info() -> Dictionary:
	return {"zelt": zelt.info(), "licht": licht.info(), "camping": licht.camping, "mast": mast.info(), "watt": watt(),
			"fahrbereit": zelt.zu(), "grund": _grund}
