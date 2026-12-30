extends RefCounted
## Gehäuse v6 BETA (ungetestet) in «Bauen» – wie MoveEye /build (Teil 639wd), Auftrag des Besitzers 01.12.2026: das neue
## Gehäuse vor dem Druck ansehen und die Druckdaten laden. Gehäuse 5.4 bleibt der Standard und unverändert (werkstatt_daten.gd,
## gehaeuse.glb, modelle.json); v6 erscheint daneben als Wahl «5.4 (Standard) · v6 Beta (ungetestet)» oben in der Seitenleiste.
## Daten: res://inhalte/gehaeuse/v6_beta.json (5 Sprachen, dieselbe Datei bettet MoveEye als Teil 639vd ein), Modell
## gehaeuse_v6_beta.glb + gehaeuse_v6_beta_modell.json (werkzeuge/gehaeuse_v6_beta.py --modell). Das Modell wird erst geladen,
## wenn v6 gewählt ist; die 5.x-Teile sind dann ausgeblendet.
## mw-v6standard (Besitzer 07.12.2026, VORBEREITET): steht in bau.json «gehaeuse_standard» id v6 (werkstatt_daten.gd BAU), ist v6
## ab Werk gewählt («v6 (Standard)» vorne, «5.4 (ältere Version)» daneben); eine eigene Wahl in «Mein Bau» gilt weiter (std()).
## Download: EIN Beta-ZIP (Release-Asset «geh6-beta-N»), nur genau die Datei mit Grösse + SHA-256 aus v6_beta.json «download»;
## eine andere Datei wird verworfen. Ablage im Ordner «Downloads» (sonst user://). Die Wahl merkt «Mein Bau» (user://bau_mein.json, «geh»).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const WK = preload("res://scripts/werkstatt_klappen.gd")   # real-werkstatt-klappen: einklappbare Bereiche
const GH = preload("res://scripts/gehaeuse.gd")
const EINZEL = preload("res://scripts/werkstatt_einzel.gd")   # fit_fov: the single part fits into the picture
const DIR := "res://inhalte/gehaeuse/"
const DRUCK_ALPHA := 0.16
const DATEN := preload("res://scripts/werkstatt_daten.gd")
const KOPF := preload("res://scripts/werkstatt_kopf.gd")   # real-sim-werkstatt-kopf: Kopf bewegen (Schwenken / Neigen), Rot bei Anstossen

var w                              # werkstatt.gd
var on := false
var D := {}                        # v6_beta.json
var M := {}                        # gehaeuse_v6_beta_modell.json
var E := {}                        # model id -> entry (gruppe, mitte, explosion, farbe, druck, aussen)
var P := {}                        # model id -> {mi, mat, base}
var root: Node3D = null
var sel := ""
var step := 0
var solo := ""                     # mw-werkstatt-solo: only this part (the others hidden, the camera frames it)
var _ui := {}
var dl := {"state": "", "got": 0, "msg": "", "path": ""}   # state: "" | load | ok | err
var _http: HTTPRequest = null
var pak := "komplett"              # 08.12.2026: the package of the complete v6 shopping list (Basis / Komplett / Autark)
# real-haube-v6 (Besitzer 09.12.2026): «Haube» und «Halterung» separat ein- und ausblenden, beide aus beim Öffnen (wie MoveEye 639wd
# TG6, werkzeuge/gehaeuse_v6_beta.py UMSCHALT_TEILE)
const TG := {"haube": ["haube", "stopfen"], "regen": ["regenhaube", "u_teil", "gummiband", "schrauben_regen"], "halterung": ["halter_hinten"],
	"seitlich": ["halter"]}   # seitlich: ohne Knopf (nur gewählt / im Schritt)
# real-sim-werkstatt-kopf (Besitzer 13.12.2026, «Mit Haube anzeigen»): die Hauben – je ein Knopf, höchstens eine aufs Mal.
# real-v7-beta2 (Besitzer 15.12.2026 08:45 / 09:16): Regenhaube 42 + U-Teil 45 + Gummiband (nur v7 Beta-2) – Knopf «Regenhaube» neben
# «Haube» (Transporthaube 34), nur wenn das Modell der Linie die Regenhaube hat; wie MoveEye 639wd TG6 «regen».
const HAUBEN := ["haube", "regen"]
var tg := {"haube": false, "regen": false, "halterung": false}
# gehaeuse-5 (Besitzer 30.12.2026, «Kabel zeigen», ab Werk an, die Wahl bleibt gespeichert): Knöpfe nach der Art der Teile im Modell («art»,
# nur v7) – Kabel, geplante Teile, Kleinteile; wie MoveEye 639wd B.art6. Die Kabel am Kopf biegen sich mit (gehaeuse_kabel.gd), sie
# ersetzen dort die starren Teile kabel_schlaufe / kabel_kopf_innen.
const KABEL = preload("res://scripts/gehaeuse_kabel.gd")
const ARTEN := ["kabel", "geplant", "kleinteil"]
const ZEIGEN_PFAD := "user://bauen_zeigen.json"
var zeigen := {"kabel": true, "geplant": true, "kleinteil": true}
var kabel = null                                 # gehaeuse_kabel.gd, nur bei der Linie v7
var _kabel_pan: Node3D = null
# real-werkstatt-mehrfach (Besitzer 10.12.2026): «mehrere Teile anwählen können um mir nur die Teile anzeigen lassen» – Antippen =
# dazu / weg (im 3D, Häkchen in der Teileliste, Gruppen-Knöpfe), ausgewählte Teile blau, «Nur Auswahl», «Auswahl leeren»; wie MoveEye
# 639wd (B.ms6, g6Toggle, g6Group, geh6_gruppen). sel = das Teil der Karte (das zuletzt dazu genommene), immer in msel.
const UMSCHALT := ["haube", "stopfen", "regenhaube", "u_teil", "gummiband", "halter_hinten", "halter"]   # eigene Knöpfe / Variante: nicht in den grossen Gruppen
const GRUPPEN := [["kleb", "Klebehalter"], ["base", "Sockel"], ["pan", "Drehteil"], ["tilt", "Kopfteile"], ["druck", "Druckteile"], ["kauf", "Zukaufteile"]]
var msel: Array = []
var nur_sel := false
var ml_open := false
var kopf = null                    # werkstatt_kopf.gd
# real-v7-beta1 (Besitzer 14.12.2026 19:16 «… landet als Beta Version», Fragebogen 21:44 «Dritte Wahl dazu», «Alle wie v6»; wie MoveEye
# 639wd g6Line / 639wg): weitere Linien des Gehäuses neben v6 – dieselbe Seitenleiste, dieselben Knöpfe, nur Daten, Modell und Download
# wechseln. linie = die gewählte Linie; v6 bleibt der Standard (Dateien Byte für Byte).
const LINIEN := {"v6": ["v6_beta.json", "gehaeuse_v6_beta_modell.json", "gehaeuse_v6_beta.glb"],
	"v7": ["v7_beta.json", "gehaeuse_v7_beta_modell.json", "gehaeuse_v7_beta.glb"]}
var linie := ""


func _init(werk) -> void:
	w = werk
	kopf = KOPF.new(self)
	var z = JSON.parse_string(FileAccess.get_file_as_string(ZEIGEN_PFAD)) if FileAccess.file_exists(ZEIGEN_PFAD) else null
	if z is Dictionary:
		for k in ARTEN:
			zeigen[k] = bool(z.get(k, true))
	lade_linie("v6")


