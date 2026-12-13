#@ MoveEye – Teil 639zzzzzzzzzzs: «🐬 Flipper Zero» als Fernbedienung und Alarm-Pager (Paket 1, Besitzer 12.12.2026): Verbindung über Bluetooth LE (Serial-Dienst der offiziellen Firmware), Alarm sofort (vibriert), Status alle N s, Befehle (Schutz Aus / Wachsam / Voll, Licht, Gäste erwartet, Kopf Schritt / feste Richtung), stille Meldung bei Abbruch, neu verbinden, Signalstärke; App herunterladen und per USB aufspielen; Paket 2 (13.12.2026): Funk-Klingeln 433 / 868 MHz über den Flipper (anlernen, je Klingel die Auslöser, «Jetzt läuten», nur feste Codes). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: _ra_639zzzzzzzzzzs_flipper() (ROLE_HOOKS), _639zzzzzzzzzzs_routes() (ROUTE_HOOKS: /api/flipper (POST), /api/flipper/app),
#@    _flp_animal() (ANIMAL_HOOKS, 639zz), flp_handle_line(), flp_status_line(), flp_alarm(), flp_start(), flp_fap_bytes() (App aus
#@    639zzzzzzzzzzs_flipper_fap / Zusatz-ZIP), flp_state() (eindeutige Anzeige: verbunden · gekoppelt ✓ / nicht gekoppelt / App antwortet nicht),
#@    Paket 2: flp_bells_ring() (aus flp_alarm), _flp_rf_line() (RF|… vom Flipper), flp_bell_api() (POST /api/flipper action bell_*), flp_bells()
#@ Überschreibt: App._build_section (639zzzzzzzzx), rest_tick (639zzzzzzzzx)
#@ Startet: –
#@ Tests: werkzeuge/flipper_test.py, flp_selftest
#@ Entscheide: Flipper Zero als Fernbedienung und Alarm-Pager, 3 Pakete (hier Paket 1), Schutz aus per Flipper immer ohne PIN, nur mit
#@    offener App, Bluetooth: Flipper vor GoPro, Alarm ab Werk unter 2 s, Status ab Werk alle 30 s, Anwesenheit über das Signal ab Werk
#@    aus (Besitzer 12.12.2026, Fragebögen Flipper); Paket 2 Funk-Klingeln 433 + 868 MHz, mehrere Klingeln mit Namen, anlernen in
#@    MoveEye und im Menü der App, ab Werk nur bei «Mensch», je Ereignis und Klingel einstellbar, Testknopf, nur feste Codes, nur über die
#@    Firmware-API (Region), Codes auf dem Flipper (Besitzer 12./13.12.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebögen 12.12.2026, wörtlich zusammengefasst):
#   Firmware «Offiziell» 1.5.1 · «3 Pakete nacheinander» (hier Paket 1: Verbindung + Vibration + Status + Tasten) · Schutz aus per
#   Flipper «Immer ohne PIN» · Installation «Download in MoveEye, MoveEye spielt sie per USB auf» · Bluetooth «Flipper zuerst» (vor
#   GoPro / Lautsprecher) · App zu: «nur mit offener App» · Kopf: «Steuerkreuz Schritt für Schritt, Feste Richtungen» · Tempo
#   einstellbar, ab Werk unter 2 Sekunden · Anzeige Seite 1: Modus, letzte Meldung (Tier / Mensch, Richtung, «vor 3 Min.»), Akku,
#   Bluetooth + Signal; Seite 2: Temperatur, CO, Wetterwarnung, Akku + Laden / Solar, Störungen, Aufnahme / Gäste / Licht ·
#   Aktualisieren einstellbar, ab Werk alle 30 s · Alarme sofort · Abbruch: Flipper vibriert + «Keine Verbindung», MoveEye meldet
#   still aufs Handy, verbindet von selbst neu · Anwesenheit über die Signalstärke (Paket 1: nur messen, anzeigen, Einstellung aus).
#
# Protokoll: flipper/PROTOKOLL.md (Textzeilen UTF-8, «\n», höchstens 200 Byte, Felder durch «|», erstes Feld = Typ).
#   Pi -> Flipper  ST|… (Status), AL|id|art|richtung|text (Alarm, Antwort OK|id), CF|status_s|alarm_ms, DIRS|a,b,c, PONG
#   Flipper -> Pi  HI|ver, CMD|MODE|aus/wach/voll, CMD|LICHT, CMD|GAESTE, CMD|KOPF|dx|dy, CMD|ZIEL|name, GET, OK|id, PING
#
# Bluetooth LE (UNGEPRÜFT mit echtem Flipper – nachgeschaut in der offiziellen Firmware, targets/f7/ble_glue/services/
# serial_service_uuid.inc, und in der Flipper-App für Android, 12.12.2026):
#   Merkmale (Firmware 1.5.1, flipper/PROTOKOLL.md der App): 19ed82ae-ed21-4c9d-4145-228e62fe0000 = Pi -> Flipper (write),
#   …61fe0000 = Flipper -> Pi (indicate, abonnieren), …63fe0000 Flusskontrolle, …64fe0000 RPC-Status (nie schreiben). MoveEye sucht
#   die Merkmale in ALLEN Diensten (die Dienst-UUID muss nicht stimmen) und prüft ihre Eigenschaften (sind 61 / 62 vertauscht, stimmt
#   es trotzdem).
#   …63fe0000 = Flusskontrolle (freier Puffer im Flipper, uint32 big-endian, lesen / notify) – MoveEye schickt nie mehr als frei ist.
#   Die App startet das Serial-Profil (ble_profile_serial, bt_profile_start); der Flipper kann dabei eine leicht andere Adresse zeigen
#   (mac_xor) – darum «Suchen» bei offener App.
#   Koppeln: die App verlangt eine authentisierte Verbindung – der Flipper zeigt beim Koppeln eine 6-stellige Zahl (Passkey), die
#   einmal in MoveEye eingegeben wird (bluetoothctl, Agent «KeyboardOnly», dann «trust»). «Ohne PIN» (Wunsch des Besitzers) lässt
#   die Firmware nicht zu. Danach verbindet MoveEye ohne Zahl.
#   Nach dem Verbinden schickt MoveEye nichts, bis HI|… kommt (bis dahin hängt die RPC-Sitzung der Firmware am Dienst).
# Bluetooth-Vorrang (Besitzer «Flipper zuerst»): MoveEye sucht nie gleichzeitig mit der GoPro-Suche (wartet höchstens 15 s, dann
#   sucht der Flipper trotzdem); «InProgress» / «busy» von BlueZ beim Verbinden -> nach 2 s nochmals, nicht nach der langen Pause.
#   Eine laufende GoPro- oder Lautsprecher-Verbindung bleibt (BlueZ kann mehrere gleichzeitig) – erst wenn der Adapter keine zweite
#   Verbindung annimmt, muss die GoPro weichen (in Paket 1 nur so beschrieben; die GoPro-Teile sind unverändert).
# Schutz «Aus» per Flipper ohne PIN (Besitzer «Immer ohne PIN»): wie die Knöpfe am Gerät und MQTT kein Weg des Browsers –
#   die Liste web_disarms (Teil 135) betrifft ihn nicht. Gekoppelt wird nur vom Administrator.
# Alarme: aus der Liste ALERTS (Teil 020, dieselben Alarme wie im Browser, also auch nur bei «Alarm im Browser» an, ab Werk an) –
#   eigener Faden, der auf ALERTS_COND wartet: keine Hülle um push_alert (Schutz / Alarm bleiben unberührt). Tiere (Regel «melden»,
#   nur bei Schutz an, nicht bei «Gäste erwartet») über die Liste ANIMAL_HOOKS von Teil 639zz: AL|id|tier|Richtung|Tiername, die
#   Richtung aus Kopf + Stelle im Bild (eigener Faden, die Kamera-Schleife wartet nie auf Bluetooth).
# Programmtext in der Zusatz-ZIP (FLIPPER_PY, zd_exec): gehört nicht zu Start, Schutz, Alarm oder Update – ohne ZIP fehlt nur der Flipper.
# ----------------------------------------------------------------------------
FLP_SECTION = "Flipper Zero"
FLP_DEF = {"flipper_on": False, "flipper_addr": "", "flipper_status_s": 30.0, "flipper_alarm_ms": 1500.0, "flipper_head_step": 5.0,
           "flipper_presence": False, "flipper_presence_dbm": -70.0,
           # Paket 2 (Besitzer 13.12.2026): Funk-Klingeln über den Flipper - an bei Alarm, je Klingel die Auslöser (ab Werk nur «Mensch»)
           "flipper_bell_on": True, "flipper_bell_gap_s": 20.0, "flipper_bells": []}
for _k, _v in FLP_DEF.items():                           # lists: each its own copy (CFG, DEFAULTS, FACTORY_CFG never share one)
    for _d in (CFG, DEFAULTS, FACTORY_CFG):
        _d.setdefault(_k, list(_v) if isinstance(_v, list) else _v)
USER_SETTINGS_DENY.update(FLP_DEF); APPKEY_DENY_KEYS.update(FLP_DEF); LOCK_DENY_KEYS.update(FLP_DEF)
FLP_PATHS = ("/api/flipper", "/api/flipper/app")
APPKEY_DENY_PATHS.update(FLP_PATHS)
LOCK_DENY_PATHS.update(FLP_PATHS)

TOGGLES.extend([
    (FLP_SECTION, "flipper_on", "Use the Flipper Zero (remote control and alarm pager)"),
    (FLP_SECTION, "flipper_presence", "Presence by the Bluetooth signal (Flipper near = you are there; package 1: only shown)"),
    (FLP_SECTION, "flipper_bell_on", "Ring the radio bells at an alarm (Flipper)"),
])
SLIDERS.extend([
    (FLP_SECTION, "flipper_status_s", "Flipper: status every (s)", 5, 300, 5),
    (FLP_SECTION, "flipper_alarm_ms", "Flipper: alarm there within (ms)", 500, 5000, 100),
    (FLP_SECTION, "flipper_head_step", "Flipper: head step (%)", 1, 20, 1),
    (FLP_SECTION, "flipper_presence_dbm", "Flipper: near from signal (dBm)", -100, -30, 5),
    (FLP_SECTION, "flipper_bell_gap_s", "Flipper: same bell again after (s)", 0, 300, 5),
])
TEXTS.append((FLP_SECTION, "flipper_addr", "Flipper: Bluetooth address (filled in when pairing)", "str", None))
SECTIONS.append(FLP_SECTION)
SECTIONS_OWN_CONTENT.add(FLP_SECTION)
MENU_TITLES.setdefault(FLP_SECTION, FLP_SECTION)
TK_SUB_ICONS[FLP_SECTION] = "🐬"
SIMPLE_SECTIONS.add(FLP_SECTION)
for _g in TK_GROUPS:
    if _g[0] == "extras" and FLP_SECTION not in _g[2]:
        _g[2].append(FLP_SECTION)

