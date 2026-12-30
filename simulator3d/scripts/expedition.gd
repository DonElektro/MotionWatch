extends Node
## Expedition, Stufe 1 (Nr. expedition-1, 30.12.2026): freie Aufträge für die Roboter im Bergtal. Ein Kind von hoehle_labor.gd,
## es liest nur dessen Zustand (modus, robo) und fährt über dessen Befehle los; ohne laufenden Auftrag tut es nichts, das
## Labor und das freie Fahren bleiben gleich.
##   * Ablauf: Auftrag wählen -> starten(id): losfahren, an den Ausstieg im Tal -> fahren -> am Ziel anhalten = geschafft.
##   * Kompass: Pfeil auf den gerechneten Weg (expedition_auftraege.gd WEGE), dazu Meter bis zum Ziel.
##   * Ladung: expedition_last.gd. Fällt oder kippt sie, oder liegt der Roboter um: zurück an die letzte gute Stelle (alle
##     GUT_M Meter, nur aufrecht, langsam gedreht und mit fester Ladung gemerkt). Keine Zeitlimite.
##   * Geschafftes und Belohnungen je Spielstand: expedition.json neben entdecken.json.
##   * Ins Tal bringt ihn die Materialseilbahn (expedition_seilbahn.gd), Ausstieg ANLAUF Meter vor dem Ziel.
## Test: werkzeuge/expedition_test.gd.

const T = preload("res://scripts/i18n.gd")
const SS = preload("res://scripts/spielstand.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const LAST = preload("res://scripts/expedition_last.gd")
const ANZEIGE = preload("res://scripts/expedition_anzeige.gd")
const TEILE = preload("res://scripts/expedition_teile.gd")
const SEILBAHN = preload("res://scripts/expedition_seilbahn.gd")

const DA := 6.0                        # m: so nah am Ziel …
const DA_TEMPO := 0.35                 # m/s: … und fast angehalten
const DA_S := 1.2
const GUT_M := 60.0                    # m Weg zwischen zwei guten Stellen
const VORAUS := 16.0
const ANLAUF := 400.0                  # m Weg vom Ausstieg bis zum Ziel
const LIEGT_S := 2.5

signal geschafft(id: String)

var main
var hl                                 # hoehle_labor.gd
var aktiv := ""
var fertig: Array = []
var last: Node3D = null
var anzeige = null
var rest := 0.0
var neben := 0.0
var fehler := 0                        # wie oft zurück an die letzte gute Stelle
var ziel_welt := Vector3.ZERO          # dorthin zeigt der Pfeil
var _weg: Array = []
var _s := 0.0
var _gut := {}                         # {xf, s, heil}
var _da_t := 0.0
var _liegt_t := 0.0
var _platz := Vector3.ZERO
var _mass := 1.0
var _t := 0.0
var _datei := ""
var bahn: Node3D = null                # die Seilbahn, solange der Auftrag läuft
var _faehrt := false                   # gerade auf der Seilbahn
var ziel_n: Node3D = null              # Abladeplatz
var tafel_n: Node3D = null             # die Tafel an der Wand der Halle
var _abgeliefert: Array = []           # Ladung und Rost bleiben am Ziel liegen, bis der nächste Auftrag beginnt
var teil_n: Node3D = null              # verdienter Gepäckträger am Roboter
var _teil_m = null                     # an diesem Modell
var _pause := 0.0                      # s nach dem Umsetzen: noch nichts werten


func _ready() -> void:
	if hl == null:
		hl = get_parent()
	if main == null and hl != null:
		main = hl.main
	anzeige = ANZEIGE.new()
	anzeige.ex = self
	add_child(anzeige)


# ---- Spielstand ------------------------------------------------------------------------------------------------------------
func laden() -> void:
	var f := SS.path_ent().get_base_dir().path_join("expedition.json")
	if f == _datei:
		return
	_datei = f
	fertig = []
	if FileAccess.file_exists(f):
		var d = JSON.parse_string(FileAccess.get_file_as_string(f))
		if d is Dictionary and d.get("fertig") is Array:
			fertig = d["fertig"].filter(func(x): return not A.auftrag(str(x)).is_empty())


func _speichern() -> void:
	DirAccess.make_dir_recursive_absolute(_datei.get_base_dir())
	var f := FileAccess.open(_datei, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"v": 1, "fertig": fertig}))


