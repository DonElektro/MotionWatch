extends RefCounted
## «Bauen» → Unterlagen (real-werkstatt-unterlagen, Besitzer 13.12.2026; gleich wie MoveEye /build, Teil 639we):
## Verkabeln oben zwei Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, ziehen = verschieben, Rad / zwei Finger
## = zoomen, Doppelklick = 2,5× bzw. zurück, Knöpfe − / + / Einpassen, ✕ schliesst), darunter der Kasten «Offen» mit den offenen
## Punkten der Verkabelung; Software «📘 Einrichtung Raspberry Pi», Wartung «💾 SSD statt Speicherkarte» (Dokument lesbar, ✕).
## Entscheide des Besitzers: «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator» (gleiches Aussehen).
## Daten: res://inhalte/gehaeuse/unterlagen.json + unterlagen_pinout.jpg / unterlagen_strom.jpg (importer «keep», roh gelesen),
## erzeugt von werkzeuge/werkstatt_unterlagen.py aus hardware/gehaeuse/Dokumente/Verkabelung, docs/ und bau.json – dieselben
## Daten wie MoveEye 639ve. Titel und offene Punkte in 5 Sprachen aus der Datei; die Dokumente gibt es nur auf Deutsch (Hinweis).
## Drucken: «🔧 Nachrüsten (provisorisch)» (Besitzer 13.12.2026 «Ich will dieses Teil auch in der Werkstatt verfügbar haben», Gehäuse
## 6.3.5): Taster-Führung und Stopfen für den Taster PSW des X1206 – Hinweis, Vorschau / Skizze (gleiche Ansicht), je Teil Masse,
## Material, Druck und «STL speichern» (nach user://MoveEye_Druck/, Ordner wird geöffnet), «Dazu braucht es», «Einbau». Texte aus
## werkstatt_daten.gd BAU «nachruesten» (bau.json, T.t übersetzt), Dateien aus unterlagen.json «dateien» (nachruesten_*.stl).
## Ansicht: ein Fenster über «Bauen» (Symbol + Titel oben links, ✕ oben rechts) wie die Unterseiten-Hülle von MoveEye; Esc schliesst
## zuerst die Ansicht (werkstatt.gd). Tests: werkzeuge/werkstatt_unterlagen_test.gd.

const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const WK = preload("res://scripts/werkstatt_klappen.gd")   # real-werkstatt-klappen: einklappbare Bereiche
const T = preload("res://scripts/i18n.gd")
const PFAD := "res://inhalte/gehaeuse/unterlagen.json"
const ORDNER := "res://inhalte/gehaeuse/"

var w                               # werkstatt.gd
var D := {}                         # unterlagen.json
var cur := ""                       # the open picture / document ("" = none)
var view: PanelContainer = null
var _ui := {}
var _tex := {}                      # id -> ImageTexture (loaded once)
var Z := {"s": 1.0, "x": 0.0, "y": 0.0, "min": 1.0}
var _drag := false
var _last := Vector2.ZERO
var last_saved := ""                # tests: the STL saved last (absolute path)
const DATA = preload("res://scripts/werkstatt_daten.gd")
const FH = preload("res://scripts/fehler_hilfe.gd")


func _init(werkstatt) -> void:
	w = werkstatt
	if FileAccess.file_exists(PFAD):
		var d = JSON.parse_string(FileAccess.get_file_as_string(PFAD))
		if d is Dictionary:
			D = d


func ok() -> bool:
	return not D.is_empty()


func tx(v) -> String:
	"""a text of the file in the current language (rm -> de, fr / it -> en -> de, like MoveEye gx)"""
	if v is Dictionary:
		var l := T.lang()
		for k in [l, "de" if l == "rm" else "en", "de"]:
			if str(v.get(k, "")) != "":
				return str(v[k])
		return ""
	return str(v)


func meta(id: String) -> Dictionary:
	var b: Dictionary = D.get("bilder", {})
	var d: Dictionary = D.get("doks", {})
	return b.get(id, d.get(id, {}))


func ids(tab: String) -> Array:
	var out := []
	for grp in ["bilder", "doks"]:
		var g: Dictionary = D.get(grp, {})
		var ks := g.keys()
		if grp == "bilder":
			ks = ["pinout", "strom"] if g.has("pinout") and g.has("strom") else ks     # the order of MoveEye: pin assignment first
		for k in ks:
			if str((g[k] as Dictionary).get("reiter", "")) == tab:
				out.append(str(k))
	return out


