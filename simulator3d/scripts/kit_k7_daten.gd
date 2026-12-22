extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 7 «Das Tal der drei Steine» (22.12.2026, Ablauf-Plan Kapitel7_Ablauf_Plan.png): am Morgen
## nach dem fremden Zeichen kommt Lia durch den Gang nach, und der weisse Steinbock zeigt den Spalt hinter der Wand. Zu dritt
## durch ein verwinkeltes, moosiges Tal, von 9:42 bis zum Abend am Rastplatz. Ruhig; die grosse Szene kommt erst in Kapitel 8.
## Der {bezug} war NIE hier («Nein, nie»): keine Spur von ihm, er kommt nur in Gedanken vor. Das Zeichen (Kreis, drei Punkte,
## Strich) wird wiedererkannt, aber NICHT erklärt (Höhle, Kapitel 8). In keinem Menü (kit_abenteuer.gd KAPITEL_PROBE).
##
## Format wie kit_k6_daten.gd; [s, q] = Tal-Koordinaten [x, z]. Die Zahlen kommen aus den Ankern von kit_k7_orte.gd (H1).
## VORLÄUFIG: Orte nur ungefähr aus k7_weg.json, bis kit_k7_orte.gd da ist.
## Für kit_k7.gd (H3):
##   Aktionen raeuberleiter → maggie_hinauf (Lia reicht sie von unten hinauf) → lia_hochziehen · ring_schauen · efeu ·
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
]

const AKTIONEN := [
	# 2 the high step: Lia's hands, then Maggie, then Lia
	{"id": "raeuberleiter", "art": "raeuberleiter", "s": -1535.5, "q": 763.5, "r": 2.4, "prompt": "Räuberleiter mit Lia", "einmal": true},
	{"id": "maggie_hinauf", "art": "maggie_hinauf", "s": -1535.5, "q": 763.5, "r": 4.0, "prompt": "Maggie hinaufziehen", "einmal": true,
		"bedingung": "nach:raeuberleiter"},
	{"id": "lia_hochziehen", "art": "lia_hochziehen", "s": -1537.9, "q": 758.0, "r": 3.0, "prompt": "Lia die Hand geben", "einmal": true,
		"bedingung": "nach:maggie_hinauf"},
	# 5 the ring stone and the hidden passage
	{"id": "ring_schauen", "art": "ring_schauen", "s": -1476.8, "q": 379.7, "r": 2.0, "prompt": "Durch den Ringstein schauen", "einmal": true},
	{"id": "efeu", "art": "efeu", "s": -1481.4, "q": 351.1, "r": 2.4, "prompt": "Efeu zur Seite schieben", "einmal": true,
		"bedingung": "nach:ring_schauen"},
	# 6 Maggie in the low passage; one follows her barking (ends at gang_aus, no button)
	{"id": "maggie_gang", "art": "maggie_gang", "s": -1399.6, "q": 240.3, "r": 2.6, "prompt": "Maggie, such!", "einmal": true},
	{"id": "bellen_folgen", "art": "bellen_folgen", "s": -1334.3, "q": 185.5, "r": 0.0, "bedingung": "nach:maggie_gang"},
	# 8 the resting place
	{"id": "zeichen_rast", "art": "zeichen_rast", "s": -1228.2, "q": 34.6, "r": 3.0, "prompt": "Den Felsen ansehen", "einmal": true},
]

const WEG_BREITE := 60.0                                   # no pulling back onto the way: the walls guide
const WEG := [[-1404.0, 884.0], [-1441.4, 928.0], [-1499.7, 920.7], [-1558.3, 916.8], [-1554.7, 864.6], [-1552.7, 806.4], [-1542.4, 752.9], [-1595.6, 725.7], [-1615.9, 681.1], [-1597.5, 625.1], [-1551.4, 589.6], [-1550.2, 545.5], [-1586.6, 498.9], [-1580.0, 440.4], [-1542.6, 404.4], [-1482.9, 402.8], [-1482.0, 346.1], [-1467.0, 288.9], [-1458.8, 234.0], [-1399.6, 240.3], [-1351.9, 220.7], [-1324.3, 168.5], [-1335.4, 110.3], [-1308.3, 75.9], [-1250.5, 67.6]]
const WEGE := {}

