extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang» (Phase 2, Plan 21.11.2026, Bau
## 29.11.2026): mit Lia und Maggie in der Nacht über den Südgrat zum Tschingelspitz. Grat im Wind (ducken oder festhalten),
## Trittsteine in der Scharte, die Messerschneide, der Sturm (die Szene vom Anfang von Kapitel 2 – diesmal packt Lia zu),
## Schutz beim Steinmann, das dritte Kartenstück, die Gipfelbox mit dem Brief des {bezug}s an Toni und Tonis Antwort,
## Warten aufs Licht, Sonnenaufgang, der eigene Eintrag, Gipfelfoto, Maggies Medaille. Danach öffnen beide Familien die
## Kristallkluft in der Westflanke (Besitzer 29.11.: Tschingelspitz, Gipfel West) – der Schatz, und hinten in der Kammer
## ein kleiner Gang nach Westen (Lichtschein, Zugluft – Übergang zu Kapitel 6). Lia bleibt in der Kammer. Abspann.
##
## Format wie kit_k2_daten.gd. Der Grat ist ein eigenes Gelände (kit_schlucht.gd mit «grat»): Achse vom Fuss des Südgrats
## (Tal x −830, z 640) nach Norden: s = 640 − z, q = x + 830 (+ = Osten, rechts in Gehrichtung). Gipfel bei s ≈ 135, q ≈ 3,
## die Kammer bei s 150, q −22 (Tal −852 / 490), ihr Gang beginnt an der Westwand (s 150.3, q −26) und zeigt nach Westen (−q).
## Neue Teile in kit_k5.gd.

const KAPITEL := 5
const TITEL := "Das Versprechen"
const ENDE := "Ende von Kapitel 5 – Fortsetzung folgt."

const ACHSE := [Vector2(-830.0, 640.0), Vector2(0.0, -1.0)]
const LAGER := Vector2(-816.0, 500.0)                       # MoveEye's camp of the valley: out of the way, east below the summit
const START := {"wetter": "clear", "stunde": 3.2}

# the ridge (kit_schlucht.gd «grat»): boden = height of the crest over the valley ground on the axis (negative = a notch),
# breite = half width of the crest; the flanks fall «tief» under the ground, then the hollow rises again to the valley
const SCHLUCHT := {"mitte": Vector2(-830.0, 640.0), "achse": Vector2(0.0, -1.0), "s": [-10.0, 162.0], "q": 34.0,
		"boden": [[-10.0, 0.0], [0.0, 0.6], [8.8, 0.7], [10.0, 1.9], [20.0, 1.2], [30.0, 0.8], [39.4, 0.8], [39.9, -2.6], [47.0, -2.6],
			[47.5, 1.2], [56.0, 1.0], [62.0, 1.2], [62.6, -2.5], [67.4, -2.5], [68.0, 0.7], [76.0, 0.9], [99.4, 0.9], [100.6, 1.8],
			[109.4, 0.8], [110.6, 1.7], [116.0, 0.6], [121.0, 0.0], [162.0, 0.0]],
		"breite": [[-10.0, 4.0], [0.0, 2.4], [8.0, 2.0], [12.0, 1.5], [20.0, 1.25], [30.0, 1.35], [38.0, 1.15], [48.0, 1.4], [56.0, 1.2],
			[62.0, 1.0], [68.0, 1.1], [72.0, 1.3], [76.0, 2.6], [88.0, 2.6], [92.0, 1.6], [108.0, 1.8], [114.0, 2.6], [118.0, 5.0],
			[124.0, 9.0], [162.0, 9.0]],
		"grat": {"tief": [[-10.0, 0.0], [0.0, 4.0], [8.0, 9.0], [14.0, 12.0], [96.0, 12.0], [110.0, 7.0], [118.0, 2.0], [124.0, 0.0], [162.0, 0.0]],
			"dicke": 3.2, "innen": 14.0, "ende": 120.0,
			"plaetze": [[150.0, -22.0, 6.6, 11.0, 745.0]],
			"frei": [[7.0, 11.0], [38.0, 49.0], [60.0, 70.0], [72.0, 90.0], [98.0, 112.0]]}}

const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	var alt := rolle in ["enkelin", "enkel"]
	return {"bezug": "Grossvater" if alt else "Vater", "jahr": "1974" if alt else "2000",
		"lia_bezug": "Enkelin" if alt else "Tochter", "jahr_kurz": "74" if alt else "00"}


# =======================================================================================================================
# the course
# =======================================================================================================================
const DINGE := [
	# scene 1, 7: rock steps on the ridge (climb up: «Hochklettern»)
	{"id": "stufe1", "art": "block", "s": 9.4, "q": 0.0, "ls": 0.6, "lq": 2.7, "top": 1.5, "kante": true, "von": [[8.4, 0.0]]},
	{"id": "stufe2", "art": "block", "s": 100.0, "q": 0.0, "ls": 0.6, "lq": 2.3, "top": 1.5, "kante": true, "von": [[99.0, 0.0]]},
	{"id": "stufe3", "art": "block", "s": 110.0, "q": 0.0, "ls": 0.6, "lq": 2.5, "top": 1.5, "kante": true, "von": [[109.0, 0.0]]},
	# scene 2: the notch with four rock teeth to jump on (in the rhythm), the knife edge over the second notch
	{"id": "zahn1", "art": "block", "s": 41.0, "q": -0.3, "ls": 0.3, "lq": 0.3, "top": 3.5},
	{"id": "zahn2", "art": "block", "s": 42.6, "q": 0.3, "ls": 0.3, "lq": 0.3, "top": 3.55},
	{"id": "zahn3", "art": "block", "s": 44.2, "q": -0.3, "ls": 0.3, "lq": 0.3, "top": 3.5},
	{"id": "zahn4", "art": "block", "s": 45.8, "q": 0.3, "ls": 0.3, "lq": 0.3, "top": 3.55},
	{"id": "schneide", "art": "block", "s": 65.0, "q": 0.0, "ls": 3.0, "lq": 0.2, "top": 0.06},
	# scenes 5, 6: the cairn with the shelter wall; the mark of the {bezug} at its foot (only in the infrared light), the third map
	# piece behind a stone (Maggie digs it out)
	{"id": "steinmann", "art": "steinmann", "s": 81.4, "q": -1.3},
	{"id": "windmauer", "art": "block", "s": 80.4, "q": -1.7, "ls": 0.25, "lq": 0.9, "top": 0.95},
	{"id": "zeichen5", "art": "fund", "s": 81.0, "q": -0.7, "top": 0.35, "nur_ir": true},
	{"id": "kartenstueck", "art": "fund", "s": 81.9, "q": -0.6, "top": 0.1, "form": "dose", "versteckt": true},
	# scene 7: the summit box beside the cross (the letter and Toni's answer)
	{"id": "brief", "art": "fund", "s": 133.6, "q": 0.8, "top": 0.75, "form": "dose"},
	# optional finds beside the way (owner 24.12.2026): no goal, no badge, no step waits for them - for the «Fundbuch»
	{"id": "zuendhoelzer", "art": "fund", "s": 85.4, "q": 1.5, "top": 0.0, "form": "dose"},
	{"id": "bergstock", "art": "fund", "s": 120.5, "q": 3.4, "top": 0.0},
	{"id": "fuenfliber", "art": "fund", "s": 138.6, "q": -8.0, "top": 0.0, "form": "dose"},
]

const AKTIONEN := [
	{"id": "stufe1_hoch", "art": "kante", "s": 8.6, "q": 0.0, "r": 1.6, "ding": "stufe1"},
	{"id": "steine", "art": "steine", "s": 39.0, "q": 0.0, "r": 1.4, "kette": ["zahn1", "zahn2", "zahn3", "zahn4"], "nach": [47.9, 0.0]},
	{"id": "schneide_balance", "art": "balance", "s": 61.6, "q": 0.0, "r": 1.2, "ding": "schneide"},
	{"id": "ir5", "art": "ir5", "s": 80.6, "q": 0.2, "r": 2.2},
	{"id": "zeichen_nehmen", "art": "fund", "s": 81.0, "q": -0.3, "r": 1.3, "ding": "zeichen5"},
	{"id": "maggie_such", "art": "such5", "s": 82.0, "q": 0.5, "r": 1.8, "ding": "kartenstueck", "ziel": [81.9, -0.4]},
	{"id": "stufe2_hoch", "art": "kante", "s": 99.2, "q": 0.0, "r": 1.6, "ding": "stufe2"},
	{"id": "stufe3_hoch", "art": "kante", "s": 109.2, "q": 0.0, "r": 1.6, "ding": "stufe3"},
	{"id": "brief_nehmen", "art": "fund", "s": 133.0, "q": 0.6, "r": 1.4, "ding": "brief"},
	{"id": "zuendhoelzer_nehmen", "art": "fund", "s": 85.4, "q": 1.5, "r": 1.2, "ding": "zuendhoelzer"},
	{"id": "bergstock_nehmen", "art": "fund", "s": 120.5, "q": 3.4, "r": 1.2, "ding": "bergstock"},
	{"id": "fuenfliber_nehmen", "art": "fund", "s": 138.6, "q": -8.0, "r": 1.2, "ding": "fuenfliber"},
	{"id": "eintrag", "art": "eintrag", "s": 133.0, "q": 0.6, "r": 1.6},
	{"id": "mauer", "art": "mauer", "s": 150.0, "q": -16.2, "r": 1.8},
]

const WEG := [[0.0, 0.0], [38.6, 0.0], [48.0, 0.0], [61.4, 0.0], [69.0, 0.0], [79.0, 0.0], [99.0, 0.0], [109.0, 0.0], [120.0, 0.0], [131.0, 1.0]]
const WEG_BREITE := 2.2
const WEGE := {
	"s01_aufbruch": [[0.0, 0.0], [12.0, 0.0], [20.0, 0.0]],
	"s02_wind": [[12.0, 0.0], [38.6, 0.0], [48.0, 0.0], [61.4, 0.0], [69.0, 0.0], [72.0, 0.0]],
	"s05_steinmann": [[72.0, 0.0], [79.0, 0.0], [82.0, 0.0]],
	"s06_kartenstueck": [[78.0, 0.0], [82.0, 0.0]],
	"s07_gipfel": [[82.0, 0.0], [99.0, 0.0], [109.0, 0.0], [120.0, 0.0], [131.0, 1.0], [133.0, 0.6]],
	"s10_kluft": [[133.0, 1.0], [138.0, -4.0], [146.0, -12.0], [150.0, -15.6]],
	"s11_schatz": [[150.0, -15.6], [150.0, -17.6], [150.0, -22.0]],
}

const CHECKPOINTS := {"start": [2.0, 0.0], "stufe1": [12.0, 0.0], "wind": [16.0, 0.0], "scharte": [38.4, 0.0], "scharte_oben": [48.4, 0.0],
		"schneide": [60.8, 0.0], "schneide_oben": [69.0, 0.0], "sturm": [71.4, 0.0], "sturm_oben": [72.4, 0.0], "steinmann": [79.4, 0.2], "aufschwung": [88.0, 0.0],
		"stufe2": [101.4, 0.0], "gipfel": [131.0, 1.0], "kluft": [148.0, -13.6], "kammer": [150.0, -19.0]}

# the cairn: shelter while the storm passes
const STEINMANN := {"c": [81.4, -1.3], "schutz": [79.9, -0.9]}
# the summit (the cross of bergtal.gd stands at the top): where to sit and wait, the box
const GIPFEL := {"sitz": [132.4, -0.4], "lia": [132.6, 0.6], "box": [133.6, 0.8], "osten": [133.0, 40.0]}
# the chamber of the crystal cleft (kit_k5.gd builds it): inside s 147.5–152.5, q −26 … −18, floor (valley y) 745.0, 3 m high;
# the entrance (sealed by the {bezug}) in the east wall, the passage to the west in the west wall (the start for Kapitel 6)
const KAMMER := {"c": [150.0, -22.0], "ls": 2.5, "lq": 4.0, "boden": 745.0, "hoehe": 3.0, "wand": 1.2,
		"eingang": {"s": 150.0, "q": -18.0, "breite": 1.1, "hoehe": 2.1},
		"gang": {"s": 150.3, "q": -26.0, "breite": 0.9, "hoehe": 1.4, "laenge": 5.0, "richtung": "west"}}
const DECKEN := [{"s": 150.0, "q": -22.0, "ls": 2.5, "lq": 4.0, "unten": 2.85, "oben": 2.85, "trenn": 9.0}]

# the gusts (kit_k5.gd): on the steps with «wind»: warning, then the gust - crouched (C / ✚ ↓) or holding on (action) = safe
const WIND := {"ruhe": [3.2, 5.0], "warn": 1.6, "boe": 1.2, "sturm_ruhe": [2.0, 3.2]}

# =======================================================================================================================
# who speaks, badges, finds
# =======================================================================================================================
const SPRECHER := {"erzaehler": ["", Color(0.92, 0.94, 0.97)], "figur": ["{name}", Color(1.0, 0.86, 0.55)],
		"grossvater": ["{bezug}", Color(0.95, 0.78, 0.55)], "toni": ["Toni", Color(0.7, 0.85, 1.0)],
		"lia": ["Lia", Color(1.0, 0.6, 0.55)], "blinki": ["Blinki", Color(0.55, 0.9, 1.0)], "maggie": ["Maggie", Color(1.0, 0.8, 0.4)]}

const ABZEICHEN := {"sturmfest": ["Sturmfest", "Über den Grat im Wind, ohne dass dich eine Böe vom Fels gerissen hat."],
		"versprechen": ["Das Versprechen", "Die Kristallkluft zusammen mit Lia geöffnet – wie es versprochen war."]}

const FUNDE_ALLE := []
const FUNDE := {"zeichen5": ["Zeichen am Steinmann", "Zwei Linien und ein Kreuz, nur im Infrarot zu sehen – wie in der Schlucht."],
		"kartenstueck": ["Drittes Kartenstück", "Das letzte Stück der Karte. Die Linie endet an der Gipfelbox."],
		"brief": ["Brief an Toni", "Ein Brief des {bezug}s an Toni, {jahr} in die Gipfelbox gelegt. Darunter: Tonis Antwort."],
		"zuendhoelzer": ["Blechschachtel mit Zündhölzern", "Innen im Deckel steht: «Erst anzünden, wenn wir beide da sind. – G.»"],
		"bergstock": ["Spitze eines Bergstocks", "Aus Eisen, mit einem eingeritzten «T». So alt sieht sie gar nicht aus."],
		"fuenfliber": ["Dose mit einem Fünfliber", "Auf dem Deckel: «Für den Kaffee. Ich war zuerst oben. – T.»"]}

const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": "head"}}

# the letter in the summit box and Toni's answer (kit_k5.gd shows them as cards)
const BRIEF := ["Toni,", "ich habe dich nicht zurückgelassen. Ich bin hinunter, um Hilfe zu holen – und als wir kamen, warst du fort.",
		"Die Kluft habe ich verschlossen. Ich öffne sie nur mit dir. Das habe ich versprochen, und ich halte es.",
		"Wenn du das liest: Komm hinauf. Ich warte beim Steinmann. – G."]
const ANTWORT := ["G.,", "ich habe deinen Brief gefunden, viele Jahre zu spät. Ich war zu stolz, und dann zu alt für den Grat.",
		"Allein mache ich sie nicht auf. Das war unser Versprechen.", "Vielleicht schaffen es unsere Kinder. – Toni"]
const NOTIZ := ["Für Toni und mich – und für die, die nach uns kommen.", "Nehmt nichts mit ausser dem Blick."]
const ABSPANN := ["Die Karte des Grossvaters", "Eine Geschichte für MoveEye Sim", "Mit {name}, Lia Arnold, Maggie und Blinki",
		"Und mit dem {bezug} – und Toni", "Musik: freie Stücke (Mehr › Über den Simulator › Musik und Stimmen)",
		"Stimmen: Piper (Thorsten, Kerstin)", "Danke fürs Spielen."]

# =======================================================================================================================
# the 11 scenes
# =======================================================================================================================
const SZENEN := [
	{"id": "s01_aufbruch", "titel": "Nachtaufstieg", "start": [2.0, 0.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "nacht", "an": true},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "lampe5", "an": true},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 4.6, "q": 0.5, "blick": [9.0, 0.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": -2.4, "q": 3.2, "h": 2.1, "blick": [4.0, 0.2, 1.3], "d": 6.0, "ziel": [3.4, 0.2, 0.0], "groesse": 1.8},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Drei Uhr in der Nacht. Der Südgrat zum Tschingelspitz."},
			{"t": 3.4, "k": "sag", "wer": "lia", "text": "Hier sind sie hinauf, dein {bezug} und Toni. Im Sturm."},
			{"t": 6.6, "k": "sag", "wer": "blinki", "text": "Wetter: klar. Noch. Wind: zunehmend. Mein Vertrauen in «noch»: gering."},
			{"t": 9.6, "k": "sag", "wer": "maggie", "text": "Wuff!"}]},
		{"checkpoint": "start"},
		{"musik": "explore"},
		{"ziel": "Steig über den Grat hinauf – die Stirnlampe zeigt den Weg", "bis": "ort:8.0,0.0,1.4"},
		{"sag": "Eine Felsstufe. Da muss ich hoch.", "wer": "figur"},
		{"ziel": "Klettere die Felsstufe hoch (Aktion)", "bis": "ort:11.6,0.0,1.6",
			"hinweise": [[20.0, "Vor der Stufe: Aktion = hochklettern.", "lia"]]},
		{"checkpoint": "stufe1"}]},
	{"id": "s02_wind", "titel": "Grat im Wind", "start": [12.0, 0.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "wind5", "an": true},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 13.6, "q": -0.3, "blick": [11.0, 0.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "grat": true, "s": 17.2, "q": 2.0, "h": 1.5, "blick": [12.8, -0.1, 1.3], "d": 6.0, "ziel": [13.0, 0.0, 0.0], "groesse": 1.8},
			{"t": 0.3, "k": "sag", "wer": "lia", "text": "Spürst du den Wind? Wenn eine Böe kommt: runter in die Hocke – oder halt dich am Fels fest."},
			{"t": 4.6, "k": "sag", "wer": "blinki", "text": "Ducken: C oder ✚ ↓. Festhalten: Aktion. Fliegen: nicht empfohlen."}]},
		{"checkpoint": "wind"},
		{"musik": "spannung"},
		{"ziel": "Geh über den Grat – bei jeder Böe ducken (C) oder festhalten (Aktion)", "bis": "ort:38.4,0.0,1.2", "wind": true,
			"hinweise": [[30.0, "Kommt die Warnung, duck dich (C) oder halt dich fest (Aktion), bis die Böe vorbei ist.", "lia"]]},
		{"checkpoint": "scharte"},
		{"sag": "Eine Scharte. Nur ein paar Felszähne ragen heraus.", "wer": "figur"},
		{"ziel": "Spring über die Felszähne (Springen)", "bis": "ort:48.4,0.0,1.4",
			"hinweise": [[20.0, "Im Rhythmus: Springen, landen, gleich wieder springen.", "blinki"]]},
		{"checkpoint": "scharte_oben"},
		{"ziel": "Weiter über den Grat – der Wind wird stärker", "bis": "ort:60.8,0.0,1.2", "wind": true},
		{"checkpoint": "schneide"},
		{"sag": "Die Messerschneide. Einer nach dem anderen.", "wer": "lia"},
		{"ziel": "Balanciere über die Messerschneide (Aktion)", "bis": "ort:69.0,0.0,1.4",
			"hinweise": [[20.0, "Am Anfang der Schneide: Aktion. Dann vorwärts und mit links / rechts das Gleichgewicht halten.", "blinki"]]},
		{"checkpoint": "schneide_oben"},
		{"abzeichen": "sturmfest", "wenn": "nicht:weggeweht"},
		{"ziel": "Weiter zum Steinmann", "bis": "ort:71.4,0.0,1.2", "wind": true}]},
	{"id": "s03_sturm", "titel": "Sturm am Grat", "start": [71.4, 0.0], "schritte": [
		{"checkpoint": "sturm"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "action"},
			{"t": 0.0, "k": "sturm5", "an": true},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 69.6, "q": -0.2, "blick": [72.0, 1.0]},
			{"t": 0.0, "k": "figur_haengen", "s": 72.4, "q": 1.36},
			{"t": 0.0, "k": "shot", "art": "fix", "grat": true, "s": 73.8, "q": 5.4, "h": -0.6, "blick": [72.4, 1.6, -1.0], "d": 4.0, "ziel": [72.4, 1.7, -2.0], "groesse": 2.0},
			{"t": 0.2, "k": "blitz5"},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Der Grat. Sturm. Und nur noch eine Hand am Fels."},
			{"t": 4.0, "k": "shot", "art": "schulter", "d": 3.0},
			{"t": 4.2, "k": "sag", "wer": "figur", "text": "Halt durch … halt durch!"},
			{"t": 6.0, "k": "spiel_haengen"}]},
		{"ziel": "Halt dich fest! (Springen/Greifen immer wieder tippen)", "bis": "aktion:festhalten", "festhalten": true}]},
	{"id": "s04_hand", "titel": "Lia packt zu", "start": [71.4, 0.0], "schritte": [
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "zeitlupe", "f": 0.4, "s": 1.6},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 72.4, "q": 0.55, "blick": [72.4, 3.0]},
			{"t": 0.0, "k": "lia_kniet"},
			{"t": 0.0, "k": "shot", "art": "fix", "grat": true, "s": 71.2, "q": 5.2, "h": -0.4, "blick": [72.4, 1.3, -0.5], "d": 3.0, "ziel": [72.4, 1.5, -2.0], "groesse": 2.8},
			{"t": 0.2, "k": "qte", "id": "lia_hand", "text": "Greifen!", "s": 1.8},
			{"t": 0.4, "k": "sag", "wer": "lia", "text": "Ich hab dich! Ich lass nicht los!"},
			{"t": 3.0, "k": "hochziehen5", "s": 72.2, "q": 0.2},
			{"t": 3.0, "k": "musik", "z": "spannung"},
			{"t": 4.4, "k": "shot", "art": "fix", "grat": true, "s": 75.0, "q": -1.0, "h": 1.3, "blick": [72.3, 0.3, 0.9], "d": 5.0, "ziel": [72.3, 0.3, 0.0], "groesse": 1.6},
			{"t": 4.6, "k": "sag", "wer": "figur", "text": "Du … hast mich gehalten."},
			{"t": 7.0, "k": "sag", "wer": "lia", "text": "Diesmal lässt niemand jemanden zurück."},
			{"t": 10.0, "k": "sag", "wer": "blinki", "text": "Puls: hoch. Seilschaft: bestätigt."},
			{"t": 12.2, "k": "sag", "wer": "maggie", "text": "Wuff!"}]}]},
	{"id": "s05_steinmann", "titel": "Schutz beim Steinmann", "start": [72.2, 0.0], "schritte": [
		{"checkpoint": "sturm_oben"},
		{"sag": "Da vorne – der Steinmann! Dahinter ist Schutz!", "wer": "lia"},
		{"ziel": "Duck dich zum Steinmann – dort ist Schutz vor dem Sturm", "bis": "ort:79.6,0.0,1.6", "wind": true, "sturm": true},
		{"checkpoint": "steinmann"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "schutz5"},
			{"t": 0.0, "k": "shot", "art": "fix", "grat": true, "s": 77.0, "q": 2.2, "h": 1.4, "blick": [80.2, -0.6, 0.6], "d": 6.0, "ziel": [80.0, -0.5, 0.0], "groesse": 1.4},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Hinter dem Steinmann. Der Sturm tobt über den Grat."},
			{"t": 3.4, "k": "sag", "wer": "blinki", "text": "Die Gewitterzelle zieht nach Osten ab. Noch zwanzig Minuten. Dann: Sterne."},
			{"t": 7.0, "k": "sag", "wer": "lia", "text": "Hier hat er gewartet, oder? Nach dem Sturm. Auf Toni."}]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "blende", "s": 1.6},
			{"t": 0.8, "k": "farbe", "art": "alt"},
			{"t": 0.8, "k": "sturm5", "an": false},
			{"t": 0.8, "k": "person_weg", "id": "lia"},
			{"t": 0.8, "k": "setzen", "s": 74.0, "q": 1.6},
			{"t": 0.8, "k": "person", "id": "gv", "s": 80.6, "q": 0.4, "blick": [81.4, -1.3], "jacke": [0.55, 0.32, 0.18],
				"look": {"kopf": "hut", "pack": true, "hose": [0.32, 0.3, 0.26], "umbrella": false, "lamp": ""}},
			{"t": 0.8, "k": "shot", "art": "fix", "grat": true, "s": 77.4, "q": 2.2, "h": 1.6, "blick": [80.8, -0.2, 1.1], "d": 12.0, "ziel": [80.6, 0.4, 0.0], "groesse": 1.8},
			{"t": 1.2, "k": "sag", "wer": "erzaehler", "text": "{jahr}. Am Morgen nach dem Sturm."},
			{"t": 3.8, "k": "sag", "wer": "grossvater", "text": "Toni ist fort. Aber das Versprechen bleibt."},
			{"t": 7.0, "k": "sag", "wer": "grossvater", "text": "Das letzte Stück der Karte lege ich hierher. Wer es findet, findet auch den Weg."},
			{"t": 11.6, "k": "blende", "s": 1.6},
			{"t": 12.4, "k": "farbe", "art": ""},
			{"t": 12.4, "k": "person_weg", "id": "gv"},
			{"t": 12.4, "k": "person_k5", "id": "lia", "s": 80.0, "q": 0.9, "blick": [81.4, -1.3]},
			{"t": 12.4, "k": "setzen", "s": 79.6, "q": 0.0}]}]},
	{"id": "s06_kartenstueck", "titel": "Das dritte Kartenstück", "start": [79.6, 0.0], "schritte": [
		{"checkpoint": "steinmann"},
		{"sag": "Zwei Linien und ein Kreuz. Sein Zeichen sieht man nur im Infrarot.", "wer": "figur"},
		{"ziel": "Schalte das IR-Licht von MoveEye ein (Aktion beim Steinmann)", "bis": "aktion:ir5"},
		{"ziel": "Untersuche das Zeichen am Fuss des Steinmanns", "bis": "fund:zeichen5"},
		{"sag": "Da – hinter dem Stein ist ein Spalt. Zu eng für meine Hand.", "wer": "figur"},
		{"ziel": "Lass Maggie suchen (Aktion beim Zeichen)", "bis": "fund:kartenstueck",
			"hinweise": [[20.0, "Maggie hat die bessere Nase – und die kleineren Pfoten.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "ir5", "an": false},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "shot", "art": "fix", "grat": true, "s": 78.0, "q": 1.6, "h": 1.6, "blick": [80.0, 0.3, 1.0], "d": 6.0, "ziel": [79.8, 0.2, 0.0], "groesse": 1.6},
			{"t": 0.2, "k": "karte_zeigen", "teil": "drei"},
			{"t": 0.4, "k": "sag", "wer": "figur", "text": "Das dritte Stück! Jetzt ist die Karte ganz."},
			{"t": 3.4, "k": "sag", "wer": "lia", "text": "Die Linie endet nicht am Gipfel … sie führt zur Gipfelbox."},
			{"t": 6.6, "k": "sag", "wer": "blinki", "text": "Ziel gespeichert. Gipfel: 55 Höhenmeter. Licht: in einer Stunde."},
			{"t": 9.2, "k": "karte_weg"}]},
		{"musik": "explore"}]},
	{"id": "s07_gipfel", "titel": "Die Gipfelbox", "start": [82.0, 0.0], "schritte": [
		{"checkpoint": "aufschwung"},
		{"ziel": "Steig hinauf zum Gipfel", "bis": "ort:131.0,1.0,2.4",
			"hinweise": [[40.0, "Zwei Felsstufen noch – Aktion an der Kante.", "lia"]]},
		{"checkpoint": "gipfel"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 131.6, "q": 2.8, "blick": [133.6, 0.8]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 128.4, "q": 4.2, "h": 1.7, "blick": [132.6, 1.2, 1.2], "d": 6.0, "ziel": [132.0, 1.4, 0.0], "groesse": 1.8},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Der Tschingelspitz. Zweitausendzweihundertzweiundfünfzig Meter. Noch ist es dunkel."},
			{"t": 4.0, "k": "sag", "wer": "lia", "text": "Die Gipfelbox. Mach du sie auf."}]},
		{"ziel": "Öffne die Gipfelbox beim Kreuz", "bis": "fund:brief"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 130.6, "q": 3.6, "h": 1.6, "blick": [132.8, 0.9, 1.1], "d": 8.0, "ziel": [132.8, 0.9, 0.0], "groesse": 1.6},
			{"t": 0.2, "k": "brief_zeigen", "was": "brief"},
			{"t": 0.4, "k": "sag", "wer": "grossvater", "text": "Toni, ich habe dich nicht zurückgelassen. Ich bin hinunter, um Hilfe zu holen – und als wir kamen, warst du fort."},
			{"t": 8.0, "k": "sag", "wer": "grossvater", "text": "Die Kluft habe ich verschlossen. Ich öffne sie nur mit dir. Das habe ich versprochen."},
			{"t": 14.0, "k": "sag", "wer": "grossvater", "text": "Wenn du das liest: Komm hinauf. Ich warte beim Steinmann."},
			{"t": 18.4, "k": "brief_zeigen", "was": ""}]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 130.4, "q": -1.4, "h": 1.5, "blick": [131.9, 2.6, 1.2], "d": 8.0, "ziel": [131.6, 2.8, 0.0], "groesse": 1.7},
			{"t": 0.2, "k": "sag", "wer": "figur", "text": "Da ist noch ein Umschlag. «Für G.» – andere Schrift."},
			{"t": 3.2, "k": "brief_zeigen", "was": "antwort"},
			{"t": 3.4, "k": "sag", "wer": "lia", "text": "Das ist Tonis Schrift. Er war hier. Viele Jahre später."},
			{"t": 7.2, "k": "sag", "wer": "lia", "text": "«Allein mache ich sie nicht auf. Das war unser Versprechen. Vielleicht schaffen es unsere Kinder.»"},
			{"t": 13.6, "k": "brief_zeigen", "was": ""},
			{"t": 13.8, "k": "sag", "wer": "lia", "text": "Er hat es nie jemandem erzählt. Nicht einmal mir."},
			{"t": 17.0, "k": "sag", "wer": "blinki", "text": "Ich sage jetzt nichts. Das ist mein Beitrag."}]}]},
	{"id": "s08_licht", "titel": "Warten aufs Licht", "start": [131.0, 1.0], "schritte": [
		{"checkpoint": "gipfel"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "daemmerung5", "vor": -0.6},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 132.6, "q": 0.6, "blick": [133.0, 40.0]},
			{"t": 0.0, "k": "lia_sitzt"},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 129.6, "q": -2.6, "h": 1.6, "blick": [132.6, 1.4, 0.9], "d": 5.0, "ziel": [132.6, 0.6, 0.0], "groesse": 1.2},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Im Osten wird der Himmel blau. Noch eine halbe Stunde."}]},
		{"ziel": "Setz dich zu Lia und warte aufs Licht ({sitz_taste})", "bis": "aktion:sitzen", "sitzen": true,
			"hinweise": [[20.0, "Neben Lia, mit Blick nach Osten. Hinsetzen: {sitz_taste}.", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "figur_sitzt", "s": 132.4, "q": -0.4, "blick": [133.0, 40.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 130.0, "q": -3.4, "h": 1.3, "blick": [132.4, 0.4, 0.8], "d": 10.0, "ziel": [132.4, 0.2, 0.0], "groesse": 1.2},
			{"t": 0.3, "k": "sag", "wer": "lia", "text": "Toni hat immer gesagt, auf einem Gipfel redet man nicht. Man wartet."},
			{"t": 3.6, "k": "sag", "wer": "figur", "text": "Mein {bezug} hat genau das Gleiche gesagt."},
			{"t": 6.6, "k": "sag", "wer": "lia", "text": "Vielleicht haben sie es voneinander."},
			{"t": 9.6, "k": "sag", "wer": "maggie", "text": "(Maggie legt den Kopf auf deine Knie.)"}]}]},
	{"id": "s09_sonnenaufgang", "titel": "Sonnenaufgang", "start": [131.0, 1.0], "schritte": [
		{"checkpoint": "gipfel"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "sonnenaufgang5", "von": -0.35, "bis": 0.45, "s": 10.0},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 129.4, "q": -3.6, "h": 2.2, "blick": [134.0, 12.0, 2.4], "d": 12.0, "ziel": [132.4, 0.4, 0.0], "groesse": 1.2},
			{"t": 0.4, "k": "sag", "wer": "erzaehler", "text": "Und dann kommt das Licht."},
			{"t": 4.4, "k": "shot", "art": "fix", "s": 135.4, "q": 4.6, "h": 1.4, "blick": [132.4, 0.2, 0.8], "d": 8.0, "ziel": [132.4, 0.2, 0.0], "groesse": 1.2},
			{"t": 4.6, "k": "sag", "wer": "lia", "text": "Siehst du? Genau dafür sind sie hier hinauf."},
			{"t": 8.0, "k": "sag", "wer": "blinki", "text": "Sonnenaufgang. Ich habe ihn aufgezeichnet. Für alle Fälle."},
			{"t": 10.6, "k": "startpunkt5"}]},
		{"ziel": "Schreibt euren Eintrag ins Gipfelbuch (Aktion bei der Gipfelbox)", "bis": "aktion:eintrag"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 130.6, "q": 3.4, "h": 1.6, "blick": [132.8, 0.9, 1.0], "d": 6.0, "ziel": [132.8, 0.9, 0.0], "groesse": 1.6},
			{"t": 0.2, "k": "eintrag_zeigen", "an": true},
			{"t": 0.4, "k": "sag", "wer": "figur", "text": "Unter seinen Eintrag schreiben wir unseren."},
			{"t": 3.4, "k": "sag", "wer": "lia", "text": "G plus T. Und darunter: L plus {name}."},
			{"t": 7.0, "k": "eintrag_zeigen", "an": false}]},
		{"ziel": "Mach ein Gipfelfoto mit MoveEye (Foto-Knopf oder P)", "bis": "aktion:foto"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 132.0, "q": 1.4, "blick": [131.0, 0.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 129.2, "q": 3.4, "h": 1.2, "blick": [131.4, 0.8, 0.5], "d": 6.0, "ziel": [131.2, 0.6, 0.0], "groesse": 1.2},
			{"t": 0.3, "k": "sag", "wer": "lia", "text": "Maggie, komm her. Das hier hat Toni als junger Bergführer bekommen."},
			{"t": 3.8, "k": "medaille5"},
			{"t": 4.0, "k": "sag", "wer": "lia", "text": "Für die tapferste Bergführerin vom ganzen Grat."},
			{"t": 7.0, "k": "sag", "wer": "maggie", "text": "Wuff! (Sehr stolz.)"},
			{"t": 9.0, "k": "sag", "wer": "lia", "text": "Und jetzt: die Kluft. Zusammen."}]}]},
	{"id": "s10_kluft", "titel": "Die Kristallkluft", "start": [131.0, 1.0], "schritte": [
		{"checkpoint": "gipfel"},
		{"ziel": "Geht hinunter in die Westflanke – dorthin zeigt die Karte", "bis": "ort:148.0,-13.6,2.0"},
		{"checkpoint": "kluft"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 147.2, "q": -14.4, "blick": [150.0, -18.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 151.0, "q": -12.6, "h": 0.5, "blick": [150.0, -17.6, 1.2], "d": 6.0, "ziel": [150.0, -17.6, 0.0], "groesse": 2.1},
			{"t": 0.3, "k": "sag", "wer": "figur", "text": "Eine Felsrippe – und ein Spalt, zugemauert. Mit Steinen, ganz genau gesetzt."},
			{"t": 4.2, "k": "sag", "wer": "lia", "text": "Das hat er gemacht. Damit es keiner allein öffnet."},
			{"t": 7.4, "k": "sag", "wer": "blinki", "text": "Unten in der Mauer ist ein Loch. Zu klein für euch. Genau richtig für einen Terrier."}]},
		{"ziel": "Steuere Maggie durch das Loch in der Mauer", "bis": "aktion:maggie_k5",
			"hinweise": [[15.0, "Unten in der Mauer, in der Mitte – das kleine Loch!", "blinki"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 150.8, "q": -13.4, "h": 0.5, "blick": [150.0, -17.8, 0.6], "d": 6.0, "ziel": [150.0, -17.6, 0.0], "groesse": 1.8},
			{"t": 0.2, "k": "sag", "wer": "erzaehler", "text": "Drinnen bellt Maggie. Es hallt."},
			{"t": 2.6, "k": "maggie_zurueck5"},
			{"t": 3.4, "k": "sag", "wer": "blinki", "text": "Echo: acht Meter mal fünf. Ein Hohlraum. Und Maggie bringt … einen Kristall."},
			{"t": 7.0, "k": "sag", "wer": "lia", "text": "Dann machen wir sie jetzt auf. Zusammen. Auf drei."}]},
		{"ziel": "Öffnet die Mauer zusammen: Aktion, wenn Lia «Jetzt!» ruft", "bis": "aktion:mauer", "mauer": true,
			"hinweise": [[25.0, "Vor der Mauer: Aktion – und dann genau beim «Jetzt!» noch einmal.", "lia"]]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "mauer_auf5"},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 151.4, "q": -12.2, "h": 0.6, "blick": [150.0, -18.4, 1.1], "d": 8.0, "ziel": [150.0, -18.0, 0.0], "groesse": 2.1},
			{"t": 0.6, "k": "sag", "wer": "erzaehler", "text": "Die Steine fallen. Und das erste Licht des Tages fällt in die Kluft."},
			{"t": 4.6, "k": "sag", "wer": "lia", "text": "Oh …"},
			{"t": 6.0, "k": "abzeichen_merken", "id": "versprechen"}]},
		{"abzeichen": "versprechen", "wenn": "merker:versprechen"}]},
	{"id": "s11_schatz", "titel": "Der Schatz", "start": [148.0, -13.6], "schritte": [
		{"checkpoint": "kammer"},
		{"ziel": "Geh in die Kristallkluft", "bis": "ort:150.0,-21.4,1.4"},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "entdeckung"},
			{"t": 0.0, "k": "person_k5", "id": "lia", "s": 149.0, "q": -20.4, "blick": [151.2, -23.0]},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 148.2, "q": -18.8, "h": 1.6, "blick": [151.2, -23.4, 1.0], "d": 8.0, "ziel": [150.6, -22.4, 0.0], "groesse": 1.4},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Kristalle. Hunderte. Klar wie Eis, und im Morgenlicht golden."},
			{"t": 4.0, "k": "notiz_zeigen", "an": true},
			{"t": 4.2, "k": "sag", "wer": "grossvater", "text": "Für Toni und mich – und für die, die nach uns kommen. Nehmt nichts mit ausser dem Blick."},
			{"t": 10.0, "k": "notiz_zeigen", "an": false},
			{"t": 10.2, "k": "sag", "wer": "lia", "text": "Das ist der Schatz. Nicht die Kristalle. Dass sie es beide gehalten haben."},
			{"t": 14.6, "k": "sag", "wer": "figur", "text": "Das Versprechen."}]},
		{"film": [
			{"t": 0.0, "k": "balken", "an": true},
			{"t": 0.0, "k": "musik", "z": "spannung"},
			{"t": 0.0, "k": "lia_sitzt"},
			{"t": 0.0, "k": "gang_licht5", "an": true},
			{"t": 0.0, "k": "maggie_gang5"},
			{"t": 0.0, "k": "shot", "art": "fix", "s": 149.0, "q": -19.2, "h": 1.4, "blick": [150.3, -25.6, 0.7], "d": 6.0, "ziel": [150.3, -25.2, 0.0], "groesse": 1.4},
			{"t": 0.3, "k": "sag", "wer": "erzaehler", "text": "Maggie schnüffelt an der hinteren Wand. Ihr Fell bewegt sich."},
			{"t": 3.6, "k": "sag", "wer": "blinki", "text": "Luftzug aus der Wand. Drei Grad kälter. Dahinter ist kein Berg."},
			{"t": 7.0, "k": "shot", "art": "fix", "s": 150.3, "q": -23.2, "h": 1.0, "blick": [150.3, -30.0, 0.8], "d": 8.0, "ziel": [150.3, -27.0, 0.0], "groesse": 1.2},
			{"t": 7.2, "k": "sag", "wer": "figur", "text": "Ein Gang. Ganz hinten … ist Licht."},
			{"t": 10.6, "k": "sag", "wer": "lia", "text": "Ich bleibe hier. Mit dem Schatz. Und diesmal warte ich wirklich."},
			{"t": 14.6, "k": "abspann5"},
			{"t": 30.0, "k": "ende", "text": "Ende von Kapitel 5 – Fortsetzung folgt."}]}]},
]
