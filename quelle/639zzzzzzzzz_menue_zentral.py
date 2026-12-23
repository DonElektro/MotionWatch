#@ MoveEye – Teil 639zzzzzzzzz: Menü-Umbau Web (Besitzer 06.12.2026) – alle Einstellungen zentral unter «Einstellungen» (neue Gruppen «Fragen & Assistenten» und «Anzeigen & Tasten», Blinki / Claude / Führer / Cloud & Modell / Homepage / Morse & Funk / Fernzugriff / Simulator), klappbare Unterabschnitte «Name ▸» aus EINER Quelle (ui_gemeinsam.json «subs»), Kopf in drei Karten, «⚙ Einstellungen» an den alten Orten. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: _639zzzzzzzzz_routes() (ROUTE_HOOKS: /api/zentral (POST)), _pf_mz() (PAGE_FILTERS), mz_items_here(), mz_set();
#@   MZ_JS meldet ab 18.12.2026 MWBAU «mz» auf Einstellungen (die Karten von /api/zentral sind da, 639zzzzzzzzzzz)
#@ Überschreibt: web_schema (639c)
#@ Startet: –
#@ Tests: werkzeuge/videos_holen_test.py, mz_selftest, werkzeuge/seiten_tempo_test.py
#@ Entscheide: Alle Einstellungen zentral unter «Einstellungen», eine Stelle pro Einstellung (Besitzer 06.12.2026, Menü-Umbau Web);
#@    Karte «🌐 Homepage» in der Gruppe Entwickler, nicht mehr unter «Mehr» (Besitzer 19.12.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (06.12.2026, Aufträge menue-umbau-web-2, Einstellungen zentral, Menüs übersichtlicher):
#   * Die sichtbare Ordnung der Seite Einstellungen steht in 639zzzg (MS_PAGES «settings», Mehr-Stil) und gleich in
#     simulator3d/ui_gemeinsam.json Block «einstellungen» (Gruppen, Namen in 5 Sprachen, Karten) - Fenster und Simulator ziehen nach.
#   * Unterabschnitte («Farben ▸», «Signale ▸» …): Block «subs» in ui_gemeinsam.json (id -> Reihenfolge, Namen, Schlüssel mit *,
#     «x» = nur Experte). MENU_SUB {Schlüssel: id} wird daraus gebaut; /api/schema gibt «sub» mit, die Seite klappt sie (MZ_JS).
#   * Schema-Einstellungen (einfache Werte, /api/set): Tasten (btn_*) eigene Karte «Tasten», Führer (fuehrer_*) Karte «Führer»,
#     Morse & Funk (Dauer, Tempo, Empfang), Radio-Lautstärke im Lautsprecher, Funnel-Höchstdauer in «Fernzugriff»,
#     Nacht-Testlauf automatisch in «Simulator» (die Sektion Simulator steht zusätzlich unter Einstellungen › Zusatzgeräte).
#   * Karten mit eigenem Setzer (Blinki, Blinki steuern, Claude, Cloud & Modell inkl. Kosten, Homepage): /api/zentral (nur der
#     Administrator, kein App-Schlüssel, nicht im Bedienermodus) ruft die Setzer der Teile (blinki_set, bks_set_texts, ck_set,
#     hp_action …) - Prüfungen und Nebenwirkungen bleiben dort. Geheimnisse (Cloud-Schlüssel) gehen nur hinein, nie heraus
#     (nur «gesetzt»), nie ins Schema / in /api/state. Die Rechte-Tabelle von Blinki, die Sperrliste von Claude, der Upload-Schlüssel
#     der Homepage und Morse-Ausgänge / eigenes Protokoll bleiben auf ihren Seiten (Link in der Karte).
#   * Programmtext ohne Start / Schutz / Alarm: MZ_PY in der Zusatz-ZIP (zd_exec); ohne ZIP fehlen nur die neuen Karten.
# ----------------------------------------------------------------------------

# ---- schema moves and new schema entries (main file: the selftests of 639c look at SECTIONS / TK_GROUPS / WEB_PAGE) ----------------
_MZ_MOVES = {"Buttons": ("btn_on", "btn_allow_arm", "btn_allow_disarm", "btn_allow_siren", "btn_allow_ack", "btn_notify_off", "btn_long_s",
                         "btn_debounce_ms", "btn_gpio_protect", "btn_gpio_ack"),
             "Guide": ("fuehrer_on", "fuehrer_model")}
for _ms, _mk in _MZ_MOVES.items():
    for _lst in (TOGGLES, SLIDERS, TEXTS):
        for _i, _x in enumerate(_lst):
            if _x[1] in _mk:
                _lst[_i] = (_ms,) + tuple(_x[1:])
_MZ_NEW_T = [("Morse & radio", "morse_rx", "Morse: receive with the camera"), ("Morse & radio", "morse_rx_sound", "Morse: receive with the microphone"),
             ("Morse & radio", "morse_rx_live", "Morse: show what comes in live"), ("Morse & radio", "morse_rx_hist", "Morse: keep received messages with a picture"),
             ("Morse & radio", "morse_rx_push", "Morse: push for every received message"), ("Morse & radio", "morse_rx_say", "Morse: read received messages aloud"),
             ("Simulator", "nacht_auto_on", "Night test run by itself once a night")]
_MZ_NEW_S = [("Morse & radio", "morse_minutes", "Morse mode: duration (minutes)", 1, 30, 1), ("Morse & radio", "morse_wpm", "Morse speed (words per minute)", 3, 25, 1),
             ("Loudspeaker", "radio_volume", "Radio: volume (%)", 0, 100, 5), ("Remote access", "game_funnel_hours", "Public game link (Funnel): at most (hours)", 1, 24, 1),
             ("Simulator", "nacht_auto_hour", "Night test run: start hour", 0, 23, 1)]
for _x in _MZ_NEW_T:
    if _x[1] in CFG and not any(t_[1] == _x[1] for t_ in TOGGLES):
        TOGGLES.append(_x)
for _x in _MZ_NEW_S:
    if _x[1] in CFG and not any(t_[1] == _x[1] for t_ in SLIDERS):
        SLIDERS.append(_x)
_MZ_ADMIN = {"morse_rx", "morse_rx_sound", "morse_rx_live", "morse_rx_hist", "morse_rx_push", "morse_rx_say", "morse_minutes", "morse_wpm",
             "nacht_auto_on", "nacht_auto_hour", "game_funnel_hours"}
USER_SETTINGS_DENY.update(_MZ_ADMIN); APPKEY_DENY_KEYS.update(_MZ_ADMIN); LOCK_DENY_KEYS.update(_MZ_ADMIN)
TEXT_SPECS.update({k: (kind, extra) for s, k, l, kind, extra in TEXTS})
for _s in ("Buttons", "Guide", "Morse & radio", "Remote access"):
    if _s not in SECTIONS and any(x[0] == _s for lst in (TOGGLES, SLIDERS, TEXTS) for x in lst):
        SECTIONS.append(_s)
SIMPLE_SECTIONS.update({"Buttons"})
MENU_TITLES.update({"Buttons": "Buttons", "Guide": "Guide"})
SECTIONS_ON_SIM_PAGE = ("Simulator",)                      # 21.12.2026 (owner, Fragebogen Runde 6 «In den Reiter Sim»): only on the page Simulator
                                                           # (06.12. – 21.12.2026 it was also under Einstellungen › Zusatzgeräte)
TK_SUB_ICONS.update({"Buttons": "◉", "Guide": "?", "Morse & radio": "≋", "Remote access": "⇄"})
_MZ_TK = {"lightsound": (("Buttons", "Charge LED"), ("Morse & radio", None)), "sys": (("Guide", "Device & help"),), "net": (("Remote access", None),)}
for _g in TK_GROUPS:                                       # the window: the new sections in its groups (the window follows later, task «menue-fenster»)
    for _s, _after in _MZ_TK.get(_g[0], ()):
        if _s in SECTIONS and _s not in _g[2]:
            _g[2].insert(_g[2].index(_after) + 1 if _after in _g[2] else len(_g[2]), _s)

