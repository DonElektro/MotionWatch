#!/usr/bin/env python3
"""Test «Feedback aus dem Roboter-Labor» (Teil 639zzzzw_labor_feedback, Besitzer 29.11.2026): die Labor-Seite auf der
Homepage schickt an die MoveEye beim Host (POST /demo/api/labor/feedback), MoveEye gibt es an feedback_send (370) weiter.

  python3 werkzeuge/labor_feedback_test.py            # ohne MoveEye-Lauf: der Teil + die echte feedback_send aus 370 in einer
                                                      #   Flask-App (Test-Client), nichts geht ins Netz
  python3 werkzeuge/labor_feedback_test.py --lauf [--datei MW]
        dazu die gebaute MoveEye im Host-Modus (--host-modus --url-prefix /demo, Wegwerf-Ordner, MW_HOST_FB_AUS=1: kein
        echter Push) hinter einem Proxy, der «/demo» abschneidet wie der Host: POST -> Meldung in der Outbox.
Geprüft: erlaubte Herkunft (eigene Homepage / gleicher Host) -> Meldung in der Outbox (mit Kontakt, Sternen, Bild, src
«Roboter-Labor»), CORS nur für sie (auch OPTIONS), fremde / fehlende / http-Herkunft -> 403 ohne CORS, Spam-Bremse pro
Besucher (Hash der IP, nur im Speicher) und die 5 pro Stunde von 370, Grössen (Text, Kontakt, Bild, ganzer Körper), kein
Kontakt und keine IP im Protokoll, keine IP in der Outbox; die Labor-Seite (Vorlage «Roboter-Labor Web») enthält keine
Push-Adresse.
"""
import argparse, ast, base64, glob, http.server, json, os, re, shutil, socket, socketserver, subprocess, sys, tempfile
import threading, time, urllib.error, urllib.request, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PART = os.path.join(ROOT, "quelle", "639zzzzw_labor_feedback.py")
P370 = os.path.join(ROOT, "quelle", "370_rueckmeldung_teilen_abschreckung.py")
FAIL = []
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 200 + b"\xff\xd9"
CONTACT = "kontakt-test-4711@example.org"
IPS = ("198.51.100.23", "198.51.100.24", "198.51.100.25")


def ok(cond, what):
    print(("  ok  " if cond else "  FEHLER  ") + what, flush=True)
    if not cond:
        FAIL.append(what)
    return cond


def fb370_src():
    """only the feedback functions of 370 (the rest of the part needs half of MoveEye)"""
    src = open(P370, encoding="utf-8").read()
    want = {"FB_KINDS", "FB_SHOT_MAX", "FEEDBACK", "_FB_DEST", "_FB_DEST2", "feedback_send", "_fb_file", "_fb_shot_dir",
            "_fb_shots_tidy", "_fb_load", "_fb_save", "_fb_urls", "_fb_host"}
    out = []
    for n in ast.parse(src).body:
        names = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else \
            {t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)}
        if names & want:
            out.append(ast.get_source_segment(src, n))
    return "\n\n".join(out)


def make_ns(data):
    import collections, datetime as dt, hashlib
    logs, flushed = [], []
    ns = {"__name__": "labfb_part", "os": os, "re": re, "json": json, "time": time, "threading": threading, "hashlib": hashlib,
          "uuid": uuid, "sys": sys, "datetime": dt.datetime, "deque": collections.deque, "DATA_DIR": data, "APP_VERSION": "9.9.9",
          "STATE": {"events": []}, "START": time.time(), "CFG": {"lang": "de"}, "platform_model": lambda: "test",
          "fertig_paket": lambda p, L: {}, "log_event": lambda k, t: logs.append(str(t)),
          "feedback_flush": lambda: flushed.append(1)}
    exec(compile(fb370_src(), P370, "exec"), ns)
    ns["feedback_flush"] = lambda: flushed.append(1)                    # never a real push here
    hr = []
    ns["host_routes"] = lambda app: hr.append(app)
    ns["zd_exec"] = lambda s, name: (exec(compile(s, name, "exec"), ns), True)[1] if s else False
    exec(compile(open(PART, encoding="utf-8").read(), PART, "exec"), ns)
    return ns, logs, flushed, hr