const CHECKPOINTS := {"start": [-1404.6, 886.5], "tal": [-1412.0, 916.0], "wiese": [-1543.0, 933.0], "stufe": [-1535.5, 763.5],
		"oben": [-1537.9, 758.0], "bach": [-1620.9, 690.4], "drueben": [-1611.8, 674.9], "gabel1": [-1534.7, 579.0], "mittag": [-1580.2, 430.4],
		"ring": [-1476.8, 379.7], "durchgang": [-1481.8, 348.0], "gang": [-1399.6, 240.3], "gang_aus": [-1323.1, 158.6], "band": [-1302.2, 76.4],
		"rast": [-1230.1, 36.6]}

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
	["nische1", -1482.9, 920.6, "kristall", "Die Kristallnische", "Kristalle. Niemand hat sie je gezählt. Ich habe angefangen und dann einfach geschaut.", "", 2.6],
	["nische2", -1604.6, 721.2, "fossil", "Die Ammonitenwand", "Ammoniten, dicht an dicht. Hier war Meer. Mein Wetterbericht ist etwas zu spät dran.", "", 2.6],
	["nische3", -1586.3, 609.0, "aussicht", "Die stille Quelle", "Wassertemperatur: fünf Grad. Lautstärke: null. Maggie prüft den Geschmack.", "", 2.6],
	["nische4", -1532.6, 403.4, "gegenstand", "Die hohle Arve", "Innen hohl, aussen grün. Geschätztes Alter: sehr. Genauer wird es nicht.", "", 2.6],
	["nische5", -1468.0, 298.8, "aussicht", "Die Steingeissen", "Zwei Steingeissen, ein Kitz. Bitte leise. Das Kitz übt noch.", "", 3.0],
	["nische6", -1337.6, 100.5, "gegenstand", "Die alte Feuerstelle", "Hier hat jemand Feuer gemacht. Vor so langer Zeit, dass mir dafür die Stellen fehlen.", "", 2.6],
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
			{"t": 0.0, "k": "lia7", "ort": "spalt"},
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
		{"ziel": "Ins Tal hinein", "bis": "ort:-1439.4,927.6,6.0", "hoehe_tol": 4.0, "hinweise": []},
		{"sag": "Da vorne steht er. Als hätte er auf uns gewartet.", "wer": "figur"},
		{"ziel": "Dem weissen Steinbock nach", "bis": "ort:-1543.0,933.0,7.0", "hoehe_tol": 4.0, "ueber": [[-1488.1, 920.0, 9.0]],
			"hinweise": [[80.0, "Links Wand, rechts Wand, dazwischen wir. Verlaufen ist schwierig. Umschauen lohnt sich.", "blinki"]]},
		{"sag": "Riechst du das? Thymian. Und nasser Stein.", "wer": "lia"}]},
	# ---- 2 the high step ---------------------------------------------------------------------------------------------------
	{"id": "s02_stufe", "titel": "Die hohe Stufe", "start": [-1543.0, 933.0], "blick": [-1544.0, 921.9], "schritte": [
		{"checkpoint": "wiese"},
		{"ziel": "Weiter das Tal hinauf", "bis": "ort:-1535.5,763.5,4.5", "hoehe_tol": 1.6, "ueber": [[-1562.7, 881.7, 9.0], [-1550.2, 822.4, 9.0]],
			"hinweise": [[80.0, "Der Bach kommt von weiter oben. Wir gehen dorthin, wo er herkommt.", "blinki"]]},
		{"checkpoint": "stufe"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 10.6},
			{"t": 0.0, "k": "lia7", "ort": "stufe_unten"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1536.9, 769.9], "h": 1.5, "blick_tal": [-1537.9, 758.0, 0.6], "d": 16.4, "blende": 0.8},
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
			{"t": 0.0, "k": "lia7", "ort": "stufe_oben"},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 8.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Siehst du? Diesmal ging es ohne Sturm."},
			{"t": 4.3, "k": "sag", "wer": "figur", "text": "Und ohne Streit."},
			{"t": 6.8, "k": "sag", "wer": "maggie", "text": "Wuff!"}]},
		{"abzeichen": "dreierseilschaft"}]},
	# ---- 3 the stepping stones ---------------------------------------------------------------------------------------------
	{"id": "s03_steine", "titel": "Von Stein zu Stein", "start": [-1537.9, 758.0], "blick": [-1543.6, 751.9], "schritte": [
		{"ziel": "Dem Rauschen nach", "bis": "ort:-1620.9,690.4,5.0", "hoehe_tol": 3.0, "ueber": [[-1587.6, 729.5, 9.0]],
			"hinweise": [[80.0, "Ich höre Wasser. Viel Wasser. Es kommt von vorne.", "blinki"]]},
		{"checkpoint": "bach"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 11.3},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1622.5, 696.9], "h": 2.2, "blick_tal": [-1615.9, 681.1, 0.3], "d": 10.8, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Der Bach braucht hier das halbe Tal für sich. Nur ein paar runde Steine schauen heraus."},
			{"t": 7.5, "k": "sag", "wer": "blinki", "text": "Ich bin im Rucksack. Bitte trocken bleiben. Danke."}]},
		{"ziel": "Über die Trittsteine auf die andere Seite", "bis": "ort:-1611.8,674.9,3.2", "hoehe_tol": 2.0,
			"hinweise": [[45.0, "Vor jedem Sprung kurz stehen bleiben. Dann Leertaste (Handy: Springen).", "blinki"]]},
		{"checkpoint": "drueben"},
		{"abzeichen": "stein_zu_stein", "wenn": "nicht:nass"},
		{"sag": "Maggie ist schon drüben. Und schüttelt sich. Genau neben mir.", "wer": "lia"}]},
	# ---- 4 the first fork -----------------------------------------------------------------------------------------------------
	{"id": "s04_gabelung", "titel": "Unten oder oben", "start": [-1611.8, 674.9], "blick": [-1607.0, 666.5], "schritte": [
		{"ziel": "Weiter dem Tal nach", "bis": "ort:-1534.7,579.0,6.0", "hoehe_tol": 4.0, "ueber": [[-1589.5, 612.3, 9.0]],
			"hinweise": [[80.0, "Hinter jeder Biegung ist das Tal wieder ein anderes. Meine Karte kommt kaum nach.", "blinki"]]},
		{"checkpoint": "gabel1"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 12.0},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1538.9, 582.3], "h": 2.4, "blick_tal": [-1533.1, 573.6, 2.4], "d": 11.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Unten am Bach entlang oder oben über das Felsband?"},
			{"t": 5.0, "k": "sag", "wer": "blinki", "text": "Unten: Schatten und Vergissmeinnicht. Oben: Klettern und Aussicht. Beide kommen am gleichen Ort heraus."}]},
		{"ziel": "Unten am Bach oder oben über das Band – wie du willst", "bis": "ort:-1580.2,430.4,7.0", "hoehe_tol": 4.0,
			"hinweise": [[85.0, "Es gibt hier keinen falschen Weg. Nur einen mit mehr Aussicht.", "blinki"]]},
		{"checkpoint": "mittag"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.8, "k": "zeit", "h": 13.6},
			{"t": 0.8, "k": "lia7", "ort": "gabel1_ende"},
			{"t": 0.8, "k": "shot", "art": "fix", "tal": [-1578.8, 425.4], "h": 1.3, "blick_tal": [-1580.2, 430.4, 0.9], "d": 17.7},
			{"t": 1.4, "k": "sag", "wer": "erzaehler", "text": "Mittag. Brot, Käse, ein warmer Stein. Maggie bekommt die Rinde."},
			{"t": 6.7, "k": "sag", "wer": "figur", "text": "Das hätte meinem {bezug} gefallen."},
			{"t": 10.2, "k": "sag", "wer": "lia", "text": "Toni auch. Er hätte kein Wort gesagt und zwei Stunden geschaut."},
			{"t": 15.5, "k": "sag", "wer": "blinki", "text": "Ich zähle vierzehn Hummeln. Nein. Fünfzehn."}]}]},
	# ---- 5 the three stones -----------------------------------------------------------------------------------------------------
	{"id": "s05_ring", "titel": "Drei Steine", "start": [-1580.2, 430.4], "blick": [-1578.8, 425.4], "schritte": [
		{"ziel": "Weiter, um die nächste Biegung", "bis": "ort:-1476.8,379.7,5.0", "hoehe_tol": 3.0, "ueber": [[-1545.5, 404.8, 9.0], [-1497.8, 404.6, 9.0]],
			"hinweise": [[80.0, "Da vorne steht etwas, das nicht von selbst so steht.", "blinki"]]},
		{"checkpoint": "ring"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "zeit", "h": 14.4},
			{"t": 0.0, "k": "lia7", "ort": "ring"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1476.9, 379.0], "h": 2.0, "blick_tal": [-1478.8, 367.9, 1.2], "d": 21.3, "blende": 0.8},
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
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1478.0, 371.8], "h": 2.4, "blick_tal": [-1481.4, 351.1, 1.4], "d": 12.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "figur", "text": "Halt! Jetzt stehen alle drei in einer Linie."},
			{"t": 4.6, "k": "sag", "wer": "lia", "text": "Und die Linie zeigt auf den Efeu dort hinten."},
			{"t": 8.7, "k": "sag", "wer": "maggie", "text": "(Maggie schnuppert am Efeu. Die Blätter bewegen sich.)"},
			{"t": 12.3, "k": "musik", "z": "explore"}]},
		{"ziel": "Folge der Linie bis zum Efeu und schieb ihn zur Seite", "bis": "aktion:efeu",
			"hinweise": [[50.0, "Stell dich hinter die drei Steine und geh einfach geradeaus.", "blinki"],
				[80.0, "Am Efeu: Aktion. Dahinter zieht es.", "blinki"]]},
		{"sag": "Ein Durchgang. Den hat jemand gut versteckt.", "wer": "lia"},
		{"ziel": "Durch den versteckten Durchgang", "bis": "ort:-1481.8,348.0,4.0", "hoehe_tol": 3.0, "hinweise": [[70.0, "Durch den Efeu hindurch. Er beisst nicht.", "blinki"]]},
		{"checkpoint": "durchgang"}]},
	# ---- 6 the second fork: Maggie ------------------------------------------------------------------------------------------------
	{"id": "s06_maggie", "titel": "Maggie unter dem Berg", "start": [-1481.8, 348.0], "blick": [-1481.6, 337.8], "schritte": [
		{"ziel": "Weiter ins hintere Tal", "bis": "ort:-1409.4,238.5,6.0", "hoehe_tol": 4.0, "ueber": [[-1467.0, 288.7, 9.0], [-1460.4, 235.1, 9.0]],
			"hinweise": [[80.0, "Das Licht wird langsam gelber. Wir haben Zeit.", "blinki"]]},
		{"ziel": "Maggie hat etwas gefunden – geh zu ihr", "bis": "ort:-1399.6,240.3,4.0", "hoehe_tol": 3.0,
			"hinweise": [[60.0, "Maggie steht an einem Loch im Fels, unten an der Wand.", "blinki"]]},
		{"checkpoint": "gang"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 16.0},
			{"t": 0.0, "k": "lia7", "ort": "gang_ein"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1407.5, 238.9], "h": 1.2, "blick_tal": [-1399.6, 240.3, 0.4], "d": 15.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Ein Gang. Viel zu niedrig für uns."},
			{"t": 4.1, "k": "sag", "wer": "blinki", "text": "Höhe: vierzig Zentimeter. Luftzug: ja. Er führt also irgendwohin."},
			{"t": 9.3, "k": "sag", "wer": "figur", "text": "Maggie, geh du voraus. Und bell, damit wir dich finden."},
			{"t": 13.9, "k": "sag", "wer": "maggie", "text": "Wuff!"}]},
		{"ziel": "Schick Maggie in den Gang", "bis": "aktion:maggie_gang",
			"hinweise": [[45.0, "Am Loch: Aktion. Den Rest macht Maggie.", "blinki"]]},
		{"ziel": "Folge Maggies Bellen – sie ist unter dir im Fels", "bis": "aktion:bellen_folgen",
			"hinweise": [[40.0, "Schau auf den Boden: Wo Maggie bellt, siehst du Ringe. Es geht auch ohne Ton.", "blinki"],
				[75.0, "Von Ring zu Ring. Beim letzten kommt sie heraus.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "lia7", "ort": "gang_aus"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1332.7, 183.6], "h": 1.3, "blick_tal": [-1334.3, 185.5, 0.6], "d": 13.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Zwischen zwei Felsen kommt eine staubige Nase hervor. Dann der ganze Hund."},
			{"t": 6.6, "k": "sag", "wer": "lia", "text": "Und daneben geht es weiter. Das hätten wir nie gesehen."},
			{"t": 11.3, "k": "sag", "wer": "blinki", "text": "Maggie eins, Technik null."}]},
		{"abzeichen": "gute_ohren"},
		{"ziel": "Durch den Durchgang zurück ins Tal", "bis": "ort:-1323.1,158.6,6.0", "hoehe_tol": 4.0,
			"hinweise": [[70.0, "Zwischen den beiden Felsen hindurch, Maggie nach.", "blinki"]]},
		{"checkpoint": "gang_aus"}]},
	# ---- 7 the ledge -----------------------------------------------------------------------------------------------------------------
	{"id": "s07_band", "titel": "Am Felsband", "start": [-1323.1, 158.6], "blick": [-1324.1, 152.5], "schritte": [
		{"ziel": "Weiter, im warmen Abendlicht", "bis": "ort:-1302.2,76.4,5.0", "hoehe_tol": 4.0, "ueber": [[-1338.1, 97.9, 9.0]],
			"hinweise": [[80.0, "Wer jetzt noch eine Nische findet, darf sie behalten. Als Bild.", "blinki"]]},
		{"checkpoint": "band"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 17.8},
			{"t": 0.0, "k": "lia7", "ort": "band"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1298.2, 76.7], "h": 1.8, "blick_tal": [-1298.4, 76.7, 2.0], "d": 9.7, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Das Tal wird eng. Nur ein Felsband führt weiter, breit genug und warm von der Sonne."},
			{"t": 7.3, "k": "sag", "wer": "lia", "text": "Kein Wind heute. Wir haben Zeit."}]},
		{"ziel": "Über das Felsband hinauf", "bis": "ort:-1284.2,77.0,3.0", "hoehe_tol": 1.6,
			"hinweise": [[50.0, "Die hellen Kanten kann man greifen. Davor: Aktion.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "establish", "tal": [-1284.2, 77.0], "h": 3.2, "blick_tal": [-1336.5, 80.9, 2.0], "d": 15.4, "blende": 1.0},
			{"t": 0.8, "k": "sag", "wer": "erzaehler", "text": "Von hier oben sieht man, woher sie gekommen sind. Biegung um Biegung, bis das Tal im Dunst verschwindet."},
			{"t": 8.9, "k": "sag", "wer": "figur", "text": "So weit sind wir heute gegangen?"},
			{"t": 12.3, "k": "sag", "wer": "blinki", "text": "Anderthalb Kilometer. Maggie: ungefähr sechs."},
			{"t": 15.5, "k": "musik", "z": "explore"}]}]},
	# ---- 8 the resting place in the evening --------------------------------------------------------------------------------------------
	{"id": "s08_rast", "titel": "Der Rastplatz am Abend", "start": [-1284.2, 77.0], "blick": [-1228.2, 34.6], "schritte": [
		{"ziel": "Such einen Platz für die Nacht", "bis": "ort:-1230.1,36.6,4.5", "hoehe_tol": 4.0, "ueber": [],
			"hinweise": [[80.0, "Flach, trocken, windstill. Dort vorne wäre so ein Platz.", "blinki"]]},
		{"checkpoint": "rast"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.4},
			{"t": 0.7, "k": "zeit", "h": 19.4},
			{"t": 0.7, "k": "lia7", "ort": "rast"},
			{"t": 0.7, "k": "shot", "art": "fix", "tal": [-1231.5, 38.0], "h": 1.8, "blick_tal": [-1228.2, 34.6, 0.9], "d": 16.1},
			{"t": 1.2, "k": "sag", "wer": "erzaehler", "text": "Abend. Gras, ein Felsdach, das letzte warme Licht."},
			{"t": 5.6, "k": "sag", "wer": "lia", "text": "Hier bleiben wir. Ich gehe heute keinen Schritt mehr."},
			{"t": 10.2, "k": "sag", "wer": "maggie", "text": "(Maggie bleibt vor dem Felsen stehen und schaut hinauf.)"},
			{"t": 14.9, "k": "sag", "wer": "figur", "text": "Lia. Einen Schritt noch."}]},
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
			{"t": 18.4, "k": "shot", "art": "fix", "tal": [-1232.2, 38.8], "h": 2.6, "blick_tal": [-1228.2, 34.6, 1.0], "d": 16.0, "blende": 1.4},
			{"t": 18.8, "k": "zeit", "h": 20.4},
			{"t": 19.0, "k": "sag", "wer": "lia", "text": "Morgen. Nach Norden."},
			{"t": 22.2, "k": "sag", "wer": "maggie", "text": "(Maggie dreht sich dreimal im Kreis und schläft ein.)"},
			{"t": 26.7, "k": "sag", "wer": "erzaehler", "text": "Über dem Tal wird der Himmel golden und dann langsam blau. Unten rauscht der Bach, als wäre nie jemand hier gewesen."},
			{"t": 35.6, "k": "ende", "text": "Ende von Kapitel 7 – Fortsetzung folgt."}]}]},
]
