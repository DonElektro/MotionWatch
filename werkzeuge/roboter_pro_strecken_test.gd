extends "roboter_pro_test.gd"
## CI: --fixed-fps 120
## Test «Roboter-Labor, Vierbeiner Pro», zweiter Teil: alle Strecken, Lücke, Block und Mauern (alles steht in roboter_pro_test.gd).
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_pro_strecken_test.gd"


func _initialize() -> void:
	teil = "strecken"
	super()
