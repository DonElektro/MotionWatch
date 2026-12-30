extends Node
## «Roboter-Labor» (Besitzer 22.11.2026, Fragebogen 15:36–15:40): eine eigene kleine 3D-Welt für den Segment-Roboter des
## Besitzers (eigenes Projekt, erst im Simulator entwickeln, später vielleicht für MoveEye). Öffnen: Mehr → «Roboter»,
## /control {"action": "roboter", "do": "open"}. Vorerst nur am PC (Maus + Tasten); alles liegt in einem eigenen
## Fenster mit eigener Welt (eigene Physik, die Szene von MoveEye bleibt, wie sie ist), damit es später auch auf Handy /
## Pad / Kiosk gehen kann (nichts hier hängt an einer Bildschirmgrösse, das Bedienfeld scrollt).
##   Teile: roboter_modell.gd (Form, Körper, Servos, Physik, Kupplung, Kollision rot), roboter_bewegung.gd (Bein-Rechnung,
##   Posen; Stufe 2: Abläufe, Gangarten), roboter_gelaende.gd (Boden mit Raster, Rampe, Stufe, Kies, Graben).
## Physik: eigene World3D (SubViewport own_world_3d) mit 24 Löser-Durchgängen; solange das Labor offen ist, rechnet die
## Physik mit 120 Schritten pro Sekunde (sonst 30, beim Schliessen zurück).
## Bedienfeld rechts: Form · Gelenke · Posen · Physik · Ansicht. Tasten: 1 frei · 2 Seite · 3 oben · 4 Roboter-Kamera ·
## R neu aufstellen · P Physik anhalten · F festhalten · K Kamerabild klein · I Info-Feld · H Bedienfeld · + / − zoomen ·
## Esc schliessen. Besitzer 23.11.2026: Kamerabild und Info-Feld lassen sich ausblenden (✕ am Feld, Knöpfe «Kamera» /
## «Info» / «Bedienfeld» in der Leiste unten, K / I), je Variante gespeichert; auf schmalen Bildschirmen und Touch ist das
## Kamerabild kleiner, die Leiste bricht um und zeigt Touch-Hinweise (ein Finger dreht, zwei Finger zoomen / verschieben).
## Maus in der 3D-Ansicht: ziehen = drehen, rechts / Mitte ziehen = verschieben, Rad = zoomen.
## /control {"action": "roboter", "do": open | close | info | pose (name, snap) | set (id, value) | param (key, value) |
##           view (frei | seite | oben | roboter) | pause (on) | reset | hold (on) | tab (name) | pip (on) |
##           gang (name, drive, turn) | ablauf (name) | goal (pos [x, y, z]) | stop | ring (drive, turn) |
##           gelaende (name | [names], ring) | anpassen (on)}   gang also takes strafe (+ links) and turn (+ links)

const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const T = preload("res://scripts/i18n.gd")
const MODELL = preload("res://scripts/roboter_modell.gd")
const MASSE = preload("res://scripts/roboter_masse.gd")        # Grösse 2× / 4×: der Stellvertreter für die Steuerungen (Nr. sim-67)
const AUTOPOWER = preload("res://scripts/roboter_autopower.gd")   # aussen herum oder mit Power darüber (Nr. sim-68)
const BEWEGUNG = preload("res://scripts/roboter_bewegung.gd")
const GELAENDE = preload("res://scripts/roboter_gelaende.gd")
const ANZEIGE = preload("res://scripts/roboter_anzeige.gd")
const STEUERUNG = preload("res://scripts/roboter_steuerung.gd")
const STICK = preload("res://scripts/roboter_stick.gd")   # Tastatur, Controller, Maus, Körper verschieben (28.11.2026)
const KI = preload("res://scripts/roboter_ki_gang.gd")
const KI_LERNEN := "res://scripts/roboter_ki_lernen.gd"   # Stufe 3 (Helfer B), nur wenn vorhanden
const KL_MODELL = preload("res://scripts/roboter_klassisch_modell.gd")        # Vierbeiner / Sechsbeiner (28.11.2026)
const KL_BEWEGUNG = preload("res://scripts/roboter_klassisch_bewegung.gd")
const FB_ICONS = preload("res://scripts/mehr_icons.gd")    # the speech bubble of «Feedback» (29.11.2026)
const SYMBOLE = preload("res://scripts/roboter_symbole.gd")   # Knopf-Symbole als Bewegungs-Skizzen (28.11.2026)
# Fahrzeuge mit Rädern (Besitzer 21.12.2026 Nr. 46): Quad (4 Räder, Einzelradfederung) und der Mover als Modell (Rocker-Bogie)
const FZ_MODELL = preload("res://scripts/roboter_fahrzeug_modell.gd")
const FZ_BEWEGUNG = preload("res://scripts/roboter_fahrzeug_bewegung.gd")
const FZ_ANZEIGE = preload("res://scripts/roboter_fahrzeug_anzeige.gd")
const FZ_GELAENDE = preload("res://scripts/roboter_fahrzeug_gelaende.gd")
const FZ_SEITEN = preload("res://scripts/roboter_fahrzeug_seiten.gd")
# Wanderwagen (Besitzer 22.12.2026): eigene Klassen, die von denen oben erben
const FZ_WAGEN = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const FZ_WAGEN_BEWEGUNG = preload("res://scripts/roboter_fahrzeug_wagen_bewegung.gd")
const FZ_WAGEN_SEITEN = preload("res://scripts/roboter_fahrzeug_wagen_seiten.gd")
const PRO_SEITEN = preload("res://scripts/roboter_pro_seiten.gd")       # Vierbeiner Pro (23.12.2026): Aufbau, Seiten, Tasten
const ROBI_SEITEN = preload("res://scripts/roboter_robi_seiten.gd")     # Robi, Zweibeiner (Nr. robi-1): Aufbau, Seiten, Tasten
const Quality = preload("res://scripts/quality.gd")
const TICKS := 120
# Zwei Varianten (Besitzer 22.11.2026 21:33): «8 Segmente» (Ring 8 × 45°) und «4 Segmente» (Ring 4 × 90°, die 45°-Schrägen
# liegen flach aneinander). Jede Variante hat ihre eigenen Regler, Pose und Gang-Werte (user://roboter_labor.json).
# Einstieg von aussen (z. B. ?roboter=4 der Startseite): control({"do": "open", "variante": "4"}) - variante_aus() deutet den Wert.
const VARIANTEN := [["8", "8 Segmente"], ["6", "6 Segmente"], ["4", "4 Segmente"], ["3", "3 Segmente"], ["2", "2 Segmente"]]   # 6er: Besitzer 21:54 (Ring 6 × 60°)
# 3 und 2 Segmente (Besitzer 28.11.2026 14:40): 6 bzw. 4 Beine, gleiche Masse wie der 8er; kein Ring (Gelenke ±90°:
# 3 × 120° / 2 × 180° gehen nicht) - Ring-Knöpfe, Pose «Ring», «Einrollen» und «Rund rollen» sind dort gesperrt, der Riegel bleibt offen.
const FEST := ["6", "4", "3", "2"]     # Varianten mit fester Segmentzahl (alle ausser dem 8er)
const RING_HINWEIS := "Ring braucht mindestens 4 Segmente"
# klassische Laufroboter (Besitzer 28.11.2026 14:40): ein Körper mit 4 / 6 Beinen (roboter_klassisch_modell.gd), kein Ring
const VARIANTEN_K := [["k4", "Vierbeiner"], ["kp", "Vierbeiner Pro"], ["k6", "Sechsbeiner"], ["robi", "Robi (Zweibeiner)"]]   # kp: roboter_pro_*.gd, robi: roboter_robi_*.gd
const VARIANTEN_F := [["q4", "Quad (4 Räder)"], ["mover", "Mover (6 Räder)"], ["wagen", "Wanderwagen"]]   # Fahrzeuge (roboter_fahrzeug_modell.gd)
const SPEICHER := "user://roboter_labor.json"
const BEW_KEYS := ["hoehe", "spreiz", "tempo", "schritt_laenge", "schritt_hoehe", "anpassen", "ring_methode", "ring_hoehe", "spur_rollen"]
# Start-Werte fürs Rollen je Variante (gemessen 22.11.2026, je 3 Versuche über eine ganze Drehung, Median):
#   8er: C «Füsse passen sich an», Höhe 0, Spur 24.7 cm: Mitte ± 0.5 cm, Tempo ± 12 %, immer ≥ 3 Bodenkontakte
#        (Nur stossen: ± 0.45 cm, Tempo ± 24 %, Kontakte min 1) → C ist deutlich besser (Wertung mit Kontakt-Abzug)
#   4er: nur C rollt mit Höhe 13.9 cm / Spur 33.6 cm sicher (3/3, ± 1 cm, Tempo ± 10 %, aber Kontakte Ø 2.5 / min 1,
#        72 cm/s schnell); A (Höhe 0) ± 0.8 cm, aber zeitweise ohne Bodenkontakt; Nur stossen und B kommen nicht herum
#   6er: C, Höhe 7.1 cm, Spur 24.7 cm: ± 0.6 cm, Tempo ± 6 %, Kontakte min 2 / Ø 3.5 (60 cm/s); Höhe 0: ± 0.6 … 0.9 cm,
#        Tempo ± 11 … 22 % (zwei Messreihen - die Streuung ist gross); Nur stossen ± 0.4 cm, aber Tempo ± 39 %, min 1
#   B (Speichen) rollt bei keiner Variante ganz herum (zu langsam); A ist beim 6er / 8er unruhig (± 2.4 … 3.4 cm)
# 8er ab 29.12.2026 (Nr. sim-67, gemessen je 4 … 6 Läufe): Füsse 35.8 cm auseinander und waagrecht nach aussen gestellt - volle Kurve und
#   Stoss 4 von 4 aufrecht (vorher Kurve 0 von 2), quer am Hang mit 8° 5 von 6 (vorher 1 von 4), mit 15° 3 von 6
const SPUR_8 := 0.358
const SPUR_8_ALT := 0.247              # (gespeicherter alter Startwert: wird durch den neuen ersetzt)
const RUND_START := {"8": {"ring_methode": "c", "ring_hoehe": 0.0, "spur_rollen": SPUR_8, "c_weit": 1.0, "c_tilt": -1.0, "c_quer": -0.3, "c_lean_max": 6.0},   # 29.12.2026, Nr. sim-67: Beine weit aussen
		"4": {"ring_methode": "c", "ring_hoehe": 0.139, "spur_rollen": 0.336},
		"6": {"ring_methode": "c", "ring_hoehe": 0.071, "spur_rollen": 0.247}}
const RUND_VERSUCHE := 3
const RUND_MAX := 40.0                 # s for one full turn, else «zu langsam»
const PANEL_W := 380.0
# Menü aufgeräumt (Besitzer, Fragebogen 28.11.2026 14:49): 5 Reiter statt 9, darin aufklappbare Gruppen wie im Simulator
# (Suchfeld, «Alle zuklappen · Nur Gruppen · Alle aufklappen»); nichts entfernt, nur umsortiert. [id, Name, Symbol]
const TABS := [["fahren", "Fahren"], ["haltung", "Haltung"], ["bauen", "Labor|Bauen"], ["welt", "Welt"], ["messen", "Messen"]]
# die früheren 9 Reiter (/control «tab», ältere Tests, Haken anderer Zweige) -> [neuer Reiter, Gruppe]
const TAB_ALT := {"form": ["bauen", "form"], "gelenke": ["bauen", "gelenke"], "posen": ["haltung", "posen"],
		"bewegen": ["fahren", "gang"], "anzeigen": ["messen", "anzeigen"], "rund": ["messen", "rund"],
		"gelaende": ["welt", "gelaende"], "physik": ["welt", "physik"], "ansicht": ["welt", "ansicht"],
		"ki": ["fahren", "ki"]}
# die Gruppen in den Reitern, in dieser Reihenfolge: [id, Titel, Reiter]
const GRUPPEN := [["kraft", "Grösse und Power-Mode", "fahren"], ["gang", "Gangart", "fahren"], ["richtung", "Richtung", "fahren"], ["tempo", "Tempo und Schritt", "fahren"],
		["ring", "Im Ring rollen", "fahren"], ["ki", "Gang-KI", "fahren"], ["steuerung", "Steuerung", "fahren"],
		["posen", "Posen", "haltung"], ["ablaeufe", "Ganze Abläufe", "haltung"], ["koerper", "Körper verschieben", "haltung"],
		["form", "Form", "bauen"], ["gelenke", "Gelenke", "bauen"],
		["gelaende", "Gelände", "welt"], ["physik", "Physik", "welt"], ["ansicht", "Ansicht", "welt"],
		["anzeigen", "Anzeigen", "messen"], ["rund", "Rund rollen", "messen"]]
# Auswahlliste «Modell»: die Reihenfolge; was (noch) nicht in VARIANTEN steht, ist grau
const MODELLE := [["8", "8 Segmente"], ["6", "6 Segmente"], ["4", "4 Segmente"], ["3", "3 Segmente"], ["2", "2 Segmente"],
		["k4", "Vierbeiner"], ["kp", "Vierbeiner Pro"], ["k6", "Sechsbeiner"], ["robi", "Robi (Zweibeiner)"], ["q4", "Quad (4 Räder)"], ["mover", "Mover (6 Räder)"], ["wagen", "Wanderwagen"]]
const AKZENT := Color("#ef9f27")       # Kopf und Logo: Orange wie die Kupplung (roboter_modell.gd FARBE["kupplung"])
const VIEWS := [["frei", "Frei"], ["seite", "Seite"], ["oben", "Oben"], ["roboter", "Roboter-Kamera"]]
const FORM := [   # [key, name, unit, step]
	["segmente", "Segmente", "", 1.0], ["halbe_breite", "Halbe Breite", "E", 0.01], ["halbe_breite_spitze", "Halbe Breite Spitze", "E", 0.01],
	["laenge_mittelteil", "Länge Mittelteil", "E", 0.01], ["abstand_gelenk", "Abstand im Gelenk", "E", 0.01],
	["oberschenkel", "Oberschenkel", "E", 0.01], ["unterschenkel", "Unterschenkel", "E", 0.01], ["mast_hoehe", "Mast der Kamera", "E", 0.01],
	["massstab", "Massstab (Meter pro Einheit)", "m", 0.005], ["masse_segment", "Masse je Segment", "kg", 0.01],
	["masse_bein", "Masse je Bein", "kg", 0.01]]
const PHYSIK := [["moment_koerper", "Servo-Moment Segmentgelenk", "N·m", 0.1], ["moment_bein", "Servo-Moment Bein", "N·m", 0.05],
	["tempo_servo", "Servo-Tempo", "°/s", 10.0], ["reibung", "Reibung am Boden", "", 0.05]]

var main
var mehr
var layer: CanvasLayer
var win: Control = null
var vpc: SubViewportContainer
var vp: SubViewport
var world: Node3D
var cam: Camera3D
var pip_vp: SubViewport
var pip_cam: Camera3D
var pip_box: Control
var model                              # roboter_modell.gd
var bew                                # roboter_bewegung.gd
var anz                                # roboter_anzeige.gd
var steu                               # roboter_steuerung.gd
var ki                                 # roboter_ki_gang.gd (Gang-KI Stufe 1 + 2)
var ki_lernen = null                   # roboter_ki_lernen.gd (Stufe 3), null wenn es die Datei nicht gibt
var manual := Vector3.ZERO             # Bewegen: x = seitwärts (+ links), y = vor / zurück, z = drehen / Kurve (+ links)
var groesse := 1.0                     # 1× / 2× / 4× (je Variante gespeichert)
var power := false                     # Power-Mode (beim Öffnen immer aus)
var auto = null                         # roboter_autopower.gd (beim Öffnen immer aus)
var speed := 0.0                       # measured, m/s (smooth)
var _last_com := Vector3.ZERO
var _press := Vector2.ZERO
var _anz_t := 0.0
var rund_jobs := []                   # Rund rollen: queue [{methode, hoehe, spur, versuch}]
var rund_job := {}                     # the running one (+ phase, t)
var rund_rows := {}                    # key -> [results]
var rund_best := ""
var auto_best := true
var terrain := {}                      # Gelände-Test: {name, ring, t, best, last_t, queue}; empty = none running
var terrain_results := {}              # name -> [ok, text]
const TERRAIN_MAX := 150.0             # s
const TERRAIN_STILL := 15.0            # s without 3 cm progress = stuck
var starts := {}                       # lane -> Transform3D (roboter_gelaende.gd)
var view := "frei"
var tab := "fahren"
var paused := false
var pip := true
var info_on := true                    # the info field top left (status lines)
var touch := false                     # touch screen (or --touch for tests / pictures): touch hints, two-finger gestures
var feedback_on := false               # the button «Feedback» in the head: only on the lab page of its own (labor_web.gd, 29.11.2026)
var feedback_dlg = null                # roboter_feedback.gd (made at the first use)
var _touches := {}                     # finger index -> position
var _pinch := 0.0
var follow := true
var gravity := 9.81
var yaw := -35.0
var pitch := 22.0
var dist := 1.9
var target := Vector3(-0.5, 0.1, 0)
var last_pose := "gerade"
var variante := "8"
var _store := {}
var _store_loaded := false
var _dirty_t := -1.0
var _old_ticks := 30
var _old_3d := false
var _w := {}                           # widgets
var _sl := {}                          # servo id -> {sl, val}
var _drag := 0
var _rebuild_t := -1.0
var _ui_t := 0.0
var _panel_on := true
var _gruppen := {}                     # group id -> body (UI.fold_card)
var _panel_w := PANEL_W                # the widest tab (set in _build_ui)
var _ki_t := 0.0                       # Gang-KI picture: next refresh (s)
var _such := ""                        # the text in the search field (lower case)
var symbol_modus := SYMBOLE.STANDARD   # Knöpfe: «text» · «beide» (Symbol + Text) · «symbol» (nur Symbol); für alle Varianten
var pro_seiten = null                  # roboter_pro_seiten.gd (Vierbeiner Pro) oder roboter_robi_seiten.gd (Robi)
var fz_seiten = null                   # roboter_fahrzeug_seiten.gd (nur bei den Fahrzeugen)
var fz_ort := "fz_start"               # Fahrzeuge: wo es steht / neu aufgestellt wird (roboter_fahrzeug_gelaende.gd)
var hang_grad := FZ_GELAENDE.HANG_WERK  # Fahrzeuge: Steigung des Hangs (°) und sein Untergrund
var hang_boden := "gras"


func is_open() -> bool:
	return win != null and is_instance_valid(win)


static func variante_aus(v) -> String:
	"""«6» / «4» / «3» / «2» → so viele Segmente, «k4» / «vierbeiner», «k6» / «sechsbeiner» → Laufroboter, «q4» / «quad»,
	«mover» / «rover», «wagen» / «wanderwagen» → Fahrzeuge, sonst 8 Segmente"""
	var t := str(v).strip_edges().to_lower()
	if t in ["k4", "vierbeiner"]:
		return "k4"
	if t in ["kp", "pro", "vierbeinerpro", "vierbeiner pro", "vierbeiner_pro"]:
		return "kp"
	if t in ["k6", "sechsbeiner"]:
		return "k6"
	if t in ["robi", "zweibeiner"]:
		return "robi"
	if t in ["q4", "quad"]:
		return "q4"
	if t in ["mover", "rover"]:
		return "mover"
	if t in ["wagen", "wanderwagen"]:
		return "wagen"
	return t if t in FEST else "8"


func klassisch() -> bool:
	"""Vierbeiner / Sechsbeiner (one body, no ring) instead of the segment robot"""
	return ist_klassisch(variante)


func pro() -> bool:
	"""Vierbeiner Pro (Masse in Metern, eigene Seiten und Tasten)"""
	return variante == "kp"


func robi() -> bool:
	"""Robi, der Zweibeiner (Masse in Metern, eigenes Gleichgewicht, eigene Seiten und Tasten)"""
	return variante == "robi"


static func ist_gross(v: String) -> bool:
	"""is looked at from farther away (vehicles, Robi)"""
	return ist_fahrzeug(v) or v == "robi"


func fahrzeug() -> bool:
	"""Quad / Mover (Räder statt Beine)"""
	return ist_fahrzeug(variante)


static func ist_fahrzeug(v: String) -> bool:
	return VARIANTEN_F.any(func(e): return e[0] == v)   # (a new vehicle: one line in VARIANTEN_F and MODELLE)


func _form() -> Array:
	return ROBI_SEITEN.MODELL.FORM_R if robi() else PRO_SEITEN.MODELL.FORM_P if pro() else KL_MODELL.FORM_K if klassisch() else FORM


