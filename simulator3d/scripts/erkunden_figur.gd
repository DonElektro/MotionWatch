extends RefCounted
## «Frei erkunden mit eigener Figur», Etappe 2 (Besitzer 21.11.2026): wie die eigene Figur aussieht. Nur Daten - gebaut wird
## sie von actor.gd (_build_person mit look «figur»), gewählt im Fenster erkunden_gestalten.gd, gespeichert in main.ex_figur
## (Einstellungen, bleibt). Farben als Hex-Text (JSON).
##   * Person: Geschlecht, Alter (Kind / Jugendlich / Erwachsen / Älter), Grösse, Statur
##   * Gesicht: acht Gesichter, Regler Nase / Kinn / Wangen / Augen (-1..1), Augenfarbe, Hautfarbe, Brauen, Sommersprossen, Brille
##   * Haare: Frisur, Haarfarbe, Bart (nur Erwachsene, Mann) mit Form
##   * Kleider: Oberteil und Hose (Art und Farbe), Schuhe; Kopfbedeckung mit Farbe
##   * stufe: Darstellung automatisch / fein / einfach (figur_kopf.gd, für schwache Geräte)
##   * alles Neue vom 23.12.2026 hat ab Werk den bisherigen Wert: alte gespeicherte Figuren bleiben gültig; ohne Köpfe-Paket
##     (figur_kopf.gd) zeigt die Figur, was das Menschen-Paket kennt
##   * Ausrüstung: Stirnlampe (leuchtet nachts), Wanderstöcke, Feldstecher (um den Hals; benutzen: Etappe 3)

const FELDER := ["sex", "alter", "groesse", "bau", "haar", "haarfarbe", "haut", "bart", "jacke", "hose", "hut", "rucksack",
		"stirnlampe", "stoecke", "feldstecher", "gesicht", "r_nase", "r_kinn", "r_wangen", "r_augen", "augen", "brauen",
		"sommersprossen", "brille", "bart_form", "oben", "hose_art", "hutfarbe", "schuhfarbe", "sackfarbe", "stufe"]
const OPT := {
	"sex": [["f", "Frau"], ["m", "Mann"]],
	"alter": [["kind", "Kind"], ["teen", "Jugendlich"], ["erw", "Erwachsen"], ["alt", "Älter"]],
	"groesse": [["s", "Klein"], ["", "Mittel"], ["l", "Gross"]],
	"bau": [["schlank", "Schlank"], ["kraeftig", "Kräftig"]],
	"haar": [["kurz", "Kurz"], ["kurz2", "Kurz, wuschelig"], ["lang", "Lang"], ["dutt", "Dutt"], ["zopf", "Pferdeschwanz"], ["kranz", "Haarkranz"], ["glatze", "Glatze"]],
	"hut": [["", "Ohne"], ["muetze", "Mütze"], ["hut", "Wanderhut"], ["filzhut", "Filzhut"], ["stirnband", "Stirnband"], ["cap", "Cap"], ["kapuze", "Kapuze"], ["helm", "Helm"]],
	"gesicht": [["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"], ["5", "5"], ["6", "6"], ["7", "7"], ["8", "8"]],
	"brauen": [["", "Normal"], ["kraeftig", "Buschig"]],
	"brille": [["", "Ohne"], ["rund", "Rund"], ["eckig", "Eckig"], ["sonne", "Sonnenbrille"]],
	"bart_form": [["stoppeln", "Stoppeln"], ["schnauz", "Schnauz"], ["kinn", "Kinnbart"], ["voll", "Vollbart"], ["lang", "Langer Bart"]],
	"oben": [["", "Nach Wetter"], ["jacke", "Jacke"], ["regen", "Regenjacke"], ["weste", "Weste"], ["pulli", "Pulli"], ["shirt", "Shirt"]],
	"hose_art": [["", "Lange Hose"], ["kurz", "Kurze Hose"]],
	"stufe": [["", "Automatisch"], ["fein", "Fein"], ["einfach", "Einfach"]]}
