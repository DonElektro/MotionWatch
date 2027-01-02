#@ MoveEye – Teil 639zzzzzzzzzzzzzf: «📸 Panorama / 360°-Foto» (Besitzer 19.12.2026, Fragebogen 22:05 + Codewort 22:11) – der Kopf fährt
#@   automatisch in Schritten rundum (360°: mehrere Kipp-Reihen), nimmt Bilder auf und setzt sie nahtlos zusammen; Knopf 📸 auf dem
#@   Live-Reiter neben 📷 Foto (Web und Fenster), Ergebnis im Digitalen Rucksack (Ordner «📸 Panorama») UND im Verlauf (Art 📸 / 🌐,
#@   Filter), «⛶ Vollbild» (360° als Kugel, WebGL), Zeitraffer aus Panoramas / 360° (360°-Video mit Spherical-Metadaten), Nadir Variante 4.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, rucksack, web, fenster, programm
#@ Einstieg: pnr_start() / pnr_cancel() / pnr_state(), pnr_plan(), pnr_project() (eigene Projektion aus den Winkeln, pnr_refine), pnr_stitch_cv(),
#@   pnr_nadir() (Variante 4 + Abzeichen), pnr_tl_tick() / pnr_tl_render() (aus Timelapse.update / timelapse_render 220, tld_tick 639zzzv),
#@   pnr_mp4_spherical(), PNR_VIEW_JS (window.mwPano: Live, REC_PAGE, TAUSCH_PAGE), _tcp_639zzzzzzzzzzzzzf (TEXT_CHOICE_HOOKS: timelapse_kind),
#@   (OpenCV-Stitcher), pnr_gpano_jpeg() / pnr_gpano_read() (XMP «GPano»), pnr_alarm(), _639zzzzzzzzzzzzzf_routes() (ROUTE_HOOKS:
#@   /api/pano GET / POST, /api/pano/last.jpg, /api/pano/thumb/<n>.jpg), _ra_639zzzzzzzzzzzzzf (ROLE_HOOKS: Recht «arm» wie der Foto-Knopf), PNR_WEB_JS (Live-Reiter);
#@   5.12.0 Mosaik: pnr_grid() / pnr_thumb_put() / pnr_cover() / pnr_rest() / pnr_mosaic() (Stand von /api/pano), pnr_window_progress() (Fenster);
#@   «📱 Handy bewegen» im Vollbild: PNR_VIEW_JS (gy / look / onOri / gyroApply, window.mwPano.view() für Tests);
#@   Breite / Höhe (20.12.2026): pnr_choice() / pnr_choice_save() (CFG pano_width / pano_rows), _pnr_wide_rows(), pnr_wide_geom(),
#@   pnr_ratio_est() / pnr_ratio_txt() (Seitenverhältnis vor dem Start), pnr_crop_box() (schwarze Ränder), pnr_fit(),
#@   /api/pano POST action «choice», Fenster pnr_window_choose() / pnr_window_info(); «Zusammensetzen» (20.12.2026 20:18): pnr_join_choice(),
#@   pnr_join_method(), pnr_join_est(kind, quality, n, method) (CFG pano_join)
#@ Überschreibt: –
#@ Startet: – (die Aufnahme läuft auf Knopfdruck in einem eigenen Faden «panorama»)
#@ Tests: werkzeuge/panorama_test.py, pnr_selftest
#@ Entscheide: Panorama / 360°-Foto (Besitzer, Fragebogen 19.12.2026 22:05, Codewort 22:11; Ergänzungen 22:13–22:16, Codewort 22:19;
#@   Nadir «4», Codewort 22:23); Mosaik-Vorschau + Restzeit + «📱 Handy bewegen» (Besitzer 20.12.2026, Codewort); Breite × Höhe des breiten
#@   Panoramas (Besitzer 20.12.2026, «etwas zu breit, dürfte ruhig etwas höher sein»); «Zusammensetzen» einstellbar (20:18, Codewort) – siehe unten
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 19.12.2026 22:05, wörtlich; Codewort 22:11 «Die live an sich darf ausnahmsweise angepasst
# werden. So sei es»):
#   Art:      «Breites Panorama (eine Reihe), 360°-Kugelfoto (mehrere Reihen), Beides wählbar (Empfohlen)» → beides wählbar
#   Qualität: «Beides wählbar» → «Hoch (~1–2 Min., volle Kameraauflösung, mehr Bilder)» und «Schnell (~20 s, Vorschau-Qualität)»
#   Nacht:    «Ja, mit Hinweis «grau» (Empfohlen)» – nachts mit IR in Graustufen erlaubt, mit Hinweis
#   Ort:      «Live › 📸 neben Foto (Empfohlen)» – ein Knopf auf dem Live-Reiter neben dem bestehenden Foto-Knopf. AUSNAHME von der
#             Regel «Live-Reiter nicht ändern», ausdrücklich erlaubt («Die live an sich darf ausnahmsweise angepasst werden»). Nur
#             dieser eine Knopf, sonst Live unverändert. Das Ergebnis landet im Digitalen Rucksack (Ordner, mit Name / Datum).
#   Schutz:   «Erkennung läuft weiter, Alarm bricht ab (Empfohlen)» – während der Aufnahme bleibt die Erkennung aktiv; ein Alarm
#             bricht die Panorama-Fahrt sofort ab und der Kopf gehört wieder Schutz / Alarm (Kopf-Lenkung durch Alarm hat Vorrang).
#   Wer:      Claude hier mit Helfern; Release als MoveEye-Bündel; im Simulator gleich (MoveEye steuert den Kopf des Simulators über
#             die bestehende Verbindung, keine Godot-Änderung).
# Ergänzungen des Besitzers (19.12.2026 22:13–22:16, Codewort 22:19 «So sei es», wörtlich):
#   «Ich möchte, dass das Bild in meinem digitalen Rucksack scheint. Ich möchte es aber auch im normalen Verlauf der Bilder sehen, wenn
#   eins gemacht worden ist.» · «Die Vorschau soll im Vollbildmodus möglich sein» · «Selbstverständlich soll es auch entsprechende Filter
#   geben um die entsprechenden 360° oder Panoramabilder leicht zu finden» · «Ich will auch die Möglichkeit haben Zeitraffer Videos von
#   diesen 360° oder Panoramabilder zu machen so wie ich sie jetzt von einzelnen Bildern auch schon habe».
#   Plan: 1 Rucksack UND Verlauf › Aufnahmen (Art «📸 Panorama» / «🌐 360°», Vorschau = Ausschnitt) · 2 «⛶ Vollbild»: wischen dreht (360°
#   auch hoch / runter, Kugel-Ansicht ohne externe Quelle), zoomen, × · 3 Filter im Verlauf und im Rucksack · 4 Zeitraffer-Bildart
#   «📸 Panorama» / «🌐 360°», je ein Panorama «Schnell», kürzester Abstand 5 Min. (Servo-Verschleiss), 360°-Video mit Spherical-
#   Metadaten, Video in Rucksack + Verlauf, Alarm hat Vorrang.
# Entscheid Nadir (22:22 «4», Codewort 22:23): unterste Bildreihe nach unten verlängern und weich verwischen, darauf ein kleines rundes
#   Abzeichen mit MoveEye-Logo + Datum (+ Ort); Ort ab Werk AUS (Schalter pano_badge_place, Privatsphäre beim Teilen); gilt auch für
#   die Bilder im 360°-Zeitraffer; Texte 5 Sprachen, Schalter auch im Desktop-Fenster.
# Entscheide des Besitzers 20.12.2026 (wörtlich, Plan mit Codewort bestätigt) – Mosaik-Vorschau während der Aufnahme:
#   Wunsch: «mir ist aufgefallen, dass ich nicht viel Informationen habe wenn ich auf das Bild warte etwas weit unten hätte es noch genug
#   Platz um eine Vorschau des Bildes zu generieren oder zumindest, dass ich sehe. Wie viel vom Gesamtbild ist schon eingestellt und
#   vielleicht auch ne kleine Vorschau auf die Bilder, die bereits gemacht wurden»
#   Vorschau: «Mosaik-Raster (Empfohlen)» · Restzeit: «Ja, laufend nachrechnen (Empfohlen)» · Wiederöffnen: «Ja (Empfohlen)»
#   Umsetzung: pro Bild ein kleines JPEG (120 px, Q60) NUR im RAM (PNR["thumbs"]), frei am Ende / Abbruch; Raster = geplante Reihen (oben
#   zuerst) × Spalten nach Azimut; Abdeckung = Anteil der gefüllten Rasterfläche; Restzeit = bisherige Zeit pro Bild × verbleibende +
#   Anteil Zusammensetzen (Plan: 3 s Schnell / 8 s Hoch). Web: Mosaik im Panorama-Fenster (Live-Reiter selbst unverändert); Fenster: Canvas.
# Entscheide des Besitzers 20.12.2026 (wörtlich, Codewort) – «📱 Handy bewegen» im Vollbild:
#   Wunsch: «ich hätte jetzt noch gern im Vollbild die Möglichkeit nicht nur mit dem Finger das Bild zu bewegen, sondern ich möchte noch
#   einen Knopf, mit dem ich die Orientierung vom Handy übernehmen kann. Und quasi, indem ich das Handy in der Luft bewege, bewegt sich
#   auch die Ansicht des Bildes» · Start: «Knopf «📱 Handy bewegen» (Empfohlen)» (an / aus, ab Werk aus) · Finger: «Ja, Finger verschiebt
#   zusätzlich (Empfohlen)» · Wo: «Vollbild im Rucksack und Verlauf (Empfohlen), Auch beim 360°-Zeitraffer-Video» · breites Panorama nur
#   links / rechts; ohne sicheren Kontext (http) ein Hinweis auf den verschlüsselten Zugang (Tailscale / https).
# Entscheid des Besitzers 20.12.2026 (wörtlich bestätigt) – Grösse des breiten Panoramas:
#   «Aktuell ist es mir etwas zu breit, dürfte ruhig etwas höher sein» -> nur das BREITE Panorama (360°-Kugelfoto bleibt 2:1). Im
#   Panorama-Fenster (Web und Pi-Fenster) zwei Auswahlen: Breite 90° · 180° · 270° · rundum, Höhe 1 · 2 · 3 Reihen; gemessen ab der
#   Richtung, in die der Kopf gerade schaut (Mitte = aktuelle Pan- / Neige-Richtung); nie über pan_limit / tilt_limit hinaus – wird es
#   begrenzt, ein Hinweis. Ab Werk 180° · 2 Reihen, die letzte Wahl gemerkt (CFG, pro Gerät). Darunter Seitenverhältnis («≈ 3 : 1») und
#   Zeit live. Zusammensetzen: Stitcher zuerst (Hoch, wie bisher), Rückfall eigene Projektion; Grösse wie bisher an der längeren Seite.
#   Umsetzung: Breite = die äusseren Bilder reichen genau bis an die gewählte Breite; an der Schwenk-Grenze wird abgeschnitten (Mitte
#   bleibt, Hinweis «Hier nur {d}° breit»). Reihen: 1 Reihe wie bisher (höchstens ±25°); 2 / 3 Reihen um die aktuelle Höhe, an der
#   Neige-Grenze rückt das Band hinein (die Reihen bleiben), nur wenn der ganze Neige-Bereich zu klein ist, weniger Reihen (Hinweis).
#   Projektion: Band innerhalb ±50° zylindrisch, sonst äquirektangularer Ausschnitt. Rundum mit 360°-Servo: von der aktuellen Richtung aus.
#   Zeitraffer: die gemerkte Breite / Höhe, Mitte des Schwenkbereichs (jedes Bild dieselbe Ansicht); andere Grössen im Video mit
#   schwarzen Rändern eingepasst (nie verzerrt).
# Entscheid des Besitzers 20.12.2026 20:18 (Codewort): bestätigt – Höhe rückt an der Neige-Grenze hinein, neuer Zuschnitt (auch fürs
#   bisherige breite Panorama), Text «Breites Panorama». Stitcher NEU einstellbar: «Zusammensetzen» (pro Gerät gemerkt, im Panorama-
#   Fenster unter Breite / Höhe, Web und Pi-Fenster): «Automatisch» (ab Werk; wie heute: Stitcher nur bei «Hoch», bis 9 Bilder, sonst
#   eigene Projektion), «Immer Stitcher» (jede Qualität und Bildzahl; viele Bilder: Hinweis «kann mehrere Minuten dauern» mit
#   geschätzter Zeit; scheitert er, springt die eigene Projektion ein), «Immer eigene Projektion» (mit pnr_refine). Nur breit; 360°
#   immer eigene Projektion. Zeitschätzung je Wahl (pnr_join_est pro Bild, zuletzt gemessen pro Methode).
# Umsetzung:
#   * Plan (pnr_plan): Schritte aus dem Bildwinkel der Kopfkamera (cam_fov) und der erlaubten Reichweite = Servo-Typ (servo_half:
#     MG90S 180°, FT90M 280°) UND Schwenk- / Neige-Grenze (pan_limit / tilt_limit, ab Werk 90° / 60°). Überlappung Hoch 35 %,
#     Schnell 20 %; 360°: Reihen von −Neige-Grenze bis +Neige-Grenze, oben / unten weniger Spalten (cos der Höhe). Schlangenweg.
#   * Fahren: ein Beweger – servo_goto (Planer 072) als «Hand» (MANUAL wie Referenz-Scan / Platz einrichten): die Runde, der
#     Wertsachen-Blick und das Folgen warten. Nach jedem Schritt ruhen (refscan_settle), dann ein ruhiges Bild (_refscan_grab).
#     Hoch: Pi-Kamera-Standbild in voller Sensor-Auflösung über die Lupe (639zzzl, im Faden der Kamera) – NUR wenn der Schutz aus
#     ist (Regel 3.89: bei Schutz an kein Standbild-Dauerlauf, jedes kostet 0.3–0.8 s Blindzeit) – sonst das volle Kamerabild.
#     Belichtung: Pi-Kamera AE / AWB nach dem ersten Bild fest, am Schluss wieder automatisch; dazu Helligkeits-Ausgleich.
#   * Schutz: die Erkennung läuft weiter. Ein neuer Alarm (LED-Alarm, Eskalation, Alarm-Meldung person / prealarm / warm / noise,
#     Kopf soll zum Alarm drehen, Sabotage) bricht sofort ab: die Hand wird freigegeben (MANUAL = 0), der Kopf fährt NICHT zurück –
#     er gehört dem Alarm. Ein Alarm, der vor dem Start schon blinkte, zählt nicht (nur neue).
#   * Zusammensetzen: Breit + Hoch zuerst cv2.Stitcher (PANORAMA), Rückfall (und Schnell, und 360° immer) die eigene Projektion
#     aus den bekannten Winkeln (Lochkamera, Breit zylindrisch, 360° äquirektangular 2:1), Helligkeits-Ausgleich pro Bild,
#     weiche Übergänge; in Streifen gerechnet (wenig RAM). 360°: JPEG mit XMP «GPano» (Handy / Facebook zeigen es als 360°),
#     unten (der Kopf sieht nicht senkrecht hinunter) dunkel mit dezentem «MoveEye».
#   * Grösse: Breit Hoch höchstens 8000 px, Schnell 3200 px (an der längeren Seite); 360° Hoch höchstens 8000 × 4000, Schnell 4096 × 2048.
#   * Nacht (dunkel): IR-Licht an wie beim Platz einrichten, Ergebnis in Graustufen, Hinweis «grau».
#   * Rucksack: «Für alle», Ordner «📸 Panorama», Name «Panorama 2026-12-19 22-41.jpg» / «360-Foto …» (Simulator: «… Sim …»), Besitzer =
#     wer gedrückt hat. Rucksack aus / kein Speicher / Karte schreibgeschützt: in die Aufnahmen (Hinweis).
#   * Rechte wie der Foto-Knopf (/api/quick): Administrator und Benutzer mit dem Recht «Schutz» (arm); App-Schlüssel und Bedienermodus
#     wie beim Foto. Kind / Gast: 403. Protokoll: Start, Ende (Dauer, Methode), Abbruch (Grund, wer).
# ----------------------------------------------------------------------------
# Programmtext in der Zusatz-ZIP (PNR_PY, zd_exec; 31.12.2026, Platz in der Hauptdatei): gehört nicht zu Start, Schutz oder Alarm und
#   umhüllt nichts davon. Ohne ZIP fehlt nur das Panorama: 220 (Zeitraffer macht dann Fotos), 570 (Knopf), 639zzzv und 639zzzzzzzzzzzzzi fragen
#   vorher nach. Die gespeicherten Werte bleiben auch ohne ZIP erhalten (nächste Schleife).
for _k, _v in {"pano_width": 180, "pano_rows": 2, "pano_join": "auto", "timelapse_kind": "photo", "pano_badge_place": False}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)

