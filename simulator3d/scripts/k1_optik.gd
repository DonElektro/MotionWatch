extends "res://scripts/tal_optik.gd"
## Kapitel 1 «Die Karte»: rund um die Hütte Alp Tschuggen stand im Kreis von 30 m kein Halm (bergtal._busy_pts). Jetzt Wiese mit Blumen bis
## an die Mauer, satteres Grün, am Morgen warmes Licht. Frei bleiben Hütte, Vorplatz mit Tür, Weg der Ankunft, Holzstapel, Kartenecke,
## MoveEye. Regen, bewölkt, Abend, Nacht und alles unter Dach behalten ihr Licht (tal_optik._process).


func werte() -> Dictionary:
	return {"ton": Vector3(0.6, 0.555, 0.46), "moos": 0.4, "dunkel": 1.2, "nacht": 1.5,
			"licht": {"sonne": 1.5, "umgebung": 1.12, "belichtung": 1.06, "dunst": 0.0009, "sonne_farbe": Color(1.0, 0.88, 0.68),
				"umgebung_farbe": Color(0.76, 0.79, 0.8), "dunst_farbe": Color(0.84, 0.85, 0.78)}}


func weit_mittel() -> float:
	return 30.0                                                 # (24.12.2026, HP: 36 m cost 12 % of the pictures/s on the meadow, 30 m 10 %)


func mitten() -> Array:
	return [[Vector2(51.0, 3.0), 190.0, 330.0]]


func _sq_strecke(a: Array, b: Array, r: float) -> Array:
	return [par.tal(a[0], a[1]), par.tal(b[0], b[1]), r]


func frei_liste() -> Array:
	var L := []
	for s in [-2.6, 0.0, 2.6]:                                  # the hut (9 × 7,5 m) with its plinth
		L.append(_sq_strecke([s, -3.8], [s, 3.8], 1.55))
	L.append(_sq_strecke([-4.9, -3.6], [-4.9, 3.2], 0.9))       # in front of the door and the bench
	var weg_: Array = par.daten.WEG                              # the way of the arrival, trodden
	for i in range(weg_.size() - 1):
		L.append(_sq_strecke(weg_[i], weg_[i + 1], 0.45))
	L.append(_sq_strecke([0.5, 5.4], [0.5, 6.8], 1.25))         # the wood pile and the corner of the map
	return L
