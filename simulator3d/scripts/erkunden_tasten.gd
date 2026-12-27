extends Node
## «Frei erkunden»: Tastenbelegung frei wählbar (Besitzer 29.11.2026, Fragebogen 09:07). Ein Kind von explore_person.gd
## («person»). Profile, «Taste drücken …», Achsen umkehren, Totzone, Doppelbelegung und «Standard wiederherstellen» kommen
## aus dem Roboter-Labor (roboter_steuerung.gd, dieselbe Komponente mit anderen Aktionen); gespeichert in
## user://erkunden_tasten.json. Fenster: Knopf «Belegung …» oben in der Erkunden-Leiste (explore.gd) oder belegung(true).
##   * Gruppen: «Allgemein» und «Gehen» / «Ausrüstung» gelten als Person und als Hund, «Als Person» nur beim Steuern der
##     Person, «Als Hund» nur beim Steuern des Hundes - dieselbe Taste in «Als Person» und «Als Hund» ist darum nicht doppelt.
##   * Trick-Rad (Art «rad»): halten (≥ 0.3 s) = das Rad, kurz tippen = die Aktion mit derselben Taste (Standard: T kurz =
##     Hund-Leiste ein / aus, Controller L3 kurz = Person ⇄ Hund, als Hund ✚ → kurz = Festbeissen). Gewollt, nicht «doppelt».
##   * Bedienfeld (F2) und TV-Modus (F3): die früheren H / T des Simulators, die beim Erkunden H / T des Hundes verdrängt haben.
##   * Kamera (29.11.2026, 14:13): «Kamera drehen / neigen» ist ab Werk leer (Maus, R1 + rechter Stick wie bisher; der linke
##     Stick dreht den Kopf von MoveEye). Vorlage «Kamera links» im Fenster: ein eigenes Profil, der linke Stick führt die
##     Kamera (dann dreht er den Kopf von MoveEye beim Erkunden als Figur nicht mehr - padmap.gd fragt kamera_auf_stick()).
##   * Gehen: W A S D / Shift (die Pfeiltasten fahren wie bisher dazu); der Controller-Stick bleibt der eine Stick von padmap.gd.
##   * Feste Tasten (nicht belegbar): Esc (schliessen / Erkunden beenden), Pos1, Bild ↑ / ↓, J (Mitspieler), F1 (Hilfe), Tab (Camp);
##     Zweittasten F (= Klettern) und Ziffernblock + / − (= Zoom), solange sie in der Belegung frei sind.
## PS5-Standard (Besitzer 29.11.2026, 18:10): «Standard» folgt den üblichen PS5-Third-Person-Regeln (linker Stick gehen,
##   rechter Stick Kamera, L3 sprinten (an bis zum Anhalten), R3 Ansicht, ✕ springen, ○ ducken (Hund: Platz), □ Aktion /
##   klettern, △ Person ⇄ Hund, R2 werfen (Hund: festbeissen), L2 tippen Feldstecher, L2 halten + rechter Stick = Kopf von
##   MoveEye, L1 halten Trick-Rad, R1 Spielzeug wechseln (Hund: Sitz), Steuerkreuz ↑ Lampe → Rucksack ↓ Nachtsicht ← Ort
##   merken, Touchpad drücken = Karte, Options = Menü (padmap.gd)). Die frühere Belegung bleibt als Profil «Klassisch
##   (bisher)». Gilt beim Erkunden als Person / Hund, im Mover (padmap.gd: Sticks, △ = zur Person, ✚ ↑ / ↓ = Höhe der
##   Kamera) und in den Kapiteln (kit_abenteuer.gd). Eine Aktion «Als Person» / «Als Hund» geht einer allgemeinen mit
##   derselben Belegung vor (R2: werfen / festbeissen) - das gilt nicht als doppelt.
## Steuerbefehl {"action": "explore", "tasten": {"profil": name, "neu": name, "belege": [aktion, "taste" | "pad", wert],
##   "standard": true, "loeschen": true, "fenster": bool, "druecken": aktion}} - Zustand unter «person» → «tasten».

