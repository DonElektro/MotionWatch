#@ MoveEye – Teil 639zzzzzzzzl: Licht-Pause – weisses und Infrarot-Licht höchstens light_max_min Minuten am Stück, dann eine Pause zum Abkühlen (Gehäuse v6, ILS-Sterne ohne grossen Kühlkörper); bei Alarm kurz trotz Pause (light_alarm_s); letzte Hülle um lights_tick(), bleibt in der Hauptdatei. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: _um_639zzzzzzzzl() (CFG_MIGRATIONS), _tcf_639zzzzzzzzl() (TEXT_CHOICE_FILTERS), lp_limits(), lp_until(), lp_filter()
#@ Überschreibt: App._tk_extras (639zzzzz_akku_luecken), lights_tick (639zzzzzg)
#@ Startet: –
#@ Tests: werkzeuge/licht_pause_test.py, lp_selftest
#@ Entscheide: Licht höchstens N Minuten am Stück, dann Pause (Besitzer 05.12.2026); «Auto: nachts bei Bewegung» – IR nur bei Bewegung (06.12.2026)

# ---------------------------------------------------------------------------------------------------------------------------------
# 639zzzzzzzzl (Besitzer 05.12.2026): Licht höchstens N Minuten am Stück, dann eine Pause zum Abkühlen.
#   Gehäuse v6 trägt die zwei ILS-Sterne (je ca. 2 W) auf einem kleinen Alu-Klotz ohne grossen Kühlkörper: in 5 Min. wird er
#   ca. 8 K (ein Stern) bzw. 16 K (beide) wärmer, im Dauerbetrieb viel zu heiss. Darum für das weisse Licht und das Infrarot-Licht
#   (PCA9685 Kanal 2 / 3 oder GPIO, nur ein / aus): höchstens light_max_min am Stück, danach aus und Pause – so lange, wie es an
#   war, mindestens light_pause_min. Bei einem Alarm darf das Licht trotz Pause kurz an (light_alarm_s); jede Sekunde davon
#   verlängert die Pause. Gilt für ALLE Wege, die Licht schalten (Web, Fenster, Blinki / Claude-Steuern, Gehtest, Zeitpläne, QR,
#   Knöpfe, Abschrecken, Disco, Morse, SOS, Gäste-Licht): sie alle enden in lights_tick() – diese Hülle ist die letzte davor.
#   «Am Stück» als Wärme-Zähler: an = +1 s pro s, aus = −(Grenze / Pause) pro s (Blinken mit Lücken unter 3 s zählt als an),
#   die Pause setzt ihn auf 0. Gehört zum Schutz der Hardware: bleibt in der Hauptdatei (nicht in der ZIP).
# ---------------------------------------------------------------------------------------------------------------------------------
LP_DEF = {"light_cool_on": True, "light_max_min": 5, "light_pause_min": 5, "light_alarm_s": 30}
for _k, _v in LP_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(LP_DEF)                          # Schutz der Lampen: nur der Administrator
LOCK_DENY_KEYS.update(LP_DEF)
LP_GAP = 3.0                                              # Lücken beim Blinken (Abschrecken, Disco, Morse) unter 3 s zählen als «an»
LP = {"now": None, "raw": None, "strobe_seen": 0.0, "strobe_t": 0.0,
      "white": {}, "ir": {}}


def _lp_now():
    return LP["now"]() if LP.get("now") else time.time()


def _lp_num(key, lo, hi):
    try:
        v = float(CFG.get(key, DEFAULTS.get(key, lo)))
    except (TypeError, ValueError):
        v = float(DEFAULTS.get(key, lo))
    return max(lo, min(hi, v)) if math.isfinite(v) else float(DEFAULTS.get(key, lo))


def lp_limits():
    """(höchstens an in s, Mindestpause in s, Alarm-Licht während der Pause in s)"""
    return _lp_num("light_max_min", 1, 60) * 60.0, _lp_num("light_pause_min", 1, 120) * 60.0, _lp_num("light_alarm_s", 0, 300)


def _lp_alarm_t(now):
    """Beginn des letzten Alarms: light_alarm() (LIGHTS alarm_t) oder ein neues Blinken zum Abschrecken (strobe_until)"""
    su = float(LIGHTS.get("strobe_until", 0.0) or 0.0)
    if su != LP["strobe_seen"]:
        LP["strobe_seen"] = su
        if su > now:
            LP["strobe_t"] = now
    return max(float(LIGHTS.get("alarm_t", 0.0) or 0.0), LP["strobe_t"])


def _lp_hm(ts):
    return datetime.fromtimestamp(ts).strftime("%H:%M")


def lp_until(n):
    """bis wann Licht n («white» / «ir») abkühlt (0 = keine Pause)"""
    u = float((LP.get(n) or {}).get("until", 0.0) or 0.0)
    return u if u > _lp_now() else 0.0


