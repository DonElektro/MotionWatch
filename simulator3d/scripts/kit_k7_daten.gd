extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 7 «Das Tal der drei Steine» (22.12.2026, Ablauf-Plan Kapitel7_Ablauf_Plan.png): am Morgen
## nach dem fremden Zeichen kommt Lia durch den Gang nach, und der weisse Steinbock zeigt den Spalt hinter der Wand. Zu dritt
## durch ein verwinkeltes, moosiges Tal, von 9:42 bis zum Abend am Rastplatz. Ruhig; die grosse Szene kommt erst in Kapitel 8.
## Der {bezug} war NIE hier («Nein, nie»): keine Spur von ihm, er kommt nur in Gedanken vor. Das Zeichen (Kreis, drei Punkte,
## Strich) wird wiedererkannt, aber NICHT erklärt (Höhle, Kapitel 8). In keinem Menü (kit_abenteuer.gd KAPITEL_PROBE).
##
## Format wie kit_k6_daten.gd; [s, q] = Tal-Koordinaten [x, z]. Die Zahlen kommen aus den Ankern von kit_k7_orte.gd (H1).
## Für kit_k7.gd (H3):
##   Aktionen raeuberleiter → maggie_hinauf (Lia reicht sie herauf) → lia_hochziehen · ring_schauen · efeu ·
##     maggie_gang → bellen_folgen (kein Knopf, r 0: endet bei gang_aus) · zeichen_rast; «bedingung» "nach:<id>" = erst nach dieser
##   Filmschlüssel {"k": "lia7", "ort": "<anker>"} setzt Lia · FOTOS wie Kapitel 6 (Aktion «Fotografieren»), dabei kit.funde[id] = true
##     setzen: das Abzeichen «nur_geschaut» zählt FUNDE_ALLE · ZEITEN = Stunde je Szene (die Filme springen mit «zeit»)

const KAPITEL := 7
const TITEL := "Das Tal der drei Steine"
const ENDE := "Ende von Kapitel 7 – Fortsetzung folgt."
const ACHSE := [Vector2(0.0, 0.0), Vector2(1.0, 0.0)]
const LAGER := Vector2(-760.0, 540.0)
const START := {"wetter": "clear", "stunde": 9.7}
const DATUM := {"year": 2026, "month": 6, "day": 16}      # early summer
const BODEN := "res://scripts/k7_boden.gd"
const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	return preload("res://scripts/kit_k6_daten.gd").bezug(rolle)