func buttons(pv: VBoxContainer, tab: String) -> void:
	"""the buttons on top of a tab (Verkabeln: and the box «Offen» below them)"""
	if not ok():
		return
	var l := ids(tab)
	if not l.is_empty():
		var r := HFlowContainer.new()
		r.add_theme_constant_override("h_separation", 8)
		r.add_theme_constant_override("v_separation", 8)
		pv.add_child(r)
		for id in l:
			var m := meta(id)
			var b := Button.new()
			b.text = str(m.get("ic", "")) + " " + tx(m.get("titel", {}))
			b.custom_minimum_size = Vector2(0, 40)
			UI.primary(b)
			var i: String = id
			b.pressed.connect(func(): open(i))
			r.add_child(b)
			_ui["btn_" + id] = b
	if tab == "verkabeln" and not (D.get("offen", []) as Array).is_empty():
		var pc := PanelContainer.new()
		var sb := UI.box(Color(Color("#b8860b"), 0.12), Color("#b8860b"), 8, 10, 0)
		sb.border_width_left = 4
		pc.add_theme_stylebox_override("panel", sb)
		pv.add_child(pc)
		_ui["offen"] = pc
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 3)
		pc.add_child(v)
		var h: Label = w._lbl(v, "⚠ " + T.t("Offen"), UI.TXT, true)
		_ui["offen_titel"] = h
		w._lbl(v, T.t("Noch nicht geklärt – vor dem Löten prüfen:"), UI.MUT)
		var n := 0
		for o in D["offen"]:
			w._lbl(v, "•  " + tx(o.get("text", {})))
			var s: Label = w._lbl(v, "    " + tx(o.get("pins", {})), UI.MUT)
			s.add_theme_font_size_override("font_size", 12)
			n += 1
		_ui["offen_n"] = n


func nachruesten(pv: VBoxContainer) -> void:
	"""«🔧 Spezialteile (provisorisch)» and «🧩 Platte zusammenstellen» at the end of Drucken (the same as MoveEye #wu-nr / #wp-box)"""
	var N: Dictionary = DATA.BAU.get("nachruesten", {})
	if N.is_empty():
		return
	var pc := PanelContainer.new()
	var sb := UI.box(UI.FIELD, Color("#b8860b"), 10, 10, 0)
	sb.border_width_left = 4
	pc.add_theme_stylebox_override("panel", sb)
	pv.add_child(pc)
	_ui["nr"] = pc
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	pc.add_child(v)
	var ht: Label = w._lbl(v, T.t(str(N.get("titel", ""))), UI.TXT, true)
	_ui["nr_titel"] = ht
	w._lbl(v, "⚠ " + T.t(str(N.get("hinweis", ""))), Color("#d9a520"))
	var dat: Dictionary = D.get("dateien", {})
	var PL: Dictionary = N.get("platte", {})
	if not PL.is_empty() and dat.has(str(PL.get("datei", ""))):  # the plate «Zusatzteile» (X2D)
		var c0: VBoxContainer = w._card(v)
		w._lbl(c0, "🖨 " + T.t(str(PL.get("titel", ""))), UI.TXT, true)
		w._lbl(c0, T.t(str(PL.get("text", ""))), UI.MUT)
		var pb := Button.new()
		pb.text = "⬇ " + T.t("3MF speichern")
		pb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		UI.primary(pb)
		var pfn := str(PL["datei"])
		pb.pressed.connect(func(): save_stl(pfn, true))
		c0.add_child(pb)
		_ui["nr_platte"] = pb
	var n_btn := 0
	var gi := 0
	for g in N.get("gruppen", []):
		# real-werkstatt-klappen (Besitzer 14.12.2026 22:00, like MoveEye #wu-nr): each group folded on its own, the title with the number
		var gv := WK.fold(v, "wu-nr-" + str(g.get("id", gi)), T.t(str(g.get("titel", ""))) + " (%d)" % (g.get("teile", []) as Array).size(), false)
		_ui["nr_fold_" + str(g.get("id", gi))] = gv
		gi += 1
		w._lbl(gv, T.t(str(g.get("text", ""))), UI.MUT)
		var br := HFlowContainer.new()
		br.add_theme_constant_override("h_separation", 8)
		gv.add_child(br)
		for b in g.get("bilder", []):
			var bid := str(b.get("id", ""))
			if not (D.get("bilder", {}) as Dictionary).has(bid):
				continue
			var bb := Button.new()
			bb.text = str(b.get("ic", "")) + " " + T.t(str(b.get("titel", "")))
			bb.pressed.connect(func(): open(bid))
			br.add_child(bb)
			_ui["btn_" + bid] = bb
		for p in g.get("teile", []):
			var c: VBoxContainer = w._card(gv)
			w._lbl(c, "%s  × %d" % [T.t(str(p.get("name", ""))), int(p.get("stueck", 1))], UI.TXT, true)
			w._lbl(c, T.t(str(p.get("masse", ""))), UI.MUT)
			w._lbl(c, T.t("Material") + ": " + T.t(str(p.get("material", ""))) + "  ·  " + T.t(str(p.get("druck", ""))), UI.MUT)
			if str(N.get("entfaellt", "")) != "":
				w._lbl(c, "⏳ " + T.t(str(N["entfaellt"])), Color("#d9a520"))
			var fn := str(p.get("datei", ""))
			var v6 := str(p.get("quelle", "repo")) == "v6"
			if dat.has(fn) or v6:
				var sv := Button.new()
				sv.text = "⬇ " + T.t("STL speichern")
				sv.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
				UI.primary(sv)
				sv.pressed.connect(func(): save_stl(fn, true))
				c.add_child(sv)
				_ui["stl_" + fn] = sv
				n_btn += 1
		if not (g.get("material", []) as Array).is_empty():
			w._lbl(gv, T.t("Dazu braucht es"), UI.TXT, true)
			for m in g["material"]:
				w._lbl(gv, "•  " + T.t(str(m)))
		if not (g.get("schritte", []) as Array).is_empty():
			w._lbl(gv, T.t("Einbau"), UI.TXT, true)
			var i := 0
			for s in g["schritte"]:
				i += 1
				w._lbl(gv, "%d.  %s" % [i, T.t(str(s))])
	_ui["nr_stl"] = n_btn
	platte(pv)


