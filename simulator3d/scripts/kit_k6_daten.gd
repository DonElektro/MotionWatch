extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 6 «Das versteckte Tal» (Entwurf 29.11.2026, Entscheide des Besitzers in
## AUFTEILUNG_K5_K6.md): am Morgen nach dem Sonnenaufgang führt hinten in der Kristallkluft (Tschingelspitz, Westflanke)
## ein enger Gang nach Westen in ein Tal, das auf keiner Karte steht. Die Figur und Maggie gehen allein (Lia wartet in der
## Kammer), ein ganzer Tag vom Morgennebel bis zur Dämmerung, sechs Abschnitte: Kammer und Spalt · Felsband · Urwald ·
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
const START := {"wetter": "fog", "stunde": 7.25}
const BODEN := "res://scripts/k6_boden.gd"

const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	var alt := rolle in ["enkelin", "enkel"]
	return {"bezug": "Grossvater" if alt else "Vater", "jahr": "1974" if alt else "2000",
		"lia_bezug": "Enkelin" if alt else "Tochter", "jahr_kurz": "74" if alt else "00"}


# =======================================================================================================================
# the ground (placeholder until the terrain of H6W): the path [x, z, floor y, half width, wall height]
# =======================================================================================================================
const TAL_WEG := [
	[-842.0, 490.0, 745.0, 3.0, 3.2], [-850.0, 490.0, 745.0, 3.0, 3.2], [-853.2, 490.5, 745.0, 2.6, 3.2],      # 1 the chamber
	[-854.5, 491.5, 744.8, 0.65, 2.4], [-866.0, 492.5, 742.0, 0.6, 2.4], [-878.0, 494.0, 739.0, 0.65, 2.4],      #   the passage
	[-886.0, 494.0, 737.0, 0.45, 2.4], [-892.0, 492.0, 735.0, 2.6, 18.0], [-905.0, 488.0, 733.0, 3.0, 22.0],     #   the ledge outside
	[-930.0, 478.0, 729.0, 3.0, 22.0], [-950.0, 470.0, 726.0, 5.0, 22.0], [-975.0, 458.0, 721.0, 3.0, 22.0],     # 2 the band
	[-1000.0, 445.0, 715.0, 3.5, 22.0], [-1024.0, 430.0, 710.0, 6.0, 22.0], [-1036.0, 424.0, 708.0, 3.0, 22.0],
	[-1036.8, 423.6, 706.6, 3.0, 22.0], [-1046.0, 419.0, 705.0, 3.0, 22.0], [-1046.8, 418.6, 703.2, 3.0, 22.0],  #   two steps (1.4, 1.8 m)
	[-1054.0, 415.0, 702.0, 1.2, 22.0], [-1061.0, 411.5, 701.0, 0.7, 22.0], [-1068.0, 408.0, 700.0, 1.2, 22.0],  #   the chamois band
	[-1078.0, 402.0, 698.0, 3.0, 22.0], [-1095.0, 392.0, 695.0, 8.0, 24.0],
	[-1110.0, 405.0, 692.0, 15.0, 26.0], [-1125.0, 425.0, 690.0, 22.0, 26.0], [-1150.0, 460.0, 688.0, 26.0, 26.0],   # 3 the forest
	[-1175.0, 490.0, 687.0, 20.0, 26.0], [-1190.0, 505.0, 687.0, 9.0, 24.0],
	[-1196.0, 518.0, 687.0, 5.0, 22.0], [-1204.0, 535.0, 687.0, 4.5, 22.0], [-1212.0, 552.0, 687.0, 4.0, 22.0],    # 4 the gorge
	[-1216.0, 566.0, 687.0, 4.0, 22.0], [-1218.0, 574.0, 687.0, 4.5, 22.0], [-1224.5, 575.5, 687.0, 4.0, 22.0],
	[-1225.0, 575.6, 692.0, 4.0, 20.0], [-1230.0, 590.0, 692.0, 4.0, 20.0], [-1234.0, 612.0, 692.0, 4.0, 20.0],
	[-1235.0, 615.8, 692.0, 4.0, 20.0], [-1235.4, 616.3, 699.0, 4.0, 16.0], [-1236.0, 622.0, 699.0, 5.0, 16.0],
	[-1245.0, 632.0, 700.0, 8.0, 18.0],
	[-1262.0, 655.0, 701.0, 28.0, 34.0], [-1290.0, 700.0, 702.0, 46.0, 38.0], [-1320.0, 740.0, 703.0, 40.0, 40.0],  # 5 the meadow
	[-1335.0, 760.0, 704.0, 24.0, 46.0],
	[-1355.0, 780.0, 705.0, 15.0, 60.0], [-1380.0, 805.0, 706.0, 12.0, 70.0], [-1392.0, 818.0, 706.0, 6.0, 70.0],  # 6 the valley head
]
# dips in the floor: [x, z, radius, depth] (the pools of the gorge, the gap in the chamois band, the gap of the gorge, the tarn)
const KERBEN := [
	[-1061.0, 411.5, 0.45, 6.0],
	[-1199.0, 526.0, 4.6, 0.7], [-1196.0, 526.0, 3.4, 0.7], [-1206.5, 541.0, 4.4, 0.9], [-1208.0, 541.0, 3.6, 0.9],
	[-1219.0, 556.6, 1.3, 4.5], [-1216.5, 556.6, 1.3, 4.5], [-1214.0, 556.6, 1.3, 4.5], [-1211.5, 556.6, 1.3, 4.5],
	[-1209.0, 556.6, 1.3, 4.5], [-1206.5, 556.6, 1.3, 4.5],
	[-1386.0, 814.0, 3.6, 0.8],
]
# the Bergtal ground is not drawn along the path inside its map: [x1, z1, x2, z2, half width]
const TAL_SCHNITT := [[-840.0, 490.0, -892.0, 493.0, 7.0], [-892.0, 492.0, -950.0, 470.0, 30.0], [-950.0, 470.0, -1026.0, 429.0, 34.0]]

# the anchors of the story (the same names as the terrain of H6W, AUFTEILUNG_K5_K6.md)
# the gap of the gorge: its line (Maggie jumps it, the board lies across it at «brett»)
const SPALT := {"von": Vector2(-1220.5, 556.6), "bis": Vector2(-1205.5, 556.6), "brett": Vector2(-1213.0, 556.6), "seil": Vector2(-1213.6, 558.6),
		"drueben": Vector2(-1213.4, 559.2), "hier": Vector2(-1213.0, 553.6)}
const ANKER := {"kammer": Vector2(-847.0, 490.0), "gang_ausgang": Vector2(-890.0, 492.5), "gabelung": Vector2(-950.0, 470.0),
	"kanzel": Vector2(-1024.0, 430.0), "gemsband": Vector2(-1061.0, 411.5), "wald_rand": Vector2(-1188.0, 503.0),
	"moosblock": Vector2(-1170.0, 470.0), "gumpe1": Vector2(-1199.0, 526.0), "steg": Vector2(-1206.5, 541.0),
	"spalt": Vector2(-1213.0, 556.5), "fall1": Vector2(-1222.0, 579.0), "fall2": Vector2(-1234.0, 614.2),
	"leiter": Vector2(-1235.0, 615.6), "skizzen_platz": Vector2(-1296.0, 716.0), "rastplatz": Vector2(-1312.0, 748.0),
	"talende_wand": Vector2(-1397.0, 823.0), "seeli_ende": Vector2(-1386.0, 814.0)}

# the 12 cairns of the {bezug} (three stones and a pointer): [x, z, the direction it points to (x, z)]
const STEINMANNLI := [
	[-893.0, 494.5, -905.0, 488.0], [-951.0, 466.5, -975.0, 458.0], [-1022.0, 427.0, -1036.0, 424.0], [-1070.0, 405.5, -1078.0, 402.0],
	[-1121.0, 430.0, -1150.0, 460.0], [-1180.0, 498.0, -1196.0, 518.0], [-1217.0, 570.0, -1224.0, 575.0], [-1234.8, 615.0, -1236.0, 622.0],
	[-1266.0, 660.0, -1290.0, 700.0], [-1300.0, 716.0, -1320.0, 740.0], [-1318.0, 752.0, -1335.0, 760.0], [-1383.0, 806.0, -1397.0, 823.0],
]

# =======================================================================================================================
# the course (s = x, q = z)
# =======================================================================================================================
const DINGE := [
	# 1 the chamber: the diary tin in a crevice of the passage (Maggie brings it), the smoky quartz (lamp only, a photo)
	{"id": "seite1", "art": "fund", "s": -863.0, "q": 493.0, "top": 0.2, "form": "dose", "versteckt": true},
	# 2 the band: the tin under the cairn on the pulpit
	{"id": "seite2", "art": "fund", "s": -1021.6, "q": 427.6, "top": 0.1, "form": "dose"},
	# 3 the forest: a fallen log (balance), a log to crawl under, the tin under the roots of the thickest stone pine
	{"id": "stamm1", "art": "balken", "s": -1112.0, "q": 408.0, "ls": 3.2, "lq": 0.22, "top": 0.55},
	{"id": "seite3", "art": "fund", "s": -1166.0, "q": 486.4, "top": 0.1, "form": "dose", "versteckt": true},
	# 4 the gorge: stepping stones over the first pool (light = dry, dark = slippery), the plank on the wall over the second pool,
	#   the board on the far side of the gap, the rock rib beside the first fall, the waterfall curtain, the ladder of branches
	{"id": "gumpe1", "art": "wasser", "s": -1199.0, "q": 526.0, "ls": 5.6, "lq": 3.2, "unsichtbar": true},
	{"id": "hell1", "art": "stein", "s": -1197.6, "q": 523.0, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "dunkel1", "art": "stein", "s": -1199.8, "q": 524.0, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "hell2", "art": "stein", "s": -1198.4, "q": 525.2, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "dunkel2", "art": "stein", "s": -1197.0, "q": 526.6, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "hell3", "art": "stein", "s": -1199.2, "q": 527.4, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "dunkel3", "art": "stein", "s": -1201.4, "q": 527.0, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "hell4", "art": "stein", "s": -1200.0, "q": 528.7, "ls": 0.32, "lq": 0.32, "top": 0.05},
	{"id": "gumpe2", "art": "wasser", "s": -1206.5, "q": 541.0, "ls": 5.4, "lq": 3.2, "unsichtbar": true},
	{"id": "steg", "art": "balken", "s": -1209.8, "q": 541.0, "ls": 0.2, "lq": 3.0, "top": 0.25, "boden_bei": [-1209.6, 536.6]},
	{"id": "spalt", "art": "spalt", "s": -1213.0, "q": 556.6, "ls": 7.0, "lq": 1.3},
	{"id": "rippe1", "art": "block", "s": -1219.6, "q": 575.0, "ls": 0.9, "lq": 1.4, "top": 1.6, "kante": true, "boden_bei": [-1217.8, 575.0]},
	{"id": "rippe2", "art": "block", "s": -1221.5, "q": 575.2, "ls": 0.9, "lq": 1.4, "top": 3.2, "kante": true, "boden_bei": [-1217.8, 575.0]},
	{"id": "rippe3", "art": "block", "s": -1223.4, "q": 575.4, "ls": 0.9, "lq": 1.4, "top": 4.7, "kante": true, "boden_bei": [-1217.8, 575.0]},
	{"id": "fall1", "art": "fall", "s": -1222.5, "q": 579.2, "top": 5.0, "breite": 1.6},
	{"id": "fall2", "art": "fall", "s": -1233.6, "q": 614.0, "top": 7.0, "breite": 3.6},
	{"id": "seite4", "art": "fund", "s": -1233.0, "q": 615.6, "top": 0.4, "form": "dose"},
	{"id": "astleiter", "art": "leiter", "s": -1235.0, "q": 615.75, "top": 7.0, "unsichtbar": true, "wand_richtung": [0.0, 1.0]},
	# 5 the meadow: the last page at the resting place (shown after the sketch)
	{"id": "seite5", "art": "fund", "s": -1312.4, "q": 748.6, "top": 0.5, "form": "dose", "versteckt": true},
]

const AKTIONEN := [
	# 1 the chamber
	{"id": "waerme", "art": "waerme", "s": -850.0, "q": 490.0, "r": 4.5, "prompt": "Wärmebild ein / aus"},
	{"id": "ir", "art": "ir", "s": -850.0, "q": 490.0, "r": 4.5, "bedingung": "ir"},
	{"id": "riss_links", "art": "riss", "s": -852.4, "q": 491.5, "r": 0.9, "prompt": "Diesen Riss nehmen"},
	{"id": "riss_mitte", "art": "riss", "s": -852.4, "q": 490.0, "r": 0.8, "prompt": "Diesen Riss nehmen"},
	{"id": "riss_rechts", "art": "riss", "s": -852.4, "q": 488.5, "r": 0.9, "prompt": "Diesen Riss nehmen"},
	{"id": "maggie_vor", "art": "maggie_such", "s": -853.0, "q": 491.5, "r": 1.6, "ding": "seite1", "ziel": [-863.0, 493.0],
		"prompt": "Maggie, such!", "bedingung": "riss"},
	{"id": "lampe", "art": "lampe", "s": -854.0, "q": 491.5, "r": 1.5, "prompt": "Stirnlampe ein / aus", "bedingung": "seite1"},
	{"id": "zwaengen", "art": "zwaengen", "s": -885.4, "q": 494.0, "r": 1.0, "prompt": "Seitwärts durchzwängen", "einmal": true},
	# 2 the band
	{"id": "sm_a", "art": "steinmann", "s": -951.0, "q": 466.5, "r": 1.6, "prompt": "Steinmannli ansehen"},
	{"id": "sm_b", "art": "steinmann", "s": -948.0, "q": 473.5, "r": 1.6, "prompt": "Steinmannli ansehen"},
	{"id": "sm_c", "art": "steinmann", "s": -953.0, "q": 472.5, "r": 1.6, "prompt": "Steinmannli ansehen"},
	{"id": "seite2_nehmen", "art": "fund", "s": -1022.0, "q": 428.0, "r": 1.4, "ding": "seite2"},
	{"id": "maggie_runter", "art": "maggie_reichen", "s": -1046.0, "q": 419.0, "r": 1.6, "nach": [-1048.4, 417.8], "prompt": "Maggie hinunterheben", "einmal": true},
	{"id": "spur", "art": "spur", "s": -1053.0, "q": 415.5, "r": 2.0, "nach": [-1068.0, 408.0], "prompt": "Maggie, such die Spur!", "einmal": true},
	# 3 the forest
	{"id": "stamm1_bal", "art": "balance", "s": -1108.6, "q": 408.0, "r": 1.2, "ding": "stamm1"},
	{"id": "arve1", "art": "umarmen", "s": -1132.0, "q": 432.0, "r": 1.9, "prompt": "Baum umarmen"},
	{"id": "arve2", "art": "umarmen", "s": -1146.0, "q": 448.0, "r": 2.0, "prompt": "Baum umarmen"},
	{"id": "arve3", "art": "umarmen", "s": -1141.0, "q": 470.0, "r": 2.0, "prompt": "Baum umarmen"},
	{"id": "arve4", "art": "umarmen", "s": -1158.0, "q": 472.0, "r": 2.1, "prompt": "Baum umarmen"},
	{"id": "arve5", "art": "umarmen", "s": -1166.0, "q": 484.0, "r": 2.2, "prompt": "Baum umarmen"},
	{"id": "maggie_grab", "art": "maggie_such", "s": -1165.0, "q": 485.0, "r": 2.6, "ding": "seite3", "ziel": [-1166.0, 486.4],
		"prompt": "Maggie, such!", "bedingung": "arve5"},
	{"id": "beobachten", "art": "beobachten", "s": -1170.0, "q": 470.0, "r": 2.2, "prompt": "Still sein und schauen", "einmal": true},
	# 4 the gorge
	{"id": "tragen", "art": "tragen", "s": -1209.0, "q": 536.8, "r": 1.6, "prompt": "Maggie auf den Arm nehmen", "bedingung": "tragen"},
	{"id": "steg_bal", "art": "balance", "s": -1209.8, "q": 537.6, "r": 1.1, "ding": "steg", "bedingung": "steg"},
	{"id": "seil_holen", "art": "seil_beissen", "s": -1213.0, "q": 554.2, "r": 2.0, "prompt": "Maggie, hol das Seil!", "einmal": true},
	{"id": "rippe1_hoch", "art": "kante", "s": -1218.6, "q": 575.0, "r": 1.2, "ding": "rippe1"},
	{"id": "rippe2_hoch", "art": "kante", "s": -1220.6, "q": 575.2, "r": 1.2, "ding": "rippe2"},
	{"id": "rippe3_hoch", "art": "kante", "s": -1222.5, "q": 575.4, "r": 1.2, "ding": "rippe3"},
	{"id": "waerme2", "art": "waerme", "s": -1233.0, "q": 609.0, "r": 4.0, "prompt": "Wärmebild ein / aus"},
	{"id": "seite4_nehmen", "art": "fund", "s": -1233.2, "q": 615.4, "r": 1.2, "ding": "seite4"},
	{"id": "leiter", "art": "leiter", "s": -1235.0, "q": 615.3, "r": 1.0, "ding": "astleiter", "oben": [-1235.4, 617.4]},
	{"id": "rufen", "art": "rufen", "s": -1228.0, "q": 584.0, "r": 3.0, "prompt": "Laut rufen"},
	# 5 the meadow
	{"id": "skizze", "art": "skizze", "s": -1290.0, "q": 705.0, "r": 40.0, "prompt": "Skizze hochhalten", "bedingung": "skizze"},
	{"id": "seite5_nehmen", "art": "fund", "s": -1311.8, "q": 748.0, "r": 1.5, "ding": "seite5"},
	{"id": "bank", "art": "bank", "s": -1311.0, "q": 746.6, "r": 1.4, "prompt": "Auf die Steinbank sitzen", "einmal": true, "bedingung": "seite5"},
	# 6 the valley head
	{"id": "warten", "art": "warten", "s": -1383.0, "q": 807.4, "r": 1.6, "prompt": "Warten, bis die Sonne den Riedspitz berührt", "bedingung": "warten"},
	{"id": "wand", "art": "wand", "s": -1393.5, "q": 820.0, "r": 2.6, "prompt": "Die Wand untersuchen", "bedingung": "warten"},
]

const WEG := [[-850.0, 490.0], [-905.0, 488.0], [-1024.0, 430.0], [-1095.0, 392.0], [-1190.0, 505.0], [-1252.0, 640.0], [-1335.0, 760.0], [-1390.0, 815.0]]
const WEG_BREITE := 3.0
const WEGE := {}

const CHECKPOINTS := {"start": [-848.0, 490.0], "gang": [-856.0, 491.6], "absatz": [-894.0, 492.4], "gabelung": [-946.0, 471.5],
		"kanzel": [-1020.0, 432.0], "stufen": [-1040.0, 422.0], "gemsband": [-1052.0, 415.8], "wald": [-1100.0, 396.0],
		"waldrand": [-1186.0, 500.0], "gumpe": [-1196.0, 520.0], "steg": [-1207.0, 535.6], "spalt": [-1211.6, 551.6],
		"fall1": [-1216.5, 573.5], "fall2": [-1232.0, 606.0], "wiese": [-1250.0, 638.0], "rastplatz": [-1308.0, 744.0],
		"talende": [-1360.0, 786.0]}

# the camera stays inside the chamber and under the roof of the passage (like the hut of Kapitel 1)
const DECKEN := [{"s": -848.0, "q": 490.0, "ls": 5.4, "lq": 2.9, "unten": 2.9, "oben": 2.9, "trenn": 9.0},
		{"s": -870.0, "q": 493.0, "ls": 16.0, "lq": 1.4, "unten": 1.25, "oben": 1.25, "trenn": 9.0}]
# the passage: where it is low (crawl), [x from, x to]
const KRIECHEN := [[-861.0, -865.0], [-873.0, -877.5]]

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
	["rauchquarz", -869.5, 493.4, "kristall", "Rauchquarz", "Eine Druse mit Rauchquarz. Sie bleibt, wo sie ist. Wir nehmen nur das Bild mit.", "lampe", 1.4],
	["kanzel_klamm", -1060.0, 398.0, "aussicht", "Gemsband-Kanzel", "Da unten die Klamm. Da kommt niemand herein. Darum ist das Tal leer.", "", 2.5],
	["arvenzapfen", -1138.0, 452.0, "gegenstand", "Arvenzapfen mit Tannenhäher-Loch", "Der Tannenhäher war schneller.", "", 1.6],
	["maus_vorrat", -1153.0, 440.0, "gegenstand", "Vorratskammer einer Maus", "Arvennüsschen, ordentlich gestapelt. Ordentlicher als mein Speicher.", "", 1.6],
	["moosblock", -1170.0, 470.0, "aussicht", "Moosblock", "Die Lichtung unter dem Moosblock. Ein guter Platz zum Schauen.", "", 2.4],
	["steg_brett", -1214.0, 559.8, "gegenstand", "Steg-Brett mit Seil", "Das Brett des {bezug}s. Das Seil hat er selbst geknüpft.", "", 1.8],
	["bergkristall", -1228.6, 595.0, "kristall", "Bergkristall", "Eine Kristallader. Sie glitzert nur, wenn die Sonne in die Schlucht scheint.", "sonne", 1.6],
	["ammonit", -1345.0, 700.0, "fossil", "Ammonit", "Ein Ammonit im Kalk. Hier war einmal Meer.", "", 1.6],
	["seelilien", -1286.0, 682.0, "fossil", "Seelilien-Stielglieder", "Kleine Steinscheiben im Bachkies: Seelilien. Noch mehr Meer.", "", 1.5],
	["becher", -1312.0, 747.2, "gegenstand", "Blechbecher", "Sein Becher. Am Haken, wo er ihn hingehängt hat.", "", 1.6],
	["kerben", -1313.4, 749.2, "gegenstand", "Kerben im Fels", "Dreiundzwanzig Striche. Dreiundzwanzig Sommer.", "", 1.6],
	["talschluss", -1372.0, 790.0, "aussicht", "Talschluss", "Das ganze Tal im Abendlicht. Kein Weg, kein Dach, kein Zaun.", "", 2.5],
	["fluorit", -1374.0, 800.0, "kristall", "Fluorit", "Ein grüner Fluorit im Blockschutt. Schön. Und er bleibt hier.", "", 1.5],
]