func lade_linie(k: String) -> void:
	"""real-v7-beta1: the data and the model of the line k (v6 | v7); the loaded 3D model is dropped (ensure_world loads the other)"""
	if not LINIEN.has(k) or (k == linie and not D.is_empty()):
		return
	if k != "v6" and not FileAccess.file_exists(DIR + LINIEN[k][0]):
		return
	linie = k
	tg["regen"] = false                                   # real-v7-beta2: the rain hood only exists in the v7 model
	D = _json(LINIEN[k][0])
	M = _json(LINIEN[k][1])
	E = {}
	for e in M.get("teile", []):
		E[str(e.get("id", ""))] = e
	if kopf != null:                                      # the head: the old geometry and red parts go, sliders and window stay
		kopf._finish()
		kopf._cache = {}
		kopf._geo = {}
		kopf.hits = {}
		kopf.pairs = []
		kopf._sig = ""
	if root != null and is_instance_valid(root):
		root.queue_free()
	root = null
	kabel = null
	P = {}
	sel = ""
	step = 0
	solo = ""
	msel = []
	nur_sel = false
	dl = {"state": "", "got": 0, "msg": "", "path": ""}


func daten_linie(k: String) -> Dictionary:
	"""the data of the line k (the chosen one from memory, another one read once more) – the plate builder needs the v6 ZIP for K1–K4"""
	if k == linie or not LINIEN.has(k):
		return D
	return _json(str(LINIEN[k][0]))


static func hat_linie(k: String) -> bool:
	return LINIEN.has(k) and FileAccess.file_exists(DIR + str(LINIEN[k][0]))


static func _json(n: String) -> Dictionary:
	var p := DIR + n
	if not FileAccess.file_exists(p):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if typeof(d) == TYPE_DICTIONARY else {}


static func std() -> bool:
	"""mw-v6standard (Besitzer 07.12.2026): v6 is the standard case when bau.json «gehaeuse_standard» says so (werkstatt_daten.gd);
	then v6 is chosen by default and called «v6 (Standard)», 5.4 «5.4 (ältere Version)». Without it: as before (5.4 standard, v6 beta)."""
	return str((DATEN.BAU.get("gehaeuse_standard", {}) as Dictionary).get("id", "")) == "v6"


static func nur() -> bool:
	"""08.12.2026 (Besitzer): only v6 is offered (bau.json «gehaeuse_standard.aeltere.angeboten» false): no choice 5.4 / v6 in
	«Bauen», «Mein Bau» always v6. The 5.4 data stay (werkstatt_daten.gd, gehaeuse.glb), they are only not offered."""
	var a = (DATEN.BAU.get("gehaeuse_standard", {}) as Dictionary).get("aeltere", {})
	return std() and a is Dictionary and a.has("angeboten") and not bool(a["angeboten"])


func pakete() -> Array:
	"""08.12.2026 (Besitzer): the complete v6 list per package = the basic list of the package (bau.json bom, pakete) without
	v6_beta.json «einkauf_ohne» + the v6 lines «einkauf» («ersetzt»: only where the replaced line is, «noch_offen»: not in the
	total). The same as MoveEye 639wd geh6_pakete() and werkzeuge/bausatz.py paket_zeilen(B, p, D6)."""
	var out := []
	var ohne: Array = D.get("einkauf_ohne", [])
	for p in (DATEN.BAU.get("pakete", {}) as Dictionary).get("liste", []):
		var z := []
		var x := []
		for i in p.get("bom", []):
			if DATEN.BOM.has(i):
				z.append(_bom(str(i)))
		for i in p.get("extras", []):
			if DATEN.BOM.has(i):
				x.append(_bom(str(i)))
		var zi := []
		for b in z:
			zi.append(b["id"])
		var xi := []
		for b in x:
			xi.append(b["id"])
		var nz := []
		var nx := []
		for e in D.get("einkauf", []):
			var r := str(e.get("ersetzt", ""))
			if r != "" and not (r in zi) and not (r in xi):
				continue
			var e2: Dictionary = (e as Dictionary).duplicate()
			e2["id"] = "v6_" + str(e["id"])
			e2["gruppe"] = str(e.get("gruppe", "v6"))       # 09.12.2026: v6-Zeilen in ihrer Gruppe (wie MoveEye 639wd)
			if bool(e.get("noch_offen", false)) or (r != "" and r in xi):
				nx.append(e2)
			else:
				nz.append(e2)
		var z2 := []
		for b in _an_stelle(z, nz):                     # 09.12.2026: v6-Zeile an der Stelle des ersetzten Eintrags
			if not (b["id"] in ohne):
				z2.append(b)
		var x2 := []
		for b in _an_stelle(x, nx):
			if not (b["id"] in ohne):
				x2.append(b)
		z2 = _nach_gruppe(z2)                           # 09.12.2026 (Besitzer): nach Gruppen geordnet (Rechner, Kopf, Vorne …)
		x2 = _nach_gruppe(x2)
		var sum := 0.0
		for b in z2:
			sum += float(b.get("preis", 0.0))
		out.append({"id": str(p.get("id", "")), "name": str(p.get("name", "")), "text": (D.get("pakete_text", {}) as Dictionary).get(str(p.get("id", "")), p.get("text", "")),
			"zeilen": z2, "extras": x2, "summe": snappedf(sum, 0.01)})
	return out


func _an_stelle(L: Array, N: Array) -> Array:
	"""the basic lines with each v6 line right after the line it replaces («ersetzt»), the others at the end"""
	var out := []
	var ids := []
	for b in L:
		ids.append(b["id"])
		out.append(b)
		for n in N:
			if str(n.get("ersetzt", "")) == str(b["id"]):
				out.append(n)
	for n in N:
		if not (str(n.get("ersetzt", "")) in ids):
			out.append(n)
	return out


func _nach_gruppe(L: Array) -> Array:
	"""stable sort by the order of bau.json «bom_gruppen» (like geh6_pakete in MoveEye and paket_zeilen in bausatz.py)"""
	var gi: Array = (DATEN.BAU.get("bom_gruppen", {}) as Dictionary).keys()
	var out := []
	for k in gi + [""]:
		for b in L:
			var g := str(b.get("gruppe", ""))
			if (k != "" and g == k) or (k == "" and not (g in gi)):
				out.append(b)
	return out


func _gruppe_name(b: Dictionary) -> String:
	"""the name of a line's group: bau.json «bom_gruppen» (5 languages), else the German name of the basic list"""
	var G: Dictionary = DATEN.BAU.get("bom_gruppen", {})
	var g := str(b.get("gruppe", ""))
	if G.has(g):
		return T.t(str(G[g])) if typeof(G[g]) == TYPE_STRING else tx(G[g])
	if g == "v6":
		return T.t("Gehäuse v7 Beta") if linie == "v7" else T.t("Gehäuse v6")
	return T.t(str(b.get("grp", "")))


func _bom(i: String) -> Dictionary:
	"""a line of the basic list (texts German, T.t translates; «de» marks it)"""
	var b: Array = DATEN.BOM[i]
	var e: Dictionary = (DATEN.BAU.get("bom_extra", {}) as Dictionary).get(i, {})
	return {"id": i, "de": true, "menge": str(b[0]), "name": str(b[1]), "nr": str(b[2]), "grp": str(b[3]), "preis": float(e.get("preis", 0.0)),
		"alt": str(e.get("alt", "")), "gruppe": str(e.get("gruppe", ""))}


func ok() -> bool:
	return not D.is_empty() and not M.is_empty()


func tx(v) -> String:
	"""a text of v6_beta.json in the language of the simulator (rm -> de, fr / it -> en -> de)"""
	if typeof(v) != TYPE_DICTIONARY:
		return str(v)
	var L := T.lang()
	for k in [L, "de" if L == "rm" else "en", "de"]:
		if str((v as Dictionary).get(k, "")) != "":
			return str(v[k])
	return ""


func pin() -> Dictionary:
	return D.get("download", {})


func mb(n) -> String:
	var s := "%.1f" % (float(n) / 1e6)
	return s if T.lang() == "en" else s.replace(".", ",")


func teil(id: String) -> Dictionary:
	for t in D.get("teile", []):
		if str(t.get("modell", "")) == id:
			return t
	return {}


func haupt(id: String) -> String:
	"""das Bauteil zu einer weiteren Farbe («teil_von» im Modell, z. B. mikrofon_2 -> mikrofon): Name, Auswahl und Knopf hat nur das Bauteil"""
	return str((E.get(id, {}) as Dictionary).get("teil_von", id))