func _physik() -> Array:
	return ROBI_SEITEN.MODELL.PHYSIK_R if robi() else PRO_SEITEN.MODELL.PHYSIK_P if pro() else KL_MODELL.PHYSIK_K if klassisch() else PHYSIK


func _grenzen() -> Dictionary:
	return ROBI_SEITEN.MODELL.GRENZEN_R if robi() else PRO_SEITEN.MODELL.GRENZEN_P if pro() else KL_MODELL.GRENZEN_K if klassisch() else MODELL.GRENZEN


func _posen() -> Array:
	"""the ready poses / gaits / sequences of the robot shown now"""
	return bew.posen() if klassisch() and bew != null else BEWEGUNG.POSEN


func _gaenge() -> Array:
	return bew.gaenge() if (klassisch() or fahrzeug()) and bew != null else BEWEGUNG.GAENGE


func _ablaeufe() -> Array:
	return bew.ablaeufe() if (klassisch() or fahrzeug()) and bew != null else BEWEGUNG.ABLAEUFE


func open() -> void:
	if is_open():
		return
	_load_store()
	if mehr != null:
		mehr.close_window()
		mehr.close_menu()
	layer = CanvasLayer.new()
	layer.layer = 62
	add_child(layer)
	_old_ticks = Engine.physics_ticks_per_second
	Engine.physics_ticks_per_second = 60 if fahrzeug() and Quality.lite() else TICKS   # Fahrzeug auf schwachen Geräten: gröber
	touch = DisplayServer.is_touchscreen_available() or "--touch" in OS.get_cmdline_user_args()
	_old_3d = get_viewport().disable_3d
	get_viewport().disable_3d = true                  # the window shows only the lab: the world of MoveEye is not drawn meanwhile
	_build_world()
	steu = STEUERUNG.new()
	steu.lab = self
	if fahrzeug():
		steu.fahrzeug_belegung()                      # vehicles: their own bindings (left stick steers, R2 / L2, d-pad)
	pro_seiten = null
	if pro():
		pro_seiten = PRO_SEITEN.new()
		pro_seiten.lab = self
		steu.pro_belegung(PRO_SEITEN)
	elif robi():
		pro_seiten = ROBI_SEITEN.new()
		pro_seiten.lab = self
		steu.pro_belegung(ROBI_SEITEN)
	steu.laden()
	_build_ui()
	_knopf_zurueck()
	steu.build(_w["area"])
	symbole_anwenden()
	_start_physics()
	set_view(view)
	set_tab(tab)


func close() -> void:
	if not is_open():
		return
	if steu != null:
		steu.close()
		steu = null
	layer.queue_free()
	layer = null
	win = null
	_save_store()
	model = null
	_sl = {}
	_w = {}
	Engine.physics_ticks_per_second = _old_ticks
	get_viewport().disable_3d = _old_3d


# ---- die Welt ------------------------------------------------------------------------------------------------------------
func _build_world() -> void:
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_2X
	vp.positional_shadow_atlas_size = 2048
	world = Node3D.new()
	world.name = "roboter_labor"
	vp.add_child(world)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("#c9d3dc")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#b8c4d0")
	e.ambient_light_energy = 0.45
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	world.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 25.0
	world.add_child(sun)
	starts = GELAENDE.build(world)
	if pro():
		starts.merge(PRO_SEITEN.gelaende(world, GELAENDE))
	if fahrzeug():
		var hs: Dictionary = _store.get("fz_hang", {})
		hang_grad = clampf(float(hs.get("grad", FZ_GELAENDE.HANG_WERK)), 5.0, 45.0)
		hang_boden = str(hs.get("boden", "gras")) if FZ_MODELL.BODEN.has(str(hs.get("boden", ""))) else "gras"
		starts.merge(FZ_GELAENDE.build(world, hang_grad, hang_boden), true)
		dist = maxf(dist, 3.2)
	if robi():
		dist = maxf(dist, 3.2)
	cam = Camera3D.new()
	cam.current = true
	cam.near = 0.02
	cam.far = 120.0
	world.add_child(cam)
	var an: Dictionary = (_store.get(variante, {}) as Dictionary).get("ansicht", {})
	pip = bool(an.get("pip", true))
	info_on = bool(an.get("info", true))
	var r := roboter_bauen(variante, _store, world, self, true)
	model = r["model"]
	bew = r["bew"]
	anz = r["anz"]
	ki = r["ki"]
	ki_lernen = r["ki_lernen"]
	last_pose = str(r["pose"])
	groesse = float((_store.get(variante, {}) as Dictionary).get("groesse", 1.0))
	groesse_setzen(model, bew, anz, ki, groesse)
	groesse = model.groesse
	power = false
	starts.merge(GELAENDE.autopower(world, groesse), true)
	auto = AUTOPOWER.new()
	auto.lab = self


static func modell_liste() -> Array:
	"""die Auswahlliste «Modell» [[id, Name, gebaut (bool)], …]: MODELLE in ihrer Reihenfolge, eine Variante, die MODELLE noch
	nicht kennt, am Ende; gebaut = es gibt sie (VARIANTEN / VARIANTEN_K), sonst grau. Auch die Höhle im Bergtal
	(hoehle_labor.gd, Besitzer 20.12.2026) liest diese eine Liste - ein neues Modell hier ist dort von selbst dabei."""
	var ids := (VARIANTEN + VARIANTEN_K + VARIANTEN_F).map(func(x): return x[0])
	var liste := []
	for mm in MODELLE:
		liste.append([mm[0], mm[1], mm[0] in ids])
	for vv in VARIANTEN + VARIANTEN_K + VARIANTEN_F:   # a variant that MODELLE does not know yet comes at the end
		if not MODELLE.any(func(x): return x[0] == vv[0]):
			liste.append([vv[0], vv[1], true])
	return liste


static func ist_klassisch(v: String) -> bool:
	return v in ["k4", "k6", "kp", "robi"]


static func speicher_lesen() -> Dictionary:
	"""user://roboter_labor.json (Form, Gang-Werte, aktive Variante) - nur lesen (die Höhle im Bergtal)"""
	if FileAccess.file_exists(SPEICHER):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SPEICHER))
		if typeof(d) == TYPE_DICTIONARY:
			return d
	return {}


static func roboter_bauen(v: String, store: Dictionary, ziel: Node3D, labor, mit_lernen := true) -> Dictionary:
	"""der Roboter der Variante v mit seinen gespeicherten Werten (store = user://roboter_labor.json): Modell und Anzeige
	unter «ziel», Bewegung, Gang-KI (labor = wer «neu aufstellen» kann), optional Stufe 3 «Lernen». Gebaut (build) wird noch
	nicht. Das Labor und die Höhle im Bergtal (hoehle_roboter.gd) bauen ihn hier - ein neues Modell braucht nur diese Stelle.
	-> {model, bew, anz, ki, ki_lernen, pose}"""
	if ist_fahrzeug(v):
		return fahrzeug_bauen(v, store, ziel)
	if v == "kp":
		return PRO_SEITEN.bauen(store, ziel)
	if v == "robi":
		return ROBI_SEITEN.bauen(store, ziel)
	var kl := ist_klassisch(v)
	var vs: Dictionary = store.get(v, {}) if store.get(v, {}) is Dictionary else {}
	var model = KL_MODELL.new() if kl else MODELL.new()
	model.name = "laufroboter" if kl else "segmentroboter"
	if kl:
		model.setze_beine(6 if v == "k6" else 4)
	var sp: Dictionary = vs.get("p", {})
	for k in sp:
		if model.p.has(k) and k != "beine":
			model.p[k] = sp[k]
	if kl:
		pass
	elif v in FEST:
		model.p["segmente"] = int(v)
	elif str(int(model.p["segmente"])) in FEST:
		model.p["segmente"] = 8
	var pose := str(vs.get("pose", "stehen" if kl else "gerade"))
	ziel.add_child(model)
	var bew = KL_BEWEGUNG.new() if kl else BEWEGUNG.new()
	bew.m = model
	var rs0: Dictionary = RUND_START.get(v, {})
	for k in rs0:
		bew.set(k, rs0[k])
	var sb: Dictionary = vs.get("bew", {})
	for k in BEW_KEYS:
		if sb.has(k):
			bew.set(k, sb[k])
	if v == "8" and bew.ring_methode == "c" and is_equal_approx(bew.spur_rollen, SPUR_8_ALT):
		bew.spur_rollen = SPUR_8
	var anz = ANZEIGE.new()
	anz.name = "anzeige"
	anz.m = model
	ziel.add_child(anz)
	var ki = KI.new()
	ki.m = model
	ki.bew = bew
	ki.anz = anz
	ki.labor = labor
	bew.ki = ki
	var kl_ = null
	if mit_lernen and ResourceLoader.exists(KI_LERNEN):
		kl_ = load(KI_LERNEN).new()
		kl_.set("ki", ki)
		kl_.set("labor", labor)
		ki.lernen = kl_
	return {"model": model, "bew": bew, "anz": anz, "ki": ki, "ki_lernen": kl_, "pose": pose}


static func groesse_setzen(model, bew, anz, ki, v: float) -> void:
	"""Grösse 1×, 2× oder 4× (danach neu bauen): die Steuerungen bekommen bei 2× / 4× den Stellvertreter, der in den Massen des
	kleinen Roboters antwortet (roboter_masse.gd); die Fahrzeuge rechnen das selbst um"""
	model.set_groesse(v)
	if model.get("fahrzeug") == true:
		return
	var m = model if model.groesse == 1.0 else model.stellvertreter() if model.has_method("stellvertreter") else MASSE.new(model)
	bew.m = m
	if "m" in ki:
		ki.m = m                                        # (Vierbeiner Pro und Fahrzeuge: ohne Gang-KI)
	anz.m = m
	anz.scale = Vector3.ONE * float(model.groesse)
	bew.set("_corner", {})


static func ziel_rein(model, p):
	"""ein Punkt der Welt in den Massen, in denen die Bewegung rechnet (Laufroboter 2× / 4×)"""
	return p if model.get("fahrzeug") == true else (p as Vector3) / float(model.g)


static func fahrzeug_bauen(v: String, store: Dictionary, ziel: Node3D) -> Dictionary:
	"""Quad / Mover (roboter_fahrzeug_*.gd) mit den gespeicherten Werten; keine Gang-KI (KiAus: dieselben Aufrufe ohne Wirkung)"""
	var vs: Dictionary = store.get(v, {}) if store.get(v, {}) is Dictionary else {}
	var wagen := v == "wagen"
	var model = FZ_WAGEN.new() if wagen else FZ_MODELL.new()
	model.name = "fahrzeug"
	model.setze_art(v)
	var sp: Dictionary = vs.get("p", {})
	for k in sp:
		if model.p.has(k):
			if model.p[k] is Array:
				if sp[k] is Array and (sp[k] as Array).size() == (model.p[k] as Array).size():
					model.p[k] = (sp[k] as Array).map(func(x): return float(x))
			else:
				model.p[k] = float(sp[k])
	if wagen:
		model.soc = float(model.p["akku_stand"])
	ziel.add_child(model)
	var bew = FZ_WAGEN_BEWEGUNG.new() if wagen else FZ_BEWEGUNG.new()
	bew.m = model
	var sb = vs.get("bew", {})
	bew.laden(sb if sb is Dictionary else {})
	bew.gang = bew.gang
	var anz = FZ_ANZEIGE.new()
	anz.name = "anzeige"
	anz.m = model
	ziel.add_child(anz)
	var ki = FZ_BEWEGUNG.KiAus.new()
	bew.ki = ki
	return {"model": model, "bew": bew, "anz": anz, "ki": ki, "ki_lernen": null, "pose": "stehen"}


func _load_store() -> void:
	if _store_loaded:
		return
	_store_loaded = true
	if FileAccess.file_exists(SPEICHER):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SPEICHER))
		if typeof(d) == TYPE_DICTIONARY:
			_store = d
	variante = variante_aus(_store.get("aktiv", "8"))
	var sm := str(_store.get("symbole", SYMBOLE.STANDARD))
	symbol_modus = sm if sm in SYMBOLE.MODI.map(func(x): return x[0]) else SYMBOLE.STANDARD


func _save_store() -> void:
	if model == null:
		return
	var b := {}
	if fahrzeug():
		b = bew.werte()
		_store["fz_hang"] = {"grad": hang_grad, "boden": hang_boden}
	for k in ([] if fahrzeug() else BEW_KEYS + (["knie_auto"] if pro() else ROBI_SEITEN.KEYS if robi() else [])):
		b[k] = bew.get(k)
	var old: Dictionary = _store.get(variante, {})
	_store[variante] = {"p": model.p.duplicate(), "pose": last_pose, "bew": b, "groesse": groesse, "ansicht": {"pip": pip, "info": info_on}, "rund": rund_summary() if not rund_rows.is_empty() else old.get("rund", []),
			"rund_best": rund_best if rund_best != "" else str(old.get("rund_best", ""))}
	_store["aktiv"] = variante
	_store["symbole"] = symbol_modus
	var f := FileAccess.open(SPEICHER, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(_store, " "))
	_dirty_t = -1.0


func mark_dirty() -> void:
	_dirty_t = 2.0


func set_variante(v: String) -> void:
	"""switch 8 ↔ 4 segments: the current values are kept for later, the other variant comes with its own"""
	v = variante_aus(v)
	if v == variante and is_open():
		return
	if ist_gross(variante) and not ist_gross(v):
		dist = 1.9                                    # (the vehicles are seen from farther away)
	var was_open := is_open()
	if was_open:
		_save_store()
		close()
	rund_rows = {}                                   # the measurements belong to their variant (saved above)
	rund_best = ""
	rund_jobs = []
	rund_job = {}
	variante = v
	_store["aktiv"] = v
	if was_open:
		open()


func _start_physics() -> void:
	"""once the viewport is in the tree (joints need node paths): own space settings, then the robot"""
	var sp: RID = vp.find_world_3d().space
	model.space_rid = sp
	PhysicsServer3D.space_set_param(sp, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, MODELL.LOESER)
	PhysicsServer3D.area_set_param(sp, PhysicsServer3D.AREA_PARAM_GRAVITY, gravity)
	_rebuild(true)


func _rebuild(new_pose: bool) -> void:
	"""after a change of the shape: build again, the robot stands at the start in the last pose"""
	MODELL.raum_werte(model.space_rid, 1.0 if fahrzeug() else float(model.groesse))
	if fahrzeug():
		model.build(_fz_start(fz_ort), {})
		if fz_seiten != null:
			fz_seiten.je_rad_nachziehen()
		return
	var keep: Dictionary = {} if new_pose else model.targets()
	model.build(starts.get("start", Transform3D()), {})
	if new_pose or keep.is_empty() or keep.size() != model.servos.size():
		bew.apply(bew.pose(last_pose))
	else:
		bew.apply(keep)
	model.place(true)
	_fill_servo_sliders()
	_paint_ring()


func _fz_start(ort: String) -> Transform3D:
	"""where the vehicle is placed for this lane (the Wanderwagen needs room in front of it: the hiker)"""
	var xf: Transform3D = starts.get(ort, starts.get("fz_start", Transform3D()))
	return model.start_anpassen(ort, xf) if model.has_method("start_anpassen") else xf


func _physics_process(dt: float) -> void:
	if not is_open() or model == null or paused:
		return
	# keyboard, controller and mouse joystick (roboter_steuerung.gd): smooth [strafe + links, forward, turn + links]
	var wasd: Vector3 = steu.tick(dt) if steu != null else Vector3.ZERO
	if fahrzeug():                                       # Quad / Mover: drive command -> wheels (roboter_fahrzeug_bewegung.gd)
		var cf := wasd if wasd != Vector3.ZERO else manual
		if cf != Vector3.ZERO:
			bew.goal = null if wasd != Vector3.ZERO else bew.goal
			bew.mode = "gang"
		cf = auto.tick(dt * float(model.zeit()), cf)
		bew.cmd = cf
		bew.bremse = steu.bremse if steu != null else 0.0
		bew.step(dt)
		model.step(dt)
		return
	if pro_seiten != null:
		pro_seiten.steuern(dt)
	var dz: float = dt * float(model.zeit())             # (bigger robots: their clock runs slower, roboter_masse.gd)
	if steu != null and steu.koerper:
		if pro():
			bew.nur_fuesse(dz)
		steu.koerper_step(dz)                            # «Körper verschieben»: the feet stand, the body moves
	else:
		if wasd != Vector3.ZERO and bew.mode not in ["gang", "ring"]:
			if model.latch["state"] == "locked":
				bew.start_ring()
			else:
				bew.start_gang(bew.gang)
		var c: Vector3 = wasd if wasd != Vector3.ZERO else manual
		if variante == "k6" and auto.zustand in ["frei", "steht"] and bew.klettert_selbst(c):
			auto.neu()                                       # (Power-Mode an und vor ihm Felsstufen, die er schafft: er klettert selbst)
		else:
			c = auto.tick(dz, c)
		bew.cmd = c
		bew.keys = Vector2(clampf(c.z + c.x, -1.0, 1.0), c.y)       # in the ring: A / D and Q / E both steer
		ki.setze_befehl(Vector3(c.y, c.x, c.z))                  # Gang-KI: the drive command (also from the stick / controller)
		ki.step(dz)
		if ki_lernen != null:
			ki_lernen.tick(dz)
		bew.step(dz)
		ki.vorne_neigen()
	model.step(dt)
	if not terrain.is_empty():
		_terrain_step(dt)
	if not rund_job.is_empty() or not rund_jobs.is_empty():
		_rund_step(dt)


func _process(dt: float) -> void:
	if not is_open():
		return
	if model.com().y < -2.5:                              # (over the edge of the lab floor: fast and big robots reach it)
		reset()
		melde(T.t("Über den Rand gefahren: er steht wieder am Start."))
	if _dirty_t > 0.0:
		_dirty_t -= dt
		if _dirty_t <= 0.0:
			_save_store()
	if _rebuild_t > 0.0:
		_rebuild_t -= dt
		if _rebuild_t <= 0.0:
			_rebuild(false)
			_refresh_form_info()
	_camera(dt)
	_layout_overlay()
	if steu != null:
		steu.process(dt)
	_anz_t -= dt
	if _anz_t <= 0.0 and anz != null:
		_anz_t = 0.1
		anz.goal = bew.goal if bew.mode == "gang" and not bew.goal_reached else null
		anz.update_all()
		var c: Vector3 = model.com()
		var dv := Vector2(c.x - _last_com.x, c.z - _last_com.z).length() / 0.1
		speed = lerpf(speed, dv, 0.3) if dv < 3.0 * (4.0 if power or groesse > 1.0 else 1.0) else speed
		_last_com = c
	_ui_t -= dt
	if _ui_t <= 0.0:
		_ui_t = 0.2
		_refresh()


# ---- Kamera ---------------------------------------------------------------------------------------------------------------
func set_view(v: String) -> void:
	view = v if v in VIEWS.map(func(x): return x[0]) else "frei"
	for x in VIEWS:
		var b: Button = _w.get("view_" + x[0])
		if b != null:
			_paint_btn(b, x[0] == view)
	if is_inside_tree():
		for n in get_tree().get_nodes_in_group("roboter_schild"):
			(n as Node3D).visible = view in ["frei", "roboter"]
	_paint_chips()
	if pip_box != null:
		pip_box.visible = pip and view != "roboter"
		pip_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if pip_box.visible else SubViewport.UPDATE_DISABLED


func _camera(dt: float) -> void:
	if model == null or not model.built_ok:
		return
	var c: Vector3 = model.com()
	if follow:
		target = target.lerp(Vector3(c.x, maxf(0.05, c.y), c.z), clampf(dt * 3.0, 0.0, 1.0))
	var length: float = model.pitch_len() * model.n()
	match view:
		"seite":
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = maxf(0.4, length * 1.3) * dist / 1.9
			cam.global_transform = Transform3D(Basis(), target + Vector3(0, 0.25, 1.2))   # close: the other lanes lie behind the camera
			cam.look_at(target + Vector3(0, 0.25, 0), Vector3.UP)
		"oben":
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = maxf(0.4, length * 1.4) * dist / 1.9
			cam.global_transform = Transform3D(Basis(), target + Vector3(0, 9.0, 0.001))
			cam.look_at(target, Vector3.FORWARD)
		"roboter":
			cam.projection = Camera3D.PROJECTION_PERSPECTIVE
			cam.fov = 70.0
			if model.robot_cam != null:
				cam.global_transform = model.robot_cam.global_transform
		_:
			cam.projection = Camera3D.PROJECTION_PERSPECTIVE
			cam.fov = 50.0
			var r := deg_to_rad(yaw)
			var pt := deg_to_rad(pitch)
			var off: Vector3 = Vector3(cos(pt) * sin(r), sin(pt), cos(pt) * cos(r)) * dist * model.g   # (2 × / 4 ×: from farther away, same picture)
			cam.global_transform = Transform3D(Basis(), target + off)
			cam.look_at(target, Vector3.UP)
	if pip_cam != null and model.robot_cam != null:
		pip_cam.global_transform = model.robot_cam.global_transform


