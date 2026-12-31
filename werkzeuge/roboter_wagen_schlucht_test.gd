extends "roboter_wagen_hoehle_test.gd"
## CI: --fixed-fps 60
## Wanderwagen im Bergtal (Nr. robi-4): An der Hängebrücke Tüfelsschlund, 20 m tief, stürzt er in keiner Fahrart hinunter (der Belag trägt nur
## Figuren). Eigener Test, damit roboter_wagen_hoehle_test nicht zu lang wird; der Ablauf steht dort in _schlucht().


func _init() -> void:
	nur_schlucht = true
