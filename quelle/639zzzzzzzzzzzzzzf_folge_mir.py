#@ MoveEye – Teil 639zzzzzzzzzzzzzzf: «🎒 Folge mir» (Besitzer 21.12.2026, Grill-me 22:54–23:00, Codewort 23:00) – MoveEye erkennt dich (im Live-Bild antippen oder Markier-Karte zeigen), merkt sich deine Spur und lässt den Rover (Mover oder Quad) genau deiner Spur nach im eingestellten Abstand hinter dir herfahren: Transportfahrzeug für Gepäck und Ausrüstung. Anhalten + Push + Ton bei Verlust / Hindernis / zu steil / zu schwer, der Kopf sucht dich, Tempo begrenzt (ab Werk nie schneller als Schritttempo), Warnung über 15 m, keine Alarme während der Fahrt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, web, push, fenster, simulator, programm
#@ Einstieg: FmKern (Spur merken und ihr folgen, ohne Hardware – der Test fährt damit), fm_start() / fm_stop() / fm_select() / fm_state(), _fm_frame() (ERK_FRAME_HOOKS, 415),
#@   _fm_loop() (10 × pro Sekunde: Lage, Sensoren, Befehl an mover_drive(v, w, "follow")), fm_tracks() / fm_cmd() (m/s + rad/s -> Ketten / Stick), fm_sim_state() (Zustand «follow» an den Simulator, 290),
#@   fm_qr() (QR-Karte «M», 639zzp), fm_card_flip() (Markier-Karte umdrehen = Stopp, 639zzzzm), _639zzzzzzzzzzzzzzf_routes() (ROUTE_HOOKS: /folge, /api/folge GET / POST), _ra_639zzzzzzzzzzzzzzf (ROLE_HOOKS: Recht «head»),
#@   _pf_fm() (PAGE_FILTERS), fm_tk_open() (TK_MORE_PAGES), Hooks ARM_PAUSE_HOOKS (130) / KOPF_CLAIM_HOOKS / KOPF_BLOCK_HOOKS (162)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/folge_mir_test.py, werkzeuge/folge_mir_sim_test.py, werkzeuge/folge_mir_test.gd, fm_selftest
#@ Entscheide: (Besitzer 21.12.2026, Grill-me, Codewort) Erkennung: Antippen im Live-Bild + Markier-Karte · Abstand einstellbar 2–6 m, ab Werk 3 m ·
#@   Verloren / Hindernis: Anhalten + Push, Kopf sucht dich, Tempo begrenzt, Ton bei Halt · Fahrzeug: Mover und Quad wählbar · Last über 40 kg
#@   (heutiger Motortreiber zu schwach; im Simulator gerechnet) · Start / Stopp: Knopf im Handy, QR- oder Markier-Karte · genau deiner Spur nach ·
#@   du stehst: im Abstand warten · Hindernisse: Kamera vorne, Abstandssensoren, Neigung und Kippen · andere Leute: wählbar, ab Werk langsam
#@   weiterfahren · Software + Simulator, Hardware später · Nacht: IR-Licht und Wärmebild · Akku: Warnung aufs Handy · Wachen: nein, nur folgen ·
#@   Kurve: deiner Spur weiter folgen, höchstens ca. 20 m, sonst Halt + Push · zu weit: einstellbar, ab Werk 15 m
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
#     zu Ende oder schon FM_TRAIL_LOST_M gefahren. Verloren = FM_LOST_S nicht gesehen: der Rover fährt langsam weiter deiner Spur nach,
#     der Kopf sucht dich (schwenkt um die letzte Richtung). Siehst du MoveEye wieder, geht es von selbst weiter.
#   * Sicherheit: der Totmann des Movers bleibt (070: ohne Befehl 0,6 s = Stopp) – stirbt diese Schleife, hält der Rover. Not-Aus hält ihn.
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
FM_HALT_TEXT = {"lost": "I lost you - stopped", "obstacle": "Obstacle ahead - stopped", "steep": "Too steep - stopped",
                "tilt": "Tilting to the side - stopped", "stall": "Too heavy for this slope - stopped", "others": "Other people - waiting"}