def lp_filter(res, now=None):
    """Grenze und Pause auf das gewünschte Licht anwenden (res wird geändert und zurückgegeben)."""
    now = _lp_now() if now is None else now
    if not CFG.get("light_cool_on", True):
        for n in ("white", "ir"):
            LP[n] = {}
        return res
    max_s, pmin, burst = lp_limits()
    a0 = _lp_alarm_t(now)
    for n in ("white", "ir"):
        s = LP[n]
        want = bool(res.get(n))
        dt = max(0.0, min(5.0, now - s.get("t", now))); s["t"] = now
        if s.get("until", 0.0) > now:                     # Pause: aus, ausser kurz bei einem Alarm
            on = want and burst > 0 and a0 > 0 and 0 <= now - a0 < burst
            if on:
                s["until"] += dt                          # Alarm-Licht verlängert die Pause
                if not s.get("burst"):
                    s["burst"] = True
                    log_event("relay", f"{LIGHT_NAMES[n]}: alarm – on for {burst:g} s despite the cooling pause")
            else:
                s["burst"] = False
                if want and not s.get("told"):
                    s["told"] = True
                    log_event("relay", f"{LIGHT_NAMES[n]}: light cools down – possible again at {_lp_hm(s['until'])}")
            res[n] = on
            continue
        if s.get("until"):                                # Pause zu Ende
            s.update(until=0.0, acc=0.0, t0=0.0, burst=False, told=False)
            log_event("relay", f"{LIGHT_NAMES[n]}: cooling pause over – light possible again")
        if want:
            s["last_on"] = now
        hot = want or now - s.get("last_on", -1e18) < LP_GAP
        if hot:
            if not s.get("acc"):
                s["t0"] = now - dt
            s["acc"] = s.get("acc", 0.0) + dt
        else:
            s["acc"] = max(0.0, s.get("acc", 0.0) - dt * max_s / max(pmin, max_s))
        if s.get("acc", 0.0) >= max_s:                    # Grenze erreicht: aus und Pause
            dur = max(now - s.get("t0", now - max_s), pmin)
            s.update(until=now + dur, acc=0.0, burst=False, told=True)
            log_event("relay", f"{LIGHT_NAMES[n]} OFF after {max_s / 60:g} min on: light cools down – possible again at {_lp_hm(now + dur)}")
            res[n] = False
    if not res.get("ir") and res.get("ir_wide"):          # 163: das breite Infrarot-Licht folgt dem Infrarot-Licht
        res["ir_wide"] = False
    return res


# ---- «Auto: nachts bei Bewegung» (Besitzer 06.12.2026: «IR nur bei Bewegung») ----------------------------------------------------
#   neuer Standard für das Infrarot-Licht (und wählbar für das weisse): nachts aus; an, sobald das Wärmebild, die Bewegung oder die
#   Erkennung etwas meldet (STATE present aus 410) oder ein Alarm läuft; bleibt an, solange sich etwas bewegt, + light_motion_s
#   Nachlauf; die 5-Min.-Grenze und die Pause gelten wie oben. Wenn das Licht selbst ein / aus geht, ändert sich das ganze Bild:
#   die Kamera-Meldungen (nicht das Wärmebild) zählen darum LP_SETTLE s lang nicht (sonst hielte sich das Licht selbst an).
#   Geräte mit «die ganze Nacht» beim Infrarot werden einmal umgestellt (Protokoll); «die ganze Nacht» bleibt wählbar.
LP_MOTION = "motion_dark"
LP_MOT_TRIG = {"prealarm", "motion", "person", "animal", "warm"}
LP_MOT_CAM = {"prealarm", "motion", "person", "animal"}  # Kamera-Bild: nach einem Lichtwechsel kurz nicht zählen
LP_SETTLE = 4.0
LP_MOT_DEF = {"light_motion_s": 60, "light_ir_mig": True}   # neue Geräte: nichts umzustellen
for _k, _v in LP_MOT_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.add("light_ir_mig"); LOCK_DENY_KEYS.add("light_ir_mig")
for _d in (CFG, DEFAULTS, FACTORY_CFG):                    # neuer Standard (gespeicherte Einstellungen gehen vor, siehe lp_ir_migrate)
    if _d.get("light_ir_auto") == "dark":
        _d["light_ir_auto"] = LP_MOTION
_LIGHT_AUTO_OK = _LIGHT_AUTO_OK + (LP_MOTION,)            # 131: gültige Auswahl (sonst würde sie beim Laden zurückgestellt)
LP.update(mot_t={}, mot_on={}, sw_t=0.0, ir_prev=None)


def lp_motion_seen(now):
    """meldet gerade etwas Bewegung (Wärmebild / Bewegung / Erkennung) oder läuft ein Alarm? Kamera-Meldungen kurz nach einem
    Lichtwechsel zählen nicht."""
    pres = set(STATE.get("present") or ())
    if now - LP.get("sw_t", 0.0) < LP_SETTLE:
        pres -= LP_MOT_CAM
    alarm = LIGHTS.get("alarm_t", 0.0) and 0 <= now - float(LIGHTS["alarm_t"]) < float(CFG.get("light_hold", 60))
    return bool(pres & LP_MOT_TRIG) or bool(alarm)