const Pads = preload("res://scripts/pads.gd")   # die eine Controller-Liste, ohne SpaceMouse
const Steu = preload("res://scripts/roboter_steuerung.gd")
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const WEB_PAD := 99                   # padmap.WEB: der Controller im Browser (hat keine Godot-Knöpfe)
const DATEI := "user://erkunden_tasten.json"
const HALTEN_T := 0.3                 # s: so lange halten = Trick-Rad (wie erkunden_hund.gd)
# [id, Name, Art (halten | druck | rad), Gruppe]
const AKTIONEN := [
	["wechsel", "Person ⇄ Hund", "druck", "allgemein"], ["rad", "Trick-Rad (halten)", "rad", "allgemein"],
	["leiste", "Hund-Leiste ein / aus", "druck", "allgemein"], ["werfen", "Spielzeug werfen", "druck", "allgemein"],
	["panel", "Bedienfeld ein / aus", "druck", "allgemein"], ["tv", "TV-Modus ein / aus", "druck", "allgemein"],
	["ansicht", "Ansicht wechseln", "druck", "allgemein"], ["fotomodus", "Fotomodus", "druck", "allgemein"],
	["gestalten", "Figur gestalten", "druck", "allgemein"], ["umsteigen", "Zurück in den Mover", "druck", "allgemein"],
	["kam_links", "Kamera nach links drehen", "halten", "allgemein"], ["kam_rechts", "Kamera nach rechts drehen", "halten", "allgemein"],
	["kam_hoch", "Kamera nach oben neigen", "halten", "allgemein"], ["kam_runter", "Kamera nach unten neigen", "halten", "allgemein"],
	["karte", "Karte", "druck", "allgemein"], ["spielzeug", "Spielzeug wechseln", "druck", "allgemein"],
	["vor", "Vorwärts", "halten", "gehen"], ["zurueck", "Rückwärts", "halten", "gehen"], ["links", "Links", "halten", "gehen"],
	["rechts", "Rechts", "halten", "gehen"], ["rennen", "Rennen (halten)", "halten", "gehen"],
	["sprung", "Springen", "druck", "gehen"], ["klettern", "Klettern / abseilen", "druck", "gehen"],
	["sitzen", "Hinsetzen (Hund: Sitz)", "druck", "gehen"],
	["haltung", "Haltung: stehen → geduckt → kriechen", "druck", "person"], ["liegen", "Hinlegen", "druck", "person"],
	["feldstecher", "Feldstecher", "druck", "person"], ["p_beissen", "Hund: Festbeissen", "druck", "person"],
	["h_platz", "Platz", "druck", "hund"], ["h_schnueffeln", "Schnüffeln", "druck", "hund"], ["h_bellen", "Bellen", "druck", "hund"],
	["h_beissen", "Festbeissen", "druck", "hund"], ["h_rad", "Trick-Rad (2. Belegung)", "rad", "hund"],
	["h_sitz", "Sitz", "druck", "hund"],
	["lampe", "Stirnlampe", "druck", "ausruestung"], ["rucksack", "Rucksack-Menü", "druck", "ausruestung"],
	["ort", "Ort merken", "druck", "ausruestung"], ["uhr_zurueck", "Uhr zurück", "druck", "ausruestung"],
	["uhr_vor", "Uhr vor", "druck", "ausruestung"], ["nacht", "Nachtsicht (Feldstecher)", "druck", "ausruestung"],
	["zoom_rein", "Zoom + (Feldstecher)", "druck", "ausruestung"], ["zoom_raus", "Zoom − (Feldstecher)", "druck", "ausruestung"]]
const GRUPPEN := {"allgemein": "Allgemein (Person und Hund)", "gehen": "Gehen (Person und Hund)", "person": "Als Person",
		"hund": "Als Hund", "ausruestung": "Ausrüstung (Person und Hund)"}
const KONTEXT := {"allgemein": "alle", "gehen": "alle", "ausruestung": "alle", "person": "person", "hund": "hund"}
# padmap.gd names of the controller buttons (the browser controller too)
const GB_NAME := {JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_LEFT_SHOULDER: "l1",
		JOY_BUTTON_RIGHT_SHOULDER: "r1", JOY_BUTTON_BACK: "select", JOY_BUTTON_START: "start", JOY_BUTTON_LEFT_STICK: "l3",
		JOY_BUTTON_RIGHT_STICK: "r3", JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left",
		JOY_BUTTON_DPAD_RIGHT: "right"}

var person                            # explore_person.gd
var main
var steu                              # roboter_steuerung.gd: Profile und das Fenster «Belegung»
var win: Control                      # (für steu: dort liegt das Fenster)
var _layer: CanvasLayer
var _pad_vor := {}                    # Belegung (bind_key) -> gedrückt im letzten Bild
var _rad_von := ""                    # die Belegung, die das Trick-Rad gerade hält
var _rad_kurz := []                   # Aktionen für ein kurzes Tippen dieser Belegung
var letzte := ""                      # zuletzt ausgelöste Aktion (Tests, Anzeige)
var sprint := false                   # L3 (PS5): sprinten an, bis man anhält
var _still_t := 0.0
var trigger_fahren := false            # ein Fahrzeug wird gesteuert (hoehle_labor.gd): R2 / L2 sind Gas und Bremse, sonst nichts
var _l2 := {}                         # L2 (PS5): {t0, stick} - tippen = Feldstecher, halten + rechter Stick = Kopf von MoveEye
var aktion_haken: Array = []          # [Callable(id) -> bool] (Liste statt Hülle, 20.12.2026 Höhle): true = die Aktion ist dort erledigt


