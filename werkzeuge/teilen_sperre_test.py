#!/usr/bin/env python3
"""Teilen nur mit verpixelten Gesichtern (5.23.0, Teile 375 / 370 / 550, Besitzer 22.12.2026), über echte Webabfragen
(Flask-Test-Client, ohne Browser): fehlt der Gesichts-Erkenner oder scheitert er, geben /rec/share (Bild, Video) und das
Tagebuch-Bild mit ?share=1 nichts heraus und nennen den Grund in der Sprache der Seite; Ansehen und Herunterladen bleiben
Byte für Byte wie bisher; mit Erkenner oder ausgeschalteter Einstellung geht Teilen wie bisher.

  python3 werkzeuge/teilen_sperre_test.py [--datei X.py]
"""
import argparse
import glob
import os
import re
import sys
import tempfile

import cv2
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = []


def ok(b, t):
    print(("  ok     " if b else "  FEHLER ") + t, flush=True)
    if not b:
        FEHLER.append(t)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei", default=""); a = ap.parse_args()
    key = lambda p: tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    datei = os.path.abspath(a.datei or max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("_3_0_2.py")), key=key))
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_teilen_")
    ns = {"__name__": "mw_teilen_test", "__file__": datei}
    with open(datei, encoding="utf-8") as f:
        exec(compile(f.read(), datei, "exec"), ns)
    CFG, FB = ns["CFG"], ns["FACEBLUR"]; d = tempfile.mkdtemp(prefix="mw_teilen_rec_")
    CFG.update(lang="de", https_extra=False, login_https_only=False, record_dir=d, share_logo=False, share_gps=False, share_blur_faces=True)
    jpg = cv2.imencode(".jpg", np.full((240, 320, 3), 90, np.uint8))[1].tobytes()
    bild, film, tier = "person_20261222_200000.jpg", "person_20261222_200100.mp4", "fox_20261222_200000.jpg"
    vw = cv2.VideoWriter(os.path.join(d, film), cv2.VideoWriter_fourcc(*"mp4v"), 10.0, (320, 240))
    for _ in range(5):
        vw.write(np.full((240, 320, 3), 90, np.uint8))
    vw.release()
    os.makedirs(ns["diary_dir"](), exist_ok=True)
    for p in (os.path.join(d, bild), os.path.join(ns["diary_dir"](), tier)):
        with open(p, "wb") as f:
            f.write(jpg)
    ns["_DIARY_NAME"] = re.compile(r"^fox_\d+_\d+\.jpg$")          # der Name des Test-Bildes
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start(); cl = ws.app.test_client()
    teilen = {"Bild": "/rec/share/" + bild + "?x=1", "Video": "/rec/share/" + film + "?x=1", "Tagebuch": "/diary/img/" + tier + "?share=1"}
    ns["_faceblur_init"] = lambda: None; FB["tried"] = True
    modell = ns["ai_model_paths"]; ns["ai_model_paths"] = lambda: (None, None)

    class Kaputt:
        def detectMultiScale(self, *x, **k):
            raise cv2.error("test")

    class Heil:
        def detectMultiScale(self, *x, **k):
            return []
    for lage, casc, how, wort in (("Erkenner fehlt", None, "", {"de": "Gesichts-Erkenner", "fr": "détecteur", "it": "rilevatore", "rm": "detectur", "en": "detector"}),
                                  ("Erkenner scheitert", Kaputt(), "faces", {"de": "unkenntlich", "fr": "méconnaissables", "it": "irriconoscibili", "rm": "nunenconuschentas",
                                                                             "en": "unrecognisable"})):
        FB.update(casc=casc, prof=None, hog=None, net=None, how=how)
        for was, u in teilen.items():
            for L in ("de", "fr", "it", "rm", "en"):
                r = cl.get(u + "&lang=" + L); t = r.get_data()
                ok(r.status_code == 500 and r.mimetype == "text/plain" and wort[L] in t.decode("utf-8", "replace"), f"{lage}, {was} ({L}): gesperrt, Grund genannt ({r.status_code})")
        for was, u, p in (("Bild ansehen", "/rec/file/" + bild, os.path.join(d, bild)), ("Bild herunterladen", "/rec/file/" + bild + "?dl=1", os.path.join(d, bild)),
                          ("Video herunterladen", "/rec/file/" + film + "?dl=1", os.path.join(d, film)), ("Tagebuch ansehen", "/diary/img/" + tier, os.path.join(ns["diary_dir"](), tier))):
            r = cl.get(u)
            with open(p, "rb") as f:
                ok(r.status_code == 200 and r.get_data() == f.read(), f"{lage}: {was} wie bisher")
        it = [x for x in ns["health_check"]("de")["items"] if x["id"] == "share"]
        ok(bool(it) == (how == ""), f"{lage}: Selbstcheck {'nennt es' if how == '' else 'ohne Eintrag'}")
    FB.update(casc=Heil(), how="faces")
    ok(all(cl.get(teilen[k]).status_code == 200 for k in ("Bild", "Tagebuch", "Video")), "mit Erkenner: Teilen geht wie bisher")
    FB.update(casc=None, how=""); CFG["share_blur_faces"] = False
    ok(cl.get(teilen["Bild"]).status_code == 200, "Einstellung ausgeschaltet: Teilen wie bisher")
    ns["ai_model_paths"] = modell
    print("OK" if not FEHLER else f"FEHLER: {len(FEHLER)}"); sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