# ---- «🧩 Platte zusammenstellen» (MoveEye 639wf): the same list; the simulator does not spread itself – «An DruckStudio senden»
# (DruckStudio on this computer spreads the parts on the X2D bed) or «3MF über MoveEye» (opens /build/platte of the connected MoveEye)
var wahl := {}                      # id -> [checkbox, spinbox]
var ds_ok := false                  # DruckStudio answered /api/info
var last_ds := {}                   # tests: what went to DruckStudio
var last_mw := ""                   # tests: the MoveEye address opened


func teile() -> Array:
	"""[{id, nr, name (German, T.t), datei, quelle (v6 | v7 | sp), stueck, zusatz}] – the same order and ids as MoveEye wp_teile();
	real-v7-beta1 (Fragebogen 21:44 «Platte: Ja, wenn v7 gewählt»): the parts of the chosen line (v6 or v7 beta)"""
	var out := []
	var v6d: Dictionary = w.v6.D if w.v6 != null else {}
	var ln := str(w.v6.linie) if w.v6 != null else "v6"
	for t in v6d.get("teile", []):
		var nr := str(t["nr"])
		out.append({"id": ln + ":" + nr, "nr": nr, "name": tx(t.get("name", {})), "datei": str(t["datei"]), "quelle": ln,
				"stueck": int(t.get("stueck_platte", t.get("stueck", 1))) if ln == "v7" else int(t.get("stueck", 1)),
				"zusatz": ln == "v6" and nr in ["38", "39", "40", "41"]})
	for g in DATA.BAU.get("nachruesten", {}).get("gruppen", []):
		for t in g.get("teile", []):
			if str(t.get("quelle", "repo")) == "repo":
				out.append({"id": "sp:" + str(t["id"]), "nr": "", "name": T.t(str(t.get("name", ""))), "datei": str(t["datei"]), "quelle": "sp",
						"stueck": int(t.get("stueck", 1)), "zusatz": true})
	return out