func _ready() -> void:
	preload("res://scripts/web.gd")._symbols()          # ✕ ○ □ △ ✚ auch ohne Systemschrift (Handy, Web, Linux): schrift/symbole.ttf
	_layer = CanvasLayer.new()
	_layer.layer = 25                   # (über dem grünen Stick und den Leisten)
	add_child(_layer)
	win = Control.new()
	win.set_anchors_preset(Control.PRESET_FULL_RECT)
	win.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(win)
	steu = steu_neu()
	steu.lab = self
	steu.gruppen = GRUPPEN
	steu.map_titel = "Belegung beim Erkunden: Tastatur und Controller"
	steu.vorlagen = {"Kamera links": kamera_links}
	steu.map_fuss = "Trick-Rad: halten = das Rad, kurz tippen = die Aktion mit derselben Taste (Standard: T kurz = Hund-Leiste, L3 kurz = Person ⇄ Hund, als Hund ✚ → kurz = Festbeissen). Gehen mit dem Controller: der Stick. Fest: Esc, J, Pos1, Bild ↑ / ↓, F1, Tab; F = Klettern und Ziffernblock + / − = Zoom, solange frei. Controller A / B / X / Y, Start, Select, R1, R2 haben schon Aufgaben für MoveEye."



static func steu_neu():
	"""die Profile dieser Belegung (geladen) - auch für die Kapitel des Abenteuers (kit_abenteuer.gd: Person ⇄ Maggie)"""
	var s = Steu.new()
	s.akt_liste = AKTIONEN
	s.datei = DATEI
	s.std_cb = standard
	s.paar_ok_cb = paar_ok
	s.laden()
	if not s.profile.has(KLASSISCH):                 # die alte Belegung bleibt als Profil (aktiv bleibt, was man gewählt hat)
		s.profile[KLASSISCH] = Steu._sauber(klassisch(), standard())
		s.speichern()
	return s


const KLASSISCH := "Klassisch (bisher)"
const L2_ACHSE := JOY_AXIS_TRIGGER_LEFT
const TOUCHPAD := JOY_BUTTON_TOUCHPAD


static func _tasten() -> Dictionary:
	return {"wechsel": KEY_H, "rad": KEY_T, "leiste": KEY_T, "werfen": KEY_Q, "panel": KEY_F2, "tv": KEY_F3,
			"ansicht": KEY_V, "fotomodus": KEY_P, "gestalten": KEY_I, "umsteigen": KEY_U,
			"vor": KEY_W, "zurueck": KEY_S, "links": KEY_A, "rechts": KEY_D, "rennen": KEY_SHIFT, "sprung": KEY_SPACE,
			"klettern": KEY_E, "sitzen": KEY_X, "haltung": KEY_C, "liegen": KEY_Z, "feldstecher": KEY_B, "p_beissen": KEY_G,
			"h_platz": KEY_Z, "h_schnueffeln": KEY_C, "h_bellen": KEY_B, "h_beissen": KEY_G,
			"lampe": KEY_L, "rucksack": KEY_R, "ort": KEY_O, "uhr_zurueck": KEY_COMMA, "uhr_vor": KEY_PERIOD, "nacht": KEY_N,
			"zoom_rein": KEY_PLUS, "zoom_raus": KEY_MINUS}


static func standard() -> Dictionary:
	"""PS5-Standard (29.11.2026, 18:10): Tastatur wie bisher, der Controller nach den üblichen PS5-Third-Person-Regeln"""
	return {"tasten": _tasten(),
		"pad": {"vor": Steu._ax(JOY_AXIS_LEFT_Y, -1), "zurueck": Steu._ax(JOY_AXIS_LEFT_Y, 1), "links": Steu._ax(JOY_AXIS_LEFT_X, -1),
			"rechts": Steu._ax(JOY_AXIS_LEFT_X, 1), "rennen": Steu._bt(JOY_BUTTON_LEFT_STICK), "ansicht": Steu._bt(JOY_BUTTON_RIGHT_STICK),
			"kam_links": Steu._ax(JOY_AXIS_RIGHT_X, -1), "kam_rechts": Steu._ax(JOY_AXIS_RIGHT_X, 1),
			"kam_hoch": Steu._ax(JOY_AXIS_RIGHT_Y, -1), "kam_runter": Steu._ax(JOY_AXIS_RIGHT_Y, 1),
			"sprung": Steu._bt(JOY_BUTTON_A), "haltung": Steu._bt(JOY_BUTTON_B), "h_platz": Steu._bt(JOY_BUTTON_B),
			"klettern": Steu._bt(JOY_BUTTON_X), "wechsel": Steu._bt(JOY_BUTTON_Y),
			"werfen": Steu._ax(JOY_AXIS_TRIGGER_RIGHT, 1), "h_beissen": Steu._ax(JOY_AXIS_TRIGGER_RIGHT, 1),
			"feldstecher": Steu._ax(L2_ACHSE, 1), "rad": Steu._bt(JOY_BUTTON_LEFT_SHOULDER),
			"spielzeug": Steu._bt(JOY_BUTTON_RIGHT_SHOULDER), "h_sitz": Steu._bt(JOY_BUTTON_RIGHT_SHOULDER),
			"lampe": Steu._bt(JOY_BUTTON_DPAD_UP), "rucksack": Steu._bt(JOY_BUTTON_DPAD_RIGHT), "nacht": Steu._bt(JOY_BUTTON_DPAD_DOWN),
			"ort": Steu._bt(JOY_BUTTON_DPAD_LEFT), "karte": Steu._bt(TOUCHPAD)},
		"umkehren": [], "totzone": 0.15}