# ---- web GROUPS (530): «Kopf» in three cards, the new sections (other parts patch the same lines - only well-known anchors) ----------
_MZ_GRP = (
    ('{sec: "Camera / Servos", title: "Head (servos)", ic: "🕹️", also: ["Automatic head movement", "Servo motion & safety"]}',
     '{sec: "Camera / Servos", title: "Head", ic: "🕹️"}, {sec: "Automatic head movement", title: "Automation", ic: "🪄"}, '
     '{sec: "Servo motion & safety", title: "Safety", ic: "🛑"}'),
    ('{sec: "Status LED", title: "Status LED & buttons", ic: "🔴"}, ',
     '{sec: "Status LED", title: "Status LED & buttons", ic: "🔴"}, {sec: "Buttons", title: "Buttons", ic: "🔘"}, {sec: "Morse & radio", title: "Morse & radio", ic: "📡"}, '),
    ('{sec: "Device & help", title: "Device & help", ic: "🧭"}, ', '{sec: "Device & help", title: "Device & help", ic: "🧭"}, {sec: "Guide", title: "Guide", ic: "🧑‍🏫"}, '),
    ('{card: "wifi", sec: "Wi-Fi / hotspot", ic: "📶"}, ', '{card: "wifi", sec: "Wi-Fi / hotspot", ic: "📶"}, {sec: "Remote access", title: "Remote access", ic: "🌐"}, '),
)
for _a, _b in _MZ_GRP:
    if _a in WEB_PAGE and _b not in WEB_PAGE:
        WEB_PAGE = WEB_PAGE.replace(_a, _b, 1)
TK_MENU_MERGE.setdefault("Camera / Servos", [])            # 07.12.2026: the window has «Kopf» in three parts too (639c, 639zzzzzzzzzz) - nothing merged

