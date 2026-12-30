extends SceneTree
## Kapitel 8: prüft die Daten der Geschichte (kit_k8_daten.gd) ohne Welt und ohne Bild, wenige Sekunden:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k8_daten_test.gd"
## Aktionen des Bauplans, Ziele, Anker, Checkpoints, Abzeichen, Funde, Filmzeiten, Tageszeiten, Texte in en / fr / it / rm.
## Ende: «Kit-K8-Daten-Test OK» oder «SCRIPT ERROR: Kit-K8-Daten-Test: …» (Exit-Code 0 / 1).

const SOLL := ["zeichen_rast", "mauer_zeichen", "stamm", "rutsche", "maggie_hinauf", "maggie_beruhigen", "ritz_1", "ritz_2", "ritz_3", "ritz_tor",
		"griffe", "bruecke", "hoehle_zeichen", "wandkarte"]
const SZ := ["s01_rast", "s02_mauern", "s03_stamm", "s04_gabelung", "s05_rutsche", "s06_maggie", "s07_ritz", "s08_griffe", "s09_bruecke", "s10_hoehle"]
const NIE := ["Roboter", "Labor", "Tür", "geheim"]      # nothing here may hint at the secret cave

var errs := []
var texte := {}
var n_texte := 0


func ok(was: String, gut: bool) -> void:
	if not gut:
		errs.append(was)
		print("  FEHLER ", was)


func text(s: String) -> void:
	n_texte += 1
	for w in NIE:
		ok("Wort «%s» in: %s" % [w, s], not s.contains(w))
	ok("ß in: " + s, not s.contains("ß"))
	var z = texte.get(s, null)
	ok("nicht in texte.json: " + s, z is Dictionary)
	if not z is Dictionary:
		return
	for l in ["en", "fr", "it", "rm"]:
		ok("%s fehlt: %s" % [l, s], str(z.get(l, "")) != "")
		ok("%s Platzhalter: %s" % [l, s], str(z.get(l, "")).count("{bezug}") == s.count("{bezug}"))


func _initialize() -> void:
	var D = load("res://scripts/kit_k8_daten.gd")
	var O = load("res://scripts/kit_k8_orte.gd")
	var K: Dictionary = D.get_script_constant_map() if D != null else {}
	texte = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	ok("kit_k8_daten.gd lädt", K.has("SZENEN"))
	if K.has("SZENEN"):
		_pruefen(K, O)
	for e in errs:
		printerr("SCRIPT ERROR: Kit-K8-Daten-Test: " + e)
	print("Kit-K8-Daten-Test OK (%d Texte)" % n_texte if errs.is_empty() else "Kit-K8-Daten-Test: %d Fehler" % errs.size())
	quit(0 if errs.is_empty() else 1)