static func klassisch() -> Dictionary:
	"""die Belegung bis 29.11.2026 (Profil «Klassisch (bisher)»): Sticks und Knöpfe des Simulators (padmap.gd), dazu ✚ / L3"""
	return {"tasten": {"wechsel": KEY_H, "rad": KEY_T, "leiste": KEY_T, "werfen": KEY_Q, "panel": KEY_F2, "tv": KEY_F3,
			"ansicht": KEY_V, "fotomodus": KEY_P, "gestalten": KEY_I, "umsteigen": KEY_U,
			"vor": KEY_W, "zurueck": KEY_S, "links": KEY_A, "rechts": KEY_D, "rennen": KEY_SHIFT, "sprung": KEY_SPACE,
			"klettern": KEY_E, "sitzen": KEY_X, "haltung": KEY_C, "liegen": KEY_Z, "feldstecher": KEY_B, "p_beissen": KEY_G,
			"h_platz": KEY_Z, "h_schnueffeln": KEY_C, "h_bellen": KEY_B, "h_beissen": KEY_G,
			"lampe": KEY_L, "rucksack": KEY_R, "ort": KEY_O, "uhr_zurueck": KEY_COMMA, "uhr_vor": KEY_PERIOD, "nacht": KEY_N,
			"zoom_rein": KEY_PLUS, "zoom_raus": KEY_MINUS},
		"pad": {"wechsel": Steu._bt(JOY_BUTTON_LEFT_STICK), "rad": Steu._bt(JOY_BUTTON_LEFT_STICK),
			"sprung": Steu._bt(JOY_BUTTON_DPAD_UP), "sitzen": Steu._bt(JOY_BUTTON_DPAD_LEFT),
			"haltung": Steu._bt(JOY_BUTTON_DPAD_DOWN), "liegen": Steu._bt(JOY_BUTTON_DPAD_RIGHT),
			"h_platz": Steu._bt(JOY_BUTTON_DPAD_DOWN), "h_beissen": Steu._bt(JOY_BUTTON_DPAD_RIGHT),
			"h_rad": Steu._bt(JOY_BUTTON_DPAD_RIGHT)},
		"umkehren": [], "totzone": 0.15}


# ---- Aktionen und Kontext --------------------------------------------------------------------------------------------------
static func eintrag(id: String) -> Array:
	for a in AKTIONEN:
		if a[0] == id:
			return a
	return []


static func kontext_von(id: String) -> String:
	var a := eintrag(id)
	return str(KONTEXT.get(str(a[3]), "alle")) if not a.is_empty() else "alle"


static func art_von(id: String) -> String:
	var a := eintrag(id)
	return str(a[2]) if not a.is_empty() else ""


static func paar_ok(a: String, b: String) -> bool:
	"""dieselbe Belegung für a und b ist gewollt: nie zugleich gültig (Person / Hund) oder Trick-Rad + kurz tippen"""
	var ka := kontext_von(a)
	var kb := kontext_von(b)
	if ka != kb:
		return true                                   # Person / Hund für sich, und «Als …» geht «allgemein» vor (gewollt)
	var ra := art_von(a) == "rad"
	var rb := art_von(b) == "rad"
	return ra != rb and (art_von(a) == "druck" or art_von(b) == "druck")


func kontext() -> String:
	return "hund" if person != null and person.hund_steuert() else "person"


func gilt(id: String) -> bool:
	var k := kontext_von(id)
	return k == "alle" or k == kontext()


func prof() -> Dictionary:
	return steu.prof()


func taste_von(id: String) -> int:
	return int((prof()["tasten"] as Dictionary).get(id, 0))


func text_von(id: String) -> String:
	"""die Taste einer Aktion als Text (für Hinweise: «H · …»), leer = keine"""
	var k := taste_von(id)
	return Steu.taste_text(k) if k != 0 else ""


