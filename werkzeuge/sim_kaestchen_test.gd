extends SceneTree
## Keine leeren Kästchen auf Rechnern ohne Emoji-Schrift (Linux). Geprüft wird nur gegen die eigenen Schriften des Simulators (Open Sans
## und schrift/symbole.ttf), nie gegen die des Rechners: gleich auf jedem PC.
##   HOME=<test-home> <godot> --headless --path simulator3d -s "$PWD/werkzeuge/sim_kaestchen_test.gd" -- --no-update
##   1. Quelltext: ein Zeichen ohne Schrift, das auch der Aufräumer von symbole.gd nicht ersetzt = rot (Kommentare und die
##      Browser-Seiten in """…""" zählen nicht)
##   2. Betrieb: Figur gestalten (aufgeklappt), Kinder-Leiste nach «Geschafft», Bergtal zu zweit (Schild oben, Meldung) - gleich nach dem
##      Setzen und nach dem Durchgang des Aufräumers, mit Symbol an der richtigen Stelle
## Beschriftungen in der 3D-Welt (Label3D) malen für ein fehlendes Zeichen nichts, kein Kästchen: hier nicht geprüft.
## Ende: «Kästchentest OK» oder «SCRIPT ERROR: Kästchentest: …» (Exit 0 / 1).

# Ausnahmen, einzeln begründet: Zeichen, die nicht im Fenster des Simulators stehen
const NUR_BROWSER := {"parcours.gd": "〰"}                    # (ICONS geht nur als «icon» an die Seite von MoveEye)
# am Bild vom HP geprüft: dort hat das System die Schrift dafür, kein Kästchen. Nur ein Rechner ganz ohne solche Schrift (Handy, Browser)
# zeigte eines. Gemeldet, nicht geändert: zählt nicht als rot, steht aber als «OFFEN» in der Ausgabe
const OFFEN := {"erkunden_sachen.gd": "◷", "horror_spiel.gd": "◻"}
const Sym = preload("res://scripts/symbole.gd")
var main
var errs := []


func ok(was: String, gut: bool) -> void:
	print("  ", "ok   " if gut else "FEHLT ", was)
	if not gut:
		errs.append(was)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func ohne(t: String) -> String:
	var o := ""
	for i in range(t.length()):
		var u := t.unicode_at(i)
		if u > 126 and u != 0xA0 and not ThemeDB.fallback_font.has_char(u) and not o.contains(t[i]):
			o += t[i]
	return o


func _texte(quelle: String) -> Array:
	"""[[Zeile, Text]] - die Texte in "…" ohne Kommentare und ohne \"\"\"…\"\"\""""
	var re := RegEx.create_from_string("\"\"\"[\\s\\S]*?\"\"\"|\"(?:\\\\.|[^\"\\\\\\n])*\"|#[^\\n]*")
	var out := []
	for m in re.search_all(quelle):
		var t := m.get_string()
		if t.begins_with("\"") and not t.begins_with("\"\"\""):
			out.append([m.get_start(), t])
	return out