PNR_PY = r'''
import struct as _pnr_struct

PNR_FOLDER = "📸 Panorama"
PNR_KINDS = ("wide", "sphere")
PNR_QUALITY = ("fast", "high")
PNR_Q = {"fast": {"ov": 0.20, "maxw": 3200, "sphw": 4096, "count": 1, "settle_k": 0.4},
         "high": {"ov": 0.35, "maxw": 8000, "sphw": 8000, "count": 2, "settle_k": 1.0}}
PNR_MAX_SHOTS = 48
PNR_WIDE_TILT = 25.0              # the row of a wide panorama: at most ±25° up / down (the cylinder gets very tall above that)
PNR_NADIR_DEG = 14.0             # the round badge at the bottom of a 360° photo (logo + date + place) - variant 4 (22:22)
PNR = {"busy": False, "phase": "", "step": 0, "n": 0, "t0": 0.0, "eta": 0.0, "kind": "", "quality": "", "by": "", "who": "",
       "cancel": "", "msg": "", "err": "", "night": False, "result": None, "seq": 0,
       "grid": None, "thumbs": {}, "t_last": 0.0, "t_join": 0.0, "join_est": 0.0}   # 5.12.0: mosaic (small pictures only in RAM)
PNR_TEST = {"alarm": False}       # tests: an alarm on demand
_PNR_LOCK = threading.Lock()

_HX_PNR = {
    "Panorama": ("Panorama", "Panorama", "Panorama", "Panorama"),
    "Panorama / 360° photo: the head turns round step by step and joins the pictures": (
        "Panorama / 360°-Foto: der Kopf fährt in Schritten rundum und setzt die Bilder zusammen",
        "Panorama / photo 360° : la tête tourne pas à pas et assemble les images",
        "Panorama / foto 360°: la testa gira a passi e unisce le immagini",
        "Panorama / foto 360°: il chau gira pass per pass e metta ensemen ils maletgs"),
    "📸 Panorama / 360° photo": ("📸 Panorama / 360°-Foto", "📸 Panorama / photo 360°", "📸 Panorama / foto 360°", "📸 Panorama / foto 360°"),
    "Wide panorama (one row)": ("Breites Panorama (eine Reihe)", "Panorama large (une rangée)", "Panorama largo (una fila)", "Panorama lad (ina rangada)"),
    "360° photo (several rows)": ("360°-Kugelfoto (mehrere Reihen)", "Photo 360° (plusieurs rangées)", "Foto 360° (più file)", "Foto 360° (pliras rangadas)"),
    "Fast (~20 s, preview quality)": ("Schnell (~20 s, Vorschau-Qualität)", "Rapide (~20 s, qualité aperçu)", "Veloce (~20 s, qualità anteprima)",
                                      "Svelt (~20 s, qualitad da prevista)"),
    "High (~1–2 min, full camera resolution, more pictures)": ("Hoch (~1–2 Min., volle Kameraauflösung, mehr Bilder)",
                                                               "Haute (~1–2 min, pleine résolution, plus d’images)",
                                                               "Alta (~1–2 min, piena risoluzione, più immagini)",
                                                               "Auta (~1–2 min, plaina resoluziun, dapli maletgs)"),
    "Start": ("Starten", "Démarrer", "Avvia", "Cumenzar"),
    "Cancel": ("Abbrechen", "Annuler", "Annulla", "Interrumper"),
    "Kind": ("Art", "Type", "Tipo", "Gener"),
    "Quality": ("Qualität", "Qualité", "Qualità", "Qualitad"),
    "pictures": ("Bilder", "images", "immagini", "maletgs"),
    "about": ("etwa", "environ", "circa", "circa"),
    "Turning and taking pictures": ("Fährt und nimmt Bilder auf", "Tourne et prend des images", "Gira e scatta le immagini", "Gira e fa maletgs"),
    "Joining the pictures": ("Setzt die Bilder zusammen", "Assemble les images", "Unisce le immagini", "Metta ensemen ils maletgs"),
    "Saving": ("Speichert", "Enregistre", "Salva", "Memorisescha"),
    "Panorama saved": ("Panorama gespeichert", "Panorama enregistré", "Panorama salvato", "Panorama memorisà"),
    "Show in the digital backpack": ("Im Rucksack ansehen", "Voir dans le sac à dos", "Vedi nello zaino", "Guardar en il satgados"),
    "Night: infrared, the picture is grey": ("Nacht: mit Infrarot, das Bild wird grau", "Nuit : infrarouge, l’image sera grise",
                                             "Notte: infrarosso, l’immagine sarà grigia", "Notg: infracotschen, il maletg daventa grisch"),
    "The detection keeps running - an alarm stops the panorama at once": (
        "Die Erkennung läuft weiter – ein Alarm bricht das Panorama sofort ab",
        "La détection continue – une alarme arrête le panorama aussitôt",
        "Il rilevamento continua – un allarme interrompe subito il panorama",
        "L’identificaziun cuntinuescha – in alarm interrumpa immediatamain il panorama"),
    "Stopped by an alarm - the head belongs to the alarm": ("Abgebrochen wegen Alarm – der Kopf gehört dem Alarm",
                                                            "Arrêté par une alarme – la tête appartient à l’alarme",
                                                            "Interrotto da un allarme – la testa appartiene all’allarme",
                                                            "Interrut d’in alarm – il chau tutga a l’alarm"),
    "Stopped": ("Abgebrochen", "Arrêté", "Interrotto", "Interrut"),
    "a panorama is already running": ("ein Panorama läuft schon", "un panorama est déjà en cours", "un panorama è già in corso",
                                      "in panorama è gia en lavur"),
    "no pan / tilt head": ("kein Schwenk-/Neigekopf", "pas de tête orientable", "nessuna testa orientabile", "nagin chau orientabel"),
    "the head is busy": ("der Kopf ist beschäftigt", "la tête est occupée", "la testa è occupata", "il chau è occupà"),
    "Saved in the recordings (the digital backpack is not available)": (
        "In die Aufnahmen gespeichert (der Digitale Rucksack ist nicht verfügbar)",
        "Enregistré dans les enregistrements (le sac à dos numérique n’est pas disponible)",
        "Salvato nelle registrazioni (lo zaino digitale non è disponibile)",
        "Memorisà en las registraziuns (il satgados digital n’è betg disponibel)"),
    "joined with": ("zusammengesetzt mit", "assemblé avec", "unito con", "mess ensemen cun"),
    "image matching": ("Bildabgleich", "correspondance d’images", "corrispondenza immagini", "cumparegliaziun da maletgs"),
    "the head angles": ("den Kopf-Winkeln", "les angles de la tête", "gli angoli della testa", "ils anguls dal chau"),
    "Panorama failed": ("Panorama fehlgeschlagen", "Échec du panorama", "Panorama non riuscito", "Panorama betg reussì"),
    "Coverage": ("Abdeckung", "Couverture", "Copertura", "Cuvrida"),
    "left: about": ("noch ca.", "encore env.", "ancora circa", "anc circa"),
    "Only 180° wide with this servo - the rest stays black": ("Mit diesem Servo nur {d}° breit – der Rest bleibt schwarz",
                                                               "Avec ce servo seulement {d}° – le reste reste noir",
                                                               "Con questo servo solo {d}° – il resto resta nero",
                                                               "Cun quest servo mo {d}° – il rest resta nair"),
}
hx_register(_HX_PNR)
_HX_PNR4 = {                                                       # 20.12.2026: width / height of the wide panorama
    "Wide panorama": ("Breites Panorama", "Panorama large", "Panorama largo", "Panorama lad"),
    "Width": ("Breite", "Largeur", "Larghezza", "Ladezza"),
    "Height": ("Höhe", "Hauteur", "Altezza", "Autezza"),
    "all round": ("rundum", "tout autour", "tutto intorno", "enturn"),
    "1 row": ("1 Reihe", "1 rangée", "1 fila", "1 rangada"),
    "2 rows": ("2 Reihen", "2 rangées", "2 file", "2 rangadas"),
    "3 rows": ("3 Reihen", "3 rangées", "3 file", "3 rangadas"),
    "Aspect ratio": ("Seitenverhältnis", "Format", "Proporzioni", "Proporziun"),
    "Middle = where the head looks now": ("Mitte = wohin der Kopf gerade schaut", "Milieu = là où la tête regarde maintenant",
                                          "Centro = dove guarda ora la testa", "Mez = nua ch’il chau guarda ussa"),
    "Only {d}° wide here (pan limit)": ("Hier nur {d}° breit (Schwenk-Grenze)", "Ici seulement {d}° de large (limite de rotation)",
                                        "Qui solo {d}° di larghezza (limite di rotazione)", "Qua mo {d}° lad (cunfin da rotaziun)"),
    "Joining": ("Zusammensetzen", "Assemblage", "Unione", "Cumposiziun"),
    "Automatic": ("Automatisch", "Automatique", "Automatico", "Automatic"),
    "Always stitcher": ("Immer Stitcher", "Toujours le stitcher", "Sempre lo stitcher", "Adina il stitcher"),
    "Always own projection": ("Immer eigene Projektion", "Toujours la propre projection", "Sempre la propria proiezione", "Adina l’atgna projecziun"),
    "With many pictures the stitcher can take several minutes": (
        "Mit vielen Bildern kann der Stitcher mehrere Minuten dauern", "Avec beaucoup d’images, le stitcher peut prendre plusieurs minutes",
        "Con molte immagini lo stitcher può durare diversi minuti", "Cun blers maletgs po il stitcher durar pliras minutas"),
    "Only {n} row(s) here (tilt limit)": ("Hier nur {n} Reihe(n) (Neige-Grenze)", "Ici seulement {n} rangée(s) (limite d’inclinaison)",
                                          "Qui solo {n} fila/e (limite d’inclinazione)", "Qua mo {n} rangada(s) (cunfin d’inclinaziun)"),
}
hx_register(_HX_PNR4)
PNR_JS_KEYS = tuple(_HX_PNR) + tuple(_HX_PNR4) + ("📸 always stands next to 📷 Photo - hide it with ✕",)


# ---- the plan: where the head looks for each picture ---------------------------------------------------------------------
def pnr_geo():
    """the field of view and the allowed reach (degrees): {"hf", "vf", "hp", "ht", "pan" (± allowed), "tilt" (± allowed), "wrap"}"""
    hf, vf = cam_fov()
    hp, ht = servo_half("pan"), servo_half("tilt")
    eh = min(hp, max(5.0, float(CFG.get("pan_limit", hp) or hp)))
    et = min(ht, max(0.0, float(CFG.get("tilt_limit", ht) or 0)))
    return {"hf": float(hf), "vf": float(vf), "hp": float(hp), "ht": float(ht), "pan": eh, "tilt": et, "wrap": eh >= 179.0}


def _pnr_cols(geo, step, eh_extra=1.0):
    """the azimuths of one row (degrees)"""
    if geo["wrap"]:
        n = max(2, int(math.ceil(360.0 / step)))
        return [-180.0 + 360.0 * (i + 0.5) / n for i in range(n)]
    eh = geo["pan"]
    n = max(1, int(math.ceil(2.0 * eh / step - 1e-6)) + 1) if eh > 0.5 else 1
    return [0.0] if n == 1 else [-eh + 2.0 * eh * i / (n - 1) for i in range(n)]


PNR_WIDTHS = (90, 180, 270, 360)                 # 20.12.2026 (Besitzer): the width of a wide panorama (360 = «rundum»)
PNR_ROWS = (1, 2, 3)                             # … and its height in rows
PNR_STITCH_MAX = 9                               # cv2.Stitcher only up to 9 pictures (one row as before; 3 rows x 6 took up to 9 min on a PC)
PNR_EQUI_EL = 50.0                               # a band reaching higher / lower than ±50°: equirectangular cut (a cylinder gets too tall)
PNR_JOINS = ("auto", "stitch", "angles")         # 20.12.2026 20:18 (Besitzer): «Zusammensetzen» Automatisch · Immer Stitcher · Immer eigene Projektion
for _k, _v in {"pano_width": 180, "pano_rows": 2, "pano_join": "auto"}.items():   # ab Werk 180° · 2 Reihen · Automatisch, kept (per device)
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)


def pnr_choice(width=None, rows=None):
    """the width / rows of a wide panorama: given -> checked, else the saved choice (CFG), else ab Werk 180° · 2"""
    try:
        w = int(float(CFG.get("pano_width", 180) if width in (None, "") else width))
    except (TypeError, ValueError):
        w = 180
    try:
        r = int(float(CFG.get("pano_rows", 2) if rows in (None, "") else rows))
    except (TypeError, ValueError):
        r = 2
    return (w if w in PNR_WIDTHS else 180), (r if r in PNR_ROWS else 2)


def pnr_join_choice(join=None):
    """«Zusammensetzen»: given -> checked, else the saved choice, else «auto»"""
    j = str(CFG.get("pano_join", "auto") if join in (None, "") else join)
    return j if j in PNR_JOINS else "auto"


def pnr_join_method(kind, quality, n, join=None):
    """how this panorama is joined: «stitch» (cv2.Stitcher first, the own projection if it fails) or «angles» (own projection with
    the servo correction pnr_refine). 360°: always «angles». Automatisch = as before: the stitcher only with «Hoch», up to 9 pictures"""
    if kind == "sphere" or n < 2:
        return "angles"
    j = pnr_join_choice(join)
    if j == "auto":
        return "stitch" if quality == "high" and n <= PNR_STITCH_MAX else "angles"
    return j


def pnr_choice_save(width, rows, join=None):
    """remember the choice (CFG, saved with the settings) - only when it changed"""
    w, r = pnr_choice(width, rows)
    j = pnr_join_choice(join)
    if (CFG.get("pano_width"), CFG.get("pano_rows"), CFG.get("pano_join")) != (w, r, j):
        CFG["pano_width"], CFG["pano_rows"], CFG["pano_join"] = w, r, j
        try:
            save_settings()
        except Exception as _qe:
            log_quiet("settings.pano_choice", _qe)
    return w, r


def pnr_plan(kind="wide", quality="fast", tilt_now=None, geo=None, width=None, rows=None, pan_now=None, join=None):
    """the directions: {"pos": [(pan %, tilt %, az °, el °), …], "n", "eta", "cover_a", "cover_e", "rows", "geo", "mode", "ratio", …}.
    Wide (20.12.2026): «width» 90 / 180 / 270 / 360 (rundum) degrees and «rows» 1 / 2 / 3, the middle = where the head looks now
    (pan_now / tilt_now in %), never past the pan / tilt limit (then «want_a» > «cover_a» or fewer rows: the hint)"""
    geo = geo or pnr_geo()
    q = PNR_Q.get(quality) or PNR_Q["fast"]
    ov = q["ov"]
    while True:                                           # too many pictures (360° servo, «Hoch»): a little less overlap, never under 15 %
        p = _pnr_plan_ov(kind, quality, tilt_now, geo, ov, width, rows, pan_now)
        if p["n"] <= PNR_MAX_SHOTS or ov <= 0.15:
            break
        ov = round(ov - 0.03, 3)
    p["ov"] = ov
    p["pos"] = p["pos"][:PNR_MAX_SHOTS]; p["n"] = len(p["pos"])
    # 20.12.2026 20:18: the joining («Zusammensetzen») and its time; «slow»: the stitcher with many pictures (the hint before the start)
    p["join"] = pnr_join_method(kind, quality, p["n"], join)
    p["join_est"] = pnr_join_est(kind, quality, p["n"], p["join"])
    p["eta"] = round(p["shots_s"] + p["join_est"])
    p["slow"] = bool(p["join"] == "stitch" and p["n"] > PNR_STITCH_MAX)
    if kind != "sphere":
        p["eta_j"] = {j: round(p["shots_s"] + pnr_join_est(kind, quality, p["n"], pnr_join_method(kind, quality, p["n"], j))) for j in PNR_JOINS}
    return p


def _pnr_span(lo, hi, step):
    """evenly from lo to hi, at most «step» apart"""
    if hi - lo <= 0.5:
        return [(lo + hi) / 2.0]
    n = int(math.ceil((hi - lo) / step - 1e-6)) + 1
    return [lo + (hi - lo) * i / (n - 1) for i in range(n)]


def _pnr_wide_rows(geo, se, t, rows):
    """the elevations of the rows of a wide panorama (top row first): one row as before (at the height the head looks, at most
    ±25°); 2 / 3 rows around that height - near the tilt limit the band moves in (the row centres never past the limit, the rows
    stay); only when the whole tilt range is smaller than the band, fewer rows (the hint)"""
    ht, et = geo["ht"], geo["tilt"]
    e_c = (t - 50.0) / 50.0 * ht
    if rows <= 1:
        lim = min(et, PNR_WIDE_TILT)
        return [max(-lim, min(lim, e_c))]
    n = min(rows, int(math.floor(2.0 * et / se + 1e-6)) + 1)
    if n <= 1:
        return [max(-et, min(et, e_c))]
    span = (n - 1) * se
    lo = max(-et, min(et - span, e_c - span / 2.0))
    return [lo + span - j * se for j in range(n)]


def _pnr_plan_ov(kind, quality, tilt_now, geo, ov, width=None, rows=None, pan_now=None):
    q = PNR_Q.get(quality) or PNR_Q["fast"]
    hf, vf, hp, ht = geo["hf"], geo["vf"], geo["hp"], geo["ht"]
    sa, se = hf * (1.0 - ov), vf * (1.0 - ov)
    full, want_a, want_r, c = geo["wrap"], 360.0, 0, 0.0
    if kind == "sphere":
        et = geo["tilt"]
        nr = max(1, int(math.ceil(2.0 * et / se - 1e-6)) + 1) if et > 0.5 else 1
        els = [0.0] if nr == 1 else [-et + 2.0 * et * j / (nr - 1) for j in range(nr)]
        span = None
    else:
        wd, want_r = pnr_choice(width, rows)
        want_a = float(wd)
        t = float(CFG.get("tilt", 50.0) if tilt_now is None else tilt_now)
        pn = float(CFG.get("pan", 50.0) if pan_now is None else pan_now)
        c = (pn - 50.0) / 50.0 * hp                       # the middle: where the head looks now
        els = _pnr_wide_rows(geo, se, t, want_r)
        full = geo["wrap"] and wd >= 360
        if full:
            span = None
        else:
            half = max(0.0, (want_a - hf) / 2.0)          # the outer pictures reach exactly to the chosen width
            lo, hi = c - half, c + half
            if not geo["wrap"]:
                lo, hi = max(-geo["pan"], lo), min(geo["pan"], hi)   # never past the pan limit (then narrower: the hint)
                if hi < lo:
                    lo = hi = max(-geo["pan"], min(geo["pan"], c))
            span = (lo, hi)
    pos = []
    for j, el in enumerate(els):
        near = max(0.0, abs(el) - vf / 2.0)               # the edge of the row nearest the horizon: there it is narrowest
        st = sa / max(0.25, math.cos(math.radians(near)))
        if span is None:
            cols = _pnr_cols(geo, st)
            if kind != "sphere" and full:                 # rundum with a 360° servo: from the direction it looks now
                cols = sorted(c + a for a in cols)
        else:
            cols = _pnr_span(span[0], span[1], st)
        if geo["wrap"]:
            cols = sorted(cols, key=lambda a: (a + 180.0) % 360.0)   # the servo order (no turn across its seam in a row)
        if j % 2:
            cols = list(reversed(cols))                   # a snake: short ways
        for az in cols:
            sv = (az + 180.0) % 360.0 - 180.0 if geo["wrap"] else az   # the servo: -180 … 180
            pos.append((round(50.0 + sv / hp * 50.0, 3), round(50.0 + el / ht * 50.0, 3), round(az, 3), round(el, 3)))
    per = 0.5 + max(0.3, float(CFG.get("refscan_settle", 1.5))) * q["settle_k"] + (0.6 if quality == "high" else 0.15) \
        + (1.5 if CFG.get("sim_on") else 0.0)
    if kind == "sphere" or full:
        cover_a = 360.0 if (full or geo["wrap"]) else min(360.0, 2.0 * geo["pan"] + hf)
    else:
        cover_a = min(360.0, span[1] - span[0] + hf)
    e_lo, e_hi = min(els) - vf / 2.0, max(els) + vf / 2.0
    cover_e = min(180.0, e_hi - e_lo)
    if kind == "sphere":
        mode, ratio = "equi", 2.0
    else:
        mode = "cyl" if max(abs(e_lo), abs(e_hi)) <= PNR_EQUI_EL else "equi"
        ratio = pnr_ratio_est(pos, hf, vf, mode, full, c)    # after cutting the black (wavy) edges, like the real result
    per = float(PNR_SHOT_SEEN.get((quality, bool(CFG.get("sim_on")))) or per)   # 5.12.0: the last real time per picture (RAM) beats the formula
    out = {"pos": pos, "n": len(pos), "shots_s": len(pos) * per, "cover_a": round(cover_a, 1),
           "cover_e": round(cover_e, 1), "rows": len(els), "geo": geo, "kind": kind, "quality": quality, "mode": mode,
           "ratio": round(ratio, 2), "full": bool(full and kind != "sphere"), "c_az": round(c, 2)}
    if kind != "sphere":
        out.update(width=int(want_a), want_a=want_a, want_rows=want_r,
                   lim_a=bool(cover_a < min(360.0, want_a) - 1.0), lim_r=bool(len(els) < want_r))
    return out


def pnr_ratio_txt(r):
    """«≈ 3 : 1» (wider) or «≈ 1 : 1.2» (taller)"""
    r = float(r or 1.0)
    f = (lambda x: ("%.1f" % x).rstrip("0").rstrip(".") if x < 10 else "%d" % round(x))
    return "≈ " + (f(r) + " : 1" if r >= 1.0 else "1 : " + f(1.0 / max(0.01, r)))


# ---- is an alarm going on? (then the panorama stops at once) ------------------------------------------------------------
def pnr_alarm_mark():
    """what counts as «before the start»"""
    try:
        led = (bool(LED.get("alarm")), float(LED.get("alarm_t") or 0.0))
    except NameError:
        led = (False, 0.0)
    return {"t": time.time(), "led": led}


def pnr_alarm(mark):
    """'' = no new alarm since mark; else the kind (English)"""
    if PNR_TEST.get("alarm"):
        return "test alarm"
    try:
        if (LED.get("alarm") and not mark["led"][0]) or float(LED.get("alarm_t") or 0.0) > mark["led"][1]:
            return str(LED.get("alarm_kind") or "alarm")
    except (NameError, TypeError, ValueError):
        pass
    try:
        if float(PROTECT.get("esc_t") or 0.0) > mark["t"]:
            return "protection"
    except (NameError, TypeError, ValueError):
        pass
    try:
        for it in list(ALERTS["items"]):
            if float(it.get("ts") or 0) > mark["t"] and it.get("kind") in ("person", "prealarm", "warm", "noise", "refscan"):
                return str(it.get("kind"))
    except (NameError, TypeError, ValueError):
        pass
    try:
        if KOPF.get("turn_req") or KOPF.get("tamper"):
            return "alarm turn" if KOPF.get("turn_req") else "sabotage"
    except NameError:
        pass
    return ""


def pnr_busy_reason():
    """'' = a panorama may start now; else why not (English)"""
    if PNR["busy"]:
        return "a panorama is already running"
    if os.environ.get("MW_PANO_TEST"):
        return ""
    if WATCH_REF.get("w") is None:
        return "no camera"
    try:
        if not live_has_head():
            return "no pan / tilt head"
    except NameError:
        pass
    why = lupe_head_block()
    if why:
        return why
    if REFSCAN.get("busy") or PLACE.get("busy"):
        return "the head is busy"
    if globals().get("KAS", {}).get("on"):
        return "the camera assistant is running"         # 5.14.0: «🎥 Kamera-Assistent» holds the head (639zzzzzzzzzzzzzi)
    return ""


# ---- taking the pictures --------------------------------------------------------------------------------------------------
def _pnr_sleep(s, stop):
    end = time.time() + s
    while time.time() < end:
        if stop():
            return False
        time.sleep(0.05)
    return True


def _pnr_hires(w):
    """a full-sensor still of the Pi camera through the magnifier (639zzzl, in the thread of the camera) - None = not now"""
    src = getattr(w, "cap", None)
    if not callable(getattr(src, "lupe_hires", None)) or CFG.get("sim_on") or CFG.get("armed"):
        return None                                      # 3.89: no stills one after the other while the protection is on
    hi = LUPE_HI
    t_ask = time.time()
    hi["used"] = t_ask
    hi["ev"].clear()
    hi["want"] = t_ask + LUPE_WAIT_S
    hi["ev"].wait(LUPE_WAIT_S + 1.0)
    if hi["frame"] is not None and hi["t"] >= t_ask and not hi["err"]:
        return hi["frame"].copy()
    return None


def _pnr_ae(w, lock):
    """Pi camera: hold the exposure / white balance after the first picture (the same brightness in every direction)"""
    src = getattr(w, "cap", None)
    cam = getattr(src, "cam", None)
    if cam is None or not callable(getattr(cam, "set_controls", None)) or CFG.get("sim_on"):
        return False
    try:
        cam.set_controls({"AeEnable": not lock, "AwbEnable": not lock})
        return True
    except Exception:
        return False


def _pnr_test_world():
    """tests (MW_PANO_TEST): a structured 360° world (equirectangular) the «camera» looks into"""
    w = PNR.get("_world")
    if w is None:
        rng = np.random.default_rng(7)
        H, W = 900, 1800
        base = cv2.resize(rng.integers(40, 215, (18, 36, 3)).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
        for _i in range(260):
            c = tuple(int(x) for x in rng.integers(0, 255, 3))
            x, y, r = int(rng.integers(0, W)), int(rng.integers(0, H)), int(rng.integers(6, 40))
            cv2.circle(base, (x, y), r, c, -1) if _i % 3 else cv2.rectangle(base, (x, y), (x + r * 2, y + r), c, -1)
        for x in range(0, W, 150):
            cv2.putText(base, str(x // 5 - 180), (x + 10, H // 2), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3, cv2.LINE_AA)
        PNR["_world"] = w = base
    return w


def pnr_render_view(world, az, el, hf, vf, size=(960, 540)):
    """the picture a pinhole camera at az / el (degrees) sees in an equirectangular world (tests, demo)"""
    W, H = size
    u = (np.arange(W, dtype=np.float32) + 0.5) / W * 2.0 - 1.0
    v = 1.0 - (np.arange(H, dtype=np.float32) + 0.5) / H * 2.0
    xu, yv = np.meshgrid(u * math.tan(math.radians(hf / 2.0)), v * math.tan(math.radians(vf / 2.0)))
    p, a = math.radians(el), math.radians(az)
    x, y, z = xu, yv, np.ones_like(xu)
    y2 = y * math.cos(p) + z * math.sin(p); z2 = -y * math.sin(p) + z * math.cos(p)     # pitch up
    x3 = x * math.cos(a) + z2 * math.sin(a); z3 = -x * math.sin(a) + z2 * math.cos(a)  # yaw right
    lon = np.degrees(np.arctan2(x3, z3)); lat = np.degrees(np.arctan2(y2, np.sqrt(x3 * x3 + z3 * z3)))
    wh, ww = world.shape[:2]
    mx = ((lon + 180.0) / 360.0 * ww).astype(np.float32) % ww
    my = ((90.0 - lat) / 180.0 * wh).astype(np.float32)
    return cv2.remap(world, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def _pnr_shot(w, quality, az, el, geo, stop):
    """one picture after the head stands: (BGR, "sensor" | "frame") or (None, why)"""
    if os.environ.get("MW_PANO_TEST"):
        if not _pnr_sleep(0.05, stop):
            return None, "stopped"
        sz = (1440, 810) if quality == "high" else (960, 540)
        return pnr_render_view(_pnr_test_world(), az, el, geo["hf"], geo["vf"], sz), "test"
    q = PNR_Q[quality]
    settle = max(0.3, float(CFG.get("refscan_settle", 1.5))) * q["settle_k"] + (1.5 if CFG.get("sim_on") else 0.0)
    if not _pnr_sleep(settle, stop):
        return None, "stopped"
    img = _refscan_grab(w, 0.0, q["count"])
    if img is None:
        return None, "no picture from the camera"
    if quality == "high":
        hi = _pnr_hires(w)
        if hi is not None:
            return hi, "sensor"
    return img, "frame"


# ---- joining: own projection from the known angles ----------------------------------------------------------------------
def _pnr_cam_uv(az, el, c_az, c_el, hf, vf, iw, ih):
    """directions (degrees, arrays) -> picture coordinates of a camera at c_az / c_el and whether they are in the picture"""
    a = np.radians(az - c_az)
    e = np.radians(el)
    ce = np.cos(e)
    x, y, z = ce * np.sin(a), np.sin(e), ce * np.cos(a)
    p = math.radians(c_el)
    y2 = y * math.cos(p) - z * math.sin(p)
    z2 = y * math.sin(p) + z * math.cos(p)
    zz = np.where(z2 > 0.05, z2, 1.0)
    u = (x / zz / math.tan(math.radians(hf / 2.0)) + 1.0) * 0.5
    v = (1.0 - y2 / zz / math.tan(math.radians(vf / 2.0))) * 0.5
    ok = (z2 > 0.05) & (u >= 0.0) & (u <= 1.0) & (v >= 0.0) & (v <= 1.0)
    return u * iw - 0.5, v * ih - 0.5, ok, u, v


def _pnr_out_dirs(mode, ys, xs, g):
    """output pixels -> directions (degrees). g: {"W", "H", "a0", "a1", "e0", "e1"} (cyl: e as tan)"""
    az = g["a0"] + (xs.astype(np.float32) + 0.5) / g["W"] * (g["a1"] - g["a0"])
    if mode == "cyl":
        t = g["e0"] - (ys.astype(np.float32) + 0.5) / g["H"] * (g["e0"] - g["e1"])
        el = np.degrees(np.arctan(t))
    else:
        el = g["e0"] - (ys.astype(np.float32) + 0.5) / g["H"] * (g["e0"] - g["e1"])
    return az, el


def _pnr_footprint(s, mode, g, n=24):
    """the columns / rows of the output a shot can reach (with a margin): (x0, x1, y0, y1); x may pass W (360°: wraps)"""
    hf, vf = s["hf"], s["vf"]
    th, tv = math.tan(math.radians(hf / 2.0)), math.tan(math.radians(vf / 2.0))
    t = np.linspace(-1.0, 1.0, n)
    border = np.concatenate([np.stack([t, np.full(n, -1.0)], 1), np.stack([t, np.full(n, 1.0)], 1),
                             np.stack([np.full(n, -1.0), t], 1), np.stack([np.full(n, 1.0), t], 1), [[0.0, 0.0]]])
    x, y, z = border[:, 0] * th, border[:, 1] * tv, np.ones(len(border))
    p, a = math.radians(s["el"]), math.radians(s["az"])
    y2 = y * math.cos(p) + z * math.sin(p); z2 = -y * math.sin(p) + z * math.cos(p)
    x3 = x * math.cos(a) + z2 * math.sin(a); z3 = -x * math.sin(a) + z2 * math.cos(a)
    lon = np.degrees(np.arctan2(x3, z3)); lat = np.degrees(np.arctan2(y2, np.sqrt(x3 * x3 + z3 * z3)))
    rel = (lon - s["az"] + 180.0) % 360.0 - 180.0 + s["az"]           # unwrapped around the middle of the shot
    W, H = g["W"], g["H"]
    kx = W / (g["a1"] - g["a0"])
    if mode == "cyl":
        tt = np.tan(np.radians(np.clip(lat, -80, 80)))
        ky = H / (g["e0"] - g["e1"])
        ys = (g["e0"] - tt) * ky
        pole = False
    else:
        ky = H / (g["e0"] - g["e1"])
        ys = (g["e0"] - lat) * ky
        pole = s["el"] + vf / 2.0 >= 89.0 or s["el"] - vf / 2.0 <= -89.0
    x0, x1 = int(math.floor((rel.min() - g["a0"]) * kx)) - 2, int(math.ceil((rel.max() - g["a0"]) * kx)) + 2
    y0, y1 = max(0, int(math.floor(ys.min())) - 2), min(H, int(math.ceil(ys.max())) + 2)
    if pole or x1 - x0 >= W:
        x0, x1 = 0, W
        if s["el"] > 0:
            y0 = 0
        else:
            y1 = H
    return x0, x1, y0, y1


def _pnr_weight(u, v):
    w = np.clip((1.0 - np.abs(2.0 * u - 1.0)), 0, 1) * np.clip((1.0 - np.abs(2.0 * v - 1.0)), 0, 1)
    return (w * w * w).astype(np.float32)


def _pnr_layout(shots, mode, quality, kind):
    """the size and the degrees of the output"""
    q = PNR_Q[quality]
    ppd = max(s["img"].shape[1] / s["hf"] for s in shots)
    if kind == "sphere":
        W = int(min(q["sphw"], max(1024, round(360.0 * ppd / 16.0) * 16)))
        W -= W % 2
        return {"W": W, "H": W // 2, "a0": -180.0, "a1": 180.0, "e0": 90.0, "e1": -90.0}
    hf = max(s["hf"] for s in shots); vf = max(s["vf"] for s in shots)
    g = pnr_wide_geom([s["az"] for s in shots], [s["el"] for s in shots], hf, vf, mode, bool(shots[0].get("wrap")),
                      float(shots[0].get("c_az", 0.0) or 0.0))
    ppd = min(ppd, q["maxw"] / max(1.0, g["a1"] - g["a0"], g["hd"]))   # the longer side at most 8000 / 3200 px
    g["W"] = max(64, int(round((g["a1"] - g["a0"]) * ppd)))
    g["H"] = max(32, int(round(g["hd"] * ppd)))
    return g


def pnr_wide_geom(azs, els, hf, vf, mode, full=False, c=0.0):
    """the degrees of a wide panorama (20.12.2026: 1 – 3 rows): a0 / a1, e0 / e1 (cyl: as tan), hd = the height in degrees"""
    a0 = c - 180.0 if full else min(azs) - hf / 2.0       # rundum (a 360° servo): the whole circle, centred where the head looked
    a1 = c + 180.0 if full else max(azs) + hf / 2.0
    lo, hi = min(els) - vf / 2.0, max(els) + vf / 2.0
    if mode == "cyl":
        e0, e1 = math.tan(math.radians(min(80.0, hi))), math.tan(math.radians(max(-80.0, lo)))
        hd = (e0 - e1) * math.degrees(1.0)
    else:
        e0, e1 = min(89.9, hi), max(-89.9, lo)
        hd = e0 - e1
    return {"a0": a0, "a1": a1, "e0": e0, "e1": e1, "hd": hd, "full": bool(full)}


_PNR_RATIO_CACHE = {}


def pnr_ratio_est(pos, hf, vf, mode, full=False, c=0.0):
    """the aspect ratio of the finished wide panorama (after cutting the black edges): the coverage of the planned pictures on a
    small canvas, cut like the real one (pnr_crop_box) - what «≈ 3 : 1» shows before the start"""
    key = (tuple((round(p[2], 2), round(p[3], 2)) for p in pos), round(hf, 2), round(vf, 2), mode, bool(full), round(c, 2))
    if key in _PNR_RATIO_CACHE:
        return _PNR_RATIO_CACHE[key]
    g = pnr_wide_geom([p[2] for p in pos], [p[3] for p in pos], hf, vf, mode, full, c)
    W = 320
    H = max(8, min(640, int(round(W * g["hd"] / max(1.0, g["a1"] - g["a0"])))))
    g.update(W=W, H=H)
    ys, xs = np.mgrid[0:H, 0:W]
    az, el = _pnr_out_dirs(mode, ys, xs, g)
    m = np.zeros((H, W), bool)
    for p in pos:
        m |= _pnr_cam_uv(az, el, p[2], p[3], hf, vf, 100, 100)[2]
    y0, y1, x0, x1 = pnr_crop_box(m)
    r = ((x1 - x0) / float(W) * (g["a1"] - g["a0"])) / max(0.5, (y1 - y0) / float(H) * g["hd"])
    if len(_PNR_RATIO_CACHE) > 256:
        _PNR_RATIO_CACHE.clear()
    _PNR_RATIO_CACHE[key] = r
    return r


def pnr_gains(shots, mode, g):
    """brightness balance per picture (like OpenCV's gain compensator) on a small projection"""
    n = len(shots)
    if n < 2:
        return [1.0] * n
    sw = 480
    gs = dict(g, W=sw, H=max(16, int(round(sw * g["H"] / float(g["W"])))))
    ys, xs = np.mgrid[0:gs["H"], 0:gs["W"]]
    az, el = _pnr_out_dirs(mode, ys, xs, gs)
    lum, msk = [], []
    for s in shots:
        im = cv2.cvtColor(s["img"], cv2.COLOR_BGR2GRAY)
        ih, iw = im.shape[:2]
        sm = cv2.resize(im, (160, max(8, int(160 * ih / iw))), interpolation=cv2.INTER_AREA)
        mx, my, ok, _u, _v = _pnr_cam_uv(az, el, s["az"], s["el"], s["hf"], s["vf"], sm.shape[1], sm.shape[0])
        r = cv2.remap(sm, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        lum.append(r); msk.append(ok & (r > 3))                          # black privacy zones do not count
    A = np.zeros((n, n)); b = np.zeros(n)
    sn, sg = 10.0, 0.1
    for i in range(n):
        for j in range(i + 1, n):
            m = msk[i] & msk[j]
            N = float(m.sum())
            if N < 20:
                continue
            Ii, Ij = float(lum[i][m].mean()), float(lum[j][m].mean())
            A[i, i] += N * Ii * Ii / sn ** 2; A[j, j] += N * Ij * Ij / sn ** 2
            A[i, j] -= N * Ii * Ij / sn ** 2; A[j, i] -= N * Ii * Ij / sn ** 2
    for i in range(n):
        N = float(msk[i].sum()) or 1.0
        A[i, i] += N / sg ** 2; b[i] += N / sg ** 2
    try:
        gn = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        return [1.0] * n
    return [float(min(2.5, max(0.4, x))) for x in gn]


def pnr_refine(shots, mode, g, max_deg=3.0):
    """the servo does not stand to the degree (MG90S: ~1–2°): small corrections of az / el per picture from their overlaps
    (phase correlation of neighbours on a middle-sized projection, least squares, the mean stays). Changes shots in place;
    returns the corrections [(daz, del), …]."""
    n = len(shots)
    if n < 2:
        return [(0.0, 0.0)] * n
    W = int(min(1440, g["W"])); H = max(16, int(round(W * g["H"] / float(g["W"]))))
    gs = dict(g, W=W, H=H)
    ys, xs = np.mgrid[0:H, 0:W]
    az, el = _pnr_out_dirs(mode, ys, xs, gs)
    kx = W / (g["a1"] - g["a0"])
    ky = H / (g["e0"] - g["e1"]) if mode == "equi" else H / math.degrees(g["e0"] - g["e1"])   # cyl: near the horizon tan ≈ rad
    pr = []
    for s in shots:
        im = cv2.cvtColor(s["img"], cv2.COLOR_BGR2GRAY)
        ih, iw = im.shape[:2]
        sw = int(min(iw, max(64, s["hf"] * kx * 1.2)))
        sm = cv2.resize(im, (sw, max(8, int(sw * ih / iw))), interpolation=cv2.INTER_AREA)
        mx, my, ok, _u, _v = _pnr_cam_uv(az, el, s["az"], s["el"], s["hf"], s["vf"], sm.shape[1], sm.shape[0])
        r = cv2.remap(sm, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        pr.append((r, ok))
    rows, rhs, wts = [], [], []
    for i in range(n):
        for j in range(i + 1, n):
            m = pr[i][1] & pr[j][1]
            if m.sum() < 400:
                continue
            yy, xx = np.where(m)
            y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
            if y1 - y0 < 16 or x1 - x0 < 16:
                continue
            a, b = pr[i][0][y0:y1, x0:x1], pr[j][0][y0:y1, x0:x1]
            mm = m[y0:y1, x0:x1].astype(np.float32)
            win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F) * mm
            a = (a - a[mm > 0].mean()) * win; b = (b - b[mm > 0].mean()) * win
            try:
                (dx, dy), resp = cv2.phaseCorrelate(a, b)
            except cv2.error:
                continue
            if resp < 0.08 or abs(dx) > max_deg * 1.5 * kx or (ky and abs(dy) > max_deg * 1.5 * ky):
                continue
            w_ = float(resp) * math.cos(math.radians(min(80.0, abs((shots[i]["el"] + shots[j]["el"]) / 2.0))))
            r_ = np.zeros(n); r_[j] = 1.0; r_[i] = -1.0
            rows.append(r_); rhs.append((dx, dy if ky else 0.0)); wts.append(w_)
    if not rows:
        return [(0.0, 0.0)] * n
    A = np.array(rows) * np.array(wts)[:, None]
    A = np.vstack([A, np.ones(n) * 0.5])                       # the mean of all corrections stays 0
    out = []
    for k in (0, 1):
        bb = np.array([r[k] for r in rhs]) * np.array(wts)
        bb = np.concatenate([bb, [0.0]])
        sol = np.linalg.lstsq(A, bb, rcond=None)[0]
        out.append(sol)
    corr = []
    for s, dxp, dyp in zip(shots, out[0], out[1]):
        da = max(-max_deg, min(max_deg, -float(dxp) / kx))
        de = max(-max_deg, min(max_deg, float(dyp) / ky)) if ky else 0.0
        s["az"] += da; s["el"] += de
        corr.append((round(da, 2), round(de, 2)))
    return corr


def pnr_project(shots, mode="equi", quality="fast", kind="sphere", strip=128, stop=None, refine=True):
    """the pictures onto one canvas from their known directions: mode «cyl» (a wide band) or «equi» (360°, 2:1; a wide
    panorama with rows higher / lower than ±50°: an equirectangular cut). Every picture
    goes in with its brightness gain and a soft weight (middle strong, edges weak); computed in strips (little memory).
    -> (BGR, coverage mask uint8, layout)"""
    g = _pnr_layout(shots, mode, quality, kind)
    if refine:
        c1 = pnr_refine(shots, mode, g)
        c2 = pnr_refine(shots, mode, g, 1.5)              # a second, finer pass on the corrected directions
        g["refine"] = [(round(a[0] + b[0], 2), round(a[1] + b[1], 2)) for a, b in zip(c1, c2)]
    gains = pnr_gains(shots, mode, g)
    W, H = g["W"], g["H"]
    out = np.zeros((H, W, 3), np.uint8)
    cov = np.zeros((H, W), np.uint8)
    feet = [_pnr_footprint(s, mode, g) for s in shots]
    for y0 in range(0, H, strip):
        if stop is not None and stop():
            return None, None, g
        y1 = min(H, y0 + strip)
        acc = np.zeros((y1 - y0, W, 3), np.float32)
        wsum = np.zeros((y1 - y0, W), np.float32)
        for s, (fx0, fx1, fy0, fy1), gn in zip(shots, feet, gains):
            a, b = max(y0, fy0), min(y1, fy1)
            if b <= a:
                continue
            cols = np.arange(fx0, fx1) % W if (fx0 < 0 or fx1 > W) and (kind == "sphere" or g.get("full")) else np.arange(max(0, fx0), min(W, fx1))
            if not len(cols):
                continue
            ys, xs = np.meshgrid(np.arange(a, b), cols, indexing="ij")
            az, el = _pnr_out_dirs(mode, ys, xs, g)
            im = s["img"]
            ih, iw = im.shape[:2]
            mx, my, ok, u, v = _pnr_cam_uv(az, el, s["az"], s["el"], s["hf"], s["vf"], iw, ih)
            if not ok.any():
                continue
            wt = _pnr_weight(u, v) * ok
            px = cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            if gn != 1.0:
                px *= gn
            r0 = a - y0
            acc[r0:r0 + (b - a), cols] += px * wt[..., None]
            wsum[r0:r0 + (b - a), cols] += wt
        good = wsum > 1e-6
        res = np.zeros_like(acc)
        res[good] = acc[good] / wsum[good][:, None]
        out[y0:y1] = np.clip(res, 0, 255).astype(np.uint8)
        cov[y0:y1] = good.astype(np.uint8) * 255
        del acc, wsum, res
    return out, cov, g


def _pnr_smear(img, cov, bottom=True):
    """360°: the rows the head cannot see (straight down / up) - the last picture row stretched there and softly blurred
    (Besitzer 19.12.2026 22:22, variant 4). Columns without any picture in that half stay as they are."""
    H, W = img.shape[:2]
    half = slice(H // 2, H) if bottom else slice(0, H // 2)
    c = cov[half] > 0
    if bottom:
        has = c.any(0)
        last = H // 2 + (c.shape[0] - 1 - np.argmax(c[::-1], 0))
    else:
        has = c.any(0)
        last = np.argmax(c, 0)
    if not has.any():
        return img
    lo = int(last[has].min()) if bottom else 0
    hi = H if bottom else int(last[has].max()) + 1
    if (hi - lo) < 2:
        return img
    ys = np.arange(lo, hi)[:, None]
    lastc = np.where(has, last, -1)[None, :]
    need = (ys > lastc) if bottom else (ys < lastc)
    need &= has[None, :]
    if not need.any():
        return img
    src_rows = np.broadcast_to(np.clip(lastc, 0, H - 1), need.shape)
    cols = np.broadcast_to(np.arange(W)[None, :], need.shape)
    band = img[lo:hi].copy()
    fill = img[src_rows, cols]
    band[need] = fill[need]
    k = max(3, (W // 64) | 1)
    padw = k
    big = cv2.copyMakeBorder(band, 0, 0, padw, padw, cv2.BORDER_WRAP)
    small = cv2.resize(big, (max(8, big.shape[1] // 16), max(2, big.shape[0] // 8)), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(small, (5, 5), 0), (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)[:, padw:-padw]
    dist = (ys - lastc) if bottom else (lastc - ys)
    ramp = max(4.0, H * 0.03)
    al = np.clip(dist / ramp, 0.0, 1.0)[..., None] * need[..., None]
    band = (band.astype(np.float32) * (1.0 - al) + blur.astype(np.float32) * al).astype(np.uint8)
    img[lo:hi] = band
    cov[lo:hi][need] = 128
    return img


def pnr_badge_place():
    """the place for the badge - only when switched on (ab Werk aus: Privatsphäre beim Teilen)"""
    if not CFG.get("pano_badge_place"):
        return ""
    try:
        g = gps_now()
        if not g:
            return ""
        return str(place_name("%.3f,%.3f" % (g[0], g[1]), g[0], g[1]))[:28]
    except Exception:
        return ""


def _pnr_badge_img(date_txt, place="", R=320):
    """the round badge (BGR + alpha): MoveEye logo, «MoveEye», the date (+ the place)"""
    try:
        from PIL import Image, ImageDraw
        im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((6, 6, 2 * R - 6, 2 * R - 6), fill=(16, 20, 26, 235), outline=(90, 100, 110, 255), width=6)
        try:
            ic = cv2.imdecode(np.frombuffer(app_icon_png(128), np.uint8), cv2.IMREAD_COLOR)
            ic = Image.fromarray(cv2.cvtColor(ic, cv2.COLOR_BGR2RGB)).resize((int(R * 0.62), int(R * 0.62)))
            mk = Image.new("L", ic.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, ic.size[0] - 1, ic.size[1] - 1), radius=ic.size[0] // 4, fill=255)
            im.paste(ic, (R - ic.size[0] // 2, int(R * 0.32)), mk)
        except Exception:
            pass
        y = int(R * 1.0)
        for txt, sz, col in (("MoveEye", int(R * 0.22), (255, 255, 255, 255)), (date_txt, int(R * 0.15), (255, 190, 140, 255)),
                             (place, int(R * 0.12), (200, 210, 220, 255))):
            if not txt:
                continue
            f = _font(sz, bold=txt == "MoveEye")
            tw = d.textlength(txt, font=f)
            d.text((R - tw / 2, y), txt, font=f, fill=col)
            y += int(sz * 1.25)
        a = np.array(im)
        return cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR), a[..., 3].astype(np.float32) / 255.0
    except Exception:
        bg = np.zeros((2 * R, 2 * R, 3), np.uint8); al = np.zeros((2 * R, 2 * R), np.float32)
        cv2.circle(bg, (R, R), R - 6, (26, 20, 16), -1); cv2.circle(al, (R, R), R - 6, 0.92, -1)
        for i, (txt, sc) in enumerate((("MoveEye", 1.6), (date_txt, 1.1), (place, 0.8))):
            if txt:
                (tw, th), _b = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, sc, 3)
                cv2.putText(bg, txt, (R - tw // 2, int(R * 0.85) + i * int(R * 0.3)), cv2.FONT_HERSHEY_SIMPLEX, sc, (230, 230, 230), 3, cv2.LINE_AA)
        return bg, al


def pnr_nadir(img, cov, deg=PNR_NADIR_DEG, date_txt=None, place=None):
    """360° (Besitzer 19.12.2026 22:22, variant 4): the bottom row stretched down and softly blurred (the top the same), on it a
    small round badge with the MoveEye logo + date (+ the place, switch pano_badge_place, ab Werk aus)"""
    H, W = img.shape[:2]
    img = _pnr_smear(img, cov, True)
    img = _pnr_smear(img, cov, False)
    rows = int(math.ceil(deg / 180.0 * H))
    if rows < 2:
        return img
    if date_txt is None:
        date_txt = datetime.now().strftime("%d.%m.%Y")
    if place is None:
        place = pnr_badge_place()
    bg, al = _pnr_badge_img(date_txt, place)
    R = bg.shape[0] // 2
    ys, xs = np.mgrid[H - rows:H, 0:W]
    lat = 90.0 - (ys + 0.5) / H * 180.0
    lon = (xs + 0.5) / W * 360.0 - 180.0
    r = (90.0 + lat) / deg
    mx = (R + r * (R - 1) * np.sin(np.radians(lon))).astype(np.float32)
    my = (R - r * (R - 1) * np.cos(np.radians(lon))).astype(np.float32)
    part = cv2.remap(bg, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    a = cv2.remap(al, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
    sub = img[H - rows:H].astype(np.float32)
    img[H - rows:H] = (sub * (1.0 - a) + part.astype(np.float32) * a).astype(np.uint8)
    return img


# ---- joining with OpenCV (one row, «Hoch») --------------------------------------------------------------------------------
def _pnr_mem_free_mb():
    try:
        with open("/proc/meminfo") as f:
            for ln in f:
                if ln.startswith("MemAvailable:"):
                    return int(ln.split()[1]) // 1024
    except (OSError, ValueError):
        pass
    return 4096


def pnr_crop_box(m, trim=0.12):
    """the largest picture without black edges in a coverage mask (bool, H x W): the top / bottom edge of a row of pictures is
    wavy and its ends bend (20.12.2026: a cut in the middle of the waves, at most 12 % trimmed per side) -> (y0, y1, x0, x1)"""
    H, W = m.shape
    anyc = m.any(0)
    top = np.where(anyc, m.argmax(0), H)
    bot = np.where(anyc, H - m[::-1].argmax(0), 0)
    st = max(1, W // 300)
    best, box = -1, (0, H, 0, W)
    for l in range(0, int(W * trim) + 1, st):
        for r in range(0, int(W * trim) + 1, st):
            x1 = W - r
            if x1 - l < 8:
                continue
            t, b_ = int(top[l:x1].max()), int(bot[l:x1].min())
            a_ = (x1 - l) * max(0, b_ - t)
            if a_ > best:
                best, box = a_, (t, b_, l, x1)
    return box


def _pnr_crop(img):
    """cut the black edges of a joined panorama (pnr_crop_box on «not black»)"""
    m = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) > 2
    if not m.any():
        return img
    y0, y1, x0, x1 = pnr_crop_box(m)
    return img[y0:y1, x0:x1] if y1 - y0 >= 8 and x1 - x0 >= 8 else img


def pnr_fit(img, maxw):
    """at most maxw pixels on the longer side (Hoch 8000, Schnell 3200)"""
    h, w = img.shape[:2]
    m = max(h, w)
    if m <= maxw:
        return img
    k = maxw / float(m)
    return cv2.resize(img, (max(1, int(round(w * k))), max(1, int(round(h * k)))), interpolation=cv2.INTER_AREA)


def pnr_stitch_cv(imgs, expect_ratio=None):
    """cv2.Stitcher (PANORAMA) - None when it fails or the result does not look like the planned panorama"""
    if len(imgs) < 2 or not hasattr(cv2, "Stitcher"):
        return None
    if _pnr_mem_free_mb() < 700:
        return None                                      # the Pi has too little free memory now: the own projection instead
    try:
        st = cv2.Stitcher.create(cv2.Stitcher_PANORAMA)
        try:
            st.setPanoConfidenceThresh(0.6)
        except Exception:
            pass
        code, pano = st.stitch(imgs)
    except Exception:
        return None
    if code != 0 or pano is None or pano.size == 0:
        return None
    pano = _pnr_crop(pano)
    h, w = pano.shape[:2]
    if expect_ratio and not (0.75 * expect_ratio <= w / float(max(1, h)) <= 1.33 * expect_ratio):
        return None                                      # the stitcher left pictures out or bent the row
    if float((pano.max(2) < 3).mean()) > 0.02:
        return None                                      # 20.12.2026: black corners left (several rows) - not seamless
    return pano


# ---- JPEG with the 360° marks (XMP «GPano») ------------------------------------------------------------------------------
PNR_XMP_NS = b"http://ns.adobe.com/xap/1.0/\x00"


def pnr_gpano_xml(w, h):
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
            '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:GPano="http://ns.google.com/photos/1.0/panorama/" '
            'GPano:UsePanoramaViewer="True" GPano:ProjectionType="equirectangular" GPano:CaptureSoftware="MoveEye" '
            'GPano:StitchingSoftware="MoveEye" '
            f'GPano:FullPanoWidthPixels="{w}" GPano:FullPanoHeightPixels="{h}" '
            f'GPano:CroppedAreaImageWidthPixels="{w}" GPano:CroppedAreaImageHeightPixels="{h}" '
            'GPano:CroppedAreaLeftPixels="0" GPano:CroppedAreaTopPixels="0" GPano:InitialViewHeadingDegrees="180"/>'
            '</rdf:RDF></x:xmpmeta><?xpacket end="w"?>')


def pnr_gpano_jpeg(img, quality=90, sphere=True):
    """the JPEG bytes; 360°: with an XMP segment (APP1) right after SOI / JFIF"""
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(quality)])
    if not ok:
        raise RuntimeError("JPEG")
    data = buf.tobytes()
    if not sphere:
        return data
    payload = PNR_XMP_NS + pnr_gpano_xml(img.shape[1], img.shape[0]).encode("utf-8")
    seg = b"\xff\xe1" + _pnr_struct.pack(">H", len(payload) + 2) + payload
    i = 2
    if data[2:4] == b"\xff\xe0":
        i = 4 + _pnr_struct.unpack(">H", data[4:6])[0]
    return data[:i] + seg + data[i:]


def pnr_gpano_read(data):
    """the GPano fields of a JPEG ({} = none) - for the tests and to check a file"""
    i = 2
    while i + 4 <= len(data) and data[i] == 0xFF:
        mk = data[i + 1]
        if mk in (0xD9, 0xDA):
            break
        n = _pnr_struct.unpack(">H", data[i + 2:i + 4])[0]
        seg = data[i + 4:i + 2 + n]
        if mk == 0xE1 and seg.startswith(PNR_XMP_NS):
            xml = seg[len(PNR_XMP_NS):].decode("utf-8", "replace")
            return dict(re.findall(r'GPano:(\w+)="([^"]*)"', xml))
        i += 2 + n
    return {}


# ---- saving: the digital backpack (folder «📸 Panorama») AND the recordings (Verlauf › Aufnahmen) ---------------------------------
PNR_REC_RE = re.compile(r"^(pano|p360)_(\d{8})_(\d{6})(?:_\d+)?\.jpg$")


def pnr_rucksack_put(data, name, who, pano, kind_hint=""):
    """a file into «Für alle › 📸 Panorama» -> (fid, name) or ("", why). pano «wide» / «sphere» (filter of the backpack)"""
    try:
        if not CFG.get("tausch_on", True):
            return "", "off"
        if tausch_root()[2] == "ro":
            return "", "ro"
        root = _tz_load()
    except Exception:
        root = None
    if root is None:
        return "", "no storage"
    owner = who or {"key": "admin", "name": "Admin", "admin": True}
    sw = {"key": owner["key"], "name": owner["name"], "is_admin": bool(owner.get("admin")), "perms": set(TZ_PERMS)}
    err = tausch_room_error(len(data), sw, "en")
    if err:
        return "", err
    fid = ""
    with TZ["lock"]:
        ok_folder = any(x["name"] == PNR_FOLDER for x in TZ["folders"])
        if not ok_folder and len(TZ["folders"]) < TZ_MAX_FOLDERS:
            TZ["folders"].append({"name": PNR_FOLDER, "by": "moveeye", "by_name": "MoveEye", "t": int(time.time())})
            TZ["folders"].sort(key=lambda x: x["name"].lower())
            _tz_folders_save(root)
            ok_folder = True
        folder = PNR_FOLDER if ok_folder else ""
        nm = _tz_unique(tausch_clean_name(name)[0] or "Panorama.jpg", "all", folder, sw["key"])
        fid = secrets.token_hex(8)
        while fid in TZ["files"]:
            fid = secrets.token_hex(8)
        m = {"id": fid, "name": nm, "area": "all", "folder": folder, "owner": sw["key"], "owner_name": sw["name"], "size": len(data),
             "t": int(time.time()), "thumb": None, "ver": 1, "pano": pano}
        try:
            with open(os.path.join(root, "f", fid + ".bin.tmp"), "wb") as f:
                f.write(data)
            os.replace(os.path.join(root, "f", fid + ".bin.tmp"), os.path.join(root, "f", fid + ".bin"))
            _tz_write_json(os.path.join(root, "f", fid + ".json"), m)
            TZ["files"][fid] = m
        except OSError as e:
            return "", "the storage cannot be written to (%s)" % e.__class__.__name__
    try:
        tausch_thumb_queue(fid)
    except Exception:
        pass
    return fid, nm


def _pnr_save(jpg, name, who, pano):
    """the photo into the digital backpack AND the recordings (owner 22:13: «im Rucksack … auch im normalen Verlauf»)
    -> {"fid", "name", "rec", "rk_err"}"""
    fid, nm = pnr_rucksack_put(jpg, name, who, pano)
    os.makedirs(CFG["record_dir"], exist_ok=True)
    base = ("p360_" if pano == "sphere" else "pano_") + datetime.now().strftime("%Y%m%d_%H%M%S")
    fn, i = base + ".jpg", 2
    while os.path.exists(os.path.join(CFG["record_dir"], fn)):
        fn = f"{base}_{i}.jpg"; i += 1
    with open(os.path.join(CFG["record_dir"], fn), "wb") as f:
        f.write(jpg)
    try:
        with open(os.path.join(CFG["record_dir"], fn[:-4] + ".json"), "w") as f:
            json.dump({"source": "Panorama" if pano == "wide" else "360°", "pano": pano, "rucksack": fid}, f)
    except OSError as _qe:
        log_quiet("rec.pano_meta", _qe)
    return {"fid": fid, "name": nm if fid else fn, "rec": fn, "rk_err": "" if fid else nm}


def pnr_dir(*p):
    return os.path.join(DATA_DIR, "panorama", *p)


# ---- 5.12.0: the mosaic while it runs (Besitzer 20.12.2026: «Mosaik-Raster», Abdeckung %, Restzeit laufend nachgerechnet,
#      beim Wiederöffnen sofort vollständig – die kleinen Bilder nur im RAM bis zum Ende der Aufnahme, nie auf die Karte) ----------
PNR_THUMB_W = 120
PNR_JOIN_EST = {("wide", "fast"): 3.0, ("wide", "high"): 12.0, ("sphere", "fast"): 14.0, ("sphere", "high"): 50.0}   # Pi 5 (≈ 3–4 × this PC)
PNR_SHOT_SEEN = {}                                        # 5.12.0: the last real time per picture per quality / simulator (RAM)
PNR_JOIN_SEEN = {}                                        # the last real joining time per kind / quality (RAM): the next estimate


def pnr_join_est(kind, quality, n=None, method="angles"):
    """the joining time (s, Pi 5). 360°: as before. Wide (20.12.2026): per picture, own projection ~0.5 / 1 s, the stitcher grows
    faster (~0.25 / 0.5 x n^1.5; 18 pictures «Hoch» ≈ 40 s, can be minutes) - the last measured time per picture beats the formula"""
    if kind == "sphere" or n is None:
        return float(PNR_JOIN_SEEN.get((kind, quality)) or PNR_JOIN_EST.get((kind, quality), 8.0))
    n = max(1, int(n))
    seen = PNR_JOIN_SEEN.get((kind, quality, method))
    if seen:
        return round(1.0 + seen * (n ** 1.5 if method == "stitch" else n), 1)
    k = 1.0 if quality == "high" else 0.5
    return round(1.0 + (0.5 * k * n ** 1.5 if method == "stitch" else k * n), 1)


def pnr_grid(pos):
    """the raster of a plan: {"rows": [columns per row, top row first], "cells": [[row, column] per picture]} (columns by azimuth)"""
    els = sorted({round(p[3], 2) for p in pos}, reverse=True)
    rows, cells = [], [None] * len(pos)
    for r, e in enumerate(els):
        idx = sorted((i for i, p in enumerate(pos) if round(p[3], 2) == e), key=lambda i: pos[i][2])
        rows.append(len(idx))
        for c, i in enumerate(idx):
            cells[i] = [r, c]
    return {"rows": rows, "cells": cells}


def pnr_thumb_put(i, img):
    """one small JPEG (~120 px, Q60) for field i - only in RAM"""
    try:
        ih, iw = img.shape[:2]
        sm = cv2.resize(img, (PNR_THUMB_W, max(8, int(round(ih * PNR_THUMB_W / float(iw))))), interpolation=cv2.INTER_AREA)
        ok, buf = cv2.imencode(".jpg", sm, [cv2.IMWRITE_JPEG_QUALITY, 60])
        if ok:
            th = PNR.get("thumbs")
            if isinstance(th, dict):
                th[int(i)] = buf.tobytes()
    except Exception:
        pass
    PNR["t_last"] = time.time()


def pnr_cover(grid, done):
    """the share of the raster that is filled (%): every row is the same height, a field = 1 / (rows × its columns)"""
    if not grid or not grid.get("rows"):
        return 0
    R = len(grid["rows"])
    a = sum(1.0 / (R * grid["rows"][grid["cells"][i][0]]) for i in done if 0 <= i < len(grid["cells"]) and grid["cells"][i])
    return int(round(min(1.0, a) * 100))


def pnr_rest(now=None):
    """the time left (s), recomputed: the time per picture so far × the pictures left + a share for joining"""
    now = now or time.time()
    if not PNR["busy"]:
        return 0
    done = len(PNR.get("thumbs") or {})
    n, join = max(1, int(PNR["n"])), float(PNR.get("join_est") or 3.0)
    if PNR["phase"] in ("join", "save"):
        dt = now - float(PNR.get("t_join") or now)
        return int(round(max(2.0, join - dt) if dt < join else 2.0 + (dt - join) * 0.2))
    if done < 1 or not PNR.get("t_last"):
        return int(round(max(join + 1.0, float(PNR["eta"]) - (now - float(PNR["t0"])))))
    per = max(0.05, (float(PNR["t_last"]) - float(PNR["t0"])) / done)
    left = max(0, n - done)
    since = now - float(PNR["t_last"])
    return int(round(max(left * per * 0.3, left * per - since) + join))


def pnr_mosaic(st):
    """adds the mosaic to the state of /api/pano (only while it runs)"""
    g = PNR.get("grid")
    if not PNR["busy"] or not g:
        return st
    done = sorted(int(k) for k in list((PNR.get("thumbs") or {}).keys()))
    cur = int(PNR["step"]) - 1 if PNR["phase"] in ("move", "shot") else -1
    st["grid"] = {"rows": g["rows"], "cells": g["cells"], "done": done, "cur": cur if cur not in done else -1}
    st["cover"] = pnr_cover(g, done)
    st["rest"] = pnr_rest()
    return st


# ---- the run (own thread) ----------------------------------------------------------------------------------------------------
def pnr_start(kind="wide", quality="fast", by="web", who=None, tl=False, width=None, rows=None, join=None):
    """start a panorama -> (ok, English error). tl = one picture of the panorama timelapse (only into the timelapse folder).
    width / rows (wide, 20.12.2026): given = remembered for the next time (CFG); none = the saved choice"""
    kind = kind if kind in PNR_KINDS else "wide"
    quality = quality if quality in PNR_QUALITY else "fast"
    with _PNR_LOCK:
        why = pnr_busy_reason()
        if why:
            return False, why
        if kind == "wide" and not tl and (width not in (None, "") or rows not in (None, "") or join not in (None, "")):
            width, rows = pnr_choice_save(width, rows, join)
            join = pnr_join_choice()
        # the timelapse: always from the middle of the pan range (every frame the same view, the head may stand elsewhere)
        plan = pnr_plan(kind, quality, width=width, rows=rows, pan_now=50.0 if tl else None, join=join)
        if plan["n"] < 1:
            return False, "no pan / tilt head"
        dark = False
        try:
            dark = bool(refscan_is_dark())
        except Exception:
            pass
        PNR.update(busy=True, phase="move", step=0, n=plan["n"], t0=time.time(), eta=float(plan["eta"]), kind=kind, quality=quality, by=by,
                   who=(who or {}).get("name", "Admin") if isinstance(who, dict) else str(who or "Admin"), cancel="", msg="", err="", night=dark,
                   seq=PNR["seq"] + 1, tl=bool(tl), plan_info={"rows": plan["rows"], "cover_a": plan["cover_a"], "cover_e": plan["cover_e"],
                                                             "width": plan.get("width"), "ratio": plan["ratio"]},
                   grid=pnr_grid(plan["pos"]), thumbs={}, t_last=0.0, t_join=0.0, join_est=plan["join_est"])
        if not tl:
            PNR["result"] = None
    threading.Thread(target=_pnr_run, args=(plan, who, dark, bool(tl)), daemon=True, name="panorama").start()
    log_event("rec", f"Panorama started: {'360° photo' if kind == 'sphere' else 'wide panorama'}, "
                     f"{'high' if quality == 'high' else 'fast'}, {plan['n']} pictures, {plan['cover_a']:.0f}° x {plan['cover_e']:.0f}°, "
                     f"{plan['rows']} row(s), joining {plan['join']} ({PNR['who']}, {by})")
    return True, ""


def pnr_cancel(by="web"):
    if PNR["busy"] and not PNR["cancel"]:
        PNR["cancel"] = "by hand (%s)" % by
    return True


def _pnr_run(plan, who, dark, tl=False):
    w = WATCH_REF.get("w")
    mark = pnr_alarm_mark()
    old = (CFG["pan"], CFG["tilt"])
    old_ir = CFG.get("light_ir")
    geo = plan["geo"]
    shots, how = [], set()
    alarm = ""
    locked = False
    test = bool(os.environ.get("MW_PANO_TEST"))
    q = PNR_Q[plan["quality"]]
    # memory: no picture wider than the output needs (8000 px over the covered degrees, +15 %)
    lim = int(min(2600, max(960, geo["hf"] * (q["sphw"] if plan["kind"] == "sphere" else q["maxw"]) / max(1.0, plan["cover_a"]) * 1.15)))

    def stop():
        nonlocal alarm
        if PNR["cancel"]:
            return True
        a = pnr_alarm(mark)
        if a:
            alarm = a
            return True
        return False
    try:
        if dark and old_ir != "on" and not test:
            CFG["light_ir"] = "on"                       # night: with the infrared light (070), like «Platz einrichten»
        for i, (p, t, az, el) in enumerate(plan["pos"]):
            if stop():
                break
            PNR.update(step=i + 1, phase="move")
            MANUAL["until"] = time.time() + 60           # the hand holds the head (round, glance, following wait)
            if not test:
                if not servo_goto(p, t, "panorama", stop=stop, timeout=20.0):
                    if stop():
                        break
                    raise RuntimeError("emergency stop or servo fault" if servo_blocked() else "somebody else turned the head")
            else:
                CFG["pan"], CFG["tilt"] = p, t
                if PNR_TEST.get("slow"):
                    _pnr_sleep(float(PNR_TEST["slow"]), stop)
            PNR["phase"] = "shot"
            img, src = _pnr_shot(w, plan["quality"], az, el, geo, stop)
            if img is None:
                if stop():
                    break
                raise RuntimeError(src)
            how.add(src)
            if i == 0 and w is not None and not test:
                locked = _pnr_ae(w, True)
            ih, iw = img.shape[:2]
            if iw > lim:
                img = cv2.resize(img, (lim, int(round(ih * lim / float(iw)))), interpolation=cv2.INTER_AREA)
            shots.append({"img": img, "az": az, "el": el, "hf": geo["hf"], "vf": geo["vf"],
                          "wrap": geo["wrap"] if plan["kind"] == "sphere" else plan.get("full", False), "c_az": plan.get("c_az", 0.0)})
            pnr_thumb_put(i, img)                        # 5.12.0: the small picture for the mosaic (RAM only)
        if alarm or PNR["cancel"]:
            raise _PnrStop(alarm or PNR["cancel"])
        PNR["phase"] = "join"
        PNR["t_join"] = time.time()
        if PNR["n"]:                                      # 5.12.0: the real time per picture -> the next estimate before the start (RAM)
            PNR_SHOT_SEEN[(plan["quality"], bool(CFG.get("sim_on")))] = round(max(0.3, (PNR["t_join"] - float(PNR["t0"])) / max(1, int(PNR["n"]))), 2)
        if not test:
            MANUAL["until"] = time.time() + 2
            _refscan_move(*old)                          # back to where it looked before (no alarm)
            MANUAL["until"] = time.time() + 2
        else:
            CFG["pan"], CFG["tilt"] = old                # tests: the head «stands» where it looked before, like on the device
        t_join = time.time()
        method = "angles"
        res = None
        if plan["kind"] == "wide" and plan.get("join") == "stitch" and len(shots) >= 2:   # «Automatisch» / «Immer Stitcher»
            res = None if PNR_TEST.get("stitch_fail") else pnr_stitch_cv([s["img"] for s in shots], plan["ratio"])
            if res is not None:
                method = "stitcher"
                res = pnr_fit(res, q["maxw"])
        if stop():
            raise _PnrStop(alarm or PNR["cancel"])
        if res is None:
            res, cov, _g = pnr_project(shots, plan.get("mode") or ("equi" if plan["kind"] == "sphere" else "cyl"), plan["quality"], plan["kind"], stop=stop)
            if res is None:
                raise _PnrStop(alarm or PNR["cancel"] or "stopped")
            if plan.get("join") == "stitch":
                method = "angles_fallback"                # the stitcher failed: the own projection stepped in
            if plan["kind"] == "sphere":
                res = pnr_nadir(res, cov)
            else:
                res = pnr_fit(_pnr_crop(res), q["maxw"])
        del shots[:]
        if dark:
            res = cv2.cvtColor(cv2.cvtColor(res, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        dt_join = max(1.0, time.time() - t_join + 1.0)  # + saving
        if plan["kind"] == "sphere":
            PNR_JOIN_SEEN[(plan["kind"], plan["quality"])] = round(dt_join, 1)
        else:                                            # 20.12.2026: per picture (stitcher: per n^1.5), per method
            nn = max(1, len(plan["pos"]))
            PNR_JOIN_SEEN[(plan["kind"], plan["quality"], plan.get("join", "angles"))] = \
                round(max(0.01, dt_join - 1.0) / (nn ** 1.5 if plan.get("join") == "stitch" else nn), 4)
        PNR["phase"] = "save"
        jpg = pnr_gpano_jpeg(res, 90, plan["kind"] == "sphere")
        secs = round(time.time() - PNR["t0"], 1)
        if tl:                                           # the panorama timelapse: one more picture in the timelapse folder
            os.makedirs(tl_dir(), exist_ok=True)
            fn = ("tls_" if plan["kind"] == "sphere" else "tlp_") + datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
            with open(os.path.join(tl_dir(), fn), "wb") as f:
                f.write(jpg)
            STATE["timelapse_last"] = fn; STATE["timelapse"] = "photo saved"
            PNR["msg"] = "done"
            log_event("servo", f"Timelapse panorama saved: {fn} ({res.shape[1]} x {res.shape[0]}, {secs:.0f} s)")
            pnr_tl_cleanup()
            return
        stamp = datetime.now().strftime("%Y-%m-%d %H-%M")
        name = ("360-Foto " if plan["kind"] == "sphere" else "Panorama ") + ("Sim " if CFG.get("sim_on") else "") + stamp + ".jpg"
        sv = _pnr_save(jpg, name, who, plan["kind"])
        os.makedirs(pnr_dir(), exist_ok=True)
        pv = res if res.shape[1] <= 2048 else cv2.resize(res, (2048, int(round(res.shape[0] * 2048.0 / res.shape[1]))), interpolation=cv2.INTER_AREA)
        cv2.imwrite(pnr_dir("last.jpg"), pv, [cv2.IMWRITE_JPEG_QUALITY, 85])
        PNR["result"] = {"name": sv["name"], "fid": sv["fid"], "rec": sv["rec"], "where": "rucksack" if sv["fid"] else "rec",
                         "w": int(res.shape[1]), "h": int(res.shape[0]), "method": method, "join": plan.get("join", "angles"),
                         "kind": plan["kind"], "quality": plan["quality"], "secs": secs, "width": plan.get("width"), "rows": plan["rows"], "join_s": round(time.time() - t_join, 1),
                         "night": bool(dark), "src": sorted(how), "bytes": len(jpg), "t": int(time.time()), "seq": PNR["seq"]}
        PNR["msg"] = "done"
        log_event("rec", f"Panorama saved: {sv['name']} ({res.shape[1]} x {res.shape[0]}, {method}, {secs:.0f} s, recordings {sv['rec']}"
                         + (", digital backpack" if sv["fid"] else ", digital backpack not available: " + sv["rk_err"]) + ")")
    except _PnrStop as e:
        why = str(e)
        PNR["msg"] = "alarm" if alarm else "stopped"
        PNR["err"] = why
        if alarm:
            MANUAL["until"] = 0.0                        # the head belongs to the alarm / following at once - no way back
        log_event("rec", f"Panorama stopped: {'alarm (' + alarm + ')' if alarm else why}")
    except Exception as e:                               # noqa: BLE001
        PNR["msg"] = "error"
        PNR["err"] = str(e)[:160]
        log_event("rec", f"Panorama failed: {e}"[:200])
    finally:
        shots = None
        if locked:
            _pnr_ae(w, False)
        if CFG.get("light_ir") != old_ir:
            CFG["light_ir"] = old_ir
        if PNR["msg"] in ("stopped", "error") and not alarm and not test:
            try:
                _refscan_move(*old)
            except Exception as _qe:
                log_quiet("head.pano_back", _qe)
            MANUAL["until"] = time.time() + 2
        PNR.update(busy=False, phase="", cancel="", grid=None, thumbs={})   # 5.12.0: the small pictures are gone with the run


class _PnrStop(Exception):
    pass


# ---- timelapse of panoramas / 360° photos (Besitzer 22:13: «Zeitraffer Videos von diesen 360° oder Panoramabilder») ----------
# Settings → Timelapse → «Picture kind»: Photo (as before) · 📸 Panorama · 🌐 360°. With a panorama kind the timelapse (220
# Timelapse.update) takes in its interval - at least PNR_TL_MIN minutes (servo wear) - one panorama «Schnell» into the timelapse
# folder (tlp_* / tls_*), an alarm comes first (waits, and a running panorama stops). The video: «Video erstellen» and the daily
# video at night (639zzzv) as before -> tlv_pano_* / tlv_360_* (360°: Spherical Video V1 metadata in the MP4, like Google's
# spatial-media, so phones / YouTube / Facebook show it as 360°), into the recordings (timelapse) AND the digital backpack.
PNR_TL_MIN = 5.0
PNR_TL_RE = re.compile(r"^(tlp|tls)_(\d{8})_(\d{6})\.jpg$")
for _k, _v in {"timelapse_kind": "photo", "pano_badge_place": False}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
TEXTS.append(("Timelapse", "timelapse_kind", "Picture kind", "enum", "tl_kind"))
TEXT_SPECS["timelapse_kind"] = ("enum", "tl_kind")
TOGGLES.append(("Recording", "pano_badge_place", "360° photo: the place in the round badge at the bottom (off: only logo and date)"))
_HX_PNR2 = {
    "Picture kind": ("Bildart", "Type d’image", "Tipo d’immagine", "Gener da maletg"),
    "Photo": ("Foto", "Photo", "Foto", "Foto"),
    "📸 Panorama (one every 5 min at least)": ("📸 Panorama (höchstens alle 5 Min.)", "📸 Panorama (au plus toutes les 5 min)",
                                               "📸 Panorama (al massimo ogni 5 min)", "📸 Panorama (al pli mintga 5 min)"),
    "🌐 360° (one every 5 min at least)": ("🌐 360° (höchstens alle 5 Min.)", "🌐 360° (au plus toutes les 5 min)", "🌐 360° (al massimo ogni 5 min)",
                                         "🌐 360° (al pli mintga 5 min)"),
    "360° photo: the place in the round badge at the bottom (off: only logo and date)": (
        "360°-Foto: Ort im runden Abzeichen unten (aus: nur Logo und Datum)",
        "Photo 360° : le lieu dans le badge rond en bas (désactivé : seulement logo et date)",
        "Foto 360°: il luogo nel distintivo rotondo in basso (spento: solo logo e data)",
        "Foto 360°: il lieu en l’insigna radunda giusut (deactivà: mo logo e data)"),
    "360°": ("360°", "360°", "360°", "360°"),
    "⛶ Full screen": ("⛶ Vollbild", "⛶ Plein écran", "⛶ Schermo intero", "⛶ Maletg entir"),
    "Swipe to turn, two fingers or the wheel to zoom": ("Wischen dreht, zwei Finger oder Mausrad zoomen", "Glisser pour tourner, deux doigts ou la molette pour zoomer",
                                                        "Scorri per girare, due dita o la rotella per lo zoom", "Stritgar per girar, dus dets u la rodella per zoomar"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "panorama running": ("Panorama läuft", "panorama en cours", "panorama in corso", "panorama en lavur"),
    "📸 always stands next to 📷 Photo - hide it with ✕": ("📸 steht immer neben 📷 Foto – ausblenden mit ✕", "📸 est toujours à côté de 📷 Photo – masquer avec ✕",
                                                           "📸 sta sempre accanto a 📷 Foto – nascondere con ✕", "📸 stat adina sper 📷 Foto – zuppentar cun ✕"),
}
hx_register(_HX_PNR2)


def _tcp_639zzzzzzzzzzzzzf(key):                                 # + 639zzzzzzzzzzzzzf: the picture kind of the timelapse
    if (TEXT_SPECS.get(key) or (None, None))[1] == "tl_kind":
        return [("photo", tr("Photo")), ("pano", tr("📸 Panorama (one every 5 min at least)")), ("sphere", tr("🌐 360° (one every 5 min at least)"))]
    return None


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzzzzzzzzzzf)


def pnr_tl_kind():
    k = CFG.get("timelapse_kind", "photo")
    return {"pano": "wide", "sphere": "sphere"}.get(k, "")


def pnr_tl_tick(tl, alarm):
    """called by Timelapse.update (220) when the picture kind is a panorama: one panorama per interval (>= 5 min)"""
    now = time.time()
    kind = pnr_tl_kind()
    if PNR["busy"]:
        STATE["timelapse"] = "panorama running"
        return
    iv = max(PNR_TL_MIN, float(CFG.get("timelapse_interval") or 10.0)) * 60.0
    if not tl.pending_now and now - tl.last_shot < iv:
        STATE["timelapse"] = f"next photo in {int(max(1, (tl.last_shot + iv - now) / 60.0 + 0.5))} min"
        return
    if alarm or manual_active() or wake_hold():
        STATE["timelapse"] = "waiting: alarm has priority" if alarm else "waiting: manual control"
        return
    ok, err = pnr_start(kind, "fast", "timelapse", {"key": "admin", "name": "MoveEye", "admin": True}, tl=True)
    tl.pending_now = False
    if ok:
        tl.last_shot = now
        STATE["timelapse"] = "panorama running"
    else:
        tl.last_shot = now - iv + 60.0                    # try again in a minute
        STATE["timelapse"] = "waiting: " + err


def pnr_tl_photos(pre, day=""):
    try:
        return sorted(n for n in os.listdir(tl_dir()) if PNR_TL_RE.match(n) and n.startswith(pre + "_") and (not day or n[4:12] == day))
    except OSError:
        return []


def pnr_tl_cleanup():
    """the panorama pictures of the timelapse share the limit of the timelapse folder (oldest first, videos never)"""
    limit = float(CFG["timelapse_max_gb"]) * 1024 ** 3 * 0.9
    try:
        allf = [(n, os.path.getsize(os.path.join(tl_dir(), n))) for n in os.listdir(tl_dir())]
    except OSError:
        return
    total = sum(sz for _n, sz in allf)
    mine = sorted((n[4:], n, sz) for n, sz in allf if PNR_TL_RE.match(n))
    stuck = 0
    while total > limit and len(mine) > 2:
        _k, n, sz = mine.pop(0); total -= sz
        stuck += not cleanup_rm(os.path.join(tl_dir(), n), "storage.timelapse_pano")
    cleanup_report("timelapse panorama", stuck)


def pnr_tl_days(now):
    """[(pre, day)]: days with >= 2 panorama pictures and no video yet (the last 7 days, yesterday first)"""
    out = []
    try:
        names = set(os.listdir(tl_dir()))
    except OSError:
        return out
    for i in range(1, TLD_DAYS + 1):
        d = (now - timedelta(days=i)).strftime("%Y%m%d")
        for pre, vp in (("tlp", "pano"), ("tls", "360")):
            if (pre + d) in (CFG.get("tld_skip") or []) or any(n.startswith(f"tlv_{vp}_{d}") for n in names):
                continue
            if len(pnr_tl_photos(pre, d)) >= 2:
                out.append((pre, d))
    return out


PNR_SPH_UUID = bytes.fromhex("ffcc8263f8554a938814587a02521fdd")
PNR_SPH_XML = ('<?xml version="1.0"?><rdf:SphericalVideo xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
               'xmlns:GSpherical="http://ns.google.com/videos/1.0/spherical/"><GSpherical:Spherical>true</GSpherical:Spherical>'
               '<GSpherical:Stitched>true</GSpherical:Stitched><GSpherical:StitchingSoftware>MoveEye</GSpherical:StitchingSoftware>'
               '<GSpherical:ProjectionType>equirectangular</GSpherical:ProjectionType></rdf:SphericalVideo>')
_MP4_CONT = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts", b"udta", b"dinf"}


def _mp4_boxes(b, start, end):
    i = start
    while i + 8 <= end:
        size = _pnr_struct.unpack(">I", b[i:i + 4])[0]; typ = bytes(b[i + 4:i + 8]); hdr = 8
        if size == 1:
            size = _pnr_struct.unpack(">Q", b[i + 8:i + 16])[0]; hdr = 16
        elif size == 0:
            size = end - i
        if size < hdr or i + size > end:
            return
        yield i, size, typ, hdr
        i += size


def _mp4_find(b, start, end, path):
    for i, size, typ, hdr in _mp4_boxes(b, start, end):
        if typ == path[0]:
            if len(path) == 1:
                yield i, size, hdr
            else:
                yield from _mp4_find(b, i + hdr, i + size, path[1:])


def pnr_mp4_spherical(path):
    """Spherical Video V1 (uuid box with GSpherical XML) into the video track of an MP4 - what Google's spatial-media tool
    writes. Chunk offsets (stco / co64) are moved when the moov box stands before the media data. True = written."""
    b = bytearray(open(path, "rb").read())
    top = list(_mp4_boxes(b, 0, len(b)))
    moov = next(((i, sz, h) for i, sz, t, h in top if t == b"moov"), None)
    mdat = next((i for i, sz, t, h in top if t == b"mdat"), None)
    if moov is None or mdat is None:
        return False
    vt = None
    for i, sz, h in _mp4_find(b, moov[0] + moov[2], moov[0] + moov[1], [b"trak"]):
        for hi, hsz, hh in _mp4_find(b, i + h, i + sz, [b"mdia", b"hdlr"]):
            if bytes(b[hi + hh + 8:hi + hh + 12]) == b"vide":
                vt = (i, sz, h)
    if vt is None:
        return False
    if PNR_SPH_UUID in b[vt[0]:vt[0] + vt[1]]:
        return True
    payload = PNR_SPH_UUID + PNR_SPH_XML.encode("utf-8")
    box = _pnr_struct.pack(">I", 8 + len(payload)) + b"uuid" + payload
    n = len(box)
    if moov[0] < mdat:                                     # +faststart: the media moves by n bytes
        for i, sz, h in _mp4_find(b, moov[0] + moov[2], moov[0] + moov[1], [b"trak", b"mdia", b"minf", b"stbl", b"stco"]):
            cnt = _pnr_struct.unpack(">I", b[i + h + 4:i + h + 8])[0]
            for k in range(cnt):
                o = i + h + 8 + 4 * k
                b[o:o + 4] = _pnr_struct.pack(">I", _pnr_struct.unpack(">I", b[o:o + 4])[0] + n)
        for i, sz, h in _mp4_find(b, moov[0] + moov[2], moov[0] + moov[1], [b"trak", b"mdia", b"minf", b"stbl", b"co64"]):
            cnt = _pnr_struct.unpack(">I", b[i + h + 4:i + h + 8])[0]
            for k in range(cnt):
                o = i + h + 8 + 8 * k
                b[o:o + 8] = _pnr_struct.pack(">Q", _pnr_struct.unpack(">Q", b[o:o + 8])[0] + n)
    for (i, sz, h) in (vt, moov):                          # the sizes of the video track and of moov
        if h == 16:
            b[i + 8:i + 16] = _pnr_struct.pack(">Q", sz + n)
        else:
            b[i:i + 4] = _pnr_struct.pack(">I", sz + n)
    b[vt[0] + vt[1]:vt[0] + vt[1]] = box
    tmp = path + ".sph.tmp"
    with open(tmp, "wb") as f:
        f.write(b)
    os.replace(tmp, path)
    return True


def pnr_mp4_spherical_read(path):
    """True when the video track carries the Spherical V1 mark (tests)"""
    b = open(path, "rb").read()
    top = list(_mp4_boxes(b, 0, len(b)))
    moov = next(((i, sz, h) for i, sz, t, h in top if t == b"moov"), None)
    if moov is None:
        return False
    for i, sz, h in _mp4_find(b, moov[0] + moov[2], moov[0] + moov[1], [b"trak", b"uuid"]):
        if b[i + h:i + h + 16] == PNR_SPH_UUID and b"<GSpherical:Spherical>true" in b[i:i + sz]:
            return True
    return False


def pnr_tl_render(pre, day, auto=False, fps=None):
    """the panorama pictures of a day -> tlv_pano_* / tlv_360_* (ffmpeg, nice / ionice, stops at an alarm) -> what happened"""
    d = tl_dir(); files = pnr_tl_photos(pre, day)
    sphere = pre == "tls"
    if len(files) < 2:
        return "need at least 2 photos"
    ff = shutil.which("ffmpeg")
    if not ff:
        return "no ffmpeg"
    first = cv2.imread(os.path.join(d, files[-1]))      # the newest picture gives the size; others (another width / rows) keep their
    #                                                     shape, scaled in with black bars (20.12.2026: never stretched)
    if first is None:
        return "first photo unreadable"
    h, w = first.shape[:2]
    mw = 4096 if sphere else 3840                         # H.264 level 5.1 (phones play it)
    if w > mw:
        h, w = int(round(h * mw / float(w))), mw
    if sphere:
        h = w // 2
    w -= w % 2; h -= h % 2
    fps = max(5.0, min(60.0, float(fps if fps is not None else CFG["timelapse_fps"])))
    vp = "360" if sphere else "pano"
    name = f"tlv_{vp}_{day or 'all'}_{'auto' if auto else datetime.now().strftime('%H%M%S')}.mp4"
    part = os.path.join(d, "." + name + ".part.mp4")
    pat = f"{pre}_{day}_*.jpg" if day else f"{pre}_*.jpg"
    cmd = [ff, "-y", "-nostdin", "-loglevel", "error", "-framerate", f"{fps:.2f}", "-pattern_type", "glob", "-i", pat, "-an",
           "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-threads", "2",
           "-movflags", "+faststart", "-f", "mp4", part]
    if shutil.which("ionice"):
        cmd = ["ionice", "-c3"] + cmd
    if shutil.which("nice"):
        cmd = ["nice", "-n", "19"] + cmd
    STATE["timelapse_render"] = f"making video 0/{len(files)}"
    p = subprocess.Popen(cmd, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
    why = ""
    t0 = time.time()
    while p.poll() is None:
        if auto and tld_busy():
            why = "alarm"; p.kill(); break
        if time.time() - t0 > 3 * 3600:
            why = "too long"; p.kill(); break
        time.sleep(0.25)
    err = (p.communicate()[1] or b"").decode("utf-8", "replace").strip().splitlines()
    if why or p.returncode != 0 or not os.path.isfile(part):
        try:
            os.remove(part)
        except OSError:
            pass
        STATE["timelapse_render"] = "waiting: alarm has priority" if why == "alarm" else "error: " + ((err[-1] if err else why) or "ffmpeg")[:100]
        if why != "alarm" and auto:
            _tld_skip(pre + day, f"Timelapse video ({vp}) {day} failed: " + ((err[-1] if err else why) or "ffmpeg")[:120])
        return "busy" if why == "alarm" else "error"
    if sphere:
        try:
            pnr_mp4_spherical(part)
        except Exception as e:                           # noqa: BLE001
            log_event("servo", f"360° video: metadata not written ({e})"[:160])
    os.replace(part, os.path.join(d, name))
    STATE["timelapse_render"] = "video ready: " + name
    log_event("servo", f"Timelapse video made: {name} ({len(files)} {'360° photos' if sphere else 'panoramas'}, {fps:.0f} fps)")
    try:
        data = open(os.path.join(d, name), "rb").read()
        dd = (day[:4] + "-" + day[4:6] + "-" + day[6:]) if day else datetime.now().strftime("%Y-%m-%d")
        fid, _nm = pnr_rucksack_put(data, ("Zeitraffer 360 " if sphere else "Zeitraffer Panorama ") + dd + ".mp4", None,
                                    "sphere" if sphere else "wide")
        del data
    except Exception as _qe:
        log_quiet("backpack.pano_timelapse", _qe)
    return "made " + name


def pnr_tl_render_bg(day="", fps=None):
    """«Video erstellen» (timelapse_render, 220) when the picture kind is a panorama"""
    pre = "tls" if pnr_tl_kind() == "sphere" else "tlp"
    if len(pnr_tl_photos(pre, day)) < 2:
        return False, "need at least 2 photos"
    if not _TL_RENDER_LOCK.acquire(blocking=False):
        return False, "a video is already being made"

    def work():
        try:
            pnr_tl_render(pre, day, False, fps)
        except Exception as e:                           # noqa: BLE001
            STATE["timelapse_render"] = "error: " + str(e)[:100]
        finally:
            _TL_RENDER_LOCK.release()
    STATE["timelapse_render"] = "making video 0/" + str(len(pnr_tl_photos(pre, day)))
    threading.Thread(target=work, daemon=True, name="pano-tl").start()
    return True, ""


def pnr_state(lang=None):
    st = {k: PNR[k] for k in ("busy", "phase", "step", "n", "kind", "quality", "msg", "err", "night", "result", "seq", "by")}
    st["elapsed"] = round(time.time() - PNR["t0"], 1) if PNR["busy"] else 0
    st["eta"] = PNR["eta"]
    st["pct"] = int(min(99, 100 * (PNR["step"] - (0.5 if PNR["phase"] in ("move", "shot") else 0)) / max(1, PNR["n"]) * 0.85
                        + (10 if PNR["phase"] == "join" else 13 if PNR["phase"] == "save" else 0))) if PNR["busy"] else (100 if PNR["msg"] == "done" else 0)
    why = pnr_busy_reason() if not PNR["busy"] else ""
    st["can"] = "" if not why else tr(why, lang)
    st["head"] = bool(os.environ.get("MW_PANO_TEST")) or bool(_pnr_has_head())
    try:
        st["dark"] = bool(refscan_is_dark())
    except Exception:
        st["dark"] = False
    st["err_text"] = tr(PNR["err"], lang) if PNR["err"] else ""
    pl = {}
    if not PNR["busy"]:                                   # the choice: every width x rows (wide), live under the choices
        for q in PNR_QUALITY:
            try:
                p = pnr_plan("sphere", q)
                pl["sphere_" + q] = {"n": p["n"], "eta": p["eta"], "cover": p["cover_a"], "ratio": p["ratio"], "rt": pnr_ratio_txt(p["ratio"])}
            except Exception:
                pass
            for wd in PNR_WIDTHS:
                for r in PNR_ROWS:
                    try:
                        p = pnr_plan("wide", q, width=wd, rows=r)
                        e = {"n": p["n"], "eta": p["eta"], "cover": p["cover_a"], "cover_e": p["cover_e"], "rows": p["rows"],
                             "ratio": p["ratio"], "rt": pnr_ratio_txt(p["ratio"]), "lim_a": p["lim_a"], "lim_r": p["lim_r"],
                             "eta_j": p["eta_j"], "slow_n": p["n"] > PNR_STITCH_MAX}   # «Immer Stitcher» + many pictures: the hint
                        pl["wide_%s_%d_%d" % (q, wd, r)] = e
                        if (wd, r) == pnr_choice():
                            pl["wide_" + q] = e           # as before: the plan of the saved choice
                    except Exception:
                        pass
    st["plans"] = pl
    st["choice"] = dict(zip(("width", "rows"), pnr_choice()), join=pnr_join_choice())
    return pnr_mosaic(st)


def _pnr_has_head():
    try:
        return live_has_head()
    except Exception:
        return False


# ---- web addresses (ROUTE_HOOKS) and rights (ROLE_HOOKS) ------------------------------------------------------------------
def _639zzzzzzzzzzzzzf_routes(app, reply, body):              # + /api/pano (GET state, POST start / cancel), /api/pano/last.jpg
    from flask import request, g, send_file

    @app.route("/api/pano", methods=["GET", "POST"])
    def api_pano():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if request.method == "POST":
            a = d.get("action")
            if a == "start":
                who = None
                try:
                    who = tausch_who(g)
                except Exception:
                    who = None
                ok, err = pnr_start(d.get("kind"), d.get("quality"), "web", who, width=d.get("width"), rows=d.get("rows"), join=d.get("join"))
                if not ok:
                    return reply(dict(pnr_state(L), ok=False, error=tr(err, L)), 409)
            elif a == "choice":                           # 20.12.2026: width / rows tapped -> remembered at once (per device)
                pnr_choice_save(d.get("width"), d.get("rows"), d.get("join"))
            elif a == "cancel":
                pnr_cancel("web " + str(getattr(g, "user", "") or "admin"))
            else:
                return reply({"ok": False, "error": "unknown action"}, 400)
        return reply(dict(pnr_state(L), ok=True))

    @app.route("/api/pano/test", methods=["POST"])
    def api_pano_test():                                  # only with MW_PANO_TEST (werkzeuge/panorama_test.py), only the administrator
        if not os.environ.get("MW_PANO_TEST") or getattr(g, "role", "admin") != "admin":
            return reply({"ok": False, "error": "not here"}, 404)
        d = body(); out = {"ok": True}
        if "alarm" in d:
            PNR_TEST["alarm"] = bool(d["alarm"])
        if "slow" in d:
            PNR_TEST["slow"] = float(d["slow"] or 0)
        if "stitch_fail" in d:                            # 20.12.2026: the stitcher «fails» -> the own projection steps in
            PNR_TEST["stitch_fail"] = bool(d["stitch_fail"])
        out["thumbs"] = len(PNR.get("thumbs") or {})          # 5.12.0: the RAM is freed after the run
        if d.get("tl_plan"):
            keep = CFG.get("timelapse_interval")
            CFG["timelapse_interval"] = 1.0

            class _T:
                last_shot = time.time() - 1.0; pending_now = False
            pnr_tl_tick(_T, False)
            m_ = re.search(r"next photo in (\d+) min", str(STATE.get("timelapse") or ""))
            out["tl_gap_min"] = float(m_.group(1)) if m_ and not PNR["busy"] else -1.0
            CFG["timelapse_interval"] = keep
        if d.get("tl_shots"):
            n0 = len(pnr_tl_photos("tls" if pnr_tl_kind() == "sphere" else "tlp"))
            for _i in range(int(d["tl_shots"])):
                while PNR["busy"]:
                    time.sleep(0.1)
                time.sleep(1.1)                           # one second apart (the names carry the second)
                ok_, err_ = pnr_start(pnr_tl_kind() or "sphere", "fast", "timelapse", None, tl=True)
                out.setdefault("errors", []).append(err_)
                while PNR["busy"]:
                    time.sleep(0.1)
            out["n"] = len(pnr_tl_photos("tls" if pnr_tl_kind() == "sphere" else "tlp")) - n0
        if d.get("tl_render"):
            pre = "tls" if pnr_tl_kind() == "sphere" else "tlp"
            r_ = pnr_tl_render(pre, datetime.now().strftime("%Y%m%d"))
            out["render"] = r_
            nm = r_[5:] if r_.startswith("made ") else ""
            out["spherical"] = bool(nm) and pnr_mp4_spherical_read(os.path.join(tl_dir(), nm))
            out["ok"] = bool(nm)
        return reply(out)

    @app.route("/api/pano/thumb/<int:n>.jpg")
    def api_pano_thumb(n):                                # 5.12.0: the small picture of field n (RAM, only while it runs)
        b = (PNR.get("thumbs") or {}).get(int(n)) if PNR["busy"] else None
        if not b:
            return reply({"ok": False, "error": "no picture"}, 404)
        from flask import Response
        r = Response(b, mimetype="image/jpeg")
        r.headers["Cache-Control"] = "private, max-age=600"       # the address carries ?s=<seq>: a new run = new addresses
        return r

    @app.route("/api/pano/last.jpg")
    def api_pano_last():
        p = pnr_dir("last.jpg")
        r_ = PNR.get("result") or {}
        if request.args.get("full") == "1" and r_.get("rec") and os.path.isfile(os.path.join(rec_dir(), r_["rec"])):
            p = os.path.join(rec_dir(), r_["rec"])          # the whole picture (recordings) for «⛶ Vollbild»
        if not os.path.isfile(p):
            return reply({"ok": False, "error": "no panorama yet"}, 404)
        r = send_file(p, mimetype="image/jpeg", max_age=0)
        r.headers["Cache-Control"] = "no-store"
        return r


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzf_routes)


def _ra_639zzzzzzzzzzzzzf(role, path, method, d, perms=None):  # + 639zzzzzzzzzzzzzf: like the photo button (/api/quick: right «arm»)
    if path not in ("/api/pano", "/api/pano/last.jpg") and not str(path).startswith("/api/pano/thumb/"):
        return ROLE_NEXT
    if role == "admin":
        return True
    P = set(perms) if perms is not None else set(ROLE_PERMS.get(ROLE_OLD.get(role, role), ()))
    return "arm" in P


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzf)


# ---- the viewer «⛶ Vollbild» (owner 22:13: «Die Vorschau soll im Vollbildmodus möglich sein»): 360° as a sphere (WebGL, own small
# shader, no outside source), a panorama: swipe sideways + zoom. Pictures and videos. window.mwPano.open(src, "wide"|"sphere", video)
PNR_VIEW_JS = r"""
<style>
#pnv{position:fixed;inset:0;z-index:2147483000;background:#000;touch-action:none;-webkit-user-select:none;user-select:none}
#pnv canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab}
#pnv .pnv-x{position:absolute;top:max(10px,env(safe-area-inset-top));right:12px;width:46px;height:46px;border-radius:50%;border:0;font-size:26px;line-height:46px;
  background:rgba(0,0,0,.55);color:#fff;z-index:2;padding:0}
#pnv .pnv-tl{position:absolute;top:max(10px,env(safe-area-inset-top));left:12px;right:70px;display:flex;gap:8px;flex-wrap:wrap;z-index:2}
#pnv .pnv-fs{height:46px;border-radius:23px;border:0;font-size:16px;padding:0 14px;background:rgba(0,0,0,.55);color:#fff;white-space:nowrap}
#pnv .pnv-fs.on{background:rgba(47,129,247,.85)}
#pnv .pnv-h{position:absolute;bottom:max(12px,env(safe-area-inset-bottom));left:0;right:0;text-align:center;color:#ddd;font-size:13px;text-shadow:0 1px 3px #000;
  pointer-events:none;transition:opacity 1s}
</style>
<script>
(function () {
  if (window.mwPano) return;
  try { const D = /*PNVDE*/{}; if (typeof I18N !== "undefined") for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const T = x => (typeof t === "function" ? t(x) : x);
  const VS = "attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}";
  const FS = "precision highp float;uniform sampler2D tx;uniform vec2 res;uniform float yaw,pit,fov;varying vec2 p;" +
    "void main(){float f=tan(fov*.5);vec3 d=normalize(vec3(p.x*f*res.x/res.y,p.y*f,1.));float c=cos(pit),s=sin(pit);" +
    "d=vec3(d.x,d.y*c+d.z*s,-d.y*s+d.z*c);float cy=cos(yaw),sy=sin(yaw);d=vec3(d.x*cy+d.z*sy,d.y,-d.x*sy+d.z*cy);" +
    "float lon=atan(d.x,d.z);float lat=asin(clamp(d.y,-1.,1.));gl_FragColor=texture2D(tx,vec2(lon/6.2831853+.5,.5-lat/3.1415927));}";
  function open(src, kind, video) {
    close();
    const ov = document.createElement("div"); ov.id = "pnv";
    const cv = document.createElement("canvas"); ov.appendChild(cv);
    const x = document.createElement("button"); x.className = "pnv-x"; x.type = "button"; x.textContent = "×"; x.title = T("Close"); x.id = "pnv-x";
    const fs = document.createElement("button"); fs.className = "pnv-fs"; fs.type = "button"; fs.textContent = T("⛶ Full screen"); fs.id = "pnv-fs";
    const h = document.createElement("div"); h.className = "pnv-h"; h.textContent = T("Swipe to turn, two fingers or the wheel to zoom");
    // 5.12.0 (Besitzer 20.12.2026): «📱 Handy bewegen» – the view follows the phone (on / off, off by default), the finger moves in addition
    const gy = document.createElement("button"); gy.className = "pnv-fs"; gy.type = "button"; gy.textContent = T("📱 Move the phone"); gy.id = "pnv-gyro";
    gy.setAttribute("aria-pressed", "false");
    const tl = document.createElement("div"); tl.className = "pnv-tl"; tl.append(fs, gy);
    ov.append(x, tl, h); document.body.appendChild(ov);
    let ht = setTimeout(() => { h.style.opacity = "0"; }, 3500);
    const hint = txt => { clearTimeout(ht); h.textContent = txt; h.style.opacity = "1"; h.id = "pnv-hint"; ht = setTimeout(() => { h.style.opacity = "0"; }, 6000); };
    const st = {yaw: 0, pit: 0, fov: 1.4, zoom: 1, off: 0, offy: 0, raf: 0, gone: false, w: 0, h: 0, kind: kind,
      g: {on: false, seen: false, ty: 0, tp: 0, sy: 0, sp: 0, oy: 0, op: 0, ox: 0, y0: 0, raw: null, uy: 0}};
    let med;
    if (video) { med = document.createElement("video"); med.muted = true; med.loop = true; med.playsInline = true; med.autoplay = true; med.crossOrigin = "anonymous"; med.src = src; med.play().catch(() => {}); }
    else { med = new Image(); med.src = src; }
    const ok = () => video ? med.readyState >= 2 : med.complete && med.naturalWidth > 0;
    const mw = () => video ? med.videoWidth : med.naturalWidth, mh = () => video ? med.videoHeight : med.naturalHeight;
    let gl = null, prog = null, tex = null, tmp = null, ctx = null;
    if (kind === "sphere") { try { gl = cv.getContext("webgl", {antialias: false}) || cv.getContext("experimental-webgl"); } catch (e) { gl = null; } }
    if (gl) {
      const sh = (ty, txt) => { const o = gl.createShader(ty); gl.shaderSource(o, txt); gl.compileShader(o); return o; };
      prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(prog, "a"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]
        .forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    } else ctx = cv.getContext("2d");
    let up = false;
    function upload() {                                    // bigger than the graphics card allows: made smaller first
      const lim = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 4096, W = mw(), H = mh();
      let srcEl = med;
      if (W > lim || H > lim) { const k = Math.min(lim / W, lim / H); tmp = tmp || document.createElement("canvas"); tmp.width = Math.floor(W * k); tmp.height = Math.floor(H * k);
        tmp.getContext("2d").drawImage(med, 0, 0, tmp.width, tmp.height); srcEl = tmp; }
      gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, srcEl); up = true;
    }
    function size() { const r = window.devicePixelRatio || 1; const W = Math.round(ov.clientWidth * r), H = Math.round(ov.clientHeight * r);
      if (W !== cv.width || H !== cv.height) { cv.width = W; cv.height = H; } st.w = W; st.h = H; }
    function clampWide() { const W = mw(), H = mh(); if (!W) return; const k = st.h / H * st.zoom, iw = W * k, ih = H * k;
      st.off = iw <= st.w ? (st.w - iw) / 2 : Math.max(st.w - iw, Math.min(0, st.off)); st.offy = ih <= st.h ? (st.h - ih) / 2 : Math.max(st.h - ih, Math.min(0, st.offy)); }
    function draw() {
      if (st.gone) return; st.raf = requestAnimationFrame(draw); size();
      gyroApply();
      if (!ok()) return;
      if (gl) { if (!up || video) upload(); gl.viewport(0, 0, st.w, st.h);
        gl.uniform2f(gl.getUniformLocation(prog, "res"), st.w, st.h); gl.uniform1f(gl.getUniformLocation(prog, "yaw"), st.yaw);
        gl.uniform1f(gl.getUniformLocation(prog, "pit"), st.pit); gl.uniform1f(gl.getUniformLocation(prog, "fov"), st.fov); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); return; }
      if (!st.init) { st.init = true; const k = st.h / mh(); st.off = (st.w - mw() * k) / 2; }
      clampWide(); const k = st.h / mh() * st.zoom; ctx.fillStyle = "#000"; ctx.fillRect(0, 0, st.w, st.h); ctx.drawImage(med, st.off, st.offy, mw() * k, mh() * k);
    }
    // gestures: one finger / mouse = turn (sphere) or move (panorama); two fingers / wheel = zoom
    const pts = new Map(); let last = null, pinch = 0;
    const zoomBy = (f, cx) => { if (gl) st.fov = Math.max(0.35, Math.min(1.9, st.fov / f)); else { const z0 = st.zoom; st.zoom = Math.max(1, Math.min(8, st.zoom * f)); const r = window.devicePixelRatio || 1;
      const px = (cx || ov.clientWidth / 2) * r; st.off = px - (px - st.off) * st.zoom / z0; st.offy = st.h / 2 - (st.h / 2 - st.offy) * st.zoom / z0; } };
    cv.addEventListener("pointerdown", e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); last = [e.clientX, e.clientY];
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
    cv.addEventListener("pointermove", e => { if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch > 0) zoomBy(d / pinch, (a[0] + b[0]) / 2); pinch = d; return; }
      const dx = e.clientX - last[0], dy = e.clientY - last[1]; last = [e.clientX, e.clientY];
      if (st.g.on && st.g.seen) {                         // «Handy bewegen» on: the finger moves the zero point (in addition)
        if (gl) { const k = st.fov / ov.clientHeight; st.g.oy -= dx * k; st.g.op = Math.max(-3, Math.min(3, st.g.op + dy * k)); }
        else { const r = window.devicePixelRatio || 1; st.g.ox += dx * r; st.offy += dy * r; }
        return; }
      if (gl) { const k = st.fov / ov.clientHeight; st.yaw -= dx * k; st.pit = Math.max(-1.5, Math.min(1.5, st.pit + dy * k)); }
      else { const r = window.devicePixelRatio || 1; st.off += dx * r; st.offy += dy * r; } });
    const end = e => { pts.delete(e.pointerId); pinch = 0; if (pts.size === 1) last = [...pts.values()][0]; };
    cv.addEventListener("pointerup", end); cv.addEventListener("pointercancel", end);
    cv.addEventListener("wheel", e => { e.preventDefault(); zoomBy(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX); }, {passive: false});
    // the phone's orientation -> where the view looks (quaternion from alpha / beta / gamma + the screen's angle, like the W3C
    // example; no roll - the view stays upright), smoothed; zero point = the view at switching on; wide panorama: only left / right
    const D2R = Math.PI / 180, wrapA = a => Math.atan2(Math.sin(a), Math.cos(a));
    function look(al, be, ga) {
      const scr = ((screen.orientation && screen.orientation.angle) || window.orientation || 0) * D2R;
      const _x = be * D2R / 2, _y = al * D2R / 2, _z = -ga * D2R / 2;            // Euler YXZ (beta, alpha, -gamma)
      const c1 = Math.cos(_x), c2 = Math.cos(_y), c3 = Math.cos(_z), s1 = Math.sin(_x), s2 = Math.sin(_y), s3 = Math.sin(_z);
      let q = [s1 * c2 * c3 + c1 * s2 * s3, c1 * s2 * c3 - s1 * c2 * s3, c1 * c2 * s3 - s1 * s2 * c3, c1 * c2 * c3 + s1 * s2 * s3];
      const mul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
        a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
      q = mul(q, [-Math.SQRT1_2, 0, 0, Math.SQRT1_2]);                             // the camera looks out of the back of the phone
      q = mul(q, [0, 0, Math.sin(-scr / 2), Math.cos(-scr / 2)]);                  // the screen turned (landscape)
      const [x_, y_, z_, w_] = q, f = [-(2 * (x_ * z_ + w_ * y_)), -(2 * (y_ * z_ - w_ * x_)), -(1 - 2 * (x_ * x_ + y_ * y_))];   // q · (0,0,-1)
      return [Math.atan2(f[0], -f[2]), Math.asin(Math.max(-1, Math.min(1, f[1])))];
    }
    function onOri(e) {
      if (!st.g.on || e.alpha == null || e.beta == null) return;
      const [yw, pt] = look(+e.alpha, +e.beta, +(e.gamma || 0));
      if (st.g.raw == null) { st.g.raw = yw; st.g.uy = 0; } else { st.g.uy += wrapA(yw - st.g.raw); st.g.raw = yw; }   // unwrapped
      st.g.ty = st.g.uy; st.g.tp = pt;
      if (!st.g.seen) { st.g.seen = true; st.g.sy = st.g.ty; st.g.sp = pt;           // zero point = the view now
        st.g.oy = st.yaw - st.g.sy; st.g.op = st.pit - st.g.sp; st.g.ox = st.off; st.g.y0 = st.g.sy; }
    }
    function gyroApply() {
      const G = st.g; if (!G.on || !G.seen) return;
      G.sy += (G.ty - G.sy) * 0.25; G.sp += (G.tp - G.sp) * 0.25;                  // gently smoothed
      if (gl) { st.yaw = G.oy + G.sy; st.pit = Math.max(-1.5, Math.min(1.5, G.op + G.sp)); }
      else { const H = mh() || 1, k = st.h / H * st.zoom, pxr = H * k / 0.8;      // a wide panorama: ~46° high -> pixels per radian
        const want = G.ox - (G.sy - G.y0) * pxr; st.off = want; clampWide(); G.ox += st.off - want; }   // at the edge: no dead zone
    }
    function gyroOff() { st.g.on = false; st.g.seen = false; st.g.raw = null; removeEventListener("deviceorientation", onOri);
      gy.classList.remove("on"); gy.setAttribute("aria-pressed", "false"); clearTimeout(st.g.wait); }
    gy.onclick = () => {
      if (st.g.on) { gyroOff(); return; }
      if (!window.isSecureContext) { hint(T("Moving the phone only works over the encrypted access (Tailscale / https) - open MoveEye there")); return; }
      if (typeof DeviceOrientationEvent === "undefined") { hint(T("No motion sensor found")); return; }
      const go = () => { st.g.on = true; st.g.seen = false; st.g.raw = null; addEventListener("deviceorientation", onOri);
        gy.classList.add("on"); gy.setAttribute("aria-pressed", "true"); hint(T("Move the phone: on - the finger moves in addition"));
        clearTimeout(st.g.wait); st.g.wait = setTimeout(() => { if (st.g.on && !st.g.seen) { gyroOff(); hint(T("No motion sensor found")); } }, 2500); };
      if (typeof DeviceOrientationEvent.requestPermission === "function") {          // iOS: only from the tap itself
        DeviceOrientationEvent.requestPermission().then(r => { if (r === "granted") go(); else hint(T("Access to the motion sensor was refused")); })
          .catch(() => hint(T("Access to the motion sensor was refused")));
      } else go();
    };
    const key = e => { if (e.key === "Escape") close(); };
    addEventListener("keydown", key);
    x.onclick = () => close();
    fs.onclick = () => { try { if (document.fullscreenElement) document.exitFullscreen(); else if (ov.requestFullscreen) ov.requestFullscreen(); else if (ov.webkitRequestFullscreen) ov.webkitRequestFullscreen(); } catch (e) {} };
    W_ = {ov, st, med, key, off: gyroOff};
    draw();
    return ov;
  }
  let W_ = null;
  function close() { if (!W_) return; const w = W_; W_ = null; w.st.gone = true; try { w.off(); } catch (e) {} cancelAnimationFrame(w.st.raf); removeEventListener("keydown", w.key);
    try { if (document.fullscreenElement) document.exitFullscreen(); } catch (e) {} try { if (w.med.pause) w.med.pause(); w.med.src = ""; } catch (e) {} w.ov.remove(); }
  // view(): the current view (tests): yaw / pitch (360°), offset (wide), whether «Handy bewegen» is on
  const view = () => W_ ? {yaw: W_.st.yaw, pit: W_.st.pit, off: W_.st.off, gyro: W_.st.g.on, seen: W_.st.g.seen, kind: W_.st.kind} : null;
  window.mwPano = {open, close, view};
  // the digital backpack: the preview of a panorama / 360° file gets «⛶ Vollbild» (watching for the preview - tzOpen is a chain with
  // setters (639zzzzo / 639zzzzv), a further link would cut it)
  if (document.getElementById("tz-kind") && window.MutationObserver) {
    let known = {};
    const look = async () => { try { const j = await (await fetch("/api/tausch?area=all&folder=" + encodeURIComponent("📸 Panorama"), {cache: "no-store"})).json();
      (j.files || []).forEach(f => { if (f.pano) known[f.id] = f; }); } catch (e) {} };
    new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(async n => {
      if (!n.classList || !n.classList.contains("tz-lb") || n.querySelector("#tz-pano")) return;
      const a = n.querySelector('.bar a[href^="/tausch/dl/"]'); if (!a) return;
      const id = a.getAttribute("href").split("/").pop();
      if (!known[id]) await look();
      const f = known[id], bar = n.querySelector(".bar"); if (!f || !bar || !document.body.contains(n)) return;
      const b = document.createElement("button"); b.type = "button"; b.className = "sec"; b.id = "tz-pano"; b.textContent = T("⛶ Full screen");
      b.onclick = () => open(f.kind === "video" ? "/tausch/view/" + f.id : "/tausch/dl/" + f.id, f.pano, f.kind === "video"); bar.insertBefore(b, bar.lastChild);
    }))).observe(document.body, {childList: true});
  }
})();
</script>
"""
_HX_PNR_GYRO = {                                                   # 5.12.0: «📱 Handy bewegen» in the viewer
    "📱 Move the phone": ("📱 Handy bewegen", "📱 Bouger le téléphone", "📱 Muovi il telefono", "📱 Mover il telefonin"),
    "Move the phone: on - the finger moves in addition": ("Handy bewegen: an – der Finger verschiebt zusätzlich",
                                                          "Bouger le téléphone : activé – le doigt déplace en plus",
                                                          "Muovi il telefono: attivo – il dito sposta in più",
                                                          "Mover il telefonin: activà – il det sposta ultra da quai"),
    "Moving the phone only works over the encrypted access (Tailscale / https) - open MoveEye there": (
        "Handy bewegen geht nur über den verschlüsselten Zugang (Tailscale / https) – MoveEye dort öffnen",
        "Bouger le téléphone ne fonctionne que par l’accès chiffré (Tailscale / https) – ouvrir MoveEye par là",
        "Muovere il telefono funziona solo tramite l’accesso cifrato (Tailscale / https) – aprire MoveEye da lì",
        "Mover il telefonin funcziuna mo sur l’access criptà (Tailscale / https) – avrir MoveEye là"),
    "No motion sensor found": ("Kein Bewegungssensor gefunden", "Aucun capteur de mouvement trouvé", "Nessun sensore di movimento trovato",
                               "Nagin sensor da moviment chattà"),
    "Access to the motion sensor was refused": ("Zugriff auf den Bewegungssensor verweigert", "Accès au capteur de mouvement refusé",
                                                "Accesso al sensore di movimento negato", "Access al sensor da moviment refusà"),
}
hx_register(_HX_PNR_GYRO)
PNR_GYRO_KEYS = tuple(_HX_PNR_GYRO)
_pnv = PNR_VIEW_JS.replace("/*PNVDE*/{}", json.dumps({k: DE.get(k, k) for k in ("⛶ Full screen", "Swipe to turn, two fingers or the wheel to zoom", "Close",
                                                                               "Panorama", "Full screen") + PNR_GYRO_KEYS}, ensure_ascii=False), 1)
REC_PAGE = REC_PAGE.replace("</body>", _pnv + "</body>", 1)
TAUSCH_PAGE = TAUSCH_PAGE.replace("</body>", _pnv + "</body>", 1)
_HX_PNR3 = {"Full screen": ("Vollbild", "Plein écran", "Schermo intero", "Maletg entir")}
hx_register(_HX_PNR3)


# ---- web: the button 📸 on the live tab (next to 📷 Foto) and its window (MWFX.panel) -------------------------------------------
PNR_WEB_JS = r"""
<style>
#pnr-box{padding:4px 14px 14px}
#pnr-box .pnr-seg{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 10px}
#pnr-box .pnr-seg button{flex:1 1 140px;padding:9px 6px;font-size:14px;text-align:center}
#pnr-box .pnr-seg.sm button{flex:1 1 0;min-width:0;padding:9px 2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#pnr-box .pnr-seg.jn button{flex:1 1 90px;min-width:0;padding:9px 4px;white-space:normal}
#pnr-box .pnr-seg button.on{background:rgba(63,185,80,.18);border-color:var(--grn,#3fb950);color:var(--grn,#3fb950)}
#pnr-box h4{margin:8px 0 2px;font-size:13px;color:var(--mut,#999)}
#pnr-box .pnr-note{font-size:13px;color:var(--mut,#999);margin:6px 0}
#pnr-box .pnr-bar{height:12px;border-radius:6px;background:var(--btn2,#333);overflow:hidden;margin:10px 0 6px}
#pnr-box .pnr-bar i{display:block;height:100%;width:0;background:var(--acc,#2f81f7);transition:width .4s}
#pnr-box .pnr-act{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
#pnr-box .pnr-act>*{flex:1 1 150px;text-align:center}
#pnr-box img{display:block;width:100%;max-height:52vh;object-fit:contain;border-radius:10px;background:#000;margin-top:8px}
#pnr-box .pnr-mos{margin:8px 0 4px;display:flex;flex-direction:column;gap:2px;width:100%;max-width:100%;overflow:hidden}
#pnr-box .pnr-row{display:grid;gap:2px;width:100%}
#pnr-box .pnr-c{min-width:0;height:var(--pnr-h,34px);border-radius:3px;background:rgba(127,127,127,.13);border:1px dashed rgba(127,127,127,.28);
  box-sizing:border-box;overflow:hidden;position:relative}
#pnr-box .pnr-c.ok{border:0;background:#000}
#pnr-box .pnr-c.cur{border:2px solid var(--acc,#2f81f7);box-shadow:0 0 0 1px var(--acc,#2f81f7);animation:pnrp 1s ease-in-out infinite alternate}
@keyframes pnrp{from{opacity:.55}to{opacity:1}}
#pnr-box .pnr-c img{display:block;width:100%;height:100%;max-height:none;object-fit:cover;border-radius:0;margin:0;background:#000}
#pnr-box .pnr-cov{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:13px;margin:4px 0 0}
#pnr-own{position:fixed;inset:0;z-index:9990;background:rgba(0,0,0,.55);display:flex;align-items:flex-end;justify-content:center}
#pnr-own>div{background:var(--card,#1c2128);width:100%;max-width:560px;max-height:92vh;overflow:auto;border-radius:16px 16px 0 0}
#pnr-own .pnr-hd{display:flex;align-items:center;gap:8px;padding:12px 14px 4px;font-weight:700}
#pnr-own .pnr-hd b{flex:1}
#pnr-own .pnr-x{width:38px;height:38px;border-radius:50%;font-size:20px;padding:0}
</style>
<script>
(function () {
  try { const D = /*PNRDE*/{}; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  if (typeof QS === "undefined" || !Array.isArray(QS) || QS.some(q => q.id === "pano")) return;
  const T = x => (typeof t === "function" ? t(x) : x);
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const L = () => (typeof LANG !== "undefined" ? LANG : "de");
  const lsg = (k, d) => { try { return localStorage.getItem(k) || d; } catch (e) { return d; } };
  const lss = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  let S = null, at = 0, W = null, seen = 0, timer = 0;
  async function load() {
    try { const r = await fetch("/api/pano?lang=" + L(), {cache: "no-store"}); if (r.ok) { S = await r.json(); at = Date.now(); }
      else if (r.status === 403) S = {head: false, denied: true}; } catch (e) {}       // no right (like 📷): the button is not shown
    return S;
  }
  function tick() {
    clearTimeout(timer);
    load().then(() => { paint(); if (S && S.busy) timer = setTimeout(tick, 1000); else if (W) timer = setTimeout(tick, 4000); });
  }
  // the quick switch: right after 📷 Foto (owner 19.12.2026: «Live › 📸 neben Foto»)
  const i = QS.findIndex(q => q.id === "photo");
  QS.splice(i < 0 ? QS.length : i + 1, 0, {id: "pano", ic: "📸", lb: "Panorama", after: "photo",
    tip: "Panorama / 360° photo: the head turns round step by step and joins the pictures",
    on: () => !!(S && S.busy), ok: () => !S || S.head !== false,
    lbf: () => S && S.busy ? (S.pct || 0) + " %" : "Panorama",
    go: () => { open(); return Promise.resolve({ok: true}); }});
  function close() { if (W) { const w = W; W = null; try { w.close(); } catch (e) {} } }
  function shell() {
    const title = T("📸 Panorama / 360° photo");
    const P = window.MWFX && MWFX.panel ? MWFX.panel({ic: "📸", title: title.replace(/^📸\s*/, ""), back: () => { W = null; }}) : null;
    if (P) return {body: P.body, close: P.close};
    const ov = E("div"); ov.id = "pnr-own"; const card = E("div"), hd = E("div", "pnr-hd"), x = E("button", "sec pnr-x", "×");   // no free window: an own one, with ×
    x.type = "button"; x.title = T("Close"); hd.append(E("span", "", "📸"), E("b", "", title.replace(/^📸\s*/, "")), x); card.appendChild(hd);
    const body = E("div"); card.appendChild(body); ov.appendChild(card); document.body.appendChild(ov);
    const cl = () => { ov.remove(); W = null; }; x.onclick = cl; ov.onclick = e => { if (e.target === ov) cl(); };
    return {body, close: cl};
  }
  function open() { if (!W) { const s = shell(); W = s; W.box = E("div"); W.box.id = "pnr-box"; s.body.appendChild(W.box); W.sig = ""; } paint(true); tick(); }
  function seg(h, key, opts, cur) {
    W.box.appendChild(E("h4", "", T(h)));
    const r = E("div", "pnr-seg");
    opts.forEach(([v, tx]) => { const b = E("button", "sec" + (v === cur ? " on" : ""), T(tx)); b.type = "button";
      b.onclick = () => { lss(key, v); W.sig = ""; paint(true); }; r.appendChild(b); });
    W.box.appendChild(r);
  }
  // 20.12.2026 (Besitzer): width / height of the wide panorama - the choice is remembered on the device (server, CFG)
  function segv(h, id, opts, cur, fn, cls) {
    W.box.appendChild(E("h4", "", T(h)));
    const r = E("div", "pnr-seg " + (cls || "sm")); r.id = id;
    opts.forEach(([v, tx]) => { const b = E("button", "sec" + (v === cur ? " on" : ""), T(tx)); b.type = "button"; b.dataset.v = v;
      b.onclick = () => fn(v); r.appendChild(b); });
    W.box.appendChild(r);
  }
  function choose(wd, rw, jn) {
    if (!S) S = {}; S.choice = {width: wd, rows: rw, join: jn}; W.sig = ""; paint(true);
    post("/api/pano", {action: "choice", width: wd, rows: rw, join: jn, lang: L()});
  }
  const choice = s => { const c = (s && s.choice) || {}; return {width: c.width || 180, rows: c.rows || 2, join: c.join || "auto"}; };
  // 5.12.0 (Besitzer 20.12.2026): the mosaic of the running panorama – stays the same element while it runs (no flicker, pictures
  // stay loaded); on opening during a run all fields at once (the server keeps the small pictures until the end)
  function mosaic(s) {
    const g = s.grid; if (!g || !g.rows || !g.rows.length) return null;
    if (!W.mos || W.mos.seq !== s.seq) {
      const el = E("div", "pnr-mos"); el.id = "pnr-mos"; const cells = [];
      const mx = Math.max.apply(null, g.rows);
      g.rows.forEach(n => { const r = E("div", "pnr-row"); r.style.gridTemplateColumns = "repeat(" + n + ",minmax(0,1fr))"; r._c = [];
        for (let k = 0; k < n; k++) { const c = E("div", "pnr-c"); r.appendChild(c); r._c.push(c); } el.appendChild(r); cells.push(r._c); });
      W.mos = {seq: s.seq, el, cells, mx, have: {}};
    }
    const M = W.mos, wid = (W.box.clientWidth || 340) - 28;
    M.el.style.setProperty("--pnr-h", Math.max(14, Math.min(64, Math.round((wid / M.mx) * 0.56))) + "px");
    (g.cells || []).forEach((rc, i) => { if (!rc) return; const c = (M.cells[rc[0]] || [])[rc[1]]; if (!c) return;
      if ((g.done || []).includes(i) && !M.have[i]) { M.have[i] = 1; const im = E("img"); im.alt = ""; im.decoding = "async";
        im.src = "/api/pano/thumb/" + i + ".jpg?s=" + s.seq; c.appendChild(im); c.classList.add("ok"); }
      c.classList.toggle("cur", i === g.cur); });
    return M.el;
  }
  const coverTxt = s => "🧩 " + T("Coverage") + " " + (s.cover || 0) + " %";
  const timeTxt = s => "⏱ " + Math.round(s.elapsed || 0) + " s · " + T("left: about") + " " + Math.round(s.rest != null ? s.rest : (s.eta || 0)) + " s";
  function paint(force) {
    if (typeof QSJ !== "undefined" && QSJ && typeof qsPaint === "function") { try { qsPaint(QSJ); } catch (e) {} }
    if (!W || !W.box || !document.body.contains(W.box)) { if (W && W.box && !document.body.contains(W.box)) W = null; return; }
    const s = S || {}, kind = lsg("mw-pano-kind", "wide"), q = lsg("mw-pano-q", "fast");
    const ch = choice(s), sig = [s.busy, s.phase, s.step, s.msg, s.seq, kind, q, s.dark, s.can, L(), ch.width, ch.rows, ch.join, JSON.stringify(s.plans || {})].join("|");
    if (!force && sig === W.sig) { const bar = W.box.querySelector(".pnr-bar i"); if (bar) bar.style.width = (s.pct || 0) + "%";
      if (s.busy) { const cv = W.box.querySelector("#pnr-cov"), tm = W.box.querySelector("#pnr-time"); if (cv) cv.textContent = coverTxt(s);
        if (tm) tm.textContent = timeTxt(s); mosaic(s); }
      return; }
    W.sig = sig; const B = W.box; B.textContent = "";
    if (s.busy) {
      const ph = {move: "Turning and taking pictures", shot: "Turning and taking pictures", join: "Joining the pictures", save: "Saving"}[s.phase] || "Turning and taking pictures";
      B.appendChild(E("p", "", "📸 " + T(ph) + (s.phase === "move" || s.phase === "shot" ? " · " + s.step + " / " + s.n : "")));
      const bar = E("div", "pnr-bar"), bi = E("i"); bi.style.width = (s.pct || 0) + "%"; bar.appendChild(bi); B.appendChild(bar);
      if (s.grid) { const cl = E("div", "pnr-cov"), cv = E("b", "", coverTxt(s)), tm = E("span", "", timeTxt(s)); cv.id = "pnr-cov"; tm.id = "pnr-time";
        tm.className = "pnr-note"; tm.style.margin = "0"; cl.append(cv, tm); B.appendChild(cl); const m = mosaic(s); if (m) B.appendChild(m); }
      else B.appendChild(E("p", "pnr-note", "⏱ " + Math.round(s.elapsed || 0) + " s / " + T("about") + " " + Math.round(s.eta || 0) + " s"));
      if (s.night) B.appendChild(E("p", "pnr-note", "🌙 " + T("Night: infrared, the picture is grey")));
      B.appendChild(E("p", "pnr-note", "🛡 " + T("The detection keeps running - an alarm stops the panorama at once")));
      const a = E("div", "pnr-act"), c = E("button", "", "✋ " + T("Cancel")); c.type = "button"; c.id = "pnr-cancel";
      c.onclick = async () => { c.disabled = true; await post("/api/pano", {action: "cancel", lang: L()}); tick(); }; a.appendChild(c); B.appendChild(a);
      return;
    }
    if (s.msg === "done" && s.result && s.result.seq > seen) {
      const r = s.result; B.appendChild(E("p", "", "✅ " + T("Panorama saved") + ": " + r.name));
      const im = E("img"); im.alt = r.name; im.src = "/api/pano/last.jpg?s=" + r.seq; im.style.cursor = "zoom-in";
      im.onclick = () => { if (window.mwPano) mwPano.open("/api/pano/last.jpg?full=1&s=" + r.seq, r.kind, false); }; B.appendChild(im);
      B.appendChild(E("p", "pnr-note", r.w + " × " + r.h + " px · " + Math.round(r.secs) + " s · " + T("joined with") + " " + T(r.method === "stitcher" ? "image matching" : "the head angles")
        + (r.night ? " · 🌙 " + T("Night: infrared, the picture is grey") : "")));
      if (r.where !== "rucksack") B.appendChild(E("p", "pnr-note", "⚠ " + T("Saved in the recordings (the digital backpack is not available)")));
      const a = E("div", "pnr-act");
      if (r.where === "rucksack") { const l = E("a", "btn", "🎒 " + T("Show in the digital backpack")); l.href = "/tausch?ordner=" + encodeURIComponent("📸 Panorama") + "#dateien"; l.id = "pnr-rk"; a.appendChild(l); }
      const f = E("button", "", T("⛶ Full screen")); f.type = "button"; f.id = "pnr-full";
      f.onclick = () => { if (window.mwPano) mwPano.open("/api/pano/last.jpg?full=1&s=" + r.seq, r.kind, false); }; a.appendChild(f);
      const n = E("button", "sec", "📸 " + T("Panorama")); n.type = "button"; n.onclick = () => { seen = r.seq; W.sig = ""; paint(true); }; a.appendChild(n);
      B.appendChild(a); return;
    }
    if (s.msg === "alarm" || s.msg === "stopped" || s.msg === "error") {
      if (s.seq > seen) B.appendChild(E("p", "pnr-note", (s.msg === "alarm" ? "🚨 " + T("Stopped by an alarm - the head belongs to the alarm") : s.msg === "error" ? "⚠ " + T("Panorama failed") + ": " + (s.err_text || s.err) : "✋ " + T("Stopped"))));
    }
    seg("Kind", "mw-pano-kind", [["wide", "Wide panorama"], ["sphere", "360° photo (several rows)"]], kind);
    seg("Quality", "mw-pano-q", [["fast", "Fast (~20 s, preview quality)"], ["high", "High (~1–2 min, full camera resolution, more pictures)"]], q);
    if (kind === "wide") {
      segv("Width", "pnr-wd", [[90, "90°"], [180, "180°"], [270, "270°"], [360, "all round"]], ch.width, v => choose(v, ch.rows, ch.join));
      segv("Height", "pnr-rw", [[1, "1 row"], [2, "2 rows"], [3, "3 rows"]], ch.rows, v => choose(ch.width, v, ch.join));
      segv("Joining", "pnr-jn", [["auto", "Automatic"], ["stitch", "Always stitcher"], ["angles", "Always own projection"]], ch.join,
        v => choose(ch.width, ch.rows, v), "jn");
    }
    const p = (s.plans || {})[kind === "wide" ? "wide_" + q + "_" + ch.width + "_" + ch.rows : kind + "_" + q];
    if (p) {
      const n = E("p", "pnr-note"); n.id = "pnr-plan";
      const eta = kind === "wide" && p.eta_j ? p.eta_j[ch.join] : p.eta;
      n.textContent = "📐 " + T("Aspect ratio") + " " + p.rt + " · ⏱ " + T("about") + " " + eta + " s · 📷 " + p.n + " " + T("pictures") + " · " + Math.round(p.cover) + "°";
      B.appendChild(n);
      if (kind === "wide") {
        B.appendChild(E("p", "pnr-note", "🎯 " + T("Middle = where the head looks now")));
        if (p.lim_a) { const h = E("p", "pnr-note", "⚠ " + T("Only {d}° wide here (pan limit)").replace("{d}", Math.round(p.cover))); h.id = "pnr-lim-a"; B.appendChild(h); }
        if (p.lim_r) { const h = E("p", "pnr-note", "⚠ " + T("Only {n} row(s) here (tilt limit)").replace("{n}", p.rows)); h.id = "pnr-lim-r"; B.appendChild(h); }
        if (ch.join === "stitch" && p.slow_n) { const h = E("p", "pnr-note", "⏳ " + T("With many pictures the stitcher can take several minutes") + " (" + T("about") + " " + eta + " s)"); h.id = "pnr-slow"; B.appendChild(h); }
      }
    }
    if (s.dark) B.appendChild(E("p", "pnr-note", "🌙 " + T("Night: infrared, the picture is grey")));
    B.appendChild(E("p", "pnr-note", "🛡 " + T("The detection keeps running - an alarm stops the panorama at once")));
    if (s.can) B.appendChild(E("p", "pnr-note", "⚠ " + s.can));
    const a = E("div", "pnr-act"), go = E("button", "", "▶ " + T("Start")); go.type = "button"; go.id = "pnr-go"; go.disabled = !!s.can;
    go.onclick = async () => { go.disabled = true; const j = await post("/api/pano", Object.assign({action: "start", kind: kind, quality: q, lang: L()}, kind === "wide" ? ch : {}));   // width, rows, join
      if (j && j.ok === false) { if (typeof toast === "function") toast("⚠ " + (j.error || "error")); }
      if (j && typeof j.busy !== "undefined") { S = j; seen = S.seq - 1; } W.sig = ""; paint(true); tick(); };
    a.appendChild(go); B.appendChild(a);
  }
  setTimeout(() => load().then(() => { if (S && S.busy) tick(); else paint(); }), 1200);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && (W || (S && S.busy))) tick(); });
})();
</script>
"""
WEB_PAGE = WEB_PAGE.replace("</body>", _pnv + PNR_WEB_JS.replace("/*PNRDE*/{}", json.dumps({k: DE.get(k, k) for k in PNR_JS_KEYS + ("Close", "⛶ Full screen")},
                                                                                       ensure_ascii=False), 1) + "</body>", 1)


# ---- window (Tkinter): the same button next to «Foto» (570 _qs_list) - a small window with the same choices as on the web -------
def pnr_window_go(app):
    """the window: busy -> the progress (mosaic, «Abbrechen»); else the choice (kind, quality, width, height)"""
    if PNR["busy"]:
        pnr_window_progress(app)                          # 5.12.0: the window with the mosaic (with «Abbrechen», same question)
        return
    return pnr_window_choose(app)


def pnr_window_info(kind, quality, width=None, rows=None, join=None):
    """the line under the choices (aspect ratio, time, pictures) and the hints (limits, slow stitcher) -> (text, [hints], plan)"""
    p = pnr_plan(kind, quality, width=width, rows=rows, join=join) if kind == "wide" else pnr_plan(kind, quality)
    txt = (f"📐 {tr('Aspect ratio')} {pnr_ratio_txt(p['ratio'])} · ⏱ {tr('about')} {p['eta']} s · 📷 {p['n']} {tr('pictures')}"
           f" · {p['cover_a']:.0f}°")
    hints = []
    if kind == "wide":
        hints.append("🎯 " + tr("Middle = where the head looks now"))
        if p.get("lim_a"):
            hints.append("⚠ " + tr("Only {d}° wide here (pan limit)").replace("{d}", "%d" % round(p["cover_a"])))
        if p.get("lim_r"):
            hints.append("⚠ " + tr("Only {n} row(s) here (tilt limit)").replace("{n}", str(p["rows"])))
        if p.get("slow"):
            hints.append("⏳ " + tr("With many pictures the stitcher can take several minutes") + f" ({tr('about')} {p['eta']} s)")
    return txt, hints, p


def pnr_window_choose(app):
    """20.12.2026 (Besitzer): the choice in the Pi window like the web dialog: kind · quality · width (90° / 180° / 270° / rundum) ·
    height (1 / 2 / 3 rows, only wide), below the aspect ratio and the time (live), hints at a limit; ▶ Starten, × Schliessen"""
    old = getattr(app, "_pnr_dlg", None)
    try:
        if old is not None and old.winfo_exists():
            old.lift(); return old
    except Exception:
        pass
    col = globals().get("C") or {}
    bg, fg, mut = col.get("bg", "#111"), col.get("txt", "#eee"), col.get("mut", "#999")
    last = getattr(app, "_pnr_last", None) or {"kind": "wide", "quality": "fast"}
    wd, rw = pnr_choice()
    st = {"kind": last.get("kind", "wide"), "quality": last.get("quality", "fast"), "width": wd, "rows": rw, "join": pnr_join_choice()}
    w = app._pnr_dlg = tk.Toplevel(app.root); w.title("MoveEye – " + tr("📸 Panorama / 360° photo")); w.configure(bg=bg)
    btns = {}

    def group(title, key, opts):
        fr = tk.Frame(w, bg=bg)
        tk.Label(fr, text=tr(title), bg=bg, fg=mut, font=("DejaVu Sans", 9), anchor="w").pack(fill="x")
        row = tk.Frame(fr, bg=bg); row.pack(fill="x")
        for v, tx in opts:
            b = tk.Button(row, text=tr(tx), relief="flat", command=lambda k=key, v=v: pick(k, v))
            b.pack(side="left", fill="x", expand=True, padx=1)
            btns[(key, v)] = b
        fr.pack(fill="x", padx=12, pady=(6, 0))
        return fr
    group("Kind", "kind", (("wide", "Wide panorama"), ("sphere", "360° photo (several rows)")))
    group("Quality", "quality", (("fast", "Fast (~20 s, preview quality)"), ("high", "High (~1–2 min, full camera resolution, more pictures)")))
    gw = group("Width", "width", ((90, "90°"), (180, "180°"), (270, "270°"), (360, "all round")))
    gr = group("Height", "rows", ((1, "1 row"), (2, "2 rows"), (3, "3 rows")))
    gj = group("Joining", "join", (("auto", "Automatic"), ("stitch", "Always stitcher"), ("angles", "Always own projection")))
    info = tk.Label(w, text="", bg=bg, fg=fg, font=("DejaVu Sans", 10), anchor="w", justify="left", wraplength=480)
    info.pack(fill="x", padx=12, pady=(8, 0))
    hint = tk.Label(w, text="", bg=bg, fg=mut, font=("DejaVu Sans", 9), anchor="w", justify="left", wraplength=480)
    hint.pack(fill="x", padx=12)
    act = tk.Frame(w, bg=bg); act.pack(fill="x", padx=12, pady=10)
    tk.Button(act, text="▶ " + tr("Start"), command=lambda: go()).pack(side="right")
    tk.Button(act, text="× " + tr("Close"), command=lambda: w.destroy()).pack(side="right", padx=(0, 6))
    w._pnr_st, w._pnr_info, w._pnr_hint, w._pnr_btns = st, info, hint, btns   # tests

    def paint():
        for (k, v), b in btns.items():
            on = st[k] == v
            b.configure(bg=col.get("grn", "#3fb950") if on else col.get("panel", "#333"), fg="#000" if on else fg)
        wide = st["kind"] == "wide"
        for g_ in (gw, gr, gj):                           # width / height / joining only for the wide panorama
            if wide:
                g_.pack(fill="x", padx=12, pady=(6, 0), before=info)
            else:
                g_.pack_forget()
        try:
            txt, hs, _p = pnr_window_info(st["kind"], st["quality"], st["width"], st["rows"], st["join"])
        except Exception as e:                            # noqa: BLE001
            txt, hs = str(e)[:80], []
        info.configure(text=txt); hint.configure(text="\n".join(hs))

    def pick(k, v):
        st[k] = v
        if k in ("width", "rows", "join"):
            st["width"], st["rows"] = pnr_choice_save(st["width"], st["rows"], st["join"])
        app._pnr_last = {"kind": st["kind"], "quality": st["quality"]}
        paint()

    def go():
        try:
            w.destroy()
        except Exception:
            pass
        wide = st["kind"] == "wide"
        _pnr_window_start(app, st["kind"], st["quality"], st["width"] if wide else None, st["rows"] if wide else None,
                          st["join"] if wide else None)
    w._pnr_pick, w._pnr_go = pick, go
    paint()
    return w


def _pnr_window_start(app, kind, quality, width=None, rows=None, join=None):
    ok, err = pnr_start(kind, quality, "window", {"key": "admin", "name": "Admin", "admin": True}, width=width, rows=rows, join=join)
    if not ok:
        messagebox.showinfo("MoveEye", tr("Panorama failed") + ": " + tr(err))
        return
    seq = PNR["seq"]
    try:
        pnr_window_progress(app)                          # 5.12.0: mosaic + coverage + time left
    except Exception:
        pass

    def wait():
        if PNR["busy"] and PNR["seq"] == seq:
            app.root.after(1000, wait)
            try:
                app._qs_paint()
            except Exception:
                pass
            return
        try:
            app._qs_paint()
        except Exception:
            pass
        r = PNR.get("result") or {}
        if PNR["msg"] == "done" and r.get("seq") == seq:
            messagebox.showinfo("MoveEye", f"✅ {tr('Panorama saved')}: {r.get('name')}\n{r.get('w')} × {r.get('h')} px · {r.get('secs'):.0f} s"
                                + ("" if r.get("where") == "rucksack" else "\n" + tr("Saved in the recordings (the digital backpack is not available)")))
        elif PNR["msg"] == "alarm":
            messagebox.showinfo("MoveEye", tr("Stopped by an alarm - the head belongs to the alarm"))
        elif PNR["msg"] == "error":
            messagebox.showinfo("MoveEye", tr("Panorama failed") + ": " + tr(PNR["err"]))
    app.root.after(1000, wait)


def _pnr_window_cancel():
    if PNR["busy"] and messagebox.askyesno("MoveEye", tr("Cancel") + "?\n" + tr("📸 Panorama / 360° photo")):
        pnr_cancel("window")


def pnr_window_progress(app):
    """5.12.0 (Besitzer 20.12.2026): the window of the running panorama – the same mosaic as on the web (Canvas with the small
    pictures; without PIL coloured fields), «Abdeckung xx %», time left; closes itself at the end"""
    w = getattr(app, "_pnr_top", None)
    try:
        if w is not None and w.winfo_exists():
            w.lift(); return w
    except Exception:
        pass
    col = globals().get("C") or {}
    bg, fg, mut = col.get("bg", "#111"), col.get("txt", "#eee"), col.get("mut", "#999")
    w = app._pnr_top = tk.Toplevel(app.root); w.title("MoveEye – " + tr("📸 Panorama / 360° photo")); w.configure(bg=bg)
    CW = 520
    lab = tk.Label(w, text="", bg=bg, fg=fg, font=("DejaVu Sans", 11, "bold"), anchor="w"); lab.pack(fill="x", padx=12, pady=(10, 2))
    info = tk.Label(w, text="", bg=bg, fg=fg, font=("DejaVu Sans", 10), anchor="w"); info.pack(fill="x", padx=12)
    cv = tk.Canvas(w, width=CW, height=60, bg=bg, highlightthickness=0); cv.pack(padx=12, pady=8)
    row = tk.Frame(w, bg=bg); row.pack(fill="x", padx=12, pady=(0, 10))
    tk.Label(row, text="🛡 " + tr("The detection keeps running - an alarm stops the panorama at once"), bg=bg, fg=mut,
             font=("DejaVu Sans", 9), wraplength=360, justify="left").pack(side="left", fill="x", expand=True)
    tk.Button(row, text="✋ " + tr("Cancel"), command=_pnr_window_cancel).pack(side="right")
    tk.Button(row, text="× " + tr("Close"), command=lambda: w.destroy()).pack(side="right", padx=(0, 6))
    st = {"seq": None, "imgs": {}, "drawn": set(), "cells": {}, "cur": None}

    def build(g):
        cv.delete("all"); st["imgs"].clear(); st["drawn"].clear(); st["cells"].clear()
        R, mx = len(g["rows"]), max(g["rows"])
        ch = max(16, min(64, int(CW / mx * 0.56)))
        cv.configure(height=R * (ch + 2))
        for i, rc in enumerate(g["cells"]):
            if not rc:
                continue
            n = g["rows"][rc[0]]; cw = CW / float(n)
            x0, y0 = int(rc[1] * cw) + 1, rc[0] * (ch + 2)
            box = (x0, y0, int((rc[1] + 1) * cw) - 1, y0 + ch)
            rid = cv.create_rectangle(*box, fill=col.get("panel", "#222"), outline=mut, dash=(2, 2))
            st["cells"][i] = (box, rid)

    def fill(i, b):
        box, rid = st["cells"][i]
        cw, ch = box[2] - box[0], box[3] - box[1]
        try:
            import io as _io
            im = Image.open(_io.BytesIO(b)).convert("RGB")
            k = max(cw / float(im.width), ch / float(im.height))           # «cover» like the web
            im = im.resize((max(1, int(im.width * k + 0.5)), max(1, int(im.height * k + 0.5))))
            l_, t_ = (im.width - cw) // 2, (im.height - ch) // 2
            ph = ImageTk.PhotoImage(im.crop((l_, t_, l_ + cw, t_ + ch)))
            st["imgs"][i] = ph
            cv.create_image(box[0], box[1], image=ph, anchor="nw")
        except Exception:                                 # no PIL: a coloured field
            cv.create_rectangle(*box, fill=col.get("grn", "#3fb950"), outline="")
        cv.itemconfigure(rid, dash=(), outline="")

    def tick():
        try:
            if not w.winfo_exists():
                return
        except Exception:
            return
        if not PNR["busy"]:
            try:
                w.destroy()
            except Exception:
                pass
            return
        S = pnr_mosaic({"elapsed": round(time.time() - PNR["t0"], 1)})
        g = S.get("grid")
        ph = {"join": "Joining the pictures", "save": "Saving"}.get(PNR["phase"], "Turning and taking pictures")
        lab.configure(text="📸 " + tr(ph) + (f" · {PNR['step']} / {PNR['n']}" if PNR["phase"] in ("move", "shot") else ""))
        info.configure(text=f"🧩 {tr('Coverage')} {S.get('cover', 0)} %    ⏱ {S['elapsed']:.0f} s · {tr('left: about')} {S.get('rest', 0)} s")
        if g:
            if st["seq"] != PNR["seq"]:
                st["seq"] = PNR["seq"]; build(g)
            th = PNR.get("thumbs") or {}
            for i in g["done"]:
                if i not in st["drawn"] and i in st["cells"] and th.get(i):
                    st["drawn"].add(i); fill(i, th[i])
            cur = g.get("cur", -1)
            if st["cur"] is not None:
                cv.delete(st["cur"]); st["cur"] = None
            if cur in st["cells"]:
                st["cur"] = cv.create_rectangle(*st["cells"][cur][0], outline=col.get("acc", "#2f81f7"), width=3)
        w.after(1000, tick)
    tick()
    return w


# ---- manual (HELP_PAGE de / en, HELP_X fr / it / rm): section «Die Live-Seite» -----------------------------------------------
HELP_PNR = {
    "de": '<p id="pnr-help"><b>📸 Panorama / 360°-Foto:</b> der Knopf 📸 neben 📷 Foto auf dem Live-Reiter (auch im Fenster). Wählen: '
          '<i>Breites Panorama</i> (<i>Breite</i> 90° · 180° · 270° · rundum und <i>Höhe</i> 1 · 2 · 3 Reihen, ab Werk 180° · 2 Reihen; die Mitte ist dort, '
          'wo der Kopf gerade hinschaut; nie über die Schwenk- / Neige-Grenze hinaus – dann ein Hinweis «Hier nur … breit»; die letzte Wahl bleibt '
          'gemerkt; darunter stehen Seitenverhältnis, z. B. «≈ 2.4 : 1», und die geschätzte Zeit; <i>Zusammensetzen</i>: «Automatisch» (ab Werk: '
          'bei «Hoch» bis 9 Bilder mit Bildabgleich, sonst aus den Kopf-Winkeln), «Immer Stitcher» (Bildabgleich bei jeder Qualität; mit vielen Bildern '
          'kann das mehrere Minuten dauern – Hinweis mit Zeit; scheitert er, setzt MoveEye aus den Kopf-Winkeln zusammen) oder «Immer eigene '
          'Projektion» (aus den Kopf-Winkeln, mit Feinkorrektur aus den Überlappungen); das 360°-Kugelfoto immer aus den Kopf-Winkeln) oder <i>360°-Kugelfoto</i> (mehrere Reihen, '
          'Handy und Facebook zeigen es als 360°-Bild), dazu <i>Schnell</i> (~20 s, Vorschau-Qualität) oder <i>Hoch</i> (~1–2 Min., volle '
          'Kameraauflösung, mehr Bilder). Der Kopf fährt in Schritten rundum, wartet jedes Mal kurz und setzt die Bilder nahtlos zusammen; '
          'Fortschritt und «Abbrechen» im Fenster, danach die Vorschau und «Im Rucksack ansehen» (Digitaler Rucksack, Ordner «📸 Panorama», '
          'mit Datum). Wie weit es geht, hängt vom Servo ab (MG90S 180°, FT90M 280°) und von der Schwenk-Grenze; was der Kopf nicht sieht '
          '(z. B. senkrecht nach unten), bleibt dunkel. Nachts mit Infrarot, das Bild wird grau. Die Erkennung läuft weiter: ein Alarm bricht '
          'das Panorama sofort ab, der Kopf gehört dann dem Alarm. Wer Fotos machen darf, darf auch das Panorama (Recht «Schutz»). '
          'Im Simulator gleich. «Hoch» nimmt bei ausgeschaltetem Schutz Standbilder in voller Sensor-Auflösung, sonst das volle Kamerabild. '
          '📸 steht immer gleich neben 📷 (ausblenden: ◫ Ansicht → ✏️ Bearbeiten → ✕). Jedes Panorama steht auch im <i>Verlauf › Aufnahmen</i> '
          '(Art «📸 Panorama» / «🌐 360°»; die Karte zeigt die Mitte). Antippen und «⛶ Vollbild»: wischen dreht (360° auch hoch / runter), zwei '
          'Finger oder Mausrad zoomen, × schliesst – auch im Rucksack (Filter «📸 Panorama» / «🌐 360°»). Unten im 360°-Bild verlängert MoveEye '
          'die unterste Reihe weich nach unten, darauf ein kleines rundes Abzeichen mit Logo und Datum; den Ort zeigt es nur mit dem Schalter '
          '<i>Einstellungen › Aufnahme › «360°-Foto: Ort im runden Abzeichen»</i> (ab Werk aus). <b>Zeitraffer aus Panoramas:</b> '
          '<i>Einstellungen › Zeitraffer › Bildart</i> «📸 Panorama» oder «🌐 360°» – im eingestellten Abstand (mindestens alle 5 Min., '
          'Servo-Verschleiss) je ein Panorama «Schnell»; daraus das Video wie gewohnt («Video erstellen» und jede Nacht automatisch), '
          '360° als 360°-Video, das Handy, YouTube und Facebook drehbar zeigen; im Verlauf und im Rucksack. Breite Panoramas im Zeitraffer: mit der '
          'gemerkten Breite / Höhe, immer von der Mitte des Schwenkbereichs aus; ein Bild anderer Grösse wird mit schwarzen Rändern eingepasst, nie verzerrt. Ein Alarm geht immer vor. <b>Während der Aufnahme</b> zeigt das Fenster ein Mosaik: jedes Feld füllt sich mit dem kleinen Bild, das aktuelle ist hervorgehoben; darüber «Abdeckung» in % und «noch ca. … s» (laufend aus der bisherigen Zeit pro Bild nachgerechnet). Schliessen und wieder öffnen zeigt sofort alle bisherigen Felder; die kleinen Bilder liegen nur im Speicher und sind nach dem Ende weg. <b>📱 Handy bewegen</b> im Vollbild (Rucksack, Verlauf, auch 360°-Zeitraffer-Video): antippen, dann folgt die Ansicht dem Handy in der Luft (breites Panorama: nur links / rechts), der Finger verschiebt zusätzlich; nochmals antippen = aus. Geht nur über den verschlüsselten Zugang (Tailscale / https); das iPhone fragt beim ersten Mal nach der Erlaubnis.</p>',
    "en": '<p id="pnr-help"><b>📸 Panorama / 360° photo:</b> the button 📸 next to 📷 Photo on the live tab (also in the window). Choose '
          '<i>wide panorama</i> (<i>width</i> 90° · 180° · 270° · all round and <i>height</i> 1 · 2 · 3 rows, by default 180° · 2 rows; the middle is '
          'where the head looks now; never past the pan / tilt limit – then a hint «Only … wide here»; the last choice is kept; below it the '
          'aspect ratio, e.g. «≈ 2.4 : 1», and the estimated time; <i>Joining</i>: «Automatic» (default: with «High» up to 9 pictures by image '
          'matching, else from the head angles), «Always stitcher» (image matching at any quality; with many pictures it can take several '
          'minutes – a hint with the time; if it fails, MoveEye joins from the head angles) or «Always own projection» (from the head angles, '
          'fine-corrected from the overlaps); the 360° photo always from the head angles) or <i>360° photo</i> (several rows, phones and Facebook show it '
          'as a 360° picture), and <i>fast</i> (~20 s, preview quality) or <i>high</i> (~1–2 min, full camera resolution, more pictures). '
          'The head turns round step by step, waits a moment each time and joins the pictures seamlessly; progress and «Cancel» in the '
          'window, then the preview and «Show in the digital backpack» (folder «📸 Panorama», with the date). How far it goes depends on the '
          'servo (MG90S 180°, FT90M 280°) and on the pan limit; what the head cannot see (e.g. straight down) stays dark. At night with '
          'infrared, the picture is grey. The detection keeps running: an alarm stops the panorama at once and the head belongs to the alarm. '
          'Whoever may take photos may take a panorama (right «Protection»). The same in the simulator. «High» takes full-sensor stills when '
          'the protection is off, else the full camera picture. 📸 always stands next to 📷 (hide it: ◫ View → ✏️ Edit → ✕). Every panorama '
          'is also in <i>History › Recordings</i> (type «📸 Panorama» / «🌐 360°»; the card shows the middle). Tap it and «⛶ Full screen»: swipe '
          'to turn (360° also up / down), two fingers or the wheel zoom, × closes – also in the backpack (filter «📸 Panorama» / «🌐 360°»). At '
          'the bottom of a 360° photo MoveEye stretches the lowest row softly down, with a small round badge (logo and date); the place only '
          'with <i>Settings › Recording › «360° photo: the place in the round badge»</i> (off by default). <b>Timelapse of panoramas:</b> '
          '<i>Settings › Timelapse › Picture kind</i> «📸 Panorama» or «🌐 360°» – one fast panorama per interval (at least 5 min, servo '
          'wear); the video as usual («Create video» and every night), 360° as a 360° video that phones, YouTube and Facebook can turn; in '
          'the history and the backpack. Wide panoramas in the timelapse: with the kept width / height, always from the middle of the pan range; '
          'a picture of another size is fitted in with black bars, never stretched. An alarm always comes first. <b>While it runs</b> the window shows a mosaic: every field fills with its small picture, the current one is highlighted; above it «Coverage» in % and the time left (recomputed from the time per picture so far). Closing and opening it again shows all fields at once; the small pictures are only kept in memory and are gone at the end. <b>📱 Move the phone</b> in full screen (backpack, history, also the 360° timelapse video): tap it and the view follows the phone in the air (wide panorama: only left / right), the finger moves in addition; tap again = off. Only over the encrypted access (Tailscale / https); the iPhone asks for permission the first time.</p>',
    "fr": '<p id="pnr-help"><b>📸 Panorama / photo 360° :</b> le bouton 📸 à côté de 📷 Photo dans l’onglet Live (aussi dans la fenêtre). '
          'Choisir <i>panorama large</i> (largeur 90° · 180° · 270° · tout autour, hauteur 1 · 2 · 3 rangées, d’usine 180° · 2 rangées ; le milieu = '
          'là où la tête regarde ; jamais au-delà des limites, sinon une remarque ; le dernier choix est gardé ; dessous le format et le temps ; '
          '<i>Assemblage</i> : «Automatique», «Toujours le stitcher» (avec beaucoup d’images plusieurs minutes possibles ; en cas d’échec la '
          'propre projection) ou «Toujours la propre projection» ; la photo 360° toujours par la propre projection) ou <i>photo 360°</i> (plusieurs rangées, affichée en 360° sur le téléphone et Facebook), '
          'et <i>rapide</i> (~20 s, qualité aperçu) ou <i>haute</i> (~1–2 min, pleine résolution, plus d’images). La tête tourne pas à pas et '
          'assemble les images ; progression et «Annuler» dans la fenêtre, puis l’aperçu et «Voir dans le sac à dos» (dossier «📸 Panorama»). '
          'La portée dépend du servo (MG90S 180°, FT90M 280°) et de la limite de rotation ; ce que la tête ne voit pas reste sombre. La nuit '
          'avec infrarouge, l’image est grise. La détection continue : une alarme arrête le panorama aussitôt. Même droit que pour les photos. Aussi dans <i>Historique › Enregistrements</i> (type «📸 Panorama» / «🌐 360°») et «⛶ Plein écran». Timelapse : <i>Réglages › Timelapse › Type d’image</i> (au plus toutes les 5 min), vidéo 360° lisible sur téléphone, YouTube et Facebook. En bas de la photo 360° un petit badge rond (logo, date; le lieu seulement si activé). <b>Pendant la prise</b>, la fenêtre montre une mosaïque (chaque case se remplit avec sa petite image), la «Couverture» en % et le temps restant recalculé. <b>📱 Bouger le téléphone</b> en plein écran : la vue suit le téléphone (panorama large : gauche / droite seulement), le doigt déplace en plus ; seulement par l’accès chiffré (Tailscale / https).</p>',
    "it": '<p id="pnr-help"><b>📸 Panorama / foto 360°:</b> il pulsante 📸 accanto a 📷 Foto nella scheda Live (anche nella finestra). '
          'Scegliere <i>panorama largo</i> (larghezza 90° · 180° · 270° · tutto intorno, altezza 1 · 2 · 3 file, di fabbrica 180° · 2 file; il centro = '
          'dove guarda la testa; mai oltre i limiti, altrimenti un avviso; l’ultima scelta resta memorizzata; sotto le proporzioni e il tempo; '
          '<i>Unione</i>: «Automatico», «Sempre lo stitcher» (con molte immagini possibili diversi minuti; se fallisce, la propria proiezione) '
          'o «Sempre la propria proiezione»; la foto 360° sempre con la propria proiezione) o <i>foto 360°</i> (più file, mostrata a 360° su telefono e Facebook), e <i>veloce</i> '
          '(~20 s, qualità anteprima) o <i>alta</i> (~1–2 min, piena risoluzione, più immagini). La testa gira a passi e unisce le immagini; '
          'avanzamento e «Annulla» nella finestra, poi l’anteprima e «Vedi nello zaino» (cartella «📸 Panorama»). La portata dipende dal servo '
          '(MG90S 180°, FT90M 280°) e dal limite di rotazione; ciò che la testa non vede resta scuro. Di notte con infrarosso, l’immagine è '
          'grigia. Il rilevamento continua: un allarme interrompe subito il panorama. Stesso diritto delle foto. Anche in <i>Cronologia › Registrazioni</i> (tipo «📸 Panorama» / «🌐 360°») e «⛶ Schermo intero». Timelapse: <i>Impostazioni › Timelapse › Tipo d’immagine</i> (al massimo ogni 5 min), video 360° visibile su telefono, YouTube e Facebook. In basso nella foto 360° un piccolo distintivo rotondo (logo, data; il luogo solo se attivato). <b>Durante la ripresa</b> la finestra mostra un mosaico (ogni casella si riempie con la sua piccola immagine), la «Copertura» in % e il tempo restante ricalcolato. <b>📱 Muovi il telefono</b> a schermo intero: la vista segue il telefono (panorama largo: solo sinistra / destra), il dito sposta in più; solo tramite l’accesso cifrato (Tailscale / https).</p>',
    "rm": '<p id="pnr-help"><b>📸 Panorama / foto 360°:</b> il buttun 📸 sper 📷 Foto en il register Live (er en la fanestra). Tscherner '
          '<i>panorama lad</i> (ladezza 90° · 180° · 270° · enturn, autezza 1 · 2 · 3 rangadas, da fabrica 180° · 2 rangadas; il mez = nua ch’il '
          'chau guarda; mai sur ils cunfins ora, uschiglio in avis; l’ultima tscherna resta memorisada; sutvart la proporziun ed il temp; '
          '<i>Cumposiziun</i>: «Automatic», «Adina il stitcher» (cun blers maletgs pliras minutas pussaivlas; sch’el na reussescha betg, '
          'l’atgna projecziun) u «Adina l’atgna projecziun»; la foto 360° adina cun l’atgna projecziun) u <i>foto 360°</i> (pliras rangadas, mussada en 360° sin il telefonin e Facebook), e <i>svelt</i> '
          '(~20 s, qualitad da prevista) u <i>auta</i> (~1–2 min, plaina resoluziun, dapli maletgs). Il chau gira pass per pass e metta '
          'ensemen ils maletgs; progress ed «Interrumper» en la fanestra, lura la prevista e «Guardar en il satgados» (ordinatur «📸 Panorama»). '
          'La tschertgira dependa dal servo (MG90S 180°, FT90M 280°) e dal cunfin da rotaziun; tge ch’il chau na vesa betg resta stgir. La '
          'notg cun infracotschen, il maletg è grisch. L’identificaziun cuntinuescha: in alarm interrumpa immediatamain il panorama. Er en <i>Cronologia › Registraziuns</i> (gener «📸 Panorama» / «🌐 360°») e «⛶ Maletg entir». Timelapse: <i>Parameters › Timelapse › Gener da maletg</i> (al pli mintga 5 min), video 360° visibel sin telefonin, YouTube e Facebook. Giusut en la foto 360° ina pitschna insigna radunda (logo, data; il lieu mo sch’activà). <b>Durant la registraziun</b> mussa la fanestra in mosaic (mintga champ vegn emplenì cun ses pitschen maletg), la «Cuvrida» en % ed il temp restant recalculà. <b>📱 Mover il telefonin</b> en il maletg entir: la vista suonda il telefonin (panorama lad: mo sanester / dretg), il det sposta ultra da quai; mo sur l’access criptà (Tailscale / https).</p>',
}


def _help_pnr(doc, lang):
    if 'id="pnr-help"' in doc:
        return doc
    i = doc.find('<section id="live"')
    if i < 0:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_PNR[lang] + doc[j:] if j >= 0 else doc


_hp_en_pnr = HELP_PAGE.find('<div lang="en">')
if _hp_en_pnr > 0:
    HELP_PAGE = _help_pnr(HELP_PAGE[:_hp_en_pnr], "de") + _help_pnr(HELP_PAGE[_hp_en_pnr:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_pnr(HELP_X[_L], _L)


# ---- self-test -------------------------------------------------------------------------------------------------------------------
def pnr_selftest():
    import copy
    keep = {k: copy.deepcopy(CFG.get(k)) for k in ("pan_limit", "tilt_limit", "pan_servo_type", "pan_servo_deg", "sim_on", "tilt", "pan",
                                                    "pano_width", "pano_rows")}
    try:
        CFG.update(sim_on=False, tilt=50.0)
        g180 = dict(hf=66.0, vf=41.0, hp=90.0, ht=90.0, pan=90.0, tilt=60.0, wrap=False)
        g280 = dict(g180, hp=140.0, pan=140.0)
        g360 = dict(g180, hp=180.0, pan=180.0, wrap=True)
        for g_, cov in ((g180, 246.0), (g280, 346.0), (g360, 360.0)):
            for q in PNR_QUALITY:
                p = pnr_plan("wide", q, 50.0, g_, width=360, rows=1, pan_now=50.0)      # «rundum», 1 row = the old wide panorama
                az = sorted(x[2] for x in p["pos"])
                gaps = [b - a for a, b in zip(az, az[1:])] + ([az[0] + 360 - az[-1]] if g_["wrap"] else [])
                need = g_["hf"] * (1.0 - p["ov"]) + 1e-6
                assert all(x <= need for x in gaps), f"overlap {q} {g_['pan']}: {gaps}"
                assert abs(p["cover_a"] - cov) < 1.0 and all(0.0 <= x[0] <= 100.0 for x in p["pos"]), "reach"
                assert min(az) >= -g_["pan"] - 1e-6 and max(az) <= g_["pan"] + 1e-6, "within the pan limit"
            s = pnr_plan("sphere", "high", None, g_)
            els = sorted({x[3] for x in s["pos"]})
            assert els[0] == -60.0 and els[-1] == 60.0 and s["rows"] >= 5 and s["n"] <= PNR_MAX_SHOTS, f"rows {els}"
        assert pnr_plan("sphere", "fast", None, g180)["n"] < pnr_plan("sphere", "high", None, g180)["n"], "high = more pictures"
        # 20.12.2026: width x height of the wide panorama, the middle = where the head looks, never past the limits
        for wd in PNR_WIDTHS:
            for r in PNR_ROWS:
                p = pnr_plan("wide", "fast", 50.0, g360, width=wd, rows=r, pan_now=50.0)
                assert abs(p["cover_a"] - wd) < 1.0 and p["rows"] == r and not p["lim_a"] and not p["lim_r"], f"{wd}° x {r}: {p['cover_a']} {p['rows']}"
                az = [x[2] for x in p["pos"]]
                assert wd >= 360 or abs((min(az) + max(az)) / 2.0) < 0.5, "the middle"
        p = pnr_plan("wide", "fast", 50.0, g180, width=180, rows=2, pan_now=80.0)      # head at +54°: right side cut at the pan limit
        assert p["lim_a"] and max(x[2] for x in p["pos"]) <= 90.0 + 1e-6 and abs(min(x[2] for x in p["pos"]) + 3.0) < 0.5, "pan limit"
        p = pnr_plan("wide", "fast", 100.0, g180, width=180, rows=3)                     # head looks up to the tilt limit: the band moves in
        assert abs(max(x[3] for x in p["pos"]) - 60.0) < 1e-6 and p["rows"] == 3 and not p["lim_r"], "tilt limit"
        p = pnr_plan("wide", "fast", 50.0, dict(g180, tilt=10.0), width=180, rows=3)     # a small tilt range: fewer rows + hint
        assert p["rows"] == 1 and p["lim_r"] and max(abs(x[3]) for x in p["pos"]) <= 10.0, "fewer rows"
        assert pnr_plan("wide", "fast", 50.0, g180, width=180, rows=2)["ratio"] < pnr_plan("wide", "fast", 50.0, g180, width=180, rows=1)["ratio"], "2 rows = higher"
        assert pnr_ratio_txt(3.04) == "≈ 3 : 1" and pnr_ratio_txt(0.8) == "≈ 1 : 1.2", "aspect ratio text"
        # 20.12.2026 20:18: «Zusammensetzen» – Automatisch = as before (stitcher only «Hoch» up to 9 pictures), 360° always own projection
        assert pnr_join_method("wide", "high", 8, "auto") == "stitch" and pnr_join_method("wide", "high", 12, "auto") == "angles" \
            and pnr_join_method("wide", "fast", 4, "auto") == "angles" and pnr_join_method("wide", "fast", 20, "stitch") == "stitch" \
            and pnr_join_method("wide", "high", 4, "angles") == "angles" and pnr_join_method("sphere", "high", 8, "stitch") == "angles", "joining"
        p = pnr_plan("wide", "fast", 50.0, g180, width=270, rows=3, join="stitch")
        assert p["slow"] and p["eta_j"]["stitch"] > p["eta_j"]["angles"] and not pnr_plan("wide", "fast", 50.0, g180, width=90, rows=1, join="stitch")["slow"], "slow hint"
        # joining from the angles: rendered views of a known world -> the world again
        world = _pnr_test_world()
        p = pnr_plan("sphere", "fast", None, g360)
        shots = [{"img": pnr_render_view(world, a, e, 66.0, 41.0, (480, 270)), "az": a, "el": e, "hf": 66.0, "vf": 41.0, "wrap": True}
                 for _pp, _tt, a, e in p["pos"]]
        out, cov, gg = pnr_project(shots, "equi", "fast", "sphere")
        assert out.shape[1] == 2 * out.shape[0], "2:1"
        ref = cv2.resize(world, (out.shape[1], out.shape[0]))
        band = slice(int(out.shape[0] * 0.25), int(out.shape[0] * 0.75))
        d = float(np.mean(np.abs(out[band].astype(np.int16) - ref[band].astype(np.int16))))
        assert d < 22.0, f"360° from the angles fits the world ({d:.1f})"
        H_ = out.shape[0]
        assert int(cov[-1].max()) == 0, "the bottom row is not seen (the head does not look straight down)"
        out = pnr_nadir(out, cov, date_txt="19.12.2026", place="")
        assert float(out[int(H_ * 0.93), :].mean()) > 20.0, "variant 4: the bottom is filled (stretched + blurred), not black"
        jpg = pnr_gpano_jpeg(out, 80, True)
        gp = pnr_gpano_read(jpg)
        assert gp.get("ProjectionType") == "equirectangular" and gp.get("FullPanoWidthPixels") == str(out.shape[1]), "GPano XMP"
        assert cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) is not None, "JPEG still readable"
        # the 360° timelapse video: Spherical V1 into an MP4 (moov at the end and at the front)
        tmpd = tempfile.mkdtemp(prefix="pnr_st_")
        try:
            vp = os.path.join(tmpd, "v.mp4")
            vw = cv2.VideoWriter(vp, cv2.VideoWriter_fourcc(*"mp4v"), 5, (128, 64))
            for _i in range(4):
                vw.write(np.full((64, 128, 3), 40 * _i, np.uint8))
            vw.release()
            if os.path.getsize(vp) > 100:
                assert not pnr_mp4_spherical_read(vp) and pnr_mp4_spherical(vp) and pnr_mp4_spherical_read(vp), "Spherical V1 written"
                cap = cv2.VideoCapture(vp); okv, _f = cap.read(); cap.release()
                assert okv, "the video still plays after the metadata"
        finally:
            shutil.rmtree(tmpd, ignore_errors=True)
        assert rec_pano_kind("pano_20261219_221500.jpg") == "wide" and rec_pano_kind("timelapse/tlv_360_20261219_auto.mp4") == "sphere" \
            and rec_pano_kind("photo_20261219_221500.jpg") == "", "kinds in the history"
        assert [c for c, _l in text_choice_pairs("timelapse_kind")] == ["photo", "pano", "sphere"], "timelapse picture kind"
        # alarm: a new one counts, an old one not
        mk = pnr_alarm_mark()
        assert pnr_alarm(mk) == "", "no alarm"
        PNR_TEST["alarm"] = True
        assert pnr_alarm(mk), "alarm seen"
        PNR_TEST["alarm"] = False
        assert _ra_639zzzzzzzzzzzzzf("kid", "/api/pano", "POST", {}) is False and _ra_639zzzzzzzzzzzzzf("family", "/api/pano", "POST", {}) is True
        assert _ra_639zzzzzzzzzzzzzf("view", "/api/pano", "GET", {}) is False and _ra_639zzzzzzzzzzzzzf("kid", "/x", "GET", {}) is ROLE_NEXT
        # 5.12.0: the mosaic raster (rows top first, columns by azimuth), coverage, rights of the thumb route
        gr = pnr_grid(pnr_plan("sphere", "fast", None, g360)["pos"])
        assert len(gr["rows"]) >= 3 and all(c for c in gr["cells"]) and sum(gr["rows"]) == len(gr["cells"]), "mosaic raster"
        assert pnr_cover(gr, []) == 0 and pnr_cover(gr, list(range(len(gr["cells"])))) == 100, "coverage 0 / 100 %"
        assert _ra_639zzzzzzzzzzzzzf("kid", "/api/pano/thumb/0.jpg", "GET", {}) is False and \
            _ra_639zzzzzzzzzzzzzf("family", "/api/pano/thumb/0.jpg", "GET", {}) is True, "thumb rights like /api/pano"
        assert all(k in DE for k in ("Coverage", "left: about")) and all(TRX.get(L_, {}).get("Coverage") for L_ in ("fr", "it", "rm")), "texts"
        assert "id: \"pano\"" in WEB_PAGE and 'id="pnr-help"' in HELP_PAGE and all(k in DE for k in _HX_PNR), "page, manual, texts"
    finally:
        PNR_TEST["alarm"] = False
        CFG.update(keep)
    return "plan 180° / 280° / 360°, width x rows, 360° from the angles, GPano XMP, alarm, rights, texts, mosaic raster"


SELFTEST_EXTRA.append(("Panorama / 360° photo (639zzzzzzzzzzzzzf)", pnr_selftest))
'''
zd_exec(PNR_PY and "\n" * 109 + PNR_PY, "639zzzzzzzzzzzzzf_panorama.py")   # same line numbers as this file
