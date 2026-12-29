extends RefCounted
## Nr. sim-62: welche Anzeige beim Gamen gerade nötig ist («Anzeigen»: Automatisch, Immer, Aus; Einstellung spiel_anzeigen).
## was:  ziel | kompass | uhr | aufgaben | auge | blinki | hund | schutz | titel | bilder | tasten
## lage: {"wert": Text, "steht": bool, "wichtig": bool}
## Ausserhalb von «Gamen» immer true: Anzeige wie bisher. Einmal je Bild fragen, nichts selbst dazu verstecken.
## Automatisch: da nach einem neuen Wert (DAUER), nach der Pause und nach STILL Sekunden Stillstand («steht»), sonst weg.
##   uhr        geht mit dem Kompass (ihr eigener Wert zählt nicht: er ändert sich jede Minute)
##   auge       3 s nach jedem Wechsel; «sieht dich» = wichtig
##   blinki, hund, schutz, bilder   nur mit einem Wert (Satz, Tasten, Schutzding, Bewegung), solange er da ist
##   aufgaben, tasten   nur bei «Immer» (das nächste Ziel zeigt «ziel», die Tasten stehen in der Pause)
## «Aus»: nur was «wichtig» ist. Untertitel, Alarm und Touch-Knöpfe fragen hier nicht, sie bleiben.

const STUFEN := ["auto", "immer", "aus"]
const DAUER := 8.0
const DAUER_AUGE := 3.0
const STILL := 3.0
const WEG := 2.0                        # so lange nicht gefragt = ein anderes Spiel, alles beginnt neu

static var _z := {}                     # was -> {wert, neu, still, gefragt}
static var _pause := -100.0
static var zeit_test := -1.0            # Tests: die Uhr in Sekunden (−1 = die echte)


static func _jetzt() -> float:
	return zeit_test if zeit_test >= 0.0 else Time.get_ticks_msec() / 1000.0


static func stufe(main) -> String:
	return main.spiel_anzeigen if main.spiel_anzeigen in STUFEN else "auto"


static func nach_pause() -> void:
	"""die Pause ist zu: kurz wieder alles, was man gerade braucht"""
	_pause = _jetzt()


static func an(main, was: String, lage := {}) -> bool:
	if main.gamen == null or not main.gamen.an() or bool(lage.get("wichtig", false)):
		return true
	match stufe(main):
		"immer":
			return true
		"aus":
			return false
	var wert := str(lage.get("wert", ""))
	match was:
		"aufgaben", "tasten":
			return false
		"blinki", "hund", "schutz", "bilder":
			return wert != ""
	var t := _jetzt()
	var z: Dictionary = _z.get(was, {})
	if z.is_empty() or t - float(z["gefragt"]) > WEG or t < float(z["gefragt"]):
		z = {"wert": wert, "neu": t, "still": -1.0, "gefragt": t}
		_z[was] = z
	z["gefragt"] = t
	if wert != str(z["wert"]):
		z["wert"] = wert
		if was != "uhr":
			z["neu"] = t
	var dauer := DAUER_AUGE if was == "auge" else DAUER
	if t - float(z["neu"]) < dauer or (t >= _pause and t - _pause < dauer):
		return true
	if not bool(lage.get("steht", false)) or was == "auge":
		z["still"] = -1.0
		return false
	if float(z["still"]) < 0.0:
		z["still"] = t
	return t - float(z["still"]) >= STILL