func pname(id: String) -> String:
	var t := teil(id)
	if not t.is_empty():
		return str(t["nr"]) + " " + tx(t["name"])
	return tx((D.get("modell_namen", {}) as Dictionary).get(id, id))


func steps() -> Array:
	return D.get("schritte", [])


# ---- the side panel: the choice and the beta hint -----------------------------------------------------------------------
func build_ui(v: VBoxContainer) -> void:
	_ui = {}
	tg = {"haube": false, "regen": false, "halterung": false}   # real-haube-v6: all off when the workshop opens
	msel = []                                             # real-werkstatt-mehrfach: the selection starts empty
	nur_sel = false
	if not ok():
		return
	v.add_child(UI.heading(T.t("Gehäuse")))
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 4)
	v.add_child(r)
	# 08.12.2026: only v6 - no choice 5.4 (nur); real-v7-beta1: v7 Beta stands behind v6, so the row is there when v7 is
	r.visible = not nur() or hat_linie("v7")
	_ui["case_row"] = r
	var g := ButtonGroup.new()
	var keys := ["v6", "v5"] if std() else ["v5", "v6"]
	if hat_linie("v7"):
		keys.insert(keys.find("v6") + 1, "v7")
	for k in keys:
		var b := Button.new()
		if k == "v7":
			b.text = T.t("v7 Beta (ungetestet)")
		elif std():
			b.text = T.t("5.4 (ältere Version)") if k == "v5" else T.t("v6 (Standard)")
		else:
			b.text = T.t("5.4 (Standard)") if k == "v5" else T.t("v6 Beta (ungetestet)")
		b.visible = not (k == "v5" and nur())
		b.toggle_mode = true
		b.button_group = g
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
		var kk: String = k
		b.pressed.connect(func(): w.set_case(kk))
		r.add_child(b)
		_ui["case_" + k] = b
	var wp := PanelContainer.new()
	wp.add_theme_stylebox_override("panel", UI.box(Color(UI.ORG, 0.13), UI.ORG, 10, 8, 1))
	v.add_child(wp)
	var wv := VBoxContainer.new()
	wv.add_theme_constant_override("separation", 3)
	wp.add_child(wv)
	_warn(wv, true)
	_ui["warn"] = wp
	var ms := UI.small(tx(D.get("masse")))
	ms.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(ms)
	_ui["masse"] = ms
	apply_ui()


static func knopf(k: String) -> Array:
	"""text and tooltip of a toggle button (a new hood: one line here)"""
	match k:
		"haube":
			return [T.t("Haube"), T.t("Transport-Haube (34, 35) ein- oder ausblenden")]
		"regen":
			return [T.t("Regenhaube"), T.t("Regenhaube (42, 45, Gummiband) ein- oder ausblenden")]
		"halterung":
			return [T.t("Halterung"), T.t("Halter (hinten, 37) ein- oder ausblenden")]
		"kabel":
			return [T.t("Kabel zeigen"), T.t("Kabel ein- oder ausblenden, die am Kopf biegen sich beim Schwenken und Neigen mit")]
		"geplant":
			return [T.t("Geplante Teile"), T.t("Teile, die noch nicht verbaut sind, ein- oder ausblenden")]
		"kleinteil":
			return [T.t("Kleinteile"), T.t("Schrauben, Gewindeeinsätze, Abstandhalter und Moosgummi ein- oder ausblenden")]
	return [k, ""]


func build_toggles(v: VBoxContainer) -> void:
	"""real-haube-v6: two toggle buttons «Haube» / «Halterung» under «Ansicht» (like MoveEye #v6-tg; pressed = blue), only for v6"""
	if not ok():
		return
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 4)
	v.add_child(r)
	_ui["tg_row"] = r
	for k in HAUBEN + ["halterung"]:
		var b := Button.new()
		b.text = knopf(k)[0]
		b.tooltip_text = knopf(k)[1]
		b.toggle_mode = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
		var kk: String = k
		b.toggled.connect(func(p_on: bool): set_toggle(kk, p_on))
		r.add_child(b)
		_ui["tg_" + k] = b
		if k == "regen":
			b.visible = E.has("regenhaube")               # real-v7-beta2: only a line whose model has the rain hood (v7)
	r.visible = on
	var ra := HBoxContainer.new()                         # gehaeuse-5: Kabel, geplante Teile, Kleinteile
	ra.add_theme_constant_override("separation", 4)
	v.add_child(ra)
	_ui["art_row"] = ra
	for k in ARTEN:
		var b := Button.new()
		b.text = knopf(k)[0]
		b.tooltip_text = knopf(k)[1]
		b.toggle_mode = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
		var kk: String = k
		b.toggled.connect(func(p_on: bool): set_zeigen(kk, p_on))
		ra.add_child(b)
		_ui["art_" + k] = b
	ra.visible = on and hat_arten()
	kopf.build_ui(v)                                      # real-sim-werkstatt-kopf: «Kopf bewegen» right under the toggles
	build_sel(v)


# ---- several parts (real-werkstatt-mehrfach, like MoveEye 639wd #v6-ms) ------------------------------------------------------
func gruppen() -> Array:
	"""the group buttons, only from the model data (gruppe base / pan / tilt, druck, ids kleb_* = Klebehalter K1–K4); the parts
	with their own button and the side holder are not in the big groups. The same rules as MoveEye geh6_gruppen()."""
	var out := []
	for g in GRUPPEN:
		var k: String = g[0]
		var ids := []
		for e in M.get("teile", []):
			var i := str(e.get("id", ""))
			if e.has("teil_von"):                         # weitere Farbe eines Bauteils
				continue
			var ja := false
			if k == "kleb":
				ja = i.begins_with("kleb_")
			elif i in UMSCHALT:
				ja = false
			elif k in ["base", "pan", "tilt"]:
				ja = str(e.get("gruppe", "")) == k
			else:
				ja = bool(e.get("druck", false)) == (k == "druck")
			if ja and (P.is_empty() or P.has(i)):
				ids.append(i)
		if not ids.is_empty():
			out.append({"id": k, "name": str(g[1]), "teile": ids})
	return out


func in_sel(id: String) -> bool:
	return id in msel


func nur_aktiv() -> bool:
	if not nur_sel:
		return false
	for i in msel:
		if P.has(i):
			return true
	return false


func _changed(reframe := false) -> void:
	if msel.is_empty():
		nur_sel = false
	if sel != "" and not in_sel(sel):
		sel = str(msel.back()) if not msel.is_empty() else ""
	var was_framed: bool = _ui.get("framed", false)
	w._paint()
	var now := nur_aktiv() and solo == ""
	if now and (reframe or not was_framed):
		frame_sel()
	elif not now and was_framed and solo == "":
		w.min_dist = 0.12
		w.cam.near = 0.01
		w.set_view(145.0, 22.0, 0.7)
	_ui["framed"] = now


func toggle(id: String, keep := false) -> void:
	"""a tap in 3D / a tick: add or remove (keep = only add: the second tap of a double-tap); a tap beside the model: only the card"""
	step = 0
	if id == "" or not P.has(id):
		sel = ""
		w._paint()
		return
	if in_sel(id) and not keep:
		msel.erase(id)
		sel = str(msel.back()) if not msel.is_empty() else ""
	else:
		if not in_sel(id):
			msel.append(id)
		sel = id
	_changed()


func add(id: String) -> void:
	"""from a list («Teil im 3D zeigen») or the command pick: add it (empty = clear everything)"""
	step = 0
	if id == "" or not P.has(id):
		msel = []
		sel = ""
	else:
		if not in_sel(id):
			msel.append(id)
		sel = id
	_changed()


func clear_sel() -> void:
	msel = []
	sel = ""
	nur_sel = false
	_changed()


func set_nur(v: bool) -> void:
	nur_sel = v and not msel.is_empty()
	_changed(nur_sel)


