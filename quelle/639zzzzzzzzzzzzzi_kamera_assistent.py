#@ MoveEye – Teil 639zzzzzzzzzzzzzi: «🎥 Kamera-Assistent» (Besitzer 20.12.2026, Codewort) – im Live-Bild eine Person oder einen
#@   Gegenstand antippen, der Kopf folgt ihm sanft (geglättet, langsam, filmtauglich); nochmals den Schnellschalter = aus. Person über die
#@   bestehende Personen-Erkennung (Wiedererkennung über Position / Grösse / Kleiderfarbe), Gegenstand über einen OpenCV-Bild-Verfolger.
#@   Ziel weg: 5 s warten, dann suchen, nach 20 s aufgeben. Wählbar «Mit dem Markieren aufnehmen» (ab Werk aus). Schutz / Alarm gehen vor.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, hardware, medien, web, fenster, programm
#@ Einstieg: kas_start() / kas_stop() / kas_state(), KasFollow (Person / Gegenstand, step()), KasHead (Totzone, Glättung, Tempo-Grenze),
#@   kas_busy_reason(), _639zzzzzzzzzzzzzi_routes() (ROUTE_HOOKS: /api/kassist GET / POST start {x, y} · stop · set {rec}),
#@   _ra_639zzzzzzzzzzzzzi (ROLE_HOOKS: Recht «head» wie Kopf steuern), KAS_WEB_JS (Schnellschalter + Antippen + Rahmen im Live-Bild),
#@   kas_window_go() / kas_window_tick() (Fenster: Schnellschalter in 570 _qs_list, Klick ins Bild, Rahmen über dem Bild),
#@   kas_rec_keep() / kas_rec_low() (Aufnahme beim Folgen: so lange wie der Assistent, Stopp bei knappem Speicher), kas_selftest
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/kamera_assistent_test.py, kas_selftest
#@ Entscheide: Kamera-Assistent (Besitzer 20.12.2026, Fragebogen + Codewort) – siehe unten wörtlich; Nachtrag (Besitzer 20.12.2026):
#@   «Aufnahme beim Folgen» läuft so lange wie der Assistent (statt höchstens 10 Min.), Speicher knapp -> Aufnahme stoppt mit Hinweis,
#@   das Folgen läuft weiter; ⏺ behält die 10 Min.
# ----------------------------------------------------------------------------
# Entscheide des Besitzers 20.12.2026 (wörtlich, Codewort bestätigt):
#   Wunsch: «In der Live Ansicht habe ich wieder einen verfolgen Modus, wo mir die Kameraobjekten folgt die ins Bild laufen. Jetzt möchte
#   ich noch einen Kameraassistenten, die ich ein Person oder ein Gegenstand auf dem Bild markieren kann und dann erfolgte dieses Bild.
#   Ich verwende das um mich selber zu markieren und dann soll mir die Kamera folgen um Videos zu drehen.»
#   Ziele: «Personen und Gegenstände (Empfohlen)» · Ziel weg: «5 s warten, dann suchen, nach 20 s aufgeben (Empfohlen)» – mit Hinweis ·
#   Aufnahme: «Wählbar, ab Werk aus (Empfohlen)» – Schalter «Mit dem Markieren aufnehmen» · Wer: hier; Release MoveEye 5.14.0.
#   Plan: Schnellschalter «🎥 Kamera-Assistent» → ins Live-Bild tippen → Rahmen ums Ziel → Kopf folgt sanft (geglättet, langsam,
#   filmtauglich); nochmals antippen = aus. Schutz und Alarm haben immer Vorrang. Web + Desktop-Fenster, 5 Sprachen, im Simulator
#   testbar. AUSNAHME Live-Reiter (ausdrücklich erlaubt mit diesem Codewort): NUR der Schnellschalter und das Antippen im Live-Bild
#   (+ Rahmen-Overlay) – sonst Live unverändert.
# Umsetzung:
#   * Ziel wählen: der Tipp (0..1 im Bild der Kopf-Kamera) trifft eine erkannte Person (Spuren der Erkennung 410, die kleinste Box, die
#     den Punkt enthält, sonst die nächste bis 8 % daneben) -> «Person»; sonst «Gegenstand» (Rahmen 12 % der Bildbreite um den Tipp).
#   * Person: Wiedererkennung aus Spur-Nummer, Position (vorhergesagt, Kopf-Drehung herausgerechnet), Grösse und dem Farb-Histogramm
#     (HSV) des Oberkörpers – eine zweite Person mit anderen Kleidern übernimmt das Ziel nicht. Dazu ein Bild-Verfolger auf der Person:
#     steht man still (die Bewegungs-Erkennung sieht einen dann nicht mehr), bleibt das Ziel trotzdem.
#   * Gegenstand: OpenCV-Bild-Verfolger auf einem verkleinerten Bild (320 px breit): CSRT, sonst MIL, sonst KCF (je nach OpenCV; KCF verlor im Test bewegte Dinge);
#     geprüft mit dem Farb-Histogramm (kein stilles Abdriften auf den Hintergrund).
#   * Ziel weg: 0–5 s «Ziel weg – wartet» (Kopf bremst und steht), 5–20 s «sucht» (das ganze Bild: Person nur über Kleiderfarbe,
#     Gegenstand über das gemerkte Bildstück), nach 20 s aufgegeben (Hinweis, Assistent aus).
#   * Kopf: Fehler zur Bildmitte in Grad (Blickwinkel cam_fov), Totzone mit Schwelle (los ab 7 %, steht ab 2.5 %), Geschwindigkeit
#     = 1.2 × Fehler, höchstens 18 °/s Schwenken / 10 °/s Neigen, Beschleunigung höchstens 30 / 20 °/s² (keine Rucke). Der Kopf
#     hält das Ziel als «Hand» (MANUAL wie Panorama / Lupe): Folgen, Patrouille und Runde pausieren und laufen danach von selbst
#     weiter (Hinweis). Bewegt jemand den Kopf von Hand (Joystick), wartet der Assistent so lange.
#   * Schutz / Alarm: ein neuer Alarm (wie beim Panorama: LED-Alarm, Eskalation, Alarm-Meldung, «zum Alarm drehen», Sabotage) beendet
#     den Assistenten sofort, die Hand wird freigegeben – der Kopf gehört dem Schutz. Not-Aus, Parken, Transportmodus: aus.
#   * Gesperrt mit Hinweis, solange ein Panorama, Referenz-Scan, «Platz einrichten», Gehtest oder die Markier-Karte den Kopf haben;
#     umgekehrt startet kein Panorama, solange der Assistent läuft (pnr_busy_reason).
#   * Aufnahme: Schalter «Kamera-Assistent: mit dem Markieren aufnehmen» (kassist_rec, ab Werk aus) = die bestehende Aufnahme
#     (quick_rec, «⏺ Aufnehmen») startet beim Markieren und endet mit dem Assistenten (nur wenn er sie gestartet hat).
#     Nachtrag Besitzer 20.12.2026: sie läuft so lange wie der Assistent (statt höchstens 10 Min.): kas_rec_keep() schiebt QUICK
#     «rec_until» bei jeder Runde von kas_loop um KAS_REC_AHEAD (60 s) voraus – hängt der Faden, endet sie spätestens 60 s danach.
#     Speicher knapp (weniger als 400 MB frei auf dem Laufwerk der Aufnahmen = dieselbe Grenze wie card_full() im Aufräumen 410):
#     die Aufnahme stoppt mit Hinweis, das Folgen läuft weiter. Stoppt jemand die Aufnahme mit ⏺, startet der Assistent sie nicht
#     neu. Normale Aufnahmen (⏺) behalten ihre 10 Minuten (quick_rec unverändert).
#     Nur wer aufnehmen darf (Recht «Schutz» wie der Knopf ⏺); sonst folgt er ohne Aufnahme (Hinweis).
#   * Rechte: wie Kopf steuern (Recht «head»: /api/follow, /api/move …). Kind / Gast ohne «head»: 403, der Schalter fehlt.
#   * Web: Schnellschalter gleich nach «🎯 Folgen»; tippen = «Tippe ins Live-Bild»; der Tipp wird auf das sichtbare Bild umgerechnet
#     (object-fit: contain, Ränder zählen nicht); der Rahmen liegt über dem Videobild (nicht im Bild selbst, nicht in der Aufnahme).
#     Nur in der Kopf-Ansicht (nicht im Weitwinkel-Bild). Fenster: derselbe Schalter, Klick ins Bild, Rahmen aus vier Linien über dem Bild.
# ----------------------------------------------------------------------------
KAS_WAIT_S, KAS_GIVEUP_S = 5.0, 20.0
KAS_PROC_W = 320                    # the picture of the image tracker (CPU)
KAS_OBJ_W = 0.12                    # a thing: box of 12 % of the picture width around the tap
KAS_DEAD_ON, KAS_DEAD_OFF = 0.07, 0.025
KAS_K = 1.2                         # speed = 1.2 x error (°/s per °)
KAS_VMAX = (18.0, 10.0)             # °/s pan, tilt
KAS_AMAX = (30.0, 20.0)             # °/s²
KAS_HOLD_S = 1.5                    # the «hand» is renewed with every picture
KAS_TRACKERS = ("TrackerCSRT_create", "TrackerMIL_create", "TrackerKCF_create")   # KCF last: loses moving things easily (measured)
KAS_STATES = ("follow", "lost", "search")
KAS_REC_AHEAD = 60.0               # s: the recording of the assistant is kept this far ahead (owner 20.12.2026: as long as the assistant)
KAS_REC_MIN_FREE = 400 * 1024 ** 2  # bytes free on the drive of the recordings - the same limit as card_full() of the cleanup (410)
KAS_REC_CHECK_S = 5.0              # s between two looks at the free storage
for _k, _v in {"kassist_rec": False}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
TOGGLES.append(("Camera / Servos", "kassist_rec", "Camera assistant: record with the marking"))
KAS = {"on": False, "seq": 0, "kind": "", "state": "", "box": None, "by": "", "t0": 0.0, "seen_t": 0.0, "msg": "", "msg_t": 0.0,
       "tracker": "", "ms": None, "n": 0, "hand": 0.0, "rec_mine": False, "rec_chk": 0.0, "hand_by_user": False, "paused": [], "frame_wh": None}