func _view_input(ev: InputEvent) -> void:
	if ev is InputEventScreenTouch:                      # two fingers: pinch = zoom, move = pan (one finger = the mouse)
		var tch := ev as InputEventScreenTouch
		if tch.pressed:
			_touches[tch.index] = tch.position
		else:
			_touches.erase(tch.index)
		_pinch = 0.0
		if _touches.size() >= 2:
			_drag = 0
		return
	if ev is InputEventScreenDrag and _touches.size() >= 2:
		var dr := ev as InputEventScreenDrag
		var old_mid: Vector2 = (_touches.values()[0] + _touches.values()[1]) * 0.5
		_touches[dr.index] = dr.position
		var p: Array = _touches.values()
		var dd: float = (p[0] as Vector2).distance_to(p[1])
		if _pinch > 0.0 and dd > 1.0:
			dist = clampf(dist * _pinch / dd, 0.3, 25.0)
		_pinch = dd
		var mid: Vector2 = ((p[0] as Vector2) + (p[1] as Vector2)) * 0.5
		var rel := mid - old_mid
		follow = false
		target -= (cam.global_transform.basis.x * rel.x - cam.global_transform.basis.y * rel.y) * dist * model.g * 0.0016
		return
	if _touches.size() >= 2 and (ev is InputEventMouseMotion or ev is InputEventMouseButton):
		return                                           # the emulated mouse of the first finger does not turn meanwhile
	if ev is InputEventMouseButton:
		var mb := ev as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom(1)
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom(-1)
		elif mb.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_drag = mb.button_index if mb.pressed else 0
			if mb.button_index == MOUSE_BUTTON_LEFT:
				if mb.pressed:
					_press = mb.position
				elif mb.position.distance_to(_press) < 5.0 and view != "roboter":
					click_goal(mb.position)
	elif ev is InputEventMouseMotion and _drag != 0:
		var rel := (ev as InputEventMouseMotion).relative
		if _drag == MOUSE_BUTTON_LEFT and view == "frei":
			yaw -= rel.x * 0.35
			pitch = clampf(pitch + rel.y * 0.3, -5.0, 88.0)
		elif _drag != MOUSE_BUTTON_LEFT or view in ["seite", "oben"]:
			follow = false
			_paint_toggles()
			var k: float = dist * model.g * 0.0016
			var right := cam.global_transform.basis.x
			var upv := cam.global_transform.basis.y
			target -= (right * rel.x - upv * rel.y) * k
			if view == "oben":
				target.y = maxf(target.y, 0.0)


func click_goal(pos: Vector2) -> void:
	"""a short click in the 3D view: the point on the floor becomes the goal of the automatic walk"""
	var o := cam.project_ray_origin(pos)
	var d := cam.project_ray_normal(pos)
	var hit = world.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 60.0, 1))
	var p: Vector3
	if not hit.is_empty():
		p = hit["position"]
	elif absf(d.y) > 1e-4 and -o.y / d.y > 0.0:
		p = o + d * (-o.y / d.y)
	else:
		return
	set_goal(p)


func set_goal(p: Vector3) -> void:
	auto.neues_ziel()
	bew.set_goal(ziel_rein(model, p))
	_paint_gang()


func zoom(dir: int) -> void:
	dist = clampf(dist * (0.88 if dir > 0 else 1.0 / 0.88), 0.3, 25.0)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and steu != null:
		steu.loslassen()                                 # nothing stays held when the window loses the focus


func feedback_oeffnen() -> void:
	"""the form «Feedback» (roboter_feedback.gd) over the lab; the keys belong to it while it is open"""
	if feedback_dlg == null:
		feedback_dlg = load("res://scripts/roboter_feedback.gd").new()
		feedback_dlg.labor = self
		feedback_dlg.theme = win.theme if win != null else UI.theme()
		layer.add_child(feedback_dlg)
	if steu != null:
		steu.loslassen()
	feedback_dlg.open()


func _input(ev: InputEvent) -> void:
	if feedback_dlg != null and feedback_dlg.visible:   # the form has the keyboard (text, contact; Esc closes it)
		return
	if is_open() and steu != null and steu.input(ev):    # bindings of the profile (roboter_steuerung.gd) first
		get_viewport().set_input_as_handled()
		return
	if not is_open() or not (ev is InputEventKey):
		return
	var k := ev as InputEventKey
	get_viewport().set_input_as_handled()            # the lab has the keyboard while it is open
	if not k.pressed or k.echo or k.ctrl_pressed or k.alt_pressed or k.meta_pressed:
		return
	match k.keycode:
		KEY_ESCAPE:
			close()
		KEY_1:
			set_view("frei")
		KEY_2:
			set_view("seite")
		KEY_3:
			set_view("oben")
		KEY_4:
			set_view("roboter")
		KEY_G:
			if bew.mode == "gang":
				stop_all()
			else:
				bew.start_gang(bew.gang)
				_paint_gang()
		KEY_P:
			set_paused(not paused)
		KEY_F:
			set_hold(not model.hold)
		KEY_K:
			set_pip(not pip)
		KEY_H:
			set_panel(not _panel_on)
		KEY_I:
			set_info(not info_on)
		KEY_PLUS, KEY_KP_ADD, KEY_EQUAL:
			zoom(1)
		KEY_MINUS, KEY_KP_SUBTRACT:
			zoom(-1)


# ---- Aktionen -------------------------------------------------------------------------------------------------------------
func set_paused(on: bool) -> void:
	paused = on
	if model != null and model.space_rid.is_valid():
		PhysicsServer3D.space_set_active(model.space_rid, not on)
	_paint_toggles()


func set_hold(on: bool) -> void:
	model.set_hold(on)
	_paint_toggles()


func set_info(on: bool) -> void:
	info_on = on
	var ip: Control = _w.get("info_box")
	if ip != null:
		ip.visible = on
	_paint_chips()
	_paint_toggles()
	mark_dirty()


func set_panel(on: bool) -> void:
	_panel_on = on
	var p: Control = _w.get("panel")
	if p != null:
		p.visible = on
	_paint_chips()


func set_pip(on: bool) -> void:
	mark_dirty()
	pip = on
	set_view(view)
	_paint_toggles()


func set_groesse(v: float) -> void:
	"""Knopf «Grösse» 1× / 2× / 4× (Nr. sim-67): gleiche Form, Gewicht, Kraft und Tempo wachsen mit; er steht danach neu am Start"""
	stop_all()
	groesse_setzen(model, bew, anz, ki, v)
	groesse = model.groesse
	starts.merge(GELAENDE.autopower(world, groesse), true)
	if fahrzeug() and fz_ort.begins_with("ap_"):
		fz_ort = "fz_start"
	if pro():
		bew.aufgestellt()
	_rebuild(true)
	ki_neu()
	mark_dirty()
	follow = true
	target = model.com()
	_paint_kraft()


func ki_neu() -> void:
	if ki != null and ki.has_method("neu_start"):
		ki.neu_start()


func set_power(on: bool) -> void:
	"""Knopf «Power-Mode»: stärkere und schnellere Antriebe, er geht schneller, die Gelenke leuchten"""
	power = on
	model.set_power(on)
	bew.set_power(on)
	_paint_kraft()


func set_autopower(on: bool) -> void:
	"""Schalter «Auto-Power» (Nr. sim-68, roboter_autopower.gd)"""
	auto.schalten(on)
	_paint_kraft()


func ap_hinstellen(k: String) -> void:
	"""vor eine der drei Bahnen zum Ausprobieren von Auto-Power"""
	stop_all()
	if fahrzeug():
		fz_ort = k
		model.root_xf = _fz_start(k)
		model.root_xf.origin.x -= 1.4 * groesse               # (mehr Anlauf zum Lenken; beim Wanderwagen geht die Figur voraus)
		model.place(true)
	else:
		model.root_xf = starts[k]
		apply_pose("stehen" if klassisch() else "gerade", true)
	follow = true
	target = model.com()


func _paint_kraft() -> void:
	for v in MODELL.GROESSEN:
		var b: Button = _w.get("groesse_%d" % int(v))
		if b != null:
			_paint_btn(b, is_equal_approx(v, groesse))
	var pb: Button = _w.get("power_btn")
	if pb != null:
		_paint_btn(pb, power)
	var ab: Button = _w.get("autopower_btn")
	if ab != null and auto != null:
		_paint_btn(ab, auto.an)


func stop_all() -> void:
	auto.halt()
	bew.stop()
	manual = Vector3.ZERO
	var ts: Dictionary = _w.get("turn_sl", {})
	if not ts.is_empty():
		(ts["sl"] as HSlider).set_value_no_signal(0.0)
	_paint_gang()
	_sync_servo_sliders()


func start_gang(g: String) -> void:
	bew.start_gang(g)
	if manual.y == 0.0 and bew.goal == null:
		manual.y = 1.0
	_paint_gang()


func start_ablauf(name: String) -> void:
	bew.start_ablauf(name)
	_paint_gang()


func reset() -> void:
	auto.halt()
	if pro():
		bew.aufgestellt()
	bew.stop()
	manual = Vector3.ZERO
	model.place(true)
	follow = true
	_paint_toggles()


func set_ring_methode(me: String) -> void:
	"""Methode fürs Rollen; der 8-Segmenter stellt die Beine nur bei «c» weit aus, a und b behalten ihre schmale Spur"""
	if variante == "8" and me != bew.ring_methode:
		if me != "c" and is_equal_approx(bew.spur_rollen, SPUR_8):
			bew.spur_rollen = SPUR_8_ALT
		elif me == "c" and is_equal_approx(bew.spur_rollen, SPUR_8_ALT):
			bew.spur_rollen = SPUR_8
	bew.ring_methode = me


func ring_ok() -> bool:
	return model != null and model.ring_ok()


func apply_pose(name: String, snap := false) -> void:
	if name == "ring" and not ring_ok():
		return                                       # 2 / 3 Segmente: kein Ring
	if name != "ring" and not snap and model.latch["state"] != "open":
		ring_oeffnen(name)                                 # never straighten against the closed latch: open it first
		return
	if name == "ring":
		bew.latch_restore()
	last_pose = name
	mark_dirty()
	bew.mode = ""
	bew.goal = null
	if pro() and snap:
		bew.aufgestellt()
	bew.apply(bew.pose(name))
	if snap:
		model.place(true)
	_sync_servo_sliders()


func ring_oeffnen(to := "gerade") -> void:
	"""Knopf «Ring öffnen (gerade)» (Besitzer 28.11.2026): Bewegung stoppen, Riegel auf, in 4.5 s weich in die Haltung `to`;
	«Riegel darf schliessen (Ring)» gilt wieder, sobald die Enden weit genug auseinander sind (roboter_bewegung.gd)"""
	manual = Vector3.ZERO
	var ts: Dictionary = _w.get("turn_sl", {})
	if not ts.is_empty():
		(ts["sl"] as HSlider).set_value_no_signal(0.0)
	last_pose = to
	mark_dirty()
	bew.start_oeffnen(to)
	_paint_gang()
	_sync_servo_sliders()


func set_gravity(g: float) -> void:
	gravity = clampf(g, 0.0, 30.0)
	if model != null and model.space_rid.is_valid():
		PhysicsServer3D.area_set_param(model.space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY, gravity)


func set_shape(key: String, v: float) -> void:
	if fahrzeug():
		model.set_param(key, v)
		mark_dirty()
		var dd: Dictionary = _w.get("form_" + key, {})
		var nv: float = float(model.p[key]) if model.p.has(key) else v
		if not dd.is_empty() and not is_equal_approx((dd["sl"] as HSlider).value, nv):
			(dd["sl"] as HSlider).set_value_no_signal(nv)
			(dd["val"] as Label).text = (dd["fmt"] as Callable).call(nv).strip_edges()
		if key in ["feder", "daempfer"] and fz_seiten != null:
			fz_seiten.je_rad_nachziehen()
		if model.braucht_neubau(key):
			_rebuild_t = 0.4
		return
	if key == "segmente" and variante in FEST:
		v = float(variante)                          # the 6-, 4-, 3- and 2-segment variants keep their number
	model.set_param(key, v)
	mark_dirty()
	var d: Dictionary = _w.get("form_" + key, {})
	if not d.is_empty() and not is_equal_approx((d["sl"] as HSlider).value, float(model.p[key])):
		(d["sl"] as HSlider).set_value_no_signal(float(model.p[key]))
		(d["val"] as Label).text = (d["fmt"] as Callable).call(float(model.p[key])).strip_edges()
	if key in ["reibung"]:
		for b in model.bodies:
			((b["rb"] as RigidBody3D).physics_material_override as PhysicsMaterial).friction = float(model.p["reibung"])
	elif key in ["moment_koerper", "moment_bein", "tempo_servo"] or ((pro() or robi()) and key.begins_with("moment_")):
		pass                                         # read every physics step
	else:
		_rebuild_t = 0.4                             # build again when the slider rests
	_refresh_form_info()


# ---- Bedienfeld -----------------------------------------------------------------------------------------------------------
func _build_ui() -> void:
	win = Control.new()
	win.set_anchors_preset(Control.PRESET_FULL_RECT)
	win.theme = main.ui_root.theme if main != null and main.ui_root != null else UI.theme()
	layer.add_child(win)
	var bg := ColorRect.new()
	bg.color = UI.BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	win.add_child(bg)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.add_theme_constant_override("separation", 0)
	win.add_child(row)
	# 3D view (the overlays are siblings above the container)
	var area := Control.new()
	area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(area)
	_w["area"] = area
	vpc = SubViewportContainer.new()
	vpc.stretch = true
	vpc.set_anchors_preset(Control.PRESET_FULL_RECT)
	vpc.mouse_filter = Control.MOUSE_FILTER_STOP
	vpc.gui_input.connect(_view_input)
	vpc.set_meta("rad_zoom", "roboter")
	area.add_child(vpc)
	vpc.add_child(vp)
	_overlay(area)
	# panel
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(PANEL_W, 0)
	panel.add_theme_stylebox_override("panel", UI.box(UI.PANEL, UI.LINE, 0, 10, 1))
	row.add_child(panel)
	_w["panel"] = panel
	KF.fenster.call_deferred(main, panel, {"rund": 0, "rand": 12, "bauen": _stil_neu})   # (above «Hell» of the panel behind)
	layer.layer = 63 if UI.kacheln else 62
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 8)
	panel.add_child(pv)
	# Kopf (Besitzer 28.11.2026): eigenes Roboter-Symbol und Name in Orange (wie die Kupplung), rechts die Nummer des Simulators
	var hd := HBoxContainer.new()
	hd.add_theme_constant_override("separation", 8)
	pv.add_child(hd)
	var logo := _icon("roboter", AKZENT, Vector2(26, 26))
	logo.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hd.add_child(logo)
	var tl := Label.new()
	tl.text = T.t("Roboter-Labor")
	tl.add_theme_font_override("font", UI.heading_font())
	tl.add_theme_font_size_override("font_size", 17)
	tl.add_theme_color_override("font_color", AKZENT)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hd.add_child(tl)
	KF.titel(tl)
	_w["titel"] = tl
	if feedback_on:                                   # Besitzer 29.11.2026: «Feedback» over MoveEye at the host (roboter_feedback.gd)
		var fbb := Button.new()
		fbb.focus_mode = Control.FOCUS_NONE
		fbb.tooltip_text = T.t("Feedback zum Roboter-Labor")
		fbb.custom_minimum_size = Vector2(0, 32)
		var fh := HBoxContainer.new()
		fh.set_anchors_preset(Control.PRESET_FULL_RECT)
		fh.alignment = BoxContainer.ALIGNMENT_CENTER
		fh.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fh.add_theme_constant_override("separation", 4)
		var fi := FB_ICONS.icon("chat", UI.TXT, 16.0)
		fi.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		fh.add_child(fi)
		var fl := Label.new()
		fl.text = T.t("Feedback")
		fl.add_theme_font_size_override("font_size", 12)
		fh.add_child(fl)
		fbb.add_child(fh)
		fbb.custom_minimum_size.x = fh.get_combined_minimum_size().x + 14
		fbb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		fbb.pressed.connect(feedback_oeffnen)
		hd.add_child(fbb)
		_w["feedback"] = fbb
	var ver := UI.small(T.t("Sim %s") % sim_version())
	ver.autowrap_mode = TextServer.AUTOWRAP_OFF
	ver.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hd.add_child(ver)
	_w["version"] = ver
	var x := _close_btn(UI.TXT, T.t("Schliessen (Esc)"), close)
	x.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	x.set_meta("k_x", true)
	hd.add_child(x)
	var akz := ColorRect.new()                        # a thin orange line under the head: the lab at a glance
	akz.color = AKZENT
	akz.custom_minimum_size = Vector2(0, 2)
	pv.add_child(akz)
	var sub := UI.small(T.t("Gepäckwagen, den eine Figur zieht – Hilfe, Bremsen und Akku ausprobieren") if variante == "wagen"
			else T.t("Fahrzeug mit Rädern – Lenkung, Federung und Fahrdynamik ausprobieren") if fahrzeug()
			else T.t("Zweibeiner – hält sich selbst im Gleichgewicht") if robi()
			else (T.t("Laufroboter – Form, Gelenke und Physik ausprobieren") if klassisch() else T.t("Segment-Roboter – Form, Gelenke und Physik ausprobieren")))
	pv.add_child(sub)
	# Modell: one list with a small picture of each model (before: 3 buttons)
	var mr := HBoxContainer.new()
	mr.add_theme_constant_override("separation", 8)
	pv.add_child(mr)
	var ml := Label.new()
	ml.text = T.t("Modell")
	mr.add_child(ml)
	var ob := OptionButton.new()
	ob.focus_mode = Control.FOCUS_NONE
	ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ob.custom_minimum_size = Vector2(0, 36)
	ob.expand_icon = false
	var liste := modell_liste()
	for i in liste.size():
		var mid: String = liste[i][0]
		ob.add_icon_item(modell_bild(mid), T.t(liste[i][1]), i)
		ob.set_item_metadata(i, mid)
		ob.set_item_disabled(i, not bool(liste[i][2]))
		if mid == variante:
			ob.select(i)
	ob.item_selected.connect(func(i: int): set_variante.call_deferred(str(ob.get_item_metadata(i))))
	mr.add_child(ob)
	_w["modell"] = ob
	# 5 tabs, each with a drawn symbol (the font has no emoji)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 4)
	pv.add_child(tabs)
	for tb in TABS:
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(0, 50)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tooltip_text = tx(tb[1])
		b.pressed.connect(set_tab.bind(tb[0]))
		var bv := VBoxContainer.new()
		bv.set_anchors_preset(Control.PRESET_FULL_RECT)
		bv.alignment = BoxContainer.ALIGNMENT_CENTER
		bv.add_theme_constant_override("separation", 1)
		bv.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(bv)
		var ic := _icon("tab_" + tb[0], UI.TXT, Vector2(22, 22))
		ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		bv.add_child(ic)
		var lb := Label.new()
		lb.text = tx(tb[1])
		lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lb.add_theme_font_size_override("font_size", 12)
		lb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bv.add_child(lb)
		b.set_meta("icon", ic)
		b.set_meta("label", lb)
		tabs.add_child(b)
		_w["tab_" + tb[0]] = b
	# search and the three fold buttons, the same parts as in the menu of the simulator (ui_style.gd)
	var tbar := HBoxContainer.new()
	tbar.add_theme_constant_override("separation", 4)
	pv.add_child(tbar)
	var se := UI.search_field(T.t("Einstellung suchen …"))
	se.custom_minimum_size = Vector2(0, 36)
	se.text_changed.connect(suche)
	tbar.add_child(se)
	_w["suche"] = se
	for fk in [["close", "Alle zuklappen"], ["groups", "Nur Gruppen"], ["open", "Alle aufklappen"]]:
		var how: String = fk[0]
		var fb := UI.icon_button(how, T.t(fk[1]))
		fb.custom_minimum_size = Vector2(36, 36)
		fb.pressed.connect(func(): fold_all(how))
		tbar.add_child(fb)
		_w["fold_" + how] = fb
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.set_meta("rad_scroll", true)
	pv.add_child(sc)
	_w["scroll"] = sc
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 8)
	sc.add_child(body)
	var none := UI.small(T.t("Kein Treffer"))
	none.visible = false
	body.add_child(none)
	_w["kein_treffer"] = none
	for tb in TABS:
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 8)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		body.add_child(v)
		_w["page_" + tb[0]] = v
	_gruppen = {}
	if fahrzeug():                                    # Quad / Mover: their own groups in the same 5 tabs (roboter_fahrzeug_seiten.gd)
		fz_seiten = FZ_WAGEN_SEITEN.new() if variante == "wagen" else FZ_SEITEN.new()
		fz_seiten.bauen(self)
		for tb in TABS:
			(_w["page_" + tb[0]] as Control).visible = true
		_panel_w = maxf(PANEL_W, panel.get_combined_minimum_size().x)
		if variante == "wagen":
			pv.add_child(UI.small(T.t("W / S gehen · A / D oder Q / E abbiegen · Leertaste Stopp · G Gehen · 1 – 4 Ansicht · R neu hinstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen")))
			return
		pv.add_child(UI.small(T.t("W / S vor / zurück · A / D oder Q / E lenken (Allradlenkung: A / D seitwärts) · Leertaste Stopp · G Fahren · 1 – 4 Ansicht · R neu hinstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen")))
		return
	fz_seiten = null
	for g in GRUPPEN:
		gruppe(g[0], g[1], g[2])
	_page_kraft(gruppe("kraft"))
	_page_bewegen(gruppe("gang"))
	_page_posen(gruppe("posen"))
	_page_form(gruppe("form"))
	_page_gelenke(gruppe("gelenke"))
	_page_gelaende(gruppe("gelaende"))
	_page_physik(gruppe("physik"))
	_page_ansicht(gruppe("ansicht"))
	_page_anzeigen(gruppe("anzeigen"))
	_page_rund(gruppe("rund"))
	_page_steuerung()
	if pro():
		pro_seiten.seite_arm(gruppe("arm", "Kamera-Arm", "haltung"))
	elif robi():
		pro_seiten.seite_eigen()
	else:
		ki.baue_seite(gruppe("ki"), self)                  # Gang-KI (sim-gang-ki-a / -b): group «Gang-KI» in Fahren
	UI.set_open(gruppe("ki"), false)                    # closed at the start: like the former tab «KI», the picture of what the robot
	                                                   # sees (sehen() + raster) is made only while someone looks at it
	_paint_ring()
	for tb in TABS:                                   # one width for all tabs (the widest), the panel does not jump
		(_w["page_" + tb[0]] as Control).visible = true
	_panel_w = maxf(PANEL_W, panel.get_combined_minimum_size().x)
	var keys := UI.small(T.t("W / S vor / zurück · A / D seitwärts · Q / E drehen · Leertaste Stopp · G Gehen · 1 – 4 Ansicht · R neu aufstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen"))
	pv.add_child(keys)
	if pro():
		pv.add_child(UI.small(T.t("Pfeiltasten Blick der Kamera · C Kamera-Arm · L Licht · U umdrehen · J / B Knie vorne / hinten · V Körper verschieben")))
	if robi():
		pv.add_child(UI.small(T.t(ROBI_SEITEN.TASTEN_TEXT)))


