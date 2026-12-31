extends SceneTree
## CI: --fixed-fps 60
## Test «Wanderwagen Schritt 2 im Labor» (freigegeben, Nr. robi-4; roboter_fahrzeug_wagen_seiten.gd): alles über die Bedienelemente, die
## man sieht, echte Physik, ohne Bild:
##   1. Startseite: Zeile «Fahrart» zuoberst, «Zelt, Licht und Mast» unter Auto-Power; ab Werk alles wie bisher
##   2. Mitfahren mit 70 kg: abgelehnt, Grund und Knopf «Gepäck auf 35 kg»; dann Umbau, Regler Höchsttempo, fahren, Text im Info-Feld
##   3. Zugbügel: Gangarten mit eigenem Tempo · zurück an die Deichsel
##   4. Zelt: Feststellbremse, Gepäck, aufbauen, abbauen, wieder ankuppeln · Licht · Mast mit Kamerabild, schwenken, neigen
##   5. speichern, schliessen, laden: Fahrart, Tempo, Gangart, Licht und Mast wieder da, das Zelt eingepackt
##   6. Modellwechsel hin und zurück mit offenem Zelt und beim Mitfahren, mitten im Umbau: kein Körper und kein Fehler bleibt
##   7. Tasten, Controller und /control «set» · alle anderen Modelle: Tasten, Aktionen und Kamera Zahl für Zahl wie vorher (ANDERE)
##   8. Robi an der Deichsel: Mitfahren abgelehnt · Umkippen gemeldet · alle Texte in 5 Sprachen · Suche
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/roboter_wagen_labor_test.gd" -- --no-update --no-tour
## Ende: «WagenLabor-Test OK» oder «SCRIPT ERROR: WagenLabor-Test: …» (Exit-Code 0 / 1).

const S = preload("res://scripts/roboter_fahrzeug_wagen_seiten.gd")
const WG = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const DATEI := "user://roboter_labor.json"

# Modell -> [Zahl der Aktionen, Prüfsumme von Aktionen und Standard-Belegung, Prüfsumme der Knopf-Symbole aller Seiten], gemessen vor dem Umbau
const ANDERE := { "8": [18, 584789893, 2011662816], "2": [18, 584789893, 1206227574], "k4": [18, 584789893, 3317742703], "kp": [25, 889304735, 4121015106], "robi": [24, 443873875, 2526818532], "q4": [18, 3397766364, 1288842518], "mover": [18, 3397766364, 1288842518] }
var errs := []
var n_ok := 0
var lab


func ok(what: String, cond: bool, detail := "") -> void:
	if cond:
		n_ok += 1
	else:
		errs.append(what + ((" (" + detail + ")") if detail != "" else ""))
	print("  ok " if cond else "  FEHLER ", what, ("  (" + detail + ")") if detail != "" else "")


func _initialize() -> void:
	_run.call_deferred()


func _sek(s: float) -> void:
	for i in int(s * 60.0):
		await process_frame


func w(k: String) -> Control:
	return lab.fz_seiten.w[k]


func seite(id: String) -> void:
	"""wie mit dem Finger: zurück auf die Startseite, dann die Zeile"""
	while lab.menue.zurueck():
		pass
	if lab.menue.seiten[id]["eltern"] != "fahren":
		klick(lab.menue.seiten[lab.menue.seiten[id]["eltern"]]["zeile"])
	klick(lab.menue.seiten[id]["zeile"])


func klick(b: Button) -> void:
	if not b.is_visible_in_tree() or b.disabled:
		ok("Knopf «%s» ist zu sehen" % b.text, false)
	if b is CheckButton:
		b.button_pressed = not b.button_pressed
	else:
		b.pressed.emit()


func regler(d: Dictionary, v: float) -> void:
	if not (d["sl"] as Control).is_visible_in_tree():
		ok("Regler «%s» ist zu sehen" % (d["title"] as Label).text, false)
	(d["sl"] as HSlider).value = v


func grund(k: String) -> String:
	var h := w("grund_" + k)
	return (h.get_child(0) as Label).text if h.is_visible_in_tree() else ""


