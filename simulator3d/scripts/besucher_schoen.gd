extends RefCounted
## Besucher mit den neuen Figuren (Nr. sim-77): Gesicht, Haare, Bart, Hut, Brille, Kleider, Schuhe und Rucksack aus dem Köpfe-Paket
## (figur_kopf.gd), bunt gemischt. menschen.gd before_build ruft waehlen() auf; das Ergebnis steht in Actor.npc_look «figur».
##   * Kleider und Zubehör passen zu Ort, Wetter und Jahreszeit wie bisher (menschen_stil.gd, kleidung.gd): hier kommt nur das Aussehen dazu.
##   * Höchstens MAX schöne Figuren gleichzeitig (fein), der Rest wie früher. Bei Grafik «einfach», in Lite und im Browser die leichte
##     Fassung für höchstens MAX_LEICHT, und nur, solange genug Bilder pro Sekunde kommen.
##   * Testläufe, Prüfstand und Spielrunden: wie früher (menschen.gd real()), damit die Zahlen vergleichbar bleiben.
##   * Polizei, Kurier und Velofahrer behalten ihre Uniform, Tasche und Helm von früher.

const FigurKopf = preload("res://scripts/figur_kopf.gd")
const FigurMensch = preload("res://scripts/figur_mensch.gd")
const EF = preload("res://scripts/erkunden_figur.gd")
const Stil = preload("res://scripts/menschen_stil.gd")
const Kleidung = preload("res://scripts/kleidung.gd")

const MAX := 10
const MAX_LEICHT := 4
const FPS_MIN := 32.0                     # leichte Geräte: darunter keine weiteren
const ARTEN := ["person", "child", "elderly", "jogger", "drunk", "burglar"]
const HAUT := [["ebbf9e", 5.0], ["d9a88c", 4.0], ["a67859", 1.5], ["73523d", 1.0], ["4d3626", 0.7]]
const DUNKEL := ["1f1f21", "1f2961", "2b2e31"]

static var aus := false                  # Tests und Vergleichsbilder: wie früher


static func _zieh(liste: Array) -> String:
	"""[[value, weight], …] → one value"""
	var sum := 0.0
	for e in liste:
		sum += float(e[1])
	var r := randf() * sum
	for e in liste:
		r -= float(e[1])
		if r <= 0.0:
			return str(e[0])
	return str(liste[0][0])


static func zahl(main) -> int:
	"""how many of them are here now"""
	var n := 0
	for v in main.get_tree().get_nodes_in_group("besucher_schoen"):
		if is_instance_valid(v) and not v.is_queued_for_deletion():
			n += 1
	return n


static func erlaubt(main) -> bool:
	if aus or main == null or not main.is_inside_tree():
		return false
	if FigurMensch.mensch_mode == "aus" or (FigurKopf.pfad("fein") == "" and FigurKopf.pfad("einfach") == "") or not (FigurMensch.ensure_mloaded() and FigurMensch.clips_ok()):
		return false                                          # without the packs: as before (they are never fetched only for visitors)
	var leicht: bool = FigurKopf.fassung(main, {}) == "einfach"
	if zahl(main) >= (MAX_LEICHT if leicht else MAX):
		return false
	return not leicht or Engine.get_frames_per_second() >= FPS_MIN