def lp_motion(res, now):
    """Licht im Modus «nachts bei Bewegung» dazu schalten (res wird geändert)"""
    seen = None
    hold = _lp_num("light_motion_s", 5, 1800)
    for n in ("white", "ir"):
        if CFG.get("light_" + n) != "auto" or CFG.get(f"light_{n}_auto") != LP_MOTION or PAUSING.get("on") \
                or not (CFG.get(f"light_{n}_out") or CFG.get("sim_on")):
            LP["mot_on"][n] = False
            continue
        if seen is None:
            seen = lp_motion_seen(now)
        dark = is_dark()
        if seen and dark:
            LP["mot_t"][n] = now
        on = dark and now - LP["mot_t"].get(n, -1e18) < hold
        if on != bool(LP["mot_on"].get(n)):
            LP["mot_on"][n] = on
            log_event("relay", f"{LIGHT_NAMES[n]} {'ON (movement at night)' if on else 'OFF (no movement for %g s)' % hold}")
        if on:
            res[n] = True
    if res.get("ir") and CFG.get("light_ir_wide"):
        res["ir_wide"] = True
    return res


def lp_ir_migrate(cfg_in):
    """einmal (gespeicherte Einstellungen ohne «light_ir_mig»): Infrarot «die ganze Nacht» -> «nachts bei Bewegung»
    (Entscheid des Besitzers 06.12.2026), mit Zeile im Protokoll. Neue Geräte haben den neuen Standard schon."""
    if not isinstance(cfg_in, dict) or "light_ir_mig" in cfg_in:
        return []
    CFG["light_ir_mig"] = True
    did = []
    if CFG.get("light_ir_auto") == "dark":
        CFG["light_ir_auto"] = LP_MOTION
        did.append("infrared light: «the whole night» -> «at night when something moves»")
        log_event("relay", "Infrared light: «Auto» now means «at night when something moves» (before: the whole night). The lamps "
                           "may be on for at most 5 min at a time. «The whole night» can still be chosen under Lights.")
    for pk in ("mode_prev", "camping_prev"):              # gemerkte eigene Einstellungen der Modi
        d = CFG.get(pk)
        if isinstance(d, dict) and d.get("light_ir_auto") == "dark":
            d["light_ir_auto"] = LP_MOTION
    return did


# CFG_MIGRATIONS (P8c): früher Hülle um _settings_migrations
def _um_639zzzzzzzzl(cfg_in):                         # + 639zzzzzzzzl: Infrarot «die ganze Nacht» -> «nachts bei Bewegung»
    try:
        lp_ir_migrate(cfg_in)
    except Exception as e:
        log_event("sys", f"Settings migration (light): {e}"[:150])


CFG_MIGRATIONS.append(_um_639zzzzzzzzl)


# TEXT_CHOICE_FILTERS (P8d): früher Hülle um text_choice_pairs - ändert die fertige Auswahl
def _tcf_639zzzzzzzzl(key, p):                            # + 639zzzzzzzzl: «nachts bei Bewegung»
    if (TEXT_SPECS.get(key) or (None, None))[1] == "light_auto" and LP_MOTION not in [x[0] for x in p]:
        p = [(LP_MOTION, tr("at night when something moves (thermal camera, movement, detection)"))] + list(p)
    return p


TEXT_CHOICE_FILTERS.append(_tcf_639zzzzzzzzl)


_lp_lights_tick = lights_tick


# wraps: lights_tick
def lights_tick():                                        # + 639zzzzzzzzl: höchstens N Min. am Stück, dann Pause
    now = _lp_now()
    if LP["raw"] is not None:
        STATE["lights"] = LP["raw"]                       # die inneren Teile sehen ihren eigenen (ungefilterten) Stand
    res = _lp_lights_tick()
    LP["raw"] = dict(STATE.get("lights") or {})
    res = lp_motion(res, now)
    res = lp_filter(res, now)
    sig = (bool(res.get("white")), bool(res.get("ir")))
    if sig != LP.get("ir_prev"):
        LP["ir_prev"] = sig; LP["sw_t"] = now                  # das Licht hat gewechselt: Kamera-Meldungen kurz nicht zählen
    cool = {n: lp_until(n) for n in ("white", "ir")}
    STATE["lights"] = dict(LP["raw"], white=bool(res.get("white")), ir=bool(res.get("ir")), cool=cool,
                           **({"ir_wide": bool(res.get("ir_wide"))} if "ir_wide" in res else {}))
    return res


def lp_lines(L=None):
    """Hinweis-Zeilen (Fenster, Blinki, Protokoll): «Licht kühlt ab – wieder möglich um …»"""
    out = []
    for n in ("white", "ir"):
        u = lp_until(n)
        if u:
            out.append("🌡 " + tr(LIGHT_NAMES[n], L) + ": " + trf("Light cools down – possible again at {time}", L, time=_lp_hm(u)))
    return out