func platte(pv: VBoxContainer) -> void:
	var c: VBoxContainer = w._card(pv)
	_ui["wp_card"] = c
	# real-werkstatt-klappen (Besitzer 14.12.2026 22:00, like MoveEye #wp-box): the whole section folded, the title with the number of parts
	var v := WK.fold(c, "wp-box", "🧩 " + T.t("Platte zusammenstellen") + " (%d)" % teile().size(), false)
	_ui["wp"] = v
	w._lbl(v, T.t("Teile anhaken und die Menge wählen – DruckStudio (oder MoveEye) verteilt sie auf das Bett des Bambu X2D (235,5 × 256 mm, 5 mm Rand). Passt nicht alles auf eine Platte, gibt es mehrere."), UI.MUT)
	var sr := HFlowContainer.new()
	sr.add_theme_constant_override("h_separation", 8)
	v.add_child(sr)
	for d in [["Alle Zusatzteile", "zusatz"], ["Alle Gehäuseteile", "geh"], ["Keine", ""]]:
		var b := Button.new()
		b.text = T.t(str(d[0]))
		var k: String = d[1]
		b.pressed.connect(func(): pick(k))
		sr.add_child(b)
	wahl = {}
	var T6 := teile()
	var ln := str(w.v6.linie) if w.v6 != null else "v6"
	for q in [ln, "sp"]:
		var gt := T.t("Gehäuse v7 Beta") if q == "v7" else T.t("Gehäuse v6")
		w._lbl(v, gt if q != "sp" else T.t(str(DATA.BAU.get("nachruesten", {}).get("titel", ""))), UI.TXT, true)
		for p in T6:
			if str(p["quelle"]) != q:
				continue
			var r := HBoxContainer.new()
			v.add_child(r)
			var ck := CheckBox.new()
			ck.text = (str(p["nr"]) + " · " if str(p["nr"]) != "" else "") + str(p["name"])
			ck.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ck.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			r.add_child(ck)
			var sp := SpinBox.new()
			sp.min_value = 1
			sp.max_value = 50
			sp.value = int(p["stueck"])
			sp.suffix = T.t("Stk.")
			r.add_child(sp)
			wahl[str(p["id"])] = [ck, sp]
	var gr := HFlowContainer.new()
	gr.add_theme_constant_override("h_separation", 8)
	v.add_child(gr)
	var dsb := Button.new()
	dsb.text = "📤 " + T.t("An DruckStudio senden")
	UI.primary(dsb)
	dsb.disabled = not ds_ok
	dsb.tooltip_text = T.t("DruckStudio auf diesem Rechner starten")
	dsb.pressed.connect(func(): an_druckstudio())
	gr.add_child(dsb)
	_ui["wp_ds"] = dsb
	var mwb := Button.new()
	mwb.text = "🖨 " + T.t("3MF über MoveEye")
	mwb.pressed.connect(func(): ueber_moveeye())
	gr.add_child(mwb)
	_ui["wp_mw"] = mwb
	var ml := UI.small("")
	ml.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(ml)
	_ui["wp_msg"] = ml
	# 3.101.0 (wie MoveEye 4.90.0, Besitzer 14.12.2026): «💾 DruckStudio herunterladen» – immer sichtbar, auch ohne DruckStudio
	var dlb := Button.new()
	dlb.text = "💾 " + T.t("DruckStudio herunterladen")
	dlb.tooltip_text = DS_SEITE
	dlb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	dlb.pressed.connect(func(): ds_herunterladen())
	v.add_child(dlb)
	_ui["wp_dl"] = dlb
	w._lbl(v, T.t(DS_HINT), UI.MUT)
	ds_pruefen()


# ---- «💾 DruckStudio herunterladen» (Sim 3.101.0 = MoveEye 4.90.0, Teil 639wf): die neueste DruckStudio.exe auf GitHub. Die
# DruckStudio-Releases sind nie «latest» (druckstudio.yml): gefragt wird die Liste der Releases (ohne Schlüssel), das neueste
# «druckstudio-*» mit einer .exe gewinnt; die Adresse muss auf https://github.com/ zeigen. Antwortet GitHub nicht (5 s), öffnet
# sich die Release-Seite gefiltert «druckstudio». Der Simulator speichert das Programm nicht – der Browser lädt es.
const DS_SEITE := "https://github.com/DonElektro/MotionWatch/releases?q=druckstudio&expanded=true"
const DS_API := "https://api.github.com/repos/DonElektro/MotionWatch/releases?per_page=100"
const DS_HINT := "Nur Windows, braucht Internet. Windows warnt beim ersten Start («Unbekannter Herausgeber», SmartScreen): «Weitere Informationen» → «Trotzdem ausführen». Der Simulator speichert das Programm nicht – der Link führt immer zur neuesten Version auf GitHub."
var last_dl := ""                   # tests: the address opened last by «DruckStudio herunterladen»
var dl_tag := ""                    # the release found («druckstudio-…»)


