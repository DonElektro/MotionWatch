extends CanvasLayer
## «Frei erkunden», Hinweise (E1, Freigabe des Besitzers 24.12.2026): vor einer Kante «Hochklettern», vor einem Abgrund
## «Abseilen» - mit der eigenen Taste / dem Controller-Knopf (erkunden_tasten.gd). Der Hinweis ist selbst ein Knopf: antippen
## macht dasselbe (auf dem Handy gab es zum Abseilen bisher nur das Rucksack-Menü). Ein Kind von explore_person.gd («person»).
##   * Nur, wo man wirklich nicht einfach weitergehen kann: die Regeln von explore_person.gd (Welt.kante, sachen.abgrund), dazu
##     eine richtige Stufe / ein richtiger Absatz - an einem gewöhnlichen Hang kommt kein Hinweis.
##   * Ohne Seil im Rucksack: «Abseilen – dafür braucht es ein Seil».
##   * Abfragen nur alle 0,15 s (Lite 0,3 s) und nur, wenn die Figur steht oder geht (nicht im Wasser, in der Luft, beim Abseilen).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const Quality = preload("res://scripts/quality.gd")
const Ruhe = preload("res://scripts/erkunden_ruhe.gd")
const Steu = preload("res://scripts/roboter_steuerung.gd")

const STUFE_STEIL := 0.35            # m auf 0,25 m Weg: steiler als die Figur gehen kann (kit_figur.STEIL 1.25) = eine Kante
const ABSATZ := 1.6                  # m tiefer auf 1,3 m Weg: ein Abgrund, kein Hang

var person                           # explore_person.gd
var main
var art := ""                        # "" | klettern | abseilen | seil_fehlt
var knopf: Button
var _t := 0.0
var _fuer := []                      # [text, room]: the font size is chosen for these


func _ready() -> void:
	layer = 7
	process_priority = 98            # after the figure and its camera
	knopf = Button.new()
	knopf.name = "hinweis"
	knopf.focus_mode = Control.FOCUS_NONE
	knopf.custom_minimum_size = Vector2(120, 48)
	knopf.add_theme_font_size_override("font_size", 16)
	Ruhe.pille(knopf)
	knopf.pressed.connect(func(): person.wunsch("klettern"))
	knopf.visible = false
	add_child(knopf)


func _darf() -> bool:
	if person == null or not person.ok() or not bool(person.active) or person.ex == null or not bool(person.ex.on):
		return false
	if person.ruhig() or person.gehalten() or person.hund_steuert() or person.leisten_aus("hinweis"):
		return false
	if (person.gestalten != null and person.gestalten.offen) or (person.sachen != null and person.sachen.menu_offen()):
		return false
	if person.hang.haende or person.hang.rutscht or (person.hang.gesichert and person.hang.m > person.hang.HAENDE):
		return false                                         # auf einem Klettersteig oder beim Rutschen (Nr. sim-81)
	return person.haltung == "stehen" and person.wasser == "" and str(person.figur.zustand) == "boden" and person._abseil.is_empty()


func pruefen() -> String:
	"""what E would do here: "" | klettern | abseilen | seil_fehlt"""
	if not _darf():
		return ""
	if person.rand.gilt() and not person.rand.am_tor(person.actor.position).is_empty():
		return "reisen"
	var p: Vector3 = person.figur.pos()
	var fw: Vector3 = person.figur.vorne()
	var k: Dictionary = Welt.kante(main, p, float(person.actor.heading), person.kletter_hoehe())
	if not k.is_empty():
		var alt := p.y                                       # a real step on the way there, not a slope
		for dd in [0.2, 0.45, 0.7, 0.95, 1.2]:
			var q: Vector3 = p + fw * float(dd)
			var g: float = main.ground_y(q.x, q.z)
			if g - alt > STUFE_STEIL:
				return "klettern"
			alt = g
		return ""
	if person.sachen == null or person.sachen.abgrund().is_empty():
		return ""
	var r: Vector3 = p + fw * 1.3
	if p.y - float(main.ground_y(r.x, r.z)) < ABSATZ:
		return ""
	return "abseilen" if person.sachen.hat("seil") else "seil_fehlt"


func taste() -> String:
	"""the key / button in the own bindings; '' on a touch screen (one taps the hint)"""
	var ta = person.tasten
	match str(person.ex.device):
		"touch":
			return ""
		"pad":
			var b: Dictionary = (ta.prof()["pad"] as Dictionary).get("klettern", {})
			return Steu.pad_text(b, ta.ps_controller()) if not b.is_empty() else ""
	return ta.text_von("klettern")


func text() -> String:
	var s := ""
	match art:
		"klettern":
			s = T.t("Hochklettern")
		"reisen":
			s = T.t("Weiterreisen")
		"abseilen":
			s = T.t("Abseilen")
		"seil_fehlt":
			return T.t("Abseilen – dafür braucht es ein Seil")
	var ta := taste()
	return ta + " · " + s if ta != "" and s != "" else s


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 0.3 if Quality.lite() else 0.15
		art = pruefen()
	elif art != "" and not _darf():
		art = ""
	knopf.visible = art != ""
	if not knopf.visible:
		return
	knopf.text = text()
	knopf.modulate.a = 1.0 if art != "seil_fehlt" else 0.8
	var s: Vector2 = knopf.get_viewport_rect().size
	var quer: bool = person.touch != null and person.touch.quer()
	var platz: float = person.touch.mitte().size.x if quer else INF
	if _fuer != [knopf.text, platz]:                         # phone across: a little smaller when the text is longer than the room
		_fuer = [knopf.text, platz]
		for fs in [16, 14, 13, 12, 11]:
			knopf.add_theme_font_size_override("font_size", fs)
			if knopf.get_combined_minimum_size().x <= platz:
				break
	knopf.size = knopf.get_combined_minimum_size()
	knopf.position = Vector2(clampf((s.x - knopf.size.x) * 0.5, 4.0, maxf(4.0, s.x - knopf.size.x - 4.0)), s.y * 0.62)
	if quer:                                                 # phone across: between the edge buttons and the stick, below the compass
		var m: Rect2 = person.touch.mitte()
		knopf.position = Vector2(m.position.x + maxf(0.0, (m.size.x - knopf.size.x) * 0.5), m.position.y + 94.0)
	var c = person.camp
	if c != null and c.vorschau != "" and c._leiste.get_global_rect().intersects(Rect2(knopf.position, knopf.size)):
		knopf.visible = false                                 # (sim-34: it waits like the edge buttons while the bar of «Camp» needs the room)


func info() -> Dictionary:
	return {"art": art, "text": knopf.text if knopf.visible else "", "sichtbar": knopf.is_visible_in_tree(),
			"rect": [int(knopf.position.x), int(knopf.position.y), int(knopf.size.x), int(knopf.size.y)]}
