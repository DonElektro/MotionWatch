extends "erkunden_touren_test.gd"
## Tagestouren, zweiter Teil: Gletschertour und Passwanderung von der echten Figur gelaufen (alles steht in erkunden_touren_test.gd).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/erkunden_touren_fern_test.gd" -- --no-update --no-tour


func _initialize() -> void:
	teile = ["gletscher", "pass"]
	super()