# Programmtext in der ZIP (Hauptdatei kleiner; Muster 639zzzzk): die Karten von /api/zentral, die Unterabschnitte, die Texte.
MZ_PY = r'''
# ---- texts (English = key; German, French, Italian, Romansh) ------------------------------------------------------------------
_HX_MZ = {
    "Buttons": ("Tasten", "Touches", "Tasti", "Tastas"),
    "Guide": ("Führer", "Guide", "Guida", "Guid"),
    "Morse & radio": ("Morse & Funk", "Morse et radio", "Morse e radio", "Morse e radio"),
    "Remote access": ("Fernzugriff", "Accès à distance", "Accesso remoto", "Access a distanza"),
    "Head": ("Kopf", "Tête", "Testa", "Chau"),
    "Automation": ("Automatik", "Automatisme", "Automatismo", "Automatica"),
    "Safety": ("Sicherheit", "Sécurité", "Sicurezza", "Segirezza"),
    "Blinki": ("Blinki", "Blinki", "Blinki", "Blinki"),
    "Blinki: control": ("Blinki: Steuern", "Blinki : commander", "Blinki: comandare", "Blinki: cumandar"),
    "Claude": ("Claude", "Claude", "Claude", "Claude"),
    "Cloud & model": ("Cloud & Modell", "Cloud et modèle", "Cloud e modello", "Cloud e model"),
    "Homepage": ("Homepage", "Site web", "Sito web", "Pagina d’internet"),
    "Morse: receive with the camera": ("Morse: mit der Kamera empfangen", "Morse : recevoir avec la caméra", "Morse: ricevere con la telecamera",
                                       "Morse: retschaiver cun la camera"),
    "Morse: receive with the microphone": ("Morse: mit dem Mikrofon empfangen", "Morse : recevoir avec le micro", "Morse: ricevere con il microfono",
                                           "Morse: retschaiver cun il microfon"),
    "Morse: show what comes in live": ("Morse: Empfang live anzeigen", "Morse : afficher la réception en direct", "Morse: mostrare la ricezione dal vivo",
                                       "Morse: mussar la retschavida live"),
    "Morse: keep received messages with a picture": ("Morse: empfangene Meldungen mit Bild aufbewahren", "Morse : garder les messages reçus avec une image",
                                                     "Morse: conservare i messaggi ricevuti con immagine", "Morse: tegnair messadis retschavids cun maletg"),
    "Morse: push for every received message": ("Morse: Push für jede empfangene Meldung", "Morse : push pour chaque message reçu",
                                               "Morse: push per ogni messaggio ricevuto", "Morse: push per mintga messadi retschavì"),
    "Morse: read received messages aloud": ("Morse: empfangene Meldungen vorlesen", "Morse : lire à voix haute les messages reçus",
                                            "Morse: leggere ad alta voce i messaggi ricevuti", "Morse: leger ad aut ils messadis retschavids"),
    "Morse mode: duration (minutes)": ("Morse-Modus: Dauer (Minuten)", "Mode Morse : durée (minutes)", "Modalità Morse: durata (minuti)",
                                       "Modus Morse: durada (minutas)"),
    "Morse speed (words per minute)": ("Morse-Tempo (Wörter pro Minute)", "Vitesse Morse (mots par minute)", "Velocità Morse (parole al minuto)",
                                       "Sveltezza Morse (pleds per minuta)"),
    "Radio: volume (%)": ("Radio: Lautstärke (%)", "Radio : volume (%)", "Radio: volume (%)", "Radio: volumen (%)"),
    "Public game link (Funnel): at most (hours)": ("Öffentlicher Spiel-Link (Funnel): höchstens (Stunden)",
                                                  "Lien de jeu public (Funnel) : au plus (heures)", "Link di gioco pubblico (Funnel): al massimo (ore)",
                                                  "Link da gieu public (Funnel): maximalmain (uras)"),
    "Night test run by itself once a night": ("Nacht-Testlauf einmal pro Nacht von selbst", "Test de nuit automatique une fois par nuit",
                                              "Test notturno automatico una volta per notte", "Test da notg automatic ina giada per notg"),
    "Night test run: start hour": ("Nacht-Testlauf: Startstunde", "Test de nuit : heure de début", "Test notturno: ora d’inizio",
                                   "Test da notg: ura da partenza"),
    # the cards of /api/zentral
    "Read the answers aloud in this browser": ("Antworten in diesem Browser vorlesen", "Lire les réponses à voix haute dans ce navigateur",
                                               "Leggere le risposte ad alta voce in questo browser", "Leger ad aut las respostas en quest navigatur"),
    "At the device Blinki answers as": ("Am Gerät antwortet Blinki als", "Sur l’appareil, Blinki répond en mode", "Sul dispositivo Blinki risponde come",
                                        "Sin l’apparat respunda Blinki sco"),
    "Ask MoveEye": ("Frag MoveEye", "Demande à MoveEye", "Chiedi a MoveEye", "Dumonda MoveEye"),
    "Chat freely": ("Frei plaudern", "Discuter librement", "Chiacchierare liberamente", "Discurrer liberamain"),
    "Clapping 2× starts Blinki": ("2× Klatschen startet Blinki", "Applaudir 2× lance Blinki", "Battere le mani 2× avvia Blinki",
                                  "Batter 2× ils mauns avia Blinki"),
    "Long press on «Acknowledge» starts Blinki": ("Lang auf «Quittieren» drücken startet Blinki", "Appui long sur « Acquitter » lance Blinki",
                                                  "Pressione lunga su «Conferma» avvia Blinki", "Smatgar ditg sin «Quittar» avia Blinki"),
    "Cores for Blinki": ("Kerne für Blinki", "Cœurs pour Blinki", "Core per Blinki", "Cores per Blinki"),
    "Confirmation phrase": ("Bestätigungssatz", "Phrase de confirmation", "Frase di conferma", "Frasa da confermaziun"),
    "Conversation ends after (s) of silence": ("Gespräch endet nach (s) Stille", "La conversation se termine après (s) de silence",
                                               "La conversazione termina dopo (s) di silenzio", "Il discurs finescha suenter (s) silenzi"),
    "Rights per action": ("Rechte pro Aktion", "Droits par action", "Diritti per azione", "Dretgs per acziun"),
    "Speaking: pause before the conversation ends (s)": ("Sprechen: Pause, bis das Gespräch endet (s)", "Parler : pause avant la fin de la conversation (s)",
                                                         "Parlare: pausa prima che la conversazione termini (s)", "Discurrer: pausa avant che il discurs finescha (s)"),
    "Files in the digital backpack": ("Dateien im Digitalen Rucksack", "Fichiers dans le sac à dos numérique", "File nello zaino digitale",
                                      "Datotecas en il satgados digital"),
    "Space for the files of Claude (MB)": ("Platz für die Dateien von Claude (MB)", "Espace pour les fichiers de Claude (Mo)",
                                           "Spazio per i file di Claude (MB)", "Plaz per las datotecas da Claude (MB)"),
    "Largest file (MB)": ("Grösste Datei (MB)", "Plus grand fichier (Mo)", "File più grande (MB)", "Datoteca la pli gronda (MB)"),
    "Run code (sandbox)": ("Code ausführen (Sandkasten)", "Exécuter du code (bac à sable)", "Eseguire codice (sandbox)", "Exequir code (sandbox)"),
    "Search the internet": ("Im Internet suchen", "Chercher sur internet", "Cercare in internet", "Tschertgar en l’internet"),
    "Internet: pages per question": ("Internet: Seiten pro Frage", "Internet : pages par question", "Internet: pagine per domanda",
                                     "Internet: paginas per dumonda"),
    "Memory": ("Gedächtnis", "Mémoire", "Memoria", "Memoria"),
    "Information about the device": ("Infos über das Gerät", "Informations sur l’appareil", "Informazioni sul dispositivo", "Infurmaziuns davart l’apparat"),
    "Camera pictures": ("Kamerabilder", "Images de la caméra", "Immagini della telecamera", "Maletgs da la camera"),
    "Recordings": ("Aufnahmen", "Enregistrements", "Registrazioni", "Registraziuns"),
    "Pictures of recordings": ("Bilder von Aufnahmen", "Images des enregistrements", "Immagini delle registrazioni", "Maletgs da registraziuns"),
    "Reminders": ("Erinnerungen", "Rappels", "Promemoria", "Regurdientschas"),
    "Radio": ("Radio", "Radio", "Radio", "Radio"),
    "Control MoveEye": ("MoveEye steuern", "Commander MoveEye", "Comandare MoveEye", "Cumandar MoveEye"),
    "Use the cloud": ("Cloud benutzen", "Utiliser le cloud", "Usare il cloud", "Utilisar il cloud"),
    "Format": ("Format", "Format", "Formato", "Format"),
    "OpenAI-compatible": ("OpenAI-kompatibel", "Compatible OpenAI", "Compatibile OpenAI", "Cumpatibel cun OpenAI"),
    "Anthropic Messages": ("Anthropic Messages", "Anthropic Messages", "Anthropic Messages", "Anthropic Messages"),
    "Address of the service (https://…)": ("Adresse des Dienstes (https://…)", "Adresse du service (https://…)", "Indirizzo del servizio (https://…)",
                                           "Adressa dal servetsch (https://…)"),
    "Model name (as the service names it)": ("Modellname (wie ihn der Dienst nennt)", "Nom du modèle (tel que le service le nomme)",
                                             "Nome del modello (come lo chiama il servizio)", "Num dal model (sco ch’il servetsch al numna)"),
    "Key (API key) - only the administrator, never shown again": ("Schlüssel (API-Key) – nur der Administrator, wird nie mehr angezeigt",
                                                                  "Clé (clé API) – seulement l’administrateur, jamais réaffichée",
                                                                  "Chiave (chiave API) – solo l’amministratore, mai più mostrata",
                                                                  "Clav (clav API) – mo l’administratur, na vegn mai pli mussada"),
    "Cloud speech recognition: model name (empty = only offline)": ("Cloud-Spracherkennung: Modellname (leer = nur offline)",
                                                                    "Reconnaissance vocale cloud : nom du modèle (vide = hors ligne seulement)",
                                                                    "Riconoscimento vocale cloud: nome del modello (vuoto = solo offline)",
                                                                    "Renconuschientscha vocala cloud: num dal model (vid = mo offline)"),
    "Monthly budget (USD, 0 = none)": ("Monatsbudget (USD, 0 = keines)", "Budget mensuel (USD, 0 = aucun)", "Budget mensile (USD, 0 = nessuno)",
                                       "Budget mensil (USD, 0 = nagin)"),
    "Budget month starts on day": ("Budget-Monat beginnt am Tag", "Le mois du budget commence le jour", "Il mese del budget inizia il giorno",
                                   "Il mais dal budget cumenza il di"),
    "Exchange rate: CHF per USD": ("Kurs: CHF pro USD", "Taux : CHF par USD", "Cambio: CHF per USD", "Curs: CHF per USD"),
    "Web search: USD per search": ("Websuche: USD pro Suche", "Recherche web : USD par recherche", "Ricerca web: USD per ricerca",
                                   "Tschertga web: USD per tschertga"),
    "Code execution: USD per run": ("Code ausführen: USD pro Lauf", "Exécution de code : USD par exécution", "Esecuzione codice: USD per esecuzione",
                                    "Exequir code: USD per exequziun"),
    "Price list (model input output cache-write cache-read)": ("Preisliste (Modell Eingabe Ausgabe Cache-Schreiben Cache-Lesen)",
                                                               "Liste de prix (modèle entrée sortie écriture-cache lecture-cache)",
                                                               "Listino (modello input output scrittura-cache lettura-cache)",
                                                               "Glista da pretschs (model input output scriver-cache leger-cache)"),
    "Address of the web space (https://…)": ("Adresse des Webspace (https://…)", "Adresse de l’hébergement (https://…)",
                                             "Indirizzo dello spazio web (https://…)", "Adressa dal spazi web (https://…)"),
    "Public address (optional)": ("Öffentliche Adresse (freiwillig)", "Adresse publique (facultatif)", "Indirizzo pubblico (facoltativo)",
                                  "Adressa publica (facultativ)"),
    "Upload by itself after an update": ("Nach einem Update von selbst hochladen", "Envoyer automatiquement après une mise à jour",
                                         "Caricare da solo dopo un aggiornamento", "Chargiar si sez suenter in’actualisaziun"),
    "Start page": ("Startseite", "Page d’accueil", "Pagina iniziale", "Pagina da partenza"),
    "Phone radio": ("Handy-Funk", "Radio du téléphone", "Radio del telefono", "Radio dal telefonin"),
    "Simulator in the browser": ("Simulator im Browser", "Simulateur dans le navigateur", "Simulatore nel browser", "Simulatur en il navigatur"),
    "Visitor page": ("Besucherseite", "Page visiteurs", "Pagina visitatori", "Pagina da visitaders"),
    "Games on the homepage": ("Spiele auf der Homepage", "Jeux sur la page d’accueil", "Giochi sulla homepage", "Gieus sin la pagina d’entrada"),
    "Own pictures on the web space": ("Eigene Bilder auf dem Webspace", "Propres images sur l’hébergement", "Proprie immagini nello spazio web",
                                      "Agens maletgs sin il spazi web"),
    "Host: delete own older MoveEye files": ("Host: eigene ältere MoveEye-Dateien löschen", "Hôte : supprimer ses anciens fichiers MoveEye",
                                             "Host: eliminare i propri file MoveEye più vecchi", "Host: stizzar las atgnas datotecas MoveEye pli veglias"),
    "Upload key, publish": ("Upload-Schlüssel, veröffentlichen", "Clé d’envoi, publier", "Chiave di caricamento, pubblicare", "Clav da chargiar, publitgar"),
    "Blocked internet addresses": ("Gesperrte Internet-Adressen", "Adresses internet bloquées", "Indirizzi internet bloccati", "Adressas d’internet bloccadas"),
    "Outputs, own protocol, key": ("Ausgänge, eigenes Protokoll, Schlüssel", "Sorties, protocole propre, clé", "Uscite, protocollo proprio, chiave",
                                   "Sortidas, agen protocol, clav"),
    "Ask Blinki": ("Blinki fragen", "Demander à Blinki", "Chiedi a Blinki", "Dumandar Blinki"),
    "Chat with Claude": ("Chatten mit Claude", "Discuter avec Claude", "Chattare con Claude", "Chattar cun Claude"),
    "Cloud costs": ("Cloud-Kosten", "Coûts du cloud", "Costi del cloud", "Custs dal cloud"),
    "Homepage (host)": ("Homepage (Host)", "Site web (hôte)", "Sito web (host)", "Pagina d’internet (host)"),
    "only the administrator": ("nur der Administrator", "seulement l’administrateur", "solo l’amministratore", "mo l’administratur"),
    # 06.12.2026 (owner): one place per setting - the second place shows «→ …» (460 reference scan, 639zzp / 639zzzzm card workshop,
    # 639zzzz window to the past on Live, 531a the bell)
    "→ Settings": ("→ Einstellungen", "→ Réglages", "→ Impostazioni", "→ Parameters"),
}
hx_register(_HX_MZ)

# ---- sub-sections: one source (simulator3d/ui_gemeinsam.json «subs»): id -> order, names, keys (with *), x = only «Expert» ------------
def mz_subs():
    return (globals().get("UI_GEMEINSAM") or {}).get("subs") or {}


def mz_sub_of(key):
    """the sub-section id of a setting ('' = none) - the first matching pattern in the order of the file"""
    for sid, s in sorted(mz_subs().items(), key=lambda kv: kv[1].get("order", 99)):
        for p in s.get("keys") or ():
            if p == key or (p.endswith("*") and key.startswith(p[:-1])):
                return sid
    return ""


MENU_SUB = {}                                              # key -> sub id (filled for every setting of the schema and of /api/zentral)


def mz_fill_sub():
    MENU_SUB.clear()
    for lst in (TOGGLES, SLIDERS, TEXTS):
        for x in lst:
            s = mz_sub_of(x[1])
            if s:
                MENU_SUB[x[1]] = s
    for it in MZ_ITEMS:
        s = it.get("sub") or mz_sub_of(it["key"])
        if s:
            MENU_SUB[it["key"]] = s


_web_schema_mz = web_schema


# wraps: web_schema
def web_schema(lang=None, only=None):                      # + 639zzzzzzzzz: «sub» = the sub-section of a setting; «Simple» drops the expert-only ones
    out = _web_schema_mz(lang, only)
    if only is not None:
        return out
    simple = ui_simple_now()
    S = mz_subs()
    for s in out:
        for k_ in ("toggles", "sliders", "texts"):
            keep = []
            for x in s.get(k_) or []:
                sid = MENU_SUB.get(x["key"]) or ""
                if sid:
                    if simple and (S.get(sid) or {}).get("x"):
                        continue
                    x["sub"] = sid
                keep.append(x)
            s[k_] = keep
    return out


# ---- the cards with their own setter ---------------------------------------------------------------------------------------------
# card id -> (group of the settings page, English title, symbol, shown in «Simple», link [(English text, address)])
MZ_CARDS = {
    "blinki": ("assist", "Blinki", "💬", True, [("Ask Blinki", "/blinki")]),
    "bsteuern": ("assist", "Blinki: control", "🎛", False, [("Rights per action", "/blinki/steuern")]),
    "claude": ("assist", "Claude", "🤖", False, [("Chat with Claude", "/claude"), ("Blocked internet addresses", "/claude")]),
    "cloud": ("assist", "Cloud & model", "☁️", False, [("Cloud costs", "/claude/kosten")]),
    # 19.12.2026 (owner): «🌐 Homepage» in the group Entwickler (grp:dev: only with the developer area, only the administrator) -
    # the web page puts the card into [data-view="grp:dev"] (MZ_JS), the window shows it with the developer rows (639zzzzzzzzzz)
    "homepage": ("dev", "Homepage", "🌐", False, [("Upload key, publish", "/homepage"), ("Homepage (host)", "/hp-selbst")]),
}


def _mz_bool(v):
    return v is True or str(v).lower() in ("1", "true", "on")


def _mz_blinki(k):
    return lambda v: blinki_set(k, v) if "blinki_set" in globals() else (False, "not available")


def _mz_bks(field, k):
    return lambda v: bks_set_texts({field: v}, "admin") if "bks_set_texts" in globals() else (False, "not available")


def _mz_ccf(k):
    def f(v):
        sp = (globals().get("CCF_SET") or {}).get(k)
        if not sp:
            return False, "not available"
        if sp[0] == "bool":
            CFG[k] = _mz_bool(v)
        else:
            try:
                n = int(float(v))
            except (TypeError, ValueError):
                return False, "invalid value"
            if not sp[1] <= n <= sp[2]:
                return False, "invalid value"
            CFG[k] = n
        save_settings()
        log_event("sys", "Chat with Claude: setting %s = %s" % (k, CFG[k]))
        return True, ""
    return f


def _mz_voice(v):
    lo, hi = globals().get("CCV_IDLE_MIN", 20), globals().get("CCV_IDLE_MAX", 600)
    try:
        n = int(float(v))
    except (TypeError, ValueError):
        return False, "invalid value"
    if not lo <= n <= hi:
        return False, "invalid value"
    CFG["claude_voice_idle"] = n
    save_settings()
    return True, ""


def _mz_ck(field):
    return lambda v: ck_set({field: v}, "admin") if "ck_set" in globals() else (False, "not available")


def _mz_hp(action, field="on"):
    return lambda v: hp_action({"action": action, field: _mz_bool(v) if field == "on" else v}) if "hp_action" in globals() else (False, "not available")


def _mz_info_v1(v):                                        # 19.12.2026 (owner): version 1 of the guest page only with this switch
    return info_v1_set(_mz_bool(v)) if "info_v1_set" in globals() else (False, "not available")


# what a card shows for a setting whose stored value is not the shown one (key -> fn() -> value); else CFG[key]
MZ_VALUE = {"info_standard": lambda: str(CFG.get("info_standard") or 2) == "1",
            "hp_spiele_on": lambda: hp_part_on("spiele") if "hp_part_on" in globals() else False}   # 1 = switch on, 2 = off (639zzzzea)


def mz_value(key):
    f = MZ_VALUE.get(key)
    return f() if f else CFG.get(key)


def _mz_hs(v):
    CFG["hs_old_del"] = _mz_bool(v)
    save_settings()
    log_event("sys", "Homepage (host): delete own older MoveEye files " + ("on" if CFG["hs_old_del"] else "off"))
    return True, ""


# key, card, kind (bool / num / int / enum / text / secret / area / local), English label, extra, «Simple», setter, sub
MZ_ITEMS = [dict(zip(("key", "card", "kind", "label", "extra", "simple", "set", "sub"), x)) for x in (
    ("mw-bk-read", "blinki", "local", "Read the answers aloud in this browser", None, True, None, ""),
    ("blinki_listen_mode", "blinki", "enum", "At the device Blinki answers as", [("frag", "Ask MoveEye"), ("plaudern", "Chat freely")], True,
     _mz_blinki("blinki_listen_mode"), ""),
    ("blinki_clap", "blinki", "bool", "Clapping 2× starts Blinki", None, True, _mz_blinki("blinki_clap"), ""),
    ("blinki_btn", "blinki", "bool", "Long press on «Acknowledge» starts Blinki", None, True, _mz_blinki("blinki_btn"), ""),
    ("blinki_threads", "blinki", "num", "Cores for Blinki", (1, 4, 1), False, _mz_blinki("blinki_threads"), ""),
    ("blinki_confirm", "bsteuern", "text", "Confirmation phrase", None, False, _mz_bks("confirm", "blinki_confirm"), ""),
    ("blinki_ses_idle", "bsteuern", "num", "Conversation ends after (s) of silence", (20, 600, 10), False, _mz_bks("idle", "blinki_ses_idle"), ""),
    ("claude_voice_idle", "claude", "num", "Speaking: pause before the conversation ends (s)", (20, 600, 10), False, _mz_voice, ""),
    ("claude_files_on", "claude", "bool", "Files in the digital backpack", None, False, _mz_ccf("claude_files_on"), "files"),
    ("claude_files_mb", "claude", "int", "Space for the files of Claude (MB)", (10, 20000, 10), False, _mz_ccf("claude_files_mb"), "files"),
    ("claude_file_mb", "claude", "int", "Largest file (MB)", (1, 200, 1), False, _mz_ccf("claude_file_mb"), "files"),
    ("claude_code_on", "claude", "bool", "Run code (sandbox)", None, False, _mz_ccf("claude_code_on"), "files"),
    ("claude_web_on", "claude", "bool", "Search the internet", None, False, _mz_ccf("claude_web_on"), "files"),
    ("claude_web_max", "claude", "num", "Internet: pages per question", (1, 20, 1), False, _mz_ccf("claude_web_max"), "files"),
    ("claude_mem_on", "claude", "bool", "Memory", None, False, _mz_ccf("claude_mem_on"), "tools"),
    ("claude_info_on", "claude", "bool", "Look up knowledge", None, False, _mz_ccf("claude_info_on"), "tools"),
    ("claude_cam_on", "claude", "bool", "Camera pictures", None, False, _mz_ccf("claude_cam_on"), "tools"),
    ("claude_rec_on", "claude", "bool", "Recordings", None, False, _mz_ccf("claude_rec_on"), "tools"),
    ("claude_rec_pics", "claude", "bool", "Pictures of recordings", None, False, _mz_ccf("claude_rec_pics"), "tools"),
    ("claude_remind_on", "claude", "bool", "Reminders", None, False, _mz_ccf("claude_remind_on"), "tools"),
    ("claude_radio_on", "claude", "bool", "Radio", None, False, _mz_ccf("claude_radio_on"), "tools"),
    ("claude_ctl_on", "claude", "bool", "Control MoveEye", None, False, _mz_ccf("claude_ctl_on"), "tools"),
    ("claude_video_on", "claude", "bool", "Start videos (Gus / Robi)", None, False, _mz_ccf("claude_video_on"), "tools"),   # 639zzzzk_claude_zzzz_video
    ("claude_pack_all", "claude", "bool", "Access to the whole backpack", None, False, _mz_ccf("claude_pack_all"), "tools"),   # 639zzzzk_claude_zzzzzzz_rucksack
    ("blinki_cloud_on", "cloud", "bool", "Use the cloud", None, False, _mz_blinki("blinki_cloud_on"), ""),
    ("blinki_cloud_fmt", "cloud", "enum", "Format", [("openai", "OpenAI-compatible"), ("anthropic", "Anthropic Messages")], False,
     _mz_blinki("blinki_cloud_fmt"), ""),
    ("blinki_cloud_url", "cloud", "text", "Address of the service (https://…)", None, False, _mz_blinki("blinki_cloud_url"), ""),
    ("blinki_cloud_model", "cloud", "text", "Model name (as the service names it)", None, False, _mz_blinki("blinki_cloud_model"), ""),
    ("blinki_cloud_key", "cloud", "secret", "Key (API key) - only the administrator, never shown again", None, False, _mz_blinki("blinki_cloud_key"), ""),
    ("blinki_cloud_stt", "cloud", "text", "Cloud speech recognition: model name (empty = only offline)", None, False, _mz_blinki("blinki_cloud_stt"), ""),
    ("cloud_budget_usd", "cloud", "int", "Monthly budget (USD, 0 = none)", (0, 100000, 1), False, _mz_ck("budget"), "costs"),
    ("cloud_budget_day", "cloud", "int", "Budget month starts on day", (1, 28, 1), False, _mz_ck("day"), "costs"),
    ("cloud_chf_rate", "cloud", "int", "Exchange rate: CHF per USD", (0.01, 100, 0.01), False, _mz_ck("rate"), "costs"),
    ("cloud_ws_usd", "cloud", "int", "Web search: USD per search", (0, 10, 0.0001), False, _mz_ck("ws"), "costs"),
    ("cloud_cx_usd", "cloud", "int", "Code execution: USD per run", (0, 10, 0.0001), False, _mz_ck("cx"), "costs"),
    ("cloud_prices", "cloud", "area", "Price list (model input output cache-write cache-read)", None, False, _mz_ck("prices"), "costs"),
    ("hp_base", "homepage", "text", "Address of the web space (https://…)", None, False, _mz_hp("base", "base"), ""),
    ("hp_public", "homepage", "text", "Public address (optional)", None, False, _mz_hp("public", "public"), ""),
    ("hp_auto", "homepage", "bool", "Upload by itself after an update", None, False, _mz_hp("auto"), ""),
    ("hp_start_on", "homepage", "bool", "Start page", None, False, _mz_hp("start_on"), ""),
    ("hp_funk_on", "homepage", "bool", "Phone radio", None, False, _mz_hp("funk_on"), ""),
    ("hp_sim_on", "homepage", "bool", "Simulator in the browser", None, False, _mz_hp("sim_on"), ""),
    ("hp_info_on", "homepage", "bool", "Visitor page", None, False, _mz_hp("info_on"), ""),
    ("hp_spiele_on", "homepage", "bool", "Games on the homepage", None, False, _mz_hp("spiele_on"), ""),   # 22.12.2026: Spiele/ (by default with the start page)
    ("hp_info_own", "homepage", "bool", "Own pictures on the web space", None, False, _mz_hp("info_own"), ""),
    ("info_standard", "homepage", "bool", "Visitor page: use version 1", None, False, _mz_info_v1, ""),   # 19.12.2026: /info/ and homepage
    ("hs_old_del", "homepage", "bool", "Host: delete own older MoveEye files", None, False, _mz_hs, ""),
)]
MZ_SECRET = {"blinki_cloud_key"}
USER_SETTINGS_DENY.update(x["key"] for x in MZ_ITEMS if x["kind"] != "local")
APPKEY_DENY_PATHS.add("/api/zentral"); LOCK_DENY_PATHS.add("/api/zentral")
mz_fill_sub()


def mz_items_here():
    """the items whose setting exists in this MoveEye (a part may be missing without the zip)"""
    return [x for x in MZ_ITEMS if x["kind"] == "local" or (x["key"] in CFG and x["set"] is not None)]


def mz_view(lang=None):
    """GET /api/zentral: the cards with the current values (secrets only as «set»)"""
    L = norm_lang(lang or CFG.get("lang"))
    cards = {}
    for x in mz_items_here():
        c = cards.setdefault(x["card"], [])
        v = mz_value(x["key"])
        it = {"key": x["key"], "kind": x["kind"], "label": tr(x["label"], L), "simple": x["simple"], "sub": MENU_SUB.get(x["key"]) or ""}
        if x["kind"] == "secret":
            it["set"] = bool(v)
        elif x["kind"] != "local":
            it["value"] = v
        if x["kind"] == "enum":
            it["choices"] = [[a, tr(b, L)] for a, b in x["extra"]]
        elif x["kind"] in ("num", "int"):
            it["min"], it["max"], it["step"] = x["extra"]
        c.append(it)
    out = []
    for cid, (grp, title, ic, simple, links) in MZ_CARDS.items():
        if cid in cards:
            out.append({"id": cid, "group": grp, "title": tr(title, L), "ic": ic, "simple": simple, "items": cards[cid],
                        "links": [[tr(a, L), b] for a, b in links]})
    return {"ok": True, "cards": out}


def mz_set(key, value):
    """POST /api/zentral -> (ok, English reason): the setter of the part (its checks and side effects stay there)"""
    x = next((x for x in mz_items_here() if x["key"] == key and x["kind"] != "local"), None)
    if x is None:
        return False, "unknown setting"
    if x["kind"] == "bool":
        value = _mz_bool(value)
    try:
        return x["set"](value)
    except Exception as e:                                 # a part changed its setter: no 500, the reason in the log
        log_event("error", "Settings: %s could not be set (%s)" % (key, e))
        return False, "not possible"


def mz_admin(g_):
    return getattr(g_, "role", "admin") == "admin" and not getattr(g_, "appkey", None) and not CFG.get("lock_on")


def _639zzzzzzzzz_routes(app, reply, body):                # + 639zzzzzzzzz: /api/zentral (only the administrator)
    from flask import request, g

    @app.route("/api/zentral", methods=["GET", "POST"])
    def mz_api():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if not mz_admin(g):
            return reply({"ok": False, "error": tr("only the administrator", L)}, 403)
        if request.method == "POST":
            k = str(d.get("key") or "")
            if k in MZ_SECRET and "seclogin_plain" in globals() and seclogin_plain(request) and str(d.get("value") or "").strip():
                return reply({"ok": False, "error": tr("For your safety a password can only be set over the secure page", L)}, 403)
            ok_, err = mz_set(k, d.get("value"))
            v = mz_view(L)
            if not ok_:
                v.update(ok=False, error=tr_err(err, L) if "tr_err" in globals() else tr(err, L))
            return reply(v, 200 if ok_ else 400)
        return reply(mz_view(L))


ROUTE_HOOKS.append(_639zzzzzzzzz_routes)                  # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the settings page: the sub-sections, the cards; the «⚙ Einstellungen» link on the old pages -------------------------------------
MZ_OLD_PAGES = {"/blinki": "#s=z%3Ablinki", "/blinki/steuern": "#s=z%3Absteuern", "/claude": "#s=z%3Aclaude", "/claude/kosten": "#s=z%3Acloud",
                "/homepage": "#s=z%3Ahomepage", "/hp-selbst": "#s=z%3Ahomepage", "/morse": "#s=sec%3AMorse%20%26%20radio", "/radio": "?setting=radio_volume"}
# 21.12.2026 (owner, Runde 6): the settings «Simulator» are on the page Simulator only again - «/nacht» and «/sim» no longer link to Einstellungen


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_mz(out, active, page):                             # + 639zzzzzzzzz: the settings page gets the sub-sections and the cards
    if "</body>" not in out:
        return out
    if active in ("settings", "protect") and 'id="settings"' in out and "mz-js" not in out:
        subs = {k: {"o": v.get("order", 99), "n": v.get("names") or {}, "x": bool(v.get("x"))} for k, v in mz_subs().items()}
        i = out.rfind("</body>")
        out = out[:i] + MZ_JS.replace("/*MZSUBS*/{}", json.dumps(subs, ensure_ascii=False).replace("</", "<\\/"), 1) + out[i:]
    else:
        try:
            from flask import has_request_context, request
            p = request.path if has_request_context() else ""
        except Exception:
            p = ""
        if p in MZ_OLD_PAGES and "mz-link" not in out:
            i = out.rfind("</body>")
            out = out[:i] + MZ_LINK_JS.replace("/*MZTO*/", MZ_OLD_PAGES[p], 1) + out[i:]
    return out


PAGE_FILTERS.append(_pf_mz)


# ---- the manual: one chapter «Einstellungen: alles an einem Ort» (de / en in HELP_PAGE, fr / it / rm in HELP_X) ----------------------
_HELP_MZ = {
    "de": ('<section id="einstellungen-ort" data-icon="⚙"><h2>Einstellungen: alles an einem Ort</h2><ul>'
           '<li><b>Gruppen:</b> Kamera &amp; Kopf · ⏺ Aufnahme (Aufnahme, Zeitraffer, Zeitfenster) · Erkennung · Licht &amp; Ton · Bedienung &amp; Anzeigen (Status-LED, Lade-LED, Zusatz-Bildschirm, Tasten, Game-Controller, Morse &amp; Funk, QR-Befehls-Karten, Markier-Karten) · '
           'Zusatzgeräte (mit «Mover» und «Simulator») · Akku &amp; Strom · Netz &amp; Zugang (mit «Fernzugriff» und «Passwort &amp; Benutzer») · Fragen &amp; Assistenten (Blinki, Claude, Führer, '
           'Cloud &amp; Modell) · Darstellung · System &amp; Updates (Gerät &amp; Hilfe, Pi-System, Warnungen, Ort &amp; Uhr, Updates, Digitaler Rucksack, Protokoll, Entwickler mit Homepage). Der Reiter «Schutz» bleibt, wie er ist.</li>'
           '<li><b>Unterabschnitte «Name ▸»:</b> lange Karten sind geteilt, z. B. Status-LED «Farben ▸», «Signale ▸», «Kanäle &amp; Anschluss ▸» (nur Experte), Akku «Laden &amp; Kälte ▸», '
           '«USV ▸», KI «KI-Modell ▸», «Tierart ▸», Wärmebild «Ausrichtung ▸», «Schwellen ▸», Kopf «Nachführen ▸», «Grenzen &amp; Richtung ▸». Antippen klappt auf. '
           'Die Suche 🔍 und Links mit einer Einstellung öffnen den passenden Unterabschnitt.</li>'
           '<li><b>Push-Nachrichten:</b> jeder Dienst (ntfy, Telegram, Pushover, E-Mail, Web-Push …) ist ein eigener Unterabschnitt; beim Öffnen sind nur die eingeschalteten Dienste offen.</li>'
           '<li><b>Ein Ort pro Einstellung:</b> steht eine Einstellung noch an einem zweiten Ort (Werkzeug Referenz-Scan, Karten-Werkstatt, Zeitfenster auf Live, Glocke 🔔), steht dort '
           '«→ Einstellungen …» – antippen springt zur Einstellung. Seiten wie Blinki, Claude, Homepage oder Morse haben oben «⚙ Einstellungen ›».</li></ul></section>\n'),
    "en": ('<section id="einstellungen-ort" data-icon="⚙"><h2>Settings: everything in one place</h2><ul>'
           '<li><b>Groups:</b> Camera &amp; head · ⏺ Recording (recording, timelapse, window to the past) · Detection · Light &amp; sound · Controls &amp; displays (status LED, charge LED, extra display, buttons, game controller, Morse &amp; radio, QR command cards, marker cards) · '
           'Extra devices (with «Mover» and «Simulator») · Battery &amp; power · Network &amp; access (with «Remote access» and «Password &amp; users») · Questions &amp; assistants (Blinki, Claude, guide, '
           'cloud &amp; model) · Display · System &amp; updates (device &amp; help, Pi system, warnings, place &amp; clock, updates, digital backpack, log, developer with homepage). The tab «Protection» stays as it is.</li>'
           '<li><b>Sub-sections «Name ▸»:</b> long cards are split, e.g. status LED «Colours ▸», «Signals ▸», «Channels &amp; connection ▸» (Expert only), battery «Charging &amp; cold ▸», '
           '«UPS ▸», AI «AI model ▸», «Species ▸», thermal camera «Alignment ▸», «Thresholds ▸», head «Following ▸», «Limits &amp; direction ▸». Tap to open. '
           'The search 🔍 and links to a setting open the right sub-section.</li>'
           '<li><b>Push messages:</b> every service (ntfy, Telegram, Pushover, e-mail, web push …) is a sub-section of its own; at the start only the services that are on are open.</li>'
           '<li><b>One place per setting:</b> where a setting still shows up a second time (tool reference scan, card workshop, window to the past on Live, the bell 🔔), it says '
           '«→ Settings …» – tap it to jump to the setting. Pages like Blinki, Claude, homepage or Morse have «⚙ Settings ›» at the top.</li></ul></section>\n'),
    "fr": ('<section id="einstellungen-ort" data-icon="⚙"><h2>Réglages : tout au même endroit</h2><ul>'
           '<li><b>Groupes :</b> Caméra et tête · ⏺ Enregistrement (enregistrement, timelapse, fenêtre sur le passé) · Détection · Lumière et son · Commandes et affichages (aussi cartes de commande QR et cartes de marquage) · Appareils supplémentaires (aussi Mover) · Batterie et alimentation · Réseau et accès · '
           'Questions et assistants (Blinki, Claude, guide, cloud et modèle) · Affichage · Système et mises à jour (aussi système du Pi, avertissements, lieu et heure). L’onglet «Protection» reste comme avant.</li>'
           '<li><b>Sous-sections «Nom ▸» :</b> les longues cartes sont divisées (p. ex. LED d’état «Couleurs ▸», «Signaux ▸» ; batterie «Charge et froid ▸», «ASI ▸» ; IA «Modèle IA ▸», '
           '«Espèce ▸» ; caméra thermique «Alignement ▸», «Seuils ▸» ; tête «Suivi ▸», «Limites et sens ▸»). La recherche 🔍 et les liens vers un réglage ouvrent la bonne sous-section.</li>'
           '<li><b>Push :</b> chaque service est une sous-section ; seuls les services activés sont ouverts.</li>'
           '<li><b>Un endroit par réglage :</b> ailleurs, «→ Réglages …» mène au réglage ; les pages Blinki, Claude, site web ou Morse ont «⚙ Réglages ›» en haut.</li></ul></section>\n'),
    "it": ('<section id="einstellungen-ort" data-icon="⚙"><h2>Impostazioni: tutto in un posto</h2><ul>'
           '<li><b>Gruppi:</b> Camera e testa · ⏺ Registrazione (registrazione, timelapse, finestra sul passato) · Rilevamento · Luce e suono · Comandi e indicatori (anche carte di comando QR e carte di marcatura) · Dispositivi aggiuntivi (anche Mover) · Batteria e alimentazione · Rete e accesso · '
           'Domande e assistenti (Blinki, Claude, guida, cloud e modello) · Visualizzazione · Sistema e aggiornamenti (anche sistema del Pi, avvisi, luogo e ora). La scheda «Protezione» resta com’è.</li>'
           '<li><b>Sottosezioni «Nome ▸»:</b> le schede lunghe sono divise (p. es. LED di stato «Colori ▸», «Segnali ▸»; batteria «Carica e freddo ▸», «UPS ▸»; IA «Modello IA ▸», '
           '«Specie ▸»; termocamera «Allineamento ▸», «Soglie ▸»; testa «Inseguimento ▸», «Limiti e direzione ▸»). La ricerca 🔍 e i link a un’impostazione aprono la sottosezione giusta.</li>'
           '<li><b>Push:</b> ogni servizio è una sottosezione; sono aperti solo i servizi attivi.</li>'
           '<li><b>Un posto per impostazione:</b> altrove «→ Impostazioni …» porta all’impostazione; le pagine Blinki, Claude, sito web o Morse hanno «⚙ Impostazioni ›» in alto.</li></ul></section>\n'),
    "rm": ('<section id="einstellungen-ort" data-icon="⚙"><h2>Parameters: tut en in lieu</h2><ul>'
           '<li><b>Gruppas:</b> Camera e chau · ⏺ Registraziun (registraziun, timelapse, fanestra en il passà) · Identificaziun · Glisch e tun · Commonds ed indicaturs (er cartas da cumond QR e cartas da marcar) · Apparats supplementars (er Mover) · Accu e current · Rait ed access · '
           'Dumondas ed assistents (Blinki, Claude, guid, cloud e model) · Preschentaziun · Sistem ed actualisaziuns (er sistem dal Pi, avertiments, lieu ed ura). Il tab «Protecziun» resta sco ch’el è.</li>'
           '<li><b>Sutsecziuns «Num ▸»:</b> las cartas lungas èn divididas (p. ex. LED da status «Colurs ▸», «Signals ▸»; accu «Chargiar e fraid ▸», «UPS ▸»; IA «Model IA ▸», '
           '«Spezia ▸»; camera termica «Orientaziun ▸», «Limitas ▸»; chau «Suandar ▸», «Limits e direcziun ▸»). La tschertga 🔍 e links tar in parameter avran la dretga sutsecziun.</li>'
           '<li><b>Push:</b> mintga servetsch è ina sutsecziun; mo ils servetschs activads èn averts.</li>'
           '<li><b>In lieu per parameter:</b> auters lieus mussan «→ Parameters …»; las paginas Blinki, Claude, pagina d’internet u Morse han «⚙ Parameters ›» survart.</li></ul></section>\n'),
}


def _help_mz(doc, lang):
    if 'id="einstellungen-ort"' in doc:
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_MZ[lang] + doc[i:] if i >= 0 else doc


_hp_en_mz = HELP_PAGE.find('<div lang="en">')
if _hp_en_mz > 0:
    HELP_PAGE = _help_mz(HELP_PAGE[:_hp_en_mz], "de") + _help_mz(HELP_PAGE[_hp_en_mz:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_mz(HELP_X[_L], _L)


def mz_selftest():
    S = mz_subs()
    assert S and all(set(v.get("names") or {}) >= {"de", "en", "fr", "it", "rm"} for v in S.values()), "639zzzzzzzzz: names of the sub-sections"
    assert mz_sub_of("led_col_off") == "colours" and mz_sub_of("cled_sig_full") == "signals" and mz_sub_of("track_gain") == "follow", "sub of a key"
    assert mz_sub_of("chg_care") == "charging" and mz_sub_of("ups_mah") == "ups" and mz_sub_of("thermal_dx") == "align", "sub of a key"
    for x in MZ_ITEMS:
        assert DE.get(x["label"]) and all(TRX[L].get(x["label"]) for L in ("fr", "it", "rm")), "639zzzzzzzzz: text " + x["label"]
        assert x["kind"] == "local" or x["key"] in USER_SETTINGS_DENY, "only the administrator: " + x["key"]
    for t_ in _HX_MZ:
        assert DE.get(t_) and all(TRX[L].get(t_) for L in ("fr", "it", "rm")), "639zzzzzzzzz: text " + t_
    v = mz_view("de")
    assert all("value" not in it for c in v["cards"] for it in c["items"] if it["key"] in MZ_SECRET), "a secret in /api/zentral"
    for s in ("Buttons", "Guide", "Morse & radio", "Remote access"):
        assert s not in SECTIONS or ('sec: "%s"' % s) in WEB_PAGE, "web GROUPS: " + s
    assert 'also: ["Automatic head movement"' not in WEB_PAGE, "«Kopf» in three cards"
    keep = CFG.get("blinki_clap")
    try:
        if "blinki_set" in globals() and "blinki_clap" in CFG:
            assert mz_set("blinki_clap", True)[0] and CFG["blinki_clap"] is True and mz_set("nope", 1) == (False, "unknown setting")
    finally:
        if keep is not None:
            CFG["blinki_clap"] = keep
    p = render_page(WEB_PAGE, "settings")
    assert "mz-js" in p and '"colours"' in p, "639zzzzzzzzz: the settings page"
    assert MZ_CARDS["homepage"][0] == "dev" and 'c.group === "dev"' in MZ_JS and 'data-view="grp:dev"' in MZ_JS, \
        "19.12.2026: the card Homepage in the group Entwickler"
    return "%d sub-sections, %d central settings in %d cards (Blinki, Claude, cloud, homepage), «Kopf» in three cards" % (len(S), len(MZ_ITEMS), len(MZ_CARDS))


SELFTEST_EXTRA.append(("Menu rebuild: settings in one place, sub-sections (639zzzzzzzzz)", mz_selftest))
'''
zd_exec(MZ_PY, "639zzzzzzzzz_menue_zentral.py")