# ---- Start und Ende --------------------------------------------------------------------------------------------------------
func robo():
	return hl.robo if hl != null and hl.robo != null and is_instance_valid(hl.robo) and hl.robo.gebaut() else null


func startbar(id: String) -> bool:
	laden()
	return A.gebaut(id) and A.offen(id, fertig) and robo() != null and str(hl.modus) in ["wahl", "fahren"]


func ausstieg() -> float:
	"""Meter auf dem Weg, wo die Fahrt im Tal beginnt"""
	return maxf(0.0, A.laenge(_weg) - ANLAUF)


func starten(id: String) -> bool:
	if not startbar(id):
		return false
	beenden()
	for n in _abgeliefert:
		if is_instance_valid(n):
			n.queue_free()
	_abgeliefert = []
	_weg = A.WEGE[id]
	aktiv = id
	fehler = 0
	var au := A.auftrag(id)
	if au.has("last"):
		last = LAST.new()
		robo().holder.add_child(last)
		last.bauen(str(au["last"]))
	_s = ausstieg()
	_gut = {"s": _s, "xf": _stelle(_s), "heil": 1.0}
	_ladeflaeche()
	anzeige.auftrag(au)
	bahn = SEILBAHN.new()
	hl.bt.tal.add_child(bahn)
	var p0 := A.punkt(_weg, _s)
	var unten := p0 - (A.punkt(_weg, _s + 8.0) - p0).normalized() * 6.0      # der Mast steht hinter dem Roboter
	bahn.bauen(hl.bt, hl.tal_xz(-7.0, 3.5), unten, robo().umriss().z)
	if au.has("last"):
		ziel_n = TEILE.abladeplatz(T.t(str(au["ort"])))
		hl.bt.tal.add_child(ziel_n)
		var z: Vector2 = au["ziel"]
		var r := (z - A.punkt(_weg, A.laenge(_weg) - 12.0)).normalized()
		z += r * 2.6                                     # hinter dem Haltepunkt, die Schrift schaut dem Weg entgegen
		var Bt = hl.bt.get_script()
		ziel_n.transform = Transform3D(Basis(Vector3.UP, atan2(-r.x, -r.y)), Vector3(z.x, Bt.H(z.x, z.y), z.y))
	_haken(true)
	if str(hl.modus) == "wahl":
		_faehrt = true
		hl.modus = "expedition"                          # weder Auswahl noch Fahren: die Höhle lässt ihn in Ruhe
		hl._panel_zu()
		_mitfahren()
	else:
		_hinstellen()
	return true


func auf_seilbahn() -> bool:
	return _faehrt


func _mitfahren() -> void:
	"""eingefroren auf der Plattform"""
	var m = robo().model
	m.root_xf = bahn.stand()
	m.place(true)
	rest = A.laenge(_weg) - _s


func ankommen() -> void:
	"""unten: absteigen, ab hier rechnet die Physik"""
	_faehrt = false
	bahn.stellen(1.0)
	hl.modus = "wahl"
	hl.losfahren()
	_hinstellen()
	robo()._cam_ok = false
	anzeige.sag(T.t("Folge dem Pfeil. Fahr ruhig, dann bleibt die Ladung heil.") if last != null else T.t("Folge dem Pfeil."))


func abbrechen() -> void:
	"""der Roboter fährt frei weiter; von der Seilbahn geht es zurück ins Labor"""
	var war := _faehrt
	beenden()
	if war:
		hl.zurueck()
	anzeige.sag(T.t("Auftrag abgebrochen"), 2.5)


