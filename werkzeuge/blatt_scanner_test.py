#!/usr/bin/env python3
"""Test «📄 Blatt-Scanner» (Teil 639zzzzzzzzzzzzzq) – künstliche Blätter, Ersatz-Cloud, nie das echte Internet.

  M) messen (nur OpenCV, ohne MoveEye): Blätter mit echter Schrift (de / fr / en) auf dunklem, hellem, weissem und grünem Tisch, schräg von der
     Seite, 0 / 90 / 180 / 270° ± 15°, Schatten, Hand am Rand, 66° und 102° Blickwinkel: Genauigkeit der Ecken, Trefferquote der Drehung,
     A4 erkannt; ohne Blatt wird keines behauptet. --mehr N: dazu N zufällige Aufnahmen.
  A) im eigenen Prozess: Foto trotz Person im Bild, wartet bei Alarm / Aufnahme / Folgen / scharf mit Person, Privatzone schwarz; vor der
     Freigabe geht nichts an die Cloud; danach genau die gezeigten Bytes, keine Werkzeuge, kein Verlauf; geschwärzte Bildpunkte schwarz (auch
     im gesendeten Bild); Claude meldet «falsch gedreht» -> einmal drehen und neu lesen, nie öfter; Chat: scan_sheet nur auf Befehl.
  F) Autofokus nur fürs Scan-Foto (Ersatz-Kameras mit den echten Klassen PiCamSource / CvSource): Pi-Kamera mit und ohne Linsenmotor, USB mit
     festem Fokus / Dauer-Autofokus / ohne, Netzwerkkamera, Simulator; Zeitüberschreitung, «findet nichts», Fehler beim Foto, Alarm mittendrin,
     niemand wartet mehr, Kamera neu geöffnet, verlorener Befehl: der alte Fokus ist IMMER zurück, die Kamera liefert dauernd Bilder.
  B) über HTTP: Rechte (Gast / Kind), Ablauf mit der Demo-Kamera, Speichern im Rucksack «Nur für mich».
     --browser: Handy 390 × 844 (echte Berührung), Handy quer, PC (Maus): Ecke ziehen (springt nicht, langsam = halb), Lupenfenster neben dem
     Finger mit dem richtigen Bildausschnitt, Schwärzen, Rückgängig, Freigeben, Text kopieren, Aufgabe lösen im Chat, Karte im Chat.

  python3 werkzeuge/blatt_scanner_test.py [--datei X.py] [--nur m,a,f,b] [--mehr N] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud)

FEHLER = K.FEHLER
ok = K.ok


class Folge:
    """answers of the stand-in cloud one after the other (the last one stays)"""
    def __init__(self, *teile):
        self.t, self.n = teile, 0

    def __len__(self):
        return 1

    def __getitem__(self, _i):
        k = min(self.n, len(self.t) - 1)
        self.n += 1
        return [("text", self.t[k])]


T.SCRIPT.update({
    "Scanne das Blatt": [[("tool", "scan_sheet", {})], [("text", "Bitte prüfe das Blatt in der Karte und gib es frei.")]],
    "XUNGEFRAGT": [[("tool", "scan_sheet", {})], [("text", "Das darf ich nicht.")]],
    "Read the sheet": Folge("TOP: UP\nZeile eins\nZeile zwei"),
    "Solve the sheet": Folge("TOP: UP\n**1.** 27 + 38 = 65"),
})

# ---- künstliche Blätter -----------------------------------------------------------------------------------------------------------
TEXTE = {
    "de": ["Arbeitsblatt Mathematik", "Name: ____________   Datum: ________", "1. Rechne aus und schreibe den Rechenweg auf.", "   a) 27 + 38 =          b) 91 - 46 =",
           "2. Ein Zug fährt um 8:15 Uhr in Bern ab und", "   kommt um 9:47 Uhr an. Wie lange dauert die Fahrt?", "3. Welche Zahl ist grösser: 0.75 oder 3/5?", "   Begründe deine Antwort in einem Satz.",
           "4. Zeichne ein Rechteck mit 6 cm Länge und", "   4 cm Breite. Berechne den Umfang.", "Tipp: Lies zuerst alle Aufgaben genau durch."],
    "fr": ["Exercices de français", "1. Complète les phrases avec le bon verbe.", "   Hier, nous (aller) au marché avec Julie.", "2. Mets les phrases au pluriel :", "   Le cheval mange une pomme rouge.",
           "3. Réponds par une phrase complète.", "   Quel temps fait-il aujourd'hui ?", "   Pourquoi le garçon est-il en retard ?", "Bonne chance !"],
    "en": ["Reading worksheet", "The old lighthouse stood on a cliff above the", "sea. Every evening the keeper climbed the long", "stairs and lit the lamp. One night a storm came", "and the light went out.",
           "1. Who climbed the stairs every evening?", "2. What happened during the storm?", "3. Write three sentences about the keeper."],
}


def schrift(px, fett=False):
    from PIL import ImageFont
    for p in ("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if fett else "Regular"), "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if fett else "")):
        if os.path.isfile(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default(size=px)


def blatt(sprache="de", w=1240, h=1754, dichte=1.0, seed=0):
    """an upright sheet (A4, 150 dpi) with real type"""
    from PIL import Image, ImageDraw
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (246, 247, 248)); d = ImageDraw.Draw(im)
    y = int(0.07 * h); x = int(0.09 * w)
    z = TEXTE[sprache]
    for i, t in enumerate(z):
        px = 46 if i == 0 else rnd.choice((30, 32, 34))
        px = int(px * w / 1240.0)
        if y > 0.92 * h:
            break
        d.text((x, y), t, font=schrift(px, i == 0), fill=(28, 28, 34)); y += int(px * (2.1 if i == 0 else 1.75) / dichte)
        if t.endswith("?") or "=" in t:
            for _k in range(1 if rnd.random() < 0.5 else 2):
                y += int(20 * w / 1240); d.line((x, y, w - x, y), fill=(150, 150, 160), width=2); y += int(34 * w / 1240)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def tisch(art, w, h, seed=0):
    r = np.random.RandomState(seed)
    base = {"dunkel": (38, 52, 74), "hell": (150, 178, 205), "weiss": (214, 218, 220), "gruen": (60, 96, 58)}[art]
    n = cv2.resize(r.rand(h // 40 + 2, 14).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - 0.5
    m = cv2.GaussianBlur(r.rand(h, w).astype(np.float32), (3, 3), 0) - 0.5
    amp = {"dunkel": 26, "hell": 22, "weiss": 7, "gruen": 18}[art]
    return np.clip(np.array(base, np.float32)[None, None] + (n * amp + m * 10)[..., None], 0, 255)


def foto(sheet, winkel=0.0, neigung=40.0, art="dunkel", w=2304, h=1296, schatten=False, hand=False, fov=66.0, abstand=1.0, versatz=(0, 0), seed=0, breite_mm=210.0):
    """the sheet flat on a table, seen by a camera that looks down at an angle -> (photo, the 4 corners of the sheet: its own top
    left, top right, bottom right, bottom left)"""
    r = np.random.RandomState(seed)
    sh, sw = sheet.shape[:2]
    bw, bh = breite_mm, breite_mm * sh / sw
    f = w / 2.0 / math.tan(math.radians(fov) / 2)
    a, t = math.radians(winkel), math.radians(neigung)       # t: 0 = straight down
    dist = 430.0 * abstand
    P = np.array([[-bw / 2, -bh / 2], [bw / 2, -bh / 2], [bw / 2, bh / 2], [-bw / 2, bh / 2]])
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    P = P @ R.T + np.array(versatz, float)
    Y = P[:, 1] * math.cos(t); Z = dist - P[:, 1] * math.sin(t)
    q = np.stack([w / 2 + f * P[:, 0] / Z, h / 2 + f * Y / Z], axis=1)
    lo, hi = q.min(axis=0), q.max(axis=0)                               # always the whole sheet in the photo (moved, made smaller)
    k = min(1.0, 0.94 * w / (hi[0] - lo[0]), 0.94 * h / (hi[1] - lo[1]))
    q = (q - [w / 2, h / 2]) * k + [w / 2, h / 2]
    lo, hi = q.min(axis=0), q.max(axis=0)
    q = q + np.maximum(0, 0.025 * np.array([w, h]) - lo) - np.maximum(0, hi - 0.975 * np.array([w, h]))
    img = tisch(art, w, h, seed)
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), q.astype(np.float32))
    S2 = np.diag([2.0, 2.0, 1.0])                                       # drawn at twice the size, then made small (no jagged letters)
    ss = cv2.resize(cv2.warpPerspective(sheet, S2 @ H, (2 * w, 2 * h), flags=cv2.INTER_LINEAR), (w, h), interpolation=cv2.INTER_AREA)
    mk = cv2.warpPerspective(np.full((sh, sw), 255, np.uint8), H, (w, h), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
    sd = cv2.GaussianBlur(np.roll(mk, (5, 4), (0, 1)), (0, 0), 6)       # the thin shadow of the sheet on the table
    img = img * (1 - 0.30 * sd[..., None])
    img = img * (1 - mk[..., None]) + ss.astype(np.float32) * mk[..., None]
    if schatten:                                                        # the shadow of an arm / a lamp across everything
        s = np.zeros((h, w), np.float32)
        cv2.fillPoly(s, [np.array([[int(w * 0.35), 0], [int(w * 0.62), 0], [int(w * 0.9), h], [int(w * 0.55), h]], np.int32)], 1.0)
        img = img * (1 - 0.42 * cv2.GaussianBlur(s, (0, 0), w / 70)[..., None])
    if hand:                                                            # a hand holds the sheet at one side
        c = q[[1, 2]].mean(axis=0)
        v = c - q.mean(axis=0); v = v / np.hypot(*v)
        L = w * 0.055
        for k in range(4):
            o = c + np.array([-v[1], v[0]]) * (k - 1.5) * L * 0.62
            cv2.line(img, tuple(int(x) for x in o + v * L * 3), tuple(int(x) for x in o - v * L * 0.5), (118, 150, 205), int(L * 0.55), cv2.LINE_AA)
        cv2.circle(img, tuple(int(x) for x in c + v * L * 2.6), int(L * 1.5), (112, 144, 198), -1, cv2.LINE_AA)
    g = np.linspace(0.82, 1.08, w)[None, :, None]
    img = np.clip(img * g + r.normal(0, 3.0, img.shape), 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(img, (3, 3), 0), q


def ohne_blatt(art, w=2304, h=1296, seed=0):
    img = tisch(art, w, h, seed)
    cv2.circle(img, (int(w * .3), int(h * .5)), int(h * .16), (60, 60, 190), -1, cv2.LINE_AA)
    cv2.circle(img, (int(w * .3), int(h * .5)), int(h * .12), (30, 40, 60), -1, cv2.LINE_AA)
    cv2.line(img, (int(w * .6), int(h * .2)), (int(w * .8), int(h * .7)), (40, 160, 220), 22, cv2.LINE_AA)
    r = np.random.RandomState(seed)
    return np.clip(img + r.normal(0, 3.0, img.shape), 0, 255).astype(np.uint8)


def bild_teil():
    """the picture part of quelle/ alone (without MoveEye)"""
    p = glob.glob(os.path.join(REPO, "quelle", "*_blatt_scan_claude.py"))[0]
    src = open(p, encoding="utf-8").read()
    ns = {"cv2": cv2, "np": np, "math": math}
    exec(re.search(r"BLATT_BILD_PY = r'''(.*?)'''", src, re.S).group(1), ns)
    return ns


def pruefe(ns, img, q, fov):
    """-> (error of the worst corner in % of the picture width or None, sure, turned right, A4)"""
    c, good = ns["bs_find"](img)
    qo = ns["bs_order"](q)
    e = None if c is None else float(min(np.hypot(*(np.roll(c, k, 0) - qo).T).max() for k in range(4))) / img.shape[1] * 100
    use = c if e is not None and e < 1 else qo
    flat, a4 = ns["bs_flat"](img, use, fov)
    rot, _sure = ns["bs_direction"](flat)
    k = int(np.argmin(np.hypot(*(use - q[0]).T)))
    return e, good, rot == {0: 0, 1: 270, 2: 180, 3: 90}[k], bool(a4)


def teil_m(mehr):
    print("M) Ecken und Drehung messen", flush=True)
    ns = bild_teil()
    faelle, i = [], 0
    for art in ("dunkel", "hell", "weiss", "gruen"):
        for ex in ("", "schatten", "hand"):
            for wi in (0, 90, 180, 270):
                i += 1
                faelle.append((("de", "fr", "en")[i % 3], wi + (i * 13) % 31 - 15, dict(neigung=(20, 40, 55)[i % 3], art=art, schatten=ex == "schatten", hand=ex == "hand", seed=i,
                                                                                      abstand=(1.0, 1.15, 1.35)[(i // 2) % 3])))
    rnd = random.Random(1)
    for k in range(mehr):
        a = dict(neigung=rnd.uniform(0, 58), art=rnd.choice(("dunkel", "hell", "weiss", "gruen")), schatten=rnd.random() < .4, hand=rnd.random() < .3, seed=k + 100, abstand=rnd.uniform(.85, 1.35),
                 fov=rnd.choice((66, 102)))
        a["abstand"] *= .65 if a["fov"] == 102 else 1
        faelle.append((rnd.choice(("de", "fr", "en")), rnd.uniform(0, 360), a))
    E, R, A, schlecht, t = [], [], [], [], 0.0
    for sp, wi, a in faelle:
        img, q = foto(blatt(sp, seed=a["seed"]), wi, **a)
        t0 = time.time(); e, good, rot, a4 = pruefe(ns, img, q, a.get("fov", 66.0)); t += time.time() - t0
        E.append(e if good and e is not None else 100.0); R.append(rot); A.append(a4)
        if E[-1] > 1 or not rot:
            schlecht.append("%s %s° %s: Ecken %s, Drehung %s" % (sp, round(wi), {k: (round(v, 2) if isinstance(v, float) else v) for k, v in a.items()}, e, rot))
    gut = [e for e in E if e < 1.0]
    print("  gemessen: %d Fotos · Ecken gefunden (< 1 %% der Bildbreite daneben) %d · Fehler Mitte %.3f %%, 95 %% unter %.3f %%, höchstens %.3f %% · Drehung richtig %d · A4 erkannt %d · %.2f s pro Foto"
          % (len(E), len(gut), np.median(gut), np.percentile(gut, 95), max(gut), sum(R), sum(A), t / len(E)), flush=True)
    for s in schlecht:
        print("    daneben: " + s)
    ok(len(gut) >= 0.95 * len(E) and np.percentile(gut, 95) < 0.25, "Ecken: %d / %d gefunden, 95 %% unter %.3f %% der Bildbreite" % (len(gut), len(E), np.percentile(gut, 95)))
    ok(sum(R) >= 0.95 * len(R), "Drehung: %d / %d richtig" % (sum(R), len(R)))
    ok(sum(A) >= 0.93 * len(A), "A4 erkannt: %d / %d" % (sum(A), len(A)))
    falsch = [a for a in ("dunkel", "hell", "weiss", "gruen") for sd in (1, 2, 3) if ns["bs_find"](ohne_blatt(a, seed=sd))[1]]
    ok(not falsch, "kein Blatt auf dem Tisch: keines behauptet (%s)" % falsch)
    s = blatt("de", w=1240, h=1240)
    img, q = foto(s, 20, 35, "dunkel", seed=5)
    r, a4 = ns["bs_ratio"](ns["bs_find"](img)[0], img.shape[1], img.shape[0], 66.0)
    ok(not a4 and 0.95 < r < 1.05, "quadratisches Blatt: Verhältnis geschätzt %.3f" % r)


TEIL_A = r'''
import base64, json, os, sys, threading, time, types
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import blatt_scanner_test as S
import cv2, numpy as np
T, ok = S.T, K.ok
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_blatt_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
C, TZ, ST = ns["CFG"], ns["TZ"], ns["STATE"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True, armed=False,
         claude_web_on=False, claude_code_on=False, claude_cam_on=True, sim_on=False)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
logs = []
_le = ns["log_event"]
ns["log_event"] = lambda kind, msg, *a, **k: (logs.append(str(msg)), _le(kind, msg, *a, **k))[1]
ok(ns["bs_selftest"]().startswith("corners"), "Selbsttest des Teils")
FOTO, Q = S.foto(S.blatt("de", seed=3), 95, 35, "hell", w=2304, h=1296, seed=3)
class Src:
    def lupe_hires(self):
        return FOTO.copy()
cam = Src()
w = types.SimpleNamespace(notifier=None, frame_out=None, frame_raw=None, raw_until=0.0, rec_name="", cap=cam)
ns["WATCH_REF"]["w"] = w
stop = []
def loop():                                                    # the camera loop
    while not stop:
        ns["lupe_svc_hooks"](cam); time.sleep(0.03)
threading.Thread(target=loop, daemon=True).start()
api = lambda **d: ns["bs_api"](d, "de")
# ---- the photo: with a person in the picture, waits during an alarm …
ST["persons"] = 1
r, c = api(action="shot")
ok(c == 200 and r["scan"]["kind"] == "sensor" and r["scan"]["w"] == 2304 and r["scan"]["found"] == "yes", "Foto in voller Auflösung, obwohl jemand im Bild ist (%s)" % r)
e = np.hypot(*((np.array(r["scan"]["corners"]) * [2304, 1296]) - ns["bs_order"](Q)).T).max()
ok(e < 4, "Ecken über die Schnittstelle: %.1f px daneben" % e)
C["armed"] = True
r2, c2 = api(action="shot")
ok(c2 == 409 and r2["wait"] and "scharf" in r2["error"], "Schutz scharf + Person: wartet (%s)" % r2.get("error"))
ST["persons"] = 0; ns["LUPE_HI"]["demand_t"] = 0.0
ok(api(action="shot")[1] == 200 and api(action="shot")[1] == 409, "scharf ohne Person: ein Foto, das nächste erst nach 10 s")
C["armed"] = False
for k, v, wort in (("recording", True, "Aufnahme"), ("tracking", True, "folgt")):
    ST[k] = v; r2, c2 = api(action="shot"); ST[k] = False
    ok(c2 == 409 and r2["wait"] and wort in r2["error"], "%s: wartet (%s)" % (k, r2.get("error")))
ns["KOPF"]["alarm"] = True; r2, c2 = api(action="shot"); ns["KOPF"]["alarm"] = False
ok(c2 == 409 and "Alarm" in r2["error"], "Alarm: wartet (%s)" % r2.get("error"))
keep = list(ns["ZONES"])
ns["ZONES"][:] = [{"mode": "privacy", "points": [[0.0, 0.0], [0.2, 0.0], [0.2, 0.2], [0.0, 0.2]], "name": "x"}]
im = ns["lupe_take"](cam)[0]; ns["ZONES"][:] = keep
ok(not im[5:200, 5:400].any(), "Privatzone im Foto schwarz")
# ---- corners -> sheet -> black -> release
sid = r["scan"]["id"]
r, c = api(action="cut", id=sid, corners=r["scan"]["corners"])
o = r["scan"]["out"]
ok(c == 200 and o["a4"] == "A4" and o["h"] > o["w"] and max(o["w"], o["h"]) <= 2000, "ausgeschnitten, A4 hoch (%s)" % o)
n0 = len(cl.reqs)
for a in ("read", "solve", "save"):
    r2, c2 = api(action=a, id=sid, sha=o["sha"])
    ok(c2 == 400 and "freigeben" in r2["error"], "vor der Freigabe: %s abgelehnt" % a)
r, c = api(action="black", id=sid, box=[0.1, 0.05, 0.5, 0.06])
sh = ns["BS"]["shots"][sid]
def schwarz(jpg, b, tol=12):
    a = cv2.imdecode(np.frombuffer(jpg, np.uint8), 1); h, w_ = a.shape[:2]
    p = a[int((b[1] + .004) * h):int((b[1] + b[3] - .004) * h), int((b[0] + .004) * w_):int((b[0] + b[2] - .004) * w_)]
    return int(p.max()) <= tol
ok(schwarz(sh["jpg"], [0.1, 0.05, 0.5, 0.06]) and r["scan"]["out"]["n"] == 1, "geschwärzt: Bildpunkte im JPEG schwarz")
r, c = api(action="undo", id=sid)
ok(not schwarz(ns["BS"]["shots"][sid]["jpg"], [0.1, 0.05, 0.5, 0.06], 60) and r["scan"]["out"]["n"] == 0, "rückgängig")
r, c = api(action="black", id=sid, box=[0.1, 0.05, 0.5, 0.06])
alt = o["sha"]
r2, c2 = api(action="approve", id=sid, sha=alt)
ok(c2 == 409, "Freigabe eines anderen Bilds als des gezeigten abgelehnt")
r, c = api(action="approve", id=sid, sha=r["scan"]["out"]["sha"])
sha = r["scan"]["out"]["sha"]; gezeigt = sh["jpg"]
ok(c == 200 and r["scan"]["ok"] and sh["img"] is None and np.array_equal(sh["flat"], sh["out"]), "freigegeben; das Foto und das ungeschwärzte Blatt sind weg")
ok(len(cl.reqs) == n0, "bis hier ging nichts an die Cloud")
ok(api(action="undo", id=sid)[1] == 400, "nach der Freigabe kein Rückgängig mehr")
# ---- read: only this picture, no tools; the stand-in says «wrong way up» once, then always
def warten(job):
    for _n in range(600):
        r, c = api(action="job", job=job)
        if r["job"]["fin"]:
            return r
        time.sleep(0.05)
cid0 = ns["cc_new"]()[0]["id"]
c0 = ns["cc_load"](cid0); c0["msgs"] = [{"role": "user", "text": "GEHEIMER VERLAUF"}, {"role": "assistant", "text": "ok"}]; ns["cc_save"](c0)
def bild_von(b):
    ps = [p for m in b["messages"] for p in (m["content"] if isinstance(m["content"], list) else []) if p.get("type") == "image"]
    return [base64.b64decode(p["source"]["data"]) for p in ps]
r, c = api(action="read", id=sid, sha=sha)
j = warten(r["job"])
b = cl.reqs[n0]["body"]
ok(j["job"]["text"] == "Zeile eins\nZeile zwei" and not j["job"]["err"] and len(cl.reqs) == n0 + 1, "Text gelesen, ohne die erste Zeile (%r %s)" % (j["job"]["text"], j["job"]["err"]))
ok(bild_von(b) == [gezeigt], "gesendet: genau die freigegebenen Bytes, ein Bild")
ok("tools" not in b and len(b["messages"]) == 1 and "GEHEIMER" not in json.dumps(b) and "DATA" in b["system"], "keine Werkzeuge, kein Verlauf")
ok(schwarz(bild_von(b)[0], [0.1, 0.05, 0.5, 0.06]), "im gesendeten Bild ist die Stelle schwarz")
day = list(ns["ck_load"]()["days"].values())[-1]["chat"]["claude-sonnet-5-5"]
ok(day["n"] >= 1, "Kosten beim Chat gezählt (%s)" % day)
T.SCRIPT["Read the sheet"] = S.Folge("TOP: LEFT", "TOP: UP\nRichtig gelesen")
n1 = len(cl.reqs)
r, c = api(action="read", id=sid, sha=sha); j = warten(r["job"])
a0 = cv2.imdecode(np.frombuffer(bild_von(cl.reqs[n1]["body"])[0], np.uint8), 1); a1 = cv2.imdecode(np.frombuffer(bild_von(cl.reqs[n1 + 1]["body"])[0], np.uint8), 1)
d = np.abs(cv2.rotate(a0, cv2.ROTATE_90_CLOCKWISE).astype(int) - a1.astype(int)).mean() if a0.shape[0] == a1.shape[1] else 999
ok(len(cl.reqs) == n1 + 2 and j["job"]["text"] == "Richtig gelesen" and j["job"]["turned"] == 90 and d < 3, "falsch gedreht: 90° gedreht und einmal neu gelesen (Abweichung %.2f)" % d)
sha = j["scan"]["out"]["sha"]
T.SCRIPT["Read the sheet"] = S.Folge("TOP: DOWN", "TOP: DOWN\nTrotzdem")
n1 = len(cl.reqs)
r, c = api(action="read", id=sid, sha=sha); j = warten(r["job"])
ok(len(cl.reqs) == n1 + 2 and j["job"]["text"] == "Trotzdem", "höchstens eine Wiederholung")
sha = j["scan"]["out"]["sha"]
# ---- solve: the answer in the chat
n1 = len(cl.reqs)
r, c = api(action="solve", id=sid, sha=sha, cid=cid0)
for _n in range(400):
    if ns["CC"]["jobs"][r["job"]["id"]].get("fin"):
        break
    time.sleep(0.05)
c1 = ns["cc_load"](cid0); b = cl.reqs[n1]["body"]
ok(c1["msgs"][-1]["text"].startswith("**1.** 27 + 38 = 65") and c1["msgs"][-2]["role"] == "user" and c1["msgs"][-2]["files"][0]["thumb"], "Antwort im Claude-Chat")
ok("tools" not in b and "GEHEIMER" not in json.dumps(b) and len(bild_von(b)) == 1, "Aufgabe lösen: keine Werkzeuge, kein Verlauf")
ok("data" not in c1["msgs"][-2]["files"][0] and not bild_von({"messages": ns["cc_messages"](c1, "anthropic")[1]}), "das Blatt geht mit späteren Nachrichten nicht nochmals mit")
# ---- the backpack
r, c = api(action="save", id=sid, sha=sha)
m = [x for x in TZ["files"].values()]
ok(c == 200 and m and m[-1]["area"] == "mine" and m[-1]["owner"] == "admin" and m[-1]["name"].startswith("Blatt "), "gespeichert, nur für ihn (%s)" % r)
ok(not ns["tausch_can_see"](m[-1], {"key": "anna", "perms": {"files_view"}, "admin": False}), "andere sehen es nicht")
# ---- Claude starts it only when asked
def ask(q, cid=""):
    j, e = ns["cc_ask"](cid, q, None, "", "de", False); t = time.time()
    while j and time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j
n2 = len(cl.reqs)
j = ask("Scanne das Blatt vor dir bitte")
a = [x for x in j.get("acts") or [] if x.get("op") == "scan"]
ok(a and a[0]["scan"] in ns["BS"]["shots"], "«Scanne das Blatt»: Karte im Chat (%s)" % j.get("acts"))
ok(all(not bild_von(x["body"]) for x in cl.reqs[n2:]) and any(t["name"] == "scan_sheet" for t in cl.reqs[n2]["body"]["tools"]), "Claude sieht das Bild vor der Freigabe nicht")
j = ask("XUNGEFRAGT wie geht es dir?")
ok(not any(x.get("op") == "scan" for x in j.get("acts") or []) and any(x.get("op") == "scan_no" for x in j.get("acts") or []), "ungefragt: abgelehnt")
C["claude_cam_on"] = False
ok("scan_sheet" not in [t["name"] for t in ns["ccf_tool_defs"]("anthropic")], "Schalter «Kamerabild ansehen» aus: kein Werkzeug")
ns["BS"]["shots"][sid]["t"] -= 9999
ok(api(action="get", id=sid)[1] == 404, "nach 10 Minuten vergessen")
ok(not any("Zeile eins" in x or T.KEY in x for x in logs), "Inhalt und Schlüssel nie im Protokoll")
stop.append(1)
print("RESULT " + json.dumps(K.FEHLER))
'''


TEIL_F = r'''
import json, os, sys, threading, time, types
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import cv2, numpy as np
ok = K.ok
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_blatt_f", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
C, HI, BACK = ns["CFG"], ns["BS_HI"], ns["BS_AF_BACK"]
C.update(lang="de", armed=False, sim_on=False, cam_rotate="0", cam_mirror=False)
logs = []
ns["log_event"] = lambda kind, msg, *a, **k: logs.append(str(msg))
W, H = 1280, 720


class Libcam:
    """picamera2 / libcamera as in their source: controls count from the next picture on, a mode switch throws waiting ones away, in the
    automatic mode LensPosition is ignored, in the manual mode there is no AfState; the lens stays where it is"""
    def __init__(self, motor=True, scan=0.7, end=2, lens=1.0):
        self.camera_controls = {"AeEnable": (0, 1, 1)}
        if motor:
            self.camera_controls.update(AfMode=(0, 2, 0), AfTrigger=(0, 1, 0), LensPosition=(0.0, 15.0, 1.0))
        self.camera_idx = 0; self.sensor_resolution = (2304, 1296)
        self.motor, self.scan, self.end, self.lens = motor, scan, end, lens
        self.mode, self.state, self.t0, self.wait, self.sets = 0, 0, 0.0, {}, []
        self.lose = 0; self.boom = False; self.closed = False; self.shot_lens = None

    def set_controls(self, c):
        if self.closed:
            raise RuntimeError("closed")
        for k in c:
            if k not in self.camera_controls:
                raise RuntimeError("Control %s is not advertised by libcamera" % k)
        self.sets.append(dict(c))
        if self.lose and "LensPosition" in c:
            self.lose -= 1; return
        self.wait.update(c)

    def _req(self):
        if self.closed:
            raise RuntimeError("closed")
        time.sleep(0.02)
        c, self.wait = self.wait, {}
        if "AfMode" in c and c["AfMode"] != self.mode:
            self.mode = c["AfMode"]; self.state = 0
        if self.mode == 1 and c.get("AfTrigger") == 0:
            self.state, self.t0 = 1, time.time()
        if self.mode == 0 and "LensPosition" in c:
            self.lens = c["LensPosition"]
        if self.state == 1:
            self.lens = 3.3
            if time.time() - self.t0 > self.scan:
                self.state = self.end; self.lens = 8.0 if self.end == 2 else 14.0

    def capture_metadata(self):
        self._req()
        md = {"ScalerCrop": (0, 0, 2304, 1296)}
        if self.motor:
            md.update(LensPosition=self.lens, AfState=self.state)
        return md

    def capture_array(self, name):
        self._req()
        return np.full((H, W, 3), int(self.lens * 10), np.uint8)

    def create_still_configuration(self, **k):
        return k

    def switch_mode_and_capture_array(self, cfg, name):
        self.wait = {}
        if self.boom:
            raise RuntimeError("still failed")
        self.shot_lens = self.lens; time.sleep(0.05)
        return np.full((1296, 2304, 3), int(self.lens * 10), np.uint8)

    def stop(self): pass
    def close(self): self.closed = True


class V4l:
    """cv2.VideoCapture on V4L2: -1 = unknown; the focus value is refused while the automatic is on. ff: FFMPEG (0, set says no)"""
    def __init__(self, auto=0, focus=40, ff=False):
        self.p = {cv2.CAP_PROP_AUTOFOCUS: auto, cv2.CAP_PROP_FOCUS: focus}; self.ff = ff; self.sets = []; self.closed = False

    def get(self, k):
        return 0.0 if self.ff else float(self.p.get(k, -1))

    def set(self, k, v):
        if self.closed or self.ff or self.p.get(k, -1) < 0:
            return False
        if k == cv2.CAP_PROP_FOCUS and self.p[cv2.CAP_PROP_AUTOFOCUS]:
            return False
        self.sets.append((k, v)); self.p[k] = v
        return True

    def read(self):
        time.sleep(0.03)
        if self.p[cv2.CAP_PROP_AUTOFOCUS] == 1 and not self.ff:
            self.p[cv2.CAP_PROP_FOCUS] = 200
        return True, np.full((H, W, 3), max(0, int(self.p[cv2.CAP_PROP_FOCUS])), np.uint8)

    def release(self): self.closed = True


def pi(**k):
    s = ns["PiCamSource"].__new__(ns["PiCamSource"]); s.cam = Libcam(**k); s.size = (W, H)
    return s


w = types.SimpleNamespace(notifier=None, frame_out=None, frame_raw=None, raw_until=0.0, rec_name="", cap=None)
ns["WATCH_REF"]["w"] = w
stat = {"n": 0, "gap": 0.0, "t": 0.0}


def loop():                                                    # like the camera loop of 410: read, black zones, frame_raw
    while True:
        c = w.cap
        if c is None:
            time.sleep(0.01); continue
        good, f = c.read(); t = time.time()
        if good:
            stat["n"] += 1; stat["gap"] = max(stat["gap"], t - stat["t"]) if stat["t"] else 0.0; stat["t"] = t
            if t < w.raw_until:
                w.frame_raw = ns["apply_privacy"](f).copy()
threading.Thread(target=loop, daemon=True).start()


def ruhig(sek=6.0):                                            # until everything is set back and checked
    t = time.time()
    while (BACK or HI["run"]) and time.time() - t < sek:
        time.sleep(0.02)
    return not BACK and HI["run"] is None


def scan(s, mitten=None):
    del logs[:]
    w.cap = s; w.frame_raw = None; time.sleep(0.15); stat.update(n=0, gap=0.0, t=0.0)
    if mitten:
        threading.Timer(0.4, mitten).start()
    t = time.time(); img, kind, why = ns["bs_photo"](); dt = time.time() - t
    fertig = ruhig()
    return types.SimpleNamespace(v=None if img is None else int(img[300, 600, 0]), kind=kind, why=why, dt=dt, fertig=fertig, gap=stat["gap"], n=stat["n"], log=[x for x in logs if "autofocus" in x])


# ---- Pi camera with a lens motor
s = pi(); r = scan(s)
ok(r.v == 80 and r.kind == "sensor" and r.dt < 2.0 and not r.log, "Pi-Kamera: scharf gestellt, dann das Sensor-Foto (%s)" % r)
ok(r.fertig and s.cam.lens == 1.0 and s.cam.mode == 0, "Pi-Kamera: Linse und Betriebsart wie vorher")
ok(r.gap < 0.35 and r.n > 15, "die Kamera-Schleife lief währenddessen weiter (längste Lücke %.2f s, %d Bilder)" % (r.gap, r.n))
r = scan(s)
ok(r.v == 80 and r.fertig and s.cam.lens == 1.0, "zweites Foto gleich")
s = pi(lens=4.2); s._lupe_off = time.time() + 60; r = scan(s)
ok(r.v == 80 and r.kind == "frame" and r.fertig and abs(s.cam.lens - 4.2) < 1e-6, "Pi-Kamera ohne Sensor-Foto: Kamerabild, auch scharf gestellt (%s)" % r)
s = pi(scan=99); r = scan(s)
ok(r.v == 10 and 2.4 < r.dt < 4.0 and len(r.log) == 1 and r.fertig and s.cam.lens == 1.0, "Zeitüberschreitung: nach 2.5 s Foto wie bisher, eine Zeile (%s)" % r)
s = pi(end=3); r = scan(s)
ok(r.v == 10 and len(r.log) == 1 and r.fertig and s.cam.lens == 1.0, "nichts zum Scharfstellen: Foto mit dem alten Fokus (%s)" % r)
s = pi(); s.cam.boom = True; r = scan(s)
ok(r.v == 80 and r.kind == "frame" and r.fertig and s.cam.lens == 1.0, "Fehler beim Sensor-Foto: Kamerabild, Fokus zurück (%s)" % r)
s = pi(); alt = ns["cam_orient"]
def bumm(_f):
    raise ValueError("x")
ns["cam_orient"] = bumm; r = scan(s); ns["cam_orient"] = alt
ok(r.v is not None and r.fertig and s.cam.lens == 1.0, "Fehler beim Verarbeiten: Fokus zurück (%s)" % r)
s = pi(scan=99)
def alarm():
    ns["KOPF"]["alarm"] = True
r = scan(s, alarm); ns["KOPF"]["alarm"] = False
ok(r.v is None and r.kind == "wait" and r.dt < 1.0 and r.fertig and s.cam.lens == 1.0, "Alarm mittendrin: sofort abgebrochen, Fokus zurück (%s)" % r)
s = pi(scan=99)
def weg():
    HI["want"] = 0.0
r = scan(s, weg)
ok(r.fertig and s.cam.lens == 1.0, "niemand wartet mehr: Fokus zurück")
s = pi(); s.cam.lose = 2; r = scan(s)
ok(r.v == 80 and r.fertig and s.cam.lens == 1.0 and len([1 for c in s.cam.sets if "LensPosition" in c]) == 3, "Zurücksetzen ging zweimal verloren: nachgeprüft und wiederholt")
s = pi(scan=99); s2 = pi(lens=3.3)
def neu():
    w.cap = s2; s.release()
r = scan(s, neu)
ok(r.fertig and s2.cam.lens == 1.0 and s2.cam.mode == 0, "Kamera mittendrin neu geöffnet: die neue bekommt den alten Fokus (%s, Linse %s)" % (r, s2.cam.lens))
s = pi(motor=False); r = scan(s)
ok(r.v == 10 and r.kind == "sensor" and r.dt < 1.0 and len(r.log) == 1 and not s.cam.sets, "Pi-Kamera ohne Linsenmotor: Foto wie bisher, nichts verstellt, eine Zeile (%s)" % r)
C["armed"] = True; ns["LUPE_HI"]["demand_t"] = 0.0; s = pi(); r = scan(s); r2 = scan(s); C["armed"] = False
ok(r.v == 80 and r.fertig and r2.kind == "wait", "Schutz scharf: ein Foto, das nächste erst nach 10 s")
# ---- USB
A, FO = cv2.CAP_PROP_AUTOFOCUS, cv2.CAP_PROP_FOCUS
usb = lambda **k: ns["CvSource"](V4l(**k), (W, H))
s = usb(); r = scan(s)
ok(r.v == 200 and r.kind == "frame" and 1.9 < r.dt < 3.0 and r.gap < 0.2, "USB mit festem Fokus: Autofokus fürs Foto (%s)" % r)
ok(r.fertig and s.cap.p[A] == 0 and s.cap.p[FO] == 40, "USB: Autofokus wieder aus, alter Wert zurück (%s)" % s.cap.p)
s = usb(auto=1); r = scan(s)
ok(r.v == 200 and r.dt < 0.6 and not s.cap.sets, "USB mit Dauer-Autofokus: nichts verstellt, keine Wartezeit (%s)" % r)
s = usb(auto=-1, focus=-1); r = scan(s)
ok(r.kind == "frame" and r.dt < 0.6 and len(r.log) == 1 and not s.cap.sets, "USB ohne Autofokus: Foto wie bisher (%s)" % r)
s = usb()
s3 = usb(auto=-1, focus=-1)
def usb_zu():
    w.cap = s3; time.sleep(0.1); s.release()
r = scan(s, usb_zu)
ok(s.cap.p[A] == 0 and s.cap.p[FO] == 40 and r.fertig, "USB-Kamera mittendrin geschlossen: vorher zurückgesetzt (%s)" % s.cap.p)
s = usb(ff=True); r = scan(s)
ok(r.kind == "frame" and r.dt < 0.6 and len(r.log) == 1 and not s.cap.sets, "Netzwerkkamera: Foto wie bisher, eine Zeile (%s)" % r)
C["sim_on"] = True; s = ns["SimCamSource"](usb(ff=True), ns["_sim_token"]()); r = scan(s); C["sim_on"] = False
ok(r.kind == "frame" and r.dt < 0.6 and len(r.log) == 1 and not s.src.cap.sets, "Simulator: Foto wie bisher, eine Zeile (%s)" % r)
w.cap = None
print("RESULT " + json.dumps(K.FEHLER))
os._exit(0)
'''


def teil_a(datei, tmp, code=None, titel="A) im eigenen Prozess"):
    print(titel, flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", code or TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append(titel[:2] + " abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def raw(op, url, user="admin", pw=K.PW):
    import urllib.request as ur
    try:
        with op.open(ur.Request(url, headers={"Authorization": "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()}), timeout=30) as x:
            return x.status, x.read()
    except ur.HTTPError as e:
        return e.code, b""


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser" if browser else ""), flush=True)
    img, q = foto(blatt("de", seed=4), 88, 30, "dunkel", w=2880, h=1620, seed=4, abstand=0.9)
    pfad = os.path.join(tmp, "foto.png"); cv2.imwrite(pfad, img)
    os.environ["MW_BLATT_TEST"] = pfad
    cl = T.Cloud()
    store = os.path.join(tmp, "store"); os.makedirs(store)
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": T.KEY, "storage_path": store, "tausch_on": True,
           "claude_web_on": False, "claude_code_on": False,
           "tours_auto": False}                                  # the tour of the page comes late on a slow computer and would lie over the buttons
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        r = {}
        for _n in range(30):                                     # the camera of the demo needs a moment
            c, r = api("/api/blatt", {"action": "shot"})
            if c == 200 and r["scan"]["kind"] == "sensor" and r["scan"]["found"] == "yes":
                break                                            # (before that: the plain picture of the demo, without a sheet)
            if c == 200:
                api("/api/blatt", {"action": "drop", "id": r["scan"]["id"]})
            time.sleep(1)
        ok(r.get("ok") and r["scan"]["kind"] == "sensor" and r["scan"]["found"] == "yes", "Foto + Ecken über HTTP (%s)" % str(r)[:200])
        sid = r["scan"]["id"]
        for u, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123")):
            cs = [api("/api/blatt", {"action": "shot"}, u, pw)[0], api("/api/blatt", None, u, pw)[0], raw(op, base + "/api/blatt/foto.jpg?id=" + sid, u, pw)[0], raw(op, base + "/blatt.js", u, pw)[0]]
            ok(all(x in (401, 403) for x in cs), "%s: alles gesperrt %s" % (u, cs))
            ok(b"window.MWBLT = " not in raw(op, base + "/", u, pw)[1], "%s: kein Scan-Knopf auf der Seite" % u)
        ok(b"window.MWBLT = " in raw(op, base + "/")[1], "Administrator: Scan-Knopf auf der Seite")
        c, r = api("/api/blatt", {"action": "cut", "id": sid, "corners": r["scan"]["corners"]})
        sha = r["scan"]["out"]["sha"]
        st, b = raw(op, base + "/api/blatt/bild.jpg?id=%s&v=%s" % (sid, sha))
        import hashlib
        ok(st == 200 and hashlib.sha256(b).hexdigest()[:24] == sha, "die Seite zeigt genau die Bytes der Prüfsumme")
        ok(raw(op, base + "/api/blatt/bild.jpg?id=%s&v=alt" % sid)[0] == 404, "altes Bild nie unter neuer Freigabe")
        c, r = api("/api/blatt", {"action": "drop", "id": sid})
        ok(c == 200 and raw(op, base + "/api/blatt/foto.jpg?id=" + sid)[0] == 404, "verworfen = weg")
        ok(not cl.reqs, "nichts an die Cloud")
        if browser:
            browser_teil(base, api, cl, bilder, img)
    finally:
        os.environ.pop("MW_BLATT_TEST", None)
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


class Finger:
    """one finger (phone: real touch over CDP) or the mouse"""
    def __init__(self, pg, touch):
        self.pg, self.c = pg, pg.context.new_cdp_session(pg) if touch else None

    def __call__(self, art, x=0, y=0):
        if self.c is None:
            if art == "move":
                self.pg.mouse.move(x, y)
            elif art == "down":
                self.pg.mouse.move(x, y); self.pg.mouse.down()
            else:
                self.pg.mouse.up()
            return
        self.c.send("Input.dispatchTouchEvent", {"type": {"down": "touchStart", "move": "touchMove", "up": "touchEnd"}[art], "touchPoints": [] if art == "up" else [{"x": x, "y": y}]})


LINSE = """() => { const l = document.getElementById('blt-lens'), r = l.getBoundingClientRect(); return {hidden: l.hidden, x: r.left, y: r.top, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight}; }"""


def ziehen(pg, f, name, img):
    """drag the corner bottom left: no jump, slow = half, the window beside the finger with the right cut-out"""
    pos = lambda: pg.evaluate("() => { const s = MWBLTUI.state().q, r = document.getElementById('blt-photo').getBoundingClientRect(); return s.map(p => [r.left + p[0] * r.width, r.top + p[1] * r.height]).concat([[r.width, r.height]]); }")
    y0 = pg.evaluate("() => { const w = document.querySelector('.fx-win'); return [scrollY, w ? w.scrollTop : 0]; }")
    a = pos(); i = 3; x, y = a[i][0] + 9, a[i][1] - 7             # the finger is a little beside the corner
    f("down", x, y); pg.wait_for_timeout(150)
    b = pos(); ln = pg.evaluate(LINSE)
    ok(math.hypot(b[i][0] - a[i][0], b[i][1] - a[i][1]) < 0.01 and not ln["hidden"], "%s: antippen: die Ecke springt nicht, das Lupenfenster ist da" % name)

    def daneben(ln, x, y):
        dx = max(ln["x"] - x, 0, x - ln["x"] - ln["w"]); dy = max(ln["y"] - y, 0, y - ln["y"] - ln["h"])
        return math.hypot(dx, dy)
    weg_, seiten = [daneben(ln, x, y)], {ln["x"] > x}
    for _k in range(20):                                          # slow: 1 px every 30 ms
        x += 1; f("move", x, y); pg.wait_for_timeout(30)
    c = pos()
    ok(8 <= c[i][0] - b[i][0] <= 13, "%s: langsam 20 px gezogen = die Ecke %.1f px" % (name, c[i][0] - b[i][0]))
    v = pg.evaluate("() => ({d: document.getElementById('blt-lens').toDataURL('image/png'), q: MWBLTUI.state().q[3]})")
    L = cv2.imdecode(np.frombuffer(base64.b64decode(v["d"].split(",")[1]), np.uint8), 1)
    H, W = img.shape[:2]; r = 132 / 4 / 2 * W / c[4][0]
    cx, cy = v["q"][0] * W, v["q"][1] * H
    ref = cv2.warpAffine(img, np.float32([[L.shape[1] / (2 * r), 0, L.shape[1] / 2 - cx * L.shape[1] / (2 * r)], [0, L.shape[0] / (2 * r), L.shape[0] / 2 - cy * L.shape[0] / (2 * r)]]), (L.shape[1], L.shape[0]))
    ga, gb = (cv2.GaussianBlur(cv2.cvtColor(z, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(float).ravel() for z in (L, ref))
    kor = float(np.corrcoef(ga, gb)[0, 1]) if gb.std() > 3 else 1.0
    ok(kor > 0.85, "%s: im Lupenfenster steht die Stelle der Ecke, 4-fach (Übereinstimmung %.2f)" % (name, kor))
    pg.screenshot(path=os.path.join(BILDER, "ziehen_%s.png" % name))
    breite = pg.evaluate("() => innerWidth")
    ziel = [(breite - 14, y - 60), (14, y - 90), (x, y)]          # quick to both edges and back
    for zx, zy in ziel:
        sx, sy = x, y
        for k in range(1, 7):
            x, y = sx + (zx - sx) * k / 6, sy + (zy - sy) * k / 6
            f("move", x, y); pg.wait_for_timeout(12)
        ln = pg.evaluate(LINSE); weg_.append(daneben(ln, x, y)); seiten.add(ln["x"] > x)
    ok(min(weg_) >= 25, "%s: das Fenster liegt nie unter dem Finger (kleinster Abstand %.0f px, beide Seiten %s)" % (name, min(weg_), len(seiten) == 2))
    f("up"); pg.wait_for_timeout(100)
    ok(pg.evaluate(LINSE)["hidden"] and pg.evaluate("() => { const w = document.querySelector('.fx-win'); return [scrollY, w ? w.scrollTop : 0]; }") == y0, "%s: losgelassen: Fenster weg, die Seite hat nicht gescrollt" % name)
    # put the corner back where it was found
    pg.evaluate("p => { const q = MWBLTUI.state().q, r = document.getElementById('blt-photo').getBoundingClientRect(); q[3][0] = (p[0] - r.left) / r.width; q[3][1] = (p[1] - r.top) / r.height; dispatchEvent(new Event('resize')); }", a[i])


BILDER = ""


def browser_teil(base, api, cl, bilder, img):
    global BILDER
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True); BILDER = bilder
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("quer", {"width": 844, "height": 390}, True), ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark", http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/", wait_until="domcontentloaded")
            pg.wait_for_selector("#lv-b-blatt", state="attached", timeout=40000); K.weg(pg); pg.wait_for_timeout(1200)
            pg.evaluate("() => { document.getElementById('lv-tools').scrollIntoView({block: 'center'}); }")
            r = pg.locator("#video").bounding_box(); (pg.touchscreen.tap if mob else pg.mouse.click)(r["x"] + r["width"] * .5, r["y"] + r["height"] * .6); pg.wait_for_timeout(700)
            r = pg.evaluate("() => { const b = document.getElementById('lv-b-blatt'), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [Math.round(r.width), Math.round(r.height), !!e && b.contains(e)]; }")
            ok(r[0] >= 32 and r[1] >= 32 and r[2], "%s: Scan-Knopf im Live-Bild sichtbar und frei %s" % (name, r))
            pg.screenshot(path=os.path.join(bilder, "live_%s.png" % name))
            n0 = len(cl.reqs)
            if name == "handy":                                   # wide-angle and thermal camera: more buttons on a small picture
                pg.evaluate("() => { const tb = document.getElementById('lv-tools'); { const b = document.createElement('button'); b.className = 'tst'; b.textContent = 'x'; tb.appendChild(b); } mwLupe.fit(); }")
                pg.wait_for_timeout(300); pg.locator("#qsw").scroll_into_view_if_needed()
                pg.wait_for_function("() => { const q = document.getElementById('qs-blatt'); return q && !q.classList.contains('na'); }", timeout=40000)
                r = pg.evaluate("() => { const q = document.getElementById('qs-blatt'), b = [...document.querySelectorAll('#lv-tools button')].filter(x => x.getClientRects().length); "
                                "return [getComputedStyle(document.getElementById('lv-b-blatt')).display, new Set(b.map(x => Math.round(x.getBoundingClientRect().left))).size, q.textContent]; }")
                ok(r[0] == "none" and r[1] <= 2 and "Blatt scannen" in r[2], "handy: zu viele Knöpfe im kleinen Bild -> Schnellschalter unter dem Bild, höchstens zwei Spalten (%s)" % r)
                pg.evaluate("() => document.getElementById('qs-blatt').click()"); pg.wait_for_selector("#blt-photo .blt-c", timeout=40000)
                pg.click(".fx-win .fx-x"); pg.wait_for_function("() => !document.querySelector('.blt')", timeout=8000)
                pg.evaluate("() => { document.querySelectorAll('#lv-tools .tst').forEach(x => x.remove()); mwLupe.fit(); }")
            pg.evaluate("() => document.getElementById('lv-b-blatt').click()")
            pg.wait_for_selector("#blt-photo .blt-c", timeout=40000); pg.wait_for_timeout(1200)
            pg.screenshot(path=os.path.join(bilder, "ecken_%s.png" % name))
            f = Finger(pg, mob)
            ziehen(pg, f, name, img)
            pg.click("#blt-next"); pg.wait_for_selector("#blt-out img", timeout=20000); pg.wait_for_timeout(500)
            sw = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
            ok(sw[0] <= sw[1], "%s: nichts ragt seitlich heraus %s" % (name, sw))
            pg.click("#blt-black")
            r = pg.locator("#blt-out").bounding_box()
            f("down", r["x"] + r["width"] * .1, r["y"] + r["height"] * .1)
            for k in range(1, 9):
                f("move", r["x"] + r["width"] * (.1 + .06 * k), r["y"] + r["height"] * (.1 + .01 * k)); pg.wait_for_timeout(15)
            f("up"); pg.wait_for_function("() => MWBLTUI.state().s.out.n === 1", timeout=10000)
            pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(bilder, "schwarz_%s.png" % name))
            y = pg.evaluate("() => ['blt-rot', 'blt-black', 'blt-undo', 'blt-ok'].map(i => { const r = document.getElementById(i).getBoundingClientRect(); return [Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })")
            ok(y[0][0] == y[1][0] == y[2][0] and max(a[1] for a in y) <= vp["width"], "%s: Drehen, Schwärzen, Rückgängig in einer Zeile (unterster Knopf endet bei %d von %d px)" % (name, y[3][2], vp["height"]))
            r = pg.locator("#blt-out").bounding_box()
            ok(r["height"] >= min(290, vp["height"] * .5) and r["y"] + r["height"] <= vp["height"], "%s: das Blatt gross genug zum Prüfen (%d × %d px)" % (name, r["width"], r["height"]))
            ok(pg.evaluate("() => { const b = document.getElementById('cgd-btn'); return !b || getComputedStyle(b).visibility === 'hidden'; }"), "%s: der schwebende 🤖 liegt nicht über dem Scanner" % name)
            pg.click("#blt-undo"); pg.wait_for_function("() => MWBLTUI.state().s.out.n === 0", timeout=10000)
            w0 = pg.evaluate("() => MWBLTUI.state().s.out.w"); pg.click("#blt-rot"); pg.wait_for_function("w => MWBLTUI.state().s.out.w !== w", arg=w0, timeout=10000)
            for _k in range(3):
                sha = pg.evaluate("() => MWBLTUI.state().s.out.sha"); pg.click("#blt-rot"); pg.wait_for_function("s => MWBLTUI.state().s.out.sha !== s", arg=sha, timeout=10000)
            ok(pg.evaluate("() => MWBLTUI.state().s.out.w") == w0, "%s: Schwärzen, Rückgängig, ⟳ viermal" % name)
            ok(len(cl.reqs) == n0, "%s: vor der Freigabe nichts gesendet" % name)
            pg.click("#blt-ok"); pg.wait_for_selector("#blt-save", timeout=10000); pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(bilder, "freigegeben_%s.png" % name))
            pg.click("#blt-save"); pg.wait_for_function("() => /Im Rucksack gespeichert/.test(document.querySelector('.blt-h').textContent)", timeout=10000)
            ok(True, "%s: im Rucksack gespeichert" % name)
            pg.click("#blt-read"); pg.wait_for_function("() => { const c = document.getElementById('blt-copy'); return c && !c.disabled; }", timeout=30000)
            pg.fill("#blt-text", "Zeile eins korrigiert"); pg.evaluate("() => { window.__k = ''; document.addEventListener('copy', () => { window.__k = String(document.activeElement.value || getSelection()); }, true);"
                                                                      " Object.defineProperty(window, 'isSecureContext', {value: false}); }")
            pg.click("#blt-copy"); pg.wait_for_function("() => /Kopiert/.test(document.getElementById('blt-copy').textContent)", timeout=5000)
            ok(pg.evaluate("() => window.__k") == "Zeile eins korrigiert", "%s: Text kopiert, auch ohne https" % name)
            pg.screenshot(path=os.path.join(bilder, "text_%s.png" % name))
            pg.click("#blt-tback"); pg.wait_for_selector("#blt-solve"); pg.click("#blt-solve")
            pg.wait_for_url(re.compile(r"/claude"), timeout=20000)
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-md')].some(x => x.textContent.includes('27 + 38 = 65'))", timeout=30000)
            pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(bilder, "chat_%s.png" % name))
            cur = pg.evaluate("() => localStorage.getItem('mw-cc-cur')")
            neu = api("/api/claude/state")[1]["state"]["convs"][0]["id"]
            ok(cur == neu and pg.evaluate("() => document.querySelectorAll('.cc-me').length") == 1, "%s: das neue Gespräch ist offen (%s, %s)" % (name, cur, neu))
            ok(all("tools" not in r_["body"] for r_ in cl.reqs[n0:]), "%s: Aufgabe gelöst, Antwort im Chat, keine Werkzeuge" % name)
            if name != "quer":                                    # the card in the chat
                pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=20000)
                pg.fill("#cc-q", "Scanne das Blatt"); pg.click("#cc-go")
                pg.wait_for_selector(".blt-card button", timeout=40000); pg.wait_for_timeout(800)
                pg.locator(".blt-card button").last.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(bilder, "karte_%s.png" % name))
                pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=20000)
                pg.locator(".blt-card button").last.click(); pg.wait_for_selector("#blt-photo .blt-c", timeout=20000); pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(bilder, "karte_offen_%s.png" % name))
                pg.click("#blt-next"); pg.click("#blt-ok"); pg.click("#blt-solve")
                pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-md')].filter(x => x.textContent.includes('27 + 38 = 65')).length >= 2 && !document.querySelector('.blt')", timeout=30000)
                ok(True, "%s: Karte im Chat -> freigeben -> Antwort im selben Gespräch" % name)
                pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=20000)
                api("/api/ui", {"set": {"mw-cc-cur": cur}}); pg.wait_for_timeout(1500)
                pg.reload(wait_until="domcontentloaded"); pg.wait_for_selector(".blt-card button", timeout=30000)
                # the same inside the window of «Mehr» (a frame)
                pg.goto(base + "/more#f=/claude", wait_until="domcontentloaded")
                fr = pg.wait_for_selector(".fx-win iframe", timeout=30000).content_frame(); fr.wait_for_selector(".blt-card button", timeout=30000); pg.wait_for_timeout(1500); K.weg(pg)      # the tour of the page around it
                fr.evaluate("() => [...document.querySelectorAll('.blt-card button')].pop().click()"); fr.wait_for_selector(".blt-st", timeout=20000); pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(bilder, "rahmen_%s.png" % name))
                pg.locator(".fx-win .fx-x").click(); fr.wait_for_function("() => !document.querySelector('.blt')", timeout=8000)
                ok(pg.locator(".fx-win iframe").count() == 1, "%s: im Fenster von «Mehr»: × schliesst nur den Scanner" % name)
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="m,a,f,b")
    ap.add_argument("--mehr", type=int, default=0)
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "blatt_scanner_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("📄 Blatt-Scanner · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_blatt_")
    try:
        if "m" in a.nur:
            teil_m(a.mehr)
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "f" in a.nur:
            teil_a(datei, tmp, TEIL_F, "F) Autofokus nur fürs Scan-Foto")
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("📄 Blatt-Scanner: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
