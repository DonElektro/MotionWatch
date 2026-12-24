extends SceneTree
## Test «Alle sprechen» (Besitzer 23.12.2026): die Stimmen der «Karte des Grossvaters», ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_stimmen_test.gd" -- --no-update --no-tour
##   1. werkzeuge/stimmen/liste.py --pruefen: jeder Satz (auch die im Code) hat seine Datei, jede Datei ihre «.import» (keep) –
##      ohne sie ist die Stimme im fertigen Paket still
##   2. Kapitel 1–7, alle vier Rollen: jeder Satz und Hinweis findet seine Stimme; Hauptfigur Frau / Mann nach der Rolle, auch
##      nach einem Wechsel; Sätze mit Name, Kurs, Taste; Maggie hat keine gesprochene Stimme
##   3. Niemand wird abgeschnitten: Blinki-Hinweis während eines Dialogs (nur Untertitel), nächste Zeile wartet, der Film wartet
##   4. Schalter «Stimme» aus und andere Sprachen: still; Menü (Pause) hält die Stimme an
##   5. Maggie bellt bei «Wuff!» wirklich, nicht doppelt, nicht bei Beschreibungen
## Ende: «Kit-Stimmen-Test OK» oder «SCRIPT ERROR: Kit-Stimmen-Test: …» (Exit-Code 0 / 1).

const T = preload("res://scripts/i18n.gd")
const AS = preload("res://scripts/abenteuer_stimme.gd")

var main
var k = null
var errs := []