func _haken(on: bool) -> void:
	var p = main.explore.person if main != null and main.get("explore") != null else null
	if p == null or not is_instance_valid(p):
		return
	var cb := Callable(self, "_kamera")
	p.kamera_haken.erase(cb)
	if on:
		p.kamera_haken.push_front(cb)


func _kamera(cam: Camera3D, dt: float, _o: float, _p: float, _d: float) -> bool:
	if not _faehrt or bahn == null:
		return false
	var st: Transform3D = bahn.stand()
	var f: float = bahn.t / bahn.FAHRT
	var weit: float = 5.0 + 1.5 * robo().laenge()
	var seite := lerpf(0.9, 2.5, smoothstep(0.0, 1.0, f))      # langsam um ihn herum, das Tal im Hintergrund
	var ziel := st.origin + Vector3(0, 1.1, 0)
	var von := ziel + st.basis * Vector3(-cos(seite) * weit, 1.6, sin(seite) * weit)
	main.view_mode = 0
	cam.fov = 60.0
	cam.near = 0.05
	cam.global_position = hl._ueber_boden(von)
	cam.look_at(ziel, Vector3.UP)
	return true


func pfeil_winkel() -> float:
	"""Pfeil in der Leiste: 0 = geradeaus im Bild, rechts positiv"""
	var cam: Camera3D = main.view_cam
	var p: Vector3 = robo().model.com() if robo() != null else cam.global_position
	var d := ziel_welt - p
	var f := -cam.global_basis.z
	return wrapf(atan2(d.x, -d.z) - atan2(f.x, -f.z), -PI, PI)


func beenden() -> void:
	aktiv = ""
	_gut = {}
	_faehrt = false
	_haken(false)
	if bahn != null and is_instance_valid(bahn):
		bahn.queue_free()
	bahn = null
	if ziel_n != null and is_instance_valid(ziel_n):
		ziel_n.queue_free()
	ziel_n = null
	if last != null and is_instance_valid(last):
		last.queue_free()
	last = null
	if anzeige != null:
		anzeige.zu()


func _stelle(s: float) -> Transform3D:
	"""auf dem Weg, in Fahrtrichtung (Welt)"""
	var b = hl.bt
	var p := A.punkt(_weg, s)
	var q := A.punkt(_weg, s + 4.0)
	var d: Vector3 = b.WG(q.x, q.y) - b.WG(p.x, p.y)
	return Transform3D(Basis(Vector3.UP, atan2(-d.z, d.x)), b.WG(p.x, p.y))


func _hinstellen() -> void:
	var r = robo()
	r.stop_all()
	r.versetzen(_gut["xf"])
	r._cam_ok = false                                    # die Kamera springt mit
	_s = float(_gut["s"])
	_pause = 1.0
	_liegt_t = 0.0
	_da_t = 0.0
	if last != null:
		last.neu(float(_gut["heil"]))
		_ladeflaeche()
	_ort()


func zurueck_gut(grund := "") -> void:
	"""an die letzte gute Stelle, die Ladung wieder festgezurrt"""
	if aktiv == "" or robo() == null:
		return
	fehler += 1
	_hinstellen()
	anzeige.sag(grund + " " + T.t("Weiter an der letzten guten Stelle.") if grund != "" else T.t("Weiter an der letzten guten Stelle."))


# ---- der Körper, auf dem die Ladung liegt ----------------------------------------------------------------------------------
func traeger() -> RigidBody3D:
	var m = robo().model
	if m.has_method("body_xf"):
		if m.get("chassis") != null:
			return m.chassis
		if m.get("rumpf") is int and int(m.rumpf) < m.bodies.size():
			return m.bodies[int(m.rumpf)]["rb"]
		return m.bodies[m.seg_body[0]]["rb"]
	return m.bodies[m.seg_body[m.n() / 2]]["rb"]