# ---- Einstellungen (Abschnitt «Lights» wie light_hold / light_white_pct) --------------------------------------------------------
TOGGLES.extend([
    ("Lights", "light_cool_on", "Light at most a few minutes at a time, then a cooling pause"),
])
SLIDERS.extend([
    ("Lights", "light_max_min", "Light on at most (minutes at a time)", 1, 60, 1),
    ("Lights", "light_pause_min", "Cooling pause at least (minutes)", 1, 120, 1),
    ("Lights", "light_alarm_s", "At an alarm the light may come on despite the pause (s)", 0, 300, 5),
    ("Lights", "light_motion_s", "«At night when something moves»: light stays on after the last movement (s)", 5, 600, 5),
])
SET_HELP.update({
    "light_cool_on": ("The lamps of case v6 sit on a small aluminium block without a big heat sink. MoveEye switches the white and the "
                      "infrared light off after the set time and lets them cool down (as long as they were on, at least the pause). "
                      "Applies to every way of switching the light (page, window, Blinki, schedules, QR cards, buttons, deterrence).",
                      "On (5 min on, at least 5 min pause)."),
    "light_max_min": ("How long the light may stay on at a time. Short gaps (flashing) count as on.", "5 minutes."),
    "light_pause_min": ("The pause lasts as long as the light was on, but at least this long.", "5 minutes."),
    "light_motion_s": ("In the mode «at night when something moves» the light goes on when the thermal camera, the movement detection or "
                       "the detection reports something (or at an alarm) and stays on this long after the last movement. At most the "
                       "5-minute limit, then the cooling pause.", "60 s."),
    "light_alarm_s": ("At an alarm (person, warm body, noise while armed, deterrence) the light may come on briefly despite the pause. "
                      "Each second of it makes the pause longer. 0 = never during the pause.", "30 s."),
})


# ---- Pi-Fenster: Zeile unter «Lights» ---------------------------------------------------------------------------------------------
_lp_tk_extras_base = App._tk_extras


def _lp_tk_extras(self, st):
    _lp_tk_extras_base(self, st)
    try:
        lbl = self.status_labels.get("Lights")
        extra = lp_lines()
        if lbl is not None and extra:
            lbl.config(text=lbl.cget("text") + "\n" + "\n".join(extra))
    except Exception as e:
        if not getattr(self, "_lp_err", False):
            self._lp_err = True; log_event("sys", f"Window: light pause: {e}"[:160])


# wraps: App._tk_extras (570)
App._tk_extras = _lp_tk_extras


# ---- Web: Hinweis neben den Licht-Knöpfen (530 renderLights) und als Meldung beim Einschalten ----------------------------------
LP_JS = r"""
<script id="lp-js">
// 639zzzzzzzzl: «Light cools down – possible again at …» next to the light buttons (white / infrared)
(function () {
  if (typeof renderLights !== "function") return;
  const hm = ts => new Date(ts * 1000).toLocaleTimeString(LOCALE(LANG), {hour: "2-digit", minute: "2-digit"});
  const base = renderLights;
  renderLights = function (L, st) {
    base(L, st);
    try {
      const cool = ((st || {}).lights || {}).cool || {};
      ["white", "ir"].forEach(n => {
        const i = $("#lq-info-" + n); if (!i) return;
        const u = Number(cool[n] || 0);
        if (u * 1000 > Date.now()) { i.textContent = "🌡 " + t("Light cools down – possible again at {time}").split("{time}").join(hm(u)); i.classList.add("lp-cool"); }
        else i.classList.remove("lp-cool");
      });
    } catch (e) {}
  };
})();
</script>
"""
if 'id="lp-js"' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace("</body>", "<script>try { Object.assign(I18N.de, " + json.dumps(
        {"Light cools down – possible again at {time}": "Licht kühlt ab – wieder möglich um {time}"}, ensure_ascii=False)
        + "); } catch (e) {}</script>" + LP_JS + "</body>", 1)