KAS_TEST = {"alarm": False, "scene": "", "t0": 0.0, "speed": 1.0, "free_mb": None}
_KAS_LOCK = threading.RLock()
_KAS_F = {"f": None, "head": None}

_HX_KAS = {
    "Camera assistant": ("Kamera-Assistent", "Assistant caméra", "Assistente camera", "Assistent da camera"),
    "🎥 Camera assistant": ("🎥 Kamera-Assistent", "🎥 Assistant caméra", "🎥 Assistente camera", "🎥 Assistent da camera"),
    "Camera assistant: tap a person or a thing in the live picture - the camera follows it (to film yourself)": (
        "Kamera-Assistent: eine Person oder einen Gegenstand im Live-Bild antippen – die Kamera folgt (z. B. um dich selbst zu filmen)",
        "Assistant caméra : touchez une personne ou un objet dans l’image en direct – la caméra le suit (pour vous filmer)",
        "Assistente camera: tocca una persona o un oggetto nell’immagine dal vivo – la camera lo segue (per filmarti)",
        "Assistent da camera: tutgar ina persuna u in object en il maletg live – la camera al suonda (per sa filmar)"),
    "Tap the person or the thing in the live picture": ("Tippe im Live-Bild auf die Person oder den Gegenstand",
                                                         "Touchez la personne ou l’objet dans l’image en direct",
                                                         "Tocca la persona o l’oggetto nell’immagine dal vivo",
                                                         "Tutga la persuna u l’object en il maletg live"),
    "Follows the person": ("Folgt der Person", "Suit la personne", "Segue la persona", "Suonda la persuna"),
    "Follows the thing": ("Folgt dem Gegenstand", "Suit l’objet", "Segue l’oggetto", "Suonda l’object"),
    "Target gone - waiting": ("Ziel weg – wartet", "Cible perdue – attend", "Obiettivo perso – attende", "La mira è davent – spetga"),
    "Searching the target": ("Sucht das Ziel", "Cherche la cible", "Cerca l’obiettivo", "Tschertga la mira"),
    "Target not found again - camera assistant off": ("Ziel nicht mehr gefunden – Kamera-Assistent aus",
                                                      "Cible introuvable – assistant caméra arrêté",
                                                      "Obiettivo non ritrovato – assistente camera spento",
                                                      "La mira n’è betg vegnida chattada – assistent da camera deactivà"),
    "Alarm - the head belongs to the protection": ("Alarm – der Kopf gehört dem Schutz", "Alarme – la tête appartient à la protection",
                                                   "Allarme – la testa appartiene alla protezione", "Alarm – il chau tutga a la protecziun"),
    "Camera assistant off": ("Kamera-Assistent aus", "Assistant caméra arrêté", "Assistente camera spento", "Assistent da camera deactivà"),
    "Following and patrol pause while the camera assistant runs": (
        "Folgen und Patrouille pausieren, solange der Kamera-Assistent läuft",
        "Le suivi et la patrouille sont en pause tant que l’assistant caméra fonctionne",
        "Inseguimento e pattuglia in pausa finché l’assistente camera è attivo",
        "Suandar e patruglia fan pausa uscheditg ch’il assistent da camera è activ"),
    "Camera assistant: record with the marking": ("Kamera-Assistent: mit dem Markieren aufnehmen",
                                                  "Assistant caméra : enregistrer dès le marquage",
                                                  "Assistente camera: registra dalla marcatura",
                                                  "Assistent da camera: registrar cun marcar"),
    "Recording runs (at most 10 min)": ("Aufnahme läuft (höchstens 10 Min.)", "Enregistrement en cours (10 min au plus)",
                                        "Registrazione in corso (al massimo 10 min)", "Registraziun en lavur (al pli 10 min)"),
    "Recording runs as long as the camera assistant": ("Aufnahme läuft, solange der Kamera-Assistent läuft",
                                                       "Enregistrement en cours tant que l’assistant caméra fonctionne",
                                                       "Registrazione in corso finché l’assistente camera è attivo",
                                                       "Registraziun en lavur uscheditg che l’assistent da camera è activ"),
    "Storage almost full - recording stopped, the camera keeps following": (
        "Speicher fast voll – Aufnahme gestoppt, die Kamera folgt weiter",
        "Mémoire presque pleine – enregistrement arrêté, la caméra continue de suivre",
        "Memoria quasi piena – registrazione fermata, la camera continua a seguire",
        "Memoria bunamain plaina – registraziun fermada, la camera suonda vinavant"),
    "no right to record - it only follows": ("kein Recht zum Aufnehmen – folgt nur", "pas le droit d’enregistrer – suit seulement",
                                             "nessun diritto di registrare – segue soltanto", "nagin dretg da registrar – suonda mo"),
    "Only in the view of the head camera": ("Nur in der Ansicht der Kopf-Kamera", "Seulement dans la vue de la caméra de tête",
                                            "Solo nella vista della camera della testa", "Mo en la vista da la camera dal chau"),
    "moved by hand - the camera assistant waits": ("von Hand bewegt – der Kamera-Assistent wartet",
                                                   "déplacée à la main – l’assistant caméra attend",
                                                   "mossa a mano – l’assistente camera attende",
                                                   "movì a maun – l’assistent da camera spetga"),
    "the camera assistant is running": ("der Kamera-Assistent läuft", "l’assistant caméra fonctionne", "l’assistente camera è attivo",
                                        "l’assistent da camera è activ"),
    "a panorama is running": ("ein Panorama läuft", "un panorama est en cours", "un panorama è in corso", "in panorama è en lavur"),
    "the camera delivers no picture just now": ("die Kamera liefert gerade kein Bild", "la caméra ne fournit pas d’image pour l’instant",
                                                "la camera non fornisce immagini al momento", "la camera na furnescha ussa nagin maletg"),
    "no pan / tilt head": ("kein Schwenk-/Neigekopf", "pas de tête orientable", "nessuna testa orientabile", "nagin chau orientabel"),
    "emergency stop or servo fault": ("Not-Aus oder Servo-Störung", "arrêt d’urgence ou panne de servo", "arresto d’emergenza o guasto servo",
                                      "stop d’urgenza u disturbi dal servo"),
    "the camera looks away (parked)": ("die Kamera schaut weg (geparkt)", "la caméra regarde ailleurs (parquée)",
                                       "la camera guarda altrove (parcheggiata)", "la camera guarda davent (parcada)"),
    "the head is busy (scan, walk test, marker card)": ("der Kopf ist beschäftigt (Scan, Gehtest, Markier-Karte)",
                                                       "la tête est occupée (balayage, test de marche, carte de marquage)",
                                                       "la testa è occupata (scansione, test di cammino, carta marcatore)",
                                                       "il chau è occupà (scan, test da chaminar, carta da marcar)"),
    "transport mode": ("Transportmodus", "mode transport", "modalità trasporto", "modus da transport"),
    "an alarm is going on": ("ein Alarm läuft", "une alarme est en cours", "un allarme è in corso", "in alarm è en lavur"),
    "person": ("Person", "personne", "persona", "persuna"),
    "thing": ("Gegenstand", "objet", "oggetto", "object"),
}
hx_register(_HX_KAS)
KAS_JS_KEYS = tuple(_HX_KAS) + ("Close",)


# ---- picture features ---------------------------------------------------------------------------------------------------------
def _kas_px(box, W, H):
    """a box 0..1 -> pixel (x, y, w, h), clamped into the picture"""
    x, y, w, h = box
    x0, y0 = max(0, int(x * W)), max(0, int(y * H))
    x1, y1 = min(W, int((x + w) * W + 0.5)), min(H, int((y + h) * H + 0.5))
    return x0, y0, max(0, x1 - x0), max(0, y1 - y0)


def kas_hist(img, box, person=False):
    """the colour histogram (HSV 12 x 6 x 4) of a box (0..1); a person: the upper body (clothes, not the legs / the ground)"""
    if img is None or box is None:
        return None
    x, y, w, h = box
    if person:
        box = (x + 0.2 * w, y + 0.15 * h, 0.6 * w, 0.45 * h)
    else:
        box = (x + 0.15 * w, y + 0.15 * h, 0.7 * w, 0.7 * h)
    H, W = img.shape[:2]
    px, py, pw_, ph_ = _kas_px(box, W, H)
    if pw_ < 3 or ph_ < 3:
        return None
    roi = img[py:py + ph_, px:px + pw_]
    if roi.ndim == 2:
        roi = cv2.cvtColor(roi, cv2.COLOR_GRAY2BGR)
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    hst = cv2.calcHist([hsv], [0, 1, 2], None, [12, 6, 4], [0, 180, 0, 256, 0, 256])
    cv2.normalize(hst, hst, 1.0, 0.0, cv2.NORM_L1)
    return hst


def kas_hist_d(a, b):
    """0 = the same colours, 1 = nothing in common"""
    if a is None or b is None:
        return 1.0
    return float(cv2.compareHist(a, b, cv2.HISTCMP_BHATTACHARYYA))


def kas_make_tracker():
    """(tracker, name) - CSRT, else MIL, else KCF, whatever this OpenCV has; (None, "") without any"""
    for nm in KAS_TRACKERS:
        for mod in (cv2, getattr(cv2, "legacy", None)):
            f = getattr(mod, nm, None) if mod is not None else None
            if f is None:
                continue
            try:
                return f(), nm.replace("Tracker", "").replace("_create", "")
            except Exception:
                continue
    return None, ""


def _kas_small(img):
    H, W = img.shape[:2]
    k = min(1.0, KAS_PROC_W / float(W))
    return (cv2.resize(img, (max(1, int(W * k)), max(1, int(H * k))), interpolation=cv2.INTER_AREA) if k < 1.0 else img), k