func _overlay(area: Control) -> void:
	var sp := PanelContainer.new()
	sp.position = Vector2(10, 8)
	sp.add_theme_stylebox_override("panel", UI.box(Color(1, 1, 1, 0.72), Color(1, 1, 1, 0.0), 8, 8, 0))
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(sp)
	_w["info_box"] = sp
	var sh := HBoxContainer.new()
	sh.add_theme_constant_override("separation", 6)
	sp.add_child(sh)
	var st := Label.new()
	st.add_theme_font_size_override("font_size", 14)
	st.add_theme_color_override("font_color", Color("#16202c"))
	st.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sh.add_child(st)
	_w["status"] = st
	var sx := _close_btn(Color("#16202c"), T.t("Info ausblenden (I)"), func(): set_info(false))
	sx.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	sh.add_child(sx)
	sp.visible = info_on
	# the bar at the bottom: views, show / hide, hints - it wraps on narrow screens
	var vb := HFlowContainer.new()
	vb.add_theme_constant_override("h_separation", 4)
	vb.add_theme_constant_override("v_separation", 4)
	vb.anchor_left = 0.0
	vb.anchor_right = 1.0
	vb.anchor_top = 1.0
	vb.anchor_bottom = 1.0
	vb.offset_left = 12
	vb.offset_right = -12
	vb.offset_top = -10
	vb.offset_bottom = -10
	vb.grow_vertical = Control.GROW_DIRECTION_BEGIN
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(vb)
	_w["viewbar"] = vb
	for v in VIEWS:
		var b := Button.new()
		b.text = T.t(v[1])
		b.set_meta("sym", v[0])
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(set_view.bind(v[0]))
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		vb.add_child(b)
		_w["view_" + v[0]] = b
	for c in [["chip_pip", "Kamera", "Kamerabild ein / aus (K)", func(): set_pip(not pip), "bild_klein"],
			["chip_info", "Info", "Info-Feld ein / aus (I)", func(): set_info(not info_on), "info"],
			["chip_panel", "Bedienfeld", "Bedienfeld ein / aus (H)", func(): set_panel(not _panel_on), "bedienfeld"]]:
		var b := Button.new()
		b.text = T.t(c[1])
		b.set_meta("sym", c[4])
		b.tooltip_text = T.t(c[2])
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(c[3])
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		vb.add_child(b)
		_w[c[0]] = b
	var hint := UI.small(T.t("1 Finger: drehen · 2 Finger: zoomen, verschieben") if touch
			else T.t("ziehen = drehen · rechts ziehen = verschieben · Rad = zoomen"), Color("#2a3644"))
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.custom_minimum_size = Vector2(160, 0)
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	vb.add_child(hint)
	_w["hint"] = hint
	# the picture of the front camera (bottom right of the view, smaller on narrow screens)
	pip_vp = SubViewport.new()
	pip_vp.size = Vector2i(320, 200)
	pip_vp.world_3d = vp.find_world_3d()
	pip_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	pip_cam = Camera3D.new()
	pip_cam.fov = 70.0
	pip_cam.near = 0.01
	pip_cam.current = true
	pip_vp.add_child(pip_cam)
	add_child_pip()
	KF.fenster.call_deferred(main, sp, {})
	KF.fenster.call_deferred(main, vb, {"einzeln": true})
	hint.set_meta("k_lassen", true)
	sx.set_meta("k_x", true)
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UI.box(UI.PANEL, UI.ACC, 8, 4, 2))
	box.anchor_left = 1.0
	box.anchor_right = 1.0
	box.anchor_top = 1.0
	box.anchor_bottom = 1.0
	box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.offset_right = -12
	box.offset_left = -12
	box.offset_bottom = -60
	box.offset_top = -60
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(box)
	var bv := VBoxContainer.new()
	box.add_child(bv)
	var ch := HBoxContainer.new()
	bv.add_child(ch)
	var cl := UI.small(T.t("Roboter-Kamera"), UI.TXT)
	cl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ch.add_child(cl)
	ch.add_child(_close_btn(UI.TXT, T.t("Kamerabild ausblenden (K)"), func(): set_pip(false)))
	ch.get_child(1).set_meta("k_x", true)
	KF.fenster.call_deferred(main, box, {"rand": 8})
	var tr := TextureRect.new()
	tr.texture = pip_vp.get_texture()
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_SCALE
	tr.custom_minimum_size = Vector2(320, 200)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bv.add_child(tr)
	KF.bild(tr)
	_w["pip_tex"] = tr
	pip_box = box


func _close_btn(col: Color, tip: String, cb: Callable) -> Button:
	"""a small drawn cross to hide a field (the font has no «✕»; bigger for a finger on touch screens)"""
	var b := Button.new()
	b.flat = true
	b.tooltip_text = tip
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_STOP
	b.custom_minimum_size = Vector2(36, 32) if touch else Vector2(22, 20)
	var d := _icon("kreuz", col, Vector2.ZERO)
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(d)
	b.pressed.connect(cb)
	return b


static func tx(de: String) -> String:
	"""T.t with a context for a word that means something else elsewhere: «Labor|Bauen» = «Bauen» here (en «Build»,
	not «Build yourself» of Mehr → Bauen); in German the part before «|» is dropped"""
	var s := T.t(de)
	return s.substr(s.find("|") + 1) if s.begins_with("Labor|") else s


func sim_version() -> String:
	"""the number of the simulator (main.gd VERSION) for the head of the lab"""
	if main != null and main.has_method("sim_version"):     # the lab on its own in the browser (labor_web.gd, without main.gd)
		return str(main.sim_version())
	var s: Script = main.get_script() if main != null else null
	if s == null:
		s = load("res://scripts/main.gd")
	return str(s.get_script_constant_map().get("VERSION", "")) if s != null else ""


func _icon(kind: String, col: Color, sz: Vector2) -> Control:
	"""a drawn symbol (no font needed - the same on every PC); col in meta «col», redraw after a change"""
	var d := Control.new()
	d.custom_minimum_size = sz
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.set_meta("col", col)
	d.draw.connect(func(): draw_icon(d, kind, d.get_meta("col")))
	return d


static func draw_icon(d: Control, kind: String, col: Color) -> void:
	var c := d.size / 2.0
	var s := minf(d.size.x, d.size.y) / 22.0              # drawn for 22 px
	var w := 2.0 * maxf(0.8, s)
	match kind:
		"roboter":                                       # the logo: head with two eyes and an antenna, the body as a segment chain
			d.draw_rect(Rect2(c + Vector2(-7, -6) * s, Vector2(14, 9) * s), col, false, w)
			d.draw_circle(c + Vector2(-3, -1.5) * s, 1.6 * s, col)
			d.draw_circle(c + Vector2(3, -1.5) * s, 1.6 * s, col)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, -6) * s, c + Vector2(0, -9.5) * s]), col, w)
			d.draw_circle(c + Vector2(0, -10) * s, 1.5 * s, col)
			for i in 3:
				d.draw_rect(Rect2(c + Vector2(-8.5 + i * 6.0, 5) * s, Vector2(5, 4) * s), col)
			d.draw_polyline(PackedVector2Array([c + Vector2(-9, 9) * s, c + Vector2(-10.5, 11) * s]), col, w * 0.7)
			d.draw_polyline(PackedVector2Array([c + Vector2(9, 9) * s, c + Vector2(10.5, 11) * s]), col, w * 0.7)
		"kreuz":
			d.draw_polyline(PackedVector2Array([c + Vector2(-4, -4) * s, c + Vector2(4, 4) * s]), col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-4, 4) * s, c + Vector2(4, -4) * s]), col, w, true)
		"tab_fahren":                                    # joystick: base, stick, knob
			d.draw_rect(Rect2(c + Vector2(-8, 5) * s, Vector2(16, 4) * s), col, false, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 5) * s, c + Vector2(2.5, -3) * s]), col, w)
			d.draw_circle(c + Vector2(3, -5) * s, 3.2 * s, col)
		"tab_haltung":                                   # a standing person
			d.draw_circle(c + Vector2(0, -7.5) * s, 2.6 * s, col)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, -4) * s, c + Vector2(0, 3) * s]), col, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(-6, -1.5) * s, c + Vector2(6, -1.5) * s]), col, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 3) * s, c + Vector2(-4, 10) * s]), col, w)
			d.draw_polyline(PackedVector2Array([c + Vector2(0, 3) * s, c + Vector2(4, 10) * s]), col, w)
		"tab_bauen":                                     # a wrench
			d.draw_polyline(PackedVector2Array([c + Vector2(-7, 7) * s, c + Vector2(2, -2) * s]), col, w * 1.5, true)
			d.draw_arc(c + Vector2(4.5, -4.5) * s, 4.4 * s, -PI / 4.0 + 0.95, -PI / 4.0 + TAU - 0.95, 16, col, w * 1.1, true)
		"tab_welt":                                      # a globe
			d.draw_arc(c, 8.5 * s, 0, TAU, 32, col, w, true)
			d.draw_polyline(PackedVector2Array([c + Vector2(-8.5, 0) * s, c + Vector2(8.5, 0) * s]), col, w * 0.7)
			var pts := PackedVector2Array()
			for i in 17:
				var a := -PI / 2.0 + PI * i / 16.0
				pts.append(c + Vector2(cos(a) * 4.0, sin(a) * 8.5) * s)
			d.draw_polyline(pts, col, w * 0.7, true)
			var pts2 := PackedVector2Array()
			for p in pts:
				pts2.append(Vector2(2.0 * c.x - p.x, p.y))
			d.draw_polyline(pts2, col, w * 0.7, true)
		"tab_messen":                                    # bar chart
			d.draw_polyline(PackedVector2Array([c + Vector2(-9, 9) * s, c + Vector2(9, 9) * s]), col, w * 0.7)
			for e in [[-7.0, 6.0], [-2.0, 11.0], [3.0, 16.0]]:
				d.draw_rect(Rect2(c + Vector2(e[0], 8.0 - e[1]) * s, Vector2(4, e[1]) * s), col)
		"stopp":
			d.draw_rect(Rect2(c - Vector2(5, 5) * s, Vector2(10, 10) * s), col)
		"dreh_l", "dreh_r":                              # turn on the spot: an arc with an arrow head (clockwise = right)
			var mx := -1.0 if kind == "dreh_l" else 1.0          # left = the mirror picture
			var pts := PackedVector2Array()
			var a0 := -PI * 0.85
			var a1 := PI * 0.45
			for k in 21:
				var a := lerpf(a0, a1, k / 20.0)
				pts.append(c + Vector2(cos(a) * mx, sin(a)) * 6.5 * s)
			d.draw_polyline(pts, col, w, true)
			var endp := c + Vector2(cos(a1) * mx, sin(a1)) * 6.5 * s
			var tang := Vector2(-sin(a1) * mx, cos(a1))
			var nrm := Vector2(-tang.y, tang.x)
			d.draw_colored_polygon(PackedVector2Array([endp + tang * 4.0 * s, endp + nrm * 3.2 * s, endp - nrm * 3.2 * s]), col)
		_:
			if kind.begins_with("pfeil"):                # «pfeil<grad>»: 0 = up, 90 = right ...
				var a := deg_to_rad(float(kind.substr(5)))
				var dir := Vector2(sin(a), -cos(a))
				var nrm := Vector2(-dir.y, dir.x)
				d.draw_polyline(PackedVector2Array([c - dir * 6.5 * s, c + dir * 2.0 * s]), col, w, true)
				d.draw_colored_polygon(PackedVector2Array([c + dir * 7.5 * s, c + dir * 1.0 * s + nrm * 5.0 * s,
						c + dir * 1.0 * s - nrm * 5.0 * s]), col)


static func modell_bild(id: String) -> ImageTexture:
	"""a small picture of a model for the list «Modell» (seen from above: segments in orange, legs grey)"""
	var w := 44
	var h := 22
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var seg := Color("#ef9f27")
	var leg := Color("#8a9bb0")
	if id == "wagen":                                 # Wanderwagen: box, two wheels, drawbar, hiker
		img.fill_rect(Rect2i(3, 6, 18, 10), seg)
		for y in [1, h - 6]:
			img.fill_rect(Rect2i(5, y, 9, 5), Color("#2c2c2a"))
		img.fill_rect(Rect2i(21, 10, 14, 2), leg)
		img.fill_rect(Rect2i(35, 8, 6, 6), leg)
		return ImageTexture.create_from_image(img)
	if id in ["q4", "mover"]:                         # vehicles: body and 4 / 6 wheels
		var wl := Color("#2c2c2a")
		img.fill_rect(Rect2i(9, 6, 26, 10), seg)
		img.fill_rect(Rect2i(31, 9, 4, 4), seg.darkened(0.3))
		var xs := [9, 21, 31] if id == "mover" else [10, 30]
		for x in xs:
			img.fill_rect(Rect2i(x - 3, 1, 7, 5), wl)
			img.fill_rect(Rect2i(x - 3, h - 6, 7, 5), wl)
		return ImageTexture.create_from_image(img)
	if id == "kp":                                    # Vierbeiner Pro, from the side: body, knees, camera arm
		img.fill_rect(Rect2i(9, 5, 22, 5), seg)
		for q in [[11, -1], [28, 1]]:
			for k in 5:
				img.fill_rect(Rect2i(q[0] + q[1] * k / 2, 10 + k, 2, 1), leg)
				img.fill_rect(Rect2i(q[0] + q[1] * (4 - k) / 2, 15 + k, 2, 1), leg)
			img.fill_rect(Rect2i(q[0] - 2, 20, 6, 1), leg)
		for k in 5:
			img.fill_rect(Rect2i(31 + k, 6 - k, 1, 2), leg)
		img.fill_rect(Rect2i(35, 1, 6, 3), seg.darkened(0.25))
		return ImageTexture.create_from_image(img)
	if id == "robi":                                  # Robi, from the front: head, trunk with backpack straps, arms, legs
		img.fill_rect(Rect2i(19, 1, 6, 4), seg.darkened(0.25))
		img.fill_rect(Rect2i(17, 6, 10, 7), seg)
		for x in [14, 28]:
			img.fill_rect(Rect2i(x, 6, 2, 8), leg)
		for x in [18, 23]:
			img.fill_rect(Rect2i(x, 13, 3, 7), leg)
			img.fill_rect(Rect2i(x - 1, 20, 5, 2), leg)
		return ImageTexture.create_from_image(img)
	if id.is_valid_int():
		var n := int(id)
		var sw := mini(9, int(floor(40.0 / n)) - 1)
		var x0 := int((w - n * (sw + 1)) / 2.0)
		for i in n:
			var x := x0 + i * (sw + 1)
			img.fill_rect(Rect2i(x + int(sw / 2.0), 2, 1, 4), leg)
			img.fill_rect(Rect2i(x + int(sw / 2.0), h - 6, 1, 4), leg)
			img.fill_rect(Rect2i(x, 6, sw, h - 12), seg)
	else:
		var legs := 3 if id in ["k6", "sechs"] else 2
		img.fill_rect(Rect2i(8, 7, 28, 8), seg)
		img.fill_rect(Rect2i(34, 8, 6, 6), seg.darkened(0.25))   # head
		for i in legs:
			var x := 11 + int(i * 20.0 / maxf(1.0, legs - 1))
			img.fill_rect(Rect2i(x, 1, 2, 6), leg)
			img.fill_rect(Rect2i(x, h - 7, 2, 6), leg)
	return ImageTexture.create_from_image(img)


func gruppe(id: String, title := "", tab_id := "") -> VBoxContainer:
	"""the body of a group (a fold card like in the simulator); made the first time with title and tab"""
	if _gruppen.has(id):
		return _gruppen[id]
	if tab_id == "":
		for g in GRUPPEN:
			if g[0] == id:
				title = g[1]
				tab_id = g[2]
		if tab_id == "":
			tab_id = "fahren"
	var pg: VBoxContainer = _w["page_" + tab_id]
	var b := UI.fold_card(pg, T.t(title if title != "" else id), true)
	b.set_meta("gruppe", id)
	b.set_meta("reiter", tab_id)
	_gruppen[id] = b
	return b


func gruppe_reiter(id: String) -> String:
	var b: Control = _gruppen.get(id)
	return str(b.get_meta("reiter", "")) if b != null else ""


func fold_all(how: String) -> void:
	"""«close» = all groups shut, «groups» = groups open and their parts shut, «open» = everything open (as in the simulator)"""
	for id in _gruppen:
		var b: Control = _gruppen[id]
		UI.set_open(b, how != "close")
		for sb in _sub_folds(b):
			UI.set_sub_open(sb, how == "open")


func _sub_folds(n: Node) -> Array:
	var out := []
	for ch in n.get_children():
		if ch is Control and (ch as Control).has_meta("fold") and (ch as Control).has_meta("paint"):
			out.append(ch)
		out.append_array(_sub_folds(ch))
	return out


static func texte(n: Node) -> String:
	"""every visible word inside a node (labels, buttons, switches, tooltips) - for the search"""
	var t := ""
	if n is Label:
		t += (n as Label).text + " "
	elif n is Button:
		t += (n as Button).text + " "
	if n is Control:
		t += (n as Control).tooltip_text + " "
	for ch in n.get_children():
		t += texte(ch)
	return t