func _treffer(bk: String) -> Array:
	"""die jetzt gültigen Aktionen mit dieser Belegung (Taste «k…» oder Controller «b…» / «a…»)"""
	var out := []
	var p := prof()
	for a in AKTIONEN:
		var id: String = a[0]
		if not gilt(id):
			continue
		var k := int((p["tasten"] as Dictionary).get(id, 0))
		var pb: Dictionary = (p["pad"] as Dictionary).get(id, {})
		if (k != 0 and "k%d" % k == bk) or (not pb.is_empty() and Steu.bind_key(pb) == bk):
			out.append(id)
	var eigen := out.filter(func(i): return kontext_von(str(i)) != "alle" and art_von(str(i)) == "druck")
	if not eigen.is_empty():                          # «Als Person» / «Als Hund» geht vor (PS5: R2 werfen / festbeissen)
		out = out.filter(func(i): return kontext_von(str(i)) != "alle" or art_von(str(i)) != "druck")
	return out


# ---- Eingaben ---------------------------------------------------------------------------------------------------------------
func kamera_links() -> void:
	"""Vorlage «Kamera links»: ein eigenes Profil (Kopie des aktiven), der linke Stick dreht / neigt die Kamera"""
	steu.neues_profil(T.t("Kamera links"))
	var p: Dictionary = steu.profile[steu.aktiv]
	p["pad"]["kam_links"] = Steu._ax(JOY_AXIS_LEFT_X, -1)
	p["pad"]["kam_rechts"] = Steu._ax(JOY_AXIS_LEFT_X, 1)
	p["pad"]["kam_hoch"] = Steu._ax(JOY_AXIS_LEFT_Y, -1)
	p["pad"]["kam_runter"] = Steu._ax(JOY_AXIS_LEFT_Y, 1)
	if str(p["pad"].get("vor", {}).get("t", "")) == "achse":   # (PS5: das Gehen kommt dafür auf den rechten Stick)
		p["pad"]["vor"] = Steu._ax(JOY_AXIS_RIGHT_Y, -1)
		p["pad"]["zurueck"] = Steu._ax(JOY_AXIS_RIGHT_Y, 1)
		p["pad"]["links"] = Steu._ax(JOY_AXIS_RIGHT_X, -1)
		p["pad"]["rechts"] = Steu._ax(JOY_AXIS_RIGHT_X, 1)
	steu.speichern()
	steu._map_fill()


func ps5() -> bool:
	"""gilt die PS5-Art (Gehen auf dem linken Stick)?"""
	var b: Dictionary = (prof()["pad"] as Dictionary).get("vor", {})
	return str(b.get("t", "")) == "achse" and int(b.get("i", -1)) in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]


func kopf_l2() -> bool:
	"""PS5: L2 halten + rechter Stick = der Kopf von MoveEye (wenn die Kamera auf dem rechten Stick liegt)"""
	return ps5() and kamera_auf_stick(1)


func trigger_achse(b: Dictionary) -> bool:
	return str(b.get("t", "")) == "achse" and int(b.get("i", -1)) in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]


func trigger() -> Vector2:
	"""(R2, L2) stufenlos: ein Fahrzeug aus der Höhle (hoehle_labor.gd)"""
	return Vector2(_pad_an(Steu._ax(JOY_AXIS_TRIGGER_RIGHT, 1)), _pad_an(Steu._ax(JOY_AXIS_TRIGGER_LEFT, 1)))


func halten_l2() -> bool:
	if trigger_fahren:
		return false
	return _pad_an(Steu._ax(L2_ACHSE, 1)) > 0.5


func _rechter_stick() -> float:
	var pm = main.padmap
	if pm == null:
		return 0.0
	var v := 0.0
	for d in pm.devices():
		v = maxf(v, Vector2(pm.raw_axis(JOY_AXIS_RIGHT_X, d), pm.raw_axis(JOY_AXIS_RIGHT_Y, d)).length())
	return v


func ps_controller() -> bool:
	return Steu.ps_erkannt(main)


func pad_hilfe() -> String:
	"""die Controller-Hilfe aus der eigenen Belegung (PS-Symbole bei einem PlayStation-Controller, sonst Xbox-Namen)"""
	var out := []
	var gesehen := {}
	for a in AKTIONEN:
		var id := str(a[0])
		if not gilt(id) or art_von(id) == "halten" and not id in ["rennen"]:
			continue
		var b: Dictionary = (prof()["pad"] as Dictionary).get(id, {})
		if b.is_empty():
			continue
		var bk := Steu.bind_key(b)
		if gesehen.has(bk + id):
			continue
		gesehen[bk + id] = true
		out.append("%s %s" % [Steu.pad_text(b, ps_controller()), T.t(str(a[1]))])
	if ps5():
		out.push_front(T.t("Linker Stick gehen · rechter Stick Kamera · L2 + rechter Stick Kopf von MoveEye"))
	return " · ".join(PackedStringArray(out))


