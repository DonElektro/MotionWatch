extends "kit_k6_test.gd"
## Kapitel 6 «Das versteckte Tal», Abschnitt 3 (eigener CI-Job: das ganze Kapitel dauert länger als ein Job darf).
## Ablauf, Prüfungen und Aufruf wie werkzeuge/kit_k6_test.gd (dort auch der ganze Lauf: TEST_K6_GANZ=1).


func _init() -> void:
	super()
	von = 3
	bis = 3
# Vorlauf Sim 3.134.0: ausdruecklich mitlaufen lassen (nur auf vor-sim-3134)
