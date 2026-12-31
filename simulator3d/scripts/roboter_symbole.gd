extends RefCounted
## Roboter-Labor: Symbole der Knöpfe als kleine Bewegungs-Skizzen (Besitzer, Fragebogen 28.11.2026 23:38) - keine Emojis,
## keine Schrift: jedes Symbol ist eine kleine SVG-Zeichnung (24 × 24), die das Labor zur Laufzeit in der nötigen Grösse
## rendert (Image.load_svg_from_string, scharf auf PC und Handy). Weiss gezeichnet, die Farbe kommt vom Knopf
## (icon_*_color = Textfarbe, aktiv weiss auf Blau). Gehört nur zum Labor (keine Dateien, keine anderen Skripte).
##   Ansichtsart des Labors (Schalter in Welt → Ansicht): «text» · «beide» (ab Werk) · «symbol» (nur Symbol, Text im Tooltip).
## Seitenansicht: der Roboter schaut nach rechts. Draufsicht (Beinmuster): vorne = oben.

const MODI := [["text", "Text"], ["beide", "Symbol + Text"], ["symbol", "Nur Symbol"]]
const STANDARD := "beide"

const KOPF := "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 24 24\" width=\"24\" height=\"24\"><g fill=\"none\" stroke=\"%s\" stroke-width=\"1.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\">"
const FUSS := "</g></svg>"
# Bausteine (in den Zeichnungen unten mit {name} eingesetzt)
const TEILE := {
	"boden": "<path d=\"M2 21.5H22\" stroke-width=\"1.2\" opacity=\".55\"/>",
	"f": "fill=\"#fff\" stroke=\"none\"",
}

