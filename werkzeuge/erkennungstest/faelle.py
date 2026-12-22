"""Erkennungstest – die Fälle (aus den Erkennungstests 2–5 übernommen und bereinigt).
Nur die Steuer-API des Simulators (/control) und die Web-API von MoveEye (/api/state, /api/messages, /api/frame.jpg, /api/set);
am Simulator und an MoveEye wird nichts geändert. Gestartet wird über erkennungstest.py (setzt konfig()).

Ein Fall: Ort (Welt des Simulators) | Bedingung (Tageszeit, Wetter, Infrarot) | Ereignis (leer, gehen, kriechen, kind, tier,
fahrzeug). Ergebnis pro Fall eine Zeile in results.jsonl (fortsetzbar: Fälle, die schon drinstehen, werden übersprungen).
"""
import json
import math
import os
import threading
import time
import urllib.request

K = {"sim": "http://127.0.0.1:8796", "mw": "http://127.0.0.1:5096", "out": ".", "shots": "./bilder", "variant": "x",
     "fpsmin": 2.4, "fpswait": 180.0, "loadmax": 99.0, "ruhemax": 240.0}


def konfig(**kw):
    K.update(kw)
    os.makedirs(K["out"], exist_ok=True)
    os.makedirs(K["shots"], exist_ok=True)


def res_path():
    return os.path.join(K["out"], "results.jsonl")


# ------------------------------------------------------------------ Hilfen
def http_json(url, data=None, timeout=8):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"} if data is not None else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def ctl(**d):
    return http_json(K["sim"] + "/control", d, timeout=20)


def mw_state():
    return http_json(K["mw"] + "/api/state", timeout=6).get("state", {})


def mw_messages():
    try:
        return http_json(K["mw"] + "/api/messages?src=local", timeout=6)
    except Exception as e:
        return {"err": str(e)}


def mw_set(key, value, weg="/api/set"):
    """weg /api/set: Schalter und Zahlen, /api/text: Auswahlen (z. B. ai_model)"""
    try:
        return http_json(K["mw"] + weg, {"key": key, "value": value}, timeout=8)
    except Exception as e:
        return {"err": str(e)}


def frame(name):
    try:
        with urllib.request.urlopen(K["mw"] + "/api/frame.jpg", timeout=6) as r:
            b = r.read()
        with open(os.path.join(K["shots"], name), "wb") as f:
            f.write(b)
        return True
    except Exception:
        return False


def load():
    try:
        return float(open("/proc/loadavg").read().split()[0])
    except Exception:
        return 0.0


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(os.path.join(K["out"], "ablauf.log"), "a") as f:
        f.write(s + "\n")


def mw_fps(n=4):
    """MoveEye-Bilder/s, Mittel über n Abfragen"""
    v = []
    for _ in range(n):
        try:
            v.append(float(mw_state().get("fps") or 0))
        except Exception:
            v.append(0.0)
        time.sleep(0.5)
    return sum(v) / len(v)


def wait_ok():
    """vor einem Fall: warten, bis MoveEye mindestens fpsmin Bilder/s hat (und die Last unter loadmax ist), höchstens fpswait s.
    Danach geht es trotzdem weiter – die Bilder/s stehen in jedem Fall im Ergebnis."""
    t0 = time.time()
    while time.time() - t0 < K["fpswait"]:
        if load() < K["loadmax"] and (K["fpsmin"] <= 0 or mw_fps() >= K["fpsmin"]):
            break
        time.sleep(10)
    return round(time.time() - t0)


RUHE_OHNE_S = 130.0   # wind_ruhe ohne «strict» im Zustand (alte Stände): so lange nach dem letzten Sturm des Tests warten


def wind_ruhe():
    """Plan «test3ruhig» (22.12.2026): warten, bis die Wind-Regel von MoveEye abgeklungen ist. Die Regel (Teil 411,
    wind_strong: Mittel der letzten 60 s ab 20 km/h, zwei Böen ab 39 km/h in den letzten 2 Min. oder Wind im Bild) macht eine
    neue Person strenger (strict «wind»); nach dem Wind-Leerlauf (45 s, 55 km/h) bleibt sie rund 2 Min. an. Massgebend ist,
    was MoveEye selbst meldet (/api/state «strict»: zweimal nacheinander ohne «wind»), höchstens K["ruhemax"] s.
    -> (gewartete Sekunden, ruhig?)"""
    t0 = time.time()
    ok = 0
    while True:
        try:
            st = mw_state().get("strict")
            if isinstance(st, dict):
                ok = ok + 1 if "wind" not in str(st.get("why") or "") else 0
            else:
                ok = ok + 1 if time.time() - ST["wind_t"] >= RUHE_OHNE_S else 0
        except Exception:
            ok = 0
        if ok >= 2:
            return round(time.time() - t0), True
        if time.time() - t0 >= K["ruhemax"]:
            return round(time.time() - t0), False
        time.sleep(0.5 if ok else 2)


ANIMAL_LABELS = {"bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "teddy bear", "animal"}
VEH_LABELS = {"car", "truck", "bus", "motorcycle", "bicycle", "train", "boat", "airplane"}
SPAN = 48.0          # Grad zur Seite, wo ein Besucher (nicht Person) beginnt / endet (Kopfkamera ±33°)

# Bedingung: Name, Stunde, Wetter, Infrarot, Abstände (gehen, kriechen, Kind)
COND = {
    "tag":        ("Tag, klar", 12.0, "clear", False, (10.0, 7.0, 8.0)),
    "daemmerung": ("Dämmerung, klar", 17.5, "clear", False, (9.0, 6.0, 7.0)),
    "nacht":      ("Nacht, klar, Infrarot", 23.0, "clear", True, (7.0, 5.0, 6.0)),
    "regen":      ("Tag, Regen", 14.0, "rain", False, (10.0, 7.0, 8.0)),
    "nebel":      ("Tag, Nebel", 9.5, "fog", False, (10.0, 7.0, 8.0)),
    "schnee":     ("Tag, Schnee", 15.0, "snow", False, (10.0, 7.0, 8.0)),
    "nachtregen": ("Nacht, Regen, Infrarot", 23.5, "rain", True, (7.0, 5.0, 6.0)),
    "dunkel":     ("Nacht ohne Licht (nur Wärmebild)", 23.0, "clear", False, (7.0, 5.0, 6.0)),
}


def abend_stunde(t=None, hoehe=-2.0):
    """Uhrzeit (Dezimalstunden, Schweizer Zeit wie im Simulator) der echten Abenddämmerung heute: Sonne hoehe Grad über dem Horizont.
    Formeln wie main.gd sun_pos (NOAA, Mitte der Schweiz). «daemmerung» (feste 17:30) ist im Winter schon Nacht."""
    doy = time.localtime(t).tm_yday
    tz = 2.0 if 88 <= doy < 300 else 1.0

    def el(h):
        g = 2 * math.pi / 365.0 * (doy - 1 + (h - tz - 12.0) / 24.0)
        eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
        de = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
              - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
        ha = math.radians(((h - tz) * 60.0 + eqt + 4.0 * 8.2) / 4.0 - 180.0)
        p = math.radians(46.8)
        return 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, math.sin(p) * math.sin(de) + math.cos(p) * math.cos(de) * math.cos(ha)))))
    h = 14.0
    while h < 23.5 and el(h) > hoehe:
        h += 1 / 60.0
    return round(h, 2)