# =======================================================================================================================
# the course
# =======================================================================================================================
const DINGE := [
	# 3 the ford: five stones 1.7 m apart, the water between them (kit_k7_orte.gd: water 678.28, tops 678.52)
	{"id": "stein1", "art": "stein", "s": -1621.10, "q": 708.30, "ls": 0.55, "lq": 0.55, "top": 0.64, "boden_bei": [-1621.10, 708.30]},
	{"id": "stein2", "art": "stein", "s": -1622.10, "q": 707.00, "ls": 0.55, "lq": 0.55, "top": 0.60, "boden_bei": [-1622.10, 707.00]},
	{"id": "stein3", "art": "stein", "s": -1623.10, "q": 705.60, "ls": 0.55, "lq": 0.55, "top": 0.58, "boden_bei": [-1623.10, 705.60]},
	{"id": "stein4", "art": "stein", "s": -1624.05, "q": 704.20, "ls": 0.55, "lq": 0.55, "top": 0.64, "boden_bei": [-1624.05, 704.20]},
	{"id": "stein5", "art": "stein", "s": -1624.90, "q": 702.70, "ls": 0.55, "lq": 0.55, "top": 0.35, "boden_bei": [-1624.90, 702.70]},
	{"id": "furt0", "art": "wasser", "s": -1617.0, "q": 701.0, "ls": 4.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt1", "art": "wasser", "s": -1618.0, "q": 702.0, "ls": 5.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt2", "art": "wasser", "s": -1619.0, "q": 703.0, "ls": 6.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt3", "art": "wasser", "s": -1619.5, "q": 704.0, "ls": 6.90, "lq": 0.51, "unsichtbar": true},
	{"id": "furt4", "art": "wasser", "s": -1621.0, "q": 705.0, "ls": 7.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt5", "art": "wasser", "s": -1622.0, "q": 706.0, "ls": 7.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt6", "art": "wasser", "s": -1623.0, "q": 707.0, "ls": 7.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt7", "art": "wasser", "s": -1624.0, "q": 708.0, "ls": 6.40, "lq": 0.51, "unsichtbar": true},
	{"id": "furt8", "art": "wasser", "s": -1625.5, "q": 709.0, "ls": 5.90, "lq": 0.51, "unsichtbar": true},
	{"id": "furt9", "art": "wasser", "s": -1626.5, "q": 710.0, "ls": 4.90, "lq": 0.51, "unsichtbar": true},
	# 4 the two edges of the upper way, 7 the three edges of the ledge (kit_k7_orte.gd KANTEN, all going +x)
	{"id": "band1_1", "art": "block", "s": -1525.2, "q": 587.25, "ls": 0.8, "lq": 2.75, "top": 1.22, "kante": true, "boden_bei": [-1527.5, 587.25]},
	{"id": "band1_2", "art": "block", "s": -1519.2, "q": 587.25, "ls": 0.8, "lq": 2.75, "top": 1.56, "kante": true, "boden_bei": [-1521.5, 587.25]},
	{"id": "band_1", "art": "block", "s": -1291.7, "q": 76.50, "ls": 0.8, "lq": 2.50, "top": 1.74, "kante": true, "boden_bei": [-1294.0, 76.50]},
	{"id": "band_2", "art": "block", "s": -1288.4, "q": 72.05, "ls": 0.8, "lq": 1.55, "top": 1.55, "kante": true, "boden_bei": [-1290.7, 72.05]},
	{"id": "band_3", "art": "block", "s": -1285.2, "q": 71.45, "ls": 0.8, "lq": 1.95, "top": 1.80, "kante": true, "boden_bei": [-1287.5, 71.45]},
]

const AKTIONEN := [
	# 2 the high step: Lia's hands, then Maggie, then Lia
	{"id": "raeuberleiter", "art": "raeuberleiter", "s": -1551.0, "q": 831.2, "r": 2.6, "prompt": "Räuberleiter mit Lia", "einmal": true},
	{"id": "maggie_hinauf", "art": "maggie_hinauf", "s": -1554.0, "q": 827.0, "r": 4.0, "prompt": "Maggie hinaufziehen", "einmal": true,
		"bedingung": "nach:raeuberleiter"},
	{"id": "lia_hochziehen", "art": "lia_hochziehen", "s": -1554.0, "q": 827.0, "r": 4.0, "prompt": "Lia die Hand geben", "einmal": true,
		"bedingung": "nach:maggie_hinauf"},
	# 4 / 7 the edges: only from below (zone)
	{"id": "band1_1_hoch", "art": "kante", "s": -1526.7, "q": 587.25, "r": 3.2, "ding": "band1_1", "zone": [-1527.7, -1526.0, 584.5, 590.0]},
	{"id": "band1_2_hoch", "art": "kante", "s": -1520.7, "q": 587.25, "r": 3.2, "ding": "band1_2", "zone": [-1521.7, -1520.0, 584.5, 590.0]},
	{"id": "band_1_hoch", "art": "kante", "s": -1293.2, "q": 76.50, "r": 3.2, "ding": "band_1", "zone": [-1294.2, -1292.5, 74.0, 79.0]},
	{"id": "band_2_hoch", "art": "kante", "s": -1289.9, "q": 72.05, "r": 3.2, "ding": "band_2", "zone": [-1290.9, -1289.2, 70.5, 73.6]},
	{"id": "band_3_hoch", "art": "kante", "s": -1286.7, "q": 71.45, "r": 3.2, "ding": "band_3", "zone": [-1287.7, -1286.0, 69.5, 73.4]},
	# 5 the ring stone and the hidden passage
	{"id": "ring_schauen", "art": "ring_schauen", "s": -1484.0, "q": 398.0, "r": 2.0, "prompt": "Durch den Ringstein schauen", "einmal": true},
	{"id": "efeu", "art": "efeu", "s": -1479.2, "q": 354.0, "r": 3.4, "prompt": "Efeu zur Seite schieben", "einmal": true,
		"bedingung": "nach:ring_schauen"},
	# 6 Maggie in the low passage; one follows her barking (ends at gang_aus, no button)
	{"id": "maggie_gang", "art": "maggie_gang", "s": -1380.6, "q": 245.6, "r": 2.6, "prompt": "Maggie, such!", "einmal": true},
	{"id": "bellen_folgen", "art": "bellen_folgen", "s": -1356.6, "q": 236.6, "r": 0.0, "bedingung": "nach:maggie_gang"},
	# 8 the resting place
	{"id": "zeichen_rast", "art": "zeichen_rast", "s": -1225.0, "q": 18.6, "r": 3.0, "prompt": "Den Felsen ansehen", "einmal": true},
]

const WEG_BREITE := 60.0                                   # no pulling back onto the way: the walls guide
const WEG := [[-1404.0, 884.0], [-1434.0, 925.2], [-1471.6, 884.4], [-1508.3, 920.5], [-1560.3, 922.2], [-1545.2, 874.8], [-1557.9, 821.5], [-1527.8, 773.2], [-1571.1, 753.7], [-1614.1, 717.4], [-1618.8, 666.4], [-1588.2, 621.1], [-1555.0, 600.0], [-1561.1, 558.7], [-1577.6, 506.5], [-1576.0, 453.4], [-1562.4, 410.2], [-1509.6, 413.7], [-1477.0, 370.8], [-1465.3, 317.3], [-1468.5, 272.5], [-1446.7, 245.2], [-1401.0, 218.4], [-1345.4, 205.8], [-1319.8, 161.8], [-1345.0, 113.9], [-1316.5, 67.5], [-1261.4, 70.0]]
const WEGE := {}

const CHECKPOINTS := {"start": [-1404.6, 886.5], "tal": [-1412.0, 916.0], "wiese": [-1543.0, 933.0], "stufe": [-1551.0, 831.2],
		"oben": [-1554.0, 827.0], "bach": [-1618.6, 711.3], "drueben": [-1625.9, 700.0], "gabel1": [-1541.0, 588.0], "mittag": [-1576.0, 448.0],
		"ring": [-1484.0, 398.0], "durchgang": [-1480.0, 333.0], "gang": [-1380.6, 245.6], "gang_aus": [-1342.0, 203.0], "band": [-1293.4, 76.5],
		"rast": [-1229.9, 36.7]}

# =======================================================================================================================
# who speaks, badges, finds
# =======================================================================================================================
const SPRECHER := {"erzaehler": ["", Color(0.92, 0.94, 0.97)], "figur": ["{name}", Color(1.0, 0.86, 0.55)],
		"lia": ["Lia", Color(1.0, 0.6, 0.55)], "blinki": ["Blinki", Color(0.55, 0.9, 1.0)], "maggie": ["Maggie", Color(1.0, 0.8, 0.4)]}

const ABZEICHEN := {
	"dreierseilschaft": ["Dreierseilschaft", "Zu dritt über die hohe Stufe. Niemand blieb unten."],
	"stein_zu_stein": ["Von Stein zu Stein", "Trocken über den Bach gekommen."],
	"gute_ohren": ["Gute Ohren", "Maggies Bellen bis zum versteckten Durchgang gefolgt."],
	"nur_geschaut": ["Nur geschaut", "Alle sechs Nischen gefunden, alles fotografiert, nichts mitgenommen."],
}

# the six side places: photographed, never taken
const FUNDE_ALLE := ["nische1", "nische2", "nische3", "nische4", "nische5", "nische6"]
const FUNDE := {
	"nische1": ["Die Kristallnische", "Blaugrüne Kristalle, still in ihrer Ecke."],
	"nische2": ["Die Ammonitenwand", "Ein ganzer Fels voller Ammoniten."],
	"nische3": ["Die stille Quelle", "Wasser, das ohne einen Ton aus dem Moos kommt."],
	"nische4": ["Die hohle Arve", "Uralt, innen leer und trotzdem grün."],
	"nische5": ["Die Steingeissen", "Zwei Geissen und ein Kitz auf dem Felsband."],
	"nische6": ["Die alte Feuerstelle", "Eine niedrige Mauer und schwarze Steine aus uralter Zeit."],
}
# [id, x, z, kind, name, what Blinki says, condition, radius] like Kapitel 6
const FOTOS := [
	["nische1", -1445.0, 871.0, "kristall", "Die Kristallnische", "Kristalle. Niemand hat sie je gezählt. Ich habe angefangen und dann einfach geschaut.", "", 2.6],
	["nische2", -1504.0, 771.4, "fossil", "Die Ammonitenwand", "Ammoniten, dicht an dicht. Hier war Meer. Mein Wetterbericht ist etwas zu spät dran.", "", 2.6],
	["nische3", -1611.6, 583.4, "aussicht", "Die stille Quelle", "Wassertemperatur: fünf Grad. Lautstärke: null. Maggie prüft den Geschmack.", "", 2.6],
	["nische4", -1536.4, 424.0, "gegenstand", "Die hohle Arve", "Innen hohl, aussen grün. Geschätztes Alter: sehr. Genauer wird es nicht.", "", 2.6],
	["nische5", -1507.0, 317.2, "aussicht", "Die Steingeissen", "Zwei Steingeissen, ein Kitz. Bitte leise. Das Kitz übt noch.", "", 3.0],
	["nische6", -1295.6, 102.8, "gegenstand", "Die alte Feuerstelle", "Hier hat jemand Feuer gemacht. Vor so langer Zeit, dass mir dafür die Stellen fehlen.", "", 2.6],
]

# the hour of every scene: from the morning to the evening at the resting place
const ZEITEN := {"s01_spalt": 9.7, "s02_stufe": 10.6, "s03_steine": 11.3, "s04_gabelung": 12.0, "s05_ring": 14.0, "s06_maggie": 16.0,
		"s07_band": 17.8, "s08_rast": 19.4}
const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": ""}}

# =======================================================================================================================
# the 8 scenes (stations of the plan). Hints come late on purpose: the valley leads, the glowing point helps after standing long
# (kit_k7.gd). «ueber» = points on the long ways: progress starts the clock of the hints again
# =======================================================================================================================
const SZENEN := [
	# ---- 1 the gap in the morning ----------------------------------------------------------------------------------------
	{"id": "s01_spalt", "titel": "Der Spalt", "start": [-1404.6, 886.5], "blick": [-1406.5, 893.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "zeit", "h": 9.7},
			{"t": 0.0, "k": "lia7", "ort": "spalt_lia"},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 28.3},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Der nächste Morgen. Lia hat in der Kammer gewartet, bis es hell war. Dann ist sie durch den Gang nachgekommen."},
			{"t": 9.1, "k": "sag", "wer": "lia", "text": "Ich habe doch gesagt, ich komme dich holen."},
			{"t": 13.1, "k": "sag", "wer": "erzaehler", "text": "Vor der Wand mit dem Zeichen stand der weisse Steinbock. Er ging um eine Felskante – und war weg. Dahinter: ein Spalt."},
			{"t": 22.1, "k": "sag", "wer": "figur", "text": "Gestern habe ich hier nur Fels gesehen."},
			{"t": 25.8, "k": "sag", "wer": "blinki", "text": "Ich auch. Und ich bin eine Kamera."}]},
		{"checkpoint": "start"},
		{"ziel": "Durch den Spalt, dem Licht entgegen", "bis": "ort:-1408.0,912.5,2.6",
			"hinweise": [[70.0, "Vorne wird es heller. Das ist meistens ein gutes Zeichen.", "blinki"]]},
		{"film": [                                         # the first look into the valley: out of the dark, slowly up
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "reveal", "tal": [-1411.5, 915.0], "h": 0.9, "blick_tal": [-1440.0, 930.0, 3.2], "d": 6.0, "blende": 1.2},
			{"t": 2.4, "k": "sag", "wer": "lia", "text": "Da ist ja noch ein Tal."},
			{"t": 5.4, "k": "sag", "wer": "figur", "text": "Davon hat mein {bezug} nie etwas geschrieben."},
			{"t": 9.5, "k": "sag", "wer": "lia", "text": "Vielleicht hat er den Spalt nie gefunden."},
			{"t": 13.4, "k": "sag", "wer": "blinki", "text": "Auf meiner Karte ist hier nichts. Ich trage ein: «grün»."},
			{"t": 16.8, "k": "musik", "z": "explore"},
			{"t": 16.8, "k": "balken", "an": false}]},
		{"checkpoint": "tal"},
		{"ziel": "Ins Tal hinein", "bis": "ort:-1432.1,924.7,6.0", "hoehe_tol": 4.0, "hinweise": []},
		{"sag": "Da vorne steht er. Als hätte er auf uns gewartet.", "wer": "figur"},
		{"ziel": "Dem weissen Steinbock nach", "bis": "ort:-1543.0,933.0,7.0", "hoehe_tol": 4.0, "ueber": [[-1464.7, 888.2, 9.0], [-1504.4, 907.3, 9.0]],
			"hinweise": [[80.0, "Links Wand, rechts Wand, dazwischen wir. Verlaufen ist schwierig. Umschauen lohnt sich.", "blinki"]]},
		{"sag": "Riechst du das? Thymian. Und nasser Stein.", "wer": "lia"}]},
	# ---- 2 the high step ---------------------------------------------------------------------------------------------------
	{"id": "s02_stufe", "titel": "Die hohe Stufe", "start": [-1543.0, 933.0], "blick": [-1548.5, 929.5], "schritte": [
		{"checkpoint": "wiese"},
		{"ziel": "Weiter das Tal hinauf", "bis": "ort:-1551.0,831.2,4.5", "hoehe_tol": 1.6, "ueber": [[-1558.0, 884.4, 9.0]],
			"hinweise": [[80.0, "Der Bach fliesst mit uns. Er scheint den Weg zu kennen.", "blinki"]]},
		{"checkpoint": "stufe"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 10.6},
			{"t": 0.0, "k": "lia7", "ort": "stufe_lia"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1548.3, 836.8], "h": 1.5, "blick_tal": [-1554.0, 827.0, 0.6], "groesse": 2.6, "d": 16.4, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Eine Stufe aus Fels, quer durch das ganze Tal. Kein Griff, kein Tritt, nur Moos."},
			{"t": 7.0, "k": "sag", "wer": "blinki", "text": "Höhe: zwei Meter sechzig. Allein: nein. Zu zweit: vielleicht. Mit Hund: interessant."},
			{"t": 13.2, "k": "sag", "wer": "lia", "text": "Räuberleiter. Du zuerst, dann Maggie, dann ich."}]},
		{"ziel": "Mit Lias Hilfe die Stufe hinauf", "bis": "aktion:raeuberleiter",
			"hinweise": [[45.0, "Lia steht an der Wand und hält die Hände bereit. Aktion bei ihr.", "blinki"]]},
		{"ziel": "Lia reicht Maggie hinauf – nimm sie", "bis": "aktion:maggie_hinauf",
			"hinweise": [[40.0, "Nah an die Kante, dann Aktion. Maggie wartet nicht gern.", "blinki"]]},
		{"ziel": "Zieh Lia hinauf", "bis": "aktion:lia_hochziehen",
			"hinweise": [[40.0, "Lia steht noch unten. An der Kante: Aktion.", "blinki"]]},
		{"checkpoint": "oben"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 8.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Siehst du? Diesmal ging es ohne Sturm."},
			{"t": 4.3, "k": "sag", "wer": "figur", "text": "Und ohne Streit."},
			{"t": 6.8, "k": "sag", "wer": "maggie", "text": "Wuff!"}]},
		{"abzeichen": "dreierseilschaft"}]},
	# ---- 3 the stepping stones ---------------------------------------------------------------------------------------------
	{"id": "s03_steine", "titel": "Von Stein zu Stein", "start": [-1554.0, 827.0], "blick": [-1557.6, 822.4], "schritte": [
		{"ziel": "Dem Rauschen nach", "bis": "ort:-1618.6,711.3,4.5", "hoehe_tol": 3.0, "ueber": [[-1537.6, 788.5, 9.0], [-1544.4, 750.0, 9.0], [-1587.9, 748.6, 9.0]],
			"hinweise": [[80.0, "Ich höre Wasser. Viel Wasser. Es kommt von vorne.", "blinki"]]},
		{"checkpoint": "bach"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 11.3},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1617.2, 713.4], "h": 2.6, "blick_tal": [-1623.1, 705.6, 1.0], "groesse": 3.4, "d": 10.8, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Der Bach braucht hier das halbe Tal für sich. Nur ein paar runde Steine schauen heraus."},
			{"t": 7.5, "k": "sag", "wer": "blinki", "text": "Ich bin im Rucksack. Bitte trocken bleiben. Danke."}]},
		{"ziel": "Über die Trittsteine auf die andere Seite", "bis": "ort:-1625.9,700.0,2.2", "hoehe_tol": 2.0,
			"hinweise": [[45.0, "Vor jedem Sprung kurz stehen bleiben. Dann Leertaste (Handy: Springen).", "blinki"]]},
		{"checkpoint": "drueben"},
		{"abzeichen": "stein_zu_stein", "wenn": "nicht:nass"},
		{"sag": "Maggie ist schon drüben. Und schüttelt sich. Genau neben mir.", "wer": "lia"}]},
	# ---- 4 the first fork -----------------------------------------------------------------------------------------------------
	{"id": "s04_gabelung", "titel": "Unten oder oben", "start": [-1625.9, 700.0], "blick": [-1625.9, 694.7], "schritte": [
		{"ziel": "Weiter dem Tal nach", "bis": "ort:-1541.0,588.0,6.0", "hoehe_tol": 4.0, "ueber": [[-1611.7, 648.5, 9.0], [-1591.5, 602.2, 9.0]],
			"hinweise": [[80.0, "Hinter jeder Biegung ist das Tal wieder ein anderes. Meine Karte kommt kaum nach.", "blinki"]]},
		{"checkpoint": "gabel1"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 12.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1542.6, 593.0], "h": 2.4, "blick_tal": [-1539.3, 582.8, 2.4], "groesse": 4.0, "d": 11.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Unten am Bach entlang oder oben über das Felsband?"},
			{"t": 5.0, "k": "sag", "wer": "blinki", "text": "Unten: Schatten und Vergissmeinnicht. Oben: Klettern und Aussicht. Beide kommen am gleichen Ort heraus."}]},
		{"ziel": "Unten am Bach oder oben über das Band – wie du willst", "bis": "ort:-1576.0,448.0,7.0", "hoehe_tol": 4.0,
			"ueber": [[-1552.0, 565.0, 7.0], [-1516.0, 586.0, 4.0], [-1525.0, 549.0, 6.0], [-1565.0, 527.0, 7.0], [-1549.6, 530.4, 5.0], [-1541.0, 500.0, 6.0], [-1590.0, 498.0, 8.0]],
			"hinweise": [[85.0, "Es gibt hier keinen falschen Weg. Nur einen mit mehr Aussicht.", "blinki"]]},
		{"checkpoint": "mittag"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.8, "k": "zeit", "h": 13.6},
			{"t": 0.8, "k": "setzen", "s": -1575.6, "q": 449.9},
			{"t": 0.8, "k": "lia7", "ort": "gabel1_ende"},
			{"t": 0.8, "k": "shot", "art": "fix", "tal": [-1578.1, 442.4], "h": 1.3, "blick_tal": [-1576.0, 448.0, 0.9], "d": 17.7},
			{"t": 1.4, "k": "sag", "wer": "erzaehler", "text": "Mittag. Brot, Käse, ein warmer Stein. Maggie bekommt die Rinde."},
			{"t": 6.7, "k": "sag", "wer": "figur", "text": "Das hätte meinem {bezug} gefallen."},
			{"t": 10.2, "k": "sag", "wer": "lia", "text": "Toni auch. Er hätte kein Wort gesagt und zwei Stunden geschaut."},
			{"t": 15.5, "k": "sag", "wer": "blinki", "text": "Ich zähle vierzehn Hummeln. Nein. Fünfzehn."}]}]},
	# ---- 5 the three stones -----------------------------------------------------------------------------------------------------
	{"id": "s05_ring", "titel": "Drei Steine", "start": [-1576.0, 448.0], "blick": [-1578.1, 442.4], "schritte": [
		{"ziel": "Weiter, um die nächste Biegung", "bis": "ort:-1484.0,398.0,5.0", "hoehe_tol": 3.0, "ueber": [[-1567.9, 412.0, 9.0], [-1525.1, 408.7, 9.0]],
			"hinweise": [[80.0, "Da vorne steht etwas, das nicht von selbst so steht.", "blinki"]]},
		{"checkpoint": "ring"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 14.4},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1486.7, 402.6], "h": 2.0, "blick_tal": [-1481.6, 376.1, 1.2], "ziel_tal": [-1483.8, 396.2, 0.0], "groesse": 2.2, "d": 21.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Ein Stein mit einem runden Loch. Dahinter drei stehende Steine, grau und alt. Das Tal ist hier zu Ende."},
			{"t": 8.6, "k": "sag", "wer": "figur", "text": "Ein Kreis. Drei Punkte. Wie auf der Wand."},
			{"t": 12.5, "k": "sag", "wer": "lia", "text": "Der mittlere wackelt. Den kann man schieben. Du schaust, ich schiebe."},
			{"t": 18.2, "k": "sag", "wer": "blinki", "text": "Endlich eine Arbeitsteilung, die ich verstehe."},
			{"t": 21.4, "k": "musik", "z": "explore"}]},
		{"ziel": "Schau durch den Ringstein und sag Lia, wohin sie den Stein schieben soll", "bis": "aktion:ring_schauen",
			"hinweise": [[50.0, "Direkt vor dem Loch: Aktion. Dann schickst du Lia nach links oder nach rechts.", "blinki"],
				[85.0, "Drei Steine, aber du solltest nur einen sehen. Der vorderste muss die anderen verdecken.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1482.5, 384.1], "h": 2.4, "blick_tal": [-1479.2, 354.0, 1.4], "groesse": 6.0, "d": 12.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "figur", "text": "Halt! Jetzt stehen alle drei in einer Linie."},
			{"t": 4.6, "k": "sag", "wer": "lia", "text": "Und die Linie zeigt auf den Efeu dort hinten."},
			{"t": 8.7, "k": "sag", "wer": "maggie", "text": "(Maggie schnuppert am Efeu. Die Blätter bewegen sich.)"},
			{"t": 12.3, "k": "musik", "z": "explore"}]},
		{"ziel": "Folge der Linie bis zum Efeu und schieb ihn zur Seite", "bis": "aktion:efeu",
			"hinweise": [[50.0, "Stell dich hinter die drei Steine und geh einfach geradeaus.", "blinki"],
				[80.0, "Am Efeu: Aktion. Dahinter zieht es.", "blinki"]]},
		{"sag": "Ein Durchgang. Den hat jemand gut versteckt.", "wer": "lia"},
		{"ziel": "Durch den versteckten Durchgang", "bis": "ort:-1480.0,333.0,4.0", "hoehe_tol": 3.0, "hinweise": [[70.0, "Durch den Efeu hindurch. Er beisst nicht.", "blinki"]]},
		{"checkpoint": "durchgang"}]},
	# ---- 6 the second fork: Maggie ------------------------------------------------------------------------------------------------
	{"id": "s06_maggie", "titel": "Maggie unter dem Berg", "start": [-1480.0, 333.0], "blick": [-1476.2, 328.7], "schritte": [
		{"ziel": "Weiter ins hintere Tal", "bis": "ort:-1414.0,240.0,6.0", "hoehe_tol": 4.0, "ueber": [[-1451.5, 287.0, 9.0], [-1468.2, 242.6, 9.0]],
			"hinweise": [[80.0, "Das Licht wird langsam gelber. Wir haben Zeit.", "blinki"]]},
		{"ziel": "Maggie hat etwas gefunden – geh zu ihr", "bis": "ort:-1380.6,245.6,3.0", "hoehe_tol": 3.0,
			"hinweise": [[60.0, "Maggie steht an einem Loch im Fels, unten an der Wand.", "blinki"]]},
		{"checkpoint": "gang"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 16.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1383.6, 247.4], "h": 1.2, "blick_tal": [-1376.4, 245.4, 0.4], "d": 15.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Ein Gang. Viel zu niedrig für uns."},
			{"t": 4.1, "k": "sag", "wer": "blinki", "text": "Höhe: vierzig Zentimeter. Luftzug: ja. Er führt also irgendwohin."},
			{"t": 9.3, "k": "sag", "wer": "figur", "text": "Maggie, geh du voraus. Und bell, damit wir dich finden."},
			{"t": 13.9, "k": "sag", "wer": "maggie", "text": "Wuff!"}]},
		{"ziel": "Schick Maggie in den Gang", "bis": "aktion:maggie_gang",
			"hinweise": [[45.0, "Am Loch: Aktion. Den Rest macht Maggie.", "blinki"]]},
		{"ziel": "Folge Maggies Bellen – oben herum, über den Fels", "bis": "aktion:bellen_folgen",
			"hinweise": [[40.0, "Hier unten ist Schluss. Zurück zur Gabelung und oben herum. Wo Maggie bellt, siehst du Ringe am Boden.", "blinki"],
				[75.0, "Von Ring zu Ring, auch ohne Ton. Dort, wo der Efeu hängt, geht es durch.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1353.0, 232.0], "h": 1.3, "blick_tal": [-1356.6, 236.6, 0.6], "d": 13.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Zwischen zwei Felsen kommt eine staubige Nase hervor. Dann der ganze Hund."},
			{"t": 6.6, "k": "sag", "wer": "lia", "text": "Ohne ihr Bellen hätten wir den Durchgang nie gefunden."},
			{"t": 11.3, "k": "sag", "wer": "blinki", "text": "Maggie eins, Technik null."}]},
		{"abzeichen": "gute_ohren"},
		{"ziel": "Zurück auf den Weg", "bis": "ort:-1342.0,203.0,6.0", "hoehe_tol": 4.0,
			"hinweise": [[70.0, "Ein paar Schritte zurück, dann geht das Tal weiter.", "blinki"]]},
		{"checkpoint": "gang_aus"}]},
	# ---- 7 the ledge -----------------------------------------------------------------------------------------------------------------
	{"id": "s07_band", "titel": "Am Felsband", "start": [-1342.0, 203.0], "blick": [-1343.6, 197.2], "schritte": [
		{"ziel": "Weiter, im warmen Abendlicht", "bis": "ort:-1293.4,76.5,4.0", "hoehe_tol": 4.0, "ueber": [[-1323.6, 165.0, 9.0], [-1340.0, 127.0, 9.0], [-1329.9, 84.3, 9.0]],
			"hinweise": [[80.0, "Wer jetzt noch eine Nische findet, darf sie behalten. Als Bild.", "blinki"]]},
		{"checkpoint": "band"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 17.8},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1298.1, 74.6], "h": 1.8, "blick_tal": [-1286.0, 78.5, 2.0], "groesse": 4.8, "d": 9.4, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Wieder steht Fels quer im Tal. Diesmal mit breiten Absätzen, warm von der Sonne."},
			{"t": 7.0, "k": "sag", "wer": "lia", "text": "Kein Wind heute. Wir haben Zeit."}]},
		{"ziel": "Über das Felsband hinauf", "bis": "ort:-1283.6,72.5,2.6", "hoehe_tol": 1.6,
			"hinweise": [[50.0, "Die hellen Kanten kann man greifen. Davor: Aktion.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1283.4, 77.0], "h": 3.2, "blick_tal": [-1327.0, 78.0, 2.0], "groesse": 12.0, "d": 15.4, "blende": 1.0},
			{"t": 0.8, "k": "sag", "wer": "erzaehler", "text": "Von hier oben sieht man, woher sie gekommen sind. Biegung um Biegung, bis das Tal im Dunst verschwindet."},
			{"t": 8.9, "k": "sag", "wer": "figur", "text": "So weit sind wir heute gegangen?"},
			{"t": 12.3, "k": "sag", "wer": "blinki", "text": "Anderthalb Kilometer. Maggie: ungefähr sechs."},
			{"t": 15.5, "k": "musik", "z": "explore"}]}]},
	# ---- 8 the resting place in the evening --------------------------------------------------------------------------------------------
	{"id": "s08_rast", "titel": "Der Rastplatz am Abend", "start": [-1283.6, 72.5], "blick": [-1226.0, 32.0], "schritte": [
		{"ziel": "Such einen Platz für die Nacht", "bis": "ort:-1229.9,36.7,4.5", "hoehe_tol": 4.0, "ueber": [],
			"hinweise": [[80.0, "Flach, trocken, windstill. Dort vorne wäre so ein Platz.", "blinki"]]},
		{"checkpoint": "rast"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.4},
			{"t": 0.7, "k": "zeit", "h": 19.4},
			{"t": 0.7, "k": "setzen", "s": -1227.3, "q": 33.7},
			{"t": 0.7, "k": "lia7", "ort": "rast"},
			{"t": 0.7, "k": "shot", "art": "fix", "tal": [-1231.3, 38.1], "h": 1.8, "blick_tal": [-1226.0, 32.0, 0.9], "d": 17.1},
			{"t": 1.2, "k": "sag", "wer": "erzaehler", "text": "Abend. Weiches Gras, eine kleine Quelle, das letzte warme Licht."},
			{"t": 6.6, "k": "sag", "wer": "lia", "text": "Hier bleiben wir. Ich gehe heute keinen Schritt mehr."},
			{"t": 11.2, "k": "sag", "wer": "maggie", "text": "(Maggie bleibt vor dem Felsen stehen und schaut hinauf.)"},
			{"t": 15.9, "k": "sag", "wer": "figur", "text": "Lia. Einen Schritt noch."}]},
		{"ziel": "Sieh dir den Felsen an, vor dem Maggie steht", "bis": "aktion:zeichen_rast",
			"hinweise": [[45.0, "Maggie schaut die Wand an. Schau mit. Aktion.", "blinki"]]},
		{"abzeichen": "nur_geschaut", "wenn": "funde_alle"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 16.0, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Ein Kreis, drei Punkte, ein Strich nach oben. Dasselbe Zeichen, tief in den Stein geritzt."},
			{"t": 7.7, "k": "sag", "wer": "blinki", "text": "Der Strich zeigt genau nach Norden. Was er meint, zeigt er nicht."},
			{"t": 12.9, "k": "sag", "wer": "figur", "text": "«Vielleicht verstehst du es», hat mein {bezug} geschrieben. Noch nicht."},
			{"t": 18.4, "k": "blende", "s": 1.6},
			{"t": 19.2, "k": "setzen", "s": -1227.3, "q": 33.7},
			{"t": 19.2, "k": "lia7", "ort": "rast"},
			{"t": 19.2, "k": "zeit", "h": 20.4},
			{"t": 19.2, "k": "shot", "art": "fix", "tal": [-1230.4, 38.8], "h": 2.4, "blick_tal": [-1226.0, 32.0, 1.0], "d": 16.0},
			{"t": 19.8, "k": "sag", "wer": "lia", "text": "Morgen. Nach Norden."},
			{"t": 22.5, "k": "sag", "wer": "maggie", "text": "(Maggie dreht sich dreimal im Kreis und schläft ein.)"},
			{"t": 27.0, "k": "sag", "wer": "erzaehler", "text": "Über dem Tal wird der Himmel golden und dann langsam blau. Nebenan murmelt die Quelle, als wäre nie jemand hier gewesen."},
			{"t": 36.2, "k": "ende", "text": "Ende von Kapitel 7 – Fortsetzung folgt."}]}]},
]