static func ds_neueste(liste) -> Dictionary:
	"""{url, tag} of the newest release «druckstudio-*» (not a draft) with a .exe – the same rule as MoveEye 639wf; {} = none"""
	if not liste is Array:
		return {}
	for r in liste:
		if not r is Dictionary or not str(r.get("tag_name", "")).begins_with("druckstudio-") or bool(r.get("draft", false)):
			continue
		for a in r.get("assets", []):
			if a is Dictionary and str(a.get("name", "")).to_lower().ends_with(".exe"):
				var u := str(a.get("browser_download_url", ""))
				if u.begins_with("https://github.com/"):
					return {"url": u, "tag": str(r["tag_name"])}
				break
	return {}


func ds_herunterladen() -> void:
	"""ask GitHub for the newest DruckStudio.exe and open it in the browser (else the release page)"""
	say(T.t("Suche die neueste Version auf GitHub …"))
	var h := HTTPRequest.new()
	h.timeout = 5.0
	w.add_child(h)
	h.request_completed.connect(func(res, code, _hd, body):
		h.queue_free()
		var j = JSON.parse_string(body.get_string_from_utf8()) if res == HTTPRequest.RESULT_SUCCESS and code == 200 else null
		var n := ds_neueste(j)
		dl_tag = str(n.get("tag", ""))
		_ds_open(str(n.get("url", DS_SEITE))))
	var api: String = str(w.get_meta("ds_api")) if w.has_meta("ds_api") else DS_API   # tests: a local server
	if h.request(api, ["Accept: application/vnd.github+json", "User-Agent: MoveEye-Sim"]) != OK:
		h.queue_free()
		_ds_open(DS_SEITE)


func _ds_open(url: String) -> void:
	last_dl = url
	say((T.t("Download geöffnet: %s") % dl_tag) if url != DS_SEITE and dl_tag != "" else T.t("Release-Seite von DruckStudio geöffnet."))
	if not w.has_meta("no_shell"):
		OS.shell_open(url)


func say(s: String) -> void:
	if _ui.has("wp_msg") and is_instance_valid(_ui["wp_msg"]):
		(_ui["wp_msg"] as Label).text = s


func pick(k: String) -> void:
	for p in teile():
		if wahl.has(p["id"]):
			(wahl[p["id"]][0] as CheckBox).button_pressed = (k == "zusatz" and bool(p["zusatz"])) or (k == "geh" and str(p["quelle"]) in ["v6", "v7"])


func auswahl() -> Array:
	var out := []
	for id in wahl:
		if (wahl[id][0] as CheckBox).button_pressed:
			out.append([id, int((wahl[id][1] as SpinBox).value)])
	return out


func ds_pruefen() -> void:
	"""GET http://127.0.0.1:5180/api/info (1.5 s) – the button works only when DruckStudio answers"""
	var h := HTTPRequest.new()
	h.timeout = 1.5
	w.add_child(h)
	h.request_completed.connect(func(res, code, _hd, body):
		h.queue_free()
		var j = JSON.parse_string(body.get_string_from_utf8()) if res == HTTPRequest.RESULT_SUCCESS and code == 200 else null
		ds_ok = j is Dictionary and bool(j.get("ok", false))
		if _ui.has("wp_ds") and is_instance_valid(_ui["wp_ds"]):
			(_ui["wp_ds"] as Button).disabled = not ds_ok)
	if h.request(ds_url() + "/api/info") != OK:
		h.queue_free()


func ds_url() -> String:
	return str(w.get_meta("ds_url")) if w.has_meta("ds_url") else "http://127.0.0.1:5180"   # tests: a local server


func datei_bytes(p: Dictionary) -> PackedByteArray:
	"""the STL of a part: special parts from res://inhalte/gehaeuse/, v6 parts from the checked v6 ZIP (download in Drucken)"""
	if str(p["quelle"]) == "sp":
		var e: Dictionary = D.get("dateien", {}).get(str(p["datei"]), {})
		return FileAccess.get_file_as_bytes(ORDNER + str(e.get("datei", ""))) if not e.is_empty() else PackedByteArray()
	if w.v6 == null:
		return PackedByteArray()
	var Dq: Dictionary = w.v6.daten_linie(str(p["quelle"]))   # real-v7-beta1: the ZIP of the part's line (K1–K4 stay from v6)
	var z: String = w.v6.target_dir().path_join(str((Dq.get("download", {}) as Dictionary).get("datei", "")))
	if not FileAccess.file_exists(z):
		return PackedByteArray()
	var zr := ZIPReader.new()
	if zr.open(z) != OK:
		return PackedByteArray()
	var b := zr.read_file(str(Dq.get("zip_ordner", "")) + "/" + str(p["datei"]))
	zr.close()
	return b


