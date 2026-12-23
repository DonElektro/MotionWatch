extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 6 «Das versteckte Tal» (Entwurf 29.11.2026, Entscheide des Besitzers in
## AUFTEILUNG_K5_K6.md): am Morgen nach dem Sonnenaufgang führt hinten in der Kristallkluft (Tschingelspitz, Westflanke)
## ein enger Gang nach Westen in ein Tal, das auf keiner Karte steht. Die Figur und Maggie gehen allein (Lia wartet in der
## Kammer), ein ganzer klarer Tag vom Morgen bis zur Dämmerung (ohne Nebel, Besitzer 02.12.2026), sechs Abschnitte: Kammer und Spalt · Felsband · Urwald ·
## Schlucht · Alpwiese · Talende. Fünf Tagebuchseiten des {bezug}s (er hielt das Tal geheim, um es zu schützen), zwölf
## Steinmannli, ein weisser Steinbock, der an den schwierigen Stellen leise den Weg zeigt. Funde werden fotografiert, nicht
## mitgenommen. Offenes Ende am fremden Zeichen. Danach ist das Tal im «Frei erkunden» freigeschaltet – nur über die Kammer.
##
## Format wie kit_k4_daten.gd. ACHSE ist so gewählt, dass [s, q] GLEICH den Tal-Koordinaten [x, z] ist (s = x, q = z):
## alle Orte stehen in Tal-Koordinaten wie bergtal.gd und das Gelände von H6W (k6_tal.gd, Anker in AUFTEILUNG_K5_K6.md).
## Der Boden kommt aus k6_boden.gd (H6W-Gelände, sonst ein Platzhalter-Schlauch entlang TAL_WEG). Neue Teile in kit_k6.gd.

const KAPITEL := 6
const TITEL := "Das versteckte Tal"
const ENDE := "Ende von Kapitel 6 – Fortsetzung folgt."

const ACHSE := [Vector2(0.0, 0.0), Vector2(1.0, 0.0)]
const LAGER := Vector2(-760.0, 540.0)
const START := {"wetter": "clear", "stunde": 7.25}   # 02.12.2026: a clear day, no fog
const DATUM := {"year": 2026, "month": 7, "day": 15}   # the sun of a summer day (5:40 to 21:20) all year, like kit_k6_welt (02.12.2026)
const BODEN := "res://scripts/k6_boden.gd"

const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	var alt := rolle in ["enkelin", "enkel"]
	return {"bezug": "Grossvater" if alt else "Vater", "jahr": "1974" if alt else "2000",
		"lia_bezug": "Enkelin" if alt else "Tochter", "jahr_kurz": "74" if alt else "00"}


# =======================================================================================================================
# the ground: the world of H6W (kit_k6_welt.gd, kit_k6_gelaende.gd: anchors, the gorge, the way) - built by k6_boden.gd;
# only the chamber and the passage (Kapitel 5, H5) as a placeholder until then: [x, z, floor y, half width, wall height]
# =======================================================================================================================
const TAL_WEG := [
	[-842.0, 490.0, 748.0, 3.0, 3.2], [-850.0, 490.0, 747.4, 3.0, 3.2], [-853.2, 490.5, 747.0, 2.6, 3.2],
	[-854.5, 491.5, 746.6, 0.65, 2.4], [-866.0, 492.5, 743.0, 0.6, 2.4], [-878.0, 494.0, 737.6, 0.65, 2.4],
	[-886.0, 495.0, 736.1, 0.6, 2.4]]
const KERBEN := []
const TAL_SCHNITT := [[-840.0, 490.0, -886.0, 495.0, 6.0]]

# what the game puts into the world (valley x, z; in the gorge [s, q] of kit_k6_gelaende.SCHLUCHT)
const ORTE := {"kammer": Vector2(-847.0, 490.0), "spalt": Vector2(-884.0, 495.0), "absatz": Vector2(-893.0, 492.0),
	"gabelung": Vector2(-962.0, 460.0), "kanzel": Vector2(-1024.0, 434.0), "stufe": Vector2(-1041.0, 420.6),
	"band_bruch": Vector2(-1068.0, 404.3), "wurzelloch": Vector2(-1172.6, 471.2), "moosblock": Vector2(-1186.0, 452.0),
	"skizze_ort": Vector2(-1302.0, 690.0), "rastplatz": Vector2(-1318.0, 706.0), "zeichen_stand": Vector2(-1398.0, 838.0)}
# the felsband: the high step (a block; Maggie is lifted down) and the broken band (a gap of 0.9 m across it)
const STUFE := {"c": Vector2(-1041.0, 420.6), "ls": 1.0, "lq": 3.0, "linie": [Vector2(-1042.1, 416.0), Vector2(-1042.1, 425.4)]}
const BRUCH := {"c": Vector2(-1068.0, 404.3), "richtung": Vector2(-0.854, -0.52), "halb": 0.48, "breite": 3.2}
# the gorge in [s, q]: the gap at its mouth (Maggie jumps, the board), the pool under the plank along the right wall, the pool
# of the stepping stones (light ones dry, dark ones slippery), the curtain of the second fall (in only on the right, ducked)
const GORGE := {"spalt": [4.2, 5.8], "brett_hier": [3.2, 0.5], "brett_drueben": [6.9, 0.5], "seil": [7.4, 1.2],
	"gumpe1": [8.4, 13.4], "steg": [[8.4, 3.0], [13.2, 3.0]], "gumpe2": [14.4, 20.4],
	"hell": [[15.1, 0.4], [16.3, -0.2], [17.5, 0.4], [18.7, -0.2], [19.8, 0.3]], "dunkel": [[15.7, 1.5], [16.9, -1.4], [18.1, 1.6], [19.3, -1.4]],
	"vorhang": [124.4, 1.6], "nische": [125.7, -1.0]}

const ANKER_K6 := {"rastplatz": Vector2(-1318.0, 706.0), "skizzen_platz": Vector2(-1302.0, 690.0)}

# the 12 cairns of the {bezug} (three stones and a pointer) - kit_k6_gelaende.STEINMANNLI, pointing along the way
const STEINMANNLI := [
	[-893.0, 489.0, -905.0, 488.0], [-962.0, 456.0, -994.0, 444.0], [-1024.0, 437.0, -1052.0, 414.0], [-1082.0, 398.0, -1095.0, 392.0],
	[-1140.0, 416.0, -1155.0, 432.0], [-1180.0, 478.0, -1188.0, 501.0], [-1201.0, 530.0, -1205.0, 540.0], [-1241.9, 620.3, -1246.0, 629.0],
	[-1268.0, 668.0, -1276.0, 683.0], [-1306.0, 700.0, -1318.0, 706.0], [-1336.0, 760.0, -1350.0, 776.0], [-1386.0, 828.0, -1398.0, 838.0],
]

# =======================================================================================================================
# the course (s = x, q = z)
# =======================================================================================================================
const DINGE := [
	{"id": "seite1", "art": "fund", "s": -881.2, "q": 494.5, "top": 0.15, "form": "dose", "versteckt": true},
	{"id": "seite2", "art": "fund", "s": -1023.4, "q": 435.6, "top": 0.1, "form": "dose"},
	{"id": "stufe", "art": "block", "s": -1041.0, "q": 420.6, "ls": 1.0, "lq": 3.0, "top": 0.1, "boden_bei": [-1039.8, 420.6]},
	{"id": "stamm1", "art": "balken", "s": -1128.0, "q": 403.0, "ls": 3.0, "lq": 0.22, "top": 0.5},
	{"id": "seite3", "art": "fund", "s": -1172.2, "q": 471.8, "top": 0.1, "form": "dose", "versteckt": true},
	{"id": "seite4", "art": "fund", "s": -1241.6, "q": 619.7, "top": 0.25, "form": "dose"},
	# 5 the look-out block of the meadow (the world's, H6W «aussicht_block»): a boulder in front, then up its edge (climbing)
	{"id": "klotz", "art": "block", "s": -1268.7, "q": 708.0, "ls": 0.7, "lq": 1.0, "top": 1.4, "kante": true, "boden_bei": [-1267.6, 708.0]},
	{"id": "seite5", "art": "fund", "s": -1318.2, "q": 704.8, "top": 0.35, "form": "dose", "versteckt": true},
]

const AKTIONEN := [
	# 1 the chamber
	{"id": "waerme", "art": "waerme", "s": -851.0, "q": 489.0, "r": 3.2, "prompt": "Wärmebild ein / aus"},
	{"id": "ir", "art": "ir", "s": -851.0, "q": 491.0, "r": 3.2, "bedingung": "ir"},
	{"id": "riss_gang", "art": "riss", "s": -855.4, "q": 489.7, "r": 0.7, "prompt": "Diesen Riss nehmen"},
	{"id": "riss_sack", "art": "riss", "s": -855.4, "q": 491.4, "r": 0.7, "prompt": "Diesen Riss nehmen"},
	{"id": "riss_eng", "art": "riss", "s": -855.4, "q": 488.1, "r": 0.7, "prompt": "Diesen Riss nehmen"},
	{"id": "maggie_vor", "art": "maggie_hol", "s": -855.0, "q": 489.7, "r": 1.6, "ding": "seite1", "weg": "gang",
		"prompt": "Maggie, such!", "bedingung": "riss", "einmal": true},
	{"id": "lampe", "art": "lampe", "s": -856.4, "q": 489.7, "r": 1.4, "prompt": "Stirnlampe ein / aus", "bedingung": "seite1"},
	{"id": "zwaengen", "art": "zwaengen", "s": -882.0, "q": 494.6, "r": 1.1, "prompt": "Seitwärts durchzwängen", "einmal": true},
	# 2 the band
	{"id": "sm_a", "art": "steinmann", "s": -962.0, "q": 456.0, "r": 1.8, "prompt": "Steinmannli ansehen"},
	{"id": "sm_b", "art": "steinmann", "s": -959.0, "q": 463.0, "r": 1.6, "prompt": "Steinmannli ansehen"},
	{"id": "sm_c", "art": "steinmann", "s": -965.5, "q": 463.0, "r": 1.6, "prompt": "Steinmannli ansehen"},
	{"id": "seite2_nehmen", "art": "fund", "s": -1023.4, "q": 435.6, "r": 1.5, "ding": "seite2"},
	{"id": "maggie_runter", "art": "maggie_reichen", "s": -1041.2, "q": 420.6, "r": 2.2, "nach": [-1043.6, 421.4], "prompt": "Maggie hinunterheben", "einmal": true},
	{"id": "spur", "art": "spur", "s": -1063.0, "q": 407.8, "r": 2.6, "nach": [-1078.0, 400.0], "prompt": "Maggie, such die Spur!", "einmal": true},
	# 3 the forest
	{"id": "stamm1_bal", "art": "balance", "s": -1124.6, "q": 403.0, "r": 1.3, "ding": "stamm1"},
	{"id": "arve1", "art": "umarmen", "s": -1134.0, "q": 414.0, "r": 3.0, "prompt": "Baum umarmen"},
	{"id": "arve2", "art": "umarmen", "s": -1155.5, "q": 425.0, "r": 3.0, "prompt": "Baum umarmen"},
	{"id": "arve3", "art": "umarmen", "s": -1166.0, "q": 440.0, "r": 3.0, "prompt": "Baum umarmen"},
	{"id": "arve4", "art": "umarmen", "s": -1173.0, "q": 457.0, "r": 3.0, "prompt": "Baum umarmen"},
	{"id": "arve5", "art": "umarmen", "s": -1174.0, "q": 470.0, "r": 3.0, "punkt": [-1172.4, 467.8], "prompt": "Baum umarmen", "einmal": true},
	{"id": "maggie_grab", "art": "maggie_such", "s": -1173.0, "q": 471.0, "r": 2.6, "ding": "seite3", "ziel": [-1172.6, 471.2],
		"prompt": "Maggie, such!", "bedingung": "arve5"},
	{"id": "beobachten", "art": "beobachten", "s": -1186.0, "q": 452.0, "r": 2.4, "prompt": "Still sein und schauen", "einmal": true},
	# 4 the gorge
	{"id": "seil_holen", "art": "seil_beissen", "s": -1191.4, "q": 507.6, "r": 2.2, "prompt": "Maggie, hol das Seil!", "einmal": true},
	{"id": "tragen", "art": "tragen", "s": -1195.4, "q": 511.0, "r": 1.6, "prompt": "Maggie auf den Arm nehmen", "bedingung": "tragen"},
	{"id": "steg_bal", "art": "balance", "s": -1196.2, "q": 511.5, "r": 1.2, "ding": "steg", "bedingung": "steg"},
	{"id": "waerme2", "art": "waerme", "s": -1243.6, "q": 615.2, "r": 4.0, "prompt": "Wärmebild ein / aus"},
	{"id": "seite4_nehmen", "art": "fund", "s": -1241.6, "q": 619.7, "r": 1.3, "ding": "seite4"},
	{"id": "rufen", "art": "rufen", "s": -1220.0, "q": 570.0, "r": 3.0, "prompt": "Laut rufen"},
	# 5 the meadow
	{"id": "skizze", "art": "skizze", "s": -1290.0, "q": 690.0, "r": 45.0, "prompt": "Skizze hochhalten", "bedingung": "skizze"},
	{"id": "seite5_nehmen", "art": "fund", "s": -1318.2, "q": 704.8, "r": 1.6, "ding": "seite5"},
	{"id": "bank", "art": "bank", "s": -1319.5, "q": 706.6, "r": 1.5, "prompt": "Auf die Steinbank sitzen", "einmal": true, "bedingung": "seite5"},
	{"id": "klotz_hoch", "art": "kante", "s": -1267.6, "q": 708.0, "r": 1.1, "ding": "klotz"},
	{"id": "block_hoch", "art": "kante", "s": -1269.2, "q": 708.0, "r": 0.9, "ding": "aussicht_block"},
	# 6 the valley head
	{"id": "warten", "art": "warten", "s": -1398.0, "q": 838.0, "r": 2.0, "prompt": "Warten, bis die Sonne den Riedspitz berührt", "bedingung": "warten"},
	{"id": "wand", "art": "wand", "s": -1402.0, "q": 874.0, "r": 4.0, "prompt": "Die Wand untersuchen", "bedingung": "warten"},
]

const WEG := [[-850.0, 490.0], [-884.0, 495.0], [-1024.0, 430.0], [-1095.0, 392.0], [-1190.0, 505.0], [-1252.0, 640.0], [-1330.0, 755.0], [-1388.0, 818.0]]
const WEG_BREITE := 30.0                # (a wide valley: the soft guide only pulls back far from the way - Abseits is wanted)
const WEGE := {}

const CHECKPOINTS := {"start": [-850.0, 489.6], "gang": [-854.6, 489.7], "absatz": [-893.0, 492.0], "gabelung": [-955.0, 463.6],
		"kanzel": [-1020.0, 432.0], "stufen": [-1036.0, 424.6], "gemsband": [-1058.0, 410.4], "wald": [-1095.0, 392.0],
		"waldrand": [-1186.0, 497.0], "spalt": [-1190.8, 506.8], "steg": [-1194.5, 511.2], "gumpe": [-1195.8, 517.7],
		"fall1": [-1196.6, 526.2], "fall2": [-1232.2, 595.7], "wiese": [-1252.2, 640.4], "rastplatz": [-1314.0, 708.0],
		"talende": [-1350.0, 776.0]}

# the camera stays inside the chamber and under the roof of the passage (placeholder, like the hut of Kapitel 1)
# (the chamber of Kapitel 5: x −856 … −848, z 487.5 … 492.5, floor 745; the passage of H6W from x −856 to the cleft)
const DECKEN := [{"s": -852.0, "q": 490.0, "ls": 4.0, "lq": 2.5, "unten": 2.85, "oben": 2.85, "trenn": 9.0},
		{"s": -870.0, "q": 492.4, "ls": 14.0, "lq": 3.4, "unten": 1.3, "oben": 1.3, "trenn": 9.0}]
# the passage: crawl where its roof is lower than this over its floor (kit_k6_gelaende.gang_decke)
const KRIECH_HOEHE := 1.0
# the passage for walking (Maggie, the guide, tests): its line from the opening to the cleft (kit_k6_gelaende GANG_A … GANG_B), t
const GANG_T := [0.0, 0.1, 0.218, 0.34, 0.5, 0.62, 0.7, 0.85, 0.93]

# =======================================================================================================================
# who speaks, badges, finds, photos
# =======================================================================================================================
const SPRECHER := {"erzaehler": ["", Color(0.92, 0.94, 0.97)], "figur": ["{name}", Color(1.0, 0.86, 0.55)],
		"grossvater": ["{bezug}", Color(0.95, 0.78, 0.55)], "lia": ["Lia", Color(1.0, 0.6, 0.55)],
		"blinki": ["Blinki", Color(0.55, 0.9, 1.0)], "maggie": ["Maggie", Color(1.0, 0.8, 0.4)]}

const ABZEICHEN := {
	"leise_pfoten": ["Leise Pfoten", "Kein Tier aufgescheucht – nie gerannt, wenn Tiere nah waren."],
	"steinmannli_leser": ["Steinmannli-Leser", "Alle 12 Steinmannli des {bezug}s gefunden."],
	"hinter_dem_vorhang": ["Hinter dem Vorhang", "Durch den Zweiten Fall, ohne nass zu werden."],
	"trockene_pfoten": ["Trockene Pfoten", "In der Schlucht kein Fuss und keine Pfote im Wasser."],
	"talhueter": ["Talhüter", "Alles fotografiert, nichts mitgenommen. Das Tal bleibt, wie es ist."],
}

const FUNDE_ALLE := []
const FUNDE := {
	"seite1": ["Tagebuchseite 1", "In einer Blechdose in der Ritze. Maggie hat sie geholt."],
	"seite2": ["Tagebuchseite 2", "Unter dem Steinmannli auf der Kanzel."],
	"seite3": ["Tagebuchseite 3", "Unter den Wurzeln der dicksten Arve."],
	"seite4": ["Tagebuchseite 4", "Hinter dem Wasserfall, in der trockenen Nische."],
	"seite5": ["Die letzte Tagebuchseite", "Am Rastplatz, unter dem überhängenden Block."],
}

# the diary pages: the card shows the text, the {bezug} reads it (Piper voice where there is no {name} in it)
const TAGEBUCH := {
	"seite1": ["Tagebuchseite 1", "«{jahr}. Als ich die Kluft verschlossen habe, hat die Kerze geflackert. Luft, die von hinten kommt, kommt von irgendwo. Ich bin dem Zug nachgekrochen. Was ich gefunden habe, schreibe ich nicht auf. Ich zeichne nur mein Zeichen – und Steinmannli, wie nur ich sie baue: drei Steine, und oben ein kleiner Zeiger.»"],
	"seite2": ["Tagebuchseite 2", "«Ein Jahr nach {jahr}. Ich bin wieder hier. Ich habe niemandem davon erzählt, nicht einmal Toni hätte ich es erzählt, glaube ich. Ein Ort, den keiner kennt, gehört den Tieren. Wenn ich ihn verrate, kommen Wege. Dann Bänke. Dann Leute. Dann gehen die Tiere. Also schweige ich – und schaue.»", "Rückseite: «Mein Zeichen ist in der dicksten Arve, auf meiner Augenhöhe. Sie wird wachsen – mein Zeichen nicht.»"],
	"seite3": ["Tagebuchseite 3", "«Diese Arve war schon alt, als mein Grossvater geboren wurde. Der Tannenhäher pflanzt sie, ohne es zu wissen: er versteckt die Nüsschen und vergisst ein paar. Hundert Jahre später steht ein Baum. Ich habe gelernt: die besten Dinge hier hat niemand geplant. Darum plane ich hier nichts.»", "Am Rand: «In der Schlucht: nur auf die hellen Steine. Die dunklen sind grün und glatt.»"],
	"seite4": ["Tagebuchseite 4", "«Hinter dem Wasser ist es so laut, dass man nichts mehr denkt. Hier sitze ich manchmal eine Stunde. Ich habe an Toni gedacht. Ich hätte ihm dieses Tal so gern gezeigt. Aber ein Versprechen ist ein Versprechen – und ein Geheimnis ist ein Geheimnis. Ich glaube, er hätte es verstanden. Ich hoffe es.»", "Rückseite: eine Bleistiftskizze – der Talschluss, der dünne Wasserfall genau zwischen zwei Zacken, links vorne ein grosser Block."],
	"seite5": ["Die letzte Tagebuchseite", "«Wer das hier liest, hat meine Karte, meine Steinmannli und meine Dose gefunden. Dann bist es du, {name}. Ich habe dieses Tal nie jemandem gezeigt. Nicht, weil ich es für mich wollte – sondern weil es niemandem gehört. Ich habe hier nie etwas mitgenommen: keinen Kristall, keine Blume, keinen Stein. Nur Bilder im Kopf. Mach es auch so. Schau, so lange du willst. Und dann geh leise wieder. Am Ende des Tals habe ich etwas gefunden, das ich nicht verstehe. Vielleicht verstehst du es. Geh hin, wenn die Sonne den Riedspitz berührt. – Dein {bezug}»"],
}

# photographed, never taken: [id, x, z, kind, name, what Blinki says, condition («lampe» | «sonne» | ""), radius]
const FOTOS := [
	["rauchquarz", -872.2, 492.8, "kristall", "Rauchquarz", "Eine Druse mit Rauchquarz. Sie bleibt, wo sie ist. Wir nehmen nur das Bild mit.", "lampe", 1.4],
	["kanzel_klamm", -1060.0, 380.0, "aussicht", "Gemsband-Kanzel", "Da unten die Klamm. Da kommt niemand herein. Darum ist das Tal leer.", "", 2.6],
	["arvenzapfen", -1150.0, 452.0, "gegenstand", "Arvenzapfen mit Tannenhäher-Loch", "Der Tannenhäher war schneller.", "", 1.6],
	["maus_vorrat", -1128.0, 458.0, "gegenstand", "Vorratskammer einer Maus", "Arvennüsschen, ordentlich gestapelt. Ordentlicher als mein Speicher.", "", 1.8],
	["moosblock", -1186.0, 452.0, "aussicht", "Moosblock", "Die Lichtung unter dem Moosblock. Ein guter Platz zum Schauen.", "", 2.6],
	["steg_brett", -1193.3, 511.1, "gegenstand", "Steg-Brett mit Seil", "Das Brett des {bezug}s. Das Seil hat er selbst geknüpft.", "brett", 2.0],
	["bergkristall", -1229.0, 590.0, "kristall", "Bergkristall", "Eine Kristallader. Sie glitzert nur, wenn die Sonne in die Schlucht scheint.", "sonne", 1.8],
	["wiese_block", -1271.4, 708.0, "aussicht", "Aussicht über die Wiese", "Von hier oben: Murmeltiere überall. Und keiner von ihnen hat uns bemerkt. Glaube ich.", "", 1.4],
	["ammonit", -1345.0, 700.0, "fossil", "Ammonit", "Ein Ammonit im Kalk. Hier war einmal Meer.", "", 2.0],
	["seelilien", -1290.0, 712.0, "fossil", "Seelilien-Stielglieder", "Kleine Steinscheiben im Bachkies: Seelilien. Noch mehr Meer.", "", 1.6],
	["becher", -1317.6, 704.4, "gegenstand", "Blechbecher", "Sein Becher. Am Haken, wo er ihn hingehängt hat.", "", 1.6],
	["kerben", -1318.9, 703.8, "gegenstand", "Kerben im Fels", "Dreiundzwanzig Striche. Dreiundzwanzig Sommer.", "", 1.6],
	["talschluss", -1420.0, 760.0, "aussicht", "Talschluss", "Das ganze Tal im Abendlicht. Kein Weg, kein Dach, kein Zaun.", "", 3.0],
	["fluorit", -1374.0, 838.0, "kristall", "Fluorit", "Ein grüner Fluorit im Blockschutt. Schön. Und er bleibt hier.", "", 1.6],
]

# the animal album (a photo with the animal in the picture counts): [id, name, the kinds of the world (kit_k6_welt.gd meta
# «k6_tier» / its birds)]
const TIERE := [
	["steinbock", "Steinbock (weiss)", ["steinbock_weiss"]], ["gaemse", "Gämse", ["chamois"]], ["murmeltier", "Murmeltier", ["berg_marmot"]],
	["steinadler", "Steinadler", ["adler"]], ["bartgeier", "Bartgeier", ["geier"]], ["tannenhaeher", "Tannenhäher", ["haeher"]],
	["rothirsch", "Rothirsch", ["deer"]], ["fuchs", "Fuchs", ["fox"]], ["wasseramsel", "Wasseramsel", ["wasseramsel"]],
	["luchs", "Luchs", ["lynx"]], ["wolf", "Wolf", ["wolf"]], ["schneehase", "Schneehase", ["berg_snowhare"]],
]

# the hour of the day in every scene (it runs on slowly between): a whole clear day, the morning to the dusk
const ZEITEN := {"s01_kluft": 7.25, "s02_risse": 7.4, "s03_maggie": 7.5, "s04_gang": 7.6, "s05_nebel": 8.3, "s06_gabelung": 8.6,
		"s07_kanzel": 9.2, "s08_stufen": 9.4, "s09_gemsband": 9.6, "s10_urwald": 10.3, "s11_waldrand": 11.3, "s12_spalt": 12.0,
		"s13_steg": 12.3, "s14_gumpe": 12.6, "s15_fall1": 12.9, "s16_vorhang": 13.4, "s17_wiese": 15.0, "s18_rastplatz": 16.0,
		"s19_talende": 19.0, "s20_zeichen": 19.8}

const STEINBOCK := {"farbe": [0.95, 0.94, 0.9]}
const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": ""}}

# =======================================================================================================================
# the 20 scenes (the white ibex: «steinbock» {anker} / {gehen: [anchors]} - the anchors of kit_k6_gelaende.STEINBOCK)
# =======================================================================================================================
const SZENEN := [
	# ---- 1 the chamber and the passage «Der Spalt» ------------------------------------------------------------------------
	{"id": "s01_kluft", "titel": "Die Kluft", "start": [-850.0, 489.6], "blick": [-856.0, 489.7], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 7.25},
			{"t": 0.0, "k": "person_k6", "id": "lia", "s": -850.4, "q": 491.0, "blick": [-852.0, 489.6], "sitzt": true},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -848.6, "q": 488.2, "h": 1.5, "blick": [-851.2, 490.6, 0.8], "d": 8.0, "ziel": [-850.6, 490.4, 0.0], "groesse": 1.7},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Der Morgen nach dem Sonnenaufgang. Die Kristallkluft. Das Versprechen ist eingelöst."},
			{"t": 4.2, "k": "sag", "wer": "lia", "text": "Da hinten zieht es. Spürst du das?"},
			{"t": 7.0, "k": "sag", "wer": "blinki", "text": "Luftzug, 3 Grad kälter. Hinter dieser Wand ist kein Berg. Da ist … draussen."},
			{"t": 11.0, "k": "sag", "wer": "lia", "text": "Geh du. Es ist die Karte von deinem {bezug}. Ich bleibe hier – und diesmal warte ich wirklich."},
			{"t": 16.4, "k": "sag", "wer": "figur", "text": "Und wenn ich nicht zurückkomme?"},
			{"t": 19.0, "k": "sag", "wer": "lia", "text": "Dann komme ich dich holen. Zu langsam bist du ja."},
			{"t": 22.0, "k": "musik", "z": "explore"}]},
		{"checkpoint": "start"}]},
	{"id": "s02_risse", "titel": "Der Luftzug", "start": [-850.0, 489.6], "schritte": [
		{"sag": "Drei Risse, alle gleich dunkel. Aber nur einer führt irgendwohin.", "wer": "figur"},
		{"ziel": "Welcher Riss ist der Gang? Wärmebild und IR-Licht von MoveEye helfen (Aktion)", "bis": "aktion:riss_gang",
			"hinweise": [[20.0, "Kalte Luft ist im Wärmebild dunkel. Und der {bezug} hat immer ein Zeichen hinterlassen – im IR-Licht.", "blinki"],
				[45.0, "Der mittlere Riss. Dunkel im Wärmebild, und darüber zwei Linien und ein Kreuz.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "waerme6", "an": false},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -852.0, "q": 491.6, "h": 1.4, "blick": [-856.0, 489.7, 1.2], "d": 5.0},
			{"t": 0.2, "k": "sag", "wer": "figur", "text": "Der hier. Kalte Luft – und sein Zeichen."},
			{"t": 3.0, "k": "sag", "wer": "blinki", "text": "Breite: vierzig Zentimeter. Für dich knapp. Für Maggie: eine Autobahn."}]}]},
	{"id": "s03_maggie", "titel": "Maggie zuerst", "start": [-853.6, 489.8], "schritte": [
		{"checkpoint": "gang"},
		{"ziel": "Maggie zuerst: schick sie in den Riss (Aktion) – oder steuere sie selbst (H / Pfote)", "bis": "fund:seite1",
			"hinweise": [[20.0, "Am Riss: Aktion = «Maggie, such!». Oder Taste H (Handy: Pfote) – dann steuerst du Maggie selbst.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "shot", "art": "fix", "s": -852.4, "q": 488.6, "h": 1.2, "blick": [-855.8, 489.7, 0.5], "d": 4.0},
			{"t": 0.2, "k": "sag", "wer": "maggie", "text": "Wuff!"},
			{"t": 1.4, "k": "sag", "wer": "figur", "text": "Eine Blechdose! Gut gemacht, Maggie."},
			{"t": 3.6, "k": "tagebuch", "id": "seite1"},
			{"t": 4.0, "k": "sag", "wer": "grossvater", "text": "{jahr}. Als ich die Kluft verschlossen habe, hat die Kerze geflackert. Luft, die von hinten kommt, kommt von irgendwo."},
			{"t": 11.0, "k": "sag", "wer": "grossvater", "text": "Was ich gefunden habe, schreibe ich nicht auf. Ich zeichne nur mein Zeichen – und Steinmannli, wie nur ich sie baue: drei Steine, und oben ein kleiner Zeiger."},
			{"t": 20.0, "k": "tagebuch_weg"}]}]},
	{"id": "s04_gang", "titel": "Der Gang", "start": [-854.6, 489.7], "blick": [-862.2, 489.7], "schritte": [
		{"sag": "Stirnlampe an. Und wo es niedrig wird: kriechen (C, Handy: Ducken).", "wer": "blinki"},
		{"ziel": "Kriech durch den Gang nach Westen – zur hellen Stelle", "bis": "ort:-881.6,494.6,1.2",
			"hinweise": [[25.0, "Zu niedrig zum Gehen: zweimal C (Handy: Ducken, dann Kriechen).", "blinki"]]},
		{"ziel": "Seitwärts durch den Spalt hinaus (Aktion)", "bis": "aktion:zwaengen",
			"hinweise": [[15.0, "Am Ende: Aktion = seitwärts durchzwängen.", "blinki"]]}]},
	{"id": "s05_nebel", "titel": "Draussen", "start": [-890.0, 493.0], "blick": [-905.0, 488.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "lampe6", "an": false},
			{"t": 0.0, "k": "setzen", "s": -890.0, "q": 493.0},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -895.0, "q": 490.0, "h": 1.5, "blick": [-889.6, 493.2, 1.2], "d": 6.0, "ziel": [-890.0, 493.0, 0.0], "groesse": 1.7},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Draussen. Und so still."},
			{"t": 2.6, "k": "sag", "wer": "blinki", "text": "Sonne, kein Wind, kein Netz. Perfektes Wetter, um verloren zu gehen."},
			{"t": 7.4, "k": "hufspuren"},
			{"t": 7.6, "k": "shot", "art": "nah", "s": -889.0, "q": 493.0, "h": 0.1, "r": 1.4, "d": 4.0},
			{"t": 7.8, "k": "sag", "wer": "blinki", "text": "Jemand war hier. Jemand mit vier Beinen und keiner Stirnlampe."}]},
		{"checkpoint": "absatz"},
		{"ziel": "Folge den Steinmannli dem Felsband entlang", "bis": "ort:-955.0,463.6,3.0",
			"hinweise": [[30.0, "Drei Steine und ein Zeiger. Der Zeiger zeigt, wohin es geht.", "blinki"]]}]},
	# ---- 2 the band «Der erste Blick» -------------------------------------------------------------------------------------------
	{"id": "s06_gabelung", "titel": "Welches Steinmannli?", "start": [-955.0, 463.6], "schritte": [
		{"checkpoint": "gabelung"},
		{"sag": "Drei Steinhaufen. Nur einer ist von ihm.", "wer": "figur"},
		{"ziel": "Welches Steinmannli ist vom {bezug}? Sieh sie dir an (Aktion)", "bis": "aktion:sm_a",
			"hinweise": [[20.0, "Tagebuchseite 1: drei Steine, und oben ein kleiner Zeiger.", "blinki"],
				[45.0, "Das vorne am Hang. Genau drei Steine, oben der längliche.", "blinki"]]},
		{"sag": "Drei Steine und ein Zeiger. Er zeigt das Band hinunter.", "wer": "figur"},
		{"ziel": "Weiter, wohin der Zeiger zeigt", "bis": "ort:-1020.0,432.0,3.0"}]},
	{"id": "s07_kanzel", "titel": "Der erste Blick", "start": [-1020.0, 432.0], "blick": [-1060.0, 420.0], "schritte": [
		{"checkpoint": "kanzel"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "setzen", "s": -1022.0, "q": 433.0},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [-1150.0, 470.0, 8.0], "d": 4.0},
			{"t": 0.4, "k": "sag", "wer": "figur", "text": "Maggie … schau dir das an."},
			{"t": 1.0, "k": "zeit", "h": 9.2},
			{"t": 4.2, "k": "shot", "art": "fix", "tal": [-1019.0, 438.0], "h": 3.2, "blick_tal": [-1180.0, 500.0, 12.0], "d": 9.0},
			{"t": 4.6, "k": "sag", "wer": "erzaehler", "text": "Unten ein grünes Tal. Dunkler Arvenwald, ein silberner Bach, Wasserfälle, eine Wiese voller Blumen. Kein Weg, kein Dach, kein Zaun."},
			{"t": 11.0, "k": "steinbock", "anker": "felsband_vorsprung"},
			{"t": 11.2, "k": "shot", "art": "fix", "tal": [-1024.0, 437.0], "h": 1.3, "blick_tal": [-1030.0, 446.0, 0.6], "d": 5.0},
			{"t": 11.6, "k": "sag", "wer": "erzaehler", "text": "Und da steht er. Weiss wie Schnee. Er rennt nicht weg."},
			{"t": 14.6, "k": "sag", "wer": "blinki", "text": "Ein weisser Steinbock. Wahrscheinlichkeit: sehr klein. Ich mache ein Foto, bevor er es sich anders überlegt."},
			{"t": 19.0, "k": "shot", "art": "fix", "tal": [-1020.0, 431.0], "h": 1.8, "blick_tal": [-1060.0, 440.0, 20.0], "d": 4.0},
			{"t": 23.0, "k": "musik", "z": "explore"}]},
		{"ziel": "Unter dem Steinmannli auf der Kanzel liegt etwas", "bis": "fund:seite2",
			"hinweise": [[25.0, "Die Dose unter dem Steinmannli, ganz vorne auf der Kanzel.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite2"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Ein Jahr nach {jahr}. Ich bin wieder hier. Ich habe niemandem davon erzählt, nicht einmal Toni hätte ich es erzählt, glaube ich."},
			{"t": 8.0, "k": "sag", "wer": "grossvater", "text": "Ein Ort, den keiner kennt, gehört den Tieren. Wenn ich ihn verrate, kommen Wege. Dann Bänke. Dann Leute. Dann gehen die Tiere. Also schweige ich – und schaue."},
			{"t": 17.5, "k": "tagebuch_weg"},
			{"t": 17.6, "k": "sag", "wer": "figur", "text": "Er hat es geheim gehalten. Nicht für sich. Für die Tiere."}]}]},
	{"id": "s08_stufen", "titel": "Die Stufe", "start": [-1030.0, 427.0], "schritte": [
		{"checkpoint": "stufen"},
		{"ziel": "Steig das Band hinunter bis zur hohen Felsstufe", "bis": "ort:-1040.6,421.0,1.4"},
		{"sag": "Zu hoch für Maggie.", "wer": "figur"},
		{"ziel": "Heb Maggie die hohe Stufe hinunter (Aktion)", "bis": "aktion:maggie_runter",
			"hinweise": [[20.0, "Ganz vorne an der Kante: Aktion = «Maggie hinunterheben».", "blinki"]]},
		{"ziel": "Spring selbst hinunter (Leertaste)", "bis": "ort:-1046.0,418.0,2.0"}]},
	{"id": "s09_gemsband", "titel": "Das Gemsband", "start": [-1052.0, 414.0], "blick": [-1068.0, 405.0], "schritte": [
		{"checkpoint": "gemsband"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "steinbock", "gehen": ["gemsband_a", "gemsband_b"], "von": "gemsband_a"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1054.0, 416.0], "h": 1.6, "blick_tal": [-1068.0, 405.0, 0.6], "d": 6.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Das Band ist abgebrochen. Der Steinbock wartet, bis man ihm folgt – dann geht er voraus, über ein schmales Gemsband."},
			{"t": 6.4, "k": "sag", "wer": "figur", "text": "Da? Das ist ja kaum breiter als mein Fuss."},
			{"t": 9.0, "k": "sag", "wer": "blinki", "text": "Steinböcke haben vier Füsse. Du hast zwei und mich. Ich helfe beim Zuschauen."}]},
		{"ziel": "Lass Maggie die Spur des Steinbocks suchen (Aktion – oder als Maggie: C schnüffeln)", "bis": "aktion:spur",
			"hinweise": [[20.0, "Nah am Bruch: Aktion = «Maggie, such die Spur!».", "blinki"]]},
		{"ziel": "Folge der Spur – über die Lücke springen (Leertaste)", "bis": "ort:-1078.0,400.0,2.4", "weg_bruch": true,
			"hinweise": [[25.0, "Langsam an die Kante. Dann ein kleiner Sprung über die Lücke.", "blinki"]]},
		{"sag": "Geschafft. Und unten: Wald.", "wer": "figur"},
		{"ziel": "Hinunter zum Wald", "bis": "ort:-1095.0,392.0,4.0", "hoehe_tol": 4.0}]},   # (on the steep way down: any height)
	# ---- 3 the forest «Die alten Arven» ---------------------------------------------------------------------------------------
	{"id": "s10_urwald", "titel": "Die alten Arven", "start": [-1095.0, 392.0], "blick": [-1125.0, 405.0], "schritte": [
		{"checkpoint": "wald"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1102.0, 395.0], "h": 2.2, "blick_tal": [-1150.0, 440.0, 4.0], "d": 8.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Moos wie ein Teppich. Stämme wie Brücken. Arven, älter als jede Karte."},
			{"t": 5.0, "k": "sag", "wer": "blinki", "text": "Lautstärke: null Komma nichts. Ich flüstere ab jetzt."}]},
		{"ziel": "Balanciere über den liegenden Stamm", "bis": "ort:-1132.2,403.0,1.8",
			"hinweise": [[25.0, "Am Stamm: Aktion = balancieren. Gegensteuern mit A / D.", "blinki"]]},
		{"ziel": "Finde die dickste Arve – miss sie mit «Baum umarmen» (Aktion)", "bis": "aktion:arve5", "fest_s": 150.0,
			"hinweise": [[25.0, "Seite 2, Rückseite: in der dicksten Arve. Umarme jede – zähl die Armlängen.", "blinki"],
				[60.0, "Bäume wachsen oben. Unten werden sie nur dicker. Ich habe das nachgeschlagen. Die Bäume nicht.", "blinki"],
				[90.0, "Die grosse Arve unten am Waldrand.", "blinki"]]},
		{"sag": "Vier Armlängen. Die dickste. Und auf meiner Augenhöhe … unter dem Moos: sein Zeichen!", "wer": "figur"},
		{"ziel": "Maggie, such unter den Wurzeln! (Aktion an der Arve)", "bis": "fund:seite3",
			"hinweise": [[20.0, "Maggie gräbt, wenn du sie lässt – Aktion an der Arve, oder steuere sie selbst.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite3"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Diese Arve war schon alt, als mein Grossvater geboren wurde. Der Tannenhäher pflanzt sie, ohne es zu wissen: er versteckt die Nüsschen und vergisst ein paar."},
			{"t": 9.0, "k": "sag", "wer": "grossvater", "text": "Hundert Jahre später steht ein Baum. Ich habe gelernt: die besten Dinge hier hat niemand geplant. Darum plane ich hier nichts."},
			{"t": 16.0, "k": "tagebuch_weg"}]}]},
	{"id": "s11_waldrand", "titel": "Am Waldrand", "start": [-1174.0, 474.0], "schritte": [
		{"ziel": "Weiter zum Waldrand", "bis": "ort:-1186.0,497.0,3.0",
			"hinweise": [[30.0, "Auf dem Moosblock kann man still sein und schauen – wenn du willst.", "blinki"]]},
		{"checkpoint": "waldrand"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "steinbock", "anker": "waldrand"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1184.0, 495.0], "h": 1.6, "blick_tal": [-1196.0, 492.0, 1.2], "d": 5.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Am Fels steht er wieder und schaut zurück. Als wollte er sagen: hier entlang."},
			{"t": 4.4, "k": "steinbock", "gehen": ["schlucht_oben"]}]}]},
	# ---- 4 the gorge «Wo das Wasser singt» ------------------------------------------------------------------------------------
	{"id": "s12_spalt", "titel": "Das Brett", "start": [-1188.0, 502.0], "blick": [-1192.0, 509.5], "schritte": [
		{"checkpoint": "spalt"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 12.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1189.6, 504.6], "h": 1.7, "blick_tal": [-1193.4, 511.0, 0.2], "d": 5.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Die Schlucht. Türkise Gumpen, Gischt, Moos. Um Mittag scheint die Sonne bis auf den Grund."},
			{"t": 4.6, "k": "sag", "wer": "figur", "text": "Ein Spalt. Und drüben liegt ein Brett – mit einem Seil dran."},
			{"t": 7.8, "k": "sag", "wer": "blinki", "text": "Anderthalb Meter. Für Maggie ein Hüpfer. Für das Brett: ein Problem."}]},
		{"ziel": "Maggie springt hinüber und holt das Brett am Seil (Aktion – oder als Maggie: springen, dann Aktion)", "bis": "aktion:brett", "punkt_schlucht": [3.2, 0.5],
			"hinweise": [[20.0, "Am Spalt: Aktion = «Maggie, hol das Seil!». Als Maggie: Leertaste über den Spalt, dann am Seil Aktion.", "blinki"]]},
		{"ziel": "Über das Brett", "bis": "ort:-1194.5,511.2,1.4"}]},
	{"id": "s13_steg", "titel": "Der Steg", "start": [-1194.5, 511.2], "schritte": [
		{"checkpoint": "steg"},
		{"sag": "Eine Gumpe von Wand zu Wand. Nur ein Brett an der Wand. Maggie traut sich nicht.", "wer": "figur"},
		{"ziel": "Nimm Maggie auf den Arm (Aktion)", "bis": "aktion:tragen"},
		{"ziel": "Trag Maggie über den Steg – langsam, im Gleichgewicht", "bis": "ort:-1198.0,516.6,1.4",
			"hinweise": [[25.0, "Am Brett: Aktion = balancieren. Gegensteuern mit A / D.", "blinki"]]}]},
	{"id": "s14_gumpe", "titel": "Helle Steine", "start": [-1198.0, 516.6], "schritte": [
		{"checkpoint": "gumpe"},
		{"film": [
			{"t": 0.0, "k": "absetzen"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1195.6, 516.6], "h": 2.0, "blick_tal": [-1197.3, 521.0, 0.0], "d": 4.0},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Seite 3, am Rand: nur auf die hellen Steine. Die dunklen sind grün und glatt."}]},
		{"ziel": "Über die Gumpe – nur auf die hellen Steine (Leertaste)", "bis": "ort:-1196.6,526.2,1.6",
			"hinweise": [[25.0, "Hell, hell, hell, hell. Die dunklen sind voller Algen.", "blinki"]]},
		{"abzeichen": "trockene_pfoten", "wenn": "nicht:nass_schlucht"}]},
	{"id": "s15_fall1", "titel": "Der Erste Fall", "start": [-1196.6, 526.2], "schritte": [
		{"checkpoint": "fall1"},
		{"sag": "Der Erste Fall. Kein Weg daneben – nur das Band an der Felsrippe.", "wer": "figur"},
		{"ziel": "Steig an der Felsrippe neben dem Fall hinauf", "bis": "ort:-1211.2,553.6,2.0", "weg_schlucht": [21.0, 49.0],
			"hinweise": [[25.0, "Links, das schmale Band an der Wand. Immer an der Wand bleiben.", "blinki"]]},
		{"sag": "Oben. Und Maggie – natürlich schon da.", "wer": "figur"},
		{"ziel": "Weiter die Schlucht hinauf", "bis": "ort:-1232.2,595.7,2.4",
			"hinweise": [[40.0, "Wer hoch in der Wand einen warmen Fleck sucht: Wärmebild. Nur zum Schauen.", "blinki"]]}]},
	{"id": "s16_vorhang", "titel": "Der Vorhang", "start": [-1232.2, 595.7], "schritte": [
		{"checkpoint": "fall2"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1233.0, 598.0], "h": 1.4, "blick_tal": [-1242.6, 619.5, 6.0], "d": 4.0},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Kein Weg links. Kein Weg rechts."},
			{"t": 2.6, "k": "steinbock", "gehen": ["schlucht_oben", "im_fall"], "von": "schlucht_oben"},
			{"t": 2.8, "k": "sag", "wer": "erzaehler", "text": "Da kommt der Steinbock über die nassen Felsen herunter – und verschwindet im Wasserfall."},
			{"t": 7.4, "k": "steinbock", "anker": "ueber_fall"},
			{"t": 7.6, "k": "shot", "art": "fix", "tal": [-1233.0, 598.0], "h": 1.5, "blick_tal": [-1246.0, 627.0, 20.0], "d": 4.0},
			{"t": 7.8, "k": "sag", "wer": "erzaehler", "text": "Drei Sekunden später steht er oben am Rand, tropfnass, und schaut herunter."},
			{"t": 11.4, "k": "sag", "wer": "blinki", "text": "Er hat es uns vorgemacht. Ich mache es nicht nach. Ich bin nicht wasserdicht. Ich bin im Rucksack."},
			{"t": 15.6, "k": "steinbock_weg"},
			{"t": 15.6, "k": "musik", "z": "explore"}]},
		{"ziel": "Wo ist der Vorhang dünn? Das Wärmebild zeigt den Hohlraum (Aktion) – dann geduckt hindurch", "bis": "ort:-1241.6,619.6,1.0", "weg_schlucht": [103.0, 124.0],
			"hinweise": [[20.0, "Im Wärmebild: der dunkle, kühle Streifen. Dort ist hinter dem Wasser Luft.", "blinki"],
				[50.0, "Das Band rechts hinauf, ganz am Ende ducken und an der Wand entlang hinter das Wasser.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "waerme6", "an": false},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1243.4, 618.0], "h": 1.0, "blick_tal": [-1241.6, 619.7, 0.6], "d": 3.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Hinter dem Wasser: eine trockene Nische. Ein Steinmannli, das seit Jahren kein Mensch gesehen hat."}]},
		{"ziel": "In der Nische liegt eine Dose", "bis": "fund:seite4"},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite4"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Hinter dem Wasser ist es so laut, dass man nichts mehr denkt. Hier sitze ich manchmal eine Stunde. Ich habe an Toni gedacht."},
			{"t": 8.6, "k": "sag", "wer": "grossvater", "text": "Ich hätte ihm dieses Tal so gern gezeigt. Aber ein Versprechen ist ein Versprechen – und ein Geheimnis ist ein Geheimnis. Ich glaube, er hätte es verstanden. Ich hoffe es."},
			{"t": 18.4, "k": "tagebuch_weg"}]},
		{"abzeichen": "hinter_dem_vorhang", "wenn": "nicht:nass_vorhang"},
		{"ziel": "Durch die Rinne neben der Astleiter hinauf auf die Talstufe", "bis": "ort:-1252.2,640.4,2.6", "weg_schlucht": [125.9, 146.0],
			"hinweise": [[25.0, "Links in der Rinne hinauf – die Äste an der Wand hat der {bezug} gebaut.", "blinki"]]}]},
	# ---- 5 the meadow «Der Rastplatz» ----------------------------------------------------------------------------------------
	{"id": "s17_wiese", "titel": "Die Alpwiese", "start": [-1252.2, 640.4], "blick": [-1290.0, 700.0], "schritte": [
		{"checkpoint": "wiese"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 15.0},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1254.0, 644.0], "h": 3.0, "blick_tal": [-1330.0, 760.0, 6.0], "d": 9.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Eine Wiese, die noch nie gemäht wurde. Murmeltiere. Gämsen ganz nah. Hinten der Talschluss, ein dünner Wasserfall aus grosser Höhe."},
			{"t": 7.6, "k": "sag", "wer": "blinki", "text": "Ich schlage eine Pause vor. Und dann die Skizze von Seite 4."}]},
		{"ziel": "Such den Platz, an dem die Skizze passt (Aktion: Skizze hochhalten)", "bis": "aktion:skizze", "fest_s": 120.0,
			"hinweise": [[25.0, "Der Wasserfall genau zwischen zwei Zacken – und links vorne ein grosser Block.", "blinki"],
				[60.0, "Maggie riecht etwas. Alten Rauch. Folg ihr.", "blinki"]]},
		{"sag": "Hier passt es! Und der Block da vorne – darunter ist etwas.", "wer": "figur"},
		{"ziel": "Zum Block mit dem Überhang", "bis": "ort:-1314.0,708.0,2.2"}]},
	{"id": "s18_rastplatz", "titel": "Der Rastplatz", "start": [-1314.0, 708.0], "schritte": [
		{"checkpoint": "rastplatz"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1312.0, 712.0], "h": 1.6, "blick_tal": [-1318.2, 704.8, 0.8], "d": 6.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Ein Feuerring, lange kalt. Ein Blechbecher an einem Haken. Eine Steinbank. Kerben im Fels – ein Strich für jedes Jahr."},
			{"t": 6.6, "k": "steinbock", "anker": "rastplatz", "liegt": true},
			{"t": 6.8, "k": "sag", "wer": "blinki", "text": "Fünfzehn Meter. Er liegt im Gras und käut wieder. Bitte jetzt niemand rennen."}]},
		{"ziel": "Unter dem Überhang: die letzte Dose", "bis": "fund:seite5"},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite5"},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "«Wer das hier liest, hat meine Karte, meine Steinmannli und meine Dose gefunden. Dann bist es du, {name}.»"},
			{"t": 6.0, "k": "sag", "wer": "grossvater", "text": "Ich habe dieses Tal nie jemandem gezeigt. Nicht, weil ich es für mich wollte – sondern weil es niemandem gehört."},
			{"t": 12.0, "k": "sag", "wer": "grossvater", "text": "Ich habe hier nie etwas mitgenommen: keinen Kristall, keine Blume, keinen Stein. Nur Bilder im Kopf. Mach es auch so. Schau, so lange du willst. Und dann geh leise wieder."},
			{"t": 22.0, "k": "sag", "wer": "grossvater", "text": "Am Ende des Tals habe ich etwas gefunden, das ich nicht verstehe. Vielleicht verstehst du es. Geh hin, wenn die Sonne den Riedspitz berührt."},
			{"t": 30.0, "k": "tagebuch_weg"}]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.8, "k": "farbe", "art": "alt"},
			{"t": 0.8, "k": "person", "id": "gv", "s": -1319.4, "q": 707.2, "blick": [-1330.0, 712.0], "jacke": [0.55, 0.32, 0.18],
				"look": {"kopf": "hut", "pack": true, "hose": [0.32, 0.3, 0.26], "umbrella": false, "lamp": ""}},
			{"t": 0.8, "k": "steinbock", "anker": "rastplatz", "jung": true},
			{"t": 0.8, "k": "shot", "art": "fix", "tal": [-1312.0, 712.0], "h": 1.6, "blick_tal": [-1324.0, 709.0, 0.9], "d": 12.0},
			{"t": 1.2, "k": "sag", "wer": "erzaehler", "text": "Vor vielen Jahren. Der {bezug} als junger Mann, ein Stück Käse, die Bank."},
			{"t": 5.0, "k": "sag", "wer": "erzaehler", "text": "Zwanzig Meter weiter steht ein junger weisser Steinbock. Er macht kein Foto. Er schaut nur."},
			{"t": 11.6, "k": "blende", "s": 1.6},
			{"t": 12.4, "k": "farbe", "art": ""},
			{"t": 12.4, "k": "person_weg", "id": "gv"},
			{"t": 12.4, "k": "steinbock", "anker": "rastplatz", "liegt": true}]},
		{"ziel": "Setz dich auf die Steinbank (Aktion)", "bis": "aktion:bank",
			"hinweise": [[20.0, "Die Steinbank am Feuerring: Aktion = sitzen. Maggie legt sich hin.", "blinki"]]}]},
	# ---- 6 the valley head «Das neue Zeichen» -----------------------------------------------------------------------------------
	{"id": "s19_talende", "titel": "Das Talende", "start": [-1340.0, 765.0], "blick": [-1386.0, 828.0], "schritte": [
		{"checkpoint": "talende"},
		{"sag": "Am Ende des Tals. Wenn die Sonne den Riedspitz berührt.", "wer": "figur"},
		{"ziel": "Über den Blockschutt zum letzten Steinmannli vor der Wand", "bis": "ort:-1398.0,838.0,2.4",
			"hinweise": [[30.0, "Das Steinmannli vor der hellen Kalkwand, am Seeli.", "blinki"]]},
		{"ziel": "Warte hier, bis die Sonne den Riedspitz berührt (Aktion)", "bis": "aktion:sonne", "punkt": [-1398.0, 838.0],
			"hinweise": [[25.0, "Aktion = warten. Die Zeit läuft schneller.", "blinki"]]}]},
	{"id": "s20_zeichen", "titel": "Das neue Zeichen", "start": [-1398.0, 838.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "warten_aus"},
			{"t": 0.0, "k": "setzen", "s": -1398.0, "q": 840.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1394.0, 832.0], "h": 1.6, "blick_tal": [-1404.0, 878.0, 8.0], "d": 8.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Das letzte Licht streift flach über die Wand."},
			{"t": 1.0, "k": "zeichen", "s": 7.0},
			{"t": 4.4, "k": "sag", "wer": "erzaehler", "text": "Und Linien erscheinen, die vorher niemand gesehen hat. Ein Kreis, drei Punkte, ein Strich nach oben."},
			{"t": 9.0, "k": "sag", "wer": "figur", "text": "Das ist nicht von ihm."},
			{"t": 11.0, "k": "shot", "art": "fix", "tal": [-1401.0, 866.0], "h": 1.6, "blick_tal": [-1401.4, 877.6, 1.8], "d": 4.0},
			{"t": 11.4, "k": "sag", "wer": "erzaehler", "text": "Daneben, klein, eine Kerbe: «G». Er war hier. Aber das Zeichen ist nicht von seiner Hand."},
			{"t": 15.6, "k": "sag", "wer": "blinki", "text": "Kein Treffer in meinen Daten. Kein Treffer im Internet. Kein Internet."},
			{"t": 19.6, "k": "steinbock", "gehen": ["wand_fuss", "wand_halb", "wand_weg"], "von": "wand_fuss"},
			{"t": 19.8, "k": "shot", "art": "fix", "tal": [-1396.0, 842.0], "h": 1.8, "blick_tal": [-1418.0, 874.0, 10.0], "d": 7.0},
			{"t": 20.0, "k": "sag", "wer": "erzaehler", "text": "Der Steinbock steigt über ein Band in der Wand hinauf. Auf halber Höhe bleibt er stehen, schaut zurück – und ist weg."},
			{"t": 27.0, "k": "zeit", "h": 20.25},
			{"t": 27.0, "k": "steinbock_weg"},
			{"t": 27.0, "k": "shot", "art": "fix", "tal": [-1384.0, 834.0], "h": 2.4, "blick_tal": [-1392.0, 842.0, 1.0], "d": 8.0},
			{"t": 27.2, "k": "sag", "wer": "erzaehler", "text": "Der {bezug} hatte recht. Manche Dinge versteht man nicht an einem Tag."},
			{"t": 32.0, "k": "tal_frei"},
			{"t": 32.2, "k": "ende", "text": "Ende von Kapitel 6 – Fortsetzung folgt."}]}]},
]