func kamera_auf_stick(stick: int) -> bool:
	"""liegt eine Kamera-Aktion auf diesem Stick (0 = links, 1 = rechts)? Dann dreht er nicht den Kopf von MoveEye"""
	var ax := [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y] if stick == 0 else [JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y]
	for id in ["kam_links", "kam_rechts", "kam_hoch", "kam_runter"]:
		var b: Dictionary = (prof()["pad"] as Dictionary).get(id, {})
		if str(b.get("t", "")) == "achse" and int(b.get("i", -1)) in ax:
			return true
	return false


func kamera() -> Vector2:
	"""(drehen + rechts, neigen + runter) aus der Belegung - explore.gd dreht damit die Ansicht"""
	var y := halten("kam_runter") - halten("kam_hoch")
	var taste := false                                   # (eine Taste der Tastatur kehrt der Schalter nicht um, nur den Stick)
	for id in ["kam_hoch", "kam_runter"]:
		var k := taste_von(id)
		taste = taste or (k != 0 and Input.is_key_pressed(k))
	return Vector2(halten("kam_rechts") - halten("kam_links"), -y if y_dreht() and not taste else y)


func y_dreht() -> bool:
	"""gilt «Y umkehren» (Mover › Controller, Pausenmenü) hier? Nur für einen Stick, und nie doppelt: wer in diesem Profil die
	Achse selbst umgekehrt oder hoch / runter vertauscht belegt hat, behält seine Richtung (Besitzer 23.12.2026)"""
	if not main.pad_inv_y:
		return false
	var b: Dictionary = (prof()["pad"] as Dictionary).get("kam_hoch", {})
	if str(b.get("t", "")) != "achse" or not int(b.get("i", -1)) in [JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_Y]:
		return false
	return float(b.get("d", -1)) < 0.0 and not (prof()["umkehren"] as Array).has(int(b["i"]))


func fenster_offen() -> bool:
	return steu != null and steu.map_open()


func belegung(v: bool) -> void:
	"""das Fenster «Belegung beim Erkunden»"""
	if v:
		steu.open_map()
	else:
		steu.close_map()


func _input(ev: InputEvent) -> void:
	"""«Knopf drücken …» im Fenster: die Controller-Ereignisse kommen hier an (explore.gd nimmt nur die Tasten)"""
	if steu == null or steu.capture.is_empty() or str(steu.capture.get("art", "")) != "pad":
		return
	if (ev is InputEventJoypadButton or ev is InputEventJoypadMotion) and not Pads.fremd(ev):
		steu._capture_input(ev)
		get_viewport().set_input_as_handled()


func taste(ev: InputEventKey) -> bool:
	"""aus explore.gd (_input, als Figur): true = hier verwendet"""
	if not steu.capture.is_empty():
		steu._capture_input(ev)
		return true
	var code := int(ev.keycode) if ev.keycode != KEY_NONE else int(ev.physical_keycode)
	if fenster_offen() and ev.pressed and code == KEY_ESCAPE:
		steu.close_map()
		return true
	var bk := "k%d" % code
	if not ev.pressed:
		if _rad_von == bk:
			_rad_los()
			return true
		return false
	if ev.echo:
		return not _treffer(bk).is_empty()
	if _ausloesen(bk, "keyboard"):
		return true
	# Zweittasten, solange sie in der Belegung frei sind
	if not _belegt(code):
		match code:
			KEY_F:
				return _tu("klettern", "keyboard")
			KEY_KP_ADD:
				return _tu("zoom_rein", "keyboard")
			KEY_KP_SUBTRACT:
				return _tu("zoom_raus", "keyboard")
	return false


func _belegt(code: int) -> bool:
	for a in AKTIONEN:
		if taste_von(str(a[0])) == code:
			return true
	return false


func _tu(id: String, quelle: String) -> bool:
	aktion(id, quelle)
	return true


func _ausloesen(bk: String, quelle: String) -> bool:
	var t := _treffer(bk)
	if t.is_empty():
		return false
	var rad := t.filter(func(i): return art_von(str(i)) == "rad")
	var dr := t.filter(func(i): return art_von(str(i)) == "druck")
	if not rad.is_empty() and person.hund != null:
		_rad_von = bk
		_rad_kurz = dr
		person.hund.rad_halten(true, "belegung")
		if person.ex != null:
			person.ex._set_device(quelle)
		return true
	for id in dr:
		aktion(str(id), quelle)
	return true


func _rad_los() -> void:
	var kurz := false
	if person.hund != null:
		kurz = bool(person.hund.rad_halten(false, "belegung"))
	var ids := _rad_kurz
	_rad_von = ""
	_rad_kurz = []
	if kurz:
		for id in ids:
			aktion(str(id), "")