func an_druckstudio() -> bool:
	var sel := auswahl()
	if sel.is_empty():
		say(T.t("Nichts ausgewählt."))
		return false
	var P := {}
	for p in teile():
		P[p["id"]] = p
	var tl := []
	for s in sel:
		var p: Dictionary = P[s[0]]
		var b := datei_bytes(p)
		if b.is_empty():
			say(T.t("Die Druckdaten v6 fehlen – zuerst laden (Drucken, v6-ZIP).") if str(p["quelle"]) == "v6" else T.t("Die Druckdaten v7 Beta fehlen – zuerst laden (Drucken, v7-Beta-ZIP).") if str(p["quelle"]) == "v7" else T.t("Datei fehlt."))
			return false
		tl.append({"name": (str(p["nr"]) + " " if str(p["nr"]) != "" else "") + str(p["name"]), "stl": Marshalls.raw_to_base64(b), "menge": int(s[1])})
	last_ds = {"name": "MoveEye " + T.t("Platte zusammenstellen"), "teile": tl, "herkunft": "werkstatt", "oeffnen": true}
	var h := HTTPRequest.new()
	h.timeout = 30.0
	w.add_child(h)
	h.request_completed.connect(func(res, code, _hd, body):
		h.queue_free()
		var j = JSON.parse_string(body.get_string_from_utf8()) if res == HTTPRequest.RESULT_SUCCESS else null
		say(T.t("An DruckStudio übergeben.") if j is Dictionary and bool(j.get("ok", false)) else (str(j.get("fehler", "")) if j is Dictionary else T.t("DruckStudio hat nicht geantwortet."))))
	if h.request(ds_url() + "/api/auftrag", ["Content-Type: application/json", "X-DruckStudio: 1"], HTTPClient.METHOD_POST, JSON.stringify(last_ds)) != OK:
		h.queue_free()
		say(T.t("DruckStudio hat nicht geantwortet."))
		return false
	return true


func ueber_moveeye() -> bool:
	var sel := auswahl()
	if sel.is_empty():
		say(T.t("Nichts ausgewählt."))
		return false
	var q := []
	for s in sel:
		q.append("%s:%d" % [s[0], s[1]])
	var path := "/build/platte?t=" + ",".join(q).uri_encode()
	if FH.mw_base(w.main) == "":
		say(T.t("MoveEye nicht verbunden – die Seite öffnet sich, sobald MoveEye verbunden ist."))
		last_mw = path
		return false
	last_mw = path
	w._open_mw(path)
	return true


