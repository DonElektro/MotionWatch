extends "hospiz_wege_test.gd"
## Test «Das Hospiz» – selbst gehen und öffnen, zweiter Teil: Wandkasten, durch das Hospiz, leichte Fassung (alles steht in hospiz_wege_test.gd).
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/hospiz_wege_haus_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 30


func _init() -> void:
	teile = ["kasten", "hospiz", "lite"]
	super()
