#@ MoveEye – Teil 639wd: Gehäuse v6 BETA (ungetestet) in «Bauen» (/build, 639w): Auswahl «5.4 (Standard) · v6 Beta» oben, eigenes 3D-Modell (Teile antippen, Explosion, durchsichtig, Innenleben, Montage-Schritt leuchtet), Teile, Einkauf, Drucken und Montage aus 639vd; Druckdaten als EIN Beta-ZIP (Release-Asset, Grösse + SHA-256 fest in der signierten Hauptdatei), auch einzeln aus dem geprüften ZIP. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: gehaeuse, programm
#@ Einstieg: _geh_page_v6() (v6 in «Bauen»), geh6_state(), geh6_download(), geh6_pakete(), geh6_kopf(), _639wd_routes() (/api/v6beta, /build/v6beta…;
#@   in ROUTE_HOOKS); weitere Linien (v7 Beta, 639wg) über GEH6_LINIEN, im Browser g6Line / line6; Programmtext in der ZIP (GEH6_PY, zd_exec)
#@ Überschreibt: geh_page (639wc)
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_haube_test.gd, werkzeuge/werkstatt_haube_test.py, werkzeuge/werkstatt_kopf_test.py, werkzeuge/werkstatt_klebehalter_test.gd,
#@   werkzeuge/werkstatt_klebehalter_test.py, werkzeuge/werkstatt_mehrfach_test.gd, werkzeuge/werkstatt_mehrfach_test.py,
#@   werkzeuge/werkstatt_solo_test.gd, werkzeuge/werkstatt_solo_test.py, werkzeuge/werkstatt_v6_test.gd, werkzeuge/werkstatt_v6_test.py,
#@   werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_klappen_test.py, werkzeuge/werkstatt_klappen_test.gd, geh6_selftest, werkzeuge/lange_seiten_klappen_test.py
#@ Entscheide: v6 vor dem Druck in der Werkstatt ansehen (Besitzer 01.12.2026); v6 Standard (07.12.2026); eine Einkaufsliste pro Paket,
#@   nur v6 angeboten (08.12.2026); Haube und Halterung einzeln (09.12.2026); mehrere Teile anwählen (10.12.2026); Kopf bewegen wie im Sim
#@   (Schieber Schwenken / Neigen, Rot bei Anstossen, Grundstellung; 13.12.2026 «Möchte, dass das alles nachgezogen wird»); v7 Beta als weitere Linie
#@   daneben, v6 bleibt Standard (14.12.2026 19:16, Fragebogen 21:44); Knopf «Regenhaube» (42, 45, Gummiband) für v7 Beta-2, höchstens eine
#@   Haube aufs Mal (15.12.2026 08:45 / 09:16)
#@   Bereiche einklappbar (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:40; Baustein wkFold in 639wa)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (01.12.2026, «mw-werkstatt-v6-beta»): das neue Gehäuse v6 vor dem Druck in der Werkstatt ansehen und die
# Druckdaten laden; Gehäuse 5.4 bleibt der Standard und unverändert (bau.json, 639v, 639vb, Gehäuse-Spur 5.4.0), v6 erscheint
# daneben als «Gehäuse v6 (Beta – ungetestet)» mit dem Hinweis zum Nachmessen. Dieselben Daten zeigt der Simulator
# (simulator3d/inhalte/gehaeuse/v6_beta.json, werkstatt_v6.gd) – gleiche Auswahl, gleiche Reiter.
#   * Auswahl: «5.4 (Standard)» ab Werk; die Wahl merkt nur dieser Browser (localStorage «mwbau-geh»), «Mein Bau» bleibt 5.x.
#   * mw-v6standard (Besitzer 07.12.2026, VORBEREITET): steht in bau.json «gehaeuse_standard» id «v6» (GEH_BAU, 639v), ist v6 ab Werk
#     gewählt und heisst «v6 (Standard)», 5.4 «5.4 (ältere Version)»; eine früher gemerkte Wahl 5.4 wird EINMAL auf v6 umgestellt
#     (F7, Besitzer 08.12.2026; localStorage «mwbau-geh-v6std»), danach gilt eine neue Wahl 5.4 wieder. Ohne den Block
#     (bau.json 5.x) bleibt alles wie oben – der Wechsel steht nur in den Daten.
#   * /build/gehaeuse_v6_beta.glb: das vereinfachte Modell, erst geladen, wenn v6 gewählt ist. NICHT in der Zusatz-ZIP (Ablage):
#     im Repository die Datei in simulator3d/inhalte/gehaeuse/, sonst einmal vom Release (GEH6_GLB: Grösse + SHA-256), Cache.
#   * /build/v6beta.zip: das Beta-ZIP. MoveEye holt es beim ersten Mal selbst von GitHub (GEH6_SRC, Release «geh6-beta-N»),
#     mit Fortsetzen und GENAU der Grösse + SHA-256 aus GEH6_PIN (639vd, ausserhalb der Zusatz-ZIP – die Signatur der
#     Hauptdatei bürgt dafür); eine andere Datei wird verworfen. Ablage ~/.config/motionwatch/druck_cache/v6beta/.
#   * /build/v6beta/datei/<pfad>: eine Datei aus dem geprüften ZIP (STL, Platte 3MF, Anleitung) – nur Namen aus 639vd.
#   * /api/v6beta: Zustand (liegt da / lädt / Fehler) für die Seite.
#   * Offline-Datei (werkzeuge/werkstatt_html.py): ohne v6 (das Modell ist dort nicht drin) – die Auswahl fehlt dann.
# Hier (nach 639wc) weil geh_page, GEH_PAGE, GEH_3D_JS, geh_cache_dir, smalltv_routes vorher kommen; bio_fetch (639zzd) und
# piper_check_file (639zzb) werden erst beim Laden gebraucht.
# ----------------------------------------------------------------------------
VIEW_GET = VIEW_GET + ("/api/v6beta",)                    # every user may see the state (the download itself: /build/…)

# Programmtext in der ZIP (Hauptdatei kleiner; Muster 639wc): ab Zeile 37 steht der Teil in EINEM Literal GEH6_PY - bauen.py
# legt es in die Zusatz-ZIP (über ZD_SHA256 mit signiert), zd_exec führt es hier aus (Zeilennummern wie in dieser Datei).
# Keine Start-, Schutz-, Alarm-, Update- oder Reparatur-Funktion: ohne ZIP fehlt der Teil einfach.