# key = English text: (Deutsch, Français, Italiano, Rumantsch) - outside the literal, so that German stays in the main file
_HX_FLP = {
    "Flipper Zero": ("Flipper Zero", "Flipper Zero", "Flipper Zero", "Flipper Zero"),
    "Use the Flipper Zero (remote control and alarm pager)": (
        "Flipper Zero benutzen (Fernbedienung und Alarm-Pager)", "Utiliser le Flipper Zero (télécommande et bipeur d’alarme)",
        "Usare il Flipper Zero (telecomando e cercapersone d’allarme)", "Duvrar il Flipper Zero (telecumond e pager d’alarm)"),
    "Presence by the Bluetooth signal (Flipper near = you are there; package 1: only shown)": (
        "Anwesenheit über das Bluetooth-Signal (Flipper nah = du bist da; Paket 1: nur angezeigt)",
        "Présence par le signal Bluetooth (Flipper proche = tu es là ; paquet 1 : seulement affiché)",
        "Presenza dal segnale Bluetooth (Flipper vicino = sei qui; pacchetto 1: solo mostrato)",
        "Preschientscha tras il signal Bluetooth (Flipper datiers = ti es qua; pachet 1: mo mussà)"),
    "Flipper: status every (s)": ("Flipper: Status alle (s)", "Flipper : état toutes les (s)", "Flipper: stato ogni (s)", "Flipper: status mintga (s)"),
    "Flipper: alarm there within (ms)": ("Flipper: Alarm da innert (ms)", "Flipper : alarme arrivée en (ms)", "Flipper: allarme arrivato entro (ms)",
                                         "Flipper: alarm là entaifer (ms)"),
    "Flipper: head step (%)": ("Flipper: Kopf-Schritt (%)", "Flipper : pas de la tête (%)", "Flipper: passo della testa (%)", "Flipper: pass dal chau (%)"),
    "Flipper: near from signal (dBm)": ("Flipper: nah ab Signal (dBm)", "Flipper : proche dès le signal (dBm)", "Flipper: vicino dal segnale (dBm)",
                                        "Flipper: datiers a partir dal signal (dBm)"),
    "Flipper: Bluetooth address (filled in when pairing)": ("Flipper: Bluetooth-Adresse (kommt beim Koppeln)", "Flipper : adresse Bluetooth (remplie au couplage)",
                                                            "Flipper: indirizzo Bluetooth (compilato all’accoppiamento)",
                                                            "Flipper: adressa Bluetooth (vegn emplenida cun cupplar)"),
    "flp-what": ("Der Flipper Zero als Fernbedienung und Alarm-Pager: er vibriert sofort bei einem Alarm, zeigt den Zustand und schaltet "
                 "Schutz, Licht und «Gäste erwartet», dreht den Kopf. Nur mit offener App «MoveEye» auf dem Flipper.",
                 "Le Flipper Zero comme télécommande et bipeur d’alarme : il vibre tout de suite à une alarme, montre l’état, commande la "
                 "protection, la lumière et « Invités attendus », tourne la tête. Seulement avec l’app « MoveEye » ouverte sur le Flipper.",
                 "Il Flipper Zero come telecomando e cercapersone d’allarme: vibra subito a un allarme, mostra lo stato, comanda protezione, "
                 "luce e «Ospiti attesi», gira la testa. Solo con l’app «MoveEye» aperta sul Flipper.",
                 "Il Flipper Zero sco telecumond e pager d’alarm: el vibrescha immediat tar in alarm, mussa il stadi, cumonda protecziun, "
                 "glisch e «Giasts spetgads», volva il chau. Mo cun l’app «MoveEye» averta sin il Flipper."),
    "flp-guide": ("Auf dem Flipper: Apps → Bluetooth → MoveEye öffnen, dann hier «Suchen», den Flipper wählen und «Koppeln». Beim ersten "
                  "Koppeln zeigt der Flipper eine 6-stellige Zahl – die einmal hier eingeben (die Firmware verlangt sie), danach nie mehr.",
                  "Sur le Flipper : Apps → Bluetooth → ouvrir MoveEye, puis ici « Rechercher », choisir le Flipper et « Coupler ». Au premier "
                  "couplage, le Flipper affiche un nombre à 6 chiffres – le saisir une fois ici (le firmware l’exige), ensuite plus jamais.",
                  "Sul Flipper: Apps → Bluetooth → apri MoveEye, poi qui «Cerca», scegli il Flipper e «Accoppia». Al primo accoppiamento il "
                  "Flipper mostra un numero di 6 cifre – inseriscilo una volta qui (il firmware lo richiede), poi mai più.",
                  "Sin il Flipper: Apps → Bluetooth → avrir MoveEye, lura qua «Tschertgar», tscherner il Flipper e «Cupplar». Il emprim "
                  "cupplar mussa il Flipper in numer da 6 cifras – al endatar ina giada qua (il firmware al pretenda), suenter mai pli."),
    "Type the 6-digit number shown on the Flipper": ("Die 6-stellige Zahl eingeben, die der Flipper zeigt", "Saisis le nombre à 6 chiffres affiché sur le Flipper",
                                                     "Inserisci il numero di 6 cifre mostrato sul Flipper", "Endatar il numer da 6 cifras che il Flipper mussa"),
    "Send number": ("Zahl senden", "Envoyer le nombre", "Invia il numero", "Trametter il numer"),
    "pairing …": ("koppelt …", "couplage …", "accoppiamento …", "cuppla …"),
    "Paired – MoveEye connects now.": ("Gekoppelt – MoveEye verbindet jetzt.", "Couplé – MoveEye se connecte maintenant.", "Accoppiato – MoveEye si connette ora.",
                                       "Cupplà – MoveEye collia ussa."),
    "Pairing failed – app open? Try again.": ("Koppeln fehlgeschlagen – App offen? Nochmals versuchen.", "Échec du couplage – app ouverte ? Réessayer.",
                                              "Accoppiamento non riuscito – app aperta? Riprova.", "Cupplar betg reussì – app averta? Empruvar anc ina giada."),
    "the number has 6 digits": ("die Zahl hat 6 Ziffern", "le nombre a 6 chiffres", "il numero ha 6 cifre", "il numer ha 6 cifras"),
    "not paired - press «Pair» and type the number from the Flipper": (
        "nicht gekoppelt – «Koppeln» drücken und die Zahl vom Flipper eingeben", "non couplé – appuie sur « Coupler » et saisis le nombre du Flipper",
        "non accoppiato – premi «Accoppia» e inserisci il numero del Flipper", "betg cupplà – smatgar «Cupplar» ed endatar il numer dal Flipper"),
    "bluetoothctl is missing (sudo apt install bluez)": ("bluetoothctl fehlt (sudo apt install bluez)", "bluetoothctl manque (sudo apt install bluez)",
                                                         "manca bluetoothctl (sudo apt install bluez)", "bluetoothctl manca (sudo apt install bluez)"),
    "flp-usb": ("App per USB: den Flipper mit dem USB-Kabel an den Pi stecken (qFlipper zu), dann «App per USB aufspielen».",
                "App par USB : brancher le Flipper au Pi avec le câble USB (qFlipper fermé), puis « Installer l’app par USB ».",
                "App via USB: collega il Flipper al Pi con il cavo USB (qFlipper chiuso), poi «Installa l’app via USB».",
                "App per USB: attatgar il Flipper cun il cabel USB al Pi (qFlipper serrà), lura «Installar l’app per USB»."),
    "flp-nopin": ("Schutz «Aus» geht am Flipper ohne PIN (dein Entscheid) – darum koppelt nur der Administrator.",
                  "La protection « Arrêt » se fait sur le Flipper sans PIN (ta décision) – c’est pourquoi seul l’administrateur le couple.",
                  "La protezione «Spento» sul Flipper va senza PIN (tua decisione) – per questo solo l’amministratore lo accoppia.",
                  "La protecziun «Ora» va sin il Flipper senza PIN (tia decisiun) – perquai cuppla mo l’administratur."),
    "Search": ("Suchen", "Rechercher", "Cerca", "Tschertgar"),
    "searching …": ("sucht …", "recherche …", "ricerca …", "tschertga …"),
    "Pair": ("Koppeln", "Coupler", "Accoppia", "Cupplar"),
    "Forget": ("Vergessen", "Oublier", "Dimentica", "Emblidar"),
    "Reconnect": ("Neu verbinden", "Reconnecter", "Riconnetti", "Colliar danovamain"),
    "Connected": ("Verbunden", "Connecté", "Connesso", "Collià"),
    "not connected": ("nicht verbunden", "non connecté", "non connesso", "betg collià"),
    "connecting …": ("verbindet …", "connexion …", "connessione …", "collia …"),
    "switched off": ("ausgeschaltet", "désactivé", "disattivato", "deactivà"),
    "no Flipper paired yet": ("noch kein Flipper gekoppelt", "aucun Flipper couplé", "nessun Flipper accoppiato", "anc nagin Flipper cupplà"),
    "Signal": ("Signal", "Signal", "Segnale", "Signal"),
    "near": ("nah", "proche", "vicino", "datiers"),
    "far": ("fern", "loin", "lontano", "lontan"),
    "App on the Flipper": ("App auf dem Flipper", "App sur le Flipper", "App sul Flipper", "App sin il Flipper"),
    "Last alarm on the Flipper after": ("Letzter Alarm auf dem Flipper nach", "Dernière alarme sur le Flipper après", "Ultimo allarme sul Flipper dopo",
                                        "Ultim alarm sin il Flipper suenter"),
    "Download the app (.fap)": ("App herunterladen (.fap)", "Télécharger l’app (.fap)", "Scarica l’app (.fap)", "Telechargiar l’app (.fap)"),
    "Install the app by USB": ("App per USB aufspielen", "Installer l’app par USB", "Installa l’app via USB", "Installar l’app per USB"),
    "The app is missing – the additional data of MoveEye is incomplete (update).": (
        "Die App fehlt – die Zusatzdaten von MoveEye sind unvollständig (Update).",
        "L’app manque – les données supplémentaires de MoveEye sont incomplètes (mise à jour).",
        "L’app manca – i dati aggiuntivi di MoveEye sono incompleti (aggiornamento).",
        "L’app manca – las datas supplementaras da MoveEye èn incumplettas (actualisaziun)."),
    "App ready – it comes with MoveEye": ("App bereit – sie kommt mit MoveEye", "App prête – elle vient avec MoveEye",
                                          "App pronta – arriva con MoveEye", "App pronta – ella vegn cun MoveEye"),
    "paired ✓": ("gekoppelt ✓", "couplé ✓", "accoppiato ✓", "cupplà ✓"),
    "Connected, but not paired yet – press «Pair» and type the number from the Flipper": (
        "Verbunden, aber noch nicht gekoppelt – «Koppeln» drücken und die Zahl vom Flipper eingeben",
        "Connecté, mais pas encore couplé – appuie sur « Coupler » et saisis le nombre du Flipper",
        "Connesso, ma non ancora accoppiato – premi «Accoppia» e inserisci il numero del Flipper",
        "Collià, ma anc betg cupplà – smatgar «Cupplar» ed endatar il numer dal Flipper"),
    "Bluetooth connected – the app MoveEye on the Flipper does not answer: open it (Apps → Bluetooth → MoveEye) or install it first": (
        "Bluetooth verbunden – die App MoveEye auf dem Flipper antwortet nicht: öffnen (Apps → Bluetooth → MoveEye) oder zuerst aufspielen",
        "Bluetooth connecté – l’app MoveEye sur le Flipper ne répond pas : l’ouvrir (Apps → Bluetooth → MoveEye) ou d’abord l’installer",
        "Bluetooth connesso – l’app MoveEye sul Flipper non risponde: aprila (Apps → Bluetooth → MoveEye) o prima installala",
        "Bluetooth collià – l’app MoveEye sin il Flipper na respunda betg: l’avrir (Apps → Bluetooth → MoveEye) u l’installar l’emprim"),
    "No Flipper on USB – plug it in with the cable (qFlipper closed).": (
        "Kein Flipper an USB – mit dem Kabel einstecken (qFlipper zu).", "Pas de Flipper en USB – le brancher avec le câble (qFlipper fermé).",
        "Nessun Flipper su USB – collegalo con il cavo (qFlipper chiuso).", "Nagin Flipper vi da l’USB – l’attatgar cun il cabel (qFlipper serrà)."),
    "installing …": ("spielt auf …", "installation …", "installazione …", "installescha …"),
    "App installed on the Flipper (Apps → Bluetooth → MoveEye)": (
        "App auf dem Flipper (Apps → Bluetooth → MoveEye)", "App installée sur le Flipper (Apps → Bluetooth → MoveEye)",
        "App installata sul Flipper (Apps → Bluetooth → MoveEye)", "App installada sin il Flipper (Apps → Bluetooth → MoveEye)"),
    "USB install failed – try again (qFlipper closed?)": (
        "Aufspielen über USB fehlgeschlagen – nochmals versuchen (qFlipper zu?)", "Échec de l’installation USB – réessayer (qFlipper fermé ?)",
        "Installazione USB non riuscita – riprova (qFlipper chiuso?)", "Installaziun USB betg reussida – empruvar anc ina giada (qFlipper serrà?)"),
    "bleak missing - install it": ("«bleak» fehlt – installieren", "« bleak » manque – l’installer", "manca «bleak» – installalo", "«bleak» manca – installar"),
    "Install «bleak»": ("«bleak» installieren", "Installer « bleak »", "Installa «bleak»", "Installar «bleak»"),
    "no Bluetooth adapter": ("kein Bluetooth-Adapter", "pas d’adaptateur Bluetooth", "nessun adattatore Bluetooth", "nagin adapter Bluetooth"),
    "Flipper not found - is the app MoveEye open on it?": (
        "Flipper nicht gefunden – ist die App MoveEye darauf offen?", "Flipper introuvable – l’app MoveEye y est-elle ouverte ?",
        "Flipper non trovato – l’app MoveEye è aperta?", "Flipper betg chattà – è l’app MoveEye averta sin el?"),
    "the Flipper has no MoveEye serial service - open the app": (
        "Der Flipper zeigt den Dienst von MoveEye nicht – die App öffnen", "Le Flipper ne montre pas le service de MoveEye – ouvrir l’app",
        "Il Flipper non mostra il servizio di MoveEye – apri l’app", "Il Flipper na mussa betg il servetsch da MoveEye – avrir l’app"),
    "invalid address": ("ungültige Adresse", "adresse non valable", "indirizzo non valido", "adressa nunvalaivla"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore", "Mo per l’administratur"),
    "unknown action": ("unbekannte Aktion", "action inconnue", "azione sconosciuta", "acziun nunenconuschenta"),
    "Flipper Zero: connection lost – MoveEye reconnects by itself.": (
        "Flipper Zero: Verbindung weg – MoveEye verbindet von selbst neu.", "Flipper Zero : connexion perdue – MoveEye se reconnecte tout seul.",
        "Flipper Zero: connessione persa – MoveEye si riconnette da solo.", "Flipper Zero: colliaziun persa – MoveEye collia sez danovamain."),
    "Flipper lost": ("Flipper weg", "Flipper perdu", "Flipper perso", "Flipper pers"),
    "Person": ("Person", "Personne", "Persona", "Persuna"),
    "Warm body": ("Wärmekörper", "Corps chaud", "Corpo caldo", "Corp chaud"),
    "Movement": ("Bewegung", "Mouvement", "Movimento", "Moviment"),
    "Noise": ("Geräusch", "Bruit", "Rumore", "Canera"),
    "Change at the place": ("Veränderung am Platz", "Changement sur place", "Cambiamento sul posto", "Midada al lieu"),
    "left": ("links", "gauche", "sinistra", "sanester"),
    "right": ("rechts", "droite", "destra", "dretg"),
    "ahead": ("vorne", "devant", "davanti", "davant"),
    "Storm": ("Sturm", "Tempête", "Tempesta", "Stemprà"),
    # Paket 2: Funk-Klingeln (Besitzer 12./13.12.2026)
    "Ring the radio bells at an alarm (Flipper)": ("Funk-Klingeln bei Alarm läuten (Flipper)", "Faire sonner les sonnettes radio à une alarme (Flipper)",
                                                   "Suonare i campanelli radio a un allarme (Flipper)", "Far scalinar ils scalins radio tar in alarm (Flipper)"),
    "Flipper: same bell again after (s)": ("Flipper: dieselbe Klingel wieder nach (s)", "Flipper : même sonnette de nouveau après (s)",
                                           "Flipper: stesso campanello di nuovo dopo (s)", "Flipper: il medem scalin puspè suenter (s)"),
}
hx_register(_HX_FLP)
_FLP_EN = {"flp-what": "The Flipper Zero as remote control and alarm pager: it vibrates at once at an alarm, shows the state, switches the "
                       "protection, the light and «Guests expected» and turns the head. Only with the app «MoveEye» open on the Flipper.",
           "flp-guide": "On the Flipper: Apps → Bluetooth → open MoveEye, then «Search» here, choose the Flipper and «Pair». At the first "
                        "pairing the Flipper shows a 6-digit number – type it here once (the firmware asks for it), never again.",
           "flp-usb": "App by USB: plug the Flipper into the Pi with the USB cable (qFlipper closed), then «Install the app by USB».",
           "flp-nopin": "Protection «Off» works on the Flipper without a PIN (your decision) – that is why only the administrator pairs it.",
           "flp-bell-what": "Radio bells (433 / 868 MHz) over the Flipper: learn each bell once with its own button, then an alarm rings it "
                            "(by default only at «Person»). Only your own bells with a fixed code; the Flipper sends only in the bands allowed "
                            "in its region."}


# ROLE_HOOKS (P8e): only the administrator pairs / changes the Flipper (outside the literal: holds without the ZIP too)
def _ra_639zzzzzzzzzzs_flipper(role, path, method, d, perms=None):           # + 639zzzzzzzzzzs: only the administrator
    if role != "admin" and (path in FLP_PATHS or str(path or "").startswith("/api/flipper/")):
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzs_flipper)