func ok(was: String, gut: bool) -> void:
	print(("  ok " if gut else "  FEHLER ") + was)
	if not gut:
		errs.append(was)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(c: Callable, s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		if c.call():
			return true
		await process_frame
	return c.call()


func _saetze(v, out: Array) -> void:
	"""every spoken line in the data of a chapter: [text, who]"""
	if v is Dictionary:
		if v.has("sag"):
			out.append([str(v["sag"]), str(v.get("wer", "erzaehler"))])
		if str(v.get("k", "")) == "sag":
			out.append([str(v["text"]), str(v.get("wer", "erzaehler"))])
		for h in v.get("hinweise", []):
			out.append([str(h[1]), str(h[2]) if h.size() > 2 else "blinki"])
		for x in v.values():
			_saetze(x, out)
	elif v is Array:
		for x in v:
			_saetze(x, out)


func _run() -> void:
	await wait(3.0)
	var aus := []
	var code := OS.execute("python3", [ProjectSettings.globalize_path("res://") + "../werkzeuge/stimmen/liste.py", "--pruefen"], aus, true)
	ok("liste.py --pruefen: %s" % str(aus[0] if not aus.is_empty() else "").strip_edges().right(600), code == 0)
	T.set_lang("de")
	AS.set_modus("an")
	main.control({"action": "kit", "do": "start", "rolle": "tochter", "name": "Nina", "kapitel": 1, "speichern": false})
	await bis(func(): return main.get("kit") != null and main.kit.running and main.kit.phase in ["film", "spiel"], 60.0)
	k = main.get("kit")
	ok("Kapitel 1 läuft", k != null and k.running)
	if k == null or not k.running:
		return _ende()
	# 2 -----------------------------------------------------------------------------------------------------------------
	var daten0 = k.daten
	for kap in range(1, 8):
		k.daten = load("res://scripts/kit_k%d_daten.gd" % kap)
		var L := []
		_saetze(k.daten.SZENEN, L)
		for r in ["tochter", "sohn", "enkelin", "enkel"]:
			k.rolle = r
			var ohne := []
			for z in L:
				var t: String = k.tx(z[0])
				var da: String = k.stimme_datei(t, z[1])
				if (da == "") != (z[1] == "maggie") or (da != "" and not FileAccess.file_exists(k.STIMMEN + da)):
					ohne.append("%s: %s" % [z[1], t])
			ok("Kapitel %d, %s: %d Sätze %s" % [kap, r, L.size(), "" if ohne.is_empty() else str(ohne.slice(0, 4))], ohne.is_empty() and L.size() > 10)
	k.daten = daten0
	var satz := "Stockdunkel hier oben."
	k.rolle = "tochter"
	var frau: String = k.stimme_datei(satz, "figur")
	k.rolle = "sohn"
	var mann: String = k.stimme_datei(satz, "figur")
	k.rolle = "enkel"
	ok("Hauptfigur: Frau und Mann verschieden, Enkel wie Sohn", frau != "" and mann != "" and frau != mann and k.stimme_datei(satz, "figur") == mann)
	k.rolle = "enkelin"
	ok("Wechsel der Rolle zurück: wieder die Frau", k.stimme_datei(satz, "figur") == frau)
	k.rolle = "tochter"
	ok("Kurs im Satz: Stimme ohne die Zahl", k.stimme_datei("Kompass: Kurs 312°. Halte die gelbe Marke in der Mitte – das Couloir hinauf.", "blinki") != "")
	ok("ein fremder Satz bleibt still", k.stimme_datei("Diesen Satz gibt es nicht.", "blinki") == "")
	# 3 -----------------------------------------------------------------------------------------------------------------
	if k.phase == "film":
		main.control({"action": "kit", "do": "skip"})
	await bis(func(): return k.phase == "spiel", 10.0)
	await wait(0.5)
	k.sag("", "")
	k._sag_warte.clear()
	var lang_ := "Schlafenszeit. Ich wache. MoveEye wacht. Maggie … schnarcht."
	k.sag(lang_, "blinki", 0.0, "film")
	var d1: String = k._stimme_datei_jetzt
	ok("die Stimme spricht (%.1f s)" % k.stimme_rest(), k.stimme_rest() > 2.0 and d1 == k.stimme_datei(lang_, "blinki"))
	k.sag("Springen: von Stein zu Stein.", "blinki")
	ok("Blinki-Hinweis schneidet den Dialog nicht ab, sein Untertitel kommt", k._stimme_datei_jetzt == d1 and k.hud._sub.text.begins_with("Springen"))
	k.sag(satz, "figur", 0.0, "schritt")
	ok("die nächste Zeile wartet", k._stimme_datei_jetzt == d1 and k._sag_warte.size() == 1)
	main.control({"action": "kit", "do": "pause", "on": true})
	await wait(0.3)
	ok("Menü: die Stimme hält an", k._stimme_player.stream_paused and k._stimme_datei_jetzt == d1)
	main.control({"action": "kit", "do": "pause", "on": false})
	ok("… und kommt danach dran", await bis(func(): return k._stimme_datei_jetzt == frau, 12.0) and k._sag_warte.is_empty())
	await bis(func(): return k.stimme_rest() <= 0.0, 8.0)
	var fertig := [false]
	k.phase = "film"
	k.regie.spiele([{"t": 0.0, "k": "sag", "wer": "blinki", "text": lang_}, {"t": 0.5, "k": "sag", "wer": "figur", "text": satz}], func(): fertig[0] = true)
	await bis(func(): return k._stimme_datei_jetzt == d1 and k.stimme_rest() > 0.0, 3.0)
	await wait(1.0)
	ok("der Film wartet auf die Stimme", k._stimme_datei_jetzt == d1 and k.regie.film_i == 1)
	ok("… dann die zweite Zeile", await bis(func(): return k._stimme_datei_jetzt == frau, 12.0))
	ok("… und das Ende erst nach der Stimme", await bis(func(): return fertig[0], 12.0) and k.stimme_rest() <= 0.0)
	k.phase = "spiel"
	# 4 -----------------------------------------------------------------------------------------------------------------
	for m in ["aus", "untertitel"]:
		AS.set_modus(m)
		k.sag(satz, "figur")
		ok("Schalter «Stimme» %s: still, Untertitel da" % m, k.stimme_rest() <= 0.0 and k.hud._sub.text == satz)
	AS.set_modus("an")
	for lg in ["fr", "it", "rm", "en"]:
		T.set_lang(lg)
		k.sag(k.tx(satz), "figur")
		ok("Sprache %s: still wie bisher" % lg, k.stimme_rest() <= 0.0)
	T.set_lang("de")
	# 5 -----------------------------------------------------------------------------------------------------------------
	k.hund.bell_ms = -100000
	k.sag("(Maggie legt den Kopf auf deine Knie.)", "maggie")
	ok("Beschreibung: kein Bellen", int(k.hund.bell_ms) < 0)
	k.sag("Wuff! (Doch.)", "maggie")
	var b1 := int(k.hund.bell_ms)
	ok("«Wuff!»: Maggie bellt", b1 > 0)
	await wait(0.4)
	k.sag("Wuff!", "maggie")
	ok("gleich danach nicht nochmals", int(k.hund.bell_ms) == b1)
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Kit-Stimmen-Test OK")
	else:
		print("SCRIPT ERROR: Kit-Stimmen-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