GEH6_PY = r'''
GEH6_TX = {   # English key: (de, fr, it, rm)
    "5.4 (standard)": ("5.4 (Standard)", "5.4 (standard)", "5.4 (standard)", "5.4 (standard)"),
    "v6 beta (untested)": ("v6 Beta (ungetestet)", "v6 bêta (non testé)", "v6 beta (non testata)", "v6 beta (betg testada)"),
    "v6 (standard)": ("v6 (Standard)", "v6 (standard)", "v6 (standard)", "v6 (standard)"),
    "5.4 (older version)": ("5.4 (ältere Version)", "5.4 (version précédente)", "5.4 (versione precedente)", "5.4 (versiun pli veglia)"),
    "Print files v6": ("Druckdateien v6", "Fichiers d'impression v6", "File di stampa v6", "Datotecas da stampa v6"),
    "All print data v6 (ZIP, %s MB)": ("Alle Druckdaten v6 (ZIP, %s MB)", "Toutes les données d'impression v6 (ZIP, %s Mo)",
                                       "Tutti i dati di stampa v6 (ZIP, %s MB)", "Tut las datas da stampa v6 (ZIP, %s MB)"),
    "Shopping v6 (case parts; electronics as 5.4)": ("Einkauf v6 (Gehäuseteile; Elektronik wie 5.4)", "Achats v6 (pièces du boîtier ; électronique comme 5.4)",
                                                     "Acquisti v6 (parti della custodia; elettronica come 5.4)", "Cumpras v6 (parts da la chascha; electronica sco 5.4)"),
    "Assembly v6 – short": ("Montage v6 – kurz", "Montage v6 – court", "Montaggio v6 – breve", "Muntascha v6 – curt"),
    "Print parts v6": ("Druckteile v6", "Pièces imprimées v6", "Pezzi stampati v6", "Parts stampadas v6"),
    "Shopping v6 – everything for one device": ("Einkauf v6 – alles für ein Gerät", "Achats v6 – tout pour un appareil", "Acquisti v6 – tutto per un apparecchio",
                                                "Cumpras v6 – tut per in apparat"),
    "Optional (not in the total)": ("Optional (nicht in der Summe)", "En option (hors total)", "Opzionale (non nel totale)", "Opziunal (betg en il total)"),
    "Case v6": ("Gehäuse v6", "Boîtier v6", "Custodia v6", "Chascha v6"),
    "not printed yet": ("noch nicht gedruckt", "pas encore imprimé", "non ancora stampata", "anc betg stampà"),
    "Measure before printing": ("Vor dem Druck nachmessen", "Mesurer avant d'imprimer", "Misurare prima di stampare", "Mesirar avant che stampar"),
    "Print files v6 beta": ("Druckdateien v6 Beta", "Fichiers d'impression v6 bêta", "File di stampa v6 beta", "Datotecas da stampa v6 beta"),
    "All print data v6 beta (ZIP, %s MB)": ("Alle Druckdaten v6 Beta (ZIP, %s MB)", "Toutes les données d'impression v6 bêta (ZIP, %s Mo)",
                                            "Tutti i dati di stampa v6 beta (ZIP, %s MB)", "Tut las datas da stampa v6 beta (ZIP, %s MB)"),
    "On this MoveEye – checksum checked (SHA-256).": ("Liegt auf diesem MoveEye – Prüfsumme geprüft (SHA-256).", "Sur ce MoveEye – somme de contrôle vérifiée (SHA-256).",
                                                      "Su questo MoveEye – checksum verificato (SHA-256).", "Sin quest MoveEye – summa da controlla verifitgada (SHA-256)."),
    "The first time MoveEye fetches the ZIP from GitHub (%s MB) and checks it (SHA-256) – only exactly this file is accepted.": (
        "Beim ersten Mal holt MoveEye das ZIP von GitHub (%s MB) und prüft es (SHA-256) – nur genau diese Datei wird angenommen.",
        "La première fois, MoveEye télécharge le ZIP depuis GitHub (%s Mo) et le vérifie (SHA-256) – seul exactement ce fichier est accepté.",
        "La prima volta MoveEye scarica lo ZIP da GitHub (%s MB) e lo verifica (SHA-256) – viene accettato solo esattamente questo file.",
        "L'emprima giada chargia MoveEye il ZIP da GitHub (%s MB) e al verifitgescha (SHA-256) – mo exactamain questa datoteca vegn acceptada."),
    "Single files from the ZIP": ("Einzelne Dateien aus dem ZIP", "Fichiers seuls du ZIP", "Singoli file dallo ZIP", "Singulas datotecas dal ZIP"),
    "Plates (3MF)": ("Druckplatten (3MF)", "Plateaux (3MF)", "Piatti (3MF)", "Plattas (3MF)"),
    "Documents": ("Anleitungen", "Documents", "Documenti", "Documents"),
    "Bought part – only to look at": ("Zukaufteil – nur zum Ansehen", "Pièce achetée – seulement pour regarder", "Pezzo acquistato – solo da guardare",
                                      "Part cumprada – mo per guardar"),
    "Shopping v6 beta (only what is new)": ("Einkauf v6 Beta (nur was neu ist)", "Achats v6 bêta (seulement le nouveau)", "Acquisti v6 beta (solo ciò che è nuovo)",
                                            "Cumpras v6 beta (mo quai ch'è nov)"),
    "≈ estimate": ("≈ Schätzung", "≈ estimation", "≈ stima", "≈ stima"),
    "Assembly v6 beta – short": ("Montage v6 Beta – kurz", "Montage v6 bêta – court", "Montaggio v6 beta – breve", "Muntascha v6 beta – curt"),
    "Tap a step: its parts light up in 3D.": ("Schritt antippen: seine Teile leuchten im 3D.", "Toucher une étape : ses pièces s'allument en 3D.",
                                              "Tocca un passo: i suoi pezzi si illuminano in 3D.", "Tutgar in pass: sias parts glischan en 3D."),
    "Print parts v6 beta": ("Druckteile v6 Beta", "Pièces imprimées v6 bêta", "Pezzi stampati v6 beta", "Parts stampadas v6 beta"),
    "The print data are being fetched from GitHub (%s of %s MB). This page tries again by itself.": (
        "Die Druckdaten werden von GitHub geholt (%s von %s MB). Diese Seite versucht es selbst nochmals.",
        "Les données d'impression sont téléchargées depuis GitHub (%s sur %s Mo). Cette page réessaie d'elle-même.",
        "I dati di stampa vengono scaricati da GitHub (%s di %s MB). Questa pagina riprova da sola.",
        "Las datas da stampa vegnan chargiadas da GitHub (%s da %s MB). Questa pagina emprova sezza anc ina giada."),
    "The print data could not be fetched (%s). Try again later.": (
        "Die Druckdaten konnten nicht geholt werden (%s). Später nochmals versuchen.", "Les données d'impression n'ont pas pu être téléchargées (%s). Réessayer plus tard.",
        "Non è stato possibile scaricare i dati di stampa (%s). Riprovare più tardi.", "Las datas da stampa n'han betg pudì vegnir chargiadas (%s). Empruvar pli tard."),
    "Load directly from GitHub (check the SHA-256 yourself)": ("Direkt von GitHub laden (SHA-256 selbst prüfen)", "Charger directement depuis GitHub (vérifier soi-même le SHA-256)",
                                                               "Scarica direttamente da GitHub (verifica tu lo SHA-256)", "Chargiar directamain da GitHub (verifitgar sez il SHA-256)"),
    "Electronics, wiring and software: as case 5.4.": ("Elektronik, Verkabeln und Software: wie Gehäuse 5.4.", "Électronique, câblage et logiciel : comme le boîtier 5.4.",
                                                       "Elettronica, cablaggio e software: come la custodia 5.4.", "Electronica, cablar e software: sco la chascha 5.4."),
    "Steps": ("Schritte", "Étapes", "Passi", "Pass"),
    # gehaeuse-5 (Besitzer 30.12.2026): buttons by the kind of the parts (v7)
    "Show cables": ("Kabel zeigen", "Afficher les câbles", "Mostra i cavi", "Mussar ils cabels"),
    "Planned parts": ("Geplante Teile", "Pièces prévues", "Parti previste", "Parts planisadas"),
    "Small parts": ("Kleinteile", "Petites pièces", "Minuteria", "Parts pitschnas"),
    "Show or hide the cables, those at the head bend when it pans and tilts": (
        "Kabel ein- oder ausblenden, die am Kopf biegen sich beim Schwenken und Neigen mit",
        "Afficher ou masquer les câbles ; ceux de la tête se plient avec elle quand elle pivote et s'incline", "Mostrare o nascondere i cavi; quelli della testa si piegano insieme quando ruota e si inclina", "Mussar u zuppentar ils cabels; quels dal chau sa storschan cun el cur ch'el sa volva e s'inclina"),
    "Show or hide parts that are not built in yet": ("Teile, die noch nicht verbaut sind, ein- oder ausblenden", "Afficher ou masquer les pièces pas encore montées", "Mostrare o nascondere le parti non ancora montate", "Mussar u zuppentar las parts che n'èn anc betg montadas"),
    "Show or hide screws, threaded inserts, spacers and foam rubber": (
        "Schrauben, Gewindeeinsätze, Abstandhalter und Moosgummi ein- oder ausblenden", "Afficher ou masquer vis, inserts filetés, entretoises et caoutchouc mousse", "Mostrare o nascondere viti, inserti filettati, distanziali e gomma spugnosa", "Mussar u zuppentar scrauvs, inserts cun filet, distanziaders e gumma da spima"),
    # real-haube-v6 (Besitzer 09.12.2026): two toggle buttons next to the view controls, both off when the page opens
    "Hood": ("Haube", "Capot", "Cappuccio", "Chapitscha"),
    "Mounting bracket": ("Halterung", "Support", "Supporto", "Tegnider"),
    "Show or hide the transport hood (34, 35)": ("Transport-Haube (34, 35) ein- oder ausblenden", "Afficher ou masquer le capot de transport (34, 35)",
                                                 "Mostrare o nascondere il cappuccio di trasporto (34, 35)", "Mussar u zuppentar la chapitscha da transport (34, 35)"),
    "Show or hide the holder (rear, 37)": ("Halter (hinten, 37) ein- oder ausblenden", "Afficher ou masquer le support (arrière, 37)",
                                           "Mostrare o nascondere il supporto (posteriore, 37)", "Mussar u zuppentar il tegnider (davos, 37)"),
    # real-v7-beta2 (Besitzer 15.12.2026 08:45 / 09:16): the rain hood 42 + U-part 45 + rubber band of the v7 beta-2 (like Sim 3.104.0)
    "Rain hood": ("Regenhaube", "Capot de pluie", "Cappa antipioggia", "Chapitscha da plievgia"),
    "Show or hide the rain hood (42, 45, rubber band)": ("Regenhaube (42, 45, Gummiband) ein- oder ausblenden",
                                                         "Afficher ou masquer le capot de pluie (42, 45, élastique)",
                                                         "Mostrare o nascondere la cappa antipioggia (42, 45, elastico)",
                                                         "Mussar u zuppentar la chapitscha da plievgia (42, 45, bindel da gumma)"),
    # real-werkstatt-mehrfach (Besitzer 10.12.2026): several parts selected (tap = add / remove), only the selection, groups
    "Selection": ("Auswahl", "Sélection", "Selezione", "Selecziun"),
    "Only the selection": ("Nur Auswahl", "Seulement la sélection", "Solo la selezione", "Mo la selecziun"),
    "Clear the selection": ("Auswahl leeren", "Vider la sélection", "Svuotare la selezione", "Svidar la selecziun"),
    "%d parts selected": ("%d Teile ausgewählt", "%d pièces sélectionnées", "%d pezzi selezionati", "%d parts tschernidas"),
    "Nothing selected – tap parts in 3D, tick them in the list or choose a group.": (
        "Nichts ausgewählt – Teile im 3D antippen, in der Liste ankreuzen oder eine Gruppe wählen.",
        "Rien de sélectionné – toucher des pièces en 3D, les cocher dans la liste ou choisir un groupe.",
        "Nulla selezionato – tocca i pezzi in 3D, spuntali nell'elenco o scegli un gruppo.",
        "Nagut tschernì – tutgar parts en 3D, las marcar en la glista u tscherner ina gruppa."),
    "Tap = add / remove · double-tap = only this part": ("Antippen = dazu / weg · Doppeltipp = nur dieses Teil",
        "Toucher = ajouter / retirer · toucher deux fois = seulement cette pièce", "Toccare = aggiungere / togliere · doppio tocco = solo questo pezzo",
        "Tutgar = agiuntar / allontanar · tutgar duas giadas = mo questa part"),
    "Select all parts of this group (again = remove them)": ("Alle Teile dieser Gruppe auswählen (nochmals = wieder weg)",
        "Sélectionner toutes les pièces de ce groupe (encore = les retirer)", "Selezionare tutti i pezzi di questo gruppo (di nuovo = toglierli)",
        "Tscherner tut las parts da questa gruppa (anc ina giada = allontanar)"),
    "Tick parts": ("Teile ankreuzen", "Cocher des pièces", "Spuntare i pezzi", "Marcar parts"),
    "Adhesive holders": ("Klebehalter", "Supports collés", "Supporti incollati", "Tegnaders encollads"),
    "Base parts": ("Sockel", "Socle", "Base", "Sochel"),
    "Pan parts": ("Drehteil", "Partie pivotante", "Parte girevole", "Part da rotar"),
    "Head parts": ("Kopfteile", "Tête", "Testa", "Chau"),
    "Printed parts": ("Druckteile", "Pièces imprimées", "Pezzi stampati", "Parts stampadas"),
    "Bought parts": ("Zukaufteile", "Pièces achetées", "Pezzi acquistati", "Parts cumpradas"),
    "Print part": ("Druckteil", "Pièce imprimée", "Pezzo stampato", "Part stampada"),
    "STL (this part)": ("STL (dieses Teil)", "STL (cette pièce)", "STL (questo pezzo)", "STL (questa part)"),
    # real-build-kopf (Besitzer 13.12.2026, wie Sim 3.100.0): move the head with two sliders, red where parts touch, home position
    "Move the head": ("Kopf bewegen", "Bouger la tête", "Muovere la testa", "Mover il chau"),
    "Pan (head)": ("Schwenken", "Pivoter", "Rotazione", "Sguazzar"),
    "Tilt (head)": ("Neigen", "Incliner", "Inclinazione", "Pender"),
    "Pan servo: + = to the right": ("Schwenk-Servo (Pan): + = nach rechts", "Servo de pivotement (pan) : + = vers la droite",
                                    "Servo di rotazione (pan): + = verso destra", "Servo da sguazzar (pan): + = a dretga"),
    "Tilt servo: + = up": ("Kipp-Servo (Tilt): + = nach oben", "Servo d'inclinaison (tilt) : + = vers le haut",
                           "Servo d'inclinazione (tilt): + = verso l'alto", "Servo da pender (tilt): + = ensi"),
    "Head home position": ("Grundstellung", "Position de base", "Posizione di base", "Posiziun da basa"),
    "Head back to the transport position (0° / 0°)": ("Kopf zurück in die Transportstellung (0° / 0°)", "Remettre la tête en position de transport (0° / 0°)",
                                                      "Riportare la testa nella posizione di trasporto (0° / 0°)", "Chau enavos en la posiziun da transport (0° / 0°)"),
    "servo from the settings": ("Servo aus den Einstellungen", "servo des réglages", "servo dalle impostazioni", "servo dals parameters"),
    "Pan ±%d° (%s) · Tilt ±%d° (as built)": ("Schwenken ±%d° (%s) · Neigen ±%d° (wie eingebaut)", "Pivoter ±%d° (%s) · Incliner ±%d° (comme monté)",
                                            "Rotazione ±%d° (%s) · Inclinazione ±%d° (come montato)", "Sguazzar ±%d° (%s) · Pender ±%d° (sco montà)"),
    "Nothing collides": ("Nichts stösst an", "Aucune collision", "Nessuna collisione", "Nagut na tutga"),
    "Collides (red)": ("Stösst an (rot)", "Collision (rouge)", "Collisione (rosso)", "Tutga (cotschen)"),
    "The v6 model comes from GitHub the first time – no connection? The lists work without it.": (
        "Das v6-Modell kommt beim ersten Mal von GitHub – keine Verbindung? Die Listen gehen auch ohne.",
        "Le modèle v6 vient de GitHub la première fois – pas de connexion ? Les listes fonctionnent sans.",
        "Il modello v6 arriva da GitHub la prima volta – nessuna connessione? Gli elenchi funzionano anche senza.",
        "Il model v6 vegn l'emprima giada da GitHub – nagina colliaziun? Las glistas funcziunan er senza."),
}
for _k, (_de, _fr, _it, _rm) in GEH6_TX.items():
    DE.setdefault(_k, _de)
    for _L, _v in (("fr", _fr), ("it", _it), ("rm", _rm)):
        TRX.setdefault(_L, {}).setdefault(_k, _v)
GEH6_KEYS = sorted(set(GEH6_TX) | {"Case", "Material", "Infill", "Supports", "lies on", "pcs", "Print time", "about %s h", "none", "No.", "Part", "Qty", "Name",
                                   "Price", "Total (estimate)", "Go to this step", "Show the part in 3D", "Plate %s", "Weight", "about %s g (estimated)",
                                   "Tap a part – or choose a step of the assembly.", "Parts list", "Shopping", "Printing", "Assembly", "Step %d – %s",
                                   "Show only this part", "All parts", "or double-tap the part", "Single part", "Size (bounding box): %s mm"})

GEH6_SRC = {"url": GEH6_PIN["url"]}                         # tests: a local server (the pin stays)
GEH6_DL = {"running": False, "got": 0, "total": 0, "msg": "", "stop": False, "done": False}
_GEH6_OK = {}


def geh6_pin():
    return {"size": int(GEH6_PIN["groesse"]), "sha256": str(GEH6_PIN["sha256"])}


def geh6_path():
    return os.path.join(geh_cache_dir(), "v6beta", GEH6_PIN["datei"])


def geh6_have():
    """the Beta ZIP is here and is exactly the pinned file (size + SHA-256; checked once per file state)"""
    p = geh6_path()
    try:
        st = os.stat(p)
    except OSError:
        return False
    key = (st.st_size, st.st_mtime_ns)
    if _GEH6_OK.get(p) == key:
        return True
    ok_, _e = piper_check_file(p, geh6_pin())
    if ok_:
        _GEH6_OK[p] = key
        return True
    try:
        os.remove(p)                                       # never keep a file that is not the pinned one
    except OSError:
        pass
    return False


def geh6_download(wait=False):
    """fetch the Beta ZIP once (background, resume, exact size + SHA-256 of GEH6_PIN) -> (ok, error)"""
    if geh6_have():
        return True, ""
    if GEH6_DL["running"]:
        return True, ""
    pin = geh6_pin()
    dest = geh6_path()
    try:
        free = shutil.disk_usage(DATA_DIR).free
    except OSError:
        free = 1 << 40
    have = os.path.getsize(dest + ".part") if os.path.isfile(dest + ".part") else 0
    if free - (pin["size"] - have) < bio_free_need():
        GEH6_DL["msg"] = "not enough free space on the memory card"
        return False, GEH6_DL["msg"]
    GEH6_DL.update(running=True, got=0, total=pin["size"], msg="", stop=False, done=False)

    def work():
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            bio_fetch(GEH6_SRC["url"], dest, pin, GEH6_DL)   # 639zzd: resume, exact size + SHA-256, else the .part is removed
            GEH6_DL["done"] = True
            log_event("sys", "Case v6 beta: print data loaded and checked (%s)" % GEH6_PIN["tag"])
        except Exception as e:
            GEH6_DL["msg"] = str(getattr(e, "reason", "") or e)[:160] or e.__class__.__name__
            log_event("sys", "Case v6 beta: print data not loaded: " + GEH6_DL["msg"])
        finally:
            GEH6_DL["running"] = False
    if wait:
        work()
        return (not GEH6_DL["msg"]), GEH6_DL["msg"]
    threading.Thread(target=work, daemon=True, name="geh6-dl").start()
    return True, ""


def geh6_namen():
    """the files the page offers one by one (paths inside the ZIP below its top folder)"""
    B = GEH6_BETA
    return [t_["datei"] for t_ in B.get("teile") or []] + [p_["datei"] for p_ in B.get("platten") or []] + list(B.get("dokumente") or [])


def geh6_datei(name):
    """(bytes, file name) of one file of the checked ZIP, or (None, why)"""
    import zipfile
    if name not in geh6_namen():
        return None, "unknown"
    if not geh6_have():
        return None, "missing"
    with zipfile.ZipFile(geh6_path()) as z:
        try:
            return z.read(GEH6_BETA.get("zip_ordner", "") + "/" + name), name.rsplit("/", 1)[-1]
        except KeyError:
            return None, "unknown"


def geh6_state():
    return {"ok": True, "have": geh6_have(), "running": GEH6_DL["running"], "got": GEH6_DL["got"], "total": GEH6_DL["total"] or GEH6_PIN["groesse"],
            "msg": GEH6_DL["msg"], "tag": GEH6_PIN["tag"], "datei": GEH6_PIN["datei"], "groesse": GEH6_PIN["groesse"], "sha256": GEH6_PIN["sha256"],
            "url": GEH6_PIN["url"]}


GEH6_GLB_SRC = {"url": GEH6_GLB["url"], "repo": True}     # tests: a local server / without the copy of the repository
_GEH6_GLB_LOCK = threading.Lock()


def geh6_glb():
    """the v6 model (bytes) or None: the copy in the repository (PC), else the cache, else fetched once from the release
    (exact size + SHA-256 of GEH6_GLB) - not in the data zip, so the repository hardly grows per version"""
    pin = {"size": int(GEH6_GLB["groesse"]), "sha256": str(GEH6_GLB["sha256"])}
    with _GEH6_GLB_LOCK:
        if _BAU3D_CACHE.get("glb6"):
            return _BAU3D_CACHE["glb6"]
        cands = [os.path.join(geh_cache_dir(), "v6beta", GEH6_GLB["datei"])]
        if GEH6_GLB_SRC.get("repo"):
            cands.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "simulator3d", "inhalte", "gehaeuse", GEH6_GLB["datei"]))
        for p in cands:
            if os.path.isfile(p) and piper_check_file(p, pin)[0]:
                with open(p, "rb") as f_:
                    _BAU3D_CACHE["glb6"] = f_.read()
                return _BAU3D_CACHE["glb6"]
        try:
            os.makedirs(os.path.dirname(cands[-1]), exist_ok=True)
            bio_fetch(GEH6_GLB_SRC["url"], cands[-1], pin, {"got": 0})    # resume, exact size + SHA-256, else removed
        except Exception as e:
            log_event("sys", "Case v6 beta: 3D model not loaded: " + (str(getattr(e, "reason", "") or e)[:120] or e.__class__.__name__))
            return None
        with open(cands[-1], "rb") as f_:
            _BAU3D_CACHE["glb6"] = f_.read()
        return _BAU3D_CACHE["glb6"]


def geh6_wait_page(msg, retry, refresh=0):
    """a small page while the ZIP is fetched or when it failed (like geh_dl_page, the alternative is the release itself)"""
    import html as _h
    e = _h.escape
    L = cur_lang()
    rf = '<meta http-equiv="refresh" content="%d">' % refresh if refresh else ""
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">%s'
            '<title>MoveEye</title><style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,-apple-system,sans-serif;margin:0;padding:24px 16px;'
            'background:#f4f6fa;color:#162033}@media (prefers-color-scheme:dark){body{background:#0f1624;color:#e6ebf4}}main{max-width:560px;margin:0 auto}'
            'a{color:#2f7de1}a.b{display:inline-block;padding:10px 16px;border-radius:10px;background:#2f7de1;color:#fff;text-decoration:none}'
            'code{font-size:12px;overflow-wrap:anywhere}</style></head><body><main><h2>🛠 MoveEye · %s</h2><p>%s</p><p><a class="b" href="%s">%s</a></p>'
            '<p><a href="%s">⬇ %s</a><br><code>SHA-256 %s</code></p><p><a href="/build#drucken">‹ %s</a></p></main></body></html>'
            % (L, rf, e(_gx_py(GEH6_BETA.get("titel"), L)), e(msg), e(retry), e(tr("Try again")), e(GEH6_PIN["url"]),
               e(tr("Load directly from GitHub (check the SHA-256 yourself)")), e(GEH6_PIN["sha256"]), e(tr("Back to Build"))))


def geh6_mb(n):
    return ("%.1f" % (n / 1e6)).replace(".", "," if cur_lang() in ("de", "fr", "it", "rm") else ".")


def geh6_pending(retry):
    """start the download if needed -> (page, http code); a failed download is shown once (no refresh), «Try again» restarts"""
    if GEH6_DL["msg"] and not GEH6_DL["running"]:
        why = tr(GEH6_DL["msg"])
        GEH6_DL["msg"] = ""
        return geh6_wait_page(tr("The print data could not be fetched (%s). Try again later.") % why, retry), 503
    ok_, err = geh6_download()
    if not ok_:
        GEH6_DL["msg"] = ""
        return geh6_wait_page(tr("The print data could not be fetched (%s). Try again later.") % tr(err), retry), 503
    return geh6_wait_page(tr("The print data are being fetched from GitHub (%s of %s MB). This page tries again by itself.") % (
        geh6_mb(GEH6_DL["got"]), geh6_mb(GEH6_PIN["groesse"])), retry, refresh=4), 202


GEH6_CSS = (".g6{display:none}body.v6 .g6{display:block}body.v6 .g5,body.v6 #g-vd,body.v6 #g-sum,body.v6 #p-uebersicht>.gc.warn,"
            "body.v6 #p-teile>.gc:not(.g6),body.v6 #p-einkauf>.gc:not(.g6),body.v6 #p-drucken>.gc:not(.g6),body.v6 #p-montage>.gc:not(:first-child):not(.g6),"
            "body.v6 #p-montage>.gc>.vctl,body.v6 #v-plates,body.v6 #v-trans-l,body.v6 #v-trans-w{display:none!important}"
            "#v6-tg,#v6-art{display:none}body.v6 #v6-tg,body.v6 #v6-art:not([hidden]){display:inline-flex}"
            "#g6-warn{border-left:4px solid #d97706;background:color-mix(in srgb,#d97706 12%,var(--panel))}#g6-warn b{display:block;margin-bottom:4px}"
            "#g6-warn ul{margin:6px 0 0;padding-left:18px}#g6-warn li{margin:2px 0;font-size:13px}"
            ".tag.b6{background:#d97706;color:#fff;font-weight:700}#g-case{margin:6px 0 2px}"
            ".g6 a.big{display:inline-block;padding:10px 14px;border-radius:10px;background:var(--acc);color:#fff;text-decoration:none;font-weight:600;margin:4px 0}"
            ".g6 code{font-size:11px;overflow-wrap:anywhere;color:var(--mut)}.g6 .fl{display:block;margin:3px 0;overflow-wrap:anywhere}"
            "ol.gs li.c6 .tx{cursor:pointer}"
            "#v6-ms{display:none}body.v6 #v6-ms{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;flex-basis:100%;min-width:0;"
            "border-top:1px solid var(--line);padding-top:8px}#v6-ms .ms6h{flex-basis:100%;display:flex;gap:8px;flex-wrap:wrap;align-items:baseline}"
            "#v6-ms>.mut,#v6-ms>details>.mut{flex-basis:100%;font-size:12px}#v6-ms>details.wk{flex-basis:100%;margin:0;border-top:0;display:flex;flex-wrap:wrap;gap:6px 10px}"
            "#v6-ms>details.wk>summary{flex-basis:100%;padding:2px 0}#v6-ms>details.wk>summary>.ms6h{flex:1;min-width:0}#v6-ml{flex-basis:100%}#v6-ml summary{cursor:pointer;padding:4px 0}"
            "#v6-ms .seg button:disabled{opacity:.45}"
            "#v6-ml .ml6{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:2px 12px;max-height:260px;overflow:auto;padding:4px 2px}"
            "#v6-ml label{font-size:13px;align-items:flex-start;overflow-wrap:anywhere}input.ck6{width:18px;height:18px;flex:0 0 auto;margin:1px 0}"
            "#v6-kopf{display:none}body.v6 #v6-kopf{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;flex-basis:100%;min-width:0;"
            "border-top:1px solid var(--line);padding-top:8px}#v6-kopf>b,#v6-kopf>.mut,#v6-kopf>details>.mut{flex-basis:100%}#v6-kopf>.mut,#v6-kopf>details>.mut{font-size:12px}#v6-kopf>details.wk{flex-basis:100%;margin:0;border-top:0;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}#v6-kopf>details.wk>summary{flex-basis:100%;padding:2px 0}"
            "#v6-kopf>details>label>span{min-width:84px}"
            "#v6-kopf label>span{min-width:84px}#v6-kopf output{min-width:44px;text-align:right;font-variant-numeric:tabular-nums}#v6-k-st.hit{color:#ef4444}\n")
if "#g6-warn" not in GEH_PAGE:
    GEH_PAGE = GEH_PAGE.replace("</style></head>", GEH6_CSS + "</style></head>", 1)
if "/*GEH6*/" not in GEH_PAGE:
    GEH_PAGE = GEH_PAGE.replace("</body></html>", "<script>/*GEH6*/</script>\n</body></html>", 1)
if "/*GEH6_3D*/" not in GEH_3D_JS:
    GEH_3D_JS = GEH_3D_JS.replace("/*GEHEINZEL3D*/", "/*GEHEINZEL3D*/\n/*GEH6_3D*/", 1)

# the page (classic script after the others: it wraps gRender / gInfo and knows GB, G, BV, el, t, gx, fmt, GEH_OFF)
GEH6_JS = r"""
(function () {
const S = window.G6 = /*GEH6DATA*/null, B = BV;
if (!S || GEH_OFF) return;                               // the offline file has no v6 model: no choice there
Object.assign(I18N.de, S.de);
let D = S.beta, PIN = S.pin; const E6 = {}; (S.m3.teile || []).forEach(e => E6[e.id] = e);
// real-v7-beta1 (Besitzer 14.12.2026 19:16 «… landet als Beta Version», Fragebogen 21:44 «Dritte Wahl dazu», «Alle wie v6»): further
// lines of the case next to v6 (v7 Beta: 639wg + 639vg, GEH6_LINIEN) - the same page and buttons, only the data, the model and the
// download addresses change (g6Line). LN = line -> data; B.ln = the chosen line (B.v6 = «a line of the new case is shown»).
const LN = {v6: {k: "v6", beta: S.beta, m3: S.m3, pin: S.pin, glb: S.glb, grp_sel: S.grp_sel, pak: S.pak, grp6: S.grp6, zip: "/build/v6beta.zip",
                 api: "/api/v6beta", glbu: "/build/gehaeuse_v6_beta.glb"}};
(S.linien || []).forEach(l => { LN[l.k] = l; Object.assign(I18N.de, l.de || {}); });
B.ln = "v6";
B.v6 = false; B.sel6 = ""; B.step6 = 0; B.solo6 = "";
B.ms6 = []; B.only6 = false; B.ml6 = false;               // real-werkstatt-mehrfach: the selection (ids, in order) and «Only the selection»
B.k6 = {pan: 0, tilt: 0, half: (S.kopf || {}).pan || 90, tmax: (S.kopf || {}).tilt || 70, pairs: []};   // real-build-kopf: the head (degrees, + = right / up)
B.tg6 = {haube: false, regen: false, halterung: false};    // real-haube-v6: «Haube» / «Halterung» - all off when the page opens; real-v7-beta2: «Regenhaube»          // solo6: mw-werkstatt-solo, only this part (like gSolo of 639wc)
// gehaeuse-5 (Besitzer 30.12.2026, «Kabel zeigen», ab Werk an, die Wahl bleibt gespeichert): buttons by the kind of the parts in the model
// («art», v7 only) – cables, planned parts, small parts; the same as werkstatt_v6.gd ARTEN. The bending cables themselves: 639wga (B.kab7).
B.art6 = {kabel: true, geplant: true, kleinteil: true};
try { const z = JSON.parse(localStorage.getItem("mwbau-zeigen") || "{}"); for (const k in B.art6) if (z && z[k] === false) B.art6[k] = false; } catch (e) {}
B.v6 = !!S.std;                                           // mw-v6standard: bau.json «gehaeuse_standard» = v6 -> v6 ab Werk
try {                                                     // F7 (Besitzer 08.12.2026): a remembered 5.4 switches ONCE to v6,
  const g = localStorage.getItem("mwbau-geh");            // afterwards an own choice 5.4 stays («mwbau-geh-v6std» = done)
  if (S.std && localStorage.getItem("mwbau-geh-v6std") !== "1") { localStorage.setItem("mwbau-geh-v6std", "1"); if (g) localStorage.setItem("mwbau-geh", "v6"); }
  else if (g === "v5" || g === "v6") B.v6 = g === "v6";
  else if (g && LN[g]) { B.v6 = true; B.ln = g; }       // real-v7-beta1: a remembered line (v7)
} catch (e) {}
if (S.nur && !B.v6) { B.v6 = true; B.ln = "v6"; try { localStorage.setItem("mwbau-geh", "v6"); } catch (e) {} }   // 08.12.2026: 5.4 is not offered any more
const V6T = (std, beta, b7) => t(B.ln !== "v6" ? b7 || beta : S.std ? std : beta);   // b7: the title of another line (v7 beta)
const mb = n => (Math.round(n / 1e5) / 10).toFixed(1).replace(".", gL() === "en" ? "." : ",");
const pname = id => { const p = (D.teile || []).find(x => x.modell === id); return p ? p.nr + " " + gx(p.name) : gx((D.modell_namen || {})[id]) || id; };
const durl = f => LN[B.ln].zip.slice(0, -4) + "/datei/" + f.split("/").map(encodeURIComponent).join("/");
const dlink = (f, label) => { const a = el("a", "fl", "⬇ " + (label || f.split("/").pop())); a.href = durl(f); return a; };
let st6 = null;
async function g6State() { try { st6 = await (await fetch(LN[B.ln].api)).json(); } catch (e) { st6 = null; } const s = document.getElementById("g6-st"); if (s) s.textContent = g6StText(); }
const g6StText = () => st6 && st6.have ? "✓ " + t("On this MoveEye – checksum checked (SHA-256).") : fmt(t("The first time MoveEye fetches the ZIP from GitHub (%s MB) and checks it (SHA-256) – only exactly this file is accepted."), mb(PIN.groesse));
function card(pane, id) {
  let c = document.getElementById(id);
  if (!c) { c = el("div", "gc g6"); c.id = id; document.getElementById(pane).appendChild(c); }
  c.textContent = ""; return c;
}
function g6Choice() {
  let r = document.getElementById("g-case");
  // 08.12.2026: only v6 - no choice 5.4 (S.nur); real-v7-beta1: the further lines (v7 beta) stand behind v6, 5.4 stays as before
  const ch = (S.std ? [["v6", t("v6 (standard)")]] : [["v5", t("5.4 (standard)")], ["v6", t("v6 beta (untested)")]])
    .concat((S.linien || []).map(l => [l.k, t(l.wahl)])).concat(S.std && !S.nur ? [["v5", t("5.4 (older version)")]] : []);
  if (ch.length < 2) { if (r) r.remove(); return; }
  if (!r) { r = el("div", "vrow noprint"); r.id = "g-case"; const vd = document.getElementById("g-vd"); vd.parentNode.insertBefore(r, vd); }
  r.textContent = ""; r.appendChild(el("b", "", t("Case")));
  const sg = el("span", "seg"), cur = B.v6 ? B.ln : "v5";
  ch.forEach(([k, n]) => { const b = el("button", k === cur ? "on" : "", n); b.type = "button"; b.id = "g-case-" + k;
    b.onclick = () => g6Set(k); sg.appendChild(b); });
  r.appendChild(sg);
}
function g6Line(k) {                                      // real-v7-beta1: the data of the line k (v6 | v7) for lists, cards and the 3D
  const L = LN[k] || LN.v6; B.ln = L.k; D = L.beta; PIN = L.pin; GR6 = L.grp_sel || [];
  for (const x in E6) delete E6[x]; (L.m3.teile || []).forEach(e => E6[e.id] = e);
  window.G6L = L; st6 = null;
  try { document.dispatchEvent(new CustomEvent("g6line", {detail: L.k})); } catch (e) {}
}
function g6Set(on) {                                      // true / «v6» = v6, false / «v5» = 5.4, «v7» = v7 beta (real-v7-beta1)
  const k = on === true ? "v6" : on === false ? "v5" : String(on || "v5");
  if (S.nur && k === "v5") return;                         // 08.12.2026: 5.4 is not offered any more
  if (k !== "v5" && !LN[k]) return;
  B.v6 = k !== "v5"; B.sel6 = ""; B.step6 = 0; B.solo6 = ""; B.ms6 = []; B.only6 = false;
  g6Line(B.v6 ? k : "v6");
  try { localStorage.setItem("mwbau-geh", k); } catch (e) {}
  if (B.v6 && B.mode) bv("mode", [""]);                  // 639wc: back to the whole model
  gRender(); bv("v6");
}
function g6Warn() {
  let w = document.getElementById("g6-warn");
  if (!w) { w = el("div", "gc g6"); w.id = "g6-warn"; const tb = document.getElementById("g-tabs"); tb.parentNode.insertBefore(w, tb); }
  // real-werkstatt-klappen (Besitzer 14.12.2026 22:03): only the first sentence stays, the rest + «Measure before printing (N)» folded
  const hw = gx(D.hinweis), m = /^(.+?[.!?])\s+([\s\S]+)$/.exec(hw), N = (D.nachmessen || []).length;
  w.textContent = ""; w.appendChild(el("b", "", "⚠ " + (m ? m[1] : hw)));
  const f = wkFold("g6-warn", t("Measure before printing") + " (" + N + ")", false);
  if (m) f.appendChild(el("div", "", m[2]));
  f.appendChild(el("div", "", t("Measure before printing") + ":"));
  const ul = el("ul"); (D.nachmessen || []).forEach(n => ul.appendChild(el("li", "", gx(n)))); f.appendChild(ul);
  f.appendChild(el("div", "mut", gx(D.ersetzt_nicht))); w.appendChild(f);
}
function g6Sum() {
  const c = card("p-uebersicht", "g6-sum"), s = el("div", "u-grid"), V = {};
  const g = (D.teile || []).reduce((a, p) => a + p.g * p.stueck, 0), h = (D.teile || []).reduce((a, p) => a + p.h, 0), chf = (D.einkauf || []).reduce((a, b) => a + (b.preis || 0), 0);
  [["teile", (D.teile || []).length, V6T("Print parts v6", "Print parts v6 beta", "Print parts v7 beta")], ["einkauf", "≈ CHF " + Math.round(chf), t("Shopping")], ["drucken", fmt(t("about %s h"), Math.round(h)) + " · " + Math.round(g) + " g", t("Print time")],
   ["montage", (D.schritte || []).length, t("Steps")]].forEach(([tab, v, k]) => { V[tab] = v + (tab === "montage" ? " " + k : ""); });
  gTiles(s, V); c.appendChild(s);
}
function partRow(p, withDl) {
  const tr = el("tr"), nm = el("td"); nm.append(el("span", "", gx(p.name)));
  const b3 = el("button", "sec", "🧊"); b3.type = "button"; b3.title = t("Show the part in 3D"); b3.onclick = () => { gTab("uebersicht"); g6Select(p.modell); };
  const c3 = el("td", "r"); if (p.modell) c3.appendChild(b3);   // real-v7-beta1: 43 / 44 have no place in the model
  if (withDl) { const dl = el("td", "lk"); dl.appendChild(dlink(p.datei, "STL")); return [tr, nm, c3, dl]; }
  return [tr, nm, c3, null];
}
function g6Parts() {
  const c = card("p-teile", "g6-teile"); c.appendChild(el("h2", "", V6T("Print parts v6", "Print parts v6 beta", "Print parts v7 beta")));
  const tb = el("table", "gb"), hd = el("tr"); ["✓", t("No."), t("Part"), t("pcs"), t("Material"), ""].forEach(x => hd.appendChild(el("th", "", x))); tb.appendChild(hd);
  (D.teile || []).forEach(p => { const [tr, nm, c3] = partRow(p, false), ck = el("td", "q"); if (p.modell) ck.appendChild(g6Tick(p.modell)); tr.append(ck, el("td", "q", p.nr), nm, el("td", "q", "× " + p.stueck), el("td", "q", p.material), c3); tb.appendChild(tr); });
  c.appendChild(tb); c.appendChild(el("div", "mut", gx(D.ersetzt_nicht)));
}
function g6Buy() {
  if (LN[B.ln].pak && LN[B.ln].pak.length) return g6BuyAll();
  const c = card("p-einkauf", "g6-einkauf"); c.appendChild(el("h2", "", V6T("Shopping v6 (case parts; electronics as 5.4)", "Shopping v6 beta (only what is new)")));
  c.appendChild(el("div", "mut", gx(D.einkauf_hinweis)));
  const tb = el("table", "gb"), hd = el("tr"); [t("Qty"), t("Name"), t("Price")].forEach(x => hd.appendChild(el("th", "", x))); tb.appendChild(hd);
  let sum = 0;
  (D.einkauf || []).forEach(b => { sum += b.preis || 0; const tr = el("tr"), nm = el("td"); nm.appendChild(el("span", "", gx(b.name))); if (b.nr) nm.appendChild(el("div", "mut", b.nr));
    tr.append(el("td", "q", b.menge), nm, el("td", "r", (b.schaetzung ? "≈ " : "") + (Math.round(b.preis * 20) / 20).toFixed(2))); tb.appendChild(tr); });
  const tr = el("tr", "gh"), a = el("td", "", t("Total (estimate)")); a.colSpan = 2; tr.append(a, el("td", "r", "≈ CHF " + (Math.round(sum * 20) / 20).toFixed(2))); tb.appendChild(tr);
  c.appendChild(tb); c.appendChild(el("div", "mut", t("≈ estimate")));
}
// 08.12.2026 (Besitzer): ONE complete list for a v6 device per package (basic list without «einkauf_ohne» + the v6 lines),
// the same as the build kit (bausatz.py paket_zeilen) - computed by geh6_pakete() on the server
function g6BuyAll() {
  const c = card("p-einkauf", "g6-einkauf"); c.appendChild(el("h2", "", V6T("Shopping v6 – everything for one device", "Shopping v6 – everything for one device", "Shopping v7 beta – everything for one device")));
  const PK = LN[B.ln].pak;
  c.appendChild(el("div", "mut", gx(D.einkauf_hinweis)));
  let k = ""; try { k = localStorage.getItem("mwbau-pak6") || ""; } catch (e) {}
  const P = PK.find(p => p.id === k) || PK.find(p => p.id === "komplett") || PK[0];
  const r = el("div", "vrow"), sg = el("span", "seg"); r.id = "g6-pak"; sg.style.cssText = "display:flex;max-width:100%";
  PK.forEach(p => { const b = el("button", p.id === P.id ? "on" : "", gx(p.name) + " · CHF " + chf(p.summe)); b.type = "button"; b.id = "g6-pak-" + p.id; b.style.cssText = "flex:1 1 30%;white-space:normal;min-width:0";
    b.onclick = () => { try { localStorage.setItem("mwbau-pak6", p.id); } catch (e) {} g6BuyAll(); }; sg.appendChild(b); });
  r.appendChild(sg); c.appendChild(r); c.appendChild(el("div", "mut", gx(P.text)));
  const G6 = Object.assign({}, GB.bom_gruppen || {}, {v6: LN[B.ln].grp6 || S.grp6});
  // real-werkstatt-klappen (Besitzer 14.12.2026 22:40 «Ja»): the package switch stays; each group of the list (and «Optional») folded on its
  // own (639wa wkFold, closed by default), the title with the number of lines; the total line always visible
  const table = () => { const tb = el("table", "gb"), hd = el("tr"); [t("Qty"), t("Name"), t("Price"), t("Search at")].forEach(x => hd.appendChild(el("th", "", x))); tb.appendChild(hd);
    tb.style.cssText = "width:100%;max-width:100%"; return tb; };
  const row = (tb, b) => {
    const tr = el("tr"), nm = el("td"); nm.appendChild(el("span", "", gx(b.name))); if (b.nr) nm.appendChild(el("div", "mut", b.nr));
    if (b.alt) nm.appendChild(el("div", "mut", t("Alternative") + ": " + gx(b.alt)));
    const sl = el("td"); if (b.haendler) sl.appendChild(shopLinks(b));
    nm.style.overflowWrap = sl.style.overflowWrap = "anywhere";     // Handy: lange Namen / Nummern umbrechen
    tr.append(el("td", "q", b.menge), nm, el("td", "r", b.preis != null ? (b.schaetzung ? "≈ " : "") + chf(b.preis) : ""), sl); tb.appendChild(tr);
  };
  const grp = [];                                          // [[gruppe, [lines]]] in the order of the list
  P.zeilen.forEach(b => { const g = grp.find(x => x[0] === b.gruppe); if (g) g[1].push(b); else grp.push([b.gruppe, [b]]); });
  grp.forEach(([g, L]) => { const f = wkFold("g6-buy-" + g, gx(G6[g] || g) + " (" + L.length + ")", false), tb = table(); f.classList.add("g6b");
    L.forEach(b => row(tb, b)); f.appendChild(tb); c.appendChild(f); });
  const tb = el("table", "gb"), tr = el("tr", "gh"), a = el("td", "", t("Total (estimate)") + " · " + gx(P.name)); tb.id = "g6-buy-sum";
  tb.style.cssText = "width:100%;max-width:100%"; tr.append(a, el("td", "r", "≈ CHF " + chf(P.summe))); tb.appendChild(tr);
  c.appendChild(tb);
  if (P.extras.length) { const f = wkFold("g6-buy-optional", t("Optional (not in the total)") + " (" + P.extras.length + ")", false), tb = table(); f.classList.add("g6b");
    P.extras.forEach(b => row(tb, b)); f.appendChild(tb); c.appendChild(f); }
  c.appendChild(el("div", "mut", t("≈ estimate")));
}
function g6Print() {
  const c = card("p-drucken", "g6-druck"); c.classList.add("lk"); c.appendChild(el("h2", "", V6T("Print files v6", "Print files v6 beta", "Print files v7 beta")));
  const big = el("a", "big", "⬇ " + fmt(V6T("All print data v6 (ZIP, %s MB)", "All print data v6 beta (ZIP, %s MB)", "All print data v7 beta (ZIP, %s MB)"), mb(PIN.groesse))); big.href = LN[B.ln].zip; big.id = "g6-zip"; c.appendChild(big);
  const s = el("div", "mut", g6StText()); s.id = "g6-st"; c.appendChild(s);
  c.appendChild(el("div", "mut", gx(D.druck_hinweis)));
  // real-werkstatt-klappen (Besitzer 14.12.2026 22:00 «Drucker passt»): single files (+ SHA-256) and documents folded, plates open
  const fe = wkFold("g6-einzel", t("Single files from the ZIP") + " (" + (D.teile || []).length + ")", false);
  fe.appendChild(el("code", "", PIN.datei + " · SHA-256 " + PIN.sha256));
  const tb = el("table", "gb"), hd = el("tr"), hc = ["", "", "", "", "hide-s", "", "hide-s", "hide-s", ""];
  [t("No."), t("Part"), t("pcs"), t("Material"), t("Infill"), t("Supports"), t("lies on"), t("Print time"), ""].forEach((x, i) => hd.appendChild(el("th", hc[i], x))); tb.appendChild(hd);
  (D.teile || []).forEach(p => { const tr = el("tr"), dl = el("td", "lk"); dl.appendChild(dlink(p.datei, "STL"));
    tr.append(el("td", "q", p.nr), el("td", "", gx(p.name)), el("td", "q", "× " + p.stueck), el("td", "q", p.material), el("td", "q hide-s", p.fuellung),
      el("td", "q", p.stuetzen ? "✓" : t("none")), el("td", "n hide-s", gx(p.liegt)), el("td", "q hide-s", fmt(t("about %s h"), p.h)), dl); tb.appendChild(tr); });
  fe.appendChild(tb); c.appendChild(fe);
  const fp = wkFold("g6-platten", t("Plates (3MF)") + " (" + (D.platten || []).length + ")", true);
  (D.platten || []).forEach(p => { const a = dlink(p.datei, fmt(t("Plate %s"), p.id) + " · " + p.material + " · " + p.teile.join(", ")); fp.appendChild(a); });
  c.appendChild(fp);
  const fd = wkFold("g6-doku", t("Documents") + " (" + (D.dokumente || []).length + ")", false);
  (D.dokumente || []).forEach(f => fd.appendChild(dlink(f))); c.appendChild(fd);
  g6State();
}
function g6Steps() {
  // real-werkstatt-klappen (Besitzer 14.12.2026 22:01): only the titles; the chosen step (B.step6) is open, its parts light up (WK_CSS, 639wa)
  const c = card("p-montage", "g6-montage"); c.appendChild(el("h2", "", V6T("Assembly v6 – short", "Assembly v6 beta – short", "Assembly v7 beta – short"))); c.appendChild(el("div", "mut", t("Tap a step: its parts light up in 3D.")));
  const ol = el("ol", "gs");
  (D.schritte || []).forEach(s => { const li = el("li", "c6" + (B.step6 === s.nr ? " cur" : "")), tx = el("span", "tx"); li.id = "g6-s" + s.nr;
    tx.append(el("b", "", gx(s.titel)), el("small", "", gx(s.text))); li.append(el("span", "nr", String(s.nr)), tx);
    tx.onclick = () => { B.step6 = B.step6 === s.nr ? 0 : s.nr; B.sel6 = ""; B.solo6 = ""; g6Ui(); g6Steps(); gInfo(); bv("paint"); document.getElementById("slot-mo").scrollIntoView({behavior: "smooth"}); };
    ol.appendChild(li); });
  c.appendChild(ol);
}
// real-werkstatt-mehrfach (Besitzer 10.12.2026): «mehrere Teile anwählen können um mir nur die Teile anzeigen lassen» - tap in 3D,
// tick in the parts list or a group button = add / remove; the selected parts light up blue; «Only the selection» shows only them,
// «Clear the selection» empties it. B.sel6 = the part of the card (the last one added), always in B.ms6. The same as werkstatt_v6.gd.
let GR6 = (S.grp_sel || []);
g6Line(B.ln);                                             // real-v7-beta1: the remembered line (after GR6, before the first render)                             // [{id, name (English key), teile}] from the model data (geh6_gruppen)
const inSel = id => B.ms6.includes(id);
function g6Changed() { if (!B.ms6.length) B.only6 = false; if (B.sel6 && !inSel(B.sel6)) B.sel6 = B.ms6.length ? B.ms6[B.ms6.length - 1] : ""; g6Ui(); g6Ticks(); gInfo(); bv("paint"); }
function g6Select(id) {                                   // from a list («Show the part in 3D») or BV.api.select6: add it (empty = clear)
  B.step6 = 0; B.solo6 = "";
  if (!id) { B.ms6 = []; B.sel6 = ""; } else { if (!inSel(id)) B.ms6.push(id); B.sel6 = id; }
  g6Changed();
}
function g6Toggle(id, keep) {                             // a tap in 3D / a tick: add or remove (keep = only add, the second tap of a double-tap)
  if (!id) { B.sel6 = ""; B.step6 = 0; g6Ui(); gInfo(); bv("paint"); return; }   // a tap beside the model: only the card, the selection stays
  const i = B.ms6.indexOf(id);
  if (i >= 0 && !keep) { B.ms6.splice(i, 1); B.sel6 = B.ms6.length ? B.ms6[B.ms6.length - 1] : ""; }
  else { if (i < 0) B.ms6.push(id); B.sel6 = id; }
  B.step6 = 0; g6Changed();
}
function g6Clear() { B.ms6 = []; B.sel6 = ""; B.only6 = false; g6Changed(); }
function g6Only(on) { B.only6 = !!on && B.ms6.length > 0; g6Changed(); }
function g6Group(k) {                                     // all of the group selected -> remove them, else add the missing ones
  const g = GR6.find(x => x.id === k); if (!g) return;
  const all = g.teile.every(inSel);
  if (all) B.ms6 = B.ms6.filter(i => !g.teile.includes(i)); else g.teile.forEach(i => { if (!inSel(i)) B.ms6.push(i); });
  if (!all) B.sel6 = ""; B.step6 = 0; g6Changed();
}
function g6Tick(id) {
  const ck = el("input"); ck.type = "checkbox"; ck.className = "ck6"; ck.dataset.id = id; ck.checked = inSel(id); ck.title = pname(id);
  ck.onchange = () => { if (ck.checked !== inSel(id)) g6Toggle(id); }; return ck;
}
function g6Ticks() { document.querySelectorAll("input.ck6").forEach(c => { c.checked = inSel(c.dataset.id); }); }
function g6MSel() {                                       // the bar «Selection» below the view controls
  let bx = document.getElementById("v6-ms");
  const ctl = document.getElementById("v3d-ctl"); if (!ctl) return;
  if (!bx) { bx = el("div", "noprint"); bx.id = "v6-ms"; ctl.appendChild(bx); }
  bx.textContent = ""; const dis = !!B.solo6;
  const hd = el("div", "ms6h"); hd.append(el("b", "", t("Selection")), el("span", "mut", B.ms6.length ? fmt(t("%d parts selected"), B.ms6.length) : t("Nothing selected – tap parts in 3D, tick them in the list or choose a group.")));
  hd.lastChild.id = "v6-ms-n";
  // 639wl (owner 15.12.2026 «/build einklappbar, beim ersten Aufruf alles zu»): the title line «Auswahl · n Teile» stays the summary, the
  // buttons, groups and the list below it are a fold (wkBind «v6-ms», closed at first, remembered like the other folds of the workshop)
  let fb = bx;
  if (window.wkBind) { fb = el("details"); fb.id = "wk-v6-ms"; const sm = el("summary"); sm.appendChild(hd); fb.appendChild(sm); bx.appendChild(fb); wkBind(fb, "v6-ms", false); }
  else bx.appendChild(hd);
  const sg = el("span", "seg"); sg.id = "v6-ms-k";
  const bo = el("button", B.only6 ? "on" : "", t("Only the selection")); bo.type = "button"; bo.id = "v6-only"; bo.setAttribute("aria-pressed", B.only6 ? "true" : "false");
  bo.disabled = dis || !B.ms6.length; bo.onclick = () => g6Only(!B.only6);
  const bc = el("button", "", t("Clear the selection")); bc.type = "button"; bc.id = "v6-clear"; bc.disabled = dis || !B.ms6.length; bc.onclick = g6Clear;
  sg.append(bo, bc); fb.appendChild(sg);
  const gg = el("span", "seg"); gg.id = "v6-gr"; gg.setAttribute("role", "group");
  GR6.forEach(g => { const on = g.teile.length > 0 && g.teile.every(inSel), b = el("button", on ? "on" : "", t(g.name) + " · " + g.teile.length); b.type = "button"; b.id = "v6-gr-" + g.id;
    b.title = t("Select all parts of this group (again = remove them)"); b.setAttribute("aria-pressed", on ? "true" : "false"); b.disabled = dis; b.onclick = () => g6Group(g.id); gg.appendChild(b); });
  fb.appendChild(gg);
  const ml = el("details"); ml.id = "v6-ml"; ml.open = !!B.ml6; ml.appendChild(el("summary", "", "☑ " + t("Tick parts")));
  // 639wl (owner 15.12.2026 «beim ersten Aufruf alle Bereiche zu»): a fold with memory like the others of the workshop (639wa), closed at
  // first - «Meine Ansicht» (start view «Nur Gruppen») opened it on every first visit and made the page long
  if (window.wkBind) wkBind(ml, "v6-ml", !!B.ml6);
  ml.addEventListener("toggle", () => { B.ml6 = ml.open; });
  const ls = el("div", "ml6");
  const ids = (D.teile || []).map(p => p.modell).filter((x, i, a) => E6[x] && a.indexOf(x) === i).concat(Object.keys(E6).filter(x => !E6[x].teil_von && !(D.teile || []).some(p => p.modell === x)));
  ids.forEach(id => { const lb = el("label"); const ck = g6Tick(id); ck.disabled = dis; lb.append(ck, el("span", "", pname(id))); ls.appendChild(lb); });
  ml.appendChild(ls); fb.appendChild(ml);
  fb.appendChild(el("div", "mut", t("Tap = add / remove · double-tap = only this part")));
}
B.onSelect6 = id => { B.sel6 = id || ""; gInfo(); };
B.onTap6 = (id, keep) => g6Toggle(id, keep);
// mw-werkstatt-solo (02.12.2026): «Show only this part» (button or double-tap) - the other parts hidden, the camera frames the part,
// it can be turned; «All parts» brings everything back. The same as 639wc for 5.4 and as werkstatt_v6.gd in the simulator.
function g6Solo(id) {
  B.solo6 = id && E6[id] ? id : "";
  if (B.solo6) { B.sel6 = B.solo6; B.step6 = 0; if (!inSel(B.solo6)) B.ms6.push(B.solo6); }
  g6Ui(); gInfo(); bv("paint");
}
B.onSolo6 = id => g6Solo(id);
function g6Ui() {                                         // the button «All parts» next to «Reset the view», the view controls rest
  if (!B.v6) return;
  const w = document.getElementById("v-whole");
  if (w) { w.hidden = !B.solo6; const ws = w.querySelector("span"); if (ws) { ws.dataset.i18n = "All parts"; ws.textContent = t("All parts"); } }
  ["v-exp", "v-xray", "v-inner"].forEach(i => { const e = document.getElementById(i); if (e) e.disabled = !!B.solo6; });
  g6Toggles(); g6Kopf(); g6MSel();
}
// real-build-kopf (Besitzer 13.12.2026: «Möchte, dass das alles nachgezogen wird» – wie Sim 3.100.0, werkstatt_kopf.gd): two sliders
// «Schwenken» / «Neigen» set the servos, the parts that hang on them turn (3D: GEH6_3D k6mat), parts that touch turn red, «Grundstellung»
// = transport position 0° / 0°. Range: tilt ±70° as built, pan from the servo settings (servo_half, e.g. FT90M 280° = ±140°).
const kurz6 = id => { const n = pname(id), i = n.indexOf(" ("); return i > 0 ? n.slice(0, i) : n; };
const deg6 = v => (v >= 0 ? "+" : "−") + Math.abs(Math.round(v)) + "°";
function g6Kopf() {
  let k = document.getElementById("v6-kopf");
  if (!k) {
    const ctl = document.getElementById("v3d-ctl"); if (!ctl) return;
    k = el("div", "noprint"); k.id = "v6-kopf";
    const ms = document.getElementById("v6-ms"); if (ms) ctl.insertBefore(k, ms); else ctl.appendChild(k);
    // 639wl (owner 15.12.2026 «/build einklappbar, beim ersten Aufruf alles zu»): the title «Kopf bewegen» is the summary of a fold
    // (wkBind «v6-kopf», closed at first, remembered like the other folds of the workshop); the sliders and buttons inside
    // the words are set in g6KopfLang(): the block may be built before the language is loaded (slow computer) - it stayed English then
    const kb = el("b"); kb.dataset.k6t = "Move the head";
    let kf = k;
    if (window.wkBind) { kf = el("details"); kf.id = "wk-v6-kopf"; const sm = el("summary"); sm.appendChild(kb); kf.appendChild(sm); k.appendChild(kf); wkBind(kf, "v6-kopf", false); }
    else k.appendChild(kb);
    [["pan", "Pan (head)", "Pan servo: + = to the right"], ["tilt", "Tilt (head)", "Tilt servo: + = up"]].forEach(([a, n, tip]) => {
      const l = el("label"), r = document.createElement("input"), o = el("output", "", "+0°");
      r.type = "range"; r.step = "1"; r.id = "v6-k-" + a; r.dataset.k6h = tip; o.id = "v6-k-" + a + "-v";
      r.oninput = () => { B.k6[a] = +r.value; g6KopfUi(); bv("kopf6"); };
      const s = el("span"); s.dataset.k6t = n;
      l.append(s, r, o); kf.appendChild(l);
    });
    const g = el("button", "sec"); g.type = "button"; g.id = "v6-k-grund"; g.dataset.k6t = "Head home position"; g.dataset.k6p = "⟲ "; g.dataset.k6h = "Head back to the transport position (0° / 0°)";
    g.onclick = () => { B.k6.pan = 0; B.k6.tilt = 0; g6KopfUi(); bv("kopf6", true); };
    kf.appendChild(g);
    kf.appendChild(el("div", "mut")).id = "v6-k-range";
    kf.appendChild(el("div", "mut")).id = "v6-k-st";
  }
  g6KopfLang(); g6KopfUi();
}
function g6KopfLang() {                          // also after a change of the language: applyI18n -> gRender -> g6Kopf
  document.querySelectorAll("#v6-kopf [data-k6t]").forEach(e => { e.textContent = (e.dataset.k6p || "") + t(e.dataset.k6t); });
  document.querySelectorAll("#v6-kopf [data-k6h]").forEach(e => { e.title = t(e.dataset.k6h); });
}
function g6KopfUi() {
  const K = B.k6, lim = {pan: K.half, tilt: K.tmax}, dis = !!B.solo6;
  ["pan", "tilt"].forEach(a => { const r = document.getElementById("v6-k-" + a); if (!r) return;
    r.min = String(-lim[a]); r.max = String(lim[a]); r.value = String(K[a]); r.disabled = dis;
    document.getElementById("v6-k-" + a + "-v").textContent = deg6(K[a]); });
  const g = document.getElementById("v6-k-grund"); if (!g) return;
  g.disabled = dis || (!K.pan && !K.tilt);
  document.getElementById("v6-k-range").textContent = fmt(t("Pan ±%d° (%s) · Tilt ±%d° (as built)"), Math.round(K.half), t("servo from the settings"), Math.round(K.tmax));
  const st = document.getElementById("v6-k-st"), p = K.pairs || [];
  st.classList.toggle("hit", p.length > 0);
  st.textContent = !p.length ? "✓ " + t("Nothing collides") : "⚠ " + t("Collides (red)") + ": " +
    p.slice(0, 3).map(x => kurz6(x[0]) + " ↔ " + kurz6(x[1])).concat(p.length > 3 ? ["+" + (p.length - 3)] : []).join(" · ");
}
B.onKopf6 = g6KopfUi;
// real-haube-v6 (Besitzer 09.12.2026): «In der Werkstatt von MoveEye möchte ich die Haube und auch die Halterung separat ein und
// ausblenden lassen können in der Übersicht» - two toggle buttons «Haube» and «Halterung» next to the view controls (like the
// segment buttons, active = blue), both off when the page opens (not remembered). The same in the simulator (werkstatt_v6.gd).
function g6Toggles() {
  let sg = document.getElementById("v6-tg");
  if (!sg) {
    const ctl = document.getElementById("v3d-ctl"); if (!ctl) return;
    sg = el("span", "seg noprint"); sg.id = "v6-tg"; sg.setAttribute("role", "group");
    const at = document.getElementById("v-inner"), lab = at && at.closest("label");
    if (lab && lab.parentNode === ctl) lab.after(sg); else ctl.prepend(sg);
  }
  sg.textContent = "";
  // real-v7-beta2 (Besitzer 15.12.2026): «Regenhaube» (42, 45, rubber band) only for a line whose model has it (v7 beta-2); at most one
  // hood at a time (transport hood 34 or rain hood 42) – like the simulator (werkstatt_v6.gd HAUBEN)
  const R6 = !!E6.regenhaube; if (!R6) B.tg6.regen = false;
  [["haube", "Hood", "Show or hide the transport hood (34, 35)"]].concat(R6 ? [["regen", "Rain hood", "Show or hide the rain hood (42, 45, rubber band)"]] : [])
    .concat([["halterung", "Mounting bracket", "Show or hide the holder (rear, 37)"]]).forEach(([k, n, tip]) => {
    const on = !!B.tg6[k], b = el("button", on ? "on" : "", t(n)); b.type = "button"; b.id = "v6-tg-" + k; b.title = t(tip);
    b.setAttribute("aria-pressed", on ? "true" : "false"); b.disabled = !!B.solo6;
    b.onclick = () => { B.tg6[k] = !B.tg6[k]; if (B.tg6[k] && k === "haube") B.tg6.regen = false; if (B.tg6[k] && k === "regen") B.tg6.haube = false; g6Toggles(); bv("paint"); };
    sg.appendChild(b);
  });
  g6Arten(sg);
}
const ART6 = [["kabel", "Show cables", "Show or hide the cables, those at the head bend when it pans and tilts"], ["geplant", "Planned parts", "Show or hide parts that are not built in yet"],
              ["kleinteil", "Small parts", "Show or hide screws, threaded inserts, spacers and foam rubber"]];
function g6Arten(nach) {                                  // gehaeuse-5: only for a line whose model names the kind of its parts (v7)
  let sg = document.getElementById("v6-art");
  if (!sg) { sg = el("span", "seg noprint"); sg.id = "v6-art"; sg.setAttribute("role", "group"); nach.after(sg); }
  sg.textContent = ""; sg.hidden = !Object.values(E6).some(e => e.art in B.art6);
  if (sg.hidden) return;
  ART6.forEach(([k, n, tip]) => {
    const on = B.art6[k], b = el("button", on ? "on" : "", t(n)); b.type = "button"; b.id = "v6-art-" + k; b.title = t(tip);
    b.setAttribute("aria-pressed", on ? "true" : "false"); b.disabled = !!B.solo6;
    b.onclick = () => { B.art6[k] = !B.art6[k]; try { localStorage.setItem("mwbau-zeigen", JSON.stringify(B.art6)); } catch (e) {} g6Toggles(); bv("paint"); };
    sg.appendChild(b);
  });
}
const _gW = window.gWhole;
window.gWhole = () => { if (B.v6) g6Solo(""); else if (_gW) _gW(); };
const mm = v => { const r = v >= 20 ? Math.round(v) : Math.round(v * 10) / 10; return String(r).replace(".", gL() === "en" ? "." : ","); };
function g6Info() {
  const box = document.getElementById("v3d-info"); box.textContent = "";
  if (B.solo6) {
    const e = E6[B.solo6] || {}, p = (D.teile || []).find(x => x.modell === B.solo6);
    box.appendChild(el("b", "", "🔍 " + t("Single part") + ": " + pname(B.solo6)));
    if (e.groesse) box.appendChild(el("div", "", fmt(t("Size (bounding box): %s mm"), e.groesse.map(v => mm(v * 1000)).join(" × "))));
    if (p) { box.appendChild(el("div", "mut", t("Print part") + " · × " + p.stueck + " · " + t("Material") + ": " + p.material));
      const d = el("div", "lk"); d.appendChild(dlink(p.datei, t("STL (this part)"))); box.appendChild(d); }
    else box.appendChild(el("div", "mut", t("Bought part – only to look at")));
    const bb = box.appendChild(el("div", "btns")), b = el("button", "", "↩ " + t("All parts")); b.type = "button"; b.id = "g6-all"; b.onclick = () => g6Solo(""); bb.appendChild(b);
    return;
  }
  if (B.step6) { const s = D.schritte[B.step6 - 1]; box.appendChild(el("b", "", fmt(t("Step %d – %s"), s.nr, gx(s.titel)))); box.appendChild(el("div", "mut", gx(s.text)));
    box.appendChild(el("div", "", s.teile.map(pname).join(" · "))); return; }
  if (!B.sel6) {
    if (B.ms6.length) { box.appendChild(el("b", "", t("Selection") + " · " + fmt(t("%d parts selected"), B.ms6.length))); box.appendChild(el("div", "mut", B.ms6.map(pname).join(" · "))); return; }
    box.appendChild(el("span", "mut", t("Tap a part – or choose a step of the assembly."))); return; }
  const p = (D.teile || []).find(x => x.modell === B.sel6);
  box.appendChild(el("b", "", pname(B.sel6)));
  if (B.ms6.length > 1) box.appendChild(el("div", "mut", t("Selection") + " · " + fmt(t("%d parts selected"), B.ms6.length)));
  if (!p) { box.appendChild(el("div", "mut", t("Bought part – only to look at"))); }
  else {
    box.appendChild(el("div", "", t("Print part") + " · × " + p.stueck + " · " + t("Material") + ": " + p.material + " · " + t("Infill") + " " + p.fuellung + " · " + t("Supports") + ": " + (p.stuetzen ? "✓" : t("none"))));
    box.appendChild(el("div", "mut", t("lies on") + ": " + gx(p.liegt) + " · " + fmt(t("about %s g (estimated)"), p.g) + " · " + fmt(t("about %s h"), p.h)));
    const d = el("div", "lk"); d.appendChild(dlink(p.datei, t("STL (this part)"))); box.appendChild(d);
  }
  const st = (D.schritte || []).filter(s => s.teile.includes(B.sel6));
  if (st.length) { const go = el("button", "sec", t("Go to this step") + " " + st[0].nr); go.type = "button"; go.onclick = () => { gTab("montage"); B.step6 = st[0].nr; g6Steps(); gInfo(); bv("paint"); }; box.appendChild(go); }
  const bb = box.appendChild(el("div", "btns")), so = el("button", "sec", "🔍 " + t("Show only this part")); so.type = "button"; so.id = "g6-solo";
  so.onclick = () => g6Solo(B.sel6); bb.append(so, el("span", "mut", t("or double-tap the part")));
}
function g6Render() {
  document.body.classList.toggle("v6", B.v6); g6Choice(); g6Warn();
  const gs = document.getElementById("g-sum"); if (gs && gs.parentNode.id !== "p-uebersicht") gs.parentNode.classList.add("g5");   // real-werkstatt-klappen: v6 hides the empty frame of the 5.4 summary too
  const mein = document.getElementById("g-prog").parentNode.parentNode; mein.classList.add("g5");   // «Mein Bau» counts the 5.x checklist
  if (B.v6) {
    const b7 = B.ln !== "v6";                              // real-v7-beta1: «7 Beta-1» with the tag BETA, v6 as before
    document.getElementById("g-ver").textContent = b7 ? (LN[B.ln].ver || "7 Beta") : S.std ? (GB.version || "6") : "6 Beta";
    document.getElementById("g-masse").textContent = gx(D.masse);
    document.getElementById("g-ver").appendChild(el("span", "tag b6", S.std && !b7 ? t("not printed yet") : "BETA"));
  }
  g6Sum(); g6Parts(); g6Buy(); g6Print(); g6Steps(); g6Ui();
}
const _gR = gRender;
gRender = function () { _gR(); try { g6Render(); } catch (e) { console.error(e); } };
const _gI = gInfo;
gInfo = function () { if (B.v6) g6Info(); else _gI(); };
B.onSelect = id => { G.sel = id || ""; B.sel = G.sel; gInfo(); };
window.g6Set = g6Set; window.g6Select = g6Select; window.g6Solo = g6Solo; window.g6Line = g6Line;
window.g6Toggle = g6Toggle; window.g6Clear = g6Clear; window.g6Only = g6Only; window.g6Group = g6Group;
try { gRender(); } catch (e) { console.error(e); }
if (B.v6) setTimeout(() => bv("v6"), 0);
})();
"""

# the 3D view (module scope of GEH_3D_JS: scene, parts, paint, bench, view, render, cam, renderer, GLTFLoader, X, B)
GEH6_3D = r"""
// ---- 639wd: case v6 beta – own model (gehaeuse_v6_beta.glb), loaded only when v6 is chosen; the 5.x parts are hidden then
{
const S6 = window.G6, E6 = {}, P6 = {}, g6 = new THREE.Group(); g6.visible = false; scene.add(g6);
let M6 = S6 ? S6.m3 : {teile: []}, ln6 = "v6";            // real-v7-beta1: the model of the chosen line (window.G6L, 639wd g6Line)
const TG6 = {haube: ["haube", "stopfen"], regen: ["regenhaube", "u_teil", "gummiband"], halterung: ["halter_hinten"], seitlich: ["halter"]}, TGP = {};   // real-haube-v6: part -> its toggle (werkzeuge/gehaeuse_v6_beta.py UMSCHALT_TEILE)
for (const k in TG6) TG6[k].forEach(i => TGP[i] = k);
TGP.schrauben_regen = "regen";                             // gehaeuse-5: the screws of the rain hood come and go with it
const haupt6 = id => (E6[id] || {}).teil_von || id;       // gehaeuse-5: a further colour belongs to its part (name, selection, buttons)
const aus6 = id => { const a = (E6[id] || {}).art; return !!B.art6 && a in B.art6 && !B.art6[a]; };
(M6.teile || []).forEach(e => E6[e.id] = e);
const bench0 = bench.position.y;
// real-build-kopf (Besitzer 13.12.2026, wie Sim 3.100.0 werkstatt_kopf.gd): pan turns the groups «pan» + «tilt» about the vertical axis
// through the balls, tilt turns «tilt» about the tilt axis (bearings 61800 / 685, pin, tube) – nested like the real head. Parts that
// touch: surface points (about every 1.5 mm) of one part inside the body of the other (vertical ray count in columns ≤ 2 mm, at least
// 0.5 mm deep, also sideways), both ways, from 4 points on = red. Only visible parts: head parts against yokes / turntable and the fixed
// case (lid, tub, hood, plug, holders), yokes / turntable against the fixed case. A moment after the slider stops (on a phone too).
const K6T = ["head", "side", "holder", "lhdeckel", "diff"], K6P = ["turntable", "yoke", "arm2"], K6F = ["lid", "tub", "haube", "stopfen", "regenhaube", "u_teil", "gummiband", "halter_hinten", "halter"];
const K6 = {geo: {}, hit: {}, pairs: [], sig: "", timer: 0, ms: 0, pc: null, tc: null}, K6TOL = 0.0005, K6N = 4, K6S = 0.0015, K6B = 0.01;
function k6axes() {
  const mi = id => { const m = (E6[id] || {}).mitte; return m ? new THREE.Vector3(m[0], m[1], m[2]) : null; };
  const b = mi("balls"); K6.pc = new THREE.Vector3(b ? b.x : 0, 0, b ? b.z : 0);
  let n = 0, y = 0, z = 0; ["bearing", "bearing2", "pin", "tube"].forEach(i => { const c = mi(i); if (c) { y += c.y; z += c.z; n++; } });
  K6.tc = new THREE.Vector3(0, n ? y / n : 0.005, n ? z / n : 0);
}
function k6about(pan) {                                    // the turn of the head about the vertical axis through the balls
  if (!K6.pc) k6axes();
  const c = K6.pc; return new THREE.Matrix4().makeTranslation(c.x, c.y, c.z).multiply(new THREE.Matrix4().makeRotationY(-pan * Math.PI / 180)).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, -c.z));
}
function k6mat(id) {                                      // the movement of a part (null = it stays)
  const g = (E6[id] || {}).gruppe; if (g !== "pan" && g !== "tilt") return null;
  const K = B.k6 || {pan: 0, tilt: 0}, about = (c, r) => new THREE.Matrix4().makeTranslation(c.x, c.y, c.z).multiply(r).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, -c.z));
  const mp = k6about(K.pan);
  return g === "pan" ? mp : mp.multiply(about(K6.tc, new THREE.Matrix4().makeRotationX(K.tilt * Math.PI / 180)));
}
function k6data(id) {                                     // once per part: surface points in buckets + the columns of the body
  if (id in K6.geo) return K6.geo[id];
  const m = P6[id], gm = m && m.geometry; if (!gm || !gm.attributes.position) return (K6.geo[id] = null);
  const pa = gm.attributes.position, ix = gm.index, n = ix ? ix.count : pa.count, vi = i => ix ? ix.getX(i) : i;
  gm.computeBoundingBox(); const bb = gm.boundingBox, sz = bb.getSize(new THREE.Vector3());
  const c = Math.min(0.002, Math.max(0.0005, Math.max(sz.x, sz.z) / 200)), nx = Math.ceil(sz.x / c) + 1, nz = Math.ceil(sz.z / c) + 1;
  const x0 = bb.min.x - c * 0.37, z0 = bb.min.z - c * 0.41, cols = new Map(), bk = new Map();
  for (let f = 0; f + 2 < n; f += 3) {
    const A = [pa.getX(vi(f)), pa.getY(vi(f)), pa.getZ(vi(f))], Bq = [pa.getX(vi(f + 1)), pa.getY(vi(f + 1)), pa.getZ(vi(f + 1))], C = [pa.getX(vi(f + 2)), pa.getY(vi(f + 2)), pa.getZ(vi(f + 2))];
    const den = (Bq[2] - C[2]) * (A[0] - C[0]) + (C[0] - Bq[0]) * (A[2] - C[2]);
    if (Math.abs(den) > 1e-14) {
      const i0 = Math.max(0, Math.floor((Math.min(A[0], Bq[0], C[0]) - x0) / c - 0.5)), i1 = Math.min(nx - 1, Math.ceil((Math.max(A[0], Bq[0], C[0]) - x0) / c - 0.5));
      const j0 = Math.max(0, Math.floor((Math.min(A[2], Bq[2], C[2]) - z0) / c - 0.5)), j1 = Math.min(nz - 1, Math.ceil((Math.max(A[2], Bq[2], C[2]) - z0) / c - 0.5));
      for (let i = i0; i <= i1; i++) { const px = x0 + (i + 0.5) * c;
        for (let j = j0; j <= j1; j++) { const pz = z0 + (j + 0.5) * c;
          const l1 = ((Bq[2] - C[2]) * (px - C[0]) + (C[0] - Bq[0]) * (pz - C[2])) / den, l2 = ((C[2] - A[2]) * (px - C[0]) + (A[0] - C[0]) * (pz - C[2])) / den, l3 = 1 - l1 - l2;
          if (l1 < 0 || l2 < 0 || l3 < 0) continue;
          const key = i * nz + j; let a = cols.get(key); if (!a) cols.set(key, a = []); a.push(l1 * A[1] + l2 * Bq[1] + l3 * C[1]); } }
    }
    const ux = [Bq[0] - A[0], Bq[1] - A[1], Bq[2] - A[2]], vx = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
    const ar = 0.5 * Math.hypot(ux[1] * vx[2] - ux[2] * vx[1], ux[2] * vx[0] - ux[0] * vx[2], ux[0] * vx[1] - ux[1] * vx[0]), k = Math.max(1, Math.ceil(Math.sqrt(ar) / K6S));
    for (let u = 0; u <= k; u++) for (let v = 0; v <= k - u; v++) {
      const p0 = A[0] + ux[0] * u / k + vx[0] * v / k, p1 = A[1] + ux[1] * u / k + vx[1] * v / k, p2 = A[2] + ux[2] * u / k + vx[2] * v / k;
      const key = (Math.floor(p0 / K6B) + 512) * 1048576 + (Math.floor(p1 / K6B) + 512) * 1024 + (Math.floor(p2 / K6B) + 512);
      let a = bk.get(key); if (!a) bk.set(key, a = []); a.push(p0, p1, p2);
    }
  }
  cols.forEach((a, key) => cols.set(key, Float32Array.from(a.sort((p, q) => p - q))));
  bk.forEach((a, key) => bk.set(key, Float32Array.from(a)));
  return (K6.geo[id] = {box: bb.clone(), cols, bk, c, nx, nz, x0, z0});
}
function k6in(D, x, z, y, deep) {
  const i = Math.floor((x - D.x0) / D.c), j = Math.floor((z - D.z0) / D.c);
  if (i < 0 || j < 0 || i >= D.nx || j >= D.nz) return false;
  const col = D.cols.get(i * D.nz + j); if (!col) return false;
  let up = 0; for (let q = 0; q < col.length; q++) { if (deep && Math.abs(col[q] - y) < K6TOL) return false; if (col[q] > y) up++; }
  return up % 2 === 1;
}
function k6count(S, ts, D, td, box, need) {               // surface points of S (in the box) inside the body of D
  const inv = ts.clone().invert(), lb = box.clone().applyMatrix4(inv), e = new THREE.Matrix4().copy(td).invert().multiply(ts).elements;
  let n = 0;
  for (let ix = Math.floor(lb.min.x / K6B); ix <= Math.floor(lb.max.x / K6B); ix++) for (let iy = Math.floor(lb.min.y / K6B); iy <= Math.floor(lb.max.y / K6B); iy++)
    for (let iz = Math.floor(lb.min.z / K6B); iz <= Math.floor(lb.max.z / K6B); iz++) {
      const a = S.bk.get((ix + 512) * 1048576 + (iy + 512) * 1024 + (iz + 512)); if (!a) continue;
      for (let q = 0; q < a.length; q += 3) {
        const x = a[q], y = a[q + 1], z = a[q + 2];
        if (x < lb.min.x || x > lb.max.x || y < lb.min.y || y > lb.max.y || z < lb.min.z || z > lb.max.z) continue;
        const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
        if (k6in(D, X, Z, Y, true) && k6in(D, X + K6TOL, Z, Y, false) && k6in(D, X - K6TOL, Z, Y, false) && k6in(D, X, Z + K6TOL, Y, false) && k6in(D, X, Z - K6TOL, Y, false)) {
          if (++n >= need) return n; }
      }
    }
  return n;
}
function k6touch(a, b) {
  const A = k6data(a), Bd = k6data(b); if (!A || !Bd) return false;
  P6[a].updateMatrix(); P6[b].updateMatrix();
  const ta = P6[a].matrix, tb = P6[b].matrix, ba = A.box.clone().applyMatrix4(ta), bb = Bd.box.clone().applyMatrix4(tb);
  if (!ba.intersectsBox(bb)) return false;
  const box = ba.clone().intersect(bb).expandByScalar(0.001), n = k6count(A, ta, Bd, tb, box, K6N);
  return n >= K6N || n + k6count(Bd, tb, A, ta, box, K6N - n) >= K6N;
}
const k6sig = () => [(B.k6 || {}).pan, (B.k6 || {}).tilt, B.explode, B.solo6, Object.keys(P6).filter(i => P6[i].visible).join(",")].join("|");
function k6check() {                                      // check now; repaint when the red parts change
  clearTimeout(K6.timer); K6.timer = 0; if (l6 !== 2) return;
  const t0 = performance.now(), pairs = [], vis = i => P6[i] && P6[i].visible;
  K6.sig = k6sig();
  if (!B.solo6) {
    const tl = K6T.filter(vis), pl = K6P.filter(vis), fl = K6F.filter(vis);
    tl.forEach(a => pl.concat(fl).forEach(b => { if (k6touch(a, b)) pairs.push([a, b]); }));
    pl.forEach(a => fl.forEach(b => { if (k6touch(a, b)) pairs.push([a, b]); }));
  }
  const hit = {}; pairs.forEach(p => { hit[p[0]] = 1; hit[p[1]] = 1; });
  const ch = Object.keys(hit).sort().join() !== Object.keys(K6.hit).sort().join();
  K6.hit = hit; K6.pairs = pairs; K6.ms = Math.round(performance.now() - t0); if (B.k6) B.k6.pairs = pairs;
  if (ch) paint6();
  if (B.onKopf6) B.onKopf6();
}
let l6 = 0, solo6 = "", only6 = 0;                        // solo6: the part the camera frames (mw-werkstatt-solo); only6: «Only the selection» framed
const L6 = () => window.G6L || {k: "v6", m3: S6.m3, glb: S6.glb, glbu: "/build/gehaeuse_v6_beta.glb", beta: S6.beta};
function line6() {                                        // real-v7-beta1: another line chosen - drop the model, the next paint loads the other one
  const L = S6 && L6(); if (!L || L.k === ln6) return;
  ln6 = L.k; M6 = L.m3; for (const x in E6) delete E6[x]; (M6.teile || []).forEach(e => E6[e.id] = e);
  while (g6.children.length) g6.remove(g6.children[0]);
  for (const x in P6) delete P6[x];
  clearTimeout(K6.timer); Object.assign(K6, {geo: {}, hit: {}, pairs: [], sig: "", timer: 0, pc: null, tc: null}); l6 = 0; solo6 = ""; only6 = 0;
}
function load6() {
  if ((l6 && l6 !== 3) || !S6) return; l6 = 1; msg.textContent = t("Loading 3D …");
  const L = L6(), k6 = L.k;
  new GLTFLoader().load(L.glbu + "?v=" + encodeURIComponent(L.glb || ""), g => {   // 4.66.1: ?v=SHA-256 – a new model is never shown from the browser cache
    if (k6 !== ln6) return;                               // real-v7-beta1: meanwhile another line was chosen
    g.scene.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.side = THREE.DoubleSide; o.material.roughness = 0.6; o.material.metalness = 0;
      const e = E6[o.name]; if (e && e.farbe) o.material.color.set(e.farbe); P6[o.name] = o; } });
    g6.add(g.scene); l6 = 2; msg.textContent = ""; window.BV_V6 = Object.keys(P6).length; view(145, 22, 0.56); paint();
  }, undefined, e => { if (k6 !== ln6) return; l6 = 3; msg.textContent = t("The v6 model comes from GitHub the first time – no connection? The lists work without it."); });
}
function frame6() {                                      // the camera frames the single part (like X.frame of 639wc)
  const m = P6[B.solo6]; if (!m) return;
  m.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(m);
  for (const i in P6) if (i !== B.solo6 && haupt6(i) === B.solo6) b.expandByObject(P6[i]);
  const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.006, b.getSize(new THREE.Vector3()).length() / 2);
  ctl.minDistance = Math.max(0.008, r * 0.5); cam.near = Math.max(0.0005, r / 60); cam.updateProjectionMatrix();
  const v = cam.fov * Math.PI / 180, fit = Math.min(v, 2 * Math.atan(Math.tan(v / 2) * (cam.aspect || 1)));   // phone upright: the width
  view(145, 24, r / Math.sin(fit / 2) * 1.1, c);
}
function frameSel() {                                    // real-werkstatt-mehrfach: the camera frames the selected parts together
  const b = new THREE.Box3(); let n = 0;
  (B.ms6 || []).forEach(id => { const m = P6[id]; if (m && m.visible) { m.updateMatrixWorld(true); b.expandByObject(m); n++; } });
  if (!n) return;
  const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.006, b.getSize(new THREE.Vector3()).length() / 2);
  ctl.minDistance = Math.max(0.008, Math.min(0.12, r * 0.5)); cam.near = Math.max(0.0005, Math.min(0.01, r / 60)); cam.updateProjectionMatrix();
  const v = cam.fov * Math.PI / 180, fit = Math.min(v, 2 * Math.atan(Math.tan(v / 2) * (cam.aspect || 1)));
  view(145, 22, r / Math.sin(fit / 2) * 1.1, c);
}
function paint6() {
  g6.visible = true; for (const id in parts) parts[id].mesh.visible = false;
  bench.position.y = -(M6.kippachse_ueber_boden_m || 0.14) - 0.0005;
  const cur = ((L6().beta.schritte || [])[B.step6 - 1] || {}).teile || [], solo = B.solo6 && P6[B.solo6] ? B.solo6 : "";
  const ms = B.ms6 || [], only = !!B.only6 && ms.some(i => P6[i]);   // real-werkstatt-mehrfach: the selection (blue), «Only the selection»
  bench.visible = !solo && !only;
  // gehaeuse-5: the bending cables at the head (639wga) instead of the stiff ones, not when the case is taken apart
  const k7 = B.kab7 && B.kab7.bereit(ln6, g6, paint) && !(B.explode > 0.01) ? B.kab7.ersetzt : [], k7s = k7.some(i => ms.includes(i) || i === B.sel6);
  for (const id in P6) {
    if (solo) {                                           // only this part, where it is built in, without explosion
      const m = P6[id], mat = m.material; m.visible = haupt6(id) === solo; m.position.set(0, 0, 0); m.quaternion.identity();
      mat.transparent = false; mat.opacity = 1; mat.depthWrite = true; mat.emissive.set(0x000000); mat.emissiveIntensity = 0; continue;
    }
    const m = P6[id], e = E6[id] || {}, ex = e.explosion || [0, 0, 0], on = cur.includes(haupt6(id)), k = B.explode, ins = ms.includes(haupt6(id)) || haupt6(id) === B.sel6;
    m.visible = only ? ins : ins || ((!!e.druck || B.inner || on) && (!aus6(id) || on) && (!TGP[id] || !!(B.tg6 || {})[TGP[id]] || on));   // hood / holder: only with their button (or in the step, selected)
    if (k7.includes(id)) m.visible = false;
    m.position.set(ex[0] * k, ex[1] * k, ex[2] * k); m.quaternion.identity();
    const km = k6mat(id);                                 // real-build-kopf: pan / tilt like the servos (explosion in the moved frame)
    if (km) km.multiply(new THREE.Matrix4().makeTranslation(ex[0] * k, ex[1] * k, ex[2] * k)).decompose(m.position, m.quaternion, m.scale);
    const see = B.xray && e.druck && !on && !ins, mat = m.material;
    mat.transparent = see; mat.opacity = see ? DRUCK_ALPHA : 1; mat.depthWrite = !see;
    const hi = ins || on;
    mat.emissive.set(hi ? (ins ? 0x3b82f6 : 0xf59a4a) : 0x000000); mat.emissiveIntensity = hi ? (ins ? 0.55 : 0.45) : 0;
    if (K6.hit[id] && m.visible) { mat.emissive.set(0xff1a0d); mat.emissiveIntensity = 0.85; }   // real-build-kopf: parts that touch = red
  }
  if (B.kab7) B.kab7.stelle(k7.length > 0 && !solo && (k7s || (!only && B.art6.kabel)), B.k6 || {pan: 0, tilt: 0}, B.tg6 || {}, k6about);
  if (k6sig() !== K6.sig) { clearTimeout(K6.timer); K6.timer = setTimeout(k6check, 120); }   // moved / hood on or off: check a moment later
  if (solo !== solo6) {                                   // in: frame the part; out: the whole model as before (or the selection)
    solo6 = solo;
    if (solo) { frame6(); return; }
    ctl.minDistance = 0.12; cam.near = 0.01; cam.updateProjectionMatrix(); only6 = only ? 1 : 0;
    if (only) frameSel(); else view(145, 22, 0.56); return;
  }
  if (!solo && (only ? 1 : 0) !== only6) {               // «Only the selection» on: frame the selected parts; off: the whole model
    only6 = only ? 1 : 0;
    ctl.minDistance = 0.12; cam.near = 0.01; cam.updateProjectionMatrix();
    if (only) frameSel(); else view(145, 22, 0.56); return;
  }
  render();
}
const paint5 = paint;
paint = function () {
  if (B.v6) {
    line6();
    if (B.mode) B.mode = "";                              // 639wc views are not for v6
    if (X.reset) X.reset();
    if (l6 === 2) { paint6(); return; }
    bench.visible = true;
    if (l6 !== 3) load6(); g6.visible = false; for (const id in parts) parts[id].mesh.visible = false; render(); return;
  }
  if (solo6 || only6) { solo6 = ""; B.solo6 = ""; only6 = 0; ctl.minDistance = 0.12; cam.near = 0.01; cam.updateProjectionMatrix(); }
  g6.visible = false; bench.position.y = bench0; paint5();
};
renderer.domElement.addEventListener("pointerdown", e => { B._d6 = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener("pointerup", ev => {
  const d = B._d6; B._d6 = null;
  if (!B.v6 || l6 !== 2 || !d || Math.hypot(ev.clientX - d[0], ev.clientY - d[1]) >= 6 || B.solo6) return;
  const rc = new THREE.Raycaster(), r = renderer.domElement.getBoundingClientRect();
  rc.setFromCamera(new THREE.Vector2((ev.clientX - r.left) / r.width * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1), cam);
  let hits = rc.intersectObjects(Object.values(P6).filter(m => m.visible), false);
  if (B.xray) { const inner = hits.filter(h => !(E6[h.object.name] || {}).druck); if (inner.length) hits = inner; }
  const id = hits.length ? haupt6(hits[0].object.name) : "";
  const now = performance.now(), lt = B._lt6;               // mw-werkstatt-solo: a second tap on the same part = only this part
  if (id && lt && lt[1] === id && now - lt[0] < 450) {      // (the first tap removed it again: keep it in the selection)
    B._lt6 = null; if (B.onTap6) B.onTap6(id, true); if (B.onSolo6) B.onSolo6(id); return;
  }
  B._lt6 = [now, id];
  if (B.onTap6) B.onTap6(id); else { B.sel6 = id; B.step6 = 0; B.onSelect6 && B.onSelect6(id); paint(); }   // real-werkstatt-mehrfach: tap = add / remove
});
B.api.paint = paint;
B.api.kopf6 = now => { paint(); if (now) k6check(); };   // real-build-kopf: the sliders moved (now = check at once: «Grundstellung», tests)
B.api.v6 = () => { if (B.v6 && l6 === 3) l6 = 0; if (B.v6) view(145, 22, 0.56); else view(145, 24, 0.5); paint(); };
B.api.v6info = () => ({tg: Object.assign({}, B.tg6 || {}), art: Object.assign({}, B.art6 || {}), kabel: B.kab7 ? B.kab7.info() : null, loaded: l6, parts: Object.keys(P6).length, visible: g6.visible ? Object.values(P6).filter(m => m.visible).map(m => m.name) : [],
  v5visible: Object.values(parts).filter(p => p.mesh.visible).length, sel: B.sel6, step: B.step6, solo: solo6, dist: cam.position.distanceTo(ctl.target),
  ms: (B.ms6 || []).slice(), only: !!B.only6, framed: only6,
  kopf: {pan: (B.k6 || {}).pan, tilt: (B.k6 || {}).tilt, half: (B.k6 || {}).half, tmax: (B.k6 || {}).tmax, pairs: K6.pairs.map(p => p.slice()), ms: K6.ms,
    red: g6.visible ? Object.keys(K6.hit).filter(i => P6[i] && P6[i].visible) : [], busy: !!K6.timer,
    q: Object.fromEntries(["head", "cam3", "lens_w", "yoke", "turntable", "tub"].filter(i => P6[i]).map(i => [i, P6[i].quaternion.toArray().map(v => Math.round(v * 1e4) / 1e4)]))},
  blue: g6.visible ? Object.values(P6).filter(m => m.visible && m.material.emissiveIntensity > 0.5).map(m => m.name) : []});
const _reset6 = B.api.reset;
B.api.reset = () => { if (B.v6 && solo6) frame6(); else if (B.v6 && only6) frameSel(); else _reset6(); };
B.api.select6 = id => { if (window.g6Select) window.g6Select(id); else { B.sel6 = id || ""; B.step6 = 0; B.onSelect6 && B.onSelect6(B.sel6); paint(); } };
B.api.toggle6 = id => { if (B.onTap6) B.onTap6(id); };
}
"""


def geh6_nur():
    """08.12.2026 (Besitzer): only v6 is offered (bau.json «gehaeuse_standard.aeltere.angeboten» false)"""
    return geh6_std() and ((GEH_BAU.get("gehaeuse_standard") or {}).get("aeltere") or {}).get("angeboten") is False


def geh6_pakete(beta=None):
    """beta: the data of another line (real-v7-beta1: GEH7_BETA, 639wg); default v6.
    08.12.2026 (Besitzer): the complete v6 list per package = the basic list of the package (bau.json «bom», «pakete») without
    v6_beta.json «einkauf_ohne» + the v6 lines «einkauf» («ersetzt»: only where the replaced line is, «noch_offen»: not in the
    total). The same as werkzeuge/bausatz.py paket_zeilen(B, p, D6) and werkstatt_v6.gd pakete()."""
    BOM = {b_["id"]: b_ for b_ in GEH_BAU.get("bom") or []}
    B6 = beta or GEH6_BETA
    ohne = set(B6.get("einkauf_ohne") or [])
    keys = ("id", "menge", "name", "nr", "preis", "schaetzung", "gruppe", "haendler", "suche", "alt", "optional")
    out = []
    for p_ in (GEH_BAU.get("pakete") or {}).get("liste") or []:
        z_ = [BOM[i] for i in p_.get("bom") or [] if i in BOM]
        x_ = [BOM[i] for i in p_.get("extras") or [] if i in BOM]
        zi, xi = {b_["id"] for b_ in z_}, {b_["id"] for b_ in x_}
        nz, nx = [], []
        for e_ in B6.get("einkauf") or []:
            r_ = e_.get("ersetzt")
            if r_ and r_ not in zi | xi:
                continue
            e_ = dict(e_, id="v6_" + e_["id"], gruppe=e_.get("gruppe") or "v6")   # 09.12.2026: v6-Zeilen in ihrer Gruppe
            (nx if e_.get("noch_offen") or (r_ and r_ in xi) else nz).append(e_)
        an_stelle = lambda L_, N_: [y_ for b_ in L_ for y_ in [b_] + [n_ for n_ in N_ if n_.get("ersetzt") == b_["id"]]] + [
            n_ for n_ in N_ if not n_.get("ersetzt") or n_["ersetzt"] not in {b_["id"] for b_ in L_}]   # 09.12.2026: an der Stelle des ersetzten Eintrags
        z_, x_, nz, nx = an_stelle(z_, nz), an_stelle(x_, nx), [], []
        gi = list(GEH_BAU.get("bom_gruppen") or {})       # 09.12.2026 (Besitzer): nach Gruppen geordnet (Rechner, Kopf, Vorne …)
        so = lambda L_: sorted(L_, key=lambda b_: gi.index(b_.get("gruppe")) if b_.get("gruppe") in gi else len(gi))
        z_ = so([b_ for b_ in z_ if b_["id"] not in ohne] + nz)
        x_ = so([b_ for b_ in x_ if b_["id"] not in ohne] + nx)
        cut = lambda L_: [{k_: b_[k_] for k_ in keys if k_ in b_} for b_ in L_]
        out.append({"id": p_["id"], "name": p_.get("name"), "text": (B6.get("pakete_text") or {}).get(p_["id"]) or p_.get("text"),
                    "zeilen": cut(z_), "extras": cut(x_),
                    "summe": round(sum(b_.get("preis") or 0 for b_ in z_), 2)})
    return out


# real-werkstatt-mehrfach (Besitzer 10.12.2026): the group buttons of the selection, only from the model data
# (gehaeuse_v6_beta_modell.json: «gruppe» base / pan / tilt, «druck», the ids kleb_* = Klebehalter K1–K4); the parts with their own
# button «Haube» / «Halterung» and the side holder (variant) are not in the big groups. The same as werkstatt_v6.gd gruppen().
GEH6_UMSCHALT = ("haube", "stopfen", "regenhaube", "u_teil", "gummiband", "halter_hinten", "halter")   # real-v7-beta2: Regenhaube
GEH6_GRUPPEN = (("kleb", "Adhesive holders"), ("base", "Base parts"), ("pan", "Pan parts"), ("tilt", "Head parts"),
                ("druck", "Printed parts"), ("kauf", "Bought parts"))


def geh6_gruppen(m3=None):
    T_ = (m3 or GEH6_M3).get("teile") or []
    def wer(k_, e_):
        i_ = e_["id"]
        if e_.get("teil_von"):                              # gehaeuse-5: a further colour of a part
            return False
        if k_ == "kleb":
            return i_.startswith("kleb_")
        if i_ in GEH6_UMSCHALT:
            return False
        if k_ in ("base", "pan", "tilt"):
            return e_.get("gruppe") == k_
        return bool(e_.get("druck")) == (k_ == "druck")
    out = []
    for k_, n_ in GEH6_GRUPPEN:
        ids_ = [e_["id"] for e_ in T_ if wer(k_, e_)]
        if ids_:
            out.append({"id": k_, "name": n_, "teile": ids_})
    return out


def geh6_std():
    """mw-v6standard: is v6 the standard case (bau.json «gehaeuse_standard», id «v6»)?"""
    return ((GEH_BAU.get("gehaeuse_standard") or {}).get("id") == "v6")


def geh6_kopf():
    """real-build-kopf: the range of the sliders - pan from the servo settings (servo_half: 180° = ±90°, FT90M 280° = ±140°), tilt ±70° as built"""
    try:
        hp = float(servo_half("pan"))
    except Exception:
        hp = 90.0
    return {"pan": round(hp, 1), "tilt": 70}


# real-v7-beta1 (Besitzer 14.12.2026): further lines of the case next to v6 - each entry is a function -> the data of one line for the
# page (k, wahl, beta, m3, pin, glb, grp_sel, pak, grp6, zip, api, glbu, ver, de); 639wg appends v7 beta. Listen statt Hüllen.
GEH6_LINIEN = []
GEH6_3D_MEHR = []                                         # gehaeuse-5: more JS for the 3D of the page (module scope of GEH_3D_JS), 639wga: cables


def _geh_page_v6(*a, **k):                               # geh_page(off=…) (offline file) passes through; v6 stays out there
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    data = {"beta": GEH6_BETA, "m3": GEH6_M3, "pin": {k_: GEH6_PIN[k_] for k_ in ("tag", "datei", "groesse", "sha256")}, "glb": str(GEH6_GLB["sha256"])[:16], "std": geh6_std(), "nur": geh6_nur(), "grp_sel": geh6_gruppen(), "pak": geh6_pakete() if geh6_std() else [], "kopf": geh6_kopf(),
            "grp6": (GEH_BAU.get("bom_gruppen") or {}).get("v6") or {"de": "Gehäuse v6", "en": "Case v6", "fr": "Boîtier v6", "it": "Custodia v6", "rm": "Chascha v6"},
            "de": {k_: DE.get(k_, k_) for k_ in GEH6_KEYS}}
    data["linien"] = [f_() for f_ in GEH6_LINIEN]
    off = (a[0] if a else None) or k.get("off")
    js = GEH6_JS.replace("/*GEH6DATA*/null", "null" if off else J(data), 1)
    return _geh_page_v6_base(*a, **k).replace("/*GEH6*/", js, 1).replace("/*GEH6_3D*/", GEH6_3D + "".join(GEH6_3D_MEHR), 1)


_geh_page_v6_base = geh_page
# wraps: geh_page (639w, 639wc)
geh_page = _geh_page_v6

def _639wd_routes(app, reply, body):                      # + 639wd: v6 beta model, ZIP, single files, state
    from flask import Response, request

    @app.route("/build/gehaeuse_v6_beta.glb")
    def geh6_glb_():
        b_ = geh6_glb()
        return Response(b_, mimetype="model/gltf-binary", headers={"Cache-Control": "private, max-age=86400"}) if b_ else Response(
            tr("The v6 model comes from GitHub the first time – no connection? The lists work without it."), 503, mimetype="text/plain")

    @app.route("/api/v6beta")
    def geh6_api():
        return reply(geh6_state())

    @app.route("/build/v6beta.zip")
    def geh6_zip_():
        if not geh6_have():
            pg_, code = geh6_pending("/build/v6beta.zip")
            return Response(pg_, code, mimetype="text/html")
        with open(geh6_path(), "rb") as f_:
            return Response(f_.read(), mimetype="application/zip", headers={"Content-Disposition": 'attachment; filename="%s"' % GEH6_PIN["datei"],
                                                                           "Cache-Control": "private, max-age=600"})

    @app.route("/build/v6beta/datei/<path:name>")
    def geh6_datei_(name):
        if name not in geh6_namen():
            return Response("no", 404)
        b_, fn = geh6_datei(name)
        if b_ is None:
            pg_, code = geh6_pending(request.path)
            return Response(pg_, code, mimetype="text/html")
        txt = fn.endswith((".md", ".txt"))
        mt = "text/plain; charset=utf-8" if txt else "model/stl" if fn.endswith(".stl") else "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
        return Response(b_, mimetype=mt, headers={"Content-Disposition": ('inline' if txt else 'attachment') + '; filename="%s"' % fn,
                                                  "Cache-Control": "private, max-age=600"})


ROUTE_HOOKS.append(_639wd_routes)                         # Phase 2 (P8a): the web routes of this part, in part order (550)


# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Bauen» (639w), all 5 languages
_HELP6 = {
    "de": "<b>Gehäuse v6 (Beta – ungetestet):</b> oben in Bauen «5.4 (Standard) · v6 Beta» wählen – das neue Gehäuse im 3D, dazu Teile, "
          "Einkauf, Drucken und Montage. Noch nichts ist gedruckt: vor dem Druck die Höhe des X1206 mit Akkus, die Thermal-90-Platine und die "
          "Lampen nachmessen. Die Druckdaten sind ein ZIP (ca. 17 MB): MoveEye holt es beim ersten Mal von GitHub und nimmt nur genau diese "
          "Datei (Prüfsumme SHA-256). 5.4 bleibt der Standard. Ein Teil allein ansehen (5.4 und v6): Teil antippen → «Nur dieses Teil zeigen» "
          "oder Doppeltipp auf das Teil; «Alle Teile» bringt alles zurück.",
    "en": "<b>Case v6 (beta – untested):</b> choose «5.4 (standard) · v6 beta» at the top of Build – the new case in 3D, with parts, shopping, "
          "printing and assembly. Nothing has been printed yet: before printing, measure the height of the X1206 with its cells, the Thermal-90 "
          "board and the lamps. The print data are one ZIP (about 17 MB): MoveEye fetches it from GitHub the first time and only accepts exactly "
          "this file (checksum SHA-256). 5.4 stays the standard. To look at one part alone (5.4 and v6): tap it → «Show only this part» "
          "or double-tap the part; «All parts» brings everything back.",
    "fr": "<b>Boîtier v6 (bêta – non testé) :</b> choisir «5.4 (standard) · v6 bêta» en haut de Construire – le nouveau boîtier en 3D, avec pièces, "
          "achats, impression et montage. Rien n'est encore imprimé : avant d'imprimer, mesurer la hauteur du X1206 avec ses accus, la carte "
          "Thermal-90 et les lampes. Les données d'impression sont un ZIP (env. 17 Mo) : MoveEye le télécharge depuis GitHub la première fois et "
          "n'accepte qu'exactement ce fichier (somme de contrôle SHA-256). 5.4 reste le standard. Voir une pièce seule (5.4 et v6) : toucher "
          "la pièce → «Afficher seulement cette pièce» ou la toucher deux fois ; «Toutes les pièces» ramène tout.",
    "it": "<b>Custodia v6 (beta – non testata):</b> scegliere «5.4 (standard) · v6 beta» in alto in Costruire – la nuova custodia in 3D, con pezzi, "
          "acquisti, stampa e montaggio. Non è ancora stampato nulla: prima di stampare misurare l'altezza dell'X1206 con le batterie, la scheda "
          "Thermal-90 e le lampade. I dati di stampa sono uno ZIP (circa 17 MB): MoveEye lo scarica da GitHub la prima volta e accetta solo "
          "esattamente questo file (checksum SHA-256). La 5.4 resta lo standard. Vedere un pezzo da solo (5.4 e v6): toccarlo → «Mostra solo "
          "questo pezzo» o toccarlo due volte; «Tutti i pezzi» riporta tutto.",
    "rm": "<b>Chascha v6 (beta – betg testada):</b> tscherner sura en Construir «5.4 (standard) · v6 beta» – la nova chascha en 3D, cun parts, "
          "cumpras, stampar e muntascha. Anc nagut n'è stampà: avant che stampar mesirar l'autezza dal X1206 cun ils accus, la platina Thermal-90 "
          "e las lampas. Las datas da stampa èn in ZIP (circa 17 MB): MoveEye al chargia l'emprima giada da GitHub e accepta mo exactamain questa "
          "datoteca (summa da controlla SHA-256). 5.4 resta il standard. Guardar ina part sulettamain (5.4 e v6): tutgar la part → «Mussar mo "
          "questa part» u tutgar duas giadas; «Tut las parts» porta enavos tut.",
}


# mw-v6standard (07.12.2026): the same paragraph when v6 is the standard (bau.json «gehaeuse_standard»)
_HELP6_STD = {
    "de": "<b>Gehäuse v6 (Standard):</b> Bauen zeigt ab Werk das Gehäuse v6 im 3D, dazu Teile, Einkauf, Drucken und Montage. Noch kein Teil "
          "ist gedruckt: zuerst ein Probestück drucken und vor dem Druck die Höhe des X1206 mit Akkus, die Thermal-90-Platine, die Lampen "
          "(Lochbild der LED-Sterne) und die Kühler-Löcher am Pi nachmessen. Die Druckdaten sind ein ZIP (ca. 19 MB): MoveEye holt es beim "
          "ersten Mal von GitHub und nimmt nur genau diese Datei (Prüfsumme SHA-256). Das ältere Gehäuse 5.4 bleibt wählbar: oben in Bauen "
          "«v6 (Standard) · 5.4 (ältere Version)». Ein Teil allein ansehen (v6 und 5.4): Teil antippen → «Nur dieses Teil zeigen» oder "
          "Doppeltipp auf das Teil; «Alle Teile» bringt alles zurück.",
    "en": "<b>Case v6 (standard):</b> Build shows the case v6 in 3D by default, with parts, shopping, printing and assembly. No part has been "
          "printed yet: print a test piece first and, before printing, measure the height of the X1206 with its cells, the Thermal-90 board, the "
          "lamps (hole pattern of the LED stars) and the cooler holes on the Pi. The print data are one ZIP (about 19 MB): MoveEye fetches it "
          "from GitHub the first time and only accepts exactly this file (checksum SHA-256). The older case 5.4 stays selectable: at the top of "
          "Build «v6 (standard) · 5.4 (older version)». To look at one part alone (v6 and 5.4): tap it → «Show only this part» or double-tap "
          "the part; «All parts» brings everything back.",
    "fr": "<b>Boîtier v6 (standard) :</b> Construire montre par défaut le boîtier v6 en 3D, avec pièces, achats, impression et montage. Aucune "
          "pièce n'est encore imprimée : imprimer d'abord une pièce d'essai et, avant l'impression, mesurer la hauteur du X1206 avec ses accus, "
          "la carte Thermal-90, les lampes (entraxe des trous des étoiles LED) et les trous du refroidisseur sur le Pi. Les données d'impression "
          "sont un ZIP (env. 19 Mo) : MoveEye le télécharge depuis GitHub la première fois et n'accepte qu'exactement ce fichier (somme de "
          "contrôle SHA-256). L'ancien boîtier 5.4 reste disponible : en haut de Construire «v6 (standard) · 5.4 (version précédente)». Voir "
          "une pièce seule (v6 et 5.4) : toucher la pièce → «Afficher seulement cette pièce» ou la toucher deux fois ; «Toutes les pièces» "
          "ramène tout.",
    "it": "<b>Custodia v6 (standard):</b> Costruire mostra di base la custodia v6 in 3D, con pezzi, acquisti, stampa e montaggio. Nessun pezzo è "
          "ancora stampato: stampare prima un pezzo di prova e, prima di stampare, misurare l'altezza dell'X1206 con le batterie, la scheda "
          "Thermal-90, le lampade (interasse dei fori delle stelle LED) e i fori del dissipatore sul Pi. I dati di stampa sono uno ZIP (circa "
          "19 MB): MoveEye lo scarica da GitHub la prima volta e accetta solo esattamente questo file (checksum SHA-256). La custodia precedente "
          "5.4 resta selezionabile: in alto in Costruire «v6 (standard) · 5.4 (versione precedente)». Vedere un pezzo da solo (v6 e 5.4): "
          "toccarlo → «Mostra solo questo pezzo» o toccarlo due volte; «Tutti i pezzi» riporta tutto.",
    "rm": "<b>Chascha v6 (standard):</b> Construir mussa da standard la chascha v6 en 3D, cun parts, cumpras, stampar e muntascha. Anc nagina "
          "part n'è stampada: l'emprim stampar in toc d'emprova e avant la stampa mesirar l'autezza dal X1206 cun ils accus, la platina "
          "Thermal-90, las lampas (distanza da las rusnas da las stailas LED) e las rusnas dal sfradentader sin il Pi. Las datas da stampa èn in "
          "ZIP (circa 19 MB): MoveEye al chargia l'emprima giada da GitHub e accepta mo exactamain questa datoteca (summa da controlla SHA-256). "
          "La chascha pli veglia 5.4 resta tschernibla: sura en Construir «v6 (standard) · 5.4 (versiun pli veglia)». Guardar ina part "
          "sulettamain (v6 e 5.4): tutgar la part → «Mussar mo questa part» u tutgar duas giadas; «Tut las parts» porta enavos tut.",
}
# 08.12.2026 (Besitzer): only v6 is offered - without the sentences about 5.4, with the complete shopping list
_HELP6_NUR = {
    "de": "<b>Gehäuse v6:</b> Bauen zeigt das Gehäuse v6 im 3D, dazu Teile, Einkauf (eine vollständige Liste für ein Gerät, je Paket "
          "Basis / Komplett / Autark mit Gesamtpreis), Drucken und Montage. Noch kein Teil ist gedruckt: zuerst ein Probestück drucken und vor "
          "dem Druck die Höhe des X1206 mit Akkus, die Thermal-90-Platine, die Lampen (Lochbild der LED-Sterne) und die Kühler-Löcher am Pi "
          "nachmessen. Die Druckdaten sind ein ZIP (ca. 19 MB): MoveEye holt es beim ersten Mal von GitHub und nimmt nur genau diese Datei "
          "(Prüfsumme SHA-256). Ein Teil allein ansehen: Teil antippen → «Nur dieses Teil zeigen» oder Doppeltipp auf das Teil; «Alle Teile» "
          "bringt alles zurück.",
    "en": "<b>Case v6:</b> Build shows the case v6 in 3D, with parts, shopping (one complete list for a device, per package Basic / "
          "Complete / Autonomous with the total price), printing and assembly. No part has been printed yet: print a test piece first and, "
          "before printing, measure the height of the X1206 with its cells, the Thermal-90 board, the lamps (hole pattern of the LED stars) and "
          "the cooler holes on the Pi. The print data are one ZIP (about 19 MB): MoveEye fetches it from GitHub the first time and only accepts "
          "exactly this file (checksum SHA-256). To look at one part alone: tap it → «Show only this part» or double-tap the part; «All parts» "
          "brings everything back.",
    "fr": "<b>Boîtier v6 :</b> Construire montre le boîtier v6 en 3D, avec pièces, achats (une liste complète pour un appareil, par kit "
          "Base / Complet / Autonome avec le prix total), impression et montage. Aucune pièce n'est encore imprimée : imprimer d'abord une "
          "pièce d'essai et, avant l'impression, mesurer la hauteur du X1206 avec ses accus, la carte Thermal-90, les lampes (entraxe des "
          "trous des étoiles LED) et les trous du refroidisseur sur le Pi. Les données d'impression sont un ZIP (env. 19 Mo) : MoveEye le "
          "télécharge depuis GitHub la première fois et n'accepte qu'exactement ce fichier (somme de contrôle SHA-256). Voir une pièce seule : "
          "toucher la pièce → «Afficher seulement cette pièce» ou la toucher deux fois ; «Toutes les pièces» ramène tout.",
    "it": "<b>Custodia v6:</b> Costruire mostra la custodia v6 in 3D, con pezzi, acquisti (una lista completa per un apparecchio, per "
          "pacchetto Base / Completo / Autonomo con il prezzo totale), stampa e montaggio. Nessun pezzo è ancora stampato: stampare prima un "
          "pezzo di prova e, prima di stampare, misurare l'altezza dell'X1206 con le batterie, la scheda Thermal-90, le lampade (interasse dei "
          "fori delle stelle LED) e i fori del dissipatore sul Pi. I dati di stampa sono uno ZIP (circa 19 MB): MoveEye lo scarica da GitHub la "
          "prima volta e accetta solo esattamente questo file (checksum SHA-256). Vedere un pezzo da solo: toccarlo → «Mostra solo questo "
          "pezzo» o toccarlo due volte; «Tutti i pezzi» riporta tutto.",
    "rm": "<b>Chascha v6:</b> Construir mussa la chascha v6 en 3D, cun parts, cumpras (ina glista cumpletta per in apparat, per pachet "
          "Basa / Cumplet / Autarc cun il pretsch total), stampar e muntascha. Anc nagina part n'è stampada: l'emprim stampar in toc d'emprova "
          "e avant la stampa mesirar l'autezza dal X1206 cun ils accus, la platina Thermal-90, las lampas (distanza da las rusnas da las "
          "stailas LED) e las rusnas dal sfradentader sin il Pi. Las datas da stampa èn in ZIP (circa 19 MB): MoveEye al chargia l'emprima "
          "giada da GitHub e accepta mo exactamain questa datoteca (summa da controlla SHA-256). Guardar ina part sulettamain: tutgar la part "
          "→ «Mussar mo questa part» u tutgar duas giadas; «Tut las parts» porta enavos tut.",
}
if (GEH_BAU.get("gehaeuse_standard") or {}).get("id") == "v6":
    _HELP6 = _HELP6_STD
    if ((GEH_BAU.get("gehaeuse_standard") or {}).get("aeltere") or {}).get("angeboten") is False:
        _HELP6 = _HELP6_NUR
# real-haube-v6 (09.12.2026): the two toggle buttons «Haube» / «Halterung» (both off when «Build» opens)
_HELP6_TG = {
    "de": " Die Knöpfe «Haube» und «Halterung» bei den Ansicht-Knöpfen blenden die Transport-Haube (34, 35; noch nicht erprobt) und "
          "den Halter hinten (37, Standard) im 3D ein oder aus – beim Öffnen sind beide aus. Den seitlichen Halter (18) zeigt die Teileliste («im 3D zeigen»).",
    "en": " The buttons «Hood» and «Mounting bracket» next to the view controls show or hide the transport hood (34, 35; not yet tried out) "
          "and the rear holder (37, standard) in 3D – both are off when the page opens. The side holder (18) is shown from the parts list («show in 3D»).",
    "fr": " Les boutons «Capot» et «Support» à côté des commandes de vue affichent ou masquent le capot de transport (34, 35 ; pas encore "
          "testé) et le support arrière (37, standard) en 3D – les deux sont désactivés à l'ouverture. Le support latéral (18) s'affiche depuis la liste des pièces.",
    "it": " I pulsanti «Cappuccio» e «Supporto» accanto ai comandi della vista mostrano o nascondono il cappuccio di trasporto (34, 35; non "
          "ancora provato) e il supporto posteriore (37, standard) in 3D – all'apertura sono entrambi spenti. Il supporto laterale (18) si mostra dall'elenco dei pezzi.",
    "rm": " Ils buttuns «Chapitscha» e «Tegnider» sper ils buttuns da la vista mussan u zuppentan la chapitscha da transport (34, 35; anc "
          "betg empruvada) ed il tegnider davos (37, standard) en 3D – cun avrir èn omadus deactivads. Il tegnider lateral (18) mussa la glista da las parts.",
}
# real-werkstatt-mehrfach (10.12.2026): several parts selected, only the selection
_HELP6_MS = {
    "de": " <b>Mehrere Teile:</b> jedes Antippen im 3D nimmt ein Teil in die Auswahl oder wieder heraus (blau markiert); ebenso die Häkchen "
          "in der Teileliste und die Gruppen-Knöpfe (z. B. «Klebehalter», «Kopf»). «Nur Auswahl» zeigt nur die ausgewählten Teile, «Auswahl "
          "leeren» hebt alles auf; Explosion und durchsichtig wirken weiter.",
    "en": " <b>Several parts:</b> each tap in 3D adds a part to the selection or removes it again (marked blue); the same with the ticks in "
          "the parts list and the group buttons (e.g. «Adhesive holders», «Head parts»). «Only the selection» shows only the selected parts, "
          "«Clear the selection» removes everything; explode and see-through keep working.",
    "fr": " <b>Plusieurs pièces :</b> chaque toucher en 3D ajoute une pièce à la sélection ou la retire (marquée en bleu) ; de même les coches "
          "de la liste des pièces et les boutons de groupe (p. ex. «Supports collés», «Tête»). «Seulement la sélection» n'affiche que les "
          "pièces sélectionnées, «Vider la sélection» annule tout ; l'éclatement et la transparence restent actifs.",
    "it": " <b>Più pezzi:</b> ogni tocco in 3D aggiunge un pezzo alla selezione o lo toglie (segnato in blu); lo stesso con le spunte "
          "nell'elenco dei pezzi e i pulsanti di gruppo (p. es. «Supporti incollati», «Testa»). «Solo la selezione» mostra solo i pezzi "
          "selezionati, «Svuotare la selezione» annulla tutto; esploso e trasparenza continuano a funzionare.",
    "rm": " <b>Pliras parts:</b> mintga tutgada en 3D prenda ina part en la selecziun u l'allontanescha puspè (marcada blau); il medem cun "
          "ils marcs en la glista da las parts ed ils buttuns da gruppa (p. ex. «Tegnaders encollads», «Chau»). «Mo la selecziun» mussa mo "
          "las parts tschernidas, «Svidar la selecziun» annullescha tut; explosiun e transparenza funcziunan vinavant.",
}
# real-build-kopf (13.12.2026): move the head (like Sim 3.100.0)
_HELP6_KOPF = {
    "de": " <b>Kopf bewegen:</b> die Schieber «Schwenken» und «Neigen» stellen die Servos ein – Drehteller und Bügel drehen beim Schwenken "
          "mit, Kopf, Kamera, Wärmebild und Lampen zusätzlich beim Neigen (um die echten Achsen). Neigen ±70° wie eingebaut, Schwenken nach "
          "dem Servo in den Einstellungen (180° = ±90°, 280° = ±140°). Teile, die aneinanderstossen, leuchten rot; «⟲ Grundstellung» bringt "
          "den Kopf zurück in die Transportstellung (0° / 0°). Mit «Haube» sieht man, dass die Transport-Haube den Kopf sperrt.",
    "en": " <b>Move the head:</b> the sliders «Pan» and «Tilt» set the servos – turntable and yokes turn when panning, head, camera, "
          "thermal camera and lamps also when tilting (about the real axes). Tilt ±70° as built, pan as the servo in the settings (180° = "
          "±90°, 280° = ±140°). Parts that touch light up red; «⟲ Home position» brings the head back to the transport position (0° / 0°). "
          "With «Hood» you see that the transport hood locks the head.",
    "fr": " <b>Bouger la tête :</b> les curseurs «Pivoter» et «Incliner» règlent les servos – le plateau et les étriers tournent en pivotant, "
          "la tête, la caméra, la caméra thermique et les lampes aussi en inclinant (autour des vrais axes). Inclinaison ±70° comme monté, "
          "pivotement selon le servo des réglages (180° = ±90°, 280° = ±140°). Les pièces qui se touchent s'allument en rouge ; «⟲ Position "
          "de base» ramène la tête en position de transport (0° / 0°). Avec «Capot», on voit que le capot de transport bloque la tête.",
    "it": " <b>Muovere la testa:</b> i cursori «Rotazione» e «Inclinazione» regolano i servo – piatto e staffe girano con la rotazione, "
          "testa, telecamera, termocamera e lampade anche con l'inclinazione (attorno agli assi veri). Inclinazione ±70° come montato, "
          "rotazione secondo il servo nelle impostazioni (180° = ±90°, 280° = ±140°). I pezzi che si toccano si illuminano di rosso; "
          "«⟲ Posizione di base» riporta la testa nella posizione di trasporto (0° / 0°). Con «Cappuccio» si vede che il cappuccio blocca la testa.",
    "rm": " <b>Mover il chau:</b> ils cursurs «Sguazzar» e «Pender» regleschan ils servos – il plat ed ils manetschs sa volvan cun "
          "sguazzar, il chau, la camera, la camera termica e las cazzolas er cun pender (enturn ils vairs axs). Pender ±70° sco montà, "
          "sguazzar tenor il servo en ils parameters (180° = ±90°, 280° = ±140°). Parts che tutgan s'illumineschan cotschen; «⟲ Posiziun "
          "da basa» maina il chau enavos en la posiziun da transport (0° / 0°). Cun «Chapitscha» vesas che la chapitscha bloccha il chau.",
}
_HELP6 = {L_: _HELP6[L_] + _HELP6_TG[L_] + _HELP6_MS[L_] + _HELP6_KOPF[L_] for L_ in _HELP6}


def _help6(doc, lang):
    i = doc.find('<section id="case"')
    if i < 0 or 'id="case-v6"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="case-v6">' + _HELP6[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_6 = HELP_PAGE.find('<div lang="en">')
if _hp_en_6 > 0:
    HELP_PAGE = _help6(HELP_PAGE[:_hp_en_6], "de") + _help6(HELP_PAGE[_hp_en_6:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help6(HELP_X[_L], _L)


def geh6_selftest():
    import hashlib
    B = GEH6_BETA
    assert B.get("download") and all(B["download"][k_] == GEH6_PIN[k_] for k_ in ("tag", "datei", "groesse", "sha256", "url")), "pin = data"
    assert re.fullmatch(r"geh6-beta-\d{1,3}", GEH6_PIN["tag"]) and GEH6_PIN["url"] == "https://github.com/DonElektro/MotionWatch/releases/download/%s/%s" % (GEH6_PIN["tag"], GEH6_PIN["datei"]), "release address"
    assert re.fullmatch(r"[0-9a-f]{64}", GEH6_PIN["sha256"]) and 0 < GEH6_PIN["groesse"] < 64 << 20, "pin"
    # mw-v6standard: bau.json says which case is the standard; the number of the case track follows it (6.x = v6, 5.x = 5.4)
    assert geh6_std() == str(GEH_BAU.get("version", "")).startswith("6."), "case track number and standard case (bau.json) fit together"
    if geh6_std():
        _a = GEH_BAU["gehaeuse_standard"].get("aeltere") or {}
        assert _a.get("id") == "v5" and str(_a.get("version", "")).startswith("5.") and _a.get("version") == GEH_BAU.get("version_v5"), "5.4 stays as the older version"
        assert all(str((_a.get("name") or {}).get(L_, "")).strip() for L_ in ("de", "en", "fr", "it", "rm")), "older version: 5 languages"
        # 08.12.2026: the complete v6 list per package (no line twice, every line priced, the total = the lines)
        for p_ in geh6_pakete():
            ids_ = [b_["id"] for b_ in p_["zeilen"] + p_["extras"]]
            assert len(ids_) == len(set(ids_)) and not set(ids_) & set(B.get("einkauf_ohne") or []), ("package", p_["id"])
            assert all(isinstance(b_.get("preis"), (int, float)) for b_ in p_["zeilen"]), ("price", p_["id"])
            assert abs(p_["summe"] - sum(b_["preis"] for b_ in p_["zeilen"])) < 0.01 and any(b_["id"] == "pi5" for b_ in p_["zeilen"]), ("total", p_["id"])
        if geh6_nur():
            assert "S.nur" in GEH6_JS and 'id="case-v6"' in HELP_PAGE and "5.4" not in _HELP6["de"], "only v6 offered"
    assert re.fullmatch(r"[0-9a-f]{64}", GEH6_GLB["sha256"]) and GEH6_GLB["url"] == GEH6_PIN["url"].rsplit("/", 1)[0] + "/" + GEH6_GLB["datei"], "model pin"
    ids = {e["id"] for e in GEH6_M3["teile"]}
    assert {"haube", "stopfen", "halter", "halter_hinten"} <= ids and 'TG6 = {haube: ["haube", "stopfen"], regen: ["regenhaube", "u_teil", "gummiband"], halterung: ["halter_hinten"], seitlich: ["halter"]}' in GEH6_3D, "toggles: hood + holder in the model"
    assert "B.tg6 = {haube: false, regen: false, halterung: false}" in GEH6_JS and "v6-tg-" in GEH6_JS, "toggles off when the page opens"
    assert "v6-k-pan" not in GEH6_JS and '"v6-k-" + a' in GEH6_JS and "B.api.kopf6" in GEH6_3D and "k6mat(id)" in GEH6_3D, "real-build-kopf: sliders + movement"
    assert all(i in {e_["id"] for e_ in GEH6_M3.get("teile", [])} for i in ("balls", "bearing", "pin", "tube", "head", "yoke", "haube")) and geh6_kopf()["tilt"] == 70, "real-build-kopf: axes from the model"
    _g = {g_["id"]: g_["teile"] for g_ in geh6_gruppen()}
    assert _g.get("kleb") == ["kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam"] and {"base", "pan", "tilt", "druck", "kauf"} <= set(_g), "selection groups"
    assert not set(GEH6_UMSCHALT) & set(_g["druck"] + _g["base"]) and all(g_[1] in GEH6_TX for g_ in GEH6_GRUPPEN), "selection groups: toggles apart, texts"
    assert "B.ms6 = []; B.only6 = false;" in GEH6_JS and "B.onTap6(id, true)" in GEH6_3D and "frameSel()" in GEH6_3D, "selection: several parts"
    assert 'L.glbu + "?v=" + encodeURIComponent(L.glb || "")' in GEH6_3D and 'glbu: "/build/gehaeuse_v6_beta.glb"' in GEH6_3D, "model URL carries the SHA-256 (browser cache)"
    assert {t_["modell"] for t_ in B["teile"]} <= ids and all(set(s_["teile"]) <= ids for s_ in B["schritte"]), "model parts"
    for k_ in GEH6_TX:
        assert DE.get(k_) and all(TRX[L_].get(k_) for L_ in ("fr", "it", "rm")), k_
    for L_ in ("de", "en", "fr", "it", "rm"):
        for x in [B["titel"], B["hinweis"], B["masse"]] + list(B["nachmessen"]) + [t_["name"] for t_ in B["teile"]] + [s_["titel"] for s_ in B["schritte"]]:
            assert str(x.get(L_, "")).strip(), ("language", L_)
    html = geh_page()
    for x in ('"v6beta"', "g6Set", "/build/gehaeuse_v6_beta.glb", "paint6", 'zip: "/build/v6beta.zip"', "big.href = LN[B.ln].zip", "#g6-warn"):   # real-v7-beta1: ZIP address per line
        assert x in html, x
    assert "/*GEH6" not in html, "placeholders"
    assert 'id="case-v6"' in HELP_PAGE and all('id="case-v6"' in HELP_X.get(L_, 'id="case-v6"') for L_ in ("fr", "it", "rm")), "manual"
    off = geh_page(off={"raw": "", "kit": "", "glb": "", "imports": {}})
    assert "window.G6 = null" in off, "offline file without v6"
    alt = []
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simulator3d", "inhalte", "gehaeuse")
    if os.path.isfile(os.path.join(src, "v6_beta.json")):   # in the repository: the same data as the simulator (warning only)
        with open(os.path.join(src, "v6_beta.json"), encoding="utf-8") as f_:
            j_ = json.load(f_)
        if {k_: v for k_, v in j_.items() if not k_.startswith("_")} != B:
            alt.append("v6_beta.json")
        try:
            with open(os.path.join(src, "gehaeuse_v6_beta.glb"), "rb") as f_:
                if hashlib.sha256(f_.read()).hexdigest() != GEH6_GLB["sha256"]:
                    alt.append("gehaeuse_v6_beta.glb")
        except OSError:
            alt.append("gehaeuse_v6_beta.glb")
    if alt:
        return "WARNING – case v6 beta: %s differ from 639vd – werkzeuge/gehaeuse_v6_beta.py --daten (comes with the next MoveEye release)" % ", ".join(alt)
    return "Build: case v6 %s (%d print parts, %d steps, ZIP %s pinned with SHA-256)" % ("only (5.4 not offered)" if geh6_nur() else "standard, 5.4 older version" if geh6_std() else "beta next to 5.4",
                                                                                         len(B["teile"]), len(B["schritte"]), GEH6_PIN["tag"])


SELFTEST_EXTRA.append(("Build: case v6 beta (data, model, pinned ZIP, page)", geh6_selftest))
'''
zd_exec(GEH6_PY and "\n" * 41 + GEH6_PY, "639wd_gehaeuse_v6_beta.py")   # 41 = the line before «GEH6_PY = r'''»: the line numbers are those of this file