const REGLER := ["r_nase", "r_kinn", "r_wangen", "r_augen"]
const HAARFARBEN := ["262019", "73522e", "bf9959", "999999", "59260f", "d9c08c"]
const HAUTFARBEN := ["ebbf9e", "d9a88c", "a67859", "73523d", "4d3626"]
const JACKEN := ["b8231f", "e6731a", "1f2961", "54592e", "6b4729", "1f1f21", "808085", "e0e0db", "2e8c4d", "6b3a8c"]
const HOSEN := ["1f1f24", "2e3d59", "4d4733", "6b5a40", "808085"]
const AUGENFARBEN := ["4d6654", "573d26", "3d6185", "697880", "7a6a35", "2b1c12"]
const HUTFARBEN := ["8c2f2b", "2c4a5e", "7d7150", "4a4038", "d9582b", "d9b23a", "2e6b45", "e0ddd2", "242528"]
const SCHUHFARBEN := ["543823", "2a2a2c", "7a6a52", "8c2f2b", "33506b"]
const SACKFARBEN := ["8c2f2b", "2c4a5e", "3d5a3a", "d9762b", "5b5f66", "242528"]
const AB_WERK := ["augen", "hutfarbe", "schuhfarbe", "sackfarbe"]      # "" = Farbe ab Werk
const SCHALTER := ["sommersprossen", "bart", "rucksack", "stirnlampe", "stoecke", "feldstecher"]
const DEFAULT := {"sex": "f", "alter": "erw", "groesse": "", "bau": "schlank", "haar": "lang", "haarfarbe": "73522e",
		"haut": "d9a88c", "bart": false, "jacke": "b8231f", "hose": "1f1f24", "hut": "", "rucksack": true,
		"stirnlampe": false, "stoecke": false, "feldstecher": false, "gesicht": "1", "r_nase": 0.0, "r_kinn": 0.0, "r_wangen": 0.0, "r_augen": 0.0,
		"augen": "", "brauen": "", "sommersprossen": false, "brille": "", "bart_form": "voll", "oben": "", "hose_art": "",
		"hutfarbe": "", "schuhfarbe": "", "sackfarbe": "", "stufe": ""}
const TALL := {"s": 0.93, "": 1.0, "l": 1.07}
const TEEN := 0.9                    # a teenager: a little smaller than a grown-up


static func _werte(feld: String) -> Array:
	if OPT.has(feld):
		return (OPT[feld] as Array).map(func(e): return str(e[0]))
	match feld:
		"haarfarbe":
			return HAARFARBEN
		"haut":
			return HAUTFARBEN
		"jacke":
			return JACKEN
		"hose":
			return HOSEN
		"augen":
			return AUGENFARBEN
		"hutfarbe":
			return HUTFARBEN
		"schuhfarbe":
			return SCHUHFARBEN
		"sackfarbe":
			return SACKFARBEN
	return []


static func norm(d) -> Dictionary:
	"""a complete, valid choice (unknown or missing fields from DEFAULT)"""
	var out := DEFAULT.duplicate()
	if not (d is Dictionary):
		return out
	for f in FELDER:
		if not d.has(f):
			continue
		if f in SCHALTER:
			out[f] = bool(d[f])
		elif f in REGLER:
			var w = d[f]
			out[f] = snappedf(clampf(float(w), -1.0, 1.0), 0.1) if typeof(w) in [TYPE_FLOAT, TYPE_INT] and is_finite(float(w)) else 0.0
		elif str(d[f]) in _werte(f) or (f in AB_WERK and str(d[f]) == ""):
			out[f] = str(d[f])
	if str(out["sex"]) != "m" or not str(out["alter"]) in ["erw", "alt"]:
		out["bart"] = false                                  # a beard: grown-up men only
	return out


static func setzen(d: Dictionary, feld: String, wert) -> Dictionary:
	var o := d.duplicate()
	o[feld] = wert
	return norm(o)


static func zufall() -> Dictionary:
	var o := {}
	for f in FELDER:
		if f in SCHALTER:
			o[f] = randf() < (0.6 if f == "rucksack" else 0.3)
		elif f in REGLER:
			o[f] = randf_range(-0.7, 0.7)
		else:
			var w: Array = _werte(f)
			o[f] = w[randi() % w.size()]
	if str(o["haar"]) in ["glatze", "kranz"] and (str(o["sex"]) != "m" or not str(o["alter"]) in ["erw", "alt"] or randf() < 0.5):
		o["haar"] = ["kurz", "kurz2", "lang", "zopf"][randi() % 4]
	if randf() < 0.6:
		o["brille"] = ""
	o["stufe"] = ""
	return norm(o)


static func art(d: Dictionary) -> String:
	"""actor.setup kind: a child is the variant «child» (its own body and size)"""
	return {"kind": "child", "alt": "elderly"}.get(str(d.get("alter", "erw")), "person")


static func look(d: Dictionary) -> Dictionary:
	"""the look dict for actor.gd (controlled): the choice + what the older keys say"""
	var n := norm(d)
	var hat := ""
	match str(n["hut"]):
		"kapuze":
			hat = "hood"
		"cap":
			hat = "cap"
	return {"figur": n, "pack": bool(n["rucksack"]), "hat": hat, "col": "", "size": str(n["groesse"]), "build": ""}


static func farbe(hex: String) -> Color:
	return Color.html(hex)


static func hoehe_faktor(d: Dictionary) -> float:
	"""× body_root scale (the child size 0.62 comes from actor.gd)"""
	var n := norm(d)
	return float(TALL.get(str(n["groesse"]), 1.0)) * (TEEN if str(n["alter"]) == "teen" else 1.0)