func rahmen() -> Transform3D:
	var m = robo().model
	return m.body_xf() if m.has_method("body_xf") else m.frame_of(m.seg_body[m.n() / 2])


func _ladeflaeche() -> void:
	"""wo die Ladung steht: oben auf dem Körper, bei Robi am Rücken; Grösse nach der Breite des Körpers"""
	var rb := traeger()
	var inv := rahmen().orthonormalized().affine_inverse()
	var kisten: Array = []
	for c in rb.get_children():
		if c is CollisionShape3D and c.shape != null:
			kisten.append(inv * (c as CollisionShape3D).global_transform * c.shape.get_debug_mesh().get_aabb())
	if kisten.is_empty():
		return
	kisten.sort_custom(func(p, q): return p.size.x * p.size.z > q.size.x * q.size.z)
	var deck: AABB = kisten[0]                           # das grösste Teil von oben gesehen, ein Mast zählt nicht
	if robo().ist_robi():
		_mass = clampf(deck.size.z / 0.44, 0.3, 4.0)
		_platz = Vector3(deck.position.x - 0.16 * _mass, deck.position.y + deck.size.y * 0.35, deck.get_center().z)
		return
	var hinten := deck.position.x
	var vorne := deck.end.x
	var oben := deck.end.y
	for k in kisten.slice(1):
		if k.end.y > deck.end.y + 0.02 and k.size.x * k.size.z > 0.35 * deck.size.x * deck.size.z:
			oben = maxf(oben, k.end.y)                   # ein breiter Aufbau trägt mit
		elif k.end.y > deck.end.y + 0.1:                 # Mast oder Arm: die Ladung kommt auf die längere freie Seite
			if k.get_center().x > (hinten + vorne) * 0.5:
				vorne = minf(vorne, k.position.x)
			else:
				hinten = maxf(hinten, k.end.x)
	_mass = clampf(minf(deck.size.z / 0.42, (vorne - hinten) / 0.40), 0.25, 4.0)
	_platz = Vector3((hinten + vorne) * 0.5, oben + 0.005, deck.get_center().z)
	print_verbose("Expedition Ladefläche %s Massstab %.2f" % [_platz, _mass])


# ---- jeder Schritt ---------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	if aktiv == "":
		return
	var r = robo()
	if r == null or not r.aktiv or str(hl.modus) != "fahren":
		return
	_pause = maxf(0.0, _pause - dt)
	if last != null and _pause <= 0.0:
		last.schritt(rahmen().basis, traeger().linear_velocity, dt)
		if last.verloren():
			zurueck_gut(T.t("Die Ladung ist umgekippt.") if last.zustand == "gekippt" else T.t("Die Ladung ist heruntergefallen."))
		elif last.heil <= 0.0:
			_gut["heil"] = 1.0
			zurueck_gut(T.t("Die Ladung ist kaputt."))


func _halle_tick() -> void:
	"""die Tafel hängt zwischen Gang und Werkbank, solange die Halle gebaut ist"""
	if hl.innen_n == null or not is_instance_valid(hl.innen_n):
		tafel_n = null
	elif tafel_n == null or not is_instance_valid(tafel_n):
		laden()
		tafel_n = TEILE.wandtafel(fertig)
		tafel_n.transform = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(hl.GANG_L + 0.05, 1.65, 2.9))
		hl.innen_n.add_child(tafel_n)


func _teile_tick() -> void:
	var r = robo()
	if r == null or not "brot" in fertig:
		_teil_m = null
		if teil_n != null and is_instance_valid(teil_n):
			teil_n.queue_free()
		teil_n = null
		return
	if _teil_m != r.model or not is_instance_valid(teil_n):
		if is_instance_valid(teil_n):
			teil_n.queue_free()
		_teil_m = r.model
		teil_n = TEILE.traeger()
		r.holder.add_child(teil_n)
		_ladeflaeche()
	var f := rahmen().orthonormalized()
	teil_n.global_transform = Transform3D(f.basis * Basis.from_scale(Vector3.ONE * _mass), f.origin + f.basis * _platz)