# the animal album (a photo with the animal in the picture counts): [id, kind, name, x, z, behaviour, from which scene]
const TIERE := [
	["steinbock", "ibex", "Steinbock (weiss)", 0.0, 0.0, "steinbock", ""],
	["gaemse", "chamois", "Gämse", -1066.0, 380.0, "grasen", "s07_kanzel"],
	["murmeltier", "marmot", "Murmeltier", -1092.0, 384.0, "sitzen", "s07_kanzel"],
	["steinadler", "adler", "Steinadler", -1050.0, 400.0, "kreisen", "s07_kanzel"],
	["tannenhaeher", "haeher", "Tannenhäher", -1136.0, 446.0, "huepfen", "s10_urwald"],
	["rothirsch", "deer", "Rothirsch", -1178.0, 458.0, "beobachten", "s10_urwald"],
	["fuchs", "fox", "Fuchs", -1181.0, 462.0, "beobachten", "s10_urwald"],
	["wasseramsel", "amsel", "Wasseramsel", -1201.0, 531.0, "huepfen", "s12_gumpe"],
	["luchs", "lynx", "Luchs", -1226.0, 602.0, "luchs", "s15_fall1"],
	["bartgeier", "geier", "Bartgeier", -1300.0, 690.0, "kreisen", "s17_wiese"],
	["wolf", "wolf", "Wolf", -1270.0, 760.0, "wolf", "s17_wiese"],
	["schneehase", "hare", "Schneehase", -1370.0, 795.0, "sitzen", "s19_talende"],
]