func set_group(k: String) -> void:
	for g in gruppen():
		if g["id"] != k:
			continue
		var all := true
		for i in g["teile"]:
			if not in_sel(i):
				all = false
		for i in g["teile"]:
			if all:
				msel.erase(i)
			elif not in_sel(i):
				msel.append(i)
		if not all:
			sel = ""
		step = 0
		_changed()
		return


func frame_sel() -> void:
	"""the camera frames the selected parts together (like MoveEye frameSel)"""
	var box := AABB()
	var n := 0
	for i in msel:
		if not P.has(i):
			continue
		var mi: MeshInstance3D = P[i]["mi"]
		if not mi.visible:
			continue
		var a: AABB = mi.transform * mi.mesh.get_aabb()
		box = a if n == 0 else box.merge(a)
		n += 1
	if n == 0:
		return
	var r := maxf(0.006, box.size.length() / 2.0)
	w.min_dist = maxf(0.008, minf(0.12, r * 0.5))
	w.cam.near = maxf(0.0005, minf(0.01, r / 60.0))
	w.target = box.get_center()
	w.yaw = 145.0
	w.pitch = 22.0
	w.dist = clampf(r / sin(EINZEL.fit_fov(w) / 2.0) * 1.1, w.min_dist, 2.0)
	w._place_cam()


func build_sel(v: VBoxContainer) -> void:
	"""the block «Auswahl» under the view buttons: count, «Nur Auswahl» · «Auswahl leeren», group buttons, parts to tick"""
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	v.add_child(box)
	_ui["sel_box"] = box
	# Sim 3.105.0 / MoveEye 4.96.0 (Besitzer 15.12.2026 «/build einklappbar, beim ersten Aufruf alles zu»): «Auswahl» ist eine Klappe
	# (gemerkt wie die anderen der Werkstatt, id «v6-ms» wie MoveEye); Zähler, Knöpfe, Gruppen und Liste darin
	var fb := WK.fold(box, "v6-ms", T.t("Auswahl"), false)
	var nl := UI.small("")
	nl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fb.add_child(nl)
	_ui["sel_n"] = nl
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 4)
	fb.add_child(r)
	var bo := Button.new()
	bo.text = T.t("Nur Auswahl")
	bo.toggle_mode = true
	bo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bo.clip_text = true
	bo.toggled.connect(func(p_on: bool): set_nur(p_on))
	r.add_child(bo)
	_ui["sel_only"] = bo
	var bc := Button.new()
	bc.text = T.t("Auswahl leeren")
	bc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bc.clip_text = true
	bc.pressed.connect(clear_sel)
	r.add_child(bc)
	_ui["sel_clear"] = bc
	var gf := HFlowContainer.new()
	gf.add_theme_constant_override("h_separation", 4)
	gf.add_theme_constant_override("v_separation", 4)
	fb.add_child(gf)
	_ui["sel_groups"] = gf
	var lb := Button.new()
	lb.text = "☑ " + T.t("Teile ankreuzen")
	lb.toggle_mode = true
	lb.alignment = HORIZONTAL_ALIGNMENT_LEFT
	lb.toggled.connect(func(p_on: bool):
		ml_open = p_on
		if _ui.has("sel_list") and is_instance_valid(_ui["sel_list"]):
			(_ui["sel_list"] as Control).visible = p_on)
	fb.add_child(lb)
	_ui["sel_list_btn"] = lb
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 0)
	lv.visible = ml_open
	fb.add_child(lv)
	_ui["sel_list"] = lv
	var hint := UI.small(T.t("Antippen = dazu / weg · Doppeltipp = nur dieses Teil"))
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fb.add_child(hint)
	box.visible = on
	_sel_fill()


func _sel_fill() -> void:
	"""the group buttons and the parts to tick (once the model is there: the ids come from it)"""
	if not _ui.has("sel_groups") or not is_instance_valid(_ui["sel_groups"]):
		return
	var gf: Control = _ui["sel_groups"]
	var lv: Control = _ui["sel_list"]
	if gf.get_child_count() > 0 or P.is_empty():
		return
	for g in gruppen():
		var b := Button.new()
		b.text = T.t(str(g["name"])) + " · %d" % (g["teile"] as Array).size()
		b.tooltip_text = T.t("Alle Teile dieser Gruppe auswählen (nochmals = wieder weg)")
		b.toggle_mode = true
		var gk: String = g["id"]
		b.pressed.connect(func(): set_group(gk))
		gf.add_child(b)
		_ui["sel_gr_" + gk] = b
	var ids := []
	for t in D.get("teile", []):
		var i := str(t.get("modell", ""))
		if P.has(i) and not (i in ids):
			ids.append(i)
	for e in M.get("teile", []):
		if e.has("teil_von"):
			continue
		var i := str(e.get("id", ""))
		if P.has(i) and not (i in ids):
			ids.append(i)
	for i in ids:
		var c := CheckBox.new()
		c.text = pname(i)
		c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var ii: String = i
		c.toggled.connect(func(p_on: bool):
			if p_on != in_sel(ii):
				toggle(ii))
		lv.add_child(c)
		_ui["sel_ck_" + i] = c


func _sel_ui() -> void:
	if not _ui.has("sel_box") or not is_instance_valid(_ui["sel_box"]):
		return
	_sel_fill()
	var dis := solo != ""
	(_ui["sel_n"] as Label).text = T.t("%d Teile ausgewählt") % msel.size() if not msel.is_empty() else \
		T.t("Nichts ausgewählt – Teile im 3D antippen, in der Liste ankreuzen oder eine Gruppe wählen.")
	(_ui["sel_only"] as Button).set_pressed_no_signal(nur_sel)
	(_ui["sel_only"] as Button).disabled = dis or msel.is_empty()
	(_ui["sel_clear"] as Button).disabled = dis or msel.is_empty()
	for g in gruppen():
		var k := "sel_gr_" + str(g["id"])
		if not _ui.has(k):
			continue
		var all := true
		for i in g["teile"]:
			if not in_sel(i):
				all = false
		(_ui[k] as Button).set_pressed_no_signal(all)
		(_ui[k] as Button).disabled = dis
	for k in _ui:
		if str(k).begins_with("sel_ck_") and is_instance_valid(_ui[k]):
			(_ui[k] as CheckBox).set_pressed_no_signal(in_sel(str(k).substr(7)))
			(_ui[k] as CheckBox).disabled = dis
		elif str(k).begins_with("page_ck_") and is_instance_valid(_ui[k]):
			(_ui[k] as CheckBox).set_pressed_no_signal(in_sel(str((_ui[k] as CheckBox).get_meta("id", ""))))


func set_toggle(k: String, v: bool) -> void:
	if not tg.has(k):
		return
	tg[k] = v
	if v and k in HAUBEN:                                 # only one hood at a time (transport hood 34 or rain hood 42)
		for h in HAUBEN:
			if h != k:
				tg[h] = false
	if on:
		w._paint()


func hat_arten() -> bool:
	for id in E:
		if str(E[id].get("art", "")) in ARTEN:
			return true
	return false


func set_zeigen(k: String, v: bool) -> void:
	"""gehaeuse-5: Kabel / geplante Teile / Kleinteile zeigen (gespeichert)"""
	if not zeigen.has(k):
		return
	zeigen[k] = v
	var f := FileAccess.open(ZEIGEN_PFAD, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(zeigen))
		f.close()
	if on:
		w._paint()


func _kabel_stellen() -> void:
	"""die Kabel am Kopf zur Stellung der Schieber; beim Zerlegen und beim Einzelteil sind sie weg, bei «Nur Auswahl» nur, wenn gewählt"""
	if kabel == null:
		return
	var gewaehlt := in_sel("kabel_schlaufe") or in_sel("kabel_kopf_innen") or sel in ["kabel_schlaufe", "kabel_kopf_innen"]
	kabel.zeige(solo == "" and w.explode < 0.01 and (gewaehlt if nur_aktiv() else (gewaehlt or bool(zeigen["kabel"]))))
	_kabel_pan.transform = kopf.pan_xf()
	kabel.stelle(kopf.pan, kopf.tilt, bool(tg["regen"]), bool(tg["haube"]))