func _pad_an(b: Dictionary) -> float:
	"""wie stark eine Controller-Belegung jetzt gedrückt ist (0 … 1), alle Controller (padmap.gd, auch der im Browser)"""
	var pm = main.padmap
	if b.is_empty() or pm == null:
		return 0.0
	if str(b["t"]) == "knopf" and int(b["i"]) == TOUCHPAD:
		for d in pm.devices():                        # (der Browser-Controller: Taste 17 der Standard-Belegung)
			if (d == WEB_PAD and pm.rp_on() and main.explore.rp_bt.size() > 17 and float(main.explore.rp_bt[17]) > 0.5) \
					or (d != WEB_PAD and Input.is_joy_button_pressed(d, TOUCHPAD)):
				return 1.0
		return 0.0
	if str(b["t"]) == "knopf":
		var nm: String = GB_NAME.get(int(b["i"]), "")
		for d in pm.devices():
			if (nm != "" and pm.raw_btn(nm, d)) or (nm == "" and d != WEB_PAD and Input.is_joy_button_pressed(d, int(b["i"]))):
				return 1.0
		return 0.0
	var p := prof()
	var v := 0.0
	for d in pm.devices():
		var x: float = pm.raw_axis(int(b["i"]), d)
		if (p["umkehren"] as Array).has(int(b["i"])):
			x = -x
		x *= float(b.get("d", 1))
		var dz := float(p["totzone"])
		if x > dz:
			v = maxf(v, minf(1.0, (x - dz) / maxf(1e-3, 1.0 - dz)))
	return v


func pad_tick() -> void:
	"""aus explore.gd (_process, als Figur): die Controller-Belegungen - Flanken, Trick-Rad halten / kurz"""
	var pm = main.padmap
	if pm == null or not steu.capture.is_empty():
		return
	var gesehen := {}
	var p := prof()
	if person.sachen != null and person.sachen.menu_offen():   # 24.12.2026: ✚ / A / B belong to the open menu «Rucksack»
		for a in AKTIONEN:                            # (what is held now does not fire when the menu closes)
			var pbm: Dictionary = (p["pad"] as Dictionary).get(str(a[0]), {})
			if not pbm.is_empty():
				_pad_vor[Steu.bind_key(pbm)] = _pad_an(pbm) > Steu.SCHWELLE
		person.sachen.pad_menue(pm)
		return
	for a in AKTIONEN:
		var pb: Dictionary = (p["pad"] as Dictionary).get(str(a[0]), {})
		if pb.is_empty() or (trigger_fahren and trigger_achse(pb)):
			continue
		var bk: String = Steu.bind_key(pb)
		if gesehen.has(bk):
			continue
		gesehen[bk] = true
		var on := _pad_an(pb) > Steu.SCHWELLE
		var war := bool(_pad_vor.get(bk, false))
		_pad_vor[bk] = on
		if bk == Steu.bind_key(Steu._ax(L2_ACHSE, 1)) and kopf_l2():
			if on and not war:                        # L2: tippen = die Aktion (Feldstecher), halten + rechter Stick = Kopf
				_l2 = {"t0": main.now(), "stick": false}
			elif on and _rechter_stick() > 0.4:
				_l2["stick"] = true
			elif war and not on:
				if not bool(_l2.get("stick", false)) and main.now() - float(_l2.get("t0", 0.0)) < 0.45:
					_ausloesen(bk, "pad")
				_l2 = {}
			continue
		if on and not war:
			if "rennen" in _treffer(bk) and str(pb["t"]) == "knopf":
				sprint = not sprint                       # L3 (PS5): sprinten an / aus
			_ausloesen(bk, "pad")
		elif war and not on and _rad_von == bk:
			_rad_los()
	if sprint:                                        # anhalten = sprinten aus
		_still_t = _still_t + get_process_delta_time() if gehen().length() < 0.15 else 0.0
		if _still_t > 0.4:
			sprint = false


func halten(id: String) -> float:
	"""eine «halten»-Aktion (Gehen, Rennen): Taste = 1, Controller-Knopf / Achse 0 … 1"""
	if main.typing() or not steu.capture.is_empty():
		return 0.0
	var v := 0.0
	var k := taste_von(id)
	if k != 0 and Input.is_key_pressed(k):
		v = 1.0
	if id == "rennen" and sprint:
		v = 1.0
	if id.begins_with("kam_") and kopf_l2() and halten_l2():
		return v                                      # L2 gehalten: der rechte Stick dreht den Kopf von MoveEye, nicht die Kamera
	var pbx: Dictionary = (prof()["pad"] as Dictionary).get(id, {})
	if id == "rennen" and str(pbx.get("t", "")) == "knopf":
		return v                                      # (L3 schaltet um, siehe pad_tick)
	return maxf(v, _pad_an((prof()["pad"] as Dictionary).get(id, {})))