func suche(q: String) -> void:
	"""type into the search field: the matching rows of every tab stay, their groups open; empty = as before"""
	q = q.strip_edges().to_lower()
	_such = q
	var any := false
	for id in _gruppen:
		var b: Control = _gruppen[id]
		var card: Control = b.get_meta("card")
		var title_hit := q != "" and str(b.get_meta("title", "")).to_lower().contains(q)
		var hit := false
		for row in b.get_children():
			if not row is Control:
				continue
			var r := row as Control
			if q == "":
				if r.has_meta("such_aus"):
					r.visible = true
					r.remove_meta("such_aus")
				continue
			var ok := title_hit or texte(r).to_lower().contains(q)
			if ok:
				hit = true
				if r.has_meta("such_aus"):
					r.visible = true
					r.remove_meta("such_aus")
				for sb in _sub_folds(r):
					if texte(sb).to_lower().contains(q):
						UI.set_sub_open(sb, true)
			elif r.visible:
				r.visible = false
				r.set_meta("such_aus", true)
		card.visible = (q == "" or hit) and not card.has_meta("nie")
		if hit:
			any = true
			UI.set_open(b, true)
	var none: Control = _w.get("kein_treffer")
	if none != null:
		none.visible = q != "" and not any
	set_tab(tab)


func _knopf_zurueck() -> void:
	"""«Kacheln» on a phone held upright: the panel covers the whole picture, the same chip «Bedienfeld» stands at its lower end"""
	var b := Button.new()
	b.text = T.t("Bedienfeld")
	b.set_meta("sym", "bedienfeld")
	b.tooltip_text = T.t("Bedienfeld ein / aus (H)")
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(set_panel.bind(false))
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.visible = false
	(_w["panel"] as Control).get_child(0).add_child(b)
	_w["chip_schmal"] = b


func _schmal() -> bool:
	"""«Kacheln» with the panel open and no room for the view beside it (only 16 px of it were left at the edge)"""
	return UI.kacheln and _panel_on and get_viewport().get_visible_rect().size.x < PANEL_W + 100.0


func compact() -> bool:
	"""narrow screen (phone across) or touch: the camera picture smaller"""
	var a: Control = _w.get("area")
	return touch or (a != null and a.size.x < 900.0) or get_viewport().get_visible_rect().size.y < 600.0


func _layout_overlay() -> void:
	"""every frame (cheap): the size of the camera picture and its place above the bar"""
	var tr: TextureRect = _w.get("pip_tex")
	var vb: Control = _w.get("viewbar")
	if tr == null or vb == null or pip_box == null:
		return
	var p: Control = _w.get("panel")
	if p != null:                                     # phone across: a narrower panel, more of the view
		var eng := _schmal()
		var pw := 320.0 if get_viewport().get_visible_rect().size.x < 1000.0 else _panel_w
		if eng:
			pw = get_viewport().get_visible_rect().size.x
		(_w["area"] as Control).visible = not eng
		(_w["chip_schmal"] as Control).visible = eng
		if p.custom_minimum_size.x != pw:
			p.custom_minimum_size = Vector2(pw, 0)
	var sz := Vector2(176, 110) if compact() else Vector2(320, 200)
	if tr.custom_minimum_size != sz:
		tr.custom_minimum_size = sz
		pip_box.reset_size()
	var up: float = steu.lift() if steu != null else 0.0      # above the drive bar (roboter_steuerung.gd)
	if vb.offset_bottom != -10.0 - up:
		vb.offset_bottom = -10.0 - up
		vb.offset_top = -10.0 - up
	pip_box.offset_bottom = -(vb.size.y + 18.0 + up)
	pip_box.offset_top = pip_box.offset_bottom
	pip_box.offset_left = pip_box.offset_right


func _paint_chips() -> void:
	for c in [["chip_pip", pip], ["chip_info", info_on], ["chip_panel", _panel_on], ["chip_schmal", true]]:
		var b: Button = _w.get(c[0])
		if b != null:
			_paint_btn(b, bool(c[1]))


func add_child_pip() -> void:
	layer.add_child(pip_vp)                          # not inside a container: it renders by itself


func set_tab(t: String) -> void:
	"""one of the 5 tabs; an old name (form, posen, bewegen …) opens its new tab and its group"""
	var grp := ""
	if TAB_ALT.has(t):
		grp = TAB_ALT[t][1]
		t = TAB_ALT[t][0]
	tab = t if t in TABS.map(func(x): return x[0]) else "fahren"
	if klassisch() and grp in ["rund", "ring"]:
		grp = ""                                       # no ring on the walking robots
	for tb in TABS:
		var pg: Control = _w.get("page_" + tb[0])
		if pg != null:
			pg.visible = tb[0] == tab or _such != ""      # while searching: the hits of every tab
		var b: Button = _w.get("tab_" + tb[0])
		if b != null:
			_paint_tab(b, tb[0] == tab and _such == "")
	if grp != "" and _gruppen.has(grp):
		UI.set_open(_gruppen[grp], true)
	_sync_servo_sliders()


func _stil_neu() -> void:
	"""after «Stil» or light / dark changed: the parts the lab paints itself"""
	if not is_open() or layer == null:
		return
	layer.layer = 63 if UI.kacheln else 62
	for b in sym_knoepfe():
		if b.has_meta("k_an"):
			_paint_btn(b, bool(b.get_meta("k_an")[0]))
	for tb in TABS:
		if _w.get("tab_" + tb[0]) != null:
			_paint_tab(_w["tab_" + tb[0]], tb[0] == tab and _such == "")
	for x in VIEWS:
		if _w.get("view_" + x[0]) != null:
			_paint_btn(_w["view_" + x[0]], x[0] == view)
	_paint_chips()


func _paint_tab(b: Button, on: bool) -> void:
	"""a tab: blue when active (like the active states in the simulator), symbol and name white"""
	_paint_btn(b, on)
	var col := Color.WHITE if on else UI.TXT
	if UI.kacheln:
		col = UI.ka("akz_t" if on else "txt")
	var ic: Control = b.get_meta("icon", null)
	if ic != null:
		ic.set_meta("col", col)
		ic.queue_redraw()
	var lb: Label = b.get_meta("label", null)
	if lb != null:
		lb.add_theme_color_override("font_color", col)


func _ring_need(c: Control) -> void:
	"""a control that needs the ring (≥ 4 segments): greyed out with a short hint at 2 / 3 segments"""
	if not _w.has("ring_need"):
		_w["ring_need"] = []
	_w["ring_need"].append(c)


func _ring_hint(pg: Control) -> void:
	var l := UI.small(T.t("Ring braucht mindestens 4 Segmente"), UI.ORG)
	pg.add_child(l)
	if not _w.has("ring_hints"):
		_w["ring_hints"] = []
	_w["ring_hints"].append(l)


func _paint_ring() -> void:
	"""Ring-Knöpfe nach der Segmentzahl sperren / freigeben, Namen der Gangarten (4 Beine: Trab)"""
	var ok := ring_ok()
	for c in _w.get("ring_need", []):
		if not is_instance_valid(c):
			continue
		if c is BaseButton:
			(c as BaseButton).disabled = not ok
		elif c is Range:
			(c as Range).editable = ok
		if not (c as Control).has_meta("tip0"):
			(c as Control).set_meta("tip0", str((c as Control).get_meta("sym_tip", (c as Control).tooltip_text)))     # keep an own tooltip (e.g. «Ring öffnen»)
		set_tip(c as Control, str((c as Control).get_meta("tip0")) if ok else T.t("Ring braucht mindestens 4 Segmente"))
	for l in _w.get("ring_hints", []):
		if is_instance_valid(l):
			(l as Control).visible = not ok and not klassisch()
	var tr: CheckButton = _w.get("terrain_ring")
	if tr != null and not ok:
		tr.set_pressed_no_signal(false)
	for g in _gaenge():
		var b: Button = _w.get("gang_" + g[0])
		if b != null:
			set_text(b, gang_name(g[0]))
			if b.has_meta("sym") and b.get_meta("sym") != gang_sym(g[0]):
				b.set_meta("sym", gang_sym(g[0]))
				_sym_btn(b)
	for gid in (["ki", "koerper"] if robi() else ["ki"] if pro() else []):      # (no Gang-KI: its gaits are its own; Robi balances: no «Körper verschieben»)
		if _gruppen.has(gid):
			((_gruppen[gid] as Control).get_meta("card") as Control).set_meta("nie", true)
			((_gruppen[gid] as Control).get_meta("card") as Control).visible = false
	for gid in ["ring", "rund"]:                     # Vierbeiner / Sechsbeiner: no ring at all - these groups are not shown
		if _gruppen.has(gid):
			var card: Control = (_gruppen[gid] as Control).get_meta("card")
			if klassisch():
				card.set_meta("nie", true)
			elif card.has_meta("nie"):
				card.remove_meta("nie")
			card.visible = not klassisch()


func gang_name(g: String) -> String:
	"""shown name of a gait: with 4 legs (2 segments) the «Dreifuss» is a trot"""
	if g == "dreifuss" and model != null and model.n() == 2:
		return T.t("Trab (diagonal)")
	for e in _gaenge():
		if e[0] == g:
			return T.t(e[1])
	return g


# ---- Symbole der Knöpfe (Besitzer, Fragebogen 28.11.2026 23:38) ----------------------------------------------------------------
# Jeder Knopf des Labors trägt in meta «sym» den Schlüssel seiner Skizze (roboter_symbole.gd). symbole_anwenden() setzt Symbol,
# Text und Tooltip nach der Ansichtsart: «text» · «beide» (ab Werk) · «symbol» (nur Symbol, der Text steht im Tooltip).
func gang_sym(g: String) -> String:
	"""the symbol of a gait: with 4 legs (2 segments) the «Dreifuss» is a trot"""
	if g == "dreifuss" and model != null and model.n() == 2 and not klassisch():
		return "trab"
	return g


func set_symbol_modus(m: String) -> void:
	if not m in SYMBOLE.MODI.map(func(x): return x[0]):
		m = SYMBOLE.STANDARD
	symbol_modus = m
	_store["symbole"] = m
	if is_open():
		symbole_anwenden()
		_save_store()


func set_text(b: Button, t: String) -> void:
	"""change the text of a button (also in «nur Symbol», where it lives in the tooltip)"""
	if b.has_meta("sym_txt"):
		b.set_meta("sym_txt", t)
		_sym_btn(b)
	else:
		b.text = t


func set_tip(c: Control, t: String) -> void:
	if c.has_meta("sym_txt"):
		c.set_meta("sym_tip", t)
		_sym_btn(c as Button)
	else:
		c.tooltip_text = t


func _sym_scale() -> int:
	"""render the drawings at 2 × (or more on a scaled / high-dpi screen): sharp on the PC and on the phone"""
	var k := 1.0
	if win != null and win.is_inside_tree():
		k = win.get_window().content_scale_factor
	k *= maxf(1.0, DisplayServer.screen_get_scale())
	return clampi(int(ceil(k * 2.0)), 2, 6)


func _sym_farbe(b: Button, col: Color) -> void:
	"""the symbol has the colour of the text (white on blue when active)"""
	for st in ["icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_focus_color", "icon_hover_pressed_color"]:
		b.add_theme_color_override(st, col)
	b.add_theme_color_override("icon_disabled_color", Color(col, 0.35))


func sym_knoepfe(n: Node = null, out: Array = []) -> Array:
	"""every button of the lab with a symbol (panel, bar in the view, drive bar)"""
	if n == null:
		n = win
		out = []
	if n == null:
		return out
	if n is Button and (n as Button).has_meta("sym"):
		out.append(n)
	for c in n.get_children():
		sym_knoepfe(c, out)
	return out


func _sym_btn(b: Button) -> void:
	if not b.has_meta("sym_txt"):
		b.set_meta("sym_txt", b.text)
		b.set_meta("sym_tip", b.tooltip_text)
		b.set_meta("sym_minw", b.custom_minimum_size.x)
		b.set_meta("sym_al", b.alignment)
	var txt := str(b.get_meta("sym_txt"))
	var tip := str(b.get_meta("sym_tip"))
	var m := "beide" if b.has_meta("sym_fest") else symbol_modus
	var px := 22 if m == "symbol" else 18
	b.expand_icon = false
	b.add_theme_constant_override("icon_max_width", px)
	b.add_theme_constant_override("h_separation", 6)
	b.icon = null if m == "text" else SYMBOLE.textur(str(b.get_meta("sym")), px * _sym_scale())
	if not b.has_theme_color_override("icon_normal_color"):
		_sym_farbe(b, b.get_theme_color("font_color"))
	if m == "symbol":
		b.text = ""
		b.tooltip_text = txt if tip == "" or tip == txt else txt + "\n" + tip
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.custom_minimum_size.x = 44.0
	else:
		b.text = txt
		b.tooltip_text = tip
		b.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size.x = float(b.get_meta("sym_minw"))
		# in the panel symbol and text from the left, like a list (the columns line up); the bars in the view stay as they are
		var pn: Control = _w.get("panel")
		var im_feld := pn != null and pn.is_ancestor_of(b) and not b.has_meta("sym_fest")
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT if m == "beide" and im_feld else int(b.get_meta("sym_al"))


func symbole_anwenden() -> void:
	"""symbols, texts and tooltips of all buttons after the switch «Knöpfe zeigen»"""
	if not is_open():
		return
	var grids := {}
	for b in sym_knoepfe():
		_sym_btn(b)
		var p: Node = (b as Button).get_parent()
		if p is GridContainer:
			grids[p] = true
	for g in grids:                                   # nur Symbol: more buttons in a row
		var gc := g as GridContainer
		if not gc.has_meta("sym_cols"):
			gc.set_meta("sym_cols", gc.columns)
		var c0 := int(gc.get_meta("sym_cols"))
		gc.columns = maxi(c0, 4) if symbol_modus == "symbol" else c0
	for tb in TABS:                                    # the tabs: drawn symbol and / or name
		var b: Button = _w.get("tab_" + tb[0])
		if b == null:
			continue
		(b.get_meta("icon") as Control).visible = symbol_modus != "text"
		(b.get_meta("label") as Control).visible = symbol_modus != "symbol"
		b.custom_minimum_size.y = 40.0 if symbol_modus != "beide" else 50.0
	var ob: OptionButton = _w.get("modell")
	if ob != null:                                    # the list «Modell»: a sketch of each model (drawn, sharp)
		var k := _sym_scale()
		ob.add_theme_constant_override("icon_max_width", 24)
		for i in ob.item_count:
			var tex: Texture2D = SYMBOLE.textur("modell_" + str(ob.get_item_metadata(i)), 24 * k, "#" + UI.TXT.to_html(false))
			ob.set_item_icon(i, tex if symbol_modus != "text" else null)
			if ob.get_popup().has_method("set_item_icon_max_width"):
				ob.get_popup().set_item_icon_max_width(i, 24)
	if steu != null and steu.has_method("symbole"):
		steu.symbole(symbol_modus, _sym_scale())
	for e in SYMBOLE.MODI:
		var b: Button = _w.get("sym_" + e[0])
		if b != null:
			_paint_btn(b, e[0] == symbol_modus)


func _paint_btn(b: Button, on: bool) -> void:
	if UI.kacheln:                                    # the round parts of «Kacheln», blue while chosen
		if b.has_meta("k_an") and b.get_meta("k_an") == [on, UI.theme_now] and b.get_theme_stylebox("normal").has_meta("k_fest"):
			return
		b.set_meta("k_an", [on, UI.theme_now])
		for st in ["normal", "hover", "pressed", "focus"]:
			var k := UI.ka_box("akz" if on else "fill")
			for s in [[SIDE_LEFT, 12], [SIDE_RIGHT, 12], [SIDE_TOP, 6], [SIDE_BOTTOM, 6]]:
				k.set_content_margin(s[0], s[1])
			b.add_theme_stylebox_override(st, k)
		b.add_theme_color_override("font_color", UI.ka("akz_t" if on else "txt"))
		_sym_farbe(b, UI.ka("akz_t" if on else "txt"))
		return
	for st in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(st, UI.box(UI.ACC if on else UI.FIELD, UI.ACC if on else UI.LINE, 8, 6, 1))
	b.add_theme_color_override("font_color", Color.WHITE if on else UI.TXT)
	_sym_farbe(b, Color.WHITE if on else UI.TXT)


func _slider(parent: Control, title: String, lo: float, hi: float, stp: float, val: float, unit: String, cb: Callable) -> Dictionary:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	parent.add_child(v)
	var h := HBoxContainer.new()
	v.add_child(h)
	var l := Label.new()
	l.text = title
	l.add_theme_font_size_override("font_size", 13)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	h.add_child(l)
	var vl := Label.new()
	vl.add_theme_font_size_override("font_size", 13)
	vl.add_theme_color_override("font_color", UI.MUT)
	h.add_child(vl)
	var sl := HSlider.new()
	sl.min_value = lo
	sl.max_value = hi
	sl.step = stp
	sl.value = val
	sl.focus_mode = Control.FOCUS_NONE
	v.add_child(sl)
	var fmt := func(x: float) -> String:
		if stp >= 1.0:
			return "%d %s" % [int(round(x)), unit]
		return ("%.3f %s" if stp < 0.01 else "%.2f %s") % [x, unit]
	vl.text = fmt.call(val).strip_edges()
	sl.value_changed.connect(func(x: float):
		vl.text = fmt.call(x).strip_edges()
		cb.call(x))
	return {"sl": sl, "val": vl, "box": v, "fmt": fmt, "title": l}


func _toggle(parent: Control, title: String, on: bool, cb: Callable) -> CheckButton:
	var c := CheckButton.new()
	c.text = title
	c.button_pressed = on
	c.focus_mode = Control.FOCUS_NONE
	c.toggled.connect(cb)
	parent.add_child(c)
	return c


func _button(parent: Control, title: String, cb: Callable, primary := false, sym := "") -> Button:
	var b := Button.new()
	b.text = title
	if sym != "":
		b.set_meta("sym", sym)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	if primary:
		UI.primary(b)
	parent.add_child(b)
	return b


func _page_form(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Masse in Metern und Kilogramm. Nach einer Änderung baut das Labor den Roboter neu auf.") if pro() or robi()
			else T.t("Beine, Servos und Massen wie beim Segment-Roboter (Einheiten «E»). Nach einer Änderung baut das Labor den Roboter neu auf.") if klassisch()
			else T.t("Startwerte aus modell.json (Einheiten der Vorlage, «E»). Nach einer Änderung baut das Labor den Roboter neu auf.")))
	for f in _form():
		var g: Array = _grenzen()[f[0]]
		var key: String = f[0]
		_w["form_" + key] = _slider(pg, T.t(f[1]), g[0], g[1], f[3], float(model.p[key]), f[2], func(x: float): set_shape(key, x))
		if key == "segmente" and variante in FEST:
			(_w["form_" + key]["sl"] as HSlider).editable = false
			(_w["form_" + key]["title"] as Label).text = T.t("Segmente (fest bei dieser Variante)")
	var info := UI.small("", UI.TXT)
	pg.add_child(info)
	_w["form_info"] = info
	_button(pg, T.t("Startwerte") if klassisch() else T.t("Startwerte (modell.json)"), func():
		if klassisch():
			model.setze_beine(6 if variante == "k6" else 4)
		else:
			for k in MODELL.START:
				model.p[k] = MODELL.START[k]
		if variante in FEST:
			model.p["segmente"] = int(variante)
		for f in _form():
			(_w["form_" + f[0]]["sl"] as HSlider).set_value_no_signal(float(model.p[f[0]]))
			(_w["form_" + f[0]]["val"] as Label).text = (_w["form_" + f[0]]["fmt"] as Callable).call(float(model.p[f[0]])).strip_edges()
		_rebuild(true)
		_refresh_form_info(), false, "startwerte")
	_refresh_form_info()


func _refresh_form_info() -> void:
	var l: Label = _w.get("form_info")
	if l == null or model == null:
		return
	var N: int = model.n()
	var length: float = model.pitch_len() * N
	var legs: float = model.u("oberschenkel") + model.u("unterschenkel")
	var mass: float = float(model.p["masse_koerper" if klassisch() else "masse_segment"]) * (1 if klassisch() else N) + float(model.p["masse_bein"]) * 2 * N
	if robi():
		l.text = T.t("Grösse rund %.1f m · Bein %.2f m · Masse %.0f kg · %d Antriebe") % [1.8 * model.g, legs, model.masse_soll() * pow(model.g, 3.0), model.actuator_count()]
		return
	if klassisch():
		length = model.u("koerper_laenge")
	if pro():
		mass = model.masse_soll()
	l.text = T.t("Länge %.2f m · Breite %.2f m · Bein %.2f m · Masse %.2f kg · %d Antriebe") % [length, model.u("halbe_breite") * 2,
			legs, mass, model.actuator_count()]