func _pruefen(K: Dictionary, O) -> void:
	for f in ["KAPITEL", "TITEL", "ENDE", "ACHSE", "LAGER", "START", "DATUM", "BODEN", "ROLLEN", "ROLLE_NAME", "DINGE", "AKTIONEN", "WEG", "WEGE", "CHECKPOINTS",
			"SPRECHER", "ABZEICHEN", "FUNDE_ALLE", "FUNDE", "FOTOS", "ZURUFE", "ZEITEN", "LIA"]:
		ok("Konstante %s" % f, K.has(f))
	ok("Boden-Skript " + str(K["BODEN"]), ResourceLoader.exists(str(K["BODEN"])))
	text(K["TITEL"])
	text(K["ENDE"])
	var akt := {}
	for a in K["AKTIONEN"]:
		akt[a["id"]] = a
		if a.has("prompt"):
			text(a["prompt"])
		if a.has("bedingung"):
			ok("bedingung " + str(a["bedingung"]), str(a["bedingung"]).trim_prefix("nach:") in SOLL)
	for id in SOLL:
		ok("Aktion " + id, akt.has(id) and str(akt[id]["art"]) == id)
	ok("keine fremde Aktion", akt.size() == SOLL.size())
	for id in K["ABZEICHEN"]:
		text(K["ABZEICHEN"][id][0])
		text(K["ABZEICHEN"][id][1])
	ok("sieben Funde", K["FUNDE_ALLE"].size() == 7 and K["FUNDE"].size() == 7 and K["FOTOS"].size() == 7)
	for f in K["FOTOS"]:
		ok("Foto %s beim Anker" % f[0], O.ANKER.has(f[0]) and O.ort(f[0]).distance_to(Vector2(f[1], f[2])) < 1.5)
		ok("Fund " + f[0], f[0] in K["FUNDE_ALLE"] and K["FUNDE"].has(f[0]) and K["FUNDE"][f[0]][0] == f[4])
		text(f[4])
		text(f[5])
		text(K["FUNDE"][f[0]][1])
	for z in K["ZURUFE"]:
		text(K["ZURUFE"][z][0])
		ok("Zuruf %s kurz" % z, str(K["ZURUFE"][z][0]).length() < 70 and K["SPRECHER"].has(K["ZURUFE"][z][1]))
	var h0 := 0.0
	var da := {"akt": {}, "cp": {}, "abz": {}}
	ok("zehn Szenen", K["SZENEN"].size() == SZ.size())
	for i in range(K["SZENEN"].size()):
		var S: Dictionary = K["SZENEN"][i]
		ok("Szene %d heisst %s" % [i + 1, SZ[i]], S["id"] == SZ[i])
		text(S["titel"])
		ok("Start " + S["id"], S["start"] in O.ANKER.values())
		ok("Zeit " + S["id"], float(K["ZEITEN"].get(S["id"], 0.0)) > h0)
		h0 = float(K["ZEITEN"].get(S["id"], 0.0))
		for s in S["schritte"]:
			_schritt(K, O, S["id"], s, akt, da)
	for id in SOLL:
		ok("Aktion %s kommt in den Szenen vor" % id, da["akt"].has(id))
	ok("Checkpoint start (kit_abenteuer.gd)", K["CHECKPOINTS"].has("start"))
	for id in K["CHECKPOINTS"]:
		ok("Checkpoint %s wird gesetzt" % id, da["cp"].has(id))
	for id in K["ABZEICHEN"]:
		ok("Abzeichen %s wird vergeben" % id, da["abz"].has(id))


func _schritt(K: Dictionary, O, sz: String, s: Dictionary, akt: Dictionary, da: Dictionary) -> void:
	if s.has("ziel"):
		text(s["ziel"])
		var b := str(s["bis"])
		if b.begins_with("aktion:"):
			ok(sz + " " + b, akt.has(b.substr(7)))
			da["akt"][b.substr(7)] = true
		else:
			var p := b.substr(4).split(",")
			ok(sz + " Ziel " + b, b.begins_with("ort:") and p.size() == 3 and [float(p[0]), float(p[1])] in O.ANKER.values())
			ok(sz + " hoehe_tol " + b, s.has("hoehe_tol"))
		for n in s.get("naechstes", []):
			ok(sz + " " + n, akt.has(str(n).substr(7)))
			da["akt"][str(n).substr(7)] = true
		for u in s.get("ueber", []):
			if O._gel() != null:                             # the points on the way lie in the valley, on the floor
				ok("%s Punkt %s im Tal" % [sz, u], O._gel().boden(u[0], u[1]) > 600.0 and O._gel().hoehe(u[0], u[1]) - O._gel().boden(u[0], u[1]) < 1.5)
		ok(sz + " Hinweis: " + s["ziel"], s.has("hinweise") and not (s["hinweise"] as Array).is_empty())
		for h in s.get("hinweise", []):
			text(h[1])
	elif s.has("sag"):
		text(s["sag"])
		ok(sz + " wer", K["SPRECHER"].has(s["wer"]))
	elif s.has("checkpoint"):
		ok("%s Checkpoint %s" % [sz, s["checkpoint"]], K["CHECKPOINTS"].has(s["checkpoint"]))
		da["cp"][s["checkpoint"]] = true
	elif s.has("abzeichen"):
		ok("%s Abzeichen %s" % [sz, s["abzeichen"]], K["ABZEICHEN"].has(s["abzeichen"]))
		da["abz"][s["abzeichen"]] = true
	elif s.has("film"):
		var t := 0.0
		for e in s["film"]:
			ok("%s Film: Zeit läuft zurück bei %.1f" % [sz, float(e["t"])], float(e["t"]) >= t)
			t = float(e["t"])
			if e["k"] == "sag":
				text(e["text"])
				ok(sz + " wer " + e["wer"], K["SPRECHER"].has(e["wer"]))
			elif e["k"] == "lia8":
				ok(sz + " Lia bei " + e["ort"], O.ANKER.has(e["ort"]))
			elif e["k"] == "ende":
				ok("Ende-Text", e["text"] == K["ENDE"])
	else:
		ok(sz + " unbekannter Schritt %s" % s, s.has("musik"))