func hilfe(k: String) -> Button:
	return w("grund_" + k).get_child(1)


func warten(bis: Callable, s: float) -> bool:
	for i in int(s * 60.0):
		if bis.call():
			return true
		await process_frame
	return bis.call()


func koerper(n: Node) -> int:
	return n.find_children("*", "RigidBody3D", true, false).size()


func status() -> String:
	return "\n".join(lab.fz_seiten.status_zeilen())


func waehlen(id: String) -> bool:
	"""Fahrart antippen und den Umbau abwarten"""
	seite("fz_modus")
	klick(w("modus_" + id))
	return await warten(func(): return lab.model.modus == id and (lab.model.fahrt == null or not lab.model.fahrt.umbau()), 20.0)


func _run() -> void:
	if FileAccess.file_exists(DATEI):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(DATEI))
	var n = load("res://labor.tscn").instantiate()
	root.add_child(n)
	while n.roboter == null or not n.roboter.is_open():
		await process_frame
	lab = n.roboter
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	for t in [_start, _mitfahren, _buegel, _aufbau, _speichern, _wechsel, _tasten, _rest, _andere]:
		print("== ", t.get_method(), "  ", Time.get_ticks_msec() / 1000, " s")
		await (t as Callable).call()
	lab.control({"do": "close"})
	print("Dauer %d s" % (Time.get_ticks_msec() / 1000))
	if n_ok + errs.size() < 40:
		errs.append("nur %d Prüfungen gelaufen" % n_ok)
	if errs.is_empty():
		print("WagenLabor-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: WagenLabor-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


func _start() -> void:
	var pg: Control = lab._w["page_fahren"]
	var reihe := pg.get_children().filter(func(c): return c.visible and c is Button).map(func(c): return (c as Button).text)
	ok("Startseite: Fahrart zuoberst, Zelt, Licht und Mast unter Auto-Power", reihe.slice(0, 4) == ["Fahrart", "Hilfe-Stufe", "Auto-Power", "Zelt, Licht und Mast"], str(reihe))
	var m = lab.model
	ok("ab Werk: ziehen, 70 kg, Zelt zu, Licht aus, kein Mast", m.modus == "ziehen" and m.fahrt == null and float(m.p["last"]) == 70.0 and m.aufbau.zelt.zu()
			and m.aufbau.watt() == 0.0 and m.aufbau.mast.stufe == 0 and (w("modus_zeile") as Label).text == "An der Deichsel ziehen")
	seite("fz_modus")
	ok("Seite «Fahrart»: drei Knöpfe, sonst nichts", w("modus_mitfahren").is_visible_in_tree() and not w("gangarten").visible and grund("modus") == ""
			and not (lab._w["form_v_fahrt"]["box"] as Control).visible and (lab.menue.seiten["fz_modus"]["info"] as Array).size() == S.MODUS_TEXT.size())


func _mitfahren() -> void:
	var m = lab.model
	klick(w("modus_mitfahren"))
	ok("Mitfahren mit 70 kg: abgelehnt, der Grund steht da, daneben «Gepäck auf 35 kg»", m.modus == "ziehen" and grund("modus").contains("höchstens 35 kg")
			and hilfe("modus").is_visible_in_tree() and hilfe("modus").text == S._fest("Gepäck auf 35 kg"), grund("modus"))
	klick(hilfe("modus"))
	await _sek(1.0)
	ok("… angetippt: 35 kg geladen, der Grund ist weg", float(m.p["last"]) == 35.0 and float(m.bp["last"]) == 35.0 and grund("modus") == "")
	klick(w("modus_mitfahren"))
	await _sek(0.5)
	ok("Umbau läuft und steht im Info-Feld", m.fahrt != null and m.fahrt.umbau() and status().contains("wird umgebaut"), status().split("\n")[1])
	ok("Umbau fertig", await warten(func(): return not m.fahrt.umbau(), 20.0))
	await _sek(0.5)
	ok("jetzt der Regler «Höchsttempo», 15 km/h", (lab._w["form_v_fahrt"]["sl"] as HSlider).is_visible_in_tree() and (lab._w["form_v_fahrt"]["sl"] as HSlider).value == 15.0)
	regler(lab._w["form_v_fahrt"], 8.0)
	seite("fz_modus")
	lab.menue.zurueck()
	ok("Startseite: Hilfe-Stufe und Gehtempo gelten nicht, sind ausgeblendet", not (lab.menue._w["wahl"] as Control).visible and not (lab._w["form_tempo_max"]["box"] as Control).visible
			and (w("modus_zeile") as Label).text == "Mitfahren")
	lab.control({"do": "hinstellen", "ort": "gras"})
	await _sek(0.5)
	lab.control({"do": "fahren", "drive": 1.0})
	await _sek(5.0)
	ok("er fährt mit 8 km/h", absf(m.tempo * 3.6 - 8.0) < 0.6 and status().contains("8 von 8 km/h"), status().split("\n")[1])
	seite("fz_modus")
	klick(w("modus_ziehen"))                                  # (the tap also stops him)
	ok("umstellen in voller Fahrt: abgelehnt", m.modus == "mitfahren" and grund("modus") == "Nur im Stand: zuerst anhalten.", grund("modus"))
	ok("… steht er, ist der Grund weg", await warten(func(): return grund("modus") == "", 8.0) and absf(m.tempo) < 0.16)
	seite("fz_form")
	regler(lab._w["form_last"], 60.0)
	ok("beim Mitfahren bleibt das Gepäck bei 35 kg", float(m.p["last"]) == 35.0 and (lab._w["form_last"]["sl"] as HSlider).value == 35.0)


func _buegel() -> void:
	var m = lab.model
	await _sek(1.0)
	ok("Zugbügel: Umbau vom Mitfahren", await waehlen("buegel"))
	await _sek(0.4)
	ok("Gangarten statt Höchsttempo", w("gangarten").is_visible_in_tree() and not (lab._w["form_v_fahrt"]["box"] as Control).visible and (lab._w["form_v_gehen"]["sl"] as Control).is_visible_in_tree())
	klick(w("gangart_joggen"))
	await _sek(0.4)
	regler(lab._w["form_v_joggen"], 9.0)
	ok("Joggen mit 9 km/h, der Regler gehört zur Gangart", m.fahrt.buegel.gangart == "joggen" and m.fahrt.buegel.grenze() == 9.0 and not (lab._w["form_v_gehen"]["box"] as Control).visible)
	lab.control({"do": "hinstellen", "ort": "gras"})
	lab.control({"do": "fahren", "drive": 1.0})
	await _sek(11.0)
	ok("sie joggt hinter dem Wagen", absf(m.tempo * 3.6 - 9.0) < 0.8 and m.angekuppelt and absf(m.fig_v * 3.6 - 9.0) < 1.0, status().split("\n")[1])
	lab.control({"do": "stop"})
	await _sek(4.0)
	klick(w("gangart_skates"))
	await _sek(0.4)
	ok("Inlineskates: eigenes Tempo", m.fahrt.buegel.grenze() == 20.0 and float(m.p["v_joggen"]) == 9.0)
	ok("zurück an die Deichsel, alles wie vorher", await waehlen("ziehen") and m.fahrt == null and m.angekuppelt)
	await _sek(0.5)
	ok("Info-Feld wieder mit Zug und Gewicht an der Deichsel", status().contains("Gewicht an der Deichsel"))


func _aufbau() -> void:
	var m = lab.model
	var a = m.aufbau
	lab.set_shape("last", 70.0)
	await _sek(1.0)
	seite("fz_aufbau")
	klick(w("zelt"))
	ok("Zelt: zuerst die Feststellbremse, mit Knopf", not a.zelt.auf and grund("zelt").contains("Feststellbremse") and hilfe("zelt").text == "Feststellbremse anziehen", grund("zelt"))
	klick(hilfe("zelt"))
	ok("… dann das Gepäck", m.feststell and grund("zelt").contains("Gepäck") and hilfe("zelt").text == S._fest("Gepäck auf 35 kg"), grund("zelt"))
	klick(hilfe("zelt"))
	await _sek(1.5)
	ok("… dann geht es", grund("zelt") == "" and float(m.bp["last"]) == 35.0)
	klick(w("zelt"))
	await _sek(2.0)
	ok("Aufbau läuft, der Knopf heisst «Zelt abbauen»", a.zelt.auf and (w("zelt") as Button).text == "Zelt abbauen" and (w("zelt_info") as Label).text.contains("aufgebaut"), (w("zelt_info") as Label).text)
	ok("das Zelt steht", await warten(func(): return a.zelt.steht(), 25.0))
	await _sek(0.4)
	ok("… auch im Info-Feld", status().contains("Das Zelt steht"))
	seite("fz_modus")
	klick(w("modus_mitfahren"))
	ok("Mitfahren mit offenem Zelt: abgelehnt, Knopf «Zelt abbauen»", m.modus == "ziehen" and hilfe("modus").is_visible_in_tree() and hilfe("modus").text == "Zelt abbauen", grund("modus"))
	klick(hilfe("modus"))
	ok("abgebaut", await warten(func(): return a.zelt.zu(), 25.0))
	await _sek(0.4)
	ok("… dann «Wieder ankuppeln»", hilfe("modus").text == "Wieder ankuppeln", grund("modus"))
	klick(hilfe("modus"))
	ok("die angezogene Bremse steht auf der Seite, ein Tipp löst sie", w("fest_hier").is_visible_in_tree())
	klick(w("fest_hier"))
	await _sek(0.4)
	ok("… gelöst, der Schalter ist weg", not m.feststell and not w("fest_hier").visible)
	m.set_feststell(true)
	ok("… und der Weg ist frei", await warten(func(): return grund("modus") == "", 6.0) and m.angekuppelt)
	# Licht
	seite("fz_aufbau")
	klick(w("licht_ein"))
	klick(w("camping"))
	await _sek(0.4)
	ok("Licht ein, Campinglicht: Leistung steht da und zählt am Akku", a.licht.modus == "ein" and a.licht.camping and w("watt").is_visible_in_tree() and a.watt() >= 13.0
			and m.p_akku >= 18.0 and status().contains("Licht und Mast %.0f W" % a.watt()), (w("watt") as Label).text)
	klick(w("licht_auto"))
	ok("Licht automatisch", a.licht.modus == "auto")
	# Mast
	lab.set_pip(false)
	var blick: Node3D = m.robot_cam
	klick(w("mast_1"))
	await _sek(0.4)
	ok("Mast niedrig: Kamerabild vom Kopf, das kleine Bild geht auf", a.mast.stufe == 1 and lab.pip and m.robot_cam == a.mast.kamera and m.robot_cam != blick and w("mastbild").is_visible_in_tree())
	regler(lab.fz_seiten.w["schwenk"], 60.0)
	regler(lab.fz_seiten.w["neige"], -20.0)
	ok("schwenken und neigen", a.mast.schwenk == 60.0 and a.mast.neige == -20.0)
	klick(w("mastbild"))
	ok("Kamerabild aus: wieder der Blick der Figur", m.robot_cam == blick and float(m.p["mastbild"]) == 0.0)
	klick(w("mastbild"))
	m.set_feststell(false)
	lab.control({"do": "fahren", "drive": 1.0})
	await _sek(2.0)
	klick(w("mast_2"))
	ok("Mast umstecken beim Gehen: abgelehnt mit Grund", a.mast.stufe == 1 and grund("mast") == "Mast: Zuerst anhalten." and not hilfe("mast").visible, grund("mast"))
	lab.control({"do": "stop"})
	ok("… steht sie, ist der Grund weg", await warten(func(): return grund("mast") == "", 6.0))
	klick(w("mast_2"))
	ok("Mast hoch", a.mast.stufe == 2 and float(m.p["mast"]) == 2.0)


func _speichern() -> void:
	lab.set_shape("v_fahrt", 11.0)
	ok("Mitfahren mit Mast und Licht", await waehlen("mitfahren"))
	lab.control({"do": "close"})
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATEI))["wagen"]["p"]
	ok("in der Datei: Fahrart, Tempo, Gangart, Licht, Mast, kein Zelt", d["modus"] == 1.0 and d["v_fahrt"] == 11.0 and d["gangart"] == 2.0 and d["v_joggen"] == 9.0 and d["licht"] == 1.0
			and d["camping"] == 1.0 and d["mast"] == 2.0 and not d.has("zelt"), str(d["modus"]))
	lab._store_loaded = false                                 # read the file again, like after a new start
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	var m = lab.model
	ok("wieder geladen: er sitzt, 11 km/h, Licht automatisch, Campinglicht, Mast hoch, Zelt zu", m.modus == "mitfahren" and not m.fahrt.umbau() and m.fahrt.werte["sitz"] == 1.0 and m.tempo_grenze == 11.0
			and m.aufbau.licht.modus == "auto" and m.aufbau.licht.camping and m.aufbau.mast.stufe == 2 and m.robot_cam == m.aufbau.mast.kamera and m.aufbau.zelt.zu(), m.modus)
	ok("er steht ruhig", absf(m.tempo) < 0.03 and not m.gekippt and absf(m.neigung.x) < 3.0, "%.3f m/s, %.1f°" % [m.tempo, m.neigung.x])
	lab.control({"do": "fahren", "drive": 1.0})
	await _sek(4.0)
	ok("und fährt", m.tempo * 3.6 > 9.0, "%.1f km/h" % (m.tempo * 3.6))