# the hour of the day in every scene (it runs on slowly between): a whole day, the morning fog to the dusk
const ZEITEN := {"s01_kluft": 7.25, "s02_risse": 7.4, "s03_maggie": 7.5, "s04_gang": 7.6, "s05_nebel": 8.3, "s06_gabelung": 8.6,
		"s07_kanzel": 9.2, "s08_stufen": 9.4, "s09_gemsband": 9.6, "s10_urwald": 10.3, "s11_waldrand": 11.3, "s12_gumpe": 12.0,
		"s13_steg": 12.3, "s14_spalt": 12.6, "s15_fall1": 12.9, "s16_vorhang": 13.4, "s17_wiese": 15.0, "s18_rastplatz": 16.0,
		"s19_talende": 19.0, "s20_zeichen": 19.8}

const STEINBOCK := {"farbe": [0.95, 0.94, 0.9]}
const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": ""}}

# =======================================================================================================================
# the 20 scenes
# =======================================================================================================================
const SZENEN := [
	# ---- 1 the chamber and the passage «Der Spalt» ------------------------------------------------------------------------
	{"id": "s01_kluft", "titel": "Die Kluft", "start": [-848.0, 490.0], "blick": [-853.0, 490.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 7.25},
			{"t": 0.0, "k": "nebel6", "an": false},
			{"t": 0.0, "k": "person_k6", "id": "lia", "s": -845.2, "q": 491.4, "blick": [-848.0, 490.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -843.2, "q": 488.6, "h": 1.6, "blick": [-848.0, 490.6, 1.0], "d": 8.0, "ziel": [-846.0, 490.6, 0.0], "groesse": 1.7},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Der Morgen nach dem Sonnenaufgang. Die Kristallkluft. Das Versprechen ist eingelöst."},
			{"t": 4.2, "k": "sag", "wer": "lia", "text": "Da hinten zieht es. Spürst du das?"},
			{"t": 7.0, "k": "sag", "wer": "blinki", "text": "Luftzug, 3 Grad kälter. Hinter dieser Wand ist kein Berg. Da ist … draussen."},
			{"t": 11.0, "k": "sag", "wer": "lia", "text": "Geh du. Es ist die Karte von deinem {bezug}. Ich bleibe hier – und diesmal warte ich wirklich."},
			{"t": 16.4, "k": "sag", "wer": "figur", "text": "Und wenn ich nicht zurückkomme?"},
			{"t": 19.0, "k": "sag", "wer": "lia", "text": "Dann komme ich dich holen. Zu langsam bist du ja."},
			{"t": 22.0, "k": "musik", "z": "explore"}]},
		{"checkpoint": "start"}]},
	{"id": "s02_risse", "titel": "Der Luftzug", "start": [-848.0, 490.0], "schritte": [
		{"sag": "Drei Risse, alle gleich dunkel. Aber nur einer führt irgendwohin.", "wer": "figur"},
		{"ziel": "Welcher Riss ist der Gang? Wärmebild und IR-Licht von MoveEye helfen (Aktion)", "bis": "aktion:riss_links",
			"hinweise": [[20.0, "Kalte Luft ist im Wärmebild blau. Und der {bezug} hat immer ein Zeichen hinterlassen – im IR-Licht.", "blinki"],
				[45.0, "Der linke Riss. Blau im Wärmebild, und darüber zwei Linien und ein Kreuz.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "waerme6", "an": false},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -849.4, "q": 492.2, "h": 1.4, "blick": [-852.8, 491.5, 1.2], "d": 5.0},
			{"t": 0.2, "k": "sag", "wer": "figur", "text": "Der hier. Kalte Luft – und sein Zeichen."},
			{"t": 3.0, "k": "sag", "wer": "blinki", "text": "Breite: vierzig Zentimeter. Für dich knapp. Für Maggie: eine Autobahn."}]}]},
	{"id": "s03_maggie", "titel": "Maggie zuerst", "start": [-851.0, 491.0], "schritte": [
		{"checkpoint": "gang"},
		{"ziel": "Maggie zuerst: schick sie in den Riss (Aktion) – oder steuere sie selbst (H / Pfote)", "bis": "fund:seite1",
			"hinweise": [[20.0, "Am Riss: Aktion = «Maggie, such!». Oder Taste H (Handy: Pfote) – dann steuerst du Maggie selbst.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "shot", "art": "fix", "s": -850.0, "q": 489.2, "h": 1.2, "blick": [-852.6, 491.2, 0.4], "d": 4.0},
			{"t": 0.2, "k": "sag", "wer": "maggie", "text": "Wuff!"},
			{"t": 1.4, "k": "sag", "wer": "figur", "text": "Eine Blechdose! Gut gemacht, Maggie."},
			{"t": 3.6, "k": "tagebuch", "id": "seite1"},
			{"t": 4.0, "k": "sag", "wer": "grossvater", "text": "{jahr}. Als ich die Kluft verschlossen habe, hat die Kerze geflackert. Luft, die von hinten kommt, kommt von irgendwo."},
			{"t": 11.0, "k": "sag", "wer": "grossvater", "text": "Was ich gefunden habe, schreibe ich nicht auf. Ich zeichne nur mein Zeichen – und Steinmannli, wie nur ich sie baue: drei Steine, und oben ein kleiner Zeiger."},
			{"t": 20.0, "k": "tagebuch_weg"}]}]},
	{"id": "s04_gang", "titel": "Der Gang", "start": [-854.0, 491.5], "blick": [-866.0, 492.5], "schritte": [
		{"sag": "Stirnlampe an. Und wo es niedrig wird: kriechen (C, Handy: Ducken).", "wer": "blinki"},
		{"ziel": "Kriech durch den Gang nach Westen – zur hellen Stelle", "bis": "ort:-884.6,494.0,1.4",
			"hinweise": [[25.0, "Zu niedrig zum Gehen: zweimal C (Handy: Ducken, dann Kriechen).", "blinki"]]},
		{"ziel": "Seitwärts durch den Spalt hinaus (Aktion)", "bis": "aktion:zwaengen",
			"hinweise": [[15.0, "Am Ende: Aktion = seitwärts durchzwängen.", "blinki"]]}]},
	{"id": "s05_nebel", "titel": "Nebel", "start": [-891.0, 492.6], "blick": [-905.0, 488.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "nebel6", "an": true},
			{"t": 0.0, "k": "lampe6", "an": false},
			{"t": 0.0, "k": "setzen", "s": -891.0, "q": 492.6},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -895.5, "q": 490.0, "h": 1.5, "blick": [-890.6, 492.8, 1.2], "d": 6.0, "ziel": [-891.0, 492.6, 0.0], "groesse": 1.7},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Ich sehe gar nichts."},
			{"t": 2.6, "k": "sag", "wer": "blinki", "text": "Luftfeuchtigkeit 100 Prozent. Prognose: in 20 Minuten Sicht. Bis dahin: ich sehe auch nichts."},
			{"t": 7.4, "k": "hufspuren"},
			{"t": 7.6, "k": "shot", "art": "nah", "s": -893.6, "q": 493.6, "h": 0.1, "r": 1.4, "d": 4.0},
			{"t": 7.8, "k": "sag", "wer": "blinki", "text": "Jemand war hier. Jemand mit vier Beinen und keiner Stirnlampe."}]},
		{"checkpoint": "absatz"},
		{"ziel": "Folge den Steinmannli dem Felsband entlang", "bis": "ort:-944.0,472.5,3.0",
			"hinweise": [[30.0, "Drei Steine und ein Zeiger. Der Zeiger zeigt, wohin es geht.", "blinki"]]}]},
	# ---- 2 the band «Der erste Blick» -------------------------------------------------------------------------------------------
	{"id": "s06_gabelung", "titel": "Welches Steinmannli?", "start": [-944.0, 472.5], "schritte": [
		{"checkpoint": "gabelung"},
		{"sag": "Drei Steinhaufen. Nur einer ist von ihm.", "wer": "figur"},
		{"ziel": "Welches Steinmannli ist vom {bezug}? Sieh sie dir an (Aktion)", "bis": "aktion:sm_a",
			"hinweise": [[20.0, "Tagebuchseite 1: drei Steine, und oben ein kleiner Zeiger.", "blinki"],
				[45.0, "Das links am Hang. Genau drei Steine, oben der längliche.", "blinki"]]},
		{"sag": "Drei Steine und ein Zeiger. Er zeigt das Band hinunter.", "wer": "figur"},
		{"ziel": "Weiter, wohin der Zeiger zeigt", "bis": "ort:-1018.0,433.0,3.0"}]},
	{"id": "s07_kanzel", "titel": "Der erste Blick", "start": [-1018.0, 433.0], "blick": [-1060.0, 420.0], "schritte": [
		{"checkpoint": "kanzel"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "setzen", "s": -1020.0, "q": 432.0},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [-1120.0, 440.0, -6.0], "d": 4.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Dann reisst der Nebel auf."},
			{"t": 1.0, "k": "nebel6", "an": false, "s": 6.0},
			{"t": 1.0, "k": "zeit", "h": 9.2},
			{"t": 4.2, "k": "shot", "art": "establish", "s": -1022.0, "q": 434.0, "h": 6.0, "blick": [-1180.0, 520.0, -10.0], "d": 9.0},
			{"t": 4.6, "k": "sag", "wer": "erzaehler", "text": "Unten ein grünes Tal. Dunkler Arvenwald, ein silberner Bach, Wasserfälle, eine Wiese voller Blumen. Kein Weg, kein Dach, kein Zaun."},
			{"t": 11.0, "k": "steinbock", "tal": [-1030.0, 440.0], "blick_tal": [-1022.0, 432.0]},
			{"t": 11.2, "k": "shot", "art": "fix", "tal": [-1023.0, 436.0], "h": 1.3, "blick_tal": [-1030.0, 440.0, 0.9], "d": 5.0},
			{"t": 11.4, "k": "musik", "z": "entdeckung"},
			{"t": 11.6, "k": "sag", "wer": "erzaehler", "text": "Und da steht er. Weiss wie Schnee. Er rennt nicht weg."},
			{"t": 14.6, "k": "sag", "wer": "blinki", "text": "Ein weisser Steinbock. Wahrscheinlichkeit: sehr klein. Ich mache ein Foto, bevor er es sich anders überlegt."},
			{"t": 19.0, "k": "bartgeier"},
			{"t": 19.0, "k": "shot", "art": "fix", "tal": [-1018.0, 431.0], "h": 1.8, "blick_tal": [-1040.0, 424.0, 3.0], "d": 4.0},
			{"t": 23.0, "k": "musik", "z": "explore"}]},
		{"ziel": "Unter dem Steinmannli auf der Kanzel liegt etwas", "bis": "fund:seite2",
			"hinweise": [[25.0, "Die Dose unter dem Steinmannli, ganz vorne auf der Kanzel.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite2"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Ein Jahr nach {jahr}. Ich bin wieder hier. Ich habe niemandem davon erzählt, nicht einmal Toni hätte ich es erzählt, glaube ich."},
			{"t": 8.0, "k": "sag", "wer": "grossvater", "text": "Ein Ort, den keiner kennt, gehört den Tieren. Wenn ich ihn verrate, kommen Wege. Dann Bänke. Dann Leute. Dann gehen die Tiere. Also schweige ich – und schaue."},
			{"t": 17.5, "k": "tagebuch_weg"},
			{"t": 17.6, "k": "sag", "wer": "figur", "text": "Er hat es geheim gehalten. Nicht für sich. Für die Tiere."}]}]},
	{"id": "s08_stufen", "titel": "Die Stufen", "start": [-1030.0, 427.0], "schritte": [
		{"checkpoint": "stufen"},
		{"ziel": "Steig das Band hinunter – über die Felsstufen", "bis": "ort:-1043.0,420.5,1.6",
			"hinweise": [[25.0, "Die erste Stufe: Leertaste, ein kleiner Sprung hinunter.", "blinki"]]},
		{"sag": "Die nächste ist zu hoch für Maggie.", "wer": "figur"},
		{"ziel": "Heb Maggie die hohe Stufe hinunter (Aktion)", "bis": "aktion:maggie_runter",
			"hinweise": [[20.0, "Ganz vorne an der Kante: Aktion = «Maggie hinunterheben».", "blinki"]]},
		{"ziel": "Spring selbst hinunter", "bis": "ort:-1050.0,417.0,1.8"}]},
	{"id": "s09_gemsband", "titel": "Das Gemsband", "start": [-1050.0, 417.0], "blick": [-1068.0, 408.0], "schritte": [
		{"checkpoint": "gemsband"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "steinbock", "tal": [-1056.0, 413.8], "nach_tal": [-1072.0, 405.0], "blick_tal": [-1072.0, 405.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1049.0, 419.0], "h": 1.6, "blick_tal": [-1062.0, 411.0, 0.6], "d": 6.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Das Band ist abgebrochen. Der Steinbock wartet, bis man ihm folgt – dann geht er voraus, über ein schmales Gemsband."},
			{"t": 6.4, "k": "sag", "wer": "figur", "text": "Da? Das ist ja kaum breiter als mein Fuss."},
			{"t": 9.0, "k": "sag", "wer": "blinki", "text": "Steinböcke haben vier Füsse. Du hast zwei und mich. Ich helfe beim Zuschauen."}]},
		{"ziel": "Lass Maggie die Spur des Steinbocks suchen (Aktion – oder als Maggie: C schnüffeln)", "bis": "aktion:spur",
			"hinweise": [[20.0, "Nah am Band: Aktion = «Maggie, such die Spur!».", "blinki"]]},
		{"ziel": "Folge der Spur über das Gemsband – ganz ruhig (Leertaste über die Lücke)", "bis": "ort:-1074.0,404.6,2.0",
			"hinweise": [[25.0, "Langsam gehen. Die Lücke in der Mitte: ein kleiner Sprung.", "blinki"]]},
		{"sag": "Geschafft. Und unten: Wald.", "wer": "figur"},
		{"ziel": "Hinunter zum Wald", "bis": "ort:-1100.0,396.0,4.0"}]},
	# ---- 3 the forest «Die alten Arven» ---------------------------------------------------------------------------------------
	{"id": "s10_urwald", "titel": "Die alten Arven", "start": [-1100.0, 396.0], "blick": [-1125.0, 425.0], "schritte": [
		{"checkpoint": "wald"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1104.0, 400.0], "h": 2.2, "blick_tal": [-1150.0, 460.0, 6.0], "d": 8.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Moos wie ein Teppich. Stämme wie Brücken. Arven, älter als jede Karte."},
			{"t": 5.0, "k": "sag", "wer": "blinki", "text": "Lautstärke: null Komma nichts. Ich flüstere ab jetzt."}]},
		{"ziel": "Balanciere über den liegenden Stamm", "bis": "ort:-1117.0,409.0,2.4",
			"hinweise": [[25.0, "Am Stamm: Aktion = balancieren. Gegensteuern mit A / D.", "blinki"]]},
		{"ziel": "Finde die dickste Arve – miss sie mit «Baum umarmen» (Aktion)", "bis": "aktion:arve5",
			"hinweise": [[25.0, "Seite 2, Rückseite: in der dicksten Arve. Umarme jede – zähl die Armlängen.", "blinki"],
				[60.0, "Bäume wachsen oben. Unten werden sie nur dicker. Ich habe das nachgeschlagen. Die Bäume nicht.", "blinki"],
				[90.0, "Die grosse Arve am Waldrand, mit dem Blitz-Riss.", "blinki"]]},
		{"sag": "Vier Armlängen. Die dickste. Und auf meiner Augenhöhe … unter dem Moos: sein Zeichen!", "wer": "figur"},
		{"ziel": "Maggie, such unter den Wurzeln! (Aktion an der Arve)", "bis": "fund:seite3",
			"hinweise": [[20.0, "Maggie gräbt, wenn du sie lässt – Aktion an der Arve, oder steuere sie selbst.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite3"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Diese Arve war schon alt, als mein Grossvater geboren wurde. Der Tannenhäher pflanzt sie, ohne es zu wissen: er versteckt die Nüsschen und vergisst ein paar."},
			{"t": 9.0, "k": "sag", "wer": "grossvater", "text": "Hundert Jahre später steht ein Baum. Ich habe gelernt: die besten Dinge hier hat niemand geplant. Darum plane ich hier nichts."},
			{"t": 16.0, "k": "tagebuch_weg"}]}]},
	{"id": "s11_waldrand", "titel": "Am Waldrand", "start": [-1168.0, 482.0], "schritte": [
		{"ziel": "Weiter zum Waldrand", "bis": "ort:-1186.0,500.0,3.0",
			"hinweise": [[30.0, "Auf dem Moosblock kann man still sein und schauen – wenn du willst.", "blinki"]]},
		{"checkpoint": "waldrand"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "steinbock", "tal": [-1197.0, 513.0], "blick_tal": [-1186.0, 500.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1184.0, 497.0], "h": 1.6, "blick_tal": [-1197.0, 513.0, 1.2], "d": 5.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Am Fels steht er wieder und schaut zurück. Als wollte er sagen: hier entlang."},
			{"t": 4.4, "k": "steinbock_weg", "nach_tal": [-1206.0, 540.0]}]}]},
	# ---- 4 the gorge «Wo das Wasser singt» ------------------------------------------------------------------------------------
	{"id": "s12_gumpe", "titel": "Helle Steine", "start": [-1194.0, 516.0], "blick": [-1199.0, 526.0], "schritte": [
		{"checkpoint": "gumpe"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 12.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1193.0, 515.0], "h": 2.2, "blick_tal": [-1199.0, 527.0, 0.0], "d": 5.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Die Schlucht. Türkise Gumpen, Gischt, Moos. Um Mittag scheint die Sonne bis auf den Grund."},
			{"t": 4.6, "k": "sag", "wer": "figur", "text": "Seite 3, am Rand: nur auf die hellen Steine. Die dunklen sind grün und glatt."}]},
		{"ziel": "Über die Gumpe – nur auf die hellen Steine (Leertaste)", "bis": "ort:-1201.0,531.4,1.8",
			"hinweise": [[25.0, "Hell, hell, hell, hell. Die dunklen sind voller Algen.", "blinki"]]}]},
	{"id": "s13_steg", "titel": "Der Steg", "start": [-1203.0, 534.0], "schritte": [
		{"checkpoint": "steg"},
		{"sag": "Ein Brett an der Wand. Maggie traut sich nicht.", "wer": "figur"},
		{"ziel": "Nimm Maggie auf den Arm (Aktion)", "bis": "aktion:tragen"},
		{"ziel": "Trag Maggie über den Steg – langsam, im Gleichgewicht", "bis": "ort:-1209.4,545.4,1.6",
			"hinweise": [[25.0, "Am Brett: Aktion = balancieren. Gegensteuern mit A / D.", "blinki"]]}]},
	{"id": "s14_spalt", "titel": "Das Brett", "start": [-1210.0, 550.0], "schritte": [
		{"checkpoint": "spalt"},
		{"film": [
			{"t": 0.0, "k": "absetzen"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1209.0, 549.0], "h": 1.7, "blick_tal": [-1214.0, 560.0, 0.2], "d": 5.0},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Ein Spalt. Und drüben liegt ein Brett – mit einem Seil dran."},
			{"t": 3.6, "k": "sag", "wer": "blinki", "text": "Anderthalb Meter. Für Maggie ein Hüpfer. Für das Brett: ein Problem."}]},
		{"ziel": "Maggie springt hinüber und holt das Brett am Seil (Aktion – oder als Maggie: springen, dann G / Aktion)", "bis": "aktion:brett",
			"hinweise": [[20.0, "Am Spalt: Aktion = «Maggie, hol das Seil!». Als Maggie: Leertaste über den Spalt, dann am Seil Aktion.", "blinki"]]},
		{"ziel": "Über das Brett", "bis": "ort:-1215.5,564.0,1.8"}]},
	{"id": "s15_fall1", "titel": "Der Erste Fall", "start": [-1215.5, 566.0], "schritte": [
		{"checkpoint": "fall1"},
		{"sag": "Der Erste Fall. Kein Weg daneben – nur die Felsrippe.", "wer": "figur"},
		{"ziel": "Klettere die Felsrippe neben dem Fall hinauf (Aktion an jeder Kante)", "bis": "ort:-1227.0,577.0,1.8",
			"hinweise": [[25.0, "An der Kante: Aktion = hochklettern. Drei Stufen.", "blinki"]]},
		{"sag": "Oben. Und Maggie – natürlich schon da.", "wer": "figur"},
		{"ziel": "Weiter die Schlucht hinauf", "bis": "ort:-1232.0,606.0,2.0",
			"hinweise": [[40.0, "Wer hoch in der Wand einen warmen Fleck sucht: Wärmebild. Nur zum Schauen.", "blinki"]]}]},
	{"id": "s16_vorhang", "titel": "Der Vorhang", "start": [-1232.0, 606.0], "schritte": [
		{"checkpoint": "fall2"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1231.0, 603.0], "h": 1.4, "blick_tal": [-1234.0, 614.0, 3.0], "d": 4.0},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Kein Weg links. Kein Weg rechts."},
			{"t": 2.6, "k": "steinbock", "tal": [-1236.6, 612.0], "nach_tal": [-1235.0, 614.4], "blick_tal": [-1235.0, 620.0]},
			{"t": 2.8, "k": "sag", "wer": "erzaehler", "text": "Da kommt der Steinbock über die nassen Felsen herunter – und verschwindet im Wasserfall."},
			{"t": 7.4, "k": "steinbock", "tal": [-1236.0, 621.0], "blick_tal": [-1233.0, 610.0]},
			{"t": 7.6, "k": "shot", "art": "fix", "tal": [-1231.6, 606.0], "h": 1.5, "blick_tal": [-1236.0, 621.0, 7.5], "d": 4.0},
			{"t": 7.8, "k": "sag", "wer": "erzaehler", "text": "Drei Sekunden später steht er oben am Rand, tropfnass, und schaut herunter."},
			{"t": 11.4, "k": "sag", "wer": "blinki", "text": "Er hat es uns vorgemacht. Ich mache es nicht nach. Ich bin nicht wasserdicht. Ich bin im Rucksack."},
			{"t": 15.6, "k": "steinbock_weg", "nach_tal": [-1246.0, 634.0]},
			{"t": 15.6, "k": "musik", "z": "explore"}]},
		{"ziel": "Wo ist der Vorhang dünn? Das Wärmebild zeigt den Hohlraum (Aktion), dann hindurch", "bis": "ort:-1233.4,615.6,0.9",
			"hinweise": [[20.0, "Im Wärmebild: der dunkle, kühle Streifen. Dort ist hinter dem Wasser Luft.", "blinki"],
				[50.0, "Ganz links, an der Wand entlang. Ducken.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "waerme6", "an": false},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1232.2, 615.4], "h": 1.0, "blick_tal": [-1234.4, 615.6, 0.9], "d": 3.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Hinter dem Wasser: eine trockene Nische. Ein Steinmannli, das seit Jahren kein Mensch gesehen hat."}]},
		{"ziel": "In der Nische liegt eine Dose", "bis": "fund:seite4"},
		{"film": [
			{"t": 0.0, "k": "tagebuch", "id": "seite4"},
			{"t": 0.3, "k": "sag", "wer": "grossvater", "text": "Hinter dem Wasser ist es so laut, dass man nichts mehr denkt. Hier sitze ich manchmal eine Stunde. Ich habe an Toni gedacht."},
			{"t": 8.6, "k": "sag", "wer": "grossvater", "text": "Ich hätte ihm dieses Tal so gern gezeigt. Aber ein Versprechen ist ein Versprechen – und ein Geheimnis ist ein Geheimnis. Ich glaube, er hätte es verstanden. Ich hoffe es."},
			{"t": 18.4, "k": "tagebuch_weg"}]},
		{"abzeichen": "hinter_dem_vorhang", "wenn": "nicht:nass_vorhang"},
		{"ziel": "Die Leiter aus Ästen hinauf (Aktion)", "bis": "ort:-1236.0,621.0,2.0",
			"hinweise": [[25.0, "Die Äste an der Wand: Aktion = Leiter.", "blinki"]]},
		{"abzeichen": "trockene_pfoten", "wenn": "nicht:nass_schlucht"}]},
	# ---- 5 the meadow «Der Rastplatz» ----------------------------------------------------------------------------------------
	{"id": "s17_wiese", "titel": "Die Alpwiese", "start": [-1240.0, 627.0], "blick": [-1290.0, 700.0], "schritte": [
		{"checkpoint": "wiese"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 15.0},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1246.0, 636.0], "h": 3.0, "blick_tal": [-1330.0, 760.0, 6.0], "d": 9.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Eine Wiese, die noch nie gemäht wurde. Murmeltiere. Gämsen ganz nah. Hinten der Talschluss, ein dünner Wasserfall aus grosser Höhe."},
			{"t": 7.6, "k": "sag", "wer": "blinki", "text": "Ich schlage eine Pause vor. Und dann die Skizze von Seite 4."}]},
		{"ziel": "Such den Platz, an dem die Skizze passt (Aktion: Skizze hochhalten)", "bis": "aktion:skizze",
			"hinweise": [[25.0, "Der Wasserfall genau zwischen zwei Zacken – und links vorne ein grosser Block.", "blinki"],
				[60.0, "Maggie riecht etwas. Alten Rauch. Folg ihr.", "blinki"]]},
		{"sag": "Hier passt es! Und der Block da vorne – darunter ist etwas.", "wer": "figur"},
		{"ziel": "Zum Block mit dem Überhang", "bis": "ort:-1310.0,746.0,2.0"}]},
	{"id": "s18_rastplatz", "titel": "Der Rastplatz", "start": [-1309.0, 745.0], "schritte": [
		{"checkpoint": "rastplatz"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1306.6, 743.0], "h": 1.5, "blick_tal": [-1312.4, 748.6, 0.8], "d": 6.0},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Ein Feuerring, lange kalt. Ein Blechbecher an einem Haken. Eine Steinbank. Kerben im Fels – ein Strich für jedes Jahr."},
			{"t": 6.6, "k": "steinbock", "tal": [-1322.0, 744.0], "blick_tal": [-1310.0, 746.0], "liegt": true},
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
			{"t": 0.8, "k": "person", "id": "gv", "s": -1311.0, "q": 747.0, "blick": [-1322.0, 744.0], "jacke": [0.55, 0.32, 0.18],
				"look": {"kopf": "hut", "pack": true, "hose": [0.32, 0.3, 0.26], "umbrella": false, "lamp": ""}},
			{"t": 0.8, "k": "steinbock", "tal": [-1330.0, 742.0], "blick_tal": [-1311.0, 747.0], "jung": true},
			{"t": 0.8, "k": "shot", "art": "fix", "tal": [-1306.0, 750.0], "h": 1.6, "blick_tal": [-1318.0, 745.0, 0.9], "d": 12.0},
			{"t": 1.2, "k": "sag", "wer": "erzaehler", "text": "Vor vielen Jahren. Der {bezug} als junger Mann, ein Stück Käse, die Bank."},
			{"t": 5.0, "k": "sag", "wer": "erzaehler", "text": "Zwanzig Meter weiter steht ein junger weisser Steinbock. Er macht kein Foto. Er schaut nur."},
			{"t": 11.6, "k": "blende", "s": 1.6},
			{"t": 12.4, "k": "farbe", "art": ""},
			{"t": 12.4, "k": "person_weg", "id": "gv"},
			{"t": 12.4, "k": "steinbock", "tal": [-1322.0, 744.0], "blick_tal": [-1310.0, 746.0], "liegt": true}]},
		{"ziel": "Setz dich auf die Steinbank (Aktion)", "bis": "aktion:bank",
			"hinweise": [[20.0, "Die Steinbank am Feuerring: Aktion = sitzen. Maggie legt sich hin.", "blinki"]]}]},
	# ---- 6 the valley head «Das neue Zeichen» -----------------------------------------------------------------------------------
	{"id": "s19_talende", "titel": "Das Talende", "start": [-1340.0, 765.0], "blick": [-1383.0, 806.0], "schritte": [
		{"checkpoint": "talende"},
		{"sag": "Am Ende des Tals. Wenn die Sonne den Riedspitz berührt.", "wer": "figur"},
		{"ziel": "Über den Blockschutt zum letzten Steinmannli vor der Wand", "bis": "ort:-1383.0,807.4,2.0",
			"hinweise": [[30.0, "Das Steinmannli vor der hellen Kalkwand.", "blinki"]]},
		{"ziel": "Warte am Steinmannli, bis die Sonne den Riedspitz berührt (Aktion)", "bis": "aktion:sonne",
			"hinweise": [[25.0, "Aktion am Steinmannli = warten. Die Zeit läuft schneller.", "blinki"]]}]},
	{"id": "s20_zeichen", "titel": "Das neue Zeichen", "start": [-1383.0, 807.4], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "warten_aus"},
			{"t": 0.0, "k": "setzen", "s": -1385.0, "q": 811.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1378.0, 806.0], "h": 1.6, "blick_tal": [-1397.0, 823.0, 6.0], "d": 8.0},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Das letzte Licht streift flach über die Wand."},
			{"t": 1.0, "k": "zeichen", "s": 7.0},
			{"t": 4.4, "k": "sag", "wer": "erzaehler", "text": "Und Linien erscheinen, die vorher niemand gesehen hat. Ein Kreis, drei Punkte, ein Strich nach oben."},
			{"t": 9.0, "k": "sag", "wer": "figur", "text": "Das ist nicht von ihm."},
			{"t": 11.0, "k": "shot", "art": "fix", "tal": [-1392.0, 818.6], "h": 1.3, "blick_tal": [-1396.6, 822.6, 1.6], "d": 4.0},
			{"t": 11.4, "k": "sag", "wer": "erzaehler", "text": "Daneben, klein, eine Kerbe: «G». Er war hier. Aber das Zeichen ist nicht von seiner Hand."},
			{"t": 15.6, "k": "sag", "wer": "blinki", "text": "Kein Treffer in meinen Daten. Kein Treffer im Internet. Kein Internet."},
			{"t": 19.6, "k": "steinbock", "tal": [-1393.0, 824.0], "nach_tal": [-1402.0, 834.0], "steigen": 18.0, "blick_tal": [-1402.0, 834.0]},
			{"t": 19.8, "k": "shot", "art": "fix", "tal": [-1380.0, 808.0], "h": 1.8, "blick_tal": [-1398.0, 830.0, 10.0], "d": 7.0},
			{"t": 20.0, "k": "sag", "wer": "erzaehler", "text": "Der Steinbock steigt über ein Band in der Wand hinauf. Auf halber Höhe bleibt er stehen, schaut zurück – und ist weg."},
			{"t": 27.0, "k": "zeit", "h": 20.25},
			{"t": 27.0, "k": "shot", "art": "fix", "tal": [-1374.0, 801.0], "h": 2.4, "blick_tal": [-1388.0, 815.0, 1.4], "d": 8.0},
			{"t": 27.2, "k": "sag", "wer": "erzaehler", "text": "Der {bezug} hatte recht. Manche Dinge versteht man nicht an einem Tag."},
			{"t": 32.0, "k": "tal_frei"},
			{"t": 32.2, "k": "ende", "text": "Ende von Kapitel 6 – Fortsetzung folgt."}]}]},
]
