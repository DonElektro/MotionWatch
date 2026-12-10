#!/usr/bin/env python3
"""Test ntfy-Themen (MoveEye Teil 635d, 060, 571a, 531a): Pushes nach Themen Alarm / Info / Gerät / Claude.

  Ein erfundener ntfy-Server auf 127.0.0.1 nimmt alle Nachrichten an (nie das echte Internet, nur das Fantasie-Thema
  «test-abc-nt7»). Geprüft wird:
    1. Zuordnung jeder Push-Art über die echten Wege (Notifier._dispatch, Notifier.info / alert, dk_push, pa_push, ck_push,
       vh_push, ccs_push, Test-Version): Alarm -> Thema, Info -> Thema-info, Gerät -> Thema-geraet, Claude -> Thema-claude.
    2. Eigene Namen je Thema; ungültige Namen abgelehnt.
    3. Schalter «Pushes nach Themen sortieren» aus -> alles an das eine Thema wie bisher.
    4. Karte «Themen abonnieren»: /api/ntfythemen nur für den Administrator (Familie / eigene Rechte / ohne Anmeldung: nein),
       4 Themen mit ntfy://…?display=… und https-Link, «Test an alle 4 senden» kommt bei 4 Themen an; Feedback-Thema nur mit
       Entwickler-Bereich; Seite enthält die Karte, Fenster hat den Schalter (Schema).
    5. Nie ein Thema im Protokoll, in der Statuszeile oder in den Nachrichten von MoveEye; Texte in 5 Sprachen.

  python3 werkzeuge/ntfy_themen_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import types

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
N = {"ok": 0}
TOPIC = "test-abc-nt7"                                       # a made-up topic, never a real one
ADMIN_PW = "Admin-" + base64.b16encode(os.urandom(6)).decode().lower()


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


GOT = []


class Ntfy(http.server.BaseHTTPRequestHandler):
    def _take(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        GOT.append({"path": self.path, "method": self.command, "title": self.headers.get("Title") or "", "body": body[:200]})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"id":"x"}')

    do_POST = do_PUT = _take

    def log_message(self, *a):
        pass


def warte(n, s=10.0):
    t0 = time.time()
    while len(GOT) < n and time.time() - t0 < s:
        time.sleep(0.02)
    return len(GOT) >= n


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = a.datei or neueste()
    home = tempfile.mkdtemp(prefix="mw_nt_home_")
    os.environ["MOTIONWATCH_HOME"] = home
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ntfy)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        ns = {"__name__": "mw_nt_test", "__file__": os.path.abspath(datei)}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        CFG, STATE, tr = ns["CFG"], ns["STATE"], ns["tr"]
        LOG = []
        _log0 = ns["log_event"]

        def _log(kind, text, *x, **k):
            LOG.append(str(text))
            return _log0(kind, text, *x, **k)
        ns["log_event"] = _log
        MSG = []
        _ml0 = ns["msglog_add"]

        def _ml(title, text, *x, **k):
            MSG.append(f"{title} {text} {x} {k}")
            return _ml0(title, text, *x, **k)
        ns["msglog_add"] = _ml
        CFG.update(lang="de", setup_done=True, notify_type="ntfy", notify_url=base + "/" + TOPIC, notify_on=True, main_push_on=True,
                   ntfy_topics_on=True, sim_on=False, webpush_on=False, sms_on=False, pushover_on=False, email_on=False,
                   device_name="MoveEye", quiet_on=False, https_extra=False, users=[])
        n_ = ns["Notifier"]()
        ns["WATCH_REF"]["w"] = types.SimpleNamespace(notifier=n_, netmon=types.SimpleNamespace(recheck=False), frame_out=None)
        P = lambda **kw: dict({"event": "info", "persons": 0, "time": "2026-12-08T22:00:00", "snapshot": None, "rain": False,
                               "wind": "", "source": "cam", "link": ""}, **kw)
        Nm = "{name}: "
        want = {"alarm": "/" + TOPIC, "info": "/" + TOPIC + "-info", "geraet": "/" + TOPIC + "-geraet", "claude": "/" + TOPIC + "-claude"}

        # ---- 1. the kinds over the real ways -------------------------------------------------------------------------------
        cases = [
            ("Person", lambda: n_._dispatch(P(event="person", persons=1), None, ""), "alarm"),
            ("Vor-Alarm", lambda: n_._dispatch(P(event="prealarm"), None, ""), "alarm"),
            ("Wärme", lambda: n_._dispatch(P(event="warm"), None, ""), "alarm"),
            ("Lärm", lambda: n_._dispatch(P(event="noise", db=70), None, ""), "alarm"),
            ("Testalarm", lambda: n_._dispatch(P(event="test"), None, ""), "alarm"),
            ("Sabotage", lambda: n_.tamper("Kamera verdeckt"), "alarm"),
            ("Diebstahl", lambda: n_.alert(Nm + tr("THEFT ALARM"), "weg"), "alarm"),
            ("Zone", lambda: n_.info("Linie", title=Nm + tr("line")), "alarm"),
            ("Akku", lambda: n_.info(ns["trf"]("Battery almost empty: about {pct} % ({hours:.1f} h) left – please charge or swap", pct=9, hours=0.5),
                                     title=Nm + tr("battery")), "geraet"),
            ("Strom", lambda: n_.info(ns["trf"]("Power back – battery {pct} %", pct=80), title=Nm + tr("power")), "geraet"),
            ("Update", lambda: n_.info(ns["trf"]("New version {v} available - tap «Update now» on the page", v="9.9.9"), title=Nm + "Update"), "geraet"),
            ("Speicher", lambda: n_.info(ns["trf"]("Memory card almost full: {free} MB free - the oldest recordings are deleted", free=9),
                                         title=Nm + tr("memory")), "geraet"),
            ("Neustart", lambda: n_.info("ok", title=Nm + tr("Back on")), "geraet"),
            ("Fehler", lambda: n_.alert(Nm + tr("Problem") + " – Kamera", "kaputt"), "geraet"),
            ("Online", lambda: n_.info(ns["trf"]("MoveEye is online ({net}): {addr}", net="WLAN", addr="http://192.0.2.1:5000/")), "geraet"),
            ("Test-Version", lambda: ns["dk_push"]("MoveEye: Testversion", topic="geraet"), "geraet"),
            ("Tagesbericht", lambda: n_.info("2 Tiere", title=Nm + tr("night report")), "info"),
            ("Wetter", lambda: n_.info("Sturm", title=Nm + tr("STORM WARNING")), "info"),
            ("Hinweis", lambda: n_.info("Etwas ganz anderes"), "info"),
            ("Spiele", lambda: n_.info("x", title=Nm + tr("Online game public")), "info"),
            ("Blinki", lambda: n_.info("Hallo", title=Nm + "🗣 Blinki"), "info"),
            ("Pi-Auftrag", lambda: ns["pa_push"]("✓ Auftrag fertig"), "claude"),
            ("Entwickler-Kopie", lambda: ns["dk_push"]("Neue Einsendung"), "claude"),
            ("Guthaben", lambda: ns["ck_push"]("Monatsbudget 80 %"), "claude"),
            ("Videos", lambda: ns["vh_push"]("🎬 Video fertig"), "claude"),
            ("Claude-Erinnerung", lambda: ns["ccs_push"]("⏰ Tee", "{name}: ⏰ Claude"), "claude"),
        ]
        ZUORDNUNG = []
        for name, fn, cat in cases:
            GOT.clear()
            fn()
            ok(warte(1), f"{name}: kam beim ntfy-Server an")
            path = GOT[0]["path"] if GOT else "-"
            ok(path == want[cat], f"{name}: Thema {path} statt {want[cat]}")
            ZUORDNUNG.append((name, cat))
        # ---- 2. own names --------------------------------------------------------------------------------------------------
        ok(ns["set_text"]("ntfy_topic_info", "fantasie-info-x1")[0], "eigener Name gespeichert")
        ok(not ns["set_text"]("ntfy_topic_info", "mit leerzeichen")[0], "ungültiger Name abgelehnt")
        GOT.clear(); n_.info("x", title=Nm + tr("night report")); warte(1)
        ok(GOT and GOT[0]["path"] == "/fantasie-info-x1", "Info an das eigene Thema")
        ns["set_text"]("ntfy_topic_info", ""); CFG["ntfy_topic_info"] = ""
        # ---- 3. switch off -------------------------------------------------------------------------------------------------
        CFG["ntfy_topics_on"] = False
        for name, fn, cat in cases:
            GOT.clear(); fn(); warte(1)
            ok(GOT and GOT[0]["path"] == "/" + TOPIC, f"Schalter aus: {name} an das eine Thema")
        CFG["ntfy_topics_on"] = True
        # ---- 4. card, rights -----------------------------------------------------------------------------------------------
        assert ns["web_pw_set"](ADMIN_PW)[0]
        for u, r in (("Anna", "family"), ("Cus", "custom")):
            okk, err = ns["users_action"]({"action": "add", "name": u, "password": u.lower() + "-pass-1", "role": r})
            assert okk, err
        ns["users_action"]({"action": "update", "name": "Cus", "perms": ["live", "settings"]})
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        H = {"admin": basic("admin", ADMIN_PW), "Anna": basic("Anna", "anna-pass-1"), "Cus": basic("Cus", "cus-pass-1")}
        r = c.get("/api/ntfythemen?lang=de", headers=H["admin"])
        d = r.get_json() or {}
        ok(r.status_code == 200 and [x["id"] for x in d.get("topics", [])] == ["alarm", "info", "geraet", "claude"], f"Admin: 4 Themen ({r.status_code})")
        ok("no-store" in (r.headers.get("Cache-Control") or ""), "Karte: nicht im Browser-Speicher")
        g = next((x for x in d.get("topics", []) if x["id"] == "geraet"), {})
        ok(g.get("app", "").startswith("ntfy://127.0.0.1:") and "/" + TOPIC + "-geraet?display=MoveEye%20" in g.get("app", "")
           and "secure=false" in g.get("app", ""), f"ntfy-Link mit display: {g.get('app', '')[:30]}…")
        ok(g.get("https") == base + "/" + TOPIC + "-geraet", "https-Link")
        for who in ("Anna", "Cus"):
            r = c.get("/api/ntfythemen?lang=de", headers=H[who])
            ok(r.status_code == 403 and TOPIC not in r.get_data(as_text=True), f"{who}: keine Themen ({r.status_code})")
            r = c.post("/api/ntfythemen", json={"action": "test"}, headers=H[who])
            ok(r.status_code == 403, f"{who}: kein Test ({r.status_code})")
        r = c.get("/api/ntfythemen?lang=de")
        ok(r.status_code in (401, 403) and TOPIC not in r.get_data(as_text=True), f"ohne Anmeldung: nichts ({r.status_code})")
        for k in ("ntfy_topic_info", "ntfy_topics_on"):
            r = c.post("/api/text", json={"key": k, "value": "x-y"}, headers=H["Cus"])
            r2 = c.post("/api/toggle", json={"key": k, "value": False}, headers=H["Cus"])
            ok(r.status_code == 403 or r2.status_code == 403, f"eigene Rechte: {k} nicht änderbar")
        GOT.clear()
        r = c.post("/api/ntfythemen", json={"action": "test", "lang": "de"}, headers=H["admin"])
        d = r.get_json() or {}
        ok(r.status_code == 200 and len(d.get("results", [])) == 4 and all(x["ok"] for x in d["results"]), f"Test an alle 4: {d.get('results')}")
        ok(sorted(x["path"] for x in GOT) == sorted(want.values()), f"Test kam bei allen 4 Themen an: {[x['path'] for x in GOT]}")
        CFG["dev_area"] = False
        ok("feedback" not in [x["id"] for x in ns["ntfy_topics_info"]("de")["topics"]], "Feedback-Thema nur mit Entwickler-Bereich")
        CFG["dev_area"] = True
        fb = [x for x in ns["ntfy_topics_info"]("de")["topics"] if x["id"] == "feedback"]
        ok(fb and "display=MoveEye%20%F0%9F%92%A1%20Feedback" in fb[0]["app"], "Feedback als 5. Eintrag mit display")
        CFG["dev_area"] = False
        page = ns["WEB_PAGE"]
        ok("/api/ntfythemen" in page and "Subscribe topics" in page and "ntfy_topic_geraet" in page, "Seite: Karte «Themen abonnieren»")
        ok("function ntSig" in page and "c.dataset.sig = ntSig(tgt)" in page and 'addEventListener("change"' in page,
           "4.70.0: Karte frischt sich auf, wenn Adresse / Themen geändert sind")
        ok("function ntUrlWarn" in page and "The topic is missing" in page, "4.70.0: Warnung, wenn in der Adresse das Thema fehlt")
        ok(any(t[1] == "ntfy_topics_on" for t in ns["TOGGLES"]) and "ntfy_topics_on" in ns["_PX_TK_CH"]["ntfy"][2], "Fenster: Schalter in der Karte ntfy")
        ok(set(ns["_PX_TK_ORDER"]) <= set(ns["_PX_TK_CH"]), "Fenster: alle Karten der Kanäle noch da")
        ok(CFG.get("ntfy_topics_on") is True and ns["DEFAULTS"].get("ntfy_topics_on") is True, "ab Werk an")
        # ---- 5. never a topic in the log -----------------------------------------------------------------------------------
        CFG["notify_url"] = "http://127.0.0.1:1/" + TOPIC                     # nobody listens: the error path
        n_._dispatch(P(event="info", text="x", info_title=Nm + tr("night report")), None, "")
        alles = "\n".join(LOG) + "\n" + str(STATE.get("notify_status")) + "\n" + "\n".join(MSG)
        ok(TOPIC not in alles, "kein Thema im Protokoll / Status / Nachrichten")
        ok(any("· Info" in x or "· Device" in x for x in LOG), "Protokoll nennt die Art (· Info …)")
        for k in ("The topic is missing: put your topic after the server, e.g. https://ntfy-me.com/my-topic", "Subscribe topics", "Open in the app", "Test to all 4 topics", "Sort push messages by topic (ntfy: Alarm, Info, Device, Claude)"):
            ok(all(tr(k, L) != k for L in ("de", "fr", "it", "rm")), f"5 Sprachen: {k}")
        ok('id="nt-help"' in ns["HELP_PAGE"] and all('id="nt-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")), "Anleitung in 5 Sprachen")
        ok(ns["ntfy_topics_selftest"]() is True, "Selbsttest 635d")
        print("Zuordnung:", ", ".join(f"{a} → {b}" for a, b in ZUORDNUNG))
    finally:
        srv.shutdown()
        shutil.rmtree(home, ignore_errors=True)
    print(f"{N['ok']} Prüfungen gut, {len(FEHLER)} Fehler")
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