def kas_thing_box(frame, x, y):
    """the thing under the finger: the area of about the same colour around the tap (flood fill in the small picture) + a margin -
    a box mostly of background makes the image tracker stick to the background. None = no clear area (then 12 % around the tap)"""
    sm, _k = _kas_small(frame)
    H, W = sm.shape[:2]
    sx, sy = min(W - 1, max(0, int(x * W))), min(H - 1, max(0, int(y * H)))
    img = cv2.GaussianBlur(sm if sm.ndim == 3 else cv2.cvtColor(sm, cv2.COLOR_GRAY2BGR), (3, 3), 0).copy()
    def fill(px, py):
        mk = np.zeros((H + 2, W + 2), np.uint8)
        try:
            cv2.floodFill(img, mk, (int(px), int(py)), (0, 0, 0), (16, 16, 16), (16, 16, 16),
                          4 | cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
        except cv2.error:
            return None
        return mk[1:-1, 1:-1]
    m = fill(sx, sy)
    if m is None:
        return None
    area = int(np.count_nonzero(m))
    if 8 <= area < 150:                                   # a small detail (a logo, a button): its surroundings too, if they are small
        r = max(3.0, 1.6 * math.sqrt(area / math.pi))
        for ddx, ddy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            px, py = sx + ddx, sy + ddy
            if 0 <= px < W and 0 <= py < H and not m[int(py), int(px)]:
                m2 = fill(px, py)
                if m2 is not None and np.count_nonzero(m2) < 0.08 * W * H:
                    m = np.maximum(m, m2)
        area = int(np.count_nonzero(m))
    if area < 12 or area > 0.2 * W * H:
        return None
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if x1 - x0 < 5 or y1 - y0 < 5 or (x1 - x0) > 0.6 * W or (y1 - y0) > 0.7 * H:
        return None
    mx, my = 0.15 * (x1 - x0), 0.15 * (y1 - y0)
    x0, y0 = max(0.0, x0 - mx), max(0.0, y0 - my)
    x1, y1 = min(float(W), x1 + mx), min(float(H), y1 + my)
    return (x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H)


def _kas_in(box, x, y, m=0.03):
    bx, by, bw, bh = box
    return bx - m <= x <= bx + bw + m and by - m <= y <= by + bh + m


def _kas_c(box):
    return (box[0] + box[2] / 2.0, box[1] + box[3] / 2.0)


# ---- the target: a person (detection + clothes) or a thing (image tracker) -------------------------------------------------------
class KasFollow:
    """one target. step(frame, persons, now, shift) -> (box 0..1 or None, state «follow» / «lost» / «search» / «gaveup»).
    persons = [{"box": (x, y, w, h) 0..1, "id": track id}], shift = (dx, dy) how far the picture moved since the last picture
    because the head turned (0..1 of the picture) - the prediction of the person takes it out."""

    def __init__(self, kind, box, frame, now, tid=None):
        self.kind, self.box, self.tid = kind, tuple(float(v) for v in box), tid
        self.t_seen = self.t_last = now
        self.vel = (0.0, 0.0)
        self.hist = kas_hist(frame, self.box, kind == "person")
        self.hist0 = self.hist
        self.area0 = max(1e-4, self.box[2] * self.box[3])
        self.tr, self.tname, self.tr_ok = None, "", False
        self.tpl, self.n, self.ms = None, 0, None
        self._init_tracker(frame, self.box)
        sm, _k = _kas_small(frame)
        H, W = sm.shape[:2]
        x, y, w, h = _kas_px(self.box, W, H)
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY) if sm.ndim == 3 else sm
        self.tpl = g[y:y + h, x:x + w].copy() if w >= 6 and h >= 6 else None

    @classmethod
    def pick(cls, frame, x, y, persons, now):
        """the tap at x / y (0..1): a person under the finger (the smallest box that holds the point, else the nearest up to 8 %
        beside it) -> «person»; else a thing (a square box of 12 % of the picture width around the tap)"""
        hit = [p for p in persons if _kas_in(p["box"], x, y)]
        if hit:
            p = min(hit, key=lambda p: p["box"][2] * p["box"][3])
        else:
            near = sorted(persons, key=lambda p: math.hypot(_kas_c(p["box"])[0] - x, _kas_c(p["box"])[1] - y))
            p = near[0] if near and math.hypot(_kas_c(near[0]["box"])[0] - x, _kas_c(near[0]["box"])[1] - y) < 0.08 else None
        if p is not None:
            return cls("person", p["box"], frame, now, p.get("id"))
        b = kas_thing_box(frame, x, y)
        if b is None:
            H, W = frame.shape[:2]
            w = KAS_OBJ_W; h = w * W / float(H)
            b = (min(max(0.0, x - w / 2.0), 1.0 - w), min(max(0.0, y - h / 2.0), 1.0 - h), w, h)
        return cls("thing", b, frame, now)

    def _init_tracker(self, frame, box):
        sm, _k = _kas_small(frame)
        H, W = sm.shape[:2]
        x, y, w, h = _kas_px(box, W, H)
        if w < 4 or h < 4:
            self.tr_ok = False
            return
        tr, nm = kas_make_tracker()
        if tr is None:
            self.tr, self.tname, self.tr_ok = None, "", False
            return
        try:
            tr.init(sm, (int(x), int(y), int(w), int(h)))
            self.tr, self.tname, self.tr_ok = tr, nm, True
        except Exception:
            self.tr, self.tr_ok = None, False

    def _tracker_box(self, frame):
        """the image tracker: (box 0..1 or None)"""
        if self.tr is None or not self.tr_ok:
            return None
        sm, _k = _kas_small(frame)
        H, W = sm.shape[:2]
        try:
            ok, b = self.tr.update(sm)
        except Exception:
            ok, b = False, None
        if not ok or b is None:
            return None
        x, y, w, h = [float(v) for v in b]
        if w < 3 or h < 3 or x + w < 2 or y + h < 2 or x > W - 2 or y > H - 2:
            return None
        box = (max(0.0, x / W), max(0.0, y / H), min(1.0, w / W), min(1.0, h / H))
        a = box[2] * box[3]
        if not (0.25 * self.area0 <= a <= 4.0 * self.area0):
            return None
        return box

    def _search_tpl(self, frame):
        """a thing in the search phase: the remembered piece of the picture anywhere in the picture"""
        if self.tpl is None:
            return None
        sm, _k = _kas_small(frame)
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY) if sm.ndim == 3 else sm
        th, tw = self.tpl.shape[:2]
        if g.shape[0] <= th or g.shape[1] <= tw:
            return None
        r = cv2.matchTemplate(g, self.tpl, cv2.TM_CCOEFF_NORMED)
        _mn, mx, _l, loc = cv2.minMaxLoc(r)
        if mx < 0.62:
            return None
        H, W = g.shape[:2]
        return (loc[0] / float(W), loc[1] / float(H), tw / float(W), th / float(H))

    def state(self, now):
        gap = now - self.t_seen
        return "follow" if gap <= 1e-6 else ("lost" if gap < KAS_WAIT_S else ("search" if gap < KAS_GIVEUP_S else "gaveup"))

    def step(self, frame, persons, now, shift=(0.0, 0.0)):
        t0 = time.perf_counter()
        dt = max(1e-3, now - self.t_last)
        self.t_last = now
        searching = now - self.t_seen >= KAS_WAIT_S
        cand = None
        if self.kind == "person":
            cand = self._step_person(frame, persons, now, dt, shift, searching)
        else:
            cand = self._tracker_box(frame)
            if cand is not None and kas_hist_d(kas_hist(frame, cand), self.hist0) > 0.62:
                cand = None                                   # drifted onto something else
            if cand is None and searching:
                cand = self._search_tpl(frame)
                if cand is not None and kas_hist_d(kas_hist(frame, cand), self.hist0) > 0.55:
                    cand = None
                if cand is not None:
                    self._init_tracker(frame, cand)
        self.n += 1
        if cand is not None:
            oc, nc = _kas_c(self.box), _kas_c(cand)
            v = ((nc[0] - oc[0] - shift[0]) / dt, (nc[1] - oc[1] - shift[1]) / dt) if not searching else (0.0, 0.0)
            v = (max(-1.0, min(1.0, v[0])), max(-1.0, min(1.0, v[1])))
            self.vel = (0.6 * self.vel[0] + 0.4 * v[0], 0.6 * self.vel[1] + 0.4 * v[1])
            self.box = tuple(cand); self.t_seen = now
        else:
            self.vel = (self.vel[0] * 0.5, self.vel[1] * 0.5)
        self.ms = round((time.perf_counter() - t0) * 1000.0, 1)
        return (self.box if cand is not None else None), self.state(now)

    def _step_person(self, frame, persons, now, dt, shift, searching):
        c = _kas_c(self.box)
        pred = (c[0] + self.vel[0] * min(dt, 0.5) + shift[0], c[1] + self.vel[1] * min(dt, 0.5) + shift[1])
        best, bc = None, 9.0
        a0 = max(1e-4, self.box[2] * self.box[3])
        for p in persons:
            b = p["box"]
            hd = kas_hist_d(kas_hist(frame, b, True), self.hist)
            pc = _kas_c(b)
            pd = math.hypot(pc[0] - pred[0], pc[1] - pred[1])
            sd = abs(math.log(max(1e-4, b[2] * b[3]) / a0))
            same = p.get("id") is not None and p.get("id") == self.tid
            if searching:
                cost = hd + 0.15 * pd + 0.1 * sd
                okc = hd < 0.42
            else:
                cost = hd + 0.8 * pd + 0.3 * sd - (0.25 if same else 0.0)
                okc = (hd < (0.6 if same else 0.5)) and (pd < (0.45 if same else 0.3) or same)
            if okc and cost < bc:
                best, bc = p, cost
        trb = self._tracker_box(frame)
        if best is not None:
            b = best["box"]
            self.tid = best.get("id")
            h = kas_hist(frame, b, True)
            if h is not None and self.hist is not None:
                self.hist = cv2.addWeighted(self.hist, 0.9, h, 0.1, 0.0)
            if trb is None or math.hypot(_kas_c(trb)[0] - _kas_c(b)[0], _kas_c(trb)[1] - _kas_c(b)[1]) > 0.5 * b[2] \
                    or self.n % 15 == 0:
                self.area0 = max(1e-4, b[2] * b[3])
                self._init_tracker(frame, b)                  # the tracker sticks to the detected person
            return tuple(b)
        # nobody detected (standing still, the movement detection does not see it): the image tracker, checked by the clothes
        if trb is not None and not searching and kas_hist_d(kas_hist(frame, trb, True), self.hist) < 0.5:
            return trb
        return None