func _wechsel() -> void:
	var alt: Node = lab.model
	lab.control({"do": "open", "variante": "q4"})             # while riding
	lab.control({"do": "stop"})                               # (the drive command is the lab's, it stays)
	await _sek(0.5)
	ok("Modellwechsel beim Mitfahren: vom Wagen bleibt nichts", not is_instance_valid(alt) and koerper(root) == 1 and lab.model.art == "q4", "%d Körper" % koerper(root))
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	ok("zurück: er sitzt wieder auf dem Wagen", lab.model.modus == "mitfahren" and lab.model.fahrt.werte["sitz"] == 1.0 and absf(lab.model.tempo) < 0.03)
	seite("fz_modus")
	klick(w("modus_ziehen"))
	await _sek(1.0)
	alt = lab.model
	lab.control({"do": "open", "variante": "mover"})          # in the middle of the change
	await _sek(0.5)
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	ok("Wechsel mitten im Umbau: nachher an der Deichsel", not is_instance_valid(alt) and lab.model.modus == "ziehen" and lab.model.fahrt == null and lab.model.angekuppelt)
	lab.model.set_feststell(true)
	seite("fz_aufbau")
	klick(w("zelt"))
	ok("Zelt mit Mast steht", await warten(func(): return lab.model.aufbau.zelt.steht(), 25.0), grund("zelt"))
	alt = lab.model
	lab.control({"do": "open", "variante": "robi"})
	await _sek(0.5)
	ok("Modellwechsel mit offenem Zelt: vom Wagen bleibt nichts", not is_instance_valid(alt) and lab.model.get("fahrzeug") != true)
	lab.control({"do": "open", "variante": "wagen"})
	await _sek(1.0)
	ok("zurück: das Zelt ist eingepackt, der Wagen angekuppelt", lab.model.aufbau.zelt.zu() and lab.model.angekuppelt and lab.model.modus == "ziehen" and koerper(root) == 1)
	lab.model.set_feststell(true)
	seite("fz_aufbau")
	klick(w("zelt"))
	await warten(func(): return lab.model.aufbau.zelt.steht(), 25.0)
	lab.reset()
	await _sek(0.5)
	ok("«Neu» mit offenem Zelt: eingepackt, angekuppelt", lab.model.aufbau.zelt.zu() and lab.model.angekuppelt)