FLIPPER_PY = r'''
import asyncio as _fasy

FLP_SVC = "8fe5b3d5-2e7f-4a98-2a48-7acc60fe0000"         # serial service of the firmware (only for the search; the characteristics count)
FLP_CH_A = "19ed82ae-ed21-4c9d-4145-228e62fe0000"         # Pi -> Flipper (RX of the Flipper: write)
FLP_CH_B = "19ed82ae-ed21-4c9d-4145-228e61fe0000"         # Flipper -> Pi (TX of the Flipper: indicate)
FLP_CH_FLOW = "19ed82ae-ed21-4c9d-4145-228e63fe0000"      # flow control: free buffer of the Flipper (uint32 big-endian)
FLP_LINE_MAX = 200
FLP_BACKOFF = (3, 5, 15, 30, 60)
FLP_LOST_PUSH_S = 20.0                                    # lost for longer than this: one quiet push
FLP_PUSH_GAP_S = 900.0                                    # at most one such push every 15 minutes
FLP_ADDR_RE = re.compile(r"^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$|^[0-9A-Fa-f-]{36}$")   # Linux MAC, macOS UUID
FLP_ALARM_KINDS = {"person": ("mensch", "Person"), "warm": ("mensch", "Warm body"), "prealarm": ("-", "Movement"),
                   "noise": ("-", "Noise"), "refscan": ("-", "Change at the place")}
FLP_MODES = {"aus": "off", "wach": "watch", "voll": "full"}
FLP_MODE_WORD = {"off": "aus", "watch": "wach", "full": "voll"}
FLP_USB_VIDPID = ("0483", "5740")                         # Flipper Zero (USB CDC: CLI)
FLP_FAP_DIR = "/ext/apps/Bluetooth"                      # app category «Bluetooth» (application.fam of the app)
FLP_FAP_DEST = FLP_FAP_DIR + "/moveeye.fap"

FLP = {"lock": threading.Lock(), "send_lock": threading.Lock(), "ev": threading.Event(), "thread": None, "athread": None,
       "factory": None, "bleak": None, "loop": None, "t": None, "connected": False, "connecting": False, "since": 0.0,
       "lost_t": 0.0, "lost_pushed": False, "push_t": 0.0, "next_try": 0.0, "fails": 0, "err": "", "buf": b"", "inq": deque(maxlen=50),
       "app": "", "rssi": None, "rssi_t": 0.0, "st_t": 0.0, "pending": {}, "queued": deque(maxlen=5), "seq": 0, "last_ms": None,
       "last_alarm": None, "sent": 0, "flow": None, "scan": {"running": False, "found": [], "err": ""}, "pairing": False,
       "usb": {"running": False, "msg": "", "ok": None}, "stop": False, "hi": False, "btctl": None,
       "pair": {"running": False, "need_pin": False, "msg": "", "ok": None, "pin": None, "t": 0.0},
       "bond": {"addr": "", "paired": None, "t": 0.0}, "bond_fn": None,
       # Paket 2: Funk-Klingeln (learn = Anlernen, rf_in = Liste vom Flipper RF|KL… bis RF|END, bell_t = zuletzt geläutet je Klingel)
       "learn": {"running": False, "msg": "", "ok": None, "id": "", "t": 0.0, "name": "", "freq": 0, "detail": ""},
       "rf_in": [], "bell_t": {}, "bell_msg": {"msg": "", "ok": None, "t": 0.0, "name": ""}}

# ---- Funk-Klingeln (Paket 2, Besitzer 12./13.12.2026) -----------------------------------------------------------------------------
#   «MoveEye-Alarm → Flipper → Funk-Klingel (433/868 MHz) und Flipper-Taste → Klingel; Auslöser pro Ereignis in den Einstellungen
#   wählbar; mehrere Klingeln mit je eigenem Ton (Codes einmal einlernen). Nur eigene Geräte, erlaubte Bänder.» · ab Werk: läutet nur
#   bei «Mensch», alles je Ereignis und Klingel einstellbar, Testknopf «Jetzt läuten» · Anlernen in MoveEye und im Menü der App.
#   Die Codes liegen auf dem Flipper (SD, /ext/apps_data/moveeye/klingeln/<id>.sub); MoveEye merkt sich nur Nummer, Name, Frequenz,
#   Protokoll und die Auslöser (CFG flipper_bells) - nie einen Code. Nur feste Codes (die App prüft und meldet Rolling-Code).
FLP_BELL_EV = ("mensch", "tier", "bewegung", "geraeusch", "platz")
FLP_BELL_LABEL = {"mensch": "Person", "tier": "Animal", "bewegung": "Movement", "geraeusch": "Noise", "platz": "Change at the place"}
FLP_BELL_OF = {"person": "mensch", "warm": "mensch", "animal": "tier", "prealarm": "bewegung", "noise": "geraeusch", "refscan": "platz"}
FLP_BELL_ID_RE = re.compile(r"^k[1-9][0-9]{0,2}$")
FLP_BELL_MAX = 32
FLP_BELL_LEARN_S = 75.0                                   # the app listens 60 s; then MoveEye gives up too
FLP_RF_ERR = {"rolling": "This remote sends a rolling code – the official firmware does not send it again. Only bells with a fixed code work.",
              "nosend": "Fixed code, but the firmware cannot send this protocol",
              "region": "This frequency is not allowed in the region of the Flipper",
              "timeout": "Nothing heard – go closer and hold the button of the bell longer",
              "stop": "Learning stopped", "full": "The Flipper already knows 32 bells", "sd": "SD card of the Flipper: error",
              "busy": "The Flipper is busy – try again", "unknown": "This bell is not on the Flipper (any more)",
              "tx": "Sending did not work"}
# the texts of the bells (de, fr, it, rm) only here in the data zip: the main file stays small (4.82.0); without the zip there are no
# bells either. The labels of the switch and the slider (schema) stay outside with the other Flipper texts.
_HX_FLP_BELL = {
    "Radio bells": ("Funk-Klingeln", "Sonnettes radio", "Campanelli radio", "Scalins radio"),
    "flp-bell-what": ("Funk-Klingeln (433 / 868 MHz) über den Flipper: jede Klingel einmal mit ihrer eigenen Taste anlernen, dann läutet "
                      "ein Alarm sie (ab Werk nur bei «Person»). Nur eigene Klingeln mit festem Code; der Flipper sendet nur in den Bändern, "
                      "die in seiner Region erlaubt sind.",
                      "Sonnettes radio (433 / 868 MHz) par le Flipper : apprendre chaque sonnette une fois avec son propre bouton, ensuite une "
                      "alarme la fait sonner (par défaut seulement pour « Personne »). Seulement tes propres sonnettes à code fixe ; le Flipper "
                      "n’émet que dans les bandes permises dans sa région.",
                      "Campanelli radio (433 / 868 MHz) tramite il Flipper: impara ogni campanello una volta con il suo tasto, poi un allarme "
                      "lo fa suonare (di fabbrica solo per «Persona»). Solo campanelli tuoi a codice fisso; il Flipper trasmette solo nelle "
                      "bande permesse nella sua regione.",
                      "Scalins radio (433 / 868 MHz) via il Flipper: emprender mintga scalin ina giada cun ses agen buttun, lura al fa in alarm "
                      "scalinar (da fabrica mo tar «Persuna»). Mo agens scalins cun code fix; il Flipper trametta mo en las bandas che èn "
                      "permessas en sia regiun."),
    "Learn a bell": ("Klingel anlernen", "Apprendre une sonnette", "Impara un campanello", "Emprender in scalin"),
    "Stop": ("Abbrechen", "Arrêter", "Interrompi", "Interrumper"),
    "Ring now": ("Jetzt läuten", "Sonner maintenant", "Suona ora", "Scalinar ussa"),
    "Rename": ("Umbenennen", "Renommer", "Rinomina", "Renumnar"),
    "Delete": ("Löschen", "Supprimer", "Elimina", "Stizzar"),
    "Delete this bell?": ("Diese Klingel löschen?", "Supprimer cette sonnette ?", "Eliminare questo campanello?", "Stizzar quest scalin?"),
    "Name of the bell": ("Name der Klingel", "Nom de la sonnette", "Nome del campanello", "Num dal scalin"),
    "Save": ("Speichern", "Enregistrer", "Salva", "Memorisar"),
    "Rings at": ("Läutet bei", "Sonne pour", "Suona per", "Scalina tar"),
    "Animal": ("Tier", "Animal", "Animale", "Animal"),
    "No bell yet – «Learn a bell», then press the button of your bell.": (
        "Noch keine Klingel – «Klingel anlernen», dann die Taste deiner Klingel drücken.",
        "Aucune sonnette – « Apprendre une sonnette », puis appuyer sur le bouton de ta sonnette.",
        "Ancora nessun campanello – «Impara un campanello», poi premi il tasto del tuo campanello.",
        "Anc nagin scalin – «Emprender in scalin», lura smatgar il buttun da tes scalin."),
    "missing on the Flipper": ("fehlt auf dem Flipper", "manque sur le Flipper", "manca sul Flipper", "manca sin il Flipper"),
    "The Flipper listens – press the button of the bell now (60 s)": (
        "Der Flipper hört – jetzt die Taste der Klingel drücken (60 s)", "Le Flipper écoute – appuie maintenant sur le bouton de la sonnette (60 s)",
        "Il Flipper ascolta – premi ora il tasto del campanello (60 s)", "Il Flipper taidla – smatgar ussa il buttun dal scalin (60 s)"),
    "Learned – give the bell a name:": ("Angelernt – gib der Klingel einen Namen:", "Appris – donne un nom à la sonnette :",
                                        "Imparato – dai un nome al campanello:", "Emprendì – dà in num al scalin:"),
    "This remote sends a rolling code – the official firmware does not send it again. Only bells with a fixed code work.": (
        "Diese Fernbedienung sendet einen wechselnden Code (Rolling-Code) – die offizielle Firmware sendet ihn nicht nach. Es gehen nur Klingeln mit festem Code.",
        "Cette télécommande envoie un code tournant (rolling code) – le firmware officiel ne le renvoie pas. Seules les sonnettes à code fixe fonctionnent.",
        "Questo telecomando invia un codice variabile (rolling code) – il firmware ufficiale non lo ritrasmette. Funzionano solo campanelli a codice fisso.",
        "Quest telecumond trametta in code variabel (rolling code) – il firmware uffizial nu al trametta betg. Mo scalins cun code fix funcziunan."),
    "Fixed code, but the firmware cannot send this protocol": (
        "Fester Code, aber die Firmware kann dieses Protokoll nicht senden", "Code fixe, mais le firmware ne peut pas émettre ce protocole",
        "Codice fisso, ma il firmware non può trasmettere questo protocollo", "Code fix, ma il firmware na po betg trametter quest protocol"),
    "This frequency is not allowed in the region of the Flipper": (
        "Diese Frequenz ist in der Region des Flippers nicht erlaubt", "Cette fréquence n’est pas permise dans la région du Flipper",
        "Questa frequenza non è permessa nella regione del Flipper", "Questa frequenza n’è betg permessa en la regiun dal Flipper"),
    "Nothing heard – go closer and hold the button of the bell longer": (
        "Nichts gehört – näher hin und die Taste der Klingel länger drücken", "Rien entendu – s’approcher et appuyer plus longtemps sur le bouton",
        "Niente sentito – avvicinati e tieni premuto più a lungo il tasto", "Nagut udì – ir pli datiers e smatgar pli ditg il buttun"),
    "Learning stopped": ("Anlernen abgebrochen", "Apprentissage arrêté", "Apprendimento interrotto", "Emprender interrut"),
    "The Flipper already knows 32 bells": ("Der Flipper kennt schon 32 Klingeln", "Le Flipper connaît déjà 32 sonnettes",
                                           "Il Flipper conosce già 32 campanelli", "Il Flipper enconuscha gia 32 scalins"),
    "SD card of the Flipper: error": ("SD-Karte des Flippers: Fehler", "Carte SD du Flipper : erreur", "Scheda SD del Flipper: errore",
                                      "Carta SD dal Flipper: errur"),
    "The Flipper is busy – try again": ("Der Flipper ist beschäftigt – nochmals versuchen", "Le Flipper est occupé – réessayer",
                                        "Il Flipper è occupato – riprova", "Il Flipper è occupà – empruvar anc ina giada"),
    "This bell is not on the Flipper (any more)": ("Diese Klingel ist nicht (mehr) auf dem Flipper", "Cette sonnette n’est plus sur le Flipper",
                                                   "Questo campanello non è (più) sul Flipper", "Quest scalin n’è betg (pli) sin il Flipper"),
    "Sending did not work": ("Senden hat nicht geklappt", "L’émission n’a pas marché", "La trasmissione non è riuscita", "Trametter n’ha betg funcziunà"),
    "rang": ("hat geläutet", "a sonné", "ha suonato", "ha scalinà"),
    "ringing …": ("läutet …", "sonne …", "suona …", "scalina …"),
    "Flipper not connected – open the app MoveEye on the Flipper": (
        "Flipper nicht verbunden – die App MoveEye auf dem Flipper öffnen", "Flipper non connecté – ouvrir l’app MoveEye sur le Flipper",
        "Flipper non connesso – apri l’app MoveEye sul Flipper", "Flipper betg collià – avrir l’app MoveEye sin il Flipper"),
    "Bells need the Flipper app 0.2.0 – install the app again (USB)": (
        "Klingeln brauchen die Flipper-App 0.2.0 – die App neu aufspielen (USB)", "Les sonnettes demandent l’app Flipper 0.2.0 – réinstaller l’app (USB)",
        "I campanelli richiedono l’app Flipper 0.2.0 – reinstalla l’app (USB)", "Ils scalins dovran l’app Flipper 0.2.0 – installar danovamain l’app (USB)"),
    "unknown bell": ("unbekannte Klingel", "sonnette inconnue", "campanello sconosciuto", "scalin nunenconuschent"),
}
hx_register(_HX_FLP_BELL)


def _flp_bell_clean(b):
    """one bell from the settings (checked): {id, name, freq, proto, ev: {mensch, tier, …}, missing} or None"""
    if not isinstance(b, dict) or not FLP_BELL_ID_RE.match(str(b.get("id") or "")):
        return None
    ev0 = b.get("ev") if isinstance(b.get("ev"), dict) else {}
    try:
        fq = int(b.get("freq") or 0)
    except (TypeError, ValueError):
        fq = 0
    name = re.sub(r"[|\r\n\t]", " ", str(b.get("name") or "")).strip()[:40] or b["id"]
    return {"id": b["id"], "name": name, "freq": max(0, fq), "proto": flp_field(b.get("proto"))[:20],
            "ev": {e: bool(ev0.get(e, e == "mensch")) for e in FLP_BELL_EV}, "missing": bool(b.get("missing"))}


def flp_bells():
    out, seen = [], set()
    for b in CFG.get("flipper_bells") or []:
        c = _flp_bell_clean(b)
        if c and c["id"] not in seen:
            seen.add(c["id"]); out.append(c)
    return out[:FLP_BELL_MAX]


def _flp_bells_save(lst):
    CFG["flipper_bells"] = [dict(b, ev=dict(b["ev"])) for b in lst][:FLP_BELL_MAX]       # always a new list (never the default)
    save_settings()


def _flp_bell(bid):
    return next((b for b in flp_bells() if b["id"] == bid), None)


def flp_app_rf():
    """does the app on the Flipper know the bells? True (0.2.0 and newer), False (older), None (not known yet)"""
    m = re.match(r"^(\d+)\.(\d+)", str(FLP.get("app") or ""))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2))) >= (0, 2)


def flp_freq_text(hz):
    try:
        return ("%.2f MHz" % (int(hz) / 1e6)) if int(hz) > 0 else "-"
    except (TypeError, ValueError):
        return "-"


def _flp_rf_msg(word, detail=""):
    """an RF|ERR word -> the English key of the message (+ the protocol for a rolling code)"""
    return FLP_RF_ERR.get(word, "Sending did not work")


def flp_bells_ring(kind, art=None):
    """an alarm -> RF|SEND|id for every bell that rings at this event (right after AL|…); never more often than flipper_bell_gap_s"""
    ev = FLP_BELL_OF.get(kind) or {"tier": "tier", "mensch": "mensch"}.get(art or "")
    if not ev or not CFG.get("flipper_on") or not CFG.get("flipper_bell_on") or flp_app_rf() is False:
        return []
    now, gap, rung = time.time(), float(CFG.get("flipper_bell_gap_s") or 0.0), []
    for b in flp_bells():
        if b["missing"] or not b["ev"].get(ev) or now - FLP["bell_t"].get(b["id"], 0.0) < gap:
            continue
        if flp_send(flp_line("RF", "SEND", b["id"])):
            FLP["bell_t"][b["id"]] = now
            rung.append(b["id"])
    if rung:
        _flp_log("radio bell %s at %s" % (",".join(rung), ev))
    return rung


def _flp_rf_line(f):
    """a line RF|… of the Flipper (list, learned, sent, error) -> settings / state; answers (bytes) or []"""
    c = f[1].upper() if len(f) > 1 else ""
    lr, bm = FLP["learn"], FLP["bell_msg"]
    if c == "LISTEN":
        try:
            fq = int(f[2]) if len(f) > 2 else 0
        except ValueError:
            fq = 0
        lr.update(running=True, ok=None, id="", msg="The Flipper listens – press the button of the bell now (60 s)", freq=fq, detail="",
                  t=lr["t"] if lr["running"] else time.time())
        return []
    if c in ("LEARNED", "KL") and len(f) >= 6 and FLP_BELL_ID_RE.match(f[2]):
        bid, fname = f[2], f[3].strip()
        try:
            fq = int(f[4])
        except ValueError:
            fq = 0
        if c == "KL":
            FLP["rf_in"].append({"id": bid, "name": fname, "freq": fq, "proto": f[5]})
            return []
        lst = flp_bells()
        old = next((b for b in lst if b["id"] == bid), None)
        want = lr.get("name") or ""
        name = want if want and _flp_fold(want)[:15] == _flp_fold(fname)[:15] else (fname if fname not in ("", "-") else bid)
        if old:                                            # the same number again (deleted on the Flipper, learned anew): keep the rules
            old.update(name=name, freq=fq, proto=flp_field(f[5])[:20], missing=False)
        else:
            lst.append(_flp_bell_clean({"id": bid, "name": name, "freq": fq, "proto": f[5]}))
        _flp_bells_save(lst)
        lr.update(running=False, ok=True, id=bid, msg="Learned – give the bell a name:", freq=fq, detail=flp_field(f[5])[:20], t=time.time(), name="")
        _flp_log("radio bell %s learned (%s, %s)" % (bid, flp_freq_text(fq), flp_field(f[5])[:20]))
        return []
    if c == "END":
        got = {x["id"]: x for x in FLP["rf_in"]}
        FLP["rf_in"] = []
        lst, out = flp_bells(), []
        have = {b["id"] for b in lst}
        for b in lst:
            x = got.get(b["id"])
            b["missing"] = x is None
            if x:
                b.update(freq=x["freq"], proto=flp_field(x["proto"])[:20])
                if _flp_fold(b["name"])[:15] != _flp_fold(x["name"])[:15]:
                    out.append(flp_line("RF", "NAME", b["id"], flp_field(b["name"])[:15]))   # MoveEye's name wins (renamed while away)
        for bid, x in got.items():
            if bid not in have:
                lst.append(_flp_bell_clean({"id": bid, "name": x["name"] if x["name"] not in ("", "-") else bid, "freq": x["freq"], "proto": x["proto"]}))
        lst.sort(key=lambda b: int(b["id"][1:]))
        if lst != flp_bells():
            _flp_bells_save(lst)
        return out
    if c == "SENT" and len(f) > 2:
        b = _flp_bell(f[2])
        bm.update(msg="rang", ok=True, t=time.time(), name=b["name"] if b else f[2])
        _flp_log("radio bell %s rang" % flp_field(f[2])[:4])
        return []
    if c == "ERR" and len(f) > 2:
        word, detail = f[2].strip().lower(), (f[3].strip() if len(f) > 3 else "")
        if lr["running"] or word in ("rolling", "nosend", "timeout", "stop", "full"):
            lr.update(running=False, ok=False, id="", msg=_flp_rf_msg(word), detail=flp_field(detail)[:20] if detail != "-" else "", t=time.time())
        else:
            b = _flp_bell(detail)
            bm.update(msg=_flp_rf_msg(word), ok=False, t=time.time(), name=b["name"] if b else "")
            if word == "unknown" and b:
                lst = flp_bells()
                for x in lst:
                    if x["id"] == b["id"]:
                        x["missing"] = True
                _flp_bells_save(lst)
        _flp_log("radio bell: %s %s" % (word[:10], flp_field(detail)[:20]))
        return []
    return []


def flp_bell_api(a, d):
    """the bell actions of POST /api/flipper -> (ok, error key)"""
    bid = str(d.get("id") or "")
    lr = FLP["learn"]
    online = FLP["connected"] and FLP["hi"]
    if a == "bell_on":
        CFG["flipper_bell_on"] = bool(d.get("on")); save_settings()
        return True, ""
    if a in ("bell_learn", "bell_ring") and not online:
        return False, "Flipper not connected – open the app MoveEye on the Flipper"
    if a in ("bell_learn", "bell_ring") and flp_app_rf() is False:
        return False, "Bells need the Flipper app 0.2.0 – install the app again (USB)"
    if a == "bell_learn":
        if len(flp_bells()) >= FLP_BELL_MAX:
            return False, "The Flipper already knows 32 bells"
        name = re.sub(r"[|\r\n\t]", " ", str(d.get("name") or "")).strip()[:40]
        lr.update(running=True, ok=None, id="", msg="The Flipper listens – press the button of the bell now (60 s)", t=time.time(), name=name, detail="")
        flp_send(flp_line("RF", "LEARN", flp_field(name)[:15]))
        _flp_log("radio bell: learning started by the administrator")
        return True, ""
    if a == "bell_stop":
        if online:
            flp_send(flp_line("RF", "STOP"))
        lr.update(running=False, ok=False, id="", msg="Learning stopped", t=time.time())
        return True, ""
    b = _flp_bell(bid)
    if b is None:
        return False, "unknown bell"
    if a == "bell_ring":
        FLP["bell_msg"].update(msg="ringing …", ok=None, t=time.time(), name=b["name"])
        FLP["bell_t"][bid] = time.time()
        return (True, "") if flp_send(flp_line("RF", "SEND", bid)) else (False, "Sending did not work")
    lst = flp_bells()
    if a == "bell_name":
        name = re.sub(r"[|\r\n\t]", " ", str(d.get("name") or "")).strip()[:40]
        if not name:
            return False, "Name of the bell"
        for x in lst:
            if x["id"] == bid:
                x["name"] = name
        _flp_bells_save(lst)
        if online:
            flp_send(flp_line("RF", "NAME", bid, flp_field(name)[:15]))
        if FLP["learn"]["id"] == bid:
            FLP["learn"].update(ok=None, id="", msg="")
        return True, ""
    if a == "bell_events":
        ev = d.get("ev") if isinstance(d.get("ev"), dict) else {}
        for x in lst:
            if x["id"] == bid:
                x["ev"] = {e: bool(ev.get(e, x["ev"][e])) for e in FLP_BELL_EV}
        _flp_bells_save(lst)
        return True, ""
    if a == "bell_del":
        if not d.get("confirm"):
            return False, "Delete this bell?"
        if not b["missing"]:                              # the code is on the Flipper: it must hear it, else the bell comes back
            if not online:
                return False, "Flipper not connected – open the app MoveEye on the Flipper"
            flp_send(flp_line("RF", "DEL", bid))
        _flp_bells_save([x for x in lst if x["id"] != bid])
        FLP["bell_t"].pop(bid, None)
        _flp_log("radio bell %s deleted by the administrator" % bid)
        return True, ""
    return False, "unknown action"


def _flp_t(k, L=None):
    L = norm_lang(L or CFG.get("lang"))
    if L == "en":
        return _FLP_EN.get(k, k)
    return tr(k, L)


def _flp_log(text):
    log_event("sys", ("Flipper: " + str(text))[:180])


# ---- the protocol (both directions; flipper/PROTOKOLL.md) ------------------------------------------------------------------------
def flp_field(v, lst=False):
    """one field: no «|», no line breaks (lists: no commas inside an entry)"""
    s = "-" if v is None or v == "" else str(v)
    s = re.sub(r"[|\r\n\t]", " ", s)
    if lst:
        s = s.replace(",", " ")
    return s.strip() or "-"


def flp_line(*fields):
    """fields -> bytes of one line, at most 200 bytes (cut on a character boundary), with «\n»"""
    b = "|".join(str(f) for f in fields).encode("utf-8")
    if len(b) > FLP_LINE_MAX:
        b = b[:FLP_LINE_MAX].decode("utf-8", "ignore").encode("utf-8")
    return b + b"\n"


def _flp_num(v, nd=0):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return "-"
    if not math.isfinite(x):
        return "-"
    return str(int(round(x))) if nd == 0 else ("%.*f" % (nd, x)).rstrip("0").rstrip(".")


def flp_dirs():
    """the fixed directions: the named taught points (part 076), at most 12, each at most 15 characters"""
    out = []
    for w in list(WAYPOINTS):
        n = flp_field(wp_name(w), lst=True)
        if n != "-" and n not in out:
            out.append(n[:15])
    return out[:12]


def flp_dir_of(pan):
    """direction as a word: the nearest named point (within 12 %) or left / ahead / right"""
    best, bd = "", 99.0
    for w in list(WAYPOINTS):
        n = wp_name(w)
        if n and abs(float(w[0]) - float(pan)) < bd:
            best, bd = n, abs(float(w[0]) - float(pan))
    if best and bd <= 12.0:
        return best[:15]
    p = float(pan)
    return tr("left") if p < 40 else (tr("right") if p > 60 else tr("ahead"))


def _flp_faults():
    try:
        bad = [x.get("title") or x.get("id") for x in health_check() if x.get("level") == "bad"]
    except Exception:
        bad = []
    return ",".join(flp_field(b, lst=True)[:16] for b in bad[:3]) or "-"


def _flp_weather():
    last = str((STATE.get("storm") or {}).get("last") or "")
    if not last:
        return "-"
    try:                                                   # «dd.mm. HH:MM text» - only the last 3 hours
        t = datetime.strptime(datetime.now().strftime("%Y.") + last[:12], "%Y.%d.%m. %H:%M")
        if (datetime.now() - t).total_seconds() > 3 * 3600:
            return "-"
    except Exception:
        pass
    return tr("Storm")


def flp_status_line():
    """ST|modus|akku%|laedt|solar_W|temp_C|co_ppm|wetter|stoerungen|aufn|gaeste|licht|letzte_art|letzte_richtung|letzte_vor_s"""
    b = STATE.get("battery") or {}
    sol = STATE.get("solar") or {}
    env = STATE.get("env") or {}
    la = FLP.get("last_alarm") or {}
    try:
        mode = FLP_MODE_WORD.get(protect_level(), "aus")
    except Exception:
        mode = "wach" if CFG.get("armed") else "aus"
    lights = STATE.get("lights") or {}
    return flp_line("ST", mode, _flp_num(b.get("pct")) if b.get("on") else "-",
                    ("1" if b.get("charging") else "0") if b.get("on") else "-",
                    _flp_num(sol.get("w"), 1) if sol.get("ok") else "-",
                    _flp_num(env.get("t"), 1) if isinstance(env, dict) else "-",
                    _flp_num(STATE.get("co_ppm")) if STATE.get("co_ppm") is not None else "-",
                    flp_field(_flp_weather())[:20], _flp_faults(),
                    "1" if STATE.get("recording") else "0", "1" if CFG.get("gl_on") else "0",
                    "1" if (lights.get("white") or CFG.get("light_white") == "on") else "0",
                    la.get("art", "-"), flp_field(la.get("dir"))[:15] if la else "-",
                    str(int(time.time() - la["t"])) if la.get("t") else "-")


def flp_cf_line():
    return flp_line("CF", int(float(CFG.get("flipper_status_s") or 30)), int(float(CFG.get("flipper_alarm_ms") or 1500)))


def flp_dirs_line():
    return flp_line("DIRS", ",".join(flp_dirs()) or "-")


def _flp_light_toggle():
    cur = CFG.get("light_white", "off")
    ok, _e = light_set("white", "off" if cur == "on" else "on")
    return ok


def _flp_fold(t):
    """like the ASCII of the Flipper (ä -> ae …, accents away, «|» / «,» -> space): a name it sends back still matches"""
    import unicodedata
    t = str(t or "")
    for x, y in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss")):
        t = t.replace(x, y)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[|,\s]+", " ", t).strip().lower()


def _flp_got_hi():
    """the app on the Flipper answers (HI|…, or any other line of it: its first HI|… can be lost, 4.78.2)"""
    first = not FLP["hi"]
    FLP["hi"] = True
    _flp_log("app %s connected" % (FLP["app"] or "?"))
    if first:
        pr = FLP["pair"]
        if not pr["running"] and pr["ok"] is False:
            pr.update(ok=None, msg="")                       # the app answers: an old «pairing failed» is no longer true (4.78.1)
        _flp_flush_queued()                                  # alarms that waited for HI (the Flipper asks for the rest with GET)


def flp_handle_line(line):
    """one line of the Flipper -> list of answer lines (bytes); every command goes through the usual ways (limits, Not-Halt)"""
    s = (line or "").strip()
    if not s:
        return []
    f = s.split("|")
    k = f[0].upper()
    out = []
    if k == "HI":
        FLP["app"] = flp_field(f[1] if len(f) > 1 else "")[:16]
        _flp_got_hi()
        return []
    if k in ("PING", "GET", "OK", "CMD", "RF") and not FLP["hi"]:
        _flp_got_hi()                                        # 4.78.2: the app is open - its HI|… came before MoveEye listened (lost)
    if k == "RF":
        return _flp_rf_line(f)                               # Paket 2: Funk-Klingeln
    if k == "PING":
        return [flp_line("PONG")]
    if k == "GET":
        FLP["rf_in"] = []
        # Paket 2: and the list of the bells (an app 0.1.x does not know RF|… and skips it - PROTOKOLL.md)
        return [flp_cf_line(), flp_dirs_line(), flp_status_line()] + ([] if flp_app_rf() is False else [flp_line("RF", "LIST")])
    if k == "OK" and len(f) > 1:
        p = FLP["pending"].pop(f[1], None)
        if p:
            FLP["last_ms"] = int((time.time() - p["t0"]) * 1000)
            if FLP["last_ms"] > float(CFG.get("flipper_alarm_ms") or 1500):
                _flp_log("alarm confirmed after %d ms (slower than wanted)" % FLP["last_ms"])
        return []
    if k != "CMD" or len(f) < 2:
        return []
    c = f[1].upper()
    if c == "MODE" and len(f) > 2 and f[2].lower() in FLP_MODES:
        lv = FLP_MODES[f[2].lower()]
        try:
            protect_set(lv, "flipper")                        # «Aus» without the PIN (Besitzer 12.12.2026: «Immer ohne PIN»)
        except Exception as e:
            _flp_log("mode: %s" % e)
        log_event("sys", "Protection %s (Flipper Zero)" % lv)
        out.append(flp_status_line())
    elif c == "LICHT":
        _flp_light_toggle()
        out.append(flp_status_line())
    elif c == "GAESTE":
        try:
            gl_set(on=not CFG.get("gl_on"), who="flipper")
        except NameError:
            pass
        out.append(flp_status_line())
    elif c == "KOPF" and len(f) > 3:
        try:
            dx, dy = max(-1, min(1, int(f[2]))), max(-1, min(1, int(f[3])))
        except ValueError:
            return []
        st = float(CFG.get("flipper_head_step") or 5.0)
        if dx:
            move_camera("right" if dx > 0 else "left", st, "flipper")
        if dy:
            move_camera("up" if dy > 0 else "down", st, "flipper")      # dy 1 = up (PROTOKOLL.md)
        out.append(flp_status_line())
    elif c == "ZIEL" and len(f) > 2:
        name = f[2].strip()
        for i, w in enumerate(list(WAYPOINTS)):
            if wp_name(w) and (wp_name(w) == name or wp_name(w)[:15] == name or _flp_fold(wp_name(w))[:15] == _flp_fold(name)[:15]):
                try:
                    teach_goto(i, "flipper")
                except Exception as e:
                    _flp_log("goto: %s" % e)
                break
        out.append(flp_status_line())
    return out


# ---- transports: bleak (real) or a stand-in (tests: FLP["factory"]) --------------------------------------------------------------
def flp_bleak():
    if FLP["bleak"] is not None:
        return FLP["bleak"]
    try:
        import bleak as _b
        FLP["bleak"] = _b
        return _b
    except Exception:
        return None


def flp_adapter():
    try:
        return bool(os.listdir("/sys/class/bluetooth"))
    except OSError:
        return sys.platform in ("darwin", "win32")


def _flp_loop_get():
    with FLP["lock"]:
        L = FLP["loop"]
        if L is None or L.is_closed():
            L = _fasy.new_event_loop()
            threading.Thread(target=L.run_forever, name="flipper-io", daemon=True).start()
            FLP["loop"] = L
    return L


def _flp_run(coro, timeout):
    fut = _fasy.run_coroutine_threadsafe(coro, _flp_loop_get())
    try:
        return fut.result(timeout)
    except Exception:
        fut.cancel()
        raise


class FlpBleak:
    """the serial service of the Flipper over bleak (one asyncio loop in its own thread). Ungeprüft mit echtem Flipper."""

    def __init__(self, addr, on_data, on_gone):
        self.addr, self.on_data, self.on_gone = addr, on_data, on_gone
        self.c, self.wr, self.rd, self.mtu = None, None, None, 23

    def connect(self, timeout=15.0):
        try:
            return _flp_run(self._aconnect(float(timeout)), float(timeout) + 20)
        except Exception as e:
            return False, str(e) or type(e).__name__

    async def _aconnect(self, timeout):
        B = flp_bleak()
        if B is None:
            return False, "bleak missing - install it"

        def gone(_c=None):
            self.c = None
            if self.on_gone:
                threading.Thread(target=self.on_gone, name="flipper-gone", daemon=True).start()

        c = B.BleakClient(self.addr, disconnected_callback=gone, timeout=timeout)
        try:
            await c.connect()
        except Exception as e:
            m = str(e)
            return False, ("busy: " + m) if ("InProgress" in m or "busy" in m.lower()) else "Flipper not found - is the app MoveEye open on it?"
        chars = {}
        try:
            for sv in c.services:                            # all services: the characteristics count, not the service UUID
                for ch in sv.characteristics:
                    u = str(ch.uuid).lower()
                    if u in (FLP_CH_A, FLP_CH_B, FLP_CH_FLOW):
                        chars.setdefault(u, ch)
        except Exception:
            chars = {}
        if FLP_CH_A not in chars or FLP_CH_B not in chars:
            try:
                await c.disconnect()
            except Exception:
                pass
            return False, "the Flipper has no MoveEye serial service - open the app"
        props = lambda u: set(getattr(chars.get(u), "properties", []) or [])
        a, b = FLP_CH_A, FLP_CH_B
        if ({"notify", "indicate"} & props(a)) and ({"write", "write-without-response"} & props(b)):
            a, b = b, a                                      # the names were meant the other way round
        self.wr, self.rd = a, b
        self.mtu = int(getattr(c, "mtu_size", 23) or 23)

        def cb(_s, data):
            self.on_data(bytes(data))

        try:
            await c.start_notify(self.rd, cb)                # indicate - needs the pairing (passkey)
        except Exception as e:
            try:
                await c.disconnect()
            except Exception:
                pass
            m = str(e).lower()
            return False, "not paired - press «Pair» and type the number from the Flipper" if ("auth" in m or "encrypt" in m or "permit" in m or "pair" in m) else str(e)[:80]
        if FLP_CH_FLOW in chars:
            def fcb(_s, data):
                FLP["flow"] = int.from_bytes(bytes(data)[:4], "big") if len(data) >= 4 else None
            try:
                v = await c.read_gatt_char(FLP_CH_FLOW)
                fcb(None, v)
                if {"notify", "indicate"} & props(FLP_CH_FLOW):
                    await c.start_notify(FLP_CH_FLOW, fcb)
            except Exception:
                FLP["flow"] = None
        self.c = c
        return True, ""

    def send(self, data):
        try:
            return bool(_flp_run(self._asend(bytes(data)), 10))
        except Exception:
            return False

    async def _asend(self, data):
        c = self.c
        if c is None:
            return False
        n = max(20, min(180, self.mtu - 3))
        for i in range(0, len(data), n):
            part = data[i:i + n]
            t0 = time.time()
            while FLP.get("flow") is not None and FLP["flow"] < len(part) and time.time() - t0 < 1.0:
                await _fasy.sleep(0.02)                      # the Flipper's buffer is full: wait a moment
            await c.write_gatt_char(self.wr, part, response=True)
            if FLP.get("flow") is not None:
                FLP["flow"] = max(0, FLP["flow"] - len(part))
        return True

    def rssi(self):
        """dBm of the connection (BlueZ has no D-Bus value for it: btmgmt conn-info, else hcitool rssi) - ungeprüft"""
        for cmd, rx in ((["btmgmt", "conn-info", "-t", "1", self.addr], r"RSSI\s+(-?\d+)"), (["hcitool", "rssi", self.addr], r"RSSI return value:\s*(-?\d+)")):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
                m = re.search(rx, (r.stdout or "") + (r.stderr or ""))
                if m:
                    return int(m.group(1))
            except Exception:
                continue
        return None

    def close(self):
        c, self.c = self.c, None
        self.on_gone = None
        if c is not None:
            try:
                _flp_run(c.disconnect(), 8)
            except Exception:
                pass


def flp_scan(timeout=8.0):
    """Flippers nearby: [{"addr", "name", "rssi"}] (name «Flipper …» or the serial service), strongest first"""
    if FLP["factory"] is not None and hasattr(FLP["factory"], "scan"):
        return FLP["factory"].scan(timeout)
    B = flp_bleak()
    if B is None:
        raise RuntimeError("bleak missing - install it")
    t0 = time.time()
    while (globals().get("GPB") or {}).get("scan", {}).get("running") and time.time() - t0 < 15:
        time.sleep(0.5)                                      # never at the same time as the GoPro search (Flipper first: then anyway)

    async def go():
        r = await B.BleakScanner.discover(timeout=float(timeout), return_adv=True)
        out = []
        for _k, (dev, adv) in (r or {}).items():
            uu = [str(x).lower() for x in (getattr(adv, "service_uuids", None) or [])]
            name = getattr(adv, "local_name", None) or getattr(dev, "name", None) or ""
            if FLP_SVC in uu or "flipper" in name.lower():
                out.append({"addr": dev.address, "name": name[:30], "rssi": getattr(adv, "rssi", None)})
        return sorted(out, key=lambda x: -(x["rssi"] if isinstance(x["rssi"], int) else -999))
    return _flp_run(go(), float(timeout) + 15)


# ---- the connection ------------------------------------------------------------------------------------------------------------
def _flp_on_data(data):
    """BLE thread: collect bytes, whole lines into the queue (too long lines are dropped)"""
    buf = FLP["buf"] + data
    while b"\n" in buf:
        ln, buf = buf.split(b"\n", 1)
        if len(ln) <= FLP_LINE_MAX + 1:
            FLP["inq"].append(ln.decode("utf-8", "replace").rstrip("\r"))
    if len(buf) > FLP_LINE_MAX * 2:
        buf = b""
    FLP["buf"] = buf
    FLP["ev"].set()


def _flp_on_gone():
    if FLP["connected"]:
        FLP.update(connected=False, hi=False, lost_t=time.time(), lost_pushed=False, t=None, flow=None)
        _flp_log("connection lost")
    FLP["ev"].set()


def flp_send(data):
    t = FLP.get("t")
    if t is None or not FLP["connected"] or not FLP["hi"]:
        return False
    with FLP["send_lock"]:
        ok = t.send(data)
    if ok:
        FLP["sent"] += 1
    return ok


def flp_addr():
    a = str(CFG.get("flipper_addr") or "").strip()
    return a if FLP_ADDR_RE.match(a) else ""


def _flp_connect():
    addr = flp_addr()
    fac = FLP["factory"] or FlpBleak
    t = fac(addr, _flp_on_data, _flp_on_gone)
    FLP["connecting"] = True
    try:
        ok, err = t.connect(15.0)
    finally:
        FLP["connecting"] = False
    if not ok:
        FLP["fails"] += 1
        FLP["err"] = err
        wait = 2.0 if str(err).startswith("busy") else FLP_BACKOFF[min(FLP["fails"] - 1, len(FLP_BACKOFF) - 1)]
        FLP["next_try"] = time.time() + wait
        return False
    was_lost = FLP["lost_t"] > 0
    FLP.update(t=t, connected=True, hi=False, since=time.time(), fails=0, err="", buf=b"", lost_t=0.0, st_t=time.time())
    _flp_log("connected again" if was_lost else "connected")
    return True                                              # nothing is sent before HI|… (PROTOKOLL.md)


def _flp_flush_queued():
    while FLP["queued"]:                                     # alarms that came while it was gone (at most 5, at most 5 minutes old)
        a = FLP["queued"].popleft()
        if time.time() - a["t0"] < 300:
            _flp_send_alarm(a)


def _flp_close():
    t, FLP["t"] = FLP.get("t"), None
    FLP["connected"] = False
    FLP["hi"] = False
    if t is not None:
        try:
            t.close()
        except Exception:
            pass


def _flp_lost_check(now):
    """lost for a while: one quiet push (low priority), at most every 15 minutes; MoveEye keeps trying by itself"""
    if FLP["lost_t"] <= 0 or FLP["lost_pushed"] or FLP["connected"]:
        return
    if now - FLP["lost_t"] < FLP_LOST_PUSH_S:
        return
    FLP["lost_pushed"] = True
    if now - FLP["push_t"] < FLP_PUSH_GAP_S:
        return
    FLP["push_t"] = now
    try:
        w = WATCH_REF.get("w")
        n = getattr(w, "notifier", None) if w is not None else None
        if n is not None:
            n.info("🐬 " + tr("Flipper Zero: connection lost – MoveEye reconnects by itself."), title="{name}: " + tr("Flipper lost"), topic="geraet")
    except Exception as e:
        _flp_log("push: %s" % e)


def _flp_send_alarm(a):
    a["t0s"] = time.time()
    a["tries"] = a.get("tries", 0) + 1
    FLP["pending"][a["id"]] = a
    return flp_send(flp_line("AL", a["id"], a["art"], flp_field(a["dir"])[:15], flp_field(a["text"])[:40]))


def flp_alarm(kind, text="", art=None, direction=None):
    """an alarm to the Flipper at once (also from other parts); no connection: queued until it is back"""
    art0, label = FLP_ALARM_KINDS.get(kind, ("-", text or kind))
    try:
        pan = servo_pos()[0]
    except Exception:
        pan = float(CFG.get("pan") or 50.0)
    FLP["seq"] = (FLP["seq"] + 1) % 0xFFFF
    a = {"id": "%x" % FLP["seq"], "art": art or art0, "dir": direction or flp_dir_of(pan), "text": tr(label), "t0": time.time()}
    FLP["last_alarm"] = {"art": a["art"], "dir": a["dir"], "t": a["t0"]}
    if not CFG.get("flipper_on"):
        return False
    if not FLP["connected"] or not FLP["hi"]:
        FLP["queued"].append(a)                              # the bells do not ring later (only now): no RF|SEND for a queued alarm
        return False
    ok_ = _flp_send_alarm(a)
    try:
        flp_bells_ring(kind, a["art"])                       # Paket 2: right after AL|… (the alarm on the Flipper first)
    except Exception as e:
        _flp_log("bells: %s" % str(e)[:120])
    return ok_


def flp_box_pan(box, pw, ph):
    """pan % of the direction of a box in the picture (head pan + place in the picture); without the numbers: the head pan"""
    try:
        pan = float(servo_pos()[0])
    except Exception:
        pan = float(CFG.get("pan") or 50.0)
    try:
        cx = (float(box[0]) + float(box[2]) / 2.0) / float(pw)
        hf = float(cam_fov()[0])
        half = float(servo_half("pan")) or 90.0
        off = math.degrees(math.atan((cx - 0.5) * 2.0 * math.tan(math.radians(hf) / 2.0)))
        return max(0.0, min(100.0, pan + off / half * 50.0))
    except Exception:
        return pan


def _flp_animal(key, title, box, pw, ph):
    """ANIMAL_HOOKS (639zz): a reported animal -> AL|id|tier|richtung|name, in its own thread (never block the camera loop)"""
    if not CFG.get("flipper_on"):
        return
    try:
        name = wild_name(key)[2]
    except Exception:
        name = str(title or key)
    d = flp_dir_of(flp_box_pan(box, pw, ph))
    threading.Thread(target=flp_alarm, args=("animal", name), kwargs={"art": "tier", "direction": d}, name="flipper-animal", daemon=True).start()


try:
    ANIMAL_HOOKS.append(_flp_animal)                     # the list of 639zz (main file) - no wrapper around prof_frame / obj_push
except NameError:
    pass


def _flp_resend(now):
    lim = max(0.5, float(CFG.get("flipper_alarm_ms") or 1500) / 1000.0)
    for aid, a in list(FLP["pending"].items()):
        if now - a["t0s"] >= lim:
            if a["tries"] >= 3:
                FLP["pending"].pop(aid, None)
                _flp_log("alarm %s not confirmed" % aid)
            else:
                _flp_send_alarm(a)


def flp_tick(now=None):
    """one step of the worker (tests call it directly): lines, resend, status, signal, lost"""
    now = now or time.time()
    while FLP["inq"]:
        ln = FLP["inq"].popleft()
        try:
            for ans in flp_handle_line(ln):
                flp_send(ans)
        except Exception as e:
            _flp_log("line: %s" % str(e)[:120])
    if FLP["connected"] and FLP["hi"]:
        _flp_resend(now)
        if now - FLP["st_t"] >= max(5.0, float(CFG.get("flipper_status_s") or 30)):
            FLP["st_t"] = now
            flp_send(flp_status_line())
        if now - FLP["rssi_t"] >= 10.0 and FLP.get("t") is not None and hasattr(FLP["t"], "rssi"):
            FLP["rssi_t"] = now
            try:
                FLP["rssi"] = FLP["t"].rssi()
            except Exception:
                FLP["rssi"] = None
    _flp_lost_check(now)


def flp_bond(addr):
    """is the Pi paired (bonded) with this address? True / False / None (unknown) - «bluetoothctl info» (tests: FLP["bond_fn"])"""
    if FLP.get("bond_fn") is not None:
        return FLP["bond_fn"](addr)
    if not addr or not shutil.which("bluetoothctl"):
        return None
    try:
        r = subprocess.run(["bluetoothctl", "info", addr], capture_output=True, text=True, timeout=4)
    except Exception:
        return None
    out = r.stdout or ""
    m = re.search(r"^\s*(?:Bonded|Paired):\s*(yes|no)", out, re.M | re.I)
    if not m:
        return None
    return any(x.lower() == "yes" for x in re.findall(r"^\s*(?:Bonded|Paired):\s*(yes|no)", out, re.M | re.I))


def _flp_bond_refresh(now=None, force=False):
    """worker thread only (never in a web request): the pairing state, at most every 15 s"""
    now = now or time.time()
    bd, addr = FLP["bond"], flp_addr()
    if not force and bd["addr"] == addr and now - bd["t"] < 15.0:
        return bd["paired"]
    try:
        pv = flp_bond(addr) if addr else None
    except Exception:
        pv = None
    FLP["bond"] = {"addr": addr, "paired": pv, "t": now}
    if pv and not FLP["pair"]["running"] and FLP["pair"]["ok"] is False:
        FLP["pair"].update(ok=None, msg="")                  # BlueZ says paired: an old «pairing failed» is gone (4.78.1)
    return pv


def flp_near():
    r = FLP.get("rssi")
    return None if r is None else r >= float(CFG.get("flipper_presence_dbm") or -70)


def _flp_loop():
    while not FLP["stop"]:
        try:
            if not CFG.get("flipper_on") or not flp_addr() or (FLP["factory"] is None and flp_bleak() is None):
                if FLP.get("t") is not None:
                    _flp_close()
                FLP["lost_t"] = 0.0
                FLP["ev"].wait(2.0); FLP["ev"].clear()
                continue
            _flp_bond_refresh()
            if not FLP["connected"]:
                if FLP.get("t") is not None:
                    _flp_close()
                if time.time() >= FLP["next_try"]:
                    _flp_connect()
                flp_tick()
                FLP["ev"].wait(0.5); FLP["ev"].clear()
                continue
            flp_tick()
            FLP["ev"].wait(0.2); FLP["ev"].clear()
        except Exception as e:
            _flp_log("worker: %s" % str(e)[:120])
            time.sleep(2.0)


def _flp_alert_loop():
    """alarms of MoveEye (the list ALERTS of part 020, the same as in the browser) -> the Flipper at once"""
    seq = ALERTS["seq"]
    while not FLP["stop"]:
        try:
            with ALERTS_COND:
                if ALERTS["seq"] == seq:
                    ALERTS_COND.wait(5.0)
                new = [x for x in list(ALERTS["items"]) if x.get("seq", 0) > seq]
                seq = ALERTS["seq"]
            for it in new:
                if it.get("kind") in FLP_ALARM_KINDS:
                    flp_alarm(it["kind"], it.get("text") or "")
        except Exception as e:
            _flp_log("alarms: %s" % str(e)[:120])
            time.sleep(1.0)


def flp_start():
    """both threads - only in the running program (rest_tick), never in the test version beside the real MoveEye"""
    if FLP["thread"] is not None or globals().get("TESTV_ENV") == "side":
        return False
    FLP["stop"] = False
    FLP["thread"] = threading.Thread(target=_flp_loop, daemon=True, name="flipper")
    FLP["thread"].start()
    FLP["athread"] = threading.Thread(target=_flp_alert_loop, daemon=True, name="flipper-alarm")
    FLP["athread"].start()
    return True


_rest_tick_flp = rest_tick


# wraps: rest_tick
def rest_tick():                                               # + 639zzzzzzzzzzs: start the Flipper threads once (after the old tick)
    _rest_tick_flp()
    if FLP["thread"] is None and WATCH_REF.get("w") is not None:
        try:
            flp_start()
        except Exception as e:
            _flp_log(str(e)[:160])


# ---- the app: download and install over USB (Flipper CLI, «storage write_chunk»; ungeprüft mit echtem Flipper) --------------------
def flp_fap_bytes():
    """the app as bytes: first the one that came with this MoveEye (FLIPPER_FAP_B64 from the data zip, 639zzzzzzzzzzs_flipper_fap,
    covered by the signature over ZD_SHA256; size + SHA-256 are checked here once more), else a local file (developer copy:
    flipper/dist/ beside the program, or ~/.config/motionwatch/flipper/moveeye.fap put there by the administrator). Never from the net."""
    import base64
    try:
        raw = base64.b64decode(globals().get("FLIPPER_FAP_B64") or "", validate=True)
    except Exception:
        raw = b""
    if raw and len(raw) == int(globals().get("FLIPPER_FAP_SIZE") or -1) and hashlib.sha256(raw).hexdigest() == globals().get("FLIPPER_FAP_SHA256"):
        return raw, "mit MoveEye " + APP_VERSION
    for p in (os.path.join(HERE, "flipper", "dist", "moveeye.fap"), os.path.join(DATA_DIR, "flipper", "moveeye.fap")):
        try:
            if os.path.isfile(p) and 0 < os.path.getsize(p) <= 2 * 1024 * 1024:
                with open(p, "rb") as fh:
                    return fh.read(), p
        except OSError:
            continue
    return b"", ""


def flp_app_file():
    """true if the app is there (old name, the page asks for it)"""
    return bool(flp_fap_bytes()[0])


def flp_usb_port(base="/sys/class/tty"):
    try:
        names = sorted(n for n in os.listdir(base) if n.startswith("ttyACM"))
    except OSError:
        return ""
    for n in names:
        d = os.path.realpath(os.path.join(base, n, "device"))
        for up in (d, os.path.dirname(d), os.path.dirname(os.path.dirname(d))):
            try:
                v = open(os.path.join(up, "idVendor")).read().strip().lower()
                p = open(os.path.join(up, "idProduct")).read().strip().lower()
            except OSError:
                continue
            if (v, p) == FLP_USB_VIDPID:
                return "/dev/" + n
    return ""


class FlpCli:
    """the text CLI of the Flipper over /dev/ttyACM* (raw, no pyserial needed)"""

    def __init__(self, port):
        import termios
        self.fd = os.open(port, os.O_RDWR | os.O_NOCTTY)
        a = termios.tcgetattr(self.fd)
        a[0] = 0; a[1] = 0; a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL; a[3] = 0
        a[4] = a[5] = termios.B115200                       # USB CDC: the speed does not matter
        a[6][termios.VMIN] = 0; a[6][termios.VTIME] = 1
        termios.tcsetattr(self.fd, termios.TCSANOW, a)

    def read_until(self, mark, timeout=5.0):
        buf, t0 = b"", time.time()
        while time.time() - t0 < timeout:
            ch = os.read(self.fd, 4096)
            if ch:
                buf += ch
                if mark in buf:
                    return buf
        raise RuntimeError("no answer from the Flipper CLI")

    def cmd(self, text, mark=b">: ", timeout=5.0):
        os.write(self.fd, text.encode() + b"\r")
        return self.read_until(mark, timeout)

    def write(self, data):
        os.write(self.fd, data)

    def close(self):
        try:
            os.close(self.fd)
        except OSError:
            pass


def flp_usb_install_run(port, data, cli_cls=None):
    """put the app on the Flipper: mkdir, remove, write_chunk in 512-byte pieces, md5 to check -> (ok, message)"""
    cli = (cli_cls or FlpCli)(port)
    try:
        cli.write(b"\r"); cli.read_until(b">: ", 5.0)
        cli.cmd("storage mkdir " + FLP_FAP_DIR)
        cli.cmd("storage remove " + FLP_FAP_DEST)
        for i in range(0, len(data), 512):
            part = data[i:i + 512]
            cli.write(("storage write_chunk %s %d\r" % (FLP_FAP_DEST, len(part))).encode())
            cli.read_until(b"Ready", 5.0)
            cli.write(part)
            cli.read_until(b">: ", 10.0)
        out = cli.cmd("storage md5 " + FLP_FAP_DEST, timeout=10.0).decode("utf-8", "replace")
        want = hashlib.md5(data).hexdigest()
        if want not in out.lower():
            return False, "USB install failed – try again (qFlipper closed?)"
        return True, "App installed on the Flipper (Apps → Bluetooth → MoveEye)"
    finally:
        cli.close()


def flp_usb_install():
    st = FLP["usb"]
    if st["running"]:
        return True, ""
    data = flp_fap_bytes()[0]
    if not data:
        return False, "The app is missing – the additional data of MoveEye is incomplete (update)."
    port = flp_usb_port()
    if not port:
        return False, "No Flipper on USB – plug it in with the cable (qFlipper closed)."
    st.update(running=True, msg="installing …", ok=None)

    def run():
        try:
            ok_, msg = flp_usb_install_run(port, data)
        except Exception as e:
            ok_, msg = False, "USB install failed – try again (qFlipper closed?)"
            _flp_log("USB: %s" % str(e)[:120])
        st.update(running=False, msg=msg, ok=ok_)
        _flp_log("app over USB: " + ("installed" if ok_ else "failed"))
    threading.Thread(target=run, name="flipper-usb", daemon=True).start()
    return True, ""


# ---- state and actions for the page and the window --------------------------------------------------------------------------------
def flp_state(L=None):
    L = norm_lang(L or CFG.get("lang"))
    t = lambda k: _flp_t(k, L)
    have_bleak = FLP["factory"] is not None or flp_bleak() is not None
    bd = FLP["bond"]
    paired = bd["paired"] if bd["addr"] and bd["addr"] == flp_addr() else None
    pr = FLP["pair"]
    pmsg = pr["msg"]                                         # an old message does not stay forever (4.78.1, «Koppeln fehlgeschlagen» beside «Verbunden»)
    if not pr["running"] and not pr["need_pin"] and pmsg:
        age = time.time() - float(pr.get("t") or 0.0)
        if pr["ok"] is True and age > 60.0:
            pmsg = ""
        elif pr["ok"] is False and (age > 600.0 or paired or (FLP["connected"] and FLP["hi"])):
            pmsg = ""
    fap, fap_src = flp_fap_bytes()
    if not CFG.get("flipper_on"):
        line = t("switched off")
    elif not flp_addr():
        line = t("no Flipper paired yet")
    elif FLP["connected"]:                                 # 4.78.1: one clear state (the Bluetooth link alone is not «connected»)
        if paired is False:
            line = t("Connected, but not paired yet – press «Pair» and type the number from the Flipper")
        elif FLP["hi"]:
            line = t("Connected") + ((" · " + t("paired ✓")) if paired else "") + ((" · " + t("App on the Flipper") + " " + FLP["app"]) if FLP["app"] else "")
        elif time.time() - FLP["since"] < 8.0:
            line = t("connecting …")
        else:
            line = t("Bluetooth connected – the app MoveEye on the Flipper does not answer: open it (Apps → Bluetooth → MoveEye) or install it first")
    elif FLP["connecting"]:
        line = t("connecting …")
    else:
        line = t("not connected") + ((" · " + tr_err(FLP["err"], L)) if FLP["err"] and not FLP["err"].startswith("busy") else "")
    notes = []
    if not have_bleak:
        notes.append(t("bleak missing - install it"))
    elif FLP["factory"] is None and not flp_adapter():
        notes.append(t("no Bluetooth adapter"))
    near = flp_near()
    lr, bm = FLP["learn"], FLP["bell_msg"]
    if lr["running"] and time.time() - lr["t"] > FLP_BELL_LEARN_S:     # the app gave up after 60 s (its RF|ERR|timeout may be lost)
        lr.update(running=False, ok=False, msg=FLP_RF_ERR["timeout"], t=time.time())
    lmsg = t(lr["msg"]) if lr["msg"] and (lr["running"] or time.time() - lr["t"] < 600) else ""
    if lmsg and lr["detail"] and lr["ok"] is False:
        lmsg += " (" + lr["detail"] + ")"
    bmsg = ""
    if bm["msg"] and time.time() - bm["t"] < 60:
        bmsg = ("🔔 " + bm["name"] + ": " if bm["name"] else "") + t(bm["msg"])
    bells = [dict(b, freq_text=flp_freq_text(b["freq"])) for b in flp_bells()]
    sig = None
    if FLP["connected"] and FLP.get("rssi") is not None:
        sig = "%d dBm" % FLP["rssi"] + ((" · " + t("near" if near else "far")) if CFG.get("flipper_presence") else "")
    return {"ok": True, "on": bool(CFG.get("flipper_on")), "addr": flp_addr(), "connected": bool(FLP["connected"]),
            "connecting": bool(FLP["connecting"]), "line": line, "notes": notes, "signal": sig, "rssi": FLP.get("rssi"), "near": near,
            "app": FLP["app"], "last_ms": FLP["last_ms"], "bleak": have_bleak, "scan": dict(FLP["scan"]), "pairing": bool(FLP["pair"]["running"]),
            "usb": dict(FLP["usb"], msg=t(FLP["usb"]["msg"]) if FLP["usb"]["msg"] else ""), "app_file": bool(fap),
            "app_size": len(fap), "app_bundled": fap_src.startswith("mit MoveEye"), "paired": paired, "hi": bool(FLP["hi"]),
            "pair": {"running": pr["running"], "need_pin": pr["need_pin"], "ok": pr["ok"] if pmsg else None,
                     "msg": t(pmsg) if pmsg else ""},
            "presence": bool(CFG.get("flipper_presence")),
            "bells": bells, "bell_on": bool(CFG.get("flipper_bell_on")), "rf_app": flp_app_rf(), "bell_ev": list(FLP_BELL_EV),
            "bell_ev_t": {e: t(FLP_BELL_LABEL[e]) for e in FLP_BELL_EV},
            "learn": {"running": bool(lr["running"]), "ok": lr["ok"] if lmsg else None, "id": lr["id"] if lmsg else "", "msg": lmsg,
                      "freq": flp_freq_text(lr["freq"]) if lr["freq"] else "", "name": (_flp_bell(lr["id"]) or {}).get("name", "") if lr["id"] else ""},
            "bell_msg": {"msg": bmsg, "ok": bm["ok"] if bmsg else None},
            "t": {k: t(k) for k in ("Flipper Zero", "flp-what", "flp-guide", "flp-usb", "flp-nopin", "Search", "searching …", "Pair", "Forget",
                                     "Reconnect", "Signal", "Download the app (.fap)", "Install the app by USB", "Install «bleak»",
                                     "Last alarm on the Flipper after", "The app is missing – the additional data of MoveEye is incomplete (update).",
                                     "App ready – it comes with MoveEye", "paired ✓",
                                     "Use the Flipper Zero (remote control and alarm pager)",
                                     "Type the 6-digit number shown on the Flipper", "Send number",
                                     "Radio bells", "flp-bell-what", "Learn a bell", "Stop", "Ring now", "Rename", "Delete", "Delete this bell?",
                                     "Name of the bell", "Save", "Rings at", "No bell yet – «Learn a bell», then press the button of your bell.",
                                     "missing on the Flipper", "Ring the radio bells at an alarm (Flipper)",
                                     "Flipper not connected – open the app MoveEye on the Flipper",
                                     "Bells need the Flipper app 0.2.0 – install the app again (USB)")}}


def _flp_scan_start():
    sc = FLP["scan"]
    if sc["running"]:
        return True, ""
    sc.update(running=True, err="")

    def run():
        try:
            sc["found"] = flp_scan(8.0)
        except Exception as e:
            sc["found"], sc["err"] = [], tr_err(str(e))
        sc["running"] = False
    threading.Thread(target=run, name="flipper-scan", daemon=True).start()
    return True, ""


# ---- pairing with the passkey (bluetoothctl, agent «KeyboardOnly»; ungeprüft mit echtem Flipper) --------------------------------------
class FlpBtctl:
    """bluetoothctl as a child process: write lines, read its output line by line (own reader thread)"""

    def __init__(self):
        self.p = subprocess.Popen(["bluetoothctl"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        self.q = queue.Queue()
        threading.Thread(target=self._read, name="flipper-btctl", daemon=True).start()

    def _read(self):
        try:
            for ln in self.p.stdout:
                self.q.put(re.sub(r"\x1b\[[0-9;]*[A-Za-z]|\x01|\x02", "", ln))
        except Exception:
            pass
        self.q.put(None)

    def write(self, line):
        try:
            self.p.stdin.write(line + "\n"); self.p.stdin.flush()
        except Exception:
            pass

    def wait_for(self, pats, timeout):
        """the first output line that contains one of pats -> that pattern, None after the timeout / at the end"""
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                ln = self.q.get(timeout=0.2)
            except queue.Empty:
                continue
            if ln is None:
                return None
            for pt in pats:
                if pt.lower() in ln.lower():
                    return pt
        return None

    def close(self):
        try:
            self.write("quit")
            self.p.wait(3)
        except Exception:
            try:
                self.p.kill()
            except Exception:
                pass


def _flp_pair_work(addr):
    pr = FLP["pair"]
    b = None
    try:
        b = (FLP["btctl"] or FlpBtctl)()
        for c in ("power on", "agent KeyboardOnly", "default-agent", "scan on"):
            b.write(c)
        b.wait_for([addr.upper()], 10.0)                     # the Flipper must be seen once (it advertises while the app is open)
        b.write("pair " + addr)
        # «Failed to pair: org.bluez.Error.AlreadyExists» = already paired: AlreadyExists must win over «Failed to pair» (4.78.1)
        got = b.wait_for(["passkey", "Pairing successful", "AlreadyExists", "Failed to pair"], 30.0)
        if got == "passkey":
            pr.update(need_pin=True, msg="Type the 6-digit number shown on the Flipper")
            t0 = time.time()
            while pr["pin"] is None and time.time() - t0 < 90:
                time.sleep(0.1)
            if pr["pin"] is None:
                raise RuntimeError("no number")
            b.write(pr["pin"])
            pr.update(pin=None, need_pin=False, msg="pairing …")
            got = b.wait_for(["Pairing successful", "AlreadyExists", "Failed to pair"], 30.0)
        ok_ = got in ("Pairing successful", "AlreadyExists")
        if ok_:
            b.write("trust " + addr)
            b.wait_for(["trust succeeded", "Changing"], 5.0)
        b.write("scan off")
        pr.update(ok=ok_, msg="Paired – MoveEye connects now." if ok_ else "Pairing failed – app open? Try again.", t=time.time())
        _flp_log("paired" if ok_ else "pairing failed")
        if ok_:
            FLP.update(next_try=0.0, fails=0, err="")
            FLP["ev"].set()
    except Exception as e:
        pr.update(ok=False, msg="Pairing failed – app open? Try again.", t=time.time())
        _flp_log("pairing: %s" % str(e)[:120])
    finally:
        pr.update(running=False, need_pin=False, pin=None)
        FLP["bond"]["t"] = 0.0                               # ask BlueZ again at the next step of the worker
        if b is not None:
            b.close()


def flp_pair_start(addr):
    if FLP["btctl"] is None and not shutil.which("bluetoothctl"):
        return False, "bluetoothctl is missing (sudo apt install bluez)"
    pr = FLP["pair"]
    if pr["running"]:
        return True, ""
    pr.update(running=True, need_pin=False, pin=None, ok=None, msg="pairing …", t=time.time())
    threading.Thread(target=_flp_pair_work, args=(addr,), name="flipper-pair", daemon=True).start()
    return True, ""


def flp_pair_pin(pin):
    pin = re.sub(r"\s", "", str(pin or ""))
    if not re.fullmatch(r"\d{6}", pin):
        return False, "the number has 6 digits"
    if not FLP["pair"]["need_pin"]:
        return False, "Pairing failed – app open? Try again."
    FLP["pair"]["pin"] = pin
    return True, ""


def flp_api(d):
    """POST /api/flipper -> (ok, error); never touches the protection"""
    d = d or {}
    a = str(d.get("action") or "")
    if a == "on":
        CFG["flipper_on"] = bool(d.get("on")); save_settings()
        if not CFG["flipper_on"]:
            _flp_close()
        FLP["ev"].set()
        return True, ""
    if a == "scan":
        return _flp_scan_start()
    if a == "pair":
        addr = str(d.get("addr") or "").strip()
        if not FLP_ADDR_RE.match(addr):
            return False, "invalid address"
        _flp_close()
        CFG.update(flipper_addr=addr, flipper_on=True); save_settings()
        FLP.update(next_try=time.time() + 120.0, fails=0, err="", lost_t=0.0)   # first the pairing (passkey), then connect
        _flp_log("pairing started by the administrator")
        return flp_pair_start(addr)
    if a == "pin":
        return flp_pair_pin(d.get("pin"))
    if a == "forget":
        _flp_close()
        CFG["flipper_addr"] = ""; save_settings()
        FLP.update(app="", rssi=None, lost_t=0.0)
        return True, ""
    if a == "reconnect":
        _flp_close()
        FLP.update(next_try=0.0, fails=0, lost_t=0.0)
        FLP["ev"].set()
        return True, ""
    if a == "usb":
        return flp_usb_install()
    if a.startswith("bell_"):
        return flp_bell_api(a, d)
    if a == "install":
        if not d.get("confirm"):
            return False, "install refused - confirm first"
        try:
            ok_, err = gpb_install(True)                     # the same installer as the GoPro (639zzzzzzf): apt python3-bleak, else pip
            FLP["bleak"] = None
            return ok_, err
        except NameError:
            return False, "unknown action"
    return False, "unknown action"


def _639zzzzzzzzzzs_routes(app, reply, body):                  # + 639zzzzzzzzzzs: /api/flipper (GET state, POST actions), /api/flipper/app
    from flask import request, g, send_file

    def _deny(L):
        return getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on")

    @app.route("/api/flipper", methods=["GET", "POST"])
    def api_flipper():
        d = body() if request.method == "POST" else {}
        d = d if isinstance(d, dict) else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if _deny(L):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            ok_, err = flp_api(d)
            st = flp_state(L)
            st.update(ok=ok_, error=tr_err(err, L) if err else None)
            return reply(st, 200 if ok_ else 400)
        return reply(flp_state(L))

    @app.route("/api/flipper/app")
    def api_flipper_app():
        L = norm_lang(request.args.get("lang") or CFG.get("lang"))
        if _deny(L):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        data = flp_fap_bytes()[0]
        if not data:
            return reply({"ok": False, "error": tr("The app is missing – the additional data of MoveEye is incomplete (update).", L)}, 404)
        import io as _io
        return send_file(_io.BytesIO(data), as_attachment=True, download_name="moveeye.fap", mimetype="application/octet-stream")


ROUTE_HOOKS.append(_639zzzzzzzzzzs_routes)                 # Phase 2 (P8a): the web routes of this part, in part order (550)

_FLP_ROW = ("d:flipper", ("Fernbedienung und Alarm-Pager über Bluetooth", "Télécommande et bipeur d’alarme par Bluetooth",
                          "Telecomando e cercapersone d’allarme via Bluetooth", "Telecumond e pager d’alarm via Bluetooth"),
            "Remote control and alarm pager over Bluetooth")
try:                                                     # 639zzzg «Mehr-Stil»: the row in «Zusatzgeräte» after «GPS-Modul»
    _DX_MS.setdefault(_FLP_ROW[0], _FLP_ROW[1]); _DX_EN.setdefault(_FLP_ROW[0], _FLP_ROW[2])
    DE.setdefault(_FLP_ROW[0], _FLP_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_FLP_ROW[0], _FLP_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] in ("sec:GPS module", "sec:Storm warning", "sec:Extra sensors")]
        if _ix and not any(it and it[0] == "sec:" + FLP_SECTION for it in _items):
            _items.insert(_ix[-1] + 1, ["sec:" + FLP_SECTION, _FLP_ROW[0], ""])
except NameError:
    pass

FLIPPER_JS = r"""
<script>
(function () {
  try { const D = /*FLPDE*/{}; if (typeof I18N !== "undefined") for (const L in D) if (I18N[L]) for (const k in D[L]) if (!(k in I18N[L])) I18N[L][k] = D[L][k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null;
  const P = d => fetch("/api/flipper", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j || !j.t) return;
    const t = j.t, q = s => BOX.querySelector(s);
    q(".fz-what").textContent = t["flp-what"];
    q(".fz-line").textContent = "🐬 " + (j.line || "") + (j.signal ? " · 📶 " + t["Signal"] + " " + j.signal : "");
    q(".fz-notes").textContent = (j.notes || []).map(x => "⚠ " + x).join("\n");
    q(".fz-ms").textContent = j.last_ms != null ? t["Last alarm on the Flipper after"] + " " + j.last_ms + " ms" : "";
    q(".fz-guide").textContent = t["flp-guide"]; q(".fz-nopin").textContent = "🛡 " + t["flp-nopin"];
    const sb = q(".fz-scan"); sb.textContent = "🔍 " + (j.scan.running ? t["searching …"] : t["Search"]); sb.disabled = !!j.scan.running || !j.bleak;
    q(".fz-forget").textContent = "✂ " + t["Forget"]; q(".fz-forget").hidden = !j.addr;
    q(".fz-re").textContent = "🔄 " + t["Reconnect"]; q(".fz-re").hidden = !j.addr || !j.on;
    const ib = q(".fz-inst"); ib.textContent = "⬇ " + t["Install «bleak»"]; ib.hidden = !!j.bleak;
    const fl = q(".fz-found"); fl.textContent = "";
    (j.scan.found || []).forEach(f => { const r = E("div", "fz-row"), b = E("button", "", "🔗 " + t["Pair"]); b.type = "button";
      const mine = j.addr && f.addr && f.addr.toUpperCase() === j.addr.toUpperCase() && j.paired;
      b.onclick = () => act({action: "pair", addr: f.addr}); r.append(E("span", "", "📡 " + (f.name || "Flipper") + (f.rssi != null ? " (" + f.rssi + " dBm)" : "") + (mine ? " · " + t["paired ✓"] : "")), b); fl.appendChild(r); });
    if (j.scan.err) fl.appendChild(E("div", "err", "⚠ " + j.scan.err));
    const pb = q(".fz-pin"); pb.hidden = !j.pair.need_pin;
    q(".fz-pinl").textContent = t["Type the 6-digit number shown on the Flipper"]; q(".fz-pinb").textContent = "🔢 " + t["Send number"];
    const pm = q(".fz-pmsg"); pm.textContent = j.pair.msg ? (j.pair.running ? "⏳ " : j.pair.ok === false ? "⚠ " : "✓ ") + j.pair.msg : "";
    q(".fz-usbhint").textContent = t["flp-usb"];
    const dl = q(".fz-dl"); dl.textContent = "⬇ " + t["Download the app (.fap)"]; dl.hidden = !j.app_file;
    const ub = q(".fz-usb"); ub.textContent = "🔌 " + t["Install the app by USB"]; ub.disabled = !j.app_file || !!j.usb.running;
    q(".fz-noapp").textContent = j.app_file ? (j.app_bundled ? "✓ " + t["App ready – it comes with MoveEye"] + " (" + Math.round(j.app_size / 1024) + " KB)" : "") : "⚠ " + t["The app is missing – the additional data of MoveEye is incomplete (update)."];
    const m = q(".fz-msg"); m.textContent = j.error ? "⚠ " + j.error : (j.usb.msg ? (j.usb.running ? "⏳ " : j.usb.ok === false ? "⚠ " : "✓ ") + j.usb.msg : "");
    m.className = "fz-msg " + ((j.error || j.usb.ok === false) ? "err" : "mut");
    if (j.bells) bells(j);
    wake(j.scan.running || j.usb.running || j.connecting || j.pair.running || (j.learn && j.learn.running) ? 1000 : 4000);
  }
  // Paket 2: Funk-Klingeln - eine Liste (keine eigene Hülle): je Klingel Name, Band, Auslöser, «Jetzt läuten», Umbenennen, Löschen
  let BK = "", LID = "";
  function bells(j) {
    const t = j.t, q = s => BOX.querySelector(s), online = j.connected && j.hi;
    q(".fz-bt").textContent = "🔔 " + t["Radio bells"]; q(".fz-bwhat").textContent = t["flp-bell-what"];
    q(".fz-bnote").textContent = !online ? "ℹ " + t["Flipper not connected – open the app MoveEye on the Flipper"] :
      (j.rf_app === false ? "⚠ " + t["Bells need the Flipper app 0.2.0 – install the app again (USB)"] : "");
    const lb = q(".fz-learn"); lb.textContent = j.learn.running ? "✖ " + t["Stop"] : "➕ " + t["Learn a bell"];
    lb.disabled = !j.learn.running && (!online || j.rf_app === false); lb.dataset.run = j.learn.running ? "1" : "";
    const lm = q(".fz-lmsg");
    lm.textContent = j.learn.msg ? (j.learn.running ? "⏳ " : j.learn.ok === false ? "⚠ " : "✓ ") + j.learn.msg + (j.learn.running && j.learn.freq ? " · " + j.learn.freq : "") : "";
    lm.className = "fz-lmsg " + (j.learn.ok === false ? "err" : "mut");
    const nb = q(".fz-lname"), ni = nb.querySelector("input");
    if (j.learn.ok && j.learn.id) { if (LID !== j.learn.id) { LID = j.learn.id; ni.value = j.learn.name || ""; } nb.hidden = false; } else { nb.hidden = true; LID = ""; }
    nb.querySelector("button").textContent = "💾 " + t["Save"]; ni.placeholder = t["Name of the bell"]; ni.setAttribute("aria-label", t["Name of the bell"]);
    const bm = q(".fz-bmsg"); bm.textContent = j.bell_msg.msg || ""; bm.className = "fz-bmsg " + (j.bell_msg.ok === false ? "err" : "mut");
    const key = JSON.stringify([j.bells, online, j.rf_app, L(), t["Ring now"]]);
    if (key === BK) return;
    BK = key;
    const list = q(".fz-blist"); list.textContent = "";
    if (!j.bells.length) list.appendChild(E("div", "mut", t["No bell yet – «Learn a bell», then press the button of your bell."]));
    j.bells.forEach(b => {
      const r = E("div", "fz-bell"); r.dataset.id = b.id;
      r.append(E("div", "fz-bname", "🔔 " + b.name), E("div", "mut", b.freq_text + " · " + b.proto + (b.missing ? " · ⚠ " + t["missing on the Flipper"] : "")));
      const evs = E("div", "fz-evs"); evs.appendChild(E("span", "mut", t["Rings at"] + ":"));
      j.bell_ev.forEach(e => { const l = E("label", "fz-ev"), c = E("input"); c.type = "checkbox"; c.checked = !!b.ev[e]; c.dataset.ev = e;
        c.onchange = () => act({action: "bell_events", id: b.id, ev: {[e]: c.checked}}); l.append(c, document.createTextNode(" " + j.bell_ev_t[e])); evs.appendChild(l); });
      const bt = E("div", "btns"), ring = E("button", "fz-ring", "🔔 " + t["Ring now"]), ren = E("button", "sec", "✏ " + t["Rename"]), del = E("button", "sec", "🗑 " + t["Delete"]);
      [ring, ren, del].forEach(x => x.type = "button");
      ring.disabled = !online || b.missing || j.rf_app === false; ring.onclick = () => act({action: "bell_ring", id: b.id});
      ren.onclick = () => { const v = prompt(t["Name of the bell"], b.name); if (v && v.trim()) act({action: "bell_name", id: b.id, name: v.trim()}); };
      del.onclick = () => { if (confirm(t["Delete this bell?"] + "\n" + b.name)) act({action: "bell_del", id: b.id, confirm: true}); };
      bt.append(ring, ren, del); r.append(evs, bt); list.appendChild(r);
    });
  }
  const load = () => fetch("/api/flipper?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} }
  window.flipperPanel = function (d) {
    if (d.querySelector("#flipperpanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "flipperpanel";
    const css = E("style");
    css.textContent = "#flipperpanel .fz-notes,#flipperpanel .fz-msg{white-space:pre-wrap;margin:6px 0}#flipperpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}" +
      "#flipperpanel .btns button,#flipperpanel .btns a{flex:1 1 140px;min-height:44px}#flipperpanel .fz-row{display:flex;gap:8px;align-items:center;justify-content:space-between;margin-top:6px}" +
      "#flipperpanel .fz-line{font-weight:600;margin-top:6px}#flipperpanel .fz-box{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:8px}" +
      "#flipperpanel .fz-bt,#flipperpanel .fz-bname{font-weight:600}#flipperpanel .fz-bell{border-top:1px solid var(--line);padding-top:8px;margin-top:8px}" +
      "#flipperpanel .fz-evs{display:flex;flex-wrap:wrap;gap:2px 14px;align-items:center;margin-top:4px}#flipperpanel .fz-ev{display:inline-flex;align-items:center;gap:4px;min-height:36px}" +
      "#flipperpanel .fz-bell .btns button{flex:1 1 90px;white-space:nowrap}#flipperpanel .fz-lname button{flex:0 0 auto;white-space:nowrap;min-height:40px}" +
      "#flipperpanel .fz-lname input{flex:1 1 auto;min-height:40px}#flipperpanel .fz-lmsg,#flipperpanel .fz-bmsg{white-space:pre-wrap;margin:6px 0}";
    BOX.appendChild(css);
    BOX.append(E("div", "mut fz-what"), E("div", "fz-line"), E("div", "mut fz-notes"), E("div", "mut fz-ms"));
    const gb = E("div", "fz-box"); gb.appendChild(E("div", "fz-guide"));
    const bb = E("div", "btns");
    [["fz-scan", "", {action: "scan"}], ["fz-re", "sec", {action: "reconnect"}], ["fz-forget", "sec", {action: "forget"}]].forEach(([c, k, a]) => {
      const b = E("button", (k + " " + c).trim()); b.type = "button"; b.onclick = () => act(a); bb.appendChild(b); });
    const ib = E("button", "sec fz-inst"); ib.type = "button"; ib.onclick = () => { if (confirm(ib.textContent + "?")) act({action: "install", confirm: true}); }; bb.appendChild(ib);
    const pin = E("div", "fz-pin fz-row"), pl = E("span", "fz-pinl"), pi = E("input"), pbt = E("button", "fz-pinb");
    pi.type = "text"; pi.inputMode = "numeric"; pi.maxLength = 6; pi.autocomplete = "off"; pi.setAttribute("aria-label", "PIN"); pbt.type = "button";
    pbt.onclick = () => { const v = pi.value; pi.value = ""; act({action: "pin", pin: v}); }; pin.append(pl, pi, pbt); pin.hidden = true;
    gb.append(bb, E("div", "fz-found"), pin, E("div", "mut fz-pmsg"), E("div", "mut fz-nopin")); BOX.appendChild(gb);
    const bx = E("div", "fz-box fz-bells"), lbb = E("div", "btns"), lbt = E("button", "fz-learn");
    lbt.type = "button"; lbt.onclick = () => act({action: lbt.dataset.run ? "bell_stop" : "bell_learn"}); lbb.appendChild(lbt);
    const ln = E("div", "fz-lname fz-row"), li = E("input"), ls = E("button", "fz-lsave"); li.type = "text"; li.maxLength = 40; ls.type = "button";
    ls.onclick = () => { if (li.value.trim() && LID) act({action: "bell_name", id: LID, name: li.value.trim()}); }; ln.append(li, ls); ln.hidden = true;
    bx.append(E("div", "fz-bt"), E("div", "mut fz-bwhat"), E("div", "mut fz-bnote"), lbb, E("div", "mut fz-lmsg"), ln, E("div", "fz-blist"), E("div", "mut fz-bmsg"));
    BOX.appendChild(bx);
    const ub = E("div", "fz-box"); ub.appendChild(E("div", "fz-usbhint"));
    const b2 = E("div", "btns"), dl = E("a", "btn sec fz-dl"), us = E("button", "fz-usb"); dl.href = "/api/flipper/app"; dl.setAttribute("download", "moveeye.fap");
    us.type = "button"; us.onclick = () => act({action: "usb"}); b2.append(dl, us); ub.append(b2, E("div", "mut fz-noapp"), E("div", "fz-msg mut")); BOX.appendChild(ub);
    d.appendChild(BOX); load();
  };
})();
</script>
"""
_FLP_GRP = '{sec: "GPS module", ic: "🛰️"}, '
if '{sec: "Flipper Zero"' not in WEB_PAGE and _FLP_GRP in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_FLP_GRP, _FLP_GRP + '{sec: "Flipper Zero", title: "Flipper Zero", ic: "🐬"}, ', 1)
_FLP_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _FLP_SEC in WEB_PAGE and "window.flipperPanel) flipperPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_FLP_SEC, _FLP_SEC + '\n    if (sec.id === "Flipper Zero" && window.flipperPanel) flipperPanel(d);   // 639zzzzzzzzzzs', 1)
_FLP_DE = {"de": {"Flipper Zero": DE.get("Flipper Zero")}}
for _L in ("fr", "it", "rm"):
    _FLP_DE[_L] = {"Flipper Zero": TRX[_L].get("Flipper Zero")}
WEB_PAGE = WEB_PAGE.replace("</body>", FLIPPER_JS.replace("/*FLPDE*/{}", "/*FLPDE*/" + json.dumps(_FLP_DE, ensure_ascii=False), 1) + "</body>", 1)


# ---- window (Tkinter): the same under Einstellungen → Zusatzgeräte → Flipper Zero --------------------------------------------------
_flp_tk_build_section_base = App._build_section


def _flp_tk_build_section(self, sec, sbody, settings_parent=None):
    _flp_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != FLP_SECTION:
        return
    try:
        _flp_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", ("Window: Flipper section: %s" % e)[:160])


def _flp_tk_panel(app, sbody):
    s0 = flp_state()
    t = s0["t"]
    ttk.Label(sbody, text=t["flp-what"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    line = ttk.Label(sbody, text="", wraplength=330, justify="left"); line.pack(anchor="w", pady=(6, 0))
    notes = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); notes.pack(anchor="w")
    ttk.Label(sbody, text=t["flp-guide"], wraplength=330, justify="left").pack(anchor="w", pady=(6, 0))
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    lb = tk.Listbox(sbody, height=4, exportselection=False); lb.pack(fill="x", pady=(4, 0))
    msg = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    rows = {"found": []}

    def act(**kw):
        ok_, err = flp_api(kw)
        msg.config(text=("⚠ " + tr_err(err)) if err else "")
        app.root.after(800, tick)

    def pair():
        s = lb.curselection()
        if s and s[0] < len(rows["found"]):
            act(action="pair", addr=rows["found"][s[0]]["addr"])

    ttk.Button(bf, text="🔍 " + t["Search"], command=lambda: act(action="scan")).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf, text="🔗 " + t["Pair"], command=pair).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf, text="✂ " + t["Forget"], style="Sec.TButton", command=lambda: act(action="forget")).pack(side="left", expand=True, fill="x")
    pf = ttk.Frame(sbody)
    ttk.Label(pf, text=t["Type the 6-digit number shown on the Flipper"], wraplength=200, justify="left").pack(side="left")
    pin_e = ttk.Entry(pf, width=8); pin_e.pack(side="left", padx=4)

    def send_pin():
        v = pin_e.get(); pin_e.delete(0, "end"); act(action="pin", pin=v)
    ttk.Button(pf, text=t["Send number"], command=send_pin).pack(side="left")
    pmsg = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); pmsg.pack(anchor="w")
    ttk.Label(sbody, text="🛡 " + t["flp-nopin"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w", pady=(4, 0))
    ttk.Label(sbody, text=t["flp-usb"], wraplength=330, justify="left").pack(anchor="w", pady=(8, 0))
    ub = ttk.Button(sbody, text="🔌 " + t["Install the app by USB"], command=lambda: act(action="usb")); ub.pack(fill="x", pady=(4, 0))
    msg.pack(anchor="w", pady=(4, 0))
    # Paket 2: Funk-Klingeln (wie im Browser: Liste, Auslöser der gewählten Klingel, anlernen, läuten, umbenennen, löschen)
    ttk.Label(sbody, text="🔔 " + t["Radio bells"]).pack(anchor="w", pady=(10, 0))
    ttk.Label(sbody, text=t["flp-bell-what"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    bnote = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); bnote.pack(anchor="w")
    blb = tk.Listbox(sbody, height=4, exportselection=False); blb.pack(fill="x", pady=(4, 0))
    evf = ttk.Frame(sbody); evf.pack(fill="x", pady=(2, 0))
    ttk.Label(evf, text=t["Rings at"] + ":").pack(side="left")
    evv = {}
    bsel = {"id": "", "bells": [], "asked": ""}

    def ev_set(e):
        if bsel["id"]:
            act(action="bell_events", id=bsel["id"], ev={e: bool(evv[e].get())})
    for e in FLP_BELL_EV:
        evv[e] = tk.BooleanVar(value=False)
        ttk.Checkbutton(evf, text=_flp_t(FLP_BELL_LABEL[e]), variable=evv[e], command=lambda e=e: ev_set(e)).pack(side="left", padx=(4, 0))

    def bell_pick(_e=None):
        cs = blb.curselection()
        if cs and cs[0] < len(bsel["bells"]):
            b = bsel["bells"][cs[0]]
            bsel["id"] = b["id"]
            for e in FLP_BELL_EV:
                evv[e].set(bool(b["ev"].get(e)))
    blb.bind("<<ListboxSelect>>", bell_pick)

    def bell_name(bid, old):
        from tkinter import simpledialog
        v = simpledialog.askstring("MoveEye", t["Name of the bell"], initialvalue=old, parent=sbody)
        if v and v.strip():
            act(action="bell_name", id=bid, name=v.strip())

    def bell_del():
        from tkinter import messagebox as _mb
        b = next((x for x in bsel["bells"] if x["id"] == bsel["id"]), None)
        if b and _mb.askyesno("MoveEye", t["Delete this bell?"] + "\n" + b["name"], parent=sbody):
            act(action="bell_del", id=b["id"], confirm=True)
    bf2 = ttk.Frame(sbody); bf2.pack(fill="x", pady=(4, 0))
    lbtn = ttk.Button(bf2, text="➕ " + t["Learn a bell"], command=lambda: act(action="bell_stop" if FLP["learn"]["running"] else "bell_learn"))
    lbtn.pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf2, text="🔔 " + t["Ring now"], command=lambda: bsel["id"] and act(action="bell_ring", id=bsel["id"])).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf2, text="✏ " + t["Rename"], style="Sec.TButton",
               command=lambda: bsel["id"] and bell_name(bsel["id"], next((x["name"] for x in bsel["bells"] if x["id"] == bsel["id"]), ""))).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf2, text="🗑 " + t["Delete"], style="Sec.TButton", command=bell_del).pack(side="left", expand=True, fill="x")
    bmsg = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); bmsg.pack(anchor="w", pady=(4, 0))

    def paint(j):
        line.config(text="🐬 " + j["line"] + ((" · 📶 " + j["signal"]) if j["signal"] else ""))
        notes.config(text="\n".join("⚠ " + n for n in j["notes"]) + ("" if j["app_file"] else ("\n" if j["notes"] else "") + t["The app is missing – the additional data of MoveEye is incomplete (update)."]))
        rows["found"] = list(j["scan"]["found"])
        lb.delete(0, "end")
        for f in rows["found"]:
            mine = j["paired"] and str(f.get("addr") or "").upper() == str(j["addr"] or "").upper()
            lb.insert("end", "📡 %s (%s)%s" % (f["name"] or "Flipper", f["rssi"], (" · " + t["paired ✓"]) if mine else ""))
        if j["scan"]["running"]:
            lb.insert("end", "🔍 " + t["searching …"])
        if j["usb"]["msg"]:
            msg.config(text=j["usb"]["msg"])
        pmsg.config(text=j["pair"]["msg"])
        if j["pair"]["need_pin"]:
            pf.pack(fill="x", pady=(4, 0), before=pmsg)
        else:
            pf.pack_forget()
        ub.state(["disabled"] if (not j["app_file"] or j["usb"]["running"]) else ["!disabled"])
        online = j["connected"] and j["hi"]
        bnote.config(text=("ℹ " + t["Flipper not connected – open the app MoveEye on the Flipper"]) if not online else
                     (("⚠ " + t["Bells need the Flipper app 0.2.0 – install the app again (USB)"]) if j["rf_app"] is False else ""))
        if [b["id"] + b["name"] + str(b["missing"]) for b in j["bells"]] != [b["id"] + b["name"] + str(b["missing"]) for b in bsel["bells"]]:
            blb.delete(0, "end")
            for b in j["bells"]:
                blb.insert("end", "🔔 %s · %s · %s%s" % (b["name"], b["freq_text"], b["proto"], (" · ⚠ " + t["missing on the Flipper"]) if b["missing"] else ""))
            if not j["bells"]:
                blb.insert("end", t["No bell yet – «Learn a bell», then press the button of your bell."])
        bsel["bells"] = list(j["bells"])
        lbtn.config(text=("✖ " + t["Stop"]) if j["learn"]["running"] else ("➕ " + t["Learn a bell"]))
        bmsg.config(text="\n".join(x for x in (j["learn"]["msg"], j["bell_msg"]["msg"]) if x))
        if j["learn"]["ok"] and j["learn"]["id"] and bsel["asked"] != j["learn"]["id"]:
            bsel["asked"] = j["learn"]["id"]                 # learned: ask for the name once (like the page)
            app.root.after(50, lambda: bell_name(j["learn"]["id"], j["learn"]["name"]))

    def tick():
        try:
            if not line.winfo_exists():
                return
            j = flp_state()
            paint(j)
            app.root.after(1000 if (j["scan"]["running"] or j["usb"]["running"] or j["pair"]["running"] or j["learn"]["running"]) else 4000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(400, tick)


# wraps: App._build_section
App._build_section = _flp_tk_build_section


# ---- the manual: one paragraph at the end of «Kamera & Kopf» ----------------------------------------------------------------------
HELP_FLP = {
    "de": '<p id="flipper-help"><b>🐬 Flipper Zero (Einstellungen → Zusatzgeräte → Flipper Zero, nur Administrator):</b> Fernbedienung und '
          'Alarm-Pager über Bluetooth. App «MoveEye» auf dem Flipper (herunterladen oder mit dem USB-Kabel am Pi «App per USB aufspielen»), '
          'öffnen (Apps → Bluetooth → MoveEye), hier «Suchen» und koppeln – beim ersten Mal einmal die 6-stellige Zahl vom Flipper eingeben. Bei einem Alarm vibriert der Flipper sofort (ab Werk innert 1.5 s), der Zustand kommt '
          'alle 30 s (einstellbar). Am Flipper: Schutz Aus / Wachsam / Voll (Aus ohne PIN), Licht, «Gäste erwartet», Kopf mit dem Steuerkreuz '
          'und zu den gespeicherten Punkten (Teach-in). Nur mit offener App. Bricht die Verbindung ab, vibriert der Flipper, MoveEye meldet es '
          'still aufs Handy und verbindet von selbst neu.</p>'
          '<p id="flipper-bell-help"><b>🔔 Funk-Klingeln über den Flipper (433 / 868 MHz):</b> unter Flipper Zero «Klingel anlernen» drücken, '
          'dann die Taste der Klingel drücken (der Flipper hört 60 s abwechselnd auf 433.92 und 868.35 MHz) und einen Namen geben – oder am '
          'Flipper Bedienung › Funk-Klingeln › «+ Neu anlernen». Je Klingel wählst du, wobei sie läutet (Person, Tier, Bewegung, Geräusch, '
          'Veränderung am Platz; ab Werk nur Person); «Jetzt läuten» zum Ausprobieren, am Flipper läutet OK in der Liste, auf der Startseite ▲ die Klingel 1 (ab App 0.2.1). Nur eigene '
          'Klingeln mit festem Code: einen wechselnden Code (Rolling-Code) meldet der Flipper, die offizielle Firmware sendet ihn nicht. '
          'Gesendet wird nur in den Bändern, die in der Region des Flippers erlaubt sind (die Firmware prüft das). Die Codes bleiben auf '
          'der SD-Karte des Flippers (apps_data/moveeye/klingeln).</p>',
    "en": '<p id="flipper-help"><b>🐬 Flipper Zero (Settings → Extra devices → Flipper Zero, administrator only):</b> remote control and '
          'alarm pager over Bluetooth. App «MoveEye» on the Flipper (download it or, with the USB cable on the Pi, «Install the app by USB»), '
          'open it (Apps → Bluetooth → MoveEye), «Search» here and pair – the first time type the 6-digit number from the Flipper once. At an alarm the Flipper vibrates at once (by default within 1.5 s), the state comes every '
          '30 s (adjustable). On the Flipper: protection Off / Watchful / Full (Off without a PIN), light, «Guests expected», head with the '
          'd-pad and to the taught points. Only with the app open. If the connection drops, the Flipper vibrates, MoveEye tells the phone '
          'quietly and reconnects by itself.</p>'
          '<p id="flipper-bell-help"><b>🔔 Radio bells over the Flipper (433 / 868 MHz):</b> under Flipper Zero press «Learn a bell», then '
          'the button of the bell (the Flipper listens for 60 s, switching between 433.92 and 868.35 MHz) and give it a name – or on the '
          'Flipper Bedienung › Funk-Klingeln › «+ Neu anlernen». For each bell you choose when it rings (Person, Animal, Movement, Noise, '
          'Change at the place; by default only Person); «Ring now» to try it, on the Flipper OK in the list rings it, on the start page ▲ rings bell 1 (from app 0.2.1). Only your own bells '
          'with a fixed code: the Flipper reports a rolling code, the official firmware does not send it. It sends only in the bands '
          'allowed in the region of the Flipper (the firmware checks this). The codes stay on the SD card of the Flipper.</p>',
    "fr": '<p id="flipper-help"><b>🐬 Flipper Zero (Réglages → Appareils supplémentaires → Flipper Zero, administrateur seulement) :</b> '
          'télécommande et bipeur d’alarme par Bluetooth. App « MoveEye » sur le Flipper (télécharger ou « Installer l’app par USB »), '
          'l’ouvrir (Apps → Bluetooth → MoveEye), « Rechercher » ici et coupler – la première fois, saisir une fois le nombre à 6 chiffres du Flipper. À une alarme le Flipper vibre tout de suite, l’état arrive toutes les 30 s. '
          'Sur le Flipper : protection Arrêt / Vigilant / Complet (Arrêt sans PIN), lumière, « Invités attendus », tête. Seulement avec l’app '
          'ouverte. Si la connexion se coupe, MoveEye le signale discrètement et se reconnecte tout seul.</p>'
          '<p id="flipper-bell-help"><b>🔔 Sonnettes radio par le Flipper (433 / 868 MHz) :</b> sous Flipper Zero « Apprendre une sonnette », '
          'puis appuyer sur le bouton de la sonnette (le Flipper écoute 60 s, en alternant 433.92 et 868.35 MHz) et lui donner un nom – ou sur '
          'le Flipper Bedienung › Funk-Klingeln › « + Neu anlernen ». Pour chaque sonnette tu choisis quand elle sonne (Personne, Animal, '
          'Mouvement, Bruit, Changement sur place ; par défaut seulement Personne) ; « Sonner maintenant » pour essayer ; sur la page d’accueil du Flipper, ▲ fait sonner la sonnette 1 (dès l’app 0.2.1). Seulement tes '
          'propres sonnettes à code fixe : le Flipper signale un code tournant (rolling code), le firmware officiel ne l’émet pas. Il émet '
          'seulement dans les bandes permises dans sa région (le firmware le vérifie).</p>',
    "it": '<p id="flipper-help"><b>🐬 Flipper Zero (Impostazioni → Dispositivi aggiuntivi → Flipper Zero, solo amministratore):</b> '
          'telecomando e cercapersone d’allarme via Bluetooth. App «MoveEye» sul Flipper (scaricala o «Installa l’app via USB»), aprila, '
          'qui «Cerca» e accoppia (Apps → Bluetooth → MoveEye) – la prima volta inserisci una volta il numero di 6 cifre del Flipper. A un allarme il Flipper vibra subito, lo stato arriva ogni 30 s. Sul Flipper: protezione '
          'Spento / Vigile / Completo (Spento senza PIN), luce, «Ospiti attesi», testa. Solo con l’app aperta. Se la connessione cade, '
          'MoveEye lo segnala in modo discreto e si riconnette da solo.</p>'
          '<p id="flipper-bell-help"><b>🔔 Campanelli radio tramite il Flipper (433 / 868 MHz):</b> sotto Flipper Zero «Impara un '
          'campanello», poi premi il tasto del campanello (il Flipper ascolta 60 s, alternando 433.92 e 868.35 MHz) e dagli un nome – o sul '
          'Flipper Bedienung › Funk-Klingeln › «+ Neu anlernen». Per ogni campanello scegli quando suona (Persona, Animale, Movimento, '
          'Rumore, Cambiamento sul posto; di fabbrica solo Persona); «Suona ora» per provare; sulla pagina iniziale del Flipper ▲ fa suonare il campanello 1 (dall’app 0.2.1). Solo campanelli tuoi a codice fisso: il '
          'Flipper segnala un codice variabile (rolling code), il firmware ufficiale non lo trasmette. Trasmette solo nelle bande '
          'permesse nella sua regione (lo controlla il firmware).</p>',
    "rm": '<p id="flipper-help"><b>🐬 Flipper Zero (Parameters → Apparats supplementars → Flipper Zero, mo administratur):</b> telecumond e '
          'pager d’alarm via Bluetooth. App «MoveEye» sin il Flipper (telechargiar u «Installar l’app per USB»), l’avrir, qua «Tschertgar» '
          'e cupplar (Apps → Bluetooth → MoveEye) – l’emprima giada endatar ina giada il numer da 6 cifras dal Flipper. Tar in alarm vibrescha il Flipper immediat, il stadi vegn mintga 30 s. Sin il Flipper: protecziun Ora / '
          'Attent / Cumplet (Ora senza PIN), glisch, «Giasts spetgads», chau. Mo cun l’app averta. Sche la colliaziun va a perder, '
          'annunzia MoveEye quai quietamain e collia sez danovamain.</p>'
          '<p id="flipper-bell-help"><b>🔔 Scalins radio via il Flipper (433 / 868 MHz):</b> sut Flipper Zero «Emprender in scalin», lura '
          'smatgar il buttun dal scalin (il Flipper taidla 60 s, alternond 433.92 e 868.35 MHz) e al dar in num – u sin il Flipper Bedienung › '
          'Funk-Klingeln › «+ Neu anlernen». Per mintga scalin tschernas ti cura ch’el scalina (Persuna, Animal, Moviment, Canera, Midada '
          'al lieu; da fabrica mo Persuna); «Scalinar ussa» per empruvar; sin la pagina da partenza dal Flipper scalina ▲ il scalin 1 (dapi l’app 0.2.1). Mo agens scalins cun code fix: il Flipper annunzia in code '
          'variabel (rolling code), il firmware uffizial nu al trametta betg. El trametta mo en las bandas permessas en sia regiun (il '
          'firmware controllescha quai).</p>',
}


def _help_flp(doc, lang):
    i = doc.find('<section id="camera"')
    if i < 0 or 'id="flipper-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_FLP[lang] + doc[j:] if j >= 0 else doc


_hp_en_flp = HELP_PAGE.find('<div lang="en">')
if _hp_en_flp > 0:
    HELP_PAGE = _help_flp(HELP_PAGE[:_hp_en_flp], "de") + _help_flp(HELP_PAGE[_hp_en_flp:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_flp(HELP_X[_L], _L)


def flp_selftest():
    """Protokoll (Zeilen, 200 Byte, keine «|»), Befehle über die üblichen Wege, nie ohne Administrator koppeln, Texte"""
    g_ = globals()
    keep = {k: CFG.get(k) for k in ("armed", "protect_level", "light_white", "gl_on", "pan", "tilt", "flipper_on", "flipper_addr", "lang",
                                    "flipper_bells", "flipper_bell_on", "flipper_bell_gap_s")}
    keep_fn = {k: g_[k] for k in ("save_settings", "log_event", "servo_blocked", "protect_set", "flp_send")}
    keep_flp = {k: FLP[k] for k in ("app", "connected", "hi", "bell_t", "rf_in")}
    keep_flp["learn"], keep_flp["bell_msg"] = dict(FLP["learn"]), dict(FLP["bell_msg"])
    keep_wp = list(WAYPOINTS)
    calls = []
    try:
        g_["save_settings"] = lambda *a, **k: None
        g_["log_event"] = lambda *a, **k: None
        g_["servo_blocked"] = lambda: ""
        g_["protect_set"] = lambda lv, who="web", answers=None: (calls.append((lv, who)), (True, ""))[1]
        CFG.update(light_white="off", pan=50.0, tilt=50.0, lang="de")
        WAYPOINTS[:] = [[20.0, 50.0, "Zelt"], [80.0, 40.0, "Feuer|stelle"], [50.0, 50.0]]
        assert flp_line("ST", "x" * 300).endswith(b"\n") and len(flp_line("ST", "ä" * 300)) <= 201, "at most 200 bytes"
        assert flp_field("a|b\nc") == "a b c" and flp_field("") == "-" and flp_field("x,y", lst=True) == "x y"
        assert flp_dirs() == ["Zelt", "Feuer stelle"] and flp_dirs_line() == b"DIRS|Zelt,Feuer stelle\n"
        st = flp_status_line().decode()
        assert st.startswith("ST|") and st.count("|") == 14 and st.endswith("\n") and len(st.encode()) <= 201, st
        assert flp_handle_line("PING") == [b"PONG\n"] and flp_handle_line("") == [] and flp_handle_line("XYZ|1") == []
        assert flp_handle_line("HI|0.1.0") == [] and FLP["app"] == "0.1.0", "HI: nothing back (the Flipper asks with GET)"
        assert [x.split(b"|")[0] for x in flp_handle_line("GET")] == [b"CF", b"DIRS", b"ST"], "GET -> CF, DIRS, ST"
        assert flp_handle_line("CMD|LICHT")[0].startswith(b"ST|") and flp_handle_line("CMD|LICHT")[0].startswith(b"ST|"), "CMD -> ST"
        flp_handle_line("CMD|MODE|aus"); flp_handle_line("CMD|MODE|voll"); flp_handle_line("CMD|MODE|kaputt")
        assert calls == [("off", "flipper"), ("full", "flipper")], calls
        flp_handle_line("CMD|LICHT"); assert CFG["light_white"] == "on"; flp_handle_line("CMD|LICHT"); assert CFG["light_white"] == "off"
        flp_handle_line("CMD|KOPF|1|0"); assert CFG["pan"] > 50.0, "head right"
        flp_handle_line("CMD|KOPF|9|-9"); assert CFG["tilt"] < 50.0, "clamped to one step"
        g_["servo_blocked"] = lambda: "estop"
        p = (CFG["pan"], CFG["tilt"]); flp_handle_line("CMD|KOPF|-1|1"); assert (CFG["pan"], CFG["tilt"]) == p, "Not-Halt: the head stays"
        assert flp_dir_of(21.0) == "Zelt" and flp_dir_of(50.0) == "vorne"
        assert _flp_fold("Brücke am Bach") == "bruecke am bach" and _flp_fold("Feuer|stelle") == "feuer stelle"
        assert _ra_639zzzzzzzzzzs_flipper("family", "/api/flipper", "POST", {}) is False
        assert _ra_639zzzzzzzzzzs_flipper("admin", "/api/flipper", "POST", {}) is ROLE_NEXT
        assert flp_api({"action": "pair", "addr": "nope"})[0] is False and flp_api({"action": "arm"})[0] is False
        assert DE.get("Use the Flipper Zero (remote control and alarm pager)", "").startswith("Flipper Zero benutzen")
        assert all(TRX[L_].get("Search") for L_ in ("fr", "it", "rm"))
        assert HELP_PAGE.count('id="flipper-help"') == 2
        assert "window.flipperPanel) flipperPanel(d)" in WEB_PAGE and FLP_SECTION in SECTIONS
        # Paket 2: Funk-Klingeln (nur Nummer, Name, Band, Protokoll, Auslöser in MoveEye; ab Werk nur «Mensch»)
        sent = []
        g_["flp_send"] = lambda data: (sent.append(data), True)[1]
        CFG.update(flipper_bells=[], flipper_on=True, flipper_bell_on=True, flipper_bell_gap_s=20.0)
        FLP.update(app="0.2.0", connected=True, hi=True, bell_t={}, rf_in=[])
        assert DEFAULTS["flipper_bells"] == [] and DEFAULTS["flipper_bells"] is not CFG["flipper_bells"], "defaults never shared"
        assert flp_api({"action": "bell_learn", "name": "Haustüre"}) == (True, "") and sent[-1] == b"RF|LEARN|Haust\xc3\xbcre\n"
        assert flp_handle_line("RF|LISTEN|433920000") == [] and FLP["learn"]["running"]
        flp_handle_line("RF|LEARNED|k1|Haustuere|433920000|Princeton")
        b = flp_bells()
        assert len(b) == 1 and b[0]["name"] == "Haustüre" and b[0]["ev"] == {"mensch": True, "tier": False, "bewegung": False, "geraeusch": False, "platz": False}, b
        assert FLP["learn"]["ok"] is True and FLP["learn"]["id"] == "k1"
        del sent[:]
        assert flp_bells_ring("person") == ["k1"] and sent == [b"RF|SEND|k1\n"], sent
        assert flp_bells_ring("person") == [], "gap: not again at once"
        FLP["bell_t"] = {}
        assert flp_bells_ring("animal", "tier") == [] and flp_bells_ring("noise") == [], "by default only «Mensch»"
        flp_api({"action": "bell_events", "id": "k1", "ev": {"tier": True}})
        assert flp_bells_ring("animal", "tier") == ["k1"] and flp_bells()[0]["ev"]["mensch"] is True
        CFG["flipper_bell_on"] = False; FLP["bell_t"] = {}
        assert flp_bells_ring("person") == [], "switched off"
        CFG["flipper_bell_on"] = True
        flp_api({"action": "bell_learn"}); flp_handle_line("RF|ERR|rolling|KeeLoq")
        lr = FLP["learn"]
        assert lr["ok"] is False and "rolling" in lr["msg"] and lr["detail"] == "KeeLoq" and len(flp_bells()) == 1, lr
        assert "Rolling-Code" in flp_state("de")["learn"]["msg"]
        flp_handle_line("GET")
        flp_handle_line("RF|KL|k1|Haustuere|433920000|Princeton"); flp_handle_line("RF|KL|k4|Klingel 2|868350000|Princeton")
        del sent[:]
        assert flp_handle_line("RF|END|2") == [] and [x["id"] for x in flp_bells()] == ["k1", "k4"] and flp_bells()[1]["ev"]["mensch"]
        flp_handle_line("RF|KL|k4|Klingel 2|868350000|Princeton")
        assert flp_handle_line("RF|END|1") == [] and flp_bells()[0]["missing"] is True, "k1 missing on the Flipper: kept, marked"
        assert flp_api({"action": "bell_ring", "id": "k9"})[0] is False and flp_api({"action": "bell_ring", "id": "../x"})[0] is False
        assert flp_api({"action": "bell_del", "id": "k1"}) == (False, "Delete this bell?"), "delete only with confirm"
        assert flp_api({"action": "bell_del", "id": "k1", "confirm": True}) == (True, "") and [x["id"] for x in flp_bells()] == ["k4"]
        flp_api({"action": "bell_name", "id": "k4", "name": "Garten|Tor"})
        assert flp_bells()[0]["name"] == "Garten Tor" and sent[-1] == b"RF|NAME|k4|Garten Tor\n", sent
        FLP["app"] = "0.1.1"
        assert flp_api({"action": "bell_ring", "id": "k4"})[1].startswith("Bells need the Flipper app 0.2.0"), "old app"
        assert b"RF|LIST\n" not in flp_handle_line("GET"), "an old app gets no RF|LIST"
        FLP.update(connected=False)
        assert flp_api({"action": "bell_learn"})[1].startswith("Flipper not connected")
        assert all(TRX[L_].get("Learn a bell") and TRX[L_].get(FLP_RF_ERR["rolling"]) for L_ in ("fr", "it", "rm"))
        assert HELP_PAGE.count('id="flipper-bell-help"') == 2
        return "ok"
    finally:
        CFG.update(keep); g_.update(keep_fn); WAYPOINTS[:] = keep_wp; FLP.update(keep_flp)


SELFTEST_EXTRA.append(("Flipper Zero: protocol, commands, never pairing without the administrator (639zzzzzzzzzzs)", flp_selftest))
'''
zd_exec(FLIPPER_PY, "639zzzzzzzzzzs_flipper.py")
