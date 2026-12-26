#!/usr/bin/env python3
"""Test «Claude-Führer» 🤖 (Teil 639zzzzk_claude_zzz_fuehrer) – ohne echten Cloud-Dienst, ohne Internet. Eine Ersatz-Cloud (Anthropic
Messages, Stream, tool_use) spielt Claude: menu_search → show_steps, change_setting.

  A) über HTTP: Knopf (Lader) nur für den Administrator (Gast: nicht auf der Seite, /api/fuehrer/* 403, App-Schlüssel 403), die
     Anfrage an die Cloud: Werkzeuge menu_overview / menu_search / show_steps, change_setting nur im Modus «stellt ein», kurze
     Antwort (max_tokens), Ergebnis von menu_search enthält die Nachtzeit; erfundene Ziele fallen weg; «So sei es» nur als NÄCHSTE
     Nachricht (ein «ja» bricht ab), ändert dann die Einstellung + Zeile im Protokoll; im Modus «Zeigen» nie eine Änderung.
     Knopf ausblenden: menu_search «Knopf ausblenden» findet «Claude-Führer» (fuehrer_on), «So sei es» schaltet ihn aus, die Seite
     hat dann den Eintrag ☰ «Claude-Führer einblenden»; /api/fuehrer/show und /hide, Gast ohne Eintrag, Zeile im Protokoll.
     (Browser: langes Drücken → Menü mit ×, «Verschieben zurücksetzen», «🙈 Knopf ausblenden» im Fenster, ☰ blendet wieder ein.)
  B) --browser: Handy 390 × 844 und PC 1280 × 900: 🤖 sichtbar, Fenster öffnet / × schliesst (bleibt nach Neuladen zu), Frage →
     MoveEye wechselt die Seite, klappt auf und umrandet das Element (Ring über dem Element), «Weiter ›» → nächster Schritt
     auf einer anderen Seite (Fenster bleibt offen), Modus «Claude stellt ein» mit Rückfrage-Karte, erst «So sei es» ändert;
     Knopf verschieben (Position bleibt), im Vollbild-Chat ausgeblendet; keine JS-Fehler. --bilder ORDNER.

  python3 werkzeuge/claude_fuehrer_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_chat_test as C  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "clap_sens"                     # a slider in «Licht & Ton» (Blinki rights list: «ask» from the factory)


class Cloud:
    """a stand-in for Claude (Anthropic Messages, stream): a plan per question and round"""
    def __init__(self):
        self.reqs = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                me.reqs.append(body)
                msgs = body.get("messages") or []
                qi = max([k for k, m in enumerate(msgs) if m.get("role") == "user" and isinstance(m.get("content"), str)] or [0])
                q = str(msgs[qi].get("content") if msgs else "")
                rnd = sum(1 for m in msgs[qi + 1:] if m.get("role") == "assistant")
                if "NACHTZEIT" in q:
                    plan = [("tool", "menu_search", {"query": "Nachtzeit night time"})] if rnd == 0 else \
                        [("text", "So findest du die Nachtzeit."), ("tool", "show_steps", {"steps": [
                            {"target": "section:Night time", "text": "Tippe auf «Nachtzeit»."},
                            {"target": "erfunden:xyz", "text": "gibt es nicht"},
                            {"target": "setting:report_from", "text": "Hier stellst du den Beginn ein."}], "summary": "Zwei Schritte."})]
                elif "ZONEN" in q:
                    plan = [("tool", "show_steps", {"steps": [{"target": "page:/zones", "text": "Hier zeichnest du Zonen."},
                                                              {"target": "group:detect", "text": "Und hier die Erkennung."}]})]
                elif "STELLEIN" in q:
                    plan = [("text", "Ich stelle es auf 7."), ("tool", "change_setting", {"key": KEY, "value": 7}),
                            ("tool", "show_steps", {"steps": [{"target": "setting:" + KEY, "text": "Diese Einstellung."}]})] if rnd == 0 \
                        else [("text", "Nur zeigen geht.")]
                elif "AUSBLENDEN" in q:
                    plan = [("tool", "menu_search", {"query": "Knopf ausblenden"})] if rnd == 0 else \
                        [("text", "Ich schalte ihn aus."), ("tool", "change_setting", {"key": "fuehrer_on", "value": False}),
                         ("tool", "show_steps", {"steps": [{"target": "setting:fuehrer_on", "text": "Der Schalter «Claude-Führer»."}]})]
                elif "PASSWORT" in q:
                    plan = [("tool", "change_setting", {"key": "web_password", "value": "x"})] if rnd == 0 else [("text", "Das darf ich nicht.")]
                else:
                    plan = [("text", "Hallo.")]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def ev(d):
                    b = ("event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d))).encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()
                try:
                    ev({"type": "message_start", "message": {"id": "m", "usage": {"input_tokens": 100, "output_tokens": 1}}})
                    stop = "end_turn"
                    for i, it in enumerate(plan):
                        if it[0] == "text":
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                            ev({"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": it[1]}})
                        else:
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": "toolu_%d_%d" % (rnd, i), "name": it[1], "input": {}}})
                            js = json.dumps(it[2])
                            for k in range(0, len(js), 20):
                                ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": js[k:k + 20]}})
                            stop = "tool_use"
                        ev({"type": "content_block_stop", "index": i})
                    ev({"type": "message_delta", "delta": {"stop_reason": stop}, "usage": {"output_tokens": 30}})
                    ev({"type": "message_stop"})
                    self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def start(datei, tmp, cl):
    import hashlib
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1",
           "blinki_cloud_key": C.KEY, "claude_files_on": False, "claude_code_on": False, "claude_web_on": False, "tours_auto": False,
           "tip_of_day": False, "fuehrer_model": "claude-kurz-1", KEY: 3,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + C.APPKEY).encode()).hexdigest(), "scope": ""}]}
    return K.start_mw(datei, tmp, "cgdcfg", cfg, model=False)


def raw(op, base, path, user="admin", pw=K.PW, headers=None):
    h = dict(headers or {})
    if user:
        h["Authorization"] = "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()
    try:
        with op.open(urllib.request.Request(base + path, headers=h), timeout=60) as x:
            return x.status, x.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, (e.read() or b"").decode("utf-8", "replace")


def ask(op, base, sid, q, mode="show"):
    c, r = K.http_api(op, base, "/api/fuehrer/ask", {"sid": sid, "q": q, "mode": mode, "lang": "de", "page": "/settings"})
    if c != 200:
        return c, r
    j = r["job"]
    for _n in range(200):
        if j.get("fin"):
            break
        time.sleep(0.1)
        _c, r2 = K.http_api(op, base, "/api/fuehrer/job?id=%s&sid=%s" % (j["id"], sid))
        j = r2.get("job") or {}
    return c, j


def setting(op, base):
    _c, t = raw(op, base, "/api/settings/export")
    try:
        d = json.loads(t)
        return (d.get("cfg") or d).get(KEY)
    except ValueError:
        return None


def teil_a(op, base, cl):
    print("A) über HTTP: Rechte, Werkzeuge, Ziele, «So sei es»", flush=True)
    c, html = raw(op, base, "/settings")
    ok(c == 200 and 'id="cgd-loader"' in html, "Administrator: /settings mit dem Lader des Führers")
    c, html = raw(op, base, "/settings", "gast", "gast-pw-123")
    ok('cgd-loader' not in html, "Gast: kein 🤖 auf der Seite (%d)" % c)
    for p in ("/fuehrer/ui.js", "/api/fuehrer/state"):
        c1, _t = raw(op, base, p, "gast", "gast-pw-123")
        c2, _t = raw(op, base, p, "kind", "kind-pw-123")
        c3, _t = raw(op, base, p, "", headers={"X-MoveEye-Key": C.APPKEY})
        ok(c1 == 403 and c2 == 403 and c3 in (401, 403), "%s: Gast %d, Kind %d, App-Schlüssel %d" % (p, c1, c2, c3))
    c, js = raw(op, base, "/fuehrer/ui.js?lang=de")
    ok(c == 200 and "window.MW_CGD=" in js and "Claude-Führer" in js and "So sei es" in js, "ui.js: Texte Deutsch, Formel")
    sid = "0123456789abcdef"
    n0 = len(cl.reqs)
    c, j = ask(op, base, sid, "Wo stelle ich die NACHTZEIT ein?")
    r = cl.reqs[n0:]
    tools = [t["name"] for t in (r[0].get("tools") or [])] if r else []
    ok(c == 200 and j.get("state") == "done" and len(r) == 2, "Antwort in 2 Runden (%s, %d Anfragen)" % (j.get("state"), len(r)))
    ok(tools == ["menu_overview", "menu_search", "show_steps"] and r[0]["model"] == "claude-kurz-1" and r[0]["max_tokens"] <= 2000
       and "Show me" in r[0]["system"] and "temperature" not in r[0], "Anfrage: Werkzeuge %s, eigenes Modell, kurz, Modus «Zeigen»" % tools)
    res = json.dumps(r[1]["messages"][-1]["content"], ensure_ascii=False) if len(r) > 1 else ""
    ok("setting:report_from" in res or "section:Night time" in res, "menu_search findet die Nachtzeit (%s …)" % res[:160])
    st = j.get("steps") or []
    ok([s["kind"] for s in st] == ["section", "setting"] and st[1]["href"].startswith("/protect?setting=report_from") and "erfunden" not in json.dumps(st),
       "Schritte: Abschnitt, Einstellung (erfundenes Ziel weg) %s" % [(s["kind"], s["href"]) for s in st])
    # mode «Claude sets it»
    n0 = len(cl.reqs)
    c, j = ask(op, base, sid, "STELLEIN klatschen", "show")
    ok(c == 200 and not j.get("pending") and setting(op, base) == 3 and "change_setting" not in [t["name"] for t in cl.reqs[n0].get("tools") or []],
       "Modus «Zeigen»: kein change_setting, keine Rückfrage, Wert bleibt")
    c, j = ask(op, base, sid, "STELLEIN klatschen", "set")
    ok(c == 200 and (j.get("pending") or {}).get("new") == "7" and setting(op, base) == 3 and "change_setting" in json.dumps(cl.reqs[-1].get("tools")),
       "Modus «stellt ein»: Rückfrage %s, Wert noch 3" % j.get("pending"))
    c, j = ask(op, base, sid, "ja", "set")
    ok(c == 200 and setting(op, base) == 3 and "Abgebrochen" in (j.get("note") or ""), "«ja» bestätigt nicht, bricht ab (%s)" % j.get("note"))
    c, j = ask(op, base, sid, "So sei es", "set")
    ok(c == 200 and setting(op, base) == 3 and not j.get("ok_set"), "«So sei es» ohne offene Rückfrage ändert nichts")
    ask(op, base, sid, "STELLEIN klatschen", "set")
    n0 = len(cl.reqs)
    c, j = ask(op, base, sid, "so sei es!", "set")
    ok(c == 200 and j.get("ok_set") and setting(op, base) == 7 and len(cl.reqs) == n0 and "Erledigt" in j.get("text", "")
       and (j.get("steps") or [{}])[0].get("reload"), "«So sei es»: geändert auf 7 ohne Cloud, Schritt zeigt sie neu geladen (%s)" % j.get("text"))
    _c, t = raw(op, base, "/api/log?limit=100&q=" + urllib.request.quote("Claude guide"))
    ok("clap_sens" in t and "Claude guide" in t, "Zeile im Protokoll")
    c, j = ask(op, base, sid, "PASSWORT ändern", "set")
    ok(c == 200 and not j.get("pending"), "Passwort: change_setting abgelehnt")
    c, _r = K.http_api(op, base, "/api/fuehrer/ask", {"sid": "nicht-gueltig", "q": "x", "mode": "show"})
    ok(c == 400, "ungültige Sitzung: 400")
    # hide the button (Auftrag «Führer ausblenden»): the search finds the switch, «So sei es» switches it off, ☰ shows it again
    n0 = len(cl.reqs)
    c, j = ask(op, base, sid, "Kann ich den Knopf unten rechts AUSBLENDEN?", "set")
    res = json.dumps(cl.reqs[n0 + 1]["messages"][-1]["content"], ensure_ascii=False) if len(cl.reqs) > n0 + 1 else ""
    ok("setting:fuehrer_on" in res and "can_set" in res, "menu_search «Knopf ausblenden» findet den Schalter «Claude-Führer» (%s …)" % res[:160])
    ok(c == 200 and (j.get("pending") or {}).get("label", "").endswith("Claude-Führer 🤖 auf jeder Seite (Administrator, mit Cloud)")
       and (j.get("steps") or [{}])[0].get("href", "").startswith("/settings?setting=fuehrer_on"), "Rückfrage zum Ausschalten %s" % j.get("pending"))
    c, j = ask(op, base, sid, "So sei es", "set")
    _c, html = raw(op, base, "/settings")
    ok(c == 200 and j.get("ok_set") and 'id="cgd-loader"' not in html and 'id="cgd-show-js"' in html and "Claude-Führer einblenden" in html,
       "«So sei es»: Führer aus, Seite ohne 🤖, mit Eintrag ☰ «Claude-Führer einblenden»")
    c, r = K.http_api(op, base, "/api/fuehrer/show", {})
    _c, html = raw(op, base, "/settings")
    ok(c == 200 and r.get("on") is True and 'id="cgd-loader"' in html and "cgd-show-js" not in html, "☰ einblenden: /api/fuehrer/show → 🤖 wieder da")
    c, r = K.http_api(op, base, "/api/fuehrer/hide", {})
    _c, html = raw(op, base, "/settings")
    ok(c == 200 and r.get("on") is False and 'id="cgd-loader"' not in html, "🙈 /api/fuehrer/hide → aus")
    c1, _t = raw(op, base, "/settings", "gast", "gast-pw-123")
    ok("cgd-show-js" not in _t, "Gast: kein Eintrag ☰ zum Einblenden")
    K.http_api(op, base, "/api/fuehrer/show", {})
    _c, t = raw(op, base, "/api/log?limit=100&q=" + urllib.request.quote("fuehrer_on"))
    ok("Claude guide button" in t, "Ein- / Ausblenden im Protokoll")
    K.http_api(op, base, "/api/fuehrer/ask", {"sid": sid, "q": "STELLEIN", "mode": "set"})   # leave nothing open for B
    time.sleep(1.0)
    K.http_api(op, base, "/api/fuehrer/ask", {"sid": sid, "q": "nein", "mode": "show"})
    time.sleep(1.0)



def ruhig(pg, sel="#cgd-btn", ruhe=3):
    """Lage des Knopfs, sobald sie sich ruhe-mal hintereinander (je 150 ms) nicht mehr ändert"""
    b, n = None, 0
    for _i in range(max(60, 10 * ruhe)):
        x = pg.locator(sel).bounding_box()
        n = n + 1 if (b and x and abs(x["x"] - b["x"]) < 0.5 and abs(x["y"] - b["y"]) < 0.5) else 0
        b = x
        if n >= ruhe:
            break
        pg.wait_for_timeout(150)
    return b

def teil_b(base, bilder):
    print("B) Browser: Handy 390 × 844 und PC", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e) + " @ " + pg.url))
            pg.goto(base + "/settings", wait_until="domcontentloaded")
            pg.wait_for_selector("#cgd-btn", state="visible", timeout=30000)
            K.weg(pg)
            b = ruhig(pg, ruhe=17)                       # die Seite setzt den Knopf beim Laden alle 1.2 s neu (dodge): 2.5 s ruhig, dann messen
            ok(b and b["x"] + b["width"] > vp["width"] - 40 and b["y"] + b["height"] > vp["height"] - 120, "%s: 🤖 unten rechts %s" % (name, b))
            pg.locator("#cgd-btn").click()
            pg.wait_for_selector("#cgd-win", state="visible", timeout=5000)
            w = pg.locator("#cgd-win").bounding_box()
            ok(w and w["x"] >= 0 and w["x"] + w["width"] <= vp["width"] + 1, "%s: Fenster im Bild %s" % (name, w))
            pg.locator("#cgd-q").fill("Wo stelle ich die NACHTZEIT ein?")
            pg.locator("#cgd-go").click()
            pg.wait_for_url(re.compile(r"/protect\?open="), timeout=30000)
            pg.wait_for_selector("#cgd-ring", timeout=20000)
            pg.wait_for_function("""() => { const g = document.getElementById('cgd-ring'); if (!g) return false; const a = g.getBoundingClientRect();
                return [...document.querySelectorAll('[data-view="sec:Night time"], [data-secview="sec:Night time"]')].some(x => { const b = x.getBoundingClientRect();
                  return b.height > 2 && x.open && Math.abs(a.top + 4 - b.top) < 30 && b.top >= -5 && b.top < innerHeight; }); }""", timeout=20000)
            r = pg.evaluate("""() => { const g = document.getElementById('cgd-ring').getBoundingClientRect();
                const e = [...document.querySelectorAll('[data-view="sec:Night time"], [data-secview="sec:Night time"]')].find(x => x.getBoundingClientRect().height > 2 && x.getBoundingClientRect().left > -100);
                const r = e ? e.getBoundingClientRect() : null;
                return {win: !document.getElementById('cgd-win').hidden, open: e ? e.open : null, ring: [g.left, g.top, g.width, g.height], el: r ? [r.left, r.top, r.width, r.height] : null,
                        step: document.querySelector('#cgd-win .cgd-st small').textContent}; }""")
            ok(r["win"] and r["open"] and r["el"] and abs(r["ring"][1] - r["el"][1]) < 30 and "Schritt 1 von 2" in r["step"],
               "%s: Seite gewechselt, Nachtzeit aufgeklappt, Ring darüber, Fenster offen %s" % (name, r))
            pg.screenshot(path=os.path.join(bilder, "fuehrer_schritt1_%s.png" % name))
            pg.locator("#cgd-next").click()
            pg.wait_for_function("() => { const r = document.getElementById('cgd-ring'), e = [...document.querySelectorAll('[data-key=\"report_from\"]')].find(x => x.getBoundingClientRect().left > -100 && x.tagName !== 'INPUT');"
                                 " if (!r || !e) return false; const a = r.getBoundingClientRect(), b = (e.closest('.row, .sl, label') || e).getBoundingClientRect();"
                                 " return b.height > 2 && Math.abs(a.top + 4 - b.top) < 12; }", timeout=20000)
            ok("Schritt 2 von 2" in pg.locator("#cgd-win .cgd-st small").text_content(), "%s: «Weiter ›» → Einstellung umrandet" % name)
            pg.screenshot(path=os.path.join(bilder, "fuehrer_schritt2_%s.png" % name))
            pg.locator("#cgd-next").click(); pg.wait_for_timeout(300)
            ok(pg.locator("#cgd-ring").count() == 0 and pg.locator("#cgd-win .cgd-st").is_hidden(), "%s: «Fertig ✓» nimmt den Ring weg" % name)
            # across pages: /zones, then a group on /settings
            pg.locator("#cgd-q").fill("ZONEN und Erkennung")
            pg.locator("#cgd-go").click()
            pg.wait_for_url(re.compile(r"/zones"), timeout=30000)
            pg.wait_for_selector("#cgd-win", state="visible", timeout=20000)
            ok("Hier zeichnest du Zonen" in pg.locator("#cgd-win").text_content(), "%s: Seite /zones, Fenster bleibt offen mit Schritt" % name)
            pg.locator("#cgd-next").click()
            pg.wait_for_url(re.compile(r"/settings\?open=grp"), timeout=30000)
            pg.wait_for_function("""() => { const r = document.getElementById('cgd-ring'); if (!r) return false; const a = r.getBoundingClientRect();
                const g = [...document.querySelectorAll('[data-view="grp:detect"]')].find(x => x.getBoundingClientRect().left > -100 && x.getBoundingClientRect().height > 2)
                  || ([...document.querySelectorAll('.mi[data-ms="sec:Detection"], .mi[data-ms="tune"]')].map(x => x.closest('.mg')).find(x => x && x.getBoundingClientRect().height > 2));
                if (!g) return false; const b = g.getBoundingClientRect(); return Math.abs(a.top + 4 - b.top) < 30 && b.top > -5 && b.top < innerHeight; }""", timeout=20000)
            ok(True, "%s: Gruppe «Erkennung» gezeigt und umrandet" % name)
            # mode «Claude sets it»
            pg.locator("#cgd-win .cgd-m button[data-m='set']").click()
            ok("So sei es" in pg.locator("#cgd-win .cgd-note").text_content(), "%s: Modus «stellt ein» mit Hinweis auf die Formel" % name)
            pg.locator("#cgd-q").fill("STELLEIN klatschen")
            pg.locator("#cgd-go").click()
            pg.wait_for_selector("#cgd-win .cgd-pd", state="visible", timeout=30000)
            ok("→ 7" in pg.locator("#cgd-win .cgd-pd").text_content(), "%s: Rückfrage-Karte «… → 7»" % name)
            pg.screenshot(path=os.path.join(bilder, "fuehrer_stellt_ein_%s.png" % name))
            pg.wait_for_timeout(1500)
            pg.locator("#cgd-q").fill("So sei es")
            try:
                pg.locator("#cgd-go").click(timeout=8000)
            except Exception as e:                       # CI 07.12.2026: «outside of the viewport» only there - log the place, send with Enter
                print("WARNUNG %s: ➤ nicht antippbar (%s) %s" % (name, str(e).splitlines()[0][:80], pg.evaluate(
                    "() => { const w = document.getElementById('cgd-win'), g = document.getElementById('cgd-go'), r = x => { const b = x.getBoundingClientRect(); return [b.left, b.top, b.width, b.height].map(Math.round); };"
                    " return JSON.stringify({win: r(w), go: r(g), vp: [innerWidth, innerHeight, document.documentElement.scrollWidth, (window.visualViewport || {}).scale],"
                    " sh: [w.scrollHeight, w.clientHeight, w.scrollTop], st: w.getAttribute('style'), url: location.pathname + location.search}); }")), flush=True)
                pg.locator("#cgd-q").press("Enter")
            pg.wait_for_function("() => { const l = document.querySelector('#cgd-win .cgd-log'); return !!l && /Erledigt/.test(l.textContent); }", timeout=30000)   # the page may change (setting shown): wait, never read a missing element
            try:
                pg.wait_for_selector("#cgd-ring", state="attached", timeout=20000)
            except Exception:
                print("DEBUG", pg.evaluate("() => JSON.stringify({u: location.pathname + location.search, s: (window.MWCGD && MWCGD.state()) || null})")[:1500], flush=True)
                raise
            ok(pg.locator("#cgd-win .cgd-pd").is_hidden(), "%s: «So sei es» → erledigt, Einstellung gezeigt" % name)
            pg.locator("#cgd-win .cgd-m button[data-m='show']").click()
            # × closes, stays closed after reload
            pg.locator("#cgd-x").click(); pg.wait_for_timeout(200)
            ok(pg.locator("#cgd-win").is_hidden() and pg.locator("#cgd-ring").count() == 0, "%s: × schliesst" % name)
            pg.reload(); pg.wait_for_selector("#cgd-btn", state="visible", timeout=30000); pg.wait_for_timeout(500)
            ok(pg.locator("#cgd-win").is_hidden(), "%s: nach Neuladen zu" % name)
            # drag the button: the position stays
            b = ruhig(pg)
            pg.mouse.move(b["x"] + 20, b["y"] + 20); pg.mouse.down(); pg.mouse.move(b["x"] - 100, b["y"] - 150, steps=8); pg.mouse.up()
            pg.wait_for_timeout(200)
            pg.reload(); pg.wait_for_selector("#cgd-btn", state="visible", timeout=30000)
            b2 = ruhig(pg)
            ok(abs(b2["x"] - (b["x"] - 120)) < 12 and abs(b2["y"] - (b["y"] - 170)) < 12 and pg.locator("#cgd-win").is_hidden(),
               "%s: Knopf verschoben, Position bleibt, Ziehen öffnet nicht %s → %s" % (name, b, b2))
            # full-screen chat: no button
            pg.goto(base + "/claude/voll", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
            ok(pg.locator("#cgd-btn").count() == 1 and pg.locator("#cgd-btn").is_hidden(), "%s: im Vollbild-Chat ausgeblendet" % name)
            # long press (~0.8 s, no moving): the small menu with ×, not the window, not dragging; «Verschieben zurücksetzen»
            pg.goto(base + "/settings", wait_until="domcontentloaded"); pg.wait_for_selector("#cgd-btn", state="visible", timeout=30000)
            K.weg(pg)
            b = ruhig(pg)                                # die Seite kann den Knopf beim Laden noch setzen: erst messen, wenn er ruhig steht
            pg.mouse.move(b["x"] + 26, b["y"] + 26); pg.mouse.down(); pg.wait_for_timeout(1100)
            try:                                         # unter Last laufen die Zeitgeber der Seite später: halten, bis das Menü da ist
                pg.wait_for_selector("#cgd-lp", state="visible", timeout=5000)
            except Exception:
                pass
            pg.mouse.up(); pg.wait_for_timeout(300)
            b2 = pg.locator("#cgd-btn").bounding_box()
            ok(pg.locator("#cgd-lp").is_visible() and pg.locator("#cgd-lp-x").is_visible() and pg.locator("#cgd-win").is_hidden()
               and abs(b2["x"] - b["x"]) < 2 and abs(b2["y"] - b["y"]) < 2, "%s: langes Drücken → Menü mit ×, kein Fenster, nicht verschoben" % name)
            pg.screenshot(path=os.path.join(bilder, "fuehrer_lang_druecken_%s.png" % name))
            pg.locator("#cgd-lp-reset").click(); pg.wait_for_timeout(300)
            b3 = pg.locator("#cgd-btn").bounding_box()
            ok(pg.locator("#cgd-lp").is_hidden() and b3["x"] + b3["width"] > vp["width"] - 40, "%s: Verschieben zurücksetzen → wieder unten rechts %s" % (name, b3))
            # «🙈 Knopf ausblenden» in the window: question, then gone (also after reload)
            pg.locator("#cgd-btn").click(); pg.wait_for_selector("#cgd-win", state="visible", timeout=5000)
            pg.locator("#cgd-hide").click()
            pg.wait_for_selector("#cgd-lp-yes", state="visible", timeout=5000)
            ok("Wieder einblenden" in pg.locator("#cgd-lp").text_content(), "%s: Rückfrage mit dem Weg zurück" % name)
            pg.locator("#cgd-lp-yes").click()
            pg.wait_for_function("() => !document.getElementById('cgd-btn') && !document.getElementById('cgd-win')", timeout=10000)
            pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1500); K.weg(pg)
            ok(pg.locator("#cgd-btn").count() == 0, "%s: ausgeblendet, auch nach Neuladen" % name)
            # ☰ «🤖 Claude-Führer einblenden»
            pg.locator("#btn-view:visible, #mwk-menu-btn:visible").first.click()
            row = pg.locator(".mwk-row", has_text="Claude-Führer einblenden").first
            row.wait_for(state="visible", timeout=5000)
            pg.screenshot(path=os.path.join(bilder, "fuehrer_menue_einblenden_%s.png" % name))
            row.click()
            pg.wait_for_selector("#cgd-btn", state="visible", timeout=30000)
            ok(True, "%s: ☰ «Claude-Führer einblenden» → 🤖 wieder da" % name)
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_fuehrer_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude-Führer · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_cgd_")
    cl = Cloud()
    p = None
    try:
        p, base, op = start(datei, tmp, cl)
        teil_a(op, base, cl)
        if a.browser:
            teil_b(base, a.bilder)
    finally:
        if p is not None:
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
        cl.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude-Führer: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
