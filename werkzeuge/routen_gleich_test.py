#!/usr/bin/env python3
"""Test «Routen über eine Liste statt Hüllen» (4.72.0, Phase 2 P8a, Teile 550 / 552 / spätere): die Flask-Tabelle (url_map)
der gebauten Datei – jede Regel mit Methoden, Endpunkt und Name der Funktion, in der Reihenfolge der Registrierung –
verglichen mit dem festgehaltenen Stand `werkzeuge/routen_stand.json`.

Vorher hängte sich jeder spätere Teil mit einer Hülle um `smalltv_routes` ein (`_alt = smalltv_routes; def smalltv_routes(…):
_alt(…); …`), jetzt trägt er eine eigene Funktion in die Liste `ROUTE_HOOKS` ein (550 ruft sie an derselben Stelle in
Teil-Reihenfolge auf). Der Stand wurde aus 4.70.1 (origin/main, noch mit Hüllen) erzeugt.

  - genau gleich (Regeln, Methoden, Endpunkte, Funktionen, Reihenfolge) -> «N Routen gleich»
  - neue Routen späterer Versionen sind erlaubt (gemeldet), aber keine des Stands darf fehlen, sich ändern oder die
    Reihenfolge der alten untereinander wechseln (nichts entfernen ohne Nachfrage); mit --genau ist auch Neues rot

  python3 werkzeuge/routen_gleich_test.py [--datei X.py] [--genau]
  python3 werkzeuge/routen_gleich_test.py --datei ALT.py --schreiben      # Stand neu festhalten (bewusst!)
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
STAND = os.path.join(HIER, "routen_stand.json")

CODE = r'''
import json, os, sys
ns = {"__name__": "mw_routen", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
ns["GAMESRV"]["port"] = 1                                  # no game server
ns["CFG"]["https_extra"] = False
ws = ns["WebStream"](None)
ws._serve = lambda app, ctx: None                          # build the page, do not serve it
ws.start()
app = ws.app
out = []
for r in app.url_map.iter_rules():                         # the order of registration
    f = app.view_functions.get(r.endpoint)
    out.append({"rule": r.rule, "methods": sorted(m for m in r.methods if m not in ("HEAD", "OPTIONS")), "endpoint": r.endpoint,
                "fn": getattr(f, "__name__", "")})          # not __qualname__: that names the hook (smalltv_routes.<locals>...)
hooks = [getattr(f, "__name__", "?") for f in ns.get("ROUTE_HOOKS", [])]
nm = lambda fs: [getattr(f, "__name__", "?") for f in fs]
extra = {"before_request": {str(k): nm(v) for k, v in app.before_request_funcs.items()},
         "after_request": {str(k): nm(v) for k, v in app.after_request_funcs.items()},
         "teardown_request": {str(k): nm(v) for k, v in app.teardown_request_funcs.items()},
         "context_processor": {str(k): nm(v) for k, v in app.template_context_processors.items()},
         "errorhandler": {str(k): {str(c): {getattr(e, "__name__", str(e)): getattr(h, "__name__", "?") for e, h in m.items()}
                                   for c, m in v.items()} for k, v in app.error_handler_spec.items()}}
print("ROUTEN " + json.dumps({"version": ns.get("APP_VERSION"), "routen": out, "hooks": hooks, "extra": extra}))
'''


def neueste():
    def key(p):
        return tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0])
    fs = [p for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")) if not p.endswith("_3_0_2.py")]
    return max(fs, key=key)


def tabelle(datei):
    home = tempfile.mkdtemp(prefix="mw_routen_gleich_")
    try:
        env = {k: v for k, v in os.environ.items() if k not in ("XDG_CONFIG_HOME",)}
        env.update(MOTIONWATCH_HOME=home, HOME=home)
        r = subprocess.run([sys.executable, "-c", CODE, datei], capture_output=True, text=True, env=env, timeout=300, cwd=home)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    for line in r.stdout.splitlines():
        if line.startswith("ROUTEN "):
            return json.loads(line[7:])
    sys.exit("Flask-Tabelle nicht gefunden:\n" + (r.stdout + r.stderr)[-3000:])


def _enthalten(alt, neu):
    """the old list is an ordered part of the new one (later versions may add their own)"""
    if isinstance(alt, dict):
        return isinstance(neu, dict) and all(k in neu and _enthalten(v, neu[k]) for k, v in alt.items())
    if isinstance(alt, list):
        it = iter(neu or [])
        return all(any(x == y for y in it) for x in alt)
    return alt == neu


def schluessel(e):
    return (e["rule"], tuple(e["methods"]), e["endpoint"], e["fn"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--schreiben", action="store_true", help="den Stand aus --datei festhalten")
    ap.add_argument("--genau", action="store_true", help="auch neue Routen sind rot")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    jetzt = tabelle(datei)
    print("Datei: %s · %d Routen · %d Einträge in ROUTE_HOOKS" % (os.path.basename(datei), len(jetzt["routen"]), len(jetzt["hooks"])), flush=True)
    if a.schreiben:
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump({"version": jetzt["version"], "routen": jetzt["routen"], "extra": jetzt["extra"]}, f, ensure_ascii=False, indent=0)
            f.write("\n")
        print("festgehalten: %s (%d Routen aus %s)" % (os.path.relpath(STAND, REPO), len(jetzt["routen"]), jetzt["version"]))
        return 0
    with open(STAND, encoding="utf-8") as f:
        stand = json.load(f)
    alt = [schluessel(e) for e in stand["routen"]]
    neu = [schluessel(e) for e in jetzt["routen"]]
    fehler = []
    if len(set(neu)) != len(neu):
        fehler.append("doppelte Regeln in der Tabelle")
    neu_set, alt_set = set(neu), set(alt)
    weg = [k for k in alt if k not in neu_set]
    for k in weg:
        fehler.append("fehlt / geändert: %s %s -> %s (%s)" % (k[0], ",".join(k[1]), k[2], k[3]))
    dazu = [k for k in neu if k not in alt_set]
    gemeinsam = [k for k in neu if k in alt_set]
    alt_gemeinsam = [k for k in alt if k in neu_set]
    if gemeinsam != alt_gemeinsam:
        i = next(i for i, (x, y) in enumerate(zip(gemeinsam, alt_gemeinsam)) if x != y)
        fehler.append("andere Reihenfolge ab Nr. %d: %s statt %s" % (i + 1, gemeinsam[i][0], alt_gemeinsam[i][0]))
    if "extra" in stand:                                   # before / after_request, error pages ...: the same functions, same order
        for k, v in stand["extra"].items():
            w = jetzt["extra"].get(k)
            if w != v and not (dazu and not a.genau and _enthalten(v, w)):
                fehler.append("%s anders: %s statt %s" % (k, json.dumps(w)[:300], json.dumps(v)[:300]))
    if dazu:
        print("neu gegenüber dem Stand %s: %d – %s" % (stand["version"], len(dazu), ", ".join(k[0] for k in dazu[:12])))
        if a.genau:
            fehler.append("--genau: %d neue Routen" % len(dazu))
    if fehler:
        for t in fehler[:40]:
            print("  FEHLER  " + t)
        print("\nRouten NICHT gleich (%d Fehler)" % len(fehler))
        return 1
    if not dazu:
        print("ok: %d Routen gleich (Regel, Methoden, Endpunkt, Funktion, Reihenfolge) wie %s" % (len(neu), stand["version"]))
    else:
        print("ok: alle %d Routen des Stands %s gleich und in derselben Reihenfolge, dazu %d neue" % (len(alt), stand["version"], len(dazu)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
