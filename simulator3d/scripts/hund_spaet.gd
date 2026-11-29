extends Node
## erkunden_hund.gd, nach den Figuren (Besitzer 29.11.2026): was der Hund im Maul trägt oder schleift, der Riemen am
## getragenen Rucksack und die Person, die er zieht - erst wenn die Figuren ihr Bild schon gerechnet haben.

var hund                              # erkunden_hund.gd


func _ready() -> void:
	process_priority = 92                              # nach hund_gang.gd (90), vor der Kamera (95)


func _process(dt: float) -> void:
	if hund != null and is_instance_valid(hund):
		hund.spaet(dt)