func _page_gelenke(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Jedes Gelenk von Hand: Soll (Regler) und Ist (Zahl rechts). Rot = Servo überlastet.")))
	_w["servo_box"] = pg


func _fill_servo_sliders() -> void:
	var rh: Dictionary = _w.get("rund_h", {})
	if not rh.is_empty() and model.built_ok:               # the reachable ride height is known only once the robot is built
		(rh["sl"] as HSlider).max_value = maxf(0.5, bew.ring_height_max() * 100.0)
	var pg: VBoxContainer = _w.get("servo_box")
	if pg == null:
		return
	for c in pg.get_children():
		if c.has_meta("servo_ui"):
			pg.remove_child(c)
			c.queue_free()
	_sl = {}
	if robi():
		pro_seiten.seite_gelenke(pg)
		return
	var top := VBoxContainer.new()
	top.set_meta("servo_ui", true)
	pg.add_child(top)
	if pro():
		pro_seiten.seite_arm_gelenke(top)
	_servo_slider(top, "pan", T.t("Kamera schwenken"))
	var lt := _toggle(top, T.t("Riegel darf schliessen (Ring)"), model.latch_wanted if not bew.latch_wait else bew.latch_back, func(on: bool):
		if bew.latch_wait:
			bew.latch_back = on                            # the ring is opening: the switch counts once the ends are apart
		else:
			model.latch_wanted = on)
	_w["latch_ok"] = lt
	lt.visible = not klassisch()
	var N: int = model.n()
	for i in range(0 if klassisch() else N - 1):
		var b := UI.sub_fold(pg, T.t("Segmentgelenk %d (zwischen Segment %d und %d)") % [i + 1, i + 1, i + 2], i == 0)
		(b.get_meta("wrap") as Control).set_meta("servo_ui", true)
		_servo_slider(b, "sp%d" % i, T.t("hoch / runter"))
		_servo_slider(b, "sy%d" % i, T.t("links / rechts"))
	for i in range(N):
		var b := UI.sub_fold(pg, (T.t("Beinpaar %d (1 = vorne)") if klassisch() else T.t("Beine an Segment %d")) % (i + 1), false)
		(b.get_meta("wrap") as Control).set_meta("servo_ui", true)
		for sd in ["l", "r"]:
			var side := T.t("links") if sd == "l" else T.t("rechts")
			_servo_slider(b, "hy%d%s" % [i, sd], "%s · %s" % [side, T.t("Hüfte vor / zurück")])
			_servo_slider(b, "hp%d%s" % [i, sd], "%s · %s" % [side, T.t("Hüfte hoch / runter")])
			_servo_slider(b, "kn%d%s" % [i, sd], "%s · %s" % [side, T.t("Knie")])
			if pro():
				pro_seiten.seite_gelenke(b, i, sd, side)


func _servo_slider(parent: Control, id: String, title: String) -> void:
	var si: int = model.servo_index(id)
	if si < 0:
		return
	var sv: Dictionary = model.servos[si]
	var d := _slider(parent, title, float(sv["min"]), float(sv["max"]), 1.0, float(sv["target"]), "°", func(x: float):
		if pro() or robi():
			bew.von_hand(id)
		model.set_target(id, x)
		bew.mode = ""
		last_pose = "")
	_sl[id] = d


func _sync_servo_sliders() -> void:
	if model == null:
		return
	for id in _sl:
		var si: int = model.servo_index(id)
		if si >= 0:
			(_sl[id]["sl"] as HSlider).set_value_no_signal(float(model.servos[si]["target"]))


func _page_posen(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Fertige Posen: die Servos fahren mit ihrem Tempo hin (die Physik rechnet mit). «Sofort» setzt den Roboter ohne Weg in die Pose.")))
	var snap := CheckButton.new()
	snap.text = T.t("Sofort (ohne Weg)")
	snap.focus_mode = Control.FOCUS_NONE
	var gr := GridContainer.new()
	gr.columns = 2
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	pg.add_child(gr)
	for ps in _posen():
		var pname: String = ps[0]
		var b := _button(gr, T.t(ps[1]), func(): apply_pose(pname, snap.button_pressed), false, pname)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_w["pose_" + pname] = b
		if pname == "ring":
			_ring_need(b)
	_ring_hint(pg)
	pg.add_child(snap)
	_w["snap"] = snap
	var ob := _button(pg, T.t("Ring öffnen (gerade)"), func(): ring_oeffnen("gerade"), false, "oeffnen")
	ob.tooltip_text = T.t("Der Ring rollt den Riegel nach oben, öffnet ihn und streckt sich weich in die Haltung «Gerade». Bei geschlossenem Ring nehmen alle Haltungen ausser «Ring» diesen Weg.")
	_w["oeffnen_btn_posen"] = ob
	_ring_need(ob)
	if pro() or robi():                              # (height and width of the feet: in «Tempo und Schritt»)
		ob.visible = false
		_button(pg, T.t("Neu aufstellen (R)"), reset, false, "neu_aufstellen")
		return
	_slider(pg, T.t("Körperhöhe über dem Boden"), 0.3, 1.8, 0.05, bew.hoehe, "E", func(x: float):
		bew.hoehe = x
		if last_pose in ["gerade", "kurve_links", "kurve_rechts", "bogen", "stehen", "sitzen"]:
			apply_pose(last_pose))
	_slider(pg, T.t("Füsse seitlich"), 0.3, 2.0, 0.05, bew.spreiz, "E", func(x: float):
		bew.spreiz = x
		if last_pose in ["gerade", "kurve_links", "kurve_rechts", "bogen", "stehen", "sitzen"]:
			apply_pose(last_pose))
	_button(pg, T.t("Neu aufstellen (R)"), reset, false, "neu_aufstellen")


func _page_kraft(pg: VBoxContainer) -> void:
	"""Grösse 1× / 2× / 4×, Power-Mode, Spezialkönnen (Nr. sim-67) - auch bei den Fahrzeugen"""
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 6)
	pg.add_child(gr)
	for v in MODELL.GROESSEN:
		var gv: float = v
		var b := _button(gr, "%d ×" % int(gv), func(): set_groesse(gv), false, "groesse_%d" % int(gv))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tooltip_text = T.t("Gewicht, Kraft und Tempo wachsen mit. Er steht danach neu am Start.")
		_w["groesse_%d" % int(gv)] = b
	var pb := _button(pg, T.t("Power-Mode"), func(): set_power(not power), false, "power")
	pb.tooltip_text = T.t("Stärkere und schnellere Antriebe, die Gelenke leuchten")
	_w["power_btn"] = pb
	var ab := _button(pg, T.t("Auto-Power"), func(): set_autopower(not auto.an), false, "autopower")
	ab.tooltip_text = T.t("Geht aussen herum, wenn es einfach geht. Sonst schaltet er Power ein, springt oder klettert und schaltet Power wieder aus.")
	_w["autopower_btn"] = ab
	var sn := spezial_name()
	if sn != "":
		_w["spezial_btn"] = _button(pg, sn, func(): spezial(), false, "sprung" if pro() else ("fz_sprung" if fahrzeug() else "ring_rollen"))
	if fz_koennen():
		(_w["spezial_btn"] as Button).tooltip_text = T.t("Die Federbeine ziehen sich zusammen und stossen ihn ab: im Stand hoch, beim Fahren nach vorne.")
		_w["turbo_btn"] = _button(pg, T.t("Turbo (Power-Mode)"), func(): turbo(), false, "turbo")
		(_w["turbo_btn"] as Button).tooltip_text = T.t("Kurzer Schub, danach geht er von selbst aus. Ohne Fahrbefehl fährt er geradeaus.")
	pg.add_child(UI.small(T.t("Auto-Power ausprobieren: hier hinstellen, dann vorwärts fahren.")))
	var ga := HFlowContainer.new()
	pg.add_child(ga)
	for e in GELAENDE.AP_STRECKEN:
		var ek: String = e[0]
		_w[ek + "_btn"] = _button(ga, T.t(e[1]), func(): ap_hinstellen(ek), false, ek)
	pg.add_child(UI.small(T.t("Gewicht, Kraft und Tempo wachsen mit. 4 × ist rund 64-mal so schwer. Bei 1 × ohne Power-Mode ist alles so echt wie bisher.")))
	_paint_kraft()


func fz_koennen() -> bool:
	"""Quad und Mover: Turbo und Sprung (roboter_fahrzeug_sprung.gd), der Wanderwagen nicht"""
	return fahrzeug() and bew.SPRUNG.WERTE.has(variante)


func turbo() -> void:
	"""Quad und Mover: kurzer Schub im Power-Mode"""
	if not fz_koennen():
		return
	if not power:
		melde(T.t("Für den Turbo zuerst den Power-Mode einschalten."))
	elif bew.turbo():
		melde(T.t("Turbo"))
	elif bew.sprung.pause_t > 0.0:
		melde(T.t("Der Turbo lädt noch nach."))


func spezial_name() -> String:
	if pro() or fz_koennen():
		return T.t("Springen (Power-Mode)")
	if not fahrzeug() and not klassisch() and ring_ok():
		return T.t("Ring rollen / öffnen")
	return ""


func spezial() -> void:
	"""das Spezialkönnen: Vierbeiner Pro, Quad und Mover springen, die Segment-Roboter rollen sich ein und wieder auf"""
	if pro() or fz_koennen():
		if not power:
			melde(T.t("Zum Springen zuerst den Power-Mode einschalten."))
		elif not bew.springen():
			melde(T.t("Er kann gerade nicht springen."))
	elif not fahrzeug() and not klassisch() and ring_ok():
		if model.latch["state"] == "locked":
			ring_oeffnen("gerade")
		else:
			stop_all()
			apply_pose("ring")
	else:
		melde(T.t("Dieser Roboter hat noch kein Spezialkönnen."))
	_paint_gang()


func melde(t: String) -> void:
	"""kurz gross am Bildschirm (roboter_steuerung.gd schild())"""
	if steu != null:
		steu.schild(t)


func groesse_weiter() -> void:
	var i := MODELL.GROESSEN.find(groesse)
	set_groesse(float(MODELL.GROESSEN[(i + 1) % MODELL.GROESSEN.size()]))
	melde(T.t("Grösse %d ×") % int(groesse))


func _page_bewegen(pg: VBoxContainer) -> void:
	"""the former tab «Bewegen», now in groups: Gangart · Richtung · Tempo und Schritt · Im Ring rollen (Fahren) and Ganze
	Abläufe (Haltung); pg = the group «Gangart»"""
	var gab := gruppe("ablaeufe")
	var ga := GridContainer.new()
	ga.columns = 2
	ga.add_theme_constant_override("h_separation", 6)
	ga.add_theme_constant_override("v_separation", 6)
	gab.add_child(ga)
	for a in _ablaeufe():
		var an: String = a[0]
		var b := _button(ga, T.t(a[1]), func(): start_ablauf(an), false, an)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_w["ab_" + an] = b
		if an == "einrollen":
			_ring_need(b)
	pg.add_child(UI.small(T.t("Gangarten – mit Körperhöhe, Tempo und Kurven (vorwärts + Regler «Kurve» oder Q / E). Ein kurzer Klick in die Welt setzt ein Ziel: der Roboter plant selbst – Kurve, seitwärts bei kleinem Versatz, an Ort drehen, wenn das Ziel hinten liegt.")))
	var gg := GridContainer.new()
	gg.columns = 2
	gg.add_theme_constant_override("h_separation", 6)
	gg.add_theme_constant_override("v_separation", 6)
	pg.add_child(gg)
	for g in _gaenge():
		var gn: String = g[0]
		var b := _button(gg, gang_name(gn), func(): start_gang(gn), false, gang_sym(gn))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_w["gang_" + gn] = b
	if pro() or robi():
		pro_seiten.seite_gang(pg)
	if not robi():                                   # (he always follows the ground)
		_toggle(pg, T.t("Körper passt sich dem Untergrund an"), bew.anpassen, func(on: bool): bew.anpassen = on)
	var gi := UI.small("", UI.TXT)
	pg.add_child(gi)
	_w["gang_info"] = gi
	var gr := gruppe("richtung")
	# Besitzer 28.11.2026 14:47: ein virtueller Stick statt der Richtungsknöpfe (roboter_stick.gd, wie in der Leiste unten)
	gr.add_child(UI.small(T.t("Stick ziehen: hoch = vorwärts, zur Seite = seitwärts, schräg geht auch; der Regler daneben dreht an Ort. Loslassen = Stopp. Tasten: W A S D, Q / E.")))
	gr.add_child(steu.sticks())
	var gring := gruppe("ring")
	var rb := _button(gring, T.t("Im Ring rollen (die Füsse stossen, Kurve = Ring neigen)"), func():
		if model.latch["state"] != "locked":
			apply_pose("ring", true)
		bew.start_ring()
		_paint_gang(), false, "ring_rollen")
	_w["ring_btn"] = rb
	_ring_need(rb)
	var ob := _button(gring, T.t("Ring öffnen (gerade)"), func(): ring_oeffnen("gerade"), false, "oeffnen")
	ob.tooltip_text = T.t("Der Ring rollt den Riegel nach oben, öffnet ihn und streckt sich weich in die Haltung «Gerade». Bei geschlossenem Ring nehmen alle Haltungen ausser «Ring» diesen Weg.")
	_w["oeffnen_btn"] = ob
	_ring_need(ob)
	rb.visible = not klassisch()
	ob.visible = not klassisch()
	_ring_hint(gring)
	_w["turn_sl"] = _slider(gr, T.t("Kurve (− rechts, + links)"), -1.0, 1.0, 0.05, 0.0, "", func(x: float): manual.z = x)
	var gt := gruppe("tempo")
	if pro() or robi():
		pro_seiten.seite_tempo(gt)
		return
	_slider(gt, T.t("Tempo"), 0.01, 0.25, 0.01, bew.tempo, "m/s", func(x: float):
		bew.tempo = x
		mark_dirty())
	_slider(gt, T.t("Körperhöhe über dem Boden"), 0.3, 1.8, 0.05, bew.hoehe, "E", func(x: float):
		bew.hoehe = x
		mark_dirty())
	_slider(gt, T.t("Spurbreite beim Gehen (Fuss links bis Fuss rechts)"), bew.m.u("halbe_breite") * 200.0 + 2.0,
			(bew.m.u("halbe_breite") + (bew.m.u("oberschenkel") + bew.m.u("unterschenkel")) * 0.95) * 200.0, 0.5, bew.spur_gehen() * 100.0, "cm",
			func(x: float):
		bew.set_spur_gehen(x / 100.0)
		mark_dirty())
	_slider(gt, T.t("Schrittlänge"), 0.2, 1.4, 0.05, bew.schritt_laenge, "E", func(x: float):
		bew.schritt_laenge = x
		mark_dirty())
	_slider(gt, T.t("Schritthöhe"), 0.1, 0.9, 0.05, bew.schritt_hoehe, "E", func(x: float):
		bew.schritt_hoehe = x
		mark_dirty())


func _page_steuerung() -> void:
	"""sim-robo-steuerung in the panel: «Steuerung» (Fahren: drive bar, key / controller map) and «Körper verschieben» (Haltung);
	the drive bar under the view stays as it is"""
	if steu == null:
		return
	var gs := gruppe("steuerung")
	_w["t_leiste"] = _toggle(gs, T.t("Untere Leiste mit Steuerung ein / aus"), steu.leiste, func(on: bool): steu.set_leiste(on))
	var bl := _button(gs, T.t("Belegung …"), func(): steu.open_map(), false, "belegung")
	bl.tooltip_text = T.t("Tasten und Controller frei belegen, Profile")
	var gk := gruppe("koerper")
	gk.add_child(UI.small(T.t("Auf der Stelle stehen, die Fahr-Eingaben verschieben den Körper (V / Back)")))
	var kb := _button(gk, T.t("Körper verschieben"), func(): steu.aktion("koerper"), false, "koerper")
	_w["koerper_btn"] = kb
	_w["t_zur_mitte"] = _toggle(gk, T.t("Loslassen = zur Mitte"), steu.zur_mitte, func(on: bool):
		steu.zur_mitte = on
		steu.speichern())


func drive_dir(c: Vector3) -> void:
	"""pad / buttons: walk in this direction (x = seitwärts + links, y = vor, z = drehen + links); all 0 = stop"""
	if c == Vector3.ZERO:
		stop_all()
		return
	manual = c
	bew.goal = null
	var ts: Dictionary = _w.get("turn_sl", {})
	if not ts.is_empty():
		(ts["sl"] as HSlider).set_value_no_signal(c.z)
	if bew.mode not in ["gang", "ring"]:
		if model.latch["state"] == "locked":
			bew.start_ring()
		else:
			bew.start_gang(bew.gang)
	_paint_gang()


func _paint_gang() -> void:
	if fahrzeug():
		return                                       # (roboter_fahrzeug_seiten.gd paints the steering buttons)
	for g in _gaenge():
		var b: Button = _w.get("gang_" + g[0])
		if b != null:
			_paint_btn(b, bew.mode == "gang" and bew.gang == g[0])
	for a in _ablaeufe():
		var b: Button = _w.get("ab_" + a[0])
		if b != null:
			_paint_btn(b, bew.mode in ["ablauf", "prog", "umdrehen"] and bew.seq_name == a[0])
	var r: Button = _w.get("ring_btn")
	if r != null:
		_paint_btn(r, bew.mode == "ring")
	for k in ["oeffnen_btn", "oeffnen_btn_posen"]:
		var o: Button = _w.get(k)
		if o != null:
			_paint_btn(o, bew.mode == "ablauf" and bew.seq_name == "oeffnen")


func _page_anzeigen(pg: VBoxContainer) -> void:
	_toggle(pg, T.t("Servo-Last an den Gelenken (grün bis rot)"), anz.show_load, func(on: bool): anz.show_load = on)
	_toggle(pg, T.t("Schwerpunkt und Stützfläche"), anz.show_support, func(on: bool): anz.show_support = on)
	var tip := Label.new()
	tip.add_theme_font_size_override("font_size", 14)
	pg.add_child(tip)
	_w["tip"] = tip
	var cur := UI.small("", UI.TXT)
	pg.add_child(cur)
	_w["cur"] = cur
	pg.add_child(UI.small(T.t("Die meistbelasteten Servos (Last = nötiges Moment / Servo-Moment):")))
	var bars := VBoxContainer.new()
	bars.add_theme_constant_override("separation", 2)
	pg.add_child(bars)
	_w["bars"] = []
	for i in range(10):
		var h := HBoxContainer.new()
		bars.add_child(h)
		var l := Label.new()
		l.custom_minimum_size = Vector2(150, 0)
		l.add_theme_font_size_override("font_size", 12)
		h.add_child(l)
		var pb := ProgressBar.new()
		pb.max_value = 1.5
		pb.show_percentage = false
		pb.custom_minimum_size = Vector2(0, 12)
		pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(pb)
		_w["bars"].append([l, pb])
	pg.add_child(UI.small(T.t("Strom: Schätzung je Servo = Ruhestrom + Blockierstrom × Last (Regler unter «Physik»). Kipp-Reserve: Abstand des Schwerpunkt-Lots vom Rand der Stützfläche (alle Bodenkontakte).")))


# ---- Rund rollen (Besitzer 22.11.2026 21:33 – 21:40) -----------------------------------------------------------------------
func _page_rund(pg: VBoxContainer) -> void:
	_ring_hint(pg)
	pg.add_child(UI.small(T.t("Wie rund rollt der Ring? Gemessen über eine ganze Drehung: Schwankung der Mittenhöhe, des Tempos, Zahl der Bodenkontakte (Ziel: immer mindestens 3) und Kipp-Reserve. Je Einstellung 3 Versuche.")))
	var gm := GridContainer.new()
	gm.columns = 1
	gm.add_theme_constant_override("v_separation", 4)
	pg.add_child(gm)
	for rm in bew.ring_methods():
		var mn: String = rm[0]
		var b := _button(gm, T.t(rm[1]), func():
			set_ring_methode(mn)
			mark_dirty()
			_paint_rund(), false, mn)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_w["rm_" + mn] = b
		_ring_need(b)
	var hmax: float = bew.ring_height_max() * 100.0 if model.built_ok else 30.0
	_w["rund_h"] = _slider(pg, T.t("Höhe über Boden (0 = auf den Ecken, mehr = auf Stelzen)"), 0.0, maxf(0.5, hmax), 0.5,
			clampf(bew.ring_hoehe * 100.0, 0.0, hmax), "cm", func(x: float):
		bew.ring_hoehe = x / 100.0
		mark_dirty())
	_ring_need(_w["rund_h"]["sl"])
	var reach: float = bew.m.u("oberschenkel") + bew.m.u("unterschenkel")
	var smin: float = bew.m.u("halbe_breite") * 200.0
	var smax: float = (bew.m.u("halbe_breite") + reach * 0.6) * 200.0
	_w["rund_s"] = _slider(pg, T.t("Spurbreite beim Rollen (Fuss links bis Fuss rechts)"), smin, smax, 0.5,
			clampf(bew.spur_rollen * 100.0, smin, smax), "cm", func(x: float):
		bew.spur_rollen = x / 100.0
		mark_dirty())
	_ring_need(_w["rund_s"]["sl"])
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	pg.add_child(row)
	var go := _button(row, T.t("Im Ring rollen"), func():
		if model.latch["state"] != "locked":
			apply_pose("ring", true)
		bew.start_ring()
		manual = Vector3(0.0, 1.0, 0.0)
		_paint_gang(), false, "ring_rollen")
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ring_need(go)
	var st := _button(row, T.t("Stopp"), func():
		rund_jobs = []
		rund_job = {}
		stop_all(), false, "stopp")
	st.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var live := UI.small("", UI.TXT)
	pg.add_child(live)
	_w["rund_live"] = live
	var gb := GridContainer.new()
	gb.columns = 2
	gb.add_theme_constant_override("h_separation", 6)
	gb.add_theme_constant_override("v_separation", 6)
	pg.add_child(gb)
	for e in [["Messen (diese Methode)", "eine", "messen"], ["Alle Methoden vergleichen", "alle", "vergleichen"], ["Reihe Höhe (C)", "hoehe", "reihe_hoehe"],
			["Reihe Spurbreite (C)", "spur", "reihe_spur"]]:
		var what: String = e[1]
		var b := _button(gb, T.t(e[0]), func(): rund_start(what), false, e[2])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_ring_need(b)
	var ab := _toggle(pg, T.t("Beste Methode als Standard übernehmen"), auto_best, func(on: bool): auto_best = on)
	_w["rund_auto"] = ab
	_ring_need(ab)
	var res := UI.small("", UI.TXT)
	res.add_theme_font_override("font", UI.heading_font())
	pg.add_child(res)
	_w["rund_res"] = res


func _paint_rund() -> void:
	for rm in BEWEGUNG.RING_METHODEN:
		var b: Button = _w.get("rm_" + rm[0])
		if b != null:
			_paint_btn(b, bew.ring_methode == rm[0])


func rund_start(what: String) -> void:
	"""queue measurements: eine | alle | hoehe | spur (3 trials each)"""
	if not ring_ok():
		return
	var cfgs := []
	var h: float = bew.ring_hoehe
	var sp: float = bew.spur_rollen
	match what:
		"eine":
			cfgs = [[bew.ring_methode, h, sp]]
		"alle":
			for rm in bew.ring_methods():
				cfgs.append([rm[0], h, sp])
		"hoehe":
			var hm: float = bew.ring_height_max()
			for k in [0.0, 0.5, 1.0]:
				cfgs.append(["c", hm * k, sp])
		"spur":
			var w: float = bew.m.u("halbe_breite")
			var reach: float = bew.m.u("oberschenkel") + bew.m.u("unterschenkel")
			for k in [0.15, 0.35, 0.55]:
				cfgs.append(["c", h, 2.0 * (w + reach * k)])
	rund_jobs = []
	for c in cfgs:
		for v in range(RUND_VERSUCHE):
			rund_jobs.append({"methode": c[0], "hoehe": c[1], "spur": c[2], "versuch": v})
	rund_job = {}
	terrain = {}


static func rund_key(methode: String, hoehe: float, spur: float) -> String:
	return "%s|%.1f|%.1f" % [methode, hoehe * 100.0, spur * 100.0]


func _rund_step(dt: float) -> void:
	if rund_job.is_empty():
		if rund_jobs.is_empty():
			return
		rund_job = rund_jobs.pop_front()
		bew.stop()
		manual = Vector3.ZERO
		bew.ring_methode = rund_job["methode"]
		bew.ring_hoehe = rund_job["hoehe"]
		bew.spur_rollen = rund_job["spur"]
		model.root_xf = starts.get("start", Transform3D())
		apply_pose("ring", true)
		rund_job["phase"] = "settle"
		rund_job["t"] = 0.0
		return
	rund_job["t"] = float(rund_job["t"]) + dt
	var t: float = rund_job["t"]
	match rund_job["phase"]:
		"settle":
			if t > 1.5 + 0.25 * float(rund_job["versuch"]):
				bew.start_ring()
				manual = Vector3(0.0, 1.0, 0.0)
				rund_job["phase"] = "go"
				rund_job["t"] = 0.0
		"go":
			if t > 1.0:
				bew.start_ring_measure()
				rund_job["phase"] = "measure"
				rund_job["t"] = 0.0
		"measure":
			var r: Dictionary = bew.ring_result
			var fell: bool = model.latch["state"] != "locked" or absf(bew.ring_lean) > 50.0 or _tipped_ring()
			if r.is_empty() and not fell and t < RUND_MAX:
				return
			var row := r.duplicate() if not r.is_empty() else {"ok": false, "grund": "umgefallen" if fell else "zu langsam"}
			if not r.is_empty() and fell:
				row["ok"] = false
				row["grund"] = "umgefallen"
			var key := rund_key(rund_job["methode"], rund_job["hoehe"], rund_job["spur"])
			if not rund_rows.has(key) or int(rund_job["versuch"]) == 0:
				rund_rows[key] = []
			(rund_rows[key] as Array).append(row)
			rund_job = {}
			if rund_jobs.is_empty():
				bew.stop()
				manual = Vector3.ZERO
				_rund_pick_best()


func _tipped_ring() -> bool:
	return absf(bew.ring_lean) > 50.0


static func _median(a: Array) -> float:
	if a.is_empty():
		return 0.0
	var b := a.duplicate()
	b.sort()
	return float(b[b.size() / 2])


func rund_summary() -> Array:
	"""one line per setting: [key, methode, hoehe cm, spur cm, ok/n, dh, dv, v, kmin, kavg, kipp, unter3]"""
	var out := []
	for key in rund_rows:
		var rows: Array = rund_rows[key]
		var parts: Array = key.split("|")
		var oks := rows.filter(func(r): return bool(r.get("ok", false)))
		var line := {"key": key, "methode": parts[0], "hoehe": float(parts[1]), "spur": float(parts[2]), "ok": oks.size(), "n": rows.size()}
		if not oks.is_empty():
			line["dh"] = _median(oks.map(func(r): return float(r["dh"])))
			line["dv"] = _median(oks.map(func(r): return float(r["dv"])))
			line["v"] = _median(oks.map(func(r): return float(r["v"])))
			line["kmin"] = oks.map(func(r): return int(r["kmin"])).min()
			line["kavg"] = _median(oks.map(func(r): return float(r["kavg"])))
			line["kipp"] = oks.map(func(r): return float(r.get("kipp", 0.0))).min()
			line["unter3"] = oks[0].get("unter3", [])
		else:
			line["grund"] = str(rows[0].get("grund", ""))
		out.append(line)
	return out


static func rund_score(l: Dictionary) -> float:
	"""smaller = better: centre-height swing (cm) + speed swing + a penalty for fewer than 3 ground contacts"""
	return float(l["dh"]) + 0.02 * float(l["dv"]) + maxf(0.0, 3.0 - float(l["kavg"])) + 0.5 * maxf(0.0, 3.0 - float(l["kmin"]))


func _rund_pick_best() -> void:
	"""roundest = all trials made it, best score; becomes the default of this variant if clearly better (≤ 80 %)"""
	var lines := rund_summary().filter(func(l): return int(l["ok"]) == int(l["n"]) and int(l["n"]) > 0)
	lines.sort_custom(func(a, b): return rund_score(a) < rund_score(b))
	rund_best = ""
	if lines.is_empty():
		return
	var best: Dictionary = lines[0]
	var clearly: bool = lines.size() == 1 or rund_score(best) <= 0.8 * rund_score(lines[1])
	mark_dirty()
	rund_best = str(best["key"])
	if auto_best and clearly:
		bew.ring_methode = best["methode"]
		bew.ring_hoehe = float(best["hoehe"]) / 100.0
		bew.spur_rollen = float(best["spur"]) / 100.0
		mark_dirty()


func _rund_text() -> String:
	var names := {}
	for rm in BEWEGUNG.RING_METHODEN:
		names[rm[0]] = T.t(rm[1])
	var t := ""
	for l in rund_summary():
		t += (T.t("Beste") + " · " if l["key"] == rund_best else "") + str(names.get(l["methode"], l["methode"])) + "  ·  " + T.t("Höhe %.1f cm · Spur %.1f cm") % [l["hoehe"], l["spur"]] + "\n"
		if int(l["ok"]) == 0:
			var gr := {"umgefallen": T.t("umgefallen"), "zu langsam": T.t("zu langsam")}
			t += "   " + T.t("nicht geschafft") + " (" + str(gr.get(str(l.get("grund", "")), "")) + ")\n"
			continue
		t += "   " + T.t("%d/%d geschafft · Mitte ± %.1f cm · Tempo %.0f cm/s ± %.0f %% · Kontakte min %d / Ø %.1f · Kipp-Reserve %.1f cm") % [
				l["ok"], l["n"], float(l["dh"]) * 0.5, l["v"], l["dv"], l["kmin"], l["kavg"], l["kipp"]] + "\n"
		if int(l["kmin"]) < 3 and not (l["unter3"] as Array).is_empty():
			var zs := []
			for z in l["unter3"]:
				zs.append("%d–%d°" % [z[0], z[1]])
			t += "   " + T.t("unter 3 Kontakten bei: %s") % ", ".join(zs) + "\n"
	# the variants side by side (the best measured setting of each, saved)
	var side := ""
	for vv in VARIANTEN:
		var sv: Dictionary = _store.get(vv[0], {})
		var lines: Array = rund_summary() if vv[0] == variante and not rund_rows.is_empty() else sv.get("rund", [])
		var bk: String = rund_best if vv[0] == variante and rund_best != "" else str(sv.get("rund_best", ""))
		for l in lines:
			if l["key"] == bk and int(l["ok"]) > 0:
				side += "%s: %s · " % [T.t(vv[1]), names.get(l["methode"], l["methode"])] + T.t("Mitte ± %.1f cm · Tempo ± %.0f %% · Kontakte min %d / Ø %.1f") % [
						float(l["dh"]) * 0.5, l["dv"], l["kmin"], l["kavg"]] + "\n"
	if side != "":
		t += "\n" + T.t("Vergleich 8 / 6 / 4 (jeweils die beste Messung):") + "\n" + side
	if not rund_jobs.is_empty() or not rund_job.is_empty():
		t += T.t("Messung läuft … noch %d") % (rund_jobs.size() + (0 if rund_job.is_empty() else 1)) + "\n"
	return t


func _strecken() -> Array:
	"""the test lanes [[id, name], …]; the Vierbeiner Pro has three more to climb"""
	return GELAENDE.NAMEN + (PRO_SEITEN.STRECKEN if pro() else [])


func _page_gelaende(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Gelände-Test: der Roboter startet vor der Prüfstrecke und geht mit der automatischen Gangart (oder rollt im Ring) hinüber. Geschafft = das hinterste Segment ist darüber. «Automatisch» hebt die Füsse und den Körper, wenn er nicht vorwärts kommt.")))
	var ring := CheckButton.new()
	ring.text = T.t("Im Ring rollen statt gehen")
	ring.focus_mode = Control.FOCUS_NONE
	pg.add_child(ring)
	_w["terrain_ring"] = ring
	_ring_need(ring)
	_ring_hint(pg)
	ring.visible = not klassisch()
	var mit_ki := CheckButton.new()
	mit_ki.text = T.t("Mit der Gang-KI gehen")
	mit_ki.focus_mode = Control.FOCUS_NONE
	pg.add_child(mit_ki)
	_w["terrain_ki"] = mit_ki
	mit_ki.visible = not (pro() or robi())
	for t in _strecken():
		var tn: String = t[0]
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		pg.add_child(h)
		var b := _button(h, T.t(t[1]), func(): terrain_start([tn], ring.button_pressed), false, tn)
		b.custom_minimum_size = Vector2(130, 0)
		var l := UI.small("–", UI.MUT)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		_w["terrain_" + tn] = l
	_button(pg, T.t("Alle nacheinander"), func(): terrain_start(_strecken().map(func(x): return x[0]), ring.button_pressed), true, "alle")
	_button(pg, T.t("Abbrechen"), func():
		terrain = {}
		stop_all(), false, "abbrechen")


func terrain_start(names: Array, ring := false, mit_ki := false) -> void:
	if names.is_empty():
		return
	var tn: String = names[0]
	ring = ring and ring_ok()
	stop_all()
	ki_neu()                                         # (KiAus has no neu_start: also the Vierbeiner Pro stopped here)
	bew.angepasst = false
	if not (pro() or robi()):
		bew.hoehe = 0.9
		bew.schritt_hoehe = 0.35
	model.root_xf = starts.get(tn, starts.get("start", Transform3D()))
	ring = ring and not klassisch()
	apply_pose("stehen" if klassisch() else ("ring" if ring else "gerade"), true)
	terrain = {"name": tn, "ring": ring, "t": 0.0, "best": -1e9, "last_t": 0.0, "queue": names.slice(1)}
	terrain_results[tn] = [false, T.t("läuft …")]
	follow = true
	if ring:
		bew.start_ring()
		manual = Vector3(0.0, 1.0, 0.0)
	else:
		var tk: CheckButton = _w.get("terrain_ki")
		mit_ki = mit_ki or (tk != null and tk.button_pressed)
		terrain["ki"] = mit_ki
		bew.start_gang("ki" if mit_ki else "auto")
		manual = Vector3(0.0, 1.0, 0.0)
	_paint_gang()


func _terrain_x() -> float:
	if terrain.get("ring", false):
		return (bew.ring_state()["c"] as Vector3).x * float(model.g)
	if robi():                                       # (his rear foot must be over it)
		return minf(model.foot_world(0, -1).x, model.foot_world(0, 1).x)
	return model.segment_xf(model.n() - 1).origin.x


func _terrain_step(dt: float) -> void:
	terrain["t"] = float(terrain["t"]) + dt
	var tn: String = terrain["name"]
	var x := _terrain_x()
	if x > float(terrain["best"]) + 0.03:
		terrain["best"] = x
		terrain["last_t"] = terrain["t"]
	var t: float = terrain["t"]
	var res := []
	if x >= float(GELAENDE.ENDE.get(tn, PRO_SEITEN.ende(tn))):
		res = [true, T.t("geschafft in %d s") % int(round(t)) + (" · " + T.t("Füsse höher") if bew.angepasst else "")]
	elif terrain.get("ring", false) and (model.latch["state"] != "locked" or absf(bew.ring_lean) > 60.0):
		res = [false, T.t("umgefallen nach %d s") % int(round(t))]
	elif not terrain.get("ring", false) and _tipped():
		res = [false, T.t("gekippt nach %d s") % int(round(t))]
	elif t - float(terrain["last_t"]) > TERRAIN_STILL * (2.0 if pro() else 1.0):      # (he takes his time for a climb)
		res = [false, T.t("steckt fest (%d s ohne Fortschritt)") % int(TERRAIN_STILL)]
	elif t > TERRAIN_MAX:
		res = [false, T.t("zu langsam (über %d s)") % int(TERRAIN_MAX)]
	if res.is_empty():
		return
	terrain_results[tn] = res
	var q: Array = terrain["queue"]
	var ring: bool = terrain["ring"]
	var mit_ki: bool = terrain.get("ki", false)
	terrain = {}
	bew.stop()
	manual = Vector3.ZERO
	if not q.is_empty():
		terrain_start(q, ring, mit_ki)


func _tipped() -> bool:
	for i in range(model.n()):
		if model.segment_xf(i).basis.y.y < 0.2:
			return true
	return false


func servo_name(id: String) -> String:
	"""sy3 -> «Gelenk 4 links/rechts», hp2l -> «Bein 3 links Hüfte hoch/runter»"""
	if robi():
		return ROBI_SEITEN.servo_name(id)
	if pro() and not id.left(2) in ["hy", "hp", "kn"]:
		return PRO_SEITEN.servo_name(id)
	var k := id.substr(0, 2)
	if k in ["sy", "sp"]:
		return T.t("Gelenk %d") % (int(id.substr(2)) + 1) + " " + (T.t("links / rechts") if k == "sy" else T.t("hoch / runter"))
	if k in ["hy", "hp", "kn"]:
		var side := T.t("links") if id.ends_with("l") else T.t("rechts")
		var what: String = {"hy": T.t("Hüfte vor / zurück"), "hp": T.t("Hüfte hoch / runter"), "kn": T.t("Knie")}[k]
		return T.t("Bein %d") % (int(id.substr(2, id.length() - 3)) + 1) + " " + side + " " + what
	return id


func _page_physik(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Schwerkraft, Reibung und Servo-Grenzen. Die Servos halten höchstens ihr Moment – mehr Last = sie geben nach (rot).")))
	_slider(pg, T.t("Schwerkraft"), 0.0, 20.0, 0.1, gravity, "m/s²", set_gravity)
	for f in _physik():
		var g: Array = _grenzen()[f[0]]
		var key: String = f[0]
		_w["form_" + key] = _slider(pg, T.t(f[1]), g[0], g[1], f[3], float(model.p[key]), f[2], func(x: float): set_shape(key, x))
	_w["t_pause"] = _toggle(pg, T.t("Physik anhalten (P)"), paused, set_paused)
	_w["t_hold"] = _toggle(pg, T.t("Festhalten: mittleres Segment in der Luft (F)"), false, set_hold)
	var info := UI.small("", UI.TXT)
	pg.add_child(info)
	_w["phys_info"] = info


func _page_ansicht(pg: VBoxContainer) -> void:
	var gr := GridContainer.new()
	gr.columns = 2
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	pg.add_child(gr)
	for v in VIEWS:
		var b := _button(gr, T.t(v[1]), set_view.bind(v[0]), false, v[0])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_w["t_pip"] = _toggle(pg, T.t("Kamerabild klein einblenden (K)"), pip, set_pip)
	_w["t_info"] = _toggle(pg, T.t("Info-Feld oben links einblenden (I)"), info_on, set_info)
	_w["t_follow"] = _toggle(pg, T.t("Ansicht folgt dem Roboter"), follow, func(on: bool):
		follow = on)
	pg.add_child(UI.small(T.t("Rot = Teile des Roboters, die sich berühren oder durchdringen (z. B. Knie am Körper).")))
	# Knöpfe als Text, Symbol + Text oder nur Symbol (Besitzer 28.11.2026 23:38); gilt für das ganze Labor, gespeichert
	pg.add_child(UI.small(T.t("Knöpfe zeigen")))
	var mr := HBoxContainer.new()
	mr.add_theme_constant_override("separation", 4)
	pg.add_child(mr)
	for e in SYMBOLE.MODI:
		var mk: String = e[0]
		var b := _button(mr, T.t(e[1]), func(): set_symbol_modus(mk), false, "modus_" + mk)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.set_meta("sym_fest", true)                   # these three always show symbol and text: the switch stays readable
		_w["sym_" + mk] = b


func _paint_toggles() -> void:
	for k in [["t_pause", paused], ["t_hold", model != null and model.hold], ["t_pip", pip], ["t_info", info_on], ["t_follow", follow]]:
		var c: CheckButton = _w.get(k[0])
		if c != null:
			c.set_pressed_no_signal(bool(k[1]))


func _refresh() -> void:
	if model == null or not model.built_ok:
		return
	if fahrzeug():
		_refresh_fz()
		return
	var lstate := {"open": T.t("Kupplung offen"), "grip": T.t("Kupplung greift"), "locked": T.t("Ring verriegelt")}
	var red: int = model.collide.size()
	var over: Array = model.overloaded()
	var lines := [T.t("Roboter-Labor") + " · " + (T.t("Physik angehalten") if paused else T.t("Physik läuft")) + (" · " + T.t("festgehalten") if model.hold else ""),
			("" if klassisch() else str(lstate.get(model.latch["state"], "")) + " · ") + (T.t("%d Teile berühren sich (rot)") % red if red > 0 else T.t("keine Kollision")),
			T.t("Servos: %d · überlastet: %d · Strom ca. %.1f A") % [model.actuator_count(), over.size(), model.total_current],
			(T.t("KIPPGEFAHR") + " · " if anz.tipping else "") + T.t("Kipp-Reserve %.1f cm") % (anz.margin * 100.0 * float(anz.scale.x)) + " · " + _move_text()]
	if pro_seiten != null:
		lines[2] += " · " + pro_seiten.dauer_text()
		pro_seiten.auffrischen()
	(_w["status"] as Label).text = "\n".join(lines)
	for k in ["oeffnen_btn", "oeffnen_btn_posen"]:                 # «Ring öffnen» blue while it opens, then off again
		var o: Button = _w.get(k)
		if o != null:
			_paint_btn(o, bew.mode == "ablauf" and bew.seq_name == "oeffnen")
	var kb: Button = _w.get("koerper_btn")
	if kb != null and steu != null:
		_paint_btn(kb, bool(steu.koerper))
	var tlb: CheckButton = _w.get("t_leiste")
	if tlb != null and steu != null and tlb.button_pressed != bool(steu.leiste):
		tlb.set_pressed_no_signal(bool(steu.leiste))
	var pi: Label = _w.get("phys_info")
	if pi != null and pi.is_visible_in_tree():
		var c: Vector3 = model.com()
		pi.text = T.t("Masse %.2f kg · Schwerpunkt %.0f cm über dem Boden · Strom ca. %.1f A") % [model.total_mass, c.y * 100.0, model.total_current] \
				+ ("\n" + T.t("Überlastet: %s") % ", ".join(over) if not over.is_empty() else "")
	if _sichtbar("tip"):
		var tl: Label = _w["tip"]
		tl.text = (T.t("KIPPGEFAHR") + " – " if anz.tipping else "") + T.t("Kipp-Reserve %.1f cm") % (anz.margin * 100.0 * float(anz.scale.x))
		tl.add_theme_color_override("font_color", UI.RED if anz.tipping else UI.GRN)
		var cs: Dictionary = anz.currents()
		(_w["cur"] as Label).text = T.t("Strom ca. %.1f A (Körper %.1f A · Beine %.1f A · Kamera und Riegel %.2f A)") % [cs["total"], cs["koerper"], cs["beine"], cs["rest"]]
		var tops: Array = anz.top_loads(10)
		for i in range(10):
			var pr: Array = _w["bars"][i]
			if i < tops.size():
				(pr[0] as Label).text = "%s  %.2f N·m" % [servo_name(tops[i][0]), absf(tops[i][2])]
				(pr[1] as ProgressBar).value = minf(1.5, tops[i][1])
				(pr[1] as ProgressBar).modulate = ANZEIGE.load_color(tops[i][1])
	if _sichtbar("rund_res"):
		_paint_rund()
		var rs: Dictionary = bew.ring_state() if model.latch["state"] == "locked" else {}
		var gm: float = model.g
		(_w["rund_live"] as Label).text = (T.t("Mitte %.1f cm über Boden · %d Kontakte · Neigung %d° · %.1f cm/s") % [
				((rs["c"] as Vector3).y - float(rs["gy"])) * 100.0 * gm, model.ground_contacts(), int(round(bew.ring_lean)), absf(bew._ring_v) * 100.0 * sqrt(gm)]) if not rs.is_empty() else T.t("Ring nicht verriegelt")
		(_w["rund_res"] as Label).text = _rund_text()
	if _sichtbar("terrain_ring"):
		for t in _strecken():
			var l: Label = _w.get("terrain_" + t[0])
			var r: Array = terrain_results.get(t[0], [])
			if l != null and not r.is_empty():
				l.text = str(r[1])
				l.add_theme_color_override("font_color", UI.GRN if r[0] else (UI.TXT if str(r[1]) == T.t("läuft …") else UI.RED))
	_ki_t -= 0.2
	if _ki_t <= 0.0 and _gruppen.has("ki") and (_gruppen["ki"] as Control).is_visible_in_tree():
		_ki_t = 0.5                                    # the group «Gang-KI» open and on screen: at most 2 × per second
		ki.auffrischen()
	if _sichtbar("gang_info") or _sichtbar("ring_btn"):
		(_w["gang_info"] as Label).text = _move_text()
		_paint_gang()
	if _sichtbar("latch_ok"):
		for id in _sl:
			var si: int = model.servo_index(id)
			if si < 0:
				continue
			var sv: Dictionary = model.servos[si]
			var d: Dictionary = _sl[id]
			(d["val"] as Label).text = "%d° · %d°" % [int(round(sv["target"])), int(round(sv["angle"]))]
			(d["val"] as Label).add_theme_color_override("font_color", UI.RED if float(sv["load"]) > 1.0 else (UI.ORG if float(sv["load"]) > 0.7 else UI.MUT))


func _refresh_fz() -> void:
	"""Quad / Mover: Info-Feld oben links und das Bedienfeld"""
	var m = model
	var lines := [T.t("Roboter-Labor") + " · " + (T.t("Physik angehalten") if paused else T.t("Physik läuft")) + (" · " + T.t("festgehalten") if m.hold else ""),
			T.t("Lenkung: %s") % gang_name(m.lenkung) + " · " + T.t("%d von %d Rädern am Boden") % [m.kontakte, m.rad_zahl()],
			T.t("Schlupf %.0f %% · Neigung %.0f° / %.0f° · Leistung %.0f W") % [m.schlupf_mittel() * 100.0, m.neigung.x, m.neigung.y, m.leistung_jetzt],
			(T.t("ÜBERSCHLAGEN") + " · " if m.gekippt else (T.t("KIPPGEFAHR") + " · " if m.kipp_warnung else "")) + T.t("Kipp-Reserve %.0f°") % m.kipp_winkel + " · " + _move_text()]
	if fz_seiten != null and not fz_seiten.status_zeilen().is_empty():
		lines = fz_seiten.status_zeilen()
	(_w["status"] as Label).text = "\n".join(lines)
	var tlb: CheckButton = _w.get("t_leiste")
	if tlb != null and steu != null and tlb.button_pressed != bool(steu.leiste):
		tlb.set_pressed_no_signal(bool(steu.leiste))
	if fz_seiten != null:
		fz_seiten.auffrischen()


func set_lenkung(g: String) -> void:
	"""Fahrzeuge: Panzerlenkung / wie ein Auto / Allradlenkung (= die «Gangart» der Steuerung)"""
	bew.gang = g
	model.lenkung = bew.gang
	mark_dirty()
	if steu != null:
		steu.refresh()


func wagen_loslassen(los: bool) -> void:
	"""Wanderwagen: die Figur lässt die Deichsel los (oder stürzt) bzw. kuppelt wieder an"""
	stop_all()
	if los:
		model.loslassen()
	else:
		model.ankuppeln()


func fz_hinstellen(ort: String) -> void:
	"""Fahrzeuge: an den Anfang einer Bahn (fels, schlamm, schnee, gras, kies, hang) oder «hang_quer» (quer am Hang)"""
	var k := "fz_" + ort
	if ort == "hang_quer":
		starts[k] = FZ_GELAENDE.hang_quer(hang_grad)
	if not starts.has(k):
		return
	fz_ort = k
	stop_all()
	model.root_xf = _fz_start(k)
	model.place(true)
	follow = true
	target = model.com()


func set_hang(grad: float, boden: String) -> void:
	"""Fahrzeuge: Steigung (5 … 45°) und Untergrund des Hangs - die Rampe wird neu gebaut"""
	hang_grad = clampf(roundf(grad), 5.0, 45.0)
	hang_boden = boden if FZ_MODELL.BODEN.has(boden) else "gras"
	if world != null:
		FZ_GELAENDE.hang(world, hang_grad, hang_boden)
	starts["fz_hang_quer"] = FZ_GELAENDE.hang_quer(hang_grad)
	var d: Dictionary = _w.get("hang_grad", {})
	if not d.is_empty() and not is_equal_approx((d["sl"] as HSlider).value, hang_grad):
		(d["sl"] as HSlider).set_value_no_signal(hang_grad)
		(d["val"] as Label).text = (d["fmt"] as Callable).call(hang_grad).strip_edges()
	mark_dirty()


func _sichtbar(key: String) -> bool:
	"""a widget of the panel is on the screen (its tab shown, its group open): only then the panel refreshes it"""
	var c = _w.get(key)
	return c is Control and is_instance_valid(c) and (c as Control).is_visible_in_tree()


func _move_text() -> String:
	return (auto.text() + " · " if auto.text() != "" else "") + _move_text_()


func _move_text_() -> String:
	if fahrzeug():
		var tf := T.t("Stillstand")
		if bew.mode == "gang" and not model.bremsen:
			tf = gang_name(model.lenkung)
			if bew.goal != null and bew.cmd == Vector3.ZERO:
				tf += " · " + (T.t("Ziel erreicht") if bew.goal_reached else T.t("zum Ziel"))
			elif bew.cmd != Vector3.ZERO:
				tf += " · " + _dir_text(bew.cmd)
		return tf + " · " + T.t("%.2f m/s") % model.tempo_echt()
	var names := {}
	for g in _gaenge():
		names[g[0]] = gang_name(g[0])
	for a in _ablaeufe():
		names[a[0]] = T.t(a[1])
	names["oeffnen"] = T.t("Ring öffnen")
	var t := T.t("Stillstand")       # not «steht»: a single small word is not collected for the translations
	if bew.mode == "gang":
		t = str(names.get(bew.gang_now, bew.gang_now)) + (" (" + T.t("automatisch") + ")" if bew.gang == "auto" else "")
		if bew.goal != null:
			var pn := {"kurve": T.t("Kurve"), "seitwaerts": T.t("seitwärts"), "drehen": T.t("an Ort drehen")}
			t += " · " + (T.t("Ziel erreicht") if bew.goal_reached else T.t("zum Ziel") + " (" + str(pn.get(bew.plan, "")) + ")")
		elif bew.mode == "gang" and bew.cmd != Vector3.ZERO:
			t += " · " + _dir_text(bew.cmd)
	elif bew.mode == "ring":
		t = T.t("Im Ring rollen") + " · " + T.t("Neigung %d°") % int(round(bew.ring_lean))
		if model.latch["state"] != "locked":
			t += " · " + T.t("Ring nicht verriegelt")
		if bew.goal != null:
			t += " · " + (T.t("Ziel erreicht") if bew.goal_reached else T.t("zum Ziel"))
	elif bew.mode in ["ablauf", "prog"]:
		t = T.t("Ablauf") + ": " + str(names.get(bew.seq_name, bew.seq_name))
	if pro_seiten != null and pro_seiten.zusatz_text() != "":
		t = pro_seiten.zusatz_text() + (" · " + t if bew.umklappen <= 0.0 else "")
	return t + " · " + T.t("%.1f cm/s") % (speed * 100.0)


func _dir_text(c: Vector3) -> String:
	var parts := []
	if c.y > 0.1:
		parts.append(T.t("vor"))
	elif c.y < -0.1:
		parts.append(T.t("zurück"))
	if c.x > 0.1:
		parts.append(T.t("links"))
	elif c.x < -0.1:
		parts.append(T.t("rechts"))
	if absf(c.z) > 0.05:
		parts.append(T.t("Kurve") if absf(c.y) > 0.25 and absf(c.x) < 0.15 else T.t("an Ort drehen"))
	return " + ".join(parts)


# ---- /control «roboter», Fahrzeuge: {"do": "lenkung", "name"} · {"do": "hinstellen", "ort"} · {"do": "hang", "grad", "boden"} ·
#      {"do": "fahren" | "gang", "drive", "turn", "strafe" (−1 … 1), "name" (Lenkart)} · {"do": "antrieb", "name": "2wd" | "4wd"};
#      Wanderwagen: "lenkung" = Hilfe-Stufe (h0 … h4), "loslassen", "ankuppeln", "feststellbremse" / "deckel" {"on"}, "zaehler";
#      param / goal / stop / reset wie sonst --------------------------------------------------------------------------------------
func _control_fz(do: String, d: Dictionary) -> Dictionary:
	match do:
		"lenkung":
			set_lenkung(str(d.get("name", "auto")))
		"antrieb":                                     # «2wd» (Heck) | «4wd» (Allrad)
			set_shape("allrad", 0.0 if str(d.get("name", "4wd")).to_lower() == "2wd" else 1.0)
		"loslassen", "ankuppeln", "feststellbremse", "deckel", "zaehler":   # only the Wanderwagen
			if variante != "wagen":
				var rw := info()
				rw["ok"] = false
				rw["error"] = "only for the Wanderwagen"
				return rw
			match do:
				"loslassen":
					wagen_loslassen(true)
				"ankuppeln":
					wagen_loslassen(false)
				"feststellbremse":
					model.set_feststell(bool(d.get("on", true)))
				"deckel":
					model.set_deckel(bool(d.get("on", true)))
				"zaehler":
					model.zaehler_null()
		"hinstellen":
			fz_hinstellen(str(d.get("ort", "fels")))
		"hang":
			set_hang(float(d.get("grad", hang_grad)), str(d.get("boden", hang_boden)))
		"fahren", "gang":
			if d.has("name"):
				set_lenkung(str(d["name"]))
			manual = Vector3(float(d.get("strafe", 0.0)), float(d.get("drive", 0.0)), float(d.get("turn", 0.0)))
			bew.goal = null
			bew.mode = "gang" if manual != Vector3.ZERO else ""
		_:
			var r := info()
			r["ok"] = false
			r["error"] = "not for vehicles"
			return r
	return info()


# ---- /control «roboter» -----------------------------------------------------------------------------------------------------
func info() -> Dictionary:
	var d := {"ok": true, "open": is_open()}
	if is_open() and model != null and model.built_ok and fahrzeug():
		d.merge({"variante": variante, "fahrzeug": model.info_fz(), "view": view, "tab": tab, "paused": paused, "hold": model.hold,
				"mode": bew.mode, "gait": bew.gang, "speed": speed, "tip_margin": anz.margin, "tipping": anz.tipping,
				"goal_reached": bew.goal_reached, "com": [model.com().x, model.com().y, model.com().z], "mass": model.masse_echt(), "groesse": groesse, "power": power, "autopower": auto.info(),
				"current": model.total_current, "ticks": Engine.physics_ticks_per_second, "ort": fz_ort, "hang": [hang_grad, hang_boden],
				"symbole": symbol_modus, "pip": pip, "info_on": info_on, "panel": _panel_on, "compact": compact(), "touch": touch,
				"actuators": model.actuator_count(), "segments": model.n(), "ring_ok": false})
		if steu != null:
			d["steuerung"] = steu.info()
		return d
	if is_open() and model != null and model.built_ok:
		d.merge({"segments": model.n(), "ring_ok": ring_ok(), "servos": model.servos.size(), "actuators": model.actuator_count(), "view": view, "tab": tab,
				"paused": paused, "hold": model.hold, "latch": model.latch["state"], "latch_wanted": model.latch_wanted, "latch_wait": bew.latch_wait, "com": [model.com().x, model.com().y, model.com().z],
				"mass": model.masse_echt(), "groesse": groesse, "power": power, "autopower": auto.info(), "current": model.total_current, "overloaded": model.overloaded(),
				"collide": model.colliding_names(), "pose": last_pose, "ticks": Engine.physics_ticks_per_second,
				"mode": bew.mode, "gait": bew.gang_now, "sequence": bew.seq_name, "speed": speed, "tip_margin": anz.margin,
				"tipping": anz.tipping, "goal_reached": bew.goal_reached, "ring_lean": bew.ring_lean,
				"terrain": terrain.get("name", ""), "terrain_results": terrain_results, "adapted": bew.angepasst,
				"plan": bew.plan, "anpassen": bew.anpassen, "variante": variante, "symbole": symbol_modus, "pip": pip, "info_on": info_on, "panel": _panel_on, "compact": compact() if is_open() else false, "touch": touch, "ring_methode": bew.ring_methode,
				"rund": rund_summary(), "rund_best": rund_best, "ki": ki.info(), "rund_laeuft": not rund_jobs.is_empty() or not rund_job.is_empty()})
		if steu != null:
			d["steuerung"] = steu.info()
		if pro():
			d["pro"] = {"lage": bew.lage, "umgefallen": bew.umgefallen, "knie": bew.knie, "arm": bew.arm.art, "hebel": bew.arm.hebel, "licht": model.licht_an, "dauerlast": model.dauerlast_mittel}
		if robi():
			d["robi"] = bew.werte()
		if klassisch():
			d["klassisch"] = true
			d["beine"] = model.n() * 2
			d["stuetz_fuesse"] = bew.stuetz_fuesse
	return d


func control(d: Dictionary) -> Dictionary:
	var do := str(d.get("do", "info"))
	if d.has("variante"):
		_load_store()
		set_variante(str(d["variante"]))
	if do == "open":
		open()
	elif do == "close":
		close()
		return info()
	if not is_open():
		return info() if do == "info" else {"ok": false, "error": "not open"}
	if fahrzeug() and do in ["loslassen", "ankuppeln", "feststellbremse", "deckel", "zaehler", "lenkung", "antrieb", "hinstellen", "hang", "fahren", "gang", "pose", "oeffnen", "set", "ring", "rund", "ablauf", "anpassen", "ki", "gelaende", "koerper"]:
		return _control_fz(do, d)
	match do:
		"pose":
			apply_pose(str(d.get("name", "gerade")), bool(d.get("snap", false)))
		"oeffnen":
			ring_oeffnen(str(d.get("name", "gerade")))
		"set":
			model.set_target(str(d.get("id", "")), float(d.get("value", 0.0)))
			_sync_servo_sliders()
		"param":
			set_shape(str(d.get("key", "")), float(d.get("value", 0.0)))
		"view":
			set_view(str(d.get("value", "frei")))
		"pause":
			set_paused(bool(d.get("on", true)))
		"reset":
			reset()
		"groesse":
			set_groesse(float(d.get("value", 1.0)))
		"power":
			set_power(bool(d.get("on", true)))
		"spezial":
			spezial()
		"turbo":
			turbo()
		"autopower":
			if d.has("name"):
				ap_hinstellen("ap_" + str(d["name"]))
			else:
				set_autopower(bool(d.get("on", true)))
		"hold":
			set_hold(bool(d.get("on", true)))
		"tab":
			set_tab(str(d.get("value", "form")))
		"pip":
			set_pip(bool(d.get("on", true)))
		"info":
			set_info(bool(d.get("on", true)))
		"panel":
			set_panel(bool(d.get("on", true)))
		"gang":
			start_gang(str(d.get("name", "auto")))
			if d.has("drive"):
				manual.y = float(d["drive"])
			if d.has("turn"):
				manual.z = float(d["turn"])
			if d.has("strafe"):
				manual.x = float(d["strafe"])
		"ablauf":
			start_ablauf(str(d.get("name", "")))
		"goal":
			var g: Array = d.get("pos", [0, 0, 0])
			set_goal(Vector3(float(g[0]), float(g[1]), float(g[2])))
		"stop":
			stop_all()
		"ring":
			if not ring_ok():
				var r := info()
				r["ok"] = false
				r["error"] = RING_HINWEIS
				return r
			if model.latch["state"] != "locked":
				apply_pose("ring", true)
			bew.start_ring()
			manual = Vector3(0.0, float(d.get("drive", 0.0)), float(d.get("turn", 0.0)))
		"anpassen":
			bew.anpassen = bool(d.get("on", true))
		"rund":
			if d.has("methode"):
				set_ring_methode(str(d["methode"]))
			if d.has("hoehe"):
				bew.ring_hoehe = float(d["hoehe"])
			if d.has("spur"):
				bew.spur_rollen = float(d["spur"])
			if d.has("messen"):
				rund_start(str(d["messen"]))
		"koerper", "steuerung":
			steu.control(d)
		"gelaende":
			var names = d.get("name", "stufe")
			terrain_start(names if names is Array else [str(names)], bool(d.get("ring", false)), bool(d.get("ki", false)))
		"ki":
			ki.steuern(d)
		"arm":                                         # Vierbeiner Pro: {"name": normal | hoch | tief | mulde, "x", "y" (° Blick)}, "licht": {"on"}
			if robi() and (d.has("x") or d.has("y")):
				pro_seiten.blick_setzen(Vector2(float(d.get("x", 0.0)), float(d.get("y", 0.0))))
			if pro():
				if d.has("name"):
					pro_seiten.set_arm(str(d["name"]))
				if d.has("x") or d.has("y"):
					bew.arm.blick = Vector2(float(d.get("x", 0.0)), float(d.get("y", 0.0)))
					bew.arm.fest = true
		"stoss":                                       # Robi: {"von": vorne | hinten | links | rechts, "kraft": N·s}
			if robi():
				bew.stossen(str(d.get("von", "vorne")), float(d.get("kraft", -1.0)))
		"selbst_auf":
			if robi():
				bew.selbst_auf = bool(d.get("on", true))
				mark_dirty()
		"licht":
			if pro():
				pro_seiten.set_licht(bool(d.get("on", true)))
		"symbole":
			set_symbol_modus(str(d.get("value", SYMBOLE.STANDARD)))
	return info()