func _run() -> void:
	await wait(3.0)
	preload("res://scripts/web.gd")._symbols()                # (erkunden_tasten.gd macht das beim Start ohnehin)
	# ---- 1. Quelltext ----
	var pr := _texte("x = \"a ⌄\"  # \"b ⌄\"\ny = \"\"\"c ⌄\"\"\"\n")
	ok("der Prüfer findet genau den einen Text", pr.size() == 1 and ohne(pr[0][1]) == "⌄")
	var n := 0
	for f in DirAccess.get_files_at("res://scripts"):
		if not f.ends_with(".gd"):
			continue
		n += 1
		var q := FileAccess.get_file_as_string("res://scripts/" + f)
		for e in _texte(q):
			for ch in ohne(e[1]):
				if str(OFFEN.get(f, "")).contains(ch):
					print("  OFFEN ", f, " «", ch, "»: leeres Kästchen ohne passende Schrift im System")
				elif not Sym.is_emo(ch.unicode_at(0)) and not str(NUR_BROWSER.get(f, "")).contains(ch):
					ok("%s:%d «%s» (U+%X) ohne Schrift und ohne Ersatz" % [f, q.left(e[0]).count("\n") + 1, ch, ch.unicode_at(0)], false)
	ok("%d Skripte gelesen" % n, n > 50)
	# ---- 2. Figur gestalten ----
	main.set_scene("camping")
	await wait(2.0)
	var ex = main.explore
	ex.frei_erkunden()
	await wait(1.0)
	ex.figur_gestalten(true)
	var g = ex.person.gestalten
	g.druecke("reiter:gesicht")
	g.druecke("klapp:Regler")
	await wait(0.5)
	var b: Button = g._knoepfe.get("klapp:Regler")
	ok("Figur gestalten: «Regler» offen, ohne Kästchen («%s»)" % (b.text if b != null else "-"), b != null and bool(g._auf["Regler"]) and ohne(b.text) == "" and b.draw.get_connections().size() > 0)
	var zu: Button = g._knoepfe.get("klapp:Farben")
	ok("«Farben» zu: mit ›", zu != null and zu.text.ends_with("›"))
	ex.figur_gestalten(false)
	# ---- 3. Kinder ----
	for i in range(3000):
		if main.kids != null:
			break
		await process_frame
	ok("Kinder-Leiste da", main.kids != null)
	if main.kids != null:
		main.kids_on = true
		main._apply_kids()
		await process_frame
		_label("Kinder: Titel nach dem Aufbau", main.kids._mtitle, "Missionen", "star")
		main.kids._won("Geschafft! Der Mover steht beim Velo.", main.kids)
		_label("Kinder: Murmli sofort", main.kids.bubble, "Geschafft!", "star")
		_label("Kinder: Titel sofort", main.kids._mtitle, "Missionen", "star")
		await wait(2.5)
		_label("Kinder: Titel nach dem Aufräumer", main.kids._mtitle, "Missionen", "star")
		main.kids_on = false
		main._apply_kids()
	# ---- 4. zu zweit (ohne das Bergtal zu laden: nur die Schilder) ----
	var z = main.abenteuer.zweit
	z._build()
	z.merged = true
	var c: Label = z.pl[0]["chip"]
	c.visible = true
	z.race = {"target": Vector2(30, 40), "t0": 0.0, "arr": [-1.0, -1.0], "first": -1, "dist": 50, "leg": 0}
	z._hud()
	_label("zu zweit: Rennen", c, "50 m", "flag")
	ok("  Pfeil bleibt", c.text.contains("m ↘") or c.text.contains("m ⬇"))
	z.race = {}
	z.pins = [{"x": 30.0, "z": 40.0, "by": "Oma", "node": null}]
	z._hud()
	_label("zu zweit: Tipp", c, "50 m", "pin")
	z.pins = []
	z._say("📍 Oma: Schau dort! (37 m)")
	_label("zu zweit: Meldung", z._msg, "Oma: Schau dort!", "pin")
	z._say("Zusammen - eine Ansicht")
	ok("Meldung ohne Symbol: keine Marke übrig", z._msg.text == "Zusammen - eine Ansicht" and (z._msg.get_meta("sym_marken", []) as Array).is_empty())
	print("Kästchentest OK" if errs.is_empty() else "SCRIPT ERROR: Kästchentest: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)


func _label(was: String, l: Label, wort: String, symbol: String) -> void:
	var k := ohne(l.text)
	ok("%s: kein Kästchen («%s»%s)" % [was, l.text.replace(String.chr(0xA0), " "), "" if k == "" else ", fehlt: " + k], k == "" and l.text.contains(wort))
	var da := false
	for m in l.get_meta("sym_marken", []):
		da = da or (str(m[1]) == symbol and int(m[0]) < l.text.length() and l.text.unicode_at(int(m[0])) == 0xA0)
	ok("%s: Symbol «%s» gezeichnet" % [was, symbol], da)