# ---- the head: dead zone, smoothing, limited speed ------------------------------------------------------------------------------
class KasHead:
    """the error to the middle (0..1 of the picture, + = right / down) -> how many degrees to turn now (pan + = right,
    tilt + = up). Velocity steering with a dead zone with hysteresis, at most KAS_VMAX and KAS_AMAX - no jerks for filming."""

    def __init__(self):
        self.v = [0.0, 0.0]
        self.moving = [False, False]

    def step(self, err, dt, hf, vf):
        dt = max(0.01, min(0.5, float(dt)))
        out = [0.0, 0.0]
        for i in (0, 1):
            e = None if err is None else float(err[i])
            if e is not None:
                if abs(e) > KAS_DEAD_ON:
                    self.moving[i] = True
                elif abs(e) < KAS_DEAD_OFF:
                    self.moving[i] = False
            want = 0.0
            if e is not None and self.moving[i]:
                deg = e * (hf if i == 0 else -vf)             # tilt: down in the picture = tilt down
                want = max(-KAS_VMAX[i], min(KAS_VMAX[i], KAS_K * deg))
            dv = max(-KAS_AMAX[i] * dt, min(KAS_AMAX[i] * dt, want - self.v[i]))
            self.v[i] += dv
            if abs(self.v[i]) < 0.05 and want == 0.0:
                self.v[i] = 0.0
            out[i] = self.v[i] * dt
        return out[0], out[1]


def kas_aim(kind, box):
    """the point that goes to the middle: a person a little above the middle of the box (head room), a thing its middle"""
    x, y, w, h = box
    return (x + w / 2.0, y + h * (0.4 if kind == "person" else 0.5))


# ---- the test world (MW_KASSIST_TEST): a «camera» looks into a big picture, the head moves the window -----------------------------
KAS_TW = {"world": None, "W": 3600, "H": 2000, "vw": 960, "vh": 540, "hf": 66.0, "vf": 41.0}


def _kas_tw():
    if KAS_TW["world"] is None:
        rng = np.random.default_rng(11)
        w = cv2.resize(rng.integers(50, 200, (40, 72, 3)).astype(np.uint8), (KAS_TW["W"], KAS_TW["H"]), interpolation=cv2.INTER_CUBIC)
        w = cv2.GaussianBlur(w, (0, 0), 3)
        for _i in range(300):
            c = tuple(int(v) for v in rng.integers(60, 190, 3))
            cv2.circle(w, (int(rng.integers(0, KAS_TW["W"])), int(rng.integers(0, KAS_TW["H"]))), int(rng.integers(4, 18)), c, -1)
        KAS_TW["world"] = w
    return KAS_TW["world"]


def kas_test_objects(t):
    """the scene at time t (s since the scene started): [{"kind", "box" world px, "col", "id"}]"""
    sc = KAS_TEST.get("scene") or ""
    sp = float(KAS_TEST.get("speed") or 1.0)
    W, H = KAS_TW["W"], KAS_TW["H"]
    out = []
    if sc == "object":
        x = W / 2 + 420 * math.sin(t * 0.35 * sp); y = H / 2 + 90 * math.sin(t * 0.5 * sp)
        out.append({"kind": "thing", "box": (x - 45, y - 35, 90, 70), "col": (30, 40, 230), "id": None})
    elif sc in ("persons", "persons2"):
        x = W / 2 + 380 * math.sin(t * 0.3 * sp)
        out.append({"kind": "person", "box": (x - 40, H / 2 - 120, 80, 240), "col": (200, 60, 20), "id": 1})
        if sc == "persons2" and t > 1.5:                  # a second person (green) comes in and crosses
            x2 = W / 2 + 500 - (t - 1.5) * 160 * sp
            out.append({"kind": "person", "box": (x2 - 40, H / 2 - 110, 80, 230), "col": (40, 190, 40), "id": 2})
    return out