func _hidden_by_toggle(id: String) -> bool:
	var art := str((E.get(id, {}) as Dictionary).get("art", ""))
	if art in ARTEN and not bool(zeigen[art]):
		return true
	for k in TG:
		if id in TG[k]:
			return not bool(tg.get(k, false))
	return false


func apply_ui() -> void:
	"""show / hide what belongs to v6 or to 5.x in the window"""
	if _ui.is_empty():
		return
	if _ui.has("tg_row") and is_instance_valid(_ui["tg_row"]):
		(_ui["tg_row"] as Control).visible = on
	if _ui.has("tg_regen") and is_instance_valid(_ui["tg_regen"]):   # real-v7-beta2: only a line with the rain hood in its model
		(_ui["tg_regen"] as Control).visible = E.has("regenhaube")
	if _ui.has("art_row") and is_instance_valid(_ui["art_row"]):
		(_ui["art_row"] as Control).visible = on and hat_arten()
	if _ui.has("sel_box") and is_instance_valid(_ui["sel_box"]):
		(_ui["sel_box"] as Control).visible = on
	if kopf != null:
		kopf.visible(on)
	if not _ui.has("case_v5"):
		return
	(_ui["case_v5"] as Button).set_pressed_no_signal(not on)
	(_ui["case_v6"] as Button).set_pressed_no_signal(on and linie == "v6")
	if _ui.has("case_v7"):
		(_ui["case_v7"] as Button).set_pressed_no_signal(on and linie == "v7")
	(_ui["warn"] as Control).visible = on
	(_ui["masse"] as Control).visible = on
	for k in w._w:
		if str(k).begins_with("var_row_") or k in ["var_head", "var_masse", "v52", "plates_btn"]:
			if is_instance_valid(w._w[k]):
				(w._w[k] as Control).visible = not on
	if w._w.has("solo_btn") and on and is_instance_valid(w._w["solo_btn"]):   # (schnell wieder geschlossen)
		(w._w["solo_btn"] as Control).visible = false
		(w._w["solo_hint"] as Control).visible = false
		(w._w["all_btn"] as Control).visible = false
	if w._w.has("title") and is_instance_valid(w._w["title"]):
		(w._w["title"] as Label).text = w._title_text()
	if root != null:
		root.visible = on


func set_on(v: bool) -> void:
	on = v and ok()
	sel = ""
	step = 0
	solo = ""
	msel = []
	nur_sel = false
	_ui.erase("framed")
	w.min_dist = 0.12
	if w.cam != null:
		w.cam.near = 0.01
	if w._w.has("bench") and is_instance_valid(w._w["bench"]):
		(w._w["bench"] as Node3D).visible = true
	if on:
		ensure_world()
	apply_ui()


# ---- the 3D world -------------------------------------------------------------------------------------------------------
func ensure_world() -> void:
	if root != null or w.world == null:
		return
	root = Node3D.new()
	root.name = "gehaeuse_%s_beta" % linie
	w.world.add_child(root)
	var ms := GH.load_parts(str(LINIEN[linie][2]))
	for id in E:
		if not ms.has(id):
			continue
		var mi: MeshInstance3D = ms[id]
		var m := StandardMaterial3D.new()
		m.albedo_color = Color.from_string(str(E[id].get("farbe", "")), Color.GRAY)
		m.roughness = 0.6
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = m
		root.add_child(mi)
		P[id] = {"mi": mi, "mat": m, "base": m.albedo_color, "t0": mi.transform}
	for k in ms:
		if (ms[k] as MeshInstance3D).get_parent() == null:
			(ms[k] as MeshInstance3D).free()
	kopf.model_ready()
	if linie == "v7":
		kabel = KABEL.new()
		_kabel_pan = Node3D.new()
		root.add_child(_kabel_pan)
		if not kabel.bau(root, _kabel_pan):
			kabel = null


func closed() -> void:
	if kopf != null:
		kopf.closed()
	root = null
	kabel = null
	P = {}
	sel = ""
	solo = ""
	msel = []
	nur_sel = false
	_ui = {}


func _cur() -> Array:
	return (steps()[step - 1] as Dictionary).get("teile", []) if step > 0 and step <= steps().size() else []


# ---- only this part (mw-werkstatt-solo, 02.12.2026; like MoveEye 639wd g6Solo) -----------------------------------------------
func set_solo(id: String) -> void:
	"""only this part: the others hidden, the camera frames it (turn / zoom as usual); empty = all parts again"""
	var was := solo
	solo = id if P.has(id) else ""
	if solo != "":
		sel = solo
		step = 0
		if not in_sel(solo):
			msel.append(solo)
	w._paint()
	if solo != "":
		frame()
	elif was != "" and nur_aktiv():                   # back to «Nur Auswahl»: the selection framed again
		w.min_dist = 0.12
		w.cam.near = 0.01
		frame_sel()
		_ui["framed"] = true
	elif was != "":
		w.min_dist = 0.12
		w.cam.near = 0.01
		w.set_view(145.0, 22.0, 0.7)


func frame() -> void:
	"""the camera on the single part (like werkstatt_einzel.frame)"""
	if not P.has(solo):
		return
	var mi: MeshInstance3D = P[solo]["mi"]
	var aabb: AABB = mi.transform * mi.mesh.get_aabb()
	var r := maxf(0.006, aabb.size.length() / 2.0)
	w.min_dist = maxf(0.008, r * 0.5)
	w.cam.near = maxf(0.0005, r / 60.0)
	w.target = aabb.get_center()
	w.yaw = 145.0
	w.pitch = 24.0
	w.dist = clampf(r / sin(EINZEL.fit_fov(w) / 2.0) * 1.1, w.min_dist, 2.0)
	w._place_cam()