# Plan «kivergleich»: echte Dämmerung statt fester Uhrzeit; Nacht ohne das Dauerlicht des Simulators (MoveEye schaltet sein Infrarot
# selbst, Variante kivergleich: light_ir auto). Eigene Namen, damit niemand sie mit den alten Zahlen vergleicht.
COND["abend"] = ("Echte Dämmerung (Sonne 2° unter dem Horizont)", abend_stunde(), "clear", False, (9.0, 6.0, 7.0))
COND["nachtauto"] = ("Nacht, klar, Infrarot «auto» von MoveEye", 23.0, "clear", False, (7.0, 5.0, 6.0))
ANIMALS = [("deer", 12.0), ("fox", 8.0), ("cat", 6.0), ("dog", 8.0), ("crows", 8.0), ("boar", 10.0), ("hedgehog", 4.0),
           ("magpies", 7.0), ("hare", 8.0), ("badger", 6.0)]
# Ort -> (Welt, Bedingungen)
PLAN = {
    "camping":    ("camping", ["tag", "daemmerung", "nacht", "regen"]),
    "wald":       ("bergtal", ["tag", "daemmerung", "nacht", "nebel"]),
    "stellplatz": ("ferienpark", ["tag", "daemmerung", "nacht", "schnee"]),
    "garten":     ("daheim", ["tag", "nacht", "nachtregen"]),
    "festival":   ("festival", ["tag", "nacht"]),
    "wild":       ("bergtal", ["tag", "nacht"]),
    "parkplatz":  ("ferienpark", ["tag", "daemmerung", "nacht", "nebel"]),
    "baustelle":  ("daheim", ["tag", "nacht"]),
    "schlafzimmer": ("daheim", []),
}
EVENTS = ["leer", "gehen", "kriechen", "kind", "tier", "fahrzeug"]
PERSON_EVENTS = ("gehen", "kriechen", "kind")
ST = {"ani_i": 0, "cur_key": "", "fall": "", "wind_t": 0.0, "ruhe_aus": ""}   # fall: woran gerade gerechnet wird (erkennungstest.py: Absturz -> welcher Fall)
UEBERSPRUNGEN = "uebersprungen.jsonl"          # Fälle, bei denen der Simulator / MoveEye immer wieder abstürzt (gelten als erledigt)


def done_keys():
    k = set()
    for pfad in (res_path(), os.path.join(K["out"], UEBERSPRUNGEN)):
        if os.path.exists(pfad):
            for ln in open(pfad):
                try:
                    k.add(json.loads(ln)["key"])
                except Exception:
                    pass
    return k


def ueberspringen(key, grund):
    """den Fall (oder «ort|…» bzw. «ort|bedingung|*») nicht mehr rechnen - steht im Bericht"""
    with open(os.path.join(K["out"], UEBERSPRUNGEN), "a") as f:
        f.write(json.dumps({"key": key, "grund": grund, "t": time.strftime("%H:%M:%S")}, ensure_ascii=False) + "\n")


def uebersprungene(ordner=None):
    out = []
    p = os.path.join(ordner or K["out"], UEBERSPRUNGEN)
    if os.path.exists(p):
        for ln in open(p):
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
    return out