def kas_test_view(pan=None, tilt=None, t=None):
    """(BGR view of the «camera», persons [{"box" 0..1, "id"}], true target centre 0..1 or None)"""
    w = _kas_tw().copy()
    t = (time.time() - KAS_TEST["t0"]) if t is None else t
    objs = kas_test_objects(t)
    for o in objs:
        x, y, bw, bh = [int(v) for v in o["box"]]
        cv2.rectangle(w, (x, y), (x + bw, y + bh), o["col"], -1)
        if o["kind"] == "person":
            cv2.circle(w, (x + bw // 2, y - 22), 22, (150, 180, 220), -1)
            cv2.rectangle(w, (x + 8, y + int(bh * 0.55)), (x + bw - 8, y + bh), (40, 40, 40), -1)
        else:
            cv2.circle(w, (x + bw // 2, y + bh // 2), 14, (240, 240, 240), -1)
    pan = CFG.get("pan", 50.0) if pan is None else pan
    tilt = CFG.get("tilt", 50.0) if tilt is None else tilt
    ppd = KAS_TW["vw"] / KAS_TW["hf"]
    cx = KAS_TW["W"] / 2 + (float(pan) - 50.0) / 50.0 * servo_half("pan") * ppd
    cy = KAS_TW["H"] / 2 - (float(tilt) - 50.0) / 50.0 * servo_half("tilt") * ppd
    x0 = int(max(0, min(KAS_TW["W"] - KAS_TW["vw"], cx - KAS_TW["vw"] / 2)))
    y0 = int(max(0, min(KAS_TW["H"] - KAS_TW["vh"], cy - KAS_TW["vh"] / 2)))
    view = w[y0:y0 + KAS_TW["vh"], x0:x0 + KAS_TW["vw"]].copy()
    pers, true_c = [], None
    for o in objs:
        x, y, bw, bh = o["box"]
        if o["kind"] == "person":
            y -= 44; bh += 44                                   # the detection box holds the head
        b = ((x - x0) / KAS_TW["vw"], (y - y0) / KAS_TW["vh"], bw / KAS_TW["vw"], bh / KAS_TW["vh"])
        vis = b[0] + b[2] > 0 and b[0] < 1 and b[1] + b[3] > 0 and b[1] < 1
        if o["kind"] == "person" and vis:
            pers.append({"box": b, "id": o["id"]})
        if true_c is None and vis and (o["kind"] == "thing" or o["id"] == 1):
            true_c = _kas_c(b)
    return view, pers, true_c


# ---- picture + persons of the head camera ----------------------------------------------------------------------------------------
def kas_test_on():
    return bool(os.environ.get("MW_KASSIST_TEST"))


def kas_grab():
    """(frame BGR or None, persons [{"box" 0..1, "id"}]) - the clean picture of the head camera (410 frame_raw, like the QR cards)
    and the persons of the detection (tracks 410 with is_person, in the working size of 410)"""
    if kas_test_on():
        time.sleep(0.06)
        v, p, _c = kas_test_view()
        return v, p
    try:
        img, w = qrk_grab("head")
    except Exception:
        img, w = None, WATCH_REF.get("w")
    if img is None:
        return None, []
    pers = []
    try:
        pw, ph = getattr(w, "_proc_size", (0, 0))
        if pw and ph and CFG.get("detection_on", True):
            for t in list(getattr(getattr(w, "tracker", None), "tracks", []) or []):
                if getattr(t, "lost", 1) or not getattr(t, "is_person", False):
                    continue
                x, y, bw, bh = [float(v) for v in t.box[:4]]
                pers.append({"box": (x / pw, y / ph, bw / pw, bh / ph), "id": getattr(t, "id", None)})
    except Exception:
        pers = []
    return img, pers


def kas_has_head():
    if kas_test_on():
        return True
    try:
        return bool(live_has_head())
    except Exception:
        return False


def kas_alarm_mark():
    try:
        return pnr_alarm_mark()
    except NameError:
        return {"t": time.time(), "led": (False, 0.0)}


def kas_alarm(mark):
    """'' = no new alarm since mark (the same rule as the panorama); else the kind"""
    if KAS_TEST.get("alarm"):
        return "test alarm"
    try:
        return pnr_alarm(mark)
    except NameError:
        return ""


def kas_block_reason(running=False):
    """'' = the head may follow (now / go on); else why not (English). running: the assistant itself holds the hand already"""
    if not kas_has_head():
        return "no pan / tilt head"
    try:
        if servo_blocked():
            return "emergency stop or servo fault"
    except NameError:
        pass
    if CFG.get("kopf_parked") and CFG.get("kopf_park") and CFG.get("kopf_on"):
        return "the camera looks away (parked)"
    if CFG.get("kopf_transport"):
        return "transport mode"
    if KOPF.get("alarm") or KOPF.get("tamper") or KOPF.get("turn_req") or KOPF.get("back"):
        return "an alarm is going on"
    if running:
        return ""
    try:
        if PNR.get("busy"):
            return "a panorama is running"
    except NameError:
        pass
    busy = bool(REFSCAN.get("busy") or PLACE.get("busy"))
    try:
        busy = busy or bool(walktest_on())
    except NameError:
        pass
    f = globals().get("mk_active")
    try:
        busy = busy or bool(callable(f) and f())
    except Exception:
        pass
    if busy:
        return "the head is busy (scan, walk test, marker card)"
    return ""


def kas_busy_reason():
    """for the switch: '' = may start (or is running)"""
    if KAS["on"]:
        return ""
    if WATCH_REF.get("w") is None and not kas_test_on():
        return "the camera delivers no picture just now"
    return kas_block_reason(False)


# ---- start / stop ---------------------------------------------------------------------------------------------------------------
def kas_note(msg):
    KAS["msg"], KAS["msg_t"] = msg, time.time()


def kas_start(x, y, by="web", can_rec=True, frame=None, persons=None):
    """tap at x / y (0..1 of the head picture): pick the target and follow it. A tap while it runs = a new target.
    -> (True, "") or (False, English reason)"""
    try:
        x, y = float(x), float(y)
    except (TypeError, ValueError):
        return False, "bad point"
    if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
        return False, "bad point"
    why = kas_busy_reason()
    if why:
        return False, why
    if frame is None:
        frame, persons = kas_grab()
        if frame is None:
            frame, persons = kas_grab()
    if frame is None:
        return False, "the camera delivers no picture just now"
    now = time.time()
    f = KasFollow.pick(frame, x, y, persons or [], now)
    with _KAS_LOCK:
        again = KAS["on"]
        _KAS_F["f"] = f
        if not again:
            _KAS_F["head"] = KasHead()
        KAS.update(on=True, kind=f.kind, state="follow", box=list(f.box), by=str(by)[:40], seen_t=now, tracker=f.tname,
                   frame_wh=[int(frame.shape[1]), int(frame.shape[0])])
        if not again:
            KAS["seq"] += 1
            KAS.update(t0=now, rec_mine=False, hand_by_user=False, paused=[], msg="", msg_t=0.0)
            seq = KAS["seq"]
    if again:
        log_event("servo", f"Camera assistant: new target ({f.kind}) - {by}")
        return True, ""
    paused = []
    if CFG.get("track_person") or CFG.get("track_motion"):
        paused.append("follow")
    if CFG.get("patrol"):
        paused.append("patrol")
    KAS["paused"] = paused
    if paused:
        kas_note("Following and patrol pause while the camera assistant runs")
    if CFG.get("kassist_rec"):
        if not can_rec:
            kas_note("no right to record - it only follows")
        elif time.time() >= QUICK["rec_until"]:
            if quick_rec():
                KAS["rec_mine"] = True
                KAS["rec_chk"] = 0.0
                kas_note("Recording runs as long as the camera assistant")
    KAS["hand"] = 0.0
    threading.Thread(target=kas_loop, args=(seq,), daemon=True, name="kamera-assistent").start()
    log_event("servo", f"Camera assistant ON ({f.kind}, tracker {f.tname or '-'}) - {by}"
              + (" - following / patrol paused" if paused else ""))
    return True, ""


def kas_stop(why="Camera assistant off", by="web"):
    with _KAS_LOCK:
        if not KAS["on"]:
            return False
        KAS["on"] = False
        KAS["seq"] += 1
        KAS["state"] = ""
        KAS["box"] = None
        _KAS_F["f"] = None
    kas_release()
    if KAS.get("rec_mine"):
        KAS["rec_mine"] = False
        if time.time() < QUICK["rec_until"]:
            quick_rec()                                       # the recording the assistant started ends with it
    kas_note(why)
    log_event("servo", f"Camera assistant OFF: {why} ({by})")
    return True


def kas_rec_low():
    """True = storage almost full on the drive of the recordings (less than 400 MB free, like card_full() of the cleanup 410)"""
    if KAS_TEST.get("free_mb") is not None:                  # tests (werkzeuge/kamera_assistent_test.py)
        return float(KAS_TEST["free_mb"]) * 1024 ** 2 < KAS_REC_MIN_FREE
    try:
        d = rec_dir()
        return shutil.disk_usage(d if os.path.isdir(d) else os.path.dirname(d) or "/").free < KAS_REC_MIN_FREE
    except (OSError, NameError, KeyError, TypeError):
        return False


def kas_rec_keep(now=None):
    """owner 20.12.2026: the recording the assistant started runs as long as the assistant (not the 10 min of ⏺) - called every
    round of kas_loop. Storage almost full -> the recording stops with a note, the following goes on. Stopped elsewhere (⏺,
    simulation) -> not started again."""
    if not KAS.get("on") or not KAS.get("rec_mine"):
        return
    now = time.time() if now is None else float(now)
    if now >= QUICK["rec_until"]:                            # ended by somebody else - it stays ended
        KAS["rec_mine"] = False
        return
    if now - (KAS.get("rec_chk") or 0.0) >= KAS_REC_CHECK_S or now < (KAS.get("rec_chk") or 0.0):
        KAS["rec_chk"] = now
        if kas_rec_low():
            KAS["rec_mine"] = False
            QUICK["rec_until"] = 0.0
            kas_note("Storage almost full - recording stopped, the camera keeps following")
            log_event("rec", "Camera assistant: storage almost full - recording stopped, following goes on")
            return
    QUICK["rec_until"] = max(QUICK["rec_until"], now + KAS_REC_AHEAD)


def kas_release():
    """give the hand back (only ours: a joystick move of somebody else keeps its time)"""
    h = KAS.get("hand") or 0.0
    if h and abs(MANUAL["until"] - h) < 1e-6:
        MANUAL["until"] = time.time()
    KAS["hand"] = 0.0


def _kas_head_pos():
    """where the head looks (degrees pan / tilt) - the picture comes from there"""
    if kas_test_on():
        p, t = CFG.get("pan", 50.0), CFG.get("tilt", 50.0)
    else:
        try:
            p, t = servo_pos()
        except Exception:
            p, t = CFG.get("pan", 50.0), CFG.get("tilt", 50.0)
    return (float(p) - 50.0) / 50.0 * servo_half("pan"), (float(t) - 50.0) / 50.0 * servo_half("tilt")


def kas_tick(seq, mark, last):
    """one round: picture -> target -> head. -> the new «last» dict, or None when the assistant ended"""
    if not KAS["on"] or KAS["seq"] != seq:
        return None
    al = kas_alarm(mark)
    if al:
        kas_stop("Alarm - the head belongs to the protection", "alarm: " + al)
        return None
    why = kas_block_reason(True)
    if why:
        kas_stop(why, "head")
        return None
    frame, persons = kas_grab()
    now = time.time()
    if frame is None:
        f = _KAS_F["f"]
        if f is not None and f.state(now) == "gaveup":
            kas_stop("Target not found again - camera assistant off", "lost")
            return None
        return last
    hf, vf = cam_fov() if not kas_test_on() else (KAS_TW["hf"], KAS_TW["vf"])
    pos = _kas_head_pos()
    shift = (0.0, 0.0)
    if last.get("pos") is not None:
        shift = (-(pos[0] - last["pos"][0]) / hf, (pos[1] - last["pos"][1]) / vf)
    with _KAS_LOCK:
        f, head = _KAS_F["f"], _KAS_F["head"]
    if f is None or head is None:
        return None
    box, st = f.step(frame, persons, now, shift)
    if st == "gaveup":
        kas_stop("Target not found again - camera assistant off", "lost")
        return None
    KAS.update(state=st, box=list(box) if box is not None else (list(f.box) if st == "lost" else None), ms=f.ms, n=f.n,
               tracker=f.tname, frame_wh=[int(frame.shape[1]), int(frame.shape[0])])
    if st != last.get("st"):
        if st in ("lost", "search"):
            kas_note("Target gone - waiting" if st == "lost" else "Searching the target")
            log_event("servo", "Camera assistant: " + ("target gone - waiting" if st == "lost" else "searching the target"))
        elif last.get("st") in ("lost", "search"):
            log_event("servo", "Camera assistant: target found again")
    dt = now - (last.get("t") or now - 0.1)
    # somebody moves the head by hand (joystick, arrows): wait as long as that hand holds
    user_hand = MANUAL["until"] > (KAS.get("hand") or 0.0) + 0.3 and MANUAL["until"] > now
    KAS["hand_by_user"] = user_hand
    if user_hand:
        head.v = [0.0, 0.0]
    else:
        err = None
        if box is not None:
            ax, ay = kas_aim(f.kind, box)
            err = (ax - 0.5, ay - 0.5)
        dp, dtl = head.step(err, dt, hf, vf)
        MANUAL["until"] = KAS["hand"] = now + KAS_HOLD_S      # the «hand»: following / patrol / round wait (410, 160, 162)
        if (dp or dtl) and not servo_blocked():
            try:
                CFG["pan"] = kopf_pan_add(CFG["pan"], dp) if dp else CFG["pan"]
                CFG["tilt"] = kopf_tilt_add(CFG["tilt"], dtl) if dtl else CFG["tilt"]
            except Exception:
                CFG["pan"] = max(0.0, min(100.0, CFG["pan"] + dp * kopf_pct_per_deg("pan")))
                CFG["tilt"] = max(0.0, min(100.0, CFG["tilt"] + dtl * kopf_pct_per_deg("tilt")))
    return {"t": now, "pos": pos, "st": st}


def kas_loop(seq):
    mark = kas_alarm_mark()
    last = {"t": time.time(), "pos": None, "st": "follow"}
    err_t = 0.0
    try:
        os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), 5)
    except (AttributeError, OSError):
        pass
    while KAS["on"] and KAS["seq"] == seq:
        t0 = time.time()
        try:
            kas_rec_keep(t0)
        except Exception as _qe:
            log_quiet("rec.camera_assist", _qe)
        try:
            nl = kas_tick(seq, mark, last)
        except Exception as e:
            nl = last
            if time.time() - err_t > 60:
                err_t = time.time()
                log_event("sys", f"Camera assistant: {type(e).__name__}: {e}"[:160])
            time.sleep(0.2)
        if nl is None:
            break
        last = nl
        time.sleep(max(0.0, 0.06 - (time.time() - t0)))
    if KAS["seq"] == seq and KAS["on"]:
        kas_stop("Camera assistant off", "loop")


def kas_state(lang=None):
    L = norm_lang(lang)
    st = {k: KAS[k] for k in ("on", "seq", "kind", "state", "box", "by", "tracker", "ms", "n", "rec_mine", "hand_by_user", "paused", "frame_wh")}
    st["head"] = kas_has_head()
    why = kas_busy_reason()
    st["can"] = tr(why, L) if why else ""
    st["rec"] = bool(CFG.get("kassist_rec"))
    st["recording"] = time.time() < QUICK["rec_until"]
    st["msg"] = tr(KAS["msg"], L) if KAS["msg"] and time.time() - KAS["msg_t"] < 12 else ""
    st["msg_key"] = KAS["msg"] if st["msg"] else ""
    lab = {"follow": "Follows the person" if KAS["kind"] == "person" else "Follows the thing", "lost": "Target gone - waiting",
           "search": "Searching the target"}.get(KAS["state"], "")
    if KAS["on"] and KAS["hand_by_user"]:
        lab = "moved by hand - the camera assistant waits"
    st["label"] = tr(lab, L) if lab else ""
    st["since"] = round(time.time() - KAS["t0"], 1) if KAS["on"] else 0
    f = _KAS_F.get("f")
    st["gone"] = round(time.time() - f.t_seen, 1) if (KAS["on"] and f is not None and KAS["state"] != "follow") else 0
    return st


# ---- web addresses (ROUTE_HOOKS) and rights (ROLE_HOOKS) ---------------------------------------------------------------------------
def _639zzzzzzzzzzzzzi_routes(app, reply, body):              # + /api/kassist (GET state, POST start / stop / set)
    from flask import request, g

    @app.route("/api/kassist", methods=["GET", "POST"])
    def api_kassist():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        who = "web " + str(getattr(g, "user", "") or "admin")
        if request.method == "POST":
            a = d.get("action")
            if a == "start":
                try:
                    perms = set(user_perms_list(getattr(g, "user", ""), getattr(g, "role", "admin")))
                except Exception:
                    perms = set()
                ok, err = kas_start(d.get("x"), d.get("y"), who, can_rec=("arm" in perms or getattr(g, "role", "admin") == "admin"))
                if not ok:
                    return reply(dict(kas_state(L), ok=False, error=tr(err, L)), 409)
            elif a == "stop":
                kas_stop("Camera assistant off", who)
            elif a == "set":
                if "rec" in d:
                    CFG["kassist_rec"] = bool(d.get("rec")); save_settings()
                    log_event("servo", f"Camera assistant: record with the marking {'ON' if CFG['kassist_rec'] else 'OFF'} ({who})")
            else:
                return reply({"ok": False, "error": "unknown action"}, 400)
        return reply(dict(kas_state(L), ok=True))

    @app.route("/api/kassist/test", methods=["POST"])
    def api_kassist_test():                               # only with MW_KASSIST_TEST (werkzeuge/kamera_assistent_test.py), only the administrator
        if not kas_test_on() or getattr(g, "role", "admin") != "admin":
            return reply({"ok": False, "error": "not here"}, 404)
        d = body()
        if "scene" in d:
            KAS_TEST.update(scene=str(d["scene"] or ""), t0=time.time())
        if "alarm" in d:
            KAS_TEST["alarm"] = bool(d["alarm"])
        if "speed" in d:
            KAS_TEST["speed"] = float(d["speed"] or 1.0)
        if "pan" in d:
            CFG["pan"] = float(d["pan"]); CFG["tilt"] = float(d.get("tilt", 50.0))
        if "free_mb" in d:                                # storage on the drive of the recordings (None = the real one)
            KAS_TEST["free_mb"] = None if d["free_mb"] is None else float(d["free_mb"])
        if "pano" in d:                                   # a panorama «runs» (lock test)
            PNR["busy"] = bool(d["pano"])
        _v, _p, c = kas_test_view()
        return reply({"ok": True, "pan": CFG["pan"], "tilt": CFG["tilt"], "true": c, "persons": _p, "manual": MANUAL["until"] > time.time(),
                      "rec_until": QUICK["rec_until"], "pnr_can": pnr_busy_reason() if "pnr_busy_reason" in globals() else ""})


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzi_routes)


def _ra_639zzzzzzzzzzzzzi(role, path, method, d, perms=None):  # + 639zzzzzzzzzzzzzi: like steering the head (right «head»)
    if path not in ("/api/kassist", "/api/kassist/test"):
        return ROLE_NEXT
    if role == "admin":
        return True
    if path == "/api/kassist/test":
        return False
    P = set(perms) if perms is not None else set(ROLE_PERMS.get(ROLE_OLD.get(role, role), ()))
    return "head" in P


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzi)