func paint() -> void:
	"""like werkstatt._paint, for v6: the 5.x parts hidden, the v6 parts, the card of the part and the assembly"""
	for id in w.parts:
		(w.parts[id]["mi"] as MeshInstance3D).visible = false
	if root != null:
		root.visible = true
	if w.einzel != null and w.einzel._inset_vpc != null and is_instance_valid(w.einzel._inset_vpc):
		w.einzel._inset_vpc.visible = false            # «Wo es hingehört» belongs to 5.4
	if w._w.has("bench"):
		(w._w["bench"] as Node3D).position.y = -float(M.get("kippachse_ueber_boden_m", 0.14)) - 0.0005
		(w._w["bench"] as Node3D).visible = solo == "" and not nur_aktiv()
	var cur := _cur()
	var only := nur_aktiv()                          # real-werkstatt-mehrfach: only the selection
	for id in P:
		var p: Dictionary = P[id]
		var mi: MeshInstance3D = p["mi"]
		var e: Dictionary = E.get(id, {})
		var hit: bool = haupt(id) in cur
		if solo != "":                               # only this part, where it is built in, without explosion
			mi.visible = haupt(id) == solo
			mi.transform = p.get("t0", Transform3D.IDENTITY)
			kopf.overlay("", mi)
			var ms: StandardMaterial3D = p["mat"]
			ms.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
			ms.albedo_color = Color(p["base"], 1.0)
			ms.emission_enabled = false
			continue
		var ins: bool = in_sel(haupt(id)) or haupt(id) == sel
		if kabel != null and id in kabel.ersetzt() and w.explode < 0.01:
			mi.visible = false                       # dafür die Kabel, die sich mitbiegen
		elif only:
			mi.visible = ins
		else:
			mi.visible = ins or ((bool(e.get("druck", false)) or w.inner or hit) and (not _hidden_by_toggle(id) or hit))
		var ev: Array = e.get("explosion", [0, 0, 0])
		var t0: Transform3D = p.get("t0", Transform3D.IDENTITY)   # real-sim-werkstatt-kopf: pan / tilt like the servos
		mi.transform = kopf.xf(id) * Transform3D(t0.basis, t0.origin + Vector3(float(ev[0]), float(ev[1]), float(ev[2])) * w.explode)
		kopf.overlay(id, mi)
		var m: StandardMaterial3D = p["mat"]
		var see: bool = w.xray and bool(e.get("druck", false)) and not hit and not ins
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if see else BaseMaterial3D.TRANSPARENCY_DISABLED
		m.albedo_color = Color(p["base"], DRUCK_ALPHA if see else 1.0)
		var hi: bool = ins or hit
		m.emission_enabled = hi
		if hi:
			m.emission = UI.ACC if ins else Color("#f59a4a")
			m.emission_energy_multiplier = 0.55 if ins else 0.45
	var W: Dictionary = w._w
	(W["explode"] as HSlider).set_value_no_signal(w.explode)
	(W["xray"] as CheckButton).set_pressed_no_signal(w.xray)
	(W["inner"] as CheckButton).set_pressed_no_signal(w.inner)
	(W["explode"] as HSlider).editable = solo == ""        # the view controls rest while one part is shown alone
	(W["xray"] as BaseButton).disabled = solo != ""
	(W["inner"] as BaseButton).disabled = solo != ""
	for k in tg:                                          # real-haube-v6: the toggle buttons show the state, rest while one part is alone
		if _ui.has("tg_" + k) and is_instance_valid(_ui["tg_" + k]):
			(_ui["tg_" + k] as Button).set_pressed_no_signal(bool(tg[k]))
			(_ui["tg_" + k] as Button).disabled = solo != ""
	for k in ARTEN:
		if _ui.has("art_" + k) and is_instance_valid(_ui["art_" + k]):
			(_ui["art_" + k] as Button).set_pressed_no_signal(bool(zeigen[k]))
			(_ui["art_" + k] as Button).disabled = solo != ""
	_kabel_stellen()
	_sel_ui()
	kopf.after_paint()
	kopf._show()
	(W["solo_btn"] as Control).visible = sel != "" and solo == ""
	(W["solo_hint"] as Control).visible = sel != "" and solo == ""
	(W["all_btn"] as Control).visible = solo != ""
	var t := teil(sel)
	(W["name"] as Label).text = pname(sel) if sel != "" else T.t("Teil anklicken – oder einen Schritt der Montage wählen.")
	if sel == "" and not msel.is_empty():
		(W["name"] as Label).text = T.t("Auswahl") + " · " + T.t("%d Teile ausgewählt") % msel.size()
	if solo != "":
		(W["name"] as Label).text = T.t("Einzelteil") + ": " + pname(sel)
	var bt := ""
	if sel != "" and t.is_empty():
		bt = T.t("Zukaufteil – nur zum Ansehen")
	elif not t.is_empty():
		bt = T.t("Druckteil") + " · × %d · %s · %s %s · %s %s" % [int(t["stueck"]), str(t["material"]), T.t("Füllung"), str(t["fuellung"]),
				T.t("Stützen"), "✓" if bool(t["stuetzen"]) else T.t("keine")]
		bt += "\n" + T.t("liegt auf") + ": " + tx(t["liegt"]) + " · " + T.t("ca. %s h") % str(t["h"]) + "\n" + str(t["datei"]).get_file()
	if solo != "" and E.has(solo):                       # the size like MoveEye (bounding box of the simplified model)
		var g: Array = E[solo].get("groesse", [])
		if g.size() == 3:
			var mm := []
			for x in g:
				var v := float(x) * 1000.0
				var s_ := str(roundi(v)) if v >= 20.0 else str(snappedf(v, 0.1))
				mm.append(s_ if T.lang() == "en" else s_.replace(".", ","))
			bt = T.t("Grösse (Bounding Box): %s mm") % " × ".join(mm) + ("\n" + bt if bt != "" else "")
	if sel == "" and not msel.is_empty() and solo == "":
		var nm := []
		for i in msel:
			nm.append(pname(str(i)))
		bt = " · ".join(nm)
	elif msel.size() > 1 and solo == "":
		bt = T.t("Auswahl") + " · " + T.t("%d Teile ausgewählt") % msel.size() + ("\n" + bt if bt != "" else "")
	(W["bom"] as Label).text = bt
	var sn := 0
	for s in steps():
		if sel != "" and sel in (s as Dictionary).get("teile", []):
			sn = int(s["nr"])
			break
	(W["pstep"] as Label).text = (T.t("Montage: Schritt %d – %s") % [sn, tx(steps()[sn - 1]["titel"])]) if sn > 0 else ""
	(W["gostep"] as Button).visible = sn > 0 and sn != step
	var n := steps().size()
	if step == 0:
		(W["snr"] as Label).text = T.t("%d Schritte") % n
		(W["stitle"] as Label).text = T.t("Montage v7 Beta – kurz") if linie == "v7" else (T.t("Montage v6 – kurz") if std() else T.t("Montage v6 Beta – kurz"))
		(W["stext"] as Label).text = T.t("Schritt antippen: seine Teile leuchten im 3D.")
		(W["next"] as Button).text = T.t("Montage starten") + " ▶"
	else:
		var s: Dictionary = steps()[step - 1]
		var names := []
		for i in s.get("teile", []):
			names.append(pname(str(i)))
		(W["snr"] as Label).text = T.t("Schritt %d von %d") % [step, n]
		(W["stitle"] as Label).text = tx(s["titel"])
		(W["stext"] as Label).text = tx(s["text"]) + "\n" + " · ".join(names)
		(W["next"] as Button).text = T.t("Weiter") + " ▶"
	(W["prev"] as Button).disabled = step <= 1
	(W["next"] as Button).disabled = step >= n
	(W["end"] as Button).visible = step > 0
	(W["sdone"] as CheckBox).visible = false
	for td in w.TABS:
		(W["tab_" + str(td[0])] as Button).set_pressed_no_signal(str(td[0]) == w.tab)


func pick_at(o: Vector3, d: Vector3) -> String:
	"""the v6 part on the ray (with «durchsichtig» the bought parts first)"""
	var best := ""
	var best_t := INF
	for pass_ in [0, 1]:
		for id in P:
			var p: Dictionary = P[id]
			var mi: MeshInstance3D = p["mi"]
			if not mi.visible:
				continue
			if w.xray and pass_ == 0 and bool(E.get(id, {}).get("druck", false)):
				continue
			var inv := mi.global_transform.affine_inverse()
			var lo: Vector3 = inv * o
			var ld: Vector3 = (inv.basis * d).normalized()
			if mi.mesh.get_aabb().grow(0.002).intersects_ray(lo, ld) == null:
				continue
			if not p.has("faces"):
				p["faces"] = mi.mesh.get_faces()
			var fs: PackedVector3Array = p["faces"]
			for i in range(0, fs.size(), 3):
				var hit = Geometry3D.ray_intersects_triangle(lo, ld, fs[i], fs[i + 1], fs[i + 2])
				if hit != null and (hit as Vector3).distance_to(lo) < best_t:
					best_t = (hit as Vector3).distance_to(lo)
					best = id
		if best != "" or not w.xray:
			break
	return haupt(best)


