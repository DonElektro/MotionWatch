extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 8 «Das Tal der Hirten» (29.12.2026, docs/kapitel8/BAUPLAN_K8.md, Nr. k8-1): am Morgen nach
## dem Rastplatz nach Norden, durch ein enges, sonniges Tal bis zur uralten Höhle, 8:10 bis 16:00. Mehr Spannung als Kapitel 7
## (Stamm, Rutsche, Maggie, Griffe, Felsbrücke), dazwischen immer eine ruhige Stelle.
## Der Faden: Die Spuren der Hirten erzählen unterwegs in kleinen Stücken, wer sie waren (Hütte, Mauern, Pferch, Hände,
## Ritzzeichen). Erst in der Höhle wird das Zeichen erklärt: Kreis = Tal, Punkte = Steine, Strich = Weg. Die Karte an der Wand zeigt
## weitere versteckte Täler, das Ende bleibt offen. Der {bezug} war NIE hier: keine Spur von ihm, er kommt nur in Gedanken vor.
##
## Format wie kit_k7_daten.gd; [s, q] = Tal-Koordinaten [x, z]. Die Zahlen kommen aus den Ankern von kit_k8_orte.gd (H1):
## A["name"] = [x, z], "ort:%s,%s,r" % A["name"]. Bei FOTOS stehen sie als Zahl da (werkzeuge/stimmen/liste.py liest die Zeilen);
## kit_k8.gd nimmt auch dort den Anker. Punkte in «ueber» ohne Anker liegen auf der Weglinie.
## Für kit_k8.gd (H3) und die Szenen (H4):
##   Filmschlüssel {"k": "lia8", "ort": "<anker>"} setzt Lia · FOTOS / ZEITEN / «bedingung» wie Kapitel 7
##   ZURUFE: kurze Rufe in den schnellen Szenen, das Spiel läuft weiter: kit.sag(kit.tx(Z[0]), Z[1]) mit Z = daten.ZURUFE["stamm_1"]
##   Merker von kit_k8.gd für die Abzeichen: «sturz_stamm» (ruhige_fuesse), «ritz_alle» (hirtenschrift)

const O = preload("res://scripts/kit_k8_orte.gd")
const A := O.ANKER

const KAPITEL := 8
const TITEL := "Das Tal der Hirten"
const ENDE := "Ende von Kapitel 8 – Fortsetzung folgt."
const ACHSE := [Vector2(0.0, 0.0), Vector2(1.0, 0.0)]
const LAGER := Vector2(-760.0, 540.0)
const START := {"wetter": "clear", "stunde": 8.17}
const DATUM := {"year": 2026, "month": 6, "day": 17}      # the day after Kapitel 7
const BODEN := "res://scripts/k8_boden.gd"
const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	return preload("res://scripts/kit_k6_daten.gd").bezug(rolle)


# =======================================================================================================================
# the course
# =======================================================================================================================
const DINGE := []                                          # (kit_k8.gd builds what one climbs and jumps from the anchors)

const AKTIONEN := [
	# 1 the sign in the morning
	{"id": "zeichen_rast", "art": "zeichen_rast", "s": A["zeichen"][0], "q": A["zeichen"][1], "r": 3.0, "prompt": "Das Zeichen ansehen", "einmal": true},
	# 2 the first scratched sign at the fold
	{"id": "mauer_zeichen", "art": "mauer_zeichen", "s": A["mauer_zeichen"][0], "q": A["mauer_zeichen"][1], "r": 2.8, "prompt": "Den Stein ansehen", "einmal": true},
	# 3 the trunk over the gorge
	{"id": "stamm", "art": "stamm", "s": A["stamm_a"][0], "q": A["stamm_a"][1], "r": 2.4, "prompt": "Auf den Stamm", "einmal": true},
	# 5 the edge breaks (starts by itself after the film: no button)
	{"id": "rutsche", "art": "rutsche", "s": A["rutsch_oben"][0], "q": A["rutsch_oben"][1], "r": 0.0, "einmal": true},
	# 6 Maggie on the ledge
	{"id": "maggie_hinauf", "art": "maggie_hinauf", "s": A["band_auf"][0], "q": A["band_auf"][1], "r": 2.6, "prompt": "Zu Maggie hinaufklettern", "einmal": true},
	{"id": "maggie_beruhigen", "art": "maggie_beruhigen", "s": A["band_maggie"][0], "q": A["band_maggie"][1], "r": 2.6, "prompt": "Maggie beruhigen", "einmal": true,
		"bedingung": "nach:maggie_hinauf"},
	# 7 three scratched signs, the gate
	{"id": "ritz_1", "art": "ritz_1", "s": A["ritz_1"][0], "q": A["ritz_1"][1], "r": 2.6, "prompt": "Das Ritzzeichen lesen", "einmal": true},
	{"id": "ritz_2", "art": "ritz_2", "s": A["ritz_2"][0], "q": A["ritz_2"][1], "r": 2.6, "prompt": "Das Ritzzeichen lesen", "einmal": true},
	{"id": "ritz_3", "art": "ritz_3", "s": A["ritz_3"][0], "q": A["ritz_3"][1], "r": 2.6, "prompt": "Das Ritzzeichen lesen", "einmal": true},
	{"id": "ritz_tor", "art": "ritz_tor", "s": A["ritz_tor"][0], "q": A["ritz_tor"][1], "r": 3.0, "prompt": "Die Drehsteine stellen", "einmal": true},
	# 8 the crumbling wall
	{"id": "griffe", "art": "griffe", "s": A["griffe_unten"][0], "q": A["griffe_unten"][1], "r": 2.4, "prompt": "In die Wand steigen", "einmal": true},
	# 9 the bridge of rock
	{"id": "bruecke", "art": "bruecke", "s": A["bruecke_a"][0], "q": A["bruecke_a"][1], "r": 2.8, "prompt": "Auf die Felsbrücke", "einmal": true},
	# 10 the cave
	{"id": "hoehle_zeichen", "art": "hoehle_zeichen", "s": A["hoehle_zeichen"][0], "q": A["hoehle_zeichen"][1], "r": 3.0, "prompt": "Die Zeichen ansehen", "einmal": true},
	{"id": "wandkarte", "art": "wandkarte", "s": A["wandkarte"][0], "q": A["wandkarte"][1], "r": 3.0, "prompt": "Die Wandkarte ansehen", "einmal": true,
		"bedingung": "nach:hoehle_zeichen"},
]

