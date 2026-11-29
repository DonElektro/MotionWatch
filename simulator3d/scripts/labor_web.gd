extends Node
## «Roboter-Labor im Browser» (Besitzer 28.11.2026): die Hauptszene (labor.tscn) der eigenen kleinen Web-Ausgabe
## (Vorlage «Roboter-Labor Web», Paket roboter-web.zip, werkzeuge/sim_web_paket.py packen-labor). Sie öffnet gleich das
## Roboter-Labor (roboter_labor.gd) - ohne die Welt, die Szenen, die Demo und die Verbindung zum Demo-MoveEye des Simulators.
## Auf dem Webspace liegt sie im eigenen Ordner Roboter/ (MoveEye Teil 639zzzh), im selben geschützten Bereich wie die
## Startseite. Adresse:  Roboter/?variante=4&sprache=fr  (variante wie ?roboter=… im Simulator; ohne = die zuletzt gewählte)
## Schliessen (Esc / ✕) gibt es hier nicht wirklich: das Labor geht gleich wieder auf (es ist die ganze Seite).
## Die Sim-Nummer für den Kopf des Labors kommt als Startoption --sim-version=X.Y.Z (setzt index.html, packen-labor).

const WEB = preload("res://scripts/web.gd")
const START = preload("res://scripts/roboter_start.gd")
const LABOR = preload("res://scripts/roboter_labor.gd")

var roboter = null                       # roboter_labor.gd (roboter_start.oeffnen braucht m.roboter)
var ui_root = null                       # (roboter_labor.gd nimmt sonst UI.theme())
var _nochmal := -1.0


func sim_version() -> String:
	for a in OS.get_cmdline_args() + OS.get_cmdline_user_args():
		if str(a).begins_with("--sim-version="):
			return str(a).substr(14).left(12)
	return ""


static func variante(q: Dictionary) -> String:
	"""?variante=… oder ?roboter=… (wie im Simulator), sonst "" (= die gespeicherte bzw. der 8er)"""
	var v := str(q.get("variante", q.get("roboter", ""))).to_lower().strip_edges().left(12)
	return v if v != "" and (v.is_valid_identifier() or v.is_valid_int()) else ""


func _ready() -> void:
	WEB.sprache_und_schrift()
	roboter = LABOR.new()
	roboter.name = "RoboterLabor"
	roboter.main = self
	roboter.feedback_on = true             # «Feedback» over MoveEye at the host (roboter_feedback.gd, 29.11.2026)
	add_child(roboter)
	var v := variante(WEB._query())
	if v != "":
		START.oeffnen(self, v)
	else:
		roboter.open()
		if START.klein(roboter):
			START.handy(roboter)
		print("Roboter-Labor: geöffnet (eigene Web-Seite)")


func _process(dt: float) -> void:
	if roboter == null or roboter.is_open():
		_nochmal = -1.0
		return
	if _nochmal < 0.0:
		_nochmal = 0.3
	_nochmal -= dt
	if _nochmal <= 0.0:                  # geschlossen (Esc / ✕): hier ist das Labor die ganze Seite - wieder öffnen
		_nochmal = -1.0
		roboter.open()
		if START.klein(roboter):
			START.handy(roboter)
