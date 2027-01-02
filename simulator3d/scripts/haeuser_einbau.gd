extends Node
## Häuser (Nr. haeuser-1): bringt die schönen Gebäude in eine Szene. Die Bibliothek (bib_objekte.gd add) ruft stelle() auf, die alten
## Teile bleiben nur im Wärmebild; Hindernisse, Türen, Schilder, Lampen und Rauch kommen unverändert aus der Bibliothek.
## Je Haus steht genau EINE von drei Fassungen da: fern (sofort gebaut) · mittel (unter 110 m) · nah (unter 42 m). Mittel und nah
## entstehen in einem Hintergrund-Faden, höchstens eine aufs Mal, und gehen wieder weg, wenn niemand mehr in der Nähe ist.
## Gleiche Häuser (Art, Masse, Farben, saat) teilen sich ein Netz. Leichte Fassung (Pi, Handy, «einfach»): nur fern, ohne Relief,
## begehbare Gebäude in der Nähe mittel. Browser (ohne Fäden): höchstens mittel, eins nach dem anderen im Hauptfaden.
## Prüfläufe von MoveEye (Flora «alt») und MW_HAEUSER=alt: alles wie früher.

const T = preload("res://scripts/i18n.gd")
const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")
const Netz = preload("res://scripts/haeuser_netz.gd")
const Schoen = preload("res://scripts/camping_schoen.gd")
const Sperre = preload("res://scripts/faden_sperre.gd")          # nie zwei Fäden über denselben festen Listen
const MODULE := ["haeuser_aussen", "haeuser_dorf", "haeuser_berg", "haeuser_gast"]
const BEGEHBAR := ["reception", "shop", "restaurant"]          # Tür, Wände, Leute, Licht: haeuser_begehbar.gd
const TAFEL := {"reception": 3.3, "restaurant": 4.2}             # m: so breit darf die Schrift auf dem Schild sein
const WEIT := [INF, 110.0, 42.0]             # bis hier gilt die Stufe (m)
const LUFT := 10.0                           # so viel weiter weg, bis sie wieder geht (kein Hin und Her)
const TAKT := 0.25
const LEICHT_WEIT := 25.0                    # m: leichte Fassung, begehbare Gebäude mittel

var m
var haeuser: Array = []                      # {node, mi, art, q, key, stufe, begehbar}
var netze := {}                              # key|stufe|winter -> ArrayMesh
var winter := false
var _t := 0.0
var _faden := -1
var _bau := {}                               # was der Faden baut
var _nacht := -1.0
static var _module := {}
static var mit_faden: bool = not OS.has_feature("web") or OS.has_feature("threads")      # der Web-Export hat keine Fäden: add_task rechnet dort sofort


static func an(main) -> bool:
	return main != null and OS.get_environment("MW_HAEUSER") != "alt" and Flora.stufe(main) != "alt"


static func leicht(main) -> bool:
	return Quality.lite() or str(main.quality) == "simple"


static func modul(art: String):
	for n in MODULE:
		if not _module.has(n):
			_module[n] = load("res://scripts/%s.gd" % n)
		if _module[n] != null and _module[n].hat(art):
			return _module[n]
	return null


static func hat(art: String) -> bool:
	return modul(art) != null


static func saat_fuer(p: Vector3) -> float:
	"""eine von 12 Spielarten, fest am Ort (gleiche Szene = gleiche Häuser, und das Netz lässt sich teilen)"""
	return floorf(fposmod(sin(p.x * 12.9898 + p.z * 78.233) * 43758.5453, 1.0) * 12.0) / 12.0


static func schild(art: String, d: Dictionary) -> void:
	"""bib_objekte.gd add(): die Schrift kleiner, wenn sie breiter ist als die Tafel («Restaurant Seeblick»)"""
	if not TAFEL.has(art):
		return
	for lb in d.get("labels", []):
		var b: float = ThemeDB.fallback_font.get_string_size(T.t(str(lb[0])), HORIZONTAL_ALIGNMENT_LEFT, -1, int(lb[4])).x * 0.01
		if b > float(TAFEL[art]):
			lb[4] = int(floorf(float(lb[4]) * float(TAFEL[art]) / b))


static func verwalter(main, wurzel: Node3D) -> Node:
	var v = wurzel.get_node_or_null("haeuser")
	if v == null:
		v = load("res://scripts/haeuser_einbau.gd").new()
		v.name = "haeuser"
		v.m = main
		v.winter = _winter_da(main)
		wurzel.add_child(v)
	return v


