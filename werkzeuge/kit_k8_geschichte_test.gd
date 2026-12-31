extends "kit_k8_test.gd"
## CI: --fixed-fps 30
## Kapitel 8 ohne Bild, zweiter Teil: die Geschichte, Abschnitt für Abschnitt übersprungen und wirklich gespielt (alles steht in kit_k8_test.gd).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . --fixed-fps 30 -s "$PWD/../werkzeuge/kit_k8_geschichte_test.gd" -- --no-update --no-tour


func _initialize() -> void:
	ab_werk = "szenen,geschichte"
	super()
