#@ MoveEye – Teil 639zzzzzzzzzzzzzzf: «🎒 Folge mir» (Besitzer 21.12.2026, Grill-me 22:54–23:00, Codewort 23:00) – MoveEye erkennt dich (im Live-Bild antippen oder Markier-Karte zeigen), merkt sich deine Spur und lässt den Rover (Mover oder Quad) genau deiner Spur nach im eingestellten Abstand hinter dir herfahren: Transportfahrzeug für Gepäck und Ausrüstung. Anhalten + Push + Ton bei Verlust / Hindernis / zu steil / zu schwer, der Kopf sucht dich, Tempo begrenzt (ab Werk nie schneller als Schritttempo), Warnung über 15 m, keine Alarme während der Fahrt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, web, push, fenster, simulator, programm
#@ Einstieg: FmKern (Spur merken und ihr folgen, ohne Hardware – der Test fährt damit), fm_block() (nur Simulation mit Fahrzeug; Not-Aus / Störung / Transport), fm_start() / fm_stop() / fm_pause() / fm_resume() / fm_select() / fm_state(), _fm_frame() (ERK_FRAME_HOOKS, 415),
#@   _fm_loop() (10 × pro Sekunde: Lage, Sensoren, Befehl an mover_drive(v, w, "follow")), fm_tracks() / fm_cmd() (m/s + rad/s -> Ketten / Stick), fm_sim_state() (Zustand «follow» an den Simulator, 290),
#@   fm_qr() (QR-Karte «M», 639zzp), fm_card_flip() (Markier-Karte umdrehen = Stopp, 639zzzzm), _639zzzzzzzzzzzzzzf_routes() (ROUTE_HOOKS: /folge, /api/folge GET / POST), _ra_639zzzzzzzzzzzzzzf (ROLE_HOOKS: Recht «head»),
#@   _pf_fm() (PAGE_FILTERS), fm_tk_open() (TK_MORE_PAGES), Hooks ARM_PAUSE_HOOKS (130) / KOPF_CLAIM_HOOKS / KOPF_BLOCK_HOOKS (162) / MOVER_HAND_HOOKS (070: Hand-Fahrt pausiert)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/folge_mir_test.py, werkzeuge/folge_mir_sim_test.py, werkzeuge/folge_mir_test.gd, fm_selftest
#@ Entscheide: (Besitzer 21.12.2026, Grill-me, Codewort) Erkennung: Antippen im Live-Bild + Markier-Karte · Abstand einstellbar 2–6 m, ab Werk 3 m ·
#@   Verloren / Hindernis: Anhalten + Push, Kopf sucht dich, Tempo begrenzt, Ton bei Halt · Fahrzeug: Mover und Quad wählbar · Last über 40 kg
#@   (heutiger Motortreiber zu schwach; im Simulator gerechnet) · Start / Stopp: Knopf im Handy, QR- oder Markier-Karte · genau deiner Spur nach ·
#@   du stehst: im Abstand warten · Hindernisse: Kamera vorne, Abstandssensoren, Neigung und Kippen · andere Leute: wählbar, ab Werk langsam
#@   weiterfahren · Software + Simulator, Hardware später · Nacht: IR-Licht und Wärmebild · Akku: Warnung aufs Handy · Wachen: nein, nur folgen ·
#@   Kurve: deiner Spur weiter folgen, höchstens ca. 20 m, sonst Halt + Push · zu weit: einstellbar, ab Werk 15 m
#@   Prüfung 22.12.2026 (im Zweifel hält er, das Fahrzeug trägt über 40 kg): R1 Start nur in der Simulation mit gemeldetem Mover (kein Schalter
#@   daran vorbei) · R2 Not-Aus / Störung / Transportmodus beenden ganz, nach «Freigeben» nur ein neuer Start · G1 kein Bild / Fehler im
#@   Bild-Haken = Halt · G2 kaputte oder fehlende Sensorwerte = Halt · G3 verloren: nie näher als der Abstand an den letzten Ort · G4 nach
#@   «verloren» niemand still übernommen (3 m + Kleidung, nachts nie) · G5 Schutz danach mit Countdown · G7 Hand-Fahrt pausiert bis «Weiter» ·
#@   G8 Quad gesperrt, bis angebunden · G9 eine Sperre im Kern · Tempo: der Simulator nimmt fm_vmax, solange «Folge mir» fährt
# ----------------------------------------------------------------------------
# Wie es geht (Kurzfassung, Einzelheiten in der Anleitung «🎒 Folge mir»):
#   * Ziel: im Live-Bild auf /folge die Person antippen (oder: Markier-Karte zeigen – wer sie hält, ist das Ziel; ohne Wahl die nächste
#     Person). Jedes Bild (415 erk_frame -> ERK_FRAME_HOOKS) gibt Richtung (Kopfwinkel + Lage im Bild) und Abstand (Grösse der Person,
#     415 person_dist_m) – zusammen mit der Lage des Rovers (Simulator: mover_pose; echt: gerechnet aus den Ketten) wird daraus ein Punkt
#     in der Welt. Die Punkte sind die Spur (alle FM_STEP_M ein Punkt).
#   * Fahren (FmKern.step): der Rover fährt der Spur nach (nie quer über eine Kurve), der Abstand ist der Weg entlang der Spur; ist er
#     kleiner als eingestellt, wartet der Rover. Tempo nie über fm_vmax (ab Werk und höchstens Schritttempo 1,4 m/s), steil langsamer,
#     Hindernis nah langsamer, andere Leute (ab Werk) halbes Tempo.
#   * Halt (+ Push, + Ton): Hindernis näher als FM_OBST_STOP, zu steil / kippt, Motor zu schwach (Simulator: Last), verloren und die Spur
#     zu Ende oder schon FM_TRAIL_LOST_M gefahren. Verloren = FM_LOST_S nicht gesehen: der Rover fährt langsam weiter deiner Spur nach –
#     höchstens bis auf den Abstand an deinen letzten Ort –, der Kopf sucht dich (schwenkt um die letzte Richtung). Wieder aufgenommen
#     wirst du nur nahe an diesem Ort (FM_REACQ_M) und in deiner Kleidung, nachts nie von selbst: sonst neu antippen / Karte zeigen.
#   * Sicherheit: der Totmann des Movers bleibt (070: ohne Befehl 0,6 s = Stopp) – stirbt diese Schleife, hält der Rover. Not-Aus,
#     Störung und Transportmodus beenden «Folge mir» ganz. Kein Bild, kaputte Sensorwerte = Halt. Von Hand fahren = Pause bis «Weiter».
#     Nur in der Simulation (fm_block): am echten Rover fehlen Abstandssensoren und Wegmessung («Hardware später»).
#     Während «Folge mir» pausiert der Schutz (keine Alarme, Entscheid «Wachen: Nein, nur folgen»).
#   * Fahrzeug Mover / Quad: dieselben Fahrbefehle (v, w). Mover = die Ketten über mover_drive; der Simulator bekommt dazu «follow»
#     {on, vehicle, v, w, st} im Zustand (290) – der Quad des Roboter-Labors fährt damit, sobald er angebunden ist (main.gd quad_hook).
# ----------------------------------------------------------------------------
# Der Programmtext dieses Teils steht in EINEM Literal (wie 639zzzzm): werkzeuge/bauen.py legt es in die Zusatz-ZIP, beim Start läuft es
# hier an seinem Platz (zd_exec). Ohne ZIP gibt es «Folge mir» nicht – es gehört nicht zu Start, Schutz, Alarm, Update oder Reparatur;
# die Haken in 130 / 162 / 290 / 415 / 639zzp / 639zzzzm fragen nur, ob es da ist.