# ---- the pages (Teile, Einkauf, Drucken): v6 instead of 5.x; the other tabs keep 5.4 with the hint on top ---------------
func _warn(wv: VBoxContainer, liste: bool) -> VBoxContainer:
	"""the orange hint: only the first sentence stays, the rest + «Vor dem Druck nachmessen (N)» folded (real-werkstatt-klappen,
	Besitzer 14.12.2026 22:03; like MoveEye g6Warn, the same state «g6-warn»)"""
	var hs: Array = WK.erster_satz(tx(D.get("hinweis")))
	var h := Label.new()
	h.text = "⚠ " + str(hs[0])
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_theme_color_override("font_color", UI.ORG)
	wv.add_child(h)
	var N: Array = D.get("nachmessen", [])
	var f := WK.fold(wv, "g6-warn", T.t("Vor dem Druck nachmessen") + " (%d)" % N.size(), false)
	_ui["warn_fold"] = f
	if str(hs[1]) != "":
		var r := UI.small(str(hs[1]), UI.ORG)
		r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		f.add_child(r)
	if liste:
		var mt := T.t("Vor dem Druck nachmessen") + ":"
		for n in N:
			mt += "\n•  " + tx(n)
		var ml := UI.small(mt, UI.TXT)
		ml.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		f.add_child(ml)
	var en := UI.small(T.t("Elektronik, Verkabeln und Software: wie Gehäuse 5.4."))
	en.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	f.add_child(en)
	return f


func banner(pv: VBoxContainer) -> void:
	var wp := PanelContainer.new()
	wp.add_theme_stylebox_override("panel", UI.box(Color(UI.ORG, 0.13), UI.ORG, 10, 8, 1))
	pv.add_child(wp)
	var wv := VBoxContainer.new()
	wv.add_theme_constant_override("separation", 3)
	wp.add_child(wv)
	_warn(wv, true)


func _einkauf_alle(pv: VBoxContainer) -> void:
	"""08.12.2026 (Besitzer): ONE complete list for a v6 device, per package with the total (like MoveEye 639wd g6BuyAll)"""
	pv.add_child(UI.heading(T.t("Einkauf v7 Beta – alles für ein Gerät") if linie == "v7" else T.t("Einkauf v6 – alles für ein Gerät")))
	w._lbl(pv, tx(D.get("einkauf_hinweis")), UI.MUT)
	var all := pakete()
	var P: Dictionary = all[0] if all.size() > 0 else {}
	for p in all:
		if p["id"] == pak:
			P = p
	var br := HBoxContainer.new()
	br.add_theme_constant_override("separation", 4)
	pv.add_child(br)
	var g := ButtonGroup.new()
	for p in all:
		var b := Button.new()
		b.text = "%s · CHF %.2f" % [T.t(str(p["name"])), float(p["summe"])]
		b.toggle_mode = true
		b.button_group = g
		b.button_pressed = p["id"] == P.get("id", "")
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
		var pid: String = p["id"]
		b.pressed.connect(func():
			pak = pid
			w.set_tab("einkauf"))
		br.add_child(b)
		_ui["pak_" + pid] = b
	if P.is_empty():
		return
	w._lbl(pv, tx(P["text"]), UI.MUT)
	# real-werkstatt-klappen (Besitzer 14.12.2026 22:40 «Ja», like MoveEye g6BuyAll): the package switch stays; each group of the list and
	# «Optional» folded on its own (closed by default), the title with the number of lines; the total always visible
	var grp := []                                         # [[gruppe, name, [lines]]] in the order of the list
	for b in P["zeilen"]:
		var gid := str(b.get("gruppe", ""))
		var hit: Array = []
		for gg in grp:
			if gg[0] == gid:
				hit = gg
		if hit.is_empty():
			hit = [gid, _gruppe_name(b), []]
			grp.append(hit)
		(hit[2] as Array).append(b)
	_ui["buy_folds"] = []
	for gg in grp:
		var f := WK.fold(pv, "g6-buy-" + str(gg[0]), "%s (%d)" % [str(gg[1]), (gg[2] as Array).size()], false)
		_ui["buy_folds"].append(f)
		for b in gg[2]:
			_buy_line(f, b)
	var tl: Label = w._lbl(pv, T.t("Gesamt (Schätzung)") + " · %s: ≈ %.2f" % [T.t(str(P["name"])), float(P["summe"])], UI.TXT, true)
	_ui["buy_sum"] = tl
	if not (P["extras"] as Array).is_empty():
		var fo := WK.fold(pv, "g6-buy-optional", T.t("Optional (nicht in der Summe)") + " (%d)" % (P["extras"] as Array).size(), false)
		_ui["buy_folds"].append(fo)
		for b in P["extras"]:
			_buy_line(fo, b)


func _buy_line(parent: Control, b: Dictionary) -> void:
	var v: VBoxContainer = w._card(parent)
	var nm: String = T.t(str(b["name"])) if bool(b.get("de", false)) else tx(b["name"])
	w._lbl(v, "%s  %s  –  %s%.2f" % [T.t(str(b["menge"])) if bool(b.get("de", false)) else str(b["menge"]), nm,
		"≈ " if bool(b.get("schaetzung", false)) else "", float(b.get("preis", 0.0))])
	if str(b.get("nr", "")) != "":
		w._lbl(v, T.t(str(b["nr"])) if bool(b.get("de", false)) else str(b["nr"]), UI.MUT)


func page(pv: VBoxContainer, tab: String) -> bool:
	match tab:
		"teile":
			pv.add_child(UI.heading(T.t("Druckteile v7 Beta") if linie == "v7" else (T.t("Druckteile v6") if std() else T.t("Druckteile v6 Beta"))))
			for t in D.get("teile", []):
				var r := HBoxContainer.new()
				pv.add_child(r)
				var ck := CheckBox.new()                  # real-werkstatt-mehrfach: tick = in the selection
				var mid := str(t.get("modell", ""))
				ck.button_pressed = in_sel(mid)
				ck.disabled = mid == ""                    # real-v7-beta1: 43 / 44 without a place in the model
				ck.tooltip_text = T.t("Auswahl")
				ck.toggled.connect(func(p_on: bool):
					if p_on != in_sel(mid):
						toggle(mid))
				r.add_child(ck)
				ck.set_meta("id", mid)
				_ui["page_ck_" + str(t["nr"])] = ck
				var l: Label = w._lbl(r, "%s  %s  × %d  ·  %s" % [str(t["nr"]), tx(t["name"]), int(t["stueck"]), str(t["material"])])
				l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				var b := Button.new()
				b.text = T.t("Teil im 3D zeigen")
				var id := str(t.get("modell", ""))
				b.disabled = id == ""                     # real-v7-beta1: 43 / 44 without a place in the model
				b.pressed.connect(func():
					w.set_tab("uebersicht")
					w.select(id))
				r.add_child(b)
			return true
		"einkauf":
			if std() and not (DATEN.BAU.get("pakete", {}) as Dictionary).is_empty():
				_einkauf_alle(pv)
				return true
			pv.add_child(UI.heading(T.t("Einkauf v6 (Gehäuseteile; Elektronik wie 5.4)") if std() else T.t("Einkauf v6 Beta (nur was neu ist)")))
			w._lbl(pv, tx(D.get("einkauf_hinweis")), UI.MUT)
			var sum := 0.0
			for b in D.get("einkauf", []):
				sum += float(b.get("preis", 0.0))
				var v: VBoxContainer = w._card(pv)
				w._lbl(v, "%s  %s  –  %s%.2f" % [str(b["menge"]), tx(b["name"]), "≈ " if bool(b.get("schaetzung", false)) else "", float(b.get("preis", 0.0))])
				if str(b.get("nr", "")) != "":
					w._lbl(v, str(b["nr"]), UI.MUT)
			w._lbl(pv, T.t("Gesamt (Schätzung)") + ": ≈ %.2f" % sum, UI.TXT, true)
			return true
		"drucken":
			pv.add_child(UI.heading(T.t("Druckdateien v7 Beta") if linie == "v7" else (T.t("Druckdateien v6") if std() else T.t("Druckdateien v6 Beta"))))
			var br := HBoxContainer.new()
			br.add_theme_constant_override("separation", 8)
			pv.add_child(br)
			var db := Button.new()
			db.text = "⬇ " + (T.t("Alle Druckdaten v7 Beta herunterladen (ZIP, %s MB)") if linie == "v7" else (T.t("Alle Druckdaten v6 herunterladen (ZIP, %s MB)") if std() else T.t("Alle Druckdaten v6 Beta herunterladen (ZIP, %s MB)"))) % mb(pin().get("groesse", 0))
			UI.primary(db)
			db.pressed.connect(download)
			br.add_child(db)
			_ui["dl_btn"] = db
			var ob := Button.new()
			ob.text = T.t("Ordner öffnen")
			ob.pressed.connect(func():
				if not w.has_meta("no_shell"):
					OS.shell_show_in_file_manager(str(dl["path"])))
			br.add_child(ob)
			_ui["dl_open"] = ob
			var sl: Label = w._lbl(pv, "", UI.MUT)
			_ui["dl_state"] = sl
			w._lbl(pv, tx(D.get("druck_hinweis")), UI.MUT)
			# real-werkstatt-klappen (Besitzer 14.12.2026 22:00 «Drucker passt», like MoveEye g6Print): single files (+ SHA-256) folded,
			# plates open
			var fe := WK.fold(pv, "g6-einzel", T.t("Einzelne Dateien aus dem ZIP") + " (%d)" % (D.get("teile", []) as Array).size(), false)
			_ui["fold_einzel"] = fe
			var shl := "%s  ·  SHA-256 %s" % [str(pin().get("datei", "")), str(pin().get("sha256", ""))]
			w._lbl(fe, shl, UI.MUT)
			w._lbl(fe, T.t("Einzelne STL und Platten: im ZIP oder in MoveEye (Bauen → Drucken)."), UI.MUT)
			for t in D.get("teile", []):
				var v: VBoxContainer = w._card(fe)
				w._lbl(v, "%s  %s  × %d" % [str(t["nr"]), tx(t["name"]), int(t["stueck"])])
				w._lbl(v, "%s  ·  %s %s  ·  %s %s  ·  %s %s  ·  %s" % [str(t["material"]), T.t("Füllung"), str(t["fuellung"]), T.t("Stützen"),
						"✓" if bool(t["stuetzen"]) else T.t("keine"), T.t("liegt auf"), tx(t["liegt"]), T.t("ca. %s h") % str(t["h"])], UI.MUT)
			var fp := WK.fold(pv, "g6-platten", T.t("Druckplatten (3MF)") + " (%d)" % (D.get("platten", []) as Array).size(), true)
			_ui["fold_platten"] = fp
			for p in D.get("platten", []):
				w._lbl(fp, "%s  ·  %s  ·  %s" % [str(p["datei"]).get_file(), str(p["material"]), ", ".join(p["teile"])])
			_dl_ui()
			return true
	return false