func _process(dt: float) -> void:
	if hl != null and hl.holder != null:
		_halle_tick()
		_teile_tick()
	if aktiv == "":
		return
	var r = robo()
	if r == null or str(hl.modus) == "":
		beenden()                                        # zurück zur Figur: der Auftrag ist vorbei
		return
	if _faehrt:
		if bahn.schritt(dt):
			ankommen()
		else:
			_mitfahren()
	elif str(hl.modus) != "fahren":
		return
	if last != null and is_instance_valid(last):
		last.zeigen(rahmen(), _platz, _mass)
	if _faehrt:
		return
	_t -= dt
	if _t <= 0.0:
		_ort()
		_werten(0.2 - _t)
		_t = 0.2


func _ort() -> void:
	var p: Vector3 = robo().tal_pos()
	var q := Vector2(p.x, p.z)
	var n := A.naechster(_weg, q, maxf(0.0, _s - 40.0), _s + 80.0)
	if n.y > 40.0:
		n = A.naechster(_weg, q)
	_s = n.x
	neben = n.y
	rest = A.laenge(_weg) - _s + neben
	var z := A.punkt(_weg, _s + (VORAUS if neben < 12.0 else 0.0))
	ziel_welt = hl.bt.WG(z.x, z.y)


func aufrecht() -> float:
	return rahmen().basis.orthonormalized().y.y


func _werten(dt: float) -> void:
	if _pause > 0.0:
		return
	var r = robo()
	var auf := aufrecht()
	_liegt_t = _liegt_t + dt if auf < 0.35 and not (r.ist_robi() and r.bew.hinweis(T) != "") else 0.0
	if _liegt_t > LIEGT_S:
		zurueck_gut(T.t("Der Roboter liegt um."))
		return
	var fest: bool = last == null or (last.zustand == "fest" and last.schraeg < 0.4)
	if _s > float(_gut["s"]) + GUT_M and neben < 10.0 and auf > 0.9 and fest:
		_gut = {"s": _s, "xf": Transform3D(r.richtung_basis(), hl.bt.WG(r.tal_pos().x, r.tal_pos().z)), "heil": last.heil if last != null else 1.0}
		anzeige.gute_stelle()
	var p: Vector3 = r.tal_pos()
	var nah: bool = Vector2(p.x, p.z).distance_to(A.auftrag(aktiv)["ziel"]) < DA + r.laenge() * 0.5
	_da_t = _da_t + dt if nah and float(r.speed) < DA_TEMPO else 0.0
	if _da_t >= DA_S:
		_geschafft()


func _geschafft() -> void:
	var id := aktiv
	var neu := not id in fertig
	laden()
	if neu:
		fertig.append(id)
		_speichern()
	var h := int(round(last.heil * 100.0)) if last != null else -1
	if last != null and ziel_n != null:
		var kiste := LAST.new()
		ziel_n.add_child(kiste)
		kiste.bauen(last.art)
		kiste.position = Vector3(0, 0.16, 0.1)
		kiste.scale = Vector3.ONE * 1.6
		_abgeliefert = [ziel_n]
		ziel_n = null
	if tafel_n != null and is_instance_valid(tafel_n):
		tafel_n.queue_free()                             # mit dem neuen Haken
	tafel_n = null
	beenden()
	anzeige.fertig(A.auftrag(id), neu, h)
	geschafft.emit(id)


func info() -> Dictionary:
	return {"aktiv": aktiv, "fertig": fertig.duplicate(), "rest": snappedf(rest, 0.1), "neben": snappedf(neben, 0.1), "s": snappedf(_s, 0.1), "fehler": fehler,
			"gut": float(_gut.get("s", -1.0)), "last": last.zustand if last != null else "", "heil": last.heil if last != null else -1.0,
			"schraeg": last.schraeg if last != null else 0.0, "v": last.v if last != null else Vector2.ZERO}