func _rest() -> void:
	lab.set_shape("zieher", 1.0)
	await _sek(1.2)
	seite("fz_modus")
	klick(w("modus_mitfahren"))
	ok("Robi zieht: Mitfahren abgelehnt mit Grund", lab.model.zieher != null and lab.model.modus == "ziehen" and grund("modus").begins_with("Robi kann nur ziehen"), grund("modus"))
	lab.set_shape("zieher", 0.0)
	await _sek(1.2)
	ok("wieder die Figur: der Grund ist weg", grund("modus") == "" and lab.model.figur != null)
	lab.model.set_feststell(false)
	ok("Mitfahren", await waehlen("mitfahren"))
	lab.model.chassis.angular_velocity = lab.model.body_xf().basis.x * 7.0      # a hard push to the side
	ok("umgekippt: gemeldet", await warten(func(): return lab.model.gekippt, 6.0))
	await _sek(0.5)
	ok("… im Info-Feld und auf der Seite", status().contains("UMGEKIPPT") and (w("modus_info") as Label).text.contains("umgekippt"), status().split("\n")[1])
	klick(lab._w["neu_btn"]) if (lab._w["neu_btn"] as Control).is_visible_in_tree() else lab.reset()
	await _sek(1.0)
	ok("«Neu»: er sitzt wieder", not lab.model.gekippt and lab.model.fahrt.werte["sitz"] == 1.0 and not lab.model.fahrt.gestuerzt)
	lab.suche("inlineskates")
	var da: bool = w("gangart_skates").is_visible_in_tree()
	lab.suche("mitfahren")
	ok("Suche: was gerade nicht gilt, bleibt weg, «Mitfahren» findet sie", not da and w("modus_mitfahren").is_visible_in_tree())
	lab.suche("")
	await _sek(0.4)
	ok("0 ohne Minus", S._null(-0.004, 0.01) == 0.0 and not ("%.2f" % S._null(-0.004, 0.01)).contains("-") and not status().contains("-0°") and not status().contains("-0.00"), status().replace("\n", " · "))
	ok("nach der Suche alles wie vorher", not w("gangarten").visible and (lab._w["form_v_fahrt"]["box"] as Control).visible)
	# alle Texte in fünf Sprachen
	var tx: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var A = WG.AUFBAU
	var texte: Array = S.MODUS_TEXT + S.AUFBAU_TEXT + S.MAST_W + S.TEMPO_W.values() + S.LICHT_W.map(func(x): return x[1]) + WG.MODI.map(func(x): return x[1]) \
			+ WG.FAHREN.BUEGEL.GANGARTEN.map(func(x): return x[1]) + A.GRUENDE.values() + A.ZELT.GRUENDE.values() + S.HILFEN.keys() + S.HILFEN.values().map(func(x): return x[0]) \
			+ S.GRUPPEN_W.map(func(x): return x[1]) + S.ANLEITUNG_W
	for z in FileAccess.get_file_as_string("res://scripts/roboter_fahrzeug_wagen.gd").get_slice("func modus_frei", 1).get_slice("func set_modus", 0).split("\n"):
		if z.contains("return \"") and not z.contains("return \"\""):
			texte.append(z.get_slice("return \"", 1).trim_suffix("\""))
	var fehlt := []
	for q in texte:
		for l in ["en", "fr", "it", "rm"]:
			if not tx.has(q) or str(tx[q].get(l, "")) == "":
				fehlt.append(q + " [" + l + "]")
	ok("%d Texte in 5 Sprachen" % texte.size(), fehlt.is_empty() and texte.size() > 60, ", ".join(PackedStringArray(fehlt)))


