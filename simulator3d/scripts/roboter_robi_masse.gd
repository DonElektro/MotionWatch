extends "res://scripts/roboter_masse.gd"
## Roboter-Labor «Robi», Grösse 2 × und 4 × (Nr. sim-67 / robi-1): der Stellvertreter des Modells für Gleichgewicht, Gang, Aufstehen und
## Anzeige. Wie roboter_masse.gd (Längen durch g, Zeit durch √g), dazu was nur Robi hat: Körper-Werte, Beine, Kräfte. Die Momente der
## Standbeine schreibt die Bewegung in den Massen des kleinen Robi, roboter_robi_modell.gd step() rechnet sie mit g⁴ um.

const TEILE_BEIN := ["hz", "hx", "hy", "kn", "fk", "fn"]

var bein: Dictionary:
	get: return w.bein
var becken: int:
	get: return w.becken
var rumpf: int:
	get: return w.rumpf
var hold: bool:
	get: return w.hold
var gesetzt: int:
	get: return w.gesetzt
var eigene_lage: bool:
	get: return w.eigene_lage
	set(v): w.eigene_lage = v
var total_mass: float:
	get: return float(w.total_mass) / pow(float(w.g), 3.0)


func schwere() -> float:
	return w.schwere()

func fuss_xf(s: int) -> Transform3D:
	return ein_xf(w.fuss_xf(s))

func fuss_kontakt(s: int) -> bool:
	return w.fuss_kontakt(s)

func huefte(s: int) -> Vector3:
	return ein(w.huefte(s))

func bein_ik(s: int, ziel: Transform3D) -> Array:
	return w.bein_ik(s, Transform3D(ziel.basis, ziel.origin * float(w.g)))

func stand_winkel() -> Dictionary:
	return w.stand_winkel()

func read_angles() -> void:
	w.read_angles()

func feet_on_ground() -> Array:
	return (w.feet_on_ground() as Array).map(func(q): return ein(q))

func com_tempo() -> Vector3:
	return (w.com_tempo() as Vector3) / sqrt(float(w.g))


# ---- ein Körper ----------------------------------------------------------------------------------------------------------------
func masse_von(bi: int) -> float:
	return float(w.masse_von(bi)) / pow(float(w.g), 3.0)

func mitte_von(bi: int) -> Vector3:
	return ein(w.mitte_von(bi))

func tempo_von(bi: int) -> Vector3:
	return (w.tempo_von(bi) as Vector3) / sqrt(float(w.g))

func dreh_von(bi: int) -> Vector3:
	return (w.dreh_von(bi) as Vector3) * sqrt(float(w.g))

func drall_von(bi: int) -> Vector3:                    # Trägheit g⁵, Drehzahl 1 / √g
	return (w.drall_von(bi) as Vector3) / pow(float(w.g), 4.5)

func kraft_auf(bi: int, f: Vector3) -> void:
	w.kraft_auf(bi, f * pow(float(w.g), 3.0))