# ---- web: the quick switch, the tap into the live picture and the frame over the video (Live otherwise unchanged) ---------------
KAS_WEB_JS = r"""
<style>
#kas-ov{position:absolute;z-index:6;pointer-events:none;display:none}
#kas-ov.on{display:block}
#kas-ov.pick{pointer-events:auto;cursor:crosshair;background:rgba(47,129,247,.08);outline:2px dashed rgba(47,129,247,.75);outline-offset:-2px}
#kas-ov.run{pointer-events:auto;cursor:crosshair}
#kas-ov .kas-box{position:absolute;border:3px solid #3fb950;border-radius:6px;box-shadow:0 0 0 1px rgba(0,0,0,.55);transition:left .12s linear,top .12s linear,width .12s linear,height .12s linear;display:none}
#kas-ov .kas-box.lost{border-color:#d29922;border-style:dashed}
#kas-ov .kas-box.search{border-color:#2f81f7;border-style:dashed}
#kas-ov .kas-lab{position:absolute;left:6px;top:6px;max-width:calc(100% - 12px);padding:3px 8px;border-radius:8px;font-size:12px;line-height:1.3;
  background:rgba(0,0,0,.62);color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style>
<script>
(function () {
  try { const D = /*KASDE*/{}; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  if (typeof QS === "undefined" || !Array.isArray(QS) || QS.some(q => q.id === "kassist")) return;
  const T = x => (typeof t === "function" ? t(x) : x);
  const L = () => (typeof LANG !== "undefined" ? LANG : "de");
  let S = null, pick = false, timer = 0, ov = null, lastMsg = "", lastSeq = -1;
  const headView = () => { const v = document.getElementById("video"); if (!v) return false;
    const s = (v.currentSrc || v.src || v.dataset.src || ""); return !/\/cam_feed\//.test(s); };
  async function load() {
    try { const r = await fetch("/api/kassist?lang=" + L(), {cache: "no-store"});
      if (r.ok) S = await r.json(); else if (r.status === 403) S = {head: false, denied: true}; } catch (e) {}
    return S;
  }
  async function send(d) {
    d.lang = L();
    try { const j = await post("/api/kassist", d); if (j && typeof j.on !== "undefined") S = j; return j; } catch (e) { return {ok: false, error: String(e)}; }
  }
  function active() { return pick || !!(S && S.on); }
  function tick() {
    clearTimeout(timer);
    load().then(() => { paint(); const vis = !document.hidden;
      timer = setTimeout(tick, active() ? 250 : (vis ? 4000 : 15000)); });
  }
  // the quick switch right after «🎯 Folgen» (owner 20.12.2026: «Schnellschalter 🎥 Kamera-Assistent»)
  const i = QS.findIndex(q => q.id === "track");
  QS.splice(i < 0 ? QS.length : i + 1, 0, {id: "kassist", ic: "🎥", lb: "Camera assistant", after: "track",
    tip: "Camera assistant: tap a person or a thing in the live picture - the camera follows it (to film yourself)",
    on: () => active(), has: () => !S || !S.denied,
    ok: () => !S || S.on || (!S.can && S.head !== false), get why() { return (S && S.can) || "no pan / tilt head"; },
    go: () => toggle()});
  async function toggle() {
    if (S && S.on) { pick = false; await send({action: "stop"}); toast("🎥 " + T("Camera assistant off")); paint(); tick(); return {ok: true}; }
    if (pick) { pick = false; paint(); return {ok: true}; }
    if (!headView()) { toast("🎥 " + T("Only in the view of the head camera")); return {ok: true}; }
    pick = true; paint(); toast("🎥 " + T("Tap the person or the thing in the live picture")); tick();
    return {ok: true};
  }
  // the overlay lies exactly over the visible picture (object-fit: contain - the black edges do not count)
  function rect() {
    const v = document.getElementById("video"); if (!v || !v.parentElement) return null;
    const P = v.parentElement.getBoundingClientRect(), r = v.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    const nw = v.naturalWidth || (S && S.frame_wh && S.frame_wh[0]) || 0, nh = v.naturalHeight || (S && S.frame_wh && S.frame_wh[1]) || 0;
    let w = r.width, h = r.height;
    if (nw > 0 && nh > 0) { const k = Math.min(r.width / nw, r.height / nh); w = nw * k; h = nh * k; }
    return {x: r.left - P.left + (r.width - w) / 2, y: r.top - P.top + (r.height - h) / 2, w, h, vl: r.left + (r.width - w) / 2, vt: r.top + (r.height - h) / 2};
  }
  function mk() {
    const v = document.getElementById("video"); if (!v || !v.parentElement) return null;
    if (ov && ov.parentElement === v.parentElement) return ov;
    if (ov) ov.remove();
    ov = document.createElement("div"); ov.id = "kas-ov";
    const b = document.createElement("div"); b.className = "kas-box"; const l = document.createElement("div"); l.className = "kas-lab";
    ov.append(b, l); v.parentElement.appendChild(ov);
    ov.addEventListener("click", tap);
    return ov;
  }
  async function tap(e) {
    if (!active()) return;
    e.preventDefault(); e.stopPropagation();
    const R = rect(); if (!R) return;
    const x = (e.clientX - R.vl) / R.w, y = (e.clientY - R.vt) / R.h;
    if (x < 0 || x > 1 || y < 0 || y > 1) return;
    if (!headView()) { toast("🎥 " + T("Only in the view of the head camera")); return; }
    window.__kasTap = {x, y};                              // (tests)
    const j = await send({action: "start", x: Math.round(x * 10000) / 10000, y: Math.round(y * 10000) / 10000});
    if (j && j.ok === false) toast("⚠ " + (j.error || "error")); else pick = false;
    paint(); tick();
  }
  function paint() {
    if (typeof QSJ !== "undefined" && QSJ && typeof qsPaint === "function") { try { qsPaint(QSJ); } catch (e) {} }
    const s = S || {};
    if (s.msg && s.msg_key !== lastMsg) { lastMsg = s.msg_key; if (typeof toast === "function") toast("🎥 " + s.msg); }
    if (!s.msg) lastMsg = "";
    if (lastSeq >= 0 && s.seq !== lastSeq && !s.on) pick = false;
    lastSeq = s.seq;
    const o = active() ? mk() : ov; if (!o) return;
    if (!active()) { o.className = ""; return; }
    const R = rect(); if (!R) { o.className = ""; return; }
    o.className = "on " + (s.on ? "run" : "pick");
    Object.assign(o.style, {left: R.x + "px", top: R.y + "px", width: R.w + "px", height: R.h + "px"});
    const b = o.querySelector(".kas-box"), l = o.querySelector(".kas-lab");
    if (s.on && s.box) { b.style.display = "block"; b.className = "kas-box " + (s.state || "");
      Object.assign(b.style, {left: (s.box[0] * R.w) + "px", top: (s.box[1] * R.h) + "px", width: (s.box[2] * R.w) + "px", height: (s.box[3] * R.h) + "px"}); }
    else b.style.display = "none";
    const tx = s.on ? "🎥 " + (s.label || "") + (s.state !== "follow" && s.gone ? " · " + Math.round(s.gone) + " s" : "") + (s.recording && s.rec_mine ? " · ⏺" : "")
                    : "🎥 " + T("Tap the person or the thing in the live picture");
    if (l.textContent !== tx) l.textContent = tx;
  }
  window.addEventListener("resize", () => { if (active()) paint(); });
  setTimeout(() => load().then(() => { paint(); tick(); }), 1300);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) tick(); });
  window.mwKassist = {state: () => S, pick: () => pick, rect};   // (tests)
})();
</script>
"""
WEB_PAGE = WEB_PAGE.replace("</body>", KAS_WEB_JS.replace("/*KASDE*/{}", json.dumps({k: DE.get(k, k) for k in KAS_JS_KEYS}, ensure_ascii=False), 1)
                            + "</body>", 1)


