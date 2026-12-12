#@ MoveEye – Teil 577: Nachlauf zum Konzept-Check – ein Wochenbericht, Rückkehr des Handys, Akku-Schwellen zusammen, Auto-Tuner begrenzt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: presence_back_mode(), autotune_clamp(), autotune_base_set(), nachlauf_migrate()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: nachlauf_selftest
#@ Entscheide: Nachlauf zum Konzept-Check: ein Wochenbericht, eine Wahl presence_back, Auto-Tuner ±20 % (Wunsch Besitzer, 2.98.15)
# ----------------------------------------------------------------------------
# 2.98.15 (Wunsch Besitzer, Vorschläge aus dem Konzept-Check von 2.98.14):
#   1 Eine Nachricht pro Woche: der Montags-Push «Woche im Simulator» (142, simweek_on) steckt jetzt im Wochenbericht (426).
#     Einstellung weekrep_sim («mit der Woche im Simulator»), übernommen aus simweek_on.
#   4 Akku: die Schwelle des Akku-Sparens (batt_save_pct, 105) und die der Lagerfeuer-Spiele (mode_fire_min_pct, 130) stehen
#     zusammen im Abschnitt «Akku» (Web und Fenster lesen dieselben Listen).
#   5 Rückkehr des Handys: EINE Wahl presence_back = off (Schutz ausschalten) / ask («Bist du's?», 066) / none (nichts) statt
#     zwei Schaltern (presence_auto schaltete beim Zurückkommen aus, back_ask fragte). presence_auto heisst jetzt nur noch
#     «automatisch an, wenn mein Handy weg ist». Übernahme der alten Werte: presence_auto → off, sonst back_ask → ask, sonst none.
#   6 Auto-Tuner (190): min_area / sensitivity / speed_consistency höchstens ±20 % um die gemessenen Werte (Kalibrierung oder
#     Assistent «Erkennung verbessern», 312). Der Optimierer schaltet den Tuner nicht mehr (OPT_KEYS, 310).
# Die Listen-Einträge stehen seit 2.98.18 direkt in 030 / 130 / 570 / 571 / 575 (keine Nachträge mehr hier).
# ----------------------------------------------------------------------------
for _k, _v in {"weekrep_sim": True, "presence_back": "ask", "auto_tune_base": {}}.items():
    CFG.setdefault(_k, _v)
    DEFAULTS.setdefault(_k, _v)

PRESENCE_BACK = (("off", "switch the protection off"), ("ask", "ask «Is it you?» (person alarms wait)"), ("none", "nothing (the protection stays on)"))
PRESENCE_BACK_KEYS = tuple(k for k, _l in PRESENCE_BACK)
AUTOTUNE_KEYS = ("min_area", "sensitivity", "speed_consistency")
AUTOTUNE_SPAN = 0.20
AUTOTUNE_LAST = {}                                          # the value the tuner set last (to see a change by hand)
# real-erkennung-fix (Erkennungstest 2, 01.11.2026: Personen 75 % -> 44 %): the tuner had driven min_area to 2400 … 3400 (from
# the noise while calibrating, then held there by the ±20 %) and speed_consistency to 0.7 («persons detected, tightening», never
# back) - and the next scene started with these values. A walking person at 10 m is only about 1 % of the working picture
# (480 x 270: ~1200 px), a child at 8 m less: such values let only the AI find persons. Now:
#   - min_area at most AUTOTUNE_AREA_MAX of the working picture (independent of proc_width), also for a value from before,
#   - speed_consistency tightened at most to AUTOTUNE_STEADY_MAX (factory 0.4 + 0.1),
#   - a new calibration (new scene / camera) starts not with extreme values of before: speed_consistency <= AUTOTUNE_STEADY_MAX,
#     sensitivity >= AUTOTUNE_SENS_MIN (only when the values were not measured by the assistant «Erkennung verbessern», 312).
AUTOTUNE_AREA_MAX = 0.009                                   # 0.9 % of the picture (480 x 270: 1166 px; a child at 8 m ~1100 px) - wind: wind_boost
AUTOTUNE_STEADY_MAX = 0.5
AUTOTUNE_SENS_MIN = 35
AUTOTUNE_CAP = {}                                           # the last cap of min_area in pixels (autotune_clamp)


def presence_back_mode():
    v = CFG.get("presence_back")
    return v if v in PRESENCE_BACK_KEYS else "ask"


# ---- the settings lists (web and window): since 2.98.18 directly in the lists - weekrep_sim (570, after weekrep_on),
# presence_auto (571, where back_ask was), batt_save_pct / mode_fire_min_pct (575), presence_back (TEXTS in 030), SIMPLE_KEYS (130).
# simweek_on and back_ask are only read by nachlauf_migrate (MIGRATE_ONLY, 020).