const WEG_BREITE := 60.0                                   # no pulling back onto the way: the walls guide
const WEG := [A["rast"], A["rast_aus"], A["mauern"], A["stamm_a"], A["stamm_b"], A["gabel1"], A["gabel1_ende"], A["rutsch_oben"], A["rutsch_unten"],
		A["band_auf"], A["gabel2"], A["gabel2_ende"], A["ritz_tor"], A["ritz_tor_aus"], A["griffe_unten"], A["griffe_oben"], A["bruecke_a"], A["bruecke_b"], A["hoehle_ein"], A["wandkarte"]]
const WEGE := {}

const CHECKPOINTS := {"start": A["rast"], "durchgang": A["durchgang1_aus"], "mauern": A["mauern"], "stamm": A["stamm_a"], "drueben": A["stamm_b"],
		"gabel1": A["gabel1"], "znueni": A["gabel1_ende"], "rand": A["rutsch_oben"], "geroell": A["rutsch_unten"], "band": A["band_auf"], "maggie": A["band_zu"],
		"gabel2": A["ritz_1"], "tor": A["ritz_tor_aus"], "wand": A["griffe_unten"], "oben": A["griffe_oben"], "bruecke": A["bruecke_a"],
		"gerettet": A["bruecke_b"], "hoehle": A["hoehle_ein"]}

# =======================================================================================================================
# who speaks, badges, finds
# =======================================================================================================================
const SPRECHER := {"erzaehler": ["", Color(0.92, 0.94, 0.97)], "figur": ["{name}", Color(1.0, 0.86, 0.55)],
		"lia": ["Lia", Color(1.0, 0.6, 0.55)], "blinki": ["Blinki", Color(0.55, 0.9, 1.0)], "maggie": ["Maggie", Color(1.0, 0.8, 0.4)]}

const ABZEICHEN := {
	"ruhige_fuesse": ["Ruhige Füsse", "Über den Stamm gekommen, ohne einmal hinunterzufallen."],
	"gut_gefangen": ["Gut gefangen", "Maggie vom Felsband geholt. Lia hat sie aufgefangen."],
	"hirtenschrift": ["Hirtenschrift", "Drei Ritzzeichen gelesen und das alte Tor geöffnet."],
	"letzter_sprung": ["Der letzte Sprung", "Schneller als die Felsbrücke. Knapp, aber schneller."],
	"spurenleser": ["Den Spuren nach", "Alle sieben Nischen gefunden, alles fotografiert, nichts mitgenommen."],
}

# the seven side places: photographed, never taken
const FUNDE_ALLE := ["nische1", "nische2", "nische3", "nische4", "nische5", "nische6", "nische7"]
const FUNDE := {
	"nische1": ["Die Hirtenhütte", "Vier niedrige Mauern und ein Platz fürs Feuer."],
	"nische2": ["Die Murmeltiere", "Eine ganze Kolonie. Einer steht immer Wache."],
	"nische3": ["Die Tropfsteinhöhle", "Steine, die wachsen, wenn niemand zuschaut."],
	"nische4": ["Der Bartgeier-Horst", "Ein Nest aus Ästen, breiter als ein Bett."],
	"nische5": ["Der Salamander-Tümpel", "Schwarz und gelb, mitten im Moos."],
	"nische6": ["Die Hände", "Handabdrücke auf dem Fels, grosse und kleine."],
	"nische7": ["Der Regenbogen", "Er steht im Wasserfall, solange die Sonne scheint."],
}
# [id, x, z, kind, name, what Blinki says, condition, radius] like Kapitel 7
const FOTOS := [
	["nische1", -1203.0, -33.0, "gegenstand", "Die Hirtenhütte", "Eine Hütte. Drei Schritte lang, zwei breit. Wer hier schlief, hatte wenig dabei und viele Tiere.", "", 3.0],
	["nische2", -1186.0, -105.0, "aussicht", "Die Murmeltiere", "Murmeltiere. Eines pfeift, die anderen verschwinden. So ein Alarmsystem hätte ich auch gern.", "", 3.0],
	["nische3", -1149.0, -254.0, "kristall", "Die Tropfsteinhöhle", "Diese Steine wachsen vielleicht einen Finger breit in tausend Jahren. Ich mache das Foto lieber heute.", "", 3.0],
	["nische4", -1110.0, -354.0, "aussicht", "Der Bartgeier-Horst", "Spannweite: fast drei Meter. Er frisst Knochen. Unsere interessieren ihn nicht. Ich habe nachgeschaut.", "", 3.0],
	["nische5", -1154.5, -519.5, "aussicht", "Der Salamander-Tümpel", "Ein Feuersalamander. Er hat es nicht eilig. Er hat es noch nie eilig gehabt.", "", 3.0],
	["nische6", -1115.0, -541.0, "gegenstand", "Die Hände", "Hände, grosse und ganz kleine. Die Hirten waren nicht allein hier. Sie hatten ihre Kinder dabei.", "", 3.0],
	["nische7", -902.5, -740.5, "aussicht", "Der Regenbogen", "Wasser, Sonne, richtiger Winkel. Ich könnte es erklären. Ich lasse es.", "", 3.0],
]