def _fm_ang(a):
    """an angle in radians to -pi … pi"""
    return (a + math.pi) % (2.0 * math.pi) - math.pi


class FmKern:
    """«Folge mir» without hardware: remember your trail and follow it. pose = (x, y, yaw°) with x = right, y = forward of the start,
    yaw + = turned right; obs = (bearing° relative to the rover, + = right; distance m) or None; sens = {obst [l, m, r], pitch, roll,
    stall}. step() -> (v m/s, w rad/s, + = turn right); self.events: what happened ([{"k": halt | resume | lost | found | far, "why"}])."""

    def __init__(self, dist=3.0, warn=15.0, vmax=1.4, others="slow"):
        self.dist, self.warn, self.vmax, self.others = float(dist), float(warn), min(FM_VMAX_MAX, float(vmax)), str(others)
        self.reset()

    def reset(self):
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
    def step(self, t, pose, obs=None, sens=None, others=0):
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
            if self.tgt is not None and self.tgt_t is not None:
                allow = FM_JUMP_M + 2.0 * max(0.0, t - self.tgt_t)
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
        # 3. safety first: tilt, steep, too heavy, obstacle (each halts; they clear by themselves)
        pitch, roll = abs(float(sens.get("pitch") or 0.0)), abs(float(sens.get("roll") or 0.0))
        ob = [float(x) for x in (sens.get("obst") or []) if x is not None]
        obmin = min(ob) if ob else 9.9
        stop = ""
        if roll > FM_ROLL_STOP:
            stop = "tilt"
        elif pitch > FM_STEEP_STOP:
            stop = "steep"
        elif sens.get("stall"):
            stop = "stall"
        elif obmin < FM_OBST_STOP:
            stop = "obstacle"
        if stop:
            self.clear_t = None
            self._halt(stop, t)
            self.v = self.w = 0.0
            return 0.0, 0.0
        if self.state == "halt" and self.why in ("tilt", "steep", "stall", "obstacle"):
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
        # 4. lost: on along the trail (at most FM_TRAIL_LOST_M, slower), then halt
        vmax = self.vmax
        want = self.dist
        if lost:
            if self.odo - (self.lost_odo or self.odo) > FM_TRAIL_LOST_M:
                self._halt("lost", t)
            elif self.gap is not None and self.gap < 1.0:
                self._halt("lost", t)                        # at your last place and still not seen
            if self.state == "halt":
                self.v = self.w = 0.0
                return 0.0, 0.0
            self.state, self.why = "lost", ""
            vmax *= FM_LOST_SPEED
            want = 0.8                                       # up to where you were last seen (round the corner)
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
        if e <= 0.15 or (not lost and self.dist_now is not None and self.dist_now < want * 0.6):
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
      "search_t": 0.0, "last_b": 0.0, "events": deque(maxlen=20), "veh_ok": False}


def fm_active():
    return bool(FM["on"])


def fm_vehicle():
    """(name, {full, track}) of the chosen vehicle - the simulator tells its own speed and track width"""
    n = "quad" if CFG.get("fm_vehicle") == "quad" else "mover"
    d = dict(FM_VEH[n])
    p = SIM.get("mover_pose") if CFG.get("sim_on") and SIM.get("ok") else None
    if isinstance(p, dict):
        if p.get("vmax"):
            d["full"] = max(0.1, float(p["vmax"]))
        if p.get("track"):
            d["track"] = max(0.1, float(p["track"]))
    return n, d


def fm_vehicle_ok():
    """can MoveEye drive now? (mover found / simulated; in the simulation it can switch the mover on itself)"""
    if CFG.get("servo_estop"):
        return False, "emergency stop"
    if MOVER.get("avail") and not MOVER.get("test"):
        return True, ""
    if CFG.get("sim_on") and SIM.get("ok"):
        return True, ""
    return False, "no vehicle: no motor driver found (Settings › Mover) and no simulator"