# ---- download of the Beta ZIP (exact size + SHA-256, else discarded) -------------------------------------------------------
func target_dir() -> String:
	if w.has_meta("v6_dir"):                            # tests: an own folder
		return str(w.get_meta("v6_dir"))
	var d := OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS)
	if d == "" or not DirAccess.dir_exists_absolute(d):
		d = ProjectSettings.globalize_path("user://")
	return d


func check(p: String) -> bool:
	if not FileAccess.file_exists(p):
		return false
	var f := FileAccess.open(p, FileAccess.READ)
	if f == null or f.get_length() != int(pin().get("groesse", -1)):
		return false
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	while f.get_position() < f.get_length():
		h.update(f.get_buffer(1 << 20))
	return h.finish().hex_encode() == str(pin().get("sha256", "x"))


func download() -> void:
	if dl["state"] == "load" or pin().is_empty():
		return
	var dest := target_dir().path_join(str(pin()["datei"]))
	dl["path"] = dest
	if check(dest):
		dl.merge({"state": "ok", "msg": "", "got": int(pin()["groesse"])}, true)
		_dl_ui()
		return
	var part := dest + ".part"
	if FileAccess.file_exists(part):
		DirAccess.remove_absolute(part)
	if _http == null or not is_instance_valid(_http):
		_http = HTTPRequest.new()
		_http.use_threads = true
		w.add_child(_http)
		_http.request_completed.connect(_done)
	_http.download_file = part
	_http.timeout = 900.0
	_http.max_redirects = 8
	_http.body_size_limit = int(pin()["groesse"]) + 1
	var url := str(w.get_meta("v6_url")) if w.has_meta("v6_url") else str(pin()["url"])   # tests: a local server (the pin stays)
	dl.merge({"state": "load", "msg": "", "got": 0}, true)
	if _http.request(url, ["User-Agent: MoveEyeSim3D-Bauen"]) != OK:
		dl.merge({"state": "err", "msg": "request"}, true)
	_dl_ui()


func _done(result: int, code: int, _h: PackedStringArray, _b: PackedByteArray) -> void:
	var dest := str(dl["path"])
	var part := dest + ".part"
	if result == HTTPRequest.RESULT_SUCCESS and code == 200 and check(part):
		if FileAccess.file_exists(dest):
			DirAccess.remove_absolute(dest)
		DirAccess.rename_absolute(part, dest)
		dl.merge({"state": "ok", "msg": "", "got": int(pin()["groesse"])}, true)
	else:
		if FileAccess.file_exists(part):
			DirAccess.remove_absolute(part)
		var why := str(result) + "/" + str(code)
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			why = "sha256"
		elif result == HTTPRequest.RESULT_BODY_SIZE_LIMIT_EXCEEDED:
			why = "sha256"
		dl.merge({"state": "err", "msg": why}, true)
	_dl_ui()


func poll() -> void:
	if kopf != null and on:
		kopf.poll(w.get_process_delta_time())
	if dl["state"] == "load" and _http != null and is_instance_valid(_http):
		dl["got"] = _http.get_downloaded_bytes()
		_dl_ui()


func _dl_ui() -> void:
	if not _ui.has("dl_state") or not is_instance_valid(_ui["dl_state"]):
		return
	var s := ""
	match str(dl["state"]):
		"load":
			s = T.t("Lädt … %s von %s MB") % [mb(dl["got"]), mb(pin().get("groesse", 0))]
		"ok":
			s = "✓ " + T.t("Gespeichert und geprüft (SHA-256): %s") % str(dl["path"])
		"err":
			s = T.t("Prüfsumme oder Grösse falsch – Datei verworfen.") if str(dl["msg"]) == "sha256" else T.t("Download fehlgeschlagen: %s") % str(dl["msg"])
		_:
			s = T.t("Nur genau diese Datei wird angenommen (Grösse und SHA-256 geprüft).")
	(_ui["dl_state"] as Label).text = s
	(_ui["dl_btn"] as Button).disabled = dl["state"] == "load"
	(_ui["dl_open"] as Button).visible = dl["state"] == "ok"


func info() -> Dictionary:
	var vis := []
	for id in P:
		if (P[id]["mi"] as MeshInstance3D).visible and root != null and root.visible:
			vis.append(id)
	var blue := []
	for id in P:
		var mt: StandardMaterial3D = P[id]["mat"]
		if id in vis and mt.emission_enabled and mt.emission_energy_multiplier > 0.5:
			blue.append(id)
	return {"on": on, "ok": ok(), "linie": linie, "loaded": P.size(), "kopf": kopf.info() if kopf != null else {}, "visible": vis, "tg": tg.duplicate(), "zeigen": zeigen.duplicate(),
			"kabel": {"da": kabel != null, "sichtbar": kabel != null and kabel.sichtbar(), "variante": kabel.variante if kabel != null else "",
				"zu_kurz": kabel != null and kabel.zu_kurz}, "sel": sel, "step": step, "steps": steps().size(), "solo": solo,
			"msel": msel.duplicate(), "nur": nur_sel, "blue": blue, "framed": bool(_ui.get("framed", false)), "gruppen": gruppen(),
			"dist": w.dist if w != null else 0.0,
			"teile": (D.get("teile", []) as Array).size(), "download": dl.duplicate(), "pin": pin().duplicate(),
			"warn": on and _ui.has("warn") and is_instance_valid(_ui["warn"]) and (_ui["warn"] as Control).visible}


func step_of(id: String) -> int:
	for s in steps():
		if id != "" and id in (s as Dictionary).get("teile", []):
			return int(s["nr"])
	return 0
