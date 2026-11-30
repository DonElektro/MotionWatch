extends "kit_k6_test.gd"
## Kapitel 6 «Das versteckte Tal», Abschnitte 3 und 4 (eigener CI-Job: das ganze Kapitel dauert länger als ein Job darf).
## Ablauf, Prüfungen und Aufruf wie werkzeuge/kit_k6_test.gd (dort auch der ganze Lauf: TEST_K6_GANZ=1).


func _init() -> void:
	super()
	von = 3
	bis = 4