def _fm_pose(now):
    """(x, y, yaw°, odo) and the sensors: simulator = its mover_pose; real = counted from the tracks (no odometry yet)"""
    p = SIM.get("mover_pose") if CFG.get("sim_on") and SIM.get("ok") and time.time() - float(SIM.get("t") or 0) < 1.5 else None
    if isinstance(p, dict) and "x" in p and "y" in p and "yaw" in p:
        return (float(p["x"]), float(p["y"]), float(p["yaw"]), float(p.get("odo") or 0.0)), \
            {"obst": p.get("obst"), "pitch": p.get("pitch"), "roll": p.get("roll"), "stall": bool(p.get("stall")), "load_kg": p.get("load_kg")}, "sim"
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


def _fm_pick(cands, kern, pose):
    """which seen person is you: the chosen track, else the one nearest to where you should be, else (start) the nearest"""
    if not cands:
        return None
    if FM["tid"] is not None:
        for c in cands:
            if c["id"] == FM["tid"]:
                return c
        if kern is None or kern.tgt is None:
            return None                                    # you were chosen but are not in the picture: never take somebody else
    if kern is not None and kern.tgt is not None and pose is not None:
        allow = min(12.0, 2.5 + 1.8 * max(0.0, time.time() - (kern.tgt_t or 0.0)))   # you may have walked on meanwhile
        near = [c for c in cands if math.dist(kern.world(pose, c["obs"]), kern.tgt) <= allow]
        if len(near) == 1:                                 # two possible persons: rather wait (tap or show the card) than follow a stranger
            FM["tid"] = near[0]["id"]
            return near[0]
        return None
    best = min(cands, key=lambda c: c["obs"][1])
    FM["tid"] = best["id"]
    return best


def _fm_frame(persons, ai_boxes, pw, ph, t0):
    """415 ERK_FRAME_HOOKS: every picture - the persons for the page (antippen), and while following: you (direction + distance),
    the others, the head aims at you"""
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
            FM["tid"] = c["id"]; FM["tap"] = None
            if FM["kern"] is not None:
                FM["kern"].reset()
            log_event("servo", f"Follow me: person #{c['id']} chosen (tapped)")
        elif time.time() - tap[2] > 3.0:
            FM["tap"] = None
    _fm_card_pick(cands, pw, ph)
    if not FM["on"]:
        return
    kern = FM["kern"]
    me = _fm_pick(cands, kern, FM.get("pose"))
    FM["cam_obst"] = _fm_cam_obst(cands, me, pw, ph, pan_pct); FM["cam_obst_t"] = time.time()
    card = _fm_card_obs(pan_pct) if me is None else None
    if card is not None:                                   # the marker card is seen, the person not (far, dark, covered): the card is you
        FM["obs"], FM["obs_t"], FM["src"], FM["last_b"] = card[0], time.time(), "card", card[0][0]
        _fm_aim(card[1], card[2])
        FM["others"] = sum(1 for c in cands if c["d"] < FM_OTHER_M)
        return
    if me is None:
        th = ERK.get("thermal")                            # night: a warm body of the thermal camera (232) when the camera sees nobody
        if th and t0 - th[2] < 0.6 and CFG.get("fm_night", True):
            bx, by, bw, bh = th[0]
            FM["obs"] = (_fm_pan_deg(pan_pct) + (bx + bw / 2.0 - 0.5) * cam_fov()[0], th[1]); FM["obs_t"] = time.time(); FM["src"] = "thermal"
            _fm_aim(bx + bw / 2.0, by + bh * 0.4)
        FM["others"] = sum(1 for c in cands if c["d"] < FM_OTHER_M)
        return
    FM["obs"], FM["obs_t"], FM["src"] = me["obs"], time.time(), "camera"
    FM["last_b"] = me["obs"][0]
    FM["others"] = sum(1 for c in cands if c["id"] != me["id"] and c["d"] < FM_OTHER_M)
    b = me["box"]
    _fm_aim((b[0] + b[2] / 2.0) / pw, (b[1] + b[3] * 0.4) / ph)


