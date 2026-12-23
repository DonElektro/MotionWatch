extends RefCounted
## Aussehen in «Die Karte des Grossvaters» mit der neuen Spielfigur (figur_kopf.gd, Besitzer 23.12.2026):
##   * held(): «einmal gestalten, überall damit spielen» - die eigene Figur aus «Figur gestalten» (main.ex_figur) spielt den Helden.
##     Die Rolle (Enkelin, Enkel, Tochter, Sohn) bestimmt Geschlecht und Alter; Grösse und Rucksack bleiben wie bisher, damit
##     Klettern und Kamera stimmen. Wer nie etwas gestaltet hat, bekommt die Person der Rolle (kit_figur.gd LOOKS)
##   * PERSON: die Personen der Geschichte (kit_abenteuer.gd _person); Jacke und Hose kommen aus dem Kapitel
## Ohne Köpfe-Paket sehen alle aus wie bisher (figur_mensch.gd).

const EF = preload("res://scripts/erkunden_figur.gd")
const GRAU := "999999"               # erkunden_figur.gd HAARFARBEN
const BRAUN := "73522e"
const COL := {"red": "b8241f", "navy": "1f2961", "olive": "545c33", "orange": "e6731a"}
const PERSON := {
	"lia": {"sex": "f", "alter": "teen", "bau": "schlank", "haar": "zopf", "haarfarbe": "6b331a", "haut": "ebbf9e", "augen": "4d6654", "gesicht": "2",
			"sommersprossen": true, "oben": "jacke"},
	# Grossvater / Vater und Toni kommen nur in Rückblenden vor (1974 / 2000): junge Männer (Besitzer 23.12.2026, 07:35)
	"gv": {"sex": "m", "alter": "erw", "bau": "schlank", "haar": "kurz2", "haarfarbe": "4a321f", "haut": "ebbf9e", "hut": "hut", "hutfarbe": "5a4632",
			"bart": true, "bart_form": "voll", "gesicht": "1", "oben": "jacke"},
	"toni": {"sex": "m", "alter": "erw", "bau": "schlank", "haar": "kurz", "haarfarbe": "2a201a", "haut": "d9a88c", "hut": "muetze", "hutfarbe": "2c4a5e",
			"bart": true, "bart_form": "schnauz", "gesicht": "4", "oben": "jacke"},
}


static func eigene(main) -> bool:
	"""hat jemand die Figur gestaltet?"""
	var d: Dictionary = EF.norm(main.get("ex_figur"))
	d["stufe"] = ""
	return d != EF.norm({})


static func held(main, rolle: String, basis: Dictionary) -> Dictionary:
	"""look für actor.gd: basis (kit_figur.gd LOOKS) + «figur»"""
	var r: Dictionary = basis["rolle"]
	var f: Dictionary = EF.norm(main.get("ex_figur"))
	var stufe := str(f["stufe"])
	var neu := {}
	if eigene(main):
		if str(f["sex"]) != str(r["sex"]):                         # die Rolle ist ein anderes Geschlecht: Farben und Kleider bleiben
			f["sex"] = r["sex"]
			f["bart"] = false
			f["haar"] = r["haar"]
		elif str(f["alter"]) in ["kind", "alt"] and str(f["haar"]) in ["glatze", "kranz"]:
			f["haar"] = r["haar"]
		if rolle == "enkel":                                       # 14-16 Jahre: nie ein Bart, graue Haare werden braun (3.129.0)
			f["bart"] = false
			if str(f["haarfarbe"]) == GRAU:
				f["haarfarbe"] = BRAUN
	else:
		f = EF.norm({"sex": r["sex"], "bau": r["bau"], "haar": r["haar"], "hut": basis.get("hat", "")})
		neu = {"haarfarbe": r["haarfarbe"], "haut": r["haut"], "jacke": COL.get(str(basis["col"]), "b8241f")}
	f["alter"] = "erw"
	f["groesse"] = ""
	f["rucksack"] = true
	for k in ["stirnlampe", "stoecke", "feldstecher"]:            # die Geschichte hat ihre eigene Lampe, die Hände sind frei
		f[k] = false
	f["stufe"] = stufe
	var l: Dictionary = EF.look(f)
	l["figur"].merge(neu, true)
	if not neu.is_empty():
		l["col"] = str(basis["col"])
	l["rolle"] = {"sex": r["sex"], "bau": l["figur"]["bau"], "haar": l["figur"]["haar"], "haarfarbe": l["figur"]["haarfarbe"], "haut": l["figur"]["haut"]}
	return l


static func person(main, id: String) -> Dictionary:
	"""Felder wie erkunden_figur.gd für npc_look «figur» ({} = wie bisher)"""
	if not PERSON.has(id):
		return {}
	var f: Dictionary = PERSON[id].duplicate()
	f["stufe"] = str(EF.norm(main.get("ex_figur"))["stufe"])
	return f