# ---- Texte (5 Sprachen) -------------------------------------------------------------------------------------------------------
_HX_LP = {
    "Light at most a few minutes at a time, then a cooling pause": (
        "Licht höchstens ein paar Minuten am Stück, dann Abkühlpause", "Lumière au plus quelques minutes d'affilée, puis pause de refroidissement",
        "Luce al massimo qualche minuto di fila, poi pausa di raffreddamento", "Glisch maximalmain in pèr minutas a la tira, lura ina pausa da sfradentar"),
    "Light on at most (minutes at a time)": (
        "Licht höchstens an (Minuten am Stück)", "Lumière allumée au plus (minutes d'affilée)", "Luce accesa al massimo (minuti di fila)",
        "Glisch envidada maximalmain (minutas a la tira)"),
    "Cooling pause at least (minutes)": (
        "Abkühlpause mindestens (Minuten)", "Pause de refroidissement au moins (minutes)", "Pausa di raffreddamento almeno (minuti)",
        "Pausa da sfradentar almain (minutas)"),
    "At an alarm the light may come on despite the pause (s)": (
        "Bei Alarm darf das Licht trotz Pause an (s)", "En cas d'alarme, la lumière peut s'allumer malgré la pause (s)",
        "In caso di allarme la luce può accendersi nonostante la pausa (s)", "Tar in alarm dastga la glisch envidar malgrà la pausa (s)"),
    "Light cools down – possible again at {time}": (
        "Licht kühlt ab – wieder möglich um {time}", "La lumière refroidit – de nouveau possible à {time}",
        "La luce si raffredda – di nuovo possibile alle {time}", "La glisch sa sfradenta – puspè pussaivel a las {time}"),
    SET_HELP["light_cool_on"][0]: (
        "Die Lampen von Gehäuse v6 sitzen auf einem kleinen Alu-Klotz ohne grossen Kühlkörper. MoveEye schaltet das weisse und das "
        "Infrarot-Licht nach der eingestellten Zeit aus und lässt sie abkühlen (so lange, wie sie an waren, mindestens die Pause). "
        "Gilt für jeden Weg, der Licht schaltet (Seite, Fenster, Blinki, Zeitpläne, QR-Karten, Knöpfe, Abschrecken).",
        "Les lampes du boîtier v6 sont posées sur un petit bloc d'aluminium sans grand dissipateur. MoveEye éteint la lumière blanche et "
        "infrarouge après le temps réglé et les laisse refroidir (aussi longtemps qu'elles étaient allumées, au moins la pause). "
        "Vaut pour toute façon d'allumer la lumière (page, fenêtre, Blinki, programmes horaires, cartes QR, boutons, dissuasion).",
        "Le lampade della custodia v6 sono su un piccolo blocco di alluminio senza un grande dissipatore. MoveEye spegne la luce bianca e "
        "infrarossa dopo il tempo impostato e le lascia raffreddare (tanto quanto sono state accese, almeno la pausa). "
        "Vale per ogni modo di accendere la luce (pagina, finestra, Blinki, programmi orari, carte QR, pulsanti, dissuasione).",
        "Las lampas da la chascha v6 èn sin in pitschen bloc d'aluminium senza grond sfradentader. MoveEye stizza la glisch alva e "
        "l'infracotschna suenter il temp reglà e las lascha sfradentar (uschè ditg sco ch'ellas eran envidadas, almain la pausa). "
        "Vala per mintga moda d'envidar la glisch (pagina, fanestra, Blinki, plans d'urari, cartas QR, buttuns, deterrenza)."),
    SET_HELP["light_max_min"][0]: (
        "Wie lange das Licht am Stück an sein darf. Kurze Lücken (Blinken) zählen als an.",
        "Combien de temps la lumière peut rester allumée d'affilée. Les courtes interruptions (clignotement) comptent comme allumée.",
        "Quanto a lungo la luce può restare accesa di fila. Brevi interruzioni (lampeggio) contano come accesa.",
        "Quant ditg che la glisch dastga esser envidada a la tira. Curtas interrupziuns (sbrinzlar) dumbran sco envidà."),
    SET_HELP["light_pause_min"][0]: (
        "Die Pause dauert so lange, wie das Licht an war, mindestens aber so lange.",
        "La pause dure aussi longtemps que la lumière était allumée, mais au moins ce temps.",
        "La pausa dura quanto la luce è stata accesa, ma almeno questo tempo.",
        "La pausa dura uschè ditg sco che la glisch era envidada, ma almain uschè ditg."),
    SET_HELP["light_alarm_s"][0]: (
        "Bei einem Alarm (Person, warmer Körper, Geräusch wenn scharf, Abschrecken) darf das Licht trotz Pause kurz an. "
        "Jede Sekunde davon verlängert die Pause. 0 = in der Pause nie.",
        "En cas d'alarme (personne, corps chaud, bruit en mode armé, dissuasion), la lumière peut s'allumer brièvement malgré la pause. "
        "Chaque seconde prolonge la pause. 0 = jamais pendant la pause.",
        "In caso di allarme (persona, corpo caldo, rumore con protezione attiva, dissuasione) la luce può accendersi brevemente nonostante "
        "la pausa. Ogni secondo allunga la pausa. 0 = mai durante la pausa.",
        "Tar in alarm (persuna, corp chaud, canera cun la protecziun activa, deterrenza) dastga la glisch envidar curt malgrà la pausa. "
        "Mintga secunda prolunghescha la pausa. 0 = mai durant la pausa."),
    "On (5 min on, at least 5 min pause).": ("An (5 Min. an, mindestens 5 Min. Pause).", "Activé (5 min allumée, au moins 5 min de pause).",
                                              "Acceso (5 min accesa, almeno 5 min di pausa).", "Activà (5 min envidà, almain 5 min pausa)."),
    "5 minutes.": ("5 Minuten.", "5 minutes.", "5 minuti.", "5 minutas."),
    "30 s.": ("30 s.", "30 s.", "30 s.", "30 s."),
    "60 s.": ("60 s.", "60 s.", "60 s.", "60 s."),
    "at night when something moves (thermal camera, movement, detection)": (
        "nachts bei Bewegung (Wärmebild, Bewegung, Erkennung)", "la nuit quand quelque chose bouge (caméra thermique, mouvement, détection)",
        "di notte quando qualcosa si muove (termocamera, movimento, rilevamento)", "la notg cura che insatge sa mova (camera termica, moviment, identificaziun)"),
    "«At night when something moves»: light stays on after the last movement (s)": (
        "«Nachts bei Bewegung»: Licht bleibt nach der letzten Bewegung an (s)",
        "« La nuit quand quelque chose bouge » : la lumière reste allumée après le dernier mouvement (s)",
        "«Di notte quando qualcosa si muove»: la luce resta accesa dopo l'ultimo movimento (s)",
        "«La notg cura che insatge sa mova»: la glisch resta envidada suenter l'ultim moviment (s)"),
    SET_HELP["light_motion_s"][0]: (
        "Im Modus «nachts bei Bewegung» geht das Licht an, wenn das Wärmebild, die Bewegungserkennung oder die Erkennung etwas meldet "
        "(oder bei Alarm), und bleibt so lange nach der letzten Bewegung an. Höchstens bis zur 5-Minuten-Grenze, dann die Abkühlpause.",
        "En mode « la nuit quand quelque chose bouge », la lumière s'allume quand la caméra thermique, la détection de mouvement ou la "
        "détection signale quelque chose (ou en cas d'alarme) et reste allumée ce temps après le dernier mouvement. Au plus jusqu'à la "
        "limite de 5 minutes, puis la pause de refroidissement.",
        "Nella modalità «di notte quando qualcosa si muove» la luce si accende quando la termocamera, il rilevamento di movimento o il "
        "rilevamento segnala qualcosa (o in caso di allarme) e resta accesa così a lungo dopo l'ultimo movimento. Al massimo fino al "
        "limite di 5 minuti, poi la pausa di raffreddamento.",
        "En il modus «la notg cura che insatge sa mova» va la glisch en, cura che la camera termica, l'identificaziun da moviment u "
        "l'identificaziun annunzia insatge (u tar in alarm), e resta envidada uschè ditg suenter l'ultim moviment. Maximalmain fin al "
        "cunfin da 5 minutas, lura la pausa da sfradentar."),
}
hx_register(_HX_LP)