# key -> SVG body (inside <g> with stroke, no fill). «F» = filled (#fff, no stroke).
const SYM := {
	# ---- Gangarten ---------------------------------------------------------------------------------------------------------
	# Wellengang: Körper oben, die Beine darunter heben sich nacheinander - die Füsse liegen auf einer Welle
	"welle": "<rect x=\"3\" y=\"4.5\" width=\"18\" height=\"3.6\" rx=\"1.6\"/>"
		+ "<path d=\"M5.5 8.1L5.5 19M10 8.1L10.4 16.4M14.5 8.1L14.5 14.6M19 8.1L18.6 16.4\"/>"
		+ "<path d=\"M2.5 19.6C4.5 20.3 6 20 8 17.8S12 13.8 14.5 14.4S18 18.2 21.5 17.4\" stroke-width=\"1.2\" stroke-dasharray=\"1.4 1.9\"/>"
		+ "<circle cx=\"5.5\" cy=\"19.3\" r=\"1.5\" F/><circle cx=\"10.4\" cy=\"16.6\" r=\"1.2\" F/><circle cx=\"14.5\" cy=\"14.8\" r=\"1.2\" F/><circle cx=\"18.6\" cy=\"16.6\" r=\"1.2\" F/>",
	# Dreifuss: Draufsicht, 3 Stand-Füsse bilden ein Dreieck, die anderen 3 schwingen (hohl)
	"dreifuss": "<rect x=\"10\" y=\"3\" width=\"4\" height=\"18\" rx=\"1.6\"/>"
		+ "<path d=\"M10 6H5.5M14 6H18.5M10 12H5.5M14 12H18.5M10 18H5.5M14 18H18.5\" stroke-width=\"1.3\"/>"
		+ "<path d=\"M4 6L20 12L4 18Z\" stroke-width=\"1.1\" stroke-dasharray=\"1.6 1.6\"/>"
		+ "<circle cx=\"4\" cy=\"6\" r=\"2\" F/><circle cx=\"20\" cy=\"12\" r=\"2\" F/><circle cx=\"4\" cy=\"18\" r=\"2\" F/>"
		+ "<circle cx=\"20\" cy=\"6\" r=\"1.5\" stroke-width=\"1.2\"/><circle cx=\"4\" cy=\"12\" r=\"1.5\" stroke-width=\"1.2\"/><circle cx=\"20\" cy=\"18\" r=\"1.5\" stroke-width=\"1.2\"/>",
	# Raupengang: der Körper macht einen Buckel, vorne und hinten stehen die Füsse
	"raupe": "<path d=\"M2.5 19.5C6 19.5 7 8 12 8S18 19.5 21.5 19.5\" stroke-width=\"3\"/>"
		+ "<path d=\"M2.5 21.5H7M17 21.5H21.5\" stroke-width=\"1.4\"/>"
		+ "<path d=\"M9 4.5L12 3L15 4.5\" stroke-width=\"1.3\"/>",
	# Trab: Draufsicht, diagonale Beinpaare zusammen (gefüllt + Linie = am Boden)
	"trab": "<rect x=\"8\" y=\"4\" width=\"8\" height=\"16\" rx=\"2.5\"/>"
		+ "<path d=\"M4.5 5.5L19.5 18.5\" stroke-width=\"1.1\" stroke-dasharray=\"1.6 1.6\"/>"
		+ "<circle cx=\"4.5\" cy=\"5.5\" r=\"2.1\" F/><circle cx=\"19.5\" cy=\"18.5\" r=\"2.1\" F/>"
		+ "<circle cx=\"19.5\" cy=\"5.5\" r=\"1.6\" stroke-width=\"1.2\"/><circle cx=\"4.5\" cy=\"18.5\" r=\"1.6\" stroke-width=\"1.2\"/>",
	# Passgang: Draufsicht, die Beine derselben Seite zusammen
	"pass": "<rect x=\"8\" y=\"4\" width=\"8\" height=\"16\" rx=\"2.5\"/>"
		+ "<path d=\"M4.5 5.5V18.5\" stroke-width=\"1.1\" stroke-dasharray=\"1.6 1.6\"/>"
		+ "<circle cx=\"4.5\" cy=\"5.5\" r=\"2.1\" F/><circle cx=\"4.5\" cy=\"18.5\" r=\"2.1\" F/>"
		+ "<circle cx=\"19.5\" cy=\"5.5\" r=\"1.6\" stroke-width=\"1.2\"/><circle cx=\"19.5\" cy=\"18.5\" r=\"1.6\" stroke-width=\"1.2\"/>",
	# Schritt (Vierbeiner): Draufsicht, immer nur ein Bein in der Luft, drei stehen im Dreieck
	"schritt": "<rect x=\"8\" y=\"4\" width=\"8\" height=\"16\" rx=\"2.5\"/>"
		+ "<path d=\"M4.5 5.5L19.5 18.5L4.5 18.5Z\" stroke-width=\"1.1\" stroke-dasharray=\"1.6 1.6\"/>"
		+ "<circle cx=\"4.5\" cy=\"5.5\" r=\"2.1\" F/><circle cx=\"19.5\" cy=\"18.5\" r=\"2.1\" F/><circle cx=\"4.5\" cy=\"18.5\" r=\"2.1\" F/>"
		+ "<circle cx=\"19.5\" cy=\"5.5\" r=\"1.6\" stroke-width=\"1.2\"/>",
	# Automatisch: Körper mit Beinen, oben ein kleines Zahnrad
	"auto": "<rect x=\"3\" y=\"10\" width=\"13\" height=\"3.4\" rx=\"1.5\"/><path d=\"M5 13.4L4 20M9.5 13.4L10 20M14 13.4L15 20\"/>{boden}"
		+ "<circle cx=\"18.5\" cy=\"5.5\" r=\"2.2\"/><path d=\"M18.5 1.6V2.6M18.5 8.4V9.4M14.6 5.5H15.6M21.4 5.5H22.4M15.7 2.7L16.4 3.4M20.6 7.6L21.3 8.3M15.7 8.3L16.4 7.6M20.6 3.4L21.3 2.7\" stroke-width=\"1.4\"/>",
	# KI: ein kleines Netz (Knoten und Verbindungen) über zwei Füssen
	"ki": "<circle cx=\"5\" cy=\"5\" r=\"1.8\" F/><circle cx=\"5\" cy=\"12\" r=\"1.8\" F/><circle cx=\"12\" cy=\"3.5\" r=\"1.8\" F/>"
		+ "<circle cx=\"12\" cy=\"10\" r=\"1.8\" F/><circle cx=\"19\" cy=\"7\" r=\"1.8\" F/>"
		+ "<path d=\"M5 5L12 3.5L19 7L12 10L5 12M5 5L12 10M5 12L12 3.5\" stroke-width=\"1.1\"/>"
		+ "<path d=\"M8 21L10 15.5M16 21L14 15.5\"/><path d=\"M9 15.5H15\" stroke-width=\"2.4\"/>",
	# ---- Grösse, Power-Mode, Springen (Nr. sim-67): der Roboter vor dem grössten Umriss, Blitz, Bogen über den Boden ----------
	"groesse_1": "<rect x=\"3\" y=\"14.5\" width=\"6\" height=\"2.6\" rx=\"1\"/><path d=\"M4.2 17.1V20.5M7.8 17.1V20.5\"/><path d=\"M2 3.5H22V20.5\" stroke-width=\"1\" stroke-dasharray=\"1.6 1.8\"/>{boden}",
	"groesse_2": "<rect x=\"3\" y=\"9.5\" width=\"11\" height=\"4\" rx=\"1.3\"/><path d=\"M5 13.5V20.5M12 13.5V20.5\"/><path d=\"M2 3.5H22V20.5\" stroke-width=\"1\" stroke-dasharray=\"1.6 1.8\"/>{boden}",
	"groesse_4": "<rect x=\"2.5\" y=\"3.5\" width=\"19\" height=\"7\" rx=\"1.8\" stroke-width=\"2.4\"/><path d=\"M5.5 10.5V20.5M18.5 10.5V20.5\" stroke-width=\"2.4\"/>{boden}",
	"power": "<path d=\"M13.5 2.5L5.5 13.5H11.5L10 21.5L18.5 10H12.5Z\" stroke-width=\"2\"/>",
	# Auto-Power: der Pfeil um das Hindernis, im Kreis der Blitz; die drei Bahnen zum Ausprobieren
	"autopower": "<path d=\"M13 4.5L7.5 12H11.5L10.5 18L16.5 10H12.5Z\" stroke-width=\"1.8\"/><path d=\"M4.2 16.5A9.3 9.3 0 1 1 8 20.3\" stroke-width=\"1.4\"/><path d=\"M3.4 13.6L4.2 16.8L7.2 15.6\" stroke-width=\"1.4\"/>",
	"ap_absatz": "<path d=\"M2 20.5H12V12.5H22\" stroke-width=\"2\"/><path d=\"M4 15.5C5 6.5 11 4.5 16.5 8.5\" stroke-width=\"1.3\" stroke-dasharray=\"1.6 1.8\"/><path d=\"M13.8 8.6L16.8 8.8L16.4 5.8\" stroke-width=\"1.3\"/>",
	"ap_mauer": "<path d=\"M12 7V17\" stroke-width=\"3.4\"/><path d=\"M2.5 12H6C8 12 8 3 12 3S16 12 18 12H21.5\" stroke-width=\"1.3\" stroke-dasharray=\"1.6 1.8\"/><path d=\"M19.2 9.8L21.6 12L19.2 14.2\" stroke-width=\"1.3\"/>",
	"ap_quer": "<path d=\"M12 2V22\" stroke-width=\"3.4\"/><path d=\"M2.5 12H8M16 12H21.5\" stroke-width=\"1.3\" stroke-dasharray=\"1.6 1.8\"/><path d=\"M19.2 9.8L21.6 12L19.2 14.2\" stroke-width=\"1.3\"/>",
	"ap_fels": "<path d=\"M2 20.5H6V17.5H8.5V14H12V10.5H14V7H22\" stroke-width=\"2\"/><path d=\"M3.5 14.5L10 5.5\" stroke-width=\"1.3\" stroke-dasharray=\"1.6 1.8\"/><path d=\"M7.3 5.9L10.2 5.2L10.8 8.1\" stroke-width=\"1.3\"/>",
	"sprung": "<rect x=\"8\" y=\"5\" width=\"9\" height=\"3.2\" rx=\"1.2\"/><path d=\"M9.5 8.2L7 11M15.5 8.2L18 11\"/><path d=\"M2.5 19C5 9.5 9 13 12 13S19.5 11 21.5 18\" stroke-width=\"1.1\" stroke-dasharray=\"1.6 1.8\"/><path d=\"M19.6 16.6L21.6 18.4L22.8 16\" stroke-width=\"1.3\"/>{boden}",
	# Quad und Mover: Turbo (der Blitz mit Fahrtwind), Sprung auf Federbeinen
	"turbo": "<path d=\"M17 3L10.5 12H15L13.5 21L21.5 9.5H16.5Z\" stroke-width=\"2\"/><path d=\"M2 7.5H9.5M3.5 12H7.5M2 16.5H9.5\" stroke-width=\"1.6\"/>",
	"fz_sprung": "<rect x=\"6\" y=\"3.5\" width=\"12\" height=\"3.6\" rx=\"1.2\"/><circle cx=\"7.5\" cy=\"13.5\" r=\"2.3\"/><circle cx=\"16.5\" cy=\"13.5\" r=\"2.3\"/><path d=\"M7.5 7.1L6 8.4L9 9.6L7.5 11.2M16.5 7.1L15 8.4L18 9.6L16.5 11.2\" stroke-width=\"1.2\"/><path d=\"M7.5 17V19.5M12 15V19.5M16.5 17V19.5\" stroke-width=\"1.1\" stroke-dasharray=\"1.4 1.4\"/>{boden}",
	# ---- Ring --------------------------------------------------------------------------------------------------------------
	"ring": "<path d=\"M12 4L17.7 6.3L20 12L17.7 17.7L12 20L6.3 17.7L4 12L6.3 6.3Z\" stroke-width=\"2.8\"/>"
		+ "<path d=\"M12 4V1.5M20 12H22.5M12 20V22.5M4 12H1.5\" stroke-width=\"1.3\"/>",
	# Im Ring rollen: der Ring mit einem Dreh-Pfeil und dem Boden
	"ring_rollen": "<path d=\"M11 4L16 6L18 11L16 16L11 18L6 16L4 11L6 6Z\" stroke-width=\"2.6\"/>{boden}"
		+ "<path d=\"M19.5 4.5A9 9 0 0 1 21.8 10\" stroke-width=\"1.5\"/><path d=\"M22.6 7.8L21.8 10.4L19.6 9\" stroke-width=\"1.5\"/>",
	# Ring öffnen: der Kreis geht oben auf, die Enden strecken sich
	"oeffnen": "<path d=\"M9 5.2A7.5 7.5 0 1 0 15 5.2\" stroke-width=\"2.8\"/>"
		+ "<path d=\"M9 5.2L5.5 2.5M15 5.2L18.5 2.5\" stroke-width=\"1.6\"/><path d=\"M4 4.5L5.5 2.5L7.8 3\" stroke-width=\"1.3\"/><path d=\"M20 4.5L18.5 2.5L16.2 3\" stroke-width=\"1.3\"/>",
	# ---- Posen (Seitenansicht) ---------------------------------------------------------------------------------------------
	"gerade": "<path d=\"M3 9H21\" stroke-width=\"3\"/>"
		+ "<path d=\"M5 10.5L4.5 20M10 10.5L10 20M14 10.5L14 20M19 10.5L19.5 20\"/>{boden}",
	# Kurve: Draufsicht, die Kette biegt sich (links = nach oben, der Kopf ist rechts)
	"kurve_links": "<path d=\"M2.5 19C8 19 13 17 16.5 13S20.5 6 20.5 3\" stroke-width=\"3\"/>"
		+ "<path d=\"M5 16.5V21.5M10.5 15.5L11.4 20.5M15.3 11.3L19 14.5M18 7.2L22.6 8.6\" stroke-width=\"1.3\"/>",
	"kurve_rechts": "<path d=\"M2.5 5C8 5 13 7 16.5 11S20.5 18 20.5 21\" stroke-width=\"3\"/>"
		+ "<path d=\"M5 7.5V2.5M10.5 8.5L11.4 3.5M15.3 12.7L19 9.5M18 16.8L22.6 15.4\" stroke-width=\"1.3\"/>",
	# Bogen: die Mitte hebt sich wie eine Brücke, die Füsse stehen aussen
	"bogen": "<path d=\"M3 15C6 6 18 6 21 15\" stroke-width=\"3\"/><path d=\"M3.5 15L2.5 20M20.5 15L21.5 20M7 10.5L6.5 20M17 10.5L17.5 20\"/>{boden}",
	# Beine eingeklappt: der Körper liegt am Boden, die Beine liegen als kleine Winkel oben
	"eingeklappt": "<rect x=\"3\" y=\"15.5\" width=\"18\" height=\"4\" rx=\"1.6\"/>{boden}"
		+ "<path d=\"M6 15.5L8.5 11.5L11 15.5M13 15.5L15.5 11.5L18 15.5\"/>",
	# klassisch (Vierbeiner / Sechsbeiner)
	"stehen": "<rect x=\"4\" y=\"8\" width=\"13\" height=\"4.5\" rx=\"1.8\"/><rect x=\"17\" y=\"5.5\" width=\"4.5\" height=\"4\" rx=\"1.2\"/>"
		+ "<path d=\"M6 12.5L6 20M15 12.5L15 20\"/>{boden}",
	"sitzen": "<path d=\"M5 17L15.5 9\" stroke-width=\"4.2\"/><rect x=\"16\" y=\"4\" width=\"4.5\" height=\"4\" rx=\"1.2\"/>"
		+ "<path d=\"M14.5 10.5L15 20M5 17L9 19L5.5 20.5\"/>{boden}",
	# ---- Vierbeiner Pro (23.12.2026) ----------------------------------------------------------------------------------------
	"ducken": "<rect x=\"4\" y=\"12\" width=\"15\" height=\"4\" rx=\"1.6\"/><path d=\"M6 16L2.5 18L6 20.5M17 16L20.5 18L17 20.5\"/>{boden}"
		+ "<path d=\"M11.5 3V9M9 6.5L11.5 9L14 6.5\" stroke-width=\"1.5\"/>",
	"strecken": "<rect x=\"4\" y=\"5\" width=\"15\" height=\"4\" rx=\"1.6\"/><path d=\"M6 9L5.5 20.5M17 9L17.5 20.5\"/>{boden}"
		+ "<path d=\"M11.5 19V12M9 14.5L11.5 12L14 14.5\" stroke-width=\"1.5\"/>",
	"winken": "<rect x=\"2.5\" y=\"10\" width=\"13\" height=\"4\" rx=\"1.6\"/><path d=\"M4.5 14L4 20.5M11 14L11.5 20.5M15 11L19 8L18 3.5\"/>{boden}"
		+ "<path d=\"M20.5 2.5A3 3 0 0 1 21.5 5.5M15.5 5.5A3 3 0 0 1 15.3 2.5\" stroke-width=\"1.2\"/>",
	# Robi (Nr. robi-1), Mensch-Form von der Seite / von vorne; Stösse: Pfeil gegen den Rumpf
	"umschauen": "<circle cx=\"12\" cy=\"9\" r=\"4.5\"/><circle cx=\"12\" cy=\"9\" r=\"1.5\" F/><path d=\"M12 13.5V18M7 21C8 18.6 16 18.6 17 21\"/><path d=\"M5.5 5L2.5 8L5.5 11M18.5 5L21.5 8L18.5 11\" stroke-width=\"1.5\"/>",
	"rennen": "<circle cx=\"15\" cy=\"4\" r=\"2.2\" F/><path d=\"M13.5 7L11 13.5L15.5 16L13.5 21M11 13.5L7.5 17L3 16.5M13.2 8L9 9.5L7.5 12.5M13.2 8L16.5 11L19.5 9.5\"/><path d=\"M2 7H6M1.5 11H4.5\" stroke-width=\"1.2\"/>",
	"hochsprung": "<circle cx=\"9\" cy=\"4\" r=\"2.2\" F/><path d=\"M9 6.8V12L6 14.5L8 17.5M9 12L12 14.5L10.5 17.5M9 8L5 5M9 8L13 5\"/><path d=\"M18.5 17V6M15.8 8.8L18.5 6L21.2 8.8\" stroke-width=\"1.7\"/>{boden}",
	"weitsprung": "<circle cx=\"12.5\" cy=\"4\" r=\"2.2\" F/><path d=\"M11.5 6.8L10 11.5L14.5 13L18 11.5M10 11.5L13.5 14.5L17 14.5M11.2 8L15.5 8.5\"/><path d=\"M2 18.5C5 13.5 6 15.5 9 16.5M18.5 15.5L21.5 18.5M21.5 15.5V18.5H18.5\" stroke-width=\"1.3\"/>{boden}",
	"hindernis": "<circle cx=\"13\" cy=\"3.6\" r=\"2.2\" F/><path d=\"M12 6.4L10.5 10.5L14.5 11.5L17 9.5M10.5 10.5L7 11L5 8.5M11.8 7.5L15.5 7\"/><rect x=\"9\" y=\"15.5\" width=\"6\" height=\"6\" rx=\"0.8\" F/>{boden}",
	"rolle": "<circle cx=\"14.8\" cy=\"16.6\" r=\"2.2\" F/><path d=\"M13.2 14.4C10.5 10.8 5.8 12 5.6 16C5.5 18.2 6.8 19.6 8.8 19.8M8.8 19.8L10.8 15.6L12.2 19.6\"/><path d=\"M4.5 9.5C7 4.5 15.5 3.5 19.5 9.5M20 5.2V9.8H15.4\" stroke-width=\"1.7\"/>{boden}",
	"salto": "<circle cx=\"11.3\" cy=\"10.4\" r=\"2.1\" F/><path d=\"M12.6 12.8C14.6 15.2 18 13.6 17.4 10.8M17.4 10.8L14.2 9.6L17 7\"/><path d=\"M20.4 6.2C17.4 0.9 9 0.6 6 5C4.4 7.4 4.2 10.4 5.2 13.4M2 11.4L5.4 14L7.4 10.4\" stroke-width=\"1.6\"/>{boden}",
	"stoss_vorne": "<circle cx=\"8\" cy=\"4.5\" r=\"2.2\" F/><path d=\"M8 7.5V14L5.5 20.5M8 14L11 20.5\"/><path d=\"M21.5 10.5H12.5M15.5 7.5L12.5 10.5L15.5 13.5\" stroke-width=\"1.7\"/>",
	"stoss_hinten": "<circle cx=\"16\" cy=\"4.5\" r=\"2.2\" F/><path d=\"M16 7.5V14L13 20.5M16 14L18.5 20.5\"/><path d=\"M2.5 10.5H11.5M8.5 7.5L11.5 10.5L8.5 13.5\" stroke-width=\"1.7\"/>",
	"stoss_links": "<circle cx=\"16\" cy=\"4.5\" r=\"2.2\" F/><path d=\"M16 7.5V14M13 9V13.5M19 9V13.5M14.5 14V20.5M17.5 14V20.5\"/><path d=\"M2 10.5H10M7 7.5L10 10.5L7 13.5\" stroke-width=\"1.7\"/>",
	"stoss_rechts": "<circle cx=\"8\" cy=\"4.5\" r=\"2.2\" F/><path d=\"M8 7.5V14M5 9V13.5M11 9V13.5M6.5 14V20.5M9.5 14V20.5\"/><path d=\"M22 10.5H14M17 7.5L14 10.5L17 13.5\" stroke-width=\"1.7\"/>",
	"knie_vorne": "<rect x=\"3\" y=\"6\" width=\"13\" height=\"4\" rx=\"1.6\" F/><path d=\"M14 10L18 15L14 20.5\" stroke-width=\"2\"/><path d=\"M14 10L10 15L14 20.5\" stroke-width=\"1.2\" opacity=\".55\"/><path d=\"M5 10V20.5\" stroke-width=\"1.2\"/>{boden}",
	"knie_hinten": "<rect x=\"8\" y=\"6\" width=\"13\" height=\"4\" rx=\"1.6\" F/><path d=\"M10 10L6 15L10 20.5\" stroke-width=\"2\"/><path d=\"M10 10L14 15L10 20.5\" stroke-width=\"1.2\" opacity=\".55\"/><path d=\"M19 10V20.5\" stroke-width=\"1.2\"/>{boden}",
	"drehen": "<rect x=\"5\" y=\"9.5\" width=\"14\" height=\"5\" rx=\"1.6\" F/><path d=\"M3.5 7.5A9.5 9.5 0 0 1 19.5 5.5\" stroke-width=\"1.7\"/><path d=\"M20 2.2V6H16.2\" stroke-width=\"1.7\"/>"
		+ "<path d=\"M20.5 16.5A9.5 9.5 0 0 1 4.5 18.5\" stroke-width=\"1.7\"/><path d=\"M4 21.8V18H7.8\" stroke-width=\"1.7\"/>",
	"arm_normal": "<rect x=\"2\" y=\"13\" width=\"10\" height=\"4\" rx=\"1.4\" F/><path d=\"M12 15L15 9L18 8.5\" stroke-width=\"1.7\"/><rect x=\"17.5\" y=\"6.5\" width=\"4.5\" height=\"4\" rx=\"1\"/>{boden}",
	"arm_hoch": "<rect x=\"2\" y=\"15\" width=\"10\" height=\"4\" rx=\"1.4\" F/><path d=\"M12 17L13 9L14 4.5\" stroke-width=\"1.7\"/><rect x=\"14\" y=\"2.5\" width=\"4.5\" height=\"4\" rx=\"1\"/><path d=\"M20.5 15V8M18.5 10L20.5 8L22.5 10\" stroke-width=\"1.3\"/>{boden}",
	"arm_tief": "<rect x=\"6\" y=\"5\" width=\"11\" height=\"4\" rx=\"1.4\" F/><path d=\"M17 7L19.5 9L18 14.5H14\" stroke-width=\"1.7\"/><rect x=\"9.5\" y=\"12.5\" width=\"4.5\" height=\"4\" rx=\"1\"/><path d=\"M7 9V20.5\" stroke-width=\"1.3\"/>{boden}",
	"arm_mulde": "<path d=\"M3 9H10V13H21V18H3Z\" stroke-width=\"1.6\"/><path d=\"M20 10.5H13\" stroke-width=\"2.4\"/><path d=\"M17 3V7.5M15 5.5L17 7.5L19 5.5\" stroke-width=\"1.4\"/>",
	"liegen": "<rect x=\"3.5\" y=\"15.5\" width=\"13\" height=\"4\" rx=\"1.6\"/><rect x=\"16.5\" y=\"13\" width=\"4.5\" height=\"4\" rx=\"1.2\"/>"
		+ "<path d=\"M14 19.5L21 20M4.5 19.5L1.5 20\"/>{boden}",
	# ---- Ganze Abläufe -----------------------------------------------------------------------------------------------------
	# Raupenwelle: der Buckel läuft nach vorne (Pfeil)
	"raupenwelle": "<path d=\"M2 19.5C4.5 19.5 5.5 11 8.5 11S12.5 19.5 15 19.5H17\" stroke-width=\"3\"/>"
		+ "<path d=\"M11.5 7.5H20.5M17.8 4.8L20.5 7.5L17.8 10.2\" stroke-width=\"1.6\"/>{boden}",
	# Schlange: Draufsicht, die Kette in S-Form mit Pfeil
	"schlange": "<path d=\"M2.5 16C6 16 6 8 10 8S14 16 17.5 16\" stroke-width=\"3\"/>"
		+ "<path d=\"M17.5 16H21.5M19.5 13.8L21.8 16L19.5 18.2\" stroke-width=\"1.6\"/>",
	# Einrollen: die Kette rollt sich zum Kreis (Spirale + Pfeil)
	"einrollen": "<path d=\"M2.5 20H11A6.5 6.5 0 1 0 6.5 13.5\" stroke-width=\"2.8\"/>"
		+ "<path d=\"M4 11.2L6.5 13.5L9 11.2\" stroke-width=\"1.5\"/>",
	# Aufstehen / Hinlegen: der Körper und ein Pfeil hoch / runter
	"aufstehen": "<rect x=\"3\" y=\"14\" width=\"12\" height=\"3.5\" rx=\"1.5\"/><path d=\"M5 17.5L4 20.5M13 17.5L14 20.5\"/>{boden}"
		+ "<path d=\"M19 18V4M15.8 7.2L19 4L22.2 7.2\" stroke-width=\"1.7\"/>",
	"hinlegen": "<rect x=\"3\" y=\"14\" width=\"12\" height=\"3.5\" rx=\"1.5\"/><path d=\"M5 17.5L4 20.5M13 17.5L14 20.5\"/>{boden}"
		+ "<path d=\"M19 3V17M15.8 13.8L19 17L22.2 13.8\" stroke-width=\"1.7\"/>",
	# ---- Körper verschieben: der Körper mit Pfeilen in alle Richtungen, die Füsse bleiben stehen -----------------------------
	"koerper": "<rect x=\"6\" y=\"8\" width=\"12\" height=\"4\" rx=\"1.6\"/><path d=\"M7.5 12L5 20M16.5 12L19 20\"/>{boden}"
		+ "<path d=\"M12 6.5V1.8M10 3.6L12 1.6L14 3.6\" stroke-width=\"1.4\"/>"
		+ "<path d=\"M4.5 10H1.5M3 8.3L1.3 10L3 11.7M19.5 10H22.5M21 8.3L22.7 10L21 11.7\" stroke-width=\"1.4\"/>",
	# ---- Stil der Gang-KI ----------------------------------------------------------------------------------------------------
	"schnell": "<path d=\"M10 5L17 12L10 19M16 5L23 12L16 19\" stroke-width=\"2\"/><path d=\"M1.5 8H7M3 12H8M1.5 16H7\" stroke-width=\"1.4\"/>",
	"sparsam": "<rect x=\"2.5\" y=\"7\" width=\"17\" height=\"10\" rx=\"2\"/><path d=\"M21.5 10.5V13.5\" stroke-width=\"2.4\"/>"
		+ "<rect x=\"5\" y=\"9.5\" width=\"4\" height=\"5\" rx=\".8\" F/>",
	"sicher": "<path d=\"M12 2.5L20 5.5V11C20 16 16.5 19.5 12 21.5C7.5 19.5 4 16 4 11V5.5Z\"/><path d=\"M8.3 11.8L11 14.5L15.8 9\" stroke-width=\"2\"/>",
	# ---- Strategien der Gang-KI ----------------------------------------------------------------------------------------------
	"normal": "<rect x=\"3\" y=\"9\" width=\"15\" height=\"3.5\" rx=\"1.5\"/><path d=\"M5 12.5L3.5 20M9.5 12.5L11 20M15 12.5L13.5 20\"/>{boden}"
		+ "<path d=\"M19 6H22.5M21 4.3L22.7 6L21 7.7\" stroke-width=\"1.4\"/>",
	"hoch_steigen": "<path d=\"M14 21.5V14H22\" stroke-width=\"1.4\"/><path d=\"M2 21.5H14\" stroke-width=\"1.2\" opacity=\".55\"/>"
		+ "<rect x=\"3\" y=\"6\" width=\"12\" height=\"3.5\" rx=\"1.5\"/><path d=\"M5 9.5L4.5 21M10 9.5L10.5 21M14 9.5L17 11.5L16.5 14\"/>",
	"aufrichten_vorne": "<path d=\"M3 15L18 6\" stroke-width=\"3.2\"/><path d=\"M4.5 15L4 20.5M9 12.5L9.5 20.5M17 6.5L20 9.5\"/>{boden}",
	"bruecke": "<path d=\"M2 21.5H8M16 21.5H22\" stroke-width=\"1.4\"/><path d=\"M8 21.5V23M16 21.5V23\" stroke-width=\"1.2\"/>"
		+ "<path d=\"M3 14C6 6 18 6 21 14\" stroke-width=\"3\"/><path d=\"M3.5 14L4 21.5M20.5 14L20 21.5\"/>",
	"umgehen": "<rect x=\"9\" y=\"9\" width=\"6\" height=\"6\" rx=\"1\" F/><path d=\"M12 21.5C3 21.5 3 4 12 4H17\" stroke-width=\"1.8\"/>"
		+ "<path d=\"M15 1.8L17.3 4L15 6.2\" stroke-width=\"1.6\"/>",
	"einrollen_rollen": "<path d=\"M9 4.5L13.2 6.2L15 10.5L13.2 14.7L9 16.5L4.8 14.7L3 10.5L4.8 6.2Z\" stroke-width=\"2.6\"/>{boden}"
		+ "<path d=\"M17.5 10.5H22.5M20.3 8.3L22.6 10.5L20.3 12.7\" stroke-width=\"1.6\"/>",
	"kriechen_drunter": "<path d=\"M2 7H22\" stroke-width=\"2.4\"/><path d=\"M5 7V3M19 7V3\" stroke-width=\"1.3\"/>"
		+ "<rect x=\"3\" y=\"15\" width=\"16\" height=\"3\" rx=\"1.3\"/><path d=\"M5 18L3 21M10.5 18L9 21M16.5 18L18.5 21\" stroke-width=\"1.4\"/>{boden}",
	# ---- Gelände ---------------------------------------------------------------------------------------------------------------
	"rampe": "<path d=\"M2 20H22V9Z\"/><path d=\"M16.5 20A6 6 0 0 0 16 16.5\" stroke-width=\"1.1\"/>",
	"stufe": "<path d=\"M2 20H11V14.5H22\"/><path d=\"M14 11V13.5M14 11L13 12.2M14 11L15 12.2\" stroke-width=\"1\"/>",
	"stufe_hoch": "<path d=\"M2 20H11V8H22\"/><path d=\"M14 11V17M14 11L13 12.2M14 11L15 12.2M14 17L13 15.8M14 17L15 15.8\" stroke-width=\"1\"/>",
	"treppe": "<path d=\"M2 20H8V16H13V12H18V8H22\"/>",
	"kies": "{boden}<circle cx=\"4.5\" cy=\"19\" r=\"1.6\" F/><circle cx=\"9\" cy=\"19.4\" r=\"1.3\" F/><circle cx=\"13\" cy=\"18.8\" r=\"1.7\" F/>"
		+ "<circle cx=\"17.5\" cy=\"19.3\" r=\"1.3\" F/><circle cx=\"21\" cy=\"19\" r=\"1.4\" F/><circle cx=\"7\" cy=\"16.5\" r=\"1.2\" F/>"
		+ "<circle cx=\"11\" cy=\"16.2\" r=\"1.1\" F/><circle cx=\"15.5\" cy=\"16.4\" r=\"1.3\" F/><circle cx=\"19.4\" cy=\"16.6\" r=\"1.1\" F/>",
	"graben": "<path d=\"M2 12H8V20H16V12H22\"/>",
	"luecke": "<path d=\"M2 12H10V21M14 21V12H22\"/>",
	"luecke_breit": "<path d=\"M2 12H6.5V21M17.5 21V12H22\"/><path d=\"M8.5 9H15.5M8.5 7.8V10.2M15.5 7.8V10.2\" stroke-width=\"1\"/>",
	"rohr": "{boden}<circle cx=\"12\" cy=\"18.2\" r=\"3.3\"/>",
	"rohr_dick": "{boden}<circle cx=\"12\" cy=\"14.8\" r=\"6.7\"/><circle cx=\"12\" cy=\"14.8\" r=\"3.4\" stroke-width=\"1.1\"/>",
	"balken": "{boden}<rect x=\"2\" y=\"6\" width=\"20\" height=\"4\" rx=\"1\"/><path d=\"M5 10V21.5M19 10V21.5\" stroke-width=\"1.4\"/>",
	"geroell": "{boden}<path d=\"M2.5 21.5L4 17L8 16L9.5 21.5Z\" F/><path d=\"M10 21.5L11.5 14.5L16 13.5L17.5 18L16.5 21.5Z\" F/>"
		+ "<path d=\"M18 21.5L19 18.5L22 18L22 21.5Z\" F/>",
	"alle": "<path d=\"M2 20H6V16H9\" stroke-width=\"1.5\"/><path d=\"M9 20H12L15 16\" stroke-width=\"1.5\"/><path d=\"M15 20H22\" stroke-width=\"1.2\" opacity=\".55\"/>"
		+ "<path d=\"M5 6.5L11 10L5 13.5Z\" F/><path d=\"M12 6.5L18 10L12 13.5Z\" F/><path d=\"M20 6.5V13.5\" stroke-width=\"2\"/>",
	# ---- Rund rollen: Methoden und Messreihen ----------------------------------------------------------------------------------
	"stossen": "<path d=\"M10 3.5L15 5.5L17 10.5L15 15.5L10 17.5L5 15.5L3 10.5L5 5.5Z\" stroke-width=\"2.4\"/>{boden}"
		+ "<path d=\"M15.5 16L19.5 21.5\" stroke-width=\"1.6\"/><path d=\"M18.5 8.5H22.5M20.5 6.5L22.6 8.5L20.5 10.5\" stroke-width=\"1.4\"/>",
	"ring_a": "<path d=\"M12 3L17 5L19 10L17 15L12 17L7 15L5 10L7 5Z\" stroke-width=\"2.4\"/>{boden}"
		+ "<path d=\"M7 15L5.5 21.5M17 15L18.5 21.5\" stroke-width=\"1.6\"/>",
	"ring_b": "<circle cx=\"12\" cy=\"11\" r=\"6.5\" stroke-width=\"2.4\"/>{boden}"
		+ "<path d=\"M12 17.5V21.5M12 4.5V1M5.5 11H2M18.5 11H22M7.4 15.6L5 18.3M16.6 15.6L19 18.3M7.4 6.4L5 3.8M16.6 6.4L19 3.8\" stroke-width=\"1.3\"/>",
	"ring_c": "<path d=\"M12 3L17 5L19 10L17 15L12 17L7 15L5 10L7 5Z\" stroke-width=\"2.4\"/>{boden}"
		+ "<path d=\"M7 15L6.5 21.5M12 17L12 21.5M17 15L17.5 21.5\" stroke-width=\"1.4\"/><circle cx=\"6.5\" cy=\"21.4\" r=\"1.1\" F/><circle cx=\"12\" cy=\"21.4\" r=\"1.1\" F/><circle cx=\"17.5\" cy=\"21.4\" r=\"1.1\" F/>",
	"messen": "<circle cx=\"12\" cy=\"13.5\" r=\"8\"/><path d=\"M12 13.5L15.5 9.5\" stroke-width=\"2\"/><path d=\"M10 2.5H14M12 2.5V5.5\" stroke-width=\"1.6\"/>",
	"vergleichen": "<path d=\"M2.5 21H21.5\" stroke-width=\"1.3\"/><rect x=\"4\" y=\"12\" width=\"4\" height=\"9\" F/><rect x=\"10\" y=\"6\" width=\"4\" height=\"15\" F/><rect x=\"16\" y=\"9.5\" width=\"4\" height=\"11.5\" F/>",
	"reihe_hoehe": "<path d=\"M9 3L13 4.6L14.6 8.5L13 12.4L9 14L5 12.4L3.4 8.5L5 4.6Z\" stroke-width=\"2.2\"/>{boden}"
		+ "<path d=\"M19.5 3.5V19.5M17.5 5.5L19.5 3.5L21.5 5.5M17.5 17.5L19.5 19.5L21.5 17.5\" stroke-width=\"1.4\"/>",
	"reihe_spur": "<rect x=\"8\" y=\"3\" width=\"8\" height=\"9\" rx=\"2\"/><path d=\"M8 7.5H5M16 7.5H19\" stroke-width=\"1.3\"/>"
		+ "<path d=\"M3 17H21M5 15L3 17L5 19M19 15L21 17L19 19\" stroke-width=\"1.4\"/>",
	# ---- Allgemein ------------------------------------------------------------------------------------------------------------
	"stopp": "<rect x=\"6\" y=\"6\" width=\"12\" height=\"12\" rx=\"1.5\" F/>",
	"abbrechen": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5\" stroke-width=\"2\"/>",
	"neu_aufstellen": "<path d=\"M19.5 9A8 8 0 1 0 20 14\" stroke-width=\"1.8\"/><path d=\"M20.5 4.5V9.5H15.5\" stroke-width=\"1.8\"/>"
		+ "<rect x=\"8.5\" y=\"10\" width=\"7\" height=\"2.6\" rx=\"1\" F/><path d=\"M9.5 12.6L9 16M14.5 12.6L15 16\" stroke-width=\"1.3\"/>",
	"startwerte": "<path d=\"M4.5 9A8 8 0 1 1 4 14\" stroke-width=\"1.8\"/><path d=\"M3.5 4.5V9.5H8.5\" stroke-width=\"1.8\"/>"
		+ "<path d=\"M12 7.5V12.5L15 14.5\" stroke-width=\"1.6\"/>",
	"vergessen": "<path d=\"M4 6.5H20M9.5 6.5V4H14.5V6.5\"/><path d=\"M6 6.5L7 20.5H17L18 6.5\"/><path d=\"M10 10V17M14 10V17\" stroke-width=\"1.3\"/>",
	"belegung": "<path d=\"M7 8H17C20 8 22 11 22 15C22 18 20.5 19.5 19 19.5C17.5 19.5 16.5 17.5 15.5 16H8.5C7.5 17.5 6.5 19.5 5 19.5C3.5 19.5 2 18 2 15C2 11 4 8 7 8Z\"/>"
		+ "<path d=\"M7 11V14.5M5.2 12.8H8.8\" stroke-width=\"1.4\"/><circle cx=\"16\" cy=\"11.8\" r=\"1\" F/><circle cx=\"18\" cy=\"13.8\" r=\"1\" F/>"
		+ "<path d=\"M12 8V4.5H15\" stroke-width=\"1.3\"/>",
	"gehen": "<rect x=\"3\" y=\"6\" width=\"15\" height=\"3.5\" rx=\"1.5\"/><path d=\"M5 9.5L7.5 14.5L5.5 20M10.5 9.5L9 14.5L11 20M15.5 9.5L17.5 14.5L15.5 20\"/>{boden}",
	"steuerung": "<rect x=\"4\" y=\"16\" width=\"16\" height=\"4.5\" rx=\"1.5\"/><path d=\"M12 16L14 8\" stroke-width=\"2\"/><circle cx=\"14.5\" cy=\"6\" r=\"3.2\" F/>",
	# ---- Ansichten und Felder -------------------------------------------------------------------------------------------------
	"v_frei": "<path d=\"M12 6L18 9V15L12 18L6 15V9Z\"/><path d=\"M6 9L12 12L18 9M12 12V18\" stroke-width=\"1.3\"/>"
		+ "<path d=\"M3.5 17A10 10 0 0 0 20.5 17\" stroke-width=\"1.4\"/><path d=\"M18.3 16.4L20.6 17L21 14.7\" stroke-width=\"1.4\"/>",
	"v_seite": "<rect x=\"10\" y=\"9\" width=\"11\" height=\"4\" rx=\"1.5\"/><path d=\"M12 13V19M19 13V19\" stroke-width=\"1.4\"/>{boden}"
		+ "<path d=\"M1.8 11C3 8.5 6 8.5 7.2 11C6 13.5 3 13.5 1.8 11Z\" stroke-width=\"1.3\"/><circle cx=\"4.5\" cy=\"11\" r=\"1\" F/>",
	"v_oben": "<path d=\"M9.3 4C10 2 14 2 14.7 4C14 6 10 6 9.3 4Z\" stroke-width=\"1.3\"/><circle cx=\"12\" cy=\"4\" r=\".9\" F/>"
		+ "<rect x=\"5\" y=\"12\" width=\"14\" height=\"5\" rx=\"1.5\"/><path d=\"M7 12V9.5M12 12V9.5M17 12V9.5M7 17V19.5M12 17V19.5M17 17V19.5\" stroke-width=\"1.3\"/>",
	"v_roboter": "<rect x=\"3\" y=\"7\" width=\"13\" height=\"10\" rx=\"2\"/><path d=\"M16 10.5L21 7.5V16.5L16 13.5\"/><circle cx=\"9.5\" cy=\"12\" r=\"2.4\"/>",
	"bild_klein": "<rect x=\"2.5\" y=\"4.5\" width=\"19\" height=\"15\" rx=\"2\"/><rect x=\"12\" y=\"12\" width=\"7\" height=\"5\" rx=\"1\" F/>",
	"info": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"7.6\" r=\"1.3\" F/><path d=\"M12 11V17\" stroke-width=\"2.2\"/>",
	"bedienfeld": "<rect x=\"2.5\" y=\"4.5\" width=\"19\" height=\"15\" rx=\"2\"/><rect x=\"14\" y=\"4.5\" width=\"7.5\" height=\"15\" rx=\"1\" F/>",
	# ---- Ansichtsart (Text / Symbol + Text / nur Symbol) ---------------------------------------------------------------------
	"modus_text": "<path d=\"M3 7H21M3 12H21M3 17H14\" stroke-width=\"2\"/>",
	"modus_beide": "<rect x=\"2.5\" y=\"6.5\" width=\"8\" height=\"11\" rx=\"1.5\"/><path d=\"M4.5 15L6.5 10.5L8.5 15\" stroke-width=\"1.2\"/><path d=\"M13.5 9H21.5M13.5 14H19\" stroke-width=\"2\"/>",
	"modus_symbol": "<rect x=\"5\" y=\"4\" width=\"14\" height=\"16\" rx=\"2\"/><path d=\"M8 16.5L12 8L16 16.5\" stroke-width=\"1.6\"/>",
	# ---- Wanderwagen Schritt 2 (Nr. robi-4): Fahrart, Gangart am Zugbügel, Zelt; der Wagen von der Seite, vorne = rechts ------------
	"w_ziehen": "<rect x=\"2\" y=\"11\" width=\"9\" height=\"4.5\" rx=\"1\"/><circle cx=\"6\" cy=\"18\" r=\"2.8\"/><path d=\"M11 13L18 10.5\"/><circle cx=\"19\" cy=\"4.5\" r=\"2\" F/><path d=\"M19 7V13.5L17 20.5M19 13.5L21.5 20.5\"/>",
	"w_mitfahren": "<rect x=\"2\" y=\"12.5\" width=\"15\" height=\"3.5\" rx=\"1\"/><circle cx=\"6.5\" cy=\"18.5\" r=\"2.8\"/><circle cx=\"20\" cy=\"19.3\" r=\"2\"/><path d=\"M17 14.5L20 17\"/><circle cx=\"8\" cy=\"3.8\" r=\"2\" F/><path d=\"M8 6.3V12L14.5 12.5L17.5 17M8 8.5L14 9.5\"/>",
	"w_buegel": "<rect x=\"10\" y=\"12\" width=\"10\" height=\"4\" rx=\"1\"/><circle cx=\"14\" cy=\"18.5\" r=\"2.6\"/><circle cx=\"21\" cy=\"19.5\" r=\"1.6\"/><path d=\"M10 13L7.5 9.5H5\"/><circle cx=\"3.5\" cy=\"4\" r=\"2\" F/><path d=\"M3.5 6.5V13L2 20.5M3.5 13L6.5 20.5M3.5 8.5L6 9.5\"/>",
	"w_gehen": "<circle cx=\"12\" cy=\"4\" r=\"2.2\" F/><path d=\"M12 7V13.5L9 20.5M12 13.5L15.5 20.5M12 8.5L8.5 12M12 8.5L15.5 11.5\"/>{boden}",
	"w_joggen": "<circle cx=\"15\" cy=\"4\" r=\"2.2\" F/><path d=\"M13.5 7L11.5 13L15.5 15.5L14 20.5M11.5 13L8 16.5L4 15.5M13.2 8L9 10L8 13M13.2 8L17 11L19.5 9\"/>{boden}",
	"w_skates": "<circle cx=\"14\" cy=\"4\" r=\"2.2\" F/><path d=\"M13 6.8L10.5 12L14.5 14.5L14 18H17M10.5 12L6 16.5L3.5 15M12.5 8L17 10.5\"/><circle cx=\"13.5\" cy=\"20\" r=\"1\" F/><circle cx=\"17.5\" cy=\"20\" r=\"1\" F/>",
	"w_zelt": "<path d=\"M2 15C2 5 22 5 22 15Z\"/><path d=\"M9 15C9 10 15 10 15 15\" stroke-width=\"1.4\"/><path d=\"M3.5 15V20.5M20.5 15V20.5\"/><circle cx=\"12\" cy=\"18.5\" r=\"2.3\"/>",
}