FM_OBJ_H = {"dog": 0.5, "cat": 0.25, "sheep": 0.8, "cow": 1.4, "horse": 1.6, "bicycle": 1.0, "motorcycle": 1.1, "car": 1.5, "truck": 2.5,
            "bus": 3.0, "bench": 0.9, "chair": 0.9}   # m: about how tall (distance from the size); no backpack - you carry it


def _fm_cam_obst(cands, me, pw, ph, pan_pct):
    """obstacle seen by the camera (owner: «Kamera vorne»): another person or a thing the AI knows, straight ahead of the rover
    (±20°) -> free metres in front of it, or None. A stone or a branch the AI does not know: only the distance sensors"""
    ds = [c["d"] for c in cands if (me is None or c["id"] != me["id"]) and abs(c["obs"][0]) < 20.0]
    w = WATCH_REF.get("w")
    for o in list(getattr(getattr(w, "ai", None), "objects", None) or []):
        try:
            h = FM_OBJ_H.get(COCO_LABELS.get(o[5]))
            d = person_dist_m(o[3], ph) if h else None
            if d is not None and abs(_fm_box_obs(o[:4], pw, ph, d, pan_pct)[0]) < 20.0:
                ds.append(d * h / PERSON_H_M)
        except (TypeError, IndexError, ValueError):
            pass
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
    if hit:
        FM["tid"] = hit[0]["id"]
    if not FM["on"] and CFG.get("fm_card", True) and time.time() - FM["stop_t"] > 20.0 and time.time() - float(s.get("t0") or 0) < 3.0 \
            and not s.get("fm_seen"):
        s["fm_seen"] = True
        if MOVER.get("avail") and not MOVER.get("test") and not CFG.get("servo_estop"):   # (a card never switches the mover of the simulator on)
            fm_start("marker card")


def fm_card_flip():
    """639zzzzm mk_mark: turning the card away and back while «Folge mir» runs = stop (no taught point) -> True"""
    if not FM["on"]:
        return False
    fm_stop("marker card (turned)")
    return True


def fm_qr(card, who="QR card"):
    """QR card «M»: «Folge mir» on / off -> (ok, English message)"""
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
    """«Folge mir» on -> (ok, English error)"""
    ok, err = fm_vehicle_ok()
    if not ok:
        return False, err
    if not (CFG.get("detection_on") and CFG.get("ai_enabled")):
        return False, "the person detection (AI) is off - Follow me cannot see you"
    with FM["lock"]:
        if FM["on"]:
            return True, ""
        FM.update(on=True, by=str(who)[:60], t0=time.time(), state="search", why="", obs=None, obs_t=0.0, batt_warned=False,
                  dr=[0.0, 0.0, 0.0, 0.0], dr_t=0.0, search_t=0.0, msg="")
        FM["grav0"] = FM["cam_obst"] = None
        if tid is not None:
            FM["tid"] = tid
        elif not any(p_["id"] == FM["tid"] for p_ in FM["persons"]):
            FM["tid"] = None                               # an old choice from before
        FM["kern"] = FmKern(CFG.get("fm_dist", 3.0), CFG.get("fm_warn", 15), CFG.get("fm_vmax", 1.4), CFG.get("fm_others", "slow"))
        FM["seq"] += 1
        seq = FM["seq"]
    _fm_night()                                            # night: infrared light while following (owner: «mit IR-Licht und Wärmebild»)
    if CFG.get("sim_on"):
        mover_sim_wake()
    threading.Thread(target=_fm_loop, args=(seq,), daemon=True, name="folge-mir").start()
    log_event("sys", f"Follow me ON ({who}) - {CFG.get('fm_vehicle', 'mover')}, distance {CFG.get('fm_dist')} m; protection pauses")
    _fm_beep("start")
    return True, ""