static func _winter_da(main) -> bool:
	"""liegt gleich Schnee? Das Wetter meldet ihn erst nach dem Bau der Szene, dann entstünde jedes Haus zweimal"""
	var j = main.get("jahreszeiten")
	return main.weather == "snow" or (j != null and float(j.snow_now()) > 0.40)


static func stelle(main, wurzel: Node3D, art: String, q: Dictionary, xf: Transform3D) -> Node3D:
	return verwalter(main, wurzel)._dazu(art, q, xf)


static func huette(sc, h: Node3D, col: Color) -> void:
	"""scenes.gd hut(): neue Form am selben Knoten (er wird danach noch gestreckt). Die alte Scheibe mit dem Material des
	Türsensors bleibt und rückt in die Leibung; das neue Türblatt hängt am Knoten, den der Türsensor dreht"""
	Schoen.alt_weg(h, 0, sc.m.window_mat)
	for c in h.get_children():
		if c is MeshInstance3D and c.layers == 1 and c.material_override == sc.m.window_mat:
			c.position.z = 1.479                                # Vorderseite 1.504, hinter Rahmen und Sprossen
	var n := stelle(sc.m, sc.root, "hut", {"col": col, "ohne_scheibe": true, "saat": saat_fuer(h.position)}, Transform3D.IDENTITY)
	n.get_parent().remove_child(n)
	h.add_child(n)
	Schoen.alt_weg(sc.m.door_node)
	Sperre.haupt("haus")
	var blatt = Netz.new(0 if leicht(sc.m) else 2, saat_fuer(h.position))
	modul("hut").brettertor(blatt, Transform3D(Basis(), Vector3(0, 0, -0.025)), 0.4, 0.0, 0.8, 1.9, col.darkened(0.2), {"rahmen": null, "kreuz": "Z"})
	var mi := MeshInstance3D.new()
	mi.name = "tuer_haus"
	mi.mesh = blatt.netz()
	mi.layers = 1
	sc.m.door_node.add_child(mi)


func _dazu(art: String, q: Dictionary, xf: Transform3D) -> Node3D:
	var q2 := {}
	for k in q:                                                 # nur, was das Aussehen betrifft
		if not k in ["text", "nodoor", "noob", "scale", "ground"]:
			q2[k] = q[k]
	if not q2.has("saat"):
		q2["saat"] = saat_fuer(xf.origin)
	var h := Node3D.new()
	h.name = "haus_" + art
	h.transform = xf
	get_parent().add_child(h, true)
	var mi := MeshInstance3D.new()
	mi.layers = 1
	h.add_child(mi)
	var e := {"node": h, "mi": mi, "art": art, "q": q2, "key": art + "|" + JSON.stringify(q2, "", true), "stufe": 0, "begehbar": art in BEGEHBAR}
	haeuser.append(e)
	mi.mesh = _sofort(e, 0)
	if e["begehbar"]:
		load("res://scripts/haeuser_begehbar.gd").neu(m, e, bool(q.get("nodoor", false)))
	return h


func _name(e: Dictionary, stufe: int) -> String:
	return "%s|%d|%s" % [e["key"], stufe, winter]


static func _rechnen(art: String, q: Dictionary, stufe: int, weiss: bool, werk = null):
	var q2 := q.duplicate()
	if weiss:
		q2["schnee"] = 0.16
	return (werk if werk != null else modul(art)).baue(art, q2, stufe)


func _sofort(e: Dictionary, stufe: int) -> ArrayMesh:
	var k := _name(e, stufe)
	if not netze.has(k):
		Sperre.haupt("haus")                                    # rechnet der Faden noch ein Haus, erst fertig werden lassen (um 0.1 s)
		if _bau.get("k", "") == k and _bau.get("n") != null:    # es war gerade dieses
			netze[k] = _bau["n"].netz()
		else:
			netze[k] = _rechnen(e["art"], e["q"], stufe, winter).netz()
	return netze[k]


func _exit_tree() -> void:
	if _faden >= 0:
		Sperre.warten(_faden)
		_faden = -1


func augen() -> Array:
	"""von wo aus geschaut wird: die Ansicht und der Kopf von MoveEye"""
	var out := [Vector3(0, 1.2, 0)]
	var c := get_viewport().get_camera_3d() if is_inside_tree() else null
	if c != null:
		out.append(c.global_position)
	if m != null and m.get("view_cam") != null and m.view_cam.is_inside_tree():
		out.append(m.view_cam.global_position)
	return out