# text_choice_pairs (030) and the tools page «Am I at home?» (tools_state / tools_cfg, 300) know presence_back.


# ---- the auto-tuner: ±20 % around the measured values -----------------------------------------------------------------------
def autotune_base_set(src):
    """src = «calibration» (the tuner itself, 190) or «assistant» (312): the values now are the middle of the allowed range.
    The calibration does not replace values measured by the assistant."""
    b = CFG.get("auto_tune_base") if isinstance(CFG.get("auto_tune_base"), dict) else {}
    if src == "calibration" and str(b.get("src", "")).startswith("assistant") and all(k in b for k in AUTOTUNE_KEYS):
        return b
    nb = {k: float(CFG[k]) for k in AUTOTUNE_KEYS if k in CFG}
    nb.update(src=src, t=int(time.time()))
    CFG["auto_tune_base"] = nb
    AUTOTUNE_LAST.clear()
    log_event("auto", f"Auto-tune: base from the {src} - " + ", ".join(f"{k} {nb[k]:g}" for k in AUTOTUNE_KEYS if k in nb) + " (±20 %)")
    return nb


def autotune_area_cap(frame_px):
    """real-erkennung-fix: the biggest min_area the tuner may set, frame_px = pixels of the working picture"""
    cap = max(300.0, AUTOTUNE_AREA_MAX * float(frame_px or 0)) if frame_px else 4000.0
    AUTOTUNE_CAP["px"] = cap
    return cap


def autotune_start_values():
    """real-erkennung-fix: before a new calibration (190 reset) no extreme values of an earlier scene / an earlier run"""
    b = CFG.get("auto_tune_base") if isinstance(CFG.get("auto_tune_base"), dict) else {}
    if not CFG.get("auto_tune", True) or str(b.get("src", "")).startswith("assistant"):
        return
    for key, ok, v in (("speed_consistency", CFG.get("speed_consistency", 0.4) <= AUTOTUNE_STEADY_MAX, AUTOTUNE_STEADY_MAX),
                       ("sensitivity", CFG.get("sensitivity", 50) >= AUTOTUNE_SENS_MIN, AUTOTUNE_SENS_MIN)):
        if not ok:
            log_event("auto", f"Auto-tune: {key} {CFG[key]} -> {v} (start of a new calibration)")
            CFG[key] = v


def autotune_base_reset():
    """the tuner starts again (190, reset): a new calibration measures freely - values of the assistant stay the middle"""
    b = CFG.get("auto_tune_base") if isinstance(CFG.get("auto_tune_base"), dict) else {}
    if not str(b.get("src", "")).startswith("assistant"):
        CFG["auto_tune_base"] = {}
    AUTOTUNE_LAST.clear()


def autotune_clamp(key, value):
    """the value the tuner may set: at most ±20 % around the base. Changed by hand outside the band = that is the new base."""
    if key not in AUTOTUNE_KEYS:
        return value
    b = CFG.get("auto_tune_base") if isinstance(CFG.get("auto_tune_base"), dict) else {}
    try:
        mid = float(b[key])
    except (KeyError, TypeError, ValueError):
        return value
    cur = float(CFG.get(key, mid))
    lo, hi = mid * (1 - AUTOTUNE_SPAN), mid * (1 + AUTOTUNE_SPAN)
    if not (lo - 1e-6 <= cur <= hi + 1e-6) and AUTOTUNE_LAST.get(key) != CFG.get(key):
        b = dict(b, **{key: cur, "src": b.get("src", "") + "+hand"}); CFG["auto_tune_base"] = b      # set by hand / by a test
        mid = cur; lo, hi = mid * (1 - AUTOTUNE_SPAN), mid * (1 + AUTOTUNE_SPAN)
    v = max(lo, min(hi, float(value)))
    if key == "min_area" and AUTOTUNE_CAP.get("px"):
        v = min(v, float(AUTOTUNE_CAP["px"]))                  # real-erkennung-fix: the cap wins over the ±20 %
    AUTOTUNE_LAST[key] = round(v, 2) if isinstance(CFG.get(key), float) else int(v)
    return v


# _tunea_autotune_base (312) calls autotune_base_set("assistant") after «Erkennung verbessern» (and its «undo»).