def fm_stop(who="web", why=""):
    with FM["lock"]:
        if not FM["on"]:
            return False
        FM.update(on=False, state="off", why="", stop_t=time.time(), obs=None, tap=None)
        FM["seq"] += 1
    try:
        mover_drive(0.0, 0.0, "follow")
    except Exception:
        pass
    if FM.get("ir_was") is not None:
        light_set("ir", FM["ir_was"]); FM["ir_was"] = None
    log_event("sys", f"Follow me OFF ({who}{' - ' + why if why else ''})")
    _fm_beep("stop")
    return True


def fm_select(x=None, y=None, tid=None):
    """choose you: a tap on the live picture (0..1) or a track id"""
    if tid is not None:
        if not any(p["id"] == tid for p in FM["persons"]):
            return False, "this person is not in the picture any more"
        FM["tid"] = tid
        if FM["kern"] is not None:
            FM["kern"].reset()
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
        if why != "others":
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
    """10 × a second while «Folge mir» runs: where the rover is, what it senses, where you are -> the command. Ends -> the rover stops
    (and the Totmann of 070 stops it anyway 0.6 s after the last command)"""
    try:
        while FM["on"] and FM["seq"] == seq:
            t0 = time.time()
            kern = FM["kern"]
            pose, sens, src = _fm_pose(t0)
            FM["pose"] = pose
            kern.dist, kern.warn, kern.others = float(CFG.get("fm_dist", 3.0)), float(CFG.get("fm_warn", 15)), str(CFG.get("fm_others", "slow"))
            kern.vmax = min(FM_VMAX_MAX, float(CFG.get("fm_vmax", 1.4)))
            obs = FM["obs"] if FM["obs"] is not None and t0 - FM["obs_t"] < 0.5 else None
            if FM.get("cam_obst") is not None and t0 - float(FM.get("cam_obst_t") or 0) < 1.0:
                sens["obst"] = [x for x in (sens.get("obst") or []) if x is not None] + [FM["cam_obst"]]
            if t0 - float(FM.get("night_t") or 0) > 10.0:
                FM["night_t"] = t0
                _fm_night()
            v, w = kern.step(t0, pose, obs, sens, FM["others"] if obs is not None else 0)
            for e in kern.events:
                _fm_event(e)
            kern.events = []
            ok, why = fm_vehicle_ok()
            _n, veh = fm_vehicle()
            vc, wc = fm_cmd(v, w, veh["full"], veh["track"]) if ok else (0.0, 0.0)
            drove = mover_drive(vc, wc, "follow")
            FM.update(state=kern.state, why=kern.why, v=v, w=w, veh_ok=bool(ok and drove), msg="" if ok else why, pose_src=src)
            if kern.state in ("lost",) or (kern.state == "halt" and kern.why == "lost"):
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
    """290 sim_state «follow»: the simulator drives the chosen vehicle (Mover / Quad) with v / w"""
    if not FM["on"]:
        return {"on": False}
    return {"on": True, "vehicle": "quad" if CFG.get("fm_vehicle") == "quad" else "mover", "v": round(float(FM["v"]), 3),
            "w": round(float(FM["w"]), 3), "st": FM["state"]}


FM_STATE_TEXT = {"off": "off", "search": "looking for you", "follow": "follows you", "wait": "waits at the distance",
                 "lost": "lost - follows your trail", "halt": "stopped"}


FM_EV_TEXT = {"resume": "drives on", "lost": "lost - follows your trail", "found": "sees you", "far": "you are too far away"}