def post(c, d, origin="https://moveeye.kevlaschef.com", ip=IPS[0], host="127.0.0.1:5000", raw=None, headers=None):
    h = {"X-Forwarded-For": ip}
    if origin is not None:
        h["Origin"] = origin
    h.update(headers or {})
    body = raw if raw is not None else json.dumps(d).encode()
    return c.post("/api/labor/feedback", data=body, headers=h, content_type="application/json",
                  base_url="http://" + host)


def unit():
    from flask import Flask
    print("1. Teil + feedback_send (370) in einer Flask-App")
    data = tempfile.mkdtemp(prefix="labfb_")
    try:
        ns, logs, flushed, hr = make_ns(data)
        app = Flask("t")

        @app.before_request
        def other_guard():                                    # stands for origin_ok of 550: must never be reached for the lab path
            from flask import request
            if request.path == "/api/labor/feedback":
                return ("550 reached", 418)
            return None

        @app.route("/api/other", methods=["POST"])
        def other():
            return "x"
        ns["host_routes"](app)                                # the wrapper of the part: base + labfb_routes
        ok(hr == [app], "host_routes umhüllt (der Teil hängt sich an den Host-Modus, die alte Funktion läuft zuerst)")
        c = app.test_client()
        box = lambda: json.load(open(os.path.join(data, "feedback_outbox.json"))) if os.path.exists(os.path.join(data, "feedback_outbox.json")) else []
        # preflight
        r = c.options("/api/labor/feedback", headers={"Origin": "https://moveeye.kevlaschef.com", "Access-Control-Request-Method": "POST"})
        ok(r.status_code == 204 and r.headers.get("Access-Control-Allow-Origin") == "https://moveeye.kevlaschef.com"
           and "POST" in r.headers.get("Access-Control-Allow-Methods", ""), f"OPTIONS erlaubte Herkunft: 204 + CORS ({r.status_code})")
        r = c.options("/api/labor/feedback", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
        ok(r.status_code == 403 and not r.headers.get("Access-Control-Allow-Origin"), f"OPTIONS fremde Herkunft: 403 ohne CORS ({r.status_code})")
        # a good one with everything
        shot = base64.b64encode(JPEG).decode()
        r = post(c, {"kind": "bug", "stars": 4, "text": "Der Roboter kippt beim Drehen.", "contact": CONTACT, "shot": shot,
                     "modell": "8 Segmente", "sim": "3.81.0", "lang": "de"})
        j = r.get_json() or {}
        ok(r.status_code == 200 and j.get("ok") and j.get("code") == "ok", f"POST erlaubte Herkunft: 200 ok ({r.status_code} {j})")
        ok(r.headers.get("Access-Control-Allow-Origin") == "https://moveeye.kevlaschef.com" and "Origin" in r.headers.get("Vary", ""),
           "Antwort mit CORS genau für die fragende Herkunft (Vary: Origin)")
        b = box()
        m = b[-1] if b else {}
        ok(len(b) == 1 and m.get("kind") == "bug" and m.get("stars") == 4, f"Meldung in der Outbox (Art Fehler, 4 Sterne): {len(b)}")
        bo = m.get("body", "")
        ok("Der Roboter kippt" in bo and "Kontakt: " + CONTACT in bo and "★★★★☆" in bo, "Text, Kontakt und Sterne in der Meldung")
        ok("Roboter-Labor (Homepage)" in bo and "Seite: Roboter-Labor" in bo and "Modell 8 Segmente" in bo and "Sim 3.81.0" in bo,
           "Quelle «Roboter-Labor (Homepage)», Seite, Modell und Sim-Nummer in der Meldung")
        ok(m.get("img") and os.path.getsize(os.path.join(data, "feedback_shots", m["img"] + ".jpg")) == len(JPEG), "Bild als Anhang gespeichert")
        ok(flushed, "feedback_flush angestossen (hier ohne Netz)")
        # same host as the request (the homepage and MoveEye on one host name)
        r = post(c, {"kind": "idea", "text": "Bitte mehr Beine."}, origin="https://lab.example.net", host="lab.example.net", ip=IPS[1])
        ok(r.status_code == 200, f"gleicher Host wie die Anfrage (Origin = Host): erlaubt ({r.status_code})")
        r = post(c, {"kind": "idea", "text": "Bitte mehr Beine."}, origin="https://lab.example.net", host="127.0.0.1:5000",
                 headers={"X-Forwarded-Host": "lab.example.net"}, ip=IPS[1])
        ok(r.status_code == 200, f"gleicher Host über X-Forwarded-Host (Proxy des Hosts): erlaubt ({r.status_code})")
        n0 = len(box())
        # foreign / missing / plain http
        for o, what in (("https://evil.example", "fremde Herkunft"), (None, "ohne Origin"), ("http://moveeye.kevlaschef.com", "http statt https"),
                        ("null", "Origin null"), ("https://moveeye.kevlaschef.com.evil.example", "ähnlicher Name"),
                        ("https://user@moveeye.kevlaschef.com", "mit Benutzer")):
            r = post(c, {"kind": "bug", "text": "Spam Spam Spam", "contact": CONTACT}, origin=o, ip=IPS[2])
            ok(r.status_code == 403 and (r.get_json() or {}).get("code") == "origin" and not r.headers.get("Access-Control-Allow-Origin"),
               f"{what}: 403 ohne CORS ({r.status_code})")
        ok(len(box()) == n0, "abgelehnte Herkunft: nichts in der Outbox")
        # sizes and content
        for d, code, st, what in (({"text": "ab"}, "short", 400, "Text zu kurz"), ({"text": "x" * 2001}, "big", 413, "Text zu lang"),
                                  ({"text": "Hallo Welt", "contact": "c" * 121}, "big", 413, "Kontakt zu lang"),
                                  ({"text": "Hallo Welt", "shot": base64.b64encode(b"GIF89a" + b"0" * 50).decode()}, "shot", 400, "Bild kein JPEG"),
                                  ({"text": "Hallo Welt", "shot": "!!kein base64!!"}, "shot", 400, "Bild kein base64"),
                                  ({"text": "Hallo Welt", "shot": base64.b64encode(b"\xff\xd8\xff" + b"0" * 360 * 1024).decode()}, "big", 413, "Bild zu gross")):
            r = post(c, d, ip=IPS[2])
            ok(r.status_code == st and (r.get_json() or {}).get("code") == code, f"{what}: {st} {code} ({r.status_code} {r.get_json()})")
        r = post(c, None, raw=b"x" * (601 * 1024), ip=IPS[2])
        ok(r.status_code == 413, f"Körper über 600 KB: 413 ({r.status_code})")
        r = post(c, None, raw=b"{kein json", ip=IPS[2])
        ok(r.status_code == 400, f"kein JSON: 400 ({r.status_code})")
        ok(len(box()) == n0, "nichts davon in der Outbox")
        # spam brake per visitor: IPS[0] has sent 1, IPS[1] 2 (= the limit in 10 minutes)
        r = post(c, {"text": "noch eine Idee"}, origin="https://kevlaschef.com", ip=IPS[1])
        ok(r.status_code == 429 and (r.get_json() or {}).get("code") == "rate", f"3. Meldung desselben Besuchers in 10 Min.: 429 ({r.status_code})")
        r = post(c, {"text": "noch eine Idee"}, ip=IPS[0])
        ok(r.status_code == 200, f"anderer Besucher geht weiter ({r.status_code})")
        r = post(c, {"text": "und noch eine"}, ip=IPS[2])
        ok(r.status_code == 200, f"dritter Besucher ({r.status_code}) – jetzt 5 in der Stunde")
        r = post(c, {"text": "die sechste"}, ip="203.0.113.77")
        ok(r.status_code == 429 and (r.get_json() or {}).get("code") == "rate", f"6. Meldung in der Stunde (Grenze von 370): 429 ({r.status_code})")
        ok(len(box()) == 5, f"5 Meldungen in der Outbox ({len(box())})")
        # the brake over time (own clock): 2 in 10 min, 3 per hour
        vid = ns["labfb_visitor"]("192.0.2.1")
        t = 1e9
        ok(ns["labfb_rate_ok"](vid, t, True) and ns["labfb_rate_ok"](vid, t + 1, True) and not ns["labfb_rate_ok"](vid, t + 2),
           "Bremse: 2 in 10 Minuten")
        ok(ns["labfb_rate_ok"](vid, t + 601, True) and not ns["labfb_rate_ok"](vid, t + 1300), "Bremse: höchstens 3 pro Stunde")
        ok(ns["labfb_rate_ok"](vid, t + 3602), "nach einer Stunde wieder frei")
        # privacy
        allt = "\n".join(logs)
        ok(CONTACT not in allt, "Kontakt nie im Protokoll")
        ok(not any(ip in allt for ip in IPS + ("203.0.113.77",)), "keine IP im Protokoll")
        ok(any("robot lab" in x for x in logs), "Protokoll sagt nur «Feedback from the robot lab»")
        ob = open(os.path.join(data, "feedback_outbox.json"), encoding="utf-8").read()
        ok(not any(ip in ob for ip in IPS + ("203.0.113.77",)), "keine IP in der Outbox")
        keys = list(ns["LABFB"]["hits"])
        ok(keys and all(re.fullmatch(r"[0-9a-f]{20}", k) for k in keys) and not any(ip in json.dumps(ns["LABFB"]["hits"]) for ip in IPS),
           "Besucher nur als gesalzener Hash im Speicher")
        ok(not [f for f in os.listdir(data) if f not in ("feedback_outbox.json", "feedback_shots")], "nichts sonst geschrieben (keine Liste der Besucher)")
        # other routes untouched
        r = c.post("/api/other", headers={"Origin": "https://evil.example"})
        ok(r.status_code == 200, "andere Adressen: unverändert (die Prüfung von 550 bleibt dort)")
        r = c.get("/api/labor/feedback", headers={"Origin": "https://moveeye.kevlaschef.com"})
        ok(r.status_code == 405, f"GET: 405 ({r.status_code})")
    finally:
        shutil.rmtree(data, ignore_errors=True)


def static():
    print("2. Quelltext und Labor-Seite")
    src = open(PART, encoding="utf-8").read()
    ok("LABFB_PY = r'''" in src and 'zd_exec(LABFB_PY and "\\n" * 30 + LABFB_PY' in src, "Programmtext als ein Literal (ZIP), zd_exec")
    # the #@ head falls away at the build (bauen.py lesen()): count the lines as in the built part, not in quelle/
    lines = [l for l in src.splitlines()]
    while lines and lines[0].startswith("#@"):
        lines.pop(0)
    i = next(k for k, l in enumerate(lines) if l.startswith("LABFB_PY = r'''"))
    ok(i + 1 == 30, f"Zeilen-Ausgleich stimmt (LABFB_PY beginnt ohne Kopf in Zeile {i + 1}, 30 erwartet)")
    s370 = open(P370, encoding="utf-8").read()
    dests = re.findall(r'_FB_DEST2? = "([^"]+)"', s370)
    topic = [base64.b64decode(d).decode().rsplit("/", 1)[1] for d in dests]
    ok(len(dests) == 2, "370: zwei Feedback-Server")
    import configparser
    cfg = open(os.path.join(ROOT, "simulator3d", "export_presets.cfg"), encoding="utf-8").read()
    m = re.search(r'name="Roboter-Labor Web".*?export_files=PackedStringArray\(([^)]*)\)', cfg, re.S)
    files = re.findall(r'"res://([^"]+)"', m.group(1)) if m else []
    ok("scripts/roboter_feedback.gd" in files, "Vorlage «Roboter-Labor Web» nimmt roboter_feedback.gd mit")
    ok("scripts/feedback.gd" not in files, "… aber nicht feedback.gd des Simulators (der kennt den Kanal)")
    bad = []
    for f in files:
        p = os.path.join(ROOT, "simulator3d", f)
        if f.endswith((".gd", ".tscn")) and os.path.exists(p):
            t = open(p, encoding="utf-8", errors="replace").read()
            if any(d in t for d in dests) or any(tp in t for tp in topic) or "ntfy" in t.lower():
                bad.append(f)
    ok(not bad, f"keine Push-Adresse in den Dateien der Labor-Seite: {bad}")
    g = open(os.path.join(ROOT, "simulator3d", "scripts", "roboter_feedback.gd"), encoding="utf-8").read()
    ok('"/demo/api/labor/feedback"' in g and "location.origin" in g, "Labor-Seite: Adresse = Herkunft der Seite + /demo/api/labor/feedback")
    h = open(os.path.join(ROOT, "quelle", "639zzzzw_host_demo.py"), encoding="utf-8").read()
    ok('HOST_FB_THREADS = ("fb-flush", "feedback")' in h and "MW_HOST_FB_AUS" in h, "Host-Sperre: nur die Feedback-Fäden zu den Feedback-Servern")
    ok('name="fb-flush"' in s370, "370: der Faden nach dem Schreiben heisst «fb-flush»")


# ------------------------------------------------------------------------------------------------------- live run
class _Proxy(http.server.BaseHTTPRequestHandler):
    """like the host: /demo/… -> MoveEye without «/demo», the visitor's address in X-Forwarded-For, the Host header kept"""
    target = 0

    def log_message(self, *a):
        pass

    def _go(self):
        if not self.path.startswith("/demo/"):
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else None
        h = {k: v for k, v in self.headers.items() if k.lower() not in ("connection", "content-length")}
        h["X-Forwarded-For"] = self.headers.get("X-Test-IP", "198.51.100.99")
        h["X-Forwarded-Prefix"] = "/demo"
        req = urllib.request.Request(f"http://127.0.0.1:{self.target}" + self.path[5:], data=body, method=self.command, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                st, hd, b = r.status, r.headers.items(), r.read()
        except urllib.error.HTTPError as e:
            st, hd, b = e.code, e.headers.items(), e.read()
        except (urllib.error.URLError, OSError):               # MoveEye not up yet
            st, hd, b = 502, [], b"no MoveEye"
        self.send_response(st)
        for k, v in hd:
            if k.lower() not in ("transfer-encoding", "connection", "content-length"):
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    do_GET = do_POST = do_OPTIONS = _go


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def req(url, data=None, headers=None, method=None):
    r_ = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(r_, timeout=20) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def run(a):
    print("3. Lauf: MoveEye im Host-Modus hinter einem Proxy, der «/demo» abschneidet")
    mw = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*_*_*.py")),
                           key=lambda f: [int(x) for x in re.findall(r"\d+", os.path.basename(f))])[-1]
    txt = open(mw, encoding="utf-8", errors="replace").read()
    if '"--host-modus"' not in txt:
        print("kennt --host-modus nicht"); return ok(False, "--host-modus")
    tmp = tempfile.mkdtemp(prefix="labfb_lauf_")
    data = os.path.join(tmp, "demo_daten")
    port, pport = free_port(), free_port()
    env = dict(os.environ, MW_HOST_FB_AUS="1", MALLOC_ARENA_MAX="2", PYTHONUNBUFFERED="1", HOME=tmp)
    logf = open(os.path.join(tmp, "mw.log"), "w")
    pr = subprocess.Popen([a.python, mw, "--headless", "--bind", "127.0.0.1", "--port", str(port), "--host-modus", "--url-prefix", "/demo",
                           "--config", data], cwd=tmp, env=env, stdout=logf, stderr=subprocess.STDOUT)
    _Proxy.target = port
    px = socketserver.ThreadingTCPServer(("127.0.0.1", pport), _Proxy)
    px.daemon_threads = True
    threading.Thread(target=px.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{pport}/demo"
    try:
        t0 = time.time(); up = False
        while time.time() - t0 < a.warten and pr.poll() is None:
            try:
                st, _, _ = req(base + "/api/state")
                if st in (200, 401):
                    up = True; break
            except OSError:
                pass
            time.sleep(1)
        if not ok(up, f"MoveEye beim Host läuft ({time.time() - t0:.0f} s)"):
            logf.flush(); print(open(os.path.join(tmp, "mw.log"), errors="replace").read()[-3000:]); return
        org = f"http://127.0.0.1:{pport}"                     # the page and MoveEye on one host (http only for 127.0.0.1)
        st, hd, _ = req(base + "/api/labor/feedback", method="OPTIONS", headers={"Origin": org, "Access-Control-Request-Method": "POST"})
        ok(st == 204 and hd.get("Access-Control-Allow-Origin") == org, f"OPTIONS gleiche Herkunft: 204 + CORS ({st})")
        body = json.dumps({"kind": "praise", "stars": 5, "text": "Läuft super im Browser!", "contact": CONTACT,
                           "shot": base64.b64encode(JPEG).decode(), "modell": "4 Segmente", "sim": "3.81.0", "lang": "fr"}).encode()
        h = {"Content-Type": "application/json", "Origin": org, "X-Test-IP": IPS[0]}
        st, hd, b = req(base + "/api/labor/feedback", body, h, "POST")
        ok(st == 200 and json.loads(b).get("code") == "ok", f"POST über /demo: 200 ok ({st} {b[:80]})")
        st2, _, b2 = req(base + "/api/labor/feedback", body, dict(h, Origin="https://evil.example"), "POST")
        ok(st2 == 403, f"fremde Herkunft im Lauf: 403 ({st2})")
        obp = os.path.join(data, "feedback_outbox.json")
        t1 = time.time()
        while time.time() - t1 < 10 and not os.path.exists(obp):
            time.sleep(0.3)
        time.sleep(2)                                          # the flush thread has tried (and was stopped by the lock)
        box = json.load(open(obp)) if os.path.exists(obp) else []
        ok(len(box) == 1 and "Läuft super" in box[0].get("body", "") and "Roboter-Labor (Homepage)" in box[0].get("body", "")
           and box[0].get("img"), f"Meldung in der Outbox des Host-MoveEye, nicht gesendet (MW_HOST_FB_AUS): {len(box)}")
        for i in range(2):
            req(base + "/api/labor/feedback", body, dict(h, **{"X-Test-IP": IPS[1]}), "POST")
        st3, _, _ = req(base + "/api/labor/feedback", body, dict(h, **{"X-Test-IP": IPS[1]}), "POST")
        ok(st3 == 429, f"Spam-Bremse pro Besucher im Lauf (IP vom Proxy des Hosts): 429 ({st3})")
        logf.flush()
        allt = open(os.path.join(tmp, "mw.log"), errors="replace").read()
        for f in glob.glob(os.path.join(data, "**", "*.json"), recursive=True) + glob.glob(os.path.join(data, "**", "*.log"), recursive=True) \
                + glob.glob(os.path.join(data, "**", "*.txt"), recursive=True):
            if os.path.basename(f) != "feedback_outbox.json":
                allt += open(f, errors="replace").read()
        ok(CONTACT not in allt, "Kontakt in keinem Protokoll / keiner anderen Datei")
        ok(not any(ip in allt for ip in IPS), "keine Besucher-IP in Protokoll / Dateien")
        ok("robot lab" in allt, "Protokoll-Zeile «Feedback from the robot lab»")
    finally:
        pr.terminate()
        try:
            pr.wait(20)
        except subprocess.TimeoutExpired:
            pr.kill()
        px.shutdown()
        logf.close()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lauf", action="store_true")
    ap.add_argument("--datei")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--warten", type=int, default=180)
    a = ap.parse_args()
    static()
    unit()
    if a.lauf:
        run(a)
    print(("labor_feedback: FEHLER: " + "; ".join(FAIL)) if FAIL else "labor_feedback: alles gut")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