func save_stl(name: String, show := false) -> String:
	"""a file of «Spezialteile» (STL, plate 3MF; K1–K4 from the v6 ZIP) into user://MoveEye_Druck/ (the folder opens with show)"""
	var e: Dictionary = D.get("dateien", {}).get(name, {})
	var b := PackedByteArray()
	if not e.is_empty():
		b = FileAccess.get_file_as_bytes(ORDNER + str(e.get("datei", "")))
		if b.size() != int(e.get("groesse", -1)):
			return ""
	else:
		b = datei_bytes({"quelle": "v6", "datei": name})
		if b.is_empty():
			say(T.t("Die Druckdaten v6 fehlen – zuerst laden (Drucken, v6-ZIP)."))
			return ""
	DirAccess.make_dir_recursive_absolute("user://MoveEye_Druck")
	var p := "user://MoveEye_Druck/" + (name.get_file() if name.get_file().begins_with("MoveEye_") else "MoveEye_Spezialteile_" + name.get_file())
	var f := FileAccess.open(p, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_buffer(b)
	f = null
	last_saved = ProjectSettings.globalize_path(p)
	if show:
		if w.mehr != null and w.mehr.has_method("toast"):
			w.mehr.toast(T.t("Gespeichert: %s") % last_saved)
		OS.shell_open(ProjectSettings.globalize_path("user://MoveEye_Druck"))
	return last_saved

func texture(id: String) -> ImageTexture:
	if _tex.has(id):
		return _tex[id]
	var b: Dictionary = D.get("bilder", {}).get(id, {})
	if b.is_empty():
		return null
	var bytes := FileAccess.get_file_as_bytes(ORDNER + str(b.get("datei", "")))
	var img := Image.new()
	if bytes.is_empty() or img.load_jpg_from_buffer(bytes) != OK:
		return null
	var t := ImageTexture.create_from_image(img)
	_tex[id] = t
	return t


func is_open() -> bool:
	return view != null and is_instance_valid(view)


func open(id: String) -> bool:
	var m := meta(id)
	if m.is_empty() or w.layer == null:
		return false
	close()
	var bild := (D.get("bilder", {}) as Dictionary).has(id)
	var tex: ImageTexture = texture(id) if bild else null
	if bild and tex == null:
		return false
	cur = id
	view = PanelContainer.new()
	view.theme = w.win.theme if w.is_open() else UI.theme()
	view.add_theme_stylebox_override("panel", UI.box(Color(UI.PANEL, 1.0), UI.LINE, 16, 12, 1))
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	for s in ["left", "top", "right", "bottom"]:
		view.set("offset_" + s, 16.0 if s in ["left", "top"] else -16.0)
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	w.layer.add_child(view)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 8)
	view.add_child(root)
	var hd := HBoxContainer.new()                     # the title row: symbol + title top left, ✕ top right
	hd.add_theme_constant_override("separation", 10)
	root.add_child(hd)
	var ic := Label.new()
	ic.text = str(m.get("ic", ""))
	ic.add_theme_font_size_override("font_size", 21)
	hd.add_child(ic)
	var tl := Label.new()
	tl.text = tx(m.get("titel", {}))
	tl.add_theme_font_override("font", UI.heading_font())
	tl.add_theme_font_size_override("font_size", 17)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hd.add_child(tl)
	KF.titel(tl)
	_ui["titel"] = tl
	var x := Button.new()
	x.text = "✕"
	x.custom_minimum_size = Vector2(44, 44)
	x.tooltip_text = T.t("Schliessen (Esc)")
	x.pressed.connect(close)
	hd.add_child(x)
	_ui["x"] = x
	root.add_child(HSeparator.new())
	if bild:
		var zb := Control.new()
		zb.clip_contents = true
		zb.size_flags_vertical = Control.SIZE_EXPAND_FILL
		zb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		zb.mouse_filter = Control.MOUSE_FILTER_STOP
		zb.mouse_default_cursor_shape = Control.CURSOR_DRAG
		root.add_child(zb)
		var bg := ColorRect.new()                        # the pictures have a white background (like MoveEye)
		bg.color = Color.WHITE
		bg.set_anchors_preset(Control.PRESET_FULL_RECT)
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		zb.add_child(bg)
		var tr := TextureRect.new()
		tr.texture = tex
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_SCALE
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		zb.add_child(tr)
		_ui["zoom"] = zb
		_ui["tex"] = tr
		zb.gui_input.connect(_zoom_input)
		zb.resized.connect(func(): _paint())
		var cr := HBoxContainer.new()
		cr.add_theme_constant_override("separation", 8)
		root.add_child(cr)
		for d in [["−", T.t("Verkleinern"), 1.0 / 1.4], ["+", T.t("Vergrössern"), 1.4]]:
			var b := Button.new()
			b.text = str(d[0])
			b.tooltip_text = str(d[1])
			b.custom_minimum_size = Vector2(44, 40)
			var f: float = d[2]
			b.pressed.connect(func(): zoom(f))
			cr.add_child(b)
		var fb := Button.new()
		fb.text = T.t("Einpassen")
		fb.pressed.connect(fit)
		cr.add_child(fb)
		var hl := UI.small(T.t("Ziehen = verschieben · zwei Finger / Rad = zoomen · Doppeltipp = Zoom"))
		hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cr.add_child(hl)
		start.call_deferred()
	else:
		var bbs = m.get("bb", {})
		var bbl: Dictionary = bbs if bbs is Dictionary else {"de": str(bbs)}
		if T.lang() != "de" and not bbl.has(T.lang()):
			var nl := UI.small(T.t("Dieses Dokument gibt es nur auf Deutsch."))
			root.add_child(nl)
			_ui["note"] = nl
		var rt := RichTextLabel.new()
		rt.bbcode_enabled = true
		rt.text = str(bbl.get(T.lang(), bbl.get("de", "")))
		rt.scroll_active = true
		rt.selection_enabled = true
		rt.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		root.add_child(rt)
		_ui["doc"] = rt
	return true


func close() -> void:
	if is_open():
		view.queue_free()
	view = null
	cur = ""
	for k in ["titel", "x", "zoom", "tex", "doc", "note"]:
		_ui.erase(k)