# ---- window (Tkinter): the switch in 570 _qs_list, a click into the picture, the frame as four lines over the picture ------------
def kas_window_go(app):
    """the window: running -> off; else «click into the picture» (a second press = cancel)"""
    if KAS["on"]:
        kas_stop("Camera assistant off", "window")
        kas_window_tick(app)
        return
    if getattr(app, "_kas_pick", False):
        app._kas_pick = False
        kas_window_tick(app)
        return
    why = kas_busy_reason()
    if why:
        messagebox.showinfo("MoveEye", tr("Camera assistant") + ": " + tr(why))
        return
    app._kas_pick = True
    v = getattr(app, "video", None)
    if v is not None and getattr(app, "_kas_bound", None) is not v:
        app._kas_bound = v
        v.bind("<ButtonPress-1>", lambda e: kas_window_click(app, e), add="+")
    try:
        app._status("🎥 " + tr("Tap the person or the thing in the live picture"))
    except Exception:
        pass
    kas_window_tick(app)


def kas_window_geo(app):
    """the shown picture in the label (it centres the picture): (x0, y0, w, h) in label pixels, or None"""
    v = getattr(app, "video", None)
    fr = getattr(getattr(app, "watch", None), "frame_out", None)
    if v is None or fr is None:
        return None
    try:
        lw, lh = max(160, v.winfo_width()), max(90, v.winfo_height())
    except Exception:
        return None
    fh, fw = fr.shape[:2]
    k = min(lw / float(fw), lh / float(fh))
    w, h = fw * k, fh * k
    return ((lw - w) / 2.0, (lh - h) / 2.0, w, h)


def kas_window_click(app, e):
    if not (getattr(app, "_kas_pick", False) or KAS["on"]):
        return
    g_ = kas_window_geo(app)
    if not g_:
        return
    x, y = (e.x - g_[0]) / g_[2], (e.y - g_[1]) / g_[3]
    if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
        return
    ok, err = kas_start(x, y, "window", True)
    if not ok:
        messagebox.showinfo("MoveEye", tr("Camera assistant") + ": " + tr(err))
        return
    app._kas_pick = False
    kas_window_tick(app)


def kas_window_tick(app):
    """the frame over the picture: four thin lines (placed over the label - the picture itself stays as it is) + a label"""
    v = getattr(app, "video", None)
    ln = getattr(app, "_kas_lines", None)
    act = bool(KAS["on"] or getattr(app, "_kas_pick", False))
    try:
        alive = v is not None and v.winfo_exists()
    except Exception:
        alive = False
    if ln and (not alive or ln["v"] is not v):
        for w in ln["w"]:
            try:
                w.destroy()
            except Exception:
                pass
        ln = app._kas_lines = None
    if not alive:
        return
    if ln is None:
        if not act:
            return
        ws = [tk.Frame(v, bg="#3fb950", height=3, width=3) for _i in range(4)]
        lab = tk.Label(v, text="", bg="#000", fg="#fff", font=("DejaVu Sans", 10))
        ln = app._kas_lines = {"v": v, "w": ws + [lab], "lines": ws, "lab": lab}
    g_ = kas_window_geo(app)
    box = KAS.get("box") if KAS["on"] else None
    col = {"lost": "#d29922", "search": "#2f81f7"}.get(KAS.get("state"), "#3fb950")
    if not act or not g_:
        for w in ln["w"]:
            w.place_forget()
    else:
        st = kas_state()
        ln["lab"].configure(text="🎥 " + (st["label"] if KAS["on"] else tr("Tap the person or the thing in the live picture")))
        ln["lab"].place(x=int(g_[0]) + 6, y=int(g_[1]) + 6)
        if box:
            x0, y0 = g_[0] + box[0] * g_[2], g_[1] + box[1] * g_[3]
            bw, bh = max(4, box[2] * g_[2]), max(4, box[3] * g_[3])
            for w, (x, y, ww, hh) in zip(ln["lines"], ((x0, y0, bw, 3), (x0, y0 + bh - 3, bw, 3), (x0, y0, 3, bh), (x0 + bw - 3, y0, 3, bh))):
                w.configure(bg=col)
                w.place(x=int(x), y=int(y), width=int(ww), height=int(hh))
        else:
            for w in ln["lines"]:
                w.place_forget()
    if act and not getattr(app, "_kas_tick_due", False):
        try:
            app._kas_tick_due = True
            app.root.after(150, lambda: (setattr(app, "_kas_tick_due", False), kas_window_tick(app)))
        except Exception:
            app._kas_tick_due = False


def kas_window_on(app):
    """the switch is lit while it picks or follows; started from the web page, the window shows the frame too"""
    act = bool(KAS["on"] or getattr(app, "_kas_pick", False))
    if act and not getattr(app, "_kas_tick_due", False):
        kas_window_tick(app)
    return act