func soll(e: Dictionary, a: Array) -> int:
	var d := INF
	var p: Vector3 = (e["node"] as Node3D).global_position
	for x in a:
		d = minf(d, p.distance_to(x))
	var hoch := 2 if mit_faden else 1                           # ohne Fäden ruckelt die nahe Fassung (bis 0.2 s am Stück)
	if leicht(m):
		hoch = 1 if e["begehbar"] else 0
	for s in range(hoch, 0, -1):
		var weit: float = WEIT[s] if not (leicht(m) and s == 1) else LEICHT_WEIT
		if d < weit + (LUFT if int(e["stufe"]) >= s else 0.0):
			return s
	return 0


func _process(dt: float) -> void:
	_wetter(dt)
	if _faden >= 0:
		if not Sperre.fertig(_faden):
			return
		_faden = -1
		if _bau.get("n") != null:
			netze[_bau["k"]] = _bau["n"].netz()
		_bau = {}
		_t = 0.0 if mit_faden else TAKT                       # ohne Faden: zwischen zwei Häusern Luft lassen
	_t -= dt
	if _t > 0.0:
		return
	_t = TAKT
	stand()


func stand(sofort := false) -> void:
	"""die passende Fassung je Haus; fehlt sie, baut sie der Faden (sofort: gleich hier, für Tests und Bilder)"""
	var a := augen()
	var gebraucht := {}
	var naechst := {}
	var nd := INF
	for e in haeuser:
		var s := soll(e, a)
		var k := _name(e, s)
		gebraucht[_name(e, 0)] = true
		gebraucht[k] = true
		if not netze.has(k):
			if sofort or s == 0:
				if not sofort and (e["mi"] as MeshInstance3D).mesh != null and Sperre.baut("haus"):
					gebraucht[_name(e, int(e["stufe"]))] = true     # nicht auf den Faden warten: das Bild von eben bleibt noch kurz
					continue
				_sofort(e, s)
			else:
				var d: float = (e["node"] as Node3D).global_position.distance_to(a[-1])
				if d < nd:
					nd = d
					naechst = {"k": k, "art": e["art"], "q": e["q"], "s": s, "w": winter}
				k = _name(e, 0)                                 # bis dahin die ferne Fassung oder die, die schon steht
				if not netze.has(k) and (e["mi"] as MeshInstance3D).mesh != null and Sperre.baut("haus"):
					gebraucht[_name(e, int(e["stufe"]))] = true
					continue
				if not netze.has(k):
					_sofort(e, 0)
				if (e["mi"] as MeshInstance3D).mesh != null and e.get("w", winter) == winter:
					gebraucht[_name(e, int(e["stufe"]))] = true
					continue
				s = 0
		if (e["mi"] as MeshInstance3D).mesh != netze[k]:
			(e["mi"] as MeshInstance3D).mesh = netze[k]
		e["stufe"] = s
		e["w"] = winter
	for k in netze.keys():
		if not gebraucht.has(k):
			netze.erase(k)
	if not naechst.is_empty() and _faden < 0:
		naechst["werk"] = modul(naechst["art"])                 # hier nachsehen, nicht im Faden (modul() geht durch feste Listen)
		_bau = naechst
		_faden = Sperre.los("haus", _im_faden)
		if _faden < 0:                                          # gerade rechnet jemand anders: beim nächsten Takt wieder
			_bau = {}


func _im_faden() -> void:
	_bau["n"] = _rechnen(_bau["art"], _bau["q"], _bau["s"], _bau["w"], _bau["werk"])


func _wetter(_dt: float) -> void:
	if m == null:
		return
	var st := Netz.stoff()
	var dunkel := clampf((0.30 - float(m.light_level())) / 0.18, 0.0, 1.0)
	if absf(dunkel - _nacht) > 0.01:
		_nacht = dunkel
		st.set_shader_parameter("nacht", dunkel)
	var weiss := 0.0
	var nass := 0.0
	if m.get("grass_mat") is ShaderMaterial:
		var w = m.grass_mat.get_shader_parameter("snow_amount")
		weiss = float(w) if w != null else 0.0
		w = m.grass_mat.get_shader_parameter("wet")
		nass = float(w) if w != null else 0.0
	st.set_shader_parameter("schnee", clampf(weiss * 1.1, 0.0, 1.0))
	st.set_shader_parameter("nass", nass)
	Netz.einfach(leicht(m))
	var neu := weiss > (0.25 if winter else 0.40)
	if neu != winter:
		winter = neu
