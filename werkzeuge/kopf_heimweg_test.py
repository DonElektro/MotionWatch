#!/usr/bin/env python3
"""Der Kopf kommt nach dem Folgen immer nach Hause (Teile 162 / 410; 31.12.2026).

  python3 werkzeuge/kopf_heimweg_test.py [--datei webcam_bewegung_X_Y_Z.py]

Gefunden mit nachtstart_test: Sieht die Kamera eine Person nur sehr kurz (kürzer als die 0,25 s zwischen zwei Blicken von 162),
folgt der Kopf ein Stück, und niemand schickte ihn zurück - nach 8 s galt die neue Richtung als Heimat. Der bewachte Platz war
nicht mehr im Bild. Hier laufen die echten _kopf_tick und servo_goto (ohne Servo) mit gestellter Uhr:
  1. langes Folgen, 2. ganz kurzes Folgen, 3. kurzes Folgen während der Heimfahrt, 4. mehrmals kurz: immer zurück auf den alten Platz,
  5. von Hand gedreht: die Hand bestimmt die Heimat (bleibt so), 6. «zurück nach Hause» aus: der Kopf bleibt (bleibt so),
  7. ohne Folgen: dreht der Alarm selbst den Kopf, kommt er auch zurück, 8. in 410 merkt sich jedes Folgen (Person und Bewegung) den Vermerk track_seen.
In 5.47.0 waren 2, 3, 4 und 8 rot."""
import argparse
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = []


def ok(b, t):
    print(("  ok     " if b else "  FEHLER ") + t, flush=True)
    if not b:
        FEHLER.append(t)


def neueste():
    v = lambda p: tuple(int(x) for x in re.findall(r"_(\d+)", os.path.basename(p)))
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=v)


