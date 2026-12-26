extends "sim_kacheln_k3_test.gd"
## Stil «Kacheln», Teil B, Block 4 und 5 (Nr. sim-35), Teil «K3c»: Pausenmenüs (Spiel am PC, Maggie, Hospiz, Karte des Grossvaters), Fundbuch.
## Was geprüft wird und wie man es startet: sim_kacheln_k3_test.gd.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_kacheln_k3c_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 60
## Ende: «Kacheln-K3c-Test OK» oder «SCRIPT ERROR: Kacheln-K3c-Test: …».


func teil() -> String:
	return "K3c"