# ---- taking over the settings of 2.98.14 and older ----------------------------------------------------------------------------
def nachlauf_migrate(cfg_in):
    """cfg_in = the «cfg» of the loaded / imported file (apply_settings in 040 calls it); returns the list of what was taken over"""
    did = []
    if not isinstance(cfg_in, dict):
        return did
    if "weekrep_sim" not in cfg_in and isinstance(cfg_in.get("simweek_on"), bool):
        CFG["weekrep_sim"] = cfg_in["simweek_on"]
        did.append(f"simulator week push -> weekly report ({'with' if CFG['weekrep_sim'] else 'without'} simulator)")
    if "presence_back" not in cfg_in and ("presence_auto" in cfg_in or "back_ask" in cfg_in):
        CFG["presence_back"] = "off" if cfg_in.get("presence_auto") is True else ("ask" if cfg_in.get("back_ask") is True else "none")
        did.append(f"return of the phone -> {CFG['presence_back']}")
    if CFG.get("presence_back") not in PRESENCE_BACK_KEYS:
        CFG["presence_back"] = "ask"
    if not isinstance(CFG.get("auto_tune_base"), dict):
        CFG["auto_tune_base"] = {}
    return did


def nachlauf_selftest():
    """--self-test: the migrations, the ±20 % of the auto-tuner, the one weekly report"""
    keep = {k: CFG.get(k) for k in ("weekrep_sim", "presence_back", "auto_tune_base", "min_area", "sensitivity", "speed_consistency", "auto_tune")}
    try:
        for old, want in (({"presence_auto": True, "back_ask": True}, "off"), ({"presence_auto": False, "back_ask": True}, "ask"),
                          ({"presence_auto": False, "back_ask": False}, "none"), ({"presence_auto": False}, "none")):
            CFG["presence_back"] = "ask"
            nachlauf_migrate(old)
            assert CFG["presence_back"] == want, f"presence {old} -> {CFG['presence_back']}"
        CFG["presence_back"] = "none"; nachlauf_migrate({"presence_back": "none", "presence_auto": True})
        assert CFG["presence_back"] == "none", "a new file is not migrated again"
        CFG["weekrep_sim"] = True; nachlauf_migrate({"simweek_on": False}); assert CFG["weekrep_sim"] is False
        CFG["weekrep_sim"] = True; nachlauf_migrate({"simweek_on": False, "weekrep_sim": True}); assert CFG["weekrep_sim"] is True
        assert dict(text_choice_pairs("presence_back")).keys() == set(PRESENCE_BACK_KEYS)
        assert not any(x[1] in ("simweek_on", "back_ask") for x in TOGGLES) and "auto_tune" not in OPT_KEYS
        ks = [x[1] for x in SLIDERS if x[0] == "Battery"]
        assert ks.index("mode_fire_min_pct") == ks.index("batt_save_pct") + 1, "battery thresholds together"
        CFG.update(min_area=1000, sensitivity=50, speed_consistency=0.5)
        autotune_base_set("assistant")
        assert autotune_clamp("min_area", 5000) == 1200 and autotune_clamp("min_area", 100) == 800
        assert abs(autotune_clamp("speed_consistency", 0.3) - 0.4) < 1e-9 and autotune_clamp("sensitivity", 70) == 60
        assert autotune_clamp("walk_frames", 99) == 99
        CFG["min_area"] = 1100; autotune_base_set("calibration"); assert CFG["auto_tune_base"]["min_area"] == 1000, "assistant wins"
        CFG["min_area"] = 3000; AUTOTUNE_LAST.clear()          # changed by hand far outside: that is the new middle
        assert abs(autotune_clamp("min_area", 4000) - 3600) < 1e-6
        CFG["auto_tune_base"] = {}; AUTOTUNE_LAST.clear()          # real-erkennung-fix: the cap and the start values
        assert abs(autotune_area_cap(480 * 270) - 1166.4) < 0.1
        CFG["min_area"] = 1000; autotune_base_set("calibration"); assert autotune_clamp("min_area", 1200) <= 1166.4
        CFG["min_area"] = 3000; AUTOTUNE_LAST.clear(); assert autotune_clamp("min_area", 3400) <= 1166.4, "the cap wins"
        CFG.update(speed_consistency=0.7, sensitivity=28, auto_tune_base={}, auto_tune=True); autotune_start_values()
        assert CFG["speed_consistency"] == AUTOTUNE_STEADY_MAX and CFG["sensitivity"] == AUTOTUNE_SENS_MIN
        CFG.update(speed_consistency=0.45, sensitivity=60); autotune_start_values()
        assert CFG["speed_consistency"] == 0.45 and CFG["sensitivity"] == 60, "moderate values stay"
        AUTOTUNE_CAP.clear()
        wr = weekrep_build("de")
        assert "with_sim" in wr and wr["text"]
    finally:
        CFG.update(keep); AUTOTUNE_LAST.clear()
    return True