func taste(code: int) -> void:
	for an in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.pressed = an
		lab.steu.input(ev)


func knopf(i: int) -> void:
	for an in [true, false]:
		var ev := InputEventJoypadButton.new()
		ev.button_index = i
		ev.pressed = an
		lab.steu.input(ev)


func _tasten() -> void:
	var m = lab.model
	lab.control({"do": "stop"})
	lab.model.set_feststell(false)
	lab.set_shape("last", 20.0)
	await _sek(1.5)
	ok("eigene Aktionen, nichts doppelt belegt", lab.steu.akt_liste.size() == lab.steu.AKTIONEN_FZ.size() - 2 + 3 and lab.steu.doppelt().is_empty(), str(lab.steu.doppelt()))
	taste(KEY_M)
	ok("M = nächste Fahrart", await warten(func(): return m.modus == "mitfahren" and not m.fahrt.umbau(), 20.0))
	var v := float(m.p["v_fahrt"])
	knopf(JOY_BUTTON_DPAD_UP)
	ok("Steuerkreuz hoch: 1 km/h schneller, das Gehtempo bleibt", float(m.p["v_fahrt"]) == v + 1.0 and float(m.p["tempo_max"]) == 1.1)
	taste(KEY_L)
	ok("L = Licht", m.aufbau.licht.modus == "ein")
	var h: String = m.lenkung
	taste(KEY_N)
	ok("N beim Mitfahren: die Hilfe-Stufe bleibt", m.lenkung == h)
	taste(KEY_X)
	ok("X = loslassen", not m.angekuppelt)
	taste(KEY_X)
	ok("X nochmals = wieder festhalten", m.angekuppelt)
	knopf(JOY_BUTTON_X)
	ok("Controller X = nächste Fahrart (Zugbügel)", await warten(func(): return m.modus == "buegel" and not m.fahrt.umbau(), 20.0))
	lab.set_shape("gangart", 0.0)
	taste(KEY_N)
	ok("N am Zugbügel: Joggen", m.fahrt.buegel.gangart == "joggen" and m.lenkung == h)
	var r: Dictionary = lab.control({"do": "set", "id": "fahrart", "value": "ziehen"})
	ok("/control «set» fahrart", r["ok"] == true and await warten(func(): return m.fahrt == null, 20.0))
	r = lab.control({"do": "set", "id": "zelt", "value": 1})
	ok("/control «set» zelt: abgelehnt mit Grund", r["ok"] == false and str(r["error"]).contains("Feststellbremse"), str(r["error"]))
	taste(KEY_N)
	ok("N an der Deichsel: Hilfe-Stufe wie bisher", m.lenkung != h)
	knopf(JOY_BUTTON_DPAD_UP)
	ok("Steuerkreuz an der Deichsel: Gehtempo + 0,1 m/s", is_equal_approx(float(m.p["tempo_max"]), 1.2))
	var b: Button = w("modus_mitfahren")
	ok("Knöpfe mit gezeichneter Skizze", b.icon != null and w("zelt").icon != null and w("gangart_skates").icon != null)