# Symbol-Schlüssel für Einträge, deren Namen anders heissen (Gangarten / Posen / Abläufe / Methoden)
const ALIAS := {"krabbeln": "kriechen_drunter", "klettern": "hoch_steigen", "block_20": "stufe_hoch", "block_24": "stufe_hoch", "block_28": "stufe_hoch", "treppe_hoch": "treppe", "a": "ring_a", "b": "ring_b", "c": "ring_c", "frei": "v_frei", "seite": "v_seite", "oben": "v_oben",
		"roboter": "v_roboter", "eine": "messen", "hoehe": "reihe_hoehe", "spur": "reihe_spur"}

static var _cache := {}


static func key(k: String) -> String:
	return str(ALIAS.get(k, k))


static func has(k: String) -> bool:
	return SYM.has(key(k)) or k.begins_with("modell_")


static func svg(k: String, col := "#fff") -> String:
	"""the whole SVG of a symbol (white unless col); models «modell_8» … «modell_k6» are drawn from their number"""
	var body := ""
	if k.begins_with("modell_"):
		body = _modell(k.substr(7))
	else:
		body = str(SYM.get(key(k), ""))
	if body == "":
		return ""
	for t in TEILE:
		body = body.replace("{" + t + "}", TEILE[t])
	body = body.replace(" F/>", " " + TEILE["f"] + "/>")
	body = body.replace("#fff", col)
	return KOPF % col + body + FUSS