# short calls in the fast scenes: the game never stops for them [text, who]
const ZURUFE := {
	# 3 the trunk
	"stamm_1": ["Er dreht sich! Halt dagegen!", "lia"],
	"stamm_2": ["Noch einmal! Andere Seite!", "lia"],
	"stamm_mitte": ["Halbzeit. Bitte nicht feiern.", "blinki"],
	"stamm_sturz": ["Nichts passiert. Das Moos da unten ist weich. Noch einmal.", "blinki"],
	# 5 the slide
	"rutsche_los": ["Der Rand! Er bricht!", "figur"],
	"rutsche_fels": ["Fels voraus!", "blinki"],
	"rutsche_links": ["Nach links!", "lia"],
	"rutsche_rechts": ["Nach rechts!", "lia"],
	"rutsche_treffer": ["Autsch! Weiter, weiter!", "figur"],
	# 6 Maggie on the ledge
	"maggie_ruhig": ["Ganz ruhig, Maggie. Ich bin ja da.", "figur"],
	"maggie_langsam": ["Langsam. Sie schaut dir zu.", "lia"],
	"maggie_zu_schnell": ["Zu schnell. Bleib kurz stehen, bis sie wieder ruhig ist.", "blinki"],
	"maggie_sprung": ["Spring, Maggie! Ich fange dich!", "lia"],
	"maggie_gefangen": ["Hab sie!", "lia"],
	# 7 the scratched signs (kit_k8_ritz.gd)
	"ritz_1": ["Ein Kreis. Sonst nichts.", "figur"],
	"ritz_2": ["Drei Punkte, dicht beisammen.", "figur"],
	"ritz_3": ["Ein Strich. Er zeigt nach oben.", "figur"],
	"ritz_falsch": ["Es knirscht, aber es geht nicht auf. Einer steht noch falsch.", "lia"],
	# 8 the crumbling wall
	"griffe_1": ["Der Griff bröckelt! Weiter!", "lia"],
	"griffe_absatz": ["Hier hält es. Kurz durchatmen.", "lia"],
	"griffe_2": ["Nicht warten! Der nächste!", "lia"],
	"griffe_fast": ["Noch zwei Griffe. Oder einer und Glück.", "blinki"],
	"griffe_sturz": ["Das Seil hält. Kurz schütteln, dann noch einmal.", "lia"],
	# 9 the bridge of rock
	"bruecke_bricht": ["Sie bricht! Renn!", "lia"],
	"bruecke_luecke": ["Spring!", "lia"],
	"bruecke_weiter": ["Nicht umdrehen! Renn!", "lia"],
	"bruecke_blinki": ["Schneller wäre jetzt gut.", "blinki"],
	"bruecke_hand": ["Meine Hand! Nimm meine Hand!", "lia"],
	"bruecke_oben": ["Ich habe dich.", "lia"],
	"bruecke_sturz": ["Das zählt nicht. Noch einmal, mit mehr Anlauf.", "blinki"],
}

# the hour of every scene: from the morning at the resting place to the cave in the warm light
const ZEITEN := {"s01_rast": 8.17, "s02_mauern": 8.9, "s03_stamm": 9.6, "s04_gabelung": 10.2, "s05_rutsche": 11.4, "s06_maggie": 12.0,
		"s07_ritz": 13.0, "s08_griffe": 14.0, "s09_bruecke": 14.9, "s10_hoehle": 15.6}
const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": ""}}

