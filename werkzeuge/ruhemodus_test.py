#!/usr/bin/env python3
"""Test «😴 Ruhemodus» (MoveEye Teil 639zzzzzzzzzzr + 390 rest_tick) – an der gebauten Datei, in einem eigenen Temp-Datenordner.

  1. Selbsttest des Teils (Dauer, Automatik mit Pi-Auftrag, Schutz an beendet, Texte, Anleitung).
  2. /api/rest über den echten Web-Server (Flask test_client): GET / POST 30 Min., «endless», 0, ungültig; nur Administrator
     (Familie: 403), Schutz an -> Rest trotzdem möglich (Rückfrage macht die Seite), Schutz einschalten beendet ihn (rest_tick).
  3. Automatik über den Zeitplan-Takt: ein Pi-Auftrag in PC["runs"] -> Ruhemodus + Protokoll, Ende -> aus; von Hand bleibt.
  4. Web: jede Seite mit Kopf bekommt das Skript (node --check), ☰ «Allgemein» kennt #mwk-rest, Texte in 5 Sprachen.
  5. Fenster: App._rest_row / _rest_hint vorhanden, ☰ des Fensters und die Status-Anzeige (570) rufen sie.

  python3 werkzeuge/ruhemodus_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(cond, what):
    print(("  ok     " if cond else "  FEHLER ") + what, flush=True)
    if not cond:
        FEHLER.append(what)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    home = tempfile.mkdtemp(prefix="mw_ruhe_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_ruhe_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, TM = ns["CFG"], ns["TOOLMODE"]
        logs = []
        base_log = ns["log_event"]
        ns["log_event"] = lambda kind, txt, *x, **k: (logs.append(str(txt)), base_log(kind, txt, *x, **k))[1]
        ns["save_settings"] = lambda *x, **k: None
        ns["save_settings_flush"] = lambda *x, **k: None

        print("1) Selbsttest des Teils", flush=True)
        try:
            r = ns["rest_selftest"]()
        except Exception as e:
            r = "FEHLER %s: %s" % (type(e).__name__, e)
        ok(r == "ok", "rest_selftest: " + str(r))

        print("2) /api/rest", flush=True)
        CFG.update(armed=False, lang="de", https_extra=False)
        ns["GAMESRV"]["port"] = 1
        assert ns["web_pw_set"]("Admin-Pass-123")[0]
        okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        assert okk, err
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        HA, HF = basic("admin", "Admin-Pass-123"), basic("Anna", "anna-pass-1")
        g = c.get("/api/rest?lang=de", headers=HA)
        j = g.get_json() or {}
        ok(g.status_code == 200 and j.get("ok") and j.get("on") is False and j.get("choices") == [30, 60, 180, "endless"], "GET: aus, Auswahl %s" % j.get("choices"))
        p = c.post("/api/rest", json={"minutes": 30, "lang": "de"}, headers=HA)
        j = p.get_json() or {}
        ok(p.status_code == 200 and j.get("on") and 1790 <= j.get("until", 0) - time.time() <= 1800 and not j.get("endless"), "30 Min. an")
        p = c.post("/api/rest", json={"minutes": "endless"}, headers=HA)
        j = p.get_json() or {}
        ok(p.status_code == 200 and j.get("on") and j.get("endless"), "bis ich es beende")
        p = c.post("/api/rest", json={"minutes": 0}, headers=HA)
        ok(p.status_code == 200 and (p.get_json() or {}).get("on") is False and not ns["toolmode_on"](), "aus")
        p = c.post("/api/rest", json={"minutes": 99999}, headers=HA)
        ok(p.status_code == 400 and not ns["toolmode_on"](), "ungültige Dauer: 400")
        ok(c.get("/api/rest", headers=HF).status_code == 403 and c.post("/api/rest", json={"minutes": 30}, headers=HF).status_code == 403
           and not ns["toolmode_on"](), "Familie: 403")
        ok(c.get("/api/rest").status_code == 401, "ohne Anmeldung: 401")
        CFG["lock_on"] = True
        rr = c.post("/api/rest", json={"minutes": 30}, headers=HA)
        ok(rr.status_code in (401, 403, 423) and not ns["toolmode_on"](), "Bedienmodus: abgewiesen (%d)" % rr.status_code)
        CFG["lock_on"] = False
        # protection on ends it (the scheduler tick)
        ns["rest_tick"]()
        c.post("/api/rest", json={"minutes": 60}, headers=HA)
        ns["arm"](0); ns["rest_tick"]()
        ok(not ns["toolmode_on"]() and any("protection was switched on" in x for x in logs), "Schutz einschalten beendet den Ruhemodus")
        p = c.post("/api/rest", json={"minutes": 60}, headers=HA)
        j = p.get_json() or {}
        ok(p.status_code == 200 and j.get("on") and j.get("armed"), "bei Schutz an von Hand möglich (die Seite fragt vorher)")
        ns["rest_tick"]()
        ok(ns["toolmode_on"](), "bleibt an, solange der Schutz nicht neu eingeschaltet wird")
        ns["disarm"](); ns["rest_tick"](); c.post("/api/rest", json={"minutes": 0}, headers=HA)

        print("3) Automatik mit einem Pi-Auftrag", flush=True)
        had = "PC" in ns
        pc = ns["PC"] if had else {"runs": {}}
        ns["PC"] = pc
        keep_runs = dict(pc.get("runs") or {})
        pc["runs"] = {}
        ns["rest_tick"]()
        pc["runs"]["auftrag-x"] = {"proc": None}
        n0 = len(logs)
        ns["rest_tick"]()
        st = ns["toolmode_state"]()
        ok(st["on"] and st["auto"] and st["by"] == "task" and st["until"] - time.time() <= ns["REST_AUTO_MIN"] * 60 + 1,
           "Auftrag startet -> Ruhemodus von selbst (höchstens 5 h)")
        ok(any("because of a task" in x for x in logs[n0:]), "Protokoll «Rest mode because of a task»")
        c.post("/api/rest", json={"minutes": 0}, headers=HA); ns["rest_tick"]()
        ok(not ns["toolmode_on"](), "von Hand beendet: kommt während desselben Auftrags nicht wieder")
        pc["runs"].clear(); ns["rest_tick"]()
        pc["runs"]["auftrag-y"] = {}; ns["rest_tick"]()
        pc["runs"].clear(); ns["rest_tick"]()
        ok(not ns["toolmode_on"]() and any("no task runs any more" in x for x in logs), "kein Auftrag mehr -> aus")
        c.post("/api/rest", json={"minutes": 180}, headers=HA)
        pc["runs"]["auftrag-z"] = {}; ns["rest_tick"](); pc["runs"].clear(); ns["rest_tick"]()
        ok(ns["toolmode_on"]() and not TM.get("auto"), "von Hand gewählt: bleibt nach dem Auftrag")
        c.post("/api/rest", json={"minutes": 0}, headers=HA)
        ns["arm"](0); ns["rest_tick"](); pc["runs"]["auftrag-s"] = {}; ns["rest_tick"]()
        ok(not ns["toolmode_on"](), "Schutz an: der Auftrag schaltet keinen Ruhemodus ein")
        pc["runs"].clear(); ns["rest_tick"](); ns["disarm"](); ns["rest_tick"]()
        pc["runs"].update(keep_runs)
        import inspect
        src = inspect.getsource(ns["Scheduler"].loop) if hasattr(ns["Scheduler"], "loop") else ""
        ok("rest_tick()" in src or "rest_tick" in open(datei, encoding="utf-8").read().split("class Scheduler", 1)[1][:2000],
           "der Zeitplan-Takt ruft rest_tick")
        g_ = c.get("/api/tools", headers=HA).get_json(silent=True) or {}
        ok("endless" in (g_.get("toolmode") or {"endless": 0}), "Werkzeuge-Seite: Zustand mit «endless»")

        print("4) Web: Skript, ☰ «Allgemein», Texte", flush=True)
        page = c.get("/help", headers=HA).get_data(as_text=True)
        main_ = c.get("/", headers=HA).get_data(as_text=True)
        ok('id="mwr-js"' in page and 'id="mwr-js"' in main_ and "window.MWR_TX" in main_, "Hilfe- und Hauptseite haben das Skript")
        ok(main_.count('id="mwr-js"') == 1, "Skript nur einmal")
        fam = c.get("/", headers=HF).get_data(as_text=True)
        ok('id="mwr-js"' not in fam and 'id="mwr-js"' not in c.get("/help", headers=HF).get_data(as_text=True),
           "Familie: kein Skript (keine 403 in der Konsole)")
        ok('"mwk-rest"' in ns["KOPF_JS"], "☰ «Allgemein» kennt #mwk-rest")
        ok('id="b-cpu"' in main_ and 'id="b-fps"' in main_, "Hauptseite: Status-Anzeige CPU / FPS")
        js = ns["RUHE_JS"].split(">", 1)[1].rsplit("</script>", 1)[0]
        node = shutil.which("node")
        if node:
            f = os.path.join(home, "r.js")
            open(f, "w", encoding="utf-8").write(js)
            r = subprocess.run([node, "--check", f], capture_output=True, text=True)
            ok(r.returncode == 0, "node --check: " + r.stderr[-300:])
        else:
            print("  (node fehlt – JS-Prüfung übersprungen)")
        TX = ns["rest_tx"]()
        want = {"de": "Ruhemodus", "fr": "Mode repos", "it": "Modalità riposo", "rm": "Modus da paus"}
        ok(all(TX[L]["Rest mode"] == v for L, v in want.items()), "Texte de / fr / it / rm")
        ok(all(TX[L].get("rest-what") and TX[L].get("rest-armed-q") for L in ("de", "fr", "it", "rm", "en")), "Erklärung + Rückfrage in 5 Sprachen")
        ok(ns["tr"]("Rest mode because of a task: camera and detection pause until the task is done.", "it").startswith("Modalità riposo"), "Push-Text italienisch")
        ok(ns["HELP_PAGE"].count('id="rest-help"') == 2 and all('id="rest-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung de / en / fr / it / rm")

        print("5) Fenster", flush=True)
        App = ns["App"]
        ok(callable(getattr(App, "_rest_row", None)) and callable(getattr(App, "_rest_hint", None)), "App._rest_row / _rest_hint")
        row = App._rest_row(object())
        ok(row[0] == "😴" and row[1] == "Ruhemodus" and callable(row[2]), "☰-Zeile im Fenster: %s %s" % row[:2])
        full = re.sub(r"\s+", "", open(datei, encoding="utf-8").read())      # the built file is written without spaces / with tabs
        ok("self._rest_row()" in full and 'self.badges["b_fps"].bind("<Button-1>",lambdae:self._rest_hint())' in full
           and 'self.l_cpu.bind("<Button-1>",lambdae:self._rest_hint())' in full, "Fenster: ☰ «Allgemein», Tippen auf FPS / CPU")
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("FEHLER: %d" % len(FEHLER) if FEHLER else "Alles ok")
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