FM_PY = r'''FM_SECTION = "Mover"
FM_DEF = {"fm_dist": 3.0, "fm_warn": 15, "fm_vmax": 1.4, "fm_others": "slow", "fm_vehicle": "mover", "fm_night": True, "fm_card": True}
for _k, _v in FM_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
    FACTORY_CFG.setdefault(_k, _v)
FM_VMAX_MAX = 1.4          # m/s: Schritttempo (5 km/h) - the owner: «nie schneller als Schritttempo ab Werk» (the slider ends here)
FM_LOST_S = 1.5            # s not seen = lost: drive on along the trail, the head searches
FM_TRAIL_LOST_M = 20.0     # m at most along the trail while lost (owner: «höchstens ca. 20 m, sonst Halt + Push»)
FM_LOST_SPEED = 0.6        # × fm_vmax while lost («Tempo begrenzt»)
FM_STEP_M = 0.35           # a trail point every … m
FM_LOOK_M = 1.2            # pure pursuit: aim at the point this far ahead on the trail
FM_JUMP_M = 3.0            # a seen position this far from where you should be = someone else (ignored)
FM_STEEP_SLOW, FM_STEEP_STOP, FM_ROLL_STOP = 12.0, 22.0, 18.0   # degrees: half speed / halt (nose) / halt (side)
FM_OBST_STOP, FM_OBST_SLOW, FM_OBST_FREE = 0.7, 1.6, 1.0        # m free ahead: halt / half speed / free again
FM_OTHER_M = 6.0           # other persons nearer than this count as «other people»
FM_WMAX = 1.2              # rad/s at most
FM_VEH = {"mover": {"full": 0.8, "track": 0.74}, "quad": {"full": 1.0, "track": 0.6}}   # m/s at full track, m between the wheels (if the vehicle does not say)
FM_REACQ_M = 3.0           # after «lost» a person is taken again only this near to your last place (Prüfung G4; before: up to 12 m)
FM_LOST_WAIT_S = 8.0       # lost and already at the distance to your last place: stand this long (the head searches), then halt + push
FM_CAM_S = 1.0             # no picture / no obstacle check of the camera for this long = halt (Prüfung G1)
FM_POSE_S = 1.5            # no fresh place + sensors of the simulator for this long = halt (Prüfung G2)
FM_GONE_S = 10.0           # the simulator or its vehicle gone for this long = «Folge mir» ends
FM_SIG_MAX = 0.45          # clothes: Bhattacharyya distance of two colour histograms up to this = the same person
FM_PUSH_GAP_S = 30.0       # the same halt reason pushes at most this often
FM_SIM_ONLY = "Follow me is only in the simulator for now - the real rover has no distance sensors and no odometry yet"
FM_QUAD_TEXT = "Quad: follows with the Quad in the robot lab - it is not connected yet"
FM_HALT_TEXT = {"lost": "I lost you - stopped. Tap on yourself again or show the card", "obstacle": "Obstacle ahead - stopped",
                "steep": "Too steep - stopped", "tilt": "Tilting to the side - stopped", "stall": "Too heavy for this slope - stopped",
                "others": "Other people - waiting", "camera": "No camera picture - stopped",
                "sensor": "Sensor values missing or faulty - stopped",
                "unsure": "I am not sure it is you - stopped. Tap on yourself again or show the card"}
FM_SELF_CLEAR = ("tilt", "steep", "stall", "obstacle", "sensor", "camera", "unsure")   # these halts end by themselves when the reason is gone


def _fm_ang(a):
    """an angle in radians to -pi … pi"""
    return (a + math.pi) % (2.0 * math.pi) - math.pi


class FmKern:
    """«Folge mir» without hardware: remember your trail and follow it. pose = (x, y, yaw°) with x = right, y = forward of the start,
    yaw + = turned right; obs = (bearing° relative to the rover, + = right; distance m) or None; sens = {obst [l, m, r], pitch, roll,
    stall, cam (free metres the camera sees)}. step() -> (v m/s, w rad/s, + = turn right); self.events: what happened
    ([{"k": halt | resume | lost | found | far, "why"}]). Im Zweifel hält er (Prüfung 22.12.2026): a sensor value that is no finite,
    plausible number halts («sensor» / a distance sensor counts as 0 m), never «free»; strict (the running mode): a missing
    field halts too. hold(why, t): a halt from outside (no picture, no place, not sure who you are). One lock for reset / step / hold."""

    def __init__(self, dist=3.0, warn=15.0, vmax=1.4, others="slow", strict=False):
        self.dist, self.warn, self.vmax, self.others = float(dist), float(warn), min(FM_VMAX_MAX, float(vmax)), str(others)
        self.strict = bool(strict)
        self.lock = threading.RLock()   # Prüfung G9: reset() (tap, camera / web thread) never in the middle of step() (drive thread)
        self.reset()

    def reset(self):
        with self.lock:
            self._reset()

    def hold(self, why, t):
        """halt from outside (camera without a picture, no place of the rover, not sure who you are) -> (0, 0)"""
        with self.lock:
            self.clear_t = None
            self._halt(why, t)
            self.v = self.w = 0.0
            return 0.0, 0.0

    def step(self, t, pose, obs=None, sens=None, others=0, sure=False):
        """sure: the observation is you for certain (you hold the marker card) - no «someone else» check"""
        with self.lock:
            return self._step(t, pose, obs, sens, others, sure)

    def _reset(self):
        self.trail = []                 # [(x, y)] of your trail, oldest first (the passed points are dropped)
        self.tgt = None                 # where you are (world), last seen
        self.tgt_t = None               # time last seen
        self.spd = 0.0                  # your speed (m/s, smoothed)
        self.state, self.why = "search", ""
        self.lost_odo = None            # odometer when lost
        self.odo, self.last_p = 0.0, None
        self.far_warned = False
        self.clear_t = None
        self.events = []
        self.v = self.w = 0.0
        self.gap = None                 # distance along the trail (m)
        self.dist_now = None            # straight distance (m)
        self.halt_t = None

    # ---- geometry ---------------------------------------------------------------------------------------------------------------
    @staticmethod
    def world(pose, obs):
        x, y, yaw = pose[0], pose[1], math.radians(pose[2])
        b, d = math.radians(obs[0]), float(obs[1])
        return (x + d * math.sin(yaw + b), y + d * math.cos(yaw + b))

    def path(self, P):
        """the points still to drive: the trail, then you"""
        pts = list(self.trail)
        if self.tgt is not None and (not pts or math.dist(pts[-1], self.tgt) > 0.05):
            pts.append(self.tgt)
        return pts

    def _prune(self, P):
        while self.trail:
            a = self.trail[0]
            if math.dist(a, P) < 0.6:
                self.trail.pop(0); continue
            if len(self.trail) > 1:
                b = self.trail[1]
                if (b[0] - a[0]) * (P[0] - a[0]) + (b[1] - a[1]) * (P[1] - a[1]) > 0 and math.dist(a, P) < 2.0:
                    self.trail.pop(0); continue        # the rover is already beyond this point (along the trail)
            break

    @staticmethod
    def _length(P, pts):
        L, q = 0.0, P
        for p in pts:
            L += math.dist(q, p); q = p
        return L

    @staticmethod
    def _ahead(P, pts, look):
        """the point look metres along the path from P"""
        q, left = P, look
        for p in pts:
            s = math.dist(q, p)
            if s >= left and s > 1e-6:
                k = left / s
                return (q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k)
            left -= s; q = p
        return q

    def _ev(self, k, why=""):
        self.events.append({"k": k, "why": why})

    def _halt(self, why, t):
        if self.state != "halt" or self.why != why:
            self.state, self.why, self.halt_t = "halt", why, t
            self._ev("halt", why)

    # ---- one step ---------------------------------------------------------------------------------------------------------------
    def _step(self, t, pose, obs=None, sens=None, others=0, sure=False):
        sens = sens or {}
        P = (float(pose[0]), float(pose[1]))
        yaw = math.radians(float(pose[2]))
        if self.last_p is not None:
            self.odo += math.dist(P, self.last_p)
        self.last_p = P
        was = self.state
        # 1. you: seen -> a point of the trail (someone too far from where you should be is someone else)
        seen = False
        if obs is not None and obs[1] is not None and 0.3 < float(obs[1]) < 80.0:
            q = self.world(pose, obs)
            ok = True
            if not sure and self.tgt is not None and self.tgt_t is not None:
                gone = max(0.0, t - self.tgt_t)             # Prüfung G4: after «lost» only near your last place (before: + 2 m every second, without end)
                allow = FM_REACQ_M if gone > FM_LOST_S else FM_JUMP_M + 2.0 * gone
                ok = math.dist(q, self.tgt) <= allow
            if ok:
                seen = True
                if self.tgt is not None and self.tgt_t is not None and t > self.tgt_t:
                    sp = math.dist(q, self.tgt) / max(0.05, t - self.tgt_t)
                    self.spd = self.spd * 0.8 + min(3.0, sp) * 0.2
                    q = (self.tgt[0] * 0.35 + q[0] * 0.65, self.tgt[1] * 0.35 + q[1] * 0.65)   # smooth the jumps of the estimate
                self.tgt, self.tgt_t = q, t
                if not self.trail or math.dist(self.trail[-1], q) >= FM_STEP_M:
                    if not self.trail and math.dist(P, q) > 0.8:
                        self.trail.append(P)                  # the first point: where the rover stands (straight to you)
                    self.trail.append(q)
                    if len(self.trail) > 2000:
                        del self.trail[0]
        lost = self.tgt is not None and (self.tgt_t is None or t - self.tgt_t > FM_LOST_S)
        if seen and self.lost_odo is not None:
            self.lost_odo = None
            self._ev("found")
            if self.state == "halt" and self.why == "lost":
                self.state, self.why = "follow", ""
                self._ev("resume", "lost")
        if lost and self.lost_odo is None:
            self.lost_odo = self.odo
            self._ev("lost")
        self._prune(P)
        pts = self.path(P)
        self.gap = self._length(P, pts) if pts else None
        self.dist_now = math.dist(P, self.tgt) if self.tgt is not None else None
        if self.tgt is None:
            self.state, self.why = "search", ""
            self.v = self.w = 0.0
            return 0.0, 0.0
        # 2. too far: one warning (again after coming closer)
        if self.dist_now is not None and self.dist_now > self.warn and not self.far_warned:
            self.far_warned = True
            self._ev("far", str(round(self.dist_now)))
        elif self.dist_now is not None and self.dist_now < self.warn - 2.0:
            self.far_warned = False
        # 3. safety first: tilt, steep, too heavy, obstacle, broken sensors (each halts; they clear by themselves).
        #    Prüfung G2: a value that is no finite, plausible number never counts as «free»
        bad = False

        def num(k, lim):
            nonlocal bad
            x = sens.get(k)
            if x is None:
                bad = bad or self.strict
                return 0.0
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or abs(x) > lim:
                bad = True
                return 0.0
            return abs(float(x))

        pitch, roll = num("pitch", 90.0), num("roll", 90.0)
        raw = sens.get("obst")
        if raw is None:
            bad = bad or self.strict
            raw = []
        elif not isinstance(raw, (list, tuple)) or (self.strict and len(raw) < 3):
            bad = True
            raw = []
        ob = []
        for x in list(raw) + ([sens["cam"]] if sens.get("cam") is not None else []):
            fine = not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x) and x >= 0.0
            ob.append(float(x) if fine else 0.0)            # a broken distance sensor = something right in front of it
        obmin = min(ob) if ob else 9.9
        stall = sens.get("stall")
        if stall is None:
            bad = bad or self.strict
        elif not isinstance(stall, (bool, int)):
            bad, stall = True, False
        stop = ""
        if roll > FM_ROLL_STOP:
            stop = "tilt"
        elif pitch > FM_STEEP_STOP:
            stop = "steep"
        elif stall:
            stop = "stall"
        elif obmin < FM_OBST_STOP:
            stop = "obstacle"
        elif bad:
            stop = "sensor"
        if stop:
            self.clear_t = None
            self._halt(stop, t)
            self.v = self.w = 0.0
            return 0.0, 0.0
        if self.state == "halt" and self.why in FM_SELF_CLEAR:
            if self.why == "obstacle" and obmin < FM_OBST_FREE:   # wait until it is really free (no flapping)
                self.v = self.w = 0.0
                return 0.0, 0.0
            if self.clear_t is None:
                self.clear_t = t
            if t - self.clear_t < 1.0:
                self.v = self.w = 0.0
                return 0.0, 0.0
            self._ev("resume", self.why)
            self.state, self.why = "follow", ""
        self.clear_t = None
        # 4. lost: on along the trail (at most FM_TRAIL_LOST_M, slower) - but never nearer to your last known place than the
        #    distance (Prüfung G3; before: up to 0.8 m). There it stands, the head searches; not found = halt + push
        vmax = self.vmax
        want = self.dist
        at_dist = (self.gap is not None and self.gap <= want + 0.15) or (self.dist_now is not None and self.dist_now <= want)
        if lost:
            if self.lost_odo is not None and self.odo - self.lost_odo > FM_TRAIL_LOST_M:   # Prüfung G6: «is not None» (0.0 is a place too)
                self._halt("lost", t)
            elif at_dist and (self.tgt_t is None or t - self.tgt_t > FM_LOST_S + FM_LOST_WAIT_S):
                self._halt("lost", t)                        # at the distance to your last place and still not seen
            if self.state == "halt":
                self.v = self.w = 0.0
                return 0.0, 0.0
            self.state, self.why = "lost", ""
            vmax *= FM_LOST_SPEED
        elif self.state in ("lost", "search") or (self.state == "halt" and self.why == "lost"):
            self.state, self.why = "follow", ""
        # 5. other people: as chosen (ab Werk: slowly on)
        if others and not lost:
            if self.others == "stop":
                self._halt("others", t)
                self.v = self.w = 0.0
                return 0.0, 0.0
            if self.others == "slow":
                vmax *= 0.5
        if self.state == "halt" and self.why == "others":
            self._ev("resume", "others")
            self.state, self.why = "follow", ""
        # 6. speed: keep the distance along the trail (+ your speed), never backwards, steep / obstacle near = slower
        e = (self.gap or 0.0) - want
        if e <= 0.15 or (lost and at_dist) or (not lost and self.dist_now is not None and self.dist_now < want * 0.6):
            v = 0.0
            if self.state == "follow":
                self.state = "wait"
        else:
            v = min(vmax, max(0.0, (self.spd if not lost else 0.0) + 0.8 * e))
            if self.state == "wait":
                self.state = "follow"
        if pitch > FM_STEEP_SLOW:
            v *= 0.5
        if obmin < FM_OBST_SLOW:
            v *= 0.5
        # 7. steering: aim at the point FM_LOOK_M ahead on the trail; a big angle: turn on the spot first
        w = 0.0
        if pts and v > 0.0:
            a = self._ahead(P, pts, FM_LOOK_M)
            if math.dist(a, P) > 0.05:
                err = _fm_ang(math.atan2(a[0] - P[0], a[1] - P[1]) - yaw)
                w = max(-FM_WMAX, min(FM_WMAX, 2.2 * err))
                v *= max(0.0, math.cos(err)) if abs(err) < math.radians(55) else 0.0
        self.v, self.w = round(v, 3), round(w, 3)
        if was != self.state and self.state in ("wait", "follow") and was == "search":
            self._ev("found")
        return self.v, self.w


def fm_tracks(v, w, full=0.8, track=0.74):
    """m/s + rad/s (+ = right) -> left / right track (-1 … 1) like the simulator turns them (main.gd _drive: om = (l - r) / track ×
    min(full, 2))"""
    full = max(0.05, float(full)); track = max(0.1, float(track))
    s = float(v) / full
    d = float(w) * track / (2.0 * min(full, 2.0))
    l, r = s + d, s - d
    m = max(1.0, abs(l), abs(r))
    return round(l / m, 3), round(r / m, 3)


def fm_cmd(v, w, full=0.8, track=0.74):
    """m/s + rad/s -> the stick of mover_drive (v forward, w right; 070 takes them unscaled for «follow»: the top speed is fm_vmax)"""
    l, r = fm_tracks(v, w, full, track)
    return (l + r) / 2.0, (l - r) / 2.0


# ---- the running mode ------------------------------------------------------------------------------------------------------------
FM = {"lock": threading.RLock(), "on": False, "by": "", "t0": 0.0, "kern": None, "tid": None, "tap": None, "obs": None, "obs_t": 0.0,
      "others": 0, "persons": [], "pw": 0, "ph": 0, "pose": None, "dr": [0.0, 0.0, 0.0, 0.0], "dr_t": 0.0, "state": "off", "why": "",
      "v": 0.0, "w": 0.0, "msg": "", "ir_was": None, "batt_warned": False, "seq": 0, "stop_t": 0.0, "src": "", "head_t": 0.0,
      "search_t": 0.0, "last_b": 0.0, "events": deque(maxlen=20), "veh_ok": False, "paused": False, "pause_by": "", "unsure_t": 0.0,
      "cam_err_t": 0.0, "cam_obst": None, "cam_obst_t": 0.0, "pt": 0.0, "sig": None, "grace_t": 0.0, "gone_t": 0.0, "push_t": {}}


def fm_active():
    return bool(FM["on"])


def fm_vehicle():
    """(name, {full, track}) of the chosen vehicle - the simulator tells its own speed and track width"""
    n = "quad" if CFG.get("fm_vehicle") == "quad" else "mover"
    d = dict(FM_VEH[n])
    p = SIM.get("mover_pose") if CFG.get("sim_on") and SIM.get("ok") else None
    if isinstance(p, dict):
        if _mover_num(p.get("vmax"), 50.0):
            d["full"] = max(0.1, float(p["vmax"]))
        if _mover_num(p.get("track"), 10.0):
            d["track"] = max(0.1, float(p["track"]))
    return n, d


def fm_block():
    """why «Folge mir» may not drive now -> (kind, English text); ("", "") = it may. Owner: «Software + Simulator, Hardware später»
    (Prüfung R1): only in the simulation, with a vehicle the simulator reports - a real rover has no distance sensors, no odometry
    and no known top speed. No switch goes round this. Every halt state of the device counts (Not-Aus, fault, transport mode)"""
    if CFG.get("servo_estop"):
        return "estop", "emergency stop"
    b = servo_blocked()
    if b == "transport":
        return "transport", "Transport mode"
    if b:
        return "fault", "the servo driver is locked or has a fault (needs «Release»)"
    if not CFG.get("sim_on"):
        return "real", FM_SIM_ONLY
    if CFG.get("mover_mode") == "off":
        return "off", "the mover is switched off (Settings › Mover)"
    if not SIM.get("ok"):
        return "nosim", "the simulator is not connected"
    if SIM.get("follower"):
        return "follower", "another MoveEye steers the simulator"
    if not SIM.get("mover"):
        return "nomover", "the vehicle of the simulator is off («Mover simulieren»)"
    if CFG.get("fm_vehicle") == "quad":                    # Prüfung G8: never the mover in its place
        p = SIM.get("mover_pose")
        if not (isinstance(p, dict) and p.get("quad") is True):
            return "quad", FM_QUAD_TEXT
    return "", ""


def fm_vehicle_ok():
    """can «Folge mir» drive now? -> (ok, English reason)"""
    kind, txt = fm_block()
    return not kind, txt


def _fm_pose(now):
    """(x, y, yaw°, odo) and the sensors. Simulation: its mover_pose - not fresh or without a place = (None, {}, "none"): «Folge mir»
    halts (Prüfung G2). Real (hardware later - fm_block lets no real rover start): counted from the tracks"""
    if CFG.get("sim_on"):
        p = SIM.get("mover_pose") if SIM.get("ok") and now - float(SIM.get("t") or 0) < FM_POSE_S else None
        if not isinstance(p, dict) or any(_mover_num(p.get(k)) is None for k in ("x", "y", "yaw")):
            return None, {}, "none"
        return (float(p["x"]), float(p["y"]), float(p["yaw"]), float(p.get("odo") or 0.0)), \
            {k: p.get(k) for k in ("obst", "pitch", "roll", "stall", "load_kg", "vmax", "track", "hand") if k in p}, "sim"
    dr = FM["dr"]
    dt = max(0.0, min(0.5, now - FM["dr_t"])) if FM["dr_t"] else 0.0
    FM["dr_t"] = now
    _n, veh = fm_vehicle()
    l, r = float(MOVER.get("l") or 0.0), float(MOVER.get("r") or 0.0)
    v = (l + r) / 2.0 * veh["full"]
    om = (l - r) / veh["track"] * min(veh["full"], 2.0)
    dr[2] += math.degrees(om * dt)
    dr[0] += v * dt * math.sin(math.radians(dr[2])); dr[1] += v * dt * math.cos(math.radians(dr[2])); dr[3] += abs(v) * dt
    return tuple(dr), {"pitch": _fm_tilt(time.time())}, "counted"


def _fm_pan_deg(pan_pct):
    return (float(pan_pct) - 50.0) / 50.0 * servo_half("pan")


def _fm_box_obs(box, pw, ph, d, pan_pct):
    """(bearing° relative to the rover, distance m) of a box in the picture: head angle + angle in the picture"""
    hf, _vf = cam_fov()
    cx = (box[0] + box[2] / 2.0) / float(pw)
    return _fm_pan_deg(pan_pct) + (cx - 0.5) * hf, d


def _fm_sig(small, box):
    """your clothes: the colours (hue × saturation) of the upper body in the picture -> a small histogram, or None"""
    try:
        x, y, w, h = [float(v) for v in box[:4]]
        roi = small[int(y + h * 0.2):int(y + h * 0.6), int(x + w * 0.25):int(x + w * 0.75)]
        if roi.ndim != 3 or roi.shape[0] < 4 or roi.shape[1] < 3:
            return None
        hist = cv2.calcHist([cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)], [0, 1], None, [12, 6], [0, 180, 0, 256])
        n = float(hist.sum())
        return (hist / n).astype(np.float32).ravel() if n > 0 else None
    except Exception:
        return None


def _fm_sig_ok(a, b):
    """the same clothes? (both known and alike - not known = no)"""
    if a is None or b is None:
        return False
    try:
        return float(cv2.compareHist(a, b, cv2.HISTCMP_BHATTACHARYYA)) <= FM_SIG_MAX
    except Exception:
        return False


def _fm_pick(cands, kern, pose, small=None):
    """which seen person is you. Seen without a gap: the chosen track (the track number changed: the one person at your place).
    After «lost» (Prüfung G4) nobody is taken over quietly: only the one person within FM_REACQ_M of your last place AND in your
    clothes (the colours remembered while you were followed), never in the dark - else nobody, the rover halts («tap again or
    show the card»). At the start without a choice: the nearest person"""
    if not cands:
        return None
    now = time.time()
    has = kern is not None and kern.tgt is not None
    lost = has and (kern.tgt_t is None or now - kern.tgt_t > FM_LOST_S)
    if FM["tid"] is not None and not lost:
        for c in cands:
            if c["id"] == FM["tid"]:
                return c
        if not has:
            return None                                    # you were chosen but are not in the picture: never take somebody else
    if has and pose is not None:
        near = [c for c in cands if math.dist(kern.world(pose, c["obs"]), kern.tgt) <= (FM_REACQ_M if lost else FM_JUMP_M)]
        if lost:
            sig = FM.get("sig")
            fit = [c for c in near if sig is not None and small is not None and not is_dark() and _fm_sig_ok(sig, _fm_sig(small, c["box"]))]
            if len(near) == 1 and len(fit) == 1:
                FM["tid"] = fit[0]["id"]
                return fit[0]
            if near:
                FM["unsure_t"] = now                       # somebody stands where you were - but is it you? the rover halts
            return None
        if len(near) == 1:                                 # two possible persons: rather wait (tap or show the card) than follow a stranger
            FM["tid"] = near[0]["id"]
            return near[0]
        return None
    best = min(cands, key=lambda c: c["obs"][1])
    FM["tid"] = best["id"]
    return best


def _fm_frame(persons, ai_boxes, pw, ph, t0):
    """415 ERK_FRAME_HOOKS: every picture - the persons for the page (antippen), and while following: you (direction + distance),
    the others, the head aims at you. A fault in here = no usable picture: «Folge mir» halts (Prüfung G1)"""
    try:
        _fm_frame_do(persons, ai_boxes, pw, ph, t0)
    except Exception as e:
        FM["cam_err_t"] = time.time()
        log_quiet("fm.frame", e)


def _fm_frame_do(persons, ai_boxes, pw, ph, t0):
    pan_pct = servo_pos()[0]
    cands = []
    for t in persons:
        d = getattr(t, "dist", None)
        if d is None:
            continue
        cands.append({"id": t.id, "box": tuple(t.box), "d": float(d), "obs": _fm_box_obs(t.box, pw, ph, float(d), pan_pct)})
    FM["persons"] = [{"id": c["id"], "box": [round(c["box"][0] / pw, 4), round(c["box"][1] / ph, 4), round(c["box"][2] / pw, 4),
                                             round(c["box"][3] / ph, 4)], "d": round(c["d"], 1)} for c in cands[:8]]
    FM["pw"], FM["ph"], FM["pt"] = pw, ph, time.time()
    tap = FM.get("tap")
    if tap is not None and cands:                          # a tap on the page (0..1): the person under the finger (or the nearest box)
        def dd(c):
            bx, by, bw, bh = [c["box"][0] / pw, c["box"][1] / ph, c["box"][2] / pw, c["box"][3] / ph]
            inside = bx <= tap[0] <= bx + bw and by <= tap[1] <= by + bh
            return 0.0 if inside else math.hypot(tap[0] - (bx + bw / 2), tap[1] - (by + bh / 2))
        c = min(cands, key=dd)
        if dd(c) < 0.15:
            _fm_choose(c["id"])
            FM["tap"] = None
            log_event("servo", f"Follow me: person #{c['id']} chosen (tapped)")
        elif time.time() - tap[2] > 3.0:
            FM["tap"] = None
    _fm_card_pick(cands, pw, ph)
    if not FM["on"]:
        return
    kern = FM["kern"]
    small = ERK.get("small")
    if small is None or getattr(small, "shape", (0, 0))[:2] != (ph, pw):
        small = None
    pose = FM.get("pose")
    me = None if FM["paused"] else _fm_pick(cands, kern, pose, small)
    FM["cam_obst"] = _fm_cam_obst(cands, me, pw, ph, pan_pct); FM["cam_obst_t"] = time.time()   # (a fault in it: no time stamp = halt)
    if FM["paused"]:
        return
    card = _fm_card_obs(pan_pct) if me is None else None
    if card is not None:                                   # the marker card is seen, the person not (far, dark, covered): the card is you
        FM["obs"], FM["obs_t"], FM["src"], FM["last_b"] = card[0], time.time(), "card", card[0][0]
        _fm_aim(card[1], card[2])
        FM["others"] = sum(1 for c in cands if c["d"] < FM_OTHER_M)
        return
    if me is None:
        th = ERK.get("thermal")                            # night: a warm body of the thermal camera (232) when the camera sees nobody -
        if th and t0 - th[2] < 0.6 and CFG.get("fm_night", True) and kern is not None and kern.tgt is not None and pose is not None:
            bx, by, bw, bh = th[0]                         # only to go on WITHOUT a gap at your place; after «lost» never (Prüfung G4)
            ob = (_fm_pan_deg(pan_pct) + (bx + bw / 2.0 - 0.5) * cam_fov()[0], th[1])
            away = math.dist(kern.world(pose, ob), kern.tgt)
            if kern.tgt_t is not None and time.time() - kern.tgt_t <= FM_LOST_S and away <= FM_JUMP_M:
                FM["obs"], FM["obs_t"], FM["src"] = ob, time.time(), "thermal"
                _fm_aim(bx + bw / 2.0, by + bh * 0.4)
            elif away <= FM_REACQ_M:
                FM["unsure_t"] = time.time()               # a warm body where you were: not taken by itself - halt, tap or show the card
        FM["others"] = sum(1 for c in cands if c["d"] < FM_OTHER_M)
        return
    FM["obs"], FM["obs_t"], FM["src"] = me["obs"], time.time(), "camera"
    FM["last_b"] = me["obs"][0]
    FM["others"] = sum(1 for c in cands if c["id"] != me["id"] and c["d"] < FM_OTHER_M)
    if small is not None and not is_dark():                # remember your clothes (slowly, the light changes) - for «is it you again?»
        sg = _fm_sig(small, me["box"])
        if sg is not None:
            FM["sig"] = sg if FM.get("sig") is None else (FM["sig"] * 0.9 + sg * 0.1).astype(np.float32)
    b = me["box"]
    _fm_aim((b[0] + b[2] / 2.0) / pw, (b[1] + b[3] * 0.4) / ph)


def _fm_choose(tid):
    """a new choice (tap, track number): the trail and the remembered clothes start anew"""
    FM["tid"] = tid
    FM["sig"] = None
    FM["unsure_t"] = 0.0
    if FM["kern"] is not None:
        FM["kern"].reset()


FM_OBJ_H = {"dog": 0.5, "cat": 0.25, "sheep": 0.8, "cow": 1.4, "horse": 1.6, "bicycle": 1.0, "motorcycle": 1.1, "car": 1.5, "truck": 2.5,
            "bus": 3.0, "bench": 0.9, "chair": 0.9}   # m: about how tall (distance from the size); no backpack - you carry it


def _fm_cam_obst(cands, me, pw, ph, pan_pct):
    """obstacle seen by the camera (owner: «Kamera vorne»): another person or a thing the AI knows, straight ahead of the rover
    (±20°) -> free metres in front of it, or None. A stone or a branch the AI does not know: only the distance sensors.
    A fault is not swallowed (Prüfung G1): the caller notes it and «Folge mir» halts"""
    ds = [c["d"] for c in cands if (me is None or c["id"] != me["id"]) and abs(c["obs"][0]) < 20.0]
    w = WATCH_REF.get("w")
    for o in list(getattr(getattr(w, "ai", None), "objects", None) or []):
        h = FM_OBJ_H.get(COCO_LABELS.get(o[5]))
        d = person_dist_m(o[3], ph) if h else None
        if d is not None and abs(_fm_box_obs(o[:4], pw, ph, d, pan_pct)[0]) < 20.0:
            ds.append(d * h / PERSON_H_M)
    return round(max(0.0, min(ds) - 0.4), 2) if ds else None


def _fm_card_obs(pan_pct):
    """the marker card in the picture (639zzzzm) -> ((bearing°, m), cx, cy) or None"""
    s = MK.get("ses") if "MK" in globals() else None
    lo = (s or {}).get("last_obs")
    if not lo or time.time() - float(lo.get("t") or 0) > 0.6:
        return None
    return (_fm_pan_deg(pan_pct) + (lo["cx"] - 0.5) * cam_fov()[0], mk_dist(lo, s["card"])), lo["cx"], lo["cy"]


def _fm_tilt(now):
    """tilt of the real rover against the start (MPU-6050 of the sabotage check, 060), degrees or None"""
    gv = getattr(TAMPER, "grav", None) if TAMPER is not None else None
    if not gv or now - gv[0] > 3.0:
        return None
    if FM.get("grav0") is None:
        FM["grav0"] = gv[1]
    c = sum(a * b for a, b in zip(gv[1], FM["grav0"]))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def _fm_night():
    """infrared light on when it is dark (also when it gets dark on the way)"""
    if CFG.get("fm_night", True) and FM["ir_was"] is None and is_dark() and CFG.get("light_ir") != "on":
        FM["ir_was"] = CFG.get("light_ir") or "auto"
        light_set("ir", "on")


def _fm_aim(cx, cy):
    """the head turns to you (a part of the way, then wait for the picture) - like 410 track(), but for the chosen person"""
    now = time.time()
    if now - FM["head_t"] < 0.3 or not kopf_may("follow") or servo_blocked() or manual_active():
        return
    if abs(cx - 0.5) < 0.05 and abs(cy - 0.5) < 0.08:
        return
    p0, q0 = servo_pos()
    tp, tt = kopf_pic_to_pan(cx, cy)
    CFG["pan"] = max(0.0, min(100.0, p0 + (tp - p0) * 0.6))
    CFG["tilt"] = max(0.0, min(100.0, q0 + (tt - q0) * 0.4))
    FM["head_t"] = now


def _fm_search(now):
    """lost: the head swings round the last direction (±50°, 8 s a swing)"""
    if not kopf_may("follow") or servo_blocked() or manual_active():
        return
    if not FM["search_t"]:
        FM["search_t"] = now
    a = FM["last_b"] + 50.0 * math.sin((now - FM["search_t"]) * 2.0 * math.pi / 8.0)
    half = servo_half("pan")
    CFG["pan"] = max(0.0, min(100.0, 50.0 + max(-half, min(half, a)) / half * 50.0))


def _fm_card_pick(cands, pw, ph):
    """Markier-Karte (639zzzzm): whoever holds the card is the target; the first sight of a card starts «Folge mir» (fm_card)"""
    s = MK.get("ses") if "MK" in globals() else None
    if not s:
        return
    lo = s.get("last_obs")
    if not lo or time.time() - float(lo.get("t") or 0) > 0.6:
        return
    hit = [c for c in cands if c["box"][0] / pw <= lo["cx"] <= (c["box"][0] + c["box"][2]) / pw and c["box"][1] / ph <= lo["cy"] <= (c["box"][1] + c["box"][3]) / ph]
    if hit and hit[0]["id"] != FM["tid"]:
        _fm_choose(hit[0]["id"])
    if not CFG.get("fm_card", True) or time.time() - float(s.get("t0") or 0) >= 3.0 or s.get("fm_seen"):
        return
    if FM["on"] and FM["paused"]:                          # Prüfung G7: paused by a drive by hand - the card lets it go on
        s["fm_seen"] = True
        fm_resume("marker card")
    elif not FM["on"] and time.time() - FM["stop_t"] > 20.0:
        s["fm_seen"] = True
        kind, txt = fm_block()                             # Prüfung R1: the card starts nothing the button would not start
        if not kind:
            fm_start("marker card")
        else:
            log_event("sys", "Follow me: marker card - not started: " + txt)


def fm_card_flip():
    """639zzzzm mk_mark: turning the card away and back while «Folge mir» runs = stop (no taught point) -> True"""
    if not FM["on"]:
        return False
    fm_stop("marker card (turned)")
    return True


def fm_qr(card, who="QR card"):
    """QR card «M»: «Folge mir» on / off (paused by a drive by hand: on again) -> (ok, English message)"""
    if FM["on"] and FM["paused"]:
        return fm_resume("QR card «%s»" % card.get("name", ""))
    if FM["on"]:
        fm_stop("QR card «%s»" % card.get("name", ""))
        return True, ""
    return fm_start("QR card «%s»" % card.get("name", ""))


def _fm_beep(kind):
    k, s_ = {"start": ("beep2", 0.4), "found": ("beep2", 0.4), "halt": ("beeplow", 0.6), "resume": ("beep1", 0.2), "stop": ("beeplow", 0.3)}[kind]
    try:
        sound_play(k, s_, CFG.get("clap_volume", 60), reason="follow me")
    except Exception:
        pass


def _fm_push(text_en, **kw):
    w = WATCH_REF.get("w")
    try:
        if w is not None and getattr(w, "notifier", None) is not None:
            w.notifier.info(trf(text_en, **kw), title="{name}: 🎒 " + tr("Follow me"))
    except Exception as e:
        log_quiet("fm.push", e)


def fm_start(who="web", tid=None):
    """«Folge mir» on -> (ok, English error). Only in the simulation with its vehicle (fm_block) - for the button, the API, the
    QR card, the marker card and the Pi window alike"""
    kind, err = fm_block()
    if kind == "nomover":
        mover_sim_wake()                                   # the simulator is there, its vehicle is off: switch it on - the start comes after
        return False, "the vehicle of the simulator is off - it is being switched on, press Start again"
    if kind:
        return False, err
    if not (CFG.get("detection_on") and CFG.get("ai_enabled")):
        return False, "the person detection (AI) is off - Follow me cannot see you"
    with FM["lock"]:
        if FM["on"]:
            return True, ""
        FM.update(on=True, by=str(who)[:60], t0=time.time(), state="search", why="", obs=None, obs_t=0.0, batt_warned=False,
                  dr=[0.0, 0.0, 0.0, 0.0], dr_t=0.0, search_t=0.0, msg="", paused=False, pause_by="", unsure_t=0.0, cam_err_t=0.0,
                  grace_t=time.time(), gone_t=0.0, push_t={}, sig=None, pose=None, src="")
        FM["grav0"] = FM["cam_obst"] = None
        if tid is not None:
            FM["tid"] = tid
        elif not any(p_["id"] == FM["tid"] for p_ in FM["persons"]):
            FM["tid"] = None                               # an old choice from before
        FM["kern"] = FmKern(CFG.get("fm_dist", 3.0), CFG.get("fm_warn", 15), CFG.get("fm_vmax", 1.4), CFG.get("fm_others", "slow"), strict=True)
        FM["seq"] += 1
        seq = FM["seq"]
    _fm_night()                                            # night: infrared light while following (owner: «mit IR-Licht und Wärmebild»)
    threading.Thread(target=_fm_loop, args=(seq,), daemon=True, name="folge-mir").start()
    log_event("sys", f"Follow me ON ({who}) - {CFG.get('fm_vehicle', 'mover')}, distance {CFG.get('fm_dist')} m; protection pauses")
    _fm_beep("start")
    return True, ""


def fm_stop(who="web", why=""):
    with FM["lock"]:
        if not FM["on"]:
            return False
        FM.update(on=False, state="off", why="", stop_t=time.time(), obs=None, tap=None, paused=False, v=0.0, w=0.0)
        FM["seq"] += 1
    try:
        mover_drive(0.0, 0.0, "follow")
    except Exception as _qe:
        log_quiet("servo.follow_stop", _qe)
    if FM.get("ir_was") is not None:
        light_set("ir", FM["ir_was"]); FM["ir_was"] = None
    if CFG.get("armed"):                                   # Prüfung G5: the protection comes back as it was - with the usual countdown
        try:                                               # and announcement of switching it on (130: ARM + arm_tick), you stand in
            d = max(0.0, min(600.0, float(CFG.get("arm_delay", 60))))   # front of the camera. Not arm(): that counts as a change by
        except (TypeError, ValueError):                    # hand against the schedules and saves - «armed» itself never changed
            d = 60.0
        ARM["at"] = time.time() + d; ARM["announced"] = d <= 0
        try:
            arm_tick()
        except Exception as e:
            log_quiet("fm.arm_tick", e)
    log_event("sys", f"Follow me OFF ({who}{' - ' + why if why else ''})")
    _fm_beep("stop")
    return True


def _fm_end(why_en):
    """a halt state of the device (Not-Aus, fault, transport mode, simulation off …) ENDS «Folge mir» (Prüfung R2): after
    «Freigeben» nothing drives by itself - only a new start. Push + sound like a halt"""
    if not fm_stop("safety", why_en):
        return
    FM["events"].appendleft({"t": time.strftime("%H:%M:%S"), "k": "end", "why": why_en})
    _fm_beep("halt")
    _fm_push("Follow me ended: {why}. It only drives again after a new start.", why=tr(why_en))


def fm_pause(who="hand"):
    """somebody drives by hand (stick, keys, controller; 070 MOVER_HAND_HOOKS): «Folge mir» pauses - no command of its own until
    «Weiter» (fm_resume) or the card (Prüfung G7; before: on again by itself 1.5 s after the stick)"""
    with FM["lock"]:
        if not FM["on"] or FM["paused"]:
            return False
        FM.update(paused=True, pause_by=str(who)[:40], state="paused", why="", v=0.0, w=0.0, obs=None)
    FM["events"].appendleft({"t": time.strftime("%H:%M:%S"), "k": "paused", "why": ""})
    log_event("sys", f"Follow me: paused - driven by hand ({who}); on again with «Continue» or the card")
    _fm_beep("halt")
    return True


def fm_resume(who="web"):
    """«Weiter» after a pause -> (ok, English error): looks for you anew (the rover was moved, the old trail does not count)"""
    kind, err = fm_block()
    if kind:
        return False, err
    with FM["lock"]:
        if not FM["on"]:
            return False, "Follow me is off"
        if not FM["paused"]:
            return True, ""
        FM["kern"].reset()
        FM.update(paused=False, pause_by="", state="search", why="", obs=None, obs_t=0.0, grace_t=time.time(), unsure_t=0.0, search_t=0.0)
    FM["events"].appendleft({"t": time.strftime("%H:%M:%S"), "k": "resumed", "why": ""})
    log_event("sys", f"Follow me: on again ({who})")
    _fm_beep("resume")
    return True, ""


MOVER_HAND_HOOKS.append(lambda who: fm_pause(who))


def fm_select(x=None, y=None, tid=None):
    """choose you: a tap on the live picture (0..1) or a track id"""
    if tid is not None:
        if not any(p["id"] == tid for p in FM["persons"]):
            return False, "this person is not in the picture any more"
        _fm_choose(tid)
        return True, ""
    try:
        x, y = float(x), float(y)
    except (TypeError, ValueError):
        return False, "invalid value"
    if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
        return False, "invalid value"
    FM["tap"] = (x, y, time.time())
    return True, ""


def _fm_event(e):
    k, why = e["k"], e.get("why", "")
    FM["events"].appendleft({"t": time.strftime("%H:%M:%S"), "k": k, "why": why})
    if k == "halt":
        txt = FM_HALT_TEXT.get(why, "Stopped")
        log_event("sys", "Follow me: " + txt)
        _fm_beep("halt")
        if why != "others" and time.time() - float(FM["push_t"].get(why) or 0.0) > FM_PUSH_GAP_S:   # (a flickering reason: one push)
            FM["push_t"][why] = time.time()
            _fm_push(txt)
    elif k == "resume":
        log_event("sys", f"Follow me: on again ({why})")
        _fm_beep("resume")
    elif k == "lost":
        log_event("sys", "Follow me: lost - the rover follows your trail, the head searches")
    elif k == "found":
        log_event("sys", "Follow me: you are seen")
        _fm_beep("found")
    elif k == "far":
        log_event("sys", f"Follow me: you are {why} m away")
        _fm_push("You are more than {m} m away - the rover cannot keep up", m=int(CFG.get("fm_warn", 15)))


def _fm_loop(seq):
    """10 × a second while «Folge mir» runs: where the rover is, what it senses, where you are -> the command. Im Zweifel hält es:
    a halt state of the device ends it (R2), no picture / no obstacle check / a fault in the picture hook halts (G1), no fresh place
    or broken sensors halt (G2), a drive by hand pauses it (G7). Ends -> the rover stops (and the Totmann of 070 stops it anyway
    0.6 s after the last command)"""
    try:
        while FM["on"] and FM["seq"] == seq:
            t0 = time.time()
            kern = FM["kern"]
            kind, why = fm_block()
            if kind in ("nosim", "nomover"):               # the simulator or its vehicle is gone: halt - gone for long: the end
                FM["gone_t"] = FM["gone_t"] or t0
                if t0 - FM["gone_t"] > FM_GONE_S:
                    _fm_end(why)
                    return
            elif kind:                                     # Not-Aus, fault, transport mode, simulation off, Quad not there …
                _fm_end(why)
                return
            else:
                FM["gone_t"] = 0.0
            pose, sens, src = _fm_pose(t0)
            if pose is not None:
                FM["pose"] = pose
            if sens.get("hand") is True:
                fm_pause("simulator")                      # driven in the simulator itself (its stick / keys)
            if FM["paused"]:                               # no command of its own at all - the hand drives
                FM.update(state="paused", why="", v=0.0, w=0.0, veh_ok=not kind, msg=why if kind else "", pose_src=src)
                time.sleep(0.1)
                continue
            kern.dist, kern.warn, kern.others = float(CFG.get("fm_dist", 3.0)), float(CFG.get("fm_warn", 15)), str(CFG.get("fm_others", "slow"))
            kern.vmax = min(FM_VMAX_MAX, float(CFG.get("fm_vmax", 1.4)))
            obs = FM["obs"] if FM["obs"] is not None and t0 - FM["obs_t"] < 0.5 else None
            cam_ok = bool(CFG.get("detection_on") and CFG.get("ai_enabled")) and t0 - float(FM.get("pt") or 0) < FM_CAM_S \
                and t0 - float(FM.get("cam_obst_t") or 0) < FM_CAM_S and t0 - float(FM.get("cam_err_t") or 0) >= FM_CAM_S
            full, track = _mover_num(sens.get("vmax"), 50.0), _mover_num(sens.get("track"), 10.0)
            hold = ""
            if kind or pose is None or not full or not track or full < 0.05 or track < 0.05:
                hold = "sensor"                            # no fresh place / speed / track width of the vehicle
            elif not cam_ok:
                hold = "camera"
            elif t0 - float(FM.get("unsure_t") or 0) < 1.0:
                hold = "unsure"
            if hold == "camera" and kern.tgt is None and t0 - FM["grace_t"] < 3.0:
                v = w = 0.0                                # the first pictures after the start are on their way
            elif hold:
                v, w = kern.hold(hold, t0)
            else:
                if FM.get("cam_obst") is not None:
                    sens["cam"] = FM["cam_obst"]
                v, w = kern.step(t0, pose, obs, sens, FM["others"] if obs is not None else 0, FM["src"] == "card")
            if t0 - float(FM.get("night_t") or 0) > 10.0:
                FM["night_t"] = t0
                _fm_night()
            for e in kern.events:
                _fm_event(e)
            kern.events = []
            # the command: tracks as a share of the speed the vehicle says it has at full tracks - so never above fm_vmax
            # (the simulator takes fm_vmax as its top speed while «Folge mir» drives: fm_sim_state «full»)
            vc, wc = fm_cmd(min(v, kern.vmax), w, full, track) if not hold and full and track else (0.0, 0.0)
            drove = mover_drive(vc, wc, "follow")
            FM.update(state=kern.state, why=kern.why, v=v, w=w, veh_ok=bool(not kind and drove), msg=why if kind else "", pose_src=src)
            if kern.state in ("lost",) or (kern.state == "halt" and kern.why in ("lost", "unsure")):
                _fm_search(t0)
            else:
                FM["search_t"] = 0.0
            b = STATE.get("battery") or {}
            if b.get("pct") is not None and not FM["batt_warned"] and float(b["pct"]) <= 20 and b.get("on_battery", True):
                FM["batt_warned"] = True
                _fm_push("Battery low ({pct} %) - Follow me still runs", pct=int(float(b["pct"])))
                log_event("sys", f"Follow me: battery low ({b['pct']} %)")
            time.sleep(max(0.02, 0.1 - (time.time() - t0)))
    except Exception as e:
        log_event("sys", f"Follow me: error - stopped: {type(e).__name__}: {e}"[:200])
        fm_stop("error")                                   # stands still, light and protection as before
        _fm_push("Stopped")


def fm_sim_state():
    """290 sim_state «follow»: the simulator drives the chosen vehicle (Mover / Quad) with v / w. «full»: the top speed of
    «Folge mir» (fm_vmax, at most walking pace) - the simulator takes it as the speed at full tracks while «Folge mir» drives
    (its own setting comes back afterwards), so nobody has to change the speed of the mover to be followed at a walk"""
    if not FM["on"]:
        return {"on": False}
    try:
        full = max(0.3, min(FM_VMAX_MAX, float(CFG.get("fm_vmax", 1.4))))
    except (TypeError, ValueError):
        full = FM_VMAX_MAX
    return {"on": True, "vehicle": "quad" if CFG.get("fm_vehicle") == "quad" else "mover", "v": round(float(FM["v"]), 3),
            "w": round(float(FM["w"]), 3), "st": FM["state"], "full": round(full, 2)}


FM_STATE_TEXT = {"off": "off", "search": "looking for you", "follow": "follows you", "wait": "waits at the distance",
                 "lost": "lost - follows your trail", "halt": "stopped", "paused": "paused - driven by hand. Press «Continue»"}


FM_EV_TEXT = {"resume": "drives on", "lost": "lost - follows your trail", "found": "sees you", "far": "you are too far away",
              "paused": "paused (driven by hand)", "resumed": "drives on", "end": "ended"}


def _fm_ev_txt(e, L):
    if e["k"] == "halt":
        return tr(FM_HALT_TEXT.get(e["why"], e["k"]), L)
    if e["k"] == "end":
        return tr("ended", L) + ": " + tr(e["why"], L)
    return tr(FM_EV_TEXT.get(e["k"], e["k"]), L)


def fm_state(lang=None):
    L = norm_lang(lang)
    k = FM["kern"]
    kind, err = fm_block()
    ok = not kind
    st = FM["state"] if FM["on"] else "off"
    try:
        top = max(0.3, min(FM_VMAX_MAX, float(CFG.get("fm_vmax", 1.4))))
    except (TypeError, ValueError):
        top = FM_VMAX_MAX
    return {"ok": True, "on": FM["on"], "state": st, "state_txt": tr(FM_STATE_TEXT.get(st, st), L), "why": FM["why"] if FM["on"] else "",
            "why_txt": tr(FM_HALT_TEXT.get(FM["why"], ""), L) if FM["on"] and FM["why"] else "",
            "paused": bool(FM["on"] and FM["paused"]),
            "dist": round(k.dist_now, 1) if FM["on"] and k is not None and k.dist_now is not None else None,
            "gap": round(k.gap, 1) if FM["on"] and k is not None and k.gap is not None else None,
            "trail": len(k.trail) if FM["on"] and k is not None else 0, "v": round(float(FM["v"]), 2), "tid": FM["tid"],
            "persons": FM["persons"] if time.time() - float(FM.get("pt") or 0) < 2.0 else [], "src": FM["src"],
            "vehicle": "quad" if CFG.get("fm_vehicle") == "quad" else "mover", "vehicle_ok": ok, "vehicle_err": tr(err, L) if err else "",
            "block": kind, "wake": kind == "nomover",      # «wake»: Start switches the vehicle of the simulator on first
            "slow": round(top * 3.6, 1) if top < 1.2 else None,
            "set": {k_: CFG.get(k_) for k_ in FM_DEF}, "by": FM["by"],
            "events": [dict(e, txt=_fm_ev_txt(e, L)) for e in list(FM["events"])[:5]]}


ARM_PAUSE_HOOKS.append(fm_active)                                   # 130: no alarms while following (owner: «Wachen: Nein, nur folgen»)
KOPF_CLAIM_HOOKS.append(lambda: "follow" if FM["on"] else "")      # 162: the head belongs to «Folge mir» (right after «Hand»)
KOPF_BLOCK_HOOKS.append(fm_active)                                  # 162 / 410: not the largest person - the chosen one
ERK_FRAME_HOOKS.append(_fm_frame)                                   # 415: every picture
QRK_CMDS["M"] = ("follow", "🎒", "Follow me on / off")             # 639zzp: QR card
if "M" not in QRK_CMD_ORDER:
    QRK_CMD_ORDER = QRK_CMD_ORDER + "M"

# ---- settings (section «Mover», sub «Folge mir ▸» from ui_gemeinsam.json subs «folgemir»; web + Pi window from the same lists) -----
SLIDERS.extend([
    (FM_SECTION, "fm_dist", "Follow me: distance behind you (m)", 2, 6, 0.5),
    (FM_SECTION, "fm_warn", "Follow me: warn when you are further away than (m)", 8, 40, 1),
    (FM_SECTION, "fm_vmax", "Follow me: top speed (m/s, walking pace 1.4)", 0.3, FM_VMAX_MAX, 0.1),
])
TEXTS.extend([
    (FM_SECTION, "fm_others", "Follow me: other people near you", "enum", "fm_others"),
    (FM_SECTION, "fm_vehicle", "Follow me: vehicle", "enum", "fm_vehicle"),
])
TOGGLES.extend([
    (FM_SECTION, "fm_night", "Follow me at night: infrared light on (and the thermal camera helps)"),
    (FM_SECTION, "fm_card", "Follow me: showing the marker card starts it (turning the card stops it)"),
])
for _k in ("fm_others", "fm_vehicle"):
    TEXT_SPECS[_k] = ("enum", _k)
if "mz_fill_sub" in globals():
    mz_fill_sub()                                                   # the sub-section «Folge mir ▸» for the new settings (639zzzzzzzzz)


def _tcp_639zzzzzzzzzzzzzzf(key):
    ex = (TEXT_SPECS.get(key) or (None, None))[1]
    if ex == "fm_others":
        return [("slow", tr("drive on slowly")), ("stop", tr("stop and wait")), ("normal", tr("drive on normally"))]
    if ex == "fm_vehicle":
        return [("mover", tr("Mover (tracked vehicle)")),   # Prüfung G8: the Quad stays in the list, locked until it is connected
                ("quad", "🔒 " + tr("Quad (four wheels)") + " – " + tr("follows with the Quad in the robot lab"))]
    return None


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzzzzzzzzzzzf)


# ---- web: /folge (Mehr › Unterwegs), /api/folge ------------------------------------------------------------------------------
def _fm_can(role, perms=None):
    if role == "admin":
        return True
    P = set(perms) if perms is not None else set(ROLE_PERMS.get(ROLE_OLD.get(role, role), ()))
    return "head" in P


def _639zzzzzzzzzzzzzzf_routes(app, reply, body):              # + /folge, /api/folge (GET state, POST start / stop / select)
    from flask import request, g, Response

    @app.route("/folge")
    def folge_page():
        return Response(render_page(FM_PAGE, "more"), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/folge", methods=["GET", "POST"])
    def api_folge():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if request.method == "POST":
            a = str(d.get("action") or "")
            ok, err = True, ""
            who = "web" + (f" ({g.user})" if getattr(g, "user", "") else "")
            if a == "start":
                ok, err = fm_start(who)
            elif a == "stop":
                fm_stop(who)
            elif a == "resume":
                ok, err = fm_resume(who)
            elif a == "select":
                ok, err = fm_select(d.get("x"), d.get("y"), d.get("id") if isinstance(d.get("id"), int) else None)
            else:
                ok, err = False, "unknown action"
            if not ok:
                return reply(dict(fm_state(L), ok=False, error=tr(err, L)), 400)
        return reply(fm_state(L))


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzzf_routes)


def _ra_639zzzzzzzzzzzzzzf(role, path, method, d, perms=None):  # the right «head» (steer the head + the mover) - like /api/mover
    if path in ("/folge", "/api/folge"):
        return _fm_can(role, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzzf)

FM_MORE_ROW = ('  <a class="mi" href="/folge" id="m-folge"><i>🎒</i><span><b data-i18n="Follow me">Follow me</b>'
               '<small data-i18n="The rover carries your luggage behind you">The rover carries your luggage behind you</small>'
               '</span><span class="ar">›</span></a>\n')
_fm_anchor = '  <a class="mi" href="/almanach">'
if 'href="/folge"' not in MORE_PAGE and MORE_PAGE.count(_fm_anchor) == 1:
    MORE_PAGE = MORE_PAGE.replace(_fm_anchor, FM_MORE_ROW + _fm_anchor, 1)


def _pf_fm(out, active, page):                                 # + 639zzzzzzzzzzzzzzf: the German texts of the page
    if "/*FMDE*/" in out:
        out = out.replace("/*FMDE*/", "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_FM.items()}, ensure_ascii=False).replace("</", "<\\/") + ");", 1)
    return out


PAGE_FILTERS.append(_pf_fm)
MORE_DE.update({"Follow me": "Folge mir", "The rover carries your luggage behind you": "Der Rover trägt dein Gepäck hinter dir her"})

FM_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Follow me</title>
<style>
/*BASECSS*/
.fm-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}
/* owner 23.12.2026, sketch: the picture with the state on it, the sentence «does not guard» always visible, one large button, one block that unfolds */
.fm-pic{position:relative;width:100%;border-radius:14px;overflow:hidden;background:#111;aspect-ratio:16/9;touch-action:manipulation;cursor:crosshair;margin-top:12px}
.fm-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;display:block;-webkit-user-drag:none}
.fm-st{position:absolute;left:10px;top:10px;max-width:calc(100% - 20px);box-sizing:border-box;background:rgba(0,0,0,.66);color:#fff;border-radius:9px;padding:4px 9px;font-size:14px;line-height:1.3;overflow-wrap:anywhere;pointer-events:none;z-index:2}.fm-st i{font-style:normal;margin-right:6px}
.fm-box{position:absolute;border:2px solid #fff;border-radius:8px;box-shadow:0 0 0 1px rgba(0,0,0,.5);pointer-events:none}.fm-box.sel{border:3px solid #30d158}
.fm-box b{position:absolute;left:0;bottom:-22px;font-size:12px;font-weight:500;background:rgba(0,0,0,.6);color:#fff;padding:1px 5px;border-radius:5px;white-space:nowrap}
.fm-hint{margin:8px 4px 0}.fm-guard{margin:8px 4px 0;font-size:14px;line-height:1.35;color:var(--yel)}.fm-sub{margin:10px 4px 0}.fm-sub.warn{color:var(--yel)}
.fm-ev{list-style:none;margin:0;padding:0;font-size:14px;line-height:1.35}.fm-ev li{padding:8px 0;border-top:.5px solid var(--line);overflow-wrap:anywhere}.fm-ev li:first-child{border-top:0}
.fm-safe{margin:0;padding-left:18px;font-size:14px;line-height:1.4;color:var(--mut)}.fm-safe li{margin:0 0 8px}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <a class="fm-back" href="/more" id="fm-back">‹ More</a>
  <h2 class="u-h"><span class="u-ic">🎒</span><span id="fm-title">Follow me</span></h2>
  <div class="fm-pic" id="fm-pic"><img id="fm-img" alt="" draggable="false"><div class="fm-st" role="status"><i id="fm-ic">⏸</i><span id="fm-st">…</span></div></div>
  <p class="u-mut fm-hint" id="fm-hint" data-i18n="Tap on yourself in the picture - the green frame is the person the rover follows.">Tap on yourself in the picture - the green frame is the person the rover follows.</p>
  <p class="fm-guard" id="fm-guard" data-i18n="While it follows you, MoveEye does not guard (no alarms).">While it follows you, MoveEye does not guard (no alarms).</p>
  <button type="button" class="u-btn" id="fm-go">Start</button>
  <button type="button" class="u-btn" id="fm-res" hidden>Continue</button>
  <p class="u-mut fm-sub" id="fm-sub"></p>
  <div class="u-bl">
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">🛡</span><span class="u-t" data-i18n="Safety">Safety</span><span class="u-v" id="fm-sn"></span></summary><div class="u-in"><ul class="fm-safe" id="fm-safe">
      <li data-i18n="Never faster than walking pace; it stops by itself without a command (0.6 s).">Never faster than walking pace; it stops by itself without a command (0.6 s).</li>
      <li data-i18n="It stops at obstacles, when too steep, when tilting and when it lost you - with a push and a sound.">It stops at obstacles, when too steep, when tilting and when it lost you - with a push and a sound.</li>
      <li data-i18n="While it follows you, MoveEye does not guard (no alarms).">While it follows you, MoveEye does not guard (no alarms).</li>
      <li data-i18n="Driving by hand pauses Follow me - it goes on only with «Continue» or the card.">Driving by hand pauses Follow me - it goes on only with «Continue» or the card.</li>
      <li data-i18n="For now only in the simulator: the real rover has no distance sensors and no odometry yet.">For now only in the simulator: the real rover has no distance sensors and no odometry yet.</li></ul></div></details>
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">💬</span><span class="u-t" data-i18n="Last messages">Last messages</span><span class="u-v" id="fm-en"></span></summary><div class="u-in"><ul class="fm-ev" id="fm-ev"></ul></div></details>
    <a class="u-row u-go" id="fm-set" href="/settings?setting=fm_dist"><span class="u-ic">⚙️</span><span class="u-t" data-i18n="Settings">Settings</span></a>
  </div>
  <p class="u-mut" style="margin:12px 4px 0" data-i18n="Only in the simulator for now">Only in the simulator for now</p>
</main>
<script>
/*COMMON*/
/*FMDE*/
if (window.MWBAU) MWBAU.warte("seite");
(async () => {
  try {
  await initAppearance();
  const $i = id => document.getElementById(id);
  const IC = {off: "⏸", search: "🔎", follow: "🎒", wait: "🧍", lost: "❓", halt: "⛔", paused: "✋"};
  let S = null, busy = false;
  $i("fm-back").textContent = "‹ " + t("More"); $i("fm-title").textContent = t("Follow me"); $i("fm-sn").textContent = $i("fm-safe").children.length + " " + t("rules");
  function paint() {
    if (!S) return;
    $i("fm-ic").textContent = IC[S.state] || "🎒";
    let st = S.state_txt;
    if (S.on && S.why_txt) st = S.why_txt;
    $i("fm-st").textContent = st + (S.on && S.dist != null ? ", " + S.dist + " m" : "");
    const sub = [];
    if (S.on && S.dist != null) sub.push(t("distance") + " " + S.dist + " m");
    if (S.on && S.v) sub.push(Math.round(S.v * 36) / 10 + " km/h");
    sub.push((S.vehicle === "quad" ? "🛻 " + t("Quad (four wheels)") : "🚜 " + t("Mover (tracked vehicle)")));
    if (S.vehicle_ok && S.slow) sub.push(t("drives at most") + " " + S.slow + " km/h – " + t("walk slowly"));
    if (!S.vehicle_ok && S.vehicle_err) sub.push("⚠ " + S.vehicle_err);
    $i("fm-sub").textContent = sub.join(" · "); $i("fm-sub").classList.toggle("warn", !S.vehicle_ok);
    const go = $i("fm-go"); go.textContent = t(S.on ? "Stop" : "Start"); go.classList.toggle("u-red", !!S.on);
    go.disabled = !S.on && !S.vehicle_ok && !S.wake;
    const res = $i("fm-res"); res.hidden = !S.paused; res.textContent = t("Continue");
    const pic = $i("fm-pic"); pic.querySelectorAll(".fm-box").forEach(b => b.remove());
    (S.persons || []).forEach(p => { const b = document.createElement("div"); b.className = "fm-box" + (p.id === S.tid ? " sel" : "");
      b.style.left = (p.box[0] * 100) + "%"; b.style.top = (p.box[1] * 100) + "%"; b.style.width = (p.box[2] * 100) + "%"; b.style.height = (p.box[3] * 100) + "%";
      const l = document.createElement("b"); l.textContent = (p.id === S.tid ? "🎒 " : "") + "~" + p.d + " m"; b.appendChild(l); pic.appendChild(b); });
    const ev = $i("fm-ev"); ev.textContent = "";
    $i("fm-en").textContent = (S.events || []).length; if (!(S.events || []).length) ev.textContent = "–";
    (S.events || []).forEach(e => { const li = document.createElement("li"); li.textContent = e.t + " · " + e.txt; ev.appendChild(li); });
  }
  async function load() {
    try { const j = await (await fetch("/api/folge?lang=" + LANG, {cache: "no-store"})).json(); if (j && j.ok) { S = j; paint(); } } catch (e) {}
  }
  $i("fm-go").onclick = async () => {
    if (busy || !S) return; busy = true;
    const r = await post("/api/folge", {action: S.on ? "stop" : "start", lang: LANG}); busy = false;
    if (r && r.ok === false) toast("⚠ " + (r.error || "error")); if (r && r.state) { S = r; paint(); }
  };
  $i("fm-res").onclick = async () => {
    if (busy || !S) return; busy = true;
    const r = await post("/api/folge", {action: "resume", lang: LANG}); busy = false;
    if (r && r.ok === false) toast("⚠ " + (r.error || "error")); if (r && r.state) { S = r; paint(); }
  };
  $i("fm-pic").addEventListener("click", async ev => {
    const R = $i("fm-pic").getBoundingClientRect();
    const r = await post("/api/folge", {action: "select", x: (ev.clientX - R.left) / R.width, y: (ev.clientY - R.top) / R.height, lang: LANG});
    if (r && r.ok === false) toast("⚠ " + (r.error || "error")); else toast("🎯 " + t("chosen"));
    setTimeout(load, 400);
  });
  const img = $i("fm-img");
  function pic() { if (document.hidden) return; const n = new Image(); n.onload = () => { img.src = n.src; }; n.src = "/snapshot.jpg?t=" + Date.now(); }
  await load(); pic();
  setInterval(() => { if (!document.hidden) load(); }, 700); setInterval(pic, 800);
  } finally { if (window.MWBAU) MWBAU.fertig("seite"); }
})();
</script>
</body></html>
"""


# ---- Pi window: «🎒 Folge mir ↗» under «Mehr» (572 TK_MORE_PAGES) - a small window with the state, Start / Stop and × ----------------
def fm_tk_open(app):
    try:
        import tkinter as tk
        root = getattr(app, "root", None)
        w = tk.Toplevel(root)
        w.title("🎒 " + tr("Follow me"))
        lab = tk.Label(w, text="…", font=("TkDefaultFont", 14, "bold"), justify="left", wraplength=420)
        lab.pack(padx=14, pady=(14, 4), anchor="w")
        sub = tk.Label(w, text="", justify="left", wraplength=420)
        sub.pack(padx=14, pady=(0, 10), anchor="w")
        row = tk.Frame(w); row.pack(padx=14, pady=(0, 14), fill="x")
        go = tk.Button(row, text="▶ " + tr("Start"), width=12)
        go.pack(side="left")
        res = tk.Button(row, text="▶ " + tr("Continue"), state="disabled")   # after a drive by hand («paused»)
        res.pack(side="left", padx=(8, 0))
        tk.Button(row, text="🌐 " + tr("Choose you in the browser"), command=lambda: app._open_page("/folge")).pack(side="left", padx=8)
        tk.Button(row, text="× " + tr("Close"), command=w.destroy).pack(side="right")

        def toggle():
            if FM["on"]:
                fm_stop("Pi window")
            else:
                ok, err = fm_start("Pi window")
                if not ok:
                    sub.config(text="⚠ " + tr(err))

        go.config(command=toggle)

        def weiter():
            ok, err = fm_resume("Pi window")
            if not ok:
                sub.config(text="⚠ " + tr(err))

        res.config(command=weiter)

        def tick():
            if not w.winfo_exists():
                return
            s = fm_state()
            lab.config(text=("✋ " if s["paused"] else "🎒 " if s["on"] else "⏸ ") + (s["why_txt"] or s["state_txt"]))
            res.config(state="normal" if s["paused"] else "disabled")
            sub.config(text=" · ".join(x for x in ((tr("distance") + f" {s['dist']} m") if s["dist"] is not None else "",
                                                     s["vehicle_err"]) if x))
            go.config(text=("■ " + tr("Stop")) if s["on"] else ("▶ " + tr("Start")))
            w.after(500, tick)
        tick()
    except Exception as e:
        log_event("sys", f"Follow me window: {e}"[:160])


TK_MORE_PAGES.append(("🎒", "Follow me", fm_tk_open))

# ---- texts (English key: Deutsch, français, italiano, rumantsch) ---------------------------------------------------------------
_HX_FM = {
    "Follow me": ("Folge mir", "Suis-moi", "Seguimi", "Suonda mai"),
    "The rover carries your luggage behind you": ("Der Rover trägt dein Gepäck hinter dir her", "Le rover porte tes bagages derrière toi",
                                                  "Il rover porta i tuoi bagagli dietro di te", "Il rover porta tia bagascha davos tai"),
    "Follow me on / off": ("Folge mir an / aus", "Suis-moi marche / arrêt", "Seguimi acceso / spento", "Suonda mai en / ora"),
    "Follow me: distance behind you (m)": ("Folge mir: Abstand hinter dir (m)", "Suis-moi : distance derrière toi (m)",
                                           "Seguimi: distanza dietro di te (m)", "Suonda mai: distanza davos tai (m)"),
    "Follow me: warn when you are further away than (m)": ("Folge mir: warnen, wenn du weiter weg bist als (m)",
                                                           "Suis-moi : avertir si tu es plus loin que (m)",
                                                           "Seguimi: avvisa se sei più lontano di (m)",
                                                           "Suonda mai: avertir sche ti es pli lunsch che (m)"),
    "Follow me: top speed (m/s, walking pace 1.4)": ("Folge mir: Höchsttempo (m/s, Schritttempo 1,4)", "Suis-moi : vitesse max. (m/s, pas 1,4)",
                                                     "Seguimi: velocità massima (m/s, passo 1,4)", "Suonda mai: sveltezza maximala (m/s, pass 1,4)"),
    "Follow me: other people near you": ("Folge mir: andere Leute in der Nähe", "Suis-moi : autres personnes à proximité",
                                         "Seguimi: altre persone vicine", "Suonda mai: autras persunas en vischinanza"),
    "Follow me: vehicle": ("Folge mir: Fahrzeug", "Suis-moi : véhicule", "Seguimi: veicolo", "Suonda mai: vehichel"),
    "Follow me at night: infrared light on (and the thermal camera helps)": (
        "Folge mir nachts: IR-Licht an (und das Wärmebild hilft)", "Suis-moi la nuit : lumière infrarouge allumée (et la caméra thermique aide)",
        "Seguimi di notte: luce infrarossa accesa (e la termocamera aiuta)", "Suonda mai la notg: glisch infracotschna en (e la camera termica gida)"),
    "Follow me: showing the marker card starts it (turning the card stops it)": (
        "Folge mir: Markier-Karte zeigen startet (Karte umdrehen stoppt)", "Suis-moi : montrer la carte de repère démarre (la retourner arrête)",
        "Seguimi: mostrare la carta segnaposto avvia (girarla ferma)", "Suonda mai: mussar la carta da marcaziun cumenza (la volver ferma)"),
    "drive on slowly": ("langsam weiterfahren", "continuer lentement", "proseguire piano", "cuntinuar plaun"),
    "stop and wait": ("anhalten und warten", "s’arrêter et attendre", "fermarsi e aspettare", "fermar e spetgar"),
    "drive on normally": ("normal weiterfahren", "continuer normalement", "proseguire normalmente", "cuntinuar normal"),
    "Quad (four wheels)": ("Quad (vier Räder)", "Quad (quatre roues)", "Quad (quattro ruote)", "Quad (quatter rodas)"),
    "Mover (tracked vehicle)": ("Mover (Kettenfahrzeug)", "Mover (véhicule à chenilles)", "Mover (veicolo cingolato)", "Mover (vehichel cun chadainas)"),
    "looking for you": ("sucht dich", "te cherche", "ti cerca", "ta tschertga"),
    "follows you": ("folgt dir", "te suit", "ti segue", "ta suonda"),
    "waits at the distance": ("wartet im Abstand", "attend à distance", "aspetta alla distanza", "spetga en la distanza"),
    "lost - follows your trail": ("verloren – folgt deiner Spur", "perdu – suit ta trace", "perso – segue la tua traccia", "pers – suonda tes fastizs"),
    "drives on": ("fährt weiter", "repart", "riparte", "va vinavant"),
    "sees you": ("sieht dich", "te voit", "ti vede", "ta vesa"),
    "you are too far away": ("du bist zu weit weg", "tu es trop loin", "sei troppo lontano", "ti es memia lunsch davent"),
    "drives at most": ("fährt höchstens", "roule au plus à", "va al massimo a", "va maximalmain"),
    "walk slowly": ("geh langsam", "marche lentement", "cammina piano", "va plaun"),
    "the person detection (AI) is off - Follow me cannot see you": (
        "die Personen-Erkennung (KI) ist aus – Folge mir sieht dich nicht", "la détection des personnes (IA) est désactivée – Suis-moi ne te voit pas",
        "il rilevamento delle persone (IA) è spento – Seguimi non ti vede", "l’identificaziun da persunas (IA) è deactivada – Suonda mai na ta vesa betg"),
    "stopped": ("angehalten", "arrêté", "fermo", "fermà"),
    "I lost you - stopped": ("Ich habe dich verloren – angehalten", "Je t’ai perdu – arrêté", "Ti ho perso – fermo", "Jau t’hai pers – fermà"),
    "I lost you - stopped. Tap on yourself again or show the card": (
        "Ich habe dich verloren – angehalten. Bitte neu antippen oder Karte zeigen", "Je t’ai perdu – arrêté. Touche-toi à nouveau ou montre la carte",
        "Ti ho perso – fermo. Tocca di nuovo te stesso o mostra la carta", "Jau t’hai pers – fermà. Tutga tai danovamain u mussa la carta"),
    "I am not sure it is you - stopped. Tap on yourself again or show the card": (
        "Ich bin nicht sicher, ob du das bist – angehalten. Bitte neu antippen oder Karte zeigen",
        "Je ne suis pas sûr que ce soit toi – arrêté. Touche-toi à nouveau ou montre la carte",
        "Non sono sicuro che sia tu – fermo. Tocca di nuovo te stesso o mostra la carta",
        "Jau na sun betg segir che quai es ti – fermà. Tutga tai danovamain u mussa la carta"),
    "No camera picture - stopped": ("Kein Kamerabild – angehalten", "Pas d’image de la caméra – arrêté", "Nessuna immagine della telecamera – fermo",
                                    "Nagin maletg da la camera – fermà"),
    "Sensor values missing or faulty - stopped": ("Sensorwerte fehlen oder sind fehlerhaft – angehalten", "Valeurs des capteurs absentes ou erronées – arrêté",
                                                  "Valori dei sensori mancanti o errati – fermo", "Valurs dals sensurs mancan u èn faussas – fermà"),
    "Follow me is only in the simulator for now - the real rover has no distance sensors and no odometry yet": (
        "Folge mir gibt es vorerst nur im Simulator – am echten Rover fehlen Abstandssensoren und Wegmessung",
        "Suis-moi n’existe pour l’instant que dans le simulateur – le vrai rover n’a ni capteurs de distance ni mesure du chemin",
        "Seguimi per ora esiste solo nel simulatore – al rover vero mancano i sensori di distanza e la misura del percorso",
        "Suonda mai datti per il mument mo en il simulatur – al rover real mancan ils sensurs da distanza e la mesiraziun dal viadi"),
    "For now only in the simulator: the real rover has no distance sensors and no odometry yet.": (
        "Vorerst nur im Simulator: am echten Rover fehlen Abstandssensoren und Wegmessung.",
        "Pour l’instant seulement dans le simulateur : le vrai rover n’a ni capteurs de distance ni mesure du chemin.",
        "Per ora solo nel simulatore: al rover vero mancano i sensori di distanza e la misura del percorso.",
        "Per il mument mo en il simulatur: al rover real mancan ils sensurs da distanza e la mesiraziun dal viadi."),
    "Quad: follows with the Quad in the robot lab - it is not connected yet": (
        "Quad: folgt mit dem Quad im Roboter-Labor – er ist noch nicht angebunden", "Quad : suivra avec le Quad du labo de robots – il n’est pas encore relié",
        "Quad: seguirà con il Quad del laboratorio dei robot – non è ancora collegato", "Quad: suonda cun il Quad en il labor da robots – el n’è anc betg collià"),
    "follows with the Quad in the robot lab": ("folgt mit dem Quad im Roboter-Labor", "suivra avec le Quad du labo de robots",
                                               "seguirà con il Quad del laboratorio dei robot", "suonda cun il Quad en il labor da robots"),
    "Transport mode": ("Transportmodus", "Mode transport", "Modalità trasporto", "Modus da transport"),
    "the servo driver is locked or has a fault (needs «Release»)": (
        "der Servotreiber ist gesperrt oder gestört (braucht «Freigeben»)", "le pilote des servos est bloqué ou en panne (il faut «Libérer»)",
        "il driver dei servo è bloccato o guasto (serve «Sblocca»)", "il driver dals servos è bloccà u disturbà (dovra «Deliberar»)"),
    "the mover is switched off (Settings › Mover)": ("der Mover ist ausgeschaltet (Einstellungen › Mover)", "le mover est désactivé (Réglages › Mover)",
                                                    "il mover è spento (Impostazioni › Mover)", "il mover è deactivà (Parameters › Mover)"),
    "the simulator is not connected": ("der Simulator ist nicht verbunden", "le simulateur n’est pas connecté", "il simulatore non è collegato",
                                       "il simulatur n’è betg collià"),
    "another MoveEye steers the simulator": ("ein anderes MoveEye steuert den Simulator", "un autre MoveEye pilote le simulateur",
                                             "un altro MoveEye comanda il simulatore", "in auter MoveEye maina il simulatur"),
    "the vehicle of the simulator is off («Mover simulieren»)": (
        "das Fahrzeug im Simulator ist aus («Mover simulieren»)", "le véhicule du simulateur est éteint («Mover simulieren»)",
        "il veicolo del simulatore è spento («Mover simulieren»)", "il vehichel dal simulatur è ora («Mover simulieren»)"),
    "the vehicle of the simulator is off - it is being switched on, press Start again": (
        "das Fahrzeug im Simulator ist aus – es wird eingeschaltet, drücke nochmals Start",
        "le véhicule du simulateur est éteint – il s’allume, appuie encore sur Start",
        "il veicolo del simulatore è spento – si sta accendendo, premi di nuovo Start",
        "il vehichel dal simulatur è ora – el vegn envidà, smatga anc ina giada Start"),
    "Follow me ended: {why}. It only drives again after a new start.": (
        "Folge mir beendet: {why}. Er fährt erst nach einem neuen Start wieder.", "Suis-moi terminé : {why}. Il ne repart qu’après un nouveau démarrage.",
        "Seguimi terminato: {why}. Riparte solo dopo un nuovo avvio.", "Suonda mai terminà: {why}. El va pir puspè suenter in nov start."),
    "paused - driven by hand. Press «Continue»": ("pausiert – von Hand gefahren. Drücke «Weiter»", "en pause – conduit à la main. Appuie sur «Continuer»",
                                                  "in pausa – guidato a mano. Premi «Continua»", "en pausa – manà a maun. Smatga «Vinavant»"),
    "paused (driven by hand)": ("pausiert (von Hand gefahren)", "en pause (conduit à la main)", "in pausa (guidato a mano)", "en pausa (manà a maun)"),
    "ended": ("beendet", "terminé", "terminato", "terminà"),
    "Follow me is off": ("Folge mir ist aus", "Suis-moi est arrêté", "Seguimi è spento", "Suonda mai è ora"),
    "Continue": ("Weiter", "Continuer", "Continua", "Vinavant"),
    "Driving by hand pauses Follow me - it goes on only with «Continue» or the card.": (
        "Von Hand fahren pausiert Folge mir – weiter geht es erst mit «Weiter» oder der Karte.",
        "Conduire à la main met Suis-moi en pause – il ne repart qu’avec «Continuer» ou la carte.",
        "Guidare a mano mette Seguimi in pausa – riparte solo con «Continua» o con la carta.",
        "Manar a maun metta Suonda mai en pausa – vinavant vai pir cun «Vinavant» u cun la carta."),
    "Obstacle ahead - stopped": ("Hindernis vorne – angehalten", "Obstacle devant – arrêté", "Ostacolo davanti – fermo", "Impediment davant – fermà"),
    "Too steep - stopped": ("Zu steil – angehalten", "Trop raide – arrêté", "Troppo ripido – fermo", "Memia stip – fermà"),
    "Tilting to the side - stopped": ("Kippt seitlich – angehalten", "Bascule sur le côté – arrêté", "Si inclina di lato – fermo",
                                      "Sa sbassa da la vart – fermà"),
    "Too heavy for this slope - stopped": ("Zu schwer für diese Steigung – angehalten", "Trop lourd pour cette pente – arrêté",
                                           "Troppo pesante per questa salita – fermo", "Memia grev per questa stippa – fermà"),
    "Other people - waiting": ("Andere Leute – wartet", "D’autres personnes – attend", "Altre persone – aspetta", "Autras persunas – spetga"),
    "Stopped": ("Angehalten", "Arrêté", "Fermo", "Fermà"),
    "You are more than {m} m away - the rover cannot keep up": ("Du bist über {m} m weg – der Rover kommt nicht nach",
                                                                "Tu es à plus de {m} m – le rover ne suit plus",
                                                                "Sei a più di {m} m – il rover non riesce a seguirti",
                                                                "Ti es pli che {m} m davent – il rover na suonda betg pli"),
    "Battery low ({pct} %) - Follow me still runs": ("Akku tief ({pct} %) – Folge mir läuft weiter", "Batterie faible ({pct} %) – Suis-moi continue",
                                                     "Batteria scarica ({pct} %) – Seguimi continua", "Accu bass ({pct} %) – Suonda mai cuntinuescha"),
    "no vehicle: no motor driver found (Settings › Mover) and no simulator": (
        "kein Fahrzeug: kein Motortreiber gefunden (Einstellungen › Mover) und kein Simulator",
        "pas de véhicule : aucun pilote moteur trouvé (Réglages › Mover) et pas de simulateur",
        "nessun veicolo: nessun driver motore trovato (Impostazioni › Mover) e nessun simulatore",
        "nagin vehichel: nagin driver da motor chattà (Parameters › Mover) e nagin simulatur"),
    "emergency stop": ("Not-Aus", "arrêt d’urgence", "arresto d’emergenza", "stop d’urgenza"),
    "this person is not in the picture any more": ("diese Person ist nicht mehr im Bild", "cette personne n’est plus dans l’image",
                                                   "questa persona non è più nell’immagine", "questa persuna n’è betg pli en il maletg"),
    "Tap on yourself in the picture - the green frame is the person the rover follows.": (
        "Tippe im Bild auf dich – der grüne Rahmen ist die Person, der der Rover folgt.",
        "Touche-toi dans l’image – le cadre vert est la personne que le rover suit.",
        "Tocca te stesso nell’immagine – il riquadro verde è la persona che il rover segue.",
        "Tutga tai en il maletg – il rom verd è la persuna che il rover suonda."),
    "Last messages": ("Letzte Meldungen", "Derniers messages", "Ultimi messaggi", "Ultims messadis"),
    "Never faster than walking pace; it stops by itself without a command (0.6 s).": (
        "Nie schneller als Schritttempo; ohne Befehl hält er von selbst an (0,6 s).",
        "Jamais plus vite que le pas ; sans commande il s’arrête tout seul (0,6 s).",
        "Mai più veloce del passo; senza comando si ferma da solo (0,6 s).",
        "Mai pli svelt che il pass; senza cumond ferma el sez (0,6 s)."),
    "It stops at obstacles, when too steep, when tilting and when it lost you - with a push and a sound.": (
        "Er hält bei Hindernissen, wenn es zu steil ist, wenn er kippt und wenn er dich verloren hat – mit Push und Ton.",
        "Il s’arrête devant un obstacle, si c’est trop raide, s’il bascule et s’il t’a perdu – avec push et son.",
        "Si ferma davanti a ostacoli, se è troppo ripido, se si inclina e se ti ha perso – con push e suono.",
        "El ferma tar impediments, sch’igl è memia stip, sch’el sa sbassa e sch’el t’ha pers – cun push e tun."),
    "While it follows you, MoveEye does not guard (no alarms).": ("Während es dir folgt, bewacht MoveEye nicht.",
                                                                 "Pendant qu’il te suit, MoveEye ne surveille pas (pas d’alarmes).",
                                                                 "Mentre ti segue, MoveEye non sorveglia (nessun allarme).",
                                                                 "Durant ch’el ta suonda, na survegla MoveEye betg (nagins alarms)."),
    "Safety": ("Sicherheit", "Sécurité", "Sicurezza", "Segirezza"), "rules": ("Regeln", "règles", "regole", "reglas"),
    "Only in the simulator for now": ("Vorerst nur im Simulator", "Pour l’instant seulement dans le simulateur", "Per ora solo nel simulatore", "Per il mument mo en il simulatur"),
    "chosen": ("gewählt", "choisi", "scelto", "tschernì"),
    "distance": ("Abstand", "distance", "distanza", "distanza"),
    "Choose you in the browser": ("Dich im Browser wählen", "Te choisir dans le navigateur", "Sceglierti nel browser", "Tscherner tai en il navigatur"),
}
hx_register(_HX_FM)


# ---- the manual (HELP_PAGE de / en, HELP_X fr / it / rm): own section before «Tipps» ------------------------------------------
_HELP_FM = {
    "de": ('<section id="folge-mir" data-icon="🎒"><h2>Folge mir</h2><ul>'
           '<li><b>Wozu:</b> Der Rover (Mover oder Quad) fährt dir hinterher und trägt Gepäck und Ausrüstung – auf dem Wanderweg, zum Zeltplatz, im Camp.</li>'
           '<li><b>Wo:</b> Mehr → Unterwegs → «🎒 Folge mir»; im Pi-Fenster Mehr → «🎒 Folge mir ↗». Einstellungen: Einstellungen → Mover → «Folge mir ▸».</li>'
           '<li><b>Start / Stopp:</b> Knopf «▶ Start» auf der Seite (Handy), die QR-Karte «🎒 Folge mir an / aus» (Karten-Werkstatt) oder die Markier-Karte zeigen '
           '(Karte umdrehen und wieder zeigen = Stopp). Der Schutz pausiert, solange der Rover folgt: keine Alarme.</li>'
           '<li><b>Wer bist du?</b> Im Live-Bild auf dich tippen (grüner Rahmen). Wer die Markier-Karte hält, ist das Ziel. Ohne Wahl nimmt MoveEye die nächste Person.</li>'
           '<li><b>Fahren:</b> MoveEye merkt sich deine Spur und fährt genau dort, wo du gegangen bist – keine Abkürzung über Kurven. Abstand ab Werk 3 m (2–6 m). '
           'Bleibst du stehen, wartet er im Abstand. Nie schneller als Schritttempo (ab Werk 1,4 m/s); steil oder nahe an einem Hindernis langsamer; andere Leute in der Nähe: ab Werk langsam weiterfahren (wählbar: anhalten / normal).</li>'
           '<li><b>Anhalten (Push + Ton):</b> Hindernis vorne (Kamera: Personen, Tiere, Fahrzeuge; Abstandssensoren: alles), zu steil oder kippt seitlich, zu schwer für die Steigung, verloren. Verloren: er fährt langsam '
           'höchstens 20 m deiner Spur weiter (z. B. um eine Kurve), der Kopf sucht dich; findet er dich nicht, hält er an. Sieht er dich gleich wieder, geht es von selbst weiter; sind zwei Personen da, wartet er – tippe dich an oder zeige die Karte. Steht er zu steil, fahre ihn mit dem Mover-Stick weg (Hand geht immer vor), danach «▶ Weiter».</li>'
           '<li><b>Warnungen:</b> bist du weiter weg als 15 m (einstellbar), kommt ein Push. Akku tief: Push.</li>'
           '<li><b>Nacht:</b> das IR-Licht geht an, das Wärmebild hilft dich zu finden.</li>'
           '<li><b>Im Zweifel hält er:</b> Not-Aus, Störung oder Transportmodus beenden «Folge mir» ganz – nach «Freigeben» fährt nichts von selbst los, nur ein neuer Start. Kein Kamerabild, fehlende oder fehlerhafte Sensorwerte = Halt. Fährst du von Hand (Stick, Tasten, Controller), pausiert «Folge mir» – weiter erst mit «▶ Weiter» oder der Karte. Verloren: er fährt höchstens bis auf den eingestellten Abstand an deinen letzten Ort heran, nie näher. Danach nimmt er dich nur wieder auf, wenn du nahe an diesem Ort bist (ca. 3 m) und er dich an der Kleidung erkennt – nachts und bei einer fremden Person nie von selbst: «Bitte neu antippen oder Karte zeigen». Vorerst nur im Simulator (Mover simulieren): am echten Rover fehlen Abstandssensoren und Wegmessung. Quad: folgt mit dem Quad im Roboter-Labor (bis dahin gesperrt).</li>'
           '<li><b>Sicherheit:</b> ohne neuen Befehl hält der Rover nach 0,6 s von selbst an; Not-Aus hält ihn sofort. Hardware (Abstandssensoren, stärkerer Motortreiber für über 40 kg) kommt später – '
           'heute im Simulator ausprobieren (Mover simulieren, Last einstellen).</li></ul></section>'),
    "en": ('<section id="folge-mir" data-icon="🎒"><h2>Follow me</h2><ul>'
           '<li><b>What for:</b> the rover (Mover or Quad) drives behind you and carries luggage and equipment – on the trail, to the camp site, in the camp.</li>'
           '<li><b>Where:</b> More → On the go → «🎒 Follow me»; in the Pi window More → «🎒 Follow me ↗». Settings: Settings → Mover → «Follow me ▸».</li>'
           '<li><b>Start / stop:</b> the button «▶ Start» on the page (phone), the QR card «🎒 Follow me on / off» (card workshop) or show the marker card '
           '(turn the card away and show it again = stop). The protection pauses while the rover follows: no alarms.</li>'
           '<li><b>Who are you?</b> Tap on yourself in the live picture (green frame). Whoever holds the marker card is the target. Without a choice MoveEye takes the nearest person.</li>'
           '<li><b>Driving:</b> MoveEye remembers your trail and drives exactly where you walked – no short cuts over bends. Distance 3 m by default (2–6 m). '
           'When you stand, it waits at the distance. Never faster than walking pace (1.4 m/s by default); slower when steep or near an obstacle; other people near: slowly on by default (or stop / normal).</li>'
           '<li><b>Stops (push + sound):</b> obstacle ahead (camera: persons, animals, vehicles; distance sensors: everything), too steep or tilting, too heavy for the slope, lost. Lost: it drives on slowly along your trail for '
           'at most 20 m (e.g. round a bend), the head searches; if it does not find you, it stops. When it sees you again right away, it goes on by itself; with two persons it waits - tap on yourself or show the card. If it stands too steep, drive it away with the mover stick (the hand always goes first), then «▶ Continue».</li>'
           '<li><b>Warnings:</b> a push when you are further than 15 m away (adjustable), and when the battery is low.</li>'
           '<li><b>Night:</b> the infrared light goes on, the thermal camera helps to find you.</li>'
           '<li><b>When in doubt it stops:</b> the emergency stop, a fault or the transport mode end «Follow me» altogether – after «Release» nothing drives by itself, only a new start. No camera picture, missing or faulty sensor values = stop. If you drive by hand (stick, keys, controller), «Follow me» pauses – it goes on only with «▶ Continue» or the card. Lost: it comes at most up to the set distance to your last place, never nearer. After that it only takes you again when you are near that place (about 3 m) and it knows you by your clothes – at night and with a stranger never by itself: «tap on yourself again or show the card». For now only in the simulator (simulate the mover): the real rover has no distance sensors and no odometry yet. Quad: follows with the Quad in the robot lab (locked until then).</li>'
           '<li><b>Safety:</b> without a new command the rover stops by itself after 0.6 s; the emergency stop stops it at once. Hardware (distance sensors, a stronger motor driver for over 40 kg) comes later – '
           'try it in the simulator today (simulate the mover, set the load).</li></ul></section>'),
    "fr": ('<section id="folge-mir" data-icon="🎒"><h2>Suis-moi</h2><ul>'
           '<li><b>Pourquoi :</b> le rover (Mover ou Quad) te suit et porte bagages et équipement – sur le sentier, jusqu’au camping, au camp.</li>'
           '<li><b>Où :</b> Plus → En route → «🎒 Suis-moi» ; dans la fenêtre du Pi Plus → «🎒 Suis-moi ↗». Réglages : Réglages → Mover → «Suis-moi ▸».</li>'
           '<li><b>Démarrer / arrêter :</b> le bouton «▶ Start» sur la page (téléphone), la carte QR «🎒 Suis-moi marche / arrêt» ou montrer la carte de repère '
           '(la retourner et la remontrer = arrêt). La protection fait une pause pendant que le rover suit : pas d’alarmes.</li>'
           '<li><b>Qui es-tu ?</b> Touche-toi dans l’image en direct (cadre vert). Celui qui tient la carte de repère est la cible. Sans choix, MoveEye prend la personne la plus proche.</li>'
           '<li><b>Rouler :</b> MoveEye retient ta trace et roule exactement là où tu as marché – sans couper les virages. Distance 3 m par défaut (2–6 m). '
           'Si tu t’arrêtes, il attend à distance. Jamais plus vite que le pas (1,4 m/s par défaut) ; plus lent en pente ou près d’un obstacle ; d’autres personnes proches : lentement par défaut (ou s’arrêter / normal).</li>'
           '<li><b>Arrêts (push + son) :</b> obstacle devant (caméra : personnes, animaux, véhicules ; capteurs de distance : tout), trop raide ou bascule, trop lourd pour la pente, perdu. Perdu : il continue lentement sur ta trace '
           '20 m au plus (p. ex. dans un virage), la tête te cherche ; s’il ne te trouve pas, il s’arrête. S’il te revoit aussitôt, il repart tout seul ; s’il y a deux personnes, il attend – touche-toi ou montre la carte. S’il est arrêté en pente trop raide, déplace-le avec le stick du mover (la main est toujours prioritaire), puis «▶ Continuer».</li>'
           '<li><b>Alertes :</b> un push si tu es à plus de 15 m (réglable) et si la batterie est faible.</li>'
           '<li><b>Nuit :</b> la lumière infrarouge s’allume, la caméra thermique aide à te trouver.</li>'
           '<li><b>Dans le doute il s’arrête :</b> l’arrêt d’urgence, une panne ou le mode transport terminent «Suis-moi» – après «Libérer» rien ne repart tout seul, seulement un nouveau démarrage. Pas d’image de la caméra, valeurs des capteurs absentes ou erronées = arrêt. Si tu conduis à la main (stick, touches, manette), «Suis-moi» se met en pause – il ne repart qu’avec «▶ Continuer» ou la carte. Perdu : il s’approche au plus jusqu’à la distance réglée de ton dernier endroit, jamais plus près. Ensuite il ne te reprend que si tu es près de cet endroit (env. 3 m) et qu’il te reconnaît à tes vêtements – la nuit et avec un inconnu jamais tout seul : «touche-toi à nouveau ou montre la carte». Pour l’instant seulement dans le simulateur (simuler le mover) : le vrai rover n’a ni capteurs de distance ni mesure du chemin. Quad : suivra avec le Quad du labo de robots (bloqué jusque-là).</li>'
           '<li><b>Sécurité :</b> sans nouvelle commande le rover s’arrête seul après 0,6 s ; l’arrêt d’urgence l’arrête aussitôt. Le matériel (capteurs de distance, pilote moteur plus fort pour plus de 40 kg) viendra plus tard – '
           'essaie aujourd’hui dans le simulateur (simuler le mover, régler la charge).</li></ul></section>'),
    "it": ('<section id="folge-mir" data-icon="🎒"><h2>Seguimi</h2><ul>'
           '<li><b>A cosa serve:</b> il rover (Mover o Quad) ti segue e porta bagagli e attrezzatura – sul sentiero, al campeggio, nel campo.</li>'
           '<li><b>Dove:</b> Altro → In viaggio → «🎒 Seguimi»; nella finestra del Pi Altro → «🎒 Seguimi ↗». Impostazioni: Impostazioni → Mover → «Seguimi ▸».</li>'
           '<li><b>Avvio / stop:</b> il pulsante «▶ Start» sulla pagina (telefono), la carta QR «🎒 Seguimi acceso / spento» o mostrare la carta segnaposto '
           '(girarla e mostrarla di nuovo = stop). La protezione è in pausa mentre il rover segue: nessun allarme.</li>'
           '<li><b>Chi sei?</b> Tocca te stesso nell’immagine dal vivo (riquadro verde). Chi tiene la carta segnaposto è l’obiettivo. Senza scelta MoveEye prende la persona più vicina.</li>'
           '<li><b>Guida:</b> MoveEye ricorda la tua traccia e passa esattamente dove hai camminato – senza tagliare le curve. Distanza 3 m di fabbrica (2–6 m). '
           'Se ti fermi, aspetta alla distanza. Mai più veloce del passo (1,4 m/s di fabbrica); più lento in salita o vicino a un ostacolo; altre persone vicine: piano di fabbrica (o fermarsi / normale).</li>'
           '<li><b>Si ferma (push + suono):</b> ostacolo davanti (telecamera: persone, animali, veicoli; sensori di distanza: tutto), troppo ripido o si inclina, troppo pesante per la salita, perso. Perso: prosegue piano sulla tua traccia '
           'al massimo 20 m (p. es. dietro una curva), la testa ti cerca; se non ti trova, si ferma. Quando ti rivede subito, riparte da solo; con due persone aspetta – tocca te stesso o mostra la carta. Se è fermo su un tratto troppo ripido, spostalo con lo stick del mover (la mano ha sempre la precedenza), poi «▶ Continua».</li>'
           '<li><b>Avvisi:</b> un push se sei a più di 15 m (regolabile) e se la batteria è scarica.</li>'
           '<li><b>Notte:</b> la luce infrarossa si accende, la termocamera aiuta a trovarti.</li>'
           '<li><b>Nel dubbio si ferma:</b> l’arresto d’emergenza, un guasto o la modalità trasporto terminano «Seguimi» – dopo «Sblocca» niente riparte da solo, solo un nuovo avvio. Nessuna immagine della telecamera, valori dei sensori mancanti o errati = stop. Se guidi a mano (stick, tasti, controller), «Seguimi» va in pausa – riparte solo con «▶ Continua» o con la carta. Perso: si avvicina al massimo fino alla distanza impostata dal tuo ultimo posto, mai di più. Poi ti riprende solo se sei vicino a quel posto (circa 3 m) e ti riconosce dai vestiti – di notte e con un estraneo mai da solo: «tocca di nuovo te stesso o mostra la carta». Per ora solo nel simulatore (simulare il mover): al rover vero mancano i sensori di distanza e la misura del percorso. Quad: seguirà con il Quad del laboratorio dei robot (bloccato fino ad allora).</li>'
           '<li><b>Sicurezza:</b> senza nuovo comando il rover si ferma da solo dopo 0,6 s; l’arresto d’emergenza lo ferma subito. L’hardware (sensori di distanza, driver motore più forte per oltre 40 kg) arriverà più tardi – '
           'oggi provalo nel simulatore (simulare il mover, impostare il carico).</li></ul></section>'),
    "rm": ('<section id="folge-mir" data-icon="🎒"><h2>Suonda mai</h2><ul>'
           '<li><b>Per tge:</b> il rover (Mover u Quad) ta suonda e porta bagascha ed equipament – sin la senda, al camping, en il camp.</li>'
           '<li><b>Nua:</b> Dapli → En viadi → «🎒 Suonda mai»; en la fanestra dal Pi Dapli → «🎒 Suonda mai ↗». Parameters: Parameters → Mover → «Suonda mai ▸».</li>'
           '<li><b>Cumenzar / fermar:</b> il buttun «▶ Start» sin la pagina (telefon), la carta QR «🎒 Suonda mai en / ora» u mussar la carta da marcaziun '
           '(la volver e mussar danovamain = stop). La protecziun fa pausa durant ch’il rover suonda: nagins alarms.</li>'
           '<li><b>Tgi es ti?</b> Tutga tai en il maletg live (rom verd). Tgi che tegna la carta da marcaziun è la finamira. Senza tscherna prenda MoveEye la persuna la pli datiers.</li>'
           '<li><b>Ir:</b> MoveEye sa regorda da tes fastizs ed ida exactamain nua che ti es ì – senza scursanidas sur las curvas. Distanza 3 m da fabrica (2–6 m). '
           'Sche ti stas, spetga el en la distanza. Mai pli svelt che il pass (1,4 m/s da fabrica); pli plaun sch’igl è stip u datiers d’in impediment; autras persunas datiers: plaun da fabrica (u fermar / normal).</li>'
           '<li><b>Ferma (push + tun):</b> impediment davant (camera: persunas, animals, vehichels; sensurs da distanza: tut), memia stip u sa sbassa, memia grev per la stippa, pers. Pers: el cuntinuescha plaun sin tes fastizs '
           'maximalmain 20 m (p. ex. enturn ina curva), il chau ta tschertga; sch’el na ta chatta betg, ferma el. Sch’el ta vesa immediat puspè, cuntinuescha el sez; cun duas persunas spetga el – tutga tai u mussa la carta. Sch’el stat memia stip, al mova cun il stick dal mover (il maun va adina ordavant), lura «▶ Vinavant».</li>'
           '<li><b>Avertiments:</b> in push sche ti es pli che 15 m davent (reglabel) e sche l’accu è bass.</li>'
           '<li><b>Notg:</b> la glisch infracotschna s’envida, la camera termica gida da ta chattar.</li>'
           '<li><b>En cas da dubi ferma el:</b> il stop d’urgenza, in disturbi u il modus da transport termineschan «Suonda mai» – suenter «Deliberar» na va nagut da sez, mo in nov start. Nagin maletg da la camera, valurs dals sensurs che mancan u èn faussas = stop. Sche ti mainas a maun (stick, tastas, controller), fa «Suonda mai» pausa – vinavant vai pir cun «▶ Vinavant» u cun la carta. Pers: el s’avischina maximalmain fin a la distanza reglada a tes ultim lieu, mai pli datiers. Suenter ta prenda el mo puspè sche ti es datiers da quest lieu (ca. 3 m) ed el ta enconuscha vi da la vestgadira – la notg e tar ina persuna estra mai da sez: «tutga tai danovamain u mussa la carta». Per il mument mo en il simulatur (simular il mover): al rover real mancan ils sensurs da distanza e la mesiraziun dal viadi. Quad: suonda cun il Quad en il labor da robots (bloccà fin lura).</li>'
           '<li><b>Segirezza:</b> senza nov cumond ferma il rover sez suenter 0,6 s; il stop d’urgenza al ferma immediat. La hardware (sensurs da distanza, driver da motor pli ferm per sur 40 kg) vegn pli tard – '
           'emprova oz en il simulatur (simular il mover, reglar la chargia).</li></ul></section>'),
}


def _help_fm(doc, lang):
    if 'id="folge-mir"' in doc or not _HELP_FM.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_FM[lang] + doc[i:] if i >= 0 else doc


_hp_en_fm = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_fm > 0:
    HELP_PAGE = _help_fm(HELP_PAGE[:_hp_en_fm], "de") + _help_fm(HELP_PAGE[_hp_en_fm:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_fm(HELP_X[_L], _L)


# ---- self-test (no hardware, no network): the core drives a small world ------------------------------------------------------------
def fm_drive_world(path, speed=1.2, dt=0.1, kern=None, see=None, sens=None, T=None, full=0.8, track=0.74):
    """a tiny world for tests: you walk along path (list of (x, y), speed m/s), the rover drives with fm_tracks like the simulator.
    see(t, you, rover) -> False = not seen; sens(t, rover) -> sensors. -> (kern, log [(t, you, rover pose, v, w, state, why)])"""
    kern = kern or FmKern()
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    total = sum(seg)
    T = T or total / speed + 25.0
    R = [0.0, 0.0, 0.0]                                  # rover x, y, yaw°
    log, t = [], 0.0
    while t < T:
        s = min(total, t * speed)
        i, acc = 0, 0.0
        while i < len(seg) - 1 and acc + seg[i] < s:
            acc += seg[i]; i += 1
        k = (s - acc) / seg[i] if seg[i] else 0.0
        you = (path[i][0] + (path[i + 1][0] - path[i][0]) * k, path[i][1] + (path[i + 1][1] - path[i][1]) * k)
        dx, dy = you[0] - R[0], you[1] - R[1]
        obs = (math.degrees(_fm_ang(math.atan2(dx, dy) - math.radians(R[2]))), math.hypot(dx, dy))
        if see is not None and not see(t, you, R):
            obs = None
        v, w = kern.step(t, (R[0], R[1], R[2]), obs, sens(t, R) if sens else None)
        l, r = fm_tracks(v, w, full, track)
        vv = (l + r) / 2.0 * full
        om = (l - r) / track * min(full, 2.0)
        R[2] += math.degrees(om * dt)
        R[0] += vv * dt * math.sin(math.radians(R[2])); R[1] += vv * dt * math.cos(math.radians(R[2]))
        log.append((round(t, 2), you, tuple(R), v, w, kern.state, kern.why, list(kern.events)))
        kern.events = []
        t += dt
    return kern, log


def _fm_seg_dist(p, path):
    best = 9e9
    for a, b in zip(path, path[1:]):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        k = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2)) if L2 else 0.0
        best = min(best, math.hypot(p[0] - (ax + k * (bx - ax)), p[1] - (ay + k * (by - ay))))
    return best


def fm_selftest():
    path = [(0.0, 4.0), (0.0, 20.0), (12.0, 20.0), (12.0, 32.0)]     # straight, a right angle, again
    kern, log = fm_drive_world(path, 1.1)
    off = max(_fm_seg_dist(e[2][:2], [(0.0, 0.0)] + path) for e in log[30:])
    assert off < 0.9, f"the rover leaves your trail by {off:.2f} m (bends must not be cut)"
    end = log[-1]
    gap = math.dist(end[1], end[2][:2])
    assert 2.3 < gap < 3.8 and end[5] == "wait", f"at the end it waits at about 3 m: {gap:.2f} {end[5]}"
    assert max(e[3] for e in log) <= FM_VMAX_MAX + 1e-6, "never faster than walking pace"
    # lost (you walk faster than it drives, then out of sight): on along the trail - only up to the distance to your last place
    # (Prüfung G3) -, then halt (push + sound)
    kern2, log2 = fm_drive_world(path, 1.1, kern=FmKern(vmax=0.6), see=lambda t, y, r: t < 14.0)
    ks = [e[7] for e in log2 if e[7]]
    kinds = [x["k"] for ev in ks for x in ev]
    assert "lost" in kinds and any(x["k"] == "halt" and x["why"] == "lost" for ev in ks for x in ev), kinds
    lost_i = next(i for i, e in enumerate(log2) if any(x["k"] == "lost" for x in e[7]))
    moved = math.dist(log2[lost_i][2][:2], log2[-1][2][:2])
    assert 1.0 < moved <= FM_TRAIL_LOST_M + 1.0, f"lost: on along the trail ({moved:.1f} m), at most 20 m"
    assert log2[-1][3] == 0.0 and log2[-1][5] == "halt", "halted"
    near = min(math.dist(e[2][:2], kern2.tgt) for e in log2[lost_i:])
    assert near >= kern2.dist - 0.4, f"lost: never nearer to your last place than the distance ({near:.2f} m)"
    # lost at the very start of the odometer (0.0): the 20 m limit holds (Prüfung G6)
    k9 = FmKern(); k9.step(0.0, (0, 0, 0), (0.0, 60.0)); k9.step(2.0, (0, 0, 0))
    assert k9.lost_odo == 0.0 and k9.state == "lost", (k9.lost_odo, k9.state)
    k9.step(2.1, (0.0, 20.5, 0)); k9.step(2.2, (0.0, 20.6, 0))
    assert k9.state == "halt" and k9.why == "lost", "20 m along the trail while lost = halt (also from odometer 0.0)"
    # after «lost» nobody further than FM_REACQ_M from your last place is taken (Prüfung G4) - unless it is sure (the card)
    k9 = FmKern(); k9.step(0.0, (0, 0, 0), (0.0, 5.0)); k9.step(5.0, (0, 0, 0), (0.0, 9.0))
    assert math.dist(k9.tgt, (0.0, 5.0)) < 0.01, k9.tgt
    k9.step(5.1, (0, 0, 0), (0.0, 9.0), None, 0, True)
    assert k9.tgt[1] > 7.0, k9.tgt
    # broken sensor values never count as «free» (Prüfung G2); strict (the running mode): a missing field halts too
    for sens, why in (({"pitch": float("nan")}, "sensor"), ({"roll": "x"}, "sensor"), ({"obst": [float("nan"), 3.0, 0.3]}, "obstacle"),
                      ({"obst": [None, 3.0, 3.0]}, "obstacle"), ({"obst": "x"}, "sensor"), ({"pitch": 400.0}, "sensor"),
                      ({"obst": [3.0, 3.0, 3.0], "cam": float("inf")}, "obstacle")):
        k9 = FmKern(); k9.step(0.0, (0, 0, 0), (0.0, 6.0)); v, w = k9.step(0.1, (0, 0, 0), (0.0, 6.0), sens)
        assert (v, w) == (0.0, 0.0) and k9.state == "halt" and k9.why == why, (sens, k9.state, k9.why)
    full = {"obst": [3.0, 3.0, 3.0], "pitch": 0.0, "roll": 0.0, "stall": False}
    for miss in full:
        k9 = FmKern(strict=True); k9.step(0.0, (0, 0, 0), (0.0, 6.0), full)
        v, w = k9.step(0.1, (0, 0, 0), (0.0, 6.0), {k_: v_ for k_, v_ in full.items() if k_ != miss})
        assert (v, w) == (0.0, 0.0) and k9.why == "sensor", (miss, k9.state, k9.why)
    k9 = FmKern(strict=True); k9.step(0.0, (0, 0, 0), (0.0, 6.0), full); v, w = k9.step(0.1, (0, 0, 0), (0.0, 6.0), full)
    assert v > 0.0 and k9.state == "follow", (v, k9.state)
    v, w = k9.hold("camera", 0.2)
    assert (v, w) == (0.0, 0.0) and k9.state == "halt" and k9.why == "camera"
    # only in the simulation with its vehicle (Prüfung R1); the Quad locked until it is connected (G8)
    _c, _s, _e = {k_: CFG.get(k_) for k_ in ("sim_on", "servo_estop", "fm_vehicle", "mover_mode", "kopf_transport")}, dict(SIM), None
    try:
        CFG.update(sim_on=False, servo_estop=False, fm_vehicle="mover", mover_mode="auto", kopf_transport=False)
        if not servo_blocked():
            assert fm_block() == ("real", FM_SIM_ONLY) and fm_start("self-test") == (False, FM_SIM_ONLY), fm_block()
            CFG["sim_on"] = True; SIM.update(ok=True, mover=True, follower=False, mover_pose={"x": 0.0, "y": 0.0, "yaw": 0.0})
            assert fm_block() == ("", ""), fm_block()
            CFG["fm_vehicle"] = "quad"
            assert fm_block()[0] == "quad", fm_block()
            CFG["fm_vehicle"] = "mover"; CFG["servo_estop"] = True
            assert fm_block()[0] == "estop", fm_block()
    finally:
        CFG.update(_c); SIM.clear(); SIM.update(_s)
    # obstacle: halt, free again: on
    kern3, log3 = fm_drive_world(path, 1.1, sens=lambda t, r: {"obst": [3.0, 0.4 if 8.0 < t < 11.0 else 3.5, 3.0]})
    st = [e[5] for e in log3 if 8.2 < e[0] < 10.9]
    assert st and all(s == "halt" for s in st) and all(e[3] == 0.0 for e in log3 if 8.2 < e[0] < 10.9), st[:5]
    assert any(x["k"] == "resume" for e in log3 for x in e[7]), "on again when free"
    # steep / tilt / too heavy
    for sens, why in (({"pitch": 25.0}, "steep"), ({"roll": 20.0}, "tilt"), ({"stall": True}, "stall")):
        k4 = FmKern(); k4.step(0.0, (0, 0, 0), (0.0, 6.0)); v, w = k4.step(0.1, (0, 0, 0), (0.0, 6.0), sens)
        assert (v, w) == (0.0, 0.0) and k4.state == "halt" and k4.why == why, (why, k4.state, k4.why)
    # too far: one warning
    k5 = FmKern(warn=15.0); k5.step(0.0, (0, 0, 0), (0.0, 16.0))
    assert [e["k"] for e in k5.events].count("far") == 1
    # other people: ab Werk half speed, «stop» halts
    k6 = FmKern(others="stop"); k6.step(0.0, (0, 0, 0), (0.0, 8.0)); k6.step(0.1, (0, 0, 0), (0.0, 8.0), None, 1)
    assert k6.state == "halt" and k6.why == "others"
    k7a, k7b = FmKern(), FmKern()
    for k_ in (k7a, k7b):
        k_.step(0.0, (0, 0, 0), (0.0, 8.0))
    va, _w = k7a.step(0.1, (0, 0, 0), (0.0, 8.0), None, 0); vb, _w = k7b.step(0.1, (0, 0, 0), (0.0, 8.0), None, 1)
    assert vb <= va * 0.5 + 1e-6 and va > 0, (va, vb)
    # someone far from where you should be is not you
    k8 = FmKern(); k8.step(0.0, (0, 0, 0), (0.0, 5.0)); k8.step(0.1, (0, 0, 0), (60.0, 9.0))
    assert math.dist(k8.tgt, (0.0, 5.0)) < 0.01, k8.tgt
    # tracks like the simulator, stick within -1 … 1
    assert fm_tracks(0.8, 0.0) == (1.0, 1.0) and fm_tracks(0.0, 1.0)[0] > 0 > fm_tracks(0.0, 1.0)[1]
    vc, wc = fm_cmd(0.4, 0.3)
    assert 0 < vc <= 1 and 0 < wc <= 1
    # wiring
    assert fm_active in ARM_PAUSE_HOOKS and _fm_frame in ERK_FRAME_HOOKS and "follow" in KOPF_PRIO and QRK_CMDS.get("M")
    assert 'href="/folge"' in MORE_PAGE and 'id="folge-mir"' in HELP_PAGE and all('id="folge-mir"' in (HELP_X.get(x) or 'id="folge-mir"') for x in ("fr", "it", "rm"))
    assert all(k in DE for k in _HX_FM), "German texts"
    assert any(s[1] == "fm_dist" and s[3] == 2 and s[4] == 6 for s in SLIDERS) and CFG.get("fm_dist") is not None
    return ("trail (no short cut), 3 m wait, walking pace, lost: at most to the distance / 20 m + halt, obstacle, steep / tilt / heavy, broken "
            "sensors halt, only in the simulator, Quad locked, 15 m warning, other people, wiring")


SELFTEST_EXTRA.append(("Follow me «🎒 Folge mir» (639zzzzzzzzzzzzzzf)", fm_selftest))
'''
zd_exec(FM_PY and "\n" * 44 + FM_PY, "639zzzzzzzzzzzzzzf_folge_mir.py")   # FM_PY starts on line 45