static func waehlen(main, kind: String, nl: Dictionary) -> void:
	"""adds «figur» and what belongs to it to the look nl (menschen.gd before_build)"""
	if not kind in ARTEN or nl.has("figur") or not erlaubt(main):
		return
	var kid := kind == "child"
	var alt := kind == "elderly"
	var stil: Dictionary = Stil.wahl(main, "" if kind == "person" else kind, kid, alt)
	var sex := str(nl.get("sex", ""))
	if sex == "":
		sex = "f" if randf() < (0.25 if kind == "burglar" else 0.5) else "m"
	var haut := _zieh(HAUT)
	var gesicht := str(1 + randi() % 5) if randf() < 0.8 else "8"
	if haut in ["73523d", "4d3626"]:
		gesicht = "7"
	elif haut in ["ebbf9e", "d9a88c"] and randf() < 0.12:
		gesicht = "6"
	var dunkel: bool = haut in ["a67859", "73523d", "4d3626"] or gesicht == "6"
	var f := {"sex": sex, "alter": "kind" if kid else ("alt" if alt else "erw"), "haut": haut, "gesicht": gesicht,
			"bau": "kraeftig" if str(stil["bau"]) == "kraeftig" and not kid else "schlank"}
	# hair
	if alt:
		f["haarfarbe"] = "999999" if randf() < 0.8 else "73522e"
		f["haar"] = _zieh([["kranz", 3.0], ["kurz", 3.0], ["glatze", 1.5]]) if sex == "m" else _zieh([["dutt", 3.0], ["kurz2", 3.0]])
	else:
		f["haarfarbe"] = "262019" if dunkel else _zieh([["262019", 2.0], ["73522e", 4.0], ["bf9959", 2.0], ["59260f", 1.0], ["d9c08c", 1.5]])
		if sex == "f":
			f["haar"] = _zieh([["lang", 3.0], ["zopf", 3.0], ["dutt", 1.5], ["kurz2", 1.0]])
		else:
			f["haar"] = _zieh([["kurz", 4.0], ["kurz2", 3.0]] if kid else [["kurz", 4.0], ["kurz2", 3.0], ["kranz", 0.6], ["glatze", 0.8]])
	f["augen"] = "2b1c12" if dunkel else ["4d6654", "573d26", "3d6185", "697880", "7a6a35"][randi() % 5]
	if sex == "m" and not kid and randf() < (0.5 if alt else 0.38):
		f["bart"] = true
		f["bart_form"] = _zieh([["stoppeln", 3.0], ["schnauz", 1.5], ["kinn", 1.0], ["voll", 2.0], ["lang", 0.4]])
	f["brauen"] = "kraeftig" if sex == "m" and randf() < 0.3 else ""
	f["sommersprossen"] = not dunkel and randf() < (0.3 if kid else 0.12)
	for r in EF.REGLER:
		f[r] = snappedf(clampf(randfn(0.0, 0.35), -0.8, 0.8), 0.01)
	var hell: bool = not bool(main.is_dark())
	f["brille"] = _zieh([["", 8.0], ["rund", 0.8 + (2.0 if alt else 0.0)], ["eckig", 0.8 + (2.0 if alt else 0.0)],
			["sonne", 1.6 if hell and main.weather == "clear" and not kid else 0.0]])
	# clothes: the season decides (kleidung.gd), the scene chooses the style (menschen_stil.gd)
	var kw: Dictionary = Kleidung.wahl(main, "" if kind == "person" else kind, kid, alt, kind == "jogger")
	var nass: bool = main.weather == "rain"
	var kalt: bool = main.ambient < 10.0 or bool(kw["cold"])
	if nass:
		f["oben"] = "regen" if randf() < 0.8 else "jacke"
	elif kalt:
		f["oben"] = _zieh([["jacke", 4.0], ["weste", 1.0]])
	elif bool(kw["short_sleeves"]):
		f["oben"] = _zieh([["shirt", 6.0], ["pulli", 1.0]])
	else:
		f["oben"] = _zieh([["pulli", 3.0], ["jacke", 2.0], ["weste", 1.5], ["shirt", 1.0]])
	if kind == "jogger" and not kalt and not nass:
		f["oben"] = "shirt"
	f["hose_art"] = "kurz" if bool(kw["shorts"]) and not nass else ""
	var hut := str(stil["kopf"])
	if hut == "hut" and randf() < 0.35:
		hut = "filzhut"
	if kalt and hut in ["", "cap"] and randf() < 0.6:
		hut = "muetze"
	if nass and randf() < 0.55:
		hut = "kapuze"
	if kind == "jogger":
		hut = _zieh([["", 3.0], ["stirnband", 2.0], ["cap", 1.0]]) if not kalt else "muetze"
	if kind == "burglar":
		hut = "kapuze"
		f["oben"] = "jacke"
		f["hose_art"] = ""
		f["brille"] = ""
	f["hut"] = hut
	f["hutfarbe"] = "" if randf() < 0.3 or hut == "kapuze" else EF.HUTFARBEN[randi() % EF.HUTFARBEN.size()]
	f["schuhfarbe"] = EF.SCHUHFARBEN[randi() % EF.SCHUHFARBEN.size()]
	f["sackfarbe"] = EF.SACKFARBEN[randi() % EF.SACKFARBEN.size()]
	f["jacke"] = DUNKEL[randi() % DUNKEL.size()] if kind == "burglar" else ""
	f["stufe"] = "einfach"                                    # der leichte Satz: gleiches Aussehen, knapp ein Drittel der Dreiecke
	nl["figur"] = f
	nl["sex"] = sex
	if kind == "burglar":
		nl["jacket"] = EF.farbe(str(f["jacke"]))
	else:                                                     # the colours of the style, sometimes those of menschen.gd
		if not nl.has("jacket") or randf() < 0.7:
			nl["jacket"] = stil["jacke"]
		if not nl.has("trousers"):
			nl["trousers"] = stil["hose"]
	f["jacke"] = (nl["jacket"] as Color).to_html(false)
	nl["hood"] = false
	nl["cap"] = false
	if hut == "kapuze":
		nl["umbrella"] = false                                # one or the other
	nl["pack"] = bool(stil["rucksack"]) or bool(nl.get("pack", false))
	stil["kopf"] = ""
	nl["stil"] = stil


static func gebaut(v, nl: Dictionary) -> void:
	"""menschen.gd after_build: counts it"""
	if nl.has("figur") and v != null:
		v.add_to_group("besucher_schoen")
