extends RefCounted
## Gehäuse v5.1 für die Werkstatt (werkstatt.gd) – erzeugt von werkzeuge/gehaeuse_bauen.py aus
## hardware/gehaeuse/bau.json. NICHT VON HAND ÄNDERN (Texte dort ändern, dann «gehaeuse_bauen.py --texte»).
## Texte deutsch (T.t übersetzt sie, Übersetzungen kommen aus bau.json in i18n/texte.json).

const QUELLE_SHA := "23306174c83673bef35789346ecb6c490b84640ec7d825af147f0cb44bb56bd0"
const VERSION := "6.3.6"
const KOPF_FARBE := "#f59a4a"   # Kopfteil (dreht / neigt) in MoveEye-Orange
const KOPF_TEILE := ["turntable", "yoke", "arm2", "head", "side", "lamp1", "lamp2", "head52"]
const GRAU := "#9a9ea3"   # Unterteil, Deckel, Zwischenboden, Füsse, Stopfen
const GRAU_TEILE := ["tub", "tub52", "lid", "shelf", "feet", "plug", "plug52", "sdplug", "resplug", "wplug", "sockel", "irplug", "feet2", "feet3", "feet4", "thplug", "dsplug", "rlplug", "micplug", "llplug", "tub53", "lid53", "hatch", "duct", "holder", "feet53", "feet53_2", "feet53_3", "feet53_4"]
const MASSE := "Unterteil 183 × 97 × 71,5 mm (mit Füssen 77,5 mm), Gesamthöhe ca. 161 mm, Kopf 58 × 58 mm"
# Materialliste: id -> [Menge, Bezeichnung, Teilenummer, Gruppe]
const BOM := {
	"pi5": ["1×", "Raspberry Pi 5", "SC1112 (8 GB), SC1111 (4 GB)", "Rechner"],
	"cooler": ["1×", "Raspberry Pi Active Cooler (Lüfter)", "SC1148", "Rechner"],
	"sd": ["1×", "microSD 64 GB, A2", "SanDisk Extreme SDSQXAH-064G-GN6MA", "Rechner"],
	"cam": ["1×", "Camera Module 3 NoIR", "SC0873", "Kopf: Kameras, Schwenken / Neigen"],
	"camcable": ["1×", "Kamerakabel Pi 5, 500 mm (22→15-polig)", "SC1130", "Kopf: Kameras, Schwenken / Neigen"],
	"therm": ["1×", "Waveshare Thermal-90 Camera Module", "Waveshare SKU 31941", "Kopf: Kameras, Schwenken / Neigen"],
	"servo": ["2×", "Servo MG90S (Metallgetriebe)", "TowerPro MG90S", "Kopf: Kameras, Schwenken / Neigen"],
	"pca": ["1×", "PCA9685 16-Kanal-PWM-Modul", "Adafruit 815", "Kopf: Kameras, Schwenken / Neigen"],
	"elko": ["1×", "Elko 470 µF / 10 V", "470 µF ≥10 V", "Kopf: Kameras, Schwenken / Neigen"],
	"bbs": ["~30×", "Softair-Kugeln 6 mm (0,20 g)", "BB 6 mm 0,20 g", "Kopf: Kameras, Schwenken / Neigen"],
	"fett": ["1×", "Silikon- oder Lagerfett", "", "Kopf: Kameras, Schwenken / Neigen"],
	"ups": ["1×", "Geekworm X1206 V2.0 (4 × 21700 parallel, 5,1 V / 6 A)", "Geekworm X1206 V2.0", "Strom"],
	"cells": ["4×", "Li-Ion-Akku 21700, Flat Top, ungeschützt", "Samsung INR21700-50E", "Strom"],
	"charger": ["1×", "Pololu D36V50F5 (nur ohne Akku: 12–40 V → 5 V an den Pi)", "Pololu #4091", "Strom"],
	"buck": ["1×", "Step-Down 6–36 V → 5 V 4 A (nur ohne Akku: Servos, Licht, Verstärker)", "Bastelgarage 424274", "Strom"],
	"gx16": ["1×", "GX16 4-polig: Einbaubuchse + Stecker (Ladebuchse)", "Bastelgarage 420241", "Strom"],
	"fuse": ["1×", "Sicherungshalter fliegend + Sicherung 5 A", "Mini-Kfz (ATM) 5 A", "Strom"],
	"fuse2": ["1×", "Flachsicherung 5 A mit Halter (5,1-V-Ausgang XH des X1206 → Servos, Licht, Verstärker)", "Mini-Kfz (ATM) 5 A", "Strom"],
	"usbc": ["1×", "USB-C-Stecker zum Anlöten (D36V50F5 → USB-C des Pi, nur ohne Akku)", "USB-C Plug Breakout", "Strom"],
	"buck_dev": ["1×", "Step-Down 6–36 V → 5 V 4 A (nur ohne Akku: Servos, Licht, Verstärker)", "Bastelgarage 424274", "Strom"],
	"dcplug": ["1×", "DC-Stecker 5,5/2,1 mm mit Kabel (Sicherung → DC-Eingang des X1206)", "", "Strom"],
	"xhkabel": ["2×", "Kabel XH2.54 2-polig (5,1-V-Ausgang und PSW des X1206)", "JST XH 2.54", "Strom"],
	"psw": ["1×", "Taster 12 mm, IP67, Schliesser: Ein/Aus am PSW des X1206 (Reserve-Öffnung hinten statt Blindstopfen 17)", "", "Strom"],
	"chled": ["1×", "Lade-LED 3 mm + 330 Ω + Lichtleiter", "LED 3 mm grün, 330 Ω, PMMA 3 mm", "Strom"],
	"cled": ["1×", "RGB-Lade-LED 5 mm diffus, gemeinsame Kathode + Vorwiderstände 150 / 47 / 47 Ω", "OEM RGB LED Diffuse 5mm 4 Pin Common Cathode (Galaxus / Digitec 5998208); Widerstände 1/4 W: rot 150 Ω, grün 47 Ω, blau 47 Ω", "Strom"],
	"ledw": ["1×", "Scheinwerfer-Modul weiss, Ø 18,8 × 14 mm", "Ø 18,8 mm", "Licht an der Gabel"],
	"ledir": ["1×", "Scheinwerfer-Modul Infrarot 850 nm", "Ø 18,8 mm, 850 nm", "Licht an der Gabel"],
	"mosfet": ["2×", "MOSFET-Modul 1-Kanal (2 × AOD4184 parallel), Logic-Level", "Bastelgarage 420985", "Licht an der Gabel"],
	"res": ["2×", "Vorwiderstand 2 W für die LEDs", "", "Licht an der Gabel"],
	"spk": ["1×", "Runder Lautsprecher Ø 40 mm, 4 Ω, 3 W (z. B. XLY)", "", "Audio"],
	"pam": ["1×", "Verstärkermodul PAM8403", "PAM8403", "Audio"],
	"sound": ["1×", "USB-Soundkarte", "C-Media CM108", "Audio"],
	"mic": ["1×", "USB-Mikrofon (Mini)", "", "Audio"],
	"usbext": ["1×", "USB-A-Verlängerung, ca. 15 cm", "", "Audio"],
	"foam": ["1×", "Schaumstoff für das Mikrofon", "", "Audio"],
	"pir": ["1×", "Mini-PIR AS312", "Bastelgarage 420448", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"mpu": ["1×", "Lagesensor MPU-6050", "GY-521", "Sensoren"],
	"petg": ["~1 kg", "PETG-Filament", "Bambu PETG HF", "Kabel, Druck, Notfall"],
	"litze": ["1×", "Litze 0,5 mm², Dupont-/JST-Kabel, Schrumpfschlauch", "20 AWG", "Kabel, Druck, Notfall"],
	"hdmi": ["1×", "Micro-HDMI-auf-HDMI-Kabel", "", "Kabel, Druck, Notfall"],
	"hub": ["1×", "USB-Hub, 4 Anschlüsse, kompakt", "max. 56 × 22 × 14 mm", "Audio"],
	"ds18": ["1×", "Temperaturfühler DS18B20 wasserdicht", "DS18B20 Ø 6 mm", "Sensoren"],
	"bme": ["1×", "Luftdrucksensor BME280", "0x76 / 0x77", "Sensoren"],
	"relay": ["1×", "Relaismodul 1-Kanal, 5 V", "", "Sensoren"],
	"m12": ["1×", "Kabelverschraubung M12 (Relais-Ausgang)", "Bastelgarage 420032", "Sensoren"],
	"ina": ["1×", "Strommesser INA219 (optional, Solar)", "0x44", "Strom"],
	"lte": ["1×", "USB-Stick LTE/GPS", "", "Später"],
	"camwide": ["1×", "Camera Module 3 Wide NoIR", "SC0874", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"irmod": ["1×", "IR-LED-Modul 850 nm mit 120°-Linse (Ø ca. 18,8 mm, nachmessen)", "850 nm, 120°", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"m2": ["4×", "Schraube M2 × 6, selbstschneidend (Weitwinkel-Kamera)", "M2 × 6", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"sdext": ["1×", "microSD-Verlängerung 15 cm mit Einbau-Kartenhalter (Platine ca. 22 × 15 mm, 2 Löcher M2,5 im Abstand 18 mm)", "15 cm", "Rechner"],
	"mosfet3": ["1×", "3. MOSFET-Modul (AOD4184) für das IR-Modul 120° (bzw. die IR-LED 5 mm), Kanal 4", "Bastelgarage 420985", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"irled5": ["1×", "IR-LED 5 mm, 850 nm", "", "Variante v5.2 (Weitwinkel-Kamera, eigenes Unterteil)"],
	"res_ir": ["1×", "Vorwiderstand 2 W für das IR-Modul 120°", "", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"taster": ["2×", "Taster 12 mm, IP67", "", "Strom"],
	"sled": ["1×", "RGB-LED 5 mm mit Diffusor «Blinki-Auge»", "", "Licht an der Gabel"],
	"camcable2": ["1×", "Kamerakabel Pi 5, 200 mm (CAM1)", "SC1129", "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR"],
	"psu12": ["1×", "Netzteil 12 V, mind. 3 A, mit GX16-Stecker verlötet", "", "Strom"],
	"psu12_dev": ["1×", "Netzteil 12 V, mind. 3 A, mit GX16-Stecker verlötet – Entwicklung", "", "Strom"],
	"lader12": ["1×", "Ladequelle: Netzteil 12 V, mind. 3 A, mit GX16-Stecker verlötet (lädt über den DC-Eingang des X1206, 9–18 V)", "", "Strom"],
	"solar": ["1×", "Solarpanel 30 W, 18 V – nur über den Regler (Leerlauf über 18 V), Kabel an den Regler", "", "Strom"],
	"solarreg": ["1×", "Solar-Regler (MPPT) zwischen Panel und GX16: Eingang 18 V, Ausgang 12 V konstant (höchstens 18 V), mind. 2 A", "", "Strom"],
	"motorhat": ["1×", "Motor-HAT (Adafruit DC & Stepper Motor HAT, I2C 0x60)", "Adafruit 2348", "Mover"],
	"chassis": ["1×", "Kettenfahrwerk mit 2 DC-Motoren", "", "Mover"],
	"schrauben": ["1 Set", "Schraubensatz M2 / M2,5 / M3 mit Muttern und Scheiben", "", "Kabel, Druck, Notfall"],
	"psu_pi": ["1×", "Raspberry Pi 27-W-USB-C-Netzteil (Entwicklung)", "SC1153", "Strom"],
	"insert": ["12× (Pack 50–100)", "Gewindeeinsätze M3 × 5,7 aus Messing (Heat-Set), z. B. ruthex RX-M3x5.7 – 6 Deckel, 2 Zwischenboden, 4 Akkuklappe; Bohrung Ø 4,0 nach Herstellerangabe", "ruthex RX-M3x5.7", "Gehäuse: Lager, Schrauben, Einsätze, Dichtung"],
	"tripodscrew": ["1×", "Rändelschraube 1/4\"-20 × 16 mm (Halter → Stativmutter)", "1/4\"-20 × 16", "Befestigung (Stativ, Wand, Baum)"],
	"strap": ["1×", "Spanngurt 25 mm, ca. 1,5 m (Baum; Klemmschloss)", "25 mm", "Befestigung (Stativ, Wand, Baum)"],
	"wallscrew": ["4×", "Schrauben 4–5 mm mit Dübeln (Wand)", "4–5 mm", "Befestigung (Stativ, Wand, Baum)"],
	"ties": ["1 Pack", "Kabelbinder 2,5–3,6 mm (Zugentlastung der Kabel)", "≤ 3,6 mm", "Kabel, Druck, Notfall"],
	"ductfoam": ["1×", "Moosgummi-Streifen 3 × 10 mm, selbstklebend (Luftkanal auf dem Kühler, Pad unter dem Deckel)", "3 × 10 mm", "Rechner"],
}
# Teile: [id, Art (druck | teil | kabel | v52), Name, Materialliste-id, Montageschritt (0 = keiner), Druckdatei,
#         ersetzt (v5.2: dieses Teil von v5.1, sonst "")]
const TEILE := [
	["tub", "druck", "01 Unterteil", "petg", 2, "01_Unterteil", ""],
	["feet", "druck", "11 Füsse (4×)", "petg", 2, "11_Fuss_4x", ""],
	["feet2", "druck", "11 Fuss (2 von 4)", "petg", 2, "11_Fuss_4x", ""],
	["feet3", "druck", "11 Fuss (3 von 4)", "petg", 2, "11_Fuss_4x", ""],
	["feet4", "druck", "11 Fuss (4 von 4)", "petg", 2, "11_Fuss_4x", ""],
	["tripod", "teil", "Stativmutter 1/4\"", "", 2, "", ""],
	["speaker", "teil", "Runder Lautsprecher Ø 40 mm, 4 Ω, 3 W (z. B. XLY)", "spk", 2, "", ""],
	["pca", "teil", "PCA9685 16-Kanal-PWM-Modul", "pca", 3, "", ""],
	["elko", "teil", "Elko 470 µF / 10 V", "elko", 3, "", ""],
	["pir", "teil", "Mini-PIR AS312", "pir", 3, "", ""],
	["mic", "teil", "USB-Mikrofon (Mini)", "mic", 3, "", ""],
	["ups", "teil", "Geekworm X1206 V2.0 mit 4 Akkus 21700 (Modell zeigt noch das UPS HAT (E) – nachmessen)", "ups", 4, "", ""],
	["pi", "teil", "Raspberry Pi 5", "pi5", 4, "", ""],
	["cooler", "teil", "Raspberry Pi Active Cooler (Lüfter)", "cooler", 4, "", ""],
	["shelf", "druck", "09 Zwischenboden", "petg", 5, "09_Zwischenboden", ""],
	["charger", "teil", "Pololu D36V50F5 (nur ohne Akku: 12–40 V → 5 V an den Pi)", "charger", 5, "", ""],
	["pam", "teil", "Verstärkermodul PAM8403", "pam", 5, "", ""],
	["ina", "teil", "Strommesser INA219 (optional, Solar)", "ina", 5, "", ""],
	["mosfet", "teil", "MOSFET-Modul 1-Kanal (2 × AOD4184 parallel), Logic-Level", "mosfet", 6, "", ""],
	["buck", "teil", "Step-Down 6–36 V → 5 V 4 A (nur ohne Akku: Servos, Licht, Verstärker)", "buck", 6, "", ""],
	["relay", "teil", "Relaismodul 1-Kanal, 5 V", "relay", 6, "", ""],
	["hub", "teil", "USB-Hub, 4 Anschlüsse, kompakt", "hub", 6, "", ""],
	["soundcard", "teil", "USB-Soundkarte", "sound", 6, "", ""],
	["mpu", "teil", "Lagesensor MPU-6050", "mpu", 6, "", ""],
	["bme", "teil", "Luftdrucksensor BME280", "bme", 6, "", ""],
	["cable_usb", "kabel", "USB-Kabel Pi → Hub", "hub", 6, "", ""],
	["cable_power", "kabel", "Stromkabel", "litze", 6, "", ""],
	["jacks", "teil", "GX16 4-polig: Einbaubuchse + Stecker (Ladebuchse)", "gx16", 7, "", ""],
	["fuse", "teil", "Sicherungshalter fliegend + Sicherung 5 A", "fuse", 7, "", ""],
	["ledlight", "teil", "Lade-LED 3 mm + 330 Ω + Lichtleiter", "chled", 7, "", ""],
	["relayjack", "teil", "Kabelverschraubung M12 (Relais-Ausgang)", "m12", 7, "", ""],
	["probe", "teil", "Temperaturfühler DS18B20 wasserdicht", "ds18", 7, "", ""],
	["lid", "druck", "02 Deckel mit Laufring", "petg", 8, "02_Deckel_mit_Laufring", ""],
	["servo1", "teil", "Pan-Servo MG90S", "servo", 8, "", ""],
	["balls", "teil", "Softair-Kugeln 6 mm (0,20 g)", "bbs", 8, "", ""],
	["horn1", "teil", "Servohorn Pan (im Drehteller)", "servo", 8, "", ""],
	["turntable", "druck", "03 Drehteller", "petg", 8, "03_Drehteller", ""],
	["yoke", "druck", "04 Gabel mit Arm 1", "petg", 9, "04_Gabel_mit_Arm1", ""],
	["horn2", "teil", "Servohorn Tilt (in Arm 1)", "servo", 9, "", ""],
	["therm", "teil", "Waveshare Thermal-90 Camera Module", "therm", 10, "", ""],
	["cam3", "teil", "Camera Module 3 NoIR", "cam", 10, "", ""],
	["servo2", "teil", "Tilt-Servo MG90S", "servo", 10, "", ""],
	["head", "druck", "06 Kamerakopf", "petg", 10, "06_Kamerakopf", ""],
	["side", "druck", "07 Seitendeckel", "petg", 10, "07_Seitendeckel", ""],
	["arm2", "druck", "05 Arm 2 (Lagerseite)", "petg", 11, "05_Arm2_Lagerseite", ""],
	["lamp1", "druck", "08 Lampenhalter Arm 1 (weiss)", "petg", 12, "08_Lampenhalter_2x", ""],
	["lamp2", "druck", "08 Lampenhalter Arm 2 (IR)", "petg", 12, "08_Lampenhalter_2x", ""],
	["alu", "teil", "LED-Platinen der Scheinwerfer", "res", 12, "", ""],
	["lens_w", "teil", "Scheinwerfer-Modul weiss, Ø 18,8 × 14 mm", "ledw", 12, "", ""],
	["lens_ir", "teil", "Scheinwerfer-Modul Infrarot 850 nm", "ledir", 12, "", ""],
	["cable_cam", "kabel", "Kamerakabel (Flachkabel)", "camcable", 13, "", ""],
	["cable_servo", "kabel", "Servokabel", "servo", 13, "", ""],
	["plug", "druck", "10 HDMI-Stopfen", "petg", 13, "10_HDMI_Stopfen", ""],
	["wide", "v52", "Weitwinkel-Kamera (Stirnwand, 12° nach unten)", "camwide", 3, "", ""],
	["irled", "v52", "IR-LED-Modul 120° (Stirnwand)", "irmod", 3, "", ""],
	["buttons", "v52", "Taster 12 mm, IP67", "taster", 7, "", ""],
	["sled", "v52", "RGB-LED 5 mm mit Diffusor «Blinki-Auge»", "sled", 10, "", ""],
	["tub52", "v52", "01 Unterteil v5.2 (Fenster Weitwinkel, IR-Modul, Kabelkamm, Tasten)", "petg", 2, "01_Unterteil_v52", "tub"],
	["mosfet52", "v52", "MOSFET-Modul (v5.2: Lüftungswand unter dem PCA9685)", "mosfet", 6, "", "mosfet"],
	["cable_cam1", "v52", "Kamerakabel CAM1 (Weitwinkel → Kabelkamm → Pi)", "camcable2", 13, "", ""],
	["cable_cam0_52", "v52", "Kamerakabel CAM0 (v5.2: Kamin → Kabelkamm → Pi)", "camcable", 13, "", "cable_cam"],
	["plug52", "v52", "10 Stopfen Service-Fenster v5.2 (HDMI + USB-C)", "petg", 13, "10_Stopfen_HDMI_USB_v52", "plug"],
	["sdplug", "v52", "16 Stopfen SD-Schlitz v5.2", "petg", 13, "16_Stopfen_SD_v52", ""],
	["head52", "v52", "06 Kamerakopf v5.2 (Status-LED oben)", "petg", 10, "06_Kamerakopf_v52", "head"],
	["diff52", "v52", "14 Diffusor «Blinki-Auge» + 15 Pupillenring", "sled", 10, "14_Diffusor_Status_LED", ""],
	["sockel", "dev", "13 Entwicklungs-Sockel (statt Akku-Platine + Akkus)", "petg", 4, "13_Entwicklungs_Sockel", "ups"],
	["wplug", "v52", "12 Blindstopfen Weitwinkel-Fenster (ohne Weitwinkel-Kamera)", "petg", 3, "12_Blindstopfen_Weitwinkel", ""],
	["irplug", "v52", "19 Stopfen IR-Modul-Loch (ohne IR-Modul)", "petg", 3, "19_Stopfen_IR_Modul", ""],
	["thplug", "v52", "18 Stopfen Wärmebild-Fenster (Kopf ohne Wärmebild)", "petg", 10, "18_Stopfen_Waermebild", ""],
	["dsplug", "v52", "20 Stopfen DS18B20-Durchführung (ohne Temperaturfühler)", "petg", 7, "20_Stopfen_DS18B20", ""],
	["rlplug", "v52", "21 Stopfen Relais-Buchse (ohne Relais)", "petg", 7, "21_Stopfen_Relais", ""],
	["micplug", "v52", "23 Stopfen Mikrofon-Löcher (ohne Mikrofon)", "petg", 3, "23_Stopfen_Mikrofon", ""],
	["llplug", "v52", "24 Stopfen Lichtleiter-Loch (ohne Lade-LED)", "petg", 7, "24_Stopfen_Lichtleiter", ""],
	["resplug", "v52", "17 Blindstopfen Reserve-Öffnung hinten (GX12)", "petg", 7, "17_Blindstopfen_Reserve", ""],
	["lampdrv", "v52", "PLATZHALTER Lampentreiber (Feld 30 × 20, 2 × M2,5)", "", 6, "", ""],
	["fuseh", "v52", "Sicherungshalter 5 A (5,1-V-Ausgang des X1206) in der Klammer am Boden", "fuse2", 7, "", ""],
	["tub53", "v53", "01 Unterteil v5.3 (Einsätze, Akkuklappe, Lufteinlass, Ösen)", "petg", 2, "01_Unterteil_v53", "tub52"],
	["lid53", "v53", "02 Deckel v5.3 (Öse im Kabelkamin)", "petg", 8, "02_Deckel_v53", "lid"],
	["hatch", "v53", "26 Akkuklappe (Boden, 4 × M3 × 8 in Einsätzen)", "petg", 4, "26_Akkuklappe", ""],
	["duct", "v53", "27 Luftkanal (Haube auf dem Active Cooler)", "petg", 13, "27_Luftkanal", ""],
	["holder", "v53", "25 Halter Wand / Baum (Gurt 25 mm, Schraube 1/4\")", "petg", 14, "25_Halter_Wand_Baum", ""],
	["feet53", "v53", "11 Fuss 1 von 4 (v5.3: in den Ecken)", "petg", 2, "11_Fuss_4x", "feet"],
	["feet53_2", "v53", "11 Fuss 2 von 4 (v5.3: in den Ecken)", "petg", 2, "11_Fuss_4x", "feet2"],
	["feet53_3", "v53", "11 Fuss 3 von 4 (v5.3: in den Ecken)", "petg", 2, "11_Fuss_4x", "feet3"],
	["feet53_4", "v53", "11 Fuss 4 von 4 (v5.3: in den Ecken)", "petg", 2, "11_Fuss_4x", "feet4"],
	["cable_cam1_53", "v53", "Kamerakabel CAM1 (v5.3: über den Luftkanal)", "camcable2", 13, "", "cable_cam1"],
	["cable_cam0_53", "v53", "Kamerakabel CAM0 (v5.3: Kamin → über den Luftkanal → Kabelkamm)", "camcable", 13, "", "cable_cam0_52"],
]
# Montage: [Titel v5.2, Text v5.2, Titel v5.1, Text v5.1, Titel v5.3, Text v5.3] (v5.2 = Standard; v5.1 / v5.3 für
#          die Auswahl v5.1 / v5.3 – bau.json «v51» / «v53»)
const SCHRITTE := [
	["Teile drucken", "Die Druckteile v5.2 in PETG ohne Stützen drucken: Platte A (Unterteil v5.2 mit Weitwinkel-Fenster, Zwischenboden, Stopfen, Füsse) und Platte B (Deckel, Drehteller, Gabel, Arm 2, Kopf 06 v5.2 mit Status-LED, Seitendeckel, Lampenhalter, Diffusor 14, Pupillenring 15). Kopf, Gabel und Seitendeckel mit 5 mm Brim. Stopfen 10 (Service-Fenster) und 16 (SD-Schlitz) braucht jedes Gerät, 17 auch; 12 und 18–24 nur für Teile, die dein Paket nicht hat. Sockel 13 nur für die Entwicklungs-Variante.", "Teile drucken", "Alle 11 Druckteile in PETG ohne Stützen drucken: Platte A (Unterteil, Zwischenboden, Stopfen, Füsse) und Platte B (Deckel und alles für den Kopf). Kopf, Gabel und Seitendeckel mit 5 mm Brim.", "Teile drucken", "Die Druckteile v5.3 in PETG ohne Stützen drucken: Platte A (Unterteil v5.3, Zwischenboden, Stopfen, Füsse, Luftkanal 27), Platte B (Deckel v5.3, Drehteller, Gabel, Arm 2, Kopf 06 v5.2, Seitendeckel, Lampenhalter, Diffusor 14, Pupillenring 15) und Platte C (Halter 25, Akkuklappe 26). Kopf, Gabel und Seitendeckel mit 5 mm Brim. Stopfen 10, 16 und 17 braucht jedes Gerät; 12 und 18–24 nur für Teile, die dein Paket nicht hat."],
	["Unterteil vorbereiten", "Füsse unter das Unterteil v5.2 kleben und die Stativmutter 1/4\" von innen in die Sechskanttasche drücken. Den Lautsprecher mit 3–4 Tupfen Heisskleber in den Ring über dem Bodengitter kleben.", "Unterteil vorbereiten", "Füsse einkleben und die Stativmutter 1/4\" von innen in die Sechskanttasche drücken. Den Lautsprecher mit 3–4 Tupfen Heisskleber in den Ring über dem Bodengitter kleben.", "Einsätze einschmelzen, Unterteil vorbereiten", "Zuerst die 12 Gewindeeinsätze M3 × 5,7 einschmelzen (Lötkolben mit Einschmelzspitze, 220–230 °C): 6 von oben in die Deckel-Dome, 2 von oben in die Klötze des Zwischenbodens, 4 von unten in die Dome der Akkuklappe (Unterteil auf den Kopf legen). Den Einsatz senkrecht ansetzen, ohne Druck einsinken lassen, bis er 0,2 mm unter der Fläche steht, sofort mit einer flachen kalten Fläche bündig drücken. Dann die Füsse in die vier Ecken kleben (v5.3: weiter aussen, die Akkuklappe liegt dazwischen), die Stativmutter 1/4\" von innen in die Sechskanttasche drücken und den Lautsprecher mit 3–4 Tupfen Heisskleber in den Ring über dem Bodengitter kleben."],
	["Vorne: Weitwinkel, IR-Modul, PCA9685, PIR, Mikrofon", "Weitwinkel-Kamera (Camera Module 3 Wide) mit 4 × M2 × 6 an die Rippen hinter dem Fenster der Stirnwand schrauben (12° nach unten). Das IR-Modul 120° von innen in die Hülse daneben schieben und mit der Madenschraube M3 sichern. PCA9685 an die 4 Dome der Lüftungswand schrauben (M2,5, Lötbrücke A0 → 0x41), Elko an V+. PIR von innen in die Hülse schieben, das Mikrofon mit Schaumstoff zwischen die Rippen klemmen. Ohne Weitwinkel-Kamera den Blindstopfen 12 von aussen ins Fenster drücken, ohne IR-Modul den Stopfen 19 in die Hülse.", "Vorne: PCA9685, PIR, Mikrofon", "PCA9685 an die 4 Dome der Lüftungswand schrauben (M2,5, Lötbrücke A0 → 0x41), Elko an V+. PIR von innen in die Hülse schieben, das Mikrofon mit Schaumstoff zwischen die Rippen klemmen.", "Vorne: Weitwinkel, IR-Modul, PCA9685, PIR, Mikrofon", "Weitwinkel-Kamera (Camera Module 3 Wide) mit 4 × M2 × 6 an die Rippen hinter dem Fenster der Stirnwand schrauben (12° nach unten). Das IR-Modul 120° von innen in die Hülse daneben schieben und mit der Madenschraube M3 sichern. PCA9685 an die 4 Dome der Lüftungswand schrauben (M2,5, Lötbrücke A0 → 0x41), Elko an V+. PIR von innen in die Hülse schieben, das Mikrofon mit Schaumstoff zwischen die Rippen klemmen. Ohne Weitwinkel-Kamera den Blindstopfen 12 von aussen ins Fenster drücken, ohne IR-Modul den Stopfen 19 in die Hülse."],
	["Akku, Pi und SD-Verlängerung", "Den Geekworm X1206 V2.0 mit den 4 Akkus 21700 und dem Pi 5 darauf in den Zaun stellen und mit Klettband fixieren. HDMI und USB-C des Pi zeigen zum Service-Fenster, der Lüfter sitzt auf dem Pi. Die microSD-Verlängerung in den Kartenschlitz des Pi stecken und den Einbau-Kartenhalter mit 2 × M2,5 × 6 an die zwei Dome über dem PCA9685 schrauben. Provisorisch: der X1206 ist 108 × 85 mm – Unterteil erst nach dem Nachmessen anpassen.", "Akku und Pi", "Den Geekworm X1206 V2.0 mit den 4 Akkus und dem Pi 5 darauf in den Zaun stellen und mit Klettband fixieren. HDMI zeigt zum Fenster, der Lüfter sitzt auf dem Pi. Provisorisch: der X1206 ist 108 × 85 mm – Unterteil erst nach dem Nachmessen anpassen.", "Akku, Pi, SD-Verlängerung, Akkuklappe", "Den Geekworm X1206 V2.0 mit dem Pi 5 darauf in den Zaun stellen (Klettband), die 4 Zellen 21700 hängen unter der Platine über der Öffnung im Boden. Die Akkuklappe 26 von unten aufsetzen (Rand in die Öffnung, Kerbe zur Lüftungswand) und mit 4 × M3 × 8 in die Einsätze schrauben. Zum Akkutausch später nur die Klappe öffnen: Deckel und Pi bleiben drin. Die microSD-Verlängerung in den Kartenschlitz des Pi stecken und den Einbau-Kartenhalter mit 2 × M2,5 × 6 an die zwei Dome über dem PCA9685 schrauben – die Karte wechselst du von aussen (Stopfen 16). Provisorisch: der X1206 ist 108 × 85 mm – Unterteil erst nach dem Nachmessen anpassen."],
	["Zwischenboden", "Den Zwischenboden mit 2 × M3 einschrauben. Darauf mit Schaumklebeband: PAM8403 (ohne Akku dazu der D36V50F5) und optional INA219 (Solar, I2C 0x44, Shunt 0,01 Ω).", "Zwischenboden", "Den Zwischenboden mit 2 × M3 einschrauben. Darauf mit Schaumklebeband: PAM8403 (ohne Akku dazu der D36V50F5) und optional INA219.", "Zwischenboden", "Den Zwischenboden mit 2 × M3 × 8 in die Einsätze schrauben. Darauf mit Schaumklebeband: PAM8403 (ohne Akku dazu der D36V50F5) und optional INA219 (Solar, I2C 0x44, Shunt 0,01 Ω)."],
	["Module an den Wänden", "MOSFET-Module (Licht weiss, IR, IR-Modul 120°) an die Lüftungswand unter dem PCA9685 kleben, ohne Akku den Step-Down an die Stirnwand links vom PIR, den Lampentreiber auf das Feld darunter (2 × M2,5). Das Relais über die Hub-Ablage kleben. USB-Hub mit 2 Kabelbindern auf die Ablage, Soundkarte in den Hub, MPU-6050 flach auf den Boden.", "Module an den Wänden", "MOSFET-Modul (ohne Akku auch den Step-Down) an die Stirnwand links vom PIR, das Relais über die Hub-Ablage kleben. USB-Hub mit 2 Kabelbindern auf die Ablage, Soundkarte in den Hub, MPU-6050 flach auf den Boden.", "Module an den Wänden", "MOSFET-Module (Licht weiss, IR, IR-Modul 120°) an die Lüftungswand unter dem PCA9685 kleben, ohne Akku den Step-Down an die Stirnwand links vom PIR, den Lampentreiber auf das Feld darunter (2 × M2,5). Das Relais über die Hub-Ablage kleben. USB-Hub mit 2 Kabelbindern auf die Ablage, Soundkarte in den Hub, MPU-6050 flach auf den Boden."],
	["Hinten und unten: Buchsen, Tasten", "GX16-4P-Ladebuchse (Sicherung 5 A dahinter) und die Kabelverschraubung M12 für das Relais einschrauben, Lichtleiter der Lade-LED einsetzen. Die 2 Tasten (12 mm, IP67) in die Rückwand, Mutter innen. In die Reserve-Öffnung den Taster 12 mm für PSW des X1206 (provisorisch; ohne Akku: Blindstopfen 17). Den Sicherungshalter 5 A (5,1-V-Ausgang des X1206) in die Klammer am Boden drücken. Den DS18B20 von unten durch das Bodenloch führen und abdichten. Mit RGB-Lade-LED (optional): die RGB-LED 5 mm innen direkt hinter den Lichtleiter kleben (Heisskleber, Kuppe am Lichtleiter), die grüne 3-mm-LED kann daneben bleiben; 4 Adern zum PCA9685 (Kanal 8 / 9 / 10 und GND).", "Hinten und unten", "GX16-4P-Ladebuchse (Sicherung 5 A dahinter) und die Kabelverschraubung M12 für das Relais einschrauben, Lichtleiter der Lade-LED einsetzen. Den DS18B20 von unten durch das Bodenloch führen und abdichten.", "Hinten und unten: Buchsen, Tasten, Zugentlastung", "GX16-4P-Ladebuchse (Sicherung 5 A dahinter) und die Kabelverschraubung M12 für das Relais einschrauben, Lichtleiter der Lade-LED einsetzen. Zugentlastung: das Kabel der GX16 mit einem Kabelbinder an die Öse über der Buchse binden, das Relais-Kabel an die Öse neben der Relais-Buchse und an die Öse neben dem Relais-Modul (+y-Wand). Die 2 Tasten (12 mm, IP67) in die Rückwand, Mutter innen. In die Reserve-Öffnung den Taster 12 mm für PSW des X1206 (provisorisch; ohne Akku: Blindstopfen 17). Den Sicherungshalter 5 A (5,1-V-Ausgang des X1206) in die Klammer am Boden drücken. Den DS18B20 von unten durch das Bodenloch führen und abdichten. Mit RGB-Lade-LED (optional): die RGB-LED 5 mm innen direkt hinter den Lichtleiter kleben (Heisskleber, Kuppe am Lichtleiter), die grüne 3-mm-LED kann daneben bleiben; 4 Adern zum PCA9685 (Kanal 8 / 9 / 10 und GND)."],
	["Deckel und Drehlager", "Pan-Servo von unten in den Deckel (2 × M2 × 8). Kugeln in die Rille legen, Servo auf Mitte (1500 µs) und den Drehteller mit Horn so aufstecken, dass der Kopf später zur PIR-Seite schaut.", "Deckel und Drehlager", "Pan-Servo von unten in den Deckel (2 × M2 × 8). Kugeln in die Rille legen, Servo auf Mitte (1500 µs) und den Drehteller mit Horn so aufstecken, dass der Kopf später zur PIR-Seite schaut.", "Deckel und Drehlager", "Pan-Servo von unten in den Deckel v5.3 (2 × M2 × 8). Kugeln in die Rille legen, Servo auf Mitte (1500 µs) und den Drehteller mit Horn so aufstecken, dass der Kopf später zur PIR-Seite schaut. Die Öse im Kabelkamin nimmt in Schritt 13 die Kabel vom Drehteller auf."],
	["Gabel montieren", "Die Gabel mit 4 × M3 × 8 (nicht länger: die Spitze darf nicht in den Laufring ragen) auf den Drehteller schrauben. Das Tilt-Horn senkrecht in die Vertiefung innen in Arm 1 legen und festschrauben.", "Gabel montieren", "Die Gabel mit 4 × M3 × 8 (nicht länger: die Spitze darf nicht in den Laufring ragen) auf den Drehteller schrauben. Das Tilt-Horn senkrecht in die Vertiefung innen in Arm 1 legen und festschrauben.", "Gabel montieren", "Die Gabel mit 4 × M3 × 8 (nicht länger: die Spitze darf nicht in den Laufring ragen) auf den Drehteller schrauben. Das Tilt-Horn senkrecht in die Vertiefung innen in Arm 1 legen und festschrauben."],
	["Kamerakopf v5.2 mit Status-LED", "Die RGB-Status-LED von innen ins Loch im Dach des Kopfs 06 v5.2 schieben (Heisskleber), den Diffusor 14 aussen in die Vertiefung drücken und den Pupillenring 15 oben einsetzen. Thermal-90 (Linse links) und Camera Module 3 NoIR durch die offene Seite einschrauben (Camera Module 3: 4 × M2 × 4, Thermal-90: 2 × M2 × 6). Tilt-Servo auf Mitte einsetzen, alle Kabel (auch die 4 Adern der LED) durch den Schlitz hinten, Seitendeckel mit 3 × M3 × 10 Linsenkopf ISO 7380 zuschrauben (kein Zylinderkopf: der stösst beim Kippen an Arm 2).", "Kamerakopf", "Thermal-90 (Linse links) und Camera Module 3 durch die offene Seite einschrauben (Camera Module 3: 4 × M2 × 4, Thermal-90: 2 × M2 × 6). Tilt-Servo auf Mitte einsetzen, Kabel durch den Schlitz hinten, Seitendeckel mit 3 × M3 × 10 Linsenkopf ISO 7380 zuschrauben (kein Zylinderkopf: der stösst beim Kippen an Arm 2).", "Kamerakopf v5.2 mit Status-LED", "Die RGB-Status-LED von innen ins Loch im Dach des Kopfs 06 v5.2 schieben (Heisskleber), den Diffusor 14 aussen in die Vertiefung drücken und den Pupillenring 15 oben einsetzen. Thermal-90 (Linse links) und Camera Module 3 NoIR durch die offene Seite einschrauben (Camera Module 3: 4 × M2 × 4, Thermal-90: 2 × M2 × 6). Tilt-Servo auf Mitte einsetzen, alle Kabel (auch die 4 Adern der LED) durch den Schlitz hinten, Seitendeckel mit 3 × M3 × 10 Linsenkopf ISO 7380 zuschrauben (kein Zylinderkopf: der stösst beim Kippen an Arm 2)."],
	["Kopf einsetzen, Arm 2", "Servowelle auf das Horn in Arm 1 stecken (Kopf schaut geradeaus). Arm 2 mit Mutter in die Nut setzen, 2 × M3 von oben, 2–3 Unterlegscheiben, M3 × 12 als Achse nur bis zum Anliegen.", "Kopf einsetzen, Arm 2", "Servowelle auf das Horn in Arm 1 stecken (Kopf schaut geradeaus). Arm 2 mit Mutter in die Nut setzen, 2 × M3 von oben, 2–3 Unterlegscheiben, M3 × 12 als Achse nur bis zum Anliegen.", "Kopf einsetzen, Arm 2", "Servowelle auf das Horn in Arm 1 stecken (Kopf schaut geradeaus). Arm 2 mit Mutter in die Nut setzen, 2 × M3 von oben, 2–3 Unterlegscheiben, M3 × 12 als Achse nur bis zum Anliegen."],
	["Lampen", "Die zwei Lampenhalter mit je 2 × M3 × 8 mit Unterlegscheibe aussen an die Arme schrauben: weiss an Arm 1, IR 850 nm an Arm 2. Module einsetzen und mit Heisskleber oder Madenschraube sichern.", "Lampen", "Die zwei Lampenhalter mit je 2 × M3 × 8 mit Unterlegscheibe aussen an die Arme schrauben: weiss an Arm 1, IR 850 nm an Arm 2. Module einsetzen und mit Heisskleber oder Madenschraube sichern.", "Lampen", "Die zwei Lampenhalter mit je 2 × M3 × 8 mit Unterlegscheibe aussen an die Arme schrauben: weiss an Arm 1, IR 850 nm an Arm 2. Module einsetzen und mit Heisskleber oder Madenschraube sichern."],
	["Kabel, Deckel zu, Stopfen", "Kabel von Kopf, Status-LED und Lampen in einer Schlaufe hinter dem Kopf durch den Kabelkamin führen. Die Kamerakabel in den Kabelkamm an der Lüftungswand legen: Schlitz 1 = CAM1 (Weitwinkel), Schlitz 2 = CAM0 (Kopfkamera). Deckel mit 6 × M3 × 10 zuschrauben (Moosgummi-Dichtband), den Stopfen 10 ins Service-Fenster (HDMI, USB-C) und den Stopfen 16 in den SD-Schlitz drücken.", "Kabel und Deckel zu", "Kabel von Kopf und Lampen in einer Schlaufe hinter dem Kopf durch den Kabelkamin führen. Deckel mit 6 × M3 × 10 zuschrauben (Moosgummi-Dichtband), HDMI-Stopfen einsetzen.", "Luftkanal, Kabel, Deckel zu", "Den Luftkanal 27 auf den Active Cooler setzen (Moosgummi-Streifen unter dem Rand, die Finger greifen seitlich an den Kühler, der Kanal endet an den 3 Einlass-Schlitzen der Lüftungswand) und ein Moosgummi-Pad oben aufkleben (der Deckel hält ihn). Kabel von Kopf, Status-LED und Lampen in einer Schlaufe hinter dem Kopf durch den Kabelkamin führen und mit einem Kabelbinder an der Öse im Kamin sichern (Schlaufe lassen, damit der Kopf drehen kann). Die Kamerakabel flach über das Dach des Luftkanals in den Kabelkamm legen: Schlitz 1 = CAM1 (Weitwinkel), Schlitz 2 = CAM0 (Kopfkamera). Deckel mit 6 × M3 × 10 in die Einsätze schrauben (Moosgummi-Dichtband), Stopfen 10 ins Service-Fenster und Stopfen 16 in den SD-Schlitz drücken."],
	["Fertig", "In MoveEye Tilt auf ±60° und Pan auf ±90° begrenzen. Weitwinkel-Kamera, Tasten und Status-LED im Selbsttest prüfen. Vor dem Druck die Masse «Nachmessen» prüfen (IR-Modul, Linse der Weitwinkel-Kamera, CAM-Buchsen am Pi, Geekworm X1206 mit Akkus).", "Fertig", "In MoveEye Tilt auf ±60° und Pan auf ±90° begrenzen. Vor dem Druck des Unterteils die Masse des Geekworm X1206 mit Akkus nachmessen (siehe Anleitung).", "Fertig, Halter montieren", "In MoveEye Tilt auf ±60° und Pan auf ±90° begrenzen. Weitwinkel-Kamera, Tasten und Status-LED im Selbsttest prüfen. Halter 25: an der Wand mit 4 Schrauben 4–5 mm, am Baum mit einem Spanngurt 25 mm durch die zwei Schlitzpaare (Rippen am Stamm). Das Gerät mit den vorderen Füssen in die Mulden drücken (rastet ein) und von unten mit der Rändelschraube 1/4\"-20 × 16 mm in die Stativmutter sichern. Die Akkuklappe bleibt auch am Halter erreichbar. Vor dem Druck die Masse «Nachmessen» prüfen."],
]
# Bauen (real-bauen): Varianten, Einkauf, Drucken, Werkzeug, Sicherheit, Verkabeln, Software, Inbetriebnahme, Fehlersuche, Wartung
const BAU := {
	"varianten": [
		{
			"id": "gehaeuse",
			"titel": "Gehäuse",
			"werte": [
				{
					"id": "v51",
					"name": "v5.1 (ohne Weitwinkel)"
				},
				{
					"id": "v52",
					"name": "v5.2: + Weitwinkel, IR-LED, Tasten, Status-LED"
				},
				{
					"id": "v53",
					"name": "v5.3 / 5.4 (ältere Version): v5.2 + Gewindeeinsätze, Akkuklappe, Halter, Luftkanal, Zugentlastung"
				}
			]
		},
		{
			"id": "akku",
			"titel": "Strom",
			"werte": [
				{
					"id": "ups",
					"name": "mit Akku (Geekworm X1206, 4 × 21700)"
				},
				{
					"id": "netz",
					"name": "ohne Akku (12-V-Netzteil)"
				},
				{
					"id": "entwicklung",
					"name": "Entwicklung: Sockel statt Akku, Pi-Netzteil"
				}
			]
		},
		{
			"id": "mover",
			"titel": "Mover",
			"werte": [
				{
					"id": "ohne",
					"name": "ohne Mover"
				},
				{
					"id": "mover",
					"name": "mit Mover (Kettenfahrzeug) – folgt später"
				}
			]
		}
	],
	"variante_standard": {
		"gehaeuse": "v53",
		"akku": "ups",
		"mover": "ohne"
	},
	"haendler": {
		"bastelgarage": {
			"name": "Bastelgarage.ch",
			"suche": "https://www.bastelgarage.ch/search?sSearch={q}"
		},
		"berrybase": {
			"name": "BerryBase",
			"suche": "https://www.berrybase.ch/search?search={q}"
		},
		"pishop": {
			"name": "Pi-Shop.ch",
			"suche": "https://www.pi-shop.ch/search?sSearch={q}"
		},
		"galaxus": {
			"name": "Galaxus / Digitec",
			"suche": "https://www.galaxus.ch/de/search?q={q}"
		},
		"conrad": {
			"name": "Conrad.ch",
			"suche": "https://www.conrad.ch/de/search.html?search={q}"
		},
		"geekworm": {
			"name": "Geekworm",
			"suche": "https://geekworm.com/search?q={q}"
		}
	},
	"druck": {
		"teile": [
			{
				"datei": "01_Unterteil",
				"stueck": 1,
				"fuellung": 15,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 8.0,
				"liegt": "Boden",
				"wenn": "v51"
			},
			{
				"datei": "01_Unterteil_v52",
				"stueck": 1,
				"fuellung": 15,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 8.5,
				"liegt": "Boden – Kamera-Rippen und Kabelkamm mit 45°-Unterseiten, ohne Stützen",
				"wenn": "v52",
				"nicht": "v53"
			},
			{
				"datei": "02_Deckel_mit_Laufring",
				"stueck": 1,
				"fuellung": 15,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.12–0.16",
				"brim": 0,
				"zeit_h": 3.0,
				"liegt": "Unterseite – Rille fein drucken",
				"nicht": "v53"
			},
			{
				"datei": "03_Drehteller",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.16",
				"brim": 0,
				"zeit_h": 1.2,
				"liegt": "Oberseite"
			},
			{
				"datei": "04_Gabel_mit_Arm1",
				"stueck": 1,
				"fuellung": 25,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 5,
				"zeit_h": 2.2,
				"liegt": "Gabelboden"
			},
			{
				"datei": "05_Arm2_Lagerseite",
				"stueck": 1,
				"fuellung": 25,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 0.8,
				"liegt": "Innenseite"
			},
			{
				"datei": "06_Kamerakopf",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 5,
				"zeit_h": 2.8,
				"liegt": "rechte Seitenwand",
				"wenn": "v51"
			},
			{
				"datei": "07_Seitendeckel",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 5,
				"zeit_h": 0.9,
				"liegt": "Aussenseite"
			},
			{
				"datei": "08_Lampenhalter_2x",
				"stueck": 2,
				"fuellung": 25,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 1.0,
				"liegt": "Rückseite"
			},
			{
				"datei": "09_Zwischenboden",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 0.4,
				"liegt": "flach"
			},
			{
				"datei": "10_HDMI_Stopfen",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.16",
				"brim": 0,
				"zeit_h": 0.3,
				"liegt": "Flansch",
				"wenn": "v51"
			},
			{
				"datei": "11_Fuss_4x",
				"stueck": 4,
				"fuellung": 30,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.16",
				"brim": 0,
				"zeit_h": 0.4,
				"liegt": "Fuss, Zapfen nach oben"
			},
			{
				"datei": "12_Blindstopfen_Weitwinkel",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.3,
				"wenn": "v52",
				"liegt": "Flansch unten (nur ohne Weitwinkel-Kamera)"
			},
			{
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"wenn": "v52",
				"datei": "10_Stopfen_HDMI_USB_v52",
				"zeit_h": 0.4,
				"liegt": "Flansch unten"
			},
			{
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"wenn": "v52",
				"datei": "16_Stopfen_SD_v52",
				"zeit_h": 0.2,
				"liegt": "Flansch unten"
			},
			{
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"wenn": "v52",
				"datei": "14_Diffusor_Status_LED",
				"zeit_h": 0.3,
				"liegt": "Zapfen unten, PETG natur/weiss"
			},
			{
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"wenn": "v52",
				"datei": "15_Pupillenring",
				"zeit_h": 0.1,
				"liegt": "flach, PETG schwarz"
			},
			{
				"datei": "06_Kamerakopf_v52",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 5,
				"zeit_h": 2.8,
				"liegt": "rechte Seitenwand",
				"wenn": "v52"
			},
			{
				"datei": "13_Entwicklungs_Sockel",
				"stueck": 1,
				"fuellung": 15,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 2.0,
				"wenn": "entwicklung",
				"liegt": "Rahmen unten (Bolzen oben)"
			},
			{
				"datei": "17_Blindstopfen_Reserve",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.2,
				"wenn": "v52",
				"liegt": "Flansch unten"
			},
			{
				"datei": "18_Stopfen_Waermebild",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.3,
				"wenn": "v52",
				"liegt": "Flansch unten (nur Kopf ohne Wärmebild)"
			},
			{
				"datei": "19_Stopfen_IR_Modul",
				"stueck": 1,
				"fuellung": 20,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.4,
				"wenn": "v52",
				"liegt": "Rückseite unten (nur ohne IR-Modul; die Madenschraube M3 hält ihn)"
			},
			{
				"datei": "20_Stopfen_DS18B20",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.1,
				"wenn": "v52",
				"liegt": "Flansch unten (nur ohne Temperaturfühler; Flansch aussen am Boden)"
			},
			{
				"datei": "21_Stopfen_Relais",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.2,
				"wenn": "v52",
				"liegt": "Flansch unten (nur ohne Relais; gleiche Form wie 17)"
			},
			{
				"datei": "23_Stopfen_Mikrofon",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.1,
				"wenn": "v52",
				"liegt": "Flansch unten (nur ohne Mikrofon; 5 Stifte im Presssitz)"
			},
			{
				"datei": "24_Stopfen_Lichtleiter",
				"stueck": 1,
				"fuellung": 100,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.12",
				"brim": 0,
				"zeit_h": 0.1,
				"wenn": "v52",
				"liegt": "Flansch unten (nur ohne Lade-LED; Presssitz mit Quetschrippen)"
			},
			{
				"datei": "01_Unterteil_v53",
				"stueck": 1,
				"fuellung": 15,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 9.0,
				"wenn": "v53",
				"liegt": "Boden – Einsatz-Dome mit 45°-Spitze, Ösen und Regendach mit 45°-Unterseiten, ohne Stützen"
			},
			{
				"datei": "02_Deckel_v53",
				"stueck": 1,
				"fuellung": 15,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.12–0.16",
				"brim": 0,
				"zeit_h": 3.1,
				"wenn": "v53",
				"liegt": "Unterseite – Rille fein drucken; Öse mit 45°-Dach"
			},
			{
				"datei": "25_Halter_Wand_Baum",
				"stueck": 1,
				"fuellung": 25,
				"waende": 4,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 6.5,
				"wenn": "v53",
				"liegt": "Plattform unten, Rückwand steht – Schlitze und Löcher mit 45°-Spitze"
			},
			{
				"datei": "26_Akkuklappe",
				"stueck": 1,
				"fuellung": 20,
				"waende": 3,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 1.2,
				"wenn": "v53",
				"liegt": "Platte unten"
			},
			{
				"datei": "27_Luftkanal",
				"stueck": 1,
				"fuellung": 15,
				"waende": 2,
				"stuetzen": false,
				"schicht": "0.20",
				"brim": 0,
				"zeit_h": 0.8,
				"wenn": "v53",
				"liegt": "Dach unten (umgedreht)"
			}
		],
		"hinweise": [
			"Material PETG (z. B. Bambu PETG HF), vorher 6–8 h bei 65 °C trocknen.",
			"Bambu Studio: Drucker «Bambu Lab X2D», Profil «Bambu PETG HF», 0,20 mm Standard; die 3MF-Dateien öffnen und die Werte dieser Tabelle setzen.",
			"Alle Teile sind schon richtig gedreht und brauchen keine Stützen.",
			"Glatte PEI-Platte: dünn Klebestift als Trennmittel (PETG haftet sonst zu stark); strukturierte PEI-Platte ohne.",
			"Für den Deckel die Rille des Laufrings fein drucken (variable Schichthöhe 0,12–0,16 mm).",
			"Ein fertiges Slicer-Profil liegt nicht bei: es müsste in Bambu Studio erstellt und am X2D getestet werden."
		],
		"zeit_hinweis": "Druckzeit: Schätzung, im Slicer nachsehen."
	},
	"werkzeug": [
		"3D-Drucker (Bambu Lab X2D) und Filament-Trockner",
		"Lötkolben mit Temperaturregler, Lötzinn (bleifrei), Ablage",
		"Multimeter (Spannung, Durchgang)",
		"Seitenschneider, Abisolierzange, Pinzette",
		"Schraubendreher Kreuz PH0 / PH1 und Innensechskant 1,5 / 2 / 2,5 mm",
		"Heissklebepistole, Schrumpfschlauch und Heissluft (oder Feuerzeug)",
		"Kabelbinder, Klettband, doppelseitiges Schaumklebeband, Moosgummi-Dichtband",
		"Schutzbrille, gut gelüfteter Platz",
		"Einschmelzspitze M3 für den Lötkolben (z. B. ruthex), 220–230 °C für PETG"
	],
	"schrauben": [
		{
			"menge": "4×",
			"was": "M2,5 × 6",
			"schritt": 3
		},
		{
			"menge": "2×",
			"was": "M3 × 8",
			"schritt": 5
		},
		{
			"menge": "2×",
			"was": "M2 × 8",
			"schritt": 8
		},
		{
			"menge": "4×",
			"was": "M3 × 8 (Gabel → Drehteller)",
			"schritt": 9
		},
		{
			"menge": "4× + 2×",
			"was": "M2 × 4 (Camera Module 3) + M2 × 6 (Thermal-90)",
			"schritt": 10
		},
		{
			"menge": "3×",
			"was": "M3 × 10 Linsenkopf ISO 7380 (Seitendeckel)",
			"schritt": 10
		},
		{
			"menge": "2× + 1×",
			"was": "M3 × 10 + Mutter, M3 × 12 (Achse), 2–3 Scheiben",
			"schritt": 11
		},
		{
			"menge": "4×",
			"was": "M3 × 8 + Unterlegscheibe M3 (Lampenhalter)",
			"schritt": 12
		},
		{
			"menge": "6×",
			"was": "M3 × 10",
			"schritt": 13
		},
		{
			"menge": "4×",
			"was": "M2,5 × 6 (Pi auf Sockel 13)",
			"schritt": 4,
			"wenn": "entwicklung"
		},
		{
			"menge": "12×",
			"was": "Gewindeeinsatz M3 × 5,7 einschmelzen (6 Deckel-Dome, 2 Zwischenboden-Klötze, 4 Akkuklappen-Dome von unten)",
			"schritt": 2,
			"wenn": "v53"
		},
		{
			"menge": "4×",
			"was": "M3 × 8 Linsenkopf (Akkuklappe)",
			"schritt": 4,
			"wenn": "v53"
		},
		{
			"menge": "1×",
			"was": "1/4\"-20 × 16 mm (Halter → Stativmutter)",
			"schritt": 14,
			"wenn": "v53"
		},
		{
			"menge": "4×",
			"was": "Abstandsbolzen M2,5 × 17 mm, Innen-/Aussengewinde (durch den Pi in die Bolzen des Adapters 28)",
			"schritt": 4,
			"wenn": "ups_alt"
		},
		{
			"menge": "4×",
			"was": "M2,5 × 6 (altes UPS HAT oben auf die Abstandsbolzen, Adapter 28)",
			"schritt": 4,
			"wenn": "ups_alt"
		}
	],
	"sicherheit": [
		{
			"thema": "akku",
			"text": "Akkus 21700 sind ungeschützt: nie kurzschliessen, Polung prüfen, 4 gleiche Zellen gleicher Ladung, beschädigte Zellen nicht verwenden, nicht unbeaufsichtigt laden. Beim X1206 liegen die Zellen parallel: nur Zellen mit gleicher Spannung (± 0,05 V) einsetzen.",
			"wenn": "ups"
		},
		{
			"thema": "strom",
			"text": "Die Ladebuchse (Hohlstecker 5,5 / 2,1) hat keinen Verpolungsschutz: Polung des Steckers (meist Plus innen) vor dem ersten Einstecken mit dem Multimeter messen. Die Sicherung 5 A direkt hinter die Buchse."
		},
		{
			"thema": "strom",
			"text": "Jeden 5-V-Ausgang (XH des X1206, Step-Down) zuerst ohne Last messen (5,0–5,2 V), erst dann Pi, Servos oder Verstärker anschliessen. Nie unter Strom verkabeln."
		},
		{
			"thema": "loeten",
			"text": "Löten: Schutzbrille, Rauch nicht einatmen (lüften), heissen Kolben immer in die Ablage, danach Hände waschen."
		},
		{
			"thema": "servo",
			"text": "Servos: beim ersten Einschalten Finger weg vom Drehteller und vom Kopf; zuerst die Grenzen setzen (Pan ±90°, Tilt ±60°). Der Not-Aus steht auf der Seite Servos."
		},
		{
			"thema": "licht",
			"text": "IR-Licht 850 nm ist fast unsichtbar, aber hell: nicht aus der Nähe in die Lampe schauen."
		},
		{
			"thema": "loeten",
			"wenn": "v53",
			"text": "Gewindeeinsätze: die Spitze ist heiss (220–230 °C) – Einsatz nur mit der Spitze eindrücken, nie mit den Fingern; das Messing bleibt einige Sekunden heiss."
		}
	],
	"verkabelung": {
		"knoten": {
			"gx16": {
				"name": "Ladebuchse (Hohlstecker 5,5 / 2,1)",
				"x": 4,
				"y": 12
			},
			"fuse": {
				"name": "Sicherung 5 A",
				"x": 4,
				"y": 30
			},
			"d36": {
				"name": "D36V50F5 (5 V)",
				"x": 4,
				"y": 48,
				"wenn": "netz"
			},
			"ups": {
				"name": "Geekworm X1206",
				"x": 4,
				"y": 68,
				"wenn": "ups"
			},
			"buck": {
				"name": "Step-Down 5 V 4 A",
				"x": 4,
				"y": 88,
				"wenn": "netz"
			},
			"pi": {
				"name": "Raspberry Pi 5",
				"x": 40,
				"y": 50
			},
			"fan": {
				"name": "Lüfter (Active Cooler)",
				"x": 40,
				"y": 12
			},
			"cam0": {
				"name": "Camera Module 3 NoIR",
				"x": 22,
				"y": 4
			},
			"cam1": {
				"name": "Weitwinkel-Kamera",
				"x": 58,
				"y": 4,
				"wenn": "v52"
			},
			"therm": {
				"name": "Thermal-90",
				"x": 22,
				"y": 24
			},
			"pca": {
				"name": "PCA9685 (0x41)",
				"x": 74,
				"y": 40
			},
			"pan": {
				"name": "Servo Pan",
				"x": 96,
				"y": 10
			},
			"tilt": {
				"name": "Servo Tilt",
				"x": 96,
				"y": 24
			},
			"mosfet": {
				"name": "MOSFET-Modul",
				"x": 96,
				"y": 40
			},
			"lampw": {
				"name": "Lampe weiss",
				"x": 96,
				"y": 52
			},
			"lampir": {
				"name": "Lampe IR 850 nm",
				"x": 96,
				"y": 62
			},
			"irled": {
				"name": "IR-Modul 120°",
				"x": 96,
				"y": 72,
				"wenn": "v52"
			},
			"sled": {
				"name": "Status-LED RGB",
				"x": 96,
				"y": 84,
				"wenn": "v52"
			},
			"tasten": {
				"name": "2 Tasten",
				"x": 74,
				"y": 92,
				"wenn": "v52"
			},
			"pir": {
				"name": "PIR AS312",
				"x": 58,
				"y": 92
			},
			"ds18": {
				"name": "DS18B20",
				"x": 40,
				"y": 92
			},
			"relay": {
				"name": "Relais",
				"x": 22,
				"y": 92
			},
			"i2c": {
				"name": "I2C: BME280, MPU-6050, INA219",
				"x": 74,
				"y": 70
			},
			"hub": {
				"name": "USB-Hub",
				"x": 58,
				"y": 26
			},
			"sound": {
				"name": "USB-Soundkarte",
				"x": 74,
				"y": 14
			},
			"mic": {
				"name": "USB-Mikrofon",
				"x": 58,
				"y": 14
			},
			"pam": {
				"name": "PAM8403",
				"x": 22,
				"y": 70
			},
			"spk": {
				"name": "Lautsprecher 4 Ω",
				"x": 22,
				"y": 82
			},
			"motor": {
				"name": "Motor-HAT (0x60) + Fahrwerk",
				"x": 58,
				"y": 70,
				"wenn": "mover"
			},
			"fuse2": {
				"name": "Sicherung 5 A (5,1 V)",
				"x": 14,
				"y": 78,
				"wenn": "ups"
			},
			"psw": {
				"name": "Taster Ein/Aus (PSW)",
				"x": 4,
				"y": 48,
				"wenn": "ups"
			},
			"cled": {
				"name": "Lade-LED RGB",
				"x": 96,
				"y": 96
			}
		},
		"verbindungen": [
			{
				"id": "pca_i2c",
				"von": "pi",
				"nach": "pca",
				"art": "i2c",
				"pins": "3,3 V Pin 1 · GND Pin 6 · SDA Pin 3 (GPIO 2) · SCL Pin 5 (GPIO 3) · I2C 0x41 (Lötbrücke A0)",
				"code": "pca_address",
				"wert": "0x41"
			},
			{
				"id": "pan",
				"von": "pca",
				"nach": "pan",
				"art": "pwm",
				"pins": "Kanal 0 · Signal orange, + rot (V+), − braun",
				"code": "pca_pan_ch",
				"wert": "0"
			},
			{
				"id": "tilt",
				"von": "pca",
				"nach": "tilt",
				"art": "pwm",
				"pins": "Kanal 1 · Signal orange, + rot (V+), − braun",
				"code": "pca_tilt_ch",
				"wert": "1"
			},
			{
				"id": "akku_buck",
				"von": "ups",
				"nach": "fuse2",
				"art": "strom",
				"pins": "5,1-V-Ausgang XH2.54 (2-polig) des X1206 → Flachsicherung 5 A (fliegender Halter, nahe am X1206). Der X1206 liefert zusammen 6 A (Pi und alles hier)",
				"wenn": "ups"
			},
			{
				"id": "akku_buck2",
				"von": "fuse2",
				"nach": "pca",
				"art": "strom",
				"wenn": "ups",
				"pins": "nach der Sicherung → Klemme V+ / GND des PCA9685 (Servos, Elko 470 µF an V+) und 5 V der Lampen-MOSFETs"
			},
			{
				"id": "servo_strom",
				"von": "buck",
				"nach": "pca",
				"art": "strom",
				"pins": "5 V → Klemme V+ / GND des PCA9685, Elko 470 µF an V+",
				"wenn": "netz"
			},
			{
				"id": "servo_strom_netz",
				"von": "fuse",
				"nach": "buck",
				"art": "strom",
				"pins": "12 V nach der Sicherung → Step-Down → 5 V an V+ des PCA9685",
				"wenn": "netz",
				"unklar": "Variante ohne Akku: Aufbau im Gehäuse nicht beschrieben (Vorschlag)"
			},
			{
				"id": "licht_w",
				"von": "pca",
				"nach": "mosfet",
				"art": "pwm",
				"pins": "Kanal 2 → MOSFET 1 → Lampe weiss (Einstellung «Licht weiss: PCA9685 Kanal 2»)",
				"code": "doku_licht_weiss",
				"wert": "2"
			},
			{
				"id": "licht_ir",
				"von": "pca",
				"nach": "mosfet",
				"art": "pwm",
				"pins": "Kanal 3 → MOSFET 2 → Lampe IR 850 nm (Einstellung «Infrarotlicht: PCA9685 Kanal 3»)",
				"code": "doku_licht_ir",
				"wert": "3"
			},
			{
				"id": "lampen",
				"von": "mosfet",
				"nach": "lampw",
				"art": "strom",
				"pins": "5 V über Vorwiderstand 2 W",
				"unklar": "Wert der Vorwiderstände noch offen (je nach LED)"
			},
			{
				"id": "lampen_ir",
				"von": "mosfet",
				"nach": "lampir",
				"art": "strom",
				"pins": "5 V über Vorwiderstand 2 W",
				"unklar": "Wert der Vorwiderstände noch offen (je nach LED)"
			},
			{
				"id": "ir_breit",
				"von": "pca",
				"nach": "irled",
				"art": "pwm",
				"pins": "Kanal 4 → 3. MOSFET-Modul (AOD4184, 1 Kanal) → 5 V über Vorwiderstand 2 W → IR-Modul 120° 850 nm («IR-Licht breit»); nur bei IR_TYP «5mm»: 47 Ω / 0,5 W → IR-LED 5 mm (ca. 70 mA)",
				"code": "weit_ir_ch",
				"wert": "4",
				"wenn": "v52",
				"unklar": "Wert des Vorwiderstands je nach Modul (wie bei den Scheinwerfern)"
			},
			{
				"id": "led_rgb",
				"von": "pca",
				"nach": "sled",
				"art": "pwm",
				"pins": "Kanal 5 rot · 6 grün · 7 blau, gemeinsame Kathode (Einstellung «LED-Typ»); keine eigenen Vorwiderstände: 220 Ω sind auf dem PCA9685-Board",
				"code": "led_ch_rgb",
				"wert": "5/6/7",
				"wenn": "v52",
				"unklar": "VCC 5 V (bestätigt 02.12.2026); gilt nur mit 220 Ω auf dem PCA9685-Board (Adafruit 815 oder Klon?) – klärt Elektro"
			},
			{
				"id": "tasten",
				"von": "pi",
				"nach": "tasten",
				"art": "gpio",
				"pins": "«Schutz» GPIO 12 (Pin 32) · «Alarm quittieren» GPIO 26 (Pin 37) · je gegen GND, interner Pull-up. Ältere Geräte: «Schutz» GPIO 16 (Pin 36) – mit dem X1206 nie",
				"code": "btn_gpio",
				"wert": "12/26",
				"wenn": "v52"
			},
			{
				"id": "zusatztasten",
				"von": "pi",
				"nach": "tasten",
				"art": "gpio",
				"pins": "Zusatztasten 1–4: GPIO 25 (Pin 22), 20 (Pin 38), 21 (Pin 40), 19 (Pin 35), je gegen GND (z. B. Pin 39), interner Pull-up; 1×4-Folientastatur: gemeinsame Leitung an GND"
			},
			{
				"id": "pir",
				"von": "pi",
				"nach": "pir",
				"art": "gpio",
				"pins": "3,3 V · GND · Ausgang GPIO 5 (Pin 29); in MoveEye unter Zusatzgeräte als Bewegungsmelder eintragen",
				"code": "doku_pir",
				"wert": "5"
			},
			{
				"id": "ds18",
				"von": "pi",
				"nach": "ds18",
				"art": "gpio",
				"pins": "3,3 V · GND · Daten GPIO 4 (Pin 7) + 4,7 kΩ nach 3,3 V; config.txt: dtoverlay=w1-gpio",
				"code": "doku_ds18",
				"wert": "4"
			},
			{
				"id": "relay",
				"von": "pi",
				"nach": "relay",
				"art": "gpio",
				"pins": "IN GPIO 22 (Pin 15) · VCC 5 V · GND",
				"code": "gpio_relay",
				"wert": "22"
			},
			{
				"id": "i2c_sens",
				"von": "pi",
				"nach": "i2c",
				"art": "i2c",
				"pins": "am selben I2C wie der PCA9685: BME280 0x76 / 0x77 · MPU-6050 0x68 · INA219 0x44 (optional, Solar)",
				"code": "solar_addr",
				"wert": "0x44"
			},
			{
				"id": "therm",
				"von": "pi",
				"nach": "therm",
				"art": "spi",
				"pins": "SPI0 + I2C 0x40, GPIO 7 / 23 / 24 · Kabel MX1.25 10-polig, Belegung laut Aufdruck von der RESET-Taste her: RESET, READY, SDA, SCL, SS, CLK, MISO, MOSI, GND, VCC · I2C 0x40 per Lötbrücke – nie 0x41 (das ist die PCA9685)",
				"geprueft": "13.12.2026 (Besitzer, Aufdruck am Modul)"
			},
			{
				"id": "cam0",
				"von": "pi",
				"nach": "cam0",
				"art": "csi",
				"pins": "CAM0, Kabel 22→15-polig 500 mm, Kontakte zur Platine",
				"unklar": "Anschluss CAM0 nur aus der Doku abgeleitet (Weitwinkel = CAM1)"
			},
			{
				"id": "cam1",
				"von": "pi",
				"nach": "cam1",
				"art": "csi",
				"pins": "CAM1, Kabel 22→15-polig 200 mm, in MoveEye «Raspberry Pi camera 1»",
				"wenn": "v52"
			},
			{
				"id": "fan",
				"von": "pi",
				"nach": "fan",
				"art": "strom",
				"pins": "FAN-Anschluss des Pi 5 (4-polig JST)"
			},
			{
				"id": "hub",
				"von": "pi",
				"nach": "hub",
				"art": "usb",
				"pins": "USB-A des Pi → Hub (Kabel ≥ 15 cm)"
			},
			{
				"id": "sound",
				"von": "hub",
				"nach": "sound",
				"art": "usb",
				"pins": "USB-Soundkarte im Hub"
			},
			{
				"id": "mic",
				"von": "hub",
				"nach": "mic",
				"art": "usb",
				"pins": "USB-Mikrofon über Verlängerung 15 cm (vorne oben)"
			},
			{
				"id": "pam_in",
				"von": "sound",
				"nach": "pam",
				"art": "audio",
				"pins": "Klinke 3,5 mm → Eingang L / GND des PAM8403"
			},
			{
				"id": "pam_strom",
				"von": "buck",
				"nach": "pam",
				"art": "strom",
				"pins": "5 V / GND",
				"wenn": "netz"
			},
			{
				"id": "pam_strom_x12",
				"von": "fuse2",
				"nach": "pam",
				"art": "strom",
				"wenn": "ups",
				"pins": "5,1 V nach der Sicherung → 5 V / GND des PAM8403"
			},
			{
				"id": "spk",
				"von": "pam",
				"nach": "spk",
				"art": "audio",
				"pins": "Ausgang L+ / L− → Lautsprecher 4 Ω"
			},
			{
				"id": "laden",
				"von": "gx16",
				"nach": "fuse",
				"art": "strom",
				"pins": "Mit Akku (X1206 V2.0): 9–18 V, 12 V empfohlen – keine 24-V-Quellen, kein Solarpanel direkt (Leerlauf über 18 V). Ohne Akku (D36V50F5): 12–40 V. Je 2 Kontakte parallel für + und −"
			},
			{
				"id": "laden2",
				"von": "fuse",
				"nach": "d36",
				"art": "strom",
				"pins": "Sicherung 5 A → VIN / GND des D36V50F5",
				"wenn": "netz"
			},
			{
				"id": "laden3",
				"von": "fuse",
				"nach": "ups",
				"art": "strom",
				"pins": "12 V nach der Sicherung → DC-Stecker 5,5/2,1 → DC-Eingang des X1206 V2.0 (9–18 V, mind. 3 A). USB-C des X1206 bleibt frei, nie an das USB-C des Pi",
				"wenn": "ups"
			},
			{
				"id": "ups_pi",
				"von": "ups",
				"nach": "pi",
				"art": "strom",
				"pins": "5,1 V / 6 A über Pogo-Pins (der X1206 sitzt unter dem Pi). Akku-Chip MAX17043 auf I2C 0x36; GPIO 6 (Pin 31) = Strom am Eingang, GPIO 16 (Pin 36) = Laden ein/aus – beide gehören dem X1206, dort nichts anderes anschliessen",
				"code": "ups_x12_addr",
				"wert": "0x36",
				"wenn": "ups"
			},
			{
				"id": "psw",
				"von": "ups",
				"nach": "psw",
				"art": "strom",
				"wenn": "ups",
				"pins": "Buchse PSW (XH2.54 2-polig) des X1206 → Taster 12 mm in der Reserve-Öffnung hinten (statt Blindstopfen 17)",
				"unklar": "provisorisch: Lage der Buchse PSW, Tastenfunktion und Jumper AUTO POWER ON am echten X1206 prüfen"
			},
			{
				"id": "netz_pi",
				"von": "d36",
				"nach": "pi",
				"art": "strom",
				"pins": "5 V → USB-C des Pi 5 direkt; im EEPROM PSU_MAX_CURRENT=5000 setzen (Schritt «Netzteil-Grenze»), sonst USB nur 600 mA",
				"wenn": "netz"
			},
			{
				"id": "ladeled",
				"von": "pi",
				"nach": "gx16",
				"art": "gpio",
				"pins": "GPIO 13 (Pin 33) → 330 Ω → Lade-LED 3 mm grün → GND (Pin 34); Lichtleiter hinten. Ältere Geräte (UPS HAT (E)): GPIO 6 (Pin 31) – mit dem X1206 nie. Einstellung «Lade-LED: GPIO»",
				"code": "charge_led_gpio",
				"wert": "13"
			},
			{
				"id": "cled_rgb",
				"von": "pca",
				"nach": "cled",
				"art": "pwm",
				"pins": "Kanal 8 rot · 9 grün · 10 blau (Anode jeder Farbe über ihren Vorwiderstand an den Kanal), gemeinsame Kathode (längstes Bein) an GND; Einstellung «LED-Typ» unter Licht & Ton → Lade-LED. Kanäle wählbar (nicht 0–7: Servos, Licht, Weitwinkel-IR, Status-LED)",
				"code": "cled_ch_rgb",
				"wert": "8/9/10",
				"unklar": "gemeinsame Kathode: VCC des PCA9685 ist 5 V (bestätigt 02.12.2026)"
			},
			{
				"id": "mover",
				"von": "pi",
				"nach": "motor",
				"art": "i2c",
				"pins": "I2C 0x60 · Motor M1 = links, M2 = rechts",
				"code": "mover_addr",
				"wert": "0x60",
				"wenn": "mover",
				"unklar": "folgt später: Fahrwerk, Motorstrom und Befestigung (Stativmutter 1/4\")"
			}
		]
	},
	"software": [
		{
			"titel": "Pi OS auf die Karte",
			"text": "Mit dem Raspberry Pi Imager «Raspberry Pi OS (64-bit)», Bookworm, auf die microSD schreiben. Im Imager Hostname, Benutzer, WLAN und SSH einstellen."
		},
		{
			"titel": "MoveEye holen und einrichten",
			"text": "Auf dem Pi im Terminal (ohne sudo). Das Skript installiert die Pakete, schaltet I2C, SPI und Kamera ein, richtet den Dienst ein, lädt das KI-Modell und macht den Selbsttest. Zuerst mit --trocken ansehen.",
			"befehl": "git clone https://github.com/DonElektro/MotionWatch.git\ncd MotionWatch\nbash werkzeuge/einrichten.sh --trocken\nbash werkzeuge/einrichten.sh"
		},
		{
			"titel": "Wärmebild-Treiber",
			"text": "Für die Thermal-90: im Waveshare-Wiki «Thermal_Camera_Hat.zip» laden, im Ordner pysenxor-master installieren.",
			"befehl": "pip install --break-system-packages -e ./"
		},
		{
			"titel": "Netzteil-Grenze des Pi 5",
			"text": "Der Geekworm X1206 (wie das UPS HAT (E)) und der 5-V-Wandler melden kein USB-PD. Ohne diese Zeile drosselt der Pi 5 USB auf 600 mA und meldet «schwaches Netzteil». Im Editor die Zeile PSU_MAX_CURRENT=5000 ergänzen, speichern, neu starten (schaltet auch usb_max_current_enable ein).",
			"befehl": "sudo rpi-eeprom-config --edit"
		},
		{
			"titel": "Neu starten und prüfen",
			"text": "Nach dem Neustart: I2C-Geräte und Kamera prüfen. Erwartet: 40 Thermal-90, 41 PCA9685, 36 Geekworm X1206 (ältere Geräte: 2d UPS HAT (E)), dazu 68 / 76 / 77 / 44 je nach Sensoren.",
			"befehl": "sudo i2cdetect -y 1\nrpicam-hello --list-cameras"
		},
		{
			"titel": "Webseite öffnen, Passwort",
			"text": "Im Browser http://<IP-des-Pi>:5000/ öffnen (eigenes WLAN des Pi: http://10.42.0.1:5000/) und gleich ein Web-Passwort festlegen. Der QR-Code unten führt auf diese Seite.",
			"link": "qr"
		},
		{
			"titel": "Erster Start: Einrichtungs-Assistent",
			"text": "Beim ersten Öffnen führt der Assistent durch Sprache, Name, Push und Schutz. Später: Live → «🧭 Einrichtungs-Assistent».",
			"link": "/?guide=1"
		},
		{
			"titel": "Updates",
			"text": "MoveEye holt neue, signierte Versionen selbst (Einstellungen → System → Updates).",
			"link": "/settings"
		}
	],
	"inbetriebnahme": [
		{
			"titel": "Servos kalibrieren",
			"text": "Seite Servos: Mitte prüfen, Grenzen Pan ±90° und Tilt ±60° setzen, Richtung umkehren falls nötig, Nachschwingen ansehen.",
			"link": "/servo"
		},
		{
			"titel": "Kamera ausrichten",
			"text": "Im Live-Bild prüfen, ob der Kopf geradeaus schaut und das Bild nicht gedreht ist; Fokus der Camera Module 3 ist automatisch.",
			"link": "/cams"
		},
		{
			"titel": "Wärmebild ausrichten",
			"text": "Wärmebild über das Kamerabild legen (Zoom, Verschiebung).",
			"link": "/thermal_align"
		},
		{
			"titel": "Licht und Ton",
			"text": "Einstellungen → Licht & Ton: Licht weiss auf PCA9685 Kanal 2, Infrarot auf Kanal 3 stellen, dann Licht und Sirene kurz testen.",
			"link": "/settings"
		},
		{
			"titel": "Selbsttest und Diagnose",
			"text": "Werkzeuge: Selbstdiagnose und Hardware-Prüfung – alles grün? Sonst Reiter «Fehlersuche».",
			"link": "/tools"
		},
		{
			"titel": "LEDs testen",
			"text": "Licht & Ton → Status-LED & Tasten → «LED testen» (rot, grün, blau, weiss, dann die Farben der Schutzstufen). Mit RGB-Lade-LED: Licht & Ton → Lade-LED einschalten, «LED-Typ» passend wählen, «Lade-LED testen» (grün, gelb, orange, rot, türkis, blau, rot, blau) und «Akkustand zeigen» (1–5 Blitze). Stimmt eine Farbe nicht: Kanäle rot / grün / blau tauschen; leuchtet alles verkehrt: «LED-Typ» umstellen. Taste «Alarm quittieren» ohne Alarm kurz drücken zeigt den Akkustand.",
			"link": "/settings?open=sec%3ACharge%20LED"
		},
		{
			"titel": "Erste Testnacht",
			"text": "Schutz «Wachsam», eine Nacht laufen lassen, morgens Verlauf ansehen; den Bericht nach feedback/ hochladen.",
			"link": "/recordings"
		}
	],
	"fehlersuche": [
		"HW_PCA9685",
		"SERVO_NONE",
		"HW_SERVO_JITTER",
		"CAM_NONE",
		"THERMAL",
		"HW_I2C",
		"HW_UPS",
		"POWER_LOW",
		"BATT_LOW",
		"HW_LIGHT",
		"HW_SOUND",
		"MIC",
		"CPU_HOT"
	],
	"wartung": [
		{
			"teil": "Drehlager (Kugeln)",
			"wann": "alle 6 Monate",
			"was": "leichtgängig? Wenig Silikonfett nachgeben."
		},
		{
			"teil": "Servos MG90S",
			"wann": "monatlich (Servo-Diagnose)",
			"was": "Zittern, Brummen, Spiel? Verschleissteil – Ersatz-Servo bereithalten."
		},
		{
			"teil": "Akkus 21700",
			"wann": "alle 3 Monate, jährlich ersetzen prüfen",
			"was": "Zellspannungen in MoveEye gleich? Aufgebläht oder warm = sofort raus.",
			"wenn": "ups"
		},
		{
			"teil": "Dichtungen, Deckel, Stopfen",
			"wann": "vor jeder Saison",
			"was": "Moosgummi, Kabelverschraubung und Stopfen (Service-Fenster, SD-Schlitz, Reserve) dicht? Innen trocken?"
		},
		{
			"teil": "Linsen und Fenster",
			"wann": "monatlich",
			"was": "Kamera, Wärmebild und PIR mit weichem Tuch reinigen (Tau, Spinnweben)."
		},
		{
			"teil": "Lüfter und Lüftungsschlitze",
			"wann": "alle 6 Monate",
			"was": "Staub entfernen; CPU-Temperatur in MoveEye unter 80 °C?"
		},
		{
			"teil": "microSD-Karte",
			"wann": "wenn MoveEye warnt",
			"was": "Abnutzung der Karte (Selbstdiagnose); Sicherung machen, Ersatzkarte bereithalten."
		},
		{
			"teil": "Schrauben und Kabel",
			"wann": "alle 6 Monate",
			"was": "Kabelschlaufe hinter dem Kopf scheuert nicht? Achse von Arm 2 nicht zu fest?"
		},
		{
			"wenn": "v53",
			"teil": "Akkus (v5.3)",
			"wann": "bei Bedarf",
			"was": "Gerät ausschalten, Akkuklappe unten öffnen (4 × M3), Zellen tauschen – Polung wie im Halter, 4 gleiche Zellen. Deckel und Pi bleiben drin.",
			"nicht_v6": true
		}
	],
	"extra_schritte": [
		{
			"wenn": "netz",
			"titel": "Ohne Akku",
			"text": "Schritt 4 ohne Akku-Platine und Akkus: den Pi direkt in den Zaun stellen (Klettband). Der D36V50F5 speist den Pi über USB-C, das 12-V-Netzteil kommt an die GX16-Buchse."
		},
		{
			"wenn": "v52",
			"titel": "Variante v5.2",
			"text": "Weitwinkel-Kamera in die Stirnwand (CAM1), IR-Modul 120° rechts neben die Kamera (Madenschraube M3), 2 Tasten in die Rückwand, Status-LED oben in den Kopf. Druckdateien: Druckdateien/v5-2/. Fehlt ein Teil im Paket, kommt der passende Stopfen hinein (12, 18–24).",
			"unklar": "Masse «Nachmessen» vor dem Druck prüfen"
		},
		{
			"wenn": "mover",
			"titel": "Mover",
			"text": "Motor-HAT auf den Pi bzw. an I2C (0x60), Motoren M1 links und M2 rechts, das Gehäuse mit der Stativmutter 1/4\" auf das Fahrwerk schrauben. In MoveEye erscheint der zweite Stick von selbst.",
			"unklar": "folgt später: Fahrwerk, Motorstrom und Befestigung (Stativmutter 1/4\")"
		},
		{
			"wenn": "entwicklung",
			"titel": "Entwicklungs-Variante ohne Akku",
			"text": "Statt Akku-Platine und Akkus den Sockel 13 in den Akku-Zaun drücken (Klemmrippen), den Pi mit 4 × M2,5 × 6 auf die Bolzen schrauben – gleiche Lage und Höhe wie mit Akku, HDMI-/USB-C-Fenster und Kamerakabel passen. Der Pi bekommt Strom über sein eigenes USB-C-Netzteil (5,1 V / 5 A) durch das Service-Fenster. Servos, Lampen und Verstärker: das 12-V-Netzteil (mind. 3 A) an die GX16-Ladebuchse (Pins wie beim Laden: 2 Kontakte +, 2 Kontakte −); die 5-A-Sicherung bleibt in der Leitung, dahinter auf den Eingang des Step-down (6–36 V → 5 V). Nur 12 V verwenden, Polung prüfen – es gibt keinen Verpolungsschutz. In dieser Variante zeigen Akku-%, INA219 und Lade-LED nichts."
		},
		{
			"wenn": "v52",
			"titel": "SD-Karte (v5.2)",
			"text": "Die microSD-Karte steckt nicht im Pi, sondern im Einbau-Kartenhalter der Verlängerung (15 cm) hinter dem SD-Schlitz der Stirnwand: Karte wechseln ohne das Gehäuse zu öffnen. Stopfen 16 abziehen, Karte herausnehmen bzw. einschieben, Stopfen wieder eindrücken. Vorher MoveEye herunterfahren."
		},
		{
			"wenn": "v53",
			"titel": "Akku tauschen (v5.3)",
			"text": "Gerät ausschalten (Taste bzw. MoveEye → Strom), auf die Seite legen oder am Halter lassen, die 4 Schrauben M3 der Akkuklappe unten lösen, Klappe abnehmen. Jede Zelle zur Feder hin drücken und herauskippen; neue Zellen gleicher Ladung mit der Polung des Halters einsetzen. Klappe wieder aufschrauben (nicht überdrehen – die Einsätze halten auch handfest)."
		},
		{
			"wenn": "v53",
			"titel": "Luftführung (v5.3)",
			"text": "Frische Luft kommt durch die 3 Schlitze mit Regendach über dem Service-Fenster in den Luftkanal 27 und direkt in die Ansaugung des Active Cooler; die warme Luft aus den Kühlrippen geht wie bisher durch die Lüftungsschlitze daneben hinaus. Den Einlass nicht zukleben; die Kamerakabel liegen auf dem Kanal, nicht davor."
		}
	],
	"druckdateien_einzeln": [
		"MoveEye_v5-1_01_Unterteil.3mf",
		"MoveEye_v5-1_02_Deckel_mit_Laufring.3mf",
		"MoveEye_v5-1_03_Drehteller.3mf",
		"MoveEye_v5-1_04_Gabel_mit_Arm1.3mf",
		"MoveEye_v5-1_05_Arm2_Lagerseite.3mf",
		"MoveEye_v5-1_06_Kamerakopf.3mf",
		"MoveEye_v5-1_07_Seitendeckel.3mf",
		"MoveEye_v5-1_08_Lampenhalter_2x.3mf",
		"MoveEye_v5-1_09_Zwischenboden.3mf",
		"MoveEye_v5-1_10_HDMI_Stopfen.3mf",
		"MoveEye_v5-1_11_Fuss_4x.3mf",
		"v5-2/MoveEye_v5-2_01_Unterteil_v52.3mf",
		"v5-2/MoveEye_v5-2_02_Deckel_mit_Laufring.3mf",
		"v5-2/MoveEye_v5-2_03_Drehteller.3mf",
		"v5-2/MoveEye_v5-2_04_Gabel_mit_Arm1.3mf",
		"v5-2/MoveEye_v5-2_05_Arm2_Lagerseite.3mf",
		"v5-2/MoveEye_v5-2_06_Kamerakopf_v52.3mf",
		"v5-2/MoveEye_v5-2_07_Seitendeckel.3mf",
		"v5-2/MoveEye_v5-2_08_Lampenhalter_2x.3mf",
		"v5-2/MoveEye_v5-2_09_Zwischenboden.3mf",
		"v5-2/MoveEye_v5-2_10_Stopfen_HDMI_USB_v52.3mf",
		"v5-2/MoveEye_v5-2_11_Fuss_4x.3mf",
		"v5-2/MoveEye_v5-2_12_Blindstopfen_Weitwinkel.3mf",
		"v5-2/MoveEye_v5-2_13_Entwicklungs_Sockel.3mf",
		"v5-2/MoveEye_v5-2_14_Diffusor_Status_LED.3mf",
		"v5-2/MoveEye_v5-2_15_Pupillenring.3mf",
		"v5-2/MoveEye_v5-2_16_Stopfen_SD_v52.3mf",
		"v5-2/MoveEye_v5-2_17_Blindstopfen_Reserve.3mf",
		"v5-2/MoveEye_v5-2_18_Stopfen_Waermebild.3mf",
		"v5-2/MoveEye_v5-2_19_Stopfen_IR_Modul.3mf",
		"v5-2/MoveEye_v5-2_20_Stopfen_DS18B20.3mf",
		"v5-2/MoveEye_v5-2_21_Stopfen_Relais.3mf",
		"v5-2/MoveEye_v5-2_23_Stopfen_Mikrofon.3mf",
		"v5-2/MoveEye_v5-2_24_Stopfen_Lichtleiter.3mf",
		"v5-3/MoveEye_v5-3_01_Unterteil_v53.3mf",
		"v5-3/MoveEye_v5-3_02_Deckel_v53.3mf",
		"v5-3/MoveEye_v5-3_03_Drehteller.3mf",
		"v5-3/MoveEye_v5-3_04_Gabel_mit_Arm1.3mf",
		"v5-3/MoveEye_v5-3_05_Arm2_Lagerseite.3mf",
		"v5-3/MoveEye_v5-3_06_Kamerakopf_v52.3mf",
		"v5-3/MoveEye_v5-3_07_Seitendeckel.3mf",
		"v5-3/MoveEye_v5-3_08_Lampenhalter_2x.3mf",
		"v5-3/MoveEye_v5-3_09_Zwischenboden.3mf",
		"v5-3/MoveEye_v5-3_10_Stopfen_HDMI_USB_v52.3mf",
		"v5-3/MoveEye_v5-3_11_Fuss_4x.3mf",
		"v5-3/MoveEye_v5-3_12_Blindstopfen_Weitwinkel.3mf",
		"v5-3/MoveEye_v5-3_13_Entwicklungs_Sockel.3mf",
		"v5-3/MoveEye_v5-3_14_Diffusor_Status_LED.3mf",
		"v5-3/MoveEye_v5-3_15_Pupillenring.3mf",
		"v5-3/MoveEye_v5-3_16_Stopfen_SD_v52.3mf",
		"v5-3/MoveEye_v5-3_17_Blindstopfen_Reserve.3mf",
		"v5-3/MoveEye_v5-3_18_Stopfen_Waermebild.3mf",
		"v5-3/MoveEye_v5-3_19_Stopfen_IR_Modul.3mf",
		"v5-3/MoveEye_v5-3_20_Stopfen_DS18B20.3mf",
		"v5-3/MoveEye_v5-3_21_Stopfen_Relais.3mf",
		"v5-3/MoveEye_v5-3_23_Stopfen_Mikrofon.3mf",
		"v5-3/MoveEye_v5-3_24_Stopfen_Lichtleiter.3mf",
		"v5-3/MoveEye_v5-3_25_Halter_Wand_Baum.3mf",
		"v5-3/MoveEye_v5-3_26_Akkuklappe.3mf",
		"v5-3/MoveEye_v5-3_27_Luftkanal.3mf",
		"v5-3/MoveEye_v5-3_28_Adapter_UPS_HAT_alt.3mf"
	],
	"farben": {
		"kopf": "#f59a4a",
		"kopf_teile": [
			"turntable",
			"yoke",
			"arm2",
			"head",
			"side",
			"lamp1",
			"lamp2",
			"head52"
		],
		"grau": "#9a9ea3",
		"grau_teile": [
			"tub",
			"tub52",
			"lid",
			"shelf",
			"feet",
			"plug",
			"plug52",
			"sdplug",
			"resplug",
			"wplug",
			"sockel",
			"irplug",
			"feet2",
			"feet3",
			"feet4",
			"thplug",
			"dsplug",
			"rlplug",
			"micplug",
			"llplug",
			"tub53",
			"lid53",
			"hatch",
			"duct",
			"holder",
			"feet53",
			"feet53_2",
			"feet53_3",
			"feet53_4"
		],
		"turntable": "#f59a4a",
		"yoke": "#f59a4a",
		"arm2": "#f59a4a",
		"head": "#f59a4a",
		"side": "#f59a4a",
		"lamp1": "#f59a4a",
		"lamp2": "#f59a4a",
		"head52": "#f59a4a",
		"feet2": "#9a9ea3",
		"feet3": "#9a9ea3",
		"feet4": "#9a9ea3",
		"thplug": "#9a9ea3",
		"dsplug": "#9a9ea3",
		"rlplug": "#9a9ea3",
		"micplug": "#9a9ea3",
		"llplug": "#9a9ea3"
	},
	"version_v5": "5.4.1",
	"gehaeuse_standard": {
		"id": "v6",
		"daten": "simulator3d/inhalte/gehaeuse/v6_beta.json",
		"quelle": "hardware/gehaeuse/Quellcode/v6/",
		"name": "v6 (Standard)",
		"aeltere": {
			"id": "v5",
			"angeboten": false,
			"version": "5.4.1",
			"name": "5.4 (ältere Version)",
			"hinweis": "Gehäuse 5.4 (v5.3 mit Akku X1206) ist die ältere Version: weiter vollständig beschrieben und druckbar, aber nicht mehr der Standard. Neu bauen: Gehäuse v6."
		}
	},
	"pakete": {
		"stand": "02.11.2026",
		"liste": [
			{
				"id": "basis",
				"name": "Basis",
				"text": "Kopf + Wärmebild: Pi 5, Kopfkamera NoIR, Thermal-90, Schwenk-/Neigekopf, Licht weiss + IR, PIR, Lagesensor, Tasten, Status-LED; Unterteil v5.3 mit Stopfen, 12-V-Netzteil",
				"variante": {
					"gehaeuse": "v53",
					"akku": "netz",
					"mover": "ohne"
				},
				"bom": [
					"pi5",
					"cooler",
					"sd",
					"cam",
					"camcable",
					"therm",
					"servo",
					"pca",
					"elko",
					"bbs",
					"fett",
					"charger",
					"buck",
					"gx16",
					"fuse",
					"usbc",
					"psu12",
					"ledw",
					"ledir",
					"mosfet",
					"res",
					"pir",
					"mpu",
					"petg",
					"litze",
					"hdmi",
					"schrauben",
					"sdext",
					"taster",
					"sled",
					"insert",
					"tripodscrew",
					"ties",
					"ductfoam"
				],
				"extras": [
					"lte",
					"strap",
					"wallscrew"
				],
				"stopfen": [
					"12_Blindstopfen_Weitwinkel",
					"19_Stopfen_IR_Modul",
					"20_Stopfen_DS18B20",
					"21_Stopfen_Relais",
					"23_Stopfen_Mikrofon",
					"24_Stopfen_Lichtleiter"
				],
				"preis_chf": 473.75
			},
			{
				"id": "komplett",
				"name": "Komplett",
				"text": "v5.3 mit Weitwinkel-Kamera und IR-Modul 120°, Ton (Lautsprecher, Mikrofon), Sensoren (DS18B20, BME280), Relais; 12-V-Netzteil",
				"variante": {
					"gehaeuse": "v53",
					"akku": "netz",
					"mover": "ohne"
				},
				"bom": [
					"pi5",
					"cooler",
					"sd",
					"cam",
					"camcable",
					"therm",
					"servo",
					"pca",
					"elko",
					"bbs",
					"fett",
					"charger",
					"buck",
					"gx16",
					"fuse",
					"usbc",
					"psu12",
					"ledw",
					"ledir",
					"mosfet",
					"res",
					"pir",
					"mpu",
					"petg",
					"litze",
					"hdmi",
					"schrauben",
					"sdext",
					"taster",
					"sled",
					"camwide",
					"camcable2",
					"m2",
					"irmod",
					"mosfet3",
					"res_ir",
					"spk",
					"pam",
					"sound",
					"mic",
					"usbext",
					"foam",
					"hub",
					"ds18",
					"bme",
					"relay",
					"m12",
					"insert",
					"tripodscrew",
					"ties",
					"ductfoam"
				],
				"extras": [
					"lte",
					"strap",
					"wallscrew"
				],
				"stopfen": [],
				"preis_chf": 616.75
			},
			{
				"id": "autark",
				"name": "Autark",
				"text": "Komplett mit Akku (Geekworm X1206, 4 × 21700) und Ladequelle (12-V-Netzteil an der GX16, 9–18 V; Solar über Regler als Extra)",
				"variante": {
					"gehaeuse": "v53",
					"akku": "ups",
					"mover": "ohne"
				},
				"bom": [
					"pi5",
					"cooler",
					"sd",
					"cam",
					"camcable",
					"therm",
					"servo",
					"pca",
					"elko",
					"bbs",
					"fett",
					"gx16",
					"fuse",
					"ledw",
					"ledir",
					"mosfet",
					"res",
					"pir",
					"mpu",
					"petg",
					"litze",
					"hdmi",
					"schrauben",
					"sdext",
					"taster",
					"sled",
					"camwide",
					"camcable2",
					"m2",
					"irmod",
					"mosfet3",
					"res_ir",
					"spk",
					"pam",
					"sound",
					"mic",
					"usbext",
					"foam",
					"hub",
					"ds18",
					"bme",
					"relay",
					"m12",
					"ups",
					"cells",
					"fuse2",
					"dcplug",
					"xhkabel",
					"psw",
					"chled",
					"lader12",
					"insert",
					"tripodscrew",
					"ties",
					"ductfoam"
				],
				"extras": [
					"ina",
					"solar",
					"solarreg",
					"lte",
					"strap",
					"wallscrew"
				],
				"stopfen": [],
				"preis_chf": 782.07
			}
		],
		"spaeter": [
			{
				"id": "solo",
				"name": "Solo"
			},
			{
				"id": "mobil",
				"name": "Mobil"
			}
		]
	},
	"bom_gruppen": {
		"rechner": "Rechner",
		"kopf": "Kopf: Kameras, Schwenken / Neigen",
		"vorne": "Vorne im Unterteil: Weitwinkel-Kamera, IR-Modul, PIR",
		"licht": "Licht an der Gabel",
		"strom": "Strom",
		"audio": "Audio",
		"sensor": "Sensoren",
		"kabel": "Kabel, Druck, Notfall",
		"v6": "Gehäuse: Lager, Schrauben, Einsätze, Dichtung",
		"befestigung": "Befestigung (Stativ, Wand, Baum)",
		"neu51": "Neu in v5.1",
		"spaeter": "Später",
		"v52": "Variante v5.2 (Weitwinkel-Kamera, eigenes Unterteil)",
		"mover": "Mover",
		"v53": "Variante v5.3 (Einsätze, Akkuklappe, Halter, Luftkanal)"
	},
	"nachruesten": {
		"titel": "🔧 Spezialteile (provisorisch)",
		"hinweis": "Provisorische Teile für das gedruckte Gehäuse v6 – sie kommen später fest ins Gehäuse und entfallen mit der Gehäuse-Beta. Alle zusammen auf der Druckplatte «Zusatzteile». Masse zum Teil aus Fotos geschätzt: vor dem Einbau nachmessen.",
		"gruppen": [
			{
				"id": "taster_psw",
				"titel": "Taster PSW (Geekworm X1206) von aussen drücken",
				"text": "Der Taster PSW sitzt seitlich an der vorderen Kante der X1206-Platine und zeigt zur vorderen Wand (ca. 24 mm hinter der Innenwand, ca. 52 mm von der linken Innenwand – aus einem Foto geschätzt). Eine Führung an der Innenwand lenkt einen Zahnstocher durch ein Loch Ø 3 genau auf den Taster; ein Stopfen schliesst das Loch.",
				"teile": [
					{
						"id": "taster_fuehrung",
						"datei": "Taster_Fuehrung.stl",
						"name": "Führung für Taster PSW",
						"masse": "Flansch 18 × 18 × 2 mm · Röhrchen 22 mm, innen Ø 3,2, aussen Ø 7",
						"material": "PETG",
						"stueck": 1,
						"druck": "Flansch unten auf dem Druckbett, ohne Stützen, 100 % Füllung, Schicht 0,12–0,16 mm, ca. 10 min",
						"quelle": "repo"
					},
					{
						"id": "taster_stopfen",
						"datei": "Taster_Stopfen.stl",
						"name": "Stopfen mit Lasche (fürs Loch Ø 3)",
						"masse": "Kopf Ø 6 · Zapfen Ø 2,9 × 3 mm · Lasche",
						"material": "TPU (empfohlen) oder PETG",
						"stueck": 1,
						"druck": "Kopf unten, ohne Stützen, TPU empfohlen (dichtet besser), ca. 5 min",
						"quelle": "repo"
					}
				],
				"material": [
					"Moosgummi (Streifen, legt den X1206 fest)",
					"Bohrer Ø 3 mm, Senker",
					"Kleber (Sekundenkleber oder 2-K)",
					"Zahnstocher (zum Ausrichten und zum Einschalten)"
				],
				"schritte": [
					"Moosgummi einlegen (unter / neben den X1206, wie in der Skizze), damit die Platine nicht mehr rutscht.",
					"Höhe der Tastermitte über dem Boden messen (und den Abstand zur linken Innenwand, ca. 52 mm).",
					"Von aussen in die vordere Wand ein Loch Ø 3 bohren, aussen leicht ansenken.",
					"Zahnstocher von aussen durchs Loch bis auf den Taster stecken.",
					"Führung innen über den Zahnstocher schieben und den Flansch an die Innenwand kleben.",
					"Zahnstocher drin lassen, bis der Kleber hart ist – so bleibt die Führung genau auf den Taster ausgerichtet.",
					"Einschalten: Zahnstocher durchs Loch stecken und kurz drücken; danach das Loch mit dem Stopfen schliessen."
				],
				"bilder": [
					{
						"id": "taster_vorschau",
						"datei": "Taster_Teile_Vorschau.jpg",
						"ic": "🧩",
						"titel": "Vorschau der Teile"
					},
					{
						"id": "taster_skizze",
						"datei": "Taster_Fuehrung_Skizze.jpg",
						"ic": "📐",
						"titel": "Skizze (Schnitt, Masse vorläufig)"
					}
				]
			},
			{
				"id": "kopf_sg90",
				"titel": "Kopf + Seitendeckel für den Tilt-Servo SG90",
				"text": "Statt 06 Kopf und 07 Seitendeckel, wenn als Tilt-Servo ein SG90 eingebaut wird (Masse des Besitzers: A 32,4 · B 23,4 · C 20,0 · D 6 · E 31,3 · G 12 · H 27,5 mm). Sonst gleich wie der v6-Kopf.",
				"teile": [
					{
						"id": "kopf_sg90",
						"datei": "MoveEye_06_Kopf_SG90_provisorisch.stl",
						"quelle": "repo",
						"name": "Kopf SG90 (statt 06)",
						"masse": "ca. 48 × 64 × 64 mm",
						"material": "PETG oder ASA",
						"stueck": 1,
						"druck": "offene Seite unten, ohne Stützen, 20 % Füllung"
					},
					{
						"id": "seitendeckel_sg90",
						"datei": "MoveEye_07_Seitendeckel_SG90_provisorisch.stl",
						"quelle": "repo",
						"name": "Seitendeckel SG90 (statt 07)",
						"masse": "ca. 47 × 61 × 37 mm",
						"material": "PETG oder ASA",
						"stueck": 1,
						"druck": "flach, ohne Stützen, 40 % Füllung"
					}
				],
				"bilder": [
					{
						"id": "kopf_sg90_vorschau",
						"datei": "Kopf_SG90_Vorschau.jpg",
						"ic": "🧩",
						"titel": "Vorschau Kopf SG90"
					},
					{
						"id": "sg90_skizze",
						"datei": "../Servos/SG90_Messskizze.jpg",
						"ic": "📐",
						"titel": "Messskizze Servo (A–H)"
					}
				]
			},
			{
				"id": "dreh_adapter",
				"titel": "Dreh-Servo-Adapter 2,5 mm (FT90M)",
				"text": "Zwischen dem Horn des Dreh-Servos (FT90M, 280°) und dem Drehteller: gleicht 2,5 mm Höhe aus; das Horn liegt in der Tasche unten, der Zapfen oben greift in die Mulde des Drehtellers. Hornschraube länger nehmen.",
				"teile": [
					{
						"id": "dreh_adapter",
						"datei": "Drehservo_Adapter_2_5mm.stl",
						"quelle": "repo",
						"name": "Dreh-Servo-Adapter 2,5 mm",
						"masse": "ca. 41 × 14 × 6,3 mm",
						"material": "PETG oder ASA",
						"stueck": 1,
						"druck": "Platte unten, Zapfen oben, ohne Stützen, 100 % Füllung"
					}
				]
			},
			{
				"id": "klebehalter",
				"titel": "Klebehalter K1–K4",
				"text": "Die vier Halter im Unterteil (Teile 38–41, Platte K): werden innen angeklebt und kommen später fest ins Unterteil.",
				"teile": [
					{
						"id": "kleb_k1",
						"datei": "STL/MoveEye_v6-Test_38_Klebehalter_Mikrofon.stl",
						"quelle": "v6",
						"name": "Klebehalter K1: Mikrofon-Rahmen (Stirnwand innen, Mikrofon von oben einschieben)",
						"masse": "Teil 38",
						"material": "PETG",
						"stueck": 1,
						"druck": "Klebefläche (Wandseite) auf dem Bett, ohne Stützen"
					},
					{
						"id": "kleb_k2",
						"datei": "STL/MoveEye_v6-Test_39_Klebehalter_Konsole_USB.stl",
						"quelle": "v6",
						"name": "Klebehalter K2: Konsole USB-Soundkarte (Stirnwand über dem Lautsprecher, 2 Kabelbinder)",
						"masse": "Teil 39",
						"material": "PETG",
						"stueck": 1,
						"druck": "Klebefläche (Wandseite) auf dem Bett, ohne Stützen"
					},
					{
						"id": "kleb_k3",
						"datei": "STL/MoveEye_v6-Test_40_Klebehalter_Tablar_PCA9685.stl",
						"quelle": "v6",
						"name": "Klebehalter K3: Tablar PCA9685 (linke Wand, 4 × M2.5 × 6 selbstschneidend)",
						"masse": "Teil 40",
						"material": "PETG",
						"stueck": 1,
						"druck": "Klebefläche (Wandseite) auf dem Bett, ohne Stützen"
					},
					{
						"id": "kleb_k4",
						"datei": "STL/MoveEye_v6-Test_41_Klebehalter_Bock_PAM8403.stl",
						"quelle": "v6",
						"name": "Klebehalter K4: Bock PAM8403 (Boden, Platine in die Nut schieben)",
						"masse": "Teil 41",
						"material": "PETG",
						"stueck": 1,
						"druck": "stehend, Klebefläche unten, ohne Stützen"
					}
				]
			}
		],
		"entfaellt": "entfällt mit der Gehäuse-Beta",
		"platte": {
			"datei": "MoveEye_Platte_Zusatzteile_X2D.3mf",
			"titel": "Druckplatte «Zusatzteile» (X2D)",
			"text": "Alle Spezialteile auf einer Platte für den Bambu X2D (256 × 256 mm, für beide Düsen 235,5 mm breit genutzt, 5 mm Rand)."
		}
	},
	"bom_extra": {
		"pi5": {
			"preis": 85,
			"haendler": "pishop",
			"suche": "Raspberry Pi 5 8GB",
			"alt": "4 GB (SC1111) reicht auch",
			"gruppe": "rechner"
		},
		"cooler": {
			"preis": 10.9,
			"haendler": "bastelgarage",
			"suche": "Raspberry Pi 5 Aktiv Kühler",
			"alt": "DFRobot-Kühler (Bastelgarage 423487) passt",
			"gruppe": "rechner"
		},
		"sd": {
			"preis": 15,
			"haendler": "galaxus",
			"suche": "microSD 64GB A2",
			"alt": "jede A2-Karte einer Markenfirma",
			"gruppe": "rechner"
		},
		"cam": {
			"preis": 30,
			"haendler": "pishop",
			"suche": "Camera Module 3 NoIR",
			"gruppe": "kopf"
		},
		"camcable": {
			"preis": 5,
			"haendler": "pishop",
			"suche": "Raspberry Pi 5 Kamerakabel 500mm",
			"gruppe": "kopf"
		},
		"therm": {
			"preis": 70,
			"haendler": "pishop",
			"suche": "Waveshare Thermal Camera",
			"alt": "SKU 31941 ausgelaufen – Nachfolger bei Pi-Shop.ch",
			"gruppe": "kopf"
		},
		"servo": {
			"preis": 15.8,
			"haendler": "bastelgarage",
			"suche": "MG90S",
			"alt": "provisorisch: Tilt SG90 (Kopf + Seitendeckel SG90 aus «Spezialteile»), Pan FT90M 280° (Dreh-Servo-Adapter 2,5 mm)",
			"gruppe": "kopf"
		},
		"pca": {
			"preis": 12,
			"haendler": "bastelgarage",
			"suche": "PCA9685",
			"alt": "Klon «PCA9685 16 Kanal»",
			"gruppe": "kopf"
		},
		"elko": {
			"preis": 0.95,
			"haendler": "bastelgarage",
			"suche": "Elko 1000uF 25V",
			"alt": "1000 µF / 25 V geht auch",
			"gruppe": "kopf"
		},
		"bbs": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "Softair BB 6mm 0.20g",
			"gruppe": "kopf"
		},
		"fett": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "Silikonfett",
			"gruppe": "kopf"
		},
		"ups": {
			"preis": 55.0,
			"haendler": "geekworm",
			"suche": "X1206",
			"alt": "V2.0 nehmen (DC-Eingang 9–18 V); V1.1 nimmt nur 5–6 V. Unter den Pi, Pogo-Pins, Akku-Chip I2C 0x36",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"cells": {
			"preis": 132.92,
			"haendler": "galaxus",
			"suche": "Samsung INR21700-50E",
			"alt": "ohne Schutzplatine, höchstens 70,5 × 21,1 mm; Molicel P45B. 4 gleiche Zellen aus einer Lieferung, beim Einsetzen gleiche Spannung (± 0,05 V): die Zellen liegen parallel",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"charger": {
			"preis": 34,
			"haendler": "berrybase",
			"suche": "Pololu D36V50F5",
			"alt": "nur bei BerryBase (de) gefunden",
			"wenn": "netz",
			"gruppe": "strom"
		},
		"buck": {
			"preis": 6.9,
			"haendler": "bastelgarage",
			"suche": "Step-Down 6-36V 5V 4A",
			"alt": "Pololu #3782",
			"wenn": "netz",
			"gruppe": "strom"
		},
		"gx16": {
			"preis": 8.9,
			"haendler": "bastelgarage",
			"suche": "GX16-4P",
			"gruppe": "strom"
		},
		"fuse": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "Sicherungshalter fliegend ATM",
			"gruppe": "strom"
		},
		"fuse2": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "Sicherungshalter fliegend ATM",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"usbc": {
			"preis": 1.7,
			"haendler": "berrybase",
			"suche": "USB-C Kabel offenes Ende",
			"alt": "USB-C-Kabel mit offenem Ende (BerryBase 125190)",
			"wenn": "netz",
			"gruppe": "strom"
		},
		"buck_dev": {
			"preis": 6.9,
			"haendler": "bastelgarage",
			"suche": "Step-Down 6-36V 5V 4A",
			"alt": "Pololu #3782",
			"wenn": "entwicklung",
			"gruppe": "strom"
		},
		"dcplug": {
			"preis": 3.0,
			"haendler": "galaxus",
			"suche": "DC Stecker 5.5 2.1 Kabel",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"xhkabel": {
			"preis": 4.0,
			"haendler": "galaxus",
			"suche": "JST XH 2.54 2 Pin Kabel",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"psw": {
			"preis": 6.0,
			"haendler": "bastelgarage",
			"suche": "Taster 12mm IP67",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"chled": {
			"preis": 2,
			"haendler": "bastelgarage",
			"suche": "LED 3mm grün",
			"gruppe": "strom"
		},
		"cled": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "RGB LED diffuse 5mm common cathode",
			"optional": true,
			"gruppe": "strom"
		},
		"ledw": {
			"preis": 8,
			"haendler": "galaxus",
			"suche": "LED Modul 18mm weiss",
			"gruppe": "licht"
		},
		"ledir": {
			"preis": 8,
			"haendler": "galaxus",
			"suche": "IR LED Modul 850nm",
			"alt": "850 nm statt 940 nm (NoIR sieht es besser)",
			"gruppe": "licht"
		},
		"mosfet": {
			"preis": 9.8,
			"haendler": "bastelgarage",
			"suche": "MOSFET AOD4184",
			"alt": "je ein Modul für weiss (Kanal 2) und IR (Kanal 3); kein IRF520",
			"gruppe": "licht"
		},
		"res": {
			"preis": 1,
			"haendler": "bastelgarage",
			"suche": "Widerstand 2W",
			"gruppe": "licht"
		},
		"spk": {
			"preis": 6,
			"haendler": "bastelgarage",
			"suche": "Lautsprecher rund 40mm 4 Ohm",
			"gruppe": "audio"
		},
		"pam": {
			"preis": 9.9,
			"haendler": "bastelgarage",
			"suche": "PAM8403",
			"alt": "Fermion 3W (Bastelgarage 421925)",
			"gruppe": "audio"
		},
		"sound": {
			"preis": 8,
			"haendler": "galaxus",
			"suche": "USB Soundkarte",
			"gruppe": "audio"
		},
		"mic": {
			"preis": 10,
			"haendler": "galaxus",
			"suche": "USB Mini Mikrofon",
			"gruppe": "audio"
		},
		"usbext": {
			"preis": 5,
			"haendler": "galaxus",
			"suche": "USB-A Verlängerung 15cm",
			"gruppe": "audio"
		},
		"foam": {
			"preis": 3,
			"haendler": "galaxus",
			"suche": "Akustikschaum",
			"gruppe": "audio"
		},
		"pir": {
			"preis": 5.9,
			"haendler": "bastelgarage",
			"suche": "Micro PIR AS312",
			"gruppe": "vorne"
		},
		"mpu": {
			"preis": 10.9,
			"haendler": "bastelgarage",
			"suche": "MPU-6050",
			"gruppe": "sensor"
		},
		"petg": {
			"preis": 20,
			"haendler": "galaxus",
			"suche": "Bambu PETG HF",
			"alt": "eSun PETG (Bastelgarage 421203)",
			"gruppe": "kabel"
		},
		"litze": {
			"preis": 15,
			"haendler": "conrad",
			"suche": "Silikonlitze 20 AWG",
			"gruppe": "kabel"
		},
		"hdmi": {
			"preis": 5,
			"haendler": "berrybase",
			"suche": "Micro-HDMI Kabel",
			"gruppe": "kabel"
		},
		"hub": {
			"preis": 12,
			"haendler": "galaxus",
			"suche": "USB Hub 4 Port kompakt",
			"gruppe": "audio"
		},
		"ds18": {
			"preis": 5.9,
			"haendler": "bastelgarage",
			"suche": "DS18B20 wasserdicht",
			"alt": "+ Widerstand 4,7 kΩ",
			"gruppe": "sensor"
		},
		"bme": {
			"preis": 17.9,
			"haendler": "bastelgarage",
			"suche": "Gravity BME280",
			"gruppe": "sensor"
		},
		"relay": {
			"preis": 5.5,
			"haendler": "bastelgarage",
			"suche": "1-Kanal Relais Modul",
			"gruppe": "sensor"
		},
		"m12": {
			"preis": 1.5,
			"haendler": "bastelgarage",
			"suche": "Kabelverschraubung M12",
			"alt": "GX12-3P",
			"gruppe": "sensor"
		},
		"ina": {
			"preis": 12.9,
			"haendler": "bastelgarage",
			"suche": "Gravity INA219",
			"optional": true,
			"gruppe": "strom"
		},
		"lte": {
			"preis": 50,
			"haendler": "galaxus",
			"suche": "LTE USB Stick",
			"optional": true,
			"gruppe": "spaeter"
		},
		"camwide": {
			"preis": 35,
			"haendler": "pishop",
			"suche": "Camera Module 3 Wide NoIR",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"irmod": {
			"preis": 8,
			"haendler": "bastelgarage",
			"suche": "IR LED 850nm 3W Linse 120",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"m2": {
			"preis": 3,
			"haendler": "bastelgarage",
			"suche": "Schraube M2x6 Kunststoff selbstschneidend",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"sdext": {
			"preis": 8,
			"haendler": "galaxus",
			"suche": "microSD Verlängerungskabel 15cm Einbau",
			"wenn": "v52",
			"gruppe": "rechner"
		},
		"mosfet3": {
			"preis": 4.9,
			"haendler": "bastelgarage",
			"suche": "MOSFET AOD4184",
			"alt": "dazu Vorwiderstand 47 Ω / 0,5 W; oder ein kleiner Logic-Level-MOSFET (AO3400)",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"irled5": {
			"preis": 1,
			"haendler": "bastelgarage",
			"suche": "IR LED 5mm 850nm",
			"alt": "nur für IR_TYP = «5mm» in v52.py – Standard ist das IR-Modul 120° (irmod), nicht zusätzlich kaufen (+ 47 Ω / 0,5 W)",
			"wenn": "v52",
			"optional": true,
			"gruppe": "v52"
		},
		"res_ir": {
			"preis": 0.5,
			"haendler": "bastelgarage",
			"suche": "Widerstand 2W",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"taster": {
			"preis": 12,
			"haendler": "bastelgarage",
			"suche": "Taster 12mm IP67",
			"wenn": "v52",
			"gruppe": "strom"
		},
		"sled": {
			"preis": 1,
			"haendler": "bastelgarage",
			"suche": "RGB LED 5mm",
			"wenn": "v52",
			"gruppe": "licht"
		},
		"camcable2": {
			"preis": 4,
			"haendler": "pishop",
			"suche": "Raspberry Pi 5 Kamerakabel 200mm",
			"wenn": "v52",
			"gruppe": "vorne"
		},
		"psu12": {
			"preis": 20,
			"haendler": "galaxus",
			"suche": "Netzteil 12V 3A",
			"wenn": "netz",
			"gruppe": "strom"
		},
		"psu12_dev": {
			"preis": 20,
			"haendler": "galaxus",
			"suche": "Netzteil 12V 3A",
			"wenn": "entwicklung",
			"gruppe": "strom"
		},
		"lader12": {
			"preis": 20,
			"haendler": "galaxus",
			"suche": "Netzteil 12V 3A",
			"alt": "oder Solar über einen Regler mit 12-V-Ausgang (solar + solarreg, optional). Mit dem X1206 an der GX16 nur 9–18 V: 24-V-Quellen und Solarpanels direkt (Leerlauf über 18 V) passen nicht mehr",
			"wenn": "ups",
			"gruppe": "strom"
		},
		"solar": {
			"preis": 45,
			"haendler": "galaxus",
			"suche": "Solarpanel 30W 18V",
			"alt": "Strom messen: INA219 (ina, 0x44)",
			"wenn": "ups",
			"optional": true,
			"gruppe": "strom"
		},
		"solarreg": {
			"preis": 15,
			"haendler": "galaxus",
			"suche": "MPPT Solar Laderegler Modul",
			"alt": "Der X1206 nimmt am DC-Eingang höchstens 18 V: ein Panel direkt oder 24-V-Systeme passen nicht. Grössere Panels nur mit einem Regler, der 12 V liefert",
			"wenn": "ups",
			"optional": true,
			"gruppe": "strom"
		},
		"motorhat": {
			"preis": 25,
			"haendler": "pishop",
			"suche": "Motor HAT",
			"alt": "Waveshare Motor Driver HAT",
			"wenn": "mover",
			"gruppe": "mover"
		},
		"chassis": {
			"preis": 60,
			"haendler": "galaxus",
			"suche": "Kettenfahrwerk Roboter",
			"wenn": "mover",
			"gruppe": "mover"
		},
		"schrauben": {
			"preis": 12,
			"haendler": "galaxus",
			"suche": "Schraubensortiment M2 M2.5 M3",
			"gruppe": "kabel"
		},
		"psu_pi": {
			"preis": 15,
			"haendler": "pishop",
			"suche": "Raspberry Pi 27W USB-C Netzteil",
			"wenn": "entwicklung",
			"gruppe": "strom"
		},
		"insert": {
			"preis": 15,
			"haendler": "galaxus",
			"suche": "ruthex Gewindeeinsatz M3",
			"wenn": "v53",
			"gruppe": "v6"
		},
		"tripodscrew": {
			"preis": 4,
			"haendler": "galaxus",
			"suche": "Stativschraube 1/4 Zoll 16mm",
			"wenn": "v53",
			"gruppe": "befestigung"
		},
		"strap": {
			"preis": 8,
			"haendler": "galaxus",
			"suche": "Spanngurt 25mm Klemmschloss",
			"wenn": "v53",
			"optional": true,
			"gruppe": "befestigung"
		},
		"wallscrew": {
			"preis": 3,
			"haendler": "galaxus",
			"suche": "Schrauben Dübel Set 5mm",
			"wenn": "v53",
			"optional": true,
			"gruppe": "befestigung"
		},
		"ties": {
			"preis": 3,
			"haendler": "galaxus",
			"suche": "Kabelbinder 2.5mm",
			"wenn": "v53",
			"gruppe": "kabel"
		},
		"ductfoam": {
			"preis": 4,
			"haendler": "galaxus",
			"suche": "Moosgummi Streifen selbstklebend 10mm",
			"wenn": "v53",
			"gruppe": "rechner"
		}
	}
}
# Gehäuse-Varianten: id -> {name, teile, ersetzt, druckdateien, anleitung, hinweis, nachmessen (deutsch, T.t übersetzt)}
const GEHAEUSE_VARIANTEN := {
	"v52": {"name": "Variante v5.2: Weitwinkel-Kamera im Unterteil", "teile": ["tub52", "wide", "irled", "mosfet52", "cable_cam1", "cable_cam0_52", "buttons", "sled", "plug52", "sdplug", "head52", "diff52", "resplug", "lampdrv", "fuseh"], "ersetzt": {"tub52": "tub", "mosfet52": "mosfet", "cable_cam0_52": "cable_cam", "plug52": "plug", "head52": "head"}, "druckdateien": ["v5-2/MotionWatch_v5-2_Platte_A_Unterteil.3mf", "v5-2/MotionWatch_v5-2_Platte_B_Deckel_Kopf.3mf"], "anleitung": "Dokumente/LIESMICH_Montage_v5-2.md", "hinweis": "Platte A und B v5.2 ersetzen die Platten v5.1 (Unterteil mit Weitwinkel-Fenster, Service-Fenster HDMI/USB-C, SD-Schlitz; Kopf mit Status-LED). Vor dem Druck die Liste «Nachmessen» prüfen.", "nachmessen": ["IR-Modul: Ø 18,8 mm, Länge 14 mm, Linse vorne Ø 17 mm (IRW_MOD_D, IRW_MOD_L, IRW_LENS_D)", "Weitwinkel-Kamera: Linsenhöhe 11,4 mm ab Platine, Linsenmitte 9,5 mm unter der Platinen-Oberkante, Frontlinse Ø 6 mm (WC_LENS_H, WC_LENS_FROM_TOP, WC_R0)", "Lage der Buchsen CAM/DISP 0 und 1 am Pi 5 (Kabelkamm FPC_X0, PI_CAM0_XY, PI_CAM1_XY)", "Abstände: IR-Modul–Kamera-Fenster (Steg 3,2 mm, Trennsteg 2 mm vor der Wand), IR-Modul–Lautsprecher 11 mm, Kabel–Lüfter 4 mm / Ansaugung 8 mm, Kabel–Lüftungsschlitze 9 mm", "Geekworm X1206 mit Akkus (108 × 85 mm Platine; Modell noch UPS HAT (E): 90 × 80 × 26 mm)", "Service-Fenster: Lage USB-C (x 85) und HDMI am Pi 5; SD: microSD-Verlängerung mit Einbau-Kartenhalter (Lochabstand 18 mm, Platine ca. 22 × 15 mm)", "Lampentreiber: noch unbekannt – Feld 30 × 20 mit 2 Domen M2,5 ist ein Platzhalter (DRV_HOLES); Sicherungshalter 30 × 13 × 10 (FUSE_*)"]},
	"v53": {"name": "Variante v5.3: v5.2 mit Einsätzen, Akkuklappe, Halter, Luftkanal", "teile": ["tub53", "lid53", "hatch", "duct", "holder", "feet53", "feet53_2", "feet53_3", "feet53_4", "cable_cam1_53", "cable_cam0_53"], "ersetzt": {"tub53": "tub52", "lid53": "lid", "feet53": "feet", "feet53_2": "feet2", "feet53_3": "feet3", "feet53_4": "feet4", "cable_cam1_53": "cable_cam1", "cable_cam0_53": "cable_cam0_52"}, "druckdateien": ["v5-3/MotionWatch_v5-3_Platte_A_Unterteil.3mf", "v5-3/MotionWatch_v5-3_Platte_B_Deckel_Kopf.3mf", "v5-3/MotionWatch_v5-3_Platte_C_Halter.3mf"], "anleitung": "Dokumente/LIESMICH_Montage_v5-3.md", "hinweis": "Platten A, B und C v5.3 ersetzen die Platten v5.2 (Unterteil mit Einsätzen, Akkuklappe, Lufteinlass und Ösen; Deckel mit Öse; Halter und Akkuklappe auf Platte C). v5.3 war ab 02.11.2026 der Standard von Gehäuse 5.x; ab Gehäuse 6.0.0 ist v6 der Standard, v5.3, v5.2 und v5.1 bleiben als ältere Versionen wählbar. Vor dem Druck die Liste «Nachmessen» prüfen.", "nachmessen": ["Geekworm X1206: Höhe mit Akkus, Lage des Akkuhalters, Löcher für den Pi, Buchsenseite? Platine 108 × 85 mm – grösser als der Akku-Zaun (v5.BAT_*, OPEN_*)", "Gewindeeinsatz: Bohrung Ø 4,0 / Länge 5,7 nach Herstellerangabe (ruthex M3 × 5,7) – bei anderem Einsatz INS_D / INS_L anpassen", "Active Cooler: Oberkante z 55,5, Ansaugöffnung 23 × 24 mm, Ausblasrichtung der Rippen (COOL_*, FAN_IN)", "Füsse v5.3 in den Ecken: Gerät steht stabil, Halter-Mulden passen (FEET53)", "Halter: Gurt 25 mm passt durch die Schlitze 4 × 28 mm, Wandschrauben Ø 5"]},
}