# ---- Anleitung: Abschnitt «Licht & Ton» -----------------------------------------------------------------------------------------
HELP_LP = {
    "de": '<p id="lp-help"><b>🌡 Licht kühlt ab:</b> das weisse und das Infrarot-Licht sind höchstens <b>5 Minuten am Stück</b> an, danach '
          'schaltet MoveEye sie aus und lässt sie abkühlen – so lange, wie sie an waren, mindestens 5 Minuten. Neben den Licht-Knöpfen '
          'und im Fenster steht dann «Licht kühlt ab – wieder möglich um …», das Protokoll nennt es auch. Bei einem Alarm darf das Licht '
          'trotz Pause kurz an (30 s; jede Sekunde verlängert die Pause). Gilt für jeden Weg, der Licht schaltet (Seite, Fenster, Blinki, '
          'Zeitpläne, QR-Karten, Knöpfe, Abschrecken, Disco). Einstellbar unter <i>Lichter</i> (nur Administrator); ausschalten nur mit '
          'einer Lampe auf einem grossen Kühlkörper (Gehäuse v5). <b>Infrarot «Auto»</b> heisst ab jetzt <b>«nachts bei Bewegung»</b>: nachts aus, an sobald Wärmebild, Bewegung oder Erkennung etwas melden (oder bei Alarm), danach noch 60 s (einstellbar). Geräte mit «die ganze Nacht» wurden einmal umgestellt (Zeile im Protokoll); «die ganze Nacht» bleibt wählbar, dann gilt die 5-Minuten-Grenze.</p>',
    "en": '<p id="lp-help"><b>🌡 Light cools down:</b> the white and the infrared light stay on for at most <b>5 minutes at a time</b>, then '
          'MoveEye switches them off and lets them cool down – as long as they were on, at least 5 minutes. Next to the light buttons and '
          'in the window it then says «Light cools down – possible again at …», the log says it too. At an alarm the light may come on '
          'briefly despite the pause (30 s; each second makes the pause longer). Applies to every way of switching the light (page, window, '
          'Blinki, schedules, QR cards, buttons, deterrence, disco). Settings under <i>Lights</i> (administrator only); switch it off only '
          'with a lamp on a big heat sink (case v5). <b>Infrared «Auto»</b> now means <b>«at night when something moves»</b>: off at night, on as soon as the thermal camera, movement or detection reports something (or at an alarm), then 60 s more (adjustable). Devices set to «the whole night» were switched once (line in the log); «the whole night» can still be chosen, then the 5-minute limit applies.</p>',
    "fr": '<p id="lp-help"><b>🌡 La lumière refroidit :</b> la lumière blanche et l’infrarouge restent allumées au plus <b>5 minutes d’affilée</b>, '
          'ensuite MoveEye les éteint et les laisse refroidir – aussi longtemps qu’elles étaient allumées, au moins 5 minutes. À côté des boutons '
          'de lumière et dans la fenêtre s’affiche alors « La lumière refroidit – de nouveau possible à … », le journal l’indique aussi. En cas '
          'd’alarme, la lumière peut s’allumer brièvement malgré la pause (30 s ; chaque seconde prolonge la pause). Vaut pour toute façon '
          'd’allumer la lumière (page, fenêtre, Blinki, programmes horaires, cartes QR, boutons, dissuasion, disco). Réglages sous <i>Lumières</i> '
          '(administrateur seulement) ; ne désactiver qu’avec une lampe sur un grand dissipateur (boîtier v5). <b>Infrarouge « Auto »</b> signifie désormais <b>« la nuit quand quelque chose bouge »</b> : éteint la nuit, allumé dès que la caméra thermique, le mouvement ou la détection signale quelque chose (ou en cas d’alarme), puis encore 60 s (réglable). Les appareils réglés sur « toute la nuit » ont été changés une fois (ligne dans le journal) ; « toute la nuit » reste possible, la limite de 5 minutes s’applique alors.</p>',
    "it": '<p id="lp-help"><b>🌡 La luce si raffredda:</b> la luce bianca e l’infrarosso restano accesi al massimo <b>5 minuti di fila</b>, poi '
          'MoveEye li spegne e li lascia raffreddare – tanto quanto sono stati accesi, almeno 5 minuti. Accanto ai pulsanti della luce e nella '
          'finestra appare allora «La luce si raffredda – di nuovo possibile alle …», lo dice anche il protocollo. In caso di allarme la luce può '
          'accendersi brevemente nonostante la pausa (30 s; ogni secondo allunga la pausa). Vale per ogni modo di accendere la luce (pagina, '
          'finestra, Blinki, programmi orari, carte QR, pulsanti, dissuasione, disco). Impostazioni sotto <i>Luci</i> (solo amministratore); '
          'disattivare solo con una lampada su un grande dissipatore (custodia v5). <b>Infrarosso «Auto»</b> significa ora <b>«di notte quando qualcosa si muove»</b>: spento di notte, acceso appena la termocamera, il movimento o il rilevamento segnala qualcosa (o in caso di allarme), poi ancora 60 s (regolabile). Gli apparecchi impostati su «tutta la notte» sono stati cambiati una volta (riga nel protocollo); «tutta la notte» resta selezionabile, vale allora il limite di 5 minuti.</p>',
    "rm": '<p id="lp-help"><b>🌡 La glisch sa sfradenta:</b> la glisch alva e l’infracotschen èn envidads maximalmain <b>5 minutas a la tira</b>, '
          'lura als stizza MoveEye e als lascha sfradentar – uschè ditg sco ch’els eran envidads, almain 5 minutas. Sper ils buttuns da la glisch '
          'ed en la fanestra stat lura «La glisch sa sfradenta – puspè pussaivel a las …», il protocol di quai er. Tar in alarm dastga la glisch '
          'envidar curt malgrà la pausa (30 s; mintga secunda prolunghescha la pausa). Vala per mintga moda d’envidar la glisch (pagina, fanestra, '
          'Blinki, plans d’urari, cartas QR, buttuns, deterrenza, disco). Parameters sut <i>Glischs</i> (mo administratur); stizzar mo cun ina '
          'lampa sin in grond sfradentader (chascha v5). <b>Infracotschen «Auto»</b> munta ussa <b>«la notg cura che insatge sa mova»</b>: la notg stizzà, envidà uschespert che la camera termica, il moviment u l’identificaziun annunzia insatge (u tar in alarm), lura anc 60 s (reglabel). Apparats cun «l’entira notg» èn vegnids midads ina giada (lingia en il protocol); «l’entira notg» resta tschernibel, lura vala il cunfin da 5 minutas.</p>',
}