# ---- zoom / move (the same rules as MoveEye 639we: from the top as wide as the window, min = the whole picture, max 8×) --------
func _ratio() -> float:
	var b: Dictionary = D.get("bilder", {}).get(cur, {})
	return float(b.get("h", 1)) / max(1.0, float(b.get("w", 1)))


func _cs() -> Vector2:
	return (_ui["zoom"] as Control).size if _ui.has("zoom") else Vector2(1, 1)


func _min_s() -> float:
	var c := _cs()
	return minf(1.0, c.y / max(1.0, c.x * _ratio()))


func _paint() -> void:
	if not _ui.has("tex"):
		return
	var c := _cs()
	var iw: float = c.x * Z["s"]
	var ih: float = iw * _ratio()
	Z["x"] = (c.x - iw) / 2.0 if iw <= c.x else clampf(Z["x"], c.x - iw, 0.0)
	Z["y"] = (c.y - ih) / 2.0 if ih <= c.y else clampf(Z["y"], c.y - ih, 0.0)
	var tr: TextureRect = _ui["tex"]
	tr.position = Vector2(Z["x"], Z["y"])
	tr.size = Vector2(iw, ih)


func zoom_at(f: float, p: Vector2) -> void:
	Z["min"] = _min_s()
	var s2 := clampf(Z["s"] * f, Z["min"], 8.0)
	var k: float = s2 / Z["s"]
	Z["x"] = p.x - (p.x - Z["x"]) * k
	Z["y"] = p.y - (p.y - Z["y"]) * k
	Z["s"] = s2
	_paint()


func zoom(f: float) -> void:
	zoom_at(f, _cs() / 2.0)


func start() -> void:
	Z["min"] = _min_s()
	Z["s"] = 1.0
	Z["x"] = 0.0
	Z["y"] = 0.0
	_paint()


func fit() -> void:
	Z["min"] = _min_s()
	Z["s"] = Z["min"]
	Z["x"] = 0.0
	Z["y"] = 0.0
	_paint()


func move(d: Vector2) -> void:
	Z["x"] += d.x
	Z["y"] += d.y
	_paint()


func _zoom_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		var mb := ev as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			zoom_at(1.15, mb.position)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			zoom_at(1.0 / 1.15, mb.position)
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.double_click:
				if Z["s"] > 1.6:
					start()
				else:
					zoom_at(2.5 / Z["s"], mb.position)
			_drag = mb.pressed
			_last = mb.position
	elif ev is InputEventMouseMotion and _drag:
		var mm := ev as InputEventMouseMotion
		move(mm.position - _last)
		_last = mm.position
	elif ev is InputEventMagnifyGesture:
		var mg := ev as InputEventMagnifyGesture
		zoom_at(mg.factor, mg.position)
	elif ev is InputEventPanGesture:
		move(-(ev as InputEventPanGesture).delta * 8.0)


func info() -> Dictionary:
	var tr: TextureRect = _ui.get("tex")
	return {"ok": ok(), "open": is_open(), "cur": cur, "s": Z["s"], "x": Z["x"], "y": Z["y"], "min": Z["min"],
			"title": str((_ui["titel"] as Label).text) if _ui.has("titel") and is_instance_valid(_ui["titel"]) else "",
			"tex": [tr.texture.get_width(), tr.texture.get_height()] if tr != null and is_instance_valid(tr) and tr.texture != null else [],
			"doc": str((_ui["doc"] as RichTextLabel).get_parsed_text()).length() if _ui.has("doc") and is_instance_valid(_ui["doc"]) else 0,
			"note": _ui.has("note") and is_instance_valid(_ui["note"]),
			"buttons": _ui.keys().filter(func(k): return str(k).begins_with("btn_") and is_instance_valid(_ui[k])).map(func(k): return str(k).substr(4)),
			"offen": int(_ui.get("offen_n", 0)) if _ui.has("offen") and is_instance_valid(_ui["offen"]) else 0,
			"nr": _ui.has("nr") and is_instance_valid(_ui["nr"]), "nr_stl": int(_ui.get("nr_stl", 0)),
			"dl": last_dl, "dl_btn": _ui.has("wp_dl") and is_instance_valid(_ui["wp_dl"]), "nr_titel": str((_ui["nr_titel"] as Label).text) if _ui.has("nr_titel") and is_instance_valid(_ui["nr_titel"]) else "", "saved": last_saved}