func _andere() -> void:
	"""die anderen Modelle: gleich wie vor dem Umbau"""
	var alle := {}
	for v in ["8", "2", "k4", "kp", "robi", "q4", "mover"]:
		lab.control({"do": "open", "variante": v})
		await _sek(0.4)
		var kn: Array = lab.sym_knoepfe().map(func(b): return str(b.get_meta("sym")) + ("1" if b.icon != null else "0"))
		alle[v] = [lab.steu.akt_liste.size(), hash(JSON.stringify([lab.steu.akt_liste, lab.steu.std_prof(), lab.steu.datei])), hash(kn)]
	if "--messen" in OS.get_cmdline_user_args():
		print("MESSEN ", alle)
		return
	for v in alle:
		ok("%s: Aktionen, Belegung und Symbole unverändert" % v, ANDERE.get(v) == alle[v], "%s / %s" % [ANDERE.get(v), alle[v]])
	lab.control({"do": "open", "variante": "q4"})
	await _sek(0.4)
	var r: Dictionary = lab.control({"do": "set", "id": "licht", "value": "ein"})
	ok("Quad: /control «set» gibt es weiterhin nicht", r["ok"] == false and r["error"] == "not for vehicles")
	taste(KEY_M)
	taste(KEY_L)
	taste(KEY_X)
	ok("Quad: M, L und X tun nichts", lab.steu.akt_liste == lab.steu.AKTIONEN_FZ and not lab.steu.AKTIONEN_FZ.any(func(a): return a[0].begins_with("w_")))
