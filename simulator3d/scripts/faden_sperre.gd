extends RefCounted
## EIN Hintergrund-Faden für alles, was Netze rechnet (Häuser, Fahrzeuge). Warum: in Godot 4.3 schreibt «for e in LISTE» auf einer festen
## Liste (const, auch [[1, 2], [3, 4]] mitten im Code) einen gemeinsamen Zwischenwert. Gehen zwei Fäden gleichzeitig durch dieselbe Liste,
## stimmt die Zählung nicht mehr, und das Programm stürzt ab (Nachweis: werkzeuge/faden_absturz.gd). Darum:
##   los(art, arbeit)   startet, wenn gerade niemand rechnet, und gibt eine Nummer zurück; sonst -1 (später wieder fragen)
##   fertig(nr)         ist diese Arbeit erledigt? (wartet nicht)
##   warten(nr)         auf diese Arbeit warten (Szene weg, Programm zu)
##   haupt(art)         ruft der Hauptfaden auf, BEVOR er selbst mit den Listen dieser Art rechnet: wartet auf einen laufenden Faden dieser Art
##   baut(art)          rechnet gerade ein Faden dieser Art? (dann lieber ein andermal, statt zu warten)
## Nur vom Hauptfaden aufrufen.

static var _nr := -1
static var _art := ""


static func los(art: String, arbeit: Callable) -> int:
	_abholen()
	if _nr >= 0:
		return -1
	_art = art
	_nr = WorkerThreadPool.add_task(arbeit, false, art)
	return _nr


static func fertig(nr: int) -> bool:
	_abholen()
	return nr != _nr


static func warten(nr: int) -> void:
	if nr >= 0 and nr == _nr:
		WorkerThreadPool.wait_for_task_completion(_nr)
		_nr = -1


static func haupt(art: String) -> void:
	if _art == art:
		warten(_nr)


static func baut(art: String) -> bool:
	_abholen()
	return _nr >= 0 and _art == art


static func _abholen() -> void:
	if _nr >= 0 and WorkerThreadPool.is_task_completed(_nr):
		warten(_nr)