class Uhr:
    """time with a clock that the test moves"""
    def __init__(self, echt):
        self.echt, self.t = echt, 1_800_000_000.0

    def __getattr__(self, k):
        return getattr(self.echt, k)

    def time(self):
        return self.t

    def sleep(self, s):
        self.t += s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    datei = os.path.abspath(ap.parse_args().datei or neueste())
    g = {"__name__": "mw_heimweg_test", "__file__": datei}
    sys.argv = [datei]
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), g)
    C, S, K, M = g["CFG"], g["STATE"], g["KOPF"], g["MANUAL"]
    U = g["time"] = Uhr(g["time"])
    g["save_settings"] = lambda *a, **k: None
    g["log_event"] = lambda *a, **k: None
    for n in ("_kopf_walk_tick", "_kopf_noise_tick", "_kopf_ov_tick", "_kopf_glance_tick"):
        g[n] = lambda *a, **k: None
    wege = []
    echt = g["kopf_move"]

    def fahrt(p, t, who, *a, **k):
        wege.append(p)
        if stoer:
            stoer.pop()()
            return False                                      # somebody else set another target (servo_goto)
        return echt(p, t, who, *a, **k)
    stoer = []
    g["kopf_move"] = fahrt

    def folge(pan, ticks=0):
        """what 410 does with a person: turn, STATE tracking on (and off again after so many looks of 162; 0 = between two looks)"""
        C["pan"] = pan; S["tracking"] = True
        if "track_seen" in K:
            K["track_seen"] = True
        lauf(ticks)
        S["tracking"] = False

    def lauf(n):
        for _ in range(n):
            U.t += 0.25; g["_kopf_tick"]()

    def neu(**cfg):
        C.update(dict({"pan": 20.0, "tilt": 50.0, "kopf_on": True, "kopf_return": True, "kopf_return_s": 20, "kopf_home_point": "", "kopf_park": False, "kopf_parked": False,
                       "patrol": False, "armed": True, "track_person": True, "sim_on": False, "manual_hold": 5.0}, **cfg))
        S["tracking"] = False; M["until"] = 0.0
        K.update(back=None, alarm=None, turn_req=None, home=None, home_pos=None, round_on=False, track_was=False, tamper=False, glance="", armed_was=True)
        wege.clear(); stoer.clear(); lauf(60)

    print("Kopf kommt nach Hause (%s)" % os.path.basename(datei))
    neu(); ok(K["home"] == (20.0, 50.0), "Heimat = wo der Kopf still steht %s" % (K["home"],))
    folge(38.3, 12); lauf(40); ok(C["pan"] == 38.3, "langes Folgen: der Kopf wartet zuerst (%.1f)" % C["pan"])
    lauf(80); ok(C["pan"] == 20.0 and K["home"] == (20.0, 50.0), "langes Folgen (3 s): danach wieder auf 20 (%.1f, Heimat %s)" % (C["pan"], K["home"]))
    neu(); folge(38.3); lauf(40); vor = C["pan"]; lauf(200)
    ok(vor == 38.3 and C["pan"] == 20.0 and K["home"] == (20.0, 50.0), "ganz kurzes Folgen (zwischen zwei Blicken): danach wieder auf 20 (%.1f, Heimat %s)" % (C["pan"], K["home"]))
    neu(); folge(38.3, 12); stoer.append(lambda: folge(31.0)); lauf(100); mitte = C["pan"]; lauf(200)
    ok(len(wege) == 2 and mitte in (31.0, 20.0) and C["pan"] == 20.0 and K["home"] == (20.0, 50.0), "kurzes Folgen während der Heimfahrt: zweite Heimfahrt, wieder auf 20 (%.1f, Heimat %s, Fahrten %d)" % (C["pan"], K["home"], len(wege)))
    neu()
    for p in (30.0, 44.0, 52.0):
        folge(p); lauf(20)
    lauf(200); ok(C["pan"] == 20.0 and K["home"] == (20.0, 50.0) and len(wege) == 1, "dreimal kurz nacheinander: eine Heimfahrt auf 20 (%.1f, Heimat %s, Fahrten %d)" % (C["pan"], K["home"], len(wege)))
    neu(); C["pan"] = 70.0; M["until"] = U.t + 5; lauf(200)
    ok(C["pan"] == 70.0 and K["home"] == (70.0, 50.0) and not wege, "von Hand auf 70: das ist die neue Heimat")
    neu(); folge(38.3); M["until"] = U.t + 5; C["pan"] = 65.0; lauf(200)
    ok(C["pan"] == 65.0 and K["home"] == (65.0, 50.0) and not wege, "kurzes Folgen, dann von Hand auf 65: die Hand bestimmt (%.1f)" % C["pan"])
    neu(kopf_return=False); folge(38.3); lauf(200); ok(C["pan"] == 38.3 and not wege, "«zurück nach Hause» aus: der Kopf bleibt (%.1f)" % C["pan"])
    neu(track_person=False, track_motion=False); C["kopf_alarm"] = True; K["turn_req"] = (60.0, 50.0, "siren"); lauf(3); weg = C["pan"]; lauf(200)
    ok(weg == 60.0 and C["pan"] == 20.0 and K["home"] == (20.0, 50.0), "ohne Folgen, der Alarm dreht den Kopf auf %.0f: danach wieder auf 20 (%.1f, Heimat %s)" % (weg, C["pan"], K["home"]))
    q = open(datei, encoding="utf-8").read()
    alle = re.findall(r'STATE\["tracking"\] *= *(KOPF\["track_seen"\] *= *)?True', q)       # the built file has no spaces round «=»
    ok(len(alle) >= 2 and sum(bool(x) for x in alle) == 2 and len(alle) <= 3, "410 vermerkt jedes Folgen, Person und Bewegung (%d von %d Stellen, eine weitere nur im Selbsttest von 396)" % (sum(bool(x) for x in alle), len(alle)))
    print("ROT: %d Fehler" % len(FEHLER) if FEHLER else "GRÜN")
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