static func textur(k: String, px: int, col := "#fff") -> ImageTexture:
	"""the symbol as a texture of px × px (cached); null if unknown"""
	var ck := "%s|%d|%s" % [k, px, col]
	if _cache.has(ck):
		return _cache[ck]
	var s := svg(k, col)
	if s == "":
		return null
	var img := Image.new()
	if img.load_svg_from_string(s, px / 24.0) != OK:
		return null
	var tex := ImageTexture.create_from_image(img)
	_cache[ck] = tex
	return tex


static func _modell(id: String) -> String:
	"""a model seen from above, head to the right: n segments with a leg on each side, or one body with 4 / 6 legs"""
	var out := ""
	if id.is_valid_int():
		# the chain along a slanted line, so even 8 segments stay apart at small size (not a bar code); foot dots at the sides
		var n := clampi(int(id), 1, 8)
		var p0 := Vector2(2.5, 18.5)
		var p1 := Vector2(20.5, 6.0)
		var dir := (p1 - p0).normalized()
		var nrm := Vector2(-dir.y, dir.x)
		var gap := 1.0
		var seg := ((p1 - p0).length() - gap * (n - 1)) / n
		var ang := rad_to_deg(dir.angle())
		for i in n:
			var c := p0 + dir * (i * (seg + gap) + seg / 2.0)
			out += "<rect x=\"%.2f\" y=\"%.2f\" width=\"%.2f\" height=\"5\" rx=\"0.9\" transform=\"rotate(%.2f %.2f %.2f)\" F/>" % [
					c.x - seg / 2.0, c.y - 2.5, seg, ang, c.x, c.y]
			for sd in [-1.0, 1.0]:
				var f: Vector2 = c + nrm * float(sd) * 4.6
				out += "<circle cx=\"%.2f\" cy=\"%.2f\" r=\"0.95\" F/>" % [f.x, f.y]
		var h := p1 + dir * 2.0
		out += "<circle cx=\"%.2f\" cy=\"%.2f\" r=\"1.1\" F/>" % [h.x, h.y]
		return out
	if id == "wagen":                                   # Wanderwagen (22.12.2026), from the side: box, wheel, drawbar, hiker
		return "<rect x=\"1.5\" y=\"11\" width=\"10.5\" height=\"5\" rx=\"1\" F/><circle cx=\"5.2\" cy=\"17.6\" r=\"3\"/><path d=\"M12 12.5L19 9.5\" stroke-width=\"1.4\"/>" \
				+ "<circle cx=\"19.8\" cy=\"4.2\" r=\"1.6\" F/><path d=\"M19.8 6.5V13L17.8 20.5M19.8 13L21.8 20.5\"/>"
	if id in ["q4", "mover"]:                          # vehicles (Besitzer 21.12.2026 Nr. 46): body, head, 4 / 6 wheels
		out += "<rect x=\"5\" y=\"8\" width=\"14\" height=\"8\" rx=\"1.5\" F/><rect x=\"17\" y=\"10.2\" width=\"3.4\" height=\"3.6\" rx=\"1\"/>"
		var xs := [5.5, 12.0, 18.5] if id == "mover" else [7.0, 17.0]
		for x in xs:
			out += "<rect x=\"%.1f\" y=\"3\" width=\"4.6\" height=\"3.6\" rx=\"1\" F/><rect x=\"%.1f\" y=\"17.4\" width=\"4.6\" height=\"3.6\" rx=\"1\" F/>" % [x - 2.3, x - 2.3]
		return out
	if id == "kp":                                      # Vierbeiner Pro (23.12.2026), from the side like its sketch: knees out, camera arm
		return "<rect x=\"3.5\" y=\"8\" width=\"13\" height=\"4.4\" rx=\"1.2\" F/><path d=\"M5.2 12L2.8 16L5.2 20M14.8 12L17.2 16L14.8 20\" stroke-width=\"1.7\"/>" \
				+ "<path d=\"M3.6 20.8H6.8M13.2 20.8H16.4\" stroke-width=\"1.6\"/><path d=\"M16.5 9.6L18.8 5.4L20.4 4\" stroke-width=\"1.3\"/><rect x=\"19.8\" y=\"2.2\" width=\"3.4\" height=\"2.8\" rx=\"0.7\" F/>"
	if id == "robi":                                    # Robi, walking to the right: head, trunk with backpack, arms, legs
		return "<circle cx=\"13\" cy=\"3.8\" r=\"2.2\" F/><rect x=\"10.8\" y=\"6.8\" width=\"4.2\" height=\"7\" rx=\"1.4\" F/><rect x=\"6.6\" y=\"7.2\" width=\"3.2\" height=\"5.6\" rx=\"1\" stroke-width=\"1.3\"/>" \
				+ "<path d=\"M12.4 14L9.8 17.4L7.8 21M13.4 14L15.8 17.2L16.2 21H18.4M7.8 21H9.6\" stroke-width=\"1.8\"/><path d=\"M14.8 8L17.6 10.6L19.4 9.4\" stroke-width=\"1.5\"/>"
	var legs := 3 if id in ["k6", "sechs"] else 2
	out += "<rect x=\"4\" y=\"9\" width=\"13\" height=\"6\" rx=\"2\" F/><rect x=\"17.5\" y=\"9.8\" width=\"4\" height=\"4.4\" rx=\"1.2\"/>"
	for i in legs:
		var x := 6.0 + i * 9.0 / maxf(1.0, legs - 1)
		out += "<path d=\"M%.1f 9L%.1f 4.5L%.1f 3.5M%.1f 15L%.1f 19.5L%.1f 20.5\" stroke-width=\"1.3\"/>" % [x, x - 1.0, x + 0.6, x, x - 1.0, x + 0.6]
	return out