MZ_JS = r"""<script id="mz-js">
(function () {                                             // 639zzzzzzzzz: sub-sections «Name ▸» and the cards of /api/zentral
  if (window.mzInit) return; window.mzInit = 1;
  const SUBS = /*MZSUBS*/{};
  const LG = () => { try { return (typeof LANG !== "undefined" && LANG) || "de"; } catch (e) { return "de"; } };
  const subName = id => { const n = (SUBS[id] || {}).n || {}; return n[LG()] || n.en || id; };
  const ord = id => (SUBS[id] || {}).o || 99;
  const E = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  // 1. every row remembers its sub-section; before the «Feineinstellungen» of a part the rows of a sub-section go into «Name ▸»
  function subFold(d) {
    const rows = [...d.children].filter(c => c.dataset && c.dataset.sub); if (!rows.length) return;
    const by = {}; rows.forEach(r => { (by[r.dataset.sub] = by[r.dataset.sub] || []).push(r); });
    Object.keys(by).sort((a, b) => ord(a) - ord(b)).forEach(id => {
      const F = E("details", "sub ffold msub"); F.dataset.sub = id; F.dataset.fold = ((d.closest("[data-view]") || d).dataset.view || "") + "~" + id;
      F.appendChild(E("summary", "", subName(id) + " (" + by[id].length + ")"));
      by[id].forEach(r => { r.classList.remove("finerow"); F.appendChild(r); }); d.appendChild(F); });
  }
  window.mzSubFold = subFold;
  // the 🔍 of the settings (Mehr-Stil, 639zzzg): a row opened while searching unfolds its sub-sections (and push cards) with the words;
  // the search box of 530 opens them itself (details.sub), ?setting=… too (keyOpen / reveal open every details around the field)
  document.addEventListener("click", e => {
    const mi = e.target && e.target.closest && e.target.closest(".mi"), qi = document.getElementById("ms-qi");
    const w = qi && qi.value.trim().toLowerCase(); if (!mi || !w) return;
    setTimeout(() => { const pg = document.getElementById("ms-page"); if (!pg) return;
      pg.querySelectorAll("details.msub").forEach(F => { if (F.textContent.toLowerCase().includes(w)) F.open = true; });
      try { if (window.pxOpenMatching) pxOpenMatching(w); } catch (x) {} }, 150);
  });
  try {
    if (typeof mnMark === "function") { const m0 = mnMark; mnMark = function (e, x) { const r = m0(e, x); if (x && x.sub) e.dataset.sub = x.sub; return r; }; }
    if (typeof mnFold === "function") { const f0 = mnFold; mnFold = function (d, view) { if (view !== "sec:Notifications") subFold(d); return f0(d, view); }; }
  } catch (e) {}
  // 2. the cards with their own setter (Blinki, Claude, cloud & model, homepage) - only the administrator gets them
  const T = k => (typeof t === "function" ? t(k) : k);
  const send = (k, v) => (typeof post === "function" ? post("/api/zentral", {key: k, value: v, lang: LG()})
    : fetch("/api/zentral", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({key: k, value: v, lang: LG()})}).then(r => r.json()));
  const msg = (r, ok) => { try { toast(r && r.ok ? "✓ " + T("Saved") : "⚠ " + ((r && r.error) || "error")); } catch (e) {} return r && r.ok; };
  function row(it, simple, cardSimple) {
    let w;
    if (it.kind === "bool" || it.kind === "local") {
      w = E("label", "row tg"); const cb = E("input", "sw"); cb.type = "checkbox";
      if (it.kind === "local") { try { cb.checked = localStorage.getItem(it.key) === "1"; } catch (e) {} cb.onchange = () => { try { localStorage.setItem(it.key, cb.checked ? "1" : "0"); } catch (e) {} }; }
      else { cb.checked = !!it.value; cb.onchange = async () => { const r = await send(it.key, cb.checked); if (!msg(r)) cb.checked = !cb.checked; }; }
      w.append(E("span", "", it.label), cb);
    } else if (it.kind === "num") {
      w = E("div", "sl"); const top = E("div", "row"), val = E("span", "val", String(it.value)); top.append(E("span", "", it.label), val);
      const r = E("input"); r.type = "range"; r.min = it.min; r.max = it.max; r.step = it.step; r.value = it.value;
      r.oninput = () => { val.textContent = r.value; }; r.onchange = async () => { msg(await send(it.key, +r.value)); }; w.append(top, r);
    } else {
      w = E("div", "sl"); const top = E("div", "row"); top.appendChild(E("span", "", it.label)); w.appendChild(top);
      let inp;
      if (it.kind === "enum") { inp = E("select"); (it.choices || []).forEach(([v, l]) => { const o = E("option", "", l); o.value = v; inp.appendChild(o); }); inp.value = it.value; }
      else if (it.kind === "area") { inp = E("textarea"); inp.rows = 4; inp.value = it.value || ""; }
      else { inp = E("input"); inp.type = it.kind === "secret" ? "password" : (it.kind === "int" ? "number" : "text"); inp.autocomplete = "off";
        if (it.kind === "int") { inp.min = it.min; inp.max = it.max; inp.step = it.step; }
        if (it.kind === "secret") inp.placeholder = it.set ? "•••••• (" + T("set") + ")" : ""; else inp.value = it.value == null ? "" : it.value; }
      inp.style.width = "100%"; inp.style.marginTop = "4px"; inp.style.boxSizing = "border-box";
      inp.onchange = async () => { if (it.kind === "secret" && !inp.value) return; const r = await send(it.key, it.kind === "int" ? +inp.value : inp.value);
        if (msg(r) && it.kind === "secret") { inp.value = ""; inp.placeholder = "•••••• (" + T("set") + ")"; } };
      w.appendChild(inp);
      if (it.kind === "secret" && it.set) { const c = E("button", "sec", T("Clear")); c.type = "button"; c.style.marginTop = "2px";
        c.onclick = async () => { if (confirm(T("Clear") + "?") && msg(await send(it.key, ""))) inp.placeholder = ""; }; w.appendChild(c); }
    }
    w.dataset.key = it.key; if (it.sub) w.dataset.sub = it.sub;
    if (simple && !it.simple) w.classList.add("finerow");
    return w;
  }
  async function cards() {
    const box = document.getElementById("settings"); if (!box || box.querySelector('[data-view="grp:zentral"]')) return;
    let j = null, U = {on: true};
    try { j = await (await fetch("/api/zentral?lang=" + LG(), {cache: "no-store"})).json(); } catch (e) { return; }
    if (!j || !j.ok) return;
    try { U = await (await fetch("/api/ui_simple?page=" + (document.body.dataset.tab || "settings"))).json(); } catch (e) {}
    const G = E("details", "card grp"); G.dataset.view = "grp:zentral"; G.dataset.tabOf = "settings"; G.dataset.vgroup = "Panels";
    G.appendChild(E("summary", "", "⚙"));
    // 19.12.2026 (owner): a card of the group «dev» (Homepage) goes into the group Entwickler - without the developer area there is
    // no grp:dev on the page and the card is not shown
    const DEV = document.querySelector('details.grp[data-view="grp:dev"]');   // also when its row is open (#ms-page)
    j.cards.forEach(c => {
      if (U.on && !c.simple) return;
      if (c.group === "dev" && !DEV) return;
      const S = E("details", "sub"); S.dataset.view = "z:" + c.id; S.dataset.vgroup = "Panels"; S.dataset.vlabel = c.title;
      const sm = E("summary"); try { sm.appendChild(icSpan(c.ic)); } catch (e) {} sm.appendChild(E("span", "sn", c.title)); S.appendChild(sm);
      const d = E("div", "blk"); S.appendChild(d);
      c.items.forEach(it => d.appendChild(row(it, U.on, c.simple)));
      const ln = E("div", "btns"); ln.style.cssText = "flex-wrap:wrap;margin-top:8px";
      (c.links || []).forEach(([tx, href]) => { const a = E("a", "btn sec", tx + " ›"); a.href = href; ln.appendChild(a); }); if (ln.children.length) d.appendChild(ln);
      subFold(d); try { if (typeof mnFold === "function") mnFold(d, "z:" + c.id); } catch (e) {}
      if (c.group === "dev") { DEV.appendChild(S); return; }
      G.appendChild(S); });
    if (G.children.length > 1) box.appendChild(G);
  }
  // 18.12.2026 (Seiten-Tempo): on the tab Einstellungen the page shows when the cards are there (MWBAU «mz», 639zzzzzzzzzzz) - before, the rows
  // Blinki / Claude / Cloud / Homepage came up to a second after the page; the groups are asked for at once after «seite» (not only every 300 ms)
  const HOLD = !!window.MWBAU && document.body && document.body.dataset.tab === "settings";
  if (HOLD) MWBAU.warte("mz");
  let held = HOLD; const done = () => { if (held) { held = false; MWBAU.fertig("mz"); } };
  let n = 0, busy = false; const go = () => { if (busy) return;
    if (document.querySelector('#settings [data-view^="grp:"]')) { busy = true; cards().catch(() => {}).finally(done); return; }
    if (++n < 40) setTimeout(go, 300); else done(); };
  setTimeout(go, 300);
  document.addEventListener("mwbau", e => { if (e.detail === "seite" && held) go(); });
})();
</script>"""