def fm_state(lang=None):
    L = norm_lang(lang)
    k = FM["kern"]
    ok, err = fm_vehicle_ok()
    st = FM["state"] if FM["on"] else "off"
    return {"ok": True, "on": FM["on"], "state": st, "state_txt": tr(FM_STATE_TEXT.get(st, st), L), "why": FM["why"] if FM["on"] else "",
            "why_txt": tr(FM_HALT_TEXT.get(FM["why"], ""), L) if FM["on"] and FM["why"] else "",
            "dist": round(k.dist_now, 1) if FM["on"] and k is not None and k.dist_now is not None else None,
            "gap": round(k.gap, 1) if FM["on"] and k is not None and k.gap is not None else None,
            "trail": len(k.trail) if FM["on"] and k is not None else 0, "v": round(float(FM["v"]), 2), "tid": FM["tid"],
            "persons": FM["persons"] if time.time() - float(FM.get("pt") or 0) < 2.0 else [], "src": FM["src"],
            "vehicle": "quad" if CFG.get("fm_vehicle") == "quad" else "mover", "vehicle_ok": ok, "vehicle_err": tr(err, L) if err else "",
            "slow": round(fm_vehicle()[1]["full"] * 3.6, 1) if fm_vehicle()[1]["full"] < 1.2 else None,
            "set": {k_: CFG.get(k_) for k_ in FM_DEF}, "by": FM["by"],
            "events": [dict(e, txt=tr(FM_HALT_TEXT.get(e["why"], e["k"]), L) if e["k"] == "halt" else tr(FM_EV_TEXT.get(e["k"], e["k"]), L)) for e in list(FM["events"])[:5]]}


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
        return [("mover", tr("Mover (tracked vehicle)")), ("quad", tr("Quad (four wheels)"))]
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
main{padding:16px;max-width:760px;margin:0 auto;box-sizing:border-box}
.fm-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600;margin:0 0 4px}
#fm-title{margin:0 0 8px;font-size:20px}
.fm-card{border:1px solid var(--line);border-radius:14px;background:var(--panel);padding:12px 14px;margin:0 0 12px}
.fm-st{display:flex;align-items:center;gap:10px;font-size:17px;font-weight:700;overflow-wrap:anywhere}
.fm-st i{font-style:normal;font-size:26px}
.fm-sub{font-size:13px;color:var(--mut);margin:6px 0 0;overflow-wrap:anywhere}.fm-sub.warn{color:var(--yel)}
.fm-go{width:100%;min-height:56px;font-size:18px;font-weight:700;border-radius:14px;margin:0 0 12px}
.fm-go.on{background:#d33;color:#fff;border-color:#d33}
.fm-pic{position:relative;width:100%;border-radius:12px;overflow:hidden;background:#111;aspect-ratio:16/9;touch-action:manipulation;cursor:crosshair}
.fm-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;display:block;-webkit-user-drag:none}
.fm-box{position:absolute;border:2px solid #fff;border-radius:4px;box-shadow:0 0 0 1px rgba(0,0,0,.5);pointer-events:none}
.fm-box.sel{border:3px solid #33d17a}
.fm-box b{position:absolute;left:0;top:-20px;font-size:12px;background:rgba(0,0,0,.6);color:#fff;padding:1px 5px;border-radius:5px;white-space:nowrap}
.fm-hint{font-size:13px;color:var(--mut);margin:6px 0 12px}
.fm-row{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.fm-row a,.fm-row button{min-height:44px}
.fm-ev{list-style:none;margin:0;padding:0;font-size:13px}.fm-ev li{padding:5px 0;border-top:1px solid var(--line);overflow-wrap:anywhere}
.fm-safe{font-size:13px;color:var(--mut);line-height:1.5}.fm-safe li{margin:2px 0}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main>
  <a class="fm-back" href="/more" id="fm-back">‹ More</a>
  <h2 id="fm-title">🎒 Follow me</h2>
  <div class="fm-card"><div class="fm-st"><i id="fm-ic">⏸</i><span id="fm-st">…</span></div><div class="fm-sub" id="fm-sub"></div></div>
  <button type="button" class="fm-go" id="fm-go">▶ Start</button>
  <div class="fm-pic" id="fm-pic"><img id="fm-img" alt="" draggable="false"></div>
  <p class="fm-hint" id="fm-hint" data-i18n="Tap on yourself in the picture - the green frame is the person the rover follows.">Tap on yourself in the picture - the green frame is the person the rover follows.</p>
  <div class="fm-row"><a class="btn sec" id="fm-set" href="/settings?setting=fm_dist">⚙ <span data-i18n="Settings">Settings</span></a></div>
  <div class="fm-card"><b data-i18n="Last messages">Last messages</b><ul class="fm-ev" id="fm-ev"></ul></div>
  <ul class="fm-safe" id="fm-safe">
    <li data-i18n="Never faster than walking pace; it stops by itself without a command (0.6 s).">Never faster than walking pace; it stops by itself without a command (0.6 s).</li>
    <li data-i18n="It stops at obstacles, when too steep, when tilting and when it lost you - with a push and a sound.">It stops at obstacles, when too steep, when tilting and when it lost you - with a push and a sound.</li>
    <li data-i18n="While it follows you, MoveEye does not guard (no alarms).">While it follows you, MoveEye does not guard (no alarms).</li>
  </ul>
</main>
<script>
/*COMMON*/
/*FMDE*/
if (window.MWBAU) MWBAU.warte("seite");
(async () => {
  try {
  await initAppearance();
  const $i = id => document.getElementById(id);
  const IC = {off: "⏸", search: "🔎", follow: "🎒", wait: "🧍", lost: "❓", halt: "⛔"};
  let S = null, busy = false;
  $i("fm-back").textContent = "‹ " + t("More"); $i("fm-title").textContent = "🎒 " + t("Follow me");
  function paint() {
    if (!S) return;
    $i("fm-ic").textContent = IC[S.state] || "🎒";
    let st = S.state_txt;
    if (S.on && S.why_txt) st += " – " + S.why_txt;
    $i("fm-st").textContent = st;
    const sub = [];
    if (S.on && S.dist != null) sub.push(t("distance") + " " + S.dist + " m");
    if (S.on && S.v) sub.push(Math.round(S.v * 36) / 10 + " km/h");
    sub.push((S.vehicle === "quad" ? "🛻 " + t("Quad (four wheels)") : "🚜 " + t("Mover (tracked vehicle)")));
    if (S.vehicle_ok && S.slow) sub.push(t("drives at most") + " " + S.slow + " km/h – " + t("walk slowly"));
    if (!S.vehicle_ok && S.vehicle_err) sub.push("⚠ " + S.vehicle_err);
    $i("fm-sub").textContent = sub.join(" · "); $i("fm-sub").classList.toggle("warn", !S.vehicle_ok);
    const go = $i("fm-go"); go.textContent = S.on ? "■ " + t("Stop") : "▶ " + t("Start"); go.classList.toggle("on", !!S.on);
    go.disabled = !S.on && !S.vehicle_ok;
    const pic = $i("fm-pic"); pic.querySelectorAll(".fm-box").forEach(b => b.remove());
    (S.persons || []).forEach(p => { const b = document.createElement("div"); b.className = "fm-box" + (p.id === S.tid ? " sel" : "");
      b.style.left = (p.box[0] * 100) + "%"; b.style.top = (p.box[1] * 100) + "%"; b.style.width = (p.box[2] * 100) + "%"; b.style.height = (p.box[3] * 100) + "%";
      const l = document.createElement("b"); l.textContent = (p.id === S.tid ? "🎒 " : "") + "~" + p.d + " m"; b.appendChild(l); pic.appendChild(b); });
    const ev = $i("fm-ev"); ev.textContent = "";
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

        def tick():
            if not w.winfo_exists():
                return
            s = fm_state()
            lab.config(text=("🎒 " if s["on"] else "⏸ ") + s["state_txt"] + (" – " + s["why_txt"] if s["why_txt"] else ""))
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
    "While it follows you, MoveEye does not guard (no alarms).": ("Während er dir folgt, wacht MoveEye nicht (keine Alarme).",
                                                                 "Pendant qu’il te suit, MoveEye ne surveille pas (pas d’alarmes).",
                                                                 "Mentre ti segue, MoveEye non sorveglia (nessun allarme).",
                                                                 "Durant ch’el ta suonda, na survegla MoveEye betg (nagins alarms)."),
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
           'höchstens 20 m deiner Spur weiter (z. B. um eine Kurve), der Kopf sucht dich; findet er dich nicht, hält er an. Sieht er dich wieder, geht es von selbst weiter; sind zwei Personen da, wartet er – tippe dich an oder zeige die Karte. Steht er zu steil, fahre ihn mit dem Mover-Stick weg (Hand geht immer vor).</li>'
           '<li><b>Warnungen:</b> bist du weiter weg als 15 m (einstellbar), kommt ein Push. Akku tief: Push.</li>'
           '<li><b>Nacht:</b> das IR-Licht geht an, das Wärmebild hilft dich zu finden.</li>'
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
           'at most 20 m (e.g. round a bend), the head searches; if it does not find you, it stops. When it sees you again, it goes on by itself; with two persons it waits - tap on yourself or show the card. If it stands too steep, drive it away with the mover stick (the hand always goes first).</li>'
           '<li><b>Warnings:</b> a push when you are further than 15 m away (adjustable), and when the battery is low.</li>'
           '<li><b>Night:</b> the infrared light goes on, the thermal camera helps to find you.</li>'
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
           '20 m au plus (p. ex. dans un virage), la tête te cherche ; s’il ne te trouve pas, il s’arrête. S’il te revoit, il repart tout seul ; s’il y a deux personnes, il attend – touche-toi ou montre la carte. S’il est arrêté en pente trop raide, déplace-le avec le stick du mover (la main est toujours prioritaire).</li>'
           '<li><b>Alertes :</b> un push si tu es à plus de 15 m (réglable) et si la batterie est faible.</li>'
           '<li><b>Nuit :</b> la lumière infrarouge s’allume, la caméra thermique aide à te trouver.</li>'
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
           'al massimo 20 m (p. es. dietro una curva), la testa ti cerca; se non ti trova, si ferma. Quando ti rivede, riparte da solo; con due persone aspetta – tocca te stesso o mostra la carta. Se è fermo su un tratto troppo ripido, spostalo con lo stick del mover (la mano ha sempre la precedenza).</li>'
           '<li><b>Avvisi:</b> un push se sei a più di 15 m (regolabile) e se la batteria è scarica.</li>'
           '<li><b>Notte:</b> la luce infrarossa si accende, la termocamera aiuta a trovarti.</li>'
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
           'maximalmain 20 m (p. ex. enturn ina curva), il chau ta tschertga; sch’el na ta chatta betg, ferma el. Sch’el ta vesa puspè, cuntinuescha el sez; cun duas persunas spetga el – tutga tai u mussa la carta. Sch’el stat memia stip, al mova cun il stick dal mover (il maun va adina ordavant).</li>'
           '<li><b>Avertiments:</b> in push sche ti es pli che 15 m davent (reglabel) e sche l’accu è bass.</li>'
           '<li><b>Notg:</b> la glisch infracotschna s’envida, la camera termica gida da ta chattar.</li>'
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
    # lost behind a corner: drives on along the trail, then halts (push + sound)
    kern2, log2 = fm_drive_world(path, 1.1, see=lambda t, y, r: t < 14.0)
    ks = [e[7] for e in log2 if e[7]]
    kinds = [x["k"] for ev in ks for x in ev]
    assert "lost" in kinds and any(x["k"] == "halt" and x["why"] == "lost" for ev in ks for x in ev), kinds
    lost_i = next(i for i, e in enumerate(log2) if any(x["k"] == "lost" for x in e[7]))
    moved = math.dist(log2[lost_i][2][:2], log2[-1][2][:2])
    assert 1.0 < moved <= FM_TRAIL_LOST_M + 1.0, f"lost: on along the trail ({moved:.1f} m), at most 20 m"
    assert log2[-1][3] == 0.0 and log2[-1][5] == "halt", "halted"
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
    return "trail (no short cut), 3 m wait, walking pace, lost 20 m + halt, obstacle, steep / tilt / heavy, 15 m warning, other people, wiring"


SELFTEST_EXTRA.append(("Follow me «🎒 Folge mir» (639zzzzzzzzzzzzzzf)", fm_selftest))
'''
zd_exec(FM_PY and "\n" * 36 + FM_PY, "639zzzzzzzzzzzzzzf_folge_mir.py")   # FM_PY starts on line 37
