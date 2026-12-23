#!/usr/bin/env python3
"""/api/state darf nie hängen (5.23.0, Teile 550 / 020): Funktionen, die /api/state ruft, schreiben ins Protokoll, und
log_event braucht LOCK. Bis 5.22.1 hielt /api/state LOCK dabei selbst: die Seite blieb stehen und danach jedes log_event.

Geprüft über die echte Webabfrage (Flask-Test-Client, ohne Browser), jeder Fall mit Zeitlimit und eigenem Prozess:
  morse   die Zeit des Morse-Modus läuft gerade ab
  spiel   eine Runde «Team gegen MoveEye» beginnt, während der Kopf jemandem folgt
  check   der Selbst-Check wirft einen Fehler
Danach muss LOCK frei sein und die Protokollzeile da stehen; dazu gleiche Schlüssel der Antwort wie ohne Fall.

  python3 werkzeuge/state_haenger_test.py [--datei X.py] [--limit 30]
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAELLE = ("morse", "spiel", "check")


def neueste():
    key = lambda p: tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    return max((p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("_3_0_2.py")), key=key)


def fall(datei, name, limit):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_state_")
    ns = {"__name__": "mw_state_test", "__file__": datei}
    with open(datei, encoding="utf-8") as f:
        exec(compile(f.read(), datei, "exec"), ns)
    ns["CFG"].update(lang="de", notify_remote=False, https_extra=False, login_https_only=False)
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    cl = ws.app.test_client()

    def holen():
        aus = {}

        def lauf():
            r = cl.get("/api/state")
            aus.update(code=r.status_code, j=r.get_json())
        t = threading.Thread(target=lauf, daemon=True); t0 = time.monotonic(); t.start(); t.join(limit)
        return (None if t.is_alive() else aus), time.monotonic() - t0
    vor, s0 = holen()
    if not vor or vor.get("code") != 200:
        print(f"  FEHLER {name}: /api/state antwortet schon vorher nicht ({vor and vor.get('code')})"); return 1
    ns["_PROT_CACHE"]["v"] = None
    if name == "morse":
        ns["MORSE"]["until"] = time.time() - 1; zeile = "Morse mode"
    elif name == "spiel":
        ns["STATE"]["tracking"] = True; ns["CFG"]["sim_on"] = True; ns["sim_game"] = lambda: {"mode": "mwhand", "round": "play"}; zeile = "Team gegen MoveEye"
    else:
        def kaputt(*a, **k):
            raise RuntimeError("test")
        ns["health_check"] = kaputt; zeile = "Quiet error (protect.health)"
    nach, s1 = holen()
    frei = ns["LOCK"].acquire(timeout=3)
    if frei:
        ns["LOCK"].release()
    da = frei and any(zeile in str(e["text"]) for e in ns["STATE"]["events"])
    fehlt = sorted(set(vor["j"]["state"]) - set(nach["j"]["state"])) if nach and nach.get("j") else ["?"]
    gut = bool(nach) and nach.get("code") == 200 and frei and da and not fehlt
    print(f"  {'ok    ' if gut else 'FEHLER'} {name}: " + (f"Antwort {nach.get('code')} in {s1:.1f} s (vorher {s0:.1f} s)" if nach else f"HÄNGT (> {limit} s)")
          + f", LOCK {'frei' if frei else 'BLEIBT BELEGT'}, Protokollzeile {'da' if da else 'fehlt'}"
          + (f", fehlende Schlüssel {fehlt[:5]}" if nach and fehlt else ""), flush=True)
    return 0 if gut else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--limit", type=float, default=30); ap.add_argument("--fall", default="")
    a = ap.parse_args(); datei = os.path.abspath(a.datei or neueste())
    if a.fall:
        r = fall(datei, a.fall, a.limit); sys.stdout.flush()
        os._exit(r)                                       # hängende Fäden nicht abwarten
    print("Datei:", os.path.basename(datei), flush=True)
    rot = 0
    for n in FAELLE:
        try:
            rot += subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), "--datei", datei, "--limit", str(a.limit), "--fall", n],
                                  timeout=300).returncode != 0
        except subprocess.TimeoutExpired:
            rot += 1; print(f"  FEHLER {n}: Prozess nach 300 s nicht fertig")
    print("OK  /api/state hängt nicht" if not rot else f"FEHLER: {rot}")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