def save(rec):
    rec.setdefault("variant", K["variant"])
    with open(res_path(), "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def pan_deg():
    try:
        return float(ctl(action="servo")["info"]["pan"]["head"])
    except Exception:
        return 0.0


def in_view(dist, off):
    """Bodenpunkt dist m vor MoveEye (bei 0/0, schaut nach -z) in Richtung des Kopfes + off Grad (+ = rechts)"""
    a = math.radians(-pan_deg() + off)
    return [round(math.sin(a) * dist, 2), round(-math.cos(a) * dist, 2)]


def cross(dist):
    r = dist / math.cos(math.radians(SPAN))
    s = 1 if (sum(map(ord, ST["cur_key"])) % 2) else -1      # feste Richtung je Fall (gleich in allen Läufen)
    return in_view(r, -s * SPAN), in_view(r, s * SPAN)


def msg_ids():
    m = mw_messages()
    return {str(x.get("id")): x for x in (m.get("items") or [])} if isinstance(m, dict) else {}


def _iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw = max(0.0, min(ax2, bx2) - max(a[0], b[0]))
    ih = max(0.0, min(ay2, by2) - max(a[1], b[1]))
    i = iw * ih
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u > 0 else 0.0


def baseline(secs=3.0):
    """was MoveEye meldet, wenn niemand da ist (feste Fehl-Personen, Gegenstände der Szene)"""
    labs, boxes = set(), []
    t_end = time.time() + secs
    while time.time() < t_end:
        try:
            s = mw_state()
            labs |= set(s.get("present") or [])
            if int(s.get("persons") or 0) > 0:
                boxes += [list(b)[:4] for b in (s.get("person_boxes") or [])]
        except Exception:
            pass
        time.sleep(0.5)
    return labs, boxes


def new_boxes(s, base_boxes):
    out = []
    if int(s.get("persons") or 0) <= 0:
        return out
    for b in s.get("person_boxes") or []:
        b = list(b)[:4]
        if all(_iou(b, q) < 0.3 for q in base_boxes):
            out.append(b)
    return out


def observe(secs, tag, want, t_spawn, base, stop=None):
    """MoveEye abfragen; want = person | animal | vehicle | none. base = (Labels, Personen-Rahmen) ohne Besucher.
    stop: Funktion -> True = vorzeitig fertig (z. B. der Einbruch-Ablauf ist zu Ende; höchstens secs)"""
    base_labs, base_boxes = base
    seen = {}
    first_person = None
    person_eps = 0
    prev_p = 0
    warm = None
    fps = []
    extra = {}
    shot_first = shot_mid = ""
    msgs0 = msg_ids()
    t_end = t_spawn + secs
    n_loop = 0
    while time.time() < t_end:
        n_loop += 1
        if stop is not None and n_loop % 4 == 0:
            try:
                if stop():
                    break
            except Exception:
                pass
        try:
            s = mw_state()
        except Exception:
            extra["ausfall"] = extra.get("ausfall", 0) + 1     # MoveEye hat nicht geantwortet
            time.sleep(0.5)
            continue
        t = round(time.time() - t_spawn, 1)
        p = len(new_boxes(s, base_boxes))
        fps.append(float(s.get("fps") or 0))
        for lab in s.get("present") or []:
            if lab not in base_labs:
                seen.setdefault(lab, t)
        if p > 0 and prev_p == 0:
            person_eps += 1
        if p > 0 and first_person is None:
            first_person = t
            fn = "%s_erkannt.jpg" % tag
            if frame(fn):
                shot_first = fn
        for _k in ("crawl", "person_maybe"):
            try:
                if int(s.get(_k) or 0) > 0:
                    extra.setdefault(_k + "_s", t)
                    extra[_k + "_max"] = max(extra.get(_k + "_max", 0), int(s.get(_k) or 0))
            except Exception:
                pass
        try:                                            # Licht und KI während des Falls (Mittel bzw. «irgendwann an»)
            extra.setdefault("_hell", []).append(float(s.get("brightness") or 0))
            extra.setdefault("_ai_ms", []).append(float(s.get("ai_ms") or 0))
            if (s.get("lights") or {}).get("ir"):
                extra.setdefault("ir_s", t)
        except Exception:
            pass
        if s.get("fog"):
            extra.setdefault("fog_s", t)
        try:
            _st = s.get("strict") or {}
            if int(_st.get("n") or 1) > 1:
                extra.setdefault("strict_s", t)
                extra["strict_why"] = _st.get("why", "")
                extra["strict_n"] = max(extra.get("strict_n", 0), int(_st.get("n")))
                if "wind" in str(_st.get("why") or ""):          # Wind-Regel irgendwann im Fall an (strict_why zeigt nur den letzten Grund)
                    extra["strict_wind"] = True
        except Exception:
            pass
        if int(s.get("warm") or 0) > 0 and warm is None:
            warm = t
        if not shot_mid and t >= secs * 0.45:
            fn = "%s_mitte.jpg" % tag
            if frame(fn):
                shot_mid = fn
        prev_p = p
        time.sleep(0.5)
    for _k in ("hell", "ai_ms"):
        _v = extra.pop("_" + _k, None)
        if _v:
            extra[_k] = round(sum(_v) / len(_v))
    new = [m for i, m in msg_ids().items() if i not in msgs0]
    labs = sorted(seen)
    animal_l = sorted(set(labs) & ANIMAL_LABELS)
    veh_l = sorted(set(labs) & (VEH_LABELS - {"bicycle"}))
    motion = "motion" in seen or "prealarm" in seen
    rec = {"seen": {k: seen[k] for k in labs}, "base_labels": sorted(base_labs), "static_person_boxes": len(base_boxes) > 0,
           "first_person_s": first_person, "person_eps": person_eps, "warm_s": warm,
           "pushes": [[m.get("ev"), round(float(m.get("t", 0)) - t_spawn, 1), (m.get("text") or "")[:80]] for m in new],
           "fps": round(sum(fps) / len(fps), 1) if fps else 0, "shot_first": shot_first, "shot_mid": shot_mid, "extra": extra}
    if want == "person":
        rec["detected"] = first_person is not None
        rec["t_detect"] = first_person
        rec["as"] = "Person" if first_person is not None else (
            ", ".join(animal_l + veh_l) or ("Wärme" if warm is not None else ("nur Bewegung" if motion else "–")))
    elif want in ("animal", "vehicle"):
        lab = animal_l if want == "animal" else veh_l
        ts = [seen[x] for x in lab]
        rec["detected"] = bool(ts)
        rec["t_detect"] = min(ts) if ts else None
        rec["as"] = ", ".join(lab) if lab else ("Person" if first_person is not None else ("nur Bewegung" if motion else "–"))
        rec["false_person"] = first_person is not None
    else:
        rec["false_person_eps"] = person_eps
        rec["false_pushes"] = len([m for m in new if m.get("ev") in ("person", "warm", "prealarm")])
        rec["false_animal"] = animal_l
    return rec


def set_cond(ck):
    name, hour, weather, ir, _ = COND[ck]
    ctl(action="set", id="hour", value=hour)
    ctl(action="set", id="weather", value=weather)
    ctl(action="set", id="wind", value=12)
    ctl(action="set", id="cond_ir", value=ir)
    ctl(action="set", id="cond_headlights", value=False)
    ctl(action="set", id="speed", value=1)
    for _c in ("cond_glare", "cond_web"):
        try:
            ctl(action="set", id=_c, value=False)
        except Exception:
            pass


def clear():
    try:
        ctl(action="press", id="clear")
    except Exception:
        pass


def run_case(place, ck, ev, done, rep=1, leerwind=55, ruhe=False):
    """Personenfälle rep-mal (der Simulator wählt die Richtung der Probe zufällig) – Schlüssel …#2, #3"""
    for r in range(rep if ev in PERSON_EVENTS else 1):
        _run_case(place, ck, ev, done, "" if r == 0 else "#%d" % (r + 1), leerwind, ruhe)


def _run_case(place, ck, ev, done, sfx="", leerwind=55, ruhe=False, ki=""):
    """ki = alt | neu (Plan «kivergleich»): MoveEye rechnet diesen Fall mit dem alten bzw. neuen Modell, Schlüssel …@alt / …@neu"""
    key = "%s|%s|%s" % (place, ck, ev) + sfx + ("@" + ki if ki else "")
    if key in done:
        return
    world = PLAN[place][0]
    name, hour, weather, ir, (dw, dc, dk) = COND[ck]
    ST["cur_key"] = key.split("@")[0].split("#")[0]
    ST["fall"] = key
    if ki:
        ki_setzen(ki)
    waited = wait_ok()
    if waited > 15:
        log("  gewartet %d s (Bilder/s %.1f, Last %.1f)" % (waited, mw_fps(), load()))
    tag = "%s_%s_%s%s" % (place, ck, ev, sfx.replace("#", "_")) + ("_" + ki if ki else "")
    ruhe_rec = {}
    if ruhe and ev != "leer":                   # test3ruhig: kein Besuch, solange die Wind-Regel vom Wind-Leerlauf noch an ist
        pc = "%s|%s" % (place, ck)
        if ST["ruhe_aus"] == pc:                # hier schon einmal vergeblich gewartet (Wind im Bild): nicht bei jedem Fall wieder
            ruhe_rec = {"ruhe_s": 0, "wind_ruhig": False}
        else:
            rs, rok = wind_ruhe()
            ruhe_rec = {"ruhe_s": rs, "wind_ruhig": rok}
            if not rok:
                ST["ruhe_aus"] = pc
                log("  Wind-Regel nach %d s noch an (%s) – weiter ohne Ruhe, steht im Ergebnis" % (rs, pc))
            elif rs > 5:
                log("  Wind-Regel abgeklungen nach %d s" % rs)
    clear()
    time.sleep(2)
    base = baseline(3.0)
    if base[1]:
        frame("%s_%s_statisch.jpg" % (place, ck))
    want, secs, info, ev_kind = "person", 18.0, "", ""
    r = {"ok": True}
    if ev == "gehen":
        r = ctl(action="menschen", do="probe", gait="walk", dist=dw)
        info = "geht quer, %.0f m" % dw
    elif ev == "kriechen":
        r = ctl(action="menschen", do="probe", gait="crawl", dist=dc, dark=True)
        info = "kriecht, dunkle Kleidung, %.0f m" % dc
        secs = 22.0
    elif ev == "kind":
        a, b = cross(dk)
        r = ctl(action="spawn_at", kind="child", **{"from": a, "to": b})
        info = "Kind, %.0f m" % dk
    elif ev == "tier":
        ev_kind, d = ANIMALS[ST["ani_i"] % len(ANIMALS)]
        ST["ani_i"] += 1
        if ck in ("nacht", "nachtregen", "dunkel"):
            d = min(d, 7.0)
        a, b = cross(d)
        r = ctl(action="spawn_at", kind=ev_kind, **{"from": a, "to": b})
        want, info = "animal", "%s, %.0f m" % (ev_kind, d)
    elif ev == "fahrzeug":
        if ir:
            ctl(action="set", id="cond_headlights", value=True)
        a, b = cross(20.0)
        r = ctl(action="spawn_at", kind="car", **{"from": a, "to": b})
        want, secs, info = "vehicle", 14.0, "Auto, 20 m" + (" + Scheinwerfer" if ir else "")
    elif ev == "leer":
        # Böen ab 39 km/h machen MoveEye 10 Min. strenger (Wind-Regel): die neuen Orte ohne Sturm (leerwind 12)
        ctl(action="set", id="wind", value=leerwind)
        want, secs, info = "none", 45.0, "nichts, Wind %d km/h%s" % (leerwind, " (Äste)" if leerwind >= 39 else "")
    t_spawn = time.time()
    load_at_start = load()
    rec = observe(secs, tag, want, t_spawn, base)
    rec.update({"key": key, "place": place, "world": world, "cond": ck, "cond_name": name, "event": ev, "info": info,
                "spawn_ok": bool(r.get("ok", False)), "secs": secs, "t": time.strftime("%H:%M:%S"), "load": load(),
                "load_start": round(load_at_start, 2), "waited": waited})
    rec.update(ruhe_rec)
    if ki and (rec["extra"].get("ausfall", 0) > 3 or not mw_antwortet()):   # sonst zählte ein Absturz von MoveEye als «nicht erkannt»
        raise ConnectionError("MoveEye antwortete während des Falls nicht (%d-mal)" % rec["extra"].get("ausfall", 0))
    if ki:
        rec.update({"ki": ki, "ki_ok": ki_ist() == ki, "pan": round(pan_deg(), 1)})
    if ev == "tier":
        rec["animal"] = ev_kind
    if ev == "leer" and leerwind >= 39:
        ST["wind_t"] = time.time()
    ctl(action="set", id="wind", value=12)
    ctl(action="set", id="cond_headlights", value=False)
    save(rec)
    log(key, "->", rec.get("detected", rec.get("false_person_eps")), rec.get("as", ""), rec.get("t_detect", ""),
        "fps", rec["fps"], "pushes", len(rec["pushes"]))


def mw_antwortet():
    try:
        mw_state()
        return True
    except Exception:
        return False


def ki_ist():
    """welches Modell MoveEye gerade rechnet: alt (SSD) | neu (eigenes Modell) | "" (keines)"""
    try:
        s = mw_state()
        m = str(s.get("ai_model") or "")
        if not str(s.get("ai_status") or "").startswith(("ready", "running")):
            return ""                                   # Name gesetzt, aber kein Netz geladen («no model files», «load error», «off»)
    except Exception:
        return ""
    return "alt" if m.startswith("SSD") else ("neu" if m else "")


def ki_setzen(ki):
    """MoveEye auf das alte / neue Modell umschalten und warten, bis es rechnet; geht das nicht: Abbruch (sonst mässe man zweimal
    dasselbe Modell)"""
    ST["ki"] = ki                                       # für die Absturz-Meldung: mit welchem Modell
    if ki_ist() == ki:
        return
    r = mw_set("ai_model", "ssd" if ki == "alt" else "own", "/api/text")
    t0 = time.time()
    while time.time() - t0 < 40:
        time.sleep(0.5)
        if ki_ist() == ki:
            time.sleep(3)                               # erste KI-Läufe
            return
    try:
        s = mw_state()
    except Exception:
        s = {}
    raise RuntimeError("KI-Modell «%s» läuft nicht (%s, %s, %s)" % (ki, r, s.get("ai_model"), s.get("ai_model_note") or s.get("ai_status")))


PAAR_EVENTS = {1: ["gehen", "kriechen", "kind", "tier", "fahrzeug"], 2: ["gehen", "kriechen", "kind", "tier", "leer"]}


def paar_liste(spec, runde):
    """[(Ort, Bedingung, Ereignis, Schlüssel-Zusatz, (erstes, zweites Modell), Tier-Nummer)] - jeder Fall mit beiden Modellen direkt
    nacheinander; welches zuerst kommt, wechselt von Fall zu Fall und zwischen den Runden (Nachwirkungen treffen beide gleich oft)"""
    out, n = [], 0
    for p in spec.split(","):
        place, conds = p.split(":", 1)
        for ck in conds.split("+"):
            for i, ev in enumerate(PAAR_EVENTS[runde]):
                erst = ("alt", "neu") if (n + i + runde) % 2 else ("neu", "alt")
                out.append((place, ck, ev, "" if runde == 1 else "#%d" % runde, erst, n + (runde - 1) * 12))
            n += 1
    return out


def halbe_paare_verwerfen():
    """Messungen «…@alt» / «…@neu», deren Gegenstück fehlt, aus results.jsonl nehmen (sie kommen nach verworfen.jsonl): die beiden
    Hälften eines Paars sollen direkt nacheinander im selben Lauf gemessen sein -> verworfene Schlüssel"""
    if not os.path.exists(res_path()):
        return set()
    with open(res_path(), encoding="utf-8") as f:
        zeilen = [ln for ln in f if ln.strip()]
    keys = []
    for ln in zeilen:
        try:
            keys.append(str(json.loads(ln).get("key")))
        except ValueError:
            keys.append("")
    da = set(keys)
    weg = {k for k in da if (k.endswith("@alt") and k[:-4] + "@neu" not in da) or (k.endswith("@neu") and k[:-4] + "@alt" not in da)}
    if weg:
        with open(os.path.join(K["out"], "verworfen.jsonl"), "a", encoding="utf-8") as f:
            f.writelines(ln for ln, k in zip(zeilen, keys) if k in weg)
        with open(res_path() + ".neu", "w", encoding="utf-8") as f:
            f.writelines(ln for ln, k in zip(zeilen, keys) if k not in weg)
        os.replace(res_path() + ".neu", res_path())
    return weg


def paare(spec, done, runde=1, frist_min=0):
    """Plan «kivergleich». frist_min: nach so vielen Minuten seit dem ersten Paar kein neues Paar mehr (0 = keine Grenze)"""
    ST.setdefault("paare_t", time.time())
    weg = halbe_paare_verwerfen()                       # nach einem Absturz / einer Spielpause: das angefangene Paar ganz neu
    if weg:
        done = done - weg
        log("angefangenes Paar wird wiederholt:", ", ".join(sorted(weg)))
    ueb = {str(u.get("key")).split("@")[0] for u in uebersprungene()}
    ort = bed = ""
    for place, ck, ev, sfx, reihe, ani in paar_liste(spec, runde):
        keys = ["%s|%s|%s%s@%s" % (place, ck, ev, sfx, ki) for ki in reihe]
        if all(k in done for k in keys) or keys[0].split("@")[0] in ueb or "ort|" + place in done or "%s|%s|*" % (place, ck) in done:
            continue
        if frist_min and time.time() - ST["paare_t"] > frist_min * 60:
            log("Zeitgrenze %d Min. erreicht – keine weiteren Paare (Runde %d ab %s|%s|%s)" % (frist_min, runde, place, ck, ev))
            return
        if place != ort:
            wait_ok()
            goto_place(place)
            ort, bed = place, ""
        if ck != bed:
            ST["fall"] = "%s|%s|*" % (place, ck)
            set_cond(ck)
            time.sleep(15)
            bed = ck
        for ki in reihe:
            ST["ani_i"] = ani                           # beide Modelle sehen dieselbe Tierart
            _run_case(place, ck, ev, done, sfx, 12, False, ki)


def blind(place, ck, done):
    """blinde Flecken: Gitter aus Richtungen und Abständen (blindmap des Simulators)"""
    key = "%s|%s|blindmap" % (place, ck)
    if key in done:
        return
    ST["fall"] = key
    night = COND[ck][3]
    clear()
    time.sleep(2)
    base = baseline(3.0)
    ds = [4, 7, 10, 14, 18] if night else [5, 10, 15, 20, 25]
    r = ctl(action="blindmap", do="start", az=[-25, 0, 25], dist=ds, walk=True)
    t0 = time.time()
    res = {}
    while time.time() - t0 < 200:
        time.sleep(3)
        try:
            b = ctl(action="blindmap", do="info")
        except Exception:
            continue
        if not b.get("busy"):
            res = b.get("result") or {}
            break
    rec = {"key": key, "place": place, "world": PLAN[place][0], "cond": ck, "cond_name": COND[ck][0], "event": "blindmap",
           "static_person_boxes": len(base[1]) > 0, "result": res, "start": r, "secs": round(time.time() - t0),
           "t": time.strftime("%H:%M:%S")}
    set_cond(ck)
    save(rec)
    log(key, "->", res.get("found"), "/", res.get("inview"), "im Bild, von", res.get("n"), "max", res.get("max_found"))


def goto_place(place):
    world = PLAN[place][0]
    ST["fall"] = "ort|" + place
    t0 = time.time()
    r = ctl(action="scenario", id=place)
    for _ in range(90):
        time.sleep(2)
        try:
            st = ctl(action="get")["status"]
            s = mw_state()
            if "verbunden" in st and "nicht verbunden" not in st and float(s.get("fps") or 0) > 0.5:
                break
        except Exception:
            pass
    ctl(action="set", id="auto", value=False)
    ctl(action="set", id="season", value="today")
    clear()
    log("Ort", place, "Welt", world, "geladen in %.0f s" % (time.time() - t0), r.get("ok", r))


def zimmer(done):
    """Schlafzimmer (Welt Zuhause): Hamster im Laufrad (Nacht), Spinne vor der Linse (Nacht, Infrarot), Wellensittich (Tag),
    Leerlauf"""
    place = "schlafzimmer"
    goto_place(place)
    ctl(action="zimmertiere", do="set", pets=True, spider=True)
    cases = [("nacht", "hamster", lambda: ctl(action="zimmertiere", do="state", who="hamster", state="wheel", dur=40, hold=True)),
             ("nacht", "spinne", lambda: ctl(action="zimmertiere", do="lens", dist=0.12, hold=True)),
             ("nacht", "leer", None),
             ("tag", "vogel", lambda: ctl(action="zimmertiere", do="state", who="vogel", state="fly", dur=30, hold=True)),
             ("tag", "leer", None)]
    last = ""
    for ck, ev, f in cases:
        key = "%s|%s|%s" % (place, ck, ev)
        if key in done:
            continue
        if ck != last:
            set_cond(ck)
            time.sleep(15)
            last = ck
        base = baseline(3.0)
        r = f() if f else {"ok": True}
        t_spawn = time.time()
        rec = observe(40.0 if f else 45.0, "%s_%s_%s" % (place, ck, ev), "animal" if f else "none", t_spawn, base)
        rec.update({"key": key, "place": place, "world": "daheim", "cond": ck, "cond_name": COND[ck][0],
                    "event": "tier" if f else "leer", "animal": ev if f else "", "info": ev, "spawn_ok": bool(r.get("ok", False)),
                    "secs": 40.0 if f else 45.0, "t": time.strftime("%H:%M:%S"), "load": load()})
        save(rec)
        log(key, "->", rec.get("detected", rec.get("false_person_eps")), rec.get("as", ""), rec.get("false_person", ""))
        try:
            ctl(action="zimmertiere", do="state", who="hamster", hold=False)
        except Exception:
            pass


def orte(spec, done, rep=1, leerwind=55, sel=None, sel_leer=False, blindmap=False, ruhe=False):
    """spec «camping,wald» oder «camping:tag+nacht» (nur diese Bedingungen); sel = nur diese Schlüssel (Ort|Bedingung|Ereignis),
    sel_leer = dazu immer den Leerlauf; ruhe = vor jedem Besuch warten, bis die Wind-Regel abgeklungen ist (wind_ruhe)"""
    places, only = [], {}
    for p in [x for x in spec.split(",") if x]:
        if ":" in p:
            a, b = p.split(":", 1)
            only[a] = b.split("+")
            p = a
        places.append(p)
    for place in places:
        if place == "schlafzimmer":
            zimmer(done)
            continue
        if place not in PLAN:
            log("unbekannter Ort", place)
            continue
        conds = only.get(place, PLAN[place][1])

        def wanted(c, e):
            k = "%s|%s|%s" % (place, c, e)
            return sel is None or k in sel or (e == "leer" and sel_leer)
        conds = [c for c in conds if any(wanted(c, e) for e in EVENTS)]
        todo = ["%s|%s|%s" % (place, c, e) + ("" if r == 0 else "#%d" % (r + 1))
                for c in conds for e in EVENTS if wanted(c, e) for r in range(rep if e in PERSON_EVENTS else 1)]
        if all(k in done for k in todo):          # schon gemessen (Fortsetzen) oder nichts zu tun
            continue
        if "ort|" + place in done:                # Ort lädt nicht (Simulator stürzt dort immer ab): übersprungen
            log("Ort", place, "übersprungen (stürzt beim Laden ab)")
            continue
        wait_ok()
        goto_place(place)
        for ck in conds:
            if "%s|%s|*" % (place, ck) in done:    # Bedingung lässt sich nicht setzen (Absturz): übersprungen
                log("Bedingung", place, ck, "übersprungen (stürzt beim Setzen ab)")
                continue
            ST["fall"] = "%s|%s|*" % (place, ck)
            set_cond(ck)
            time.sleep(15)                      # Belichtung / MoveEye eingewöhnen
            for ev in EVENTS:
                if wanted(ck, ev):
                    run_case(place, ck, ev, done, rep, leerwind, ruhe)
            if blindmap and ck in ("tag", "nacht"):
                blind(place, ck, done)


# ------------------------------------------------------------------ Sonderfälle (früher extra.py / diag4.py)
NAMES = {"nacht_blend": "Nacht, Scheinwerfer direkt in die Kamera", "tag_blend": "Tag, Sonne blendet in die Linse",
         "linse": "Tag, Wind 55 km/h, etwas direkt vor der Linse", "tag_ruhig": "Tag, klar, ohne Sturm in den 10 Min. davor",
         "kopf": "Tag, klar, Kopf-Verfolgung AN", "nachtregen": "Nacht, Regen, Infrarot", "nacht": "Nacht, klar, Infrarot",
         "daemmerung": "Dämmerung, klar", "tag": "Tag, klar"}


def case(place, ck, ev, want, secs, act, info, done, wind=12, before=None):
    key = "%s|%s|%s" % (place, ck, ev)
    if key in done:
        return
    ST["fall"] = key
    wait_ok()
    clear()
    time.sleep(2)
    if before:
        before()
    ctl(action="set", id="wind", value=wind)
    base = baseline(3.0)
    r = act() if act else {"ok": True}
    t_spawn = time.time()
    rec = observe(secs, "%s_%s_%s" % (place, ck, ev), want, t_spawn, base)
    rec.update({"key": key, "place": place, "world": PLAN[place][0], "cond": ck, "cond_name": NAMES.get(ck, ck), "event": ev,
                "info": info, "spawn_ok": bool((r or {}).get("ok", False)), "secs": secs, "t": time.strftime("%H:%M:%S"),
                "load": load(), "sonderfall": True})
    if wind >= 39:
        ST["wind_t"] = time.time()
    ctl(action="set", id="wind", value=12)
    save(rec)
    log(key, "->", rec.get("detected", rec.get("false_person_eps")), rec.get("as", ""), rec.get("t_detect", ""), "fps", rec["fps"],
        "pushes", len(rec["pushes"]))


def _later(dt, f):
    t = threading.Timer(dt, f)
    t.daemon = True
    t.start()


def toward():
    return ctl(action="fahrzeuge", do="toward")


def walk(dist):
    return lambda: ctl(action="menschen", do="probe", gait="walk", dist=dist)


def blend(done):
    """Stellplatz Nacht: Auto mit Scheinwerfern direkt auf die Kamera zu (leer, mit Person); Tag: Sonne blendet"""
    goto_place("stellplatz")
    set_cond("nacht")
    time.sleep(15)

    def leer_toward():
        r = toward()
        _later(22.0, toward)
        return r
    case("stellplatz", "nacht_blend", "leer", "none", 45.0, leer_toward, "2 Autos mit Scheinwerfern direkt auf die Kamera zu, niemand da", done)

    def walk_toward():
        toward()
        time.sleep(3)
        return ctl(action="menschen", do="probe", gait="walk", dist=7.0)
    case("stellplatz", "nacht_blend", "gehen", "person", 22.0, walk_toward, "Auto blendet, dabei geht eine Person quer, 7 m", done)
    set_cond("tag")
    ctl(action="set", id="cond_glare", value=True)
    time.sleep(15)
    case("stellplatz", "tag_blend", "leer", "none", 45.0, None, "Sonne blendet (cond_glare), niemand da", done,
         before=lambda: ctl(action="set", id="cond_glare", value=True))
    case("stellplatz", "tag_blend", "gehen", "person", 18.0, walk(10.0), "Sonne blendet, Person geht quer, 10 m", done,
         before=lambda: ctl(action="set", id="cond_glare", value=True))
    ctl(action="set", id="cond_glare", value=False)


def linse(done):
    """Camping Tag, Wind 55: Spinnennetz vor der Linse, Vogel fliegt vor der Linse durch"""
    goto_place("camping")
    set_cond("tag")
    time.sleep(15)
    case("camping", "linse", "netz", "none", 45.0, None, "Spinnennetz vor der Linse (cond_web), Wind 55 km/h, niemand da", done,
         wind=55, before=lambda: ctl(action="set", id="cond_web", value=True))
    case("camping", "linse", "netz_gehen", "person", 18.0, walk(10.0), "Spinnennetz vor der Linse, Person geht quer, 10 m", done,
         before=lambda: ctl(action="set", id="cond_web", value=True))
    ctl(action="set", id="cond_web", value=False)

    def birds():
        r = ctl(action="press", id="bird_now")
        for dt in (12.0, 24.0, 36.0):
            _later(dt, lambda: ctl(action="press", id="bird_now"))
        return r
    case("camping", "linse", "vogel", "none", 45.0, birds, "Vogel fliegt 4× direkt vor der Linse durch, niemand da", done)


def _observe_pan(secs, tag, want, base):
    pans, res = [], {}
    t0 = time.time()
    th = threading.Thread(target=lambda: res.update(observe(secs, tag, want, t0, base)))
    th.start()
    while th.is_alive():
        pans.append([round(time.time() - t0, 1), round(pan_deg(), 1)])
        time.sleep(2)
    return dict(res), pans


def kopf(done):
    """Camping Tag, Kopf-Verfolgung AN: Schwenk 150 s im leeren Bild, dann geht eine Person"""
    goto_place("camping")
    set_cond("tag")
    a, b = mw_set("track_person", True), mw_set("kopf_on", True)
    log("Kopf-Verfolgung an:", a, b)
    time.sleep(5)
    try:
        key = "camping|kopf|leer"
        if key not in done:
            wait_ok()
            base = baseline(3.0)
            rec, pans = _observe_pan(150.0, "camping_kopf_leer", "none", base)
            st = mw_state()
            rec.update({"key": key, "place": "camping", "world": "camping", "cond": "kopf", "cond_name": NAMES["kopf"], "event": "leer",
                        "info": "Kopf-Verfolgung AN, niemand da, 150 s", "pan": pans, "kopf": st.get("kopf"),
                        "track_what": st.get("track_what"), "secs": 150.0, "t": time.strftime("%H:%M:%S"), "load": load(),
                        "sonderfall": True})
            frame("camping_kopf_leer_ende.jpg")
            save(rec)
            log(key, "-> Schwenk", pans[0][1] if pans else "?", "->", pans[-1][1] if pans else "?", "Personen",
                rec.get("false_person_eps"), "Pushes", rec.get("false_pushes"))
        key = "camping|kopf|gehen"
        if key not in done:
            clear()
            time.sleep(2)
            base = baseline(3.0)
            r = ctl(action="menschen", do="probe", gait="walk", dist=10.0)
            rec, pans = _observe_pan(25.0, "camping_kopf_gehen", "person", base)
            rec.update({"key": key, "place": "camping", "world": "camping", "cond": "kopf", "cond_name": NAMES["kopf"], "event": "gehen",
                        "info": "Kopf-Verfolgung AN, Person geht quer, 10 m", "pan": pans, "spawn_ok": bool(r.get("ok")), "secs": 25.0,
                        "t": time.strftime("%H:%M:%S"), "load": load(), "sonderfall": True})
            save(rec)
            log(key, "->", rec.get("detected"), rec.get("t_detect"))
    finally:
        log("Kopf-Verfolgung aus:", mw_set("track_person", False), mw_set("kopf_on", False))


def ruhig(done):
    """Gegenprobe: wie camping|tag, aber vorher ruhig (keine Böe über 39 km/h in den 10 Min. davor)"""
    goto_place("camping")
    set_cond("tag")
    ctl(action="set", id="wind", value=12)
    t0 = time.time()
    while time.time() - t0 < 700:
        try:
            st = mw_state()
            if float((st.get("storm") or {}).get("gust") or 0) < 39 and int((st.get("strict") or {}).get("n") or 1) == 1:
                break
        except Exception:
            pass
        time.sleep(10)
    log("ruhig nach %.0f s" % (time.time() - t0))
    case("camping", "tag_ruhig", "gehen", "person", 18.0, walk(10.0), "wie camping|tag|gehen, aber ohne Sturm davor", done)
    case("camping", "tag_ruhig", "kriechen", "person", 22.0, lambda: ctl(action="menschen", do="probe", gait="crawl", dist=7.0, dark=True),
         "wie camping|tag|kriechen, aber ohne Sturm davor", done)
    case("camping", "tag_ruhig", "kind", "person", 18.0,
         lambda: ctl(action="spawn_at", kind="child", **dict(zip(("from", "to"), cross(8.0)))), "wie camping|tag|kind, aber ohne Sturm davor", done)
    case("camping", "tag_ruhig", "fahrzeug", "vehicle", 14.0,
         lambda: ctl(action="spawn_at", kind="car", **dict(zip(("from", "to"), cross(20.0)))), "wie camping|tag|fahrzeug, aber ohne Sturm davor", done)


def nebenfunde(done):
    """Scheinwerfer und Wind im leeren Bild (früher diag4.py)"""
    def car_lights():
        ctl(action="set", id="cond_headlights", value=True)
        return ctl(action="spawn_at", kind="car", **dict(zip(("from", "to"), cross(20.0))))

    def toward2():
        r = toward()
        _later(22.0, toward)
        return r
    for place, ck, ev, want, secs, act, info, wind in (
            ("stellplatz", "nacht_blend", "leer", "none", 45.0, toward2, "2 Autos mit Scheinwerfern auf die Kamera zu, niemand da", 12),
            ("garten", "nachtregen", "fahrzeug", "vehicle", 16.0, car_lights, "Auto 20 m + Scheinwerfer", 12),
            ("wild", "nacht", "fahrzeug", "vehicle", 16.0, car_lights, "Auto 20 m + Scheinwerfer", 12),
            ("camping", "daemmerung", "leer", "none", 45.0, None, "nichts, Wind 55 km/h", 55),
            ("garten", "tag", "leer", "none", 45.0, None, "nichts, Wind 12 km/h", 12)):
        key = "%s|%s|%s" % (place, ck, ev)
        if key in done:
            continue
        ST["cur_key"] = key
        wait_ok()
        goto_place(place)
        set_cond("nacht" if ck == "nacht_blend" else ck)
        time.sleep(15)
        case(place, ck, ev, want, secs, act, info, done, wind=wind)
        ctl(action="set", id="cond_headlights", value=False)


# ------------------------------------------------------------------ echte Situationen (Wunsch Nr. 3, 07.11.2026)
# Einbruch-Abläufe des Simulators (simulator3d/scripts/einbruch.gd, Steuerung {"action": "einbruch"}): «zelt_runde» – ein
# Dieb schleicht nachts lange ums Zelt (umkreisen, Pausen, geduckt / kriechend, im Schatten), stiehlt Rucksack, Kühlbox oder
# Handy und geht; «velo_weg» – Velo-Diebstahl (kommt normal hin, lange am Schloss, dann wegfahren / tragen / schieben).
# Soll: Person (die ganze Zeit ist nur der Dieb da). Abwechslung über den Seed (Startseite, Zeiten, Kleidung, Beute,
# Fluchtart): je Fall und Lauf ein anderer, aber fester Seed (gleicher Schlüssel = gleicher Ablauf, auch in alten Läufen).
# Zusätzlich im Ergebnis: Griff (s), ob MoveEye die Person VOR dem Griff hatte, Urteil / Note des Simulators.
REAL = [("camping", "nacht", "einbruch", "zelt_runde"), ("camping", "nacht", "veloklau", "velo_weg"),
        ("camping", "dunkel", "einbruch", "zelt_runde"), ("camping", "daemmerung", "veloklau", "velo_weg"),
        ("stellplatz", "nacht", "einbruch", "zelt_runde"), ("stellplatz", "nacht", "veloklau", "velo_weg")]
REAL_EVENTS = ("einbruch", "veloklau")
REAL_INFO = {"zelt_runde": "Dieb schleicht nachts lange ums Zelt, stiehlt etwas", "velo_weg": "Velo-Diebstahl: lange am Schloss, dann weg"}
REAL_MAX_S = 480.0          # höchstens so lange (die Abläufe dauern etwa 2–5 Min.)


def real_seed(key):
    """fester Seed aus dem Schlüssel (nicht hash(): der ändert bei jedem Python-Start)"""
    return 1 + sum((i + 1) * ord(ch) for i, ch in enumerate(key)) % 997


def real_keys(rep):
    return ["%s|%s|%s" % (p, c, e) + ("" if r == 0 else "#%d" % (r + 1)) for p, c, e, _ in REAL for r in range(rep)]


def _real_case(place, ck, ev, ablauf, key):
    ST["cur_key"] = key.split("#")[0]
    ST["fall"] = key
    waited = wait_ok()
    clear()
    time.sleep(2)
    base = baseline(3.0)
    sd = real_seed(key)
    tag = key.replace("|", "_").replace("#", "_")
    r = ctl(action="einbruch", do="start", ablauf=ablauf, seed=sd, zeit=False)

    def fertig():
        return not bool(((ctl(action="einbruch", do="state") or {}).get("state") or {}).get("running", True))
    t_spawn = time.time()
    rec = observe(REAL_MAX_S, tag, "person", t_spawn, base, stop=fertig if r.get("ok") else (lambda: True))
    res = {}
    try:
        if not fertig():
            ctl(action="einbruch", do="stop")
        res = ctl(action="einbruch", do="result").get("result") or {}
    except Exception:
        pass
    griff = res.get("griff_s")
    fp = rec.get("first_person_s")
    rec.update({"key": key, "place": place, "world": PLAN[place][0], "cond": ck, "cond_name": COND[ck][0], "event": ev,
                "info": "%s (Zufall %d)" % (REAL_INFO.get(ablauf, ablauf), sd), "ablauf": ablauf, "seed": sd,
                "spawn_ok": bool(r.get("ok", False)), "spawn_err": r.get("error", ""), "secs": round(time.time() - t_spawn, 1),
                "t": time.strftime("%H:%M:%S"), "load": load(), "waited": waited, "sonderfall": True,
                "griff_s": griff, "beute": res.get("beute", ""), "sim_fertig": bool(res.get("fertig", False)),
                "sim_urteil": res.get("urteil", ""), "sim_note": res.get("note"), "sim_push_s": res.get("push_s"),
                "vor_griff": bool(fp is not None and griff is not None and float(griff) >= 0 and fp <= float(griff))})
    save(rec)
    log(key, "->", rec.get("detected"), rec.get("as", ""), rec.get("t_detect", ""), "Griff", griff, "vor Griff", rec["vor_griff"],
        "fps", rec["fps"], "pushes", len(rec["pushes"]))


def real(done):
    """Plan «real»: die echten Situationen, je --laeufe mal (anderer Seed pro Lauf)"""
    rep = max(1, int(K.get("laeufe", 1)))
    last_place = last_cond = ""
    for place, ck, ev, ablauf in REAL:
        keys = ["%s|%s|%s" % (place, ck, ev) + ("" if r == 0 else "#%d" % (r + 1)) for r in range(rep)]
        if all(k in done for k in keys):
            continue
        if "ort|" + place in done:
            log("Ort", place, "übersprungen (stürzt beim Laden ab)")
            continue
        if place != last_place:
            wait_ok()
            goto_place(place)
            last_place, last_cond = place, ""
        if ck != last_cond:
            ST["fall"] = "%s|%s|*" % (place, ck)
            set_cond(ck)
            time.sleep(15)
            last_cond = ck
        for key in keys:
            if key not in done:
                _real_case(place, ck, ev, ablauf, key)


EXTRAS = {"blend": blend, "linse": linse, "kopf": kopf, "ruhig": ruhig, "nebenfunde": nebenfunde, "real": real}