def _help_lp(doc, lang):
    i = doc.find('<section id="lightsound"')
    if i < 0 or 'id="lp-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_LP[lang] + doc[j:] if j >= 0 else doc


_hp_en_lp = HELP_PAGE.find('<div lang="en">')
if _hp_en_lp > 0:
    HELP_PAGE = _help_lp(HELP_PAGE[:_hp_en_lp], "de") + _help_lp(HELP_PAGE[_hp_en_lp:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_lp(HELP_X[_L], _L)


def lp_selftest():
    """Grenze 5 Min., Pause so lange wie an (mind. 5), Alarm-Licht 30 s verlängert die Pause, Blinken zählt als an, aus = kein Limit"""
    keep = {k: CFG.get(k) for k in LP_DEF}; keep_lp = {k: (dict(v) if isinstance(v, dict) else v) for k, v in LP.items()}
    keep_li = dict(LIGHTS); clk = [1.0e9]
    try:
        CFG.update(LP_DEF); LP.update(now=lambda: clk[0], raw=None, strobe_seen=float(LIGHTS.get("strobe_until", 0.0) or 0.0), strobe_t=0.0,
                                     white={}, ir={})
        LIGHTS["alarm_t"] = 0.0

        def run(sec, want_w=True, want_ir=False, step=1.0):
            out = None
            for _ in range(int(sec / step)):
                clk[0] += step
                out = lp_filter({"white": want_w, "ir": want_ir}, clk[0])
            return out
        assert run(299)["white"] is True, "4:59 on: still on"
        assert run(2)["white"] is False and lp_until("white") > 0, "after 5 min: off, pause"
        u = lp_until("white")
        assert 295 <= u - clk[0] <= 300, "pause = as long as it was on (5 min)"
        assert run(60)["white"] is False, "during the pause it stays off although wanted"
        LIGHTS["alarm_t"] = clk[0]
        r = run(10)
        assert r["white"] is True, "alarm: on despite the pause"
        assert lp_until("white") > u + 5, "the alarm light makes the pause longer"
        assert run(25)["white"] is False, "after 30 s alarm light: off again"
        LIGHTS["alarm_t"] = 0.0
        run(lp_until("white") - clk[0] + 2)
        assert lp_until("white") == 0 and run(1)["white"] is True, "after the pause: on again"
        CFG["light_pause_min"] = 10; LP["white"] = {}
        run(301)
        assert 595 <= lp_until("white") - clk[0] <= 600, "pause at least light_pause_min"
        LP["white"] = {}; CFG["light_pause_min"] = 5
        for _ in range(200):                              # flashing 1 s on / 1 s off counts as on
            run(1, True); run(1, False)
        assert lp_until("white") > 0, "flashing counts as on"
        LP["white"] = {}; run(200); run(400, False); assert run(200)["white"] is True and not lp_until("white"), "cooled down: counts anew"
        LP["ir"] = {}; assert run(301, False, True)["ir"] is False and lp_until("ir") and not lp_until("white"), "infrared: its own timer"
        assert lp_lines(), "the line «light cools down» while the infrared light pauses"
        CFG["light_cool_on"] = False; LP["white"] = {}
        assert run(900)["white"] is True and not lp_until("white"), "switched off: no limit"
        CFG["light_cool_on"] = True
        assert trf("Light cools down – possible again at {time}", "fr", time="21:30").startswith("La lumière refroidit")
        assert all(TRX[L_].get("Light cools down – possible again at {time}") for L_ in ("fr", "it", "rm"))
        assert 'id="lp-js"' in WEB_PAGE and HELP_PAGE.count('id="lp-help"') == 2
        assert all('id="lp-help"' in HELP_X.get(L_, 'id="lp-help"') for L_ in ("fr", "it", "rm"))
        # «nachts bei Bewegung»: aus, an bei Wärmebild, Nachlauf 60 s, nicht am Tag, Lichtwechsel zählt nicht als Bewegung
        g_ = globals(); old_dark = g_["is_dark"]; keep_pr = STATE.get("present"); dark = [True]
        keep2 = {k: CFG.get(k) for k in ("light_ir", "light_ir_auto", "light_ir_out", "light_motion_s", "light_ir_mig", "mode_prev")}
        try:
            g_["is_dark"] = lambda: dark[0]
            CFG.update(light_ir="auto", light_ir_auto=LP_MOTION, light_ir_out="pca:3", light_motion_s=60)
            LP.update(ir={}, white={}, mot_t={}, mot_on={}, sw_t=0.0); LIGHTS["alarm_t"] = 0.0
            STATE["present"] = []

            def mrun(sec, pres=()):
                out = None
                for _ in range(int(sec)):
                    clk[0] += 1.0; STATE["present"] = list(pres)
                    out = lp_filter(lp_motion({"white": False, "ir": False}, clk[0]), clk[0])
                return out
            assert mrun(30)["ir"] is False, "night, nothing moves: infrared off"
            assert mrun(1, ["warm"])["ir"] is True, "thermal camera: on"
            assert mrun(59)["ir"] is True and mrun(3)["ir"] is False, "60 s run-on, then off"
            LP["sw_t"] = clk[0]; assert mrun(2, ["prealarm"])["ir"] is False, "camera change right after the light switched: not a movement"
            LP["sw_t"] = 0.0; LP["ir"] = {}
            assert mrun(400, ["person"])["ir"] is False and lp_until("ir"), "moving all the time: at most 5 min, then the pause"
            LP["ir"] = {}; dark[0] = False
            assert mrun(5, ["warm"])["ir"] is False, "day: no infrared"
            assert any(x[0] == LP_MOTION for x in text_choice_pairs("light_ir_auto")), "choice «at night when something moves»"
            CFG.update(light_ir_auto="dark", light_ir_mig=False, mode_prev={"light_ir_auto": "dark"})
            lp_ir_migrate({"light_ir_auto": "dark"})
            assert CFG["light_ir_auto"] == LP_MOTION and CFG["mode_prev"]["light_ir_auto"] == LP_MOTION and CFG["light_ir_mig"], "migration"
            CFG["light_ir_auto"] = "dark"; lp_ir_migrate({"light_ir_auto": "dark", "light_ir_mig": True})
            assert CFG["light_ir_auto"] == "dark", "chosen again after the migration: stays"
            assert DEFAULTS["light_ir_auto"] == LP_MOTION and LP_MOTION in _LIGHT_AUTO_OK
        finally:
            g_["is_dark"] = old_dark; STATE["present"] = keep_pr; CFG.update(keep2)
        return ("5 min on -> pause 5 (at least the setting), alarm 30 s extends it, flashing counts, own timer per light, off = no limit; "
                "infrared at night when something moves (+60 s, at most 5 min), migration of «the whole night», 5 languages")
    finally:
        CFG.update(keep); LIGHTS.clear(); LIGHTS.update(keep_li)
        LP.clear(); LP.update(keep_lp)


SELFTEST_EXTRA.append(("Light at most 5 min at a time, then a cooling pause (639zzzzzzzzl)", lp_selftest))