MZ_LINK_JS = r"""<script id="mz-link">
(function () {                                             // 639zzzzzzzzz: the settings of this page are under Einstellungen (one place)
  const W = {de: "Einstellungen", en: "Settings", fr: "Réglages", it: "Impostazioni", rm: "Parameters"};
  const L = (() => { try { return (typeof LANG !== "undefined" && LANG) || document.documentElement.lang || "de"; } catch (e) { return "de"; } })();
  const a = document.createElement("a"); a.id = "mz-set"; a.href = "/settings/*MZTO*/"; a.className = "btn sec";
  a.textContent = "⚙ " + (W[L] || W.de) + " ›"; a.style.cssText = "display:inline-flex;align-items:center;min-height:40px;margin:6px 0 10px;text-decoration:none";
  const go = () => { if (document.getElementById("mz-set")) return; const sb = document.querySelector("#c-simset .fb");   // page Simulator: in its card
    if (sb) { sb.insertBefore(a, sb.firstChild); return; }
    const ub = document.querySelector("[data-u-set]");                      // 23.12.2026: a page with the shared parts (639zzzzzzzzzzzzzva) says where
    if (ub && window.UI) { ub.append(UI.row({ic: "🎛", t: W[L] || W.de, href: a.getAttribute("href"), id: "mz-set"})); return; }
    const m = document.querySelector("main") || document.body;
    const h = m.querySelector("h1, h2"); if (h && h.parentNode) h.after(a); else m.insertBefore(a, m.firstChild);
    // 07.12.2026: in a row of buttons (chat head of /claude) only «⚙ ›» - the word as title; in the chat's full screen (no menu bars) not at all
    if (a.parentNode && getComputedStyle(a.parentNode).display.includes("flex")) {
      a.textContent = "⚙ ›"; a.title = W[L] || W.de; a.setAttribute("aria-label", a.title); a.style.margin = "0"; a.style.flex = "none"; a.style.whiteSpace = "nowrap"; }
    const st = document.createElement("style"); st.textContent = "html.cc-full #mz-set{display:none!important}"; document.head.appendChild(st); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
</script>"""