# ---- manual (HELP_PAGE de / en, HELP_X fr / it / rm): section «Die Live-Seite» -------------------------------------------------
HELP_KAS = {
    "de": '<p id="kas-help"><b>🎥 Kamera-Assistent:</b> der Schnellschalter 🎥 gleich nach 🎯 Folgen (auch im Fenster). Antippen, dann im '
          'Live-Bild auf eine Person oder einen Gegenstand tippen: ein Rahmen zeigt das Ziel, der Kopf folgt ihm sanft (langsam, ohne Rucke – '
          'zum Filmen, z. B. um dich selbst zu markieren). Eine Person erkennt MoveEye wieder an Position, Grösse und Kleiderfarbe – kommt '
          'eine zweite Person ins Bild, bleibt das Ziel bei der gewählten. Ein Gegenstand wird über das Bild verfolgt. Ist das Ziel weg, '
          'wartet der Kopf 5 s, sucht dann im ganzen Bild und gibt nach 20 s auf (Hinweis). Nochmals auf 🎥 tippen = aus; ein neuer Tipp ins '
          'Bild wählt ein neues Ziel. Folgen und Patrouille pausieren so lange und laufen danach von selbst weiter. Ein Alarm geht immer vor: '
          'der Assistent hört sofort auf, der Kopf gehört dem Schutz. Nur in der Ansicht der Kopf-Kamera. <i>Einstellungen › Kamera / Servos › '
          '«Kamera-Assistent: mit dem Markieren aufnehmen»</i> (ab Werk aus) startet beim Markieren die Aufnahme; sie läuft so lange wie der '
          'Assistent (nicht nur 10 Min. wie ⏺) und endet mit ihm. Wird der Speicher knapp, stoppt die Aufnahme mit Hinweis – die Kamera folgt weiter. Wer den Kopf steuern darf, darf auch den Assistenten. Im Simulator gleich.</p>',
    "en": '<p id="kas-help"><b>🎥 Camera assistant:</b> the quick switch 🎥 right after 🎯 Follow (also in the window). Tap it, then tap a '
          'person or a thing in the live picture: a frame shows the target and the head follows it gently (slowly, without jerks – for filming, '
          'e.g. to mark yourself). A person is recognised again by place, size and the colour of the clothes – a second person coming in does '
          'not take over. A thing is followed by the picture. When the target is gone the head waits 5 s, then searches the whole picture and '
          'gives up after 20 s (with a note). Tap 🎥 again = off; a new tap into the picture picks a new target. Following and patrol pause '
          'meanwhile and go on by themselves afterwards. An alarm always comes first: the assistant stops at once, the head belongs to the '
          'protection. Only in the view of the head camera. <i>Settings › Camera / Servos › «Camera assistant: record with the marking»</i> '
          '(off by default) starts the recording when you mark; it runs as long as the assistant (not only 10 min like ⏺) and ends with it. When the storage gets low, the recording stops with a note – the camera keeps following. Whoever may steer the '
          'head may use the assistant. The same in the simulator.</p>',
    "fr": '<p id="kas-help"><b>🎥 Assistant caméra :</b> l’interrupteur rapide 🎥 juste après 🎯 Suivre (aussi dans la fenêtre). Touchez-le, '
          'puis touchez une personne ou un objet dans l’image en direct : un cadre montre la cible et la tête la suit doucement (lentement, '
          'sans à-coups – pour filmer, p. ex. vous-même). Une personne est reconnue par sa position, sa taille et la couleur de ses vêtements – '
          'une deuxième personne ne prend pas la place. Un objet est suivi par l’image. Si la cible disparaît, la tête attend 5 s, cherche '
          'ensuite dans toute l’image et abandonne après 20 s (avec un message). Toucher 🎥 à nouveau = arrêt ; un nouveau toucher dans l’image '
          'choisit une nouvelle cible. Le suivi et la patrouille font une pause et reprennent ensuite d’eux-mêmes. Une alarme passe toujours '
          'avant : l’assistant s’arrête aussitôt, la tête appartient à la protection. Seulement dans la vue de la caméra de tête. '
          '<i>Paramètres › Caméra / Servos › « Assistant caméra : enregistrer dès le marquage »</i> (désactivé par défaut) démarre '
          'l’enregistrement au marquage ; il dure aussi longtemps que l’assistant (pas seulement 10 min comme ⏺) et s’arrête avec lui. '
          'Si la mémoire devient insuffisante, l’enregistrement s’arrête avec un message – la caméra continue de suivre. Même chose dans le simulateur.</p>',
    "it": '<p id="kas-help"><b>🎥 Assistente camera:</b> l’interruttore rapido 🎥 subito dopo 🎯 Segui (anche nella finestra). Toccalo, poi '
          'tocca una persona o un oggetto nell’immagine dal vivo: una cornice mostra l’obiettivo e la testa lo segue dolcemente (lentamente, '
          'senza scatti – per filmare, p. es. te stesso). Una persona viene riconosciuta da posizione, grandezza e colore dei vestiti – una '
          'seconda persona non prende il suo posto. Un oggetto viene seguito tramite l’immagine. Se l’obiettivo sparisce, la testa attende 5 s, '
          'poi cerca in tutta l’immagine e rinuncia dopo 20 s (con un avviso). Toccare 🎥 di nuovo = spento; un nuovo tocco nell’immagine sceglie '
          'un nuovo obiettivo. Inseguimento e pattuglia fanno una pausa e poi riprendono da soli. Un allarme ha sempre la precedenza: '
          'l’assistente si ferma subito, la testa appartiene alla protezione. Solo nella vista della camera della testa. <i>Impostazioni › '
          'Camera / Servi › «Assistente camera: registra dalla marcatura»</i> (spento di fabbrica) avvia la registrazione alla marcatura; dura quanto '
          'l’assistente (non solo 10 min come ⏺) e si ferma con lui. Se la memoria scarseggia, la registrazione si ferma con un avviso – la camera continua a seguire. Lo stesso nel simulatore.</p>',
    "rm": '<p id="kas-help"><b>🎥 Assistent da camera:</b> il commutatur svelt 🎥 directamain suenter 🎯 Suandar (er en la fanestra). Tutgar, '
          'lura tutgar ina persuna u in object en il maletg live: in rom mussa la mira ed il chau la suonda plaun (senza stratgas – per '
          'filmar, p. ex. tai sez). Ina persuna vegn renconuschida tenor posiziun, grondezza e colur da la vestgadira – ina segunda persuna na '
          'prenda betg la plazza. In object vegn suandà tras il maletg. Sche la mira è davent, spetga il chau 5 s, tschertga lura en l’entir '
          'maletg e renunzia suenter 20 s (cun in avis). Anc ina giada 🎥 = deactivà; in nov tip en il maletg tscherna ina nova mira. Suandar '
          'e patruglia fan pausa e cuntinueschan lura da sasez. In alarm ha adina la precedenza: l’assistent smetta immediatamain, il chau '
          'tutga a la protecziun. Mo en la vista da la camera dal chau. <i>Parameters › Camera / Servos › «Assistent da camera: registrar cun '
          'marcar»</i> (deactivà da fabrica) cumenza la registraziun cun marcar; ella dura uschè ditg sco l’assistent (betg mo 10 min sco ⏺) e finescha cun el. '
          'Sche la memoria daventa stretga, sa ferma la registraziun cun in avis – la camera suonda vinavant. Il '
          'medem en il simulatur.</p>',
}


def _help_kas(doc, lang):
    if 'id="kas-help"' in doc:
        return doc
    i = doc.find('<section id="live"')
    if i < 0:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_KAS[lang] + doc[j:] if j >= 0 else doc


_hp_en_kas = HELP_PAGE.find('<div lang="en">')
if _hp_en_kas > 0:
    HELP_PAGE = _help_kas(HELP_PAGE[:_hp_en_kas], "de") + _help_kas(HELP_PAGE[_hp_en_kas:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_kas(HELP_X[_L], _L)


# ---- self-test -----------------------------------------------------------------------------------------------------------------
def kas_selftest():
    keep = {k: CFG.get(k) for k in ("pan", "tilt")}
    keep_t = dict(KAS_TEST)
    try:
        # the head: right / below -> pan up / tilt down, nothing inside the dead zone, never faster than allowed
        h = KasHead()
        dp = [h.step((0.3, 0.0), 0.1, 66.0, 41.0)[0] for _i in range(30)]
        assert all(x >= 0 for x in dp) and dp[-1] > 0 and max(dp) <= KAS_VMAX[0] * 0.1 + 1e-6, "pan right, limited"
        assert all(b - a <= KAS_AMAX[0] * 0.1 * 0.1 + 1e-6 for a, b in zip(dp, dp[1:])), "smooth start"
        h = KasHead()
        assert h.step((0.0, 0.3), 0.1, 66.0, 41.0)[1] < 0, "target below -> tilt down"
        h = KasHead()
        assert h.step((0.04, -0.03), 0.1, 66.0, 41.0) == (0.0, 0.0), "dead zone"
        # a thing in a synthetic picture: picked by the tap, followed while it moves
        KAS_TEST.update(scene="object", speed=1.0)
        v, p, c = kas_test_view(50.0, 50.0, 0.0)
        f = KasFollow.pick(v, c[0], c[1], p, 0.0)
        assert f.kind == "thing", "a tap beside persons = a thing"
        if f.tname:
            for k in range(1, 8):
                v, p, c = kas_test_view(50.0, 50.0, k * 0.1)
                b, st = f.step(v, p, k * 0.1)
            assert b is not None and st == "follow" and abs(_kas_c(b)[0] - c[0]) < 0.06, f"thing followed ({b}, {c})"
        # a person: picked, kept when a second one comes in
        KAS_TEST.update(scene="persons2")
        v, p, c = kas_test_view(50.0, 50.0, 0.0)
        f = KasFollow.pick(v, c[0], c[1] + 0.05, p, 0.0)
        assert f.kind == "person" and f.tid == 1, "a tap on a person = the person"
        # the 5 s / 20 s logic with a set clock
        assert f.state(0.0) == "follow" and f.state(4.0) == "lost" and f.state(6.0) == "search" and f.state(20.5) == "gaveup", "5 / 20 s"
        # rights
        assert _ra_639zzzzzzzzzzzzzi("kid", "/api/kassist", "POST", {}) is False and _ra_639zzzzzzzzzzzzzi("family", "/api/kassist", "POST", {}) is True
        assert _ra_639zzzzzzzzzzzzzi("view", "/api/kassist", "GET", {}) is False and _ra_639zzzzzzzzzzzzzi("kid", "/x", "GET", {}) is ROLE_NEXT
        assert _ra_639zzzzzzzzzzzzzi("family", "/api/kassist/test", "POST", {}) is False, "test route only for the administrator"
        assert all(k in DE for k in _HX_KAS) and all(TRX.get(L_, {}).get("Camera assistant") for L_ in ("fr", "it", "rm")), "texts"
        assert 'id: "kassist"' in WEB_PAGE and 'id="kas-help"' in HELP_PAGE and any(t_[1] == "kassist_rec" for t_ in TOGGLES), "page, manual, switch"
        assert CFG.get("kassist_rec") in (False, True) and DEFAULTS.get("kassist_rec") is False, "record: off by default"
        # owner 20.12.2026: the recording of the assistant runs as long as it does; storage almost full -> it stops, following goes on
        kq, kk = dict(QUICK), {k: KAS.get(k) for k in ("on", "rec_mine", "rec_chk", "msg", "msg_t")}
        try:
            t0 = time.time()
            KAS.update(on=True, rec_mine=True, rec_chk=0.0); QUICK["rec_until"] = t0 + 600; KAS_TEST["free_mb"] = 5000.0
            for k in range(0, 1500, 30):                     # 25 min with a set clock
                kas_rec_keep(t0 + k)
            assert KAS["rec_mine"] and QUICK["rec_until"] > t0 + 1470, "longer than 10 min"
            KAS_TEST["free_mb"] = 100.0
            kas_rec_keep(t0 + 1500)
            assert not KAS["rec_mine"] and QUICK["rec_until"] == 0.0 and KAS["on"], "storage low: recording stops, following goes on"
        finally:
            QUICK.clear(); QUICK.update(kq); KAS.update(kk)
    finally:
        KAS_TEST.clear(); KAS_TEST.update(keep_t)
        CFG.update(keep)
    return "head direction / smoothing / dead zone, thing + person, 5 / 20 s, rights, texts, recording as long as the assistant"


SELFTEST_EXTRA.append(("Camera assistant «🎥 Kamera-Assistent» (639zzzzzzzzzzzzzi)", kas_selftest))
