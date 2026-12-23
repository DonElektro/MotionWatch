extends RefCounted
## Kapitel 7 (Probestück): der Boden für das Spiel (gleiche Schnittstelle wie k6_boden.gd) – baut die Welt kit_k7_welt.gd VOR
## dem Parcours und gibt die Höhen dem Kit (bergtal.gy über boden_fn).

const G = preload("res://scripts/kit_k7_gelaende.gd")

var bt
var D
var welt = null
var echt = null


func _init(bt_, daten) -> void:
	bt = bt_
	D = daten


func hoehe(x: float, z: float):
	return G.hoehe(x, z) if G.nah(x, z) else null


func bauen(_holder: Node3D, _m, lite: bool) -> void:
	G.generate()
	welt = load("res://scripts/kit_k7_welt.gd").new()
	welt.bauen(bt, lite)


func aufraeumen() -> void:
	if welt != null and is_instance_valid(welt):
		welt.aufraeumen()
	welt = null


func info() -> Dictionary:
	return {"welt": welt.info() if welt != null and is_instance_valid(welt) else {}}
