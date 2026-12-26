extends "sim_kacheln_k3_test.gd"
## Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35), Teil «K3b»: Roboter-Labor, Figur gestalten, Rucksack, Tagestouren.
## Was geprüft wird und wie man es startet: sim_kacheln_k3_test.gd.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k3b_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 60
## Ende: «Kacheln-K3b-Test OK» oder «SCRIPT ERROR: Kacheln-K3b-Test: …».


func teil() -> String:
	return "K3b"