func gehen() -> Vector2:
	"""(vorwärts, rechts) aus der Belegung - explore.command()"""
	return Vector2(halten("vor") - halten("zurueck"), halten("rechts") - halten("links"))


func aktion(id: String, quelle := "") -> void:
	"""eine Aktion ausführen (Taste, Controller, Steuerbefehl)"""
	var ex = person.ex
	var h = person.hund
	var sa = person.sachen
	letzte = id
	if quelle != "" and ex != null:
		ex._set_device(quelle)
	for hk in aktion_haken:
		if (hk as Callable).is_valid() and bool((hk as Callable).call(id)):
			return
	match id:
		"wechsel":
			h.umschalten(not h.steuert)
		"rad", "h_rad":
			h._rad_oeffnen()
		"leiste":
			h.leiste_umschalten()
		"werfen":
			h.werfen()
		"panel":
			var r = person.get("ruhe")
			if r != null and (bool(r.an) or bool(r.menu_zeigen)):
				r.set_menu(not bool(r.menu_zeigen))        # ruhiger Bildschirm (erkunden_ruhe.gd): wie «☰ Menü»
			else:
				main.show_panel(not main.ui_root.visible)
		"tv":
			if main.tv != null:
				main.tv.set_on(not main.tv.on)
		"ansicht":
			ex.next_view()
		"fotomodus":
			person.extras.fotomodus(not person.extras.foto_an)
		"gestalten":
			ex.figur_gestalten(not person.gestalten.offen)
		"umsteigen":
			ex.set_person(false)
		"sprung":
			if sa != null and sa.fernglas:
				sa.foto()                                  # durch den Feldstecher: ein Foto
			else:
				person.wunsch("sprung")
		"klettern", "sitzen", "liegen":
			person.wunsch(id)
		"haltung":
			person.haltung_weiter()
		"feldstecher":
			sa.feldstecher(not sa.fernglas)
		"p_beissen", "h_beissen":
			h.festbeissen()
		"h_platz":
			h.trick("platz")
		"h_sitz":
			h.trick("sitz")
		"spielzeug":
			h.spielzeug_wechseln()
		"karte":
			if main.karte != null and main.karte.visible:
				main.karte.visible = false
			else:
				main.open_map()
		"h_schnueffeln":
			h.trick("schnueffeln")
		"h_bellen":
			h.trick("bellen")
		"lampe":
			sa.lampe()
		"rucksack":
			sa.menu(not sa.menu_offen())
		"ort":
			sa.ort_merken()
		"uhr_zurueck":
			sa.uhr(-0.5)
		"uhr_vor":
			sa.uhr(0.5)
		"nacht":
			if sa.fernglas:
				sa.tu_fernglas("nacht")
		"zoom_rein":
			sa.set_zoom(sa.zoom + 1.0)
		"zoom_raus":
			sa.set_zoom(sa.zoom - 1.0)


func loslassen() -> void:
	_pad_vor = {}
	if _rad_von != "" and person.hund != null:
		person.hund.rad_halten(false, "belegung")
	_rad_von = ""
	_rad_kurz = []


# ---- für steu (roboter_steuerung.gd erwartet ein Labor mit win und _paint_btn) -----------------------------------------------
func _paint_btn(b: Button, on: bool) -> void:
	for st in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(st, UI.box(UI.ACC if on else UI.FIELD, UI.ACC if on else UI.LINE, 8, 6, 1))
	b.add_theme_color_override("font_color", Color.WHITE if on else UI.TXT)


func _process(_dt: float) -> void:
	if fenster_offen():
		steu._map_live()
		if person == null or not (person.ok() and bool(person.active)):
			steu.close_map()


func info() -> Dictionary:
	var dp: Dictionary = steu.doppelt()
	return {"profil": steu.aktiv, "profile": steu.namen(), "fenster": fenster_offen(), "letzte": letzte, "kontext": kontext(),
			"doppelt": dp.keys(), "capture": steu.capture.duplicate(), "tasten": (prof()["tasten"] as Dictionary).duplicate()}


func control(d: Dictionary) -> Dictionary:
	"""Steuerbefehl «explore» → «tasten» (Tests)"""
	if d.has("neu"):
		steu.neues_profil(str(d["neu"]))
	if d.has("profil"):
		steu.waehle(str(d["profil"]))
	if d.has("belege"):
		var b: Array = d["belege"]
		var w = b[2]
		if str(b[1]) == "taste" and typeof(w) == TYPE_STRING:
			w = OS.find_keycode_from_string(str(w))
		steu.belege(str(b[0]), str(b[1]), w)
	if bool(d.get("standard", false)):
		steu.standard_wiederherstellen()
	if bool(d.get("loeschen", false)):
		steu.loeschen()
	if d.has("fenster"):
		belegung(bool(d["fenster"]))
	if d.has("druecken"):
		aktion(str(d["druecken"]), "")
	return info()
