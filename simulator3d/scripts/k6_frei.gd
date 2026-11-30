extends Node
## «Frei erkunden» nach Kapitel 6 (Spielstand k6_tal_frei): das versteckte Tal bleibt geheim – nie auf der Karte, kein
## Schnellreisen, kein Startpunkt. Nur wer im Bergtal selbst zur Kristallkluft am Tschingelspitz geht (Westflanke, um
## −852 / 490), findet es: dann baut dieses Skript die Kammer (kit_kammer.gd, H5, ohne Abschlusswand und Mauer) und die Welt
## des Tals (kit_k6_welt.gd, H6W) mit dem Gang – man geht hinten durch den Spalt hinaus. Beim Ende des Erkundens, bei einer
## anderen Szene oder weit weg ist alles wieder weg (der Kartenrand wie immer).
## Ein Kind von explore.gd (einmal angelegt); prüft zweimal pro Sekunde.

const SS = preload("res://scripts/spielstand.gd")
const T = preload("res://scripts/i18n.gd")
const WELT := "res://scripts/kit_k6_welt.gd"
const KAMMER := "res://scripts/kit_kammer.gd"
const KLUFT := Vector2(-852.0, 490.0)
const NAH := 28.0                      # m: so nah an der Kluft wird das Tal gebaut
const WEIT := 1600.0                   # m: so weit weg (und nicht im Tal) wird es wieder abgebaut

var main
var welt = null
var kammer = null
var _par = null
var _t := 0.0


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or main == null:
		return
	_t = 0.5
	var ex = main.get("explore")
	var bt = main.scenes.data.get("bergtal", null) if main.get("scenes") != null else null
	var kit = main.get("kit")
	var aktiv: bool = ex != null and bool(ex.on) and main.scene == "bergtal" and bt != null and not (kit != null and bool(kit.get("running")))
	if not aktiv:
		abbauen()
		return
	var w = main.walker_pos()
	if w == null:
		return
	var p: Vector3 = bt.V(w)
	var d := Vector2(p.x, p.z).distance_to(KLUFT)
	if welt == null:
		if d < NAH and bool(SS.setting("k6_tal_frei", false)) and ResourceLoader.exists(WELT):
			_bauen(bt)
	elif d > WEIT and p.x > -1024.0:
		abbauen()


func _bauen(bt) -> void:
	welt = load(WELT).new()
	welt.bauen(bt)
	if ResourceLoader.exists(KAMMER):
		_par = load("res://scripts/kit_parcours.gd").new()   # (only its helpers: node, part, fels - no course)
		if _par.binden(main, load("res://scripts/kit_k6_daten.gd")):
			bt.s.root.add_child(_par)
			kammer = load(KAMMER).new()
			kammer.bauen(_par, main, {"gang_ende": false, "sperre": false, "mauer": false})
			if kammer.has_method("gang_licht"):
				kammer.gang_licht(true)
	main.start_info = T.t("Ein kühler Luftzug kommt aus der Kluft …")


func abbauen() -> void:
	if welt != null and is_instance_valid(welt):
		welt.aufraeumen()
	welt = null
	kammer = null
	if _par != null and is_instance_valid(_par):
		_par.aufraeumen()
		_par.queue_free()
	_par = null


func info() -> Dictionary:
	return {"frei": bool(SS.setting("k6_tal_frei", false)), "gebaut": welt != null}