# =======================================================================================================================
# the 10 scenes (stations of the plan). Hints on the way come late on purpose: the valley leads, the glowing point helps after
# standing long (kit_k8.gd). «ueber» = points on the long ways: progress starts the clock of the hints again
# =======================================================================================================================
const SZENEN := [
	# ---- 1 the morning at the resting place ------------------------------------------------------------------------------
	{"id": "s01_rast", "titel": "Nach Norden", "start": A["rast"], "blick": A["zeichen"], "schritte": [
		{"checkpoint": "start"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "zeit", "h": 8.17},
			{"t": 0.0, "k": "lia8", "ort": "rast"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["zeichen"][0], A["zeichen"][1], 1.6], "d": 19.7},
			{"t": 0.8, "k": "sag", "wer": "erzaehler", "text": "Der nächste Morgen. Tau im Gras, und ganz oben am Fels schon die erste Sonne."},
			{"t": 6.9, "k": "sag", "wer": "lia", "text": "Hast du geschlafen?"},
			{"t": 9.4, "k": "sag", "wer": "figur", "text": "Maggie hat geschlafen. Auf meinen Füssen."},
			{"t": 13.2, "k": "sag", "wer": "blinki", "text": "Zehn nach acht. Kein Wind, keine Wolke. Ich habe nichts zu beanstanden. Das ist neu."}]},
		{"ziel": "Sieh dir das Zeichen bei Tageslicht an", "bis": "aktion:zeichen_rast",
			"hinweise": [[45.0, "Das Zeichen ist noch da, wo wir es gestern gelassen haben. Davor: Aktion.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1228.0, 26.0], "h": 1.9, "blick_tal": [-1223.8, 18.5, 1.8], "d": 16.6, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "figur", "text": "Kreis, drei Punkte, Strich. Und der Strich zeigt nach Norden."},
			{"t": 5.7, "k": "sag", "wer": "lia", "text": "Und gleich daneben ist die Wand offen. Nur einen Spalt breit."},
			{"t": 10.8, "k": "sag", "wer": "blinki", "text": "Auf meiner Karte ist dort Fels. Meine Karte und ich müssen einmal reden."},
			{"t": 16.6, "k": "musik", "z": "explore"}]},
		{"ziel": "Durch den schmalen Durchgang nach Norden", "bis": "ort:%s,%s,4.0" % A["durchgang1_aus"], "hoehe_tol": 4.0, "ueber": [[A["rast_aus"][0], A["rast_aus"][1], 2.5]],
			"hinweise": [[70.0, "Rechts neben dem Zeichen. Es ist schmal, aber es ist offen.", "blinki"]]},
		{"checkpoint": "durchgang"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 14.4, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Dahinter geht das Tal weiter, eng und grün und voller Sonne."},
			{"t": 5.6, "k": "sag", "wer": "figur", "text": "Mein {bezug} hätte jetzt den Hut geradegerückt und wäre losgegangen."},
			{"t": 11.3, "k": "sag", "wer": "lia", "text": "Dann los. Hut denken wir uns."}]}]},
	# ---- 2 the walls of the herders ----------------------------------------------------------------------------------------
	{"id": "s02_mauern", "titel": "Alte Mauern", "start": A["durchgang1_aus"], "schritte": [
		{"ziel": "Ins neue Tal hinein", "bis": "ort:%s,%s,6.0" % A["mauern"], "hoehe_tol": 4.0,
			"hinweise": [[80.0, "Wer hier trödelt, sieht mehr. Links und rechts nachschauen lohnt sich.", "blinki"]]},
		{"checkpoint": "mauern"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 8.9},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["mauer_zeichen"][0], A["mauer_zeichen"][1], 0.8], "d": 24.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Mauern. Niedrig, ohne Mörtel, Stein auf Stein. Sie machen einen Bogen und lassen vorne eine Lücke."},
			{"t": 8.0, "k": "sag", "wer": "lia", "text": "Ein Pferch. Für Schafe oder Geissen, wenn es Nacht wurde."},
			{"t": 12.8, "k": "sag", "wer": "figur", "text": "Dann waren hier einmal Hirten."},
			{"t": 16.0, "k": "sag", "wer": "blinki", "text": "Die Flechten auf den Steinen wachsen einen Millimeter im Jahr. Höchstens. Ich rechne. Oh. Das ist sehr lange her."},
			{"t": 24.3, "k": "musik", "z": "explore"}]},
		{"ziel": "Sieh dir den Stein am Pferch an", "bis": "aktion:mauer_zeichen",
			"hinweise": [[45.0, "Einer der Steine ist glatter als die anderen. Davor: Aktion.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["mauer_zeichen"][0], A["mauer_zeichen"][1], 0.8], "d": 20.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "In den Stein ist etwas geritzt. Die Ränder sind rund und glatt, als hätte jeder die Hand daraufgelegt, der hier vorbeikam."},
			{"t": 9.5, "k": "sag", "wer": "figur", "text": "Dieselbe Hand wie unten am Rastplatz. Oder dieselbe Schule."},
			{"t": 14.5, "k": "sag", "wer": "lia", "text": "Der Stein ist warm."},
			{"t": 17.0, "k": "sag", "wer": "blinki", "text": "Das ist die Sonne. Vermutlich."}]},
		{"sag": "Schau, da oben. Gämsen. Die zählen uns gerade.", "wer": "lia"}]},
	# ---- 3 the trunk over the gorge ----------------------------------------------------------------------------------------
	{"id": "s03_stamm", "titel": "Der Stamm", "start": A["mauern"], "schritte": [
		{"ziel": "Weiter nach Norden", "bis": "ort:%s,%s,4.0" % A["stamm_a"], "hoehe_tol": 3.0, "ueber": [[-1206.0, -98.0, 9.0], [-1224.0, -142.0, 9.0]],
			"hinweise": [[80.0, "Es wird kühler und es rauscht von unten. Von unten ist selten gut.", "blinki"]]},
		{"checkpoint": "stamm"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 9.6},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["stamm_b"][0], A["stamm_b"][1], 0.4], "d": 20.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Vor ihnen reisst das Tal auf. Eine Schlucht, acht Meter tief, und darüber ein einziger Baumstamm."},
			{"t": 7.9, "k": "sag", "wer": "lia", "text": "Der liegt schon lange da. Der hält."},
			{"t": 11.4, "k": "sag", "wer": "blinki", "text": "Er hält. Er hält nur nicht still."},
			{"t": 14.7, "k": "sag", "wer": "maggie", "text": "(Maggie stellt eine Pfote auf den Stamm. Und nimmt sie wieder weg.)"}]},
		{"ziel": "Über den Stamm – wenn er sich dreht, halt dagegen", "bis": "aktion:stamm",
			"hinweise": [[30.0, "Am Stamm: Aktion = balancieren. Gegensteuern mit A / D.", "blinki"]]},
		{"checkpoint": "drueben"},
		{"musik": "explore"},
		{"abzeichen": "ruhige_fuesse", "wenn": "nicht:sturz_stamm"},
		{"sag": "Drüben. Meine Knie sind noch unterwegs.", "wer": "figur"},
		{"sag": "Und Maggie kommt einfach hinterher. Als wäre es ein Trottoir.", "wer": "lia"}]},
	# ---- 4 cave or meadow --------------------------------------------------------------------------------------------------
	{"id": "s04_gabelung", "titel": "Dunkel oder hell", "start": A["stamm_b"], "schritte": [
		{"ziel": "Weiter dem Tal nach", "bis": "ort:%s,%s,5.0" % A["gabel1"], "hoehe_tol": 4.0, "ueber": [[-1138.0, -195.0, 9.0], [-1187.0, -222.0, 9.0]],
			"hinweise": [[80.0, "Das Tal macht wieder einen Knick. Es scheint das zu mögen.", "blinki"]]},
		{"checkpoint": "gabel1"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 10.2},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1199.5, -255.5], "h": 2.4, "blick_tal": [-1200.9, -261.5, 1.8], "d": 13.8, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Durch den Berg oder über die Wiese?"},
			{"t": 4.1, "k": "sag", "wer": "blinki", "text": "Im Berg: Kristalle, und Tropfen, die genau in den Kragen fallen. Auf der Wiese: Sonne und Schmetterlinge. Beides endet am gleichen Ort."}]},
		{"ziel": "Durch die Höhle oder über die Blumenwiese – wie du willst", "bis": "ort:%s,%s,6.0" % A["gabel1_ende"], "fest_s": 150.0, "hoehe_tol": 4.0,
			"ueber": [[A["gabel1_wiese"][0], A["gabel1_wiese"][1], 12.0], [A["gabel1_kristalle"][0], A["gabel1_kristalle"][1], 8.0]],
			"hinweise": [[85.0, "In der Höhle geht die Lampe von selbst an. Auf der Wiese von selbst die Sonne.", "blinki"]]},
		{"checkpoint": "znueni"},
		{"film": [                                         # the quiet place before the slide
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.8, "k": "zeit", "h": 10.9},
			{"t": 0.8, "k": "lia8", "ort": "gabel1_ende"},
			{"t": 0.8, "k": "shot", "art": "schulter", "d": 30.6},
			{"t": 1.4, "k": "sag", "wer": "erzaehler", "text": "Ein flacher Stein, ein Apfel, zwei Brote, drei Hungrige."},
			{"t": 6.2, "k": "sag", "wer": "lia", "text": "Warum sind die Hirten ausgerechnet hierhergekommen? So weit weg von allem."},
			{"t": 12.1, "k": "sag", "wer": "figur", "text": "Vielleicht gerade darum. Gras, Wasser, Sonne. Und niemand, der einen findet."},
			{"t": 18.1, "k": "sag", "wer": "blinki", "text": "Mich findet hier auch niemand. Kompliment an die Hirten."},
			{"t": 22.9, "k": "sag", "wer": "figur", "text": "Mein {bezug} hätte sich gut mit ihnen verstanden."},
			{"t": 27.4, "k": "sag", "wer": "lia", "text": "Toni auch. Den ganzen Abend, ohne ein Wort."}]}]},
	# ---- 5 the slide -------------------------------------------------------------------------------------------------------
	{"id": "s05_rutsche", "titel": "Der Rand", "start": A["gabel1_ende"], "schritte": [
		{"ziel": "Weiter, dorthin, wo das Tal sich öffnet", "bis": "ort:%s,%s,3.0" % A["rutsch_oben"], "hoehe_tol": 3.0, "ueber": [[-1160.0, -376.0, 9.0], [-1117.0, -384.0, 9.0]],
			"hinweise": [[80.0, "Vorne ist viel Himmel. Das heisst meistens: wenig Boden.", "blinki"]]},
		{"checkpoint": "rand"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 11.4},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["rutsch_unten"][0], A["rutsch_unten"][1], 0.5], "d": 13.3, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Von hier sieht man bis weit nach hinten. Komm schau."},
			{"t": 5.1, "k": "sag", "wer": "maggie", "text": "(Maggie bleibt zurück und knurrt den Boden an.)"},
			{"t": 9.3, "k": "musik", "z": "spannung"},
			{"t": 9.3, "k": "sag", "wer": "blinki", "text": "Ich höre ein Knacken. Es ist nicht der Hund."}]},
		{"ziel": "Du rutschst! Weich den Felsen aus", "bis": "aktion:rutsche",
			"hinweise": [[12.0, "Links und rechts lenken. Bremsen ist nicht vorgesehen.", "blinki"]]},
		{"checkpoint": "geroell"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "lia8", "ort": "rutsch_unten"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["rutsch_oben"][0], A["rutsch_oben"][1], 1.0], "d": 18.4, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Staub, Stille, und ein letzter Kiesel, der noch hinterherkommt."},
			{"t": 5.8, "k": "sag", "wer": "lia", "text": "Alles noch dran?"},
			{"t": 8.1, "k": "sag", "wer": "figur", "text": "Alles dran. Wo ist Maggie?"},
			{"t": 11.0, "k": "sag", "wer": "maggie", "text": "Wuff!"},
			{"t": 12.6, "k": "sag", "wer": "blinki", "text": "Weiter hinten, weiter oben. Sie klingt gesund. Und ziemlich vorwurfsvoll."}]}]},
	# ---- 6 Maggie on the ledge ---------------------------------------------------------------------------------------------
	{"id": "s06_maggie", "titel": "Maggie auf dem Felsband", "start": A["rutsch_unten"], "schritte": [
		{"ziel": "Folge Maggies Bellen", "bis": "ort:%s,%s,5.0" % A["band_auf"], "hoehe_tol": 3.0, "ueber": [[-1191.0, -512.0, 9.0]],
			"hinweise": [[70.0, "Sie bellt weiter vorne, oben an der Wand. Immer dem Tal nach.", "blinki"]]},
		{"checkpoint": "band"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 12.0},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1204.5, -549.8], "h": 5.3, "blick_tal": [-1194.8, -552.6, 0.0], "fov": 46.0, "d": 25.0, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Maggie hat das Geröll oben umgangen, auf einem Felsband. Es wurde schmaler und schmaler. Dann war es zu Ende."},
			{"t": 8.7, "k": "sag", "wer": "lia", "text": "Sie sitzt gut dort. Sie traut sich nur nicht mehr zurück."},
			{"t": 13.5, "k": "sag", "wer": "figur", "text": "Ich hole sie."},
			{"t": 15.6, "k": "sag", "wer": "lia", "text": "Und ich stelle mich darunter. Egal, was sie macht, ich fange sie."},
			{"t": 20.9, "k": "sag", "wer": "blinki", "text": "Puls Maggie: hoch. Puls aller anderen: höher."}]},
		{"ziel": "Klettere zu Maggie hinauf", "bis": "aktion:maggie_hinauf",
			"hinweise": [[45.0, "Der Fels hat unten eine helle Kante. Davor: Aktion.", "blinki"]]},
		{"ziel": "Geh langsam zu Maggie – nicht rennen", "bis": "aktion:maggie_beruhigen",
			"hinweise": [[35.0, "Schritt für Schritt. Wird sie unruhig, bleib stehen und warte.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "blende", "s": 1.2},
			{"t": 0.6, "k": "setzen", "s": A["band_auf"][0], "q": A["band_auf"][1]},
			{"t": 0.6, "k": "lia8", "ort": "band_auf"},
			{"t": 0.6, "k": "shot", "art": "fix", "tal": [-1205.2, -541.8], "h": 1.5, "blick_tal": [-1201.3, -538.6, 1.0], "d": 24.7},
			{"t": 1.0, "k": "sag", "wer": "erzaehler", "text": "Lia hat den ganzen Hund im Arm und eine nasse Nase im Ohr."},
			{"t": 5.9, "k": "sag", "wer": "lia", "text": "Sie ist schwerer, als sie aussieht. Und sie zittert gar nicht. Das bin ich."},
			{"t": 11.9, "k": "sag", "wer": "figur", "text": "Maggie. Nächstes Mal rutschst du mit uns."},
			{"t": 15.7, "k": "sag", "wer": "maggie", "text": "(Maggie wedelt. Dann schüttelt sie den ganzen Schreck aus dem Fell.)"},
			{"t": 21.2, "k": "sag", "wer": "blinki", "text": "Alle da, alle ganz. Ich habe zweimal gezählt."}]},
		{"checkpoint": "maggie"},
		{"abzeichen": "gut_gefangen"}]},
	# ---- 7 the scratched signs and the gate ----------------------------------------------------------------------------------
	{"id": "s07_ritz", "titel": "Das Tor der Hirten", "start": A["band_auf"], "schritte": [
		{"ziel": "Weiter nach Norden, zu dritt", "bis": "ort:%s,%s,4.5" % A["ritz_1"], "hoehe_tol": 4.0, "ueber": [[-1182.0, -564.0, 9.0], [-1150.0, -594.0, 9.0]],
			"hinweise": [[80.0, "Maggie geht jetzt genau neben dir. Zufall ist das nicht.", "blinki"]]},
		{"checkpoint": "gabel2"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 13.0},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 20.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "lia", "text": "Da vorne teilt sich das Tal. Rechts ein alter Pfad am Hang, links der Bach."},
			{"t": 6.5, "k": "sag", "wer": "figur", "text": "Und hier ist wieder etwas in den Fels geritzt. Bestimmt nicht zum letzten Mal."},
			{"t": 12.6, "k": "sag", "wer": "blinki", "text": "Der Pfad: trocken, mit Aussicht. Der Bach: nass, mit Geräusch. Ich bin im Rucksack und enthalte mich."}]},
		{"ziel": "Such die drei Ritzzeichen und stell damit die Drehsteine am Tor", "bis": "aktion:ritz_tor", "fest_s": 180.0,
			"naechstes": ["aktion:ritz_1", "aktion:ritz_2", "aktion:ritz_3"], "punkt": A["ritz_tor"],
			"hinweise": [[60.0, "Ein Zeichen vor der Gabelung, eines zwischen den Wegen, eines dahinter. Davor: Aktion.", "blinki"],
				[110.0, "Am Tor stehen drei Drehsteine. Dreh jeden, bis er zeigt, was du unterwegs gelesen hast: Kreis, Punkte, Strich.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["ritz_tor"][0], A["ritz_tor"][1], 1.2], "d": 18.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Stein knirscht auf Stein. Dann ist das Tor offen, ganz ohne Eile, wie damals."},
			{"t": 6.7, "k": "sag", "wer": "figur", "text": "Kreis, Punkte, Strich. Immer in dieser Reihenfolge."},
			{"t": 11.2, "k": "sag", "wer": "lia", "text": "Wie eine Adresse."},
			{"t": 13.6, "k": "sag", "wer": "blinki", "text": "Ohne Postleitzahl. Das macht die Zustellung schwierig."},
			{"t": 18.2, "k": "musik", "z": "explore"}]},
		{"abzeichen": "hirtenschrift", "wenn": "merker:ritz_alle"},
		{"ziel": "Durch das Tor der Hirten", "bis": "ort:%s,%s,5.0" % A["ritz_tor_aus"], "hoehe_tol": 4.0,
			"hinweise": [[60.0, "Es ist offen. Man darf hindurch.", "blinki"]]},
		{"checkpoint": "tor"}]},
	# ---- 8 the crumbling wall ------------------------------------------------------------------------------------------------
	{"id": "s08_griffe", "titel": "Die bröckelnde Wand", "start": A["ritz_tor_aus"], "schritte": [
		{"ziel": "Weiter bis zur Wand", "bis": "ort:%s,%s,4.0" % A["griffe_unten"], "hoehe_tol": 3.0, "ueber": [[-1033.0, -731.0, 9.0]],
			"hinweise": [[80.0, "Vorne steht Fels quer im Tal. Schon wieder. Dieses Tal hat ein Hobby.", "blinki"]]},
		{"checkpoint": "wand"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 14.0},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-1010.5, -731.8], "h": 1.8, "blick_tal": [A["griffe_unten"][0], A["griffe_unten"][1], 4.2], "d": 19.9, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Neun Meter Fels. Griffe gibt es genug. Sie bleiben nur nicht lange."},
			{"t": 6.1, "k": "sag", "wer": "lia", "text": "Du zuerst, mit dem Seil. Maggie und ich kommen gesichert nach."},
			{"t": 11.2, "k": "sag", "wer": "lia", "text": "Greifen, weiter, greifen. Ausruhen nur auf den Absätzen."},
			{"t": 16.0, "k": "sag", "wer": "blinki", "text": "Ich empfehle Tempo. Das tue ich sonst nie."}]},
		{"ziel": "Die Wand hinauf – die Griffe halten nur kurz", "bis": "aktion:griffe", "fest_s": 120.0,
			"hinweise": [[35.0, "Kleine Steine rieseln? Dann ist der Griff gleich weg. Weiter zum nächsten.", "blinki"]]},
		{"checkpoint": "oben"},
		{"film": [                                         # the quiet place before the bridge
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "lia8", "ort": "griffe_oben"},
			{"t": 0.0, "k": "shot", "art": "schulter", "d": 22.0, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "blinki", "text": "Griffe vorher: neun. Griffe jetzt: Ansichtssache."},
			{"t": 4.9, "k": "sag", "wer": "lia", "text": "Hier sind sie jeden Sommer hinauf. Mit allen Tieren."},
			{"t": 9.4, "k": "sag", "wer": "figur", "text": "Damals gab es bestimmt noch einen Weg. Der liegt jetzt unten in Stücken."},
			{"t": 15.2, "k": "sag", "wer": "erzaehler", "text": "Eine Weile sitzen sie nur da und lassen die Beine baumeln. Irgendwo vorne rauscht Wasser."}]}]},
	# ---- 9 the bridge of rock: the great scene -------------------------------------------------------------------------------
	{"id": "s09_bruecke", "titel": "Die Felsbrücke", "start": A["griffe_oben"], "schritte": [
		{"ziel": "Dem Rauschen nach, weiter nach Norden", "bis": "ort:%s,%s,4.0" % A["bruecke_a"], "hoehe_tol": 3.0, "ueber": [[-971.0, -761.0, 9.0], [-936.0, -788.0, 9.0]],
			"hinweise": [[80.0, "Wasser in der Luft, Sonne dahinter. Wer jetzt um die Ecke schaut, wird belohnt.", "blinki"]]},
		{"checkpoint": "bruecke"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 14.9},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["bruecke_b"][0], A["bruecke_b"][1], 0.5], "d": 23.7, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Eine Brücke, die niemand gebaut hat. Ein Bogen aus Fels, und darunter sehr viel Luft."},
			{"t": 7.2, "k": "sag", "wer": "blinki", "text": "Ich sehe Risse. Kleine. Ich sehe viele kleine."},
			{"t": 11.4, "k": "sag", "wer": "lia", "text": "Einzeln also. Maggie und ich zuerst, wir sind leichter. Dann du."},
			{"t": 16.7, "k": "sag", "wer": "figur", "text": "Und wenn sie nicht hält?"},
			{"t": 19.5, "k": "sag", "wer": "lia", "text": "Dann stehe ich drüben und habe zwei Hände frei."}]},
		{"ziel": "Über die Felsbrücke", "bis": "aktion:bruecke", "fest_s": 120.0,
			"hinweise": [[35.0, "Einfach losgehen. Und dann auf keinen Fall stehen bleiben.", "blinki"]]},
		{"checkpoint": "gerettet"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "explore"},
			{"t": 0.0, "k": "lia8", "ort": "bruecke_b"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["bruecke_a"][0], A["bruecke_a"][1], 1.0], "d": 24.2, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Der letzte Bogen fällt. Es dauert lange, bis man ihn unten ankommen hört."},
			{"t": 6.4, "k": "sag", "wer": "figur", "text": "Du hast nicht losgelassen."},
			{"t": 9.3, "k": "sag", "wer": "lia", "text": "Zwei Hände. Habe ich doch gesagt."},
			{"t": 12.6, "k": "sag", "wer": "maggie", "text": "(Maggie drängt sich zwischen euch beide und bleibt dort sitzen.)"},
			{"t": 17.9, "k": "sag", "wer": "blinki", "text": "Der Heimweg wird ein anderer. Darüber reden wir, wenn mein Puls wieder null ist."}]},
		{"abzeichen": "letzter_sprung"}]},
	# ---- 10 the cave of the herders --------------------------------------------------------------------------------------------
	{"id": "s10_hoehle", "titel": "Die Höhle der Hirten", "start": A["bruecke_b"], "schritte": [
		{"ziel": "Folge dem Tal bis zu seinem Ende", "bis": "ort:%s,%s,4.0" % A["hoehle_ein"], "hoehe_tol": 4.0, "ueber": [[-875.0, -855.0, 9.0], [-844.0, -824.0, 9.0], [-797.0, -814.0, 9.0]],
			"hinweise": [[80.0, "Die Wände kommen näher zusammen. Hier hört das Tal auf. Oder fängt etwas an.", "blinki"]]},
		{"checkpoint": "hoehle"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeit", "h": 15.6},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "schulter", "blick": [A["hoehle_zeichen"][0], A["hoehle_zeichen"][1], 1.6], "d": 13.4, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Am Ende des Tals ist der Berg offen. Von hoch oben fällt warmes Licht herein, und der Staub tanzt darin."},
			{"t": 8.3, "k": "sag", "wer": "lia", "text": "Man möchte flüstern."},
			{"t": 10.8, "k": "sag", "wer": "blinki", "text": "Ich flüstere bereits."}]},
		{"ziel": "Sieh dir die Zeichen an der Felswand an", "bis": "aktion:hoehle_zeichen",
			"hinweise": [[50.0, "Dort, wo das Licht hinfällt. Davor: Aktion.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-727.5, -829.0], "h": 1.9, "blick_tal": [A["hoehle_zeichen"][0], A["hoehle_zeichen"][1], 2.1], "d": 46.6, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Tiere mit Hörnern. Menschen mit langen Stöcken. Kinder, die hinterherlaufen. Und dazwischen, immer wieder, das Zeichen."},
			{"t": 9.3, "k": "sag", "wer": "figur", "text": "Hier sind Berge um den Kreis gezeichnet. Der Kreis ist ein Tal."},
			{"t": 14.5, "k": "sag", "wer": "lia", "text": "Und die drei Punkte sind drei Steine. An denen sind wir gestern vorbeigekommen."},
			{"t": 20.7, "k": "sag", "wer": "figur", "text": "Dann ist der Strich der Weg. Er sagt: Hier geht es weiter."},
			{"t": 25.6, "k": "sag", "wer": "erzaehler", "text": "Kreis, Punkte, Strich. Tal, Steine, Weg. Uralte Hirten haben es in den Fels geritzt, für alle, die nach ihnen kamen."},
			{"t": 34.1, "k": "sag", "wer": "blinki", "text": "Ein Wegweiser. Ich habe drei Tage lang nach etwas Komplizierterem gesucht."},
			{"t": 40.0, "k": "sag", "wer": "figur", "text": "«Vielleicht verstehst du es», hat mein {bezug} geschrieben. Jetzt verstehe ich es."}]},
		{"ziel": "Ganz hinten ist noch etwas an der Wand", "bis": "aktion:wandkarte",
			"hinweise": [[50.0, "Hinten in der Höhle, an der glatten Wand. Davor: Aktion.", "blinki"]]},
		{"abzeichen": "spurenleser", "wenn": "funde_alle"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "tal": [-731.0, -829.6], "h": 1.9, "blick_tal": [A["wandkarte"][0], A["wandkarte"][1], 2.1], "d": 30.0, "blende": 0.8},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Feine Linien, über die ganze Wand. Bäche, Grate, Wege. Eine Karte."},
			{"t": 6.0, "k": "sag", "wer": "lia", "text": "Das ist unser Tal. Da sind die drei Steine. Und hier stehen wir."},
			{"t": 11.3, "k": "sag", "wer": "figur", "text": "Und da ist noch ein Kreis. Und dort. Und dort drüben auch."},
			{"t": 16.2, "k": "sag", "wer": "blinki", "text": "Versteckte Täler auf dieser Karte: mehrere. Auf meiner: keines. Ich brauche eine neue Karte."},
			{"t": 23.2, "k": "sag", "wer": "lia", "text": "Welches zuerst?"},
			{"t": 25.4, "k": "sag", "wer": "figur", "text": "Heute keines mehr. Heute schauen wir nur."},
			{"t": 29.2, "k": "blende", "s": 1.6},
			{"t": 30.0, "k": "zeit", "h": 16.0},
			{"t": 30.0, "k": "lia8", "ort": "wandkarte"},
			{"t": 30.0, "k": "shot", "art": "fix", "tal": [-731.8, -831.2], "h": 1.7, "blick_tal": [A["wandkarte"][0], A["wandkarte"][1], 1.7], "d": 12.4},
			{"t": 30.6, "k": "sag", "wer": "maggie", "text": "(Maggie legt sich in den Lichtfleck und macht die Augen zu.)"},
			{"t": 35.6, "k": "sag", "wer": "erzaehler", "text": "Das Licht wandert langsam über die Wand, von Kreis zu Kreis. Bei keinem bleibt es stehen."},
			{"t": 42.4, "k": "ende", "text": "Ende von Kapitel 8 – Fortsetzung folgt."}]}]},
]
